"""Text of the BioCafe research article retargeted to Ingeniería Solidaria (Ediciones UCC).

Spanish, anonymized (no author names or institutional self-reference in the body).
Citations use [@key] or [@key1; @key2] with the keys of datos/referencias_proyecto.json; the builder numbers
them in order of first appearance. Every BioCafe figure comes from the repository (docs/resultados.md,
docs/decisiones.md, docs/bitacora.md, ml/outputs/, entrega/informe_cuda/experimento/resultados.json).
Figures quoted from other works come from their abstracts, read on Crossref, DataCite or OpenAlex on 2026-12-01.

Contract (consumed by the UCC builder): TITULO, TITLE_EN, RESUMEN, ABSTRACT, PALABRAS_CLAVE, KEYWORDS,
SECCIONES, TABLAS, FIGURAS, REFS, IA_USO.
Blocks of SECCIONES: str = paragraph; ("sub", text); ("tabla", id); ("figura", id); ("ecuacion", text, number).
"""
import json, re, sys
from pathlib import Path

_HERE = Path(__file__).resolve()
_SOL = _HERE.parents[1]            # nueva_actividad/solucion
_REPO = _HERE.parents[3]

TITULO = ("BioCafe: clasificación de plagas y enfermedades en hojas de café en el teléfono con aprendizaje "
          "profundo y computación paralela")
TITLE_EN = ("BioCafe: on-device classification of coffee leaf pests and diseases with deep learning and "
            "parallel computing")

RESUMEN = [
    ("Introducción", "La detección de la roya, el minador y la arañita roja en hojas de café depende de la inspección "
                     "visual, y los modelos de visión por computador suelen evaluarse con imágenes parecidas a las de "
                     "entrenamiento."),
    ("Metodología", "BioCafe es una aplicación Android que clasifica la foto de una hoja sin conexión. Una EfficientNet-B0 "
                    "se ajustó con 3736 imágenes de RoCoLe, DECAFIA y BRACOL, deduplicadas y repartidas sin fuga; la "
                    "arquitectura y el umbral se eligieron con una fuente no vista y el modelo congelado se evaluó una "
                    "vez en JMuBEN."),
    ("Resultados", "La exactitud fue de 0,9388 en el test interno y de 0,8125 en JMuBEN (F1 macro 0,7806). En un Motorola "
                   "edge 30, la inferencia tarda 48 ms (mediana) y las probabilidades coinciden con las de Python con una "
                   "diferencia máxima de 6×10⁻⁷."),
    ("Conclusiones", "Un modelo ligero clasifica cuatro afectaciones foliares en un teléfono de gama media sin conexión; "
                     "la distancia entre ambas exactitudes cuantifica lo que se pierde al cambiar de fuente de imágenes."),
    ("Originalidad", "El trabajo combina la separación entre fuente de selección y fuente de prueba, la deduplicación entre "
                     "conjuntos y la verificación de paridad entre Python y Android en una canalización reproducible."),
    ("Limitaciones", "La arañita roja depende de una sola fuente (F1 de 0,5652 en el test) y no se realizó validación con "
                     "fotos de fincas colombianas."),
]

ABSTRACT = [
    ("Introduction", "Detecting coffee leaf rust, leaf miner and red spider mite depends on visual inspection, and "
                     "computer vision models are usually evaluated with images similar to those used for training."),
    ("Methodology", "BioCafe is an Android application that classifies a photo of a leaf offline. An EfficientNet-B0 was "
                    "fine-tuned on 3736 images from RoCoLe, DECAFIA and BRACOL, deduplicated and split without leakage; "
                    "the architecture and the threshold were chosen on an unseen source and the frozen model was "
                    "evaluated once on JMuBEN."),
    ("Results", "Accuracy was 0.9388 on the internal test set and 0.8125 on JMuBEN (macro F1 0.7806). On a Motorola edge "
                "30, inference takes 48 ms (median) and the probabilities match those computed in Python within "
                "6×10⁻⁷."),
    ("Conclusions", "A lightweight model classifies four leaf conditions on a mid-range phone without a connection; the "
                    "gap between both accuracies quantifies what is lost when the image source changes."),
    ("Originality", "The work combines the separation between selection source and test source, deduplication across "
                    "datasets and parity verification between Python and Android in a reproducible pipeline."),
    ("Limitations", "Red spider mite relies on a single source (F1 of 0.5652 on the test set) and no validation with "
                    "photos from Colombian farms was carried out."),
]

PALABRAS_CLAVE = ["aprendizaje profundo", "aprendizaje por transferencia", "café", "computación paralela",
                  "inferencia en el dispositivo", "roya"]
KEYWORDS = ["deep learning", "transfer learning", "coffee", "parallel computing", "on-device inference",
            "coffee leaf rust"]

IA_USO = ("se usó como asistente de programación en el desarrollo del prototipo (canalización de datos en Python y "
          "aplicación en Kotlin), para redactar el borrador del manuscrito a partir del código, los resultados y la "
          "documentación del proyecto elaborados por los autores, para buscar y verificar las referencias, para "
          "generar las figuras, para traducir el Resumen al Abstract y para adaptar el manuscrito a la plantilla de "
          "la revista")

# ---------------------------------------------------------------- tables
TABLAS = {
    "datos": {
        "titulo": "Conjuntos de datos usados y su función",
        "encabezado": ["Conjunto", "Origen", "Clases usadas", "Función"],
        "filas": [
            ("RoCoLe [@parragaalava2019; @rocole2019data]", "Ecuador, café robusta, teléfono", "arañita roja, roya, sana", "Entrenar"),
            ("DECAFIA [@decafia2026; @silva2020data]", "Santander (Colombia)", "minador, roya, sana", "Entrenar"),
            ("BRACOL [@esgario2020; @bracol2019data]", "Brasil, café arábica", "minador, roya, sana", "Elegir y entrenar"),
            ("JMuBEN [@jepkoech2021; @jmuben2021data; @jmuben2_2021data]", "Kenia, café arábica", "minador, roya, sana", "Prueba final"),
        ],
        "nota": "DECAFIA redistribuye imágenes de Silva et al. [@silva2020data]. JMuBEN no contiene arañita roja.",
        "fuente": "Elaboración propia con datos de [@parragaalava2019; @decafia2026; @esgario2020; @jepkoech2021].",
    },
    "descartes": {
        "titulo": "Imágenes descartadas antes de repartir los datos",
        "encabezado": ["Motivo", "Fuente", "Imágenes"],
        "filas": [
            ("Archivo ausente en el zip publicado (truncado en origen)", "BRACOL", "329"),
            ("Archivo ilegible", "BRACOL", "1"),
            ("Estrés predominante 3, 4 o 5 (fuera de las clases del proyecto)", "BRACOL", "557"),
            ("Hojas sanas derivadas de RoCoLe (prefijo SANAS_ROCOLE)", "DECAFIA", "454"),
            ("Defoliación por gorgojos («coco») dominante o empate", "DECAFIA", "426"),
            ("Duplicados eliminados (se conserva una copia por grupo)", "Todas", "538"),
            ("Copias con etiquetas contradictorias (se descartan todas)", "Todas", "35"),
        ],
        "nota": "Tras aplicar las reglas de etiquetado quedaron 4309 imágenes; después de eliminar 538 duplicados y 35 copias contradictorias, 3736.",
        "fuente": "Elaboración propia con datos experimentales del proyecto.",
    },
    "particion": {
        "titulo": "Imágenes por clase y partición después de deduplicar",
        "encabezado": ["Clase", "Entrenamiento", "Validación", "Test", "Total"],
        "filas": [
            ("Arañita roja", "108", "22", "22", "152"),
            ("Minador", "438", "94", "93", "625"),
            ("Roya", "955", "204", "203", "1362"),
            ("Sana", "1121", "238", "238", "1597"),
            ("Total", "2622", "558", "556", "3736"),
        ],
        "nota": "Reparto 70/15/15 estratificado por fuente y clase, con semilla 42; desviación máxima de 0,0105 respecto a la proporción objetivo.",
        "fuente": "Elaboración propia.",
    },
    "etapa1": {
        "titulo": "Selección de arquitectura: entrenamiento sin BRACOL y medición en BRACOL",
        "encabezado": ["Modelo", "Exactitud", "F1 macro", "Recall minador", "Recall roya", "Recall sana"],
        "filas": [
            ("v1 MobileNetV2 (3 clases)", "0,6872", "0,6260", "0,4466", "0,8925", "0,4437"),
            ("v2 MobileNetV2 (3 clases)", "0,7767", "0,7313", "0,3676", "0,9419", "0,9648"),
            ("v2 EfficientNet-B0 (3 clases)", "0,8581", "0,8494", "0,6087", "0,9613", "0,9648"),
            ("v3 EfficientNet-B0 (4 clases)", "0,8663", "0,8637", "0,6245", "0,9677", "0,9648"),
        ],
        "nota": "F1 macro sobre las tres clases que contiene BRACOL.",
        "fuente": "Elaboración propia.",
    },
    "test": {
        "titulo": "Desempeño por clase en el test interno (556 imágenes)",
        "encabezado": ["Clase", "Precisión", "Recall", "F1", "Imágenes"],
        "filas": [
            ("Arañita roja", "0,5417", "0,5909", "0,5652", "22"),
            ("Minador", "0,9891", "0,9785", "0,9838", "93"),
            ("Roya", "0,9268", "0,9360", "0,9314", "203"),
            ("Sana", "0,9702", "0,9580", "0,9641", "238"),
        ],
        "nota": "Exactitud: 0,9388. F1 macro: 0,8611.",
        "fuente": "Elaboración propia.",
    },
    "fuente_test": {
        "titulo": "Desempeño en el test interno por fuente de datos",
        "encabezado": ["Fuente", "Imágenes", "Exactitud", "F1 macro"],
        "filas": [
            ("BRACOL", "128", "0,9844", "0,9862"),
            ("DECAFIA", "212", "0,9953", "0,9937"),
            ("RoCoLe", "216", "0,8565", "0,7793"),
        ],
        "nota": "RoCoLe es la única fuente con arañita roja.",
        "fuente": "Elaboración propia.",
    },
    "jmuben": {
        "titulo": "Evaluación en el conjunto final JMuBEN (44 297 imágenes)",
        "encabezado": ["Modelo", "Exactitud", "F1 macro", "Recall minador", "Recall roya", "Recall sana"],
        "filas": [
            ("v1", "0,6137", "0,5895", "0,3374", "0,8388", "0,7619"),
            ("v2", "0,8003", "0,7658", "0,5458", "0,8637", "1,0000"),
            ("v3", "0,8125", "0,7806", "0,5722", "0,8752", "1,0000"),
        ],
        "nota": "Cada versión se evaluó con el modelo y el umbral ya confirmados en git antes de abrir el conjunto.",
        "fuente": "Elaboración propia con datos de [@jepkoech2021].",
    },
    "jmuben_conf": {
        "titulo": "Matriz de confusión del modelo v3 en JMuBEN",
        "encabezado": ["Clase real \\ predicción", "Arañita roja", "Minador", "Roya", "Sana"],
        "filas": [
            ("Minador (16 978)", "96", "9714", "6816", "352"),
            ("Roya (8336)", "0", "352", "7296", "688"),
            ("Sana (18 983)", "0", "0", "0", "18 983"),
        ],
        "nota": "Precisión de minador 0,9650 y de roya 0,5170. JMuBEN no contiene arañita roja.",
        "fuente": "Elaboración propia con datos de [@jepkoech2021].",
    },
    "cv": {
        "titulo": "Validación cruzada de tres particiones sobre las 3736 imágenes: variantes de entrenamiento",
        "encabezado": ["Variante", "Exactitud", "F1 macro", "Arañita roja: precisión", "Arañita roja: recall",
                       "Arañita roja: F1", "Exactitud en RoCoLe", "Tiempo (s)"],
        "filas": [
            ("Base, corrida 1", "0,9390", "0,8622", "0,5890", "0,5658", "0,5772", "0,8727", "759"),
            ("Base, corrida 2", "0,9363", "0,8626", "0,5806", "0,5921", "0,5863", "0,8706", "688"),
            ("Recorte a la hoja", "0,9331", "0,8552", "0,5198", "0,6053", "0,5593", "0,8582", "722"),
            ("Refuerzo (pérdida focal, peso 2)", "0,9221", "0,8498", "0,4672", "0,7039", "0,5617", "0,8431", "770"),
            ("Resolución 320 px", "0,9419", "0,8656", "0,5542", "0,6053", "0,5786", "0,8796", "1364"),
            ("Recorte y resolución 320 px", "0,9416", "0,8628", "0,5570", "0,5789", "0,5677", "0,8775", "1085"),
        ],
        "nota": "Cada imagen se prueba una sola vez; la arañita roja se evalúa con 152 imágenes. Ejecución en una GPU RTX 4050 portátil.",
        "fuente": "Elaboración propia.",
    },
    "duda_barrido": {
        "titulo": "Regla de duda: efecto del margen en la validación cruzada de la receta base (3736 imágenes)",
        "encabezado": ["Margen", "Imágenes en duda", "Errores evitados", "Aciertos ocultos",
                       "Precisión de arañita roja afirmada", "Recall de arañita roja afirmada"],
        "filas": [
            ("0,0 (sin regla)", "0", "0", "0", "0,5806", "0,5921"),
            ("0,2", "97", "46", "51", "0,6549", "0,4868"),
            ("0,4", "197", "77", "120", "0,7375", "0,3882"),
            ("0,6", "296", "95", "201", "0,7500", "0,2961"),
            ("0,8", "474", "109", "365", "0,7436", "0,1908"),
        ],
        "nota": "Se muestran cinco de los diez márgenes evaluados (de 0,0 a 0,9).",
        "fuente": "Elaboración propia con datos experimentales del proyecto.",
    },
    "duda_final": {
        "titulo": "Efecto de la regla de duda en el modelo entregado (test interno, 556 imágenes)",
        "encabezado": ["Medida", "Sin regla", "Con regla"],
        "filas": [
            ("Respuestas de duda", "0", "16"),
            ("Errores evitados entre las respuestas de duda", "-", "7"),
            ("Aciertos que quedan como duda", "-", "9"),
            ("Clase real entre las dos mostradas", "-", "16 de 16"),
            ("Veces que se afirma arañita roja", "24", "16"),
            ("Precisión al afirmar arañita roja", "0,5417", "0,6875"),
            ("Precisión al afirmar roya", "0,9268", "0,9468"),
            ("Exactitud de lo que se afirma", "0,9388", "0,9599 (524 imágenes)"),
        ],
        "nota": "Otras 16 imágenes quedan por debajo del umbral 0,60 y se informan como no determinadas.",
        "fuente": "Elaboración propia.",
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
            ("Clase real acertada en las 10 imágenes de referencia", "8 de 10"),
        ],
        "nota": "Teléfono: Motorola edge 30, Android 14, arm64-v8a.",
        "fuente": "Elaboración propia.",
    },
    "latencia": {
        "titulo": "Latencia de inferencia por entorno (mediana y percentil 95)",
        "encabezado": ["Entorno", "Hilos", "Mediana (ms)", "p95 (ms)"],
        "filas": [
            ("Teléfono Motorola edge 30, Android 14", "4", "48,0", "49"),
            ("Teléfono Motorola edge 30, Android 14", "2", "48,0", "50"),
            ("Emulador x86_64, Android 17", "4", "9,0", "11"),
            ("Emulador x86_64, comparación aparte", "4", "12,0", "15"),
            ("Equipo x86_64 de referencia, float32", "-", "13,4", "13,81"),
            ("Equipo x86_64 de referencia, cuantizado", "-", "16,43", "16,88"),
        ],
        "nota": "5 ejecuciones de calentamiento y 50 medidas por configuración. Las cifras del equipo de referencia no son de la app.",
        "fuente": "Elaboración propia.",
    },
    "pruebas": {
        "titulo": "Pruebas automáticas de la aplicación",
        "encabezado": ["Tipo", "Pruebas", "Qué comprueban"],
        "filas": [
            ("Unitarias: lógica del clasificador", "12", "Clases más probables, umbral, regla de duda y archivo de umbral"),
            ("Unitarias: formato", "3", "Redondeo del porcentaje y límites del rango de probabilidad"),
            ("Unitarias: contenido", "1", "Cada clase tiene su ficha informativa"),
            ("Instrumentadas: clasificador", "4", "Etiquetas, paridad nivel 1, paridad nivel 2 y latencia"),
            ("Instrumentadas: robustez", "5", "Archivo corrupto, JPEG truncado, imagen de 12 MP, rotación EXIF e hilos"),
            ("Instrumentadas: lote", "1", "Clasificación de una carpeta de fotos"),
        ],
        "nota": "En total, 16 pruebas unitarias y 10 instrumentadas.",
        "fuente": "Elaboración propia.",
    },
    "cuda": {
        "titulo": "Benchmark de multiplicación de matrices en una GPU RTX 4050 portátil (no es BioCafe)",
        "encabezado": ["n", "CPU, 1 hilo (ms)", "CUDA ingenuo (ms)", "CUDA por bloques (ms)", "cuBLAS (ms)",
                       "Aceleración cuBLAS", "Copias H2D + D2H (ms)"],
        "filas": [
            ("512", "12,64", "0,447", "0,458", "0,067", "189", "0,485"),
            ("1024", "77,77", "4,240", "3,131", "0,332", "235", "1,407"),
            ("2048", "1203,47", "28,30", "20,25", "2,737", "440", "4,398"),
        ],
        "nota": "Precisión simple, matrices cuadradas de lado n, 10 repeticiones.",
        "fuente": "Elaboración propia con datos experimentales del proyecto.",
    },
}

FIGURAS = {
    "arquitectura": {
        "ruta": "articulo/ingenieria_solidaria/figuras/proyecto/arquitectura.png",
        "pie": "Arquitectura de BioCafe: preparación de datos y entrenamiento en GPU, conversión a TFLite e inferencia "
               "en el teléfono sin conexión.",
        "fuente": "Elaboración propia.",
    },
    "curvas": {
        "ruta": "articulo/ingenieria_solidaria/figuras/proyecto/curvas.png",
        "pie": "Pérdida de entrenamiento y de validación del modelo final por época: 10 de la cabeza y 22 del ajuste fino.",
        "fuente": "Elaboración propia con datos experimentales del proyecto.",
    },
    "versiones": {
        "ruta": "articulo/ingenieria_solidaria/figuras/proyecto/versiones.png",
        "pie": "F1 macro de cada versión en las dos fuentes no vistas: BRACOL (selección) y JMuBEN (prueba final).",
        "fuente": "Elaboración propia.",
    },
    "confusion": {
        "ruta": "articulo/ingenieria_solidaria/figuras/proyecto/confusion.png",
        "pie": "Matriz de confusión del modelo v3 en el test interno. Filas: clase real; columnas: predicción.",
        "fuente": "Elaboración propia.",
    },
    "duda": {
        "ruta": "articulo/ingenieria_solidaria/figuras/proyecto/duda.png",
        "pie": "Efecto del margen de la regla de duda en la validación cruzada: precisión y recall de la arañita roja "
               "afirmada y fracción de imágenes que pasan a duda.",
        "fuente": "Elaboración propia con datos experimentales del proyecto.",
    },
    "app": {
        "ruta": "articulo/ingenieria_solidaria/figuras/proyecto/app.png",
        "pie": "Pantallas de BioCafe: inicio (izquierda) y resultado con la clase, las tres clases más probables y la "
               "ficha informativa (derecha).",
        "fuente": "Elaboración propia.",
    },
}

# ---------------------------------------------------------------- sections
SECCIONES = [
    ("INTRODUCCIÓN", [
        "La roya del café, causada por el hongo Hemileia vastatrix, es la enfermedad más importante del café arábica y "
        "puede causar pérdidas de rendimiento de hasta 35 % [@talhinhas2017]. En Colombia, la epidemia de 2008 a 2011 "
        "redujo la producción en 31 % en promedio respecto a 2007 [@avelino2015]. A la roya se suman plagas como el "
        "minador de la hoja (Leucoptera coffeella), cuyas larvas se alimentan dentro de la hoja y pueden provocar "
        "defoliación cuando su población es alta [@ramirez2021], y el ácaro rojo Oligonychus ilicis, conocido como "
        "arañita roja [@tuelher2014]. Detectarlas a tiempo permite actuar antes de que se extiendan; por eso existen "
        "programas de monitoreo en campo, como el de 30 lotes de café en Hawái [@aristizabal2022]. Ese monitoreo es "
        "visual y depende de la experiencia de quien recorre el lote.",
        "El aprendizaje profundo abrió la posibilidad de diagnosticar desde el teléfono. Mohanty et al. entrenaron una "
        "red convolucional con 54 306 imágenes de hojas tomadas en condiciones controladas y obtuvieron 99,35 % de "
        "exactitud en 26 enfermedades de 14 cultivos [@mohanty2016], y Ferentinos comparó varias arquitecturas para el "
        "mismo problema [@ferentinos2018]. Sin embargo, esas cifras se obtienen con imágenes "
        "parecidas a las de entrenamiento. Cuando el modelo recibe fotos de otro origen, su desempeño cae "
        "[@ahmad2023; @wu2023], porque aprende rasgos del conjunto de datos que no se trasladan al campo "
        "[@barbedo2018; @geirhos2020].",
        ("sub", "1.1 Revisión de literatura o antecedentes de investigación"),
        "La literatura relevante se organiza en cuatro líneas. En la primera, la clasificación de afectaciones en hojas de "
        "café, Esgario et al. publicaron BRACOL, con hojas de café arábica de Brasil, y lo usaron para "
        "clasificar el estrés biótico y estimar su severidad con redes convolucionales [@esgario2020]. Chavarro et al. "
        "estudiaron cómo la arquitectura base, el optimizador y la tasa de aprendizaje cambian el desempeño de ocho "
        "modelos preentrenados en la detección de roya [@chavarro2023]. Adelaja y Pranggono compararon ResNet101, "
        "Xception, VGG16 y un modelo propio, con exactitudes de 97,30 % a 99,89 % [@adelaja2025], y Coffee-Net "
        "clasifica phoma, minador, roya y cercospora a partir de parches generados por una red de regiones "
        "[@bidarakundi2025]. Estos trabajos reportan exactitudes altas, medidas dentro del mismo conjunto de datos con "
        "el que se entrenó. Lo que falta en esta línea es una medición en una fuente que el modelo no haya visto en "
        "ninguna etapa de su desarrollo.",
        "La segunda línea, la generalización, trata de ese problema. Ahmad et al. evaluaron modelos de enfermedades del maíz con cinco "
        "conjuntos de datos y mostraron que los entrenados con imágenes de laboratorio no alcanzan la misma exactitud "
        "en campo [@ahmad2023]. Wu et al. atribuyen el problema al cambio de dominio entre conjuntos y proponen "
        "adaptación de dominio no supervisada [@wu2023]. Barbedo analizó los factores que influyen en el uso del "
        "aprendizaje profundo para reconocer enfermedades de plantas [@barbedo2018], y Geirhos et al. describen el "
        "aprendizaje de atajos, en el que una red explota rasgos del conjunto de datos que no corresponden a la tarea "
        "[@geirhos2020]. Kapoor y Narayanan encontraron fuga de datos en 294 artículos de 17 campos, en algunos casos "
        "con conclusiones demasiado optimistas [@kapoor2023]. Por eso BioCafe separa la fuente con la que se toman "
        "decisiones de la fuente con la que se reporta el resultado final.",
        "La tercera línea son los modelos ligeros. MobileNetV2 [@sandler2018] y EfficientNet [@tan2019] fueron "
        "diseñadas para dar buena exactitud con pocos parámetros, lo que las hace aptas para teléfonos. Bordin "
        "Yamashita y Leite embebieron redes convolucionales en una placa de bajo costo para clasificar enfermedades del "
        "café sin internet, con exactitudes cercanas a 98 % y 96 % [@bordinyamashita2023]. Khan et al. redujeron con "
        "cuantización el tamaño de una MobileNetV3 para dispositivos de borde [@khan2023], siguiendo la técnica de "
        "Jacob et al. [@jacob2018], y Duhan et al. propusieron una variante ligera de MobileNetV2 para dispositivos con "
        "recursos limitados [@duhan2025]. La cuantización reduce el tamaño del modelo, pero, como se verá en la "
        "sección 3.8, su resultado puede depender del procesador.",
        "La cuarta línea es la computación paralela. Nickolls et al. presentan el modelo de programación CUDA, con el "
        "que se escriben programas que se ejecutan en los núcleos de una GPU [@nickolls2008]. Ben-Nun y Hoefler "
        "describen el paralelismo en el aprendizaje profundo, tanto de datos como de modelo [@bennun2019], y "
        "Romero-Sandí et al. presentan un panorama del paralelismo en el entrenamiento distribuido [@romerosandi2024]. "
        "TensorFlow, el entorno con el que se entrenó el modelo, se describe como un sistema de aprendizaje automático "
        "a gran escala para sistemas heterogéneos y distribuidos [@abadi2016]. Este artículo no propone una técnica "
        "paralela nueva: documenta en qué partes de un sistema real se usa el paralelismo y cuánto aporta cada una.",
        ("sub", "1.2 Problema, objetivo y contribuciones"),
        "Este artículo presenta BioCafe, el prototipo del proyecto «Sistema de detección temprana de plagas y "
        "enfermedades en cultivos de café». Es una aplicación Android que toma o recibe la foto de una hoja y la "
        "clasifica en arañita roja, minador, roya o sana, sin conexión a internet. El proyecto combina dos áreas: los "
        "sistemas inteligentes, en el modelo de visión por computador, y la computación paralela, en el entrenamiento "
        "en GPU, en la preparación concurrente de los datos y en la inferencia con varios hilos en el teléfono.",
        "El problema es doble. Los conjuntos públicos de hojas de café son pequeños, provienen de países y variedades "
        "distintas y se redistribuyen entre sí, de modo que combinarlos sin cuidado produce una evaluación engañosa; y "
        "un modelo útil para el productor debe correr en el teléfono, sin conexión, con la misma respuesta que en el "
        "laboratorio. El objetivo es construir y evaluar un clasificador que atienda ambas condiciones.",
        "Las contribuciones son cuatro: 1) una canalización de datos que combina tres conjuntos públicos, elimina "
        "duplicados entre ellos y reparte las imágenes sin fuga entre particiones; 2) una selección de arquitectura y "
        "de umbral hecha con una fuente que el modelo no vio, seguida de una única evaluación en un conjunto "
        "independiente; 3) una aplicación que ejecuta el modelo en el teléfono con la misma salida que en Python, y 4) "
        "un reporte de las limitaciones medidas, incluida la clase menos respaldada, con una validación cruzada que "
        "muestra que ese límite es de datos y no de la receta de entrenamiento.",
        ("sub", "1.3 Organización del artículo"),
        "La sección 2 describe los datos, el modelo, la evaluación, el despliegue y la computación paralela; la sección 3 "
        "presenta los resultados; y la sección 4 los discute, analiza las amenazas a la validez y concluye.",
    ]),
    ("MATERIALES Y MÉTODOS", [
        ("sub", "2.1 Arquitectura general"),
        "La Figura 1 resume el sistema. Una canalización en Python prepara los datos, entrena el modelo en una GPU en "
        "la nube y lo convierte a TensorFlow Lite [@abadi2016]. La aplicación Android lleva el modelo dentro del "
        "paquete, captura la foto con CameraX [@camerax] y ejecuta la inferencia con LiteRT [@litert] en el procesador "
        "del teléfono. La app no declara el permiso de internet: solo declara el permiso de cámara, además de uno interno de AndroidX, y se "
        "quitaron del manifiesto cinco permisos que añaden las dependencias de LiteRT, porque la aplicación no usa red "
        "ni tareas en segundo plano.",
        ("figura", "arquitectura"),
        ("sub", "2.2 Conjuntos de datos"),
        "Se usaron cuatro conjuntos públicos con licencia CC BY 4.0 (Tabla 1). RoCoLe tiene 1560 fotos de hojas de café "
        "robusta tomadas con un teléfono en un mismo campo, con hojas sanas, con roya y con ácaros rojos visibles "
        "[@parragaalava2019]. DECAFIA reúne 2786 imágenes anotadas para detección de objetos en condiciones andinas "
        "colombianas, con roya, minador y defoliación por gorgojos [@decafia2026]. BRACOL contiene hojas de café "
        "arábica de Brasil [@esgario2020]. JMuBEN y JMuBEN2 suman 58 555 imágenes de hojas de arábica tomadas en Kenia "
        "[@jepkoech2021]; de ellas se usaron las clases roya, minador y sana. Los conjuntos de datos no se incluyen en el repositorio "
        "del proyecto: se descargan de sus fuentes, y se citan sus autores, como exige la licencia.",
        ("tabla", "datos"),
        "El conjunto final JMuBEN se reservó desde el diseño del experimento: ninguna imagen suya se abre antes de que "
        "el modelo, el umbral y el código queden confirmados en el control de versiones, y lo que se mida en él no se "
        "usa para cambiar nada.",
        ("sub", "2.3 Etiquetado y descartes"),
        "Las etiquetas se unificaron con reglas fijas. En RoCoLe, los cuatro niveles de roya pasan a «roya» y los "
        "ácaros a «arañita roja». En DECAFIA, la clase de la hoja es la afectación con más instancias anotadas; si "
        "domina la defoliación por gorgojos o hay empate, la imagen se descarta, y si no hay afectaciones, la hoja es "
        "«sana». En BRACOL se usó el estrés predominante (0, sana; 1, minador; 2, roya), una codificación que se "
        "comprobó contra las columnas del propio archivo de anotaciones, y se excluyeron phoma, cercospora y un código "
        "sin documentar, que no son clases del proyecto.",
        "La Tabla 2 detalla lo que se descartó. El archivo publicado de BRACOL está truncado en origen: el tamaño y la "
        "huella digital descargados coinciden con los que declara el repositorio, pero falta el final, por lo que se "
        "recuperaron 1402 de las 1747 imágenes y, de las tres clases usadas, 860. De DECAFIA se excluyeron 454 hojas "
        "sanas que el propio conjunto declara derivadas de RoCoLe, porque solo una parte se detecta por hash y "
        "conservarlas dejaría la misma hoja en particiones distintas; los originales ya entran por RoCoLe, con su "
        "identificador de planta. Esta exclusión no figuraba en el plan original del proyecto y se tomó para cumplir su exigencia de que "
        "ninguna imagen esté en dos particiones.",
        ("tabla", "descartes"),
        ("sub", "2.4 Deduplicación y partición sin fuga"),
        "Algunos conjuntos redistribuyen imágenes de otros: DECAFIA incluye hojas sanas de RoCoLe rotadas, reflejadas o "
        "reescaladas. Si la misma hoja cae en entrenamiento y en test, la exactitud medida es falsa [@kapoor2023]. Por "
        "eso, antes de dividir, cada imagen se comparó con todas las demás por MD5 y por un hash perceptual dHash de "
        "256 bits calculado sobre sus ocho orientaciones (rotaciones y espejos). Con distancia de Hamming de hasta 40 "
        "se conservó una sola copia; entre 41 y 52, las imágenes se obligaron a caer en la misma partición. Los "
        "umbrales se eligieron mirando pares de muestra: hasta una distancia cercana a 45 los pares eran la misma foto, "
        "y a partir de unos 53 eran hojas distintas. Las fotos de una misma "
        "planta de RoCoLe se agruparon para que vayan juntas a una sola partición.",
        "Entre conjuntos se encontraron 61 duplicados, y en 35 imágenes las copias tenían etiquetas distintas, por lo "
        "que se descartaron todas. BRACOL se deduplicó solo por MD5: con los umbrales calibrados para RoCoLe y DECAFIA, "
        "el hash perceptual marcaba como duplicadas 419 de sus 860 imágenes, que a la vista eran hojas distintas. "
        "Esa decisión tiene un costo que se declara en la sección 4.2.",
        "La partición 70/15/15 se estratificó por fuente y clase, con semilla 42 (Tabla 3). Estratificar por fuente "
        "corrigió un sesgo de la primera versión del proyecto, en la que el algoritmo de reparto asignaba primero los "
        "grupos grandes al entrenamiento y RoCoLe quedó con el 67,2 % del entrenamiento y cerca del 3 % de validación "
        "y de test. Con ese reparto, las métricas internas de la primera versión medían casi solo imágenes de DECAFIA. "
        "Las imágenes se guardaron "
        "con un lado mayor de 512 px y el modelo las recibe en 224×224 píxeles.",
        ("tabla", "particion"),
        ("sub", "2.5 Modelo y entrenamiento"),
        "El modelo es una EfficientNet-B0 [@tan2019] preentrenada en ImageNet [@deng2009], seguida de una capa de "
        "promedio global, un dropout de 0,2 y una capa densa de cuatro salidas con softmax. La normalización de la "
        "entrada va dentro del modelo, de modo que la app le entrega los píxeles en el rango 0 a 255. El "
        "entrenamiento tiene dos etapas: primero se entrena solo la cabeza, con la base congelada y tasa de "
        "aprendizaje de 10⁻³; después se descongela toda la base, salvo las capas de normalización por lotes, y se "
        "ajusta con 10⁻⁴. Se usó Adam [@kingma2014], lotes de 32 imágenes, entropía cruzada con suavizado de "
        "etiquetas de 0,1 [@szegedy2016] y parada temprana sobre la pérdida de validación, con paciencia de 4 y 6 "
        "épocas y reducción de la tasa de aprendizaje en la segunda etapa. Se solicitaron hasta 10 épocas para la "
        "cabeza y 40 para el ajuste fino.",
        "El aumento de datos aplica giros horizontales y verticales, rotaciones de hasta 90°, acercamientos, "
        "traslaciones de hasta 15 % y variaciones de brillo, contraste, tono y saturación. Para compensar el "
        "desbalance, cada imagen recibe un peso según su estrato (fuente y clase), en lugar de un peso por clase: el "
        "peso es el inverso del tamaño del estrato, con un tope de cinco veces el peso menor y media igual a "
        "uno, para que ninguna fuente domine el aprendizaje. Los pesos van de 0,56 (RoCoLe sana) a 2,80 (BRACOL sana), con 2,71 "
        "para la arañita roja. No se implementó la sustitución del fondo, porque requiere segmentar la hoja y el "
        "diagnóstico previo mostró que el fondo no es la causa principal del mal desempeño fuera de la fuente de "
        "entrenamiento (sección 3.2).",
        ("sub", "2.6 Selección de arquitectura y de umbral"),
        "Las decisiones se tomaron en dos etapas para no usar el conjunto final más de una vez. En la etapa 1, cada "
        "arquitectura candidata (MobileNetV2 y EfficientNet-B0) se entrenó con RoCoLe y DECAFIA y se midió en BRACOL, "
        "una fuente que no había visto. La arquitectura ganadora se reentrenó después con las tres fuentes y se "
        "congeló en el control de versiones, con su umbral y su código, antes de abrir JMuBEN. La elección se hizo por "
        "F1 macro en la fuente no vista y no por la exactitud del test interno.",
        "La app solo afirma una clase c₁ cuando la probabilidad más alta p₁ alcanza un umbral τ:",
        ("ecuacion", "afirmar c₁ ⇔ p₁ ≥ τ", 1),
        "El umbral se fijó en τ = 0,60, el menor valor con el que la exactitud sobre las imágenes aceptadas alcanzaba "
        "0,90 en BRACOL tratada como fuente no vista. La misma regla aplicada a la validación interna daba 0,40, que "
        "acepta todas las imágenes: con el modelo de la primera versión, la regla con 0,40 aceptaba el 100 % de las "
        "imágenes de validación y de test, es decir, no rechazaba nada. Como el modelo final se entrena con todas las "
        "fuentes, ya no queda una fuente no vista para elegir el umbral, y se conserva el valor de la etapa 1 de las "
        "cuatro clases.",
        ("sub", "2.7 Regla de duda entre arañita roja y roya"),
        "Como el modelo confunde la arañita roja con la roya, se definió una regla que se evalúa antes del umbral:",
        ("ecuacion", "duda = {c₁, c₂} = {arañita roja, roya} ∧ (p₁ − p₂) < 0,4", 2),
        "donde c₁ y c₂ son las dos clases más probables y p₁ y p₂ sus probabilidades. Cuando la regla se activa, la app "
        "muestra ambas clases con su porcentaje y los síntomas de las dos, en lugar de afirmar una: nombrar a las dos "
        "candidatas es más útil que un mensaje de que no se pudo determinar. El margen de 0,4 se calibró con las "
        "predicciones de la validación cruzada descrita en la sección siguiente y no con el modelo entregado.",
        ("sub", "2.8 Validación cruzada y variantes de entrenamiento"),
        "Para decidir si la baja exactitud de la arañita roja se debe a la receta de entrenamiento o a los datos, se "
        "hizo una validación cruzada de tres particiones sobre las 3736 imágenes, por grupos (una planta o un grupo de "
        "casi duplicados nunca se reparte) y estratificada por fuente y clase. Cada imagen se prueba exactamente una "
        "vez, así que la arañita roja se evalúa con 152 imágenes en lugar de 22. Todas las variantes se evalúan con la "
        "imagen completa redimensionada al tamaño de entrada, como la envía la app; el recorte solo se usa al entrenar.",
        "Se compararon cinco variantes con la misma semilla (42), hasta 6 épocas de cabeza y 25 de ajuste fino con "
        "parada temprana: la receta base; el recorte a la hoja (con probabilidad 0,5 se recorta hacia el contorno de la hoja antes de "
        "reducir); el refuerzo, con pérdida focal (gamma 2) y peso doble para la arañita roja; la resolución de 320 px, "
        "con lote de 16 porque el de 32 no cabe en 6 GB de memoria; y el recorte con 320 px. La receta base se "
        "ejecutó dos veces para medir cuánto cambia el resultado entre ejecuciones idénticas. Estos "
        "experimentos de exploración se ejecutaron en una GPU local (NVIDIA GeForce RTX 4050 portátil), mientras que "
        "el modelo entregado se entrenó en una Tesla T4 en la nube. Los intervalos de confianza del F1 se obtuvieron "
        "por remuestreo (1000 repeticiones).",
        ("sub", "2.9 Métricas de evaluación"),
        "Se reportan la exactitud, la precisión, el recall y el F1 por clase, y el F1 macro, que pesa igual las clases "
        "pequeñas:",
        ("ecuacion", "F1 macro = (1/K) · Σₖ F1ₖ", 3),
        "donde K es el número de clases presentes en el conjunto evaluado: en BRACOL y JMuBEN, que no contienen "
        "arañita roja, K = 3. La calibración se midió con el error de calibración esperado (ECE) en 15 intervalos "
        "[@guo2017]:",
        ("ecuacion", "ECE = Σₘ (|Bₘ| / n) · |acc(Bₘ) − conf(Bₘ)|", 4),
        "donde Bₘ es el conjunto de predicciones cuya confianza cae en el intervalo m, y acc y conf son su exactitud y "
        "su confianza media. La cifra que estima el comportamiento con imágenes nuevas es la de JMuBEN, no la del test "
        "interno.",
        ("sub", "2.10 Conversión del modelo y paridad"),
        "El modelo se exportó a TensorFlow Lite en dos variantes: float32 y con cuantización de rango dinámico "
        "[@jacob2018]. La paridad se comprobó en dos niveles. En el nivel 1, el modelo aislado recibe los mismos "
        "tensores de entrada en Python y en Android, y se exige una diferencia máxima de probabilidad menor de 0,01. En "
        "el nivel 2, el flujo completo parte del archivo JPEG y se exige que la clase coincida con la que predice "
        "TFLite en Python en al menos 9 de 10 imágenes de referencia; se compara con la clase de Python y no con la "
        "etiqueta real, porque prueba la equivalencia del flujo. Las 10 imágenes de referencia son 2 de arañita roja, 2 de minador, 3 de roya y 3 de hojas sanas.",
        ("sub", "2.11 Aplicación móvil y pruebas"),
        "La aplicación está escrita en Kotlin con Jetpack Compose. Separa la lógica pura del clasificador (clases más "
        "probables, umbral y regla de duda), que se prueba con probabilidades simuladas; el clasificador, que ejecuta "
        "la inferencia con LiteRT; las utilidades de imagen (decodificación, rotación EXIF y submuestreo); y el "
        "repositorio de fichas informativas, con los síntomas y las condiciones favorables de cada afectación. La "
        "foto viene de la cámara, a través de CameraX [@camerax], o de la galería, y se redimensiona a 224×224. El "
        "resultado muestra la clase, su confianza, las tres clases más probables y la ficha. Si la confianza no "
        "alcanza el umbral, la app informa que no pudo determinar la clase con seguridad, en lugar de dar una.",
        "El modelo se carga al crear el ViewModel, en un hilo de fondo. Las pruebas son 16 unitarias y 10 "
        "instrumentadas (Tabla 14).",
        ("sub", "2.12 Computación paralela en el sistema"),
        "El paralelismo aparece en tres niveles. En el entrenamiento, las convoluciones de cada lote se ejecutan en "
        "paralelo de datos sobre los miles de núcleos de una GPU NVIDIA Tesla T4, programada mediante CUDA "
        "[@nickolls2008]. En la entrada de datos, la lectura, el aumento y el redimensionado de imágenes se ejecutan "
        "en varios hilos de CPU con tf.data, y la precarga de lotes solapa ese trabajo con el cómputo de la GPU, una "
        "forma de paralelismo en tubería. En el teléfono, el intérprete de LiteRT reparte la inferencia en hilos del "
        "procesador (se mantuvo la configuración de cuatro hilos del plan), y la clasificación corre en una corrutina "
        "de Kotlin fuera del hilo de la interfaz. No se adoptó el delegado GPU del teléfono, que el plan marca como "
        "opcional y no se probó.",
        "Para dimensionar el paralelismo de GPU con una medida directa se incluye un benchmark independiente de "
        "multiplicación de matrices de precisión simple, que no es BioCafe ni usa su modelo. Compara una CPU de un "
        "solo hilo, un kernel CUDA ingenuo, uno por bloques con memoria compartida y cuBLAS, y mide las copias entre "
        "anfitrión y dispositivo y una suma de vectores. Se ejecutó 10 veces por tamaño en una GPU RTX 4050 portátil.",
        "No se usó entrenamiento distribuido en varias GPU. Con 3736 imágenes, un entrenamiento completo tarda menos de "
        "media hora en una sola GPU, y repartirlo entre nodos añadiría costo de comunicación sin un beneficio claro. "
        "Las técnicas de paralelismo de datos y de modelo [@bennun2019; @romerosandi2024] serían útiles si el "
        "conjunto de datos creciera con fotos de campo.",
    ]),
    ("RESULTADOS", [
        ("sub", "3.1 Entrenamiento del modelo final"),
        "El entrenamiento final se ejecutó en una GPU Tesla T4 y tardó 1671 s, con TensorFlow 2.21.0, Keras 3.15.1 y "
        "Python 3.13.15. De las 10 épocas de cabeza y las 40 solicitadas para el ajuste fino, se ejecutaron 10 y 22: la "
        "parada temprana detuvo la segunda etapa. La pérdida de validación bajó de 0,9312 en la primera época a un "
        "mínimo de 0,5126, y la Figura 2 muestra que la de entrenamiento sigue bajando mientras la de validación se "
        "estabiliza. Al final del ajuste fino, la pérdida fue de 0,4272 en entrenamiento y de 0,5305 en validación, y "
        "la exactitud, de 0,9687 en entrenamiento (medida con aumento de datos y dropout) y de 0,9086 en validación: "
        "hay una brecha moderada entre ambas.",
        ("figura", "curvas"),
        ("sub", "3.2 Selección de arquitectura"),
        "La Tabla 4 muestra la etapa 1. EfficientNet-B0 superó a MobileNetV2 en BRACOL por 0,1181 de F1 macro, sobre todo en el "
        "minador: su recall pasó de 0,3676 a 0,6087. Añadir la "
        "arañita roja como cuarta clase no empeoró las tres clases compartidas (F1 macro de 0,8494 a 0,8637). La Figura "
        "3 resume la evolución de las versiones. Un hallazgo previo orienta esta lectura: el modelo de la primera "
        "versión, con 0,9561 de exactitud en su test interno, obtuvo 0,6872 en BRACOL, y cambiar el color del fondo casi "
        "no mueve el resultado (de 0,6860 a 0,6651), mientras que recortar la imagen a la hoja lo empeora (0,5093). El "
        "modelo depende del encuadre y de la escala, y le falta variedad de datos, no un atajo único que corregir.",
        ("tabla", "etapa1"),
        ("figura", "versiones"),
        ("sub", "3.3 Test interno"),
        "En el test interno, el modelo alcanzó una exactitud de 0,9388 y un F1 macro de 0,8611 (Tabla 5). El minador, "
        "la roya y la hoja sana superan 0,93 de F1. La arañita roja queda en 0,5652, y la Figura 4 muestra que sus "
        "errores van sobre todo hacia la roya: de 22 hojas, 13 se acertaron, 6 se clasificaron como roya y 3 como "
        "sana, y 8 hojas de roya se clasificaron como arañita roja. La confusión entre arañita roja y roya es, además, "
        "el error dominante de la validación cruzada.",
        ("tabla", "test"),
        ("figura", "confusion"),
        "Por fuente (Tabla 6), la exactitud fue de 0,9844 en BRACOL, 0,9953 en DECAFIA y 0,8565 en RoCoLe, la única "
        "fuente con arañita roja. Añadir esa clase bajó el acierto en RoCoLe, donde se confunde con roya y con hoja "
        "sana. Los riesgos de fuga de la sección 4.2 tienden a inflar las cifras de BRACOL y DECAFIA.",
        ("tabla", "fuente_test"),
        ("sub", "3.4 Conjunto final JMuBEN"),
        "En JMuBEN, que el modelo nunca vio, la exactitud baja a 0,8125 y el F1 macro a 0,7806 (Tabla 7). Cada versión "
        "mejoró respecto a la anterior: de 0,6137 a 0,8003 y a 0,8125. Este conjunto ya se había usado una vez para "
        "medir la versión 2; con la versión 3 se midió solo para comparar las tres clases compartidas. La hoja sana se reconoce siempre (recall 1,0000), pero el modelo confunde el "
        "minador con la roya: reconoce el 57 % de las hojas con minador y solo el 51,7 % de lo que llama roya lo es. "
        "La Tabla 8 muestra que de 16 978 hojas con minador, 6816 se clasifican como roya. Con el umbral de 0,60, la app acepta el 86,7 % de las imágenes, con "
        "una exactitud de 0,8528 sobre las aceptadas.",
        ("tabla", "jmuben"),
        ("tabla", "jmuben_conf"),
        "JMuBEN son recortes de hojas de café arábica tomados en Kenia y ampliados por sus autores con aumento de datos; "
        "no son fotos de campo de una hoja completa, lo que es una limitación de la prueba y no solo del modelo.",
        ("sub", "3.5 Calibración y umbral"),
        "El ECE fue de 0,0786 en el test interno y de 0,0719 en JMuBEN, donde la confianza media (0,7745) quedó por "
        "debajo de la exactitud (0,8125), de modo que, en promedio, el modelo no sobreestima su confianza en ese "
        "conjunto. Sin embargo, con la primera versión sobre BRACOL, en las 351 imágenes con "
        "confianza de al menos 0,9 la exactitud fue de 0,8604, y 49 estaban mal clasificadas. La confianza no es una "
        "probabilidad fiable de acierto fuera de los datos de entrenamiento, y por eso se combina con el umbral y con "
        "la regla de duda.",
        ("sub", "3.6 Validación cruzada y variantes de entrenamiento"),
        "La Tabla 9 resume la validación cruzada. El F1 de la arañita roja queda entre 0,56 y 0,58 en las cinco "
        "variantes, y los intervalos de confianza del 95 % de la primera corrida (de 0,49 a 0,64) se solapan casi por "
        "completo: las diferencias son indistinguibles del azar. La misma receta base varía cerca de 0,01 de F1 entre "
        "dos ejecuciones idénticas (0,5772 y 0,5863), y la desviación del F1 de la arañita roja entre particiones va de "
        "0,03 a 0,07 según la variante. La validación cruzada confirma además la cifra del test del modelo entregado "
        "(13 aciertos de 22): no era casualidad.",
        ("tabla", "cv"),
        "El error es siempre arañita roja contra roya. En la segunda corrida de la base, 53 de las 152 arañitas rojas "
        "salen como roya y 54 royas salen como arañita roja; con el minador y la hoja sana casi no se confunde. Los "
        "ajustes solo mueven el punto de corte: el refuerzo sube el recall de la arañita roja a 0,7039, pero baja su "
        "precisión a 0,4672 y la exactitud general a 0,9221. La mayor resolución sube la exactitud general de 0,9390 a "
        "0,9419, dentro del margen de azar, y casi duplica el tiempo (de 688 s a 1364 s). El recorte a la hoja no mejora "
        "la arañita roja. Los datos explican por qué: la arañita roja tiene una sola fuente, RoCoLe, que además contiene "
        "fotos repetidas con etiquetas contradictorias. Se buscaron más imágenes públicas: tres conjuntos encontrados "
        "en una plataforma de anotación resultaron ser copias de RoCoLe (en uno, 24 de 27 fotos originales coinciden "
        "por hash perceptual con arañitas de RoCoLe), y las búsquedas en otros dos repositorios fueron rechazadas por "
        "los servidores y quedaron sin revisar.",
        ("sub", "3.7 Efecto de la regla de duda"),
        "La Tabla 10 muestra el efecto del margen en la validación cruzada. Al subir el margen, la precisión de las "
        "arañitas rojas afirmadas pasa de 0,58 a 0,74 con 0,4 y a partir de ahí deja de mejorar, mientras se siguen "
        "ocultando aciertos (Figura 5). Con 0,4, 197 imágenes (5,3 %) pasan a duda: se evitan 77 errores y se ocultan "
        "120 aciertos, y en 190 de las 197 la clase real es una de las dos que se muestran.",
        ("tabla", "duda_barrido"),
        ("figura", "duda"),
        "En el modelo entregado y el test interno (Tabla 11), la regla produce 16 respuestas de duda, de las cuales 7 "
        "habrían sido errores y 9 aciertos, y en las 16 la clase real está entre las dos mostradas. La precisión al "
        "afirmar arañita roja sube de 0,5417 a 0,6875, y la exactitud de lo que se afirma, de 0,9388 a 0,9599. La regla "
        "no mejora el modelo: reparte de otra forma lo que ya sabe, y el recall de la arañita roja afirmada baja porque "
        "parte de sus aciertos quedan como duda. Con 16 casos, la evidencia es limitada.",
        ("tabla", "duda_final"),
        ("sub", "3.8 Conversión, tamaño y paridad"),
        "La Tabla 12 resume la conversión y las pruebas en un Motorola edge 30. El modelo float32 reproduce al de Keras "
        "con una diferencia máxima de 0,000443 en 100 imágenes, y en Android la diferencia frente a Python es de "
        "6×10⁻⁷. La versión cuantizada ocupa 4 573 960 bytes, es decir, unas 3,5 veces menos, pero su diferencia máxima "
        "frente a Keras es de 0,157247 y, con el modelo de la primera versión, superó el límite de 0,01 de la "
        "paridad de nivel 1 en 2 de las 10 imágenes de referencia (0,0138 y 0,0152). El diagnóstico de esa diferencia "
        "mostró que la cuantización de rango dinámico no es numéricamente idéntica entre procesadores: las ejecuciones en Python y con LiteRT coinciden entre sí, pero sin XNNPack la diferencia llega a 0,0344 y, con XNNPack en un "
        "procesador sin instrucciones AVX2, a 0,0138 y 0,0152. Por eso la app lleva el modelo float32, "
        "a costa de 16 MB en lugar de 4,6 MB; es una decisión que favorece la reproducibilidad sobre el tamaño.",
        ("tabla", "movil"),
        "El modelo float32 acierta la clase real en 8 de las 10 imágenes de referencia; no se usa como métrica de "
        "desempeño, porque son solo 10 imágenes.",
        ("sub", "3.9 Latencia"),
        "La inferencia tarda 48 ms de mediana en el teléfono, tanto con dos como con cuatro hilos, lo que indica que en "
        "este teléfono el tiempo no lo limita el número de hilos (Tabla 13). En el emulador la comparación de hilos no "
        "es concluyente: en la misma ejecución, una prueba con cuatro hilos midió una mediana de 9 ms y otra de 12 ms, "
        "dentro del ruido. Las cifras de entornos distintos no son comparables entre sí: el emulador usa el procesador "
        "del equipo anfitrión, y las del equipo de referencia no provienen de la app. Las 10 predicciones de referencia son idénticas con 2 y con 4 hilos.",
        ("tabla", "latencia"),
        ("sub", "3.10 Aplicación y pruebas"),
        "La Figura 6 muestra la aplicación. El recorrido de cámara a resultado, el de galería a resultado, la rotación "
        "de la pantalla y el permiso denegado se comprobaron en el emulador sin cierres inesperados; con la regla de "
        "duda, una hoja de arañita roja que el modelo daba como roya (57 % frente a 33 %) muestra «Puede ser Roya del "
        "café o Arañita roja del café» con las dos fichas. La Tabla 14 resume las pruebas automáticas: 16 unitarias, que pasaron todas tras añadir la regla de duda, y "
        "10 instrumentadas. Las pruebas instrumentadas de paridad y latencia se ejecutaron en el teléfono con el modelo final y "
        "no se repitieron después de añadir la regla de duda, que no toca la inferencia. En robustez, un archivo corrupto se rechaza como error sin lanzar excepción, un "
        "JPEG truncado no produce un fallo, una imagen de 12 MP (4000×3000) se submuestrea a 1000×750 antes de "
        "clasificarla y la rotación EXIF se aplica.",
        ("tabla", "pruebas"),
        ("figura", "app"),
        "Una observación del emulador es una advertencia de uso: su cámara virtual muestra una sala y no una hoja, y la "
        "app de la primera versión la clasificó como hoja sana con 100 % de confianza, porque el modelo nunca vio "
        "«otras cosas» y su umbral no rechazaba nada.",
        ("sub", "3.11 Benchmark de multiplicación de matrices en GPU"),
        "La Tabla 15 muestra el benchmark independiente que se describió en la sección 2.12. Es una medida de "
        "multiplicación de matrices y no una medida de BioCafe. Con matrices de 2048×2048, la CPU de un solo hilo "
        "tarda 1203 ms, el kernel ingenuo 28,3 ms (42 veces menos), el kernel por bloques con memoria compartida 20,2 "
        "ms (59 veces menos) y cuBLAS 2,74 ms (440 veces menos). A n = 512, la aceleración de cuBLAS es de 189 veces. Las "
        "copias entre anfitrión y dispositivo cuestan 4,4 ms a n = 2048, de modo que la aceleración de cuBLAS baja a 169 "
        "veces si se cuentan. En la suma de 16 777 216 elementos, el kernel (1,44 ms) es 5,9 veces más rápido que la CPU "
        "(8,55 ms), pero con las copias el total (18,35 ms) supera al de la CPU: las transferencias dominan cuando la "
        "operación hace poco cálculo por dato. En la entrada de datos de BioCafe, la precarga de lotes busca solapar ese "
        "tiempo de copia con el cálculo.",
        ("tabla", "cuda"),
    ]),
    ("DISCUSIÓN Y CONCLUSIONES", [
        ("sub", "4.1 Discusión"),
        "La diferencia entre el test interno (0,9388) y JMuBEN (0,8125) confirma lo que reporta la literatura: medir "
        "dentro del mismo conjunto sobrestima el desempeño [@ahmad2023; @wu2023]. Las exactitudes superiores al 97 % "
        "que reportan otros trabajos con hojas de café [@adelaja2025; @bordinyamashita2023] se midieron dentro de su "
        "propio conjunto, así que no son comparables con la cifra de JMuBEN. Congelar el modelo antes de abrir esta "
        "última evita que la cifra reportada esté ajustada al conjunto de prueba.",
        "La elección de EfficientNet-B0 frente a MobileNetV2 se justificó por la generalización y no por la exactitud "
        "interna, y el costo es un modelo de 16 MB que igual corre en 48 ms. La decisión de no cuantizar favoreció la "
        "reproducibilidad sobre el tamaño: la versión cuantizada ocupa cuatro veces menos, pero no garantiza el mismo "
        "resultado en todos los procesadores. Un hallazgo como este aparece al comparar la salida de Android con la de Python, y por eso la paridad se "
        "mide en dos niveles.",
        "El caso de la arañita roja ilustra la diferencia entre mejorar el modelo y mejorar la evidencia. Las cinco "
        "variantes de entrenamiento y la repetición de la receta base muestran que la dispersión entre ejecuciones "
        "idénticas es del orden de las diferencias entre variantes, y la regla de duda, que sí mejora la precisión de "
        "lo que la app afirma, lo hace al precio de afirmar menos. La validación cruzada permitió decidirlo con 152 imágenes en "
        "lugar de 22 y evitó cambiar la receta por una diferencia que era ruido. BioCafe no se comparó con los modelos de los trabajos relacionados con los mismos datos, así que no se puede "
        "afirmar que supere a ninguno.",
        ("sub", "4.2 Amenazas a la validez y limitaciones"),
        "La arañita roja tiene una sola fuente, RoCoLe, con fotos repetidas y etiquetas "
        "contradictorias; ninguna de las cinco variantes de entrenamiento probadas con validación cruzada la mejoró más "
        "allá del azar, por lo que es un límite de datos y no de la receta. Ningún conjunto externo contiene esta "
        "clase, así que no se sabe cómo generaliza. JMuBEN son recortes de hojas de Kenia, no fotos de hojas completas "
        "tomadas con la app. RoCoLe es café robusta y BRACOL es de Brasil, mientras que en Colombia predomina el "
        "arábica. El modelo asigna una clase a cualquier imagen, aunque no sea una hoja. Cada configuración se "
        "entrenó con una sola semilla.",
        "En cuanto a la validez interna, BRACOL se deduplicó solo por coincidencia exacta de archivo; si contiene "
        "varias tomas de una misma hoja, puede haber fuga entre particiones que infle el test interno. Siguen, además, "
        "dos riesgos de fuga que un hash no detecta: recortes de lesión de fotos de otra partición y varias tomas de "
        "una misma hoja en la clase sana de DECAFIA. En cuanto a la validez externa, el desempeño en "
        "campo no se evaluó: no se han tomado ni evaluado fotos reales en condiciones de campo. Resultados en campo: "
        "NO EJECUTADO. Las cifras de este artículo no deben leerse como el desempeño de la aplicación en una finca.",
        "En cuanto a la validez de constructo, el umbral se eligió con BRACOL, una fuente que luego se incorporó al "
        "entrenamiento; por eso las cifras de BRACOL del modelo final no son una estimación independiente. La regla de duda se calibró con modelos de validación cruzada de la "
        "misma receta y no con el modelo entregado, y su efecto en este se mide con 556 imágenes. La paridad de nivel "
        "2 se midió con 10 imágenes y la latencia, en un solo teléfono.",
        "Por último, no se provocaron situaciones de poca memoria ni de cámara no disponible, aunque el código "
        "las maneja, y la comparación de resoluciones usa lotes distintos (16 y 32), de modo que no es una comparación "
        "pura. BioCafe es un prototipo académico de apoyo y no reemplaza el diagnóstico de un "
        "profesional.",
        ("sub", "4.3 Trabajo futuro"),
        "El trabajo futuro es recolectar fotos de hojas en fincas de Norte de Santander, con las cuatro clases y "
        "etiquetadas por un agrónomo, para medir el desempeño en campo y reforzar la arañita roja. Mientras tanto, conjuntos colombianos recientes, como las 6726 imágenes multiespectrales de hojas de "
        "café de Aroca-Trujillo y Perez-Ruiz [@arocatrujillo2025], son candidatos para una primera validación en el "
        "país. También conviene añadir una clase de rechazo para imágenes que no son hojas, repetir los entrenamientos "
        "con varias semillas, evaluar el delegado GPU del teléfono y medir la latencia en más de un dispositivo.",
        ("sub", "4.4 Conclusiones"),
        "BioCafe muestra que es posible clasificar cuatro afectaciones de la hoja de café en un teléfono de gama media, "
        "sin conexión y en 48 ms, con un modelo cuya salida coincide con la de Python. La exactitud de 0,8125 en un "
        "conjunto independiente de otro país es una estimación más realista que el 0,9388 del test interno, y esa "
        "distancia es en sí misma un resultado: indica cuánto se pierde al cambiar de fuente de imágenes.",
        "La computación paralela fue necesaria en el entrenamiento, donde una GPU redujo cada corrida a menos de media "
        "hora, y en el teléfono, donde la inferencia se ejecuta fuera del hilo de la interfaz. El entrenamiento "
        "distribuido no se justifica con el tamaño actual de los datos. La validación cruzada y la regla de duda "
        "muestran que la arañita roja es un límite de datos: con los datos disponibles solo se puede mejorar la "
        "precisión de lo que se afirma, no el recall. Declarar que el desempeño en campo no se ha medido es parte del "
        "resultado.",
    ]),
]

# ---------------------------------------------------------------- references
def _load_g():
    """Import the project article builder (its ieee_runs formats one reference in IEEE style)."""
    argv = sys.argv
    sys.argv = [argv[0], str(_SOL), str(_REPO)]
    sys.path.insert(0, str(_SOL / "herramientas"))
    try:
        import generar_articulo_proyecto as G
    finally:
        sys.argv = argv
    return G


def _cited_keys():
    cite = re.compile(r"\[(@[^\]]+)\]")
    out = []
    def scan(text):
        for group in cite.findall(text):
            for k in re.findall(r"@([\w-]+)", group):
                if k not in out: out.append(k)
    for _, blocks in SECCIONES:
        for b in blocks:
            if isinstance(b, str): scan(b)
            elif b[0] == "tabla":
                t = TABLAS[b[1]]
                for row in t["filas"]:
                    for v in row: scan(str(v))
                scan(t.get("nota", "")); scan(t.get("fuente", ""))
            elif b[0] == "figura":
                scan(FIGURAS[b[1]]["pie"]); scan(FIGURAS[b[1]]["fuente"])
    return out


def _build_refs():
    G = _load_g()
    data = json.load(open(_SOL / "datos" / "referencias_proyecto.json", encoding="utf8"))
    refs = {}
    for k in _cited_keys():
        runs, (url, text) = G.ieee_runs(data[k])
        refs[k] = list(runs) + [(text, False), (".", False)]
    return refs


REFS = _build_refs()
