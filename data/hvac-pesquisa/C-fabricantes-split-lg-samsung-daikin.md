> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Tubulação frigorígena de split por capacidade — LG, Samsung, Daikin (notas de fork, Missão C item 1)

Data: 20/10/2026. Pasta dos manuais: `$MVC_BIBLIOTECA/hvac/C-manuais/`
(caminhos abaixo relativos a essa pasta). Página = página do PDF (pdftotext -f/-l) salvo indicação.
Confiança: A = lido no manual/data book/folheto técnico do fabricante; B = documento do fabricante com leitura ambígua (layout) ou de outro mercado aplicado por analogia; C = inferência.
Unidades: Ø em mm (pol); comprimentos em m; carga em g/m de tubo (comprimento total da linha, contado a partir do comprimento pré-carregado).

---------------------------------------------------------------------------------------------------
## 0. Tabela consolidada — HI-WALL (o que mais aparece em residencial)

| Cap. (BTU/h) | Fabricante / linha (mercado) | Refrig. | Ø líq. | Ø sucção | Pré-carga até (m) | Comp. mín–máx (m) | Desnível máx (m) | Carga adic. (g/m) | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| 9k | Daikin EcoSwing Smart/Gold FTKP/FTHP (BR) | R-32 | 6,4 (1/4) | 9,5 (3/8) | 10 | 3–15 | 12 | 20 | A |
| 12k | Daikin EcoSwing Smart/Gold (BR) | R-32 | 6,4 (1/4) | 9,5 (3/8) | 10 | 3–15 | 12 | 20 | A |
| 18k | Daikin EcoSwing Smart/Gold (BR) | R-32 | 6,4 (1/4) | 12,7 (1/2) | 15 (= máx) | 3–15 | 12 | não precisa | A |
| 24k | Daikin EcoSwing Smart/Gold (BR) | R-32 | 6,4 (1/4) | 12,7 (1/2) | 10 | 3–30 | 20 | 20 | A |
| 9/12/18k | Daikin Hi Wall Full Inverter FTKC/RKC, FTHC/RHC (BR) | R-32 | n/d | n/d | n/d | máx 15 | 12 | n/d | B (página de produto) |
| 24k | Daikin Hi Wall Full Inverter (BR) | R-32 | n/d | n/d | n/d | máx 30 | 20 | n/d | B |
| 32k | Daikin FTXM32TVL/RXM32TVL (BR) | R-32 | 6,4 (1/4) | 15,9 (5/8) | 10 | máx 30 | 20 | n/d no folheto | A |
| 9/12k | Daikin RKF/RXF09-12 (EUA) | R-32 | 6,35 (1/4) | 9,52 (3/8) | 10 | 3–20 | 15 | 17 | A (mercado EUA) |
| 18k | Daikin RKF/RXF18 (EUA) | R-32 | 6,35 (1/4) | 12,7 (1/2) | 10 | 3–30 | 20 | 17 | A (EUA) |
| 24k | Daikin RKF/RXF24 (EUA) | R-32 | 6,35 (1/4) | 15,88 (5/8) | 10 | 3–30 | 20 | 17 | A (EUA) |
| 9/12k | Samsung Digital Inverter Ultra AR**TVHZ/TSHZ (BR) | R-410A | 6,35 (1/4) | 9,52 (3/8) | 7,5 | 3–15 | 7 | 15 | A |
| 9/12k | Samsung AR**TSEA (BR, mesmo manual) | R-410A | 6,35 (1/4) | 9,52 (3/8) | 7,5 | 3–15 | 8 | 15 | A |
| 18k | Samsung AR18TVHZ (BR) | R-410A | 6,35 (1/4) | 12,70 (1/2) | 7,5 | 3–30 | 15 | 15 | A (Ø líq.: B) |
| 22k ("24") | Samsung AR24TVHZ (BR; vendido como 22.000 BTU/h) | R-410A | 6,35 (1/4) | 15,88 (5/8) | 7,5 | 3–30 | 15 | 15 | A (Ø líq.: B) |
| 9/12k | Samsung AR9500T WindFree R-32 AR**TXCA/TXFC/TXEA (UE) | R-32 | 6,35 (1/4) | 9,52 (3/8) | 5 | 3–15 | 8 | 15 (TXEA: 10) | A (UE) |
| 18k | Samsung AR9500T R-32 (UE) | R-32 | 6,35 (1/4) | 12,70 (1/2) | 5 | 3–30 | 15 | 15 | A (UE) |
| 24k | Samsung AR9500T R-32 (UE) | R-32 | 6,35 (1/4) | 15,88 (5/8) | 5 | 3–30 | 15 | 15 | A (UE) |
| 9/12k | Samsung AR**AXKA R-32 (UE) | R-32 | 6,35 (1/4) | 9,52 (3/8) | 5 | 3–15 | 8 | 15 | A (UE) |
| 7/9/12k | LG evaporadora hi-wall de Multi Inverter AMNW..GSJ/GTUC (BR) | R-410A | 6,35 (1/4) | 9,52 (3/8) | — | (ver multi) | — | — | A |
| 18/24k | LG evaporadora hi-wall de Multi Inverter AMNW..GSK/GTTC (BR) | R-410A | 6,35 (1/4) | 12,7 (1/2) | — | (ver multi) | — | — | A |
| 15–36k | LG "Extended Piping/Hyper" R-32 (EUA, linha especial) | R-32 | 9,52 (3/8) | 15,88 (5/8) | 7,5 | 3–50 | 30 | 30 | A (EUA, não representativo) |
| 9–32k | LG Dual Inverter / Voice / AI (BR, single split residencial) | R-32/R-410A | **NÃO CONFIRMADO** | | | | | | lacuna |

Regra de bolso que os dados confirmam (C, inferência a partir das linhas acima): hi-wall 9–12k = 1/4"+3/8"; 18k = 1/4"+1/2"; 22–24k = 1/4"+1/2" (Daikin BR) **ou** 1/4"+5/8" (Samsung, Daikin EUA) **ou** 3/8"+5/8" (LG comercial); 30–32k = 1/4"+5/8" (Daikin BR) ou 3/8"+5/8". **O 24k é o ponto de maior divergência — sempre conferir pelo modelo da condensadora.**

---------------------------------------------------------------------------------------------------
## 1. DAIKIN

### 1.1 EcoSwing Smart R-32 — FTKP/FTHP-Q5VL + RKP/RHP-Q5VL (BR) e EcoSwing Smart Gold FTKP/FTHP-S5VL + RKP/RHP-S5VL (BR)
| Item | 09 | 12 | 18 | 24 | Fonte | Conf. |
|---|---|---|---|---|---|---|
| Refrigerante | R-32 | R-32 | R-32 | R-32 | folhetos | A |
| Carga de fábrica (kg) | 0,50 | 0,68 | 0,75 | 1,15 | folheto Smart 2022 p.(tabela); folheto Gold 2023 | A |
| Ø líquido | 6,4 (1/4) | 6,4 | 6,4 | 6,4 | manual INS p4; folhetos | A |
| Ø sucção (gás) | 9,5 (3/8) | 9,5 | 12,7 (1/2) | 12,7 (1/2) | manual INS p4; folhetos | A |
| Comp. máx | 15 | 15 | 15 | 30 | manual INS p4 | A |
| Comp. mín | 3 | 3 | 3 | 3 | manual INS p4 ("sugerido 3 m p/ evitar ruído e vibração") | A |
| Desnível máx | 12 | 12 | 12 | 20 | manual INS p4 | A |
| Comp. sem carga adicional | 10 | 10 | 15 | 10 | folhetos (linha "Comprimento máximo da tubulação sem necessidade de adição de fluido") | A |
| Carga adicional | 20 g/m acima de 10 m | 20 g/m acima de 10 m | "não é necessária carga adicional" | 20 g/m acima de 10 m | manual INS p4 | A |
| Corrente máx operação (A) | 10,0 | 10,0 | 10,0 | 11,0 | folhetos | B (layout de colunas) |
| Disjuntor recomendado (A) | 15 | 15 | 15 | 20 | folhetos; manual INS p8 mostra "Disjuntor de 15A + Interruptor Diferencial Residual" | A |
| Dreno (Ø ext.) | 16 | 16 | 16 | 16 | folhetos; manual p8: mangueira de extensão Ø int. 16 mm, isolar | A |
Fontes: `daikin-BR-INS-FTHP-FTKP-Q5VL-ecoswing-smart-R32.pdf` (3P553789-1, escaneado — lido por imagem; p3 afastamentos, p4 tabela de tubulação, p8 fiação/dreno, p9 torque/cobre/isolamento, p10 vácuo) — URL https://www.daikin.com.br/static/uploads/conteudos/downloads/download63d8041964d76.pdf ; `daikin-BR-folheto-ecoswing-smart-R32-202210.pdf` (FBRVPRASAEV04D1022) — https://www.daikin.com.br/static/uploads/conteudos/downloads/231201120405000000.pdf ; `daikin-BR-folheto-ecoswing-smart-gold-R32-202308.pdf` — https://www.daikin.com.br/static/uploads/conteudos/downloads/download6758e5c4386dd.pdf . Índice de downloads: https://www.daikin.com.br/profissionais/downloads (API `website/downloads/get_lista_downloads//0/false/{palavra}`).

Dados de instalação do mesmo manual (3P553789-1):
| Item | Valor | Pág. | Conf. |
|---|---|---|---|
| Alimentação | **na condensadora** ("Não conecte o cabo de alimentação na unidade interna") | p8 | A |
| Cabo de alimentação | 3 núcleos, 2,0 mm² ou mais, 60245 IEC 57 | p8 | A |
| Cabo de interligação | 4 vias (1-2-3 + terra), 1,5 mm² ou mais, 60245 IEC 57 | p8 | A |
| Proteção | disjuntor 15 A + interruptor diferencial residual; aterramento | p8 | A |
| Parede do cobre | 0,8 mm (C1220T-O) para Ø 6,4 / 9,5 / 12,7; 1,0 mm (C1220T-O) para Ø 15,9 | p9 | A |
| Raio mín. de curva | 30 mm (6,4 e 9,5); 40 mm (12,7); 50 mm (15,9) | p9 | A |
| Isolamento | espuma de polietileno, k = 0,041–0,052 W/m·K; **espessura mín. 10 mm**; Ø int. 8–10 (6,4), 12–15 (9,5), 14–16 (12,7), 16–20 (15,9); **isolar gás e líquido separadamente** | p9 | A |
| Torque porca-flange | 6,4: 14,2–17,2 N·m; 9,5: 32,7–39,9; 12,7: 49,5–60,3; 15,9: 61,8–75,4 | p9 | A |
| Flangeamento R-32 (cota A, ferramenta catraca R32) | 0–0,5 mm (convencional catraca 1,0–1,5; porca borboleta 1,5–2,0) | p9 | A |
| Vácuo | até −0,1 MPa (−76 cmHg) no manômetro de baixa; tempo mínimo 10 min / 15 min conforme comprimento da tubulação (faixas ilegíveis no escaneado) | p10 | A (tempo: B) |
| Teste com N2 | não especificado em pressão; verificação com espuma após abrir válvula 5 s | p10 | A |
| Afastamentos condensadora | traseira (entrada de ar) > 100 mm; frente (saída) > 350 mm; laterais > 50 mm; parede do lado da saída ≤ 1.200 mm de altura; ≥ 250 mm da parede ao centro do furo (desenho); 300 mm de espaço de trabalho acima | p3–p4 | A |
| Evaporadora | ≥ 30 mm do teto; ≥ 50 mm das paredes laterais; altura recomendada 1,8 m | p3–p4 | A |
| Dreno hi-wall | caimento contínuo; **"Nenhum sifão é permitido"** na mangueira; não mergulhar ponta | p8 | A |

### 1.2 Daikin Hi Wall Full Inverter FTKC/RKC (só frio) e FTHC/RHC (Q/F) — R-32 (BR)
Página de produto: 09/12/18k: comp. máx 15 m, desnível 12 m; 24k: 30 m / 20 m. Ø e carga não publicados na página. Fonte: https://www.daikin.com.br/produto/split-hi-wall-full-inverter (B — material de fabricante não-manual). Manual de instalação não localizado no índice público.

### 1.3 Daikin FTXM32TVL / RXM32TVL (hi-wall 32k, R-32, BR)
Ø líq 6,4 (1/4), sucção 15,9 (5/8); comp. máx 30 m; desnível 20 m; carga 2,61 kg inclui até 10 m; dreno Ø16; 220 V 1F. Fonte: `daikin-BR-folheto-hiwall-R32-202108.pdf` (FBRVPRASHW-R32V06D0821) — https://www.daikin.com.br/static/uploads/conteudos/downloads/download61f2aa70eb38a.pdf (A). g/m adicional não consta.

### 1.4 Daikin SkyAir — cassete / duto (BR)
| Conjunto | Refrig. | Ø líq. | Ø gás | Sem carga até (m) | Comp. máx (m) | Desnível (m) | Carga fábrica (kg) | Disjuntor (A) | Corrente máx (A) | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| FKQA18/24A5VL (cassete 1 via) + RZAQ18/24BVL | R-32 | 6,4 (1/4) | 12,7 (1/2) | 10 | 30 | 20 | 1,15 | 20 | 11 / 13,5 | folheto SkyAir R-32 2025 | A |
| FCQA30/36A5VL (cassete Round Flow) + RZAQ30/36BVL | R-32 | 9,5 (3/8) | 15,9 (5/8) | 10 | 30 | 20 | "1,15" (célula única no folheto — suspeita) | 20 | 16,9 (30k) | folheto SkyAir R-32 2025 | A (carga: B) |
| FDMQA18/24/30A5VL (duto) + RZAQ18/24/30BVL | R-32 | 6,4 (1/4) 18–24; 9,5 (3/8) 30 | 12,7 (1/2) 18–24; 15,9 (5/8) 30 | 10 | 30 | 20 | "1,15" | 20 | 12,5 / 12,8 / 15 | folheto SkyAir R-32 2025 | A (Ø do 30k: B) |
| FCQ30/36AVL (cassete) e FBQ30/36AVL (duto) + RZQ30/36AVL | R-410A | 9,5 (3/8) | 15,9 (5/8) | **30** | 50 (equivalente 70) | 30 | 3,10 | 32 | 28,8–30,9 | folheto SkyAir 2024 | A |
| FCQ42/48AVL e FBQ42/48AVL + RZQ42/48AVL | R-410A | 9,5 (3/8) | 15,9 (5/8) | 30 | 75 (equivalente 90) | 30 | 3,20 | 32 | 28,8–30,9 | folheto SkyAir 2024 | A |
Dreno SkyAir: evaporadora Ø25 int × Ø32 ext; condensadora Ø16 (18–24k) / Ø26 (30k+) ext. Carga adicional em g/m NÃO consta nos folhetos (só no manual da condensadora RZAQ/RZQ — não localizado).
Fontes: `daikin-BR-folheto-skyair-R32-202509.pdf` (FBRVPRASACDV13D0925) — https://www.daikin.com.br/static/uploads/conteudos/downloads/251001114217000000.pdf ; `daikin-BR-folheto-skyair-duto-cassete-202410.pdf` (FBRVPRASACDV11D1024) — https://www.daikin.com.br/static/uploads/conteudos/downloads/241015015241000000.pdf

### 1.5 Daikin R-32 EUA (FTXF/RXF, FTKF/RKF, FTXC/RXC 09–24) — referência de mesma plataforma
| Item | 09/12 | 18 | 24 | Pág. |
|---|---|---|---|---|
| Comp. máx (RKF/RXF) | 20 | 30 | 30 | p7 |
| Comp. mín | 3 | 3 | 3 | p7 |
| Desnível máx | 15 (RXC: 10) | 20 (RXC: 10) | 20 (RXC: 10) | p7 |
| Carga adicional | 17 g/m (0,18 oz/ft) acima de 10 m | idem | idem | p7 |
| Ø gás / líq | 3/8 / 1/4 | 1/2 / 1/4 | 5/8 / 1/4 | p7 |
| Cobre | 0,8 mm (C1220T-O) até 1/2; 1,0 mm para 5/8 e 3/4 | | | p13 |
| Isolamento | PE, mín. 10 mm, gás e líquido separados | | | p13 |
| Disjuntor | 15 A (09/12); 20 A (18/24) | | | p11 |
| Fiação | alimentação na condensadora (L1 L2 GR); interligação 3 fios + terra AWG14 (~2,5 mm²) | | | p11 |
Fonte: `daikin-R32-split-FTKF-RKF-FTXC-3P601788-US.pdf` (3P601788-4K) — https://pdf.lowes.com/productdocuments/91778880-2c20-4584-9840-bf1bc8dcc84d/89115404.pdf (A para EUA; aplicar ao BR só como referência).

---------------------------------------------------------------------------------------------------
## 2. SAMSUNG

### 2.1 Digital Inverter Ultra (BR) — AR**TVHZ / TSHZ / TSEA, R-410A — manual DB68-09091A-02 (PT-BR)
| Item | 09/12 TVHZ/TSHZ | 09/12 TSEA | 18 | 24 (22.000 BTU/h no BR) | Pág. | Conf. |
|---|---|---|---|---|---|---|
| Comp. mín / máx | 3 / 15 | 3 / 15 | 3 / 30 | 3 / 30 | p1 (Etapa 1-1) | A |
| Comp. padrão p/ carga de fábrica | 7,5 | 7,5 | 7,5 | 7,5 | p1 | A |
| Desnível máx | 7 | 8 | 15 | 15 | p1 | A |
| Carga adicional | 15 g/m de R-410A acima de 7,5 m: g = (L_total − 7,5) × 15 | | | | p2 (Etapa 4-4) | A |
| Ø gás | 9,52 (3/8) | 9,52 | 12,70 (1/2) | 15,88 (5/8) | p1 (acessórios opcionais) | A |
| Ø líquido | 6,35 (1/4) | 6,35 | 6,35 | 6,35 | p1 (listado sem distinção de modelo) | B |
| Alimentação | na condensadora: 3G × 2,5 mm² H05RN-F (09/12); 3V × 2,5 mm² H07RN-F (18/24) | | | | p1 / p2 | A |
| Interligação | 4G × 2,5 mm² H07RN-F (09/12 TVHZ/TSHZ); 3V × 1,5 mm² H07RN-F + comunicação 2V × 1,0 mm² H05RN-F (TSEA e 18/24) | | | | p1 / p2 | A (atribuição de coluna: B) |
| Cabos alimentação+comunicação | não exceder 30 m | | | | p1 | A |
| Disjuntor | 16 A (09/12 TVHZ/TSHZ); 20 A (TSEA); "Tipo GL 20 A / 25 A / 25 A" para 18/24 | | | | p1 / p2 | B (layout) |
| Cobre | Cu DHP, ISO 1337, sem costura, ≥ 4.200 kPa operação e ≥ 20.700 kPa ruptura; "nunca cobre tipo sanitário" | | | | p1 (Etapa 2-3) | A |
| Torque flare | 6,35: 14–18 N·m; 9,52: 34–42; 12,70: 49–61; 15,88: 68–82 | | | | p1 | A |
| Flange (cota L) | 6,35: 8,7–9,1; 9,52: 12,8–13,2; 12,70: 16,2–16,6; 15,88: 19,3–19,7 mm | | | | p2 | A |
| Vácuo | 3 evacuações intercaladas com quebra de N2 seco a 50 kPa: 4.000 → 2.000 → 500 mícrons; após 500 µm, isolar e aguardar 10 min sem subida | | | | p2 (Etapa 4) | A |
| Isolamento | 3 ou mais camadas de fita isolante nas emendas de cabo; espessura de isolamento do tubo não especificada | | | | p2 | A |
| Furo na parede | Ø 65 mm | | | | p1 | A |
Fonte: `samsung-AR12TVHZDWKNAZ-digital-inverter-ultra-IB.pdf` (DB68-09091A-02, 2 pp formato grande) — https://org.downloadcenter.samsung.com/downloadfile/ContentsFile.aspx?CDSite=UNI_BR&OriginYN=N&ModelType=N&ModelName=AR12TVHZDWKNAZ&CttFileID=9318329&CDCttType=UM&VPath=UM%2F202309%2F20230925101153902%2FDB68-09091A-02_AR9500T_SEDA_AZ_PT_14-10-2022.pdf . Página de suporte do AR24TVHZDWKNAZ identifica o "24" como 22.000 BTU/h.

### 2.2 Samsung R-32 (manuais de instalação UE — o manual de instalação do WindFree R-32 vendido no BR, AR12DYFAAWKNAZ etc., não está publicado; só manual do usuário DB68-13006A)
| Item | AR**AXKA 09/12 (EN) | AR9500T TXCA/TXFC/TXEA 07/09/12 (IT) | AR9500T 18/24 (IT) | Pág. |
|---|---|---|---|---|
| Comp. mín / máx | 3 / 15 | 3 / 15 | 3 / 30 | AXKA p7; IT p7 |
| Pré-carga até | 5 m | 5 m | 5 m | idem |
| Desnível máx | 8 | 8 | 15 | idem |
| Carga adicional R-32 | 15 g/m: (L − 5) × 15 | 10 g/m (09/12 TXEA) ou 15 g/m (TXCA, TXFC) | 15 g/m | AXKA p26; IT p26 |
| Ø gás | 9,52 | 9,52 | 12,70 (18) / 15,88 (24) | AXKA p12; IT p12 |
| Ø líquido | 6,35 | 6,35 | 6,35 | idem |
| Alimentação | condensadora 3G × 2,5 mm² H07RN-F | idem | idem | AXKA p16; IT p16 |
| Interligação | 3G × 1,0 mm² H07RN-F + comunicação 2 × 0,75 mm² H05RN-F | idem | idem | idem |
| Disjuntor | Tipo GL 16 A | 16 A | 20 A | AXKA p16; IT p16 |
| Torque flare | igual ao BR (14–18 / 34–42 / 49–61 / 68–82 N·m) | | | AXKA p16 |
| Afastamento condensadora | 300 mm traseira; 600 mm frente (figura); proteção contra maresia: muro 1,5 × o tamanho da unidade e ≥ 600 mm de folga | | | AXKA p10 |
| Instalação R-32 | evaporadora de parede a ≥ 1,8 m de altura (requisito de área mínima de ambiente para R-32) | | | IT p7 |
| Vácuo | 4.000/2.000/500 mícrons, 10 min de espera | | | AXKA p25 |
Fontes: `samsung-AR-AXKA-R32-IM-EN.pdf` — https://dokumenty.klimavex.eu/Files/PDF/SAMSUNG_DOK/INS-SG-RAC-AR_AXKA-1220-EN.pdf ; `samsung-windfree-avant-AR9500T-R32-IM-IT.pdf` (DB68-08692A-01) — https://images.samsung.com/is/content/samsung/assets/it/business/climate/pdp_asset/Manuale_installativo-RAC-SAMSUNG_WINDFREE_AVANT.pdf (A para o mercado UE; B como proxy do BR).

### 2.3 Samsung cassete / piso-teto / dutado (BR)
Não localizado (páginas de suporte BR dos modelos AC0xx não retornaram documentos). Lacuna.

---------------------------------------------------------------------------------------------------
## 3. LG

### 3.1 LG Single Split comercial (BR) — cassete 1 via, cassete 4 vias, cassete Round, piso-teto ("Ceiling Suspended") — R-410A, Product Data Book MFL67986347 (Brasil, 27/05/2024)
| Conjunto (externa + interna) | Tipo | Cap. | Ø líq. | Ø gás | Pré-carga (kg) | Sem carga até (m) | Adic. (g/m) | Comp. nominal / máx / mín (m) | Desnível (m) | Corr. máx (A) | MCA (A) | MFA/disjuntor (A) | Cabo alim. (H07RN-F) | Pág. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ATUW18GPLP1 + ATNW18GPLP1 | cassete 4 vias (TP) | 18k | 6,35 (1/4) | 12,7 (1/2) | 1,30 | 7,5 | 20 | 5 / 30 / 5 | 20 | 11 | 13,4 | 15 | 3C × 2,5 mm² | p6–7 |
| ATUW18GTLP1 + ATNW18GTLP1 | cassete 1 via (TT) | 18k | 6,35 | 12,7 | 1,30 | 7,5 | 20 | 5 / 30 / 5 | 20 | 11 | 13,4 | 15 | 3C × 2,5 | p8–9 |
| ATUW24GPLP1 + ATNW24GPLP1 | cassete 4 vias | 24k | 9,52 (3/8) | 15,88 (5/8) | 1,60 | 7,5 | 40 | 5 / 50 / 5 | 30 | 19 | 22,4 | 25 | 3C × 2,5 | p10–11 |
| ATUW24GTLP1 + ATNW24GTLP1 | cassete 1 via | 24k | 9,52 | 15,88 | 1,60 | 7,5 | 40 | 5 / 50 / 5 | 30 | 19 | 22,4 | 25 | 3C × 2,5 | p12–13 |
| ATUW36GNLP1 + ATNW36GNLP1 | cassete 4 vias (TN) | 36k | 9,52 | 15,88 | 2,20 | 7,5 | 40 | 5 / 50 / 5 | 30 | 19 | 23,2 | 25 | 3C × 2,5 | p14–15 |
| AVUW36GM1P1 + AVNW36GM1P1 | piso-teto (VM1) | 36k | 9,52 | 15,88 | 2,20 | 7,5 | 40 | 5 / 50 / 5 | 30 | 19 | 23,2 | 25 | 3C × 2,5 | p16–17 |
| ATUW36GYLP1 + ATNW36GYLP1 | cassete Round (TY) | 36k | 9,52 | 15,88 | 2,20 | 7,5 | 40 | 5 / 50 / 5 | 30 | 19 | 23,2 | 25 | — | p18–19 |
| ATUW48GMLP1 + ATNW48GMLP1 | cassete 4 vias (TM) | 48k | 9,52 | 19,05 (3/4) | 3,40 | 7,5 | 40 | 5 / 50 / 5 | 30 | 27 | 34,3 | 40 | 3C × 6,0 | p20–21 |
| AVUW48GM2P1 + AVNW48GM2P1 | piso-teto (VM2) | 48k | 9,52 | 19,05 | 3,40 | 7,5 | 40 | 5 / 50 / 5 | 30 | 27 | 34,3 | 40 | 3C × 6,0 | p22–23 |
| ATUW60GMLP1 + ATNW60GMLP1 | cassete 4 vias (TM) | 60k | 9,52 | 19,05 | 3,40 | 7,5 | 40 | 5 / 50 / 5 | 30 | 27 | 34,3 | 40 | 3C × 6,0 | p24–25 |
| AVUW60GM2P1 + AVNW60GM2P1 | piso-teto (VM2) | 60k | 9,52 | 19,05 | 3,40 | 7,5 | 40 | 5 / 50 / 5 | 30 | 27 | 34,3 | 40 | 3C × 6,0 | p26–27 |
| ATUW60GYLP1 + ATNW60GYLP1 | cassete Round | 60k | 9,52 | 19,05 | 3,40 | 7,5 | 40 | 5 / 50 / 5 | 30 | — | 34,3 | 40 | — | p28–29 |
Todas 220 V / 1F / 60 Hz (faixa 198–242 V). Notas do data book: "Select the wire size based on MCA"; "MFA is used to select the circuit breaker… all installation site must require attachment of an earth leakage breaker (ELCB)". Interligação (data book da evaporadora): "Power and Communication cable (H07RN-F) 0,75 mm² × 4" (p7 e seguintes do PDB internas). Como o cabo de alimentação é especificado no data book da condensadora, a alimentação é **na condensadora** (A para o cabo; local: B, diagramas são imagem). Dreno das cassetes: Ø32 ext / Ø25 int (com bomba de dreno).
**Não há dutado** neste data book (linha BR 2024 lista só cassete 1 via, 4 vias, Round e piso-teto).
Fontes: `lg-BR-PDB-SCAC-unidades-externas-202405.pdf` — https://www.lg.com/content/dam/channelbtb/lgcom/br/business/download/airsolution/202405_PDB_SCAC_Unidades%20Externas_20240630_004938_.pdf ; `lg-BR-PDB-SCAC-unidades-internas-202405.pdf` — https://www.lg.com/content/dam/channelbtb/lgcom/br/business/download/airsolution/202405_PDB_SCAC_Unidades%20Internas_20240630_010055_.pdf (A). Página-índice: https://www.lg.com/br/business/ar-condicionado/produtos/comercial-leve/

### 3.2 LG Multi Inverter (BR, R-410A) — limites e evaporadoras hi-wall
| Condensadora | Total máx (m) | Por linha máx / padrão (m) | Desnível cond.–evap. (m) | Desnível evap.–evap. (m) | Sem carga (total, m) | Adic. (g/m) | Pré-carga (kg) |
|---|---|---|---|---|---|---|---|
| A2UW18GFAC | 30 | 20 / 7,5 | 15 | 7,5 | 30 | 20 | 1,45 |
| A3UW21GFAC | 40 | 20 / 7,5 | 15 | 7,5 | 30 | 20 | 1,45 |
| A3UW24GFA3 | 50 | 25 / 7,5 | 15 | 7,5 | 30 | 20 | 1,80 |
| A4UW30GFA2 | 70 | 25 / 7,5 | 15 | 7,5 | 37,5 | 20 | 2,80 |
| A5UW36GFA2 | 75 | 25 / 7,5 | 15 | 7,5 | 37,5 | 20 | 3,20 |
| A5UW48GFA1 | 85 | 25 / 7,5 | 15 | 7,5 | 37,5 | 20 | 3,40 |
Saídas da condensadora: líquido 1/4 × n, gás 3/8 × n (n = nº de portas) — evaporadoras 18/24k (gás 1/2) exigem redução/conector. Evaporadoras hi-wall AMNW07/09/12 (GSJ, GTUC): 1/4 + 3/8; AMNW18/24 (GSK, GTTC): 1/4 + 1/2; dreno hi-wall Ø21,5 ext / 16 int. Cassete AMNW..GTRA1: 9/12 1/4+3/8; 18/24 1/4+1/2; dreno 32/25.
Notas do folheto: brasagem com N2 passante a 0,05–0,1 kgf/cm²; **teste de estanqueidade com N2 a 450 psi por no mínimo 24 h**; **vácuo ≤ 500 µmHg**.
Divergência interna do folheto: a tabela dá "comprimento sem necessidade de carga" 30/37,5 m (total), mas a nota diz "adicionar 20 g/m em instalações acima de 7,5 m" (provavelmente por linha) — usar a regra do manual da condensadora.
Fonte: `lg-BR-folheto-multi-inverter-202403.pdf` — https://www.lg.com/content/dam/channel/wcms/br/business/download/airsolution/202403_Folheto%20Multi%20Inverter_20240329_052421747_.pdf (p1 tabela da condensadora; p2 evaporadoras) (A). Data book completo (não lido a fundo): `lg-BR-PDB-multi-inverter-condensadora-202503.pdf`.

### 3.3 LG — manual de instalação de hi-wall (BR, evaporadora de multi / Art Cool) — dados gerais de instalação
| Item | Valor | Pág. | Conf. |
|---|---|---|---|
| Parede mínima do cobre | 6,35: 0,7 mm; 9,52: 0,8; 12,7: 0,8; 15,88: 1,0 | p1 | A |
| Cota A do flange (ferramenta) | 6,35: 1,1–1,3; 9,52: 1,5–1,7; 12,7 e 15,88: 1,6–1,8 mm | p1 | A |
| Torque flare | 6,35: 17,6–24,5 N·m (180–250 kgf·cm); 9,52: 33,3–41,2; 12,7: 53,9–64,7; 15,88: 61,7–80,4 | p2 | A |
| Teste de pressão N2 | 28,1 kgf/cm² (≈ 400 psi, ≈ 2,76 MPa) para R-410A; 17,6 kgf/cm² para R-22; teste com espuma | p2 | A |
| Afastamentos condensadora | 300 mm lado esquerdo e traseira (entrada de ar); 600 mm lado direito; obstáculo à frente ≥ 700 mm | p1 | A |
| Cabo (seção nominal) | 1,0 mm² (7/9/12k); 1,5 mm² (18k); 2,5 mm² (24k); interligação 1,0 mm² | p2 | B (tabela sem rótulo claro) |
| Cabo interligação | cortar 1,5 m maior que o tubo | p1 | A |
Fonte: `lg-BR-IM-hiwall-ArtCool-multi-202402.pdf` — https://www.lg.com/content/dam/channelbtb/lgcom/br/business/download/airsolution/Manual%20de%20Instalacao%20HW_Art%20Cool%20Multi_20240207_054707565_.pdf

### 3.4 LG Dual Inverter (single split residencial, BR) — NÃO LOCALIZADO
O manual de instalação não é publicado no suporte LG BR (API `ncms/latam/api/v1/support/proxy/retrieveManualSoftwareList` retorna só manual do usuário MFL69782212 "Brazil_R32_Simple" e manual online MFL71982410, sem capítulo de instalação). Páginas de produto só informam kit de instalação "até 3 m" (escopo de instalação do varejo, não limite técnico). Fonte secundária (sabertecnologias.com.br, C) diverge e não foi usada.
LG EUA "Extended Piping/Hyper" R-32 (MFL72153505): 15/18/24/30/36k → Ø 3/8 + 5/8; padrão 7,5 m; máx 50 m; mín 3 m; desnível 30 m; 30 g/m; cabo de comunicação máx = comprimento máx × 1,1. Fonte: `lg-R32-wall-NA-MFL72153505-IM.pdf` p29 — https://media.us.lg.com/m/107101f5b6a0d1ad/original/241021_MFL72153505_04_EN_NA_R32_SL-SR_Hyper_Installation_Manual_A5_WEB.pdf (A para essa linha; não representa o Dual Inverter BR).

---------------------------------------------------------------------------------------------------
## 4. Outros achados de instalação úteis (fora do item 1, para as seções de dreno/elétrica)
- LG cassete (manual BR 2023, `lg-BR-cassete-IM-2023.pdf` p23–24): dreno PVC VP-25 (Ø ext. 32 mm); caimento 1/50 a 1/100; elevação máx da bomba de dreno 700 mm; isolamento do dreno espuma de PE > 8 mm (p23) e "5 mm ou mais" (p24) — divergência interna. URL: https://lg.com/content/dam/channel/wcms/br/business/download/airsolution/Manual%20de%20Instalacao%20Cassete_20231227_223151522_.pdf (A).
- Daikin hi-wall: "nenhum sifão é permitido" na mangueira de dreno (p8 do manual BR) — conflita com prática de sifão em prumada coletiva; o sifão (se houver) fica na prumada, não na mangueira da evaporadora (C).

---------------------------------------------------------------------------------------------------
## 5. Divergências notadas
1. **Comprimento pré-carregado**: Samsung BR R-410A 7,5 m; Samsung UE R-32 5 m; Daikin BR R-32 10 m (18k: 15 m); Daikin SkyAir R-410A 30–48k: 30 m; LG comercial R-410A 7,5 m; LG Multi: 30–37,5 m total. Não existe "padrão de mercado" — carga adicional sempre pelo modelo.
2. **Carga adicional g/m** varia de 10 (Samsung TXEA) a 40 g/m (LG 24–60k, líquido 3/8"). Ordem de grandeza coerente com o Ø do líquido: líquido 1/4" → 15–20 g/m (R-32 Daikin EUA 17); líquido 3/8" → 30–40 g/m.
3. **24k**: gás 1/2" (Daikin BR EcoSwing, Daikin SkyAir 24k, LG Multi), 5/8" (Samsung, Daikin EUA) ou líquido 3/8" + gás 5/8" (LG comercial 24k). Levantamento por "regra de bolso" erra aqui.
4. **Desnível 9–12k**: 7 m (Samsung DIU TVHZ), 8 m (Samsung TSEA/UE), 12 m (Daikin BR), 15 m (Daikin EUA). Em prédio com condensadora em cobertura/térreo, 9–12k raramente atende.
5. **Comprimento máx 9–12k**: 15 m (Samsung, Daikin BR) × 20 m (Daikin EUA) — o folheto/página do mesmo fabricante em outro mercado não vale.
6. **Torque flare 1/4"**: 14–18 N·m (Samsung, Daikin) × 17,6–24,5 N·m (LG). 3/8": 32,7–42 (Samsung/Daikin) × 33,3–41,2 (LG). Usar o do fabricante do equipamento.
7. **Parede do cobre 1/4"**: 0,7 mm aceito pela LG; 0,8 mm exigido pela Daikin (C1220T-O). Para R-32/R-410A, especificar 1/32" (0,79–0,8 mm) atende ambos até 1/2"; 5/8" pede 1,0 mm (Daikin, LG).
8. **Isolamento**: Daikin aceita espuma de polietileno, mín. 10 mm, tubos isolados separadamente; os demais manuais lidos não fixam espessura para o cobre.
9. **Vácuo**: Samsung fixa 500 mícrons com 3 evacuações e N2 a 50 kPa entre elas; LG folheto ≤ 500 µmHg; Daikin BR usa só "−0,1 MPa/−76 cmHg" no manômetro composto (sem vacuômetro) — critério mais frouxo.
10. **Teste com N2**: LG 450 psi (≈ 31 kgf/cm², 3,1 MPa) por ≥ 24 h (folheto Multi) × 28,1 kgf/cm² (≈ 400 psi) no manual hi-wall LG; Samsung não dá pressão de teste no split (só requisitos do tubo ≥ 4.200 kPa).
11. **Alimentação**: nos três fabricantes (splits lidos) a alimentação entra pela **condensadora** e a evaporadora é alimentada pelo cabo de interligação. Seção do cabo de interligação varia muito: 0,75 mm² × 4 (LG comercial), 1,0 mm² + comunicação 0,75 (Samsung UE), 1,5 mm² × 4 (Daikin BR), 2,5 mm² × 4 (Samsung DIU 9/12).
12. **Folheto LG Multi**: tabela "sem carga 30–37,5 m" × nota "20 g/m acima de 7,5 m" (contradição interna).
13. **Folheto Daikin SkyAir R-32 2025**: carga 1,15 kg em célula única para 18k a 36k (provável erro de diagramação; RZAQ30/36 deve ter carga maior).

## 6. Lacunas
- LG Dual Inverter / Voice / AI (single split residencial BR, R-32 e R-410A): manual de instalação não publicado — Ø, comprimento máx, desnível e g/m **não confirmados**.
- Samsung WindFree R-32 BR (AR**DYFAA, CVFAA): só manual do usuário; usei manuais UE R-32 como proxy (B).
- Samsung cassete / piso-teto / dutado BR: nada localizado.
- Daikin Full Inverter FTKC/RKC (BR, R-32): só limites da página de produto; sem Ø e g/m.
- Daikin SkyAir RZAQ (R-32) e RZQ (R-410A): g/m de carga adicional e comprimento mínimo — só no manual da condensadora (não localizado no índice público); FBQ/FCQ manuais de evaporadora estão no índice (IDs 295, 305, 306, 869) mas não foram baixados.
- LG dutado single split BR: não consta no PDB 2024.
- 7k, 30k (hi-wall), 57k: sem dados confirmados para LG/Samsung/Daikin no BR (Daikin BR não tem 7k nesta linha; LG comercial pula de 48k para 60k).
- Tempo de vácuo Daikin por faixa de comprimento: ilegível no escaneado (10 min / 15 min confirmados, faixas não).
- Busca na web esgotada (limite de 200 buscas da sessão) — fontes acima foram obtidas por download direto dos portais dos fabricantes.
