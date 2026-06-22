# REIA — Evaluador de Riesgo e Impacto Algorítmico

> Sabé si tu proyecto cumple la ley antes de lanzarlo.

Análisis de riesgo de cumplimiento legal para cualquier proyecto en Latinoamérica.
El usuario elige su país, sube la descripción del proyecto (texto o PDF) y recibe:
porcentaje de riesgo, semáforo, leyes aplicables con fuente verificada, recomendaciones
y veredicto final (APTO / MITIGACIÓN REQUERIDA / BLOQUEADO).

**Hackathon YAIS Lab LatAm — Bolivia AI Safety.**

---

## Stack

- **Python 3.12** + **Streamlit** (UI responsive)
- **DeepSeek V4 Flash** — análisis y redacción (cliente OpenAI-compatible)
- **Tavily** — búsqueda web de leyes con URL (plan gratis: 1.000 búsquedas/mes)
- **streamlit-shadcn-ui** — componentes UI (cards, badges, tabs)
- `pypdf` · `python-docx` · `python-dotenv` · `reportlab`

---

## Arrancar en local

```bash
# 1. Clonar y entrar al directorio
cd REIA

# 2. Crear entorno virtual e instalar dependencias
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# 3. Crear el archivo .env con las API keys
TAVILY_API_KEY=tvly-...
DEEPSEEK_API_KEY=sk-...

# 4. Correr la app
streamlit run app.py
```

La app queda en `http://localhost:8501`.

---

## Estructura del proyecto

```
REIA/
├── app.py                    # UI Streamlit + orquestación
├── config/
│   ├── paises.py             # jurisdicciones de LatAm
│   ├── idiomas.py            # idiomas de visualización (es, qu, ay, gn, pdt)
│   └── leyes.py              # catálogo curado por país (Bolivia: 25 normas verificadas)
├── motor/
│   ├── orquestador.py        # encadena el flujo + caché
│   ├── investigador.py       # catálogo + Tavily → normas del país con URL
│   ├── analista.py           # DeepSeek → veredicto JSON (14 dimensiones fijas)
│   ├── indice.py             # índice global determinista (código, no LLM)
│   ├── seguridad.py          # bloqueos duros por keywords (determinista)
│   └── cache.py              # caché por huella SHA256
├── llm/
│   ├── cliente_deepseek.py   # wrapper DeepSeek (OpenAI-compatible)
│   └── cliente_tavily.py     # wrapper de búsqueda Tavily
├── i18n/                     # catálogos de traducción (es, qu, ay, gn, pdt)
├── informe/
│   └── exportar_docx.py      # genera el informe .docx
├── datos/cache/              # resultados congelados por huella (JSON)
├── .streamlit/config.toml    # tema Ink & Slate (teal #0D9488)
├── ESPECIFICACION.md         # especificación técnica completa
├── SETUP.md                  # instalación y configuración
└── requirements.txt
```

---

## Reglas de oro (no romper)

1. **Anti-alucinación legal.** El analista solo cita normas encontradas por Tavily (con URL)
   o presentes en `config/leyes.py`. Si no hay fuente verificada, no se cita.
2. **Consistencia.** El mismo proyecto + país = mismo resultado (caché por huella SHA256).
3. **El número global lo decide el código**, no el LLM (agregación determinista en `motor/indice.py`).
4. **Las 14 dimensiones son fijas.** Solo cambian los porcentajes; las etiquetas se traducen.
5. **No mandar el texto del proyecto a un externo sin avisarlo.**

---

## Países y catálogo

| País | Catálogo curado | Normas verificadas |
|------|----------------|-------------------|
| 🇧🇴 Bolivia | ✅ Completo | 25 (con fuente URL oficial) |
| 🇧🇷 Brasil | Semilla | 4 (pendiente curación) |
| 🇨🇱 Chile | Semilla | 4 (pendiente curación) |
| 🇨🇴 Colombia | Semilla | 4 (pendiente curación) |
| 🇦🇷 Argentina · 🇵🇪 Perú · 🇲🇽 México · 🇪🇨 Ecuador · 🇺🇾 Uruguay · 🇵🇾 Paraguay | Semilla | 1-2 c/u |

Tavily busca leyes en tiempo real para todos los países.
El catálogo es la columna vertebral; Tavily es la expansión.

---

## Flujo de análisis

```
País + Idioma + PDF/texto
        ↓
Detectar sector del proyecto (salud, finanzas, educación, etc.)
        ↓
¿Está en caché? → Sí: devolver resultado (con animación de carga igual)
        ↓ No
Catálogo curado filtrado por sector  +  Tavily busca leyes del país
        ↓
DeepSeek analiza proyecto + leyes → JSON con 14 dimensiones
        ↓
Capa de seguridad determinista (bloqueos duros por keywords)
        ↓
Índice global calculado por código Python
        ↓
Resultado traducido al idioma elegido + informe .docx
```

---

## Tests de regresión

```bash
venv\Scripts\python.exe test_analista_robustez.py   # tolerancia a JSON malformado
venv\Scripts\python.exe test_catalogo_sectores.py   # filtrado por sector
venv\Scripts\python.exe test_seguridad_bloqueo.py   # bloqueos sin falsos positivos
```

---

## Documentación

| Archivo | Contenido |
|---------|-----------|
| `ESPECIFICACION.md` | Especificación técnica completa (flujo, esquema JSON, índice, caché, i18n) |
| `SETUP.md` | Configuración del entorno y API keys |
