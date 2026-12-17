"""Contenido de la revisión sistemática de BioCafe para la revista Ingeniería Solidaria (UCC).

Módulo de datos: lo consume el constructor del manuscrito. Las citas usan [@clave] o [@k1; @k2] con las claves de
datos/referencias_revision_ucc.json (apellido + año + primera palabra larga del título). Cada cifra de un estudio procede
de su resumen o de sus metadatos (Crossref, Semantic Scholar, OpenAlex o Scopus); las cifras de BioCafe proceden del
repositorio del proyecto. El manuscrito es anónimo: no menciona autores ni instituciones del equipo.
"""
import json
import re
from pathlib import Path

_DATOS = Path(__file__).resolve().parent.parent / "datos" / "referencias_revision_ucc.json"
_META = json.load(open(_DATOS, encoding="utf8"))
_FUENTES = {k: v for k, v in _META.items() if not k.startswith("_")}

# ----------------------------------------------------------------------------- cifras derivadas de los datos
N_REFS = len(_FUENTES)
POR_ANIO = {a: sum(1 for v in _FUENTES.values() if v["year"] == a) for a in range(2022, 2027)}
POR_CONSTRUCTO = {c: sum(1 for v in _FUENTES.values() if v["constructo"] == c) for c in ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]}
N_REVISTAS = len({v["journal"] for v in _FUENTES.values()})
N_CAFE_TITULO = sum(1 for v in _FUENTES.values() if re.search("coffee|coffea", v["title"], re.I))
assert N_REFS == 72 and sum(POR_ANIO.values()) == 72 and sum(POR_CONSTRUCTO.values()) == 72
assert POR_ANIO == {2022: 8, 2023: 10, 2024: 10, 2025: 26, 2026: 18}
assert POR_CONSTRUCTO == {"C1": 8, "C2": 9, "C3": 4, "C4": 27, "C5": 7, "C6": 4, "C7": 10, "C8": 3}
assert N_REVISTAS == 51 and N_CAFE_TITULO == 50

# Flujo de selección (todas las cifras se derivan de los archivos de datos del proyecto; ver el texto del método)
FLUJO = {
    "crossref_registros": 320, "crossref_previa": 4, "scopus_registros": 50,
    "identificados": 374,
    "duplicados": 89, "dup_crossref": 84, "dup_scopus": 1, "dup_entre_fuentes": 4,
    "unicos": 285,
    "excl_titulo": 195,
    "evaluados": 90,
    "excl_sin_resumen": 9, "excl_redundantes": 3, "excl_alcance_scopus": 6, "excluidos": 18,
    "incluidos": 72, "incl_crossref": 32, "incl_scopus": 40,
}
assert FLUJO["crossref_registros"] + FLUJO["crossref_previa"] + FLUJO["scopus_registros"] == FLUJO["identificados"]
assert FLUJO["identificados"] - FLUJO["duplicados"] == FLUJO["unicos"] == 285
assert FLUJO["unicos"] - FLUJO["excl_titulo"] == FLUJO["evaluados"] == 90
assert FLUJO["evaluados"] - FLUJO["excluidos"] == FLUJO["incluidos"] == N_REFS
assert FLUJO["excl_sin_resumen"] + FLUJO["excl_redundantes"] + FLUJO["excl_alcance_scopus"] == FLUJO["excluidos"]
assert FLUJO["incl_crossref"] + FLUJO["incl_scopus"] == FLUJO["incluidos"]

# ----------------------------------------------------------------------------- referencias IEEE


def _iniciales(a):
    given = re.split(r"\s+", a["given"].replace(".", ". ").strip())
    return " ".join(("-".join(p[0] + "." for p in g.split("-") if p) if not g.endswith(".") else g) for g in given if g)


def _autores(v):
    nombres = [f"{_iniciales(a)} {a['family']}".strip() for a in v["authors"]]
    if len(nombres) > 6:
        return nombres[0] + " et al."
    if len(nombres) == 1:
        return nombres[0]
    return ", ".join(nombres[:-1]) + (", and " if len(nombres) > 2 else " and ") + nombres[-1]


def _referencia(v):
    loc = []
    if v["volume"]:
        loc.append(f"vol. {v['volume']}")
    if v["issue"]:
        loc.append(f"no. {v['issue']}")
    if v["pages"]:
        loc.append("pp. " + v["pages"].replace("-", "–") if "-" in v["pages"] else f"p. {v['pages']}")
    elif v["article"]:
        loc.append(f"Art. no. {v['article']}")
    loc.append(str(v["year"]))
    return [(f"{_autores(v)}, “{v['title']},” ", False), (v["journal"], True), (", " + ", ".join(loc) + f", doi: {v['doi']}", False)]


REFS = {k: _referencia(v) for k, v in _FUENTES.items()}

# ----------------------------------------------------------------------------- título, resumen y palabras clave
TITULO = ("Detección temprana de plagas y enfermedades del café con sistemas inteligentes y computación paralela y "
          "distribuida: revisión sistemática")
TITLE_EN = ("Early detection of coffee pests and diseases with intelligent systems and parallel and distributed "
            "computing: a systematic review")

RESUMEN = [
    ("Introducción",
     "La roya y el minador reducen la productividad del café y su monitoreo en finca sigue siendo mayormente visual. "
     "Se revisó la literatura reciente que sustenta un prototipo móvil de detección temprana, BioCafe."),
    ("Metodología",
     "Revisión sistemática descriptiva con ocho constructos. Se buscó en Crossref (27 de octubre de 2026) y Scopus "
     "(31 de octubre de 2026) artículos de revista desde 2022. De 374 registros identificados y 285 únicos, se "
     "evaluaron 90 por resumen y alcance."),
    ("Resultados",
     "Se incluyeron 72 artículos. Las redes convolucionales y los modelos híbridos reportan exactitudes de 85 % a más de "
     "99 % en conjuntos controlados; los resultados se reducen con imágenes de campo o de otras fuentes. Los modelos "
     "ligeros funcionan en teléfonos y dispositivos de borde. La computación paralela y distribuida se aborda en pocos "
     "estudios."),
    ("Conclusiones",
     "El aprendizaje por transferencia con modelos ligeros es consistente con la arquitectura de BioCafe. El principal "
     "vacío es la validación externa con fotos de fincas colombianas y la escasa evidencia sobre entrenamiento "
     "distribuido en café."),
    ("Originalidad",
     "Integra, en una sola revisión trazable, el problema agrícola, los sistemas inteligentes y la computación paralela "
     "y distribuida, y contrasta los hallazgos con un prototipo real."),
    ("Limitaciones",
     "Dos fuentes, extracción a partir de resúmenes, sin valoración formal del riesgo de sesgo ni metaanálisis."),
]

ABSTRACT = [
    ("Introduction",
     "Coffee leaf rust and leaf miner reduce coffee productivity, and on-farm monitoring remains mostly visual. The recent "
     "literature supporting a mobile early-detection prototype, BioCafe, was reviewed."),
    ("Methodology",
     "Descriptive systematic review with eight constructs. Crossref (October 27, 2026) and Scopus (October 31, 2026) "
     "were searched for journal articles since 2022. Of 374 records identified and 285 unique ones, 90 were assessed by "
     "abstract and scope."),
    ("Results",
     "Seventy-two articles were included. Convolutional networks and hybrid models report accuracies from 85% to over 99% "
     "on controlled datasets; results decrease with field images or images from other sources. Lightweight models run on "
     "phones and edge devices. Parallel and distributed computing is addressed in few studies."),
    ("Conclusions",
     "Transfer learning with lightweight models is consistent with BioCafe's architecture. The main gap is external "
     "validation with photos from Colombian farms and the scarce evidence on distributed training in coffee."),
    ("Originality",
     "It brings together, in one traceable review, the agricultural problem, intelligent systems and parallel and "
     "distributed computing, and contrasts the findings with a real prototype."),
    ("Limitations",
     "Two sources, extraction from abstracts, no formal risk-of-bias appraisal and no meta-analysis."),
]

PALABRAS_CLAVE = ["detección temprana", "roya del café", "aprendizaje profundo", "computación en el borde",
                  "computación paralela y distribuida", "agricultura de precisión"]
KEYWORDS = ["early detection", "coffee leaf rust", "deep learning", "edge computing",
            "parallel and distributed computing", "precision agriculture"]

# ----------------------------------------------------------------------------- tablas
TABLAS = {
    "constructos": {
        "titulo": "Constructos de la revisión, definición operativa e indicadores",
        "encabezado": ["Constructo", "Definición operativa", "Indicadores"],
        "filas": [
            ["C1 Plagas y enfermedades foliares", "Afectaciones de la hoja del cafeto (roya, minador y otras) y su efecto en la producción.", "Tipo de afectación; pérdidas; región"],
            ["C2 Detección temprana y diagnóstico automatizado", "Identificación en etapas iniciales o con sensores, imágenes o modelos automáticos.", "Tipo de sensor; exactitud; severidad"],
            ["C3 Conjuntos de datos", "Colecciones de imágenes de hojas de café etiquetadas.", "Número de imágenes; clases; condiciones de captura"],
            ["C4 Clasificación con redes convolucionales", "Modelos de aprendizaje profundo, preentrenados o híbridos, que clasifican la hoja.", "Arquitectura; exactitud; F1"],
            ["C5 Generalización en campo", "Desempeño del modelo con fotos de otras fuentes o condiciones.", "Desempeño externo; fondo; aumento de datos"],
            ["C6 Entrenamiento con GPU y paralelismo", "Paralelismo de datos, de modelo y entrenamiento distribuido.", "Tipo de paralelismo; aceleración"],
            ["C7 Inferencia móvil y en el borde", "Ejecución del modelo en el teléfono o en dispositivos de borde.", "Latencia; tamaño; dispositivo"],
            ["C8 Sistemas distribuidos y aprendizaje federado", "Arquitecturas que reparten cómputo y datos entre fincas, dispositivos y nube.", "Arquitectura; privacidad"],
        ],
        "nota": "C1 a C2 corresponden al problema agrícola; C3 a C5, a sistemas inteligentes; C6 a C8, a computación paralela y distribuida.",
        "fuente": "Elaboración propia.",
    },
    "fuentes": {
        "titulo": "Fuentes consultadas y parámetros de búsqueda",
        "encabezado": ["Fuente", "Fecha", "Estrategia", "Registros"],
        "filas": [
            ["Crossref (API REST)", "27/10/2026", "16 cadenas en inglés, 2 por constructo; cada una con y sin prefijo DOI de Elsevier; artículos de revista desde el 1/1/2022; 10 primeros resultados por búsqueda", "320 revisados (236 únicos) y 4 de una búsqueda previa"],
            ["Scopus", "31/10/2026", "TITLE-ABS-KEY (coffee AND (\"leaf rust\" OR \"Hemileia vastatrix\" OR \"leaf miner\" OR \"leaf disease*\") AND (\"deep learning\" OR \"machine learning\" OR \"convolutional neural network*\" OR \"computer vision\" OR \"image classification\")) AND PUBYEAR > 2021 AND LIMIT-TO (DOCTYPE, \"ar\")", "50 exportados con resumen"],
        ],
        "nota": "La cadena de Scopus está transcrita sin modificaciones; las cadenas de Crossref se documentaron en el protocolo de la revisión.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
    "distribucion": {
        "titulo": "Estudios incluidos por constructo y fuente de recuperación",
        "encabezado": ["Constructo", "Incluidos", "Hallados en Crossref", "Añadidos por Scopus"],
        "filas": [
            ["C1", "8", "5", "3"], ["C2", "9", "4", "5"], ["C3", "4", "2", "2"], ["C4", "27", "6", "21"],
            ["C5", "7", "4", "3"], ["C6", "4", "4", "0"], ["C7", "10", "4", "6"], ["C8", "3", "3", "0"],
            ["Total", "72", "32", "40"],
        ],
        "nota": "Tres de los 32 estudios hallados en Crossref figuran también en Scopus; entre los 40 añadidos por Scopus hay uno que Crossref había descartado por no tener resumen recuperable.",
        "fuente": "Elaboración propia.",
    },
}

TABLAS.update({
    "datos": {
        "titulo": "Conjuntos de datos de hojas, frutos y plagas del café descritos en los resúmenes",
        "encabezado": ["Estudio", "Datos descritos", "Tarea o clases"],
        "filas": [
            ["Aroca-Trujillo y Perez-Ruiz [@arocatrujillo2025colombian]", "6726 imágenes multiespectrales de fincas colombianas (RGB y cinco bandas), con iluminación controlada", "Hojas con y sin lesiones de roya"],
            ["Tuesta-Monteza et al. [@tuestamonteza2023coleaf]", "CoLeaf-DB: 1006 imágenes de hojas de café del Perú", "Deficiencias nutricionales, etiquetadas por agrónomos"],
            ["Venkatraman et al. [@venkatraman2026automated]", "JMuBEN y JMuBEN2: 58 549 imágenes", "Hojas sanas y enfermas"],
            ["Mehta et al. [@mehta2025effresvit]", "58 555 imágenes: sanas 18 984, minador 16 983, roya 8336, Cercospora 7681, Phoma 6571", "Cinco clases"],
            ["Apriani et al. [@apriani2026from]", "Cinco clases de 9000 imágenes cada una, con aumento sintético mediante DCGAN", "Sana, Cercospora, roya, minador, Phoma"],
            ["Santa-María y Rodríguez [@santamaria2026automatic]", "1500 imágenes propias validadas por un especialista (500 por clase), ampliadas a 6000 mediante aumento controlado; Saposoa, Perú", "Sana, roya y mancha de ojo de pollo"],
            ["AlFrhan y Almaleh [@alfrhan2026hierarchical]", "550 imágenes RGB tomadas en campo en la gobernación de Al-Dayer, Jazán", "Salud, enfermedad o daño por plaga y severidad visible"],
            ["Arif et al. [@arif2025detection]", "843 imágenes RGB balanceadas, en campo y sin aumento sintético", "Mancha foliar, roya y moho de hollín"],
            ["Muhathir et al. [@muhathir2026attention]", "1544 imágenes de hojas de café arábica", "Sana, Phoma y Cercospora"],
            ["Maruthai et al. [@maruthai2025hybrid]", "2850 imágenes etiquetadas con infestaciones de insectos", "Broca, cochinillas, escamas y minador"],
            ["Abuhayi y Hajdu [@abuhayi2025hybrid]", "1737 imágenes de frutos de café", "Fruto sano o con enfermedad de la baya del café"],
            ["Araaf et al. [@araaf2024coffee]", "2024 imágenes de una finca de Indonesia, con cámara sin espejo y teléfono", "Roya, con cajas delimitadoras"],
            ["Romero-Benavides et al. [@romerobenavides2026foundation]", "1285 imágenes de campo y 606 máscaras de lesiones a nivel de píxel", "Segmentación de la roya"],
        ],
        "nota": "Se transcriben únicamente los datos que figuran en los resúmenes; los nombres de los autores se omiten cuando el resumen no los precisa.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
    "clasificacion": {
        "titulo": "Estudios que clasifican enfermedades foliares del café con aprendizaje profundo: enfoque y resultado reportado",
        "encabezado": ["Estudio", "Enfoque", "Resultado reportado en el resumen"],
        "filas": [
            ["Bidarakundi y Muthu Kumar [@bidarakundi2025coffee]", "Filtro bilateral, ecualización adaptativa y parches generados con R-CNN", "99,95 % de exactitud (cinco clases)"],
            ["Adelaja y Pranggono [@adelaja2025leveraging]", "Transferencia con ResNet101, Xception, CoffNet y VGG16", "97,30 %, 97,60 %, 97,88 % y 99,89 %; CoffNet, 125,93 imágenes por segundo"],
            ["Mansouri et al. [@mansouri2024deep]", "195 modelos preentrenados con transferencia", "EfficientNetB0 con 99,99 % (cuatro enfermedades)"],
            ["Singh y Kumar [@singh2024coffee]", "Híbrido InceptionV3 y DenseNet121", "99 % frente a 94 %, 98 % y 96,36 % de InceptionV3, EfficientNetB0 y DenseNet121"],
            ["Mehta et al. [@mehta2025effresvit]", "EfficientNetB3, ResNet50 con bloques SE y Vision Transformer", "99 %; ResNet50, 94 %; EfficientNetB3, 95 %; ViT, 97 %"],
            ["Venkatraman et al. [@venkatraman2026automated]", "PhytoV2Net e InceptionV3 como extractor", "99,87 % y 99,55 % (validación cruzada)"],
            ["Yamakawa et al. [@yamakawa2026automation]", "ResNet50, MobileNetV2 y AlexNet con preprocesamiento", "ResNet con filtro wavelet, 99,07 %"],
            ["Apriani et al. [@apriani2026from]", "CNN con KNN y aumento sintético con DCGAN", "99,34 %; promedio de 5 particiones, 97,63 %"],
            ["Ardah et al. [@ardah2025robust]", "GoogLeNet y ResNet18 con PCA o SVD y selección ANOVA o chi cuadrado", "99,78 % en BRACOL"],
            ["Puspita et al. [@puspita2025robusta]", "MobileNetV3 y DenseNet169 con transferencia", "Precisión 0,98; exhaustividad 98 %; F1 98 %; AUC 0,98"],
            ["Santa-María y Rodríguez [@santamaria2026automatic]", "ResNet18 como extractor con SVM, bosque aleatorio o XGBoost", "Exactitud 0,9742 con SVM; 0,9367 con bosque aleatorio y 0,9583 con XGBoost"],
            ["Arif et al. [@arif2025detection]", "EfficientNet-B0 desde cero y ViT, en imágenes de campo", "88,37 % y 85,12 %; confunden roya y moho de hollín"],
            ["Baht y Domínguez [@baht2025hybrid]", "VGG19 híbrido para minador, con ResNet50, DenseNet121, MobileNet e Inception", "97 % de exactitud en entrenamiento y validación"],
            ["Baht et al. [@baht2025detection]", "CNN propias, VGG16, ResNet50, EfficientNet, SVM y bosque aleatorio", "99 % con CNN1; más de 50 000 imágenes"],
            ["Çetiner y Metlek [@cetiner2025detection]", "CNN con hiperparámetros optimizados con colonia artificial de abejas", "Exactitud 0,95 en CoLeaf-DB y 0,97 en AcLeaf-DB"],
            ["Alhazmi [@alhazmi2026explainable]", "CNN y Vision Transformer con LIME y SHAP", "96,7 % de exactitud y AUC 0,989; partición por imagen"],
        ],
        "nota": "Los resultados proceden de conjuntos y particiones distintos y no son comparables entre sí.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
    "campo": {
        "titulo": "Evaluación fuera del conjunto de entrenamiento y en condiciones de campo",
        "encabezado": ["Estudio", "Condición evaluada", "Resultado reportado"],
        "filas": [
            ["Ahmad et al. [@ahmad2023toward]", "Cinco conjuntos de enfermedades del maíz", "Mejor generalización, 81,60 %; mejora al quitar el fondo o mezclar imágenes de laboratorio y campo"],
            ["Wu et al. [@wu2023from]", "Adaptación de dominio no supervisada", "56,06 % en PlantDoc y 96,78 % en otro conjunto"],
            ["Jeon et al. [@jeon2026bridging]", "Recomposición del fondo y adaptación de dominio sin etiquetas de campo", "Desempeño robusto en campo"],
            ["Bouacida et al. [@bouacida2025innovative]", "Cultivos no vistos, con foco en las lesiones", "94,04 % en PlantVillage y 97,13 % en conjuntos nuevos"],
            ["Novanti y Harjoko [@novanti2025modification]", "Fondos complejos, con C-Grabcut modificado y MobileNetV2", "IoU de 0,8369 y exactitud de 94,83 %"],
            ["Sultana et al. [@sultana2025generalized]", "11 enfermedades de 20 cultivos, 16 800 imágenes", "DenseNet-121 con 97,58 %"],
            ["AlFrhan y Almaleh [@alfrhan2026hierarchical]", "550 imágenes locales y fusión con JMuBEN", "Solo local: 96,47 % (binaria), 68,66 % (enfermedad) y 78,12 % (severidad); integrado: 99,74 %, 97,76 % y 97,37 %"],
        ],
        "nota": "Los autores de AlFrhan y Almaleh advierten que las cifras del conjunto integrado no estiman el desempeño en despliegue.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
    "paralelo": {
        "titulo": "Estudios sobre computación paralela, distribuida y federada incluidos",
        "encabezado": ["Estudio", "Tema", "Hallazgo reportado en el resumen"],
        "filas": [
            ["Patil et al. [@patil2023study]", "Paralelismo de datos y de modelo en clasificación de retinopatía", "Con paralelismo de modelo, 62,13 % de exactitud frente a 55,72 % y aceleración de 1,38 veces"],
            ["Romero-Sandí et al. [@romerosandi2024snapshot]", "Panorama del paralelismo en entrenamiento distribuido", "Distingue paralelismo de datos, de modelo, de tubería e híbrido, con experimentos"],
            ["Castelló et al. [@castello2023analyzing]", "Allreduce de MPI con TensorFlow y Horovod", "Elegir bien la implementación acelera el entrenamiento de 1,2 a 2,8 veces"],
            ["Liang et al. [@liang2023survey]", "Autoparalelismo del entrenamiento de modelos grandes", "Revisa esquemas, costo de comunicación y memoria, y búsqueda de estrategias"],
            ["Piccialli et al. [@piccialli2025agrifold]", "Aprendizaje federado para hojas enfermas (AGRIFOLD)", "Entrena una CNN ligera sin compartir imágenes; compara cinco métodos de agregación en 12 conjuntos"],
            ["Ghazal et al. [@ghazal2024computer]", "Visión por computador en agricultura de precisión", "Revisa los retos de desplegar modelos en tiempo real en fincas"],
            ["Kumi et al. [@kumi2022cocoa]", "Aplicación con inferencia en la nube (cacao)", "SSD MobileNet V2 en un servicio en la nube"],
        ],
        "nota": "Ninguno de estos siete estudios tiene el café como objeto; el aprendizaje federado y el paralelismo se evalúan en otros cultivos o dominios.",
        "fuente": "Elaboración propia con datos de Crossref.",
    },
    "borde": {
        "titulo": "Aplicaciones móviles y modelos para dispositivos de borde",
        "encabezado": ["Estudio", "Dispositivo o despliegue", "Resultado reportado en el resumen"],
        "filas": [
            ["Bordin Yamashita y Leite [@bordinyamashita2023coffee]", "Placa de bajo costo, sin internet; seis enfermedades del café", "Exactitudes cercanas a 98 % y 96 % con más de 6000 imágenes"],
            ["Duhan et al. [@duhan2025lite]", "Raspberry Pi 4 y 5", "RTR_Lite_MobileNet, 90,84 % en un conjunto de café, con baja latencia y memoria"],
            ["Araaf et al. [@araaf2024coffee]", "Dispositivo de borde integrado a un equipo de poda", "YOLOv8 con mAP de 73,2 % frente a 70,5 % de YOLOv5"],
            ["Zhang et al. [@zhang2026cdms]", "NVIDIA Jetson Orin Nano", "CDMS-YOLO: mAP50 de 95,1 %, 2,84 millones de parámetros y 135,41 cuadros por segundo"],
            ["Muhathir et al. [@muhathir2026attention]", "MobileNetV2 con atención selectiva", "Exactitud de 0,9161 con 4,67 ms de inferencia (atención ECA en los bloques extremos)"],
            ["Khan et al. [@khan2023plant]", "MobileNetV3-small cuantizado", "De cerca de 1,5 a 0,93 millones de parámetros con 99,50 % de exactitud"],
            ["Nayak et al. [@nayak2023application]", "Teléfono sin conexión; servidor para reentrenar", "MobileNetV2 fue el más adecuado para el teléfono; ResNet50, para la nube"],
            ["Hitimana et al. [@hitimana2024revolutionizing]", "Aplicación móvil con geolocalización GPS", "DenseNet con 99,57 % de exactitud de entrenamiento"],
            ["Masgo Ventura et al. [@masgoventura2026image]", "Aplicación web móvil en Perú", "Exactitud global de 92 % y F1 de 0,92"],
            ["Awis [@awis2026smart]", "Herramienta móvil en Filipinas", "Calidad de software evaluada con ISO/IEC 25010, media de 4,52"],
            ["Ramana Reddy et al. [@ramanareddy2025deep]", "Aplicación multiplataforma con servicio web", "CNN propia con 92,06 % y estimación de severidad"],
        ],
        "nota": "Los resultados no son comparables entre sí: difieren en conjuntos de datos, métricas y hardware.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
})

TABLAS["implicaciones"] = {
    "titulo": "Decisiones y resultados de BioCafe contrastados con la literatura revisada",
    "encabezado": ["Decisión o resultado de BioCafe", "Evidencia de la literatura", "Acción sugerida"],
    "filas": [
        ["Transferencia con EfficientNet-B0", "99,99 % con EfficientNetB0 entre 195 modelos [@mansouri2024deep]; 88,37 % en imágenes de campo y más robusta que un transformador [@arif2025detection]; la arquitectura base pesa más que otros hiperparámetros [@chavarro2023influence]", "Mantener la arquitectura y documentar la comparación con otras"],
        ["Inferencia en el teléfono, sin conexión, en 48 ms", "Placa de bajo costo, Raspberry Pi y modelos cuantizados [@bordinyamashita2023coffee; @duhan2025lite; @khan2023plant]", "Evaluar la cuantización para teléfonos de gama baja"],
        ["Exactitud de 0,94 en la prueba interna y de 0,81 en la externa", "Caída fuera del conjunto de entrenamiento [@ahmad2023toward; @alfrhan2026hierarchical]; recomposición del fondo y segmentación previa [@jeon2026bridging; @novanti2025modification]", "Probar la segmentación previa y evaluar por finca"],
        ["3736 imágenes de tres conjuntos públicos", "Conjunto colombiano de 6726 imágenes [@arocatrujillo2025colombian]; aprendizaje activo y semisupervisado [@pham2025enhancing; @pham2025ambiguity]", "Incorporar imágenes colombianas y priorizar la anotación"],
        ["Clase arañita roja débil", "Ninguno de los 72 resúmenes la menciona", "Recolectar imágenes propias de la clase"],
        ["Entrenamiento en una sola GPU", "Paralelismo de datos y de modelo [@romerosandi2024snapshot; @liang2023survey]; Allreduce acelera de 1,2 a 2,8 veces [@castello2023analyzing]", "Considerar paralelismo de datos al ampliar el conjunto"],
        ["Diagnóstico con foto RGB del teléfono", "Detección presintomática con imágenes multiespectrales [@soares2022early]; severidad con segmentación [@romerobenavides2026foundation]", "Evaluar la severidad como salida adicional"],
    ],
    "nota": "Las cifras de BioCafe proceden del repositorio del proyecto; las demás, de los resúmenes de los estudios citados.",
    "fuente": "Elaboración propia con datos del proyecto, Crossref y Scopus.",
}

# ----------------------------------------------------------------------------- figuras
FIGURAS = {
    "flujo": {
        "ruta": "articulo/ingenieria_solidaria/figuras/revision/flujo_seleccion.png",
        "pie": "Flujo de selección de estudios con las etapas de identificación, cribado, elegibilidad e inclusión (n = 72).",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
    "anios": {
        "ruta": "articulo/ingenieria_solidaria/figuras/revision/publicaciones_por_anio.png",
        "pie": "Estudios incluidos por año de publicación y fuente de recuperación; 2026 incluye hasta el 31 de octubre.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
    "constructos": {
        "ruta": "articulo/ingenieria_solidaria/figuras/revision/articulos_por_constructo.png",
        "pie": "Estudios incluidos por constructo de la revisión.",
        "fuente": "Elaboración propia con datos de Crossref y Scopus.",
    },
}

# ----------------------------------------------------------------------------- cuerpo del manuscrito
SECCIONES = [
    ("INTRODUCCIÓN", [
        "La salud de la hoja condiciona la productividad del café. La roya, causada por el hongo Hemileia vastatrix, es una "
        "de las enfermedades más dañinas del cultivo: reduce los rendimientos y puede causar la muerte de la planta "
        "[@aristizabal2022monitoring]. En Hawái, donde llegó en 2020, el monitoreo de 30 lotes mostró una incidencia inferior "
        "a 4 % al inicio de la temporada que subió a 36 % en la cosecha, por encima del umbral de acción de 5 %, aun con 3 a "
        "10 aplicaciones preventivas de fungicida [@aristizabal2022monitoring]. En Etiopía la incidencia media alcanzó 35,3 % y "
        "la enfermedad se extendió a zonas altas donde antes no se presentaba [@berihun2022status]. El minador de la hoja "
        "(Leucoptera coffeella) es la principal plaga de insectos en varios países productores y se controla sobre todo con "
        "insecticidas sistémicos, cuyo uso innecesario puede seleccionar resistencia en la plaga [@leite2022effects].",
        "A pesar de esta carga, una revisión sistemática de 51 estudios encontró que el monitoreo de la roya y la broca "
        "sigue dependiendo de la observación visual y de trampas, y que los sensores, los drones, el internet de las cosas y "
        "la inteligencia artificial se usan poco en los cafetales [@rodriguezgallo2024coffee]. La inspección manual es lenta, "
        "limitada y propensa a error [@yamakawa2026automation], y su subjetividad retrasa el diagnóstico [@apriani2026from]. "
        "En paralelo, la literatura reciente propone dos familias de respuestas: modelos que pronostican la incidencia de la "
        "roya a partir de variables climáticas y de campo [@wanyonyi2026comparative; @deoliveiraaparecido2026predictive] y "
        "modelos de visión por computador que diagnostican la hoja a partir de una fotografía "
        "[@bidarakundi2025coffee; @mansouri2024deep].",
        "Este trabajo se origina en el proyecto «Sistema de detección temprana de plagas y enfermedades en cultivos de "
        "café». Su prototipo, BioCafe, es una aplicación Android que clasifica una foto de una hoja en cuatro clases (sana, "
        "roya, minador y arañita roja) con una red EfficientNet-B0 que se ejecuta en el teléfono, sin conexión. La red se "
        "entrenó en una GPU de Google Colab con 3736 imágenes de tres conjuntos públicos. Según el repositorio del proyecto, "
        "alcanza una exactitud de 0,94 en la prueba interna y de 0,81 en un conjunto externo, y tarda 48 ms por imagen en un "
        "teléfono Android. El proyecto combina dos áreas de formación: desde los sistemas inteligentes, usa visión por "
        "computador y aprendizaje profundo para reconocer la afectación; desde la computación paralela y distribuida, depende "
        "de la GPU para entrenar y de la ejecución repartida entre la nube, donde se entrena, y el dispositivo, donde se "
        "diagnostica.",
        "El objetivo de esta revisión es describir y sintetizar el estado del conocimiento publicado desde 2022 sobre los "
        "componentes del proyecto y contrastarlo con las decisiones de BioCafe. Se plantean tres preguntas descriptivas: "
        "(PR1) ¿qué afectaciones foliares del café y qué formas de detectarlas tempranamente describe la literatura "
        "reciente?; (PR2) ¿qué datos y modelos de sistemas inteligentes se usan para clasificarlas y cómo se comportan fuera "
        "del conjunto de entrenamiento y en condiciones de campo?; y (PR3) ¿qué aportan la computación paralela y "
        "distribuida, la inferencia en el dispositivo y el aprendizaje federado al entrenamiento y al despliegue de estos "
        "sistemas? PR1 se responde con los constructos C1 y C2; PR2, con C3 a C5; y PR3, con C6 a C8. El artículo se "
        "organiza así: la sección 2 describe el método; la sección 3 presenta los resultados; la sección 4 los discute y "
        "formula las conclusiones.",
        ("sub", "1.1 Revisión de literatura o antecedentes de investigación"),
        "Las revisiones previas cubren partes del problema, pero ninguna lo articula de extremo a extremo. Rodriguez-Gallo "
        "et al. revisaron de forma sistemática, con el protocolo PRISMA, 51 estudios sobre el manejo de la roya y la broca "
        "en sistemas agroforestales y concluyeron que el uso de tecnologías digitales es escaso [@rodriguezgallo2024coffee]. "
        "En el campo de la detección automática, Jackulin y Murugavalli revisaron las técnicas de aprendizaje automático y "
        "profundo para detectar enfermedades de plantas y concluyeron que el aprendizaje profundo supera a los métodos "
        "clásicos [@jackulin2022comprehensive]. Sharma et al. revisaron de forma sistemática los biosensores con aprendizaje "
        "automático e internet de las cosas y señalaron la falta de datos de campo etiquetados como el principal reto "
        "[@sharma2026machine]. Gupta et al. sintetizaron los métodos basados en YOLO, con un catálogo de conjuntos de datos, "
        "una comparación de métricas entre versiones y una discusión sobre modelos ligeros para el teléfono "
        "[@gupta2025deep], y Ghazal et al. revisaron la visión por computador en la agricultura de precisión y los retos de "
        "desplegar modelos en tiempo real en fincas [@ghazal2024computer].",
        "Desde la computación paralela y distribuida, Liang et al. revisaron el autoparalelismo del entrenamiento de "
        "modelos grandes, con sus esquemas de paralelismo, costos de comunicación y memoria [@liang2023survey], y "
        "Romero-Sandí et al. ofrecieron un panorama del paralelismo en el entrenamiento distribuido, con experimentos de "
        "paralelismo de datos y de modelo [@romerosandi2024snapshot]. Entre los registros recuperados no se encontró una "
        "revisión que reúna el problema agrícola del café, los sistemas inteligentes y la computación paralela y "
        "distribuida como partes de un mismo sistema. Esa articulación, y su contraste con un prototipo real, es la "
        "contribución de este trabajo.",
    ]),
    ("MATERIALES Y MÉTODOS", [
        ("sub", "2.1 Tipo de revisión y protocolo"),
        "Se realizó una revisión sistemática de tipo descriptivo. Su propósito es actualizar el conocimiento sobre un tema "
        "en evolución y contrastarlo con un proyecto, no estimar un efecto causal ni combinar resultados con metaanálisis. "
        "Se siguieron cuatro etapas: definir los objetivos y los constructos, buscar la bibliografía con estrategias "
        "documentadas, organizar la información extraída y redactar el informe. El flujo de selección se presenta en el "
        "formato de la declaración PRISMA, adaptado a una revisión descriptiva que no registró protocolo previo.",
        ("sub", "2.2 Constructos"),
        "Los constructos se derivaron del título y de los componentes del proyecto: el problema agrícola (las afectaciones y su "
        "detección temprana), el sistema inteligente (datos, modelo y generalización) y la computación paralela y distribuida "
        "(entrenamiento en GPU, inferencia en el dispositivo y arquitecturas distribuidas). Se definieron ocho constructos, "
        "cada uno con una definición operativa y con indicadores que orientaron la extracción (Tabla 1).",
        ("tabla", "constructos"),
        ("sub", "2.3 Fuentes y estrategias de búsqueda"),
        "Se realizaron dos búsquedas complementarias (Tabla 2). La primera, en la API de Crossref el 27 de octubre de 2026, "
        "partió de un prompt por constructo del que se derivaron dos cadenas de búsqueda en inglés. Cada cadena se ejecutó "
        "dos veces, una limitada al prefijo DOI de Elsevier (ScienceDirect) y otra sin límite de editorial, con filtros de "
        "artículo de revista y fecha de publicación desde el 1 de enero de 2022; se revisaron los diez primeros resultados "
        "por relevancia de cada una de las 32 búsquedas. Esta búsqueda cubre los ocho constructos, incluida la computación "
        "paralela y distribuida. La segunda búsqueda, en Scopus el 31 de octubre de 2026, se limitó al núcleo de visión por "
        "computador sobre enfermedades foliares del café y exportó 50 registros con título, autores, revista, DOI y resumen. "
        "Como la fórmula de Scopus no incluye términos de computación paralela, distribuida o de borde, esta segunda fuente "
        "amplía sobre todo los constructos C1 a C5 y C7.",
        ("tabla", "fuentes"),
        ("sub", "2.4 Criterios de selección"),
        "Se incluyeron artículos de revista publicados desde 2022, con DOI que resuelve, con resumen disponible y "
        "relacionados directamente con un constructo; se dio preferencia a los trabajos sobre café. Se excluyeron el ruido de "
        "la búsqueda (por ejemplo, la detección temprana de enfermedades humanas), los trabajos sin resumen recuperable, los "
        "redundantes con otro ya incluido y los que quedaban fuera del alcance de la revisión, es decir, trabajos cuyo "
        "objeto no era detectar, diagnosticar, monitorear o pronosticar plagas y enfermedades del café, o cuya contribución "
        "central era ajena a la agricultura (por ejemplo, un algoritmo de optimización general cuya aplicación al café era "
        "un caso de prueba).",
        ("sub", "2.5 Cribado y flujo de selección"),
        f"Entre ambas búsquedas se identificaron {FLUJO['identificados']} registros: 320 de Crossref, 4 de una búsqueda "
        "previa de este proyecto, centrada en MPI y luego reorientada, y 50 de Scopus. Se eliminaron 89 duplicados: 84 "
        "dentro de Crossref (las 32 búsquedas se solapan entre sí), uno dentro de "
        "Scopus (el mismo artículo con dos DOI) y cuatro entre fuentes, es decir, Scopus devolvió artículos que ya estaban "
        "entre los preseleccionados de Crossref. Quedaron 285 registros únicos. En Crossref, el cribado por título, revista y "
        "año retuvo 45 preseleccionados y descartó 195. Los 45 de Crossref y los 45 registros de Scopus que no estaban en la "
        "preselección sumaron 90 evaluados por resumen y alcance. Se excluyeron 18: 9 sin resumen recuperable, 3 redundantes "
        "o fuera del alcance de clasificación de imágenes (todos de Crossref) y 6 de Scopus fuera del alcance (dos "
        "algoritmos de optimización, un estudio genómico de mejoramiento, un pronóstico de rendimiento, y dos estudios de "
        "otros cultivos). Un artículo que Crossref había excluido por no tener resumen se recuperó con el resumen de "
        "Scopus. Se incluyeron 72 estudios: 32 hallados en Crossref y 40 añadidos por Scopus (Figura 1).",
        ("figura", "flujo"),
        ("sub", "2.6 Extracción y síntesis"),
        "El DOI de cada estudio de Crossref se consultó en Crossref para confirmar su existencia, autores, revista y fecha; "
        "de los estudios de Scopus se usaron los metadatos de la exportación y se comprobó que ningún DOI se repitiera en "
        "el corpus final. El resumen se tomó de Crossref, Semantic Scholar u OpenAlex en el caso de los estudios de "
        "Crossref, y de la exportación de Scopus en el de los demás. De cada estudio se extrajeron el objetivo, el método, los datos, las métricas "
        "reportadas y la relación con BioCafe. La síntesis es narrativa y se organiza por constructo; las cifras de cada "
        "estudio se transcriben tal como figuran en su resumen y se señala cuando no son comparables entre sí. Los "
        "números de BioCafe proceden del repositorio del proyecto y se separan de los de la literatura.",
        ("sub", "2.7 Valoración de la calidad y límites del método"),
        "No se leyó el texto completo de los estudios ni se aplicó una escala formal de riesgo de sesgo, porque la "
        "extracción se hizo con resúmenes. Como valoración limitada de la calidad, al leer cada resumen se anotó si "
        "declara una evaluación en un conjunto externo, una partición por imagen o por finca, o una advertencia de los "
        "propios autores. Dos fuentes y diez resultados por búsqueda en Crossref implican que la recuperación es parcial; "
        "estos límites se discuten en la sección 4.4.",
    ]),
    ("RESULTADOS", [
        ("sub", "3.1 Panorama bibliométrico"),
        f"Los {N_REFS} estudios incluidos se publicaron entre 2022 y 2026. La producción se concentra en los últimos dos "
        "años: 8 estudios son de 2022, 10 de 2023, 10 de 2024, 26 de 2025 y 18 de 2026 (hasta el 31 de octubre; Figura 2). "
        "Aparecen en 51 revistas distintas. Las más frecuentes son Smart Agricultural Technology (5 estudios), AgriEngineering "
        "(4), Applied Sciences (4), IEEE Access (3) e Ingénierie des Systèmes d'Information (3). Según el prefijo del DOI, "
        "19 estudios son de Elsevier, 14 de MDPI, 5 de IEEE y 5 de Springer. En 50 de los 72 estudios el título menciona "
        "el café; los otros 22 son revisiones y estudios de otros cultivos o de computación paralela y distribuida que "
        "sustentan los demás componentes del proyecto. La exportación de Scopus no incluye afiliaciones, por lo que no se "
        "estimó la distribución por país de los autores; los resúmenes sitúan los estudios de campo en Kenia, Brasil, "
        "Indonesia, Perú, Arabia Saudita, Filipinas, Hawái, Etiopía y Colombia.",
        ("figura", "anios"),
        "Por constructo, la clasificación con redes convolucionales y modelos híbridos concentra 27 estudios (37,5 %), "
        "seguida por la inferencia móvil y en el borde (10), la detección temprana y el diagnóstico automatizado (9) y las "
        "afectaciones y su manejo (8). La computación paralela y distribuida (C6) y los sistemas distribuidos y "
        "federados (C8) suman solo 7 estudios (9,7 %), y ninguno de ellos tiene el café como objeto de estudio (Figura 3 y Tabla 3). Esta "
        "asimetría es en parte efecto del método, porque Scopus se consultó con una fórmula centrada en visión por "
        "computador, pero también indica que en la literatura sobre café la dimensión computacional está menos "
        "documentada que la de clasificación.",
        ("figura", "constructos"),
        ("tabla", "distribucion"),
        ("sub", "3.2 Afectaciones foliares del café, manejo y pronóstico (C1)"),
        "La roya es la afectación más estudiada. Además de los resultados de Hawái y Etiopía ya citados, en ensayos "
        "posteriores en las mismas fincas de Hawái un fungicida translaminar mantuvo la roya por debajo de 2 % durante 12 "
        "semanas y los fungicidas de cobre fueron los más rentables [@aristizabal2025fungicide]. Dos estudios recientes "
        "pronostican la enfermedad. Wanyonyi et al. compararon inferencia bayesiana jerárquica y aprendizaje supervisado con "
        "9850 observaciones de parcela en seis condados de Kenia; la duración de la humedad foliar y la humedad relativa "
        "fueron los predictores dominantes, la regresión logística logró el mejor AUC (0,867) y los modelos interpretables "
        "compitieron con los complejos [@wanyonyi2026comparative]. De Oliveira Aparecido et al. pronosticaron la severidad "
        "de la roya en Brasil con datos abiertos del sistema NASA-POWER y hallaron que XGBoost tuvo un R² de 0,5973 en "
        "condiciones de alta producción y de 0,5039 en baja, con mayor severidad entre mayo y agosto y en años de alta "
        "producción [@deoliveiraaparecido2026predictive]. Geronimo-Isidro et al. construyeron modelos de distribución de la "
        "especie en Filipinas y proyectaron el mayor riesgo de reemergencia hacia 2100 en un escenario optimista y la amenaza de una epidemia ya "
        "hacia 2060 en el más desfavorable [@geronimoisidro2025spatiotemporal]. Sobre el minador, Leite et al. advierten del uso innecesario de insecticidas "
        "sistémicos [@leite2022effects]. En conjunto, estos estudios justifican detectar a tiempo para aplicar solo cuando "
        "es necesario, y muestran que el pronóstico climático y el diagnóstico por imagen son enfoques complementarios, "
        "no sustitutos.",
        ("sub", "3.3 Detección temprana, monitoreo remoto y severidad (C2)"),
        "La detección que se adelanta a los síntomas visibles exige sensores distintos de la cámara del teléfono. Soares et "
        "al. distinguieron plántulas infectadas de roya a los 15 días de la inoculación, antes de las lesiones visibles, con "
        "imágenes multiespectrales desde un dron y una máquina de vectores de soporte, con 80 % de exactitud "
        "[@soares2022early]. Santos et al. diferenciaron hojas sanas y atacadas por el minador con índices de vegetación "
        "multiespectrales; el NDVI medio fue de 0,64 en hojas sanas y de 0,41 en hojas infestadas, y el GRNDVI fue el que "
        "mejor las separó [@santos2022vegetation]. Con imágenes aéreas RGB y 13 índices de vegetación, Vilela et al. estimaron "
        "la infestación del minador con cuatro algoritmos; la máquina de vectores de soporte y el descenso de gradiente "
        "estocástico fueron los mejores, con índices kappa de 0,6 y 0,67, y el bosque aleatorio tuvo un desempeño bajo "
        "[@vilela2024detection]. En otro trabajo, con imágenes Sentinel-2 procesadas en Google Earth Engine y nueve "
        "algoritmos, el bosque aleatorio fue el mejor, con exactitud de 0,86, kappa de 0,64 y precisión de 0,87 "
        "[@vilela2024remote]. En un extremo distinto, Lim et al. evaluaron con datos simulados de secuenciación un marco de "
        "aprendizaje automático basado en k-mers para detectar Hemileia vastatrix y Fusarium xylarioides; la depleción del "
        "huésped bajó el umbral práctico de detección a 0,05 %, un marco en dos etapas mantuvo una detección casi perfecta "
        "a partir de ese umbral y la transferibilidad entre fondos biológicos fue limitada [@lim2026machine].",
        "La estimación de la severidad es un segundo uso de la imagen. Romero-Benavides et al. estimaron el porcentaje de "
        "severidad de la roya con 1285 imágenes de campo y 606 máscaras de lesiones; el modelo de fundación SAM3 obtuvo el "
        "mejor desempeño (Dice de aproximadamente 0,91 e IoU de 0,83), DeepLabV3+ alcanzó un Dice de 0,86 y los métodos "
        "clásicos por umbral sobreestimaron el área enferma [@romerobenavides2026foundation]. Zuñiga Cajas et al. "
        "desarrollaron trece modelos convolucionales que clasifican lesiones por grado de severidad y reconocen limitaciones "
        "de robustez entre conjuntos de datos [@zunigacajas2025estimating]. Las revisiones generales coinciden en que el "
        "aprendizaje profundo supera a las técnicas clásicas [@jackulin2022comprehensive] y en que la falta de datos de campo "
        "etiquetados es el principal obstáculo para llevar estos modelos, incluidos los basados en biosensores, a la "
        "agricultura de precisión [@sharma2026machine].",
        ("sub", "3.4 Conjuntos de datos de hojas de café (C3)"),
        "Los datos son el insumo crítico, y su escala y condiciones de captura varían mucho (Tabla 4). Los conjuntos van de "
        "550 imágenes tomadas en campo en Arabia Saudita [@alfrhan2026hierarchical] a más de 58 000 imágenes en los "
        "conjuntos JMuBEN y JMuBEN2 [@venkatraman2026automated]. Estos últimos, tomados en una plantación de Kenia según un "
        "resumen [@gobinath2026enhancing], son usados por al menos cinco estudios incluidos "
        "[@venkatraman2026automated; @yamakawa2026automation; @gobinath2026enhancing; @baht2025hybrid; "
        "@alfrhan2026hierarchical], y BRACOL es usado por al menos cuatro [@fragoso2025coffee; @ardah2025robust; "
        "@ao2025deep; @pham2025enhancing]. Esta concentración implica que parte de las exactitudes reportadas proviene de "
        "los mismos pocos conjuntos y debe leerse con cautela. Entre los conjuntos colombianos, Aroca-Trujillo y Perez-Ruiz "
        "publicaron 6726 imágenes multiespectrales de hojas con y sin roya [@arocatrujillo2025colombian]; el conjunto "
        "peruano CoLeaf-DB aporta 1006 imágenes de deficiencias nutricionales [@tuestamonteza2023coleaf].",
        ("tabla", "datos"),
        "Dos estudios atacan el costo de etiquetar. Pham et al. propusieron un aprendizaje semisupervisado con rechazo de "
        "ambigüedad que, con solo 50 % de imágenes etiquetadas, logró precisiones de 99,46 % en café y 100 % en banano "
        "[@pham2025ambiguity]. Por su parte, un marco de aprendizaje activo mejoró el F1 en 1,7 y 0,9 puntos en los "
        "conjuntos VIECOLD y BRACOL con la misma cantidad de datos etiquetados, y con 35 % y 50 % de los datos etiquetados "
        "superó el desempeño que el mismo modelo base obtuvo con el conjunto completo [@pham2025enhancing]. Para BioCafe, que reúne 3736 imágenes "
        "de tres conjuntos públicos, estas estrategias muestran cómo ampliar los datos con menor costo de anotación.",
        ("sub", "3.5 Clasificación con redes convolucionales y modelos híbridos (C4)"),
        "La clasificación con aprendizaje por transferencia es el enfoque dominante (Tabla 5). Los trabajos sobre café "
        "reportan exactitudes altas en conjuntos controlados: Coffee-Net clasifica hojas sanas y con Phoma, minador, roya y "
        "Cercospora con 99,95 % [@bidarakundi2025coffee]; con transferencia, VGG16 llegó a 99,89 % y CoffNet a 97,88 % con "
        "125,93 imágenes por segundo [@adelaja2025leveraging]; EfficientNetB0 alcanzó 99,99 % entre 195 modelos preentrenados "
        "[@mansouri2024deep]. Las propuestas más recientes combinan componentes: redes convolucionales con transformadores "
        "[@mehta2025effresvit], extractores con clasificadores clásicos [@santamaria2026automatic; @apriani2026from], "
        "selección de características [@ardah2025robust] y optimización de hiperparámetros con metaheurísticas "
        "[@cetiner2025detection]. Estos híbridos suelen superar a sus referencias de base en el mismo conjunto, por ejemplo "
        "99 % frente a 94 %, 98 % y 96,36 % en un híbrido de InceptionV3 y DenseNet121 [@singh2024coffee], pero los márgenes "
        "son de pocos puntos porcentuales y la comparación entre estudios no es válida, porque los conjuntos y las "
        "particiones difieren.",
        ("tabla", "clasificacion"),
        "Una lectura crítica de la Tabla 5 muestra un efecto de techo: 10 de los 16 estudios reportan 99 % o más en alguna "
        "métrica, y los que declaran imágenes de campo o una partición más estricta reportan cifras menores, como 88,37 % "
        "[@arif2025detection] o 93,6 % de mAP50 con control de fuga de datos [@zhang2026cdms]. Cuando varios modelos "
        "rondan el 99 % en el mismo conjunto, la exactitud deja de discriminar entre ellos y cobran peso otros criterios: "
        "el tamaño del modelo, la latencia, la interpretabilidad y el desempeño en datos externos.",
        "Otras líneas completan el panorama. En detección de objetos, YOLOv8s fue el más eficaz entre YOLOv8 y YOLOv11 y sus "
        "variantes sobre BRACOL, con mAP de 54,5 % y 11,4 ms de inferencia [@fragoso2025coffee], y una variante ligera de YOLOv11 "
        "alcanzó mAP50 de 95,1 % y de 93,6 % bajo una partición que controla la fuga de datos [@zhang2026cdms]. En el "
        "diagnóstico de plagas, un modelo con grafos reportó 93,6625 % de exactitud sobre 2850 imágenes [@maruthai2025hybrid]; "
        "un transformador compacto clasificó la enfermedad de la baya del café con 97,70 % y solo 0,408 millones de "
        "parámetros [@abuhayi2025hybrid]. En interpretabilidad, ConvNext produjo mapas de activación menos dependientes "
        "del método de explicación que VGG16 o ResNet50 [@chavarro2024convnext], y XAI-CoffeeNet combinó LIME y SHAP con "
        "96,7 % de exactitud, aunque sus autores advierten que, al dividir por imagen y no por finca, las métricas son una "
        "cota superior [@alhazmi2026explainable]. Chavarro et al. compararon más de 800 modelos de transferencia para la roya "
        "y hallaron que la arquitectura base es el hiperparámetro de mayor efecto, con diferencias de hasta 70 % "
        "[@chavarro2023influence]. Fuera del café, Paymode y Malode confirman la eficacia del aprendizaje por transferencia "
        "con VGG para uva y tomate [@paymode2022transfer], y Thanammal Indu y Suja Priyadharsini reportan 98,53 % con una "
        "red residual con módulos de excitación sobre conjuntos que incluyen café [@thanammalindu2026deep].",
        ("sub", "3.6 Generalización y validación en condiciones de campo (C5)"),
        "Las exactitudes anteriores no se trasladan al campo con la misma facilidad (Tabla 6). Ahmad et al. mostraron que "
        "los modelos entrenados con imágenes de laboratorio no generalizan con igual exactitud a otros conjuntos: la mejor "
        "generalización fue de 81,60 %, y mejora al quitar el fondo o mezclar imágenes de laboratorio y de campo "
        "[@ahmad2023toward]. Con adaptación de dominio no supervisada, Wu et al. obtuvieron 56,06 % en PlantDoc y 96,78 % "
        "en otro conjunto, lo que muestra la variación entre fuentes [@wu2023from]. Jeon et al. recomponen el fondo para "
        "acercar las imágenes de laboratorio a las del cultivo [@jeon2026bridging], y Bouacida et al. reconocen hojas "
        "enfermas de cultivos no vistos centrándose en las lesiones [@bouacida2025innovative].",
        ("tabla", "campo"),
        "En café, un estudio de enfermedades de la hoja con fondos complejos mejoró MobileNetV2 con una segmentación C-Grabcut modificada, "
        "que alcanzó IoU de 0,8369 y exactitud de 94,83 % [@novanti2025modification]. AlFrhan y Almaleh recogieron 550 "
        "imágenes de campo en Arabia Saudita; con datos solo locales, la clasificación de enfermedad llegó a 68,66 % y la de "
        "severidad a 78,12 %, y al integrar muestras de JMuBEN el desempeño subió a 97,76 % y 97,37 %, resultados que los autores "
        "interpretan como efecto de más diversidad visual y no como estimación del desempeño en despliegue "
        "[@alfrhan2026hierarchical]. Arif et al., con 843 imágenes de campo sin aumento sintético, obtuvieron 88,37 % con "
        "EfficientNet-B0 y 85,12 % con un transformador, y observaron que ambos confunden la roya con el moho de hollín "
        "[@arif2025detection]. Sultana et al. entrenaron un modelo generalizado con 11 enfermedades de 20 cultivos, que "
        "incluye café, y obtuvieron 97,58 % con DenseNet-121 [@sultana2025generalized]. Estos resultados indican que la "
        "caída de exactitud entre el conjunto controlado y el campo es un patrón coherente con la literatura; BioCafe lo reproduce al pasar "
        "de 0,94 en la prueba interna a 0,81 en un conjunto externo.",
        ("sub", "3.7 Computación paralela, distribuida y federada (C6 y C8)"),
        "Los siete estudios de estos constructos provienen de la búsqueda en Crossref y no tratan café (Tabla 7); ninguno de "
        "los 40 resúmenes añadidos por Scopus describe entrenamiento en GPU, paralelo o distribuido ni aprendizaje "
        "federado. Las revisiones distinguen el paralelismo de datos, en el que cada GPU entrena una copia del modelo con "
        "una parte de las imágenes, del paralelismo de modelo, que reparte el modelo entre dispositivos "
        "[@romerosandi2024snapshot; @liang2023survey]. En un caso de clasificación de imágenes médicas, el paralelismo de "
        "modelo obtuvo 62,13 % de exactitud frente a 55,72 % y una aceleración de 1,38 veces [@patil2023study]. Cuando el "
        "entrenamiento se distribuye en un clúster con TensorFlow y Horovod, la operación Allreduce de MPI, que suma los "
        "gradientes, determina el rendimiento: elegir bien su implementación acelera el entrenamiento de redes "
        "convolucionales entre 1,2 y 2,8 veces [@castello2023analyzing]. En el extremo federado, AGRIFOLD entrena una red "
        "ligera entre varios participantes sin compartir las imágenes y compara cinco métodos de agregación en 12 conjuntos "
        "[@piccialli2025agrifold].",
        ("tabla", "paralelo"),
        "Estos estudios aportan principios, no evidencia en café. Los resúmenes no permiten estimar cuánto se acelera el "
        "entrenamiento de un clasificador de hojas de café con más de una GPU, ni qué costo de comunicación tendría un "
        "aprendizaje federado entre fincas con conectividad limitada.",
        ("sub", "3.8 Inferencia móvil y en el borde (C7)"),
        "El despliegue en el teléfono o en un dispositivo de borde es el segundo constructo más poblado (Tabla 8). Trece "
        "de los 40 resúmenes añadidos por Scopus mencionan el teléfono, el borde o el tiempo real. Los modelos ligeros "
        "permiten diagnosticar sin conexión: RTR_Lite_MobileNet logra 90,84 % en un conjunto de café y funciona en "
        "Raspberry Pi 4 y 5 con baja latencia y bajo consumo de memoria [@duhan2025lite]; Bordin Yamashita y Leite "
        "ejecutaron redes convolucionales en una placa de bajo costo, sin internet, con exactitudes cercanas a 98 % y 96 % "
        "[@bordinyamashita2023coffee]; y Araaf et al. desplegaron YOLOv8 en un dispositivo de borde integrado a un equipo "
        "de poda de hojas con roya [@araaf2024coffee]. CDMS-YOLO redujo su velocidad a 135,41 cuadros por segundo en una "
        "Jetson Orin Nano, un 33,5 % menos que su base, y aun así cumple con el tiempo real [@zhang2026cdms]. En "
        "MobileNetV2, ubicar módulos de atención solo en la mitad de los bloques fue mejor que ponerlos en todos; con ECA "
        "en los bloques de los extremos se obtuvo una exactitud de 0,9161 y 4,67 ms de inferencia [@muhathir2026attention]. La cuantización redujo MobileNetV3-small de cerca de 1,5 millones a 0,93 "
        "millones de parámetros sin perder 99,50 % de exactitud [@khan2023plant].",
        ("tabla", "borde"),
        "Respecto del esquema de despliegue, Nayak et al. compararon modelos para arroz y encontraron que MobileNetV2 es "
        "el más adecuado para una aplicación de teléfono sin conexión, mientras que ResNet50 rindió mejor en la nube; su sistema "
        "reentrena el modelo en un servidor con imágenes nuevas y lo actualiza en el teléfono [@nayak2023application]. Otras "
        "aplicaciones envían la foto a un servidor: la de cacao diagnostica en la nube [@kumi2022cocoa] y la de Ramana Reddy "
        "et al. usa un servicio web para la inferencia y estima la severidad [@ramanareddy2025deep]. Entre las aplicaciones "
        "para café, una incorpora geolocalización GPS para el reporte en sitio [@hitimana2024revolutionizing], otra se "
        "evaluó con la norma ISO/IEC 25010 y obtuvo una media de 4,52 [@awis2026smart], y un sistema peruano obtuvo "
        "92 % de exactitud global en una aplicación web móvil [@masgoventura2026image]. La revisión de modelos YOLO anticipa "
        "como línea futura el uso de variantes ligeras en el teléfono [@gupta2025deep], y los retos de desplegar modelos en "
        "tiempo real en fincas siguen siendo un tema abierto [@ghazal2024computer].",
    ]),
    ("DISCUSIÓN Y CONCLUSIONES", [
        ("sub", "4.1 Respuesta a las preguntas de la revisión"),
        "Respecto de PR1, la roya y el minador siguen causando pérdidas incluso con manejo preventivo "
        "[@aristizabal2022monitoring; @leite2022effects], y el monitoreo es principalmente visual "
        "[@rodriguezgallo2024coffee]. La detección que se adelanta a los síntomas se ha demostrado con sensores "
        "multiespectrales y, en simulación, con secuenciación [@soares2022early; @lim2026machine], mientras que la imagen RGB estima la "
        "severidad [@romerobenavides2026foundation] y el pronóstico climático anticipa el riesgo "
        "[@wanyonyi2026comparative; @deoliveiraaparecido2026predictive].",
        "Respecto de PR2, el aprendizaje por transferencia con redes convolucionales y modelos híbridos clasifica las "
        "enfermedades de la hoja del café con exactitudes de 85 % a más de 99 % en conjuntos controlados "
        "[@bidarakundi2025coffee; @mansouri2024deep; @arif2025detection], pero la exactitud depende de la partición y "
        "del conjunto, y cae con imágenes de campo o de otras fuentes [@ahmad2023toward; @alfrhan2026hierarchical]. La "
        "evidencia de adaptación de dominio, de recomposición del fondo y de segmentación previa es prometedora, pero "
        "todavía no está validada en café con fotos de fincas colombianas.",
        "Respecto de PR3, la inferencia en el dispositivo es una práctica consolidada con modelos ligeros "
        "[@duhan2025lite; @khan2023plant; @zhang2026cdms], mientras que la evidencia sobre computación paralela y "
        "distribuida en café es escasa: los principios provienen de otros dominios [@castello2023analyzing; "
        "@patil2023study; @piccialli2025agrifold].",
        ("sub", "4.2 Implicaciones para BioCafe"),
        "La literatura respalda las decisiones principales del prototipo. El aprendizaje por transferencia, con una "
        "arquitectura elegida por comparación, es la práctica dominante [@chavarro2023influence; @mansouri2024deep]; "
        "BioCafe eligió EfficientNet-B0 tras compararla con MobileNetV2, y en la literatura EfficientNet-B0 obtuvo la mejor exactitud entre 195 modelos preentrenados [@mansouri2024deep] y se mostró más "
        "robusta y adecuada para móvil y borde que un transformador en imágenes de campo [@arif2025detection]. El "
        "diagnóstico en el dispositivo, sin conexión, está documentado para café [@bordinyamashita2023coffee; "
        "@duhan2025lite] y el esquema de entrenar en la nube y diagnosticar en el teléfono coincide con el de Nayak et al. "
        "[@nayak2023application]. La brecha de 0,94 a 0,81 entre la prueba interna y la externa de BioCafe es del mismo "
        "orden que la caída que reportan los estudios de generalización. La Tabla 9 resume el contraste entre las decisiones "
        "del prototipo y la evidencia revisada.",
        ("tabla", "implicaciones"),
        "La literatura también señala mejoras concretas. Primero, incorporar fotos colombianas, empezando por el conjunto de "
        "Aroca-Trujillo y Perez-Ruiz [@arocatrujillo2025colombian], y validar con fotos de fincas de Norte de Santander. "
        "Segundo, aplicar técnicas de generalización, como la recomposición del fondo o la segmentación previa, y "
        "evaluar con particiones por finca [@jeon2026bridging; @novanti2025modification; @alhazmi2026explainable]. "
        "Tercero, reducir el costo de anotación con aprendizaje activo o semisupervisado [@pham2025enhancing; "
        "@pham2025ambiguity]. Cuarto, medir la severidad, para decidir cuándo aplicar [@romerobenavides2026foundation]. "
        "Quinto, cuando el volumen de datos crezca, distribuir el reentrenamiento con paralelismo de datos "
        "[@castello2023analyzing] y, a más largo plazo, explorar el aprendizaje federado entre fincas "
        "[@piccialli2025agrifold].",
        ("sub", "4.3 Brechas de la literatura"),
        "Se identifican cuatro brechas. (i) La validación externa y por finca es la excepción: la mayoría de los estudios "
        "reporta exactitud en una partición de un solo conjunto, y solo algunos usan particiones más estrictas, como la "
        "controlada contra fuga de datos [@zhang2026cdms], o advierten que la partición por imagen sobreestima el "
        "desempeño [@alhazmi2026explainable]. (ii) La detección presintomática se ha probado con sensores "
        "especializados, no con la cámara de un teléfono. (iii) Ninguno de los 72 resúmenes menciona la arañita roja, la clase más débil de "
        "BioCafe, aunque las cadenas de búsqueda no la incluyeron como término propio. (iv) La evidencia sobre computación "
        "paralela, distribuida y federada aplicada al café no aparece en el corpus recuperado.",
        ("sub", "4.4 Amenazas a la validez"),
        "Esta revisión tiene límites propios. Se consultaron dos fuentes y, en Crossref, solo los diez primeros resultados "
        "por búsqueda. La cadena de Scopus es específica de visión por computador y café, y por eso sesga el corpus hacia la "
        "clasificación. La extracción se hizo con resúmenes, no con el texto completo, y algunos resúmenes están truncados "
        "o no declaran el protocolo de evaluación. No se aplicó una escala formal de riesgo de sesgo ni se hizo "
        "metaanálisis, y las cifras de exactitud no son comparables por diferencias de conjunto y partición. La "
        "exclusión de nueve estudios sin resumen recuperable puede haber omitido evidencia relevante. Las cifras de "
        "BioCafe provienen del repositorio del proyecto y no han sido sometidas a revisión externa.",
        ("sub", "4.5 Trabajo futuro"),
        "Se propone reentrenar BioCafe con fotos colombianas, medir su desempeño con particiones por finca en Norte de "
        "Santander, reforzar la clase arañita roja, evaluar la severidad como salida adicional y estudiar con experimentos "
        "propios el entrenamiento con varias GPU. En cuanto a la revisión, se recomienda ampliarla con otras bases de datos "
        "(por ejemplo, Web of Science), leer el texto completo de los estudios incluidos y repetir la búsqueda con términos "
        "de computación paralela y distribuida en Scopus.",
        ("sub", "4.6 Conclusiones"),
        "Se incluyeron 72 estudios publicados entre 2022 y 2026, identificados en Crossref y Scopus. La revisión confirma "
        "que la clasificación de la hoja con aprendizaje por transferencia y modelos ligeros es viable y que su ejecución "
        "sin conexión en el teléfono es una práctica documentada, en línea con la arquitectura de BioCafe. También muestra "
        "que la exactitud reportada en conjuntos controlados no basta para anticipar el desempeño en campo, y que la "
        "evidencia sobre computación paralela y distribuida aplicada al café es escasa. Por ello, el principal trabajo "
        "pendiente del proyecto es la validación externa con fotos de fincas colombianas.",
    ]),
]

IA_USO = (
    "se usó para formular las cadenas de búsqueda, para ejecutar y verificar las búsquedas en Crossref y procesar la "
    "exportación de Scopus (sección 2), para integrar y deduplicar ambas fuentes, para organizar los datos extraídos de "
    "los resúmenes, para redactar el borrador del manuscrito a partir de los artículos seleccionados y de la "
    "documentación del proyecto elaborada por los autores, para generar las figuras y las tablas, para traducir el "
    "Resumen al Abstract y para adaptar el manuscrito a la plantilla de la revista"
)
