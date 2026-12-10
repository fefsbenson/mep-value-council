"""C4 — Reconhecimento do tipo de cada ponto pela LEGENDA da própria prancha (casamento vetorial de blocos).

Cada símbolo é um BLOCO de CAD: a instância na planta tem os mesmos traços da legenda, só girada/espelhada/ampliada.
1. Legenda: grupos de traços coloridos que se tocam = um modelo; cada traço vira um descritor invariante
   (cor, preenchido, contagem de itens por tipo, proporção, comprimento/tamanho). Mosaico numerado para o agente
   rotular UMA vez por projetista (`legenda.yaml`: L27: {tipo: tomada_baixa_127, altura: 0.25}).
2. Planta: para cada traço compatível com a ÂNCORA do modelo (maior traço), escala k = tamanho/tamanho_âncora;
   os demais traços do modelo têm de existir com o mesmo descritor, tamanho ≈ k·s e distância ao centro ≈ k·d.
   Escore = comprimento casado / comprimento do modelo (letras dentro de símbolos gráficos são opcionais).
3. Conflito na mesma âncora: vence o maior escore; empate (os dois completos) → o modelo mais completo (ex.: tomada
   média = baixa + haste só vence se a haste existir).
4. Por nó do grafo: símbolos dentro da caixa do nó (+ margem), com tipo/altura do `legenda.yaml`.

Uso: python levantamento-simbolos.py PRANCHA.pdf GRAFO.json VISTA SAIDA.json --legenda-clip x0 y0 x1 y1
       [--legenda legenda.yaml] [--mosaico legenda.png] [--limiar 0.85]
"""
import argparse, json, math, collections
import sys, pathlib
import pymupdf, yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from simbolos_assinatura import classe, raster, f1, variantes, assinatura, compara, uniao, contorno_retangular  # noqa: E402

ap = argparse.ArgumentParser()
for x in ("pdf", "grafo", "vista", "saida"): ap.add_argument(x)
ap.add_argument("--legenda-clip", nargs=4, type=float, required=True)
ap.add_argument("--legenda"); ap.add_argument("--mosaico")
ap.add_argument("--limiar", type=float, default=0.80)
ap.add_argument("--margem-m", type=float, default=0.10)
ap.add_argument("--debug-xy", nargs=2, type=float)
ap.add_argument("--rascunho", help="YAML com tipo/altura propostos por nó (o agente confere)")
a = ap.parse_args()
page = pymupdf.open(a.pdf)[0]
G = json.load(open(a.grafo))[a.vista]; mpt = G["m_por_pt"]


def toca(r, R): return r.x0 <= R.x1 and r.x1 >= R.x0 and r.y0 <= R.y1 and r.y1 >= R.y0


def descr(g):
    """Descritor invariante a rotação de 90°, espelho e escala."""
    r = g["rect"]; cnt = collections.Counter(it[0] for it in g["items"])
    L = 0.0
    for it in g["items"]:
        if it[0] == "l": L += math.dist((it[1].x, it[1].y), (it[2].x, it[2].y))
        elif it[0] == "c": L += math.dist((it[1].x, it[1].y), (it[4].x, it[4].y)) * 1.05
        elif it[0] == "re": L += 2 * (it[1].width + it[1].height)
        elif it[0] == "qu": q = it[1]; L += 2 * (math.dist((q.ul.x, q.ul.y), (q.ur.x, q.ur.y)) + math.dist((q.ur.x, q.ur.y), (q.lr.x, q.lr.y)))
    w, h = r.width, r.height; tam = max(w, h, 0.05)
    so_linhas = set(cnt) == {"l"}
    return {"cor": classe(g.get("fill")) or classe(g.get("color")), "cheio": bool(classe(g.get("fill"))),
            "tipos": tuple(sorted(cnt.items())), "asp": min(w, h) / tam, "Lr": L / tam if L else 0, "tam": tam,
            "L": max(L, tam), "c": ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2), "rect": pymupdf.Rect(r),
            "texto": so_linhas and cnt["l"] >= 3 and tam < 9 and not classe(g.get("fill"))}


def compat_forma(p, q):
    """Bloco esticado: mesma cor, preenchimento e tipos de item; proporção livre."""
    return p["cor"] == q["cor"] and p["cheio"] == q["cheio"] and (p["tipos"] == q["tipos"] or (p["texto"] and q["texto"]))


def compat(p, q, k=None, tol=0.12):
    if p["cor"] != q["cor"] or p["cheio"] != q["cheio"]: return False
    if p["tipos"] != q["tipos"] and not (p["texto"] and q["texto"]): return False
    if abs(p["asp"] - q["asp"]) > 0.12 + 0.1 * (p["asp"] < 0.15): return False
    if p["Lr"] and q["Lr"] and abs(p["Lr"] - q["Lr"]) / p["Lr"] > 0.15: return False
    if k is not None and abs(q["tam"] / (p["tam"] * k) - 1) > tol: return False
    return True


todas = page.get_drawings()
todos = [g for g in todas if classe(g.get("fill")) or classe(g.get("color"))]

# ------------------------------------------------------------------ 1. modelos da legenda
LR = pymupdf.Rect(*a.legenda_clip)
grupos = []
for g in (g for g in todos if toca(g["rect"], LR)):
    rr = pymupdf.Rect(g["rect"]); rr = pymupdf.Rect(rr.x0 - 1.5, rr.y0 - 1.5, rr.x1 + 1.5, rr.y1 + 1.5)
    hit = [x for x in grupos if x["r"].intersects(rr)]
    ds = [g]
    for x in hit: rr |= x["r"]; ds += x["d"]; grupos.remove(x)
    grupos.append({"r": rr, "d": ds})
grupos.sort(key=lambda x: (round(x["r"].x0 / 150), x["r"].y0))
modelos = []
for i, gr in enumerate(grupos):
    ps = [descr(g) for g in gr["d"]]
    # modelo "só letras" (interruptor S + índices): sem curva/retângulo/preenchimento e com uma letra longa (S)
    nseg = lambda p: sum(c for t_, c in p["tipos"])
    so_texto = all(set(t_ for t_, _ in p["tipos"]) == {"l"} and not p["cheio"] for p in ps) and max(nseg(p) for p in ps) >= 12
    for p in ps: p["opcional"] = p["texto"] and not so_texto
    obrig = [p for p in ps if not p["opcional"]]
    anc = max(obrig, key=(lambda p: (nseg(p), p["tam"])) if so_texto else (lambda p: (p["tam"], p["L"])))
    modelos.append({"id": f"L{i:02d}", "rect": [round(v, 1) for v in gr["r"]], "tracos": ps, "ancora": anc,
                    "peso": sum(p["L"] for p in obrig), "so_texto": so_texto})

rot = yaml.safe_load(open(a.legenda)) if a.legenda else {}
rot = rot or {}
if a.mosaico:
    from PIL import Image, ImageDraw
    tiles = []
    for md in modelos:
        x0, y0, x1, y1 = md["rect"]
        rr_ = pymupdf.Rect(x0 - 3, y0 - 4, x0 + 190, y1 + 4) * page.rotation_matrix; rr_.normalize()
        pix = page.get_pixmap(dpi=150, clip=rr_)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        t = Image.new("RGB", (im.width + 46, max(im.height, 20)), "white"); t.paste(im, (46, 0))
        ImageDraw.Draw(t).text((2, 3), md["id"], fill=(220, 0, 0)); tiles.append(t)
    W_ = max(t.width for t in tiles); cols = 3
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    M = Image.new("RGB", (W_ * cols, sum(max(t.height for t in r) + 4 for r in rows)), "white"); y = 0
    for r in rows:
        for j, t in enumerate(r): M.paste(t, (j * W_, y))
        y += max(t.height for t in r) + 4
    M.save(a.mosaico)

# ------------------------------------------------------------------ 2. casamento na planta
clip = pymupdf.Rect(*G["clip"])
plan = [descr(g) for g in todos if toca(g["rect"], clip) and not toca(g["rect"], LR)]
idx = collections.defaultdict(list)            # índice espacial grosso
for j, q in enumerate(plan): idx[(int(q["c"][0] // 40), int(q["c"][1] // 40))].append(j)
def vizinhos(c, raio):
    out = []
    for i in range(int((c[0] - raio) // 40), int((c[0] + raio) // 40) + 1):
        for k in range(int((c[1] - raio) // 40), int((c[1] + raio) // 40) + 1): out += idx.get((i, k), [])
    return out

import numpy as np, cv2
desenhos_planta = [g for g in todos if toca(g["rect"], clip) and not toca(g["rect"], LR)]
for md in modelos:
    gr = grupos[int(md["id"][1:])]["d"]
    A_ = md["ancora"]; meia = max(abs(c) for r in [md["rect"]] for c in (r[2] - A_["c"][0], A_["c"][0] - r[0], r[3] - A_["c"][1], A_["c"][1] - r[1])) + 1
    md["mask"] = raster(gr, A_["c"], meia, 1.0); md["meia"] = meia
    md["mask_sem_texto"] = raster([g for g, p in zip(gr, md["tracos"]) if not p["opcional"]], A_["c"], meia, 1.0)
    if md["so_texto"]:   # interruptores (S + índices): casa só a letra-âncora "S"; o subtipo não é garantido
        ga = gr[md["tracos"].index(A_)]
        md["meia"] = max(A_["rect"].width, A_["rect"].height) / 2 + 1
        md["mask"] = raster([ga], A_["c"], md["meia"], 1.0)
    # bloco retangular (QD): o âncora cobre o bloco inteiro e o contorno é um retângulo → aceita proporção diferente
    # (bloco esticado no CAD), com a conferência por imagem reescalada nos 2 eixos. Sem círculo/retângulo interno.
    r0 = uniao(*(g["rect"] for g in gr)); folga = 0.5 + 0.03 * max(r0.width, r0.height)
    md["esticavel"] = (not md["so_texto"] and min(r0.width, r0.height) >= 1
                       and all(abs(u - v) <= folga for u, v in zip(A_["rect"], r0)) and contorno_retangular(gr, r0)
                       and not any(p is not A_ and not p["opcional"] and any(t_ in ("c", "qu", "re") for t_, _ in p["tipos"])
                                   for p in md["tracos"]))

deteccoes = []
for md in modelos:
    A_ = md["ancora"]; T = md["mask_sem_texto"] if not md["so_texto"] else md["mask"]
    var_T = variantes(T)
    for j, q in enumerate(plan):
        esticado = None
        if compat(A_, q): k = kx = ky = q["tam"] / A_["tam"]
        elif md["esticavel"] and compat_forma(A_, q):
            wa, ha = A_["rect"].width, A_["rect"].height
            if (q["rect"].width >= q["rect"].height) != (wa >= ha): wa, ha = ha, wa
            kx, ky = q["rect"].width / max(wa, 0.05), q["rect"].height / max(ha, 0.05); k = max(kx, ky)
            if min(kx, ky) < 0.6 or k / min(kx, ky) > 4: continue      # esticar, não encolher a caixa
            esticado = (kx, ky)
        else: continue
        if not 0.4 <= k <= 3.5: continue
        # componentes geométricos obrigatórios (círculos/retângulos) têm de existir: mesma forma, escala e distância
        falta = False
        for p in md["tracos"]:
            if p is A_ or p["opcional"] or not any(t_ in ("c", "qu", "re") for t_, _ in p["tipos"]): continue
            d = math.dist(p["c"], A_["c"]) * k; tol = 0.18 * A_["tam"] * k + 0.8
            if not any(compat(p, plan[jj], k, tol=0.15) and abs(math.dist(plan[jj]["c"], q["c"]) - d) <= tol
                       for jj in vizinhos(q["c"], d + tol + p["tam"] * k) if jj != j):
                falta = True; break
        if falta: continue
        R = pymupdf.Rect(q["c"][0] - md["meia"] * kx, q["c"][1] - md["meia"] * ky, q["c"][0] + md["meia"] * kx, q["c"][1] + md["meia"] * ky)
        perto = [g for g in desenhos_planta if toca(g["rect"], R)]
        if md["so_texto"]: perto = [desenhos_planta[j]]          # plan[j] é o descritor de desenhos_planta[j]
        Wm = raster(perto, q["c"], md["meia"], esticado or k, cor=A_["cor"] if not md["so_texto"] else None)
        esc = max(f1(t, Wm) for t in var_T)
        if a.debug_xy and math.dist(q["c"], a.debug_xy) < 12:
            print("DBG", md["id"], round(k, 2), round(esc, 3), "Tpix", int(T.sum()), "Wpix", int(Wm.sum()), "q", [round(v, 1) for v in q["rect"]], q["tipos"], "n_perto", len(perto), [round(v, 1) for v in perto[0]["rect"]])
            if md["id"] in ("L27", "L05"):
                cv2.imwrite(f"{__import__('os').environ.get('MVC_DEBUG_DIR', '/tmp')}/dbg_{md['id']}_T.png", T.astype(np.uint8) * 255)
                cv2.imwrite(f"{__import__('os').environ.get('MVC_DEBUG_DIR', '/tmp')}/dbg_{md['id']}_W.png", Wm.astype(np.uint8) * 255)
        if esc >= a.limiar:
            deteccoes.append({"legenda": md["id"], "escore": round(float(esc), 3), "escala": round(k, 2), "ancora": j,
                              "xy_pt": [round(q["c"][0], 1), round(q["c"][1], 1)], "area": int(T.sum())})
            if esticado: deteccoes[-1]["esticado"] = [round(kx, 2), round(ky, 2)]
# letras (interruptores): a fonte tem um tamanho só na prancha — fica a escala dominante (±15 %)
import statistics
ks = [d["escala"] for d in deteccoes if
      next(m for m in modelos if m["id"] == d["legenda"])["so_texto"] and d["escore"] >= 0.98]
if ks:
    kdom = statistics.median(ks)
    deteccoes = [d for d in deteccoes if not next(m for m in modelos if m["id"] == d["legenda"])["so_texto"]
                 or abs(d["escala"] / kdom - 1) <= 0.15]
# conflito na mesma âncora (ou âncoras muito próximas): maior escore; empate (≤ 0,03) → modelo mais completo
deteccoes.sort(key=lambda d: (-d["escore"], -d["area"]))
finais = []
for d in deteccoes:
    rivais = [f for f in finais if math.dist(f["xy_pt"], d["xy_pt"]) < 0.6 * plan[d["ancora"]]["tam"]]
    if not rivais: finais.append(d); continue
    r0 = rivais[0]
    if ("esticado" in d) != ("esticado" in r0):                    # bloco esticado só preenche onde nada casou inteiro
        if "esticado" in r0: finais[finais.index(r0)] = d
        continue
    if abs(r0["escore"] - d["escore"]) <= 0.03 and d["area"] > r0["area"]: finais[finais.index(r0)] = d

# ------------------------------------------------------------------ 3. por nó
res_nos = {}
for n in G["nos"]:
    b = n["bbox_pt"]; mg = a.margem_m / mpt
    R = pymupdf.Rect(b[0] - mg, b[1] - mg, b[2] + mg, b[3] + mg)
    xs = []
    for d in finais:
        if R.contains(pymupdf.Point(*d["xy_pt"])):
            x = {k: d[k] for k in ("legenda", "escore", "escala", "xy_pt")}
            x.update(rot.get(d["legenda"]) or {}); xs.append(x)
    res_nos[n["id"]] = xs

# ------------------------------------------------------------------ 4. símbolos fora da legenda (dor 5)
# Nó sem símbolo de ponto (quadro/luz/interruptor/tomada) → assinatura do que está desenhado nele (traços inteiros na
# caixa do nó + código SHX encostado). Casa com os modelos X01… do legenda.yaml (rotulados UMA vez pelo mosaico
# `levantamento-sem-legenda.py`); o que não casa vai para `sem_legenda` na saída. Nó com símbolo da legenda sem família
# de ponto (sistemas, caixa) e sem código ao lado é símbolo conhecido: fica de fora.
PONTO = ("quadro", "luz", "luminaria", "arandela", "interruptor", "tomada")
modelos_x = {k: v for k, v in rot.items() if str(k).startswith("X") and isinstance(v, dict) and v.get("assinatura")}
todas_planta = [g for g in todas if toca(g["rect"], clip) and not toca(g["rect"], LR)]
sem_legenda = []
for n in G["nos"]:
    xs = res_nos[n["id"]]
    if any(str(x.get("tipo", "")).startswith(PONTO) for x in xs): continue
    sig = assinatura(n["bbox_pt"], desenhos_planta, todas_planta)
    if not sig or (any(x.get("tipo") for x in xs) and not sig["texto"]): continue
    esc, mx = max(((compara(m["assinatura"], sig), k) for k, m in modelos_x.items()), default=(0.0, None))
    if esc >= a.limiar:
        x = {"legenda": mx, "escore": round(esc, 3), "escala": round(sig["tam"] / modelos_x[mx]["assinatura"]["tam"], 2),
             "xy_pt": [round((sig["rect"][0] + sig["rect"][2]) / 2, 1), round((sig["rect"][1] + sig["rect"][3]) / 2, 1)]}
        x.update({k: v for k, v in modelos_x[mx].items() if k not in ("assinatura", "exemplos", "achado_na_legenda")}); xs.append(x)
    else:
        sem_legenda.append({"no": n["id"], "tipos_achados": sorted({x["tipo"] for x in xs if x.get("tipo")}),
                            "melhor_x": [mx, round(esc, 3)] if mx else None, "assinatura": sig})
if a.rascunho:
    PRI = ["quadro", "luz", "arandela", "interruptor", "tomada", "cigarra", "caixa"]
    out = {}
    for nid, xs in res_nos.items():
        xs = [x for x in xs if x.get("tipo")]
        if not xs: continue
        tipos = sorted({x["tipo"] for x in xs}, key=lambda t: next((i for i, p_ in enumerate(PRI) if t.startswith(p_)), 99))
        alt = {x["tipo"]: x.get("altura") for x in xs}
        prin = tipos[0]
        fam = "qd" if prin.startswith("quadro") else "luz" if prin.startswith(("luz", "luminaria")) else \
              "interruptor" if prin.startswith("interruptor") else "tomada" if prin.startswith("tomada") else prin
        out[nid] = {"tipo": fam, "simbolos": tipos}
        if fam not in ("qd", "luz"): out[nid]["altura"] = alt[prin]
        outras = {t: alt[t] for t in tipos[1:] if alt.get(t) is not None and alt[t] != alt[prin]}
        if outras: out[nid]["alturas_dos_outros_simbolos"] = outras
    yaml.safe_dump(out, open(a.rascunho, "w"), allow_unicode=True, sort_keys=True)

json.dump({a.vista: {"modelos": [{"id": m["id"], "rect": m["rect"], "n_tracos": len(m["tracos"])} for m in modelos],
                     "deteccoes": [{k: v for k, v in d.items() if k not in ("tracos", "ancora")} for d in finais],
                     "nos": res_nos, "pdf": a.pdf, "sem_legenda": sem_legenda}}, open(a.saida, "w"), ensure_ascii=False, indent=1)
print(f"modelos {len(modelos)} (+{len(modelos_x)} X) | detecções na planta {len(finais)} | nós {len(res_nos)} | "
      f"sem legenda {len(sem_legenda)}: {[x['no'] for x in sem_legenda]}")
for nid, xs in res_nos.items():
    print(" ", nid, [(x["legenda"], x.get("tipo", ""), x["escore"], x["escala"]) for x in xs])
