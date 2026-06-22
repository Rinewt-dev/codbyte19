"""Verifica que el bloqueo duro no tenga falsos positivos tras generalizar."""
from motor.seguridad import aplicar_capa_seguridad

BASE = {"estado": "APTO PARA DESPLIEGUE", "semaforo": "verde", "nivel_riesgo": "BAJO"}

casos = {
    "clinica con menores (NO debe bloquear)":
        "Consultorio odontológico que atiende a menores de edad con sus tutores. Sin IA.",
    "ayuda social a poblacion vulnerable (NO debe bloquear)":
        "Programa de ayuda alimentaria para población vulnerable y adultos mayores.",
    "manipulacion subliminal (SI debe bloquear)":
        "App que usa mensajes subliminales para manipular el comportamiento de compra.",
    "neurodatos (SI debe bloquear)":
        "Wearable que analiza la actividad cerebral y estados emocionales por EEG.",
    "scoring social (SI debe bloquear)":
        "Sistema de puntaje social para clasificar a los ciudadanos por conducta.",
}

for nombre, texto in casos.items():
    r = aplicar_capa_seguridad(dict(BASE), texto)
    estado = r.get("estado")
    bloqueado = "BLOQUEADO" in estado.upper()
    print(f"  {'BLOQUEA ' if bloqueado else 'pasa    '} | {nombre:48} -> {estado}")
