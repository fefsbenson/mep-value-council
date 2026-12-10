# -*- coding: utf-8 -*-
"""
relatorio-html-antiorfao-reforcado.py — FLUXO A: HTML semântico → PDF (mvc-relatorio-tecnico).

Uso (a partir da raiz do pacote):
    python .claude/skills/mvc-relatorio-tecnico/TEMPLATES/relatorio-html-antiorfao-reforcado.py \
        entrada.html saida.pdf [meta.yaml]

A identidade (cores, fontes, logo, empresa, contato, responsável técnico) vem da marca do
pacote (scripts/marca.py: marca/marca.yaml ou MVC_MARCA). Os dados do documento (código,
capa, assinaturas) vêm do META abaixo, sobrescrito pelo meta.yaml (3º argumento ou env
RTP_META), sem editar este arquivo. O PDF sai com numeração em duas passagens.

Contrato de HTML (classes/atributos esperados) — ver REFERENCE/componentes.md:
  <div class="section-header">1. Objetivo</div>
  <div class="section-header-secondary">2.1 Entrada</div>
  <div class="section-header-tertiary">Análise ...</div>
  <div class="key-question">pergunta central</div>
  <div class="info-box|success-box|error-box|attention-box|ev-box">texto</div>
  <div class="calc-block" data-title="...">linha\nlinha\n» conclusão</div>
  <div class="index"><div data-num="1">Objetivo</div>...</div>
  <table><thead><tr><th>..</th></tr></thead><tbody><tr><td>..</td></tr></tbody></table>
  <div class="phase-timeline"><div class="phase" data-num data-title data-desc></div></div>
  <div class="scenario-grid"><div class="scenario" data-label data-titulo
       data-big-label data-big-num><ul><li class="plus|x|excl">texto</li></ul></div></div>
  <div class="capacity-bar" data-titulo><span data-frac="0.49" data-cor="navy">label</span></div>
  <div class="dashboard"><div class="dash" data-letra data-cor data-caption></div></div>
  <div class="gargalo-card" data-titulo data-badge><p data-label="Fato">valor</p></div>
  <div class="metric-cards"><div data-label data-value data-accent="navy|sky"></div>...</div>
  <div class="photo" data-src="foto.jpg" data-caption="legenda" [data-maxw="110"]></div>
  <div class="photo-grid" data-cols="2"><div class="ph" data-src="a.jpg"
       data-caption="A"></div><div class="ph" data-src="b.jpg" data-caption="B"></div></div>
  <ul>/<ol> com <li> -> bullets/numeros (negrito preservado via inline())
  <div class="page-break"></div>

Fotos: data-src e relativo a _PHOTO_DIR (env RTP_PHOTOS; default subpasta "fotos"
ao lado deste gerador). Pre-reduzir imagens a <=900px/JPG q82 e aplicar
ImageOps.exif_transpose (display de instrumento vem girado). photo = foto unica
centralizada com legenda; photo-grid = grade de N colunas (2 no padrao).
"""
import sys, os, re, json, tempfile
from bs4 import BeautifulSoup
from reportlab.pdfgen import canvas
import helpers as hp
from helpers import (W, H, OFF, NAVY, SKY, OK_COL, NOK_COL, WARN_COL, EV_COL, TOP_Y)
from helpers import TEAL

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ META (adaptar por relatório)
_R = hp.M.get("responsavel") or {}
_CARGO = " — ".join(x for x in (_R.get("cargo"), _R.get("registro")) if x)
META = {
    "code": "DOC-AAAAMM-001",
    "subtitle_running": "Relatório Técnico",
    "out_name": "Relatorio_Tecnico",
    "cover": {
        "badges": ["RELATÓRIO TÉCNICO", "ESTUDO DE VIABILIDADE"],
        "title": ["Título do relatório", "em até duas linhas"],
        "subtitle": "Subtítulo do relatório: o que foi avaliado e com que finalidade",
        "empreendimento": "Condomínio B — Cidade/UF",
        "emp_lines": ["Endereço do empreendimento — Cidade/UF",
                      "Unidades | Torres | Subsolos | Vagas",
                      "Concessionária | Transformador"],
        "kv": [("RELATÓRIO", "DOC-AAAAMM-001"), ("EMISSÃO", "DD/MM/AAAA"),
               ("REVISÃO", "R00"), ("ELABORADO POR", _R.get("nome", ""))],
        "sobre": ("Parágrafo curto que diz o que este relatório avalia, com base em quê "
                  "e o que ele entrega ao leitor."),
    },
    "signatures": [
        {"papel": "Elaborado por", "nome": _R.get("nome", ""), "cargo": _CARGO},
    ],
    "sig_footer": ["Relatório Técnico", "Condomínio B — Cidade/UF", "DD de mês de AAAA"],
    "logo_src": hp.M["logo"].get("sobre_escuro") or "",   # versão clara do logo, para fundo escuro
    "logo_parceiro_src": "",                                # logo de parceria (opcional)
}

def carregar_meta(caminho):
    """Sobrescreve o META com um arquivo .yaml/.json (chaves de primeiro nível; 'cover' é mesclado)."""
    txt = open(caminho, encoding="utf-8").read()
    if caminho.lower().endswith(".json"):
        d = json.loads(txt)
    else:
        import yaml
        d = yaml.safe_load(txt) or {}
    for k, v in d.items():
        if k == "cover" and isinstance(v, dict):
            META["cover"].update(v)
        else:
            META[k] = v
    META["cover"]["kv"] = [tuple(x) for x in META["cover"].get("kv", [])]

_COR = {"navy": NAVY, "sky": SKY, "teal": TEAL, "ok": OK_COL, "nok": NOK_COL,
        "warn": WARN_COL, "ev": EV_COL}

# diretorio das fotos (o atributo data-src de <photo>/<ph> e relativo a ele).
# Sobrescrever com a env RTP_PHOTOS; default: subpasta "fotos" ao lado do HTML/gerador.
_PHOTO_DIR = os.environ.get("RTP_PHOTOS",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos"))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ LOGOS
_WORK = os.environ.get("RTP_WORK", tempfile.gettempdir())
def setup_logos():
    tk = rm = None; rtk = rrm = None
    src_tk = META.get("logo_src") or ""
    if src_tk and os.path.exists(src_tk):
        tk, rtk = hp.prepare_logo(src_tk, os.path.join(_WORK, "_logo_tk.png"))
    src_rm = META.get("logo_parceiro_src") or ""
    if src_rm and os.path.exists(src_rm):
        rm, rrm = hp.prepare_logo(src_rm, os.path.join(_WORK, "_logo_rm.png"))
    return tk, rtk, rm, rrm

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ HELPERS DE PARSE
def _clean(el):
    """Texto de celula, preservando <br/> como quebra de linha.

    O Paragraph do ReportLab entende <br/>; colapsar tudo num espaco emendaria
    conteudos que o autor quis em linhas distintas (ex.: razao social + CNPJ).
    """
    raw = el.decode_contents() if hasattr(el, "decode_contents") else str(el)
    if re.search(r'<br\s*/?>', raw, re.I):
        partes = [hp.sanitize_glyphs(
                      re.sub(r'\s+', ' ',
                             BeautifulSoup(p, 'html.parser').get_text(" ", strip=True)).strip())
                  for p in re.split(r'<br\s*/?>', raw, flags=re.I)]
        return "<br/>".join(hp.esc_cell(p) for p in partes if p)
    return hp.sanitize_glyphs(re.sub(r'\s+', ' ', el.get_text(" ", strip=True)).strip())

def _lines(el):
    raw = el.decode_contents()
    raw = re.sub(r'<br\s*/?>', '\n', raw)
    txt = BeautifulSoup(raw, 'html.parser').get_text('\n')
    return [l.strip() for l in txt.split('\n') if l.strip()]

def inline(el):
    """Texto inline preservando NEGRITO/ITALICO (<strong>/<b>, <em>/<i>).
    Usar no lugar de _clean para paragrafos e boxes -- _clean apaga a enfase."""
    raw = re.sub(r'<br\s*/?>', ' ', el.decode_contents())
    sp = BeautifulSoup(raw, 'html.parser')
    for tag in sp.find_all(True):
        if tag.name in ('strong', 'b'): tag.name = 'b'
        elif tag.name in ('em', 'i'):   tag.name = 'i'
        else:                            tag.unwrap()
    return hp.sanitize_glyphs(re.sub(r'\s+', ' ', str(sp)).strip())

def calc_lines(el):
    """Linhas de calc-block preservando indentacao (espacos iniciais -> nbsp,
    pois Paragraph colapsa espaco a esquerda). Mantem arvores ASCII legiveis."""
    out = []
    for ln in el.get_text().split('\n'):
        if not ln.strip():
            continue
        lead = len(ln) - len(ln.lstrip(' '))
        out.append(hp.sanitize_glyphs('\u00a0' * lead + ln.strip()))
    return out

# look-ahead anti-orfao de titulo: header reserva espaco do titulo + inicio do corpo
from reportlab.lib.units import mm as _MM
HDR_NEED = {"section-header": 12*_MM, "section-header-secondary": 11*_MM,
            "section-header-tertiary": 9*_MM, "section-header-quaternary": 8*_MM}
_STATUS_HDRS = {"situação", "situacao", "status", "conformidade", "viabilidade", "resultado"}

def _re_card_data(el):
    """re-card: <div class="re-card" data-codigo data-disciplina data-titulo data-badge
    data-valor data-faixa><p data-label="...">…</p><ul class="att"><li>…</li></ul>
    <p class="avancar">…</p></div>"""
    d = {k: hp.sanitize_glyphs(el.get("data-" + k, "")) for k in
         ("codigo", "disciplina", "titulo", "badge", "valor", "faixa")}
    d["badge"] = el.get("data-badge", "")
    d["titulo"] = hp.esc_cell(d["titulo"])
    d["fields"] = [(p.get("data-label", ""), inline(p)) for p in el.find_all("p", recursive=False)
                   if p.get("data-label")]
    att = el.find("ul", class_="att")
    d["atencao"] = [inline(li) for li in att.find_all("li")] if att else []
    av = el.find("p", class_="avancar")
    d["avancar"] = inline(av) if av else ""
    # rótulos opcionais dos blocos de rodapé (padrão: PONTOS DE ATENÇÃO / PARA AVANÇAR) — 2026-10-15
    d["rot_atencao"] = el.get("data-rotulo-atencao", "").upper()
    d["rot_avancar"] = el.get("data-rotulo-avancar", "").upper()
    d["rot_valor"] = el.get("data-rotulo-valor", "").upper()   # rótulo do bloco à direita (padrão: ESTIMATIVA · MATERIAL) — 2026-10-31
    return d

def estimate_height(el):
    """Altura TOTAL do bloco (atomico) ou do INICIO renderizavel (bloco que quebra
    por linha). Usado no keep-with-next: e a altura de corpo que precisa acompanhar
    o titulo na mesma pagina para ele nao ficar orfao."""
    if el is None: return 0
    cls = (el.get("class") or [""])[0]; nm = el.name
    # --- blocos ATOMICOS (nunca quebram): reservar altura CHEIA ---
    if cls in ("info-box", "success-box", "error-box", "attention-box", "ev-box"):
        p = hp.para(inline(el), 8.5, hp.G600); _, ph = p.wrap(hp.CW - 21*_MM, 999); return ph + 8*_MM
    if cls == "metric-cards": return 22*_MM
    if cls == "re-card": return hp.re_card_height(_re_card_data(el))
    if cls == "calc-block":   return 14*_MM + len(calc_lines(el)) * 5*_MM
    if cls == "phase-timeline": return 30*_MM
    if cls == "photo":
        src = os.path.join(_PHOTO_DIR, el.get("data-src", ""))
        cap = el.get("data-caption", "")
        mw = el.get("data-maxw")
        iw = (float(mw)*_MM if mw else (108*_MM if hp._img_ratio(src) >= 1 else 66*_MM))
        iw = min(iw, hp.CW - 16*_MM)
        return hp.photo_block_height(src, cap, iw, hp.CW - 12*_MM)
    if cls == "photo-grid":
        return 95*_MM   # uma linha de grade 2-col (reserva conservadora)
    if cls == "protection-flow":
        n = len(el.select(".flow-step")); return n * 16*_MM + (n-1) * 6*_MM
    if cls == "key-question":
        p = hp.para(_clean(el), 11, hp.WHITE); _, ph = p.wrap(hp.CW - 20*_MM, 999); return ph + 12*_MM
    # --- blocos que QUEBRAM por linha: reservar cabecalho + as 2 primeiras linhas ---
    if nm == "table":
        # mesma reserva que render_table fara (tabela curta = inteira), senao o
        # titulo cabe no pe da pagina e a tabela salta sozinha (orfao).
        headers = [_clean(th) for th in el.select("thead th")] or \
                  [_clean(th) for th in el.select("tr")[0].find_all(["th", "td"])]
        body = el.select("tbody tr") or el.select("tr")[1:]
        rows = [[_clean(td) for td in tr.find_all(["td", "th"])] for tr in body]
        w = el.get("data-widths")
        widths = [float(x) for x in w.split(",")] if w else None
        return hp.table_reserve(headers, rows, widths)
    if nm in ("ul", "ol"):
        lis = el.find_all("li", recursive=False)
        if lis:
            acc = 0.0
            for li in lis[:3]:                        # ate 3 primeiros itens completos
                p = hp.para(inline(li), 9, hp.G600); _, ph = p.wrap(hp.CW - 9*_MM, 999)
                acc += ph + 2.6*_MM
            return min(acc, 40*_MM)                    # teto p/ nao forcar pagina vazia
        return 10*_MM
    if nm in ("p", "div"):
        p = hp.para(inline(el), 9, hp.G600); _, ph = p.wrap(hp.CW, 999)
        # reservar as ~3 primeiras linhas do paragrafo junto ao titulo
        return min(ph, 16*_MM)
    return 10*_MM

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ DISPATCH
def render_element(c, y, el, ps):
    cls = el.get("class", [])
    cls = cls[0] if cls else (el.name or "")

    if cls == "section-header":
        return hp.render_sec_header(c, y, _clean(el), ps)
    if cls == "section-header-secondary":
        return hp.render_sub_header(c, y, _clean(el), ps)
    if cls == "section-header-tertiary":
        return hp.render_tertiary_header(c, y, _clean(el), ps)
    if cls == "section-header-quaternary":
        return hp.render_quaternary_header(c, y, _clean(el), ps)
    if cls == "key-question":
        return hp.render_key_question(c, y, _clean(el), ps)
    if cls == "re-card":
        return hp.render_re_card(c, y, _re_card_data(el), ps)
    if cls in ("info-box", "success-box", "error-box", "attention-box", "ev-box"):
        kind = cls.replace("-box", "")
        return hp.render_box(c, y, kind, inline(el), ps)
    if cls == "metric-cards":
        cards = [(hp.sanitize_glyphs(d.get("data-label", "")),
                  hp.sanitize_glyphs(d.get("data-value", "")),
                  d.get("data-accent", "navy")) for d in el.find_all("div")]
        return hp.render_metric_cards(c, y, cards, ps)
    if cls == "calc-block":
        return hp.render_calc_block(c, y, hp.sanitize_glyphs(el.get("data-title", "")), calc_lines(el), ps)
    if cls == "index":
        items = [(d.get("data-num", str(i+1)), _clean(d))
                 for i, d in enumerate(el.find_all("div"))]
        return hp.render_index(c, y, items, ps)
    if cls == "phase-timeline":
        phases = [{"num": p.get("data-num"), "titulo": p.get("data-title", ""),
                   "desc": p.get("data-desc", "")} for p in el.select(".phase")]
        return hp.render_phase_timeline(c, y, phases, ps)
    if cls == "protection-flow":
        steps = [{"titulo": s.get("data-titulo", ""), "desc": s.get("data-desc", "")}
                 for s in el.select(".flow-step")]
        return hp.render_protection_flow(c, y, steps, ps)
    if cls == "photo":
        src = os.path.join(_PHOTO_DIR, el.get("data-src", ""))
        cap = hp.sanitize_glyphs(el.get("data-caption", ""))
        mw = el.get("data-maxw")
        return hp.render_photo(c, y, src, cap, ps,
                               max_w=(float(mw)*_MM if mw else None))
    if cls == "photo-grid":
        items = [{"path": os.path.join(_PHOTO_DIR, ph.get("data-src", "")),
                  "caption": hp.sanitize_glyphs(ph.get("data-caption", ""))}
                 for ph in el.select(".ph")]
        cols = int(el.get("data-cols", "2"))
        return hp.render_photo_grid(c, y, items, ps, cols=cols)
    if cls == "scenario-grid":
        cards = []
        for s in el.select(".scenario"):
            bullets = []
            for li in s.find_all("li"):
                lc = (li.get("class") or ["plus"])[0]
                tipo = {"plus": "+", "x": "x", "excl": "!"}.get(lc, "+")
                bullets.append((tipo, _clean(li)))
            cards.append({"label": s.get("data-label", ""), "titulo": s.get("data-titulo", ""),
                          "big_label": s.get("data-big-label", ""),
                          "big_num": s.get("data-big-num", ""), "bullets": bullets})
        return hp.render_scenario_grid(c, y, cards, ps)
    if cls == "capacity-bar":
        segs = [(_clean(sp), float(sp.get("data-frac", 0)), _COR.get(sp.get("data-cor", "navy"), NAVY))
                for sp in el.find_all("span")]
        return hp.render_capacity_bars(c, y, [{"titulo": el.get("data-titulo", ""), "segments": segs}], ps)
    if cls == "dashboard":
        cards = [{"letra": d.get("data-letra", ""), "cor": _COR.get(d.get("data-cor", "navy"), NAVY),
                  "caption": d.get("data-caption", "")} for d in el.select(".dash")]
        return hp.render_dashboard(c, y, cards, ps)
    if cls == "gargalo-card":
        fields = [(p.get("data-label", ""), _clean(p)) for p in el.find_all("p")]
        return hp.render_gargalo_card(c, y, el.get("data-titulo", ""), el.get("data-badge", ""), fields, ps)
    if cls == "page-break" or el.name == "hr":
        hp.footer(c, ps, ps.pg, ps.total); c.showPage(); ps.pg += 1
        hp.bg(c, 0, 0, W, H, OFF); hp.page_header(c, ps); return TOP_Y
    if el.name == "table":
        headers = [_clean(th) for th in el.select("thead th")] or \
                  [_clean(th) for th in el.select("tr")[0].find_all(["th", "td"])]
        body = el.select("tbody tr") or el.select("tr")[1:]
        rows = [[_clean(td) for td in tr.find_all(["td", "th"])] for tr in body]
        color_last = bool(headers) and headers[-1].strip().lower() in _STATUS_HDRS
        # data-widths="0.50,0.28,0.22" permite controlar a proporcao das colunas
        w = el.get("data-widths")
        widths = [float(x) for x in w.split(",")] if w else None
        # data-colcolors="4:sky,5:navy" pinta colunas inteiras (cabecalho + valores)
        cc = el.get("data-colcolors")
        col_colors = None
        if cc:
            col_colors = {}
            for par in cc.split(","):
                idx, nome = par.split(":")
                col_colors[int(idx)] = _COR.get(nome.strip(), hp.NAVY)
        return hp.render_table(c, y, headers, rows, ps, widths=widths,
                               color_last=color_last, col_colors=col_colors)
    if el.name in ("ul", "ol"):
        items = [inline(li) for li in el.find_all("li", recursive=False)]
        return hp.render_list(c, y, items, ps, ordered=(el.name == "ol"))
    if el.name in ("p", "div") and _clean(el):
        size = 9.5 if cls == "lead" else 9
        col = hp.colors.HexColor('#334155') if cls == "lead" else hp.G600
        p = hp.para(inline(el), size, col)
        _, ph = p.wrap(hp.CW, 999); y = hp.chk(c, y, ph + hp.GAP, ps)
        p.drawOn(c, hp.ML, y - ph); return y - ph - hp.GAP
    return y

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ BUILD
def build(html_path, out_path, total=None):
    soup = BeautifulSoup(open(html_path, encoding="utf-8").read(), "html.parser")
    body = soup.body or soup
    tk, rtk, rm, rrm = setup_logos()
    ps = hp.PageState(META["code"], META["subtitle_running"], total=total,
                      logo_tk=tk, ratio_tk=rtk, logo_rm=rm, ratio_rm=rrm)
    c = canvas.Canvas(out_path, pagesize=(W, H))
    hp.cover(c, ps, META["cover"])                    # página 1
    hp.bg(c, 0, 0, W, H, OFF); hp.page_header(c, ps)  # primeira página interna
    y = TOP_Y
    _ATTR_ONLY = {"phase-timeline", "protection-flow", "dashboard", "capacity-bar",
                  "scenario-grid", "calc-block", "gargalo-card", "index", "re-card",
                  "page-break", "metric-cards", "photo", "photo-grid"}
    # Densidade: NAO forcar quebra por secao. Honra no maximo 1 page-break (apos o
    # indice); o resto flui com os controles anti-orfao (tabela e titulo).
    els = []
    for el in body.find_all(recursive=False):
        cls0 = (el.get("class") or [""])[0]
        keep = el.get_text(strip=True) or el.name in ("hr", "table") or cls0 in _ATTR_ONLY
        if el.name in ("script", "style") or not keep:
            continue
        els.append(el)
    honored_pb = False
    for i, el in enumerate(els):
        cls0 = (el.get("class") or [""])[0]
        if cls0 == "page-break":
            if honored_pb:
                continue
            honored_pb = True
            y = render_element(c, y, el, ps)
            continue
        if cls0 in HDR_NEED:                       # keep-with-next: titulo nao orfao
            # Acumula a altura dos proximos blocos (pulando vazios) ATE incluir o
            # primeiro bloco "coeso" (flow/calc/cards/timeline/box) — assim titulo +
            # paragrafo curto + diagrama sao reservados JUNTOS e o titulo nunca fica
            # separado do bloco visual que o segue. Para blocos que quebram por linha
            # (tabela/lista/paragrafo longo) basta o inicio renderizavel.
            COESO = {"protection-flow", "calc-block", "metric-cards", "phase-timeline",
                     "info-box", "success-box", "error-box", "attention-box", "ev-box",
                     "key-question", "gargalo-card", "re-card", "scenario-grid", "dashboard",
                     "photo", "photo-grid"}
            # profundidade dos headers (1=seção ... 4=subsubseção); um header do
            # MESMO nivel ou mais alto e barreira; um header MAIS PROFUNDO (ex.: 10.1
            # seguido de 10.1.1) e atravessado, acumulando sua altura + o corpo dele —
            # assim titulo + subsubtitulo + primeira foto ficam reservados JUNTOS.
            _DEPTH = {"section-header": 1, "section-header-secondary": 2,
                      "section-header-tertiary": 3, "section-header-quaternary": 4}
            cur_depth = _DEPTH.get(cls0, 9)
            acc = 0.0; reached_cohesive = False
            for j in range(i + 1, len(els)):
                cand = els[j]
                ccls = (cand.get("class") or [""])[0]
                if not (cand.get_text(strip=True) or cand.name in ("table", "hr")
                        or ccls in _ATTR_ONLY):
                    continue
                if ccls in HDR_NEED:          # proximo titulo
                    if _DEPTH.get(ccls, 9) > cur_depth:
                        acc += HDR_NEED[ccls]   # header mais profundo -> atravessa
                        continue
                    break                       # mesmo nivel/mais alto -> barreira
                acc += estimate_height(cand)
                if ccls in COESO:             # bloco coeso incluido
                    reached_cohesive = True
                    # Um bloco coeso CURTO (ex.: metric-cards de 1 card) nao basta
                    # para ancorar o titulo: o titulo caberia no rodape com so o
                    # card, e todo o resto quebraria. Continua acumulando ate um
                    # piso de corpo real.
                    if acc >= 45*_MM:
                        break
                    continue
                if acc >= 60*_MM:             # ja reservou corpo suficiente
                    break
            # piso maior para header de SECAO (nivel 1): um titulo de secao nunca
            # deve abrir a pagina sozinho nem ficar no pe com um fragmento.
            piso = 38*_MM if cur_depth == 1 else 22*_MM
            need = HDR_NEED[cls0] + max(acc, piso)
            # teto: nunca exigir mais que ~1 pagina util (evita loop de quebra vazia)
            need = min(need, (TOP_Y - hp.BOTTOM_LIMIT) - 2*_MM)
            y = hp.chk(c, y, need, ps)
        y = render_element(c, y, el, ps)
    # assinaturas
    y = hp.render_signatures(c, y, META["signatures"], META["sig_footer"], ps)
    hp.footer(c, ps, ps.pg, ps.total)
    c.save()
    return ps.pg

if __name__ == "__main__":
    _meta = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("RTP_META")
    if _meta:
        carregar_meta(_meta)
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_relatorio.html")
    out = sys.argv[2] if len(sys.argv) > 2 else "%s_R01.pdf" % META["out_name"]
    n = build(src, os.path.join(_WORK, "_pass1.pdf"))  # passada 1: contar
    build(src, out, total=n)                           # passada 2: numeração N/Total
    print("OK ->", out, "(%d páginas)" % n)
