"""Dados FICTÍCIOS para o teste de fumaça (apartamento inventado). Nada aqui vem de obra real."""

OBRA = "Apartamento Exemplo 101 · Rua Exemplo, 100 · Cidade/UF"

CIRCUITOS = [
    dict(n=1, descricao="Iluminação", va=900, tensao=127, fases="A", ib=7.1, disjuntor="C10 1P", secao_F=1.5, dv_pct=2.10, dr="IDR-AC"),
    dict(n=2, descricao="TUG sala e quartos", va=1200, tensao=127, fases="B", ib=9.4, disjuntor="C16 1P", secao_F=2.5, dv_pct=1.80, dr="IDR-AC"),
    dict(n=3, descricao="TUE forno elétrico", va=2500, tensao=220, fases="AC", ib=11.4, disjuntor="C16 2P", secao_F=2.5, dv_pct=1.30, dr="DR-A"),
    dict(n=4, descricao="TUE ar-condicionado 24k", va=2400, tensao=220, fases="BC", ib=10.9, disjuntor="C20 2P", secao_F=2.5, dv_pct=2.00, dr="DR-A"),
]

MD = """# Memorial descritivo — EXEMPLO FICTÍCIO

**Apartamento Exemplo 101** · dados inventados para testar a geração do memorial.

## 1. Objeto

Instalações elétricas de baixa tensão de um apartamento fictício: 4 circuitos, quadro existente, demanda pelo método da
concessionária. Nenhum número aqui vem de obra real.

## 2. Circuitos

| Nº | Circuito | VA | V | Disjuntor | Seção (mm²) |
|---|---|---|---|---|---|
| 01 | Iluminação | 900 | 127 | C10 1P | 1,5 |
| 02 | TUG sala e quartos | 1.200 | 127 | C16 1P | 2,5 |
| 03 | TUE forno elétrico | 2.500 | 220 | C16 2P | 2,5 |
| 04 | TUE ar-condicionado 24k | 2.400 | 220 | C20 2P | 2,5 |

## 3. Demanda

$$ D = a + d + f = 2.100 × 0,52 + 2.500 × 0,70 + 2.400 × 1,00 = 5.242 VA

- Carga instalada: **7.000 VA**.
- Demanda: **5.242 VA** — abaixo do disjuntor geral (premissa do exemplo).
"""

META = dict(titulo="Memorial descritivo — EXEMPLO FICTÍCIO", obra=OBRA, rev_data="Revisão R00 · 01/01/2026",
            capa_titulo=("Memorial descritivo", "exemplo fictício"), capa_sub="Instalações elétricas (NBR 5410:2004)",
            capa_sub2="Teste de fumaça do pacote", capa=[("Obra", OBRA), ("Cliente", "Cliente Exemplo"), ("Revisão", "R00")],
            assinatura_texto="Documento de teste, sem valor técnico.", empresa="Empresa Exemplo Engenharia",
            rt="Responsável Técnico Exemplo", registro="CREA-UF 0000000000", art="", logo=None)

CONDUTORES = [dict(secao=1.5, funcao="fase", cor="preto", rede_m=40.0, compra_m=44.0, rolos_100m=1),
              dict(secao=2.5, funcao="fase", cor="preto", rede_m=90.0, compra_m=99.0, rolos_100m=1)]

E = dict(cabecalho="Empresa Exemplo · Apto 101 · Projeto elétrico", rev_data="R00 · 01/01/2026", rodape=OBRA, logo=None,
         lista_titulo="Lista de material — EXEMPLO FICTÍCIO", lista_nota="Quantidades inventadas para teste.",
         itens=[("Condutores", "CB-01", "Cabo flexível 750 V, 1,5 mm², preto", "m", 44.0, "estimado", "exemplo"),
                ("Condutores", "CB-02", "Cabo flexível 750 V, 2,5 mm², preto", "m", 99.0, "estimado", "exemplo"),
                ("Caixas", "CX-01", "Caixa 4×2 de embutir", "un", 12, "contado", "exemplo")],
         grupos_total=("Caixas",), condutores=CONDUTORES, quadro_nome="QD", circuitos=CIRCUITOS,
         fp={1: 0.90, 2: 0.80}, fp_padrao=0.80, v_fn=127, v_ff=220, asterisco=set(),
         demanda_titulo="Tipo de demanda (exemplo)",
         demanda=[("a) Iluminação e tomadas", 2100, 0.52), ("d) Forno", 2500, 0.70), ("f) Ar-condicionado", 2400, 1.00)],
         cenarios=[("Exemplo", "Demanda D = a + d + f", [0, 1, 2])], demanda_nota="Valores fictícios.",
         totais_fixos=[("Disjuntor geral", "C40 3P (exemplo)", None)],
         nota_quadro="Quadro de cargas fictício.",
         info=[("Obra", OBRA), ("Cliente", "Cliente Exemplo"), ("Revisão", "R00")],
         resumo=[("Condutor 1,5 mm²", 44.0, "m"), ("Condutor 2,5 mm²", 99.0, "m"), ("Caixas novas", 12, "un")],
         origem=["contado — exemplo;", "estimado — exemplo."])

ROTAS = {"_hubs": {}, "Q:QD": {"path": [[0, 0], [0, 0]]}, "T:H0-H1": {"path": [[0, 0], [10, 0]]},
         "R:SALA-01": {"path": [[10, 0], [10, 5]]}, "R:COZ-01": {"path": [[10, 0], [15, 0]]}}
