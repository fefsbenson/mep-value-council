> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Dossiê E — HVAC: arsenal de reengenharia (engenharia de valor) e análise crítica de projeto

**Para:** MEP Value Engineering Council (Tecnnika) — obras em SP (Enel, CBPMESP) e SC (CELESC, CBMSC)
**Data:** 20/10/2026 · **Autor:** agente da Missão E · **Status:** base de conhecimento, a conferir pelo engenheiro sênior

**Legenda de confiança:** `[A]` = fonte primária lida (texto de norma/IT/IN, manual de fabricante, norma de concessionária); `[B]` = fonte secundária confiável (ABRAVA, catálogo ABNT, artigo técnico, guia de fabricante); `[C]` = inferência minha, cálculo próprio, blog ou fórum. `[SEM FONTE]` = não achei fonte e marquei como tal. "Item não confirmado" = sei a norma, não confirmei o número do item.

**IDs:** `H-AC1…H-AC35` são provisórios, no padrão do `reengineering-catalog.md` (H-Pn). Quando um padrão do HVAC colide com um padrão já existente na squad (H-P6, H-P7, H-P36, H-P32), isso é dito no item.

---

## 0. Leitura de 1 minuto: o que muda o jogo

1. **SP e SC divergem na pressurização de escada.** Em SP, a IT 13/2025 aceita o **inversor de frequência como alternativa** ao registro de sobrepressão (item 4.3.6). Em edifício residencial de até 80 m, ela também dispensa o grupo motogerador e o ventilador reserva (Anexo B). Em SC, a IN 9/2024 exige as quatro coisas: **damper de alívio** (art. 99), **dois motoventiladores, cada um com inversor "fire mode"** (art. 101) e **GMG automático** (art. 102 §3). Uma reengenharia que vale em SP é não conformidade em SC, e vice-versa. `[A]`
2. **A garagem também diverge.** Em SP, se o código municipal não fixa vazão, a IT 15/2025 Parte 9 manda ventilação natural com ≥ 0,006 m² de abertura por m³, ou ventilação mecânica de **5 volumes/h "ininterruptamente"** (18.2.2 e 18.2.4). O controle por CO que desliga o ventilador conflita com esse "ininterruptamente". Em SC, a IN 10/2024 art. 24 vai no sentido oposto: ventilação mecânica **ligada a sensores de CO** (≥ 40 ppm, com rodízio de 3 h/15 min) e, em garagem residencial, **300 m³/h por vaga**. `[A]`
3. **O limite de carga de refrigerante por ambiente não está na NBR 16655.** Ele está na NBR 16069:2018 e na série NBR ISO 5149 (RENABRAVA 13). Na prática de projeto: R‑410A ≤ 0,44 kg/m³ (EN 378) e R‑32 ≤ 230 g/m³ (75 % do LFL, IEC 60335‑2‑40, conforme guia Daikin de 03/2026; a IEC calcula a área mínima por fórmula que inclui a altura de instalação). O alvo é o VRF que atende lavabo, closet ou dormitório pequeno. `[A/B]`
4. **R‑32 exige juntas permanentes (brasadas) dentro do ambiente ocupado**, com exceção das porcas‑flange de ligação à evaporadora (manual Daikin 2MXM, 2025). Uma "união flangeada no meio do trajeto embutido" é não conformidade. `[A]`
5. **Na CELESC, a demanda do apartamento sai da área (Tabela 02), não dos aparelhos de AC.** O fator de demanda de AC (Tabela 07) vale para salas e lojas comerciais. Um projeto que soma os splits dos apartamentos a 100 % por cima do critério de área superdimensiona a entrada e o trafo. **Mas** o mínimo da norma pode subestimar um prédio com muitos splits rodando à noite (ver H‑AC31). `[A]`
6. **O H‑P6 (agrupar circuitos) quase nunca procede para split.** A NBR 5410 (9.5.3.1) só obriga circuito independente acima de 10 A. Só que o manual do fabricante exige "circuito elétrico independente" com disjuntor (Midea/Springer, item 8.1), e a garantia depende de seguir o manual. `[A/B]`
7. **NBR 16401: as três partes ganharam nova edição em 19/11/2024** (ABRAVA). As partes 1 e 2 estão vigentes. A **Parte 3 foi "cancelada sem substituição" em 06/2025** (histórico do catálogo `[A]`). O CB‑055 suspendeu a edição de 2024 por volta de 21/05/2025 e **recomendou usar a edição de 2008 até a nova revisão** (Blog do Frio, Mundo do Ar, PNQAI, via Missão A `[B]`). Na prática, ar exterior e filtragem se apoiam na NBR 16401‑3:2008 como referência recomendada pelo comitê, não como norma formalmente vigente. Isso precisa constar em qualquer não conformidade de QAI.
8. **Na infra seca, o diâmetro do cobre depende da marca.** O split de 12.000 BTU/h usa 1/4"–1/2" na Midea AirVolution e 1/4"–3/8" na Britânia R‑32. Infra "padrão" sem premissa de marca e capacidade é a origem clássica de aditivo e de reclamação. `[A]`

---

## 1. Como aplicar a disciplina da squad (Categorias 10 e 22) ao HVAC

- **R10.1, âncora literal.** Em HVAC, a citação válida vem de quatro lugares: a **legenda/tabela de equipamentos** (modelo, capacidade, refrigerante, corrente); o **isométrico ou esquema frigorígeno** (diâmetros e comprimentos); a **tabela de carga térmica** ou o memorial; e o **quadro de cargas elétricas** que traz o circuito de AC. Sem uma das quatro não há reengenharia. Há pergunta ao projetista.
- **R10.2, por que um projetista competente faria assim.** Em HVAC, a resposta costuma ser uma destas: o **manual do fabricante exige** (circuito exclusivo, isolamento ≥ 20 mm em clima úmido, cobre 1/2H acima de 3/4"); o **Corpo de Bombeiros exige** (damper, GMG, inversor em SC); o **memorial de vendas promete** (ar entregue, dutado); ou a **concessionária exige**. Se a resposta for uma delas, a reengenharia provavelmente já está incorporada.
- **R10.8, variável de baixo risco primeiro.** Na ordem: **trajeto/geometria** (posição de condensadora, prumada de dreno), **material** (cobre O × 1/2H, espessura de parede, isolamento) e **coordenação**. Por último **capacidade** (combinação VRF, trafo) e **segurança contra incêndio** (pressurização, damper, garagem). Essas exigem revisão do PPCI ou da carga térmica com reaprovação.
- **R10.6, trilha certa.** Free‑cooling, termoacumulação, controle de garagem por CO, ERV e VRF × split por eficiência são **opex/payback**. Não entram no montante de capex. Compra em escala é **trilha de compra**: a Categoria 22 registra que o operador reenquadrou esse tipo de item.

---

## 2. Catálogo de reengenharias recorrentes (H‑AC1 a H‑AC35)

Formato fixo por item: **Situação** (como aparece no projeto) · **Proposta** · **Função preservada** · **Variável** · **Embasamento** · **Sanidade** (cálculo típico) · **Economia** (ordem de grandeza) · **Riscos** · **NÃO procede quando** · **Cross‑impact** · **Prancha** (o que precisa estar desenhado para a reengenharia proceder).

### A. Arquitetura do sistema

**H‑AC1 — Split individual por ambiente × VRF/mini‑VRF**
- **Situação:** áreas comuns (salão, academia, coworking) ou apartamento de alto padrão com 4 a 8 splits, um por ambiente, e as condensadoras espalhadas pela fachada; ou, no sentido inverso, VRF especificado para 3 ou 4 ambientes pequenos.
- **Proposta:** de 5 ou mais evaporadoras com uso não simultâneo para mini‑VRF, e de VRF com poucas unidades para splits.
- **Função:** conforto por ambiente, com controle individual.
- **Variável:** escopo/capacidade.
- **Embasamento:** as simulações brasileiras dão ao VRF 10 % a 40 % menos energia que o split. Num prédio residencial de Porto Alegre, o VRF economizou 25,6 %, mas o retorno do investimento foi "não satisfatório" (UFRGS) `[B]`.
- **Sanidade:** comparar a capacidade instalada (Σ das evaporadoras) com o pico simultâneo, o número de condensadoras, o metro de linha e o ponto de força.
- **Economia:** de capex, **não quantificável sem cotação**. Uma monografia acadêmica aponta VRF ~37,5 % mais caro no capex `[C]`. O ganho do VRF é de opex.
- **Riscos:** VRF exige start‑up do fabricante e instalador credenciado; o limite de refrigerante por ambiente ([§3 #15](#3-análise-crítica)) obriga a verificar o menor ambiente; e a manutenção fica centralizada.
- **NÃO procede quando:** é residencial com split por dormitório (cada morador compra o seu); ou o VRF serviria um ambiente pequeno com carga alta de R‑410A.
- **Cross‑impact:** elétrica (um ponto trifásico × N monofásicos), estrutura (peso concentrado na cobertura), fachada.
- **Prancha:** tabela de equipamentos com capacidades, planta com a posição das condensadoras e quadro de cargas.

**H‑AC2 — N splits × multi‑split (uma condensadora para 2 a 5 evaporadoras)**
- **Situação:** apartamento com 3 condensadoras na varanda técnica sem espaço, ou fachada poluída.
- **Proposta:** multi‑split, com uma única condensadora.
- **Função:** climatização de 2 a 5 ambientes.
- **Variável:** quantidade/trajeto.
- **Embasamento:** Daikin 2MXM–5MXM: ≤ 25 m por evaporadora; 50 a 80 m no total; desnível ≤ 15 m externa‑interna e ≤ 7,5 m entre internas (inverte quando a externa fica abaixo); mínimo de 3 m por divisão; **é proibido ligar só 1 evaporadora** `[A]`.
- **Sanidade:** Σ das classes ≤ o limite da condensadora (ex.: 3MXM52 ≤ 9,0 kW).
- **Economia:** cai a quantidade de condensadoras, bases e pontos de força; sobe o preço unitário. **Não quantificável sem cotação.**
- **Riscos:** se a condensadora falha, todos os ambientes param; o morador perde a escolha da marca.
- **NÃO procede quando:** o memorial de vendas promete infra para split individual; ou o trajeto passa do limite por ramal.
- **Cross‑impact:** H‑AC30 (o circuito único fica natural), H‑AC33.
- **Prancha:** comprimento de cada ramal desde a condensadora.

**H‑AC3 — Dutado (embutido em forro) × hi‑wall/cassete**
- **Situação:** apartamento de alto padrão com um dutado por zona; ou áreas comuns com dutado onde um cassete serve.
- **Proposta:** trocar o dutado por hi‑wall ou cassete nos ambientes que não pedem estética de grelha; ou o inverso (1 dutado no lugar de 3 hi‑walls).
- **Função:** conforto.
- **Variável:** escopo/produto.
- **Embasamento:** o dutado exige forro, plenum, grelhas, retorno, acesso de manutenção e balanceamento; em R‑32 VRV 5, o **retorno pelo plenum do forro é proibido** para unidade dutada (insuflamento e retorno dutados na mesma divisão) `[A]`.
- **Sanidade:** vazão por grelha, pressão estática disponível × perda dos dutos.
- **Economia:** **não quantificável sem levantamento.**
- **Riscos:** é decisão de produto.
- **NÃO procede quando:** o memorial de vendas especifica dutado (mesma lógica do H‑P32).
- **Cross‑impact:** arquitetura (rebaixo), elétrica, dreno (bomba).
- **Prancha:** forro com cotas, rede de dutos e memorial de vendas.

**H‑AC4 — Chiller de condensação a ar × a água**
- **Situação:** comercial ou misto com central de água gelada.
- **Proposta:** a ar (sem torre, sem bombas de condensação, sem tratamento de água) em porte médio; a água em porte grande com operação longa.
- **Função:** produção de frio.
- **Variável:** escopo/capacidade.
- **Embasamento:** a NBR 16401‑1:2024 remete o COP do chiller ao PBE Edifica (ABRAVA) `[B]`. Entre países, o COP mínimo a plena carga vai de 2,40 a 3,06 a ar e de 3,80 a 6,39 a água `[B]`.
- **Sanidade:** kW/TR × horas/ano × tarifa, contra o capex da torre, das bombas e da casa de máquinas.
- **Economia:** a troca de água para ar reduz capex e aumenta opex. **Não quantificável sem estudo.**
- **Riscos:** consumo de água, Legionella e área técnica (para a água); ruído na cobertura (para o ar).
- **NÃO procede quando:** não há chiller no escopo (o residencial típico).
- **Cross‑impact:** hidráulica (reposição), elétrica, estrutura.
- **Prancha:** fluxograma da central e balanço térmico.

**H‑AC5 — Termoacumulação (gelo/água gelada)**
- **Situação:** comercial em Grupo A (horo‑sazonal) com pico de frio no horário de ponta.
- **Proposta:** acumular frio fora da ponta.
- **Função:** atender a carga de pico.
- **Variável:** capacidade/tarifa.
- **Embasamento:** ela desloca o consumo, não o reduz (PUC‑Rio) `[B]`. Numa fábrica em Gravataí, a economia anual projetada foi de ~24 % e chegou a ~27 % nos meses quentes (UFRGS) `[B]`.
- **Sanidade:** TR·h acumuladas × diferença de tarifa ponta/fora‑ponta, mais a demanda contratada evitada.
- **Economia:** de opex, depende da tarifa. **Fora do montante de capex.**
- **NÃO procede quando:** é residencial ou condomínio em Grupo B; ou não há chiller.
- **Cross‑impact:** área para tanques, estrutura.

**H‑AC6 — Free‑cooling/economizador**
- **Situação:** AHU de grande vazão em comercial.
- **Proposta:** economizador de ar (100 % de ar exterior quando a entalpia permite).
- **Variável:** opex.
- **Embasamento:** `[C]`. Em SP e Florianópolis, quente e úmido, as horas úteis são limitadas.
- **Economia:** **fora do montante.** Normalmente **aumenta** o capex (dampers, controle).
- **NÃO procede quando:** é split ou VRF residencial.

**H‑AC7 — R‑32 × R‑410A**
- **Situação:** especificação ainda em R‑410A.
- **Proposta:** R‑32 em splits; em VRF, avaliar o custo das medidas de segurança.
- **Função:** a mesma.
- **Variável:** material/regulatório.
- **Embasamento:** Kigali, Decreto 11.666/2023: consumo de HFC congelado em 2024, −10 % em 2029, até −80 % em 2045 `[B]`. R‑32 é A2L (RENABRAVA 13) `[B]`. No VRV 5 R‑32 vêm válvulas de corte, alarme no controle e controle compatível por ambiente `[A]`.
- **Sanidade:** a carga adicional cai (Daikin RXF R‑32: 0,020 kg/m acima de 10 m `[A]`, contra 9 a 12 g/m acima de 7,5 m no Midea R‑410A `[A]`).
- **Economia:** **neutra em split**. Em VRF R‑32 o capex de segurança pode subir. É proteção futura, não corte de custo.
- **Riscos:** juntas permanentes no ambiente ocupado; ferramentas e capacitação (RENABRAVA 13).
- **NÃO procede quando:** o fabricante só oferece R‑410A naquela capacidade.
- **Prancha:** tabela de equipamentos com o refrigerante.

### B. Dimensionamento

**H‑AC8 — Capacidade pela carga térmica calculada × regra de bolso**
- **Situação:** "600 BTU/h por m²" (é regra de bolso, **não é norma**), ou carga sem memorial.
- **Proposta:** calcular pela NBR 16655‑3:2019 (residencial, até 18 kW) ou pela NBR 16401‑1:2024 (central/comercial).
- **Função:** conforto com o menor equipamento.
- **Variável:** capacidade.
- **Embasamento:** a NBR 16655‑3 é o "método de cálculo da carga térmica residencial" e prevê verificar se a alimentação elétrica suporta o equipamento `[B]`.
- **Sanidade:** comparar W/m² por orientação, vidro e ocupação.
- **Economia:** **não quantificável sem o cálculo**, e só vale onde a construtora compra o equipamento (áreas comuns).
- **Riscos:** num residencial cujo morador compra o aparelho, reduzir a infra pelo "cálculo" fere o H‑AC33 (o morador compra maior).
- **NÃO procede quando:** o projeto já traz memorial de carga térmica (está incorporada).
- **Prancha:** memorial de carga térmica ou planta com áreas e orientação.

**H‑AC9 — Taxa de combinação (diversidade) em VRF/multi**
- **Situação:** condensadora VRF igual a 100 % da soma das evaporadoras, em edifício com uso não simultâneo.
- **Proposta:** selecionar a condensadora na faixa permitida (combinação de até 130 %).
- **Função:** atender o pico simultâneo real.
- **Variável:** capacidade.
- **Embasamento:** LG Multi V 5: "The System Combination Ratio must be between 50–130 %" `[A]`; Midea e Bosch: 50–130 % `[A]`; Lennox: acima de 130 % pode aumentar o ruído no aquecimento, com recuperação de calor até 184 % via software `[A]`.
- **Sanidade:** Σ das evaporadoras ÷ condensadora ≤ 1,30, verificado contra o pico simultâneo (ex.: todos os dormitórios à noite).
- **Economia:** um ou dois tamanhos de condensadora a menos. **Não quantificável sem cotação.**
- **Riscos:** falta de capacidade quando todos os ambientes ligam juntos.
- **NÃO procede quando:** o uso é simultâneo (auditório, sala de reunião única).
- **Cross‑impact:** elétrica (H‑AC31).
- **Prancha:** tabela de evaporadoras por sistema.

**H‑AC10 — Ambientes integrados: 1 evaporadora maior × 2 menores**
- **Situação:** sala e jantar integrados com duas evaporadoras de 9k.
- **Proposta:** uma de 18k, se o lançamento de ar alcança o ambiente.
- **Variável:** quantidade.
- **Sanidade:** alcance do jato informado no catálogo × profundidade do ambiente.
- **Economia:** uma linha, um dreno e um ponto a menos. **Não quantificável sem levantamento.**
- **Riscos:** zonas sem cobertura; a 18k pode passar de 10 A em 220 V (circuito independente obrigatório).
- **NÃO procede quando:** a planta é em L ou tem obstáculos.

### C. Infraestrutura frigorígena

**H‑AC11 — Posição das condensadoras para encurtar as linhas**
- **Situação:** condensadoras concentradas numa varanda técnica do lado oposto aos dormitórios, com linhas de 15 a 25 m.
- **Proposta:** nicho técnico próximo, respeitando fachada e acústica.
- **Função:** a mesma.
- **Variável:** trajeto/geometria (baixo risco).
- **Embasamento:** "As tubagens locais devem ser tão curtas quanto possível" e "Quanto mais curta… melhor será o desempenho" (Daikin) `[A]`. Limites: Midea 9–12k com comprimento equivalente de 25 m e desnível de 10 m, 18–22k com 30 m e 20 m, mínimo de 2 m; comprimento equivalente = comprimento linear + n.º de conexões × 0,3 m `[A]`; Daikin RXF com 20 m, desnível de 12 m e mínimo de 1,5 m `[A]`; Britânia 9–12k com 15 m e 10 m `[A]`.
- **Sanidade (cobre, cálculo próprio `[C]`):** com parede de 0,8 mm, 1/4" pesa ≈ 0,124 kg/m, 3/8" ≈ 0,195 kg/m e 1/2" ≈ 0,266 kg/m; 5/8" com 1,0 mm ≈ 0,416 kg/m. O par 1/4+3/8 dá ≈ 0,32 kg/m e o par 3/8+5/8 ≈ 0,61 kg/m, mais isolamento, cabo de interligação e carga adicional (9 a 20 g/m além do trecho de fábrica).
- **Economia:** a multiplicar Δm × n.º de linhas **contadas nas pranchas** (R10.4); sem contagem, **não quantificável**.
- **Riscos:** condensadora junto a dormitório (ruído, NBR 10152); fachada ou condomínio.
- **NÃO procede quando:** o novo ponto viola os afastamentos (§3 #19) ou gera recirculação.
- **Cross‑impact:** dreno, ponto de força, estrutura (furos).
- **Prancha:** planta com o trajeto das linhas e a posição de cada condensadora.

**H‑AC12 — Cobre flexível recozido (O) × rígido em ≤ 5/8"**
- **Situação:** linhas de split em barra rígida, com curvas brasadas.
- **Proposta:** tubo em bobina recozido nas bitolas até 5/8".
- **Função:** a mesma.
- **Variável:** material.
- **Embasamento:** Daikin: ≤ 15,9 mm **recozido (O)**; ≥ 19,1 mm **1/2H (meio duro)** `[A]`.
- **Sanidade:** cada curva brasada que se elimina é uma junta a menos (custo de mão de obra e ponto de vazamento).
- **Economia:** de mão de obra e conexões. **Não quantificável sem levantamento.**
- **Riscos:** amassamento em trecho exposto (precisa de proteção mecânica).
- **NÃO procede quando:** a bitola é ≥ 3/4" (VRF tronco), onde 1/2H é exigido.
- **Prancha:** isométrico com bitolas.

**H‑AC13 — Espessura de parede do cobre pelo manual × 1/16"**
- **Situação:** memorial pede 1/16" (1,59 mm) para 1/4"–3/8".
- **Proposta:** a espessura do manual: Midea R‑410A 0,80 mm em 1/4"–5/8", ou menor se o tubo for homologado para 3.792 kPa (550 psig); Daikin R‑32 ≥ 0,8 mm (1/4"–1/2") e ≥ 1,0 mm em 5/8" `[A]`.
- **Variável:** material.
- **Sanidade:** em 3/8", a seção com 1,59 mm ≈ 39,6 mm², contra ≈ 21,9 mm² com 0,8 mm, ou seja **+81 % de massa** `[C]`.
- **Economia:** proporcional à massa de cobre levantada.
- **Riscos:** verificar o "PS High" da placa da unidade, porque a Daikin avisa que pode ser preciso parede maior conforme a pressão e a legislação.
- **NÃO procede quando:** o fabricante do modelo especificado pede mais.
- **Prancha:** especificação do tubo no memorial.

**H‑AC14 — Isolamento de espuma de polietileno (≥ 120 °C) × elastomérico**
- **Situação:** especificação "elastomérico obrigatório" em todas as linhas.
- **Proposta:** PE que atenda o manual nos trechos internos.
- **Variável:** material.
- **Embasamento:** a própria Daikin manda usar **espuma de polietileno** com condutividade de 0,041 a 0,052 W/m·K e resistência ≥ 120 °C (RXF, 2MXM); no VRV IV, PE ≥ 70 °C no líquido e ≥ 120 °C no gás `[A]`.
- **Sanidade:** confirmar a temperatura máxima do PE (a linha de gás em bomba de calor chega a ~100 °C ou mais) `[C]`.
- **Economia:** **não quantificável sem cotação** (agente de preços).
- **Riscos:** PE sem resistência a 120 °C degrada; trecho externo precisa de proteção UV; reação ao fogo em rota de fuga.
- **NÃO procede quando:** o trecho é exposto ao sol sem acabamento, ou é shaft/rota com exigência de material.
- **Prancha:** memorial de materiais com o trajeto (interno, externo ou forro).

**H‑AC15 — Espessura do isolamento pela condição do trajeto**
- **Situação:** 19 a 25 mm em toda a linha, ou 9 mm em toda a linha.
- **Proposta:** a espessura do manual por diâmetro (Daikin RXF ≥ 10 mm; 2MXM ≥ 10 mm no líquido e ≥ 13 mm no gás de 3/8"–5/8"), subindo para **≥ 20 mm onde passa de 30 °C com UR acima de 80 %** `[A]`.
- **Variável:** material/coordenação.
- **Sanidade:** classificar cada trecho (ambiente climatizado, forro ventilado, varanda) e aplicar.
- **Economia:** só nos trechos em ambiente seco ou climatizado.
- **Riscos:** em Florianópolis e SP, forros e varandas no verão podem passar de 30 °C/80 % e gotejar no forro.
- **NÃO procede quando:** o trajeto é por forro não climatizado ou varanda (aí vale o inverso: subir).
- **Prancha:** trajeto com o tipo de ambiente atravessado.

**H‑AC16 — Tubulação de alumínio (veredito: não procede)**
- **Situação:** proposta de instalador ou fornecedor para baratear.
- **Proposta:** **manter cobre.**
- **Embasamento:** FAQ da Daikin: corrosão eletrogalvânica entre o tubo de alumínio e a conexão de cobre; "a garantia… poderá ser negada caso se comprove o uso de tubos de alumínio" `[B]`; relatos sobre Fujitsu e Consul `[C]`.
- **Exceção:** sistema de alumínio fornecido ou homologado pelo próprio fabricante do equipamento `[C]`.
- **Cross‑impact:** garantia e memorial de vendas.

**H‑AC17 — Par pré‑isolado em bobina × montagem no local**
- **Situação:** cobre e isolamento comprados separados e montados na obra.
- **Proposta:** par isolado de fábrica (ex.: Armacell Tubolit Split, indicado para R‑410A e R‑32) `[B]`.
- **Variável:** material/mão de obra.
- **Economia:** de mão de obra. **Não quantificável sem cotação.**
- **NÃO procede quando:** a espessura de fábrica fica abaixo da exigida no trecho (H‑AC15).

### D. Drenagem

**H‑AC18 — Prumada coletiva de dreno × drenos individuais**
- **Situação:** cada unidade descendo o seu dreno até um ralo de varanda, ou uma prumada por apartamento.
- **Proposta:** uma prumada coletiva por coluna de varandas técnicas, com ramal de cada unidade.
- **Função:** escoar o condensado.
- **Variável:** trajeto/quantidade.
- **Embasamento:** SINAPI tem composições de dreno de AC em PVC soldável DE 20/25/32 mm e caixa de passagem para AC (caderno técnico, 07/2024) `[A]`.
- **Sanidade hidráulica (cálculo próprio `[C]`):** split de 12k com fator de calor sensível de 0,65 a 0,75 tem calor latente de ~0,9 a 1,2 kW. Dividindo por 2.450 kJ/kg dá ≈ 1,3 a 1,8 L/h por unidade. Uma prumada de 20 pavimentos × 2 unidades × 2 L/h ≈ 80 L/h = 0,02 L/s. A **vazão não governa**: governam o entupimento, o acesso para limpeza e o arraste de ar.
- **Economia:** de tubo e ralos. **Não quantificável sem contagem.**
- **Riscos:** um entupimento afeta a coluna inteira; transbordo na unidade mais baixa.
- **NÃO procede quando:** o fabricante pede descarga livre visível (ver o manual); ou não há shaft com acesso.
- **Cross‑impact:** H‑AC19, hidráulica.
- **Prancha:** posição das varandas técnicas empilhadas e shaft com visita.

**H‑AC19 — Destino do dreno: pluvial × esgoto**
- **Situação:** dreno ligado ao esgoto sem fecho hídrico; ou à prumada pluvial do telhado.
- **Proposta:** decidir uma das redes e **nunca interligar as duas**.
- **Variável:** coordenação.
- **Embasamento:** NBR 8160:1999, 4.1.3.1: o esgoto é "separador absoluto" em relação ao pluvial, "não deve existir nenhuma ligação entre os dois sistemas" `[A]`. Manual Midea do cassete: se descarregar no esgoto, curva em "U" ou "S" para os odores `[A]`.
- **Sanidade `[C]`:** o condensado é sazonal, e no inverno o fecho hídrico seca e o cheiro volta. Na rede pluvial, uma chuva forte pode afogar a prumada.
- **Economia:** em geral de coordenação (evita retrabalho e reclamação), não de material.
- **Riscos:** a norma da concessionária e a prefeitura podem restringir.
- **Prancha:** esquema vertical de drenagem e pluvial.

**H‑AC20 — Eliminar a bomba de dreno pela posição do ponto**
- **Situação:** hi‑wall ou dutado com mini‑bomba porque o ponto de dreno fica acima ou longe.
- **Proposta:** levar a prumada ou o ponto para baixo da evaporadora e drenar por gravidade.
- **Variável:** trajeto.
- **Embasamento:** o cassete já tem bomba integrada; LG eleva até 700 mm `[A]`; Midea 40KVQA eleva até menos de 750 mm em relação ao forro, com o tubo de elevação a menos de 300 mm da unidade, caimento de ~2° e suportes a cada 1 a 1,5 m `[A]`.
- **Economia:** a bomba, o ponto elétrico e a manutenção. **Não quantificável sem contagem.**
- **NÃO procede quando:** a unidade é cassete (a bomba é integrada; não há economia).
- **Prancha:** cota do ponto de dreno × cota da evaporadora.

### E. Distribuição de ar

**H‑AC21 — Duto de painel PIR × chapa galvanizada com isolamento**
- **Situação:** dutos de chapa com manta de lã em áreas comuns ou comerciais de baixa pressão.
- **Proposta:** painel PIR‑ALU.
- **Variável:** material.
- **Embasamento:** manual Kingspan Isoeste PIR‑ALU: reação ao fogo **C‑s2,d0 (EN 13501‑1)** e estanqueidade **classe C (EN 13403/EN 1507)** `[A, material de fabricante]`.
- **Sanidade:** pressão estática da rede ≤ o limite do painel.
- **Economia:** **não quantificável sem cotação.** A alegação de montagem "até seis vezes mais rápida" é de catálogo e não foi verificada `[C]`.
- **Riscos:** aceitação pelo Corpo de Bombeiros (controle de materiais de acabamento; item não confirmado) em rota de fuga ou shaft; dano mecânico; trecho externo.
- **NÃO procede quando:** é exaustão de cozinha, controle de fumaça, pressurização (exige resistência ao fogo) ou duto exposto.
- **Cross‑impact:** PPCI.
- **Prancha:** rede de dutos com classe de pressão e locais atravessados.

**H‑AC22 — Difusores e grelhas: catálogo‑padrão e quantidade pelo alcance**
- **Situação:** difusores lineares sob medida, ou difusores em excesso.
- **Proposta:** modelos de linha e quantidade calculada pelo alcance e pelo ruído de catálogo.
- **Variável:** material/quantidade.
- **Economia:** **não quantificável sem levantamento.**
- **NÃO procede quando:** é exigência de arquitetura ou acústica no memorial.

**H‑AC23 — Recuperação de energia (ERV): quando procede**
- **Situação:** grande vazão de ar exterior (academia, salão, escritório) tratada pelo split ou pela AHU.
- **Proposta:** ERV quando a vazão e as horas de uso justificam; **retirar** o ERV onde a vazão é pequena.
- **Variável:** escopo/opex.
- **Embasamento:** NBR 16401‑3:2024 tem novo método de ar exterior (CO₂/metabolismo) e "exaustão contínua paralela à renovação" (ABRAVA) `[B]`; o status da parte 3 está incerto (§0 item 7).
- **Economia:** retirar ERV mal aplicado corta capex; incluir é opex.
- **NÃO procede quando:** é residencial com split por ambiente.

### F. Ventilação e exaustão

**H‑AC24 — Garagem: ventilação natural × mecânica**
- **Situação:** subsolo com exaustão mecânica onde a geometria (talude, poço inglês, portões vazados) permitiria ventilação natural.
- **Proposta:** dimensionar aberturas para dispensar a ventilação mecânica.
- **Função:** higiene do ar (CO).
- **Variável:** trajeto/geometria.
- **Embasamento:** em SP, IT 15/2025 Parte 9: aberturas ≥ **0,006 × volume** (m²), em duas extremidades opostas ou no teto junto delas (18.2.2); portões vazados ou gradeados contam (18.2.3); vale quando o código municipal não regula (18.2.1) `[A]`. Em SC, IN 10/2024 art. 24 §1: aberturas em pelo menos dois lados opostos `[A]`.
- **Sanidade:** subsolo de 2.000 m² × 2,8 m = 5.600 m³ pede ≥ 33,6 m² de aberturas em lados opostos.
- **Economia:** ventiladores, dutos, quadro e energia. **Não quantificável sem levantamento.**
- **Riscos:** a área "computável" da abertura; aberturas que viram descarga junto a janelas.
- **NÃO procede quando:** é subsolo profundo sem perímetro livre.
- **Cross‑impact:** arquitetura, enquadramento como "subsolo" na IT 15 (18.1.1).
- **Prancha:** cortes com aberturas e áreas livres.

**H‑AC25 — Garagem mecânica: critério regulatório certo, controle por CO e inversor**
- **Situação:** exaustão dimensionada por "6 a 10 trocas/h" sem citar critério, com ventiladores ligados 24 h.
- **Proposta:** em **SC**, 300 m³/h × n.º de vagas (garagem residencial) com sensores de CO (≥ 40 ppm) e rodízio de 3 h/15 min (07–20 h) (IN 10 art. 24 §§2–4) `[A]`. Em **SP**, 5 volumes/h ininterruptos (IT 15 18.2.4) quando a lei municipal é omissa; o controle por CO só onde o código municipal permitir `[A]`.
- **Variável:** capacidade (vazão) e opex (controle).
- **Sanidade:** 100 vagas em SC dão 30.000 m³/h; 7.500 m³ em SP dão 37.500 m³/h. Energia, por cálculo próprio `[C]`: 28.000 m³/h a 400 Pa com rendimento de 0,5 ≈ 6,2 kW, ou seja ~54 MWh/ano se ligado 24 h.
- **Economia:** reduzir a vazão superdimensionada é capex; o controle é opex.
- **Riscos:** em SP, desligar por CO conflita com o "ininterruptamente".
- **NÃO procede quando:** há outras ocupações no subsolo sem verificar a IT 15 18.2.5 (até 50 m² nos dois primeiros subsolos seguem 18.2.1–18.2.4; acima disso, outro enquadramento).
- **Prancha:** número de vagas, volume e memorial de vazão (IN 10 §6 exige a vazão no memorial e no PPCI).

**H‑AC26 — Exaustão de banheiros: coletiva × individual**
- **Situação:** exaustores individuais em cada banheiro descarregando em shaft; ou um exaustor central com prumada coletiva.
- **Proposta:** escolher pela compartimentação e pelo ruído, não só pelo preço.
- **Variável:** escopo/trajeto.
- **Embasamento:** SP, IT 09/2025, 5.3.9: prumadas de ventilação permanente de banheiros devem ser **integralmente de material incombustível**; cada prumada fica numa única área de compartimentação **ou** cada derivação leva registro corta‑fogo; e a prumada é compartimentada em relação às demais áreas `[A]`.
- **Sanidade:** n.º de derivações × damper (custo).
- **Economia:** **não quantificável sem levantamento.**
- **Riscos:** prumada de PVC; transferência de odor entre unidades com o exaustor central desligado `[C]`.
- **NÃO procede quando:** o enquadramento do PPCI não pede compartimentação vertical (verificar no Regulamento, Decreto 69.118/2024) — interpretação a confirmar.
- **Cross‑impact:** PPCI e elétrica.
- **Prancha:** shafts, material das prumadas e enquadramento do PPCI.

### G. Segurança contra incêndio (alto risco: muda o PPCI)

**H‑AC27 — Escada pressurizada × escada ventilada (quando o Corpo de Bombeiros admite)**
- **Situação:** residencial com escada pressurizada onde a regra admite escada ventilada.
- **Proposta:** escada ventilada, quando a arquitetura comporta a antecâmara e os dutos.
- **Função:** rota de fuga protegida.
- **Variável:** escopo (segurança).
- **Embasamento SP:** IT 11/2025, Tabela 3, A‑2: NE até 12 m; EP de 12 a 30 m; PF acima de 30 m. Nota (1): A‑2 com pavimento ≤ 750 m² entre 30 e 50 m admite EP. A escada pressurizada "pode sempre substituir" EP e PF (4.7.12). PF tem ingresso por antecâmara ventilada (dutos DE/DS com ventilação efetiva de 0,84 m²), terraço ou balcão (4.7.10) `[A]`.
- **Embasamento SC:** IN 9/2024, Tabela 6, A‑2: EPT de 12 a 21 m; EEE de 21 a 30 m; **EEV de 30 a 75 m**; EPF acima de 75 m, com 2 escadas a partir de 100 m (nota 1) `[A]`. A EPF pode ser pressurizada, enclausurada com ventilação para o exterior ou aberta externa (art. 65) `[A]`.
- **Sanidade:** área de antecâmara e dutos por pavimento (área vendável perdida) × capex e opex da pressurização.
- **Economia:** fora a pressurização, sai a central analógica obrigatória (SC art. 103). **Não quantificável sem estudo arquitetônico.**
- **Riscos:** reaprovação do PPCI; perda de área.
- **NÃO procede quando:** a altura ou a ocupação exige EPF/PF e não há balcão; ou a arquitetura já fechou.
- **Cross‑impact:** **H‑P36 da squad** (trocar central endereçável por convencional) **não procede em SC com escada pressurizada**, porque o art. 103 exige central analógica.
- **Prancha:** PPCI, altura, área do pavimento e plantas de escada e antecâmara.

**H‑AC28 — Inversor × damper de alívio na pressurização**
- **Situação:** projeto com damper de sobrepressão **e** inversor; ou só um deles.
- **Proposta (SP):** só um. A IT 13/2025 pede registro de sobrepressão **ou** damper motorizado por sensor de pressão, com limite de 60 Pa (4.3.6a), e "alternativamente ao registro de sobrepressão" admite variador de frequência comandado por sensor dentro da escada (4.3.6c) `[A]` (as letras dos subitens vieram da Missão A, `[B+]`).
- **SC: NÃO procede.** A IN 9/2024 exige damper de alívio (art. 99; no topo do prédio, pelo menos dois em faces distintas) e inversor "fire mode" em **cada** motoventilador (art. 101 §único IV) `[A]`.
- **Variável:** material/controle.
- **Economia (SP):** um dos dois dispositivos. **Não quantificável sem cotação.**
- **Riscos:** ação do vento sobre o registro (SP 4.3.6).
- **Prancha:** diagrama de controle da pressurização.

**H‑AC29 — GMG e ventilador reserva em pressurização residencial ≤ 80 m (SP)**
- **Situação:** residencial em SP de 60 m com GMG dedicado à pressurização e ventilador reserva.
- **Proposta:** o mínimo da IT 13/2025 Anexo B: residencial até 80 m sem GMG ("exceto Convento"; quando exigido, a autonomia é de 4 h) e sem duplicata do motoventilador; um ventilador com um motor permitido (nota 2; 4.3.1c). Sem GMG, a alimentação é independente do consumo geral (4.3.5g). **Não há exigência textual de derivar "antes da chave geral"** (verificado pela Missão A) `[A]`.
- **Variável:** escopo (segurança).
- **Economia:** o GMG, ou parte dele, e o segundo ventilador. **Não quantificável sem cotação.**
- **Riscos:** o GMG pode ser exigido por outro sistema (elevador de emergência, bombas, decisão do incorporador). R10.2: perguntar antes.
- **NÃO procede quando:** é SC (o GMG e os dois ventiladores são obrigatórios); a altura passa de 80 m; ou o GMG atende outros sistemas.
- **Prancha:** PPCI, unifilar do GMG e cargas atendidas.

### H. Elétrica e entrada de energia

**H‑AC30 — Agrupar circuitos de AC (o H‑P6 da squad): veredito**
- **Situação:** um circuito por split.
- **Proposta (H‑P6):** agrupar dois ou mais splits num circuito.
- **Embasamento:** NBR 5410 9.5.3.1 exige circuito independente para equipamento com corrente nominal acima de 10 A `[B]`. Correntes máximas Midea (220 V): 9k 4,9/6,3 A; 12k 6,4/8,6 A; 18k 9,0/9,5 A; 23k 11,8/10,6 A (só frio / quente‑frio) `[A]`. **O manual Midea (8.1) exige "circuito elétrico independente" com disjuntor de fácil acesso** e o diagnóstico de falhas manda "tomada única e exclusiva" `[A]`.
- **Veredito:** **não procede como regra** para split, por risco de garantia. **Condicional** em três casos: (a) multi‑split ou VRF, em que o circuito único é a arquitetura do fabricante; (b) evaporadoras VRF com alimentação comum permitida pelo manual (verificar o manual; não confirmado); (c) "espera" de infra cujo equipamento final é definido pela construtora e cujo manual permite.
- **Cross‑impact:** H‑AC2, H‑AC31.
- **Prancha:** quadro de cargas com a corrente de placa.

**H‑AC31 — Demanda de AC na entrada (CELESC/Enel) e efeito cascata no trafo (o H‑P7 da squad)**
- **Situação:** demanda de entrada que soma os splits de todos os apartamentos a 100 % por cima do critério de área.
- **Proposta:** recalcular pelo critério mínimo da distribuidora.
- **Variável:** capacidade (alto risco).
- **Embasamento CELESC N‑321.0003 (dez/2023):** DP = k·(D1 + D2…), com k = 1,2; D1 = F·Da; F pela Tabela 01 (diversidade pelo n.º de apartamentos); Da pela Tabela 02 (kVA pela área útil, **1,57 kVA até 70 m²**). A Tabela 07 (AC) vale só para comercial com atividades distintas; central de AC entra a 100 % (nota 2) e como carga especial De. O projetista **pode** adotar critério mais conservador, desde que não fique abaixo do da norma (5.6.1.2) `[A]`.
- **Embasamento Enel SP:** a GRI‑EDBR‑CNC‑GRI‑0018 v2 (04/09/2025) cancelou o LIG BT 2014 e diz que a demanda é "de inteira responsabilidade do Responsável Técnico", por "metodologias recomendadas pelas distribuidoras em documentos específicos". **Não localizei o documento de metodologia da Enel SP** `[A/lacuna]`.
- **Sanidade (100 apartamentos ≤ 70 m², CELESC):** D1 = 63,34 × 1,57 = 99,4 kVA; × 1,2 ≈ 119 kVA mais o condomínio. Se 70 % dos apartamentos rodarem 1,5 kW de AC ao mesmo tempo numa noite quente, são ≈ 105 kW só de AC `[C]`. **O mínimo da norma pode ficar abaixo do pico real.**
- **Economia:** um degrau de trafo e de alimentador (ex.: 300 → 225 kVA), mas só com memória de cálculo.
- **Riscos:** subdimensionar um prédio "todo climatizado".
- **NÃO procede quando:** o projetista já usa o critério da norma; ou o memorial de vendas promete "ar em todos os ambientes", o que tornaria temerário descer ao mínimo.
- **Cross‑impact:** H‑P7 (cascata) e elétrica.
- **Prancha:** memorial de cálculo de demanda (a Enel exige memorial detalhado).

**H‑AC32 — Um ponto de força (pela condensadora) × dois pontos**
- **Situação:** projeto com ponto de força na evaporadora e outro na condensadora.
- **Proposta:** um ponto só, conforme o modelo. Na Midea 42AFV a alimentação e o aterramento entram pela condensadora `[A]`.
- **Variável:** material/coordenação.
- **Economia:** um ponto por unidade. **Não quantificável sem contagem.**
- **NÃO procede quando:** o modelo ou a marca não está definido (infra seca); ou o fabricante alimenta pela evaporadora.
- **Prancha:** tabela de equipamentos com o modelo.

### I. Escopo e compra

**H‑AC33 — Infra seca × entrega com equipamento (níveis de infra)**
- **Situação:** o memorial diz "infraestrutura para ar‑condicionado" sem definir o que entra.
- **Proposta:** escolher e escrever o nível: (1) **espera** (dreno, ponto elétrico, passagem e base); (2) **frigorígena embutida** (cobre isolado, cabo de interligação, dreno, elétrica, sem equipamento); (3) **entregue com equipamento**.
- **Função:** permitir climatizar sem quebra.
- **Variável:** escopo.
- **Embasamento:** um caso de reclamação pública contra construtora mostra a disputa sobre o que é "infraestrutura" (previsão de carga, passagem e drenos × tubulação) `[C]`. O diâmetro depende da marca (Midea 12k 1/2"; Britânia 12k 3/8") `[A]`.
- **Sanidade:** dimensionar a infra para a **maior capacidade plausível** do ambiente; usar redução no lado de menor diâmetro só se o manual aceitar (não confirmado).
- **Economia:** passar do nível 2 para o 1 tira o cobre embutido, que é o maior custo. **Não quantificável sem levantamento.**
- **Riscos:** no nível 1, instalação aparente pelo morador e fachada; no nível 2, cobre parado meses com extremidades abertas e incompatibilidade com o aparelho comprado.
- **NÃO procede quando:** o nível já está no memorial de vendas (vira H‑P32/H‑P9, condicional jurídico).
- **Cross‑impact:** elétrica (H‑AC31), dreno.
- **Prancha:** memorial descritivo de vendas e detalhe da espera.

**H‑AC34 — Compra em escala e padronização de modelos**
- **Situação:** 6 modelos diferentes de evaporadora nas áreas comuns.
- **Proposta:** padronizar.
- **Variável:** compra.
- **Embasamento:** Categoria 22 da squad (o operador reenquadrou compra em escala).
- **Economia:** **trilha de compra, fora do montante de reengenharia.**

**H‑AC35 — Base da condensadora: laje técnica × suporte metálico em fachada**
- **Situação:** suportes de fachada em altura, que exigem andaime ou balancim para manter.
- **Proposta:** laje ou varanda técnica com base no piso e coxins.
- **Variável:** trajeto/geometria.
- **Embasamento:** NBR 16655‑1:2018 trata do projeto e instalação dos suportes da unidade externa até 18 kW `[B]`.
- **Economia:** suportes e custo de manutenção futura. **Não quantificável.**
- **Riscos:** área técnica sai da área privativa (arquitetura).
- **Prancha:** fachada e detalhe dos suportes.

### Quadro‑resumo

| ID | Padrão | Variável | Veredito padrão |
|---|---|---|---|
| H‑AC1 | Split × VRF | escopo | Condicional (opex; capex sobe com VRF) |
| H‑AC2 | N splits × multi | quantidade | Condicional (memorial) |
| H‑AC3 | Dutado × hi‑wall | escopo | Condicional (memorial) |
| H‑AC4 | Chiller ar × água | escopo | Estudo |
| H‑AC5 | Termoacumulação | tarifa | Opex, fora do montante |
| H‑AC6 | Free‑cooling | opex | Fora do montante |
| H‑AC7 | R‑32 × R‑410A | regulatório | Neutro (proteção futura) |
| H‑AC8 | Carga térmica calculada | capacidade | Condicional (só onde a construtora compra) |
| H‑AC9 | Combinação VRF ≤ 130 % | capacidade | Condicional |
| H‑AC10 | 1 evaporadora maior × 2 | quantidade | Condicional |
| H‑AC11 | Encurtar linhas | trajeto | **Procede** (contar linhas) |
| H‑AC12 | Cobre O ≤ 5/8" | material | **Procede** |
| H‑AC13 | Parede do cobre pelo manual | material | **Procede** (checar PS) |
| H‑AC14 | PE ≥ 120 °C × elastomérico | material | Procede em trecho interno |
| H‑AC15 | Espessura do isolamento por trecho | material | Procede nos dois sentidos |
| H‑AC16 | Alumínio | material | **Não procede** |
| H‑AC17 | Par pré‑isolado | material | Condicional |
| H‑AC18 | Prumada coletiva de dreno | trajeto | Condicional (acesso) |
| H‑AC19 | Pluvial × esgoto | coordenação | Correção |
| H‑AC20 | Eliminar bomba de dreno | trajeto | Procede (não em cassete) |
| H‑AC21 | Duto PIR | material | Condicional (Corpo de Bombeiros) |
| H‑AC22 | Difusores de catálogo | material | Condicional |
| H‑AC23 | ERV | escopo | Caso a caso |
| H‑AC24 | Garagem natural | geometria | Condicional |
| H‑AC25 | Vazão e controle de garagem | capacidade/opex | Procede pelo critério certo (SP ≠ SC) |
| H‑AC26 | Exaustão coletiva × individual | escopo | Condicional (IT 09) |
| H‑AC27 | Pressurizada × ventilada | segurança | Condicional (PPCI) |
| H‑AC28 | Inversor × damper | controle | **SP procede · SC não procede** |
| H‑AC29 | GMG e reserva ≤ 80 m (SP) | segurança | SP condicional · SC não procede |
| H‑AC30 | Agrupar circuitos (H‑P6) | quantidade | **Não procede** como regra |
| H‑AC31 | Demanda AC e trafo (H‑P7) | capacidade | Condicional (alto risco) |
| H‑AC32 | Um ponto de força | coordenação | Condicional (modelo) |
| H‑AC33 | Nível da infra seca | escopo | Decisão de memorial |
| H‑AC34 | Compra em escala | compra | Trilha de compra |
| H‑AC35 | Base em laje técnica | geometria | Condicional |

Fontes: Daikin RXF20‑42F (3P748643‑15S, 2025.08) https://www.daikin.eu/content/dam/document-library/installation-manuals/ac/split/rxf-f/RXF20-42F_Installation%20manual_3PPT748643-15S_Portuguese.pdf · Daikin 2MXM/3MXM/4MXM/5MXM (3P818734‑2, 2025.05) https://www.daikin.eu/content/dam/document-library/installation-manuals/ac/multisplit/2mxm-a8/2MXM68A8.3MXM-A8.4MXM-A8.5MXM-A8_Installation%20manual_3PPT818734-2_Portuguese.pdf · Daikin VRV 5 HR (4P684060‑1D, 2025.03) https://www.daikin.eu/content/dam/document-library/installation-manuals/vrv/rema-a/REMA-A.REYA(8.10.12.14.16.18.20)A_Installation.Operation%20manual_4PPT684060-1D_Portuguese.pdf · Daikin VRV IV RXYTQ‑T IM (cópia local `hvac/C-manuais/daikin-RXYTQ-TYF-installation.pdf`) · Midea/Springer AirVolution IOM 256.09.139‑A‑09/21 https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-springer-midea-airvolution-inverter/Manual%20de%20Instala%C3%A7%C3%A3o.pdf · Midea cassete 40KVQA (25609147‑C‑04/22) https://www.midea.com/content/dam/midea-aem/br/climatizacao/pisoteto-e-cassette/split-cassette-4-via-inverter-18-000-btuh-quentfrio/Manual%20de%20Instala%C3%A7%C3%A3o.pdf · Britânia R‑32 9/12k https://suporte.britania.com.br/hc/pt-br/article_attachments/45665735946772 · LG cassete BR IM 2023 e LG Multi V 5 IM (cópias locais em `hvac/C-manuais/`) · Lennox VRF EHB https://www.lennox.com/dA/c0b5822826/ehb_vpcs4m_hp_outdoor_575v_2412.pdf · Bosch VRF https://www.bosch-homecomfort.com/pt/media/country_pool/documentos/ar-condicionado/ft_vrf_af5301a_73-3.pdf · Midea VRF V8 service manual https://cdn.contentspeed.ro/pimromstal.websales.ro/cs-content/cs-docs/products/servicemanualmideavrfv8easyfiteu822hp_68607_31_1710986727.pdf · Daikin FAQ alumínio https://www.reclameaqui.com.br/empresa/daikin-mcquay-ar-condicionado/faq/ · WebArCondicionado alumínio https://webarcondicionado.com.br/tubulacao-em-aluminio-perde-a-garantia-do-fabricante-de-ar-condicionado · Kingspan Isoeste PIR‑ALU (cópia local `hvac/B-work/dl-dutos/isoeste-pir-alu`) · SINAPI caderno técnico de drenagem de AC 07/2024 (cópia local `hvac/C-manuais/sinapi-CT-drenagem-ar-condicionado`) · NBR 8160:1999 (cópia local `hvac/C-manuais/nbr8160-1999-copia`) · CELESC N‑321.0003 https://celesc.com.br/arquivos/normas-tecnicas/padrao-entrada/N-3210003.pdf · Enel GRI‑EDBR‑CNC‑GRI‑0018 v2 https://www.eneldistribuicao.com.br/ce/documentos/GRI-EDBR-CNC-GRI-0018%20-%20Fornecimento%20de%20Energia%20El%C3%A9trica%20em%20Tens%C3%A3o%20Secund%C3%A1ria%20de%20Distribui%C3%A7%C3%A3o%20at%C3%A9%201kV%20-%20Conex%C3%A3o%20coletiva.pdf · NBR 5410 9.5.3.1 https://www.osetoreletrico.com.br/?p=509 · CBPMESP IT 15/2025 Parte 9 https://bombeiros.rs.gov.br/upload/arquivos/202503/25171802-it-15-25-parte-9-situacoes-especificas-em-subsolos-e-edificacoes-sem-janelas.pdf · CBPMESP IT 09/2025 https://www.bombeiros.rs.gov.br/upload/arquivos/202503/25170826-it-09-25-compartimentacao-horizontal-e-compartimentacao-vertical.pdf · CBPMESP IT 11/2025 e IT 13/2025 (cópias locais `hvac/B-work/dl-vent/it11sp_2025.pdf` e `it13sp_2025.pdf`, Portaria CCB 003/800/25, DOE 20/03/2025) · CBMSC IN 9/2024 https://documentoscbmsc.cbm.sc.gov.br/uploads/95f9038e8f2451e50a6693d998ada729.pdf · CBMSC IN 10/2024 (cópia local `hvac/B-work/dl-vent/sc/in10.pdf`) · UFRGS VRF × split https://lume.ufrgs.br/handle/10183/79797 · UFRGS termoacumulação https://lume.ufrgs.br/handle/10183/25882 · PUC‑Rio termoacumulação https://www.maxwell.vrac.puc-rio.br/34588/34588_5.PDF · ABRAVA Maio 2025 https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf · CNI/Kigali https://noticias.portaldaindustria.com.br/posicionamentos/brasil-ganha-competitividade-com-aprovacao-de-decreto-que-reduz-uso-de-hfcs-avalia-cni/ · Armacell Tubolit Split https://local.armacell.com/fileadmin/cms/portugal/products/Tubolit-Split-2024-PT.pdf · NBR 16655‑1/‑3 (catálogo) https://www.target.com.br/produtos/normas-tecnicas/44541/nbr16655-1-instalacao-de-sistemas-residenciais-de-ar-condicionado-split-e-compacto-parte-1-projeto-e-instalacao · https://normas.com.br/visualizar/abnt-nbr-nm/12168/abnt-nbr16655-3-instalacao-de-sistemas-residenciais-de-ar-condicionado-split-e-compacto-parte-3-metodo-de-calculo-da-carga-termica-residencial · Reclame Aqui (caso de construtora) https://www.reclameaqui.com.br/j-bianchi-construtora/instalacao-da-infraestrutura-do-ar-condicionado_qFJDKz0x3NJlUaRM/

---

## 3. Análise crítica

Cinquenta blindspots e não conformidades recorrentes. As colunas são: o que é, **como identificar na prancha**, o embasamento e a confiança.

| # | Blindspot | Como identificar na prancha | Embasamento | Conf. |
|---|---|---|---|---|
| **Drenagem** |||||
| 1 | Dreno sem caimento ou sem suporte | Corte ou isométrico sem cota de caimento; dreno horizontal longo em forro | Midea cassete: caimento de ~2°, suportes a cada 1–1,5 m; editais pedem ≥ 1 % (divergência: ~2° ≈ 3,5 %) | A/B |
| 2 | Dreno no esgoto sem fecho hídrico | Prumada de dreno ligada ao tubo de queda de esgoto sem sifão | Midea cassete ("curva U ou S"); NBR 8160 (desconector, item não confirmado) | A |
| 3 | Interligação dreno → pluvial → esgoto | A mesma prumada recebe calha e dreno e desemboca no esgoto | NBR 8160:1999 4.1.3.1 (separador absoluto) | A |
| 4 | Cassete ou dutado sem ponto de dreno, ou com elevação além da bomba | Evaporadora de forro sem dreno desenhado; ponto > 700/750 mm acima | LG cassete: 700 mm; Midea: < 750 mm e ≤ 300 mm da unidade | A |
| 5 | Hi‑wall com dreno em contrapendente e sem bomba | Ponto de dreno acima da saída da evaporadora | Manuais (o dreno escoa por gravidade) | A/C |
| 6 | Dreno da condensadora (degelo em bomba de calor) não previsto | Varanda técnica sem ralo; condensadora quente‑frio sem dreno | Daikin RXF 4.2.3 (bujão e mangueira Ø16 mm) | A |
| 7 | Dreno descarregando em fachada ou na varanda de baixo | Saída livre em fachada | Daikin FTXZ: drenagem inadequada causa danos materiais | A/C |
| 8 | Dreno sem isolamento em forro (condensação) | Dreno em forro sem isolamento indicado | Daikin FTXZ: "isole‑a para evitar a condensação" | A |
| **Frigorígena** |||||
| 9 | Comprimento equivalente ou desnível acima do manual | Medir o trajeto e somar 0,3 m por curva (Midea); comparar com 15/20/25/30 m | Midea 6.1; Daikin RXF 5.1.2; Britânia | A |
| 10 | Diâmetro da infra incompatível com o aparelho provável | Infra única de 1/4–3/8 para dormitórios que podem receber 12k de marca que pede 1/2 | Midea × Britânia | A |
| 11 | Emenda mecânica (flange ou união) no meio do trajeto em R‑32 | Emenda em ambiente ocupado (detalhe de "união") | Daikin 2MXM: juntas permanentes no espaço ocupado | A |
| 12 | Sucção ascendente sem sifão | Condensadora acima da evaporadora, subida > 3 m sem sifão | Midea: sifão a cada 3 m de subida | A |
| 13 | Isolamento fino em forro ou varanda de clima úmido | 9–10 mm em trecho não climatizado | Daikin: ≥ 20 mm se > 30 °C e UR > 80 % | A |
| 14 | PE sem resistência a 120 °C na linha de gás | Memorial: "espuma de polietileno" sem temperatura | Daikin RXF/RXYTQ | A |
| 15 | Parede do cobre menor que o manual, ou tubo não homologado | Memorial sem espessura ou com "comercial" | Midea (0,80 mm; 550 psig); Daikin (≥ 0,8/1,0 mm) | A |
| 16 | Tubulação de alumínio | Memorial ou lista com "tubo de alumínio" | Daikin FAQ (garantia) | B |
| 17 | Carga de refrigerante do VRF × menor ambiente | Sistema VRF que atende lavabo, closet ou dormitório pequeno; dividir a carga total pelo volume do menor ambiente | NBR 16069:2018 e NBR ISO 5149 (RENABRAVA 13); R‑410A 0,44 kg/m³ (EN 378); R‑32 230 g/m³ (IEC 60335‑2‑40). Exemplo Daikin: 13,94 kg de R‑410A pedem sala ≥ 12,7 m² com pé‑direito de 2,5 m. Em split R‑32: sem restrição até 1,842 kg; acima disso, área mínima pela tabela do manual (LG, via Missão A) | A/B |
| 18 | VRF R‑32 sem válvulas de corte, alarme ou controle por ambiente | Lista sem BS com válvula e sem controle compatível em cada ambiente | Daikin VRV 5 (seção 13) | A |
| 19 | Dutado R‑32 com retorno pelo plenum do forro | Grelha de retorno no forro sem duto | Daikin VRV 5 ("NÃO utilize… teto falso como conduta") | A |
| 20 | Taxa de combinação VRF fora de 50–130 % | Σ das evaporadoras ÷ condensadora na tabela de equipamentos | LG Multi V 5; Midea; Lennox | A |
| 21 | Tronco VRF sem aumento de diâmetro em comprimento equivalente ≥ 90 m | Isométrico com distâncias longas e bitola de catálogo | Daikin RXYQ/RXYTQ | A |
| 22 | Cobre ≥ 3/4" especificado recozido | Memorial "em bobina" para tronco VRF | Daikin: ≥ 19,1 mm 1/2H | A |
| 23 | Furo de tubulação em viga não compatibilizado | Trajeto cruzando viga sem detalhe de furo ou passante | Coordenação; NBR 6118 sobre aberturas em vigas (item não confirmado) | C |
| **Condensadoras** |||||
| 24 | Afastamentos mínimos não atendidos | Nicho com largura ou profundidade abaixo do manual | Daikin RXF: > 150 mm/> 300 mm conforme o lado; Midea: 100 mm (aceita 30 mm) | A |
| 25 | Recirculação de ar quente (descarga contra veneziana ou parede) | Descarga voltada para veneziana próxima; veneziana sem % de área livre | Midea: kit defletor; texto técnico | A/C |
| 26 | Condensadoras empilhadas em poço fechado | Shaft ou poço de luz recebendo várias condensadoras | Divulgação técnica | C |
| 27 | Suporte de fachada sem projeto | Condensadora em fachada sem detalhe de suporte e ancoragem | NBR 16655‑1:2018 | B |
| 28 | Sem acesso para manutenção | Condensadora só acessível por balancim | Inferência e PMOC | C |
| 29 | Ruído junto a dormitório ou à divisa | Condensadora a menos de 2–3 m de janela de dormitório | NBR 10152:2017 (dormitório ~35 dB(A), via artigo); NBR 10151 para o entorno | B/C |
| **Elétrica** |||||
| 30 | Split sem circuito independente | Quadro de cargas com 2 ou mais splits num circuito | Manual Midea 8.1; NBR 5410 9.5.3.1 (> 10 A) | A/B |
| 31 | Ponto de força no lugar errado para o modelo | Ponto na evaporadora num modelo alimentado pela condensadora | Midea 42AFV | A |
| 32 | Infra elétrica pequena para o aparelho provável | Disjuntor e cabo do ponto de 9k num ambiente que pode receber 18–24k | CELESC Tabela 03 (24k = 2.500 W ≈ 12,6 A a FP 0,9); Midea 23k = 11,8 A | A/C |
| 33 | AC fora do quadro de cargas ou do cálculo de demanda | Pontos de AC sem circuito no quadro; AC central ou de áreas comuns fora de "cargas especiais" | CELESC N‑321.0003 (De a 100 %) | A |
| 34 | AC dos apartamentos somado por cima da demanda por área | Memorial com "splits × 100 %" além da Tabela 02 | CELESC 5.6.2 (ver H‑AC31) | A |
| 35 | Pressurização sem alimentação de segurança | Unifilar com a pressurização no quadro geral, sem GMG nem derivação independente | SP IT 13 4.3.5; SC IN 9 art. 102 §3 | A |
| **QAI e ventilação** |||||
| 36 | Área comum climatizada com split sem ar exterior | Salão ou academia com split e sem tomada de ar exterior ou ventilação | NBR 16401‑3:2008 (referência recomendada pelo CB‑055 desde que a edição de 2024 foi cancelada em 06/2025); NBR 17037 (CO₂ ≤ 700 ppm acima do externo, via ABRAVA) | B |
| 37 | Tomada de ar exterior perto de descarga | Tomada a poucos metros da descarga de garagem, churrasqueira ou exaustão | NBR 16401‑3 (tabela de distâncias, item não confirmado); referência ASHRAE 62.1 | C |
| 38 | Tomada de ar da pressurização mal posicionada | Veneziana com abertura abaixo, sob projeção do pavimento ou a menos de 2 m de abertura acima | SP IT 13 4.3.2 (2,5 m laterais, 5 m se abaixo do piso de descarga, 2 m acima, nada abaixo, fora da projeção); SC IN 9 art. 96 | A |
| 39 | Garagem "ventilada naturalmente" sem cálculo de aberturas | Nota "ventilação natural" sem quadro de áreas | SP IT 15 18.2.2 (0,006 m²/m³); SC IN 10 art. 24 §1 | A |
| 40 | Garagem mecânica em SC sem sensores de CO, rotina e vazão por vaga | Exaustão com comando manual ou temporizador; vazão em "trocas/h" | SC IN 10 art. 24 §§2–4 e §6 | A |
| 41 | Garagem mecânica em SP com controle por CO que desliga | Lógica de CO on/off sem base municipal | SP IT 15 18.2.4 ("ininterruptamente") | A |
| 42 | Descarga da exaustão de garagem junto a janelas, calçada ou tomada de ar | Saída de duto no térreo junto a acesso | Inferência e boa prática | C |
| 43 | Prumada de ventilação de banheiro ou churrasqueira em material combustível | PVC na prumada coletiva | SP IT 09/2025 5.3.9.1.1 (incombustível) | A |
| **Incêndio** |||||
| 44 | Duto atravessando compartimentação ou entrepiso sem damper corta‑fogo | Duto cruzando parede corta‑fogo ou laje sem símbolo de registro | SP IT 09/2025 4.3.7.1–4.3.7.7 e 5.3.5 (ensaio NBR 17136; comando por detecção NBR 17240 fora de indústria e depósito; falha segura) | A |
| 45 | Pressurização sem controle de sobrepressão | Escada sem damper de alívio e sem inversor com sensor | SP IT 13 4.3.6 (um dos dois); SC IN 9 art. 99 + art. 101 (os dois) | A |
| 46 | Projeto SC "copiado de SP" (um ventilador, sem GMG) | Pressurização com um motoventilador e sem GMG em SC | SC IN 9 arts. 101–102 | A |
| 47 | Casa de máquinas de pressurização em subsolo sem antecâmara de segurança | Casa de máquinas acessada direto da garagem | SP IT 13, item 4.3.1 (texto lido; subitem não confirmado); SC IN 9 art. 94 §1 | A |
| 48 | Cabos ou tubulações dentro do duto de pressurização; duto sem TRRF | Eletrocalha no shaft de pressurização | SC IN 9 arts. 97–98 (proibido), art. 94 VIII (TRRF de 90 min); SP IT 13 (2 h) | A |
| **Projeto e documentação** |||||
| 49 | Carga térmica por regra de bolso, sem memorial | Equipamento "por área", sem memorial | NBR 16655‑3:2019; NBR 16401‑1:2024 | B |
| 50 | Memorial de vendas vago ("infraestrutura para AC") | Memorial sem lista do que é entregue | Caso público de reclamação | C |

**Notas de uso:**
- Itens de segurança (#35, #38, #44–48) vão para o **Volume 2** como "a confirmar com o projetista" (R22.15). Não são card de economia.
- Qualquer item que dependa da NBR 16401‑3 (#36, #37) precisa primeiro resolver o status da norma (§6).

Fontes: as mesmas da §2, mais: RENABRAVA 13 (cópia local `hvac/A-fontes/renabrava13.pdf`) · Daikin "Adopting R‑32 VRV technology" (março de 2026; cópia local `hvac/A-fontes/daikin-r32-vrv-guide.pdf`) · EN 378 (resumo) https://conseils.xpair.com/consulter_savoir_faire/climatisation-plusieurs-locaux/norme_europeenne_en_378.htm · Panasonic VRF IOM (RCL de 25 lb/1.000 ft³) https://iaq.na.panasonic.com/hubfs/PCI%20IAQ%20-%20North%20America%20US/Resources/Installation%20Instructions%20-%20U36LE1U6%20(PDF).pdf · NBR 16069 (catálogo) https://www.normas.com.br/visualizar/abnt-nbr-nm/29445/nbr16069-seguranca-em-sistemas-frigorificos · NBR ISO 5149‑2 https://www.normas.com.br/visualizar/abnt-nbr-nm/13335/abnt-nbriso5149-2-sistemas-de-refrigeracao-e-bombas-de-calor-seguranca-e-requisitos-ambientais-parte-2-projeto-construcao-ensaios-identificacao-e-documentacao · NBR 10152 (artigo) https://www.even3.com.br/anais/international-congress-exposition-noise-control-engineering/1074262-airborne-sound-insulation-of-facades-and-the-criteria-for-the-interior-sound-pressure-level-in-dormitories-in-br/ · CBIC (revisão NBR 10152) https://cbic.org.br/inovacao/2017/11/27/norma-de-acustica-tem-revisao-publicada-pela-abnt/ · Daikin FTXZ https://www.daikin.eu/content/dam/document-library/installation-manuals/ac/split/ftxz-n/FTXZ-N,RXZ-N_3P338604-2E_Installation%20manual_Portuguese.pdf · ABRAVA, comunicado QAI de 05/08/2024 (cópia local `hvac/A-fontes/abrava-comunicado-qai-2024.pdf`) · NBR 16401‑3 (catálogo) https://www.normas.com.br/visualizar/abnt-nbr-nm/27411/abnt-nbr16401-3-instalacoes-de-condicionamento-de-ar-sistemas-centrais-e-unitarios-parte-3-qualidade-do-ar-interior

---

## 4. Onde o orçamento de HVAC estoura, quem é dono de cada escopo e o que o orçamentista esquece

### 4.1 Itens que viram aditivo

| Item | Por que estoura | Dono típico | O que precisa estar escrito | Fonte |
|---|---|---|---|---|
| Carga adicional de refrigerante | O orçamento considera só a carga de fábrica (5 a 10 m) | Instaladora | g/m por modelo × metros acima do trecho de fábrica (Midea 9–12 g/m acima de 7,5 m; Daikin R‑32 0,020 kg/m acima de 10 m; Britânia 15 g/m acima de 5 m) | A |
| Teste de estanqueidade, nitrogênio e vácuo | Mão de obra e insumos invisíveis | Instaladora | Procedimento da NBR 16655‑2:2018 e do manual (Daikin: N₂ ≥ 2 bar, recomendado 30 bar; vácuo de −0,1 MPa por 2 h e espera de 1 h) | A/B |
| Start‑up e comissionamento do fabricante (VRF) | Garantia condicionada | Instaladora, com o fabricante cobrando | "Partida inicial por credenciado" no contrato (Midea: só profissionais treinados instalam e dão a partida) | B |
| Garantia condicionada a instalador autorizado | Instalador "barato" anula a garantia | Construtora (contratação) | Exigir credenciamento; Britânia: instalação por não autorizados pode cancelar a garantia | A |
| TAB (teste, ajuste e balanceamento) | Fora da proposta da instaladora | Instaladora ou terceiro | Escopo e normas de referência (item da NBR 16401‑1 não confirmado) | C |
| Frete, içamento e guindaste | Condensadora VRF ou chiller na cobertura | Construtora ou instaladora | Peso, cota e janela de içamento no cronograma | C |
| Bases, coxins e suportes | "Não incluso" típico | Construtora (civil) ou instaladora | Detalhe de base e suporte (NBR 16655‑1) | B |
| Furos, passantes e shafts | Furo em viga ou laje sem previsão | Construtora (estrutura) | Compatibilização antes da concretagem | C |
| Dampers corta‑fogo e interface com a detecção | Ficam "entre" HVAC e incêndio | Construtora (PPCI) e instaladora | Lista de dampers e ponto de comando na central (IT 09 4.3.7.4) | A |
| Pressurização: GMG, ventilador reserva, inversor e testes | SC exige mais que SP | Construtora | Enquadrar pela IN 9 (SC) ou pela IT 13 (SP) antes de orçar | A |
| Exaustão de garagem: sensores de CO e quadro | SC exige sensor e lógica | Construtora | IN 10 art. 24 | A |
| Alimentação elétrica dos equipamentos | A elétrica orça o ponto e o HVAC orça o equipamento; o disjuntor some | Elétrica | Matriz de interface por equipamento | C |
| Proteção mecânica e UV da linha externa | Fita ou calha de acabamento esquecida | Instaladora | Daikin: tubagem "numa conduta" ou com "fita de acabamento" | A |
| Controle central e automação | Listado como opcional | Instaladora | Definir no memorial | C |
| ART | Projeto e execução | Cada responsável técnico | ART de projeto e de execução (Lei 6.496/1977) | C |
| PMOC e laudos de QAI | Custo recorrente do condomínio | Condomínio (proprietário do sistema) | Lei 13.589/2018: "edifícios de uso público e coletivo"; o limite de 60.000 BTU/h para responsável técnico vem da Portaria MS 3.523/1998 (via CREA‑SC); a NBR 17037 substituiu a RE 09 em 25/07/2024 (ABRAVA) | A/B |
| Ferramentas e capacitação para R‑32 | Equipe sem preparo | Instaladora | RENABRAVA 13 | B |

### 4.2 Matriz de dono de escopo

| Escopo | Construtora | Instaladora de HVAC | Morador | Condomínio |
|---|---|---|---|---|
| Projeto de HVAC e PPCI | dono | — | — | — |
| Infra seca, nível 1 ou 2 (H‑AC33) | dono (pelo memorial) | executa | — | — |
| Equipamento do apartamento (nível 1 ou 2) | — | — | dono | — |
| Ligação do equipamento à infra | — | instalador do morador | contrata | regras de fachada |
| Áreas comuns (equipamento e start‑up) | dono até o habite‑se | executa | — | dono depois da entrega (PMOC) |
| Pressurização, dampers e garagem | dono | executa | — | operação e testes (SC: semanais ou 3×/dia, art. 102) |
| PMOC | — | — | — | dono |

**O que vai no memorial descritivo de vendas** (o que resolve a disputa da §3 #50): o nível da infra (1, 2 ou 3) por ambiente; os diâmetros e a capacidade máxima prevista por ambiente; o ponto elétrico (tensão, disjuntor e se o circuito é independente); o destino do dreno; a posição da condensadora; e a restrição de fachada. A premissa de marca, quando o diâmetro depende dela, também tem de constar.

Fontes: Lei 13.589/2018 https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13589.htm · CREA‑SC (PMOC) https://portal.crea-sc.org.br/lei-garante-melhor-qualidade-do-ar-nas-areas-climatizadas/ · ABRAVA, comunicado QAI de 05/08/2024 (local) · NBR 16655‑2 (catálogo) https://www.target.com.br/produtos/normas-tecnicas/44542/nbr16655-2-instalacao-de-sistemas-residenciais-de-ar-condicionado-split-e-compacto-parte-2-procedimento-para-ensaio-de-estanqueidade-desidratacao-e-carga-de-fluido-frigorifico · manuais Daikin, Midea e Britânia (§2) · CBMSC IN 9 e IN 10 · CBPMESP IT 09 e IT 13 (§2)

---

## 5. Casos e benchmarks publicados no Brasil

| Caso | Números | Tipo | Conf. |
|---|---|---|---|
| Prédio residencial em Porto Alegre, VRF × split (UFRGS, 2013) | VRF −25,6 % de energia; retorno do investimento "não satisfatório" | Simulação | B |
| Edifício público no ES, diagnóstico energético (SEGER) | Troca de split por VRF: −40 % de energia (estimativa simplificada, sem análise financeira) | Estudo | B/C |
| Residência em Foz do Iguaçu (EnergyPlus) | VRF −14,76 % no AC e −10,11 % no consumo total | Simulação | B |
| Edifício comercial (IFES) | VRF ≈ 64 % do consumo do split; retorno de ~57 meses | Estudo | B/C |
| Residência em Porto Alegre (monografia de 2023) | Capex do VRF +37,5 %; retorno de ~4 anos | Projeto acadêmico | C |
| Termoacumulação numa fábrica em Gravataí (UFRGS) | Economia anual de ~24 % (~27 % nos meses quentes) | Projeto | B |
| Limite de refrigerante R‑410A × R‑32 (guia Daikin, 03/2026) | 13,94 kg de R‑410A exigem sala ≥ 12,7 m² (pé‑direito de 2,5 m); o equivalente em R‑32 com válvulas de corte exige ≥ 3,08 m² | Guia de fabricante | B |
| Potência típica de split (CELESC, Tabela 03) | 9k 850 W · 12k 1.200 W · 18k 1.700 W · 24k 2.500 W · 36k 4.100 W | Norma de concessionária | A |
| Revisão da NBR 16401 (ABRAVA, maio de 2025) | Cerca de 50 reuniões; 2 consultas nacionais (02/2022 e 12/2023); publicada em 19/11/2024; inconsistências nos itens 5.3 e Anexo D da parte 3 | Revista do setor | B |

**Não encontrei** casos da Revista do Frio nem da revista Climatização & Refrigeração com números de engenharia de valor em edifício residencial. O orçamento de buscas na web da sessão acabou antes dessa busca dirigida. É uma lacuna, não uma constatação de que esses casos não existem.

Fontes: https://lume.ufrgs.br/handle/10183/79797 · https://seger.es.gov.br/Media/Seger/SUDEM/DIAGN%C3%93STICO%20ENERG%C3%89TICO%20DO%20EDIF.%20F%C3%81BIO%20RUSCHI%20-%20CEAPPGG-ES.pdf · https://www2.fag.edu.br/coopex/arquivos/producao/15935468355efb98535cc75.pdf · https://repositorio.ifes.edu.br/server/api/core/bitstreams/ab1f3eaa-3057-4939-88f2-d45b82bc7ddc/content · https://repositorio.animaeducacao.com.br/handle/ANIMA/34447 · https://lume.ufrgs.br/handle/10183/25882 · https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf · CELESC N‑321.0003 (§2) · guia Daikin R‑32 (local)

---

## 6. Lacunas e incertezas

1. **Status da NBR 16401‑3 em outubro de 2026.** Nova edição em 11/2024 e "cancelada sem substituição" em 06/2025 `[A]`. O comitê recomenda usar a edição de 2008 até a nova revisão `[B]`, segundo a Missão A, que não conseguiu confirmar no abntcatalogo.com.br. Não sei se saiu edição nova entre 06/2025 e 10/2026. Isso afeta o ar exterior, a filtragem e as distâncias entre tomada de ar e descarga.
2. **Metodologia de demanda da Enel SP.** A GRI‑0018 v2 cancelou o LIG BT 2014 e remete a "documentos específicos" que não localizei. O H‑AC31 em SP fica sem critério confirmado.
3. **Ventilação de garagem pelo código municipal.** Em SP, a Missão A leu os Anexos I a III da Lei 16.642/2017 e o anexo do Decreto 57.776/2017: não há vazão nem n.º de renovações; o item 5.3 só diz "observadas as normas pertinentes" `[A]`. Logo vale a IT 15/2025 Parte 9, 18.2.2 e 18.2.4. Em Florianópolis (LC 60/2000) também não encontrei regra; aplico a IN 10/2024 art. 24 II, mas isso é interpretação `[C]`. São José e Palhoça não foram verificadas.
4. **NBR 5410 9.5.3.1** veio de fonte secundária (edição de 2004). Não confirmei se a revisão mais recente manteve o número e a redação.
5. **A IT 09/2025 5.3.9 (prumadas de banheiro) se aplica a residencial A‑2?** Depende de a edificação exigir compartimentação vertical pelo Regulamento (Decreto 69.118/2024), que não li.
6. **NBR 10152:2017.** O valor de 35 dB(A) para dormitório veio de artigo acadêmico, não da tabela da norma.
7. **Distâncias de tomada de ar exterior** (NBR 16401‑3, ASHRAE 62.1). Não li a tabela.
8. **Custos.** Nenhuma economia em R$ foi estimada aqui, de propósito (R10.3). Os preços são do agente de preços e as quantidades vêm do levantamento.
9. **VRF: alimentação comum de evaporadoras** e uso de redução no cobre da infra seca. Não confirmei nos manuais.
10. **Duto PIR** e a aceitação pelo Corpo de Bombeiros (controle de materiais de acabamento e revestimento). Não confirmado.
11. **Vazão de condensado.** Os números são cálculo próprio a partir do calor latente. Os estudos medidos que vi citados (1,5 L/h em 9k; ~4,8 L/h por evaporadora em SP) não tiveram a fonte identificada com precisão.

---

## 7. O que um levantador ou analista de projeto erra aqui

1. **Aplicar a regra de SP numa obra de SC, ou o contrário,** na pressurização (inversor × damper, GMG, reserva), na garagem (CO × "ininterruptamente") e no tipo de escada. É o erro mais caro e o mais provável com um catálogo genérico.
2. **Citar "NBR 16655" para o limite de refrigerante por ambiente.** O certo é NBR 16069 e NBR ISO 5149 (RENABRAVA 13), com IEC 60335‑2‑40 e EN 378 como referência de projeto.
3. **Levantar o cobre pela planta, sem as curvas.** O limite do fabricante é por comprimento **equivalente** (Midea: +0,3 m por conexão). A carga adicional se conta por metro além do trecho de fábrica.
4. **Assumir um diâmetro "padrão" por capacidade.** O mesmo 12k usa 3/8" ou 1/2" na sucção conforme a marca.
5. **Levantar "isolamento 9 mm" para tudo.** O manual pede ≥ 13 mm no gás do multi‑split e ≥ 20 mm em ambiente acima de 30 °C com UR acima de 80 %.
6. **Tratar o dreno como item menor.** Bomba (limites de 700/750 mm), sifão, destino (pluvial ou esgoto, nunca os dois), isolamento em forro e dreno de degelo da condensadora quente‑frio entram no levantamento.
7. **Somar o AC dos apartamentos por cima da demanda por área da CELESC**, ou, no erro inverso, **"economizar" trafo descendo ao mínimo da norma** num prédio com AC em todos os ambientes.
8. **Usar o H‑P6 (agrupar circuitos) em split.** Contraria o manual do fabricante, e com isso a garantia.
9. **Esquecer as interfaces:** dampers corta‑fogo e comando pela central de detecção; alimentação de segurança da pressurização; ponto de força no lado certo para o modelo.
10. **Escrever "infraestrutura para AC" sem nível nem premissa.** Sem nível definido, não há como levantar, orçar nem defender o escopo numa reclamação.
11. **Transformar opex em capex.** Termoacumulação, free‑cooling, controle de garagem por CO, ERV e eficiência do VRF não entram no montante de reengenharia (R10.6).
12. **Confiar no status de norma mostrado por loja de normas.** As páginas trazem avisos genéricos de "cancelada" ao lado de "vigente". Confirme no catálogo da ABNT.
