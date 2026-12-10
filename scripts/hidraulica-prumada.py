"""Prumadas de hidráulica (H5) — colunas verticais entre pavimentos, em metros por sistema × diâmetro × torre.

Princípio (wf-levantamento): o agente LÊ, o motor CALCULA. A lista do projetista entra só no bloco `comparacao_lista`
(referência, nunca fonte); nenhum número de coluna sai de "lista − planta".

Dois modos (chave `modo` do CONFIG):

  planta  — projeto SEM esquema vertical (Obra A/AltoQi). As colunas são os rótulos "AF-1 / ø50" das plantas de cada
            pavimento. Uma coluna vai do pavimento mais baixo ao mais alto em que o rótulo aparece; as cotas vêm do
            `modelo_vertical.niveis` do building.yaml (FATO com fonte) e a altura de cada PONTA (onde a coluna começa
            ou termina dentro do pavimento extremo) vem de `pontas` do CONFIG, cada uma com natureza (FATO/ESTIMATIVA)
            e fonte. Vertical = (cota_topo + h_topo) − (cota_base + h_base), repartida por pavimento.
  esquema — projeto COM esquema vertical (Obra P2: EVA/EVI/EVE). Lê no PDF: níveis (nome "14º PAV." + cota "40,32" +
            linha de nível), colunas (linhas verticais das camadas do sistema, agrupadas por x e emendadas nas conexões),
            diâmetro/material e identificação ("ES.02  PVC Ø100", "CPVC Ø89", "AF.01") pelo texto junto da coluna.
            A cota de cada ponta sai da interpolação entre as linhas de nível (vale com corte/"break" no desenho, porque
            a cota é a do TEXTO, não a da escala). Coluna = trecho que atravessa ≥ 1 linha de nível; vertical dentro do
            pavimento (descida de hidrômetro, ramal) fica fora e é listada à parte. Multiplicador "VÁLIDO PARA" lido
            pelo agente (CONFIG `representa`); a ferramenta lista os textos "VÁLIDO PARA" para conferência.
            Conferência: rótulos de coluna das plantas (`plantas_conferencia`) × colunas do esquema.

Uso:
  python hidraulica-prumada.py CONFIG.yaml SAIDA_DIR
Saída: SAIDA_DIR/prumada_hid_<projeto>.json (colunas com fonte de cada número, totais por torre × sistema × material ×
       diâmetro, total do projeto, comparação/conferência e avisos) e o resumo no terminal.
CONFIG: ver os exemplos em data/projects/obra-a/findings/hidraulica-motor/prumada/config-prumada.yaml (planta) e
        data/projects/construtora-i-obra-p/findings/obrap2-hidraulica-motor/prumada/config-prumada.yaml (esquema).
"""
import argparse, collections, glob, json, math, os, re
import pymupdf, yaml

ap = argparse.ArgumentParser()
ap.add_argument("config"); ap.add_argument("saida")
a = ap.parse_args()
C = yaml.safe_load(open(a.config)); BASE = os.path.dirname(os.path.abspath(a.config))
PROJ = C["projeto"]; AVISOS = []
DIA_RE = re.compile(r"(?:^|\s)(CPVC|PVCR|PVC|PEAD|PEX|PPR|AºCº|FoFo)?\s*[øØ∅]\s*(\d{2,3})(?![\dx.,])", re.I)


def pdf_de(pasta, padrao):
    achou = sorted(glob.glob(os.path.join(pasta, padrao)))
    if not achou: raise SystemExit(f"PDF não achado: {padrao} em {pasta}")
    return achou[-1]                                             # última revisão pelo nome (_R03 > _R02)


def textos(page):
    """Linhas de texto em coordenadas de tela (página girada aplicada): (texto, cx, cy, vertical_na_tela)."""
    M = page.rotation_matrix; R0 = pymupdf.Matrix(M.a, M.b, M.c, M.d, 0, 0); out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = " ".join(s["text"] for s in ln["spans"]).strip()
            if not t: continue
            r = pymupdf.Rect(ln["bbox"]) * M; r.normalize(); d = pymupdf.Point(ln["dir"]) * R0
            out.append((t, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, abs(d.y) > abs(d.x)))
    return out


def soma(dic, chave, v):
    dic[chave] = round(dic.get(chave, 0) + v, 3)


# ===================================================================================================== modo planta
def modo_planta():
    B = yaml.safe_load(open(os.path.join(BASE, C["building"])))
    NIV = B["modelo_vertical"]["niveis"]; ORD = [str(n["pav"]) for n in NIV]; COTA = {str(n["pav"]): n["cota_m"] for n in NIV}
    fonte_niveis = B["modelo_vertical"].get("fonte_niveis", "building.yaml")
    ID = re.compile(C["rotulo_coluna"]); DI = re.compile(C["rotulo_diametro"])
    PP = {k: [str(p) for p in v] for k, v in C["planta_pavimentos"].items()}
    SIS = C["sistemas"]; PONTAS = C.get("pontas", [])

    def regra_ponta(sis, lado, pav):
        for r in PONTAS:
            if r["sistema"] == sis and r["lado"] == lado and str(r["pavimento"]) == pav: return r
        AVISOS.append(f"{sis} ponta {lado} em {pav}: sem regra no CONFIG → 0,00 m (piso do pavimento), ESTIMATIVA")
        return {"h_m": 0.0, "natureza": "ESTIMATIVA", "fonte": "sem regra: piso do pavimento"}

    def rotulos(pdf):
        """{(sistema, nº): {diâmetros}} + posição do rótulo, lidos do texto real da planta."""
        T = textos(pymupdf.open(pdf)[0]); out = {}
        for t, x, y, _ in T:
            m = ID.match(t)
            if not m: continue
            d = [(math.dist((x, y), (x2, y2)), DI.match(t2).group(1)) for t2, x2, y2, _ in T
                 if DI.match(t2) and 0 < y2 - y < 25 and abs(x2 - x) < 12]
            k = (m.group(1), int(m.group(2)))
            out.setdefault(k, {"diametros": set(), "xy": []})
            if d: out[k]["diametros"].add(int(min(d)[1]))
            out[k]["xy"].append([round(x, 1), round(y, 1)])
        return out

    LISTA = {}
    if C.get("lista_json"):
        for pr in json.load(open(os.path.join(BASE, C["lista_json"])))["pranchas"]:
            LISTA[pr["prancha"]] = pr
    res = {"modo": "planta", "niveis": [{"pav": p, "cota_m": COTA[p]} for p in ORD], "fonte_niveis": fonte_niveis,
           "torres": {}}
    for T, cfg in C["torres"].items():
        achados = collections.defaultdict(lambda: {"pavs": set(), "diametros": set(), "pranchas": []})
        for papel, cod in cfg["pranchas"].items():
            pdf = pdf_de(C["pdf_dir"], C["pdf_padrao"].format(cod=cod))
            for k, v in rotulos(pdf).items():
                if k[0] not in SIS: continue
                achados[k]["pavs"].update(PP[papel]); achados[k]["diametros"] |= v["diametros"]
                achados[k]["pranchas"].append({"codigo": cod, "papel": papel, "rotulo_xy_pt": v["xy"]})
        cols, tot, porpav, naoval = [], {}, collections.defaultdict(dict), collections.defaultdict(dict)
        for (sis, n), v in sorted(achados.items()):
            pavs = sorted(v["pavs"], key=ORD.index); pb, pt = pavs[0], pavs[-1]
            if len(v["diametros"]) != 1: AVISOS.append(f"Torre {T} {sis}-{n}: diâmetros {sorted(v['diametros'])} (esperado 1)")
            dia = max(v["diametros"]) if v["diametros"] else None
            rb, rt = regra_ponta(sis, "inferior", pb), regra_ponta(sis, "superior", pt)
            zb, zt = COTA[pb] + rb["h_m"], COTA[pt] + rt["h_m"]
            buraco = [p for p in ORD[ORD.index(pb):ORD.index(pt) + 1] if p not in v["pavs"]]
            if buraco: AVISOS.append(f"Torre {T} {sis}-{n}: rótulo ausente em {buraco} entre {pb} e {pt} (coluna suposta contínua)")
            pp = {}
            for i, p in enumerate(ORD):
                z0 = max(COTA[p], zb); z1 = min(COTA[ORD[i + 1]] if i + 1 < len(ORD) else 1e9, zt)
                if z1 > z0 + 1e-6: pp[p] = round(z1 - z0, 3)
            vm = round(zt - zb, 3)
            cols.append({"torre": T, "id": f"{sis}-{n}", "sistema": sis, "material": SIS[sis].get("material"),
                         "diametro_mm": dia, "de": {"pavimento": pb, **rb}, "ate": {"pavimento": pt, **rt},
                         "vertical_m": vm, "por_pavimento_m": pp, "pranchas": v["pranchas"],
                         "metodo": "cotas do modelo_vertical (FATO) + alturas das pontas (natureza na própria ponta)"})
            soma(tot, f"{sis}|{SIS[sis].get('material')}|{dia}", vm)
            for p, m in pp.items():
                soma(porpav[p], f"{sis}|{dia}", m)
                # parcela do pavimento que depende de ponta `validavel: false` (parâmetro que não pode ser conferido
                # pela lista sem circularidade) sai da validação contra a lista
                if (p == pb and rb.get("validavel") is False) or (p == pt and rt.get("validavel") is False):
                    soma(naoval[p], f"{sis}|{dia}", m)
        comp = {}
        for papel, cod in cfg["pranchas"].items():
            L = LISTA.get(C.get("lista_prancha", "{cod}").format(cod=cod))
            if not L: continue
            nrep = len(PP[papel])
            for sis, s in SIS.items():
                for t in L["tubos"]:
                    if t["sistema"] != s.get("lista_sistema") or not str(t["material"]).startswith(s.get("lista_material", "")): continue
                    d = int(t["diametro_mm"])
                    fis = sum(porpav[p].get(f"{sis}|{d}", 0) for p in PP[papel]) / nrep
                    nv = sum(naoval[p].get(f"{sis}|{d}", 0) for p in PP[papel]) / nrep
                    if not fis and d not in {c["diametro_mm"] for c in cols if c["sistema"] == sis}: continue
                    comp[f"{cod}|{sis}|{d}"] = {
                        "prancha": cod, "papel": papel, "sistema": sis, "diametro_mm": d, "lista_m": t["m"],
                        "coluna_fisica_m": round(fis, 3), "repeticoes_da_planta": nrep,
                        "coluna_fora_da_validacao_m": round(nv, 3),
                        "validavel": not nv,
                        "diagnostico_lista_alem_da_coluna_m": None if nv else round(t["m"] - fis, 3),
                        "obs": ("parcela de coluna com ponta `validavel: false` neste pavimento: comparação suspensa (evita "
                                "validar pela lista um parâmetro justificado por ela)") if nv else
                               ("lista do pavimento (média por repetição no tipo, R27.22) × trecho de coluna física. "
                                "`diagnostico_lista_alem_da_coluna_m` é DIAGNÓSTICO (o que a lista traz além da coluna: "
                                "horizontal, derivações, convenção do modelo): nunca entra em totais nem em consolidado")}
        res["torres"][T] = {"colunas": cols, "totais_m": tot, "por_pavimento_m": {p: porpav[p] for p in ORD if p in porpav},
                            "fora_da_validacao_por_pavimento_m": {p: naoval[p] for p in ORD if p in naoval},
                            "comparacao_lista": comp}
    return res


# ==================================================================================================== modo esquema
LV_NOME = re.compile(r"^(TÉRREO|T[ÉE]RREO|SUBSOLO.*|\d+\s*º\s*PAV\.?|BARRILETE.*|COB\..*|COBERTURA.*|RESERVAT.*)$", re.I)
LV_COTA = re.compile(r"^-?\d{1,3},\d{1,2}$")
COL_ID = re.compile(r"\b([A-Z]{1,4})\.(\d{1,2}[A-Z]?)\b")


def niveis_esquema(page, T):
    """[(y_linha, cota, nome)] — cota do texto (FATO); y = linha horizontal longa logo abaixo do texto da cota."""
    M = page.rotation_matrix; H = collections.defaultdict(float); X = {}
    for g in page.get_drawings():
        for it in g["items"]:
            if it[0] != "l": continue
            p0, p1 = it[1] * M, it[2] * M
            if abs(p0.y - p1.y) < 0.3:
                k = round(p0.y, 1); H[k] += abs(p0.x - p1.x)
                x0, x1 = min(p0.x, p1.x), max(p0.x, p1.x); X[k] = (min(X.get(k, (x0, x1))[0], x0), max(X.get(k, (x0, x1))[1], x1))
    linhas = sorted(y for y, L in H.items() if L >= 120)
    nomes = [(t, x, y) for t, x, y, _ in T if LV_NOME.match(t)]
    out = {}
    for t, x, y, _ in T:
        if not LV_COTA.match(t): continue
        nm = [n for n in nomes if abs(n[2] - y) <= 22 and abs(n[1] - x) <= 160]
        if not nm: continue
        cota = float(t.replace(",", "."))
        cand = [yl for yl in linhas if y <= yl <= y + 30]
        yl = min(cand, key=lambda v: abs(v - (y + 15))) if cand else y + 15
        nome = min(nm, key=lambda n: abs(n[2] - y))[0]
        out.setdefault(cota, (yl, cota, nome, bool(cand), X.get(round(yl, 1), (None, None))))
    return sorted(out.values())


def y_para_cota(y, NV):
    """Interpolação por trechos entre linhas de nível (ordenadas por y); fora delas, extrapola o trecho vizinho."""
    if len(NV) < 2: raise SystemExit("esquema com menos de 2 níveis lidos")
    for (y0, c0, *_), (y1, c1, *_) in zip(NV, NV[1:]):
        if y <= y1 or (y1, c1) == (NV[-1][0], NV[-1][1]):
            if y < NV[0][0]: (y0, c0, *_), (y1, c1, *_) = NV[0], NV[1]
            return c0 + (y - y0) * (c1 - c0) / (y1 - y0)


def runs_verticais(page, camadas, tol_x, gap, modo="cadeia"):
    """{sistema: [run]} — linhas verticais das camadas agrupadas por x e emendadas nas conexões (gap ≤ gap).
    modo "cadeia": linhas a ≤ tol_x uma da outra viram o mesmo tubo (contorno + eixo; serve para coluna isolada e
    para desvio em zigue-zague, EVE). modo "sobreposicao": só junta linhas a ≤ tol_x que se SOBREPÕEM em altura
    (≥ 70 % da MAIOR: os dois contornos do mesmo tubo) — feixe denso de tubos paralelos (barrilete de hidrômetros do
    EVA) não vira um tubo só, e peça curta (registro, válvula) não emenda dois tubos vizinhos."""
    if modo == "sobreposicao": return runs_sobreposicao(page, camadas, tol_x, gap)
    M = page.rotation_matrix; V = collections.defaultdict(list)
    for g in page.get_drawings():
        s = camadas.get(g.get("layer") or "")
        if not s: continue
        for it in g["items"]:
            if it[0] != "l": continue
            p0, p1 = it[1] * M, it[2] * M
            if abs(p0.x - p1.x) < 0.3 and abs(p0.y - p1.y) > 0.8: V[s].append((p0.x, min(p0.y, p1.y), max(p0.y, p1.y)))
    out = {}
    for s, segs in V.items():
        segs.sort(); grupos = []
        for x, y0, y1 in segs:
            if grupos and x - grupos[-1]["x1"] <= tol_x: g = grupos[-1]; g["x1"] = x; g["segs"].append((y0, y1))
            else: grupos.append({"x0": x, "x1": x, "segs": [(y0, y1)]})
        rs = []
        for g in grupos:
            iv = sorted(g["segs"]); cur = None
            for y0, y1 in iv:
                if cur and y0 - cur[1] <= gap: cur[1] = max(cur[1], y1)
                else:
                    if cur: rs.append({"x": round((g["x0"] + g["x1"]) / 2, 1), "y0": cur[0], "y1": cur[1]})
                    cur = [y0, y1]
            if cur: rs.append({"x": round((g["x0"] + g["x1"]) / 2, 1), "y0": cur[0], "y1": cur[1]})
        out[s] = rs
    return out


def runs_sobreposicao(page, camadas, tol_x, gap):
    M = page.rotation_matrix; V = collections.defaultdict(lambda: collections.defaultdict(list))
    for g in page.get_drawings():
        s = camadas.get(g.get("layer") or "")
        if not s: continue
        for it in g["items"]:
            if it[0] != "l": continue
            p0, p1 = it[1] * M, it[2] * M
            if abs(p0.x - p1.x) < 0.3 and abs(p0.y - p1.y) > 0.8: V[s][round(p0.x * 2) / 2].append((min(p0.y, p1.y), max(p0.y, p1.y)))
    out = {}
    for s, porx in V.items():
        linhas = []                                               # [x, y0, y1] por x exato, emendado
        for x, iv in porx.items():
            cur = None
            for y0, y1 in sorted(iv):
                if cur and y0 - cur[2] <= gap: cur[2] = max(cur[2], y1)
                else:
                    if cur: linhas.append(cur)
                    cur = [x, y0, y1]
            if cur: linhas.append(cur)
        pai = list(range(len(linhas)))
        def raiz(i):
            while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
            return i
        ordem = sorted(range(len(linhas)), key=lambda i: linhas[i][0])
        for a_, i in enumerate(ordem):
            for j in ordem[a_ + 1:]:
                if linhas[j][0] - linhas[i][0] > tol_x: break
                ov = min(linhas[i][2], linhas[j][2]) - max(linhas[i][1], linhas[j][1])
                if ov >= 0.7 * max(linhas[i][2] - linhas[i][1], linhas[j][2] - linhas[j][1]): pai[raiz(j)] = raiz(i)
        grupos = collections.defaultdict(list)
        for i, l in enumerate(linhas): grupos[raiz(i)].append(l)
        rs = []
        for g in grupos.values():
            x = round(sum(l[0] for l in g) / len(g), 1); cur = None
            for _, y0, y1 in sorted(g, key=lambda l: l[1]):
                if cur and y0 - cur[1] <= gap: cur[1] = max(cur[1], y1)
                else:
                    if cur: rs.append({"x": x, "y0": cur[0], "y1": cur[1]})
                    cur = [y0, y1]
            if cur: rs.append({"x": x, "y0": cur[0], "y1": cur[1]})
        out[s] = rs
    return out


def horizontais(page, camadas):
    """[(y, x0, x1)] — traços horizontais das camadas do sistema (lidos uma vez por esquema)."""
    M = page.rotation_matrix; out = []
    for g in page.get_drawings():
        if (g.get("layer") or "") not in camadas: continue
        for it in g["items"]:
            if it[0] != "l": continue
            p0, p1 = it[1] * M, it[2] * M
            if abs(p0.y - p1.y) < 0.3 and abs(p0.x - p1.x) > 3: out.append((p0.y, min(p0.x, p1.x), max(p0.x, p1.x)))
    return out


def tes(HZ, run, tol=7.0):
    """y das derivações (traço horizontal que encosta na coluna) — onde o diâmetro pode mudar."""
    return sorted({round(y, 1) for y, x0, x1 in HZ if run["y0"] < y < run["y1"]
                   and min(abs(x0 - run["x"]), abs(x1 - run["x"])) <= tol})


def camadas_de(esq):
    """{camada do PDF: sistema} — de data/hidraulica-sistemas.yaml (frente hid-tubos, `sistemas: [AF, …]` no esquema)
    + `camadas_extra` (eixo -CEN etc.); `camadas` explícito no esquema continua aceito."""
    if "camadas" in esq: return dict(esq["camadas"])
    SY = yaml.safe_load(open(os.path.join(BASE, C["sistemas_yaml"])))["projetistas"][C["projetista"]]["sistemas"]
    out = {}
    for sis in esq["sistemas"]:
        for cam in (SY[sis].get("tubo") or {}).get("camadas", []): out[cam] = sis
    out.update(esq.get("camadas_extra") or {})
    return out


def modo_esquema():
    E = C["esquemas"]; REP = C.get("representa", {}) or {}
    cols, fora, valido, niveis_todos = [], [], [], {}
    for esq in E:
        pdf = pdf_de(C["pdf_dir"], esq["arquivo"]); pg = pymupdf.open(pdf)[0]; T = textos(pg)
        NV = niveis_esquema(pg, T)
        niveis_todos[esq["arquivo"]] = [{"nome": n, "cota_m": c, "y_pt": round(y, 1), "linha_achada": ok,
                                         "x_pt": [round(v, 1) if v is not None else None for v in xr]} for y, c, n, ok, xr in NV]
        if not all(n[3] for n in NV): AVISOS.append(f"{esq['arquivo']}: nível sem linha horizontal (usado texto + 15 pt)")
        ylin = [n[0] for n in NV]
        xs = sorted(n[4][1] for n in NV if n[4][1] is not None); x0s = sorted(n[4][0] for n in NV if n[4][0] is not None)
        faixa = esq.get("faixa_x_pt") or ([x0s[len(x0s) // 2] - 5, xs[len(xs) // 2] + 5] if xs else [-1e9, 1e9])
        camadas = camadas_de(esq)
        R = runs_verticais(pg, camadas, esq.get("tol_x_pt", 4.0), esq.get("gap_pt", 14.0), esq.get("agrupar", "cadeia"))
        fora_faixa = sum(1 for rs in R.values() for r in rs if not faixa[0] <= r["x"] <= faixa[1])
        R = {s_: [r for r in rs if faixa[0] <= r["x"] <= faixa[1]] for s_, rs in R.items()}
        if fora_faixa: AVISOS.append(f"{esq['arquivo']}: {fora_faixa} trechos verticais fora da faixa do esquema "
                                     f"x {faixa[0]:.0f}–{faixa[1]:.0f} pt (detalhes da folha) — ignorados")
        HZ = horizontais(pg, camadas)
        labs = []
        for t, x, y, vert in T:
            if "VÁLIDO" in t.upper(): valido.append({"esquema": esq["arquivo"], "texto": t, "xy_pt": [round(x, 1), round(y, 1)]})
            if not vert: continue                                 # rótulo de coluna corre AO LONGO dela; o do ramal é transversal
            m = DIA_RE.search(t); i = COL_ID.search(t)
            if m or i:
                labs.append({"t": t, "x": x, "y": y, "dia": int(m.group(2)) if m else None,
                             "mat": (m.group(1) or "").upper() if m else None, "id": f"{i.group(1)}.{i.group(2)}" if i else None})
        todos = [(s, r) for s, rs in R.items() for r in rs]
        local = lambda r: not any(r["y0"] + 2 < y < r["y1"] - 2 for y in ylin)
        for L in labs:                                            # rótulo → coluna mais próxima em x cujo y o contém;
            c = [(abs(r["x"] - L["x"]), k) for k, (s, r) in enumerate(todos) if r["y0"] - 6 <= L["y"] <= r["y1"] + 6]
            c = [z for z in c if z[0] <= esq.get("dx_rotulo_pt", 30)]
            # trecho local (descida de hidrômetro, ramal) a ≤ 8 pt que contém o rótulo tem prioridade sobre a coluna
            loc = [z for z in c if z[0] <= 8 and local(todos[z[1]][1]) and todos[z[1]][1]["y0"] <= L["y"] <= todos[z[1]][1]["y1"]]
            if loc or c: todos[min(loc or c)[1]][1].setdefault("rot", []).append(L)
        for s, r in todos:
            cruza = [y for y in ylin if r["y0"] + 2 < y < r["y1"] - 2]
            z_top, z_bot = y_para_cota(r["y0"], NV), y_para_cota(r["y1"], NV)
            rot = sorted(r.get("rot", []), key=lambda L: L["y"])
            ids = collections.Counter(L["id"] for L in rot if L["id"])
            if not cruza or (len(cruza) < 2 and not ids):           # sem nível, ou ramal sem nome que só fura uma laje
                if rot and any(L["dia"] for L in rot):
                    fora.append({"esquema": esq["arquivo"], "sistema": s, "x_pt": r["x"], "de_m": round(z_bot, 2),
                                 "ate_m": round(z_top, 2), "comprimento_m": round(z_top - z_bot, 3),
                                 "rotulos": sorted({L["t"] for L in rot})})
                continue
            # partição por diâmetro: fronteira na derivação (tê) entre dois rótulos de diâmetros diferentes. Rótulo de
            # tubo IRMÃO (mesmo prefixo, outro número: "EG.1A" junto do "EG.01") é de outro tubo e fica de fora;
            # prefixo diferente (V.02 → VP.02, ES → VP) é continuação da mesma coluna e conta.
            cid0 = ids.most_common(1)[0][0] if ids else None
            irmao = lambda L: cid0 and L["id"] and L["id"] != cid0 and L["id"].split(".")[0] == cid0.split(".")[0]
            dl = [L for L in rot if L["dia"] and not irmao(L)]
            cortes, metodo = [r["y0"]], []
            for L0, L1 in zip(dl, dl[1:]):
                if (L0["dia"], L0["mat"]) == (L1["dia"], L1["mat"]): continue
                tt = [y for y in tes(HZ, r) if L0["y"] < y < L1["y"]]
                if len(tt) == 1: cortes.append(tt[0]); metodo.append("tê entre rótulos")
                else:
                    meio = (L0["y"] + L1["y"]) / 2
                    cortes.append(min(tt, key=lambda v: abs(v - meio)) if tt else meio)
                    metodo.append("tê mais perto do meio" if tt else "meio entre rótulos (sem tê)")
            cortes.append(r["y1"])
            mats = collections.Counter(L["mat"] for L in dl if L["mat"])
            mat_col = mats.most_common(1)[0][0] if mats else None      # "Ø22" sem material herda o da coluna
            trechos = []
            for k, (ya, yb) in enumerate(zip(cortes, cortes[1:])):
                dentro = [L for L in dl if ya - 1 <= L["y"] <= yb + 1]
                if dentro: d, mt, nat = dentro[0]["dia"], dentro[0]["mat"], "rótulo no trecho"
                elif dl:
                    viz = min(dl, key=lambda L: min(abs(L["y"] - ya), abs(L["y"] - yb)))
                    d, mt, nat = viz["dia"], viz["mat"], "rótulo vizinho (herdado)"
                else:
                    d = (C.get("diametro_inferido") or {}).get(cid0)            # da planta, quando o esquema não escreve
                    mt, nat = None, "INFERÊNCIA: diâmetro da planta (diametro_inferido)" if d else "sem rótulo"
                mp = ("rótulo do trecho" if mt else "INFERÊNCIA: rótulo do trecho sem material; herdado dos outros "
                      "rótulos da mesma coluna" if mat_col else "sem material escrito")
                trechos.append({"diametro_mm": d, "material": mt or mat_col or esq.get("material_padrao", {}).get(s),
                                "material_por": mp,
                                "de_m": round(y_para_cota(yb, NV), 3), "ate_m": round(y_para_cota(ya, NV), 3),
                                "m": round(y_para_cota(ya, NV) - y_para_cota(yb, NV), 3), "diametro_por": nat})
            cid = ids.most_common(1)[0][0] if ids else (esq.get("id_padrao") or {}).get(s)   # "REC"/"INC" sem número
            if cid is None: AVISOS.append(f"{esq['arquivo']}: coluna {s} em x={r['x']} sem identificação")
            else: s = (C.get("sistema_por_prefixo") or {}).get(cid.split(".")[0], s)   # DRN na camada de esgoto → DR
            rep = [v for v in REP.get(cid, []) if v != cid]
            inf = [v for v in (C.get("representa_inferido") or {}).get(cid, []) if v != cid and v not in rep]
            mult = 1 + len(rep) + len(inf)
            cols.append({"esquema": esq["arquivo"], "id": cid, "ids_lidos": dict(ids), "sistema": s, "x_pt": r["x"],
                         "de_m": round(z_bot, 3), "ate_m": round(z_top, 3), "vertical_m": round(z_top - z_bot, 3),
                         "niveis_atravessados": len(cruza), "trechos": trechos, "fronteiras_diametro": metodo,
                         "representa": [cid] + rep, "representa_inferido": inf, "multiplicador": mult,
                         "metodo": "cotas dos textos de nível (FATO) interpoladas na posição das pontas desenhadas"})
    # totais por torre (uma torre do esquema) e do projeto
    # Só entra em total o MEDIDO: coluna desenhada + as que ela representa por "VÁLIDO PARA" (FATO). A parte por
    # inferência (contagem de plantas) vai para `nao_medido_inferido`; chave com ≥ limite inferido sai inteira.
    bruto, inf_m = {}, {}
    for c in cols:
        for t in c["trechos"]:
            k = f"{c['sistema']}|{t['material']}|{t['diametro_mm']}"
            soma(bruto, k, t["m"] * c["multiplicador"])
            if c["representa_inferido"]: soma(inf_m, k, t["m"] * len(c["representa_inferido"]))
    LIM = C.get("limite_inferido", 0.5); tot, nao = {}, {}
    for k, v in sorted(bruto.items()):
        i = inf_m.get(k, 0); fr = i / v if v else 0
        if fr >= LIM:
            nao[k] = {"m_por_torre": v, "dos_quais_inferidos_m": i, "fracao_inferida": round(fr, 3),
                      "motivo": f"≥ {LIM:.0%} inferido (multiplicador pela contagem das plantas, sem 'VÁLIDO PARA'): "
                                "a chave inteira fica fora dos totais até a inferência cair"}
        else:
            tot[k] = round(v - i, 3)
            if i: nao[k] = {"m_por_torre": i, "dos_quais_inferidos_m": i, "fracao_inferida": round(fr, 3),
                            "motivo": "parcela inferida (coluna sem 'VÁLIDO PARA', contada pelas plantas); o medido ficou no total"}
    pend = [{"coluna": c["id"], "sistema": c["sistema"], "diametro_mm": t["diametro_mm"], "de_m": t["de_m"], "ate_m": t["ate_m"],
             "m": t["m"], "material_adotado": t["material"], "material_por": t["material_por"],
             "especificacao_possivel": (C.get("especificacao_legenda") or {}).get(c["sistema"])}
            for c in cols for t in c["trechos"] if t["material_por"] != "rótulo do trecho"]
    ne = []
    for f in fora:
        for r_ in C.get("nao_entra") or []:
            if f["esquema"] == r_["esquema"] and f["sistema"] == r_["sistema"] and any(re.search(r_["rotulo_regex"], t) for t in f["rotulos"]) \
                    and f["comprimento_m"] <= r_.get("max_m", 1e9):
                f["nao_entra"] = {"dono": r_["dono"], "motivo": r_["motivo"]}; ne.append(f); break
    res_ne = {"itens": ne, "m_por_torre": round(sum(f["comprimento_m"] for f in ne), 2),
              "dono": sorted({f["nao_entra"]["dono"] for f in ne})}
    res = {"modo": "esquema", "niveis": niveis_todos, "colunas": cols, "verticais_fora_da_prumada": fora, "nao_entra": res_ne,
           "textos_valido_para": valido, "totais_por_torre_m": tot, "nao_medido_inferido": nao,
           "pendencias_especificacao": pend, "torres": C.get("torres", {})}
    # conferência com as plantas: rótulos de coluna (ID + ø) × colunas do esquema
    if C.get("plantas_conferencia"):
        ID = re.compile(r"^([A-Z]{1,4})\.(\d{1,2})$"); DI = re.compile(r"^[øØ]\s?(\d{2,3})$")
        esq_ids = collections.Counter()
        for c in cols:
            for v in c["representa"] + c["representa_inferido"]:
                if v: esq_ids[v] += 1
        conf = {}
        for pl in C["plantas_conferencia"]:
            T = textos(pymupdf.open(pdf_de(C["pdf_dir"], pl["arquivo"]))[0]); cnt = collections.Counter(); dia = {}
            for t, x, y, _ in T:
                m = ID.match(t)
                if not m: continue
                d = [(math.dist((x, y), (x2, y2)), DI.match(t2).group(1)) for t2, x2, y2, _ in T
                     if DI.match(t2) and 0 < y2 - y < 25 and abs(x2 - x) < 12]
                cnt[t] += 1
                if d: dia[t] = int(min(d)[1])
            conf[pl["arquivo"]] = {"papel": pl.get("papel"), "rotulos": dict(sorted(cnt.items())), "diametro_rotulo": dia,
                                   "repetidos": sorted(k for k, v in cnt.items() if v > 1)}
        res["conferencia_plantas"] = {"colunas_no_esquema": dict(sorted(esq_ids.items())), "plantas": conf}
        res["quadro_colunas"] = quadro(cols, conf)
        nomes49 = sorted(esq_ids)                                 # nomes que as colunas do esquema cobrem/representam
        st = {n: res["quadro_colunas"]["colunas"][n]["status"] for n in nomes49}
        med = [n for n, v in st.items() if v.startswith("medida")]
        inf = [n for n, v in st.items() if v.startswith("INFERIDA")]
        res["quadro_colunas"]["cobertura_nomes_do_esquema"] = {
            "n_nomes": len(nomes49), "cobertos_medidos": len(med), "cobertos_por_inferencia": len(inf),
            "nao_casados": [n for n in nomes49 if n not in med and n not in inf],
            "placar": f"{len(med)}/{len(nomes49)} medidos (desenhados ou por 'VÁLIDO PARA') + {len(inf)}/{len(nomes49)} por inferência",
            "inferidos": inf}
    res["conferencia_torres"] = conferencia_torres(res)
    NT = C.get("torres", {}).get("n", 1)
    if res["conferencia_torres"]["identicas"]:
        res["totais_projeto_m"] = {k: round(v * NT, 2) for k, v in tot.items()}
    else:
        res["totais_projeto_m"] = None
        AVISOS.append("torres não confirmadas idênticas: total do projeto NÃO multiplicado (separar por torre)")
    return res


def quadro(cols, conf):
    """Coluna a coluna: cada coluna NOMEADA (plantas + esquemas) com status, folha, metros e ø, ou o porquê de não casar."""
    PREF = set(C.get("prefixos_coluna") or [])
    NOTA = C.get("notas_coluna") or {}
    nomes = set()
    for c in cols:
        nomes |= {v for v in c["representa"] + c["representa_inferido"] + list(c["ids_lidos"]) if v}
    nomes |= set(NOTA)                                            # nome citado só em nota (ex.: VP.08 ausente)
    plantas = collections.defaultdict(dict)
    for arq, v in conf.items():
        for r, n in v["rotulos"].items():
            if r.split(".")[0] in PREF: nomes.add(r); plantas[r][arq] = {"n": n, "diametro_mm": v["diametro_rotulo"].get(r)}
    fmt = lambda c: {"folha": c["esquema"], "coluna_desenhada": c["id"], "vertical_m": c["vertical_m"],
                     "trechos": [{"diametro_mm": t["diametro_mm"], "material": t["material"], "m": t["m"]} for t in c["trechos"]]}
    out = {}
    for nm in sorted(nomes, key=lambda x: (x.split(".")[0], x)):
        e = {"plantas": plantas.get(nm, {})}
        med = [c for c in cols if c["id"] == nm]
        rep_ = [c for c in cols if nm in c["representa"][1:]]
        inf = [c for c in cols if nm in c["representa_inferido"]]
        jun = [c for c in cols if nm in c["ids_lidos"] and c["id"] != nm]
        if med: e.update(status="medida", **fmt(med[0]))
        elif rep_: e.update(status="medida por representação (FATO: 'VÁLIDO PARA')", **fmt(rep_[0]))
        elif inf: e.update(status="INFERIDA (contagem das plantas; fora dos totais medidos)", **fmt(inf[0]))
        elif jun: e.update(status=f"lida junto da coluna {jun[0]['id']} (rótulo no mesmo traço)", **fmt(jun[0]))
        else: e.update(status="não casada", motivo="não desenhada em nenhum dos esquemas lidos (0401/0402/0403)")
        if jun and (med or rep_ or inf): e["rotulo_tambem_junto_de"] = jun[0]["id"]
        if nm in NOTA: e["nota"] = NOTA[nm]
        if not e["plantas"]: e["alerta"] = "nome do esquema que não aparece nas plantas conferidas"
        elif any(v["n"] > 1 for v in e["plantas"].values()): e["alerta"] = "rótulo repetido na mesma planta"
        out[nm] = e
    cont = collections.Counter(v["status"].split(" (")[0] for v in out.values())
    return {"resumo": dict(cont), "colunas": out}


def conferencia_torres(res):
    """×N só se o esquema vale para todas as torres (título) e as plantas que distinguem torres têm as mesmas colunas."""
    CT = C.get("torres", {}) or {}; ev = list(CT.get("evidencias") or [])
    ok = True; tit = re.compile(CT.get("titulo_regex", r"$^"))
    for esq in C["esquemas"]:
        T = textos(pymupdf.open(pdf_de(C["pdf_dir"], esq["arquivo"]))[0])
        achou = sorted({t for t, *_ in T if tit.search(t)})
        ev.append({"fonte": esq["arquivo"], "lido": achou or "título de torres NÃO achado", "natureza": "FATO"})
        ok &= bool(achou)
    for a_, b_ in CT.get("comparar_plantas") or []:
        P = res.get("conferencia_plantas", {}).get("plantas", {})
        if a_ not in P or b_ not in P: continue
        ra, rb = P[a_], P[b_]
        dif = sorted(set(ra["rotulos"]) ^ set(rb["rotulos"]))
        dd = sorted(k for k in set(ra["diametro_rotulo"]) & set(rb["diametro_rotulo"]) if ra["diametro_rotulo"][k] != rb["diametro_rotulo"][k])
        PREF = set(C.get("prefixos_coluna") or [])
        dif = [d for d in dif if d.split(".")[0] in PREF]; dd = [d for d in dd if d.split(".")[0] in PREF]
        ev.append({"fonte": f"{a_} × {b_}", "lido": "mesmas colunas e diâmetros" if not dif and not dd else
                   {"colunas_diferentes": dif, "diametros_diferentes": dd}, "natureza": "FATO (comparação automática)"})
        ok &= not dif and not dd
    return {"n": CT.get("n", 1), "identicas": ok, "evidencias": ev}


R = modo_planta() if C["modo"] == "planta" else modo_esquema()
R = {"projeto": PROJ, "config": os.path.abspath(a.config), **R, "avisos": AVISOS}
os.makedirs(a.saida, exist_ok=True)
saida = os.path.join(a.saida, f"prumada_hid_{PROJ}.json")
json.dump(R, open(saida, "w"), ensure_ascii=False, indent=1, default=list)
if C["modo"] == "planta":
    for T, v in R["torres"].items():
        print(f"Torre {T}: " + " · ".join(f"{c['id']} ø{c['diametro_mm']} {c['de']['pavimento']}→{c['ate']['pavimento']} "
                                          f"{c['vertical_m']:.2f} m" for c in v["colunas"]))
        print("   totais: " + " · ".join(f"{k} {m:.2f} m" for k, m in sorted(v["totais_m"].items())))
else:
    for c in R["colunas"]:
        print(f"{c['esquema'][:22]} {c['sistema']:4s} {str(c['id']):7s} ×{c['multiplicador']} {c['de_m']:6.2f}→{c['ate_m']:6.2f} "
              f"{c['vertical_m']:6.2f} m · " + " + ".join(f"Ø{t['diametro_mm']} {t['m']:.2f}" for t in c["trechos"]))
    print("por torre: " + " · ".join(f"{k} {m:.2f}" for k, m in sorted(R["totais_por_torre_m"].items())))
for w in AVISOS: print("AVISO:", w)
print("ok", saida)
