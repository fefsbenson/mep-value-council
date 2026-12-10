"""Confere as planilhas geradas por levantamento-integrar-bases.py, fora do Excel: para cada aba de levantamento recalcula
Σ(folha × multiplicador) de cada linha a partir das células e compara com Σ(qtd × mult) dos itens.json das frentes, pelos
MESMOS filtros da config (por descrição). Também confere a consolidada: cada descrição UMA vez (R31.21).
Origem: verificar.py do Obra A (frentes fixas no código), generalizado no Obra V (19/10/2026).
Uso: levantamento-verificar-bases.py --config OBRA.yaml [--pasta PASTA_DAS_PLANILHAS] [--rev R00]
Saída: linhas lidas, itens esperados × obtidos, divergências (> 2 %) e repetidas na consolidada. Exit 1 se houver divergência.
"""
import argparse, collections, glob, json, os, warnings

import openpyxl
import yaml

warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True); ap.add_argument("--pasta"); ap.add_argument("--rev", default="R00")
a = ap.parse_args(); CFG = yaml.safe_load(open(a.config)); CDIR = os.path.dirname(os.path.abspath(a.config))
cam = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(CDIR, p))
LEV = cam(CFG["caminhos"]["levantamento"]); PASTA = a.pasta or cam(CFG["caminhos"]["saida"])


import re
LIMPA = CFG.get("limpeza") or {}


def limpar(t, chave):   # MESMA limpeza do integrador (textos ao cliente)
    t = str(t or "")
    if chave == "item" and LIMPA.get("cortar_travessao_item"): t = t.split(" — ")[0]
    for pad, rep in LIMPA.get("trocar", []): t = re.sub(pad, rep, t, flags=re.I)
    for pad in LIMPA.get("remover", []): t = re.sub(pad, "", t, flags=re.I)
    return re.sub(r"\s{2,}", " ", t).strip(" ;,·-—")


def de_frentes(fontes):
    out = []
    for f in fontes or []:
        f = f if isinstance(f, dict) else {"frente": f}
        p = os.path.join(LEV, f["frente"], "itens.json")
        if not os.path.exists(p): continue
        it = json.load(open(p)); it = it if isinstance(it, list) else it.get("itens", [])
        it = [x for x in it if not (x.get("mult") == 0 or float(x.get("qtd") or 0) == 0)]
        pref = tuple(f.get("disciplina_prefixo") or ())
        if pref: it = [x for x in it if str(x.get("disciplina", "")).lower().startswith(pref)]
        excl = tuple(f.get("excluir_disciplina_prefixo") or ())
        if excl: it = [x for x in it if not str(x.get("disciplina", "")).lower().startswith(excl)]
        exi = tuple(f.get("excluir_item_prefixo") or ())
        if exi: it = [x for x in it if not str(x.get("item", "")).lower().startswith(exi)]
        if LIMPA: it = [dict(x, item=limpar(x.get("item"), "item")) for x in it]
        out += it
    return out


PC = CFG["planilhas"]
# (planilha, [(aba, linha do multiplicador, 1ª linha de dados, coluna da descrição, 1ª coluna de folha)], fontes)
ABAS = {"HS": [("LEVANTAMENTO ·  HIDROSSANITÁRIO", 6, 7, "A", 4)],
        "AF": [("IMPLANTAÇÃO · ÁGUA FRIA", 6, 7, "A", 4), ("TORRE · ÁGUA FRIA", 6, 7, "A", 4)],
        "ELE": [("Levantamento · Telecom · Geral", 4, 5, "A", 4), ("Levantamento · SPDA · Geral", 4, 5, "A", 4), ("Levantamento · Elétrico · Geral", 4, 5, "A", 4)],
        "PPCI": [("PPCI", 4, 5, "B", 5), ("GÁS", 4, 5, "B", 5)]}
CONS = {"HS": ("Lista de Material · Consolidada", "A"), "AF": None, "ELE": ("Lista de Material · Consolidada", "A"), "PPCI": None}
falhas = 0
for chave, abas in ABAS.items():
    c = PC.get(chave)
    if not c: continue
    fontes = (c.get("fontes") or []) + (c.get("implantacao_fontes") or []) + (c.get("torre_fontes") or []) + (c.get("spda_fontes") or [])
    esperado = collections.defaultdict(float)
    for x in de_frentes(fontes): esperado[x["item"]] += float(x["qtd"]) * int(x["mult"])
    arqs = glob.glob(os.path.join(PASTA, CFG["arquivos"][chave].format(obra=CFG["obra"]["nome"], rev=a.rev)))
    if not arqs: print(f"{chave}: planilha não encontrada em {PASTA}"); falhas += 1; continue
    wb = openpyxl.load_workbook(arqs[0]); obtido = collections.defaultdict(float); n = 0
    for aba, rm, r0, cdesc, c0 in abas:
        if aba not in wb.sheetnames: print(f"  {chave}: aba ausente {aba!r}"); continue
        ws = wb[aba]; mult = {cc: ws.cell(rm, cc).value for cc in range(c0, ws.max_column + 1)}
        for r in range(r0, ws.max_row + 1):
            d = ws[f"{cdesc}{r}"].value
            if not d: continue
            s = sum(float(ws.cell(r, cc).value) * float(mult[cc] or 0) for cc in range(c0, ws.max_column + 1)
                    if isinstance(ws.cell(r, cc).value, (int, float)) and isinstance(mult[cc], (int, float)))
            if s: obtido[d] += s; n += 1
    dif = [(d, esperado.get(d, 0), obtido.get(d, 0)) for d in set(esperado) | set(obtido)
           if abs(esperado.get(d, 0) - obtido.get(d, 0)) > 0.02 * max(1, esperado.get(d, 0))]
    rep = []
    if CONS.get(chave):
        aba, col = CONS[chave]
        if aba in wb.sheetnames:
            ws = wb[aba]; vistos = collections.Counter(ws[f"{col}{r}"].value for r in range(3, ws.max_row + 1)
                                                         if ws[f"{col}{r}"].value and ws[f"B{r}"].value)
            rep = [k for k, v in vistos.items() if v > 1]
    print(f"{chave}: linhas lidas {n} · itens esperados {len(esperado)} · obtidos {len(obtido)} · divergentes {len(dif)} · repetidas na consolidada {len(rep)}")
    for d, e, o in sorted(dif)[:30]: print(f"    {str(d)[:80]:80s} esperado {e:12.2f} obtido {o:12.2f}")
    for d in rep[:10]: print(f"    repetida: {d}")
    falhas += len(dif) + len(rep)
raise SystemExit(1 if falhas else 0)
