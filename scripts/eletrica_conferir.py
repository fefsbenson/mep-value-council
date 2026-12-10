# -*- coding: utf-8 -*-
"""eletrica_conferir — conferência do projeto elétrico pelos ARQUIVOS GERADOS (DXF, PDF), não pelo gerador (R43.18, R43.27).

1. marcas de condutor de cada trecho = enfiação da F5, condutor a condutor e por letra (registro ELE-CONF), mais a
   contagem independente dos traços no DXF por cor e comprimento;
2. todo ponto de luz com círculo dividido e toda letra num interruptor (exceção declarada: comando na marcenaria);
3. todos os pontos da F1 (POINT por ID) e todos os trechos da F5 (vértices);
4. nenhum texto sobreposto nos PDFs das folhas;
5. `markdown_cru(pdf)`: nenhuma marcação de markdown não renderizada no PDF do memorial (R43.26).
Task: tasks/projetar-eletrica.md · Uso: EF.configurar(D); conferir(D, "R01")
"""
import json, math, os, re, subprocess
import pdfplumber
import eletrica_cad as CAD
import eletrica_folhas as EF


def dxf_ents(path):
    """Entidades do DXF ASCII: tipo, camada (8), texto (1), cor (62), raio (40) e pontos (10/20, 11/21)."""
    t = open(path, encoding="utf-8", errors="replace").read().split("\n")
    ents, cur = [], None
    for i in range(0, len(t) - 1, 2):
        code, val = t[i].strip(), t[i + 1].strip()
        if code == "0":
            if cur:
                ents.append(cur)
            cur = {"type": val, "pts": [], "c": []}
        elif cur is not None:
            if code == "8":
                cur["layer"] = val
            elif code == "1":
                cur["text"] = val
            elif code == "62":
                cur["cor"] = int(val)
            elif code == "40":
                cur["r"] = float(val)
            elif code in ("10", "11"):
                cur["c"].append(float(val))
            elif code in ("20", "21"):
                cur["pts"].append((cur["c"][-1], float(val)))
    if cur:
        ents.append(cur)
    return ents


def esperado(cg):
    """Contagem por circuito a partir da F5: F, N, T e, por grupo (letra), R e V."""
    out = {}
    for c, f, s in cg:
        d = out.setdefault(c, {})
        base = f.split("·")[0]
        if base in ("F", "F1", "F2"):
            k = "F"
        elif base == "N":
            k = "N"
        elif base == "PE":
            k = "T"
        elif base == "R":
            k = "R" + EF.NOME_LETRA[f.split("·")[1]]
        else:
            k = "V" + EF.NOME_LETRA[f.split("·")[1]]
        d[k] = d.get(k, 0) + 1
    return out


def desenhado(txt):
    """Decodifica o registro ELE-CONF: retorna por circuito {F,N,T,R<letra>: n} e a lista de viajantes por letra (ordem)."""
    out = {}
    for row in txt.split("|"):
        for grp in row.split(";"):
            c, ms = grp.split(":")
            d = out.setdefault(int(c), {})
            ult_r = None
            for m in ms.split(","):
                if m in ("F", "N", "T", "NN2"):                 # NN2: neutro do grupo do DR tipo A, rotulado N2 (R06)
                    d[m[0]] = d.get(m[0], 0) + 1
                    if m == "NN2":
                        d["N2"] = d.get("N2", 0) + 1
                elif m.startswith("R"):
                    ult_r = m[1:]; d["R" + ult_r] = d.get("R" + ult_r, 0) + 1
                elif m.startswith("V"):
                    q, let = re.fullmatch(r"(?:(\d+)×)?v([a-z])", m[1:]).groups()
                    d["V" + let] = (1, 2) if q is None else (int(q),)
    return out



def sobrepostos(pdf):
    """Palavras horizontais + texto girado agrupado em colunas. O pdfplumber marca como "upright" os caracteres girados
    do CADCraft e calcula a caixa no eixo errado: a rotação vem da matriz do glifo (|b| > |a|)."""
    p = pdfplumber.open(pdf).pages[0]
    H = p.height
    girado = lambda c: abs(c["matrix"][1]) > abs(c["matrix"][0])
    words = [w for w in p.extract_words(extra_attrs=["size", "upright"], keep_blank_chars=False,
                                         use_text_flow=False) if w["upright"]]
    # palavras formadas só por caracteres girados saem daqui e entram como colunas
    gir = []
    for c in p.chars:
        if not c["text"].strip():
            continue
        a, b, cc, d, e, f = c["matrix"]
        if girado(c):
            sz = math.hypot(a, b)
            adv = (c["x1"] - c["x0"]) if c["upright"] is False else 0.556 * sz
            x0, x1 = (e - 0.72 * sz, e) if cc < 0 else (e, e + 0.72 * sz)
            gir.append(dict(x0=x0, x1=x1, top=H - (f + 0.6 * sz), bottom=H - f, text=c["text"], size=sz))
    gx = {(round(g["x0"], 1), round(g["bottom"], 1)) for g in gir}
    words = [w for w in words if not any(abs(w["x0"] - g["x0"]) < 30 and False for g in gir)]
    pos_gir = {(round(c["x0"], 1), round(c["top"], 1)) for c in p.chars if girado(c)}
    words = [w for w in words if not any(abs(w["x0"] - x) < 0.6 and abs(w["top"] - t) < 0.6 for x, t in pos_gir)]
    gir.sort(key=lambda g: (round(g["x0"], 1), -g["bottom"]))
    cols = []
    for g in gir:
        if cols and abs(cols[-1]["x0"] - g["x0"]) < 0.3 and abs(cols[-1]["top"] - g["bottom"]) < 0.8 * g["size"]:
            k = cols[-1]
            k["top"] = min(k["top"], g["top"]); k["text"] += g["text"]
        else:
            cols.append(dict(g))
    rot = sorted([c for c in p.chars if not c["upright"] and c["text"].strip() and not girado(c)], key=lambda c: (round(c["x0"], 1), c["top"]))
    for c in rot:                                      # texto vertical de outros geradores (upright False)
        cols.append(dict(x0=c["x0"], x1=c["x1"], top=c["top"], bottom=c["bottom"], text=c["text"], size=c["size"]))
    for w in words:                                      # caixa visual do glifo (sem ascendente/descendente do corpo)
        bv = w["bottom"] - 0.212 * w["size"]
        w["top"], w["bottom"] = bv - 0.73 * w["size"], bv
    itens = words + cols
    ruins = []
    # caractere sobre caractere (textos sobrepostos viram UMA palavra no pdfplumber e escapariam da comparação por palavra)
    cs = sorted([c for c in p.chars if c["text"].strip() and not girado(c)], key=lambda c: c["top"])
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if b["top"] > a["bottom"]:
                break
            ix = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            # caixa VISUAL do glifo: da linha de base (bottom − descendente 0,212·corpo) até 0,73·corpo acima
            ba, bb_ = a["bottom"] - 0.212 * a["size"], b["bottom"] - 0.212 * b["size"]
            iy = min(ba, bb_) - max(ba - 0.73 * a["size"], bb_ - 0.73 * b["size"])
            if ix > 0.45 * min(a["x1"] - a["x0"], b["x1"] - b["x0"]) and iy > 0.25 * min(a["size"], b["size"]):
                ruins.append((a["text"], b["text"], round(a["x0"]), round(a["top"])))
    for i, a in enumerate(itens):
        for b in itens[i + 1:]:
            ix = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            iy = min(a["bottom"], b["bottom"]) - max(a["top"], b["top"])
            if ix > 0.4 and iy > 0.4:
                ruins.append((a["text"], b["text"], round(a["x0"]), round(a["top"])))
    return len(itens), ruins


def markdown_cru(pdf):
    """Linhas do texto extraído (pdftotext -layout) com markdown não renderizado: '|' no início, '|---', '**', '## ', '$$'."""
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    return [(i + 1, l.strip()[:60]) for i, l in enumerate(txt.splitlines())
            if l.strip().startswith("|") or "|---" in l or "**" in l or l.strip().startswith(("## ", "### ", "$$"))]


def conferir(D, saida):
    """D: módulo de dados do projeto (já passado a EF.configurar). Grava {saida}/confere.json e devolve o resultado."""
    pl = D.PLANTA
    CAD.folha(pl["papel"], pl["esc"], *pl["origem"])
    ESC = CAD.ESC
    res = {}
    # ---------------------------------------------------------------- 1. marcas × F5
    nm_b = "EL-01B" if os.path.exists(f"{saida}/EL-01B.dxf") else "EL-01"   # R07: planta dividida (A pontos, B enfiação)
    nm_a = "EL-01A" if os.path.exists(f"{saida}/EL-01A.dxf") else "EL-01"
    ents = dxf_ents(f"{saida}/{nm_b}.dxf")
    ents_a = dxf_ents(f"{saida}/{nm_a}.dxf") if nm_a != nm_b else ents
    ents7 = dxf_ents(f"{saida}/EL-07.dxf") if os.path.exists(f"{saida}/EL-07.dxf") else []
    conf, conf7 = {}, {}
    for e in ents:                                       # R06: TODA marca na EL-01; o detalhe EL-07 repete e é conferido igual
        if e["type"] == "TEXT" and e.get("layer") == "ELE-CONF" and "#" in e.get("text", ""):
            tid, txt = e["text"].split("#", 1)
            conf[tid] = txt
    for e in ents7:
        if e["type"] == "TEXT" and e.get("layer") == "ELE-CONF" and "#" in e.get("text", ""):
            tid, txt = e["text"].split("#", 1)
            conf7[tid] = txt
    det_dif = [t for t, x in conf7.items() if conf.get(t) != x]
    erros, n_cond = [], 0
    for k, e, L, cv, tubos in D.F5.RES:
        tid = D.TID[k]
        exp = {}
        for g, n, a, dn, cg in tubos:
            for c, d in esperado(cg).items():
                for kk, v in d.items():
                    exp.setdefault(c, {})[kk] = exp.get(c, {}).get(kk, 0) + v
            n_cond += len(cg)
        if tid not in conf:
            erros.append((tid, "sem marcas")); continue
        got = desenhado(conf[tid])
        for c in set(exp) | set(got):
            de, dg = exp.get(c, {}), got.get(c, {})
            for kk in (set(de) | set(dg)) - {"N2"}:              # N2 é conferido à parte (neutro_n2_errado)
                ve, vg = de.get(kk, 0), dg.get(kk, 0)
                ok = (ve in vg) if isinstance(vg, tuple) else ve == vg
                if not ok:
                    erros.append((tid, c, kk, ve, vg))
    res["marcas"] = dict(trechos=len(D.F5.RES), com_marcas=len(conf), condutores_f5=n_cond, divergencias=erros)
    n2_esp = sorted(getattr(EF, "N2_CIRC", set()))
    n2_bad = [(t, c) for t, x in conf.items() for c, d in desenhado(x).items() if d.get("N") and ((c in n2_esp) != bool(d.get("N2")))]
    sem_bloco = [D.TID[k] for k, e, L, cv, tubos in D.F5.RES if D.TID[k] not in conf] + [D.TID[k] for k in EF.ROT_LUM if D.TID[k] not in conf]
    res["marcas"].update(sem_bloco_na_el01=sem_bloco, detalhe_diferente_da_el01=det_dif, neutro_n2_errado=n2_bad)
    print("1. marcas × F5:", len(conf), "blocos na EL-01 para", len(D.F5.RES), "trechos +", len(EF.ROT_LUM), "interligações ·", n_cond,
          "condutores · divergências:", erros[:10])
    print("   trecho sem bloco de marcas na EL-01:", sem_bloco, "· detalhe EL-07 diferente da EL-01:", det_dif,
          "· neutro N2 (circuitos", n2_esp, ") errado:", n2_bad)

    # contagem geométrica dos traços (independente do registro), só dentro da planta (fora da legenda)
    xlim = CAD.P(D.PLANTA["limites"][1][0], 0)[0]
    cnt = {"F": 0, "N": 0, "T": 0, "R": 0}
    for e in ents:                                       # só a EL-01 (o detalhe repete as mesmas marcas)
        if e["type"] != "LINE" or e.get("layer") != "ELE-ENFIACAO" or len(e["pts"]) < 2:
            continue
        (x1, y1), (x2, y2) = e["pts"][:2]
        if x1 > xlim and not e.get("sete"):
            continue
        cor = e.get("cor")
        vert = abs(x1 - x2) < 1e-6
        L_ = math.hypot(x2 - x1, y2 - y1) / (20 if e.get("sete") else ESC)   # EL-07 a 1:20
        if vert and abs(L_ - EF.TICK) < 0.01:
            cnt["F" if cor == 1 else "N" if cor == 5 else "?"] = cnt.get("F" if cor == 1 else "N" if cor == 5 else "?", 0) + 1
        elif vert and abs(L_ - EF.TSTEM) < 0.01 and cor == 3:
            cnt["T"] += 1
        elif vert and abs(L_ - EF.RET) < 0.01:
            cnt["R"] += 1
    exp_tot = {"F": 0, "N": 0, "T": 0, "R": 0}
    for k, e, L, cv, tubos in D.F5.RES:
        for g, n, a, dn, cg in tubos:
            for c, d in esperado(cg).items():
                for kk, v in d.items():
                    if kk[0] == "V":
                        continue
                    exp_tot[kk[0] if kk[0] in "FNTR" else kk] += v
            vgrp = {}
            for c, f, s in cg:
                if f[0] == "V":
                    vgrp[(c, f.split("·")[1])] = 1
            exp_tot["R"] += len(vgrp)                       # uma marca preta por grupo de viajantes
    for k in EF.ROT_LUM:                                 # G3: interligação de luminárias (R, N, PE por grupo)
        exp_tot["R"] += 1; exp_tot["N"] += 1; exp_tot["T"] += 1
    lums_ok = sum(1 for k in EF.ROT_LUM if D.TID[k] in conf)
    res["interligacoes"] = dict(grupos=len(EF.ROT_LUM), com_marcas=lums_ok,
                                luminarias=sum(len(e["path"]) - 1 for e in EF.ROT_LUM.values()))
    print("   interligações de luminárias (G3):", lums_ok, "de", len(EF.ROT_LUM), "grupos com eletroduto e marcas")
    res["tracos"] = dict(desenhados=cnt, esperados=exp_tot)
    print("   traços no DXF:", cnt, "esperados:", exp_tot)

    # ---------------------------------------------------------------- 2. pontos de luz e letras
    luz = json.load(open(f"{saida}/el01_log.json"))["luz"]
    txts = [(e["text"], e["pts"][0]) for e in ents_a if e["type"] == "TEXT" and e.get("layer") in ("ELE-CIRCUITO",) and e.get("pts")]
    sw_pts = {b: CAD.M(x, y) for b, (x, y, h, cx, hub) in D.F5.SW.items()}
    sw_tokens = set()
    for t, p in txts:
        if re.fullmatch(r"\d+[a-z]+( \d+[a-z]+)*", t):
            if min(math.dist(p, q) for q in sw_pts.values()) < 20 * ESC:   # rótulo do interruptor mais próximo, até 20 mm
                for tok in t.split():
                    c = re.match(r"\d+", tok).group(0)
                    sw_tokens |= {c + l for l in tok[len(c):]}
    sem = {f"{c}{EF.LETRA[l][1]}" for c, l, n in D.F5.SEMCOMANDO}
    faltam = sorted({f"{c}{l}" for _, c, l in luz} - sw_tokens - sem)
    circulos = sum(1 for e in ents if e["type"] == "CIRCLE" and e.get("layer") == "ELE-PONTOS" and abs(e.get("r", 0) / ESC - 3.4) < 0.01)
    res["luz"] = dict(pontos=len(luz), letras_sem_interruptor=faltam, marcenaria_sem_interruptor=sorted(sem))
    print("2. pontos de luz:", len(luz), "· letras sem interruptor:", faltam, "· marcenaria (interruptor no móvel):", sorted(sem))

    # ---------------------------------------------------------------- 3. pontos da F1 e trechos da F5
    achados = set()
    for e in ents_a:
        if e["type"] == "POINT" and e.get("layer") == "ELE-PONTOS":
            for pid, xy in D.F1.items():
                mx, my = CAD.M(*xy)
                if abs(e["pts"][0][0] - mx) < 2 and abs(e["pts"][0][1] - my) < 2:
                    achados.add(pid)
    polis = [[tuple(round(v) for v in pt) for pt in e["pts"]] for e in ents if e["type"] == "LWPOLYLINE" and e.get("layer") == "ELE-CONF"]
    ok = 0
    for k, e in D.ROT.items():
        if k == "_hubs":
            continue
        alvo = [tuple(round(v) for v in CAD.M(*p)) for p in e["path"]]
        if alvo[0] == alvo[-1]:
            alvo = alvo[:1]
        ok += any(len(p) >= len(alvo) and all(abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1 for a, b in zip(p, alvo)) for p in polis)
    res["pontos"] = dict(total=len(D.F1), presentes=len(achados), faltam=sorted(set(D.F1) - achados))
    res["trechos"] = dict(total=len(D.ROT) - 1, desenhados=ok)
    print("3. pontos F1:", len(achados), "de", len(D.F1), "· trechos F5:", ok, "de", len(D.ROT) - 1)

    # ---------------------------------------------------------------- 4. sobreposição
    for n in sorted(x[:-4] for x in os.listdir(saida) if re.fullmatch(r"EL-0\d[AB]?\.pdf", x)):
        nw, r = sobrepostos(f"{saida}/{n}.pdf")
        res.setdefault("sobreposicao", {})[n] = dict(itens=nw, sobreposicoes=r)
        print("4.", n, "itens", nw, "sobreposições", len(r), r[:6])
    json.dump(res, open(f"{saida}/confere.json", "w"), ensure_ascii=False, indent=1)
    return res


def conferir_cotas(D, saida):
    """EL-06, pelo DXF: (1) todo ponto e toda caixa da EL-01 tem cota — parede: 1 cota ao longo da parede; teto/piso: x e y;
    (2) nenhuma linha de cota cruza linha da base (obstáculos de EF.faces_parede) fora das pontas; (3) paralelas a ≥ 4 mm;
    (4) informativo: cruzamentos com mobiliário solto de traço fino (cama, sofá), que não é referência de cota."""
    ents = dxf_ents(f"{saida}/EL-06.dxf")
    cob, dims = {}, []
    for e in ents:
        t = e.get("text", "")
        if e["type"] == "TEXT" and e.get("layer") == "ELE-CONF":
            if t.startswith("COTA#"):
                _, i, n, eixos = t.split("#", 3)
                cob[i] = set(x for x in eixos.split(",") if x)
            elif t.startswith("DIM#"):
                x1, y1, x2, y2 = map(float, t[4:].split(";"))
                dims.append(((x1, y1), (x2, y2)))
    teto = {i for i in set(D.F5.LUM) | set(D.F5.HUB) if not getattr(D, "GEO", {}).get(i, {}).get("na_parede")}
    alvo = list(D.F1) + list(D.F5.LUM) + list(D.F5.HUB)
    faltam = [i for i in alvo if not cob.get(i)]
    teto_incompleto = [i for i in alvo if (i in teto or "p" not in cob.get(i, set())) and cob.get(i) and not {"x", "y"} <= cob[i]
                       and "p" not in cob[i]]
    obst = EF.faces_parede(D.BASE)
    cruza = [(a, b) for a, b in dims if EF.cruza_base(a, b, obst)]
    fixos = {tuple(map(tuple, p_)) for p_ in EF.POLIS}
    fino_segs = [(tuple(a), tuple(b)) for o_ in D.BASE if o_["c"] == "mobiliario"
                 and tuple(map(tuple, o_["pts"])) not in fixos for a, b in zip(o_["pts"], o_["pts"][1:])]
    # cadeias: um segmento que sai de um ponto dentro de um polígono cinza (tapete, cama sob a luminária) pode cruzá-lo;
    # isso é a regra da ferramenta (EF.obst), aplicada às pontas de cada segmento
    cruza_fino = sum(1 for a, b in dims if EF.cruza_base(a, b, fino_segs))
    min_par = 4.0 * 25 / CAD.K
    perto, pares_perto = 0, []
    for k, (a, b) in enumerate(dims):
        L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for c, d in dims[k + 1:]:
            v = (d[0] - c[0], d[1] - c[1]); Lv = math.hypot(*v)
            if abs(u[0] * v[1] - u[1] * v[0]) / Lv > 0.05:
                continue
            dist = abs((c[0] - a[0]) * -u[1] + (c[1] - a[1]) * u[0])
            t1 = (c[0] - a[0]) * u[0] + (c[1] - a[1]) * u[1]; t2 = (d[0] - a[0]) * u[0] + (d[1] - a[1]) * u[1]
            sobre = min(L, max(t1, t2)) - max(0.0, min(t1, t2))
            if dist < min_par - 0.05 and sobre > 0.5 and not (dist < 0.3 and sobre < 0.6):
                perto += 1; pares_perto.append((a, b, c, d, round(dist * CAD.K / 25, 1)))
    res = dict(alvos=len(alvo), com_cota=len(alvo) - len(faltam), faltam=faltam, teto_sem_x_e_y=teto_incompleto,
               segmentos_de_cota=len(dims), cruzam_base=len(cruza), paralelas_a_menos_de_4mm=perto,
               cruzam_mobiliario_solto=cruza_fino)
    print("EL-06:", res["com_cota"], "de", res["alvos"], "pontos com cota · faltam:", faltam, "· teto/piso sem x e y:",
          teto_incompleto, "· segmentos:", len(dims), "· cruzam a base:", len(cruza), "· paralelas < 4 mm:", perto, [(tuple(round(v) for v in x[0]), x[4]) for x in pares_perto],
          "· (info) cruzam mobiliário solto:", cruza_fino)
    return res


def conferir_logo(pdfs, venv=os.environ.get("MVC_PYTHON", __import__("sys").executable)):
    """Logotipo DENTRO do carimbo (R43.45): para cada folha, a imagem existe e o retângulo dela cabe no retângulo do carimbo,
    pela moldura impressa (a impressão reduz e centraliza). Devolve [(folha, ok, detalhe)]."""
    import os, subprocess, json as _j
    cod = r"""
import pymupdf, sys, json
out = []
for f in sys.argv[1:]:
    pg = pymupdf.open(f)[0]
    m = pymupdf.Rect(); [m.include_rect(g['rect']) for g in pg.get_drawings()]
    A1 = pg.rect.width > 2000; W, H = (841, 594) if A1 else (420, 297)
    s = m.width / (W * 72 / 25.4); k = 72 / 25.4 * s
    cw, ch = (190, 46) if A1 else (180, 42)
    c = pymupdf.Rect(m.x0 + (W - 10 - cw) * k, m.y1 - (10 + ch) * k, m.x0 + (W - 10) * k, m.y1 - 10 * k)
    im = [pymupdf.Rect(i['bbox']) for i in pg.get_image_info()]
    ok = len(im) == 1 and c.contains(im[0])
    out.append([f, ok, [round(v) for v in im[0]] if im else None, [round(v) for v in c]])
print(json.dumps(out))
"""
    r = subprocess.run([os.path.expanduser(venv), "-I", "-c", cod] + list(pdfs), capture_output=True, text=True, check=True)
    res = _j.loads(r.stdout)
    for f, ok, im, c in res:
        print(f"logotipo {os.path.basename(f)}: {'DENTRO do carimbo' if ok else 'FORA'} · imagem {im} · carimbo {c}")
    return res


def conferir_trechos(saida):
    """EL-08 × EL-05 (R06): toda etiqueta de trecho/interligação da EL-08 existe no anexo EL-05 e vice-versa."""
    rx = re.compile(r"^([TL]\d{2,3})(?:\b|$)")
    e8 = {m.group(1) for e in dxf_ents(f"{saida}/EL-08.dxf") if e.get("text") and (m := rx.match(e["text"]))}
    e5 = {m.group(1) for e in dxf_ents(f"{saida}/EL-05.dxf") if e.get("text") and (m := rx.match(e["text"].strip()))}
    print(f"EL-08 × EL-05: {len(e8)} etiquetas na EL-08 · {len(e5)} no anexo · só na EL-08: {sorted(e8 - e5)} · só no anexo: {sorted(e5 - e8)}")
    return e8, e5


# ================================================================ auditoria elétrica da rede (R06)
def auditar_rede(F5, F3, F4, F6Q, rotas, rot_lum, grupo_lum, coz_prefixos=("CZ", "AG", "BA")):
    """Recalcula, pela ÁRVORE de derivações (QLG → hubs → ramais), os condutores que cada trecho deve levar e compara com a
    F5 (f5_rotas.json), além das regras de circuito. Independe do roteador da F5: só usa os pontos, os grupos de comando e a
    topologia dos trechos. Devolve (achados, resumo). Itens:
    a) continuidade: todo destino de cada circuito ligado ao QLG por trechos que levam o circuito; rede em árvore;
    b) circuito certo: iluminação só com pontos de luz; cozinha/serviço só em circuitos exclusivos; TUE > 10 A sozinho;
    c) 220 V = F1+F2+PE (2P) e 127 V = F+N+PE, em todo trecho;
    d) comandos: F, N e PE do circuito em toda caixa de comando; retorno da caixa final ao ponto; 2 viajantes por par;
    e) DR tipo A: circuitos 127 V do grupo com neutro N2 (separado);
    f) até 3 circuitos por eletroduto e seção das marcas = F4."""
    from collections import Counter, deque
    achados = []
    trechos = {k: e for k, e in rotas.items() if k != "_hubs"}
    # topologia
    adj = {}
    for k in trechos:
        if k.startswith(("Q:", "T:")):
            a, b = k[2:].split("-", 1)
            adj.setdefault(a, []).append((b, k)); adj.setdefault(b, []).append((a, k))
    n_nos = len(adj); n_arestas = sum(len(v) for v in adj.values()) // 2
    arvore = n_arestas == n_nos - 1

    def cam(a, b):                                   # trechos entre dois nós (BFS)
        if a == b:
            return []
        prev = {a: None}; dq = deque([a])
        while dq:
            u = dq.popleft()
            for v, k in adj.get(u, []):
                if v not in prev:
                    prev[v] = (u, k); dq.append(v)
        if b not in prev:
            return None
        out, u = [], b
        while prev[u]:
            out.append(prev[u][1]); u = prev[u][0]
        return out
    esp = {k: Counter() for k in trechos}
    rotulados = {k: set() for k in trechos}         # (c, R/V, rótulo): conta 1 por trecho

    def poe(ks, c, funcs, rot=None):
        for k in ks:
            if k not in esp:
                achados.append(("a", f"trecho {k} esperado e inexistente")); continue
            for fu in funcs:
                if rot is None:
                    esp[k][(c, fu)] = 1
                elif (c, fu, rot) not in rotulados[k]:
                    rotulados[k].add((c, fu, rot)); esp[k][(c, fu)] += 1

    def ate(hub, c, funcs, ramal=None):
        p = cam("QLG", hub)
        if p is None:
            achados.append(("a", f"circuito {c}: hub {hub} sem caminho até o QLG")); return
        poe(p + ([ramal] if ramal else []), c, funcs)
    for tid, (c, x, y, h, cx, hub) in F5.TOM.items():
        ate(hub, c, ("F", "N", "PE"), f"R:{tid}")
    for tid, (c, caixa) in F5.TOM220.items():
        hub = F5.TOM[caixa][5] if caixa in F5.TOM else F5.TOM220_POS[caixa or tid][4]   # caixa fora de TOM: ramal de outro ponto de 220 V
        ate(hub, c, ("F1", "F2", "PE"), f"R:{caixa or tid}")
    for c, caixas, tipo, lums, nome in F5.GR:
        for h in {F5.SW[b][4] for b in caixas} | {F5.LUM[l][2] for l in lums}:
            ate(h, c, ("F", "N", "PE"))
        for b in caixas:
            poe([f"R:{b}"], c, ("F", "N", "PE"))
        for i, (a, b) in enumerate(zip(caixas, caixas[1:])):
            poe([f"R:{a}"] + (cam(F5.SW[a][4], F5.SW[b][4]) or []) + [f"R:{b}"], c, ("V1", "V2"), f"{nome}·{i}")
        b2 = caixas[-1]
        for j, l in enumerate(lums):
            ks = (cam(F5.SW[b2][4], F5.LUM[l][2]) or []) + ([f"R:{b2}"] if j == 0 else []) + [f"R:{l}"]
            poe(ks, c, ("R",), nome)
            poe([f"R:{l}"], c, ("N", "PE"))
    for c, l, nome in F5.SEMCOMANDO:
        ate(F5.LUM[l][2], c, ("F", "N", "PE"), f"R:{l}")
    # compara com a F5
    div = 0
    for k, e in trechos.items():
        real = Counter()
        for t in e["eletrodutos"]:
            for s in t["condutores"]:
                c, fu, sec = s.split(":"); real[(int(c), fu)] += 1
        if real != esp[k]:
            div += 1
            achados.append(("a/d", f"{k}: F5 {dict(real - esp[k]) or ''} a mais · {dict(esp[k] - real) or ''} a menos"))
    # interligações: toda luminária do grupo ligada ao ponto de alimentação
    for g, e in rot_lum.items():
        pts = {tuple(p) for gg, p in grupo_lum if f"L:{gg}" == g}
        nos = {tuple(a) for a, b in e["segs"]} | {tuple(b) for a, b in e["segs"]}
        fora_ = [p for p in pts if not any(math.dist(p, q) < 0.6 for q in nos)]
        if fora_:
            achados.append(("a", f"{g}: luminárias sem interligação {fora_}"))
    # b) circuitos
    tipo_c = {n: (t, v, mem) for n, d, v, t, mem, s in F3.C}
    for n, (t, v, mem) in tipo_c.items():
        if t == "ILUM" and any(not m.startswith("ilum:") for m in mem):
            achados.append(("b", f"circuito {n} de iluminação com ponto de tomada"))
        if t != "ILUM" and any(m.startswith("ilum:") for m in mem):
            achados.append(("b", f"circuito {n} de tomada com iluminação"))
        pref = {m[:2] for m in mem if not m.startswith("ilum:")}
        if pref & set(coz_prefixos) and pref - set(coz_prefixos):
            achados.append(("b", f"circuito {n} mistura cozinha/serviço ({sorted(pref & set(coz_prefixos))}) com outros cômodos ({sorted(pref - set(coz_prefixos))})"))
        if t == "TUE" and len(mem) > 1:
            ib = F4.IB.get(n, 0)
            achados.append(("b" if ib > 10 else "b-ok", f"circuito {n} com {len(mem)} TUE ({', '.join(mem)}), Ib {ib:.1f} A"
                            + (" > 10 A: separar (NBR 5410 9.5.3.1)" if ib > 10 else " ≤ 10 A: permitido (NBR 5410 9.5.3.1, só acima de 10 A exige circuito próprio)")))
    # c) tensão × condutores
    for k, e in trechos.items():
        for t in e["eletrodutos"]:
            fs = {}
            for s in t["condutores"]:
                c, fu, sec = s.split(":"); fs.setdefault(int(c), set()).add(fu)
            for c, fu in fs.items():
                v = tipo_c[c][1]
                if v == 220 and (fu - {"F1", "F2", "PE"}):
                    achados.append(("c", f"{k}: circuito {c} (220 V) com {sorted(fu - {'F1', 'F2', 'PE'})}"))
                if v == 127 and (fu & {"F1", "F2"}):
                    achados.append(("c", f"{k}: circuito {c} (127 V) com F1/F2"))
    for c in F6Q["circuitos"]:
        if c["tensao"] == 220 and c["polos"] != 2:
            achados.append(("c", f"circuito {c['n']} 220 V com disjuntor {c['polos']}P"))
    # d) comandos: circuito do grupo é de iluminação
    for c, caixas, tipo, lums, nome in F5.GR:
        if tipo_c[c][0] != "ILUM":
            achados.append(("d", f"{nome}: retorno no circuito {c}, que não é de iluminação"))
        if tipo in ("PP", "PIP") and len(caixas) < 2:
            achados.append(("d", f"{nome}: {tipo} com uma caixa só"))
    # e) DR tipo A
    t3 = [c for c in F6Q["circuitos"] if c["trilho"] == "T3" and c["tensao"] == 127]
    n2 = [c["n"] for c in t3]
    # f) agrupamento e seção
    for k, e in trechos.items():
        for t in e["eletrodutos"]:
            if len(t["circuitos"]) > 3:
                achados.append(("f", f"{k}: {len(t['circuitos'])} circuitos num eletroduto (máx. 3)"))
            for s in t["condutores"]:
                c, fu, sec = s.split(":"); c = int(c); sec = float(sec)
                alvo = 1.5 if fu in ("R", "V1", "V2") else F4.D[c][0]
                if abs(sec - alvo) > 1e-6:
                    achados.append(("f", f"{k}: {c}:{fu} com {sec} mm² (F4: {alvo})"))
    resumo = dict(trechos=len(trechos), nos=n_nos, arvore=arvore, divergencias_f5=div, dr_tipo_a_127v=n2,
                  achados=len([a for a in achados if not a[0].endswith("-ok")]))
    return achados, resumo


def conferir_referencias(saida):
    """Referências cruzadas (R07): toda folha citada ("EL-0x", "EL-01A/B") existe; todo balão "DET. X" tem o detalhe X na
    EL-07; todo "ver G1-n" da EL-01A tem a linha G1-n na lista da mesma folha; todo "ver DET. X (EL-07)" tem o texto do
    original no detalhe. Devolve a lista de referências quebradas."""
    folhas = {x[:-4] for x in os.listdir(saida) if re.fullmatch(r"EL-0\d[AB]?\.dxf", x)}
    txt = {n: [e.get("text", "") for e in dxf_ents(f"{saida}/{n}.dxf") if e["type"] == "TEXT"] for n in folhas}
    ruins, n_ref = [], 0
    for n, ts in txt.items():
        for t in ts:
            for r in re.findall(r"EL-0\d[AB]?", t):
                n_ref += 1
                if r not in folhas and not (r == "EL-01" and {"EL-01A", "EL-01B"} <= folhas):
                    ruins.append((n, t[:60], r))
            for let in re.findall(r"DET\. ([A-Z])", t):
                n_ref += 1
                if not any(f"DETALHE {let}" in u for u in txt.get("EL-07", [])):
                    ruins.append((n, t[:60], f"DETALHE {let}"))
    a = txt.get("EL-01A", [])
    for m in re.findall(r"ver (G1-\d+)", " ".join(a)):
        n_ref += 1
        if not any(u.startswith(m + " ·") for u in a):
            ruins.append(("EL-01A", m, "linha da lista"))
    det_txt = [e.get("text", "") for e in dxf_ents(f"{saida}/EL-07.dxf") if e["type"] == "TEXT" and e.get("layer") == "ELE-TEXTO-ORIG"] if "EL-07" in folhas else []
    n_det = sum(1 for t in a if re.match(r"ver DET\. [A-Z] \(EL-07\)", t))
    if n_det and len(det_txt) < n_det:
        ruins.append(("EL-07", f"{n_det} balões de texto do original", f"{len(det_txt)} textos no detalhe"))
    print(f"referências cruzadas: {n_ref} conferidas · quebradas: {ruins} · textos do original no detalhe EL-07: {len(det_txt)} linhas")
    return ruins


def conferir_chamadas_g1(dxf):
    """Pelo DXF (independente do log): chamadas do texto do original (camada ELE-TEXTO-ORIG) que cruzam eletroduto."""
    ents = dxf_ents(dxf)
    lid = [e["pts"][:2] for e in ents if e["type"] == "LINE" and e.get("layer") == "ELE-TEXTO-ORIG" and len(e["pts"]) >= 2]
    el = [s_ for e in ents if e.get("layer", "").startswith("ELE-ELETRODUTO") and e["type"] in ("LWPOLYLINE", "LINE")
          and len(e["pts"]) >= 2 for s_ in zip(e["pts"], e["pts"][1:])]
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    tol = 0.5 * 25                                        # 0,5 mm de papel a 1:25 junto à ponta da haste (o ramal chega à caixa ali)

    def cruza(a, b, c, d):
        if not (o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0):
            return False
        t = o(c, d, a) / (o(c, d, a) - o(c, d, b))         # posição do cruzamento ao longo da chamada (0 = ponta da haste)
        return t * math.dist(a, b) > tol
    ruins = [(a, b) for a, b in lid if any(cruza(a, b, c, d) for c, d in el)]
    print(f"chamadas do texto do original ({os.path.basename(dxf)}): {len(lid)} · cruzando eletroduto: {len(ruins)}")
    return len(lid), ruins
