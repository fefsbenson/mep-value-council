"""Integração de um levantamento completo nas 4 BASES de planilha da ConstrutoraC (Hidrossanitário, Água Fria, Telecom/Elétrica/SPDA,
Hidrantes e Gás) — lê os itens.json das frentes e gera as planilhas pelo `planilha-base-preencher.py` (mesmo design da base).

Origem: integrador do Obra A (obra-a/levantamento/integracao/integrar.py, 15/10/2026), promovido para a squad no Obra V
(19/10/2026, gap G12: "2ª obra na mesma base gera sem editar código"). O que é da OBRA (nome, cidade, caminhos, frentes,
textos de identificação, lista mestra, considerações, arquivos de cabos) vem do YAML; o que é da BASE (abas, colunas,
linhas-modelo, fórmulas do painel) fica aqui, porque as bases são as mesmas. Regressão: a config do Obra A gera as mesmas
especificações que o script original (`--so-spec` + diff dos spec-*.json).

Uso: levantamento-integrar-bases.py --config OBRA.yaml [--saida PASTA] [--rev R00] [--so HS,AF,ELE,PPCI] [--so-spec]
Contrato do itens.json: BRIEF-COMUM do levantamento (disciplina, sistema, prancha, folha_titulo, mult, item, unid, qtd, …).
O preenchedor NÃO sobrescreve: se a saída já existe ou não foi gerada, este script PARA (R31.18).
"""
import argparse, collections, glob, json, os, re, subprocess, sys

import yaml

def _marca_mod():
    """scripts/marca.py: nome e logo da marca configurada (/mvc-configurar-marca)."""
    import sys as _s
    _d = os.path.dirname(os.path.abspath(__file__))
    while _d != os.path.dirname(_d) and not os.path.exists(os.path.join(_d, 'marca.py')):
        _d = os.path.dirname(_d)
    if _d not in _s.path:
        _s.path.insert(0, _d)
    import marca
    return marca


EMPRESA = _marca_mod().nome_empresa()


SCR = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True); ap.add_argument("--saida"); ap.add_argument("--rev", default="R00")
ap.add_argument("--so", default="HS,AF,ELE,PPCI"); ap.add_argument("--so-spec", action="store_true", help="só grava os spec-*.json (regressão)")
a = ap.parse_args()
CFG = yaml.safe_load(open(a.config)); CDIR = os.path.dirname(os.path.abspath(a.config))


def caminho(p):
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(CDIR, p))


OB = CFG["obra"]; CM = CFG["caminhos"]
LEV = caminho(CM["levantamento"]); BASES = caminho(CM["bases"]); SPECS = caminho(CM.get("specs", "."))
SAIDA = a.saida or caminho(CM["saida"])
if not a.so_spec: os.makedirs(SAIDA, exist_ok=True)
NOME_OBRA = OB["nome"]; TEXTOS = CFG["textos"]
LM = json.load(open(caminho(CM["lista_mestra"])))
PASTA_LIMPAR = CFG.get("lista_mestra_pasta_limpar", [])
NOTA_PADRAO = "Este levantamento tem como objetivo fornecer os quantitativos para aquisição de materiais. Quantidades por prancha e por repetição; a lista de material do projeto foi usada só como conferência."
CONSID_PADRAO = "Quantidades medidas e contadas no desenho de cada prancha (uma repetição por coluna) e multiplicadas pelo número de repetições; a lista de material do projeto foi usada apenas como conferência."


def carregar(frente):
    p = os.path.join(LEV, frente, "itens.json")
    if not os.path.exists(p): print(f"  [aviso] {frente}: sem itens.json"); return []
    d = json.load(open(p))
    d = d if isinstance(d, list) else d.get("itens", [])
    fora = [x for x in d if x.get("mult") == 0 or float(x.get("qtd") or 0) == 0]   # mult 0 = só conferência
    if fora: print(f"  {frente}: {len(fora)} linhas só de conferência (mult 0 ou qtd 0) fora da planilha")
    return [x for x in d if x not in fora]


LIMPA = CFG.get("limpeza") or {}


def limpar(t, chave):
    """Textos que vão ao cliente: tira qualificador de local depois de " — " (item) e termos internos (R6.11, R27.55)."""
    t = str(t or "")
    if chave == "item" and LIMPA.get("cortar_travessao_item"): t = t.split(" — ")[0]
    for pad, rep in LIMPA.get("trocar", []): t = re.sub(pad, rep, t, flags=re.I)
    for pad in LIMPA.get("remover", []): t = re.sub(pad, "", t, flags=re.I)
    return re.sub(r"\s{2,}", " ", t).strip(" ;,·-—")


def de_frentes(fontes):
    """fontes: [{frente: X, disciplina_prefixo: [..]?}] → itens (filtro pelo começo da disciplina, minúsculo)."""
    out = []
    for f in fontes or []:
        f = f if isinstance(f, dict) else {"frente": f}
        it = carregar(f["frente"])
        pref = tuple(f.get("disciplina_prefixo") or ())
        if pref: it = [x for x in it if str(x.get("disciplina", "")).lower().startswith(pref)]
        excl = tuple(f.get("excluir_disciplina_prefixo") or ())
        if excl: it = [x for x in it if not str(x.get("disciplina", "")).lower().startswith(excl)]
        exi = tuple(f.get("excluir_item_prefixo") or ())   # ex.: ["cabo"] — cabos de alimentador vão pelo memorial de cabos (R31.17)
        if exi:
            fora_i = [x for x in it if str(x.get("item", "")).lower().startswith(exi)]
            if fora_i: print(f"  {f['frente']}: {len(fora_i)} linhas '{exi[0]}…' fora da planilha (vão pelo arquivo de cabos)")
            it = [x for x in it if x not in fora_i]
        if LIMPA:
            it = [dict(x, item=limpar(x.get("item"), "item"), sistema=limpar(x.get("sistema"), "sistema"),
                       folha_titulo=limpar(x.get("folha_titulo"), "folha")) for x in it]
        out += it
    return out


def norm_prancha(p):
    return re.sub(r"[_ ]", "-", str(p or "")).upper()


def titulo_folha(cod):
    for o in LM:
        if norm_prancha(o["codigo"]) == norm_prancha(cod) and not o["superada"]: return o["titulo"]
    return cod


def barra(it):
    u = str(it.get("unid", "")).lower(); d = str(it.get("item", "")).lower()
    return u in ("m",) and d.startswith("tubo") and not any(k in d for k in ("pex", "concreto", "pead", "aço", "aco", "cobre", "polietileno"))


def montar_aba(itens, xml, c0, cN, cols, cab, mult_linha, primeira, mod_secao, mods_item, mesclar, n_max, chave_secao="sistema"):
    """Agrupa os itens por (prancha, mult) → colunas; por seção (sistema) → linhas; item = (desc, unid)."""
    # coluna = (prancha, mult, título). Se passar da capacidade da base, os subtítulos da mesma folha ("Folha — detalhe X")
    # se juntam numa coluna (prancha, mult) — Obra V, isométricos por ambiente. No Obra A (cabe) as colunas ficam separadas.
    def chave(it, juntar):
        k = (norm_prancha(it.get("prancha")), int(it.get("mult") or 1))
        return k if juntar else k + (it.get("folha_titulo") or "",)
    juntar = len({chave(it, False) for it in itens}) > n_max
    tits = collections.OrderedDict()
    for it in itens: tits.setdefault(chave(it, juntar), collections.OrderedDict())[it.get("folha_titulo") or ""] = 1
    def tit_comum(ts):
        ts = list(ts)
        if len(ts) == 1: return ts[0]
        bases = {t.split(" — ")[0] for t in ts}
        return bases.pop() if len(bases) == 1 else ""
    folhas = [(k[0], k[1], tit_comum(v)) for k, v in tits.items()]
    folhas.sort(key=lambda k: (k[0], k[2]))
    idx = {chave_f: i for i, chave_f in enumerate((f[0], f[1]) if juntar else f for f in folhas)}
    if len(folhas) > n_max:
        raise SystemExit(f"{xml}: {len(folhas)} folhas > {n_max} colunas da base")
    secoes = collections.OrderedDict()
    for it in itens:
        sec = it.get(chave_secao) or it.get("disciplina") or "Geral"
        desc = it["item"]; unid = it["unid"]
        unid_s = "br" if barra(it) else unid
        key = (desc, unid_s)
        s = secoes.setdefault(sec, collections.OrderedDict())
        row = s.setdefault(key, {"desc": desc, "unid": unid_s, "calc": "barra" if unid_s == "br" else "soma", "qtd": [None] * len(folhas)})
        i = idx[chave(it, juntar)]
        row["qtd"][i] = round((row["qtd"][i] or 0) + float(it.get("qtd") or 0), 2)
    return {"xml": xml, "c0": c0, "cN": cN, "cols": cols, "cab": cab, "mult_linha": mult_linha, "primeira": primeira,
            "modelo_secao": mod_secao, "modelos_item": mods_item, "mesclar_secao": mesclar,
            "folhas": [{"codigo": f[0], "titulo": (f[2] or titulo_folha(f[0])) + (f" (×{f[1]})" if f[1] > 1 else ""), "mult": f[1]} for f in folhas],
            "secoes": [{"titulo": s, "itens": list(v.values())} for s, v in secoes.items()]}


def consid_blocos(consid, exclus, m_first, m_a, m_b, m_last, cab_exc, exc_first, exc_a, exc_b, exc_last, nota_r, col_n="B", col_t="C"):
    """cab_exc = [linha em branco, título EXCLUSÕES, filete, cabeçalho Nº/ITEM] do modelo."""
    return [{"modelos": [m_first, m_a, m_b, m_last], "primeiro_ultimo": True, "altura_por_texto": [col_t, 110], "altura_min": 24,
             "linhas": [{col_n: i + 1, col_t: t} for i, t in enumerate(consid)]},
            {"modelo": cab_exc[0], "valores": {}}, {"modelo": cab_exc[1], "valores": {col_n: "EXCLUSÕES"}, "mesclar": f"{col_n}:{col_t}"},
            {"modelo": cab_exc[2], "valores": {}, "mesclar": f"{col_n}:{col_t}"}, {"modelo": cab_exc[3], "valores": {col_n: "Nº", col_t: "ITEM EXCLUÍDO"}},
            {"modelos": [exc_first, exc_a, exc_b, exc_last], "primeiro_ultimo": True, "altura_por_texto": [col_t, 110], "altura_min": 30,
             "linhas": [{col_n: i + 1, col_t: t} for i, t in enumerate(exclus)]},
            {"modelo": nota_r - 1, "valores": {}},
            {"modelo": nota_r, "valores": {col_n: "NOTA", col_t: NOTA_PADRAO}}]


def pasta_limpa(p):
    for x in PASTA_LIMPAR: p = p.replace(x, "")
    return p


def lista_mestra_blocos(disciplinas, modelo_a, modelo_b, colmap):
    linhas = []
    for o in LM:
        if o["disciplina"] not in disciplinas: continue
        linhas.append({colmap["item"]: len(linhas) + 1, colmap["pacote"]: pasta_limpa(o["pasta"]), colmap["disciplina"]: o["disciplina"],
                       colmap["tipo"]: o.get("tipo", "Projeto Executivo"), colmap["codigo"]: o["codigo"], colmap["num"]: (re.findall(r"\d{3}", o["codigo"]) or [""])[-1],
                       colmap["titulo"]: o["titulo"] + (" (revisão superada — não usada)" if o["superada"] else ""), colmap["rev"]: o["revisao"], colmap["arquivo"]: o["arquivo"]})
    return [{"modelos": [modelo_a, modelo_b], "linhas": linhas}]


def consolidada_cat(cfgs_lev, fontes, modelo_cat, modelos_item, modelo_total, manter, cols, trocas, xml, mesclar_cat=None, disciplina_por_aba=None):
    cats = collections.OrderedDict(); vistos = set()
    for cfg in cfgs_lev:
        for s in cfg["secoes"]:
            c = cats.setdefault(s["titulo"], collections.OrderedDict())
            for it in s["itens"]:
                if (it["desc"], it["unid"]) in vistos: continue   # R31.21: uma linha por descrição
                vistos.add((it["desc"], it["unid"]))
                c.setdefault((it["desc"], it["unid"]), {"desc": it["desc"], "unid": it["unid"], "disciplina": (disciplina_por_aba or {}).get(cfg["xml"], "")})
    return {"xml": xml, "manter_ate": manter, "modelo_categoria": modelo_cat, "modelos_item": modelos_item, "modelo_total": modelo_total,
            "cols": cols, "fontes": fontes, "mesclar_categoria": mesclar_cat,
            "categorias": [{"titulo": t, "itens": sorted(v.values(), key=lambda x: x["desc"])} for t, v in cats.items()], "trocas": trocas}


def pos_xml(saida):
    """Depois do preenchedor: (1) absPath do modelo → pasta da entrega (R27.56: nada da obra-modelo no XML; R31.9: string
    inteira, sem re.sub com grupo); (2) opcional `remover_vinculos: true` (só com autorização do operador, R25.6/R31.10):
    tira externalLinks e nomes definidos com #REF!/[n]. Valida todo XML alterado."""
    import shutil, tempfile, zipfile
    from xml.dom import minidom
    win = CFG.get("caminho_windows_saida")
    rem = bool(CFG.get("remover_vinculos"))
    if not win and not rem: return
    zin = zipfile.ZipFile(saida); tmp = tempfile.mktemp(suffix=".xlsx"); zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    n_ext = n_dn = 0
    for it_ in zin.infolist():
        b = zin.read(it_.filename)
        if rem and it_.filename.startswith("xl/externalLinks/"): n_ext += 1; continue
        if it_.filename == "xl/workbook.xml":
            t = b.decode("utf8")
            if win:
                ini = t.find('<x15ac:absPath url="')
                if ini >= 0:
                    fim = t.find('"', ini + len('<x15ac:absPath url="'))
                    t = t[:ini] + '<x15ac:absPath url="' + win.replace("&", "&amp;") + t[fim:]
            if rem:
                antes = len(re.findall(r"<definedName ", t))
                t = re.sub(r"<definedName [^>]*>[^<]*(?:#REF!|\[\d+\])[^<]*</definedName>", "", t)
                n_dn = antes - len(re.findall(r"<definedName ", t))
                t = re.sub(r"<externalReferences>.*?</externalReferences>", "", t, flags=re.S).replace("<definedNames></definedNames>", "")
            minidom.parseString(t.encode("utf8")); b = t.encode("utf8")
        elif rem and it_.filename in ("xl/_rels/workbook.xml.rels", "[Content_Types].xml"):
            t = b.decode("utf8")
            t = re.sub(r'<Relationship [^>]*Type="[^"]*/externalLink"[^>]*/>', "", t)
            t = re.sub(r'<Override PartName="/xl/externalLinks/[^"]*"[^>]*/>', "", t)
            minidom.parseString(t.encode("utf8")); b = t.encode("utf8")
        zout.writestr(it_, b)
    zout.close(); zin.close(); shutil.move(tmp, saida)
    if rem: print(f"  vínculos removidos: {n_ext} partes externalLink, {n_dn} nomes definidos quebrados")


def gerar(spec, nome):
    p = os.path.join(SPECS, f"spec-{nome}.json"); json.dump(spec, open(p, "w"), ensure_ascii=False, indent=1)
    if a.so_spec: print("spec", nome); return
    if os.path.exists(spec["saida"]): raise SystemExit(f"PARADO: a saída já existe (não sobrescrevo): {spec['saida']}")
    r = subprocess.run(["python3", os.path.join(SCR, "planilha-base-preencher.py"), p], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[-800:])
    if r.returncode != 0 or not os.path.exists(spec["saida"]): raise SystemExit(f"PARADO: {nome} não foi gerado (R31.18)")
    pos_xml(spec["saida"])
    lj = spec["saida"] + ".linhas.json"   # auxiliar interno do preenchedor: não fica na pasta de entrega ao cliente
    if os.path.exists(lj):
        import shutil
        os.makedirs(os.path.join(SPECS, "linhas"), exist_ok=True); shutil.move(lj, os.path.join(SPECS, "linhas", os.path.basename(lj)))


def considerac(frentes):
    out = []
    for f in frentes:
        p = os.path.join(LEV, f, "consideracoes.json")
        if os.path.exists(p): out += json.load(open(p))
    return out


def arq(chave, rev):
    return os.path.join(SAIDA, CFG["arquivos"][chave].format(obra=NOME_OBRA, rev=rev))


def secoes_texto(secs, mod_sec, mods_item, mesclar_sec="B:C", col_n="B", col_t="C", emoji=None):
    """[(título da seção, [textos])] → blocos com numeração contínua."""
    blocos, n = [], 0
    for tit, txts in secs:
        v = {col_n: (emoji or {}).get(tit, ""), col_t: tit} if emoji else {col_n: tit}
        blocos.append({"modelo": mod_sec, "valores": v, **({"mesclar": mesclar_sec} if not emoji else {})})
        linhas = []
        for x in txts: n += 1; linhas.append({col_n: n, col_t: x})
        blocos.append({"modelos": mods_item, "altura_por_texto": [col_t, 115], "altura_min": 14.4, "linhas": linhas})
    return blocos


so = a.so.split(",")
PC = CFG["planilhas"]
CONSID = json.load(open(caminho(CM["consideracoes"]))) if CM.get("consideracoes") and os.path.exists(caminho(CM["consideracoes"])) else {}
ID = OB.get("linha_obra", f"Obra: {NOME_OBRA}  |  Cliente: {OB.get('cliente', '')}  |  {OB.get('cidade', '')}")

# ------------------------------------------------------------------ HIDROSSANITÁRIO
if "HS" in so:
    c = PC["HS"]
    lev = montar_aba(de_frentes(c["fontes"]), "xl/worksheets/sheet3.xml", "D", "Z", {"desc": "A", "unid": "B", "qtd": "C"},
                     {"3": "codigo", "5": "titulo", "6": "mult"}, 6, 7, 7, [8, 9], "A:C", 23)
    cons = consolidada_cat([lev], [{"aba": "'LEVANTAMENTO ·  HIDROSSANITÁRIO'", "desc": "A", "qtd": "C"}], 4, [4, 5], 188, 3,
                           {"desc": "A", "unid": "B", "qtd": "C", "preco": "D", "total": "E"},
                           [["E188", "E{total}"]] + [[f"{c_}4:{c_}187", f"{c_}{{ini}}:{c_}{{fim}}"] for c_ in "ACDE"], "xl/worksheets/sheet4.xml")
    cons.update(painel_cols=["F", "G"], painel_ate=46, painel_iferror=True, mesclar_total="A:D")
    cons["categorias"] = [{"titulo": None, "itens": sorted([i for c_ in cons["categorias"] for i in c_["itens"]], key=lambda x: x["desc"])}]
    consid = CONSID.get("HS", {}).get("consideracoes") or considerac(c.get("frentes_consideracoes", [])) or [CONSID_PADRAO]
    exclus = CONSID.get("HS", {}).get("exclusoes") or c.get("exclusoes_padrao", [])
    spec = {"modelo": os.path.join(BASES, CFG["bases"]["HS"]), "saida": arq("HS", a.rev), "textos": TEXTOS,
            "levantamento": [lev], "consolidadas": [cons],
            "listas_texto": [{"xml": "xl/worksheets/sheet2.xml", "manter_ate": 4,
                              "blocos": consid_blocos(consid, exclus, 5, 6, 7, 12, [14, 15, 16, 17], 18, 19, 20, 21, 23)},
                             {"xml": "xl/worksheets/sheet5.xml", "manter_ate": 4,
                              "blocos": lista_mestra_blocos(set(c["lista_mestra_disciplinas"]), 5, 6,
                                                            dict(item="A", pacote="B", disciplina="C", tipo="D", codigo="E", num="F", titulo="G", rev="H", arquivo="I"))}],
            "textos_celula": [{"xml": "xl/worksheets/sheet5.xml", "celulas": {"A2": f"{ID}  |  Projetos: {c['projetos_txt']}"}}]}
    gerar(spec, "HS")

# ------------------------------------------------------------------ ÁGUA FRIA
if "AF" in so:
    c = PC["AF"]
    if c.get("implantacao_fontes") is not None:
        impl = de_frentes(c["implantacao_fontes"]); torre = de_frentes(c["torre_fontes"])
    else:
        it = de_frentes(c["fontes"])
        impl = [x for x in it if re.search(c["implantacao_regex"], norm_prancha(x.get("prancha"))) or "IMPLANT" in str(x.get("folha_titulo", "")).upper()]
        torre = [x for x in it if x not in impl]
    lev3 = montar_aba(impl, "xl/worksheets/sheet3.xml", "D", "AB", {"desc": "A", "unid": "B", "qtd": "C"}, {"3": "codigo", "5": "titulo", "6": "mult"}, 6, 7, 7, [8, 9], "A:C", 25)
    lev4 = montar_aba(torre, "xl/worksheets/sheet4.xml", "D", "AB", {"desc": "A", "unid": "B", "qtd": "C"}, {"3": "codigo", "5": "titulo", "6": "mult"}, 6, 7, 7, [8, 9], "A:C", 25)
    lev5 = {"xml": "xl/worksheets/sheet5.xml", "c0": "D", "cN": "Z", "cols": {"desc": "A", "unid": "B", "qtd": "C"}, "cab": {"3": "codigo", "5": "titulo", "6": "mult"},
            "mult_linha": 6, "primeira": 7, "modelo_secao": 7, "modelos_item": [8, 9], "mesclar_secao": "A:C", "folhas": [],
            "secoes": [{"titulo": f"Esgoto, gordura, pluvial e dreno: ver o arquivo Levantamento - Hidrossanitário - {NOME_OBRA}", "itens": []}]}
    fontes = [{"aba": "'IMPLANTAÇÃO · ÁGUA FRIA'", "desc": "A", "qtd": "C"}, {"aba": "'TORRE · ÁGUA FRIA'", "desc": "A", "qtd": "C"}]
    cons = consolidada_cat([lev3, lev4], fontes, 18, [19, 20], 141, 17, {"desc": "A", "unid": "B", "qtd": "C", "preco": "D", "total": "E"}, [], "xl/worksheets/sheet6.xml", mesclar_cat=None)
    cats = [c_["titulo"] for c_ in cons["categorias"]]

    def soma_cat(*chaves):
        idx = [i for i, c_ in enumerate(cats) if any(k in c_.upper() for k in chaves)]
        return "+".join(f"SUM(E{{cat:{i}:ini}}:E{{cat:{i}:fim}})" for i in idx) or "0"
    pex = soma_cat("PEX")
    cons["trocas"] = [["<f>E141</f>", "<f>E{total}</f>"], ["SUM(E18:E121)", f"(SUM(E{{ini}}:E{{fim}})-({pex}))"], ["SUM(E122:E140)", pex],
                      ["C19:C140", "C{ini}:C{fim}"], ["SUM(E19:E70)", soma_cat("SOLD")], ["SUM(E72:E94)", soma_cat("PBA", "ESGOTO")],
                      ["SUM(E96:E98)", soma_cat("BOMBA", "RESERV")], ["SUM(E100:E121)", soma_cat("PPR")],
                      ["SUM(E123:E128)", soma_cat("PEX — CHICOTE", "PEX - CHICOTE", "PEX TUBO", "PEX")], ["SUM(E130:E140)", soma_cat("KIT")]]
    c_af = CONSID.get("AF", {"consideracoes": [CONSID_PADRAO], "exclusoes": c.get("exclusoes_padrao", [])})
    spec = {"modelo": os.path.join(BASES, CFG["bases"]["AF"]), "saida": arq("AF", a.rev), "textos": TEXTOS,
            "levantamento": [lev3, lev4, lev5], "consolidadas": [cons],
            "textos_celula": [{"xml": "xl/worksheets/sheet7.xml", "celulas": {"A4": f"{ID}  |  Projetos: {c['projetos_txt']}"}}],
            "listas_texto": [{"xml": "xl/worksheets/sheet7.xml", "manter_ate": 6,
                              "blocos": lista_mestra_blocos(set(c["lista_mestra_disciplinas"]), 7, 7,
                                                            dict(item="A", pacote="B", disciplina="B", tipo="C", codigo="D", num="E", titulo="F", rev="G", arquivo="H"))},
                             {"xml": "xl/worksheets/sheet2.xml", "manter_ate": 4,
                              "blocos": [{"modelos": [5, 6, 7, 8], "primeiro_ultimo": True, "altura_por_texto": ["C", 110], "altura_min": 30,
                                          "linhas": [{"B": i_ + 1, "C": x} for i_, x in enumerate(c_af["consideracoes"])]},
                                         {"modelo": 9, "valores": {}}, {"modelo": 10, "valores": {"B": "EXCLUSÕES"}, "mesclar": "B:C"}, {"modelo": 11, "valores": {}, "mesclar": "B:C"},
                                         {"modelo": 12, "valores": {"B": "Nº", "C": "ITEM EXCLUÍDO"}},
                                         {"modelos": [13], "altura_por_texto": ["C", 110], "altura_min": 30, "linhas": [{"B": i_ + 1, "C": x} for i_, x in enumerate(c_af["exclusoes"])]},
                                         {"modelo": 14, "valores": {}}, {"modelo": 15, "valores": {"B": "NOTA", "C": NOTA_PADRAO}}]}]}
    gerar(spec, "AF")

# ------------------------------------------------------------------ ELÉTRICA, TELECOM E SPDA (+ resumo dos cabos)
if "ELE" in so:
    c = PC["ELE"]
    it = de_frentes(c["fontes"]); it_sp = [x for x in de_frentes(c.get("spda_fontes", [])) if str(x.get("disciplina", "")).upper().startswith("SPDA")]
    tel = [x for x in it if "TEL" in norm_prancha(x.get("prancha")) or str(x.get("disciplina", "")).lower().startswith("tele")]
    ele = [x for x in it if x not in tel]
    cab = {"2": "codigo", "3": "titulo", "4": "mult"}
    l3 = montar_aba(tel, "xl/worksheets/sheet3.xml", "D", "AT", {"desc": "A", "unid": "B", "qtd": "C"}, cab, 4, 5, 5, [6, 7], None, 43)
    l4 = montar_aba(it_sp, "xl/worksheets/sheet4.xml", "D", "AT", {"desc": "A", "unid": "B", "qtd": "C"}, cab, 4, 5, 5, [7, 8], None, 43)
    l5 = montar_aba(ele, "xl/worksheets/sheet5.xml", "D", "AD", {"desc": "A", "unid": "B", "qtd": "C"}, cab, 4, 5, 5, [6, 7], None, 27)
    disc = {"xl/worksheets/sheet3.xml": "Telecomunicações", "xl/worksheets/sheet4.xml": "SPDA", "xl/worksheets/sheet5.xml": "Elétrica"}
    fontes = [{"aba": "'Levantamento · Telecom · Geral'", "desc": "A", "qtd": "C"}, {"aba": "'Levantamento · SPDA · Geral'", "desc": "A", "qtd": "C"},
              {"aba": "'Levantamento · Elétrico · Geral'", "desc": "A", "qtd": "C"}]
    cats = collections.OrderedDict(); vistos = set()
    for cfg in (l5, l3, l4):
        for s_ in cfg["secoes"]:
            tit = f"{disc[cfg['xml']].upper()} · {s_['titulo'].upper()}"
            c_ = cats.setdefault(tit, collections.OrderedDict())
            for i_ in s_["itens"]:
                if (i_["desc"], i_["unid"]) in vistos: continue   # R31.21: uma linha por descrição (SUMIF soma todas as abas)
                vistos.add((i_["desc"], i_["unid"]))
                c_.setdefault((i_["desc"], i_["unid"]), {"desc": i_["desc"], "unid": i_["unid"], "disciplina": disc[cfg["xml"]]})
    cats = collections.OrderedDict((k, v) for k, v in cats.items() if v)   # categoria que ficou vazia sai
    cons = {"xml": "xl/worksheets/sheet7.xml", "manter_ate": 2, "modelo_categoria": 3, "modelos_item": [4, 5], "modelo_total": 144, "ult_col": "H",
            "cols": {"desc": "A", "unid": "B", "qtd": "C", "disciplina": "D", "preco": "E", "total": "F"}, "fontes": fontes,
            "categorias": [{"titulo": t_, "itens": sorted(v.values(), key=lambda x: x["desc"])} for t_, v in cats.items()],
            "extra_cat": {"G": "A{r}"}, "extra_item": {"G": 'IF($B{r}="",$A{r},G{r_1})', "H": 'IF(OR($B{r}="",$F{r}=""),"",RANK($F{r},$F${ini}:$F${fim})+COUNTIF($F${ini}:$F{r},$F{r})-1)'},
            "trocas": []}
    nc = len(cats)
    tro = [["$C$4:$C$143", "$C${ini}:$C${fim}"], ["$B$3:$B$143", "$B${ini}:$B${fim}"], ["$D$4:$D$143", "$D${ini}:$D${fim}"], ["$E$4:$E$143", "$E${ini}:$E${fim}"],
           ["$G$4:$G$143", "$G${ini}:$G${fim}"], ["$H$4:$H$143", "$H${ini}:$H${fim}"], ["$A$4:$A$143", "$A${ini}:$A${fim}"], ["$F$4:$F$143", "$F${ini}:$F${fim}"],
           ["$F$144", "$F${total}"]]
    for i_, ref in enumerate(["$A$3<", "$A$14<", "$A$27<", "$A$31<", "$A$41<", "$A$58<", "$A$85<", "$A$105<", "$A$113<", "$A$115<", "$A$118<"]):
        tro.append([f"'Lista de Material · Consolidada'!{ref}", f"'Lista de Material · Consolidada'!$A${{cat:{i_}:tit}}<" if i_ < nc else '""<'])
    cons["trocas_outras"] = {"xl/worksheets/sheet8.xml": tro}
    # aba "Cabos · Parcial": resumo dos arquivos de cabos por bitola (A = alimentador, C = circuito; retorno à parte)
    soma = collections.defaultdict(float)
    for padrao in c.get("cabos_glob", []):
        for fpth in sorted(glob.glob(caminho(padrao))):
            for r_ in json.load(open(fpth)):
                if r_.get("informativo"): continue
                mu = r_.get("repeticoes", 1); tp = "A" if r_.get("tipo", "Alimentador") == "Alimentador" or "alimentador" in str(r_.get("grupo", "")).lower() else "C"
                soma[(tp, r_["fase_mm2"], "F")] += sum(r_.get("trechos_fase") or []) * mu
                soma[(tp, r_.get("neutro_mm2") or r_["fase_mm2"], "N")] += sum(r_.get("trechos_neutro") or []) * mu
                soma[(tp, r_.get("terra_mm2") or r_["fase_mm2"], "T")] += sum(r_.get("trechos_terra") or []) * mu
                for rr in (r_.get("retornos") or []): soma[(tp, r_.get("retorno_mm2") or r_["fase_mm2"], "R")] += sum(rr) * mu
    for padrao in c.get("sobras_glob", []):   # sobras (0,50 m por ponta de quadro) somadas e informadas — decisão do operador no ObraM
        for fpth in sorted(glob.glob(caminho(padrao))):
            for s_ in json.load(open(fpth)):
                fn = {"fase": "F", "neutro": "N", "terra": "T"}.get(s_.get("funcao"), "F")
                soma[("A", s_["mm2"], fn)] += float(s_["metros"]) * int(s_.get("repeticoes", 1))
    BITS = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240, 300]
    fora = sorted({k[1] for k in soma if k[1] not in BITS})
    if fora: raise SystemExit(f"PARADO: bitola fora da tabela da base: {fora}")
    cel = {}
    for base_r, tp in ((6, "A"), (27, "C")):
        for k_, b_ in enumerate(BITS):
            rr = base_r + k_
            for col, fn in (("B", "F"), ("C", "N"), ("D", "T")): cel[f"{col}{rr}"] = round(soma[(tp, b_, fn)], 1)
            cel[f"E{rr}"] = f"=B{rr}+C{rr}+D{rr}"
        sub = base_r + len(BITS)
        for col in "BCDE": cel[f"{col}{sub}"] = f"=SUM({col}{base_r}:{col}{sub - 1})"
    for k_, b_ in enumerate(BITS): cel[f"B{48 + k_}"] = round(soma[("C", b_, "R")] + soma[("A", b_, "R")], 1)
    cel["B64"] = "=SUM(B48:B63)"
    c_e = CONSID.get("ELE", {"secoes": [["GERAL", [CONSID_PADRAO, "Cabos: ver o Memorial de Levantamento de Cabos (resumo por bitola na aba Levantamento · Cabos)."]]],
                             "exclusoes": [["GERAL", c.get("exclusoes_padrao", ["Luminárias e lâmpadas (luminotécnico).", "Instalações provisórias.", "Componentes internos dos quadros."])]]})
    disc_lm = tuple(c["lista_mestra_disciplinas"])
    spec = {"modelo": os.path.join(BASES, CFG["bases"]["ELE"]), "saida": arq("ELE", a.rev), "textos": TEXTOS,
            "levantamento": [l3, l4, l5], "consolidadas": [cons],
            "textos_celula": [{"xml": "xl/worksheets/sheet6.xml", "celulas": cel},
                              {"xml": "xl/worksheets/sheet9.xml", "celulas": {"A2": OB["titulo"], "A3": f"{EMPRESA}   |   {sum(1 for o in LM if o['disciplina'] in disc_lm)} pranchas de {c['pranchas_txt']}"}}],
            "listas_texto": [{"xml": "xl/worksheets/sheet2.xml", "manter_ate": 4,
                              "blocos": secoes_texto(c_e["secoes"], 5, [8, 9]) + [{"modelo": 18, "valores": {}}, {"modelo": 19, "valores": {"B": "EXCLUSÕES"}, "mesclar": "B:C"},
                                         {"modelo": 20, "valores": {"B": "Itens não levantados:"}, "mesclar": "B:C"}, {"modelo": 21, "valores": {"B": "Nº", "C": "ITEM EXCLUÍDO"}}]
                                        + secoes_texto(c_e["exclusoes"], 22, [23, 24]) + [{"modelo": 33, "valores": {}},
                                         {"modelo": 34, "valores": {"B": "NOTA", "C": "Este levantamento tem como objetivo fornecer os quantitativos para aquisição de materiais."}}]},
                             {"xml": "xl/worksheets/sheet9.xml", "manter_ate": 5,
                              "blocos": [{"modelos": [6, 7], "linhas": [{"A": i_ + 1, "B": o["disciplina"], "C": o["codigo"], "D": o["titulo"] + (" (revisão superada — não usada)" if o["superada"] else ""), "E": o["revisao"], "F": o["arquivo"], "G": ""}
                                                                       for i_, o in enumerate([o for o in LM if o["disciplina"] in disc_lm])]}]}]}
    gerar(spec, "ELE")

# ------------------------------------------------------------------ PPCI (hidrantes, extintores, sinalização, emergência) e GÁS
if "PPCI" in so:
    c = PC["PPCI"]
    it = de_frentes(c["fontes"])
    gas = [x for x in it if any(k in str(x.get("sistema", "")).upper() for k in ("GÁS", "GAS", "GLP"))]   # pelo SISTEMA (ventilação permanente fica no PPCI, como no Obra A)
    ppci = [x for x in it if x not in gas]
    cab = {"2": "codigo", "3": "titulo", "4": "mult"}; cols = {"codigo": "A", "desc": "B", "unid": "C", "qtd": "D"}
    l3 = montar_aba(ppci, "xl/worksheets/sheet3.xml", "E", "T", cols, cab, 4, 5, 5, [6, 7], "B:D", 16)
    l4 = montar_aba(gas, "xl/worksheets/sheet4.xml", "E", "AG", cols, cab, 4, 5, 5, [5, 6], "B:D", 29)
    fontes = [{"aba": "PPCI", "desc": "B", "qtd": "D"}, {"aba": "GÁS", "desc": "B", "qtd": "D"}]
    cons = consolidada_cat([l3, l4], fontes, 3, [4, 5], 82, 2, {"desc": "A", "unid": "B", "qtd": "C", "preco": "D", "total": "E"}, [], "xl/worksheets/sheet5.xml")
    c_p = CONSID.get("PPCI", {"secoes": [["INCÊNDIO", [CONSID_PADRAO]], ["GÁS", c.get("consid_gas", [CONSID_PADRAO])]],
                              "exclusoes": [["GERAL", c.get("exclusoes_padrao", ["Enfiação do sistema de detecção e alarme."])]]})
    lm = [o for o in LM if o["disciplina"].startswith("PPCI")]
    celulas = {k: v.format(n=len(lm)) for k, v in c["celulas_lista_mestra"].items()}
    spec = {"modelo": os.path.join(BASES, CFG["bases"]["PPCI"]), "saida": arq("PPCI", a.rev), "textos": TEXTOS,
            "levantamento": [l3, l4], "consolidadas": [cons],
            "textos_celula": [{"xml": "xl/worksheets/sheet6.xml", "celulas": celulas}],
            "listas_texto": [{"xml": "xl/worksheets/sheet2.xml", "manter_ate": 4,
                              "blocos": secoes_texto(c_p["secoes"], 5, [6, 7], emoji={"INCÊNDIO": "🔥", "GÁS": "💧"}, col_n="B", col_t="C")
                                        + [{"modelo": 14, "valores": {}}, {"modelo": 15, "valores": {"B": "EXCLUSÕES"}}, {"modelo": 16, "valores": {"B": "Nº", "C": "DESCRIÇÃO"}}]
                                        + [{"modelos": [17], "linhas": [{"B": i_ + 1, "C": x} for i_, x in enumerate([x for _, xs in c_p["exclusoes"] for x in xs])]}, {"modelo": 18, "valores": {}}]},
                             {"xml": "xl/worksheets/sheet6.xml", "manter_ate": 8,
                              "blocos": [{"modelos": [9, 10], "linhas": [{"A": i_ + 1, "B": o["codigo"], "C": f"{i_ + 1:02d}/{len(lm):02d}", "D": o["titulo"], "E": "PPCI", "F": o.get("fase", "Executivo"), "G": o["revisao"]}
                                                                       for i_, o in enumerate(lm)]}]}]}
    gerar(spec, "PPCI")
print("ok")
