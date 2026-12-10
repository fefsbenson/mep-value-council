# -*- coding: utf-8 -*-
"""Fotos dos cartões em lote: cada foto é um ou mais recortes LIMPOS da prancha vigente, gravados como figuras/<id>-<n>-<folha>.jpg,
com a régua de 1.600 px de largura (scripts/motor/cartoes/recorte.py). Grava também fotos_regioes.json (arquivo → regiões), que
vai para prova.recortes[].regiao do cartão: o recorte fica refazível e conferível.

Consolida as 22 versões de fotos.py das obras (find data/projects -name fotos.py, 30/11/2026). De onde veio cada comportamento:
  - lista de fotos como DADO (arquivo, folha, janela), não como código ..... Obra U pci-ab (work/fotos.json), pci-sub (lista.json),
                                                                             pci-ef (fotos_spec.json); as demais tinham a lista
                                                                             dentro do .py (Obra P2, PM, Obra U ele-*)
  - nome <id>-<n>-<folha>.jpg ................................................ Obra P2 cli/ele-*/hid-*/gas-urb; Obra U ele-a, ele-d1
  - ~1.600 px de largura, JPG 88 ............................................. todas (a régua agora é mínima e conferida)
  - dpi ou zoom calculado pela largura da janela, com teto ................... Obra P2 ele-apto/ele-base/hid-*; Obra U ele-c1, ele-alim
  - recorte do PDF em qualquer modo do recorte.py (pt, fração, palavra, desenho...) ... ver o cabeçalho do recorte.py
  - recorte do arquivo do desenho pelo leitor de DWG (.claude/skills/ler-dwg/scripts/dwg_ler.py recorte, sob flock e nice quando existem) ... Obra P2 cli, gas-urb
  - foto composta EMPILHADA (dois recortes da mesma folha ou de duas folhas), com faixa cinza entre eles ... Obra U pci-ab,
                                                                             Obra P2 ele-base (detalhes 4 e 5 do aterramento)
  - foto composta LADO A LADO com faixa de identificação da folha acima de cada painel ... Obra U pci-ef
                                                                             (lá o painel era espremido para caber em 1.600 px;
                                                                             aqui cada painel respeita a régua)
  - filtro por prefixo do nome na linha de comando ........................... Obra P2 cli, gas-urb; Obra U ele-alim
Fora daqui, de propósito: cópia de figuras de outra etapa (Obra U spda, equalização) e caminhos fixos de obra no código.

Lista (JSON ou YAML): [{"arquivo": "ELE-01-1-0203.jpg", "arranjo": "unico" | "empilhado" | "lado_a_lado",
                         "partes": [{"pdf": "...", "modo": "pt", "janela": [x0, y0, x1, y1], "pagina": 0, "rotulo": "ELE.0203 R00",
                                     "transformacao": {...}, "girar": 0, "n": 0, "margem": [150, 100]},
                                    {"dwg": "....dwg", "janela": [x0, y0, x1, y1], "dpi": 220}]}, ...]
Uso:  python -I fotos.py LISTA.json PASTA_FIGURAS [prefixo ...]
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recorte as RC  # noqa: E402

GAP = 14                   # px entre partes de uma foto composta (Obra U pci-ab)
FAIXA = (120, 120, 120)    # faixa cinza entre partes empilhadas
CAB_ALT = 36               # faixa de identificação acima do painel (Obra U pci-ef)


def _dwg(parte, largura, tmpdir):
    """Recorte do arquivo do desenho pelo leitor de DWG; amplia até a régua quando o render vem estreito."""
    from PIL import Image
    tmp = os.path.join(tmpdir, "dwg.png")
    import shutil, sys
    leitor = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, ".claude", "skills", "ler-dwg", "scripts", "dwg_ler.py")
    trava = ["flock", os.path.join(tempfile.gettempdir(), "mvc-dwg.lock"), "nice", "-n", "10"] if shutil.which("flock") else []
    cmd = trava + [sys.executable, os.path.normpath(leitor), "recorte", parte["dwg"],
           "--janela=" + ",".join(str(v) for v in parte["janela"]), "--dpi", str(parte.get("dpi", 220)), "--saida", tmp]
    subprocess.run(cmd, check=True, capture_output=True, env=dict(os.environ, DISPLAY=os.environ.get("DISPLAY", ":0")), timeout=600)
    im = Image.open(tmp).convert("RGB")
    if im.width != largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    return im, {"dwg": parte["dwg"], "modo": "desenho", "janela": list(parte["janela"]), "largura_px": im.width}


def _parte(parte, largura, tmpdir):
    from PIL import Image
    if "dwg" in parte:
        return _dwg(parte, largura, tmpdir)
    tmp = os.path.join(tmpdir, "parte.png")
    info = RC.recortar(parte["pdf"], tmp, parte.get("modo", "pt"), parte["janela"], parte.get("pagina", 0), largura,
                       parte.get("girar", 0), parte.get("transformacao"), parte.get("n", 0), tuple(parte.get("margem", (150, 100))))
    return Image.open(tmp).convert("RGB"), info["regiao"]


def _rotular(im, rotulo):
    from PIL import Image, ImageDraw, ImageFont
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except OSError:
        f = ImageFont.load_default()
    tot = Image.new("RGB", (im.width, im.height + CAB_ALT), "white")
    cab = Image.new("RGB", (im.width, CAB_ALT), (236, 236, 236))
    ImageDraw.Draw(cab).text((8, 6), rotulo, fill=(30, 30, 30), font=f)
    tot.paste(cab, (0, 0)); tot.paste(im, (0, CAB_ALT))
    return tot


def montar(foto, pasta, largura=RC.REGUA_PX):
    """Gera uma foto (simples ou composta) e devolve {arquivo, tamanho, regioes}."""
    from PIL import Image
    arranjo = foto.get("arranjo", "unico")
    partes = foto["partes"]
    if arranjo == "unico" and len(partes) != 1:
        raise ValueError(f"{foto['arquivo']}: arranjo «unico» com {len(partes)} partes")
    ims, regs = [], []
    with tempfile.TemporaryDirectory() as tmpdir:
        for p in partes:
            im, reg = _parte(p, largura, tmpdir)
            if p.get("rotulo"):
                im = _rotular(im, p["rotulo"])
            ims.append(im); regs.append(reg)
    if arranjo == "lado_a_lado":
        H = max(i.height for i in ims); W = sum(i.width for i in ims) + GAP * (len(ims) - 1)
        out = Image.new("RGB", (W, H), "white"); x = 0
        for i in ims:
            out.paste(i, (x, 0)); x += i.width + GAP
    elif arranjo == "empilhado":
        W = max(i.width for i in ims); H = sum(i.height for i in ims) + GAP * (len(ims) - 1)
        out = Image.new("RGB", (W, H), "white"); y = 0
        for k, i in enumerate(ims):
            out.paste(i, (0, y)); y += i.height + GAP
            if k < len(ims) - 1:
                out.paste(Image.new("RGB", (W, 4), FAIXA), (0, y - GAP // 2 - 2))
    else:
        out = ims[0]
    assert out.width >= RC.REGUA_PX, (foto["arquivo"], out.width)
    destino = os.path.join(pasta, foto["arquivo"])
    os.makedirs(pasta, exist_ok=True)
    out.save(destino, "JPEG", quality=RC.QUALIDADE_JPG)
    return {"arquivo": foto["arquivo"], "tamanho": list(out.size), "regioes": regs}


def ler_lista(caminho):
    if caminho.endswith((".yaml", ".yml")):
        import yaml
        return yaml.safe_load(open(caminho, encoding="utf-8"))
    return json.load(open(caminho, encoding="utf-8"))


def main():
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__); sys.exit(3)
    lista, pasta, so = ler_lista(sys.argv[1]), sys.argv[2], sys.argv[3:]
    reg_arq = os.path.join(pasta, "fotos_regioes.json")
    reg = json.load(open(reg_arq, encoding="utf-8")) if os.path.exists(reg_arq) else {}
    falhas = 0
    for f in lista:
        if so and not any(f["arquivo"].startswith(s) for s in so):
            continue
        try:
            r = montar(f, pasta)
            reg[f["arquivo"]] = r["regioes"]
            print(f["arquivo"], r["tamanho"])
        except Exception as e:  # uma foto que falha não derruba as outras; o código de saída acusa
            falhas += 1
            print(f"ERRO {f['arquivo']}: {e}", file=sys.stderr)
    json.dump(reg, open(reg_arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
