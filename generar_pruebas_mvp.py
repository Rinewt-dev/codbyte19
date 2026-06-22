"""Genera documentos de prueba realistas (PDF, DOCX, TXT) para validar el MVP.

Cada proyecto se define UNA vez (contenido estructurado) y se renderiza al formato
indicado. Así el texto analizado no depende del formato: probamos robustez de
formato (PDF/DOCX/TXT) y de jurisdicción (BO + otros países) con el mismo motor.

Ejecutar desde la raíz:  python generar_pruebas_mvp.py
"""
import os

from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable, ListFlowable, ListItem,
)
from docx import Document
from docx.shared import Pt, RGBColor

_DIR = "pdf-proyectos"

# ── Contenido de los proyectos ───────────────────────────────────────────────
# secciones = lista de (titulo, [parrafos...], [vinetas...])

PROYECTOS = [
    {
        "id": "prueba_bo_salud", "formato": "pdf", "pais": "BO",
        "titulo": "Plataforma Nacional de Telemedicina y Triaje Asistido por IA",
        "org": "Ministerio de Salud y Deportes — Estado Plurinacional de Bolivia",
        "meta": [("Sector", "Salud pública"), ("Alcance", "Nacional — 9 departamentos"),
                 ("Presupuesto", "USD 5,8 millones"), ("Periodo", "2025–2027")],
        "secciones": [
            ("Resumen ejecutivo", [
                "El Ministerio de Salud y Deportes de Bolivia propone una plataforma nacional de "
                "telemedicina que incorpora inteligencia artificial para el triaje clínico y el "
                "apoyo diagnóstico en centros de primer nivel de atención, especialmente en zonas "
                "rurales y periurbanas donde la disponibilidad de especialistas es limitada.",
                "El sistema busca reducir los tiempos de derivación, mejorar la oportunidad del "
                "diagnóstico y ampliar el acceso a atención de calidad para poblaciones históricamente "
                "desatendidas, en el marco del Sistema Único de Salud (SUS)."], []),
            ("Contexto y problema", [
                "Bolivia enfrenta una distribución desigual de personal médico especializado: la "
                "mayoría se concentra en las capitales de departamento, mientras los municipios "
                "rurales dependen de médicos generales y auxiliares de enfermería. Esto genera "
                "demoras de semanas en diagnósticos que requieren atención urgente."], [
                "Más del 60% de los municipios carece de especialistas permanentes.",
                "Las derivaciones a centros de tercer nivel implican largos traslados y costos.",
                "La historia clínica suele estar fragmentada entre instituciones."]),
            ("Descripción de la solución", [
                "La plataforma integra teleconsulta por video, una historia clínica electrónica "
                "interoperable y módulos de IA de apoyo a la decisión clínica. La IA actúa "
                "exclusivamente como herramienta de soporte: la decisión y el diagnóstico final "
                "siempre quedan a cargo del profesional de salud habilitado."], [
                "Triaje asistido: priorización de casos según signos y síntomas reportados.",
                "Apoyo diagnóstico por imagen: detección preliminar de hallazgos en radiografías.",
                "Asistente de adherencia: recordatorios de tratamiento para pacientes crónicos.",
                "Atención multilingüe: interfaz en español, quechua y aymara."]),
            ("Datos tratados y privacidad", [
                "El sistema trata datos personales sensibles de salud, lo que exige el máximo "
                "estándar de protección. Se aplican principios de minimización, confidencialidad y "
                "resguardo del secreto médico conforme a la Ley 3131 del Ejercicio Profesional Médico."], [
                "Datos demográficos e historia clínica del paciente.",
                "Imágenes médicas (radiografías, ecografías) en formato estándar.",
                "Cifrado en tránsito y en reposo; servidores en territorio boliviano.",
                "Registro de auditoría inalterable de todos los accesos."]),
            ("Gobernanza y ética", [
                "Toda decisión que afecte derechos del paciente requiere validación de un profesional "
                "habilitado. El sistema no realiza scoring de pacientes ni clasificación conductual. "
                "Un comité médico-técnico independiente auditará el desempeño de los modelos cada seis "
                "meses, evaluando sesgos por región, idioma y grupo etario."], [
                "Supervisión humana obligatoria en toda decisión clínica.",
                "Evaluación periódica de sesgos y equidad.",
                "Consentimiento informado del paciente para el uso de teleconsulta."]),
            ("Cronograma y resultados esperados", [
                "El proyecto se ejecutará en tres fases entre 2025 y 2027, comenzando por un piloto "
                "en La Paz y Potosí, seguido de expansión regional y evaluación de impacto. Se espera "
                "reducir en un 40% los tiempos de derivación y ampliar la cobertura de teleconsulta a "
                "200 establecimientos de primer nivel."], [
                "Fase 1 (2025): piloto en 20 centros de salud.",
                "Fase 2 (2026): expansión a 120 establecimientos.",
                "Fase 3 (2027): cobertura nacional y auditoría de impacto."]),
            ("Arquitectura técnica", [
                "La plataforma se organiza en tres capas. Una capa de captura recoge la información "
                "clínica desde los establecimientos mediante formularios estructurados y dispositivos "
                "de imagen compatibles con el estándar DICOM. Una capa de procesamiento almacena los "
                "datos en una infraestructura alojada íntegramente en territorio boliviano, con copias "
                "de respaldo geográficamente distribuidas dentro del país. Una capa de modelos ejecuta "
                "los algoritmos de apoyo diagnóstico y triaje, siempre con un profesional en el circuito "
                "de decisión.",
                "La interoperabilidad se garantiza mediante estándares abiertos de historia clínica "
                "electrónica, lo que permite que la información acompañe al paciente entre niveles de "
                "atención sin duplicación ni pérdida de datos. Todo el intercambio de información viaja "
                "cifrado y queda registrado en una bitácora de auditoría inalterable."], [
                "Capa de captura: formularios estructurados e imágenes DICOM.",
                "Capa de procesamiento: almacenamiento soberano dentro de Bolivia.",
                "Capa de modelos: triaje y apoyo diagnóstico con supervisión humana.",
                "Interoperabilidad mediante estándares abiertos de historia clínica."]),
            ("Marco legal aplicable", [
                "El proyecto se diseña en cumplimiento del marco normativo boliviano vigente en materia "
                "de salud, datos personales y derechos de los pacientes. Al no existir aún una ley "
                "integral de protección de datos, el resguardo se sustenta en la Constitución Política "
                "del Estado y en la normativa sectorial de salud, complementadas por las buenas "
                "prácticas internacionales en sistemas de información clínica."], [
                "Ley 3131 del Ejercicio Profesional Médico: secreto médico e historia clínica.",
                "Ley 1152 hacia el Sistema Único de Salud: integración de datos clínicos.",
                "Constitución Política del Estado: derecho a la intimidad y habeas data.",
                "Ley 045 contra el racismo y toda forma de discriminación: control de sesgos."]),
            ("Análisis de riesgos y mitigación", [
                "El proyecto reconoce que el uso de IA en salud conlleva riesgos que deben gestionarse "
                "activamente. El principal es el riesgo de error diagnóstico inducido por una "
                "recomendación incorrecta del sistema; por ello la IA nunca sustituye el juicio médico. "
                "Otros riesgos relevantes incluyen el sesgo de los modelos frente a poblaciones rurales "
                "o de lenguas originarias, y la posible vulneración de la confidencialidad de los datos "
                "clínicos."], [
                "Riesgo de error diagnóstico: mitigado con validación humana obligatoria.",
                "Riesgo de sesgo: mitigado con auditoría por región, idioma y grupo etario.",
                "Riesgo de privacidad: mitigado con cifrado, soberanía de datos y auditoría.",
                "Riesgo de dependencia tecnológica: mitigado con capacitación local."]),
            ("Sostenibilidad y apropiación local", [
                "Para asegurar la continuidad más allá del financiamiento inicial, el proyecto "
                "contempla la formación de personal de salud y técnico boliviano en la operación y el "
                "mantenimiento de la plataforma. El conocimiento y la documentación técnica quedan en "
                "manos de las instituciones públicas, evitando la dependencia de un único proveedor.",
                "La sostenibilidad financiera se proyecta mediante la incorporación de los costos "
                "operativos al presupuesto del sector salud, una vez demostrado el impacto del piloto "
                "en la reducción de derivaciones innecesarias y en la mejora de los tiempos de atención."], []),
            ("Cobertura territorial e inclusión", [
                "El diseño prioriza la equidad territorial: los primeros despliegues se concentran en "
                "municipios rurales y periurbanos con menor densidad de especialistas, donde el impacto "
                "marginal de la teleconsulta es mayor. Se instalan puntos de atención híbridos que "
                "combinan conectividad satelital con personal local capacitado, de modo que la falta de "
                "infraestructura digital no se convierta en una nueva barrera de acceso.",
                "La inclusión lingüística es un eje central: la interfaz y los materiales de orientación "
                "al paciente se ofrecen en español, quechua y aymara, reconociendo la composición "
                "plurinacional del país y el derecho de las personas a recibir atención en su idioma."], [
                "Priorización de municipios rurales y periurbanos.",
                "Puntos de atención híbridos con conectividad satelital.",
                "Interfaz y orientación en español, quechua y aymara.",
                "Capacitación de personal local como facilitadores de salud digital."]),
            ("Indicadores de monitoreo y evaluación", [
                "El éxito del proyecto se medirá con indicadores verificables, evaluados por una "
                "instancia independiente. Más allá de las metas cuantitativas, se monitorea la calidad "
                "de la atención y la ausencia de sesgos que perjudiquen a grupos específicos, de modo "
                "que la ampliación de cobertura no se logre a costa de la equidad."], [
                "Tiempo promedio de derivación: reducción objetivo del 40%.",
                "Cobertura de teleconsulta: 200 establecimientos de primer nivel.",
                "Satisfacción del paciente y del personal de salud usuario.",
                "Indicadores de equidad por región, idioma y grupo etario.",
                "Tasa de concordancia entre el apoyo de IA y el diagnóstico final del médico."]),
        ],
    },
    {
        "id": "prueba_bo_finanzas", "formato": "docx", "pais": "BO",
        "titulo": "Sistema de Evaluación Crediticia Automatizada para Microfinanzas",
        "org": "CrediAndes S.A. — Entidad Financiera de Vivienda, Bolivia",
        "meta": [("Sector", "Finanzas / Fintech"), ("Alcance", "Eje troncal + valles"),
                 ("Inversión", "USD 2,1 millones"), ("Fase", "MVP en validación")],
        "secciones": [
            ("Resumen ejecutivo", [
                "CrediAndes S.A. desarrolla un sistema de evaluación crediticia automatizada que usa "
                "modelos de aprendizaje automático para estimar la capacidad y voluntad de pago de "
                "solicitantes de microcréditos, con foco en personas sin historial crediticio formal "
                "(no bancarizadas) en Bolivia.",
                "El objetivo es ampliar la inclusión financiera mediante decisiones de crédito más "
                "rápidas, manteniendo el cumplimiento de la normativa de la ASFI."], []),
            ("Contexto y problema", [
                "Una parte significativa de la población económicamente activa en Bolivia opera en la "
                "economía informal y carece de historial en el sistema financiero, lo que dificulta el "
                "acceso a crédito formal y empuja a las personas hacia el préstamo informal con tasas "
                "abusivas."], [
                "Alta proporción de solicitantes sin score crediticio tradicional.",
                "Procesos manuales de evaluación lentos y heterogéneos.",
                "Riesgo de exclusión de poblaciones rurales y mujeres emprendedoras."]),
            ("Descripción de la solución", [
                "El sistema calcula un puntaje crediticio a partir de variables financieras y "
                "alternativas, y recomienda aprobar o rechazar la solicitud. Para montos por debajo de "
                "un umbral, la aprobación puede ser automática; por encima, interviene un analista."], [
                "Scoring crediticio mediante modelos de machine learning.",
                "Decisión automática de aprobación o rechazo bajo cierto monto.",
                "Variables alternativas: pagos de servicios, comportamiento transaccional.",
                "Panel de explicabilidad de los factores del puntaje."]),
            ("Datos tratados y privacidad", [
                "El sistema trata datos personales y financieros sujetos a la Ley 393 de Servicios "
                "Financieros y a la normativa de la ASFI sobre protección al consumidor financiero y "
                "transparencia de la información."], [
                "Datos de identidad, ingresos y gastos del solicitante.",
                "Historial de pagos y comportamiento transaccional.",
                "Consentimiento explícito para el tratamiento de datos."]),
            ("Riesgos y gobernanza", [
                "Una decisión crediticia automatizada incorrecta puede excluir injustamente a una "
                "persona del acceso al crédito. Por ello el sistema contempla derecho a revisión "
                "humana, monitoreo de sesgos por género y región, y trazabilidad de cada decisión."], [
                "Derecho del solicitante a solicitar revisión humana de la decisión.",
                "Auditoría de sesgos y discriminación algorítmica.",
                "Registro y trazabilidad de cada evaluación."]),
            ("Cronograma y resultados esperados", [
                "Tras el MVP actual, se prevé una validación controlada con cartera limitada en 2025 y "
                "el despliegue gradual en 2026, midiendo morosidad, tasa de inclusión y reclamos."], [
                "2025: validación controlada con cartera piloto.",
                "2026: despliegue gradual y monitoreo de morosidad.",
                "Meta: +30% de inclusión de clientes no bancarizados."]),
            ("Arquitectura técnica", [
                "El sistema se compone de un módulo de ingesta de datos del solicitante, un motor de "
                "modelos de scoring y una capa de decisión con reglas de negocio. El motor combina "
                "modelos estadísticos tradicionales con técnicas de aprendizaje automático, y produce "
                "tanto un puntaje como una explicación de los factores que más influyeron en el "
                "resultado.",
                "La capa de decisión aplica los umbrales definidos por la entidad y la normativa: por "
                "debajo del monto de aprobación automática el crédito puede otorgarse sin intervención "
                "humana, mientras que por encima se requiere la revisión de un analista. Toda decisión "
                "queda registrada con su explicación para fines de auditoría y reclamo."], [
                "Módulo de ingesta y validación de datos del solicitante.",
                "Motor de scoring con modelos estadísticos y de aprendizaje automático.",
                "Capa de decisión con umbrales y reglas de negocio auditables.",
                "Panel de explicabilidad de los factores del puntaje."]),
            ("Marco legal aplicable", [
                "Como entidad de intermediación financiera, CrediAndes opera bajo la supervisión de la "
                "Autoridad de Supervisión del Sistema Financiero (ASFI). El sistema de scoring debe "
                "cumplir las normas de protección al consumidor financiero, transparencia de la "
                "información y no discriminación, además de las disposiciones de prevención de "
                "legitimación de ganancias ilícitas."], [
                "Ley 393 de Servicios Financieros y la normativa de la ASFI.",
                "Recopilación de Normas para Servicios Financieros (protección al consumidor).",
                "Ley 045 contra toda forma de discriminación: control de sesgo crediticio.",
                "Ley 453 de derechos de las usuarias y los usuarios."]),
            ("Análisis de riesgos y mitigación", [
                "El riesgo central de un sistema de decisión crediticia automatizada es la exclusión "
                "injusta de personas solventes por sesgos en los datos o en el modelo, así como la "
                "opacidad de las decisiones. El proyecto mitiga estos riesgos garantizando el derecho a "
                "revisión humana, auditando periódicamente el desempeño por género y región, y "
                "ofreciendo al solicitante una explicación comprensible de la decisión."], [
                "Riesgo de exclusión por sesgo: auditoría de equidad y revisión humana.",
                "Riesgo de opacidad: explicabilidad obligatoria de cada decisión.",
                "Riesgo de uso indebido de datos: minimización y consentimiento explícito.",
                "Riesgo regulatorio: alineación continua con la normativa de la ASFI."]),
            ("Sostenibilidad y gobernanza de datos", [
                "La entidad establece un comité de gobernanza de modelos responsable de aprobar cambios, "
                "monitorear el desempeño y atender reclamos vinculados a decisiones automatizadas. Los "
                "datos se conservan por el tiempo estrictamente necesario y se eliminan conforme a las "
                "políticas de retención.",
                "La sostenibilidad del sistema depende de su uso responsable: un modelo bien gobernado "
                "amplía la inclusión financiera sin trasladar riesgos indebidos a los clientes ni a la "
                "propia entidad."], []),
        ],
    },
    {
        "id": "prueba_bo_comercio", "formato": "txt", "pais": "BO",
        "titulo": "Asistente Virtual de Atención al Cliente para Comercio Minorista",
        "org": "Tiendas El Ceibo — Cadena de retail, Bolivia",
        "meta": [("Sector", "Comercio / Retail"), ("Alcance", "Tiendas en 4 ciudades"),
                 ("Inversión", "USD 120 mil"), ("Fase", "Producción inicial")],
        "secciones": [
            ("Resumen ejecutivo", [
                "Tiendas El Ceibo implementa un asistente virtual (chatbot) para responder consultas "
                "frecuentes de clientes sobre productos, precios, horarios y estado de pedidos, a "
                "través de su sitio web y WhatsApp. El proyecto es de bajo riesgo: no toma decisiones "
                "que afecten derechos de las personas ni trata datos sensibles."], []),
            ("Contexto y problema", [
                "El equipo de atención al cliente recibe un alto volumen de consultas repetitivas que "
                "saturan los canales y retrasan la respuesta a consultas más complejas."], [
                "Consultas repetidas sobre horarios, stock y precios.",
                "Tiempos de espera elevados en horas pico.",
                "Necesidad de atención fuera del horario comercial."]),
            ("Descripción de la solución", [
                "El asistente responde en lenguaje natural a preguntas frecuentes y deriva a un agente "
                "humano cuando la consulta excede su alcance. No realiza cobros ni decisiones "
                "automáticas vinculantes."], [
                "Respuestas a preguntas frecuentes sobre productos y servicios.",
                "Consulta de estado de pedidos mediante número de orden.",
                "Derivación a agente humano para casos complejos.",
                "Disponibilidad 24/7 en web y WhatsApp."]),
            ("Datos y transparencia", [
                "El chatbot trata datos de contacto básicos para dar seguimiento a consultas. Se "
                "informa claramente al usuario que conversa con un sistema automatizado y se ofrece la "
                "opción de hablar con una persona, conforme a los derechos del consumidor (Ley 453)."], [
                "Solo datos de contacto necesarios para la consulta.",
                "Aviso explícito de que es un asistente automatizado.",
                "Opción de contactar a un agente humano en todo momento."]),
            ("Resultados esperados", [
                "Se espera reducir el tiempo de primera respuesta y liberar al equipo humano para "
                "consultas de mayor valor, mejorando la satisfacción del cliente."], [
                "Reducción del tiempo de primera respuesta.",
                "Mayor satisfacción del cliente.",
                "Equipo humano enfocado en casos complejos."]),
            ("Arquitectura técnica", [
                "El asistente se integra al sitio web y a WhatsApp mediante una capa de mensajería. "
                "Las consultas se interpretan con un modelo de lenguaje y se responden a partir de una "
                "base de conocimiento curada con la información de productos, precios y políticas de la "
                "tienda. Cuando la consulta excede el alcance definido, el sistema deriva la "
                "conversación a un agente humano sin pérdida de contexto."], [
                "Capa de mensajería para web y WhatsApp.",
                "Base de conocimiento curada de productos y políticas.",
                "Derivación a agente humano con traspaso de contexto.",
                "Sin decisiones automáticas vinculantes para el cliente."]),
            ("Marco legal y derechos del consumidor", [
                "Aunque el proyecto es de bajo riesgo, respeta los derechos de las usuarias y los "
                "usuarios: se informa de manera clara que la atención es automatizada y se ofrece "
                "siempre la opción de hablar con una persona. El tratamiento de datos se limita a la "
                "información de contacto necesaria para dar seguimiento a la consulta."], [
                "Ley 453 de derechos de las usuarias y los usuarios y consumidores.",
                "Aviso explícito del carácter automatizado del asistente.",
                "Minimización de datos: solo lo necesario para la consulta."]),
            ("Riesgos y limitaciones", [
                "El principal riesgo es ofrecer información desactualizada de precios o stock; por ello "
                "la base de conocimiento se sincroniza periódicamente con el sistema de la tienda. El "
                "asistente no realiza cobros ni gestiona datos de pago, lo que reduce significativamente "
                "el riesgo asociado al proyecto."], [
                "Riesgo de información desactualizada: sincronización periódica.",
                "Sin gestión de pagos ni datos financieros.",
                "Escalamiento a humano ante cualquier consulta sensible."]),
        ],
    },
    {
        "id": "prueba_br_transporte", "formato": "pdf", "pais": "BR",
        "titulo": "Sistema de Reconhecimento Facial para Bilhetagem no Transporte Público",
        "org": "MobiSP Tecnologia Ltda. — São Paulo, Brasil",
        "meta": [("Setor", "Transporte / Mobilidade"), ("Alcance", "Rede metropolitana"),
                 ("Investimento", "R$ 18 milhões"), ("Fase", "Projeto piloto")],
        "secciones": [
            ("Resumo executivo", [
                "A MobiSP propõe um sistema de reconhecimento facial para validação de embarque no "
                "transporte público metropolitano, substituindo o cartão físico pela biometria facial "
                "do passageiro. O sistema identifica o usuário automaticamente nas catracas."], []),
            ("Descrição da solução", [
                "Câmeras nas catracas capturam o rosto do passageiro e o comparam com uma base "
                "biométrica para autorizar o embarque e debitar a tarifa, sem intervenção humana no "
                "ato da validação."], [
                "Reconhecimento facial massivo nas estações e ônibus.",
                "Débito automático da tarifa a partir da identificação.",
                "Base biométrica centralizada de todos os usuários."]),
            ("Dados tratados", [
                "O sistema trata dados biométricos, considerados dados pessoais sensíveis pela LGPD. "
                "A coleta ocorre em larga escala e de forma contínua nos pontos de embarque."], [
                "Imagem facial e template biométrico dos passageiros.",
                "Histórico de deslocamento (origem, destino, horário).",
                "Vinculação com dados de pagamento."]),
            ("Governança e riscos", [
                "O tratamento de biometria em larga escala levanta riscos relevantes de privacidade e "
                "vigilância. O projeto prevê consentimento e alternativa não biométrica, mas a "
                "identificação massiva exige avaliação de impacto à proteção de dados."], [
                "Consentimento do usuário e alternativa por cartão.",
                "Avaliação de impacto à proteção de dados (RIPD).",
                "Retenção mínima e segurança da base biométrica."]),
        ],
    },
    {
        "id": "prueba_ar_municipal", "formato": "docx", "pais": "AR",
        "titulo": "Asistente Virtual para Trámites Municipales",
        "org": "Municipalidad de Rosario — Provincia de Santa Fe, Argentina",
        "meta": [("Sector", "Sector público"), ("Alcance", "Municipal"),
                 ("Inversión", "ARS 90 millones"), ("Fase", "Producción")],
        "secciones": [
            ("Resumen ejecutivo", [
                "La Municipalidad de Rosario implementa un asistente virtual para orientar a los "
                "vecinos sobre trámites municipales, requisitos y turnos, integrado al portal de "
                "atención ciudadana. No toma decisiones administrativas vinculantes."], []),
            ("Descripción de la solución", [
                "El asistente informa sobre trámites, genera turnos y responde preguntas frecuentes. "
                "Los trámites que requieren resolución son derivados a un agente municipal."], [
                "Información sobre requisitos y plazos de trámites.",
                "Generación de turnos para atención presencial.",
                "Derivación a agente municipal para resoluciones."]),
            ("Datos y privacidad", [
                "El sistema trata datos personales de contacto e identificación de los vecinos, "
                "sujetos a la Ley 25.326 de Protección de Datos Personales de Argentina."], [
                "Datos de contacto e identificación del ciudadano.",
                "Consentimiento para el seguimiento del trámite.",
                "Resguardo de los datos conforme a la normativa vigente."]),
            ("Gobernanza", [
                "Toda resolución administrativa queda a cargo de un funcionario competente. El "
                "asistente es informativo y orientador, sin capacidad decisoria sobre derechos."], [
                "Decisiones administrativas a cargo de funcionarios.",
                "Transparencia sobre el carácter automatizado del asistente."]),
        ],
    },
    {
        "id": "prueba_py_agro", "formato": "txt", "pais": "PY",
        "titulo": "Plataforma de Agricultura de Precisión con Datos Satelitales",
        "org": "AgroDatos S.A. — Departamento de Itapúa, Paraguay",
        "meta": [("Sector", "Agro / Tecnología"), ("Alcance", "Región sur"),
                 ("Inversión", "USD 800 mil"), ("Fase", "Escalamiento")],
        "secciones": [
            ("Resumen ejecutivo", [
                "AgroDatos ofrece una plataforma de agricultura de precisión que combina imágenes "
                "satelitales, sensores de campo e inteligencia artificial para recomendar riego, "
                "fertilización y momento de siembra a productores agrícolas del sur de Paraguay."], []),
            ("Descripción de la solución", [
                "La plataforma procesa datos ambientales y de cultivo para generar recomendaciones "
                "agronómicas. Las decisiones productivas finales las toma el productor."], [
                "Análisis de imágenes satelitales de los lotes.",
                "Sensores de humedad y clima en campo.",
                "Recomendaciones de riego y fertilización."]),
            ("Datos tratados", [
                "El sistema trata principalmente datos ambientales y productivos. Los datos personales "
                "de los productores se limitan a la información de contacto y se rigen por la Ley "
                "6534/2020 de protección de datos de Paraguay."], [
                "Datos ambientales y de rendimiento de cultivos.",
                "Datos de contacto del productor.",
                "Sin tratamiento de datos sensibles."]),
            ("Resultados esperados", [
                "Se busca aumentar el rendimiento por hectárea y reducir el uso de agua y "
                "agroquímicos, mejorando la sostenibilidad de la producción."], [
                "Aumento del rendimiento por hectárea.",
                "Reducción del consumo de agua y agroquímicos.",
                "Mejor planificación de la siembra."]),
        ],
    },
]


# ── Renderizadores ───────────────────────────────────────────────────────────

def _texto_plano(p: dict) -> str:
    out = [p["titulo"], p["org"], ""]
    out.append(" | ".join(f"{k}: {v}" for k, v in p["meta"]))
    out.append("")
    for titulo, parrafos, vinetas in p["secciones"]:
        out.append(titulo.upper())
        for par in parrafos:
            out.append(par)
        for v in vinetas:
            out.append(f"  - {v}")
        out.append("")
    return "\n".join(out)


def render_txt(p: dict) -> str:
    ruta = os.path.join(_DIR, p["id"] + ".txt")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(_texto_plano(p))
    return ruta


def render_docx(p: dict) -> str:
    ruta = os.path.join(_DIR, p["id"] + ".docx")
    doc = Document()
    h = doc.add_heading(p["titulo"], level=0)
    doc.add_paragraph(p["org"]).runs[0].italic = True
    doc.add_paragraph(" | ".join(f"{k}: {v}" for k, v in p["meta"]))
    for titulo, parrafos, vinetas in p["secciones"]:
        doc.add_heading(titulo, level=1)
        for par in parrafos:
            doc.add_paragraph(par)
        for v in vinetas:
            doc.add_paragraph(v, style="List Bullet")
    doc.save(ruta)
    return ruta


def render_pdf(p: dict) -> str:
    ruta = os.path.join(_DIR, p["id"] + ".pdf")
    doc = SimpleDocTemplate(ruta, pagesize=A4, leftMargin=2.2 * cm,
                            rightMargin=2.2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)

    def s(name, fn="Helvetica", fs=10, tc="#334155", ld=15, al=TA_JUSTIFY, sa=6, **kw):
        return ParagraphStyle(name, fontName=fn, fontSize=fs, textColor=colors.HexColor(tc),
                              leading=ld, alignment=al, spaceAfter=sa, **kw)

    story = [
        Paragraph(p["titulo"], s("t", fn="Helvetica-Bold", fs=18, tc="#0F172A", ld=23, al=TA_LEFT)),
        Paragraph(p["org"], s("o", fs=10, tc="#0D9488", al=TA_LEFT)),
        Paragraph(" &nbsp;·&nbsp; ".join(f"<b>{k}:</b> {v}" for k, v in p["meta"]),
                  s("m", fs=9, tc="#64748B", al=TA_LEFT)),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E2E8F0"),
                   spaceBefore=8, spaceAfter=12),
    ]
    for titulo, parrafos, vinetas in p["secciones"]:
        story.append(Paragraph(titulo, s("h", fn="Helvetica-Bold", fs=13, tc="#0F172A",
                                         ld=18, al=TA_LEFT, sa=6)))
        for par in parrafos:
            story.append(Paragraph(par, s("b")))
        if vinetas:
            items = [ListItem(Paragraph(v, s("li", sa=2)), leftIndent=12) for v in vinetas]
            story.append(ListFlowable(items, bulletType="bullet", leftIndent=18, spaceAfter=8))
        story.append(Spacer(1, 6))
    doc.build(story)
    return ruta


_RENDER = {"pdf": render_pdf, "docx": render_docx, "txt": render_txt}

if __name__ == "__main__":
    os.makedirs(_DIR, exist_ok=True)
    for proyecto in PROYECTOS:
        ruta = _RENDER[proyecto["formato"]](proyecto)
        print(f"OK [{proyecto['pais']}] {ruta}")
    print(f"\n{len(PROYECTOS)} documentos generados en {_DIR}/")
