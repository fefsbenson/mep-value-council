"""Cômodos (dor 6) — polígono de cada ambiente com nome e o cômodo de cada nó do grafo.

Porte do `comodos.py` da sessão Mega Brain (mep-open-source/shx), com o leitor SHX da squad.

1. Barreiras: traços das camadas de revestimento/alvenaria/portas (no TAG quem fecha o cômodo é o contorno de
   REVESTIMENTO, ARQ-REV; a alvenaria quase não vem no PDF). Engrossadas por `--folga-pt` (microfolgas).
2. Faces: recorte da vista menos as barreiras; face com área ≥ `--area-min-m2`.
3. Nome: texto na camada de nome de ambiente — SHX (`levantamento-shx.py`) ou texto real do PDF (`--nomes texto-real`);
   a menor face que contém o centro do nome é o cômodo. Face com vários nomes = espaço integrado.
4. Nó → cômodo: a face que contém o centro do nó (ou a até `--folga-m`, ponto na parede).
5. Regras (decisões do Map, 13/10): espaço integrado sem o nome escrito → regra pelo USO (texto SHX perto do nó:
   MLS/tanque → A.S; bancada/FEL/COOK/geladeira/depurador → COZINHA) ou por CIRCUITO (todos os circuitos do nó são de
   cozinha pela descrição do unifilar); nó a ≤ `--ambiguo-m` de 2+ faces = `ambiguo` + `candidatos`, sem decidir;
   outro cômodo a ≤ 0,20 m = `aviso` (conferir de que lado o ponto é acessado).
6. Face do nome que encosta no corte da vista = cômodo aberto: o nome fica sem polígono, com aviso.
7. Com `--simbolos`: cômodo de cada símbolo do nó (conjunto numa parede pode servir dois cômodos).
8. Com `--alturas`: altura do ponto × uso do cômodo (aviso, não erro; a tabela é do operador).

Saída YAML (`--saida`), com os MESMOS ids de nó da leitura (Sxx/Lxx) para juntar ao `nos:` dela:
  nos: {Sxx: {comodo, comodo_por_regra?, face?, ambiguo?, candidatos?, centro_em?, aviso?, aviso_rotulo?,
              conferir_leitura?, por_simbolo?, face_id?}}
9. Com `--leitura`/`--gabarito`: `conferir_leitura` quando o rótulo cita outro ambiente ou o uso do ponto não combina
   (aviso_rotulo) — o rótulo pode estar errado; nada muda sozinho.
  comodos: [{nome, area_m2, face_id, integrado_com}] · conferencia_altura (--alturas) · placar (--gabarito)
`--json` grava também todas as faces (F01…, com e sem nome; pt da página), para auditoria e para nomear à mão
quando a prancha não traz nome de ambiente (AltoQi).

Uso:
  PY=${MVC_PYTHON:-python3}
  FONTES="$MVC_SHX_FONTES"
  $PY scripts/levantamento-shx.py PRANCHA.pdf --camadas "NV2-ARQ-TXT-NOM" --fontes "$FONTES" --saida nomes.json
  $PY scripts/levantamento-comodos.py PRANCHA.pdf nomes.json g011.json --saida comodos_A.yaml \
      [--textos texto.json] [--circuitos-desc leitura_A.yaml] [--leitura-shx leitura_shx_A.yaml] \
      [--alturas data/alturas-por-uso.yaml --projetista hpf --leitura leitura_A.yaml | --simbolos s011.json] \
      [--gabarito leitura_A.yaml] [--json comodos_A.json]
  Texto real (AltoQi etc.): nomes.json → `texto-real` e `--camada-nome` com a camada (ou "" para todas) e
  `--nomes-regex` com os nomes aceitos.
"""
import argparse
import json
import re
import unicodedata

import pymupdf
import yaml
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

# regra pelo USO do ponto (texto perto do nó) no espaço integrado sem o nome escrito
USO = [(r"\bMLS\b|TANQUE|M\.?L\.?R|SECAR", "A.S"),
       (r"BANCADA|\bFEL\b|COOK|GELADEIRA|DEPURADOR|COIFA|MICRO", "COZINHA")]
CIRC_COZINHA = r"(?i)cozinha|bancada|\bFEL\b|COOK|geladeira|depurador|forno|cooktop"
# aviso "rótulo × cômodo" (decisão do coordenador, 14/10): cômodo de uso próprio só combina com circuito cuja descrição
# cita esse uso; cômodo comum (dormitório, estar…) combina com circuito genérico ou que o cite. Iluminação combina sempre.
# BANHO NÃO é uso próprio (coordenador, 14/10): tomada de banheiro em circuito de tomadas de uso geral é normal
# (NBR 5410); cozinha, A.S. e terraço costumam ter circuito próprio no projeto.
USO_COMODO = {"TERRACO": r"(?i)terra[çc]o|varanda|sacada",
              "COZINHA": r"(?i)cozinha|bancada|geladeira|depurador|forno|cook|coifa|micro|lava-?lou",
              "A.S": r"(?i)servi[çc]o|\bMLS\b|lava e seca|tanque|lavanderia"}
CIRC_LUZ = r"(?i)ilumina|luz|l[âa]mpada"
TITULO = r"(APTO|TIPO|FINAL|UNIDADE|PAV|PLANTA|ESC\.?|ESCALA)\b"     # título da planta, não cômodo
NOMES_PADRAO = (r"(?i)^(DORM|SU[IÍ]TE|QUARTO|ESTAR|SALA|JANTAR|LIVING|COZINHA|COPA|A\.?S\.?$|[ÁA]REA DE SERV|SERVI[ÇC]O|"
                r"LAVANDERIA|BANHO|BWC|WC|LAVABO|SANIT|TERRA[ÇC]O|VARANDA|SACADA|CIRCULA|HALL|CORREDOR|ESCRIT|HOME|"
                r"CLOSET|DEP[ÓO]SITO|DESPENSA|GOURMET|SHAFT|"
                # área comum
                r"PORTARIA|DELIVERY|MERCADO|VESTI[ÁA]RIO|FUNC|DML|D\.G\.|FESTAS|SAL[ÃA]O|ACADEMIA|FITNESS|BRINQUEDO|"
                r"PISCINA|COWORKING|LIXO|BICICLET|MEDI[ÇC][ÃA]O|GERADOR|ELEV|ESCADA|JARDIM|CLAUSURA|A\.P\.A|"
                r"ESTACIONAMENTO|GARAGEM|RECEP[ÇC][ÃA]O|ADMINISTRA|ZELADORIA|RESERVAT[ÓO]RIO)")
# gabarito: ambiente citado no rótulo da leitura do agente → nome na planta (entrada/hall ficam fora: não é nome
# de ambiente escrito na planta do TAG)
GAB = [(r"terra[çc]o|varanda|sacada", "TERRACO"), (r"\bbanho\b|banheiro|lavabo|\bwc\b", "BANHO"),
       (r"dorm\w*\.?\s*(\d)?", "DORMITORIO"), (r"\bestar\b|\bsala\b", "ESTAR"),
       (r"a\.\s*servi[çc]o|[áa]rea de servi[çc]o", "A.S"), (r"cozinha", "COZINHA")]


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.upper()) if unicodedata.category(c) != "Mn")


def tracos(pag, chaves, clip):
    linhas = []
    for d in pag.get_drawings():
        cam = d.get("layer") or ""
        if not any(k in cam for k in chaves):
            continue
        for it in d["items"]:
            if it[0] == "l":
                seg = [(it[1].x, it[1].y), (it[2].x, it[2].y)]
            elif it[0] == "c":
                p0, p1, p2, p3 = it[1:5]
                seg = [(((1 - t) ** 3) * p0.x + 3 * ((1 - t) ** 2) * t * p1.x + 3 * (1 - t) * t * t * p2.x + t ** 3 * p3.x,
                        ((1 - t) ** 3) * p0.y + 3 * ((1 - t) ** 2) * t * p1.y + 3 * (1 - t) * t * t * p2.y + t ** 3 * p3.y)
                       for t in [k / 8 for k in range(9)]]
            elif it[0] == "re":
                r = it[1]
                seg = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1), (r.x0, r.y0)]
            elif it[0] == "qu":
                q = it[1]
                seg = [(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)]
            else:
                continue
            ls = LineString(seg)
            if ls.length > 0 and ls.intersects(clip):
                linhas.append(ls)
    return linhas


def nomes_texto_real(pag, camada, padrao):
    """Nomes de ambiente na camada de texto do PDF (texto real, não SHX): uma string por linha do get_text."""
    saida = []
    camadas_span = {}
    if camada:   # o texttrace traz a camada (OCG) de cada span; get_text não
        for t in pag.get_texttrace():
            camadas_span.setdefault(round(t["bbox"][0], 1), t.get("layer") or "")
    for b in pag.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            txt = " ".join(s["text"] for s in ln["spans"]).strip()
            if not txt or not re.search(padrao, txt):
                continue
            x0, y0, x1, y1 = ln["bbox"]
            cam = camadas_span.get(round(ln["spans"][0]["bbox"][0], 1), "")
            if camada and camada not in cam:
                continue
            saida.append({"texto": txt, "caixa": [x0, y0, x1, y1], "camada": cam or "texto-real"})
    return saida


def combina(comodo, descricao):
    """Circuito (pela descrição do unifilar) × cômodo atribuído. Sem descrição = não julga (combina)."""
    if not descricao or re.search(CIRC_LUZ, descricao):
        return True
    c = sem_acento(comodo)
    proprio = next((u for u in USO_COMODO if c.startswith(u)), None)
    if proprio:
        return bool(re.search(USO_COMODO[proprio], descricao))
    cita_outro = any(re.search(r, descricao) for r in USO_COMODO.values())
    return not cita_outro or sem_acento(descricao).find(c[:4]) >= 0


def gabarito_de(rotulo):
    """(nome normalizado, nº do dormitório) do ambiente citado primeiro no rótulo, ou None."""
    achados = []
    for padrao, nome in GAB:
        m = re.search(padrao, rotulo, re.I)
        if m:
            achados.append((m.start(), nome, m.group(1) if nome == "DORMITORIO" else None))
    return min(achados)[1:] if achados else None


def confere(gab, comodo):
    nome, num = gab
    c = sem_acento(comodo or "")
    if nome == "A.S":
        return c.startswith("A.S") or "SERVICO" in c
    if nome == "DORMITORIO":
        return c.startswith("DORM") and (not num or c.endswith(num))
    return c.startswith(nome)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("nomes", help="saída do levantamento-shx.py na camada de nomes, ou 'texto-real'")
    ap.add_argument("grafo")
    ap.add_argument("--vista", default="planta")
    ap.add_argument("--pagina", type=int, default=0)
    ap.add_argument("--clip", nargs=4, type=float, help="padrão: o clip do grafo")
    ap.add_argument("--camadas-barreira", default="ARQ-REV,ARQ-ALV,ARQ-POR",
                    help="trecho do nome da camada (contém); TAG: o revestimento (ARQ-REV) fecha cada cômodo")
    ap.add_argument("--camada-nome", default="NV2-ARQ-TXT-NOM",
                    help="camada(s) dos nomes, separadas por vírgula (SHX: nome exato; texto real: trecho do nome)")
    ap.add_argument("--nomes-regex", default=NOMES_PADRAO, help="nomes aceitos como ambiente (SHX ou texto real)")
    ap.add_argument("--area-min-m2", type=float, default=0.8)
    ap.add_argument("--folga-m", type=float, default=0.15)
    ap.add_argument("--folga-pt", type=float, default=0.4, help="meia espessura da barreira (fecha microfolgas)")
    ap.add_argument("--textos", help="texto lido da planta (levantamento-shx.py) para a regra de uso")
    ap.add_argument("--raio-uso-pt", type=float, default=22, help="distância do texto à CAIXA do nó")
    ap.add_argument("--ambiguo-m", type=float, default=0.05, help="outro cômodo a até isto do nó (meia parede)")
    ap.add_argument("--aviso-m", type=float, default=0.20, help="outro cômodo a até isto do nó = aviso")
    ap.add_argument("--aviso-rotulo-m", type=float, default=0.25,
                    help="outra face (com ou sem nome) a até isto do nó E circuito que não combina com o cômodo = aviso")
    ap.add_argument("--circuitos-desc", help="YAML com circuitos: {nome: {descricao}} (unifilar) — desempate por circuito")
    ap.add_argument("--leitura-shx", help="saída do levantamento-shx-leitura.py (rótulo '(n)' e circuitos por trecho)")
    ap.add_argument("--alturas", help="tabela de altura por uso (data/alturas-por-uso.yaml)")
    ap.add_argument("--projetista", help="bloco de --alturas a usar (ex.: hpf)")
    ap.add_argument("--leitura", help="leitura do agente: tipo e altura de cada nó, para a conferência de altura")
    ap.add_argument("--simbolos", help="saída do levantamento-simbolos.py: tipo e altura da legenda (sem leitura)")
    ap.add_argument("--gabarito", help="leitura do agente: placar contra o ambiente citado no rótulo do nó")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--json", help="também grava os polígonos (pt) neste JSON")
    a = ap.parse_args()

    G = json.load(open(a.grafo))[a.vista]
    mpt = G["m_por_pt"]
    clip = box(*(a.clip or G["clip"]))
    pag = pymupdf.open(a.pdf)[a.pagina]
    chaves = [c.strip() for c in a.camadas_barreira.split(",") if c.strip()]
    avisos = []

    linhas = tracos(pag, chaves, clip)
    if not linhas:
        avisos.append(f"nenhum traço nas camadas de barreira {chaves}: confira os nomes das camadas da prancha")
    paredes = unary_union([ls.buffer(a.folga_pt, cap_style=2) for ls in linhas]) if linhas else None
    resto = clip.difference(paredes) if paredes is not None else clip
    partes = list(resto.geoms) if hasattr(resto, "geoms") else [resto]
    faces = [f for f in partes if f.area * mpt * mpt >= a.area_min_m2]
    faces.sort(key=lambda f: (round(f.bounds[1]), round(f.bounds[0])))   # F01, F02… em ordem de leitura (estável)

    if a.nomes == "texto-real":
        brutos = nomes_texto_real(pag, a.camada_nome, a.nomes_regex)
    else:
        camadas_nome = {c.strip() for c in a.camada_nome.split(",")}
        brutos = [s for s in json.load(open(a.nomes))["strings"] if s.get("camada") in camadas_nome
                  and re.search(a.nomes_regex, s["texto"].strip())]
    nomes = [s for s in brutos if s["texto"].strip() and "?" not in s["texto"]
             and not re.match(TITULO, s["texto"].strip()) and clip.contains(
                 Point((s["caixa"][0] + s["caixa"][2]) / 2, (s["caixa"][1] + s["caixa"][3]) / 2))]
    if not nomes:
        avisos.append(f"nenhum nome de ambiente na camada '{a.camada_nome}' dentro do recorte")

    comodos = []
    for s in nomes:
        x0, y0, x1, y1 = s["caixa"]
        c = Point((x0 + x1) / 2, (y0 + y1) / 2)
        cont = sorted((f for f in faces if f.contains(c)), key=lambda f: f.area)
        reg = {"nome": s["texto"].strip(), "_c": c, "_f": cont[0] if cont else None}
        if not cont:
            reg["aviso"] = "nenhuma face fechada contém o nome"
        elif cont[0].exterior.distance(clip.exterior) < 1.0:   # um cômodo não encosta no corte da vista
            reg["_f"] = None
            reg["aviso"] = (f"face do nome vaza até a borda do recorte ({cont[0].area * mpt * mpt:.0f} m²): "
                            "cômodo aberto (porta/esquadria fora das camadas de barreira?)")
        comodos.append(reg)
    com_face = [c for c in comodos if c["_f"] is not None]
    for c in com_face:   # espaço integrado (estar + cozinha + A.S. sem parede): a mesma face recebe vários nomes
        c["integrado_com"] = [o["nome"] for o in com_face if o is not c and o["_f"] is c["_f"]] or None

    # textos para a regra de uso e circuitos de cada nó para o desempate
    txts = []
    if a.textos:
        txts = [t for t in json.load(open(a.textos))["strings"] if t["texto"].strip() and "?" not in t["texto"]]
    desc, circ_no = {}, {}
    if a.circuitos_desc:
        desc = {str(k): str((v or {}).get("descricao", ""))
                for k, v in (yaml.safe_load(open(a.circuitos_desc)).get("circuitos") or {}).items()}
    if a.leitura_shx:
        ls_ = yaml.safe_load(open(a.leitura_shx))
        for nid, r in (ls_.get("nos") or {}).items():
            m = re.fullmatch(r"\((\w+)\)", str(r.get("rotulo") or ""))
            if m:
                circ_no.setdefault(nid, set()).add(m.group(1))
        for e in G["arestas"]:
            for c in (ls_.get("circuitos_por_tracinho") or {}).get(e["id"], []):
                for tok in str(c).split():
                    if tok != "-":
                        for nid in (e["de"], e["para"]):
                            circ_no.setdefault(nid, set()).add(tok)

    folga, amb, avi = a.folga_m / mpt, a.ambiguo_m / mpt, a.aviso_m / mpt
    nos = {}
    def comodo_do_ponto(p):
        dentro = sorted((c for c in com_face if c["_f"].contains(p)), key=lambda c: (c["_c"].distance(p), c["nome"]))
        if not dentro:   # ponto na parede: a face mais perto até a folga (face com vários nomes: o nome mais perto)
            perto = sorted(((c["_f"].distance(p), c["_c"].distance(p), c["nome"], k) for k, c in enumerate(com_face)))
            if perto and perto[0][0] <= folga:
                face = com_face[perto[0][3]]["_f"]
                dentro = sorted((c for c in com_face if c["_f"] is face), key=lambda c: (c["_c"].distance(p), c["nome"]))
        return dentro[0] if dentro else None

    def comodo_do_simbolo(d, reg):
        """Cômodo do símbolo pelo centro dele; na mesma face do nó, herda a regra do nó (uso/circuito)."""
        r_ = comodo_do_ponto(Point(*d["xy_pt"]))
        if r_ and reg.get("comodo_por_regra") and r_["nome"] == reg.get("face"):
            return reg["comodo"]
        return r_["nome"] if r_ else None

    # símbolos de cada nó (levantamento-simbolos.py): o conjunto de tomadas numa parede pode ter um símbolo de cada lado
    sim_nos = (json.load(open(a.simbolos)).get(a.vista, {}).get("nos") or {}) if a.simbolos else {}
    for n in G["nos"]:
        nid, p = n["id"], Point(*n["xy_pt"])
        ref = comodo_do_ponto(p)
        reg = {"comodo": ref["nome"] if ref else None}

        faces_perto = []
        for c in com_face:
            if c["_f"].distance(p) <= amb and all(c["_f"] is not o["_f"] for o in faces_perto):
                faces_perto.append(c)
        if len(faces_perto) >= 2:
            reg = {"comodo": None, "ambiguo": True, "candidatos": sorted({c["nome"] for c in faces_perto}),
                   "centro_em": ref["nome"] if ref else None}
        elif ref:
            nomes_face = [c["nome"] for c in com_face if c["_f"] is ref["_f"]]
            escritos = {sem_acento(x) for x in nomes_face}
            caixa_no = box(*n["bbox_pt"])
            perto_txt = " ".join(t["texto"].upper() for t in txts if Point(
                (t["caixa"][0] + t["caixa"][2]) / 2, (t["caixa"][1] + t["caixa"][3]) / 2).distance(caixa_no) <= a.raio_uso_pt)
            for padrao, nome in USO:
                if re.search(padrao, perto_txt) and not any(e.startswith(nome) for e in escritos):
                    reg = {"comodo": nome, "comodo_por_regra": "uso", "face": ref["nome"], "texto_perto": perto_txt[:60]}
                    break
            # desempate por CIRCUITO: espaço sem "COZINHA" escrito e TODOS os circuitos do nó são de cozinha
            if "comodo_por_regra" not in reg and circ_no.get(nid) and not any(e.startswith("COZINHA") for e in escritos):
                if all(re.search(CIRC_COZINHA, desc.get(c, "") + " " + c) for c in circ_no[nid]):
                    reg = {"comodo": "COZINHA", "comodo_por_regra": "circuito", "face": ref["nome"],
                           "circuitos": sorted(circ_no[nid])}
        if reg.get("comodo"):
            face_no = ref["_f"]
            outros = sorted({c["nome"] for c in com_face if c["_f"] is not face_no and c["_f"].distance(p) <= avi})
            if outros:
                reg["aviso"] = (f"centro do símbolo em {reg.get('face', reg['comodo'])}; conferir de que lado o ponto "
                                f"é acessado (vizinho: {', '.join(outros)})")
        # o QD leva todos os circuitos: não é ponto de uso (símbolo de quadro; sem --simbolos, 3+ circuitos de força)
        e_qd = any(str(d.get("tipo", "")).startswith("quadro") for d in sim_nos.get(nid) or []) or (
            not sim_nos and sum(1 for c in circ_no.get(nid, ()) if not re.search(CIRC_LUZ, desc.get(c, ""))) >= 3)
        if reg.get("comodo") and circ_no.get(nid) and desc and not e_qd:
            face_no = ref["_f"]
            perto_outra = any(f is not face_no and f.distance(p) <= a.aviso_rotulo_m / mpt for f in faces)
            nao_combina = [c for c in sorted(circ_no[nid]) if not combina(reg["comodo"], desc.get(c, ""))]
            if perto_outra and nao_combina:
                reg["aviso_rotulo"] = (f"circuito {', '.join(nao_combina)} ({desc.get(nao_combina[0], '')[:40]}) não "
                                       f"combina com {reg['comodo']} e há outro espaço a ≤ {a.aviso_rotulo_m:.2f} m: "
                                       "conferir o cômodo")
        por_simbolo = []
        for d in sim_nos.get(nid) or []:
            por_simbolo.append({"tipo": d.get("tipo"), "xy_pt": d["xy_pt"], "comodo": comodo_do_simbolo(d, reg)})
        if len({s["comodo"] for s in por_simbolo}) > 1:   # só grava quando os símbolos do nó caem em cômodos diferentes
            reg["por_simbolo"] = por_simbolo
        # face do nó (com ou sem nome): sem nome de ambiente na prancha, o agente nomeia as faces uma vez
        fid = next((k for k, f in enumerate(faces) if f.contains(p)), None)
        if fid is None:
            dist = sorted((f.distance(p), k) for k, f in enumerate(faces))
            fid = dist[0][1] if dist and dist[0][0] <= folga else None
        if fid is not None:
            reg["face_id"] = f"F{fid + 1:02d}"
        nos[nid] = reg

    # conferência "rótulo da leitura × cômodo da ferramenta": quem pode estar errado é o rótulo; não muda nada sozinho
    arq_rot = a.leitura or a.gabarito
    if arq_rot:
        for nid, r in (yaml.safe_load(open(arq_rot)).get("nos") or {}).items():
            reg = nos.get(nid)
            if not reg or not reg.get("comodo"):
                continue
            rot = str(r.get("rotulo") or "")
            g = gabarito_de(rot)
            if (g and not confere(g, reg["comodo"])) or reg.get("aviso_rotulo"):
                motivo = "ambiente do rótulo" if g and not confere(g, reg["comodo"]) else "uso do ponto"
                reg["conferir_leitura"] = f"conferir: leitura diz '{rot}', desenho diz {reg['comodo']} ({motivo})"

    saida = {"pdf": a.pdf, "grafo": a.grafo, "vista": a.vista,
             "parametros": {"camadas_barreira": chaves, "camada_nome": a.camada_nome, "area_min_m2": a.area_min_m2,
                            "folga_m": a.folga_m, "ambiguo_m": a.ambiguo_m, "aviso_m": a.aviso_m},
             "faces_total": len(faces),
             "comodos": [{"nome": c["nome"], "area_m2": round(c["_f"].area * mpt * mpt, 2) if c["_f"] else None,
                          "face_id": next((f"F{k + 1:02d}" for k, f in enumerate(faces) if f is c["_f"]), None),
                          "integrado_com": c.get("integrado_com"), **({"aviso": c["aviso"]} if c.get("aviso") else {})}
                         for c in comodos],
             "nos": nos}

    if a.alturas:
        pontos = []
        if a.leitura:
            for nid, r in (yaml.safe_load(open(a.leitura)).get("nos") or {}).items():
                c_ = (nos.get(nid) or {}).get("comodo")
                if r.get("altura") is not None:
                    pontos.append((nid, str(r.get("tipo") or ""), [r["altura"]], c_, "leitura"))
                # altura_por_circuito = outro ponto na mesma caixa ("cx S + tomada (4)"): na leitura é a tomada
                alts = [x for x in (r.get("altura_por_circuito") or {}).values() if x is not None]
                if alts:
                    pontos.append((nid, "tomada", alts, c_, "leitura (altura_por_circuito)"))
        else:
            for nid, dets in sorted(sim_nos.items()):
                for d in dets:
                    pontos.append((nid, d.get("tipo") or "", [d["altura"]] if d.get("altura") is not None else [],
                                   comodo_do_simbolo(d, nos.get(nid) or {}), "legenda"))
        saida["conferencia_altura"] = conferir_alturas(a, pontos, avisos)
    if a.gabarito:
        saida["placar"] = placar(a.gabarito, nos)
    saida["avisos"] = avisos
    with open(a.saida, "w") as f:
        f.write(f"# levantamento-comodos.py — {len(faces)} faces, {len(nomes)} nomes; ids de nó = os da leitura\n")
        yaml.safe_dump(saida, f, allow_unicode=True, sort_keys=False, width=140)
    if a.json:
        nome_face = {}
        for c in com_face:
            nome_face.setdefault(id(c["_f"]), []).append(c["nome"])
        json.dump({**saida, "faces": {f"F{k + 1:02d}": {"nomes": nome_face.get(id(f), []),
                                                       "area_m2": round(f.area * mpt * mpt, 2),
                                                       "poligono": [[round(x, 1), round(y, 1)] for x, y in f.exterior.coords],
                                                       "furos": [[[round(x, 1), round(y, 1)] for x, y in r.coords]
                                                                 for r in f.interiors]}
                                      for k, f in enumerate(faces)}}, open(a.json, "w"), ensure_ascii=False, indent=1)

    print(f"faces fechadas ≥ {a.area_min_m2} m²: {len(faces)} · nomes: {len(nomes)}")
    for c in saida["comodos"][:40]:
        integ = c.get("integrado_com") or []
        print(f"  {c['nome']:16s} {c['area_m2'] if c['area_m2'] is not None else '—'} m²  "
              f"{'integrado com ' + ', '.join(integ[:4]) + (f' +{len(integ) - 4}' if len(integ) > 4 else '') if integ else ''}"
              f"{c.get('aviso', '')}")
    if len(saida["comodos"]) > 40:
        print(f"  … +{len(saida['comodos']) - 40} nomes")
    print(f"nós com cômodo: {sum(1 for v in nos.values() if v.get('comodo'))} de {len(nos)} · "
          f"ambíguos: {sum(1 for v in nos.values() if v.get('ambiguo'))} · "
          f"por regra: {sum(1 for v in nos.values() if v.get('comodo_por_regra'))} · "
          f"com aviso: {sum(1 for v in nos.values() if v.get('aviso'))} · "
          f"aviso rótulo × cômodo: {sum(1 for v in nos.values() if v.get('aviso_rotulo'))} · "
          f"conferir leitura: {sum(1 for v in nos.values() if v.get('conferir_leitura'))}")
    if "placar" in saida:
        pl = saida["placar"]
        print(f"placar × gabarito: {pl['certos']}/{pl['total']} (errados {pl['errados']}, ambíguos {pl['ambiguos']}, "
              f"sem cômodo {pl['sem_comodo']})")
        for e in pl["divergencias"]:
            print(f"  {e['no']}: '{e['rotulo']}' → {e['ferramenta']}")
    if "conferencia_altura" in saida:
        ca = saida["conferencia_altura"]
        print(f"altura × uso: {ca['resumo']}")
    for av in avisos:
        print("AVISO:", av)


def conferir_alturas(a, pontos, avisos):
    """Altura do ponto × uso do cômodo. `pontos` = [(nó, tipo, [alturas], cômodo, fonte)]: fonte "leitura" (agente,
    por nó) ou "legenda" (levantamento-simbolos.py, por símbolo). Aviso, não erro: a tabela é do operador."""
    tab = yaml.safe_load(open(a.alturas))
    bloco = (tab.get("projetistas") or {}).get(a.projetista) if a.projetista else tab.get("generico")
    if not bloco:
        avisos.append(f"tabela de alturas sem o bloco '{a.projetista or 'generico'}'")
        return {"resumo": "sem tabela", "itens": []}
    usos = bloco.get("usos") or {}
    itens, cont = [], {"ok": 0, "divergente": 0, "sem_regra": 0}
    for nid, tipo, alts, comodo, fonte in pontos:
        familia = "tomada" if tipo.startswith("tomada") else "interruptor" if tipo.startswith("interruptor") else None
        if not familia or not alts or not comodo:
            continue
        uso = next((u for u, r in usos.items() if re.search((r or {}).get("comodo") or u, sem_acento(comodo))), None)
        permitidas = (usos.get(uso) or {}).get(familia) if uso else None
        if permitidas is None:
            permitidas = (bloco.get("padrao") or {}).get(familia)
        base = {"no": nid, "comodo": comodo, "tipo": tipo, "altura": alts, "fonte": fonte}
        if not permitidas:
            cont["sem_regra"] += 1
            itens.append({**base, "situacao": "sem regra (operador decide)"})
            continue
        fora = [x for x in alts if not any(abs(x - v) < 0.011 for v in permitidas)]
        cont["divergente" if fora else "ok"] += 1
        if fora:
            itens.append({**base, "uso": uso or "padrao", "permitidas": permitidas,
                          "situacao": "conferir (aviso, não erro)"})
    return {"projetista": a.projetista or "generico", "fonte_tabela": bloco.get("fonte"),
            "resumo": f"{cont['ok']} ok · {cont['divergente']} a conferir · {cont['sem_regra']} sem regra", "itens": itens}


def placar(arq, nos):
    gab = yaml.safe_load(open(arq)).get("nos") or {}
    total = certos = errados = ambiguos = sem = 0
    div = []
    for nid, r in gab.items():
        g = gabarito_de(str(r.get("rotulo") or ""))
        if not g or nid not in nos:
            continue
        total += 1
        reg = nos[nid]
        if reg.get("ambiguo"):
            ambiguos += 1
            res = "ambíguo: " + ", ".join(reg["candidatos"])
        elif not reg.get("comodo"):
            sem += 1
            res = None
        elif confere(g, reg["comodo"]):
            certos += 1
            continue
        else:
            errados += 1
            res = reg["comodo"]
        div.append({"no": nid, "rotulo": r.get("rotulo"), "ferramenta": res, "aviso": reg.get("aviso")})
    return {"fonte": arq, "criterio": "ambiente citado no rótulo do nó (terraço, banho, dorm., estar, a. serviço, cozinha)",
            "total": total, "certos": certos, "errados": errados, "ambiguos": ambiguos, "sem_comodo": sem,
            "divergencias": div}


if __name__ == "__main__":
    main()
