# Setup — LegisAI LatAm

## Requisitos
- Python 3.11 o superior. **Ya está instalado en esta máquina: Python 3.12.10**
  (`C:\Users\lucio\AppData\Local\Programs\Python\Python312\python.exe`).
- **API key de Tavily** (https://tavily.com → plan **gratis: 1.000 búsquedas/mes**, sin tarjeta).
- **API key de DeepSeek** (panel de DeepSeek → API keys).

> Por qué estas dos: son baratas y cubren exactamente lo que necesitamos. Tavily da la búsqueda
> web de leyes gratis a nuestro volumen, y DeepSeek hace el análisis, la redacción y la traducción
> a bajo costo.

## Instalación
En Windows PowerShell, desde la carpeta del proyecto:
```powershell
py -m venv venv
venv\Scripts\Activate.ps1
pip install streamlit streamlit-shadcn-ui openai tavily-python pypdf python-dotenv python-docx pytest
pip freeze > requirements.txt
```
(Si `py` no responde aún por PATH, usar la ruta completa:
`C:\Users\lucio\AppData\Local\Programs\Python\Python312\python.exe -m venv venv`.)

## Variables de entorno
Crear un archivo `.env` en la raíz (NO compartir):
```
TAVILY_API_KEY=tvly-tu-clave-aca
DEEPSEEK_API_KEY=sk-tu-clave-aca
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash
```

## Cliente Tavily (búsqueda de leyes)
```python
import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()
tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
r = tavily.search(query="leyes de inteligencia artificial y protección de datos en Bolivia",
                  max_results=4, include_answer=False)
for it in r["results"]:
    print(it["title"], it["url"])     # -> norma + URL de fuente para citar
```

## Cliente DeepSeek (OpenAI-compatible)
```python
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
deepseek = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url=os.environ["DEEPSEEK_BASE_URL"])
resp = deepseek.chat.completions.create(
    model=os.environ["DEEPSEEK_MODEL"],
    temperature=0,                       # estabilidad para la consistencia
    messages=[{"role":"system","content":"..."},{"role":"user","content":"..."}],
    # response_format={"type":"json_object"},  # si está disponible, para salida JSON estricta
)
```

## Ejecutar
```powershell
streamlit run app.py
```
Abre en el navegador (por defecto http://localhost:8501). La UI es **responsive** (layout flexible).

## Notas para el hackathon
- **Anti-alucinación:** DeepSeek cita **solo** las normas que Tavily encontró (con URL) o las del
  catálogo `config/leyes.py`. Nunca inventa leyes.
- **Consistencia/caché:** el primer análisis de un proyecto+país se congela en `datos/cache/`;
  reanalizar lo mismo devuelve el mismo resultado y no gasta API ni búsquedas.
- **Multilingüe:** traducciones de UI congeladas en `i18n/*.json` (es, qu, ay, gn, pdt). Revisar con
  hablante nativo los idiomas originarios antes del pitch.
- Si Tavily falla, se usa el catálogo; si DeepSeek falla, plantilla de respaldo. El tablero nunca
  queda vacío. Cachear los 3 casos de prueba para que la demo sea instantánea. Tener video de respaldo.
- Nunca enviar el texto del proyecto a un externo sin avisarlo en la UI.
