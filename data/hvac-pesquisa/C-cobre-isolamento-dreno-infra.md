> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# C-parts — Tubo de cobre, isolamento, dreno e infraestrutura seca (itens 2, 3, 4 e 6 da Missão C)

Fork c-cobre-isol · 20/10/2026. Convenções: "p." = página do PDF (contagem do pdftotext, não o número impresso). Arquivos citados estão em
`$MVC_BIBLIOTECA/hvac/C-manuais/`. Confiança: A = fonte primária lida;
B = secundária confiável; C = blog/fórum/inferência/cálculo próprio. Orçamento de WebSearch da sessão esgotou no meio do trabalho: os itens marcados como lacuna
não puderam ser pesquisados mais.

---

## 2. Tubo de cobre para refrigeração

### 2.1 Normas

| Norma | Título | Edição / situação | Fonte | Conf. |
|---|---|---|---|---|
| ABNT NBR 7541 | Tubo de cobre sem costura para refrigeração e ar-condicionado — Requisitos | Edição 07/2004 (11 p., CB-044); confirmações 01/2011, 12/2015, 12/2019, 07/2024. A página do revendedor mostra "Vigente" no topo e um aviso genérico de "cancelada" no rodapé, que se contradizem. Não consegui abrir o abntcatalogo.com.br (a busca exige postback ASP.NET). | normas.com.br/visualizar/abnt-nbr-nm/405 ; target.com.br/produtos/normas-tecnicas/38976 | B (situação) |
| ABNT NBR 13206 | Tubo de cobre leve, médio e pesado, sem costura, para condução de fluidos — Requisitos | Edição 05/2010 (9 p.); confirmações 12/2014, 02/2019, 07/2024. Escopo: tubos **em unidades retas (barras)** para água, gases combustíveis, **gases refrigerantes**, gases medicinais. Tem o mesmo aviso contraditório. | normas.com.br/visualizar/abnt-nbr-nm/1906 | B |
| ABNT NBR 11720 | Conexões para união de tubos de cobre por soldagem ou brasagem capilar — Requisitos | Edição 05/2010, listada como vigente | normas.com.br/visualizar/abnt-nbr-nm/474 | B |
| ASTM B280 | Seamless Copper Tube for Air Conditioning and Refrigeration Field Service (ACR) | Revisão B280-20 aparece como "superseded" em um revendedor; a revisão atual não foi confirmada | webstore.ansi.org/standards/astm/astmb28020 | B |
| EN 12735-1 | Tubos de cobre para refrigeração/ar-condicionado (série europeia) | Citada por catálogos Wieland/Salvador Escoda; edição não verificada | wrs01.salvadorescoda.com/DocTec/10038261.pdf | B |

- O SINAPI (insumos 39660 a 39666) descreve "tubo de cobre flexível D = 1/4" a 3/4", **E = 0,79 mm**, para ar-condicionado/gás", citando a NBR 7541, em rolos de 15 m. Fonte: orcamentor.com/insumo/39662 e 39665. Conf. B.
- O conteúdo da NBR 7541 (tabela de espessuras e tolerâncias) **não foi lido**. A ligação "NBR 7541 = parede de 0,79 mm" vem do SINAPI, não da norma.

### 2.2 Espessura mínima de parede que o fabricante exige, por Ø (R-410A / R-32)

| Ø ext. | Mitsubishi City Multi R410A (Tab. 3-1) | Daikin VRV 5 R-32 (2025) | Daikin split R-32 FTKF/FTXF | LG split R-32 (NA) | Midea All Easy R-410A | ASTM B280 recozido / trefilado | Mercado BR "panqueca" |
|---|---|---|---|---|---|---|---|
| 1/4" 6,35 | 0,8 O | ≥0,80 O | 0,8 (C1220T-O) | 0,7 | 0,80 | 0,76 (0,030") / — | 0,79 (1/32") |
| 3/8" 9,52 | 0,8 O | ≥0,80 O | 0,8 O | 0,8 | 0,80 | 0,81 / 0,76 | 0,79 |
| 1/2" 12,70 | 0,8 O | ≥0,80 O | 0,8 O | 0,8 | 0,80 | 0,81 / 0,89 | 0,79 |
| 5/8" 15,88 | **1,0 O** | **≥0,99 O** | **1,0 O** | **1,0** | 0,80 | 0,89 / 1,02 | **0,79** |
| 3/4" 19,05 | **1,2 O ou 1,0 1/2H** | **≥0,80 1/2H (semirrígido)** | **1,0 O** | — | — | 0,89 ou 1,07 / 1,07 | **0,79** |
| 7/8" 22,22 | 1,0 1/2H/H | ≥0,80 1/2H | — | — | — | 1,14 / 1,14 | (DER-ES lista 0,79) |
| 1.1/8" 28,58 | 1,0 1/2H/H | ≥0,99 1/2H | — | — | — | 1,27 / 1,27 | (DER-ES lista 0,79) |
| 1.3/8" 34,93 | 1,2 1/2H/H | — | — | — | — | 1,40 | — |
| 1.5/8" 41,28 | 1,4 1/2H/H | — | — | — | — | — | — |
| Fonte | mitsubishielectric.generadordeprecios.info/mee_city_multi_mt/pagina820.html | daikin-VRV5-REYA-IM-PT.pdf p.27 | daikin-R32-split-FTKF-RKF-FTXC-3P601788-US.pdf p.13 | lg-R32-wall-NA-MFL72153505-IM.pdf p.12 | midea-alleasypro-instalacao.pdf p.17 | engineeringtoolbox.com/copper-tube-astm-280-d_1084.html | SINAPI 39660–39666; der-es-1610-climatizacao.pdf p.1 |
| Conf. | A (manual hospedado por terceiro) | A | A | A | A | B (tabela reproduzida, não a norma) | B |

Notas e regras associadas:
- Mitsubishi: "Pipes of radical thickness 0.7mm or less shall not be used" (R410A). Pressão máxima de operação do R410A: 4,30 MPa. Os valores seguem normas japonesas e o manual diz que eles são referência, valendo a norma local. Conf. A.
- Midea: a parede pode ser menor que 0,80 mm "desde que a tubulação seja homologada para resistir a 3792 kPa (550 psig)" (p.17). Conf. A.
- Daikin VRV 5: use cobre desoxidado com fósforo, sem costura; **"Ligações abocardadas: utilize apenas material recozido"**; impurezas internas ≤ 30 mg/10 m; dependendo da PS High da placa, pode ser preciso parede maior (p.27). Conf. A.
- LG R-32 (NA): "Temper grade of pipe: Annealed"; "do not use thinner pipe than the specified value" (p.12). Conf. A.
- **Conclusão (inferência, C):** o tubo flexível de mercado com 0,79 mm (1/32") atende 1/4", 3/8" e 1/2" em todos os manuais lidos. **Em 5/8" e 3/4", fica abaixo do mínimo da Daikin, da LG e da Mitsubishi** (1,0 / 0,99 / 1,2 mm) e só atende a Midea. O DER-ES (10/2025) especifica até 7/8" e 1.1/8" "flexível 1/32", o que nenhum manual lido aceita. Para 3/4" e maiores com R-410A/R-32, o caminho é tubo 1/2H (barra) com a espessura do fabricante. Cálculo grosseiro: escalando a pressão admissível ASTM de 5/8" recozido 0,035" (525 psi) para 0,79 mm, resulta ≈ 466 psi (3,2 MPa), abaixo da PS de projeto do R-410A/R-32 (~4,15–4,3 MPa). É ordem de grandeza (C), não cálculo de vaso de pressão.

### 2.3 Massa por metro (para converter preço por kg)

Fórmula: m [kg/m] = π·(D − e)·e·ρ, com ρ = 8,94 g/cm³ (D e e em mm; m = π(D−e)e×0,00894). **Cálculo próprio (C)**, validado contra dois pontos externos:
- Wieland (catálogo PT "Tubos de cobre para refrigeração…"), conforme o trecho que a busca devolveu: 6,35×0,76 → 0,119 kg/m; 9,53×0,76 → 0,187; 12,70×0,76 → 0,254; 15,88×0,76 → 0,322. A fórmula dá 0,119 / 0,187 / 0,254 / 0,322, ou seja, bate. O PDF agora responde 404 (URL wieland.com/en/content/download/15813/…). Conf. B.
- Ata de pregão do MPF (2021): panqueca 15 m de 1/4"×1/32" ≈ 2 kg (0,133 kg/m) e de 1/2"×1/32" ≈ 4,2 kg (0,28 kg/m). A fórmula dá 0,123 e 0,264. É estimativa de licitação. Conf. C.

| Ø | D mm | e = 0,79 | e = 0,80 | e = 1,00 | e = 1,20 | e = 1,59 (1/16") |
|---|---|---|---|---|---|---|
| 1/4" | 6,35 | 0,123 | 0,125 | 0,150 | 0,174 | 0,213 |
| 5/16" | 7,94 | 0,159 | 0,160 | 0,195 | 0,227 | 0,284 |
| 3/8" | 9,52 | 0,194 | 0,196 | 0,239 | 0,280 | 0,354 |
| 1/2" | 12,70 | 0,264 | 0,267 | 0,329 | 0,388 | 0,496 |
| 5/8" | 15,88 | 0,335 | 0,339 | 0,418 | 0,495 | 0,638 |
| 3/4" | 19,05 | 0,405 | 0,410 | 0,507 | 0,602 | 0,780 |
| 7/8" | 22,22 | 0,475 | 0,481 | 0,596 | 0,708 | 0,921 |
| 1.1/8" | 28,58 | 0,617 | 0,624 | 0,775 | 0,923 | 1,205 |
| 1.3/8" | 34,92 | 0,757 | 0,767 | 0,953 | 1,136 | 1,488 |
| 1.5/8" | 41,28 | 0,898 | 0,910 | 1,131 | 1,351 | 1,772 |

Exemplo: um rolo de 15 m de 3/8"×1/32" pesa ≈ 2,9 kg. Fornecedor que vende "por kg" com parede menor entrega mais metros por kg e menos resistência: confira a parede na NF/etiqueta.

### 2.4 Formato de fornecimento e têmpera

| Item | Dado | Fonte | Conf. |
|---|---|---|---|
| Panqueca (rolo) | Termomecanica: 3/16" a 3/4", rolo "panqueca" de 15 m, conforme NBR 7541 | aecweb.com.br/produto/tubos-de-cobre-pancake/5761 | B |
| Panqueca SINAPI | 1/4" a 3/4" × 0,79 mm, rolos de 15 m | orcamentor.com/insumo/39662 | B |
| Rolo europeu | Wieland FRIGOTEC 1/4": rolos de 15,25 m e 30,5 m | snippet do PDF Wieland (404) | B |
| LWC (bobina "level wound") | Comum em fábrica e VRF no exterior. **Não achei oferta BR documentada** | — | lacuna |
| Barra rígida | NBR 13206 = "unidades retas". **Comprimento comercial no BR (5 m?) não confirmado** | normas.com.br/…/1906 | lacuna |
| Têmpera O (recozido) | Dobra à mão e aceita flange. Exigida para conexões flangeadas (Daikin VRV 5 p.27; LG p.12) | manuais citados | A |
| Têmpera 1/2H / H | Barra reta, mais resistente à mesma parede; exigida a partir de 3/4" (Daikin VRV 5) ou como alternativa em 3/4" (Mitsubishi) | manuais citados | A |
| Grau | C1220T-O (JIS) = cobre desoxidado com fósforo, recozido (Daikin split p.13); "deoxidized copper" (LG p.12) | manuais | A |

### 2.5 Conexões — quando usar cada uma

| Conexão | Uso | Fonte | Conf. |
|---|---|---|---|
| Porca flare (latão) + flange 45° | Ligação nas válvulas da condensadora e nos tubos da evaporadora (split e VRF interno). R-32: **junta flare refeita em ambiente interno deve ser reabocardada**; conectores mecânicos e juntas flare reutilizáveis **devem ficar acessíveis para manutenção** | daikin-R32-split-FTKF…pdf p.13; lg-BR-cassete-IM-2023.pdf p.6 e p.8 | A |
| Juntas mecânicas (prensa/anel) | Daikin VRV 5 R-32: só juntas mecânicas conformes à **ISO 14903** (última versão) | daikin-VRV5-REYA-IM-PT.pdf p.5 | A |
| Luvas, curvas, reduções, tês de solda capilar | Emendas, mudança de direção em barra 1/2H, redução de Ø. Norma: NBR 11720 | normas.com.br/…/474 | B |
| Derivador Y / refnet / header | VRF: kit do fabricante (ver dossiê VRF) | — | — |
| Prensa tipo Zoomlock (Parker) / Lokring (Vulkan) | Alternativa sem chama. **Sem catálogo lido**; para R-32, verificar ISO 14903 e aceitação do fabricante do equipamento | — | C / lacuna |
| Reuso | "Never use piping which has been used for previous installations" (Daikin split p.12); "NÃO reutilize tubagens de instalações anteriores" (Daikin VRV 5 p.5); "Do not reuse joints" (Daikin split p.12) | manuais | A |
| Proibido | Ligas de solda de baixa temperatura (estanho) em tubos de refrigerante (Daikin VRV 5 p.5) | manual | A |

### 2.6 Flangeamento, torque e curvatura

Torque da porca flare (N·m):

| Ø | LG R-32 (NA) p.15 | Daikin R-32 split p.13 | Gree cassete p.16 | Samsung AJ***TXJ (PT) p.21 |
|---|---|---|---|---|
| 1/4" | 17,6–24,5 | 14,2–17,2 | 15–30 | 14–18 |
| 3/8" | 33,3–41,2 | 32,7–39,9 | 35–40 | 34–42 |
| 1/2" | 53,9–64,7 | 49,5–60,3 | 45–50 | 49–61 |
| 5/8" | 61,7–80,4 | 61,8–75,4 | 60–65 | 68–82 |
| 3/4" | — | — | 70–75 | — |
| 7/8" | — | — | 80–85 | — |

Conf. A para todos. Divergem até cerca de 40% no limite superior de 1/4", então vale o manual do equipamento instalado. Midea: a porca da tampa da válvula de serviço leva 15–18 N·m (midea-alleasypro p.18). Conf. A.

Dimensão do flange (diâmetro externo da boca, L), Samsung (p.21): 6,35 → 8,7–9,1 mm; 9,52 → 12,8–13,2; 12,70 → 16,2–16,6; 15,88 → 19,3–19,7 mm. Conf. A.
Saliência do tubo no bloco de flangear ("A"), LG (p.12): 1/4" 1,1–1,3 mm (porca borboleta) / 0–0,5 mm (tipo embreagem); 3/8" 1,5–1,7; 1/2" 1,6–1,8; 5/8" 1,6–1,8. Daikin (p.12–13): 1/4" 1,3 mm (imperial) / 0,7 mm (rígida); 3/8" 1,6 / 1,0; 1/2" 1,9 / 1,3; 5/8" 2,2 / 1,7; 3/4" 2,5 / 2,0. Conf. A.

Raio mínimo de curvatura:

| Fonte | Valor | Conf. |
|---|---|---|
| Daikin R-32 split p.13 | 1/4" e 3/8": ≥ 30 mm; 1/2": ≥ 40 mm; 5/8" e 3/4": ≥ 50 mm | A |
| Midea All Easy p.21 | raio ≥ 100 mm | A |
| Elgin HJFC/HJQC p.14 | raio ≥ 100 mm | A |
| Gree G-Prime 2026 p.48; Gree piso-teto e cassete | raio ≥ 150 mm; "se dobrado repetidamente no mesmo ponto, rompe" | A |

O mais conservador dos manuais (150 mm Gree) ou o do equipamento vale. Para levantamento, o número de curvas não muda metragem de cobre flexível, mas em barra 1/2H cada mudança de direção vira **curva de solda**.

### 2.7 Brasagem

| Item | Dado | Fonte | Conf. |
|---|---|---|---|
| Cobre–cobre | Vareta foscoper (Cu-P, sem prata) ou silfoscoper (5–15% Ag); dispensa fluxo porque o fósforo age como fluxo | ifsc-semana4-instalacao-split.pdf p.2; harris-0-foscoper-ficha.pdf | A/B |
| Cobre–latão/bronze não fosforoso | Exige fluxo | harris-0-foscoper-ficha.pdf p.1 | A |
| Cobre–aço/ferro/níquel | Ligas fosforosas **proibidas** (camadas frágeis). Usar prata 25–50% com fluxo (IFSC) | harris fichas; IFSC p.2 | A |
| Harris 0 (BCuP-2) | P 7,0–7,5%; fusão 710–793 °C; trabalho 730 °C; "mais empregada no reparo de refrigeração residencial" | harris-boletim-ligas-fosforosas-2018.pdf p.1–3 | A |
| Harris 2 (silfoscoper) | Ag 1,5–2,5%, P 5,9–6,7%; fusão 645–825 °C (ISO 17672 CuP279) | harris-2-silfoscoper-ficha.pdf p.1 | A |
| Harris 15 (BCuP-5) | Ag 14,5–15,5%, P 4,8–5,2%; fusão 643–802 °C; maior ductilidade, indicada para vibração e AC central | harris-boletim…pdf p.1, p.3 | A |
| Folga de junta | 0,03 a 0,13 mm | harris-boletim…pdf p.2 | A |
| Ambiente sulfuroso | Ligas fosforosas degradam | fichas Harris | A |
| N2 passante durante a brasagem | LG Multi V: purga de N2 seco a **≥ 3 psig**, fluxo contínuo (lg-MultiV5-IM-outdoor-US.pdf p.59); Daikin VRV: **2,9 psi (0,02 MPa)** (daikin-RXYQ72-408TATJU-IM-US.pdf p.84); Otto Rezende ≈ 3 psi até esfriar (webarcondicionado.com.br/vrf-solda-tubo-cobre-otto-rezende) | A/A/B |

Fichas Harris: ch-delivery.lincolnelectric.com/api/public/content/d929f68475a34c91b2d813f38fe1de71 (Harris 0); …/8692cabf68cc4868834423b964984066 (Harris 2); …/37268d853290414981ab8acafc201839 (boletim).

### 2.8 Teste de estanqueidade com N2: pressões por fonte

| Fonte | Pressão | Tempo / critério | Conf. |
|---|---|---|---|
| Elgin HJFC/HJQC (split R-32) | **1,38 MPa (200 psi)**, procura com espuma | não especificado | A (p.19) |
| Midea All Easy (R-410A) | **máx. 3792 kPa (550 psig)**, com regulador no cilindro | não especificado | A (p.21) |
| Daikin RXYTQ (VRV, R410A) e VRV 5 (R-32) | **mín. 0,2 MPa (2 bar)** com solução de bolhas; **nunca acima de 4,0 MPa** (PS máx.). Não usar água com sabão (sal e amônia corroem a flare) | teste de bolhas; teste de vácuo separado | A (RXYTQ p.12; VRV5 p.32) |
| Otto Rezende (VRF) | Escalonado: **50 psig/10 min → 200 psig/10 min → 580 psig (≈4,0 MPa)/24 h** | correção ≈ **1,5 psig/°C** de variação ambiente | B |
| Guia airconspares (UK) | 40 bar no lado de alta e 25 bar no de baixa para R-410A e R-32; nunca acima da PMTA | — | C |

Leitura: não há número único. Em split residencial vale o manual (200 a 550 psi). Em VRF, prática de mercado de ~4,0 MPa por 24 h com correção de temperatura. Para infra seca, ver 6.3.

### 2.9 Vácuo

| Fonte | Meta | Conf. |
|---|---|---|
| Midea All Easy p.22; Elgin p.20 | **33,3–66,7 Pa (250–500 µmHg)** com vacuômetro eletrônico; a bomba deve atingir ≥ 27 Pa (200 µm) (Elgin). Válvulas da condensadora fechadas | A |
| Daikin RXYTQ p.12 e VRV 5 p.32–33 | **−100,7 kPa man. (≈ 5 Torr abs) por ≥ 2 h**; com a bomba desligada, manter **≥ 1 h**. Se falhar, quebrar com N2 a 0,05 MPa e repetir | A |
| Divergência | 5 Torr ≈ 4.700–5.000 µm, uma meta bem mais branda que os 500 µm brasileiros, compensada por tempo e teste de retenção. **Usar o mais exigente (≤ 500 µm + teste de decaimento)** não viola nenhum dos dois | C |

---

## 3. Isolamento da tubulação frigorígena

### 3.1 Materiais

| Produto | Material | λ (W/m·K) | μ (difusão de vapor) | Temperatura | Barra | Fonte | Conf. |
|---|---|---|---|---|---|---|---|
| AF/Armaflex (Armacell, ficha 2006) | borracha nitrílica expandida | 0,033 (0 °C) / 0,035 (20 °C) / 0,037 (40 °C) | **≥ 10.000** (AF1–AF4) | −50 a +105 °C | **2 m** | armacell-AF-range-iran.pdf p.2–3 (extranet.mandieselturbo.com/…/RangeAFArmaflexIran.pdf) | A |
| C1/Armaflex BR (Isar) | espuma elastomérica | ≤ 0,034 (0 °C) | ≥ 7.000 | −50 a +110 °C | não inf. | aecweb.com.br/produto/c1armaflex-br/54370 | B |
| SINAPI 39738 | borracha elastomérica, DN 1/4", e = 9 mm | 0,036 | ≥ 10.000 | — | — (R$ 3,65/m, 09/2026) | orcamentor.com/insumo/39738 | B |
| SINAPI 44687 | espuma elastomérica laminada c/ poliéster metalizado, 7/8", e = 9 mm | 0,034 | — | — | **inativo no SINAPI** | orcamentor.com/insumo/44687 | B |
| SINAPI 39707 | **polietileno expandido**, e = 10 mm | — | ≈ > 3.500 | — | **2 m** (R$ 4,43/m, 1.1/2", 09/2026) | orcamentor.com/insumo/39707 | B |
| Daikin split R-32 | "Polyethylene foam", λ 0,041–0,052; **superfície do tubo de gás chega a 110 °C** (aquecimento), escolher isolante que resista | — | — | ≥ 110 °C | — | daikin-R32-split-FTKF…pdf p.13 | A |
| Daikin VRV 5 / RXYTQ | Espuma de polietileno resistente a **70 °C (líquido) e 120 °C (gás)** | — | — | — | — | daikin-VRV5-REYA-IM-PT.pdf p.33; daikin-RXYTQ p.12 | A |
| Aeroflex EP | EPDM célula fechada, barra 2 m, 9 e 13 mm (ex. M09006/M13006 p/ ID 1/4") | — | — | −57 a 125 °C | 2 m | aeroflex.co.th/…/Aeroflex-EP-2025.pdf (snippet; download falhou) | B |
| Epex, K-Flex ST | **Sem catálogo lido** | — | — | — | — | — | lacuna |

Crítica ao polietileno (síntese): o problema não é "PE ser proibido", porque Daikin especifica PE. O problema é qual PE.
1. O PE expandido comum (cinza, "esponjoso") tem μ da ordem de 3.500 (SINAPI), contra ≥ 7.000–10.000 do elastomérico. Isso dá menor barreira ao vapor e mais umidade migrando até o tubo frio ao longo dos anos (B).
2. Os manuais exigem que o isolante da linha de gás resista a **110–120 °C** (gás de descarga no modo aquecimento). PE de baixa densidade sem especificação térmica pode amolecer e retrair. Isso **não foi confirmado com ficha de PE nacional** (C).
3. Na ficha lida, o elastomérico tem λ menor (0,033–0,037 contra 0,041–0,052 do PE da Daikin), então precisa de espessura menor para o mesmo efeito (A).
4. Uso externo: AF/Armaflex "should be painted with Armafinish 99", em duas ou mais demãos (ficha p.2, A). PE e elastomérico expostos ao UV degradam. Fita de PVC de acabamento é prática de mercado (C).

### 3.2 Espessura mínima: o que os manuais dizem

| Fonte | Exigência | Conf. |
|---|---|---|
| Daikin VRV (EDUS371705A-N, US) p.96; Daikin RXYTQ p.12; Daikin VRV 5 PT p.33 | **≤ 30 °C e 75–80% UR → 15 mm; > 30 °C e ≥ 80% UR → 20 mm** (o PDF americano tem trecho com fonte corrompida; a leitura bate com as versões PT e RXYTQ) | A |
| Daikin split R-32 FTKF/FTXF p.13 | **≥ 10 mm** (13/32"), líquido e gás isolados separadamente | A |
| LG Multi V 5 (US) p.103 | Tabela 47 de espessura mínima EPDM por local condicionado ou não (valores não extraíveis: são imagem/fonte embutida); evaporadoras em ambiente com ponto de orvalho > 73 °F (22,8 °C): **+3/8" (9,5 mm) de EPDM adicional**; **"Do not insulate gas and liquid pipes together"** | A (valores da tabela = lacuna) |
| DER-ES caderno 1610 (10/2025) | Elastomérico **9 mm** para todos os Ø (1/4" a 1.1/8") | B |
| Midea All Easy p.21 | "borracha de neoprene tubular" + fita de acabamento, sem espessura | A |
| NBR 16401-1 | **Item e valores não confirmados** nesta pesquisa (a norma é paga) | lacuna |

**Cálculo de condensação próprio (C)**: espessura mínima para que a superfície do isolante fique ≥ ponto de orvalho, com fluido a 5 °C, λ = 0,036, sem resistência interna (conservador). h = 9 W/m²K (ar em movimento) e, entre parênteses, h = 6 (ar parado, forro/shaft):

| Cenário (ar) | T orvalho | 1/4" | 3/8" | 1/2" | 5/8" | 3/4" | 7/8" | 1.1/8" |
|---|---|---|---|---|---|---|---|---|
| 32 °C / 70% | 25,8 °C | 7,8 (10,7) | 8,5 (11,7) | 9,0 (12,4) | 9,4 (13,0) | 9,8 (13,5) | 10,0 (14,0) | 10,5 (14,6) |
| 30 °C / 75% | 25,1 | 9,0 (12,3) | 9,9 (13,5) | 10,5 (14,4) | 11,0 (15,1) | 11,4 (15,7) | 11,7 (16,2) | 12,2 (17,0) |
| 30 °C / 80% | 26,2 | 11,4 (15,6) | 12,5 (17,1) | 13,3 (18,2) | 14,0 (19,2) | 14,5 (19,9) | 14,9 (20,6) | 15,7 (21,7) |
| 27 °C / 85% | 24,3 | 13,7 (18,7) | 15,0 (20,6) | 16,0 (22,0) | 16,8 (23,1) | 17,5 (24,0) | 18,1 (24,9) | 19,0 (26,3) |
| 30 °C / 85% | 27,2 | 15,0 (20,5) | 16,5 (22,5) | 17,6 (24,1) | 18,5 (25,3) | 19,2 (26,4) | 19,9 (27,3) | 20,9 (28,8) |

Script: `$MVC_BIBLIOTECA/hvac/scripts-c4/cond.py`.
Leitura (C):
1. O cálculo reproduz a regra Daikin (15 mm a 75–80% UR; 20 mm acima disso).
2. **9 mm só fecha conta com ar ≤ 30 °C / 75% e ventilado.** Em forro, shaft fechado ou varanda técnica úmida, 9 mm é marginal.
3. Florianópolis/São José/Palhoça (litoral, UR alta) é mais crítico que São Paulo. Dados climáticos de projeto não foram levantados aqui; ver dossiê de normas/projeto.
4. Em split com dispositivo de expansão na condensadora, a "linha de líquido" passa fria (bifásica) no modo refrigeração. Por isso todos os manuais mandam isolar as duas linhas (inferência C; a obrigação de isolar ambas é A).

### 3.3 Ø interno do isolante por Ø do cobre

| Cobre | Daikin R-32 split (ID do isolante) p.13 (A) | Armacell AF, ficha métrica: faixa de ID e código (A para a tabela; o casamento com polegada é C) |
|---|---|---|
| 1/4" 6,35 | 8–10 mm | 7,0–8,5 (AF-x-006) |
| 3/8" 9,52 | 12–14 mm | 11,0–12,5 (AF-x-010) |
| 1/2" 12,70 | 14–16 mm | 13,0–14,5 (AF-x-012) |
| 5/8" 15,88 | 16–20 mm | 16,0–17,5 (AF-x-015) |
| 3/4" 19,05 | 20–24 mm | 19,0–20,5 (AF-x-018), justo; preferir AF-x-022 |
| 7/8" 22,22 | — | 23,0–24,5 (AF-x-022) |
| 1.1/8" 28,58 | — | 29,0–30,5 (AF-x-028) |
| 1.3/8" 34,92 | — | 36,0–38,0 (AF-x-035) |
| 1.5/8" 41,28 | — | 43,5–45,5 (AF-x-042) |

Espessuras médias Armacell AF por série: AF1 7–10 mm; AF2 9,5–16; AF3 12,5–19; AF4 15,5–25 (crescem com o Ø). Tolerância ±1,0 mm (AF1/AF2); barra de **2 m**, comprimento ±1,5% (p.3). No varejo BR o tubo é vendido como "Ø do cobre × espessura" (ex.: "3/8 × 9 mm"). Na planilha, descrever pelo Ø do cobre, a espessura e o comprimento da barra.

### 3.4 Regras de montagem

- Isolar líquido e gás **separadamente** (LG Multi V 5 p.103; Daikin split p.13). Juntos, o tubo quente aquece o frio, com perda de capacidade e risco de vazamento por variação térmica, segundo a LG (A).
- Isolar 100% das conexões e kits de derivação; vedar as pontas; fita de vinil nas curvas (Daikin VRV 5 p.33, A).
- Isolar só depois do teste de estanqueidade e do vácuo (Daikin VRV p.96; Elgin para o dreno p.12, A).
- Não esmagar o isolante nos suportes (DER-ES, B). Abraçadeira sobre o isolante pede proteção ou berço. Detalhe de suporte fica com outro tema.

---

## 4. Dreno

### 4.1 Material e diâmetro

| Fonte | Especificação | Conf. |
|---|---|---|
| Midea All Easy (hi-wall) p.6 | Linha de drenagem **≥ 19,05 mm (3/4")** | A |
| Midea cassete 4 vias 18–22k p.26 | Tubo de **polietileno** com Ø ext. 25 a 39 mm (conforme modelo); orifício de drenagem 25,4 mm (1") | A |
| Midea cassete 1 via | Orifício de drenagem 13,0 mm (1/2") | A |
| Carrier cassete 40KVCB p.19 | Tubo PE Ø ext. 37–39 mm / Ø int. 32 mm; dreno 32 mm | A |
| Daikin split R-32 p.12 | Mangueira comercial com Ø interno **5/8" (16 mm)** | A |
| LG split R-32 (NA) p.14 | Embutido: mangueira entra **> 50 mm** no tubo de PVC (VP-30) | A |
| SINAPI CT Drenagem de AC (07/2024) | Composições de **PVC soldável água fria (NBR 5648) DE 20, 25 e 32 mm** + joelho 90°/45°, luva, tê; vale para hi-wall, piso-teto, cassete, dutado e splitão. Coeficiente do tubo = **1,0549 m/m** (perda ≈ 5,5%) | A (p.5–7) |
| Projeto público (GO-SSP) | Dreno de AC em PVC 25, 40 e 50 mm, declividade 1–2% anotada | B (goias.gov.br/…/projeto-5.pdf) |

### 4.2 Declividade e fixação

| Fonte | Valor | Conf. |
|---|---|---|
| LG cassete BR 2023 p.23; LG AMNW (BR) p.10 | **1/50 a 1/100 (2% a 1%)**; sem trechos para cima; suportes a cada 1–1,5 m; ≤ 300 mm entre unidade e 1º suporte | A |
| Carrier cassete 40KVCB p.20; Midea cassete p.26 | **≈ 2°** (≈ 3,5%); suporte a cada 1,0–1,5 m; sem "barrigas" | A |
| NBR 8160:1999 item 4.2.3.2 (esgoto, como analogia) | Recomenda 2% para DN ≤ 75 e 1% para DN ≥ 100 | A (cópia não oficial: masterhousesolucoes.com.br/download/NBR_8160.pdf, p.4) |
| Springer Midea 33k p.13 | Furo de parede com a ponta externa **5–10 mm mais baixa** que a interna; luva de **PVC Ø 75 mm** na parede | A |

Regra prática para levantamento (C): adotar ≥ 1%, sendo 2% o desejável, no ramal. O desnível acumulado limita o comprimento horizontal antes da prumada: 1% em 5 m = 5 cm, que tem de caber entre o forro e a laje.

### 4.3 Sifão

| Situação | Exigência | Fonte | Conf. |
|---|---|---|---|
| Descarga em esgoto | Sifão com profundidade ≥ 50 mm "para evitar que o mau cheiro entre" | carrier-cassete-40KVCB p.20 | A |
| Desconector em esgoto (geral) | Fecho hídrico ≥ 0,05 m (NBR 8160:1999, 5.1.1.1 a) | nbr8160-1999-copia.pdf p.15 | A |
| Hi-wall Midea | p.6: "sifão logo após a saída… preencher com água na partida"; p.12: figura "Não faça um sifão diretamente após a saída da unidade" e "não coloque a saída na rede de esgoto". **O manual se contradiz** | midea-alleasypro p.6 e p.12 | A (contradição) |
| Dutado / unidade com bandeja em pressão negativa | Sifão obrigatório para vencer a sucção do ventilador. **Nenhum manual de dutado foi lido aqui** | — | C / lacuna |

### 4.4 Bomba de dreno

| Fonte | Dado | Conf. |
|---|---|---|
| LG cassete BR 2023 p.23–24 | Bomba incorporada; elevação **até 700 mm**; tubo de elevação a ≤ 300 mm da unidade; "encaminhamento para cima não autorizado" após o ponto alto | A |
| Carrier cassete 40KVCB p.20 | Tubo de elevação a **≤ 750 mm do teto** e **< 300 mm da unidade** | A |
| Elgin hi-wall p.12 | Para drenar para cima: "mini bomba de remoção de condensados Elgin" | A |
| Aspen, Sauermann (mini bombas de terceiros) | **Sem ficha lida** | lacuna |

### 4.5 Prumada coletiva e destino

| Item | Dado | Fonte | Conf. |
|---|---|---|---|
| Separação esgoto × pluvial | Esgoto sanitário deve ser **separador absoluto** do pluvial (NBR 8160:1999, 4.1.3.1). A NBR 8160 **não trata explicitamente de condensado de AC** (busca no texto por "condens" retorna zero) | nbr8160-1999-copia.pdf p.4 | A |
| NBR 8160 vigência | Edição 1999; confirmações 2013, 2017, 05/2022 (Target) | target.com.br/…/27469 | B |
| NBR 10844 vigência | Edição 12/1989; confirmações 05/2014, 11/2018, 11/2023; vigente | normas.com.br/…/5624 | B |
| Prática de projeto | Spec da SES-SP: drenos com descarga livre em piso externo, ralo de banheiro, caixa de passagem ou calha. AEDB: preferir ponto pluvial e evitar ralo/esgoto por causa do odor | saude.sp.gov.br/…/hvp_mde_hd_pb_r0.pdf; aedb.br/…/286228.pdf | B |
| Vários equipamentos no mesmo tubo | A saída da evaporadora mais distante deve ficar mais alta que as demais (A > B); a Carrier **recomenda drenos individuais** | carrier-cassete-40KVCB p.21 | A |
| Ø usual de prumada | 40–50 mm em projeto público (GO); SINAPI vai até 32 mm em ramal. **Critério de dimensionamento normativo não encontrado** | goias.gov.br/…/projeto-5.pdf | B / lacuna |

### 4.6 Isolamento do dreno

- Elgin p.12: toda extensão da mangueira deve ser isolada; isolar e fixar só depois do teste de vazamento; obrigatório em instalação embutida (A).
- LG cassete BR p.23: "espuma de polietileno de espessura superior a 8 mm"; p.24: "5 mm ou mais". Contradição interna (A).
- LG R-32 (NA) p.14: trecho interno > 300 mm com isolamento > 7 mm (A).
- Otto Rezende (VRF): 5 mm, principalmente acima de forro (B).

### 4.7 Vazão de condensado (ordem de grandeza)

| Base | L/h por TR | Conf. |
|---|---|---|
| Limite físico (toda a carga latente: 12.000 BTU/h ÷ ~1.060 BTU/lb) | ≈ 5,1 (teto teórico) | C (cálculo) |
| Regra para grandes edifícios: 0,1–0,3 gal/h por TR | 0,38–1,14 | B (repository.iit.edu/islandora/object/islandora%3A14880) |
| Estudo BR, 60.000 BTU/h (software) | ≈ 1,6 | C (repositorio.animaeducacao.com.br/handle/ANIMA/30374) |
| Medição BR, 9.000 BTU/h | ≈ 2,0 | C (periodicos.iesp.edu.br/campodosaber/article/view/136/113) |

Para dreno, o Ø é ditado por manutenção e entupimento, não por vazão: 1 L/h é desprezível hidraulicamente. Usar a vazão só para reaproveitamento ou para verificar bomba (C).

---

## 6. Infraestrutura "seca" de espera (residencial)

### 6.1 O que costuma ser entregue

| Componente | Especificação de referência | Fonte | Conf. |
|---|---|---|---|
| Linha de cobre embutida (líquido + gás), isolada | Flexível 1/32" com elastomérico 9 mm, medição por metro executado (DER-ES). **Atenção ao 5/8" e 3/4"** (ver 2.2) | der-es-1610-climatizacao.pdf p.1–2 | B |
| Caixa de espera / passagem plástica | SINAPI 44830: **29 × 14 × 6 cm**, com entrada de dreno e saída roscada esq./dir. (insumo inativo/sem custo); composição 104325 | sinapi-CT-drenagem-ar-condicionado.pdf p.37; orcamentor.com/insumo/44830 | A/B |
| Marcas no varejo | Polar (CPP 10, "POP MAX 2 em 1"), Joinsul; tipo "T" 7.000–18.000 BTU com rosca de dreno 3/4" | webarcondicionado.com.br/voce-conhece-as-caixas-de-passagem-para-ar-condicionado-split; listagens de varejo | C |
| Dreno embutido | PVC soldável 20/25/32 mm (SINAPI 89865, 104315, 104316) | sinapi-CT… p.7, 17, 19 | A |
| Luva de passagem na parede | PVC Ø 75 mm, caimento 5–10 mm para fora | springermidea-33k p.13 | A |
| Ponto elétrico / interligação | Fica com o tema elétrico. **Esquecer o cabo de interligação ou a tubulação seca para ele é falha recorrente** (C) | — | C |

### 6.2 Regras de fabricante que condicionam a infra embutida (R-32)

1. **Juntas flare e conectores mecânicos reutilizáveis devem ficar acessíveis para manutenção** (Daikin split R-32 p.13; LG BR cassete p.6). Daí: a emenda flare na caixa de espera não pode ficar sob reboco ou revestimento, e a caixa precisa de tampa removível. No trecho embutido só cabem juntas brasadas (permanentes) (A + inferência C).
2. Junta flare refeita em ambiente interno deve ser reabocardada (Daikin p.13; LG BR p.8) (A).
3. "Pipe work shall… not be installed in an unventilated space" (Daikin split R-32 p.13). Embutir em parede e forro é prática corrente, mas **a compatibilidade dessa frase com shaft fechado ou embutido não foi esclarecida**. Ver IEC 60335-2-40 no dossiê de normas (A para a frase; lacuna para a interpretação).
4. "Never use piping which has been used for previous installations" (Daikin p.12; VRV 5 p.5). A infra seca é tubo novo e não viola isso, mas tem de chegar limpa, seca e tampada até a instalação (A + C).
5. A espessura do cobre e as faixas de Ø precisam ser compatíveis com o equipamento que o comprador vai escolher depois. A infra seca obriga a escolher o pior caso: parede 1,0 mm em 5/8" e o maior Ø de sucção da faixa de capacidade (C).

### 6.3 Teste e selagem com N2 (infra seca)

- **Não encontrei procedimento publicado por construtora ou fabricante específico para infra seca** (lacuna; o orçamento de busca esgotou).
- Referências de pressão disponíveis: 200 psi (Elgin, split R-32, A); máx. 550 psig (Midea, A); 580 psig/24 h para VRF (Otto Rezende, B); nunca acima de 4,0 MPa (Daikin, A).
- Procedimento recomendado (C, síntese desta pesquisa):
  1. Brasar com N2 passante.
  2. Testar a 200–300 psig (≈ 1,4–2,1 MPa) por 24 h, registrando pressão e temperatura e aplicando ~1,5 psig/°C (B).
  3. Despressurizar a um valor de "selo" e fechar as pontas com tampão brasado ou porca flare cega com válvula Schrader.
  4. Etiquetar data e pressão. Na vistoria de entrega, a pressão residual > 0 prova que a linha não foi aberta nem furada.
- Não deixar a pressão de selo perto da PS de componentes. A linha seca não tem componente, mas a fiação e o reboco em volta não toleram reparo (C).

### 6.4 Problemas recorrentes (C: experiência de mercado/inferência, sem fonte sistemática)

| Problema | Consequência | Como pegar na análise de projeto / vistoria |
|---|---|---|
| Cobre 1/32" em 5/8" e 3/4" | Fora do mínimo de Daikin/LG/Mitsubishi | Especificação no memorial/prancha; NF |
| Isolamento 9 mm em forro/shaft úmido, ou PE comum | Gotejamento em forro, mofo | Espessura e material no memorial (ver 3.2) |
| Linha de gás e de líquido no mesmo isolante | Perda de capacidade; LG proíbe | Detalhe típico |
| Tubo amassado ou ovalizado na passagem por laje/viga | Restrição, perda de carga | Teste de N2 não detecta; inspeção visual e escoamento de N2 |
| Pontas abertas na obra (umidade, entulho) | Contaminação; vácuo não fecha | Exigir tampão e pressão de selo |
| Dreno sem caimento, com "barriga" ou contrapendente | Retorno e transbordo | Cotas do dreno no corte; mín. 1% |
| Dreno ligado ao esgoto sem fecho hídrico | Odor | Detalhe do sifão ≥ 50 mm |
| Caixa de espera em posição errada (lado, altura, conflito com móvel ou cortina) | Retrabalho; tubo aparente | Compatibilizar com o layout e a altura da evaporadora |
| Flare dentro da parede | Viola a regra de acessibilidade R-32 | Detalhe da caixa de espera |
| Ø da infra menor que o do equipamento instalado depois | Adaptador ou redução, perda de capacidade | Definir faixa de BTU por ambiente no memorial |
| Falta tubulação para o cabo de interligação ou o ponto elétrico | Cabo aparente | Prancha elétrica × prancha de AC |

### 6.5 Responsabilidade e documentação
- Memorial de incorporação e memorial descritivo definem o escopo entregue. A NBR 15575 (desempenho) pode ser invocada para estanqueidade e durabilidade. **Nada disso foi pesquisado ou confirmado aqui** (lacuna).

---

## Lacunas (deste fork)
1. Conteúdo da NBR 7541:2004 (tabela de espessuras e tolerâncias) e situação oficial no abntcatalogo, que estava inacessível. O aviso de "cancelada" nas páginas de revendedor contradiz o "vigente".
2. Catálogo BR de tubo de cobre com kg/m (Termomecanica, Eluma, Paranapanema, Cobresul): não foi obtido (Cobresul bloqueia com desafio JS; Wieland deu 404). A tabela de kg/m é cálculo validado em 4 pontos.
3. Comprimento comercial de barra rígida no BR, oferta de LWC, e se o mercado vende parede 1/16" (1,59 mm) em refrigeração.
4. NBR 16401-1: o que exige de isolamento de linha frigorígena (item e valor).
5. Valores da Tabela 47 da LG Multi V 5 (graficamente embutidos).
6. Catálogos Epex e K-Flex BR; ficha de PE expandido nacional (temperatura máxima).
7. Fichas de bombas de dreno (Aspen, Sauermann) e manual de dutado (sifão em pressão negativa).
8. Procedimento formal de construtora ou fabricante para teste e selagem de infra seca; papel da NBR 15575 e do memorial de incorporação.
9. Juntas por prensagem (Zoomlock/Lokring) no BR: catálogo e aceitação por fabricante de split/VRF.
10. Critério normativo para dimensionar a prumada coletiva de condensado.
