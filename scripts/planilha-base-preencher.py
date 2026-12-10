"""Preenche uma PLANILHA BASE do operador (xlsx) com um levantamento novo, editando o XML do próprio arquivo: formatação,
logo, caixas de texto do cabeçalho, larguras, painéis e impressão ficam idênticos; mudam os textos e as linhas de dados.

Origem: levantamento completo do Obra A (ConstrutoraC), 15/10/2026 — "as planilhas que você usará serão as que já tem como base;
só alterar o conteúdo". Generaliza o escritor de viario-planilha.py (que era preso a um modelo).

Toda aba de levantamento das bases segue o mesmo desenho: linha 1 = faixa do logo; linhas de cabeçalho (rótulo, código
da folha, descrição, MULTIPLICADOR); colunas fixas (descrição, unid., qtde. — e, no PPCI, código antes); depois UMA COLUNA
POR FOLHA (prancha), com quantidade de UMA repetição; a qtde. total é fórmula: Σ(folha × multiplicador), e tubo em barra
ROUNDUP(Σ/6 × 1,05). O número de colunas de folha do modelo é mantido (as que sobram ficam em branco, com o estilo);
as linhas de seção e de item copiam o estilo de linhas-modelo do próprio arquivo (itens alternam dois estilos).

Uso: planilha-base-preencher.py SPEC.json
SPEC = {
  "modelo": "...xlsx", "saida": "...xlsx",
  "textos": [["Obra S", "Construtora V Obra A"], ...],            # troca nas caixas de texto (drawings) e em strings fixas
  "levantamento": [{
      "xml": "xl/worksheets/sheet4.xml", "c0": "D", "cN": "AB",
      "cols": {"codigo": null, "desc": "A", "unid": "B", "qtd": "C"},
      "cab": {"3": "codigo", "5": "titulo", "6": "mult"},           # linha → papel (as demais linhas do cabeçalho ficam)
      "mult_linha": 6, "primeira": 7, "modelo_secao": 7, "modelos_item": [8, 9], "mesclar_secao": "A:C",
      "folhas": [{"codigo": "PJA-HID-PE-004", "titulo": "Tipo - Torre A (2º ao 6º)", "mult": 5}, ...],
      "secoes": [{"titulo": "PEX", "itens": [{"desc": "...", "unid": "m", "calc": "barra|soma", "codigo": "",
                                                "qtd": [12.3, null, ...]}]}]}],
  "consolidada": {...} (opcional; ver consolidar()), "listas": [...] (opcional, linhas de texto: considerações etc.)
  Itens da consolidada aceitam "extra_txt": {"I": "texto"} e "extra_num": {"E": 12.5} (ObraM, 18/10/2026): texto/número por
  item numa coluna (família de material, preço unitário); "estilo_extra_txt": "disciplina" usa o estilo da coluna de
  disciplina. O preenchedor NÃO sobrescreve a saída: quem chama deve PARAR se o arquivo não foi gerado (R31.18).
}
Saída: o xlsx novo + `<saida>.linhas.json` com a linha de cada item (para a lista consolidada e para o mapeamento).
"""
import json, math, re, sys, zipfile
from xml.sax.saxutils import escape


DEPOIS_MESCLAS = re.compile(r"<(?:phoneticPr|conditionalFormatting|dataValidations|hyperlinks|printOptions|pageMargins|pageSetup|headerFooter|rowBreaks|colBreaks|customProperties|cellWatches|ignoredErrors|smartTags|drawing|legacyDrawing|legacyDrawingHF|drawingHF|picture|oleObjects|controls|webPublishItems|tableParts|extLst)[ >/]")


def gravar_mesclas(x, merges):
    """Reescreve <mergeCells> na posição do esquema. Sem mescla, o elemento sai: <mergeCells> vazio é inválido no
    formato e o Excel só abre o arquivo "reparando" (a reparação apagava a formatação da aba de considerações)."""
    x = re.sub(r'<mergeCells[^>]*/>|<mergeCells[^>]*>.*?</mergeCells>', "", x, flags=re.S)
    if not merges: return x
    mc = f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in merges) + "</mergeCells>"
    ini = x.find("</sheetData>")
    m = DEPOIS_MESCLAS.search(x, ini if ini >= 0 else 0)
    return x[:m.start()] + mc + x[m.start():] if m else x.replace("</worksheet>", mc + "</worksheet>")


def L(n):
    s = ""
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s


def N(col):
    n = 0
    for ch in col: n = n * 26 + ord(ch) - 64
    return n


def cel_xml(ref, st, txt=None, num=None, fml=None):
    s = f' s="{st}"' if st is not None else ""
    if fml is not None: return f'<c r="{ref}"{s}><f>{escape(fml)}</f></c>'
    if num is not None: return f'<c r="{ref}"{s}><v>{num}</v></c>'
    if txt is not None and txt != "": return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(str(txt))}</t></is></c>'
    return f'<c r="{ref}"{s}/>'


def linhas(x):
    """{nº: (atributos da <row>, {coluna: estilo})} das linhas do modelo."""
    out = {}
    for m in re.finditer(r'<row r="(\d+)"([^>]*?)(?:/>|>(.*?)</row>)', x, re.S):
        est = {}
        for c in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>.*?</c>)', m.group(3) or "", re.S):
            s = re.search(r's="(\d+)"', c.group(2)); est[c.group(1)] = s.group(1) if s else None
        out[int(m.group(1))] = (m.group(2), est, m.group(0))
    return out


def attrs_sem_r(a):
    return re.sub(r'\s*spans="[^"]*"', "", a).strip()


def row_xml(r, attrs, cells):
    a = attrs_sem_r(attrs)
    return f'<row r="{r}"{(" " + a) if a else ""}>' + "".join(cells) + "</row>"


def fmt_num(v):
    if v is None or v == "" or (isinstance(v, (int, float)) and abs(v) < 1e-9): return None
    if isinstance(v, str): return v
    return round(float(v), 2) if abs(v - round(v)) > 1e-9 else int(round(v))


def preencher_levantamento(x, cfg, linhas_saida):
    M = linhas(x)
    c0, cN = N(cfg["c0"]), N(cfg["cN"]); nf = cN - c0 + 1
    folhas = cfg["folhas"]
    if len(folhas) > nf: raise SystemExit(f"{cfg['xml']}: {len(folhas)} folhas para {nf} colunas do modelo")
    fcols = [L(c0 + i) for i in range(nf)]
    cols = cfg["cols"]; mult_r = cfg["mult_linha"]
    out = []
    # cabeçalho: linhas antes da primeira, com os textos das folhas trocados
    for r in sorted(k for k in M if k < cfg["primeira"]):
        at, est, raw = M[r]; papel = cfg["cab"].get(str(r))
        if not papel: out.append(raw); continue
        cells = []
        for col in sorted(est, key=N):
            ref = f"{col}{r}"
            if col in fcols:
                i = fcols.index(col)
                if i < len(folhas):
                    v = folhas[i].get(papel)
                    cells.append(cel_xml(ref, est[col], num=v) if papel == "mult" and isinstance(v, (int, float)) else cel_xml(ref, est[col], txt=v))
                else: cells.append(cel_xml(ref, est[col]))
            else:
                m_ = re.search(r'<c r="' + ref + r'"[^>]*?(?:/>|>.*?</c>)', raw, re.S); cells.append(m_.group(0) if m_ else cel_xml(ref, est[col]))
        out.append(row_xml(r, at, cells))
    merges = [m for m in re.findall(r'<mergeCell ref="([^"]+)"/>', x) if int(re.search(r'\d+', m.group(0) if hasattr(m, "group") else m).group(0)) < cfg["primeira"]]
    r = cfg["primeira"]; sec_at, sec_est, _ = M[cfg["modelo_secao"]]; its = [M[k] for k in cfg["modelos_item"]]
    soma = lambda rr: "+".join(f"{fc}{rr}*${fc}${mult_r}" for fc in fcols)
    for sec in cfg["secoes"]:
        cells = []
        for col in sorted(sec_est, key=N):
            cells.append(cel_xml(f"{col}{r}", sec_est[col], txt=sec["titulo"] if col == cols["desc"] else None))
        out.append(row_xml(r, sec_at, cells))
        if cfg.get("mesclar_secao"):
            a_, b_ = cfg["mesclar_secao"].split(":"); merges.append(f"{a_}{r}:{b_}{r}")
        r += 1
        for k, it in enumerate(sec["itens"]):
            at, est, _ = its[k % len(its)]; cells = []
            for col in sorted(set(est) | set(fcols) | {cols["desc"], cols["unid"], cols["qtd"]}, key=N):
                ref = f"{col}{r}"; st = est.get(col)
                if col == cols["desc"]: cells.append(cel_xml(ref, st, txt=it["desc"]))
                elif col == cols["unid"]: cells.append(cel_xml(ref, st, txt=it["unid"]))
                elif cols.get("codigo") and col == cols["codigo"]: cells.append(cel_xml(ref, st, txt=it.get("codigo", "")))
                elif col == cols["qtd"]:
                    f_ = f"ROUNDUP((({soma(r)})/6*1.05),0)" if it["calc"] == "barra" else soma(r)
                    cells.append(cel_xml(ref, st, fml=f_))
                elif col in fcols:
                    i = fcols.index(col); v = fmt_num(it["qtd"][i]) if i < len(it["qtd"]) else None
                    cells.append(cel_xml(ref, st, fml=v[1:]) if isinstance(v, str) and v.startswith("=") else cel_xml(ref, st, num=v))
                else: cells.append(cel_xml(ref, st))
            out.append(row_xml(r, at, cells))
            linhas_saida.append({"aba_xml": cfg["xml"], "linha": r, "desc": it["desc"], "unid": it["unid"], "secao": sec["titulo"]})
            r += 1
    fim = r - 1
    x = re.sub(r'<sheetData>.*?</sheetData>|<sheetData/>', lambda _: "<sheetData>" + "".join(out) + "</sheetData>", x, flags=re.S)
    x = gravar_mesclas(x, merges)
    x = re.sub(r'<dimension ref="[^"]*"/>', f'<dimension ref="A1:{cfg["cN"]}{fim}"/>', x)
    x = re.sub(r'<conditionalFormatting .*?</conditionalFormatting>', "", x, flags=re.S)   # regras do modelo apontam para linhas antigas
    return x, fim


def juntar_celulas(row, novas):
    """Acrescenta células a uma linha pronta: a nova substitui a de mesma coluna e a ordem por coluna é mantida (célula
    repetida ou fora de ordem faz o Excel recusar o arquivo — era o painel lateral da consolidada do Hidrossanitário)."""
    abre = re.match(r"<row\b[^>]*>", row).group(0); cel = {}
    for parte in (row[len(abre):], novas):
        for m_ in re.finditer(r'<c r="([A-Z]+)\d+"[^>]*?(?:/>|>.*?</c>)', parte, re.S): cel[m_.group(1)] = m_.group(0)
    return abre + "".join(cel[k] for k in sorted(cel, key=N)) + "</row>"


def consolidar(x, cfg):
    """Lista consolidada: mantém o painel do topo (linhas ≤ manter_ate, com as fórmulas reescritas pelas "trocas", que
    usam marcadores {ini} {fim} {total} {cat:N:ini} {cat:N:fim}); regenera categorias e itens com o estilo das
    linhas-modelo; quantidade = Σ SUMIF(descrição) nas abas de levantamento; preço em branco (o operador preenche)."""
    M = linhas(x); cols = cfg["cols"]; out = []; merges = []
    r = cfg["manter_ate"] + 1; cat_at, cat_est, _ = M[cfg["modelo_categoria"]]; its = [M[k] for k in cfg["modelos_item"]]
    mark = {}
    for ci, cat in enumerate(cfg["categorias"]):
        if cat.get("titulo") is not None:
            mark[f"cat:{ci}:tit"] = r
            ec = cfg.get("extra_cat", {})
            out.append(row_xml(r, cat_at, [cel_xml(f"{c}{r}", cat_est.get(c), fml=ec[c].replace("{r_1}", str(r - 1)).replace("{r}", str(r))) if c in ec else
                                           cel_xml(f"{c}{r}", cat_est.get(c), txt=cat["titulo"] if c == cols["desc"] else None) for c in sorted(set(cat_est) | set(ec), key=N)]))
            if cfg.get("mesclar_categoria"): a_, b_ = cfg["mesclar_categoria"].split(":"); merges.append(f"{a_}{r}:{b_}{r}")
            r += 1
        mark[f"cat:{ci}:ini"] = r
        for k, it in enumerate(cat["itens"]):
            at, est, _ = its[k % len(its)]; cells = []
            sumif = "+".join(f"SUMIF({f['aba']}!${f['desc']}$1:${f['desc']}$3000,${cols['desc']}{r},{f['aba']}!${f['qtd']}$1:${f['qtd']}$3000)" for f in cfg["fontes"])
            for c in sorted(set(est) | set(cols.values()) | set(cfg.get("extra_item", {})) | set(it.get("extra_txt", {})) | set(it.get("extra_num", {})), key=N):
                st = est.get(c); ref = f"{c}{r}"
                if c in it.get("extra_num", {}): cells.append(cel_xml(ref, st, num=it["extra_num"][c]))   # opcional: número por item (ex.: preço unitário)
                elif c in it.get("extra_txt", {}): cells.append(cel_xml(ref, est.get(cfg["cols"]["disciplina"]) if cfg.get("estilo_extra_txt") == "disciplina" else st, txt=it["extra_txt"][c]))   # opcional: texto por item (ex.: família)
                elif c == cols["desc"]: cells.append(cel_xml(ref, st, txt=it["desc"]))
                elif c == cols["unid"]: cells.append(cel_xml(ref, st, txt=it["unid"]))
                elif c == cols["qtd"]: cells.append(cel_xml(ref, st, fml=sumif))
                elif c == cols.get("total"): cells.append(cel_xml(ref, st, fml=f'IF({cols["preco"]}{r}="","",{cols["qtd"]}{r}*{cols["preco"]}{r})'))
                elif c == cols.get("disciplina"): cells.append(cel_xml(ref, st, txt=it.get("disciplina", "")))
                elif c in cfg.get("extra_item", {}): cells.append(cel_xml(ref, st, fml=cfg["extra_item"][c].replace("{r_1}", str(r - 1)).replace("{r}", str(r))))
                else: cells.append(cel_xml(ref, st))
            out.append(row_xml(r, at, cells)); r += 1
        mark[f"cat:{ci}:fim"] = r - 1
    mark["ini"] = cfg["manter_ate"] + 1; mark["fim"] = r - 1; mark["total"] = r
    out = [o.replace("{fim}", str(r - 1)).replace("{ini}", str(cfg["manter_ate"] + 1)) for o in out]
    tot_at, tot_est, tot_raw = M[cfg["modelo_total"]]
    cells = []
    for c in sorted(tot_est, key=N):
        m_ = re.search(r'<c r="' + c + str(cfg["modelo_total"]) + r'"[^>]*?(?:/>|>(.*?)</c>)', tot_raw, re.S)
        txt = re.search(r'<t[^>]*>(.*?)</t>', m_.group(1) or "") if m_ else None
        if c == cols.get("total") or c == cfg.get("col_total_geral", cols.get("total")):
            cells.append(cel_xml(f"{c}{r}", tot_est[c], fml=f"SUM({c}{mark['ini']}:{c}{mark['fim']})"))
        elif c == cols["desc"]: cells.append(cel_xml(f"{c}{r}", tot_est[c], txt=cfg.get("rotulo_total", "TOTAL GERAL")))
        else: cells.append(cel_xml(f"{c}{r}", tot_est[c]))
    out.append(row_xml(r, tot_at, cells))
    if cfg.get("mesclar_total"): a_, b_ = cfg["mesclar_total"].split(":"); merges.append(f"{a_}{r}:{b_}{r}")
    # painel lateral (dashboard F:G nas linhas do topo da lista, como no modelo do Hidrossanitário): as células dessas
    # colunas nas linhas manter_ate+1..painel_ate do modelo voltam nas mesmas linhas, com as trocas de faixa aplicadas
    if cfg.get("painel_cols"):
        pc = cfg["painel_cols"]; pa = cfg["painel_ate"]
        def troca(s):
            for a_, b_ in cfg.get("trocas", []):
                b2 = b_
                for k_, v_ in mark.items(): b2 = b2.replace("{" + k_ + "}", str(v_))
                s = s.replace(a_, b2)
            s = re.sub(r'(<c [^>]*>)(<f[^>]*>.*?</f>)<v>[^<]*</v>', r'\1\2', s, flags=re.S)
            if cfg.get("painel_iferror"): s = re.sub(r'<f>(.*?)</f>', lambda m_: f'<f>IFERROR({m_.group(1)},"—")</f>', s, flags=re.S)
            return s
        por_r = {int(re.search(r'<row r="(\d+)"', o).group(1)): i for i, o in enumerate(out)}
        for rr in range(cfg["manter_ate"] + 1, pa + 1):
            raw = M.get(rr, (None, None, ""))[2]
            cel = "".join(troca(m_.group(0)) for m_ in re.finditer(r'<c r="(' + "|".join(pc) + r')' + str(rr) + r'"[^>]*?(?:/>|>.*?</c>)', raw, re.S))
            if not cel: continue
            if rr in por_r:
                i_ = por_r[rr]; out[i_] = juntar_celulas(out[i_], cel)
            else:
                out.append(f'<row r="{rr}">{cel}</row>')
        out.sort(key=lambda o: int(re.search(r'<row r="(\d+)"', o).group(1)))
        for m_ in re.findall(r'<mergeCell ref="([^"]+)"/>', x):
            a0 = re.match(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', m_)
            if a0 and a0.group(1) in pc and cfg["manter_ate"] < int(a0.group(2)) <= pa: merges.append(m_)
        if r > pa: merges.append(f"{pc[0]}{pa + 1}:{pc[-1]}{r}")
    topo = [M[k][2] for k in sorted(M) if k <= cfg["manter_ate"]]
    topo_x = "".join(topo)
    for a_, b_ in cfg.get("trocas", []):
        b2 = b_
        for k_, v_ in mark.items(): b2 = b2.replace("{" + k_ + "}", str(v_))
        topo_x = topo_x.replace(a_, b2)
    # valores em cache das FÓRMULAS do modelo (Obra S) saem — recalcula ao abrir; texto fixo (string compartilhada) fica
    topo_x = re.sub(r'(<c [^>]*>)(<f[^>]*>.*?</f>|<f[^>]*/>)<v>[^<]*</v>', r'\1\2', topo_x, flags=re.S)
    x = re.sub(r'<sheetData>.*?</sheetData>', lambda _: "<sheetData>" + topo_x + "".join(out) + "</sheetData>", x, flags=re.S)
    mtopo = [m for m in re.findall(r'<mergeCell ref="([^"]+)"/>', x) if int(re.search(r'\d+', m).group(0)) <= cfg["manter_ate"]]
    allm = mtopo + merges
    x = gravar_mesclas(x, allm)
    x = re.sub(r'<dimension ref="[^"]*"/>', f'<dimension ref="A1:{cfg.get("ult_col", "E")}{r}"/>', x)
    x = re.sub(r'<conditionalFormatting .*?</conditionalFormatting>', "", x, flags=re.S)
    return x, mark


def listas_texto(x, cfg):
    """Tabelas de texto (CONSIDERAÇÕES · EXCLUSÕES, LISTA MESTRA): mantém as linhas ≤ manter_ate; depois, blocos na
    ordem de cfg["blocos"]: {"modelo": nº da linha-modelo (estilos/altura), "valores": {col: texto|num}, "altura": opc.,
    "mesclar": "B:C" opc.}. Linha-modelo alternada por bloco: "modelos": [r1, r2] e "linhas": [{col: valor}, ...]."""
    M = linhas(x); out = [M[k][2] for k in sorted(M) if k <= cfg["manter_ate"]]; merges = [m for m in re.findall(r'<mergeCell ref="([^"]+)"/>', x) if int(re.search(r'\d+', m).group(0)) <= cfg["manter_ate"]]
    r = cfg["manter_ate"] + 1
    for b in cfg["blocos"]:
        mods = b.get("modelos") or [b["modelo"]]
        linhas_b = b.get("linhas") or [b.get("valores", {})]
        for k, vals in enumerate(linhas_b):
            at, est, _ = M[mods[min(k, len(mods) - 1)] if b.get("primeiro_ultimo") else mods[k % len(mods)]]
            if b.get("primeiro_ultimo") and len(mods) >= 3:   # [primeiro, meio_a, meio_b, último]
                idx = 0 if k == 0 else (len(mods) - 1 if k == len(linhas_b) - 1 else 1 + (k % (len(mods) - 2)))
                at, est, _ = M[mods[idx]]
            if b.get("altura"): at = re.sub(r'ht="[\d.]+"', f'ht="{b["altura"](vals) if callable(b["altura"]) else b["altura"]}"', at)
            elif b.get("altura_por_texto"):
                col, por = b["altura_por_texto"]; h_ = max(b.get("altura_min", 24), 15 * math.ceil(len(str(vals.get(col, ""))) / por) + 9)
                cfg.setdefault("_quebrar", []).append(f"{col}{r}")
                at = re.sub(r'ht="[\d.]+"', f'ht="{h_}"', at) if 'ht="' in at else at + f' ht="{h_}" customHeight="1"'
            cells = []
            for c in sorted(set(est) | set(vals), key=N):
                v = vals.get(c)
                cells.append(cel_xml(f"{c}{r}", est.get(c), num=v) if isinstance(v, (int, float)) else cel_xml(f"{c}{r}", est.get(c), txt=v))
            out.append(row_xml(r, at, cells))
            if b.get("mesclar"): a_, b_ = b["mesclar"].split(":"); merges.append(f"{a_}{r}:{b_}{r}")
            r += 1
    x = re.sub(r'<sheetData>.*?</sheetData>', lambda _: "<sheetData>" + "".join(out) + "</sheetData>", x, flags=re.S)
    x = gravar_mesclas(x, merges)
    x = re.sub(r'<autoFilter ref="([A-Z]+)(\d+):([A-Z]+)\d+"', lambda m_: f'<autoFilter ref="{m_.group(1)}{m_.group(2)}:{m_.group(3)}{r - 1}"', x)
    return re.sub(r'<dimension ref="([A-Z]+\d+):([A-Z]+)\d+"/>', lambda m_: f'<dimension ref="{m_.group(1)}:{m_.group(2)}{r - 1}"/>', x)


def main():
    S = json.load(open(sys.argv[1]))
    z = zipfile.ZipFile(S["modelo"]); arq = {n: z.read(n) for n in z.namelist()}
    linhas_saida = []
    for cfg in S["levantamento"]:
        x, fim = preencher_levantamento(arq[cfg["xml"]].decode(), cfg, linhas_saida)
        arq[cfg["xml"]] = x.encode()
    for cfg in S.get("consolidadas", []):
        x, mark = consolidar(arq[cfg["xml"]].decode(), cfg)
        arq[cfg["xml"]] = x.encode(); print("consolidada:", cfg["xml"], mark.get("ini"), "→", mark.get("fim"))
        for xml2, trocas2 in cfg.get("trocas_outras", {}).items():   # outras abas que apontam para a consolidada (dashboard)
            y = arq[xml2].decode()
            for a_, b_ in trocas2:
                for k_, v_ in mark.items(): b_ = b_.replace("{" + k_ + "}", str(v_))
                y = y.replace(a_, b_)
            arq[xml2] = re.sub(r'(<c [^>]*>)(<f[^>]*>.*?</f>)<v>[^<]*</v>', r'\1\2', y, flags=re.S).encode()
    for cfg in S.get("textos_celula", []):   # [{"xml":..., "celulas": {"C6": "texto"}}]
        x = arq[cfg["xml"]].decode()
        for ref, t_ in cfg["celulas"].items():
            if isinstance(t_, (int, float)) or (isinstance(t_, str) and t_.startswith("=")):
                corpo = f"<f>{escape(t_[1:])}</f>" if isinstance(t_, str) else f"<v>{t_}</v>"
                x = re.sub(r'<c r="' + ref + r'"( s="\d+")?[^>]*?(?:/>|>.*?</c>)', lambda m_: f'<c r="{ref}"{m_.group(1) or ""}>{corpo}</c>', x, count=1, flags=re.S)
                continue
            x = re.sub(r'<c r="' + ref + r'"( s="\d+")?[^>]*?(?:/>|>.*?</c>)', lambda m_: f'<c r="{ref}"{m_.group(1) or ""} t="inlineStr"><is><t xml:space="preserve">{escape(t_)}</t></is></c>', x, count=1, flags=re.S)
        arq[cfg["xml"]] = x.encode()
    for cfg in S.get("listas_texto", []):   # tabelas de texto (considerações, lista mestra): ver listas_texto()
        arq[cfg["xml"]] = listas_texto(arq[cfg["xml"]].decode(), cfg).encode()
    # texto longo das listas: uma das linhas-modelo da base não quebra linha (o texto vazava da tabela e era cortado na
    # impressão) — essas células recebem uma cópia do estilo com quebra automática
    st = arq["xl/styles.xml"].decode(); mx = re.search(r'<cellXfs count="\d+">(.*?)</cellXfs>', st, re.S)
    xfs = re.findall(r'<xf\b[^>]*?(?:/>|>.*?</xf>)', mx.group(1), re.S); copia = {}
    def com_quebra(i):
        if i not in copia:
            xf = xfs[i]
            if 'wrapText="1"' in xf: copia[i] = i; return i
            xf2 = (re.sub(r"<alignment\b", '<alignment wrapText="1"', xf, count=1) if "<alignment" in xf else
                   xf[:-2] + '><alignment wrapText="1" vertical="center"/></xf>' if xf.endswith("/>") else
                   xf.replace("</xf>", '<alignment wrapText="1" vertical="center"/></xf>', 1))
            if "applyAlignment" not in xf2: xf2 = xf2.replace("<xf ", '<xf applyAlignment="1" ', 1)
            xfs.append(xf2); copia[i] = len(xfs) - 1
        return copia[i]
    for cfg in S.get("listas_texto", []):
        if not cfg.get("_quebrar"): continue
        x = arq[cfg["xml"]].decode()
        for ref in cfg["_quebrar"]:
            x = re.sub(r'<c r="' + ref + r'" s="(\d+)"', lambda m_: f'<c r="{ref}" s="{com_quebra(int(m_.group(1)))}"', x, count=1)
        arq[cfg["xml"]] = x.encode()
    if len(xfs) > len(re.findall(r'<xf\b[^>]*?(?:/>|>.*?</xf>)', mx.group(1), re.S)):
        arq["xl/styles.xml"] = (st[:mx.start()] + f'<cellXfs count="{len(xfs)}">' + "".join(xfs) + "</cellXfs>" + st[mx.end():]).encode()
    # textos fixos (caixas do cabeçalho em drawings, strings compartilhadas)
    for n in list(arq):
        if not (n.startswith("xl/drawings/drawing") or n == "xl/sharedStrings.xml") or not n.endswith(".xml"): continue
        t = arq[n].decode()
        for a_, b_ in S.get("textos", []): t = t.replace(escape(a_), escape(b_))
        arq[n] = t.encode()
    # extensões de módulos externos (consolidada etc.) são feitas por quem chama: aqui, só recálculo ao abrir
    wb = arq["xl/workbook.xml"].decode()
    wb = re.sub(r'<calcPr[^>]*/>', '<calcPr calcId="191029" fullCalcOnLoad="1"/>', wb) if "<calcPr" in wb else wb.replace("</workbook>", '<calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>')
    # comentários da base nas abas reescritas apontam para linhas que agora são outros itens (na Água Fria eram fontes de
    # preço de outro projeto): saem junto com o desenho VML deles
    for xml_ in {c["xml"] for k in ("levantamento", "consolidadas", "listas_texto") for c in S.get(k, [])}:
        rel_ = xml_.replace("worksheets/", "worksheets/_rels/") + ".rels"
        if rel_ not in arq: continue
        rs = arq[rel_].decode(); tira = re.findall(r'<Relationship [^>]*Type="[^"]*/(?:comments|vmlDrawing)"[^>]*/>', rs)
        if not tira: continue
        for t_ in tira:
            alvo_ = "xl/" + re.sub(r"^(\.\./)+", "", re.search(r'Target="([^"]+)"', t_).group(1))
            arq.pop(alvo_, None); rs = rs.replace(t_, "")
            arq["[Content_Types].xml"] = re.sub(r'<Override PartName="/%s"[^>]*/>' % re.escape(alvo_), "", arq["[Content_Types].xml"].decode()).encode()
        arq[rel_] = rs.encode(); arq[xml_] = re.sub(r"<legacyDrawing [^>]*/>", "", arq[xml_].decode()).encode()
    # área de impressão acompanha a última linha de cada aba (a do modelo cortava as linhas novas na impressão)
    rels_wb = arq["xl/_rels/workbook.xml.rels"].decode()
    abas = [re.search(r'Id="%s"[^>]*Target="([^"]+)"|Target="([^"]+)"[^>]*Id="%s"' % (rid, rid), rels_wb) for rid in re.findall(r'<sheet [^>]*r:id="([^"]+)"', wb)]
    abas = ["xl/" + (m_.group(1) or m_.group(2)).lstrip("/").removeprefix("xl/") for m_ in abas]
    def area(m_):
        dim = re.search(r'<dimension ref="[A-Z]+\d+:[A-Z]+(\d+)"', arq[abas[int(m_.group(1))]].decode())
        fim = max(int(m_.group(3)), int(dim.group(1))) if dim else int(m_.group(3))
        return f'{m_.group(0)[:m_.start(3) - m_.start(0)]}{fim}'
    reescritas = {c["xml"] for k in ("levantamento", "consolidadas", "listas_texto") for c in S.get(k, [])}
    wb = re.sub(r'<definedName name="_xlnm\.Print_Area" localSheetId="(\d+)"[^>]*>([^<]*?\$)(\d+)(?=</definedName>)',
                lambda m_: area(m_) if abas[int(m_.group(1))] in reescritas else m_.group(0), wb)
    arq["xl/workbook.xml"] = wb.encode()
    if "xl/calcChain.xml" in arq:
        arq.pop("xl/calcChain.xml")
        arq["xl/_rels/workbook.xml.rels"] = re.sub(r'<Relationship [^>]*calcChain[^>]*/>', "", arq["xl/_rels/workbook.xml.rels"].decode()).encode()
        arq["[Content_Types].xml"] = re.sub(r'<Override [^>]*calcChain[^>]*/>', "", arq["[Content_Types].xml"].decode()).encode()
    for n_, cont in S.get("substituir_xml", {}).items(): arq[n_] = cont.encode() if isinstance(cont, str) else cont
    import os
    if os.path.exists(S["saida"]): raise SystemExit(f"já existe: {S['saida']} — não sobrescrevo; gere outra revisão")
    with zipfile.ZipFile(S["saida"], "w", zipfile.ZIP_DEFLATED) as zo:
        for n in z.namelist():
            if n in arq: zo.writestr(n, arq[n])
    json.dump(linhas_saida, open(S["saida"] + ".linhas.json", "w"), ensure_ascii=False, indent=1)
    print("gravado:", S["saida"], "·", len(linhas_saida), "itens")


if __name__ == "__main__":
    main()
