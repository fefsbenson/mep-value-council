"""Adaptador: texto SHX lido (shx_ler.py) → YAML no formato da leitura do Map (mep-value-council).

Saída por prancha:
  circuitos_por_tracinho: {aresta: [nome, ...]}   # na ordem dos grupos; "-" = variante (número na caixa tracejada)
  nos: {Sxx: {rotulo, altura}}                    # rótulo e "h=" lidos perto do símbolo
  anotacoes: {Txx: {circuitos, comando, bitola, diametro, variante}}
  avisos: [...]

Regras de associação (combinadas com o Map, 13/10/2026):
- só anotações com dist_m ≤ 0,05 × escala/25 (a seta solta da ferramenta não conta);
- abaixo da base (y+5 a y+18 pt) = nomes de circuito; acima (y−18 a y−4) = comando, "#bitola", "ødiâmetro";
- nomes em ordem de x casados com os grupos em ordem de x; contagem diferente = aviso:
    1 nome e N grupos → o mesmo circuito nos N grupos (um "1" desenhado para grupos separados por espaço);
    N nomes e 1 grupo → vários circuitos no mesmo grupo ("3 MLS"): cada tique fica com o nome escrito logo abaixo
      dele (menor distância em x entre `pos_pt` do tique e a palavra; terra sem nome embaixo → 1º circuito do grupo;
      o motor já conta o terra uma vez) e sai "3: N F | MLS: F F T". Vale para qualquer contagem N ≠ grupos com N > 1.
      Sem `pos_pt` nos tiques (t.json antigo) ou com tique longe de todo nome: sai "3 MLS" e a divisão fica manual;
- número com 2+ traços de linha tracejada a até 8 pt = variante NOTA A → "-" (o número fica em `variante`);
- aresta com mais de uma anotação válida: vale a de menor dist_m (empate: a de mais grupos), com aviso.

Uso: python3 shx_para_leitura.py texto.json t011.json g011.json --escala 25 --saida leitura_shx_A.yaml
"""
import argparse
import json
import re

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("texto")
ap.add_argument("anot")
ap.add_argument("grafo")
ap.add_argument("--escala", type=float, default=25)
ap.add_argument("--raio", type=float, default=18)
ap.add_argument("--saida", required=True)
a = ap.parse_args()

todas = json.load(open(a.texto))["strings"]
strings = [s for s in todas if s["texto"].strip() and s["h_pt"] < 8]
tracejados = [s for s in todas if s.get("tracejado")]
anot = json.load(open(a.anot))["planta"]["anotacoes"]
nos = json.load(open(a.grafo))["planta"]["nos"]
avisos = []


def palavras_x(s):
    """Palavras da string com o intervalo em x de cada uma: pelo centro de cada caractere (`x_car` do
    levantamento-shx.py) ou, em texto.json antigo, dividindo a caixa em partes iguais por caractere."""
    txt = s["texto"]
    sx0, _, sx1, _ = s["caixa"]
    meia = (sx1 - sx0) / max(len(txt), 1) / 2
    cx = s.get("x_car")
    if not cx or len(cx) != len(txt.replace(" ", "")):
        cx = [sx0 + (2 * k + 1) * meia for k, c in enumerate(txt) if c != " "]
    out, k = [], 0
    for tok in txt.split():
        out.append((min(cx[k:k + len(tok)]) - meia, max(cx[k:k + len(tok)]) + meia))
        k += len(tok)
    return out


def dividir_por_posicao(tiques, nomes_x, tol):
    """Cada tique → nome escrito logo abaixo dele. Devolve um texto por grupo ("3: N F | MLS: F F T" quando o
    grupo mistura circuitos) ou None se algum condutor (não terra) ficou longe de todo nome."""
    out = []
    for g in tiques:
        partes = {}
        soltos = []
        for tq in g:
            x = tq["pos_pt"][0]
            d, k = min((max(a - x, x - b, 0), k) for k, (_, a, b) in enumerate(nomes_x))
            if d > tol:
                if tq["tipo"] != "T":
                    return None
                soltos.append(tq["tipo"])     # terra sem número embaixo: compartilhado
                continue
            partes.setdefault(nomes_x[k][0], []).append(tq["tipo"])
        if not partes:
            return None
        if soltos:
            partes[next(iter(partes))].extend(soltos)
        out.append(next(iter(partes)) if len(partes) == 1 else " | ".join(f"{n}: {' '.join(c)}" for n, c in partes.items()))
    return out


def faixa(x0, x1, ya, yb):
    out = []
    for s in strings:
        sx0, sy0, sx1, sy1 = s["caixa"]
        cy = (sy0 + sy1) / 2
        if sx1 >= x0 and sx0 <= x1 and ya <= cy <= yb and any(c.isalnum() for c in s["texto"]):
            out.append(s)
    return sorted(out, key=lambda s: s["caixa"][0])


def na_caixa_tracejada(s):
    x0, y0, x1, y1 = s["caixa"]
    perto = [t for t in tracejados
             if t["caixa"][2] >= x0 - 8 and t["caixa"][0] <= x1 + 8 and t["caixa"][3] >= y0 - 8 and t["caixa"][1] <= y1 + 8]
    return len(perto) >= 2


limite = 0.05 * a.escala / 25
por_anot = {}
validas = {}
for t in anot:
    if t.get("dist_m", 0) > limite:
        continue
    if isinstance(t["base"][0], list):    # t.json novo: [[x0, y], [x1, y]]
        (x0, y), (x1, y1) = t["base"]
        if abs(y1 - y) > 0.3:
            avisos.append(f"{t['id']} ({t['aresta']}): base vertical; ler à mão")
            continue
        x0, x1 = sorted((x0, x1))
    else:
        x0, y, x1 = t["base"]
    abaixo = faixa(x0 - 1.5, x1 + 1.5, y + 5, y + 18)
    acima = faixa(x0 - 1.5, x1 + 1.5, y - 18, y - 4)
    nomes, variante, nomes_x = [], [], []
    for s in abaixo:
        for tok, (tx0, tx1) in zip(s["texto"].split(), palavras_x(s)):
            if na_caixa_tracejada(s) and tok.isdigit():
                nomes.append("-")
                variante.append(tok)
            else:
                nomes.append(tok)
            nomes_x.append((nomes[-1], tx0, tx1))
    comando = [s["texto"] for s in acima if not s["texto"].startswith(("#", "ø", "Ø"))]
    bitola = [s["texto"][1:] for s in acima if s["texto"].startswith("#")]
    diam = [re.sub(r"\D", "", s["texto"]) for s in strings
            if s["texto"].startswith(("ø", "Ø")) and abs(s["caixa"][1] - y) < 25 and s["caixa"][2] >= x0 - 25 and s["caixa"][0] <= x1 + 25]
    grupos = t.get("grupos", [])
    circ = list(nomes)
    if not nomes:
        avisos.append(f"{t['id']} ({t['aresta']}): nenhum número lido abaixo da base")
    elif len(nomes) == 1 and len(grupos) > 1:
        circ = nomes * len(grupos)
        avisos.append(f"{t['id']} ({t['aresta']}): 1 nome para {len(grupos)} grupos; repetido em todos")
    elif len(nomes) != len(grupos):
        tiques = t.get("tiques") or []
        div = None
        if "-" not in nomes and len(set(nomes)) == len(nomes) and tiques and all("pos_pt" in q for g in tiques for q in g):
            div = dividir_por_posicao(tiques, nomes_x, tol=4.0 * a.escala / 25)
        if div:
            circ = div
            avisos.append(f"{t['id']} ({t['aresta']}): {len(nomes)} nomes para {len(grupos)} grupo(s); dividido pela posição "
                          f"de cada tique sob o nome: {div} (conferir no recorte)")
        elif len(grupos) == 1:
            circ = [" ".join(nomes)]
            avisos.append(f"{t['id']} ({t['aresta']}): {len(nomes)} circuitos no mesmo grupo ({' '.join(nomes)}); dividir condutores à mão")
        else:
            avisos.append(f"{t['id']} ({t['aresta']}): {len(nomes)} nomes para {len(grupos)} grupos")
    por_anot[t["id"]] = {"aresta": t["aresta"], "circuitos": circ, "comando": " ".join(comando) or None,
                         "bitola": bitola[0] if bitola else None, "diametro": diam[0] if diam else None,
                         "variante": variante or None}
    validas.setdefault(t["aresta"], []).append(t)

cpt = {}
for aresta, ts in validas.items():
    escolhida = sorted(ts, key=lambda t: (t.get("dist_m", 0), -len(t.get("grupos", []))))[0]
    if len(ts) > 1:
        avisos.append(f"{aresta}: {len(ts)} anotações válidas ({', '.join(t['id'] for t in ts)}); valeu {escolhida['id']}")
    cpt[aresta] = por_anot[escolhida["id"]]["circuitos"]

# nós: rótulo (código de luminária, "(n)" de tomada, "QD...") e altura "h=x,yy". Cada texto vai só para o
# símbolo mais próximo (distância até a caixa), senão o "(4)" da tomada vizinha cai no interruptor ao lado.
def dist_caixa(s, b):
    sx0, sy0, sx1, sy1 = s["caixa"]
    dx = max(b[0] - sx1, sx0 - b[2], 0)
    dy = max(b[1] - sy1, sy0 - b[3], 0)
    return (dx * dx + dy * dy) ** 0.5


def eh_rotulo(tx):
    return re.fullmatch(r"\d[A-Z]", tx) or re.fullmatch(r"\(\w+\)", tx) or tx.startswith("QD") or re.search(r"h\s*=\s*\d", tx)


saida_nos = {}
for s in strings:
    tx = s["texto"].strip()
    if not eh_rotulo(tx):
        continue
    d, n = min((dist_caixa(s, n["bbox_pt"]), n["id"]) for n in nos)
    if d > (a.raio * 2.5 if tx.startswith("QD") else a.raio):  # nome de quadro vem por chamada, mais longe
        continue
    reg = saida_nos.setdefault(n, {"rotulo": None, "altura": None, "variante": None, "_d": {}})
    m = re.search(r"h\s*=\s*(\d+[.,]\d+)", tx)
    chave = "altura" if m else ("variante" if "NOTA" in tx else "rotulo")  # "QD-TIPO 2 (NOTA A)" é a variante
    if chave in reg["_d"] and reg["_d"][chave] <= d:
        continue
    reg["_d"][chave] = d
    reg[chave] = float(m.group(1).replace(",", ".")) if m else tx
for reg in saida_nos.values():
    reg.pop("_d")
    if reg["variante"] is None:
        reg.pop("variante")

yaml.safe_dump({"fonte": "shx_ler.py + shx_para_leitura.py", "circuitos_por_tracinho": cpt, "nos": saida_nos,
                "anotacoes": por_anot, "avisos": avisos}, open(a.saida, "w"), allow_unicode=True, sort_keys=False)
print(f"{a.saida}: {len(cpt)} arestas · {len(saida_nos)} nós · {len(avisos)} avisos")
