"""Base de índices de levantamento (guarda de sanidade) — R37.12 generalizada (operador, 24/10/2026: "cria vários índices
que te ajudam a validar o que você está fazendo").

Os DADOS ficam fora do git, em $MVC_BIBLIOTECA/indices/ (fichas por obra no formato SCHEMA-FICHA.md);
aqui só o método. Classificação MECÂNICA por descrição + unidade (quantidades-chave, não decisão técnica).

  python indices-levantamento.py calcular              → indices.json + PAINEL-INDICES.md (todas as fichas)
  python indices-levantamento.py painel               → PAINEL-INDICES.md (faixas por grupo de obra e por tipo de unidade)
  python indices-levantamento.py guardar FICHA.json    → compara uma obra com a base (excluindo ela mesma)
  python indices-levantamento.py itens SLUG INDICE     → lista as linhas que formaram um índice (auditar a regra)

Índices: por UNIDADE (obra inteira ÷ unidades), por APTO TIPO (prancha do pavimento tipo ÷ aptos no pavimento) e
RELAÇÕES internas (cabo/eletroduto, conexões por metro de tubo…), que não dependem do porte da obra."""
import json, os, re, statistics, sys, unicodedata

BASE = os.path.join(os.path.expanduser(os.environ.get("MVC_BIBLIOTECA", "./biblioteca")), "indices")
FICHAS = os.path.join(BASE, "fichas")
UN_M = {"m", "ml", "metro", "metros", "m linear"}
UN_PC = {"un", "und", "unid", "pç", "pc", "pca", "peça", "peças", "cj", "conj", "jg", "kit", "unidade", "pt", "ponto", "pontos"}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def disc_de(d):
    d = norm(d)
    if re.search(r"cabo", d): return "CABOS"
    if re.search(r"agua fria|agua quente|hidraulica|agua", d) and not re.search(r"sanit|esgoto", d): return "AF"
    if re.search(r"sanit|esgoto|pluvial|drenagem|hidrossan", d): return "HS"
    if re.search(r"ppci|incendio|hidrante|gas|glp", d): return "PPCI"
    if re.search(r"eletric|telecom|spda|sdai", d): return "ELE"
    return "OUTRA"


# (índice, disciplinas, unidade "m"|"un", regex no NOME do item, regex que exclui (descrição inteira), regex na seção)
# NOME = descrição normalizada antes do 1º parêntese, sem "Ref. Projeto:" — o contexto entre parênteses ("(hidrômetro)",
# "(ponto de luz de parede)") NÃO classifica a linha. Peças contadas casam no INÍCIO do nome (^).
CONEX_AF = r"^(joelho|cotovelo|te|luva|uniao|adaptador|conector|conexao|bucha|reducao|curva|cap|tampao|niple|flange|cruzeta|plug)\b"
CONEX_HS = r"^(joelho|curva|juncao|te|luva|reducao|anel|cap|tampao|bucha|terminal de ventilacao|adaptador|plug|cruzeta)\b"
REGRAS = [
    # ── elétrica e telecom
    ("ele.eletroduto_m", {"ELE"}, "m", r"^eletroduto|^tubo corrugado|corrugad|kanaflex|^pead", None, r"^(?!.*(telecom|telefon|interfon|antena|cftv|dados|comunica|spda)).*$"),
    ("tel.eletroduto_m", {"ELE"}, "m", r"^eletroduto|corrugad|^pead", None, r"telecom|telefon|interfon|antena|cftv|dados|comunica"),
    ("ele.tomadas_un", {"ELE"}, "un", r"tomada", r"placa cega|espelho cego", None),
    ("ele.interruptores_un", {"ELE"}, "un", r"interruptor|pulsador|minuteria", r"\bdr\b|diferencial", None),
    ("ele.pontos_luz_un", {"ELE"}, "un", r"^(ponto (generico )?de luz|luminaria|plafon|arandela|spot|refletor|poste)", r"emergencia|balizamento|subaquatica", None),
    ("ele.caixas_4x2_un", {"ELE"}, "un", r"^caixa.*4 ?\"? ?x ?2", None, None),
    ("ele.caixas_octog_un", {"ELE"}, "un", r"^caixa.*(octogonal|4 ?\"? ?x ?4.*fundo movel)", None, None),
    ("ele.quadros_un", {"ELE"}, "un", r"^(quadro|qdc|qd\b|centro de distribuicao)", r"medidor|medicao|vdi|telecom|dados|pex|comando|incendio|bomba", None),
    # Obra P2 R00 (17/11/2026): descidas "Barra/vergalhão de aço Ø8", anel "Barra de aço Ø8 (CA-50)" e "Cabo de alumínio nu
    # #70" não casavam e o índice saiu 10,79 m por torre·pavimento (com eles, 41,1). Acrescentados barra/vergalhao, barra de aco e
    # cabo de aluminio nu.
    ("spda.condutor_m", {"ELE"}, "m", r"^(cordoalha|cabo de cobre nu|cabo de aluminio nu|barra chata|barra redonda|barra ?/ ?vergalhao|barra de aco|vergalhao|cobre nu)", None, r"spda|aterr|descarg|captor"),
    # ── cabos (memorial; ou a seção de cabos da elétrica quando não há memorial)
    ("cab.total_m", {"CABOS", "ELE"}, "m", r"^(cabo|fio|cordao|condutor)\b", r"cobre nu|cordoalha|utp|coaxial|telefon|par tranc|\blan\b|cat ?[56]|optic|manga", None),
    ("cab.alimentador_m", {"CABOS", "ELE"}, "m", r"^(cabo|fio|condutor)\b.*(alimentador|0[,.]6 ?/ ?1|epr|hepr|xlpe|1 ?kv)", r"cobre nu|utp|coaxial", None),
    ("cab.circuito_m", {"CABOS", "ELE"}, "m", r"^(cabo|fio|condutor)\b", r"alimentador|0[,.]6 ?/ ?1|epr|hepr|xlpe|1 ?kv|cobre nu|cordoalha|utp|coaxial|telefon|optic|cat ?[56]", None),
    # ── água fria / quente
    ("af.tubo_pex_m", {"AF"}, "m", r"^tubo.*(pex|multicamada|pe-?rt)|^pex|^pe-?rt", r"bainha|conduite", None),   # PE-RT = PE flexível (Obra D 03/11/2026)
    ("af.tubo_pvc_m", {"AF"}, "m", r"^tubo.*(soldavel|pvc|marrom)", r"esgoto|serie (normal|r)|cpvc", None),
    ("af.tubo_quente_m", {"AF"}, "m", r"^tubo.*(cpvc|ppr|cobre|aquatherm|agua quente)", None, None),
    ("af.conexoes_un", {"AF"}, "un", CONEX_AF, None, None),
    ("af.registros_un", {"AF"}, "un", r"^(base )?(de )?registro|^valvula (de )?(esfera|gaveta)", r"acabamento|canopla", None),
    ("af.hidrometros_un", {"AF"}, "un", r"^hidrometro", r"geral|concessionaria", None),
    # ── esgoto e pluvial
    ("hs.tubo_esgoto_m", {"HS"}, "m", r"^tubo.*(esgoto|serie (normal|reforcada|r\b))", r"concreto|soldavel|pead|dreno|corrugado", None),
    ("hs.tubo_d100_m", {"HS"}, "m", r"^tubo.*(esgoto|serie).*\b100 ?mm", None, None),
    ("hs.conexoes_un", {"HS"}, "un", CONEX_HS, None, None),
    # grelha avulsa é o topo de um ralo/caixa já contado (Obra A: 57 corpos + 57 grelhas = 57 pontos); "Grelha/Ralo" é ralo
    ("hs.ralos_caixas_un", {"HS"}, "un", r"^(ralo|caixa sifonada|corpo (de )?caixa sifonada|grelha ?/ ?ralo)", None, None),
    ("hs.dreno_ac_m", {"HS"}, "m", r"^tubo.*(dn ?2[05]|25 ?mm|20 ?mm|3/4)", r"concreto", r"dreno|ar[- ]condicionado|apd"),
    # ── PPCI e gás
    ("shp.tubo_m", {"PPCI"}, "m", r"^tubo", r"pex|multicamada|cobre", r"hidrante|shp|incendio|sprinkler|recalque"),
    ("shp.hidrantes_un", {"PPCI"}, "un", r"^(abrigo|caixa de incendio|hidrante)", r"recalque|placa|sinaliza|medidor|\bgas\b|glp|central de", None),   # abrigo de medidor de gás não é hidrante (Obra D 03/11/2026)
    ("ppci.extintores_un", {"PPCI"}, "un", r"^extintor", None, None),
    ("ppci.emergencia_un", {"PPCI"}, "un", r"^(luminaria|bloco autonomo|iluminacao de emergencia|ponto de iluminacao de emergencia)", r"placa", r"emergencia|iluminacao"),
    ("gas.tubo_m", {"PPCI"}, "m", r"^tubo|^pex", None, r"gas|glp|\bgn\b"),
    ("gas.pex_m", {"PPCI"}, "m", r"^tubo.*(pex|multicamada)|^pex", None, r"gas|glp|\bgn\b"),
]
POR_TORRE = ["spda.condutor_m", "shp.tubo_m", "gas.tubo_m"]   # dependem da torre e da altura: ÷ (torres × pavimentos)
RELACOES = [  # índice = numerador ÷ denominador (mesma obra)
    ("rel.cabo_por_eletroduto", "cab.total_m", "ele.eletroduto_m"),
    ("rel.cabo_circuito_por_eletroduto", "cab.circuito_m", "ele.eletroduto_m"),
    ("rel.af_conexoes_por_m", "af.conexoes_un", "af.tubo_total_m"),
    ("rel.hs_conexoes_por_m", "hs.conexoes_un", "hs.tubo_esgoto_m"),
    ("rel.shp_tubo_por_hidrante", "shp.tubo_m", "shp.hidrantes_un"),
    ("rel.alimentador_sobre_cabo", "cab.alimentador_m", "cab.total_m"),
]


def un_tipo(u):
    u = norm(u).rstrip(".")
    if u in UN_M: return "m"
    if u in UN_PC: return "un"
    return u


UN_PECA = {"br", "barra", "barras", "vara", "varas", "vr", "rolo", "rl", "rolos"}


def comprimento_peca(desc, u):
    """Metros por barra/vara/rolo: o que a descrição diz ("6 m", "x 100 m") ou o padrão de compra."""
    m = re.search(r"(\d+(?:[.,]\d+)?)\s?m(?:etros)?\b", norm(desc))
    if m: return float(m.group(1).replace(",", "."))
    d = norm(desc)
    if u.startswith("r"): return 50.0 if re.search(r"corrugad|eletroduto|flexivel", d) and "cabo" not in d else 100.0
    if u.startswith("v") or "eletroduto" in d: return 3.0
    return 6.0


def metros_de(x):
    """Quantidade em metros quando a linha é comprada por barra/vara/rolo (tubo, eletroduto, cabo); senão None."""
    u = norm(x.get("unid")).rstrip(".")
    if u in UN_PECA and re.search(r"tubo|eletroduto|cabo|fio|pex", norm(x.get("descricao"))):
        return comprimento_peca(x.get("descricao"), u)
    return None


def casa(regra, disc, desc, unid, secao):
    nome, discs, un, inc, exc, sec = regra
    u = un_tipo(unid)
    if u in UN_PECA and re.search(r"tubo|eletroduto|cabo|fio|pex", norm(desc)): u = "m"
    if disc not in discs or u != un: return False
    d, s = norm(desc), norm(secao)
    nome = re.sub(r"^ref\.? ?projeto:? ?", "", d.split("(")[0]).strip()
    if not re.search(inc, nome): return False
    if exc and re.search(exc, d): return False
    if sec and not re.search(sec, s + " " + d): return False
    return True


def modulos(desc, palavra):
    """Conjunto com vários módulos: "Conj. c/ 2 Tomada … + 1 Tomada 20A" → 3. Sem número explícito → 1."""
    ns = re.findall(r"(\d+)\s*" + palavra, norm(desc))
    return sum(int(n) for n in ns) if ns else 1


MODULOS = {"ele.tomadas_un": "tomada", "ele.interruptores_un": "interruptor"}


def qtd_de(x, campo="qtd"):
    try: q = float(x.get(campo) or 0)
    except (TypeError, ValueError): return 0.0
    # só a lista consolidada vem em barra/vara/rolo (compra, com perda e arredondamento); a coluna da prancha nas
    # bases (pavimento tipo, "qtd_uma_repeticao") já está em metros, mesmo com a unidade "br" da linha
    k = metros_de(x) if campo == "qtd" else None
    return q * k if k else q


def somar(itens, campo="qtd", disc_ficha=None):
    tot = {r[0]: 0.0 for r in REGRAS}; usados = {r[0]: [] for r in REGRAS}
    itens = [x for x in itens if not x.get("duplicado_em")]   # a ficha marca o que repete outra planilha
    tem_memorial = any(disc_de(x.get("disciplina") or disc_ficha) == "CABOS" for x in itens)
    for x in itens:
        disc = disc_de(x.get("disciplina") or disc_ficha)
        for r in REGRAS:
            if r[0].startswith("cab.") and tem_memorial and disc != "CABOS": continue   # cabos de UMA fonte
            sec = " ".join(str(x.get(c) or "") for c in ("secao", "sistema", "subdisciplina")) + " " + disc_especifica(x.get("disciplina"))
            if casa(r, disc, x.get("descricao"), x.get("unid"), sec):
                k = modulos(x.get("descricao"), MODULOS[r[0]]) if r[0] in MODULOS else 1
                tot[r[0]] += qtd_de(x, campo) * k; usados[r[0]].append(x)
    tot["af.tubo_total_m"] = tot["af.tubo_pex_m"] + tot["af.tubo_pvc_m"] + tot["af.tubo_quente_m"]
    return tot, usados


def disc_especifica(d):
    """Nome de disciplina só ajuda a separar telecom de elétrica quando cita uma coisa só ("Telecom, Elétrica e SPDA" não)."""
    n = norm(d)
    return "" if (re.search(r"telecom|comunica", n) and re.search(r"eletric", n)) else str(d or "")


def com_sub(blk, itens):
    """Itens do bloco herdam subdisciplina e disciplina do bloco (separa telecom de elétrica quando a seção não diz)."""
    sub = " ".join(str(blk.get(c) or "") for c in ("subdisciplina", "sistema")) + " " + disc_especifica(blk.get("disciplina"))
    return [dict(x, subdisciplina=(x.get("subdisciplina") or "") + " " + sub) for x in itens]


def indices_da_ficha(f):
    o = f["obra"]; un = o.get("unidades") or 0
    q, _ = somar(f.get("itens", []))
    ind = {}
    if un:
        for k, v in q.items():
            if v: ind[f"un.{k}"] = v / un
        rs = {}
        for x in f.get("itens", []):
            if x.get("duplicado_em"): continue
            dd = disc_de(x.get("disciplina")); dd = "ELETRICA" if dd in ("ELE", "CABOS") else dd   # cabos dentro ou fora
            try: rs[dd] = rs.get(dd, 0) + float(x.get("total") or 0)
            except (TypeError, ValueError): pass
        for d, v in rs.items():
            if v: ind[f"un.rs_{d.lower()}"] = v / un
        if sum(rs.values()): ind["un.rs_total_listas"] = sum(rs.values()) / un
        tot_rs = sum(rs.values())
        for d, v in rs.items():
            if v and tot_rs: ind[f"pct.rs_{d.lower()}"] = v / tot_rs
    if o.get("torres") and o.get("pavimentos_total"):
        tp = o["torres"] * o["pavimentos_total"]
        for k in POR_TORRE:
            if q.get(k): ind[f"torrepav.{k}"] = q[k] / tp
    for nome, a, b in RELACOES:
        if q.get(a) and q.get(b): ind[nome] = q[a] / q[b]
    # tipo.: andar tipo (uma repetição, com hall) ÷ aptos do andar, média entre torres/pranchas
    # apto.: UMA unidade, pelos blocos "unidade_tipo" e pelos cabos por tipo — média ponderada pelas unidades de cada tipo
    tipo, tipol = {}, {}
    # disciplina com blocos por unidade-tipo: o bloco do andar é só o hall → o apto vem dos blocos por unidade (apto.)
    por_unidade = {(b.get("disciplina"), b.get("subdisciplina")) for b in f.get("pavimento_tipo", []) if b.get("tipo") == "unidade_tipo"}
    for blk in f.get("pavimento_tipo", []):
        dsc = blk.get("disciplina")
        n = blk.get("aptos_no_pavimento") or 0
        if blk.get("tipo") == "unidade_tipo":
            t = blk.get("tipo_apartamento") or blk.get("titulo_coluna") or "?"
            qt, _ = somar(com_sub(blk, blk.get("itens", [])), "qtd_uma_repeticao", dsc)
            d = tipol.setdefault(t, {"n": blk.get("unidades_do_tipo") or blk.get("repeticoes") or 1, "q": {}})
            for k, v in qt.items():
                if v: d["q"][k] = d["q"].get(k, 0) + v
            continue
        for t, pt in (blk.get("por_tipo_apartamento") or {}).items():   # cabos por tipo dentro do andar (ObraM)
            nu = pt.get("unidades_no_pavimento") or 0
            if not nu: continue
            qt, _ = somar(pt.get("itens", []), "qtd_uma_repeticao", dsc)
            d = tipol.setdefault(t, {"n": (blk.get("unidades_do_tipo_na_obra") or {}).get(t) or nu, "q": {}, "_cab": []})
            d.setdefault("_cab", []).append({k: v / nu for k, v in qt.items() if v})
        rotulo = norm(" ".join(str(blk.get(c) or "") for c in ("pavimento", "titulo_coluna", "prancha")))
        if (n and blk.get("tipo") in (None, "pavimento_tipo", "pavimento") and not blk.get("por_tipo_apartamento")
                and "ajuste" not in rotulo and not re.search(r"^terreo|\bterreo\b(?!.*tipo)", rotulo)
                and (dsc, blk.get("subdisciplina")) not in por_unidade):
            # colunas da MESMA prancha com as MESMAS repetições (principal + legenda, Obra V) somam; outra prancha ou outro
            # grupo de andares (ObraM: 2º–3º ×2 e 4º ×1) faz média
            chave = (dsc, blk.get("subdisciplina"), blk.get("sistema"), blk.get("torre"), str(blk.get("prancha")), blk.get("repeticoes"))
            qt, _ = somar(com_sub(blk, blk.get("itens", [])), "qtd_uma_repeticao", dsc)
            acc = tipo.setdefault(chave, {"n": n, "q": {}})
            for k, v in qt.items():
                if v: acc["q"][k] = acc["q"].get(k, 0) + v
    porind = {}
    for acc in tipo.values():
        for k, v in acc["q"].items(): porind.setdefault(k, []).append(v / acc["n"])
    for k, vs in porind.items():
        ind[f"tipo.{k}"] = statistics.mean(vs)
    tipologias = {}
    for t, d in tipol.items():
        q1 = dict(d["q"])
        for k in {k for c in d.get("_cab", []) for k in c}:   # média dos andares em que o tipo aparece
            q1[k] = statistics.mean(c[k] for c in d["_cab"] if k in c)
        tipologias[t] = {"unidades": d["n"], "indices": q1}
    for k in {k for d in tipologias.values() for k in d["indices"]}:
        ws = [(d["indices"][k], d["unidades"]) for d in tipologias.values() if k in d["indices"]]
        ind[f"apto.{k}"] = sum(v * w for v, w in ws) / sum(w for _, w in ws)
    ind["_tipologias"] = tipologias
    return ind, q


def carregar():
    out = []
    for n in sorted(os.listdir(FICHAS)):
        if n.endswith(".json") and not n.startswith("_"):
            f = json.load(open(os.path.join(FICHAS, n)))
            out.append(f)
    return out


def grupo(o):
    u = norm(o.get("uso"))
    if "verba" in u or "orcamento" in u: return "orçamento por verbas"
    if "viario" in u or "lotea" in u: return "viário"
    if "casa" in u or "residencia unifamiliar" in u: return "casa"
    if "retrofit" in u or "existente" in u: return "retrofit"
    if "kit" in u: return "kit"
    return "residencial vertical"


def curadoria():
    c = os.path.join(BASE, "curadoria.yaml")
    if not os.path.exists(c): return {}
    import yaml
    return yaml.safe_load(open(c)) or {}


def calcular():
    fs = carregar(); tab = {}; cur = curadoria()
    for f in fs:
        cu = cur.get(f["obra"]["slug"]) or {}
        for campo in ("unidades", "pavimentos_total", "uso"):
            if cu.get(campo): f["obra"][campo] = cu[campo]
        ind, _ = indices_da_ficha(f)
        tipologias = ind.pop("_tipologias", {})
        regras = dict((cur.get("_todas") or {}).get("ignorar") or {}); regras.update(cu.get("ignorar") or {})
        fora = {k: m for k in ind for pad, m in regras.items() if re.search(pad, k)}
        ind = {k: v for k, v in ind.items() if k not in fora}
        tab[f["obra"]["slug"]] = {"grupo": grupo(f["obra"]), "obra": f["obra"], "indices": ind,
                                  "observacoes": f.get("observacoes", []), "ignorados": fora,
                                  "tipologias": tipologias}
    json.dump(tab, open(os.path.join(BASE, "indices.json"), "w"), ensure_ascii=False, indent=1)
    return tab


def faixa(vals):
    vs = sorted(vals)
    return {"n": len(vs), "min": vs[0], "mediana": statistics.median(vs), "max": vs[-1]}


def status(v, fx):
    if fx["n"] < 2: return "referência única"
    tol = 0.15 + 0.25 / fx["n"]   # faixa mais larga quando há poucas obras (2 → ±27 %, 4 → ±21 %, 8 → ±18 %)
    if fx["min"] * (1 - tol) <= v <= fx["max"] * (1 + tol): return "ok"
    r = v / fx["mediana"] if fx["mediana"] else float("inf")
    return "CRÍTICO" if (r < 0.5 or r > 2.0) else "atenção"


def rotulo(st, v, fx):
    """«ok» dentro da faixa; «ok (tol. ±x %)» quando passa só pela tolerância (Obra P2, validação de 28/11/2026: a guarda
    imprimia «ok» para valor até ~20 % fora da faixa, e quem lia não via o desvio)."""
    if st != "ok": return st
    if v > fx["max"]: return f"ok (tol. +{(v / fx['max'] - 1) * 100:.0f} %)"
    if v < fx["min"]: return f"ok (tol. −{(1 - v / fx['min']) * 100:.0f} %)"
    return st


def guardar(caminho):
    alvo = json.load(open(caminho)); slug = alvo["obra"]["slug"]
    tab = calcular(); g = grupo(alvo["obra"])
    cur = curadoria(); cu = cur.get(slug) or {}
    for campo in ("unidades", "pavimentos_total", "uso"):
        if cu.get(campo): alvo["obra"][campo] = cu[campo]
    ind, _ = indices_da_ficha(alvo); ind.pop("_tipologias", None)
    glob_ = (cur.get("_todas") or {}).get("ignorar") or {}
    ind = {k: v for k, v in ind.items() if not any(re.search(p_, k) for p_ in glob_)}
    refs = {s: t for s, t in tab.items() if s != slug and t["grupo"] == g}
    linhas = []
    for k in sorted(ind):
        vals = {s: t["indices"][k] for s, t in refs.items() if k in t["indices"]}
        if not vals: continue
        fx = faixa(vals.values()); st = status(ind[k], fx)
        if st in ("CRÍTICO", "atenção"):
            for pad, motivo in (cu.get("explicado") or {}).items():
                if re.search(pad, k): st = "explicado"; vals = dict(vals, **{"→ " + motivo[:90]: float("nan")}); break
        linhas.append((st, k, ind[k], fx, vals))
    ordem = {"CRÍTICO": 0, "atenção": 1, "explicado": 2, "ok": 3, "referência única": 4}
    linhas.sort(key=lambda x: (ordem[x[0]], x[1]))
    print(f"GUARDA DE ÍNDICES · {alvo['obra'].get('nome', slug)} · grupo {g} · {len(refs)} obras de referência")
    for st, k, v, fx, vals in linhas:
        ref = " · ".join(f"{s} {x:,.2f}" if x == x else s for s, x in sorted(vals.items(), key=lambda a: (a[1] != a[1], a[1])))
        print(f"[{rotulo(st, v, fx):^16}] {k:<34} {v:>12,.2f}   faixa {fx['min']:,.2f}–{fx['max']:,.2f} (mediana {fx['mediana']:,.2f})   {ref}")
    n = sum(1 for x in linhas if x[0] in ("CRÍTICO", "atenção"))
    print(f"\n{n} índice(s) fora da faixa: investigar ANTES de entregar (escopo diferente? item faltando ou em dobro? unidade?).")


ROTULO = {  # leitura humana dos índices no painel
    "un.": "por unidade (obra inteira)", "tipo.": "por apto no andar tipo (com hall)", "apto.": "por unidade isolada",
    "torre.": "por torre", "rel.": "relação", "pct.": "participação no R$",
}


def painel():
    tab = calcular(); grupos = {}
    for s_, t in tab.items(): grupos.setdefault(t["grupo"], []).append(s_)
    L = ["# Painel de índices de levantamento", "",
         "Gerado por `scripts/indices-levantamento.py painel`. Faixa = mín–máx das obras do grupo;",
         "índices com uma só obra são referência, não faixa. Curadoria (o que não vale e por quê) em `curadoria.yaml`.", ""]
    for g, obras in sorted(grupos.items()):
        L += [f"## {g} ({len(obras)} obras)", ""]
        L.append("| obra | unidades | torres | pavimentos | padrão | preços | observações principais |")
        L.append("|---|---|---|---|---|---|---|")
        for s_ in obras:
            o = tab[s_]["obra"]
            obs = "; ".join(str(x) for x in tab[s_]["observacoes"][:2])[:180]
            L.append(f"| {s_} | {o.get('unidades')} | {o.get('torres')} | {o.get('pavimentos_por_torre') or o.get('pavimentos_tipo')} | "
                     f"{o.get('padrao')} | {o.get('data_precos')} | {obs} |")
        ks = sorted({k for s_ in obras for k in tab[s_]["indices"]})
        if not ks: continue
        L += ["", "| índice | n | mín | mediana | máx | " + " | ".join(obras) + " |", "|---" * (5 + len(obras)) + "|"]
        for k in ks:
            vals = {s_: tab[s_]["indices"][k] for s_ in obras if k in tab[s_]["indices"]}
            fx = faixa(vals.values()); fm = (lambda v: f"{v:,.2f}" if abs(v) < 100 else f"{v:,.0f}")
            L.append(f"| {k} | {fx['n']} | {fm(fx['min'])} | {fm(fx['mediana'])} | {fm(fx['max'])} | "
                     + " | ".join(fm(vals[s_]) if s_ in vals else "—" for s_ in obras) + " |")
        tips = [(s_, t, d) for s_ in obras for t, d in tab[s_].get("tipologias", {}).items()]
        if tips:
            L += ["", "**Por tipo de unidade** (uma unidade):", "", "| obra | tipo | unidades | índices |", "|---|---|---|---|"]
            for s_, t, d in tips:
                L.append(f"| {s_} | {t[:40]} | {d['unidades']} | " + " · ".join(f"{k} {v:,.1f}" for k, v in sorted(d['indices'].items())) + " |")
        L.append("")
    open(os.path.join(BASE, "PAINEL-INDICES.md"), "w").write("\n".join(L))
    return os.path.join(BASE, "PAINEL-INDICES.md")


def itens(slug, indice):
    f = json.load(open(os.path.join(FICHAS, f"{slug}.json")))
    base = indice.split(".", 1)[1] if indice.startswith(("un.", "tipo.", "torrepav.", "apto.")) else indice
    _, us = somar(f.get("itens", []))
    for x in us.get(base, []):
        print(f"{qtd_de(x):>12,.2f} {x.get('unid', ''):<4} {x.get('disciplina', '')[:14]:<14} {str(x.get('descricao'))[:90]}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "calcular"
    if cmd == "calcular":
        t = calcular(); print(f"{len(t)} obras → {os.path.join(BASE, 'indices.json')}")
    elif cmd == "painel": print(painel())
    elif cmd == "guardar": guardar(sys.argv[2])
    elif cmd == "itens": itens(sys.argv[2], sys.argv[3])
    else: raise SystemExit(__doc__)
