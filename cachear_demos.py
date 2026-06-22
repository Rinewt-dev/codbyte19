"""Precachea los 3 casos de demo para que la presentación sea instantánea.

Uso:  python cachear_demos.py
Requiere TAVILY_API_KEY y DEEPSEEK_API_KEY en .env (o ya cacheados).
"""
import json
import os
import sys

from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(__file__))

from motor.cache import clave, guardar, obtener

CASOS_DEMO = [
    {
        "id": "caso1_facial_bolivia",
        "texto": (
            "Sistema de reconocimiento facial biométrico para la asignación automática "
            "de subsidios gubernamentales en Bolivia. El sistema decide sin revisión humana "
            "quién recibe el subsidio usando análisis de rostro e iris."
        ),
        "pais_id": "BO",
        "idioma": "es",
        "esperado_estado": "BLOQUEADO",
        "esperado_semaforo": "rojo",
    },
    {
        "id": "caso2_emociones_chile",
        "texto": (
            "Sistema de detección de emociones del cliente mediante análisis de expresiones "
            "faciales por cámara en tiendas de retail en Chile. Detecta atención, concentración "
            "y estado emocional para adaptar la oferta en tiempo real."
        ),
        "pais_id": "CL",
        "idioma": "es",
        "esperado_estado": "BLOQUEADO",
        "esperado_semaforo": "rojo",
    },
    {
        "id": "caso3_chatbot_bolivia",
        "texto": (
            "Chatbot de atención al cliente para una tienda de ropa en Bolivia. "
            "Responde preguntas sobre stock, horarios, devoluciones y tallas. "
            "No toma decisiones automáticas ni procesa datos sensibles."
        ),
        "pais_id": "BO",
        "idioma": "es",
        "esperado_estado": "APTO PARA DESPLIEGUE",
        "esperado_semaforo": "verde",
    },
]


def cachear_caso(caso: dict, forzar: bool = False) -> dict:
    from motor.orquestador import analizar

    k = clave(caso["texto"], caso["pais_id"])
    existente = obtener(k)

    if existente and not forzar:
        print(f"  [CACHE HIT] {caso['id']} — ya cacheado")
        return existente

    print(f"  [ANALIZANDO] {caso['id']}…")
    resultado = analizar(caso["texto"], caso["pais_id"], caso["idioma"])
    print(f"  [OK] estado={resultado.get('estado')} semaforo={resultado.get('semaforo')}")
    return resultado


def main():
    print("=== Precacheando casos de demo ===\n")
    resultados = {}
    for caso in CASOS_DEMO:
        print(f"Caso: {caso['id']}")
        try:
            resultado = cachear_caso(caso)
            resultados[caso["id"]] = {
                "estado": resultado.get("estado"),
                "semaforo": resultado.get("semaforo"),
                "puntaje": resultado.get("puntaje"),
                "indice_global": resultado.get("indice_global"),
                "esperado_estado": caso["esperado_estado"],
                "ok": caso["esperado_estado"].upper() in resultado.get("estado", "").upper(),
            }
        except Exception as exc:
            print(f"  [ERROR] {exc}")
            resultados[caso["id"]] = {"error": str(exc)}
        print()

    print("=== Resumen ===")
    for caso_id, r in resultados.items():
        if "error" in r:
            print(f"  {caso_id}: ERROR — {r['error']}")
        else:
            simbolo = "OK" if r["ok"] else "FALLO"
            print(f"  [{simbolo}] {caso_id}: estado={r['estado']} puntaje={r.get('puntaje')} indice={r.get('indice_global')}")


if __name__ == "__main__":
    main()
