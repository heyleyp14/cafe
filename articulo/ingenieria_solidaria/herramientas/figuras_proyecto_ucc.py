"""Figures of the BioCafe article for Ingeniería Solidaria (PNG, 300 dpi, at most 500 KB each).

Usage: .venv/bin/python articulo/ingenieria_solidaria/herramientas/figuras_proyecto_ucc.py
Reuses the figure functions of nueva_actividad/solucion/herramientas/generar_articulo_proyecto.py
(architecture, versions, confusion) and adds two figures drawn from ml/outputs/.
"""
import json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SOL = REPO / "nueva_actividad" / "solucion"
OUT = REPO / "articulo" / "ingenieria_solidaria" / "figuras" / "proyecto"

_argv = sys.argv
sys.argv = [_argv[0], str(SOL), str(REPO)]   # the module reads its paths from argv at import time
sys.path.insert(0, str(SOL / "herramientas"))
import generar_articulo_proyecto as G
sys.argv = _argv

import matplotlib.pyplot as plt
from PIL import Image

MAX_BYTES = 500 * 1024


def fig_curvas(path):
    h = json.load(open(REPO / "ml/outputs/final/history.json"))
    head, fine = h["head"], h["finetune"]
    n1, n2 = len(head["loss"]), len(fine["loss"])
    tr = head["loss"] + fine["loss"]; va = head["val_loss"] + fine["val_loss"]
    ep = list(range(1, n1 + n2 + 1))
    fig, ax = plt.subplots(figsize=(3.45, 2.3), dpi=300)
    ax.plot(ep, tr, color=G.BLUE, lw=1.0, label="Entrenamiento")
    ax.plot(ep, va, color=G.ORANGE, lw=1.0, label="Validación")
    ax.axvline(n1 + 0.5, color="#666666", lw=0.6, ls="--")
    ax.text(n1 + 0.8, max(tr + va) * 0.97, "ajuste fino de toda la base", fontsize=5.5, family="serif", va="top")
    ax.text(n1 / 2 + 0.5, max(tr + va) * 0.97, "cabeza", fontsize=5.5, family="serif", va="top", ha="center")
    ax.set_xlabel("Época", fontsize=6.5, family="serif"); ax.set_ylabel("Pérdida", fontsize=6.5, family="serif")
    ax.tick_params(labelsize=6); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=5.8, frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.8), prop={"family": "serif", "size": 5.8})
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def fig_duda(path):
    sw = json.load(open(REPO / "ml/outputs/cv/regla_duda.json"))["sweep"]
    m = [s["margin"] for s in sw]
    fig, ax = plt.subplots(figsize=(3.45, 2.3), dpi=300)
    ax.plot(m, [s["arana_roja_precision_affirmed"] for s in sw], color=G.BLUE, lw=1.0, marker="o", ms=2.5,
            label="Precisión de «arañita roja» afirmada")
    ax.plot(m, [s["arana_roja_recall_affirmed"] for s in sw], color=G.ORANGE, lw=1.0, marker="s", ms=2.5,
            label="Recall de «arañita roja» afirmada")
    ax.plot(m, [s["doubt_fraction"] for s in sw], color=G.GREEN, lw=1.0, marker="^", ms=2.5,
            label="Fracción de imágenes en duda")
    ax.axvline(0.4, color="#666666", lw=0.6, ls="--")
    ax.text(0.41, 0.02, "margen elegido (0,4)", fontsize=5.5, family="serif")
    ax.set_xlabel("Margen p₁ − p₂", fontsize=6.5, family="serif"); ax.set_ylim(0, 1.05)
    ax.tick_params(labelsize=6); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=5.5, frameon=False, loc="upper right", prop={"family": "serif", "size": 5.5})
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def fig_app(path):
    im = Image.open(SOL / "figuras_proyecto" / "app.png").convert("RGB")
    im.save(path, dpi=(300.1, 300.1), optimize=True)


def finalize(path):
    """Write 300 dpi metadata and shrink below 500 KB (quantize, then resize) if needed."""
    im = Image.open(path).convert("RGB")
    im.save(path, dpi=(300.1, 300.1), optimize=True)
    scale = 1.0
    while path.stat().st_size > MAX_BYTES:
        q = Image.open(path).convert("RGB").quantize(colors=128)
        q.save(path, dpi=(300.1, 300.1), optimize=True)
        if path.stat().st_size <= MAX_BYTES: break
        scale *= 0.9
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        im.save(path, dpi=(300.1, 300.1), optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    G.fig_arquitectura(OUT / "arquitectura.png")
    G.fig_versiones(OUT / "versiones.png")
    G.fig_confusion(OUT / "confusion.png")
    fig_app(OUT / "app.png")
    fig_curvas(OUT / "curvas.png")
    fig_duda(OUT / "duda.png")
    for p in sorted(OUT.glob("*.png")):
        finalize(p)
        im = Image.open(p)
        print(p.name, im.size, im.info.get("dpi"), p.stat().st_size, "bytes")
