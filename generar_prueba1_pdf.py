"""Genera pdf-proyectos/prueba1.pdf con diseño profesional."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    ListFlowable, ListItem, Table, TableStyle,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

# ── Paleta de colores ──────────────────────────────────────────────────────────
INDIGO      = colors.HexColor("#6366F1")   # acento principal
INDIGO_DARK = colors.HexColor("#4F46E5")
NAVY        = colors.HexColor("#0F172A")   # texto principal
SLATE       = colors.HexColor("#334155")   # texto secundario
SLATE_LIGHT = colors.HexColor("#64748B")   # etiquetas / muted
SURFACE     = colors.HexColor("#F1F5F9")   # fondo de secciones
WHITE       = colors.white
BORDER      = colors.HexColor("#E2E8F0")

W, H = A4

# ── Estilos ────────────────────────────────────────────────────────────────────
def _estilos():
    return {
        "titulo_doc": ParagraphStyle(
            "titulo_doc",
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=WHITE,
            leading=28,
            spaceAfter=0,
        ),
        "subtitulo_doc": ParagraphStyle(
            "subtitulo_doc",
            fontName="Helvetica",
            fontSize=11,
            textColor=colors.HexColor("#C7D2FE"),
            leading=16,
            spaceAfter=0,
        ),
        "seccion": ParagraphStyle(
            "seccion",
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=INDIGO_DARK,
            leading=18,
            spaceBefore=18,
            spaceAfter=6,
        ),
        "cuerpo": ParagraphStyle(
            "cuerpo",
            fontName="Helvetica",
            fontSize=10,
            textColor=SLATE,
            leading=15,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "item": ParagraphStyle(
            "item",
            fontName="Helvetica",
            fontSize=10,
            textColor=SLATE,
            leading=15,
        ),
        "etiqueta": ParagraphStyle(
            "etiqueta",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=SLATE_LIGHT,
            leading=13,
            spaceAfter=2,
            textTransform="uppercase",
        ),
        "valor_destacado": ParagraphStyle(
            "valor_destacado",
            fontName="Helvetica",
            fontSize=10.5,
            textColor=NAVY,
            leading=15,
            spaceAfter=4,
        ),
        "footer": ParagraphStyle(
            "footer",
            fontName="Helvetica",
            fontSize=8,
            textColor=SLATE_LIGHT,
            leading=12,
            alignment=TA_CENTER,
        ),
        "badge": ParagraphStyle(
            "badge",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=INDIGO,
            leading=13,
        ),
    }


def _bullet(texto: str, estilo) -> ListItem:
    return ListItem(
        Paragraph(texto, estilo),
        bulletColor=INDIGO,
        leftIndent=14,
        bulletFontSize=8,
    )


def _seccion_header(titulo: str, estilos) -> list:
    """Título de sección con línea acento izquierda simulada."""
    items = []
    items.append(Spacer(1, 4))
    # Línea horizontal sutil sobre el título
    items.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    items.append(Paragraph(titulo, estilos["seccion"]))
    return items


def generar():
    ruta = "pdf-proyectos/prueba1.pdf"
    doc = SimpleDocTemplate(
        ruta,
        pagesize=A4,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=0,          # el header lo manejamos manualmente
        bottomMargin=2 * cm,
    )
    estilos = _estilos()
    story = []

    # ── HEADER BANNER ─────────────────────────────────────────────────────────
    # Tabla de 1 celda con fondo indigo que ocupa todo el ancho
    ancho_util = W - 4.4 * cm
    header_data = [[
        Paragraph("Sistema Inteligente de Gestión de Servicios Municipales", estilos["titulo_doc"]),
    ]]
    sub_data = [[
        Paragraph("Gobierno Autónomo Municipal de Santa Cruz de la Sierra  ·  Propuesta Inicial — Piloto Municipal", estilos["subtitulo_doc"]),
    ]]
    banner = Table(
        [
            [Paragraph("Sistema Inteligente de Gestión de\nServicios Municipales", estilos["titulo_doc"])],
            [Paragraph(
                "Gobierno Autónomo Municipal de Santa Cruz de la Sierra  ·  Propuesta Inicial — Piloto Municipal",
                estilos["subtitulo_doc"],
            )],
        ],
        colWidths=[ancho_util],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), INDIGO),
        ("TOPPADDING",  (0, 0), (-1,  0), 28),
        ("BOTTOMPADDING",(0, 0), (-1, 0), 4),
        ("TOPPADDING",  (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 1),(-1, -1), 24),
        ("LEFTPADDING",  (0, 0), (-1, -1), 22),
        ("RIGHTPADDING", (0, 0), (-1, -1), 22),
    ]))
    story.append(banner)
    story.append(Spacer(1, 14))

    # ── FICHA RÁPIDA (tabla de metadatos) ─────────────────────────────────────
    ficha = Table(
        [
            [
                Paragraph("Sector", estilos["etiqueta"]),
                Paragraph("Fase", estilos["etiqueta"]),
                Paragraph("Ámbito", estilos["etiqueta"]),
            ],
            [
                Paragraph("Administración Pública", estilos["valor_destacado"]),
                Paragraph("Propuesta — evaluación piloto", estilos["valor_destacado"]),
                Paragraph("Municipal / Bolivia", estilos["valor_destacado"]),
            ],
        ],
        colWidths=[ancho_util / 3] * 3,
    )
    ficha.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), SURFACE),
        ("TOPPADDING",   (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
        ("LEFTPADDING",  (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("ROUNDEDCORNERS", [6]),
        ("BOX",          (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEAFTER",    (0, 0), (1, -1),  0.5, BORDER),
    ]))
    story.append(ficha)

    # ── DESCRIPCIÓN ───────────────────────────────────────────────────────────
    for el in _seccion_header("Descripción del proyecto", estilos):
        story.append(el)

    story.append(Paragraph(
        "El Gobierno Autónomo Municipal de Santa Cruz de la Sierra propone implementar un sistema "
        "digital basado en inteligencia artificial para mejorar la gestión de servicios públicos, "
        "reducir tiempos de respuesta y optimizar la asignación de recursos.",
        estilos["cuerpo"],
    ))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "La plataforma permitirá a los ciudadanos realizar solicitudes municipales de forma digital:",
        estilos["cuerpo"],
    ))
    story.append(ListFlowable(
        [
            _bullet("Reporte de baches en calles.", estilos["item"]),
            _bullet("Solicitud de recolección de basura.", estilos["item"]),
            _bullet("Reclamos sobre alumbrado público.", estilos["item"]),
            _bullet("Consulta de trámites municipales.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── USO DE IA ─────────────────────────────────────────────────────────────
    for el in _seccion_header("Uso de inteligencia artificial", estilos):
        story.append(el)

    story.append(Paragraph("La plataforma utilizará IA para:", estilos["cuerpo"]))
    story.append(ListFlowable(
        [
            _bullet("Clasificar automáticamente las solicitudes ciudadanas.", estilos["item"]),
            _bullet("Priorizar casos según urgencia y tipo.", estilos["item"]),
            _bullet("Asignar tareas a diferentes áreas municipales.", estilos["item"]),
            _bullet("Generar respuestas automáticas a ciudadanos.", estilos["item"]),
            _bullet("Analizar patrones de problemas urbanos.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── OBJETIVO ──────────────────────────────────────────────────────────────
    for el in _seccion_header("Objetivo", estilos):
        story.append(el)

    story.append(Paragraph(
        "Mejorar la eficiencia de los servicios municipales, reducir tiempos de respuesta y "
        "optimizar la asignación de recursos públicos mediante el uso de tecnología digital e "
        "inteligencia artificial.",
        estilos["cuerpo"],
    ))

    # ── ALCANCE ───────────────────────────────────────────────────────────────
    for el in _seccion_header("Alcance", estilos):
        story.append(el)

    story.append(Paragraph("El sistema será utilizado por:", estilos["cuerpo"]))
    story.append(ListFlowable(
        [
            _bullet("Ciudadanos del municipio.", estilos["item"]),
            _bullet("Funcionarios municipales.", estilos["item"]),
            _bullet("Áreas de mantenimiento urbano.", estilos["item"]),
            _bullet("Departamento de atención ciudadana.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── DATOS ─────────────────────────────────────────────────────────────────
    for el in _seccion_header("Datos que utilizará", estilos):
        story.append(el)

    story.append(ListFlowable(
        [
            _bullet("Ubicación geográfica de reportes ciudadanos.", estilos["item"]),
            _bullet("Descripción de problemas enviados por usuarios.", estilos["item"]),
            _bullet("Historial de solicitudes municipales.", estilos["item"]),
            _bullet("Categorías de servicios públicos.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── RIESGOS POTENCIALES ───────────────────────────────────────────────────
    for el in _seccion_header("Riesgos potenciales identificados", estilos):
        story.append(el)

    story.append(ListFlowable(
        [
            _bullet("Posible exposición de datos personales de ciudadanos.", estilos["item"]),
            _bullet("Errores en la clasificación automática de solicitudes.", estilos["item"]),
            _bullet("Dependencia de sistemas digitales para atención ciudadana.", estilos["item"]),
            _bullet("Posibles sesgos en la priorización de casos.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── IMPACTO ESPERADO ──────────────────────────────────────────────────────
    for el in _seccion_header("Impacto esperado", estilos):
        story.append(el)

    story.append(ListFlowable(
        [
            _bullet("Reducción del tiempo de respuesta municipal.", estilos["item"]),
            _bullet("Mayor transparencia en la gestión pública.", estilos["item"]),
            _bullet("Mejor distribución de recursos urbanos.", estilos["item"]),
            _bullet("Mayor participación ciudadana.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── CONSIDERACIONES ÉTICAS ────────────────────────────────────────────────
    for el in _seccion_header("Consideraciones éticas", estilos):
        story.append(el)

    story.append(Paragraph("El sistema deberá garantizar:", estilos["cuerpo"]))
    story.append(ListFlowable(
        [
            _bullet("Protección de datos personales.", estilos["item"]),
            _bullet("Transparencia en decisiones automatizadas.", estilos["item"]),
            _bullet("Supervisión humana en decisiones críticas.", estilos["item"]),
            _bullet("Accesibilidad para todos los ciudadanos.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── TECNOLOGÍAS ───────────────────────────────────────────────────────────
    for el in _seccion_header("Tecnologías propuestas", estilos):
        story.append(el)

    story.append(ListFlowable(
        [
            _bullet("Plataforma web y móvil.", estilos["item"]),
            _bullet("Sistema de inteligencia artificial para clasificación de texto.", estilos["item"]),
            _bullet("Base de datos municipal centralizada.", estilos["item"]),
            _bullet("Módulo de geolocalización de reportes.", estilos["item"]),
        ],
        bulletType="bullet",
        leftIndent=18,
        spaceAfter=4,
    ))

    # ── FOOTER ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Documento de propuesta técnica  ·  Gobierno Autónomo Municipal de Santa Cruz de la Sierra  ·  2025",
        estilos["footer"],
    ))

    doc.build(story)
    print(f"PDF generado: {ruta}")


if __name__ == "__main__":
    generar()
