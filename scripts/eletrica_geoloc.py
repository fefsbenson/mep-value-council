# -*- coding: utf-8 -*-
"""eletrica_geoloc — geolocalização dos pontos elétricos pelos VETORES da planta da arquitetura (R03 do caso de teste).

Para cada ponto (semente = posição lida no inventário F1), acha o símbolo da arquiteta da cor da situação (manter, alterar,
novo), encaixa a inserção na FACE da parede (a caixa na parede) e registra o ângulo da parede e a normal para dentro do
cômodo (para onde aponta o triângulo da tomada ou o "S" do interruptor). Pontos da mesma caixa ou conjunto vão lado a lado
ao longo da parede. Ponto no piso e ponto sem parede perto ficam no centro do símbolo, sem rotação.
Task: tasks/projetar-eletrica.md (F1 e F7) · Lições: Categoria 43 · Caso de teste: reforma-cliente-a-2703/eletrico/geoloc_f9.py

Uso:
    import eletrica_geoloc as GL
    sim = GL.simbolos(pdf, pagina, cores, janela)               # blobs coloridos
    res = GL.geolocalizar(sementes, sim, faces, ...)            # {id: dict(x, y, ang, nx, ny, ...)}
"""
import math
import pdfplumber


def _cor(c):
    if c is None:
        return None
    try:
        t = tuple(round(float(v), 2) for v in (c if isinstance(c, (list, tuple)) else [c]))
    except Exception:
        return None
    return t


def simbolos(pdf, pagina, cores, janela, excluir_larg=(0.15,), gap=1.2, desloc=(0.0, 0.0)):
    """Vetores das cores dadas ({nome: (r,g,b)}) dentro da janela (x0,y0,x1,y1 em pt, coordenadas do pdfplumber),
    agrupados em blobs por proximidade (gap em pt). Linha vermelha fina de cota (excluir_larg) fica de fora.
    desloc (dx, dy): somado a toda coordenada lida, para levar a folha ao referencial calibrado (ex.: apartamento
    vizinho com a mesma planta exportada com outro enquadramento); a janela é dada já no referencial calibrado."""
    p = pdfplumber.open(pdf).pages[pagina]
    ddx, ddy = desloc
    prims = []
    for o in p.lines + p.curves + p.rects:
        sc, fc = _cor(o.get("stroking_color")), _cor(o.get("non_stroking_color"))
        lw = round(float(o.get("linewidth") or 0), 2)
        nome = None
        for k, rgb in cores.items():
            if (o.get("stroke") and sc == rgb and lw not in excluir_larg) or (o.get("fill") and fc == rgb):
                nome = k
                break
        if nome is None:
            continue
        x0, x1, y0, y1 = o["x0"] + ddx, o["x1"] + ddx, o["top"] + ddy, o["bottom"] + ddy
        if not (janela[0] <= x0 and x1 <= janela[2] and janela[1] <= y0 and y1 <= janela[3]):
            continue
        pts = [(float(x) + ddx, float(y) + ddy) for x, y in o["pts"]] if o.get("pts") else [(x0, y0), (x1, y1)]
        prims.append(dict(cor=nome, bb=(x0, y0, x1, y1), pts=pts))
    # união por proximidade (mesma cor)
    pai = list(range(len(prims)))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for i, a in enumerate(prims):
        for j in range(i + 1, len(prims)):
            b = prims[j]
            if a["cor"] != b["cor"]:
                continue
            if a["bb"][0] - gap <= b["bb"][2] and b["bb"][0] - gap <= a["bb"][2] and a["bb"][1] - gap <= b["bb"][3] and b["bb"][1] - gap <= a["bb"][3]:
                pai[raiz(i)] = raiz(j)
    blobs = {}
    for i, a in enumerate(prims):
        b = blobs.setdefault(raiz(i), dict(cor=a["cor"], pts=[], bb=[1e9, 1e9, -1e9, -1e9], n=0))
        b["pts"] += a["pts"]; b["n"] += 1
        b["bb"] = [min(b["bb"][0], a["bb"][0]), min(b["bb"][1], a["bb"][1]), max(b["bb"][2], a["bb"][2]), max(b["bb"][3], a["bb"][3])]
    out = []
    for b in blobs.values():
        bb = b["bb"]
        b["c"] = ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
        out.append(b)
    return out


def _pe(p, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    L2 = ex * ex + ey * ey
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / L2))
    return (a[0] + ex * t, a[1] + ey * t), t


def _dist_bb(p, bb):
    dx = max(bb[0] - p[0], 0, p[0] - bb[2]); dy = max(bb[1] - p[1], 0, p[1] - bb[3])
    return math.hypot(dx, dy)


def geolocalizar(sementes, blobs, faces, raio_busca=30.0, dist_parede=12.0, lado_a_lado=4.7, mesma_caixa=4.7, separa_ao_longo=None):
    """sementes: [(id, (x, y), cor_esperada, tipo)] com tipo "parede" ou "piso"; faces: [(a, b)] das paredes (pt).
    Devolve {id: dict(x, y, ang, nx, ny, ux, uy, blob=(cx, cy), d_semente, d_face, cor, na_parede, metodo)}."""
    res, uso = {}, {}
    for i, s, cor, tipo in sementes:
        cand = sorted(blobs, key=lambda b: (_dist_bb(s, b["bb"]) + (0 if b["cor"] == cor else 8.0)))
        b = cand[0] if cand and _dist_bb(s, cand[0]["bb"]) <= raio_busca else None
        if b is None or tipo == "piso":
            c = b["c"] if (b is not None and tipo == "piso") else s
            res[i] = dict(x=c[0], y=c[1], ang=None, nx=0, ny=0, ux=1, uy=0, blob=c, d_semente=math.dist(c, s), d_face=None,
                          cor=b["cor"] if b else None, na_parede=False, metodo="piso" if tipo == "piso" else "sem símbolo")
            continue
        # vértice do símbolo mais perto de uma face de parede → inserção na face
        melhor = None
        for v in b["pts"]:
            for a, bb_ in faces:
                if math.dist(a, bb_) < 4:
                    continue
                q, t = _pe(v, a, bb_)
                d = math.dist(v, q)
                if melhor is None or d < melhor[0]:
                    melhor = (d, q, a, bb_)
        if melhor is None or melhor[0] > dist_parede:
            c = b["c"]
            res[i] = dict(x=c[0], y=c[1], ang=None, nx=0, ny=0, ux=1, uy=0, blob=c, d_semente=math.dist(c, s), d_face=None,
                          cor=b["cor"], na_parede=False, metodo="sem parede perto")
            continue
        d, q, a, bb_ = melhor
        L = math.dist(a, bb_); u = ((bb_[0] - a[0]) / L, (bb_[1] - a[1]) / L)
        n = (-u[1], u[0])
        if (b["c"][0] - q[0]) * n[0] + (b["c"][1] - q[1]) * n[1] < 0:
            n = (-n[0], -n[1])
        # a inserção é o pé, na face, do centro do símbolo (a caixa fica atrás do símbolo, na parede)
        qc, _ = _pe(b["c"], a, bb_)
        res[i] = dict(x=qc[0], y=qc[1], ang=math.degrees(math.atan2(n[1], n[0])), nx=n[0], ny=n[1], ux=u[0], uy=u[1],
                      blob=b["c"], d_semente=math.dist(b["c"], s), d_face=0.0, cor=b["cor"], na_parede=True, metodo="símbolo na parede",
                      face=(a, bb_))
        uso.setdefault(id(b), []).append(i)
    # 3+ pontos num mesmo símbolo (conjunto único na planta, posições vindas da VISTA): a posição ao longo da parede é a
    # da semente (lida na vista), projetada na face; afastamento mínimo de um símbolo entre vizinhos
    sem_d = {i: s for i, s, c, t in sementes}
    for ids in list(uso.values()):
        if len(ids) < 3:
            continue
        a, b = res[ids[0]]["face"]
        for i in ids:
            q, _ = _pe(sem_d[i], a, b)
            res[i]["x"], res[i]["y"] = q
            res[i]["metodo"] = "símbolo na parede · posição pela vista"
        u = (res[ids[0]]["ux"], res[ids[0]]["uy"])
        orden = sorted(ids, key=lambda i: res[i]["x"] * u[0] + res[i]["y"] * u[1])
        for i0, i1 in zip(orden, orden[1:]):
            t0 = res[i0]["x"] * u[0] + res[i0]["y"] * u[1]; t1 = res[i1]["x"] * u[0] + res[i1]["y"] * u[1]
            if t1 - t0 < lado_a_lado:
                res[i1]["x"] += u[0] * (lado_a_lado - (t1 - t0)); res[i1]["y"] += u[1] * (lado_a_lado - (t1 - t0))
    # pontos que caíram no mesmo símbolo (mesma caixa/conjunto): lado a lado ao longo da parede
    for ids in list(uso.values()):
        if len(ids) < 2 or len(ids) >= 3:
            continue
        r0 = res[ids[0]]
        u0 = (r0["ux"], r0["uy"])
        t_ = [sem_d[i][0] * u0[0] + sem_d[i][1] * u0[1] for i in ids]
        if separa_ao_longo is not None and abs(t_[0] - t_[1]) > separa_ao_longo:       # 2603 (opcional; o 2703 não usa): duas caixas no mesmo blob, mas afastadas AO LONGO da parede
            a_, b_ = r0["face"]
            for i in ids:
                q, _ = _pe(sem_d[i], a_, b_)
                res[i]["x"], res[i]["y"] = q
                res[i]["metodo"] = "símbolo na parede · posição pela semente (blob compartilhado)"
            continue
        for k, i in enumerate(sorted(ids)):
            off = (k - (len(ids) - 1) / 2) * mesma_caixa      # 0 = mesma caixa no mesmo ponto (desenhada como CONJUNTO)
            res[i]["x"] = r0["x"] + r0["ux"] * off; res[i]["y"] = r0["y"] + r0["uy"] * off
            res[i]["lado_a_lado"] = len(ids)
    # passada final: na mesma face (mesma reta e mesma normal), vizinhos a ≥ um símbolo de distância
    par = [i for i, r in res.items() if r["na_parede"]]
    grupos = []
    for i in par:
        r = res[i]
        for g in grupos:
            r0 = res[g[0]]
            mesma = abs(r["nx"] * r0["nx"] + r["ny"] * r0["ny"]) > 0.99 and r["nx"] * r0["nx"] + r["ny"] * r0["ny"] > 0
            dl = abs((r["x"] - r0["x"]) * r0["nx"] + (r["y"] - r0["y"]) * r0["ny"])
            if mesma and dl < 0.5:
                g.append(i); break
        else:
            grupos.append([i])
    for g in grupos:
        u = (res[g[0]]["ux"], res[g[0]]["uy"])
        orden = sorted(g, key=lambda i: res[i]["x"] * u[0] + res[i]["y"] * u[1])
        for i0, i1 in zip(orden, orden[1:]):
            t0 = res[i0]["x"] * u[0] + res[i0]["y"] * u[1]; t1 = res[i1]["x"] * u[0] + res[i1]["y"] * u[1]
            if 0.3 < t1 - t0 < lado_a_lado - 1e-6:          # co-locado de propósito (conjunto) não é afastado
                res[i1]["x"] += u[0] * (lado_a_lado - (t1 - t0)); res[i1]["y"] += u[1] * (lado_a_lado - (t1 - t0))
                res[i1]["afastado"] = True
    return res
