# -*- coding: utf-8 -*-
"""quadro-fabricante-pdf — gera e valida o documento de quadro para o fabricante (PDF na marca configurada).

Uso:  python scripts/quadro-fabricante-pdf.py PASTA   (Python do .venv da squad)

PASTA contém:
  meta.py        META (capa, assinaturas, código) no formato do gerador da skill; caminhos relativos a PASTA
  contrato.html  HTML-contrato com as classes da skill (padrão: as 11 seções do padrão-ouro)
  figuras/       PNG/JPG referenciados por data-src (desenhos do diagramas_eletricos + render)

O gerador OFICIAL da skill é importado, nunca copiado (R18.19). Depois da geração, valida:
tokens proibidos, glifos fora da fonte, texto fora da margem, título órfão e ocupação de cada página
(página interna abaixo de 45% de uso é sinal de figura mal posicionada, R28.10). Grava conferir-paginas.png.
Sai com código 1 se houver erro de validação.
"""
import glob
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / ".claude" / "skills" / "mvc-relatorio-tecnico"
TEMPL = SKILL / "TEMPLATES"


def carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def validar(pdf_path, hp):
    import pdfplumber
    erros, avisos = [], []
    with pdfplumber.open(pdf_path) as pdf:
        W, H = pdf.pages[0].width, pdf.pages[0].height
        n = len(pdf.pages)
        for i, pg in enumerate(pdf.pages):
            txt = pg.extract_text() or ""
            for b in ("<br", "(cid:", "trafo", "■"):
                if b in txt:
                    erros.append(f"p{i + 1}: token proibido {b!r}")
            u = hp.find_unsafe_glyphs(txt)
            if u:
                erros.append(f"p{i + 1}: glifo fora da fonte {u}")
            ws = pg.extract_words(extra_attrs=["fontname", "size"])
            if i > 0:
                fora = [w["text"] for w in ws if (w["x1"] > W - 56 or w["x0"] < 56) and 60 < w["top"] < H - 40]
                if fora:
                    erros.append(f"p{i + 1}: texto fora da margem {fora[:4]}")
            linhas = {}
            for w in ws:
                linhas.setdefault(round(w["top"]), []).append(w)
            for top in sorted(linhas):
                t = " ".join(x["text"] for x in sorted(linhas[top], key=lambda x: x["x0"]))
                # título = número + texto em negrito de 9 pt ou mais (célula de tabela é negrito 7,5 pt e não é título)
                prim = sorted(linhas[top], key=lambda x: x["x0"])[0]
                if (re.match(r"^\d+(\.\d+)?\s+[A-ZÁÉÍÓÚ]", t) and prim["x0"] < 75
                        and "Bold" in prim.get("fontname", "") and prim.get("size", 0) >= 9
                        and top / H > 0.62 and i > 1):
                    abaixo = sum(len(linhas[k]) for k in linhas if top < k < H - 45)
                    if abaixo < 12:
                        erros.append(f"p{i + 1}: título órfão «{t}»")
            if 1 < i < n - 1:
                fundo = max((w["bottom"] for w in ws if w["bottom"] < H - 40), default=0)
                if fundo / H < 0.45:
                    avisos.append(f"p{i + 1}: só {round(fundo / H * 100)}% da página ocupada")
    return n, erros, avisos


def folha_contato(pdf_path, destino):
    from PIL import Image
    tmp = Path(destino).parent / ".work"
    tmp.mkdir(exist_ok=True)
    for f in glob.glob(str(tmp / "_ct-*.png")):
        os.remove(f)
    subprocess.run(["pdftoppm", "-r", "40", "-png", str(pdf_path), str(tmp / "_ct")], check=True)
    fs = sorted(glob.glob(str(tmp / "_ct-*.png")))
    ims = [Image.open(f) for f in fs]
    w, h = ims[0].size
    folha = Image.new("RGB", (w * 6, h * ((len(ims) + 5) // 6)), "white")
    for k, im in enumerate(ims):
        folha.paste(im, ((k % 6) * w, (k // 6) * h))
    folha.save(destino)
    for f in fs:
        os.remove(f)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = Path(sys.argv[1]).resolve()
    work = pasta / ".work"
    work.mkdir(exist_ok=True)
    os.environ["RTP_PHOTOS"] = str(pasta / "figuras")
    os.environ["RTP_WORK"] = str(work)
    sys.path.insert(0, str(TEMPL))
    gen = carregar("gerador", TEMPL / "relatorio-html-antiorfao-reforcado.py")
    meta = carregar("meta", pasta / "meta.py")
    gen.META = meta.META
    contrato = pasta / getattr(meta, "CONTRATO", "contrato.html")
    html = contrato.read_text(encoding="utf-8")
    assert html.count("<div") == html.count("</div>"), "contrato.html com <div> sem fechamento"
    saida = pasta / f"{meta.META['out_name']}.pdf"
    n = gen.build(str(contrato), str(work / "_pass1.pdf"))
    gen.build(str(contrato), str(saida), total=n)
    import helpers as hp
    n, erros, avisos = validar(saida, hp)
    folha_contato(saida, pasta / "conferir-paginas.png")
    print(f"PDF  : {saida.name} · {n} páginas")
    for a in avisos:
        print("AVISO:", a)
    for e in erros:
        print("ERRO :", e)
    print("validação:", "OK" if not erros else f"{len(erros)} erro(s)")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
