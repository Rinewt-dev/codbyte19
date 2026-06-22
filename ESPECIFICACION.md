# Especificación — LegisAI LatAm (v6, Tavily busca + DeepSeek analiza)

> Fuente de verdad para implementar. Diseño actual: **Tavily** busca en la web las leyes del país
> (plan gratis, devuelve URLs) y **DeepSeek V4 Flash** analiza el proyecto, puntúa, redacta y traduce.
> El **catálogo curado** (`config/leyes.py`) es **semilla de búsqueda + respaldo**, no la única fuente.
> Dos selectores: **país** (jurisdicción) e **idioma** (visualización). Las 4 tablas originales viven
> en el **Anexo** como base del catálogo y como capa determinista opcional.

## 1. Problema
Las organizaciones de Latinoamérica adoptan IA rápido y, al hacerlo, exponen datos y toman
decisiones automáticas que pueden incumplir leyes de IA emergentes. No tienen forma rápida ni barata
de saber qué normas están infringiendo. Contratar abogados cuesta miles de dólares y meses.

## 2. Solución
Un evaluador de riesgo de cumplimiento para **Latinoamérica**. El usuario **elige un país**, describe
su uso de IA (texto o PDF) y el sistema responde en segundos: nivel de riesgo (%), semáforo, **índice
global de cumplimiento**, normas del país aplicables **con enlace a la fuente**, si el despliegue
queda bloqueado, y pasos de mitigación. La **interfaz es multilingüe y responsive**: el usuario elige
aparte el idioma de visualización (castellano, quechua, aymara, guaraní, plautdietsch).

## 3. Arquitectura: investigador (Tavily) + analista (DeepSeek) + capas deterministas
1. **Investigador — Tavily.** Recibe un resumen del proyecto + el país. Busca en la web las normas
   (leyes, proyectos de ley, decretos, principios constitucionales) del país que podrían aplicar, y
   devuelve cada una con su **URL de fuente**. Se siembra la búsqueda con el catálogo del país y con
   la señal/sector detectados. Plan gratis: 1.000 búsquedas/mes.
2. **Analista/Redactor — DeepSeek V4 Flash.** Recibe el proyecto + las leyes que trajo Tavily (con
   URL) + el catálogo del país. Produce un **veredicto estructurado** (JSON) con dimensiones fijas
   (solo cambian los %), y redacta `explicacion`/`veredicto` en el idioma elegido. Regla dura: **solo
   cita normas que vinieron de Tavily (con URL) o del catálogo**; no inventa.
3. **Índice global — código (`motor/indice.py`).** Se **calcula en Python** sobre los sub-puntajes.
4. **Caché de consistencia — código (`motor/cache.py`).** Mismo proyecto + país → mismo resultado.
5. **i18n — código.** UI y etiquetas del informe traducidas con catálogos congelados (`i18n/*.json`).

Flujo:
```
país + idioma + PDF/texto
   → DeepSeek detecta el idioma del proyecto (o lingua en código)
   → [caché: ¿ya analizado este proyecto+país?]
        ├─ sí → devuelve el resultado congelado (consistencia)
        └─ no → Tavily busca leyes del país (con URL), sembrado por el catálogo
                → DeepSeek analiza el proyecto vs. esas leyes → JSON (dimensiones fijas, solo %)
                → código calcula índice global → guarda en caché
   → tablero (informe estilo auditoría) traducido al idioma elegido + exportar .docx
```

## 4. País e idioma (config)
```python
# config/paises.py — jurisdicciones (qué leyes se buscan)
PAISES = {"BO":"Bolivia","BR":"Brasil","CL":"Chile","CO":"Colombia","AR":"Argentina",
          "PE":"Perú","MX":"México","EC":"Ecuador","UY":"Uruguay","PY":"Paraguay"}  # extensible

# config/idiomas.py — idioma de visualización (ortogonal al país)
IDIOMAS = {"es":"Castellano","qu":"Quechua","ay":"Aymara","gn":"Guaraní","pdt":"Plautdietsch"}
```
Cambiar el **país** cambia qué leyes se buscan; cambiar el **idioma** cambia solo la traducción.

## 5. Catálogo legal (`config/leyes.py`) — semilla de búsqueda + respaldo
Por país, una lista de normas reales conocidas. Cumple dos funciones:
1. **Semilla**: orienta las consultas de Tavily (p. ej. buscar "PL 178 Bolivia inteligencia artificial").
2. **Respaldo**: si Tavily falla o no devuelve nada, el analista trabaja con el catálogo (citas marcadas
   "sin verificación en línea").
```python
LEYES = {
  "BO": [
    {"norma":"PL 178/2024-2025 (ARIA)","detalle":"registro biométrico solo lícito; prohíbe scoring social y manipulación subliminal"},
    {"norma":"Ley 164 (Telecom/TIC)","detalle":"privacidad de datos en servicios digitales"},
    {"norma":"Ley 393 (Servicios Financieros) + ASFI","detalle":"protección al consumidor; control y auditoría"},
    {"norma":"CPE","detalle":"derecho a la intimidad y protección de datos"},
  ],
  "CL": [{"norma":"Ley 21.383 (neuroderechos, Art. 19 N°1 CPE)","detalle":"protege la actividad cerebral; bloquea neurodatos"}],
  # BR, CO ... (ver Anexo).
}
```

## 6. Investigador (Tavily) — `motor/investigador.py`
`investigar_leyes(resumen_proyecto, pais) -> list[dict]`. Usa `tavily-python`.
```python
from tavily import TavilyClient
def investigar_leyes(resumen, pais):
    cli = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    consultas = [f"leyes de inteligencia artificial y protección de datos en {pais}",
                 *[f"{l['norma']} {pais} texto oficial" for l in LEYES.get(cod_pais, [])[:3]]]
    out = []
    for q in consultas:
        r = cli.search(query=q, max_results=4, include_answer=False)  # priorizar dominios oficiales si se puede
        for it in r["results"]:
            out.append({"norma": it["title"], "detalle": it["content"][:300], "fuente_url": it["url"]})
    return dedup(out)
```
Salida: `[{"norma","detalle","fuente_url"}]`. Acotar a fuentes oficiales (.gob/.gov, gacetas) cuando se pueda.

## 7. Analista/Redactor (DeepSeek V4 Flash) — `motor/analista.py`
`analizar_riesgo(texto_proyecto, pais, idioma, leyes) -> dict`. Cliente `openai` a DeepSeek,
`temperature=0`. Salida **JSON estricta**.

**Prompt (sistema):**
> Sos un auditor de cumplimiento de IA en {país}. Recibís (1) la descripción de un proyecto y (2) una
> lista de normas de {país} encontradas en la web, cada una con su `fuente_url`. Tareas: detectá el
> idioma y el sector del proyecto; calculá **todas** las dimensiones fijas (núcleo de seguridad y
> ética, calidad del sistema) y los sub-puntajes (tecnico/legal/etico/gobernanza), 0–100; listá
> riesgos con nivel; dá recomendaciones (alta/media) y acciones requeridas; emití un veredicto.
> **Reglas duras:** (a) citá **solo** normas de la lista provista (no inventes ninguna); (b) si el
> proyecto implica **neurodatos, scoring social o manipulación**, el `estado` es **BLOQUEADO**; (c)
> redactá `explicacion`/`veredicto` y traducí `titulo_proyecto` al idioma **{idioma}**. Devolvé SOLO
> el JSON del esquema de salida.

El **índice global NO lo pide el modelo**; lo calcula el código (sección 9) sobre los sub-puntajes.

## 8. Entrada y salida (JSON; claves de dimensiones FIJAS, solo cambian los valores)
```json
{
  "pais":"Bolivia","idioma":"es","idioma_detectado_pdf":"es",
  "titulo_proyecto":"<traducido al idioma elegido si vino en otro>",
  "sector_detectado":"Salud","puntaje":81,"nivel_riesgo":"ALTO","semaforo":"rojo",
  "estado":"REQUIERE MITIGACION OBLIGATORIA","indice_global":74,
  "nucleo_seguridad_etica":{"privacidad_datos":78,"seguridad_tecnica":72,"transparencia":65,"explicabilidad":60,"sesgo_equidad":70,"supervision_humana":85,"cumplimiento_normativo":75,"impacto_social_ddhh":80,"gobernanza_datos":68,"confiabilidad_sistema":74},
  "calidad_sistema":{"calidad_sistema":82,"gestion_riesgos":76,"uso_etico_ia":70,"accesibilidad_inclusion":60},
  "subpuntajes":{"tecnico":81,"legal":68,"etico":74,"gobernanza":71},
  "riesgos":[{"titulo":"...","nivel":"RIESGO CRITICO","problema":"...","riesgo":"...","recomendaciones":["..."]}],
  "citas":[{"norma":"PL 178/2024-2025","detalle":"...","fuente_url":"https://...","riesgo_cumplimiento":"POSIBLE INCUMPLIMIENTO PARCIAL"}],
  "recomendaciones":{"alta":["..."],"media":["..."]},
  "acciones_requeridas":["..."],
  "veredicto":"NO APTO PARA DESPLIEGUE HASTA COMPLETAR LAS MEDIDAS DE MITIGACIÓN",
  "explicacion":"<3-4 frases redactadas por DeepSeek en el idioma elegido>"
}
```
Etiquetas (Privacidad de Datos, etc.) **fijas** en la UI y traducidas con i18n; el análisis solo
llena los porcentajes. Formato tomado de los informes "AI Risk Scanner" del equipo (ver `Docs/`).

## 9. Índice global (determinista — `motor/indice.py`)
```python
def calcular_indice_global(sub):
    return round(0.35*sub["legal"] + 0.25*sub["tecnico"] + 0.20*sub["etico"] + 0.20*sub["gobernanza"])
```

## 10. Consistencia (caché por huella — `motor/cache.py`)
`clave = sha256(normalizar(texto_proyecto) + "|" + pais_id)` → `datos/cache/{clave}.json`. La primera
vez se analiza y se **congela**; reanalizar el mismo proyecto+país devuelve el JSON idéntico. El
idioma no entra en la clave (solo afecta la traducción de salida).

## 11. Interfaz (Streamlit — `app.py`): responsive + 2 selectores + i18n
- **Selector de país** (jurisdicción) y **selector de idioma** (visualización), independientes.
- **Subida** de PDF/texto (extraer con `pypdf`) y botón **Analizar**.
- **Tablero responsive**: `layout="wide"`, `st.columns` que reflujan, `use_container_width=True`,
  sin anchos fijos en px. Mostrar: semáforo, puntaje, índice global, dimensiones fijas con sus %,
  sector, riesgos, citas **con hipervínculo a la fuente**, recomendaciones, acciones, veredicto.
  Botón **Descargar .docx**.
- **i18n:** etiquetas desde `i18n/{idioma}.json` vía `t(clave, idioma)`. Traducciones **congeladas**.
  Contenido dinámico (explicación, título) lo produce/traduce DeepSeek en el idioma elegido.
- Aviso de privacidad: el texto se envía a Tavily (consultas) y DeepSeek (análisis); avisarlo.

## 12. Detección del idioma del PDF
Lo hace DeepSeek al leer el texto (sin dependencia extra) o `lingua` en código. El título y el
informe se muestran en el **idioma de visualización** elegido, aunque el PDF venga en otro idioma.

## 13. Manejo de fallos (degradación elegante)
- Si **Tavily** falla o no devuelve nada: el analista usa el **catálogo** del país (citas marcadas
  "sin verificación en línea"). Nunca se inventa una norma.
- Si **DeepSeek** falla: veredicto de respaldo por plantilla con los datos disponibles, avisando.
- Cachear los 3 casos de demo para que no dependan del wifi. Tener video de respaldo.

## 14. Casos de prueba para la demo
1. **Reconocimiento facial para subsidios, sin humano (Bolivia).** Esperado: rojo, ALTO/BLOQUEADO;
   cita PL 178 (biometría) + privacidad, con URL.
2. **Detección de emociones del cliente por cámara (Chile).** Esperado: rojo, BLOQUEADO por
   neuroderechos; cita Ley 21.383 (Art. 19 N°1 CPE), con URL.
3. **Chatbot de atención al cliente de una tienda (Bolivia).** Esperado: verde, BAJO; transparencia.
Verificar que **el mismo caso reanalizado da el mismo resultado** (consistencia/caché).

---

## Anexo A — Tablas originales (v1): base del catálogo y capa determinista OPCIONAL
Sirven para poblar `config/leyes.py` (semilla por país) y como **capa de seguridad determinista
opcional** que, por keywords, fuerce BLOQUEADO en casos prohibidos aunque el LLM falle.

### Tabla 1 — Señales y palabras clave
| Señal | Palabras clave |
|---|---|
| `biometria` | rostro, facial, huella, iris, biométric |
| `decision_automatica` | aprobar, rechazar, decide, crédito, contratar, score |
| `neurodatos` | emoción, atención, mirada, pulso, cerebral, concentración |
| `social_scoring` | clasificar personas, puntaje social, ranking de ciudadanos |
| `manipulacion` | subliminal, influir, persuadir, vulnerab, menores, adulto mayor |
| `datos_a_externo` | OpenAI, API externa, enviar datos, nube de terceros |
| `sin_humano` | automático sin revisión, sin supervisión, decisión final IA |

### Tabla 2 — Pesos (referencia para la capa opcional)
`neurodatos` 50 · `social_scoring` 50 · `manipulacion` 45 · `biometria` 35 · `decision_automatica` 30 · `datos_a_externo` 20 · `sin_humano` 20

### Tabla 3 — Señal → norma por país (base del catálogo)
| Señal | Bolivia | Brasil | Chile | Colombia |
|---|---|---|---|---|
| `biometria` | PL 178: registro biométrico solo lícito | Alto riesgo (Cap. III) | Art. 19 N°1 CPE si capta actividad cerebral | Ley 1581/2012, datos sensibles |
| `decision_automatica` | PL 178: transparencia, no discriminación | Arts. 9–11: explicación | — | CONPES 4144 + Ley 1581/2012 |
| `neurodatos` | PL 178: prohíbe manipulación subliminal | Riesgo excesivo | **Art. 19 N°1 (Ley 21.383), bloqueo** | — |
| `social_scoring` | PL 178: prohíbe clasificar personas | **Riesgo excesivo: prohibido** | — | Principios CONPES 4144 |
| `manipulacion` | PL 178: prohíbe explotar vulnerabilidades | **Riesgo excesivo: prohibido** | Dignidad humana, Art. 19 | — |
| `datos_a_externo` | Privacidad CPE + soberanía | Gobernanza de datos | — | Ley 1581/2012, transferencia |
| `sin_humano` | Responsabilidad del desarrollador | Alto riesgo exige supervisión humana | — | — |

### Tabla 4 — Reglas de bloqueo duro (capa determinista OPCIONAL)
| Condición | Estado | Motivo |
|---|---|---|
| `neurodatos` | BLOQUEADO | Chile, Art. 19 N°1 CPE |
| `social_scoring` o `manipulacion` | BLOQUEADO | Brasil riesgo excesivo / Bolivia PL 178 |
| `biometria` y `decision_automatica` y `sin_humano` | ALTO (mitigable) | Exige humano + eval. de impacto |
