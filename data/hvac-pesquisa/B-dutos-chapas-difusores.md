> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Distribuição de ar em dutos (Brasil): levantamento com fontes

## Antes de usar

- **Texto da NBR 16401-1:2008.** O texto publicado não estava acessível. Li o **Projeto ABNT/CB-55 55.002.03-001/1, de julho de 2008**: item 10.3, Anexo B, Tabelas B.8 a B.10 e Figura B.3. Ele aparece em imagem numa palestra da SMACNA Brasil (S1). Nesse projeto, duas tabelas diferentes se chamam "B.9", e a numeração da versão publicada **não está confirmada**. Confiança A−: texto primário, mas de projeto de norma.
- **Cota de buscas.** A cota de buscas da sessão (200, compartilhada entre os agentes) acabou no meio do trabalho. Os itens 7, 8 e 9 ficaram mais fracos: NBR 10152, UL 555, EN 1366, NFPA 90A e alcance de difusores.
- **Escala de confiança.**
  - A = fonte primária lida.
  - B = fonte secundária confiável.
  - C = blog, fórum, resumo de busca ou cálculo/inferência meu.

## Fontes

| Código | Documento | URL |
|---|---|---|
| S1 | Palestra SMACNA Brasil / Instituto de Engenharia 2023 (slides 33, 36–41 e "Limites de Vazamento") | https://www.institutodeengenharia.org.br/site/wp-content/uploads/2023/11/SMACNA_INST_ENG_2023_-_DUTOS_PARA_DISTRIBUICAO_DE_AR.pdf |
| S2 | Prancha HVAC DT-02 da SES-SP | https://www.saude.sp.gov.br/resources/ses/perfil/cidadao/licitacoes-cga/chm_amb_pb_hvac_r00-dt-02.pdf |
| S3 | Prancha AME da SES-SP | https://ses.saude.sp.gov.br/resources/ses/perfil/cidadao/licitacoes-cga/pmr-ame-cli-pe-023-r01-layout1.pdf |
| S4 | Especificação HVAC da UFG (Anexo V, 2016) | https://files.cercomp.ufg.br/weby/up/124/o/ANEXO_V_-_ESPECIFICACAO_-_HVAC.pdf |
| S5 | Monografia UFMG de M. S. Monteiro (pp. 5–7 e 17); transcreve tabelas atribuídas à NBR 16401 | https://repositorio.ufmg.br/bitstream/1843/50922/1/MARCELO%20SILVA%20MONTEIRO.pdf |
| S6 | Monografia UFMG de Murillo (p. 37, Fig. 2.33, "transcrita da NBR 6401") | https://repositorio.ufmg.br/bitstream/1843/41856/1/Monografia%20Murillo%20%28Vers%c3%a3o%20Final%29.pdf |
| S7 | SMACNA HVAC Duct Construction Standards – Metal & Flexible, 2ª ed., 1995 (texto integral) | https://law.resource.org/pub/us/cfr/ibr/005/smacna.duct.1995.html |
| S8 | SINAPI via Orçamentor: insumos 11051, 43106, 11049, 43668, 11046, 11027, 11061, 11026; composições 98325, 98326, 98327, 98335 | https://orcamentor.com/insumo/11051/ e https://orcamentor.com/composicao/98325/ (as demais seguem o mesmo padrão) |
| S9 | IT 09/2025 do CBPMESP (cópia hospedada no CBMRS) | https://www.bombeiros.rs.gov.br/upload/arquivos/202503/25170826-it-09-25-compartimentacao-horizontal-e-compartimentacao-vertical.pdf |
| S10 | Ficha técnica Isover Climaver Neto (ago/2026) | https://www.isover.es/documents/fichas-tecnicas/ft-climaver-neto-pt.pdf |
| S11 | Kingspan KoolDuct, submittal | https://refripartes.com/uploads/Kool%20Duct%20Submittal%20Sheet.pdf |
| S12 | Kingspan Isoeste PIR-ALU, manual de instalação | https://downloads.kingspan-isoeste.com.br/Manuais/Kingspan-Isoeste-PIR-ALU-Manual-de-Instala%C3%A7%C3%A3o-PT-BR.pdf |
| S13 | AECweb: Isoflex e Climaver BR | https://www.aecweb.com.br/produto/isoflex/55818 e https://www.aecweb.com.br/produto/sistema-de-dutos-leves-climaver/19729 |
| S14 | CONEM 2010 (UNESP) | https://www.abcm.org.br/anais/conem/2010/PDF/CON10-1998.pdf |
| S15 | EngineeringToolbox | https://www.engineeringtoolbox.com/sizing-ducts-d_207.html, https://www.engineeringtoolbox.com/duct-velocity-d_928.html e https://www.engineeringtoolbox.com/nc-noise-criterion-d_725.html |
| S16 | PNNL BASC | https://basc.pnnl.gov/resource-guides/no-kinks-or-sharp-bends-flex-duct-installation |
| S17 | Memorial de hospital da SES-SP | https://www.saude.sp.gov.br/resources/ses/perfil/cidadao/licitacoes-cga/20010-pl-mem-u09-00.pdf |

---

## 1. Bitola × dimensão; classes de pressão e de vazamento

### 1a. NBR 16401-1 (projeto jul/2008)

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| 10.3.1.1 – material | Chapa de aço galvanizada **grau B**, zinco **250 g/m²**, conforme NBR 7008. Outros metais ficam a critério do projetista. | S1 slide 33 | A− |
| 10.3.1.2 a 10.3.1.4 | A Seção 10 vale para condicionamento e ventilação geral. Ar com gordura segue a **NBR 14518**. Exaustão de fumaça e processos industriais seguem normas específicas. | S1 slide 33 | A− |
| Espessura, juntas, reforços e suportes | Pelo **Anexo B da NBR 16401-1**. Fora do anexo, usar SMACNA. | S4 §4.2.5 | B |

#### Tabela B.8 — retangular, junta TDC, classe ±250 Pa

Referência: SMACNA 2-9M e 2-16M. Chapa ou bobina de 1,20 m, juntas a cada 1,20 m. Fonte S1 slide 40, confiança A−.

| Lado maior (mm) | Parede (mm) | Reforço da junta |
|---|---|---|
| até 900 | **0,55** | N/R |
| 901–1200 | **0,70** | N/R |
| 1201–1500 | **0,85** | N/R |
| 1501–1800 | **0,85** | TRjt ou (2E) |

- **Com reforço a cada 0,60 m:** 0,55 mm até 1200 mm; 0,70 mm de 1201 a 1500; 0,85 mm de 1501 a 1800.
- **Com bobina de 1,50 m:** 0,55 mm até 750; 0,70 de 751 a 1000; 0,85 de 1001 a 1500; **1,31 mm** de 1501 a 1800.
- **Erros de digitação no original:** a linha "491 a 450" deveria ser 401 a 450. No bloco da bobina de 1,50 m, o cabeçalho diz "juntas a 1,20 m".

#### Tabela B.9 — retangular, junta TDC, classe ±500 Pa

Referência: SMACNA 2-10M e 2-17M. Bobina de 1,20 m, juntas a 1,20 m. Fonte S1 slide 41, confiança A−.

| Lado maior (mm) | Parede (mm) | Reforço da junta |
|---|---|---|
| até 700 | 0,55 | N/R |
| 701–900 | 0,70 | N/R |
| 901–1000 | 0,85 | N/R |
| 1001–1200 | 0,85 | TRjt ou (2C) |
| 1201–1800 | 1,00 | TRjt ou (2E/2H) |

- **Legenda:** TRjt = tirante no centro da junta, a 25 mm dela. TRpn = tirante no centro do painel. C a H = classes de reforço.
- A Tabela B.2 (tirantes) **não foi acessada**.

#### Tabela "B.9" (segunda tabela com esse número) — circular sem reforço

Referência: SMACNA 3-5M, 3-6M e 3-10M. Vale até +2500 Pa e −500 Pa. Fonte S1 slide 36, confiança A−.

| Diâmetro (mm) | Emenda longitudinal, +2500 Pa | Emenda espiral, +2500 Pa | Emenda longitudinal, −500 Pa | Emenda espiral, −500 Pa |
|---|---|---|---|---|
| 100–350 | 0,48 | 0,48 | 0,48 / 0,55 / 0,70 | 0,48 |
| 400–450 | 0,55 | 0,55 | 0,70 / 0,85 | 0,55 / 0,70 |
| 500–600 | 0,70 | 0,55 | 0,85 / 1,00 | 0,70 / 0,85 |
| 750–1000 | 0,85 | 0,70 | 1,31 / 1,61 | 1,00 / 1,31 |
| 1200–1500 | 1,00 | 0,85 | — | 1,61 |
| 1650–1800 | 1,31 | 0,85 / 1,00 | — | — |

Quando a célula traz vários valores, eles valem em ordem crescente de diâmetro dentro da faixa.

#### Tabela B.10 — oval, até +2500 Pa

Fonte S1 slide 37, confiança A−.

- **Emenda longitudinal:** 1,00 mm até 900; 1,31 mm de 1000 a 1500; 1,61 mm a partir de 1650.
- **Emenda espiral:** 0,70 a 1,31 mm.
- **Notas da tabela:**
  - flecha da parede ≤ 19 mm e do reforço ≤ 6,4 mm;
  - o duto deve suportar **1,5 × a classe de pressão**;
  - flecha à pressão atmosférica ≤ 6,4 mm em parede ≤ 900 mm, e ≤ 13 mm acima disso.

#### Figura B.3 — flange TDC

Fonte S1 slides 38–39, confiança A−.

- H = 35 mm.
- Grampos com espessura mínima de **0,85 mm** e comprimento mínimo de **152 mm**. Começam a 25 mm do canto, a cada **150 mm** no máximo.
- Cantos de **1,61 mm**, com parafuso de 9,5 mm.
- T24 não equivale a TDC.

### 1b. Tabela "clássica" brasileira (baixa pressão)

| Bitola | Circular (cm) | Retangular, lado maior (cm) | Fonte | Conf. |
|---|---|---|---|---|
| #26 | ilegível; inferido "até 45" | **até 30** | S2 (linha coberta por outro texto); SINAPI 98325 | B |
| #24 | 46–75 | **31–75** | S2; SINAPI 98335 | B |
| #22 | 76–115 | **76–140** | S2; SINAPI 98327 | B |
| #20 | 116–150 | **141–210** | S2 | B |
| #18 | 151–230 | **211–300** | S2 | B |

- Faixa de uso indicada: até **50 mmCA** (≈ 490 Pa) e até **10 m/s** (S2, B).
- **Os números do pedido estão confirmados.** Acima de 210 cm, a tabela dá #18 apenas até 300 cm.
- A atribuição à antiga NBR 6401:1980 e o número da tabela **não estão confirmados**.
- **Divergência:** a NBR 16401-1 (B.8, ±250 Pa) aceita **0,55 mm (≈ #26) até 900 mm**. A tabela clássica pede #24 a partir de 31 cm, o que dá mais chapa entre 31 e 90 cm (C).

### 1c. Classes de pressão e de vazamento

| Item | Valor | Unidade | Fonte | Conf. |
|---|---|---|---|---|
| Classes de pressão NBR 16401 | 125 / 250 / 500 / 750 / 1000 / 1500 / 2500. A S5 tem um erro de digitação ("250 até 5000"). | Pa | S5 Tab. 2.1 | B |
| Classes SMACNA | ½" a 10" w.g. Sem especificação: 250 Pa. A montante de caixas VAV: 500 Pa. | Pa | S7 §1.3 | A |
| CL máxima NBR 16401 | No ambiente: **17**. Sob o forro: **17**. Fora do ambiente condicionado: **8**. Outra zona: **34**. Filtragem fina: **8**. Área estéril ou UR < 45 %: **4**. | — | S5 Tab. 2.2 | B |
| Amostragem para ensaio | 20–30 % nos quatro primeiros casos; 50 % com filtragem fina; 100 % em área estéril | % da superfície | S5 | B |
| Fórmula | CL = 1000·Q/ΔP^0,65, com Q em L/s·m² | — | S5 | B |
| CL 17 (cálculo meu) | 0,62 a 250 Pa; 0,97 a 500 Pa | L/s·m² | cálculo | C |
| Equivalência (cálculo meu) | CL 4 / 8 / 17 / 34 (SI) ≈ SMACNA 3 / 6 / 12 / 24 (unidades americanas) | — | cálculo | C |
| Fórmulas SMACNA no SI | F = 0,0672·P^0,65 (CL48); 0,0336 (CL24); 0,0168 (CL12); 0,0084 (CL6); 0,0042 (CL3) | L/s·m² | S1 | B |
| Selagem SMACNA (Tab. 1-2) | A: ≥ 1000 Pa, juntas + costuras + penetrações. B: 750 Pa, juntas + costuras. C: 500 Pa, juntas transversais. Para 125/250 Pa, a classe C é recomendada. | Pa | S7 | A |
| Especificação típica brasileira | Classe 500. Vazamento pela NBR 16401-1. Ensaio a critério da fiscalização, pelo SMACNA Leakage Test Manual. | — | S4 §4.2.3 | B |
| Vazamento em rede mal executada | de 25 a mais de 30 | % da vazão | S1 | B |
| Custo de ensaio | 1.500–3.000 por seção; 2 seções para 30.000 m³/h | R$ | S1 | B |

---

## 2. Peso e espessura da chapa por bitola

**Não achei tabela de fabricante ou distribuidor** (ArcelorMittal, CSN, Usiminas, Gerdau). A NBR 7008 não foi acessada. As colunas abaixo vêm de três fontes:

- **SINAPI** (S8, confiança B): mm / kg/m².
- **SMACNA A.1, galvanizada GSG (ASTM A653)** (S7, confiança A): nominal em mm, entre parênteses o mínimo em mm, e kg/m².
- **SMACNA A.2, chapa preta MSG** (S7, confiança A): mm / kg/m².
- **Prancha SES-SP** (S2, confiança B): espessura USS em mm / kg/m² simples / kg/m² galvanizada.

| Bitola | SINAPI | SMACNA A.1 GSG | SMACNA A.2 MSG | SES-SP |
|---|---|---|---|---|
| #28 | não encontrado (manual de telha: 0,43 mm, C) | 0,475 (0,395) / 3,81 | 0,378 / 3,05 | — |
| #26 | **0,50 / 4,00** | 0,551 (0,471) / 4,42 | 0,455 / 3,66 | 0,48 / 3,66 / 4,43 |
| #24 | **0,64 / 5,12** | 0,701 (0,601) / 5,64 | 0,607 / 4,88 | 0,64 / 4,88 / 5,65 |
| #22 | **0,80 / 6,40** | 0,853 (0,753) / 6,86 | 0,759 / 6,10 | 0,79 / 6,11 / 6,67 |
| #20 | **0,95 / 7,60** | 1,006 (0,906) / 8,08 | 0,912 / 7,23 | 0,95 / 7,52 / 8,09 |
| #18 | **1,25 / 10,00** | 1,311 (1,181) / 10,52 | 1,214 / 9,76 | 1,27 / 9,77 / 10,53 |
| #16 | **1,55 / 12,40** | 1,613 (1,463) / 12,96 | 1,519 / 12,21 | 1,59 / 12,21 / 12,97 |

- O SINAPI usa a regra de **8,0 kg/m² por mm**. Também lista #30 (0,35 mm / 2,80 kg/m²), #19 (1,11 / 8,88) e #14 (1,95 / 15,60).
- **GSG ≠ MSG:** a #26 GSG tem 0,551 mm; a #26 MSG tem 0,455 mm. A tabela da SES-SP mistura espessura USS com peso galvanizado GSG.
- As espessuras em mm da NBR 16401-1 são os nominais GSG da SMACNA, não os 0,50 / 0,65 / 0,80 mm do comércio brasileiro (C).

---

## 3. Dimensionamento e velocidades

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Método | Fricção constante "conforme NBR 16401-1", com máximo de **1,3 Pa/m** (≈ 0,16 in.wg/100 ft) | S4 §4.1 | B |
| Faixa ASHRAE 2001 | **0,7–5 Pa/m** (para 0,02–7 m³/s) | S14 | B |
| Baixa/média pressão | 0,1–0,2 in.wg/100 ft (≈ 0,82–1,63 Pa/m), a 8–10 m/s | S15 | C |
| Conversão | 0,1 in.wg/100 ft = **0,816 Pa/m** | cálculo | — |
| Veias defletoras | até **7,5 m/s**; chapa da veia ≥ chapa do joelho | S3; S2 | B |
| Recuperação estática / método da velocidade | Só descrição qualitativa, sem valores normativos | S5, S14 | B |

### NBR 6401:1980 (cancelada)

Fonte S6, confiança B. Valores em m/s, na ordem residências / edifícios públicos / industriais.

| Trecho | Recomendada | Máxima |
|---|---|---|
| Tomada de ar exterior | 2,50 / 2,50 / 2,50 | 4,00 / 4,50 / 6,00 |
| Serpentina de resfriamento | 2,25 / 2,50 / 3,00 | 2,25 / 2,50 / 3,60 |
| Descarga do ventilador | 5–8 / 6,5–10 / 8–12 | 8,5 / 11 / 14 |
| Dutos principais | 3,5–4,5 / 5–6,5 / 6–9 | 6 / 8 / 10 |
| Ramais horizontais | 3,0 / 3–4,5 / 4–5 | 5 / 6,5 / 9 |
| Ramais verticais | 2,5 / 3–3,5 / 4 | 4 / 6 / 8 |

### Manual Carrier — velocidades máximas

Fonte S5 Tab. 2.4, confiança B; o número da tabela no Carrier não está confirmado. Valores em m/s, na ordem principal de insuflamento / principal de retorno / ramal de insuflamento / ramal de retorno.

| Aplicação | Velocidades (m/s) |
|---|---|
| Residências | 5 / 4 / 3 / 3 |
| Apartamentos, hotéis, hospitais | 7,5 / 6,5 / 6 / 5 |
| Escritórios privados, bibliotecas | 10 / 7,5 / 8 / 6 |
| Cinemas, teatros | 6,5 / 5,5 / 5 / 4 |
| Escritórios gerais, bancos, comércio | 10 / 7,5 / 8 / 6 |
| Indústria | 15 / 9 / 11 / 7,5 |

- O EngineeringToolbox coincide com a Carrier (S15, C). Exemplos: residência 1000/800 fpm no principal e 600/600 fpm no ramal; escritório 2000/1500 e 1600/1200 fpm; indústria 3000/1800 e 2200/1500 fpm.
- A S5 chama essa tabela de "mínimas" e a atribui à NBR 16401, mas ela vem do Carrier.
- **Não confirmado:** se a NBR 16401-1 tem tabela de velocidades, e a tabela ASHRAE de velocidade por RC/NC.

---

## 4. Painel pré-isolado

| Produto | Pressão | Velocidade | Espessura | Fogo | Fonte | Conf. |
|---|---|---|---|---|---|---|
| **Regra NBR 16401 para duto fibroso** | proibido acima de **500 Pa** | proibido acima de **14 m/s** | — | — | S5 p. 7 | B |
| Isover Climaver Neto (lã de vidro) | **800 Pa** | **18 m/s**; até 90 °C | **25 mm**; λ 0,032 W/m·K | **B-s1,d0**; ATC1 | S10 | A |
| Climaver Plus e Acustic (BR) | — | — | — | "Classe II-A IT 10", segundo o fabricante | S13 | B |
| Kingspan KoolDuct | **+1000 / −750 Pa** | **25,4 m/s** | **22 / 30 mm**; λ 0,021; R 1,43 m²K/W com 30 mm | **UL 181 Classe 1**; NFPA 90A/90B; SMACNA CL 3 a 1000 Pa | S11 | A |
| Kingspan Isoeste PIR-ALU (BR) | — | "conforme ASHRAE" | **20 mm** interno / **30 mm** externo; ~35 kg/m³ | **C-s2,d0**; estanqueidade classe C | S12 | A |
| P3ductal | Sem ficha. Concorrentes, só via resumo de busca: P3 Gulf 1700 Pa, 20,5/30 mm; Alpha Duct 20 mm, 15 m/s, 1750 Pa, B-s1,d0 | — | — | — | busca | C |
| Multivac | Sem ficha de painel. Aparece como "conexão flexível Multivac" | — | — | — | S3 | B |

- **Outras proibições da NBR 16401 para duto fibroso:**
  - ao tempo;
  - enterrado ou embutido;
  - prumadas com mais de 2 pavimentos;
  - onde houver risco de condensação;
  - em trecho com registro corta-fogo ou de fumaça;
  - junto a aquecedor elétrico;
  - em sistema sem controle de temperatura máxima.
- **Divergência:** a Climaver declara 800 Pa e 18 m/s, mas a NBR limita o duto fibroso a 500 Pa e 14 m/s. No Brasil, vale a norma.
- **Corpo de Bombeiros:** os materiais de duto, isolamento, selagem e vedação devem ter Ip < 25 (classe A, NBR 9442) e Dm ≤ 450 (ASTM E 662). Isso consta em S4 §4.2.4 e S5 p. 5 (B), que o atribuem à NBR 16401-1. **A IT 10 do CBPMESP não foi lida.**

---

## 5. Duto flexível

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Fabricação | Laminado de poliéster com alumínio e espiral de aço; **EN 13180**; manta de vidro de **25 mm** com capa | S4 §4.2.2; S5 | B |
| Comprimento | S3.23: "the minimum length of flexible duct should be used"; desaconselha deixar sobra. **Conector** (UL) limitado a **14 ft (4,27 m)** instalados. O texto traz '14"', mas a conversão indica 14 ft. Limites separados na NFPA 90A, não lidos. | S7 §3.5 | A |
| Limite de 1,5 / 2 / 3,6 m na NBR 16401-1 | **Não confirmado**. A UFG pede "sem excesso de comprimento, de forma mais retilínea possível". | S4 | B |
| Raio de curvatura | ≥ **1 diâmetro** no eixo | S7 S3.24; S16 | A |
| Compressão | "Should not be compressed" (A). Pelo ADC, a perda de carga **dobra com 15 %** e **quadruplica com 30 %** (C, via resumo de busca). | S7 + busca | A / C |
| Suporte e flecha | Suporte a cada **1,5 m** no máximo; flecha ≤ **41,7 mm/m**; cinta ≥ 1" | S7 S3.35–36 | A |
| Fixação | Colarinho ≥ **51 mm**; luva ≥ 102 mm; inserção ≥ 25 mm. Flexível metálico: 3 parafusos #8 (5 acima de Ø 305 mm). Não metálico: braçadeira. | S7 S3.30–33 | A |
| Terminal | Suportado de forma independente do flexível | S7 | A |
| Acréscimo SINAPI | ~5 % **não confirmado** (só via resumo de busca) | busca | C |

---

## 6. Isolamento térmico

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Onde isolar | Casa de máquinas, ambiente não condicionado e entreforro. **Dentro do recinto condicionado não é necessário.** | S4 §4.2.4 | B |
| Especificação típica | Lã de vidro **≥ 38 mm**, **20 kg/m³**, alumínio sobre kraft, cola PVA, cintas, fita aluminizada, sem bolsas de ar | S4 | B |
| SES-SP, prancha AME | Manta de vidro **25 mm** aluminizada; fita de 50 mm; cantoneira #24 de 5×5 cm | S3 | B |
| SES-SP, prancha DT-02 | Lã de rocha **40 kg/m³**, "tipo Isoflex" | S2 | B |
| Pressurização de escada (hospital) | Lã de rocha **76 mm**, 144 kg/m³ | S17 | B |
| Isoflex | **38 mm** (R 1,0), **50 mm** (R 1,3) e **25 mm** (R 0,8 m²K/W); −20 a 150 °C; "II-A IT 10" | S13 | B |
| PIR/alumínio | 20 mm interno / 30 mm externo | S12 | A |
| IECC (EUA) | R-8 no insuflamento / R-6 no retorno (≈ 1,41 / 1,06 m²K/W) | S16 | B |
| Mínimo exigido pela NBR 16401-1 | **Não confirmado** | — | — |
| Espuma elastomérica em duto | Sem dado para duto; só para tubulação, com 19 mm | S4 | — |

---

## 7. Difusores, grelhas, venezianas e NC

### Critério NC por ambiente

Única fonte encontrada: EngineeringToolbox, que não cita norma (S15, confiança C).

| Ambiente | NC | dB(A) |
|---|---|---|
| Apartamentos / residências privadas | 25–35 | 35–45 |
| Casas urbanas | 25–30 | 34–42 |
| Hotel, quartos | 25–35 | 35–45 |
| Escritório, sala de conferência | 25–30 | 35–40 |
| Escritório privativo | 30–35 | 40–45 |
| Escritório open-plan | 35–40 | 45–50 |
| Área de computadores | 40–45 | 50–55 |
| Hospital, quarto privativo | 25–30 | 35–40 |
| Hospital, centro cirúrgico | 25–30 | 35–40 |
| Hospital, enfermaria | 30–35 | 40–45 |
| Hospital, corredor | 30–35 | 40–45 |
| Hospital, laboratório | 35–40 | 45–50 |
| Sala de aula | 25–30 | 35–40 |
| Cinema | 30–35 | 40–45 |
| Igreja | 30–35 | 40–45 |
| Biblioteca | 35–40 | 40–50 |
| Restaurante | 40–45 | 50–55 |
| Fábrica | 40–65 | 50–75 |

- **NBR 10152:2017 (RLAeq/RLNC):** não confirmada.
- **RC/NC do ASHRAE Handbook:** não confirmado.
- Não usar esses valores como exigência normativa.

### Demais itens

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Veneziana de tomada de ar externo | NBR 6401: **recomendada 2,50 m/s** (≈ 490 fpm); máximas de 4,00 / 4,50 / 6,00 m/s (residência / público / industrial). A nota "(A)" da tabela ficou ilegível, então não está claro se a velocidade é na face ou na área livre. | S6 | B |
| Construção da veneziana | Deve impedir água pluvial, com tela, registro de lâminas opostas e filtro G4. Sem valor de velocidade. | S4 §4.2.8 | B |
| Filtro G1 | 30 Pa a 2,5 m/s | S17 | B |
| Difusores | Alumínio anodizado; registro de lâminas opostas com ajuste frontal. Insuflamento com dupla deflexão; retorno com aletas a 45°. | S4, S17 | B |
| AMCA 500-L / regra ASHRAE de 2–2,5 m/s na área livre | **Não confirmados**. Pedir a curva AMCA 500-L do fabricante (TROX, Tosi etc.). | — | — |
| Alcance com velocidade terminal de 0,25 / 0,5 m/s (T50/T100) | Convenção ASHRAE, **sem fonte lida** | — | C |

---

## 8. Dampers

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Damper de regulagem | Lâminas **paralelas** para duas posições; **opostas** para modulação. Lâminas opostas junto a difusor: fechar no máximo **¼ a ½** sem gerar ruído. Lâminas acima de 1219 mm devem ser seccionadas. Mancais a partir de 750 Pa. Lâmina única com trava. | S7 §2.2–2.4 | A |
| Corta-fogo, CBPMESP 4.3.7.1 | Duto de ventilação, ar-condicionado ou exaustão que atravessa parede de compartimentação: selagem EI **e** registro corta-fogo (EI) "devidamente inseridos e ancorados" | S9 | A |
| 4.3.7.2 | Ensaio pela **NBR 17136** (título da norma não confirmado) | S9 | A |
| 4.3.7.3 a 4.3.7.6 | Acionamento por fusível térmico ou detecção conforme NBR 17240. Fora de indústria e depósito, o fechamento deve ser comandado pela detecção. Status na central, com possibilidade de comando humano. Em falha, o damper fecha. | S9 | A |
| 4.3.7.7 / 5.3.5.2 | Duto sem damper: proteção em toda a extensão, com TRRF igual ao da parede. Prumada protegida: as derivações levam damper. | S9 | A |
| 4.4.1 / 4.4.2 | Parede de compartimentação ≥ **EI 60**. A proteção da abertura pode ter até 30 min a menos, mas **nunca menos de 60 min**. | S9 | A |
| CBMSC | **Não pesquisado**. O RN adotou a IT 09/2019 do CBPMESP; o CBMRS hospeda a cópia usada aqui. | — | — |
| UL 555 / 555S, EN 1366-2, EN 15650 | **Não lidas** | — | — |
| Outras regras SMACNA ligadas ao corta-fogo | Interromper o revestimento interno no damper. Selantes podem prejudicar a conexão de ruptura (breakaway). | S7 | A |
| Portas de inspeção | NBR 14679 (S4). SMACNA: até ~508 × 1372 mm, abrindo contra a pressão (S7). | S4 / S7 | B / A |
| Junta flexível (lona) | Até **254 mm** no sentido do fluxo; tecido com propagação de chama ≤ 25 e fumaça ≤ 50. No Brasil, lona de PVC com fitas de chapa. | S7 §1.6; S4 | A / B |

---

## 9. Plenum de retorno no forro

- **SMACNA (S7, A):**
  - permite dispensar a selagem em "certain return air ceiling plenum applications";
  - manda verificar as regras de flexível em plenum de forro e em conjuntos de forro com resistência ao fogo.
- **Materiais (S4/S5, B):** Ip < 25 (NBR 9442) e Dm ≤ 450 (ASTM E 662).
- **Não confirmados:**
  - requisitos de plenum na NBR 16401-1;
  - NFPA 90A e IMC 602 (materiais com chama ≤ 25 e fumaça ≤ 50; cabos tipo plenum, NFPA 262);
  - IT 10 do CBPMESP.
- **Prática (C):** cabos tipo plenum ou em eletroduto metálico, materiais incombustíveis e selagem nos shafts.

---

## Não confirmado

1. Texto publicado da NBR 16401-1:2008 e numeração final do Anexo B.
2. Tabela B.2 (tirantes) e tabelas de outras classes de pressão ou tipos de junta.
3. Se a NBR 16401-1 traz tabela de velocidades e isolamento mínimo.
4. Limite de comprimento do flexível na NBR 16401-1.
5. NBR 10152:2017.
6. Tabela ASHRAE de velocidade por RC/NC.
7. Alcance T50/T100.
8. AMCA 500-L.
9. UL 555/555S, EN 1366-2 e EN 15650.
10. Título e escopo da NBR 17136.
11. IT 10 do CBPMESP.
12. Regras do CBMSC.
13. NFPA 90A e IMC sobre plenum.
14. Fichas da P3ductal e da Multivac.
15. Catálogo de siderúrgica ou distribuidor.
16. #28 galvanizada no SINAPI.

---

## Armadilhas de levantamento

1. **Área do duto ≠ chapa comprada.**
   - O SINAPI mede trecho reto × perímetro.
   - O consumo de chapa é 4,4246 kg/m² na #26 (**+10,6 %** sobre 4,00) e 6,9262 kg/m² na #22 (+8,2 %).
   - Com o fator de instalação de 1,0743, a #22 chega a **+16 %**.
   - Somando conexões e retalhos, 10–20 % é plausível (C).
2. **Bitola por convenção.** A #26 comercial tem 0,50 mm (4,0 kg/m²); a da SMACNA/NBR tem 0,55 mm (4,42 kg/m²). Orçar pelo SINAPI onde a norma pede 0,55 mm subestima o peso em cerca de 10 %. Não confundir GSG com MSG.
3. **Tabela clássica × NBR 16401-1.** A bitola e os reforços mudam entre 31 e 90 cm. Defina antes a classe de pressão (250 ou 500 Pa) e o tipo de junta (TDC, bobina de 1,20 ou 1,50 m).
4. **TDC.**
   - O SINAPI conta os cantos #18 à parte: 6,15 / 4,71 / 2,96 unidades por m² (#26 / #24 / #22).
   - Grampos com 0,85 mm × 152 mm, a cada 150 mm.
   - Fita de espuma de 10×4 mm (1,035 m por m²) e silicone.
   - T24 não equivale a TDC.
5. **Reforços e tirantes** (TRjt/TRpn, classes C a H) aparecem acima de 650–900 mm. Não estão no m² de duto.
6. **Suportes.**
   - SES-SP: ferro chato 1"×1/8" a cada 3,0 m até 105 cm; cantoneira 1½"×1½"×1/8" a cada 3,0 m de 106 a 150 cm; 2"×2"×1/8" a cada 2,5 m de 151 a 210; 3/16" de 211 a 240; ¼" acima de 241 (S2).
   - UFG: espaçamento máximo de 2,5 m (S4).
   - Vergalhão de 3/8" com perfilado 38×19 mm até 90 cm e 38×38 mm acima (S3).
   - No SINAPI, o suporte é a composição 96560, separada.
7. **Isolamento.** Medir pela área externa. Contar sobreposição, fitas (50–75 mm), cola, cintas e cantoneiras. Não isolar dentro do recinto condicionado.
8. **Pesos no custo** (exemplo de VRF, S1): dutos 16 %, isolamento 2 %, sustentação 1 %, **registros e difusão 19 %**, montagem 9 %, ensaio e balanceamento 1 %.
9. **Flexível.** Sobra de comprimento e compressão multiplicam a perda de carga. Prever colarinho, braçadeira e suporte a cada 1,5 m. Conector UL: até 4,27 m.
10. **Duto fibroso ou pré-isolado em trecho com damper corta-fogo** é vedado. Prever transição para chapa e a automação do damper intertravada à detecção (IT 09).
11. **Ensaio de estanqueidade:** R$ 1.500–3.000 por seção, se exigido.

---

## Arquivos baixados

Pasta: `$MVC_BIBLIOTECA/hvac/B-work/dl-dutos/`

- Documentos: `smacna-ie-2023.pdf`, `smacna1995.txt`, `sessp-hvac-dt02.pdf`, `sessp-ame-cli.pdf`, `ufg-anexoV-hvac.pdf`, `ufmg-marcelo.pdf`, `ufmg-murillo.pdf`, `it09-2025.pdf`, `climaver-neto-pt.pdf`, `koolduct-submittal.pdf`, `isoeste-pir-alu.pdf`.
- Tabelas da NBR ampliadas, na subpasta `tbl/`:
  - `b6a_x3.png` = B.8
  - `b6b_x3.png` = B.9 retangular
  - `b9_x3.png` = circular
  - `b10_x3.png` = oval
  - `fig_x3.png` = Figura B.3
