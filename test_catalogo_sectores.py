"""Test offline del catálogo curado por sector (no usa API)."""
from motor.investigador import _desde_catalogo

def normas(items):
    return [i["norma"].split(" (")[0] for i in items]

print("== BO sector salud (espera: salud + general, NO finanzas/ambiente/laboral) ==")
bo_salud = _desde_catalogo("BO", ["salud"])
for i in bo_salud:
    print(f"  [{i['sector']:11}] url={'si' if i['fuente_url'] else 'no':2}  {i['norma']}")

print("\n== BO sin sector detectado (espera: solo general) ==")
print("  ", normas(_desde_catalogo("BO", [])))

print("\n== BO todo el catálogo (None) ==")
print(f"   total leyes BO: {len(_desde_catalogo('BO', None))}")

print("\n== BR sector salud (sin tags -> todas 'general', no se rompe) ==")
print(f"   total BR devueltas: {len(_desde_catalogo('BR', ['salud']))}")

# Verificación de URLs reales presentes
con_url = [i for i in _desde_catalogo("BO", None) if i["fuente_url"]]
print(f"\n== Leyes BO con fuente_url verificada: {len(con_url)} ==")
for i in con_url:
    print(f"   {i['norma'].split(' (')[0]:42} {i['fuente_url'][:60]}")
