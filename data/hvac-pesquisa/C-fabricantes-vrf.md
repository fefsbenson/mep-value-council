> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# VRF — notas de manual (item 8 da Missão C)

Data: 20/10/2026. Pasta dos manuais: `$MVC_BIBLIOTECA/hvac/C-manuais/`.
Convenção: "p." = página do PDF (não a página impressa). Confiança A = número lido no documento técnico do fabricante.
Todos os sistemas abaixo são R-410A, salvo Daikin VRV 5 (R-32). Manuais são de mercados EU/US/ME; **não achei manual VRF em
português do Brasil** — os números valem para o modelo citado; confirmar no manual do lote importado para o Brasil.

## 0. Documentos lidos

| ID | Arquivo | Documento | Origem (URL) |
|---|---|---|---|
| DK4 | daikin-RXYTQ-TYF-installation.pdf | Daikin VRV IV RXYTQ8~16T7YF, Installation & operation manual 4P388987-1C (2016) | https://www.daikinmea.com/content/dam/document-library/installation-manuals/ac/vrv/rxytq-tyf/RXYTQ-TYF_4PEN388987-1C_Installation%20and%20operation%20manual_English.pdf |
| DK4US | daikin-RXYQ72-408TATJU-IM-US.pdf | Daikin VRV IV RXYQ-TATJU/TAYDU, Installation Manual EDUS341703-N | https://daikinac.com/docs/default-source/vrv-iv-heat-pump/im-rxyq72-408tatju(ydu).pdf |
| DK3 | daikin-RXYQ-PY1K-refpipsel.pdf | Daikin VRV III RXYQ-PY1K, folha "Pipe size selection" 4PW41760-1B | https://www.daikin.es/content/dam/MDM/TechnicalDrawings/VRV/EN/RXYQ-PY1K_refpipsel_4PW41760-1B(1).pdf |
| DK5 | daikin-VRV5-REYA-IM-PT.pdf | Daikin VRV 5 recuperação de calor REMA5+REYA8~20A7Y1B (R-32), manual PT 4P684060-1D (2025.03) | https://www.daikin.eu/content/dam/document-library/installation-manuals/vrv/rema-a/REMA-A.REYA(8.10.12.14.16.18.20)A_Installation.Operation%20manual_4PPT684060-1D_Portuguese.pdf |
| DKAU | daikin-VRV-install-inspectapedia.pdf | Daikin VRV Aurora RELQ-TA (US) EDUS371705A-N (BS box, refnet) | https://inspectapedia.com/heat/Daikin-VRV-Install-Manual.pdf |
| LG5 | lg-MultiV5-IM-outdoor-US.pdf | LG Multi V 5 (LGRED) Outdoor Units Installation Manual (US) | https://media.us.lg.com/m/780a426be3c7362/original/IM_MultiV5_LGRED_OutdoorUnits-pdf.pdf |
| SS | samsung-DVMS-ODU-samtech.pdf | Samsung DVM S (R410A, 50 Hz, HP+HR) Technical Data Book Euro_ET v2.2 (2020) | https://samtech.co.il/wp-content/uploads/2023/08/VRFODUDVMS.pdf |
| MD6 | midea-V6R-TM-2022.pdf | Midea V6R VRF 50 Hz Engineering Data Book (MV6-R252~R500WV2RN1, recuperação de calor) | https://cdn.contentspeed.ro/pimromstal.websales.ro/cs-content/cs-docs/products/tmmideav6reuvrf818hp20220217v11_72793_31_1785978110.pdf |
| LX8 | lennox-VRF-branch-pipe-selection-2209.pdf | Lennox "VRF Branch Pipe and Piping Selection for V8OD/V8MS/V8ID" Bulletin 210898 (09/2022) | https://www.lennox.com/dA/3e89395fbf/ehb_vrf_branch_pipe_piping_selection_2209.pdf |
| GR6 | gree-GMV6-service-manual.pdf | Gree GMV6 DC Inverter VRF Service Manual GC202005-I | https://download.gree-magyarorszag.hu/gree-nyomtatvanyok/kereskedelmi-kezelesi/angol-nyelvu/gmv-6-service-manual.pdf |
| GR6HR | gree-GMV6-HR-3tubos.pdf | Gree GMV6 HR Service Manual (sem tabela de tubulação) | https://download.gree-magyarorszag.hu/gree-nyomtatvanyok/kereskedelmi-kezelesi/angol-nyelvu/gmv6-3-csoves-kulteri-egysegek.pdf |

Obs.: LG5 e DK4US têm fonte embutida deslocada (texto sai embaralhado no pdftotext); valores foram decodificados
(deslocamento de código de caractere) e conferidos contra o contexto da tabela. LX8 é Lennox; a nomenclatura "V8OD/V8MS"
sugere plataforma Midea V8, **mas isso é inferência (C)** — não está escrito no documento.

---

## 1. Taxa de combinação (capacidade interna nominal / capacidade externa nominal)

| Sistema | Faixa | Fonte | Conf. |
|---|---|---|---|
| Daikin VRV IV (RXYTQ) | 50%–130% (tabela do parâmetro A da carga adicional usa CR 50–130%) | DK4 p13 | A |
| LG Multi V 5 | 50%–130% ("System Combination Ratio must be between 50–130%") | LG5 p9–18 | A |
| Samsung DVM S | 50%–130%; >130% possível com condições (curvas "extended combination ratio"), capacidade máxima fica a de 130% | SS p11–16 | A |
| Midea V6R | 50%–200% (1 módulo), 50%–150% (2 módulos), 50%–130% (3 módulos); com AHU ≤100%; AHU ≤50% da capacidade | MD6 p15 (Tab. 1-5.1) | A |
| Gree GMV6 | 50%–135%; unidades de ar novo ≤30% | GR6 p10, p16 | A |

---

## 2. Daikin VRV IV / VRV 5

### 2.1 Tubo principal A (unidade externa → 1º refnet), VRV IV R-410A, mm (DK4 p5, A)
| HP | Gás | Líquido | Size-up p/ L_eq ≥90 m (gás / líquido) |
|---|---|---|---|
| 8 | 19,1 | 9,5 | 22,2 / 12,7 |
| 10 | 22,2 | 9,5 | 25,4(a) / 12,7 |
| 12~16 | 28,6 | 12,7 | 28,6 (12+14 sem aumento de gás; 16 → 31,8(a)) / 15,9 |
| 18~22 | 28,6 | 15,9 | 31,8(a) / 19,1 |
| 24 | 34,9 | 15,9 | sem aumento / 19,1 |
| 26~34 | 34,9 | 19,1 | 38,1(a) / 22,2 |
| 36~48 | 41,3 | 19,1 | sem aumento / 22,2 |
(a) se a bitola não existir no mercado, usar a padrão (permitido L_eq >90 m mesmo assim). DK3 (VRV III) tem a mesma lógica (Conf. A).

### 2.2 Trecho D (entre refnets) por índice de capacidade a jusante, VRV IV, mm (DK4 p5–6, A)
| Índice a jusante | Gás | Líquido |
|---|---|---|
| <150 | 15,9 | 9,5 |
| 150≤x<200 | 19,1 | 9,5 |
| 200≤x<290 | 22,2 | 9,5 |
| 290≤x<420 | 28,6 | 12,7 |
| 420≤x<640 | 28,6 | 15,9 |
| 640≤x<920 | 34,9 | 19,1 |
| ≥920 | 41,3 | 19,1 |
Regra: trecho D nunca maior que o principal A do modelo (DK4 p5).

### 2.3 Trecho E (refnet → evaporadora), VRV IV, mm (DK4 p5, A) — igual à conexão da evaporadora
| Índice da evaporadora | Gás | Líquido |
|---|---|---|
| 15~50 | 12,7 | 6,4 |
| 63~140 | 15,9 | 9,5 |
| 200 | 19,1 | 9,5 |
| 250 | 22,2 | 9,5 |
Índice Daikin ≈ classe (ex.: 63 ≈ 7,1 kW; 100 ≈ 11,2 kW) — correspondência de memória, conferir na tabela de evaporadoras [C].

### 2.4 Refnets VRV IV (DK4 p6, A)
| Posição | Faixa | Kit |
|---|---|---|
| 1º refnet (pela capacidade da externa) | 8~10 HP | KHRQ22M29T9 |
| | 12~22 HP | KHRQ22M64T |
| | 24~48 HP | KHRQ22M75T |
| Demais refnets (índice a jusante) | <200 | KHRQ22M20T |
| | 200≤x<290 | KHRQ22M29T9 |
| | 290≤x<640 | KHRQ22M64T |
| | ≥640 | KHRQ22M75T |
| Header (índice a jusante) | <200 | KHRQ22M29H |
| | 200≤x<290 | KHRQ22M29H (célula mesclada no PDF; mesma da linha acima — conferir) |
| | 290≤x<640 | KHRQ22M64H (se tubo acima do header ≥Ø34,9 → KHRQ22M75H) |
| | ≥640 | KHRQ22M75H |
| Multi-externa | 2 módulos / 3 módulos | BHFQ22P1007 / BHFQ22P1517 |
Header: máx. 8 ramais. Redutores e tês são fornecimento de obra (DK4 p6). Tubo entre externas >2 m: subir ≥200 mm no gás dentro de 2 m do kit (DK4 p6).

### 2.5 Limites VRV IV (DK4US p82–83, A; série US RXYQ-TATJU)
| Limite | Valor |
|---|---|
| Externa → evaporadora mais distante, real | ≤165 m |
| idem, equivalente | ≤190 m |
| Comprimento total (soma de todos os trechos) | ≤1000 m |
| Após o 1º refnet até a evaporadora mais distante | ≤40 m; até 90 m se: aumentar Ø dos trechos entre 1º e último refnet (b…g) em 1 bitola (3/8→1/2, 1/2→5/8, 5/8→3/4, 3/4→7/8, 7/8→1", 1-1/8→1-1/4, 1-3/8→1-1/2, "se disponível"); contar esses trechos ×2 no total (≤1000 m); cada evaporadora ≤40 m do refnet mais próximo; (mais distante − mais próxima) ≤40 m |
| Externa ↔ kit de multi-externa | real ≤10 m; equivalente ≤13 m |
| H1 externa ↔ evaporadora | ≤50 m (≤40 m se externa abaixo); extensão condicional até 90 m com ajuste de campo na externa e, com externa abaixo, CR mínimo: 40–60 m → 80%; 60–65 m → 90%; 65–80 m → 100%; 80–90 m → 110%, e aumento do líquido |
| H2 entre evaporadoras | ≤30 m |
| H3 entre externas | ≤5 m |
| Comprimento equivalente de acessório | refnet joint 0,5 m; refnet header 1,0 m; curva de 0,16 m (1/4") a 0,75 m (1-5/8") (DK4US p10) |
| Size-up do principal | obrigatório quando L_eq externa–evaporadora ≥90 m (DK4 p5) |
DK3 (VRV III) traz os mesmos 40/90 m, 1000 m e diferença ≤40 m (A).

### 2.6 Carga adicional VRV IV (DK4 p13, A)
R (kg) = Σ(L_líq × fator) + A, arredondar 0,1 kg. Fatores (kg/m): Ø22,2 0,37 · Ø19,1 0,26 · Ø15,9 0,18 · Ø12,7 0,12 · Ø9,5 0,059 · Ø6,4 0,022.
Tubo métrico: Ø6 0,018 · Ø10 0,065 · Ø12 0,097 · Ø15 0,16 · Ø16 0,18 · Ø18 0,24 · Ø22 0,35.
Parâmetro A (kg) por HP e CR: L≤30 m: 50–105% → 0 (8–12 HP) / 1 (14–16 HP); 105–130% → 0,5 / 1,5. L>30 m: 50–70% → 0/1; 70–85% → 0,3/0,5/1,5; 85–105% → 0,7/1/2; 105–130% → 1,2/1,5 (colunas 8 HP | 10+12 HP | 14+16 HP; algumas células mescladas — conferir no PDF).
Carga total do sistema <100 kg; se ≥95 kg, dividir em sistemas independentes (DK4 p13).
Exemplo oficial VRV III (DK3): RXYQ34P, a=Ø19,1×30 m … → R = 16,2 kg (A).

### 2.7 VRV 5 recuperação de calor R-32 (DK5, A)
Material: cobre desoxidado com fósforo sem costura; ≤30 mg de impurezas/10 m (p27).
Espessura (p27): 6,4/9,5/12,7 O ≥0,80 · 15,9 O ≥0,99 · 19,1/22,2 1/2H ≥0,80 · 28,6 1/2H ≥0,99. Ligações flare: só material recozido.
Tubo A (externa → 1º kit ou 1ª BS), mm (p27): 5~10 HP: líq 9,5 / gás sucção 19,1 / gás AP/BP 15,9 · 12~18: 12,7/22,2/19,1 · 20~24: 12,7/28,6/22,2 · 26~28: 15,9/28,6/22,2.
Trecho C (kit→BS ou entre kits/BS) por índice a jusante (p27): <150: 9,5/15,9/12,7 · 150≤x<290: 9,5/19,1/15,9 · 290≤x<450: 12,7/22,2/19,1 · 450≤x<620: 12,7/28,6/22,2 · ≥620: 15,9/28,6/22,2 (células de líquido mescladas — leitura por continuidade).
Trecho D (BS ou kit → evaporadora), 2 tubos (p28): 10~32: gás 9,5 / líq 6,4 · 40~80: 12,7/6,4 · 100~140: 15,9/9,5 · 200~250: 19,1/9,5. **Atenção: menores que no VRV IV (12,7/6,4 para 20–50).**
Size-up do líquido (p28): 5~10 HP 9,5→12,7 · 12~24 HP 12,7→15,9 · 26~28 HP 15,9→19,1.
Refnets R-32 (p28): 1º kit 8+10 HP KHRQ23M29T9 · 12~20 KHRQ23M64T · 22~28 KHRQ23M75T; demais <200 KHRQ23M20T · 200–290 KHRQ23M29T9 · 290–640 KHRQ23M64T · ≥640 KHRQ23M75T; header <290 KHRQ23M29H · 290–640 KHRQ23M64H · ≥640 KHRQ23M75H; BS→evaporadoras ≤250 KHRQ22M20TA; máx. 8 ramais por header; multi-externa 2 módulos BHFQ23P907A.
Carga adicional (p35): R = [X(Ø19,1)×0,23 + X(Ø15,9)×0,16 + X(Ø12,7)×0,10 + X(Ø9,5)×0,053 + X(Ø6,4)×0,020] × 1,04 + (A+B+C). A = 0,5 kg por externa se CR>100%; B por externa: REMA5/REYA8~12 0; REYA14 1,2; REYA16 1,3; REYA18/20 4,3 kg; C por BS: BS4A 0,7 · BS6A 1,0 · BS8A 1,2 · BS10A 1,5 · BS12A 1,7 kg.
Carga máxima do sistema <63,8 kg (p35). Limite adicional de carga e de índice por porta de BS conforme área do menor ambiente (Amin) — R-32 exige cálculo de área mínima/ventilação/alarme (p21–24). **Impacto em levantamento: VRF R-32 pode exigir alarme, sensores e aberturas de ventilação que não estão na planta de HVAC.**
Teste (p33): N2 ≥0,2 MPa, nunca acima de 4,0 MPa; vácuo −100,7 kPa (5 Torr abs) por ≥2 h e manter 1 h (≈5.000 µm — critério Daikin, menos rigoroso que 500 µm).
Elétrica (p39–40): REYA 380–415 V 3N~ 50 Hz, cabo de 5 condutores, mínimo 2,5 mm² (8–10 HP), 4 mm² (12–14), 6 mm² (16–18), 10 mm² (20); fusível 20–50 A; MCA 15–42 A; regra multi-externa: soma das MCA ×1,1 → fusível imediatamente acima. Interligação F1/F2: 2 condutores 0,75–1,5 mm², **blindado obrigatório entre externa e BS**.
Isolamento (DK4 p12): ≤30 °C e 75–80% UR → 15 mm; >30 °C e ≥80% UR → 20 mm; isolamento do gás deve suportar 120 °C.
Transmissão VRV IV (DK4 p7, p17): 0,75–1,25 mm², cabo com capa, 2 fios sem polaridade, comprimento máx. 1000 m. Alimentação: externa trifásica separada; evaporadoras 230 V com cabo próprio (DK4 p16).
Leak test VRV IV (DK4 p12): N2 ≥0,2 MPa, máx. 4,0 MPa; vácuo igual ao VRV 5.

### 2.8 BS box (Daikin recuperação de calor)
3 tubos da externa até as BS (líquido + gás de sucção + gás AP/BP) e 2 tubos BS→evaporadora (DK5 p27–28, A). Cada BS soma carga "C" (acima). Aurora US: seletor individual BSQ36/60TVJ com trecho de 4 m e BSQ96TVJ 6 m citados (DKAU p8 — leitura parcial, B).

---

## 3. LG Multi V 5 (LG5, R-410A, US)

### 3.1 Tubo principal A (externa → 1º Y/header), polegadas (LG5 p66 Tab. 30, A)
| Toneladas (TR) | Padrão (L_eq <90 m) líq / vapor | L_eq ≥90 m (295 ft) líq / vapor | Desnível >50 m (164 ft): só líquido |
|---|---|---|---|
| 6 | 3/8 / 3/4 | 1/2 / 7/8 | 1/2 |
| 8 | 3/8 / 7/8 | 1/2 / 1-1/8 | 1/2 |
| 10–12 | 1/2 / 1-1/8 | 5/8 / sem aumento | 5/8 |
| 14–18 | 5/8 / 1-1/8 | 3/4 / 1-3/8 | 3/4 |
| 20 | 5/8 / 1-3/8 | 3/4 / sem aumento | 3/4 |
| 22–28 | 3/4 / 1-3/8 | 7/8 / 1-5/8 | 7/8 |
| 30–42 | 3/4 / 1-5/8 | 7/8 / sem aumento | 7/8 |

### 3.2 Trecho B (Y→Y / header) por capacidade a jusante, Btu/h (LG5 p66 Tab. 31, A)
| Capacidade a jusante | Líquido | Vapor |
|---|---|---|
| ≤19.100 | 1/4 | 1/2 |
| ≤54.600 | 3/8 | 5/8 |
| ≤76.400 | 3/8 | 3/4 |
| ≤114.700 | 3/8 | 7/8 |
| ≤172.000 | 1/2 | 1-1/8 |
| ≤229.400 | 5/8 | 1-1/8 |
| ≤248.500 | 5/8 | 1-3/8 |
| ≤344.000 | 3/4 | 1-3/8 |
| ≤592.500 | 3/4 | 1-5/8 |
1º ramal: usar o diâmetro do principal A. Trecho B nunca maior que A (LG5 p66–67).

### 3.3 Trecho C (Y → evaporadora) (LG5 p67 Tab. 32, A)
≤19.100 Btu/h: 1/4 / 1/2 · ≤54.600: 3/8 / 5/8 · ≤76.400: 3/8 / 3/4. Exceção: cassete 4 vias 3'×3' 9.600–24.200 e dutado alta pressão 15.400–24.200 Btu/h usam 3/8 / 5/8.

### 3.4 Limites (LG5 p49 Tab. 20–21, A)
| Limite | Valor |
|---|---|
| Comprimento total equivalente | ≤3.280 ft (1000 m) |
| Externa → evaporadora mais distante | ≤656 ft (200 m) real / ≤738 ft (225 m) equivalente |
| 1º Y → evaporadora mais distante | ≤131 ft (40 m); até 295 ft (90 m) "condicional" (LATS) |
| Distância conexão ↔ evaporadora; conexão ↔ Y; Y ↔ Y; entre HRUs em série | ≥20 in (0,5 m) cada |
| Distância mínima evaporadora → qualquer Y | 3 ft (0,9 m) |
| Desnível externa ↔ evaporadora (acima ou abaixo) | ≤360 ft (110 m) |
| Desnível entre evaporadoras (bomba de calor ou HRUs em paralelo) | ≤131 ft (40 m) |
| Desnível entre evaporadoras na mesma HRU ou HRUs em série | ≤49 ft (15 m) |
| Comprimento equivalente | Y-branch 1,6 ft (0,5 m); header 3,3 ft (1 m); HRU 8,2 ft (2,5 m); curva raio longo 0,5 ft (1/4") a 2,8 ft (2-1/8") |
| Nº máx. de evaporadoras | 13 (6 TR) … 64 (≥34 TR) (LG5 p49) |
Condicional >40 m (LG5 p67): aumentar 1 bitola entre 1º e 2º Y (líquido e vapor de baixa); ΣB contado ×2 no total; cada evaporadora ≤40 m do Y/header mais próximo; (mais distante − mais próxima) ≤40 m; se evaporadora ligada logo após o 1º Y a 40–90 m: aumentar 1 bitola e contar ×2. Upsizing de LATS em bitola não comercial: 1"→1-1/8", 1-1/4"→1-3/8", 1-1/2"→1-5/8" (Tab. 33).

### 3.5 Derivadores LG (LG5 p61–65, A para os códigos; seleção pela capacidade é feita no software LATS)
Y-branches de evaporadora: ARBLN01621, ARBLN03321, ARBLN07121, ARBLN14521, ARBLN23220 (kit com 2 Y: líquido + vapor). Y de externa: ARCNN21 (2 módulos), ARCNN31 (3 módulos). Headers: ARBL054/104 (4 ramais), ARBL057/107 (7), ARBL1010/2010 (10). **Faixa de capacidade por código não está neste manual** (o número no código parece indicar kBtu/h ou kW — inferência C). Y após header não é permitido; header só no fim; não pular portas; header nivelado (LG5 p60–64).

### 3.6 Carga adicional ("trim charge") (LG5 p48, A) — LG soma por metro **e** por evaporadora
Por pé de linha de líquido (lb/ft) → convertido (kg/m = lb/ft × 1,488): 1/4" 0,015 (0,022) · 3/8" 0,041 (0,061) · 1/2" 0,079 (0,118) · 5/8" 0,116 (0,173) · 3/4" 0,179 (0,266) · 7/8" 0,238 (0,354) · 1" 0,323 (0,481).
Por evaporadora (lb): hi-wall Standard/Art Cool 5–15k 0,53; 18–24k 0,62; 30–36k 1,01; cassete 1 via 7–12k 0,44; 18–24k 0,64; 2 vias 0,75; 4 vias 2'×2' 5–7k 0,40, 9–12k 0,55, 15–18k 0,71; 4 vias 3'×3' 7–48k 1,5; dutado média pressão 7–24k 0,57; alta pressão M2 7–24k 0,77, 28–42k 1,15; M3 28–54k 1,35; B8 36–96k 2,20; baixa pressão 5–9k 0,31, 12–18k 0,42, 21–24k 0,55; AHU NJ 12–30k 1,04, 36k 1,57, NK 42–54k 2,00; piso 7–15k 0,37, 18–24k 0,82; HRU PRHR022/023/032/033/042/043 1,1; PRHR063/083 2,2.
Carga de fábrica (lb): ARUM072 14,3; 096/121 23,2; 144/168 26,5; 192 30,9; 216/241 37,5.

### 3.7 Material, teste, isolamento, comunicação (LG5)
Cobre ACR C12200 DHP; barras H58 (duro), rolos O60 (recozido), ASTM B280 (p50 Tab. 22). Parede mínima (p50 Tab. 23): 1/4"–1-1/8" 0,03" (0,76 mm); 1-3/8" 0,04" (1,02 mm); 1-5/8" 0,05" (1,27 mm). Raio mínimo de curvatura 0,563" (1/4") a 4,5" (1-5/8"). Pressão de projeto 551 psig. Massa (p50 Tab. 24, lb/ft): duro 3/8" 0,126; 1/2" 0,198; 5/8" 0,285; 3/4" 0,362; 7/8" 0,455; 1-1/8" 0,655; recozido 1/4" 0,081; 3/8" 0,134; 1/2" 0,182; 5/8" 0,251.
Teste de estanqueidade: 550 psig (≈3,8 MPa) por 24 h, com correção por temperatura (p122, p196). Vácuo ≤500 µm e manter 1 h; evacuação tripla (p54). Brasagem com N2 passante ≥3 psig (p59, p73).
Isolamento EPDM (p103 Tab. 47; base λ 0,61 Btu·in/h·ft²·°F): líquido ≥1/2" em todos os casos; vapor 3/8"–7/8": ≥1/2" (ambiente condicionado típico) / ≥3/4" (demais); vapor 1"–1-3/4": ≥3/4" (condicionado típico) / ≥1" (demais).
HRU (p42): ports até 60.000 Btu/h; até 8 evaporadoras por port (mesmo modo); >60.000 Btu/h usa 2 ports com Y reverso; HRUs em série ≤192.000 Btu/h e desnível ≤16 ft (5 m); HRU↔evaporadora ≤49 ft (15 m). Conexões HRU (p82 Tab. 39): para evaporadoras 3/8 / 5/8; para externa: líquido 3/8–5/8, vapor baixa 7/8–1-1/8, vapor alta 3/4–7/8.
Comunicação (p9–18, p116): 18 AWG (≈0,82 mm²), 2 condutores, trançado, encordoado, **blindado**, blindagem aterrada só no chassi da externa principal. Separação mínima cabo de força × comunicação: Tab. 48 (p107, não transcrita).

---

## 4. Samsung DVM S (SS, R-410A, Euro TDB)

### 4.1 Tubo principal A (bomba de calor), mm (SS p106, A)
| Capacidade externa (kW, resfr.) | ≤90 m: líq / gás | >90 m: líq / gás |
|---|---|---|
| 22,4 | 9,52 / 19,05 | 12,70 / 22,22 |
| 22,5–28,1 | 9,52 / 22,22 | 12,70 / 25,40(1) |
| 28,2–40,0 | 12,70 / 28,58 | 15,88 / 28,58 |
| 40,1–45,0 | 12,70 / 28,58 | 15,88 / 31,75(2) |
| 45,1–63,3 | 15,88 / 28,58 | 19,05 / 31,75(2) |
| 63,4–70,3 | 15,88 / 34,92 | 19,05 / 38,10(3) |
| 70,4–98,4 | 19,05 / 34,92 | 22,22 / 38,10(3) |
| 98,5–135,2 | 19,05 / 41,28 | 22,22 / 41,28 |
| 135,3–169,0 | 19,05 / 41,28 | 22,22 / 53,98 |
| 169,1–252,0 | 22,22 / 53,98 | 25,40(1) / 53,98 |
(1) sem 25,40 → 28,58; (2) sem 31,75 → 34,92; (3) sem 38,10 → 41,28. Células mescladas reconstruídas pela posição do texto e conferidas com o exemplo do próprio manual (SS p105: 33,6 kW → 12,70/28,58; 73,6 kW → 19,05/34,92; 135,2 kW → 19,05/41,28). "Comprimento" = externa → evaporadora mais distante, incluindo curvas. HR: acima de 90 m aumenta só o líquido (SS p105, p110).

### 4.2 Trecho B (entre derivadores), mm (SS p107, A)
| Capacidade a jusante (kW) | Ramal ≤45 m: líq / gás | 45–90 m: líq / gás |
|---|---|---|
| ≤15,0 | 9,52 / 15,88 | 12,70 / 19,05 |
| 15,1–22,4 | 9,52 / 19,05 | 12,70 / 22,22 |
| 22,5–28,1 | 9,52 / 22,22 | 12,70 / 25,40 |
| 28,2–40,0 | 12,70 / 28,58 | 15,88 / 28,58 |
| 40,1–45,0 | 12,70 / 28,58 | 15,88 / 31,75 |
| 45,1–63,3 | 15,88 / 28,58 | 19,05 / 31,75 |
| 63,4–70,3 | 15,88 / 34,92 | 19,05 / 38,10 |
| 70,4–98,4 | 19,05 / 34,92 | 22,22 / 38,10 |
| 98,5–135,2 | 19,05 / 41,28 | 22,22 / 41,28 |
| 135,3–169,0 | 19,05 / 41,28 | 22,22 / 53,98 |
| >169,0 | 22,22 / 53,98 | 25,40 / 53,98 |
Células mescladas reconstruídas pela posição do texto (mesma lógica da tabela A) — conferir visualmente. Trecho B nunca maior que A.

### 4.3 Ramal derivador → evaporadora (SS p107, A)
≤6,0 kW: 6,35 / 12,70 · 6,1–16,0: 9,52 / 15,88 · 16,1–23,0: 9,52 / 19,05 · >23,0: 9,52 / 22,22.

### 4.4 Derivadores Samsung (SS p108–109, p112, A)
Entre externas: MXJ-TA3419M (≤135,2 kW), MXJ-TA4122M (>135,2 kW); HR, gás de alta: MXJ-TA3100M / MXJ-TA3800M.
1º derivador (pela capacidade da externa): ≤40,0 kW MXJ-YA2512M · 40,1–45,0 MXJ-YA2812M · 45,1–67,2 MXJ-YA2815M · 67,3–95,2 MXJ-YA3419M · 95,3–135,2 MXJ-YA4119M · >135,2 MXJ-YA4422M. HR gás de alta: 22,4 MXJ-YA1500M · 22,5–67,2 MXJ-YA2500M · 67,3–135,2 MXJ-YA3100M · >135,2 MXJ-YA3800M.
Demais (capacidade a jusante): ≤15,0 MXJ-YA1509M · 15,1–40,0 MXJ-YA2512M · 40,1–45,0 MXJ-YA2812M · 45,1–70,3 MXJ-YA2815M · 70,4–98,4 MXJ-YA3419M · 98,5–135,2 MXJ-YA4119M · >135,2 MXJ-YA4422M.
Headers: MXJ-HA2512M (≤45,0 kW, 4 ramais) · MXJ-HA3115M (≤70,3 kW, 8) · MXJ-HA3819M (70,4–135,2 kW, 8).

### 4.5 Limites (SS p121–123, A)
| Limite | Valor |
|---|---|
| Externa → evaporadora | ≤200 m real (≤220 m equivalente) |
| Total | ≤1000 m |
| Externa ↔ externa (módulos) | ≤10 m real / ≤13 m equivalente |
| 1º derivador → mais distante | ≤45 m; 45–90 m com condições: ramais b…g +1 bitola; total com ramais ×2 (e principal também ×2 se aumentado) ≤1000 m; cada Y → evaporadora ≤45 m; (mais distante − mais próxima) ≤45 m |
| H1 externa ↔ evaporadora | 110 m / 110 m (evaporadora acima: >40 m consultar fabricante; abaixo: >50 m avaliar kit PDM MXD-A38K2A/A12K2A/A58K2A) |
| H2 entre evaporadoras | 50 m na tabela de instalação; **40 m na tabela de especificação e no histórico de revisão (v1.1: "50 → 40 m")** — usar 40 m; 15 m com certos modelos |
| MCU → evaporadora (HR) | ≤45 m |
| Equivalente | Y 0,5 m; header 1 m; MCU 1 m |
| Kit EEV → evaporadora | ≤20 m (kits MXD-E…) |

### 4.6 Carga adicional Samsung (SS p114–116, A)
Por metro de líquido (kg/m): Ø6,35 0,02 · Ø9,52 0,06 · Ø12,70 0,125 · Ø15,88 0,18 · Ø19,05 0,27 · Ø22,22 0,35 · Ø25,40 0,53 · Ø28,58 0,65; evaporadora já com kit EEV: 0,01 kg/m em qualquer Ø.
Mais carga por evaporadora (kg/un, exemplos): cassete 1 via slim 0,25–0,32; cassete 4 vias S 0,45–0,69; duto HSP 0,68–1,18; MCU 0,5; AHU +0,063 kg por kW. Total (básica + adicional) ≤100 kg.
Espessura mínima (SS p117): 6,35 0,70 · 9,52 0,70 · 12,70 0,80 · 15,88 1,00 · 19,05 0,90 · 22,22 0,90 · 25,40 1,00 · 28,58 1,10 · 31,75 1,10 · 34,92 1,21 · 38,10 1,35 · 41,28 1,43 · 44,45 1,60 · 50,80 2,00 · 53,98 2,10 mm; acima de Ø19,05 tubo duro/meio-duro (C1220T-1/2H ou H), recozido rompe.
Vácuo: bomba que atinja −100,7 kPa (5 Torr) (SS p104). Pressão de teste com N2: não localizada neste TDB.
Comunicação (SS p97): cabo 2 vias com capa, 0,75–1,25 mm², um par por linha (não usar cabo multipar para várias linhas), máx. 1000 m, até 64 evaporadoras por externa principal; terminais F1/F2. Alimentação: separada para externa e evaporadoras (SS p20 "Power supply intake: both indoor and outdoor unit").

---

## 5. Midea V6R (MD6, recuperação de calor, R-410A)

### 5.1 Tubos e derivadores, mm (MD6 p133–136, A)
Conexão externa (g1–g3/G1) e principal L1 + 1º derivador A (Tab. 3-4.8): líq / gás baixa / gás alta / kit
8 HP 9,53/19,1/15,9 FQZHN-02SB1 · 10 9,53/22,2/19,1 FQZHN-02SB1 · 12 12,7/28,6/19,1 FQZHN-03SB1 · 14–16 12,7/28,6/22,2 FQZHN-03SB1 · 18 15,9/28,6/22,2 FQZHN-03SB1 · 20–22 15,9/28,6/28,6 FQZHN-03SB1 · 24 15,9/34,9/28,6 FQZHN-04SB1 · 26–34 19,1/34,9/28,6 FQZHN-04SB1 · 36 19,1/41,3/28,6 FQZHN-05SB1 · 38–54 19,1/41,3/34,9 FQZHN-05SB1.
Trechos L2–L8 por capacidade a jusante (×100 W) (Tab. 3-4.9): <168 9,53/15,9/12,7 FQZHN-01SB1 · 168–224 9,53/19,1/15,9 02SB1 · 224–330 9,53/22,2/19,1 02SB1 · 330–470 12,7/28,6/19,1 03SB1 · 470–710 15,9/28,6/28,6 03SB1 · 710–1040 19,1/34,9/28,6 04SB1 · ≥1040 19,1/41,3/28,6 05SB1.
MS → evaporadora (Tab. 3-4.11): <5,6 kW 6,35/12,7 · 5,6–16 kW 9,53/15,9 · 16–22,4 kW 9,53/19,1 (FQZHN-01D) · ≥22,4 kW 9,53/22,2 (FQZHN-02D). Evaporadora >16 kW em MS multi: 2 portas unidas com FQZHN-09A.
Kit de externas: 2 módulos FQZHW-02SB1; 3 módulos FQZHW-03SB1 (Tab. 3-4.7).
Caixas MS (Tab. 3-4.12/13): MS01/N1-D (1 grupo, ≤32 kW, 8 evap.) … MS12/N1-D (12 grupos, ≤85 kW, 47 evap.; ≤16 kW por grupo); MS04–MS12 ligam à externa com 15,9/28,6/22,2.
Size-up (Tab. 3-4.2): 9,53→12,7 · 12,7→15,9 · 15,9→19,1 · 19,1→22,2 · 22,2→25,4 (só 1 vez).

### 5.2 Limites V6R (MD6 p127–128 Tab. 3-4.3, A)
Total ≤1000 m (L1 + 2×Σ(L2…L9) + Σ ramais) · mais distante desde 1º derivador de externa: ≤175 m real / ≤200 m equivalente (derivador 0,5 m; MS 1 m); L_eq >90 m → aumentar líquido de L1 · 1º derivador interno → mais distante ≤40 m (até 90 m se cada evaporadora ≤40 m do derivador/MS mais próximo e diferença ≤40 m; aumentar L2…L9) · MS → evaporadora ≤40 m · externa → derivador de externas ≤10 m · desnível externa–evaporadora ≤110 m (externa acima e >50 m: aumentar líquido e sifão de retorno de óleo a cada 10 m no gás; externa abaixo e >40 m: aumentar líquido) · entre evaporadoras ≤30 m.

### 5.3 Carga adicional V6R (MD6 p160, A)
R = R1 + R2 + R3. R1 por externa: 8 HP 2 · 10 HP 2 · 12 HP 2,6 · 14 HP 4,9 · 16 HP 5,5 · 18 HP 5,7 kg. R2 por MS: MS01 0,1 · MS04/06 0,5 · MS08/10/12 1,0 kg. R3 por **metro equivalente** de líquido (derivador = 0,5 m): Ø6,35 0,022 · Ø9,53 0,057 · Ø12,7 0,110 · Ø15,9 0,170 · Ø19,1 0,260 · Ø22,2 0,360 · Ø25,4 0,520 · Ø28,6 0,680 kg/m.

### 5.4 Material, suportes, teste, isolamento, elétrica (MD6, A)
Espessura mínima (p126 Tab. 3-4.1): 6,35/9,53/12,7 0,8 · 15,9/19,1 1,0 · 22,2/25,4 1,2 · 28,6 1,3 · 31,8/38,1/41,3/44,5 1,5 · 54,0 1,8 mm; O = rolo, 1/2H = barra (fronteira O/1/2H não legível no PDF; pela tabela, 1/2H nos Ø maiores). **Midea exige parede mais grossa que Daikin/LG** (ex.: Ø22,2 1,2 mm × 0,80 mm) — impacta kg de cobre.
Suporte (p145 Tab. 3-5.2): Ø<20 mm: 1 m horizontal / 1,5 m vertical · Ø20–40: 1,5 / 2 m · Ø>40: 2 / 2,5 m (pelo Ø do gás); calço isolante entre tubo e suporte.
Estanqueidade (p152): N2 0,3 MPa 3 min → 1,5 MPa 3 min → **4,2 MPa por 24 h**, correção 0,01 MPa/°C. Tubo guardado por muito tempo: carregar N2 0,2–0,5 MPa e selar por brasagem (p143).
Vácuo (p154): bomba que mantenha −756 mmHg (≈4 mmHg abs ≈ 4.000 µm), vazão >4 L/s, precisão 0,02 mmHg, com válvula de retenção.
Isolamento (p158 Tab. 3-7.1): Ø6,35–28,6: 15 mm (UR <80%) / 20 mm (UR ≥80%); Ø31,8–54,0: 20 / 25 mm; resistência ≥120 °C no gás.
Elétrica (p162–164): evaporadoras e MS de um sistema no mesmo circuito, mesma proteção e mesma chave (não pôr disjuntor individual por evaporadora); alimentação das internas separada da externa; comunicação P-Q-E **cabo 3 vias blindado ≥0,75 mm²**, ≤1200 m, blindagens interligadas e aterradas; força × comunicação: ≥300 mm (<10 A) / ≥500 mm (10–50 A) de afastamento; não no mesmo eletroduto.

---

## 6. Gree GMV6 (GR6, A)
Limites (checklist de comissionamento, p16): CR 50–135% · ar novo ≤30% · desnível externa–evaporadora ≤110 m (externa acima ou abaixo) · entre evaporadoras ≤40 m · externa → mais distante ≤200 m · total ≤1000 m · externa → 1º derivador >90 m: aumentar Ø · evaporadora → derivador mais próximo ≤15 m; >10 m aumentar líquido ≤6,35 e gás ≤9,52 · derivadores na horizontal.
Carga (p180–181): R = A + ΣB. A = Σ L_líq × (Ø28,6 0,680 · Ø25,4 0,520 · Ø22,2 0,350 · Ø19,05 0,250 · Ø15,9 0,170 · Ø12,7 0,110 · Ø9,52 0,054 · Ø6,35 0,022 kg/m). B por módulo (kg) conforme CR e nº de evaporadoras (<4 ou ≥4), p.ex. 105%<CR≤135% com ≥4 evaporadoras: 3,5 (22,4 kW) a 6,0 kg (61,5 kW); só ar novo → B = 0. Limite de carga por volume do ambiente: 0,44 kg/m³ (p180).
**Tabelas de Ø por trecho e seleção de derivadores (FQ01A/B…, ML01…) não estão nos service manuals baixados — lacuna.**

## 7. Lennox V8 (LX8, A como documento Lennox; plataforma Midea = inferência C)
Bomba de calor VPB (p8): total ≤1000 m (L1 + 2×ΣL2…L12 + ramais) · mais distante 175 m real / 200 m equivalente · 1º derivador → mais distante 40 m (90 m com condições iguais às Midea) · externa acima: "360 ft (100 m)" — **inconsistência no próprio documento: 360 ft = 110 m** · externa abaixo 230 ft (70 m) · entre evaporadoras 98 ft (30 m) · derivador = 20 in (0,508 m) equivalente · L1 >70 m: DIP S9-2 ON (p9). Principal L1 (p10): 072 kBtu 7/8 gás / 3/8 líq · 120–145 1-1/8 / 1/2 · 168–240 1-1/8 / 5/8 · 264–432 1-3/8 / 3/4 · 456–480 1-5/8 / 3/4 (L_eq >90 m aumenta). Trechos internos por kBtu/h (p10): <56 5/8 / 3/8 V8IDBP01 · 56–78 3/4 / 3/8 IDBP01 · 78–112 7/8 / 3/8 IDBP02 · 112–156 1-1/8 / 1/2 IDBP03 · 156–224 1-1/8 / 5/8 IDBP03 · 224–314 1-3/8 / 3/4 IDBP04 · 314–460 1-5/8 / 3/4 IDBP05 · ≥460 1-5/8 / 7/8 IDBP05.

## 8. Hitachi Set Free / Fujitsu Airstage
**Não consegui baixar manual de instalação de nenhum dos dois** (orçamento de buscas da sessão esgotou). Fragmentos sem número confiável:
- Fujitsu: submittals US (fujitsugeneral.com) listam tubos de separação UTP-AX090A (≤90 MBH), UTP-AX180A (91–180 MBH), UTP-AX567A (>180 MBH) — vi só no trecho de resultado de busca, não no PDF (B). Carga J-series: 0,06 kg/m (9,52) e 0,02 kg/m (6,35) — trecho de página da Fujitsu Austrália (B, linha mini-VRF, não V-III).
- Hitachi: índice de manual Set Free mostra seções "Refrigerant Piping Length", "Connection Kit Selection", cálculo de carga em 3 passos (W0 = carga de fábrica) — sem números (manualslib, C).

---

## 9. Comparativos para levantamento

### 9.1 Carga adicional por metro de líquido (kg/m)
| Ø líq (mm) | Daikin VRV IV | Daikin VRV 5 R-32 (×1,04) | LG MV5 | Samsung DVM S | Midea V6R (m eq.) | Gree GMV6 |
|---|---|---|---|---|---|---|
| 6,35 | 0,022 | 0,020 | 0,022 | 0,02 | 0,022 | 0,022 |
| 9,52 | 0,059 | 0,053 | 0,061 | 0,06 | 0,057 | 0,054 |
| 12,7 | 0,12 | 0,10 | 0,118 | 0,125 | 0,110 | 0,110 |
| 15,88 | 0,18 | 0,16 | 0,173 | 0,18 | 0,170 | 0,170 |
| 19,05 | 0,26 | 0,23 | 0,266 | 0,27 | 0,260 | 0,250 |
| 22,2 | 0,37 | — | 0,354 | 0,35 | 0,360 | 0,350 |
| 25,4 | — | — | 0,481 (1") | 0,53 | 0,520 | 0,520 |
| 28,6 | — | — | — | 0,65 | 0,680 | 0,680 |
Convergência boa (±10%) para R-410A. **As parcelas fixas divergem muito**: Daikin (A por HP×CR), LG (por evaporadora + HRU), Samsung (por evaporadora + MCU + AHU), Midea (por externa + MS), Gree (por módulo × CR × nº evaporadoras). Orçar só por kg/m subestima.

### 9.2 Limites (resumo)
| | Daikin VRV IV | LG MV5 | Samsung DVM S | Midea V6R | Gree GMV6 |
|---|---|---|---|---|---|
| Total | 1000 m | 1000 m eq. | 1000 m | 1000 m (internos ×2) | 1000 m |
| Mais distante real / eq. | 165 / 190 m | 200 / 225 m | 200 / 220 m | 175 / 200 m | 200 m |
| Após 1º derivador | 40 (90) m | 40 (90) m | 45 (90) m | 40 (90) m | n.c. |
| Desnível ext.–evap. | 50 m (40 se ext. abaixo; 90 cond.) | 110 m | 110 m | 110 m | 110 m |
| Entre evaporadoras | 30 m | 40 m (15 m na mesma HRU) | 40 m (divergência 50) | 30 m | 40 m |
| Eq. derivador / header | 0,5 / 1 m | 0,5 / 1 m | 0,5 / 1 m | 0,5 m; MS 1 m | n.c. |
| Taxa de combinação | 50–130% | 50–130% | 50–130% | 50–200/150/130% | 50–135% |
| Teste N2 | ≥0,2 MPa, ≤4,0 MPa | 550 psig (3,8 MPa) 24 h | n.c. | 4,2 MPa 24 h | n.c. |
| Vácuo | 5 Torr (~5.000 µm) 2 h + 1 h | 500 µm + 1 h | 5 Torr | ~4 mmHg | n.c. |
| Comunicação | 2 fios 0,75–1,25 mm² s/ polaridade, ≤1000 m (VRV 5: blindado até BS) | 18 AWG 2 fios trançado blindado | 2 fios 0,75–1,25 mm², ≤1000 m | 3 vias blindado ≥0,75 mm², ≤1200 m | n.c. |
n.c. = não confirmado. Desnível Daikin US (50 m) é bem menor que os 90 m que costumam aparecer em catálogos — usar o do manual do modelo.

### 9.3 Espessura mínima de parede (mm)
| Ø | Daikin VRV IV R-410A | Daikin VRV 5 R-32 | LG MV5 | Samsung | Midea V6R |
|---|---|---|---|---|---|
| 6,35 | 0,80 | 0,80 | 0,76 | 0,70 | 0,8 |
| 9,52 | 0,80 | 0,80 | 0,76 | 0,70 | 0,8 |
| 12,7 | 0,80 | 0,80 | 0,76 | 0,80 | 0,8 |
| 15,88 | 0,99 | 0,99 | 0,76 | 1,00 | 1,0 |
| 19,05 | 0,80 (1/2H) | 0,80 (1/2H) | 0,76 | 0,90 | 1,0 |
| 22,2 | 0,80 (1/2H) | 0,80 (1/2H) | 0,76 | 0,90 (duro) | 1,2 |
| 28,6 | 0,99 | 0,99 | 0,76 | 1,10 | 1,3 |
| 34,9 | 1,21 | — | 1,02 (1-3/8") | 1,21 | 1,5 (31,8–44,5) |
| 41,3 | 1,43 | — | 1,27 (1-5/8") | 1,43 | 1,5 |
Regra comum: Ø ≤15,88 recozido (rolo); Ø ≥19,05 (Daikin) ou >19,05 (Samsung) meio-duro/duro em barra. Nota Daikin: "espessura conforme legislação aplicável" — a tabela é o mínimo do fabricante.

---

## 10. Algoritmo genérico de levantamento VRF a partir de isométrico

1. **Identificar sistema e fabricante/modelo** de cada externa (HP/kW/TR, bomba de calor × recuperação de calor = 2 ou 3 tubos). Sem fabricante definido: levantar pelo critério do projeto e marcar "Ø sujeito ao fabricante".
2. **Numerar nós** do isométrico: externa(s), kit de multi-externa, cada derivador (Y/refnet), header, caixa BS/HRU/MCU/MS, cada evaporadora (tag + capacidade/índice).
3. **Capacidade a jusante de cada trecho** = soma das capacidades nominais das evaporadoras abaixo dele (na unidade do fabricante: índice Daikin, Btu/h LG, kW Samsung, ×100 W Midea). Trecho principal (externa → 1º derivador) = pela capacidade da **externa**, não pela soma das internas.
4. **Ø por trecho** pela tabela do fabricante (seções 2–7). Aplicar travas: trecho entre derivadores nunca maior que o principal; ramal final = Ø da conexão da evaporadora.
5. **Verificar limites** com comprimentos reais (horizontal medida em planta + verticais por diferença de cota): total, mais distante (real e equivalente = real + nº derivadores × 0,5 m + headers × 1 m + caixas × 1–2,5 m + curvas), após 1º derivador, diferença mais distante − mais próxima, desníveis. Se L_eq >90 m (todos), aumentar principal (Daikin: gás+líquido; LG: líq+vapor, e só líquido por desnível >50 m; Samsung HP: principal; Samsung HR / Midea: só líquido). Se após 1º derivador >40 m (45 m Samsung): aumentar 1 bitola entre 1º e último derivador e **dobrar esses metros** na verificação do total.
6. **Quantificar cobre por Ø e por fluido**: metros de líquido por Ø, metros de gás (sucção) por Ø, e em HR metros de gás de alta por Ø. Somar perdas de corte/curvas (critério da squad, não do fabricante).
7. **Derivadores**: 1 kit por bifurcação (o kit traz Y de líquido + Y de gás; em HR, mais um Y de gás de alta); código pela tabela (1º derivador pela externa; demais pela capacidade a jusante); headers pelo nº de ramais (máx. 8 Daikin/Samsung; 4/7/10 LG). Kit de multi-externa por nº de módulos. Redutores e tês de obra quando o Ø do trecho não casa com o kit (Daikin: fornecimento local).
8. **Caixas HR**: BS (Daikin), HRU (LG), MCU (Samsung), MS (Midea) pelo nº de portas/grupos e capacidade; evaporadora >16 kW (Midea) ou >60.000 Btu/h (LG) ocupa 2 portas.
9. **Carga adicional de gás** = Σ (metros de líquido por Ø × kg/m do fabricante) + parcelas fixas do fabricante (por externa, por evaporadora, por caixa, por CR). Arredondar 0,1 kg; conferir teto (Daikin R-410A <100 kg; VRV 5 R-32 <63,8 kg; Samsung ≤100 kg incl. básica). Comprar em cilindros (R-410A 11,3 kg é comum no Brasil — [SEM FONTE], confirmar fornecedor).
10. **Isolamento**: metros por Ø, líquido e gás isolados separadamente; espessura pelo manual (Daikin 15/20 mm; Midea 15/20 até Ø28,6 e 20/25 acima; LG ≥1/2" líquido e 1/2"–1" vapor). Em SP/SC litorâneo, adotar a coluna de UR ≥80% salvo justificativa.
11. **Suportes**: pelo Ø do gás (Midea: 1/1,5/2 m horizontal; 1,5/2/2,5 m vertical); suporte junto a cada derivador e header (LG fig. 28–29).
12. **Elétrica e controle**: alimentação trifásica por módulo externo (cabo/disjuntor pelo MCA/fusível do manual; multi-módulo = ΣMCA×1,1 Daikin); circuito monofásico comum das evaporadoras do sistema (Midea exige um único circuito); cabo de comunicação (tipo do fabricante, blindado em LG/Midea/VRV 5-BS) com o mesmo traçado da tubulação, afastado da força; controles com fio por ambiente + central.
13. **Testes e comissionamento**: N2 (pressão e duração do fabricante), vácuo, carga — itens de serviço na planilha.

---

## 11. Lacunas
- Hitachi Set Free/Sigma e Fujitsu Airstage V-III/V-IV: sem manual lido (limite de buscas). Gree: sem tabela de Ø e de derivadores.
- Midea V6/V8 bomba de calor (o mais vendido em residencial/comercial leve no BR): só li o V6R (HR) e o Lennox V8 (provável OEM Midea, não confirmado).
- LG: faixa de capacidade por código de Y-branch (ARBLN…) não está no manual de instalação (seleção pelo LATS).
- Daikin VRV 5 bomba de calor (RXYA, R-32) e limites de comprimento do VRV 5 (o manual remete ao "guia de referência do instalador", não baixado).
- Nenhum manual brasileiro (tensão 220 V 3~/380 V 3~ 60 Hz, modelos BR): conferir elétrica e eventuais diferenças de limites.
- Samsung: pressão de teste com N2 não localizada no TDB; desnível entre evaporadoras 40 × 50 m divergente no mesmo documento.
- Células mescladas em tabelas (Samsung 4.1/4.2, Daikin header 200–290, VRV 5 trecho C, Midea têmpera) foram lidas por continuidade — conferir visualmente no PDF antes de usar em orçamento.
