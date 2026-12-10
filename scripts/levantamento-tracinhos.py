"""C3 — Leitor de tracinhos (fiação) pela geometria vetorial, sem leitura visual.

Dois estilos de projetista (--modo):
  chamada  (TAG/HPF): linha base fina horizontal + tiques verticais + linha de chamada que aponta o eletroduto.
  sobre    (PJC/Physis, PJA/Obra A): os tiques cruzam (ou encostam em) o PRÓPRIO eletroduto, em qualquer ângulo.
  auto     roda os dois; tique já usado numa anotação com chamada não é contado de novo no modo sobre.

Forma do tique → chave → condutor (convenção configurável por YAML, `convencao_tracinhos`):
  inteiro            tique que atravessa a base/eletroduto                      → F (padrão)
  meio               tique só de um lado                                        → R
  +bandeira          traço curto na ponta, para UM lado (ou gancho da polilinha) → N (inteiro+bandeira)
  +T                 barra centrada na ponta                                    → T (inteiro+T ou meio+T)
  +ponto             bolinha/círculo pequeno na ponta                           → R (PJC: retorno; PJA: campainha)
Legendas lidas: TAG ("neutro, fase, retorno e terra": inteiro/bandeira/T/meio), PJC (terra = meio+T, retorno =
meio+ponto), PJA (neutro = inteiro+bandeira, terra = T verde de um lado, retorno = meio, campainha = meio+ponto).
Grupos de tiques separados por espaço maior = circuitos diferentes (o número do circuito é texto: o agente lê no
recorte gerado para cada anotação).

Uso: python levantamento-tracinhos.py PRANCHA.pdf GRAFO.json VISTA SAIDA.json [--recortes DIR]
         [--modo chamada|sobre|auto] [--convencao CONV.yaml] [--tinta 0,0,0]
Saída: {vista: {anotacoes: [{id, modo, aresta, dist_m, grupos: ["F R R R R R", ...], tiques, recorte}], por_aresta: {...}}}
  tiques[g][i] = {tipo, textos, pos_pt}: pos_pt = onde o tique cruza a base (chamada) ou meio do tique (sobre); serve
  para casar cada condutor com o nome de circuito escrito logo abaixo dele (levantamento-shx-leitura.py, dor 4).
Coordenadas: as do get_drawings (página sem rotação), iguais às do C1/C2; recorte converte para a página exibida.
Regras de 14/10/2026 (Obra A/AltoQi; desligadas por padrão, ligadas na convenção PJA — TAG 011–013 idêntico):
  inteiro_pelo_comprimento  tique "meio" com o comprimento do inteiro = inteiro deslocado (eletroduto curvo); o T verde
                            do mesmo grupo também é lido (solto ao lado da curva)
  cores_eletroduto          chamada cuja ponta cai num eletroduto desenhado que não virou trecho do grafo fica sem
                            aresta e com "aviso" (antes ia para o trecho vizinho que só passa ali)
  texto sobreposto          bitola decimal desenhada em cima de um nº de circuito mais perto da base não vai para o tique
"""
import argparse, json, math, os
import pymupdf

ap = argparse.ArgumentParser()
ap.add_argument("pdf"); ap.add_argument("grafo"); ap.add_argument("vista"); ap.add_argument("saida")
ap.add_argument("--recortes")
ap.add_argument("--tinta", default="0,0,0", help="cor da anotação com chamada")
ap.add_argument("--modo", choices=["chamada", "sobre", "auto"], default="chamada")
ap.add_argument("--convencao", help="YAML com convencao_tracinhos (forma → condutor) e parâmetros do modo sobre")
ap.add_argument("--excluir-camadas", help="modo sobre: ignora desenhos dessas camadas (texto SHX vira tique falso); ex.: TEXTO,TEXTO ELETRICA,EL-DET-TXT")
ap.add_argument("--camadas", help="só desenhos dessas camadas do CAD (OCG), separadas por vírgula; ex.: FIACAO")
a = ap.parse_args()

CONV = {"inteiro": "F", "inteiro+bandeira": "N", "inteiro+T": "T", "meio+T": "T", "meio": "R",
        "meio+ponto": "R", "inteiro+ponto": "R", "meio+bandeira": "R"}
PAR = {"descartar_meio_sem_comando": False, "margem_ponta_pt": 0.0, "tique_min_pt": 2.5, "tique_max_pt": 16, "toque_pt": 0.9, "ang_min_graus": 35, "passo_max_pt": 7.0,
       "largura_min": 0.3, "orn_max_pt": 7.0,
       "tiques_minimo": 2,     # cacho com menos tiques é ignorado (símbolos, letras); PJA usa 1 (T verde solto)
       "itens_max": 3,         # tique vem de desenho com até 3 traços (tique + bandeira/gancho); letras e símbolos têm mais
       "tinta_max": 0.35,      # tique = traço escuro (todos os canais ≤ 0,35); símbolos na cor do eletroduto ficam fora
       "cores_extra": [],      # cores adicionais de tique, ex.: PJA desenha o T de terra em verde [0, 0.58, 0.15]
       "inteiro_pelo_comprimento": 0,  # sobre: tique "meio" com ≥ esta fração do comprimento mediano do tique inteiro
                                       # é INTEIRO deslocado (AltoQi em eletroduto curvo: o tique só encosta na curva)
       "cores_eletroduto": [],         # chamada: cores do eletroduto (largura eletroduto_largura); ponta da chamada SOBRE
       "eletroduto_largura": 0.72,     # um eletroduto que não virou trecho do grafo não é ligada ao trecho vizinho
       "base_largura_max": 0.45,       # chamada: traço mais fino que isto é base/linha de chamada
       "base_qualquer_largura": False}  # chamada: base com a mesma espessura dos tiques (PJA)
if a.convencao:
    import yaml
    _c = yaml.safe_load(open(a.convencao)) or {}
    CONV.update(_c.get("convencao_tracinhos") or {}); PAR.update(_c.get("parametros_sobre") or {})

G = json.load(open(a.grafo))[a.vista]
clip = pymupdf.Rect(*G["clip"]); mpt = G["m_por_pt"]
page = pymupdf.open(a.pdf)[0]
FATOR = (mpt / (0.0254 / 72)) / 25   # limites em metro calibrados em 1:25 → mesma tolerância de papel em outra escala
DR = page.get_drawings()
if a.camadas:   # camada do CAD (OCG): só estas
    _cs = set(a.camadas.split(","))
    DR = [g for g in DR if g.get("layer") in _cs]
# camadas de texto SHX (mesmo estilo do tracinho) geram tique falso no modo SOBRE (letra em cima do eletroduto).
# No modo CHAMADA o projetista pode desenhar o próprio tracinho numa camada de texto (TAG térreo), então lá não filtra.
DR_SOBRE = DR
if a.excluir_camadas:
    _xs = set(a.excluir_camadas.split(","))
    DR_SOBRE = [g for g in DR if g.get("layer") not in _xs]
INK = [float(x) for x in a.tinta.split(",")]
eq = lambda c: c is not None and len(c) == 3 and all(abs(x - y) < 0.05 for x, y in zip(c, INK))
dentro = lambda r: r.x0 <= clip.x1 and r.x1 >= clip.x0 and r.y0 <= clip.y1 and r.y1 >= clip.y0
L = lambda s: math.dist(*s)


def chave(cruza, orn):
    k = ("inteiro" if cruza else "meio") + (f"+{orn}" if orn else "")
    return CONV.get(k) or CONV.get("inteiro" if cruza else "meio")


def dseg(p, a_, b_):
    ax, ay = a_; bx, by = b_; px, py = p
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def agrupar(tiq, pos):
    """Separa em circuitos onde o espaçamento salta (> 1,6 × mediana)."""
    tiq = sorted(tiq, key=pos)
    passos = [pos(tiq[i + 1]) - pos(tiq[i]) for i in range(len(tiq) - 1)]
    base_passo = sorted(passos)[len(passos) // 2] if passos else 4
    grupos, cur = [], [tiq[0]]
    for i, p in enumerate(passos):
        if p > 1.6 * base_passo: grupos.append(cur); cur = []
        cur.append(tiq[i + 1])
    grupos.append(cur)
    return grupos


# texto real da prancha (AltoQi e afins): número do circuito e bitola ficam no PROLONGAMENTO de cada tique
_ws = page.get_text("words")
palavras = [(((w[0] + w[2]) / 2, (w[1] + w[3]) / 2), w[4]) for w in _ws]
# texto SOBREPOSTO a outro (Obra A 013, R186: uma fileira "2.5 4 2.5" desenhada em cima dos nºs de circuito "1 2 3 5"):
# a palavra cai no prolongamento do tique errado ("2.5" no F do circuito 1). Guarda os vizinhos sobrepostos de cada uma
_rs = [pymupdf.Rect(w[:4]) for w in _ws]
sobre_txt = {}
for i_, r_ in enumerate(_rs):
    for j_ in range(i_ + 1, len(_rs)):
        q_ = _rs[j_]
        if q_.x0 > r_.x1 or q_.x1 < r_.x0 or q_.y0 > r_.y1 or q_.y1 < r_.y0: continue
        I_ = pymupdf.Rect(r_) & q_; m_ = min(r_.width * r_.height, q_.width * q_.height)
        if not I_.is_empty and m_ > 0 and I_.width * I_.height / m_ > 0.15:
            sobre_txt.setdefault(i_, []).append(j_); sobre_txt.setdefault(j_, []).append(i_)
def textos_do_tique(seg):
    if not palavras: return []
    (x0, y0), (x1, y1) = seg; Lt = math.dist(seg[0], seg[1]) or 1e-9
    ux, uy = (x1 - x0) / Lt, (y1 - y0) / Lt
    def ao_longo(k_):
        (cx, cy), _ = palavras[k_]; return (cx - x0) * ux + (cy - y0) * uy
    lados = {}
    for k_, ((cx, cy), txt) in enumerate(palavras):
        vx, vy = cx - x0, cy - y0
        al = vx * ux + vy * uy; lateral = abs(vx * uy - vy * ux)
        if lateral > 2.6: continue
        if Lt + 0.2 < al < Lt + 12: lado, d = "+", al - Lt
        elif -12 < al < -0.2: lado, d = "-", -al
        else: continue
        if lado not in lados or d < lados[lado][0]: lados[lado] = (d, txt, k_)
    out = []
    for k in ("+", "-"):
        if k not in lados: continue
        d, txt, k_ = lados[k]
        # bitola decimal ("2.5") sobreposta a um nº de circuito MAIS PERTO da base (mesmo lado) é a fileira de cima,
        # ambígua → descarta. Só bitola decimal: descartar também nº de circuito tirava o "2"/"3" certo (003 R089, 008 R260)
        dist_base = lambda j_: (ao_longo(j_) - Lt) if k == "+" else -ao_longo(j_)
        if "." in txt and any(0 < dist_base(j_) < d and palavras[j_][1].isdigit() for j_ in sobre_txt.get(k_, [])): continue
        out.append(txt)
    return out


# ================================================================ modo CHAMADA (inalterado na lógica)
def modo_chamada():
    """Base fina + tiques. Roda nas duas orientações (base horizontal ou vertical no desenho; página girada)."""
    finas0, grossas0 = [], []
    for g in DR:
        c_ = g.get("color")
        extra = c_ is not None and len(c_) == 3 and any(all(abs(x - y) < 0.05 for x, y in zip(c_, ce)) for ce in PAR["cores_extra"])
        if not dentro(g["rect"]) or not (eq(c_) or extra): continue
        w = g.get("width") or 0
        segs = [((i[1].x, i[1].y), (i[2].x, i[2].y)) for i in g["items"] if i[0] == "l"]
        if len(segs) != len(g["items"]) or len(segs) > 3: continue
        if w < PAR["base_largura_max"]: finas0.extend(segs)
        else:
            grossas0.extend(segs)
            if PAR["base_qualquer_largura"]: finas0.extend(segs)
    anot, usados = [], []
    for transp in (False, True):
        T = (lambda q: (q[1], q[0])) if transp else (lambda q: q)
        finas = [(T(a_), T(b_)) for a_, b_ in finas0]; grossas = [(T(a_), T(b_)) for a_, b_ in grossas0]
        hor = lambda s: abs(s[0][1] - s[1][1]) < 0.3
        ver = lambda s: abs(s[0][0] - s[1][0]) < 0.3
        # bases colineares que se tocam viram uma só (PJC desenha uma base por circuito, encostadas)
        hs = sorted((round(s[0][1], 1), *sorted((s[0][0], s[1][0]))) for s in finas if hor(s) and L(s) > 2)
        unidas = []
        for y_, xa, xb in hs:
            # só une se ENCOSTAM em x (a ordenação é por y, então uma base distante na mesma linha não pode ser engolida)
            if unidas and abs(unidas[-1][0] - y_) < 0.3 and unidas[-1][1] - 1.0 <= xa <= unidas[-1][2] + 1.0:
                unidas[-1][2] = max(unidas[-1][2], xb)
            else: unidas.append([y_, xa, xb])
        for y, x0, x1 in unidas:
            if not (8 < x1 - x0 < 160): continue
            tiq = []
            for s in grossas:
                if not ver(s): continue
                x = s[0][0]; ya, yb = sorted((s[0][1], s[1][1]))
                if not (x0 - 0.5 <= x <= x1 + 0.5) or not (ya - 0.6 <= y <= yb + 0.6): continue
                h = yb - ya
                if h < 3 or h > 30: continue
                cruza = ya < y - 1.5 and yb > y + 1.5
                acima = yb <= y + 0.8 and ya < y - 1.5
                abaixo = ya >= y - 0.8 and yb > y + 1.5
                if not (cruza or acima or abaixo): continue
                pontas = [ya, yb] if cruza else ([ya] if acima else [yb])
                tiq.append({"x": x, "pontas": pontas, "cruza": cruza, "seg": s})
            if not tiq: continue
            for t in tiq:
                orn = ""
                for yp in t["pontas"]:
                    esq = dirr = 0
                    for s in grossas:
                        if not hor(s) or abs(s[0][1] - yp) > 0.6: continue
                        xa, xb = sorted((s[0][0], s[1][0]))
                        if xa - 0.6 <= t["x"] <= xb + 0.6 and L(s) < 9:
                            esq = max(esq, t["x"] - xa); dirr = max(dirr, xb - t["x"])
                    o = "T" if (esq > 1 and dirr > 1) else ("bandeira" if (esq > 1 or dirr > 1) else "")
                    orn = orn or o
                t["tipo"] = chave(t["cruza"], orn)        # PJC: meio tique com T = terra; TAG: meio tique sem ornamento
                usados.extend((round(q[0], 1), round(q[1], 1)) for q in (T(t["seg"][0]), T(t["seg"][1])))
            tiq.sort(key=lambda t: t["x"])
            u = []
            for t in tiq:
                if u and abs(u[-1]["x"] - t["x"]) < 0.5: continue
                u.append(t)
            grupos = agrupar(u, lambda t: t["x"])
            ponta = None
            for s in finas:
                if hor(s) or L(s) < 3: continue
                for e0, e1 in ((s[0], s[1]), (s[1], s[0])):
                    if min(math.dist(e0, (x0, y)), math.dist(e0, (x1, y))) < 0.8: ponta = e1
            cx = [T((x0 - 12, y - 22)), T((x1 + 12, y + 16))]
            zn = [T((x0 - 1, y - 16)), T((x1 + 1, y + 16))]
            zonas.append((min(zn[0][0], zn[1][0]), min(zn[0][1], zn[1][1]), max(zn[0][0], zn[1][0]), max(zn[0][1], zn[1][1])))
            anot.append({"modo": "chamada", "base": [list(T((round(x0, 1), round(y, 1)))), list(T((round(x1, 1), round(y, 1))))],
                         "ponta_pt": T(ponta) if ponta else None,
                         "grupos": [" ".join(t["tipo"] for t in g_) for g_ in grupos],
                         "tiques": [[{"tipo": t["tipo"], "textos": textos_do_tique((T(t["seg"][0]), T(t["seg"][1]))),
                                      "pos_pt": [round(v, 1) for v in T((t["x"], y))]} for t in g_]
                                    for g_ in grupos],
                         "caixa_pt": [min(cx[0][0], cx[1][0]), min(cx[0][1], cx[1][1]), max(cx[0][0], cx[1][0]), max(cx[0][1], cx[1][1])]})
    dist_ar = lambda p: min(((min(dseg(p, e["pts_pt"][i], e["pts_pt"][i + 1]) for i in range(len(e["pts_pt"]) - 1)), e["id"])
                             for e in G["arestas"]), default=(1e9, None))
    # eletroduto desenhado que o C2 descartou (trecho curto, ex.: luminária → sensor, 0,11 m): a ponta da chamada
    # cai nele e o trecho mais perto do grafo é OUTRO (Obra A 003: "8 / n" ia para o eletroduto de 7 m que atravessa a
    # luminária — 14 m de retorno falso por pavimento). Sem trecho certo, a anotação fica sem aresta e com aviso
    brutos_el = []
    if PAR["cores_eletroduto"]:
        for g in DR:
            c_ = g.get("color")
            if c_ is None or len(c_) != 3 or abs((g.get("width") or 0) - PAR["eletroduto_largura"]) > 0.03: continue
            if not any(all(abs(x - y) < 0.03 for x, y in zip(c_, ce)) for ce in PAR["cores_eletroduto"]): continue
            if not dentro(g["rect"]): continue
            ss = [((i[1].x, i[1].y), (i[2].x, i[2].y)) for i in g["items"] if i[0] == "l"]
            # desenho representado no grafo (algum vértice a ≤ 1 pt de um trecho) não conta: o trecho só foi aparado
            # na borda do símbolo, e a chamada que aponta ali é dele mesmo
            if ss and all(dist_ar(q)[0] > 1.0 for s_ in ss for q in s_): brutos_el += ss
    for an in anot:
        if an["ponta_pt"] is None:
            # sem linha de chamada (PJC): a própria base encosta/aponta no eletroduto — usa a ponta da base mais perto
            cand = min((dist_ar(tuple(p)) + (tuple(p),) for p in an["base"]), default=None)
            if cand is None or cand[0] * mpt >= 0.10 * FATOR: an["aresta"] = None; continue
            an["ponta_pt"] = cand[2]; an["sem_chamada"] = True
        best = dist_ar(an["ponta_pt"])
        an["aresta"] = best[1] if best[0] * mpt < 0.25 * FATOR else None
        an["dist_m"] = round(best[0] * mpt, 3)
        if an["aresta"] and brutos_el and best[0] > 2.0:
            d_el = min(dseg(tuple(an["ponta_pt"]), *s_) for s_ in brutos_el)
            # ...e o trecho mais perto só PASSA ali (nenhuma ponta dele a ≤ 15 pt): chamada que aponta o ramal aparado
            # na borda do símbolo (interruptor, luminária) continua com o trecho que termina nele
            e_ = next(x for x in G["arestas"] if x["id"] == best[1])
            passa = min(math.dist(an["ponta_pt"], e_["pts_pt"][0]), math.dist(an["ponta_pt"], e_["pts_pt"][-1])) > 15
            if d_el <= 0.6 and passa:
                an["aviso"] = f"ponta sobre eletroduto fora do grafo (trecho mais perto {best[1]} a {best[0]:.1f} pt)"
                an["aresta"] = None
    return anot, usados


zonas = []   # área das anotações com base/chamada: no modo auto, nenhum tique ali é lido de novo como "sobre"
# ================================================================ modo SOBRE (tique cruza o próprio eletroduto)
def modo_sobre(ja_usados):
    segs, pontos, longos, verde = [], [], [], []
    m_ = PAR["tique_max_pt"]
    clip_m = pymupdf.Rect(clip.x0 - m_, clip.y0 - m_, clip.x1 + m_, clip.y1 + m_)   # tique na borda do recorte
    for g in DR_SOBRE:
        r_ = g["rect"]
        if not (r_.x0 <= clip_m.x1 and r_.x1 >= clip_m.x0 and r_.y0 <= clip_m.y1 and r_.y1 >= clip_m.y0): continue
        c = g.get("color"); w = g.get("width") or 0
        r = g["rect"]
        if g.get("fill") and max(r.width, r.height) < 2.6 and g["type"] in ("f", "fs"):
            pontos.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        if c is None or w < PAR["largura_min"]: continue
        escuro = len(c) == 3 and max(c) <= PAR["tinta_max"]
        extra = any(len(c) == 3 and all(abs(x - y) < 0.05 for x, y in zip(c, ce)) for ce in PAR["cores_extra"])
        if not (escuro or extra): continue                                    # cinza (arquitetura) e cor do eletroduto
        its = [((i[1].x, i[1].y), (i[2].x, i[2].y)) for i in g["items"] if i[0] == "l"]
        fechado = len(g["items"]) >= 4 and math.dist((g["items"][0][1].x, g["items"][0][1].y),
                                                      (g["items"][-1][-1].x, g["items"][-1][-1].y)) < 0.3
        if fechado and max(r.width, r.height) < 2.6: pontos.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)); continue
        longos.extend(s for s in its if L(s) > PAR["orn_max_pt"])
        if len(g["items"]) > PAR["itens_max"]: continue
        for s in its:
            if L(s) <= PAR["tique_max_pt"]: segs.append(s); verde.append(extra and not escuro)
    # grade espacial
    cs = 20
    grade = {}
    for k, s in enumerate(segs):
        for gx in range(int(min(s[0][0], s[1][0]) // cs), int(max(s[0][0], s[1][0]) // cs) + 1):
            for gy in range(int(min(s[0][1], s[1][1]) // cs), int(max(s[0][1], s[1][1]) // cs) + 1):
                grade.setdefault((gx, gy), []).append(k)
    perto = lambda p, rr: {k for gx in range(int((p[0] - rr) // cs), int((p[0] + rr) // cs) + 1)
                           for gy in range(int((p[1] - rr) // cs), int((p[1] + rr) // cs) + 1) for k in grade.get((gx, gy), [])}

    def ornamento(P, tique, ux, uy):
        """Na ponta P do tique (direção u), procura bandeira (1 lado), T (2 lados) ou ponto."""
        if any(math.dist(P, q) < 1.6 for q in pontos): return "ponto"
        for s in longos:                       # ponta presa a traço longo perpendicular = chave/colchete, não tique
            if dseg(P, *s) <= 0.4 and abs((s[1][0] - s[0][0]) * ux + (s[1][1] - s[0][1]) * uy) / L(s) < 0.4: return "invalido"
        lados = [0.0, 0.0]
        for k in perto(P, PAR["orn_max_pt"]):
            s = segs[k]
            if s == tique or L(s) > PAR["orn_max_pt"] or L(s) < 0.6: continue
            if dseg(P, *s) > 0.6: continue
            vx, vy = s[1][0] - s[0][0], s[1][1] - s[0][1]
            if abs(vx * ux + vy * uy) / (L(s) or 1) > 0.6: continue          # paralelo ao tique: não é ornamento
            nx, ny = -uy, ux                                                    # lado: projeção na normal do tique
            for q in s:
                d = (q[0] - P[0]) * nx + (q[1] - P[1]) * ny
                if d > 0: lados[0] = max(lados[0], d)
                else: lados[1] = max(lados[1], -d)
        if lados[0] > 0.8 and lados[1] > 0.8: return "T"
        if lados[0] > 0.8 or lados[1] > 0.8: return "bandeira"
        return ""

    # índice dos segmentos de TODOS os trechos: tique que atravessa por inteiro outro eletroduto é daquele trecho
    # (feixes densos: o tique do vizinho só encosta neste e viraria um falso "meio tique" = retorno)
    seg_ar = []
    for e2 in G["arestas"]:
        for i2 in range(len(e2["pts_pt"]) - 1): seg_ar.append((e2["id"], tuple(e2["pts_pt"][i2]), tuple(e2["pts_pt"][i2 + 1])))
    grade_ar = {}
    for k2, (_, p_, q_) in enumerate(seg_ar):
        for gx in range(int(min(p_[0], q_[0]) // cs), int(max(p_[0], q_[0]) // cs) + 1):
            for gy in range(int(min(p_[1], q_[1]) // cs), int(max(p_[1], q_[1]) // cs) + 1):
                grade_ar.setdefault((gx, gy), []).append(k2)
    def atravessa_outro(s, eid):
        m_ = ((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2); rr = L(s)
        cand = {k2 for gx in range(int((m_[0] - rr) // cs), int((m_[0] + rr) // cs) + 1)
                for gy in range(int((m_[1] - rr) // cs), int((m_[1] + rr) // cs) + 1) for k2 in grade_ar.get((gx, gy), [])}
        for k2 in cand:
            oid, p_, q_ = seg_ar[k2]
            if oid == eid: continue
            Lq = math.dist(p_, q_) or 1e-9
            nx2, ny2 = -(q_[1] - p_[1]) / Lq, (q_[0] - p_[0]) / Lq
            d2 = [(z[0] - p_[0]) * nx2 + (z[1] - p_[1]) * ny2 for z in s]
            if not (min(d2) < -1.0 and max(d2) > 1.0): continue
            f2 = d2[0] / (d2[0] - d2[1]); z = (s[0][0] + f2 * (s[1][0] - s[0][0]), s[0][1] + f2 * (s[1][1] - s[0][1]))
            tz = ((z[0] - p_[0]) * (q_[0] - p_[0]) + (z[1] - p_[1]) * (q_[1] - p_[1])) / Lq
            if -0.5 <= tz <= Lq + 0.5: return True
        return False

    anot = []
    lim_ang = math.sin(math.radians(PAR["ang_min_graus"]))
    brutos = {}                                   # aresta -> candidatos (forma decidida depois, com o comprimento mediano)
    afastados = {}                                # aresta -> traço verde perto mas sem tocar (T de grupo deslocado)
    for e in G["arestas"]:
        pts = e["pts_pt"]
        acum = [0.0]
        for i in range(len(pts) - 1): acum.append(acum[-1] + math.dist(pts[i], pts[i + 1]))
        tiq = []
        for i in range(len(pts) - 1):
            A, B = pts[i], pts[i + 1]; Ls = math.dist(A, B)
            if Ls < 0.5: continue
            ex, ey = (B[0] - A[0]) / Ls, (B[1] - A[1]) / Ls; nx, ny = -ey, ex
            for k in perto(((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), Ls / 2 + PAR["tique_max_pt"]):
                s = segs[k]; Lt = L(s)
                if Lt < PAR["tique_min_pt"]: continue
                vx, vy = (s[1][0] - s[0][0]) / Lt, (s[1][1] - s[0][1]) / Lt
                if abs(vx * nx + vy * ny) < lim_ang: continue                  # quase paralelo ao eletroduto
                d = [(q[0] - A[0]) * nx + (q[1] - A[1]) * ny for q in s]
                t_ = [(q[0] - A[0]) * ex + (q[1] - A[1]) * ey for q in s]
                # ponto de contato com o eletroduto (interseção da reta do tique com a do trecho)
                if d[0] == d[1]: continue
                f = d[0] / (d[0] - d[1]); tc = t_[0] + f * (t_[1] - t_[0])
                if not (-0.5 <= tc <= Ls + 0.5): continue
                s_abs = acum[i] + tc                              # traços de símbolo na ponta (cruz da luminária)
                if PAR["margem_ponta_pt"] and (s_abs < PAR["margem_ponta_pt"] or s_abs > acum[-1] - PAR["margem_ponta_pt"]): continue
                dmin, dmax = min(d), max(d)
                if dmin > PAR["toque_pt"] or dmax < -PAR["toque_pt"]:          # nem cruza nem encosta
                    if verde[k] and abs(dmin + dmax) / 2 <= 12:
                        afastados.setdefault(e["id"], []).append({"s": acum[i] + tc, "seg": s, "d": d, "v": (vx, vy)})
                    continue
                cruza = dmin < -1.0 and dmax > 1.0
                if not cruza and atravessa_outro(s, e["id"]): continue
                if not cruza and max(abs(dmin), abs(dmax)) < 2.0: continue
                if (round(s[0][0], 1), round(s[0][1], 1)) in ja_usados or (round(s[1][0], 1), round(s[1][1], 1)) in ja_usados: continue
                mx_, my_ = (s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2
                if any(z[0] <= mx_ <= z[2] and z[1] <= my_ <= z[3] for z in zonas): continue
                tiq.append({"s": acum[i] + tc, "cruza": cruza, "seg": s, "d": d, "Lt": Lt, "v": (vx, vy), "verde": verde[k]})
        if tiq: brutos[e["id"]] = tiq
    # tique inteiro deslocado (Obra A 008, ramal do chuveiro QD206/QD207): no eletroduto curvo o AltoQi desenha o tique
    # inteiro (11,4 pt) ao lado da curva, encostando nela; lido como "meio" virava retorno e o cacho "8 / 6" sem letra
    # era descartado como feixe vizinho. O meio tique verdadeiro tem metade do comprimento (≈ 6 pt)
    frac = PAR["inteiro_pelo_comprimento"]
    if frac:
        Ls = sorted(t["Lt"] for tq in brutos.values() for t in tq if t["cruza"])
        Lmed = Ls[len(Ls) // 2] if Ls else 0
        for tq in brutos.values():
            for t in tq:
                if not t["cruza"] and Lmed and t["Lt"] >= frac * Lmed: t["cruza"] = True; t["deslocado"] = True
        # no grupo deslocado o T verde também sai do lugar (fica solto ao lado da curva ou só encosta pela barra):
        # traço verde no trecho do grupo = terra
        for eid, tq in brutos.items():
            des = [t["s"] for t in tq if t.get("deslocado")]
            if not des: continue
            lo, hi = min(des) - PAR["passo_max_pt"], max(des) + PAR["passo_max_pt"]
            for t in tq:
                if t.get("verde") and not t["cruza"] and lo <= t["s"] <= hi: t["forcar"] = "T"
            for t in afastados.get(eid, []):
                if lo <= t["s"] <= hi: tq.append(dict(t, cruza=False, forcar="T", Lt=L(t["seg"])))
    for e in G["arestas"]:
        tiq = []
        for t in brutos.get(e["id"], []):
            s, d, (vx, vy), cruza = t["seg"], t["d"], t["v"], t["cruza"]
            # ponta(s) livres: no meio tique, a ponta longe do eletroduto; no inteiro, as duas
            pontas = [s[0], s[1]] if cruza else [s[0] if abs(d[0]) > abs(d[1]) else s[1]]
            orn = ""
            for P in pontas:
                sx = 1 if P == s[1] else -1
                o = ornamento(P, s, vx * sx, vy * sx)
                orn = orn or o
            if t.get("forcar"): orn = "T"
            if orn == "invalido": continue
            tiq.append({"s": t["s"], "cruza": cruza, "orn": orn, "seg": s, "tipo": t.get("forcar") or chave(cruza, orn),
                        "deslocado": t.get("deslocado", False)})
        if not tiq: continue
        tiq.sort(key=lambda t: t["s"])
        u = []
        for t in tiq:                                                            # desenhos duplicados
            if u and abs(u[-1]["s"] - t["s"]) < 0.35 and u[-1]["cruza"] == t["cruza"]:
                if t["orn"] and not u[-1]["orn"]: u[-1] = t
                continue
            u.append(t)
        # cachos: tiques consecutivos a até passo_max
        cachos, cur = [], [u[0]]
        for t in u[1:]:
            if t["s"] - cur[-1]["s"] <= PAR["passo_max_pt"]: cur.append(t)
            else: cachos.append(cur); cur = [t]
        cachos.append(cur)
        for c in cachos:
            if len(c) < PAR["tiques_minimo"] or (len(c) == 1 and not c[0]["orn"]): continue   # solto: ruído
            grupos = agrupar(c, lambda t: t["s"])
            if PAR["descartar_meio_sem_comando"] and all(not t["cruza"] for t in c):
                # feixe: grupo todo de meio tique, sem letra de comando, mas com nº de circuito/QD no texto
                # = fiação desenhada no eletroduto VIZINHO (aqui só encosta)
                tx = [w for t in c for w in textos_do_tique(t["seg"])]
                if tx and not any(len(w) == 1 and w.isalpha() for w in tx) and \
                        any(w.startswith("QD") or w.replace(".", "").isdigit() for w in tx): continue
            xs = [q[0] for t in c for q in t["seg"]]; ys = [q[1] for t in c for q in t["seg"]]
            anot.append({"modo": "sobre", "aresta": e["id"], "dist_m": 0.0,
                         "grupos": [" ".join(t["tipo"] for t in g_) for g_ in grupos],
                         "formas": [" ".join(("inteiro" if t["cruza"] else "meio") + (f"+{t['orn']}" if t["orn"] else "")
                                             + ("(deslocado)" if t["deslocado"] else "") for t in g_) for g_ in grupos],
                         "tiques": [[{"tipo": t["tipo"], "textos": textos_do_tique(t["seg"]),
                                     "pos_pt": [round((t["seg"][0][k] + t["seg"][1][k]) / 2, 1) for k in (0, 1)]} for t in g_]
                                    for g_ in grupos],
                         "caixa_pt": [min(xs) - 14, min(ys) - 14, max(xs) + 14, max(ys) + 14]})
    return anot


anot, usados = ([], [])
if a.modo in ("chamada", "auto"): anot, usados = modo_chamada()
if a.modo in ("sobre", "auto"):
    anot += modo_sobre(set(usados))   # auto: tique já lido numa anotação com base/chamada não conta de novo

por_aresta = {}
for k, an in enumerate(anot):
    an["id"] = f"T{k:02d}"
    if an.get("aresta"): por_aresta.setdefault(an["aresta"], []).append(an["id"])
    if a.recortes:
        os.makedirs(a.recortes, exist_ok=True)
        r = pymupdf.Rect(*an["caixa_pt"]) * page.rotation_matrix; r.normalize()
        an["recorte"] = os.path.join(a.recortes, f"{an['id']}.png")
        page.get_pixmap(dpi=300, clip=r).save(an["recorte"])
json.dump({a.vista: {"anotacoes": anot, "por_aresta": por_aresta}}, open(a.saida, "w"), ensure_ascii=False, indent=1)
print(f"modo {a.modo} | anotações {len(anot)} | ligadas a aresta {sum(1 for x in anot if x.get('aresta'))}")
for an in anot: print(" ", an["id"], an["modo"], an.get("aresta"), an.get("dist_m"), an["grupos"])
