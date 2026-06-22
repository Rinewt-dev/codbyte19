"""Genera los 3 PDFs de demo para REIA."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    ListFlowable, ListItem, Table, TableStyle, KeepTogether,
)

W, H = A4


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS REUTILIZABLES
# ══════════════════════════════════════════════════════════════════════════════

def _hex(h): return colors.HexColor(h)

def _estilo(nombre, **kw):
    defaults = dict(fontName="Helvetica", fontSize=10, leading=15,
                    textColor=_hex("#334155"), alignment=TA_JUSTIFY)
    defaults.update(kw)
    return ParagraphStyle(nombre, **defaults)

def _bullet_item(texto, estilo_item, color_bullet):
    return ListItem(
        Paragraph(texto, estilo_item),
        bulletColor=color_bullet,
        leftIndent=16,
        bulletFontSize=8,
    )

def _bullets(items, estilo_item, color_bullet):
    return ListFlowable(
        [_bullet_item(t, estilo_item, color_bullet) for t in items],
        bulletType="bullet",
        leftIndent=20,
        spaceAfter=4,
    )

def _sep(color):
    return HRFlowable(width="100%", thickness=0.5, color=color, spaceAfter=0, spaceBefore=0)

def _header_banner(titulo, subtitulo, color_bg, color_sub, ancho):
    """Banner de cabecera con fondo de color."""
    s_titulo = _estilo("hdr_t", fontName="Helvetica-Bold", fontSize=20, leading=26,
                        textColor=colors.white, alignment=TA_LEFT)
    s_sub    = _estilo("hdr_s", fontName="Helvetica", fontSize=10, leading=14,
                        textColor=color_sub, alignment=TA_LEFT)
    tbl = Table(
        [[Paragraph(titulo, s_titulo)], [Paragraph(subtitulo, s_sub)]],
        colWidths=[ancho],
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), color_bg),
        ("TOPPADDING",   (0, 0), (-1,  0), 26),
        ("BOTTOMPADDING",(0, 0), (-1,  0),  4),
        ("TOPPADDING",   (0, 1), (-1, -1),  4),
        ("BOTTOMPADDING",(0, 1), (-1, -1), 22),
        ("LEFTPADDING",  (0, 0), (-1, -1), 22),
        ("RIGHTPADDING", (0, 0), (-1, -1), 22),
    ]))
    return tbl

def _ficha(cols, vals, ancho, color_bg, color_borde, color_label, color_val):
    """Tabla de metadatos (etiquetas + valores)."""
    n = len(cols)
    s_lbl = _estilo("ficha_l", fontName="Helvetica-Bold", fontSize=8,
                     textColor=color_label, leading=12, alignment=TA_LEFT)
    s_val = _estilo("ficha_v", fontName="Helvetica", fontSize=10,
                     textColor=color_val,   leading=14, alignment=TA_LEFT)
    tbl = Table(
        [[Paragraph(c, s_lbl) for c in cols],
         [Paragraph(v, s_val) for v in vals]],
        colWidths=[ancho / n] * n,
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), color_bg),
        ("BOX",          (0, 0), (-1, -1), 0.5, color_borde),
        ("LINEAFTER",    (0, 0), (n-2, -1), 0.5, color_borde),
        ("TOPPADDING",   (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
        ("LEFTPADDING",  (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    return tbl

def _seccion(titulo, color_titulo, color_linea):
    s = _estilo("sec", fontName="Helvetica-Bold", fontSize=12.5, leading=17,
                 textColor=color_titulo, spaceBefore=2, spaceAfter=5, alignment=TA_LEFT)
    return KeepTogether([
        Spacer(1, 6),
        _sep(color_linea),
        Spacer(1, 8),
        Paragraph(titulo, s),
    ])

def _parrafo(texto, color=None):
    c = _hex(color) if color else _hex("#334155")
    return Paragraph(texto, _estilo("p", textColor=c, spaceAfter=5))

def _footer(texto, color):
    s = _estilo("ftr", fontName="Helvetica", fontSize=8,
                 textColor=_hex(color), alignment=TA_CENTER, leading=11)
    return [Spacer(1, 18), _sep(_hex(color)), Spacer(1, 7), Paragraph(texto, s)]

def _doc(ruta, ancho_util):
    return SimpleDocTemplate(
        ruta, pagesize=A4,
        leftMargin=2.2*cm, rightMargin=2.2*cm,
        topMargin=0, bottomMargin=2*cm,
    ), ancho_util


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 1 — GUBERNAMENTAL (ESPAÑOL)
#  "Sistema Nacional de Identidad Digital — Estado Plurinacional de Bolivia"
# ══════════════════════════════════════════════════════════════════════════════

def pdf_gubernamental():
    AW = W - 4.4*cm
    doc = SimpleDocTemplate(
        "pdf-proyectos/proyecto_gubernamental.pdf", pagesize=A4,
        leftMargin=2.2*cm, rightMargin=2.2*cm, topMargin=0, bottomMargin=2*cm,
    )

    AZUL    = _hex("#1D4ED8")
    AZUL_DK = _hex("#1E3A8A")
    AZUL_LT = _hex("#EFF6FF")
    BORDE   = _hex("#BFDBFE")
    SLATE   = _hex("#334155")
    NAVY    = _hex("#0F172A")
    MUTED   = _hex("#64748B")
    SUB_CLR = _hex("#BFDBFE")

    s_item = _estilo("gov_item", textColor=SLATE, spaceAfter=2)

    story = []

    # Banner
    story.append(_header_banner(
        "Sistema Nacional de Identidad\nDigital Ciudadana",
        "Estado Plurinacional de Bolivia  ·  Ministerio de Gobierno  ·  Proyecto Estratégico 2025–2027",
        AZUL_DK, SUB_CLR, AW,
    ))
    story.append(Spacer(1, 12))

    # Ficha
    story.append(_ficha(
        ["ORGANISMO EJECUTOR", "ALCANCE TERRITORIAL", "FASE ACTUAL", "PRESUPUESTO ESTIMADO"],
        ["Ministerio de Gobierno / SEGIP", "Nacional — 9 departamentos", "Diseño y licitación", "USD 4.2 millones"],
        AW, AZUL_LT, BORDE, MUTED, NAVY,
    ))

    # Descripción
    story.append(_seccion("Descripción del proyecto", AZUL, BORDE))
    story.append(_parrafo(
        "El Estado Plurinacional de Bolivia, a través del Ministerio de Gobierno y el Servicio General "
        "de Identificación Personal (SEGIP), propone la implementación de un <b>Sistema Nacional de "
        "Identidad Digital Ciudadana</b> basado en inteligencia artificial. El sistema permitirá a los "
        "ciudadanos bolivianos acceder a servicios del Estado de forma segura, remota y verificable, "
        "eliminando la necesidad de presencia física para trámites administrativos de alta demanda."
    ))
    story.append(_parrafo(
        "La solución integrará un módulo de verificación biométrica facial para autenticación de "
        "identidad, limitado a la comparación con la base de datos del SEGIP y sujeto a supervisión "
        "humana obligatoria en toda decisión que afecte derechos ciudadanos."
    ))

    # Objetivos
    story.append(_seccion("Objetivos estratégicos", AZUL, BORDE))
    story.append(_bullets([
        "Digitalizar el 80% de los trámites ciudadanos más demandados para el año 2027.",
        "Reducir los tiempos de atención de 15 días promedio a menos de 72 horas.",
        "Garantizar acceso equitativo en zonas rurales mediante puntos de atención híbridos.",
        "Establecer una arquitectura de identidad digital soberana, con datos almacenados en Bolivia.",
        "Cumplir con el marco normativo del Proyecto de Ley 178/2024-2025 (ARIA) sobre IA.",
    ], s_item, AZUL))

    # Componentes IA
    story.append(_seccion("Componentes de inteligencia artificial", AZUL, BORDE))
    story.append(_parrafo("El sistema incorpora los siguientes módulos de IA, todos sujetos a auditoría periódica:"))
    story.append(_bullets([
        "<b>Verificación facial:</b> comparación 1:1 con foto del documento de identidad (no reconocimiento en masa).",
        "<b>Detección de documentos:</b> autenticidad de cédulas y pasaportes mediante visión artificial.",
        "<b>Clasificación de solicitudes:</b> enrutamiento automático a la unidad competente.",
        "<b>Detección de fraude:</b> alertas sobre intentos de suplantación de identidad.",
        "<b>Chatbot de asistencia:</b> orientación ciudadana en español, quechua y aymara.",
    ], s_item, AZUL))

    # Datos personales
    story.append(_seccion("Datos personales tratados", AZUL, BORDE))
    story.append(_bullets([
        "Imagen facial (tratamiento puntual en tiempo real; no se almacena en el sistema de IA).",
        "Número de cédula de identidad y datos del SEGIP (base de datos soberana).",
        "Tipo y historial de trámites realizados (anonimizado para estadísticas).",
        "Geolocalización aproximada (solo con consentimiento expreso del ciudadano).",
    ], s_item, AZUL))

    # Garantías éticas
    story.append(_seccion("Garantías éticas y legales", AZUL, BORDE))
    story.append(_bullets([
        "Toda decisión que afecte derechos individuales requiere revisión y firma de funcionario habilitado.",
        "Los modelos de IA serán auditados anualmente por una comisión independiente.",
        "El sistema no realizará scoring social ni clasificación conductual de ciudadanos.",
        "Los datos permanecen en infraestructura soberana boliviana; no se transfieren al exterior.",
        "El ciudadano puede solicitar revisión humana de cualquier decisión automatizada.",
        "Se implementa un Registro de Actividades de Tratamiento conforme a normativa vigente.",
    ], s_item, AZUL))

    # Cronograma
    story.append(_seccion("Cronograma de implementación", AZUL, BORDE))
    fases = [
        ["Fase", "Período", "Entregable"],
        ["Diseño técnico y licitación", "Ene – Jun 2025", "Pliego de especificaciones"],
        ["Desarrollo y pruebas piloto", "Jul 2025 – Mar 2026", "Piloto en La Paz y Cochabamba"],
        ["Expansión nacional", "Abr – Dic 2026", "9 departamentos operativos"],
        ["Evaluación y ajuste", "2027", "Informe de impacto y auditoría"],
    ]
    tbl_c = Table(fases, colWidths=[AW*0.42, AW*0.28, AW*0.30])
    tbl_c.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1,  0), AZUL_DK),
        ("TEXTCOLOR",     (0, 0), (-1,  0), colors.white),
        ("FONTNAME",      (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("BACKGROUND",    (0, 1), (-1, -1), AZUL_LT),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [AZUL_LT, colors.white]),
        ("GRID",          (0, 0), (-1, -1), 0.4, BORDE),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 9),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 9),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("TEXTCOLOR",     (0, 1), (-1, -1), SLATE),
    ]))
    story.append(tbl_c)

    for el in _footer(
        "Sistema Nacional de Identidad Digital Ciudadana  ·  Ministerio de Gobierno — SEGIP  ·  Estado Plurinacional de Bolivia  ·  2025",
        "#94A3B8",
    ):
        story.append(el)

    doc.build(story)
    print("OK proyecto_gubernamental.pdf")


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 2 — EMPRESARIAL MÉDICO (PORTUGUÊS)
#  "MedIA — Diagnóstico Assistido por Inteligência Artificial"
# ══════════════════════════════════════════════════════════════════════════════

def pdf_medico():
    AW = W - 4.4*cm
    doc = SimpleDocTemplate(
        "pdf-proyectos/proyecto_medico.pdf", pagesize=A4,
        leftMargin=2.2*cm, rightMargin=2.2*cm, topMargin=0, bottomMargin=2*cm,
    )

    TEAL    = _hex("#0F766E")
    TEAL_DK = _hex("#134E4A")
    TEAL_LT = _hex("#F0FDFA")
    BORDE   = _hex("#99F6E4")
    SLATE   = _hex("#334155")
    NAVY    = _hex("#0F172A")
    MUTED   = _hex("#64748B")
    SUB_CLR = _hex("#CCFBF1")

    s_item = _estilo("med_item", textColor=SLATE, spaceAfter=2)

    story = []

    story.append(_header_banner(
        "MedIA — Diagnóstico Assistido\npor Inteligência Artificial",
        "HealthTech Solutions S.A.  ·  Projeto Empresarial — Rede Hospitalar Privada  ·  Brasil 2025",
        TEAL_DK, SUB_CLR, AW,
    ))
    story.append(Spacer(1, 12))

    story.append(_ficha(
        ["EMPRESA PROPONENTE", "SETOR", "FASE DO PROJETO", "INVESTIMENTO"],
        ["HealthTech Solutions S.A.", "Saúde — Diagnóstico Clínico", "MVP — Validação Clínica", "R$ 8,5 milhões"],
        AW, TEAL_LT, BORDE, MUTED, NAVY,
    ))

    story.append(_seccion("Descrição do projeto", TEAL, BORDE))
    story.append(_parrafo(
        "A <b>HealthTech Solutions S.A.</b> propõe o desenvolvimento e implantação do sistema <b>MedIA</b>, "
        "uma plataforma de diagnóstico assistido por inteligência artificial destinada a hospitais e "
        "clínicas da rede privada brasileira. O sistema apoia médicos especialistas na análise de "
        "imagens de radiologia, patologia digital e exames laboratoriais, reduzindo o tempo de laudo "
        "e ampliando a cobertura diagnóstica em regiões com escassez de especialistas."
    ))
    story.append(_parrafo(
        "O MedIA atua exclusivamente como ferramenta de apoio à decisão clínica. O diagnóstico final "
        "e a prescrição permanecem sob responsabilidade exclusiva do médico habilitado, em conformidade "
        "com as normas do Conselho Federal de Medicina (CFM) e a Resolução CFM nº 2.227/2018."
    ))

    story.append(_seccion("Funcionalidades principais", TEAL, BORDE))
    story.append(_bullets([
        "<b>Análise de imagens radiológicas:</b> detecção de nódulos pulmonares, fraturas e anomalias em RX e TC.",
        "<b>Patologia digital:</b> classificação de lâminas histológicas para triagem de neoplasias.",
        "<b>Triagem laboratorial:</b> identificação de padrões críticos em hemogramas e bioquímica.",
        "<b>Geração de pré-laudo:</b> rascunho estruturado para revisão e validação pelo médico.",
        "<b>Alertas de urgência:</b> notificação em tempo real de achados com risco iminente.",
        "<b>Dashboard clínico:</b> painel unificado com histórico do paciente e evolução temporal.",
    ], s_item, TEAL))

    story.append(_seccion("Dados de saúde tratados", TEAL, BORDE))
    story.append(_parrafo(
        "O sistema processa dados pessoais sensíveis de saúde conforme a Lei Geral de Proteção de "
        "Dados Pessoais (LGPD — Lei nº 13.709/2018) e a Resolução CFM nº 1.821/2007 sobre prontuário eletrônico:"
    ))
    story.append(_bullets([
        "Imagens médicas (DICOM): radiografias, tomografias e ressonâncias.",
        "Lâminas digitalizadas de biópsia e citologia.",
        "Resultados laboratoriais e séries temporais de exames.",
        "Dados de identificação do paciente (pseudonimizados no módulo de IA).",
        "Metadados clínicos: idade, sexo, histórico de doenças e medicações relevantes.",
    ], s_item, TEAL))

    story.append(_seccion("Arquitetura e segurança", TEAL, BORDE))
    story.append(_bullets([
        "Implantação em nuvem privada (on-premise) dentro da infraestrutura hospitalar.",
        "Criptografia AES-256 em repouso e TLS 1.3 em trânsito para todos os dados.",
        "Separação estrita entre módulo de IA e banco de dados de identificação (pseudonimização).",
        "Registro de auditoria imutável (audit log) de todos os acessos e inferências realizadas.",
        "Sem transferência de dados para servidores fora do território brasileiro.",
        "Conformidade com normas IEC 62304 (software médico) e ISO 13485 (gestão da qualidade).",
    ], s_item, TEAL))

    story.append(_seccion("Governança e supervisão médica", TEAL, BORDE))
    story.append(_parrafo(
        "O sistema MedIA opera sob um modelo de <b>IA de suporte à decisão (Assistive AI)</b>, "
        "em que a IA nunca emite diagnóstico definitivo de forma autônoma. O fluxo de trabalho garante:"
    ))
    story.append(_bullets([
        "O médico responsável sempre visualiza e valida o pré-laudo antes de liberá-lo ao paciente.",
        "O sistema exibe o nível de confiança do modelo e os achados que fundamentaram a sugestão.",
        "Em casos de baixa confiança (<70%), o sistema sinaliza explicitamente a necessidade de revisão especializada.",
        "Um comitê médico-técnico revisará o desempenho do modelo a cada 6 meses.",
        "Os pacientes serão informados sobre o uso de IA no processo diagnóstico (consentimento informado).",
    ], s_item, TEAL))

    story.append(_seccion("Indicadores de desempenho esperados", TEAL, BORDE))
    kpis = [
        ["Indicador", "Linha de Base", "Meta (12 meses)"],
        ["Sensibilidade diagnóstica (nódulos pulm.)", "—", "≥ 92%"],
        ["Especificidade", "—", "≥ 88%"],
        ["Tempo médio de laudo radiológico", "48 horas", "< 4 horas"],
        ["Redução de incidentes por achado tardio", "—", "- 35%"],
        ["Satisfação do médico usuário (NPS)", "—", "≥ 70"],
    ]
    tbl_k = Table(kpis, colWidths=[AW*0.48, AW*0.24, AW*0.28])
    tbl_k.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1,  0), TEAL_DK),
        ("TEXTCOLOR",     (0, 0), (-1,  0), colors.white),
        ("FONTNAME",      (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [TEAL_LT, colors.white]),
        ("GRID",          (0, 0), (-1, -1), 0.4, BORDE),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 9),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 9),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("TEXTCOLOR",     (0, 1), (-1, -1), SLATE),
        ("ALIGN",         (1, 0), (-1, -1), "CENTER"),
    ]))
    story.append(tbl_k)

    for el in _footer(
        "MedIA — Diagnóstico Assistido por IA  ·  HealthTech Solutions S.A.  ·  Confidencial — Uso Interno  ·  Brasil 2025",
        "#94A3B8",
    ):
        story.append(el)

    doc.build(story)
    print("OK proyecto_medico.pdf")


# ══════════════════════════════════════════════════════════════════════════════
#  PDF 3 — PROYECTO RÍO PIRAÍ (SUECO)
#  "Projekt Piraí — AI-stödd miljöövervakning av floden Piraí"
# ══════════════════════════════════════════════════════════════════════════════

def pdf_pirai():
    AW = W - 4.4*cm
    doc = SimpleDocTemplate(
        "pdf-proyectos/proyecto_pirai.pdf", pagesize=A4,
        leftMargin=2.2*cm, rightMargin=2.2*cm, topMargin=0, bottomMargin=2*cm,
    )

    VERDE    = _hex("#166534")
    VERDE_DK = _hex("#14532D")
    VERDE_LT = _hex("#F0FDF4")
    BORDE    = _hex("#86EFAC")
    AZUL_AG  = _hex("#0284C7")   # color agua
    SLATE    = _hex("#334155")
    NAVY     = _hex("#0F172A")
    MUTED    = _hex("#64748B")
    SUB_CLR  = _hex("#BBF7D0")

    s_item = _estilo("rio_item", textColor=SLATE, spaceAfter=2)

    story = []

    story.append(_header_banner(
        "Projekt Piraí — AI-stödd\nmiljöövervakning av floden Piraí",
        "Internationellt samarbetsprojekt  ·  Santa Cruz de la Sierra, Bolivia  ·  2025–2027",
        VERDE_DK, SUB_CLR, AW,
    ))
    story.append(Spacer(1, 12))

    story.append(_ficha(
        ["INITIATIVTAGARE", "SEKTOR", "PLATS", "FINANSIERING"],
        ["Nordic Green Aid / GASC", "Miljö & Vattenresurser", "Santa Cruz, Bolivia", "SEK 12 miljoner"],
        AW, VERDE_LT, BORDE, MUTED, NAVY,
    ))

    story.append(_seccion("Projektbeskrivning", VERDE, BORDE))
    story.append(_parrafo(
        "Floden <b>Piraí</b>, som rinner genom departementet Santa Cruz i östra Bolivia, har under de "
        "senaste decennierna drabbats av allvarlig miljöförstöring till följd av okontrollerad "
        "urbanisering, jordbruksavrinning och industriella utsläpp. Översvämningar under regnsäsongen "
        "har orsakat återkommande humanitära kriser och förlust av biologisk mångfald."
    ))
    story.append(_parrafo(
        "Projektet <b>Piraí AI</b>, ett initiativ från <b>Nordic Green Aid</b> i samarbete med "
        "<b>Gobierno Autónomo Departamental de Santa Cruz (GASC)</b>, syftar till att implementera "
        "ett AI-drivet realtidsövervakningssystem för flodens vattenkvalitet, flödesdynamik och "
        "ekosystemhälsa, med målet att stödja beslutsfattare och lokalsamhällen med evidensbaserad data."
    ))

    story.append(_seccion("Projektmål", VERDE, BORDE))
    story.append(_bullets([
        "Installera ett nätverk av 24 IoT-sensorer längs flodkorridoren för kontinuerlig datainsamling.",
        "Implementera en AI-modell för tidig varning om översvämningar med 72 timmars framförhållning.",
        "Övervaka vattenkvalitetsparametrar (pH, turbiditet, löst syre, förekomst av tungmetaller).",
        "Kartlägga förändringar i strandvegetation och ekosystem med satellitanalys och drönarbilder.",
        "Tillhandahålla ett öppet dataportal tillgängligt för myndigheter, forskare och allmänheten.",
        "Utbilda 50 lokala tekniker i drift och underhåll av systemet före projektets avslut.",
    ], s_item, VERDE))

    story.append(_seccion("Tekniska komponenter", VERDE, BORDE))
    story.append(_parrafo("Systemarkitekturen består av tre integrerade lager:"))
    story.append(_bullets([
        "<b>Insamlingslager:</b> IoT-sensorer (vattentemperatur, flödeshastighet, turbiditet, kemi) + "
        "meteorologiska stationer + månatlig drönarkartläggning.",
        "<b>Behandlingslager:</b> Edge computing vid sensorpunkterna + molnbaserad datasjö med "
        "öppen standard (Apache Parquet / STAC-katalog för satellitdata).",
        "<b>AI-modelllager:</b> hydrologisk prognosmodell (LSTM-nätverk), anomalidetektion för "
        "föroreningshändelser, vegetationsförändringsanalys med CNN.",
    ], s_item, VERDE))

    story.append(_seccion("Data och integritet", VERDE, BORDE))
    story.append(_parrafo(
        "Projektet behandlar uteslutande miljödata och anonymiserade aggregerade data om bebyggelse. "
        "Inga personuppgifter samlas in av AI-systemet. Följande principer styr datahanteringen:"
    ))
    story.append(_bullets([
        "All insamlad data publiceras med öppen licens (CC BY 4.0) på den offentliga dataporten.",
        "Rådata arkiveras lokalt i Bolivia; inga data överförs till kommersiella molntjänster.",
        "Drönarbilder av stadsområden anonymiseras automatiskt (ansikts- och fordonssudddning).",
        "Lokala ursprungsbefolkningars traditionella kunskap integreras etiskt med skriftligt samtycke.",
    ], s_item, VERDE))

    story.append(_seccion("Förväntade miljöresultat", VERDE, BORDE))
    kpis = [
        ["Indikator", "Nuläge", "Mål (2027)"],
        ["Täckning av vattenkvalitetsövervakning", "< 15% av flodsträckan", "100% (24 mätpunkter)"],
        ["Noggrannhet i översvämningsprognos", "Ingen systemat. prognos", "≥ 85% (72 h)"],
        ["Återplanterade strandträd", "0", "15 000 plantor"],
        ["Minskning av illegal dumpning", "Ej mätt", "− 60% (jmf. baslinje)"],
        ["Utbildade lokala tekniker", "0", "50 certifierade"],
    ]
    tbl_k = Table(kpis, colWidths=[AW*0.48, AW*0.26, AW*0.26])
    tbl_k.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1,  0), VERDE_DK),
        ("TEXTCOLOR",     (0, 0), (-1,  0), colors.white),
        ("FONTNAME",      (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [VERDE_LT, colors.white]),
        ("GRID",          (0, 0), (-1, -1), 0.4, BORDE),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 9),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 9),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("TEXTCOLOR",     (0, 1), (-1, -1), SLATE),
    ]))
    story.append(tbl_k)

    story.append(_seccion("Hållbarhet och lokalt ägarskap", VERDE, BORDE))
    story.append(_parrafo(
        "Efter projektets avslut 2027 överlämnas systemet till <b>Gobierno Autónomo Departamental "
        "de Santa Cruz</b> med fullständig teknisk dokumentation, öppen källkod och ett treårigt "
        "driftsstödsavtal. Lokalt utbildade tekniker säkerställer långsiktig driftskapacitet utan "
        "externt beroende."
    ))
    story.append(_bullets([
        "Driftskostnader täcks av kommunal budget från år 3 (USD 45 000/år estimerat).",
        "Öppen källkodsmodell tillgänglig på GitHub för andra bolivianska kommuner.",
        "Partnerskap med Universidad Autónoma Gabriel René Moreno (UAGRM) för forskning.",
        "Kvartalsvisa rapporter publiceras offentligt för full transparens.",
    ], s_item, VERDE))

    for el in _footer(
        "Projekt Piraí  ·  Nordic Green Aid / GASC  ·  Santa Cruz de la Sierra, Bolivia  ·  2025",
        "#94A3B8",
    ):
        story.append(el)

    doc.build(story)
    print("OK proyecto_pirai.pdf")


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    pdf_gubernamental()
    pdf_medico()
    pdf_pirai()
    print("\nLos 3 PDFs están en pdf-proyectos/")
