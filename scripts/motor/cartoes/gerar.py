# -*- coding: utf-8 -*-
"""Gerador único da análise crítica: cartões (JSON) + configuração da obra (YAML) → PDF na marca configurada + checklist xlsx.

Substitui o build.py/cartoes.py de cada obra (31 versões). A obra guarda só dados; o motor é este, igual em toda obra.

Etapas (cada uma para na primeira trava que falhar; os registros ficam em SAIDA/.work/):
  1. esquema ....... data/modelo/cartao.schema.json + conferências de ordem, disco e citação (esquema.py)
  2. crivo ......... scripts/analise-critica-crivo.py (importado): 4 respostas, fontes da divergência, marca do operador na retirada.
                     ERRO em cartão mantido para sempre. ERRO em cartão retirado (retirada sem a marca do operador, R61.2) não muda
                     o documento: vai a SAIDA/propostas_validacao.json como «tirar (recomendado) / manter» e só segue com --rascunho
  3. contrato ...... SAIDA/contrato.html no HTML-contrato da skill mvc-relatorio-tecnico, com as travas de texto ao cliente
                     (termos internos, nomes de outras obras, origem dos cartões, glifo fora da fonte, decimal com ponto, R$,
                     numeração das seções, remissões a cartão e seção, bloqueios citados no 1.1, NL e PR coerentes com os cartões)
  4. figuras ....... recortes copiados para SAIDA/figuras/ no tamanho de página (o recorte original fica onde está)
  5. motor ......... scripts/quadro-fabricante-pdf.py SAIDA (importa o gerador oficial da skill; valida órfão, margem e ocupação)
  6. enxugar ....... fotos reamostradas para a resolução impressa; metadados do arquivo
  7. validar ....... texto do PDF: (cid:, termos internos, todos os códigos AC e NL, contadores do topo e da tabela, metadados
  8. checklist ..... SAIDA/<nome do checklist>.xlsx (se a obra usa), limpo pelo scripts/xlsx_limpar_pacote.py

Origem: build.py, validar_pdf.py e enxugar_pdf.py do Obra P2 R01 (reports/analise-unica-r00), que eram a versão mais completa das
31 (crivo, registro por chave, travas de texto, checklist do mesmo build). O que era do Obra P2 (nomes de origem, considerações lidas
das planilhas) ficou na configuração ou já chega resolvido no JSON dos cartões.

Uso:
  python scripts/motor/cartoes/gerar.py --cartoes X.json --config obra.yaml --saida DIR
        [--base RAIZ] [--sem-pdf] [--rascunho] [--ocr]
  --base      raiz dos caminhos relativos do JSON e da configuração (padrão: a pasta da squad)
  --sem-pdf   para depois do contrato (esquema, crivo e travas de texto; segundos)
  --rascunho  gera mesmo com ERRO do crivo em cartão RETIRADO (nunca em mantido). O rascunho nunca é entrega: o PDF leva
              «RASCUNHO» no nome, na capa (selo e revisão) e no cabeçalho de cada página; a saída não pode ficar dentro de
              data/projects/ (pasta de uma obra); o código de saída é 4, não 0; e SAIDA/crivo.json leva as retiradas sem marca,
              então o portão (scripts/portao.py --crivo SAIDA/crivo.json) barra
  --ocr       roda scripts/figuras-termos-ocr.py nas figuras (termos internos dentro da imagem)
Saída: 0 pronto · 1 trava falhou · 3 argumento ou arquivo de entrada · 4 rascunho gerado (não é entrega).
"""
import argparse
import html
import json
import os
import pprint
import re
import shutil
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import esquema as ESQ  # noqa: E402
import checklist as CK  # noqa: E402

def _marca_mod():
    """scripts/marca.py: nome e logo da marca configurada (/mvc-configurar-marca)."""
    import sys as _s
    _d = os.path.dirname(os.path.abspath(__file__))
    while _d != os.path.dirname(_d) and not os.path.exists(os.path.join(_d, 'marca.py')):
        _d = os.path.dirname(_d)
    if _d not in _s.path:
        _s.path.insert(0, _d)
    import marca
    return marca


EMPRESA = _marca_mod().nome_empresa()


SQ = ESQ.SQ
SKILL = os.path.join(SQ, ".claude", "skills", "mvc-relatorio-tecnico")
PY_SKILL = os.environ.get("MVC_PYTHON") or sys.executable
MOTOR = os.path.join(SQ, "scripts", "quadro-fabricante-pdf.py")
LIMPAR = os.path.join(SQ, "scripts", "xlsx_limpar_pacote.py")
OCR = os.path.join(SQ, "scripts", "figuras-termos-ocr.py")
ORDEM_CLASSES = ["bloqueia", "imprecisao", "confirmacao", "sem_efeito"]
PESO_PACOTE = {"bloqueia": 3, "imprecisao": 2, "confirmacao": 1, "sem_efeito": 0, "nl": 1}

# Texto ao cliente (R31.22, R42.14, R49.1, R57.3, R6.11, R58.6; travas do build do Obra P2 R01): nada interno, nenhuma outra obra,
# nada do processo (operador, frente, script, rodada, validação), nenhum sinal fora da fonte. O padrão que casar com o nome da
# própria obra é ignorado (o nome dela pode aparecer).
PROIBIDOS = [r"\bIA\b", r"Claude", r"JARVIS", r"Obra V", r"Construtora V", r"Obra S", r"\bTAG\b", r"\bObra A\b", r"\bMOOD\b",
             r"Obra U", r"Obra N", r"Obra H", r"Obra L", r"Obra T", r"Obra F", r"Obra D", r"Obra D", r"\bCBA\b", r"Horizon",
             r"REALIZE", r"D\. ?PEDRO", r"ROSSI", r"Jardim ?Irene", r"CANGUÇU|RIGHETTO", r"SINAPI", r"\boperador\b", r"coordenador",
             r"\bfrentes?\b", r"fronteira", r"inferid", r"inferên", r"intelig[eê]ncia artificial", r"\bR\d{2}\.\d", r"fora do total",
             r"\bverba\b", r"confian[cç]a", r"\ba confirmar\b", r"\.json", r"\.py\b", r"\bDWG\b", r"script", r"modelo BIM",
             r"\bIFC\b", r"\bpeças?\b", r"\bbloco\b(?! de funda)", r"\bregra\b", r"studios", r"recontag", r"segunda leitura",
             r"duas leituras", r"lista interna", r"\bD-[a-z]", r"\bD-0\d", r"\bOP-0\d", r"precificad", r"\bQL\b",
             r"lista (de material )?do projetista", r"conferid\w* (contra|com) a lista", r"\{\{", r"\btrafo\b", r"leiaute",
             r"\b[Pp]eças?\b", r"\bcards?\b", r"camada de postes", r"inserç", r"decis[ãa]o de \d", r"levantamento R\d", r"validad\w* com",
             r"→", r"≈"]
# o cliente vê tudo pela primeira vez (R57.3, R49.1, R49.2): nada validado, aprovado, acordado, respondido; sem cotação; sem revisões
L03 = [r"[Vv]alida(?:d[oa]s?|[çc][ãa]o|[çc][õo]es|r)\b", r"[Aa]cordad[oa]s?\b", r"[Rr]espondid[oa]s?\b", r"[Aa]linhad[oa]s?\b",
       r"[Cc]omo j[áa]\b", r"\bj[áa] (?:foi |foram |havia )?(?:enviad|informad|entregu|comunicad|respondid|apresentad)",
       r"[Dd]ecis(?:[ãa]o|[õo]es) d[oa]s? (?:cliente|incorpora|gerenciad)", r"[Dd]ecidid[oa]s? (?:pel|com)",
       r"\bcliente\b", r"[Cc]ota[çc](?:[ãa]o|[õo]es)", r"[Ss]ob consulta", r"[Rr]eenvi", r"[Cc]onforme (?:combinad|acertad|solicitad|pedid)",
       r"[Aa]certad[oa]s?\b", r"(?:[Rr]evis|[Ee]miss|[Vv]ers)[ãa]o anterior", r"\b(?:[Nn]esta|[Dd]esta|[Nn]essa) (?:revis|emiss)[ãa]o",
       r"(?:relatório|documento|análise|planilha|levantamento) anterior", r"[Hh]istórico de [Rr]evis"]
ORGAOS = r"CPFL|concessionária|prefeitura|Corpo de Bombeiros|SAAE|Comgás"
L03_APROVA = r"(?<![\"“])\b[Aa]prova(?:d[oa]s?|[çc][ãa]o)\b(?![\"”])(?! (?:\w+ )?(?:pel[oa]|n[ao]) (?:" + ORGAOS + r"))"
NAO_LEVANTADO = re.compile(r"não (foram|foi|são|é|estão|está) (levantad|quantificad|contad)|não levantad|não entra(m)? no levantamento|"
                           r"fora do levantamento|sem entrar no total", re.I)
DECIMAL = re.compile(r"(?<![\d.,#/])\d+\.\d{1,2}(?![\d.])\s?(?:m|mm|km|m²|m³|kg|cv|A|kA|kVA|kW|%)(?![\w])")
# a Helvetica do PDF só tem a codificação WinAnsi (cp1252): o resto sai como quadrado preto (R22.20)
GLIFOS = {"‖": "||", "≥": ">=", "≤": "<=", "−": "-", "→": "-", "≠": "<>", "∅": "Ø", "⌀": "Ø"}
PH = re.compile(r"\{(plural|secao|classes)(?::([^{}]*))?\}")


class Trava(Exception):
    pass


def e(s):
    return html.escape(str(s or "").replace("∅", "Ø").replace("⌀", "Ø"), quote=True)


def cap(t):
    t = str(t or "")
    return t[:1].upper() + t[1:]


def glifos(t):
    t = str(t).replace("≈ ", "cerca de ").replace("≈", "cerca de ")
    for a, b in GLIFOS.items():
        t = t.replace(a, b)
    return t


def fora_da_fonte(t):
    ruins = set()
    for ch in t:
        try:
            ch.encode("cp1252")
        except UnicodeEncodeError:
            ruins.add(f"U+{ord(ch):04X} {ch}")
    return sorted(ruins)


def resolver(caminho, base):
    return caminho if os.path.isabs(caminho) else os.path.join(base, caminho)


def tabela(cab, larg, linhas):
    o = [f'<table data-widths="{larg}"><thead><tr>' + "".join(f"<th>{e(c)}</th>" for c in cab) + "</tr></thead><tbody>"]
    for ln in linhas:
        o.append("<tr>" + "".join(f"<td>{c}</td>" for c in ln) + "</tr>")
    o.append("</tbody></table>")
    return "\n".join(o)


def faixas(cods):
    """['AC-ELE-01','AC-ELE-02','AC-ELE-04'] → 'AC-ELE-01, 02, 04' (faixas compactas)."""
    grupos = {}
    for c in cods:
        p, n = c.rsplit("-", 1)
        grupos.setdefault(p, []).append(int(n))
    out = []
    for p, ns in grupos.items():
        ns = sorted(set(ns)); ini = ant = ns[0]; seg = []
        for x in ns[1:] + [None]:
            if x is not None and x == ant + 1:
                ant = x; continue
            seg.append(f"{ini:02d}" if ini == ant else f"{ini:02d}, {ant:02d}" if ant == ini + 1 else f"{ini:02d} a {ant:02d}")
            if x is not None:
                ini = ant = x
        out.append(f"{p}-" + ", ".join(seg))
    return "; ".join(out)


# ─────────────────────────────────────────────── figuras no tamanho de página
class Figuras:
    """Copia cada recorte para SAIDA/figuras/ no tamanho de página: recorte largo (proporção >= proporcao_larga) até largura_max,
    os demais até largura_grade, JPEG na qualidade da configuração. O recorte que já está no tamanho (JPEG) é copiado como está."""

    def __init__(self, pasta, cfg):
        self.pasta = pasta
        self.cfg = cfg
        self.origem = {}
        os.makedirs(pasta, exist_ok=True)

    def copiar(self, src):
        from PIL import Image
        nome = os.path.basename(src)
        if nome in self.origem:
            if self.origem[nome] != src:
                raise Trava(f"dois recortes com o mesmo nome de arquivo: {self.origem[nome]} e {src}")
            return nome
        if not os.path.exists(src):
            raise Trava(f"recorte não encontrado: {src}")
        alvo = os.path.join(self.pasta, nome)
        with Image.open(src) as im:
            lim = self.cfg["largura_max"] if im.width / im.height >= self.cfg["proporcao_larga"] else self.cfg["largura_grade"]
            if im.format == "JPEG" and im.width <= lim:
                shutil.copyfile(src, alvo)
            else:
                im = im.convert("RGB")
                if im.width > lim:
                    im = im.resize((lim, round(im.height * lim / im.width)), Image.LANCZOS)
                im.save(alvo, "JPEG", quality=self.cfg["qualidade"], optimize=True, progressive=True)
        self.origem[nome] = src
        return nome

    def prop(self, nome):
        from PIL import Image
        with Image.open(os.path.join(self.pasta, nome)) as im:
            return im.width / im.height


def fotos_html(cod, fotos, figs, prop_larga):
    """Recorte largo: um por linha, altura até cerca de 95 mm; em pé ou quase quadrado: dois lado a lado (como no build do Obra P2)."""
    o, par = [], []

    def fecha():
        if par:
            if len(par) == 1:
                f, leg = par[0]
                o.append(f'<div class="photo" data-src="{e(f)}" data-caption="{e(cod + " · " + leg)}" data-maxw="{int(min(120, 95 * figs.prop(f)))}"></div>')
            else:
                o.append('<div class="photo-grid" data-cols="2">' + "".join(
                    f'<div class="ph" data-src="{e(f)}" data-caption="{e(cod + " · " + leg)}"></div>' for f, leg in par) + "</div>")
            par.clear()
    for f, leg, largo in fotos:
        r = figs.prop(f)
        if r >= prop_larga or largo:
            fecha()
            larg = 165 if largo else int(min(150, 95 * r))
            o.append(f'<div class="photo" data-src="{e(f)}" data-caption="{e(cod + " · " + leg)}" data-maxw="{larg}"></div>')
        else:
            par.append((f, leg))
            if len(par) == 2:
                fecha()
    fecha()
    return o


# ─────────────────────────────────────────────── montagem do contrato
def cartoes_doc(doc):
    """Cartões mantidos no formato do documento (campos achatados, glifos trocados)."""
    out = []
    for c in ESQ.mantidos(doc):
        t, ef = c["texto"], c["efeito_levantamento"]
        out.append({"cod": c["id"], "sec": c["disciplina"], "classe": ef["classe"], "pacote": c["pacote"],
                    "titulo": glifos(c["titulo"]), "constatacao": glifos(t["constatacao"]), "onde": glifos(t["onde"]),
                    "impacto": glifos(t["por_que_importa"]), "entrega": glifos(t["entrega"]), "efeito": glifos(ef["texto"]),
                    "registro": ef["registro"], "origens": c.get("origens", []),
                    "fotos": [{"caminho": r["caminho"], "legenda": glifos(r["legenda"]), "largo": r.get("largo", False)}
                              for r in c["prova"]["recortes"]]})
    return out


def montar(doc, cfg, base, saida):
    """HTML-contrato + itens do checklist + resumo. Levanta Trava com a lista de problemas do texto ao cliente."""
    secoes = cfg["secoes"]
    ORDEM = [s["chave"] for s in secoes]
    TIT = {s["chave"]: s["titulo"] for s in secoes}
    DISC = {s["chave"]: s["disciplina"] for s in secoes}
    INTRO = {s["chave"]: s["introducao"] for s in secoes}
    CL = cfg["classes"]
    cards = cartoes_doc(doc)
    fora = sorted({c["sec"] for c in cards} - set(ORDEM))
    if fora:
        raise Trava(f"disciplina sem seção na configuração: {fora}")
    cards.sort(key=lambda c: ORDEM.index(c["sec"]))      # ordem estável: dentro da seção, a do arquivo (já conferida)
    por_cod = {c["cod"]: c for c in cards}
    figs = Figuras(os.path.join(saida, "figuras"), cfg["fotos_pdf"])
    for f in cfg.get("figuras_extras", []):
        src = resolver(f, base)
        if not os.path.exists(src):
            raise Trava(f"figura extra não encontrada: {f}")
        shutil.copyfile(src, os.path.join(figs.pasta, os.path.basename(src)))

    ativas = [k for k in ORDEM if any(c["sec"] == k for c in cards)]
    idx = []
    for b in cfg["estrutura"]:
        idx += [TIT[k] for k in ativas] if b["tipo"] == "cartoes" else [b["titulo"]]
    num = {t: i for i, t in enumerate(idx, 1)}
    cont = {k: sum(1 for c in cards if c["classe"] == k) for k in ORDEM_CLASSES}
    por = {k: {x: sum(1 for c in cards if c["sec"] == k and c["classe"] == x) for x in ORDEM_CLASSES} for k in ativas}

    # NL e PR: códigos na ordem da lista; remissão a cartão inexistente é trava
    probl = []
    nl, pr = [], []
    for i, x in enumerate(cfg.get("nao_levantados", []), 1):
        falt = [k for k in x.get("cartoes", []) if k not in por_cod]
        if falt:
            probl.append(f"NL-{i:02d} cita cartão inexistente {falt}")
        if not x.get("cartoes") and x.get("pacote") not in cfg["pacotes"]:
            probl.append(f"NL-{i:02d} sem cartão nem pacote")
        nl.append(dict({k: glifos(v) if isinstance(v, str) else v for k, v in x.items()}, cod=f"NL-{i:02d}", cods=x.get("cartoes", [])))
    for i, x in enumerate(cfg.get("premissas", []), 1):
        falt = [k for k in x.get("cartoes", []) if k not in por_cod]
        if falt:
            probl.append(f"PR-{i:02d} cita cartão inexistente {falt}")
        pr.append(dict({k: glifos(v) if isinstance(v, str) else v for k, v in x.items()}, cod=f"PR-{i:02d}", cods=x.get("cartoes", [])))
    if probl:
        raise Trava("\n".join(probl))
    # o número que a premissa cita está escrito no cartão para o qual ela aponta (a premissa mora no cartão)
    for x in pr:
        if not x["cods"]:
            continue
        alvo = " ".join(por_cod[k][f] for k in x["cods"] for f in ("titulo", "constatacao", "onde", "impacto", "efeito", "entrega"))
        for n_ in re.findall(r"(?<![\w,.])\d+(?:[.,]\d+)+(?!\w|[.,]\d)|(?<![\w,.])\d{2,}(?!\w|[.,]\d)", x["premissa"]):
            if not re.search(r"(?<![\w,.])" + re.escape(n_) + r"(?!\w|[.,]\d)", alvo):
                probl.append(f'{x["cod"]} ({", ".join(x["cods"])}): número {n_} que o cartão de destino não tem')
    ref_nl = {k for x in nl for k in x["cods"]}
    ref_pr = {k for x in pr for k in x["cods"]}
    blq = {c["cod"] for c in cards if c["classe"] == "bloqueia"}
    if not blq <= ref_nl:
        probl.append(f"item que bloqueia sem linha NL: {sorted(blq - ref_nl)}")
    sem = [c["cod"] for c in cards if NAO_LEVANTADO.search(c["efeito"]) and c["cod"] not in ref_nl | ref_pr]
    if sem:
        probl.append(f"efeito diz que algo ficou fora, sem NL nem PR: {sem}")

    def classes_frase():
        partes = [f"<strong>{cont[k]}</strong> {CL[k]['um'] if cont[k] == 1 else CL[k]['varios']}" for k in ORDEM_CLASSES if cont[k]]
        return ", ".join(partes[:-1]) + (" e " if len(partes) > 1 else "") + partes[-1]
    nvars = {"n_itens": len(cards), "n_nl": len(nl), "n_pr": len(pr), "n_bloqueia": cont["bloqueia"]}

    def preencher(t):
        def f(m):
            k, arg = m.group(1), m.group(2)
            if k == "classes":
                return classes_frase()
            if k == "secao":
                if arg not in num:
                    probl.append(f"remissão a seção inexistente: {arg}")
                    return "?"
                return str(num[arg])
            var, um, varios = arg.split(":", 2)
            n_ = nvars[var]
            return f"{n_} {um if n_ == 1 else varios}"
        return PH.sub(f, t)

    meta = cfg["documento"]
    H = [f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>{e(meta.get("titulo_html", "Análise Crítica"))}</title></head><body>']
    H.append('<div class="index">' + "".join(f'<div data-num="{i}">{e(t)}</div>' for i, t in enumerate(idx, 1)) + "</div>")
    H.append('<div class="page-break"></div>')
    pk = {}
    for b in cfg["estrutura"]:
        tp = b["tipo"]
        if tp == "resumo":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            H.append(f'<div class="key-question">{e(b["pergunta"])}</div>')
            H += [preencher(p) for p in b["paragrafos"]]
            pj = b.get("projetos")
            if pj:
                H.append(tabela(pj["cabecalho"], pj["larguras"], [[e(v) for v in ln] for ln in pj["linhas"]]))
            n = len(cards)
            H.append('<div class="metric-cards">'
                     f'<div data-label="Itens" data-value="{n}" data-accent="navy"></div>' +
                     "".join(f'<div data-label="{e(CL[k]["metrica"])}" data-value="{cont[k]}" data-accent="{"navy" if k == "bloqueia" else "sky"}"></div>'
                             for k in ORDEM_CLASSES) + "</div>")
            linhas = [[e(TIT[k])] + [str(por[k][x] or "—") for x in ORDEM_CLASSES] + [f"<strong>{sum(por[k].values())}</strong>"] for k in ativas]
            linhas.append(["<strong>Total</strong>"] + [f"<strong>{cont[x]}</strong>" for x in ORDEM_CLASSES] + [f"<strong>{n}</strong>"])
            H.append(tabela(["Seção"] + [CL[k].get("coluna", CL[k]["rotulo"]) for k in ORDEM_CLASSES] + ["Total"],
                            "0.40,0.12,0.12,0.13,0.12,0.11", linhas))
            d = b.get("destrava")
            if d:
                H.append(f'<div class="section-header-secondary">{e(d["titulo"])}</div>')
                antes, depois = preencher(d["bloqueios"]), preencher(d.get("estimados", ""))
                citados = set(re.findall(r"AC-[A-Z]+-\d\d", antes))
                if blq != citados:
                    probl.append(f"1.1 × bloqueios: sem citação {sorted(blq - citados)}; citado sem bloquear {sorted(citados - blq)}")
                for k in re.findall(r"AC-[A-Z]+-\d\d", depois):
                    if k in por_cod and por_cod[k]["classe"] != "imprecisao":
                        probl.append(f"{k} citado como estimado sem ser imprecisão")
                H += [antes] + ([depois] if depois else [])
            if b.get("metodo"):
                H.append(preencher(b["metodo"]))
        elif tp == "livre":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            H += [preencher(x) for x in b["html"]]
            for f in re.findall(r'data-src="([^"]+)"', " ".join(b["html"])):
                if not os.path.exists(os.path.join(figs.pasta, f)):
                    probl.append(f"figura «{f}» da seção {b['titulo']} não está em figuras_extras")
        elif tp == "cartoes":
            for k in ativas:
                H.append(f'<div class="section-header">{num[TIT[k]]}. {e(TIT[k])}</div>')
                H.append(f"<p>{e(INTRO[k])}</p>")
                cs = [c for c in cards if c["sec"] == k]
                H.append(tabela(["Código", "Item", "Efeito no levantamento"], "0.15,0.65,0.20",
                                [[c["cod"], e(c["titulo"]), CL[c["classe"]]["rotulo"]] for c in cs]))
                for c in cs:
                    at = (f'data-codigo="{e(c["cod"])}" data-disciplina="{e(DISC[c["sec"]])}" data-titulo="{e(c["titulo"])}" '
                          f'data-badge="{c["classe"]}" data-rotulo-atencao="Efeito no levantamento" data-rotulo-avancar="Entrega solicitada"')
                    H += [f'<div class="re-card" {at}>',
                          f'<p data-label="Constatação">{e(c["constatacao"])}</p>',
                          f'<p data-label="Onde">{e(c["onde"])}</p>',
                          f'<p data-label="Por que importa">{e(c["impacto"])}</p>',
                          f'<ul class="att"><li>{e(c["efeito"])}</li><li>Registro: {e(cap(c["registro"]))}</li></ul>',
                          f'<p class="avancar">{e(c["entrega"])}</p>', "</div>"]
                    c["fig"] = [figs.copiar(resolver(f["caminho"], base)) for f in c["fotos"]]
                    H += fotos_html(c["cod"], [(n_, f["legenda"], f["largo"]) for n_, f in zip(c["fig"], c["fotos"])], figs,
                                    cfg["fotos_pdf"]["proporcao_larga"])
        elif tp == "nao_levantados":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            H += b.get("introducao", [])
            H.append(tabela(["Nº", "Item não levantado", "Motivo", "O que destrava", "Cartão"], "0.10,0.27,0.25,0.23,0.15",
                            [[x["cod"], e(x["item"]), e(x["motivo"]), e(x["destrava"]), e(", ".join(x["cods"]) or "—")] for x in nl]))
        elif tp == "premissas":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            H += b.get("introducao", [])
            H.append(tabela(["Nº", "Premissa adotada", "Base", "Se a informação vier diferente", "Cartão"], "0.10,0.33,0.18,0.23,0.16",
                            [[x["cod"], e(x["premissa"]), e(x["base"]), e(x["efeito"]), e(", ".join(x["cods"]) or "—")] for x in pr]))
        elif tp == "pacotes":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            for c in cards:
                pk.setdefault(c["pacote"], []).append((c["cod"], c["classe"]))
            for x in nl:
                pk.setdefault(por_cod[x["cods"][0]]["pacote"] if x["cods"] else x["pacote"], []).append((x["cod"], "nl"))
            falt = sorted(set(pk) - set(cfg["pacotes"]))
            if falt:
                raise Trava(f"pacote sem projetista na configuração: {falt}")
            ordem_pac = sorted(pk, key=lambda k: (-sum(1 for _, c in pk[k] if c == "bloqueia"), -sum(PESO_PACOTE[c] for _, c in pk[k])))
            pac = [dict(cfg["pacotes"][k], chave=k, itens=[c for c, _ in pk[k]]) for k in ordem_pac]
            H += b.get("introducao", [])
            H.append(tabela(["Ordem", "Projetista", "Pacote", "Conteúdo", "Encerra"], "0.06,0.19,0.19,0.33,0.23",
                            [[str(i), e(p["projetista"]), f"<strong>{e(p['nome'])}</strong>", e(p["conteudo"]),
                              e("; ".join(s for s in (faixas([c for c in p["itens"] if c.startswith("AC-")]),
                                                      faixas([c for c in p["itens"] if c.startswith("NL-")])) if s))]
                             for i, p in enumerate(pac, 1)]))
            if b.get("depois"):
                H.append(b["depois"])
        elif tp == "rastreabilidade":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            H += b.get("introducao", [])
            H.append(tabela(["Item", "Classificação", "Registro no levantamento"], "0.15,0.22,0.63",
                            [[c["cod"], CL[c["classe"]]["rotulo"], e(cap(c["registro"]))] for c in cards]))
        elif tp == "normas":
            H.append(f'<div class="section-header">{num[b["titulo"]]}. {b["titulo"]}</div>')
            H.append(tabela(["Norma", "Título", "Aplicação"], "0.24,0.40,0.36", [[e(a), e(b_), e(c)] for a, b_, c in b["linhas"]]))
            if b.get("fecho"):
                H.append(b["fecho"])
        else:
            raise Trava(f"bloco de estrutura desconhecido: {tp}")
    H.append("</body></html>")
    s = "\n".join(H)
    if pk:
        cobertos = {c for v in pk.values() for c, _ in v}
        if {c["cod"] for c in cards} | {x["cod"] for x in nl} != cobertos:
            probl.append("itens fora dos pacotes")

    # travas do texto ao cliente
    if s.count("<div") != s.count("</div>"):
        probl.append("contrato com <div> sem fechamento")
    texto = html.unescape(re.sub(r"<[^>]+>", " ", s))
    obra = cfg["obra"]
    pats = [p for p in PROIBIDOS + L03 + [L03_APROVA] + cfg.get("termos_proibidos_extra", []) if not re.search(p, obra)]
    pats.append(r"TNK-(?!" + re.escape(meta["codigo"][4:]) + r")")
    origens = sorted({o for c in doc["cartoes"] for o in c.get("origens", [])} | {c["id"] for c in ESQ.retirados(doc)}, key=len, reverse=True)
    if origens:
        pats.append(r"(?<![\w-])(?:" + "|".join(re.escape(o) for o in origens) + r")(?![\w-])")
    legendas = " ".join(f["legenda"] for c in cards for f in c["fotos"])
    for pat in pats:
        for m in re.finditer(pat, texto):
            probl.append(f"termo proibido {pat[:40]} · …{texto[max(0, m.start() - 60):m.end() + 30]}…")
        for m in re.finditer(pat, legendas):
            probl.append(f"termo proibido na legenda {pat[:40]} · {m.group(0)}")
    atributos = " ".join(html.unescape(v) for v in re.findall(r'data-[a-z-]+="([^"]*)"', s))
    ruins = fora_da_fonte(texto + " " + atributos)
    if ruins:
        probl.append(f"caractere fora da fonte do PDF (sai como quadrado preto): {ruins}")
    sem_citacao = re.sub(r'"[^"\n]{0,200}"', " ", texto)
    dec = sorted(set(m.group(0) for m in DECIMAL.finditer(sem_citacao)))
    if dec:
        probl.append(f"decimal com ponto: {dec}")
    if "R$" in texto:
        probl.append("valor em reais no documento")
    nums = [int(x) for x in re.findall(r'<div class="section-header">(\d+)\. ', s)]
    if nums != list(range(1, len(idx) + 1)):
        probl.append(f"numeração das seções: {nums}")
    for m in re.finditer(r"\bseç(?:ão|ões) (\d+)", texto):
        if not 1 <= int(m.group(1)) <= len(idx):
            probl.append(f"remissão a seção inexistente: {m.group(0)}")
    for m in re.finditer(r"\bAC-[A-Z]+-\d\d\b", texto):
        if m.group(0) not in por_cod:
            probl.append(f"código inexistente: {m.group(0)}")
    if probl:
        raise Trava("\n".join(dict.fromkeys(probl)))

    proj = {}
    for p in (pac if pk else []):
        for c in p["itens"]:
            proj[c] = p["projetista"]
    ck = [{"cod": c["cod"], "secao": TIT[c["sec"]], "titulo": c["titulo"], "classe": CL[c["classe"]]["rotulo"],
           "projetista": proj.get(c["cod"], "—"), "entrega": c["entrega"], "onde": c["onde"], "efeito": c["efeito"]} for c in cards]
    ck += [{"cod": x["cod"], "secao": "Itens não levantados", "titulo": x["item"], "classe": "Não levantado",
            "projetista": proj.get(x["cod"], "—"), "entrega": x["destrava"], "onde": "", "efeito": x["motivo"]} for x in nl]
    resumo = {"n": len(cards), "classes": cont, "por_secao": por, "nl": len(nl), "pr": len(pr), "codigos": [c["cod"] for c in cards],
              "nl_codigos": [x["cod"] for x in nl], "secoes": idx,
              "fotos_por_cartao": {c["cod"]: c["fig"] for c in cards},
              "pacotes": [(p["nome"], len(p["itens"])) for p in (pac if pk else [])]}
    return s, ck, resumo


# ─────────────────────────────────────────────── PDF: motor, enxugar, validar
def escrever_meta(saida, cfg, nome_pdf, rascunho=False):
    m = json.loads(json.dumps(cfg["documento"]["meta"]))
    if rascunho:                                            # marca visível: capa (selo e revisão) e cabeçalho de toda página
        m["cover"]["badges"] = ["RASCUNHO"] + list(m["cover"].get("badges", []))
        m["cover"]["kv"] = [[k, f"{v} · RASCUNHO" if k == "REVISÃO" else v] for k, v in m["cover"]["kv"]]
        m["subtitle_running"] = m.get("subtitle_running", "") + " · RASCUNHO"

    def sk(v):
        return os.path.join(SKILL, v[len("skill:"):]) if isinstance(v, str) and v.startswith("skill:") else v
    if "assets_dir" in m:
        m["assets_dir"] = sk(m["assets_dir"])
    # logo: o da marca configurada é o padrão do gerador; chave antiga só vale se o arquivo existir
    for velho, novo in (("logo_tk_src", "logo_src"), ("logo_rm_src", "logo_parceiro_src")):
        v = m.pop(velho, None)
        if v and v != "__none__" and os.path.exists(sk(v)):
            m.setdefault(novo, sk(v))
    m["out_name"] = nome_pdf
    m["cover"]["kv"] = [tuple(kv) for kv in m["cover"]["kv"]]
    open(os.path.join(saida, "meta.py"), "w", encoding="utf-8").write(
        "# -*- coding: utf-8 -*-\n# Gerado por scripts/motor/cartoes/gerar.py a partir da configuração da obra; não editar.\n"
        f'CONTRATO = "contrato.html"\nMETA = {pprint.pformat(m, width=120)}\n')


def passo(nome, cmd, work, timeout):
    log = os.path.join(work, f"log_{nome}.txt")
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as f:
        rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=timeout).returncode
    ult = open(log, encoding="utf-8", errors="replace").read().strip().splitlines()
    print(f"{nome}: código {rc} · {time.time() - t0:.0f} s · {(ult[-1] if ult else '')[:160]}")
    return rc, log


def enxugar(pdf, dpi, q, metadados):
    """Fotos sem a camada ASCII85 e reamostradas para a resolução impressa; layout intacto (enxugar_pdf.py do Obra P2)."""
    import base64
    import io
    import math
    import pymupdf
    from PIL import Image
    d = pymupdf.open(pdf)
    n0 = len(d)
    for x in range(1, d.xref_length()):
        if d.xref_get_key(x, "Subtype")[1] != "/Image":
            continue
        filt = d.xref_get_key(x, "Filter")[1]
        if "ASCII85Decode" not in filt:
            continue
        raw = d.xref_stream_raw(x).strip()
        raw = raw[2:] if raw.startswith(b"<~") else raw
        raw = raw[:-2] if raw.endswith(b"~>") else raw
        d.update_stream(x, base64.a85decode(raw, adobe=False, ignorechars=b" \t\n\r\x0b"), compress=False)
        d.xref_set_key(x, "Filter", "/DCTDecode" if "DCT" in filt else "/FlateDecode")
    larg_pt = {}
    for pg in d:
        for im in pg.get_images(full=True):
            for r in pg.get_image_rects(im[0]):
                larg_pt[im[0]] = max(larg_pt.get(im[0], 0), r.width)
    n = antes = depois = 0
    for x, wpt in larg_pt.items():
        if d.xref_get_key(x, "Filter")[1] != "/DCTDecode":
            continue
        raw = d.xref_stream_raw(x)
        with Image.open(io.BytesIO(raw)) as im:
            im = im.convert("RGB")
            alvo = math.ceil(wpt / 72 * dpi)
            if im.width <= alvo * 1.05:
                continue
            h = round(im.height * alvo / im.width)
            im = im.resize((alvo, h), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        novo = buf.getvalue()
        if len(novo) >= len(raw):
            continue
        d.update_stream(x, novo, compress=False)
        d.xref_set_key(x, "Filter", "/DCTDecode"); d.xref_set_key(x, "Width", str(alvo)); d.xref_set_key(x, "Height", str(h))
        antes += len(raw); depois += len(novo); n += 1
    md = {"title": os.path.splitext(os.path.basename(pdf))[0], "author": EMPRESA, "creator": EMPRESA,
          "producer": EMPRESA, "subject": "", "keywords": ""}
    md.update(metadados or {})
    d.set_metadata(md)
    tmp = pdf + ".tmp"
    d.save(tmp, garbage=3, deflate=True)
    d.close()
    assert len(pymupdf.open(tmp)) == n0
    os.replace(tmp, pdf)
    return f"{n} fotos reamostradas a {dpi} dpi (q {q}): {antes / 1e6:.1f} → {depois / 1e6:.1f} MB · arquivo {os.path.getsize(pdf) / 1e6:.1f} MB"


def validar_pdf(pdf, resumo, cfg, contrato):
    import pdfplumber
    err = []
    with pdfplumber.open(pdf) as p:
        pags = [pg.extract_text() or "" for pg in p.pages]
        md = p.metadata or {}
    tudo = "\n".join(pags)
    plano = re.sub(r"\s+", " ", tudo)
    if "(cid:" in tudo:
        err.append("(cid: no PDF")
    obra = cfg["obra"]
    for pat in [x for x in PROIBIDOS + L03 + cfg.get("termos_proibidos_extra", []) if not re.search(x, obra) and "bloco" not in x]:
        for m in re.finditer(pat, plano):
            err.append(f"proibido {pat[:40]}: …{plano[max(0, m.start() - 60):m.end() + 40]}…")
    c, n = resumo["classes"], resumo["n"]
    CL = cfg["classes"]
    res = re.sub(r"\s+", " ", "\n".join(pags[:8]))
    topo = " ".join(["ITENS"] + [CL[k]["metrica"].upper() for k in ORDEM_CLASSES]) + " " + " ".join(str(x) for x in [n] + [c[k] for k in ORDEM_CLASSES])
    if topo not in res:
        err.append(f"cartões do topo diferentes do build (procurado «{topo}»)")
    tot = re.search(r"Total (\d+) (\d+) (\d+) (\d+) (\d+)", res)
    if not tot or [int(x) for x in tot.groups()] != [c[k] for k in ORDEM_CLASSES] + [n]:
        err.append(f"linha Total da tabela: {tot.groups() if tot else None}")
    cods = sorted(set(re.findall(r"AC-[A-Z]+-\d\d", plano)))
    if cods != sorted(resumo["codigos"]):
        err.append(f"códigos no PDF: {len(cods)} contra {n} ({sorted(set(resumo['codigos']) ^ set(cods))[:6]})")
    nls = sorted(set(re.findall(r"NL-\d\d", plano)))
    if len(nls) != resumo["nl"]:
        err.append(f"NL no PDF: {len(nls)} contra {resumo['nl']}")
    if cfg["documento"]["codigo"] not in plano:
        err.append("código do documento ausente")
    cabs = sorted({re.sub(r"\s+", " ", " ".join(html.unescape(re.sub(r"<[^>]+>", "", th)) for th in re.findall(r"<th>(.*?)</th>", t))).strip()
                   for t in re.findall(r"<thead><tr>(.*?)</tr></thead>", contrato)} - {""})
    for i, t in enumerate(pags, 1):
        ls = [x.strip() for x in t.split("\n") if x.strip()]
        if ls and ("Página" in ls[-1] or "contato@" in ls[-1]):
            ls = ls[:-1]
        for k in (1, 2, 3):
            if re.sub(r"\s+", " ", " ".join(ls[-k:])).strip() in cabs:
                err.append(f"p{i}: cabeçalho de tabela sozinho no pé da página")
                break
    if not str(md.get("Title", "")).startswith(cfg["documento"]["codigo"]) or "anonymous" in str(md.get("Author", "")).lower():
        err.append(f"metadados do PDF: Title={md.get('Title')!r} Author={md.get('Author')!r}")
    return len(pags), err


# ─────────────────────────────────────────────── principal
def main(argv=None):
    ap = argparse.ArgumentParser(description="Gerador único da análise crítica (cartões como dados).")
    ap.add_argument("--cartoes", required=True); ap.add_argument("--config", required=True); ap.add_argument("--saida", required=True)
    ap.add_argument("--base", default=SQ); ap.add_argument("--sem-pdf", action="store_true"); ap.add_argument("--rascunho", action="store_true")
    ap.add_argument("--ocr", action="store_true")
    a = ap.parse_args(argv)
    import yaml
    try:
        doc = ESQ.carregar(a.cartoes)
        cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    except (OSError, ValueError, AssertionError, yaml.YAMLError) as ex:
        print(f"ERRO de entrada: {ex}", file=sys.stderr)
        return 3
    saida = os.path.abspath(a.saida)
    # A entrega ao cliente só sai pelo portão (scripts/portao.py), nunca direto do gerador; e rascunho nunca vai para a obra.
    if saida.startswith("/mnt/"):
        print("ERRO: --saida aponta para a pasta do Windows; gere numa pasta de trabalho e copie pelo portão.", file=sys.stderr)
        return 3
    if a.rascunho and os.sep + os.path.join("data", "projects") + os.sep in saida + os.sep:
        print("ERRO: --rascunho não grava em data/projects/ (rascunho não é entrega nem trabalho da obra).", file=sys.stderr)
        return 3
    work = os.path.join(saida, ".work")
    os.makedirs(work, exist_ok=True)
    if os.path.isdir(os.path.join(saida, "figuras")):
        shutil.rmtree(os.path.join(saida, "figuras"))      # figuras são derivadas: regeradas a cada build

    # 1. esquema
    erros, avisos, e_ret = ESQ.conferir(doc, a.base)
    print(f"esquema: {len(ESQ.mantidos(doc))} mantidos · {len(ESQ.retirados(doc))} retirados · {len(erros)} ERRO · "
          f"{len(e_ret)} ERRO em retirado · {len(avisos)} aviso")
    # 2. crivo
    c_man, c_ret, c_av = ESQ.rodar_crivo(doc)
    print(f"crivo: {len(c_man)} ERRO em mantido · {len(c_ret)} ERRO em retirado · {len(c_av)} aviso")
    with open(os.path.join(saida, "crivo.txt"), "w", encoding="utf-8") as f:
        for x in erros + c_man:
            f.write(f"ERRO {x}\n")
        for x in e_ret + c_ret:
            f.write(f"ERRO (retirado) {x}\n")
        for x in avisos + c_av:
            f.write(f"aviso {x}\n")
    pend = sorted({x.split(":", 1)[0] for x in e_ret + c_ret})
    props = [{"id": c["id"], "origens": c.get("origens", []), "motivo": c.get("motivo", ""), "anotacao": c["decisao"]["anotacao"],
              "opcoes": ["tirar (recomendado)", "manter"]} for c in ESQ.retirados(doc) if c["id"] in pend]
    json.dump(props, open(os.path.join(saida, "propostas_validacao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cv, mt, rt, rg = ESQ.entrada_crivo(doc)                 # entrada do portão: scripts/portao.py --crivo SAIDA/crivo.json
    json.dump({"crivo": cv, "mantidos": mt, "retirados": rt, "registros": sorted(rg)},
              open(os.path.join(saida, "crivo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if erros or c_man:
        for x in (erros + c_man)[:40]:
            print("ERRO", x)
        print("PAROU: ERRO em cartão mantido (ver crivo.txt)")
        return 1
    if pend:
        for x in (e_ret + c_ret):
            print("ERRO (retirado)", x)
        if not a.rascunho:
            print(f"PAROU: {len(pend)} retirada(s) sem a marca do operador → propostas_validacao.json (página de validação). "
                  "Com --rascunho o PDF sai como rascunho.")
            return 1
        print(f"RASCUNHO: {len(pend)} retirada(s) pendente(s) de marca do operador; o conteúdo do documento não muda.")

    # 3–4. contrato e figuras
    try:
        s, ck, resumo = montar(doc, cfg, a.base, saida)
    except Trava as t:
        print("PAROU no contrato:\n" + str(t))
        return 1
    open(os.path.join(saida, "contrato.html"), "w", encoding="utf-8").write(s)
    json.dump(ck, open(os.path.join(work, "checklist.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    nome_pdf = cfg["documento"]["nome_pdf"] + (" - RASCUNHO" if pend else "")
    resumo["pendentes_de_marca"] = pend
    resumo["pdf"] = nome_pdf + ".pdf"
    print(f"contrato: {resumo['n']} itens · classes {resumo['classes']} · NL {resumo['nl']} · PR {resumo['pr']} · "
          f"{sum(len(v) for v in resumo['fotos_por_cartao'].values())} fotos · seções {len(resumo['secoes'])}")
    if a.sem_pdf:
        json.dump(resumo, open(os.path.join(saida, "resumo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("PRONTO (sem PDF)" if not pend else "RASCUNHO (sem PDF)")
        return 4 if pend else 0

    # 5. motor da skill
    escrever_meta(saida, cfg, nome_pdf, rascunho=bool(pend))
    pdf = os.path.join(saida, nome_pdf + ".pdf")
    if os.path.exists(pdf):
        os.remove(pdf)
    rc, log = passo("motor", (["nice", "-n", "10"] if shutil.which("nice") else []) + [PY_SKILL, MOTOR, saida], work, 2400)
    if rc != 0 or not os.path.exists(pdf):
        print(f"PAROU no motor (ver {log})")
        return 1
    # 6. enxugar
    en = cfg.get("enxugar", {})
    print("enxugar:", enxugar(pdf, en.get("dpi", 170), en.get("qualidade", 66), cfg["documento"].get("metadados_pdf")))
    # 7. validar
    paginas, err = validar_pdf(pdf, resumo, cfg, s)
    resumo["paginas"] = paginas
    print(f"validar: {paginas} páginas · " + ("OK" if not err else f"{len(err)} problema(s)"))
    for x in err:
        print("  ", x)
    if a.ocr:
        passo("ocr", [sys.executable, OCR, os.path.join(saida, "figuras")], work, 2400)
    # 8. checklist
    chk = cfg.get("checklist") or {}
    if chk.get("gerar"):
        xlsx = os.path.join(saida, chk["nome"] + ".xlsx")
        r = CK.gerar_xlsx(ck, xlsx, cfg["obra"], cfg["documento"]["codigo"], cfg["documento"]["revisao"], chk["titulo"])
        rc2, _ = passo("limpar", [sys.executable, LIMPAR, xlsx], work, 300)
        print(f"checklist: {r['linhas']} linhas · {r['projetistas']} projetistas · limpeza código {rc2}")
        resumo["checklist"] = os.path.basename(xlsx)
    json.dump(resumo, open(os.path.join(saida, "resumo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{'RASCUNHO' if pend else 'PRONTO'} · {os.path.basename(pdf)} · {os.path.getsize(pdf) / 1e6:.1f} MB · {paginas} páginas")
    return 1 if err else 4 if pend else 0


if __name__ == "__main__":
    sys.exit(main())
