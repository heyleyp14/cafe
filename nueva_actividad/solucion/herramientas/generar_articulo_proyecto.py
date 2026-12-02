"""Build the IEEE article about the whole BioCafe project, with the same layout as the review article.

Usage: python generar_articulo_proyecto.py <solucion dir> <repository root>
Reads herramientas/contenido_proyecto.py and datos/referencias_proyecto.json.
Writes:
  Articulo_IEEE_BioCafe_Proyecto.docx
  figuras_proyecto/*.png
"""
import json, re, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.shared import Inches, Pt

ROOT = Path(sys.argv[1]); REPO = Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "herramientas"))
import contenido_proyecto as C

REFS = json.load(open(ROOT / "datos" / "referencias_proyecto.json", encoding="utf8"))
FIG_DIR = ROOT / "figuras_proyecto"
FONT = "Times New Roman"
CITE = re.compile(r"\[(@[^\]]+)\]")
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
COL_WIDTH = 3.5  # inches: (8.5 - 2 * 0.625 - 0.25) / 2

# ---------------------------------------------------------------- citation order
def blocks_in_order():
    """Every text that can hold a citation, in reading order (tables where they appear)."""
    for _, blocks in C.SECCIONES:
        for b in blocks:
            if isinstance(b, str): yield b
            elif b[0] == "tabla":
                t = C.TABLAS[b[1]]
                for row in t["filas"]:
                    for v in row: yield str(v)
                yield t.get("nota", "")

def citation_order():
    order = []
    for text in blocks_in_order():
        for group in CITE.findall(text):
            for k in re.findall(r"@([\w-]+)", group):
                if k not in order: order.append(k)
    missing, unknown = set(REFS) - set(order), set(order) - set(REFS)
    assert not missing and not unknown, (missing, unknown)
    return {k: i + 1 for i, k in enumerate(order)}

NUM = citation_order()

def cite_text(text):
    def rep(m):
        nums = sorted(NUM[k] for k in re.findall(r"@([\w-]+)", m.group(1)))
        return "[" + "], [".join(map(str, nums)) + "]"
    return CITE.sub(rep, text)

# ---------------------------------------------------------------- IEEE reference text
def initials(given):
    parts = [p for p in re.split(r"\s+", given.replace(".", ". ").strip()) if p]
    return " ".join(p if p.endswith(".") else "-".join(q[0] + "." for q in p.split("-") if q) for p in parts)

def ieee_authors(r):
    names = [f"{initials(a['given'])} {a['family']}".strip() for a in r["autores"]]
    if len(names) > 6: return names[0] + " et al."
    if len(names) == 1: return names[0]
    return ", ".join(names[:-1]) + (", and " if len(names) > 2 else " and ") + names[-1]

def locator(r):
    loc = []
    if r.get("volumen"): loc.append(f"vol. {r['volumen']}")
    if r.get("numero"): loc.append(f"no. {r['numero']}")
    pages, art = r.get("paginas", ""), r.get("articulo", "")
    if pages and "-" in pages: loc.append("pp. " + pages.replace("-", "–"))
    elif art or pages: loc.append(f"Art. no. {art or pages}")
    return loc

def ieee_runs(r):
    """List of (text, italic) runs and the trailing link (url, text) of one reference."""
    a, t = ieee_authors(r), r["titulo"]
    kind = r["tipo"]
    if kind == "articulo":
        tail = ", ".join(locator(r) + [str(r["anio"])])
        return [(f"{a}, “{t},” ", False), (r["contenedor"], True), (f", {tail}, doi: ", False)], (r["url"], r["doi"])
    if kind == "congreso":
        tail = ", ".join([str(r["anio"])] + locator(r))
        return [(f"{a}, “{t},” in ", False), ("Proc. " + r["contenedor"], True), (f", {tail}, doi: ", False)], (r["url"], r["doi"])
    if kind == "preprint":
        arxiv = r["doi"].split("arXiv.")[-1]
        return [(f"{a}, “{t},” ", False), (f"arXiv:{arxiv}", True), (f", {r['anio']}, doi: ", False)], (r["url"], r["doi"])
    if kind == "dataset":
        return [(f"{a}, “{t},” {r['contenedor']}, {r['anio']}. [Dataset]. doi: ", False)], (r["url"], r["doi"])
    if kind == "web":
        return [(f"{a}, “{t},” ", False), (r["contenedor"], True),
                (f". Accessed: {r['accedido']}. [Online]. Available: ", False)], (r["url"], r["url"])
    raise ValueError(kind)

# ---------------------------------------------------------------- docx helpers
def set_font(run, size=None, bold=None, italic=None, small_caps=None):
    run.font.name = FONT
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    if size: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    if small_caps is not None: run.font.small_caps = small_caps

def para(doc, text="", size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=None, before=0, after=0, keep=False, **fmt):
    p = doc.add_paragraph(); p.alignment = align
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), 1.0
    if indent is not None: pf.first_line_indent = Inches(indent)
    if keep: pf.keep_with_next = True
    if text: set_font(p.add_run(text), size, **fmt)
    return p

def add_hyperlink(p, url, text, size):
    r_id = p.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), r_id)
    run = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    for tag, val in (("w:rFonts", None), ("w:color", "1F4E99"), ("w:u", "single"), ("w:sz", str(int(size * 2)))):
        e = OxmlElement(tag)
        if tag == "w:rFonts":
            for at in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): e.set(qn(at), FONT)
        else: e.set(qn("w:val"), val)
        rpr.append(e)
    t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve")
    run.append(rpr); run.append(t); h.append(run); p._p.append(h)

def set_columns(section, num, space=0.25):
    cols = section._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols"); section._sectPr.append(cols)
    cols.set(qn("w:num"), str(num)); cols.set(qn("w:space"), str(int(space * 1440)))

def page_setup(section, top=0.75, bottom=1.0, side=0.625):
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin, section.bottom_margin = Inches(top), Inches(bottom)
    section.left_margin = section.right_margin = Inches(side)

def cell_shade(cell, hex_color):
    tcpr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_color); tcpr.append(shd)

def table(doc, header, rows, widths, size=7, header_fill="D9E2F3"):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = OxmlElement("w:tblHeader"); hdr.set(qn("w:val"), "true"); t.rows[0]._tr.get_or_add_trPr().append(hdr)
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; cell_shade(c, header_fill)
        set_font(c.paragraphs[0].add_run(h), size, bold=True); c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        bold = str(row[0]) == "Total"
        for i, v in enumerate(row):
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            set_font(p.add_run(cite_text(str(v))), size, bold=bold)
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(layout)
    for i, w in enumerate(widths): t.columns[i].width = Inches(w)
    for row in t.rows:
        trpr = row._tr.get_or_add_trPr(); trpr.append(OxmlElement("w:cantSplit"))
        for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    return t

def equation(doc, text, number):
    p = para(doc, before=3, after=3, align=WD_ALIGN_PARAGRAPH.LEFT)
    tabs = p.paragraph_format.tab_stops
    tabs.add_tab_stop(Inches(COL_WIDTH / 2), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Inches(COL_WIDTH - 0.05), WD_TAB_ALIGNMENT.RIGHT)
    set_font(p.add_run("\t" + text), 9.5, italic=True); set_font(p.add_run(f"\t({number})"), 10)

# ---------------------------------------------------------------- figures
BLUE, ORANGE, GREEN = "#1F4E99", "#B26B00", "#1B6B3A"

def box(ax, x, y, w, h, text, fc, ec, size=6):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=0.7))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, family="serif")

def arrow(ax, x1, y1, x2, y2, text=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=0.7, color="#333333"))
    if text: ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.18, text, ha="center", va="bottom", fontsize=5.2,
                     family="serif", style="italic")

def fig_arquitectura(path):
    fig, ax = plt.subplots(figsize=(4.8, 5.2), dpi=300); ax.axis("off"); ax.set_xlim(0, 10.6); ax.set_ylim(-0.3, 12.2)
    ax.text(2.5, 11.6, "Entrenamiento\n(Python, TensorFlow, nube)", ha="center", va="center", fontsize=7.5, family="serif",
            weight="bold", color=BLUE)
    ax.text(8.1, 11.6, "Aplicación\n(Kotlin, teléfono, sin red)", ha="center", va="center", fontsize=7.5, family="serif",
            weight="bold", color=GREEN)
    left = ["RoCoLe, DECAFIA y BRACOL\n(datos públicos)", "Deduplicación MD5 y dHash;\npartición 70/15/15",
            "EfficientNet-B0 (ImageNet)\nentrenada en GPU T4", "Selección con BRACOL;\nprueba única en JMuBEN",
            "Conversión a TFLite\nfloat32 y paridad"]
    right = ["Cámara (CameraX)\no galería", "Redimensionado\na 224 × 224", "Inferencia LiteRT\ncon 4 hilos",
             "Umbral τ = 0,60\ny regla de duda", "Clase, top-3 y\nficha informativa"]
    ys = [10.0, 7.9, 5.8, 3.7, 1.6]
    for y, t in zip(ys, left): box(ax, 2.5, y, 4.6, 1.5, t, "#EEF3FA", BLUE, 7)
    for y, t in zip(ys, right): box(ax, 8.1, y, 4.2, 1.5, t, "#EAF5EE", GREEN, 7)
    for col in (2.5, 8.1):
        for y1, y2 in zip(ys, ys[1:]): arrow(ax, col, y1 - 0.8, col, y2 + 0.8)
    ax.plot([4.85, 5.4, 5.4], [1.6, 1.6, 5.8], lw=1.0, color=ORANGE)
    ax.annotate("", xy=(5.95, 5.8), xytext=(5.4, 5.8), arrowprops=dict(arrowstyle="->", lw=1.0, color=ORANGE))
    ax.text(5.4, 0.2, "model.tflite dentro del APK", ha="center", fontsize=6.5, family="serif", style="italic", color=ORANGE)
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def fig_versiones(path):
    models = ["v1\nMobileNetV2", "v2\nMobileNetV2", "v2\nEfficientNet-B0", "v3\nEfficientNet-B0"]
    bracol = [0.626, 0.7313, 0.8494, 0.8637]
    jmuben = [0.5895, None, 0.7658, 0.7806]  # only the shipped models were evaluated on JMuBEN
    fig, ax = plt.subplots(figsize=(3.45, 2.1), dpi=300)
    x = range(len(models)); w = 0.36
    ax.bar([i - w / 2 for i in x], bracol, w, color=BLUE, label="BRACOL (selección)")
    jx = [i + w / 2 for i, v in zip(x, jmuben) if v is not None]
    ax.bar(jx, [v for v in jmuben if v is not None], w, color=ORANGE, label="JMuBEN (prueba final)")
    for i, v in zip(x, bracol): ax.text(i - w / 2, v + 0.01, f"{v:.2f}".replace(".", ","), ha="center", fontsize=5.5, family="serif")
    for i, v in zip(jx, [v for v in jmuben if v is not None]):
        ax.text(i, v + 0.01, f"{v:.2f}".replace(".", ","), ha="center", fontsize=5.5, family="serif")
    ax.text(1 + w / 2, 0.47, "no\nevaluado", ha="center", fontsize=5, family="serif", color="#666666")
    ax.set_xticks(list(x)); ax.set_xticklabels(models, fontsize=5.8, family="serif")
    ax.set_ylim(0.4, 0.95); ax.set_ylabel("F1 macro", fontsize=6.5, family="serif"); ax.tick_params(axis="y", labelsize=6)
    ax.spines[["top", "right"]].set_visible(False); ax.legend(fontsize=5.8, frameon=False, loc="upper left", prop={"family": "serif", "size": 5.8})
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def fig_confusion(path):
    m = [[13, 0, 6, 3], [0, 91, 2, 0], [8, 1, 190, 4], [3, 0, 7, 228]]  # docs/resultados.md, internal test
    labels = ["Arañita\nroja", "Minador", "Roya", "Sana"]
    fig, ax = plt.subplots(figsize=(2.9, 2.5), dpi=300)
    norm = [[v / sum(r) for v in r] for r in m]
    ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, str(m[i][j]), ha="center", va="center", fontsize=7, family="serif",
                    color="white" if norm[i][j] > 0.6 else "black")
    ax.set_xticks(range(4)); ax.set_yticks(range(4))
    ax.set_xticklabels(labels, fontsize=6, family="serif"); ax.set_yticklabels(labels, fontsize=6, family="serif")
    ax.set_xlabel("Predicción", fontsize=6.5, family="serif"); ax.set_ylabel("Clase real", fontsize=6.5, family="serif")
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def fig_app(path):
    shots = [Image.open(REPO / "docs/landing-detector-hojas-cafe/public" / n).convert("RGB")
             for n in ("app-inicio-v3.png", "app-resultado-v3.png")]
    w, h = shots[0].size; gap = 60
    out = Image.new("RGB", (2 * w + gap, h), "white")
    for i, s in enumerate(shots): out.paste(s.resize((w, h)), (i * (w + gap), 0))
    out.thumbnail((1400, 1400)); out.save(path)

def build_figures():
    FIG_DIR.mkdir(exist_ok=True)
    paths = {k: FIG_DIR / f"{k}.png" for k in C.FIGURAS}
    fig_arquitectura(paths["arquitectura"]); fig_versiones(paths["versiones"])
    fig_confusion(paths["confusion"]); fig_app(paths["app"])
    return paths

FIG_WIDTH = {"arquitectura": 3.4, "versiones": 3.3, "confusion": 2.6, "app": 3.0}

# ---------------------------------------------------------------- article
def build_article(out, figs):
    doc = Document(); s0 = doc.sections[0]; page_setup(s0)
    st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(10)
    para(doc, C.TITULO, 22, WD_ALIGN_PARAGRAPH.CENTER, after=10)
    for name in C.AUTORES:
        p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER); set_font(p.add_run(name), 11)
        set_font(p.add_run(f"  ·  C.C. {C.IDENTIFICACION[name]}"), 9)
        p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=2); add_hyperlink(p, "mailto:" + C.CORREO[name], C.CORREO[name], 9)
    para(doc, "", after=2)
    for line in C.AFILIACION: para(doc, line, 10, WD_ALIGN_PARAGRAPH.CENTER, italic=True)
    para(doc, "", after=6)
    body = doc.add_section(WD_SECTION.CONTINUOUS); page_setup(body); set_columns(body, 2)

    def labeled(label, text):
        p = para(doc, after=4); set_font(p.add_run(label), 9, bold=True, italic=True); set_font(p.add_run(text), 9, bold=True)
    labeled("Resumen—", C.RESUMEN)
    labeled("Palabras clave—", C.PALABRAS_CLAVE)
    labeled("Abstract—", C.ABSTRACT)
    labeled("Index Terms—", C.INDEX_TERMS)

    tcount = fcount = 0
    for si, (title, blocks) in enumerate(C.SECCIONES):
        para(doc, f"{ROMAN[si]}. {title}", 10, WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, small_caps=True, keep=True)
        for b in blocks:
            if isinstance(b, str):
                para(doc, cite_text(b), 10, indent=0.15)
            elif b[0] == "sub":
                para(doc, b[1], 10, WD_ALIGN_PARAGRAPH.LEFT, before=4, after=2, italic=True, keep=True)
            elif b[0] == "ecuacion":
                equation(doc, b[1], b[2])
            elif b[0] == "tabla":
                tcount += 1; t = C.TABLAS[b[1]]
                para(doc, f"Tabla {ROMAN[tcount - 1]}", 8, WD_ALIGN_PARAGRAPH.CENTER, before=6, small_caps=True, keep=True)
                para(doc, t["titulo"], 8, WD_ALIGN_PARAGRAPH.CENTER, after=3, small_caps=True, keep=True)
                table(doc, t["encabezado"], t["filas"], t["anchos"])
                para(doc, cite_text(t["nota"]), 7, WD_ALIGN_PARAGRAPH.LEFT, before=2, after=6)
            elif b[0] == "figura":
                fcount += 1
                p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, keep=True)
                p.add_run().add_picture(str(figs[b[1]]), width=Inches(FIG_WIDTH[b[1]]))
                para(doc, f"Fig. {fcount}. {C.FIGURAS[b[1]]}", 8, WD_ALIGN_PARAGRAPH.JUSTIFY, after=6)
    para(doc, "Referencias", 10, WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, small_caps=True, keep=True)
    for k in sorted(NUM, key=NUM.get):
        runs, (url, text) = ieee_runs(REFS[k])
        p = para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, after=1)
        p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.3)
        set_font(p.add_run(f"[{NUM[k]}]\t"), 8)
        for txt, it in runs: set_font(p.add_run(txt), 8, italic=it)
        add_hyperlink(p, url, text, 8); set_font(p.add_run("."), 8)
    doc.save(out)

if __name__ == "__main__":
    figs = build_figures()
    out = ROOT / "Articulo_IEEE_BioCafe_Proyecto.docx"
    build_article(out, figs)
    print("written", out, "| references:", len(NUM), "| tables:", len(C.TABLAS), "| figures:", len(figs))
