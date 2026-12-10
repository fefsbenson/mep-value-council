"""Caderno de DÚVIDAS do levantamento do viário: tudo o que o motor não fechou com certeza vira uma pergunta ao operador,
com o recorte da prancha, o que está hoje na planilha e opções para marcar. As respostas voltam como JSON e viram regra.

Origem (14/10/2026, operador): "Pode fazer tipo um ambiente isolado e mapear esses trechos e as dúvidas. E de uma forma
que eu consiga te ajudar... Idem para material... A gente não pode ter dúvida." Antes de entregar uma revisão, o que tem
confiança baixa vai para este caderno; nada de "a conferir" escondido na legenda.

Tipos de dúvida (lidos do `mapa` gravado por viario-planilha.py, que traz a origem do Ø e do material de cada ponto):
  R  recuo das torres: trechos de esgoto/gordura/pluvial contados como VIÁRIO a até `--recuo` m da pegada do prédio,
     mais a ligação (tracejada) e o "a conferir" do mesmo prédio. Uma pergunta por prédio.
  N  sem rótulo: trecho NA planilha cujo Ø saiu só da largura desenhada (nenhum rótulo perto nem herdado pelo tubo)
     e o material, da regra do operador. Pergunta: Ø e material estão certos? é tubo?
  F  fora da planilha ("a conferir"): trecho que o motor não soube classificar. Pergunta: entra? com que Ø e material?
  M  manuais: perguntas escritas à mão em YAML (`--manuais`), com folha, caixa (m) e texto.

Saída: PASTA/Dúvidas - <obra>.html + PASTA/imagens/*.jpg. O HTML guarda as respostas no navegador (localStorage) e
exporta um JSON (botão no fim) que volta para cá.

Uso: viario-duvidas.py MAPA.json PASTA [--dados RAIZ] [--min-n 2] [--min-f 0.8] [--recuo 4] [--manuais X.yaml]
"""
import os, sys, json, math, argparse, html, re, base64
from collections import defaultdict
import numpy as np, cv2, yaml, pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from viario import Prancha                    # noqa: E402
from levantar_viario import mascara_predios   # noqa: E402
from mascara import RES                       # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("mapa"); ap.add_argument("saida")
ap.add_argument("--dados", default=".")
ap.add_argument("--min-n", type=float, default=2.0, help="tamanho mínimo (m) de um trecho sem rótulo para virar pergunta")
ap.add_argument("--min-f", type=float, default=0.8, help="tamanho mínimo (m) de um trecho fora da planilha para virar pergunta")
ap.add_argument("--recuo", type=float, default=4.0, help="distância (m) da pegada do prédio que conta como recuo")
ap.add_argument("--min-r", type=float, default=3.0, help="metros mínimos no recuo de um prédio para virar pergunta")
ap.add_argument("--manuais", default="")
a = ap.parse_args()
MP = json.load(open(a.mapa)); SAI = os.path.abspath(a.saida); IMG = os.path.join(SAI, "imagens")
os.makedirs(IMG, exist_ok=True)
os.chdir(a.dados)

DREN = ("ESGOTO", "GORDURA", "PLUVIAL")
SIS = {"ESGOTO": "Esgoto", "GORDURA": "Gordura", "PLUVIAL": "Pluvial", "AGUA_FRIA": "Água fria", "RECALQUE": "Recalque",
       "INCENDIO": "Incêndio", "TORNEIRAS": "Torneiras", "GAS_REDE": "Gás", "GAS_PEX": "Gás PEX"}
CURTO = {"pvc_serie_r": "PVC SR", "ocre": "Ocre", "concreto_simples": "C.S.", "concreto_armado": "C.A.", "pead_agua": "PEAD",
         "pead_incendio": "PEAD inc.", "pead_gas": "PEAD gás"}
br = lambda v: f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
AMARELO, LARANJA, CIANO, AZUL = (1, 0.85, 0), (1, 0.45, 0), (0, 0.85, 0.95), (0.1, 0.3, 1)


def grupos(pts, chave, lig=0.6):
    """Componentes conexos (pontos a até `lig` m, mesma chave)."""
    g = defaultdict(list)
    for i, q in enumerate(pts): g[(int(q["x"] // lig), int(q["y"] // lig))].append(i)
    visto, out = set(), []
    for i in range(len(pts)):
        if i in visto: continue
        fila, comp = [i], []; visto.add(i)
        while fila:
            j = fila.pop(); comp.append(j); q = pts[j]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for k in g.get((int(q["x"] // lig) + dx, int(q["y"] // lig) + dy), []):
                        if k not in visto and chave(pts[k]) == chave(q) and math.hypot(pts[k]["x"] - q["x"], pts[k]["y"] - q["y"]) <= lig:
                            visto.add(k); fila.append(k)
        out.append([pts[j] for j in comp])
    return out


def caixa(pts, mg):
    xs = [q["x"] for q in pts]; ys = [q["y"] for q in pts]
    return [min(xs) - mg, min(ys) - mg, max(xs) + mg, max(ys) + mg]


itens = []
for pr in MP["pranchas"]:
    folha = pr["folha"]; pts = [q for q in MP["pontos"] if q["folha"] == folha]
    if not pts: continue
    me = json.load(open(pr["medicao"])); mot = json.load(open(me["motor"]))
    esc = mot.get("escala", 250); P = Prancha(me["pdf"], esc)
    cfg_uma = os.path.join("cfg_uma", os.path.basename(me["motor"])[:-5] + ".yaml")
    pred_cam = None
    if os.path.exists(cfg_uma):
        C1 = yaml.safe_load(open(cfg_uma)); p1 = next((p for p in C1["pranchas"] if os.path.basename(p["saida"]) == os.path.basename(me["motor"])[:-5]), None)
        pred_cam = p1.get("predios") if p1 else None
    PRED = mascara_predios(P, pred_cam) if pred_cam else None
    # prédios: componentes da pegada com nome (TORRE 05, SALÃO DE FESTAS...) pelo maior texto dentro
    predios = []
    if PRED is not None:
        DIST = cv2.distanceTransform((PRED == 0).astype(np.uint8), cv2.DIST_L2, 5) * RES
        n, lab = cv2.connectedComponents((PRED > 0).astype(np.uint8))
        textos = P.textos()
        for c in range(1, n):
            ys_, xs_ = np.nonzero(lab == c)
            if len(xs_) * RES * RES < 60: continue
            bb = [xs_.min() * RES, ys_.min() * RES, xs_.max() * RES, ys_.max() * RES]
            nome = None
            for t, (x0, y0, x1, y1), _ in textos:
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; i_, j_ = int(cy / RES), int(cx / RES)
                if 0 <= i_ < lab.shape[0] and 0 <= j_ < lab.shape[1] and lab[i_, j_] == c:
                    if re.match(r"^\s*TORRE\s*\d+", t, re.I): nome = t.strip().title(); break
                    if len(t) >= 5 and re.match(r"^[A-ZÀ-Ú ]+$", t.strip()) and (nome is None or len(t) > len(nome)): nome = t.strip().title()
            predios.append({"id": c, "bb": bb, "nome": nome or f"Edificação em ({bb[0]:.0f}; {bb[1]:.0f}) m"})
    def predio_de(q):
        if PRED is None: return None, 99
        i_, j_ = int(q["y"] / RES), int(q["x"] / RES)
        if not (0 <= i_ < DIST.shape[0] and 0 <= j_ < DIST.shape[1]): return None, 99
        d = float(DIST[i_, j_])
        if d > a.recuo + 4: return None, d
        # prédio mais perto: componente do pixel de pegada mais próximo (busca numa janela)
        r = int((d + 1) / RES) + 2
        jan = lab[max(0, i_ - r):i_ + r + 1, max(0, j_ - r):j_ + r + 1]
        ids = jan[jan > 0]
        return (int(np.bincount(ids).argmax()) if len(ids) else None), d

    for q in pts:
        q["_pred"], q["_d"] = predio_de(q) if q["sis"] in DREN else (None, 99)

    # ---- R: recuo, por prédio
    usados = set()
    for pd_ in predios:
        rec = [q for q in pts if q["_pred"] == pd_["id"] and q["sit"] == "lista" and q["grupo"] == "Viário" and q["_d"] <= a.recuo]
        lig = [q for q in pts if q["_pred"] == pd_["id"] and q["sit"] == "lista" and q["grupo"] != "Viário"]
        fora = [q for q in pts if q["_pred"] == pd_["id"] and q["sit"] == "conferir" and q["_d"] <= a.recuo]
        m_rec = sum(q["m"] for q in rec)
        if m_rec < a.min_r: continue
        for q in rec + lig + fora: usados.add(id(q))
        por = defaultdict(float)
        for q in rec: por[f"{SIS[q['sis']]} {CURTO[q['fam']]} Ø{q['dn']}"] += q["m"]
        itens.append({"tipo": "R", "folha": folha, "pr": pr, "bb": pd_["bb"], "dest": {"laranja": rec, "tracejado": lig, "amarelo": fora},
                      "titulo": f"Recuo · {pd_['nome']}", "m": m_rec,
                      "fatos": [f"Laranja (no recuo, a até {br(a.recuo)} m da fachada, hoje somado como VIÁRIO): {br(m_rec)} m — "
                                + ", ".join(f"{k} {br(v)} m" for k, v in sorted(por.items(), key=lambda x: -x[1])),
                                f"Tracejado azul (hoje somado como LIGAÇÃO até a 1ª caixa): {br(sum(q['m'] for q in lig))} m",
                                f"Amarelo (hoje FORA da planilha): {br(sum(q['m'] for q in fora))} m"]})

    # ---- N: na planilha com Ø só pela largura
    cand = [q for q in pts if q["sit"] == "lista" and q["sis"] in DREN and q.get("fonte") == "largura" and id(q) not in usados]
    for g in grupos(cand, lambda q: (q["sis"], q["linha"])):
        m = sum(q["m"] for q in g)
        if m < a.min_n: continue
        q0 = g[0]
        itens.append({"tipo": "N", "folha": folha, "pr": pr, "bb": caixa(g, 0), "dest": {"laranja": g}, "m": m,
                      "titulo": f"Sem rótulo · {SIS[q0['sis']]} · hoje L{q0['linha']} {CURTO[q0['fam']]} Ø{q0['dn']}",
                      "proposta": {"dn": q0["dn"], "fam": q0["fam"], "linha": q0["linha"]},
                      "fatos": [f"Laranja: {br(m)} m na planilha como L{q0['linha']} · {q0['desc']} ({'viário' if q0['grupo'] == 'Viário' else 'ligação'}).",
                                f"Não há rótulo de Ø perto deste trecho nem no mesmo tubo: o Ø{q0['dn']} saiu da largura desenhada; o material, da sua regra ({q0.get('origem', '')})."]})

    # ---- F: fora da planilha
    cand = [q for q in pts if q["sit"] == "conferir" and id(q) not in usados]
    for g in grupos(cand, lambda q: q["sis"], 1.5):
        m = sum(q["m"] for q in g)
        if m < a.min_f: continue
        mot_ = defaultdict(float)
        for q in g: mot_[q["motivo"]] += q["m"]
        dl = sorted({q.get("rot", "") for q in g if q.get("rot")})
        itens.append({"tipo": "F", "folha": folha, "pr": pr, "bb": caixa(g, 0), "dest": {"amarelo": g}, "m": m,
                      "titulo": f"Fora da planilha · {SIS.get(g[0]['sis'], g[0]['sis'])}",
                      "fatos": [f"Amarelo: {br(m)} m que hoje NÃO estão na planilha.",
                                "Por que ficou fora: " + "; ".join(f"{k} ({br(v)} m)" for k, v in sorted(mot_.items(), key=lambda x: -x[1]))]
                               + ([f"Rótulo mais próximo lido: {', '.join(dl[:3])}"] if dl else [])})

# ---- M: manuais
if a.manuais and os.path.exists(a.manuais):
    for x in yaml.safe_load(open(a.manuais)) or []:
        pr = next(p for p in MP["pranchas"] if p["folha"] == x["folha"])
        itens.append({"tipo": "M", "folha": x["folha"], "pr": pr, "bb": x["caixa"], "dest": {}, "m": x.get("m", 0),
                      "titulo": x["titulo"], "fatos": x.get("fatos", []), "opcoes": x.get("opcoes")})

# ---- recortes
ORDEM = {"R": 0, "M": 1, "F": 2, "N": 3}
itens.sort(key=lambda it: (ORDEM[it["tipo"]], -it["m"]))
cont = defaultdict(int)
docs = {}
for it in itens:
    cont[it["tipo"]] += 1; it["id"] = f"{it['tipo']}{cont[it['tipo']]:02d}"
    pr = it["pr"]; me = json.load(open(pr["medicao"]))
    esc = json.load(open(me["motor"])).get("escala", 250); k = esc * 0.0254 / 72
    doc = pymupdf.open(me["pdf"]); pg = doc[0]; inv = ~pg.rotation_matrix
    P_ = lambda x, y: pymupdf.Point(x / k, y / k) * inv
    sh = pg.new_shape()
    # contexto: o que já está na planilha em volta (ciano fino), para ver a continuidade
    x0, y0, x1, y1 = it["bb"]; lado = max(x1 - x0, y1 - y0, 14); mg = max(6, lado * 0.25)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; h = lado / 2 + mg
    caixa_ = (cx - h, cy - h * 0.72, cx + h, cy + h * 0.72) if True else None
    dest_ids = {id(q) for v in it["dest"].values() for q in v}
    for q in MP["pontos"]:
        if q["folha"] != it["folha"] or id(q) in dest_ids or q["sit"] != "lista": continue
        if not (caixa_[0] - 2 < q["x"] < caixa_[2] + 2 and caixa_[1] - 2 < q["y"] < caixa_[3] + 2): continue
        ux, uy = q["u"]; hh = q["m"] / 2
        sh.draw_line(P_(q["x"] - ux * hh, q["y"] - uy * hh), P_(q["x"] + ux * hh, q["y"] + uy * hh)); sh.finish(color=CIANO, width=0.6, stroke_opacity=0.9)
    for cor_, chave_, w_, tr_ in ((LARANJA, "laranja", 2.6, None), (AZUL, "tracejado", 2.0, "[2 1.5] 0"), (AMARELO, "amarelo", 2.6, None)):
        for q in it["dest"].get(chave_, []):
            ux, uy = q["u"]; hh = q["m"] / 2 + 0.02
            sh.draw_line(P_(q["x"] - ux * hh, q["y"] - uy * hh), P_(q["x"] + ux * hh, q["y"] + uy * hh)); sh.finish(color=cor_, width=w_, dashes=tr_, stroke_opacity=0.7)
    sh.commit()
    r = pymupdf.Rect(caixa_[0] / k, caixa_[1] / k, caixa_[2] / k, caixa_[3] / k)
    dpi = max(90, min(600, int(1400 / (r.width / 72))))
    pix = pg.get_pixmap(clip=r, dpi=dpi)
    nome = f"{it['id']}.jpg"; pix.save(os.path.join(IMG, nome), jpg_quality=82)
    it["img"] = nome
    it["onde"] = f"Folha {it['folha']} · região x {caixa_[0]:.0f}–{caixa_[2]:.0f} m, y {caixa_[1]:.0f}–{caixa_[3]:.0f} m"

# ---- HTML
DN = [25, 32, 40, 50, 63, 75, 100, 150, 200, 250, 300, 400, 500, 600, 800, 1000]
MAT = ["PVC série R", "Ocre (coletor)", "Concreto simples (C.S.)", "Concreto armado (C.A.)", "PEAD", "Outro (nota)"]
OPC = {
    "R": [("recuo", "Os trechos LARANJA (recuo) …", ["Entram como viário (fica como está)", "Só entra o trecho que vem da rua até a 1ª caixa; do lado do prédio, não", "Entram como ligação (até a 1ª caixa)", "Não entram: são da torre", "Parte entra: explico na nota"]),
          ("ligacao", "Os TRACEJADOS azuis (ligação até a 1ª caixa) …", ["Estão certos", "Estão errados: explico na nota", "Não há tracejado aqui"]),
          ("fora", "Os AMARELOS (fora da planilha) …", ["Não entram (fica como está)", "Entram: explico na nota", "Não há amarelo aqui"])],
    "N": [("ok", "O trecho LARANJA …", ["Está certo (Ø e material)", "Ø ou material errado: marco abaixo", "Não é tubo / não entra"])],
    "F": [("ok", "O trecho AMARELO …", ["Não entra (fica fora)", "Entra: marco Ø e material abaixo", "Entra, mas não sei o Ø: explico na nota"])],
    "M": [("ok", "Resposta", ["Sim", "Não", "Explico na nota"])],
}
cards = []
for it in itens:
    opcs = OPC[it["tipo"]] if not it.get("opcoes") else [("ok", "Resposta", it["opcoes"])]
    perg = []
    for chave, rot, ops in opcs:
        perg.append(f'<div class="q"><div class="ql">{html.escape(rot)}</div>' + "".join(
            f'<label><input type="radio" name="{it["id"]}_{chave}" value="{html.escape(o)}"> {html.escape(o)}</label>' for o in ops) + "</div>")
    if it["tipo"] in ("N", "F"):
        perg.append('<div class="q sel">Ø correto: <select name="%s_dn"><option value="">—</option>%s</select> &nbsp; Material: <select name="%s_mat"><option value="">—</option>%s</select>'
                    % (it["id"], "".join(f"<option>{d}</option>" for d in DN), it["id"], "".join(f"<option>{html.escape(m)}</option>" for m in MAT))
                    + ('&nbsp; Trecho: <select name="%s_cls"><option value="">—</option><option>viário</option><option>ligação (até a 1ª caixa)</option></select>' % it["id"] if it["tipo"] == "F" else "") + "</div>")
    cards.append(f'''<section class="card" id="{it["id"]}" data-tipo="{it["tipo"]}" data-folha="{html.escape(it["folha"])}" data-bb="{",".join(f"{v:.1f}" for v in it["bb"])}">
<h2><span class="tag t{it["tipo"]}">{it["id"]}</span> {html.escape(it["titulo"])} <span class="m">{br(it["m"])} m</span></h2>
<div class="corpo"><a href="imagens/{it["img"]}" target="_blank"><img src="imagens/{it["img"]}" loading="lazy"></a>
<div class="lado"><ul>{"".join(f"<li>{html.escape(f)}</li>" for f in it["fatos"])}</ul><p class="onde">{html.escape(it["onde"])}</p>
{"".join(perg)}<div class="q"><div class="ql">Por quê / regra (vale para os outros casos iguais?)</div><textarea name="{it["id"]}_nota" rows="3"></textarea></div></div></div></section>''')

resumo = defaultdict(lambda: [0, 0.0])
for it in itens: resumo[it["tipo"]][0] += 1; resumo[it["tipo"]][1] += it["m"]
NOMES = {"R": "Recuo das torres (viário × ligação × torre)", "M": "Perguntas pontuais", "F": "Trechos fora da planilha: entram?", "N": "Trechos sem rótulo: Ø e material"}
chave_ls = re.sub(r"\W+", "-", MP["codigo"] + "-duvidas")
pag = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Dúvidas · {html.escape(MP["obra"])}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f3f4f6;color:#1f2937}}
header{{position:sticky;top:0;background:#1e3a5f;color:#fff;padding:10px 18px;z-index:9;display:flex;gap:18px;align-items:center}}
header b{{font-size:17px}} #prog{{margin-left:auto;font-size:14px}}
.intro{{max-width:1300px;margin:14px auto;padding:0 18px;font-size:14px;line-height:1.5}}
.leg span{{display:inline-block;width:26px;height:6px;margin:0 4px 2px 10px;vertical-align:middle}}
.card{{max-width:1300px;margin:14px auto;background:#fff;border-radius:8px;box-shadow:0 1px 3px #0002;padding:10px 16px}}
.card.ok{{border-left:6px solid #16a34a}} h2{{font-size:16px;margin:4px 0 8px}} .m{{color:#6b7280;font-weight:normal;font-size:14px}}
.tag{{color:#fff;border-radius:4px;padding:1px 7px;font-size:13px}} .tR{{background:#b45309}} .tN{{background:#2563eb}} .tF{{background:#a16207}} .tM{{background:#7c3aed}}
.corpo{{display:flex;gap:16px;align-items:flex-start}} .corpo img{{width:760px;max-width:60vw;border:1px solid #ddd}}
.lado{{flex:1;font-size:14px}} .lado ul{{padding-left:18px;margin:0 0 6px}} .onde{{color:#6b7280;font-size:12px}}
.q{{margin:8px 0}} .ql{{font-weight:600;margin-bottom:3px}} .q label{{display:block;cursor:pointer;padding:2px 0}}
textarea{{width:100%;box-sizing:border-box}} .sel select{{margin:2px 0}}
footer{{max-width:1300px;margin:20px auto 60px;padding:0 18px}} button{{font-size:15px;padding:8px 16px;margin-right:10px;cursor:pointer}}
</style></head><body>
<header><b>Dúvidas do levantamento · {html.escape(MP["obra"])} · {html.escape(MP["codigo"])}</b><span id="prog"></span></header>
<div class="intro"><p>Cada cartão é um ponto onde o levantamento não está fechado com certeza. A imagem é o recorte da prancha
(clique para abrir grande). Cores: <span style="background:rgb(255,115,0)"></span>laranja = trecho da pergunta, hoje NA planilha;
<span style="background:rgb(255,217,0)"></span>amarelo = trecho da pergunta, hoje FORA da planilha;
<span style="background:rgb(26,77,255)"></span>tracejado azul = ligação até a 1ª caixa; <span style="background:rgb(0,217,242)"></span>ciano fino = o resto que já está na planilha.</p>
<p>Marque a opção e, quando der, escreva o porquê: a resposta vira regra e vale para os casos iguais (desta e das próximas obras).
As respostas ficam salvas neste navegador; no fim, clique em <b>Exportar respostas</b> e me mande o arquivo (ou cole o texto).</p>
<p>{" · ".join(f"<b>{NOMES[t]}</b>: {resumo[t][0]} pergunta(s), {br(resumo[t][1])} m" for t in ("R", "M", "F", "N") if resumo[t][0])}</p></div>
{"".join(cards)}
<footer><button onclick="exportar()">Exportar respostas</button><button onclick="copiar()">Copiar como texto</button>
<button onclick="if(confirm('Apagar todas as respostas deste navegador?')){{localStorage.removeItem(K);location.reload()}}">Limpar</button></footer>
<script>
const K="{chave_ls}";
let R=JSON.parse(localStorage.getItem(K)||"{{}}");
function salvar(){{localStorage.setItem(K,JSON.stringify(R));prog()}}
function prog(){{let c=document.querySelectorAll(".card"),f=0;c.forEach(s=>{{let ok=[...s.querySelectorAll("input[type=radio]")].some(i=>i.checked);s.classList.toggle("ok",ok);if(ok)f++}});
document.getElementById("prog").textContent=f+" de "+c.length+" respondidas"}}
document.querySelectorAll("input,select,textarea").forEach(e=>{{
 if(e.type=="radio"){{if(R[e.name]==e.value)e.checked=true}} else if(R[e.name]!==undefined)e.value=R[e.name];
 e.addEventListener(e.tagName=="TEXTAREA"?"input":"change",()=>{{R[e.name]=e.value;salvar()}})}});
function coletar(){{let out=[];document.querySelectorAll(".card").forEach(s=>{{let r={{id:s.id,tipo:s.dataset.tipo,folha:s.dataset.folha,caixa_m:s.dataset.bb,titulo:s.querySelector("h2").innerText}};
 s.querySelectorAll("input,select,textarea").forEach(e=>{{let k=e.name.split("_").slice(1).join("_");if(e.type=="radio"){{if(e.checked)r[k]=e.value}}else if(e.value)r[k]=e.value}});out.push(r)}});return out}}
function exportar(){{let b=new Blob([JSON.stringify({{obra:"{html.escape(MP["obra"])}",codigo:"{MP["codigo"]}",respostas:coletar()}},null,1)],{{type:"application/json"}});
 let a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="Respostas - Dúvidas - {html.escape(MP["obra"])}.json";a.click()}}
function copiar(){{let t=coletar().filter(r=>Object.keys(r).length>5).map(r=>r.id+" "+r.titulo+"\\n  "+Object.entries(r).filter(([k])=>!["id","tipo","folha","caixa_m","titulo"].includes(k)).map(([k,v])=>k+": "+v).join("\\n  ")).join("\\n");
 navigator.clipboard.writeText(t).then(()=>alert("Copiado: "+t.split("\\n").length+" linhas"))}}
prog();
</script></body></html>'''
arq = os.path.join(SAI, f"Dúvidas - {MP['obra']}.html")
open(arq, "w").write(pag)
print("gravado:", arq)
for t in ("R", "M", "F", "N"):
    if resumo[t][0]: print(f"  {NOMES[t]}: {resumo[t][0]} pergunta(s), {resumo[t][1]:.1f} m")
