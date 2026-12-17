"""Build the Ingeniería Solidaria (Ediciones UCC) submission packages for the two BioCafe articles.

Usage: .venv/bin/python articulo/ingenieria_solidaria/herramientas/generar_paquete_ingenieria_solidaria.py <repository root>
Writes articulo/ingenieria_solidaria/investigacion/ and articulo/ingenieria_solidaria/revision/:
  1_Manuscrito_anonimizado.docx            main file on the official template, without author data
  2_Pagina_de_titulo_y_autores.docx        authors, ORCID, CvLAC, corresponding author, project and acknowledgments
  3_Cesion_Derechos_Compromiso_Etico.docx  license, authorship and ethics form (one row per author)
  4_Declaracion_Honestidad_Creativa_IA.pdf AI-use declaration
  5_Ficha_de_Autor_<n>_<surname>.pdf       one author sheet per author
  Figuras/Figura_<n>.png, Tablas/Tablas_editables.xlsx   supplementary files (journal rule: sent separately)

Article text comes from nueva_actividad/solucion/herramientas/contenido_proyecto_ucc.py and contenido_revision_ucc.py.
Templates and forms downloaded from the journal on 2026-12-17 live in articulo/ingenieria_solidaria/plantillas/.
Data the repository does not hold is written as "POR COMPLETAR" (yellow in Word, red in PDF).
"""
import copy, importlib, math, re, shutil, sys
from pathlib import Path

import pymupdf
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from PIL import Image

REPO = Path(sys.argv[1]).resolve()
BASE = REPO / "articulo" / "ingenieria_solidaria"
TPL = BASE / "plantillas"
sys.path.insert(0, str(REPO / "nueva_actividad" / "solucion" / "herramientas"))

PENDING = "POR COMPLETAR"
PROJECT = "Sistema de detección temprana de plagas y enfermedades en cultivos de café"
SPECIES = ["Hemileia vastatrix", "Leucoptera coffeella", "Oligonychus ilicis", "Coffea arabica", "Coffea canephora"]
PHOTOS = REPO / "articulo" / "herramientas" / "fotos"
# Signatures: Lisbeth's from the earlier package; Heyley's from ~/Descargas/firma.png; Escalante's and Chacón's from
# the blocks under their names in ~/Descargas/"afiliaciones 2026_2 noviembre.docx" (user, 2026-12-17).


def signature(a):
    slug = re.sub(r"[^a-z]+", "_", a["name"].lower().translate(str.maketrans("áéíóúñ", "aeioun"))).strip("_")
    return PHOTOS / f"firma_{slug}.png"
CLAUDE_REF = [("Anthropic, “Claude Code,” asistente de inteligencia artificial generativa basado en el modelo Claude, "
               "2026. [En línea]. Disponible en: https://claude.com/claude-code", False)]
# The representative signs and submits for all authors (user decision, 2026-12-01).
SIGN_CITY, SIGN_DAY, SIGN_MONTH, SIGN_YEAR = "Villa del Rosario", "17", "Diciembre", "2026"

STUDENT_LINES = ("Sistemas inteligentes, visión por computador, aprendizaje profundo aplicado a la agricultura y computación "
                 "paralela y distribuida")
STUDENT_SHORT_LINES = "Sistemas inteligentes; visión por computador; computación paralela y distribuida"
STUDENT_AFFIL = ("Programa de Ingeniería de Sistemas, Facultad de Ingenierías y Arquitectura, Universidad de Pamplona, "
                 "Villa del Rosario, Colombia")
# Data from the corrected packages in articulo/articulo_correcciones/ and articulo/herramientas/generar_paquete_revista.py
# (ORCID and CvLAC of the students verified on 2026-12-01).
AUTHORS = [
    dict(name="Heyley Yuriani Parada Parada", surname="Parada", position="Estudiante de Ingeniería de Sistemas",
         affil=STUDENT_AFFIL, group="Semillero de Investigación CICOM (Ciencias Computacionales)",
         email="heyley.paradapar@unipamplona.edu.co", orcid="https://orcid.org/0009-0004-1910-3074",
         cvlac="https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0002554379",
         doc_type="Cédula de ciudadanía", doc="1.093.887.319", phone="3158121786",
         titles="Estudiante de pregrado en Ingeniería de Sistemas", short_titles="Estudiante de Ingeniería de Sistemas",
         lines=STUDENT_LINES, short_lines=STUDENT_SHORT_LINES, corresponding=True),
    dict(name="Lisbeth Gissel Cordero Tovar", surname="Cordero", position="Estudiante de Ingeniería de Sistemas",
         affil=STUDENT_AFFIL, group="Semillero de Investigación CICOM (Ciencias Computacionales)",
         email="lisbeth.corderotov@unipamplona.edu.co", orcid="https://orcid.org/0009-0003-2830-0865",
         cvlac="https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0002536775",
         doc_type="Cédula de ciudadanía", doc="1.093.293.375", phone="3014421462",
         titles="Estudiante de pregrado en Ingeniería de Sistemas", short_titles="Estudiante de Ingeniería de Sistemas",
         lines=STUDENT_LINES, short_lines=STUDENT_SHORT_LINES),
    dict(name="Juan Carlos Escalante", surname="Escalante", position="Docente",
         affil=("Facultad de Ciencias Administrativas y Económicas, Tecnológico de Antioquia – Institución Universitaria, "
                "Medellín, Colombia"), group="Grupo de Investigación Observatorio Público",
         # CvLAC found on GrupLAC (Observatorio Público, COL0140622) on 2026-12-17; it lists this same ORCID.
         email="juan.escalante@tdea.edu.co", orcid="https://orcid.org/0000-0003-0754-0774",
         cvlac="https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0000154136",
         doc_type="Cédula de ciudadanía", doc="2.000.011.164", phone="3178128415",  # given by the user, 2026-12-17
         titles=("Doctor en Educación (Universidad Pedagógica Experimental Libertador, Venezuela); magíster en Gerencia de "
                 "Recursos Humanos (Universidad Nacional Experimental Rafael María Baralt, Venezuela); administrador de "
                 "empresas agropecuarias (Universidad Nacional Experimental Sur del Lago Jesús María Semprum, Venezuela)"),
         short_titles="Doctor en Educación; magíster en Gerencia de Recursos Humanos",
         lines=("Educación, inteligencia artificial, gerencia, ciencia, tecnología y emprendimiento, desarrollo sostenible "
                "y extensión rural"),
         short_lines="Educación; inteligencia artificial; gerencia; desarrollo sostenible"),
    dict(name="José Gerardo Chacón Rangel", surname="Chacon", position="Docente",
         affil="Facultad de Ingenierías y Arquitectura, Universidad de Pamplona, Pamplona, Colombia",
         group="Grupo de Investigación en Inteligencia de Datos y Computación (GIIDAC)",
         # CvLAC found on GrupLAC (GIIDAC, COL0198711) on 2026-12-17; it links a second ORCID, 0000-0003-3615-5787.
         # The user chose the Universidad de Pamplona ORCID below (2026-12-17).
         email="jose.chacon@unipamplona.edu.co", orcid="https://orcid.org/0000-0002-6582-3142",
         cvlac="https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0000014216",
         doc_type="Cédula de ciudadanía", doc="1.127.349.566", phone="3153964235",  # given by the user, 2026-12-17
         titles=("Doctor en Educación (Universidad Pedagógica Experimental Libertador, Venezuela); posdoctorado en Ciencia "
                 "de Datos (Universidad José Gregorio Hernández); magíster en Ciencias de la Computación, Inteligencia "
                 "Artificial (Universidad Nacional Experimental del Táchira, Venezuela); ingeniero de sistemas "
                 "(Universidad de Los Andes, Venezuela)"),
         short_titles="Doctor en Educación; posdoctorado en Ciencia de Datos",
         lines=("Educación, sistemas inteligentes, aprendizaje automático, gerencia, ciencia, tecnología y emprendimiento, "
                "desarrollo sostenible y procesamiento digital de imágenes en salud"),
         short_lines="Educación; sistemas inteligentes; aprendizaje automático; procesamiento de imágenes"),
]
# Suggested reviewers of the earlier package (name, institution and ORCID checked on OpenAlex, 2026-12-01).
# Emails from articulo/proyecto/4_Ficha_del_Autor.docx.
REVIEWERS = [("Diego Renza", "Universidad Militar Nueva Granada", "Colombia", "diego.renza@unimilitar.edu.co"),
             ("Jorge Luis Aroca Trujillo", "Escuela Colombiana de Ingeniería Julio Garavito", "Colombia",
              "jorge.aroca@mail.escuelaing.edu.co"),
             ("Ernesto Moya-Albor", "Universidad Panamericana", "México", "emoya@up.edu.mx")]

# Answer to "¿Ha publicado recientemente?" (user, 2026-12-17: Parada and Cordero "no"; the co-authors from their public
# ORCID and CvLAC records, read on 2026-12-17).
PUBLICATIONS = {
    "Parada": "No.",
    "Cordero": "No.",
    "Escalante": (
        "Sí. 2026: «Ciencia abierta y cultura investigativa en semilleros agrarios», Praxis & Saber; «Contingent "
        "Governance and Sustainability in Medellín's Entrepreneurship and Innovation Ecosystem», Rev. Venezolana de "
        "Gerencia; «El Mercado Integrado Latinoamericano y la integración con México», Rev. Métodos Cuantitativos para "
        "la Economía y la Empresa. 2025: «Inteligencia artificial en la agricultura colombiana», Ciencia y Tecnología "
        "Agropecuaria; «Construcción de sentido de la gerencia agropecuaria ante la inteligencia artificial», Ciencia y "
        "Tecnología Agropecuaria; «Relación entre economía social y solidaria versus pobreza para Antioquia», El Ágora "
        "USB. Lista completa: https://orcid.org/0000-0003-0754-0774"),
    "Chacon": (
        "Sí. 2024: «Comprehensive Program for the Induction of Artificial Intelligence Knowledge in Secondary "
        "Education: Case of Neural Networks, Fuzzy Logic and Image Processing», SpringerBriefs in Computer "
        "Science, Springer Nature, pp. 45-55, doi: 10.1007/978-3-031-44131-8_5; «Impacto del aprendizaje electrónico en la alfabetización en la nueva "
        "normalidad académica», SpringerBriefs in Computer Science, Springer Nature, pp. 349-360. CV: CvLAC "
        "cod_rh=0000014216"),
}
for _a in AUTHORS:
    _a["publications"] = PUBLICATIONS[_a["surname"]]

ACK = ("Este artículo es un producto académico del proyecto «" + PROJECT + "», desarrollado en el curso Fundamentos de "
       "Computación Paralela y Distribuida del programa de Ingeniería de Sistemas de la Universidad de Pamplona, período "
       "2026-2. No contó con financiamiento externo. Los autores agradecen a los creadores de los conjuntos de datos "
       "públicos usados por el prototipo por publicarlos con licencia abierta.")

ARTICLES = [("investigacion", "contenido_proyecto_ucc", "Artículo de investigación científica y tecnológica"),
            ("revision", "contenido_revision_ucc", "Artículo de revisión")]

ABS_ES = ["Introducción", "Metodología", "Resultados", "Conclusiones", "Originalidad", "Limitaciones"]
ABS_EN = ["Introduction", "Methodology", "Results", "Conclusions", "Originality", "Limitations"]
HEADINGS = ["INTRODUCCIÓN", "MATERIALES Y MÉTODOS", "RESULTADOS", "DISCUSIÓN Y CONCLUSIONES"]


def words(text):
    return len(re.findall(r"\w[\w'’.,-]*", text))


# ---------------------------------------------------------------- citations
class Citations:
    """Numbers [@key] citations in order of first appearance (IEEE)."""

    def __init__(self, refs):
        self.refs, self.num = refs, {}

    def __call__(self, text):
        def rep(m):
            keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
            out = []
            for k in keys:
                if k not in self.refs:
                    raise KeyError(f"cited key without reference: {k}")
                self.num.setdefault(k, len(self.num) + 1)
                out.append(f"[{self.num[k]}]")
            return ", ".join(out)
        return re.sub(r"\[(@[^\]]+)\]", rep, text)

    def ordered(self):
        unused = sorted(set(self.refs) - set(self.num))
        if unused:
            raise ValueError(f"references never cited: {unused}")
        return sorted(self.num.items(), key=lambda kv: kv[1])


def italic_parts(text):
    pattern = "(" + "|".join(map(re.escape, SPECIES)) + ")"
    return [(s, s in SPECIES) for s in re.split(pattern, text) if s]


# ---------------------------------------------------------------- docx helpers
def fresh_template():
    """Official template with its body, sample text and leftover editor comment removed."""
    doc = Document(TPL / "Plantilla_Articulo_Ingenieria_Solidaria.docx")
    body = doc.element.body
    for el in list(body):
        if el.tag != qn("w:sectPr"):
            body.remove(el)
    part = doc.part
    for rid, rel in list(part.rels.items()):
        if rel.reltype.endswith("/comments") or "commentsExtended" in rel.reltype or "commentsIds" in rel.reltype \
                or "commentsExtensible" in rel.reltype:
            part.drop_rel(rid)
    cp = doc.core_properties
    cp.author = cp.last_modified_by = cp.title = cp.comments = cp.keywords = cp.subject = ""
    return doc


def para(doc, parts=(), align="justify", font="Times New Roman", size=12, after=6, before=0, style="No Spacing",
         indent_first=None, hanging=None, keep=False):
    p = doc.add_paragraph(style=style)
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    pf = p.paragraph_format
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    pf.line_spacing = 1.15
    if indent_first is not None:
        pf.first_line_indent = Cm(indent_first)
    if hanging is not None:
        pf.left_indent, pf.first_line_indent = Cm(hanging), Cm(-hanging)
    if keep:
        pf.keep_with_next = True
    for part in parts:
        text, fmt = (part, {}) if isinstance(part, str) else part
        r = p.add_run(text)
        r.font.name, r.font.size = font, Pt(size)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
        r.bold, r.italic = fmt.get("b"), fmt.get("i")
        if fmt.get("sup"):
            r.font.superscript = True
        if fmt.get("hl") or PENDING in text:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def runs_text(cite, text, **extra):
    return [(t, dict(i=it, **extra)) for t, it in italic_parts(cite(text))]


def set_cell(cell, text, bold=False, size=10):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for t, it in italic_parts(text):
        r = p.add_run(t)
        r.font.name, r.font.size, r.bold, r.italic = "Times New Roman", Pt(size), bold, it


def add_table(doc, t, n, cite):
    para(doc, [(f"Tabla {n}. ", dict(b=True)), *runs_text(cite, t["titulo"])], align="left", size=10, after=3, keep=True)
    header = [cite(h) for h in t["encabezado"]]
    rows = [[cite(str(c)) for c in r] for r in t["filas"]]
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        set_cell(table.rows[0].cells[j], h, bold=True)
    for i, r in enumerate(rows, 1):
        for j, c in enumerate(r):
            set_cell(table.rows[i].cells[j], c)
    # keep each table on one page when it fits; repeat the header row when it does not
    header_pr = table.rows[0]._tr.get_or_add_trPr()
    header_pr.append(OxmlElement("w:tblHeader"))
    for i, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if i < len(table.rows) - 1:
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.keep_with_next = True
    if t.get("nota"):
        para(doc, [("Nota: ", dict(b=True)), *runs_text(cite, t["nota"])], align="left", size=10, after=0, before=3)
    para(doc, [("Fuente: ", dict(b=True)), *runs_text(cite, t["fuente"])], align="left", size=10, after=10,
         before=0 if t.get("nota") else 3)
    return header, rows


def check_image(path):
    with Image.open(path) as im:
        dpi = im.info.get("dpi", (0, 0))[0]
    size = path.stat().st_size
    if round(dpi) < 300 or size > 500 * 1024:
        raise ValueError(f"{path}: {dpi} dpi, {size} bytes (needs >=300 dpi and <=500 KB)")


def add_figure(doc, f, n, cite):
    path = REPO / f["ruta"]
    check_image(path)
    with Image.open(path) as im:
        w, h = im.size
    width = min(15.0, 15.0 * w / h * 0.75 if h > w else 15.0)
    p = para(doc, align="center", after=3, keep=True)
    p.add_run().add_picture(str(path), width=Cm(width))
    para(doc, [(f"Figura {n}. ", dict(b=True)), *runs_text(cite, f["pie"])], align="center", size=10, after=0)
    para(doc, [("Fuente: ", dict(b=True)), *runs_text(cite, f["fuente"])], align="center", size=10, after=10)
    return path


def title_block(doc, c):
    para(doc, [(c.TITULO, dict(b=True))], align="center", after=4)
    para(doc, [(c.TITLE_EN, dict(b=True, i=True))], align="center", after=14)


# ---------------------------------------------------------------- manuscript
def validate(c, kind):
    for t in (c.TITULO, c.TITLE_EN):
        assert words(t) <= 20, f"title over 20 words: {t}"
    for labels, abs_ in ((ABS_ES, c.RESUMEN), (ABS_EN, c.ABSTRACT)):
        assert [l for l, _ in abs_] == labels, f"abstract labels {[l for l, _ in abs_]}"
        assert sum(words(l) + words(t) for l, t in abs_) <= 250, "abstract over 250 words"
    for kw in (c.PALABRAS_CLAVE, c.KEYWORDS):
        assert 3 <= len(kw) <= 6, f"{len(kw)} keywords"
    assert [h for h, _ in c.SECCIONES] == HEADINGS, [h for h, _ in c.SECCIONES]
    if kind == "revision":
        assert len(c.REFS) >= 50, f"review with {len(c.REFS)} references"


def build_manuscript(c, kind, out):
    refs = dict(c.REFS)
    refs.setdefault("claude2026", CLAUDE_REF)
    cite = Citations(refs)
    doc = fresh_template()
    title_block(doc, c)
    for head, labels, abs_, kw_label, kw in (("Resumen", ABS_ES, c.RESUMEN, "Palabras clave", c.PALABRAS_CLAVE),
                                              ("Abstract", ABS_EN, c.ABSTRACT, "Keywords", c.KEYWORDS)):
        para(doc, [(head, dict(b=True))], font="Verdana", size=10, align="left", after=4)
        for label, text in abs_:
            para(doc, [(label + ": ", dict(b=True)), *[(t, dict(i=i)) for t, i in italic_parts(text)]],
                 font="Verdana", size=10, after=3)
        para(doc, [(kw_label + ": ", dict(b=True)), ", ".join(kw) + "."], after=14, before=6)
    stats = dict(body=0, tables=[], figures=[])
    tcount = fcount = 0
    for head, blocks in c.SECCIONES:
        para(doc, [(head, dict(b=True))], align="left", before=10, after=6, keep=True)
        for b in blocks:
            if isinstance(b, str):
                stats["body"] += words(cite(b))
                para(doc, runs_text(cite, b))
            elif b[0] == "sub":
                para(doc, [(b[1], dict(b=True))], align="left", before=6, after=4, keep=True)
            elif b[0] == "ecuacion":
                p = para(doc, [(cite(b[1]), dict(i=True)), (f"\t({b[2]})", {})], align="center")
                p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5), alignment=2)
            elif b[0] == "tabla":
                tcount += 1
                t = c.TABLAS[b[1]]
                header, rows = add_table(doc, t, tcount, cite)
                stats["body"] += words(" ".join(header + [x for r in rows for x in r]))
                stats["tables"].append((tcount, cite(t["titulo"]), header, rows, cite(t.get("nota", "")),
                                        cite(t["fuente"])))
            elif b[0] == "figura":
                fcount += 1
                stats["figures"].append((fcount, add_figure(doc, c.FIGURAS[b[1]], fcount, cite)))
            else:
                raise ValueError(f"unknown block {b!r}")
    para(doc, [("DECLARACIÓN SOBRE EL USO DE INTELIGENCIA ARTIFICIAL", dict(b=True))], align="left", before=10, keep=True)
    para(doc, runs_text(cite, "En la preparación del manuscrito se usó Claude Code [@claude2026]: " + c.IA_USO.rstrip(".")
                        + ". Los autores revisaron, corrigieron y verificaron todo el contenido y son responsables de él."))
    para(doc, [("REFERENCIAS", dict(b=True))], align="left", before=10, keep=True)
    for key, n in cite.ordered():
        para(doc, [(f"[{n}]\t", {}), *[(t, dict(i=i)) for t, i in refs[key]]], align="left", size=11, after=4,
             hanging=1.0)
    doc.save(out / "1_Manuscrito_anonimizado.docx")
    stats["refs"] = len(cite.num)
    return stats


def build_title_page(c, kind, label, out):
    doc = fresh_template()
    para(doc, [("PÁGINA DE TÍTULO E INFORMACIÓN DE LOS AUTORES", dict(b=True))], align="center", after=10)
    para(doc, [("Tipo de artículo: ", dict(b=True)), label], align="left", after=10)
    title_block(doc, c)
    para(doc, [("Nombres de autor e información de perfil", dict(b=True))], align="center", after=8)
    for i, a in enumerate(AUTHORS, 1):
        para(doc, [(a["name"].upper(), {}), (str(i), dict(sup=True))], align="center", after=0)
        para(doc, [(str(i), dict(sup=True)), f"{a['position']}. {a['affil']}. {a['group']}."], align="center", after=0)
        para(doc, ["e-mail: " + a["email"]], align="center", after=0)
        para(doc, ["Orcid: " + a["orcid"]], align="center", after=0)
        para(doc, ["CvLAC: " + a["cvlac"]], align="center", after=10)
    corr = next(a for a in AUTHORS if a.get("corresponding"))
    para(doc, [("Autor de correspondencia: ", dict(b=True)), f"{corr['name']}, {corr['email']}."], after=10)
    para(doc, [("Proyecto: ", dict(b=True)), f"Producto derivado del proyecto «{PROJECT}», Universidad de Pamplona, "
               "Colombia."], after=10)
    para(doc, [("Agradecimientos: ", dict(b=True)), ACK], after=10)
    para(doc, [("Conflicto de intereses: ", dict(b=True)), "Los autores declaran que no tienen conflictos de intereses."],
         after=10)
    doc.save(out / "2_Pagina_de_titulo_y_autores.docx")


def export_supplements(stats, out):
    figdir, tabdir = out / "Figuras", out / "Tablas"
    for d in (figdir, tabdir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    for n, path in stats["figures"]:
        shutil.copyfile(path, figdir / f"Figura_{n}{path.suffix.lower()}")
    wb = Workbook()
    wb.remove(wb.active)
    for n, title, header, rows, nota, fuente in stats["tables"]:
        ws = wb.create_sheet(f"Tabla {n}")
        ws.append([f"Tabla {n}. {title}"])
        ws["A1"].font = Font(bold=True)
        ws.append(header)
        for cell in ws[2]:
            cell.font = Font(bold=True)
        for r in rows:
            ws.append(r)
        if nota:
            ws.append([])
            ws.append(["Nota: " + nota])
        ws.append(["Fuente: " + fuente])
        for col in ws.columns:
            ws.column_dimensions[col[1].column_letter].width = 28
            for cell in col:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
    if stats["tables"]:
        wb.save(tabdir / "Tablas_editables.xlsx")


# ---------------------------------------------------------------- forms
def set_sdt(sdt, value):
    """Shows value in a Word content control (dropdown), choosing the matching list item when there is one."""
    pr = sdt.find(qn("w:sdtPr"))
    plc = pr.find(qn("w:showingPlcHdr"))
    if plc is not None:
        pr.remove(plc)
    for item in pr.iter(qn("w:listItem")):
        if (item.get(qn("w:displayText")) or "").strip().lower() == value.lower():
            value = item.get(qn("w:displayText"))
    ts = list(sdt.find(qn("w:sdtContent")).iter(qn("w:t")))
    for t in ts:
        t.text = ""
    ts[0].text = value


def build_license(title, out):
    doc = Document(TPL / "Licencia_Publicacion_Autoria_Compromiso_Etico.docx")
    for p in doc.paragraphs:
        for r in p.runs:
            if "[TÍTULO DEL ARTÍCULO]" in r.text:
                r.text = r.text.replace("[TÍTULO DEL ARTÍCULO]", "«" + title + "»")
    if "«" + title not in "\n".join(p.text for p in doc.paragraphs):
        # the placeholder is split across runs: rewrite the paragraph keeping the first run format
        p = next(p for p in doc.paragraphs if "TÍTULO DEL ARTÍCULO" in p.text)
        text = p.text.replace("[TÍTULO DEL ARTÍCULO]", "«" + title + "»")
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
        p.runs[0].text = text
    table = doc.tables[0]
    while len(table.rows) - 2 < len(AUTHORS):
        table._tbl.append(copy.deepcopy(table.rows[-1]._tr))
    for a, row in zip(AUTHORS, table.rows[2:]):
        for cell, v in zip(row.cells, [a["name"], a["doc_type"], a["doc"]]):
            sdt = next(cell._tc.iter(qn("w:sdt")), None)
            if sdt is not None and v != PENDING:
                set_sdt(sdt, v)
            elif sdt is not None:
                sdt.getparent().remove(sdt)
                set_cell(cell, v, size=11)
            else:
                set_cell(cell, v, size=11)
            if v == PENDING:
                for r in cell.paragraphs[0].runs:
                    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    # signing date, the same as in the AI declaration
    for sdt in doc.element.body.iter(qn("w:sdt")):
        alias = sdt.find(".//" + qn("w:alias"))
        value = {"día": SIGN_DAY, "Mes": SIGN_MONTH, "Año": SIGN_YEAR}.get(alias.get(qn("w:val")) if alias is not None else "")
        if value:
            set_sdt(sdt, value)
    # one signature block per author (the template has one)
    sign = next(p for p in doc.paragraphs if "(firma digital)" in p.text)
    for i, a in enumerate(AUTHORS):
        block = copy.deepcopy(sign._p)
        for t in block.iter(qn("w:t")):
            if t.text == "Nombre:":
                t.text = "Nombre: " + a["name"]
            elif t.text.startswith("Documento:"):
                t.text = f"Documento: {a['doc_type']} {a['doc']}" if a["doc"] != PENDING else "Documento: " + PENDING
            elif t.text == "El (los) cedente (s)" and i:
                t.text = ""
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        sign._p.addprevious(block)
        add_signature(Paragraph(block, sign._parent), signature(a))
    sign._p.getparent().remove(sign._p)
    doc.save(out / "3_Cesion_Derechos_Compromiso_Etico.docx")


def add_signature(paragraph, path):
    """Puts the signature image right before the "(firma digital)" label of a signature block."""
    paragraph.paragraph_format.keep_together = True  # a block never splits across pages
    if not path.exists():
        return
    label = next(r for r in paragraph._p.iter(qn("w:r")) if "(firma digital)" in "".join(t.text for t in r.iter(qn("w:t"))))
    run = paragraph.add_run()
    run.add_picture(str(path), height=Cm(1.4))
    label.addprevious(run._r)


RED = (0.8, 0, 0)


def set_widget(w, value):
    """Fills a text field with the largest font (9 to 6 pt) at which the value fits, wrapping when there is room."""
    if PENDING in value:
        w.text_color = RED
    for size in (9, 8, 7, 6):
        per_line = w.rect.width / (size * 0.5)
        rows = max(1, int(w.rect.height // (size * 1.2)))
        if math.ceil(len(value) / per_line) <= rows:
            break
    if rows > 1:
        w.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
    w.field_value, w.text_fontsize = value, size
    w.update()


def split_line(text, width):
    """Splits text at the last space that leaves the first part within width characters."""
    if len(text) <= width:
        return text, ""
    cut = text.rfind(" ", 0, width)
    return text[:cut], text[cut + 1:]


def build_author_sheets(out):
    for i, a in enumerate(AUTHORS, 1):
        doc = pymupdf.open(TPL / "Ficha_de_Autores.pdf")
        page = doc[0]
        values = {
            "Nombres y apellidos": a["name"],
            "Títulos académicos": a["short_titles"],
            "Institución de vinculación Facultad Escuela Universidad y país": a["affil"],
            "Líneas principales de investigación": a["short_lines"],
            "Teléfonos de contacto oficina personal o móvil": a["phone"],
            "Correos e institucional y personal": a["email"],
            "Ha publicado recientemente Si su respuesta es positiva por favor relacione sus últimas publicaciones dos "
            "años anteriores y principalmente en revistas o adjunte CV actualizado": a["publications"],
        }
        reviewer_rects = []
        for w in list(page.widgets()):
            if w.field_name in values:
                set_widget(w, values[w.field_name])
            elif w.field_name == "Check Box2":  # "¿Le gustaría participar como evaluador?": No (user, 2026-12-17)
                # the on state is named "Sí" (/S#ED), which the widget API cannot set: write /V and /AS directly
                on = "/" + w.button_states()["normal"][-1]
                doc.xref_set_key(w.xref, "V", on)
                doc.xref_set_key(w.xref, "AS", on)
            elif w.field_name in ("Nombre", "Institución", "Correo electrónico"):
                # these fields share names, so one value would repeat in the three blocks: write the text instead
                reviewer_rects.append((w.rect, w.field_name))
                page.delete_widget(w)
        rows = sorted(reviewer_rects, key=lambda rw: rw[0].y0)  # top to bottom: Nombre, Institución, País, Correo
        for k, reviewer in enumerate(REVIEWERS):
            block = rows[4 * k: 4 * k + 4]
            for (rect, _), text in zip(block, reviewer):
                page.insert_textbox(rect, text, fontsize=8, fontname="helv",
                                    color=RED if text == PENDING else (0, 0, 0))
        doc.save(out / f"5_Ficha_de_Autor_{i}_{a['surname']}.pdf", garbage=3, deflate=True)


def build_ai_declaration(title, ia_uso, out):
    doc = pymupdf.open(TPL / "Declaracion_Honestidad_Creativa_IA.pdf")
    p0, p1 = doc[0], doc[1]
    names = [a["name"] for a in AUTHORS]
    title_1, title_2 = split_line(title, 75)
    text = {
        "Fecha": f"{SIGN_DAY}/12/{SIGN_YEAR}",
        "Título del artículo 1": title_1,
        "Título del artículo 2": title_2,
        "Autores 1": ", ".join(names[:2]) + ",",
        "Autores 2": ", ".join(names[2:]),
        "Autores 3": "",
        "utilizaron": "Se usó Claude Code (Anthropic), asistente de inteligencia artificial generativa: " + ia_uso.rstrip(".")
                      + ". Los autores revisaron, corrigieron y verificaron todo el contenido y son responsables de él.",
        "Para constancia de lo anterior se firma en la ciudad de": SIGN_CITY,
        "Texto7": AUTHORS[1]["name"],  # investigator who signs: the representative
        "Texto13": SIGN_YEAR, "Texto14": "12", "Texto15": SIGN_DAY,
        "Texto8": AUTHORS[0]["name"], "Texto9": AUTHORS[2]["name"],
        "Texto16": SIGN_YEAR, "Texto17": "12", "Texto18": SIGN_DAY,
        "Texto19": SIGN_YEAR, "Texto20": "12", "Texto21": SIGN_DAY,
    }
    choices = {"Dropdown1": "Ingeniería Solidaria", "Dropdown3": SIGN_DAY, "Dropdown4": SIGN_MONTH, "Dropdown5": SIGN_YEAR}
    marks = []
    for page in (p0, p1):
        for w in list(page.widgets()):
            n = w.field_name
            if n in text:
                set_widget(w, text[n])
            elif n in choices:
                opts = w.choice_values or []
                value = next(o for o in opts if (o if isinstance(o, str) else o[0]).strip() == choices[n])
                w.field_value = value if isinstance(value, str) else value[0]
                w.update()
            elif n == "Group2":
                # citation style (IEEE) and "SÍ" share one radio group in the form: mark both by hand
                marks.append(w.rect)
                page.delete_widget(w)
    # radios ordered left-to-right, top-to-bottom: APA, IEEE, Vancouver (row 1), SÍ, NO (row 2)
    row1 = sorted([r for r in marks if r.y0 < min(m.y0 for m in marks) + 5], key=lambda r: r.x0)
    row2 = sorted([r for r in marks if r not in row1], key=lambda r: r.x0)
    for rect in (row1[1], row2[0]):
        p0.insert_text(pymupdf.Point(rect.x0 + 4, rect.y1 - 4), "X", fontsize=12, fontname="hebo")
    # signatures: investigator (representative) on page 1, co-investigators top to bottom on page 2
    def sign(page, rect, author):
        if signature(author).exists():
            page.insert_image(rect, filename=str(signature(author)), keep_proportion=True)
    boxes = []
    for page in (p0, p1):
        for w in [w for w in page.widgets() if w.field_name == "FIRMA_af_image"]:
            boxes.append((page, w.rect))
            page.delete_widget(w)  # the empty image button would cover the signature
    boxes.sort(key=lambda pr: (pr[0].number, pr[1].y0))
    for (page, rect), author in zip(boxes, [AUTHORS[1], AUTHORS[0], AUTHORS[2]]):
        sign(page, rect, author)
    # the form has two co-investigator blocks; copy the second one below it for the fourth author
    shift = 205
    block = pymupdf.Rect(72, 195, 532, 275)
    p1.show_pdf_page(block + (0, shift, 0, shift), pymupdf.open(TPL / "Declaracion_Honestidad_Creativa_IA.pdf"), 1,
                     clip=block)
    p1.insert_textbox(pymupdf.Rect(78, 440, 230, 478), AUTHORS[3]["name"], fontsize=9, fontname="helv")
    sign(p1, boxes[-1][1] + (0, shift, 0, shift), AUTHORS[3])
    for name, value in (("Texto19", SIGN_YEAR), ("Texto20", "12"), ("Texto21", SIGN_DAY)):
        rect = next(w.rect for w in p1.widgets() if w.field_name == name) + (0, shift, 0, shift)
        p1.insert_textbox(rect + (0, 8, 0, 8), value, fontsize=9, fontname="helv", align=1)
    doc.save(out / "4_Declaracion_Honestidad_Creativa_IA.pdf", garbage=3, deflate=True)


# ---------------------------------------------------------------- main
def main():
    report = []
    for kind, module, label in ARTICLES:
        c = importlib.import_module(module)
        validate(c, kind)
        out = BASE / kind
        out.mkdir(parents=True, exist_ok=True)
        stats = build_manuscript(c, kind, out)
        if not 6000 <= stats["body"] <= 8000:
            raise ValueError(f"{kind}: body has {stats['body']} words (journal range 6000-8000)")
        build_title_page(c, kind, label, out)
        export_supplements(stats, out)
        build_license(c.TITULO, out)
        build_ai_declaration(c.TITULO, c.IA_USO, out)
        build_author_sheets(out)
        report.append(f"{kind}: {stats['body']} words, {stats['refs']} references, {len(stats['tables'])} tables, "
                      f"{len(stats['figures'])} figures")
    print("\n".join(report))


if __name__ == "__main__":
    main()
