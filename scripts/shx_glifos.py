"""Leitor de texto SHX explodido em PDF vetorial — etapa 1: segmentar e agrupar glifos.

O SHX desenha cada caractere sempre com os mesmos segmentos. Na prancha, os traços de um texto saem
com `seqno` contíguo (ordem das letras) e, quando o projetista exporta com camadas, isolados na
camada de texto. Aqui: caminhos → caracteres → strings → assinatura normalizada de cada caractere →
classes de glifos idênticos. A rotulagem das classes é a etapa 2.

Uso: python shx_glifos.py ARQ.pdf --camadas "TEXTO ELETRICA,TEXTO" [--pagina 0] --saida glifos.json
"""
import argparse
import json
import math
from collections import Counter, defaultdict

import numpy as np
import pymupdf

Q = 0.06  # quantização da coordenada normalizada (fração da altura do texto)


def segmentos(caminho):
    """Segmentos de reta de um caminho (curvas viram a corda; SHX quase não tem curva)."""
    out = []
    for it in caminho["items"]:
        if it[0] == "l":
            out.append((it[1].x, it[1].y, it[2].x, it[2].y))
        elif it[0] == "c":
            out.append((it[1].x, it[1].y, it[4].x, it[4].y))
        elif it[0] == "re":
            r = it[1]
            out += [(r.x0, r.y0, r.x1, r.y0), (r.x1, r.y0, r.x1, r.y1),
                    (r.x1, r.y1, r.x0, r.y1), (r.x0, r.y1, r.x0, r.y0)]
        elif it[0] == "qu":
            q = it[1]
            pts = [q.ul, q.ur, q.lr, q.ll]
            out += [(pts[i].x, pts[i].y, pts[(i + 1) % 4].x, pts[(i + 1) % 4].y) for i in range(4)]
    return out


def caixa(segs):
    xs = [v for s in segs for v in (s[0], s[2])]
    ys = [v for s in segs for v in (s[1], s[3])]
    return min(xs), min(ys), max(xs), max(ys)


def direcao(segs):
    """Ângulo dominante do texto (0, 90, 180, 270) pela maioria das retas longas horizontais/verticais."""
    return 0


def base_altura(chars):
    """Linha de base e altura de maiúscula robustas: mediana dos pés (cauda de Q, vírgula e Ç não puxam)."""
    pes = sorted(c["caixa"][3] for c in chars)
    # pé mais repetido (±0,25 pt); empate fica com o mais alto: vírgula, cauda do Q e "#" descem da base
    base = max(pes, key=lambda p: (sum(abs(q - p) <= 0.25 for q in pes), -p))
    tol = 0.15 * sorted(c["caixa"][3] - c["caixa"][1] for c in chars)[len(chars) // 2] + 0.05
    hs = sorted(base - c["caixa"][1] for c in chars if abs(c["caixa"][3] - base) <= tol)
    h = hs[len(hs) // 2] if hs else 0.5
    return base, max(h, 0.5)


def caracteres(caminhos):
    """Junta caminhos consecutivos (seqno) cuja caixa se sobrepõe na horizontal: um caractere."""
    chars = []
    atual = None
    ultimo_seq = None
    for c in caminhos:
        segs = segmentos(c)
        if not segs:
            continue
        x0, y0, x1, y1 = caixa(segs)
        if atual is not None and c["seqno"] == ultimo_seq + 1:
            ax0, ay0, ax1, ay1 = atual["caixa"]
            sobrepoe_x = x0 <= ax1 + 0.05 and x1 >= ax0 - 0.05
            # pedaços do mesmo glifo se sobrepõem na vertical (a barra do A fica dentro da altura do A)
            sobre_y = min(y1, ay1) - max(y0, ay0)
            # ou só encostam (o V e a haste do Y, as pernas do K); o "1" sob o feixe de tracinhos cai na proporção
            perto_y = sobre_y >= 0.5 * min(y1 - y0, ay1 - ay0) - 0.05 or sobre_y >= -0.5
            # pontos empilhados (":", ";", "i", acento solto): x dentro do anterior e salto vertical curto
            menor = min(x1 - x0, ax1 - ax0)
            cobre = min(x1, ax1) - max(x0, ax0) >= 0.5 * menor if menor > 0 else sobrepoe_x
            hn, ha = y1 - y0, ay1 - ay0
            pequeno = min(hn, ha) <= 0.4 * max(hn, ha) or max(hn, ha) <= 1.5  # ponto, acento; não um "1" sob um tracinho
            empilhado = cobre and pequeno and (y0 - ay1 <= 3.5 and ay0 - y1 <= 3.5)
            # símbolo que contém a letra (círculo do rótulo) cai na regra de tamanho desproporcional abaixo
            mesma_camada = c.get("layer") == atual["camada"]
            # tamanho desproporcional: um "1" ao lado de um feixe de tracinhos, uma letra e a linha de um colchete
            hn, ha, wn, wa = y1 - y0, ay1 - ay0, x1 - x0, ax1 - ax0
            altura_ref = max(min(hn, ha), 1.0) if min(hn, ha) >= 1.5 else max(hn, ha, 1.0)
            desproporcional = (hn >= 1.5 and ha > 2.2 * hn and ha > 12) or (ha >= 1.5 and hn > 2.2 * ha and hn > 12) or \
                (max(wn, wa) > 12 and (max(wn, wa) > 2.5 * max(hn, ha, 1.0) or max(wn, wa) > 3.0 * altura_ref))
            contem = desproporcional
            if sobrepoe_x and (perto_y or empilhado) and not contem and mesma_camada:
                atual["segs"] += segs
                atual["caixa"] = (min(ax0, x0), min(ay0, y0), max(ax1, x1), max(ay1, y1))
                atual["seqs"].append(c["seqno"])
                ultimo_seq = c["seqno"]
                continue
        atual = {"segs": segs, "caixa": (x0, y0, x1, y1), "seqs": [c["seqno"]], "camada": c.get("layer")}
        chars.append(atual)
        ultimo_seq = c["seqno"]
    return chars


def strings(chars):
    """Encadeia caracteres consecutivos na mesma linha de base em strings."""
    linhas = []
    atual = None
    for ch in chars:
        x0, y0, x1, y1 = ch["caixa"]
        if atual is not None:
            px1 = atual["chars"][-1]["caixa"][2]
            base = atual["base"]
            h = atual["h"]
            mesma_base = abs(y1 - base) <= 0.35 * h or (y1 < base and y0 > base - h * 1.1)
            hc = y1 - y0
            mesma_base = mesma_base and ch["camada"] == atual["chars"][0]["camada"] and \
                (hc <= 1.6 * h or h < 1.0) and (hc >= 0.25 * h or hc < 1.5)
            if ch["seqs"][0] == atual["chars"][-1]["seqs"][-1] + 1 and mesma_base and -0.2 * h <= x0 - px1 <= 1.6 * h:
                atual["chars"].append(ch)
                atual["h"] = max(h, y1 - y0)
                continue
        atual = {"chars": [ch], "base": y1, "h": max(y1 - y0, 1e-6)}
        linhas.append(atual)
    return linhas


TOL = 0.035  # distância média entre nuvens, em frações da altura do texto


def amostrar(segs, base, h, x_ref, passo=0.04):
    """Pontos ao longo dos segmentos, relativos à origem do caractere (x0, linha de base), em frações da altura."""
    pts = []
    for (ax, ay, bx, by) in segs:
        n = max(1, int(math.hypot(bx - ax, by - ay) / h / passo))
        for t in np.linspace(0, 1, n + 1):
            pts.append(((ax + (bx - ax) * t - x_ref) / h, (base - (ay + (by - ay) * t)) / h))
    return np.array(pts)


def chamfer(a, b):
    d = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1))
    return max(d.min(1).mean(), d.min(0).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--camadas", required=True)
    ap.add_argument("--pagina", type=int, default=0)
    ap.add_argument("--saida", default="glifos.json")
    a = ap.parse_args()

    camadas = {c.strip() for c in a.camadas.split(",")}
    pag = pymupdf.open(a.pdf)[a.pagina]
    caminhos = [d for d in pag.get_drawings() if d.get("layer") in camadas]
    caminhos.sort(key=lambda d: d["seqno"])

    chars = caracteres(caminhos)
    linhas = strings(chars)

    # altura de referência por string: percentil 75 das alturas (maiúscula/dígito; ignora ponto e hífen)
    glifos = []
    for i, ln in enumerate(linhas):
        base, h = base_altura(ln["chars"])
        ln["h_ref"] = h
        for j, ch in enumerate(ln["chars"]):
            ch["pts"] = amostrar(ch["segs"], base, h, ch["caixa"][0])
            x0, y0, x1, y1 = ch["caixa"]
            ch["forma"] = ((x1 - x0) / h, (y1 - y0) / h, (base - y1) / h)
            glifos.append((i, j, ch))

    # agrupamento guloso com tolerância: mesma caixa (±0,08 h) e distância média entre nuvens < TOL
    reps = []  # (forma, pts, id)
    membros = defaultdict(list)
    for i, j, ch in glifos:
        achou = None
        for forma, pts, k in reps:
            if all(abs(a - b) <= 0.08 for a, b in zip(forma, ch["forma"])) and chamfer(pts, ch["pts"]) < TOL:
                achou = k
                break
        if achou is None:
            achou = len(reps)
            reps.append((ch["forma"], ch["pts"], achou))
        ch["classe"] = achou
        membros[achou].append((i, j))

    ordem = sorted(membros, key=lambda k: -len(membros[k]))
    ids = {k: n for n, k in enumerate(ordem)}
    classes = {k: membros[k] for k in ordem}
    for _, _, ch in glifos:
        ch["sig"] = ch["classe"]
    saida = {
        "pdf": a.pdf,
        "camadas": sorted(camadas),
        "n_caminhos": len(caminhos),
        "n_caracteres": len(chars),
        "n_strings": len(linhas),
        "n_classes": len(ordem),
        "classes": [{"id": ids[s], "n": len(classes[s]), "exemplo": classes[s][0], "membros": classes[s]}
                    for s in ordem],
        "strings": [{
            "i": i,
            "h_pt": round(ln["h_ref"], 3),
            "caixa": [round(v, 2) for v in (
                min(c["caixa"][0] for c in ln["chars"]), min(c["caixa"][1] for c in ln["chars"]),
                max(c["caixa"][2] for c in ln["chars"]), max(c["caixa"][3] for c in ln["chars"]))],
            "camada": ln["chars"][0]["camada"],
            "glifos": [ids[c["sig"]] for c in ln["chars"]],
            "caixas": [[round(v, 2) for v in c["caixa"]] for c in ln["chars"]],
        } for i, ln in enumerate(linhas)],
    }
    json.dump(saida, open(a.saida, "w"), ensure_ascii=False)
    hist = Counter(len(classes[s]) for s in ordem)
    print(f"caminhos {len(caminhos)} · caracteres {len(chars)} · strings {len(linhas)} · classes {len(ordem)}")
    print("classes com 1 ocorrência:", hist.get(1, 0), "· top 10 tamanhos:", [len(classes[s]) for s in ordem[:10]])


if __name__ == "__main__":
    main()
