"""
Genera 4 PDFs de demo con layouts completamente distintos.
Ejecutar desde la raiz del proyecto.
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    ListFlowable, ListItem, Table, TableStyle, KeepTogether,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

W, H = A4

# ── Registrar fuentes chinas ───────────────────────────────────────────────────
_YAHE = "MSYaHei"
_YAHB = "MSYaHei-Bold"
try:
    pdfmetrics.registerFont(TTFont(_YAHE, r"C:\Windows\Fonts\msyh.ttc",  subfontIndex=0))
    pdfmetrics.registerFont(TTFont(_YAHB, r"C:\Windows\Fonts\msyhbd.ttc", subfontIndex=0))
    _CJK_OK = True
except Exception:
    _CJK_OK = False

def _h(hex_str):
    if isinstance(hex_str, colors.Color): return hex_str
    return colors.HexColor(hex_str)

def _s(name, fn="Helvetica", fs=10, tc="#334155", ld=15, al=TA_JUSTIFY, **kw):
    return ParagraphStyle(name, fontName=fn, fontSize=fs,
                          textColor=_h(tc), leading=ld, alignment=al, **kw)

def _bl(text, sty, bc):
    return ListItem(Paragraph(text, sty), bulletColor=bc, leftIndent=14, bulletFontSize=7)

def _list(items, sty, bc):
    return ListFlowable([_bl(t, sty, bc) for t in items],
                        bulletType="bullet", leftIndent=18, spaceAfter=4)

def _hr(c, t=0.5, sb=4, sa=4):
    return HRFlowable(width="100%", thickness=t, color=_h(c), spaceAfter=sa, spaceBefore=sb)


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 1 — GUBERNAMENTAL (ESPAÑOL)
#  Layout: Split-header + secciones numeradas + timeline visual
# ══════════════════════════════════════════════════════════════════════════════
def pdf_gubernamental():
    AW = W - 4.4*cm
    doc = SimpleDocTemplate("pdf-proyectos/proyecto_gubernamental_es.pdf", pagesize=A4,
                            leftMargin=2.2*cm, rightMargin=2.2*cm,
                            topMargin=0, bottomMargin=2*cm)

    NAVY  = _h("#0F3460"); NAVY2 = _h("#1E3A8A"); GOLD  = _h("#F59E0B")
    GOLD2 = _h("#FEF3C7"); SLATE = _h("#334155"); MUTED = _h("#64748B")
    ICE   = _h("#EFF6FF"); BORDE = _h("#BFDBFE"); WHITE = colors.white

    p_body = _s("g_b", tc="#334155", spaceAfter=5)
    p_item = _s("g_i", tc="#334155", spaceAfter=2)
    p_num  = _s("g_n", fn="Helvetica-Bold", fs=28, tc="#1E3A8A", ld=32, al=TA_CENTER)
    p_nlbl = _s("g_nl", fn="Helvetica", fs=8, tc="#64748B", ld=11, al=TA_CENTER)

    story = []

    # ── Split header: izquierda oscura (título) | derecha clara (resumen) ────
    hdr_l_t = _s("hl_t", fn="Helvetica-Bold", fs=18, tc="#FFFFFF", ld=24, al=TA_LEFT)
    hdr_l_s = _s("hl_s", fn="Helvetica",      fs=9,  tc="#BFDBFE", ld=13, al=TA_LEFT)
    hdr_r_l = _s("hr_l", fn="Helvetica-Bold", fs=8,  tc="#64748B", ld=11, al=TA_LEFT)
    hdr_r_v = _s("hr_v", fn="Helvetica-Bold", fs=11, tc="#0F3460", ld=15, al=TA_LEFT)

    hdr = Table([
        [
            # Celda izquierda: título sobre fondo oscuro
            Table([
                [Paragraph("Sistema Nacional de\nIdentidad Digital Ciudadana", hdr_l_t)],
                [Spacer(1, 8)],
                [Paragraph("Estado Plurinacional de Bolivia", hdr_l_s)],
                [Paragraph("Ministerio de Gobierno · SEGIP", hdr_l_s)],
                [Paragraph("Proyecto Estratégico 2025–2027", hdr_l_s)],
            ], colWidths=[AW*0.5 - 6]),
            # Celda derecha: datos clave sobre fondo claro
            Table([
                [Paragraph("ORGANISMO EJECUTOR", hdr_r_l)],
                [Paragraph("Ministerio de Gobierno / SEGIP", hdr_r_v)],
                [Spacer(1, 6)],
                [Paragraph("ALCANCE TERRITORIAL", hdr_r_l)],
                [Paragraph("Nacional — 9 departamentos", hdr_r_v)],
                [Spacer(1, 6)],
                [Paragraph("PRESUPUESTO ESTIMADO", hdr_r_l)],
                [Paragraph("USD 4,2 millones", hdr_r_v)],
                [Spacer(1, 6)],
                [Paragraph("FASE ACTUAL", hdr_r_l)],
                [Paragraph("Diseño y licitación", hdr_r_v)],
            ], colWidths=[AW*0.5 - 6]),
        ]
    ], colWidths=[AW*0.5, AW*0.5])
    hdr.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (0, 0), NAVY2),
        ("BACKGROUND",   (1, 0), (1, 0), ICE),
        ("TOPPADDING",   (0, 0), (0, 0), 28),
        ("BOTTOMPADDING",(0, 0), (0, 0), 28),
        ("LEFTPADDING",  (0, 0), (0, 0), 22),
        ("RIGHTPADDING", (0, 0), (0, 0), 14),
        ("TOPPADDING",   (1, 0), (1, 0), 22),
        ("BOTTOMPADDING",(1, 0), (1, 0), 22),
        ("LEFTPADDING",  (1, 0), (1, 0), 18),
        ("RIGHTPADDING", (1, 0), (1, 0), 18),
        ("VALIGN",       (0, 0), (-1,-1), "TOP"),
        ("BOX",          (1, 0), (1, 0), 0.5, BORDE),
    ]))
    story.append(hdr)
    story.append(Spacer(1, 14))

    # ── Estadísticas clave (3 bloques de números) ─────────────────────────────
    stats = Table([
        [Paragraph("80%", p_num),
         Paragraph("72 h", p_num),
         Paragraph("9", p_num)],
        [Paragraph("trámites digitalizados al 2027", p_nlbl),
         Paragraph("tiempo máximo de respuesta", p_nlbl),
         Paragraph("departamentos cubiertos", p_nlbl)],
    ], colWidths=[AW/3]*3)
    stats.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), GOLD2),
        ("BOX",          (0,0),(-1,-1), 0.5, _h("#FDE68A")),
        ("LINEAFTER",    (0,0),(1,-1),  0.5, _h("#FDE68A")),
        ("TOPPADDING",   (0,0),(-1,-1), 12),
        ("BOTTOMPADDING",(0,0),(-1,-1), 10),
        ("ALIGN",        (0,0),(-1,-1), "CENTER"),
    ]))
    story.append(stats)
    story.append(Spacer(1, 16))

    def sec(n, titulo):
        s_n  = _s("sn", fn="Helvetica-Bold", fs=9,    tc="#F59E0B", ld=12, al=TA_LEFT)
        s_t  = _s("st", fn="Helvetica-Bold", fs=12.5, tc="#0F3460", ld=17, al=TA_LEFT)
        return KeepTogether([
            _hr("#BFDBFE", sb=6, sa=0),
            Spacer(1, 6),
            Table([[Paragraph(f"0{n}", s_n), Paragraph(titulo, s_t)]],
                  colWidths=[28, AW-28]),
            Spacer(1, 4),
        ])

    story.append(sec(1, "Descripción del proyecto"))
    story.append(Paragraph(
        "El Estado Plurinacional de Bolivia, a través del Ministerio de Gobierno y el SEGIP, "
        "propone un <b>Sistema Nacional de Identidad Digital Ciudadana</b> basado en IA para "
        "que los ciudadanos accedan a servicios del Estado de forma segura y remota. La "
        "verificación biométrica facial opera exclusivamente como comparación 1:1 con la base "
        "de datos del SEGIP y está sujeta a supervisión humana en toda decisión que afecte derechos.", p_body))

    story.append(sec(2, "Objetivos estratégicos"))
    story.append(_list([
        "Digitalizar el 80% de los trámites ciudadanos más demandados para 2027.",
        "Reducir tiempos de atención de 15 días promedio a menos de 72 horas.",
        "Garantizar acceso equitativo en zonas rurales con puntos de atención híbridos.",
        "Arquitectura de identidad digital soberana: datos almacenados íntegramente en Bolivia.",
        "Cumplir el marco normativo del Proyecto de Ley 178/2024-2025 (ARIA) sobre IA.",
    ], p_item, NAVY2))

    story.append(sec(3, "Componentes de inteligencia artificial"))
    story.append(_list([
        "<b>Verificación facial 1:1</b> — comparación puntual con foto del documento (no reconocimiento masivo).",
        "<b>Detección de documentos</b> — autenticidad de cédulas y pasaportes por visión artificial.",
        "<b>Clasificación de solicitudes</b> — enrutamiento automático a la unidad competente.",
        "<b>Detección de fraude</b> — alertas ante intentos de suplantación de identidad.",
        "<b>Asistente multilingüe</b> — atención en español, quechua y aymara.",
    ], p_item, GOLD))

    story.append(sec(4, "Garantías éticas y legales"))
    story.append(_list([
        "Toda decisión que afecte derechos individuales requiere revisión y firma de funcionario habilitado.",
        "Auditoría anual de los modelos de IA por comisión independiente.",
        "El sistema no realizará scoring social ni clasificación conductual de ciudadanos.",
        "Datos en infraestructura soberana boliviana; sin transferencia al exterior.",
        "El ciudadano puede solicitar revisión humana de cualquier decisión automatizada.",
    ], p_item, NAVY2))

    story.append(sec(5, "Cronograma"))
    fases = [
        [Paragraph("FASE", _s("th", fn="Helvetica-Bold", fs=8, tc="#FFFFFF", al=TA_LEFT)),
         Paragraph("PERÍODO",_s("th", fn="Helvetica-Bold", fs=8, tc="#FFFFFF", al=TA_LEFT)),
         Paragraph("ENTREGABLE",_s("th", fn="Helvetica-Bold", fs=8, tc="#FFFFFF", al=TA_LEFT))],
        ["Diseño técnico y licitación", "Ene – Jun 2025", "Pliego de especificaciones"],
        ["Desarrollo y pruebas piloto", "Jul 2025 – Mar 2026", "Piloto en La Paz y Cochabamba"],
        ["Expansión nacional", "Abr – Dic 2026", "9 departamentos operativos"],
        ["Evaluación y auditoría", "2027", "Informe de impacto certificado"],
    ]
    def _c(t): return Paragraph(t, _s("tc", fs=9, tc="#334155", ld=13, al=TA_LEFT))
    fases_p = [fases[0]] + [[_c(r[0]),_c(r[1]),_c(r[2])] for r in fases[1:]]
    t = Table(fases_p, colWidths=[AW*0.42, AW*0.28, AW*0.30])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,0), NAVY2), ("TEXTCOLOR",(0,0),(-1,0), colors.white),
        ("FONTNAME",      (0,0),(-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [ICE, colors.white]),
        ("GRID",          (0,0),(-1,-1), 0.4, BORDE),
        ("TOPPADDING",    (0,0),(-1,-1), 7), ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("LEFTPADDING",   (0,0),(-1,-1), 9), ("RIGHTPADDING", (0,0),(-1,-1), 9),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
    ]))
    story.append(t)

    # Footer
    story.append(Spacer(1, 18))
    story.append(_hr("#E2E8F0"))
    story.append(Spacer(1, 7))
    story.append(Paragraph(
        "Sistema Nacional de Identidad Digital Ciudadana  ·  Ministerio de Gobierno — SEGIP  ·  Bolivia 2025",
        _s("ft", fs=8, tc="#94A3B8", al=TA_CENTER, ld=11)))
    doc.build(story)
    print("OK proyecto_gubernamental_es.pdf")


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 2 — EMPRESARIAL MÉDICO (PORTUGUÊS)
#  Layout: Título minimalista centrado + secciones en cajas con fondo tintado
# ══════════════════════════════════════════════════════════════════════════════
def pdf_medico():
    AW = W - 4.4*cm
    doc = SimpleDocTemplate("pdf-proyectos/proyecto_medico_pt.pdf", pagesize=A4,
                            leftMargin=2.2*cm, rightMargin=2.2*cm,
                            topMargin=2.2*cm, bottomMargin=2*cm)

    TEAL  = _h("#0D9488"); TEAL2 = _h("#134E4A"); TEAL3 = _h("#CCFBF1")
    TEAL4 = _h("#F0FDFA"); BORDE = _h("#5EEAD4"); SLATE = _h("#334155")
    MUTED = _h("#64748B"); WHITE = colors.white

    p_body = _s("m_b", tc="#334155", spaceAfter=5, al=TA_JUSTIFY)
    p_item = _s("m_i", tc="#334155", spaceAfter=2)

    story = []

    # ── Cabecera minimalista centrada ─────────────────────────────────────────
    story.append(Paragraph(
        "MedIA",
        _s("m_logo", fn="Helvetica-Bold", fs=38, tc="#134E4A", ld=44, al=TA_CENTER)))
    story.append(Spacer(1, 4))
    # Línea de acento centrada
    ln = Table([[""]], colWidths=[6*cm])
    ln.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1), TEAL),
                             ("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
    story.append(Table([[ln]], colWidths=[AW],
                       style=[("ALIGN",(0,0),(-1,-1),"CENTER"),
                               ("TOPPADDING",(0,0),(-1,-1),0),
                               ("BOTTOMPADDING",(0,0),(-1,-1),0)]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Diagnóstico Assistido por Inteligência Artificial",
        _s("m_sub", fn="Helvetica", fs=13, tc="#0D9488", ld=18, al=TA_CENTER)))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "HealthTech Solutions S.A.  ·  Rede Hospitalar Privada  ·  Brasil 2025",
        _s("m_org", fn="Helvetica", fs=9, tc="#64748B", ld=13, al=TA_CENTER)))
    story.append(Spacer(1, 14))

    # ── Ficha inline (sin tabla, solo texto formateado) ───────────────────────
    ficha = Table([
        [Paragraph("EMPRESA", _s("fl", fn="Helvetica-Bold", fs=8, tc="#0D9488", al=TA_CENTER)),
         Paragraph("SETOR",   _s("fl", fn="Helvetica-Bold", fs=8, tc="#0D9488", al=TA_CENTER)),
         Paragraph("FASE",    _s("fl", fn="Helvetica-Bold", fs=8, tc="#0D9488", al=TA_CENTER)),
         Paragraph("INVESTIMENTO", _s("fl", fn="Helvetica-Bold", fs=8, tc="#0D9488", al=TA_CENTER))],
        [Paragraph("HealthTech Solutions S.A.", _s("fv", fs=10, tc="#134E4A", ld=14, al=TA_CENTER)),
         Paragraph("Saúde — Diagnóstico Clínico", _s("fv", fs=10, tc="#134E4A", ld=14, al=TA_CENTER)),
         Paragraph("MVP — Validação Clínica", _s("fv", fs=10, tc="#134E4A", ld=14, al=TA_CENTER)),
         Paragraph("R$ 8,5 milhões", _s("fv", fn="Helvetica-Bold", fs=11, tc="#134E4A", ld=14, al=TA_CENTER))],
    ], colWidths=[AW/4]*4)
    ficha.setStyle(TableStyle([
        ("TOPPADDING",   (0,0),(-1,-1), 8), ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ("LINEBELOW",    (0,0),(-1,0), 1.5, TEAL),
        ("LINEBELOW",    (0,1),(-1,1), 0.5, _h("#CCFBF1")),
        ("LINEAFTER",    (0,0),(2,-1), 0.5, _h("#CCFBF1")),
    ]))
    story.append(ficha)
    story.append(Spacer(1, 14))

    def box_sec(titulo, contenido_fn):
        """Sección dentro de caja con fondo tintado."""
        s_t = _s("bst", fn="Helvetica-Bold", fs=12, tc="#134E4A", ld=16, al=TA_LEFT)
        inner = [[Paragraph(titulo, s_t)], [Spacer(1, 6)]]
        elems = contenido_fn()
        for el in elems:
            inner.append([el])
        tbl = Table(inner, colWidths=[AW - 24])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0),(-1,-1), TEAL4),
            ("BACKGROUND", (0,0),(-1,0),  TEAL3),
            ("TOPPADDING",  (0,0),(-1,0), 10),
            ("BOTTOMPADDING",(0,0),(-1,0), 10),
            ("TOPPADDING",  (0,1),(-1,-1), 5),
            ("BOTTOMPADDING",(0,1),(-1,-1), 5),
            ("LEFTPADDING",  (0,0),(-1,-1), 14),
            ("RIGHTPADDING", (0,0),(-1,-1), 14),
            ("BOX",         (0,0),(-1,-1), 1, BORDE),
        ]))
        return KeepTogether([tbl, Spacer(1, 10)])

    story.append(box_sec("Descrição do projeto", lambda: [
        Paragraph("A <b>HealthTech Solutions S.A.</b> propõe o sistema <b>MedIA</b>, plataforma de "
                  "diagnóstico assistido por IA para hospitais e clínicas da rede privada brasileira. "
                  "O sistema apoia médicos especialistas na análise de imagens de radiologia, patologia "
                  "digital e exames laboratoriais, reduzindo o tempo de laudo e ampliando a cobertura "
                  "diagnóstica.", p_body),
        Paragraph("O MedIA atua exclusivamente como ferramenta de <b>apoio à decisão clínica</b>. "
                  "O diagnóstico final permanece sob responsabilidade exclusiva do médico habilitado, "
                  "em conformidade com as normas do CFM e a Resolução CFM nº 2.227/2018.", p_body),
    ]))

    story.append(box_sec("Funcionalidades principais", lambda: [
        _list([
            "<b>Análise radiológica</b> — detecção de nódulos pulmonares, fraturas e anomalias em RX e TC.",
            "<b>Patologia digital</b> — classificação de lâminas histológicas para triagem de neoplasias.",
            "<b>Triagem laboratorial</b> — identificação de padrões críticos em hemogramas e bioquímica.",
            "<b>Geração de pré-laudo</b> — rascunho estruturado para validação pelo médico responsável.",
            "<b>Alertas de urgência</b> — notificação em tempo real de achados com risco iminente.",
        ], p_item, TEAL),
    ]))

    story.append(box_sec("Dados de saúde e segurança", lambda: [
        Paragraph("Tratamento conforme <b>LGPD (Lei nº 13.709/2018)</b> e Resolução CFM nº 1.821/2007:", p_body),
        _list([
            "Imagens médicas (DICOM): radiografias, tomografias e ressonâncias magnéticas.",
            "Dados de identificação do paciente pseudonimizados no módulo de IA.",
            "Criptografia AES-256 em repouso · TLS 1.3 em trânsito · sem transferência ao exterior.",
            "Audit log imutável de todos os acessos e inferências realizadas.",
            "Conformidade IEC 62304 (software médico) e ISO 13485 (gestão da qualidade).",
        ], p_item, TEAL),
    ]))

    story.append(box_sec("Governança e indicadores esperados", lambda: [
        Paragraph("O sistema opera sob modelo <b>Assistive AI</b>: a IA nunca emite diagnóstico definitivo. "
                  "Comitê médico-técnico revisará o desempenho a cada 6 meses.", p_body),
        Table([
            [Paragraph("Indicador", _s("kh", fn="Helvetica-Bold", fs=9, tc="#134E4A")),
             Paragraph("Meta", _s("kh", fn="Helvetica-Bold", fs=9, tc="#134E4A", al=TA_CENTER))],
            ["Sensibilidade diagnóstica (nódulos)", "≥ 92%"],
            ["Tempo médio de laudo radiológico",    "< 4 horas"],
            ["Redução de incidentes por achado tardio", "– 35%"],
            ["Satisfação do médico usuário (NPS)",  "≥ 70"],
        ], colWidths=[AW-24-120, 110],
           style=[("FONTSIZE",(0,0),(-1,-1),9),("TEXTCOLOR",(0,0),(-1,-1),_h("#334155")),
                  ("LINEBELOW",(0,0),(-1,0),1,BORDE),("LINEBELOW",(0,1),(-1,-1),0.3,BORDE),
                  ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
                  ("ALIGN",(1,0),(-1,-1),"CENTER"),("FONTNAME",(1,1),(-1,-1),"Helvetica-Bold"),
                  ("TEXTCOLOR",(1,1),(-1,-1),TEAL2)]),
    ]))

    story.append(Spacer(1, 8))
    story.append(_hr("#CCFBF1"))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "MedIA — Diagnóstico Assistido por IA  ·  HealthTech Solutions S.A.  ·  Confidencial — Uso Interno  ·  Brasil 2025",
        _s("ft", fs=8, tc="#94A3B8", al=TA_CENTER, ld=11)))
    doc.build(story)
    print("OK proyecto_medico_pt.pdf")


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 3 — PIRAÍ (SUECO)
#  Layout: Minimalista — barra lateral verde + tipografía amplia + mucho espacio
# ══════════════════════════════════════════════════════════════════════════════
def pdf_pirai():
    # Márgenes especiales: izquierdo generoso para la barra lateral
    LM = 3.2*cm; RM = 2.0*cm
    AW = W - LM - RM
    doc = SimpleDocTemplate("pdf-proyectos/proyecto_pirai_sv.pdf", pagesize=A4,
                            leftMargin=LM, rightMargin=RM,
                            topMargin=2.4*cm, bottomMargin=2*cm)

    GRN  = _h("#166534"); GRN2 = _h("#14532D"); GRN3 = _h("#DCFCE7")
    GRN4 = _h("#BBF7D0"); AGUA = _h("#0369A1")
    SLATE = _h("#1E293B"); MUTED = _h("#64748B"); LGHT = _h("#F8FAFC")

    p_body = _s("r_b", tc="#1E293B", spaceAfter=5, al=TA_JUSTIFY, ld=16)
    p_item = _s("r_i", tc="#334155", spaceAfter=3, ld=15)

    story = []

    # ── HEADER: barra de color + título grande ─────────────────────────────
    # Línea verde gruesa en la parte superior
    story.append(Table([[""]], colWidths=[AW],
                       style=[("BACKGROUND",(0,0),(-1,-1),GRN),
                               ("TOPPADDING",(0,0),(-1,-1),5),
                               ("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    story.append(Spacer(1, 20))
    story.append(Paragraph("Projekt Piraí",
                            _s("r_t", fn="Helvetica-Bold", fs=32, tc="#14532D", ld=38, al=TA_LEFT)))
    story.append(Spacer(1, 2))
    story.append(Paragraph("AI-stödd miljöövervakning och restaurering av floden Piraí,\nSanta Cruz de la Sierra, Bolivia",
                            _s("r_st", fn="Helvetica", fs=13, tc="#166534", ld=18, al=TA_LEFT)))
    story.append(Spacer(1, 12))

    # ── Metadata inline (sin tabla) ────────────────────────────────────────
    meta_s = _s("rm", fn="Helvetica", fs=9, tc="#64748B", ld=14, al=TA_LEFT)
    meta_b = _s("rmb", fn="Helvetica-Bold", fs=9, tc="#14532D", ld=14, al=TA_LEFT)
    meta = Table([
        [Paragraph("Initiativtagare:", meta_s), Paragraph("Nordic Green Aid / GASC", meta_b),
         Paragraph("Finansiering:", meta_s),   Paragraph("SEK 12 miljoner", meta_b),
         Paragraph("Period:", meta_s),          Paragraph("2025–2027", meta_b)],
    ], colWidths=[70, 110, 60, 85, 40, 60])
    meta.setStyle(TableStyle([
        ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3),
        ("LEFTPADDING",(0,0),(-1,-1),0),
    ]))
    story.append(meta)
    story.append(Spacer(1, 6))
    # Línea divisoria delgada
    story.append(Table([[""]], colWidths=[AW],
                       style=[("BACKGROUND",(0,0),(-1,-1),GRN4),
                               ("TOPPADDING",(0,0),(-1,-1),1),
                               ("BOTTOMPADDING",(0,0),(-1,-1),1)]))
    story.append(Spacer(1, 14))

    def sec(titulo):
        """Título de sección con línea vertical verde a la izquierda."""
        s_t = _s("rs", fn="Helvetica-Bold", fs=12, tc="#14532D", ld=17)
        inner = Table([[""],[Paragraph(titulo, s_t)]], colWidths=[AW])
        bar = Table([[inner]], colWidths=[AW])
        bar.setStyle(TableStyle([
            ("LEFTPADDING",(0,0),(-1,-1), 10),
            ("LINEBEFORE", (0,0),(-1,-1), 3, GRN),
            ("TOPPADDING", (0,0),(-1,-1), 0),
            ("BOTTOMPADDING",(0,0),(-1,-1), 0),
        ]))
        return KeepTogether([bar, Spacer(1, 6)])

    story.append(sec("Projektbeskrivning"))
    story.append(Paragraph(
        "Floden <b>Piraí</b>, som rinner genom departementet Santa Cruz i östra Bolivia, "
        "har drabbats av allvarlig miljöförstöring till följd av okontrollerad urbanisering, "
        "jordbruksavrinning och industriella utsläpp. Återkommande översvämningar har orsakat "
        "humanitära kriser och förlust av biologisk mångfald längs hela flodkorridoren.", p_body))
    story.append(Paragraph(
        "Projektet <b>Piraí AI</b> implementerar ett realtidsövervakningssystem för flodens "
        "vattenkvalitet och ekosystemhälsa, med målet att förse beslutsfattare och lokalsamhällen "
        "med evidensbaserad data och verktyg för tidig varning.", p_body))

    story.append(Spacer(1, 4))
    story.append(sec("Projektmål"))
    story.append(_list([
        "Installera 24 IoT-sensorer längs flodkorridoren för kontinuerlig datainsamling.",
        "AI-modell för tidig översvämningsvarning med 72 timmars framförhållning (≥ 85% noggrannhet).",
        "Övervaka pH, turbiditet, löst syre och förekomst av tungmetaller i realtid.",
        "Satellitbaserad kartläggning av strandvegetation och ekosystemförändringar.",
        "Öppet dataportal tillgängligt för myndigheter, forskare och allmänheten (CC BY 4.0).",
        "Utbilda 50 lokala tekniker i drift och underhåll av systemet.",
    ], p_item, GRN))

    story.append(Spacer(1, 4))
    story.append(sec("Teknisk arkitektur"))
    story.append(Paragraph("Systemet består av tre integrerade lager:", p_body))
    story.append(_list([
        "<b>Insamlingslager</b> — IoT-sensorer + meteorologiska stationer + månatlig drönarkartläggning.",
        "<b>Behandlingslager</b> — Edge computing + molnbaserad datasjö (Apache Parquet / STAC).",
        "<b>AI-modelllager</b> — LSTM-nätverk för hydrologisk prognos · CNN för vegetationsanalys · "
        "anomalidetektion för föroreningshändelser.",
    ], p_item, GRN))

    story.append(Spacer(1, 4))
    story.append(sec("Förväntade resultat 2027"))
    res = Table([
        [Paragraph("Indikator", _s("rh", fn="Helvetica-Bold", fs=9, tc="#14532D")),
         Paragraph("Nuläge",    _s("rh", fn="Helvetica-Bold", fs=9, tc="#14532D", al=TA_CENTER)),
         Paragraph("Mål",       _s("rh", fn="Helvetica-Bold", fs=9, tc="#14532D", al=TA_CENTER))],
        ["Täckning vattenkvalitetsövervakning", "< 15%", "100%"],
        ["Noggrannhet översvämningsprognos", "—", "≥ 85%"],
        ["Återplanterade strandträd", "0", "15 000"],
        ["Minskning illegal dumpning", "ej mätt", "– 60%"],
        ["Utbildade lokala tekniker", "0", "50"],
    ], colWidths=[AW*0.55, AW*0.22, AW*0.23])
    res.setStyle(TableStyle([
        ("FONTSIZE",     (0,0),(-1,-1), 9), ("TEXTCOLOR",(0,0),(-1,-1),_h("#334155")),
        ("LINEBELOW",    (0,0),(-1,0), 1.5, GRN),
        ("LINEBELOW",    (0,1),(-1,-1), 0.3, GRN4),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [GRN3, colors.white]),
        ("TOPPADDING",   (0,0),(-1,-1), 6), ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LEFTPADDING",  (0,0),(-1,-1), 0), ("RIGHTPADDING",(0,0),(-1,-1), 4),
        ("ALIGN",        (1,0),(-1,-1), "CENTER"),
        ("FONTNAME",     (1,1),(-1,-1),"Helvetica-Bold"),
        ("TEXTCOLOR",    (1,1),(-1,-1), GRN2),
    ]))
    story.append(res)

    story.append(Spacer(1, 8))
    story.append(sec("Hållbarhet och lokalt ägarskap"))
    story.append(Paragraph(
        "Vid projektets avslut 2027 överlämnas systemet till <b>GASC</b> med fullständig teknisk "
        "dokumentation och öppen källkod. Driftskostnader täcks av kommunal budget (USD 45 000/år). "
        "Partnerskap med <b>UAGRM</b> säkerställer lokal forskningskapacitet och långsiktig förvaltning.", p_body))

    story.append(Spacer(1, 14))
    story.append(Table([[""]], colWidths=[AW],
                       style=[("BACKGROUND",(0,0),(-1,-1),GRN4),
                               ("TOPPADDING",(0,0),(-1,-1),1),
                               ("BOTTOMPADDING",(0,0),(-1,-1),1)]))
    story.append(Spacer(1, 7))
    story.append(Paragraph(
        "Projekt Piraí  ·  Nordic Green Aid / GASC  ·  Santa Cruz de la Sierra, Bolivia  ·  2025",
        _s("ft", fs=8, tc="#94A3B8", al=TA_CENTER, ld=11)))
    doc.build(story)
    print("OK proyecto_pirai_sv.pdf")


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 4 — ONG LAGO TITICACA (CHINO MANDARÍN)
#  Layout: Bloques alternos de color + hero grande + estadísticas visuales
# ══════════════════════════════════════════════════════════════════════════════
def pdf_titicaca():
    AW = W - 4.4*cm
    doc = SimpleDocTemplate("pdf-proyectos/proyecto_titicaca_zh.pdf", pagesize=A4,
                            leftMargin=2.2*cm, rightMargin=2.2*cm,
                            topMargin=0, bottomMargin=2*cm)

    AZUL  = _h("#0C4A6E"); AZUL2 = _h("#0369A1"); AZUL3 = _h("#E0F2FE")
    AZUL4 = _h("#BAE6FD"); CYAN  = _h("#06B6D4"); GOLD  = _h("#F59E0B")
    SLATE = _h("#1E293B"); MUTED = _h("#64748B"); WHITE = colors.white

    FN  = _YAHE if _CJK_OK else "Helvetica"
    FNB = _YAHB if _CJK_OK else "Helvetica-Bold"

    def p(text, fn=None, fs=10, tc="#334155", ld=16, al=TA_JUSTIFY, **kw):
        return Paragraph(text, _s(f"tk_{fs}_{tc}", fn=fn or FN, fs=fs,
                                   tc=tc, ld=ld, al=al, **kw))

    def bl(items, bc=AZUL2):
        s = _s("tk_i", fn=FN, fs=10, tc="#334155", ld=16, spaceAfter=2)
        return _list(items, s, bc)

    story = []

    # ── HERO: fondo azul profundo, título grande centrado ─────────────────────
    hero = Table([
        [p("提提卡卡湖人工智能\n生态保护项目", fn=FNB, fs=22, tc="#FFFFFF", ld=30, al=TA_CENTER)],
        [Spacer(1, 6)],
        [p("Proyecto IA Lago Titicaca", fn=FN, fs=12, tc="#BAE6FD", ld=17, al=TA_CENTER)],
        [p("天空之镜生态保护基金会  ·  玻利维亚 · 秘鲁  ·  2025–2028",
           fn=FN, fs=10, tc="#7DD3FC", ld=15, al=TA_CENTER)],
    ], colWidths=[AW])
    hero.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), AZUL),
        ("TOPPADDING",   (0,0),(-1,0), 30),
        ("BOTTOMPADDING",(0,0),(-1,0),  4),
        ("TOPPADDING",   (0,2),(-1,2),  8),
        ("BOTTOMPADDING",(0,2),(-1,2),  4),
        ("TOPPADDING",   (0,3),(-1,3),  2),
        ("BOTTOMPADDING",(0,3),(-1,3), 28),
        ("TOPPADDING",   (0,1),(-1,1),  0),
        ("BOTTOMPADDING",(0,1),(-1,1),  0),
        ("LEFTPADDING",  (0,0),(-1,-1), 24),
        ("RIGHTPADDING", (0,0),(-1,-1), 24),
    ]))
    story.append(hero)
    story.append(Spacer(1, 14))

    # ── Estadísticas visuales: 4 bloques de datos clave ──────────────────────
    def stat(num, lbl_zh, lbl_es):
        s_n = _s("tn", fn=FNB, fs=22, tc="#0C4A6E", ld=26, al=TA_CENTER)
        s_z = _s("tz", fn=FN,  fs=9,  tc="#0369A1", ld=13, al=TA_CENTER)
        s_e = _s("te", fn=FN,  fs=8,  tc="#64748B", ld=12, al=TA_CENTER)
        return Table([
            [Paragraph(num,    s_n)],
            [Paragraph(lbl_zh, s_z)],
            [Paragraph(lbl_es, s_e)],
        ], colWidths=[AW/4 - 4])

    stats_row = Table([[
        stat("8,400 m²", "面积覆盖", "km² cubiertos"),
        stat("36",       "传感器",   "sensores IoT"),
        stat("2,030 km", "海拔高度", "sobre el nivel del mar"),
        stat("USD 6.2M", "项目预算", "presupuesto total"),
    ]], colWidths=[AW/4]*4)
    stats_row.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), AZUL3),
        ("BOX",          (0,0),(-1,-1), 0.5, AZUL4),
        ("LINEAFTER",    (0,0),(2,-1), 0.5, AZUL4),
        ("TOPPADDING",   (0,0),(-1,-1), 12),
        ("BOTTOMPADDING",(0,0),(-1,-1), 12),
        ("ALIGN",        (0,0),(-1,-1), "CENTER"),
    ]))
    story.append(stats_row)
    story.append(Spacer(1, 16))

    def blk_sec(titulo_zh, titulo_es, contenido, bg=None):
        """Sección con bloque de título bilingüe."""
        s_zh = _s("bz", fn=FNB, fs=13, tc=AZUL,  ld=18, al=TA_LEFT)
        s_es = _s("be", fn=FN,  fs=9,  tc=AZUL2, ld=13, al=TA_LEFT)
        hdr = Table([
            [Paragraph(titulo_zh, s_zh)],
            [Paragraph(titulo_es, s_es)],
        ], colWidths=[AW])
        hdr.setStyle(TableStyle([
            ("BACKGROUND", (0,0),(-1,-1), bg or AZUL3),
            ("LEFTPADDING",(0,0),(-1,-1), 12),
            ("TOPPADDING", (0,0),(-1,0), 10),
            ("BOTTOMPADDING",(0,0),(-1,0), 2),
            ("TOPPADDING", (0,1),(-1,1), 2),
            ("BOTTOMPADDING",(0,1),(-1,1), 10),
            ("LINEBEFORE", (0,0),(-1,-1), 4, AZUL2),
        ]))
        elems = [hdr, Spacer(1, 8)]
        elems.extend(contenido)
        elems.append(Spacer(1, 10))
        return KeepTogether(elems)

    story.append(blk_sec(
        "项目背景与描述",
        "Antecedentes y descripción del proyecto",
        [
            p("提提卡卡湖（Lago Titicaca）是世界上海拔最高的可通航湖泊，位于玻利维亚与秘鲁边境，"
              "海拔3,812米，是安第斯文明的发源地和独特的生物多样性宝库。", al=TA_JUSTIFY),
            Spacer(1,5),
            p("<b>天空之镜生态保护基金会</b>联合玻利维亚和秘鲁两国环境当局，提出部署一套人工智能"
              "驱动的实时生态监测系统，旨在解决湖泊面临的水质恶化、湿地缩减和外来物种入侵等严峻问题。", al=TA_JUSTIFY),
        ]
    ))

    story.append(blk_sec(
        "项目目标",
        "Objetivos del proyecto",
        [bl([
            "在湖泊沿岸安装36个IoT水质传感器，实现全天候实时监测（pH值、溶解氧、浊度、重金属含量）。",
            "开发基于LSTM神经网络的洪水预警模型，提前72小时发出警报，精确率不低于88%。",
            "利用卫星图像和无人机分析湖岸芦苇（totora）湿地的分布变化与恢复进展。",
            "建立面向公众的开放数据平台，数据遵循CC BY 4.0协议免费开放给研究人员和政府机构。",
            "在玻利维亚和秘鲁两侧培训60名本地技术人员，确保项目长期可持续运营。",
            "与乌鲁族（Uru）和艾马拉族（Aymara）原住民社区合作，整合传统生态知识。",
        ])],
        bg=AZUL3
    ))

    story.append(blk_sec(
        "人工智能技术架构",
        "Arquitectura tecnológica de IA",
        [
            p("系统采用三层架构，确保数据主权和透明度：", al=TA_LEFT),
            Spacer(1, 4),
            bl([
                "<b>采集层</b> — IoT传感器网络 + 气象站 + 每月无人机航测，数据本地存储于玻利维亚和秘鲁服务器。",
                "<b>处理层</b> — 边缘计算节点 + 基于Apache Parquet的湖泊数据仓库 + STAC卫星数据目录。",
                "<b>AI模型层</b> — 水文预测模型（LSTM） · 污染事件异常检测 · 湿地植被变化分析（CNN）。",
            ]),
        ],
        bg=colors.white
    ))

    story.append(blk_sec(
        "伦理原则与数据保护",
        "Principios éticos y protección de datos",
        [bl([
            "系统仅采集环境数据，严格禁止对个人进行识别或监控。",
            "无人机图像经自动化算法处理，去除所有可识别个人的图像信息。",
            "原住民社区的传统知识经书面知情同意后整合，知识产权归社区所有。",
            "所有数据以开放格式存储于两国境内服务器，不向任何商业第三方转让。",
            "项目治理委员会由两国环境部门、NGO代表和原住民社区代表共同组成。",
        ])],
        bg=AZUL3
    ))

    # ── Tabla de resultados esperados ────────────────────────────────────────
    s_th = _s("tth", fn=FNB, fs=9, tc=WHITE, al=TA_CENTER, ld=13)
    s_td = _s("ttd", fn=FN,  fs=9, tc=SLATE, al=TA_CENTER, ld=13)
    s_tl = _s("ttl", fn=FN,  fs=9, tc=SLATE, al=TA_LEFT,   ld=13)
    tabla = Table([
        [Paragraph("预期成果指标 / Indicador", s_th),
         Paragraph("现状 / Situación actual",  s_th),
         Paragraph("目标 2028 / Meta",          s_th)],
        [Paragraph("水质监测覆盖率", s_tl), Paragraph("< 20%", s_td), Paragraph("100%", s_td)],
        [Paragraph("洪水预警精确率", s_tl), Paragraph("无系统预警", s_td), Paragraph("≥ 88%", s_td)],
        [Paragraph("芦苇湿地恢复面积", s_tl), Paragraph("0", s_td), Paragraph("850 公顷", s_td)],
        [Paragraph("培训本地技术人员", s_tl), Paragraph("0", s_td), Paragraph("60人 / 60 personas", s_td)],
        [Paragraph("非法排污事件减少", s_tl), Paragraph("未测量", s_td), Paragraph("– 55%", s_td)],
    ], colWidths=[AW*0.50, AW*0.25, AW*0.25])
    tabla.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,0), AZUL),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [AZUL3, colors.white]),
        ("GRID",          (0,0),(-1,-1), 0.4, AZUL4),
        ("TOPPADDING",    (0,0),(-1,-1), 7), ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("LEFTPADDING",   (0,0),(-1,-1), 9), ("RIGHTPADDING",(0,0),(-1,-1), 9),
        ("FONTNAME",      (1,1),(-1,-1), FNB), ("TEXTCOLOR",(1,1),(-1,-1), AZUL),
    ]))
    story.append(tabla)

    # Footer con banda de color
    story.append(Spacer(1, 14))
    foot = Table([
        [p("天空之镜生态保护基金会  ·  Lago Titicaca, Bolivia — Perú  ·  2025",
           fn=FN, fs=8, tc="#FFFFFF", ld=12, al=TA_CENTER)],
    ], colWidths=[AW])
    foot.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1), AZUL),
        ("TOPPADDING",(0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
    ]))
    story.append(foot)
    doc.build(story)
    print("OK proyecto_titicaca_zh.pdf")


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs("pdf-proyectos", exist_ok=True)
    pdf_gubernamental()
    pdf_medico()
    pdf_pirai()
    pdf_titicaca()
    print("\nLos 4 PDFs generados en pdf-proyectos/")

