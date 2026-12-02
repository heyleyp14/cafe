"""Text of the IEEE article about the whole BioCafe project (not a review).

Citations use [@key] or [@key1; @key2] with the keys of datos/referencias_proyecto.json;
generar_articulo_proyecto.py numbers them in order of first appearance.
Every figure about BioCafe comes from the repository (docs/resultados.md, docs/decisiones.md,
ml/outputs/). Figures quoted from other works come from their abstracts, read on Crossref,
DataCite or OpenAlex on 2026-12-01.
"""
from contenido import AUTORES, IDENTIFICACION, CORREO, AFILIACION  # same authors as the review

TITULO = ("BioCafe: clasificación de plagas y enfermedades en hojas de café en el teléfono con aprendizaje "
          "profundo y computación paralela")
TITLE_EN = ("BioCafe: on-device classification of coffee leaf pests and diseases with deep learning and "
            "parallel computing")

RESUMEN = (
    "La roya, el minador y la arañita roja afectan las hojas del café, y en las fincas su detección sigue dependiendo "
    "de la inspección visual. Este artículo presenta BioCafe, el prototipo del proyecto «Sistema de detección temprana "
    "de plagas y enfermedades en cultivos de café» de la Universidad de Pamplona: una aplicación Android que clasifica la "
    "foto de una hoja en cuatro clases (arañita roja, minador, roya y sana) sin conexión a internet. El modelo es una "
    "EfficientNet-B0 preentrenada en ImageNet y ajustada con 3736 imágenes de tres conjuntos públicos (RoCoLe, DECAFIA y "
    "BRACOL), deduplicadas y repartidas sin fuga entre particiones. El entrenamiento se ejecutó en una GPU Tesla T4 en "
    "1671 s. La arquitectura y el umbral de confianza se eligieron con una fuente no vista, y el modelo congelado se "
    "evaluó una sola vez en JMuBEN, un conjunto independiente de Kenia. La exactitud fue de 0,9388 en el test interno y "
    "de 0,8125 en JMuBEN (F1 macro 0,7806). En un Motorola edge 30, la inferencia tarda 48 ms (mediana), y las "
    "probabilidades coinciden con las de Python con una diferencia máxima de 6×10⁻⁷. Las limitaciones principales son "
    "la arañita roja, con una sola fuente de datos, y la falta de una validación con fotos de fincas colombianas.")

PALABRAS_CLAVE = ("aprendizaje profundo, aprendizaje por transferencia, café, computación paralela, EfficientNet, "
                  "inferencia en el dispositivo, minador, roya")

ABSTRACT = (
    "Coffee leaf rust, leaf miner and red spider mite damage coffee leaves, and on-farm detection still relies on visual "
    "inspection. This paper presents BioCafe, the prototype of the project \"Early detection system for pests and diseases "
    "in coffee crops\" at the University of Pamplona: an Android application that classifies a photo of a leaf into four "
    "classes (red spider mite, leaf miner, rust and healthy) without an internet connection. The model is an "
    "EfficientNet-B0 pretrained on ImageNet and fine-tuned on 3736 images from three public datasets (RoCoLe, DECAFIA and "
    "BRACOL), deduplicated and split without leakage between partitions. Training ran on a Tesla T4 GPU in 1671 s. The "
    "architecture and the confidence threshold were chosen on an unseen source, and the frozen model was evaluated once "
    "on JMuBEN, an independent dataset from Kenya. Accuracy was 0.9388 on the internal test set and 0.8125 on JMuBEN "
    "(macro F1 0.7806). On a Motorola edge 30, inference takes 48 ms (median), and the probabilities match those computed "
    "in Python within 6×10⁻⁷. The main limitations are the red spider mite class, backed by a single data source, and "
    "the lack of validation with photos from Colombian farms.")

INDEX_TERMS = ("coffee, coffee leaf rust, deep learning, EfficientNet, leaf miner, on-device inference, parallel "
               "computing, transfer learning")

# ---------------------------------------------------------------- tables
TABLAS = {
    "datos": {
        "titulo": "Conjuntos de datos usados y su función",
        "encabezado": ["Conjunto", "Origen", "Clases usadas", "Función"],
        "filas": [
            ("RoCoLe [@parragaalava2019; @rocole2019data]", "Ecuador, robusta, teléfono", "arañita roja, roya, sana", "Entrenar"),
            ("DECAFIA [@decafia2026; @silva2020data]", "Santander (Colombia)", "minador, roya, sana", "Entrenar"),
            ("BRACOL [@esgario2020; @bracol2019data]", "Brasil, arábica", "minador, roya, sana", "Elegir y entrenar"),
            ("JMuBEN [@jepkoech2021; @jmuben2021data; @jmuben2_2021data]", "Kenia, arábica", "minador, roya, sana", "Prueba final"),
        ],
        "anchos": [1.0, 0.85, 0.85, 0.7],
        "nota": "DECAFIA redistribuye imágenes de Silva et al. [@silva2020data]. JMuBEN no contiene arañita roja.",
    },
    "particion": {
        "titulo": "Imágenes por clase y partición después de deduplicar",
        "encabezado": ["Clase", "Entrenamiento", "Validación", "Test", "Total"],
        "filas": [
            ("Arañita roja", 108, 22, 22, 152),
            ("Minador", 438, 94, 93, 625),
            ("Roya", 955, 204, 203, 1362),
            ("Sana", 1121, 238, 238, 1597),
            ("Total", 2622, 558, 556, 3736),
        ],
        "anchos": [0.8, 0.9, 0.7, 0.45, 0.5],
        "nota": "Reparto 70/15/15 estratificado por fuente y clase, con semilla 42; desviación máxima de 0,0105.",
    },
    "etapa1": {
        "titulo": "Selección de arquitectura: entrenamiento sin BRACOL y medición en BRACOL",
        "encabezado": ["Modelo", "Exactitud", "F1 macro", "Recall minador"],
        "filas": [
            ("v1 MobileNetV2 (3 clases)", "0,6872", "0,6260", "0,4466"),
            ("v2 MobileNetV2 (3 clases)", "0,7767", "0,7313", "0,3676"),
            ("v2 EfficientNet-B0 (3 clases)", "0,8581", "0,8494", "0,6087"),
            ("v3 EfficientNet-B0 (4 clases)", "0,8663", "0,8637", "0,6245"),
        ],
        "anchos": [1.45, 0.65, 0.6, 0.7],
        "nota": "F1 macro sobre las tres clases que contiene BRACOL.",
    },
    "test": {
        "titulo": "Desempeño por clase en el test interno (556 imágenes)",
        "encabezado": ["Clase", "Precisión", "Recall", "F1", "Imágenes"],
        "filas": [
            ("Arañita roja", "0,5417", "0,5909", "0,5652", 22),
            ("Minador", "0,9891", "0,9785", "0,9838", 93),
            ("Roya", "0,9268", "0,9360", "0,9314", 203),
            ("Sana", "0,9702", "0,9580", "0,9641", 238),
        ],
        "anchos": [0.85, 0.6, 0.55, 0.5, 0.75],
        "nota": "Exactitud: 0,9388. F1 macro: 0,8611.",
    },
    "jmuben": {
        "titulo": "Evaluación en el conjunto final JMuBEN (44 297 imágenes)",
        "encabezado": ["Modelo", "Exactitud", "F1 macro", "Recall minador", "Recall roya", "Recall sana"],
        "filas": [
            ("v1", "0,6137", "0,5895", "0,3374", "0,8388", "0,7619"),
            ("v2", "0,8003", "0,7658", "0,5458", "0,8637", "1,0000"),
            ("v3", "0,8125", "0,7806", "0,5722", "0,8752", "1,0000"),
        ],
        "anchos": [0.55, 0.6, 0.55, 0.6, 0.55, 0.55],
        "nota": "Cada versión se evaluó con el modelo y el umbral ya confirmados en git antes de abrir el conjunto.",
    },
    "movil": {
        "titulo": "Modelo convertido y comportamiento en el teléfono",
        "encabezado": ["Medida", "Valor"],
        "filas": [
            ("Tamaño TFLite float32 (el de la app)", "16 077 592 bytes"),
            ("Tamaño TFLite con cuantización dinámica", "4 573 960 bytes"),
            ("Dif. máx. Keras vs. float32 (100 imágenes)", "0,000443"),
            ("Dif. máx. Keras vs. cuantizado", "0,157247"),
            ("Paridad nivel 1 en Android (dif. máx.)", "6×10⁻⁷ (límite 0,01)"),
            ("Paridad nivel 2 (flujo completo)", "10 de 10 clases iguales"),
            ("Latencia, 4 hilos (mediana / p95)", "48 ms / 49 ms"),
            ("Latencia, 2 hilos (mediana / p95)", "48 ms / 50 ms"),
        ],
        "anchos": [2.1, 1.3],
        "nota": "Teléfono: Motorola edge 30, Android 14, arm64-v8a; 50 medidas por configuración.",
    },
}

FIGURAS = {
    "arquitectura": "Arquitectura de BioCafe: preparación de datos y entrenamiento en GPU, conversión a TFLite e inferencia "
                    "en el teléfono sin conexión.",
    "versiones": "F1 macro de cada versión en las dos fuentes no vistas: BRACOL (selección) y JMuBEN (prueba final).",
    "confusion": "Matriz de confusión del modelo v3 en el test interno. Filas: clase real; columnas: predicción.",
    "app": "Pantallas de BioCafe: inicio (izquierda) y resultado con la clase, las tres clases más probables y la ficha "
           "informativa (derecha).",
}

# ---------------------------------------------------------------- sections
# Blocks: str = paragraph; ("sub", text); ("tabla", id); ("figura", id); ("ecuacion", text, number).
SECCIONES = [
    ("Introducción", [
        "La roya del café, causada por el hongo Hemileia vastatrix, es la enfermedad más importante del café arábica y "
        "puede causar pérdidas de rendimiento de hasta 35 % [@talhinhas2017]. En Colombia, la epidemia de 2008 a 2011 "
        "redujo la producción en 31 % en promedio respecto a 2007 [@avelino2015]. A la roya se suman plagas como el "
        "minador de la hoja (Leucoptera coffeella), cuyas larvas se alimentan dentro de la hoja y pueden provocar "
        "defoliación cuando su población es alta [@ramirez2021], y el ácaro rojo Oligonychus ilicis, conocido como "
        "arañita roja [@tuelher2014]. Detectarlas a tiempo permite actuar antes de que se extiendan; por eso existen programas de monitoreo "
        "en campo, como el de 30 lotes de café en Hawái, que recorren los cultivos para registrar la incidencia de la "
        "roya [@aristizabal2022]. Ese monitoreo es visual y depende de la experiencia de quien recorre el lote.",
        "El aprendizaje profundo abrió la posibilidad de diagnosticar desde el teléfono. Mohanty et al. entrenaron una red "
        "convolucional con 54 306 imágenes de hojas tomadas en condiciones controladas y obtuvieron 99,35 % de exactitud "
        "en 26 enfermedades de 14 cultivos [@mohanty2016], y Ferentinos comparó varias arquitecturas para el mismo "
        "problema [@ferentinos2018]. Sin embargo, esas cifras se obtienen con imágenes parecidas a las de entrenamiento. "
        "Cuando el modelo recibe fotos de otro origen, su desempeño cae [@ahmad2023; @wu2023], porque aprende rasgos del "
        "conjunto de datos que no se trasladan al campo [@barbedo2018; @geirhos2020].",
        "Este artículo presenta BioCafe, el prototipo del proyecto «Sistema de detección temprana de plagas y enfermedades "
        "en cultivos de café» de la Universidad de Pamplona. Es una aplicación Android que toma o recibe la foto de una "
        "hoja y la clasifica en arañita roja, minador, roya o sana, sin conexión a internet. El proyecto combina dos "
        "áreas: los sistemas inteligentes, en el modelo de visión por computador, y la computación paralela, en el "
        "entrenamiento en GPU, en la preparación concurrente de los datos y en la inferencia con varios hilos en el "
        "teléfono.",
        "Las contribuciones son cuatro: 1) una canalización de datos que combina tres conjuntos públicos, elimina "
        "duplicados entre ellos y reparte las imágenes sin fuga entre particiones; 2) una selección de arquitectura y de "
        "umbral hecha con una fuente que el modelo no vio, seguida de una única evaluación en un conjunto independiente; "
        "3) una aplicación que ejecuta el modelo en el teléfono con la misma salida que en Python, y 4) un reporte de "
        "las limitaciones medidas, incluida la clase menos respaldada.",
        "El resto del artículo se organiza así: la sección II resume los trabajos relacionados; la sección III describe "
        "los datos, el modelo, el entrenamiento, el despliegue y el uso de la computación paralela; la sección IV "
        "presenta los resultados; la sección V los discute y la sección VI concluye.",
    ]),
    ("Trabajos relacionados", [
        ("sub", "A. Clasificación de afectaciones en hojas de café"),
        "Esgario et al. publicaron BRACOL, con hojas de café arábica de Brasil, y lo usaron para clasificar el estrés "
        "biótico y estimar su severidad con redes convolucionales [@esgario2020]. Chavarro et al. estudiaron cómo la "
        "arquitectura base, el optimizador y la tasa de aprendizaje cambian el desempeño de ocho modelos preentrenados "
        "en la detección de roya [@chavarro2023]. Adelaja y Pranggono compararon ResNet101, Xception, VGG16 y un modelo "
        "propio, con exactitudes de 97,30 % a 99,89 % [@adelaja2025], y Coffee-Net clasifica phoma, minador, roya y "
        "cercospora a partir de parches generados por una red de regiones [@bidarakundi2025]. Estos trabajos reportan "
        "exactitudes altas, medidas dentro del mismo conjunto de datos con el que se entrenó.",
        ("sub", "B. Generalización fuera del conjunto de entrenamiento"),
        "Ahmad et al. evaluaron modelos de enfermedades del maíz con cinco conjuntos de datos y mostraron que los "
        "entrenados con imágenes de laboratorio no alcanzan la misma exactitud en campo [@ahmad2023]. Wu et al. "
        "atribuyen el problema al cambio de dominio entre conjuntos y proponen adaptación de dominio no supervisada "
        "[@wu2023]. Kapoor y Narayanan encontraron fuga de datos en 294 artículos de 17 campos, en algunos casos con "
        "conclusiones demasiado optimistas [@kapoor2023]. Por eso BioCafe separa la fuente con la que se toman "
        "decisiones de la fuente con la que se reporta el resultado final.",
        ("sub", "C. Modelos ligeros y diagnóstico en el borde"),
        "MobileNetV2 [@sandler2018] y EfficientNet [@tan2019] fueron diseñadas para dar buena exactitud con pocos "
        "parámetros, lo que las hace aptas para teléfonos. Bordin Yamashita y Leite embebieron redes convolucionales en "
        "una placa de bajo costo para clasificar enfermedades del café sin internet, con exactitudes cercanas a 98 % y "
        "96 % [@bordinyamashita2023]. Khan et al. redujeron con cuantización el tamaño de una MobileNetV3 para "
        "dispositivos de borde [@khan2023], siguiendo la técnica de Jacob et al. [@jacob2018], y Duhan et al. "
        "propusieron una variante ligera de MobileNetV2 para dispositivos con recursos limitados [@duhan2025].",
    ]),
    ("Materiales y métodos", [
        ("sub", "A. Arquitectura general"),
        "La Fig. 1 resume el sistema. Una canalización en Python prepara los datos, entrena el modelo en una GPU en la "
        "nube y lo convierte a TensorFlow Lite [@abadi2016]. La aplicación Android lleva el modelo dentro del paquete, "
        "captura la foto con CameraX [@camerax] y ejecuta la inferencia con LiteRT [@litert] en el procesador del "
        "teléfono. La app no declara el permiso de internet.",
        ("figura", "arquitectura"),
        ("sub", "B. Conjuntos de datos"),
        "Se usaron cuatro conjuntos públicos con licencia CC BY 4.0 (Tabla I). RoCoLe tiene 1560 fotos de hojas de café "
        "robusta tomadas con un teléfono en un mismo campo, con hojas sanas, con roya y con ácaros rojos visibles "
        "[@parragaalava2019]. DECAFIA reúne 2786 imágenes anotadas para detección de objetos en condiciones andinas "
        "colombianas, con roya, minador y defoliación por gorgojos [@decafia2026]. BRACOL contiene hojas de café arábica "
        "de Brasil [@esgario2020]. JMuBEN y JMuBEN2 suman 58 555 imágenes de hojas de arábica tomadas en Kenia "
        "[@jepkoech2021]; de ellas se usaron las clases roya, minador y sana.",
        ("tabla", "datos"),
        "Las etiquetas se unificaron con reglas fijas. En RoCoLe, los cuatro niveles de roya pasan a «roya» y los ácaros "
        "a «arañita roja». En DECAFIA, la clase de la hoja es la afectación con más instancias anotadas; si domina la "
        "defoliación por gorgojos o hay empate, la imagen se descarta, y si no hay afectaciones, la hoja es «sana». En "
        "BRACOL se usó el estrés predominante y se excluyeron phoma y cercospora, que no son clases del proyecto.",
        ("sub", "C. Deduplicación y partición sin fuga"),
        "Algunos conjuntos redistribuyen imágenes de otros: DECAFIA incluye hojas sanas de RoCoLe rotadas, reflejadas o "
        "reescaladas. Si la misma hoja cae en entrenamiento y en test, la exactitud medida es falsa [@kapoor2023]. Por "
        "eso, antes de dividir, cada imagen se comparó con todas las demás por MD5 y por un hash perceptual dHash de 256 "
        "bits calculado sobre sus ocho orientaciones. Con distancia de Hamming de hasta 40 se conservó una sola copia; "
        "entre 41 y 52 las imágenes se obligaron a caer en la misma partición. Las fotos de una misma planta de RoCoLe se "
        "agruparon. Se eliminaron 538 duplicados, y quedaron 3736 imágenes con cero coincidencias entre particiones por "
        "MD5 y por hash perceptual.",
        "La partición 70/15/15 se estratificó por fuente y clase, con semilla 42 (Tabla II). Estratificar por fuente "
        "corrigió un sesgo de la primera versión, en la que RoCoLe era el 67 % del entrenamiento y cerca del 3 % del "
        "test. Las imágenes se guardaron con un lado mayor de 512 px y el modelo las recibe en 224×224 píxeles.",
        ("tabla", "particion"),
        ("sub", "D. Modelo y entrenamiento"),
        "El modelo es una EfficientNet-B0 [@tan2019] preentrenada en ImageNet [@deng2009], seguida de una capa de "
        "promedio global, un dropout de 0,2 y una capa densa de cuatro salidas con softmax. La normalización de la "
        "entrada va dentro del modelo, de modo que la app le entrega los píxeles en el rango 0 a 255. El entrenamiento "
        "tiene dos etapas: primero se entrena solo la cabeza, con la base congelada y tasa de aprendizaje de 10⁻³; "
        "después se descongela toda la base, salvo las capas de normalización por lotes, y se ajusta con 10⁻⁴. Se usó "
        "Adam [@kingma2014], lotes de 32 imágenes, entropía cruzada con suavizado de etiquetas de 0,1 [@szegedy2016] y "
        "parada temprana sobre la pérdida de validación, con paciencia de 4 y 6 épocas y reducción de la tasa de "
        "aprendizaje en la segunda etapa.",
        "El aumento de datos aplica giros horizontales y verticales, rotaciones de hasta 90°, acercamientos, "
        "traslaciones de hasta 15 % y variaciones de color. Para compensar el desbalance, cada imagen recibe un peso "
        "según su estrato (fuente y clase), en lugar de un peso por clase, para que ninguna fuente domine el "
        "aprendizaje. El modelo final se detuvo tras 10 épocas de la primera etapa y 22 de la segunda.",
        ("sub", "E. Selección de arquitectura y de umbral"),
        "Las decisiones se tomaron en dos etapas para no usar el conjunto final más de una vez. En la etapa 1, cada "
        "arquitectura candidata se entrenó con RoCoLe y DECAFIA y se midió en BRACOL, una fuente que no había visto. La "
        "arquitectura ganadora se reentrenó después con las tres fuentes y se congeló en git, con su umbral y su código, "
        "antes de abrir JMuBEN.",
        "La app solo afirma una clase cuando la probabilidad más alta p₁ supera un umbral τ. El umbral se fijó en "
        "τ = 0,60, el menor valor con el que la exactitud sobre las imágenes aceptadas alcanzaba 0,90 en BRACOL; la "
        "misma regla aplicada a la validación interna daba 0,40, que lo acepta todo. Además, como el modelo confunde la "
        "arañita roja con la roya, se definió una regla de duda:",
        ("ecuacion", "duda = {c₁, c₂} = {arañita roja, roya} ∧ (p₁ − p₂) < 0,4", 1),
        "donde c₁ y c₂ son las dos clases más probables y p₁ y p₂ sus probabilidades. El margen de 0,4 se calibró con "
        "validación cruzada de tres particiones: con él, la precisión de las arañitas rojas afirmadas sube de 0,58 a "
        "0,74. Cuando la regla se activa, la app muestra ambas clases en lugar de afirmar una.",
        ("sub", "F. Evaluación"),
        "Se reportan la exactitud, la precisión, el recall y el F1 por clase, y el F1 macro, que pesa igual las clases "
        "pequeñas. La calibración se midió con el error de calibración esperado (ECE) en 15 intervalos [@guo2017]:",
        ("ecuacion", "ECE = Σₘ (|Bₘ| / n) · |acc(Bₘ) − conf(Bₘ)|", 2),
        "donde Bₘ es el conjunto de predicciones cuya confianza cae en el intervalo m, y acc y conf son su exactitud y "
        "su confianza media. La cifra que estima el comportamiento con imágenes nuevas es la de JMuBEN, no la del test "
        "interno.",
        ("sub", "G. Conversión y aplicación móvil"),
        "El modelo se exportó a TensorFlow Lite en dos variantes: float32 y con cuantización de rango dinámico "
        "[@jacob2018]. La paridad se comprobó en dos niveles: el modelo aislado, con los mismos tensores de entrada en "
        "Python y en Android, y el flujo completo, desde el archivo JPEG hasta la clase. La versión cuantizada ocupa "
        "menos, pero sus probabilidades dependen del procesador y superaban el límite de 0,01 en 2 de 10 imágenes; por "
        "eso la app lleva el modelo float32.",
        "La aplicación está escrita en Kotlin con Jetpack Compose. La foto viene de la cámara, a través de CameraX "
        "[@camerax], o de la galería, y se redimensiona a 224×224. El resultado muestra la clase, su confianza, las tres "
        "clases más probables y una ficha con los síntomas y las condiciones favorables de la afectación. Si la "
        "confianza no alcanza el umbral, la app informa que no pudo determinar la clase con seguridad, en lugar de dar una.",
        ("sub", "H. Computación paralela en el sistema"),
        "El paralelismo aparece en tres niveles. En el entrenamiento, las convoluciones de cada lote se ejecutan en "
        "paralelo de datos sobre los miles de núcleos de una GPU NVIDIA Tesla T4, programada mediante CUDA "
        "[@nickolls2008]. En la entrada de datos, la lectura, el aumento y el redimensionado de imágenes se ejecutan "
        "en varios hilos de CPU con tf.data, y la precarga de lotes solapa ese trabajo con el cómputo de la GPU, una "
        "forma de paralelismo en tubería. En el teléfono, el intérprete de LiteRT reparte la inferencia en hilos del "
        "procesador, y la clasificación corre en una corrutina de Kotlin fuera del hilo de la interfaz.",
        "No se usó entrenamiento distribuido en varias GPU. Con 3736 imágenes, un entrenamiento completo tarda menos de "
        "media hora en una sola GPU, y repartirlo entre nodos añadiría costo de comunicación sin un beneficio claro. "
        "Las técnicas de paralelismo de datos y de modelo que describe la literatura [@bennun2019; @romerosandi2024] "
        "serían útiles si el conjunto de datos creciera con fotos de campo.",
    ]),
    ("Resultados", [
        ("sub", "A. Selección de arquitectura"),
        "La Tabla III muestra la etapa 1. Con los mismos datos, EfficientNet-B0 superó a MobileNetV2 en BRACOL por "
        "0,1181 de F1 macro, sobre todo en el minador, la clase más difícil. Añadir la arañita roja como cuarta clase "
        "no empeoró las tres clases compartidas. La Fig. 2 resume la evolución de las versiones.",
        ("tabla", "etapa1"),
        ("figura", "versiones"),
        ("sub", "B. Test interno"),
        "El entrenamiento final tardó 1671 s en la Tesla T4. En el test interno, el modelo alcanzó una exactitud de "
        "0,9388 y un F1 macro de 0,8611 (Tabla IV). El minador, la roya y la hoja sana superan 0,93 de F1. La arañita "
        "roja queda en 0,5652, y la Fig. 3 muestra que sus errores van sobre todo hacia la roya. Por fuente, la "
        "exactitud fue de 0,9844 en BRACOL, 0,9953 en DECAFIA y 0,8565 en RoCoLe, la única fuente con arañita roja.",
        ("tabla", "test"),
        ("figura", "confusion"),
        ("sub", "C. Conjunto final"),
        "En JMuBEN, que el modelo nunca vio, la exactitud baja a 0,8125 y el F1 macro a 0,7806 (Tabla V). Cada versión "
        "mejoró respecto a la anterior. La hoja sana se reconoce siempre, pero el modelo confunde el minador con la "
        "roya: reconoce el 57 % de las hojas con minador y solo el 51,7 % de lo que llama roya lo es. Con el umbral de "
        "0,60, la app acepta el 86,7 % de las imágenes, con una exactitud de 0,8528 sobre las aceptadas.",
        ("tabla", "jmuben"),
        "El ECE fue de 0,0786 en el test interno y de 0,0719 en JMuBEN, donde la confianza media (0,7745) quedó por "
        "debajo de la exactitud (0,8125). Fuera de los datos de entrenamiento, la confianza no es una probabilidad "
        "fiable de acierto, y por eso se combina con el umbral y con la regla de duda.",
        ("sub", "D. Despliegue en el teléfono"),
        "La Tabla VI resume la conversión y las pruebas en un Motorola edge 30. El modelo float32 reproduce al de Keras "
        "con una diferencia máxima de 0,000443, y en Android la diferencia frente a Python es de 6×10⁻⁷. La inferencia "
        "tarda 48 ms de mediana, tanto con dos como con cuatro hilos, lo que indica que en este teléfono el tiempo no "
        "lo limita el número de hilos. La Fig. 4 muestra la aplicación.",
        ("tabla", "movil"),
        ("figura", "app"),
    ]),
    ("Discusión", [
        "La diferencia entre el test interno (0,9388) y JMuBEN (0,8125) confirma lo que reporta la literatura: medir "
        "dentro del mismo conjunto sobrestima el desempeño [@ahmad2023; @wu2023]. Las exactitudes superiores al 97 % "
        "que reportan otros trabajos con hojas de café [@adelaja2025; @bordinyamashita2023] se midieron dentro de su "
        "propio conjunto, así que no son comparables con la cifra de JMuBEN. Separar la fuente de selección de la fuente "
        "de prueba, y congelar el modelo antes de abrir esta última, hace que la cifra reportada sea una estimación "
        "honesta y no una cifra ajustada al conjunto de prueba.",
        "La elección de EfficientNet-B0 frente a MobileNetV2 se justificó por la generalización y no por la exactitud "
        "interna, y el costo es un modelo de 16 MB que igual corre en 48 ms. La decisión de no cuantizar favoreció la "
        "reproducibilidad sobre el tamaño: la versión cuantizada ocupa cuatro veces menos, pero no garantiza el mismo "
        "resultado en todos los procesadores.",
        "Las limitaciones son claras. La arañita roja tiene una sola fuente, RoCoLe, con fotos repetidas y etiquetas "
        "contradictorias; ninguna de las cinco variantes de entrenamiento probadas con validación cruzada la mejoró más "
        "allá del azar, por lo que es un límite de datos y no de la receta. Ningún conjunto externo contiene esta clase. "
        "JMuBEN son recortes de hojas de Kenia, no fotos de hojas completas tomadas con la app. RoCoLe es café robusta "
        "y BRACOL es de Brasil, mientras que en Colombia predomina el arábica. El modelo asigna una clase a cualquier "
        "imagen, aunque no sea una hoja. Además, cada configuración se entrenó una sola vez, con una semilla, sin medir "
        "la variabilidad.",
    ]),
    ("Conclusiones", [
        "BioCafe muestra que es posible clasificar cuatro afectaciones de la hoja de café en un teléfono de gama media, "
        "sin conexión y en 48 ms, con un modelo cuya salida coincide con la de Python. La exactitud de 0,8125 en un "
        "conjunto independiente de otro país es una estimación más realista que el 0,9388 del test interno, y esa "
        "distancia es en sí misma un resultado: indica cuánto se pierde al cambiar de fuente de imágenes.",
        "La computación paralela fue necesaria en el entrenamiento, donde una GPU redujo cada corrida a menos de media "
        "hora, y en el teléfono, donde la inferencia se ejecuta fuera del hilo de la interfaz. El entrenamiento "
        "distribuido no se justifica con el tamaño actual de los datos.",
        "El trabajo futuro es recolectar fotos de hojas en fincas de Norte de Santander, con las cuatro clases y "
        "etiquetadas por un agrónomo, para medir el desempeño en campo, reforzar la arañita roja y reentrenar el modelo. "
        "Mientras tanto, conjuntos colombianos recientes, como las 6726 imágenes multiespectrales de hojas de café de "
        "Aroca-Trujillo y Perez-Ruiz [@arocatrujillo2025], son candidatos para una primera validación en el país. "
        "También conviene añadir una clase de rechazo para imágenes que no son hojas y repetir los entrenamientos con "
        "varias semillas. BioCafe es un prototipo académico de apoyo y no reemplaza el diagnóstico de un profesional.",
    ]),
]
