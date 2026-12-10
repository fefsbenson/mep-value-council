# -*- coding: utf-8 -*-
"""eletrica_portoes — PORTÕES BLOQUEANTES do *projetar-eletrica (padrão-ouro R07; R43.1–R43.52).

Um comando roda todas as conferências sobre os ARQUIVOS GERADOS (DXF/PDF/JSON) e grava o relatório aprovado/reprovado.
Nenhuma entrega sai com portão vermelho (código de saída 1). Atenção (amarelo) não bloqueia, mas vai para a mensagem.

Uso, na pasta eletrico/ do projeto:
    python3 <squad>/scripts/eletrica_portoes.py            → revisao-{REV}/portoes-{REV}.md e .json
A revisão, o PDF único, o memorial, os equipamentos e as conferências do projeto vêm de projeto-eletrica.json.
"""
import json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import eletrica_conferir as EC        # noqa: E402
import eletrica_entrada as EN          # noqa: E402

br = lambda v, d=0: (f"{v:,.{d}f}").replace(",", "X").replace(".", ",").replace("X", ".")


def rodar(pasta="."):
    os.chdir(pasta)
    pj = json.load(open("projeto-eletrica.json", encoding="utf-8"))
    REV = pj["revisao"]
    saida = f"F7-desenho/{REV}"
    P = []                                                # (código, nome, situação, detalhe); situação: ok | atencao | falha

    def portao(cod, nome, ok, det, atencao=False):
        P.append((cod, nome, "ok" if ok else ("atencao" if atencao else "falha"), det))

    # P00 · entrada mínima (antes de desenhar)
    if os.path.exists("entrada-projeto.yaml"):
        falt = EN.conferir("entrada-projeto.yaml")
        portao("P00", "Entrada mínima (insumos e perguntas antes da F1)", not falt, f"itens bloqueantes em aberto: {falt or 0}")
    else:
        portao("P00", "Entrada mínima (insumos e perguntas antes da F1)", False, "entrada-projeto.yaml ausente")
    # conferências do projeto (dependem da planta do cliente): rodadas aqui, julgadas pelo JSON que gravam
    for nome_c, c in pj.get("conferencias_projeto", {}).items():
        r = subprocess.run(os.path.expanduser(c["cmd"]), shell=True, capture_output=True, text=True)
        if r.returncode:
            portao("P--", f"conferência do projeto: {nome_c}", False, f"falhou: {r.stderr[-300:]}")
    cp = pj.get("conferencias_projeto", {})
    if "folha_pontos" in cp:
        j = json.load(open(cp["folha_pontos"]["json"].format(rev=REV)))
        portao("P01", "Pontos × folha de pontos do cliente (dois sentidos)", not j.get("nao_explicado"),
               f"falta {len(j['falta_no_projeto'])} · sobra {len(j['sobra_no_projeto'])} · removido presente {len(j['removido_mas_presente'])} · "
               f"sem decisão registrada: {j.get('nao_explicado')}")
        portao("P02", "Símbolo e conjuntos × texto do original × material", not j["tipo_conjuntos"] and not j["conjuntos_sem_literal"],
               f"{j['conjuntos']} conjuntos · divergências {len(j['tipo_conjuntos'])} · sem literal {j['conjuntos_sem_literal']}")
    else:
        portao("P01", "Pontos × folha de pontos do cliente", False, "conferência do projeto não configurada")
    if "geoloc" in cp:
        g = json.load(open(cp["geoloc"]["json"].format(rev=REV)))
        ok = g["a_1cm_da_face"] == g["pontos_na_parede"] and g["rotacao_ate_2graus"] == g["pontos_na_parede"] and not g["simbolos_sobrepostos"]
        portao("P03", "Geolocalização e rotação na face da parede", ok,
               f"{g['a_1cm_da_face']}/{g['pontos_na_parede']} a ≤ 1 cm · rotação ≤ 2° {g['rotacao_ate_2graus']} · sobrepostos {g['simbolos_sobrepostos']}")
    # ferramenta: marcas, pontos, letras, sobreposição
    os.chdir("F7-desenho")
    sys.path.insert(0, os.getcwd())
    import eletrica_folhas as EF
    import dados_desenho as D
    EF.configurar(D)
    c = EC.conferir(D, REV)
    m = c["marcas"]
    portao("P04", "Marcas × enfiação (F5) e trechos com bloco de marcas", not m["divergencias"] and not m["sem_bloco_na_el01"]
           and not m["detalhe_diferente_da_el01"] and not m["neutro_n2_errado"] and c["tracos"]["desenhados"] == c["tracos"]["esperados"],
           f"{m['com_marcas']} blocos · divergências {len(m['divergencias'])} · sem bloco {m['sem_bloco_na_el01']} · detalhe ≠ planta {m['detalhe_diferente_da_el01']} · traços {c['tracos']['desenhados']}")
    portao("P05", "Pontos da F1 desenhados e letra de todo ponto de luz num interruptor",
           not c["pontos"]["faltam"] and not c["luz"]["letras_sem_interruptor"],
           f"pontos {c['pontos']['presentes']}/{c['pontos']['total']} · letras sem interruptor {c['luz']['letras_sem_interruptor']}")
    sob = {n: len(v["sobreposicoes"]) for n, v in c["sobreposicao"].items()}
    portao("P06", "Sobreposição de texto em todas as folhas", not any(sob.values()), str(sob))
    ct = EC.conferir_cotas(D, REV)
    log = json.load(open(f"{REV}/el01_log.json"))
    forc = log.get("cotas", {}).get("forcadas", [])
    portao("P07", "Cotas de locação (EL-06)", not ct["faltam"] and not ct["teto_sem_x_e_y"] and not ct["cruzam_base"]
           and not ct["paralelas_a_menos_de_4mm"] and not forc,
           f"{ct['com_cota']}/{ct['alvos']} · cruzam a base {ct['cruzam_base']} · paralelas < 4 mm {ct['paralelas_a_menos_de_4mm']} · forçadas {forc}")
    e8, e5 = EC.conferir_trechos(REV)
    portao("P08", "EL-08 × EL-05 (etiquetas de trecho)", e8 == e5 and len(e8) > 0, f"{len(e8)} = {len(e5)}" if e8 == e5 else f"só EL-08 {sorted(e8 - e5)} · só EL-05 {sorted(e5 - e8)}")
    nm_a = "EL-01A" if os.path.exists(f"{REV}/EL-01A.dxf") else "EL-01"
    n_l, cruz = EC.conferir_chamadas_g1(f"{REV}/{nm_a}.dxf")
    g1 = log.get("g1", {}); xn = log.get("xn", {})
    portao("P09", "Texto do original: chamada sem cruzar eletroduto (no DXF), sem falha, xN fora do símbolo",
           not cruz and not g1.get("falha") and not xn.get("sobre_simbolo"),
           f"{n_l} chamadas, {len(cruz)} cruzando · G1 nas 3 regras {g1.get('ok')}/{g1.get('total')} · chamada > 10 mm {g1.get('longa')} · "
           f"no detalhe {g1.get('no_detalhe', 0)} · na lista {g1.get('na_lista', 0)} · falha {g1.get('falha')} · xN sobre símbolo {xn.get('sobre_simbolo')}")
    meta = pj.get("metas", {}).get("g1_nas_regras_min_pct", 60)
    pct = 100 * (g1.get("ok", 0) / max(1, g1.get("total", 1)))
    portao("P09b", f"Meta: texto do original nas 3 regras ≥ {meta} %", pct >= meta, f"{pct:.0f} %", atencao=True)
    longas = {k: v for k, v in log.get("chamadas_mm", {}).items() if v > 12.01}
    trecho_reg = {}
    for k, e in list(D.ROT.items()) + list(EF.ROT_LUM.items()):
        if k == "_hubs":
            continue
        pm = EF.CAD.ponto_medio([tuple(p) for p in e["path"]]) if e["path"][0] != e["path"][-1] else tuple(e["path"][0])
        for letra, tit, (x0, y0, x1, y1), pos in getattr(D, "DETALHES_REG", []):
            if x0 <= pm[0] <= x1 and y0 <= pm[1] <= y1:
                trecho_reg[k] = letra
    fora_det = {k: v for k, v in longas.items() if k not in trecho_reg}
    portao("P10", "Chamadas de marcas > 12 mm só em área com detalhe 1:20", not fora_det,
           f"{len(longas)} acima de 12 mm · fora de área detalhada: {fora_det}", atencao=True)
    pdfs = sorted(f"{REV}/{x}" for x in os.listdir(REV) if re.fullmatch(r"EL-0\d[AB]?\.pdf", x))
    lg = EC.conferir_logo(pdfs) if pj.get("logo") else []
    portao("P11", "Logotipo dentro do carimbo (todas as folhas)", all(x[1] for x in lg) if pj.get("logo") else True,
           f"{sum(1 for x in lg if x[1])}/{len(lg)}" if pj.get("logo") else "sem logotipo no projeto (carimbo neutro)")
    rr = EC.conferir_referencias(REV)
    portao("P12", "Referências cruzadas (folhas, balões, listas, detalhe)", not rr, f"quebradas: {rr}")
    os.chdir("..")
    # rede
    sys.path.insert(0, os.getcwd())
    import f3_circuitos as F3, f4_dimensionamento as F4, f5_infra as F5
    ach, res = EC.auditar_rede(F5, F3, F4, json.load(open("f6_quadro.json")), json.load(open("f5_rotas.json")), EF.ROT_LUM, D.GRUPO_LUM)
    abertos = [a for a in ach if not a[0].endswith("-ok")]
    portao("P13", "Auditoria da rede (árvore, circuitos, 220/127 V, comandos, DR, agrupamento)", not abertos and res["arvore"],
           f"{res['trechos']} trechos · árvore {res['arvore']} · divergências F5 {res['divergencias_f5']} · achados {abertos}")
    # entrega
    mem_pdf = f"{pj['memorial']['arquivo']}.pdf"; mem_md = f"{pj['memorial']['arquivo']}.md"
    cru = EC.markdown_cru(mem_pdf) if os.path.exists(mem_pdf) else ["memorial ausente"]
    portao("P14", "Memorial sem markdown cru", not cru, f"{cru[:3]}")
    txt = subprocess.run(["pdftotext", pj["pdf_unico"], "-"], capture_output=True, text=True).stdout if os.path.exists(pj["pdf_unico"]) else ""
    md = open(mem_md, encoding="utf-8").read() if os.path.exists(mem_md) else ""
    faltam = [e["modelo"] for e in pj.get("equipamentos", []) if e["modelo"] not in md]
    proib = {n: len(re.findall(re.escape(n), txt, re.I)) for n in pj.get("nao_usar", [])}
    portao("P15", "Equipamentos × proposta do fornecedor (modelo no memorial, descartados fora do PDF único)",
           bool(txt) and not faltam and not any(proib.values()), f"modelos ausentes {faltam} · descartados no PDF {proib}")
    q = json.load(open("f6_quadro.json"))
    t = q["totais"]; de = t["demanda"]
    nums = [br(t["va_total"]), br(de["va"]) if "va" in de else "?", br(de.get("pct_geral", 0), 1)]
    portao("P16", "Memorial × cálculo (carga instalada, demanda e % do geral)", all(n in md for n in nums), f"procurados no memorial: {nums}")
    n_folhas = len(pdfs)
    pg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pj["pdf_unico"]], capture_output=True, text=True).stdout or "Pages: 0").group(1)) if txt else 0
    folhas_txt = [os.path.basename(p)[:-4] for p in pdfs]
    portao("P17", "PDF único com todas as folhas e o memorial; lista de desenhos do memorial", pg > n_folhas and all(f in md for f in folhas_txt),
           f"{pg} páginas · {n_folhas} folhas · folhas fora da lista do memorial: {[f for f in folhas_txt if f not in md]}")
    # relatório
    verm = [p for p in P if p[2] == "falha"]; amar = [p for p in P if p[2] == "atencao"]
    os.makedirs(f"revisao-{REV}", exist_ok=True)
    simb = {"ok": "APROVADO", "atencao": "ATENÇÃO", "falha": "REPROVADO"}
    linhas = [f"# Portões · {pj.get('obra', '')} · {REV}", "",
              f"**Resultado: {'REPROVADO — não entregar' if verm else 'APROVADO'}** · {len(P) - len(verm) - len(amar)} aprovados · "
              f"{len(amar)} em atenção · {len(verm)} reprovados", "", "| Portão | Conferência | Situação | Detalhe |", "|---|---|---|---|"]
    linhas += [f"| {c_} | {n_} | {simb[s_]} | {d_.replace('|', '/')[:300]} |" for c_, n_, s_, d_ in P]
    open(f"revisao-{REV}/portoes-{REV}.md", "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    json.dump(dict(revisao=REV, aprovado=not verm, portoes=P), open(f"revisao-{REV}/portoes-{REV}.json", "w"), ensure_ascii=False, indent=1)
    print("\n".join(linhas))
    return not verm


if __name__ == "__main__":
    sys.exit(0 if rodar(sys.argv[1] if len(sys.argv) > 1 else ".") else 1)
