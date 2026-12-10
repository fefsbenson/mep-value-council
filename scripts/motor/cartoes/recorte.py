# -*- coding: utf-8 -*-
"""Recorte LIMPO de prancha PDF (sem marcação) para a prova de cartão, reamostragem e régua de 1.600 px dentro.

Consolida as 17 versões de recorte.py das obras (find data/projects -name recorte.py, 30/11/2026). De onde veio cada
comportamento:
  - largura alvo de 1.600 px e zoom = largura / largura da janela ...... Obra U pci-cd, f0-cli, ele-pl (--largura); PM hid-aptos
  - RÉGUA: largura final >= 1.600 px; abaixo disso, recusa .............. lição do recorte (a cópia do PM hid-aptos fixou 1.600;
                                                                           as do Obra U f0-lum/spda saíam no dpi pedido, às vezes
                                                                           com 600 px, e o texto da prancha ficava ilegível)
  - teto de 600 dpi (zoom 8,33); janela pequena demais é ampliada .......... Obra P2 hid-torre-agua (dpi <= 600), Obra U ele-d1 e
    (LANCZOS) até a régua, com aviso                                         ele-alim (zoom <= 8), Obra P2 gas-urb (amplia até 1.100)
  - JPG qualidade 88; PNG pela extensão ................................. quase todas (Obra U ele-b, ele-f, ele-pl, pci-cd, spda)
  - modo «pt» em pontos da página EXIBIDA (girada) ...................... Obra U ele-b, ele-pl --pt, pci-cd, spda, fv; PM ele-pav-b.
                                                                           Conferido no pymupdf 1.28: o clip já é da página girada
                                                                           (prancha do PL do Obra U com /Rotate 270, diferença 0)
  - modo «pt_sem_giro» (coordenadas do conteúdo, /Rotate ignorado) ....... Obra A regenera (set_rotation(0)), Obra P2 ele-* (idem)
  - modo «fracao» (0–1 da página exibida) ............................... Obra U f0-cli, ele-pl; PM hid-aptos; Obra P2 cli
  - modo «mm» (milímetros da página exibida) ............................ Obra U f0-lum
  - modo «palavra» (n-ésima ocorrência + margem mx, my; a busca do pymupdf vem sem giro e é levada à página exibida pela
    rotation_matrix) ...................................................... Obra U f0-pci, pci-sub, spk, pci-cd; ele-a (sequência)
  - modo «centro» (x, y e meia-janela mx, my) ............................ Obra U pci-cd
  - modo «desenho» (janela no model space convertida por transformação afim por folha) ..... Obra P2 ele-* (transf.json: troca de
    eixos, Xp = a + k·y, Yp = b + k·x), Obra P2 hid-* (alin: X = a·x + bx, Y = −a·y + by), PM ele-pav-b (tf: a, b, d), Obra U ele-c1
    (alin: a, b, c), Obra V ele-tipo (alinhamento: sx, tx, sy, ty)
  - janela cortada na borda da página (clip & página) ................... Obra U f0-pci, pci-cd, ele-a, ele-c1
  - giro da imagem depois do render (90/180/270) ......................... Obra A regenera (--rot), Obra P2 ele-* (np.rot90)
  - cinza opcional ...................................................... Obra U spda (--cinza)
Fora daqui, de propósito: marcação no desenho (nó, aresta, círculo: Obra A regenera, PM ele-pav-b com cv2.putText). O recorte da
prova é limpo; destaque e tarja são outra etapa, identificada na legenda.

Uso como módulo:
  from recorte import recortar
  info = recortar(PDF, "figuras/AC-ELE-01-1-0101.jpg", modo="pt", janela=(x0, y0, x1, y1))   # info["regiao"] vai ao cartão
Uso pela linha:
  python -I recorte.py PDF SAIDA.jpg --pt x0,y0,x1,y1 [--largura 1600] [--pagina 0] [--girar 90] [--cinza]
  python -I recorte.py PDF SAIDA.jpg --fracao fx0,fy0,fx1,fy1 | --mm x0,y0,x1,y1 | --sem-giro x0,y0,x1,y1
  python -I recorte.py PDF SAIDA.jpg --palavra "TEXTO" [--n 0] [--mx 150 --my 100]
  python -I recorte.py PDF SAIDA.jpg --centro x,y [--mx 150 --my 100]
  python -I recorte.py PDF SAIDA.jpg --desenho x0,y0,x1,y1 --transf transf.json[:CHAVE]
Saída: uma linha JSON com arquivo, tamanho, zoom, janela na página exibida e a «regiao» para o cartão. Código 3 = argumento.
"""
import argparse
import json
import os
import sys

REGUA_PX = 1600          # largura mínima do recorte (px)
DPI_MAX = 600            # teto de resolução do render
ZOOM_MAX = DPI_MAX / 72
QUALIDADE_JPG = 88
MM_PT = 72 / 25.4
MODOS = ("pt", "pt_sem_giro", "fracao", "mm", "palavra", "centro", "desenho")


def afim(t):
    """Transformação do desenho → pt da página SEM giro, em qualquer dos formatos das obras, como função (x, y) → (X, Y).
    Geral: {a, b, c, d, e, f}: X = a·x + b·y + c ; Y = d·x + e·y + f."""
    k = set(t)
    if {"a", "b", "c", "d", "e", "f"} <= k:
        return lambda x, y: (t["a"] * x + t["b"] * y + t["c"], t["d"] * x + t["e"] * y + t["f"])
    if {"k", "a", "b"} <= k:                       # Obra P2 ele (transf.json, troca de eixos)
        return lambda x, y: (t["a"] + t["k"] * y, t["b"] + t["k"] * x)
    if {"a", "bx", "by"} <= k:                     # Obra P2 hid (alin_<folha>.json)
        return lambda x, y: (t["a"] * x + t["bx"], -t["a"] * y + t["by"])
    if {"sx", "tx", "sy", "ty"} <= k:              # Obra V (alinhamento.json)
        return lambda x, y: (x * t["sx"] + t["tx"], y * t["sy"] + t["ty"])
    if {"a", "b", "d"} <= k:                       # PM (_tf.json: c = −a)
        return lambda x, y: (t["a"] * x + t["b"], -t["a"] * y + t["d"])
    if {"a", "b", "c"} <= k:                       # Obra U ele-c1 (alin_<folha>.json)
        return lambda x, y: (t["a"] * x + t["b"], -t["a"] * y + t["c"])
    raise ValueError(f"transformação em formato desconhecido: {sorted(k)}")


def janela_exibida(pg, modo, janela, transformacao=None, n=0, margem=(150, 100)):
    """Retângulo na página EXIBIDA (girada) para o modo dado, cortado na borda da página."""
    import pymupdf
    R = pg.rect
    if modo == "pt":
        r = pymupdf.Rect(*janela)
    elif modo == "pt_sem_giro":
        r = pymupdf.Rect(*janela) * pg.rotation_matrix
    elif modo == "fracao":
        fx0, fy0, fx1, fy1 = janela
        r = pymupdf.Rect(R.x0 + fx0 * R.width, R.y0 + fy0 * R.height, R.x0 + fx1 * R.width, R.y0 + fy1 * R.height)
    elif modo == "mm":
        r = pymupdf.Rect(*(v * MM_PT for v in janela))
    elif modo == "palavra":
        texto = janela[0] if isinstance(janela, (list, tuple)) else janela
        hits = pg.search_for(str(texto))
        if not hits:
            raise ValueError(f"texto não encontrado na página: «{texto}»")
        h = hits[min(n, len(hits) - 1)] * pg.rotation_matrix
        r = pymupdf.Rect(h.x0 - margem[0], h.y0 - margem[1], h.x1 + margem[0], h.y1 + margem[1])
    elif modo == "centro":
        x, y = janela[:2]
        r = pymupdf.Rect(x - margem[0], y - margem[1], x + margem[0], y + margem[1])
    elif modo == "desenho":
        if not transformacao:
            raise ValueError("modo «desenho» exige a transformação da folha")
        f = afim(transformacao)
        x0, y0, x1, y1 = janela
        pts = [f(x0, y0), f(x1, y1), f(x0, y1), f(x1, y0)]
        r = pymupdf.Rect(min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        r = r * pg.rotation_matrix
    else:
        raise ValueError(f"modo «{modo}» fora de {MODOS}")
    r.normalize()
    r = r & R
    if r.is_empty or r.width < 1 or r.height < 1:
        raise ValueError(f"janela vazia ou fora da página: {janela} ({modo})")
    return r


def recortar(pdf, saida, modo, janela, pagina=0, largura=REGUA_PX, girar=0, transformacao=None, n=0, margem=(150, 100),
             qualidade=QUALIDADE_JPG, cinza=False):
    """Recorta, grava e devolve {arquivo, largura, altura, zoom, ampliado, janela_exibida, regiao}.
    A largura final nunca fica abaixo da régua (1.600 px): pedido menor é recusado; janela pequena demais para 600 dpi é
    renderizada a 600 dpi e ampliada até a largura pedida («ampliado»: a nitidez é a de 600 dpi)."""
    import pymupdf
    from PIL import Image
    if largura < REGUA_PX:
        raise ValueError(f"largura {largura} px abaixo da régua de {REGUA_PX} px")
    if girar not in (0, 90, 180, 270):
        raise ValueError("girar: 0, 90, 180 ou 270")
    doc = pymupdf.open(pdf)
    pg = doc[pagina]
    r = janela_exibida(pg, modo, janela, transformacao, n, margem)
    lado = r.height if girar in (90, 270) else r.width     # o lado que vira a largura da imagem final
    zoom = largura / lado
    ampliado = zoom > ZOOM_MAX
    zoom = min(zoom, ZOOM_MAX)
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=r, alpha=False,
                        colorspace=pymupdf.csGRAY if cinza else pymupdf.csRGB)
    im = Image.frombytes("L" if cinza else "RGB", (pix.width, pix.height), pix.samples)
    if girar:
        im = im.rotate(girar, expand=True)
    if im.width < largura:                                  # ampliação até a régua (janela pequena ou arredondamento)
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    if saida.lower().endswith((".jpg", ".jpeg")):
        im.convert("RGB").save(saida, "JPEG", quality=qualidade)
    else:
        im.save(saida)
    assert im.width >= REGUA_PX, (saida, im.width)
    regiao = {"pdf": str(pdf), "pagina": pagina, "modo": modo, "janela": list(janela) if isinstance(janela, (list, tuple)) else [janela],
              "largura_px": im.width}
    if transformacao:
        regiao["transformacao"] = transformacao
    return {"arquivo": saida, "largura": im.width, "altura": im.height, "zoom": round(zoom, 3), "ampliado": ampliado,
            "janela_exibida": [round(v, 1) for v in r], "regiao": regiao}


def _nums(s, n=4):
    v = [float(x) for x in s.split(",")]
    if len(v) != n:
        raise argparse.ArgumentTypeError(f"esperados {n} números separados por vírgula")
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(description="Recorte limpo de prancha PDF (régua de 1.600 px).")
    ap.add_argument("pdf"); ap.add_argument("saida")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pt"); g.add_argument("--sem-giro"); g.add_argument("--fracao"); g.add_argument("--mm")
    g.add_argument("--palavra"); g.add_argument("--centro"); g.add_argument("--desenho")
    ap.add_argument("--transf", help="JSON da transformação da folha; ARQ:CHAVE escolhe uma entrada de um JSON por folha")
    ap.add_argument("--pagina", type=int, default=0); ap.add_argument("--largura", type=int, default=REGUA_PX)
    ap.add_argument("--girar", type=int, default=0); ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--mx", type=float, default=150); ap.add_argument("--my", type=float, default=100)
    ap.add_argument("--cinza", action="store_true")
    try:
        a = ap.parse_args(argv)
        t = None
        if a.pt: modo, jan = "pt", _nums(a.pt)
        elif a.sem_giro: modo, jan = "pt_sem_giro", _nums(a.sem_giro)
        elif a.fracao: modo, jan = "fracao", _nums(a.fracao)
        elif a.mm: modo, jan = "mm", _nums(a.mm)
        elif a.palavra: modo, jan = "palavra", [a.palavra]
        elif a.centro: modo, jan = "centro", _nums(a.centro, 2)
        else:
            modo, jan = "desenho", _nums(a.desenho)
            if not a.transf:
                ap.error("--desenho exige --transf")
            arq, _, chave = a.transf.partition(":")
            t = json.load(open(arq, encoding="utf-8"))
            if chave:
                t = next(v for k, v in t.items() if chave in k)
        info = recortar(a.pdf, a.saida, modo, jan, a.pagina, a.largura, a.girar, t, a.n, (a.mx, a.my), cinza=a.cinza)
    except (ValueError, argparse.ArgumentTypeError, StopIteration, FileNotFoundError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(3)
    print(json.dumps(info, ensure_ascii=False))
    if info["ampliado"]:
        print("AVISO: janela pequena; render a 600 dpi ampliado até a régua", file=sys.stderr)


if __name__ == "__main__":
    main()
