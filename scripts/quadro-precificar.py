"""Precifica quadros elétricos montados a partir da lista de componentes (BOM) lida no diagrama unifilar.

Método de fabricante de quadros (task precificar-quadro), sobre data/precos-quadros-referencia.yaml:
  material      = (componentes + caixa + barramento + miudezas) × fator de compra do fabricante (+ perdas nas miudezas)
  montagem      = horas (por componente + preparo da caixa + fixas do tipo) × R$/h montador
  ensaio        = horas de ensaio de rotina NBR IEC 61439 (montador + engenharia)
  preço         = (material + montagem + ensaio) × (1 + BDI do fabricante)   [BDI = (1+DI)(1+L)/(1−T) − 1]
  BDI equivalente sobre material = preço ÷ material − 1   (o "BDI de montagem" que o comprador enxerga)

Uso:
  python3 quadro-precificar.py BASE.yaml SAIDA.json BOM.json [BOM2.json ...] [--bdi 0.35] [--rh 52]
         [--calibrar QUADRO=PRECO ...]
BOM normalizado: lista de quadros no formato de templates/brief-bom-quadros.md (decisões de engenharia já aplicadas).
Também aceita a saída do levantamento-quadros.py (formato `quadros-motor/1`, circuitos por quadro): os componentes são
deduzidos dos circuitos (disjuntor de cada circuito, DR, geral, disjuntor motor) e o quadro sai com alerta do que o
unifilar não deu (comando, DPS, contatores). O BOM normalizado continua sendo a entrada de referência.
"""
import json, math, re, sys
import yaml

args = sys.argv[1:]
opt = {}
for flag in ("--bdi", "--rh"):
    if flag in args:
        i = args.index(flag); opt[flag] = args[i + 1]; del args[i:i + 2]
calib = []
if "--calibrar" in args:
    i = args.index("--calibrar"); calib = args[i + 1:]; args = args[:i]
BASE, OUT, BOMS = args[0], args[1], args[2:]
B = yaml.safe_load(open(BASE))
MF = B["margem_fabricante"]; MG = B["montagem"]
FC = float(MF.get("fator_compra_fabricante", 1.0))
PERDAS = 0.05                                   # perdas/sobras de miudezas (fio, terminais, anilhas)
ARRED = 10.0
RH = float(opt.get("--rh", MG["rh"]))
RH_ENG = float(MG.get("rh_engenharia", 120))
BDI = float(opt.get("--bdi", MF["adotada"]))
CM = B["comando"]; MI = B["miudezas"]; BB = B["barramentos"]; CX = B["caixas"]
CABO = {float(k): float(v) for k, v in MI["cabo_flex_m"].items()}
AUTOMATISMO_QTA = 1200.0   # módulo de transferência rede-gerador (supervisão + lógica) — estimativa, confiança baixa

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def tabela(tab, valor, nome, interpola=False):
    """Menor tamanho comercial >= valor; acima do maior, extrapola pelo último trecho (marcado)."""
    pares = sorted((num(k), num(v)) for k, v in tab.items() if num(k) is not None and num(v) is not None)
    if not pares: raise KeyError(nome)
    for i, (k, v) in enumerate(pares):
        if valor <= k + 1e-9:
            if interpola and i > 0 and valor < k:
                k0, v0 = pares[i - 1]; return v0 + (valor - k0) * (v - v0) / (k - k0), f"{nome}[{valor:g} interpolado]"
            return v, f"{nome}[{k:g}]"
    (k1, v1), (k2, v2) = pares[-2], pares[-1]
    return v2 + (valor - k2) * (v2 - v1) / (k2 - k1), f"{nome}[{valor:g} EXTRAPOLADO]"

def unico(chave):
    v = CM[chave]
    return float(v["preco"] if isinstance(v, dict) else v), f"comando.{chave}"

def tab(chave):
    v = CM[chave]
    return v["precos"] if isinstance(v, dict) and "precos" in v else v

def preco_comp(c):
    """(preço unitário de distribuidor, chave da base)."""
    t, p, a = c.get("tipo"), int(c.get("polos") or 1), num(c.get("corrente_A"))
    if c.get("preco_unit") is not None: return float(c["preco_unit"]), "informado (normalização)"
    if t == "disjuntor_din" and (a or 0) > 125: t = "disjuntor_caixa_moldada"
    if t == "disjuntor_din":
        dd = B["disjuntor_din"]
        alta = (num(c.get("icc_kA")) or 0) > 6 or (a or 0) > (63 if p < 3 else 100)
        serie = "curva_C_10kA" if alta else "curva_C_3kA"
        return tabela(dd[serie][f"{p}P"], a or 10, f"disjuntor_din.{serie}.{p}P")
    if t == "disjuntor_caixa_moldada": return tabela(B["disjuntor_caixa_moldada"]["3P"], a or 100, "disjuntor_caixa_moldada.3P")
    if t in ("idr", "dr"):
        pp = "2P" if p <= 2 else "4P"; return tabela(B["idr"][pp], a or 40, f"idr.{pp}")
    if t == "dps":
        cl = str(c.get("classe", "II")).upper().replace(" ", "")
        k = "classe_I_II_12_5kA" if cl in ("I", "I+II", "I/II") else ("classe_II_40kA" if (num(c.get("ka")) or 20) > 20 else "classe_II_20kA")
        return float(B["dps"][k]), f"dps.{k}"
    if t == "contator":
        if (a or 9) > 95 and "contator_alta_corrente" in CM: return tabela(tab("contator_alta_corrente"), a, "comando.contator_alta_corrente")
        return tabela(CM["contator"], a or 9, "comando.contator")
    if t in ("rele_termico", "disjuntor_motor", "seccionadora_fusivel_nh", "fusivel_nh"):
        return tabela(CM[t], a or 10, f"comando.{t}")
    if t == "seccionadora":
        if (a or 63) <= 125: return tabela(CM["seccionadora_rotativa"], a or 63, "comando.seccionadora_rotativa")
        return tabela(CM["seccionadora_fusivel_nh"], a, "comando.seccionadora_fusivel_nh")
    if t == "soft_starter": return tabela(CM["soft_starter"], num(c.get("potencia_cv")) or 5, "comando.soft_starter")
    if t == "transformador_comando": return tabela(CM["transformador_comando_por_VA"], num(c.get("va")) or 150, "comando.transformador_comando_por_VA")
    if t == "chave_transferencia":
        if c.get("construcao") == "ats": return tabela(CM["chave_transferencia"], a or 100, "comando.chave_transferencia (ATS)", interpola=True)
        u, k = (tabela(tab("contator_alta_corrente"), a, "comando.contator_alta_corrente")
                if (a or 100) > 95 and "contator_alta_corrente" in CM else tabela(CM["contator"], a or 100, "comando.contator"))
        aut = unico("controlador_transferencia_automatica")[0] if "controlador_transferencia_automatica" in CM else AUTOMATISMO_QTA
        v = 2 * u + float(CM["intertravamento_mecanico"]) + float(CM["rele_falta_fase"]) + 2 * float(CM["temporizador"]) + 150 + aut
        return v, f"QTA a contatores: 2×{k} + intertravamento + falta de fase + 2 temporizadores + relés aux. + automatismo"
    alias = {"rele_falta_fase": "rele_falta_fase", "rele_nivel": "rele_nivel", "temporizador": "temporizador",
             "alternador": "alternador", "botoeira": "botoeira", "sinaleiro": "sinaleiro", "chave_seletora": "chave_seletora",
             "fusivel": "fusivel_comando", "multimedidor": "multimedidor", "tc": "tc", "horimetro": "horimetro",
             "voltimetro": "voltimetro", "amperimetro": "amperimetro", "seccionadora_unipolar_nh": "seccionadora_unipolar_nh",
             "sirene": "sirene_buzzer_22mm", "chave_2_posicoes": "chave_2_posicoes_22mm", "medidor": "multimedidor"}
    if t in alias: return unico(alias[t])
    if t == "borne": return float(MI["borne"]), "miudezas.borne"
    if t == "regua_neutro": return float(BB["regua_neutro_terra"][12]), "barramentos.regua_neutro_terra[12]"
    if t == "barreira":
        k = "barreira_policarbonato_R_m2" if "barreira_policarbonato_R_m2" in MI else "barreira_policarbonato_m2"
        return float(MI[k]), f"miudezas.{k}"
    if t == "identificacao": return float(MI["plaqueta"]), "miudezas.plaqueta"
    raise KeyError(f"sem preço para tipo '{t}'")

PORTA = {"botoeira", "sinaleiro", "chave_seletora", "chave_2_posicoes", "sirene"}
COMANDO = {"contator", "rele_termico", "disjuntor_motor", "rele_nivel", "rele_falta_fase", "temporizador", "alternador",
           "transformador_comando", "fusivel", "tc", "horimetro", "seccionadora", "seccionadora_fusivel_nh",
           "seccionadora_unipolar_nh", "fusivel_nh"}
DIN = {"disjuntor_din", "idr", "dr", "dps"}

def horas_comp(c):
    t, q, p, a = c.get("tipo"), float(c.get("qtd") or 1), int(c.get("polos") or 1), num(c.get("corrente_A")) or 0
    if t == "disjuntor_din" and a > 125: t = "disjuntor_caixa_moldada"
    if t in DIN: return q * MG["h_por_polo_din"] * (p if t != "dps" else 1)
    if t == "disjuntor_caixa_moldada": return q * MG["h_por_caixa_moldada"] * (1.6 if a > 250 else 1.0)
    if t in PORTA: return q * MG["h_item_de_porta"]
    if t == "borne": return q * MG["h_borne"]
    if t == "soft_starter": return q * MG["h_soft_starter"]
    if t == "multimedidor": return q * MG["h_multimedidor_com_3tc"]
    if t == "chave_transferencia": return q * MG["h_ats_motorizada"]
    if t in COMANDO: return q * MG["h_por_componente_comando"]
    return 0.0

def reserva_nbr5410(n_circ):
    """NBR 5410 6.5.4.7 — espaço reserva mínimo em quadros de distribuição (em circuitos/módulos)."""
    if n_circ <= 6: return 2
    if n_circ <= 12: return 3
    if n_circ <= 30: return 4
    return math.ceil(0.15 * n_circ)

def modulos(c):
    t, p, q, a = c.get("tipo"), int(c.get("polos") or 1), float(c.get("qtd") or 1), num(c.get("corrente_A")) or 0
    if t == "disjuntor_din" and a <= 125: return p * q * (1.5 if a > 63 else 1)
    if t in ("idr", "dr"): return (2 if p <= 2 else 4) * q
    if t == "dps": return q
    return 0

def caixa(q, mods, n_cmd, n_porta, geral_A, n_cm, tipo):
    cmd = CX["armario_sobrepor"]
    dims = [(k, [float(x) for x in k.split("x")]) for k in cmd]
    dim = str(q.get("dimensoes") or "")
    m = re.findall(r"(\d+[,.]?\d*)\s*[xX×]\s*(\d+[,.]?\d*)", dim)
    if m:
        h, w = [float(v.replace(",", ".")) for v in m[0]]
        if h < 10: h, w = h * 1000, w * 1000
        if h >= 1500 or w >= 1300:
            return float(CX["auto_sustentavel"]["2000x800x600"]), "auto_sustentavel[2000x800x600]", "autoportante", max(h, w)
        for k, (hh, ww, _) in dims:
            if hh >= h and ww >= w: return float(cmd[k]), f"armario_sobrepor[{k}]", "armario", ww
    if n_cm or n_cmd >= 3 or tipo in ("comando_bomba", "qta", "geral"):
        # tamanho mínimo pela corrente do geral (dissipação, raio de curvatura dos cabos de entrada, caixa moldada)
        minimo = 0 if geral_A <= 63 else 600 * 400 if geral_A <= 125 else 800 * 600 if geral_A <= 250 else 1200 * 800
        n_ss = sum(float(c.get("qtd") or 1) for c in q["componentes"] if c.get("tipo") in ("soft_starter", "inversor"))
        if n_ss: minimo = max(minimo, 600 * 400 if n_ss < 2 else 700 * 500)   # dissipação e espaço do soft-starter
        # placa: área ocupada / 40% de ocupação
        area = mods * 18 * 90 + n_cmd * 55 * 120 + n_cm * (140 if geral_A <= 250 else 210) * 260 + n_porta * 0
        need = area / 0.40
        if geral_A > 630:
            return float(CX["auto_sustentavel"]["2000x800x600"]), "auto_sustentavel[2000x800x600]", "autoportante", 800
        for k, (hh, ww, _) in dims:
            if hh * ww >= max(need, minimo) and (geral_A <= 250 or hh >= 1000):
                return float(cmd[k]), f"armario_sobrepor[{k}]", "armario", ww
        k = list(cmd)[-1]; return float(cmd[k]), f"armario_sobrepor[{k}]", "armario", dims[-1][1][1]
    fam = "sobrepor_din" if "sobrepor" in str(q.get("instalacao", "")).lower() else "embutir_din"
    tab = {k: v["com_barramento"] for k, v in CX[fam].items()}
    esp = re.findall(r"(\d+)\s*M[ÓO]DULOS", (dim + " " + str(q.get("instalacao", ""))).upper())
    if esp:                                         # o projeto especifica o quadro: o fabricante entrega o especificado
        mods = int(esp[0])
    for k in sorted(tab, key=lambda x: int(x)):
        if int(k) >= mods: return float(tab[k]), f"{fam}.com_barramento[{k}]", "din", int(k)
    return float(cmd["1000x800x300"]), "armario_sobrepor[1000x800x300] (>72 módulos)", "armario", 800

def barramento(geral_A, largura_mm, polos_din, tipo_cx):
    if tipo_cx == "din": return 0.0, "incluído na caixa (com barramento)", 0.0
    if geral_A <= 63 or tipo_cx == "armario" and geral_A <= 100 and polos_din:
        v = float(BB["pente_trifasico_12p"]) * max(1, math.ceil(polos_din / 12)) + 2 * float(BB["regua_neutro_terra"][12])
        return v, f"pente trifásico × {max(1, math.ceil(polos_din / 12))} + réguas de neutro/terra", 0.0
    if geral_A <= 100: barra = "3/4x1/8"
    elif geral_A <= 160: barra = "1x1/8"
    elif geral_A <= 250: barra = "1x1/4"
    elif geral_A <= 630: barra = "2x1/4"
    else: barra = "80x10mm"
    n = 2 if geral_A > 1600 else 1
    metros = (4 * n + 1) * (largura_mm / 1000.0 * 0.9)          # 3F + N (n por fase) + PE
    iso = int(math.ceil(metros / 0.4))
    v = metros * float(BB["barra_m"][barra]) + iso * float(BB["isolador"])
    return v, f"barra cobre {barra} × {metros:.2f} m (3F+N+PE) + {iso} isoladores", metros

def precifica(q):
    linhas, comp = [], 0.0
    polos_din = n_cmd = n_cm = n_porta = n_bornes = 0
    geral_A = n_circ = 0
    for c in q["componentes"]:
        qtd = float(c.get("qtd") or 1)
        try:
            u, chave = preco_comp(c)
        except KeyError as e:
            linhas.append({"componente": c.get("literal") or c.get("tipo"), "tipo": c.get("tipo"), "qtd": qtd,
                           "unit": None, "total": 0, "chave": f"SEM PREÇO: {e}"}); continue
        linhas.append({"componente": c.get("literal") or c.get("funcao") or c.get("tipo"), "funcao": c.get("funcao"),
                       "tipo": c.get("tipo"), "polos": c.get("polos"), "corrente_A": c.get("corrente_A"),
                       "qtd": qtd, "unit": round(u, 2), "total": round(u * qtd, 2), "chave": chave})
        comp += u * qtd
        t, a = c.get("tipo"), num(c.get("corrente_A")) or 0
        if t == "disjuntor_din" and a <= 125: polos_din += int(c.get("polos") or 1) * qtd
        if t == "disjuntor_caixa_moldada" or (t == "disjuntor_din" and a > 125): n_cm += qtd
        if t in COMANDO or t in ("soft_starter", "chave_transferencia", "multimedidor"): n_cmd += qtd
        if t in PORTA: n_porta += qtd
        if t == "borne": n_bornes += qtd
        if str(c.get("funcao", "")).lower().startswith("geral"): geral_A = max(geral_A, a)
        if t in ("disjuntor_din", "disjuntor_caixa_moldada") and not str(c.get("funcao", "")).lower().startswith(("geral", "reserva")):
            n_circ += qtd
    geral_A = max(geral_A, num((q.get("barramento") or {}).get("corrente_A")) or 0)
    if not geral_A:
        geral_A = max([num(c.get("corrente_A")) or 0 for c in q["componentes"]
                       if c.get("tipo") in ("disjuntor_din", "disjuntor_caixa_moldada", "seccionadora", "disjuntor_motor",
                                            "chave_transferencia", "seccionadora_fusivel_nh")] or [0])
    tipo = q.get("tipo_quadro") or ("geral" if n_cm else "apartamento" if q["quadro"].startswith("QD-TIPO") else
                                    "comando_bomba" if n_cmd >= 3 else "distribuicao")
    mods = sum(modulos(c) for c in q["componentes"])
    desenhada = float(q.get("espacos_reserva") or 0) + sum(float(c.get("qtd") or 1) * int(c.get("polos") or 1)
                                                         for c in q["componentes"] if "reserva" in str(c.get("funcao", "")).lower())
    res = max(0, reserva_nbr5410(n_circ) - desenhada) if tipo not in ("comando_bomba", "qta") else 0
    mods_cx = mods + res + (float(q.get("espacos_reserva") or 0))
    cx_u, cx_k, cx_t, larg = caixa(q, mods_cx, n_cmd, n_porta, geral_A, n_cm, tipo)
    bar_v, bar_k, bar_m = barramento(geral_A, larg, polos_din, cx_t)
    # miudezas: fiação interna, terminais, identificação, trilho/canaleta, bornes de saída, plaqueta e porta-documento
    fio_2_5 = polos_din * 0.6 + n_cmd * 2.5 + n_porta * 1.5
    fio_10 = n_cm * 1.5 if geral_A <= 250 else 0
    canaleta = 0.5 if cx_t == "din" else (2.0 if cx_t == "armario" else 6.0)
    trilho = 0.5 if cx_t == "din" else (1.5 if cx_t == "armario" else 4.0)
    miud = (fio_2_5 * CABO[2.5] + fio_10 * CABO[10.0]
            + (polos_din * 2 + n_cmd * 6 + n_porta * 2) * MI["terminal_un"]
            + (n_circ + n_cmd + n_porta) * MI["identificacao_por_circuito"]
            + trilho * MI["trilho_din_m"] + canaleta * MI["canaleta_m"]
            + MI["plaqueta"]
            + (MI["porta_documento"] + MI["fechadura"] if cx_t != "din" else 0))
    miud *= (1 + PERDAS)
    material_dist = comp + cx_u + bar_v + miud
    material = material_dist * FC
    # horas
    h_comp = sum(horas_comp(c) for c in q["componentes"])
    # preparo da caixa (furação, placa, porta, aterramento da porta) — critério interno do motor
    if cx_t == "din": h_cx = 1.0 if mods_cx <= 24 else 2.0
    elif cx_t == "armario": h_cx = 2.5 if any(x in cx_k for x in ("400x300", "500x400", "600x400")) else 5.0
    else: h_cx = 12.0
    h_fix = float(MG["h_fixa"][tipo])
    h_bar = bar_m * MG["h_barramento_fabricado_m"]
    horas = h_comp + h_cx + h_fix + h_bar
    ensaio = float(MG["ensaio_documentacao_por_tipo"][tipo]) * (2.0 if cx_t == "autoportante" else 1.0)
    mont = horas * RH
    custo = material + mont + ensaio
    preco = math.ceil(custo * (1 + BDI) / ARRED) * ARRED
    return {"quadro": q["quadro"], "tipo_quadro": tipo, "linhas": linhas,
            "alertas": q.get("alertas", []),
            "resumo": {"componentes": round(comp, 2), "caixa": round(cx_u, 2), "caixa_ref": cx_k, "modulos": mods,
                       "reserva_nbr5410": res, "barramento": round(bar_v, 2), "barramento_ref": bar_k,
                       "miudezas": round(miud, 2), "material_distribuidor": round(material_dist, 2),
                       "fator_compra": FC, "material": round(material, 2),
                       "horas": {"componentes": round(h_comp, 2), "caixa": h_cx, "fixas": h_fix, "barramento": round(h_bar, 2),
                                 "total": round(horas, 2)},
                       "montagem": round(mont, 2), "ensaio": round(ensaio, 2), "custo_direto": round(custo, 2),
                       "bdi_fabricante": BDI, "preco": preco,
                       "bdi_equivalente_sobre_material": round(preco / material - 1, 3) if material else None},
            "sem_preco": [l["chave"] for l in linhas if l["unit"] is None]}

def de_formato_unico(d):
    """Saída do levantamento-quadros.py (quadros → circuitos) → BOM no formato do brief. Cada componente deduzido leva
    `inferencia` quando o polo ou a corrente vêm de convenção, não do desenho."""
    out = []
    for q in d["quadros"]:
        cs = q.get("circuitos") or []
        if not cs:
            print(f'{q["quadro"]:<15}sem circuitos lidos — fora do preço')
            continue
        letras = set("".join(c.get("fases") or "" for c in cs))
        comp, alertas = [], ["componentes deduzidos dos circuitos lidos no unifilar (levantamento-quadros.py); comando, "
                             "DPS, contatores e barramento não vêm do leitor — conferir com o desenho"] + q.get("avisos", [])
        g = q.get("geral") or {}
        if g.get("disjuntor_A"):
            comp.append({"tipo": "disjuntor_din", "polos": max(2, len(letras)) if letras else 3, "corrente_A": g["disjuntor_A"],
                         "qtd": 1, "funcao": "geral", "literal": g.get("literal"),
                         "inferencia": "polos = nº de fases usadas pelos circuitos"})
        else:
            alertas.append("disjuntor geral não lido: o motor usa a maior corrente do quadro")
        for dr in q.get("drs", []):
            sob = [c for c in cs if c.get("dr") == dr["id"]]
            if not dr.get("corrente_A") or not sob:
                continue
            fs = set("".join(c.get("fases") or "" for c in sob))
            comp.append({"tipo": "idr", "polos": 2 if len(fs) <= 1 or dr.get("posicao") in ("circuito", "ramal")
                         and max(c.get("polos") or 1 for c in sob) <= 2 else 4, "corrente_A": dr["corrente_A"],
                         "sensibilidade_mA": dr.get("sensibilidade_mA"), "qtd": 1,
                         "funcao": "DR geral" if dr.get("posicao") == "barramento" else "DR do circuito", "literal": dr.get("literal"),
                         "inferencia": "polos pelas fases dos circuitos abaixo do DR (2P com neutro; 4P se mais de uma fase)"})
        grupos, esp = {}, 0
        for c in cs:
            if c.get("reserva") and not c.get("disjuntor_A"):
                esp += 1
                continue
            if not c.get("disjuntor_A"):
                alertas.append(f'circuito {c["n"]} sem disjuntor lido — fora do preço')
                continue
            t = c.get("tipo_protecao") or "disjuntor_din"
            k = (t, int(c.get("polos") or 1), c["disjuntor_A"], "reserva" if c.get("reserva") else "circuito")
            grupos.setdefault(k, []).append(str(c["n"]))
        for (t, p, a, f), ns in grupos.items():
            comp.append({"tipo": t, "polos": p, "corrente_A": a, "qtd": len(ns),
                         "funcao": "reserva" if f == "reserva" else f'circuitos {", ".join(ns)}'})
        nota = q.get("nota") or {}
        so_motor = all(c.get("tipo_protecao") == "disjuntor_motor" for c in cs)
        out.append({"quadro": q["quadro"], "prancha": q.get("prancha"), "componentes": comp, "espacos_reserva": esp,
                    "instalacao": nota.get("instalacao"), "dimensoes": nota.get("dimensoes"),
                    "tipo_quadro": "comando_bomba" if so_motor else None, "alertas": alertas})
    return out

def carrega(f):
    d = json.load(open(f))
    return de_formato_unico(d) if isinstance(d, dict) and str(d.get("formato", "")).startswith("quadros-motor") else d

if __name__ == "__main__":
    quadros = [precifica(q) for f in BOMS for q in carrega(f)]
    out = {"base": BASE, "bdi_fabricante": BDI, "rh": RH, "fator_compra": FC, "quadros": quadros}
    if calib:
        out["calibracao"] = []
        for c in calib:
            nome, alvo = c.split("="); alvo = float(alvo)
            r = next((x for x in quadros if x["quadro"] == nome), None)
            if r: out["calibracao"].append({"quadro": nome, "referencia": alvo, "motor": r["resumo"]["preco"],
                                            "razao": round(r["resumo"]["preco"] / alvo, 3)})
    json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
    for r in quadros:
        s = r["resumo"]
        print(f'{r["quadro"]:<15}{r["tipo_quadro"]:<14}comp {s["componentes"]:>9,.0f} cx {s["caixa"]:>6,.0f} bar {s["barramento"]:>6,.0f}'
              f' miu {s["miudezas"]:>5,.0f} | mat {s["material"]:>9,.0f} | {s["horas"]["total"]:>5.1f}h {s["montagem"]:>6,.0f}'
              f' ens {s["ensaio"]:>5,.0f} | PREÇO {s["preco"]:>9,.0f} | BDIeq {s["bdi_equivalente_sobre_material"]:.2f}  {s["caixa_ref"]}'
              + (f'  SEM PREÇO {r["sem_preco"]}' if r["sem_preco"] else ""))
    for c in out.get("calibracao", []): print("CALIBRAÇÃO", c)
