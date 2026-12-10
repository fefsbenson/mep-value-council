> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Dossiê C — Instalação de expansão direta (split, multi-split, VRF) e método de levantamento a partir das pranchas

Data: 20/10/2026. Público: squad MEP Value Engineering Council (levantamento, análise crítica, reengenharia, precificação). Obras-alvo: residencial multifamiliar SP/SC, áreas comuns, comercial leve com VRF.

**Convenções.**
- Confiança: **A** = número lido em fonte primária (manual de instalação, data book, catálogo técnico do fabricante, caderno técnico SINAPI). **B** = fonte secundária confiável, ou documento de fabricante de outro mercado usado por analogia. **C** = inferência, cálculo próprio, blog ou varejo.
- "p." é a página do PDF (contagem do `pdftotext`), não a página impressa.
- Os PDFs baixados estão em `$MVC_BIBLIOTECA/hvac/C-manuais/`, com um `.txt` de mesmo nome extraído por `pdftotext -layout`.
- As notas detalhadas por fabricante, com mais linhas de tabela do que cabem aqui, estão em `$MVC_BIBLIOTECA/hvac/C-parts/` (`split-lg-samsung-daikin.md`, `split-midea-gree-elgin-fujitsu.md`, `vrf.md`, `cobre-isolamento-dreno-infra.md`). Elas são parte integrante deste dossiê.
- Ø em polegada (mm). 1/4" = 6,35; 3/8" = 9,52; 1/2" = 12,70; 5/8" = 15,88; 3/4" = 19,05; 7/8" = 22,22; 1.1/8" = 28,58; 1.3/8" = 34,92; 1.5/8" = 41,28 mm.
- 1 TR = 12.000 BTU/h = 3,517 kW. 1 psi = 6,895 kPa. 1 kgf/cm² ≈ 98,07 kPa. 500 µmHg (mícrons) ≈ 66,7 Pa.

**Limite desta pesquisa.** O orçamento de buscas web da sessão (200 buscas, compartilhado entre todos os agentes) esgotou no meio do trabalho. Daí em diante, só usei documentos baixados direto dos portais de fabricantes e da CAIXA. As lacunas que isso deixou estão listadas no fim.

**Documentos-chave achados (todos A):**
1. **SINAPI — Caderno Técnico "Instalações de Ar Condicionado"**, aferido e atualizado em 06/2026 (`sinapi-CT-instalacoes-ar-condicionado.pdf`, 194 p.). Traz composições novas para: split hi-wall de 9k a 36k, piso-teto de 18k a 80k, cassete de 18k a 60k, dutado de 18k a 36k, splitão de 10, 15 e 20 TR; teste de vazamento com N2; vácuo; limpeza de linha; carga de fluido por metro adicional. URL: https://www.caixa.gov.br/Downloads/sinapi-cadernos-tecnicos/SINAPI-CT-INSTALACOES-DE-AR-CONDICIONADO.pdf
2. **SINAPI — Caderno Técnico "Dutos para Ar Condicionado"**, aferido em 03/2024 (`sinapi-CT-dutos-ar-condicionado.pdf`): kg de chapa por m², perdas, suportes e mantas. URL: https://www.caixa.gov.br/Downloads/sinapi-cadernos-tecnicos/SINAPI-CT-DUTOS-PARA-AR-CONDICIONADO.pdf
3. **SINAPI — Caderno Técnico "Drenagem de Ar Condicionado"**, AF_08/2022 (`sinapi-CT-drenagem-ar-condicionado.pdf`).
4. Manuais de instalação e data books de Daikin, LG, Samsung, Midea/Springer/Carrier, Gree, Elgin e Fujitsu, além dos manuais VRF de Daikin VRV IV/VRV 5, LG Multi V 5, Samsung DVM S, Midea V6R e Gree GMV6 (lista completa nas notas `C-parts`).

O caderno SINAPI 06/2026 cita como base normativa a **ABNT NBR 16655-1:2018** e a **NBR 16401 partes 1, 2 e 3, edição 2024** (bibliografia, p. 10, A). **Correção do dossiê de normas (Missão A):** a NBR 16401-3:2024 foi **cancelada sem substituição em 06/2025**, e o CB-055 recomenda usar a edição de 2008. **Não repetir a referência "Parte 3, 2024" do caderno SINAPI.** As partes 1 e 2 de 2024, a NBR 15848:2024, a NBR 17081:2023 e a NBR 16655-1:2018 estão vigentes (catálogo ABNT, A).

A **NBR 16655** é a família normativa brasileira específica deste tema. Situação segundo o catálogo ABNT, via Missão A (A para vigência e escopo; o texto não foi lido):
- **Parte 1, "Projeto e instalação"** (02/2018, confirmada em 10/2023): sistemas split e compacto até 18 kW (60.000 BTU/h). O resumo de escopo cita projeto, fabricação e instalação de suportes da unidade externa e procedimentos de instalação e desempenho. Se trata de infraestrutura seca, isolamento e dreno, não está confirmado.
- **Parte 2** (02/2018, confirmada em 10/2023): **ensaio de estanqueidade, desidratação (vácuo) e carga de fluido** nas linhas entre unidades, até 18 kW. É a referência normativa para as seções 2.6 e 6.3 deste dossiê; as pressões e os critérios dela não foram lidos.
- **Parte 3** (07/2019): cálculo simplificado de carga térmica residencial.

Detalhes no dossiê de normas: `$MVC_BIBLIOTECA/hvac/A-normas-legislacao.md`.

---

## 1. Tubulação frigorígena por capacidade e por fabricante

### 1.1 Como ler as tabelas

- **Pré-carga** é o comprimento de linha (líquido + sucção, medido em metros de linha, não de tubo somado) já coberto pela carga de fábrica. Acima dele, soma-se a **carga adicional** (g por metro de linha, calculada pelo Ø do líquido).
- **Máx.** é o comprimento máximo de linha. Na Midea/Carrier, o limite é de comprimento **equivalente**: C.M.E. = comprimento linear + 0,3 m por curva, com o desnível já incluído (Airstill p17; AirVolution p24–25, A). Nos demais fabricantes, o limite é de comprimento real.
- **Desnível** é a diferença de cota entre evaporadora e condensadora.
- Os números valem para o **modelo citado**. A conclusão central da pesquisa é que **não existe padrão de mercado por BTU/h**: o mesmo "24k" sai com 1/4"+1/2", 1/4"+5/8" ou 3/8"+5/8" conforme a marca.

### 1.2 Hi-wall (o caso mais comum em residencial)

| BTU/h | Fabricante / linha (mercado) | Refrig. | Ø líq. / Ø suc. | Pré-carga (m) | Mín.–Máx. (m) | Desnível (m) | Adicional (g/m) | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| 9k | Daikin EcoSwing Smart/Gold FTKP/FTHP (BR) | R-32 | 1/4 / 3/8 | 10 | 3–15 | 12 | 20 | daikin-BR-INS-FTHP-FTKP…pdf p4 | A |
| 12k | Daikin EcoSwing (BR) | R-32 | 1/4 / 3/8 | 10 | 3–15 | 12 | 20 | idem | A |
| 18k | Daikin EcoSwing (BR) | R-32 | 1/4 / 1/2 | 15 (= máx.) | 3–15 | 12 | não precisa | idem | A |
| 24k | Daikin EcoSwing (BR) | R-32 | 1/4 / 1/2 | 10 | 3–30 | 20 | 20 | idem | A |
| 32k | Daikin FTXM32/RXM32 (BR) | R-32 | 1/4 / 5/8 | 10 | –/30 | 20 | n/d | daikin-BR-folheto-hiwall-R32-202108.pdf | A |
| 9/12k | Samsung Digital Inverter Ultra AR**TVHZ (BR) | R-410A | 1/4 / 3/8 | 7,5 | 3–15 | 7 | 15 | samsung-AR12TVHZ…IB.pdf p1–2 | A |
| 18k | Samsung AR18TVHZ (BR) | R-410A | 1/4 / 1/2 | 7,5 | 3–30 | 15 | 15 | idem | A (Ø líq. B) |
| 22k ("24") | Samsung AR24TVHZ (BR) | R-410A | 1/4 / 5/8 | 7,5 | 3–30 | 15 | 15 | idem | A (Ø líq. B) |
| 9/12k | Samsung WindFree R-32 (manual UE) | R-32 | 1/4 / 3/8 | 5 | 3–15 | 8 | 15 (TXEA: 10) | samsung-windfree-avant…IT.pdf p7, p26 | B (proxy BR) |
| 18/24k | Samsung WindFree R-32 (UE) | R-32 | 1/4 / 1/2 (18) · 1/4 / 5/8 (24) | 5 | 3–30 | 15 | 15 | idem | B |
| 12k | Midea Airstill/Vertu Plus 42/38BVQA12 (BR) | R-32 | 1/4 / 3/8 | 5 | 2–25 eq. | 10 | 12 | midea-airstill…IOM.pdf p16–17, 37 | A |
| 9k | Springer Midea AirVolution 42AFV/38TV (BR) | R-410A | 1/4 / 3/8 | 7,5 | 2–25 eq. | 10 | 9 | springermidea-airvolution-instal.pdf p24, 44 | A |
| 12k | Springer Midea AirVolution (BR) | R-410A | **1/4 / 1/2** | 7,5 | 2–25 eq. | 10 | 11 | idem p45 | A |
| 18k | Springer Midea AirVolution (BR) | R-410A | 1/4 / 1/2 | 7,5 | 2–30 eq. | 20 | 10 | idem p46 | A |
| 22k | Springer Midea AirVolution (BR) | R-410A | 3/8 / 5/8 | 7,5 | 2–30 eq. | 20 | 12 | idem p47 | A |
| 33k | Springer Midea 42MB/38MBQA33 (BR) | R-410A | 3/8 / 5/8 | 5 | 2–50 eq. | 25 | 30 | springermidea-33k…IOM.pdf item 6.1/6.7 | A |
| 9k | Gree G-Top Auto / G-Diamond / G-Classic 2026 (BR) | R-32 | 1/4 / 3/8 | 5 | 2–15 | 10 | 12 (F) / 16 (Q/F) | gree-gtop-auto…pdf p38; gree-gclassic-2026 p52–55 | A |
| 12k | Gree (BR) | R-32 | 1/4 / 3/8 | 5 | 2–20 | 10 | 12 / 16 | idem | A |
| 18k | Gree (BR) | R-32 | 1/4 / 1/2 | 5 | 2–25 | 10 | 12 / 16 | idem | A |
| 24k | Gree (BR) | R-32 | 1/4 / 1/2 | 5 | 2–25 | 10 | 20 | idem | A |
| 30k | Gree G-Top / G-Classic (BR) | R-32 | 1/4 / 5/8 | 5 | 2–25 | 10 | 12 / 40 (como impresso) | idem | A |
| 9/12k | Elgin HJFC/HJQC (BR, 12/2025) | R-32 | 1/4 / 3/8 | 5 | 2–15 | 7 | 20 | elgin-hjfc-hjqc-instalacao.pdf p10, 21, 28 | A |
| 18k | Elgin (BR) | R-32 | 1/4 / **3/8** | 5 | 2–20 | 8 | 25 | idem | A |
| 24k | Elgin (BR) | R-32 | 1/4 / 5/8 | 5 | 2–20 | 10 | 25 | idem | A |
| 30k | Elgin (BR) | R-32 | 1/4 / 5/8 | 5 | 2–20 | 10 | 25 | idem | A |
| 9/12k | Fujitsu Premium ASBG (BR) | R-32 | 1/4 / 3/8 | 15 | –/20 | 15 | n/d | fujitsu-catalogo-hiwall-premium…pdf p3–4 | A |
| 18k | Fujitsu Premium (BR) | R-32 | 1/4 / 1/2 | 15 | –/20 | 15 | n/d | idem | A |
| 24k | Fujitsu Premium (BR) | R-32 | 1/4 / 1/2 | 15 | –/30 | 25 | n/d | idem | A |
| 27/31k | Fujitsu Premium ASBH (BR) | R-32 | 3/8 / 5/8 | 20 / 25 | –/50 | 30 | n/d | idem | A |
| 9–36k | Fujitsu Essencial ASKA (BR) | R-32 | 1/4 / 3/8 (9–12) · 1/4 / 1/2 (18) · 1/4 / 5/8 (24) · 3/8 / 5/8 (30–36) | n/d | –/15 (9–12); 30 | **5** | n/d | fujitsu-catalogo-hiwall-essencial…pdf p5 | A (desnível atípico: confirmar) |
| 7–24k | LG evaporadora hi-wall de Multi Inverter (BR) | R-410A | 1/4 / 3/8 (7–12) · 1/4 / 1/2 (18–24) | (ver multi) | — | — | — | lg-BR-folheto-multi-inverter-202403.pdf p2 | A |
| 9–32k | **LG Dual Inverter residencial (BR)** | R-32 | **não confirmado** (manual de instalação não publicado no portal BR) | | | | | — | lacuna |

### 1.3 Cassete, piso-teto e dutado (áreas comuns e comercial leve)

| Conjunto | Tipo | BTU/h | Refrig. | Ø líq. / Ø gás | Pré-carga | Máx. (m) | Desnível (m) | Adicional | Fonte | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| LG ATUW/ATNW18 (BR) | cassete 4 vias / 1 via | 18k | R-410A | 1/4 / 1/2 | 7,5 m | 30 (mín. 5) | 20 | 20 g/m | lg-BR-PDB-SCAC-unidades-externas-202405.pdf p6–9 | A |
| LG ATUW24 (BR) | cassete | 24k | R-410A | **3/8 / 5/8** | 7,5 m | 50 (mín. 5) | 30 | 40 g/m | idem p10–13 | A |
| LG ATUW36 / AVUW36 (BR) | cassete / piso-teto | 36k | R-410A | 3/8 / 5/8 | 7,5 m | 50 | 30 | 40 g/m | idem p14–19 | A |
| LG ATUW48/60, AVUW48/60 (BR) | cassete / piso-teto | 48–60k | R-410A | 3/8 / 3/4 | 7,5 m | 50 | 30 | 40 g/m | idem p20–29 | A |
| Daikin SkyAir FKQA/FDMQA18–24 + RZAQ (BR) | cassete 1 via / duto | 18–24k | R-32 | 1/4 / 1/2 | 10 m | 30 | 20 | n/d no folheto | daikin-BR-folheto-skyair-R32-202509.pdf | A |
| Daikin SkyAir FCQA30/36, FDMQA30 + RZAQ (BR) | cassete / duto | 30–36k | R-32 | 3/8 / 5/8 | 10 m | 30 | 20 | n/d | idem | A |
| Daikin SkyAir FCQ/FBQ30–36 + RZQ (BR) | cassete / duto | 30–36k | R-410A | 3/8 / 5/8 | **30 m** | 50 (eq. 70) | 30 | n/d | daikin-BR-folheto-skyair-duto-cassete-202410.pdf | A |
| Daikin SkyAir FCQ/FBQ42–48 + RZQ (BR) | cassete / duto | 42–48k | R-410A | 3/8 / 5/8 | 30 m | 75 (eq. 90) | 30 | n/d | idem | A |
| Carrier 40KVQA / Midea 40KVQOA18 + 38TVQA (BR) | cassete 4 vias / 1 via | 18k | R-410A | 1/4 / 1/2 | 5 m (+25 g já na partida) | 30 eq. | 20 | 10 g/m | midea-cassete-4vias…pdf p28–29, 36 | A |
| Carrier/Midea 22k (BR) | cassete | 22k | R-410A | 1/4 / 5/8 | 5 m | 30 eq. | 20 | 12 g/m | idem | A |
| Carrier 40KVCB30/36 + 38CCVA (BR) | cassete | 30–36k | R-410A | 3/8 / 3/4 até 10 m (7/8 recomendado) e 7/8 de 10 a 30 m | **só 500 g de fábrica** | 30 eq. | 10 | C1 2.500–2.550 g + 30 g/m acima de 7,5 m | carrier-cassete-inverter-40KVCB-IOM.pdf p25–26, 34 | A |
| Carrier 40KVCB48/60 + 38CCVA (BR) | cassete | 48–60k | R-410A | 3/8 / 7/8 até 10 m (1" recomendado) e 1.1/8 de 10 a 30 m | só 500 g | 30 eq. | 10 | C1 3.200–3.350 g + 35/50 g/m | idem | A |
| Gree GKH18–60D3FI (BR, REV05) | cassete | 18–60k | R-410A | 1/4 / 1/2 (18) · 3/8 / 5/8 (24–48) · 3/8 / 3/4 (60) | 7,5 m | 20 (18) · 30 (24–36) · 50 (42–60) | 15 (≤42k) · 30 (48–60k) | 60 g/m (24, 36, 60k) | gree-cassete-inverter-60k-rev05.pdf p11, 17, 24 | A |
| Gree cassete Rev.001 (mesmos modelos) | cassete | 24/36k | R-410A | idem | — | **50** | 15 | — | gree-cassete-inverter-R410-rev001.pdf p12 | A (diverge do REV05) |
| Gree G-Prime Compact 2026 GKC/GTC (BR) | cassete / piso-teto | 24–36k | R-32 | 1/4 / 5/8 | 5 m (tabela ambígua: até 7,5 m) | 30 | 20 | 16 (24k) / 20 (36k) g/m | gree-gprime-inverter-compact-2026.pdf p28, 51 | A/B |
| Gree G-Prime Compact 2026 (BR) | cassete / piso-teto | 54/56k | R-32 | 3/8 / 5/8 | 5 m (até 9,5 m?) | 50 | 30 | 35 g/m | idem | A/B |
| Fujitsu AUBH/ABBH18–24 + AOBH (BR) | cassete / teto | 18–24k | R-32 | 1/4 / 1/2 | 20 m | 30 | 20/25 | n/d | fujitsu-catalogo-cassete-AUBH-R32.pdf p3–4 | A |
| Fujitsu AUBH/ABBH30–45 (BR) | cassete / teto | 30–45k | R-32 | 3/8 / 5/8 | 30 m | 50 | 30 | n/d | idem | A |
| Fujitsu AUBH/ABBH54 (BR) | cassete / teto | 54k | R-32 | 3/8 / 5/8 | 30 m | 75 | 30 | n/d | idem | A |

**Dutado:** só achei tabela de dutado nos folhetos Daikin SkyAir (FDMQA/FBQ, acima). O data book LG BR 2024 não tem dutado single-split. Para Midea, Gree, Elgin, Fujitsu e Samsung, não obtive manual de dutado (lacuna).

### 1.4 Consolidado: onde convergem e onde divergem

| Capacidade | Par de Ø predominante | Exceções confirmadas em manual |
|---|---|---|
| 7–9k | 1/4" + 3/8" | nenhuma |
| 12k | 1/4" + 3/8" | Springer AirVolution 12k R-410A: 1/4" + **1/2"** |
| 18k | 1/4" + 1/2" | Elgin 18k: 1/4" + **3/8"** |
| 22–24k | 1/4" + 1/2" (Daikin BR, Gree, Fujitsu Premium) | 1/4" + 5/8" (Samsung, Elgin, Fujitsu Essencial); 3/8" + 5/8" (Springer 22k, LG cassete 24k, Gree cassete 24k) |
| 27–33k | 1/4" + 5/8" (Daikin 32k, Gree 30k, Elgin 30k) | 3/8" + 5/8" (Fujitsu 27/31k, Springer 33k, Daikin SkyAir 30k) |
| 36k | 3/8" + 5/8" | Carrier 38CCVA 36k: 3/8" + 3/4"/7/8" |
| 48–60k | 3/8" + 3/4" (LG, Gree 60k) | 3/8" + 5/8" (Daikin SkyAir 48k, Gree 48k, Fujitsu 54k); 3/8" + 7/8"/1.1/8" (Carrier 48–60k) |

| Parâmetro | Faixa encontrada | Consequência para o levantamento |
|---|---|---|
| Pré-carga | 5 m (Midea R-32, Gree, Elgin, Samsung R-32) · 7,5 m (Samsung R-410A, LG comercial, Springer R-410A) · 10 m (Daikin R-32) · 15–30 m (Fujitsu, Daikin SkyAir R-410A) · **500 g de "holding charge"** (Carrier 38CCVA 30–60k) | Carga adicional = (L − pré-carga) × g/m **do modelo**. Se o modelo não está definido, orçar pelo pior caso (5 m). |
| Adicional, líquido 1/4" | 9–25 g/m | — |
| Adicional, líquido 3/8" | 20–60 g/m | — |
| Máx. hi-wall 9–12k | 15 m (Daikin BR, Samsung, Elgin, Gree 9k) a 25 m eq. (Midea) | Em prédio, condensadora em cobertura ou térreo raramente atende 9–12k. |
| Desnível hi-wall 9–12k | 5 m (Fujitsu Essencial) · 7–8 m (Samsung, Elgin) · 10–12 m (Gree, Midea, Daikin) · 15 m (Fujitsu Premium) | Varanda técnica do próprio andar atende; prumada central não. |
| Mínimo | 2 m (Midea, Gree, Elgin) · 3 m (Daikin, Samsung, Gree cassete) · 5 m (LG comercial) | Condensadora "colada" na evaporadora exige laço para completar o mínimo. |

Fontes: as indicadas em cada linha. Os links completos dos PDFs estão nas notas `C-parts/split-lg-samsung-daikin.md` e `C-parts/split-midea-gree-elgin-fujitsu.md` (por exemplo, https://www.daikin.com.br/static/uploads/conteudos/downloads/download63d8041964d76.pdf ; https://www.lg.com/content/dam/channelbtb/lgcom/br/business/download/airsolution/202405_PDB_SCAC_Unidades%20Externas_20240630_004938_.pdf ; https://gree.com.br/manuais/ ; https://content.elgin.com.br/assets/arquivos/portal-apoio-novo/0A97E170674D8468DA7986CAE922C24C.pdf ; https://www.generalww.com/br/support/downloads/split/index.html ; https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-springer-midea-airvolution-inverter/Manual%20de%20Instala%C3%A7%C3%A3o.pdf).

## 2. Tubo de cobre: norma, parede, têmpera, massa, conexões, brasagem, testes

### 2.1 Normas

| Norma | Título | Edição / situação | Conf. |
|---|---|---|---|
| ABNT NBR 7541 | Tubo de cobre sem costura para refrigeração e ar-condicionado — Requisitos | **Vigente**, edição 2004 (anteriores 1982 e 2001), confirmada em 2011, 2015, 2019 e 07/2024, pelo histórico do catálogo ABNT (Missão A). O aviso de "cancelada" no normas.com.br é genérico, aparece até em norma vigente; para vigência, usar o campo Histórico | A (vigência) |
| ABNT NBR 13206 | Tubo de cobre leve, médio e pesado, sem costura, para condução de fluidos — Requisitos | 05/2010, confirmada em 2014, 2019 e 2024. Escopo: barras retas, inclusive para gases refrigerantes | B |
| ABNT NBR 11720 | Conexões para união de tubos de cobre por soldagem ou brasagem capilar | 05/2010, listada como vigente | B |
| ASTM B280 | Seamless Copper Tube for Air Conditioning and Refrigeration Field Service (ACR) | Referência citada pelos manuais LG e Daikin; a revisão atual não foi confirmada | B |

- O SINAPI (insumos 39660 a 39666) descreve o tubo de cobre flexível de 1/4" a 3/4" com **parede de 0,79 mm (1/32")**, citando a NBR 7541, em rolos de 15 m (orcamentor.com/insumo/39662). A relação "NBR 7541 = 0,79 mm" vem do SINAPI; **a tabela de espessuras da norma não foi lida** (B).
- Na mesma linha, o manual Elgin 12/2025 diz "espessura mínima 0,8 mm, conforme NBR 7541" (elgin p28, A).

### 2.2 Espessura de parede: o que cada fabricante exige

| Ø | Daikin split R-32 | Daikin VRV 5 R-32 | LG split / Multi V 5 | Samsung DVM S | Midea split / V6R | Gree cassete | Mercado BR (panqueca) |
|---|---|---|---|---|---|---|---|
| 1/4" | 0,8 (O) | ≥ 0,80 (O) | 0,7 / 0,76 | 0,70 | 0,80 / 0,8 | 0,5–1,0 a 6,0 MPa | 0,79 |
| 3/8" | 0,8 | ≥ 0,80 | 0,8 / 0,76 | 0,70 | 0,80 / 0,8 | idem | 0,79 |
| 1/2" | 0,8 | ≥ 0,80 | 0,8 / 0,76 | 0,80 | 0,80 / 0,8 | idem | 0,79 |
| 5/8" | **1,0** | **≥ 0,99** | **1,0** / 0,76 | **1,00** | 0,80 / **1,0** | idem | **0,79** |
| 3/4" | **1,0 (O)** | **≥ 0,80 (1/2H)** | — / 0,76 | 0,90 (1/2H) | — / **1,0** | idem | **0,79** |
| 7/8" | — | ≥ 0,80 (1/2H) | — / 0,76 | 0,90 | 1,32 (Carrier cassete) / **1,2** | — | — |
| 1.1/8" | — | ≥ 0,99 (1/2H) | — / 0,76 | 1,10 | — / **1,3** | — | — |

Fontes: daikin-R32-split-FTKF-RKF-FTXC-3P601788-US.pdf p13; daikin-VRV5-REYA-IM-PT.pdf p27; lg-BR-IM-hiwall-ArtCool-multi-202402.pdf p1; lg-MultiV5-IM-outdoor-US.pdf p50; samsung-DVMS-ODU-samtech.pdf p117; midea-airstill p18; midea-V6R-TM-2022.pdf p126; carrier-cassete-40KVCB p27; gree-gprime-compact-2026 p28 (A).

**Regras que decorrem disso:**
1. O flexível de mercado com 1/32" (0,79 mm) atende 1/4", 3/8" e 1/2" em todos os manuais lidos (C, por comparação).
2. **Em 5/8" e 3/4", o 1/32" fica abaixo do mínimo de Daikin, LG (split), Samsung e Midea V6R.** O valor de 1,0 mm aparece em todos esses manuais (A). O tubo flexível de 5/8" e 3/4" vendido como "1/32"" é o erro de especificação mais caro e mais frequente deste tema. Um caderno público recente (DER-ES 1610, 10/2025, `der-es-1610-climatizacao.pdf` p1) especifica "1/32"" até 1.1/8" (B), o que nenhum manual lido aceita.
3. A partir de 3/4", Daikin VRV 5 e Samsung pedem **meio-duro (1/2H) em barra**. A Samsung diz que o recozido "rompe" nesses Ø (p117, A). Juntas flare **só em recozido** (Daikin VRV 5 p27; LG R-32 p12, A).
4. Exceção: a Midea aceita parede menor que 0,80 mm se o tubo for homologado para 3.792 kPa (550 psig) (Airstill p18, A).
5. Memoriais públicos também erram no sentido contrário. A especificação SES-SP "Polo Ostomia" pede "classe L, mínima de 1/16", conforme ASTM B-88" (`sessp-md-ac-polo-ostomia.pdf` p.≈9, B). Esse texto mistura norma de tubo hidráulico (B88) com a de refrigeração (B280) e superdimensiona a parede, gerando custo sem ganho funcional. É ponto de engenharia de valor, desde que o fabricante do equipamento aceite a parede menor.

### 2.3 Massa por metro (para converter preço em R$/kg)

m [kg/m] = π·(D − e)·e·0,00894 (D e e em mm; ρ = 8,94 g/cm³). **Cálculo próprio (C)**, conferido contra quatro pontos do catálogo Wieland (6,35×0,76 → 0,119; 9,53×0,76 → 0,187; 12,70×0,76 → 0,254; 15,88×0,76 → 0,322 kg/m, B) e contra a tabela da LG Multi V 5 (recozido: 1/4" 0,081 lb/ft = 0,121 kg/m; 3/8" 0,134 lb/ft = 0,199 kg/m; 1/2" 0,182 lb/ft = 0,271 kg/m; 5/8" 0,251 lb/ft = 0,374 kg/m, p50, A).

| Ø | e = 0,79 mm | e = 0,80 | e = 1,00 | e = 1,20 | e = 1,59 (1/16") |
|---|---|---|---|---|---|
| 1/4" | 0,123 | 0,125 | 0,150 | 0,174 | 0,213 |
| 3/8" | 0,194 | 0,196 | 0,239 | 0,280 | 0,354 |
| 1/2" | 0,264 | 0,267 | 0,329 | 0,388 | 0,496 |
| 5/8" | 0,335 | 0,339 | 0,418 | 0,495 | 0,638 |
| 3/4" | 0,405 | 0,410 | 0,507 | 0,602 | 0,780 |
| 7/8" | 0,475 | 0,481 | 0,596 | 0,708 | 0,921 |
| 1.1/8" | 0,617 | 0,624 | 0,775 | 0,923 | 1,205 |
| 1.3/8" | 0,757 | 0,767 | 0,953 | 1,136 | 1,488 |
| 1.5/8" | 0,898 | 0,910 | 1,131 | 1,351 | 1,772 |

Exemplos: um rolo de 15 m de 3/8"×1/32" pesa ≈ 2,9 kg. Fornecedor que cota "por kg" com parede menor entrega mais metros e menos resistência; confira a parede na nota fiscal e na etiqueta.

### 2.4 Formas de fornecimento

| Forma | Dado | Conf. |
|---|---|---|
| Rolo "panqueca", recozido (O) | 3/16" a 3/4", rolos de 15 m (Termomecanica via AECweb; SINAPI 39660–39666) | B |
| Barra rígida (1/2H ou H) | NBR 13206 = "unidades retas". **O comprimento comercial no Brasil (5 m?) não foi confirmado** | lacuna |
| LWC (bobina "level wound") | Comum no exterior para VRF; oferta no Brasil não documentada | lacuna |

### 2.5 Conexões: quando usar cada uma

| Peça | Uso | Fonte | Conf. |
|---|---|---|---|
| Porca flare (latão) + flange 45° | Ligação nas válvulas de serviço da condensadora e na evaporadora. A porca normalmente **vem com o equipamento**: SINAPI 06/2026 lista "porca para conexão do tubo de cobre" como insumo no split dutado (44409/44411) e como insumo excluído nos hi-wall | sinapi-CT-instalacoes p12, p139 | A |
| R-32: flare reaproveitável **acessível** | Juntas flare e conectores mecânicos reutilizáveis têm de ficar acessíveis para manutenção. Flare refeita em ambiente interno deve ser reabocardada | daikin R-32 split p13; lg-BR-cassete-IM-2023 p6, p8 | A |
| Junta mecânica (prensa/anel, tipo Zoomlock ou Lokring) | Daikin VRV 5 aceita só junta conforme **ISO 14903** | daikin-VRV5 p5 | A |
| Luva, curva, redução, tê de solda capilar (NBR 11720) | Emendas em panqueca (rolo acabou), toda mudança de direção em barra 1/2H, reduções entre Ø da infraestrutura e da conexão do equipamento | — | B |
| Derivador Y / refnet / header | VRF e multi-split com derivação: kit do fabricante (seção 8) | manuais VRF | A |
| Proibições | Não reutilizar tubo de instalação anterior; não reutilizar junta flare; não usar solda de estanho em linha de refrigerante | daikin split p12; VRV 5 p5 | A |

Torque das porcas flare, em N·m (varia até cerca de 40% entre fabricantes; vale o manual do equipamento instalado):

| Ø | Daikin R-32 | Samsung | LG | Gree |
|---|---|---|---|---|
| 1/4" | 14,2–17,2 | 14–18 | 17,6–24,5 | 15–20 (hi-wall) / 15–30 (cassete) |
| 3/8" | 32,7–39,9 | 34–42 | 33,3–41,2 | 30–40 / 35–40 |
| 1/2" | 49,5–60,3 | 49–61 | 53,9–64,7 | 45–55 / 45–50 |
| 5/8" | 61,8–75,4 | 68–82 | 61,7–80,4 | 60–65 |
| 3/4" | — | — | — | 70–75 |

Raio mínimo de curvatura: Daikin 30 mm (1/4"–3/8"), 40 mm (1/2") e 50 mm (5/8"–3/4"); Midea e Elgin 100 mm; Gree 100–150 mm (A). Para levantamento, curvas em flexível não geram peça, mas em barra 1/2H cada mudança de direção vira **curva de solda**.

### 2.6 Brasagem, estanqueidade e vácuo

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Liga cobre–cobre | Foscoper (BCuP-2, P 7–7,5%, fusão 710–793 °C, sem fluxo) ou silfoscoper (2% ou 15% Ag; o BCuP-5 com 15% Ag é mais dúctil, indicado para vibração) | harris-boletim-ligas-fosforosas-2018.pdf p1–3 | A |
| Cobre–latão/aço | Fosforosa com aço é proibida; usar prata 25–50% com fluxo | fichas Harris; ifsc-semana4 p2 | A |
| N2 passante durante a brasagem | LG ≥ 3 psig contínuo; Daikin 0,02 MPa (≈ 2,9 psi) | lg-MultiV5 p59; daikin-RXYQ72 p84 | A |
| Teste com N2, split | Elgin **1,38 MPa (200 psi)**; Midea **máx.** 3.792 kPa (550 psig); LG hi-wall 28,1 kgf/cm² (≈ 400 psi) | elgin p19; midea-airstill p23; lg-BR-IM-hiwall p2 | A |
| Teste com N2, VRF | LG 550 psig (≈ 3,8 MPa) por 24 h; Midea 0,3 MPa/3 min → 1,5 MPa/3 min → **4,2 MPa por 24 h** (correção de 0,01 MPa/°C); Daikin ≥ 0,2 MPa e nunca acima de 4,0 MPa | lg-MultiV5 p122; midea-V6R p152; daikin VRV 5 p33 | A |
| Teste N2 (SINAPI 107238) | "Pressão máxima de teste segura"; aguardar estabilização; espuma em conexões; **0,5 cilindro de N2 de 1 m³ (7 L) por ponto de teste** | sinapi-CT-instalacoes p175 | A |
| Vácuo, split | Midea/Elgin 250–500 µmHg com vacuômetro eletrônico; Samsung triplo 4.000 → 2.000 → 500 µm com quebra de N2 a 50 kPa; Daikin BR só "−0,1 MPa (−76 cmHg) no manômetro" | midea p23–24; elgin p20; samsung DIU p2; daikin BR p10 | A |
| Vácuo (SINAPI 107239) | **500 µmHg com a bomba ligada; ≤ 1.500 µmHg após 5 min com a bomba parada**; vacuômetro no ponto mais distante da bomba; mangueira ≤ 1 m | sinapi-CT-instalacoes p119 | A |
| Vácuo, VRF | LG ≤ 500 µm, manter 1 h; Daikin/Samsung −100,7 kPa (≈ 5 Torr ≈ 5.000 µm) por ≥ 2 h, retenção de 1 h; Midea ≈ 4 mmHg | manuais VRF | A |
| Limpeza de linha (SINAPI 107240) | R-141b (≈ 500 mL) empurrado com N2 a ≈ 345 kPa (50 psi), por linha. Aplica-se a reaproveitamento ou contaminação, não à linha nova | sinapi-CT-instalacoes p177 | A |

**NBR 16655-2:2018: estanqueidade, desidratação e carga (split e compacto até 18 kW).** Valores de cópia não oficial do texto, com erros de extração na Tabela 2, repassados pela Missão A (B):

| Etapa | Exigência | Item |
|---|---|---|
| Estanqueidade 1 | N2 a **300 kPa por 5 min**, sem queda | 4.8.1 |
| Estanqueidade 2 | N2 a **1.500 kPa por 5 min**, sem queda | 4.8.2 |
| Resistência mecânica | N2 na pressão de saturação do fluido conforme NBR 13598 (o exemplo usa 63 °C) | 4.8.3 |
| Microvazamento | Manter essa pressão por **24 h**, registrando a temperatura ambiente e corrigindo a pressão (a norma não dá fórmula) | 4.8.4 |
| Bomba de vácuo | Deve atingir 75 µmHg (0,010 kPa abs); se não chegar a 150 µmHg em 5 min, trocar o óleo e, persistindo, a bomba | 4.9.2 a); 4.9.2.1 |
| Mangueiras | 150 µmHg, estável por 5 min sem a bomba | 4.9.2 b) |
| 1º vácuo + quebra | Até 4.500 µmHg (0,60 kPa abs); quebra com N2 a 50 kPa manométrico; repetir uma vez | 4.9.2 d) |
| Vácuo final | **1.500 µmHg com a bomba ligada por no mínimo 3 h**; com a bomba fechada, ≤ 3.000 µmHg em 5 min | 4.9.2 e) |
| Verificação de 24 h | Após 24 h, continuar até 3.000 µmHg | 4.9.2 g) |
| Carga | Por peso, com balança eletrônica; abrir o cilindro só com ≤ 1.500 µmHg; adicional por metro conforme o fabricante | 4.10 |
| Verificação de carga | Válvula termostática: sub-resfriamento de 5–10 °C e superaquecimento de 8–12 °C; capilar: retirar e recarregar por peso; VRF: autodiagnóstico do fabricante | 4.10 |

Leitura (C):
- **O número final de vácuo da norma (1.500 µm) é menos exigente que os 500 µm do SINAPI e dos manuais Midea, Elgin, Samsung e LG.** Em compensação, o procedimento é muito mais longo: 3 h de bomba, uma quebra com N2 e verificações de 24 h na pressão e no vácuo.
- **Para especificação e laudo em split residencial, citar a NBR 16655-2 como procedimento** (etapas, tempos, 24 h) e adotar como meta numérica o mais rigoroso entre a norma e o manual do fabricante: ≤ 500 µm quando o manual pedir; teste de N2 na pressão do fabricante, se maior que a da norma.
- **Impacto no orçamento:** a composição SINAPI 107239 tem 2,18 h de mecânico + 2,18 h de ajudante por vácuo, abaixo das 3 h mínimas de bomba da norma (o equipamento pode operar sem o oficial o tempo todo; a premissa SINAPI não foi conferida contra a norma). A SINAPI 107238 tem 1,58 h por teste de N2, mas a norma exige 24 h de retenção. Os dois implicam retorno da equipe no dia seguinte: considerar no cronograma e na mão de obra.
- Vale a ressalva de que os valores vêm de cópia não oficial: conferir no texto oficial antes de cravar em contrato.

Fontes: manuais citados; https://www.caixa.gov.br/Downloads/sinapi-cadernos-tecnicos/SINAPI-CT-INSTALACOES-DE-AR-CONDICIONADO.pdf ; normas.com.br/visualizar/abnt-nbr-nm/405 ; orcamentor.com/insumo/39662 ; ch-delivery.lincolnelectric.com (fichas Harris).

---

## 3. Isolamento térmico da linha frigorígena

### 3.1 Materiais

| Produto | λ (W/m·K) | μ (difusão de vapor) | Temperatura | Barra | Fonte | Conf. |
|---|---|---|---|---|---|---|
| AF/Armaflex (borracha nitrílica, elastomérico) | 0,033 (0 °C) – 0,037 (40 °C) | ≥ 10.000 | −50 a +105 °C | 2 m | armacell-AF-range-iran.pdf p2–3 | A |
| C1/Armaflex BR | ≤ 0,034 | ≥ 7.000 | −50 a +110 °C | — | AECweb | B |
| Elastomérico SINAPI 39741 (3/8", **e = 19 mm**) e 39738 (1/4", e = 9 mm) | 0,036 | ≥ 10.000 | — | — | SINAPI 97328 (07/2026); orcamentor 39738 | B |
| Polietileno expandido SINAPI 39707 (e = 10 mm) | — | ≈ 3.500 | — | 2 m | orcamentor 39707 | B |
| Espuma de PE especificada pela Daikin split R-32 | 0,041–0,052 | — | o tubo de gás chega a **110 °C** no aquecimento | — | daikin R-32 split p13; BR p9 | A |
| Daikin VRV | PE que resista a 70 °C (líquido) e **120 °C (gás)** | — | — | — | daikin VRV 5 p33 | A |
| Aeroflex EP (EPDM) | — | — | −57 a 125 °C | 2 m (9 e 13 mm) | aeroflex.co.th (trecho de catálogo) | B |
| Epex, K-Flex | não lidos | | | | | lacuna |

**Elastomérico × polietileno (síntese).** Os manuais não proíbem o PE: a Daikin especifica PE. O problema é o PE comum de mercado, que tem três desvantagens:
- barreira a vapor pior (μ ≈ 3.500 contra ≥ 7.000–10.000 do elastomérico), o que deixa a umidade migrar ao longo dos anos (B);
- temperatura de serviço não declarada, contra a exigência de 110–120 °C no gás em bomba de calor (C, sem ficha de PE nacional lida);
- λ maior, o que pede espessura maior para o mesmo efeito (A).

Em área externa, o elastomérico precisa de proteção UV: tinta tipo Armafinish em duas demãos (ficha Armacell p2, A), fita de PVC ou capa de alumínio. O memorial SES-SP pede alumínio liso de 0,7 mm nos trechos externos (B).

### 3.2 Espessura mínima

| Fonte | Exigência | Conf. |
|---|---|---|
| Daikin split R-32 (BR e EUA) | **≥ 10 mm**, líquido e gás separados | A |
| Daikin VRV IV / VRV 5 | **≤ 30 °C e 75–80% UR → 15 mm; > 30 °C e ≥ 80% UR → 20 mm** | A |
| Midea V6R | Ø6,35–28,6: 15 mm (UR < 80%) / 20 mm (UR ≥ 80%); Ø31,8–54: 20 / 25 mm | A |
| LG Multi V 5 | líquido ≥ 1/2" (12,7 mm); gás 3/8"–7/8" ≥ 1/2" (ambiente condicionado) / ≥ 3/4" (demais); gás ≥ 1" de Ø: 3/4" / 1"; ponto de orvalho > 22,8 °C: +3/8" adicional | A |
| Mercado e cadernos públicos | 9 mm (DER-ES 10/2025; SES-SP "mínima 9 mm") | B |
| SINAPI 09/2026, grupo "Instalações de ar condicionado em cobre" | Isolamento embutido na composição da linha: **1/4" com 9 mm (97327); 3/8", 1/2" e 5/8" com 19 mm (97328–97330); 3/4" com 32 mm (106034)**. Ao usar o preço SINAPI, a espessura já vem fixada: conferir contra o projeto (levantado pela Missão D em D-precos.md, e conferido por mim só na 97328) | A/B |
| INI-C (Portaria Inmetro 309/2022), Tabela 7.13: só se aplica quando houver etiquetagem de eficiência da edificação (ENCE) | Expansão direta, fluido entre 0 e 16 °C, λ de 0,032 a 0,040 W/(m·K): **9 mm para d ≤ 10 mm; 13 mm para 10 < d ≤ 30 mm; 19 mm para d > 30 mm**. Em cobre: 1/4" e 3/8" com 9 mm; 1/2" a 1.1/8" com 13 mm; 1.3/8" ou mais com 19 mm (a correspondência pressupõe d = Ø externo do tubo, C) | A (via Missão A) |
| NBR 16401-1:2024 / NBR 16655-1:2018 | **Item e valor não confirmados** (texto não lido) | lacuna |

Cálculo de condensação próprio (C): fluido a 5 °C, λ = 0,036, h = 9 W/m²K (ar em movimento) ou 6 (ar parado, entre parênteses). Espessura em mm para a superfície ficar acima do ponto de orvalho:

| Ar | 1/4" | 3/8" | 1/2" | 5/8" | 3/4" |
|---|---|---|---|---|---|
| 30 °C / 75% | 9,0 (12,3) | 9,9 (13,5) | 10,5 (14,4) | 11,0 (15,1) | 11,4 (15,7) |
| 30 °C / 80% | 11,4 (15,6) | 12,5 (17,1) | 13,3 (18,2) | 14,0 (19,2) | 14,5 (19,9) |
| 30 °C / 85% | 15,0 (20,5) | 16,5 (22,5) | 17,6 (24,1) | 18,5 (25,3) | 19,2 (26,4) |

Leitura (C): o cálculo reproduz a regra Daikin de 15/20 mm. A INI-C (9/13/19 mm por Ø) é o único piso normativo confirmado, e só onde há ENCE; ela fica entre os 9 mm de mercado e os 15/20 mm da Daikin para VRF. **9 mm só fecha a conta com ar ≤ 30 °C / 75% e ventilado.** Forro, shaft fechado e varanda técnica úmida, sobretudo no litoral catarinense (Florianópolis, São José, Palhoça), pedem 13–19 mm. Os dados climáticos de projeto ficam com o dossiê de normas.

### 3.3 Ø interno do tubo isolante por Ø do cobre

| Cobre | Daikin, ID do isolante (A) | Armacell AF, faixa de ID (A; correspondência C) |
|---|---|---|
| 1/4" | 8–10 mm | 7,0–8,5 (código …006) |
| 3/8" | 12–14 (VRV) / 12–15 (BR) | 11,0–12,5 (…010) |
| 1/2" | 14–16 | 13,0–14,5 (…012) |
| 5/8" | 16–20 | 16,0–17,5 (…015) |
| 3/4" | 20–24 | 19,0–20,5 (…018), justo; preferir …022 |
| 7/8" | — | 23,0–24,5 (…022) |
| 1.1/8" | — | 29,0–30,5 (…028) |

No varejo, o tubo é vendido como "Ø do cobre × espessura" (ex.: "3/8" × 9 mm"), em **barra de 2 m**.

### 3.4 Regras de montagem

- **Isolar líquido e gás separadamente** (Daikin, Gree, Midea, LG; a LG proíbe isolar juntos, p103, A). O detalhe típico de prancha que envolve líquido, gás, dreno e conduíte numa só fita é aceitável **só se** cada tubo tiver o seu próprio isolante (SES-SP DT-02 "Detalhe de isolamento tub. frigorífica", B).
- Isolar só depois do teste de estanqueidade (Daikin VRV p96; SES-SP, A/B).
- Isolar 100% das conexões e dos kits de derivação e vedar as pontas (Daikin VRV 5 p33, A).
- Não esmagar o isolante nos suportes: usar berço ou calço (DER-ES; Midea V6R p145, A/B).

Fontes: manuais citados; orcamentor.com/insumo/39738, /39707; der-es-1610-climatizacao.pdf; sessp-md-ac-polo-ostomia.pdf; script do cálculo em `$MVC_BIBLIOTECA/hvac/scripts-c4/cond.py`.

## 4. Dreno de condensado

| Tema | Regra / dado | Fonte | Conf. |
|---|---|---|---|
| Material usual | PVC soldável água fria (NBR 5648), DE 20, 25 e 32 mm, com joelhos de 90° e 45°, luvas e tês. As composições valem para hi-wall, piso-teto, cassete, dutado e splitão. **Coeficiente do tubo de 1,0549 m por m** (≈ 5,5% de perda) | sinapi-CT-drenagem-ar-condicionado.pdf p5–7 | A |
| Ø mínimo, hi-wall | Midea: ≥ 19,05 mm (3/4"); Daikin: mangueira de 16 mm de Ø interno; detalhe SES-SP: PVC Ø3/4" | midea-alleasypro p6; daikin BR p8; sessp-polo-ostomia-dt-ac-r01 | A/B |
| Ø, cassete | LG: VP-25 (Ø ext. 32 mm); Carrier: 32 mm interno / 37–39 mm externo; Daikin SkyAir: 25 interno / 32 externo | manuais | A |
| Declividade | LG **1% a 2%** (1/100 a 1/50), sem trechos subindo; Carrier/Midea cassete ≈ 2° (≈ 3,5%); a NBR 8160 recomenda, por analogia com esgoto, 2% para DN ≤ 75 | lg-BR-cassete p23; carrier p20; nbr8160 4.2.3.2 | A |
| Fixação | Suporte a cada 1,0–1,5 m; ≤ 300 mm entre a unidade e o 1º suporte | lg-BR-cassete p23; carrier p20 | A |
| Sifão, hi-wall | **Daikin: "Nenhum sifão é permitido" na mangueira.** Midea All Easy: o mesmo manual diz "sifão logo após a saída" (p6) e "não faça sifão diretamente após a saída" (p12), contradizendo-se | daikin BR p8; midea-alleasypro p6, p12 | A |
| Sifão, descarga em esgoto | Fecho hídrico ≥ 50 mm (Carrier cassete; NBR 8160 5.1.1.1 a para desconectores) | carrier p20; nbr8160 p15 | A |
| Sifão, dutado (bandeja em pressão negativa) | Sifão obrigatório para vencer a sucção do ventilador: prática ASHRAE e fabricantes. **Nenhum manual de dutado lido confirma a altura** | — | C / lacuna |
| Bomba de dreno (cassete) | Recalque de até 700 mm (LG) ou 750 mm do teto (Carrier); tubo de elevação a ≤ 300 mm da unidade; depois do ponto alto, só descida | lg-BR-cassete p23–24; carrier p20 | A |
| Mini bomba (hi-wall) | Elgin cita "mini bomba de remoção de condensados"; Aspen e Sauermann não lidas | elgin p12 | A / lacuna |
| Vários equipamentos no mesmo tubo | A saída mais distante deve ficar mais alta; a Carrier **recomenda drenos individuais** | carrier p21 | A |
| Isolamento do dreno | Elgin: isolar toda a extensão embutida. LG: espuma de PE > 8 mm (p23) × "5 mm ou mais" (p24), contradição interna | elgin p12; lg-BR-cassete | A |
| Destino | A NBR 8160:1999 **não trata de condensado** (nenhuma ocorrência de "condens" no texto) e exige que o esgoto seja **separador absoluto** do pluvial (4.1.3.1). Na prática, o condensado vai para a rede pluvial, a ralo com sifão ou para a prumada própria de dreno | nbr8160-1999-copia.pdf p4; specs SES-SP | A/B |
| Vigências | NBR 8160:1999 (confirmada em 05/2022) e NBR 10844:1989 (confirmada em 11/2023), ambas vigentes segundo revendedores | target.com.br; normas.com.br | B |
| Prumada coletiva | 40–50 mm em projeto público; **critério normativo de dimensionamento não encontrado** | goias.gov.br (projeto GO-SSP) | B / lacuna |
| Vazão de condensado | Ordem de 0,4–2 L/h por TR em operação típica; o teto teórico é ≈ 5 L/h por TR (toda a carga latente). O Ø é ditado por manutenção e entupimento, não por vazão | repository.iit.edu; repositórios acadêmicos BR; cálculo próprio | B/C |

Fontes: https://www.caixa.gov.br/Downloads/sinapi-cadernos-tecnicos/ (CT Drenagem de AC); manuais citados; nbr8160-1999-copia.pdf (cópia não oficial, masterhousesolucoes.com.br).

---

## 5. Elétrica do split e do VRF

### 5.1 Split: de que lado entra a alimentação e como é a interligação

| Fabricante / linha | Alimentação entra por | Interligação evap.–cond. | Proteção indicada | Fonte | Conf. |
|---|---|---|---|---|---|
| Daikin EcoSwing R-32 (BR) | **Condensadora** ("não conecte o cabo de alimentação na unidade interna"); 3 × 2,0 mm² ou mais | 4 vias (1-2-3 + terra), ≥ 1,5 mm², 60245 IEC 57 | Disjuntor de 15 A (9–18k) ou 20 A (24k) **+ DR** | daikin BR p8; folhetos | A |
| Samsung Digital Inverter (BR) | Condensadora, 3G × 2,5 mm² | 4G × 2,5 mm² (9/12k) ou 3 × 1,5 mm² + comunicação 2 × 1,0 mm² (18/24k); alimentação + comunicação ≤ 30 m | 16–25 A | samsung DIU p1–2 | A (atribuição de coluna B) |
| LG comercial single split (BR) | Condensadora (cabo especificado no data book da externa): 3C × 2,5 mm² (18–36k) e 3C × 6,0 mm² (48–60k) | 4 × 0,75 mm² H07RN-F (força + comunicação) | MFA de 15/25/40 A; **DR ("ELCB") exigido**; cabo pela MCA (13,4 / 22,4–23,2 / 34,3 A) | lg-BR-PDB externas p6–29; internas p7 | A |
| Midea / Springer / Carrier (BR) | **Condensadora** | Cassete inverter: comunicação A/B, PP > 0,5 mm², par trançado, blindado se correr junto à força | Circuito independente; disjuntor de fácil acesso; fiação ≥ 1,25 × a corrente de plena carga; "ver NBR 5410" | midea-airstill p27, 37; carrier p38; 33k item 8.3 | A |
| Elgin HJFC/HJQC R-32 (BR) | **Unidade INTERNA** ("instale o disjuntor próximo à unidade interna"); PP 3 × 1,5 mm² (9–12k), 3 × 2,5 (18–24k), 3 × 4,0 (30k) até 10 m | PP 4 × 1,5 mm² | Disjuntor de 10 A (9–12k F), 16 A (12k QF a 24k) ou 25 A (30k) | elgin p17, p28 | A |
| Gree hi-wall R-32 (BR) | **Lado não confirmado** | 4 × 1,5 mm², 1 kV | "Verificar NBR 5410"; G-Classic 2026: 1,5 mm² (9–18k) e 2,5 mm² (24–30k) | gree-gtop p33, p38; gree-gclassic p52–55 | A |
| Gree cassete / piso-teto (BR) | — | Piso-teto U-Match 36k: alimentação 3 × 4,0 mm²; interligação 3 × 1,0 mm²; controle 24 V 2 × 0,75 mm² | Disjuntor de 20 A (18–30k), 25 A (36–42k) ou 40 A (48–60k) | gree cassete p11, p24; piso-teto p32–33 | A |

Consequência para infraestrutura seca e levantamento: **o ponto de força fica na condensadora na maioria das marcas, mas não na Elgin.** Se a marca não está definida na fase de infra seca, prever eletroduto seco entre os dois pontos e indicar no memorial de qual lado é o ponto de força (C).

### 5.2 Requisitos normativos e práticos

- **Circuito independente:** NBR 5410:2004, item 9.5.3.1: "Todo ponto de utilização previsto para alimentar, de modo exclusivo ou virtualmente dedicado, equipamento com corrente nominal superior a 10 A deve constituir um circuito independente." O texto foi transcrito por fonte secundária (O Setor Elétrico; material IFSC), não lido na norma (B). Todos os manuais lidos pedem circuito exclusivo mesmo abaixo de 10 A (A).
- **NBR 5410 em revisão:** segundo O Setor Elétrico, a 1ª consulta nacional foi de 2023 a 2024, uma 2ª consulta é dada como inevitável e a publicação era esperada para o fim de 2026. **Edição vigente em 20/10/2026: 2004, salvo publicação não detectada** (B; conferir no catálogo ABNT).
- **Curva do disjuntor:** curva C é a prática de mercado para cargas com partida de compressor (B, prova discursiva TRT8/2022). Os manuais lidos não especificam curva, exceto a Gree G-Prime ("curva C — verificar NBR 5410", p29, A).
- **Dimensionamento pela placa:** cabo pela **MCA** (corrente mínima do circuito) e disjuntor **≤ MFA/MOP**, conforme os data books LG (A). Se o projeto elétrico não traz MCA/MOP por modelo, isso é **não conformidade de projeto a apontar** (C).
- **DR:** exigido por Daikin e LG no próprio manual (A). Quando a NBR 5410 o exige por local (área externa, molhada), ver o dossiê de normas.
- **Seccionamento junto à condensadora:** não encontrei exigência normativa explícita nesta pesquisa [SEM FONTE para a obrigatoriedade]. A Midea pede "disjuntor de fácil acesso" (A). Em condensadora de cobertura ou laje técnica, longe do quadro, a chave ou o disjuntor local de manutenção é boa prática (C).
- **Aterramento:** condutor de proteção em todos os circuitos; terra na interligação (Daikin "1-2-3 + terra", Gree e Elgin "4 vias", A).
- **SINAPI 06/2026:** a composição de instalação do aparelho **não inclui o ponto elétrico** ("ponto elétrico de circuito específico… deve ser considerado à parte") e lista 10 terminais de compressão de 2,5 mm² por aparelho (p11–12, A).

### 5.3 VRF

| Item | Daikin VRV IV / VRV 5 | LG Multi V 5 | Samsung DVM S | Midea V6R |
|---|---|---|---|---|
| Condensadora | trifásica, cabo próprio por módulo; VRV 5: 380–415 V 3N~, 5 condutores, 2,5 mm² (8–10 HP) a 10 mm² (20 HP); multi-módulo: ΣMCA × 1,1 → fusível imediatamente acima | trifásica | separada da interna | trifásica; separada da interna |
| Evaporadoras | 230 V, alimentação própria | monofásica | monofásica | **todas as internas e caixas MS do sistema no mesmo circuito, sob a mesma proteção e a mesma chave** (não usar disjuntor individual por evaporadora) |
| Comunicação | F1/F2, 2 fios de 0,75–1,25 mm², com capa, sem polaridade, ≤ 1.000 m; VRV 5: **blindado obrigatório entre externa e BS** | 18 AWG (≈ 0,82 mm²), 2 condutores, trançado, **blindado**, blindagem aterrada só na externa principal | F1/F2, 2 vias de 0,75–1,25 mm², um par por linha (não usar multipar), ≤ 1.000 m, até 64 internas | P-Q-E, 3 vias **blindado** ≥ 0,75 mm², ≤ 1.200 m; afastamento força–comunicação ≥ 300 mm (< 10 A) ou ≥ 500 mm (10–50 A); **não pode dividir eletroduto** |
| Fonte | daikin-RXYTQ p7, p16–17; VRV 5 p39–40 | lg-MultiV5 p9–18, p116 | samsung-DVMS p20, p97 | midea-V6R p162–164 |

Todos os manuais VRF lidos são de mercado europeu ou norte-americano (50 Hz ou 208–230 V). **Tensão e frequência dos modelos brasileiros (220 V 3~ ou 380 V 3~, 60 Hz) e as respectivas MCA precisam ser tiradas do data book BR do modelo** (lacuna). O controle com fio por ambiente, quando houver, usa cabo próprio do fabricante (bitola não levantada).

Fontes: manuais citados; https://www.osetoreletrico.com.br/?p=509 (NBR 5410, 9.5.3.1); https://www.osetoreletrico.com.br/?p=165324 (revisão da NBR 5410); https://cdn.cebraspe.org.br/concursos/TRT8_22/arquivos/TRT8_22_PADRO_DE_RESPOSTA_DEFINITIVO_CARGO_8.PDF (curva C).

---

## 6. Infraestrutura "seca" de espera (residencial)

### 6.1 Escopo típico entregue pela construtora

| Componente | Especificação de referência | Conf. |
|---|---|---|
| Par de cobre embutido, isolado (líquido + sucção), com pontas tampadas | Flexível recozido; **parede de 1,0 mm em 5/8" e 3/4"** (seção 2.2); Ø de sucção pelo maior da faixa de BTU prevista para o ambiente | A (regra) / C (critério) |
| Isolamento | Elastomérico, 13–19 mm em forro ou shaft no litoral; 9 mm só em ambiente ventilado (seção 3.2) | A/C |
| Dreno embutido | PVC soldável 20/25/32 mm (SINAPI 89865, 104315, 104316), caimento ≥ 1%, ligado à prumada de dreno ou à rede pluvial | A |
| Caixa de espera / passagem (na parede, atrás da evaporadora) | SINAPI insumo 44830, caixa plástica **29 × 14 × 6 cm** com saída roscada de dreno; composição 104325: 0,49 h de encanador + 0,49 h de ajudante, sem perdas, sem cobre | A |
| Marcas no varejo | Polar (CPP 10; "POP MAX 2 em 1"), Joinsul, caixa tipo "T" de 7.000–18.000 BTU com rosca de dreno de 3/4". Fichas técnicas **não obtidas** | C |
| Luva de passagem na parede externa | PVC Ø 75 mm, com a ponta externa 5–10 mm mais baixa (Springer 33k p13); furo de 65 mm (Samsung p1) | A |
| Ponto de força + eletroduto seco da interligação | Do lado indicado pela marca (seção 5.1) | A/C |
| Base ou suporte da condensadora | Na varanda técnica: laje ou base; em fachada: mão-francesa (seção 7) | A |

O SINAPI 06/2026 estrutura o serviço do mesmo jeito: a composição do aparelho parte de "tubos de cobre **anteriormente instalados**", flangeia as pontas e conecta. Ou seja, a infra (tubo, dreno, isolamento, fixação, rasgos, furos, testes, gás e ponto elétrico) é orçada em composições separadas (p11–12, A).

### 6.2 Regras de fabricante que condicionam a infra embutida

1. **R-32: flare reaproveitável e conector mecânico acessíveis** (Daikin, LG; A). A emenda flare fica dentro da caixa de espera com tampa, nunca sob reboco. No trecho embutido só cabe junta brasada (C, decorrente da regra).
2. Tubo novo, limpo, seco e tampado; não reutilizar tubo de instalação anterior (Daikin, A).
3. A frase do manual Daikin R-32 "pipe work… not installed in an unventilated space" (p13, A) **não tem interpretação confirmada** para shaft fechado ou parede. Remeter à IEC 60335-2-40 e à NBR 16655 no dossiê de normas.
4. Comprimento e desnível precisam caber no **pior** equipamento da faixa. Exemplo: Fujitsu Essencial com 5 m de desnível e Samsung 9–12k com 7 m (seção 1). Uma infra seca com 12 m de linha e 9 m de desnível limita a escolha do comprador; isso deve constar do manual do proprietário (C).

### 6.3 Teste e selagem com N2

Não encontrei procedimento publicado por construtora ou fabricante específico para infra seca (lacuna). A NBR 16655-2:2018 (seção 2.6) dá o procedimento de estanqueidade das linhas entre unidades: 300 kPa/5 min → 1.500 kPa/5 min → pressão de saturação por 24 h (B). Se ela se aplica à linha sem equipamento (infra seca) não foi confirmado, mas é a referência natural. Proposta de procedimento (C, síntese alinhada à NBR 16655-2):
1. Brasar com N2 passante.
2. Pressurizar com N2 seco em etapas, como na NBR 16655-2: 300 kPa por 5 min, depois 1.500 kPa por 5 min, depois a pressão de teste final. Para esta, adotar a pressão de saturação do fluido conforme a norma ou a do fabricante; como referência de mercado, 200–550 psig (≈ 1,4–3,8 MPa), entre o teste de split da Elgin (200 psi) e o teto da Midea (550 psig). Manter **24 h**, registrando pressão e temperatura, com correção de ~0,01 MPa/°C (Midea V6R).
3. Despressurizar até uma pressão de "selo" de 0,2–0,5 MPa. Esse é o valor que a Midea indica para tubo guardado por muito tempo (V6R p143, A).
4. Fechar as pontas com tampão brasado ou porca cega com válvula Schrader e etiquetar data e pressão.
5. Na entrega e na instalação do equipamento, pressão residual > 0 comprova linha íntegra. Depois, refazer o teste do fabricante e o vácuo de 500 µm.

Na planilha, isso equivale a 1 composição de teste N2 por linha (SINAPI 107238: 0,5 cilindro de N2 de 1 m³ por ponto, A) mais a selagem (tampões e válvula), que não tem composição SINAPI.

### 6.4 Problemas recorrentes e como detectar em projeto ou vistoria (C, experiência de mercado)

| Problema | Onde aparece |
|---|---|
| Cobre 1/32" em 5/8" e 3/4" | memorial / NF |
| Isolamento de 9 mm ou PE comum em forro ou shaft úmido → gotejamento e mofo | memorial |
| Sucção e líquido no mesmo isolante | detalhe típico |
| Tubo amassado ou ovalizado na passagem por laje ou viga (o teste de N2 não detecta) | inspeção visual; vazão de N2 |
| Pontas abertas durante a obra → umidade e entulho; vácuo não fecha | vistoria |
| Dreno sem caimento, com "barriga" ou ligado ao esgoto sem fecho hídrico | corte e cotas |
| Caixa de espera em conflito com móvel, cortina ou viga; altura errada | layout de arquitetura × AC |
| Flare dentro da parede (viola a regra R-32) | detalhe da caixa |
| Falta de eletroduto da interligação ou ponto de força do lado errado | elétrico × AC |
| Ø da infra menor que o do equipamento instalado depois → adaptador e perda | memorial (faixa de BTU por ambiente) |

Responsabilidade e documentação (memorial de incorporação, NBR 15575, manual do proprietário): **não pesquisado** (lacuna).

Fontes: sinapi-CT-drenagem p37 (104325/44830); sinapi-CT-instalacoes p11–12; manuais citados; webarcondicionado.com.br/voce-conhece-as-caixas-de-passagem-para-ar-condicionado-split (C).

## 7. Suportação

### 7.1 Condensadora

| Item | Dado | Fonte | Conf. |
|---|---|---|---|
| Mão-francesa (SINAPI 06/2026) | **2 un de "suporte mão-francesa em aço, abas iguais 40 cm, capacidade mínima 70 kg"** (insumo 37591) + 6 chumbadores de 1/4" × 40 mm + 4 parafusos de 5/16" × 3/4" com porca. Usado em hi-wall de 9k a 36k, cassete de 18–36k, dutado de 18–36k e piso-teto de 18–60k. Piso-teto de 30k e 80k: **par de 60 cm** (insumo 44414). Cassete de 48–60k e splitão: condensadora içada por guindaste, sem mão-francesa | sinapi-CT-instalacoes p11 ss. | A |
| Crítica ao SINAPI | Condensadora de 48–60k (60–100 kg, a confirmar por modelo) em par de 40 cm × 70 kg é subdimensionamento evidente. Para > 30k, verificar o peso na ficha do equipamento e prever base de piso ou suporte reforçado | — | C |
| Mercado | 400 mm para 7–12k; 500 mm para 18–30k; anúncios de 500 mm "até 65 kg" | webarcondicionado.com.br; varejo | C |
| Coxim / calço | Gree: coxim de borracha obrigatório no piso; Midea: base firme com calços de borracha | gree-gtop p21; midea-airstill p11 | A |
| Base de piso (varanda técnica) | Daikin VRV 5: base com altura mínima definida no manual; não usar suportes que apoiem só os cantos (página não conferida; trecho em daikin-VRV5-REYA-IM-PT.txt, linhas ≈2068 e ≈2147) | daikin-VRV5 | A |

Afastamentos mínimos da condensadora (split), em mm:

| Fabricante / modelo | Traseira (entrada de ar) | Laterais | Frente (descarga) | Acima | Fonte | Conf. |
|---|---|---|---|---|---|---|
| Daikin EcoSwing R-32 (BR) | > 100 | > 50 | > 350 | 300 (trabalho) | daikin BR p3–4 | A |
| Samsung R-32 (UE) | 300 | — | 600 | — | samsung AXKA p10 | A |
| LG hi-wall / multi (BR) | 300 | 300 (esq.) / 600 (dir.) | ≥ 700 | — | lg-BR-IM-hiwall p1 | A |
| Gree G-Top (descarga horizontal) | 300 | 300 / 500 | **2.000** | 500 | gree-gtop p21 | A |
| Elgin HJFC (BR) | figura: 600 / 300 / 100 / 300 | | **2.000** | — | elgin p10 | A/B (lado de cada cota pela figura) |
| Midea Airstill 12k | figura: 300 / 600 / 600 | | **2.000** | — | midea-airstill p11 | A/B |

Evaporadora hi-wall, folgas e altura de instalação:

| Fabricante | Teto | Laterais | Altura | Fonte | Conf. |
|---|---|---|---|---|---|
| Daikin EcoSwing (BR) | ≥ 30 mm | ≥ 50 mm | "recomendada" ≥ 1,8 m | daikin BR p3–4 | A |
| Samsung R-32 (UE) | — | — | ≥ 1,8 m (requisito de área mínima para R-32) | samsung IT p7 | A |
| Gree G-Top (BR) | 15 cm | 15 cm | **≥ 250 cm do piso**; 300 cm livres à frente | gree-gtop p21 | A |
| Elgin (BR) | 150 mm | 150 mm | **2.300 a 2.700 mm do piso** | elgin p10 | A |
| Midea Airstill (BR) | — | — | **2,3 m ou mais** | midea-airstill p13 | A |

Para o levantamento, adotar o topo da evaporadora hi-wall a ≈ 2,30–2,50 m do piso acabado, salvo cota em projeto (C, faixa dos manuais Midea, Elgin e Gree). Em pé-direito de 2,50–2,60 m com forro de sanca, a folga de teto de 15 cm (Gree/Elgin) costuma conflitar com a sanca: verificar.

### 7.2 Tubulação frigorígena e dreno

| Fonte | Espaçamento máximo dos suportes | Conf. |
|---|---|---|
| Midea V6R (pelo Ø do gás) | Ø < 20 mm: 1,0 m horizontal / 1,5 m vertical · Ø 20–40 mm: 1,5 / 2,0 m · Ø > 40 mm: 2,0 / 2,5 m; calço isolante entre tubo e suporte | A (midea-V6R p145) |
| Especificação SES-SP (memorial "Polo Ostomia") | 1/4"–5/8": 1,20 m · 5/8"–3/4": 1,80 m · 3/4"–1": 2,50 m · 1"–1.1/4": 2,70 m · > 1.1/4": 3,00 m; braçadeira "U" com manta de borracha ou feltro; luva de ponto fixo em vertical longa; em outro trecho o mesmo memorial diz "a cada 1,50 m" | B (sessp-md-ac-polo-ostomia p.≈9–10) |
| SINAPI 103292 (desativada em 06/2026) | Fixação com abraçadeira plástica de 390 mm em laje: 1 composição de fixação por metro de tubo | A |
| Dreno | 1,0–1,5 m (LG, Carrier) | A |

Regra de levantamento (C): adotar 1 suporte a cada 1,0 m para Ø ≤ 5/8" e a cada 1,5 m para 3/4"–1.1/8" na horizontal. Isso é o mais conservador entre Midea e SES-SP. Somar 1 suporte junto a cada derivador ou header (LG) e a cada mudança de direção.

### 7.3 Prumadas, eletrocalha e furação

- **Prumada de VRF** em leito ou eletrocalha perfurada no shaft: a prática é usar o leito como apoio, com abraçadeira por tubo isolado. Não achei espaçamento normativo nem de fabricante específico para leito [SEM FONTE]. Ponto fixo na base e guias ao longo da prumada para permitir a dilatação; o memorial SES-SP pede "luva-ponto-fixo" em verticais longas (B).
- **Sifão de retorno de óleo na sucção ascendente:** Midea split a cada 3 m de subida quando a condensadora está acima (A); Gree cassete a cada 6 m para desnível > 10 m (A); Midea V6R a cada 10 m no gás com a externa acima e > 50 m (A); SES-SP a partir de 2,5 m e depois a cada 8 m (B). Cada sifão é uma peça (curvas) a levantar.
- **Furo em viga:** a NBR 6118 permite dispensar a verificação de furos na direção da largura sob condições geométricas. Fontes secundárias citam diâmetro ≤ 12 cm e ≤ h/3, distância ≥ 2h entre furos e distância mínima às faces (B; **item e redação não confirmados**, edição vigente da NBR 6118 a confirmar). Furo não previsto na forma exige aval do projetista estrutural. Para levantamento, cada passagem por viga ou laje é um item (camisa ou furo com serra-copo + selagem), e a selagem corta-fogo entre pavimentos fica com o dossiê de normas.

### 7.4 Dutos (resumo; detalhes na seção 10.6)

| Fonte | Espaçamento | Conf. |
|---|---|---|
| SINAPI CT Dutos | Suporte **a cada 1 m** em perfilado de 35 cm (#26) ou de 55 cm (#24 e #22); a versão antiga da composição de suporte #22 (96561) usava perfilado 38 × 76 mm | A |
| SES-SP DT-02 / Polo Ostomia | Lado maior até 105 cm: ferro chato 1" × 1/8" a cada 3,0 m · 106–150: cantoneira 1.1/2" × 1.1/2" × 1/8", 3,0 m · 151–210: 2" × 2" × 1/8", 2,5 m · 211–240: 2" × 2" × 3/16", 2,5 m · > 241: 2" × 2" × 1/4", 2,5 m; vergalhão roscado de 3/8". O memorial do mesmo órgão diz "máximo 1,50 m" | B |
| DER-ES 1610 | "geralmente 2,0 a 2,5 m" | B |

Divergência de 1,0 a 3,0 m: vale o projeto. Se omisso, adotar SINAPI (1 m) para orçar e apontar a omissão.

Fontes: sinapi-CT-instalacoes-ar-condicionado.pdf; sinapi-CT-dutos-ar-condicionado.pdf; https://saude.sp.gov.br/resources/ses/perfil/cidadao/licitacoes-cga/md_ac_polo_ostomia.pdf ; https://saude.sp.gov.br/resources/ses/perfil/cidadao/licitacoes-cga/polo_ostomia_dt_ac_r01.pdf ; manuais citados.

---

## 8. VRF: dimensionamento da rede e regras de levantamento

Tabelas completas por fabricante, com páginas, estão em `C-parts/vrf.md`. Aqui ficam o resumo comparativo e as regras. Todos os manuais VRF lidos são de mercado UE/EUA/ME; **nenhum manual VRF brasileiro foi obtido**.

### 8.1 Taxa de combinação (Σ capacidade interna nominal ÷ capacidade externa)

| Sistema | Faixa | Fonte | Conf. |
|---|---|---|---|
| Daikin VRV IV | 50–130% | daikin-RXYTQ p13 | A |
| LG Multi V 5 | 50–130% | lg-MultiV5 p9–18 | A |
| Samsung DVM S | 50–130% (> 130% possível com condições) | samsung-DVMS p11–16 | A |
| Midea V6R | 50–200% (1 módulo), 50–150% (2), 50–130% (3); com AHU ≤ 100% | midea-V6R p15 | A |
| Gree GMV6 | 50–135%; ar novo ≤ 30% | gree-GMV6 p10, p16 | A |

### 8.2 Limites de comprimento e desnível

| Limite | Daikin VRV IV (US) | LG Multi V 5 | Samsung DVM S | Midea V6R | Gree GMV6 |
|---|---|---|---|---|---|
| Total (soma de todos os trechos) | 1.000 m | 1.000 m eq. | 1.000 m | 1.000 m (trechos internos × 2) | 1.000 m |
| Externa → evaporadora mais distante, real / eq. | 165 / 190 m | 200 / 225 m | 200 / 220 m | 175 / 200 m | 200 m |
| 1º derivador → mais distante | 40 m (até 90 m com condições) | 40 m (90) | **45 m** (90) | 40 m (90) | — |
| Desnível externa–evaporadora | **50 m (40 com a externa abaixo)**; 90 m com ajuste de campo e taxa de combinação mínima | 110 m | 110 m | 110 m | 110 m |
| Desnível entre evaporadoras | 30 m | 40 m (15 m na mesma HRU) | 40 m (o manual também diz 50) | 30 m | 40 m |
| Comprimento equivalente de acessório | refnet 0,5 m; header 1,0 m | Y 0,5 m; header 1 m; HRU 2,5 m | Y 0,5 m; header 1 m; MCU 1 m | derivador 0,5 m; MS 1 m | — |
| Externa ↔ kit de multi-externa | ≤ 10 m real / 13 m eq. | — | ≤ 10 m / 13 m | ≤ 10 m | — |

**Condição para passar de 40 m (45 m na Samsung) após o 1º derivador** (Daikin, LG, Samsung, Midea; A):
- aumentar 1 bitola nos trechos entre o 1º e o último derivador;
- **contar esses trechos em dobro** na verificação do total;
- cada evaporadora a ≤ 40 m do derivador mais próximo;
- diferença entre a evaporadora mais distante e a mais próxima ≤ 40 m.

**Comprimento equivalente ≥ 90 m:** aumentar o principal. Daikin: gás + líquido; LG: líquido + vapor, e só líquido quando o desnível passa de 50 m; Samsung HR e Midea: só líquido (A).

### 8.3 Ø por trecho: lógica comum e diferenças

1. **Principal** (externa → 1º derivador): pela capacidade da **externa** (HP, TR ou kW), não pela soma das internas.
2. **Entre derivadores:** pela **soma das capacidades nominais a jusante**, cada fabricante na sua unidade: índice Daikin, Btu/h LG, kW Samsung, ×100 W Midea, kBtu/h Lennox/Midea V8. Trava: nunca maior que o principal.
3. **Ramal final:** igual à conexão da evaporadora. Daikin VRV 5 R-32 usa ramais **menores** que o VRV IV: 20–50 → 12,7/6,4 no VRV IV contra 10–32 → 9,5/6,4 e 40–80 → 12,7/6,4 no VRV 5 (A).

Exemplo de tabela por capacidade a jusante (Samsung DVM S, ramal ≤ 45 m; Ø líquido / gás em mm; p107, A): ≤ 15 kW 9,52/15,88 · 15,1–22,4 kW 9,52/19,05 · 22,5–28,1 kW 9,52/22,22 · 28,2–40 kW 12,70/28,58 · 45,1–63,3 kW 15,88/28,58 · 70,4–98,4 kW 19,05/34,92. As demais tabelas (Daikin, LG, Midea, Lennox V8) estão em `C-parts/vrf.md`, §2–7.

### 8.4 Derivadores (1 kit por bifurcação; o kit traz Y de líquido + Y de gás, e mais um Y de gás de alta em recuperação de calor)

| Fabricante | 1º derivador (pela externa) | Demais (capacidade a jusante) | Header | Fonte |
|---|---|---|---|---|
| Daikin VRV IV | 8–10 HP KHRQ22M29T9 · 12–22 HP M64T · 24–48 HP M75T | < 200 M20T · 200–290 M29T9 · 290–640 M64T · ≥ 640 M75T | M29H / M64H / M75H, máx. 8 ramais | daikin-RXYTQ p6 (A) |
| Daikin VRV 5 R-32 | KHRQ23M29T9 / M64T / M75T | KHRQ23M20T…M75T | KHRQ23M29H / M64H / M75H | daikin-VRV5 p28 (A) |
| LG Multi V 5 | ARBLN01621 / 03321 / 07121 / 14521 / 23220; externas ARCNN21/31 | seleção pelo software LATS (faixa por código não está no manual) | ARBL054/104 (4 ramais), 057/107 (7), 1010/2010 (10) | lg-MultiV5 p61–65 (A; faixas: lacuna) |
| Samsung DVM S | ≤ 40 kW MXJ-YA2512M … > 135,2 kW MXJ-YA4422M | ≤ 15 kW YA1509M · 15,1–40 YA2512M · 40,1–45 YA2812M · 45,1–70,3 YA2815M · 70,4–98,4 YA3419M · 98,5–135,2 YA4119M | HA2512M (4) / HA3115M (8) / HA3819M (8) | samsung-DVMS p108–112 (A) |
| Midea V6R | FQZHN-02SB1 (8–10 HP) · 03SB1 (12–22) · 04SB1 (24–34) · 05SB1 (36–54) | < 168 (×100 W) 01SB1 · 168–330 02SB1 · 330–710 03SB1 · 710–1040 04SB1 · ≥ 1040 05SB1 | — | midea-V6R p133–136 (A) |
| Gree GMV6 | tabelas de Ø e derivadores **não obtidas** | | | lacuna |

Regras de montagem que viram itens ou restrições (A):
- não instalar Y depois de header;
- header nivelado e sem portas puladas (LG);
- distâncias mínimas: 0,5 m entre conexões e Y e 0,9 m entre a evaporadora e qualquer Y (LG);
- derivador na horizontal (Gree);
- redutores e tês são fornecimento de obra (Daikin p6).

### 8.5 Carga adicional de refrigerante

Fator por metro de **líquido** (kg/m); a convergência entre fabricantes é boa (±10%):

| Ø líquido | Daikin VRV IV | Daikin VRV 5 R-32 (×1,04) | LG MV5 | Samsung | Midea V6R (m eq.) | Gree GMV6 |
|---|---|---|---|---|---|---|
| 6,35 | 0,022 | 0,020 | 0,022 | 0,02 | 0,022 | 0,022 |
| 9,52 | 0,059 | 0,053 | 0,061 | 0,06 | 0,057 | 0,054 |
| 12,7 | 0,12 | 0,10 | 0,118 | 0,125 | 0,110 | 0,110 |
| 15,88 | 0,18 | 0,16 | 0,173 | 0,18 | 0,170 | 0,170 |
| 19,05 | 0,26 | 0,23 | 0,266 | 0,27 | 0,260 | 0,250 |
| 22,2 | 0,37 | — | 0,354 | 0,35 | 0,360 | 0,350 |

**Parcelas fixas que o levantamento costuma esquecer** (A):

| Fabricante | Parcela fixa |
|---|---|
| Daikin VRV IV | parâmetro A por HP × taxa de combinação: 0 a 2 kg |
| Daikin VRV 5 | 0,5 kg por externa se a taxa de combinação passar de 100%; B por externa, 0 a 4,3 kg; C por caixa BS, 0,7 a 1,7 kg |
| LG | por evaporadora (ex.: hi-wall 5–15k 0,53 lb ≈ 0,24 kg; cassete 3' × 3' 1,5 lb ≈ 0,68 kg) e por HRU (1,1–2,2 lb) |
| Samsung | por evaporadora: 0,25 a 1,18 kg; MCU 0,5 kg |
| Midea V6R | R1 por externa: 2 a 5,7 kg; R2 por caixa MS: 0,1 a 1,0 kg |
| Gree GMV6 | B por módulo × taxa de combinação × nº de evaporadoras: até 6 kg |

Tetos de carga: Daikin R-410A < 100 kg por sistema; VRV 5 R-32 < 63,8 kg, com limite por área do menor ambiente, e o R-32 pode exigir **sensores, alarme e ventilação**, itens que não aparecem na prancha de HVAC (daikin-VRV5 p21–24, p35, A).

### 8.6 Recuperação de calor (3 tubos)

Daikin BS, LG HRU, Samsung MCU, Midea MS: entre a externa e as caixas correm **3 tubos** (líquido, gás de sucção e gás de alta/descarga); das caixas às evaporadoras, 2 tubos (A). Exemplos de restrição:
- LG: até 8 evaporadoras por porta; acima de 60.000 Btu/h a evaporadora ocupa 2 portas; HRU → evaporadora ≤ 15 m;
- Midea: evaporadora > 16 kW em MS multi ocupa 2 portas;
- Samsung: MCU → evaporadora ≤ 45 m.

Cada caixa é um item, com alimentação elétrica, dreno (algumas) e carga fixa.

### 8.7 Espessura de parede, teste e vácuo (VRF)

Ver seção 2.2 (parede) e 2.6 (teste e vácuo). Destaque: **a Midea V6R exige parede mais grossa** (Ø22,2 com 1,2 mm; Ø28,6 com 1,3 mm) que Daikin (0,80/0,99) e LG (0,76). Isso pesa no kg de cobre e no preço (A).

Fontes: `C-parts/vrf.md` (URLs completas); principais: https://www.daikinmea.com/content/dam/document-library/installation-manuals/ac/vrv/rxytq-tyf/RXYTQ-TYF_4PEN388987-1C_Installation%20and%20operation%20manual_English.pdf ; https://www.daikin.eu/content/dam/document-library/installation-manuals/vrv/rema-a/REMA-A.REYA(8.10.12.14.16.18.20)A_Installation.Operation%20manual_4PPT684060-1D_Portuguese.pdf ; https://media.us.lg.com/m/780a426be3c7362/original/IM_MultiV5_LGRED_OutdoorUnits-pdf.pdf ; https://samtech.co.il/wp-content/uploads/2023/08/VRFODUDVMS.pdf ; https://cdn.contentspeed.ro/pimromstal.websales.ro/cs-content/cs-docs/products/tmmideav6reuvrf818hp20220217v11_72793_31_1785978110.pdf ; https://download.gree-magyarorszag.hu/gree-nyomtatvanyok/kereskedelmi-kezelesi/angol-nyelvu/gmv-6-service-manual.pdf

---

## 9. Como os projetos brasileiros representam isso nas pranchas

Fonte primária observada: prancha "Detalhes típicos — Projeto executivo de ar condicionado" da SES-SP (Polo Ostomia, 02/02, abr/2020, `sessp-polo-ostomia-dt-ac-r01.pdf`) e a folha DT-02 de outro projeto da SES-SP (B: projeto público real, não norma). O restante desta seção é prática de mercado (C).

### 9.1 O que normalmente vem desenhado

| Elemento | Representação típica |
|---|---|
| Planta por pavimento | Evaporadora (retângulo com TAG, ex.: "EV-01 / 12.000 BTU/h") e condensadora ("CD-01") em varanda técnica, laje técnica ou cobertura; linha frigorígena como polilinha única (o par líquido + sucção desenhado como **uma** linha), anotada "LF Ø1/4"–3/8""; dreno em linha tracejada "D Ø25" ou "Ø3/4""; ponto de força |
| Tabela de equipamentos | TAG, ambiente, tipo, capacidade (BTU/h ou kW), às vezes vazão de ar, tensão, potência e corrente; **raramente** traz modelo, MCA/MOP, peso ou refrigerante |
| Notas gerais | Material do tubo ("cobre fosforoso sem costura, recozido"), espessura de isolamento, "testar com N2", "vácuo de 500 µm", "Ø conforme fabricante", "dreno com caimento mínimo de 1%" |
| Detalhes típicos (SES-SP) | "Interligação das unidades": condensadora, L. líquido, L. gás com **sifão**, ponto de força "ver tabela", disjuntor, Ø3/4" elétrica, dreno PVC Ø3/4", comando remoto. "Isolamento tub. frigorífica": dreno, linha de sucção, linha de líquido e conduíte sob fita e proteção mecânica. "Dreno na caixa de passagem" com sifão. "Fixação de grelha", "porta de inspeção", plenum de retorno. Suporte de duto por lado maior, conexão flexível, flangeamento TDC, curvas e veias |
| Isométrico VRF (quando existe) | Externas, kit de multi-externa, refnets com código, headers, Ø de líquido e de gás por trecho, comprimentos parciais, às vezes a carga adicional calculada |
| AutoCAD × Revit | Em AutoCAD, as linhas são polilinhas 2D em layer próprio; o comprimento sai por propriedade da polilinha ou por DATAEXTRACTION, **só horizontal**. Em Revit, tubo modelado com cota de elevação permite tabela de quantitativo por Ø com verticais, mas conexões, suportes e isolamento só aparecem se modelados (muitas vezes não são). Refrigerante raramente tem sistema de tubulação próprio no modelo |

### 9.2 O que normalmente NÃO vem desenhado e precisa ser deduzido

1. **Verticais:** descida e subida da evaporadora ao forro ou à laje, subida até a condensadora, prumadas de shaft.
2. **Dupla contagem:** a linha única desenhada representa 2 tubos de Ø diferentes, 2 isolamentos e, em VRF HR, 3 tubos.
3. **Sobras e folgas:** ponta para flangear, laço de manutenção e antivibração junto à condensadora (Midea pede "loops ou flexíveis antivibração em cada linha", A), arremate dentro da caixa de espera.
4. **Curvas e conexões de solda** quando a linha é em barra; luvas de emenda quando a linha passa de um rolo (15 m).
5. **Sifões de retorno de óleo** na sucção ascendente (seção 7.3).
6. **Suportes e abraçadeiras,** berços sob o isolamento, ponto fixo de prumada.
7. **Fita de acabamento,** proteção UV e mecânica em trecho externo.
8. **Cabo de interligação** (às vezes só em nota), eletroduto seco, terminais, disjuntor local.
9. **Caixa de espera, luvas de passagem, furos** em parede, laje e viga, e selagem.
10. **Carga adicional de refrigerante** e, nos casos de "holding charge" (Carrier 38CCVA), a carga inteira.
11. **Testes:** N2, vácuo, limpeza quando há reaproveitamento.
12. **Suporte e base da condensadora,** coxins, guindaste ou içamento em cobertura.
13. **Itens R-32 em VRF:** sensores, alarme, ventilação (Daikin VRV 5, A).

---

## 10. MÉTODO DE LEVANTAMENTO (produto principal)

### 10.1 Pré-leitura (antes de medir)

| Passo | O que extrair | Onde |
|---|---|---|
| 1 | Sistema por ambiente: hi-wall, cassete, piso-teto, dutado, multi-split, VRF (2 ou 3 tubos) | planta, tabela de equipamentos |
| 2 | Escopo: só infra seca; infra + equipamento; ou "completo instalado" | memorial, escopo do contrato |
| 3 | Fabricante, modelo e refrigerante. **Sem modelo, levantar pelo pior caso da faixa** (seção 1.4) e marcar "Ø sujeito ao fabricante" | tabela de equipamentos, memorial |
| 4 | Escala de cada prancha, pavimentos-tipo e multiplicador | carimbo, cortes |
| 5 | Cotas: piso acabado, forro, laje, viga; altura da evaporadora; cota da condensadora (base, mão-francesa) | cortes, detalhes, arquitetura |
| 6 | Notas: parede do cobre, isolamento, dreno, testes. Conferir contra a seção 2.2 (5/8" e 3/4" com 1,0 mm) e a seção 3.2 | notas gerais |
| 7 | Destino do dreno (prumada própria, pluvial, ralo) e lado do ponto de força | hidráulica, elétrica |

### 10.2 Medir: comprimento de cada linha frigorígena (par evaporadora–condensadora)

**L_linha = H + V + S**

- **H (horizontal):** medida em planta sobre o traçado desenhado. Se o traçado for só "ponto a ponto", refazer em percurso ortogonal, paralelo às paredes ou pelo forro, e anotar "traçado estimado" (C).
- **V (vertical):** soma dos trechos verticais, pelas cotas:
  - saída de tubos da evaporadora hi-wall ≈ cota do topo da evaporadora − 0,20 m (a saída é traseira inferior; C, confirmar no gabarito do modelo). Topo usual de **2,30–2,50 m** do piso acabado (Midea "2,3 m ou mais"; Elgin 2,30–2,70 m; Gree ≥ 2,50 m; A);
  - se a linha vai pelo forro: + (cota do forro − saída) na subida e + o mesmo na descida em outro ambiente;
  - condensadora: cota das válvulas de serviço ≈ base + 0,10–0,40 m, conforme o modelo (C; conferir no desenho dimensional);
  - prumada: diferença de cota entre pavimentos, contando cada sifão de óleo previsto.
- **S (sobras e folgas), regra da squad (C, a calibrar com obra):** + 0,5 m por linha (0,25 m em cada ponta, para flare e acomodação), + 0,5 m de laço junto à condensadora quando a linha ficar abaixo do comprimento mínimo do fabricante (2–5 m, seção 1.4). A Midea manda "cortar o tubo 30–40 mm a mais que o estimado" (Airstill p20, A), o que é só o mínimo de corte.

**Metros de tubo:** líquido = L_linha no Ø do líquido; sucção = L_linha no Ø da sucção. Em VRF HR, mais o gás de alta.

**Perda de material:** o SINAPI usa **1,022727 m de tubo e de isolamento por metro executado** (97328, A). Esse coeficiente cobre corte, não sobra de rolo.

**Compra em rolos de 15 m (C):** a emenda dentro de parede ou forro deve ser evitada, e se ocorrer será brasada (seção 2.5). Por isso, agrupar as linhas por Ø e "encaixar" os comprimentos em rolos de 15 m, aproveitando sobras em linhas curtas (bin packing). Linhas de 8–14 m tendem a consumir 1 rolo cada, com perda real de 10–40%. Linhas de 3–5 m aproveitam sobras. Planilha: *rolos = encaixe por Ø*; se o encaixe não for feito, aplicar perda de 10% e registrar a hipótese.

### 10.3 Contar o restante por linha

| Item | Regra | Fonte da regra | Conf. |
|---|---|---|---|
| Isolamento | 1 tubo isolante por tubo de cobre (líquido e sucção separados), pelo Ø do cobre, espessura do projeto ou da seção 3.2; **barras de 2 m** = arredondar para cima Σ(L × 1,0227) ÷ 2 por Ø | SINAPI 97328; Armacell | A/C |
| Fita de acabamento (PVC) | Só em trecho aparente ou externo. Sobreposição de 50% sobre feixe de Ø ≈ 60 mm, com fita de 50 mm ≈ 7–8 m de fita por metro de feixe (cálculo C); enfaixamento espaçado ≈ 1/3 disso | cálculo | C |
| Cabo de interligação (PP) | L_linha + 1,5 m; bitola e nº de vias pelo manual (4 × 1,5 mm² é o caso mais comum: Daikin, Gree, Elgin) | lg-BR-IM-hiwall p1 ("cortar 1,5 m maior que o tubo") | A |
| Cabo de comunicação (quando separado) | idem; blindado em VRF LG, Midea e VRV 5 | manuais VRF | A |
| Eletroduto seco da interligação | L_linha (se embutido) | — | C |
| Dreno | Horizontal até a descarga ou prumada + vertical; × **1,0549** (SINAPI); 1 joelho por mudança de direção; 1 adaptador ou luva na caixa de espera; sifão (ver seção 4) | SINAPI CT Drenagem | A |
| Suportes da linha | Σ trecho aparente ou em forro ÷ espaçamento (seção 7.2) + 1 por mudança de direção | Midea V6R; SES-SP | A/B |
| Passagens | 1 furo de parede de 65–75 mm por linha + luva PVC 75 mm; furos em laje ou viga contados no corte | Samsung p1; Springer 33k p13 | A |
| Caixa de espera | 1 por evaporadora (infra seca) | SINAPI 104325 | A |
| Teste N2 | 1 por linha ("por ponto de teste"); 0,5 cilindro de N2 de 1 m³ por teste | SINAPI 107238 | A |
| Vácuo | 1 por linha | SINAPI 107239 | A |
| Carga adicional (serviço) | m adicionais = max(0, L_linha − pré-carga), por faixa de capacidade (≤ 24k; 30–36k; ≥ 48k) | SINAPI 107241–107243 | A |
| Carga adicional (gás) | kg = Σ m adicionais × g/m do modelo ÷ 1000. **O SINAPI não inclui o insumo gás**: orçar à parte, por refrigerante, e converter em cilindros | seção 1; SINAPI 107241 p121 | A |

### 10.4 Kits por equipamento

| Kit | Conteúdo padrão | Fonte | Conf. |
|---|---|---|---|
| Por evaporadora hi-wall | Placa de fixação (vem com o equipamento); 9 buchas S10 com parafuso 6,1 × 65 mm; 2 porcas flare (normalmente acompanham); 5 terminais de compressão 2,5 mm² (metade dos 10 do SINAPI por aparelho); mangueira de dreno até a caixa | SINAPI 103244 p11 | A |
| Por condensadora (≤ 36k, parede) | 2 mãos-francesas de 40 cm × 70 kg (ou par de 60 cm a partir de 30k piso-teto); 6 chumbadores de 1/4" × 40 mm; 4 parafusos de 5/16" × 3/4" com porca e arruela; 4 coxins de borracha (Gree, Midea); 5 terminais de 2,5 mm²; disjuntor local [C] | SINAPI 103244; gree-gtop p21 | A/C |
| Por condensadora ≥ 48k ou splitão | Base de piso ou estrutura; içamento (o SINAPI usa guindaste: 0,21 h produtivo + 1,52 h improdutivo por aparelho de 48–60k) | SINAPI 103263 ss. | A |
| Por cassete / piso-teto / dutado | Tirantes: vergalhão roscado de 1/4" (1,48 m e 8 porcas por dutado de 18k no SINAPI); para piso-teto, 6 parafusos de 3/8" × 80 mm + 6 arruelas; bomba de dreno (cassete, normalmente incorporada) | SINAPI 103256, 103279 | A |
| Por derivação VRF | 1 kit refnet ou Y do fabricante (líquido + gás, mais o de gás de alta em HR) + 2 a 3 pontos de solda + redutores se o Ø do trecho não casar | manuais VRF | A |
| Por header VRF | 1 header por grupo (máx. 8 ramais Daikin/Samsung; 4/7/10 LG) + tampões nas portas não usadas | manuais VRF | A |
| Por caixa HR (BS, HRU, MCU, MS) | Caixa + suportes + alimentação + dreno (algumas) + carga fixa da caixa | manuais VRF | A |

### 10.5 VRF: procedimento de levantamento a partir do isométrico (detalhado em `C-parts/vrf.md` §10)

1. Identificar cada sistema: externa(s) em HP, kW ou TR; bomba de calor (2 tubos) ou recuperação de calor (3 tubos); fabricante. **Sem fabricante, não há como tirar refnet nem carga**: levantar Ø pelo projeto e marcar a dependência.
2. Numerar os nós: externa, kit de multi-externa, cada derivador, header, caixa HR, evaporadora (TAG + capacidade na unidade do fabricante).
3. Capacidade a jusante de cada trecho = Σ das evaporadoras abaixo. Principal = pela externa.
4. Ø por trecho pela tabela do fabricante, com as travas da seção 8.3. **Conferir o Ø do projeto contra a tabela:** divergência é achado de análise crítica.
5. Comprimentos reais (planta + verticais) → verificar os limites da seção 8.2 com comprimento equivalente (+0,5 m por derivador, +1 m por header, +1 a 2,5 m por caixa HR, + curvas). Se L_eq ≥ 90 m, aumentar o principal. Se o trecho após o 1º derivador passar de 40 m (45 m na Samsung), aumentar 1 bitola e contar esses trechos em dobro no total.
6. Cobre por Ø e por fluido (líquido, gás de sucção, gás de alta). Ø ≥ 3/4" em barra 1/2H: contar curvas e luvas de solda (1 luva por barra emendada; 1 curva por mudança de direção).
7. Derivadores: 1 kit por bifurcação, com o código da tabela. Headers pelo nº de ramais. Kit de multi-externa pelo nº de módulos.
8. Caixas HR pelo nº de portas e capacidade (atenção à evaporadora que ocupa 2 portas).
9. Carga adicional = Σ (m de líquido por Ø × kg/m) + parcelas fixas (seção 8.5). Conferir o teto de carga e, em R-32, a área mínima do menor ambiente.
10. Isolamento por Ø e por tubo: espessura do manual (15/20 mm; Midea 20/25 mm em Ø ≥ 31,8 mm); adotar a coluna de UR ≥ 80% no litoral de SC salvo justificativa.
11. Suportes pelo Ø do gás; suporte junto a cada derivador e header; leito ou eletrocalha em prumada.
12. Elétrica e controle: alimentação trifásica por módulo; circuito das internas; comunicação blindada (LG, Midea, VRV 5 até a BS) no traçado da tubulação, separada da força; controles com fio.
13. Serviços: teste N2 (24 h, pressão do fabricante), vácuo, carga, comissionamento pelo técnico do fabricante (frequentemente exigido em memorial, por exemplo SES-SP; B).

### 10.6 Dutos de chapa galvanizada

**Medição:** área (m²) = perímetro da seção × comprimento, pelo trecho reto planificado. Curvas, reduções e tês são medidos em m² **à parte**, porque têm mais mão de obra (SINAPI 98331–98333 e 98338 ss., A).

**Bitola pela maior dimensão da seção:**

| Lado maior | Bitola | Espessura (GSG) | kg/m² da chapa | Fonte | Conf. |
|---|---|---|---|---|---|
| ≤ 30 cm | #26 | 0,50 mm | 4,00 | premissa das composições SINAPI 98334/98344 ("lado maior de até 30 cm") | A (premissa SINAPI, não norma) |
| 31–75 cm | #24 | 0,64 mm | 5,12 | SINAPI 98345 ("lado maior variando de 31 a 75 cm") | A (premissa) |
| 76–140 cm | #22 | 0,80 mm | 6,40 | SINAPI 98346 ("de 76 a 140 cm") | A (premissa) |
| 141–210 cm | #20 | 0,95 mm | 7,60 | faixa da tabela clássica derivada da antiga NBR 6401 / SMACNA, não confirmada; kg/m² do SINAPI insumo 43668 | C (faixa) / B (kg/m²) |
| > 210 cm | #18 | 1,25 mm | 10,0 | faixa não confirmada; kg/m² pela regra do SINAPI (8,0 kg/m² por mm de espessura, que vale para todas as bitolas listadas) | C |

- O SINAPI usa bitola GSG (galvanizada). O DER-ES 1610 diz "#22 ≈ 0,75 mm", que corresponde a outra tabela de bitola (B). **Na cotação, especificar a espessura em mm**, não só o número da bitola.
- **Base normativa (via Missão B/A, B):** na NBR 16401-1:2008, o Anexo B reproduz a SMACNA 2005, com classes de pressão de 125, 250 e 500 Pa e maior lado até 1.800 mm. O item 10.3.1.1 pede chapa galvanizada grau B, revestimento Z250, conforme a NBR 7008 (cópia OCR pública, não oficial). A edição 2024 mudou o método de ensaio de vazamento de dutos (Anexo D, segundo a ABRAVA), e não se sabe se manteve a tabela de bitolas. **Não cravar bitola pela tabela antiga sem conferir a de 2024.** A tabela acima é premissa de orçamento do SINAPI, não exigência normativa. Especificar também o revestimento de zinco (Z250 ou Z275; o DER-ES pede ≥ 275 g/m²).

**Consumo de chapa (SINAPI, A):**

| Bitola | Fabricação, chapa por m² de duto (inclui abas e sobreposição) | Perda de 7,43% na instalação | **Total por m² instalado** |
|---|---|---|---|
| #26 | 4,5293 kg (+13,23%) | × 1,0743 | **4,87 kg/m²** |
| #24 | 5,66 kg (+10,52%) | × 1,0743 | **6,08 kg/m²** |
| #22 | 7,02 kg (+9,62%) | × 1,0743 | **7,54 kg/m²** |

**Acessórios por m² de duto reto (SINAPI, A):**
- canto TDC #18: 7,41 un (#26);
- parafuso 5/16" × 1" com porca: 3,70 un (#26) / 1,92 un (#24) / 1,33 un (#22);
- fita de vedação de PE 10 × 4 mm: 1,0 m;
- silicone neutro de 280 g: 0,04 un;
- suporte a cada 1 m (perfilado de 35 cm para #26 e de 55 cm para #24 e #22): 1 m² de suporte por m² de duto.

**Isolamento (SINAPI, A):**
- manta de lã de vidro aluminizada de 25 mm (rolo 1,20 × 25 m): 1,05 m²/m²;
- fita aluminizada BOPP de 50 mm: 9,41 m/m² (#26), 5,85 (#24), 4,67 (#22);
- fita plástica de arquear: 3,0 m/m²;
- variantes: "manta colada" = manta de **polietileno expandido de 5 mm** com uma face metalizada (1,05 m²/m²) + cola de 0,333 L/m², ou lã de vidro de 25 mm sem revestimento fixada com clavo. A manta colada do SINAPI é PE de 5 mm, não lã de vidro: conferir se atende à espessura do projeto.

O memorial SES-SP especifica lã de vidro de 2" a 20 kg/m³ aluminizada e proteção com chapa #26 em casa de máquinas (B). **A espessura do isolamento é decisão de projeto**: confrontar com o dossiê de normas.

**Outros itens a contar:**
- duto flexível aluminizado isolado DN 4"–14" (perda de 1,05 m/m, SINAPI 43857–43864) + colarinho por boca;
- grelhas, difusores e dampers (SINAPI 103285–103287), um por unidade desenhada;
- junta flexível (lona) na saída de cada equipamento;
- portas de inspeção, plenum de insuflamento e retorno (m² de chapa);
- veias defletoras em curvas (a SES-SP exige curva de raio longo R = D ou veias);
- registros com quadrante nas derivações;
- tela contra pássaros nas tomadas de ar.

### 10.7 Listas-modelo para planilha (descrição padronizada)

Convenção da descrição: **[Objeto], [material/tipo], [Ø ou dimensão], [característica crítica], [norma/condição] — [escopo: forn./inst.]**. Unidade e regra entre parênteses.

**(a) Infra seca de split residencial (por apartamento-tipo, ×n pavimentos)**

| # | Descrição padronizada | Un | Regra |
|---|---|---|---|
| a1 | Tubo de cobre flexível recozido sem costura p/ refrigeração Ø 1/4" × 0,79 mm (1/32"), NBR 7541 — forn. e inst. embutido | m | Σ L_linha (líquido) × 1,0227 |
| a2 | Idem Ø 3/8" × 0,79 mm | m | Σ L_linha das linhas com sucção de 3/8" |
| a3 | Idem Ø 1/2" × 0,79 mm | m | idem 1/2" |
| a4 | Tubo de cobre flexível recozido Ø 5/8" × **1,0 mm** (não aceitar 0,79 mm) | m | idem 5/8" |
| a5 | Tubo isolante elastomérico, células fechadas, μ ≥ 7.000, e = __ mm, p/ tubo Ø 1/4" (barra 2 m) | m (e barras) | = a1 × 1,0227; barras = arredondar para cima ÷ 2 |
| a6–a8 | Idem p/ Ø 3/8", 1/2", 5/8" | m | idem |
| a9 | Caixa de espera plástica p/ split, com saída de dreno roscada (ref. 29 × 14 × 6 cm), embutida | un | 1 por evaporadora |
| a10 | Tubo PVC soldável água fria DE 25 mm (NBR 5648) p/ dreno de AC, embutido, caimento ≥ 1% | m | (H + V) × 1,0549 |
| a11 | Joelho 90° / 45°, luva, tê PVC soldável DE 25 mm p/ dreno | un | por mudança de direção e por ligação à prumada |
| a12 | Sifão / desconector p/ ligação do dreno à prumada ou ao ralo (fecho hídrico ≥ 50 mm) | un | 1 por ligação a rede com odor |
| a13 | Luva de passagem PVC Ø 75 mm em parede externa, com caimento p/ fora | un | 1 por linha que atravessa fachada |
| a14 | Eletroduto flexível corrugado Ø 3/4" p/ cabo de interligação, embutido | m | L_linha |
| a15 | Teste de estanqueidade com N2 por linha, 24 h, com registro de pressão e temperatura | un | 1 por linha |
| a16 | Selagem das pontas com N2 (tampão brasado ou porca cega com Schrader) + etiqueta | un | 2 pontas por linha |
| a17 | Furo / rasgo em alvenaria p/ embutimento e chumbamento | m | trecho embutido |
| a18 | Passagem em laje/viga (camisa ou furo com serra-copo), com aval estrutural | un | contar no corte |

**(b) Split completo instalado (por conjunto)**

| # | Descrição | Un | Regra |
|---|---|---|---|
| b1 | Ar-condicionado split [inverter] hi-wall __ BTU/h, [frio / Q/F], R-32, 220 V, [marca/modelo ou "equivalente técnico"] — forn. e inst. (evaporadora + condensadora) | un | por TAG |
| b2–b5 | Itens a1–a8 (cobre e isolamento) | m | ver (a) |
| b6 | Fita de acabamento PVC p/ linha frigorígena aparente | m | trecho aparente × 7,5 (sobreposição 50%; C) |
| b7 | Cabo PP flexível 4 × 1,5 mm², 450/750 V (ou conforme manual) p/ interligação evap.–cond. | m | L_linha + 1,5 m |
| b8 | Suporte mão-francesa de aço, 40 cm, capacidade ≥ 70 kg (par) + chumbadores de 1/4" + parafusos de 5/16" | par | 1 por condensadora em fachada (verificar peso > 30k) |
| b9 | Coxim / calço de borracha p/ condensadora | un | 4 por condensadora |
| b10 | Abraçadeira / suporte p/ linha frigorígena aparente ou em forro | un | trecho ÷ 1,0 m (Ø ≤ 5/8") |
| b11 | Dreno: a10–a12 | — | ver (a) |
| b12 | Teste de vazamento com N2 (SINAPI 107238) | un | 1 por linha |
| b13 | Vácuo em linha frigorígena, ≤ 500 µm e ≤ 1.500 µm após 5 min (SINAPI 107239) | un | 1 por linha |
| b14 | Carga adicional de refrigerante, serviço (SINAPI 107241/42/43 pela faixa de BTU/h) | m | max(0, L − pré-carga) |
| b15 | Fluido refrigerante R-32 / R-410A (insumo) | kg | Σ m adicionais × g/m ÷ 1000; Carrier 38CCVA: carga total |
| b16 | Circuito elétrico exclusivo: cabo pela MCA, disjuntor ≤ MOP, curva C, DR quando exigido (escopo elétrico) | un | 1 por condensadora (Elgin: na evaporadora) |
| b17 | Bomba de dreno (quando a descarga é acima da saída) | un | por caso |

**(c) VRF (por sistema)**

| # | Descrição | Un | Regra |
|---|---|---|---|
| c1 | Unidade externa VRF __ HP, [bomba de calor / recuperação de calor], 380 V 3~ 60 Hz, [marca] | un | por módulo |
| c2 | Unidades internas VRF [tipo] __ kW / índice | un | por TAG |
| c3 | Tubo de cobre recozido (rolo) Ø ≤ 5/8", parede conforme fabricante (≥ 0,8 / 1,0 mm) | m | por Ø, líquido e gás separados |
| c4 | Tubo de cobre 1/2H (barra) Ø ≥ 3/4", parede conforme fabricante | m | por Ø |
| c5 | Conexões de solda (curva de raio longo, luva, redução) Ø __ | un | por mudança de direção, por emenda de barra, por redução |
| c6 | Kit derivador (refnet / Y-branch) [código do fabricante] | un | 1 por bifurcação. A composição SINAPI de "refinete" (106038/106039) é **só mão de obra**: a peça entra como insumo à parte (Missão D) |
| c7 | Header [código], __ ramais | un | por grupo |
| c8 | Kit de multi-externa [código] | un | 1 por sistema com mais de 1 módulo |
| c9 | Caixa seletora de recuperação de calor (BS / HRU / MCU / MS) __ portas | un | por caixa |
| c10 | Tubo isolante elastomérico e = 15 / 20 / 25 mm p/ Ø __ | m | = c3 + c4, por Ø |
| c11 | Leito / eletrocalha perfurada p/ prumada de frigorígena + acessórios | m | por prumada |
| c12 | Suportes (vergalhão, perfilado, abraçadeira com berço) | un | pelo Ø do gás (seção 7.2) + 1 por derivador |
| c13 | Cabo de comunicação [tipo do fabricante, blindado], 2 ou 3 vias, ≥ 0,75 mm² | m | traçado da tubulação + 10% (C) |
| c14 | Controle remoto com fio / controle central | un | por ambiente / por sistema |
| c15 | Fluido refrigerante, carga adicional | kg | seção 8.5 (metros × kg/m + parcelas fixas) |
| c16 | Teste N2 24 h (pressão do fabricante), vácuo, carga e start-up pelo fabricante | vb / un | por sistema |
| c17 | Itens R-32 (sensor, alarme, ventilação) quando aplicável | un | conforme o manual (área mínima) |
| c18 | Dreno das evaporadoras (itens a10–a12) e bombas | m / un | por evaporadora |

**(d) Exaustão de banheiro com ventilador individual (por banheiro)**

| # | Descrição | Un | Regra |
|---|---|---|---|
| d1 | Exaustor p/ banheiro, de forro ou de duto, vazão __ m³/h a __ mmCA, saída Ø 100 / 150 mm, 220 V, [marca/modelo] | un | 1 por banheiro sem ventilação natural |
| d2 | Duto flexível de alumínio Ø 100 mm (4") (ou PVC Ø 100 mm rígido) | m | traçado × 1,05 (SINAPI 43857) |
| d3 | Colarinho / adaptador Ø 100 mm | un | 1 por ponta de duto |
| d4 | Abraçadeira metálica + fita aluminizada | un / m | 2 por junção |
| d5 | Grelha de exaustão interna (quando o exaustor é de duto) | un | 1 |
| d6 | Terminal externo com veneziana / tela e dumper antirretorno, ou ligação à prumada coletiva | un | 1 |
| d7 | Furo em parede, laje ou fachada Ø 110–160 mm + selagem | un | 1 por passagem |
| d8 | Ponto elétrico, interruptor ou temporizador / sensor (escopo elétrico) | un | 1 |
| d9 | Suporte / pendural do duto | un | trecho ÷ 1 m (C) |

Referência de projeto público: SES-SP especifica "exaustão individualizada com no mínimo 20 trocas/h", exaustor de 150 m³/h a 10 mmCA acima do forro em WC (`sessp-md-ac-polo-ostomia.pdf` p≈3, B). A exigência legal em São Paulo (Lei 16.642/2017, Decreto 57.776/2017, Anexo I) admite ventilação mecânica em sanitários (Res. 145/2021, B), mas **vazão e duto mínimos não foram confirmados**. Os valores ficam com o dossiê de normas. Prumada coletiva com exaustor central exige atenção a dumper e compartimentação: fora do escopo deste dossiê.

**(e) Dutos de chapa (por rede)**

| # | Descrição | Un | Regra |
|---|---|---|---|
| e1 | Duto retangular em chapa de aço galvanizado #26 (0,50 mm), juntas TDC, trecho reto — fabr. e inst. | m² | Σ perímetro × comprimento, lado maior ≤ 30 cm |
| e2 | Idem #24 (0,64 mm) | m² | lado maior 31–75 cm |
| e3 | Idem #22 (0,80 mm) | m² | lado maior 76–140 cm |
| e4 | Idem #20 / #18 | m² | > 140 cm (faixa a confirmar) |
| e5 | Curvas, reduções, tês, plenum (por bitola) | m² | área planificada da peça |
| e6 | Chapa galvanizada (para compra) | kg | m² × 4,87 (#26) / 6,08 (#24) / 7,54 (#22) |
| e7 | Isolamento térmico: manta de lã de vidro aluminizada e = 25 / 50 mm | m² | área do duto × 1,05 |
| e8 | Fita aluminizada de 50 mm | m | m² × 4,7–9,4 conforme bitola |
| e9 | Suporte de duto (vergalhão de 3/8" + perfilado ou cantoneira) | un | 1 a cada 1,0 m (SINAPI) ou conforme projeto |
| e10 | Junta flexível (lona) na conexão com o equipamento | un | 1 por boca de equipamento |
| e11 | Damper de regulagem com quadrante (dimensão) | un | por desenho |
| e12 | Grelha / difusor (dimensão), com registro | un | por desenho |
| e13 | Duto flexível aluminizado isolado DN __ + colarinho | m / un | traçado × 1,05; 1 colarinho por boca |
| e14 | Porta de inspeção | un | por desenho, ou a cada mudança de direção relevante |
| e15 | Veias defletoras / curva de raio longo | un | por curva sem raio longo |
| e16 | Tela contra pássaros na tomada e na descarga de ar | m² | área da abertura |

Fontes: sinapi-CT-instalacoes-ar-condicionado.pdf; sinapi-CT-dutos-ar-condicionado.pdf (p10–30, p57–77); sinapi-CT-drenagem-ar-condicionado.pdf; orcamentor.com/composicao/98345, /98346, /97328; der-es-1610-climatizacao.pdf; sessp-md-ac-polo-ostomia.pdf; https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Res%20145-2021_(DOC%2004_09_2021).pdf (Res. 145/2021).

---

## 11. Ganchos de engenharia de valor (para a squad de reengenharia; todos C, a validar caso a caso)

1. **Parede do cobre pelo fabricante, não pelo memorial:** "1/16" classe L ASTM B88" (SES-SP) superdimensiona; "1/32" até 1.1/8"" (DER-ES) subdimensiona em 5/8"+. O certo é a tabela do fabricante do equipamento (seção 2.2): economiza onde sobra e corrige onde falta.
2. **Condensadora no mesmo pavimento** (varanda técnica) contra prumada central: encurta a linha, dispensa sifões de óleo e carga adicional e cabe no desnível de 7–12 m dos hi-wall 9–12k (seção 1.4). O custo de prumada mais carga costuma superar a área técnica perdida (a verificar com a arquitetura).
3. **Isolamento por ambiente:** 9 mm onde é ventilado e seco; 13–19 mm em forro e shaft. Um valor único em tudo sai caro, e um 9 mm em tudo dá patologia (seção 3.2).
4. **Pré-carga longa como critério de escolha:** Fujitsu e Daikin SkyAir pré-carregam 15–30 m; Midea e Gree, 5 m. Em linhas longas, isso muda o kg de gás e o serviço de carga (seção 1.4).
5. **Dreno individual por gravidade até a prumada** em vez de bomba: elimina manutenção, mas exige cota de forro para 1–2% (seção 4).

---

## Lacunas e incertezas

1. **NBR 16655-1 e -2:2018:** vigentes. Os valores de teste, vácuo e carga da Parte 2 (seção 2.6) vêm de cópia não oficial com erros de extração (B): conferir no texto oficial. Não foi confirmado se a Parte 1 trata de infra seca, isolamento e dreno, nem se a Parte 2 se aplica à linha sem equipamento.
2. **NBR 7541:2004:** vigente (confirmada em 07/2024), mas a tabela de espessuras não foi lida. A ligação "NBR 7541 = 0,79 mm" vem do SINAPI e do manual Elgin.
3. **NBR 16401-1:2024:** não se sabe se manteve a tabela de chapa por classe de pressão da edição 2008 (SMACNA 2005). As faixas de bitola #20 e #18 não estão confirmadas. Não usar a NBR 16401-3:2024, cancelada em 06/2025.
4. **LG Dual Inverter residencial (BR):** manual de instalação não publicado. Ø, comprimento, desnível e g/m não confirmados. Faltam também: Samsung WindFree R-32 BR (usado proxy UE), dutado de quase todas as marcas, piso-teto Midea, g/m da Fujitsu e da Daikin SkyAir, Springer/Midea R-32 de 9/18/24/30k (links 404).
5. **VRF:** nenhum manual brasileiro (tensão, frequência e MCA dos modelos BR). Hitachi e Fujitsu sem manual. Gree sem tabela de Ø e derivadores. LG sem a faixa de capacidade por código de Y (seleção pelo LATS). Células mescladas nas tabelas Samsung, Daikin e Midea foram lidas por continuidade e precisam de conferência visual no PDF antes de orçamento.
6. **Divergências internas de fabricante:**
   - Gree cassete 24/36k: 30 m (REV05) contra 50 m (Rev.001).
   - Samsung DVM: desnível entre evaporadoras de 40 m contra 50 m.
   - Midea hi-wall: sifão do dreno sim e não no mesmo manual.
   - LG: isolamento do dreno de 8 mm contra 5 mm.
   - LG Multi: "sem carga até 30 m" contra "20 g/m acima de 7,5 m".
   - Daikin SkyAir R-32: carga de 1,15 kg repetida em todas as capacidades (provável erro de diagramação).
7. **Fujitsu Essencial com desnível de 5 m:** valor atípico do catálogo, a confirmar no manual de instalação.
8. **Teste e selagem de infra seca com N2:** não há procedimento publicado. O da seção 6.3 é síntese própria.
9. **Frase Daikin R-32 "not installed in an unventilated space":** aplicação a shaft e embutido não esclarecida (IEC 60335-2-40 / NBR 16655).
10. **Suportes:** espaçamento para frigorígena em leito ou eletrocalha sem fonte; mão-francesa de 40 cm × 70 kg do SINAPI usada até 60k (suspeita); capacidade real dos suportes do mercado BR sem ficha técnica.
11. **Furo em viga (NBR 6118):** critérios só por fonte secundária; item e edição vigente não confirmados.
12. **Exaustão de banheiro:** vazão e Ø mínimos legais (Código de Obras SP; SC) não confirmados; fichas técnicas de exaustores não obtidas.
13. **Comprimento comercial de barra 1/2H no Brasil, oferta de LWC e cilindros de refrigerante** (R-410A de 11,3 kg; R-32) sem confirmação [SEM FONTE].
14. **Massa de cobre por metro:** cálculo próprio, validado em 4 pontos de catálogo estrangeiro e na tabela LG. Não há catálogo brasileiro lido.
15. **Regras de sobra S e de fita** (seção 10.2/10.3) são critérios da squad (C), não de norma ou fabricante. Calibrar com medição de obra.

## O que um levantador / analista de projeto erra aqui

1. **Medir só a horizontal da planta.** As verticais (evaporadora ↔ forro/laje, prumadas) podem ser uma fração grande da linha em apartamento com forro (ordem de grandeza não medida; C). Sempre tirar dos cortes.
2. **Contar a linha desenhada como um tubo.** Ela é 2 tubos de Ø diferentes, mais 2 isolamentos, mais cabo e dreno; em VRF HR, 3 tubos.
3. **Ø por "regra de bolso" do BTU/h.** O 24k varia entre 1/2", 5/8" e 3/8"+5/8" conforme a marca, e o 12k Springer usa 1/2" (seção 1.4). Sem modelo definido, levantar pelo pior caso e declarar a hipótese.
4. **Aceitar "cobre 1/32"" em 5/8" e 3/4".** Fica abaixo do mínimo de Daikin, LG, Samsung e Midea V6R (1,0 mm).
5. **Esquecer a carga de gás**, ou confiar no SINAPI, que mede o serviço por metro adicional mas **não inclui o insumo gás**. Esquecer as parcelas fixas do VRF (por evaporadora, externa ou caixa) e o caso Carrier 38CCVA, que vem só com 500 g.
6. **Usar "pré-carga 7,5 m" para todo mundo.** Midea R-32, Gree, Elgin e Samsung R-32 pré-carregam 5 m; Daikin 10 m; Fujitsu 15–30 m.
7. **Esquecer que Midea/Carrier limitam comprimento equivalente** (0,3 m por curva, desnível incluso). Um traçado de 22 m com 10 curvas já é 25 m equivalente.
8. **Isolamento de 9 mm em tudo** e líquido e sucção no mesmo isolante. Não confere com Daikin (15/20 mm em VRF) nem com o clima úmido de SC.
9. **Ponto de força sempre na condensadora.** Na Elgin, é na evaporadora. Na infra seca sem marca definida, prever eletroduto entre os dois pontos.
10. **Comprar cobre por metro somado, sem encaixe em rolos de 15 m.** A sobra real é muito maior que os 2,3% do SINAPI.
11. **Flare dentro da parede ou do forro sem acesso**, o que viola a regra R-32 de acessibilidade. A caixa de espera com tampa é obrigatória na prática.
12. **Dreno:**
    - sem cota para caimento de 1–2%;
    - "barriga" ou contrapendente;
    - ligação ao esgoto sem fecho hídrico de 50 mm;
    - vários equipamentos num mesmo tubo sem verificar as cotas;
    - sifão na mangueira do hi-wall Daikin, que o manual proíbe.
13. **Condensadora grande em mão-francesa de 40 cm** só porque a composição SINAPI usa esse item. Verificar o peso; acima de 48k o SINAPI já considera guindaste.
14. **Dutos:**
    - medir em metro linear em vez de m² de perímetro × comprimento;
    - não separar curvas, reduções e tês;
    - aplicar uma bitola só para tudo;
    - cotar "bitola 22" sem fixar a espessura em mm (0,75 × 0,80);
    - esquecer junta flexível, portas de inspeção, veias, colarinhos e suportes.
15. **VRF:**
    - tirar o Ø do principal pela soma das internas, quando é pela externa;
    - esquecer o size-up acima de 90 m equivalente ou acima de 40 m após o 1º derivador;
    - não dobrar os metros na verificação do total;
    - esquecer redutores de obra nos kits;
    - esquecer a comunicação blindada e a separação força × comunicação;
    - esquecer os itens de segurança R-32 (sensor, alarme, ventilação).
16. **Tratar teste de N2, vácuo e start-up como "inclusos".** O SINAPI separa teste, vácuo, limpeza e carga em composições próprias, por linha. **Ignorar as 24 h da NBR 16655-2** (retenção de pressão e verificação de vácuo) e as 3 h mínimas de bomba é subestimar mão de obra e cronograma.
17. **Ignorar comprimento mínimo** (2–5 m) e desnível máximo (5–12 m nos hi-wall pequenos) ao validar o layout. Isso é análise crítica de projeto, não só quantitativo.
