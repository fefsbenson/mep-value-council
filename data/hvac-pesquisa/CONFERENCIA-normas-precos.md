# Conferência independente: normas, SP × SC, interfaces elétricas, preços e coerência (HVAC)

**Data:** 20/10/2026. **Conferente:** independente; não participou da pesquisa e não editou nenhum arquivo da squad.
**Escopo:** `data/hvac-referencia.md` (§1–4 e 7), `data/norms-reference.yaml` (bloco `hvac:`), `data/precos-hvac-referencia.yaml`,
`data/reengineering-catalog.md` (PADRÕES DE HVAC, H-P6, H-P36), `agents/hvac-specialist.md` e `tasks/levantar-hvac.md`.
**Método:** cada afirmação foi refeita no documento primário da biblioteca (`$MVC_BIBLIOTECA/hvac/`), com
`pdftotext` (bruto e `-layout`) e imagem de página quando a extração saiu truncada (fórmula CELESC, fl. 31). O SINAPI foi
lido direto no `ref.xlsx` 09/2026 (abas ISD, CSD e Analítico), com um parser próprio, **sem usar os TSV da frente de preços**.
As medianas de loja foram recalculadas a partir dos JSONL brutos (`D-work/raw/`), com filtro próprio. Os dossiês (A, B, D, E)
não foram usados como fonte, só para entender a origem de uma divergência.
Scripts e extrações do conferente: `scratchpad/hvac/conf/`.

---

## (a) Placar

| Bloco | Afirmações conferidas | CONFERE | DIVERGE | NÃO LOCALIZADO | FONTE AMBÍGUA |
|---|---:|---:|---:|---:|---:|
| 1. SP × SC (ITs 2025 SP, IN 9 e IN 10 SC, LC 786, COE-SP) | 36 | 32 (6 com ressalva) | 3 | 1 | 0 |
| 2. Normas e legislação | 21 | 16 (1 com ressalva) | 1 | 4 | 0 |
| 3. Interfaces elétricas | 9 | 7 | 1 | 0 | 1 |
| 4a. Preços SINAPI (códigos, SP e SC) | 52 códigos | 52 (1 com ressalva) | 0 | 0 | 0 |
| 4b. Afirmações derivadas do SINAPI (alertas, diferenciais) | 5 | 4 | 1 | 0 | 0 |
| 4c. Medianas de loja recalculadas (JSONL) | 13 famílias (40 valores) | 12 (4 com ressalva) | 1 | 0 | 0 |
| 5. Coerência entre arquivos | 9 | 6 | 3 | 0 | 0 |
| **Total** | **145** | **129** | **10** | **5** | **1** |

**Gravidade (10 divergências + 1 fonte ambígua, linhas D1–D11):** 1 alta (D1), 2 médias (D2, que é a fonte ambígua, e D3)
e 8 baixas.

---

## (b) Divergências

| # | Arquivo da squad e trecho | Valor afirmado | Valor na fonte | Citação literal curta | Fonte e página/artigo | Gravidade |
|---|---|---|---|---|---|---|
| D1 | `hvac-referencia.md` §2 (tabela, "Eficiência": "Equipamento: Portaria 269/2021 (IDRS)"); §4.9 ("Portaria Inmetro 550/2026 (revogaria a 269) só vista em notícia"); §8 item 4 ("Portaria Inmetro 550/2026: só notícia"); `norms-reference.yaml` `refrigerantes_e_eficiencia` ("INMETRO Portaria 269/2021 (IDRS): classe A…") | A 269/2021 é tratada como regra vigente; a 550/2026 aparece como "só notícia" | A Portaria Inmetro 550, de 10/09/2026, está no DOU de 11/09/2026 (ed. 172, seção 1, p. 48), entrou em vigor na publicação e **revogou a 269/2021** (e as 179/2022, 230/2022 e 672/2025). Escopo: split até 17,58 kW; dutos e multi-split excluídos. Prazos: fabricantes comercializam só com a Tabela A.3 a partir de 31/12/2026; o varejo a partir de 31/12/2027 | "Art. 16. Ficam revogadas, na data de vigência desta Portaria, as Portarias Inmetro: I - nº 269, de 22 de junho de 2021…"; "Art. 17. Esta Portaria entra em vigor na data de sua publicação." | `A-fontes/p550.html` (`p550.txt`), arts. 3º, 12, 13, 16 e 17. O próprio dossiê A §7.1 já registra a leitura do DOU (confiança A), e o guia não acompanhou | **Alta.** Citação de portaria revogada no arquivo de "normas vigentes", o tipo de erro que o guia proíbe no §9.10. Os números de IDRS (5,50 → 7,00 em 01/01/2028) seguem corretos pela INI-C |
| D2 | `hvac-referencia.md` §1.10 ("Na CELESC, o AC dos apartamentos já está na demanda por área (N-321.0003)"); `reengineering-catalog.md` H-AC31 ("CELESC já embute o AC na demanda por área"); §5 #34 ("AC somado por cima da demanda por área … CELESC 5.6.2") | O AC "já está" na Tabela 02 | **Fonte ambígua.** A norma não diz em lugar nenhum que a Tabela 02 inclui o AC. O apartamento entra só por `Da` (Tabela 02, por área), e a norma não tem parcela de AC para apartamento. "Embutido" é inferência a partir dessa ausência. A norma ainda autoriza critério próprio maior (5.6.1.2), de modo que somar o AC por cima é conservador, não é não conformidade | "Da : Demanda por apartamento em função de sua área útil, conforme Tabela 02"; "De : Demanda das cargas especiais (centrais de refrigeração ou aquecimento…)"; Tab. 07, nota 1: "Aplicável à edificação comercial com salas e lojas de atividades distintas" | `B-work/dl-elet/celesc-N-3210003.pdf`, 5.6.1.2 e 5.6.2 (fl. 31–32), Tab. 02 (fl. 66), Tab. 07 (fl. 71) | **Média.** É a base do H-AC31 e do ponto cego #34. Melhor escrever: "a CELESC não tem parcela de AC para apartamento, e a demanda vem só da área (Tab. 02)" e deixar a leitura "já embutido" como interpretação (C) |
| D3 | `hvac-referencia.md` §9.15 ("piso-teto SINAPI 30–80 % acima do varejo"); `precos-hvac-referencia.yaml` `piso_teto_inverter.alerta` ("SINAPI de piso-teto inverter fica 30–80 % ACIMA do varejo") | Todo piso-teto inverter do SINAPI fica acima do varejo | Vale só para os códigos **ciclo frio** 42416–42421 (24k 9.388,20 = +67 %; 36k 10.606,67 = +30 %; 48k 14.578,08 = +40 % sobre a mediana só frio). O código **39826**, piso-teto inverter **quente/frio** 24k, sai a SP 5.077,67 / SC 6.023,17, ou seja, **15 % abaixo** da mediana Q/F de varejo (6.007) | "AR-CONDICIONADO SPLIT INVERTER, PISO TETO, 24000 BTU/H, QUENTE/FRIO, 60HZ, CLASSIFICACAO ENERGETICA A - SELO PROCEL…" SP = 5077.67 | `D-work/sinapi/ref.xlsx`, aba ISD, cód. 39826 (e 42417/42419/42420) | **Média.** Quem aplicar o alerta ao 39826 erra no sentido contrário. Escrever "códigos de ciclo frio 42416–42421" |
| D4 | `hvac-referencia.md` §3, linha "Portas abertas no cálculo" (SP): "residencial ≤ 80 m: 1; demais: 2" | 2 portas para todas as outras ocupações | Serviço profissional (D) até 21 m também usa **1** porta | Anexo B, grupo D: "Até 21 m(5) \| 1" | `B-work/dl-vent/it13sp_2025.pdf`, Anexo B, p. 14 | Baixa |
| D5 | `hvac-referencia.md` §3, linha "GMG" (SP): "dispensado no residencial ≤ 80 m (alimentação independente); 4 h nos demais" | GMG de 4 h em todas as outras ocupações | GMG também dispensado para D até 21 m com pavimento < 750 m² e para E (educacional) até 30 m. Convento acima de 12 m exige GMG (nota 3) | Anexo B, D: "NÃO (A. pav < 750 m²)"; E até 30 m: "NÃO"; nota 5: "Edificações isentas de uso do grupo motogerador desde que a área de cada pavimento seja inferior a 750 m²" | Idem, Anexo B e notas, p. 14 | Baixa (o foco é residencial) |
| D6 | `hvac-referencia.md` §1.12 ("Damper corta-fogo é obrigatório em travessia de compartimentação (IT-09 SP…)"); §4.3 ("em toda travessia de compartimentação") | Damper em toda travessia | Na travessia de **entrepiso**, a IT-09 admite duto **protegido em toda a extensão** sem damper, com damper só nas derivações. É uma alternativa de projeto (e uma possível reengenharia) que o guia omite | 5.3.5.2: "Os dutos … que não são dotados de registros corta-fogo (EI) na transposição dos entrepisos, devem possuir proteção em toda a extensão … as derivações existentes nos pavimentos devem ser protegidas por registros corta-fogo (EI)" | `B-work/dl-dutos/it09-2025.pdf`, item 5.3.5.2 | Baixa |
| D7 | `hvac-referencia.md` §1.10 ("A Enel SP (GRI-0018 v2, 2025) cancelou o LIG BT") | LIG BT cancelado | A GRI-0018 v2 (08/09/2025) cancela **o conteúdo de entrada coletiva em BT** do LIG BT e de outros documentos, não o livro inteiro. O resto da afirmação confere: não há tabela de demanda de AC e o método fica com o RT | "Enel São Paulo: LIG BT – Livro de Instruções Gerais … 12° Edição 2014 … - Cancela conteúdo referente a entrada coletiva em baixa tensão dos respectivos documentos." | `B-work/dl-elet/enel-coletiva.txt` (GRI-0018 v2), item 2, p. 3 | Baixa |
| D8 | `precos-hvac-referencia.yaml` `dreno.mangueira_cristal_1_2: {preco: 5.90, n: 5, … confianca: A}` | Mediana de loja 5,90; n = 5; confiança A | A lista de cálculo inclui **5,36, que é o SINAPI 37458 SP** e não uma oferta de loja, e omite o rolo de 50 m da Webcontinental (308,90 → 6,18/m). Só com ofertas de loja, a mediana é **6,18** (+4,7 %). Das 5 ofertas, 4 são o mesmo anúncio em embalagens de 1/5/20/50 m, em **2 lojas**: pelo critério do próprio arquivo (A exige ≥ 3 lojas), a confiança é B/C | Ofertas: Webcontinental 5,90 (1 m), 30,90 (5 m), 123,90 (20 m), 308,90 (50 m); Frigelar Plasbohn 152,42 (50 m) = 3,05 | `D-work/raw/dreno.jsonl`; `D-work/scripts/stats_misc.py` (lista com 5,36) | Baixa |
| D9 | `agents/hvac-specialist.md` framework_1: "data/hvac-referencia.md §5 (50 blindspots…)" | 50 | O §5 do guia tem **54** linhas | — | `hvac-referencia.md` §5 (#1 a #54) | Baixa |
| D10 | `reengineering-catalog.md`, cabeçalho de PADRÕES DE HVAC: "Detalhe completo (situação, proposta, embasamento, sanidade, quando NÃO procede, cross-impact) em data/hvac-referencia.md §6" | O detalhe completo está no guia §6 | O §6 do guia é uma tabela-resumo e remete aos "Cards completos: hvac-pesquisa/E-reengenharia-analise-critica.md §2". O ponteiro do catálogo leva a um resumo | — | `hvac-referencia.md` §6 (1ª frase) | Baixa |
| D11 | `reengineering-catalog.md` H-AC15 ("9 mm ventilado × 13–20 mm em forro úmido"); agente ("forro e varanda úmidos 13–20 mm") × guia §5 #13 ("Daikin ≥ 20 mm a > 30 °C e UR > 80 %") | 13–20 mm | O guia fixa ≥ 20 mm (Daikin) na mesma condição. Os dois arquivos derivados dão uma faixa que começa abaixo do mínimo citado no guia | — | Comparação interna; manual Daikin não reconferido aqui | Baixa |

---

## (c) O que confere (lista compacta; "(r)" = confere com ressalva)

### 1. SP × SC
- **IT-13/2025 SP** (`B-work/dl-vent/it13sp_2025.pdf`):
  - ΔP 50 Pa (1 estágio) ou 15/50 (2 estágios) e máximo de 60 Pa com todas as PCF fechadas (Anexo A Tab. 1; 4.1.5.1).
  - ≥ 1,0 m/s na porta aberta (4.1.6.4).
  - Portas abertas: residencial ≤ 80 m = 1 e > 80 m = 2 (Anexo B).
  - Antecâmara só para residencial ≥ 120 m e demais ≥ 90 m (nota 6).
  - GMG dispensado no residencial ≤ 80 m, com "alimentação independente do consumo geral" (Anexo B; 4.3.5); autonomia de 4 h (Anexo B).
  - Ventilador único permitido no residencial ≤ 80 m, escritório ≤ 60 m e escola ≤ 30 m (4.3.1).
  - "Alternativamente ao registro de sobrepressão, podem ser adotados sistemas que modulem a capacidade dos ventiladores … (variador de frequência)" (4.3.6).
  - "Registros corta-fogo não devem ser usados na rede de dutos de tomada ou distribuição do ar de pressurização" (4.3.3).
  - QTS = QT × 1,4 (duto metálico) ou × 1,5 (alvenaria **ou misto**) (4.1.6.6, Eq. 5).
  - Escape em 2 faces com 15 % da vazão de uma PCF aberta (4.3.8) (r: a IT diz "de preferência" em duas faces).
  - Velocidade de duto: chapa ≤ 15 m/s, alvenaria/gesso ≤ 10, captação ≤ 8 (4.1.5.3).
  - Resistência ao fogo de 2 h nos dutos (4.2.5; 4.3.3).
  - O HVAC desliga pelo mesmo sinal que aciona a pressurização (4.2.4).
  - Antecâmara na casa de máquinas em subsolo (4.2.5).
  - Tomada de ar: 2 m das aberturas acima, nada abaixo, fora da projeção do pavimento superior (4.3.2).
  - Folga de PCF corrigida no comissionamento (4.5.3).
  - Tab. 2 de PCF: 1,64 / 0,03 / 0,04 m².
  - Detecção (r: o Anexo B lista também os ambientes com acesso direto, a casa de máquinas e a sala do GMG, não só hall e corredores).
  - Base Decreto 69.118/24 (nota 1 do Anexo B); "Atualizada pela Portaria nº CCB 003/800/25 … DOE de 20 de março de 2025".
- **IT-11/2025 SP:**
  - Tab. 3 (Anexo C): A-2 acima de 30 m = PF.
  - Nota (1): EP de 30 a 50 m com pavimento ≤ 750 m².
  - 4.7.12: as pressurizadas "podem sempre substituir as escadas enclausuradas protegidas (EP) e as escadas enclausuradas à prova de fumaça (PF)".
- **IT-15/2025 Parte 9 SP:**
  - 18.2.2: 0,006 × volume, "em duas extremidades opostas" (r: só vale sem regra municipal, 18.2.1).
  - 18.2.4: "garantir ininterruptamente a renovação de 05 (cinco) volumes … não havendo a necessidade de acionamento por meio de sistema de detecção".
  - 18.2.5: ocupações de até 50 m² no subsolo.
  - 18.3.1.2: controle de fumaça com 10 trocas/h, acionado por detecção.
- **IT-38/2025 SP:**
  - 2.2: as cozinhas de apartamento não são profissionais "desde que não haja um sistema de exaustão comum para mais de uma cozinha individual" (r: a aplicação depende também do 2.1, isto é, área > 750 m² ou altura > 12 m e equipamentos moderados, severos ou a combustível sólido).
  - 4.2.1: aço carbono 1,37 mm **ou inox 1,09 mm, soldados ou flangeados**.
  - 4.2.4: damper entre a coifa e o duto.
- **IT-09/2025 SP:**
  - 4.3.7.1–4.3.7.5: registro EI, ensaio NBR 17136, comando pela detecção, estado na central.
  - 5.3.9.1.1: prumada de ventilação de banheiro e churrasqueira "integralmente composta por materiais incombustíveis".
- **IN 9/2024 SC.** Conferida no boletim oficial BOECBM nº 1-2024 (`B-work/dl-vent/sc/cb297905…txt`, `A-fontes/cbmsc/in9-2024-raw.txt`) e na extração `in9_arts.txt`, que bate com o boletim.
  - Vigente desde 24/04/2024.
  - Art. 93 §2º: NBR 14880 obrigatória.
  - Art. 94 I: 2 pavimentos (escada e antecâmara), térreo, elevador de emergência e smoke vents.
  - Art. 94 II: 50 / 45 / 60 Pa e ≤ 100 N.
  - Art. 94 V: antecâmara pressurizada em todos os pavimentos.
  - Art. 94 VII–IX: TRRF de 180 e 90 min; autonomia de 3 h.
  - Art. 94 §1º: antecâmara na casa de máquinas em subsolo.
  - Art. 96: tomada de ar.
  - Arts. 97–98: 8 e 10 m/s; nada de cabos ou tubos no duto.
  - Art. 99: damper de alívio, 2 em faces distintas se exposto ao vento.
  - Art. 101 § único: 2 motoventiladores, sensor de fluxo e inversor "fire mode".
  - Art. 102: testes semanais ou 3×/dia; GMG.
  - Art. 103: central "do tipo analógica".
  - Art. 108 I: detector "dentro das unidades autônomas".
  - Gradiente: arts. 92 §3º, 111–118 (0,33 m²; 0,84 m²; extrator reserva).
  - Tab. 6, A-2: 21–30 m EEE; 30–75 m EEV; > 75 m EPF ×2 (r: pelo art. 65 V, EPF = pressurizada, enclausurada com ventilação para o exterior **ou aberta externa**).
- **IN 10/2024 SC, art. 24:**
  - Código de obras primeiro; natural "em pelo menos dois lados opostos".
  - CO "igual ou superior a 40 ppm".
  - "Entre os horários das 07:00 às 20:00 … a cada 3 horas … no mínimo, 15 min".
  - Residencial 300 m³/h por vaga; comercial "8.000 m³/h por veículo em operação … 5% do total de vagas previsto, por pavimento".
  - Vigente desde 24/04/2024.
- **LC 786/2026 Florianópolis:** art. 132 II revoga a LC 60/2000; art. 129 é a transição; publicada em 24/03/2026.
- **COE-SP Anexo I 7.1** (r: "em níveis superiores aos previstos nos regulamentos oficiais", não "nada").
- **Ordens de grandeza de garagem:**
  - SP: 2.500 × 2,7 × 5 = 33.750 m³/h.
  - SC: 100 × 300 = 30.000 m³/h.
  - ASHRAE 62.1 parking: 3,7 L/s·m² → 33.300 m³/h (`ashrae/621x.txt`).
- **Pré-estudo de pressurização:**
  - PCF fechada a 50 Pa: 632 m³/h × 1,4–1,5 = 885–950 m³/h.
  - PCF aberta: 1,64 m² × 1 m/s = 5.904 m³/h.

### 2. Normas e legislação
- **Lei 13.589/2018:** sem limiar de capacidade ("Todos os edifícios de uso público e coletivo…", art. 1º). Nota: o art. 3º § único ainda remete à RE 09/2003 "e posteriores alterações".
- **NBR 17037** (via comunicado ABRAVA de 05/08/2024, fonte secundária): CO2 700 ppm acima do externo, PM10 50, PM2,5 25, 0,20 m/s, 21–26 °C e 35–65 %.
- **Kigali (Decreto 11.666):**
  - Cronograma: "(i) 2024 a 2028: 100% (ii) 2029 a 2034: 90% (iii) 2035 a 2039: 70% (iv) 2040 a 2044: 50% (v) 2045 e anos seguintes: 20%".
  - GWP: HFC-32 = 675 e HFC-125 = 3 500.
  - R-410A = 2.088 e R-454B ≈ 466 conferem **por cálculo** (o decreto só lista HFC puros); a razão R-410A/R-32 é de 3,09×.
- **INI-C (Portaria 309/2022):**
  - Tab. 7.1, nota: "5,50 IDRS, até 31/12/2027. A partir de 01/01/2028 … 7,00 IDRS".
  - Tab. 7.13: 9 / 13 / 19 mm.
  - Tab. 7.12 (água gelada 4–16 °C): 15 / 25 mm.
  - Chiller a ar ≥ 2,985; centrífugo ≥ 5,771–6,286.
  - Ventilador ≤ 0,0017·Vs.
  - Vazão variável acima de 7,5 kW.
  - VRF 4,28 / 4,07 / 3,72 (r: esses valores são da **Tab. 7.4, ciclo reverso**; só frio, pela Tab. 7.3, é 4,54 / 4,37 / 4,07).
- **NBR 16401-1:2008** (cópia não oficial `B-work/dl-main/n1-sec11-12b.txt`):
  - Classe 250 / 500 a montante de VAV; CL 17 e 8 com amostragem de 20–30 %.
  - Fibroso: proibido acima de 500 Pa / 14 m/s, em coluna de mais de dois pavimentos e com registro corta-fogo.
  - µ ≥ 2.500; registro não fechar mais de 50 %.
  - 1,2 m/s até DN 50 e 400 Pa/m acima.
  - 3,75 kW (12.1.3); um tanque por sistema fechado.
- **NBR 16401 de 2024:** publicada em 19/11/2024 (ABRAVA mai/2025).
- **NBR 16101:** descontinuada (ABRAVA mai/2025).
- **NR-13:**
  - "vasos de pressão cujo produto P.V seja superior a 8", com P em kPa e V em m³ (13.2.1 b).
  - Exclusão do "diâmetro interno inferior a cento e cinquenta milímetros".
  - P&R: "condensadores e evaporadores integrantes de sistemas de resfriamento ('chiller')".
- **NR-15 Anexo 11:** CO a 39 ppm.

### 3. Interfaces elétricas
- **CELESC N-321.0003** (5.6.2, fl. 31, conferida em imagem):
  - D_P = k·(D1 + D2) + De + Ds; k = 1,2; D1 = F·Da; D2 = Di + Dt + Dm.
  - Tab. 07: 100/90/82/80/77/75/72/70 %, "Aplicável à edificação comercial…".
  - Tab. 03: 9k 850 · 12k 1.200 · 18k 1.700 · 24k 2.500 · 30k 3.200 · 36k 4.100 W.
  - 5.6.1.2: "desde que o projeto não apresente valor de demanda inferior".
  - Exemplo do guia: 40 aptos × 90 m² → F 29,52 × 1,96 × 1,2 = 69,4 kVA.
  - 380/220 V.
- **Enel GRI-0018 v2 (08/09/2025):** "A determinação da demanda prevista é de inteira responsabilidade do Responsável Técnico … utilizando de metodologias recomendadas pelas distribuidoras em documentos específicos"; sem tabela de AC.
- **Cemig ND-5.5 Tab. 6:** 1 / 0,86 / 0,80 / 0,78 / 0,75 / 0,70 / 0,65 / 0,60.

### 4a. SINAPI 09/2026 (`ref.xlsx`, emissão 09/10/2026)
Todos batem ao centavo com o YAML:
- **Cobre** 39662 / 39663 / 39664 / 39660 / 39665 / 39666 (SP e SC).
- **Elastomérico** 39738 / 39741 / 39737 / 39853 (SP; SC sem preço, como o YAML diz).
- **PVC** 9867 / 9868 / 9869 / 9874 e esgoto 9835 (SP e SC).
- **Split** 42424 / 42425 / 42422 / 43184 (SP e SC).
- **Mão-francesa** 37590 / 37591 (SP; SC vazio).
- **Chapa** 11051 / 43106 / 11049 / 11046 (SP e SC).
- **Cabo** 34624 / 34627 (r: o 34624 é "CABO FLEXIVEL PVC **750 V**, 4 condutores de 1,5 mm²", não PP 300/500 V).
- **Outros insumos:** cola 44327, manta 38544, mangueira 37458.
- **Splitão:** equipamento 39577 / 39578 / 39579; fornecimento e instalação 103277 / 103278 / 107237 (SP).
- **Piso-teto inverter** 42417 / 42419 / 42420 e **cassete 4 vias** 43195–43200 (SP).
- **CSD:**
  - 107241 = SP 5,68 / SC 5,64. No analítico, só MO (0,0726 h de dupla), sem o gás.
  - 100308 = 44,82 / 48,23; 88243 = 33,57 / 29,57.
  - 107239 = 170,80.
- **Analítico:**
  - 103247 = equipamento + 2 mãos-francesas + parafusos, chumbadores, buchas e terminais + 2,5324 h de dupla, sem linha, dreno ou cabo. Confirma a armadilha "composição de split sem linha".
  - 107238 = "SEM CUSTO" (N2 "SEM PREÇO"). Os R$ 123,56 / 227,75 / 202,52 do YAML (107238 / 107240 / 103285) são a parcela de MO calculada (coeficiente × R$ 78,39): coerente com o rótulo "composicoes_mo_sp".

### 4b. Afirmações derivadas
- Diferencial SC: equipamento +18,6 % (2.580,15 / 2.175,13), cobre +1,7 %, PVC −23 % (4,15 / 5,37).
- Rolo Frigelar 35–39 % abaixo do SINAPI.
- Hi-wall SINAPI abaixo do varejo (12k: 2.175 × 2.455).
- SIURB jul/2026: 9101004–9101008 e 9101001 / 9101002 / 9101012 (r: conferido no `siurb/edif.tsv` extraído, não no .xls binário).

### 4c. Medianas de loja recalculadas (filtro próprio sobre o JSONL)

| Família | YAML (mediana; n) | Recalculado | Veredito |
|---|---|---|---|
| Hi-wall inverter só frio, 9/12/18/24/30/36k | 2.165 / 2.455 / 3.586 / 4.546 / 5.567 / 7.011; n 198 / 204 / 172 / 110 / 55 / 14 | 2.137 / 2.456 / 3.586 / 4.546 / 5.567 / 7.158; n 192 / 197 / 164 / 106 / 53 / 13 | CONFERE (≤ 2,1 %; o n difere pelo critério de exclusão) |
| Hi-wall inverter Q/F, mesmas capacidades | 2.477 / 2.799 / 4.077 / 5.028 / 6.988 / 7.854 | 2.460 / 2.807 / 4.079 / 5.066 / 7.044 / 7.854 | CONFERE (≤ 0,8 %) |
| Cobre rolo 15 m Frigelar, 1/4 a 7/8 | 17,27 / 22,37 / 26,85 / 36,69 / 45,64 / 57,63 / 64,88 | idem (259,05 / 15 etc.) | CONFERE exato |
| PP 4×1,5 300/500 V | 9,50; n 12; 7,43–17,30 | 9,495 com 18 ofertas (o YAML deduplica tamanhos de embalagem) | CONFERE (r: a faixa omite o Megatron 100 m, R$ 22,84/m) |
| PP 4×2,5 | 12,61; n 12 | 12,61 (17 ofertas) | CONFERE |
| Elastomérico 3/8 × 19, barra de 2 m | 29,78 (n 4) | 29,78 com as mesmas 4; a caixa Armaflex AF com 49 un (R$ 27,10/barra) ficou fora; com ela, 27,10 | CONFERE (r) |
| Mini bomba de condensado | 424,90; n 23 | 424,90 com as 23; há 3 externas omitidas (354,60 / 413,20 / 854,10); com elas, 419,05 | CONFERE (r: −1,4 %) |
| R-410A cilindro 11,3 kg (R$/kg) | 90,63; n 8 | 90,63; n 8 só com estoque (3 sem estoque ficaram fora: critério não declarado no YAML e não usado no split) | CONFERE (r) |
| R-32 cilindro 3 kg | 119,44; n 4 | 119,44; n 4 | CONFERE |
| Caixa de espera pequena 29–30 cm | 12,38; n 12 | 12,38; n 12 (as 12 ofertas existem) | CONFERE |
| R-410A lata, ponto de espera de R$ 568, índice de R$ 2.230–2.890/TR | — | aritmética refeita | CONFERE |
| Mangueira cristal 1/2" | 5,90; n 5; A | 6,18; 2 lojas | **DIVERGE** (D8) |

### 5. Coerência entre arquivos
- **Vereditos H-AC no catálogo × §6 do guia × agente:** conferem nos firmes:
  - Procede: H-AC11, H-AC12, H-AC13, H-AC20 (não em cassete), H-AC25.
  - Não procede: H-AC16, H-AC30.
  - SP × SC: H-AC28 (SP procede, SC não); H-AC29 (SP condicional, SC não).
  - Fora do montante: H-AC5, H-AC6, H-AC34.
  - Condicionais: H-AC1, H-AC2, H-AC3, H-AC8, H-AC9, H-AC10, H-AC31.
- **H-P6:** "climatização: NÃO procede para split", coerente com o H-AC30, o guia §4.10 e o norms (5410 9.5.3.1).
- **H-P36:** "NÃO procede em SC com escada pressurizada", coerente com o guia §3 e a IN 9 art. 103.
- **Números entre arquivos:** os limites SP × SC (guia §3 × norms `corpo_de_bombeiros`), o IDRS (guia §2 / §4.9 × norms × agente) e os índices de VRF/chiller (guia §7 × YAML) são iguais nos dois lados.
- **Task `levantar-hvac`:** coerente com o guia (praça antes de critério, gás fora do SINAPI, parede 1,0 mm em 5/8" e 3/4").

---

## (d) O que não deu para conferir

1. **NBR 16401-3:2024 "cancelada sem substituição em 06/2025"** (guia §1.1; norms): **não localizado** na biblioteca. O catálogo ABNT não está local. A única fonte primária do tema, a revista ABRAVA de mai/2025, diz o contrário do "sem substituição": *"O comitê está reunido para solucionar estas inconsistências para publicação de um adendo ou uma nova Consulta Nacional em breve, isto se refere aos itens 5.3 e Anexo D"* (`A-fontes/abrava-maio-2025.txt`, ~l. 790–805). Não é divergência provada, mas é a afirmação nº 1 do guia sem documento local. **Recomendo salvar a página do catálogo ABNT na biblioteca.**
2. **RE ANVISA 09 revogada pela RDC 886/2024 (DOU 12/07/2024):** a RDC não está na biblioteca. O comunicado ABRAVA diz *"A partir de 25 de julho de 2024, a Resolução 09 … será substituída pela NBR 17037"*, sem citar o número da RDC.
3. **Portaria MS 3.523/1998** (27 m³/h·p, G1, 5 TR): o texto não está na biblioteca, só citações em TRs (`A-fontes/trf2-tr-2026.txt`).
4. **Kigali R-22 com "importação termina em 2030":** não está no Decreto 11.666 (que trata de HFC).
5. **"IT-13/2019 e Decreto 63.911 revogados":** não consta do texto das ITs 2025 lidas (falta o Decreto 69.118 na biblioteca).
6. **Tabela A.3 da Portaria 550/2026** (classes de IDRS): está em imagem e não veio no HTML do DOU.
7. **CGIEE 4/2025 e 5/2025:** os arquivos em `A-fontes/` são respostas de erro (`{"error_type": "NotFound"}`, 26 bytes).
8. **Preços não recalculados:**
   - Compras.gov (VRF R$/HP do pregão TJPA, chiller n = 2, PMOC, instalação SP/SC);
   - exaustor de banheiro, fitas, suportes;
   - elastomérico de outras bitolas e espessuras (só a aritmética do 1/4 × 19);
   - PE, grelhas Trox, Dufrio R$/kg;
   - medianas por faixa de marca, cassete, piso-teto, multi-split de loja.
9. **Fora do escopo pedido ou sem fonte:** medianas INMETRO 2025 de potência (800 / 1.128 / … W), "84 % R-32 no PBE", conteúdo das NBR pagas (16655, 16069, 14518, 7256, 10152) e `hvac-levantamento.yaml`.
