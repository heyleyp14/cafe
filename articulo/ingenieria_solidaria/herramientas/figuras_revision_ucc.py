"""Genera las figuras de la revisión sistemática (Ingeniería Solidaria) a 300 dpi.

Uso: .venv/bin/python articulo/ingenieria_solidaria/herramientas/figuras_revision_ucc.py
Lee nueva_actividad/solucion/datos/referencias_revision_ucc.json y las cifras del flujo de contenido_revision_ucc.py.
Escribe en articulo/ingenieria_solidaria/figuras/revision/.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "nueva_actividad" / "solucion" / "herramientas"))
import contenido_revision_ucc as C  # noqa: E402

OUT = REPO / "articulo" / "ingenieria_solidaria" / "figuras" / "revision"
OUT.mkdir(parents=True, exist_ok=True)
DPI = 300
AZUL, NARANJA, GRIS, TEXTO = "#2B6CB0", "#D9822B", "#8A94A0", "#1F2933"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": TEXTO, "axes.edgecolor": GRIS,
                     "axes.labelcolor": TEXTO, "xtick.color": TEXTO, "ytick.color": TEXTO})
F = C.FLUJO
NOMBRES = {"C1": "C1 Plagas y enfermedades", "C2": "C2 Detección temprana", "C3": "C3 Conjuntos de datos",
           "C4": "C4 Clasificación con CNN", "C5": "C5 Generalización en campo", "C6": "C6 Entrenamiento paralelo",
           "C7": "C7 Inferencia móvil y borde", "C8": "C8 Sistemas distribuidos y federados"}


def caja(ax, x, y, w, h, texto, color="#EAF1F8", borde=AZUL, negrita=False, size=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=color, ec=borde, lw=1.1))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=size, fontweight="bold" if negrita else "normal",
            linespacing=1.25)


def flecha(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=TEXTO, lw=1.1))


def figura_flujo():
    fig, ax = plt.subplots(figsize=(6.6, 7.4), dpi=DPI)
    ax.set_xlim(0, 12)
    ax.set_ylim(2.8, 16)
    ax.axis("off")
    # etapas
    for y, nombre in [(13.9, "Identificación"), (10.4, "Cribado"), (7.7, "Elegibilidad"), (4.4, "Inclusión")]:
        ax.text(0.05, y, nombre, rotation=90, ha="center", va="center", fontsize=8.5, fontweight="bold", color=AZUL)
    X, W = 1.0, 5.6
    XD, WD = 7.2, 4.6
    caja(ax, X, 14.0, 2.7, 1.5, f"Crossref, 27/10/2026\n{F['crossref_registros']} registros\n+ {F['crossref_previa']} búsqueda previa", size=7.5)
    caja(ax, X + 2.9, 14.0, 2.7, 1.5, f"Scopus, 31/10/2026\n{F['scopus_registros']} registros", size=7.5)
    caja(ax, X, 12.0, W, 1.4, f"Registros identificados\nn = {F['identificados']}", negrita=True)
    caja(ax, XD, 11.9, WD, 1.6, f"Duplicados eliminados\nn = {F['duplicados']}\n(Crossref {F['dup_crossref']}, Scopus {F['dup_scopus']},\nentre fuentes {F['dup_entre_fuentes']})", color="#F7EBDD", borde=NARANJA, size=8)
    caja(ax, X, 9.9, W, 1.3, f"Registros únicos\nn = {F['unicos']}", negrita=True)
    caja(ax, XD, 9.6, WD, 1.9, f"Excluidos por título,\nrevista y año (Crossref)\nn = {F['excl_titulo']}", color="#F7EBDD", borde=NARANJA, size=8)
    caja(ax, X, 7.5, W, 1.5, f"Evaluados por resumen\ny alcance\nn = {F['evaluados']}", negrita=True)
    caja(ax, XD, 6.4, WD, 3.0, f"Excluidos\nn = {F['excluidos']}\nSin resumen recuperable: {F['excl_sin_resumen']}\nRedundantes o fuera del\nalcance de clasificación: {F['excl_redundantes']}\nFuera del alcance (Scopus): {F['excl_alcance_scopus']}", color="#F7EBDD", borde=NARANJA, size=8)
    caja(ax, X, 3.3, W, 2.2, f"Estudios incluidos\nn = {F['incluidos']}\nCrossref: {F['incl_crossref']}\nScopus: {F['incl_scopus']}", color="#E3F1E8", borde="#2F855A", negrita=True)
    flecha(ax, X + 1.35, 14.0, X + 1.35, 13.4)
    flecha(ax, X + 4.25, 14.0, X + 4.25, 13.4)
    flecha(ax, X + W / 2, 12.0, X + W / 2, 11.2)
    flecha(ax, X + W, 12.7, XD, 12.7)
    flecha(ax, X + W / 2, 9.9, X + W / 2, 9.0)
    flecha(ax, X + W, 10.55, XD, 10.55)
    flecha(ax, X + W / 2, 7.5, X + W / 2, 5.5)
    flecha(ax, X + W, 8.2, XD, 8.2)
    fig.savefig(OUT / "flujo_seleccion.png", dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def figura_anios():
    anios = list(range(2022, 2027))
    cross = [sum(1 for v in C._FUENTES.values() if v["year"] == a and v["source"] == "crossref") for a in anios]
    scop = [sum(1 for v in C._FUENTES.values() if v["year"] == a and v["source"] == "scopus") for a in anios]
    fig, ax = plt.subplots(figsize=(6.0, 3.4), dpi=DPI)
    ax.bar([str(a) for a in anios], cross, color=AZUL, label="Hallados en Crossref")
    ax.bar([str(a) for a in anios], scop, bottom=cross, color=NARANJA, label="Añadidos por Scopus")
    for i, (a, b) in enumerate(zip(cross, scop)):
        ax.text(i, a + b + 0.5, str(a + b), ha="center", fontsize=9, fontweight="bold")
    ax.set_ylabel("Número de estudios")
    ax.set_xlabel("Año de publicación (2026 hasta el 31 de octubre)")
    ax.set_ylim(0, max(a + b for a, b in zip(cross, scop)) + 4)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "publicaciones_por_anio.png", dpi=DPI, facecolor="white")
    plt.close(fig)


def figura_constructos():
    cs = list(C.POR_CONSTRUCTO)
    valores = [C.POR_CONSTRUCTO[c] for c in cs]
    fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=DPI)
    ax.barh([NOMBRES[c] for c in cs][::-1], valores[::-1], color=AZUL)
    for i, v in enumerate(valores[::-1]):
        ax.text(v + 0.4, i, str(v), va="center", fontsize=9, fontweight="bold")
    ax.set_xlabel("Número de estudios (n = 72)")
    ax.set_xlim(0, max(valores) + 4)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "articulos_por_constructo.png", dpi=DPI, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    figura_flujo()
    figura_anios()
    figura_constructos()
    for f in sorted(OUT.glob("*.png")):
        print(f.relative_to(REPO), f.stat().st_size // 1024, "KB")
