"""Build the submission package for Entre Ciencia e Ingeniería for the two BioCafe articles.

Usage: python generar_paquete_revista.py <repository root>
Writes articulo/revision/ (systematic review) and articulo/proyecto/ (project article), six files each:
  1_Articulo_*.docx, 2_Carta_de_Originalidad.docx, 3_Declaratoria_Contribuciones_Autores.docx,
  4_Ficha_del_Autor.docx, 5_Ficha_del_Proyecto.docx, 6_CheckList_Recomendaciones_Editoriales_verificado.docx

The journal-format article reuses the paragraph formats of articulo/1_Articulo_Revision_Sistematica_BioCafe.docx
(built earlier on the journal template) and takes its text from the generators in nueva_actividad/solucion/herramientas.
The forms start from the filled copies in articulo/ (4_Ficha_del_Autor (1).docx holds the data the authors typed).
"""
import copy, json, re, shutil, sys, zipfile
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches

REPO = Path(sys.argv[1])
ART = REPO / "articulo"
SOL = REPO / "nueva_actividad" / "solucion"
sys.path.insert(0, str(SOL / "herramientas"))
BASE_ARTICLE = ART / "1_Articulo_Revision_Sistematica_BioCafe.docx"

# ---------------------------------------------------------------- shared data
AUTHORS = ["Heyley Yuriani Parada Parada", "Lisbeth Gissel Cordero Tovar"]
GROUP = "Semillero de Investigación CICOM (Ciencias Computacionales)"
PROJECT = "Sistema de detección temprana de plagas y enfermedades en cultivos de café"
# Verified on 2026-12-01: ORCID 0009-0003-2830-0865 and CvLAC cod_rh=0002536775 both belong to Lisbeth Gissel Cordero Tovar.
ORCID = {"Lisbeth Gissel Cordero Tovar": "https://orcid.org/0009-0003-2830-0865",
         # Given by the user on 2026-12-01 and verified on pub.orcid.org and CvLAC.
         "Heyley Yuriani Parada Parada": "https://orcid.org/0009-0004-1910-3074"}
CVLAC = {"Lisbeth Gissel Cordero Tovar": "https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0002536775",
         "Heyley Yuriani Parada Parada": "https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0002554379"}
PENDING = "POR COMPLETAR"
REPRESENTATIVE = "Lisbeth Gissel Cordero Tovar · C.C. 1.093.293.375"  # submits the package (user, 2026-12-01)
# ID photos for the biographies, 4:5, named after the author ("heyley_yurani_parada_parada.jpg").
# A missing photo keeps the template's yellow "[Insertar foto tipo documento]" placeholder.
PHOTOS = ART / "herramientas" / "fotos"
SIGNATURE = PHOTOS / "firma_lisbeth_gissel_cordero_tovar.png"  # signature of the representative for the letter
SPECIES = ["Hemileia vastatrix", "Leucoptera coffeella", "Oligonychus ilicis", "Coffea arabica", "Coffea canephora"]

# Articles of earlier issues of Entre Ciencia e Ingeniería (Crossref, verified 2026-12-01).
JOURNAL_REFS = {
    "jimenez2026": [("A. Jiménez Coronado, H. G. Hernández Palma, and D. A. Mendoza Casseres, “Inteligencia artificial y "
                     "eficiencia en los costos de producción agrícola: un estudio bibliométrico,” ", False),
                    ("Entre Ciencia e Ingeniería", True),
                    (", vol. 20, no. 39, pp. 41–49, 2026, doi: 10.31908/19098367.3299.", False)],
    "paez2020": [("A. Páez Chanagá, A. B. Ramirez Silva, and I. J. Sánchez Galvis, “Computational strategies for "
                  "implementation of 2D elastic wave modeling in GPU,” ", False), ("Entre Ciencia e Ingeniería", True),
                 (", vol. 14, no. 28, pp. 52–58, 2020, doi: 10.31908/19098367.2016.", False)],
    "ruiz2019": [("D. Ruiz Hidalgo, B. Bacca Cortés, and E. Caicedo Bravo, “A tool for analysis of spectral indices for "
                  "remote sensing of vegetation and crops using hyperspectral images,” ", False),
                 ("Entre Ciencia e Ingeniería", True), (", vol. 13, no. 26, pp. 51–58, 2019, doi: 10.31908/19098367.1161.", False)],
    "claude2026": [("Anthropic, “Claude Code,” asistente de inteligencia artificial generativa basado en el modelo Claude, "
                    "2026. [En línea]. Disponible en: https://claude.com/claude-code", False)],
}

BIO = ("Estudiante del programa de Ingeniería de Sistemas de la Facultad de Ingenierías y Arquitectura de la Universidad de "
       "Pamplona, Villa del Rosario, Norte de Santander, Colombia, e integrante del " + GROUP + ". Es coautora de BioCafe, "
       "una aplicación Android que clasifica afectaciones foliares del café con una red neuronal convolucional ejecutada en "
       "el teléfono, desarrollada en el curso Fundamentos de Computación Paralela y Distribuida. Sus áreas de interés son "
       "los sistemas inteligentes, la visión por computador, el aprendizaje profundo aplicado a la agricultura y la "
       "computación paralela y distribuida.")

ACK = ("Este artículo es un producto académico del proyecto «" + PROJECT + "», desarrollado en el curso Fundamentos de "
       "Computación Paralela y Distribuida del programa de Ingeniería de Sistemas de la Universidad de Pamplona, período "
       "2026-2. No contó con financiamiento externo. Las autoras agradecen a los creadores de los conjuntos de datos públicos "
       "usados por el prototipo por publicarlos con licencia abierta.")

# ---------------------------------------------------------------- article contents
def review_content():
    sys.argv = ["x", str(SOL)]
    import generar_documentos as G
    C = G.C
    def ref_runs(k):
        a, journal, tail = G.ieee_parts(G.BY_KEY[k])
        return [(a, False), (journal, True), (tail + G.BY_KEY[k]["doi"] + ".", False)]
    refs = {k: ref_runs(k) for k in G.BY_KEY}
    tables = {
        "constructos": dict(titulo="Constructos de la revisión y artículos incluidos",
                            encabezado=["ID", "Constructo", "Área", "Referencias"],
                            filas=[(c["id"], c["nombre"],
                                    {"Dominio del proyecto": "Dom.", "Sistemas Inteligentes": "SI",
                                     "Computación Paralela y Distribuida": "PyD"}.get(c["area"], "SI + PyD"),
                                    "; ".join(f"[@{k}]" for k, r in G.BY_KEY.items() if r["constructo"] == c["id"]))
                                   for c in G.CONS],
                            anchos=[0.3, 1.75, 0.5, 0.85],
                            nota="Dom.: dominio del proyecto. SI: Sistemas Inteligentes. PyD: Computación Paralela y Distribuida."),
        "hallazgos": dict(titulo="Hallazgos cuantitativos relevantes para BioCafe", encabezado=["Ref.", "Hallazgo reportado en el resumen"],
                          filas=[(f"[@{k}]", txt) for k, txt in G.HALLAZGOS], anchos=[0.45, 2.95], nota=""),
    }
    # The figure inside Articulo_IEEE_Revision_BioCafe.docx (32 articles); figuras/flujo_seleccion.png now holds a later
    # version of the flow (Scopus, 78 articles) that does not match this text.
    flow = ART / "herramientas" / "flujo_seleccion_revision_32.png"
    with zipfile.ZipFile(SOL / "Articulo_IEEE_Revision_BioCafe.docx") as z:
        flow.write_bytes(z.read("word/media/image1.png"))
    figures = {"flujo": (flow, 3.2, "Flujo de identificación y selección de los estudios.")}
    sections = copy.deepcopy(C.SECCIONES)
    # Citations to earlier issues of the journal, outside the 32 reviewed articles.
    insert_after(sections, "Introducción", 1,
                 "Fuera del corpus de esta revisión, Jiménez Coronado et al. analizaron en esta misma revista la producción "
                 "científica sobre inteligencia artificial y eficiencia en los costos de producción agrícola indexada en Scopus "
                 "entre 2015 y 2026 [@jimenez2026], lo que muestra el interés creciente por estas técnicas en el agro.")
    insert_after_sub(sections, "C. Detección temprana (C2)",
                     "En la misma línea, Ruiz Hidalgo et al. presentaron una herramienta que procesa imágenes hiperespectrales "
                     "y calcula índices espectrales para la teledetección de vegetación y cultivos [@ruiz2019].")
    insert_after_sub(sections, "G. Entrenamiento con GPU y computación paralela (C6)",
                     "Fuera del dominio agrícola, Páez Chanagá et al. mostraron que una implementación en GPU bien organizada "
                     "mejora hasta en 88,4 % el tiempo de ejecución y usa 13,3 veces menos memoria que la alternativa "
                     "[@paez2020], un ejemplo de cuánto influye la organización del cómputo paralelo en el costo.")
    return dict(
        carpeta="revision", archivo="1_Articulo_Revision_Sistematica_BioCafe.docx",
        titulo=C.TITULO, title_en=C.TITLE_EN, tipo="revision",
        resumen=("Este artículo presenta una revisión sistemática descriptiva de la literatura relacionada con el proyecto "
                 "«" + PROJECT + "», cuyo prototipo, BioCafe, clasifica hojas de café en el teléfono. Con ocho "
                 "constructos que abarcan el problema agrícola, los sistemas inteligentes y la computación paralela y "
                 "distribuida, se ejecutaron cadenas de búsqueda en Crossref en octubre de 2026, limitadas a artículos de "
                 "revista desde 2022. Se incluyeron 32 artículos con DOI verificado. Las redes neuronales "
                 "convolucionales clasifican enfermedades de la hoja de café con exactitudes de 90,84 % a 99,95 % en "
                 "conjuntos controlados, pero pierden desempeño con imágenes de campo; las imágenes multiespectrales detectan "
                 "la roya antes de los síntomas, y los modelos ligeros funcionan sin conexión en teléfonos. Se concluye que "
                 "las decisiones de BioCafe coinciden con la literatura y que su principal vacío es la validación con fotos "
                 "de fincas colombianas."),
        abstract=("This paper presents a descriptive systematic review of the literature related to the project \"Early "
                  "detection system for pests and diseases in coffee crops\", whose prototype, BioCafe, classifies leaf photos "
                  "on the phone. Based on eight constructs covering the agricultural problem, intelligent systems and parallel "
                  "and distributed computing, search strings were run on Crossref in October 2026, limited to journal articles "
                  "published since 2022. Thirty-two articles with a verified DOI were included. Convolutional neural networks "
                  "classify coffee leaf diseases with accuracies from 90.84 % to 99.95 % on controlled datasets but lose "
                  "performance on field images; multispectral images detect rust before symptoms appear, and lightweight models "
                  "run offline on phones. The decisions of BioCafe agree with the literature, and its main gap is the lack of "
                  "validation with photos from Colombian farms."),
        palabras=("aprendizaje por transferencia, computación en el borde, detección temprana, entrenamiento distribuido, "
                  "minador del café, redes neuronales convolucionales, roya del café, sistemas inteligentes"),
        keywords=("coffee leaf miner, coffee leaf rust, convolutional neural networks, distributed training, early detection, "
                  "edge computing, intelligent systems, transfer learning"),
        secciones=sections, tablas=tables, figuras=figures, refs=refs,
        # Complete AI-use declaration approved by the authors on 2026-12-01 (Claude Code was the only AI used).
        ia_uso=("se usó para ejecutar y verificar las búsquedas en Crossref (sección II), para organizar los datos "
                "extraídos de los resúmenes, para redactar el borrador del manuscrito a partir de los artículos "
                "seleccionados y de la documentación del proyecto elaborada por las autoras, para generar la figura, para "
                "traducir el Resumen al Abstract y para adaptar el manuscrito a la plantilla de la revista"),
    )

def project_content():
    sys.argv = ["x", str(SOL), str(REPO)]
    import generar_articulo_proyecto as G
    C = G.C
    def ref_runs(k):
        runs, (url, text) = G.ieee_runs(G.REFS[k])
        return runs + [(text + ".", False)]
    refs = {k: ref_runs(k) for k in G.REFS}
    tables = {k: dict(titulo=t["titulo"], encabezado=t["encabezado"], filas=t["filas"], anchos=t["anchos"], nota=t["nota"])
              for k, t in C.TABLAS.items()}
    figs = G.build_figures()
    figures = {k: (figs[k], G.FIG_WIDTH[k], C.FIGURAS[k]) for k in C.FIGURAS}
    sections = copy.deepcopy(C.SECCIONES)
    insert_after(sections, "Introducción", 0,
                 "El interés por estas técnicas crece: en esta misma revista, Jiménez Coronado et al. analizaron la producción "
                 "científica sobre inteligencia artificial y eficiencia en los costos de producción agrícola indexada en Scopus "
                 "entre 2015 y 2026 [@jimenez2026].")
    insert_after_sub(sections, "H. Computación paralela en el sistema",
                     "La organización del cómputo en la GPU pesa tanto como el hardware: en esta revista, Páez Chanagá et al. "
                     "reportaron que una implementación en GPU mejor organizada reduce hasta en 88,4 % el tiempo de ejecución "
                     "y usa 13,3 veces menos memoria [@paez2020].")
    return dict(
        carpeta="proyecto", archivo="1_Articulo_Investigacion_BioCafe.docx",
        titulo=C.TITULO, title_en=C.TITLE_EN, tipo="investigacion",
        resumen=("Este artículo presenta BioCafe, el prototipo del proyecto «" + PROJECT + "»: una aplicación Android que "
                 "clasifica la foto de una hoja de café en arañita roja, minador, roya o sana, sin conexión a internet. Se "
                 "ajustó una EfficientNet-B0 preentrenada con 3736 imágenes de tres conjuntos públicos, deduplicadas y "
                 "repartidas sin fuga entre particiones, y se entrenó en una GPU Tesla T4. La arquitectura y el umbral de "
                 "confianza se eligieron con una fuente no vista, y el modelo congelado se evaluó una sola vez en un conjunto "
                 "independiente de Kenia. La exactitud fue de 0,9388 en el test interno y de 0,8125 en el conjunto "
                 "independiente. En un teléfono de gama media, la inferencia tarda 48 ms y reproduce los resultados de "
                 "Python. La principal limitación es la falta de validación con fotos de fincas colombianas."),
        abstract=("This paper presents BioCafe, the prototype of the project \"Early detection system for pests and diseases "
                  "in coffee crops\": an Android application that classifies a photo of a coffee leaf as red spider mite, leaf "
                  "miner, rust or healthy, without an internet connection. A pretrained EfficientNet-B0 was fine-tuned on 3736 "
                  "images from three public datasets, deduplicated and split without leakage, and trained on a Tesla T4 GPU. "
                  "The architecture and the confidence threshold were chosen on an unseen source, and the frozen model was "
                  "evaluated once on an independent dataset from Kenya. Accuracy was 0.9388 on the internal test set and 0.8125 "
                  "on the independent dataset. On a mid-range phone, inference takes 48 ms and reproduces the results computed "
                  "in Python. The main limitation is the lack of validation with photos from Colombian farms."),
        palabras=("aprendizaje por transferencia, aprendizaje profundo, café, computación paralela, EfficientNet, inferencia "
                  "en el dispositivo, minador, roya"),
        keywords=("coffee, coffee leaf rust, deep learning, EfficientNet, leaf miner, on-device inference, parallel computing, "
                  "transfer learning"),
        secciones=sections, tablas=tables, figuras=figures, refs=refs,
        # Complete AI-use declaration approved by the authors on 2026-12-01 (Claude Code was the only AI used,
        # also for programming the prototype).
        ia_uso=("se usó como asistente de programación en el desarrollo del prototipo (canalización de datos en Python y "
                "aplicación en Kotlin), para redactar el borrador del manuscrito a partir del código, los resultados y la "
                "documentación del proyecto elaborados por las autoras, para buscar y verificar las referencias, para "
                "generar las figuras, para traducir el Resumen al Abstract y para adaptar el manuscrito a la plantilla de "
                "la revista"),
    )

def insert_after(sections, title, index, text):
    for t, blocks in sections:
        if t == title:
            blocks.insert(index + 1, text); return
    raise KeyError(title)

def insert_after_sub(sections, sub, text):
    for _, blocks in sections:
        for i, b in enumerate(blocks):
            if isinstance(b, tuple) and b[0] == "sub" and b[1] == sub:
                j = i + 1
                while j < len(blocks) and isinstance(blocks[j], str): j += 1
                blocks.insert(j, text); return
    raise KeyError(sub)

# ---------------------------------------------------------------- citation numbering
CITE = re.compile(r"\[(@[^\]]+)\]")

def all_texts(c):
    for _, blocks in c["secciones"]:
        for b in blocks:
            if isinstance(b, str): yield b
            elif b[0] == "tabla":
                t = c["tablas"][b[1]]
                for row in t["filas"]:
                    for v in row: yield str(v)
                yield t["nota"]
    yield "[@claude2026]"  # cited in the acknowledgements

def number(c):
    order = []
    for text in all_texts(c):
        for group in CITE.findall(text):
            for k in re.findall(r"@([\w-]+)", group):
                if k not in order: order.append(k)
    refs = dict(c["refs"]); refs.update(JOURNAL_REFS)
    used = [k for k in order]
    missing = set(c["refs"]) - set(used)
    unknown = set(used) - set(refs)
    assert not missing and not unknown, (missing, unknown)
    return {k: i + 1 for i, k in enumerate(order)}, refs

def cite(text, num):
    def rep(m):
        nums = sorted(num[k] for k in re.findall(r"@([\w-]+)", m.group(1)))
        return "[" + "], [".join(map(str, nums)) + "]"
    return CITE.sub(rep, text)

# ---------------------------------------------------------------- docx helpers
def set_runs(p_el, parts, rpr_from):
    """Replace every run of paragraph element p_el by runs built from (text, italic) parts, copying rpr_from."""
    for r in p_el.findall(qn("w:r")) + p_el.findall(qn("w:hyperlink")): p_el.remove(r)
    for text, italic in parts:
        r = OxmlElement("w:r")
        if rpr_from is not None:
            rpr = copy.deepcopy(rpr_from)
            for i in rpr.findall(qn("w:i")): rpr.remove(i)
            if italic: rpr.insert(0, OxmlElement("w:i"))
            r.append(rpr)
        t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
        p_el.append(r)

def italic_parts(text):
    pattern = "(" + "|".join(map(re.escape, SPECIES)) + ")"
    return [(s, s in SPECIES) for s in re.split(pattern, text) if s]

def first_rpr(p_el):
    r = p_el.find(qn("w:r"))
    return None if r is None else r.find(qn("w:rPr"))

class Protos:
    def __init__(self, doc):
        P = doc.paragraphs
        find = lambda pred: next(p._p for p in P if pred(p))
        self.title = P[3]._p; self.title_en = P[5]._p
        self.resumen = find(lambda p: p.text.strip().startswith("Resumen"))
        self.palabras = find(lambda p: p.text.strip().startswith("Palabras clave"))
        self.abstract = find(lambda p: p.text.strip().startswith("Abstract"))
        self.keywords = find(lambda p: p.text.strip().startswith("Keywords"))
        self.heading = copy.deepcopy(find(lambda p: p.text == "Introducción"))
        idx = next(i for i, p in enumerate(P) if p.text == "Introducción")
        self.dropcap = copy.deepcopy(P[idx + 1]._p); self.first = copy.deepcopy(P[idx + 2]._p); self.text = copy.deepcopy(P[idx + 3]._p)
        self.sub = copy.deepcopy(find(lambda p: p.text == "A. Tipo de revisión"))
        tt = [p._p for p in P if p.style.name == "Table Title"]
        self.table_label, self.table_title = copy.deepcopy(tt[0]), copy.deepcopy(tt[1])
        self.caption = copy.deepcopy(find(lambda p: p.text.startswith("Fig. 1.")))
        self.ack_heading = copy.deepcopy(find(lambda p: p.text == "Agradecimientos"))
        self.refs_heading = copy.deepcopy(find(lambda p: p.text == "Referencias"))
        self.ref = copy.deepcopy(find(lambda p: p.text.startswith("[1]")))
        bios = [p._p for p in P if p.style.name == "Body Text"]
        self.bio, self.orcid = copy.deepcopy(bios[0]), copy.deepcopy(bios[1])
        self.blank = OxmlElement("w:p")

def clone(proto, parts, keep_runs_format=True):
    el = copy.deepcopy(proto)
    set_runs(el, parts, first_rpr(proto))
    return el

def table_el(spec, num):
    widths = [int(w * 1440) for w in spec["anchos"]]
    tbl = OxmlElement("w:tbl"); pr = OxmlElement("w:tblPr")
    w = OxmlElement("w:tblW"); w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(sum(widths))); pr.append(w)
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "center"); pr.append(jc)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}"); b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "4"); b.set(qn("w:color"), "000000")
        borders.append(b)
    pr.append(borders)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); pr.append(lay)
    tbl.append(pr)
    grid = OxmlElement("w:tblGrid")
    for wd in widths:
        g = OxmlElement("w:gridCol"); g.set(qn("w:w"), str(wd)); grid.append(g)
    tbl.append(grid)
    rows = [(spec["encabezado"], True)] + [([cite(str(v), num) for v in r], False) for r in spec["filas"]]
    for cells, header in rows:
        tr = OxmlElement("w:tr"); trpr = OxmlElement("w:trPr"); trpr.append(OxmlElement("w:cantSplit"))
        if header:
            h = OxmlElement("w:tblHeader"); trpr.append(h)
        tr.append(trpr)
        bold = header or str(cells[0]) == "Total"
        for i, (text, wd) in enumerate(zip(cells, widths)):
            tc = OxmlElement("w:tc"); tcpr = OxmlElement("w:tcPr")
            tw = OxmlElement("w:tcW"); tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(wd)); tcpr.append(tw)
            if header:
                shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "D9E2F3")
                tcpr.append(shd)
            tc.append(tcpr)
            p = OxmlElement("w:p"); ppr = OxmlElement("w:pPr")
            if header: ppr.append(OxmlElement("w:keepNext"))
            j = OxmlElement("w:jc"); j.set(qn("w:val"), "left" if (i == 0 and not header) or (not header and len(str(text)) > 40) else "center")
            ppr.append(j); p.append(ppr)
            r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
            if bold: rpr.append(OxmlElement("w:b"))
            for tag in ("w:sz", "w:szCs"):
                s = OxmlElement(tag); s.set(qn("w:val"), "16"); rpr.append(s)
            lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "es-CO"); rpr.append(lang)
            r.append(rpr); t = OxmlElement("w:t"); t.text = str(text); t.set(qn("xml:space"), "preserve"); r.append(t)
            p.append(r); tc.append(p); tr.append(tc)
        tbl.append(tr)
    return tbl

def picture_el(doc, path, width):
    p = doc.add_paragraph()
    p.add_run().add_picture(str(path), width=Inches(width))
    el = p._p; el.getparent().remove(el)
    ppr = el.get_or_add_pPr()
    ppr.append(OxmlElement("w:keepNext"))
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "center"); ppr.append(jc)
    return el

def bio_with_photo(doc, path, paragraphs, photo_width=1.0, total_width=3.5):
    """Borderless two-cell table: ID photo on the left, biography paragraphs on the right (IEEE biography layout).
    A table keeps the photo beside its text in both Word and LibreOffice, which place floating anchors differently
    inside two-column sections."""
    pic = picture_el(doc, path, photo_width)
    ppr = pic.find(qn("w:pPr"))
    for tag in ("w:keepNext", "w:jc"):
        for e in ppr.findall(qn(tag)): ppr.remove(e)
    widths = [int((photo_width + 0.08) * 1440), int((total_width - photo_width - 0.08) * 1440)]
    tbl = OxmlElement("w:tbl"); pr = OxmlElement("w:tblPr")
    w = OxmlElement("w:tblW"); w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(sum(widths))); pr.append(w)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}"); b.set(qn("w:val"), "nil"); borders.append(b)
    pr.append(borders)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); pr.append(lay)
    mar = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        m = OxmlElement(f"w:{side}"); m.set(qn("w:w"), "0"); m.set(qn("w:type"), "dxa"); mar.append(m)
    pr.append(mar); tbl.append(pr)
    grid = OxmlElement("w:tblGrid")
    for wd in widths:
        g = OxmlElement("w:gridCol"); g.set(qn("w:w"), str(wd)); grid.append(g)
    tbl.append(grid)
    tr = OxmlElement("w:tr"); trpr = OxmlElement("w:trPr"); trpr.append(OxmlElement("w:cantSplit")); tr.append(trpr)
    for wd, content in zip(widths, ([pic], paragraphs)):
        tc = OxmlElement("w:tc"); tcpr = OxmlElement("w:tcPr")
        tw = OxmlElement("w:tcW"); tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(wd)); tcpr.append(tw)
        tc.append(tcpr)
        for el in content: tc.append(el)
        tr.append(tc)
    tbl.append(tr)
    return tbl

def equation_el(proto_text, text, n):
    el = copy.deepcopy(proto_text)
    ppr = el.find(qn("w:pPr"))
    for ind in ppr.findall(qn("w:ind")): ppr.remove(ind)
    ind = OxmlElement("w:ind"); ind.set(qn("w:firstLine"), "0"); ppr.append(ind)
    tabs = OxmlElement("w:tabs")
    for val, pos in (("center", 2520), ("right", 5040)):
        t = OxmlElement("w:tab"); t.set(qn("w:val"), val); t.set(qn("w:pos"), str(pos)); tabs.append(t)
    ppr.insert(1, tabs)
    rpr = first_rpr(proto_text)
    for r in el.findall(qn("w:r")): el.remove(r)
    for txt, it in (("\t", False), (text, True), (f"\t({n})", False)):
        r = OxmlElement("w:r"); rr = copy.deepcopy(rpr) if rpr is not None else OxmlElement("w:rPr")
        if it: rr.insert(0, OxmlElement("w:i"))
        r.append(rr)
        if txt.startswith("\t"):
            r.append(OxmlElement("w:tab")); txt = txt[1:]
        if txt:
            t = OxmlElement("w:t"); t.text = txt; t.set(qn("xml:space"), "preserve"); r.append(t)
        el.append(r)
    return el

def replace_after_dash(p_el, text):
    """Abstract-like paragraphs: keep the runs up to the em dash and put `text` after it."""
    runs = p_el.findall(qn("w:r"))
    k = next(i for i, r in enumerate(runs) if "".join(t.text or "" for t in r.findall(qn("w:t"))) == "—")
    tail = runs[k + 1]
    for t in tail.findall(qn("w:t"))[1:]: tail.remove(t)
    tail.find(qn("w:t")).text = text
    for r in runs[k + 2:]: p_el.remove(r)

# ---------------------------------------------------------------- article
def build_article(c, out_dir):
    num, refs = number(c)
    doc = Document(BASE_ARTICLE)
    pr = Protos(doc)
    # title page
    title_runs = pr.title.findall(qn("w:r")); title_runs[0].find(qn("w:t")).text = c["titulo"]
    pr.title_en.findall(qn("w:r"))[0].find(qn("w:t")).text = c["title_en"]
    replace_after_dash(pr.resumen, c["resumen"]); replace_after_dash(pr.palabras, c["palabras"] + ".")
    replace_after_dash(pr.abstract, c["abstract"]); replace_after_dash(pr.keywords, c["keywords"] + ".")
    # body: drop everything after the keywords up to the section break that closes the two-column body
    body = doc.element.body
    kids = list(body)
    start = kids.index(pr.keywords) + 1
    end = max(i for i, k in enumerate(kids) if k.tag == qn("w:p") and k.find(".//" + qn("w:sectPr")) is not None)
    anchor = kids[end]
    for k in kids[start:end]: body.remove(k)
    def add(el): anchor.addprevious(el)
    add(copy.deepcopy(pr.blank))
    tcount = fcount = 0
    for si, (title, blocks) in enumerate(c["secciones"]):
        add(clone(pr.heading, [(title, False)]))
        first = si == 0
        for b in blocks:
            if isinstance(b, str):
                text = cite(b, num)
                if first:
                    word, rest = text.split(" ", 1)
                    add(clone(pr.dropcap, [(word[0], False)]))
                    add(clone(pr.first, italic_parts(word[1:].upper() + " " + rest)))
                    first = False
                else:
                    add(clone(pr.text, italic_parts(text)))
            elif b[0] == "sub":
                add(clone(pr.sub, [(b[1], False)]))
            elif b[0] == "ecuacion":
                add(equation_el(pr.text, b[1], b[2]))
            elif b[0] == "tabla":
                tcount += 1; t = c["tablas"][b[1]]
                add(clone(pr.table_label, [("Tabla " + "I II III IV V VI VII VIII IX X".split()[tcount - 1], False)]))
                add(clone(pr.table_title, [(t["titulo"], False)]))
                add(table_el(t, num))
                add(clone(pr.caption, [(cite(t["nota"], num), False)]) if t["nota"] else copy.deepcopy(pr.blank))
            elif b[0] == "figura":
                fcount += 1; path, width, caption = c["figuras"][b[1]]
                add(picture_el(doc, path, width))
                add(clone(pr.caption, [(f"Fig. {fcount}.  {caption}", False)]))
    add(clone(pr.ack_heading, [("Agradecimientos", False)]))
    add(clone(pr.text, [(ACK + " En la preparación del manuscrito se usó Claude Code " + cite("[@claude2026]", num) + ": "
                         + c["ia_uso"] + ". Las autoras revisaron, corrigieron y verificaron todo el contenido y son responsables de él.", False)]))
    add(clone(pr.refs_heading, [("R", False)]))
    refs_head = anchor.getprevious()  # restore "R" + small caps "eferencias" as in the template
    set_runs(refs_head, [("R", False)], first_rpr(pr.refs_heading))
    r2 = copy.deepcopy(refs_head.findall(qn("w:r"))[0]); r2.find(qn("w:t")).text = "eferencias"
    r2.find(qn("w:rPr")).append(OxmlElement("w:smallCaps")); refs_head.append(r2)
    for k in sorted(num, key=num.get):
        el = copy.deepcopy(pr.ref)
        rpr = first_rpr(pr.ref)
        for r in el.findall(qn("w:r")) + el.findall(qn("w:hyperlink")): el.remove(r)
        def run(text=None, italic=False, tab=False):
            r = OxmlElement("w:r"); rr = copy.deepcopy(rpr)
            if italic: rr.insert(0, OxmlElement("w:i"))
            r.append(rr)
            if tab: r.append(OxmlElement("w:tab"))
            else:
                t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
            el.append(r)
        run(f"[{num[k]}]"); run(tab=True)
        for text, it in refs[k]: run(text, it)
        add(el)
    add(copy.deepcopy(pr.blank))
    for name in AUTHORS:
        bio = copy.deepcopy(pr.bio); runs = bio.findall(qn("w:r"))
        runs[1].find(qn("w:t")).text = name + ". "; runs[2].find(qn("w:t")).text = BIO
        photo = PHOTOS / (name.lower().replace(" ", "_") + ".jpg")
        if photo.exists(): bio.remove(runs[0])
        orc = copy.deepcopy(pr.orcid); oruns = orc.findall(qn("w:r"))
        val = oruns[1]
        if name in ORCID:
            val.find(qn("w:t")).text = ORCID[name]
            hl = val.find(qn("w:rPr")).find(qn("w:highlight"))
            if hl is not None: val.find(qn("w:rPr")).remove(hl)
        else:
            val.find(qn("w:t")).text = "https://orcid.org/xxxx-xxxx-xxxx-xxxx (" + PENDING + ")"
        if photo.exists():
            oppr = orc.find(qn("w:pPr"))
            for e in oppr.findall(qn("w:jc")): oppr.remove(e)
            jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "left"); oppr.append(jc)
            add(bio_with_photo(doc, photo, [bio, orc]))
        else:
            add(bio); add(orc)
        add(copy.deepcopy(pr.blank))
    out = out_dir / c["archivo"]
    doc.save(out)
    fix_footnote(out, c["titulo"])
    return out, num

def fix_footnote(path, title):
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/footnotes.xml":
                x = data.decode("utf8")
                x = x.replace("<w:t>”,</w:t>", "<w:t>”.</w:t>")
                x = x.replace('<w:t xml:space="preserve">. Presentado por el Grupo de Investigación </w:t>',
                              '<w:t xml:space="preserve"> Presentado por el </w:t>')
                x = re.sub(r'<w:highlight w:val="yellow"/></w:rPr><w:t>\[NOMBRE DEL GRUPO DE INVESTIGACIÓN\]</w:t>',
                           '</w:rPr><w:t>' + GROUP + '</w:t>', x)
                old = "Detección temprana de plagas y enfermedades del café con sistemas inteligentes y computación paralela y distribuida: una revisión sistemática descriptiva"
                assert old in x and GROUP in x and "[NOMBRE" not in x
                x = x.replace(old, title)
                data = x.encode("utf8")
            zout.writestr(item, data)
    tmp.replace(path)

# ---------------------------------------------------------------- forms
def set_note(p, text, done):
    """Checklist item: tick the box and set the note run that starts with the arrow."""
    runs = p.runs
    runs[0].text = "☒" if done else "☐"
    note = next(r for r in runs if "→" in r.text)
    note.text = "  → " + text
    rpr = note._r.get_or_add_rPr(); hl = rpr.find(qn("w:highlight"))
    if done and hl is not None: rpr.remove(hl)
    if not done and hl is None:
        h = OxmlElement("w:highlight"); h.set(qn("w:val"), "yellow"); rpr.append(h)

def set_cell(cell, label, value, pending=False):
    p = cell.paragraphs[0]
    rpr_label = copy.deepcopy(p.runs[0]._r.find(qn("w:rPr"))) if p.runs else None
    rpr_value = copy.deepcopy(p.runs[-1]._r.find(qn("w:rPr"))) if p.runs else None
    for r in list(p._p.findall(qn("w:r"))) + list(p._p.findall(qn("w:hyperlink"))): p._p.remove(r)
    for extra in cell.paragraphs[1:]: extra._p.getparent().remove(extra._p)
    for text, rpr in ((label, rpr_label), (" " + value, rpr_value)):
        r = OxmlElement("w:r")
        if rpr is not None:
            rpr = copy.deepcopy(rpr)
            for h in rpr.findall(qn("w:highlight")): rpr.remove(h)
            r.append(rpr)
        t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t); p._p.append(r)
    if pending:
        r = p._p.findall(qn("w:r"))[-1]; rpr = r.find(qn("w:rPr"))
        if rpr is None: rpr = OxmlElement("w:rPr"); r.insert(0, rpr)
        h = OxmlElement("w:highlight"); h.set(qn("w:val"), "yellow"); rpr.append(h)

def words(text): return len(text.split())

def build_forms(c, out_dir, num):
    ai_ref = num["claude2026"]
    # 2. Originality letter
    d = Document(ART / "2_Carta_de_Originalidad.docx")
    p = next(p for p in d.paragraphs if "¿Cuál IA usó?" in p.text)
    runs = p.runs
    k = next(i for i, r in enumerate(runs) if "Claude Code" in r.text)
    runs[k].text = ("Claude Code (Anthropic), asistente de inteligencia artificial generativa; " + c["ia_uso"] +
                    ". Las autoras revisaron, corrigieron y verificaron todo el contenido y son responsables de él. No se "
                    "usaron otras herramientas de IA. La referencia de la IA se incluye en el "
                    f"artículo como [{ai_ref}].")
    for r in runs[k + 1:]: r._r.getparent().remove(r._r)
    # Lisbeth Gissel Cordero Tovar submits the package, so she signs as representative of the authors.
    sig = next(p for p in d.paragraphs if p.text.startswith("Heyley Y") and "C.C." in p.text)
    sig.runs[0].text = REPRESENTATIVE
    for r in sig.runs[1:]: r._r.getparent().remove(r._r)
    if SIGNATURE.exists():  # scanned signature, background removed, placed just above the signature line
        line = next(p for p in d.paragraphs if p.text.startswith("_____"))
        pic = picture_el(d, SIGNATURE, 1.9)
        ppr = pic.find(qn("w:pPr"))
        for e in ppr.findall(qn("w:jc")): ppr.remove(e)
        spacing = OxmlElement("w:spacing"); spacing.set(qn("w:after"), "0"); spacing.set(qn("w:line"), "240")
        spacing.set(qn("w:lineRule"), "auto"); ppr.insert(0, spacing)
        line._p.addprevious(pic)
    d.save(out_dir / "2_Carta_de_Originalidad.docx")
    # 3. Authors' contributions (CRediT proposal)
    d = Document(ART / "3_Declaratoria_Contribuciones_Autores.docx")
    t = d.tables[0]
    roles = {"revision": ["Conceptualización, Metodología, Investigación, Curación de datos, Análisis formal, Escritura – borrador original, Escritura – revisión y edición",
                          "Conceptualización, Metodología, Investigación, Validación, Análisis formal, Visualización, Escritura – borrador original, Escritura – revisión y edición"],
             "investigacion": ["Conceptualización, Metodología, Software, Curación de datos, Investigación, Análisis formal, Escritura – borrador original, Escritura – revisión y edición",
                               "Conceptualización, Metodología, Software, Validación, Investigación, Visualización, Escritura – borrador original, Escritura – revisión y edición"]}[c["tipo"]]
    for row, text in zip(t.rows[1:3], roles):
        cell = row.cells[2]; para = cell.paragraphs[0]
        para.runs[0].text = text
        for r in para.runs[1:]: r._r.getparent().remove(r._r)
    # Row "Autor 2" of the base file has no run or paragraph format (it renders at 12 pt); copy row "Autor 1".
    for src, dst in zip(t.rows[1].cells, t.rows[2].cells):
        sp, dp = src.paragraphs[0]._p, dst.paragraphs[0]._p
        if sp.pPr is not None:
            if dp.pPr is not None: dp.remove(dp.pPr)
            dp.insert(0, copy.deepcopy(sp.pPr))
        rpr = sp.find(qn("w:r")).find(qn("w:rPr"))
        for r in dp.findall(qn("w:r")):
            old = r.find(qn("w:rPr"))
            if old is not None: r.remove(old)
            r.insert(0, copy.deepcopy(rpr))
    d.save(out_dir / "3_Declaratoria_Contribuciones_Autores.docx")
    # 4. Author sheet (data typed by the authors in "4_Ficha_del_Autor (1).docx")
    d = Document(ART / "4_Ficha_del_Autor (1).docx")
    for ti, name in ((0, AUTHORS[0]), (1, AUTHORS[1])):
        for row in d.tables[ti].rows[:17]:
            cell = row.cells[0]; txt = cell.text
            if txt.startswith("Cvlac"):
                set_cell(cell, "Cvlac (link) – si aplica:", CVLAC[name])
            elif txt.startswith("ORCID"):
                if name in ORCID: set_cell(cell, "ORCID:", ORCID[name])
                else: set_cell(cell, "ORCID:", PENDING + " (el ORCID que figuraba, 0009-0003-2830-0865, es el de Lisbeth Gissel Cordero Tovar)", True)
            elif txt.startswith("Grupo/departamento"):
                set_cell(cell, "Grupo/departamento/centro de investigación al que pertenece:", GROUP + ", Universidad de Pamplona")
    set_cell(d.tables[2].rows[0].cells[0], "Título:", c["titulo"])
    mark = {"investigacion": 0, "revision": 2}[c["tipo"]]
    for i, row in enumerate(d.tables[3].rows):
        cell = row.cells[-1]
        for pp in cell.paragraphs:
            for r in pp.runs: r.text = ""
        (cell.paragraphs[0].runs[0] if cell.paragraphs[0].runs else cell.paragraphs[0].add_run()).text = "X" if i == mark else ""
    d.save(out_dir / "4_Ficha_del_Autor.docx")
    # 5. Project sheet
    d = Document(ART / "5_Ficha_del_Proyecto.docx")
    rows = {r.cells[0].text.strip().rstrip("*"): r for r in d.tables[0].rows}
    def put(label, value):
        cell = rows[label].cells[1]; para = cell.paragraphs[0]
        if para.runs:
            para.runs[0].text = value
            for r in para.runs[1:]: r._r.getparent().remove(r._r)
            rpr = para.runs[0]._r.find(qn("w:rPr"))
            if rpr is not None:
                for h in rpr.findall(qn("w:highlight")): rpr.remove(h)
        else: para.add_run(value)
        for extra in cell.paragraphs[1:]: extra._p.getparent().remove(extra._p)
    put("Título del artículo", c["titulo"])
    put("Grupo/centro/departamento de investigación", GROUP + "; programa de Ingeniería de Sistemas, Facultad de Ingenierías y Arquitectura")
    put("Fecha inicio", "09/2026"); put("Fecha finalización", "11/2026")
    put("Duración", "__2,5__ meses (del 7 de septiembre al 20 de noviembre de 2026)")
    resumen = rows["Resumen (50 a 100 palabras)"].cells[1].text
    review_closing = "El artículo asociado revisa la literatura que respalda estas decisiones."
    assert review_closing in resumen
    if c["tipo"] == "investigacion":
        resumen = resumen.replace(review_closing, "El artículo asociado describe el prototipo, su evaluación y sus limitaciones.")
        put("Resumen (50 a 100 palabras)", resumen)
    assert 50 <= words(resumen) <= 100, words(resumen)
    d.save(out_dir / "5_Ficha_del_Proyecto.docx")
    return resumen

def bio_note():
    missing_photo = [n for n in AUTHORS if not (PHOTOS / (n.lower().replace(" ", "_") + ".jpg")).exists()]
    missing_orcid = [n for n in AUTHORS if n not in ORCID]
    pending = ([("foto tipo documento de " + " y de ".join(missing_photo))] if missing_photo else []) + \
              ([("ORCID de " + " y de ".join(missing_orcid))] if missing_orcid else [])
    if not pending: return ("Cumple: biografía de cada autora con foto y ORCID.", True)
    return ("Biografías incluidas. PENDIENTE: " + "; ".join(pending) + ".", False)

def build_checklist(c, out_dir, num, stats):
    d = Document(ART / "6_CheckList_Recomendaciones_Editoriales_verificado.docx")
    items = [p for p in d.paragraphs if p.text[:1] in "☐☒" and "→" in p.text]
    journal = sorted(num[k] for k in ("jimenez2026", "paez2020", "ruiz2019") if k in num)
    n_scientific = stats["refs"]
    notes = [
        (f"Cumple: {stats['estado_arte']}", True),
        ("Cumple: título en español e inglés, 18 puntos, sin abreviaturas.", True),
        ("Cumple: Resumen/Abstract y Palabras clave/Keywords en ambos idiomas.", True),
        (f"Cumple: incluye objetivo, método, resultados, aporte y conclusión; {stats['res_es']} palabras en español y "
         f"{stats['res_en']} en inglés (máximo 150), sin referencias, ecuaciones ni figuras.", True),
        (f"Cumple: {stats['n_kw']} palabras clave en orden alfabético (máximo 10).", True),
        ("Cumple: pie de página en la primera página con el proyecto, el programa, la facultad, la universidad y el "
         + GROUP + ", en 8 puntos.", True),
        ("Cumple: sangría en la primera línea, sin espacio entre párrafos e interlineado sencillo; el pie de página incluye "
         "iniciales, primer apellido, afiliación, ciudad, país y correo de cada autora.", True),
        ("Cumple: Universidad de Pamplona, Villa del Rosario, Colombia.", True),
        bio_note(),
        (("Cumple: la figura está citada en el texto y ubicada después de su primera mención; es de elaboración propia."
          if stats["figs"] == 1 else f"Cumple: {stats['figs']} figuras citadas en el texto y ubicadas después de su primera mención; son de elaboración propia.") + " Revisar la ubicación final al abrir el archivo en Word.", True),
        ("Cumple: títulos de figuras y tablas, referencias y biografías en 8 puntos.", True),
        ("Cumple: aplicado en todo el cuerpo.", True),
        (f"Cumple: {stats['conclusiones']}", True),
        ("Cumple: partes con números romanos y secciones con letras (A., B., ...).", True),
        (f"Cumple: formato IEEE, numeradas por orden de aparición entre corchetes; {n_scientific} referencias, todas las de "
         "revista y congreso con DOI.", True),
        ("Cumple: se citan artículos de ediciones anteriores de la revista: " + ", ".join(f"[{n}]" for n in journal) + ".", True),
    ]
    assert len(items) == len(notes), (len(items), len(notes))
    for p, (text, done) in zip(items, notes): set_note(p, text, done)
    d.save(out_dir / "6_CheckList_Recomendaciones_Editoriales_verificado.docx")

# ---------------------------------------------------------------- name fix
# The author sheet the authors filled in spells "Heyley Yurani"; her name is "Heyley Yuriani" (user, 2026-12-01;
# also how ORCID and CvLAC list her). The base files are left untouched and every output is corrected here.
def fix_author_name(path):
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith(".xml"):
                data = data.replace("Heyley Yurani".encode(), "Heyley Yuriani".encode())
                assert b"Yurani" not in data, (path, item.filename)
            zout.writestr(item, data)
    tmp.replace(path)

# The journal template carries sample dates ("Recibido: noviembre 21 de 2018 – Aceptado: enero 15 de 2020"). The
# journal assigns these dates, so the article leaves them blank instead of showing sample values (user, 2026-12-03).
RECEIVED_LINE = "Recibido: — Aceptado: —"

def blank_received_dates(path):
    d = Document(path)
    paras = [p for p in d.paragraphs if p.text.strip().startswith("Recibido:")]
    assert len(paras) == 1, (path, len(paras))
    runs = paras[0].runs
    runs[0].text = RECEIVED_LINE
    for r in runs[1:]: r.text = ""
    d.save(path)

# ---------------------------------------------------------------- header clearance
# In the journal's letter, declaration, project sheet and checklist the red header band is about 5.1 cm tall but the
# top margin is 2.5 cm: page 1 clears the band with empty paragraphs, and from page 2 on the text runs under the
# band. A 5.6 cm top margin clears it on every page; the leading empty paragraphs are then removed.
HEADER_CLEARANCE_CM = 5.6

def clear_header(path):
    from docx.shared import Cm
    d = Document(path)
    for sec in d.sections: sec.top_margin = Cm(HEADER_CLEARANCE_CM)
    body = d.element.body
    for el in list(body):
        empty = (el.tag == qn("w:p") and not "".join(t.text or "" for t in el.iter(qn("w:t"))).strip()
                 and el.find(".//" + qn("w:drawing")) is None and el.find(".//" + qn("w:sectPr")) is None)
        if not empty: break
        body.remove(el)
    d.save(path)

# ---------------------------------------------------------------- main
def main():
    for make in (review_content, project_content):
        c = make()
        out_dir = ART / c["carpeta"]; out_dir.mkdir(exist_ok=True)
        art, num = build_article(c, out_dir)
        n_figs = sum(1 for _, bl in c["secciones"] for b in bl if isinstance(b, tuple) and b[0] == "figura")
        stats = dict(refs=len(num), figs=n_figs, res_es=words(c["resumen"]), res_en=words(c["abstract"]),
                     n_kw=len(c["palabras"].split(",")),
                     estado_arte=("32 artículos de 2022 a 2026 con DOI verificado, más tres artículos de la revista "
                                  "(secciones I, II y III)." if c["tipo"] == "revision" else
                                  "la sección II revisa los trabajos recientes sobre clasificación de hojas de café, "
                                  "generalización y modelos ligeros, con DOI verificado."),
                     conclusiones=("responden a la pregunta de la revisión: qué reporta la literatura sobre cada componente "
                                   "de BioCafe y cuáles son sus vacíos." if c["tipo"] == "revision" else
                                   "responden al objetivo del proyecto (clasificar las afectaciones en el teléfono, sin "
                                   "conexión) con las cifras medidas y sus limitaciones."))
        assert stats["res_es"] <= 150 and stats["res_en"] <= 150, stats
        build_forms(c, out_dir, num)
        build_checklist(c, out_dir, num, stats)
        for f in out_dir.glob("[2356]_*.docx"): clear_header(f)
        for f in out_dir.glob("*.docx"): fix_author_name(f)
        blank_received_dates(art)
        print(c["carpeta"], "| article:", art.name, "| refs:", len(num), "| abstract words:", stats["res_es"], stats["res_en"],
              "| AI ref:", num["claude2026"])

if __name__ == "__main__":
    main()
