import io
import os
import sys
import time

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(__file__))

from config.idiomas import IDIOMAS
from config.paises import PAISES
from i18n import t
from informe.exportar_docx import exportar
from motor.analista import MAX_CARACTERES_PROYECTO
from motor.orquestador import analizar

# Muletilla de UX: duración mínima (segundos) de la animación de análisis, para que
# un resultado cacheado no aparezca de forma instantánea y la experiencia sea pareja.
_MIN_ANALISIS_SEG = 3.2

try:
    import streamlit_shadcn_ui as ui
    _SHADCN = True
except ImportError:
    _SHADCN = False

_LOGO = os.path.join(os.path.dirname(__file__), "logo", "AI RISK SCAN LOGO2.png")

# ── CSS por modo ──────────────────────────────────────────────────────────────
# Con base="dark" en config.toml, _CSS_DARK solo necesita nuestros componentes custom.
# _CSS_LIGHT fuerza todo Streamlit a light override.

_CSS_DARK = """
<style>
/* ── Streamlit base overrides (dark) ── */
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > .main,
.main .block-container      { background: #0F172A !important; }

[data-testid="stSidebar"],
[data-testid="stSidebar"] > div { background: #1E293B !important; border-right: 1px solid #2A3A52; }

[data-testid="stHeader"]    { background: #0F172A !important; border-bottom: 1px solid #2A3A52; }
footer                      { background: #0F172A !important; }

/* Tipografía */
body, html                  { color: #E2E8F0 !important; background: #0F172A !important; }
.stMarkdown, .stMarkdown *  { color: #E2E8F0 !important; }
h1, h2, h3, h4, h5, h6     { color: #E2E8F0 !important; }
p, li                       { color: #CBD5E1 !important; }
label, span                 { color: #CBD5E1 !important; }
.stCaption, small           { color: #94A3B8 !important; }

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #1E293B !important; color: #E2E8F0 !important;
    border: 1px solid #2A3A52 !important; border-radius: 8px !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder { color: #475569 !important; }

/* Selectboxes */
[data-baseweb="select"] > div              { background: #1E293B !important; border-color: #2A3A52 !important; }
[data-baseweb="select"] span               { color: #E2E8F0 !important; }
[data-baseweb="popover"] li                { background: #1E293B !important; color: #E2E8F0 !important; }
[data-baseweb="popover"] li:hover          { background: #28354A !important; }

/* File uploader */
[data-testid="stFileUploader"]           { background: #1E293B !important; border: 2px dashed #2A3A52 !important; border-radius: 10px !important; }
[data-testid="stFileUploaderDropzone"] * { color: #94A3B8 !important; }

/* Botones */
[data-testid="stBaseButton-primary"]              { background: #0D9488 !important; color: #fff !important; border: none !important; box-shadow: 0 2px 6px rgba(13,148,136,.4) !important; }
[data-testid="stBaseButton-primary"]:hover        { background: #0F766E !important; }
[data-testid="stBaseButton-secondary"]            { background: #1E293B !important; color: #E2E8F0 !important; border: 1px solid #2A3A52 !important; }
[data-testid="stDownloadButton-secondary"] button { background: #1E293B !important; color: #E2E8F0 !important; border: 1px solid #2A3A52 !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"]                     { background: #1E293B !important; border-bottom: 1px solid #2A3A52 !important; }
.stTabs [data-baseweb="tab"]                          { background: transparent !important; color: #94A3B8 !important; }
.stTabs [data-baseweb="tab"]:hover                    { color: #E2E8F0 !important; }
.stTabs [aria-selected="true"][data-baseweb="tab"]    { color: #2DD4BF !important; border-bottom: 2px solid #2DD4BF !important; }
.stTabs [data-baseweb="tab-panel"]                    { background: #0F172A !important; }

/* Expanders */
.streamlit-expanderHeader  { background: #1E293B !important; color: #E2E8F0 !important; border: 1px solid #2A3A52 !important; border-radius: 8px !important; }
.streamlit-expanderContent { background: #172033 !important; border: 1px solid #2A3A52 !important; border-top: none !important; }

/* Alertas */
[data-testid="stAlert"]   { background: #16243A !important; border: 1px solid #2A3A52 !important; }
[data-testid="stAlert"] * { color: #CBD5E1 !important; }

/* Separadores */
hr { border-color: #2A3A52 !important; }

/* ── Componentes custom (paleta dark) ── */
.legis-card {
    background: #1E293B; border: 1px solid #2A3A52;
    border-radius: 12px; padding: 1.2rem 1.5rem; margin-bottom: 0.75rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.35);
}
.legis-card-title { font-size:.73rem; text-transform:uppercase; letter-spacing:.1em; color:#94A3B8; margin-bottom:.3rem; }
.legis-card-value { font-size:1.65rem; font-weight:700; color:#E2E8F0; }

.badge-rojo     { background:#4A1010; color:#F28B82; border-radius:6px; padding:3px 12px; font-weight:600; font-size:.84rem; }
.badge-amarillo { background:#3D2500; color:#FFD966; border-radius:6px; padding:3px 12px; font-weight:600; font-size:.84rem; }
.badge-verde    { background:#0D2E1A; color:#81C995; border-radius:6px; padding:3px 12px; font-weight:600; font-size:.84rem; }
.badge-bloqueado  { background:#5C0A0A; color:#F28B82; border-radius:6px; padding:3px 14px; font-weight:700; font-size:.84rem; letter-spacing:.03em; }
.badge-mitigacion { background:#4A2D00; color:#FFD966; border-radius:6px; padding:3px 14px; font-weight:700; font-size:.84rem; letter-spacing:.03em; }
.badge-apto       { background:#092B18; color:#81C995; border-radius:6px; padding:3px 14px; font-weight:700; font-size:.84rem; letter-spacing:.03em; }

.dim-row   { display:flex; align-items:center; gap:12px; margin:5px 0; }
.dim-label { width:220px; font-size:.84rem; color:#CBD5E1; flex-shrink:0; }
.dim-bar-bg   { flex:1; background:#28354A; border-radius:4px; height:7px; min-width:40px; }
.dim-bar-fill { height:7px; border-radius:4px; }
.dim-pct { width:38px; text-align:right; font-size:.8rem; color:#94A3B8; flex-shrink:0; }

.cita-table-wrap { overflow-x:auto; -webkit-overflow-scrolling:touch; }
.cita-table { width:100%; border-collapse:collapse; font-size:.84rem; min-width:500px; }
.cita-table th { background:#1E293B; color:#94A3B8; padding:9px 10px; text-align:left; font-weight:600; border-bottom:2px solid #2A3A52; }
.cita-table td { padding:9px 10px; border-bottom:1px solid #2A3A52; vertical-align:top; color:#CBD5E1; }
.cita-url a { color:#2DD4BF; text-decoration:none; }
.cita-url a:hover { text-decoration:underline; }
.seccion-sep { border:none; border-top:1px solid #2A3A52; margin:1.5rem 0; }

/* ── Responsive mobile ── */
@media (max-width: 768px) {
    .main .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
    .legis-card { padding: .9rem 1rem; }
    .legis-card-value { font-size: 1.3rem; }
    .dim-label { width: 130px; font-size: .78rem; }
    .dim-pct   { width: 32px; font-size: .75rem; }
    .cita-table { font-size: .75rem; }
    .cita-table th, .cita-table td { padding: 6px 7px; }
}
@media (max-width: 480px) {
    .legis-card { padding: .75rem .85rem; }
    .legis-card-title { font-size: .68rem; }
    .legis-card-value { font-size: 1.15rem; }
    .dim-label { width: 100px; font-size: .73rem; }
    .dim-row   { gap: 8px; }
}
</style>
"""

_CSS_LIGHT = """
<style>
/* ── Override completo Streamlit dark → light ── */
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > .main,
.main .block-container      { background: #F8FAFC !important; }

[data-testid="stSidebar"],
[data-testid="stSidebar"] > div { background: #FFFFFF !important; border-right: 1px solid #E2E8F0; }

[data-testid="stHeader"]         { background: #FFFFFF !important; border-bottom: 1px solid #E2E8F0; }
footer                           { background: #F8FAFC !important; }

/* Tipografía */
body, html                { color: #0F172A !important; background: #F8FAFC !important; }
.stMarkdown, .stMarkdown * { color: #0F172A !important; }
h1, h2, h3, h4, h5, h6    { color: #0F172A !important; }
p, li                      { color: #334155 !important; }
label, span                { color: #334155 !important; }
.stCaption, small          { color: #64748B !important; }

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #FFFFFF !important; color: #0F172A !important;
    border: 1px solid #CBD5E1 !important; border-radius: 8px !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder { color: #94A3B8 !important; }

/* Selectboxes */
[data-baseweb="select"] > div              { background: #FFFFFF !important; border-color: #CBD5E1 !important; }
[data-baseweb="select"] span               { color: #0F172A !important; }
[data-baseweb="popover"] li                { background: #FFFFFF !important; color: #0F172A !important; }
[data-baseweb="popover"] li:hover          { background: #F1F5F9 !important; }

/* File uploader — override inner section también */
[data-testid="stFileUploader"],
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] > div,
[data-testid="stFileUploader"] > div > section { background: #F8FAFC !important; border: 2px dashed #CBD5E1 !important; border-radius: 10px !important; }
[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span { color: #475569 !important; }

/* Botones */
[data-testid="stBaseButton-primary"]              { background: #0D9488 !important; color: #fff !important; border: none !important; box-shadow: 0 2px 6px rgba(13,148,136,.35) !important; }
[data-testid="stBaseButton-primary"]:hover        { background: #0F766E !important; }
[data-testid="stBaseButton-secondary"]            { background: #FFFFFF !important; color: #334155 !important; border: 1px solid #CBD5E1 !important; }
[data-testid="stDownloadButton-secondary"] button { background: #FFFFFF !important; color: #334155 !important; border: 1px solid #CBD5E1 !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"]                     { background: #FFFFFF !important; border-bottom: 1px solid #E2E8F0 !important; }
.stTabs [data-baseweb="tab"]                          { background: transparent !important; color: #64748B !important; }
.stTabs [data-baseweb="tab"]:hover                    { color: #334155 !important; }
.stTabs [aria-selected="true"][data-baseweb="tab"]    { color: #0D9488 !important; border-bottom: 2px solid #0D9488 !important; }
.stTabs [data-baseweb="tab-panel"]                    { background: #F8FAFC !important; }

/* Expanders */
.streamlit-expanderHeader  { background: #FFFFFF !important; color: #334155 !important; border: 1px solid #E2E8F0 !important; border-radius: 8px !important; }
.streamlit-expanderContent { background: #F8FAFC !important; border: 1px solid #E2E8F0 !important; border-top: none !important; }

/* Alertas */
[data-testid="stAlert"]  { background: #F1F5F9 !important; color: #334155 !important; }
[data-testid="stAlert"] * { color: #334155 !important; }

/* Separadores */
hr { border-color: #E2E8F0 !important; }

/* ── Componentes custom (paleta light) ── */
.legis-card {
    background: #FFFFFF; border: 1px solid #E2E8F0;
    border-radius: 12px; padding: 1.2rem 1.5rem; margin-bottom: 0.75rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.legis-card-title { font-size:.73rem; text-transform:uppercase; letter-spacing:.1em; color:#64748B; margin-bottom:.3rem; }
.legis-card-value { font-size:1.65rem; font-weight:700; color:#0F172A; }

.badge-rojo     { background:#FEE2E2; color:#991B1B; border-radius:6px; padding:3px 12px; font-weight:600; font-size:.84rem; }
.badge-amarillo { background:#FEF3C7; color:#92400E; border-radius:6px; padding:3px 12px; font-weight:600; font-size:.84rem; }
.badge-verde    { background:#DCFCE7; color:#166534; border-radius:6px; padding:3px 12px; font-weight:600; font-size:.84rem; }
.badge-bloqueado  { background:#FEE2E2; color:#991B1B; border-radius:6px; padding:3px 14px; font-weight:700; font-size:.84rem; letter-spacing:.03em; }
.badge-mitigacion { background:#FEF3C7; color:#92400E; border-radius:6px; padding:3px 14px; font-weight:700; font-size:.84rem; letter-spacing:.03em; }
.badge-apto       { background:#DCFCE7; color:#166534; border-radius:6px; padding:3px 14px; font-weight:700; font-size:.84rem; letter-spacing:.03em; }

.dim-row   { display:flex; align-items:center; gap:12px; margin:5px 0; }
.dim-label { width:220px; font-size:.84rem; color:#475569; flex-shrink:0; }
.dim-bar-bg   { flex:1; background:#E2E8F0; border-radius:4px; height:7px; }
.dim-bar-fill { height:7px; border-radius:4px; }
.dim-pct { width:38px; text-align:right; font-size:.8rem; color:#64748B; }

.cita-table-wrap { overflow-x:auto; -webkit-overflow-scrolling:touch; }
.cita-table { width:100%; border-collapse:collapse; font-size:.84rem; min-width:500px; }
.cita-table th { background:#F1F5F9; color:#475569; padding:9px 10px; text-align:left; font-weight:600; border-bottom:2px solid #E2E8F0; }
.cita-table td { padding:9px 10px; border-bottom:1px solid #E2E8F0; vertical-align:top; color:#334155; }
.cita-url a { color:#0F766E; text-decoration:none; }
.cita-url a:hover { text-decoration:underline; }
.seccion-sep { border:none; border-top:1px solid #E2E8F0; margin:1.5rem 0; }

/* ── Responsive mobile ── */
@media (max-width: 768px) {
    .main .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
    .legis-card { padding: .9rem 1rem; }
    .legis-card-value { font-size: 1.3rem; }
    .dim-label { width: 130px; font-size: .78rem; }
    .dim-pct   { width: 32px; font-size: .75rem; }
    .cita-table { font-size: .75rem; }
    .cita-table th, .cita-table td { padding: 6px 7px; }
}
@media (max-width: 480px) {
    .legis-card { padding: .75rem .85rem; }
    .legis-card-title { font-size: .68rem; }
    .legis-card-value { font-size: 1.15rem; }
    .dim-label { width: 100px; font-size: .73rem; }
    .dim-row   { gap: 8px; }
}
</style>
"""


# ── Helpers ───────────────────────────────────────────────────────────────────

def _badge_semaforo(semaforo: str, idioma: str) -> str:
    s = semaforo.lower()
    clase = f"badge-{s}" if s in ("rojo", "amarillo", "verde") else "badge-amarillo"
    label = t(f"semaforo_{s}", idioma) if s in ("rojo", "amarillo", "verde") else semaforo.upper()
    return f'<span class="{clase}">{label}</span>'


def _badge_estado(estado: str) -> str:
    e = estado.upper()
    if "BLOQUEADO" in e:
        return f'<span class="badge-bloqueado">{e}</span>'
    if "MITIGACI" in e:
        return f'<span class="badge-mitigacion">{e}</span>'
    return f'<span class="badge-apto">{e}</span>'


def _barra_dimension(etiqueta: str, pct: int | None) -> str:
    valor = pct if pct is not None else 0
    color = "#EF4444" if valor >= 70 else "#F59E0B" if valor >= 40 else "#22C55E"
    return (
        f'<div class="dim-row">'
        f'<span class="dim-label">{etiqueta}</span>'
        f'<div class="dim-bar-bg"><div class="dim-bar-fill" style="width:{valor}%;background:{color}"></div></div>'
        f'<span class="dim-pct">{valor}%</span>'
        f'</div>'
    )


def _tarjeta(titulo: str, valor: str) -> str:
    return (
        f'<div class="legis-card">'
        f'<div class="legis-card-title">{titulo}</div>'
        f'<div class="legis-card-value">{valor}</div>'
        f'</div>'
    )


def _extraer_texto(archivo) -> str:
    """Extrae texto de un archivo subido (PDF, DOCX o TXT).

    Tolerante a fallos: si el archivo no tiene texto extraíble (p. ej. un PDF
    escaneado sin capa de texto) devuelve "" y la UI avisa, sin romper la app.
    """
    nombre = (getattr(archivo, "name", "") or "").lower()
    try:
        datos = archivo.read()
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
        st.error(f"Formato no soportado: {nombre}. Use PDF, DOCX o TXT, o pegue el texto.")
        return ""
    except Exception as exc:
        st.error(f"No se pudo leer el archivo: {exc}")
        return ""


# ── Tablero de resultados ─────────────────────────────────────────────────────

def _renderizar_tablero(resultado: dict, idioma: str) -> None:
    semaforo  = resultado.get("semaforo", "")
    puntaje   = resultado.get("puntaje", "—")
    indice    = resultado.get("indice_global", "—")
    estado    = resultado.get("estado", "—")
    nivel     = resultado.get("nivel_riesgo", "—")
    sector    = resultado.get("sector_detectado", "—")
    titulo    = resultado.get("titulo_proyecto", "")
    explicacion = resultado.get("explicacion", "")

    st.markdown(f"## {titulo}")
    if resultado.get("modo_respaldo"):
        st.warning(
            ":material/info: Análisis automático no disponible: se muestra un resultado "
            "preliminar por reglas y catálogo legal. Reintentá para el análisis completo."
        )
    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(_tarjeta(t("etiqueta_semaforo", idioma),
                             _badge_semaforo(semaforo, idioma)), unsafe_allow_html=True)
    with col2:
        st.markdown(_tarjeta(t("etiqueta_puntaje", idioma), f"{puntaje}/100"), unsafe_allow_html=True)
    with col3:
        st.markdown(_tarjeta(t("etiqueta_indice_global", idioma), f"{indice}/100"), unsafe_allow_html=True)
    with col4:
        st.markdown(_tarjeta(t("etiqueta_sector", idioma), sector), unsafe_allow_html=True)

    col_e, col_n = st.columns(2)
    with col_e:
        st.markdown(f"**{t('etiqueta_estado', idioma)}:** {_badge_estado(estado)}",
                    unsafe_allow_html=True)
    with col_n:
        st.markdown(f"**{t('etiqueta_puntaje', idioma)}:** {nivel}")

    if explicacion:
        st.info(explicacion)

    st.markdown('<hr class="seccion-sep">', unsafe_allow_html=True)

    tabs = st.tabs([
        t("seccion_dimensiones_nucleo", idioma),
        t("seccion_calidad", idioma),
        t("seccion_riesgos", idioma),
        t("seccion_citas", idioma),
        t("seccion_recomendaciones", idioma),
        t("seccion_veredicto", idioma),
    ])

    with tabs[0]:
        _NUCLEO = [
            ("dim_privacidad_datos","privacidad_datos"),("dim_seguridad_tecnica","seguridad_tecnica"),
            ("dim_transparencia","transparencia"),("dim_explicabilidad","explicabilidad"),
            ("dim_sesgo_equidad","sesgo_equidad"),("dim_supervision_humana","supervision_humana"),
            ("dim_cumplimiento_normativo","cumplimiento_normativo"),
            ("dim_impacto_social_ddhh","impacto_social_ddhh"),
            ("dim_gobernanza_datos","gobernanza_datos"),("dim_confiabilidad_sistema","confiabilidad_sistema"),
        ]
        nucleo = resultado.get("nucleo_seguridad_etica", {})
        st.markdown("".join(_barra_dimension(t(k, idioma), nucleo.get(d)) for k, d in _NUCLEO),
                    unsafe_allow_html=True)
        st.markdown(f"**{t('seccion_subpuntajes', idioma)}**")
        sub = resultado.get("subpuntajes", {})
        _SUB = [("dim_legal","legal"),("dim_tecnico","tecnico"),("dim_etico","etico"),("dim_gobernanza","gobernanza")]
        st.markdown("".join(_barra_dimension(t(k, idioma), sub.get(d)) for k, d in _SUB),
                    unsafe_allow_html=True)

    with tabs[1]:
        _CALIDAD = [
            ("dim_calidad_sistema","calidad_sistema"),("dim_gestion_riesgos","gestion_riesgos"),
            ("dim_uso_etico_ia","uso_etico_ia"),("dim_accesibilidad_inclusion","accesibilidad_inclusion"),
        ]
        calidad = resultado.get("calidad_sistema", {})
        if isinstance(calidad, dict):
            st.markdown("".join(_barra_dimension(t(k, idioma), calidad.get(d)) for k, d in _CALIDAD),
                        unsafe_allow_html=True)

    with tabs[2]:
        riesgos = resultado.get("riesgos", [])
        if not riesgos:
            st.write(t("nivel_bajo", idioma))
        for riesgo in riesgos:
            nivel_r = riesgo.get("nivel", "")
            color_r = "red" if "CRÍTICO" in nivel_r.upper() else "orange"
            with st.expander(f":{color_r}[{nivel_r}] — {riesgo.get('titulo', '')}"):
                st.markdown(f"**{t('riesgo_problema', idioma)}:** {riesgo.get('problema','')}")
                st.markdown(f"**{t('riesgo_descripcion', idioma)}:** {riesgo.get('riesgo','')}")
                recs = riesgo.get("recomendaciones", [])
                if recs:
                    st.markdown(f"**{t('riesgo_recomendaciones', idioma)}:**")
                    for r in recs:
                        st.markdown(f"- {r}")

    with tabs[3]:
        citas = resultado.get("citas", [])
        if not citas:
            st.write("—")
        else:
            filas_html = ""
            for cita in citas:
                url = cita.get("fuente_url", "")
                fuente = (f'<a href="{url}" target="_blank">{url[:55]}…</a>'
                          if url else t("cita_sin_url", idioma))
                filas_html += (
                    f"<tr><td><strong>{cita.get('norma','')}</strong></td>"
                    f"<td>{cita.get('detalle','')}</td>"
                    f"<td class='cita-url'>{fuente}</td>"
                    f"<td>{cita.get('riesgo_cumplimiento','')}</td></tr>"
                )
            st.markdown(
                f'<div class="cita-table-wrap"><table class="cita-table"><thead><tr>'
                f'<th>{t("cita_norma",idioma)}</th><th>{t("cita_detalle",idioma)}</th>'
                f'<th>{t("cita_fuente",idioma)}</th><th>{t("cita_riesgo",idioma)}</th>'
                f'</tr></thead><tbody>{filas_html}</tbody></table></div>',
                unsafe_allow_html=True,
            )

    with tabs[4]:
        recomendaciones = resultado.get("recomendaciones", {})
        for r in recomendaciones.get("alta", []):
            st.markdown(f"**:red[{t('rec_prioridad_alta', idioma).upper()}]** — {r}")
        for r in recomendaciones.get("media", []):
            st.markdown(f"**:orange[{t('rec_prioridad_media', idioma).upper()}]** — {r}")
        acciones = resultado.get("acciones_requeridas", [])
        if acciones:
            st.markdown(f"**{t('seccion_acciones', idioma)}:**")
            for a in acciones:
                st.markdown(f"- {a}")

    with tabs[5]:
        veredicto = resultado.get("veredicto", "—")
        color_v = "red" if ("BLOQUEADO" in estado.upper() or "NO APTO" in veredicto.upper()) else "green"
        st.markdown(f"### :{color_v}[{veredicto}]")
        if explicacion:
            st.markdown(explicacion)

    st.markdown('<hr class="seccion-sep">', unsafe_allow_html=True)

    try:
        ruta_docx = exportar(resultado, idioma)
        with open(ruta_docx, "rb") as f:
            st.download_button(
                label=f":material/download: {t('btn_descargar', idioma)}",
                data=f.read(),
                file_name="REIA_Informe.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
    except Exception as exc:
        st.warning(f"No se pudo generar el .docx: {exc}")


# ── Página principal ──────────────────────────────────────────────────────────

def main() -> None:
    st.set_page_config(
        page_title="REIA",
        page_icon=_LOGO if os.path.exists(_LOGO) else ":material/gavel:",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── Estado del toggle (clave del widget = fuente de verdad) ──────────────
    # Streamlit actualiza st.session_state["modo_oscuro"] ANTES de rerenderizar,
    # por lo que leerlo aquí da siempre el valor correcto post-click.
    if "modo_oscuro" not in st.session_state:
        st.session_state["modo_oscuro"] = True  # dark por defecto

    es_oscuro = st.session_state["modo_oscuro"]
    st.markdown(_CSS_DARK if es_oscuro else _CSS_LIGHT, unsafe_allow_html=True)

    # ── Sidebar ───────────────────────────────────────────────────────────────
    with st.sidebar:
        if os.path.exists(_LOGO):
            # Logo centrado a tamaño controlado (no use_container_width)
            col_l, col_c, col_r = st.columns([1, 4, 1])
            with col_c:
                st.image(_LOGO, width=150)
        else:
            st.markdown("### REIA")

        st.markdown("---")

        # Idioma actual: lo fija el selector de abajo (key="idioma_vis"). Lo leemos
        # antes para que también la etiqueta del toggle se traduzca. En el primer
        # render aún no existe en session_state, así que cae a 'es'.
        idioma = st.session_state.get("idioma_vis", "es")

        # Toggle dark/light — key="modo_oscuro" sincroniza session_state automáticamente
        _toggle_label = (f":material/dark_mode: {t('modo_oscuro', idioma)}" if es_oscuro
                         else f":material/light_mode: {t('modo_claro', idioma)}")
        st.toggle(_toggle_label, key="modo_oscuro")

        st.markdown("---")

        idioma = st.selectbox(
            t("selector_idioma", idioma),
            options=list(IDIOMAS.keys()),
            format_func=lambda c: IDIOMAS[c],
            key="idioma_vis",
        )

        pais_id = st.selectbox(
            t("selector_pais", idioma),
            options=list(PAISES.keys()),
            format_func=lambda c: PAISES[c],
            index=0,
        )

        st.markdown("---")
        st.caption(t("informe_advertencia", idioma))

    # ── Cabecera ──────────────────────────────────────────────────────────────
    st.markdown("# :material/gavel: REIA")
    st.caption(t("app_subtitulo", idioma))
    st.markdown("---")

    # ── Entrada del proyecto ──────────────────────────────────────────────────
    col_izq, col_der = st.columns([1, 1], gap="large")

    with col_izq:
        st.markdown(f"**:material/upload_file: {t('subir_pdf', idioma)}** · PDF · DOCX · TXT")
        archivo_pdf = st.file_uploader(
            t("subir_pdf", idioma),
            type=["pdf", "docx", "txt"],
            label_visibility="collapsed",
        )

    with col_der:
        st.markdown(f"**:material/edit_note: {t('pegar_texto', idioma)}**")
        texto_manual = st.text_area(
            t("pegar_texto", idioma),
            height=200,
            placeholder=t("placeholder_proyecto", idioma),
            label_visibility="collapsed",
        )

    texto_proyecto = ""
    if archivo_pdf is not None:
        texto_proyecto = _extraer_texto(archivo_pdf)
        if texto_proyecto:
            st.success(f":material/check_circle: Archivo leído ({len(texto_proyecto)} caracteres)")
        else:
            st.warning(
                ":material/warning: No se pudo extraer texto del archivo. "
                "Si es un PDF escaneado (imagen), pegá el texto del proyecto a la derecha."
            )
    if not texto_proyecto and texto_manual.strip():
        texto_proyecto = texto_manual.strip()

    # Límite de entrada: avisar y truncar antes de analizar (mantiene consistente
    # la clave de caché, que se calcula sobre el texto efectivamente analizado).
    if len(texto_proyecto) > MAX_CARACTERES_PROYECTO:
        st.warning(
            t("aviso_documento_largo", idioma).format(
                n=len(texto_proyecto), max=MAX_CARACTERES_PROYECTO
            )
        )
        texto_proyecto = texto_proyecto[:MAX_CARACTERES_PROYECTO]

    st.markdown("")
    boton = st.button(
        f":material/search: {t('btn_analizar', idioma)}",
        type="primary",
        use_container_width=True,
        disabled=not texto_proyecto,
    )

    if boton and texto_proyecto:
        inicio = time.monotonic()
        with st.spinner(t("cargando", idioma)):
            try:
                resultado = analizar(texto_proyecto, pais_id, idioma)
            except Exception as exc:
                st.error(f"{t('error_analisis', idioma)}: {exc}")
                return
            # Muletilla: si el resultado vino de caché (o muy rápido), igual
            # sostenemos la animación un mínimo para una experiencia consistente
            # y coherente con la cláusula de "mismo proyecto → mismo resultado".
            restante = _MIN_ANALISIS_SEG - (time.monotonic() - inicio)
            if restante > 0:
                time.sleep(restante)
        st.session_state["resultado"] = resultado
        st.session_state["idioma_resultado"] = idioma

    if "resultado" in st.session_state:
        res = st.session_state["resultado"]
        res["idioma"] = idioma
        _renderizar_tablero(res, idioma)


if __name__ == "__main__":
    main()
