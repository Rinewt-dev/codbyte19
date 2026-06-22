"""Test offline del ensamblador tolerante (no usa API)."""
from motor.analista import (
    _ensamblar, _DIMENSIONES_NUCLEO, _DIMENSIONES_CALIDAD, _SUBPUNTAJES,
)


def check(nombre, bruto):
    r = _ensamblar(bruto)
    assert all(d in r["nucleo_seguridad_etica"] for d in _DIMENSIONES_NUCLEO), "falta nucleo"
    assert all(d in r["calidad_sistema"] for d in _DIMENSIONES_CALIDAD), "falta calidad"
    assert all(s in r["subpuntajes"] for s in _SUBPUNTAJES), "falta sub"
    assert isinstance(r["puntaje"], int)
    est = r.get("dimensiones_estimadas", [])
    print(f"OK  {nombre:24} puntaje={r['puntaje']:>3}  sub={r['subpuntajes']}  estimadas={len(est)}")


# 1. Caso que ANTES rompia: plano con 'sector' en vez de 'sector_detectado'
check("plano-con-sector", {
    "sector": "salud", "puntaje": 40,
    **{d: 30 for d in _DIMENSIONES_NUCLEO},
    **{d: 20 for d in _DIMENSIONES_CALIDAD},
    "sub_tecnico": 25, "sub_legal": 50, "sub_etico": 30, "sub_gobernanza": 35,
})
# 2. Legado anidado (la forma vieja del prompt)
check("anidado-legado", {
    "sector_detectado": "finanzas", "puntaje": 60,
    "nucleo_seguridad_etica": {d: 55 for d in _DIMENSIONES_NUCLEO},
    "calidad_sistema": {d: 45 for d in _DIMENSIONES_CALIDAD},
    "subpuntajes": {"tecnico": 50, "legal": 70, "etico": 40, "gobernanza": 60},
})
# 3. Faltan TODAS las dimensiones (peor caso) -> rellena + deriva
check("vacio-total", {"titulo_proyecto": "X"})
# 4. Numeros como string + faltan subpuntajes -> deriva de dimensiones
check("strings-y-sin-sub", {
    "puntaje": "70",
    **{d: "40" for d in _DIMENSIONES_NUCLEO},
    **{d: "60" for d in _DIMENSIONES_CALIDAD},
})
# 5. Mezcla: calidad anidada pero nucleo plano, sin puntaje
check("mixto-parcial", {
    **{d: 80 for d in _DIMENSIONES_NUCLEO},
    "calidad_sistema": {d: 20 for d in _DIMENSIONES_CALIDAD},
})
print("\nTodos los casos pasaron sin lanzar excepcion.")
