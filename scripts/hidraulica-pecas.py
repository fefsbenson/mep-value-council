"""H4 — Peças de utilização, registros, hidrômetros e blocos por camada; H3 — conexões pela topologia do tubo.

H4 (contagem por símbolo, sem agente):
1. Peças de utilização na CAMADA própria (AltoQi: "AF-Peça de utilização"): cada bloco (traços que se tocam) é uma peça;
   o tipo vem do CÓDIGO em texto real ao lado (CH, VS, LV, PIA, TLR, MLR…), atribuído 1:1 pelo par mais próximo
   (um rótulo não serve duas peças). Peça sem rótulo no raio: (a) SOBRE APARELHO DA ARQUITETURA — bloco IFC
   (camada + tamanho) que na mesma prancha só aparece junto de peças rotuladas de UM tipo (≥ 2 exemplos); (b) por
   ANALOGIA (INFERIDO): o mesmo arranjo de peças
   vizinhas (forma + posição relativa, 8 orientações) de peças rotuladas que concordam no tipo (banheiro
   repetido/espelhado); senão "sem_rotulo" (aviso). A forma SOZINHA não define o tipo (Obra A B/C: pia de parede usa o
   círculo do chuveiro; 009: "círculo = chuveiro" deu +3 chuveiros — regra removida).
   Sem camada (`pecas.camada` ausente): cada código em texto dentro do `clip` é uma peça (método "rótulo").
2. Símbolos pela LEGENDA (registro de gaveta, de pressão, hidrômetro…): a linha da legenda é lida pelo texto real
   (regex → tipo, no YAML), o modelo são os traços à esquerda do texto na mesma linha (só das `camadas`, quando dadas).
   Na planta, cada traço do modelo com tamanho ≥ 50 % do maior serve de âncora; a imagem do modelo (8 orientações)
   tem de estar presente na planta (presença ≥ `limiar`, 0,98: o bloco do CAD é idêntico). Mesmo centro (≤ 20 % do
   maior traço) = mesma peça; entre modelos diferentes vence o mais presente e, empatado, o que explica mais a planta
   (o registro de pressão contém a "gravata" do de gaveta).
3. Blocos por camada (ex.: "AF-Distribuidor PEX"): grupos de traços que se tocam, com tamanho mínimo.
4. Placar: contagem do motor × lista do projetista (REFERÊNCIA para validar, nunca fonte), por regex do grupo.

H3 (`--conexoes [--tubos T.json]`), em duas partes:
H3a — KIT DE PONTA, sem topologia: por peça do H4 (símbolo), por hidrômetro, por coletor do barrilete (hidrômetros
alinhados = um coletor ø50 com n derivações → n − 1 tês de redução + 1 bucha) e por shaft; o kit fica em
`data/kit-ponta-hidraulica.yaml` com a fonte (AltoQi do próprio projeto: confirmar em outro projetista).
H3b — MEIO DE CAMINHO: (a) SÍMBOLO — a camada de conexões (AltoQi "AF-Conexões") desenha cada boca como "corpo" do
centro até a boca + tique perpendicular; boca vertical = círculo no centro. UMA conexão por centro: ≥ 3 bocas = tê
(maior diâmetro que chega no nó; dois diâmetros = tê de redução maior×menor), 2 a 90° = joelho, 2 alinhadas =
luva/redução, 2 materiais = transição, horizontal + círculo = joelho vertical; mesma conexão desenhada 2 vezes
(tipo igual a ≤ 0,5 pt) conta 1. Material/diâmetro = grafo do H1 (`hidraulica-tubos.py planta`, frente hid-tubos).
(b) TOPOLOGIA — no mesmo grafo: grau ≥ 3 = grau − 2 tês, conferidos um a um com os do símbolo.

Uso:
  python hidraulica-pecas.py PRANCHA.pdf CONFIG.yaml SAIDA.json [--lista LISTA.json] [--imagem AUDITORIA.png]
         [--conexoes [--tubos T.json]] [--legenda-pdf LEGENDA.pdf]
CONFIG (exemplo Obra A/AltoQi em data/projects/obra-a/findings/hidraulica-motor/pecas/config-obraa-tipo.yaml):
  clip: [x0, y0, x1, y1]          # opcional, pt nativos do PDF (os de get_drawings)
  pecas: {camada: "AF-Peça de utilização", agrupar_pt: 1.0, raio_rotulo_pt: 30,
          codigos: {CH: chuveiro, VS: vaso_sanitario, LV: lavatorio, PIA: pia, TLR: tanque, MLR: maquina_lavar}}
  legenda: {titulo: "^Legenda - ", camadas: [Simbolos], largura_simbolo_pt: 30, limiar: 0.98, sequencia_do_bloco: 2,
            tipos: {"gaveta": registro_gaveta, "[Pp]ress": registro_pressao}}
  blocos: {distribuidor_pex: {camada: "AF-Distribuidor PEX", agrupar_pt: 1.0, tam_min_pt: 8}}
  lista: {chuveiro: "^Chuveiro", registro_gaveta: "^Registro de gaveta"}
LISTA: saída do `hidraulica-lista.py` (ou JSON {grupo, descricao, quantidade} do protótipo do estudo).
Saída: {pdf, itens: [{tipo, xy_pt, metodo, ...}], contagem, placar, avisos, conexoes?}
"""
import argparse, collections, glob, json, math, os, re, sys, pathlib
import numpy as np, cv2, pymupdf, yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from simbolos_assinatura import raster, variantes, uniao, KD, PXL  # noqa: E402


# ------------------------------------------------------------------ geometria básica
def ret(g):
    """Retângulo verdadeiro do desenho (o `rect` do pymupdf some com traço horizontal/vertical — R27.10/R27.26)."""
    xs, ys = [], []
    for it in g["items"]:
        for q in it[1:]:
            if isinstance(q, pymupdf.Point): xs.append(q.x); ys.append(q.y)
            elif isinstance(q, pymupdf.Rect): xs += [q.x0, q.x1]; ys += [q.y0, q.y1]
            elif isinstance(q, pymupdf.Quad): xs += [v.x for v in q]; ys += [v.y for v in q]
    return pymupdf.Rect(min(xs), min(ys), max(xs), max(ys)) if xs else pymupdf.Rect(g["rect"])


def toca(r, R, d=0.0): return r.x0 <= R.x1 + d and r.x1 >= R.x0 - d and r.y0 <= R.y1 + d and r.y1 >= R.y0 - d


def centro(r): return ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)


def tam(r): return max(r.width, r.height)


def assinatura_tipos(gs):
    """Forma do bloco: multiconjunto dos tipos de item de cada traço (invariante a rotação)."""
    return tuple(sorted(collections.Counter(tuple(sorted(collections.Counter(i[0] for i in g["items"]).items()))
                                            for g in gs).items()))


def agrupar(gs, eps):
    """Traços que se tocam (folga eps pt) = um bloco. União à mão (retângulo degenerado)."""
    grupos = []
    for g in gs:
        r = g["R"]; ds = [g]
        hit = [x for x in grupos if toca(x["r"], r, eps)]
        for x in hit: r = uniao(r, x["r"]); ds += x["d"]; grupos.remove(x)
        grupos.append({"r": r, "d": ds})
    return grupos


class Indice:
    """Índice espacial grosso (célula de 20 pt) para vizinhança de desenhos."""
    def __init__(self, gs, cel=20.0):
        self.gs, self.cel, self.idx = gs, cel, collections.defaultdict(list)
        for j, g in enumerate(gs):
            r = g["R"]
            for i in range(int(r.x0 // cel), int(r.x1 // cel) + 1):
                for k in range(int(r.y0 // cel), int(r.y1 // cel) + 1): self.idx[(i, k)].append(j)

    def em(self, box):
        js = set()
        for i in range(int(box.x0 // self.cel), int(box.x1 // self.cel) + 1):
            for k in range(int(box.y0 // self.cel), int(box.y1 // self.cel) + 1): js.update(self.idx.get((i, k), ()))
        return [self.gs[j] for j in sorted(js) if toca(self.gs[j]["R"], box)]


def linhas_texto(page):
    """Linhas de texto real: (texto, retângulo nativo, retângulo na vista girada)."""
    M = page.rotation_matrix; out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = " ".join(s["text"] for s in ln["spans"]).strip()
            if t: out.append((t, pymupdf.Rect(ln["bbox"]), pymupdf.Rect(ln["bbox"]) * M))
    return out


def desenhos(page):
    D = page.get_drawings()
    M = page.rotation_matrix
    for g in D: g["R"] = ret(g); g["V"] = g["R"] * M; g["t"] = tam(g["R"])
    return D


# ------------------------------------------------------------------ 1. peças de utilização (camada + código)
def pecas(page, D, cfg, clip, avisos):
    pc = cfg["pecas"]; cod = pc["codigos"]; raio = pc.get("raio_rotulo_pt", 30)
    palavras = [(w[4].strip(".:,;"), pymupdf.Rect(w[:4])) for w in page.get_text("words")]
    rotulos = [(t, r) for t, r in palavras if t in cod and (clip is None or toca(r, clip))]
    itens = []
    if not pc.get("camada"):                          # sem camada: o rótulo é a peça, SÓ dentro da vista declarada
        if not pc.get("vistas"):
            avisos.append("peças por rótulo exigem `pecas.vistas` (recorte da planta do apto): sem recorte, nada é contado "
                          "(a mesma sigla aparece em notas, tabelas e outras vistas)")
            return itens
        M = page.rotation_matrix
        for vs in pc["vistas"]:
            V = pymupdf.Rect(*vs["clip_vista"])
            for t, r in rotulos:
                if V.contains(centro(r * M)):
                    itens.append({"tipo": cod[t], "codigo": t, "xy_pt": [round(v, 1) for v in centro(r)], "vista": vs["nome"],
                                  "metodo": f"rótulo na vista {vs['nome']} (sem símbolo de peça na planta)",
                                  **({"conferencia": True} if vs.get("papel") == "conferencia" else {})})
        return itens
    gs = [g for g in D if g.get("layer") == pc["camada"] and (clip is None or toca(g["R"], clip))]
    blocos = agrupar(gs, pc.get("agrupar_pt", 1.0))
    # atribuição 1:1 pelo par mais próximo (rótulo × peça), dentro do raio
    pares = sorted((math.dist(centro(b["r"]), centro(r)), i, j) for i, b in enumerate(blocos)
                   for j, (t, r) in enumerate(rotulos) if math.dist(centro(b["r"]), centro(r)) <= raio)
    de_bloco, usado = {}, set()
    for d, i, j in pares:
        if i in de_bloco or j in usado: continue
        de_bloco[i] = (j, d); usado.add(j)
    forma_tipos = collections.defaultdict(set)
    for i, b in enumerate(blocos):
        b["forma"] = (assinatura_tipos(b["d"]), round(tam(b["r"]) * 2) / 2)
        if i in de_bloco: forma_tipos[b["forma"][0]].add(cod[rotulos[de_bloco[i][0]][0]])
    aparelho = por_aparelho(D, blocos, {i: cod[rotulos[j][0]] for i, (j, _) in de_bloco.items()}, pc.get("aparelho"))
    analogia = por_analogia(blocos, {i: cod[rotulos[j][0]] for i, (j, _) in de_bloco.items()}, pc.get("raio_contexto_pt", 60),
                            pc.get("tol_contexto_pt", 1.5))
    for i, b in enumerate(blocos):
        x = {"xy_pt": [round(v, 1) for v in centro(b["r"])], "tam_pt": round(tam(b["r"]), 1), "camada": pc["camada"]}
        if i in de_bloco:
            t = rotulos[de_bloco[i][0]][0]
            x.update(tipo=cod[t], codigo=t, metodo="camada + rótulo", dist_rotulo_pt=round(de_bloco[i][1], 1))
        elif i in aparelho:
            x.update(tipo=aparelho[i]["tipo"], aparelho=aparelho[i],
                     metodo="sobre aparelho da arquitetura: mesmo bloco (camada + tamanho) que peças rotuladas deste tipo na prancha")
        elif i in analogia:
            x.update(tipo=analogia[i][0], inferido=True,
                     metodo="INFERIDO por analogia: sem rótulo no raio; mesmo arranjo de peças vizinhas (forma + posição, "
                            "8 orientações) que peça(s) rotulada(s) da prancha, todas do mesmo tipo", analogos=analogia[i][1])
        else:
            x.update(tipo="sem_rotulo", metodo="camada; sem rótulo no raio e forma comum a vários tipos",
                     tipos_possiveis=sorted(forma_tipos.get(b["forma"][0], ())))
            avisos.append(f"peça sem rótulo em {x['xy_pt']} (formas possíveis: {x['tipos_possiveis']})")
        itens.append(x)
    sobra = [rotulos[j][0] for j in range(len(rotulos)) if j not in usado]
    if sobra: avisos.append(f"rótulos sem peça na camada (até {raio} pt): {collections.Counter(sobra)}")
    return itens


def por_aparelho(D, blocos, tipo_de, cfg):
    """Peça sem rótulo → tipo pelo APARELHO da arquitetura no PDF (bacia, tanque, cuba…): o bloco mais próximo (≤ raio)
    nas camadas IFC dadas, identificado por camada + tamanho (papel, 2 pt). O bloco só define o tipo quando, na mesma
    prancha, aparece junto de ≥ min_exemplos peças ROTULADAS e todas do mesmo tipo (bloco → tipo lido do desenho)."""
    if not cfg: return {}
    R = cfg.get("raio_pt", 15); tmin, tmax = cfg.get("tam_pt", [8, 80])
    por_camada = {c: Indice([g for g in D if g.get("layer") == c and g["t"] < tmax]) for c in cfg["camadas"]}
    def sig(c):
        out = []
        for cam, ix in por_camada.items():
            G = [gr for gr in agrupar(ix.em(pymupdf.Rect(c[0] - R, c[1] - R, c[0] + R, c[1] + R)), 0.3) if tmin <= tam(gr["r"]) <= tmax]
            if G:
                gr = min(G, key=lambda gr: math.dist(c, centro(gr["r"])))
                out.append((cam, tuple(sorted((round(gr["r"].width / 2) * 2, round(gr["r"].height / 2) * 2)))))
        return out
    S = {i: sig(centro(b["r"])) for i, b in enumerate(blocos)}
    mapa = collections.defaultdict(collections.Counter)
    for i, t in tipo_de.items():
        for sg in S[i]: mapa[sg][t] += 1
    out = {}
    for i in range(len(blocos)):
        if i in tipo_de: continue
        for sg in S[i]:                                   # ordem das camadas do YAML = prioridade
            c = mapa.get(sg)
            if c and len(c) == 1 and sum(c.values()) >= cfg.get("min_exemplos", 2):
                out[i] = {"tipo": next(iter(c)), "camada": sg[0], "bloco_pt": list(sg[1]), "exemplos_rotulados": sum(c.values())}
                break
    return out


def por_analogia(blocos, tipo_de, raio, tol):
    """Peça sem rótulo → tipo da peça rotulada com o MESMO arranjo: mesma forma e, em volta (≤ raio), as mesmas vizinhas
    (forma + vetor relativo, tolerância tol pt) em alguma das 8 orientações. Só vale se todos os análogos concordam."""
    C = [centro(b["r"]) for b in blocos]; F = [b["forma"][0] for b in blocos]
    def ctx(i):
        return [(F[j], C[j][0] - C[i][0], C[j][1] - C[i][1]) for j in range(len(blocos))
                if j != i and math.dist(C[i], C[j]) <= raio]
    ops = [lambda x, y: (x, y), lambda x, y: (-y, x), lambda x, y: (-x, -y), lambda x, y: (y, -x),
           lambda x, y: (-x, y), lambda x, y: (y, x), lambda x, y: (x, -y), lambda x, y: (-y, -x)]
    def igual(a, b):
        if len(a) != len(b) or not a: return False
        for op in ops:
            usados = set()
            for f, x, y in a:
                X, Y = op(x, y)
                k = next((k for k, (g, u, v) in enumerate(b) if k not in usados and g == f and math.hypot(u - X, v - Y) <= tol), None)
                if k is None: break
                usados.add(k)
            else: return True
        return False
    out = {}
    for i in range(len(blocos)):
        if i in tipo_de: continue
        ci = ctx(i)
        ana = [j for j in tipo_de if F[j] == F[i] and igual(ci, ctx(j))]
        tipos = {tipo_de[j] for j in ana}
        if len(tipos) == 1: out[i] = (tipos.pop(), [[round(v, 1) for v in C[j]] for j in ana])
    return out


# ------------------------------------------------------------------ 2. símbolos pela legenda
def modelos_legenda(page, D, lg, avisos):
    """Linhas da legenda (texto real) → modelos. Coordenadas da vista girada só para achar a linha."""
    L = linhas_texto(page)
    tits = [v for t, _, v in L if re.search(lg["titulo"], t)]
    if not tits: avisos.append(f"legenda '{lg['titulo']}' não achada"); return [], None
    tit = tits[0]; larg = lg.get("largura_simbolo_pt", 30); alt = lg.get("altura_max_pt", 400)
    # linhas abaixo do título, alinhadas à esquerda numa mesma coluna (x0 até `coluna_pt` do 1º texto abaixo)
    abaixo = sorted([(t, v) for t, _, v in L if v.y0 >= tit.y1 - 1 and v.y0 <= tit.y1 + alt
                     and tit.x0 - larg - 80 <= v.x0 <= tit.x1 + larg + 40], key=lambda x: x[1].y0)
    linhas = [(t, v) for t, v in abaixo if any(re.search(rx, t) for rx in lg["tipos"])]
    faltam = [rx for rx in lg["tipos"] if not any(re.search(rx, t) for t, _ in linhas)]
    if faltam: avisos.append(f"legenda '{lg['titulo']}' sem linha para {faltam}: use --legenda-pdf com a legenda do mesmo projetista")
    todas = [v for _, v in abaixo]
    camadas = set(lg.get("camadas") or [])
    mods = []
    for t, v in linhas:
        ac = [u for u in todas if u.y1 < v.y0 - 0.5 and abs(u.x0 - v.x0) < 5]
        ab = [u for u in todas if u.y0 > v.y1 + 0.5 and abs(u.x0 - v.x0) < 5]
        y0 = (max(u.y1 for u in ac) + v.y0) / 2 if ac else v.y0 - (v.height / 2)
        y1 = (min(u.y0 for u in ab) + v.y1) / 2 if ab else v.y1 + (v.height / 2)
        box = pymupdf.Rect(v.x0 - larg, y0, v.x0 - 0.5, y1)
        ds = [g for g in D if box.contains(g["V"]) and (not camadas or g.get("layer") in camadas)
              and g["t"] < larg and (g.get("color") or g.get("fill"))]
        tipo = next(tp for rx, tp in lg["tipos"].items() if re.search(rx, t))
        if not ds: avisos.append(f"legenda: linha '{t}' sem traços à esquerda"); continue
        mods.append({"tipo": tipo, "texto": t, "d": ds, "U": uniao(*(g["R"] for g in ds))})
    caixa = uniao(*(m["U"] for m in mods)) if mods else None
    return mods, caixa


def presenca_do_bloco(best, ix, c, meia, k, camadas_m, folga):
    """Presença recalculada só com a maior SEQUÊNCIA de traços do PDF (seqno com saltos ≤ folga): o CAD emite os traços
    de um bloco em sequência (Obra A B: gaveta = 6 traços seguidos). Símbolo "composto" por traços de blocos vizinhos
    (treliça de gravatas em fileiras sobrepostas) não tem uma sequência que o explique sozinha e cai."""
    rec, pre, cen, v, td = best
    usados = []
    for g in ix.em(pymupdf.Rect(c[0] - meia * k, c[1] - meia * k, c[0] + meia * k, c[1] + meia * k)):
        if g.get("layer") not in camadas_m: continue
        w = raster([g], c, meia, k)
        if w.sum() and (w & td).sum() >= 0.8 * w.sum(): usados.append(g)
    usados.sort(key=lambda g: g["seqno"]); corridas, cur = [], []
    for g in usados:
        if cur and g["seqno"] - cur[-1]["seqno"] > folga: corridas.append(cur); cur = []
        cur.append(g)
    if cur: corridas.append(cur)
    melhor = 0.0
    for run in corridas:
        wd = cv2.dilate(raster(run, c, meia, k).astype(np.uint8), KD, iterations=1) > 0
        melhor = max(melhor, (v & wd).sum() / max(v.sum(), 1))
    return (float(melhor), pre, cen)


def casar_legenda(D, mods, lg, clip, excluir, avisos):
    camadas = set(lg.get("camadas") or [])
    plan = [g for g in D if (not camadas or g.get("layer") in camadas) and (clip is None or toca(g["R"], clip))
            and not any(toca(g["R"], e, 1) for e in excluir) and (g.get("color") or g.get("fill"))]
    ix = Indice(plan); lim = lg.get("limiar", 0.98); kmin, kmax = lg.get("escala", [0.85, 1.18])
    achados = []
    seq = lg.get("sequencia_do_bloco")
    for mi, m in enumerate(mods):
        tm = max(g["t"] for g in m["d"]); U = m["U"]; dets = []; camadas_m = {g.get("layer") for g in m["d"]}
        for A in (g for g in m["d"] if g["t"] >= 0.5 * tm):
            ca = centro(A["R"]); asp = min(A["R"].width, A["R"].height) / max(A["t"], 1e-6)
            meia = max(abs(U.x0 - ca[0]), abs(U.x1 - ca[0]), abs(U.y0 - ca[1]), abs(U.y1 - ca[1])) + 1
            VT = variantes(raster(m["d"], ca, meia, 1.0))
            for q in plan:
                if q.get("layer") != A.get("layer"): continue
                k = q["t"] / max(A["t"], 1e-6)
                if not kmin <= k <= kmax or abs(min(q["R"].width, q["R"].height) / max(q["t"], 1e-6) - asp) > 0.12: continue
                c = centro(q["R"])
                W = raster(ix.em(pymupdf.Rect(c[0] - meia * k, c[1] - meia * k, c[0] + meia * k, c[1] + meia * k)), c, meia, k)
                wd = cv2.dilate(W.astype(np.uint8), KD, iterations=1) > 0
                best = None
                for v in VT:
                    rec = (v & wd).sum() / max(v.sum(), 1)
                    if best is None or rec > best[0]:
                        td = cv2.dilate(v.astype(np.uint8), KD, iterations=2) > 0
                        pre = (W & td).sum() / max(W.sum(), 1); ys, xs = np.nonzero(v)
                        best = (float(rec), float(pre), (c[0] + (xs.mean() / PXL - meia) * k, c[1] + (ys.mean() / PXL - meia) * k),
                                v, td)
                if best[0] >= lim and seq is not None:
                    best = presenca_do_bloco(best, ix, c, meia, k, camadas_m, seq)
                best = best[:3]
                if best[0] >= lim: dets.append({"tipo": m["tipo"], "mod": mi, "rec": best[0], "pre": best[1], "c": best[2], "tm": tm})
        dets.sort(key=lambda d: (-d["rec"], -d["pre"])); fic = []
        for d in dets:     # mesmo modelo: mesma peça se o centro coincide (≤ 20 % do maior traço; âncoras diferentes do
            # mesmo bloco dão o mesmo centro a < 0,5 pt). Blocos sobrepostos de verdade (Torre B: 2 fileiras de
            # hidrômetros deslocadas ~3 pt) ficam separados.
            if not any(math.dist(d["c"], f["c"]) <= 0.2 * tm for f in fic): fic.append(d)
        achados += fic
    # modelos diferentes (mesmo tipo ou não: reservatório tem gaveta ABNT e industrial) com o MESMO centro (≤ 20 % do maior traço; ex.: a "gravata" do registro de gaveta dentro do de
    # pressão, centros a ≤ 0,5 pt): vence o mais presente, depois o que explica mais. Símbolos distintos que se sobrepõem
    # na projeção (hidrômetro × registro no shaft, centros a ~3 pt) ficam os dois.
    achados.sort(key=lambda d: (-round(d["rec"], 3), -d["pre"])); fin = []
    for d in achados:
        if any(f["mod"] != d["mod"] and math.dist(d["c"], f["c"]) <= 0.2 * min(d["tm"], f["tm"]) for f in fin): continue
        fin.append(d)
    return [{"tipo": d["tipo"], "xy_pt": [round(v, 1) for v in d["c"]], "metodo": "legenda (modelo na camada)",
             "presenca": round(d["rec"], 3), "explica": round(d["pre"], 3)} for d in fin]


# ------------------------------------------------------------------ 3. blocos por camada
def blocos_camada(D, cfg, clip, excluir):
    out = []
    for tipo, b in (cfg.get("blocos") or {}).items():
        gs = [g for g in D if g.get("layer") == b["camada"] and (clip is None or toca(g["R"], clip))
              and not any(toca(g["R"], e, 1) for e in excluir)]
        for gr in agrupar(gs, b.get("agrupar_pt", 1.0)):
            if tam(gr["r"]) < b.get("tam_min_pt", 0): continue
            out.append({"tipo": tipo, "xy_pt": [round(v, 1) for v in centro(gr["r"])], "tam_pt": round(tam(gr["r"]), 1),
                        "metodo": f"bloco na camada {b['camada']}", "n_tracos": len(gr["d"])})
    return out


# ------------------------------------------------------------------ 4. placar × lista (referência)
def ler_lista(lista_json, prancha=None):
    """Itens da lista do projetista: formato do `hidraulica-lista.py` ({pranchas: [{itens}]}, item/medida/material/sistema)
    ou o do protótipo do estudo (grupo/descricao). Normaliza para {grupo, descricao, material, sistema, quantidade}."""
    d = json.load(open(lista_json))
    if isinstance(d, dict) and "pranchas" in d:
        ps = [p for p in d["pranchas"] if not prancha or re.search(prancha, (p.get("prancha") or "") + " " + p.get("arquivo", ""))]
        if len(ps) != 1: sys.exit(f"lista: {len(ps)} pranchas casam com --prancha {prancha!r} (use o código, ex.: PJA-HID-PE-004)")
        return [{"grupo": i["item"], "descricao": i.get("medida") or "", "material": i.get("material") or "",
                 "sistema": i.get("sistema") or "", "quantidade": i["quantidade"]} for i in ps[0]["itens"]]
    return [i for i in d if i.get("tipo") == "item"]


def placar(contagem, itens, mapa):
    out = []
    for tipo, rx in mapa.items():
        rx = {"grupo": rx} if isinstance(rx, str) else rx
        q = sum(i["quantidade"] for i in itens if all(re.search(v, i.get(k) or "") for k, v in rx.items()))
        n = contagem.get(tipo, 0)
        out.append({"tipo": tipo, "motor": n, "lista": q, "dif": round(n - q, 2)})
    return out


# ------------------------------------------------------------------ H3. conexões: símbolo (fonte) + topologia (conferência)
def conexoes_simbolo(D, camada, clip, tol=0.2):
    """Conexões desenhadas na camada própria. AltoQi: cada BOCA horizontal = "corpo" (traço do centro da conexão até a
    boca) + tique perpendicular com o meio na ponta do corpo; boca VERTICAL = círculo no centro. Devolve
    [{c, bocas: [ponta], vertical}] — o tipo sai do número de bocas e do ângulo entre elas."""
    L, circ = [], []
    for g in D:
        if g.get("layer") != camada or (clip is not None and not toca(g["R"], clip)): continue
        cs = [i for i in g["items"] if i[0] == "c"]
        if cs:
            ps = [(q.x, q.y) for i in cs for q in (i[1], i[4])]
            circ.append((sum(x for x, _ in ps) / len(ps), sum(y for _, y in ps) / len(ps)))
        L += [((i[1].x, i[1].y), (i[2].x, i[2].y)) for i in g["items"] if i[0] == "l"]
    meio = lambda s: ((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2)
    def perp(a, b):
        va = (a[1][0] - a[0][0], a[1][1] - a[0][1]); vb = (b[1][0] - b[0][0], b[1][1] - b[0][1])
        return abs(va[0] * vb[0] + va[1] * vb[1]) <= 0.1 * math.hypot(*va) * math.hypot(*vb)
    idx = collections.defaultdict(list)
    for j, s in enumerate(L): m = meio(s); idx[(round(m[0]), round(m[1]))].append(j)
    def tem_tique(pt, s):
        return any(L[j] is not s and math.dist(meio(L[j]), pt) <= tol and perp(L[j], s)
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in idx.get((round(pt[0]) + dx, round(pt[1]) + dy), ()))
    cx = []
    for s in L:
        for a, b in ((s[0], s[1]), (s[1], s[0])):
            if tem_tique(b, s):
                k = next((c for c in cx if math.dist(c["c"], a) <= tol), None)
                if k is None: k = {"c": a, "bocas": [], "vertical": False}; cx.append(k)
                k["bocas"].append(b); break
    for c0 in circ:                                     # círculo (às vezes em 2 metades) = boca vertical no centro
        k = next((c for c in cx if math.dist(c["c"], c0) <= 0.6), None)
        if k is None: cx.append({"c": c0, "bocas": [], "vertical": True})
        else: k["vertical"] = True
    return cx


def tubo_no_ponto(T, pt, max_pt=2.5):
    """(material, diâmetro) do trecho do grafo do hid-tubos mais próximo do ponto; None se nenhum a ≤ max_pt."""
    best = (max_pt, None)
    for t in T["trechos"]:
        P = t["pts_pt"]
        for i in range(len(P) - 1):
            (x1, y1), (x2, y2) = P[i], P[i + 1]; dx, dy = x2 - x1, y2 - y1; L2 = dx * dx + dy * dy or 1e-9
            u = max(0, min(1, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / L2)); d = math.dist(pt, (x1 + u * dx, y1 + u * dy))
            if d <= best[0]: best = (d, (t["mat"] or "?", t["diam"]))
    return best[1]


def tubos_no_no(T, c, bocas, raio):
    """(material, diâmetro) de todos os trechos do grafo do H1 que chegam no nó: os das bocas e os que passam a ≤ raio
    do centro — o tê pega o MAIOR diâmetro que chega nele (o rótulo mais próximo costuma ser o da derivação)."""
    out = [t for t in (tubo_no_ponto(T, b) for b in bocas) if t]
    for t in T["trechos"]:
        P = t["pts_pt"]
        for i in range(len(P) - 1):
            (x1, y1), (x2, y2) = P[i], P[i + 1]; dx, dy = x2 - x1, y2 - y1; L2 = dx * dx + dy * dy or 1e-9
            u = max(0, min(1, ((c[0] - x1) * dx + (c[1] - y1) * dy) / L2))
            if math.dist(c, (x1 + u * dx, y1 + u * dy)) <= raio: out.append((t["mat"] or "?", t["diam"])); break
    return out


def classificar(c, T, ang_joelho, raio_no):
    """Nome da conexão (UMA por centro): tê / tê de redução maior×menor / joelho / luva / redução / transição."""
    nb = len(c["bocas"]) + (1 if c["vertical"] else 0)
    tubos = tubos_no_no(T, c["c"], c["bocas"], raio_no) if T else []
    mats = sorted({t[0] for t in tubos if t[0] != "?"}) or (["?"] if tubos else [])
    ds = sorted({t[1] for t in tubos if t[1]}, reverse=True)
    mat = "/".join(mats) or "?"
    if nb >= 3:
        return f"tê {mat} {ds[0]}" if len(ds) == 1 else (f"tê de redução {mat} {ds[0]}x{ds[-1]}" if ds else f"tê {mat} ?")
    dtxt = "x".join(str(d) for d in ds) or "?"
    if nb == 2 and c["vertical"]: return f"joelho vertical {mat} {dtxt}"
    if nb == 2:
        (a, b), o = c["bocas"], c["c"]
        va, vb = (a[0] - o[0], a[1] - o[1]), (b[0] - o[0], b[1] - o[1])
        ang = math.degrees(math.acos(max(-1, min(1, (va[0] * vb[0] + va[1] * vb[1]) / (math.hypot(*va) * math.hypot(*vb) or 1e-9)))))
        if len(mats) > 1: return f"transição {mat} {dtxt}" + (" (com joelho)" if ang < 180 - ang_joelho / 2 else "")
        if ang >= 180 - ang_joelho / 2: return ("luva" if len(ds) <= 1 else "redução") + f" {mat} {dtxt}"
        return f"joelho {mat} {dtxt}"
    return f"ponta {mat} {dtxt}"


def topologia(T, ang_joelho):
    """Grafo do H1 (hidraulica-tubos.py planta): grau ≥ 3 = grau − 2 tês; grau 2 com mudança de direção = dobra;
    grau 2 com mudança de material/diâmetro = transição/redução; grau 1 = ponta."""
    inc = collections.defaultdict(list)
    for t in T["trechos"]:
        P = t["pts_pt"]
        for n, a, b in ((t["nos"][0], P[0], P[min(2, len(P) - 1)]), (t["nos"][1], P[-1], P[max(-3, -len(P))])):
            d = math.dist(a, b) or 1e-9; inc[n].append((t, ((b[0] - a[0]) / d, (b[1] - a[1]) / d)))
    pos = {n["id"]: n["pt"] for n in T["nos"]}
    out = []
    for n, Lt in inc.items():
        g = len(Lt); mats = sorted({t["mat"] or "?" for t, _ in Lt}); ds = sorted({t["diam"] for t, _ in Lt if t["diam"]}, reverse=True)
        x = {"no": n, "xy_pt": pos[n], "grau": g, "mat": "/".join(mats), "diam": "x".join(map(str, ds)) or "?"}
        if g >= 3: x["tipo"] = "tê"; x["n"] = g - 2
        elif g == 2:
            (t1, a), (t2, b) = Lt
            ang = math.degrees(math.acos(max(-1, min(1, -(a[0] * b[0] + a[1] * b[1])))))
            x["tipo"] = "dobra" if ang >= ang_joelho else ("transição" if len(mats) > 1 or len(ds) > 1 else "reta")
            x["ang"] = round(ang)
        else: x["tipo"] = "ponta"
        out.append(x)
    return out


def coletores(itens, tol=1.0, eps=15.0):
    """Coletores do barrilete = hidrômetros (H4) ALINHADOS na mesma reta (Obra A B: 2 fileiras no mesmo shaft, 2,2 pt
    de afastamento = 2 coletores). Shaft = coletores a ≤ eps pt. Devolve [(shaft, n_hidrometros)]."""
    H = [tuple(x["xy_pt"]) for x in itens if x["tipo"] == "hidrometro"]
    shafts = []
    for h in H:                                        # ligação simples com união dos grupos que o ponto encosta
        hit = [g for g in shafts if any(math.dist(h, q) <= eps for q in g)]
        novo = [h] + [q for g in hit for q in g]
        shafts = [g for g in shafts if g not in hit] + [novo]
    out = []
    for i, g in enumerate(shafts):
        eixo = 0 if (max(p[0] for p in g) - min(p[0] for p in g)) > (max(p[1] for p in g) - min(p[1] for p in g)) else 1
        linhas = []                                    # agrupar pela coordenada perpendicular ao coletor
        for p in sorted(g, key=lambda p: p[1 - eixo]):
            if linhas and abs(p[1 - eixo] - linhas[-1][-1][1 - eixo]) <= tol: linhas[-1].append(p)
            else: linhas.append([p])
        out += [(i, len(l)) for l in linhas]
    return out


def kit_ponta(itens, kit, avisos):
    """H3a — kit por peça (símbolo do H4), por hidrômetro, por coletor e por shaft (data/kit-ponta-hidraulica.yaml)."""
    cont = collections.Counter(x["tipo"] for x in itens)
    res, origem = collections.Counter(), {}
    def soma(nome, n, regra, d):
        res[nome] += n; origem[nome] = {"regra": regra, "validavel": d.get("validavel", False), "fonte": d.get("fonte")}
    for tipo, conj in (kit.get("por_peca") or {}).items():
        for nome, d in conj.items(): soma(nome, d["n"] * cont.get(tipo, 0), f"{d['n']} por {tipo}", d)
    for nome, d in (kit.get("por_hidrometro") or {}).items(): soma(nome, d["n"] * cont.get("hidrometro", 0), f"{d['n']} por hidrômetro", d)
    col = coletores(itens)
    for nome, d in (kit.get("por_coletor") or {}).items():
        soma(nome, sum((n - 1) if d["n"] == "n-1" else d["n"] for _, n in col), f"{d['n']} por coletor", d)
    for nome, d in (kit.get("por_shaft") or {}).items(): soma(nome, d["n"] * len({s for s, _ in col}), f"{d['n']} por shaft", d)
    if cont.get("sem_rotulo"): avisos.append(f"H3a: {cont['sem_rotulo']} peça(s) sem tipo ficam sem kit")
    return dict(sorted(res.items())), origem, [n for _, n in col]


def conexoes(D, cfg, clip, itens, tubos_json, avisos):
    cx_cfg = cfg["conexoes"]; ang = cx_cfg.get("ang_joelho", 60)
    out = {}
    if cx_cfg.get("kit"):                                                     # H3a — ponta, pelo símbolo da peça
        kpath = pathlib.Path(__file__).parent.parent / cx_cfg["kit"]["arquivo"]
        kit = yaml.safe_load(open(kpath))["projetistas"][cx_cfg["kit"]["projetista"]]
        h3a, origem, col = kit_ponta(itens, kit, avisos)
        out["h3a_kit"] = {"contagem": h3a, "origem": origem, "coletores_hidrometros": col, "fonte_kit": kit["fonte"],
                          "fonte_prancha": kit.get("fonte_prancha")}
    T = json.load(open(tubos_json))["sistemas"][cx_cfg.get("sistema", "AF")] if tubos_json else None
    if T is None: avisos.append("H3b sem --tubos (grafo do hidraulica-tubos.py planta): sem material/diâmetro por boca")
    simb = conexoes_simbolo(D, cx_cfg["camada_simbolos"], clip)
    lista_simb, vistos = [], []
    for c in simb:                                                            # H3b — meio de caminho, pelo símbolo
        nome = classificar(c, T, ang, cx_cfg.get("raio_no_pt", 4))
        xy = [round(v, 1) for v in c["c"]]
        if any(t == nome and math.dist(xy, q) <= 0.5 for t, q in vistos): continue    # mesma conexão desenhada 2 vezes
        vistos.append((nome, xy))
        lista_simb.append({"tipo": nome, "xy_pt": xy, "bocas": len(c["bocas"]) + c["vertical"],
                           "metodo": f"símbolo na camada {cx_cfg['camada_simbolos']}"})
    out["h3b_simbolo"] = dict(sorted(collections.Counter(x["tipo"] for x in lista_simb).items()))
    out["itens"] = lista_simb
    if T:
        topo = topologia(T, ang)
        tes_t = [x for x in topo if x["tipo"] == "tê"]
        tes_s = [c for c in simb if len(c["bocas"]) + c["vertical"] >= 3]
        r = cx_cfg.get("raio_conferencia_pt", 4)
        casa = lambda p, cs, k: any(math.dist(p, q[k]) <= r for q in cs)
        out["h3b_topologia"] = {"tê (grau − 2)": sum(x["n"] for x in tes_t), "nós de tê": len(tes_t),
                                "dobra": sum(1 for x in topo if x["tipo"] == "dobra"), "ponta": sum(1 for x in topo if x["tipo"] == "ponta")}
        out["conferencia_te"] = {"conferidos": sum(1 for x in tes_t if casa(x["xy_pt"], tes_s, "c")),
                                 "só na topologia": [x["xy_pt"] for x in tes_t if not casa(x["xy_pt"], tes_s, "c")],
                                 "só no símbolo": [[round(v, 1) for v in c["c"]] for c in tes_s if not casa(c["c"], tes_t, "xy_pt")]}
    return out


# ------------------------------------------------------------------ imagem de auditoria
def auditoria(page, itens, caminho, clip):
    from PIL import Image, ImageDraw
    M = page.rotation_matrix
    area = (clip * M) if clip is not None else None
    if area is None:
        rs = [pymupdf.Rect(x["xy_pt"][0] - 30, x["xy_pt"][1] - 30, x["xy_pt"][0] + 30, x["xy_pt"][1] + 30) * M for x in itens]
        area = uniao(*rs) if rs else page.rect
    dpi = 150; s = dpi / 72
    pix = page.get_pixmap(dpi=dpi, clip=area)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    im = Image.blend(im, Image.new("RGB", im.size, "white"), 0.5); dr = ImageDraw.Draw(im)
    cores = {}
    pal = [(220, 0, 0), (0, 140, 0), (0, 0, 220), (200, 0, 200), (230, 120, 0), (0, 150, 150), (120, 60, 0), (90, 90, 90)]
    for x in itens:
        c = cores.setdefault(x["tipo"], pal[len(cores) % len(pal)])
        p = pymupdf.Point(*x["xy_pt"]) * M; X, Y = (p.x - area.x0) * s, (p.y - area.y0) * s
        dr.ellipse([X - 6, Y - 6, X + 6, Y + 6], outline=c, width=2)
        dr.text((X + 7, Y - 6), x.get("codigo") or x["tipo"][:14], fill=c)
    y = 5
    for t, c in cores.items(): dr.text((5, y), t, fill=c); y += 12
    im.save(caminho)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pdf"); ap.add_argument("config"); ap.add_argument("saida")
    ap.add_argument("--lista"); ap.add_argument("--imagem"); ap.add_argument("--conexoes", action="store_true")
    ap.add_argument("--prancha", help="código da prancha na lista com várias (ex.: PJA-HID-PE-004)")
    ap.add_argument("--tubos", help="H3: grafo do H1 (hidraulica-tubos.py planta --saida T.json): material e diâmetro por boca")
    ap.add_argument("--legenda-pdf", help="legenda em outra prancha (ex.: Obra P2 0001); senão, na própria")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config))
    page = pymupdf.open(a.pdf)[cfg.get("pagina", 0)]
    D = desenhos(page)
    clip = pymupdf.Rect(*cfg["clip"]) if cfg.get("clip") else None
    avisos, itens, excluir = [], [], []
    if cfg.get("legenda"):
        lpage = pymupdf.open(a.legenda_pdf)[0] if a.legenda_pdf else page
        mods, caixa = modelos_legenda(lpage, desenhos(lpage) if a.legenda_pdf else D, cfg["legenda"], avisos)
        if caixa is not None and not a.legenda_pdf: excluir.append(pymupdf.Rect(caixa.x0 - 2, caixa.y0 - 2, caixa.x1 + 2, caixa.y1 + 2))
        faltam = sorted(set(cfg["legenda"]["tipos"].values()) - {m["tipo"] for m in mods})
        reserva = cfg["legenda"].get("reserva")       # biblioteca do projetista: legenda de outra prancha do mesmo projeto
        if faltam and reserva and not a.legenda_pdf:
            cands = sorted(glob.glob(os.path.join(os.path.dirname(os.path.realpath(a.pdf)), reserva + "*.pdf")))
            if cands:
                rp = pymupdf.open(cands[-1])[0]; av2 = []
                extra = [m for m in modelos_legenda(rp, desenhos(rp), cfg["legenda"], av2)[0] if m["tipo"] in faltam]
                mods += extra
                avisos.append(f"modelo vindo de outra prancha do mesmo projetista: {[m['tipo'] for m in extra]} ← "
                              f"{os.path.basename(cands[-1])}")
            else: avisos.append(f"reserva de legenda '{reserva}' não achada na pasta da prancha")
        itens += casar_legenda(D, mods, cfg["legenda"], clip, excluir, avisos)
    if cfg.get("pecas"): itens = pecas(page, D, cfg, clip, avisos) + itens
    itens += blocos_camada(D, cfg, clip, excluir)
    conf = [x for x in itens if x.get("conferencia")]; itens = [x for x in itens if not x.get("conferencia")]
    contagem = dict(collections.Counter(x["tipo"] for x in itens))
    out = {"pdf": a.pdf, "config": a.config, "contagem": contagem, "itens": itens, "avisos": avisos}
    if conf:            # vistas de conferência (mesmas peças desenhadas de novo): só comparadas, nunca somadas
        out["conferencia_vistas"] = {"contagem": dict(collections.Counter(x["tipo"] for x in conf)), "itens": conf}
    lista = ler_lista(a.lista, a.prancha) if a.lista else None
    if lista and cfg.get("lista"): out["placar"] = placar(contagem, lista, cfg["lista"])
    if a.conexoes and cfg.get("conexoes"):
        out["conexoes"] = cx = conexoes(D, cfg, clip, itens, a.tubos, avisos)
        if lista and cfg["conexoes"].get("lista"):
            cx["placar"] = placar({**cx["h3b_simbolo"], **cx.get("h3a_kit", {}).get("contagem", {})}, lista, cfg["conexoes"]["lista"])
    json.dump(out, open(a.saida, "w"), ensure_ascii=False, indent=1)
    if a.imagem:
        auditoria(page, itens, a.imagem, clip)
        if "conexoes" in out:
            auditoria(page, out["conexoes"]["itens"], re.sub(r"(\.png)?$", "_conexoes.png", a.imagem, count=1), clip)
    print("contagem:", dict(sorted(contagem.items())))
    if conf: print("conferência (outras vistas, não somadas):", dict(sorted(out["conferencia_vistas"]["contagem"].items())))
    for p in out.get("placar", []):
        print(f"  {p['tipo']:22s} motor {p['motor']:>5} | lista {p['lista']:>6g} | {'OK' if p['dif'] == 0 else p['dif']}")
    if "conexoes" in out:
        cx = out["conexoes"]
        if "h3a_kit" in cx: print("H3a kit de ponta:", cx["h3a_kit"]["contagem"], "| coletores:", cx["h3a_kit"]["coletores_hidrometros"])
        print("H3b pelo símbolo:", cx["h3b_simbolo"])
        if "h3b_topologia" in cx: print("H3b topologia (grafo do H1):", cx["h3b_topologia"], "| tês conferidos:",
                                        cx["conferencia_te"]["conferidos"], "| só topologia:", len(cx["conferencia_te"]["só na topologia"]),
                                        "| só símbolo:", len(cx["conferencia_te"]["só no símbolo"]))
        for p in cx.get("placar", []):
            v = cx.get("h3a_kit", {}).get("origem", {}).get(p["tipo"])
            origem_aqui = bool(a.prancha and cx["h3a_kit"].get("fonte_prancha") and cx["h3a_kit"]["fonte_prancha"] in a.prancha)
            tag = "" if v is None else (f" [H3a, {v['fonte']}]" if v["validavel"] and "instalador" in (v.get("fonte") or "") else
                                        " [H3a, desenho]" if v["validavel"] else
                                        " [H3a, kit lido desta lista: não valida]" if origem_aqui else " [H3a, kit da 004: conferência independente]")
            print(f"  {p['tipo']:44s} motor {p['motor']:>5} | lista {p['lista']:>6g} | {'OK' if p['dif'] == 0 else p['dif']}{tag}")
    for x in avisos: print("  AVISO", x)


if __name__ == "__main__":
    main()
