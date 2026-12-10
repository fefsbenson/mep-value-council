"""Dor 7 — unifilar e quadro de cargas → circuitos por quadro, num formato único (`quadros-motor/1`).

Três leitores, uma saída. Cada campo de cada circuito diz de onde veio (`fonte`), e o que é dedução de posição ou de
convenção sai marcado como INFERÊNCIA. O formato é aceito pelo `quadro-precificar.py` (além do BOM normalizado).

Subcomandos:
  unifilar  Unifilar com texto SHX explodido (ex.: TAG), lido antes pelo `levantamento-shx.py`.
            Leiautes: duas colunas (nº entre a potência e a descrição; disjuntor acima; fases no barramento),
            vertical (identificador embaixo; descrição/potência giradas; disjuntor ao lado) e comando de motor
            (disjuntor motor "VIDE TABELA": a corrente sai da tabela de faixa de ajuste pela potência em cv).
            Região de cada quadro: pelo título + moldura tracejada do PDF (`--pdf`), ou de `--regioes` (JSON
            {quadro: [x0,y0,x1,y1]}). Sem moldura, a região vai do título até o próximo título (INFERÊNCIA).
            DR por circuito: "IR"/"IDR" + "63A / 30 mA"; no barramento vale para os circuitos abaixo dele; na linha
            do circuito é próprio.
  tabela    Quadro de cargas em TABELA com texto real (ex.: ObraM QUA): CIRC. · DESCRIÇÃO · SEÇÃO · CURVA ·
            POT. R/S/T; disjuntor e polos pelo unifilar da mesma prancha ("UNI/BIP/TRI.16A"); DR pelo "63A 30mA".
  comparar  Placar campo a campo contra o BOM lido por agentes (`--bom bom_*.json`) ou contra os atributos dos
            blocos de circuito do DWG (`--blocos c1.json`, saída do dwg_para_c1). Casamento por quadro e nº.

Uso:
  python levantamento-quadros.py unifilar TEXTO.json [TEXTO2.json ...] --pdf PRANCHA.pdf [--regioes R.json]
         --prancha 023 --saida quadros.json
  python levantamento-quadros.py unifilar PRANCHA.pdf --pdf PRANCHA.pdf --prancha 05 --saida quadros.json   (texto real)
  python levantamento-quadros.py tabela PRANCHA.pdf --prancha 026 --saida quadros.json
  python levantamento-quadros.py comparar quadros.json [quadros2.json ...] --bom bom_A.json [bom_B.json ...]
         [--prancha 023] [--detalhe] [--saida placar.json]
  python levantamento-quadros.py comparar quadros.json [...] --blocos c1.json [--detalhe]
TEXTO2.json: camadas que o unifilar não lê (ex.: `FOLHA`, onde mora a tabela de motores do TAG).
"""
import argparse
import difflib
import json
import re
import unicodedata
from collections import Counter, defaultdict

FORMATO = "quadros-motor/1"

# ----------------------------------------------------------------------------------------------------------------
# Comum


def norm(t):
    return re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFD", str(t or "")).encode("ascii", "ignore").decode().upper())


def centro(s):
    x0, y0, x1, y1 = s["caixa"]
    return (x0 + x1) / 2, (y0 + y1) / 2


def dentro_de(s, r):
    cx, cy = centro(s)
    return r[0] <= cx <= r[2] and r[1] <= cy <= r[3]


RE_TITULO = re.compile(r"^(Q[A-Z]{1,4}|CCM)(?=[-‐. \d]|$)")   # QD, QGD, QF-B.INC, QLN-TIPA, QDLF‐1 ("‐" = U+2010)
RE_A = re.compile(r"^(\d{1,4})\s*A$")
RE_DR = re.compile(r"(\d{2,3})\s*A\s*/?\s*(\d{2,3})\s*mA", re.I)
RE_CV = re.compile(r"^(\d+(?:[.,]\d+)?(?:/\d+)?(?:\.\d+/\d+)?)\s*cv$", re.I)


def cv_valor(t):
    """'3/4' → 0,75 · '1.1/2' → 1,5 · '7,5' → 7,5."""
    t = t.lower().replace("cv", "").strip()
    m = re.fullmatch(r"(\d+)[.,](\d+)/(\d+)", t)
    if m:
        return int(m.group(1)) + int(m.group(2)) / int(m.group(3))
    m = re.fullmatch(r"(\d+)/(\d+)", t)
    if m:
        return int(m.group(1)) / int(m.group(2))
    try:
        return float(t.replace(",", "."))
    except ValueError:
        return None


# ----------------------------------------------------------------------------------------------------------------
# Região do quadro pelo título + moldura tracejada


def linhas_tracejadas(pdf, pagina=0, min_comp=60, min_tracos=4):
    """Traços axiais do PDF encadeados por coordenada (vão ≤ 10 pt). Fica o que tem ≥ min_tracos traços: a moldura
    do quadro é tracejada; linha cheia longa é barramento ou circuito."""
    import pymupdf
    p = pymupdf.open(pdf)[pagina]
    g = defaultdict(list)
    for d in p.get_drawings():
        for it in d["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if abs(a.y - b.y) < 0.3 and abs(a.x - b.x) > 0.5:
                g[("H", round((a.y + b.y) / 2))].append((min(a.x, b.x), max(a.x, b.x)))
            elif abs(a.x - b.x) < 0.3 and abs(a.y - b.y) > 0.5:
                g[("V", round((a.x + b.x) / 2))].append((min(a.y, b.y), max(a.y, b.y)))
    runs = []
    for (o, c), lst in g.items():
        lst.sort()
        cur = None
        for s0, s1 in lst:
            if cur and s0 - cur[1] <= 10:
                cur[1] = max(cur[1], s1)
                cur[2] += 1
            else:
                if cur:
                    runs.append((o, c, *cur))
                cur = [s0, s1, 1]
        if cur:
            runs.append((o, c, *cur))
    return [r for r in runs if r[3] - r[2] >= min_comp and r[4] >= min_tracos], (p.rect.width, p.rect.height)


def titulos(S):
    """Títulos de quadro: nome tipo QD/QF/QGD/QTA… no maior corpo de texto entre os nomes de quadro da prancha
    (as referências "VEM DO QGD-ADM" são menores)."""
    cand = [s for s in S if not s.get("rotacao") and RE_TITULO.match(s["t"]) and "?" not in s["t"]]
    if not cand:
        return []
    hmax = max(s["h_pt"] for s in cand)
    out = []
    for s in cand:
        if s["h_pt"] < 0.8 * hmax:
            continue
        nome, _, variante = s["t"].replace("‐", "-").partition(" - ")
        out.append({"s": s, "literal": s["t"], "quadro": re.sub(r"\s+", "-", nome.strip()),
                    "variante": variante.strip() or None})
    return out


def regioes_por_titulo(S, pdf, pagina=0):
    runs, (W, H) = linhas_tracejadas(pdf, pagina)
    hs = [r for r in runs if r[0] == "H"]
    T = titulos(S)
    out = []
    for t in T:
        x0, y0, x1, y1 = t["s"]["caixa"]
        reg, fonte = None, None

        def moldura_abaixo(h):
            # a linha de baixo começa no mesmo x e tem ≥ 1/4 da de cima (a moldura pode ter recorte, como no QD-PORTARIA;
            # tracejado curto no mesmo x é condutor de neutro/terra, não moldura)
            base = [b for b in hs if abs(b[2] - h[2]) <= 12 and b[1] > h[1] + 40 and b[3] - b[2] >= 0.25 * (h[3] - h[2])]
            return [h[2], h[1], h[3], min(base, key=lambda b: b[1])[1]] if base else None

        # título acima da moldura (o comum): alinhado à esquerda dela ou, se centrado, dentro do vão dela
        topo = sorted((h for h in hs if h[2] - 12 <= x0 <= h[3] and 0 <= h[1] - y1 <= 25),
                      key=lambda h: (abs(h[2] - x0) > 12, h[1] - y1))
        for h in topo:
            reg = moldura_abaixo(h)
            if reg:
                fonte = "título + moldura tracejada"
                break
        if reg is None:                                 # título dentro da moldura, logo abaixo da linha de cima
            cima = sorted((h for h in hs if abs(h[2] - x0) <= 12 and 0 <= y0 - h[1] <= 25), key=lambda h: y0 - h[1])
            for h in cima:
                reg = moldura_abaixo(h)
                if reg:
                    fonte = "título + moldura tracejada (título dentro)"
                    break
        if reg is None:                                 # título abaixo da moldura (QTA do TAG)
            base = [h for h in hs if abs(h[2] - x0) <= 12 and 0 <= y0 - h[1] <= 25]
            if base:
                b = min(base, key=lambda h: y0 - h[1])
                topo = [h for h in hs if abs(h[2] - b[2]) <= 12 and h[1] < b[1] - 40]
                if topo:
                    h = max(topo, key=lambda h: h[1])
                    reg, fonte = [b[2], h[1], b[3], b[1]], "título + moldura tracejada (título embaixo)"
        if reg is None:                                 # sem moldura: até o próximo título à direita e abaixo
            dir_ = [u["s"]["caixa"][0] for u in T if u is not t and u["s"]["caixa"][0] > x0 + 50
                    and abs(u["s"]["caixa"][1] - y0) < 400]
            baixo = [u["s"]["caixa"][1] for u in T if u is not t and u["s"]["caixa"][1] > y1 + 20
                     and abs(u["s"]["caixa"][0] - x0) < 200]
            reg = [x0 - 10, y0 - 5, (min(dir_) - 10) if dir_ else W, (min(baixo) - 10) if baixo else H]
            fonte = "título sem moldura: até o próximo título (INFERÊNCIA)"
        out.append({**t, "regiao_pt": [round(v, 1) for v in reg], "regiao_fonte": fonte})
    # nome repetido (o mesmo quadro desenhado em duas variantes): a variante entra no nome
    rep = Counter(r["quadro"] for r in out)
    for r in out:
        if rep[r["quadro"]] > 1 and r["variante"]:
            r["quadro"] = f'{r["quadro"]} [{r["variante"]}]'
    return out


# ----------------------------------------------------------------------------------------------------------------
# unifilar (texto SHX) — leiautes de duas colunas e vertical: porte do quadros/unifilar.py (mep-open-source)

RE_ID = re.compile(r"^(\d{1,2}[A-Z]?|[A-Z]{2,5}\d{0,2}|RES)$")
RE_W = re.compile(r"^(\d[\d.,]*)\s*(k?W|kVA|VA)$", re.I)
RE_F = re.compile(r"^[ABC]{1,3}$")
ESTOP = {"PE", "IR", "AB", "TERRA", "NEUTRO", "A", "B", "C", "ABC", "BC", "AC_"}
RE_ID_V = re.compile(r"^[A-Z][A-Z0-9.\- ]{1,18}$|^\d{1,2}$")
RE_POT = re.compile(r"^\d[\d.,/]*\s*(k?W|CV|HP|kVA)$", re.I)


def carga(t):
    m = RE_W.match(t.replace(" ", ""))
    if not m:
        return None
    v = float(m.group(1).replace(".", "").replace(",", "."))
    return v * 1000 if m.group(2).lower().startswith("k") else v


class Unifilar:
    def __init__(self, S):
        self.S = S
        self.USADOS = set()   # textos usados num circuito de duas colunas não viram identificador do leiaute vertical

    def duas_colunas(self, r):
        x0, y0, x1, y1 = r
        dentro = [s for s in self.S if x0 <= centro(s)[0] <= x1 and y0 <= centro(s)[1] <= y1 and not s.get("rotacao")]
        meio = (x0 + x1) / 2
        circs = []
        for s in dentro:
            if not RE_ID.match(s["t"]) or s["t"] in ESTOP and s["t"] not in ("AC",):
                continue
            sx0, sy0, sx1, sy1 = s["caixa"]
            cy = (sy0 + sy1) / 2
            # o nº fica ENTRE a linha da potência (acima) e a da descrição (abaixo), encostado nelas pelo lado
            viz = [d for d in dentro if d is not s and abs(centro(d)[1] - cy) <= 7]
            dir_ = [d for d in viz if 0 <= d["caixa"][0] - sx1 <= 12]
            esq = [d for d in viz if 0 <= sx0 - d["caixa"][2] <= 12]
            lado, grupo = ("esq", dir_) if dir_ else ("dir", esq)
            descs = [d for d in grupo if re.search(r"[A-Za-zÀ-ú]{3,}", d["t"]) and carga(d["t"]) is None]
            if not descs:
                continue
            desc = min(descs, key=lambda d: abs(centro(d)[1] - cy))
            dx0, dy0, dx1, dy1 = desc["caixa"]
            pots = [d for d in grupo if carga(d["t"]) is not None and d["caixa"][3] <= dy0 + 1]
            pot = min(pots, key=lambda p: abs(centro(p)[1] - cy)) if pots else None
            ypot = pot["caixa"][3] if pot else dy0 - 9
            # o "meio" é o barramento: a coluna das letras de fase na linha do circuito
            fs_linha = [f for f in dentro if RE_F.match(f["t"]) and abs(f["caixa"][3] - ypot) <= 3]
            meio_l = sum(centro(f)[0] for f in fs_linha) / len(fs_linha) if fs_linha else meio
            lado_ok = (lambda c: c < meio_l) if lado == "esq" else (lambda c: c >= meio_l)
            djs = [d for d in dentro if RE_A.match(d["t"].replace(" ", "")) and 4 <= ypot - d["caixa"][3] <= 32
                   and lado_ok(centro(d)[0])]
            dj = min(djs, key=lambda d: (ypot - d["caixa"][3])) if djs else None
            fs = sorted((f for f in dentro if RE_F.match(f["t"]) and abs(f["caixa"][3] - ypot) <= 3),
                        key=lambda f: f["caixa"][0])
            fase = (fs[0] if lado == "esq" else fs[-1])["t"] if fs else None
            reserva = s["t"] == "RES" or desc["t"].upper().startswith("RESERVA")
            if not reserva and not pot and not dj:
                continue                                   # "36 MÓDULOS", "DEF. A": nº + palavra sem potência/disjuntor
            for x in (s, desc, pot, dj):
                if x is not None:
                    self.USADOS.add(id(x))
            fonte = {"n": "texto SHX", "descricao": "texto SHX ao lado do nº"}
            if pot:
                fonte["carga_W"] = "texto SHX na linha acima da descrição"
            if dj:
                fonte["disjuntor_A"] = "texto SHX 'nnA' acima da potência, no lado do circuito"
            if fase:
                fonte["fases"] = "letra de fase no barramento, na linha do circuito"
                fonte["polos"] = "nº de letras de fase (INFERÊNCIA)"
            circs.append({"n": s["t"], "descricao": desc["t"], "carga_W": carga(pot["t"]) if pot else None,
                          "disjuntor_A": int(RE_A.match(dj["t"].replace(" ", "")).group(1)) if dj else None,
                          "fases": fase, "polos": len(fase) if fase else None, "reserva": reserva,
                          "lado": lado, "y_linha": round(dy0, 1), "x_barramento": round(meio_l, 1),
                          "xy": [round(sx0, 1), round(sy1, 1)], "fonte": fonte})
        # nº repetido (ex.: "6" do painel de comando ao lado): fica o que tem mais campos lidos
        melhor = {}
        for c in circs:
            k = sum(c[f] is not None for f in ("carga_W", "disjuntor_A", "fases"))
            if c["n"] not in melhor or k > melhor[c["n"]][0]:
                melhor[c["n"]] = (k, c)
        return [c for _, c in melhor.values()]

    def vertical(self, r, ja):
        """Leiaute vertical (QGD, essenciais, aquecimento): identificador embaixo, na horizontal; descrição e potência
        giradas 90° na mesma coluna, acima; disjuntor ("20A") à esquerda da coluna; fases perto do barramento."""
        x0, y0, x1, y1 = r
        dentro = [s for s in self.S if x0 <= centro(s)[0] <= x1 and y0 <= centro(s)[1] <= y1]
        horiz = [s for s in dentro if not s.get("rotacao")]
        girados = [s for s in dentro if s.get("rotacao")]
        circs = []
        for s in horiz:
            t = s["t"]
            if t in ja or not RE_ID_V.match(t) or "?" in t or t in ESTOP or RE_A.match(t.replace(" ", "")) \
                    or RE_F.match(t) or id(s) in self.USADOS or re.fullmatch(r"[Il|]+", t) or len(t.split()) > 2:
                continue
            if re.fullmatch(r"\d+", t) or re.match(r"(VIDE|PROJETO|ESPECIFICO|FALTA|FASE|MANUAL|AUTOM|BARRAS|VEM|VAI)", t):
                continue                                   # nº solto (mm², contato de motor) e palavra de nota
            sx0, sy0, sx1, sy1 = s["caixa"]
            baixo = [b for b in horiz if b is not s and 0 <= b["caixa"][1] - sy1 <= 4
                     and abs(centro(b)[0] - (sx0 + sx1) / 2) <= 12 and RE_ID_V.match(b["t"]) and id(b) not in self.USADOS]
            if baixo:                                      # identificador em duas linhas ("B.REC" / "INF.")
                b = min(baixo, key=lambda b: b["caixa"][1])
                t = (t + b["t"]) if t.endswith("-") else f"{t} {b['t']}"
                self.USADOS.add(id(b))
            acima = [b for b in horiz if b is not s and 0 <= sy0 - b["caixa"][3] <= 4
                     and abs(centro(b)[0] - (sx0 + sx1) / 2) <= 12 and RE_ID_V.match(b["t"])
                     and not RE_A.match(b["t"].replace(" ", ""))]
            if acima:
                continue                                   # é a 2ª linha de um identificador já tratado
            col = [g for g in girados if sx0 - 20 <= centro(g)[0] <= sx1 + 8 and 0 <= sy0 - g["caixa"][3] <= 150]
            pot = [g["t"] for g in col if RE_POT.match(g["t"].replace(" ", ""))]
            desc = [g["t"] for g in sorted(col, key=lambda g: g["caixa"][0]) if not RE_POT.match(g["t"].replace(" ", ""))
                    and re.search(r"[A-Za-zÀ-ú]{2,}", g["t"])]
            topo = min(g["caixa"][1] for g in col) if col else sy0 - 110
            djs = [d for d in horiz if RE_A.match(d["t"].replace(" ", "")) and sx0 - 30 <= centro(d)[0] <= sx1 + 5
                   and topo - 40 <= centro(d)[1] <= sy0]
            dj = max(djs, key=lambda d: d["caixa"][1]) if djs else None
            if not col and not dj:
                continue                                   # sem texto girado nem disjuntor na coluna: título ou rótulo
            fs = [f for f in horiz if RE_F.match(f["t"]) and sx0 - 14 <= centro(f)[0] <= sx1 + 14 and centro(f)[1] < topo]
            f = min(fs, key=lambda f: abs(centro(f)[0] - (sx0 + sx1) / 2)) if fs else None
            texto = " — ".join(x for x in [" ".join(desc), " ".join(pot)] if x) or t
            cw = None
            for p_ in pot:
                if p_.upper().endswith("W"):
                    cw = carga(p_.replace(" ", ""))
            if dj:
                self.USADOS.add(id(dj))
            fonte = {"n": "texto SHX embaixo da coluna", "descricao": "texto SHX girado na coluna"}
            if cw is not None:
                fonte["carga_W"] = "texto SHX girado na coluna"
            if dj:
                fonte["disjuntor_A"] = "texto SHX 'nnA' ao lado da coluna (o mais perto do identificador)"
            if f:
                fonte["fases"] = "letra de fase perto do barramento"
                fonte["polos"] = "nº de letras de fase (INFERÊNCIA)"
            circs.append({"n": t, "descricao": texto, "carga_W": cw, "potencia": " ".join(pot) or None,
                          "disjuntor_A": int(RE_A.match(dj["t"].replace(" ", "")).group(1)) if dj else None,
                          "fases": f["t"] if f else None, "polos": len(f["t"]) if f else None,
                          "reserva": t.startswith("RES"), "lado": "vertical", "xy": [round(sx0, 1), round(sy1, 1)],
                          "fonte": fonte})
        return circs

    def drs_e_geral(self, r, circs):
        """DR por circuito e disjuntor geral, no leiaute de duas colunas.
        DR: "IR"/"IDR" + "63A / 30 mA" a ≤ 70 pt. No barramento (≤ 20 pt da coluna das fases) vale para os circuitos
        abaixo dele, até o próximo DR do barramento; na linha de um circuito (≤ 10 pt) é o DR próprio dele.
        Geral: "nnA" a ≤ 40 pt do barramento, acima de todos os circuitos, não usado por circuito (o mais alto)."""
        dc = [c for c in circs if c.get("lado") in ("esq", "dir")]
        if not dc:
            return [], None
        bx = sorted(c["x_barramento"] for c in dc)[len(dc) // 2]
        dentro = [s for s in self.S if dentro_de(s, r) and not s.get("rotacao")]
        rot = [s for s in dentro if re.fullmatch(r"I?DR|IR", s["t"])]
        etq = [s for s in dentro if RE_DR.search(s["t"])]
        drs = []
        for k, s in enumerate(sorted(rot, key=lambda s: centro(s)[1])):
            cx, cy = centro(s)
            e = min(etq, key=lambda e: (centro(e)[0] - cx) ** 2 + (centro(e)[1] - cy) ** 2, default=None)
            if e is None or ((centro(e)[0] - cx) ** 2 + (centro(e)[1] - cy) ** 2) ** 0.5 > 70:
                e = None
            m = RE_DR.search(e["t"]) if e else None
            pos = "barramento" if abs(cx - bx) <= 20 else "circuito"
            drs.append({"id": f"DR{k + 1}", "corrente_A": int(m.group(1)) if m else None,
                        "sensibilidade_mA": int(m.group(2)) if m else None, "literal": e["t"] if e else s["t"],
                        "posicao": pos, "xy": [round(cx, 1), round(cy, 1)]})
        for c in dc:
            proprio = [d for d in drs if d["posicao"] == "circuito" and abs(d["xy"][1] - (c["y_linha"] + 2)) <= 10
                       and ((d["xy"][0] < bx) == (c["lado"] == "esq"))]
            acima = [d for d in drs if d["posicao"] == "barramento" and d["xy"][1] < c["y_linha"]]
            if proprio:
                c["dr"] = proprio[0]["id"]
                c["fonte"]["dr"] = "DR na linha do circuito (próprio)"
            elif acima:
                c["dr"] = max(acima, key=lambda d: d["xy"][1])["id"]
                c["fonte"]["dr"] = "DR no barramento acima do circuito (INFERÊNCIA de posição)"
            else:
                c["dr"] = None
        usados = {id(s) for s in dentro if id(s) in self.USADOS}
        topo = min(c["y_linha"] for c in dc)
        gs = [s for s in dentro if RE_A.match(s["t"].replace(" ", "")) and id(s) not in usados
              and abs(centro(s)[0] - bx) <= 40 and centro(s)[1] < topo - 10]
        geral = None
        if gs:
            g = min(gs, key=lambda s: centro(s)[1])
            geral = {"disjuntor_A": int(RE_A.match(g["t"].replace(" ", "")).group(1)), "literal": g["t"],
                     "fonte": "texto 'nnA' no topo do barramento (INFERÊNCIA de posição)"}
        return drs, geral


def tabela_motores(S):
    """Tabela de faixa de ajuste (POTÊNCIA MOTOR (CV) · CONTATOR · RELÉ · CORRENTE DE SOBRECARGA · DISJUNTOR MOTOR)."""
    cab = [s for s in S if re.match(r"MOTOR\s*\(CV\)", s["t"])]
    tabs = []
    for h in cab:
        hx, hy = centro(h)
        cols = {}
        for s in S:
            cx, cy = centro(s)
            if abs(cy - hy) > 15 or not 0 <= cx - hx <= 400:
                continue
            if s["t"].startswith("CONTATOR"): cols["contator"] = cx
            if s["t"].startswith("RELÉ") or s["t"].startswith("RELE"): cols["rele"] = cx
            if s["t"].startswith("CORRENTE") or s["t"].startswith("SOBRECARGA (A)"): cols.setdefault("faixa", cx)
            if s["t"].startswith("MOTOR (A)"): cols["disjuntor"] = cx
        linhas = sorted((s for s in S if abs(centro(s)[0] - hx) <= 20 and 5 <= centro(s)[1] - hy <= 250
                         and cv_valor(s["t"]) is not None), key=lambda s: centro(s)[1])
        rows = []
        for s in linhas:
            cy = centro(s)[1]
            na = [w for w in S if abs(centro(w)[1] - cy) <= 3 and w["t"].strip() and "?" not in w["t"]]
            pega = lambda k, tol=20: next((w["t"] for w in na if k in cols and abs(centro(w)[0] - cols[k]) <= tol), None)
            dj = pega("disjuntor")
            rows.append({"cv": cv_valor(s["t"]), "cv_literal": s["t"], "contator": pega("contator"),
                         "rele": pega("rele"), "faixa_A": pega("faixa", 30),
                         "disjuntor_A": int(dj) if dj and dj.isdigit() else None})
        if rows:
            tabs.append({"xy": [round(hx, 1), round(hy, 1)], "linhas": rows})
    return tabs


def motores(S, r, tabs):
    """Leiaute de comando de motor: um circuito por "DISJ. MOTOR"/"DISJUNTOR MOTOR"; a potência é o "7,5cv" mais perto
    em x (o motor fica fora da moldura, logo abaixo: a busca desce 70 pt); a corrente vem da tabela de ajuste."""
    x0, y0, x1, y1 = r
    dentro = [s for s in S if dentro_de(s, r)]
    rots = []
    for s in dentro:
        if re.match(r"DISJ(\.|UNTOR)\s*MOTOR", s["t"]) or re.search(r"\b3RV\d", s["t"]):   # 3RV = disjuntor motor Siemens
            rots.append(s)
        elif s["t"] == "DISJUNTOR" and any(w["t"] == "MOTOR" and 0 <= w["caixa"][1] - s["caixa"][3] <= 6
                                           and abs(centro(w)[0] - centro(s)[0]) <= 15 for w in dentro):
            rots.append(s)
    if not rots:
        return []
    abaixo = [s for s in S if x0 <= centro(s)[0] <= x1 and y0 <= centro(s)[1] <= y1 + 70]
    cvs = [s for s in abaixo if RE_CV.match(s["t"].replace(" ", ""))]
    tab = tabs[0]["linhas"] if tabs else []
    circs, livres = [], list(cvs)
    for k, s in enumerate(sorted(rots, key=lambda s: centro(s)[0])):
        cx = centro(s)[0]
        c = min(livres, key=lambda v: abs(centro(v)[0] - cx), default=None)
        if c is not None and abs(centro(c)[0] - cx) > 60:
            c = None
        if c is not None:
            livres.remove(c)
        nome = None
        if c is not None:
            nomes = [w for w in abaixo if re.match(r"(BOMBA|MOTOR|M\d)", w["t"]) and 0 <= c["caixa"][1] - w["caixa"][3] <= 12
                     and abs(w["caixa"][0] - c["caixa"][0]) <= 10]
            nome = nomes[0]["t"] if nomes else None
        cv = cv_valor(RE_CV.match(c["t"].replace(" ", "")).group(1)) if c else None
        fonte = {"n": "texto SHX junto da potência" if nome else "rótulo do motor 'M' no desenho (INFERÊNCIA)"}
        if c:
            fonte["potencia_cv"] = "texto SHX 'n cv' junto do motor"
        modelo = re.search(r"\b3RV\d+", s["t"])
        if modelo:                                     # disjuntor especificado (modelo + faixa): a tabela não vale
            lin = None
            fx = [w for w in dentro if re.fullmatch(r"\d+(,\d+)?\s*-\s*\d+(,\d+)?\s*A", w["t"])
                  and 0 <= w["caixa"][1] - s["caixa"][3] <= 20 and abs(w["caixa"][0] - s["caixa"][0]) <= 10]
            faixa = fx[0]["t"] if fx else None
            fonte["faixa_A"] = "texto SHX 'FAIXA DE AJUSTE' sob o modelo"
            aviso = f"disjuntor motor especificado ({modelo.group(0)} {faixa or ''}): corrente nominal não escrita"
        else:
            lin = next((l for l in tab if cv is not None and abs(l["cv"] - cv) < 1e-6), None)
            faixa = lin["faixa_A"] if lin else None
            if lin:
                fonte["disjuntor_A"] = f"tabela de ajuste: {lin['cv_literal']} cv → {lin['disjuntor_A']} A"
            aviso = None if lin else ("potência do motor não escrita na prancha: corrente do disjuntor motor não lida"
                                      if c is None else f"{c['t']} fora da tabela de ajuste")
        circs.append({"n": nome or ("M" if len(rots) == 1 else f"M{k + 1}"),
                      "descricao": " ".join(x for x in [nome, c["t"] if c else None] if x)
                      or "motor (DISJ. MOTOR VIDE TABELA)", "potencia_cv": cv, "potencia_literal": c["t"] if c else None,
                      "disjuntor_A": lin["disjuntor_A"] if lin else None, "tipo_protecao": "disjuntor_motor",
                      "modelo": modelo.group(0) if modelo else None,
                      "contator": lin["contator"] if lin else None, "rele": lin["rele"] if lin else None,
                      "faixa_A": faixa, "fases": "ABC", "polos": 3, "reserva": False,
                      "lado": "motor", "xy": [round(cx, 1), round(centro(s)[1], 1)], "fonte": {**fonte,
                      "polos": "motor trifásico (convenção do leiaute)"}, **({"aviso": aviso} if aviso else {})})
    return circs


def notas_quadro(S, r):
    """Nota de instalação dentro da moldura ("QUADRO DE EMBUTIR COM 36 MÓDULOS")."""
    for s in S:
        if dentro_de(s, r) and re.search(r"QUADRO DE (EMBUTIR|SOBREPOR)", s["t"]):
            m = re.search(r"(\d+)\s*M[ÓO]DULOS", s["t"])
            return {"instalacao": "embutir" if "EMBUTIR" in s["t"] else "sobrepor",
                    "dimensoes": f"{m.group(1)} módulos" if m else None, "literal": s["t"]}
    return None


def texto_real(pdf, pagina=0):
    """Camada de texto do PDF (prancha que não é SHX) → strings no formato do levantamento-shx.py: uma por linha de
    texto, com caixa, altura e rotação (90/270 quando a linha é vertical)."""
    import pymupdf
    p = pymupdf.open(pdf)[pagina]
    out = []
    for b in p.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = " ".join(sp["text"].replace("\xa0", " ") for sp in ln["spans"]).strip()
            if not t:
                continue
            dx, dy = ln["dir"]
            rot = None if abs(dy) < 0.5 else (90 if dy < 0 else 270)
            x0, y0, x1, y1 = ln["bbox"]
            out.append({"texto": re.sub(r"\s+", " ", t), "caixa": [x0, y0, x1, y1],
                        "h_pt": round(max(sp["size"] for sp in ln["spans"]), 2), **({"rotacao": rot} if rot else {})})
    return {"pdf": pdf, "strings": out}


def cmd_unifilar(a):
    S = []
    for f in a.texto:
        d = texto_real(f) if f.lower().endswith(".pdf") else json.load(open(f))
        S += [s for s in d["strings"] if s["texto"].strip()]
    for s in S:  # O entre dígitos é zero ("200O W"); I/l entre dígitos é 1
        t = re.sub(r"(?<=\d)[Oo]|[Oo](?=\d)", "0", s["texto"])
        s["t"] = re.sub(r"(?<=\d)[Il|]|[Il|](?=\d)", "1", t).strip()
    # o texto principal (camadas do unifilar) define os circuitos; os extras só entram na tabela de motores
    d0 = texto_real(a.texto[0]) if a.texto[0].lower().endswith(".pdf") else json.load(open(a.texto[0]))
    n_princ = sum(1 for s in d0["strings"] if s["texto"].strip())
    Sp = S[:n_princ]
    if a.regioes:
        regs = [{"quadro": q, "literal": q, "variante": None, "regiao_pt": r, "regiao_fonte": "--regioes"}
                for q, r in json.load(open(a.regioes)).items()]
    else:
        regs = regioes_por_titulo(Sp, a.pdf)
    U = Unifilar(Sp)
    tabs = tabela_motores(S)
    quadros = []
    for g in regs:
        r = g["regiao_pt"]
        dc = U.duas_colunas(r)
        mot = motores(S, r, tabs)
        if mot:   # no desenho de comando, nº de contato + palavra ("24 MANUAL", "13A") imita circuito: exige potência ou fase
            dc = [c for c in dc if c["reserva"] or c["carga_W"] is not None or c["fases"]]
        # quadro só de comando de motor: o leitor vertical tomaria rótulo de contato/borne por circuito
        ve = U.vertical(r, {c["n"] for c in dc} | {g["quadro"]}) if dc or not mot else []
        drs, geral = U.drs_e_geral(r, dc)
        cs = dc + ve + mot
        lei = Counter({"esq": "duas colunas", "dir": "duas colunas", "vertical": "vertical", "motor": "comando de motor"}[c["lado"]]
                      for c in cs)
        leiaute = " + ".join(k for k, _ in lei.most_common()) or None
        for c in cs:
            for k in ("lado", "y_linha", "x_barramento"):
                c.pop(k, None)
            c.setdefault("dr", None)
            c.setdefault("curva", None)
            c.setdefault("secao_mm2", None)
        avisos = []
        if not cs:
            avisos.append("nenhum circuito lido na região")
        if mot and not tabs:
            avisos.append("comando de motor sem tabela de ajuste lida (passe o texto da camada da tabela)")
        q = {"quadro": g["quadro"], "titulo_literal": g["literal"], "variante": g.get("variante"),
             "prancha": a.prancha, "regiao_pt": r, "regiao_fonte": g["regiao_fonte"], "leiaute": leiaute,
             "geral": geral, "drs": drs, "nota": notas_quadro(Sp, r), "circuitos": cs, "avisos": avisos}
        quadros.append(q)
    out = {"formato": FORMATO, "leitor": "unifilar (texto SHX)", "arquivo": a.texto, "pdf": a.pdf,
           "prancha": a.prancha, "tabelas_motor": tabs, "quadros": quadros}
    json.dump(out, open(a.saida, "w"), ensure_ascii=False, indent=1)
    for q in quadros:
        cs = q["circuitos"]
        print(f'{q["quadro"]:34s} {str(q["leiaute"]):17s} {len([c for c in cs if not c["reserva"]]):3d} circuitos '
              f'(+{sum(c["reserva"] for c in cs)} reserva) · DR {len(q["drs"])} · geral '
              f'{(q["geral"] or {}).get("disjuntor_A")} · {q["regiao_fonte"]}')


# ----------------------------------------------------------------------------------------------------------------
# tabela (texto real) — porte do quadros/quadro_cargas.py (mep-open-source)

RE_CIRC = re.compile(r"^\d{1,2}[A-Z]{0,3}$")
RE_DJ = re.compile(r"^(UNI|BIP|TRI)\.?(\d+)A$")
RE_NUM = re.compile(r"^\d+([.,]\d+)?$")
POLOS = {"UNI": 1, "BIP": 2, "TRI": 3}


def cmd_tabela(a):
    import pymupdf
    pag = pymupdf.open(a.pdf)[a.pagina]
    M = pag.rotation_matrix
    W = []
    for x0, y0, x1, y1, t, *_ in pag.get_text("words"):
        r = pymupdf.Rect(x0, y0, x1, y1) * M
        W.append({"t": t.strip(), "x0": r.x0, "y0": r.y0, "x1": r.x1, "y1": r.y1,
                  "cx": (r.x0 + r.x1) / 2, "cy": (r.y0 + r.y1) / 2})
    # DR do unifilar: "63A" com "30mA" logo abaixo
    drs_pag, eh_dr = [], set()
    for w in W:
        if re.fullmatch(r"\d{2,3}mA", w["t"]):
            ac = [v for v in W if re.fullmatch(r"\d{2,3}A", v["t"]) and 0 < w["cy"] - v["cy"] <= 12 and abs(v["x0"] - w["x0"]) <= 8]
            if ac:
                v = min(ac, key=lambda v: w["cy"] - v["cy"])
                ramal = any(RE_DJ.match(u["t"]) and 0 < v["cy"] - u["cy"] <= 40 and abs(u["cx"] - v["cx"]) <= 15 for u in W)
                eh_dr.add(id(v))
                drs_pag.append({"corrente_A": int(v["t"][:-1]), "sensibilidade_mA": int(w["t"][:-2]),
                                "literal": f'{v["t"]} {w["t"]}', "cx": v["cx"], "cy": v["cy"], "ramal": ramal})
    # disjuntores do unifilar: "BIP.16A" seguido do nº logo abaixo (~60 pt no ObraM, um pouco deslocado); o "25A" do DR
    # e o "32A" do contator no ramal casam com o padrão de nº e ficam entre os dois: corrente ("nnA") não é nº
    disj, de_circ = {}, set()
    for w in W:
        m = RE_DJ.match(w["t"])
        if not m:
            continue
        abaixo = [c for c in W if RE_CIRC.match(c["t"]) and id(c) not in eh_dr and not re.fullmatch(r"\d{2,3}A", c["t"])
                  and 20 <= c["cy"] - w["cy"] <= 90 and abs(c["cx"] - w["cx"]) <= 22]
        if abaixo:
            c = min(abaixo, key=lambda c: (c["cy"] - w["cy"]) + 2 * abs(c["cx"] - w["cx"]))
            disj[(round(c["cx"]), round(c["cy"]))] = (int(m.group(2)), POLOS[m.group(1)], c["t"], w["t"])
            de_circ.add(id(w))
    quadros = []
    OFF = {}   # deslocamento das colunas R/S/T em relação a CIRC., aprendido numa tabela com o cabeçalho completo
    for h in [w for w in W if w["t"] == "CIRC."]:
        for w in W:
            if w["t"] in ("R", "S", "T") and abs(w["cy"] - h["cy"]) <= 12 and 0 <= w["cx"] - h["cx"] <= 420:
                OFF.setdefault(w["t"], w["cx"] - h["cx"])

    def titulos(h):
        """Nome do quadro ("QLN-…" logo ACIMA do cabeçalho, alinhado à coluna CIRC.) e título do unifilar dele: a outra
        ocorrência do nome, à direita da tabela, em corpo igual (a da legenda é menor)."""
        nomes = [w for w in W if re.match(r"QLNE?-|QD", w["t"]) and 0 < h["cy"] - w["cy"] <= 60 and -10 <= w["x0"] - h["x0"] <= 40]
        if not nomes:
            return None, None
        nw = min(nomes, key=lambda w: h["cy"] - w["cy"])
        alt = nw["y1"] - nw["y0"]
        tit = [o for o in W if o["t"] == nw["t"] and o is not nw and o["cx"] > h["cx"] and o["y1"] - o["y0"] >= 0.8 * alt]
        return nw, (min(tit, key=lambda o: (o["cx"] - h["cx"]) ** 2 + (o["cy"] - h["cy"]) ** 2) if tit else None)

    cabecalhos = [(h, *titulos(h)) for h in W if h["t"] == "CIRC."]
    tit_unif = [u for _, _, u in cabecalhos if u]

    def dono(x, y):
        """Unifilar dono de um ponto: o título de unifilar mais baixo acima dele, na mesma faixa de colunas."""
        acima = [u for u in tit_unif if u["cy"] < y and abs(u["cx"] - x) < 1200]
        return max(acima, key=lambda u: (round(u["cy"]), -abs(u["cx"] - x))) if acima else None

    for h, nome_w, u in cabecalhos:
        if nome_w is None:
            continue
        nome = nome_w["t"]
        cab = [w for w in W if abs(w["cy"] - h["cy"]) <= 12 and 0 <= w["cx"] - h["cx"] <= 420]
        col = {}
        for w in cab:
            if w["t"].startswith("DESCRI"): col["desc"] = w["cx"]
            if w["t"].startswith("SE") and "O" in w["t"]: col["secao"] = w["cx"]
            if w["t"] == "CURVA": col["curva"] = w["cx"]
            if w["t"] in ("R", "S", "T"): col[w["t"]] = w["cx"]
        for f_, d_ in OFF.items():
            col.setdefault(f_, h["cx"] + d_)
        linhas = sorted((w for w in W if RE_CIRC.match(w["t"]) and abs(w["cx"] - h["cx"]) <= 10 and 0 < w["cy"] - h["cy"] <= 400),
                        key=lambda w: w["cy"])
        ocorr = [w for w in W if w["t"] == nome]
        # DRs do unifilar perto do título dele (≤ 700 pt à direita, ≤ 400 pt abaixo)
        drs, geral = [], None
        if u:
            # geral: rótulo UNI/BIP/TRI que não é de circuito, na entrada (à esquerda do título, ≤ 150 pt abaixo)
            gs = [w for w in W if RE_DJ.match(w["t"]) and id(w) not in de_circ and -500 <= w["cx"] - u["cx"] <= 0
                  and 0 < w["cy"] - u["cy"] <= 150]
            if gs:
                g = min(gs, key=lambda w: (w["cx"] - u["cx"]) ** 2 + (w["cy"] - u["cy"]) ** 2)
                geral = {"disjuntor_A": int(RE_DJ.match(g["t"]).group(2)), "polos": POLOS[RE_DJ.match(g["t"]).group(1)],
                         "literal": g["t"], "fonte": "rótulo UNI/BIP/TRI na entrada do unifilar, sem nº de circuito (INFERÊNCIA de posição)"}
            ds = [d for d in drs_pag if -250 <= d["cx"] - u["cx"] <= 700 and 0 < d["cy"] - u["cy"] <= 400]
            for k, d in enumerate(sorted(ds, key=lambda d: d["cy"])):
                drs.append({"id": f"DR{k + 1}", "corrente_A": d["corrente_A"], "sensibilidade_mA": d["sensibilidade_mA"],
                            "literal": d["literal"], "posicao": "ramal" if d["ramal"] else "barramento",
                            "xy": [round(d["cx"], 1), round(d["cy"], 1)]})
        dr_bar = [d for d in drs if d["posicao"] == "barramento"]
        circs = []
        for c in linhas:
            na_linha = [w for w in W if abs(w["cy"] - c["cy"]) <= 2.5 and h["cx"] + 8 <= w["cx"] <= h["cx"] + 420]
            perto = lambda k, tol: [w for w in na_linha if k in col and abs(w["cx"] - col[k]) <= tol]
            sec = [w["t"] for w in perto("secao", 12) if RE_NUM.match(w["t"])]
            cur = [w["t"] for w in perto("curva", 12) if re.fullmatch(r"[BCD]", w["t"])]
            pot = {f: next((float(w["t"].replace(",", ".")) for w in perto(f, 10) if RE_NUM.match(w["t"])), None) for f in "RST"}
            x_desc_ini = min((col[k] for k in ("secao", "desc") if k in col), default=c["cx"]) - 5
            x_desc_fim = min((col[k] for k in ("curva", "R", "S", "T") if k in col), default=c["cx"] + 300) - 15
            desc = " ".join(w["t"] for w in sorted(na_linha, key=lambda w: w["x0"])
                            if x_desc_ini + 15 <= w["cx"] <= x_desc_fim and not RE_NUM.match(w["t"]) and w["t"] not in "BCD")
            fases = "".join(f for f in "RST" if pot[f])
            # nº repete entre quadros: vale o unifilar mais perto de QUALQUER ocorrência do nome
            # com o unifilar achado, só valem os nºs que ficam sob o título dele; e vale o nº que está numa fileira de nºs
            # de circuito (o borne "1" do "VAI AO COMANDO" também fica sob um disjuntor, mas sozinho na fileira dele)
            cand = [((min((x - o["cx"]) ** 2 + (y - o["cy"]) ** 2 for o in ocorr)) ** 0.5, v, (x, y)) for (x, y), v in disj.items()
                    if v[2] == c["t"] and (u is None or dono(x, y) is u)]
            fila = lambda xy: sum(1 for (x, y) in disj if abs(y - xy[1]) <= 4 and abs(x - xy[0]) <= 700)
            dj, pos_n = max(cand, key=lambda t: (fila(t[2]) > 1, -t[0]))[1:] if cand else (None, None)
            fonte = {"n": "tabela (CIRC.)", "descricao": "tabela (DESCRIÇÃO)"}
            if sec: fonte["secao_mm2"] = "tabela (SEÇÃO)"
            if cur: fonte["curva"] = "tabela (CURVA)"
            if fases:
                fonte["pot_kVA"] = "tabela (POT. R/S/T)"
                fonte["fases"] = "colunas R/S/T com potência (INFERÊNCIA)"
            if dj:
                fonte["disjuntor_A"] = f"unifilar '{dj[3]}' acima do nº"
                fonte["polos"] = f"unifilar '{dj[3]}' (UNI/BIP/TRI)"
            # DR no ramal (logo abaixo do disjuntor, na coluna do nº) é do circuito; senão, o único DR de barramento
            proprio = [d for d in drs if d["posicao"] == "ramal" and pos_n and abs(d["xy"][0] - pos_n[0]) <= 25
                       and 0 < pos_n[1] - d["xy"][1] <= 90]
            dr = None
            if proprio:
                dr = proprio[0]["id"]
                fonte["dr"] = "DR no ramal do circuito, na coluna do nº do unifilar"
            elif len(dr_bar) == 1:
                dr = dr_bar[0]["id"]
                fonte["dr"] = "único DR de barramento do unifilar do quadro (INFERÊNCIA de posição)"
            circs.append({"n": c["t"], "descricao": desc, "secao_mm2": float(sec[0].replace(",", ".")) if sec else None,
                          "curva": cur[0] if cur else None, "pot_kVA": {f: v for f, v in pot.items() if v},
                          "pot_total_kVA": round(sum(v for v in pot.values() if v), 3) or None,
                          "carga_W": round(sum(v for v in pot.values() if v) * 1000) or None, "fases": fases or None,
                          "disjuntor_A": dj[0] if dj else None, "polos": dj[1] if dj else None, "dr": dr,
                          "reserva": desc.upper().startswith("RESERVA"), "fonte": fonte})
        avisos = []
        if len(dr_bar) > 1:
            avisos.append(f"{len(dr_bar)} DRs de barramento no unifilar: DR dos circuitos sem DR no ramal não atribuído")
        quadros.append({"quadro": nome, "titulo_literal": nome, "variante": None, "prancha": a.prancha,
                        "regiao_pt": [round(h["x0"], 1), round(h["y0"], 1)], "regiao_fonte": "cabeçalho CIRC. da tabela",
                        "leiaute": "tabela", "geral": geral, "drs": drs, "nota": None, "circuitos": circs, "avisos": avisos})
    out = {"formato": FORMATO, "leitor": "tabela (texto real)", "arquivo": a.pdf, "pdf": a.pdf, "prancha": a.prancha,
           "quadros": quadros}
    json.dump(out, open(a.saida, "w"), ensure_ascii=False, indent=1)
    for q in quadros:
        cs = q["circuitos"]
        print(f'{q["quadro"]:12s} {len(cs):3d} circuitos · com seção {sum(c["secao_mm2"] is not None for c in cs)} · com '
              f'disjuntor {sum(c["disjuntor_A"] is not None for c in cs)} · com potência '
              f'{sum(c["pot_total_kVA"] is not None for c in cs)} · DR {len(q["drs"])} · geral {(q["geral"] or {}).get("literal")}')


# ----------------------------------------------------------------------------------------------------------------
# comparar


def carrega_extraido(arqs):
    E = {}
    for f in arqs:
        for q in json.load(open(f))["quadros"]:
            E.setdefault(q["quadro"], []).append(q)
    return E


def casa_quadro(nome, E):
    """Nome do gabarito → quadro(s) extraído(s): igual (normalizado) ou parecido (difflib ≥ 0,8). Nome base igual
    com variante (QF-B.INC [ATÉ 5cv]) devolve todas."""
    n = norm(nome)
    iguais = [k for k in E if norm(k.split(" [")[0]) == n]
    if iguais:
        return iguais, "nome"
    sim = sorted(((difflib.SequenceMatcher(None, n, norm(k.split(" [")[0])).ratio(), k) for k in E), reverse=True)
    if sim and sim[0][0] >= 0.8:
        return [sim[0][1]], f"nome parecido ({sim[0][0]:.2f})"
    return [], None


def casa_circ(g, ext):
    n = str(g.get("n", ""))
    x = ext.get(n)
    if x:
        return x
    # motor: o gabarito chama de "M1"/"BOMBA 1"/"M" — vale o nome do motor dentro do nº + descrição do gabarito
    alvo = norm(n + " " + str(g.get("descricao") or ""))
    cand = [c for k, c in ext.items() if c.get("tipo_protecao") == "disjuntor_motor" and norm(k) and norm(k) in alvo]
    return max(cand, key=lambda c: len(norm(c["n"])), default=None)


def num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def cmp_bom(a):
    E = carrega_extraido(a.extraido)
    campos = ["descricao", "carga_W", "A", "fases", "polos", "dr"]
    ok, tot = Counter(), Counter()
    achados = falta = sobra = 0
    erros, mapa = [], {}
    usados = set()
    for f in a.bom:
        for q in json.load(open(f)):
            if a.prancha and not str(q.get("prancha", "")).startswith(a.prancha):
                continue
            ks, como = casa_quadro(q["quadro"], E)
            mapa[q["quadro"]] = {"extraido": ks, "casamento": como}
            # quadro com variantes: vale a que casa mais circuitos (a outra fica registrada)
            melhor = None
            for k in ks:
                for qq in E[k]:
                    ext = {c["n"]: c for c in qq["circuitos"] if not c["reserva"]}
                    m = sum(1 for g in q.get("circuitos", []) if not str(g.get("n", "")).upper().startswith("RES")
                            and casa_circ(g, ext))
                    if melhor is None or m > melhor[0]:
                        melhor = (m, k, qq, ext)
            if melhor:
                usados.add(melhor[1])
                mapa[q["quadro"]]["usado"] = melhor[1]
            ext = melhor[3] if melhor else {}
            qq = melhor[2] if melhor else None
            drs = {d["id"]: d for d in (qq or {}).get("drs", [])}
            dr_geral = next((c.get("corrente_A") for c in q.get("componentes", []) if c.get("tipo") in ("idr", "dr")
                             and "geral" in str(c.get("funcao", "")).lower()), None)
            grupos = defaultdict(Counter)       # rótulo de DR do gabarito → DR extraído
            pares = set()
            for g in q.get("circuitos", []):
                if str(g.get("n", "")).upper().startswith("RES"):
                    continue
                x = casa_circ(g, ext)
                if not x:
                    falta += 1
                    erros.append(f"{q['quadro']} circ {g['n']}: não extraído")
                    continue
                achados += 1
                pares.add(id(x))
                gv_carga = g.get("carga_W")
                if gv_carga is None and g.get("carga"):
                    gv_carga = carga(str(g["carga"]).replace(" ", ""))
                gab = {"descricao": g.get("descricao"), "carga_W": gv_carga, "A": g.get("A"),
                       "fases": g.get("fases") or g.get("fase"), "polos": g.get("polos")}
                for c in campos[:5]:
                    gv = gab[c]
                    if gv is None or (c == "A" and num(gv) is None):
                        continue
                    tot[c] += 1
                    xv = x.get("disjuntor_A") if c == "A" else x.get(c)
                    if c == "descricao" and x.get("potencia_literal"):    # motor: vale a potência escrita ("7,5cv")
                        igual = norm(x["potencia_literal"]) in norm(gv)
                    elif c == "descricao":
                        igual = bool(norm(xv)) and (norm(gv) in norm(xv) or norm(xv) in norm(gv))
                    elif c in ("carga_W", "A", "polos"):
                        igual = xv is not None and abs(float(xv) - float(gv)) < 0.5
                    else:
                        igual = norm(xv) == norm(gv)
                    ok[c] += bool(igual)
                    if not igual:
                        erros.append(f"{q['quadro']} circ {g['n']} {c}: gabarito={gv!r} extraído={xv!r}")
                if g.get("dr"):
                    grupos[str(g["dr"])][x.get("dr")] += 1
                    # corrente do DR, quando o gabarito a escreve ("IR 25A", "IDR 63A", "geral" = DR geral do quadro)
                    m = re.search(r"(\d{2,3})\s*A", str(g["dr"]))
                    ga = int(m.group(1)) if m else (dr_geral if str(g["dr"]).lower() == "geral" else None)
                    if ga is not None:
                        tot["dr_A"] += 1
                        xa = drs.get(x.get("dr"), {}).get("corrente_A")
                        ok["dr_A"] += xa == ga
                        if xa != ga:
                            erros.append(f"{q['quadro']} circ {g['n']} dr_A: gabarito={g['dr']!r} extraído={x.get('dr')}={xa}")
            for c in ext.values():
                if id(c) not in pares:
                    sobra += 1
                    erros.append(f"{q['quadro']} circ {c['n']} ({c['descricao']}): extraído sem par no gabarito")
            # agrupamento: cada rótulo do gabarito tem de cair num DR só, e rótulos diferentes em DRs diferentes
            dono = {}
            for rot, cnt in grupos.items():
                d, n_ = cnt.most_common(1)[0]
                tot["dr_grupo"] += sum(cnt.values())
                certo = n_ if d is not None and d not in dono.values() else 0
                ok["dr_grupo"] += certo
                dono[rot] = d
                if certo < sum(cnt.values()):
                    erros.append(f"{q['quadro']} DR '{rot}': extraído {dict(cnt)}")
            # disjuntor geral
            gg = next((c.get("corrente_A") for c in q.get("componentes", []) if c.get("tipo") in ("disjuntor_din", "disjuntor_caixa_moldada")
                       and str(c.get("funcao", "")).lower().startswith("geral")), None)
            if gg is not None and qq is not None:
                tot["geral_A"] += 1
                xg = (qq.get("geral") or {}).get("disjuntor_A")
                ok["geral_A"] += xg == gg
                if xg != gg:
                    erros.append(f"{q['quadro']} geral: gabarito={gg} extraído={xg}")
    extras = sum(1 for k, qs in E.items() if k not in usados for qq in qs for c in qq["circuitos"] if not c["reserva"])
    print(f"circuitos do gabarito casados: {achados} · não extraídos: {falta} · extraídos sem par no gabarito: {sobra} "
          f"(precisão {100 * achados / max(achados + sobra, 1):.0f} %) · em quadros fora do gabarito: {extras}")
    for c in campos[:5] + ["dr_grupo", "dr_A", "geral_A"]:
        print(f"  {c:10s} {ok[c]:4d}/{tot[c]:<4d} ({100 * ok[c] / max(tot[c], 1):.0f} %)")
    print("quadros:", "; ".join(f"{k}→{v.get('usado')} ({v['casamento']})" for k, v in mapa.items()))
    if a.detalhe:
        print("\n".join(erros))
    if a.saida:
        json.dump({"casados": achados, "nao_extraidos": falta, "sem_par": sobra, "ok": ok, "total": tot, "quadros": mapa, "erros": erros},
                  open(a.saida, "w"), ensure_ascii=False, indent=1)


def cmp_blocos(a):
    """Contra os atributos dos blocos de circuito do DWG (QUADRO, CIRCUITO, DESCRICAO, SECCAO, DISJUNTOR, CURVA).
    O mesmo circuito aparece em muitos blocos, às vezes com atributos trocados: vale se QUALQUER variante bate."""
    E = carrega_extraido(a.extraido)
    blocos = json.load(open(a.blocos))
    blocos = blocos.get("planta", blocos).get("blocos", [])
    G = defaultdict(list)
    for b in blocos:
        at = b.get("atributos") or {}
        if "CIRCUITO" in at and "DISJUNTOR" in at:
            G[(str(at.get("QUADRO", "")).strip(), str(at["CIRCUITO"]).replace("\xa0", "").strip())].append(at)
    campos = {"descricao": "DESCRICAO", "secao_mm2": "SECCAO", "disjuntor_A": "DISJUNTOR", "curva": "CURVA", "polos": "POLOS_CIRC"}
    ok, tot = Counter(), Counter()
    comuns, erros = 0, []
    for (qn, cn), ats in sorted(G.items()):
        qs = E.get(qn)
        if not qs:
            continue
        x = next((c for qq in qs for c in qq["circuitos"] if c["n"] == cn), None)
        if not x:
            continue
        comuns += 1
        for c, k in campos.items():
            vs = {str(at.get(k, "")).strip() for at in ats} | ({str(at.get("POLOS_CIRC", "")).strip() for at in ats}
                                                                 if c == "descricao" else set())
            xv = x.get(c)
            tot[c] += 1
            if c == "descricao":
                igual = any(norm(v) and (norm(v) in norm(xv) or norm(xv) in norm(v)) for v in vs if not RE_NUM.match(v))
            elif c in ("secao_mm2", "disjuntor_A", "polos"):
                igual = any(num(v) is not None and xv is not None and abs(num(v) - float(xv)) < 1e-6 for v in vs)
            else:
                igual = any(norm(v) == norm(xv) for v in vs)
            ok[c] += igual
            if not igual:
                erros.append(f"{qn} circ {cn} {c}: blocos={sorted(vs)} extraído={xv!r}")
    print(f"circuitos em comum (quadro e nº): {comuns}")
    for c in campos:
        print(f"  {c:12s} {ok[c]:4d}/{tot[c]:<4d}")
    if a.detalhe:
        print("\n".join(erros))
    if a.saida:
        json.dump({"comuns": comuns, "ok": ok, "total": tot, "erros": erros}, open(a.saida, "w"), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("unifilar")
    u.add_argument("texto", nargs="+", help="texto lido pelo levantamento-shx.py (o 1º define os circuitos), ou a própria "
                                             "prancha .pdf quando ela tem camada de texto")
    u.add_argument("--pdf", help="prancha (para achar a moldura de cada quadro)")
    u.add_argument("--regioes", help="JSON {quadro: [x0,y0,x1,y1]} (substitui a detecção pelo título)")
    u.add_argument("--prancha", default=None)
    u.add_argument("--saida", required=True)
    t = sub.add_parser("tabela")
    t.add_argument("pdf")
    t.add_argument("--pagina", type=int, default=0)
    t.add_argument("--prancha", default=None)
    t.add_argument("--saida", required=True)
    c = sub.add_parser("comparar")
    c.add_argument("extraido", nargs="+")
    c.add_argument("--bom", nargs="+")
    c.add_argument("--blocos")
    c.add_argument("--prancha", default=None)
    c.add_argument("--detalhe", action="store_true")
    c.add_argument("--saida")
    a = ap.parse_args()
    if a.cmd == "unifilar":
        if not a.regioes and not a.pdf:
            ap.error("unifilar: passe --pdf (região pelo título) ou --regioes")
        cmd_unifilar(a)
    elif a.cmd == "tabela":
        cmd_tabela(a)
    elif a.bom:
        cmp_bom(a)
    elif a.blocos:
        cmp_blocos(a)
    else:
        ap.error("comparar: passe --bom ou --blocos")


if __name__ == "__main__":
    main()
