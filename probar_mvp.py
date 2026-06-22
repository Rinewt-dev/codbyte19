"""Arnés de prueba de extremo a extremo del MVP.

Toma los documentos de pdf-proyectos/, extrae el texto (PDF/DOCX/TXT con la MISMA
lógica que la app) y corre el motor completo `analizar(texto, pais, idioma)`.
Reporta el resultado de cada uno y captura cualquier error SIN detenerse, para
demostrar que ningún archivo llega a un callejón sin salida.

Ejecutar:  python probar_mvp.py
"""
import io
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(__file__))

from motor.orquestador import analizar

_DIR = "pdf-proyectos"

# (archivo, país) — cubre 3 formatos y 4 jurisdicciones
CASOS = [
    ("prueba_bo_salud.pdf",       "BO"),
    ("prueba_bo_finanzas.docx",   "BO"),
    ("prueba_bo_comercio.txt",    "BO"),
    ("prueba_br_transporte.pdf",  "BR"),
    ("prueba_ar_municipal.docx",  "AR"),
    ("prueba_py_agro.txt",        "PY"),
]


def extraer_texto(ruta: str) -> str:
    """Misma lógica que app._extraer_texto, sin dependencia de Streamlit."""
    nombre = ruta.lower()
    with open(ruta, "rb") as f:
        datos = f.read()
    if nombre.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(datos))
        return "\n".join(p.extract_text() or "" for p in reader.pages).strip()
    if nombre.endswith(".docx"):
        from docx import Document
        doc = Document(io.BytesIO(datos))
        return "\n".join(p.text for p in doc.paragraphs).strip()
    if nombre.endswith(".txt"):
        return datos.decode("utf-8", errors="ignore").strip()
    return ""


def main() -> int:
    fallos = 0
    print("=" * 78)
    for archivo, pais in CASOS:
        ruta = os.path.join(_DIR, archivo)
        etiqueta = f"[{pais}] {archivo}"
        try:
            texto = extraer_texto(ruta)
            if not texto:
                print(f"FALLO  {etiqueta}: no se extrajo texto")
                fallos += 1
                continue
            r = analizar(texto, pais, "es")
            # Validaciones de forma: debe ser un resultado completo y usable
            assert isinstance(r, dict)
            assert len(r["nucleo_seguridad_etica"]) == 10
            assert isinstance(r.get("indice_global"), int)
            citas = r.get("citas", [])
            con_url = sum(1 for c in citas if c.get("fuente_url"))
            respaldo = " (RESPALDO)" if r.get("modo_respaldo") else ""
            print(f"OK     {etiqueta}{respaldo}")
            print(f"        título   : {r.get('titulo_proyecto','')[:60]}")
            print(f"        sector   : {r.get('sector_detectado','')}")
            print(f"        riesgo   : {r.get('puntaje')}/100  semáforo={r.get('semaforo')}  "
                  f"índice={r.get('indice_global')}")
            print(f"        estado   : {r.get('estado')}")
            print(f"        citas    : {len(citas)} ({con_url} con URL)")
        except Exception as exc:
            fallos += 1
            print(f"FALLO  {etiqueta}: {type(exc).__name__}: {exc}")
            traceback.print_exc()
        print("-" * 78)

    total = len(CASOS)
    print(f"\nRESULTADO: {total - fallos}/{total} analizados sin error.")
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main())
