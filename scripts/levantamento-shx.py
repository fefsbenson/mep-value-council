"""Leitor de texto SHX explodido em PDF vetorial — etapa 2: rotular as classes contra as fontes SHX reais.

Gabarito: as fontes .shx instaladas (DWG TrueView/AutoCAD/ZWCAD), lidas pelo ezdxf. Cada classe de glifo
da prancha (etapa 1, shx_glifos.py) é comparada com cada caractere de cada fonte candidata, com o fator
de largura livre (o projetista estica ou estreita o texto). Fica o caractere de menor distância; se a
distância passa do limite ou o segundo colocado está perto demais, sai "?" e entra na lista de dúvidas.

Uso: python shx_ler.py ARQ.pdf --camadas "TEXTO ELETRICA,TEXTO" --fontes DIR_FONTES [--saida texto.json]
"""
import argparse
import json
import re
import unicodedata
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf
import ezdxf.fonts.shapefile as shp

sys.path.insert(0, str(Path(__file__).parent))
import shx_glifos as G  # noqa: E402

FONTES = ["romans", "simplex", "txt", "isocp", "isoct", "monotxt", "romand", "romanc", "italic"]
CARACTERES = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
              ".,:;-_/\\()[]%°ºª+=*#'\"&!?<>@|~^ÁÀÂÃÉÊÍÓÔÕÚÜÇáàâãéêíóôõúüçØø±²³µ")
EXTRAS = {0x2205: "ø"}  # %%c do AutoCAD (diâmetro) mora no código U+2205 das fontes SHX
LIMITE = 0.07      # distância média máxima aceita (fração da altura)
MARGEM = 0.012     # o melhor tem de ganhar do segundo (outro caractere) por pelo menos isto


def gabarito(dir_fontes):
    refs = []
    for nome in FONTES:
        arq = Path(dir_fontes) / f"{nome}.shx"
        if not arq.exists():
            continue
        try:
            fonte = shp.readfile(str(arq))
            cache = shp.GlyphCache(fonte)
        except Exception as e:  # fonte unicode/bigfont sem suporte
            print("fonte ignorada", nome, e)
            continue
        cap = fonte.cap_height or 1.0
        for codigo, ch in [(ord(c), c) for c in CARACTERES] + list(EXTRAS.items()):
            try:
                path = cache.get_shape(codigo)
            except Exception:
                continue
            segs = []
            for sub in path.sub_paths():
                v = [(p.x, p.y) for p in sub.flattening(0.01)]
                segs += [(v[k][0], v[k][1], v[k + 1][0], v[k + 1][1]) for k in range(len(v) - 1)]
            if not segs:
                continue
            xs = [x for s in segs for x in (s[0], s[2])]
            x0 = min(xs)
            # mesma normalização da prancha: origem no x0 do glifo e na linha de base, escala = altura de maiúscula
            pts = []
            for (ax, ay, bx, by) in segs:
                n = max(1, int(np.hypot(bx - ax, by - ay) / cap / 0.04))
                for t in np.linspace(0, 1, n + 1):
                    pts.append(((ax + (bx - ax) * t - x0) / cap, (ay + (by - ay) * t) / cap))
            pts = np.array(pts)
            largura = pts[:, 0].max()
            refs.append({"fonte": nome, "ch": ch, "pts": pts, "largura": largura,
                         "ymin": pts[:, 1].min(), "ymax": pts[:, 1].max(), "grade": grade(pts)})
    return refs


def grade(pts, nx=6, ny=8):
    """Ocupação grosseira com x normalizado pela largura: pré-filtro barato antes da distância fina."""
    w = pts[:, 0].max()
    x = pts[:, 0] / w if w > 0.15 else pts[:, 0] / 0.15
    ix = np.clip((x * nx).astype(int), 0, nx - 1)
    iy = np.clip(((pts[:, 1] + 0.3) / 1.6 * ny).astype(int), 0, ny - 1)
    g = np.zeros((ny, nx))
    g[iy, ix] = 1
    return g.ravel()


def comparar(obs, ref):
    """Distância com o fator de largura livre (0,6–1,6) quando os dois glifos têm largura."""
    lo, lr = obs[:, 0].max(), ref["largura"]
    pts = ref["pts"]
    if lo > 0.15 and lr > 0.15:
        f = lo / lr
        if not 0.6 <= f <= 1.6:
            return 9.0
        pts = pts * np.array([f, 1.0])
    elif (lo > 0.15) != (lr > 0.15):
        return 9.0
    # descarte rápido pela faixa vertical
    if abs(obs[:, 1].max() - pts[:, 1].max()) > 0.25 or abs(obs[:, 1].min() - pts[:, 1].min()) > 0.25:
        return 9.0
    return G.chamfer(obs, pts)


GEMEOS = [set("ºª°"), set("Øøo"), set("Il|1"), set("O0o"), set("Oo"), set("Ss5"), set("Zz2"), set("Xx"), set("Vv"), set("Ww"), set("Cc"),
          set("Uu"), set("-_")]


def base_letra(c):
    return unicodedata.normalize("NFD", c)[0]


def zona_acento(pts):
    return pts[(pts[:, 1] > 1.04) | (pts[:, 1] < -0.06)]


def decidir(obs, notas):
    """Melhor caractere; empate dentro da MARGEM se resolve por acento (só a zona acima/abaixo) ou vira gêmeo."""
    melhor = notas[0]
    unicos, vistos = [], set()
    for n in notas:
        if n[1] not in vistos:
            vistos.add(n[1])
            unicos.append(n)
    segundo = unicos[1] if len(unicos) > 1 else (9.0, "", "", None)
    if melhor[0] >= LIMITE:
        return "?", melhor[:3], segundo[:3]
    empate = [n for n in unicos if n[0] - melhor[0] < MARGEM]
    if len(empate) == 1:
        return melhor[1], melhor[:3], segundo[:3]
    letras = {n[1] for n in empate}
    if len({base_letra(c) for c in letras}) == 1:
        zo = zona_acento(obs)
        def nota_acento(n):
            zr = zona_acento(n[3]["pts"] * np.array([obs[:, 0].max() / max(n[3]["largura"], 1e-6), 1.0]))
            if len(zo) == 0 or len(zr) == 0:
                return 0.0 if len(zo) == len(zr) == 0 else 9.0
            return G.chamfer(zo, zr)
        escolhido = min(empate, key=nota_acento)
        return escolhido[1], escolhido[:3], segundo[:3]
    # desempate pelo pior trecho: traço sobrando ou faltando (cauda do Q, perna do R) pesa pouco na média
    def p95(n):
        pts = n[3]["pts"]
        lo, lr = obs[:, 0].max(), n[3]["largura"]
        if lo > 0.15 and lr > 0.15:
            pts = pts * np.array([lo / lr, 1.0])
        d = np.sqrt(((obs[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
        return max(np.percentile(d.min(1), 95), np.percentile(d.min(0), 95))
    notas_p = sorted(((p95(n), n) for n in empate), key=lambda t: t[0])
    sobra = [n for p, n in notas_p if p - notas_p[0][0] < 0.04]
    if len({n[1] for n in sobra}) == 1:
        return sobra[0][1], sobra[0][:3], segundo[:3]
    letras = {n[1] for n in sobra}
    for grupo in GEMEOS:
        if letras <= grupo:
            return "\x01" + "".join(sorted(letras)) + "\x02", melhor[:3], segundo[:3]
    return "?", melhor[:3], segundo[:3]


def resolver_gemeos(s):
    """Gêmeo vira dígito se os vizinhos são dígitos; senão a maiúscula (pranchas de CAD são quase só caixa alta)."""
    toks = re.findall(r"\x01[^\x02]+\x02|.", s)
    out = []
    for k, t in enumerate(toks):
        if not t.startswith("\x01"):
            out.append(t)
            continue
        op = t[1:-1]
        viz = "".join(x for x in toks[max(0, k - 2):k] + toks[k + 1:k + 3] if not x.startswith("\x01"))
        digitos = [c for c in op if c.isdigit()]
        if digitos and (any(c.isdigit() for c in viz) or not any(c.isalpha() for c in viz)):
            out.append(digitos[0])
        else:
            maius = [c for c in op if c.isupper()] or [c for c in op if c.isalpha()] or list(op)
            out.append(maius[0])
    return "".join(out)


def sem_tracejado(texto):
    """Tira traço de linha tracejada lido como letra: string de 1 caractere em {I l | - _ L J} alinhada com
    pelo menos 2 outras iguais (mesmo x se vertical, mesmo y se horizontal) a menos de 12 pt. Fica marcada
    em `tracejado` para auditoria, com texto vazio."""
    soltos = [t for t in texto if t["texto"] in set("Il|-_LJ")]
    for t in soltos:
        x0, y0, x1, y1 = t["caixa"]
        vertical = (y1 - y0) >= (x1 - x0)
        viz = 0
        for o in soltos:
            if o is t:
                continue
            ox0, oy0, ox1, oy1 = o["caixa"]
            if vertical and abs((ox0 + ox1) / 2 - (x0 + x1) / 2) <= 0.4 and min(abs(oy0 - y1), abs(y0 - oy1)) <= 12:
                viz += 1
            elif not vertical and abs((oy0 + oy1) / 2 - (y0 + y1) / 2) <= 0.4 and min(abs(ox0 - x1), abs(x0 - ox1)) <= 12:
                viz += 1
            elif t["texto"] in "LJ" and max(ox0 - x1, x0 - ox1, oy0 - y1, y0 - oy1) <= 6:
                viz += 1  # canto da caixa tracejada: encosta num traço vizinho
        if viz >= 2 or (t["texto"] in "LJ" and viz >= 1):
            t["tracejado"] = t["texto"]
            t["texto"] = ""
    return texto


# ida: página → referencial onde o texto fica horizontal; volta: o inverso (y da página cresce para baixo)
ROTACOES = {
    0: (lambda x, y: (x, y), lambda x, y: (x, y)),
    90: (lambda x, y: (-y, x), lambda x, y: (y, -x)),     # texto que se lê de baixo para cima
    270: (lambda x, y: (y, -x), lambda x, y: (-y, x)),    # texto que se lê de cima para baixo
}


def girar(caminhos, f):
    """Cópia dos caminhos com os segmentos transformados por f, no formato que shx_glifos lê."""
    out = []
    for c in caminhos:
        itens = []
        for (ax, ay, bx, by) in G.segmentos(c):
            p, q = f(ax, ay), f(bx, by)
            itens.append(("l", pymupdf.Point(*p), pymupdf.Point(*q)))
        out.append({"items": itens, "seqno": c["seqno"], "layer": c.get("layer"), "color": c.get("color")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--camadas", required=True)
    ap.add_argument("--fontes", required=True)
    ap.add_argument("--pagina", type=int, default=0)
    ap.add_argument("--saida", default="texto.json")
    ap.add_argument("--rotacoes", default="0,90,270", help="0 = horizontal; 90 = lido de baixo para cima; 270 = de cima para baixo")
    a = ap.parse_args()

    refs = gabarito(a.fontes)
    global GRADES
    GRADES = np.array([r["grade"] for r in refs])
    print("gabarito:", len(refs), "glifos de", len({r['fonte'] for r in refs}), "fontes")

    # "CAMADA" ou "CAMADA@RRGGBB": a camada 0 mistura arquitetura cinza com texto preto ("(4)" das tomadas)
    camadas = {}
    for c in a.camadas.split(","):
        nome, _, cor = c.strip().partition("@")
        camadas[nome] = tuple(int(cor[k:k + 2], 16) / 255 for k in (0, 2, 4)) if cor else None

    def aceita(d):
        if d.get("layer") not in camadas:
            return False
        cor = camadas[d.get("layer")]
        return cor is None or (d.get("color") is not None and all(abs(u - v) < 0.02 for u, v in zip(d["color"], cor)))

    pag = pymupdf.open(a.pdf)[a.pagina]
    caminhos = sorted((d for d in pag.get_drawings() if aceita(d)), key=lambda d: d["seqno"])

    cache = {}
    texto, girados = [], []
    duvidas = Counter()
    fontes_usadas = Counter()
    def ler(ln, base, h):
        """Lê a string com uma linha de base dada; devolve (caracteres, nº de '?', [(melhor, segundo)])."""
        saida, notas_str = [], []
        centros = [(c["caixa"][0] + c["caixa"][2]) / 2 for c in ln["chars"]]
        difs = sorted(b - a for a, b in zip(centros, centros[1:]))
        passo = difs[len(difs) // 2] if difs else h  # avanço típico entre letras da string
        prev_x1 = prev_cx = None
        for ch in ln["chars"]:
            cw, chh = ch["caixa"][2] - ch["caixa"][0], ch["caixa"][3] - ch["caixa"][1]
            cx = (ch["caixa"][0] + ch["caixa"][2]) / 2
            if cw > 2.5 * h or chh > 1.8 * h or h > 20:  # grande demais para ser letra desta string
                saida.append("?")
                notas_str.append(None)
                prev_x1, prev_cx = ch["caixa"][2], cx
                continue
            obs = G.amostrar(ch["segs"], base, h, ch["caixa"][0])
            chave = (round(h, 1), round(base - ch["caixa"][3], 1), tuple(np.round(obs[::3].ravel(), 2)))
            if chave not in cache:
                go = grade(obs)
                dist = np.abs(GRADES - go).sum(1)
                candidatos = [refs[k] for k in np.argsort(dist)[:40]]
                notas = sorted(((comparar(obs, r), r["ch"], r["fonte"], r) for r in candidatos), key=lambda t: t[0])
                cache[chave] = decidir(obs, notas)
            letra, melhor, segundo = cache[chave]
            # espaço: lacuna grande e avanço bem maior que o típico da string
            if saida and ch["caixa"][0] - prev_x1 > 0.4 * h and cx - prev_cx > passo * 1.45:
                saida.append(" ")
            saida.append(letra)
            notas_str.append((letra, melhor, segundo))
            prev_x1, prev_cx = ch["caixa"][2], cx
        return saida, saida.count("?"), notas_str

    for rot in [int(r) for r in a.rotacoes.split(",")]:
        ida, volta = ROTACOES[rot]
        linhas = G.strings(G.caracteres(girar(caminhos, ida) if rot else caminhos))
        for ln in linhas:
            base, h = G.base_altura(ln["chars"])
            saida, n_q, notas_str = ler(ln, base, h)
            # string curta: os parênteses de "(4)" descem da base e ganham a votação; testar cada pé como base
            if n_q and len(ln["chars"]) <= 6:
                for pe in sorted({round(c["caixa"][3], 1) for c in ln["chars"]}):
                    hs = sorted(pe - c["caixa"][1] for c in ln["chars"] if abs(c["caixa"][3] - pe) <= 0.3)
                    hb = max(hs[len(hs) // 2], 0.5)
                    s2, q2, n2 = ler(ln, pe, hb)
                    if q2 < n_q:
                        base, h, saida, n_q, notas_str = pe, hb, s2, q2, n2
            for n in notas_str:
                if n is None:
                    continue
                letra, melhor, segundo = n
                if letra == "?":
                    duvidas[(melhor[1], segundo[1])] += 1
                else:
                    fontes_usadas[melhor[2]] += 1
            x0 = min(c["caixa"][0] for c in ln["chars"])
            y0 = min(c["caixa"][1] for c in ln["chars"])
            x1 = max(c["caixa"][2] for c in ln["chars"])
            txt = resolver_gemeos("".join(saida))
            if rot:
                # passada girada: só fica texto limpo (sem "?", 3+ caracteres, 2+ alfanuméricos, altura de texto)
                if "?" in txt or len(txt.replace(" ", "")) < 3 or sum(c.isalnum() for c in txt) < 2 or not 2 <= h <= 8:
                    continue
                cantos = [volta(x, y) for x in (x0, x1) for y in (y0, base)]
                caixa = [min(p[0] for p in cantos), min(p[1] for p in cantos),
                         max(p[0] for p in cantos), max(p[1] for p in cantos)]
                girados.append({"texto": txt, "caixa": [round(v, 2) for v in caixa], "h_pt": round(h, 2),
                                "camada": ln["chars"][0]["camada"], "rotacao": rot})
                continue
            # x_car: centro de cada caractere não-espaço (casa o tique com o nome escrito embaixo dele, dor 4)
            texto.append({"texto": txt, "caixa": [round(v, 2) for v in (x0, y0, x1, base)],
                          "h_pt": round(h, 2), "camada": ln["chars"][0]["camada"],
                          "x_car": [round((c["caixa"][0] + c["caixa"][2]) / 2, 2) for c in ln["chars"]]})

    # texto girado entra onde a passada normal não leu nada limpo
    limpos = [t for t in texto if "?" not in t["texto"] and sum(c.isalnum() for c in t["texto"]) >= 2]
    for g in girados:
        gx0, gy0, gx1, gy1 = g["caixa"]
        if not any(t["caixa"][2] > gx0 and t["caixa"][0] < gx1 and t["caixa"][3] > gy0 and t["caixa"][1] < gy1
                   for t in limpos):
            texto.append(g)
    texto = sem_tracejado(texto)
    n_chars = sum(len(t["texto"].replace(" ", "")) for t in texto)
    n_q = sum(t["texto"].count("?") for t in texto)
    json.dump({"pdf": a.pdf, "strings": texto}, open(a.saida, "w"), ensure_ascii=False, indent=1)
    print(f"strings {len(texto)} · caracteres {n_chars} · '?' {n_q} ({100 * n_q / max(n_chars, 1):.1f} %)")
    print("fontes que casaram:", fontes_usadas.most_common())
    print("dúvidas mais comuns (melhor, segundo):", duvidas.most_common(10))


if __name__ == "__main__":
    main()
