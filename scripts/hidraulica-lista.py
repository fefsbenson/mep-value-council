"""Lista de materiais do AltoQi (texto real na prancha) → JSON normalizado. É REFERÊNCIA para validar o motor, nunca fonte.

A lista do AltoQi (Hydros) é uma tabela em árvore, com o nível dado pelo recuo do texto:
  sistema (Alimentação, Água fria…) → material (PEX, PVC rígido soldável, Metais…) → item (Tubos, Joelho 90°…)
  → medida ("25 mm", "50 mm - 25 mm", "3/4\"") com a quantidade na coluna da direita ("28.33 m", "31 pç").
O título "Lista de materiais - <PAVIMENTO>" dá o pavimento; a moldura vem da camada DI-Tabelas (OCG do PDF) e a tabela
termina no primeiro salto vertical maior que --salto-pt.

Uso:
  python hidraulica-lista.py PRANCHA.pdf [PRANCHA2.pdf …] --saida lista.json
  python hidraulica-lista.py --pasta "PE Hidráulica - OBRAA" --saida lista.json     # todas as pranchas com lista,
                                                                                    # só a última revisão (_Rnn) de cada código
Opções: --titulo "Lista de materiais" · --salto-pt 20 · --resumo (imprime os tubos por prancha × sistema × material × diâmetro)
        --comparar OUTRA.json  compara item a item com outro extrator ({"PRANCHA|PAVIMENTO": {itens: [...]}}); divergência
                               é ACHADO, não se ajusta nada para bater

BAINHA CONTA EM DOBRO: o AltoQi lista o mesmo trecho PEX duas vezes (Tubo monocamada + Tubo bainha). Todo item de
tubo bainha sai com `conta_em_dobro: "bainha"` e fica FORA de `tubulacao_real_m` (004: soma bruta 528,54 m,
tubulação real 284,69 m). A bainha volta pela regra de material H6 (data/hidraulica-regras-material.yaml).
REVISÃO: com --pasta, vale a maior _Rnn de cada código; as descartadas saem em `revisoes_descartadas`.

Saída: {pranchas: [{arquivo, prancha, torre, pavimento, titulo, itens: [{sistema, material, item, medida, diametros_mm,
        polegadas, quantidade, unidade}], tubos: [{sistema, material, item, diametro_mm, m}]}]}
"""
import argparse, collections, glob, json, os, re
import pymupdf

QTD = re.compile(r"^(\d+(?:[.,]\d+)?)\s*(pç|m|un|kg|m²|m³|cj|vb)$")
MM = re.compile(r"(\d+(?:[.,]\d+)?)\s*mm")
POL = re.compile(r"(\d+(?:[.,]\d+)?(?:\s*\d+/\d+)?|\d+/\d+)\s*(?:\"|''|”)")


def linhas_texto(page):
    M = page.rotation_matrix
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = " ".join(s["text"] for s in ln["spans"]).strip()
            if not t: continue
            r = pymupdf.Rect(ln["bbox"]) * M
            out.append({"t": t, "x0": r.x0, "y0": r.y0, "x1": r.x1, "y1": r.y1, "cy": (r.y0 + r.y1) / 2})
    return out


def moldura(page, tit):
    """Retângulo da camada DI-Tabelas que contém o título (largura da tabela); None se não houver."""
    M = page.rotation_matrix
    c = pymupdf.Point((tit["x0"] + tit["x1"]) / 2, tit["cy"])
    melhor = None
    for g in page.get_drawings():
        if g.get("layer") != "DI-Tabelas": continue
        r = g["rect"] * M
        if r.width > 60 and r.x0 - 1 <= c.x <= r.x1 + 1 and r.y0 - 2 <= c.y <= r.y1 + 2:
            if melhor is None or r.width < melhor.width: melhor = r
    return melhor


def diametros(medida):
    mm = [float(x.replace(",", ".")) for x in MM.findall(medida or "")]
    pol = [p.strip() for p in POL.findall(medida or "")]
    return mm, pol


def ler_tabela(page, tit, salto_pt):
    L = linhas_texto(page)
    mold = moldura(page, tit)
    x0, x1 = (mold.x0 - 3, mold.x1 + 3) if mold else (tit["x0"] - 90, tit["x1"] + 90)
    reg = sorted([l for l in L if l["x0"] >= x0 and l["x1"] <= x1 and l["cy"] > tit["y1"]], key=lambda l: l["cy"])
    # linhas da tabela: agrupa por altura; para no primeiro salto grande
    linhas, ult = [], tit["cy"]
    for l in reg:
        if l["cy"] - ult > salto_pt: break
        if linhas and abs(linhas[-1][-1]["cy"] - l["cy"]) <= 3.0: linhas[-1].append(l)
        else: linhas.append([l])
        ult = l["cy"]
    xs = sorted({round(min(c["x0"] for c in ln)) for ln in linhas})
    xmin = xs[0] if xs else 0
    # passo do recuo: menor diferença > 5 pt entre colunas de início (AltoQi ≈ 17 pt)
    passos = [b - a for a, b in zip(xs, xs[1:]) if b - a > 5]
    passo = min(passos) if passos else 17.0
    itens, pilha = [], {}
    for ln in linhas:
        cels = sorted(ln, key=lambda c: c["x0"])
        m = QTD.match(cels[-1]["t"]) if len(cels) > 1 or QTD.match(cels[0]["t"]) else None
        esq = cels[0] if not (m and len(cels) == 1) else None
        if not m:
            nivel = round((cels[0]["x0"] - xmin) / passo)
            pilha[nivel] = " ".join(c["t"] for c in cels)
            for k in [k for k in pilha if k > nivel]: del pilha[k]
            continue
        medida = " ".join(c["t"] for c in cels[:-1]) if esq else ""
        mm, pol = diametros(medida)
        niveis = [pilha[k] for k in sorted(pilha)]
        itens.append({"sistema": niveis[0] if niveis else None,
                      "material": niveis[1] if len(niveis) > 1 else None,
                      "item": niveis[-1] if len(niveis) > 2 else None,
                      "caminho": niveis, "medida": medida, "diametros_mm": mm, "polegadas": pol,
                      "quantidade": float(m.group(1).replace(",", ".")), "unidade": m.group(2)})
    return itens


def ler_prancha(arq, titulo, salto_pt):
    page = pymupdf.open(arq)[0]
    L = linhas_texto(page)
    nome = os.path.basename(arq)
    m = re.match(r"([A-Z]+-[A-Z]+-[A-Z]+-\d+)", nome)
    torre = re.search(r"TORRE\s+([A-Z])", nome, re.I)
    saida = []
    for tit in [l for l in L if l["t"].startswith(titulo)]:
        itens = ler_tabela(page, tit, salto_pt)
        tubos = collections.defaultdict(float)
        for i in itens:
            if i["item"] and "bainha" in i["item"].lower(): i["conta_em_dobro"] = "bainha"
            if i["unidade"] == "m" and i["diametros_mm"]:
                tubos[(i["sistema"], i["material"], i["item"], i["diametros_mm"][0])] += i["quantidade"]
        bruto = sum(i["quantidade"] for i in itens if i["unidade"] == "m")
        real = sum(i["quantidade"] for i in itens if i["unidade"] == "m" and not i.get("conta_em_dobro"))
        saida.append({"arquivo": nome, "prancha": m.group(1) if m else nome, "torre": torre.group(1).upper() if torre else None,
                      "pavimento": tit["t"].split(" - ", 1)[1].strip() if " - " in tit["t"] else None,
                      "titulo": tit["t"], "itens": itens,
                      "soma_bruta_m": round(bruto, 2), "tubulacao_real_m": round(real, 2),
                      "tubos": [{"sistema": k[0], "material": k[1], "item": k[2], "diametro_mm": k[3], "m": round(v, 2)}
                                for k, v in sorted(tubos.items(), key=lambda kv: [str(x) for x in kv[0]])]})
    return saida


def ultimas_revisoes(pasta):
    """Maior revisão _Rnn por código de prancha (PJA-HID-PE-001…), escolhida EXPLICITAMENTE; devolve (escolhidas,
    descartadas). Ex.: Obra A 001 tem _R03 (TÉRREO TORRES, PVC 50 164,45 m) e _R01 (167,52 m) — vale a R03."""
    por_codigo = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(pasta, "*.pdf"))):
        n = os.path.basename(f)
        m = re.match(r"(.+?-\d{3})-.*_R(\d+)\.pdf$", n)
        if not m: continue
        por_codigo[m.group(1)].append((int(m.group(2)), f))
    escolhidas, descartadas = [], []
    for cod, revs in sorted(por_codigo.items()):
        revs.sort()
        escolhidas.append(revs[-1][1])
        descartadas += [{"arquivo": os.path.basename(f), "codigo": cod, "rev": r, "vale": os.path.basename(revs[-1][1])} for r, f in revs[:-1]]
    return escolhidas, descartadas


def comparar(pranchas, outro):
    """Item a item contra outro extrator. Chave: prancha|pavimento → (sistema, material, item, medida) → quantidade."""
    O = json.load(open(outro))
    achados, n_ok = [], 0
    for p in pranchas:
        k = f"{p['prancha']}|{p['pavimento']}"
        if k not in O: achados.append({"lista": k, "achado": "só neste extrator"}); continue
        norm = lambda t: re.sub(r"\s+", " ", (t or "").strip())
        meus = collections.Counter()
        for i in p["itens"]: meus[(norm(i["sistema"]), norm(i["material"]), norm(i["item"]), norm(i["medida"]))] += i["quantidade"]
        deles = collections.Counter()
        for i in O[k]["itens"]: deles[(norm(i["sistema"]), norm(i["material"]), norm(i["item"]), norm(i["medida"]))] += i["quantidade"]
        for chave in set(meus) | set(deles):
            if abs(meus.get(chave, 0) - deles.get(chave, 0)) < 1e-6: n_ok += 1
            else: achados.append({"lista": k, "item": " › ".join(chave), "este": meus.get(chave), "outro": deles.get(chave)})
    for k in set(O) - {f"{p['prancha']}|{p['pavimento']}" for p in pranchas}: achados.append({"lista": k, "achado": "só no outro extrator"})
    return n_ok, achados


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdfs", nargs="*")
    ap.add_argument("--pasta")
    ap.add_argument("--titulo", default="Lista de materiais")
    ap.add_argument("--salto-pt", type=float, default=20.0)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--resumo", action="store_true")
    ap.add_argument("--comparar")
    a = ap.parse_args()
    escolhidas, descartadas = ultimas_revisoes(a.pasta) if a.pasta else ([], [])
    arqs = list(a.pdfs) + escolhidas
    pranchas = []
    for f in arqs:
        pranchas += ler_prancha(f, a.titulo, a.salto_pt)
    res = {"fonte": "lista de materiais do projetista (AltoQi) — referência, não gabarito absoluto (R27.20)",
           "revisoes_descartadas": descartadas, "pranchas": pranchas}
    if a.comparar:
        n_ok, achados = comparar(pranchas, a.comparar)
        res["comparacao"] = {"com": a.comparar, "itens_iguais": n_ok, "divergencias": achados}
        print(f"comparação com {os.path.basename(a.comparar)}: {n_ok} itens iguais, {len(achados)} divergências")
        for x in achados[:30]: print("   ", x)
    json.dump(res, open(a.saida, "w"), ensure_ascii=False, indent=1)
    for d in descartadas: print(f"revisão descartada: {d['arquivo']} (vale {d['vale']})")
    for p in pranchas:
        print(f"{p['prancha']} torre {p['torre'] or '-'} | {p['pavimento']}: {len(p['itens'])} itens | "
              f"m: soma bruta {p['soma_bruta_m']} · tubulação real {p['tubulacao_real_m']} (bainha conta em dobro)")
        if a.resumo:
            for t in p["tubos"]:
                print(f"    {t['sistema'] or '':12s} {t['material'] or '':22s} {t['item'] or '':16s} ø{t['diametro_mm']:<6g} {t['m']:8.2f} m")


if __name__ == "__main__":
    main()
