"""DWG (blocos de ponto + fiação por trecho) → leitura no formato do levantamento-calcular.py (C6).

Nada de leitura de agente: os nós vêm do rascunho (levantamento-dwg-nos.py) e os condutores de cada trecho vêm da
fiação do DWG (chamadas com tiques, ou atributos FNT dos blocos LINK: "F,N,T" → "F N T"; "N,T,R[1]c" → "N T R").

Separação dos circuitos (--agrupar):
- `numero` (padrão): componentes conexos dos trechos que levam o MESMO NÚMERO, sem atravessar nó de QD; os
  componentes que tocam o mesmo QD formam um circuito ("quadro:nº@QD"). O quadro é o voto da maioria dos blocos LINK
  do componente (aviso se houver mistura). ObraM 016: nenhum componente toca dois QDs, então o número não vaza entre
  apartamentos.
- `quadro` (origem): componentes por (quadro do bloco, número). Um voto errado de quadro corta o circuito no meio.
Mesmo circuito duas vezes no mesmo trecho (duas anotações): fica o MÁXIMO de cada condutor, não a soma.
Bitola: maioria do SECCAO dos blocos LINK; retorno com fração na chamada ("g / 1.5") leva a bitola escrita.

Alturas do QD no ObraM: a legenda traz só a BASE (h = 120 cm); o topo é ADOTADO (base + 0,40 m de caixa) e é
pergunta ao operador.

Uso: python levantamento-dwg-leitura.py grafo.json rascunho.yaml fiacao.yaml --saida leitura.yaml
       [--agrupar numero|quadro] [--H-teto 2.55] [--qd-base 1.20] [--qd-topo 1.60] [--contrapiso 0.05]
"""
import argparse
import collections
import os
import re

import json
import yaml

ap = argparse.ArgumentParser()
ap.add_argument("grafo")
ap.add_argument("rascunho")
ap.add_argument("fiacao")
ap.add_argument("--vista", default="planta")
ap.add_argument("--H-teto", type=float, default=2.55, help="ObraM: P.D. H=255 (eletroduto de teto na laje); forro a 2,40")
ap.add_argument("--qd-topo", type=float, default=1.60, help="ADOTADO: base + 0,40 m (a legenda do ObraM não traz o topo)")
ap.add_argument("--qd-base", type=float, default=1.20, help="ObraM 016, legenda: 'QUADRO DE DISTRIBUIÇÃO … h=120cm (BASE)'")
ap.add_argument("--agrupar", choices=["numero", "quadro"], default="numero")
ap.add_argument("--lacuna-trechos", type=int, default=3,
                help="INFERIDO pela topologia: pedaço de circuito sem QD que chega ao seu QD (ou a outro pedaço do mesmo "
                     "número que chega) por até N trechos SEM nenhuma fiação recebe esses trechos, com os condutores do "
                     "trecho vizinho e aviso. 0 desliga")
ap.add_argument("--lacuna-m", type=float, default=3.0, help="comprimento máximo (m) da lacuna preenchida")
ap.add_argument("--local", default="Obra M · 016 pavimento tipo (do DWG)")
ap.add_argument("--prancha", default="016")
ap.add_argument("--contrapiso", type=float, default=0.05)
ap.add_argument("--saida", required=True)
a = ap.parse_args()

G = json.load(open(a.grafo))[a.vista]
R = yaml.safe_load(open(a.rascunho))
F = yaml.safe_load(open(a.fiacao))["detalhe"]
A = {e["id"]: e for e in G["arestas"]}
avisos = []

# ---------------------------------------------------------------- nós
TIPO = {"qd": "qd", "luz_teto": "luz", "sensor_presenca": "luz", "bloco_autonomo": "luz",
        "interruptor": "interruptor", "interruptor_campainha": "interruptor", "campainha": "interruptor",
        "tomada": "tomada", "tomada_interruptor": "tomada", "ponto_aquecedor": "tomada", "luz_parede": "tomada",
        "caixa": "caixa", "medidor": "caixa", "outro_eletrico": "caixa"}
nos = {}
for nid, r in R.items():
    t = TIPO.get(r["tipo"])
    if t is None:
        continue
    alt = r.get("altura")
    if t == "caixa" and alt is None:
        t = "passagem"                         # caixa octogonal/de passagem no plano do eletroduto
    if t in ("tomada", "interruptor") and alt is None:
        alt = 2.10 if r["tipo"] == "luz_parede" else 1.00
        avisos.append(f"{nid}: {r['tipo']} sem altura no nome do bloco; adotado {alt} m")
    if t == "luz":
        alt = a.H_teto                          # luminária no teto: 0 por eletroduto de teto; pelo piso, sobe a altura toda
    nos[nid] = {"rotulo": "/".join(r["simbolos"])[:60], "tipo": t, **({"altura": alt} if t not in ("qd", "passagem") else {})}
for e in A.values():                           # nó sem bloco: junção/ponta no plano do eletroduto
    for nid in (e["de"], e["para"]):
        if nid not in nos:
            nos[nid] = {"rotulo": nid, "tipo": "passagem"}

# ---------------------------------------------------------------- fiação por trecho
def conds(fnt):
    toks = [t.strip() for t in str(fnt or "").replace("\xa0", "").split(",") if t.strip()]
    out = collections.Counter()
    for t in toks:
        m = re.match(r"([FNTR])", t)
        if m:
            out[m.group(1)] += 1
    return out


def maioria(cont, padrao=None):
    return min(cont.items(), key=lambda kv: (-kv[1], str(kv[0])))[0] if cont else padrao


# "numero": a família do quadro (área comum QLNE × unidade QLN) separa o hall do apto — o QLNE-GUA também tem
# circuito 8 e o eletroduto do hall encosta no do chuveiro (8) do TIPB; TIPA × TIPB fica para o voto do QD
familia = lambda q: "QLNE" if q.upper().startswith("QLNE") else "QLN"
chave = (lambda q, c: (familia(q), c)) if a.agrupar == "numero" else (lambda q, c: (q, c))
por_circ_trecho = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
votos = collections.defaultdict(lambda: {"quadro": collections.Counter(), "bitola": collections.Counter(),
                                         "bitola_R": collections.Counter(), "descricao": collections.Counter()})
for aid, regs in F.items():
    if aid not in A:
        continue
    for r in regs:
        q, c = (r.get("quadro") or "?").strip(), str(r.get("circuito") or "?").replace("\xa0", "").strip()
        k = conds(r.get("condutores"))
        if not k:
            continue
        kk = chave(q, c)
        atual = por_circ_trecho[kk][aid]
        for f_, n_ in k.items():
            atual[f_] = max(atual[f_], n_)
        v = votos[(kk, aid)]
        v["quadro"][q] += 1
        if r.get("bitola"): v["bitola"][float(r["bitola"])] += 1
        if r.get("bitola_retorno"): v["bitola_R"][float(r["bitola_retorno"])] += 1
        if (r.get("descricao") or "").strip(): v["descricao"][r["descricao"].strip()] += 1


def componentes(trs):
    """Componentes conexos dos trechos, sem atravessar nó de QD (determinístico: semente = menor id)."""
    viz = collections.defaultdict(set)
    for aid in trs:
        e = A[aid]
        viz[e["de"]].add(aid); viz[e["para"]].add(aid)
    pendentes = set(trs)
    while pendentes:
        semente = min(pendentes); pendentes.discard(semente)
        comp, fila = {semente}, [semente]
        while fila:
            x = fila.pop()
            for nid in (A[x]["de"], A[x]["para"]):
                if a.agrupar == "numero" and nos.get(nid, {}).get("tipo") == "qd":
                    continue
                for y in sorted(viz[nid]):
                    if y in pendentes:
                        pendentes.discard(y); comp.add(y); fila.append(y)
        yield comp


# ---------------------------------------------------------------- lacunas: trecho sem chamada no meio do circuito
inferidos = []
if a.lacuna_trechos and a.agrupar == "numero":
    anotados = {aid for trs in por_circ_trecho.values() for aid in trs}
    livres = set(A) - anotados
    inc = collections.defaultdict(list)
    for e in A.values():
        inc[e["de"]].append(e["id"]); inc[e["para"]].append(e["id"])
    eh_qd = lambda n: nos.get(n, {}).get("tipo") == "qd"
    for kk in sorted(por_circ_trecho, key=str):
        trs = por_circ_trecho[kk]
        comps = list(componentes(trs))
        nos_de = lambda comp: {n for x in comp for n in (A[x]["de"], A[x]["para"])}
        alvo = set()
        for comp in comps:
            ns = nos_de(comp)
            if any(eh_qd(n) for n in ns):
                alvo |= ns
        for comp in comps:
            ns = nos_de(comp)
            if any(eh_qd(n) for n in ns):
                continue
            # busca em largura só por trechos sem fiação; para ao tocar um QD ou um pedaço que chega ao QD
            fila = [(n, [], 0.0) for n in sorted(ns) if not eh_qd(n)]
            vistos_ = {n for n, _, _ in fila}
            achou = None
            while fila and not achou:
                n, cam, m = fila.pop(0)
                for aid in sorted(inc[n]):
                    if aid not in livres or aid in cam:
                        continue
                    e = A[aid]
                    o = e["para"] if e["de"] == n else e["de"]
                    m2 = m + e["comprimento_m"]
                    if len(cam) + 1 > a.lacuna_trechos or m2 > a.lacuna_m:
                        continue
                    if eh_qd(o) or o in alvo:
                        achou = (cam + [aid], n if not cam else None); break
                    if o not in vistos_:
                        vistos_.add(o); fila.append((o, cam + [aid], m2))
            if not achou:
                continue
            caminho = achou[0]
            # condutores: os do trecho do pedaço que encosta no início da lacuna (o maior, se houver mais de um)
            inicio = A[caminho[0]]["de"] if A[caminho[0]]["de"] in ns else A[caminho[0]]["para"]
            viz = [x for x in comp if inicio in (A[x]["de"], A[x]["para"])]
            base = max((trs[x] for x in sorted(viz)), key=lambda c: (sum(c.values()), sorted(c.items())))
            for aid in caminho:
                trs[aid] = collections.Counter(base)
                inferidos.append((kk, aid, A[aid]["comprimento_m"]))
                avisos.append(f"trecho {aid} sem chamada: circuito nº {kk[1]} ({kk[0]}) INFERIDO pela topologia "
                              f"({' '.join(f'{k}{v}' for k, v in sorted(base.items()))}; liga pedaço sem QD ao QD)")

circuitos = {}
pedacos = collections.Counter()
m_sem_qd = 0.0
for kk in sorted(por_circ_trecho, key=str):
    trs = por_circ_trecho[kk]
    grupos = collections.defaultdict(set)
    k = 0
    for comp in componentes(trs):
        qds = sorted({nid for x in comp for nid in (A[x]["de"], A[x]["para"]) if nos.get(nid, {}).get("tipo") == "qd"})
        if qds:
            grupos[("@", qds[0])] |= comp
            pedacos["com QD"] += 1
        else:
            k += 1
            grupos[("#", k)] = comp
            pedacos["sem QD"] += 1
            m_sem_qd += sum(A[x]["comprimento_m"] for x in comp)
    for (sep, ref), comp in sorted(grupos.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        soma = {f: collections.Counter() for f in ("quadro", "bitola", "bitola_R", "descricao")}
        for x in comp:
            for f in soma: soma[f].update(votos[(kk, x)][f])
        q = kk[0] if a.agrupar == "quadro" else maioria(soma["quadro"], "?")
        c = kk[1]
        nome = f"{q}:{c}{sep}{ref}"
        if len(soma["quadro"]) > 1:
            avisos.append(f"circuito {nome}: quadro por voto {dict(soma['quadro'])}")
        if sep == "#":
            avisos.append(f"circuito {nome} ({len(comp)} trechos) não chega a nenhum QD")
        b = float(maioria(soma["bitola"], 2.5))
        br = float(maioria(soma["bitola_R"], b))
        circuitos[nome] = {"descricao": maioria(soma["descricao"], "?"), "origem": q,
                           "bitola": {"F": b, "N": b, "T": b, "R": br},
                           "trechos": {aid: " ".join(f"{f_}{n_ if n_ > 1 else ''}" for f_, n_ in sorted(trs[aid].items()))
                                       for aid in sorted(comp)}}

# o QD decide o quadro: maioria dos circuitos que saem dele (ObraM: 36 QDs, cada um com 0–1 voto divergente)
if a.agrupar == "numero":
    por_qd = collections.defaultdict(collections.Counter)
    for nome, C in circuitos.items():
        if "@" in nome:
            por_qd[nome.split("@")[1]][C["origem"]] += 1
    for nome in sorted(circuitos):
        if "@" not in nome:
            continue
        qd_ = nome.split("@")[1]
        q_qd = maioria(por_qd[qd_])
        C = circuitos[nome]
        if C["origem"] != q_qd:
            avisos.append(f"circuito {nome}: voto do circuito {C['origem']} × quadro do QD {q_qd} (adotado o do QD)")
            novo = f"{q_qd}:{nome.split(':', 1)[1]}"
            C["origem"] = q_qd
            circuitos[novo] = circuitos.pop(nome)

sem_fiacao = sorted(set(A) - {aid for C in circuitos.values() for aid in C["trechos"]})
ambiguas = []
for aid in sorted(F):
    vistos_ = set()
    for r in F[aid]:
        if r.get("ambigua_com") and (r.get("chamada"), "s") not in vistos_:
            vistos_.add((r.get("chamada"), "s"))
            ambiguas.append(f"trecho {aid}: a seta da chamada {r.get('chamada') or '(bloco LINK)'} está a < 2 cm também do "
                            f"trecho {r['ambigua_com']} (feixe); fiação posta no {aid}")
        if r.get("quadro_ambiguo_com"):
            ambiguas.append(f"trecho {aid}: circuito {r.get('circuito')} — bloco LINK mais próximo diz {r.get('quadro')}, "
                            f"outro quase à mesma distância diz {r['quadro_ambiguo_com']}")
metodo = ("motor C6 — DWG: trecho e comprimento do modelo; fiação das chamadas (seta → trecho, tiques → condutores); "
          "quadro pelo QD; seção pelo bloco LINK")
leitura = {"grafo": os.path.abspath(a.grafo), "vista": a.vista, "local": a.local,
           "repeticoes": 1, "prancha": a.prancha, "origem": "QLN", "grupo": "DWG",
           "alturas": {"H_teto": a.H_teto, "contrapiso": a.contrapiso, "qd_topo": a.qd_topo, "qd_base": a.qd_base},
           "sobra": {"caixa_m": 0.15, "quadro_m": 0.50}, "metodo": metodo,
           "avisos_leitura": ambiguas + avisos + [f"{len(sem_fiacao)} trechos sem fiação (fora do cálculo): "
                                                   + ", ".join(sem_fiacao)],
           "nos": nos, "circuitos": circuitos,
           "_dwg": {"agrupar": a.agrupar, "inferidos_topologia": [[str(k), x, m] for k, x, m in inferidos], "trechos_sem_fiacao": sem_fiacao, "avisos": avisos, "ambiguas": len(ambiguas)}}
yaml.safe_dump(leitura, open(a.saida, "w"), allow_unicode=True, sort_keys=False)
print(f"nós: {len(nos)} ({dict(collections.Counter(v['tipo'] for v in nos.values()))})")
print(f"circuitos ({a.agrupar}): {len(circuitos)} · pedaços com QD {pedacos['com QD']}, sem QD {pedacos['sem QD']} "
      f"({m_sem_qd:.1f} m de eletroduto) · trechos com fiação: {len(A) - len(sem_fiacao)} de {len(A)} · sem fiação: {len(sem_fiacao)} "
      f"({sum(A[x]['comprimento_m'] for x in sem_fiacao):.1f} m)")
print(f"lacunas preenchidas pela topologia: {len(inferidos)} trecho×circuito, {len({x[1] for x in inferidos})} trechos, "
      f"{sum(m for _, m in {(x[1], x[2]) for x in inferidos}):.1f} m de eletroduto")
print(f"avisos: {len(avisos)} (circuito sem QD: {sum(1 for x in avisos if 'não chega' in x)}; "
      f"quadro misturado: {sum(1 for x in avisos if 'por voto' in x)}; quadro pelo QD: {sum(1 for x in avisos if 'adotado o do QD' in x)})")
