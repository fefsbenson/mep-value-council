"""Acessórios de eletroduto na chegada ao quadro, pelo grafo da squad (C2 de PDF ou grafo do DWG).

Regra do instalador (operador, 14/10/2026; `data/regras-montagem.yaml` › eletrica): o eletroduto que corre
no TETO e chega ao quadro é, na planta, uma linha reta que termina no quadro; no 3D ele DESCE até o quadro e leva
curva 90° ou condulete + bucha + arruela + unidut cônico, por diâmetro.
Correção do operador (14/10/2026, manhã): bucha + arruela + unidut são um conjunto e só entram em quadro METÁLICO
(QGBT, QDC, CM...). QD-Tipo (quadro do apartamento) NÃO leva o conjunto; a curva/condulete da descida continua
(é geometria). Itens marcados `so_quadro_metalico: true` na receita.
Tipo do quadro: rótulo "QD-TIPO" → tipo (resposta do operador); `--quadro 'REGEX=metalico|tipo'` (pelo rótulo ou id,
com `--fonte-quadro`); o resto vai para `--quadro-padrao` (padrão `a_confirmar`: o conjunto sai em
`kit_a_confirmar`, FORA da lista, até alguém dizer o tipo do quadro).

Lê:  g.json (planta.nos / planta.arestas, `linha` cheia = teto, tracejada = piso — mesma convenção do
     levantamento-calcular.py) + leitura.yaml (nos.<id>.tipo == "qd", rótulo, alturas H_teto / qd_topo).
Ø:   campo `diam` da aresta, se houver; senão `--diam-padrao` com a fonte declarada (ex.: nota do projeto
     "eletroduto não cotado DN 20 - Ø3/4"").
Chegada pelo PISO (operador 14/10, resposta 1.3): mesmo conjunto da chegada de teto (curva + bucha + arruela + unidut,
o conjunto só em quadro metálico); o metro da subida não é calculado aqui.
Sai: por quadro × Ø: chegadas de teto e de piso (com receita), de parede/outro (sem receita, listadas), descida do teto ao
     topo do quadro (m), itens com o porquê; e o total do pavimento × repetições da leitura.

Uso:
  python levantamento-acessorios.py g_obram016.json leitura_obram016.yaml --diam-padrao '3/4"' \
      --fonte-diam 'nota do projeto: eletroduto não cotado DN 20 - Ø3/4"' \
      --quadro-padrao tipo --fonte-quadro 'pavimento tipo: os 36 QDs são de apartamento' --saida acessorios_obram016.json
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("grafo")
ap.add_argument("leitura")
ap.add_argument("--saber", default=str(Path(__file__).resolve().parents[1] / "data/regras-montagem.yaml"))
ap.add_argument("--diam-padrao", default=None)
ap.add_argument("--fonte-diam", default="não informado")
ap.add_argument("--quadro", action="append", default=[], help="REGEX=metalico|tipo, casado com o rótulo ou o id do nó")
ap.add_argument("--quadro-padrao", choices=["metalico", "tipo", "a_confirmar"], default="a_confirmar")
ap.add_argument("--fonte-quadro", default="não informado")
ap.add_argument("--saida", required=True)
a = ap.parse_args()

R = yaml.safe_load(open(a.saber))["eletrica"]["receitas"]["chegada_quadro_pelo_teto"]
g = json.load(open(a.grafo))["planta"]
L = yaml.safe_load(open(a.leitura))
nos = L["nos"]
H = L.get("alturas", {})
rep = L.get("repeticoes", 1) or 1
qd = {k: v for k, v in nos.items() if v.get("tipo") == "qd"}
plano = {"cheia": "teto", "tracejada": "piso"}

chegadas = defaultdict(dict)   # quadro → {(outro nó, comprimento): (plano, Ø, id)} — a chave tira geometria duplicada
duplicadas, lacos, sem_diam = 0, 0, 0
for e in g["arestas"]:
    for q, o in ((e["de"], e["para"]), (e["para"], e["de"])):
        if q not in qd:
            continue
        if o == q:
            lacos += 1
            continue
        k = (o, round(e.get("comprimento_m", 0), 2))
        if k in chegadas[q]:
            duplicadas += 1
            continue
        d = e.get("diam") or a.diam_padrao
        if not e.get("diam"):
            sem_diam += 1
        chegadas[q][k] = (plano.get(e.get("linha"), e.get("linha")), d, e["id"])

REGRAS_QD = [(re.compile(r"QD[-_ ]?TIPO", re.I), "tipo", "operador 14/10: QD-Tipo não leva bucha + arruela + unidut")]
for q_arg in a.quadro:
    rx, _, t = q_arg.rpartition("=")
    if t not in ("metalico", "tipo"):
        raise SystemExit(f"--quadro {q_arg!r}: use REGEX=metalico ou REGEX=tipo")
    REGRAS_QD.append((re.compile(rx, re.I), t, a.fonte_quadro))


def tipo_quadro(no, rot):
    for rx, t, fonte in REGRAS_QD[1:] + REGRAS_QD[:1]:   # a do usuário vence a embutida
        if rx.search(str(rot)) or rx.search(str(no)):
            return t, fonte
    return a.quadro_padrao, (a.fonte_quadro if a.quadro_padrao != "a_confirmar" else None)


desce = round(H["H_teto"] - H["qd_topo"], 3) if "H_teto" in H and "qd_topo" in H else None
por_quadro, lista, kit_a_confirmar, rastro = {}, Counter(), Counter(), []
tipos = Counter()
for q, ch in sorted(chegadas.items()):
    rot = qd[q].get("rotulo", q)
    tq, fonte_tq = tipo_quadro(q, rot)
    tipos[tq] += 1
    reg = {"rotulo": rot, "teto": Counter(), "piso": Counter(), "parede_outro": Counter(), "itens": Counter()}
    for (o, comp), (pl, d, eid) in ch.items():
        if pl in ("teto", "piso"):
            reg[pl][d or "?"] += 1
            pecas = []
            for it in R["itens"]:
                nome = f'{it["peca"]} Ø{d}' if d else f'{it["peca"]} (Ø?)'
                if it.get("so_quadro_metalico") and tq != "metalico":
                    if tq == "a_confirmar":
                        kit_a_confirmar[nome] += it["n"]
                    continue
                reg["itens"][nome] += it["n"]
                lista[nome] += it["n"]
                pecas.append(it["peca"])
            kit = {"metalico": "com bucha + arruela + unidut (quadro metálico)",
                   "tipo": "sem bucha + arruela + unidut (QD-Tipo)",
                   "a_confirmar": "bucha + arruela + unidut em kit_a_confirmar (tipo do quadro não informado)"}[tq]
            via = (f"eletroduto de teto chega ao quadro: desce {desce} m (H_teto − topo do QD)" if pl == "teto" else
                   "eletroduto do piso sobe ao quadro (operador 14/10, resposta 1.3: mesmo conjunto da chegada de teto); "
                   "metro da subida fica com o cálculo do cabo/eletroduto")
            rastro.append({"quadro": rot, "no": q, "aresta": eid, "vem_de": o, "plano": pl, "diam": d,
                           "tipo_quadro": tq, "fonte_tipo_quadro": fonte_tq,
                           "porque": f"{via} → {' + '.join(pecas)}; {kit}", "fonte": R["fonte"]})
        else:
            reg["parede_outro"][d or "?"] += 1
            rastro.append({"quadro": rot, "no": q, "aresta": eid, "vem_de": o, "plano": pl, "diam": d,
                           "porque": "chegada pela parede/outro plano: sem receita do instalador ainda", "fonte": None})
    por_quadro[q] = {"rotulo": rot, "tipo_quadro": tq, "fonte_tipo_quadro": fonte_tq, "teto_por_diam": dict(reg["teto"]), "piso_por_diam": dict(reg["piso"]),
                     "parede_outro_por_diam": dict(reg["parede_outro"]),
                     "itens": dict(reg["itens"])}

tot_teto = sum(sum(v["teto_por_diam"].values()) for v in por_quadro.values())
tot_piso = sum(sum(v["piso_por_diam"].values()) for v in por_quadro.values())
tot_outro = sum(sum(v["parede_outro_por_diam"].values()) for v in por_quadro.values())
saida = {"grafo": a.grafo, "leitura": a.leitura, "local": L.get("local"), "repeticoes": rep,
         "quadros_na_leitura": len(qd), "quadros_com_chegada": len(por_quadro),
         "chegadas_teto": tot_teto, "chegadas_piso": tot_piso, "chegadas_parede_outro_sem_receita": tot_outro,
         "descida_teto_ao_qd_m": desce, "descida_total_m": round((desce or 0) * tot_teto, 2),
         "diametro": {"padrao": a.diam_padrao, "fonte": a.fonte_diam, "arestas_sem_diam_proprio": sem_diam},
         "geometria_duplicada_descartada": duplicadas, "lacos_descartados": lacos,
         "tipo_quadro": {"contagem": dict(tipos), "padrao": a.quadro_padrao, "regras": [f"{rx.pattern}={t}" for rx, t, _ in REGRAS_QD]},
         "lista_pavimento": dict(lista), "lista_x_repeticoes": {k: v * rep for k, v in lista.items()},
         "kit_a_confirmar": dict(kit_a_confirmar),
         "por_quadro": por_quadro, "rastro": rastro,
         "regra": {"fonte": R["fonte"], "vale_para": R.get("vale_para"), "nao_vale_para": R.get("nao_vale_para"),
                   "a_confirmar": R.get("a_confirmar")}}
json.dump(saida, open(a.saida, "w"), indent=1, ensure_ascii=False)
print(f"{L.get('local')} · quadros {len(qd)} (com chegada {len(por_quadro)}) · chegadas teto {tot_teto} · piso {tot_piso} · parede/outro {tot_outro} (sem receita)"
      f" · descida {desce} m/chegada · duplicadas {duplicadas} · laços {lacos} · × {rep} repetições")
print(f"  tipo do quadro: {dict(tipos)}")
for nome, n in sorted(lista.items()):
    print(f"  {n:>4} × {nome}   (× {rep} = {n * rep})")
for nome, n in sorted(kit_a_confirmar.items()):
    print(f"  {n:>4} × {nome}   A CONFIRMAR (tipo do quadro não informado; fora da lista)")
