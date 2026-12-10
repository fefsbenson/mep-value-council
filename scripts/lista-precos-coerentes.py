"""Trava de coerência de preço e unidade numa lista de material (consolidada de planilha ou LISTA GLOBAL da EAP).

Origem: EAP Obra S R05 (05/11/2026) — a conferente da cliente achou o mesmo material com preços diferentes
(joelho SR 100 a R$ 21 e R$ 68; tubo SR 100 em barra a R$ 22,50/m e em metro a R$ 68/m; PVC DN60/75 a 2× entre
disciplinas; o mesmo tubo PBA com dois nomes, DE60 e DN50). Regra R44.1: uma descrição de material = uma unidade de
compra = um preço, em toda a entrega. Rodar ANTES de entregar qualquer lista precificada (gate de precificar-levantamento
e de montar-eap).

Acha:
  A  mesma descrição (normalizada) com preço unitário diferente            → ERRO
  B  mesma descrição com unidade diferente (un × pç, br × m)               → ERRO
  C  tubo em barra e em metro do mesmo material com preço/m incoerente      → ERRO (tolerância 5 %)
  D  mesmo material com nomes diferentes (DE × DN, "6m" × "6 m", espaços)   → AVISO (conferir a equivalência)
  E  linha sem preço (fora de verba) e linha com quantidade 0               → AVISO
  F  unidade "pç" (padrão da squad: "un")                                   → AVISO
  G  família × bitola: na mesma família (descrição sem as medidas) e unidade, o preço cai > 10 % quando a bitola sobe,
     ou salta mais de 3 × (razão das bitolas)² entre medidas vizinhas                                  → AVISO
  H  peça de ligação roscada (conector, adaptador, luva de transição, niple, bucha, união, flange) mais cara que o
     registro de gaveta bruto da mesma rosca                                                            → AVISO
     G e H vieram do Obra P2 R01 (27/11/2026, R59.6): retenção 2.1/2" mais barata que a de 2", adaptador 25
     mais caro que o 32, flange de 3" mais caro que o de 4". Aviso, não erro: o conector CPVC de 3" custa mesmo mais que
     o registro (inserto de latão) — cada aviso se confere contra o mercado e fica justificado na memória de preços.
Repetição com o MESMO preço e a mesma unidade é permitida (outra disciplina ou outro local da EAP) e só é listada com --repetidos.

Uso: python scripts/lista-precos-coerentes.py ARQ.xlsx [--aba "LISTA GLOBAL"] [--repetidos] [--json SAIDA.json]
     (procura a linha de cabeçalho com "Descrição", "Unid." e "Preço Unit."; sai com código 1 se houver ERRO)."""
import argparse, collections, json, re, sys, unicodedata

import openpyxl

PBA_DN_DE = {"50": "60", "75": "85", "100": "110", "150": "160", "200": "222"}   # PVC PBA: DN → DE


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


POL = {"1/4": 0.25, "3/8": 0.375, "1/2": 0.5, "3/4": 0.75}
TOK = re.compile(r'(?:DN|Ø|ø)\s?(\d+(?:[.,]\d+)?)|(\d+(?:[.,]\d+)?)\s?mm²|(\d+(?:[.,]\d+)?)\s?mm\b|(\d+(?:\.\d+/\d+)?|\d+/\d+)\s?"|(\d+)\s?x\s?(\d+)\b')


def polegada(s):
    s = s.replace(",", ".")
    m = re.fullmatch(r"(\d+)\.(\d+)/(\d+)", s)
    if m: return int(m[1]) + int(m[2]) / int(m[3])
    if s in POL: return POL[s]
    m = re.fullmatch(r"(\d+)/(\d+)", s)
    return int(m[1]) / int(m[2]) if m else float(s)


def medida(desc):
    """(família, medida principal em mm) — a família é a descrição sem as medidas e sem complemento entre parênteses."""
    ms = list(TOK.finditer(desc))
    if not ms: return None
    m = ms[0]
    try:
        if m.group(1): v = float(m.group(1).replace(",", "."))
        elif m.group(2): v = float(m.group(2).replace(",", "."))
        elif m.group(3): v = float(m.group(3).replace(",", "."))
        elif m.group(4): v = polegada(m.group(4)) * 25.4
        else: v = float(m.group(5))
    except ValueError:
        return None
    fam = re.sub(r"\s*\([^)]*\)", "", TOK.sub("#", desc)).strip()
    return norm(fam), v


def familia_bitola(L, num):
    """G e H (ver docstring)."""
    import statistics
    av = []
    fam = collections.defaultdict(list)
    for x in L:
        r, p = medida(x["desc"]), num(x["preco"])
        if r and p: fam[(r[0], x["unid"])].append((r[1], p, x))
    for (k, u), v in fam.items():
        porv = collections.defaultdict(list)
        for b, p, x in v: porv[b].append((p, x))
        pts = [(b, statistics.median(p for p, _ in porv[b]), porv[b][0][1]) for b in sorted(porv)]
        for (b1, p1, x1), (b2, p2, x2) in zip(pts, pts[1:]):
            if b2 / b1 < 1.1: continue
            if p2 < p1 * 0.9:
                av.append(f"G  preço cai quando a bitola sobe: L{x1['linha']} {x1['desc'][:60]} R$ {p1:.2f} → L{x2['linha']} {x2['desc'][:60]} R$ {p2:.2f}")
            elif p2 / p1 > 3 * (b2 / b1) ** 2 and p2 > 30:
                av.append(f"G  salto de preço {p2 / p1:.1f}× para bitola {b2 / b1:.2f}×: L{x1['linha']} {x1['desc'][:60]} R$ {p1:.2f} → L{x2['linha']} {x2['desc'][:60]} R$ {p2:.2f}")
    reg = {}
    for x in L:
        m = re.match(r'(?i)registro de gaveta bruto[^0-9]*(\d+(?:\.\d+/\d+)?|\d+/\d+)"', x["desc"])
        if m and num(x["preco"]): reg[m[1]] = min(reg.get(m[1], 9e9), num(x["preco"]))
    for x in L:
        if not re.match(r"(?i)(conector|adaptador|luva de transi|niple|bucha|uni[ãa]o|flange)", x["desc"]): continue
        ros = re.findall(r'(\d+(?:\.\d+/\d+)?|\d+/\d+)"', x["desc"])
        p = num(x["preco"])
        if ros and p and ros[-1] in reg and p > reg[ros[-1]]:
            av.append(f"H  ligação mais cara que o registro da mesma rosca ({ros[-1]}\"): L{x['linha']} {x['desc'][:70]} R$ {p:.2f} × registro R$ {reg[ros[-1]]:.2f} — conferir no mercado e justificar")
    return av


def chave(desc):
    """Chave do MATERIAL: descrição normalizada, sem variações de escrita que não mudam o item."""
    s = norm(desc).replace("º", "").replace("°", "")
    s = re.sub(r"(\d)\s*m\b", r"\1m", s)                       # "6 m" = "6m"
    s = re.sub(r"(\d)\s*mm\b", r"\1", s)                       # "100mm" = "100"
    s = re.sub(r"\s*x\s*", "x", s)
    if "pba" in s:                                              # PBA: DN e DE são o mesmo tubo
        s = re.sub(r"\bdn\s*(\d+)", lambda m: "de" + PBA_DN_DE.get(m.group(1), m.group(1)), s)
        s = re.sub(r"\(de\d+\)|\(dn\d+\)", "", s)
    s = re.sub(r"\bde\s*(\d)", r"de\1", s)
    s = re.sub(r"[|/\-–—(),;:\"'.]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def ler(arq, aba):
    wb = openpyxl.load_workbook(arq, data_only=True, read_only=True)
    abas = [aba] if aba else wb.sheetnames
    for nome in abas:
        ws = wb[nome]; linhas = list(ws.iter_rows(values_only=True))
        for i, row in enumerate(linhas[:60]):
            cab = [norm(c) for c in row]
            if any(c == "descricao" for c in cab) and any(c.startswith("unid") for c in cab) and any(c.startswith("preco unit") for c in cab):
                ix = {k: next(j for j, c in enumerate(cab) if f(c)) for k, f in
                      [("d", lambda c: c == "descricao"), ("u", lambda c: c.startswith("unid")), ("p", lambda c: c.startswith("preco unit")),
                       ("q", lambda c: c.startswith("qtd") or c.startswith("qtde") or c.startswith("quant"))]}
                disc = next((j for j, c in enumerate(cab) if c == "disciplina"), None)
                out = []
                for n, r in enumerate(linhas[i + 1:], start=i + 2):
                    d = r[ix["d"]] if ix["d"] < len(r) else None
                    if not d or str(d).startswith(("TOTAL", "Total")) or re.match(r"^\d+ itens$", str(d)): continue
                    u_, q_ = r[ix["u"]] if ix["u"] < len(r) else None, r[ix["q"]] if ix["q"] < len(r) else None
                    if u_ in (None, "") and q_ in (None, ""): continue      # título de seção, não é item
                    out.append({"aba": nome, "linha": n, "desc": str(d), "unid": norm(r[ix["u"]]).rstrip("."), "qtd": r[ix["q"]],
                                "preco": r[ix["p"]], "disc": r[disc] if disc is not None else ""})
                return out
    sys.exit("cabeçalho Descrição / Unid. / Preço Unit. não encontrado")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("arq"); ap.add_argument("--aba"); ap.add_argument("--repetidos", action="store_true")
    ap.add_argument("--json"); a = ap.parse_args()
    L = ler(a.arq, a.aba); erros, avisos = [], []
    g = collections.defaultdict(list)
    for x in L: g[chave(x["desc"])].append(x)
    num = lambda v: float(v) if isinstance(v, (int, float)) else None
    for k, v in g.items():
        if len(v) < 2: continue
        precos = {round(num(x["preco"]), 2) for x in v if num(x["preco"])}
        unids = {x["unid"] for x in v}
        textos = {norm(x["desc"]) for x in v}
        ref = " | ".join(f"L{x['linha']} {x['unid']} {x['preco']} ({str(x['disc'])[:14]})" for x in v)
        if unids >= {"br", "m"}:
            pm = {round(num(x["preco"]) / 6, 2) if x["unid"] == "br" else round(num(x["preco"]), 2) for x in v if num(x["preco"])}
            if pm and max(pm) > min(pm) * 1.05: erros.append(f"C  preço por metro incoerente (barra de 6 m × metro): {v[0]['desc']} → {ref}")
        elif len(precos) > 1: erros.append(f"A  mesmo material com preços diferentes: {v[0]['desc']} → {ref}")
        if len(unids - {"br", "m"}) > 1 or (len(unids) > 1 and not unids <= {"br", "m"}): erros.append(f"B  mesmo material com unidades diferentes: {v[0]['desc']} → {ref}")
        if len(textos) > 1: avisos.append(f"D  mesmo material com nomes diferentes (padronizar): {ref} → " + " / ".join(sorted({x['desc'] for x in v})))
        elif a.repetidos and len(precos) <= 1: avisos.append(f"·  repetido com mesmo preço (ok se outra disciplina/local): {v[0]['desc']} → {ref}")
    for x in L:
        verba = x["unid"] in ("vb", "verba") or norm(x["desc"]).startswith("verba")
        if not num(x["preco"]) and not verba and "verba" not in norm(x["desc"]): avisos.append(f"E  sem preço: L{x['linha']} {x['desc'][:90]}")
        if num(x["qtd"]) == 0: avisos.append(f"E  quantidade 0: L{x['linha']} {x['desc'][:90]}")
        if x["unid"] in ("pc", "pç", "peca", "peça"): avisos.append(f"F  unidade pç (usar un): L{x['linha']} {x['desc'][:60]}")
    avisos += familia_bitola(L, num)
    print(f"{a.arq}: {len(L)} linhas · {len(erros)} ERRO · {len(avisos)} aviso")
    for e in erros: print("ERRO", e)
    for w in avisos: print("aviso", w)
    if a.json: json.dump({"erros": erros, "avisos": avisos}, open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
