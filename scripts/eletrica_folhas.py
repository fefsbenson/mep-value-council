# -*- coding: utf-8 -*-
"""eletrica_folhas — folhas do projeto elétrico autoral no padrão de representação de mercado (MEP Value Council).

EL-01 planta elétrica (A1): marcas de condutor por trecho na linha de chamada, retorno com a letra do comando, viajantes
por grupo, círculo dividido (W · circuito | letra), interruptores com as letras, tomadas por altura, chamadas curtas que
não cruzam eletroduto, simbologia, comandos e notas gerais. EL-02 unifilar gráfico; EL-03 quadro de cargas, tipo de
demanda, totais do painel, trilhos e etiquetas; EL-04 detalhes de enfiação com as mesmas marcas; EL-05 anexo de
conferência por trecho. Nada de projeto fixo no código: tudo vem do módulo de dados do projeto (`configurar(D)`).
Task: tasks/projetar-eletrica.md · Lições: Categoria 43 (R43.19–R43.28) · Caso de teste: reforma-cliente-a-2703/eletrico/

Contrato do módulo de dados D (ver F7-desenho/dados_desenho.py do caso de teste):
  F5 (módulo da F5: GR, SEMCOMANDO, LUM, SW, TOM, TOM220_POS, HUB, RES), ROT (f5_rotas.json), TID (trecho → Txx),
  QUA (f6_quadro.json), BASE (base extraída), F1 (ID → pt), QLG (pt), W (grupo → W), A20 (ID → bool),
  símbolos (DUPLO, QUAD, TRILHO, FITAS, GRUPO_LUM), SW_TIPOS, QTD_TOM, ROTULO_TOM, PLANTA, NOTAS_EL01, TEXTOS,
  UNI, FP, FP_PADRAO, QC, DIAG_FIOS, detalhes_projeto(f, T, Lp, box), PROJ (projeto-eletrica.json).
  Opcionais: DESTAQUE = dict(cor=ACI, circuitos={..}, ids={..}, lums={..}, trechos={..}, legenda="..", notas={id: [linhas]},
  tags={id: "texto curto"}) — itens de uma revisão/escopo desenhados em OUTRA cor nas plantas (eletroduto exclusivo do
  circuito, símbolo, rótulo, texto do original e nº do circuito nas marcas), com linha própria na simbologia;
  TEXTOS["sem_comando_de"] = {ponto de luz: texto} para o ponto sem caixa de comando que não é de marcenaria.

Uso:
    import sys; sys.path.insert(0, "<squad>/scripts")
    import eletrica_folhas as EF, dados_desenho as D
    EF.configurar(D); EF.gerar("R01")
"""
import json, math, os, re
import eletrica_cad as CAD

G = F5 = QUA = None
DEST = None          # destaque opcional do projeto (D.DESTAQUE), normalizado em configurar()
N2_CIRC = set()
G1_NOTAS = []        # (código, IDs, texto, cor) listados na própria EL-01A (R07)
G1_DET = []          # IDs cujo texto do original não coube na EL-01A sem cruzar eletroduto: vai para o detalhe (R07)
XN_LOG = []          # (texto, encosta em símbolo?) de cada "xN"/"220V" desenhado
ROT_LUM = {}
CIRC, LETRA, CMD_TAB, NOME_LETRA, TUBOS, W, A20 = {}, {}, [], {}, {}, {}, {}
MAXM = 8
# medidas das marcas (mm de papel, do bloco de condutores do DWG de referência — R43.20)
TICK, HOOK, TSTEM, TBAR, PASSO, RET = 3.0, 1.2, 1.5, 2.4, 2.4, 1.8
H_CIRC, H_SEC, H_TXT, H_PEQ = 2.0, 1.8, 2.0, 1.6
COR = dict(F=1, N=5, T=3, R=7, V=7, el=30, pt=5, base=9, txt=7)      # ACI: vermelho, azul, verde, preto, laranja
br = lambda v, d=0: (f"{v:,.{d}f}").replace(",", "X").replace(".", ",").replace("X", ".")
wr = CAD.wr
larg_txt = CAD.larg_txt


def P(xp, yp):
    return CAD.P(xp, yp)


def M(x, y):
    return CAD.M(x, y)


def mm(v):
    return v * CAD.ESC


def moldura(f, titulo, folha_n, escala="sem escala"):
    CAD.moldura(f, titulo, folha_n, escala)


def registra_pontos(f):
    """Um POINT por ID da F1 na camada ELE-PONTOS (auditoria: todo ponto presente)."""
    for i in G.F1:
        f.point("ELE-PONTOS", M(*G.F1[i]))


def configurar(D):
    """Liga o módulo de dados do projeto: letras dos comandos (por circuito, na ordem da folha de comandos), potências."""
    global G, F5, QUA, CIRC, LETRA, CMD_TAB, NOME_LETRA, TUBOS, W, A20, DEST
    G, F5, QUA = D, D.F5, D.QUA
    CAD.configurar(D.PROJ)
    _d = getattr(D, "DESTAQUE", None)
    DEST = dict(cor=_d["cor"], circuitos=set(_d.get("circuitos", ())), ids=set(_d.get("ids", ())), lums=set(_d.get("lums", ())),
                trechos=set(_d.get("trechos", ())), legenda=_d.get("legenda", ""), notas=_d.get("notas", {}),
                tags=_d.get("tags", {})) if _d else None
    CIRC = {c["n"]: c for c in QUA["circuitos"]}
    global N2_CIRC                                          # circuitos de 127 V do grupo do DR tipo A (neutro N2, isolado)
    N2_CIRC = {c["n"] for c in QUA["circuitos"] if c.get("dr", "").startswith("DR-A") and c["tensao"] == 127}
    LETRA, CMD_TAB = {}, []
    cont = {}
    for c, caixas, tipo, lums, nome in F5.GR:
        L = "abcdefghijklmnopqrstuvwxyz"[cont.setdefault(c, 0)]; cont[c] += 1
        for l in lums:
            LETRA[l] = (c, L)
        CMD_TAB.append((f"{c}{L}", nome, tipo, " – ".join(caixas)))
    for c, l, nome in F5.SEMCOMANDO:
        L = "abcdefghijklmnopqrstuvwxyz"[cont.setdefault(c, 0)]; cont[c] += 1
        LETRA[l] = (c, L)
        CMD_TAB.append((f"{c}{L}", nome, G.TEXTOS.get("sem_comando_de", {}).get(l, G.TEXTOS["sem_comando"]), "—"))
    NOME_LETRA = {nome: LETRA[lums[0]][1] for c, caixas, tipo, lums, nome in F5.GR}
    TUBOS = {k: tubos for k, e, L, cv, tubos in F5.RES}
    W, A20 = D.W, D.A20
    assert set(W) == set(F5.LUM), set(F5.LUM) ^ set(W)
    # G3 (R04): eletroduto entre as luminárias de um mesmo grupo, com R, N e PE ##1,5 (antes só no material)
    global ROT_LUM
    ROT_LUM = {}
    grupos_lum = {}
    for g, p in getattr(D, "GRUPO_LUM", []):
        grupos_lum.setdefault(g, []).append(tuple(p))
    n_ = 0
    for g, pts in sorted(grupos_lum.items()):
        c, nome = next((c, nome) for c, caixas, tipo, lums, nome in F5.GR if g in lums)
        if not [q for q in pts if math.dist(q, tuple(F5.LUM[g][:2])) > 0.5]:
            continue                                     # grupo de uma luminária só: não há interligação (R06)
        n_ += 1
        # R06: árvore mínima (Prim) entre o ponto de alimentação e as luminárias, em segmentos RETOS luminária a luminária
        ini = tuple(F5.LUM[g][:2])
        nos = [ini] + [q for q in dict.fromkeys(pts) if math.dist(q, ini) > 0.5]
        dentro, segs = [nos[0]], []
        fora_ = nos[1:]
        while fora_:
            a, b = min(((a, b) for a in dentro for b in fora_), key=lambda t: math.dist(*t))
            segs.append((a, b)); dentro.append(b); fora_.remove(b)
        cam = [segs[0][0], segs[0][1]] if segs else [ini, ini]
        k = f"L:{g}"
        ROT_LUM[k] = dict(path=cam, segs=segs, tipo="interligação de luminárias (teto)",
                          comprimento_m=round(sum(math.dist(a, b) for a, b in segs) * CAD.K / 1000, 2), circuito=c, nome=nome,
                          eletrodutos=[dict(DN=20, circuitos=[c], condutores=[f"{c}:R:1.5", f"{c}:N:1.5", f"{c}:PE:1.5"])])
        TUBOS[k] = [(None, 1, 0, 20, [(c, "R·" + nome, 1.5), (c, "N", 1.5), (c, "PE", 1.5)])]
        D.TID[k] = f"L{n_:02d}"


def encurta(pts, d):
    """Polilinha encurtada em d a partir do FIM (pelo menos o primeiro segmento fica)."""
    pts = list(pts)
    while len(pts) > 2 and math.dist(pts[-2], pts[-1]) <= d:
        d -= math.dist(pts[-2], pts[-1]); pts.pop()
    L = math.dist(pts[-2], pts[-1])
    if L > d > 0:
        a, b = pts[-2], pts[-1]
        pts[-1] = (b[0] + (a[0] - b[0]) * d / L, b[1] + (a[1] - b[1]) * d / L)
    return pts


def tubo_dest(k, circuitos):
    """Eletroduto em destaque: o trecho inteiro é do escopo destacado ou o tubo só leva circuitos destacados."""
    return bool(DEST) and (k in DEST["trechos"] or (bool(circuitos) and set(circuitos) <= DEST["circuitos"]))


# ================================================================ código das folhas (R01 do caso de teste)
def marcas_circuito(ci, conds):
    fs = [f for c, f, s in conds]
    m = [("F", None)] * sum(1 for f in fs if f.split("·")[0] in ("F", "F1", "F2"))
    m += [("N", "N2" if ci in N2_CIRC else None)] * sum(1 for f in fs if f == "N")   # R06: neutro do DR tipo A identificado
    # retorno com a letra; logo depois, os viajantes do MESMO grupo numa marca só ("v" ou "n×v")
    for g in sorted({f.split("·")[1] for f in fs if f[0] in "RV" and "·" in f}, key=lambda g: NOME_LETRA[g]):
        m += [("R", NOME_LETRA[g])] * sum(1 for f in fs if f.startswith("R·") and f.split("·")[1] == g)
        nv = sum(1 for f in fs if f[0] == "V" and f.split("·")[1] == g)
        if nv:
            m.append(("V", (f"v{NOME_LETRA[g]}" if nv <= 2 else f"{nv}×v{NOME_LETRA[g]}")))
    m += [("T", None)] * sum(1 for f in fs if f == "PE")
    return m


def linhas_marcas(cg):
    """cg: condutores de UM eletroduto [(c, função, seção)]. Retorna linhas [(ci, seção, [marcas]), ...] por linha."""
    by = {}
    for c, f, s in cg:
        by.setdefault(c, []).append((c, f, s))
    grs = [(ci, by[ci][0][2], marcas_circuito(ci, by[ci])) for ci in sorted(by)]
    if sum(len(m) for _, _, m in grs) <= MAXM:
        return [grs]
    rows = []
    for ci, s, m in grs:
        nl = math.ceil(len(m) / MAXM)
        q = math.ceil(len(m) / nl)                      # divide por igual (evita linha com uma marca só)
        for i in range(0, len(m), q):
            rows.append([(ci, s, m[i:i + q])])
    return rows


def passo(mk):
    k, lab = mk
    return max(PASSO, (CAD.larg_txt(lab, H_PEQ) + 0.7) if lab else 0)


def larg_linha(row):
    return mm(sum(sum(passo(mk) for mk in m) + PASSO for _, _, m in row) + PASSO)


def desenha_linha(f, x0, y, row):
    w = larg_linha(row)
    f.line("ELE-ENFIACAO", (x0, y), (x0 + w, y), cor=COR["txt"])
    x = x0 + mm(PASSO)
    for ci, s, m in row:
        f.text("ELE-CIRCUITO", (x - mm(0.8), y + mm(TICK / 2) + mm(2.6)), str(ci), mm(H_CIRC),
               cor=(DEST["cor"] if DEST and ci in DEST["circuitos"] else COR["txt"]), reg=False)
        if abs(s - 2.5) > 1e-6:
            f.text("ELE-CIRCUITO", (x - mm(1.2), y - mm(TICK / 2) - mm(H_SEC) - mm(0.5)), f"##{s:g}".replace(".", ","),
                   mm(H_SEC), cor=COR["txt"], reg=False)
        for k, lab in m:
            h = mm(TICK) / 2
            if k == "F":
                f.line("ELE-ENFIACAO", (x, y - h), (x, y + h), cor=COR["F"])
            elif k == "N":
                f.line("ELE-ENFIACAO", (x, y - h), (x, y + h), cor=COR["N"])
                f.line("ELE-ENFIACAO", (x, y + h), (x - mm(HOOK), y + h), cor=COR["N"])   # gancho para a esquerda (DWG ref.)
            elif k == "T":
                f.line("ELE-ENFIACAO", (x, y), (x, y + mm(TSTEM)), cor=COR["T"])
                f.line("ELE-ENFIACAO", (x - mm(TBAR) / 2, y + mm(TSTEM)), (x + mm(TBAR) / 2, y + mm(TSTEM)), cor=COR["T"])
            else:
                f.line("ELE-ENFIACAO", (x, y - mm(RET) / 2), (x, y + mm(RET) / 2), cor=COR["R"])
            if lab:
                f.text("ELE-CIRCUITO", (x - mm(0.5), y + mm(RET) / 2 + mm(0.4)), lab, mm(H_PEQ), cor=COR["txt"], reg=False)
            x += mm(passo((k, lab)))
        x += mm(PASSO)
    return w


def circ_dividido(f, c, w, circ, letra, cor=None):
    r = mm(3.4)
    cor = COR["pt"] if cor is None else cor
    f.circle("ELE-PONTOS", c, r, cor=cor)
    f.line("ELE-PONTOS", (c[0] - r, c[1]), (c[0] + r, c[1]), cor=cor)
    f.line("ELE-PONTOS", (c[0], c[1]), (c[0], c[1] - r), cor=cor)
    tw = CAD.larg_txt(str(w), mm(H_PEQ)) * 0.62
    f.text("ELE-PONTOS", (c[0] - tw / 2, c[1] + mm(0.7)), str(w), mm(H_PEQ), cor=COR["txt"], reg=False)
    f.text("ELE-PONTOS", (c[0] - r * 0.78, c[1] - mm(2.4)), str(circ), mm(H_PEQ * 0.9), cor=COR["txt"], reg=False)
    f.text("ELE-PONTOS", (c[0] + mm(0.6), c[1] - mm(2.4)), letra, mm(H_PEQ * 0.9), cor=COR["txt"], reg=False)
    return (c[0] - r, c[1] - r, c[0] + r, c[1] + r)


def triangulo(f, c, tipo, a20, cor=None):
    s = mm(3.2); x, y = c
    cor = COR["pt"] if cor is None else cor
    a, b, d = (x - s / 2, y + s * 0.3), (x + s / 2, y + s * 0.3), (x, y - s * 0.55)
    f.pline("ELE-PONTOS", [a, b, d], fechada=True, cor=cor)
    if tipo == "alta":
        f.solid("ELE-PONTOS", [a, b, d], cor=cor)
    elif tipo == "media":
        f.solid("ELE-PONTOS", [(x, y + s * 0.3), b, d], cor=cor)
    if a20:
        f.circle("ELE-PONTOS", (x, y - s * 0.02), s * 0.62, cor=cor)
    return (x - s * 0.65, y - s * 0.65, x + s * 0.65, y + s * 0.65)


def interruptor(f, c, tipo):
    r = mm(1.6)
    f.circle("ELE-PONTOS", c, r, cor=COR["pt"])
    if tipo == "P":
        f.solid("ELE-PONTOS", [(c[0] - r * .7, c[1] - r * .7), (c[0] + r * .7, c[1] - r * .7), (c[0] - r * .7, c[1] + r * .7),
                               (c[0] + r * .7, c[1] + r * .7)], cor=COR["pt"])
    elif tipo == "I":
        f.line("ELE-PONTOS", (c[0] - r, c[1] - r), (c[0] + r, c[1] + r), cor=COR["pt"])
        f.line("ELE-PONTOS", (c[0] - r, c[1] + r), (c[0] + r, c[1] - r), cor=COR["pt"])
    return (c[0] - r, c[1] - r, c[0] + r, c[1] + r)


def normal_de(i):
    """Normal para dentro do cômodo (modelo: y para cima) e direção da parede, se o ponto foi geolocalizado na parede."""
    g = getattr(G, "GEO", {}).get(i)
    if not g or not g.get("na_parede"):
        return None
    return (g["nx"], -g["ny"]), (g["ux"], -g["uy"])


def triangulo_rot(f, q, nu, tipo, a20):
    """Tomada na parede: base junto à face (q), vértice para dentro do cômodo (normal), girada pela parede."""
    (nx, ny), (ux, uy) = nu
    s = mm(3.2); g = mm(0.35)
    b0 = (q[0] + nx * g, q[1] + ny * g)
    a, b = (b0[0] + ux * s / 2, b0[1] + uy * s / 2), (b0[0] - ux * s / 2, b0[1] - uy * s / 2)
    d = (b0[0] + nx * s * 0.85, b0[1] + ny * s * 0.85)
    f.line("ELE-PONTOS", q, b0, cor=COR["pt"])
    f.pline("ELE-PONTOS", [a, b, d], fechada=True, cor=COR["pt"])
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if tipo == "alta":
        f.solid("ELE-PONTOS", [a, b, d], cor=COR["pt"])
    elif tipo == "media":
        f.solid("ELE-PONTOS", [m, a, d], cor=COR["pt"])
    c = (b0[0] + nx * s * 0.33, b0[1] + ny * s * 0.33)
    if a20:
        f.circle("ELE-PONTOS", c, s * 0.62, cor=COR["pt"])
    r = s * 0.7
    return (c[0] - r, c[1] - r, c[0] + r, c[1] + r), c


def interruptor_rot(f, q, nu, tipo):
    """Interruptor na parede: círculo tangente à face, para dentro do cômodo."""
    (nx, ny), _ = nu
    r = mm(1.6)
    c = (q[0] + nx * (r + mm(0.2)), q[1] + ny * (r + mm(0.2)))
    f.line("ELE-PONTOS", q, (q[0] + nx * mm(0.2), q[1] + ny * mm(0.2)), cor=COR["pt"])
    return interruptor(f, c, tipo), c


RE_S = re.compile(r"(\d+)\s*INT\.?\s*SIMPLES"); RE_P = re.compile(r"(\d+)\s*(?:INT\.?\s*)?PARALELOS?")
RE_I = re.compile(r"(\d+)\s*(?:INT\.?\s*)?INTERM")


def itens_de(chaves):
    """Itens do conjunto (tipo, quantidade, altura) a partir do texto literal da planta (F1) e da F5."""
    it = []
    for kind, k in chaves:
        if kind == "SW":
            ov = getattr(G, "ITENS_SW", {}).get(k)
            if ov:
                it += [(t, q, F5.SW[k][2]) for t, q in ov]; continue
            lit = getattr(G, "LITERAL", {}).get(k[:5], "").upper()
            achou = False
            for t, rx in (("S", RE_S), ("P", RE_P), ("I", RE_I)):
                m = rx.search(lit)
                if m:
                    it.append((t, int(m.group(1)), F5.SW[k][2])); achou = True
            if not achou:
                it.append((G.SW_TIPOS.get(k, "S"), 1, F5.SW[k][2]))
        elif kind == "TOM":
            c, x, y, h, cx, hub = F5.TOM[k]
            n = G.QTD_TOM.get(k, 1) - (1 if k in F5.TOM220_POS or k in getattr(F5, "TOM220", {}) else 0)
            if n > 0:
                it.append(("T20" if A20.get(k[:5], False) else "T10", n, h))
            t220 = getattr(F5, "TOM220", {}).get(k)
            if t220 and t220[1] == k:                     # tomada de 220 V na mesma caixa (P8, P15, P16): símbolo próprio
                it.append(("T220", 1, h))
        else:
            it.append(("T220", 1, F5.TOM220_POS[k][2]))
    ordem = {"T10": 0, "T20": 1, "T220": 2, "S": 3, "P": 4, "I": 5}
    return sorted(it, key=lambda t: (ordem[t[0]], t[2]))


def quebra(t, n):
    out, cur = [], ""
    for w in t.split():
        if len(cur) + len(w) + 1 > n and cur:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def conjuntos():
    """Caixas no MESMO ponto (≤ 1 pt) viram um conjunto. Devolve [dict(pt, nu, piso, chaves, ids, itens)]."""
    ent = [("SW", k, v[0], v[1]) for k, v in F5.SW.items()]
    ent += [("TOM", k, v[1], v[2]) for k, v in F5.TOM.items()]
    ent += [("T220", k, v[0], v[1]) for k, v in F5.TOM220_POS.items()]
    grupos = []
    for kind, k, x, y in ent:
        for g in grupos:
            if math.dist(g["pt"], (x, y)) <= 1.0:
                g["chaves"].append((kind, k)); break
        else:
            grupos.append(dict(pt=(x, y), chaves=[(kind, k)]))
    for g in grupos:
        ks = [k for _, k in g["chaves"]]
        g["ids"] = sorted({k[:5] for k in ks})
        g["nu"] = next((normal_de(k) for k in ks if normal_de(k)), None)
        g["piso"] = any(kind == "TOM" and F5.TOM[k][4] in ("piso", "forro") for kind, k in g["chaves"])   # 2603: ponto no forro
        g["itens"] = itens_de(g["chaves"])
        g["chaves_tipo"] = list(g["chaves"])
        g["chaves"] = ks
    return grupos


def conjunto_desenho(f, q, nu, itens, dest=()):
    """Haste perpendicular à parede com os símbolos encadeados (tomada ▷ por altura, 20 A com círculo, 220 V marcada;
    interruptor ○ simples, ● paralelo, ⊗ intermediário) e "xN" ao lado. Devolve (caixa ocupada, ponta da haste).
    dest: índices dos itens em destaque (cor de DEST), para a tomada."""
    (nx, ny), (ux, uy) = nu if nu else ((0.0, 1.0), (1.0, 0.0))
    passo, ini = mm(3.6), mm(0.5)
    fim = (q[0] + nx * (ini + passo * len(itens)), q[1] + ny * (ini + passo * len(itens)))

    cs = [(q[0] + nx * (ini + passo * k + passo / 2), q[1] + ny * (ini + passo * k + passo / 2)) for k in range(len(itens))]
    simb = [(c_[0] - mm(1.9), c_[1] - mm(1.9), c_[0] + mm(1.9), c_[1] + mm(1.9)) for c_ in cs]   # símbolo (com o círculo de 20 A)
    simb.append((min(q[0], fim[0]) - mm(0.2), min(q[1], fim[1]) - mm(0.2), max(q[0], fim[0]) + mm(0.2), max(q[1], fim[1]) + mm(0.2)))

    def ao_lado(c, txt, h):
        """Texto ao lado do símbolo, no sentido u da parede, FORA de qualquer símbolo e da haste do conjunto (R06: conferido
        por geometria; se encostar, afasta mais ao longo de u)."""
        w_ = CAD.wr(txt, h)
        for d_ in (2.4, 3.2, 4.2, 5.4):
            x_ = c[0] + ux * mm(d_) - (w_ if ux < -0.3 else w_ / 2 if abs(ux) <= 0.3 else 0)
            y_ = c[1] + uy * mm(d_) - (h * 0.5 if abs(uy) <= 0.3 else (0 if uy > 0 else h))
            bb_ = (x_, y_ - h * 0.2, x_ + w_, y_ + h)
            if not any(bb_[0] < s_[2] and s_[0] < bb_[2] and bb_[1] < s_[3] and s_[1] < bb_[3] for s_ in simb):
                XN_LOG.append((txt, False)); return (x_, y_)
        XN_LOG.append((txt, True))
        return (x_, y_)
    f.line("ELE-PONTOS", q, fim, cor=COR["pt"])
    pts = [q, fim]
    for k, (t, n, h) in enumerate(itens):
        c = (q[0] + nx * (ini + passo * k + passo / 2), q[1] + ny * (ini + passo * k + passo / 2))
        if t.startswith("T"):
            s_ = mm(3.0)
            cpt, ctx = (DEST["cor"], DEST["cor"]) if (DEST and k in dest) else (COR["pt"], COR["txt"])
            b0 = (c[0] - nx * s_ * 0.4, c[1] - ny * s_ * 0.4)
            a1, a2 = (b0[0] + ux * s_ / 2, b0[1] + uy * s_ / 2), (b0[0] - ux * s_ / 2, b0[1] - uy * s_ / 2)
            d = (b0[0] + nx * s_ * 0.85, b0[1] + ny * s_ * 0.85)
            f.pline("ELE-PONTOS", [a1, a2, d], fechada=True, cor=cpt)
            tp = classe(h)
            if tp == "alta":
                f.solid("ELE-PONTOS", [a1, a2, d], cor=cpt)
            elif tp == "media":
                f.solid("ELE-PONTOS", [b0, a1, d], cor=cpt)
            if t in ("T20", "T220"):
                f.circle("ELE-PONTOS", (b0[0] + nx * s_ * 0.33, b0[1] + ny * s_ * 0.33), s_ * 0.6, cor=cpt)
            if t == "T220":
                f.text("ELE-CIRCUITO", ao_lado(c, "220V", mm(1.2)), "220V", mm(1.2), cor=ctx, reg=False)
        else:
            interruptor(f, c, t)
        if n > 1:
            p_xn = ao_lado(c, f"x{n}", mm(1.4))
            f.text("ELE-CIRCUITO", p_xn, f"x{n}", mm(1.4), cor=COR["txt"], reg=False)
            if G.PLANTA.get("xn_ocupa"):                   # 2603: "xN" entra na área ocupada (opção; o 2703 R07 fica igual)
                pts += [(p_xn[0] - mm(0.3), p_xn[1] - mm(0.3)), (p_xn[0] + CAD.wr(f"x{n}", mm(1.4)) + mm(0.3), p_xn[1] + mm(1.7))]
        lado = mm(6.0) if t == "T220" else mm(3.6)       # "220V" fica do lado do "xN" (na caixa ocupada)
        pts += [(c[0] + ux * lado, c[1] + uy * lado), (c[0] - ux * mm(2.0), c[1] - uy * mm(2.0))]
        if t == "T220":
            p0 = ao_lado(c, "220V", mm(1.2))
            pts += [(p0[0] - mm(1.5), p0[1] - mm(0.5)), (p0[0] + CAD.wr("220V", mm(1.2)) + mm(1.5), p0[1] + mm(1.7))]
    xs = [p_[0] for p_ in pts]; ys = [p_[1] for p_ in pts]
    return (min(xs) - mm(0.6), min(ys) - mm(0.6), max(xs) + mm(0.6), max(ys) + mm(0.6)), fim


def classe(h):
    return "baixa" if h <= 0.5 else "alta" if h >= 2.0 else "media"


def planta(regiao=None, sem_marcas=frozenset(), so_marcas=None, modo=None):
    """EL-01 (regiao=None) ou um detalhe ampliado (regiao = janela em pt da base; o recorte e o deslocamento vêm de
    CAD.CLIP/CAD.OFX/OFY). sem_marcas: trechos cujas marcas vão para o detalhe; so_marcas: só estes recebem marcas.
    modo (R07, planta dividida): "pontos" = EL-01A (eletroduto em traço leve, sem marcas, com o texto do original);
    "enfiacao" = EL-01B (eletrodutos, marcas e etiqueta T em todo trecho, sem o texto do original); None = tudo."""
    f = CAD.Folha("EL-01")
    if modo == "pontos":
        so_marcas = set()
    LEVE = modo == "pontos"
    fora = lambda x, y: bool(regiao) and not (regiao[0] <= x <= regiao[2] and regiao[1] <= y <= regiao[3])
    if regiao:
        (ax, ay), (bx, by) = M(regiao[0], regiao[3]), M(regiao[2], regiao[1])
        lim = (ax + mm(2), ay + mm(2), bx - mm(2), by - mm(2))
    else:
        lim = P(*G.PLANTA["limites"][0]) + P(*G.PLANTA["limites"][1])
    rot = CAD.Rotulos(f, limites=lim)
    CAD.base(f, G.BASE)
    if regiao is None:                                      # balões "ver detalhe" (desenhados depois, em gerar): reservados já
        for letra, tit, (x0, y0, x1, y1), pos in getattr(G, "DETALHES_REG", []):
            a, b = M(x0, y1), M(x1, y0); c = (a[0] + mm(5), b[1] - mm(5))
            rot.ocup.append((c[0] - mm(4.8), c[1] - mm(4.8), c[0] + mm(4.8) + mm(42), c[1] + mm(4.8)))
    # eletrodutos
    conf, marcas_job, segs_desenho = [], [], []
    for k, e in list(G.ROT.items()) + list(ROT_LUM.items()):
        if k == "_hubs":
            continue
        pts = [M(*p) for p in e["path"]]
        n = len(e["eletrodutos"])
        piso = "piso" in e["tipo"]
        lay = "ELE-ELETRODUTO-PISO-PAREDE" if piso else "ELE-ELETRODUTO-TETO"
        if pts[0] == pts[-1]:
            c = pts[0]                                          # sobe do QLG: símbolo de "sobe"
            f.circle(lay, c, mm(2.2), cor=COR["el"]); f.line(lay, c, (c[0] + mm(3), c[1] + mm(3)), cor=COR["el"])
            f.solid(lay, [(c[0] + mm(3), c[1] + mm(3)), (c[0] + mm(1.6), c[1] + mm(2.6)), (c[0] + mm(2.6), c[1] + mm(1.6))], cor=COR["el"])
            anc = c; ch = [c]
        elif e.get("segs"):                                     # interligação de luminárias: segmentos retos (R06)
            ss = [(M(*a), M(*b)) for a, b in e["segs"]]
            for a, b in ss:
                f.pline(lay, [a, b], larg=mm(0.25 if LEVE else 0.7), cor=8 if LEVE else COR["el"]); segs_desenho.append((a, b))
                rot.ocup.append((min(a[0], b[0]) - mm(0.8), min(a[1], b[1]) - mm(0.8), max(a[0], b[0]) + mm(0.8), max(a[1], b[1]) + mm(0.8)))
            ch = list(max(ss, key=lambda t: math.dist(*t)))     # marcas no maior segmento
            anc = None
        else:
            ch = CAD.chanfra(pts, mm(5))
            segs_desenho += list(zip(ch, ch[1:]))
            _td = [tubo_dest(k, t_.get("circuitos")) for t_ in e["eletrodutos"]]
            for i in range(1 if LEVE else n):            # EL-01A: um traço leve por trecho, só para orientar
                _cd = DEST["cor"] if (all(_td) if LEVE else _td[i]) else None
                f.pline(lay, CAD.desloca(ch, 0 if LEVE else (i - (n - 1) / 2) * mm(1.4)), larg=mm((0.45 if _cd else 0.25) if LEVE else 0.7),
                        cor=_cd or (8 if LEVE else COR["el"]))
            if LEVE and any(_td) and not all(_td):       # EL-01A: o eletroduto em destaque acompanha o traço leve, ao lado
                _off = CAD.desloca(ch, mm(1.0))
                if k.startswith("R:"):                   # ramal: para antes da haste do ponto (o texto do original sai dali)
                    _off = encurta(_off, mm(10))
                f.pline(lay, _off, larg=mm(0.45), cor=DEST["cor"])
                segs_desenho += list(zip(_off, _off[1:]))   # as chamadas do texto do original também não o cruzam
            for a, b in zip(ch, ch[1:]):
                rot.ocup.append((min(a[0], b[0]) - mm(0.8), min(a[1], b[1]) - mm(0.8), max(a[0], b[0]) + mm(0.8), max(a[1], b[1]) + mm(0.8)))
            anc = None
        marcas_job.append((k, ch, e["eletrodutos"], anc))
        f.pline("ELE-CONF", [M(*p) for p in e["path"]] if pts[0] != pts[-1] else [pts[0], (pts[0][0] + 1, pts[0][1])])
    # nós (derivações) e QLG
    for h, (x, y) in F5.HUB.items():
        c = M(x, y); f.circle("ELE-CAIXAS", c, mm(0.7), cor=COR["txt"])
        f.solid("ELE-CAIXAS", [(c[0] - mm(.5), c[1] - mm(.5)), (c[0] + mm(.5), c[1] - mm(.5)), (c[0] - mm(.5), c[1] + mm(.5)), (c[0] + mm(.5), c[1] + mm(.5))], cor=COR["txt"])
    q = M(*G.QLG); a, b = (q[0] - mm(10), q[1] - mm(5)), (q[0] + mm(10), q[1])
    f.rect("ELE-QUADRO", a, b, cor=COR["txt"]); f.solid("ELE-QUADRO", [a, (b[0], a[1]), b], cor=COR["txt"])
    rot.ocup.append((a[0], a[1], b[0], b[1]))
    # fitas e luminárias individuais (referência visual)
    segs_fita = []
    for kf, pts in G.FITAS.items():
        f.pline("ELE-FITA", [M(*p) for p in pts], larg=mm(0.35), cor=COR["pt"])
        segs_fita += list(zip([M(*p) for p in pts], [M(*p) for p in pts[1:]]))
    GRUPO_LUM = G.GRUPO_LUM
    lum_simples = []
    for g, p in GRUPO_LUM:
        if fora(*p):
            continue
        c = M(*p); f.circle("ELE-PONTOS", c, mm(1.5), cor=COR["pt"]); rot.ocup.append((c[0] - mm(1.6), c[1] - mm(1.6), c[0] + mm(1.6), c[1] + mm(1.6)))
        lum_simples.append((g, c))
    for p in G.DUPLO + G.QUAD:
        c = M(*p); f.rect("ELE-PONTOS", (c[0] - mm(2.4), c[1] - mm(1.3)), (c[0] + mm(2.4), c[1] + mm(1.3)), cor=COR["pt"])
    f.pline("ELE-PONTOS", [M(*p) for p in G.TRILHO], larg=mm(0.3), cor=COR["pt"])
    # pontos de luz: círculo dividido no ponto de alimentação de cada grupo
    log_luz = []
    for l, (x, y, hub) in F5.LUM.items():
        if fora(x, y):
            continue
        c0 = M(x, y); circ, let = LETRA[l]
        # desloca o círculo para uma posição livre perto do ponto (chamada curta)
        bbw = mm(3.6)
        for d, ang in [(0, 0)] + [(mm(5), a_) for a_ in range(0, 360, 45)] + [(mm(9), a_) for a_ in range(0, 360, 30)]:
            c = (c0[0] + d * math.cos(math.radians(ang)), c0[1] + d * math.sin(math.radians(ang)))
            if rot.tenta((c[0] - bbw, c[1] - bbw, c[0] + bbw, c[1] + bbw)):
                break
        else:                                              # sem lugar livre: fica no ponto, mas a área é reservada (R07)
            c = c0; rot.ocup.append((c[0] - bbw, c[1] - bbw, c[0] + bbw, c[1] + bbw))
        _cl = DEST["cor"] if DEST and l in DEST["lums"] else None
        circ_dividido(f, c, W[l], circ, let, cor=_cl)
        if c != c0:
            f.line("ELE-TEXTO", c0, c, cor=_cl or COR["pt"])
        if _cl:
            f.circle("ELE-PONTOS", c0, mm(0.9), cor=_cl)
        log_luz.append((l, circ, let))
    # interruptores
    # pontos de parede como CONJUNTO (G2): caixas no mesmo ponto viram uma haste com os símbolos encadeados e "xN"
    centro, caixas_desenhadas = {}, []
    for cj in conjuntos():
        x, y = cj["pt"]
        if fora(x, y):
            continue
        p = M(x, y)
        if cj["piso"]:
            s_ = mm(2.4); f.rect("ELE-PONTOS", (p[0] - s_, p[1] - s_), (p[0] + s_, p[1] + s_), cor=COR["pt"]); f.circle("ELE-PONTOS", p, s_ * .7, cor=COR["pt"])
            bb, fim = (p[0] - s_, p[1] - s_, p[0] + s_, p[1] + s_), p
        else:
            dk = set()
            if DEST:                                         # itens do conjunto que são do escopo em destaque
                for it_ in itens_de([(kind, k_) for kind, k_ in cj["chaves_tipo"] if k_ in DEST["ids"]]):
                    j_ = next((j for j, x_ in enumerate(cj["itens"]) if x_ == it_ and j not in dk), None)
                    if j_ is not None:
                        dk.add(j_)
            bb, fim = conjunto_desenho(f, p, cj["nu"], cj["itens"], dest=dk)
        rot.ocup.append(bb)
        for k in cj["chaves"]:
            centro[k] = fim
        caixas_desenhadas.append((cj, fim))
    for g, c in lum_simples:
        ci, le = LETRA[g]
        rot.poe("ELE-CIRCUITO", c, [f"{ci}{le}"], mm(H_PEQ), cor=COR["txt"], raio=mm(2.2))
    for b, (x, y, h, cx, hub) in F5.SW.items():
        if fora(x, y):
            continue
        circs = sorted({c for c, caixas, tipo, lums, nome in F5.GR if b in caixas})
        txt = " ".join(f"{ci}{''.join(LETRA[l][1] for cc, caixas, tipo, lums, nome in F5.GR if cc == ci and b in caixas for l in lums[:1])}" for ci in circs)
        if txt:
            rot.poe("ELE-CIRCUITO", centro.get(b, M(x, y)), [txt], mm(H_TXT), cor=COR["txt"], raio=mm(3.2))
    Q, EXTRA = G.QTD_TOM, G.ROTULO_TOM
    for tid, (c, x, y, h, cx, hub) in F5.TOM.items():
        if fora(x, y):
            continue
        lab = EXTRA.get(tid, str(c))                      # R06: só o circuito; quantidade e altura ficam no bloco do original
        rot.poe("ELE-CIRCUITO", centro.get(tid, M(x, y)), [lab], mm(H_PEQ), cor=COR["txt"], raio=mm(3.0))
    for tid, (x, y, h, cx, hub) in F5.TOM220_POS.items():
        if fora(x, y):
            continue
        rot.poe("ELE-CIRCUITO", centro.get(tid, M(x, y)), [EXTRA[tid]], mm(H_PEQ),
                cor=(DEST["cor"] if DEST and tid in DEST["ids"] else COR["txt"]), raio=mm(3.0))
    # marcas de condutor: linha(s) de marcas ao lado do trecho, chamada curta (≤ 8 mm) que não cruza eletroduto nem chamada
    segs_el = segs_desenho                                   # todos os eletrodutos desenhados (inclusive as interligações)
    chamadas, longas = [], 0
    hrow = mm(TICK + 2.6 + H_CIRC + 0.3 + H_SEC + 1.0)      # do pé do "##" ao topo do nº do circuito
    for k, ch, tubos, anc in sorted(marcas_job, key=lambda j: -sum(len(t["condutores"]) for t in j[2])):
        if k in sem_marcas or (so_marcas is not None and k not in so_marcas):
            continue
        rows = [r for g, n, a_, dn, cg in TUBOS[k] for r in linhas_marcas(cg)]
        # grade: no máximo 4 linhas por coluna, colunas lado a lado (trechos de muitos eletrodutos, ex.: subida do QLG)
        nmax = 6 if (k.startswith("T:") and len(rows) > 8) else 4     # tronco grande: colunas mais altas, bloco mais estreito
        cols = [rows[i:i + nmax] for i in range(0, len(rows), nmax)]
        dns_ = [t_["DN"] for t_ in (G.ROT.get(k) or ROT_LUM.get(k) or {"eletrodutos": []})["eletrodutos"]]
        nao20 = sorted({d_ for d_ in dns_ if d_ != 20})
        tag = G.TID[k] + ("" if modo != "enfiacao" or not nao20 else " " + " ".join(
            (f"{dns_.count(d_)}×Ø{d_}" if dns_.count(d_) > 1 else f"Ø{d_}") for d_ in nao20))   # R07: só o DN ≠ Ø20, compacto
        wtag = mm(CAD.wr(tag, 1.3) * 1.05)
        r0 = cols[0][0]
        wsec = mm(PASSO + 0.8 + (CAD.larg_txt("##1,5", H_SEC) * 0.62 if any(abs(s_ - 2.5) > 1e-6 for _, s_, _ in r0[:1]) else 0))
        cw = [max(larg_linha(r) for r in c) for c in cols]
        cw[0] = max(cw[0], wsec + wtag + mm(0.6))                    # etiqueta T (cinza) sob a 1ª linha, à direita
        cx = [sum(cw[:i]) + mm(3) * i for i in range(len(cols))]
        w = cx[-1] + cw[-1]
        nr = len(cols[0])
        H = hrow * nr
        baixo = mm(TICK / 2 + H_SEC + 1.0)
        ancs = [anc] if anc is not None else [CAD.ponto_medio(ch, fr) for fr in (0.5, 0.35, 0.65, 0.2, 0.8, 0.12, 0.88, 0.42, 0.58, 0.27, 0.73, 0.05, 0.95)]
        feito = None

        def tenta_pos(cands, cruza_el):
            for comp, an, x0, y, fim in sorted(cands, key=lambda t: t[0]):
                bb = (x0, y - baixo, x0 + w, y - baixo + H)
                if not rot.livre(bb):
                    continue
                ini = (an[0] + (fim[0] - an[0]) * 0.04, an[1] + (fim[1] - an[1]) * 0.04)
                if any(CAD.seg_cruza(ini, fim, s0, s1) for s0, s1 in chamadas + (segs_el if cruza_el else [])):
                    continue
                return (x0, y, bb, an, fim)
            return None

        def cands_de(lim_ch, dys, dxs):
            out = []
            for an in ancs:
                for dy in dys:
                    for dx in dxs:
                        x0 = an[0] + dx(w)
                        y = an[1] + dy + baixo
                        rr = cols[0][0] if dy > 0 else cols[0][-1]
                        lx = min(max(an[0], x0 + mm(0.5)), x0 + larg_linha(rr) - mm(0.5))
                        ly = y if dy > 0 else y + H - hrow
                        comp = math.dist(an, (lx, ly))
                        if comp <= lim_ch:
                            out.append((comp, an, x0, y, (lx, ly)))
            return out

        DY = [mm(v) for v in (2.5, 4.5, 6.5, 9, 12)] + [-H - mm(v) for v in (1.5, 3.5, 5.5, 8, 11)]
        DX = [lambda w_: mm(1.5), lambda w_: -mm(1.5) - w_, lambda w_: -w_ / 2, lambda w_: mm(4), lambda w_: -mm(4) - w_,
              lambda w_: -w_ * 0.25, lambda w_: -w_ * 0.75, lambda w_: -w_ * 0.1, lambda w_: -w_ * 0.9, lambda w_: mm(7),
              lambda w_: -mm(7) - w_, lambda w_: mm(10), lambda w_: -mm(10) - w_, lambda w_: mm(13), lambda w_: -mm(13) - w_]
        DY = DY + [mm(14), -H - mm(13)]
        DY2 = DY + [mm(v) for v in (16, 20, 25, 30)] + [-H - mm(v) for v in (14, 18, 23, 28)]
        DY2 += [mm(v) for v in (36, 45, 55)] + [-H - mm(v) for v in (34, 43, 53)]
        if anc is not None:                 # subida do QLG: bloco-tabela "S1" no espaço livre mais próximo, sem chamada
            for r_ in range(10, 260, 6):
                for ang in range(0, 360, 15):
                    x0 = anc[0] + mm(r_) * math.cos(math.radians(ang)) - w / 2
                    y = anc[1] + mm(r_) * math.sin(math.radians(ang))
                    wt = CAD.wr(f"S1 · subida do {G.UNI['quadro']} à laje (eletrodutos do quadro)", mm(H_TXT)) + mm(1)
                    bb = (x0, y - baixo, x0 + max(w, wt), y - baixo + H + mm(5))      # o título largo entra na caixa ocupada
                    if rot.livre(bb):
                        feito = (x0, y, bb, anc, None); break
                if feito:
                    break
        for lim_ch in (mm(8), mm(12), mm(18), mm(24), mm(30)):
            if feito:
                break
            feito = tenta_pos(cands_de(lim_ch, DY2 if lim_ch >= mm(12) else DY, DX), True)
        if not feito:                       # último recurso: a chamada pode cruzar eletroduto, nunca outra chamada
            for lim_ch in (mm(12), mm(20), mm(30), mm(45), mm(65)):
                feito = tenta_pos(cands_de(lim_ch, DY2, DX), False)
                if feito:
                    rot.cruza_el = getattr(rot, "cruza_el", 0) + 1
                    break
        if not feito:
            an = ancs[0]; x0, y = an[0] + mm(3), an[1] + mm(3); bb = (x0, y - baixo, x0 + w, y - baixo + H); fim = (x0, y)
            rot.falhas += 1; feito = (x0, y, bb, an, fim); print("falha", G.TID[k], k, "linhas", len(rows), "larg mm", round(w / CAD.ESC, 1))
        x0, y, bb, an, fim = feito
        rot.ocup.append(bb)
        for ci_, c in enumerate(cols):
            for i, r in enumerate(c):
                desenha_linha(f, x0 + cx[ci_], y + i * hrow, r)
        xt = x0 + max(larg_linha(r0), wsec + wtag + mm(0.6)) - wtag
        f.text("ELE-CIRCUITO", (xt, y - mm(TICK / 2 + H_SEC + 0.5)), tag, mm(1.3), cor=8, reg=False)
        if fim is None:                     # subida: título no bloco e etiqueta "S1" junto ao símbolo
            f.text("ELE-CIRCUITO", (x0, bb[3] - mm(3.2)), f"S1 · subida do {G.UNI['quadro']} à laje (eletrodutos do quadro)", mm(H_TXT), cor=COR["txt"], reg=False)
            rot.poe("ELE-CIRCUITO", an, ["S1"], mm(H_TXT), cor=COR["txt"], raio=mm(3.5))
            fim = an
        else:
            f.line("ELE-ENFIACAO", an, fim, cor=COR["txt"]); f.circle("ELE-ENFIACAO", an, mm(0.45), cor=COR["txt"])
            chamadas.append((an, fim))
        txt = "|".join(";".join(f"{ci}:{','.join((k_ + (lab or '')) for k_, lab in m)}" for ci, s, m in r) for r in rows)
        f.text("ELE-CONF", (x0, y), f"{G.TID[k]}#{txt}", mm(0.5), reg=False)                 # registro usa só o TID
        conf.append((k, txt, math.dist(an, fim) / CAD.ESC))
    rot.chamadas_longas = longas
    SITCOR = {"manter": 1, "alterar": 6, "novo": 150}             # novo em azul escuro (o ciano da planta some no branco)
    g1 = dict(total=0, ok=0, cruza=0, longa=0, falha=0, maior_chamada_mm=0.0, linhas_max=0)   # longa = chamada > 10 mm
    no_det = (lambda x, y: next((l_ for l_, t_, (a0, b0, a1, b1), p_ in getattr(G, "DETALHES_REG", []) if a0 <= x <= a1 and b0 <= y <= b1), None))
    if getattr(G, "LITERAL", None) and modo != "enfiacao" and (regiao is None or G1_DET):
        H1, LIM1 = mm(2.0), mm(10)                         # R06: texto ≥ 2,0 mm, ≤ 3 linhas, chamada ≤ 10 mm
        lideres = []
        if regiao is None:
            G1_DET.clear(); G1_NOTAS.clear()
        _cds = []                                          # ponto em destaque num conjunto misto: bloco próprio, na cor do destaque
        for cj, fim in caixas_desenhadas:
            d_ = [i for i in cj["ids"] if DEST and i in DEST["ids"]]
            if d_ and len(d_) < len(cj["ids"]):
                _cds += [(dict(cj, ids=[i for i in cj["ids"] if i not in d_]), fim), (dict(cj, ids=d_), fim)]
            else:
                _cds.append((cj, fim))
        _itens = sorted(_cds, key=lambda t: -sum(len(G.LITERAL.get(i, "")) for i in t[0]["ids"]))
        # 2603 (opção "g1_clareza"): 1ª passada só com chamada ≤ 10 mm e 3 linhas, para todos, com busca fina; o que sobrar
        # vai à 2ª; chamada > 25 mm vira "ver G1-n" + lista; o bloco não fica sobre a linha de uma fita
        _clareza = bool(G.PLANTA.get("g1_clareza"))
        _g1_bbs = []
        # 1ª: chamada ≤ 10 mm com folga entre blocos; 2ª: idem sem a folga; 3ª: o resto (chamada ≤ 25 mm ou lista)
        _passes = [(("ok",), (3, 2, 1)), (("ok",), (3, 2, 1)), (None, (3, 4, 5))] if _clareza else [(None, (3, 4, 5))]
        if _clareza:                                       # os mais curtos primeiro (mais blocos perto do ponto)
            _itens = sorted(_itens, key=lambda t: sum(len(G.LITERAL.get(i, "")) for i in t[0]["ids"]))
        _dono = {}                                         # com clareza, o texto de um ponto (ID) sai uma vez só, no 1º conjunto
        for cj, fim in _itens:
            for i in cj["ids"]:
                _dono.setdefault(i, id(cj))
        for _pi, (_regras_p, _mls) in enumerate(_passes):
          _prox = []
          for cj, fim in _itens:
              txts = list(dict.fromkeys(G.LITERAL[i] for i in cj["ids"] if G.LITERAL.get(i) and not (_clareza and _dono.get(i) != id(cj))))   # 2603: caixa com 2 IDs e o mesmo texto; com clareza, o texto de um ponto sai uma vez só
              if not txts:
                  continue
              if regiao is not None and not (set(cj["ids"]) & set(G1_DET)):
                  continue                                   # no detalhe: só os blocos que não couberam na planta de pontos
              cor = next((SITCOR.get(G.SIT.get(i)) for i in cj["ids"] if G.LITERAL.get(i) and SITCOR.get(G.SIT.get(i)) is not None), 7)
              if DEST and set(cj["ids"]) & DEST["ids"]:
                  cor = DEST["cor"]
              txt = " + ".join(txts)
              if _pi == 0:
                  g1["total"] += 1
              achou = None
              for max_l in _mls:                             # 3 linhas é a regra; 4 e 5 só quando não houver lugar (contado)
                n_ = max(18, math.ceil(len(txt) / max_l))
                while len(quebra(txt, n_)) > max_l:
                    n_ += 2
                linhas = quebra(txt, n_)
                w = max(CAD.larg_txt(l_, H1) for l_ in linhas); Hh = len(linhas) * H1 * 1.45
                _reg_pad = ("ok", "longa", "distante") if modo == "pontos" else ("ok", "cruza", "longa", "distante")
                if _clareza and regiao is None and modo == "pontos":
                    _reg_pad = ("ok", "longa")                 # 2603: chamada > 25 mm (outro cômodo) vira "ver G1-n" + lista
                for regra in (_regras_p or _reg_pad):
                    lim_r = {"ok": LIM1, "cruza": LIM1, "longa": mm(25), "distante": mm(120)}[regra]
                    cands = []
                    _fino = len(_passes) > 1 and _pi < len(_passes) - 1          # 1ª passada: busca fina (raio a cada 0,5 mm, ângulo a cada 10°)
                    _raios = [1.5 + 0.5 * k for k in range(18)] if _fino else (1.5, 3, 4.5, 6, 8, 10, 13, 16, 20, 25, 30, 36, 43, 51, 60, 70, 82, 95, 108, 120)
                    for r_ in [mm(v) for v in _raios]:
                        if r_ > lim_r:
                            break
                        for ang in range(0, 360, 10 if _fino else 15):
                            a_ = math.radians(ang)
                            cx_, cy_ = fim[0] + r_ * math.cos(a_), fim[1] + r_ * math.sin(a_)
                            x0 = cx_ if math.cos(a_) >= -0.1 else cx_ - w
                            y0 = cy_ - Hh / 2 if abs(math.sin(a_)) < 0.7 else (cy_ if math.sin(a_) > 0 else cy_ - Hh)
                            bb = (x0, y0, x0 + w, y0 + Hh)
                            px = min(max(fim[0], bb[0]), bb[2]); py = min(max(fim[1], bb[1]), bb[3])
                            L_ = math.dist(fim, (px, py))
                            if L_ > lim_r:
                                continue
                            cands.append((L_, bb, (px, py)))
                    for L_, bb, pp in sorted(cands, key=lambda t: t[0]):
                        if not rot.livre(bb):
                            continue
                        if _clareza and any(CAD._corta(s0, s1, bb) is not None for s0, s1 in segs_fita):
                            continue
                        if _clareza:                       # entre blocos do original: folga de 0,6 mm; chamada não atravessa outro bloco
                            _sep = lambda u, v: u[2] < v[0] or u[0] > v[2] or u[3] < v[1] or u[1] > v[3]
                            _pad = (bb[0] - mm(0.6), bb[1] - mm(0.6), bb[2] + mm(0.6), bb[3] + mm(0.6))
                            if _pi == 0 and not all(_sep(_pad, o_) for o_ in _g1_bbs):
                                continue
                            if L_ > mm(1.0) and any(CAD._corta(fim, pp, o_) is not None for o_ in _g1_bbs):
                                continue
                            if any(CAD._corta(s0, s1, bb) is not None for s0, s1 in lideres):
                                continue
                        d_ = max(math.dist(fim, pp), 1e-9)          # R07: folga FIXA de 0,3 mm (5 % escondia o ramal chegando à caixa)
                        ini = (fim[0] + (pp[0] - fim[0]) * mm(0.3) / d_, fim[1] + (pp[1] - fim[1]) * mm(0.3) / d_)
                        if L_ > mm(1.0) and any(CAD.seg_cruza(ini, pp, s0, s1) for s0, s1 in chamadas + lideres):
                            continue
                        if (regra == "ok" or modo == "pontos") and L_ > mm(1.0) and any(CAD.seg_cruza(ini, pp, s0, s1) for s0, s1 in segs_el):
                            continue
                        achou = (regra, L_, bb, pp); break
                    if achou:
                        break
                if achou:
                    if max_l > 3:
                        g1["mais_de_3_linhas"] = g1.get("mais_de_3_linhas", 0) + 1
                    break
              if not achou and _pi < len(_passes) - 1:
                  _prox.append((cj, fim)); continue
              g1["linhas_max"] = max(g1["linhas_max"], len(linhas))
              if achou:
                  regra, L_, bb, pp = achou
                  g1["longa" if regra == "distante" else regra] += 1
                  if regra != "ok":
                      g1.setdefault("longa_ids", []).append((cj["ids"], round(L_ / CAD.ESC, 1)))
              elif regiao is None and modo == "pontos" and no_det(*cj["pt"]) and G.PLANTA.get("g1_fora", "detalhe") == "detalhe":
                  let_ = no_det(*cj["pt"])                   # não coube sem cruzar eletroduto: balão para o detalhe (EL-07)
                  G1_DET.extend(cj["ids"]); g1["no_detalhe"] = g1.get("no_detalhe", 0) + 1; g1.setdefault("detalhe_ids", []).append(cj["ids"])
                  rot.poe("ELE-TEXTO-ORIG", fim, [f"ver DET. {let_} (EL-07)"], mm(1.8), cor=cor, raio=mm(3.0))
                  continue
              elif regiao is None and modo == "pontos":    # fora dos detalhes: referência curta junto ao ponto + lista na folha
                  n_g1 = len(G1_NOTAS) + 1
                  G1_NOTAS.append((f"G1-{n_g1}", cj["ids"], txt, cor))
                  g1["na_lista"] = g1.get("na_lista", 0) + 1; g1.setdefault("lista_ids", []).append(cj["ids"])
                  rot.poe("ELE-TEXTO-ORIG", fim, [f"ver G1-{n_g1}"], mm(1.8), cor=cor, raio=mm(3.0))
                  continue
              else:
                  L_, bb, pp = 0.0, (fim[0] + mm(2), fim[1] + mm(2), fim[0] + mm(2) + w, fim[1] + mm(2) + Hh), fim
                  g1["falha"] += 1; rot.falhas += 1; g1.setdefault("falha_ids", []).append(cj["ids"])
              g1["maior_chamada_mm"] = max(g1["maior_chamada_mm"], round(L_ / CAD.ESC, 1))
              rot.ocup.append(bb); _g1_bbs.append(bb)
              for i_, l_ in enumerate(linhas):
                  f.text("ELE-TEXTO-ORIG", (bb[0], bb[3] - (i_ + 1) * H1 * 1.45 + 0.3 * H1), l_, H1, cor)
              if L_ > mm(1.0):
                  f.line("ELE-TEXTO-ORIG", fim, pp, cor=cor); lideres.append((fim, pp))

          _itens = _prox
    if DEST and regiao is None:                            # nota (planta de pontos) ou etiqueta curta (planta de enfiação) do destaque
        for i_, tx_ in (DEST["tags"] if modo == "enfiacao" else DEST["notas"]).items():
            an_ = centro.get(i_) or (M(*F5.LUM[i_][:2]) if i_ in F5.LUM else None)
            if an_ is not None:
                rot.poe("ELE-TEXTO-ORIG", an_, [tx_] if isinstance(tx_, str) else list(tx_), mm(2.0), cor=DEST["cor"], raio=mm(5.0))
    rot.g1 = g1
    if regiao is None:
        registra_pontos(f)
    return f, rot, conf, log_luz


def textos_folha(f, titulo="EL-01 · PLANTA ELÉTRICA — pontos, comandos, circuitos, eletrodutos e condutores", subtitulo=None):
    T = lambda xp, yp, s, h=2.2, cor=7: f.text("ELE-TEXTO", P(xp, yp), s, mm(h), cor=cor, reg=False)
    T(22, 586.5, titulo, 5.0)
    if subtitulo:
        T(22, 580.5, subtitulo, 2.6)
    # simbologia (coluna direita)
    x0, y = 676, 578
    T(x0, y, "SIMBOLOGIA ELÉTRICA", 3.2)
    linhas = [("luz", "Ponto de luz no teto: potência (W) / circuito | comando"), ("spot", "Luminária do grupo (spot, pendente)"),
              ("fita", "Fita/perfil LED 12 V (traço-ponto; fonte no ponto de luz)"), ("S", "Interruptor simples"), ("P", "Interruptor paralelo"),
              ("I", "Interruptor intermediário"), ("baixa", "Tomada baixa (h ≤ 0,50 m)"), ("media", "Tomada média (0,50 < h < 2,00 m)"),
              ("alta", "Tomada alta (h ≥ 2,00 m)"), ("a20", "Tomada 20 A (círculo)"), ("piso", "Ponto no piso / rodabase"),
              ("el", "Eletroduto no teto / parede"), ("elp", "Eletroduto no piso"), ("sobe", f"Eletroduto que sobe ({G.UNI['quadro']} → laje)"),
              ("no", "Derivação (caixa no teto)"), ("qd", "Quadro de distribuição"), ("marcas", "Condutores: fase · neutro · retorno (letra) · viajantes (v / n×v + letra) · terra; T01…: trecho (EL-05)")]
    if DEST and DEST["legenda"]:
        linhas.append(("dest", DEST["legenda"]))
    for i, (tp, s) in enumerate(linhas):
        yy = y - 8 - 7.6 * i; c = P(x0 + 5, yy + 0.8)
        if tp == "luz":
            circ_dividido(f, c, 100, 1, "a")
        elif tp == "spot":
            f.circle("ELE-TEXTO", c, mm(1.5), cor=COR["pt"])
        elif tp == "fita":
            f.pline("ELE-FITA", [(c[0] - mm(4), c[1]), (c[0] + mm(4), c[1])], larg=mm(0.35), cor=COR["pt"])
        elif tp in ("S", "P", "I"):
            interruptor(f, c, tp)
        elif tp in ("baixa", "media", "alta"):
            triangulo(f, c, tp, False)
        elif tp == "a20":
            triangulo(f, c, "baixa", True)
        elif tp == "piso":
            s_ = mm(2.4); f.rect("ELE-TEXTO", (c[0] - s_, c[1] - s_), (c[0] + s_, c[1] + s_), cor=COR["pt"]); f.circle("ELE-TEXTO", c, s_ * .7, cor=COR["pt"])
        elif tp == "el":
            f.pline("ELE-TEXTO", [(c[0] - mm(4), c[1]), (c[0] + mm(4), c[1])], larg=mm(0.45), cor=COR["el"])
        elif tp == "elp":
            f.pline("ELE-ELETRODUTO-PISO-PAREDE", [(c[0] - mm(4), c[1]), (c[0] + mm(4), c[1])], larg=mm(0.45), cor=COR["el"])
        elif tp == "sobe":
            f.circle("ELE-TEXTO", c, mm(2.2), cor=COR["el"]); f.line("ELE-TEXTO", c, (c[0] + mm(3), c[1] + mm(3)), cor=COR["el"])
        elif tp == "no":
            f.circle("ELE-TEXTO", c, mm(0.7), cor=COR["txt"])
        elif tp == "qd":
            a, b = (c[0] - mm(4), c[1] - mm(2)), (c[0] + mm(4), c[1] + mm(2)); f.rect("ELE-TEXTO", a, b); f.solid("ELE-TEXTO", [a, (b[0], a[1]), b])
        elif tp == "marcas":
            desenha_linha(f, c[0] - mm(5), c[1], [(1, 2.5, [("F", None), ("N", None), ("R", "a"), ("V", "v"), ("T", None)])])
        elif tp == "dest":
            f.pline("ELE-TEXTO", [(c[0] - mm(4), c[1] + mm(1.2)), (c[0] + mm(4), c[1] + mm(1.2))], larg=mm(0.6), cor=DEST["cor"])
            triangulo(f, (c[0], c[1] - mm(1.6)), "media", True, cor=DEST["cor"])
        T(x0 + (24 if tp == "marcas" else 13), yy, s, 2.0, cor=(DEST["cor"] if tp == "dest" else 7))
    # comandos (grupo → letra)
    y2 = y - 8 - 7.6 * len(linhas) - 4
    T(x0, y2, G.TEXTOS["comandos"], 3.0)
    for i, (cod, nome, tipo, caixas) in enumerate(CMD_TAB):
        T(x0, y2 - 5.5 - 3.6 * i, f"{cod:<4} {nome} · {tipo} · {caixas}", 1.8)
    if G1_NOTAS and subtitulo and "EL-01A" in titulo:  # textos do original que não couberam junto ao ponto sem cruzar eletroduto
        y3 = y2 - 5.5 - 3.6 * len(CMD_TAB) - 8
        T(x0, y3, "TEXTO DO ORIGINAL FORA DA PLANTA (sem lugar junto ao ponto)", 2.6)
        y3 -= 5
        for cod, ids, txt, cor in G1_NOTAS:
            for j_, l_ in enumerate(quebra(f"{cod} · {' + '.join(ids)}: {txt}", 70)):
                T(x0, y3, l_, 2.0, cor=cor); y3 -= 3.4
            y3 -= 1.5
    # notas gerais (faixa inferior)
    xn, yn = G.PLANTA["notas_xy"]
    T(xn, yn, "NOTAS GERAIS", 3.2)
    notas = G.NOTAS_EL01
    for i, s in enumerate(notas):
        T(xn, yn - 6 - 4.3 * i, s, 2.0)


def T(f, x, y, s, h=1.8, cor=7, al="l", lay="ELE-TEXTO"):
    dx = 0 if al == "l" else -wr(s, h) / 2 if al == "c" else -wr(s, h)
    f.text(lay, P(x + dx, y), s, h * CAD.ESC, cor=cor, reg=False)


def Lp(f, a, b, cor=7, lay="ELE-QUADRO"):
    f.line(lay, P(*a), P(*b), cor=cor)


def fill(f, a, b, cor):
    f.solid("ELE-QUADRO", [P(a[0], a[1]), P(b[0], a[1]), P(a[0], b[1]), P(b[0], b[1])], cor=cor)


def marca(f, x, y, k, lab=None, lay="ELE-ENFIACAO"):
    """Marca de condutor em mm de papel sobre uma linha horizontal em y (medidas do DWG de referência)."""
    h = TICK / 2
    if k == "F":
        Lp(f, (x, y - h), (x, y + h), COR["F"], lay)
    elif k == "N":
        Lp(f, (x, y - h), (x, y + h), COR["N"], lay); Lp(f, (x, y + h), (x - HOOK, y + h), COR["N"], lay)
    elif k == "T":
        Lp(f, (x, y), (x, y + TSTEM), COR["T"], lay); Lp(f, (x - TBAR / 2, y + TSTEM), (x + TBAR / 2, y + TSTEM), COR["T"], lay)
    else:
        Lp(f, (x, y - RET / 2), (x, y + RET / 2), COR["R"], lay)
    if lab:
        T(f, x - 0.5, y + RET / 2 + 0.4, lab, 1.5, lay="ELE-CIRCUITO")


def marcas(f, x, y, ks, circ=None, sec=None):
    """Grupo de marcas a partir de x: circuito acima, "##seção" abaixo quando ≠ 2,5. Retorna o x final."""
    if circ is not None:
        T(f, x - 0.6, y + TICK / 2 + 0.7, str(circ), 1.8, lay="ELE-CIRCUITO")
    if sec is not None and abs(sec - 2.5) > 1e-6:
        T(f, x - 1.0, y - TICK / 2 - 1.9, f"##{sec:.1f}".replace(".", ","), 1.6, lay="ELE-CIRCUITO")
    for k in ks:
        kk, lab = (k.split(":") + [None])[:2]
        marca(f, x, y, kk, lab)
        x += max(PASSO, wr(lab, 1.5) + 0.8) if lab else PASSO
    return x


def disjuntor(f, x, y, rot=None, fase=True):
    """Disjuntor como arco (convenção da referência): dois terminais e arco por cima; rótulo "1P/10A" acima."""
    r = 3.6
    pts = [P(x + r - r * math.cos(math.radians(a)), y + 0.6 + r * 0.55 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    f.pline("ELE-QUADRO", pts, cor=7)
    f.circle("ELE-QUADRO", P(x, y), 0.6 * CAD.ESC, cor=7); f.circle("ELE-QUADRO", P(x + 2 * r, y), 0.6 * CAD.ESC, cor=7)
    if fase:
        Lp(f, (x + r, y + 0.6 + r * 0.55 - 1.0), (x + r, y + 0.6 + r * 0.55 + 1.0), COR["F"])
    if rot:
        T(f, x + r, y + 4.4, rot, 1.7, al="c")
    return x + 2 * r


def dr(f, x, y, rot1, rot2):
    """DR em bloco: barras grossas nas pontas e caixa "DR 4P" (convenção da referência)."""
    for xx in (x, x + 16):
        fill(f, (xx - 0.5, y - 2.4), (xx + 0.5, y + 2.4), 7)
    Lp(f, (x + 0.5, y), (x + 4, y)); Lp(f, (x + 12, y), (x + 15.5, y))
    f.rect("ELE-QUADRO", P(x + 4, y - 2.6), P(x + 12, y + 2.6), cor=7)
    Lp(f, (x + 5, y + 3.4), (x + 11, y + 3.4)); Lp(f, (x + 6, y + 2.6), (x + 6, y + 3.4)); Lp(f, (x + 10, y + 2.6), (x + 10, y + 3.4))
    T(f, x + 8, y + 0.3, "DR", 1.5, al="c"); T(f, x + 8, y - 1.9, "4P", 1.5, al="c")
    T(f, x + 8, y - 6.0, rot1, 1.6, al="c"); T(f, x + 8, y - 8.4, rot2, 1.6, al="c")
    return x + 16


def wrap(s, h, w):
    out, cur = [], ""
    for p in s.split(" "):
        if wr((cur + " " + p).strip(), h) > w:
            out.append(cur); cur = p
        else:
            cur = (cur + " " + p).strip()
    return out + [cur]


def rot_disj(c):
    d = c["disjuntor"].split(" (")[0]                     # "C10 1P"
    curva, pol = d.split(" ")
    return f"{pol}/{curva[1:]}A {curva[0]}" + ("*" if c["n"] == 12 else "")


def folha_unifilar():
    f = CAD.Folha("EL-02")
    tt = QUA["totais"]; de = tt["demanda"]
    T(f, 25, 279, f"EL-02 · DIAGRAMA UNIFILAR — {G.UNI['quadro']}", 3.5)
    T(f, 25, 272, G.UNI["painel"], 2.2)
    T(f, 25, 267.5, f"POT. INSTALADA: {br(tt['va_total'])} VA", 2.2)
    T(f, 25, 263, "POT. DEMANDADA: " + G.UNI["demandada"], 2.2)
    XB, XS, XD, XM, XP, XC = 92, 132, 150, 170, 250, 253     # barramento, sub-barramento do DR, disjuntor, marcas, POT, caixa
    PIT = 8.4
    grupos_dr = [sorted(g["circuitos"], key=lambda n: CIRC[n]["posicoes"][0]) for g in QUA["grupos"]]
    y = 240
    linhas = []
    for gi, g in enumerate(grupos_dr):
        ys = [y - PIT * i for i in range(len(g))]
        linhas.append((gi, g, ys))
        y = ys[-1] - PIT - 4
    yres = [y - PIT * i for i in range(len(G.UNI["reservas"]))]
    ytopo, ybase = 252, (yres[-1] if yres else linhas[-1][2][-1])     # quadro sem reserva: o barramento termina no último grupo
    # entrada: alimentador e geral
    ye = 252
    Lp(f, (24, ye), (XB, ye))
    T(f, 26, ye + 2.0, G.UNI["quadro"], 2.0)
    x = 38
    for k in ("F", "F", "F", "N", "T"):
        marca(f, x, ye, k); x += PASSO
    T(f, 37, ye - TICK / 2 - 2.6, G.UNI["entrada_secao"], 1.6, lay="ELE-CIRCUITO")
    disjuntor(f, 62, ye, G.UNI["geral"])
    T(f, 59, ye - 4.6, G.UNI["geral_obs"], 1.5, cor=8)
    Lp(f, (XB, ytopo), (XB, ybase))
    f.circle("ELE-QUADRO", P(XB, ye), 0.7 * CAD.ESC, cor=7)
    # grupos DR
    for gi, g, ys in linhas:
        gr = QUA["grupos"][gi]
        ym = (ys[0] + ys[-1]) / 2
        Lp(f, (XB, ym), (XB + 10, ym)); f.circle("ELE-QUADRO", P(XB, ym), 0.7 * CAD.ESC, cor=7)
        fill(f, (XB - 0.6, ym - 0.6), (XB + 0.6, ym + 0.6), 7)
        xr = dr(f, XB + 10, ym, *G.UNI["dr"][gi])
        Lp(f, (xr, ym), (XS, ym))
        Lp(f, (XS, ys[0] + 3), (XS, ys[-1] - 3))
        fill(f, (XS - 0.6, ym - 0.6), (XS + 0.6, ym + 0.6), 7)
        for n, yy in zip(g, ys):
            c = CIRC[n]
            fill(f, (XS - 0.6, yy - 0.6), (XS + 0.6, yy + 0.6), 7)
            Lp(f, (XS, yy), (XD, yy))
            xe = disjuntor(f, XD, yy, rot_disj(c))
            T(f, XS + 2.5, yy + 0.7, f"{c['trilho']}·{'/'.join(str(p) for p in c['posicoes'])}", 1.4, cor=8)
            Lp(f, (xe, yy), (XC, yy))
            ks = ["F", "N", "T"] if c["tensao"] == 127 else ["F", "F", "T"]
            marcas(f, XM, yy, ks, circ=n, sec=c["secao_F"])
            T(f, XP, yy + 0.8, f"POT: {br(c['va'])} VA", 1.6, al="r")
            fs = c["fases"]
            T(f, XP, yy - 2.6, ("FASE: " + fs) if len(fs) == 1 else f"FASES: {fs[0]}-{fs[1]}", 1.6, al="r")
            f.rect("ELE-QUADRO", P(XC, yy - 3.4), P(XC + 98, yy + 3.4), cor=7)
            ls = wrap(f"{n} - {c['descricao'].upper()}", 1.4, 95)
            if len(ls) > 2:
                ls = [ls[0], ls[1][:max(3, len(ls[1]) - 2)] + "…"]
            for i, s in enumerate(ls):
                T(f, XC + 1.2, yy + (0.9 - 2.5 * i if len(ls) == 2 else -0.6), s, 1.4, cor=(DEST["cor"] if DEST and n in DEST["circuitos"] else 7))
    # reservas
    for i, (yy, onde) in enumerate(zip(yres, G.UNI["reservas"])):
        fill(f, (XB - 0.6, yy - 0.6), (XB + 0.6, yy + 0.6), 7)
        Lp(f, (XB, yy), (XD, yy))
        disjuntor(f, XD, yy, fase=False)
        Lp(f, (XD + 7.2, yy), (XC, yy))
        f.rect("ELE-QUADRO", P(XC, yy - 3.4), P(XC + 98, yy + 3.4), cor=7)
        T(f, XC + 1.2, yy - 0.6, f"{len(CIRC) + 1 + i} - {onde}", 1.55)
    # notas
    nt = ["NOTAS"] + G.UNI["notas"]
    for i, s in enumerate(nt):
        T(f, 25, 49 - 4.2 * i, s, 2.0 if i == 0 else 1.6)
    moldura(f, f"Diagrama unifilar do {G.UNI['quadro']}", "EL-02")
    return f


def tabela2(f, x, y, cols, rows, h=1.5, rowh=3.3, cabh=6.2, negrito=()):
    """cols: [(título, largura, alinhamento)]; título com "\\n" quebra em 2 linhas. Cabeçalho sombreado (cor 254)."""
    W = sum(w for _, w, _ in cols)
    fill(f, (x, y - cabh), (x + W, y), 254)
    xx = x
    for t, w, a in cols:
        ls = t.split("\n")
        for i, s in enumerate(ls):
            T(f, xx + w / 2, y - cabh / 2 + 0.6 + (len(ls) - 1) * 1.1 - 2.3 * i - 0.6, s, h, al="c", lay="ELE-QUADRO")
        xx += w
    yb = y - cabh - rowh * len(rows)
    f.rect("ELE-QUADRO", P(x, yb), P(x + W, y), cor=7)
    Lp(f, (x, y - cabh), (x + W, y - cabh))
    for i in range(1, len(rows)):
        Lp(f, (x, y - cabh - rowh * i), (x + W, y - cabh - rowh * i), cor=8)
    xx = x
    for t, w, a in cols[:-1]:
        xx += w
        Lp(f, (xx, y), (xx, yb), cor=8)
    for r, row in enumerate(rows):
        yy = y - cabh - rowh * (r + 1) + (rowh - h) / 2
        xx = x
        for (t, w, a), v in zip(cols, row):
            s = str(v)
            while wr(s, h) > w - 1.4 and len(s) > 3:
                s = s[:-2] + "…"
            px = xx + 0.9 if a == "l" else xx + w / 2 if a == "c" else xx + w - 0.9
            T(f, px, yy, s, h, al=a, lay="ELE-QUADRO")
            xx += w
    return yb


def quadro_cargas_dados():
    linhas, fase = [], {"A": 0, "B": 0, "C": 0}
    for n in sorted(CIRC):
        c = CIRC[n]
        fp = G.FP.get(n, G.FP_PADRAO)
        va = c["va"]
        por = {k: 0 for k in "ABC"}
        for ph in c["fases"]:
            por[ph] += va / len(c["fases"])
        for k in "ABC":
            fase[k] += por[k]
        sec = f"{c['secao_F']:.1f}".replace(".", ",")
        linhas.append([n, c["descricao"], f"{c['tensao']} V", "F+N+T" if c["tensao"] == 127 else "F+F+T", br(va * fp),
                       f"{fp:.2f}".replace(".", ","), br(va), c["disjuntor"].split(" (")[0] + ("*" if n == 12 else ""), sec,
                       br(c["dv_pct"], 2), "AC (exist.)" if "IDR" in c["dr"] else "A (novo)",
                       *(br(por[k]) if por[k] else "—" for k in "ABC")])
    return linhas, fase


def folha_quadro():
    f = CAD.Folha("EL-03")
    tt = QUA["totais"]; de = tt["demanda"]; pf = tt["por_fase_va"]
    T(f, 25, 279, "EL-03 · QUADRO DE CARGAS, DEMANDA, TOTAIS DO PAINEL, ARRANJO DOS TRILHOS E ETIQUETAS", 3.5)
    x0, W = 22, 388
    fill(f, (x0, 268), (x0 + W, 274), 30)
    T(f, x0 + W / 2, 269.6, "Quadro de Cargas", 2.6, al="c", lay="ELE-QUADRO")
    fill(f, (x0, 263.5), (x0 + W, 268), 254)
    T(f, x0 + W / 2, 264.8, G.UNI["quadro"], 2.2, al="c", lay="ELE-QUADRO")
    f.rect("ELE-QUADRO", P(x0, 263.5), P(x0 + W, 274), cor=7)
    cols = [("Circ.", 11, "c"), ("Descrição", 166, "l"), ("Tensão", 14, "c"), ("Esquema", 17, "c"), ("Pot. (W)", 17, "r"),
            ("FP", 11, "c"), ("Pot. (VA)", 17, "r"), ("Disj.", 20, "c"), ("Condutor\n(mm²)", 18, "c"), ("ΔV (%)", 15, "r"),
            ("DR", 22, "c"), ("Fase A\n(VA)", 20, "r"), ("Fase B\n(VA)", 20, "r"), ("Fase C\n(VA)", 20, "r")]
    assert sum(w for _, w, _ in cols) == W
    linhas, fase = quadro_cargas_dados()
    for k in "ABC":
        assert abs(fase[k] - pf[k]) <= 0.5 * len(QUA["circuitos"]), (k, fase[k], pf[k])   # arredondamento por circuito (2603: 1 VA)
    yb = tabela2(f, x0, 263.5, cols, linhas)
    xs = x0 + W - 60
    linhas_fase = G.QC.get("linhas_fase") or [("Potência por fase:", [br(pf[k]) + " VA" for k in "ABC"]),
                                              ("Corrente por fase (127 V):", [br(pf[k] / 127, 1) + " A" for k in "ABC"])]
    for i, (rot, vals) in enumerate(linhas_fase):
        yy = yb - 3.3 * (i + 1)
        T(f, xs - 1.2, yy + 0.9, rot, 1.5, al="r", lay="ELE-QUADRO")
        f.rect("ELE-QUADRO", P(xs, yy), P(xs + 60, yy + 3.3), cor=7)
        for j, v in enumerate(vals):
            T(f, xs + 20 * (j + 1) - 0.9, yy + 0.9, v, 1.5, al="r", lay="ELE-QUADRO")
            if j:
                Lp(f, (xs + 20 * j, yy), (xs + 20 * j, yy + 3.3), cor=8)
    for i_, s_ in enumerate(G.QC["notas_quadro"]):
        T(f, x0, yb - 3.3 * len(linhas_fase) + 0.9 - 3.3 * i_, s_, 1.4, cor=8)
    # tipo de demanda (esquerda) e totais do painel (direita da demanda)
    yd = yb - 14 - 3.3 * (len(linhas_fase) - 2)
    cols_d = [(G.QC["demanda_titulo"], 108, "l"), ("Potência\ninstalada (VA)", 24, "r"),
              ("Fator de\ndemanda", 17, "c"), ("Potência\ndemandada (VA)", 26, "r")]
    rows_d = G.QC["demanda_linhas"]
    yt = tabela2(f, x0, yd, cols_d, rows_d)
    for i_, s_ in enumerate(G.QC["demanda_notas"]):
        T(f, x0, yt - 3.2 - 2.4 * i_, s_, 1.4, cor=8)
    It = tt["va_total"] / (math.sqrt(3) * 220)
    cols_t = [("Totais do painel", 50, "r"), ("", 62, "l")]
    rows_t = G.QC["totais"]
    tabela2(f, x0 + 180, yd, cols_t, rows_t)
    # atenção — demanda
    ya = yt - 10
    f.rect("ELE-QUADRO", P(x0, ya - 25), P(x0 + 292, ya), cor=1)
    T(f, x0 + 2, ya - 4.5, G.QC["atencao_titulo"], 2.3, cor=1)
    nd = G.QC["atencao"]
    for k, s in enumerate(nd):
        T(f, x0 + 2, ya - 9 - 3.6 * k, s, 1.6)
    # arranjo dos trilhos (direita, abaixo dos totais)
    xa = 318
    ytr0 = yd
    T(f, xa, ytr0 + 1.5, "ARRANJO DOS TRILHOS E ETIQUETAS", 2.0)
    T(f, xa, ytr0 - 2.0, G.QC["trilhos_sub"], 1.4, cor=8)
    bw = 7.5
    for k, tr in enumerate(G.QC["trilhos"]):
        yt_ = ytr0 - 6 - k * 41
        T(f, xa, yt_, G.QC["trilhos"][tr], 1.6)
        for p in range(1, 13):
            v = QUA["arranjo"][tr][str(p)]
            bx = xa + (p - 1) * bw
            f.rect("ELE-QUADRO", P(bx, yt_ - 36), P(bx + bw - 0.4, yt_ - 2), cor=7)
            T(f, bx + 0.6, yt_ - 4.4, str(p), 1.2, cor=8)
            if v == "↑":
                T(f, bx + 1.5, yt_ - 19, "←", 2.0, cor=8); continue
            if v == "vago":
                T(f, bx + 1.4, yt_ - 19, "vago", 1.2, cor=8); continue
            parts = v.split(" · ")
            txt = G.QC["abrevia"](parts[0])
            # texto vertical (de baixo para cima): até 2 colunas quebradas em palavra; situação no topo da posição
            cl = wrap(txt, 1.2, 25)
            for i, s_ in enumerate(cl[:2]):
                f.text("ELE-QUADRO", P(bx + 3.2 + 2.2 * i, yt_ - 35), s_, 1.2 * CAD.ESC, cor=7, reg=False, ang=90)
            if len(parts) > 1:
                sit = parts[1]
                T(f, bx + 0.5, yt_ - 7.4, sit.upper(), 0.9, cor=(1 if sit in ("novo", "trocado") or "NOVO" in v else 3),
                  lay="ELE-QUADRO")
    moldura(f, "Quadro de cargas, demanda, trilhos e etiquetas", "EL-03")
    return f


def folha_detalhes():
    f = CAD.Folha("EL-04")
    T(f, 25, 279, "EL-04 · DETALHES — enfiação por tipo de comando (com as marcas da planta), cabeceira, caixas e notas", 3.5)
    box = lambda a, b, cor=7: f.rect("ELE-CAIXAS", P(*a), P(*b), cor=cor)

    def diagrama(x, y, titulo, caixas, lum, fios):
        T(f, x, y, titulo, 2.2)
        box((x, y - 14), (x + 12, y - 6)); T(f, x + 6, y - 11, "TETO", 1.5, al="c")
        for i, (nome, ks) in enumerate(caixas):
            cx = x + 34 + 44 * i
            box((cx, y - 40), (cx + 10, y - 32)); T(f, cx + 5, y - 37, nome, 1.8, al="c")
            Lp(f, (x + 6, y - 14), (x + 6, y - 24), lay="ELE-ENFIACAO"); Lp(f, (x + 6, y - 24), (cx + 5, y - 24), lay="ELE-ENFIACAO")
            Lp(f, (cx + 5, y - 24), (cx + 5, y - 32), lay="ELE-ENFIACAO")
            marcas(f, cx + 5 - 3 - PASSO * len(ks) - sum(1.6 for k in ks if ":" in k), y - 24, ks, circ=None)
        lx = x + 34 + 44 * len(caixas) + 8
        Lp(f, (x + 12, y - 10), (lx - 4, y - 10), lay="ELE-ENFIACAO")
        marcas(f, lx - 22, y - 10, lum)
        c = (lx, y - 10)
        f.circle("ELE-PONTOS", P(*c), 3.4 * CAD.ESC, cor=5)
        Lp(f, (c[0] - 3.4, c[1]), (c[0] + 3.4, c[1]), 5, "ELE-PONTOS"); Lp(f, c, (c[0], c[1] - 3.4), 5, "ELE-PONTOS")
        T(f, c[0], c[1] + 0.8, "W", 1.4, al="c"); T(f, c[0] - 1.7, c[1] - 2.6, "13", 1.2, al="c"); T(f, c[0] + 1.6, c[1] - 2.6, "a", 1.3, al="c")
        for k, s in enumerate(fios):
            T(f, x, y - 46 - 3.6 * k, s, 1.55)

    diagrama(25, 268, "SIMPLES", [("S", ["F", "N", "R:a", "T"])], ["N", "R:a", "T"],
             G.DIAG_FIOS["S"])
    diagrama(25, 210, "PARALELO (three-way)", [("P1", ["F", "N", "V:va", "T"]), ("P2", ["F", "N", "R:a", "V:va", "T"])], ["N", "R:a", "T"],
             G.DIAG_FIOS["P"])
    diagrama(25, 152, "INTERMEDIÁRIO (four-way)", [("P1", ["F", "N", "V:va", "T"]), ("I", ["F", "N", "V:4×va", "T"]),
                                                    ("P2", ["F", "N", "R:a", "V:va", "T"])], ["N", "R:a", "T"],
             G.DIAG_FIOS["I"])
    # como ler as marcas
    xl, yl = 25, 94
    T(f, xl, yl, "COMO LER AS MARCAS (iguais às da planta de enfiação)", 2.2)
    Lp(f, (xl, yl - 9), (xl + 40, yl - 9), lay="ELE-ENFIACAO")
    marcas(f, xl + 3, yl - 9, ["F", "N", "R:a", "V:va", "T"], circ=13, sec=1.5)
    leg = ["fase: traço vermelho · neutro: traço azul com gancho · terra: \"T\" verde",
           "retorno: traço preto curto com a letra do comando (igual à do ponto de luz e do interruptor)",
           "viajantes de um grupo: uma marca preta \"v\" + letra (\"4×va\" quando são mais de 2)",
           "número acima: circuito · \"##1,5\" abaixo: seção quando ≠ 2,5 mm² · até 8 marcas por linha"]
    for k, s in enumerate(leg):
        T(f, xl + 46, yl - 6 - 3.6 * k, s, 1.55)
    G.detalhes_projeto(f, T, Lp, box)               # coluna direita: conteúdo próprio da obra (dados do projeto)
    moldura(f, "Detalhes de enfiação e notas", "EL-04")
    return f


def resumo_tubo(conds, filtro):
    by = {}
    for c in conds:
        ci, fn, s = c.split(":")
        ci = int(ci)
        if ci not in filtro:
            continue
        fn = {"F1": "F", "F2": "F", "PE": "T"}.get(fn, fn)
        if fn == "N" and ci in N2_CIRC:
            fn = "N2"
        if fn in ("V1", "V2"):
            fn = "V"
        by.setdefault((ci, s), {}).setdefault(fn, 0)
        by[(ci, s)][fn] += 1
    out = []
    for (ci, s), d in sorted(by.items()):
        ordem = ["F", "N", "N2", "T", "R", "V"]
        sec = s.replace(".0", "").replace(".", ",")
        out.append(f"{ci}#{sec}:" + " ".join((f"{d[k]}{k}" if d[k] > 1 else k) for k in ordem if k in d))
    return out


def de_para(k, e):
    a, b = k[2:].split("-", 1) if k.startswith("T:") else (None, None)
    if k.startswith("Q:"):
        a_, b_ = k[2:].split("-", 1)
        return f"{a_} → {b_} (sobe)"
    if k.startswith("T:"):
        return f"{a} → {b}"
    hub = min(F5.HUB, key=lambda h: math.hypot(F5.HUB[h][0] - e["path"][0][0], F5.HUB[h][1] - e["path"][0][1]))
    return f"{hub} → {k[2:]}"


def resumo_completo(conds):
    return " | ".join(resumo_tubo(conds, set(range(1, 19))))


def linhas_el05():
    inv = {v: k for k, v in G.TID.items()}
    out = []
    for tid in sorted(inv, key=lambda t: (t[0] != "T", int(t[1:]))):
        k = inv[tid]
        if k in ROT_LUM:                               # interligação de luminárias (R06: entra no anexo e na EL-08)
            e = ROT_LUM[k]
            out.append([tid, f"luminárias {LETRA[k[2:]][0]}{LETRA[k[2:]][1]} ({e['nome']})", "interligação teto", "Ø20",
                        str(e["circuito"]), resumo_completo(e["eletrodutos"][0]["condutores"]), f"{e['comprimento_m']:.1f}".replace(".", ",")])
            continue
        if k not in G.ROT:
            continue
        e = G.ROT[k]
        tipo = "subida" if k.startswith("Q:") else "tronco teto" if k.startswith("T:") else \
            ("piso" if "piso" in e["tipo"] else "ramal teto")
        for i, t in enumerate(e["eletrodutos"]):
            out.append([tid if i == 0 else "", de_para(k, e) if i == 0 else "", tipo if i == 0 else "",
                        f"Ø{t['DN']} ({i + 1}/{len(e['eletrodutos'])})" if len(e["eletrodutos"]) > 1 else f"Ø{t['DN']}",
                        ",".join(str(c) for c in t["circuitos"]), resumo_completo(t["condutores"]),
                        f"{e['comprimento_m']:.1f}".replace(".", ",") if i == 0 else ""])
    return out


def tabela(f, x, y, cols, linhas, h=1.6, cab=None, cor=7):
    """Tabela em mm de papel: cols = [(título, largura)]; desenha grade e texto."""
    rowh = h * 1.9
    W = sum(w for _, w in cols)
    tot = len(linhas) + 1
    f.rect("ELE-QUADRO", P(x, y - tot * rowh), P(x + W, y), cor=cor)
    for i in range(1, tot):
        f.line("ELE-QUADRO", P(x, y - i * rowh), P(x + W, y - i * rowh), cor=8)
    xx = x
    for (t, w) in cols:
        if xx > x:
            f.line("ELE-QUADRO", P(xx, y), P(xx, y - tot * rowh), cor=8)
        f.text("ELE-QUADRO", P(xx + 0.8, y - rowh + 0.6 * h), t, h * CAD.ESC, cor=cor, reg=False)
        xx += w
    for r, lin in enumerate(linhas):
        xx = x
        for (t, w), v in zip(cols, lin):
            s = str(v)
            while larg_txt(s, h) > (w - 1.2) and len(s) > 3:
                s = s[:-2] + "…"
            f.text("ELE-QUADRO", P(xx + 0.8, y - (r + 2) * rowh + 0.6 * h), s, h * CAD.ESC, cor=cor, reg=False)
            xx += w
    return y - tot * rowh


def folha_tabela():
    f = CAD.Folha("EL-05")
    T = lambda xp, yp, s, h=1.8, cor=7: f.text("ELE-TEXTO", P(xp, yp), s, h * CAD.ESC, cor=cor, reg=False)
    T(25, 279, G.TEXTOS["el05_titulo"], 3.5)
    T(25, 274, "Condutores por circuito: nº#seção (mm²): F fase · N neutro · T terra (PE) · R retorno · V viajante. "
               "Eletroduto corrugado PVC; Ø = DN. Comprimento estimado pela " + G.TEXTOS["base_curta"] + " (inclui a vertical).", 1.6)
    rows = linhas_el05()
    cols = [("Trecho", 10), ("De → para", 25), ("Tipo", 15), ("DN", 15), ("Circ.", 13), ("Condutores", 99), ("L m", 9)]
    meio = 65
    y1 = tabela(f, 22, 270, cols, rows[:meio], h=1.2)
    y2 = tabela(f, 22 + sum(w for _, w in cols) + 2, 270, cols, rows[meio:], h=1.2)
    tot = sum(e["comprimento_m"] * len(e["eletrodutos"]) for k, e in list(G.ROT.items()) + list(ROT_LUM.items()) if k != "_hubs")
    T(212, 60, f"{len(G.TID)} trechos · {len(rows)} eletrodutos · {tot:.1f} m de eletroduto na rede modelada (sem sobras)".replace(".", ",", 1).replace(" m de", " m de"), 1.6)
    moldura(f, "Anexo: eletrodutos e enfiação", "EL-05")
    return f, rows

def folha_trechos():
    """EL-08 (R06): planta de identificação dos trechos. Base + só os eletrodutos (teto contínuo, piso tracejado); cada
    trecho e cada interligação com a etiqueta (T25 / L03) e os circuitos, e o DN quando ≠ Ø20. Condutores: ver EL-05."""
    f = CAD.Folha("EL-08")
    lim = P(*G.PLANTA["limites"][0]) + P(*G.PLANTA["limites"][1])
    rot = CAD.Rotulos(f, limites=lim)
    CAD.base(f, G.BASE)
    itens, segs_all = [], []
    for k, e in list(G.ROT.items()) + list(ROT_LUM.items()):
        if k == "_hubs":
            continue
        piso = "piso" in e["tipo"]
        lay = "ELE-ELETRODUTO-PISO-PAREDE" if piso else "ELE-ELETRODUTO-TETO"
        pts = [M(*p) for p in e["path"]]
        if e.get("segs"):
            ss = [(M(*a), M(*b)) for a, b in e["segs"]]
            for a, b in ss:
                f.pline(lay, [a, b], larg=mm(0.5), cor=COR["el"]); segs_all.append((a, b))
            ch = list(max(ss, key=lambda t: math.dist(*t)))
        elif pts[0] == pts[-1]:
            c = pts[0]; f.circle(lay, c, mm(2.2), cor=COR["el"]); ch = [c, c]
        else:
            ch = CAD.chanfra(pts, mm(5)); f.pline(lay, ch, larg=mm(0.5), cor=COR["el"]); segs_all += list(zip(ch, ch[1:]))
        for a, b in zip(ch, ch[1:]):
            rot.ocup.append((min(a[0], b[0]) - mm(0.6), min(a[1], b[1]) - mm(0.6), max(a[0], b[0]) + mm(0.6), max(a[1], b[1]) + mm(0.6)))
        circs = sorted({c for t in e["eletrodutos"] for c in t.get("circuitos", [])})
        dns = [t["DN"] for t in e["eletrodutos"]]
        lin2 = "-".join(str(c) for c in circs) + ("" if all(d == 20 for d in dns) else " · " + "+".join(f"Ø{d}" for d in dns))
        itens.append((G.TID[k], ch, lin2, piso, any(tubo_dest(k, t.get("circuitos")) for t in e["eletrodutos"])))
    q = M(*G.QLG); a, b = (q[0] - mm(10), q[1] - mm(5)), (q[0] + mm(10), q[1])
    f.rect("ELE-QUADRO", a, b, cor=COR["txt"]); f.solid("ELE-QUADRO", [a, (b[0], a[1]), b], cor=COR["txt"]); rot.ocup.append((a[0], a[1], b[0], b[1]))
    for tid, ch, lin2, piso, dst in sorted(itens, key=lambda t: -sum(math.dist(a, b) for a, b in zip(t[1], t[1][1:]))):
        an = CAD.ponto_medio(ch) if ch[0] != ch[-1] else ch[0]
        rot.poe("ELE-TRECHO", an, [f"{tid} · {lin2}"], mm(2.2), cor=(DEST["cor"] if dst else COR["txt"]), raio=mm(2.5))
    T = lambda xp, yp, s_, h=2.2: f.text("ELE-TEXTO", P(xp, yp), s_, mm(h), cor=7, reg=False)
    T(22, 586.5, "EL-08 · PLANTA DE IDENTIFICAÇÃO DOS TRECHOS — eletrodutos, etiqueta do trecho e circuitos", 5.0)
    T(22, 579, "Etiqueta: trecho · circuitos que passam (Ø quando diferente de 20). T = trecho da rede; L = interligação de luminárias do mesmo grupo.", 2.6)
    T(22, 574, "Condutores de cada trecho (fase, neutro, terra, retornos e viajantes, com a seção): ver EL-05. Eletroduto no teto: linha contínua; no piso: tracejada.", 2.6)
    moldura(f, "Planta de identificação dos trechos", "EL-08", f"1:{G.PLANTA['esc']}")
    return f, rot, [t[0] for t in itens]


# ================================================================ EL-06 · planta de cotas de locação (R02)
def faces_parede(base=None):
    """Obstáculos e faces de referência (pt da base), em qualquer ângulo: paredes (contorno, esquadria, preenchimento) e os
    traços cinza 0,57 que vão de parede a parede (caixilho, divisória — as duas pontas a ≤ 3 pt de uma parede) e as peças
    fixas (polígono cinza fechado com ≥ 2 vértices encostados na parede: floreira, marcenaria), estas em POLIS.
    Fora: texto da arquiteta (parede 0,57), móvel solto (cama, tapete, sofá), traço fino e linhas de chamada."""
    base = base or G.BASE
    par = []
    for o in base:
        if o["c"] != "parede" or o["w"] in tuple(CAD.PROJ.get("largura_texto_pt", CAD.LARG_TEXTO)):
            continue
        if o["w"] > 0.6 and len(o["pts"]) == 2:
            (x0, y0), (x1, y1) = o["pts"]
            if abs(x0 - x1) > 0.5 and abs(y0 - y1) > 0.5 and math.hypot(x0 - x1, y0 - y1) < 60:
                continue
        for a, b in zip(o["pts"], o["pts"][1:]):
            if math.dist(a, b) > 0.8:
                par.append((tuple(a), tuple(b)))

    def perto_parede(q, tol=3.0):
        for a, b in par:
            ex, ey = b[0] - a[0], b[1] - a[1]; L2 = ex * ex + ey * ey
            t = max(0.0, min(1.0, ((q[0] - a[0]) * ex + (q[1] - a[1]) * ey) / L2))
            if math.dist(q, (a[0] + ex * t, a[1] + ey * t)) <= tol:
                return True
        return False
    extra = []
    global POLIS
    POLIS = []
    for o in base:
        if o["c"] == "mobiliario" and o["w"] in tuple(CAD.PROJ.get("largura_texto_pt", CAD.LARG_TEXTO)):
            pts = [tuple(p) for p in o["pts"]]
            fechado = len(pts) >= 4 and math.dist(pts[0], pts[-1]) < 1.0
            if fechado:
                if max(math.dist(a, b) for a, b in zip(pts, pts[1:])) > 8.0 and sum(perto_parede(q) for q in pts[:-1]) >= 2:
                    POLIS.append(pts)                    # peça fixa encostada na parede (floreira, marcenaria): obstáculo,
                continue                                 # salvo para o ponto dentro dela; cama e tapete soltos não contam
            for a, b in zip(pts, pts[1:]):
                if math.dist(a, b) > 8.0 and perto_parede(a) and perto_parede(b):
                    extra.append((a, b))
    return par + extra


POLIS = []


def dentro(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def obst(segs, *pts):
    """Obstáculos para uma cota cujas pontas são pts: faces + arestas dos polígonos cinza que não contêm nenhuma ponta."""
    out = list(segs)
    for poly in POLIS:
        if not any(dentro(p, poly) for p in pts):
            out += list(zip(poly, poly[1:]))
    return out


def raio(p, d, segs, eps=0.6):
    """Distância (pt) de p até a 1ª linha na direção unitária d (qualquer ângulo, menos as quase paralelas)."""
    best = None
    for a, b in obst(segs, p):
        ex, ey = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ex, ey)
        if abs(ex * d[0] + ey * d[1]) / L > 0.97:
            continue
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-9:
            continue
        wx, wy = a[0] - p[0], a[1] - p[1]
        t = (wx * ey - wy * ex) / den
        u = (wx * d[1] - wy * d[0]) / den
        if t > eps and -0.01 <= u <= 1.01 and (best is None or t < best):
            best = t
    return (best, (p[0] + d[0] * best, p[1] + d[1] * best)) if best is not None else (None, None)


def cruza_base(a, b, segs, folga=0.8):
    """A linha a–b cruza alguma linha da base fora das pontas?"""
    L = math.dist(a, b)
    if L < 2 * folga:
        return False
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    a2 = (a[0] + u[0] * folga, a[1] + u[1] * folga); b2 = (b[0] - u[0] * folga, b[1] - u[1] * folga)
    return any(CAD.seg_cruza(a2, b2, s0, s1) for s0, s1 in obst(segs, a, b))


def parede_de(p, segs, tol=22.0):
    """Face onde o ponto está (a mais próxima até tol pt; o ponto da F1 é o centro do símbolo, a 6–20 pt da face), sem
    linha da base entre o ponto e a face: devolve (direção da face, normal p/ o cômodo, pé) ou None."""
    melhor = None
    for a, b in segs:
        ex, ey = b[0] - a[0], b[1] - a[1]
        L2 = ex * ex + ey * ey
        if L2 < 36:
            continue
        t = max(0.0, min(1.0, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / L2))
        q = (a[0] + ex * t, a[1] + ey * t)
        dd = math.dist(p, q)
        if dd <= tol and (melhor is None or dd < melhor[0]) and not cruza_base(p, q, segs):
            L = math.sqrt(L2)
            u = (ex / L, ey / L)
            if abs(u[0]) < abs(u[1]) or (abs(u[0]) == abs(u[1]) and u[1] < 0):
                pass
            if u[0] < -1e-6 or (abs(u[0]) < 1e-6 and u[1] < 0):
                u = (-u[0], -u[1])                       # direção canônica (x crescente; vertical para baixo na folha)
            n = (-u[1], u[0])
            if (p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1] < 0:
                n = (-n[0], -n[1])
            melhor = (dd, u, n, q)
    return melhor[1:] if melhor else None


def fmt_cota(m):
    return f"{m:.2f}".replace(".", ",") if m >= 1.0 else f"{round(m * 100):d}"


class Cotas:
    """Desenha cotas (simples e encadeadas) em pt da base, com afastamento mínimo entre paralelas e sem cruzar a base."""
    def __init__(self, f, rot, segs):
        self.f, self.rot, self.segs = f, rot, segs
        self.linhas = []                                 # (a, b) em pt, já desenhadas
        self.min_par = 4.0 * CAD.ESC / CAD.K             # 4 mm de papel em pt da base
        self.desloc = self.curtas = 0
        self.reg = []

    def _conflito(self, a, b):
        u = ((b[0] - a[0]), (b[1] - a[1])); L = math.hypot(*u); u = (u[0] / L, u[1] / L)
        for c, d in self.linhas:
            v = (d[0] - c[0], d[1] - c[1]); Lv = math.hypot(*v)
            if Lv < 1e-6 or abs(u[0] * v[1] - u[1] * v[0]) / Lv > 0.05:
                continue                                 # não paralela
            dist = abs((c[0] - a[0]) * -u[1] + (c[1] - a[1]) * u[0])
            t1 = ((c[0] - a[0]) * u[0] + (c[1] - a[1]) * u[1]); t2 = ((d[0] - a[0]) * u[0] + (d[1] - a[1]) * u[1])
            sobre = min(L, max(t1, t2)) - max(0.0, min(t1, t2))
            if dist < self.min_par and sobre > 0.5 and not (dist < 0.3 and sobre < 0.6):
                return True
        return False

    def _texto(self, a, b, txt):
        A, B = M(*a), M(*b)
        h = mm(1.8)
        w = CAD.wr(txt, h) + mm(0.4)
        L = math.dist(A, B)
        vert = abs(A[0] - B[0]) < abs(A[1] - B[1])
        curta = L < w + mm(1.5)
        if not curta:
            for fr in (0.5, 0.35, 0.65, 0.25, 0.75):
                mx, my = A[0] + (B[0] - A[0]) * fr, A[1] + (B[1] - A[1]) * fr
                for lado in (1, -1):
                    if vert:
                        x0 = mx - mm(0.6) - h if lado > 0 else mx + mm(0.6)
                        bb = (x0 - mm(0.2), my - w / 2, x0 + h + mm(0.2), my + w / 2)
                    else:
                        y0 = my + mm(0.6) if lado > 0 else my - mm(0.6) - h
                        bb = (mx - w / 2, y0, mx + w / 2, y0 + h)
                    if self.rot.livre(bb):
                        self.rot.ocup.append(bb)
                        if vert:
                            self.f.text("ELE-COTA", (bb[2] - mm(0.2), bb[1]), txt, h, cor=1, reg=False, ang=90)
                        else:
                            self.f.text("ELE-COTA", (bb[0], bb[1]), txt, h, cor=1, reg=False)
                        return
        self.curtas += 1                                 # valor fora da linha, com chamada curta (sem encavalar no símbolo)
        self.rot.poe("ELE-COTA", ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), [txt], h, cor=1, raio=mm(2.2))

    def cadeia(self, nos, rotulo_ids, forcar=True):
        """nos: pontos em pt ao longo de uma reta (face → p1 → p2 …). Tenta a própria reta e deslocamentos de 4 mm; sem
        lugar válido, devolve False (forcar=False) ou desenha na própria reta (forcar=True, último recurso)."""
        K = CAD.K / 1000.0
        a, b = nos[0], nos[-1]
        L = math.dist(a, b)
        if L < 1e-6:
            return False
        iguais = lambda s1, s2: (math.dist(s1[0], s2[0]) < 0.5 and math.dist(s1[1], s2[1]) < 0.5) or \
            (math.dist(s1[0], s2[1]) < 0.5 and math.dist(s1[1], s2[0]) < 0.5)
        if all(any(iguais((p, q), l) for l in self.linhas) for p, q in zip(nos, nos[1:])):
            return True                                  # cota já desenhada (dois pontos no mesmo lugar)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0])
        for k in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 8, -8):
            off = k * self.min_par
            ns = [(p[0] + n[0] * off, p[1] + n[1] * off) for p in nos]
            if any(self._conflito(p, q) for p, q in zip(ns, ns[1:])):
                continue
            if any(cruza_base(p, q, self.segs) for p, q in zip(ns, ns[1:])):
                continue
            if k and any(cruza_base(p, q, self.segs) for p, q in zip(nos, ns)):
                continue
            break
        else:
            if not forcar:
                return False
            off, ns = 0.0, nos
            self.forcadas = getattr(self, "forcadas", 0) + 1
            self.forcadas_ids = getattr(self, "forcadas_ids", []) + [rotulo_ids]
        if off:
            self.desloc += 1
            for p, q in zip(nos, ns):                    # linhas de chamada da cota deslocada
                self.f.line("ELE-COTA", M(*p), M(*q), cor=1)
        self.f.line("ELE-COTA", M(*ns[0]), M(*ns[-1]), cor=1)
        t = mm(1.2)
        for p in ns:
            P_ = M(*p)
            self.f.line("ELE-COTA", (P_[0] - t, P_[1] - t), (P_[0] + t, P_[1] + t), cor=1)
        for p, q in zip(ns, ns[1:]):
            self.linhas.append((p, q))
            self._texto(p, q, fmt_cota(math.dist(p, q) * K))
            self.f.text("ELE-CONF", M(*p), "DIM#%.2f;%.2f;%.2f;%.2f" % (p[0], p[1], q[0], q[1]), mm(0.5), reg=False)
        self.reg.append((rotulo_ids, [round(math.dist(p, q) * K, 3) for p, q in zip(nos, nos[1:])]))
        return True


def _fileiras(pts, eixo, tol=3.0):
    """Agrupa pontos (id, (x, y)) pela coordenada do outro eixo (fileira se eixo=0: mesma y; coluna se eixo=1: mesma x)."""
    o = 1 - eixo
    grupos = []
    for i, p in sorted(pts, key=lambda t: t[1][o]):
        if grupos and abs(grupos[-1][-1][1][o] - p[o]) <= tol:
            grupos[-1].append((i, p))
        else:
            grupos.append([(i, p)])
    return [sorted(g, key=lambda t: t[1][eixo]) for g in grupos]


def folha_cotas():
    """EL-06: cota de cada tomada, interruptor, ponto de luz e caixa de passagem até a face do próprio cômodo.
    Pontos alinhados (fileira/coluna de teto, mesma parede) em cota ENCADEADA a partir da face; cota nunca cruza linha da
    base; paralelas a ≥ 4 mm; valor de cota curta fora da linha com chamada."""
    f = CAD.Folha("EL-06")
    lim = P(*G.PLANTA["limites"][0]) + P(*G.PLANTA["limites"][1])
    rot = CAD.Rotulos(f, limites=lim)
    CAD.base(f, G.BASE)
    segs = faces_parede()
    alvos = [(i, xy, "parede") for i, xy in G.F1.items()]
    na_face = lambda i: bool(getattr(G, "GEO", {}).get(i, {}).get("na_parede"))
    alvos += [(l, (x, y), "parede" if na_face(l) else "teto") for l, (x, y, hub) in F5.LUM.items()]   # arandela: parede
    alvos += [(h, xy, "teto") for h, xy in F5.HUB.items()]
    piso = {t[:5] for t, v in F5.TOM.items() if v[4] == "piso"}
    for i, xy, tp in alvos:                              # só os símbolos dos pontos (sem eletroduto nem marcas)
        c = M(*xy)
        if i in F5.HUB:
            s_ = mm(1.6); f.rect("ELE-PONTOS", (c[0] - s_, c[1] - s_), (c[0] + s_, c[1] + s_), cor=COR["txt"])
        elif tp == "teto" or i in F5.LUM:
            f.circle("ELE-PONTOS", c, mm(2.2), cor=(DEST["cor"] if DEST and i in DEST["lums"] else COR["pt"]))
        elif i in piso:
            s_ = mm(2.0); f.rect("ELE-PONTOS", (c[0] - s_, c[1] - s_), (c[0] + s_, c[1] + s_), cor=COR["pt"])
        elif normal_de(i):
            (interruptor_rot(f, c, normal_de(i), G.SW_TIPOS.get(i, "S")) if i in F5.SW else triangulo_rot(f, c, normal_de(i), "baixa", False))
        elif i in F5.SW:
            interruptor(f, c, G.SW_TIPOS.get(i, "S"))
        else:
            triangulo(f, c, "baixa", False)
        rot.ocup.append((c[0] - mm(2.4), c[1] - mm(2.4), c[0] + mm(2.4), c[1] + mm(2.4)))
    CT = Cotas(f, rot, segs)
    cob = {i: set() for i, _, _ in alvos}                # eixos cobertos: "x", "y" (teto/piso) ou "p" (parede)
    na_parede, livres = {}, []
    afasta = 1.8 * CAD.ESC / CAD.K                      # ponto na face: a cota passa pelo símbolo, 1,8 mm para dentro
    for k_, (i, xy, tp) in enumerate(alvos):
        g = getattr(G, "GEO", {}).get(i)
        if g and g.get("na_parede") and tp == "parede":
            alvos[k_] = (i, (xy[0] + g["nx"] * afasta, xy[1] + g["ny"] * afasta), tp)
    for i, xy, tp in alvos:
        w = parede_de(xy, segs) if tp == "parede" and i not in piso else None
        if w:
            na_parede[i] = (xy, w)
        else:
            livres.append((i, xy))

    def cadeia_de(run, d_menos, d_mais, eixo_tag):
        """run: [(id, pt)] ordenados ao longo de d_mais. Encadeia a partir da face mais próxima de uma das pontas."""
        r0, h0 = raio(run[0][1], d_menos, segs)
        r1, h1 = raio(run[-1][1], d_mais, segs)
        if r0 is None and r1 is None:
            return False
        opc = []                                         # face mais próxima primeiro; a outra ponta como alternativa
        if r0 is not None:
            opc.append((r0, [h0] + [p for _, p in run]))
        if r1 is not None:
            opc.append((r1, [p for _, p in run] + [h1]))
        for _, nos in sorted(opc, key=lambda t: t[0]):
            if CT.cadeia(nos, [i for i, _ in run], forcar=False):   # sem lugar: os pontos caem na cota simples (passo 3)
                for i, _ in run:
                    cob[i].add(eixo_tag)
                return True
        return False

    def runs(grupo):
        """Quebra uma fileira onde a reta entre dois vizinhos cruza a base (outro cômodo)."""
        out, cur = [], [grupo[0]]
        for a, b in zip(grupo, grupo[1:]):
            if cruza_base(a[1], b[1], segs) or math.dist(a[1], b[1]) < 0.8:
                out.append(cur); cur = [b]
            else:
                cur.append(b)
        return out + [cur]

    extra_teto = {}
    # 1. paredes: pontos na mesma face em cota encadeada ao longo da parede (com o ponto de teto sobre a linha)
    porface = {}
    for i, (xy, (u, n, q)) in na_parede.items():
        chave = (round(math.atan2(u[1], u[0]), 2), round(n[0], 1), round(n[1], 1), round(q[0] * n[0] + q[1] * n[1]))
        porface.setdefault(chave, []).append((i, xy, u, n, q))
    for chave, pts in porface.items():
        u, n = pts[0][2], pts[0][3]
        off = sum((p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1] for _, p, _, _, q in pts) / len(pts)
        q0 = pts[0][4]
        proj = lambda xy: (q0[0] + u[0] * ((xy[0] - q0[0]) * u[0] + (xy[1] - q0[1]) * u[1]) + n[0] * off,
                           q0[1] + u[1] * ((xy[0] - q0[0]) * u[0] + (xy[1] - q0[1]) * u[1]) + n[1] * off)
        membros = [(i, xy) for i, xy, _, _, _ in pts]
        # ponto de teto praticamente sobre a linha desta cadeia (ex.: fita da cabeceira junto às caixas) entra nela
        eixo_tag = "y" if abs(u[0]) < 0.2 else "x" if abs(u[1]) < 0.2 else None
        if eixo_tag:
            for i, xy in livres:
                pr = proj(xy)
                if math.dist(pr, xy) < 3.0 and eixo_tag not in cob[i]:
                    membros.append((i, xy)); extra_teto[i] = eixo_tag
        lin = sorted(((i, proj(xy)) for i, xy in membros), key=lambda t: t[1][0] * u[0] + t[1][1] * u[1])
        for run in runs(lin):
            if len(run) >= 2 and cadeia_de(run, (-u[0], -u[1]), u, "p"):
                for i, _ in run:
                    if i in extra_teto:
                        cob[i].discard("p"); cob[i].add(extra_teto[i])
    # 2. teto e piso: fileiras (cota em x) e colunas (cota em y) encadeadas
    for eixo, tag, dm, dp in ((0, "x", (-1, 0), (1, 0)), (1, "y", (0, -1), (0, 1))):
        for g in _fileiras([(i, p) for i, p in livres if tag not in cob[i]], eixo):
            for run in runs(g):
                if len(run) >= 2:
                    alinhado = [(i, (p[0], run[0][1][1]) if eixo == 0 else (run[0][1][0], p[1])) for i, p in run]
                    cadeia_de(alinhado, dm, dp, tag)
    # 3. o que sobrou: cota simples até a face mais próxima (parede: ao longo da parede; teto/piso: em x e em y)
    for i, (xy, (u, n, q)) in na_parede.items():         # ponto no mesmo lugar de outro já cotado (conjunto): mesma cota
        if "p" not in cob[i] and any(j != i and "p" in cob[j] and math.dist(xy, xy2) < 0.5 for j, (xy2, _) in na_parede.items()):
            cob[i].add("p")
    ordem_p = sorted(na_parede.items(), key=lambda t: -sum(1 for j, (xy2, _) in na_parede.items() if math.dist(t[1][0], xy2) < 0.5))
    for i, (xy, (u, n, q)) in ordem_p:
        if "p" not in cob[i] and any(j != i and "p" in cob[j] and math.dist(xy, xy2) < 0.5 for j, (xy2, _) in na_parede.items()):
            cob[i].add("p"); continue
        if "p" not in cob[i]:
            cand = sorted([r for r in (raio(xy, u, segs), raio(xy, (-u[0], -u[1]), segs)) if r[0] is not None], key=lambda t: t[0])
            for k, (d, hit) in enumerate(cand):          # face mais próxima; se não couber, a oposta
                if CT.cadeia([xy, hit], [i], forcar=False):
                    cob[i].add("p"); break
            if "p" not in cob[i]:                        # sem lugar até a face: encadeia no vizinho já cotado da mesma parede
                viz = sorted((math.dist(xy, xy2), xy2) for j, (xy2, (u2, _, _)) in na_parede.items()
                             if j != i and "p" in cob[j] and abs((xy2[0] - xy[0]) * -u[1] + (xy2[1] - xy[1]) * u[0]) < 1.0
                             and 0.5 < math.dist(xy, xy2) < 120)
                for d, xy2 in viz:
                    if CT.cadeia([xy2, xy], [i], forcar=False):
                        cob[i].add("p"); break
            if "p" not in cob[i] and cand:               # cota colinear já desenhada entre o ponto e a face: encadeia nela
                hit = cand[0][1]; L_ = math.dist(xy, hit); uu = ((hit[0] - xy[0]) / L_, (hit[1] - xy[1]) / L_)
                pontas = []
                for la, lb in CT.linhas:
                    if all(abs((q_[0] - xy[0]) * -uu[1] + (q_[1] - xy[1]) * uu[0]) < 0.8 for q_ in (la, lb)):
                        for q_ in (la, lb):
                            t_ = (q_[0] - xy[0]) * uu[0] + (q_[1] - xy[1]) * uu[1]
                            if 0.5 < t_ < L_ - 0.5:
                                pontas.append((t_, (xy[0] + uu[0] * t_, xy[1] + uu[1] * t_)))
                for t_, q_ in sorted(pontas):
                    if CT.cadeia([xy, q_], [i], forcar=False):
                        cob[i].add("p"); CT.encadeadas_extra = getattr(CT, "encadeadas_extra", 0) + 1; break
            if "p" not in cob[i] and any(min(math.dist(xy, la), math.dist(xy, lb)) < 1.5 for la, lb in CT.linhas):
                cob[i].add("p")                          # a ≤ 3 cm de uma ponta já cotada (ex.: quadro sob a subida H0): a mesma cota
                CT.compartilhadas = getattr(CT, "compartilhadas", []) + [i]
            if "p" not in cob[i] and cand:               # último recurso: força na própria reta
                CT.cadeia([xy, cand[0][1]], [i], forcar=True); cob[i].add("p")
    for i, xy in livres:
        for tag, eixo in (("x", ((1, 0), (-1, 0))), ("y", ((0, 1), (0, -1)))):
            if tag in cob[i]:
                continue
            # origem no ponto; se não couber, 1,5 pt ao lado (ponto sobre divisória fina); força só no último candidato
            lado = (0, 1.5) if tag == "x" else (1.5, 0)
            origens = [xy, (xy[0] + lado[0], xy[1] + lado[1]), (xy[0] - lado[0], xy[1] - lado[1])]
            cand = []
            for o_ in origens:
                cand += sorted([(r[0], r[1], o_) for r in (raio(o_, d, segs) for d in eixo) if r[0] is not None], key=lambda t: t[0])
            for k, (d, hit, o_) in enumerate(cand):
                if CT.cadeia([o_, hit], [i], forcar=k == len(cand) - 1):
                    cob[i].add(tag); break
    for i, xy, tp in alvos:
        f.text("ELE-CONF", M(*xy), f"COTA#{i}#{len(cob[i])}#" + ",".join(sorted(cob[i])), mm(0.5), reg=False)
    sem = [i for i, xy, tp in alvos if not cob[i]]
    T_ = lambda xp, yp, s_, h=2.2, cor=7: f.text("ELE-TEXTO", P(xp, yp), s_, mm(h), cor=cor, reg=False)
    T_(22, 586.5, "EL-06 · PLANTA DE COTAS DE LOCAÇÃO — tomadas, interruptores, pontos de luz e caixas", 5.0)
    x0, y = 676, 578
    T_(x0, y, "SIMBOLOGIA", 3.2)
    for k, (tp, s_) in enumerate([("cota", "Cota de locação (m; abaixo de 1 m, em cm); encadeada nos pontos alinhados"),
                                  ("luz", "Ponto de luz no teto"), ("cx", "Caixa de passagem / derivação no teto"),
                                  ("S", "Interruptor (caixa de comando)"), ("tom", "Tomada / ponto de força na parede"),
                                  ("piso", "Ponto no piso / rodabase")]):
        yy = y - 8 - 7.6 * k; c = P(x0 + 5, yy + 0.8)
        if tp == "cota":
            f.line("ELE-COTA", (c[0] - mm(4), c[1]), (c[0] + mm(4), c[1]), cor=1)
            for q in ((c[0] - mm(4), c[1]), (c[0], c[1]), (c[0] + mm(4), c[1])):
                f.line("ELE-COTA", (q[0] - mm(1.2), q[1] - mm(1.2)), (q[0] + mm(1.2), q[1] + mm(1.2)), cor=1)
        elif tp == "luz":
            f.circle("ELE-TEXTO", c, mm(2.2), cor=COR["pt"])
        elif tp == "cx":
            f.rect("ELE-TEXTO", (c[0] - mm(1.6), c[1] - mm(1.6)), (c[0] + mm(1.6), c[1] + mm(1.6)), cor=COR["txt"])
        elif tp == "S":
            interruptor(f, c, "S")
        elif tp == "tom":
            triangulo(f, c, "baixa", False)
        else:
            f.rect("ELE-TEXTO", (c[0] - mm(2), c[1] - mm(2)), (c[0] + mm(2), c[1] + mm(2)), cor=COR["pt"])
        T_(x0 + 13, yy, s_, 2.0)
    xn, yn = G.PLANTA["notas_xy"]
    T_(xn, yn, "NOTAS", 3.2)
    for k, s_ in enumerate(G.TEXTOS["el06_notas"]):
        T_(xn, yn - 6 - 4.3 * k, s_, 2.0)
    rot.cotas_deslocadas, rot.valor_fora, rot.forcadas = CT.desloc, CT.curtas, getattr(CT, "forcadas_ids", [])
    rot.compartilhadas = getattr(CT, "compartilhadas", [])
    return f, rot, CT.reg, sem


# ================================================================ execução
EXTRA_LAYERS = [("ELE-TRECHO", 7, "Continuous"), ("ELE-FITA", 5, "DASHDOT"), ("ELE-COTA", 1, "Continuous"), ("ELE-DETALHE", 8, "DASHED"),
                ("ELE-TEXTO-ORIG", 7, "Continuous")]


def gerar(saida, folhas=("EL-01", "EL-02", "EL-03", "EL-04", "EL-05")):
    """Gera as folhas pedidas em `saida` (DXF, PDF, PNG) e grava el01_log.json. Devolve o resumo da EL-01."""
    os.makedirs(saida, exist_ok=True)
    pl = G.PLANTA
    res = {}
    feitas = []
    regs = getattr(G, "DETALHES_REG", [])
    trecho_reg = {}
    for k, e in list(G.ROT.items()) + list(ROT_LUM.items()):   # cada trecho num detalhe só (pelo ponto médio do caminho)
        if k == "_hubs":
            continue
        pm = CAD.ponto_medio([tuple(p) for p in e["path"]]) if e["path"][0] != e["path"][-1] else tuple(e["path"][0])
        n_linhas = sum(len(linhas_marcas(cg)) for g_, n_, a_, dn_, cg in TUBOS.get(k, []))
        if n_linhas > 6:
            continue                                  # tronco grande: as marcas ficam na EL-01 (não cabem na janela)
        for letra, tit, (x0, y0, x1, y1), pos in regs:
            if x0 <= pm[0] <= x1 and y0 <= pm[1] <= y1:
                trecho_reg[k] = letra
                break
    if "EL-01" in folhas:
        dividida = pl.get("dividida")
        versoes = ([("EL-01A", "pontos", "Planta de pontos e comandos", "EL-01A · PLANTA DE PONTOS E COMANDOS — símbolos, circuitos, comandos e texto do original",
                     "Eletrodutos em traço leve, só para orientar. Condutores e marcas: EL-01B. Etiqueta de cada trecho: EL-08. Locação: EL-06."),
                    ("EL-01B", "enfiacao", "Planta de eletrodutos e enfiação", "EL-01B · PLANTA DE ELETRODUTOS E ENFIAÇÃO — eletrodutos, marcas de condutor e trechos",
                     "Texto do original (situação, quantidade, tipo, caixa e altura): EL-01A. Condutores por trecho: EL-05. Áreas densas em 1:20: EL-07.")]
                   if dividida else [("EL-01", None, "Planta elétrica", None, None)])
        res = {}
        for nome_f, modo, tit_carimbo, titulo, sub in versoes:
            CAD.folha(pl["papel"], pl["esc"], *pl["origem"])
            XN_LOG.clear()
            f, rot, conf, luz = planta(modo=modo)
            f.nome = nome_f
            for letra, tit, (x0, y0, x1, y1), pos in regs:  # janela tracejada + balão "ver detalhe"
                a, b = M(x0, y1), M(x1, y0)
                f.rect("ELE-DETALHE", a, b, cor=8)
                c = (a[0] + mm(5), b[1] - mm(5))
                f.circle("ELE-DETALHE", c, mm(4.5), cor=7)
                f.text("ELE-DETALHE", (c[0] - mm(1.6), c[1] - mm(1.6)), letra, mm(3.2), cor=7, reg=False)
                rot.ocup.append((c[0] - mm(4.6), c[1] - mm(4.6), c[0] + mm(4.6), c[1] + mm(4.6)))
                rot.poe("ELE-DETALHE", c, [f"DET. {letra} · EL-07 (1:20)"], mm(2.0), cor=7, raio=mm(5.5))
            if titulo:
                textos_folha(f, titulo, sub)
            else:
                textos_folha(f)
            moldura(f, tit_carimbo, nome_f, f"1:{pl['esc']}")
            feitas.append((f, nome_f, pl["papel"], f"1:{pl['esc']}", 100))
            if modo != "pontos":                           # marcas: da planta de enfiação (ou da única)
                res.update(marcas=[(k, t) for k, t, d in conf], chamadas_mm={k: round(d, 1) for k, t, d in conf},
                           chamadas_acima_8mm=sum(1 for c in conf if c[2] > 8.01), chamadas_acima_12mm=sum(1 for c in conf if c[2] > 12.01),
                           maior_chamada_mm=round(max(c[2] for c in conf), 1), cruza_eletroduto=getattr(rot, "cruza_el", 0))
            if modo != "enfiacao":                         # pontos, letras, G1 e xN: da planta de pontos (ou da única)
                res.update(luz=luz, letras={k: v for k, v in LETRA.items()}, g1=getattr(rot, "g1", {}),
                           xn=dict(textos=len(XN_LOG), sobre_simbolo=sum(1 for t, s_ in XN_LOG if s_)))
            res.setdefault("falhas_por_folha", {})[nome_f] = rot.falhas
        res["falhas"] = sum(res["falhas_por_folha"].values())
    if "EL-08" in folhas:
        CAD.folha(pl["papel"], pl["esc"], *pl["origem"])
        f8, rot8, tags8 = folha_trechos()
        feitas.append((f8, "EL-08", pl["papel"], f"1:{pl['esc']}", 100))
        res["el08"] = dict(etiquetas=len(tags8), falhas_texto=rot8.falhas)
    if "EL-06" in folhas:
        CAD.folha(pl["papel"], pl["esc"], *pl["origem"])
        f6, rot6, reg6, sem6 = folha_cotas()
        moldura(f6, "Planta de cotas de locação", "EL-06", f"1:{pl['esc']}")
        feitas.append((f6, "EL-06", pl["papel"], f"1:{pl['esc']}", 100))
        res["cotas"] = dict(pontos=len(G.F1) + len(F5.LUM) + len(F5.HUB), sem_cota=sem6, cadeias=len(reg6),
                            encadeadas=sum(1 for ids, _ in reg6 if len(ids) > 1), deslocadas=rot6.cotas_deslocadas,
                            valor_fora_da_linha=rot6.valor_fora, forcadas=rot6.forcadas, cota_compartilhada=rot6.compartilhadas, falhas_texto=rot6.falhas, registro=reg6)
    if "EL-07" in folhas and regs:
        CAD.folha("A1", 20, 25, 576, 410)
        f7 = CAD.Folha("EL-07")
        conf7 = []
        for letra, tit, (x0, y0, x1, y1), (px, py) in regs:
            CAD.OFX = CAD.OFY = 0.0
            alvo = P(px, py)
            CAD.OFX = alvo[0] - (x0 - CAD.PX0) * CAD.K
            CAD.OFY = alvo[1] - (CAD.PY0 - y0) * CAD.K
            a, b = M(x0, y1), M(x1, y0)
            CAD.CLIP = (a[0], a[1], b[0], b[1])
            fd, rotd, confd, _ = planta(regiao=(x0, y0, x1, y1), so_marcas={k for k, r in trecho_reg.items() if r == letra})
            CAD.CLIP = None
            f7.ents += fd.ents
            f7.rect("ELE-DETALHE", a, b, cor=7)
            f7.text("ELE-TEXTO", (a[0], b[1] + mm(3)), f"DETALHE {letra} — {tit} · ESCALA 1:20", mm(3.2), cor=7, reg=False)
            conf7 += [(k, t, d, letra) for k, t, d in confd]
            res.setdefault("detalhes", {})[letra] = dict(trechos=len(confd), falhas=rotd.falhas,
                                                         maior_chamada_mm=round(max((d for _, _, d in confd), default=0) * 25 / 20, 1))
        CAD.OFX = CAD.OFY = 0.0
        T7 = lambda xp, yp, s_, h=2.2: f7.text("ELE-TEXTO", P(xp, yp), s_, mm(h), cor=7, reg=False)
        T7(22, 586.5, "EL-07 · DETALHES AMPLIADOS (1:20) — áreas densas da planta elétrica (mesmas marcas)", 5.0)
        for k_, s_ in enumerate(G.TEXTOS.get("el07_notas", [])):
            _nx, _ny = G.TEXTOS.get("el07_notas_xy", (25, 150))      # 2603: um 4º detalhe ocupa a faixa de baixo
            T7(_nx, _ny - 4.3 * k_, s_, 2.0)
        moldura(f7, "Detalhes ampliados", "EL-07", "1:20")
        feitas.append((f7, "EL-07", "A1", "1:20", 100))
        res["detalhes_trechos"] = {k: r for k, r in trecho_reg.items()}
    a3 = [("EL-02", folha_unifilar), ("EL-03", folha_quadro), ("EL-04", folha_detalhes), ("EL-05", folha_tabela)]
    for nome, fn in a3:
        if nome in folhas:
            CAD.folha("A3", 50, *G.FOLHA_A3_ORIGEM)
            r = fn()
            feitas.append((r[0] if isinstance(r, tuple) else r, nome, "A3", "1:50", 150))
    cwd = os.getcwd()
    os.chdir(saida)
    try:
        for f, nome, papel, esc, dpi in feitas:
            if papel == "A3":
                CAD.folha("A3", 50, *G.FOLHA_A3_ORIGEM)
            elif nome == "EL-07":
                CAD.folha("A1", 20, 25, 576, 410)
            else:
                CAD.folha(pl["papel"], pl["esc"], *pl["origem"])
            CAD.roda(f, nome, papel, esc, dpi=dpi, extra_layers=EXTRA_LAYERS)
        if res:
            json.dump(res, open("el01_log.json", "w"), ensure_ascii=False)
    finally:
        os.chdir(cwd)
    return res
