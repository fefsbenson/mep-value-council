> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Split — tubulação frigorígena por capacidade: Midea/Springer/Carrier, Gree, Elgin, Fujitsu (+TCL/Philco/Hitachi)

Fork da Missão C, item 1. Levantado em 20/10/2026. Pasta dos PDFs: `$MVC_BIBLIOTECA/hvac/C-manuais/` (o `.txt` de mesmo nome é a extração `pdftotext -layout`).
Página = página do PDF (verificada com `pdftotext -f N -l N`). Quando o PDF só abriu via pdfminer (sem paginação), cito o item/seção do manual.
Confiança: A = lido no manual/catálogo técnico do fabricante; B = fonte secundária; C = anúncio de varejo/inferência.

## 0. Documentos usados

| Arquivo | Documento (rev.) | Modelos | URL |
|---|---|---|---|
| midea-airstill-hiwall-inverter-IOM.pdf | IOM "Midea Vertu Plus" Split Hi Wall Inverter R32 — "IOM SHW Inverter Midea Airstill - B - 11/20" | 42BVQA12M5 / 38BVQA12M5 | https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-midea-airstill-12000-btu-h-quente-frio/IOM-SHW-Inverter-Midea-Airstill-B-11-20-view2.pdf |
| midea-alleasypro-instalacao.pdf | IOM Midea All Easy - A - 09/20 (R-410A) | 42AVQA12M5 / 38AVQA12M5 | https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-midea-all-easy-pro-com-wi-fi-12000-btu-h-quente-frio/Manual%20de%20Instala%C3%A7%C3%A3o.pdf |
| springermidea-airvolution-instal.pdf | IOM Split Hi Wall Inverter Springer Midea 256.09.139 - A - 09/21 (R-410A) | 42AFV_09/12/18/22 + 38TV | https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-springer-midea-airvolution-inverter/Manual%20de%20Instala%C3%A7%C3%A3o.pdf |
| springermidea-33k-inverter-IOM.pdf | IOM "Midea 30k R-410A" 256.08.792 - A - 03/18 (PDF corrompido p/ pdftotext; lido via pdfminer) | 42MB / 38MBQA33 | https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-springer-midea-33000-btu-h-quente-frio-inverter/256.08.792_IOM-SHW-SpringerMidea33k-Inverter-A-03-18-view.pdf |
| midea-cassete-4vias-inverter-18k-instal.pdf | IOM Split Cassette Inverter Carrier 40KVQA18C5/22C5 (rev. C 04/22) R-410A | 40KVQA + 38TVQA | https://www.midea.com/content/dam/midea-aem/br/climatizacao/pisoteto-e-cassette/split-cassette-4-via-inverter-18-000-btuh-quentfrio/Manual%20de%20Instala%C3%A7%C3%A3o.pdf |
| midea-cassete-1via-inverter-instal.pdf | IOM Split Cassette Inverter 40KVQOA (rev. C 10/22) R-410A | 40KVQOA18/22 + 38TVQA | https://www.midea.com/content/dam/midea-aem/br/climatizacao/pisoteto-e-cassette/split-cassete-inverter-1-via/Manual%20de%20Instala%C3%A7%C3%A3o.pdf |
| carrier-cassete-inverter-40KVCB-IOM.pdf | IOM Split Cassette Inverter Carrier 256.09.092 - C - 02/20 R-410A | 40KVCB30/36/48/60 + 38CCVA | https://www.midea.com/content/dam/midea-aem/br/climatizacao/pisoteto-e-cassette/cassette-18000-btu-h-frio/256.09.092_IOM-Split-Cassette-Inverter-Carrier_40KVCB-C-02-20-view.pdf |
| gree-gtop-auto-inverter-R32.pdf | Manual G-Top Auto Inverter R32 REV00 | GWC/GWH09ATA…GWC/GWH30ATEXF | https://gree.com.br/wp-content/uploads/2025/02/Manual-G-TOP-AUTO-INVERTER_R32_REV00-full.pdf |
| gree-gdiamond-auto-inverter.pdf | Manual G-Diamond Auto Inverter | GWC/GWH09ACA…24ACE | https://gree.com.br/wp-content/uploads/2025/02/Manual-G-DIAMOND-AUTO-INVERTER-Full.pdf |
| gree-gclassic-inverter-2026.pdf | Manual G-Classic Inverter 2026 REV05 | GWC/GWH09…30ATEXF, 27ATE | https://gree.com.br/wp-content/uploads/2026/05/Manual-G-CLASSIC-INVERTER_2026_REV05-full_SITE_.pdf |
| gree-gprime-inverter-compact-2026.pdf | Manual G-Prime Inverter Compact 2026 Rev.002 (linha comercial R-32) | GKC24/36/54 (cassete), GTC36/56 (piso-teto) | https://gree.com.br/wp-content/uploads/2026/04/2026Manual-G-Prime-Inverter-Compact-Rev.002_full.pdf |
| gree-cassete-inverter-60k-rev05.pdf (= gree-cassete-inverter.pdf, cópia idêntica do webarcondicionado) | Manual K7 Inverter REV05 01/2020 R-410A | GKH18…60D3FI + GUHD | https://gree.com.br/wp-content/uploads/2025/02/Manual-K7-INVERTER-REV05-01.2020.pdf |
| gree-cassete-inverter-R410-rev001.pdf | Manual Cassete Inverter R410 Rev.001 (só imagem; lido por renderização) | GKH24/36/60D3FI | https://gree.com.br/wp-content/uploads/2025/02/Manual-CASSETE-INVERTER-Rev.001-full.pdf |
| gree-pisoteto-GTH36-60-D3CI.pdf | Manual Piso-teto Série U-Match R410A | GTH36D3CI/GHCN36ND3CO; GTH60D3CI/GHCN60NF3CO/NH3CO | https://pdf.webarcondicionado.com.br/gree/manual/usuario/piso-teto-gree-GTH36D3CI-GHCN36ND3CO-GTH60D3CI-GHCN60NF3CO-GTH60D3CI-GHCN60NH3CO.pdf |
| gree-pisoteto-inverter-R410-rev001.pdf | Manual Piso-Teto Inverter R410 Rev.001 (só imagem) | GTH36D3FI, GTH60D3FI + GUHD | https://gree.com.br/wp-content/uploads/2025/02/Manual-Piso-Teto-Inverter-Rev.001-full.pdf |
| gree-splitinverter-GWC09-24-D3DNC1F.pdf | Manual split inverter Gree (R-410A, linha antiga) | GWC/GWH09MA…24MD-D3DNC1F | https://pdf.webarcondicionado.com.br/gree/manual/usuario/split-inverter-gree-GWC09MA-D3DNC1F-GWH09MA-D3DNC1F-GWC12MB-D3DNC1F-GWH12MB-D3DNC1F-GWC18MC-D3DNC1F-GWH18MC-D3DNC1F-GWC24MD-D3DNC1F-GWH24MD-D3DNC1F.pdf |
| gree-catalogo-2026.pdf | Catálogo de produtos Gree 2025B/2026 (sem dados de tubulação) | — | https://gree.com.br/wp-content/uploads/2025/09/Catalogo_de_Produtos_2025B.pdf |
| elgin-hjfc-hjqc-instalacao.pdf | Manual de Instalação Split High Wall (HJFC/HJQC), R-32 (PDF criado 29/12/2025) | HJFI/HJQI09…30C2W* + HJFE/HJQE…C2C* | https://content.elgin.com.br/assets/arquivos/portal-apoio-novo/0A97E170674D8468DA7986CAE922C24C.pdf |
| fujitsu-catalogo-hiwall-premium-ASBG-R32.pdf | Catálogo técnico High Wall Premium R32 (jan/2025, rev. 05) | ASBG09-24CMBA/KMBA, ASBH27/31CMTA/KMTA | https://www.generalww.com/shared/br/pdf-fcbr-ctlg-split-wall-r32-pr-05.pdf |
| fujitsu-catalogo-hiwall-essencial-ASKA-R32.pdf | Catálogo técnico High Wall Essencial R32 (rev. 04) | ASKA09-36CPBA/KPBA + AOKA | https://www.generalww.com/shared/br/pdf-fcbr-ctlg-split-wall-r32-es-04.pdf |
| fujitsu-catalogo-cassete-AUBH-R32.pdf | Catálogo técnico Cassete R32 (rev. 03) | AUBH18-54 + AOBH | https://www.generalww.com/shared/br/pdf-fcbr-ctlg-cassete-r32_03.pdf |
| fujitsu-catalogo-teto-ABBH-R32.pdf | Catálogo técnico Teto R32 (rev. 04) | ABBH18-54KRTA + AOBH | https://www.generalww.com/shared/br/pdf-fcbr-ctlg-teto-r32_04.pdf |

Índices de manuais: Gree https://gree.com.br/manuais/ ; Fujitsu BR https://www.generalww.com/br/support/downloads/split/index.html (só catálogo + manual de operação; não publica manual de instalação nem linha duto).

---

## 1. Midea / Springer Midea / Carrier (Midea Carrier Brasil)

### 1.1 Tabela por modelo

| Linha / modelo (evap/cond) | BTU/h | Tipo | Refrig. | Ø líquido | Ø sucção | Pré-carga (m) | Máx. (m) | Desnível máx. (m) | Mín. (m) | Carga adic. | Fonte (arquivo, pág.) | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Midea Vertu Plus/Airstill 42BVQA12M5/38BVQA12M5 | 12k | hi-wall | R-32 | 6,35 (1/4") | 9,52 (3/8") | 5 | 25 **equivalente** (C.M.E.) | 10 | 2 | 12 g/m acima de 5 m (sobre comprimento linear) | midea-airstill…, p16–17, 25, 37 | A |
| Midea All Easy 42AVQA12M5/38AVQA12M5 | 12k | hi-wall | R-410A | 1/4" | 3/8" | 5 | 25 equiv. | 10 | 2 | 15 g/m acima de 5 m | midea-alleasypro…, p15, 23, 33 | A |
| Springer Midea 42AFV_09/38TV_09 | 9k | hi-wall | R-410A | 1/4" | 3/8" | 7,5 | 25 equiv. | 10 | 2 | 9 g/m acima de 7,5 m | springermidea-airvolution…, p24, 32, 44 | A |
| Springer Midea 42AFV_12/38TV_12 | 12k | hi-wall | R-410A | 1/4" | **1/2"** | 7,5 | 25 equiv. | 10 | 2 | 11 g/m | idem p24, 32, 45 | A |
| Springer Midea 42AFV_18/38TV_18 | 18k | hi-wall | R-410A | 1/4" | 1/2" | 7,5 | 30 equiv. | 20 | 2 | 10 g/m | idem p24, 32, 46 | A |
| Springer Midea 42AFV_22/38TV_22 | 22k (6,74 kW = "23.000" na ficha) | hi-wall | R-410A | 3/8" | 5/8" | 7,5 | 30 equiv. | 20 | 2 | 12 g/m | idem p24, 32, 47 | A |
| Springer Midea 42MB/38MBQA33 | 33k | hi-wall | R-410A | 3/8" | 5/8" | 5 | 50 equiv. | 25 | 2 | 30 g/m acima de 5 m | springermidea-33k…, itens 6.1 e 6.7 | A |
| Carrier 40KVQA18C5 / 38TVQA18 | 18k | cassete 4 vias | R-410A | 1/4" | 1/2" | 5 (*ver nota a*) | 30 equiv. | 20 | 2 | 10 g/m | midea-cassete-4vias…, p28–29, 36 | A |
| Carrier 40KVQA22C5 / 38TVQA22 | 22k | cassete 4 vias | R-410A | 1/4" | 5/8" | 5 | 30 equiv. | 20 | 2 | 12 g/m | idem | A |
| Midea 40KVQOA18C5 / 38TVQA18 | 18k | cassete 1 via | R-410A | 1/4" | 1/2" | 5 | 30 equiv. | 20 | 2 | 10 g/m | midea-cassete-1via…, p27–28, 35 | A |
| Midea 40KVQOA22C5 / 38TVQA22 | 22k | cassete 1 via | R-410A | 1/4" | 5/8" | 5 | 30 equiv. | 20 | 2 | 12 g/m | idem | A |
| Carrier 40KVCB30C5 / 38CCVA30 | 30k | cassete | R-410A | 3/8" | 3/4" até 10 m (7/8" recomendado); 7/8" de 10 a 30 m | **só 500 g de fábrica** (*nota b*) | 30 equiv. | 10 | 2 | C1 (até 7,5 m) 2.550 g; adicionar C3 = 2.050 g + 30 g/m acima de 7,5 m | carrier-cassete-40KVCB…, p25–26, 34 | A |
| Carrier 40KVCB36C5 / 38CCVA36 | 36k | cassete | R-410A | 3/8" | idem 30k | só 500 g | 30 equiv. | 10 | 2 | C1 2.500 g; C3 2.000 g + 30 g/m | idem | A |
| Carrier 40KVCB48C5 / 38CCVA48 | 48k | cassete | R-410A | 3/8" | 7/8" até 10 m (1" recomendado); 1.1/8" de 10 a 30 m | só 500 g | 30 equiv. | 10 | 2 | C1 3.350 g; C3 2.850 g + 35 g/m | idem | A |
| Carrier 40KVCB60C5 / 38CCVA60 | 60k | cassete | R-410A | 3/8" | idem 48k | só 500 g | 30 equiv. | 10 | 2 | C1 3.200 g; C3 2.700 g + 50 g/m | idem | A |

Notas:
- (a) 38TVQA18 sai de fábrica com 1.075 g; o manual manda **adicionar 25 g** para fechar 1.100 g já para 5 m (p36). A 38TVQA22 sai com 1.450 g (suficiente p/ 5 m). [A]
- (b) 38CCVA (cassete 30–60k Carrier) sai **só com carga de 500 g** (C2): a carga de operação é feita em campo. Ex. do manual (38CCVA36, CL = 10,5 m): 2.000 + 3 × 30 = 2.090 g a adicionar (p34–35). **Para levantamento: comprar R-410A (≈2–3 kg por conjunto) mesmo com linha curta.** [A]
- Midea/Carrier trabalham com **comprimento máximo EQUIVALENTE**: C.M.E. = C.L. + nº de conexões(curvas) × 0,3 m; o C.M.E. "já inclui o desnível, curvas e restrições" (Airstill p17; AirVolution p24–25). A carga adicional é calculada sobre o **comprimento linear** (C.L.). [A]
- Sifão na sucção a cada 3 m de subida quando a condensadora está acima da evaporadora; sem sifão quando abaixo; caimento da sucção no sentido evap→cond (Airstill p16–18). [A]
- Raio mínimo de dobra 100 mm (Airstill p18). Cortar o tubo 30–40 mm a mais que o estimado (p20). Loops ou flexíveis antivibração em cada linha; **isolar sucção e expansão separadamente**; proteger da radiação solar (p16–17). [A]

### 1.2 Requisitos gerais (Midea/Carrier)

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Espessura mínima de parede do cobre | 0,80 mm para 1/4", 3/8", 1/2", 5/8"; pode ser menor se o tubo for homologado para 3.792 kPa (550 psig) | Airstill p18; All Easy; AirVolution p26; 33k item 6.1 | A |
| Idem, cassete 30–60k | 0,80 mm (3/8"–3/4"); **1,32 mm para 7/8"** | carrier-cassete-40KVCB p27 | A |
| Teste de estanqueidade com N2 | pressão máxima de teste 3.792 kPa (550 psig), com regulador | Airstill p23 | A |
| Vácuo | 33,3–66,7 Pa (250–500 µmHg); após parar a bomba, estabilização em torno de 93,3 Pa (700 µmHg) em ≥20 min indica sistema seco e estanque; subida contínua = vazamento | Airstill p23–24 | A |
| Torque | só a porca/tampa do corpo da válvula: 15–18 N·m; porcas flare "conforme tabela de torques" (tabela não reproduzida no texto extraído) | Airstill p20 | A (parcial) |
| Alimentação elétrica | **pela condensadora** (alimentação e aterramento) — hi-wall e cassete | Airstill p27; AirVolution p35; Carrier cassete p38 | A |
| Circuito / disjuntor | circuito independente; disjuntor de fácil acesso; bitola/disjuntor "ver NBR 5410"; fiação ≥ 1,25 × corrente de plena carga; disjuntor < corrente suportada pelo cabo | Airstill p27, 37; 33k item 8.3; AirVolution | A |
| Tipo de cabo | PVC/EB 105 °C 750 V (IEC 60227-3 / ABNT NBR 9117:2006) ou PVC/EB 70 °C 750 V (NBR 6418) | 33k item 8.1 | A |
| Cabo de comunicação (cassete inverter) | A/B tipo PP > 0,5 mm², preferencialmente par trançado; blindado (blindagem aterrada numa ponta) se não der para afastar de potência | Carrier cassete p38 | A |
| Afastamentos da condensadora (hi-wall 12k) | figura: 300 mm, 600 mm, 600 mm e **2,0 m na descarga**; base firme com calços de borracha | Airstill p11 (Fig. 3–4) — rótulos de lado não legíveis no texto | A/B |
| Afastamentos (33k) | 150 mm, 600 mm, 2,0 m e 2,3 m (figura) | 33k item 5.5 | B (lado não identificado) |
| Dreno | linha de dreno ≥ 19,05 mm (3/4") com **sifão logo após a saída**, escorvado na partida | Airstill p8 | A |

---

## 2. Gree (gree.com.br/manuais)

### 2.1 Hi-wall R-32 atuais (G-Top Auto, G-Diamond Auto, G-Classic 2026)

| Linha | BTU/h | Ø líquido | Ø sucção | Pré-carga | Máx. (m) | Desnível (m) | Mín. (m) | Carga adic. (g/m) frio / quente-frio | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| G-Top Auto Inverter (GWC/GWH09ATA) | 9k | 1/4" | 3/8" | 5 m | 15 | 10 | 2 | 12 / 16 | gree-gtop-auto…, p38 (tabela, renderizada), p32 | A |
| G-Top Auto (GWC/GWH12ATC) | 12k | 1/4" | 3/8" | 5 m | 20 | 10 | 2 | 12 / 16 | idem | A |
| G-Top Auto (GWC/GWH18ATD) | 18k | 1/4" | 1/2" | 5 m | 25 | 10 | 2 | 12 / 16 | idem | A |
| G-Top Auto (GWC/GWH24ATE) | 24k | 1/4" | 1/2" | 5 m | 25 | 10 | 2 | 20 / 20 | idem | A |
| G-Top Auto (GWC/GWH30ATEXF) | 30k | **1/4"** | 5/8" | 5 m | 25 | 10 | 2 | 12 / 40 (como impresso) | idem | A |
| G-Diamond Auto (09ACA/12ACC/18ACD/24ACE) | 9/12/18/24k | 1/4" | 3/8" (9, 12k); 1/2" (18, 24k) | 5 m | 15 / 20 / 25 / 25 | 10 | 2 | 12/16 (9–18k); 20/20 (24k) | gree-gdiamond…, p38, p33 | A |
| G-Classic Inverter 2026 | 9/12/18/24/27/30k | 1/4" | 3/8" (9, 12k); 1/2" (18, 24, 27k); 5/8" (30k) | 5 m | 15 / 20 / 25 / 25 / 25 / 25 | 10 | 2 | 12/16 (9–18k); 20 (24k ATE); 16 (24k ATD-D6DNA2); 20 (27k); 12/40 (30k) | gree-gclassic-2026, p52–55, p42 | A |

Requisitos Gree hi-wall R-32:
- Cabo de interligação evap–cond: **4 × 1,5 mm² / 1 kV** (G-Top Auto p33; G-Diamond; G-Classic). [A]
- "Bitola mínima / disjuntor": G-Top Auto e G-Diamond = "Verificar NBR 5410" (p38); G-Classic 2026 informa **1,5 mm² (9–18k) e 2,5 mm² (24, 27, 30k)** (p52–55). [A]
- Torque das porcas flare (G-Top Auto p25): 1/4" 15–20 N·m; 3/8" 30–40; 1/2" 45–55; 5/8" 60–65; 3/4" 70–75. [A]
- "As tubulações devem ser isoladas separadamente" (p21, p25). Raio mínimo de flexão 10 cm (p30) (texto "semidiâmetro mínimo de flexão do tubo é de 10 cm"). [A]
- Afastamentos (G-Top Auto p21, figura renderizada): evaporadora — 15 cm do teto, 15 cm das paredes laterais, 300 cm livres à frente, ≥250 cm do piso. Condensadora de descarga vertical — 65 cm acima, 30 cm de paredes, 50 cm da obstrução. Condensadora horizontal — 30 cm atrás, 30 cm e 50 cm laterais, **200 cm à frente**, 50 cm acima; coxim de borracha obrigatório no piso. [A]
- R-32: o manual exige verificar área mínima do ambiente pela carga total (fábrica + adicional) (p21). [A]

### 2.2 Hi-wall R-410A (linha antiga GWC/GWH..D3DNC1F)

| BTU/h | Ø líq./suc. | Máx. (m) | Desnível (m) | Fonte | Conf. |
|---|---|---|---|---|---|
| 9k | 1/4" / 3/8" | 15 | 10 | gree-splitinverter-GWC09-24…, p11 (impressa 9) | A |
| 12k | 1/4" / 3/8" | 20 | 10 | idem | A |
| 18k | 1/4" / 1/2" | 25 | 10 | idem | A |
| 22k (modelo "24") | 1/4" / 1/2" | 25 | 10 | idem | A |
Pré-carga G-Top/Eco Garden R-410A: 7,5 m (webarcondicionado, 30/11/2021, cita manual Gree; tabela g/m só em imagem) — https://webarcondicionado.com.br/carga-de-gas-refrigerante-no-ar-condicionado-gree [B]

### 2.3 Cassete e piso-teto Gree

| Modelo | BTU/h | Refrig. | Ø líq./gás | Pré-carga | Máx. (m) | Desnível (m) | Mín. (m) | Carga adic. | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| GKH18D3FI-GUHD18ND3FO (cassete) | 18k | R-410A | 1/4" / 1/2" | 7,5 m | 20 | 15 | 3 | — | gree-cassete-60k-rev05, p11 | A |
| GKH24D3FI-GUHD24 | 24k | R-410A | 3/8" / 5/8" | 7,5 m | 30 (rev05) / **50 (Rev.001)** | 15 | 3 | 60 g/m | rev05 p11, p17, p24; Rev.001 p12 | A |
| GKH30D3FI-GUHD30 | 30k | R-410A | 3/8" / 5/8" | 7,5 m | 30 | 15 | 3 | — | rev05 p11 | A |
| GKH36D3FI-GUHD36 | 36k | R-410A | 3/8" / 5/8" | 7,5 m | 30 (rev05) / **50 (Rev.001)** | 15 | 3 | 60 g/m | idem | A |
| GKH42D3FI-GUHD42 | 42k | R-410A | 3/8" / 5/8" | 7,5 m | 50 | 15 | 3 | — | rev05 p11 | A |
| GKH48D3FI-GUHD48 | 48k | R-410A | 3/8" / 5/8" | 7,5 m | 50 | 30 | 3 | — | rev05 p11 | A |
| GKH60D3FI-GUHD60 | 60k | R-410A | 3/8" / 3/4" | 7,5 m | 50 | 30 | 3 | 60 g/m | rev05 p11, p17, p24; Rev.001 p12 | A |
| GTH36D3CI / GHCN36ND3CO (piso-teto U-Match) | 36k | R-410A | 3/8" / 5/8" | 5 m; sem carga até 7,5 m | 30 | 20 (*coluna mal traduzida*) | — | 20 g/m acima de 7,5 m | gree-pisoteto-GTH36-60, p15, p63 | A/B |
| GTH60D3CI / GHCN60NF3CO (1F) ou NH3CO (3F) | 60k | R-410A | 3/8" / 3/4" | 7,5 m; sem carga até 9,5 m | 30 | 20 | — | 20 g/m acima de 9,5 m | idem | A/B |
| GTH36D3FI-GUHD36ND3FO (piso-teto R410 Rev.001) | 36k | R-410A | 3/8" / 5/8" | — | 50 | 15 | 3 | — | gree-pisoteto-R410-rev001, p12 | A |
| GTH60D3FI-GUHD60ND3FO | 60k | R-410A | 3/8" / 3/4" | — | 50 | 30 | 3 | — | idem | A |
| G-Prime Inverter Compact GKC24ECXF (cassete) | 24k | R-32 | 1/4" / 5/8" | 5 m; sem carga até 7,5 m (*interpretação da tabela*) | 30 | 20 | 2 | 16 g/m | gree-gprime-compact-2026, p28, p51 | A/B |
| GKC36EDXF (cassete) / GTC36CBXF (piso-teto) | 36k | R-32 | 1/4" / 5/8" | idem | 30 | 20 | 2 | 20 g/m | idem | A/B |
| GKC54EEXK (cassete) / GTC56CCXK (piso-teto) | 54/56k | R-32 | 3/8" / 5/8" | 5 m; sem carga até 9,5 m | 50 | 30 | 2 | 35 g/m | idem | A/B |

Requisitos Gree cassete/piso-teto:
- Parede do tubo: **0,5 a 1,0 mm**, suportando 6,0 MPa (G-Prime Compact p28; cassete Rev.001 p12; piso-teto Rev.001 p12); piso-teto U-Match antigo: 0,5 a 2,00 mm, 6,0 MPa (p16). [A]
- Torque (cassete rev05 e piso-teto U-Match p22): 1/4" 15–30 N·m; 3/8" 35–40; 1/2" 45–50; 5/8" 60–65; 3/4" 70–75. [A]
- Desnível > 10 m: sifão na linha de sucção a cada 6 m (cassete rev05 p17; piso-teto p63). [A]
- Elétrica cassete rev05 (p11, p24): disjuntor 20 A (18–30k), 25 A (36, 42k), 40 A (48, 60k); bitola mínima 2,5 mm² (24k, 36k), 6 mm² (60k). [A]
- Elétrica piso-teto U-Match (p32–33): 36k — alimentação 3 × 4,0 mm² (cond.), interligação 3 × 1,0 mm², controle 24 V 2 × 0,75 mm²; 60k trifásico 220 V — 4 × 2,5 mm² + 3 × 1,0 + controle 3 × 0,75 (variante 5 × 2,5 mm²). [A]
- Elétrica G-Prime Compact (p29): evap. 0,75 mm² (fusível 3,15 A); cond. 1,5 mm² (24k), 2,5 mm² (36k), 4,0 mm² (54/56k); disjuntor curva C "verificar NBR 5410". [A]

---

## 3. Elgin — Split High Wall HJFC/HJQC, R-32 (manual criado 12/2025)

| Evap / cond | BTU/h | Ø líquido | Ø sucção | Pré-carga ("padrão") | Máx. (m) | Desnível (m) | Mín. (m) | Carga adic. | Disjuntor | Cabo alimentação (até 10 m) | Cabo interligação | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HJFI/HJQI09C2WC + HJFE/HJQE09C2CC | 9k | 1/4" | 3/8" | 5 m | 15 | 7 | 2 | 20 g/m | 10 A | PP 3×1,5 mm² | PP 4×1,5 mm² | elgin…, p10, p21, p28 | A |
| HJFI/HJQI12C2WC(/WD) | 12k | 1/4" | 3/8" | 5 m | 15 | 7 | 2 | 20 g/m | 10 A (F) / 16 A (QF) | PP 3×1,5 | PP 4×1,5 | idem | A |
| HJFI/HJQI18C2WC | 18k | 1/4" | **3/8"** | 5 m | 20 | 8 | 2 | 25 g/m | 16 A | PP 3×2,5 | PP 4×1,5 | idem | A |
| HJFI/HJQI24C2WC | 24k | 1/4" | 5/8" | 5 m | 20 | 10 | 2 | 25 g/m | 16 A | PP 3×2,5 | PP 4×1,5 | idem | A |
| HJFI/HJQI30C2WB | 30k | 1/4" | 5/8" | 5 m | 20 | 10 | 2 | 25 g/m | 25 A | PP 3×4,0 | PP 4×1,5 | idem | A |

Requisitos Elgin:
- **Alimentação pela UNIDADE INTERNA**: "Alimentação elétrica (rede elétrica – unidade interna)… instale o disjuntor próximo à unidade interna"; circuito exclusivo; cabos conforme 60245 IEC 57 ou NBR equivalente (p17, p28). [A]
- Cobre com **espessura mínima 0,8 mm, conforme NBR 7541** (p28, nota 3). [A]
- Teste de estanqueidade: N2 a **1,38 MPa (200 psi)** (p19). [A]
- Vácuo: bomba testada antes deve atingir ≤ 27 Pa (200 mícrons); evacuar até 33–66 Pa (250–500 mícrons) com vacuômetro eletrônico (p20). [A]
- Antes de instalar, conferir pressão da condensadora; se < 690 kPa (100 psi), não instalar (procedimento CTI, p5). [A]
- Afastamentos (p10, figura): evaporadora 150 mm topo e laterais, altura 2.300 mm (mín.) a 2.700 mm (máx.) do piso; condensadora 600 mm, 300 mm, 100 mm, 300 mm e **2.000 mm à frente** (lado exato de cada cota pela figura). [A/B]
- Torque: o manual mostra figura "TORQUE" sem valores (p16). [lacuna]

---

## 4. Fujitsu (General) — catálogos técnicos BR R-32 (jan/2025)

| Linha / modelo | BTU/h | Ø líquido | Ø gás | "Carga de refrigerante disponível" (= comprimento pré-carregado, m) | Máx. (m) | Desnível (m) | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|
| Premium ASBG09/12CMBA/KMBA + AOBG | 9k / 12k | 1/4" | 3/8" | 15 | 20 | 15 | fujitsu-catalogo-hiwall-premium, p3–4 | A |
| Premium ASBG18CMBA/KMBA | 18k | 1/4" | 1/2" | 15 | 20 | 15 | idem | A |
| Premium ASBG24CMBA/KMBA | 24k | 1/4" | 1/2" | 15 | 30 | 25 | idem | A |
| Premium ASBH27CMTA/KMTA | 27k | 3/8" | 5/8" | 20 | 50 | 30 | idem | A |
| Premium ASBH31CMTA/KMTA | 31k | 3/8" | 5/8" | 25 | 50 | 30 | idem | A |
| Essencial ASKA09/12CPBA/KPBA + AOKA | 9k / 12k | 1/4" | 3/8" | — | 15 | **5** | fujitsu-catalogo-hiwall-essencial, p5 | A (conferir) |
| Essencial ASKA18 | 18k | 1/4" | 1/2" | — | 30 | 5 | idem | A (conferir) |
| Essencial ASKA24 | 24k | 1/4" | 5/8" | — | 30 | 5 | idem | A (conferir) |
| Essencial ASKA30 / ASKA36 | 30k / 36k | 3/8" | 5/8" | — | 30 | 5 | idem | A (conferir) |
| Cassete AUBH18/24KVBA + AOBH18/24KBTB | 18k / 24k | 1/4" | 1/2" | 20 | 30 | 20 / 25 | fujitsu-catalogo-cassete, p3–4 | A |
| Cassete AUBH30/36/45KRLB + AOBH | 30/36/45k | 3/8" | 5/8" | 30 | 50 | 30 | idem | A |
| Cassete AUBH54KRLB + AOBH54 | 54k | 3/8" | 5/8" | 30 | 75 | 30 | idem | A |
| Teto ABBH18…54KRTA (mesmas condensadoras AOBH) | 18–54k | igual ao cassete | igual | igual | igual | igual | fujitsu-catalogo-teto, p3–4 | A |

Notas Fujitsu: 36/45/54k também em 3F 380 V (AOBH..KRTA). Corrente máx. Premium: 6,5 / 6,5 / 9 / 13,5 / 14,5 / 18,5 A (9→31k). Catálogos não trazem g/m, torque, vácuo, cabos nem afastamentos; o site BR não publica manual de instalação. Referência externa (não BR): Fujitsu UK AOYG12KMCC "precharged for 15 m, additional charge 20 g/m" (trecho de busca de documento do Camden Council, não aberto) [C].

---

## 5. TCL / Philco / Hitachi

| Marca | Achado | Fonte | Conf. |
|---|---|---|---|
| TCL T-Pro 2.0 24k (TAC-24CTG2-INV) | 1/4" / 1/2", R-32, alimentação pela condensadora (anúncio) | buscape/casasbahia (varejo) | C |
| Philco | "PAC12000…" existe em R-410A (PAC12000ITQFM12W, IQFM15E) e R-32 (PAC12000IFM15, PAC12QG, PAC12FC): conferir código antes de tirar Ø/carga | buscape/zoom (varejo) | C |
| Hitachi (split residencial) | não pesquisado a fundo; sem manual obtido | — | — |

---

## 6. Consolidado hi-wall (o que mais aparece nas obras)

| BTU/h | Ø líq./suc. predominante | Exceções encontradas |
|---|---|---|
| 9k | 1/4" / 3/8" (todos) | — |
| 12k | 1/4" / 3/8" | Springer Midea 42AFV_12 R-410A: **1/4" / 1/2"** |
| 18k | 1/4" / 1/2" (Springer, Gree, Fujitsu) | Elgin HJ*18C2: **1/4" / 3/8"** |
| 22–24k | 1/4" / 1/2" (Gree, Fujitsu Premium) | Elgin 24k e Fujitsu Essencial 24k: 1/4" / 5/8"; Springer 42AFV_22: 3/8" / 5/8" |
| 27–33k | 1/4" / 5/8" (Gree 30k, Elgin 30k) | 3/8" / 5/8" (Fujitsu 27/31/30k Essencial, Springer 33k) |

| Parâmetro | Faixa encontrada |
|---|---|
| Pré-carga | 5 m (Midea R-32, Gree R-32, Elgin, Carrier 38TVQA); 7,5 m (Springer AirVolution R-410A, Gree R-410A); 15 m (Fujitsu Premium hi-wall); 20–30 m (Fujitsu cassete/teto); **500 g de "holding charge" apenas** (Carrier 38CCVA 30–60k) |
| Carga adicional R-32 hi-wall | 12–25 g/m (liq. 1/4"); Gree 30k quente/frio 40 g/m |
| Carga adicional R-410A | 9–15 g/m (liq. 1/4"); 30–60 g/m (liq. 3/8", 24k+) |
| Máx. hi-wall 9–12k | 15 m (Gree 9k, Elgin, Fujitsu Essencial) a 25 m equiv. (Midea) |
| Desnível hi-wall | 5 m (Fujitsu Essencial) / 7–10 m (Elgin, Gree, Midea) / 15–25 m (Fujitsu Premium, Springer 18–33k) |
| Mínimo | 2 m (Midea, Gree hi-wall, Elgin, G-Prime); 3 m (Gree cassete/piso-teto R-410A) |

## 7. Divergências

1. **Comprimento real × equivalente**: Midea/Carrier limitam C.M.E. (inclui 0,3 m por curva e o desnível); Gree/Elgin/Fujitsu dão comprimento real. Um mesmo traçado de 22 m com 10 curvas = 25 m equivalente (limite do 12k Midea).
2. **Lado da alimentação**: Elgin = pela evaporadora (disjuntor junto à interna); Midea/Springer/Carrier = pela condensadora; TCL (varejo) = condensadora. O ponto elétrico da infra seca muda de lugar.
3. **Mesmo modelo, revisões diferentes**: Gree GKH24/36D3FI — 30 m (manual K7 REV05 01/2020) × 50 m (Manual Cassete R410 Rev.001). Usar a revisão mais nova e citar qual.
4. **Torque 1/4"**: 15–20 N·m (Gree G-Top Auto) × 15–30 N·m (Gree cassete/piso-teto).
5. **Parede do tubo**: 0,80 mm mínimo (Midea, Elgin c/ NBR 7541) × 0,5–1,0 mm a 6,0 MPa (Gree); 7/8" = 1,32 mm (Carrier).
6. **Teste com N2**: 1,38 MPa/200 psi (Elgin) × "máximo" 3.792 kPa/550 psig (Midea) — Midea dá teto, Elgin dá valor de teste.
7. **Pré-carga**: 5 m × 7,5 m × 15 m (ver §6) — o "comprimento pré-carregado" não é padrão de mercado; é por modelo.
8. **Coluna mal traduzida** (Gree piso-teto U-Match p15): "Comprimento máx. da tubulação (m) = 20" é, pelo contexto, o desnível máximo.

## 8. Lacunas

- Midea/Springer R-32 atuais (Xtreme Save Connect, AirVolution R-32, 9/18/24/30k): links do `midea.com/content/dam` dão 404 (site migrou para midea.com.br); só obtive 12k R-32 (Vertu Plus/Airstill).
- Piso-teto e **dutado** Midea/Carrier, Gree, Fujitsu e Elgin: nenhum manual com tabela obtido (Fujitsu BR não publica duto; Gree não lista duto no índice).
- Fujitsu: g/m, torque, vácuo, cabos e afastamentos (só há catálogo técnico; manual de instalação não publicado no site BR; site AU bloqueia, ManualsLib 403).
- Fujitsu Essencial desnível 5 m: confirmar no manual de instalação (valor baixo e atípico).
- G-Prime Compact: se a carga adicional conta acima de 5 m ou acima de 7,5/9,5 m (tabela ambígua; manual antigo de piso-teto diz explicitamente "acima de 7,5 m / 9,5 m").
- Valores de afastamento lidos de figuras (Midea, Elgin): lado de cada cota nem sempre identificável.
- Elgin: tabela de torque sem números; cassete/piso-teto/dutado Elgin não encontrados.
- TCL, Philco, Hitachi: sem manual primário.
