"""C7 — Dimensionamento de condutores de cobre pela NBR 5410:2004 (tabelas em data/nbr5410-tabelas.yaml).

Critérios, nesta ordem, e a seção adotada é a MAIOR entre eles:
  1. seção mínima (Tab. 47: iluminação 1,5; força 2,5; sinalização/controle 0,5)
  2. capacidade de condução: Iz = I_tab(método, isolação, nº carregados) × f_temperatura (Tab. 40) × f_agrupamento (Tab. 42) ≥ Ib
  3. coordenação com a proteção (5.3.4.1): Iz ≥ In do disjuntor (e aviso se In < Ib)
  4. queda de tensão (6.2.7) com a corrente de projeto Ib:
        ΔV% = k · Ib · L · (R·cosφ + X·senφ) / V · 100
        k = 2 (F+N ou 2F, V = tensão do circuito) | k = √3 (3F e 2F+N, V = tensão de linha)
        R = ρ20·[1 + α(θ − 20)] / S  (θ = 70 °C PVC, 90 °C EPR/XLPE)   X = 0,08 Ω/km (cabos em eletroduto)
  5. motor (6.5.1.3): Ib = In_motor × fator de serviço; partida: ΔV% com Ip = (Ip/In)·Ib ≤ 10 %
Neutro: 6.2.6.2 (= fase até 25 mm² ou circuito mono/bifásico; Tab. 48 só se `neutro_reduzido: true`). PE: Tab. 58.

Uso:
  python nbr5410-dimensionar.py CIRCUITOS.yaml [SAIDA.json]     # lote (lista em `circuitos:`)
  python nbr5410-dimensionar.py --teste
Campos por circuito: nome, potencia_W | corrente_A | cv (motor), tensao_V, sistema (F+N | 2F | 2F+N | 3F | 3F+N),
  fp (0,92), rendimento (motor, 0,85), fator_servico (1,0), ip_in (partida, 6; soft-starter 3), comprimento_m,
  metodo (B1), isolacao (pvc|epr), temperatura_C (30), local (ar|solo), agrupamento (1), linha_agrupamento
  ("1_feixe_eletroduto"), disjuntor_A, tipo (iluminacao|forca|sinalizacao_controle), queda_max_pct (4),
  neutro_reduzido (false), motor (false)
"""
import json, math, os, sys
import yaml

TAB = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "nbr5410-tabelas.yaml")))
SEC = TAB["secoes_mm2"]


def fator(tabela, chave):
    ks = sorted(tabela)
    if chave in tabela: return tabela[chave], False
    menores = [k for k in ks if k <= chave]
    return (tabela[menores[-1]] if menores else tabela[ks[0]]), True


def iz_tab(c, s):
    iso = c.get("isolacao", "pvc"); met = c.get("metodo", "B1"); n = c["_carregados"]
    if met in ("E", "F"):
        t = TAB["tabela_38_pvc_70_EF" if iso == "pvc" else "tabela_39_epr_90_EF"]
        col = t.get(f"{met}_{n}") or t.get(f"{met}_{n}_trifolio")
        return (col or {}).get(s)
    t = TAB["tabela_36_pvc_70" if iso == "pvc" else "tabela_37_epr_90"][met]
    v = t.get(s)
    return v[0 if n == 2 else 1] if v else None


def queda_pct(c, s, i):
    iso = c.get("isolacao", "pvc"); E = TAB["eletricas"]
    th = 70 if iso == "pvc" else 90
    R = E["rho_cu_20"] * (1 + E["alfa_cu"] * (th - 20)) / s
    X = E["reatancia_ohm_km"] / 1000
    fp = c.get("fp", 0.92); sen = math.sqrt(max(0, 1 - fp * fp))
    k = math.sqrt(3) if c["sistema"] in ("3F", "3F+N", "2F+N") else 2
    return k * i * c["comprimento_m"] * (R * fp + X * sen) / c["tensao_V"] * 100


def prox(s_min):
    return next(s for s in SEC if s >= s_min - 1e-9)


def dimensionar(c):
    c = dict(c); avisos = []
    sist = c.get("sistema", "F+N")
    c["_carregados"] = c.get("carregados") or (3 if sist in ("3F", "3F+N", "2F+N") else 2)
    V = c["tensao_V"]
    # corrente de projeto
    if c.get("corrente_A") is not None:
        ib = float(c["corrente_A"])
    elif c.get("cv") is not None:
        p_abs = c["cv"] * 735.5 / c.get("rendimento", 0.85)
        ib = p_abs / ((math.sqrt(3) if sist.startswith("3F") else 1) * V * c.get("fp", 0.85))
        avisos.append("corrente do motor estimada por cv/η/FP — preferir In de placa (conferir)")
    else:
        P = float(c["potencia_W"]); fp = c.get("fp", 0.92)
        ib = P / ((math.sqrt(3) if sist.startswith("3F") else 1) * V * fp)
    if c.get("motor"): ib *= c.get("fator_servico", 1.0)
    # fatores
    tt = TAB["tabela_40_temperatura"][c.get("local", "ar")]["pvc" if c.get("isolacao", "pvc") == "pvc" else "epr"]
    ft, aprox_t = fator(tt, c.get("temperatura_C", 30 if c.get("local", "ar") == "ar" else 20))
    ta = TAB["tabela_42_agrupamento"][c.get("linha_agrupamento", "1_feixe_eletroduto")]
    fa, _ = fator(ta, int(c.get("agrupamento", 1)))
    if aprox_t: avisos.append("temperatura fora da tabela: usado o fator da linha inferior")
    In = c.get("disjuntor_A")
    if In is not None and In < ib: avisos.append(f"disjuntor {In} A menor que Ib {ib:.1f} A (Ib ≤ In violado)")
    lim = c.get("queda_max_pct", TAB["queda_tensao"]["circuito_terminal_max_pct"])
    crit = {}
    crit["seção mínima (Tab. 47)"] = TAB["tabela_47_secao_minima"][c.get("tipo", "forca")]
    for nome, alvo in (("capacidade (Iz ≥ Ib)", ib), ("coordenação (Iz ≥ In, 5.3.4.1)", In)):
        if alvo is None: continue
        s_ok = next((s for s in SEC if iz_tab(c, s) and iz_tab(c, s) * ft * fa >= alvo - 1e-9), None)
        if s_ok is None: avisos.append(f"{nome}: nenhuma seção da tabela atende"); continue
        crit[nome] = s_ok
    s_q = next((s for s in SEC if queda_pct(c, s, ib) <= lim + 1e-9), None)
    if s_q: crit[f"queda de tensão (≤ {lim} %)"] = s_q
    if c.get("motor"):
        ip = c.get("ip_in", 6) * ib
        s_p = next((s for s in SEC if queda_pct(c, s, ip) <= TAB["queda_tensao"]["motor_partida_pct"] + 1e-9), None)
        if s_p: crit["partida do motor (≤ 10 %)"] = s_p
    S = max(crit.values())
    det = [k for k, v in crit.items() if v == S]
    # neutro e PE
    if sist in ("3F",) or sist == "2F":
        N = None
    elif sist == "3F+N" and S > 25 and c.get("neutro_reduzido"):
        N = TAB["neutro"]["tabela_48_reduzido"].get(S, S)
    else:
        N = S
    PE = S if S <= 16 else (16 if S <= 35 else prox(S / 2))
    iz = iz_tab(c, S) * ft * fa
    conferir = False
    t36 = TAB["tabela_36_pvc_70"].get("conferir_secoes_ge", 999); t37 = TAB["tabela_37_epr_90"].get("conferir_secoes_ge", 999)
    if (c.get("isolacao", "pvc") == "pvc" and S >= t36) or (c.get("isolacao") == "epr" and S >= t37) or c.get("metodo") in ("E", "F"):
        conferir = True
    return {"nome": c.get("nome"), "Ib_A": round(ib, 2), "In_A": In, "f_temp": ft, "f_agrup": fa,
            "secao_mm2": S, "neutro_mm2": N, "pe_mm2": PE, "Iz_A": round(iz, 1),
            "queda_pct": round(queda_pct(c, S, ib), 2), "criterios_mm2": crit, "determinante": det,
            "avisos": avisos, "conferir_tabela": conferir}


TESTES = [
    ({"nome": "chuveiro 5500 W 220 V, 20 m, B1, sozinho", "potencia_W": 5500, "fp": 1.0, "tensao_V": 220, "sistema": "2F",
      "comprimento_m": 20, "disjuntor_A": 32, "tipo": "forca"}, 4),
    ({"nome": "chuveiro 5500 W 220 V, 20 m, B1, 2 circuitos no eletroduto", "potencia_W": 5500, "fp": 1.0, "tensao_V": 220,
      "sistema": "2F", "comprimento_m": 20, "disjuntor_A": 32, "agrupamento": 2, "tipo": "forca"}, 6),
    ({"nome": "TUG 1900 W 127 V, 15 m, disj. 20 A", "potencia_W": 1900, "fp": 1.0, "tensao_V": 127, "sistema": "F+N",
      "comprimento_m": 15, "disjuntor_A": 20, "tipo": "forca"}, 2.5),
    ({"nome": "iluminação 825 W 127 V, 15 m, disj. 16 A", "potencia_W": 825, "fp": 1.0, "tensao_V": 127, "sistema": "F+N",
      "comprimento_m": 15, "disjuntor_A": 16, "tipo": "iluminacao"}, 1.5),
    ({"nome": "alimentador apto 45,4 A 2F+N, 15 m, disj. 50 A (tabela do projeto: 10 mm²)", "corrente_A": 45.41,
      "tensao_V": 220, "sistema": "2F+N", "comprimento_m": 15, "disjuntor_A": 50, "queda_max_pct": 2, "tipo": "forca"}, 10),
    ({"nome": "motor 3/4 cv 3F 220 V, 5 m (mínimo de força)", "corrente_A": 3.3, "tensao_V": 220, "sistema": "3F",
      "comprimento_m": 5, "motor": True, "tipo": "forca"}, 2.5),
]


def tabela_txt(res):
    out = []
    for r in res:
        out.append(f"{r['nome']}: Ib {r['Ib_A']} A | S = {r['secao_mm2']:g} mm² (N {r['neutro_mm2']}, PE {r['pe_mm2']:g}) | "
                   f"Iz {r['Iz_A']} A | ΔV {r['queda_pct']} % | determinante: {', '.join(r['determinante'])}"
                   + (f" | AVISOS: {'; '.join(r['avisos'])}" if r["avisos"] else "") + (" | CONFERIR TABELA" if r["conferir_tabela"] else ""))
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--teste":
        ok = 0
        for c, esperado in TESTES:
            r = dimensionar(c); passou = abs(r["secao_mm2"] - esperado) < 1e-9; ok += passou
            print(("OK   " if passou else "FALHA"), f"esperado {esperado:g} mm² →", tabela_txt([r]))
        print(f"{ok}/{len(TESTES)} casos")
        sys.exit(0 if ok == len(TESTES) else 1)
    lote = yaml.safe_load(open(sys.argv[1]))
    res = [dimensionar(c) for c in lote["circuitos"]]
    print(tabela_txt(res))
    if len(sys.argv) > 2: json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
