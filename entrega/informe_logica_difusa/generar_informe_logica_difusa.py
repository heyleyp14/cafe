#!/usr/bin/env python3
"""Build the IEEE-format report on fuzzy logic (Informe_IEEE_Logica_Difusa.docx).

Figures are drawn with matplotlib and Graphviz into figuras/. Every number of the
worked example (firing strengths, defuzzified outputs) is computed here with
numpy, so the text never hardcodes a result.

Run: python3 generar_informe_logica_difusa.py
"""
import re
import subprocess
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE / "figuras"
OUT = HERE / "Informe_IEEE_Logica_Difusa.docx"
FONT = "Times New Roman"
DOT = "/usr/bin/dot"
GVF = "Times New Roman,serif"  # Graphviz needs the fallback to resolve Times
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI".split()

plt.rcParams.update({"font.family": [FONT, "DejaVu Serif"],
                     "font.size": 8, "savefig.dpi": 220})
BLUE, ORANGE, GREEN, GREY, RED = "#2F5597", "#C55A11", "#548235", "#7F7F7F", "#A50021"


def es(x, d=2):
    """Spanish decimal comma."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ------------------------------------------------------------------ fuzzy toolkit
def trimf(x, a, b, c):
    x = np.asarray(x, float)
    left = np.ones_like(x) if b == a else (x - a) / (b - a)
    right = np.ones_like(x) if c == b else (c - x) / (c - b)
    return np.clip(np.minimum(left, right), 0, 1)


def trapmf(x, a, b, c, d):
    x = np.asarray(x, float)
    left = np.ones_like(x) if b == a else (x - a) / (b - a)
    right = np.ones_like(x) if d == c else (d - x) / (d - c)
    return np.clip(np.minimum(np.minimum(left, right), 1), 0, 1)


def gaussmf(x, c, s):
    return np.exp(-((np.asarray(x, float) - c) ** 2) / (2 * s ** 2))


def gbellmf(x, a, b, c):
    return 1 / (1 + np.abs((np.asarray(x, float) - c) / a) ** (2 * b))


def sigmf(x, a, c):
    return 1 / (1 + np.exp(-a * (np.asarray(x, float) - c)))


# Worked example: tip controller (service and food quality -> tip %)
XS = np.linspace(0, 10, 1001)
Z = np.linspace(0, 25, 2501)
SERV = {"pobre": (0, 0, 5), "bueno": (0, 5, 10), "excelente": (5, 10, 10)}
COMIDA = {"rancia": (0, 0, 1, 3), "deliciosa": (7, 9, 10, 10)}
PROP = {"baja": (0, 0, 13), "media": (0, 13, 25), "alta": (13, 25, 25)}
SUGENO = {"baja": 5.0, "media": 15.0, "alta": 25.0}
S_IN, C_IN = 6.5, 8.0


def fire(s, c):
    ms = {k: float(trimf(s, *v)) for k, v in SERV.items()}
    mc = {k: float(trapmf(c, *v)) for k, v in COMIDA.items()}
    return ms, mc, {"baja": max(ms["pobre"], mc["rancia"]), "media": ms["bueno"],
                    "alta": max(ms["excelente"], mc["deliciosa"])}


def aggregate(w):
    return np.max([np.minimum(w[k], trimf(Z, *PROP[k])) for k in PROP], axis=0)


def defuzz(mu):
    area = np.cumsum(mu)
    peak = np.isclose(mu, mu.max())
    return {"centroide": float(np.sum(mu * Z) / np.sum(mu)),
            "bisector": float(Z[np.searchsorted(area, area[-1] / 2)]),
            "mom": float(Z[peak].mean()), "som": float(Z[peak].min()), "lom": float(Z[peak].max())}


def sugeno(w):
    return sum(w[k] * SUGENO[k] for k in w) / sum(w.values())


MS, MC, W = fire(S_IN, C_IN)
AGG = aggregate(W)
D = defuzz(AGG)
TS = sugeno(W)
ALTA_175 = float(sigmf(1.75, 30, 1.72))  # membership of 1.75 m in 'tall' (Fig. 2)

# ------------------------------------------------------------------ authors
TITULO = "Lógica difusa: fundamentos, sistemas de inferencia y aplicaciones"
AUTORES = [
    ("Heyley Yurani Parada Parada", "1093887319", "heyley.paradapar@unipamplona.edu.co"),
    ("Lisbeth Gissel Cordero Tovar", "1093293375", "lisbeth.corderotov@unipamplona.edu.co"),
]
AFILIACION = ["Programa de Ingeniería de Sistemas, Facultad de Ingenierías y Arquitectura",
              "Universidad de Pamplona, Villa del Rosario, Norte de Santander, Colombia"]

# ------------------------------------------------------------------ references (all DOIs checked on Crossref)
REFS = {
    "zadeh65": 'L. A. Zadeh, "Fuzzy sets," *Inf. Control*, vol. 8, no. 3, pp. 338–353, 1965, '
               'doi: 10.1016/S0019-9958(65)90241-X.',
    "zadeh73": 'L. A. Zadeh, "Outline of a new approach to the analysis of complex systems and decision '
               'processes," *IEEE Trans. Syst., Man, Cybern.*, vol. SMC-3, no. 1, pp. 28–44, 1973, '
               'doi: 10.1109/TSMC.1973.5408575.',
    "zadeh75": 'L. A. Zadeh, "The concept of a linguistic variable and its application to approximate '
               'reasoning—I," *Inf. Sci.*, vol. 8, no. 3, pp. 199–249, 1975, doi: 10.1016/0020-0255(75)90036-5.',
    "zadeh78": 'L. A. Zadeh, "Fuzzy sets as a basis for a theory of possibility," *Fuzzy Sets Syst.*, vol. 1, '
               'no. 1, pp. 3–28, 1978, doi: 10.1016/0165-0114(78)90029-5.',
    "zadeh96": 'L. A. Zadeh, "Fuzzy logic = computing with words," *IEEE Trans. Fuzzy Syst.*, vol. 4, no. 2, '
               'pp. 103–111, 1996, doi: 10.1109/91.493904.',
    "bellman": 'R. E. Bellman y L. A. Zadeh, "Decision-making in a fuzzy environment," *Manage. Sci.*, '
               'vol. 17, no. 4, pp. B-141–B-164, 1970, doi: 10.1287/mnsc.17.4.B141.',
    "mamdani74": 'E. H. Mamdani, "Application of fuzzy algorithms for control of simple dynamic plant," '
                 '*Proc. Inst. Elect. Eng.*, vol. 121, no. 12, pp. 1585–1588, 1974, doi: 10.1049/piee.1974.0328.',
    "mamdani75": 'E. H. Mamdani y S. Assilian, "An experiment in linguistic synthesis with a fuzzy logic '
                 'controller," *Int. J. Man-Mach. Stud.*, vol. 7, no. 1, pp. 1–13, 1975, '
                 'doi: 10.1016/S0020-7373(75)80002-2.',
    "takagi": 'T. Takagi y M. Sugeno, "Fuzzy identification of systems and its applications to modeling and '
              'control," *IEEE Trans. Syst., Man, Cybern.*, vol. SMC-15, no. 1, pp. 116–132, 1985, '
              'doi: 10.1109/TSMC.1985.6313399.',
    "sugeno88": 'M. Sugeno y G. T. Kang, "Structure identification of fuzzy model," *Fuzzy Sets Syst.*, '
                'vol. 28, no. 1, pp. 15–33, 1988, doi: 10.1016/0165-0114(88)90113-3.',
    "hajek": 'P. Hájek, *Metamathematics of Fuzzy Logic* (Trends in Logic, vol. 4). Dordrecht, Países Bajos: '
             'Springer, 1998, doi: 10.1007/978-94-011-5300-3.',
    "zimmermann": 'H.-J. Zimmermann, "Fuzzy set theory," *WIREs Comput. Stat.*, vol. 2, no. 3, pp. 317–332, '
                  '2010, doi: 10.1002/wics.82.',
    "mendel95": 'J. M. Mendel, "Fuzzy logic systems for engineering: A tutorial," *Proc. IEEE*, vol. 83, no. 3, '
                'pp. 345–377, 1995, doi: 10.1109/5.364485.',
    "lee1": 'C. C. Lee, "Fuzzy logic in control systems: Fuzzy logic controller—Part I," *IEEE Trans. Syst., '
            'Man, Cybern.*, vol. 20, no. 2, pp. 404–418, 1990, doi: 10.1109/21.52551.',
    "lee2": 'C. C. Lee, "Fuzzy logic in control systems: Fuzzy logic controller—Part II," *IEEE Trans. Syst., '
            'Man, Cybern.*, vol. 20, no. 2, pp. 419–435, 1990, doi: 10.1109/21.52552.',
    "yager": 'R. R. Yager, "On ordered weighted averaging aggregation operators in multicriteria '
             'decisionmaking," *IEEE Trans. Syst., Man, Cybern.*, vol. 18, no. 1, pp. 183–190, 1988, '
             'doi: 10.1109/21.87068.',
    "jang": 'J.-S. R. Jang, "ANFIS: Adaptive-network-based fuzzy inference system," *IEEE Trans. Syst., Man, '
            'Cybern.*, vol. 23, no. 3, pp. 665–685, 1993, doi: 10.1109/21.256541.',
    "wang92a": 'L.-X. Wang y J. M. Mendel, "Generating fuzzy rules by learning from examples," *IEEE Trans. '
               'Syst., Man, Cybern.*, vol. 22, no. 6, pp. 1414–1427, 1992, doi: 10.1109/21.199466.',
    "wang92b": 'L.-X. Wang y J. M. Mendel, "Fuzzy basis functions, universal approximation, and orthogonal '
               'least-squares learning," *IEEE Trans. Neural Netw.*, vol. 3, no. 5, pp. 807–814, 1992, '
               'doi: 10.1109/72.159070.',
    "bezdek": 'J. C. Bezdek, R. Ehrlich y W. Full, "FCM: The fuzzy c-means clustering algorithm," *Comput. '
              'Geosci.*, vol. 10, no. 2–3, pp. 191–203, 1984, doi: 10.1016/0098-3004(84)90020-7.',
    "karnik": 'N. N. Karnik, J. M. Mendel y Q. Liang, "Type-2 fuzzy logic systems," *IEEE Trans. Fuzzy Syst.*, '
              'vol. 7, no. 6, pp. 643–658, 1999, doi: 10.1109/91.811231.',
    "mendeljohn": 'J. M. Mendel y R. I. B. John, "Type-2 fuzzy sets made simple," *IEEE Trans. Fuzzy Syst.*, '
                  'vol. 10, no. 2, pp. 117–127, 2002, doi: 10.1109/91.995115.',
    "mendel17": 'J. M. Mendel, *Uncertain Rule-Based Fuzzy Systems: Introduction and New Directions*, 2.ª ed. '
                'Cham, Suiza: Springer, 2017, doi: 10.1007/978-3-319-51370-6.',
    "atanassov": 'K. T. Atanassov, "Intuitionistic fuzzy sets," *Fuzzy Sets Syst.*, vol. 20, no. 1, pp. 87–96, '
                 '1986, doi: 10.1016/S0165-0114(86)80034-3.',
    "torra": 'V. Torra, "Hesitant fuzzy sets," *Int. J. Intell. Syst.*, vol. 25, no. 6, pp. 529–539, 2010, '
             'doi: 10.1002/int.20418.',
    "kosko": 'B. Kosko, "Fuzzy cognitive maps," *Int. J. Man-Mach. Stud.*, vol. 24, no. 1, pp. 65–75, 1986, '
             'doi: 10.1016/S0020-7373(86)80040-2.',
    "herrera": 'F. Herrera y L. Martínez, "A 2-tuple fuzzy linguistic representation model for computing with '
               'words," *IEEE Trans. Fuzzy Syst.*, vol. 8, no. 6, pp. 746–752, 2000, doi: 10.1109/91.890332.',
    "hullermeier": 'E. Hüllermeier, "Fuzzy methods in machine learning and data mining: Status and prospects," '
                   '*Fuzzy Sets Syst.*, vol. 156, no. 3, pp. 387–406, 2005, doi: 10.1016/j.fss.2005.05.036.',
    "precup": 'R.-E. Precup y H. Hellendoorn, "A survey on industrial applications of fuzzy control," '
              '*Comput. Ind.*, vol. 62, no. 3, pp. 213–226, 2011, doi: 10.1016/j.compind.2010.10.001.',
}

# ------------------------------------------------------------------ content
RESUMEN = (
    "La lógica difusa es una extensión de la lógica clásica que admite grados de verdad entre 0 y 1 y permite "
    "representar conceptos imprecisos del lenguaje natural, como «alto», «caliente» o «rápido». Este informe "
    "describe su origen, desde las lógicas multivaluadas de comienzos del siglo XX hasta la teoría de conjuntos "
    "difusos propuesta por Lotfi A. Zadeh en 1965; presenta los conjuntos difusos, las funciones de pertenencia, "
    "las operaciones mediante normas triangulares, las variables lingüísticas y el razonamiento aproximado; y "
    "explica la arquitectura de un sistema de inferencia difusa con sus etapas de fuzzificación, evaluación de "
    "reglas, agregación y defuzzificación, comparando los modelos de Mamdani y de Takagi-Sugeno. Se desarrolla "
    "paso a paso un ejemplo de inferencia con dos entradas y tres reglas: para un servicio de 6,5 y una comida "
    f"de 8,0 sobre 10, el método del centroide recomienda una propina de {es(D['centroide'])} % y el modelo de "
    f"Sugeno de orden cero, {es(TS)} %. Finalmente se revisan las extensiones (conjuntos de tipo 2, "
    "intuicionistas, sistemas neurodifusos y agrupamiento difuso), las aplicaciones, las herramientas de "
    "software y las ventajas y limitaciones del enfoque. Se concluye que la lógica difusa es una herramienta "
    "eficaz para modelar el conocimiento experto y la incertidumbre cuando no se dispone de un modelo "
    "matemático preciso, a costa de depender del diseño de las reglas y de las funciones de pertenencia."
)
PALABRAS = ("Lógica difusa, conjuntos difusos, funciones de pertenencia, variables lingüísticas, inferencia de "
            "Mamdani, modelo de Takagi-Sugeno, defuzzificación, ANFIS, conjuntos difusos de tipo 2.")
ABSTRACT = (
    "Fuzzy logic extends classical logic by allowing degrees of truth between 0 and 1, which makes it possible "
    "to represent vague natural-language concepts such as \"tall\", \"hot\" or \"fast\". This report traces its "
    "origin, from early twentieth-century many-valued logics to the fuzzy set theory proposed by Lotfi A. Zadeh "
    "in 1965; presents fuzzy sets, membership functions, operations based on triangular norms, linguistic "
    "variables and approximate reasoning; and explains the architecture of a fuzzy inference system, with its "
    "fuzzification, rule evaluation, aggregation and defuzzification stages, comparing the Mamdani and "
    "Takagi-Sugeno models. A two-input, three-rule inference example is worked out step by step: for a service "
    f"score of 6.5 and a food score of 8.0 out of 10, the centroid method recommends a {D['centroide']:.2f}% tip "
    f"and a zero-order Sugeno model {TS:.2f}%. Extensions (type-2 and intuitionistic fuzzy sets, neuro-fuzzy "
    "systems and fuzzy clustering), applications, software tools, advantages and limitations are also "
    "reviewed. Fuzzy logic is an effective tool to model expert knowledge and uncertainty when no precise "
    "mathematical model is available, at the cost of depending on the design of rules and membership functions."
)
INDEX_TERMS = ("Fuzzy logic, fuzzy sets, membership functions, linguistic variables, Mamdani inference, "
               "Takagi-Sugeno model, defuzzification, ANFIS, type-2 fuzzy sets.")

TABLAS = {
    "comparacion": (
        "Lógica clásica frente a lógica difusa",
        ["Aspecto", "Lógica clásica", "Lógica difusa"],
        [("Valores de verdad", "{0, 1}", "Intervalo [0, 1]"),
         ("Pertenencia", "Un elemento pertenece o no", "Pertenece en cierto grado"),
         ("Fronteras", "Nítidas", "Graduales"),
         ("Tercero excluido", "Siempre se cumple: A ∨ ¬A = 1", "No siempre: máx(μ, 1 − μ) ≤ 1"),
         ("No contradicción", "Siempre se cumple: A ∧ ¬A = 0", "No siempre: mín(μ, 1 − μ) ≥ 0"),
         ("Conocimiento", "Ecuaciones y reglas exactas", "Reglas lingüísticas Si–Entonces"),
         ("Inferencia", "Modus ponens exacto", "Modus ponens generalizado")],
        [0.85, 1.2, 1.25],
        "Fuente: elaboración propia a partir de [[zadeh65]], [[hajek]] y [[zimmermann]].",
    ),
    "tnormas": (
        "Normas y conormas triangulares más usadas",
        ["Familia", "t-norma T(a, b)", "t-conorma S(a, b)"],
        [("Mínimo / máximo (Zadeh)", "mín(a, b)", "máx(a, b)"),
         ("Producto / suma probabilística", "a · b", "a + b − a · b"),
         ("Łukasiewicz", "máx(0, a + b − 1)", "mín(1, a + b)"),
         ("Drástica", "b si a = 1; a si b = 1; 0 en otro caso", "b si a = 0; a si b = 0; 1 en otro caso")],
        [1.0, 1.15, 1.15],
        "Para toda t-norma T ≤ mín y para toda t-conorma S ≥ máx [[zimmermann]], [[hajek]].",
    ),
    "modelos": (
        "Comparación de los principales modelos de inferencia difusa",
        ["Aspecto", "Mamdani", "Takagi-Sugeno", "Tsukamoto"],
        [("Consecuente", "Conjunto difuso", "Función de las entradas", "Conjunto monótono"),
         ("Salida por regla", "Conjunto recortado", "Valor numérico", "Valor numérico"),
         ("Defuzzificación", "Necesaria (centroide…)", "Promedio ponderado", "Promedio ponderado"),
         ("Interpretabilidad", "Alta", "Media", "Media"),
         ("Costo de cómputo", "Alto", "Bajo", "Bajo"),
         ("Ajuste con datos", "Difícil", "Sencillo (ANFIS)", "Moderado"),
         ("Uso típico", "Sistemas expertos, control", "Modelado, control adaptativo", "Poco frecuente")],
        [0.92, 0.8, 0.88, 0.7],
        "Fuente: [[mamdani75]], [[takagi]], [[jang]], [[mendel95]].",
    ),
    "defuzz": (
        "Métodos de defuzzificación aplicados al ejemplo",
        ["Método", "Criterio", "Propina (%)"],
        [("Centroide (COG)", "Centro de gravedad del área", es(D["centroide"])),
         ("Bisector", "Divide el área en dos mitades iguales", es(D["bisector"])),
         ("Media de máximos (MOM)", "Promedio de los puntos de mayor grado", es(D["mom"])),
         ("Menor de máximos (SOM)", "Primer punto de mayor grado", es(D["som"])),
         ("Mayor de máximos (LOM)", "Último punto de mayor grado", es(D["lom"])),
         ("Sugeno de orden cero", "Promedio ponderado de constantes", es(TS))],
        [1.05, 1.6, 0.65],
        f"Entradas: servicio = {es(S_IN, 1)}, comida = {es(C_IN, 1)}. Resultados calculados numéricamente "
        "con 2501 puntos en el universo de la propina [[lee2]].",
    ),
    "aplicaciones": (
        "Campos de aplicación de la lógica difusa",
        ["Campo", "Ejemplos"],
        [("Control industrial", "Hornos de cemento, trenes, robots, motores y procesos químicos"),
         ("Electrodomésticos", "Lavadoras, aire acondicionado, cámaras con enfoque y estabilización"),
         ("Automoción", "Frenos ABS, transmisiones automáticas y control de crucero"),
         ("Medicina", "Apoyo al diagnóstico y dosificación de fármacos"),
         ("Decisión multicriterio", "Selección de proveedores y evaluación de riesgos"),
         ("Aprendizaje automático", "Agrupamiento difuso, clasificadores e IA explicable"),
         ("Procesamiento de imágenes", "Segmentación, detección de bordes y filtrado de ruido")],
        [1.05, 2.25],
        "Fuente: [[precup]], [[lee1]], [[bellman]], [[hullermeier]], [[bezdek]].",
    ),
    "herramientas": (
        "Herramientas de software para lógica difusa",
        ["Herramienta", "Lenguaje", "Características"],
        [("Fuzzy Logic Toolbox", "MATLAB", "Diseñador gráfico, Mamdani, Sugeno, tipo 2 y ANFIS"),
         ("scikit-fuzzy", "Python", "Funciones de pertenencia, inferencia y FCM; libre"),
         ("simpful", "Python", "Definición de reglas en texto; Mamdani y Sugeno"),
         ("jFuzzyLogic", "Java", "Implementa el lenguaje FCL del estándar IEC 61131-7"),
         ("FuzzyLite", "C++ / Java", "Biblioteca ligera para sistemas embebidos"),
         ("FisPro", "Java / C++", "Diseño de sistemas interpretables a partir de datos")],
        [0.95, 0.7, 1.65],
        "Fuente: documentación oficial de cada herramienta.",
    ),
}

SECCIONES = [
    ("Introducción", [
        "Gran parte del conocimiento humano se expresa con palabras imprecisas. Una persona entiende sin dificultad "
        "instrucciones como «si la temperatura es alta, abra un poco la válvula», aunque «alta» y «un poco» no "
        "tengan un límite exacto. La lógica clásica, en cambio, solo admite dos valores de verdad y obliga a fijar "
        "umbrales rígidos: si «alta» empieza en 30 °C, entonces 29,9 °C no es una temperatura alta, lo que "
        "contradice la intuición.",
        "La lógica difusa (fuzzy logic) resuelve este problema al permitir que una proposición sea verdadera en "
        "cierto grado, expresado por un número del intervalo [0, 1] [[zadeh65]]. Sobre esta idea se construyen "
        "los sistemas de inferencia difusa, capaces de traducir reglas lingüísticas de un experto en un algoritmo "
        "de cálculo [[zadeh73]], [[mendel95]]. Desde los primeros controladores de la década de 1970 [[mamdani74]], "
        "la técnica se ha aplicado en el control industrial, los electrodomésticos, la medicina, la toma de "
        "decisiones y el aprendizaje automático [[precup]], [[hullermeier]].",
        "Este informe presenta el tema de forma integral: la sección II narra su origen y evolución; la III "
        "contrasta la lógica clásica con la difusa; la IV define los conjuntos difusos y las funciones de "
        "pertenencia; la V trata las operaciones; la VI, las variables lingüísticas; la VII, el razonamiento "
        "aproximado; la VIII, la arquitectura de los sistemas de inferencia; la IX desarrolla un ejemplo "
        "completo; la X describe las extensiones; la XI, las aplicaciones y herramientas; la XII, las ventajas y "
        "limitaciones, y la XIII presenta las conclusiones.",
    ]),
    ("Origen y evolución", [
        "La idea de abandonar la bivalencia es anterior a la lógica difusa. En 1920 Jan Łukasiewicz propuso una "
        "lógica de tres valores y luego la generalizó a infinitos valores; estas lógicas multivaluadas son hoy la "
        "base formal de la lógica difusa en sentido estricto [[hajek]].",
        "En 1965 Lotfi A. Zadeh, profesor de la Universidad de California en Berkeley, publicó «Fuzzy sets», "
        "donde definió un conjunto cuya función característica toma valores en [0, 1] [[zadeh65]]. En 1970, junto "
        "con Richard Bellman, aplicó la idea a la toma de decisiones [[bellman]], y en 1973 propuso describir "
        "sistemas complejos mediante variables lingüísticas y reglas Si–Entonces [[zadeh73]], [[zadeh75]].",
        "La primera aplicación práctica llegó en 1974–1975, cuando Ebrahim Mamdani y Sedrak Assilian controlaron "
        "una máquina de vapor con reglas difusas [[mamdani74]], [[mamdani75]]. En 1985 Tomohiro Takagi y Michio "
        "Sugeno propusieron consecuentes funcionales que facilitaron el modelado a partir de datos [[takagi]], "
        "[[sugeno88]]. La década de 1980 vio aplicaciones industriales notables, como el control de hornos de "
        "cemento en Dinamarca y la operación automática del metro de Sendai en Japón, y la década de 1990 trajo "
        "una ola de productos de consumo con control difuso [[precup]].",
        "La disciplina siguió creciendo con la teoría de la posibilidad [[zadeh78]], los sistemas neurodifusos "
        "[[jang]], la computación con palabras [[zadeh96]] y los conjuntos de tipo 2 [[karnik]]. La Fig. 1 "
        "resume los hitos principales.",
        ("fig", "linea_tiempo", "Hitos en la historia de la lógica difusa [[zadeh65]], [[mamdani75]], "
                                "[[takagi]], [[jang]], [[karnik]], [[precup]].", 3.3),
    ]),
    ("Lógica clásica y lógica difusa", [
        "En la teoría clásica de conjuntos, un elemento x pertenece o no a un conjunto A; su función "
        "característica solo vale 0 o 1. En un conjunto difuso, la función de pertenencia μA(x) asigna a cada "
        "elemento un grado entre 0 y 1 [[zadeh65]]. La Fig. 2 muestra el concepto «persona alta»: con un "
        "conjunto clásico, quien mide 1,79 m no es alto y quien mide 1,80 m sí lo es; con un conjunto difuso, "
        "la pertenencia crece de forma gradual.",
        ("fig", "clasico_difuso", "Conjunto clásico frente a conjunto difuso para el concepto «persona alta».", 3.3),
        "Es importante distinguir el grado de pertenencia de una probabilidad. La probabilidad mide la "
        "incertidumbre sobre si un evento ocurrirá; el grado de pertenencia mide cuánto se ajusta un elemento ya "
        f"conocido a un concepto vago. Que una persona de 1,75 m sea alta en grado {es(ALTA_175)} no significa "
        f"que tenga un {es(ALTA_175 * 100, 0)} % de probabilidad de ser alta [[zimmermann]], [[zadeh78]]. La "
        "Tabla I resume las diferencias.",
        ("tabla", "comparacion"),
    ]),
    ("Conjuntos difusos y funciones de pertenencia", [
        "Sea X un universo de discurso. Un conjunto difuso A en X se define como un conjunto de pares ordenados "
        "[[zadeh65]]:",
        ("ecuacion", "A = { (x, μA(x)) | x ∈ X },   μA : X → [0, 1]", 1),
        ("sub", "A. Elementos de un conjunto difuso"),
        "El soporte de A es el conjunto de elementos con μA(x) > 0; el núcleo, el de los elementos con μA(x) = 1; "
        "la altura es el mayor grado de pertenencia, y el conjunto es normal si su altura vale 1. El corte α de A "
        "es el conjunto clásico Aα = {x | μA(x) ≥ α}, que permite pasar de lo difuso a lo nítido y operar con "
        "intervalos [[zimmermann]]. La Fig. 3 ilustra estos elementos.",
        ("fig", "elementos", "Soporte, núcleo, altura y corte α de un conjunto difuso trapezoidal.", 3.1),
        ("sub", "B. Tipos de funciones de pertenencia"),
        "La forma de μA se elige según el conocimiento disponible y el costo de cómputo. Las más usadas son la "
        "triangular, la trapezoidal, la gaussiana, la campana generalizada, la sigmoide y el singleton "
        "[[mendel95]], [[jang]] (Fig. 4). Las funciones triangular y gaussiana se definen así:",
        ("ecuacion", "μ(x) = máx( mín( (x − a)/(b − a), (c − x)/(c − b) ), 0 )", 2),
        ("ecuacion", "μ(x) = exp( −(x − c)² / (2σ²) )", 3),
        ("fig", "funciones", "Funciones de pertenencia más comunes.", 3.3),
        "Las funciones lineales por tramos son baratas de evaluar y fáciles de explicar, por lo que dominan en "
        "sistemas embebidos; las funciones suaves, como la gaussiana y la campana, son derivables y se prefieren "
        "cuando los parámetros se ajustan con datos mediante gradiente [[jang]], [[wang92b]].",
    ]),
    ("Operaciones con conjuntos difusos", [
        "Zadeh definió la intersección, la unión y el complemento de conjuntos difusos con el mínimo, el máximo y "
        "el complemento a uno [[zadeh65]]:",
        ("ecuacion", "μA∩B(x) = mín( μA(x), μB(x) )", 4),
        ("ecuacion", "μA∪B(x) = máx( μA(x), μB(x) )", 5),
        ("ecuacion", "μ¬A(x) = 1 − μA(x)", 6),
        "La Fig. 5 muestra el resultado de las tres operaciones sobre dos conjuntos triangulares. A diferencia de "
        "la lógica clásica, la intersección de un conjunto con su complemento no es vacía y su unión no cubre "
        "todo el universo, por lo que no se cumplen las leyes del tercero excluido ni de no contradicción.",
        ("fig", "operaciones", "Intersección, unión y complemento de conjuntos difusos.", 3.3),
        "El mínimo y el máximo son casos particulares de familias más generales: las normas triangulares "
        "(t-normas), que modelan la conjunción «Y», y las conormas triangulares (t-conormas), que modelan la "
        "disyunción «O». Una t-norma es conmutativa, asociativa, monótona y tiene al 1 como neutro [[hajek]], "
        "[[zimmermann]]. La Tabla II lista las más empleadas. Para agregar varios criterios con distinta "
        "importancia también se usan operadores compensatorios, como el promedio ponderado ordenado (OWA) de "
        "Yager [[yager]].",
        ("tabla", "tnormas"),
    ]),
    ("Variables lingüísticas y modificadores", [
        "Una variable lingüística es una variable cuyos valores son palabras en lugar de números [[zadeh75]]. Se "
        "define por su nombre (por ejemplo, temperatura), su conjunto de términos (fría, templada, caliente), su "
        "universo de discurso (de 0 °C a 40 °C) y la función de pertenencia asociada a cada término. La Fig. 6 "
        "muestra una partición de la variable temperatura en tres términos.",
        "Los modificadores (hedges) alteran el significado de un término. Zadeh propuso la concentración para "
        "«muy» y la dilatación para «algo» [[zadeh75]]:",
        ("ecuacion", "μmuy A(x) = μA(x)²,   μalgo A(x) = √μA(x)", 7),
        ("fig", "linguistica", "Variable lingüística temperatura con los modificadores «muy» y «algo».", 3.3),
        "Las variables lingüísticas son el puente entre el lenguaje del experto y el cálculo numérico, y son el "
        "fundamento de la computación con palabras [[zadeh96]]. Modelos posteriores, como la representación "
        "lingüística de 2-tuplas, permiten operar con términos sin perder información al redondear [[herrera]].",
    ]),
    ("Razonamiento aproximado y reglas difusas", [
        "El conocimiento de un sistema difuso se expresa con reglas de la forma «Si x es A, entonces y es B», "
        "donde A y B son términos lingüísticos [[zadeh73]]. Las reglas se pueden obtener de expertos o generarse "
        "automáticamente a partir de datos [[wang92a]].",
        "La regla se interpreta como una relación difusa R entre X e Y. En el modelo de Mamdani la implicación se "
        "calcula con el mínimo [[mamdani75]]:",
        ("ecuacion", "μR(x, y) = mín( μA(x), μB(y) )", 8),
        "El razonamiento aproximado generaliza el modus ponens: si se observa «x es A′», un hecho parecido pero "
        "no idéntico a A, se concluye «y es B′» mediante la regla composicional de inferencia, "
        "μB′(y) = máxx mín( μA′(x), μR(x, y) ) [[zadeh73]], [[lee2]]. Así, una regla se activa en proporción "
        "al grado en que se cumple su antecedente, en lugar de dispararse o no.",
    ]),
    ("Sistemas de inferencia difusa", [
        "Un sistema de inferencia difusa (FIS) transforma entradas numéricas en salidas numéricas usando reglas "
        "lingüísticas. Su arquitectura, mostrada en la Fig. 7, tiene cuatro componentes [[lee1]], [[mendel95]]:",
        ("lista", [
            "Fuzzificación: calcula el grado de pertenencia de cada entrada nítida a cada término lingüístico.",
            "Base de conocimiento: contiene la base de datos (universos y funciones de pertenencia) y la base de "
            "reglas.",
            "Motor de inferencia: evalúa los antecedentes con t-normas o t-conormas, aplica la implicación y agrega "
            "las conclusiones de todas las reglas.",
            "Defuzzificación: convierte el conjunto difuso de salida en un valor nítido.",
        ]),
        ("fig", "arquitectura", "Arquitectura de un sistema de inferencia difusa [[lee1]], [[mendel95]].", 2.9),
        ("sub", "A. Modelo de Mamdani"),
        "En el modelo de Mamdani el consecuente de cada regla es un conjunto difuso. Cada regla recorta su "
        "consecuente a la altura de su grado de activación y los conjuntos recortados se unen con el máximo; el "
        "resultado debe defuzzificarse [[mamdani75]]. Es el modelo más intuitivo y el más usado para capturar "
        "conocimiento experto.",
        ("sub", "B. Modelo de Takagi-Sugeno"),
        "En el modelo de Takagi-Sugeno (TSK) el consecuente es una función de las entradas, normalmente lineal: "
        "«Si x es A y y es B, entonces z = p·x + q·y + r». La salida es el promedio de las salidas de las reglas "
        "ponderado por sus grados de activación wi [[takagi]], [[sugeno88]]:",
        ("ecuacion", "z = Σ wi·zi / Σ wi", 9),
        "Cuando zi es una constante se habla de un modelo de Sugeno de orden cero. Este modelo evita la "
        "defuzzificación, es eficiente y se presta a la optimización con datos [[jang]].",
        ("sub", "C. Defuzzificación"),
        "El método más común es el centroide, que devuelve el centro de gravedad del área bajo el conjunto "
        "agregado [[lee2]]:",
        ("ecuacion", "z* = ∫ μ(z)·z dz / ∫ μ(z) dz", 10),
        "Otros métodos son el bisector, que divide el área en dos partes iguales, y los métodos de máximos (media, "
        "menor y mayor de máximos), más baratos pero menos suaves. La Tabla III compara los modelos de inferencia.",
        ("tabla", "modelos"),
    ]),
    ("Ejemplo de inferencia paso a paso", [
        "Para ilustrar el proceso se diseña un sistema de Mamdani que recomienda el porcentaje de propina en un "
        "restaurante a partir de dos entradas calificadas de 0 a 10: la calidad del servicio, con los términos "
        "pobre, bueno y excelente (triangulares), y la calidad de la comida, con los términos rancia y deliciosa "
        "(trapezoidales). La salida, la propina, va de 0 % a 25 % con los términos baja, media y alta. La base de "
        "conocimiento tiene tres reglas:",
        ("lista", [
            "R1: Si el servicio es pobre O la comida es rancia, entonces la propina es baja.",
            "R2: Si el servicio es bueno, entonces la propina es media.",
            "R3: Si el servicio es excelente O la comida es deliciosa, entonces la propina es alta.",
        ]),
        f"Paso 1, fuzzificación. Para un servicio de {es(S_IN, 1)} y una comida de {es(C_IN, 1)}, los grados son "
        f"μpobre = {es(MS['pobre'])}, μbueno = {es(MS['bueno'])}, μexcelente = {es(MS['excelente'])}, "
        f"μrancia = {es(MC['rancia'])} y μdeliciosa = {es(MC['deliciosa'])}.",
        f"Paso 2, evaluación de reglas. El conector O se calcula con el máximo: w1 = máx({es(MS['pobre'])}; "
        f"{es(MC['rancia'])}) = {es(W['baja'])}, w2 = {es(W['media'])} y w3 = máx({es(MS['excelente'])}; "
        f"{es(MC['deliciosa'])}) = {es(W['alta'])}.",
        "Paso 3, implicación y agregación. Cada consecuente se recorta a la altura de su regla con el mínimo y "
        "los tres resultados se unen con el máximo, como se aprecia en la Fig. 8.",
        ("fig", "inferencia", "Inferencia de Mamdani del ejemplo: recorte de cada consecuente (filas R1 a R3) y "
                              "conjunto agregado con su centroide (fila inferior).", 3.3),
        f"Paso 4, defuzzificación. Con la ecuación (10), el centroide del conjunto agregado es "
        f"z* = {es(D['centroide'])} %. La Fig. 9 y la Tabla IV muestran que los distintos métodos dan valores "
        f"diferentes: los métodos de máximos solo consideran la meseta más alta, la de R2, e ignoran el aporte de "
        f"R3, por lo que van de {es(D['som'])} % a {es(D['lom'])} %. Si los "
        f"consecuentes se reemplazan por las constantes 5 %, 15 % y 25 % (modelo de Sugeno de orden cero), la "
        f"ecuación (9) da ({es(W['media'])} · 15 + {es(W['alta'])} · 25) / ({es(W['media'])} + {es(W['alta'])}) "
        f"= {es(TS)} %.",
        ("fig", "defuzzificacion", "Resultado de cinco métodos de defuzzificación sobre el conjunto agregado.", 3.3),
        ("tabla", "defuzz"),
        "Repitiendo el cálculo para todas las combinaciones de entradas se obtiene la superficie de control de la "
        "Fig. 10. La superficie es continua y no lineal: tres reglas lingüísticas bastan para definir una función "
        "suave de dos variables, algo que con umbrales clásicos produciría saltos bruscos [[wang92b]].",
        ("fig", "superficie", "Superficie de control del sistema de propinas (centroide).", 3.2),
    ]),
    ("Extensiones de la lógica difusa", [
        ("sub", "A. Conjuntos difusos de tipo 2"),
        "En un conjunto de tipo 1 el grado de pertenencia es un número exacto, lo que resulta paradójico cuando "
        "los propios expertos no coinciden en la forma de la función. En un conjunto de tipo 2 el grado de "
        "pertenencia es a su vez difuso; en su versión de intervalo, cada x tiene un grado entre una función "
        "inferior y otra superior, y el área entre ambas se llama huella de incertidumbre (FOU) (Fig. 11) "
        "[[karnik]], [[mendeljohn]], [[mendel17]]. Los sistemas de tipo 2 toleran mejor el ruido, a costa de una "
        "etapa adicional de reducción de tipo.",
        ("fig", "tipo2", "Conjunto difuso de tipo 2 de intervalo y su huella de incertidumbre (FOU).", 3.2),
        ("sub", "B. Otras generalizaciones"),
        "Los conjuntos difusos intuicionistas asignan por separado un grado de pertenencia y otro de no "
        "pertenencia, cuya suma puede ser menor que 1, de modo que el resto expresa duda [[atanassov]]. Los "
        "conjuntos vacilantes (hesitant) permiten que un elemento tenga varios grados posibles cuando distintos "
        "evaluadores no se ponen de acuerdo [[torra]]. Los mapas cognitivos difusos representan sistemas causales "
        "como grafos con pesos difusos [[kosko]].",
        ("sub", "C. Sistemas neurodifusos"),
        "ANFIS (Adaptive-Network-based Fuzzy Inference System) representa un modelo de Takagi-Sugeno como una red "
        "de cinco capas cuyos parámetros se ajustan con un aprendizaje híbrido de descenso por gradiente y "
        "mínimos cuadrados [[jang]] (Fig. 12). Combina la capacidad de aprendizaje de las redes neuronales con la "
        "interpretabilidad de las reglas difusas. Los sistemas difusos son además aproximadores universales: "
        "pueden aproximar cualquier función continua en un dominio compacto con la precisión deseada [[wang92b]].",
        ("fig", "anfis", "Arquitectura de ANFIS para dos entradas y dos reglas [[jang]].", 3.3),
        ("sub", "D. Agrupamiento difuso"),
        "El algoritmo c-medias difuso (FCM) permite que cada dato pertenezca a varios grupos con distinto grado, "
        "en lugar de asignarlo a uno solo como k-medias. Se usa en segmentación de imágenes, reconocimiento de "
        "patrones y para generar automáticamente las funciones de pertenencia de un sistema difuso [[bezdek]], "
        "[[hullermeier]].",
    ]),
    ("Aplicaciones y herramientas", [
        "El control fue el primer campo de éxito de la lógica difusa, porque permite controlar procesos no "
        "lineales o mal modelados con la experiencia de un operador [[lee1]], [[precup]]. Su uso se extendió a la "
        "toma de decisiones en ambientes imprecisos [[bellman]], [[yager]] y al aprendizaje automático, donde "
        "aporta modelos interpretables y manejo de la incertidumbre [[hullermeier]]. La Tabla V resume los campos "
        "de aplicación.",
        ("tabla", "aplicaciones"),
        "Existen herramientas maduras para diseñar y simular sistemas difusos, desde entornos comerciales hasta "
        "bibliotecas libres (Tabla VI). Varias de ellas admiten el lenguaje FCL (Fuzzy Control Language) "
        "definido por el estándar IEC 61131-7 para controladores programables, lo que facilita llevar un diseño "
        "a la industria.",
        ("tabla", "herramientas"),
    ]),
    ("Ventajas y limitaciones", [
        ("sub", "A. Ventajas"),
        ("lista", [
            "Modela conceptos vagos e incertidumbre lingüística de forma natural [[zadeh75]].",
            "Incorpora el conocimiento de expertos en reglas legibles e interpretables [[mendel95]].",
            "No requiere un modelo matemático preciso del sistema y tolera datos imprecisos [[lee1]].",
            "Produce salidas suaves y continuas, y aproxima cualquier función continua [[wang92b]].",
            "Se implementa con pocos recursos de cómputo, incluso en microcontroladores [[precup]].",
        ]),
        ("sub", "B. Limitaciones"),
        ("lista", [
            "El diseño de funciones de pertenencia y reglas es en gran parte empírico y requiere ajuste [[wang92a]].",
            "El número de reglas crece de forma exponencial con el número de entradas (maldición de la "
            "dimensionalidad) [[mendel95]].",
            "La estabilidad de un controlador difuso es más difícil de demostrar que la de uno lineal [[lee2]].",
            "Al ajustar muchos parámetros con datos, el sistema puede perder la interpretabilidad que lo "
            "justificaba [[hullermeier]].",
            "Los resultados dependen de las decisiones de diseño: t-norma, implicación y método de "
            "defuzzificación (Tabla IV).",
        ]),
    ]),
    ("Conclusiones", [
        "La lógica difusa amplía la lógica clásica para razonar con grados de verdad y permite trasladar el "
        "conocimiento expresado en lenguaje natural a algoritmos de cálculo. Sus bases (conjuntos difusos, "
        "t-normas, variables lingüísticas y razonamiento aproximado) se integran en los sistemas de inferencia "
        "de Mamdani y de Takagi-Sugeno, que se diferencian en la forma del consecuente y en el compromiso entre "
        "interpretabilidad y eficiencia.",
        f"El ejemplo desarrollado muestra que tres reglas bastan para definir una superficie de decisión suave y "
        f"que el método de defuzzificación influye en el resultado: para las mismas entradas la propina varió "
        f"entre {es(min(D.values()))} % y {es(max(D.values()))} %. Las extensiones de tipo 2, intuicionistas y "
        "neurodifusas responden a las limitaciones del modelo original ante la incertidumbre en las propias "
        "funciones de pertenencia y ante el diseño manual de las reglas.",
        "Más de medio siglo después de su propuesta, la lógica difusa sigue vigente en el control, la toma de "
        "decisiones y la inteligencia artificial explicable, donde su principal aporte es combinar precisión "
        "numérica con reglas que una persona puede leer y validar.",
    ]),
]


# ------------------------------------------------------------------ figures
def save(fig, name):
    p = FIG / f"{name}.png"
    fig.savefig(p); plt.close(fig); return p


def dot_png(name, src):
    path = FIG / f"{name}.png"
    subprocess.run([DOT, "-Tpng", "-Gdpi=220", "-o", str(path)], input=src.encode(), check=True)
    return path


def style(ax, xlabel=None, ylabel="μ(x)"):
    ax.set_ylim(-0.03, 1.1)
    ax.spines[["top", "right"]].set_visible(False)
    if xlabel: ax.set_xlabel(xlabel, fontsize=7)
    if ylabel: ax.set_ylabel(ylabel, fontsize=7)
    ax.tick_params(labelsize=6.5)


def fig_timeline():
    events = [
        ("1920", "Łukasiewicz: lógica de tres valores"),
        ("1965", "Zadeh publica «Fuzzy sets»"),
        ("1970", "Bellman y Zadeh: decisión en ambiente difuso"),
        ("1973", "Zadeh: variables lingüísticas y reglas Si–Entonces"),
        ("1975", "Mamdani y Assilian: primer controlador difuso"),
        ("1978", "Teoría de la posibilidad; revista Fuzzy Sets and Systems"),
        ("1980", "Control difuso de un horno de cemento (Dinamarca)"),
        ("1985", "Modelo de Takagi-Sugeno"),
        ("1987", "Metro de Sendai con operación difusa (Japón)"),
        ("1993", "ANFIS; IEEE Transactions on Fuzzy Systems"),
        ("1996", "Computación con palabras"),
        ("1999", "Sistemas difusos de tipo 2"),
        ("2000", "Estándar IEC 61131-7 (lenguaje FCL)"),
        ("2010", "Conjuntos difusos vacilantes"),
    ]
    fig, ax = plt.subplots(figsize=(3.3, 4.0))
    ax.set_xlim(0, 10); ax.set_ylim(len(events) - 0.4, -0.6); ax.axis("off")
    ax.plot([1.55, 1.55], [-0.3, len(events) - 0.7], color=GREY, lw=1.2)
    for i, (y, t) in enumerate(events):
        key = y in ("1965", "1975")
        ax.scatter(1.55, i, s=38 if key else 22, color=ORANGE if key else BLUE, zorder=3)
        ax.text(1.15, i, y, ha="right", va="center", fontsize=8, weight="bold")
        ax.text(1.95, i, t, ha="left", va="center", fontsize=7.2, weight="bold" if key else "normal")
    fig.tight_layout(pad=0.2)
    return save(fig, "linea_tiempo")


def fig_clasico_difuso():
    h = np.linspace(1.4, 2.1, 701)
    fig, axes = plt.subplots(1, 2, figsize=(3.3, 1.6), sharey=True)
    axes[0].plot(h, (h >= 1.80).astype(float), color=BLUE, lw=1.4)
    axes[0].set_title("Conjunto clásico", fontsize=8)
    axes[1].plot(h, sigmf(h, 30, 1.72), color=ORANGE, lw=1.4)
    axes[1].set_title("Conjunto difuso", fontsize=8)
    for ax in axes:
        style(ax, "Estatura (m)", None)
    axes[0].set_ylabel("Pertenencia a «alta»", fontsize=7)
    v = ALTA_175
    axes[1].plot([1.75, 1.75, 1.4], [0, v, v], ls=":", color=GREY, lw=0.8)
    axes[1].annotate(f"1,75 m → {es(v)}", (1.75, v), (1.42, 0.85), fontsize=6.5,
                     arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6))
    fig.tight_layout(pad=0.3)
    return save(fig, "clasico_difuso")


def fig_elementos():
    x = np.linspace(0, 10, 1001)
    a, b, c, d = 2, 4, 6, 8.5
    mu = trapmf(x, a, b, c, d)
    fig, ax = plt.subplots(figsize=(3.1, 1.9))
    ax.plot(x, mu, color=BLUE, lw=1.4); ax.fill_between(x, mu, color=BLUE, alpha=0.08)
    alpha = 0.5
    xa, xb = a + alpha * (b - a), d - alpha * (d - c)
    ax.plot([xa, xb], [alpha, alpha], color=ORANGE, lw=1.2, ls="--")
    ax.text(xb + 0.15, alpha, "α = 0,5", fontsize=6.5, va="center", color=ORANGE)
    ax.annotate("", (xa, 0.32), (xb, 0.32), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.8))
    ax.text((xa + xb) / 2, 0.36, "Corte α", ha="center", fontsize=6.5, color=ORANGE)
    ax.annotate("", (b, 1.04), (c, 1.04), arrowprops=dict(arrowstyle="<->", color=GREEN, lw=0.8))
    ax.text((b + c) / 2, 1.07, "Núcleo", ha="center", fontsize=6.5, color=GREEN)
    ax.annotate("", (a, 0.08), (d, 0.08), arrowprops=dict(arrowstyle="<->", color=RED, lw=0.8))
    ax.text((a + d) / 2, 0.12, "Soporte", ha="center", fontsize=6.5, color=RED)
    ax.text(0.3, 1.0, "Altura = 1", fontsize=6.5, va="center", color=GREY)
    ax.axhline(1, color=GREY, lw=0.5, ls=":")
    style(ax, "x"); ax.set_ylim(-0.03, 1.18)
    fig.tight_layout(pad=0.3)
    return save(fig, "elementos")


def fig_funciones():
    x = np.linspace(0, 10, 1001)
    curves = [("Triangular", trimf(x, 2, 5, 8)), ("Trapezoidal", trapmf(x, 1, 3.5, 6.5, 9)),
              ("Gaussiana", gaussmf(x, 5, 1.5)), ("Campana generalizada", gbellmf(x, 2.5, 3, 5)),
              ("Sigmoide", sigmf(x, 2, 5)), ("Singleton", None)]
    fig, axes = plt.subplots(2, 3, figsize=(3.3, 2.2), sharex=True, sharey=True)
    for ax, (name, y) in zip(axes.flat, curves):
        if y is None:
            ax.vlines(5, 0, 1, color=BLUE, lw=1.4); ax.plot(5, 1, "o", color=BLUE, ms=3)
        else:
            ax.plot(x, y, color=BLUE, lw=1.3)
        ax.set_title(name, fontsize=7)
        style(ax, None, None)
    fig.tight_layout(pad=0.3, h_pad=0.6)
    return save(fig, "funciones")


def fig_operaciones():
    x = np.linspace(0, 10, 1001)
    A, B = trimf(x, 1, 4, 7), trimf(x, 3, 6.5, 10)
    fig, axes = plt.subplots(1, 3, figsize=(3.3, 1.45), sharey=True)
    titles = ("A ∩ B (mín)", "A ∪ B (máx)", "¬A (1 − μA)")
    results = (np.minimum(A, B), np.maximum(A, B), 1 - A)
    for i, (ax, t, r) in enumerate(zip(axes, titles, results)):
        ax.plot(x, A, color=BLUE, lw=0.8, ls="--", label="A")
        if i < 2: ax.plot(x, B, color=GREEN, lw=0.8, ls="--", label="B")
        ax.fill_between(x, r, color=ORANGE, alpha=0.35); ax.plot(x, r, color=ORANGE, lw=1.2)
        ax.set_title(t, fontsize=7); style(ax, None, None)
    axes[0].legend(fontsize=5.8, frameon=False, loc="upper right", handlelength=1.5)
    fig.tight_layout(pad=0.3)
    return save(fig, "operaciones")


def fig_linguistica():
    t = np.linspace(0, 40, 801)
    fria, templada, caliente = trapmf(t, 0, 0, 10, 18), trimf(t, 12, 20, 28), trapmf(t, 22, 30, 40, 40)
    fig, ax = plt.subplots(figsize=(3.3, 1.7))
    for y, lab, col in ((fria, "Fría", BLUE), (templada, "Templada", GREEN), (caliente, "Caliente", ORANGE)):
        ax.plot(t, y, color=col, lw=1.3, label=lab)
    ax.plot(t, caliente ** 2, color=RED, lw=1.0, ls="--", label="Muy caliente")
    ax.plot(t, np.sqrt(caliente), color=GREY, lw=1.0, ls=":", label="Algo caliente")
    style(ax, "Temperatura (°C)")
    ax.legend(fontsize=5.8, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.3))
    fig.tight_layout(pad=0.3)
    return save(fig, "linguistica")


def fig_arquitectura():
    return dot_png("arquitectura", f"""
digraph G {{
  rankdir=TB; nodesep=0.5; ranksep=0.25;
  node [shape=box, style="rounded,filled", fontname="{GVF}", fontsize=13, width=2.3, height=0.48];
  edge [arrowsize=0.8, color="#404040"];
  x [label="Entradas nítidas", shape=plaintext, style="", height=0.3];
  f [label="Fuzzificación", fillcolor="#DEEBF7"];
  i [label="Motor de inferencia", fillcolor="#FBE5D6"];
  d [label="Defuzzificación", fillcolor="#DEEBF7"];
  y [label="Salida nítida", shape=plaintext, style="", height=0.3];
  k [label="Base de conocimiento\\n• Funciones de pertenencia\\n• Reglas Si–Entonces",
     fillcolor="#E2F0D9", width=2.2, height=1.0];
  x -> f -> i -> d -> y;
  k -> f [style=dashed]; k -> i [style=dashed]; k -> d [style=dashed];
  {{ rank=same; i; k; }}
}}""")


def fig_inferencia():
    xs, zs = XS, Z
    rules = [("pobre", "rancia", "baja"), ("bueno", None, "media"), ("excelente", "deliciosa", "alta")]
    fig, axes = plt.subplots(4, 3, figsize=(3.3, 3.5), sharey=True)
    for r, (s, c, p) in enumerate(rules):
        a0, a1, a2 = axes[r]
        ms = trimf(xs, *SERV[s]); a0.plot(xs, ms, color=BLUE, lw=1)
        a0.fill_between(xs, np.minimum(ms, MS[s]), color=BLUE, alpha=0.35)
        a0.axvline(S_IN, color=RED, lw=0.7)
        a0.text(0.2, 0.93, f"{s}\n{es(MS[s])}", fontsize=5.4, va="top")
        if c:
            mc = trapmf(xs, *COMIDA[c]); a1.plot(xs, mc, color=GREEN, lw=1)
            a1.fill_between(xs, np.minimum(mc, MC[c]), color=GREEN, alpha=0.35)
            a1.axvline(C_IN, color=RED, lw=0.7)
            a1.text(0.2, 0.93, f"{c}\n{es(MC[c])}", fontsize=5.4, va="top")
        else:
            a1.axis("off")
        mp = trimf(zs, *PROP[p]); a2.plot(zs, mp, color=GREY, lw=0.8, ls="--")
        a2.fill_between(zs, np.minimum(mp, W[p]), color=ORANGE, alpha=0.5)
        a2.text(0.5, 0.93, f"{p}\nw = {es(W[p])}", fontsize=5.4, va="top")
        a0.set_ylabel(f"R{r + 1}", fontsize=7, rotation=0, labelpad=8)
        for ax in (a0, a1, a2): style(ax, None, None); ax.tick_params(labelsize=5.5)
    axes[3][0].axis("off"); axes[3][1].axis("off")
    ag = axes[3][2]
    ag.fill_between(zs, AGG, color=ORANGE, alpha=0.6); ag.plot(zs, AGG, color=ORANGE, lw=0.8)
    ag.axvline(D["centroide"], color=RED, lw=1)
    ag.text(D["centroide"] - 0.6, 1.0, f"z* = {es(D['centroide'])}", fontsize=5.6, ha="right", va="top", color=RED)
    style(ag, "Propina (%)", None); ag.tick_params(labelsize=5.5)
    axes[0][0].set_title(f"Servicio = {es(S_IN, 1)}", fontsize=6.5)
    axes[0][1].set_title(f"Comida = {es(C_IN, 1)}", fontsize=6.5)
    axes[0][2].set_title("Propina", fontsize=6.5)
    axes[3][0].text(0.5, 0.5, "Agregación (máx)\ny centroide  →", ha="center", va="center", fontsize=6.5,
                    transform=axes[3][0].transAxes)
    fig.tight_layout(pad=0.25, h_pad=0.35, w_pad=0.3)
    return save(fig, "inferencia")


def fig_defuzzificacion():
    fig, ax = plt.subplots(figsize=(3.3, 1.75))
    ax.fill_between(Z, AGG, color=ORANGE, alpha=0.35); ax.plot(Z, AGG, color=ORANGE, lw=1)
    marks = [("centroide", "Centroide", RED, "-"), ("bisector", "Bisector", BLUE, "--"),
             ("som", "SOM", GREEN, ":"), ("mom", "MOM", "k", "-."), ("lom", "LOM", GREY, ":")]
    for k, lab, col, ls in marks:
        ax.axvline(D[k], color=col, lw=1, ls=ls, label=f"{lab} = {es(D[k])}")
    style(ax, "Propina (%)")
    ax.legend(fontsize=5.6, frameon=False, loc="upper left", handlelength=1.8)
    fig.tight_layout(pad=0.3)
    return save(fig, "defuzzificacion")


def fig_superficie():
    g = np.linspace(0, 10, 41)
    S, C = np.meshgrid(g, g)
    out = np.vectorize(lambda s, c: defuzz(aggregate(fire(s, c)[2]))["centroide"])(S, C)
    fig = plt.figure(figsize=(3.2, 2.5))
    ax = fig.add_subplot(projection="3d")
    ax.plot_surface(S, C, out, cmap="viridis", linewidth=0, antialiased=True)
    ax.set_xlabel("Servicio", fontsize=7, labelpad=-2); ax.set_ylabel("Comida", fontsize=7, labelpad=-2)
    ax.set_zlabel("Propina (%)", fontsize=7, labelpad=-3)
    ax.tick_params(labelsize=5.5, pad=-1); ax.view_init(elev=25, azim=-130)
    fig.subplots_adjust(left=0, right=0.95, bottom=0.02, top=1)
    return save(fig, "superficie")


def fig_tipo2():
    x = np.linspace(0, 10, 1001)
    upper, lower = gaussmf(x, 5, 1.9), 0.75 * gaussmf(x, 5, 1.1)
    fig, ax = plt.subplots(figsize=(3.2, 1.7))
    ax.fill_between(x, lower, upper, color=BLUE, alpha=0.25, label="Huella de incertidumbre (FOU)")
    ax.plot(x, upper, color=BLUE, lw=1.2, label="Función superior")
    ax.plot(x, lower, color=ORANGE, lw=1.2, label="Función inferior")
    xp = 3.4
    lo, up = float(0.75 * gaussmf(xp, 5, 1.1)), float(gaussmf(xp, 5, 1.9))
    ax.plot([xp, xp], [lo, up], color=RED, lw=1.6)
    ax.annotate(f"μ(x) ∈ [{es(lo)}; {es(up)}]", (xp, (lo + up) / 2), (5.9, 0.9), fontsize=6.2,
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.7))
    style(ax, "x")
    ax.legend(fontsize=5.6, frameon=False, loc="upper left")
    fig.tight_layout(pad=0.3)
    return save(fig, "tipo2")


def fig_anfis():
    return dot_png("anfis", f"""
digraph G {{
  rankdir=LR; nodesep=0.18; ranksep=0.42; splines=line;
  node [fontname="{GVF}", fontsize=14, width=0.65, height=0.45, fixedsize=true];
  edge [arrowsize=0.5, color="#606060"];
  x [label="x", shape=plaintext]; y [label="y", shape=plaintext];
  A1 [label="A1", shape=box, style="filled", fillcolor="#DEEBF7"];
  A2 [label="A2", shape=box, style="filled", fillcolor="#DEEBF7"];
  B1 [label="B1", shape=box, style="filled", fillcolor="#DEEBF7"];
  B2 [label="B2", shape=box, style="filled", fillcolor="#DEEBF7"];
  P1 [label="Π", shape=circle]; P2 [label="Π", shape=circle];
  N1 [label="N", shape=circle]; N2 [label="N", shape=circle];
  R1 [label="w̄1·f1", shape=box, style="filled", fillcolor="#FBE5D6", width=0.75];
  R2 [label="w̄2·f2", shape=box, style="filled", fillcolor="#FBE5D6", width=0.75];
  S [label="Σ", shape=circle]; z [label="z", shape=plaintext];
  x -> A1; x -> A2; y -> B1; y -> B2;
  A1 -> P1; B1 -> P1; A2 -> P2; B2 -> P2;
  P1 -> N1; P1 -> N2; P2 -> N1; P2 -> N2;
  N1 -> R1; N2 -> R2; R1 -> S; R2 -> S; S -> z;
  l1 [label="Capa 1\\nPertenencia", shape=plaintext, fontsize=12, width=1.15];
  l2 [label="Capa 2\\nActivación", shape=plaintext, fontsize=12, width=1.15];
  l3 [label="Capa 3\\nNormalización", shape=plaintext, fontsize=12, width=1.15];
  l4 [label="Capa 4\\nConsecuente", shape=plaintext, fontsize=12, width=1.15];
  l5 [label="Capa 5\\nSalida", shape=plaintext, fontsize=12, width=1.15];
  {{ rank=same; A1; A2; B1; B2; l1; }} {{ rank=same; P1; P2; l2; }} {{ rank=same; N1; N2; l3; }}
  {{ rank=same; R1; R2; l4; }} {{ rank=same; S; l5; }}
  A1 -> A2 -> B1 -> B2 -> l1 [style=invis]; P1 -> P2 -> l2 [style=invis];
  N1 -> N2 -> l3 [style=invis]; R1 -> R2 -> l4 [style=invis]; S -> l5 [style=invis];
}}""")


# ------------------------------------------------------------------ citations
def citation_order():
    order = []

    def scan(t):
        for k in re.findall(r"\[\[(\w+)\]\]", t):
            if k not in REFS:
                raise KeyError(f"unknown reference {k}")
            if k not in order:
                order.append(k)

    for _, blocks in SECCIONES:
        for b in blocks:
            if isinstance(b, str):
                scan(b)
            elif b[0] == "lista":
                for it in b[1]: scan(it)
            elif b[0] == "fig":
                scan(b[2])
            elif b[0] == "tabla":
                scan(TABLAS[b[1]][4])
    missing = set(REFS) - set(order)
    if missing:
        raise ValueError(f"references never cited: {missing}")
    return order


ORDER = citation_order()
NUM = {k: i + 1 for i, k in enumerate(ORDER)}


def cite(t):
    return re.sub(r"\[\[(\w+)\]\]", lambda m: f"[{NUM[m.group(1)]}]", t)


# ------------------------------------------------------------------ docx helpers
def set_font(run, size=None, bold=None, italic=None, small_caps=None, font=FONT):
    run.font.name = font
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font)
    if size: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    if small_caps is not None: run.font.small_caps = small_caps


def para(doc, text="", size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=None, before=0, after=0, keep=False, **fmt):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), 1.0
    if indent is not None: pf.first_line_indent = Inches(indent)
    if keep: pf.keep_with_next = True
    if text: set_font(p.add_run(text), size, **fmt)
    return p


def rich(p, text, size):
    """Add text where *...* is italic (journal and book titles)."""
    for i, chunk in enumerate(re.split(r"\*", text)):
        if chunk: set_font(p.add_run(chunk), size, italic=(i % 2 == 1))


def hyperlink(p, url, text, size):
    r_id = p.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), r_id)
    run = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    f = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): f.set(qn(a), FONT)
    rpr.append(f)
    for tag, val in (("w:color", "1F4E99"), ("w:u", "single"), ("w:sz", str(int(size * 2)))):
        e = OxmlElement(tag); e.set(qn("w:val"), val); rpr.append(e)
    t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve")
    run.append(rpr); run.append(t); h.append(run); p._p.append(h)


def page_setup(section):
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.orientation = WD_ORIENT.PORTRAIT
    section.top_margin, section.bottom_margin = Inches(0.75), Inches(1.0)
    section.left_margin = section.right_margin = Inches(0.625)


def set_columns(section, num, space=0.25):
    cols = section._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols"); section._sectPr.append(cols)
    cols.set(qn("w:num"), str(num)); cols.set(qn("w:space"), str(int(space * 1440)))


def page_number_footer(section):
    p = section.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(); set_font(run, 8)
    for kind, text in (("begin", None), (None, "PAGE"), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind); run._r.append(e)
        elif text == "PAGE":
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = " PAGE "; run._r.append(e)
        else:
            e = OxmlElement("w:t"); e.text = text; run._r.append(e)


def shade(el_pr, fill):
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    el_pr.append(shd)


def add_table(doc, header, rows, widths, size=7):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = OxmlElement("w:tblHeader"); hdr.set(qn("w:val"), "true"); t.rows[0]._tr.get_or_add_trPr().append(hdr)
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; shade(c._tc.get_or_add_tcPr(), "D9E2F3")
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_font(p.add_run(h), size, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 or not re.match(r"^[\d.,]+$", str(v)) else WD_ALIGN_PARAGRAPH.CENTER
            set_font(p.add_run(str(v)), size)
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(layout)
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    for i, w in enumerate(widths): t.columns[i].width = Inches(w)
    return t


# ------------------------------------------------------------------ build
def build():
    FIG.mkdir(exist_ok=True)
    figs = {"linea_tiempo": fig_timeline(), "clasico_difuso": fig_clasico_difuso(), "elementos": fig_elementos(),
            "funciones": fig_funciones(), "operaciones": fig_operaciones(), "linguistica": fig_linguistica(),
            "arquitectura": fig_arquitectura(), "inferencia": fig_inferencia(),
            "defuzzificacion": fig_defuzzificacion(), "superficie": fig_superficie(), "tipo2": fig_tipo2(),
            "anfis": fig_anfis()}

    doc = Document()
    st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    doc.core_properties.title = TITULO
    doc.core_properties.author = "; ".join(a[0] for a in AUTORES)
    doc.core_properties.language = "es-CO"
    s0 = doc.sections[0]; page_setup(s0); page_number_footer(s0)

    para(doc, TITULO, 22, WD_ALIGN_PARAGRAPH.CENTER, after=12)
    for name, cc, mail in AUTORES:
        p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(p.add_run(name), 11); set_font(p.add_run(f"  ·  C.C. {cc}"), 9)
        p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=3); hyperlink(p, "mailto:" + mail, mail, 9)
    para(doc, after=2)
    for line in AFILIACION:
        para(doc, line, 10, WD_ALIGN_PARAGRAPH.CENTER, italic=True)
    para(doc, after=8)

    body = doc.add_section(WD_SECTION.CONTINUOUS); page_setup(body); set_columns(body, 2)

    def labeled(label, text):
        p = para(doc, after=5)
        set_font(p.add_run(label), 9, bold=True, italic=True); set_font(p.add_run(text), 9, bold=True)

    labeled("Resumen—", RESUMEN)
    labeled("Palabras clave—", PALABRAS)
    labeled("Abstract—", ABSTRACT)
    labeled("Index Terms—", INDEX_TERMS)

    fig_n = tab_n = 0
    for si, (title, blocks) in enumerate(SECCIONES):
        para(doc, f"{ROMAN[si]}. {title}", 10, WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, keep=True, small_caps=True)
        for b in blocks:
            if isinstance(b, str):
                para(doc, cite(b), 10, indent=0.15, after=2)
            elif b[0] == "sub":
                para(doc, b[1], 10, WD_ALIGN_PARAGRAPH.LEFT, before=4, after=2, keep=True, italic=True)
            elif b[0] == "lista":
                for it in b[1]:
                    p = para(doc, after=2)
                    p.paragraph_format.left_indent = Inches(0.2); p.paragraph_format.first_line_indent = Inches(-0.13)
                    set_font(p.add_run("•  " + cite(it)), 10)
            elif b[0] == "ecuacion":
                p = para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, before=3, after=3)
                p.paragraph_format.tab_stops.add_tab_stop(Inches(1.6), 1)  # center
                p.paragraph_format.tab_stops.add_tab_stop(Inches(3.3), 2)  # right
                set_font(p.add_run("\t" + b[1]), 9.5, italic=True); set_font(p.add_run(f"\t({b[2]})"), 10)
            elif b[0] == "fig":
                fig_n += 1
                p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, keep=True)
                p.add_run().add_picture(str(figs[b[1]]), width=Inches(b[3]))
                para(doc, cite(f"Fig. {fig_n}. {b[2]}"), 8, WD_ALIGN_PARAGRAPH.CENTER, before=2, after=8)
            elif b[0] == "tabla":
                tab_n += 1
                title_t, header, rows, widths, note = TABLAS[b[1]]
                para(doc, f"Tabla {ROMAN[tab_n - 1]}", 8, WD_ALIGN_PARAGRAPH.CENTER, before=6, keep=True, small_caps=True)
                para(doc, title_t, 8, WD_ALIGN_PARAGRAPH.CENTER, after=3, keep=True, small_caps=True)
                add_table(doc, header, rows, widths)
                para(doc, cite(note), 7, WD_ALIGN_PARAGRAPH.LEFT, before=2, after=8)

    para(doc, "Referencias", 10, WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, keep=True, small_caps=True)
    for k in ORDER:
        p = para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, after=1)
        p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.3)
        set_font(p.add_run(f"[{NUM[k]}]\t"), 8)
        text = REFS[k]
        m = re.search(r"doi: (\S+)\.$", text)
        if not m:
            raise ValueError(f"reference without DOI: {k}")
        rich(p, text[: m.start()] + "doi: ", 8); hyperlink(p, "https://doi.org/" + m.group(1), m.group(1), 8)
        set_font(p.add_run("."), 8)
    doc.save(OUT)
    print(f"{OUT.name}: {len(SECCIONES)} secciones, {fig_n} figuras, {tab_n} tablas, {len(ORDER)} referencias")
    print("Ejemplo:", {k: round(v, 3) for k, v in W.items()}, {k: round(v, 3) for k, v in D.items()},
          "sugeno", round(TS, 3))


if __name__ == "__main__":
    build()
