"""Planilha de levantamento do viário (implantação) IDÊNTICA ao modelo do operador, a partir da medição pelo eixo.

Entrada: config da obra (data/projects/<obra>/viario/planilha-<obra>.yaml): pranchas (medicao/*.json de
viario-medir-eixo.py), exclusões, `modelo` (a planilha do operador usada como molde: Obra S, "Levantamento -
Hidrossanitário - R00", entregue ao cliente), `saida` e `mapa`; catálogo de descrições data/viario-descricoes.yaml.
Saída: o próprio .xlsx do modelo com o XML editado — MENU, CONSIDERAÇÕES · EXCLUSÕES, LEVANTAMENTO (metros por folha e
escopo; Qtde. com as fórmulas do modelo), LISTA DE MATERIAL · CONSOLIDADA (com o painel do modelo) e LISTA MESTRA ·
PROJETOS. Formatação, logo, caixas de texto do cabeçalho, larguras e impressão ficam como no modelo (operador, 14/10:
"tem que ficar idêntico"). Também grava o `mapa` (cada ponto medido com a linha da planilha) para viario-mapa.py.
Barras: ROUNDUP(m / 6 × 1,05); luva a cada 6 m; concreto e PEAD em metro. Nunca sobrescreve (gerar Rn+1).

Uso: python3 viario-planilha.py CONFIG.yaml [--descricoes data/viario-descricoes.yaml] [--resumo resumo.json]
"""
import os, re, sys, json, math, argparse
from collections import defaultdict
import yaml
import zipfile, shutil
from xml.sax.saxutils import escape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("config")
ap.add_argument("--descricoes", default=os.path.join(RAIZ, "data/viario-descricoes.yaml"))
ap.add_argument("--resumo", default=None, help="grava também um JSON com os metros por item (para conferência)")
a = ap.parse_args()
C = yaml.safe_load(open(a.config)); base = os.path.dirname(os.path.abspath(a.config))
D = yaml.safe_load(open(a.descricoes)); PAR = D["parametros"]; FAM = D["familias"]; SIS = D["sistemas"]
if os.path.exists(C["saida"]):
    sys.exit(f"já existe: {C['saida']} — não sobrescrevo; gere a próxima revisão")

GRUPOS = ["Viário", "Torres, anexos e casas"]
NOME_GRUPO = {"Viário": "IMPLANTAÇÃO GERAL · VIÁRIO", "Torres, anexos e casas": "IMPLANTAÇÃO GERAL · TORRES, ANEXOS E CASAS"}
ORIGEM = {"regra do operador (sem material: Ø75–150 PVC série R; Ø200 ocre)": "Ø do rótulo ou da largura; material pela regra do operador para rótulo sem material (Ø75–150 PVC série R, Ø200 ocre)",
          "material do trecho vizinho escrito": "Ø do rótulo; material do trecho vizinho do mesmo Ø com material escrito",
          "lido": "Rótulo do trecho na prancha", "herdado": "Rótulo do trecho vizinho, com o mesmo Ø desenhado",
          "largura": "Ø pela largura desenhada do tubo; material pela especificação da prancha",
          "camada": "Ø pelo nome da camada do desenho", "único na prancha": "Único material e Ø rotulados para o sistema na prancha"}
ORDEM_FAM = list(FAM)


def familia(sis, mat, dn):
    m = SIS.get(sis)
    if not m: return None
    f = m.get(mat) if mat else None
    if f is None and (not mat or mat not in m):
        f = m.get("*")
    if isinstance(f, dict):
        f = f["ate_200"] if dn <= 200 else f["300_400"] if dn <= 400 else f["de_500"]
    return f


ESCRITO = re.compile(r"OCRE|PVCR|PVC|C\.\s?S\.|C\.\s?A\.|DRENO|PEAD|PEX", re.I)
DRENAGEM = ("ESGOTO", "GORDURA", "PLUVIAL")


def material_escrito(q):
    """O material só vale se estiver ESCRITO no rótulo (lido ou herdado); "Ø150" sozinho não diz material (R27.51)."""
    return bool(q.get("rot")) and bool(ESCRITO.search(q["rot"].split(" (a ")[0]))


def regra_sem_material(dn):
    """Operador, 14/10: rótulo sem material — Ø75, Ø100 e Ø150 = PVC série R; Ø200 = ocre. Acima de 200: só herdando de
    um rótulo escrito no mesmo tubo (o "Ø300" da PVAP.20 era o C.S. Ø300)."""
    if dn in (75, 100, 150): return "PVC"
    if dn == 200: return "OCRE"
    return None


def dentro(q, cx):
    """cx = caixa [x0, y0, x1, y1] (m) ou {"pontos": [[x, y], ...], "raio": r}: o traçado de um trecho apontado pelo
    operador no mapeamento (Obra P2, 14/10: "esses trechos não entram") — o retângulo pegava pontas de outros tubos."""
    if isinstance(cx, dict):
        r = cx.get("raio", 0.2)
        return any(abs(q["x"] - x) <= r and abs(q["y"] - y) <= r and math.hypot(q["x"] - x, q["y"] - y) <= r for x, y in cx["pontos"])
    return cx[0] <= q["x"] <= cx[2] and cx[1] <= q["y"] <= cx[3]


for arq_ in C.get("exclusoes_arquivos", []):   # exclusões por traçado de trecho (JSON gerado das respostas do operador)
    C.setdefault("exclusoes", []).extend(json.load(open(os.path.join(base, arq_))))
metros = defaultdict(float)            # (sis, fam, dn, folha, grupo) → m
memoria = defaultdict(float)           # (sis, grupo, fam/mat, dn, fonte) → m
conferir = defaultdict(float)          # (sis, grupo, motivo) → m
excluido = defaultdict(float)          # (sis, motivo) → m
mapa = []                              # pontos para o mapeamento nos PDFs: (folha, sis, situação, chave/motivo, x, y, u, m)
conex = defaultdict(int)               # (sis, fam, tipo, dn, folha, grupo) → peças (conexões apontadas no mapeamento)
mapa_conex = []                        # (folha, sis, fam, tipo, dn, x, y)
MARC = json.load(open(os.path.join(base, C["marcacoes"]))) if C.get("marcacoes") else {}


def _perto_seg(q, sg, tol, margem=0.3):
    x0, y0, x1, y1 = sg; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1e-9
    t = ((q["x"] - x0) * dx + (q["y"] - y0) * dy) / L
    return -margem <= t <= L + margem and abs((q["x"] - x0) * dy - (q["y"] - y0) * dx) / L <= tol


def aplica_marcacoes(M, MK):
    """Marcações do operador no mapeamento (Obra P2 R05, 15/10/2026), por folha:
    somente   — {sistemas, segmentos [[x0,y0,x1,y1] m], tol}: só entra o que está sob a linha azul (o resto sai calado);
    incluir_trechos / excluir_trechos — {sistema: [id do trecho]}: volta um trecho que a regra tirou / tira um trecho;
    extras    — [{sistema, dn, mat, rot, classe, segmentos}]: trecho que a medição não tinha, medido pela marcação;
    material  — {sistema: material} (gás em Sigas); conexoes — [{tipo, dn, x, y}]."""
    for sis, S_ in M["sistemas"].items():
        inc = set(MK.get("incluir_trechos", {}).get(sis, [])); exc = set(MK.get("excluir_trechos", {}).get(sis, []))
        volta = [dict(q, classe=q.get("classe_pdf") if q.get("classe_pdf") in ("viario", "ligacao") else "viario", incluido=True)
                 for q in S_.get("saiu", []) if q.get("trecho") in inc]
        S_["saiu"] = [q for q in S_.get("saiu", []) if q.get("trecho") not in inc]
        S_["pontos"] = [dict(q, incluido=True) if q.get("trecho") in inc else q for q in S_["pontos"] if q.get("trecho") not in exc] + volta
    for ex in MK.get("extras", []):
        S_ = M["sistemas"].setdefault(ex["sistema"], {"pontos": []}); todos = list(S_["pontos"])   # não conta 2× o que o mesmo sistema já mediu
        for i_, (x0, y0, x1, y1) in enumerate(ex["segmentos"]):
            L = math.hypot(x1 - x0, y1 - y0); n_ = max(1, math.ceil(L / 0.25)); u = [(x1 - x0) / L, (y1 - y0) / L]
            for j in range(n_):
                t = (j + 0.5) / n_; q = {"x": x0 + t * (x1 - x0), "y": y0 + t * (y1 - y0), "m": L / n_, "u": u, "dn": ex["dn"], "mat": ex["mat"],
                                        "fonte": "lido", "rot": ex["rot"], "classe": ex.get("classe", "viario"), "trecho": f"extra-{ex['rot']}-{i_}", "incluido": True}
                if not any(abs(q["x"] - o["x"]) < 0.3 and abs(q["y"] - o["y"]) < 0.3 for o in todos):
                    S_["pontos"].append(q)
    so = MK.get("somente")
    if so:
        for sis in so["sistemas"]:
            if sis not in M["sistemas"]: continue
            M["sistemas"][sis]["pontos"] = [q for q in M["sistemas"][sis]["pontos"] if (q.get("dn") or not so.get("descartar_sem_dn"))
                                            and any(_perto_seg(q, sg, so.get("tol", 1.0)) for sg in so["segmentos"])]
            M["sistemas"][sis]["saiu"] = []
    for sis, mat in MK.get("material", {}).items():
        for q in M["sistemas"].get(sis, {}).get("pontos", []): q["mat"] = mat
    if MK.get("conexoes"): M["conexoes"] = MK["conexoes"]


for pr in C["pranchas"]:
    M = json.load(open(os.path.join(base, pr["medicao"])))
    aplica_marcacoes(M, MARC.get(pr["folha"], {}))
    # Ø pela largura só vale se a folha rotula esse Ø (esgoto, gordura e pluvial juntos: os rótulos "Ø75" sem material
    # caem em qualquer um dos três); esgoto e gordura sem rótulo vão até Ø200 (acima disso é pluvial/concreto)
    fam_sis = lambda s_: "DREN" if s_ in ("ESGOTO", "GORDURA", "PLUVIAL") else s_
    dn_rotulado = defaultdict(set)
    for s_, S_ in M["sistemas"].items():
        for q in S_["pontos"]:
            if q["fonte"] == "lido": dn_rotulado[fam_sis(s_)].add(q["dn"])
    for sis in pr["sistemas"]:
        if sis not in M["sistemas"]: continue
        # pontos com material ESCRITO, por Ø — para herdar o material dos Ø ≥ 300 sem material (mesmo tubo, até 30 m)
        escritos = defaultdict(list)
        for q in M["sistemas"][sis]["pontos"]:
            if material_escrito(q): escritos[q["dn"]].append((q["x"], q["y"], q["mat"]))
        for q in M["sistemas"][sis]["pontos"]:
            g = "Viário" if q["classe"] == "viario" else "Torres, anexos e casas"
            ex = None if q.get("incluido") else next((e for e in C.get("exclusoes", []) if e["sistema"] == sis and q["fonte"] == e.get("fonte", q["fonte"])
                       and dentro(q, e["caixa"])), None)
            P_ = (pr["folha"], sis, q["x"], q["y"], q.get("u", (1, 0)), q["m"], g, {"fonte": q["fonte"], "rot": q.get("rot", ""), "mat": q["mat"]})
            if ex:
                # "nao_e_tubo": símbolo desenhado na camada do tubo (torneira, F02–F05 do Obra A) — sai do "a conferir" e
                # aparece no mapeamento como retirado, mas não vira linha das considerações (não é tubo retirado)
                # "sem_consideracao": retirada por resposta do operador já explicada nas notas (regra do lado do prédio)
                if not (ex.get("nao_e_tubo") or ex.get("sem_consideracao")): excluido[(sis, ex["motivo"])] += q["m"]
                mapa.append(("retirado", ex["motivo"]) + P_); continue
            dn = q["dn"] or q.get("dn_larg") or 0
            if not dn:
                conferir[(sis, g, "Ø não lido na prancha")] += q["m"]; mapa.append(("conferir", "Ø não lido na prancha") + P_); continue
            if sis in ("ESGOTO", "GORDURA", "PLUVIAL") and q["fonte"] == "largura" and dn < 75:
                conferir[(sis, g, "traço com largura menor que Ø75, sem rótulo, junto a fachada ou caixa (provável feixe de linhas, não tubo)")] += q["m"]; mapa.append(("conferir", "traço com largura menor que Ø75, sem rótulo, junto a fachada ou caixa (provável feixe de linhas, não tubo)") + P_); continue
            if q["fonte"] == "largura" and (dn not in dn_rotulado[fam_sis(sis)] or (sis != "PLUVIAL" and dn > 200)):
                conferir[(sis, g, "largura desenhada sem rótulo, com Ø que a folha não usa neste sistema (provável cruzamento ou caixa)")] += q["m"]; mapa.append(("conferir", "largura desenhada sem rótulo, com Ø que a folha não usa neste sistema (provável cruzamento ou caixa)") + P_); continue
            mat = q["mat"]
            if sis in DRENAGEM and not material_escrito(q):
                mat = regra_sem_material(dn)
                if mat is None:
                    viz = [(math.hypot(x - q["x"], y - q["y"]), m_) for x, y, m_ in escritos.get(dn, [])]
                    viz = [v for v in viz if v[0] <= 30]
                    mat = min(viz)[1] if viz else None
                if mat is None and len({m_ for _, _, m_ in escritos.get(dn, [])}) == 1:
                    # todos os rótulos desse Ø na folha têm o MESMO material (Obra A: todo Ø300 escrito é C.S.; F07, ligação
                    # BL→PVAP.11 "C.S. Ø300"); no Obra P2 o Ø300 tem C.S. e ocre e não entra aqui
                    mat = escritos[dn][0][2]; unico = True
                else:
                    unico = False
                if mat is None:
                    conferir[(sis, g, f"Ø{dn} sem material escrito e sem trecho vizinho escrito")] += q["m"]; mapa.append(("conferir", f"Ø{dn} sem material escrito e sem trecho vizinho escrito") + P_); continue
                memoria_fonte = ("regra do operador (sem material: Ø75–150 PVC série R; Ø200 ocre)" if dn <= 200 else
                                 "único material escrito desse Ø na folha" if unico else "material do trecho vizinho escrito")
            else:
                memoria_fonte = None
            f = familia(sis, mat, dn)
            if not f:
                conferir[(sis, g, f"material {q['mat'] or '?'} sem item no padrão")] += q["m"]; mapa.append(("conferir", f"material {q['mat'] or '?'} sem item no padrão") + P_); continue
            if f == "pvc_serie_r" and dn < 40:
                conferir[(sis, g, f"rótulo Ø{dn} sem material junto ao tubo (provável rótulo de outra rede)")] += q["m"]; mapa.append(("conferir", f"rótulo Ø{dn} sem material junto ao tubo (provável rótulo de outra rede)") + P_); continue
            metros[(sis, f, dn, pr["folha"], g)] += q["m"]; mapa.append(("lista", (sis, f, dn)) + P_[:-1] + ({**P_[-1], "origem": memoria_fonte or q["fonte"]},))
        for cn in M.get("conexoes", []) if sis == "GAS_REDE" else []:
            viz = min(M["sistemas"][sis]["pontos"], key=lambda q: math.hypot(q["x"] - cn["x"], q["y"] - cn["y"]))
            f = familia(sis, viz["mat"], cn["dn"]); g = "Viário" if viz["classe"] == "viario" else "Torres, anexos e casas"
            conex[(sis, f, cn["tipo"], cn["dn"], pr["folha"], g)] += 1; mapa_conex.append((pr["folha"], sis, f, cn["tipo"], cn["dn"], cn["x"], cn["y"]))
        # o que a medição por trecho tirou pela regra do operador (lado do prédio da 1ª caixa, dentro do prédio) aparece
        # no MAPEAMENTO como retirado, para quem confere ver o que saiu; não entra na planilha nem nas considerações
        for q in M["sistemas"][sis].get("saiu", []):
            mapa.append(("retirado", q["motivo"].capitalize(), pr["folha"], sis, q["x"], q["y"], q.get("u", (1, 0)), q["m"],
                         "Viário" if q.get("classe_pdf") == "viario" else "Torres, anexos e casas", {"fonte": q.get("fonte"), "rot": q.get("rot", ""), "mat": q.get("mat", "")}))
            memoria[(sis, g, f, dn, memoria_fonte or q["fonte"])] += q["m"]


# =============================================================================================================
# Escrita: a planilha sai do MODELO do operador (Obra S, "Levantamento - Hidrossanitário"), editando o XML do
# próprio arquivo — formatação, logo, caixas de texto do cabeçalho (OBRA, CLIENTE, LOCAL, DISCIPLINA, DATA), larguras,
# painel da lista e impressão ficam idênticos; só mudam os textos e as linhas de dados (estilo copiado da linha-modelo).
# =============================================================================================================
MODELO = C["modelo"]
NOME_LEV = "LEVANTAMENTO · HIDRÁULICA E GÁS"
TITULO_SIS = {"ESGOTO": "Tubulações e Conexões de Esgoto Sanitário", "GORDURA": "Tubulações e Conexões de Esgoto Gorduroso",
              "PLUVIAL": "Tubulações e Conexões de Águas Pluviais", "AGUA_FRIA": "Tubulações de Água Fria",
              "RECALQUE": "Tubulações de Recalque", "INCENDIO": "Tubulações de Incêndio (Hidrantes)",
              "TORNEIRAS": "Tubulações das Torneiras de Jardim (Cruzamento do Viário)", "GAS_REDE": "Tubulações de Gás (Rede Enterrada)"}


def L(n):
    s_ = ""
    while n: n, r_ = divmod(n - 1, 26); s_ = chr(65 + r_) + s_
    return s_


def cx(ref, st, txt=None, num=None, fml=None):
    if fml is not None: return f'<c r="{ref}" s="{st}"><f>{escape(fml)}</f></c>'
    if num is not None: return f'<c r="{ref}" s="{st}"><v>{num}</v></c>'
    if txt is not None: return f'<c r="{ref}" s="{st}" t="inlineStr"><is><t xml:space="preserve">{escape(str(txt))}</t></is></c>'
    return f'<c r="{ref}" s="{st}"/>'


def rx(r, cells, attrs=""):
    return f'<row r="{r}"{(" " + attrs) if attrs else ""}>' + "".join(cells) + "</row>"


def linhas_modelo(x):
    return {int(re.search(r'r="(\d+)"', m.group(0)).group(1)): m.group(0) for m in re.finditer(r'<row [^>]*?(?:/>|>.*?</row>)', x, re.S)}


def troca_sheetdata(x, linhas, merges, dim):
    x = re.sub(r'<sheetData>.*?</sheetData>|<sheetData/>', lambda _: "<sheetData>" + "".join(linhas) + "</sheetData>", x, flags=re.S)
    mc = f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in merges) + "</mergeCells>" if merges else ""
    x = re.sub(r'<mergeCells[^>]*>.*?</mergeCells>', lambda _: mc, x, flags=re.S) if "<mergeCells" in x else x.replace("</sheetData>", "</sheetData>" + mc, 1)
    return re.sub(r'<dimension ref="[^"]*"/>', f'<dimension ref="{dim}"/>', x)


def altura(txt, por_linha=120, base=24):
    return max(base, 15 * math.ceil(len(txt) / por_linha) + 9)


z = zipfile.ZipFile(MODELO); arq = {n: z.read(n) for n in z.namelist()}
X = lambda n: arq[n].decode("utf-8")

# ---------------- LEVANTAMENTO (sheet3)
cols = [(pr, g) for pr in C["pranchas"] for g in GRUPOS]
c0 = 4; cN = c0 + len(cols) - 1; LN = L(cN)
x3 = X("xl/worksheets/sheet3.xml"); M3 = linhas_modelo(x3)
lin = [M3[1]]
hdr = {2: ('s="26" customFormat="1" ht="13.2" customHeight="1"', (146, 143, 143)), 3: ('s="26" customFormat="1" ht="40.2" customHeight="1"', (147, 144, 144)),
       4: ('s="26" customFormat="1" ht="13.8" customHeight="1"', (147, 144, 144)), 5: ('s="26" customFormat="1" ht="58" customHeight="1"', (147, 144, 144)),
       6: ('s="21" customFormat="1" ht="15" customHeight="1"', (148, 145, 145))}
for r, (at, (sa, sb, sc)) in hdr.items():
    cel = [cx(f"A{r}", sa, "Descrição" if r == 2 else None), cx(f"B{r}", sb, "Unid." if r == 2 else None), cx(f"C{r}", sc, "Qtde." if r == 2 else None)]
    for i, (pr, g) in enumerate(cols):
        c = L(c0 + i); pri, ult = i == 0, i == len(cols) - 1
        if r == 2: cel.append(cx(f"{c}2", 62, "Folha"))
        if r == 3: cel.append(cx(f"{c}3", 24 if pri else 23, pr["folha"]))
        if r == 4: cel.append(cx(f"{c}4", 62, "Descrição"))
        if r == 5: cel.append(cx(f"{c}5", 63 if ult else 60, f"{pr['titulo']} · {g}"))
        if r == 6: cel.append(cx(f"{c}6", 8 if pri else (6 if ult else 5), num=1))
    lin.append(rx(r, cel, at))
merges = ["A2:A6", "B2:B6", "C2:C6"]
r = 7; linha_item = {}; descr_linhas = defaultdict(list); ordem_sis = [s_ for s_ in SIS if any(k[0] == s_ for k in metros)]
soma = lambda rr: "+".join(f"{L(c0 + i)}{rr}*${L(c0 + i)}$6" for i in range(len(cols)))
for sis in ordem_sis:
    lin.append(rx(r, [cx(f"A{r}", 142, TITULO_SIS.get(sis, SIS[sis]["titulo"])), cx(f"B{r}", 142), cx(f"C{r}", 142)] +
                  [cx(f"{L(c0 + i)}{r}", 64) for i in range(len(cols))], 's="21" customFormat="1" ht="15" customHeight="1"'))
    merges.append(f"A{r}:C{r}"); r += 1; k_ = 0
    itens = sorted({(k[1], k[2]) for k in metros if k[0] == sis}, key=lambda x_: (ORDEM_FAM.index(x_[0]), x_[1]))
    for f, dn in itens:
        fam = FAM[f]
        for parte in ("tubo", "luva"):
            if parte not in fam: continue
            it = fam[parte]; desc = it["descricao"].format(dn=dn); cinza = k_ % 2 == 0; k_ += 1
            sA, sB, sC, sD, sE = (14, 15, 18, 16, 17) if cinza else (10, 11, 19, 12, 13)
            cel = [cx(f"A{r}", sA, desc), cx(f"B{r}", sB, it["unid"])]
            barra_m, luva_m = it.get("barra_m", PAR["barra_m"]), it.get("luva_a_cada_m", PAR["luva_a_cada_m"])
            if it["calculo"] == "barra": q = f"ROUNDUP((({soma(r)})/{barra_m}*{1 + PAR['perda']}),0)"
            elif it["calculo"] == "luva": q = f"ROUNDUP((({soma(r - 1)})/{luva_m}),0)"
            else: q = soma(r)
            cel.append(cx(f"C{r}", sC, fml=q))
            for i, (pr, g) in enumerate(cols):
                c = L(c0 + i); m = metros.get((sis, f, dn, pr["folha"], g), 0); st = sD if i == 0 else sE
                if not m: cel.append(cx(f"{c}{r}", st))
                elif parte == "tubo": cel.append(cx(f"{c}{r}", st, num=round(m, 1)))   # operador, 15/10: uma casa decimal
                else: cel.append(cx(f"{c}{r}", st, fml=f"ROUNDUP({c}{r - 1}/{luva_m},0)"))
            lin.append(rx(r, cel))
            if parte == "tubo": linha_item[(sis, f, dn)] = r
            descr_linhas[desc].append((r, it["unid"], sis, f, dn, parte)); r += 1
        for tipo in fam.get("conexoes", {}):
            if not any(k[:4] == (sis, f, tipo, dn) for k in conex): continue
            it = fam["conexoes"][tipo]; desc = it["descricao"].format(dn=dn); cinza = k_ % 2 == 0; k_ += 1
            sA, sB, sC, sD, sE = (14, 15, 18, 16, 17) if cinza else (10, 11, 19, 12, 13)
            cel = [cx(f"A{r}", sA, desc), cx(f"B{r}", sB, it["unid"]), cx(f"C{r}", sC, fml=soma(r))]
            for i, (pr, g) in enumerate(cols):
                n_ = conex.get((sis, f, tipo, dn, pr["folha"], g), 0); st = sD if i == 0 else sE
                cel.append(cx(f"{L(c0 + i)}{r}", st, num=n_) if n_ else cx(f"{L(c0 + i)}{r}", st))
            lin.append(rx(r, cel)); linha_item[(sis, f, dn, tipo)] = r
            descr_linhas[desc].append((r, it["unid"], sis, f, dn, tipo)); r += 1
fim3 = r - 1
x3 = troca_sheetdata(x3, lin, merges, f"A1:{LN}{fim3}")
x3 = re.sub(r'(<pane [^>]*topLeftCell=")[A-Z]+\d+', r'\g<1>D7', x3)
x3 = re.sub(r'(<selection pane="bottomRight" activeCell=")[A-Z]+\d+(" sqref=")[A-Z]+\d+', r'\g<1>A7\g<2>A7', x3)
arq["xl/worksheets/sheet3.xml"] = x3.encode()

# ---------------- LISTA DE MATERIAL · CONSOLIDADA (sheet4)
# Operador, 15/10/2026: lista precificada e o painel no TOPO, mais profissional (o painel lateral do modelo saía sem os
# rótulos). Colunas A–E; painel = 4 indicadores, investimento por grupo de material e os 5 maiores itens; depois a lista.
ST = X("xl/styles.xml")
def _add(tag, item):
    global ST
    cont = {"font": "fonts", "fill": "fills", "border": "borders", "xf": "cellXfs"}[tag]
    m_ = re.search(rf'<{cont} count="(\d+)"', ST); n_ = int(m_.group(1))
    ST = ST.replace(m_.group(0), f'<{cont} count="{n_ + 1}"', 1).replace(f"</{cont}>", item + f"</{cont}>", 1)
    return n_
NF = {}
def numfmt(code):
    global ST
    if code not in NF:
        nid = 200 + len(NF); NF[code] = nid
        m_ = re.search(r'<numFmts count="(\d+)"', ST)
        ST = ST.replace(m_.group(0), f'<numFmts count="{int(m_.group(1)) + 1}"', 1).replace("</numFmts>", f'<numFmt numFmtId="{nid}" formatCode="{escape(code, {chr(34): "&quot;"})}"/></numFmts>', 1)
    return NF[code]
_cache = {}
def estilo(sz=10, b=False, i=False, cor="FF1F2A3D", fundo=None, h="left", v="center", fmt=0, borda=None, recuo=0, quebra=False):
    """borda: dict lado → (estilo, cor) — ex.: {"bottom": ("thin", "FFD9DEE7")}."""
    k = (sz, b, i, cor, fundo, h, v, fmt, tuple(sorted((borda or {}).items())), recuo, quebra)
    if k in _cache: return _cache[k]
    f_ = _add("font", f'<font>{"<b/>" if b else ""}{"<i/>" if i else ""}<sz val="{sz}"/><color rgb="{cor}"/><name val="Arial"/><family val="2"/></font>')
    fi = _add("fill", f'<fill><patternFill patternType="solid"><fgColor rgb="{fundo}"/><bgColor indexed="64"/></patternFill></fill>') if fundo else 0
    bd = "".join(f'<{lado}{f" style={chr(34)}{(borda or {})[lado][0]}{chr(34)}><color rgb={chr(34)}{(borda or {})[lado][1]}{chr(34)}/></{lado}>" if lado in (borda or {}) else "/>"}' for lado in ("left", "right", "top", "bottom"))
    bo = _add("border", f"<border>{bd}<diagonal/></border>") if borda else 0
    al = f'<alignment horizontal="{h}" vertical="{v}"{f" indent={chr(34)}{recuo}{chr(34)}" if recuo else ""}{" wrapText=\"1\"" if quebra else ""}/>'
    x_ = _add("xf", f'<xf numFmtId="{fmt}" fontId="{f_}" fillId="{fi}" borderId="{bo}" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">{al}</xf>')
    _cache[k] = x_; return x_
NAVY, NAVY2, CINZA, CLARO, LINHA, BRANCO, VERDE = "FF3E517A", "FF2C3B5A", "FF6B778C", "FFF3F5F9", "FFDCE1EA", "FFFFFFFF", "FF2E7D32"
R_ = numfmt('"R$" #,##0.00'); R0 = numfmt('"R$" #,##0'); PCT = numfmt("0.0%"); INT = numfmt("#,##0"); DEC1 = numfmt("#,##0.0")
fina = lambda c_=LINHA: {"bottom": ("thin", c_)}
# Qtde. da aba de levantamento: barras e peças inteiras, metros com uma casa (o modelo misturava "9.00" e "1,00")
_xfs = re.findall(r'<xf [^>]*?(?:/>|>.*?</xf>)', re.search(r'<cellXfs.*?</cellXfs>', ST, re.S).group(0), re.S)
def clone_xf(i_, fmt):
    return _add("xf", re.sub(r'numFmtId="\d+"', f'numFmtId="{fmt}"', _xfs[i_], 1).replace("<xf ", '<xf applyNumberFormat="1" ', 1) if "applyNumberFormat" not in _xfs[i_] else re.sub(r'numFmtId="\d+"', f'numFmtId="{fmt}"', _xfs[i_], 1))
QST = {(st_, u_): clone_xf(st_, DEC1 if u_ == "m" else INT) for st_ in (18, 19) for u_ in ("m", "x")}
x3 = arq["xl/worksheets/sheet3.xml"].decode()
for ls in descr_linhas.values():
    for r_, un_, *_ in ls:
        x3 = re.sub(rf'<c r="C{r_}" s="(18|19)"', lambda m_: f'<c r="C{r_}" s="{QST[(int(m_.group(1)), "m" if un_ == "m" else "x")]}"', x3, count=1)
arq["xl/worksheets/sheet3.xml"] = x3.encode()
s_banda = estilo(11, True, cor=BRANCO, fundo=NAVY, recuo=1); s_banda_r = estilo(9, False, True, cor="FFD6DCE8", fundo=NAVY, h="right")
s_kpi_rot = estilo(8, True, cor=CINZA, fundo=CLARO, recuo=1, borda={"left": ("thick", NAVY)}); s_kpi_rot2 = estilo(8, True, cor=CINZA, fundo=CLARO, recuo=1)
s_kpi_val_r = estilo(20, True, cor=NAVY2, fundo=CLARO, fmt=R_, recuo=1, borda={"left": ("thick", NAVY)}); s_kpi_val = estilo(20, True, cor=NAVY2, fundo=CLARO, fmt=INT, recuo=1, borda={"left": ("thick", NAVY)})
s_kpi_val2 = estilo(20, True, cor=NAVY2, fundo=CLARO, fmt=INT, recuo=1); s_kpi_pct = estilo(20, True, cor=NAVY2, fundo=CLARO, fmt=PCT, recuo=1, borda={"left": ("thick", NAVY)})
s_kpi_maior = estilo(14, True, cor=NAVY2, fundo=CLARO, fmt=R_, recuo=1, borda={"left": ("thick", NAVY)})
s_kpi_sub = estilo(8, False, True, cor=CINZA, fundo=CLARO, recuo=1, borda={"left": ("thick", NAVY)}); s_kpi_sub2 = estilo(8, False, True, cor=CINZA, fundo=CLARO, recuo=1)
s_kpi_sub_q = estilo(8, False, True, cor=CINZA, fundo=CLARO, recuo=1, borda={"left": ("thick", NAVY)}, quebra=True, v="top")
s_cab = estilo(8, True, cor=CINZA, borda=fina(NAVY), recuo=1); s_cab_c = estilo(8, True, cor=CINZA, borda=fina(NAVY), h="center"); s_cab_r = estilo(8, True, cor=CINZA, borda=fina(NAVY), h="right")
s_g_nome = estilo(10, False, cor="FF1F2A3D", borda=fina(), recuo=1); s_g_n = estilo(10, cor=CINZA, borda=fina(), h="center", fmt=INT)
s_g_pct = estilo(10, True, cor=NAVY2, borda=fina(), h="right", fmt=PCT); s_g_val = estilo(10, True, cor=NAVY2, borda=fina(), h="right", fmt=R_)
s_rank = estilo(10, True, cor=BRANCO, fundo=NAVY, h="center"); s_t5_nome = estilo(10, cor="FF1F2A3D", borda=fina(), recuo=1)
s_t5_q = estilo(10, cor=CINZA, borda=fina(), h="center")
s_tot_rot = estilo(12, True, cor=BRANCO, fundo=NAVY, h="right"); s_tot_val = estilo(12, True, cor=BRANCO, fundo=NAVY, h="right", fmt=R_)
s_nota = estilo(8, False, True, cor=CINZA, quebra=True, v="top")
s_branco = estilo(10)
def s_item(col, j_, unid):
    zebra = "FFF7F8FB" if j_ % 2 else None
    if col == "A": return estilo(10, fundo=zebra, borda=fina(), recuo=1)
    if col == "B": return estilo(10, cor=CINZA, fundo=zebra, borda=fina(), h="center")
    if col == "C": return estilo(10, fundo=zebra, borda=fina(), h="right", fmt=DEC1 if unid == "m" else INT)
    if col == "D": return estilo(10, fundo=zebra, borda=fina(), h="right", fmt=R_)
    return estilo(10, True, cor=NAVY2, fundo=zebra, borda=fina(), h="right", fmt=R_)
s_th = {c_: estilo(9, True, cor=BRANCO, fundo=NAVY, h=("left" if c_ == "A" else "center"), recuo=(1 if c_ == "A" else 0)) for c_ in "ABCDE"}

import unicodedata
_sem_acento = lambda t_: unicodedata.normalize("NFKD", t_).encode("ascii", "ignore").decode().lower()
n = len(descr_linhas); PRECO = C.get("precos", {})
GRUPO_FAM = {"pvc_serie_r": "PVC série R · esgoto e águas pluviais", "ocre": "Coletor ocre · esgoto", "concreto_simples": "Tubos de concreto · águas pluviais",
             "concreto_armado": "Tubos de concreto · águas pluviais", "pead_agua": "PEAD · água fria, recalque e torneiras", "pead_incendio": "PEAD · incêndio",
             "pead_gas": "Gás · PEAD", "sigas_gas": "Gás · Sigas Termofusão"}
if any(k[1] == "ocre" and k[0] == "PLUVIAL" for k in metros) and any(k[1] == "ocre" and k[0] != "PLUVIAL" for k in metros):
    GRUPO_FAM["ocre"] = "Coletor ocre · esgoto e águas pluviais"
elif any(k[1] == "ocre" for k in metros) and not any(k[1] == "ocre" and k[0] == "ESGOTO" for k in metros):
    GRUPO_FAM["ocre"] = "Coletor ocre · águas pluviais"
ORD_G = list(dict.fromkeys(GRUPO_FAM.get(f_, f_) for f_ in FAM))
ORD_P = {"tubo": 0, "luva": 1}
itens_lista = sorted(descr_linhas.items(), key=lambda kv: (ORD_G.index(GRUPO_FAM.get(kv[1][0][3], kv[1][0][3])), kv[1][0][3] != "concreto_simples",
                                                           ORD_P.get(kv[1][0][5], 2), kv[1][0][4], _sem_acento(kv[0])))
grupos = []
for f_ in FAM:
    g_ = GRUPO_FAM.get(f_, f_)
    if g_ not in grupos and any(ls[0][3] == f_ for _, ls in itens_lista): grupos.append(g_)
TOP = 5
r_grp = 11; r_top = r_grp + len(grupos) + 3; r_cab = r_top + TOP + 2; p_ = r_cab + 1; u_ = r_cab + n; tot = u_ + 1
EA, EAN = f"$E${p_}:$E${u_}", f"$A${p_}:$A${u_}"
lin = []
for rr, (sa, sm, sz) in ((1, (161, 162, 163)), (2, (164, 165, 166))):
    lin.append(rx(rr, [cx(f"A{rr}", sa), cx(f"B{rr}", sm), cx(f"C{rr}", sm), cx(f"D{rr}", sm), cx(f"E{rr}", sz)], 'ht="34.950000000000003" customHeight="1"'))
lin.append(rx(3, [cx(f"{c_}3", s_branco) for c_ in "ABCDE"], 'ht="9" customHeight="1"'))
lin.append(rx(4, [cx("A4", s_banda, "RESUMO DO INVESTIMENTO EM MATERIAL")] + [cx(f"{c_}4", s_banda) for c_ in "BCD"] + [cx("E4", s_banda)], 'ht="24" customHeight="1"'))
lin.append(rx(5, [cx("A5", s_kpi_rot, "INVESTIMENTO TOTAL"), cx("B5", s_kpi_rot, "ITENS"), cx("C5", s_kpi_rot2), cx("D5", s_kpi_rot, "CONCENTRAÇÃO"), cx("E5", s_kpi_rot, "MAIOR ITEM")], 'ht="20" customHeight="1"'))
lin.append(rx(6, [cx("A6", s_kpi_val_r, fml=f"E{tot}"), cx("B6", s_kpi_val, fml=f"COUNTA({EAN})"), cx("C6", s_kpi_val2),
                  cx("D6", s_kpi_pct, fml=f'IFERROR(SUM(E{r_top}:E{r_top + TOP - 1})/E{tot},0)'), cx("E6", s_kpi_maior, fml=f"IFERROR(MAX({EA}),0)")], 'ht="36" customHeight="1"'))
lin.append(rx(7, [cx("A7", s_kpi_sub, "material, sem mão de obra"), cx("B7", s_kpi_sub, "materiais diferentes"), cx("C7", s_kpi_sub2),
                  cx("D7", s_kpi_sub, f"nos {TOP} maiores itens"), cx("E7", s_kpi_sub_q, fml=f'IFERROR(INDEX({EAN},MATCH(MAX({EA}),{EA},0)),"")')], 'ht="30" customHeight="1"'))
lin.append(rx(8, [cx(f"{c_}8", s_branco) for c_ in "ABCDE"], 'ht="12" customHeight="1"'))
lin.append(rx(9, [cx("A9", s_banda, "INVESTIMENTO POR GRUPO DE MATERIAL")] + [cx(f"{c_}9", s_banda) for c_ in "BCDE"], 'ht="22" customHeight="1"'))
lin.append(rx(10, [cx("A10", s_cab, "Grupo"), cx("B10", s_cab_c, "Itens"), cx("C10", s_cab_c), cx("D10", s_cab_r, "Participação"), cx("E10", s_cab_r, "Valor")], 'ht="18" customHeight="1"'))
for k_, g_ in enumerate(grupos):
    rr = r_grp + k_; linhas_g = [p_ + j_ for j_, (_, ls) in enumerate(itens_lista) if GRUPO_FAM.get(ls[0][3], ls[0][3]) == g_]
    lin.append(rx(rr, [cx(f"A{rr}", s_g_nome, g_), cx(f"B{rr}", s_g_n, num=len(linhas_g)), cx(f"C{rr}", s_g_n),
                       cx(f"D{rr}", s_g_pct, fml=f"IFERROR(E{rr}/E{tot},0)"), cx(f"E{rr}", s_g_val, fml="SUM(" + ",".join(f"E{x_}" for x_ in linhas_g) + ")")], 'ht="18" customHeight="1"'))
rr = r_grp + len(grupos); lin.append(rx(rr, [cx(f"{c_}{rr}", s_branco) for c_ in "ABCDE"], 'ht="12" customHeight="1"'))
rr += 1; lin.append(rx(rr, [cx(f"A{rr}", s_banda, f"OS {TOP} MAIORES ITENS")] + [cx(f"{c_}{rr}", s_banda) for c_ in "BCDE"], 'ht="22" customHeight="1"'))
rr += 1; lin.append(rx(rr, [cx(f"A{rr}", s_cab, "Item"), cx(f"B{rr}", s_cab_c, "Unid."), cx(f"C{rr}", s_cab_c, "Quantidade"), cx(f"D{rr}", s_cab_r, "Participação"), cx(f"E{rr}", s_cab_r, "Valor")], 'ht="18" customHeight="1"'))
assert rr + 1 == r_top
for k_ in range(TOP):
    rr = r_top + k_; pos = f"MATCH(LARGE({EA},{k_ + 1}),{EA},0)"
    lin.append(rx(rr, [cx(f"A{rr}", s_t5_nome, fml=f'IFERROR("{k_ + 1}.  "&INDEX({EAN},{pos}),"")'), cx(f"B{rr}", s_g_n, fml=f'IFERROR(INDEX($B${p_}:$B${u_},{pos}),"")'),
                       cx(f"C{rr}", s_t5_q, fml=f'IFERROR(INDEX($C${p_}:$C${u_},{pos}),"")'), cx(f"D{rr}", s_g_pct, fml=f"IFERROR(E{rr}/E{tot},0)"),
                       cx(f"E{rr}", s_g_val, fml=f"IFERROR(LARGE({EA},{k_ + 1}),0)")], 'ht="18" customHeight="1"'))
rr = r_top + TOP; lin.append(rx(rr, [cx(f"{c_}{rr}", s_branco) for c_ in "ABCDE"], 'ht="14" customHeight="1"'))
lin.append(rx(r_cab, [cx(f"A{r_cab}", s_th["A"], "Descrição"), cx(f"B{r_cab}", s_th["B"], "Unid."), cx(f"C{r_cab}", s_th["C"], "Quantidade"),
                      cx(f"D{r_cab}", s_th["D"], "Preço Unitário"), cx(f"E{r_cab}", s_th["E"], "Preço Total")], 'ht="26" customHeight="1"'))
for j_, (desc, ls) in enumerate(itens_lista):
    rr = p_ + j_; un = ls[0][1]
    refs = "+".join(f"'{NOME_LEV}'!C{l_[0]}" for l_ in ls); pu = PRECO.get(desc)
    lin.append(rx(rr, [cx(f"A{rr}", s_item("A", j_, un), desc), cx(f"B{rr}", s_item("B", j_, un), un), cx(f"C{rr}", s_item("C", j_, un), fml=refs),
                       cx(f"D{rr}", s_item("D", j_, un), num=pu) if pu is not None else cx(f"D{rr}", s_item("D", j_, un)),
                       cx(f"E{rr}", s_item("E", j_, un), fml=f'IF(D{rr}="","",C{rr}*D{rr})')], 'ht="18" customHeight="1"'))
lin.append(rx(tot, [cx(f"A{tot}", s_tot_rot, "TOTAL GERAL"), cx(f"B{tot}", s_tot_rot), cx(f"C{tot}", s_tot_rot), cx(f"D{tot}", s_tot_rot),
                    cx(f"E{tot}", s_tot_val, fml=f"SUM(E{p_}:E{u_})")], 'ht="30" customHeight="1"'))
nota_preco = C.get("nota_precos", "Preços unitários de referência de mercado, somente material (sem mão de obra, frete e instalação).")
lin.append(rx(tot + 1, [cx(f"{c_}{tot + 1}", s_branco) for c_ in "ABCDE"], 'ht="8" customHeight="1"'))
lin.append(rx(tot + 2, [cx(f"A{tot + 2}", s_nota, nota_preco)] + [cx(f"{c_}{tot + 2}", s_nota) for c_ in "BCDE"], 'ht="28" customHeight="1"'))
merges = ["A1:E2", "A4:E4", "B5:C5", "B6:C6", "B7:C7", "A9:E9", f"A{r_top - 2}:E{r_top - 2}", f"A{tot}:D{tot}", f"A{tot + 2}:E{tot + 2}"] + \
         [f"B{r_grp + k_}:C{r_grp + k_}" for k_ in range(len(grupos))] + ["B10:C10"]
x4 = X("xl/worksheets/sheet4.xml")
x4 = troca_sheetdata(x4, lin, merges, f"A1:E{tot + 2}")
x4 = re.sub(r"<cols>.*?</cols>", '<cols><col min="1" max="1" width="60" customWidth="1"/><col min="2" max="2" width="8" customWidth="1"/>'
            '<col min="3" max="3" width="14" customWidth="1"/><col min="4" max="4" width="19" customWidth="1"/><col min="5" max="5" width="21" customWidth="1"/>'
            '<col min="6" max="16384" width="8.88671875" style="56"/></cols>', x4, flags=re.S)
x4 = re.sub(r"<conditionalFormatting.*?</conditionalFormatting>", "", x4, flags=re.S)
x4 = re.sub(r"<extLst>.*?</extLst>", "", x4, flags=re.S)
cf = (f'<conditionalFormatting sqref="D{r_grp}:D{r_grp + len(grupos) - 1}"><cfRule type="dataBar" priority="1"><dataBar><cfvo type="num" val="0"/><cfvo type="num" val="1"/>'
      f'<color rgb="FFB8C4DC"/></dataBar></cfRule></conditionalFormatting>'
      f'<conditionalFormatting sqref="D{r_top}:D{r_top + TOP - 1}"><cfRule type="dataBar" priority="2"><dataBar><cfvo type="num" val="0"/><cfvo type="num" val="1"/>'
      f'<color rgb="FFB8C4DC"/></dataBar></cfRule></conditionalFormatting>')
x4 = x4.replace("<pageMargins", cf + "<pageMargins", 1)
x4 = re.sub(r'<pageSetup ([^/]*?)scale="\d+"', lambda m_: f'<pageSetup {m_.group(1)}scale="68"', x4)
x4 = re.sub(r'<sheetView ([^>]*?)>', lambda m_: '<sheetView ' + m_.group(1).replace('view="pageBreakPreview" ', '') + ' showGridLines="0">' if "showGridLines" not in m_.group(1) else m_.group(0), x4, count=1)
x4 = re.sub(r'<selection [^/]*/>', f'<selection activeCell="A{p_}" sqref="A{p_}"/>', x4)
arq["xl/worksheets/sheet4.xml"] = x4.encode()
arq["xl/styles.xml"] = ST.encode()

# ---------------- LISTA MESTRA · PROJETOS (sheet5)
x5 = X("xl/worksheets/sheet5.xml"); M5 = linhas_modelo(x5)
lin = [M5[1], rx(2, [cx("A2", 190, f"Obra: {C['obra']}  |  Cliente: {C['cliente']}  |  {C['endereco']}  |  Fase: {C['fase']}")] +
                 [cx(f"{L(k_)}2", 191) for k_ in range(2, 10)], 'ht="19.5" customHeight="1"')]
if 3 in M5: lin.append(M5[3])
lin.append(M5[4])
lm = C.get("lista_mestra", [{"pacote": "Implantação", "disciplina": "Hidráulica e Gás", "tipo": C["fase"].capitalize(), "codigo": pr["folha"],
                             "titulo": pr["titulo"], "revisao": pr["revisao"], "arquivo": pr["folha"] + ".pdf"} for pr in C["pranchas"]])
for i, it in enumerate(lm, 1):
    rr = 4 + i; a_, b_ = (74, 75) if i % 2 else (76, 77)
    num = re.search(r'\.(\d{4})\.', it["codigo"])
    vals = [(a_, i), (a_, it["pacote"]), (a_, it["disciplina"]), (a_, it["tipo"]), (a_, it["codigo"].rsplit("-", 1)[0]),
            (a_, num.group(1) if num else ""), (b_, it["titulo"]), (a_, it["revisao"]), (b_, it["arquivo"])]
    lin.append(rx(rr, [cx(f"{L(k_ + 1)}{rr}", st, num=v) if isinstance(v, int) else cx(f"{L(k_ + 1)}{rr}", st, v) for k_, (st, v) in enumerate(vals)]))
fim5 = 4 + len(lm)
x5 = troca_sheetdata(x5, lin, ["A1:I1", "A2:I2"], f"A1:I{fim5}")
x5 = re.sub(r'<autoFilter ref="[^"]*"', f'<autoFilter ref="A4:I{fim5}"', x5)
arq["xl/worksheets/sheet5.xml"] = x5.encode()

# ---------------- CONSIDERAÇÕES · EXCLUSÕES (sheet2)
consid = [
    "Escopo: tudo o que corre no viário (vias, estacionamento, acesso pela portaria e rotatória) ou o cruza, e a ligação do viário até a primeira caixa de cada torre, anexo ou casa, conforme os trechos destacados nas folhas validadas. A pasta \"Mapeamento\" traz cada folha com os trechos levantados e a linha da planilha de cada um.",
    "Disciplinas desta etapa: hidráulica (esgoto, gordura, águas pluviais, água fria, recalque, incêndio e o cruzamento das torneiras de jardim) e gás. Elétrica fora desta etapa.",
    "Para trechos enterrados em PVC, foram consideradas tubulações do tipo série R (NBR 5688), inclusive onde a folha indica PVC branco. Coletor ocre, concreto e PEAD conforme especificação do projeto.",
    "Rótulo sem material: Ø75, Ø100 e Ø150 considerados PVC série R; Ø200 considerado coletor ocre. Acima de Ø200 sem material, o material escrito no mesmo tubo ou, quando todos os rótulos daquele diâmetro na folha indicam um só material, esse material.",
]
for t_, e_ in sorted({(SIS[k[0]]["titulo"], FAM[k[1]]["especificacao"]) for k in metros}): consid.append(f"{t_.capitalize()}: {e_}.")
consid += [
    f"Tubos de PVC e coletor em barras de {PAR['barra_m']} m com {int(PAR['perda'] * 100)}% de perda, por diâmetro e por folha; uma luva a cada {PAR['luva_a_cada_m']} m de tubo. Concreto e PEAD em metros.",
] + ([f"Gás em Sigas Termofusão: tubos em barras de 4 m com {int(PAR['perda'] * 100)}% de perda e uma luva a cada 4 m; cotovelos e tês nos pontos de mudança de direção e de derivação indicados no mapeamento."] if any(k[1] == "sigas_gas" for k in metros) else []) + [
    "Comprimentos em planta, pelo eixo de cada tubo; trechos verticais (descidas e subidas) não incluídos. Nos feixes de recalque e incêndio, cada tubo desenhado foi contado individualmente.",
    "Ligação: do viário até a primeira caixa de cada torre, anexo ou casa; ramais depois dessa caixa e trechos dentro das edificações não entram.",
    "Conexões das redes de PEAD de água e incêndio (compressão em PP, conforme projeto) não quantificadas.",
]
if C.get("fase") == "anteprojeto": consid.append("Levantamento sobre o ANTEPROJETO (folhas R00): quantitativos sujeitos à revisão na emissão do executivo.")
for (s_, mot), m_ in excluido.items(): consid.append(f"Retirado do levantamento ({SIS[s_]['titulo'].lower()}, {m_:.0f} m): {mot}.")
if conferir: consid.append(f"{sum(conferir.values()):.0f} m sem diâmetro ou material seguro ficaram fora da lista, a conferir (marcados em magenta no mapeamento).")
consid += C.get("notas", [])
exclus = ["Caixas de inspeção, poços de visita, bocas de lobo, grelhas, canaletas e reservatórios.",
          "Escavação, reaterro, berço, envelopamento e recomposição de pavimento.",
          C.get("exclusao_jardim", "Jardim junto às fachadas e áreas verdes."),
          "Ramal da torneira de jardim até a torneira (só o cruzamento do viário).",
          "Rede pública, fora do terreno.",
          "Registros, hidrômetros, válvulas, abrigos e reguladores de gás.",
          "Instalações elétricas, telecomunicações e iluminação."]
x2 = X("xl/worksheets/sheet2.xml"); M2 = linhas_modelo(x2)
def lin2(r_, b_, c_, sb, sc, ht):
    return rx(r_, [cx(f"A{r_}", 29), cx(f"B{r_}", sb, num=b_) if isinstance(b_, int) else cx(f"B{r_}", sb, b_), cx(f"C{r_}", sc, c_), cx(f"D{r_}", 29)], f'ht="{ht}" customHeight="1"')
lin = [M2[1], M2[2], M2[3], M2[4]]; r = 5
for i, t_ in enumerate(consid):
    sb, sc = (32, 33) if i == 0 else ((38, 39) if i == len(consid) - 1 else ((34, 35) if i % 2 else (36, 37)))
    lin.append(lin2(r, i + 1, t_, sb, sc, altura(t_))); r += 1
lin.append(rx(r, [cx(f"{c}{r}", 29) for c in "ABCD"], 'ht="19.95" customHeight="1"')); r += 1
lin.append(rx(r, [cx(f"A{r}", 29), cx(f"B{r}", 155, "EXCLUSÕES"), cx(f"C{r}", 155), cx(f"D{r}", 29)], 'ht="34.95" customHeight="1"')); m_exc = r; r += 1
lin.append(rx(r, [cx(f"A{r}", 29), cx(f"B{r}", 156), cx(f"C{r}", 156), cx(f"D{r}", 29)], 'ht="10.8" customHeight="1"')); m_exc2 = r; r += 1
lin.append(rx(r, [cx(f"A{r}", 29), cx(f"B{r}", 30, "Nº"), cx(f"C{r}", 31, "ITEM EXCLUÍDO"), cx(f"D{r}", 29)], 'ht="25.95" customHeight="1"')); r += 1
for i, t_ in enumerate(exclus):
    sb, sc = (32, 40) if i == 0 else ((43, 44) if i == len(exclus) - 1 else ((34, 41) if i % 2 else (36, 42)))
    lin.append(lin2(r, i + 1, t_, sb, sc, 30)); r += 1
lin.append(rx(r, [cx(f"{c}{r}", 29) for c in "ABCD"], 'ht="15" customHeight="1"')); r += 1
lin.append(rx(r, [cx(f"A{r}", 29), cx(f"B{r}", 45, "NOTA"), cx(f"C{r}", 46, "Este levantamento tem como objetivo fornecer os quantitativos de infraestrutura para aquisição de materiais."), cx(f"D{r}", 29)], 'ht="45" customHeight="1"'))
fim2 = r
x2 = troca_sheetdata(x2, lin, ["B3:C3", f"B{m_exc}:C{m_exc}", f"B{m_exc2}:C{m_exc2}"], f"A1:G{fim2}")
arq["xl/worksheets/sheet2.xml"] = x2.encode()

# ---------------- MENU (sheet1): só os textos
x1 = X("xl/worksheets/sheet1.xml")
def troca_cel(x, ref, txt):
    return re.sub(r'<c r="' + ref + r'"( s="\d+")[^>]*?(?:/>|>.*?</c>)', lambda m_: f'<c r="{ref}"{m_.group(1)} t="inlineStr"><is><t xml:space="preserve">{escape(txt)}</t></is></c>', x, count=1, flags=re.S)
for ref, t_ in (("C6", NOME_LEV), ("D6", "Esgoto/Gordura/Pluvial/Água Fria/Recalque/Incêndio/Gás"), ("E6", "PVC série R, ocre, concreto, PEAD" + (", Sigas" if any(k[1] == "sigas_gas" for k in metros) else "")),
               ("B11", NOME_LEV), ("C11", "Quantitativo de tubos e conexões da implantação (viário e ligações até a primeira caixa): PVC série R, coletor ocre, concreto e PEAD de esgoto, gordura, pluvial, água fria, recalque, incêndio, torneiras e gás" + (" (gás em Sigas Termofusão)" if any(k[1] == "sigas_gas" for k in metros) else "") + ", por folha e por escopo."),
               ("C13", "Premissas de projeto com materiais adotados por sistema e itens excluídos do levantamento atual."),
               ("C15", "Lista consolidada com todos os materiais únicos agrupados por descrição, com quantidades totais somadas da planilha de levantamento.")):
    x1 = troca_cel(x1, ref, t_)
arq["xl/worksheets/sheet1.xml"] = x1.encode()

# ---------------- caixas de texto do cabeçalho, nome da aba, impressão, recálculo
for i in range(1, 6):
    n_ = f"xl/drawings/drawing{i}.xml"; d_ = X(n_)
    for a_, b_ in (("Obra S", C["obra"]), (">ConstrutoraC<", f">{C['cliente']}<"), ("Santa Catarina", C["local"]), ("Hidrossanitário", "Hidráulica e Gás · Implantação"), ("16/07/2026", C["data"])):
        d_ = d_.replace(a_, escape(b_) if not a_.startswith(">") else b_)
    arq[n_] = d_.encode()
wbx = X("xl/workbook.xml").replace("LEVANTAMENTO ·  HIDROSSANITÁRIO", NOME_LEV)
wbx = re.sub(r"(<definedName name=\"_xlnm._FilterDatabase\" localSheetId=\"2\"[^>]*>)[^<]*", lambda m_: m_.group(1) + f"'{NOME_LEV}'!$2:${fim3}", wbx)
wbx = re.sub(r"(<definedName name=\"_xlnm._FilterDatabase\" localSheetId=\"4\"[^>]*>)[^<]*", lambda m_: m_.group(1) + f"'LISTA MESTRA · PROJETOS'!$A$4:$I${fim5}", wbx)
for sid, ref in (("1", f"'CONSIDERAÇÕES · EXCLUSÕES'!$A$1:$G${fim2}"), ("2", f"'{NOME_LEV}'!$A$1:${LN}${fim3}"),
                 ("3", f"'LISTA DE MATERIAL · CONSOLIDADA'!$A$1:$E${tot + 2}"), ("4", f"'LISTA MESTRA · PROJETOS'!$A$1:$I${fim5}")):
    wbx = re.sub(r"(<definedName name=\"_xlnm.Print_Area\" localSheetId=\"" + sid + r"\">)[^<]*", lambda m_: m_.group(1) + ref, wbx)
wbx = re.sub(r'<calcPr ([^/]*)/>', lambda m_: f'<calcPr {m_.group(1)} fullCalcOnLoad="1"/>' if "fullCalcOnLoad" not in m_.group(1) else m_.group(0), wbx)
arq["xl/workbook.xml"] = wbx.encode()
arq["docProps/app.xml"] = X("docProps/app.xml").replace("LEVANTAMENTO ·  HIDROSSANITÁRIO", NOME_LEV).encode()
arq.pop("xl/calcChain.xml", None)
arq["xl/_rels/workbook.xml.rels"] = re.sub(r'<Relationship [^>]*calcChain[^>]*/>', "", X("xl/_rels/workbook.xml.rels")).encode()
arq["[Content_Types].xml"] = re.sub(r'<Override [^>]*calcChain[^>]*/>', "", X("[Content_Types].xml")).encode()
# textos do modelo que nenhuma célula usa mais (lista mestra e obra de outro cliente) saem do arquivo: não ficam escondidos
# no sharedStrings.xml de uma planilha que vai para outro cliente
_ss = X("xl/sharedStrings.xml"); _si = re.findall(r"<si>.*?</si>", _ss, re.S); _nova = {}
_abas = [n_ for n_ in arq if n_.startswith("xl/worksheets/sheet")]
def _remap(m_):
    i_ = int(m_.group(2)); _nova.setdefault(i_, len(_nova)); return f"{m_.group(1)}<v>{_nova[i_]}</v>"
for n_ in sorted(_abas):
    arq[n_] = re.sub(r'(<c r="[A-Z]+\d+"[^>]*t="s"[^>]*>)<v>(\d+)</v>', _remap, arq[n_].decode() if isinstance(arq[n_], bytes) else arq[n_]).encode()
_ord = sorted(_nova, key=_nova.get)
arq["xl/sharedStrings.xml"] = (re.sub(r"<sst [^>]*>.*</sst>", lambda m_: re.match(r"<sst [^>]*>", m_.group(0)).group(0).replace(re.search(r'count="\d+"', m_.group(0)).group(0), f'count="{len(_ord)}"').replace(re.search(r'uniqueCount="\d+"', m_.group(0)).group(0), f'uniqueCount="{len(_ord)}"')
                                     + "".join(_si[i_] for i_ in _ord) + "</sst>", _ss, flags=re.S)).encode()
os.makedirs(os.path.dirname(C["saida"]), exist_ok=True)
with zipfile.ZipFile(C["saida"], "w", zipfile.ZIP_DEFLATED) as zo:
    for n_ in z.namelist():
        if n_ in arq: zo.writestr(n_, arq[n_])
print("gravado:", C["saida"])

# ---------------- mapeamento: cada ponto com a linha da planilha
if C.get("mapa"):
    sai = []
    for sit, chave, folha, sis, x_, y_, u_, m_, g, ext in mapa:
        e = {"folha": folha, "sis": sis, "sit": sit, "x": x_, "y": y_, "u": u_, "m": m_, "grupo": g, **ext}
        if sit == "lista":
            s_, f_, dn_ = chave; e.update(linha=linha_item[(s_, f_, dn_)], fam=f_, dn=dn_, desc=FAM[f_]["tubo"]["descricao"].format(dn=dn_))
        else:
            e["motivo"] = chave
        sai.append(e)
    cn_ = [{"folha": fo, "sis": s_, "fam": f_, "tipo": t_, "dn": d_, "x": x_, "y": y_, "linha": linha_item[(s_, f_, d_, t_)],
            "desc": FAM[f_]["conexoes"][t_]["descricao"].format(dn=d_)} for fo, s_, f_, t_, d_, x_, y_ in mapa_conex]
    json.dump({"codigo": C["codigo"], "obra": C["obra"], "aba": NOME_LEV, "pranchas": [{"folha": pr["folha"], "medicao": os.path.join(base, pr["medicao"]),
               "titulo": pr["titulo"]} for pr in C["pranchas"]], "pontos": sai, "conexoes": cn_}, open(os.path.join(base, C["mapa"]), "w"), ensure_ascii=False)
    print("mapa:", os.path.join(base, C["mapa"]))
if a.resumo:
    json.dump({"metros": {"|".join(map(str, k)): round(v, 2) for k, v in metros.items()},
               "conferir": {"|".join(k): round(v, 2) for k, v in conferir.items()},
               "excluido": {"|".join(k): round(v, 2) for k, v in excluido.items()},
               "linhas": {"|".join(map(str, k)): v for k, v in linha_item.items()}}, open(a.resumo, "w"), ensure_ascii=False, indent=1)
