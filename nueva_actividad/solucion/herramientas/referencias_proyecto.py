"""Fetch and normalize the metadata of the project article's references.

Usage: python referencias_proyecto.py <solucion dir>
Reads the DOI list below, queries Crossref (DataCite for Mendeley, Zenodo and arXiv DOIs)
and writes datos/referencias_proyecto.json. Web pages without DOI are added by hand in WEB.
Every key is the one used as [@key] in contenido_proyecto.py.
"""
import json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(sys.argv[1])
UA = {"User-Agent": "biocafe-article-refs/1.0"}

DOIS = {
    # problem domain
    "talhinhas2017": "10.1111/mpp.12512",
    "avelino2015": "10.1007/s12571-015-0446-9",
    "ramirez2021": "10.15517/rac.v45i2.47775",
    "tuelher2014": "10.1016/j.cropro.2013.09.011",
    "aristizabal2022": "10.3390/agronomy12051134",
    # deep learning for plant disease
    "mohanty2016": "10.3389/fpls.2016.01419",
    "ferentinos2018": "10.1016/j.compag.2018.01.009",
    "barbedo2018": "10.1016/j.biosystemseng.2018.05.013",
    "esgario2020": "10.1016/j.compag.2019.105162",
    "chavarro2023": "10.3390/app13074565",
    "adelaja2025": "10.3390/agriengineering7010013",
    "bidarakundi2025": "10.1109/jsen.2024.3498050",
    "ahmad2023": "10.1109/access.2023.3240100",
    "wu2023": "10.34133/plantphenomics.0038",
    "geirhos2020": "10.1038/s42256-020-00257-z",
    "kapoor2023": "10.1016/j.patter.2023.100804",
    # datasets
    "parragaalava2019": "10.1016/j.dib.2019.104414",
    "rocole2019data": "10.17632/c5yvn32dzg.2",
    "decafia2026": "10.5281/zenodo.19931904",
    "silva2020data": "10.17632/vfxf4trtcg.5",
    "bracol2019data": "10.17632/yy2k5y8mxg.1",
    "jepkoech2021": "10.1016/j.dib.2021.107142",
    "jmuben2021data": "10.17632/t2r6rszp5c",
    "jmuben2_2021data": "10.17632/tgv3zb82nd",
    "arocatrujillo2025": "10.1016/j.dib.2025.111421",
    # models and training
    "deng2009": "10.1109/CVPR.2009.5206848",
    "tan2019": "10.48550/arXiv.1905.11946",
    "sandler2018": "10.1109/CVPR.2018.00474",
    "szegedy2016": "10.1109/CVPR.2016.308",
    "kingma2014": "10.48550/arXiv.1412.6980",
    "guo2017": "10.48550/arXiv.1706.04599",
    "abadi2016": "10.48550/arXiv.1603.04467",
    # parallel and distributed computing
    "nickolls2008": "10.1145/1365490.1365500",
    "bennun2019": "10.1145/3320060",
    "romerosandi2024": "10.29375/25392115.5054",
    # edge and mobile deployment
    "jacob2018": "10.1109/CVPR.2018.00286",
    "khan2023": "10.3389/fpls.2023.1308528",
    "bordinyamashita2023": "10.1016/j.atech.2023.100183",
    "duhan2025": "10.1016/j.cpb.2025.100459",
}

WEB = {
    "litert": {"tipo": "web", "autores": [{"family": "Google AI Edge", "given": ""}], "titulo": "LiteRT overview",
               "contenedor": "Google AI Edge documentation", "anio": 2026, "url": "https://ai.google.dev/edge/litert",
               "accedido": "Nov. 20, 2026"},
    "camerax": {"tipo": "web", "autores": [{"family": "Android Developers", "given": ""}], "titulo": "CameraX overview",
                "contenedor": "Android Developers documentation", "anio": 2026,
                "url": "https://developer.android.com/media/camera/camerax", "accedido": "Nov. 20, 2026"},
}

def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(re.sub(r"[\x00-\x1f]", " ", r.read().decode("utf8")))
        except Exception:
            if attempt == 2: raise
            time.sleep(2)

def clean(text):
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text or "")).strip()
    return re.sub(r"\(\s+", "(", re.sub(r"\s+([:;,.)])", r"\1", text))

def crossref(doi):
    m = get(f"https://api.crossref.org/works/{doi}")["message"]
    kind = {"journal-article": "articulo", "proceedings-article": "congreso"}.get(m["type"], m["type"])
    return {"tipo": kind, "doi": m["DOI"].lower() if not doi.startswith("10.1109/CVPR") else doi,
            "titulo": clean(m["title"][0]),
            "autores": [{"family": a.get("family", a.get("name", "")), "given": a.get("given", "")} for a in m.get("author", [])],
            "contenedor": clean((m.get("container-title") or [""])[0]), "editorial": m.get("publisher", ""),
            "anio": m["issued"]["date-parts"][0][0], "volumen": m.get("volume", ""), "numero": m.get("issue", ""),
            "paginas": m.get("page", ""), "articulo": m.get("article-number", "")}

def datacite(doi):
    a = get(f"https://api.datacite.org/dois/{doi}")["data"]["attributes"]
    pub = a["publisher"] if isinstance(a["publisher"], str) else a["publisher"].get("name", "")
    authors = []
    for c in a["creators"]:
        fam = c.get("familyName") or c["name"].split(",")[0]
        authors.append({"family": fam.strip(), "given": (c.get("givenName") or "").strip()})
    return {"tipo": "preprint" if pub == "arXiv" else "dataset", "doi": doi, "titulo": clean(a["titles"][0]["title"]),
            "autores": authors, "contenedor": pub, "editorial": pub, "anio": int(a["publicationYear"]),
            "version": a.get("version") or ""}

def main():
    refs = {}
    for k, doi in DOIS.items():
        r = datacite(doi) if doi.startswith(("10.17632", "10.5281", "10.48550")) else crossref(doi)
        r["url"] = f"https://doi.org/{r['doi']}"
        refs[k] = r
        print(k, "|", r["tipo"], "|", r["titulo"][:70])
    # Crossref has no volume for this record; OpenAlex and the DOI itself (rac.v45i2) give vol. 45, no. 2.
    refs["ramirez2021"].update(volumen="45", numero="2")
    # Crossref stores the last three ImageNet authors with the full name in "given"; use the paper's byline.
    refs["deng2009"]["autores"] = [{"family": f, "given": g} for f, g in (
        ("Deng", "Jia"), ("Dong", "Wei"), ("Socher", "Richard"), ("Li", "Li-Jia"), ("Li", "Kai"), ("Fei-Fei", "Li"))]
    refs.update(WEB)
    out = ROOT / "datos" / "referencias_proyecto.json"
    json.dump(refs, open(out, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("written", out, len(refs))

if __name__ == "__main__":
    main()
