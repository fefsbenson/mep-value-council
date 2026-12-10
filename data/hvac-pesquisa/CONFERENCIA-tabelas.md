# Conferência independente — `hvac-levantamento.yaml` contra as fontes primárias

**Arquivo conferido:** `~/meu-projeto/data/hvac-levantamento.yaml`, na versão de 394 linhas lida no início. Durante a conferência, outro agente reescreveu `testes.nbr_16655_2` (o arquivo foi para 401 linhas, às 20:21). Esse item não foi conferido. O resto do arquivo não mudou. As referências abaixo são por **chave**, não por número de linha.

**Fontes:** raiz `~/.local/share/mvc-biblioteca/hvac/`. `C-manuais/` fica implícito quando o arquivo começa pelo fabricante.

**Páginas:** são as do PDF, iguais às do `pdftotext -f/-l`. Elas podem diferir da página impressa. Tabelas desalinhadas foram lidas como imagem (PNGs em `scratchpad/hvac/img/`).

**Método:**
- Quatro frentes paralelas: hi-wall, cassete/dutado, VRF, cobre/isolamento.
- Uma frente própria: dreno, elétrica, afastamentos, dutos e contas.
- Verifiquei de novo, pessoalmente, as três divergências altas que vieram das frentes e três exceções obrigatórias.

Nada da squad foi editado.

**Escala de gravidade:**
- **alta:** muda quantidade de forma material ou leva a não conformidade;
- **média:** muda quantidade ou especificação em caso específico, ou omite condição;
- **baixa:** redação, rastreabilidade ou síntese imprecisa, com as linhas de origem corretas.

---

## (a) Placar

| | Campos |
|---|---|
| Conferidos | **770** |
| CONFERE | **701** (91 %) |
| DIVERGE | **51** campos em **43 linhas**: 5 altas, 17 médias, 21 baixas |
| NÃO LOCALIZADO NA FONTE | **12** |
| FONTE AMBÍGUA | **6** |

Divergências por seção:

| Seção | Altas | Médias | Baixas |
|---|---|---|---|
| hi-wall + `par_predominante` + `regras_linha` | 0 | 4 | 7 |
| cassete/dutado | 0 | 2 | 0 |
| cobre + isolamento | 2 | 5 | 2 |
| VRF | 1 | 3 | 6 |
| afastamentos/altura | 2 | 0 | 1 |
| elétrica | 0 | 0 | 1 |
| dutos | 0 | 3 | 4 |
| dreno | 0 | 0 | 0 |

Três divergências apareceram nas duas frentes de linha frigorígena e foram contadas uma vez: `pre_carga` Springer, `par_predominante` 22-24k e 27-33k.

**Exceções obrigatórias, todas CONFERE:**
- Springer 12k com sucção 1/2". Fonte: springermidea-airvolution-instal p25 e p45, "SUCÇÃO 12,70 (1/2)".
- Elgin 18k com sucção 3/8". Fonte: elgin p28, "SUCÇÃO 9,53 (3/8)" no HJFI/HJQI18.
- Carrier 38CCVA com 500 g. Fonte: carrier-40KVCB p34, "carga … de 500 gramas (0,5 kg) na condensadora"; C1 de 2.500–2.550 g.
- Fujitsu Essencial com desnível de 5 m. Fonte: fujitsu-catalogo-hiwall-essencial p5, "Desnivel máximo da Tubulação 5 5 5 5 5 5". Só existe o catálogo; a biblioteca não tem manual de instalação do ASKA.

---

## (b) Divergências

### Gravidade ALTA

| # | Chave do YAML | Valor no YAML | Valor na fonte | Citação literal | Arquivo e página | Por que é alta |
|---|---|---|---|---|---|---|
| A1 | `parede_min_mm` → `lg_mv5` em 5/8, 3/4, 7/8 e 1 1/8 | 0,76 mm | **0,99 mm**. Fonte: manual LG Multi V 5 em português, MFL67221442, que traz versão 220 V 3~ 60 Hz. O 0,76 vem do manual dos EUA, que dá "0.03 in" para todos os Ø | "Mínimo de espessura … 0.8 0.8 0.8 0.99 0.99 0.99 0.99 0.99" (Ø 6,35 a 28,58) | B-work/dl-elet/fab/lg-mv5hp-install p11. EUA: lg-MultiV5-IM-outdoor-US p50, Tabela 23 | Com 0,76, o tubo de mercado de 0,79 mm passaria em VRF LG de 5/8" para cima. Pelo manual em português, não passa |
| A2 | `isolamento.material` | "elastomérico (… até 105–110 °C) ou PE com resistência declarada ≥ 120 °C na linha de gás", como alternativas | Os três VRF exigem isolamento da linha de gás para **≥ 120 °C**. O elastomérico AF da biblioteca vai a +105 °C. O split Daikin dos EUA diz que a linha de gás chega a 110 °C | VRV 5: "de suportar uma temperatura de 120°C para a tubagem de gás". Midea: "withstand a constant temperature of over 120°C". LG MV5 PT: "120 °C [248 °F]". Armacell: "Max. Surface Temperature +105° C" | daikin-VRV5-REYA-IM-PT p33; midea-V6R-TM-2022 p158; B-work/dl-elet/fab/lg-mv5hp-install p9; armacell-AF-range-iran p2; daikin-R32-split-FTKF-…-US p13 | Especifica isolamento abaixo do exigido na linha de gás de VRF |
| A3 | `vrf.limites.mais_distante_real_eq.LG_MV5` | 200 / 225 m | **150 / 175 m** com derivação em Y. Os 200 / 225 m valem só em "aplicação condicional" (Tabela 4). O manual dos EUA dá 200/225 sem condição | "A+B+C+D+e ≤ 150 m [492 ft] (200 m [656 ft]: Aplicação condicional)*"; "175 m [574 ft] (225 m [738 ft]: Aplicação condicional)" | B-work/dl-elet/fab/lg-mv5hp-install p14 (Tabela 1). EUA: lg-MultiV5-IM-outdoor-US p49 | Um traçado de 150 a 200 m passa sem as condições exigidas |
| A4 | `afastamento_condensadora_mm.Samsung_R32_UE.frente` | 600 | **1.500 mm** à frente, nos exemplos com parede ou obstáculo frontal. Os 600 mm aparecem como afastamento lateral no exemplo de três paredes, na legenda e na distância do muro contra maresia. A traseira de 300 confere | Figura "Examples for installing one outdoor unit": 300 atrás, 1500 à frente, 150/600 nas laterais, 2000 na vista lateral. Texto: "more than 600 mm of space between the protection wall and the outdoor unit" | samsung-AR-AXKA-R32-IM-EN p10 | A regra aceita varanda técnica com 600 mm de frente onde o manual pede 1.500 |
| A5 | `evaporadora_hiwall.altura_topo`: "Midea ≥ 2,3 m; Elgin 2,30–2,70 m; Gree ≥ 2,50 m" | Tratada como altura do **topo** | Nas três figuras, a cota vai da **face inferior** da evaporadora até o piso | Midea, FIG. 7: "2,3 m ou mais", com a seta sob a unidade. Elgin: "2700 mm (Distância máxima do piso) / 2300 mm (Distância mínima do piso)", seta a partir da base. Gree: "Altura mínima em relação ao piso Mín. 250cm", sob a unidade. G-Top: "O aparelho deve ser instalado 2,5m acima do piso" | midea-airstill-hiwall-inverter-IOM p13; elgin-hjfc-hjqc-instalacao p10; gree-gtop-auto-inverter-R32 p21 e p23 | A regra adotada, topo a 2,30–2,50 m, deixa a base de 0,25 a 0,35 m abaixo do mínimo da Midea e da Gree. Com pé-direito de 2,50–2,60 m, o mínimo da Gree (base a 2,50 m e 150 mm até o teto) não cabe. A decisão é do operador |

**Altas condicionais** (média por si, alta dependendo do uso):
- **M3:** é alta se a convenção (b) de `regras_linha.sem_modelo`, "pior caso da faixa", for lida de `par_predominante`.

### Gravidade MÉDIA

| # | Chave | YAML | Fonte | Citação | Arquivo e página |
|---|---|---|---|---|---|
| M1 | `cassete_pisoteto_dutado` [Carrier/Midea 40KVQA 18k].`pre_m` | 5 | A condensadora sai de fábrica com 1.075 g e pede +25 g mesmo para linha de até 5 m. Com L ≤ 5 m, a regra `carga_servico` dá zero | "produzidas em fábrica com carga de refrigerante de 1075 g, sendo necessário que se adicione uma carga de 25 g para … até 5 metros" | midea-cassete-4vias-inverter-18k-instal p36 |
| M2 | `cassete_pisoteto_dutado` [Carrier 40KVCB30/36 e 48/60].`gas_d` | "3/4 até 10 m …; 7/8 de 10 a 30 m", sem dizer se é comprimento linear ou equivalente | As faixas são de **C.M.E.** (comprimento equivalente). O exemplo do manual dá 9 m lineares + 6 curvas = 10,8 m → 7/8 | "C.M.E - Comprimento Máximo Equivalente / 0 - 10 m / 10 m - 20 m / 20 m - 30 m" | carrier-cassete-inverter-40KVCB-IOM p26 |
| M3 | `par_predominante."27-33k"`.excecoes | Só 3/8 + 5/8 (Fujitsu, Springer 33k, SkyAir 30k) | Faltam três modelos: Carrier 40KVCB30 + 38CCVA30 (3/8 + 3/4 até 10 m eq., 7/8 de 10 a 30 m), Gree G-Classic 27k (1/4 + 1/2; também ausente da tabela `hiwall`) e Fujitsu Essencial 30k (3/8 + 5/8) | "30 19,05 (3/4)* 9,52 (3/8) 22,23 (7/8)"; "GWC27ATE … 12,70(1/2'')" | carrier-40KVCB p26; gree-gclassic-inverter-2026 p55 e p42; fujitsu-catalogo-hiwall-essencial p5 |
| M4 | `par_predominante."22-24k"` | Predominante 1/4 + 1/2 | O par 1/4 + 5/8 aparece em tantos modelos quanto o 1/4 + 1/2: Samsung TVHZ 24 e WindFree 24, Elgin 24, Fujitsu Essencial 24, LG hi-wall BR 24, Carrier/Midea 40KVQA22 e Gree G-Prime 24. Na opção (a) de `sem_modelo`, a infra sairia com sucção de 1/2" para marcas que pedem 5/8" | Samsung: "Ø 15.88 mm (5/8")". Elgin 24k: "15,87 (5/8)". Midea: "22 15,87 (5/8) 6,35 (1/4)" | samsung-AR12TVHZ p1; elgin p28; midea-cassete-4vias p29; gree-gprime-inverter-compact-2026 p28 |
| M5 | `hiwall` [LG Dual Inverter], lacuna | "manual de instalação não publicado no portal BR — LACUNA" | A biblioteca tem manual BR de hi-wall LG (MFL69861301, © 2017-2019), que não nomeia a linha:<br>• 7/9/12k: 1/4 + 3/8, 7,5 m, máx. 15 m, desnível 7 m, 20 g/m<br>• 18k: 1/4 + 1/2, 7,5 m, 20 m, 10 m, 20 g/m<br>• 24k: 1/4 + 5/8, 7,5 m, 30 m, 15 m, 30 g/m | "Modelo Single Split … 24 Ø 15,88 (Ø 5/8) Ø 6,35 (Ø1/4) 7,5 m 30 m 15 m 30 g/m" | lg-BR-IM-hiwall-ArtCool-multi-202402 p2 |
| M6 | `regras_linha.adicional_g_m` | "líquido 1/4": 9–25 g/m" | Com líquido de 1/4" há 30 g/m (LG 24k BR) e 40 g/m (Gree 30k quente/frio, valor que o próprio YAML registra) | "24 … Ø6,35 … 30 g/m"; "30k 12 40" | lg-BR-IM-hiwall p2; gree-gtop p32; gree-gclassic-2026 p42 |
| M7 | `parede_min_mm.lg_mv5` em 1/4–1/2 | 0,76 | 0,8 | Mesma tabela de A1 | B-work/dl-elet/fab/lg-mv5hp-install p11 |
| M8 | `regras_cobre[0]`: "1/32" (0,79 mm) atende 1/4", 3/8" e 1/2" em todos os manuais lidos" | Atende | VRV 5, LG MV5 PT, Midea e Elgin pedem 0,80 mm; 0,79 fica abaixo. Só o Daikin dos EUA equipara 1/32" a 0,8 mm. A regra também contradiz a própria tabela `parede_min_mm`, que tem midea 0,80. O Elgin nem tem coluna na tabela | VRV 5: "≥0,80 mm". Elgin, nota (3): "espessura mínima de 0,8mm" | daikin-VRV5 p27; fab/lg-mv5hp p11; midea-airstill p19; elgin p28 |
| M9 | `isolamento.espessura.lg_mv5`, gás "≥ 3/4" (demais)" | ≥ 3/4" | **≥ 1"** em espaço não condicionado com umidade elevada, que é o caso do forro no litoral de SC | Tabela 47: "4. Special Unconditioned … ≥1 inch" | lg-MultiV5-IM-outdoor-US p103 |
| M10 | `isolamento.espessura.lg_mv5`: "+3/8" se ponto de orvalho > 22,8 °C" | Acréscimo sobre o tubo | A regra é para a **unidade interna** | "Additional Insulation for Indoor Units … install 3/8 inch thick EPDM" | lg-MultiV5-US p103; fab/lg-mv5hp p9 |
| M11 | `isolamento.espessura.ini_c_tab_7_13`: "exigível onde há ENCE" | Exigível; uma tabela para todos | Atender a tabela é **condição para o nível A**; sem ela, o máximo é B. A Tab. 7.13 vale para expansão direta, exceto VRF. VRF e multi-split usam a **Tab. 7.12**: 15 mm (d < 25), 15 mm (25–40) e 25 mm (40–100), com fluido de 4 a 16 °C | "Para ser elegível à classificação A … Caso não atenda … no máximo a classificação B" | B-work/dl-elet/inic/inic.txt p29 e p36–37 |
| M12 | `vrf.recuperacao_calor`, LG "HRU → interna ≤ 15 m" | Comprimento | É **desnível** (49 ft). Nenhum limite de comprimento HRU → interna foi localizado | "Elevation difference between the heat recovery unit and the indoor unit(s) must not exceed 49 feet" | lg-MultiV5-IM-outdoor-US p42 |
| M13 | `vrf.limites.desnivel_externa_interna_m.Samsung` | 110 | 110 m, com duas condições:<br>• interna abaixo da externa e desnível > 50 m: decidir sobre o **kit PDM** (MXD-A38K2A/A12K2A/A58K2A), que é item de quantitativo;<br>• interna acima e desnível > 40 m: consultar o fabricante | "If the height difference is over 50m, need to decide whether to install PDM kit or not" | samsung-DVMS-ODU-samtech p122 (Note 2) e p16 |
| M14 | `vrf.size_up.alem_de_40m_apos_1o_derivador`, aplicado à Gree | ≤ 40 m (regra genérica) | Gree: interna ↔ derivador mais próximo **≤ 15 m**. Acima de 10 m, aumentar o líquido (se ≤ 6,35) e o gás (se ≤ 9,52) | "≤15 m. When the length exceeds 10 m, the diameter of a liquid pipe … ≤ 6.35 mm … be increased" | gree-GMV6-service-manual p16 |
| M15 | `dutos.acessorios_por_m2_duto_reto`, canto TDC | 7,41 un por m² de duto reto (#26) | 7,4074 é por m² **fabricado** (composição 98325). Por m² instalado: 7,4074 × 1,0743 = **7,96**. Faltam #24 (3,8462 fabricado; 4,13 instalado) e #22 (2,6667; 2,86) | "CANTO PARA DUTO TDC EM ACO GALVANIZADO #18 UN 7,4074" | sinapi-CT-dutos-ar-condicionado p10 (#26), p12 (#24), p14 (#22) |
| M16 | `dutos.isolamento`: "lã de vidro aluminizada 25 mm" | e = 25 mm | O insumo SINAPI 43853 é "1200 mm x 25 m", ou seja, **largura × comprimento do rolo**. O caderno não dá espessura | "Manta lã de vidro com uma das faces aluminizada 1200 mm x 25 m" | sinapi-CT-dutos p46–47 |
| M17 | `dutos.smacna_tdc_espessura_mm.circular` | Sem qualificador | Os valores são da coluna **"Até 2 500 Pa pos."**. Em pressão negativa (até 500 Pa, caso de retorno e exaustão), a parede sobe: Ø 350 longitudinal 0,70; Ø 450 0,85; Ø 600 1,00; Ø 750 1,31 | Cabeçalho: "Até 2 500 Pa pos. / Até 500 Pa neg." | B-work/dl-dutos/tbl/b9_x3.png (Tabela "B.9" circular, Projeto ABNT jul/2008, via palestra smacna-ie-2023) |

### Gravidade BAIXA

| # | Chave | YAML | Fonte | Citação | Arquivo e página |
|---|---|---|---|---|---|
| B1 | `regras_linha.pre_carga`: "7,5 m (… Springer R-410A)" | 7,5 | Springer 33k R-410A: 5 m. Springer/Carrier 38TVQA18/22 R-410A (cassete): 5 m. As linhas da tabela estão certas; o erro é na síntese | "para unir uma tubulação de interligação de até 5 metros" | springermidea-33k-inverter-IOM p23 (item 6.7); midea-cassete-4vias p36 |
| B2 | `regras_linha.pre_carga`: "5 m (… Gree …)" | 5 | Gree cassete GKH R-410A: 7,5 m (lado conservador) | "retém bem a carga do fluido refrigerante do sistema por 7,5 m" | gree-cassete-inverter-60k-rev05 p17 |
| B3 | `regras_linha.minimo`: "3 m (… Gree cassete)" | 3 | Vale para a GKH R-410A. A G-Prime Compact R-32 tem 2 m | "GKC24ECXF… 30 / 2 / 20" | gree-gprime p28 |
| B4 | `regras_linha.limites_criticos`: "desnível 5–12 m" (9–12k) | 5–12 | Fujitsu Premium 9/12k: 15 m | "Desnível máximo 15 15 15 25 30 30" | fujitsu-catalogo-hiwall-premium p3-4 |
| B5 | `hiwall` [Gree 24k].`adic_g_m` | 20 | 20 no G-Top, G-Diamond e G-Classic 24ATE; **16** no G-Classic 2026 GWC/GWH24ATD-D6DNA2AB | "GWC24ATD-D6DNA2AB 16 16" | gree-gclassic-inverter-2026 p42 (ficha na p54) |
| B6 | `hiwall` [Springer 22k].`cap` | 22000 | 6,74 kW (23.000 Btu/h) | "CAPACIDADE NOMINAL REFRIGERAÇÃO … 6,74 (23000)" | springermidea-airvolution-instal p47 |
| B7 | `par_predominante."36k"`.excecoes | Só a Carrier 36k | Falta a Gree G-Prime GKC/GTC36 R-32, com 1/4 + 5/8. O pior caso da faixa não muda | "GKC36EDXF… 6,35 (1/4'') … 15,87 (5/8'')" | gree-gprime p28 |
| B8 | `vrf.size_up.alem_de_40m...`, Samsung | 40 m | Samsung: **45 m** (cada Y → interna ≤ 45; mais distante − mais próxima ≤ 45; aumento de bitola de 45 a 90 m) | "45m ≤ b+c+d+e+f+g+p ≤ 90m: branch pipes … increased by 1 grade" | samsung-DVMS-ODU-samtech p122 |
| B9 | `vrf.size_up.eq_ge_90m`: "Daikin gás + líquido" | Gás + líquido | Vale para o VRV IV. No VRV 5 R-32, só o líquido | "Aumento de dimensão — Diâmetro exterior da tubagem de líquido" | daikin-VRV5-REYA-IM-PT p28 |
| B10 | `vrf.parcelas_fixas`, Samsung por evaporadora | 0,25–1,18 kg | **0,11–1,18 kg**, mais 0,063 kg/kW por AHU | "If AHU kit is included … add 0.063kg of refrigerant for every 1kW" | samsung-DVMS p115–116 |
| B11 | `vrf.derivadores.Samsung_DVM_S` | Tabela única pela soma a jusante | O **1º Y** é escolhido pela capacidade da **externa**, com faixas próprias: ≤ 40 kW YA2512M; 40,1–45 YA2812M; 45,1–67,2 YA2815M; 67,3–95,2 YA3419M; 95,3–135,2 YA4119M; > 135,2 YA4422M. Falta o YA4422M | "First branch joint (D) Make a selection according to outdoor unit capacity" | samsung-DVMS p109 |
| B12 | `vrf.diametro_por_trecho.samsung_exemplo_mm` | Sem condição | Os valores são da coluna "within 45m". De 45 a 90 m, sobe uma bitola. Faltam as faixas 40,1–45 (12,70/28,58) e 63,4–70,3 (15,88/34,92) | "Branch pipe length within 45m / between 45~90m" | samsung-DVMS p107 |
| B13 | `vrf.derivadores.LG_MV5`: "1º ARBLN…" | Restrito ao 1º | São os Y de ligação das internas, sem restrição ao 1º. O manual PT lista o prefixo **ARBLB** | "Y-branches (for indoor unit connection) ARBLN01621 …"; "Ramal em Y ARBLB01621…" | lg-MultiV5-US p61; fab/lg-mv5hp p11 |
| B14 | `regras_cobre[1]`: "5/8" e 3/4" … 1,0 mm (Daikin, LG split, Samsung, Midea V6R)" | 1,0 | Samsung 3/4" = **0,90** (tipo Drawn). A tabela do LG split vai só até 5/8" | "Ø 19.05 0.90 … Drawn" | samsung-DVMS p117; lg-BR-IM-hiwall p1 |
| B15 | `isolamento.espessura.ini_c_tab_7_13`, número da tabela | Tab. 7.13 | Split individual é a **Tab. 7.7**, com os mesmos 9/13/19 mm | "7.1.2.1. Sistemas split … Tabela 7.7" | B-work/dl-elet/inic/inic.txt p29 e p37 |
| B16 | `eletrica.vrf.externa`: "multi-módulo ΣMCA × 1,1" | Lido como critério de cabo | A soma × 1,1 serve para escolher o **fusível** em combinação não padronizada. O cabo segue a MCA de cada módulo. O modelo é europeu, 380–415 V 50 Hz | "adicione a amperagem mínima de circuito de todas as unidades … multiplique o resultado por 1,1 e escolha um fusível" | daikin-VRV5-REYA-IM-PT p39 |
| B17 | `suporte_tubulacao.passagens`: "1 furo 65–75 mm + luva PVC Ø 75" | 65–75 | Daikin EcoSwing 24k pede furo de **Ø 80 mm**; 9/12/18k pedem Ø 65 | "classe 09/12/18 Ø65mm / classe 24 Ø80mm" | daikin-BR-INS-FTHP-FTKP p6 |
| B18 | `dutos.consumo_chapa_kg_por_m2_instalado.origem` | "fabricação (abas e sobreposição) × 1,0743 de perda na instalação" | O 1,0743 é a perda por resíduo de 7,43 % no consumo da fabricação. "Abas e sobreposição" (4,5293 / 4,00 = 1,132) não aparece no caderno. Os números conferem | "Foram consideradas perdas (por resíduo) de 7,43% no cálculo do consumo da composição auxiliar de fabricação de duto" | sinapi-CT-dutos p23 |
| B19 | `dutos.bitola_pelo_lado_maior` #20 e #18 (conf B, SES-SP) | #20: 0,95 mm, 7,60 kg/m². #18: 1,25 mm, 10,0 kg/m² | SES-SP:<br>• #20: 0,95 mm, 7,524 kg/m² (simples), **8,088** (galvanizada)<br>• #18: **1,27 mm**, 9,765 (simples), **10,529** (galvanizada)<br>As faixas de lado 141–210 e 211–300 cm conferem. Na SES-SP, a #26 aparece só como "calha de isolamento", sem faixa de duto | Quadro "ESPESSURA E PESO DAS CHAPAS DE AÇO" | B-work/dl-dutos/sessp-hvac-dt02.pdf p1 (prancha A0, quadro à direita) |
| B20 | `dutos.medicao`: "(SINAPI 98331–33, 98338+)" | Códigos | 98331–98333 são **fabricação** de curva/redução/tê (composições auxiliares). A instalação é 98341–98343 (sem isolamento). O 98338 não existe no caderno, e plenum não tem composição | Índice do caderno | sinapi-CT-dutos p3 |
| B21 | `dutos.smacna_tdc_espessura_mm` (cabeçalho "junta TDC a 1,20 m") | Não diz a bobina | Os valores são da coluna "Chapas ou bobina **1,20 m**". Com bobina de 1,50 m, a parede sobe. Em 250 Pa: 751–900 → 0,70; 1.001–1.200 → 0,85; 1.501–1.800 → 1,31 | Cabeçalho da Tabela B.8 | B-work/dl-dutos/tbl/b6a_x3.png e b6b_x3.png |

### Não localizado na fonte (12)

| Chave | Valor no YAML | Situação |
|---|---|---|
| `hiwall` [Samsung AR24TVHZ].`cap` | 22000 | O manual não traz capacidade, e a tabela INMETRO local não tem o modelo |
| `cassete_pisoteto_dutado` [Carrier/Midea], modelo "40KVQOA18" | — | O manual só traz 40KVQA18C5 e 40KVQA22C5 (midea-cassete-4vias p55) |
| `regras_linha.minimo`: "3 m (Daikin)" aplicado ao SkyAir | 3 m | Os dois folhetos SkyAir não dão comprimento mínimo e remetem ao manual de instalação, que não está na biblioteca |
| `vrf.limite_por_ambiente`: "NBR 16069 / NBR ISO 5149" | — | As normas não estão entre as fontes lidas. O 0,44 kg/m³ confere (LG PT p37; Gree p180) |
| `parede_min_mm.mercado` | 0,79 | Nenhuma fonte de mercado na biblioteca |
| `regras_cobre`, raio Gree "100–150 mm" | 100 | Só aparece 150 mm: "raio de curvatura de 150 mm ou mais" (gree-cassete-60k-rev05 p15; gree-gprime p48) |
| `testes.brasagem`, cobre–latão/aço "prata 25–50 %" | — | Harris: latão com fosforosa e fluxo; fosforosa "não indicada" para aço; nenhum teor de prata citado |
| `testes.sinapi`, 107240 "só reaproveitamento" | — | É interpretação de "Desconecte o compressor" (sinapi-CT-instalacoes p177) |
| `isolamento.material`, PE comum "μ ≈ 3.500" | — | — |
| `isolamento.venda`, "205 cm real" | — | Os 2 m conferem ("Length 2 m", armacell p3) |
| `eletrica.regras`, NBR 5410 9.5.3.1 | — | Só em fonte secundária (dossiê A); a NBR 5410 não está na biblioteca |
| `dutos.bitola_pelo_lado_maior`, faixas ≤ 30 / 31–75 / 76–140 cm com "conf A (SINAPI 98334/98344/98345/98346)" | A | O caderno SINAPI não traz faixa de lado: 98344–98346 são as composições com manta colada. As faixas de 31 cm em diante estão na SES-SP (B); a de ≤ 30 cm com #26 não está em fonte nenhuma. A confiança A não tem lastro |

### Fonte ambígua (6)

| Chave | Situação |
|---|---|
| `hiwall` [Samsung WindFree R-32 12k].`adic_g_m` 15 | O manual italiano dá 10 g/m para 09/12TXEA e 15 g/m para 09/12TXCA/TXFC (samsung-windfree-avant-AR9500T p26). O inglês AXKA dá 15 |
| `cassete_pisoteto_dutado` [Gree G-Prime 24-36k].`pre_m` | Colunas "Comprimento tubo padrão 5,0m" e "… para adição de carga ≤7,5m" (gree-gprime p51). O YAML já sinaliza |
| `cassete_pisoteto_dutado` [Gree G-Prime 54/56k].`pre_m` | "5,0m" e "≤9,5m" (p51). O YAML já sinaliza |
| `vrf.taxa_combinacao.LG_MV5` 50–130 % | O manual dos EUA diz 50–130 %. O PT permite até 200/160/130 % (1/2/3 módulos), mas diz "Apenas conseguimos garantir a operação com 130%" (fab/lg-mv5hp p5). O YAML fica do lado conservador |
| `vrf.limite_por_ambiente`, "(EN 378)" | O 0,44 kg/m³ aparece nas fontes ("European safety standard", Gree p180), mas nenhuma cita a EN 378 pelo nome |
| `eletrica.lado_do_ponto.Gree_hiwall`, "lado não confirmado" | A lacuna se mantém, mas há indício. A p27 do G-Top diz "A tomada deverá estar acessível após concluir a instalação", e a figura mostra "Cabo de alimentação interna" no feixe da evaporadora. Isso sugere alimentação pela evaporadora, sem afirmação explícita |

---

## (c) O que confere (lista compacta)

**Hi-wall** (215 de 225 campos):
- **Daikin EcoSwing 9/12/18/24k:** os 7 campos. O 18k tem "não é necessária carga adicional" com máximo de 15 m. Fonte: daikin-BR-INS p4, lida como imagem.
- **Daikin FTXM32:** os 5 campos (folheto p8).
- **Samsung TVHZ 9/12/18/22k:** os 7 campos (p1).
- **Samsung WindFree 24k:** todos os campos. O 12k confere fora o g/m.
- **Midea Airstill 12k:** os 7 campos (p16, p25, p37).
- **Springer AirVolution 9/12/18/22k e 33k:** os 7 campos.
- **Gree 9/12/18/30k:** os 7 campos. O 30k "12/40" está impresso igual nos dois manuais.
- **Elgin 9–30k:** os 35 campos.
- **Fujitsu Premium:** os 5 campos.
- **Fujitsu Essencial:** pares, máximos e desnível de 5 m.
- **`par_predominante`:** 7-9k, 12k, 18k e 36k na parte de hi-wall.
- **`regras_linha`:**
  - mínimo de 2 m (Midea/Gree/Elgin) e 3 m (Daikin/Samsung);
  - C.M.E. = linear + 0,3 m por conexão, já incluindo o desnível; 22 + 10 × 0,3 = 25 m;
  - sifão de sucção a cada 3 m.

**Cassete/piso-teto/dutado** (124 de 136):
- **LG ATUW 18/24/36/48-60:** todos os campos (PDB p6-29). O `fonte` só cita p6-9; ressalva de rastreabilidade.
- **Daikin SkyAir:** as 4 linhas.
- **Carrier/Midea 40KVQA:** 18k (exceto pré-carga) e 22k.
- **Carrier 40KVCB + 38CCVA:** todos os itens obrigatórios. C1 de 2.550/2.500 e 3.350/3.200 g; C4 de 30, 35 e 50 g/m acima de 7,5 m; desnível de 10 m.
- **Gree GKH REV05:** todos os campos, inclusive a divergência com a Rev.001 (50 m).
- **Gree G-Prime:** Ø, máximos, desníveis e g/m.
- **Fujitsu AUBH/ABBH 18-24, 30-45 e 54:** todos os campos.
- **Lacuna de dutado:** confirmada.
- **Sifão Gree:** a cada 6 m acima de 10 m.

**Cobre e isolamento** (76 de 96):
- **Parede:**
  - Daikin split 0,8/1,0 e 3/4" "1.0 (O)" (este do manual dos EUA);
  - Daikin VRV 5: os 7 valores e "flare só em recozido";
  - LG split 0,7/0,8/0,8/1,0;
  - Samsung DVM: os 7 valores, 1/2H;
  - Midea 0,80, com a ressalva dos 3.792 kPa;
  - Midea V6R 1,0/1,0/1,2/1,3;
  - Carrier 7/8" com 1,32.
- **Raios de curvatura:** Daikin 30/40/50 mm; Midea e Elgin 100 mm.
- **Flare e junta mecânica** acessíveis em R-32.
- **Brasagem:** Harris 0 = BCuP-2; silfoscoper com 2 % e 15 % de prata.
- **N2 passante:** LG 3 psig; Daikin 0,02 MPa.
- **Estanqueidade:**
  - Elgin 1,38 MPa;
  - LG 28,1 kgf/cm², cerca de 400 psi;
  - Midea 3.792 kPa;
  - LG VRF 550 psig por 24 h;
  - Midea 0,3 → 1,5 → 4,2 MPa, com correção de 0,01 MPa/°C;
  - Daikin ≥ 0,2 e ≤ 4,0 MPa.
- **SINAPI:**
  - 107239: 500/1.500 µmHg em 5 min, 2,179 h;
  - 107238: 0,5 cilindro, 1,5762 h;
  - 107241–43: só mão de obra.
- **Isolamento:**
  - Daikin split R-32 ≥ 10 mm, tubos separados;
  - Daikin VRV 15/20 mm, nas condições de temperatura e umidade;
  - Midea V6R 15/20 e 20/25 mm;
  - LG MV5 ≥ 1/2";
  - INI-C 9/13/19 mm e as faixas de Ø;
  - μ ≥ 10.000/7.000;
  - `id_por_tubo`;
  - "do not insulate gas and liquid pipes together" (LG);
  - isolar depois do teste e 100 % das conexões.

**VRF** (144 de 157):
- **Taxa de combinação:** Daikin, Samsung, Midea (200/150/130 %; AHU ≤ 100 % e ≤ 50 %) e Gree (135 %; ar novo ≤ 30 %).
- **Total de 1.000 m:** nos cinco fabricantes.
- **Mais distante:** Daikin 165/190, Samsung 200/220, Midea 175/200, Gree 200.
- **Após o 1º derivador:** 40 (90) e Samsung 45 (90).
- **Desníveis:**
  - Daikin 50/40/90 m; com a externa abaixo, a fonte exige CR mínima de 80–110 %, que o YAML não cita;
  - LG, Midea e Gree 110 m;
  - entre internas: 30/40/15/40/30/40 m.
- **Equivalentes de acessório** e multi-externa 10/13 m.
- **Size-up:** Daikin, LG e Midea.
- **Diâmetro por trecho:** as regras e os ramais menores do VRV 5.
- **Tabela Samsung:** as 6 linhas citadas.
- **Derivadores:**
  - Daikin VRV IV: códigos, faixas e headers;
  - Daikin VRV 5: códigos KHRQ23;
  - LG: headers;
  - Samsung: demais Y e headers;
  - Midea: 1º por HP e demais por ×100 W;
  - Gree: lacuna confirmada.
- **Regras de derivador:** as 7.
- **Carga adicional em kg/m:** todos os valores dos seis fabricantes caem nas faixas.
- **Parcelas fixas:** Daikin, VRV 5, LG, Midea e Gree.
- **Tetos:** < 100 kg e < 63,8 kg.
- **Recuperação de calor:** 3/2 tubos; LG ≤ 8 internas por porta e > 60.000 Btu/h em 2 portas; Midea > 16 kW em 2 portas; Samsung MCU → interna ≤ 45 m.
- **Sifão Midea V6R** a cada 10 m acima de 50 m. A fonte diz "recomendado".

**Dreno** (22 de 22):
- **Material:** PVC NBR 5648 DE 20/25/32 com coeficiente 1,0549, que dá 5,49 % (sinapi-CT-drenagem p7).
- **Diâmetros:**
  - hi-wall Midea ≥ 19,05 mm (airstill p8);
  - LG VP-25 com saída de 32 mm (lg-cassete p23);
  - Carrier com diâmetro interno de 32 mm (p19);
  - SkyAir "Ø 25 (interno) x Ø 32 (Externo)" (folheto p14).
- **Caimento:** LG 1/50–1/100 (cassete p23–24, 1 via p16); Carrier "aproximadamente 2°", que dá 3,49 %.
- **Suporte:** a cada 1,0–1,5 m, com o primeiro a ≤ 300 mm (Carrier p20; LG "Máx. 300 mm").
- **Sifão:**
  - Daikin: "Nenhum sifão é permitido" (daikin-BR-INS p8);
  - Midea All Easy: "deve possuir … sifão" × "Não faça um sifão diretamente após a saída" (p6 × p12);
  - fecho hídrico de 50 mm (Carrier p20).
- **Bomba e elevação:** LG até 700 mm (p24); Carrier e Midea a 750 mm do teto, com tubo de elevação a menos de 300 mm (Carrier p20; Midea p27).
- **Vários no mesmo tubo:** a saída mais distante fica mais alta, e a Carrier recomenda drenos individuais (p21).
- **Isolamento do dreno:** Elgin isola o embutido (p12); LG > 8 mm e 5 mm.
- **Degelo Daikin:** bocal com mangueira de Ø 16 mm (p10).
- **NBR 8160:** 4.1.3.1 exige separador absoluto (nbr8160 p4).

**Elétrica** (29 de 32):
- **Daikin:**
  - alimentação pela externa ("Não conecte o cabo de alimentação na unidade interna");
  - 3 núcleos de 2,0 mm²; interligação de 4 vias ≥ 1,5 mm²; IDR (daikin-BR-INS p8);
  - disjuntor 15/20 A (folheto p6).
- **Samsung:** 3G × 2,5 e 4G × 2,5 (9/12k); 3V × 2,5 + 3V × 1,5 + 2V × 1,0 (18/24k), com fusível de 16/20 A (p1).
- **LG comercial:**
  - 2,5 × 3C (18–36k) e 6,0 × 3C (48–60k);
  - "Select the wire size based on MCA. MFA is used to select the circuit breaker", com ELCB (PDB p7, p21).
- **Midea/Springer/Carrier:**
  - alimentação pela condensadora (airstill p27; Carrier p38);
  - circuito independente (airstill p28);
  - fiação para 1,25 × a corrente de plena carga (airvolution p38).
- **Elgin:**
  - alimentação pela **unidade interna** (p17);
  - PP 3 × 1,5 / 3 × 2,5 / 3 × 4,0 até 10 m; interligação PP 4 × 1,5 (p28);
  - disjuntor 10/16/25 A. Ressalva: o 12k quente/frio usa 16 A.
- **Gree:** interligação 4 × 1,5 mm²/1 kV (p33); curva C na G-Prime (p29).
- **VRF:**
  - VRV 5: cabo de 2,5 a 10 mm² (p39) e cabo blindado até a BS;
  - Midea V6R: internas e caixas MS no mesmo circuito e na mesma proteção (p162);
  - P-Q-E com 3 vias blindadas ≥ 0,75 mm², afastado 300/500 mm da força e fora do eletroduto dela (p162–164);
  - Daikin F1/F2 com 0,75–1,25 mm², ≤ 1.000 m e sem polaridade (RXYTQ p7, p17);
  - LG com 18 AWG blindado, aterrado só na externa principal (US p9).

**Afastamentos e altura** (26 de 31):
- **Daikin EcoSwing:** > 100 / > 50 / > 350 / 300 de trabalho (daikin-BR-INS p3–4).
- **Samsung UE:** traseira de 300.
- **LG hi-wall BR:** 300 atrás e à esquerda, 600 à direita, 700 à frente (p1).
- **Gree G-Top:** 30 atrás e à esquerda, 50 à direita, 50 acima, 200 cm à frente (p21).
- **Elgin:** 600/300/100/300 e 2.000 (p10).
- **Midea:** 600 acima, 300 à esquerda, 600 à direita, 300 atrás, 2,0 m à frente (p11).
- **Daikin:** altura recomendada de 1,8 m (p3).
- **Folga até o teto:** Daikin 30 mm (p4); Gree 15 cm (p21); Elgin 150 mm (p10). A Midea também pede 150 mm (p13) e a LG 200 mm (p1); nenhuma das duas consta no YAML.

**Dutos** (56 de 65):
- **Consumo de chapa:** 4,5293 / 5,6586 / 7,0157 kg × 1,0743 = 4,87 / 6,08 / 7,54 (sinapi-CT-dutos p10–14 e p22).
- **Acessórios:**
  - parafusos 3,7037 / 1,9231 / 1,3333;
  - fita de vedação 1,0; silicone 0,0401;
  - suporte a cada 1 m, com perfilado de 35 cm na #26 e de 55 cm na #24 e na #22 (a 98337 usa o suporte 96560);
  - lã 1,05 m²/m²; BOPP 9,4074 / 5,8462 / 4,6667; fita de arquear 3,0;
  - manta colada de PE com 5 mm e uma face metalizada (p35).
- **Flexível:**
  - SINAPI: DN 4"–14" com 1,05 m/m e colarinho (p77);
  - SMACNA S3.23 (menor comprimento possível), S3.24 (raio ≥ 1 diâmetro), S3.35 (suporte a cada 1,5 m) e comentário 3.8 (conector até 4,27 m).
- **Bitolas SINAPI:** #26 com 0,50 mm e 4,00 kg/m²; #24 com 0,64 e 5,12; #22 com 0,80 e 6,40.
- **Tabelas B.8 e B.9 (TDC, bobina de 1,20 m):**
  - B.8, 250 Pa: as 5 faixas conferem; ≤ 900 mm com 0,55 equivale ao "≤ 700 / 701–900" do YAML;
  - B.9, 500 Pa: as 5 faixas;
  - reforço a 0,60 m: 0,55 / 0,70 / 0,85.
- **Tabela circular:** as 5 faixas, em pressão positiva.
- **Consequências:** em 250 Pa a tabela antiga superestima a chapa de 31 a 90 cm; em 500 Pa pode subestimar (701–750 mm: 0,70 contra 0,64).
- **GSG da SMACNA:** 0,5512 / 0,7010 / 0,8534 mm e 4,42 / 5,64 / 6,86 kg/m² (smacna1995.txt, tabela de bitolas, linha 16148).
- **Suporte da SES-SP:** 3,0 m até 150 cm e 2,5 m acima.
- **Numeração "B.9" duplicada:** confirmada; o YAML já marca como A−.

**Contas refeitas** (13 de 13):

| Conta | Resultado | YAML |
|---|---|---|
| 4,5293 × 1,0743 | 4,8658 | 4,87 ✓ |
| 5,6586 × 1,0743 | 6,0790 | 6,08 ✓ |
| 7,0157 × 1,0743 | 7,5370 | 7,54 ✓ |
| 0,44 kg/m³ × 23,4 m³ | 10,296 kg | 10,3 ✓ |
| 500 µmHg × 133,322 Pa/mmHg | 66,66 Pa | 66,7 ✓ |
| C.M.E. 22 + 10 × 0,3 | 25,0 m | 25 ✓ |
| tan 2° | 3,49 % | ≈ 3,5 % ✓ |
| kg/m² SINAPI = e × 8,0 | 4,00 / 5,12 / 6,40 / 7,60 / 10,0 | consistente ✓ |
| SINAPI ÷ GSG − 1 | −9,5 % / −9,2 % / −6,7 % | "~10 %" ✓ (na #22 são 6,7 %) |
| 0,53 lb; 1,5 lb; 8,2 ft | 0,240 kg; 0,680 kg; 2,50 m | 0,24 / 0,68 / 2,5 ✓ |
| Fita PVC: perímetro do feixe ≈ 0,18 m ÷ passo de 25 mm | ≈ 7,2 m/m | 7–8 m/m ✓ (C) |
| Conversões pol → mm | 3/8 = 9,525; 7/8 = 22,225; 1 3/8 = 34,925 | 9,52 / 22,22 / 34,92 (truncado; diferença de 0,005 mm, sem efeito) |

**Massa do tubo:** o arquivo não tem conta de massa de tubo de cobre, então não havia o que refazer. Os demais pesos do arquivo são de chapa e foram conferidos.

---

## (d) O que não deu para conferir, e por quê

- **`testes.nbr_16655_2`:** foi reescrito por outro agente durante a conferência. A fonte é uma cópia não oficial (B), fora desta conferência.
- **Itens de critério da squad (C):** não têm fonte para conferir. São eles: `calculo_condensacao_C`, `regra_da_squad_C`, `infra_seca_selagem_proposta_C`, `medicao.S_regra_squad_C`, fita, suportes C e `altura_topo` adotada.
- **`medicao.perda_sinapi` 1,022727 (97328):** a composição não está no caderno SINAPI CT de instalações da biblioteca; só aparece no dossiê, que é fonte secundária.
- **SINAPI de suportes e kits (37591, 44414, 44830, 104325, guindaste):** não conferidos. Ficam fora das 9 prioridades.
- **Samsung F1/F2, "um par por linha":** não localizado a tempo.
- **Caimento de cerca de 2° na Midea:** só a Carrier foi lida.
- **`dutos.exigencias_nbr_16401_1_2008`, fibroso (500 Pa e 14 m/s) e `outros_itens` (NBR 17136, IT-13):** a NBR 16401-1 publicada, a NBR 6401 e a NBR 17136 não estão na biblioteca como texto. As tabelas B.8 e B.9 foram lidas no projeto de jul/2008, via palestra; a numeração e os valores da versão publicada não foram confirmados.
- **Seções 10 e 11** (exaustão, pressurização e listas-modelo): fora do escopo.
- **NBR 7541, NBR 16655-1 e NBR 16069:** ausentes da biblioteca.

**Ressalva de mercado:** as fontes de VRF não são brasileiras.
- Daikin VRV IV: limites do manual dos EUA; derivadores e carga do manual europeu.
- VRV 5: PT-PT, modelo europeu de 50 Hz.
- Samsung DVM S: data book europeu.
- Midea V6R: em inglês e romeno.
- LG MV5: há os manuais dos EUA e o global em português. Onde os dois divergem, o PT é mais restritivo (A1, A3).

**Achados úteis fora do escopo pedido:**
- O Elgin exige parede mínima de 0,8 mm (p28, nota 3), e `parede_min_mm` não tem coluna Elgin.
- A Gree (Rev.001 p12; G-Prime p28) aceita parede de "0,5 a 1,0 mm", desde que suporte 6,0 MPa.
- A Carrier 40KVCB aceita 0,80 mm de 3/8" a 3/4" (p27), menos que os 1,0 mm da regra do YAML.
- O LG hi-wall BR pede disjuntor de 15/20/25 A para 7–12/18/24k (p9).
- Faltam no YAML, para o VRV 5:
  - as faixas de HP do 1º derivador (8+10 / 12~20 / 22~28 HP, p28);
  - a regra do M75H quando o tubo acima do header é ≥ 34,9 mm;
  - o refnet KHRQ22M20TA entre BS e interna.
