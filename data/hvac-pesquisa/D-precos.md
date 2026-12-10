> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# D — Base de preços de referência de HVAC (data-base out/2026, praças SP e SC)

**Squad:** MEP Value Engineering Council (Tecnnika) · **Missão D** · **Coleta:** 20/10/2026
**Praças:** São Paulo (SP) e Santa Catarina (Florianópolis/São José/Palhoça).

## 0. Convenções (leia antes de usar qualquer número)

- **SINAPI**: referência **09/2026**, arquivo oficial `SINAPI_Referência_2026_09.xlsx` (emissão 09/10/2026), planilhas **ISD** (insumos, sem desoneração) e **CSD** (composições, sem desoneração). A referência 10/2026 ainda não estava publicada em 20/10/2026 (o ZIP de 2026-10 não existia no servidor da Caixa). Colunas SP = São Paulo e SC = Florianópolis. Em insumo de material, desonerado e não desonerado são iguais. Em composição, a MO muda.
- **SIURB**: tabela de custos unitários de edificações da Prefeitura de São Paulo, **jul/2026, sem desoneração**. O BDI é publicado em arquivo separado, então os custos estão **sem BDI** (inferência pela estrutura dos arquivos publicados; o analítico das composições não foi lido).
- **E-commerce**: preço "por" no cartão/boleto, com impostos, **sem frete** e **sem desconto PIX** (a Dufrio dá 5% no PIX; a diferença é indicada). Conta só item disponível (estoque > 0). A Frigelar não expõe estoque. O preço online é nacional: nenhuma loja mostrou preço diferente para SC. **O diferencial SC vem do SINAPI SC e de compras públicas de SC.**
- **Compras públicas**: preço unitário homologado no Compras.gov.br (API de dados abertos, módulo Pesquisa de Preço), contratações de abr/2025 a out/2026. O escopo varia de um edital para outro, por isso os números vêm como mediana e faixa, com ressalva.
- **Confiança (critério desta base de preços):**
  - **A** = tabela oficial lida (SINAPI/SIURB, com código) ou mediana de **n ≥ 5** ofertas em **≥ 3 lojas**;
  - **B** = n = 3–4, ou ≥ 2 lojas, ou dado de compra pública (preço real, escopo heterogêneo);
  - **C** = n ≤ 2, interpolação, cálculo próprio, portal/blog.
- **Sem amostra = "sem preço".** Nenhum valor foi estimado sem aviso. Todo cálculo próprio está marcado **(cálculo, C)**.
- Unidades: R$/m, R$/kg, R$/un, R$/barra de 2 m. 1 TR = 12.000 BTU/h = 3,517 kW.

Fontes: https://www.caixa.gov.br/Downloads/sinapi-relatorios-mensais/SINAPI-2026-09-formato-xlsx.zip · https://prefeitura.sp.gov.br/web/obras/tabelas_de_custos · https://prefeitura.sp.gov.br/documents/d/obras/onerada-sem-des-custos-unit-edif-julho-2026-2-xls · https://dadosabertos.compras.gov.br/ (módulo-pesquisa-preco)

---

## 1. Indicadores macro para reajuste

| Indicador | Valor | Data | Fonte | Conf. |
|---|---|---|---|---|
| Cobre LME *cash settlement* | **US$ 14.496/t** (3 meses: US$ 14.378/t) | 19/10/2026 | Westmetall (tabela LME diária) | A |
| Cobre LME — faixa out/2026 | US$ 14.335 a 14.822/t (01 a 19/10) | out/2026 | idem | A |
| PTAX venda (BCB) | **R$ 5,0140/US$** (20/10); R$ 5,0564 (19/10) | out/2026 | BCB Olinda/PTAX | A |
| PTAX média de set/2026 | R$ 5,1447 | set/2026 | idem | A |
| Cobre bruto em R$ | **R$ 73,30/kg** (LME de 19/10 × PTAX de 19/10) | 19/10/2026 | cálculo | A |
| SINAPI — mecânico de refrigeração c/ encargos (cód. 100308) | SP **R$ 44,82/h** · SC R$ 48,23/h | 09/2026 | SINAPI CSD | A |
| SINAPI — ajudante especializado c/ encargos (cód. 88243) | SP **R$ 33,57/h** · SC R$ 29,57/h | 09/2026 | SINAPI CSD | A |
| SINAPI — mecânico de refrigeração, insumo horista (34794) | SP R$ 34,57/h · SC R$ 41,97/h | 09/2026 | SINAPI ISD | A |

**Reajuste do tubo de cobre (cálculo, C):** o tubo flexível sai entre R$ 165 e R$ 230/kg (seção 2). O cobre bruto custa R$ 73/kg, logo pesa de 32% a 45% no preço do tubo. Fórmula sugerida:
`P1 = P0 × [(1 − s) + s × (LME1 × PTAX1) / (LME0 × PTAX0)]`, com **s ≈ 0,35 a 0,45** para tubo e **0,60 a 0,75** para cabo (o valor do cabo é o mesmo de `data/precos-cabos-referencia.yaml`). Os valores de *s* são inferência, não índice publicado.

Fontes: https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash · https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@dataCotacao)?@dataCotacao='10-20-2026'&$format=json

---

## 2. Tubo de cobre para refrigeração

### 2.1 Massa teórica (ρ = 8,94 g/cm³; m = π·(D − e)·e·ρ) — usar para converter R$/kg ↔ R$/m

| Ø nominal | Ø ext. (mm) | kg/m e=0,79 (1/32") | kg/m e=1,00 | kg/m e=1,27 (0,050") | kg/m e=1,59 (1/16") |
|---|---|---|---|---|---|
| 1/4" | 6,35 | 0,123 | 0,150 | 0,181 | 0,213 |
| 3/8" | 9,52 | 0,194 | 0,239 | 0,294 | 0,354 |
| 1/2" | 12,70 | 0,264 | 0,329 | 0,408 | 0,496 |
| 5/8" | 15,88 | 0,335 | 0,418 | 0,521 | 0,638 |
| 3/4" | 19,05 | 0,405 | 0,507 | 0,634 | 0,780 |
| 7/8" | 22,22 | 0,475 | 0,596 | 0,747 | 0,921 |
| 1 1/8" | 28,58 | 0,617 | 0,775 | 0,974 | 1,205 |
| 1 3/8" | 34,92 | 0,757 | 0,953 | 1,200 | 1,488 |

A Dufrio anuncia 0,473 kg/m (7/8 × 1/32), 0,614 kg/m (1 1/8 × 1/32) e 1,200 kg/m (1 1/8 × 1/16). Os três valores conferem com a fórmula. **A espessura mínima de parede por fluido (R-410A/R-32) não é tema desta missão:** usar o manual do fabricante (Missão C).

### 2.2 Flexível (recozido, "panqueca"/rolo), parede 0,79 mm — R$/m

| Ø | SINAPI SP (cód.) | SINAPI SC | Frigelar rolo 15 m | Dufrio rolo 15 m | WebContinental panqueca (3–25 m) | Obramax "maleável" por m | **Mediana e-commerce** (n) | Faixa | R$/kg (mediana) | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| 1/4" | 28,23 (39662) | 28,72 | 17,27 | 19,25 | 26,93 | 27,90 | **23,09** (4) | 17,27–27,90 | 188 | B |
| 5/16" | 34,71 (39663) | 35,32 | 22,37 | — | — | — | 22,37 (1) | — | 154 | C |
| 3/8" | 43,42 (39664) | 44,18 | 26,85 | — | 41,93 | 46,90 | **41,93** (3) | 26,85–46,90 | 216 | B |
| 1/2" | 58,89 (39660) | 59,92 | 36,69 | — | 47,06 | 55,90 | **47,06** (3) | 36,69–55,90 | 178 | B |
| 5/8" | 73,25 (39665) | 74,53 | 45,64 | 55,55 | 66,55 | — | **55,55** (3) | 45,64–66,55 | 166 | B |
| 3/4" | 88,59 (39666) | 90,14 | 57,63 | 66,66 | 80,66 | — | **66,66** (3) | 57,63–80,66 | 165 | B |
| 7/8" | sem código | — | 64,88 | — | 92,98 (3–5 m) | — | n = 2 | 64,88–92,98 | 137–196 | C |

- O rolo de 15 m da Frigelar (Cobresul, Termomecânica, Eluma, todos ao mesmo preço) sai **22% a 36% abaixo** da panqueca cortada da WebContinental e **35% a 39% abaixo do SINAPI**. O SINAPI fica perto do varejo, a ~R$ 220/kg em todas as bitolas. Para obra com volume, o rolo é o preço realista. Usar o SINAPI quando o contrato exigir.
- O corte por metro avulso ("Tubo de cobre 1-4 (metro)", WebContinental) custa R$ 47 a 120/m, **2× o rolo**. Ficou fora da mediana.
- Diferença SINAPI SC × SP no cobre: +1,7%.

### 2.3 Rígido (barra), refrigeração — R$/kg e R$/m

| Item | Preço | Fonte/data | Conf. |
|---|---|---|---|
| "Cano cobre reto/rígido NBR 7541", 7/8 × 1/32, 1 1/8 × 1/32 e 1 1/8 × 1/16, vendido **por kg** | **R$ 166,56/kg** (cartão) · R$ 158,23/kg (PIX) · "de" R$ 183–185/kg | Dufrio, 20/10/2026 (3 SKUs, 1 loja) | C |
| ⇒ 7/8 × 0,79 mm | R$ 79,20/m | cálculo (0,475 kg/m × 166,56) | C |
| ⇒ 1 1/8 × 0,79 mm | R$ 102,70/m | cálculo | C |
| ⇒ 1 1/8 × 1,59 mm | R$ 200,75/m | cálculo | C |
| 1 1/8 × 1,00 mm / 1 3/8 × 1,27 mm | **sem preço de oferta** · por massa: R$ 129/m e R$ 200/m (a R$ 166,56/kg) | cálculo, C | C |
| Referência: tubo hidráulico classe E/A, R$/kg implícito | Copafer/WebContinental classe E 22×0,60 e 28×0,60, classe A 15×0,80 e 22×0,90 → **R$ 134 a 170/kg**; SINAPI classe E DN 28 (12744) R$ 97,59/m ≈ R$ 211/kg | 20/10/2026; SINAPI 09/2026 | B |

Nenhuma das 9 lojas consultadas (VTEX/OCC) vendia barra rígida ACR de 1 1/8" ou 1 3/8" para refrigeração. Para VRF, **pedir cotação** a distribuidor (Dufrio, Frigelar, Leveros, Eluma/Paranapanema, Termomecânica). O preço por kg acima vale para conferir a cotação.

### 2.4 Linha frigorígena instalada — composições SINAPI 09/2026 (grupo "Instalações de ar condicionado em cobre", AF_07/2025), R$/m **por tubo**

| Código | Tubo + isolamento elastomérico (insumo) | SP | SC | h mecânico = h ajudante por m | Conf. |
|---|---|---|---|---|---|
| 97327 | flexível 1/4" + E = 9 mm (39738) | **36,08** | 36,55 | 0,0445 | A |
| 97328 | flexível 3/8" + E = 19 mm (39741) | **57,97** | 58,72 | 0,0536 | A |
| 97329 | flexível 1/2" + E = 19 mm (39737) | **75,44** | 76,46 | 0,0627 | A |
| 97330 | flexível 5/8" + E = 19 mm (39853) | **92,86** | 94,13 | 0,0718 | A |
| 106034 | flexível 3/4" + E = **32** mm (39740) | 147,90 | 149,44 | 0,0809 | A |
| 106035 | flexível 7/8" | sem custo | | | — |
| 106036 / 106037 | rígido 1 1/8" / 1 5/8" + E = 32 mm (condensadora central) | sem custo (tubo reto 45398 sem preço) | | 0,1453 (1 1/8") | — |

- Coeficiente de **1,022727 m de tubo e de isolamento por metro executado** (perda de 2,3%).
- **Par de linhas de um split** (líquido + gás): 1/4" + 3/8" = **R$ 94,05/m SP** (R$ 95,27 SC); 1/4" + 1/2" = R$ 111,52/m; 3/8" + 5/8" = R$ 150,83/m. Não inclui cabo PP, dreno, suporte de tubulação nem carga de gás.
- A 106034 (3/4") traz isolamento de 32 mm (espessura de água gelada). Para split e VRF, recompor com o isolamento do projeto.
- Conexões fornecidas e instaladas (condensadora central), SP: 1 1/8" cotovelo 90° 86,44 · 45° 83,86 · luva 55,41 · tê 112,80 · 1 5/8" cotovelo 90° 163,76 · 45° 187,52 · luva 98,48 · tê 207,84 (106038–106047).
- "Refinete em cobre — instalação" (106038/106039): R$ 77,00 (1 1/8") / R$ 102,40 (1 5/8"). **É só MO (0,92 h de dupla) e soldagem, sem a peça.** Conf. A.

### 2.5 Tubo de cobre hidráulico (classe A/E) — só referência, não é tubo frigorígeno

SINAPI SP (R$/m) classe E: DN 15 (12713) 44,70 · DN 22 (12743) 76,89 · DN 28 (12744) 97,59 · DN 35 (12745) 141,72 · DN 42 (12746) 191,38. Classe A: DN 15 (39747) 69,21 · DN 22 (39748) 111,98 · DN 28 (39749) 142,45 · DN 35 (39750) 215,16. Em SC fica de 1% a 2% acima. Conf. A.

Fontes: https://www.frigelar.com.br/tubo-cobre-panqueca-cobresul-1-4-635mm-parede-1-32-079mm-15-metros/p/kit3190 · https://www.frigelar.com.br/tubo-cobre-panqueca-cobresul-3-8-952mm-parede-1-32-079mm-15-metros/p/kit3189 · https://www.frigelar.com.br/tubo-de-cobre-panqueca-termomecanica-15-metros-7-8-2222mm-parede-1-32-079mm-pk122o60025707/p/kit11067 · https://www.dufrio.com.br/cano-cobre-reto-rigido-nbr-7542-1-32-28-57-1-1-8-0-614-kg.html · https://www.webcontinental.com.br (API VTEX, termo "tubo cobre") · https://www.obramax.com.br/tubo-cobre-maleavel-079mm-eluma-sky-master/p · SINAPI 09/2026 (39660–39666, 12713–12749, 39747–39755; CSD e Analítico 97327–97330, 106034–106047) · Caderno Técnico SINAPI "Instalações de Ar Condicionado", citado pela Missão C (não lido por esta missão): https://www.caixa.gov.br/Downloads/sinapi-cadernos-tecnicos/SINAPI-CT-INSTALACOES-DE-AR-CONDICIONADO.pdf

---

## 3. Isolamento térmico de tubulação

### 3.1 Elastomérico (borracha, preto, classe 1) — **R$ por barra de 2 m** (dividir por 2 para R$/m)

| Ø tubo | e = 9 mm | e = 13 mm | e = 19 mm | e = 25 mm (AF Armaflex) |
|---|---|---|---|---|
| 1/4" | 8,17 (1) | **16,13** (4; 13,77–17,38) | **25,96** (4; 23,56–38,14) | — |
| 3/8" | 8,63 (1) | 14,78 (2; 12,71–16,84) | **29,78** (4; 21,65–51,89) | — |
| 1/2" | 11,82 (2; 8,95–14,69) | 13,62 (1) | **37,04** (3; 28,65–42,09) | — |
| 5/8" | 14,61 (1) | 18,43 (2; 16,26–20,59) | **34,28** (4; 31,11–49,25) | 67,37 (1) |
| 3/4" | 12,02 (2; 11,26–12,78) | 29,52 (2; 28,63–30,40) | 32,24 (2; 30,74–33,74) | 75,43 (1) |
| 7/8" | 11,87 (1) | 17,47 (1) | **44,91** (4; 29,73–48,88) | 110,70 (1) |
| 1 1/8" | 12,56 (1) | 23,53 (1) | **40,39** (3; 36,58–67,27) | 124,01 (1) |
| 1 3/8" | — | — | 54,52 (2; 54,32–54,71) | 110,15 (1) |
| 1 5/8" | 20,20 (1) | 28,93 (1) | 63,66–68,05 (2) | 121,83 (1) |

Formato da célula: mediana (n; faixa). Lojas: Frigelar (Armaflex Class1/AF, Armacell), Friopeças (Armaflex, Vix C0, Epex). Data 20/10/2026. **Conf.: B quando n ≥ 3; C nos demais.** A barra de 2 m foi confirmada na ficha da Friopeças (comprimento real 205 cm) e no nome dos itens da Frigelar.

**SINAPI SP (R$/m), elastomérico preto, λ = 0,036 W/m·K (sem preço em SC):**

| Código | Ø × e | R$/m | Observação |
|---|---|---|---|
| 39738 | 1/4" × 9 mm | 3,65 | |
| 39741 | 3/8" × 19 mm | 9,18 | |
| 39737 | 1/2" × 19 mm | 10,09 | |
| 39853 | 5/8" × 19 mm | 12,06 | |
| 39740 | 3/4" × **32** mm | 49,84 | espessura de água gelada |
| 39742 | 7/8" × 32 mm | 40,06 | |
| 39739 | 1" × 32 mm | 51,90 | |
| 39735 | 1 1/8" × 32 mm | 55,44 | |
| 39734 | 1 3/8" × 32 mm | 65,76 | |
| 39736 | 1 5/8" × 32 mm | 75,05 | |
| 39733 | 2 1/8" × 32 mm | 89,82 | |

Conf. A. O SINAPI de 19 mm sai **30% a 46% abaixo do e-commerce** (3/8" × 19: R$ 9,18/m contra R$ 14,89/m).

### 3.2 Polietileno expandido ("esponjoso", Polipex/Epex), parede ≈ 10 mm

| Ø | E-commerce (R$/barra 2 m)\* mediana (n) | SINAPI SP R$/m (cód.) |
|---|---|---|
| 1/4" | 2,39 (3) | 1,30 (39713) |
| 3/8" | 2,35 (3) | 1,61 (39716) |
| 1/2" | 3,23 (3) | 1,65 (39712) |
| 5/8" | 4,12 (2) | — |
| 3/4" | 3,91 (3) | 2,13 (39715) |
| 7/8" | 4,78 (3) | 2,75 (39718) |
| 1 1/8" | 5,23 (3) | 3,02 (39710) |

\*Fonte: Friopeças (Armacell Polipex e linhas "inverter/blindado"). **A unidade de venda "barra de 2 m" não foi confirmada na ficha.** Se for por metro, o e-commerce dobra e encosta no SINAPI. Conf.: e-commerce C; SINAPI A. PE com filme ("blindado"), WebContinental, caixa com 10 barras de 2 m: 1/4" R$ 48,90 · 3/8" 60,90 · 1/2" 67,90 · 3/4" 86,90 · 7/8" 88,90 (R$ 4,89 a 8,89 por barra). Conf. C.

### 3.3 Fitas, cola e manta

| Item | Preço | n | Fonte/data | Conf. |
|---|---|---|---|---|
| Fita PVC branca 10 cm × 10 m ("fita de acabamento" de split) | **R$ 6,96/rolo** (3,00–21,90) | 7 | Frigelar EOS, Friopeças Vix, Obramax Frionel/Ventokit | A |
| Fita PVC aluminizada 10 cm × 10 m | R$ 9,90 (Frionel) e R$ 29,90 (Ventokit) | 2 | Obramax | C |
| Fita de alumínio (*foil*) 48–50 mm | **R$ 1,36/m** (1,11–2,40/m) | 5 | Friopeças (48 × 50 m, R$ 67,96), WebContinental (Vonder 50 × 30 m), Telhanorte (Adere 233) | A |
| Fita "aluminizada/metalizada" BOPP 48 mm × 50 m | R$ 6,92–20,00/rolo | 2 | Friopeças Vix, WebContinental | C |
| Cola para elastomérico | SINAPI 44327: **R$ 150,18/L SP** · R$ 104,62/L SC · Armaflex 520: R$ 121,77 (0,9 L, Frigelar), R$ 140,45 (0,9 L) e R$ 465,90 (3,6 L) na Friopeças | 4 | SINAPI 09/2026; lojas 20/10 | A |
| Manta PEBD antichama 8 mm | SINAPI 38544: R$ 10,79/m² SP · R$ 9,49 SC | — | SINAPI | A |
| Manta elastomérica AF 19 mm, rolo 12 m | R$ 2.296,97/rolo (Frigelar); largura não informada | 1 | Frigelar | C |

Fontes: https://www.frigelar.com.br/tubo-isolante-elastomerico-class1-armaflex-1-4-6mm-parede-9mm-barra-de-2-metros/p/kit3471 · https://www.friopecas.com.br/isolante-elastomerico-armaflex-1-4-19-06-preto/p · busca VTEX Friopeças "isolante elastomerico", "epex", "isolante esponjoso" · SINAPI 09/2026 (39707–39742, 39853, 39854, 44327, 39719, 38544)

---

## 4. Cabos (interligação e comunicação)

| Item | Mediana R$/m (n) | Faixa | SINAPI SP/SC | Conf. |
|---|---|---|---|---|
| **PP 4 × 1,5 mm², 300/500 V** (cobre, PVC) | **9,50** (12) | 7,43–17,30 | 34624 "cabo flexível PVC 750 V 4 × 1,5": R$ 9,22 / 9,22 | A |
| **PP 4 × 2,5 mm², 300/500 V** | **12,61** (12) | 11,13–16,89 | sem código 4 × 2,5 (só 3 × 2,5 HEPR 0,6/1 kV, 39258: R$ 10,42) | A |
| PP 4 × 1,5 mm², 0,6/1 kV HEPR | 8,16 (4) | 6,79–9,59 | — | B |
| PP 4 × 2,5 mm², 0,6/1 kV HEPR | 13,32 (5) | 10,99–16,19 | — | A |
| 4 × 4 mm² PVC 750 V | — | — | 34627: R$ 22,23 | A |
| **Cabo blindado de comunicação** (*shield*, VRF/controle): AFT 2 × 18 AWG, AFT 3 × 18 AWG, 2 × 1,0 *shieldado*, Belden 3 × 0,75 blindado | **8,82** (4) | 4,93–12,99 | — | B |

- Coleta de 20/10/2026 em Frigelar (Ibérica, Megacabos, Megatron, Vathisa; rolos de 5/25/100 m), Andra (Sil), Dimensional (Prysmian Cordplast, Cabos NBR, Nexans, Prysmian G7), Friopeças (Ibérica), WebContinental e Obramax (Cobrecom). O rolo foi dividido pelo comprimento.
- **Excluído:** "Cabo PP 4 vias 4 × 1,50 mm **cobreado**" (WebContinental, R$ 8,30/m). É alumínio revestido de cobre (CCA). Não serve como cabo de cobre.
- O cabo de comunicação do VRF é o que o fabricante especifica (bitola, blindagem, polaridade). O preço acima vale para ordem de grandeza. Validar com o manual (Missão C).

Fontes: https://www.frigelar.com.br/cabo-flexivel-pp-4-vias-bitola-15mm-iberica-rolo-100m/p/kit3179 · https://www.frigelar.com.br/cabo-flexivel-aft-blindado-tipo-shield-af-datalink-2x18-awg-300v-70c-rolo-com-100-metros/p/kit3099 · busca VTEX andra/dimensional/webcontinental/obramax "cabo pp 4x1,5", "cabo pp 4x2,5", "cabo blindado" · SINAPI 09/2026 (34624, 34627, 39257–39268)

---

## 5. Dreno

| Item | Preço | Fonte | Conf. |
|---|---|---|---|
| Tubo PVC soldável água fria 20 mm (9867) | SP **R$ 4,76/m** · SC R$ 3,68/m | SINAPI 09/2026 | A |
| Tubo PVC soldável 25 mm (9868) | SP **R$ 5,37/m** · SC R$ 4,15/m | SINAPI | A |
| Tubo PVC soldável 32 mm (9869) | SP R$ 11,59/m · SC R$ 8,95/m | SINAPI | A |
| Tubo PVC soldável 40 mm (9874) | SP R$ 18,20/m · SC R$ 14,06/m | SINAPI | A |
| Tubo PVC esgoto série normal DN 40 (9835) | SP R$ 8,59/m · SC R$ 7,79/m | SINAPI | A |
| Mangueira cristal 1/2" (≈ 1,5–2 mm) | **R$ 5,90/m** (3,05–6,20; n = 5) · SINAPI 37458 (1/2" × 2 mm): R$ 5,36 SP / R$ 5,14 SC | WebContinental, Frigelar (Plasbohn 50 m); SINAPI | A |
| Mangueira cristal 5/8" × 2 mm | R$ 4,55/m (rolo 25 m, R$ 113,66) | Frigelar | C |
| Mangueira de dreno corrugada 1/2" | R$ 2,89/m (rolo 25 m) e R$ 3,78/m (50 m) | Frigelar (Plasbohn), WebContinental | C |
| **Mini bomba de condensado (split)** | **R$ 424,90/un** (217–786; n = 23) | Frigelar (Aspen Mini Orange/Blanc/Tank, EOS Mini/Maxi White), Friopeças (Vix 10B/13 L/36B/40B), WebContinental (EOS Master Flow, Transoni TR03, Wipcool P16, Gallant, Flowatch) | A |
| ⇒ modelos "mini" (≤ 24–30 kBTU/h; 10–16 L/h) | R$ 306–699 | idem | A |
| ⇒ modelos "maxi/tank" (≤ 45–60 kBTU/h; 32–40 L/h) | R$ 245–786 | idem | B |

O diferencial SC × SP do PVC no SINAPI é **−23%**. É o único insumo de HVAC com SC bem mais barato.

**Composições SINAPI de dreno de ar-condicionado (grupo "Drenagem de ar condicionado", AF_08/2022), fornecido e instalado, SP / SC:**

| Item | DN 20 | DN 25 | DN 32 |
|---|---|---|---|
| Tubo PVC soldável instalado em dreno (R$/m) | 23,27 / 20,48 (104315) | **24,88 / 21,84** (89865) | 32,76 / 28,12 (104316) |
| Joelho 90° (R$/un) | 9,52 / 8,78 | 10,32 / 9,60 | 13,46 / 12,25 |
| Joelho 45° (R$/un) | 10,21 / 9,32 | 11,32 / 10,37 | 15,69 / 13,97 |
| Luva (R$/un) | 7,11 / 6,58 | 7,67 / 7,15 | 9,95 / 9,14 |
| Tê (R$/un) | 13,17 / 12,18 | 14,25 / 13,22 | 18,91 / 17,19 |

O tubo leva 1,0549 m por m executado e 0,2552 h de encanador + auxiliar por m (DN 25). Conf. A.

Fontes: https://www.frigelar.com.br/bomba-de-drenagem-de-agua-eos-mini-white-para-split-ate-24000-btus-220v/p/kit2265 · busca VTEX friopecas/webcontinental "bomba dreno", "mangueira dreno", "mangueira cristal" · SINAPI 09/2026 (9835, 9867–9875, 37454–37461)

---

## 6. Suporte de condensadora, coxim e base

| Item | Preço | n | Fonte | Conf. |
|---|---|---|---|---|
| Mão-francesa de aço 30 cm, ≥ 60 kg, branca (37590) | SP **R$ 16,86/un** · SC sem coleta | — | SINAPI | A |
| Mão-francesa de aço 40 cm, ≥ 70 kg (37591), 2 un por condensadora nas composições | SP **R$ 20,27/un** · SC sem coleta (a composição SC usa o preço de SP) | — | SINAPI | A |
| Suporte 400 mm (7–12 kBTU/h), aço/ABS | **R$ 53,40** (25,12–88,99) | 10 | Frigelar (EOS Perfil U), WebContinental, Copafer (kit 2 × 400), Obramax (Okity, Joinsul), Friopeças (AC&A) | A |
| Suporte 450–500 mm (18–30 kBTU/h) | **R$ 77,41** (45,55–99,90) | 7 | idem | A |
| Suporte 600–850 mm (36–80 kBTU/h) | R$ 159,90 (800 mm), R$ 203,04 (600 mm, EOS), R$ 250,48/par (850 mm, Gallant) | 3 | WebContinental, Frigelar | B |
| Coxim antivibratório Vibra-stop N3 3/8" 250 kg | R$ 72,90/un | 1 | WebContinental | C |
| Calço/base de borracha com parafusos | R$ 7,90 (Frionel) e R$ 29,90 (Okity) | 2 | Obramax | C |
| Base de piso/estrado para condensadora | **sem preço** | 0 | — | — |

A maioria dos anúncios não diz se o preço é **por par ou por unidade**. Conferir na ficha antes de multiplicar. Os casos explícitos: "até 104 kg/par" (EOS), "Kit com 2 suportes" (Copafer), "caixa 20 un" (WebContinental, R$ 23,45/un).

Fontes: https://www.frigelar.com.br/suporte-condensadora-split-eos-400mm-ate-12000-btus-ate-104kg-par-perfil-u-galvanizado-a-fogo-slim/p/kit440 · busca VTEX webcontinental/obramax/copafer/friopecas "suporte condensadora" · SINAPI 09/2026 (37590, 37591)

---

## 7. Caixa de passagem / caixa de dreno embutida para split (infraestrutura de espera)

| Modelo (sem tampa, salvo indicação) | Preço | n | Marcas/lojas | Conf. |
|---|---|---|---|---|
| Pequena (29–30 cm × 15–17 × 5–7) | **R$ 12,38** (7,72–27,94) | 12 | Burdog, Dalsochio/Drenoar, Polar, Polar Pop, Joinsul, AC&A Top 3S (Frigelar, Friopeças, Obramax) | A |
| Grande (33–40 cm × 17–22 × 5–7) | **R$ 16,28** (13,54–35,48) | 9 | Burdog, Dalsochio, Polar (alvenaria/bloco estrutural/gesso), Joinsul Facilit | A |
| Polar 37,5 × 37,5 cm | R$ 52,95 | 1 | Frigelar | C |
| Polar 62 × 16 cm ("VRF/portas e janelas") | R$ 50,22 | 1 | Frigelar | C |
| Tampa frontal para caixa de 29–39 cm | **R$ 14,38** (7,77–20,16) | 4 | Polar, Joinsul, Brasil Ind. | B |
| Tampa para caixa de condensadora 36 × 34 × 7,5 (Polar CPP009) | R$ 67,60 | 1 | Frigelar | C |
| "Caixa de passagem ar condicionado 7 a 9 mil" / "Top 3S" com tampa | R$ 39,90 e 40,11 | 2 | WebContinental | C |

SINAPI: a composição 104325 "Caixa de passagem para ar condicionado — fornecimento e instalação" (AF_08/2022) está **sem custo**. O insumo 44830 "caixa de passagem plástica para AC, 29 × 14 × 6 cm" não tem preço. A MO é de 0,4898 h de encanador + auxiliar, **R$ 36,82 SP**. Somar a caixa pela tabela acima.

A Polar vende versões específicas para alvenaria convencional, bloco estrutural e gesso acartonado. **O modelo depende da vedação.** Em levantamento de prédio, contar 1 caixa por ponto de evaporadora e conferir se o projeto prevê caixa também no lado da condensadora (varanda técnica).

Fontes: https://www.frigelar.com.br/caixa-passagem-polar-split-39lx17ax6p-sem-tampa-frontal-reversivel-alvenaria-convencional/p/kit3567 · busca Frigelar OCC "caixa passagem split" · busca VTEX friopecas/obramax "caixa de passagem split"

---

## 8. Equipamentos

### 8.1 Split hi-wall inverter — conjunto evaporadora + condensadora (R$/conjunto)

| Capacidade | **Só frio**: mediana (n) [p25–p75] | **Quente/frio**: mediana (n) [p25–p75] | SINAPI SP / SC — inverter frio (cód.) | SIURB jul/26 (parede inverter, frio) | Conf. |
|---|---|---|---|---|---|
| 9.000 | **2.165** (198) [1.929–2.503] | **2.477** (107) [2.191–2.998] | 1.942,58 / 2.304,30 (42424) | 2.507,44 (9101004) | A |
| 12.000 | **2.455** (204) [2.242–2.879] | **2.799** (117) [2.405–3.384] | 2.175,13 / 2.580,15 (42425) | 2.738,96 (9101005) | A |
| 18.000 | **3.586** (172) [3.230–3.998] | **4.077** (129) [3.594–4.755] | 3.229,05 / 3.830,32 (42422) | 4.407,66 (9101006) | A |
| 22.000 | 4.617 (20) [4.223–5.051] | 5.443 (6) | — | — | A |
| 24.000 | **4.546** (110) [3.899–5.033] | **5.028** (104) [4.342–5.790] | 4.462,85 / 5.293,87 (43184) | 4.543,88 (9101007) | A |
| 30.000 | **5.567** (55) [5.220–6.966] | **6.988** (41) [5.591–8.147] | sem código inverter | — | A |
| 36.000 | 7.011 (14) [6.713–9.023] | 7.854 (12) [7.045–9.116] | 45377 (Q/F) sem preço | 8.228,53 (9101008) | A |

**Faixa de marca, inverter (frio e Q/F juntos), mediana em R$:**

| Faixa de marca | 9k | 12k | 18k | 24k |
|---|---|---|---|---|
| Premium (Daikin, Fujitsu) | 3.278 | 3.624 | 4.931 | 5.956 |
| A (LG, Samsung, Hitachi, Trane) | 2.693 | 2.999 | 4.298 | 5.251 |
| B (Midea/Springer, Carrier, Gree, Elgin, Electrolux) | 2.190 | 2.516 | 3.676 | 4.797 |
| C (TCL, Philco, Agratto, EOS, Hisense, Britânia, Vix) | 2.070 | 2.328 | 3.296 | 4.114 |

Anúncios com "R-32" no nome: 9k R$ 2.322 (n = 55) · 12k 2.583 (54) · 18k 3.913 (65) · 24k 4.821 (45) · 30k 5.785 (18). A diferença para os que não dizem o gás fica entre −6% e +5%. On/off quase sumiu do varejo (n ≤ 9 por capacidade).

- Lojas: WebContinental, Frigelar, Friopeças, Poloar e Climario, 20/10/2026. Totais por capacidade (9k/12k/18k/24k/30k): WebContinental 146/140/135/87/34, Frigelar 57/82/66/55/25. A mediana por loja varia **10% a 20%** (12k: R$ 2.447 a 2.743; 9k: R$ 2.104 a 2.518).
- **SINAPI SC fica +18,6% acima de SP em todos os equipamentos.** No hi-wall inverter só frio, o SINAPI SP fica 2% a 11% abaixo da mediana do varejo.

### 8.2 Cassete, piso-teto e dutado (conjunto, inverter)

| Tipo | Capacidade | Mediana R$ (n) — frio | Mediana R$ (n) — Q/F | SINAPI SP (cód.) | SIURB jul/26 | Conf. |
|---|---|---|---|---|---|---|
| Cassete | 12k | 5.138 (5) | 5.618 (19) | — | — | A |
| Cassete | 18k | **6.417** (19) | **8.340** (37) | on/off frio 4 vias: 5.133,15 (43195) | inverter: 7.575,02 (9101001) | A |
| Cassete | 24k | **7.648** (35) | **9.613** (43) | 6.361,80 (43196) | 8.491,89 (9101012) | A |
| Cassete | 36k | **11.000** (66) | **14.038** (30) | 9.453,49 (43198) | 10.857,61 (9101002) | A |
| Cassete | 48k | **13.469** (28) | 15.645 (17) | 9.799,90 (43199) | 12.302,10 (9101003) | A |
| Cassete | 55–60k | 14.612 (19, 55k) · 13.037 (13, 60k) | 18.128 (6, 55k) | 11.246,09 (43200, 60k) | — | A |
| Piso-teto | 24k | 5.618 (5) | 6.007 (5) | inverter: 9.388,20 (42417) | 6.085,70 (9101010) | B |
| Piso-teto | 30k | 8.492 (3) | 9.041 (11) | — | — | B |
| Piso-teto | 36k | **8.165** (74) | **10.433** (18) | 10.606,67 (42419) | 9.381,05 (9101011) | A |
| Piso-teto | 48k | **10.389** (17) | 11.724 (4) | 14.578,08 (42420) | — | A |
| Piso-teto | 55–60k | 9.821 (20, 55k) · 11.300 (16, 60k) | — | 17.686,96 (42421, 54–58k) | — | A |
| Piso-teto on/off | 57–80k | 9.163–11.929 (n = 5–8) | — | on/off frio 60k: 8.927,05 (43189) | — | A |
| Dutado (built-in) | 18–48k | n ≤ 3 por capacidade: Daikin inverter Q/F 31k R$ 16.177, 35k R$ 20.463, 46k R$ 23.509; Carrier on/off 48k R$ 9.610 | | SINAPI duto 18–36k (44403…): **sem preço** | — | C |

**SINAPI piso-teto inverter fica 30% a 80% acima do varejo** (36k: +30%; 48k: +40%; 24k: +67%). Comparar sempre antes de adotar.

### 8.3 Multi-split (condensadora + evaporadoras hi-wall indicadas no anúncio, inverter Q/F)

| Condensadora | Mediana R$ (n) [p25–p75] | Marcas mais frequentes | Conf. |
|---|---|---|---|
| 18.000 (2–3 evap.) | **8.229** (120) [6.737–10.999] | Daikin, LG, Fujitsu, Elgin, Samsung, Midea | A |
| 24.000 | **13.664** (82) [11.942–16.442] | LG, Daikin, Gree, Samsung, Fujitsu | A |
| 27–28.000 | 9.294 (38, Elgin/Midea) · 18.945 (28, Samsung/Daikin) | | A |
| 30.000 | 15.784 (37) | LG, Gree | A |
| 36.000 | **15.958** (106) [12.556–19.887] | Midea, Gree, LG, Fujitsu | A |
| 42.000 | 18.005 (28) | Midea, Gree | A |
| 48.000 | **23.908** (18) | LG, Gree | A |

O preço depende muito da quantidade e do tipo de evaporadora no kit. Na Daikin, um kit com cassete chega a R$ 24–60 mil. Comparar kit com kit, não só pela capacidade.

### 8.4 VRF (sem preço de catálogo; base em compras públicas)

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| **VRF fornecido e instalado, R$/HP de condensadora** (retrofit de 20 sistemas de 12/24/36 HP) | **mediana R$ 4.206/HP** · p25 3.898 · p75 5.128 · faixa 3.214–6.726 | Compras.gov.br, CATSER 2020, TJPA (Belém/PA), jul/2025: "Fornecimento com serviço de instalação de equipamento VRF — Sistema xx — 24/36 HP", com desinstalação do antigo e manutenção em garantia | B |
| Instalação de **evaporadora** VRF 7,5–24,2 kBTU/h (dreno, infra elétrica e acabamento incluídos) | R$ 976,67/un | CATSER 2020, PR, jun/2026 (empresa credenciada LG) | B |
| Instalação de evaporadora VRF 36,2–54 kBTU/h | R$ 1.300,00/un | idem | B |
| Desinstalação de evaporadora VRF / condensadora VRF | R$ 550–762,50/un / R$ 1.800/un | SE nov/2025; PR jun/2026 | B |
| Realocação de evaporadora VRF até 2 m / até 10 m | R$ 650 / R$ 900 | SC, mai/2026 | B |
| Derivador (refnet), Midea/JCM | R$ 224,80/un (sem estoque) | Climario, 20/10/2026 | C |
| Condensadora VRF por HP (só equipamento), evaporadora por tipo, refnets por faixa | **sem preço** (nenhum e-commerce público vende; CATMAT sem item VRF) | — | — |

**Atenção:** o "HP" de VRF é nominal de cada fabricante, não unidade física. O escopo de um retrofit (aproveita linha? inclui evaporadoras?) não foi confirmado item a item. Para orçamento, só cotação de fabricante ou distribuidor.

### 8.5 Chiller, splitão e self

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Chiller fornecido e instalado, 2 × 40 TR (com remoção dos antigos e adequação hidráulica) | R$ 394.232 → **R$ 4.928/TR** | CATSER 2054, SP, ago/2025 | C (n = 1) |
| 2 chillers de 120 + 100 TR fornecidos e instalados, com garantia *on site* de 12 meses | R$ 1.299.000 → **R$ 5.905/TR** | CATSER 2054, RJ, nov/2025 | C (n = 1) |
| Splitão 10 / 15 / 20 TR (equipamento) | SP R$ 22.019 / 28.416 / 41.343 (39577–39579) → **R$ 1.894–2.202/TR** · SC +18,6% | SINAPI 09/2026 | A |
| Splitão 10 / 15 / 20 TR fornecido e instalado (103277, 103278, 107237) | SP R$ 23.039,73 / 29.439,81 / 42.388,76 | SINAPI CSD | A |

Valem só como **ordem de grandeza** da central de água gelada. Sistema completo (fancoil, bombas, rede hidráulica, dutos, automação): **sem preço**.

### 8.6 Exaustores e ventiladores

| Item | Preço | n | Fonte | Conf. |
|---|---|---|---|---|
| Exaustor de banheiro axial 100–150 mm (Ventokit C/M 80–150, Ventisol EXB, Tramontina BA 100/150, Venti Delta, Liege) | **R$ 264,48** (132,99–462,43) | 17 | WebContinental, 20/10/2026 | A |
| Ventokit C280 (12 m) / High Class M160 / Mini 125 mm com sensor | R$ 572,90 / 560,90 / 635,99 | 3 | WebContinental | B |
| Exaustor *inline* (de duto) | **sem preço** (nenhuma oferta nas lojas consultadas) | 0 | — | — |
| Exaustor axial monofásico 25–50 cm, "residencial/industrial" (Ventisol Premium, Loren Sid, Tron) | R$ 210–540 · ex.: Ventisol 440 30 cm, **768 m³/h**: R$ 481,83 · Ventisol 434, **685 m³/h**: R$ 359,60 | ~20 | Frigelar, Copafer, Obramax, WebContinental | A (faixa) |
| Exaustor axial trifásico 40–60 cm, 1/2–3/4 cv (Ventisol 12236/12237/12238, Ventisilva E50 T6, Qualitas EQ400/500) | R$ 1.292–2.436 (vazão não informada em todos) | 6 | WebContinental, Dimensional | B |
| Ventilador de garagem (*jet fan*, centrífugo ou axial de exaustão para garagem) por vazão | **sem preço** · única referência: centrífugo Ventisilva EC4TAR 5 HP R$ 13.400 (Dimensional, vazão não informada) | 1 | — | C |

Fontes: https://www.webcontinental.com.br/exaustor-renovador-de-ar-c150-8m-bivolt---ventokit-004486000264/p · busca VTEX "exaustor banheiro", "exaustor axial", "ventilador centrifugo" · Compras.gov.br dados abertos: https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/3_consultarServico?codigoItemCatalogo=2020 (VRF, PA jul/2025; PR jun/2026) e codigoItemCatalogo=2054 (chiller) · SINAPI 09/2026 (39548–39579, 42416–42425, 43184–43200) · SIURB jul/2026 (9101001–9101012)

---

## 9. Dutos e difusão de ar

| Item | Preço | Fonte | Conf. |
|---|---|---|---|
| Chapa de aço galvanizada (R$/kg), SP / SC: #26 (0,50 mm; 4,00 kg/m²) 12,08/12,88 · #24 (0,64; 5,12) 11,58/12,34 · #22 (0,80; 6,40) 11,51/12,27 · #20 (0,95; 7,60) 10,63/11,33 · #18 (1,25; 10,0) 11,04/11,77 · #16 (1,55; 12,4) 11,53/12,29 | **≈ R$ 11–12/kg SP** (11051, 43106, 11049, 43668, 11046, 11027) | SINAPI 09/2026 | A |
| Consumo de chapa por m² de duto **instalado** (SINAPI: fabricação 1,0743 m²/m² × chapa da composição) | #26 **4,87 kg/m²** (4,5293 × 1,0743) · #24 **6,08** · #22 **7,54**; teórico 4,00 / 5,12 / 6,40 | SINAPI Analítico 98325–98327; confere com a Missão C (CT Dutos 03/2024) | A |
| ⇒ Chapa por m² de duto instalado (SP): #26 R$ 58,83 · #24 R$ 70,41 · #22 R$ 86,79 | | cálculo sobre SINAPI | B |
| **Duto de chapa galvanizada fabricado e instalado** — SINAPI tem composições (grupo "Dutos para ar condicionado", AF_03/2024: trecho reto 98334–98337 sem isolamento; 98344–98346 com manta colada; 98353/98354/98403 com manta e fita; 98361–98363 com manta e clavo; curvas, reduções e tês 98341–98369), **todas "sem custo"**. Faltam preço de canto TDC #18 (43850), silicone de alta temperatura (43852) e custo horário de dobradeira TDC e máquina *former* | — | SINAPI 09/2026 | — |
| ⇒ **Custo parcial SINAPI SP, trecho reto, R$/m²** (soma tudo o que tem preço: chapa com perda, MO de fabricação e instalação, suporte 96560 de R$ 39,86/m², parafuso e fita de vedação): **sem isolamento** #26 **228,03** · #24 **199,18** · #22 **202,29** (SC 230,83 / 203,97 / 208,92) · **com manta colada** (PE metalizado de 5 mm, insumo 42527) #26 371,64 · #24 332,13 · #22 325,86 | **parcial, falta canto TDC e máquinas: piso, não teto** | cálculo sobre coeficientes SINAPI (script `duto_parcial.py`) | C |
| MO do duto pela SINAPI (montador eletromecânico 88279 R$ 42,98/h SP + ajudante R$ 33,57/h) | fabricação #26: 1,41 h + 0,44 h por m² · #22: 0,90 h + 0,16 h · instalação do trecho reto sem isolamento: 0,35 h + 0,35 h · com manta colada: 0,96 h + 0,96 h | SINAPI Analítico | A |
| Pintura anticorrosiva de duto metálico (98397) | R$ 15,60/m² SP · R$ 14,65 SC | SINAPI | A |
| **Duto de painel PIR/PUR pré-isolado** | fabricação 98370 + instalação 98371 "sem custo"; o painel PU de 20 mm aluminizado (43856) não tem preço. **Parcial (MO + fita): R$ 71,03/m² SP + painel** | SINAPI | C (parcial) |
| Duto flexível de alumínio **sem isolamento** (exaustão/renovação), R$/m: Ø 100 mm R$ 18,90 (WebContinental) e R$ 21,36–23,46 (Westaflex 4", barras de 3/5 m, Frigelar) · Ø 150 R$ 27,90 · Ø 200 R$ 39,29–39,90 · PVC Ø 120 R$ 28,63–28,90 | n = 1–3 por Ø | WebContinental, Frigelar | C |
| Duto flexível **isolado** (térmico, para insuflamento) | insumo sem preço (43857, 43861 etc.). Instalação SINAPI 98381–98388 "sem custo" · **parcial (MO + fixação com abraçadeira): Ø 4" R$ 51,38/m · Ø 8" R$ 60,67/m SP + o duto** · colarinhos de 4" a 14": 98389–98396, sem custo | SINAPI | C (parcial) |
| Isolamento de duto em lã de vidro aluminizada (Isover Isoflex 4+, 38 mm, rolo 1,20 × 25 m = 30 m², R$ 828,04) | **R$ 27,60/m²** | Frigelar | C (n = 1) |
| Painel de lã de vidro sem revestimento, SINAPI (SP/SC): PSI 20 25 mm 27,18/22,96 · PSI 20 50 mm 61,18/51,69 · PSI 40 25 mm 47,50/40,13 · PSI 40 50 mm 100,26/84,71 | R$/m² (3412, 3413, 39744, 39745) | SINAPI | A |

**Grelhas, difusores e venezianas (Trox, Frigelar, 20/10/2026), R$/un:**

| Item | 147–165 mm | 197–249 mm | 300–325 mm |
|---|---|---|---|
| Grelha de aletas fixas | 78,11 (165 × 165) | 99,04 (225 × 225) | 191,38 (325 × 325) |
| Grelha de aletas móveis horizontais com registro (AG) | 40,50 (165)\* | 185,39 (225) | 285,93 (325) |
| Grelha indevassável com contramoldura | — | 185,24 (225) | 278,65 (325) |
| Difusor multivias quadrado T3 sem registro / com registro AG | — | 168,78 / 303,33 (249 × 249) | T4 com registro: 376,89 ("30"; tamanho não confirmado) |
| Veneziana com tela | 71,21 (147 × 147) | 91,52 (197 × 197) | — |

\*O preço de R$ 40,50 destoa do resto da série. Conferir no site antes de usar. Conf. C para cada item (1 loja, n = 1 por tamanho). Os demais e-commerces só tinham grelha de ralo ou veneziana de esquadria: **não confundir**.

| Item | Preço | Fonte | Conf. |
|---|---|---|---|
| **Damper corta-fogo** | **sem preço** | — | — |
| Damper de regulagem 1000 × 500 mm (insumo 44406) | **sem preço**; a composição 103285 está "sem custo". MO SINAPI: 2,5835 h de mecânico + ajudante = **R$ 202,52 SP** | SINAPI | A (só MO) |
| Grelha/difusor 400 × 400 mm (44407, 44408) | **sem preço**; composições 103286/103287 "sem custo". MO: 1,2814 h + h = **R$ 100,45 SP** | SINAPI | A (só MO) |

Fontes: https://www.frigelar.com.br/difusor-multivias-249x249-t3-quadrado-s-registro-branco-trox/p/kit5557 · https://www.frigelar.com.br/feltro-de-la-isoflex-4-para-dutos-de-ar-condicionado-120m-x-38-mm-rolo-com-25-metros/p/kit3095 · https://www.webcontinental.com.br/duto-flexivel-aluminizado-8-200mm-10-metros-005734001901/p · busca Frigelar OCC "trox", "duto" · SINAPI 09/2026 (11026–11061, 43106, 43668, 3412, 3413, 39744, 39745; CSD 103285–103287; grupo "Dutos para ar condicionado" 98325–98403 e Analítico; 96560; 88279)

---

## 10. Mão de obra e serviços

### 10.1 SINAPI 09/2026 — horas por composição e custo de MO (mecânico + ajudante; SP R$ 78,39/h-dupla; SC R$ 77,80)

| Serviço (composição) | h mecânico = h ajudante | **MO SP** | MO SC | O que inclui |
|---|---|---|---|---|
| Hi-wall 9/12k (103244/103247) | 2,5324 | **R$ 198,52** | R$ 197,02 | só fixar evaporadora + condensadora com 2 mãos-francesas, buchas, chumbadores e terminais |
| Hi-wall 18k (103250) | 2,6625 | R$ 208,71 | R$ 207,14 | idem |
| Hi-wall 24k (103253) | 2,7104 | R$ 212,47 | R$ 210,87 | idem |
| Hi-wall 30k on/off (107233) / 36k Q/F (107232) | 2,8938 / 2,7504 | R$ 226,85 / 215,60 | | idem; equipamento sem preço |
| Split duto 18k (103279) | 2,6886 | R$ 210,76 | | + vergalhão e porcas de fixação |
| Piso-teto 18k / 36k / 48–58k (103256 / 103261 / 103263–103265) | 3,9036 / 4,263 / 4,3683 | R$ 306,00 / 334,18 / 342,43 (+ guindaste a partir de 48k) | | |
| Cassete 18k / 36k / 60k (103268 / 103272 / 103276) | 3,8838 / 4,685 / 4,7679 | R$ 304,45 / 367,26 / 373,76 (+ guindaste em 60k) | | |
| Splitão 10 TR (103277) | 3,8246 | R$ 299,81 + guindaste 3,03 CHI + 0,41 CHP | | |
| Vácuo em linha frigorígena (107239) | 2,179 | **R$ 170,80** (composição SP) | R$ 169,52 | |
| Teste de estanqueidade com N₂ (107238) | 1,5762 | R$ 123,56 | | + 0,5 cilindro de N₂ (sem preço) → composição "sem custo" |
| Limpeza de linha (107240) | 2,9053 | R$ 227,75 | | + fluido R-141b ou equivalente (sem preço) |
| Carga de fluido refrigerante, até 24k (107241) | 0,0726/m | **R$ 5,68/m** | R$ 5,64/m | **só MO por metro; o gás não está incluído** |
| Carga de fluido 30–36k (107242) / > 48k (107243) | — | R$ 3,97/m / R$ 2,34/m | | idem |

**Nenhuma composição SINAPI de split inclui linha frigorígena, isolamento, dreno, cabo PP ou ponto elétrico.** Linha e dreno têm composições próprias (seções 2.4 e 5). A "103247 — fornecimento e instalação" é equipamento + fixação + 2,5 h de dupla. O SINAPI 09/2026 traz as composições novas **AF_06/2026** (janela, duto, damper, grelha, difusor, vácuo, teste N₂, limpeza, carga); boa parte está "sem custo" porque falta preço de insumo.

### 10.2 Instalação de split — outras referências (R$/un)

| Fonte (praça, data) | Escopo declarado | 9–12k | 18–24k | 30–36k | Cassete | Piso-teto | Conf. |
|---|---|---|---|---|---|---|---|
| **SIURB jul/2026** (São Paulo capital; custo sem BDI, sem desoneração) | instalação com rede frigorígena e dreno até 5 m | **679,39** (9101029) | 763,69 (18–36k, 9101030) | 763,69 | 1.002,84 (18–24k) · 1.125,21 (36–48k) | 1.178,06 (18–24k) · 1.173,75 (36–48k) | A |
| Varejo B2C WebInstala (WebContinental, nacional, 20/10/2026) | até 3 m de cobre isolado, 4 m de PP, suporte simples, furo, carga complementar e 3 m de mangueira; **exclui** ponto elétrico, dreno, embutimento, inox/galvanizado e condomínio | 1.149 / 1.199 | 1.399 / 1.349 | 1.449 / 1.449 | 1 via 12–24k: 1.589 · 18–24k: 1.689 · 28k: 2.099 · 34–48k: 2.399 · 52–60k: 2.999 | 24–34k: 1.999 · 36–48k: 2.499 · 52–60k: 3.099 | B |
| Varejo B2C Agyx (Frigelar, 20/10/2026) | pacote padrão do varejista | 1.115,07 (7–14k) | 1.347,57 (15–24k) | 1.487,07 (25–36k) | 2.138,07 (9–30k) · 2.417,07 (31–60k) | 2.231,07 (15–30k) · 2.510,07 (31–80k) | B |
| Climario (20/10/2026) | piso-teto até 5 m / até 10 m | — | — | — | — | 24–36k: 2.199 / 2.849 · 48–80k: 2.499 / 3.249 | C |
| **Compras públicas SP** (CATSER 2020, abr/2025 a out/2026; descarta lotes, multi e > R$ 2.500) | escopo misto, com e sem material | 9k: **849** (13) [387–1.084] · 12k: **756** (15) [540–920] | 18k: **640** (16) [504–905] · 24k: **785** (15) [550–1.049] | 30k: **860** (9) · 36k: **940** (5) | — | — | B |
| **Compras públicas SC** (idem) | maioria só MO, sem material | 9k: 329 (5) · 12k: **356** (12) | 18k: 315 (5) · 24k: **426** (12) | 30k: 399 (4) · 36k: 572 (2) | cassete 18k (Florianópolis, 2026): R$ 5.742,67/lote; não unitário | piso-teto 48k/60k (SC): 1.080,81 / 1.229,32 | B |
| UFMA (MA), ata 21/2026 | inclui 30 m de cabo 4 mm², cobre, esponjoso blindado, PP 4 × 2,5, suporte de cantoneira e dreno PVC 3/4" | 12k: 790 | 18k: 800 · 24k: 1.000 | 30k: 1.060 · 36k: 1.422 | — | 60k: 1.440–1.450 | B (outra praça) |
| Lar Pontual ("Base LP", SP, out/2026, sem BDI) | kit até 3 m, vácuo e teste; sem suporte (R$ 80–150) e sem ponto elétrico | **800** (R$ 450 MO + R$ 350 material) | 750–1.650 (faixa do texto) | 1.200–2.100 | 1.800–3.200 (48–60k) | idem | C |

### 10.3 Metro adicional de linha, infraestrutura seca e ponto de espera

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Metro adicional de rede (cobre, isolamento, PP 5 × 1,5 e mangueira), além de 3 m: ≤ 9k R$ 100–105 · 10–12k R$ 110 · 13–18k R$ 120 · 19–24k R$ 80–150 · 25–36k R$ 80–180 · 37–48k R$ 213–220 · > 48k R$ 220–250 por m | R$/m | Compras.gov.br, UFSM (Santa Maria/RS), mar/2026 | B (outra praça) |
| **Par de linhas frigorígenas instalado, SINAPI** (1/4" + 3/8", elastomérico 9/19 mm) + carga de fluido (MO) | R$ 94,05 + R$ 5,68 = **R$ 99,73/m SP**, sem gás, PP e dreno. Com PP 4 × 1,5 (mediana R$ 9,50) e dreno DN 25 instalado (R$ 24,88): ≈ **R$ 134/m** | SINAPI 97327, 97328, 107241, 89865 + seção 4 | A (SINAPI) / C (soma) |
| Metro adicional de tubulação isolada + interligação | R$ 35–70/m; gás extra R$ 40–80/m | Lar Pontual | C |
| "Infraestrutura para split" | R$ 179,57/m | Base Lar Pontual (SP, out/2026) | C |
| Infraestrutura civil por ponto (elétrica + dreno embutidos, antes de gesso e pintura) | R$ 350–750/ponto | Lar Pontual | C |
| Instalação em infraestrutura existente, sem material | R$ 300–550/ponto | Lar Pontual | C |
| Dreno em tubo PVC rígido 20 mm fornecido e instalado | R$ 40–65/m | Compras.gov.br, RS, mar/2026 | B |
| Canaleta PVC de acabamento para rede (com acessórios), fornecida e instalada | R$ 45–92/m | idem | B |
| **Material de um ponto de espera de 12k com 5 m de linha (cálculo, C):** 5 m de 1/4" (23,09) + 5 m de 3/8" (41,93) = R$ 325,10 · isolamento elastomérico 19 mm (1/4" e 3/8": 12,98 + 14,89 por m) = R$ 139,35 · 6 m de PP 4 × 1,5 (9,50) = R$ 57,00 · 5 m de PVC 25 (5,37) = R$ 26,85 · caixa de passagem R$ 12,38 · fita PVC R$ 6,96 | **≈ R$ 568 de material**, sem conexões de dreno, suportação, eletroduto nem MO | medianas desta base | C |

### 10.4 Manutenção / PMOC, TAB e outros

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| **Preventiva trimestral conforme PMOC, por equipamento split** | **R$ 250/visita** (mediana; 130–275; n = 21 itens) → ≈ **R$ 83/mês por equipamento** | Compras.gov.br, Florianópolis/SC, fev/2026 (janela: R$ 110–227,50) | B |
| Preventiva por split, por faixa: 9–12k R$ 180,00 · 18–24k R$ 196,67 · 30–36k R$ 229,67 por execução | | Salto/SP, jun/2026 | B |
| Preventiva com PMOC, hi-wall 7–30k e piso-teto 18–60k | R$ 250 por execução (janela R$ 225) | São José do Rio Preto/SP, dez/2025 | B |
| Preventiva de split 9–24k com PMOC (interior de SC) | R$ 50–65 por aparelho por execução | Lages/Caçador/SC, nov/2025 | B (valor atípico) |
| Elaboração e revisão de PMOC (com medições) | R$ 566–1.260; unidade de cobrança ambígua | Lages/SC, jun/2025 | C |
| Manutenção preventiva de sistema VRF (3 condensadoras, 21 cassetes, 3 renovadores de ar) | R$ 2.990 por execução | SC, nov/2025 | C |
| PMOC **por TR** | **sem preço** (nenhum contrato em R$/TR) | — | — |
| **TAB** (teste, ajuste e balanceamento) | **sem preço** | — | — |

Fontes: SINAPI 09/2026 (CSD grupo "Instalações de ar condicionado", Analítico) · SIURB jul/2026 (9101027–9101032) · https://www.webcontinental.com.br/servico-de-instalacao-de-ar-condicionado-split-high-wall-12000-btus-006189000013/p · https://www.frigelar.com.br/instalacao-ar-condicionado-split-high-wall-7000-14000-btus-frio-quente-frio-agyx/p/fglinst08 · https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/3_consultarServico?codigoItemCatalogo=2020&estado=SP · …&codigoItemCatalogo=2771&estado=SC · https://portalpadrao.ufma.br/transparencia/administrativo/contratos/BEMFRIOSERVICOSLTDACTN1892026ATADEREGISTRODEPREOSN21.pdf · https://larpontual.com.br/portal/ferramentas/base-larpontual/instalacao-de-ar-condicionado · https://larpontual.com.br/portal/valor-instalacao-ar-condicionado

---

## 11. Fluido refrigerante e nitrogênio

| Item | R$/kg (mediana) | Faixa | n | Lojas | Conf. |
|---|---|---|---|---|---|
| **R-410A, cilindro de 11,3–11,35 kg** | **R$ 90,63/kg** (≈ R$ 1.024/cilindro) | 71,68–148,75 | 8 | Frigelar (EOS R$ 890; Honeywell Genetron R$ 810), Friopeças (RLX R$ 985, R$ 1.048, Chemours R$ 1.299), Climario (JCM R$ 1.101), Obramax (RLX R$ 999,90), WebContinental (EOS R$ 1.680,90) | A |
| R-410A, lata de 650–750 g | R$ 129/kg | 106,53–221,20 | 6 | Climario, Friopeças, Obramax, Frigelar, WebContinental | A |
| **R-32, cilindro de 3 kg** | **R$ 119,44/kg** (≈ R$ 358/cilindro) | 99,63–139,97 | 4 | Frigelar (EOS R$ 387), Climario (JCM R$ 298,88), Friopeças (Vix R$ 329,62), Obramax (RLX R$ 419,90) | B |
| R-32, lata de 650–700 g | R$ 99,90 (650 g, RLX) e R$ 123,90 (700 g, Hiatsu) → R$ 154–177/kg | | 2 | Obramax, WebContinental | C |
| R-32 em cilindro grande (7–9 kg) | **sem preço** (nenhuma oferta) | | 0 | — | — |
| Nitrogênio (cilindro/recarga) | **sem preço**; o SINAPI tem o insumo 45383 "cilindro de N₂ para refrigeração, 1 m³ (7 L)" **sem preço** | | 0 | — | — |

O R-32 sai **mais caro por kg** que o R-410A porque só é vendido em embalagem pequena. Na carga adicional, usar o kg do manual do fabricante para a metragem excedente.

Fontes: https://www.frigelar.com.br/gas-refrigerante-r410a-eos-cilindro-de-1134kg/p/kit5357 · https://www.frigelar.com.br/gas-refrigerante-r32-eos-cilindro-de-3kg/p/kit6487 · busca VTEX friopecas/climario/obramax/webcontinental "gas refrigerante r410a", "r32"

---

## 12. Índices globais — ORDEM DE GRANDEZA (não usar como orçamento)

| Sistema | Índice | Como foi obtido | Conf. |
|---|---|---|---|
| Split hi-wall inverter (só equipamento) | **R$ 2.230–2.890/TR** (9k: 2.887 · 12k: 2.455 · 18k: 2.391 · 24k: 2.273 · 30k: 2.227 · 36k: 2.337) | mediana e-commerce "só frio" ÷ TR | C (cálculo) |
| Split hi-wall equipamento + instalação até 5 m | **≈ R$ 2.600–3.800/TR** (12k ≈ R$ 3.200/TR) | equipamento + mediana de instalação SIURB/compras SP | C (cálculo) |
| Split com infra seca (ponto de espera) | ≈ + R$ 570 de material por ponto (seção 10.3) + MO de infra (R$ 350–750/ponto, C) | | C |
| VRF fornecido e instalado (retrofit) | **R$ 3.900–5.100/HP** (p25–p75) | compras públicas PA 2025 | B/C |
| VRF em **R$/TR** | **sem conversão confiável**: o HP nominal de VRF varia por fabricante (não é 1 TR) | — | — |
| Chiller fornecido e instalado (só a central) | **R$ 4.900–5.900/TR** | 2 compras públicas (SP 2025, RJ 2025) | C |
| Sistema de água gelada completo (R$/TR) | **sem preço** | — | — |
| R$/m² climatizado (qualquer sistema) | **sem fonte**. Montar como R$/TR × densidade de carga do projeto. Regra de bolso de BTU/m² não é norma (ver brief) | — | — |

---

## 13. Metodologia de coleta (para a squad refazer)

**Data da coleta:** 20/10/2026 (dia útil). **Praça do preço online:** nacional (CEP padrão das lojas).

1. **SINAPI.** Baixar `https://www.caixa.gov.br/Downloads/sinapi-relatorios-mensais/SINAPI-{AAAA}-{MM}-formato-xlsx.zip`. A Caixa exige *cookie*: usar `curl -c cj -b cj -L`. Abrir `SINAPI_Referência_{AAAA}_{MM}.xlsx`, abas ISD/CSD (sem desoneração) ou ICD/CCD. Colunas SP e SC. A aba **Analítico** traz a explosão das composições (coeficientes, situação "com/sem preço") e a coluna **%AS** das composições indica preço atribuído de SP em SC. Código individual pode ser conferido em `https://orcamentor.com/insumo/{codigo}/`. Scripts usados: `dump_sinapi.py` (gera ISD/CSD.tsv com SP/SC/PR/RS), `analitico.py` (explode composições) e `duto_parcial.py` (custo parcial de composição "sem custo", com a lista do que falta). Grupos de composição de HVAC no CSD: "Instalações de ar condicionado", "Instalações de ar condicionado em cobre", "Drenagem de ar condicionado", "Dutos para ar condicionado" e "Rasgos e Fixações" (suporte de duto).
2. **SIURB (SP capital).** Página `https://prefeitura.sp.gov.br/web/obras/tabelas_de_custos`, arquivo "onerada-sem-des-custos-unit-edif-{mês}-{ano}". É `.xls` antigo: ler com `xlrd` (script `xls_dump.py`). Capítulo 9101xxx = ar-condicionado.
3. **E-commerce VTEX** (API pública `GET https://www.{loja}.com.br/api/catalog_system/pub/products/search?ft={termo}&_from={0..}&_to={+49}`; preço em `items[].sellers[0].commertialOffer.Price`; estoque em `AvailableQuantity`). Lojas: **webcontinental, friopecas, climario, poloar** (refrigeração), **telhanorte, obramax, dimensional, copafer, andra** (material). **Não são VTEX/sem API:** Leveros (404), Dufrio (Magento: busca HTML `https://www.dufrio.com.br/catalogsearch/result/index/?p={n}&product_list_limit=36&q={termo}`, nome no `aria-label` e preço no `data-price-amount` = PIX; o preço "por" aparece no `<span class="price">`), Leroy Merlin (rota inexistente), Carrefour/Cassol (403).
4. **Frigelar** (Oracle Commerce Cloud): `GET https://www.frigelar.com.br/ccstoreui/v1/search?Ntt={termo}&Nrpp=100&No={offset}`; preço em `sku.activePrice`; `parentCategory.displayName` lista os estados onde o item é vendido (ex.: "São Paulo", "Santa Catarina").
5. **Termos usados:** "tubo cobre", "tubo de cobre", "cobre flexivel", "cobre panqueca", "cobre rigido", "barra cobre", "cobre 7/8", "cobre 1.1/8", "cano cobre", "NBR 7541"; "isolamento elastomerico", "isolante elastomerico", "elastomerico 9/13/19", "tubo isolante", "esponjoso", "armaflex", "k-flex", "epex", "fita aluminizada", "fita aluminio", "fita pvc ar condicionado"; "cabo pp 4x1,5", "cabo pp 4x2,5", "cabo pp 4 vias", "cabo blindado", "cabo shield"; "mangueira dreno", "bomba dreno", "mini bomba"; "suporte condensadora", "coxim", "base condensadora"; "caixa passagem split", "caixa de dreno"; "split inverter {9000…36000}", "cassete", "piso teto", "split duto", "multi split", "vrf", "chiller"; "exaustor banheiro", "ventokit", "exaustor axial", "duto flexivel", "grelha", "difusor", "trox", "damper", "la de vidro", "chapa galvanizada"; "fluido refrigerante", "gas r410a", "r32", "nitrogenio".
6. **Filtros mecânicos** (scripts `cobre.py`, `equip.py`, `show.py`): excluir conexões e ferramentas; tirar capacidade/Ø/espessura/comprimento do nome; dividir rolo pelo comprimento; desduplicar por loja + SKU; descartar preço 0 e estoque 0. **Revisão manual obrigatória:** "cobreado", serviço de instalação misturado com equipamento ("Webinstala", "Agyx"), anúncio por metro avulso, par × unidade.
7. **Compras públicas:** `GET https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/3_consultarServico?pagina={n}&tamanhoPagina=500&codigoItemCatalogo={CATSER}&estado={UF}&dataCompraInicio=AAAA-MM-DD&dataCompraFim=AAAA-MM-DD`. CATSER úteis: **2020** (instalação/montagem de AC), **2771** (manutenção/limpeza, onde cai o PMOC), **22454** (manutenção de sistema central), **3492** (manutenção de aparelho de parede), **2054** (instalação de sistemas de refrigeração: chiller), **2038** (ventilação/exaustão). Script `pp_inst.py`: tira o BTU do texto, separa tipo, descarta desinstalação/lote/multi. **Atenção:** o preço "unitário" às vezes é o total do lote.
8. **Indicadores:** LME na Westmetall (tabela LME_Cu_cash); PTAX na API Olinda/BCB.
9. **Onde estão os dados brutos e scripts desta coleta:** `$MVC_BIBLIOTECA/hvac/D-work/` (subpastas `raw/` com JSONL por tema, `scripts/`, `sinapi/` e `siurb/`). **A pasta é temporária da sessão:** copiar para o repositório da squad se for reutilizar.
10. **Periodicidade sugerida:** SINAPI e SIURB a cada publicação (mensal e semestral); cobre e cabo quando a LME × PTAX variar mais de 10%; equipamento a cada trimestre e na virada de verão (out–jan), quando o preço de split sobe.

**Limite desta coleta:** o orçamento de buscas web da sessão acabou no meio do trabalho. Itens que dependiam de busca aberta (VRF por fabricante, dutos fabricados, damper, TAB, PIR, ventilador de garagem, nitrogênio) ficaram "sem preço".

---

## 14. Lacunas e incertezas

1. **VRF**: não há preço de condensadora por HP, de evaporadora por tipo nem de refnet em fonte aberta. O R$ 4.206/HP vem de **um** pregão (PA, 2025) de retrofit, com escopo não verificado. Para VRF, só cotação de fabricante.
2. **Dutos**: as composições SINAPI AF_03/2024 existem, mas estão "sem custo" (falta canto TDC #18, silicone e custo de máquinas). O custo parcial calculado (R$ 199–228/m² sem isolamento; R$ 326–372/m² com manta colada) é **piso**. Sem preço de mercado para duto PIR, duto flexível isolado e damper corta-fogo.
3. **TAB, PMOC por TR, nitrogênio, base de condensadora, exaustor *inline*, ventilador de garagem por vazão**: sem amostra.
4. **Polietileno esponjoso**: a unidade de venda (barra de 2 m ou metro) não foi confirmada. Se for metro, o e-commerce dobra.
5. **Rolo de 15 m da Frigelar** ~40% abaixo do SINAPI e do varejo: não foi verificado se é preço promocional estável ou se depende de praça. O preço é o mesmo para todas as marcas e bitolas, o que sugere tabela própria.
6. **SC no e-commerce**: o preço online é nacional; **frete para SC não coletado**. O diferencial SC usado é o SINAPI (+18,6% em equipamento; −23% no PVC; ~0 no cobre). Não houve coleta em loja física de Florianópolis.
7. **Compras públicas**: escopo heterogêneo (com ou sem material, alturas, metragens). Em SC, os valores (R$ 300–430 por instalação) parecem só MO e destoam de SP.
8. **SIURB**: o analítico das composições 9101xxx não foi lido. Ignora-se o que entra além da "rede frigorígena e dreno até 5 m" (suporte? elétrica?).
9. **Elastomérico**: n baixo em 9 mm e 25 mm (1 oferta), além de anomalias na Frigelar (3/8" × 19 mm a R$ 51,89 e 1 3/8" × 25 mm abaixo de 1 1/8" × 25 mm). Tratar como C.
10. **Chiller**: R$/TR com n = 2 e escopos diferentes.

## 15. O que um levantador/analista de projeto erra aqui

1. **Tubo hidráulico no lugar de frigorígeno:** usar SINAPI classe A/E (DN 22/28 mm) para linha de split ou VRF. O diâmetro externo é diferente (28 mm ≠ 1 1/8" = 28,58 mm), as conexões não casam e a especificação é outra. O frigorígeno é especificado em polegada, recozido ou rígido, com parede definida pelo fabricante.
2. **Preço por metro avulso em quantidade de obra:** o metro cortado custa 2× o rolo de 15 m. Para mais de ~10 m por bitola, precificar rolo e somar a perda.
3. **Espessura de isolamento trocada:** o código SINAPI 39740 (3/4" × **32 mm**, de água gelada) usado numa linha de split inflaciona 3×. O SINAPI pula de 9 mm (1/4") para 19 mm e depois para 32 mm (≥ 3/4"). Ler a espessura no projeto.
4. **Esponjoso (PE) no lugar de elastomérico** (ou o inverso): 5 a 10× de diferença de preço e de desempenho (barreira de vapor, UV, classe de reação ao fogo). Trocar é reengenharia; precisa de aprovação, não é ajuste de levantamento.
5. **Cabo "cobreado" (CCA)** anunciado como PP de cobre: barato e não conforme. Excluir.
6. **Unidade de venda**: barra de 2 m × metro; suporte por par × unidade; rolo de 5/15/25/100 m; cilindro de 0,65/3/11,3 kg. Ler a ficha.
7. **SINAPI "fornecimento e instalação" de split não é instalação completa:** a 103247 não tem linha, isolamento, dreno nem elétrica. Somar as composições de linha (97327–97330, **uma por tubo**: o split tem dois), de dreno (89865 etc.), de caixa de passagem e de elétrica. A "carga de fluido" 107241 é **só MO por metro**, sem gás. A "refinete — instalação" é só MO, sem a peça.
8. **SINAPI SC com preço de SP embutido:** mão-francesa, elastomérico e PE não têm coleta em SC. A composição usa o preço de SP (coluna %AS > 0). Não vender isso como "preço SC".
9. **Piso-teto SINAPI 30% a 80% acima do varejo** e hi-wall SINAPI abaixo: quem adota SINAPI cego erra nos dois sentidos.
10. **Comparar split só pela capacidade:** ciclo quente/frio custa +11% a +26%; marca premium +45% a 58% sobre a faixa C; kit multi-split muda de preço conforme o tipo de evaporadora.
11. **Pacote de instalação B2C somado à infra seca:** o pacote "até 3 m" já traz cobre, PP e mangueira. Em prédio com infra pronta, cobrar só "instalação em infra existente" (R$ 300–550). Somar os dois é contar o material duas vezes.
12. **Metro adicional sem escopo:** de R$ 35 a 250/m conforme a fonte. Definir o que entra (cobre + isolamento + PP + dreno + carga de gás + suportação) antes de usar o número.
13. **Duto flexível de exaustão (alumínio nu) precificado como duto de insuflamento isolado,** ou grelha de ralo e veneziana de esquadria no lugar de grelha de ar: o nome engana na busca.
14. **R$/HP de VRF convertido em R$/TR como se 1 HP = 1 TR:** não é. Usar a capacidade em kW da tabela do fabricante.
15. **Preço unitário de compra pública que é total de lote** (ex.: "R$ 279.750 por unidade" de instalação 9k em SC): sempre conferir quantidade e descrição.
16. **Gás:** precificar a carga adicional com R-32 de lata pequena (R$ 150–180/kg) quando a obra compra cilindro (R$ 90–120/kg), ou esquecer que a carga de fábrica cobre só a metragem padrão do equipamento.
