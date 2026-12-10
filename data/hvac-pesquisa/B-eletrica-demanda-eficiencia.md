> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Relatório da sub-frente elétrica e de eficiência de HVAC (20/10/2026)

> Recebido pelo coordenador por mensagem direta e gravado aqui sem alteração de conteúdo. PDFs em `B-work/dl-elet/`.
> Confiança: A = fonte primária lida; B = secundária confiável ou valor derivado; C = inferência ou faixa de mercado.
> Busca web esgotada no meio; a parte final saiu de documentos oficiais baixados por URL direta.

## 1. Fator de demanda de ar-condicionado

### Enel São Paulo: não há tabela vigente
- Conexão coletiva: GRI-EDBR-CNC-GRI-0018 / CNC-NDBR-DBR-25-1580-EDBR, versão 2, de 08/09/2025 (https://www.enel.com.br/content/dam/enel-br/normas-t%C3%A9cnicas---3-pra%C3%A7as-2026/GRI-EDBR-CNC-GRI-0018%20(CNC-NDBR-DBR-25-1580-EDBR)%20Conex%C3%A3o%20Coletiva.pdf) (A). Cancela o LIG BT 12ª edição (2014) e os comunicados técnicos 02/2022, 48, 59, 60, 63, 65, 68, 71, 72 e 74 (p. 3).
- Conexão individual: GRI-0017 v02, de 06/03/2025 (A).
- Nenhuma das duas tem fator de demanda de AC, kVA por área ou diversidade por número de apartamentos (lidas inteiras) (A). A demanda é do RT, "por metodologias recomendadas pelas distribuidoras em documentos específicos" (p. 21 e 42); exige memorial em kVA. O AC é declarado na Tabela 3 (quantidade, potência, fases). A Tabela 34 (0,90 a 0,60) é de fusíveis NH. Tabela 8 (127/220 V, rede aérea): monofásico até 12 kW; bifásico 12–20 kW; trifásico até 75 kW.
- NT-2.018 (2007): demanda na rede, não na entrada; o exemplo usa 2.600 W por split de 18.000 BTU/h (A).
- LIG BT 2014: PDF retirado do site; não confirmado.

### CELESC
- N-321.0003 (dez/2023): edifícios coletivos (https://celesc.com.br/arquivos/normas-tecnicas/padrao-entrada/N-3210003.pdf) (A). A N-321.0002 é de tensão primária.
- N-321.0001 (dez/2025): a edição 2019 vale junto até 08/02/2027 (Comunicado 51, de 06/10/2026) (A).
- Tabela 07 (folha 71), só comercial: 1–10 aparelhos 100 % · 11–20 90 · 21–30 82 · 31–40 80 · 41–50 77 · 51–75 75 · 76–100 72 · > 100 70. Central de ar, órgão público ou empresa única: 100 %. FP 0,90 (A).
- Residencial (5.6.2): D_P = 1,2·(F·Da + D2) + De + Ds; F pela Tabela 01 (40 apartamentos = 29,52); Da pela Tabela 02 (90 m² = 1,96 kVA; 400 m² = 7,45 kVA; acima de 400 m², Da = 0,034939 × A^0,895075). **O AC dos apartamentos está embutido no Da** (A).
- Tabela 03, potência típica: 9.000 = 850 W · 12.000 = 1.200 · 18.000 = 1.700 · 24.000 = 2.500 · 30.000 = 3.200 (A).
- Exemplo (B): 40 apartamentos de 90 m² ≈ 69 kVA; o AC desses apartamentos (116 kW ≈ 129 kVA, com 70 %) ≈ 90 kVA — só o AC passa do residencial inteiro.

### Cemig
- ND-5.5 Tabela 6: 1–10 = 1 · 11–20 0,86 · 21–30 0,80 · 31–40 0,78 · 41–50 0,75 · 51–75 0,70 · 76–100 0,65 · > 100 0,60 (A). Origem da tabela 100/90/82 não confirmada.

## 2. Dados elétricos
| Modelo | Disjuntor | Corrente | Cabos | Fonte | Conf. |
|---|---|---|---|---|---|
| Daikin FTK09/12P5VL | 15 A | — | Alimentação 3 vias ≥ 2,0 mm² na externa; interligação 4 × 1,5 mm² | manual p. 46/54/78 | A |
| Daikin FTK18/24P5VL | 20 A | — | idem | idem | A |
| Midea Airvolution | remete à NBR 5410 | máx. só frio / Q-F: 9k 4,90/6,34 A; 12k 6,40/8,59; 18k 9,00/9,45; 23k 11,80/10,55 | cabo > 1,25 × corrente de plena carga | manual p. 38, 44–47 | A |
| Samsung AR18 | — | 1.630 W, 7,7 A | — | página do produto | A |
| LG S4-Q12 | — | 1.110 W | — | página do produto | A |

Potência mediana inverter hi-wall (tabela INMETRO 2025, 35 °C, carga total): 9k 800 W · 12k 1.128 · 18k 1.626 · 24k 2.214 · 30k 2.590 (A).

VRF LG Multi V 5 (p. 24): 1 módulo 2,5–16 mm², DR 20–60 A · 2 módulos 16–50 mm², 75–150 A · 3 módulos 50–95 mm², 150–200 A · 4 módulos 95–120 mm², 200–250 A; todos DR 4 polos 100 mA (A).

## 3. Eficiência
- IDRS por classe (Portaria 269/2021): fase 1 (Tab. A.3, B): A 5,50 · B 5,00 · C 4,50 · D 4,00 · E 3,50 · F 3,14. Fase 2 (Tab. A.4, A): A 7,00 · B 6,00 · C 5,30 · D 4,60 · E 3,90 · F 3,50.
- Prazos da fase 2 na 269: fabricação 31/12/2025, venda pelo fabricante 30/06/2026, varejo 30/06/2027 (B). Portaria 550, de 10/09/2026: segundo notícia, revoga a 269 e muda para 31/12/2026 (fabricante) e 31/12/2027 (varejo) (C, não confirmado no DOU).
- Mercado: mediana de IDRS ≈ 6,0; máximo 9,71 (VIX 12k) (A); Daikin até 8,3; Procel Ouro ≥ 8,2 (B).
- INI-C (Portaria 309/2022) (A): split IDRS 5,50 até 2027 e 7,00 a partir de 2028; VRF SCOP 3,81 e ICOP 4,54 / 4,37 / 4,07 por faixa; centrífugo grande COP 6,286 e IPLV 7,041 (≈ 0,56 / 0,50 kW/TR); coincidem com ASHRAE 90.1-2016/2019 pela conversão (B); 2022 não verificada.

## 4. Refrigerantes
- Kigali: Decreto 11.666/2023, em vigor desde 17/01/2023; base = média HFC 2020–2022 + 65 % do HCFC; 2024–2028 100 % · 2029–2034 90 · 2035–2039 70 · 2040–2044 50 · 2045+ 20 (A).
- GWP: R-32 675 (decreto, A); R-410A ≈ 2.088 e R-454B ≈ 465 (calculados, B).
- Tabela INMETRO: 860 hi-wall inverter em R-32, 198 em R-410A, nenhum em R-454B (A).
- A2L em VRF: limite de carga por área; detector de vazamento e válvulas de bloqueio (C).

## Não confirmado
LIG BT 2014; Portaria 550 no DOU; ASHRAE 90.1-2022; números da IEC 60335-2-40 e ISO 5149; cotas de HFC; disjuntor e cabo de split 30k; curva do disjuntor; mini-VRF; Gree, Elgin e Fujitsu.

## Armadilhas
- Dimensionar pela corrente máxima, não pela potência nominal.
- O disjuntor fica no circuito da condensadora (na maioria das marcas).
- Fator de demanda sobre kVA, nunca sobre BTU/h.
- Em SP, 220 V é ligação fase-fase.
- Potência de aparelho de janela superdimensiona o inverter em 40–60 %.
- Especificar IDRS ≥ 7,0, não "classe A".
