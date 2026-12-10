> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Dossiê B — Engenharia de projeto e dimensionamento de HVAC (edifícios no Brasil, foco SP e SC)

**Missão B — MEP Value Engineering Council (Tecnnika)** · Pesquisa feita em 20/10/2026 · Português do Brasil

**Legenda de confiança.** **A** = li a fonte primária: texto de norma, lei, IT/IN, manual ou catálogo técnico de fabricante, caderno SINAPI. **B** = fonte secundária confiável: ABRAVA, ASHRAE via terceiros, apostila universitária, artigo técnico, reprodução fiel de texto oficial. **C** = regra de mercado, cálculo meu ou inferência. `[SEM FONTE]` = não achei fonte nesta pesquisa.

**Bases primárias usadas neste dossiê.** Cópias locais estão em `$MVC_BIBLIOTECA/hvac/B-work/` e `$MVC_BIBLIOTECA/hvac/C-manuais/`.
- **ABNT NBR 16401-1:2008 e NBR 16401-3:2008.** Li o texto integral das duas numa cópia OCR pública (https://pdfcoffee.com/nbr-16401-1-pdf-free.html e https://pdfcoffee.com/nbr-16401-3-pdf-free.html). Como o conteúdo é o próprio texto da norma, a confiança é **A**. A ressalva é que se trata da **edição 2008**. A Parte 1 tem edição nova de **19/11/2024**, que não li; ela pode ter renumerado itens e mudado valores. A Parte 3 de 2024 foi **cancelada em 06/2025**, e o CB-055 recomenda voltar à de 2008. A vigência está no Dossiê A, seção 2.
- **ABNT NBR 6401:1980**, cancelada e substituída pela 16401 em 2008. Uso como referência histórica, porque o mercado ainda trabalha com as tabelas dela (cópia pública: https://www.portaldoeletrodomestico.com.br/downloads/normas/NBR+06401.pdf).
- **Dados climáticos ASHRAE 2021** (período 1994–2019), extraídos do visualizador ashrae-meteo.info (https://ashrae-meteo.info/v3.0/). É reprodução de terceiro, logo **B**.
- **INI-C** (Portaria Inmetro 309/2022), Tabelas 7.1 a 7.13, em cópia local `B-work/dl-elet/inic/inic.txt` (**A**).
- **SINAPI**, Caderno Técnico "Dutos para ar condicionado" (CAIXA, atualizado em 03/2024), em `C-manuais/sinapi-CT-dutos-ar-condicionado.txt` (**A**).
- Catálogos e manuais LG, Daikin, Samsung e Gree em `C-manuais/` (**A**).
- **IT-13/2025 (SP), IN 9 e IN 10/CBMSC (2024), IT-15/2025 Parte 9 e ASHRAE 62.1-2022**: lidos pela sub-frente de ventilação desta missão (`B-work/RELATORIO-dl-vent.md`) e pelo Dossiê A, seções 10 e 11.
- **Sub-frente de dutos:** `B-work/RELATORIO-dl-dutos.md`, com SMACNA 1995, IT-09/2025, Tabelas B.8–B.10 do projeto de norma de 2008 e pesos SINAPI.
- **Sub-frente elétrica:** `B-work/RELATORIO-dl-elet.md`, com Enel ET-0017 e ET-0018, CELESC, Cemig ND-5.5, manuais Daikin, Midea e LG e tabela Inmetro de 2025.
- **CELESC N-321.0003 e Enel ET-0018:** conferi pessoalmente os trechos de demanda.

**Relação com o Dossiê A.** O Dossiê A (`A-normas-legislacao.md`) cobre vigência, natureza jurídica e exigências legais. Este dossiê cobre **como se projeta e dimensiona**: métodos, números de referência, critérios de seleção e interfaces. Quando o requisito é legal (bombeiro, código de obras, PMOC), faço só um resumo aqui e remeto ao A.

**Limitação.** A cota de buscas web da sessão acabou no meio da pesquisa. A partir daí, usei fetch de URLs conhecidas e documentos já baixados pelas Missões A, B e C. Os pontos que isso deixou abertos estão em "Lacunas e incertezas".

---

## 0. Achados que mudam a prática

1. **A NBR 16401-1 manda calcular carga por RTS ou TFM, em software, hora a hora e com inércia térmica.** O CLTD/CLF só é admitido para zona única ou poucas zonas (2008, itens 6.1.3.2 e 6.1.3.3). A norma também proíbe "fatores de segurança" arbitrários (7.1.1). Carga por "BTU/m²" não é cálculo normativo em nenhum caso (**A**).
2. **A carga do sistema é a máxima simultânea, não a soma dos picos.** A norma diz isso duas vezes: para a unidade de tratamento (6.3.1.1) e para o sistema central ou multi-split (6.4.1). Os fabricantes de VRF operam assim: a soma nominal das evaporadoras pode chegar a 130% da condensadora, ou mais em condições especiais (Samsung DVM S, **A**). Somar a capacidade das evaporadoras para dimensionar a condensadora, a entrada de energia ou o gerador é o erro mais caro do levantamento.
3. **As condições externas de projeto mudaram de fonte.** A NBR 16401-1:2008 usa ASHRAE 2005 (período 1982–2001). Para São Paulo (Congonhas), dá **TBS 32,0 °C / TBUc 20,3 °C a 0,4%**. Para Florianópolis, **32,2 / 25,5 °C**. A ASHRAE 2021 (1994–2019) dá 32,2/20,1 e 32,2/25,3, praticamente iguais. Já a NBR 6401:1980, que o mercado ainda usa, dava SP **31/24 °C**: TBU 4 °C maior, o que superestima o latente e a carga de ar exterior em SP (**A/B**).
4. **"HP" de VRF não é TR.** O LG Multi V 5 de **10 HP** entrega **28,0 kW (95.500 BTU/h ≈ 8 TR)**. O Multi V S de 4 HP entrega 12,1 kW, cerca de 3,4 TR (catálogo LG 2023, **A**). Converter HP de catálogo VRF em TR na proporção 1:1 superestima a capacidade em 20–25%.
5. **A NBR 16401-1:2008 não recomenda o método de recuperação estática** (10.2.3.2). Recomenda fricção constante de **1,0 a 1,3 Pa/m**, com faixa admissível de 0,7 a 4–5 Pa/m (10.2.2.1). Exige também chapa **galvanizada grau B, Z250, conforme NBR 7008** (10.3.1.1) e registros de regulagem de **lâminas opostas** (10.6.3) (**A**).
6. **A bitola da chapa depende da classe de pressão e do reforço, não só do maior lado.** A tabela "bitola × maior lado" (#26 até 300 mm … #18 até 3.000 mm) é da **NBR 6401:1980, cancelada**. A 16401-1:2008 adotou as tabelas SMACNA (Anexo B), que combinam espessura, junta, reforço e espaçamento. Um levantamento que aplica a tabela antiga a duto de 500 Pa, ou a duto sem reforço, subestima ou superestima o peso de chapa. Em TDC de 250 Pa, por exemplo, a NBR aceita 0,55 mm até 900 mm de lado, onde a tabela antiga pede #24. O SINAPI, por sua vez, pesa a #26 com 0,50 mm, e a NBR exige 0,55 mm. Especifique e orce **em mm** (**A/A−**).
7. **A Enel SP não tem tabela de fator de demanda de ar-condicionado.** A ET-0018 v2, de 2025, cancelou o LIG BT de 2014 e deixa o método ao RT. A CELESC (N-321.0003) embute o AC residencial no kVA por área, que pode ficar abaixo da carga real de AC num edifício todo climatizado. Ver a seção 10.1 (**A**).
8. **Em SC, pressurização e garagem custam mais que em SP.** A IN 9/CBMSC exige antecâmara pressurizada, ventilador reserva e gerador sempre. A IN 10/CBMSC exige 300 m³/h por vaga e sensor de CO a 40 ppm. Em SP, o residencial até 80 m dispensa gerador e ventilador reserva na pressurização, e a garagem pode usar 5 trocas/h contínuas (detalhes na seção 6 e no Dossiê A, seções 10, 11 e 15) (**A**).

---

## 1. Carga térmica

### 1.1 Métodos — o que a norma pede e o que o mercado usa

| Método | O que é | Quando a NBR 16401-1:2008 admite | Conf. |
|---|---|---|---|
| **RTS** (Radiant Time Series, ASHRAE) | Cálculo hora a hora; separa as parcelas convectiva e radiante e aplica séries de tempo radiante (inércia) | **Preferencial** para o caso geral, sempre em software (6.1.3.2) | A |
| **TFM** (Transfer Function Method, ASHRAE) | Funções de transferência; hora a hora | Admitido, em software (6.1.3.2) | A |
| **Heat Balance** (balanço térmico, ASHRAE; base do EnergyPlus) | Balanço de energia em cada superfície; é o método de referência da ASHRAE | Não citado nominalmente. Atende à exigência de "efeito dinâmico da massa" de 6.1.3.1 (inferência) | A (texto) / C |
| **CLTD/CLF/SCL** (ASHRAE, cálculo manual) | Tabelas pré-calculadas de diferença de temperatura equivalente e fatores de carga | **Só zona única ou pequeno número de zonas** (6.1.3.3) | A |
| **Carrier "E20"** (formulário de estimativa de carga do *Carrier System Design Manual* e *Handbook of Air Conditioning System Design*; o nome também designa a suíte de software E20-II, da qual o HAP faz parte) | Fatores de armazenamento e tabelas de insolação, base das planilhas manuais brasileiras antigas | Não citado. Equivale, na prática, a um método simplificado tipo CLTD (C) | C |
| **NBR 16655-3:2019** | Cálculo de carga térmica residencial para split e compacto até 18 kW | Norma própria do residencial (vigência no Dossiê A). **Conteúdo não lido** | A (vigência) / [SEM FONTE] (conteúdo) |
| **Regra de bolso (BTU/h por m²)** | Estimativa por área, pessoas e aparelhos | **Nunca** como cálculo de projeto. Serve só para pré-dimensionar ou conferir ordem de grandeza (ver 1.5) | A (pela exclusão em 6.1.3 e 7.1.1) |

Outros requisitos de método da NBR 16401-1:2008 (**A**):
- Cargas em **watts**; vazões em L/s de ar padrão, corrigidas pela massa específica real (seção 6). Em São Paulo (802 m de altitude, 92 kPa), o ar é cerca de **9% menos denso** que ao nível do mar. Ignorar isso subdimensiona a vazão em massa (cálculo meu, C).
- Calcular quantas horas do dia de projeto forem necessárias para achar o pico de cada zona e o pico simultâneo de cada unidade e do sistema (6.1.3.1). Zonas com pico de insolação fora do dia mais quente, como fachada norte no inverno, exigem verificação própria (6.1.3.4).
- O perfil horário de TBS vem da Tabela A.2 (fração f do ΔTmd por hora; f = 0 às 15 h, f = 1,00 às 5 h) (**A**).
- **Estudo psicrométrico obrigatório** por unidade de tratamento, com fator de calor sensível e verificação em carga parcial, para a umidade não subir (6.3.4 e 6.3.5). Em Florianópolis isso pesa muito (seção 1.3).
- Aquecimento: perdas pela envoltória tratadas como instantâneas, **sem créditos de fontes internas** (6.5).
- Escopo: a Parte 1 **não se aplica** a "pequenos sistemas unitários isolados, para conforto, em que a soma das capacidades nominais das unidades que compõem o sistema é inferior a 10 kW" (cerca de 34.000 BTU/h) (1.3, **A**). Leitura minha (**C**):
  - cada split 1×1 de apartamento é, a rigor, um sistema isolado abaixo de 10 kW, fora da NBR 16401-1, e cai na NBR 16655;
  - multi-split ou mini-VRF com soma de 10 kW ou mais está dentro da NBR 16401-1.

**Softwares usados no Brasil.**
- Citados ou reconhecidos pela norma: "programas livres do Departamento de Energia dos EUA" (EnergyPlus e a interface OpenStudio) e "programas registrados pelos principais fabricantes" (6.1.3.2, **A**). Dos fabricantes, os conhecidos são **Carrier HAP** e **Trane TRACE 3D Plus** (página de ajuda: https://trace3dplus.help.trane.com, **B**).
- Também circulam Elite CHVAC/RHVAC, DesignBuilder, IES VE e o módulo de análise do Revit (**C**, conhecimento de mercado).
- A norma alerta que **os coeficientes U pré-definidos nos programas devem ser revistos** para a construção real (6.1.3.2) e manda calcular o desempenho térmico pela **NBR 15220-2** (6.2.1.3) (**A**).

### 1.2 Componentes da carga e valores de referência

| Componente | O que considerar (NBR 16401-1:2008) | Valor de referência | Fonte e conf. |
|---|---|---|---|
| **Insolação em vidro** | Orientação, propriedades óticas, coeficiente de ganho solar (FS/SHGC), proteção interna, sombras de anteparos e vizinhos; retardo por massa (6.2.1.1 e 6.2.1.2) | Depende de orientação e hora; usar software | A |
| **Condução em paredes e cobertura** | Tipo, massa por m², capacidade térmica, U, cor externa; retardo e amortecimento (6.2.1.2) | U pela NBR 15220-2 | A |
| **Divisórias com recintos não condicionados** | U e temperatura do recinto vizinho (6.2.1.1) | — | A |
| **Pessoas** | Número fornecido pelo contratante. Na falta dele, densidade da Tabela 1 da NBR 16401-3. Lotação máxima só se a ocupação durar 90 min ou mais; caso contrário, taxa média (6.2.2.1) | **Sentado, trabalho leve (escritório, hotel, apartamento): 70 W sensível + 45 W latente** (130 W homem adulto; 115 W ajustado) | Tabela C.1, adaptada da ASHRAE 2005, cap. 30 (**A**) |
| | | Atividade moderada de escritório: 75 S + 55 L. Restaurante: 80 S + 80 L (inclui o prato). Academia: 210 S + 315 L. Teatro noite: 70 S + 35 L | Tabela C.1 (**A**) |
| | | A 27 °C ambiente, o sensível cai cerca de 20% e o latente sobe na mesma medida (total constante). A 21 °C, o inverso | Tabela C.1, nota 1 (**A**) |
| **Iluminação** | Potência do projeto luminotécnico. Na falta dele, Tabela C.2. Fração dissipada no plenum de retorno quando a luminária é embutida em forro-plenum. Não simultaneidade com o pico solar (6.2.2.2) | Tabela C.2 traz W/m² por local; os valores de 2008 são de fluorescente e vapor metálico. **Em LED, use a potência real do projeto (C)** | A (requisito) / C |
| **Equipamentos de escritório** | Levantamento real com modo de espera e simultaneidade (6.2.2.3) | Densidade **leve 5,4 W/m²; média 10,7; média/alta 16,2; alta 21,5 W/m²**, com diversidade embutida | Tabela C.6, da ASHRAE 2005 (**A**) |
| **Motores** | Eficiência e localização (motor dentro ou fora do fluxo de ar) | Tabela C.7 | A |
| **Cozinha, médicos, laboratório** | Dados do fabricante ou Tabelas C.8 a C.10 | — | A |
| **Infiltração** | Vento e efeito chaminé; ambientes levemente pressurizados reduzem a infiltração (6.2.2.6) | Dados na ASHRAE (referência bibliográfica 4 da norma) | A |
| **Ar exterior** | Cargas sensível e latente do ar de renovação na carga da **unidade**, não do recinto (6.3.3). Vazão pela NBR 16401-3 (seção 4) | — | A |
| **Ventiladores e dutos** | Calor do ventilador e ganhos ou perdas nos dutos (6.3.2) | — | A |
| **Bombas e redes** | No sistema central (6.4.2) | — | A |

### 1.3 Condições externas de projeto — São Paulo e Florianópolis

Critério de frequência da NBR 16401-1:2008 (5.1.1, **A**):
- **0,4% / 99,6%**: obrigatório em projeto crítico; opcional em comercial ou residencial de alta exigência.
- **1% / 99%**: adequado para comercial e residencial.
- **2%**: só quando for aceitável ultrapassar as condições internas com mais frequência.

Dimensiona-se resfriamento e desumidificação com **TBS + TBUc**. Com muito ar exterior, verifica-se também **TBU + TBSc**. Torres usam TBU 0,4% (8.2.1). Condensador a ar usa TBS 0,4%, **no mínimo 35 °C** (8.3.1). A fonte dos dados tem de constar no projeto (5.1.3). Como os dados são de aeroporto, cabe ao projetista avaliar a ilha de calor (5.1.2).

| Local / fonte | Frequência | TBS (°C) | TBUc (°C) | TBU evap. (°C) | TPO desumid. (°C) / w (g/kg) | Inverno TBS 99,6% / 99% (°C) | ΔT médio diário, mês mais quente | Conf. |
|---|---|---|---|---|---|---|---|---|
| **SP Congonhas** — NBR 16401-1:2008, Tab. A.6 (ASHRAE 2005, 1982–2001; 803 m; 92,04 kPa) | 0,4% | **32,0** | **20,3** | 23,2 | 22,1 / 18,5 | **8,8 / 10,0** | 8,3 K (fev) | A |
| | 1% | 31,0 | 20,4 | 22,6 | 21,2 / 17,5 | | | A |
| | 2% | 30,0 | 20,4 | 22,1 | 21,0 / 17,2 | | | A |
| **SP Guarulhos** — idem (750 m) | 0,4% / 1% / 2% | 32,9 / 31,8 / 30,8 | 22,3 / 22,0 / 21,7 | 24,9 / 24,2 / 23,7 | 24,1 / 20,8 (0,4%) | 7,0 / 8,9 | 8,9 K (jan) | A |
| **SP Congonhas** — ASHRAE 2021 (1994–2019; 802 m) | 0,4% / 1% / 2% | **32,2** / 31,2 / 30,1 | **20,1** / 20,1 / 20,1 | 23,2 / 22,5 / 22,0 | 22,0 / 18,4 (0,4%) | **9,1 / 10,8** | 8,2 K (fev) | B |
| **SP** — NBR 6401:1980, Tab. 6 (cancelada) | "verão" | 31 | 24,0 | — | — | 10 °C / 70% UR (Tab. 7) | — | A (histórico) |
| **Florianópolis** — NBR 16401-1:2008, Tab. A.7 (5 m; 101,26 kPa; colunas do OCR alinhadas por altitude e pressão) | 0,4% / 1% / 2% | **32,2** / 31,0 / 29,9 | **25,5** / 25,2 / 24,6 | 26,6 / 26,0 / 25,5 | 25,8 / 21,1 (0,4%) | **7,5 / 9,2** | 6,7 K (fev) | A |
| **Florianópolis** — ASHRAE 2021 (WMO 838990) | 0,4% / 1% / 2% | **32,2** / 31,0 / 30,0 | **25,3** / 25,0 / 24,5 | 26,5 / 25,9 / — | 25,3 / 20,5 (0,4%) | **8,2 / 10,0** | 6,9 K (fev) | B |
| **Florianópolis** — NBR 6401:1980 (cancelada) | "verão" | 32 | 26,0 | — | — | 10 °C / 80% UR | — | A (histórico) |

Leitura técnica (cálculos meus, **C**):
- **São Paulo é seco no pico de TBS.** TBUc em torno de 20 °C com TBS de 32 °C dá umidade absoluta de 11,2–11,6 g/kg, a 92 kPa. Um interior a 24 °C e 50% UR, na mesma pressão, tem cerca de 10,2 g/kg. A carga latente do ar exterior no pico é pequena. Já a TBU de 24 °C da NBR 6401 (31/24 °C) daria cerca de 17,8 g/kg e inflaria muito o latente.
- O caso crítico de desumidificação em SP é outro: **TPO 22 °C / w 18,4 g/kg** (0,4%), com TBS coincidente de 25,5 °C, em dia nublado e úmido. A serpentina de ar exterior e o DOAS precisam ser verificados nessa condição (alínea b de 5.1.1).
- **Florianópolis é quente e úmido.** Com TBUc de 25,3–25,5 °C, w fica em 17,5–17,8 g/kg, cerca de **50–55% mais umidade** que SP no pico de TBS. Em Florianópolis, o latente de pessoas e de ar exterior pesa muito mais. Split superdimensionado, que liga e desliga em ciclos curtos, deixa umidade alta.
- **Inverno:** SP com 8,8–10,8 °C e Florianópolis com 7,5–10,0 °C (99,6–99%, conforme a fonte). Bomba de calor é viável nos dois. A capacidade de aquecimento de um split inverter a 7 °C externos é a condição nominal de catálogo.
- **NBR 16401-1:2024:** segundo a ABRAVA, a nova edição ampliou a base climática de 34 para 52 localidades (Dossiê A, 2.2). **Não li a Tabela A.2 da 2024 nem sei se os valores de SP e Florianópolis mudaram.** Em projeto novo, cite a edição 2024 e confira.

**Condições internas.**
- **NBR 16401-2:2024** (vigente) usa PMV/PPD, com base na ASHRAE 55 (Dossiê A, 2.3). Não existe mais um par fixo de temperatura e umidade.
- A prática de projeto continua usando **23–25 °C / 50–60% UR** para conforto. Essa é a faixa "recomendável" da NBR 6401:1980, Tab. 1, para residências, hotéis, escritórios e escolas: TBS 23–25 °C, UR 40–60%, máximo 26,5 °C / 65% (**A, histórico**).
- Em operação (PMOC, não residencial), o critério de aceitação é a **NBR 17037: 21–26 °C, 35–65% UR, velocidade ≤ 0,20 m/s** (ABRAVA, comunicado de 05/08/2024, **B**).

### 1.4 Regras de bolso — origem, uso e onde erram

| Regra | Origem | Para que serve | Onde erra | Conf. |
|---|---|---|---|---|
| **600 BTU/h por m²** sem sol da tarde; **800 BTU/h por m²** com sol da tarde; **+600 BTU/h por pessoa** além da primeira (ou da segunda) e **+600 por eletrônico** | Varejo e fabricantes de split. Uma página a atribui à ABRAVA sem prova. **Não está em norma** | Escolher o split de um quarto na loja | Ignora orientação, área de vidro, sombreamento, pé-direito, laje de cobertura, latente e clima (SP × Florianópolis). As fontes divergem entre si: para 40 m² com sol, uma diz 30.000 e outra 36.000 BTU/h | B (existência da regra, varejo: https://www.buscape.com.br/ar-condicionado/conteudo/como-calcular-a-potencia-do-ar-condicionado ; https://canaltech.com.br/eletro/como-calcular-os-btus-do-ar-condicionado-para-sua-casa-veja-uma-tabela-simples/) / C (críticas) |
| 600 BTU/h·m² = **189 W/m²**; 800 = **252 W/m²** | Conversão (1 BTU/h = 0,2931 W) | — | — | C |
| "1 TR a cada 15–25 m²" em escritório | Mercado | Pré-estudo | Escritório com vidro eficiente, LED e densidade média costuma ficar abaixo disso. Fachada envidraçada a oeste fica acima | [SEM FONTE] / C |
| Regras por tipo de ambiente (loja, restaurante, academia, "por equipamento") | Mercado, tabelas de instaladores | Pré-estudo | Circulam valores muito diferentes entre fontes. **Não encontrei fonte confiável e não reproduzo números.** Para equipamento, use a potência dissipada real (Tabelas C.3 a C.10 da NBR 16401-1:2008), não "+600 BTU/h por aparelho" | [SEM FONTE] |
| "Ar exterior de 27 m³/h por pessoa" | **Portaria GM/MS 3.523/1998, em vigor** (Dossiê A, 3.2) | Exigência sanitária mínima em ambiente climatizado de uso coletivo | Não é regra de bolso, é exigência. Erro comum é aplicá-la como única regra e esquecer a parcela por área da NBR 16401-3 (seção 4) | A (via Dossiê A) |

**Exemplo de ordem de grandeza** (cálculo meu, **C**, simplificado, para mostrar o tamanho do erro):
- **Ambiente:** dormitório de 3,0 × 4,0 m (12 m²) em SP, apartamento de andar intermediário (sem cobertura). Uma fachada a oeste com 10,4 m² e janela de 1,5 m² em vidro simples, sem sombreamento. Duas pessoas, LED de 60 W, TV de 100 W. Interno a 24 °C.
- **Cargas estimadas no pico (16–17 h):**
  - vidro: cerca de 450 W solar + 70 W de condução;
  - parede: cerca de 300 W;
  - pessoas: 140 W sensível + 90 W latente;
  - iluminação e TV: 160 W;
  - infiltração: cerca de 40 W.
- **Resultado:** cerca de **1,25–1,35 kW (4.300–4.600 BTU/h)**. Com 10–15% de margem de seleção, um modelo de 7.000 ou 9.000 BTU/h atende.
- **Comparação:** a regra de 800 BTU/h·m² (sol da tarde) dá 9.600 BTU/h e leva a um aparelho de 12.000 BTU/h.
- **Conclusão:** neste caso, a regra superdimensiona por um fator de **1,6 a 2,5**. Com inverter, o custo extra é sobretudo de compra e de infraestrutura elétrica. Com convencional on/off, há também perda de desumidificação.
- Em cobertura, ou com pano de vidro a oeste, a regra pode **subdimensionar**.

### 1.5 Diversidade e simultaneidade (por que a soma das capacidades não é a demanda)

| Nível | O que a norma ou o fabricante dizem | Conf. |
|---|---|---|
| Unidade de tratamento (várias zonas) | Carga = máxima simultânea do conjunto, "não necessariamente a soma dos máximos das zonas"; aplicar fator de simultaneidade a pessoas, iluminação e equipamentos (NBR 16401-1:2008, 6.3.1.1 e 6.3.1.2) | A |
| Sistema central e multi-split | Idem (6.4.1). A NBR 6401:1980 já admitia dimensionar a central "em função da carga máxima simultânea" (9.1) | A |
| VRF | A soma nominal das evaporadoras pode ficar entre **50 e 130%** da condensadora (Samsung DVM S, *Technical Data Book*, p. "Combination Ratio"). Acima de 130%, só com condições específicas: curvas até 150–180% conforme o tipo de evaporadora e a taxa mínima de operação, e alguns tipos limitados a 130%. Acima de 130%, a capacidade máxima do sistema não cresce | A (`C-manuais/samsung-DVMS-ODU-samtech.txt`) |
| VRF Daikin | Com a condensadora acima ou abaixo das evaporadoras e desnível estendido de 40 a 90 m, a **taxa mínima de conexão** sobe de 80% para 110% (RXYQ-T, manual de instalação) | A (`C-manuais/daikin-RXYQ72-408TATJU-IM-US.txt`) |
| Residencial multifamiliar (apartamento com 3–5 splits) | **Na unidade:** a carga simultânea máxima ocorre de dia (sala e cozinha) ou à noite (dormitórios). Raramente todos os ambientes estão no pico ao mesmo tempo. **No edifício:** a diversidade entre apartamentos é ainda maior. As concessionárias aplicam fatores de demanda por número de aparelhos ou por área da unidade (seção 10.1) | C (raciocínio) / A (concessionárias, seção 10.1) |
| Elétrica do apartamento | O circuito de cada split é dimensionado pela corrente máxima do aparelho; a diversidade entra no alimentador e na entrada | A (NBR 5410, via Dossiê A, 6.4) / C |

**Implicações:**
1. **Condensadora de multi-split ou de mini-VRF por apartamento:** dimensionar pela carga simultânea da unidade, não pela soma das evaporadoras.
2. **Gerador e entrada de energia do condomínio:** aplicar a diversidade da concessionária. Somar as potências de placa de todos os splits superdimensiona transformador, ramal e gerador.
3. **Infraestrutura seca** (tubulação e eletroduto de espera): é por ambiente e não tem diversidade. Cada ponto é instalado.

Fontes da seção 1:
- NBR 16401-1:2008 (texto OCR): https://pdfcoffee.com/nbr-16401-1-pdf-free.html
- NBR 6401:1980: https://www.portaldoeletrodomestico.com.br/downloads/normas/NBR+06401.pdf
- ASHRAE 2021 via ashrae-meteo: https://ashrae-meteo.info/v3.0/ (WMO 837800 e 838990; respostas JSON em `B-work/dl-main/m_*.json`)
- Varejo (regra de bolso): https://www.buscape.com.br/ar-condicionado/conteudo/como-calcular-a-potencia-do-ar-condicionado ; https://canaltech.com.br/eletro/como-calcular-os-btus-do-ar-condicionado-para-sua-casa-veja-uma-tabela-simples/
- Trane TRACE 3D Plus: https://trace3dplus.help.trane.com/resources.html
- Samsung DVM S Technical Data Book e Daikin RXYQ-T IM (cópias locais em `C-manuais/`)
- ABRAVA, comunicado QAI (05/08/2024): https://abrava.com.br/wp-content/uploads/2024/08/Comunicado-de-Alteracoes-na-legislacao-brasileira-sobre-qualidade-do-ar-interno-Confira.pdf

---
## 2. Seleção de sistemas

### 2.1 Conversões e convenções que confundem

| Termo | Valor | Observação | Conf. |
|---|---|---|---|
| 1 TR (tonelada de refrigeração) | 12.000 BTU/h = **3,517 kW** | — | A (definição) |
| 1 kW | 3.412 BTU/h | — | A |
| "HP" em VRF e split comercial | **Não é unidade física de capacidade.** É designação de modelo: LG Multi V 5 de 10 HP = 28,0 kW (≈ 8,0 TR); de 8 HP = 22,4 kW (≈ 6,4 TR) | Em média, cerca de 2,8 kW por "HP" de catálogo (C) | A (catálogo LG Brasil 2023) |
| EER / COP | W de capacidade por W elétrico, em condição nominal (plena carga) | EER para resfriamento, COP para aquecimento, na maioria dos catálogos | A |
| IDRS | Índice de desempenho de resfriamento sazonal (ISO 16358-1), métrica Inmetro para split < 19 kW | Classe A pela INI-C: **≥ 5,50 até 31/12/2027 e ≥ 7,00 a partir de 01/01/2028** | A (INI-C, Tab. 7.1) |
| ICOP / IPLV / IEER | Coeficientes ponderados em carga parcial (AHRI 340/360, 1230, 551/591) | Usados pela INI-C para splitão, self, rooftop, VRF e chiller | A (INI-C) |
| kW/TR | 3,517 ÷ COP | COP 6,0 ≈ 0,59 kW/TR; COP 3,0 ≈ 1,17 kW/TR | C (cálculo) |

### 2.2 Matriz de sistemas

Legenda de custo relativo (instalado, por kW de capacidade, ordem de grandeza): **$** baixo · **$$** médio · **$$$** alto. É estimativa de mercado (**C**). A precificação real fica para a missão de preços.

| Sistema | Faixa típica | Aplicação típica | Eficiência de referência | Vantagens | Limitações | Custo | Conf. |
|---|---|---|---|---|---|---|---|
| **Split hi-wall** (1×1) | 7.000–30.000 BTU/h; alguns até 36.000 (≈ 2–9 kW) | Dormitório, sala, pequeno escritório | Inverter de mercado com IDRS de 5,5 a mais de 8. Classe A ≥ 5,50 até 2027 e ≥ 7,00 a partir de 2028 | Simples; condensadora individual; manutenção barata | Uma condensadora por evaporadora (fachada poluída); sem ar exterior; filtro grosso (sem classe ISO) | $ | A (faixas Gree 2026: 9–30k BTU/h; INI-C) |
| **Multi-split** (1 condensadora × 2–5 evaporadoras) | 18.000–48.000 BTU/h (≈ 5–14 kW) | Apartamento com pouca área de varanda técnica | EER/COP nominal de 3,5–5,1 (Gree G-Max, 18–48 kBTU/h) | Uma condensadora por unidade | Capacidade limitada; linhas longas; falha da condensadora para todos os ambientes | $$ | A (Gree 2026) |
| **Cassete** (1, 2 ou 4 vias; 360°) | 18.000–60.000 BTU/h (≈ 5–17 kW) | Loja, sala comercial, salão de festas | Similar ao split comercial; ICOP classe A ≥ 3,72–3,78 (19–70 kW) | Distribuição uniforme; discreto | Exige forro com altura útil de 250–300 mm (C); dreno com bomba | $$ | A (Gree 24–55k; INI-C) |
| **Piso-teto** | 18.000–80.000 BTU/h | Salão, academia, comércio sem forro | Idem | Sem forro; instalação rápida | Estética; alcance de jato limitado | $–$$ | A (Gree 36–57k) / C |
| **Dutado (built-in)** baixa ou média pressão | 9.000–60.000 BTU/h em linha residencial e comercial leve; "splitão" de 5 a 30 TR (C) | Apartamento de alto padrão com forro; lojas | Igual à categoria (INI-C, Tab. 7.1) | Invisível; permite ar exterior filtrado | Exige forro, plenum, grelhas, dutos e balanceamento; pressão estática disponível limitada (verificar no catálogo) | $$ | A (INI-C) / C |
| **Mini-VRF** | 4–12 HP (12–34 kW); LG Multi V S de 4 a 6 HP é **220 V monofásico** e aceita até 8–13 evaporadoras | Casa grande, cobertura, andar corporativo pequeno, condomínio (áreas comuns) | EER 3,9–4,2; COP 4,2–4,6 (Multi V S compacto) | Uma condensadora para vários ambientes, inclusive dutados; controle individual | Carga de refrigerante concentrada (ver 2.3); projeto e start-up pelo fabricante | $$–$$$ | A (LG 2023) |
| **VRF bomba de calor** (2 tubos) | 8–96 HP por sistema (cerca de 22–270 kW) | Escritório, hotel, hospital (áreas não críticas), retrofit | EER 3,6–4,7; COP 3,7–5,2 (Multi V 5, 10–96 HP). INI-C classe A: ICOP ≥ 3,72–4,28 conforme a capacidade | Modular; poucas casas de máquinas; linhas finas (sem shaft de água) | Todas as evaporadoras do sistema em resfriamento **ou** em aquecimento | $$$ | A (LG 2023; INI-C, Tab. 7.4) |
| **VRF com recuperação de calor** (3 tubos ou caixa HR/BC) | Idem | Edifício com fachadas opostas e núcleo interno; hotel | ICOP classe A ≥ 3,66–4,22 | Resfria e aquece ao mesmo tempo, com transferência de calor | Caixas HR/BC (mais pontos de manutenção e desníveis limitados entre caixas: 30 m e 15 m no Multi V Water 5) | $$$ | A (LG; INI-C) |
| **VRF a água** | 8–60 HP (Multi V Water 5) | Edifício alto sem área de condensadora; integração com torre ou anel geotérmico | ICOP classe A ≥ 3,46–4,69 | Condensadora interna; sem limite de fachada | Exige circuito de água de condensação e torre | $$$ | A |
| **Self-contained** (a ar ou a água) | 5–40 TR (C) | Andar corrido, loja grande, auditório | ICOP classe A ≥ 3,22–3,78 (a ar) ou 3,90–4,07 (a água) | Uma máquina por andar; dutável; aceita ar exterior | Casa de máquinas por pavimento; condensador remoto ou torre | $$ | A (INI-C) / C (faixa) |
| **Rooftop** | 3–150 TR (C) | Supermercado, galpão, loja térrea | Idem (INI-C, Tab. 7.1) | Tudo na cobertura; economizador | Carga concentrada na cobertura; dutos externos isolados e estanques | $$ | A (INI-C) / C (faixa) |
| **Chiller a ar + fan-coils** | Parafuso de 80–500 TR; scroll modular (C) | Edifício médio, hospital, shopping | INI-C classe A: COP ≥ 2,985 (≈ 1,18 kW/TR) a plena carga; IPLV ≥ 4,048–4,137 | Sem torre; água como fluido (seguro em ambiente ocupado) | Área na cobertura; ruído; bombas; isolamento da rede | $$$ | A (LG 2023; INI-C, Tab. 7.6) |
| **Chiller a água + torre + fan-coils** | Centrífugo de 200–3.000 TR (1 compressor) e 1.500–5.000 TR (2 compressores); mancal magnético de 200–2.200 TR; parafuso de 80–400 TR | Edifício grande, hospital, shopping, data center | INI-C classe A, centrífugo: COP ≥ 5,771–6,286 (≈ 0,56–0,61 kW/TR); IPLV ≥ 6,401–7,041 | Menor kW/TR; vida longa | Torre (água de reposição, tratamento, Legionella), NR-13, sala de máquinas, operador | $$$ | A (LG 2023; INI-C) |
| **DOAS** (unidade dedicada de ar exterior) | Conforme a vazão de ar exterior | Complemento de VRF, split ou fan-coil em comercial | — | Trata o latente do ar exterior separado da carga sensível; dá controle real de vazão e filtragem | Mais uma máquina, rede de dutos e dreno | $$ | B (ABRAVA, maio/2025, cita DOAS e desumidificação) / C |
| **Recuperação de energia (ERV/HRV, roda entálpica)** | ERV LG de 250–2.000 m³/h | Ar exterior alto (escritório denso, auditório, academia) | **Troca térmica (sensível) de 79–83%; entálpica de 64–80%**, conforme vazão e modo (ERV comercial LG) | Reduz a carga do ar exterior; útil em Florianópolis (latente) | Perda de carga adicional; manutenção de filtros; by-pass | $$ | A (LG 2023) |

Observação sobre faixas. Split, cassete e piso-teto vêm do catálogo Gree 2026; VRF e chiller, do catálogo comercial LG Brasil 2023. Faixas de outros fabricantes variam. **Faixas de self e rooftop sem fonte primária** (C).

**Manutenção, espaço técnico e interfaces por sistema.** Síntese de juízo técnico (**C**), salvo onde há fonte indicada.

| Sistema | Manutenção | Espaço técnico | Elétrica | Estrutura | Dreno | Fachada | PPCI |
|---|---|---|---|---|---|---|---|
| Split / multi-split | Filtro mensal; higienização; PMOC se o uso for coletivo (Lei 13.589) | Varanda técnica ou nicho ventilado; afastamentos do manual | Circuito exclusivo por condensadora (NBR 5410, 9.5.3.1, ver Dossiê A) | Desprezível (40–80 kg por condensadora) | **Um ponto por evaporadora**, com sifão ou caimento; bomba de dreno quando a gravidade não resolver | Furos de passagem e venezianas; ruído e ar quente sobre o vizinho (COE-SP, Anexo I, 7.1) | Desligar no alarme só se houver integração (residencial normalmente não exige) |
| Cassete / piso-teto / dutado | Idem, mais limpeza de bandeja e bomba | Forro de 250–350 mm (cassete) ou mais (dutado, com plenum) | Idem | Suportes em laje | Bomba de condensado integrada (cassete) | Idem | Dampers corta-fogo onde o duto cruza compartimentação (NBR 16401-1:2008, 7.6.6) |
| VRF | Contrato com credenciado; controle central | Área de condensadoras na cobertura ou no térreo com ventilação; shafts para linhas e caixas de derivação acessíveis | Alimentação trifásica dedicada por condensadora; evaporadoras em circuito próprio (NBR 16401-1:2008, 14.5); quadro com medição (14.3 e 14.4) | Conjuntos de 150–200 kg por módulo; base com amortecedores | Rede de dreno por pavimento | Grelhas ou venezianas de descarga se a condensadora ficar em pavimento técnico | Detecção de vazamento e válvulas de bloqueio em ambientes pequenos (ISO 5149, Dossiê A, 4); desligamento por SDAI |
| Self / rooftop | Mecânico de manutenção; filtros e correias | Casa de máquinas por andar (self) ou cobertura (rooftop) | Trifásico de média potência | Rooftop concentrado em cobertura | Bandeja e sifão com selo dimensionado pela pressão (NBR 16401-3:2008, 7.2.6) | Tomada de ar exterior e descarga de condensador | Dampers, detector de fumaça no retorno (prática ASHRAE e NFPA 90A, C) e desligamento |
| Água gelada | Operação profissional; tratamento de água; NR-13 para vasos do chiller (Dossiê A) | Central de água gelada, casa de bombas, torres, shafts hidráulicos | Grandes cargas trifásicas; partida suave ou inversor; possível média tensão | Chiller e torre com água: cargas concentradas elevadas; base inercial | Drenos dos fan-coils; purga e dreno de torre | Torres a **10 m** ou mais de tomadas de ar exterior (NBR 16401-3:2008, Tab. 6) | Fan-coils e UTAs desligados pelo SDAI; dampers |

### 2.3 VRF — números que o analista precisa conferir

| Item | Valor de referência | Fonte | Conf. |
|---|---|---|---|
| Taxa de conexão (soma das evaporadoras ÷ condensadora) | **50–130%** padrão. Extensão até 150–180% conforme tipo e taxa mínima de operação; cassetes pequenos e hidrokits ficam limitados a 130% | Samsung DVM S TDB | A |
| Comprimento real máximo até a evaporadora mais distante | **165 m** (equivalente: 190 m) | Daikin RXYQ-T IM | A |
| Comprimento total da tubulação | **1.000 m** | Daikin RXYQ-T IM | A |
| Desnível condensadora–evaporadora | **50 m** (40 m com a condensadora abaixo); extensível até 90 m com taxa mínima de conexão de 80–110% | Daikin RXYQ-T IM | A |
| Desnível entre evaporadoras | 30 m (Daikin); 40 m (LG Multi V Water 5) | Manuais | A |
| Carga máxima de refrigerante por sistema | **< 100 kg** (dividir o sistema se o cálculo der 95 kg ou mais) | Daikin RXYQ-T IM | A |
| Limite de concentração de refrigerante no menor ambiente | ISO 5149 e NBR 16069 (cálculo no Dossiê A, seção 4) | Dossiê A | A/B |
| Alimentação | Mini-VRF de 4–6 HP: **220 V monofásico**. VRF de 8 HP ou mais: **trifásico 220 V ou 380 V** | LG 2023 | A |
| Peso e dimensões | Multi V 5 de 10 HP: 930 × 1.690 × 760 mm, **188 kg**. Multi V S de 10 HP: 1.090 × 1.625 × 380 mm, **144 kg** | LG 2023 | A |
| Perda de capacidade por comprimento de linha | Exigida na seleção pela NBR 16401-1:2008, 8.4: "considerar a redução da capacidade devida ao comprimento equivalente das linhas" | NBR | A |

### 2.4 Matriz de decisão (síntese para análise crítica e reengenharia)

Matriz de juízo técnico, com base nas tabelas acima (**C**).

| Situação | Primeira opção | Alternativa | Evitar |
|---|---|---|---|
| Residencial multifamiliar, padrão médio, até 4 dormitórios | Split hi-wall inverter por ambiente; condensadoras em varanda técnica | Multi-split por unidade se a varanda técnica for pequena | VRF por torre (custo, rateio, carga de refrigerante em dormitório) |
| Residencial alto padrão com forro | Mini-VRF ou dutado por unidade | Multi-split com evaporadoras dutadas | Dutado sem plenum de retorno nem grelha de retorno dimensionada |
| Área comum (salão, academia, coworking) | Cassete ou piso-teto inverter, com ar exterior (ventilador e filtro G4 ou ISO Coarse) | Mini-VRF das áreas comuns | Split sem renovação de ar em ambiente com lotação: a Portaria 3.523 exige 27 m³/h por pessoa |
| Escritório corporativo de 2.000–20.000 m² | VRF com DOAS ou ERV | Self por andar; água gelada acima de cerca de 300–500 TR | VRF sem ar exterior tratado |
| Edifício grande, hospital, shopping | Água gelada, chiller a água + torre (se houver água) ou chiller a ar | VRF em blocos administrativos | — |
| Cobertura sem capacidade de carga | Condensadoras distribuídas, VRF a água ou chiller com base estrutural reforçada | — | Pôr chiller ou condensadoras de 190–1.000 kg sem consulta ao estrutural |
| Florianópolis (latente alto) | Prever desumidificação (DOAS ou ERV entálpico); inverter bem dimensionado | — | Superdimensionar split on/off |

Fontes da seção 2:
- Catálogo comercial LG Brasil 2023 (`C-manuais/lg-BR-catalogo-comercial-HVAC-202310.txt`)
- Catálogo Gree 2026 (`C-manuais/gree-catalogo-2026.txt`)
- Samsung DVM S TDB (`C-manuais/samsung-DVMS-ODU-samtech.txt`)
- Daikin RXYQ-T IM (`C-manuais/daikin-RXYQ72-408TATJU-IM-US.txt`)
- INI-C, Portaria Inmetro 309/2022, Tabelas 7.1 a 7.6 (`B-work/dl-elet/inic/inic.txt`)
- NBR 16401-1:2008, 8.4: https://pdfcoffee.com/nbr-16401-1-pdf-free.html
- ABRAVA, maio/2025: https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf

---
## 3. Distribuição de ar

### 3.1 Métodos de dimensionamento de dutos (NBR 16401-1:2008, 10.2, A)

| Método | O que diz a norma | Valor | Conf. |
|---|---|---|---|
| **Fricção constante** (igual perda de carga) | Perda uniforme em toda a rede, "entre 0,7 e um máximo de 4,0 Pa/m ou 5,0 Pa/m". **Recomenda 1,0 ou 1,3 Pa/m** para perda moderada. Ramais curtos perto do ventilador podem ter perda maior, para não estrangular registros (10.2.2) | **1,0–1,3 Pa/m** (≈ 0,12–0,16 in.c.a./100 ft) | A |
| **Recuperação estática** (método clássico Carrier) | "Leva a dimensões excessivas … resultados práticos incertos … **não sendo recomendado seu uso**" (10.2.3.2) | — | A |
| **Método T** (otimização de custo de ciclo de vida) | Facultativo; justificável em sistemas grandes (10.2.4) | Software | A |
| Dados de perda de carga | Duto circular de chapa galvanizada com rugosidade de 0,09 mm; diâmetro equivalente e coeficientes de singularidades pela ASHRAE (10.2.1). Flexíveis e fibrosos: dados do fabricante | — | A |
| Especificação de projeto típica (exemplo real) | Fricção constante ≤ 1,3 Pa/m; dutos em classe de pressão 500; juntas flangeadas | Especificação técnica UFG, 2016 | B |

Conversão: 1 Pa/m = 0,122 in.c.a./100 ft; o clássico "0,1 in./100 ft" = 0,82 Pa/m (C).

Regras de traçado (A, 10.1 e 10.6):
- Não instalar bocas diretamente no tronco de insuflação, salvo se ele servir a um único ambiente.
- Não usar *splitters* nas bifurcações; usar registro em cada ramal.
- **Evitar registros fechados mais de 50%**, porque geram ruído.
- **Registros de regulagem de lâminas opostas**, com autoridade sobre o fluxo.
- A distribuição correta deve sair do projeto (alocação de perdas nos ramais), com os registros só para ajuste fino.

### 3.2 Velocidades

**Velocidades recomendadas e máximas para baixa pressão (NBR 6401:1980, Tab. 13, cancelada).** É referência histórica, mas ainda usada no mercado. A fonte original é a ASHRAE de 1972 (**A**, histórico).

| Trecho | Residências: recom. / máx. (m/s) | Escolas, teatros, edifícios públicos: recom. / máx. | Industriais: recom. / máx. |
|---|---|---|---|
| Tomada de ar exterior (área de face) | 2,5 / 4,0 | 2,5 / 4,5 | 2,5 / 6,0 |
| Serpentina de resfriamento | 2,25 / 2,25 | 2,5 / 2,5 | 3,0 / 3,6 |
| Descarga do ventilador | 5,0–8,0 / 8,5 | 6,5–10,0 / 11,0 | 8,0–12,0 / 14,0 |
| Dutos principais | 3,5–4,5 / 6,0 | 5,0–6,5 / 8,0 | 6,0–9,0 / 10,0 |
| Ramais horizontais | 3,0 / 5,0 | 3,0–4,5 / 6,5 | 4,0–5,0 / 9,0 |
| Ramais verticais | 2,5 / 4,0 | 3,0–3,5 / 6,0 | 4,0 / 8,0 |

Outras referências de velocidade:
- **NBR 6401:1980, 7.1:** baixa pressão = estática até 500 Pa e **velocidade até 10 m/s**; média pressão = até 1.500 Pa e acima de 10 m/s; alta pressão = 1.500–2.500 Pa (**A**, histórico).
- **NBR 16401-3:2008, 7.4.3.5:** **face de serpentina ≤ 2,7 m/s** (local ≤ 3,2 m/s), para evitar arraste de gotas (**A**).
- **Dutos de material fibroso:** proibidos acima de **14 m/s** ou 500 Pa (NBR 16401-1:2008, 10.3.3.1 c) (**A**).
- **Pressurização:** captação ≤ 8 m/s; distribuição ≤ 10 m/s (alvenaria) ou 15 m/s (chapa, SP) (seção 6).

**Velocidades de Carrier**, transcritas em monografia da UFMG (**B**). Valores em m/s: principal de insuflação / principal de retorno / ramal de insuflação / ramal de retorno.
- Residências: 5 / 4 / 3 / 3.
- Apartamentos e hospitais: 7,5 / 6,5 / 6 / 5.
- Escritórios, bancos e comércio: 10 / 7,5 / 8 / 6.
- Teatros: 6,5 / 5,5 / 5 / 4.
- Indústria: 15 / 9 / 11 / 7,5.

Esses valores são maiores que os da NBR 6401 para residências. Use os menores quando o ruído for crítico (C).

**Ruído.** Os níveis máximos nos ambientes seguem a **NBR 10152** (NBR 16401-1:2008, 7.4.1). Os valores por ambiente estão em aberto (Dossiê A, 5.4). Ambiente abaixo de **NC 30** exige especialista em acústica (10.9.3). O nível de pressão sonora deve ser calculado com a potência sonora do ventilador e a atenuação dos ramais (10.9). Atenção ao **ruído de baixa frequência de centrífugos** (10.9.2) (**A**). Como prática (C), as velocidades da Tab. 13 para residências mantêm o ruído de duto compatível com dormitório. Acima delas, o difusor e o registro passam a ser a fonte de ruído.

**NC de referência de prática** (EngineeringToolbox, sem norma de origem; **C**; não usar como exigência sem a NBR 10152):

| Ambiente | NC |
|---|---|
| Apartamento, residência, quarto de hotel | 25–35 |
| Escritório privativo / sala de reunião | 30–35 / 25–30 |
| Escritório open-plan | 35–40 |
| Quarto de hospital | 25–30 |
| Sala de aula | 25–30 |
| Restaurante | 40–45 |

### 3.3 Classes de pressão e de vazamento (NBR 16401-1:2008, A)

| Classe de pressão | Pressão estática de operação |
|---|---|
| 125 | até 125 Pa |
| **250 (padrão se não houver indicação)** | 125–250 Pa |
| **500 (padrão a montante de caixas VAV)** | 250–500 Pa |
| 750 / 1.000 / 1.500 / 2.500 | até 750 / 1.000 / 1.500 / 2.500 Pa |

A classe de cada trecho deve constar nos desenhos (10.4.1.3).

| Aplicação | Classe máxima de vazamento C_L | Amostragem para ensaio |
|---|---|---|
| Duto no ambiente, sobre o forro ou em ambiente condicionado de outra zona | **17** | 20–30% da área planificada |
| Duto **externo** ao ambiente condicionado | **8** | 20–30% |
| Com filtragem fina | 8 | 50% |
| Áreas estéreis ou UR < 45% | 4 | 100% |

- **C_L** em mL/s por m² de superfície de duto a 1 Pa, com vazamento **Q = C_L·ΔP^0,65 / 1000** (L/s·m²).
- Exemplo da norma: C_L = 8 → 0,29 L/s·m² a 250 Pa e 0,45 L/s·m² a 500 Pa.
- Os ensaios seguem o *SMACNA Air Duct Leakage Test Manual*, com pressão de ensaio ≤ classe do duto (10.4.2.3).
- Dutos circulares e ovais com emenda espiral cravada dispensam selagem da emenda.
- A edição 2024 trocou o método de vazamento (novo Anexo D), segundo o Dossiê A, 2.2. **Não lido.**
- **Divergência:** a monografia da UFMG que transcreve a tabela dá **C_L = 34** para "duto em ambiente condicionado de outra zona", enquanto o OCR da norma mostra 17. Fico com o OCR, que é texto da norma, mas confira (B × A).
- Ordem de grandeza (palestra SMACNA Brasil/IE 2023, **B**): rede malfeita vaza **25% a mais de 30%** da vazão; ensaio de estanqueidade custa cerca de **R$ 1.500–3.000 por seção** (valor de 2023).
- Cálculo meu (C): C_L = 17 equivale a cerca de 0,62 L/s·m² a 250 Pa e 0,97 L/s·m² a 500 Pa.

### 3.4 Chapa: bitola × maior lado, espessura e peso

**(a) Tabela clássica, NBR 6401:1980, Tab. 14** (cancelada; baixa pressão até 500 Pa). É a que o mercado ainda usa como atalho (**A**, histórico):

| Bitola do aço galvanizado | Espessura (mm) | Retangular: lado maior (mm) | Circular calandrado com costura longitudinal: Ø (mm) | Circular helicoidal: Ø (mm) | Alumínio equivalente |
|---|---|---|---|---|---|
| **#26** | 0,50 | **até 300** | até 450 | até 225 | #24 (0,64 mm) |
| **#24** | 0,64 | **310–750** | 460–750 | 250–600 | #22 (0,79) |
| **#22** | 0,79 | **760–1.400** | 760–1.150 | 650–900 | #20 (0,95) |
| **#20** | 0,95 | **1.410–2.100** | 1.160–1.500 | 950–1.250 | #18 (1,27) |
| **#18** | 1,27 | **2.110–3.000** | 1.510–2.300 | 1.300–1.500 | #16 (1,59) |

**(b) Método vigente, NBR 16401-1:2008, Anexo B (reprodução autorizada da SMACNA 2005)** (**A**):
- Cobre classes de 125, 250 e 500 Pa, retangulares e ovais até 1.800 mm de lado maior, circulares até 1.800 mm. Fora disso, vale a SMACNA *HVAC Duct Construction Standards* (B.1, 11.1).
- **A maior dimensão define a espessura dos quatro lados.** As Tabelas B.4 a B.9 combinam espessura, código de rigidez de junta e reforço, e espaçamento entre juntas (3,00 a 0,60 m). Coluna 2: espessura que dispensa reforço.
- A escolha da combinação é do instalador (B.2.2).
- Espessuras nominais por bitola US gage da NBR (Fig. B.1): **#28 = 0,48 mm; #26 = 0,55; #24 = 0,70; #22 = 0,85; #20 = 1,00; #18 = 1,31; #16 = 1,61 mm**.
- **Diferença em relação à NBR 6401:** a NBR 6401 usava 0,50 / 0,64 / 0,79 / 0,95 / 1,27 mm para #26 / 24 / 22 / 20 / 18. São tabelas de bitola diferentes; sempre especifique **a espessura em mm**, não só o número da bitola.
- Exemplo da norma (500 Pa): duto de 750 × 300 com juntas a 1,50 m → chapa de **0,70 mm** com juntas E, sem reforço intermediário; ou 0,55 mm com juntas D e reforços D a 0,75 m.
- Na Tab. B.4 (125 Pa), a chapa que **dispensa reforço** (coluna 2) cresce com o lado maior. Leitura do OCR:
  - 0,55 mm até 450 mm;
  - 0,70 mm em 451–500 mm;
  - 0,85 mm em 501–600 mm;
  - 1,00 mm em 601–650 mm;
  - 1,31 mm em 651–900 mm;
  - 1,61 mm em 901–1.200 mm;
  - acima de 1.200 mm, só com reforço.
- **Sem reforço, a chapa é bem mais grossa que a da tabela antiga.** O mercado usa chapa fina com juntas TDC e reforços. O peso real depende da combinação escolhida pelo instalador.
- **Com juntas TDC** (bobina de 1,20 m, juntas a 1,20 m), que é a construção usual de mercado (**A−**). Fonte: Tabelas B.8 e B.9 do Projeto ABNT/CB-55 55.002.03-001/1, de julho de 2008, lidas em imagem na palestra SMACNA Brasil/IE 2023 pela sub-frente de dutos:

| Lado maior (mm) | Classe 250 Pa (Tab. B.8) | Classe 500 Pa (Tab. B.9) |
|---|---|---|
| até 700 | 0,55 mm | 0,55 mm |
| 701–900 | 0,55 mm | 0,70 mm |
| 901–1.000 | 0,70 mm | 0,85 mm |
| 1.001–1.200 | 0,70 mm | 0,85 mm + tirante na junta (ou reforço 2C) |
| 1.201–1.500 | 0,85 mm | 1,00 mm + tirante (ou 2E/2H) |
| 1.501–1.800 | 0,85 mm + tirante na junta (ou 2E) | 1,00 mm + tirante |

  - Com reforço adicional a cada 0,60 m, na classe 250: 0,55 mm até 1.200 mm; 0,70 até 1.500; 0,85 até 1.800.
  - Figura B.3 (TDC): flange com H = 35 mm; grampos ≥ 0,85 mm × 152 mm, a cada 150 mm ou menos; cantos de 1,61 mm. **T24 não equivale a TDC.**
- **Consequência para o levantamento.** Em duto TDC de 250 Pa, a NBR aceita **0,55 mm (≈ #26) até 900 mm** de lado maior. A tabela antiga pede #24 já a partir de 310 mm. Aplicar a tabela antiga a TDC de baixa pressão **superestima a chapa** na faixa de 31–90 cm. Aplicá-la a duto de 500 Pa, ou sem junta rígida, pode **subestimar**. Defina primeiro a classe de pressão e o tipo de junta.
- Dutos circulares (Tab. B.9, até 2.500 Pa positivos), espessura com emenda longitudinal / com emenda espiral:
  - **0,48 mm** até Ø 350 mm;
  - 0,55 mm em Ø 400–450;
  - 0,70 / 0,55 mm em Ø 500–600;
  - 0,85 / 0,70 mm em Ø 750–1.000;
  - 1,00 / 0,85 mm em Ø 1.200–1.500;
  - 1,31 / 0,85–1,00 mm em Ø 1.650–1.800.

**(c) Peso da chapa galvanizada.**

| Bitola | Espessura (mm) | Peso (kg/m²) | Fonte | Conf. |
|---|---|---|---|---|
| GSG #26 | 0,50 | **4,00** | SINAPI, insumo 11051 | A |
| GSG #24 | 0,64 | **5,12** | SINAPI, insumo 43106 | A |
| GSG #22 | 0,80 | **6,40** | SINAPI, insumo 11049 | A |
| GSG #20 / #19 / #18 / #16 / #14 | 0,95 / 1,11 / 1,25 / 1,55 / 1,95 | 7,60 / 8,88 / 10,00 / 12,40 / 15,60 | SINAPI (insumos 43668, 11046, 11027, 11061, 11026, via Orçamentor; sub-frente de dutos) | B |
| Fórmula SINAPI | e (mm) | **8,0 × e** | — | A |

Fonte: SINAPI, via sub-frente de dutos (insumos 43668, 11046, 11027, 11061 e 11026: https://orcamentor.com/insumo/11051/ e seguintes).

**Referência internacional, SMACNA 1995, Apêndice A.1** (chapa galvanizada GSG, ASTM A653; **A**). A nominal é a espessura usada pela NBR 16401-1:2008 no Anexo B:

| Bitola | GSG nominal (mm) | GSG mínima (mm) | kg/m² (galvanizada) | MSG preta (mm / kg/m²) |
|---|---|---|---|---|
| #28 | 0,475 | 0,395 | 3,81 | 0,378 / 3,05 |
| #26 | 0,551 | 0,471 | 4,42 | 0,455 / 3,66 |
| #24 | 0,701 | 0,601 | 5,64 | 0,607 / 4,88 |
| #22 | 0,853 | 0,753 | 6,86 | 0,759 / 6,10 |
| #20 | 1,006 | 0,906 | 8,08 | 0,912 / 7,23 |
| #18 | 1,311 | 1,181 | 10,52 | 1,214 / 9,76 |
| #16 | 1,613 | 1,463 | 12,96 | 1,519 / 12,21 |

**Divergências entre tabelas e qual usar** (C):
- **O comércio brasileiro e o SINAPI** usam #26 = 0,50 mm, #24 = 0,64 e #22 = 0,80.
- **A NBR 16401-1:2008 e a SMACNA** usam #26 = 0,55 mm, #24 = 0,70 e #22 = 0,85.
- **Prancha DT-02 da SES-SP:** mistura espessura USS (por exemplo, #26 = 0,48 mm) com peso galvanizado GSG (4,43 kg/m²) (sub-frente de dutos, **B**).
- **Consequência:** orçar pelo peso SINAPI quando o projeto exige a espessura SMACNA/NBR **subestima a chapa em cerca de 10%**. Especifique e orce **em mm**.
- **Sem fonte:** catálogo de siderúrgica e NBR 7008 não consultados; #28 no SINAPI não encontrada.

Revestimento exigido: chapa galvanizada **grau B, Z250 (250 g/m²)**, NBR 7008 (NBR 16401-1:2008, 10.3.1.1) (**A**).

**(d) Consumo de chapa por m² de duto (SINAPI, CT "Dutos para ar condicionado", 03/2024)** (**A**):
- **Fabricação de duto retangular, trecho reto:**
  - #26: **4,5293 kg** de chapa por m² de duto, ou 1,132 × o peso nominal;
  - #24: 5,6586 kg (1,105 ×);
  - #22: 7,0157 kg (1,096 ×).
- O SINAPI inclui ainda cantos TDC #18: 7,4 un/m² na #26, 3,85 na #24 e 2,67 na #22.
- **Critério de medição:** "área do trecho reto planificado: comprimento × perímetro da seção". Curvas, reduções e tês têm composições próprias. Suporte é composição à parte (em m²). Isolamento por manta colada, fixada com fita ou com clavo, também à parte.
- Painel pré-isolado: PU revestido em alumínio nas duas faces, 20 mm, 1,0 m² por m² de duto, mais fita aluminizada.

### 3.5 Outros tipos de duto

| Tipo | Limites e requisitos | Fonte | Conf. |
|---|---|---|---|
| **Fibroso (painel de lã de vidro)** — NBR 16401-1:2008, 10.3.3 | Proibido: ao tempo; enterrado ou embutido; **> 500 Pa ou > 14 m/s**; **colunas de mais de dois pavimentos**; com risco de condensação interna ou externa sem barreira; **trechos com registro corta-fogo**; junto a aquecedores; sistemas sem controle de temperatura máxima. Construção pela SMACNA *Fibrous Glass Duct Construction Standards* (11.2) | NBR | A |
| Exemplo: Isover Climaver Neto (painel de lã de vidro) | λ = 0,032–0,038 W/m·K; reação ao fogo Euroclasse **B-s1,d0**; pressão até 800 Pa; velocidade até 18 m/s; estanqueidade ATC1 (EN 13403). **No Brasil prevalecem os limites mais restritivos da NBR (500 Pa e 14 m/s)**. A linha Climaver vendida no Brasil declara "Classe II-A IT 10" | Ficha técnica; AECweb | A (ficha) / B (BR) / C (prevalência) |
| **Painel PIR ou PU com alumínio** (NBR 16235:2013 — Dossiê A) | Kingspan Isoeste PIR-alu: densidade cerca de 35 kg/m³; **20 mm em área interna e 30 mm em área externa**; reação ao fogo **C-s2,d0** (EN 13501-1); estanqueidade classe C (EN 13403/EN 1507). Kingspan KoolDuct (fenólico): 22 e 30 mm; até **25,4 m/s**; **+1.000 / −750 Pa**; UL 181 Class 1 | Fichas | A |
| Exigência de reação ao fogo no Brasil | Materiais de duto, isolamento e vedação: **Ip < 25 (classe A, NBR 9442) e Dm ≤ 450 (ASTM E662)**; nada que desprenda vapores tóxicos (NBR 16401-1:2008, 7.6.8). **Euroclasse não substitui o laudo NBR 9442** sem aceitação do projetista ou do bombeiro | NBR | A / C |
| **Flexível** | Laminado de poliéster e alumínio, ou polímero equivalente, conforme **EN 13180**. Removível para limpeza; sem excesso de comprimento; não dobrado na saída do colarinho; "o mais retilíneo possível" (NBR 16401-1:2008, 10.3.2) | NBR | A |
| Flexível (SMACNA 1995, *Flexible Duct Installation Standards*) | Usar o **menor comprimento possível** (S3.23); **raio de curva ≥ 1 diâmetro** na linha de centro, **sem compressão** (S3.24); colarinho ≥ 51 mm; luva de emenda ≥ 102 mm; inserção ≥ 25 mm; abraçadeira (S3.30–S3.33); suporte a cada **1,5 m** no máximo. Comprimir o flexível aumenta custo e perda de carga | SMACNA (cópia pública) | A |
| Limite de comprimento de flexível | **Nenhum número na NBR 16401-1:2008.** A SMACNA 1995 registra que **conectores flexíveis classificados pela UL** estão limitados a **14 ft (4,27 m)** instalados, por remissão à NFPA 90A, que não li. O "máximo de 1,5 m, 2 m ou 3 m" de especificação brasileira é regra de projetista | SMACNA 1995, §3.5 (sub-frente de dutos) | A (SMACNA) / C (prática BR) |
| Compressão do flexível | Perda de carga cerca de **2×** com 15% de compressão e **4×** com 30% (ADC, via resumo de busca) | Sub-frente de dutos | C |
| Flexível isolado (especificação típica) | Manta de fibra de vidro de 25 mm com capa de alumínio e poliéster (barreira de vapor) | UFG, 2016 | B |

### 3.6 Isolamento térmico de dutos (NBR 16401-1:2008, 10.8, A)

- Dutos metálicos devem ser isolados para reduzir ganho de calor e **evitar condensação**.
- Isolante fibroso (células abertas ou semifechadas) em duto de ar frio exige **barreira de vapor**. Ela é dispensada se o isolante tiver células fechadas com **µ ≥ 2.500** (UNE 92106).
- **Retorno e insuflação que correm dentro do recinto condicionado não precisam de isolamento** (10.8.3).
- Material, espessura e condutividade são definidos pelo projetista e marcados nos desenhos. Cintas e abraçadeiras não podem esmagar o isolante (10.8.4).
- Reação ao fogo conforme 7.6.8; isolante sem CFC e sem amianto (10.8.5).
- **A NBR não fixa espessura mínima de isolamento de duto.**

| Prática de especificação | Valor | Fonte | Conf. |
|---|---|---|---|
| Manta de lã de vidro, 38 mm, 20 kg/m³, face de alumínio e kraft, colada com PVA, cintada e com juntas seladas por fita de alumínio | Dutos em casa de máquinas, ambiente não condicionado e entreforro | Especificação UFG, 2016 | B |
| Manta de polietileno expandido com face metalizada; manta de lã de vidro aluminizada; manta de lã de vidro aglomerada | Composições de isolamento de duto | SINAPI, CT dutos 03/2024 | A |
| Lã de vidro aluminizada de 25 mm; lã de rocha de 40 kg/m³ | Pranchas da SES-SP | Sub-frente de dutos | B |
| Manta Isoflex: 25 mm (R ≈ 0,8 m²·K/W), 38 mm (R ≈ 1,0) e 50 mm (R ≈ 1,3); fabricante declara "classe II-A IT 10" | Catálogo AECweb | Sub-frente de dutos | B |
| Duto de pressurização de escada (hospital SES-SP) | Lã de rocha de 76 mm e 144 kg/m³, como proteção térmica e ao fogo | Memorial SES-SP, sub-frente de dutos | B |
| Referência dos EUA (IECC) | R-8 na insuflação e R-6 no retorno (≈ 1,41 e 1,06 m²·K/W), em duto fora do envelope | PNNL, sub-frente de dutos | B |
| Espuma elastomérica (células fechadas, sem barreira adicional se µ ≥ 2.500) | 13–25 mm | Mercado | C |

### 3.7 Difusores, grelhas e venezianas

| Requisito | Valor | Fonte | Conf. |
|---|---|---|---|
| Seleção | Conforme instruções do fabricante; **modelo, tamanho e vazão de projeto em planta** (NBR 16401-1:2008, 9.2.1). Respeitar a velocidade na zona ocupada e a variação de temperatura da NBR 16401-2 (9.1.1) | NBR | A |
| Regulagem | Difusores e grelhas **com dispositivo de regulagem de vazão** (9.1.1) | NBR | A |
| Curto-circuito | Evitar arranjos que prejudiquem a eficiência de ventilação E_z (9.1.2) | NBR | A |
| VAV | Difusores que evitem o "despejo" do ar em vazão reduzida (9.2.2) | NBR | A |
| Velocidade na zona ocupada (operação, NBR 17037) | **≤ 0,20 m/s** | ABRAVA, 2024 | B |
| Alcance (*throw*) | Selecionar para velocidade terminal de **0,25 m/s** (prática de catálogo; em escritório, 0,25–0,50 m/s conforme o critério ADPI da ASHRAE) | Mercado e ASHRAE (não conferido) | C |
| Tomada de ar exterior (veneziana) | 2,5 m/s recomendado na **área de face**; máximo de 4,0 m/s (residências) a 6,0 m/s (industrial) (NBR 6401, Tab. 13). Proteção contra intempérie, tela contra insetos, sem pouso de pássaros (NBR 16401-3:2008, 7.1.4 e 7.1.5) | NBR 6401 (histórico) / NBR 16401-3 | A |
| Descarga de vários condicionadores no mesmo duto | Venezianas de sobrepressão | UFG, 2016 | B |

### 3.8 Plenum de retorno

- Luminária embutida em forro que serve de plenum de retorno transfere parte do calor para o ar de retorno, e isso deve entrar no cálculo (NBR 16401-1:2008, 6.2.2.2) (**A**).
- Rota de fuga usada como plenum: minimizar a passagem de fumaça (7.6.5) (**A**).
- **Casa de máquinas como plenum de retorno:** construção estanque, sem frestas e com porta estanque, salvo retorno por veneziana na porta (NBR 16401-3:2008, 7.2.11) (**A**).
- **Restrições a cabos e materiais combustíveis no plenum** (NFPA 90A e NEC, cabos tipo "plenum"): não há equivalente brasileiro localizado (**[SEM FONTE]** no Brasil). Use o critério Ip < 25 da 7.6.8 para tudo o que fica exposto ao fluxo (C).

### 3.9 Dampers, portas de inspeção e juntas flexíveis

| Componente | Requisito | Fonte | Conf. |
|---|---|---|---|
| Registro de regulagem | **Lâminas múltiplas de ação oposta**, com autoridade sobre o fluxo; não operar fechado mais de 50% | NBR 16401-1:2008, 10.6 | A |
| Registro de regulagem (SMACNA) | Lâminas paralelas para duas posições; opostas para modular. Junto ao difusor, fechar no máximo ¼ a ½ para não gerar ruído. Lâmina acima de 1.219 mm deve ser seccionada | SMACNA 1995 (sub-frente de dutos) | A |
| **Corta-fogo e corta-fumaça** | Qualificados por **UL 555, UL 555S ou DIN 4102-6**; selecionados para a velocidade e a pressão do ponto e com **resistência ao fogo ≥ à da compartimentação**. Em **todas as interseções** de duto com pisos, paredes e divisões da compartimentação. Acionamento compatível com a estratégia de incêndio. Mostrados nos desenhos e listados. **Instalação conforme o *SMACNA Fire, Smoke and Radiation Dampers Guide*** | NBR 16401-1:2008, 7.6.6 e 10.7 | A |
| **Corta-fogo em SP — IT-09/2025** (compartimentação, CBPMESP) | Duto que atravessa parede de compartimentação recebe **selagem corta-fogo (EI) ao redor e registro corta-fogo (EI) inserido e ancorado na parede** (4.3.7.1). Outros requisitos:<br>• ensaio pela **NBR 17136** (título não confirmado) (4.3.7.2);<br>• acionamento automático por fusível térmico ou detecção de fumaça pela NBR 17240 (4.3.7.3);<br>• **em ocupação que não seja indústria ou depósito, fechamento comandado pela detecção automática** (4.3.7.4);<br>• estado indicado na central (4.3.7.5);<br>• **fecha em caso de falha** (4.3.7.6);<br>• duto sem registro exige proteção em toda a extensão, com a resistência da parede (4.3.7.7);<br>• parede ≥ **EI 60**; a proteção de aberturas pode ter até 30 min a menos que a parede, mas **nunca menos de 60 min** (4.4);<br>• mesma lógica nos entrepisos; prumada protegida em toda a extensão leva registro nas derivações de cada pavimento (5.3.5) | IT-09/2025 (Portaria CCB-003/800/25; cópia no CBMRS), via sub-frente de dutos | A |
| Corta-fogo em SC (CBMSC) | Não pesquisado | — | lacuna |
| Damper na rede de pressurização de escada | **Proibido** (SP) | IT-13/2025 | A |
| Damper de alívio e de sobrepressão (pressurização) | Lâminas de descarga perpendiculares ao eixo (SP) | IT-13/2025, via sub-frente | A |
| Portas de inspeção | Dutos acessíveis e com portas de inspeção para limpeza conforme a **NBR 14679** | NBR 16401-3:2008, 7.5.1 | A |
| Revestimento acústico interno | Material revestido, sem desprendimento de fibras, limpável; marcar os trechos; dimensões indicadas são as **internas livres** | NBR 16401-1:2008, 10.9; NBR 16401-3:2008, 7.5.2 | A |
| Atenuadores | Superfície resistente à abrasão; absorvente revestido por película e protegido por chapa perfurada | NBR 16401-3:2008, 7.6 | A |
| Juntas flexíveis | Amortecedores de vibração em equipamentos, dutos e tubulações (NBR 16401-1:2008, 7.5). Na prática, lona (PVC) cravada em tiras de chapa galvanizada entre equipamento e duto. SMACNA: comprimento de até **254 mm**; tecido com propagação de chama ≤ 25 e fumaça ≤ 50 | NBR; UFG, 2016; SMACNA 1995 | A / B |
| Suportes | Tirantes conforme a Tab. B.2 do Anexo B (SMACNA; não acessada); sem amarração por arame. Prancha SES-SP:<br>• ferro chato de 1" × 1/8" a cada 3,0 m, até 105 cm de lado;<br>• cantoneira de 1½" a cada 3,0 m, até 150 cm;<br>• cantoneira de 2" × 2" a cada 2,5 m acima disso;<br>• vergalhão de 3/8".<br>Na UFG, espaçamento máximo de 2,5 m | NBR; UFG; SES-SP (sub-frente de dutos) | A / B |

Fontes da seção 3:
- NBR 16401-1:2008 (seções 6.2.2.2, 7.4 a 7.6, 9 a 11 e Anexo B): https://pdfcoffee.com/nbr-16401-1-pdf-free.html
- NBR 16401-3:2008 (7.1, 7.2, 7.4 a 7.6): https://pdfcoffee.com/nbr-16401-3-pdf-free.html
- NBR 6401:1980, Tabs. 13 e 14: https://www.portaldoeletrodomestico.com.br/downloads/normas/NBR+06401.pdf
- SINAPI, CT "Dutos para ar condicionado" (CAIXA, 03/2024): `C-manuais/sinapi-CT-dutos-ar-condicionado.txt`
- SMACNA *HVAC Duct Construction Standards — Metal and Flexible*, 2ª ed. 1995 (cópia pública, Public.Resource.Org): `B-work/dl-dutos/smacna1995.txt`
- Isover Climaver Neto, Kingspan KoolDuct e Kingspan Isoeste PIR-alu (fichas em `B-work/dl-dutos/`)
- Especificação técnica de HVAC da UFG (2016): https://files.cercomp.ufg.br/weby/up/124/o/ANEXO_V_-_ESPECIFICACAO_-_HVAC.pdf
- SMACNA 1995 (texto integral): https://law.resource.org/pub/us/cfr/ibr/005/smacna.duct.1995.html
- Palestra SMACNA Brasil/IE 2023, com as Tabelas B.8 a B.10 do Projeto ABNT 2008: https://www.institutodeengenharia.org.br/site/wp-content/uploads/2023/11/SMACNA_INST_ENG_2023_-_DUTOS_PARA_DISTRIBUICAO_DE_AR.pdf
- IT-09/2025 (compartimentação, CBPMESP): https://www.bombeiros.rs.gov.br/upload/arquivos/202503/25170826-it-09-25-compartimentacao-horizontal-e-compartimentacao-vertical.pdf
- Prancha DT-02 da SES-SP: https://www.saude.sp.gov.br/resources/ses/perfil/cidadao/licitacoes-cga/chm_amb_pb_hvac_r00-dt-02.pdf
- Monografias da UFMG: https://repositorio.ufmg.br/bitstream/1843/50922/1/MARCELO%20SILVA%20MONTEIRO.pdf ; https://repositorio.ufmg.br/bitstream/1843/41856/1/Monografia%20Murillo%20%28Vers%c3%a3o%20Final%29.pdf
- SINAPI via Orçamentor: https://orcamentor.com/insumo/11051/
- NC de referência: https://www.engineeringtoolbox.com/nc-noise-criterion-d_725.html
- Isover Climaver: https://www.isover.es/documents/fichas-tecnicas/ft-climaver-neto-pt.pdf ; Kingspan KoolDuct: https://refripartes.com/uploads/Kool%20Duct%20Submittal%20Sheet.pdf ; Kingspan Isoeste: https://downloads.kingspan-isoeste.com.br/Manuais/Kingspan-Isoeste-PIR-ALU-Manual-de-Instala%C3%A7%C3%A3o-PT-BR.pdf
- Sub-frente de dutos desta missão (relatório consolidado): `B-work/RELATORIO-dl-dutos.md`

---
## 4. Ar exterior e filtragem

### 4.1 Qual documento usar em 2026

Detalhes de vigência estão no Dossiê A, seções 2.4 e 3. Resumo:
- A **NBR 16401-3:2024 foi cancelada em 06/2025**, e o CB-055 recomenda a **edição de 2008**.
- A **Portaria GM/MS 3.523/1998** (27 m³/h por pessoa; filtro mínimo G1 na captação) segue em vigor.
- A **RE ANVISA 09/2003 foi revogada** em 07/2024. A **NBR 17037:2023** passou a ser a referência de QAI em operação.

**Regra prática de projeto** (C, alinhada ao Dossiê A): dimensionar o ar exterior pelo **maior valor** entre a NBR 16401-3:2008 (nível acordado com o cliente) e 27 m³/h por pessoa.

### 4.2 Método da NBR 16401-3:2008 (A — texto lido)

- **Vazão eficaz:** **V_ef = P_z·F_p + A_z·F_a** (5.2.1). P_z é o número máximo de pessoas na zona; A_z é a área útil ocupada.
- **Vazão na zona:** **V_z = V_ef / E_z** (5.2.2). Valores de E_z (Tabela 2):
  - **1,0** para insuflação de ar frio pelo forro;
  - **0,8** para ar quente pelo forro (8 °C ou mais acima) com retorno pelo forro;
  - **1,2** para deslocamento pelo piso;
  - **0,5** para ar de reposição suprido perto da exaustão ou do retorno.
- **Vazão do sistema:**
  - zona única: V_s = V_z;
  - várias zonas com 100% de ar exterior: V_s = ΣV_z;
  - várias zonas com mistura de ar exterior e recirculado: **V_s = [D·ΣP_z·F_p + ΣA_z·F_a] / E_v**, com D = P_s/ΣP_z (diversidade de ocupação).
- **E_v** vem da Tabela 3, pelo maior Z_ae = V_z/V_t: ≤ 0,15 → 1,0; ≤ 0,25 → 0,9; ≤ 0,35 → 0,8; ≤ 0,45 → 0,7; ≤ 0,55 → 0,6. A tabela **não se aplica a Z_ae acima de 0,55**.
- A densidade D da Tabela 1 serve **só quando a lotação real não é conhecida** (5.2.1).
- Níveis de vazão: **1** = mínimo; **2** = intermediário; **3** = "evidências de redução de reclamações e manifestações alérgicas". O nível é definido entre projetista e cliente (nota 2). As vazões pressupõem ar a 1,2 kg/m³; **corrigir para a densidade efetiva** (nota 4). Em São Paulo a correção é de cerca de 10%.

**Extrato da Tabela 1 (NBR 16401-3:2008).** Valores lidos na cópia OCR. Algumas células do OCR estão desalinhadas; os valores abaixo foram conferidos linha a linha (**A**, com ressalva de OCR).

| Local | D (pessoas/100 m²) | Nível 1 F_p / F_a | Nível 2 | Nível 3 | Exaustão mecânica |
|---|---|---|---|---|---|
| Escritório: diretoria / baixa / média / alta densidade | 6 / 11 / 14 / 20 | **2,5 L/s·p + 0,3 L/s·m²** | 3,1 + 0,4 | 3,8 + 0,5 | — |
| Sala de reunião | 50 | 2,5 + 0,3 | 3,1 + 0,4 | 3,8 + 0,5 | — |
| CPD (exceto impressoras) | 4 | 2,5 + 0,3 | 3,1 + 0,4 | 3,8 + 0,5 | — |
| Sala de impressoras e copiadoras | — | — | — | — | 2,5 L/s·m² |
| Hall do edifício, recepção | 10 | 2,5 + 0,3 | 3,1 + 0,4 | 3,8 + 0,5 | — |
| Call center | 60 | 3,8 + 0,6 | 4,8 + 0,8 | 5,7 + 0,9 | — |
| Supermercado (alto / médio / popular) | 8 / 10 / 12 | 3,8 + 0,3 | 4,8 + 0,4 | 5,7 + 0,5 | — |
| Mall de centro comercial | 40 | 3,8 + 0,3 | 4,8 + 0,4 | 5,7 + 0,5 | — |
| Sala de aula | 35 | 5 + 0,6 | 6,3 + 0,8 | 7,5 + 0,9 | — |
| Restaurante (salão de refeições) | 70 | 3,8 + 0,9 | 4,8 + 1,1 | 5,7 + 1,4 | — |
| Fitness center: aeróbica / aparelhos | 40 / 10 | 10 + 0,3 / 5 + 0,6 | 12,5 + 0,4 / 6,3 + 0,8 | 15,0 + 0,5 / 7,5 + 0,9 | — |
| Teatro, cinema, auditório (plateia) | 150 | 2,5 + 0,3 | 3,5 + 0,4 | 3,8 + 0,5 | — |
| **Sanitários públicos** | — | — | — | — | **35 L/s por bacia** |
| Vestiários coletivos | — | — | — | — | 2,5 L/s·m² |
| Copa | — | — | — | — | 1,5 L/s·m² |
| Câmara escura | — | — | — | — | 5,0 L/s·m² |

Fonte da tabela: adaptada da ANSI/ASHRAE 62.1:2004.

**Comparação com a Portaria 3.523** (cálculos meus, C; nível 1 e densidade D da tabela):

| Ambiente (área) | Pessoas | NBR, nível 1 | NBR, nível 3 | Portaria (27 m³/h·p) | Quem governa |
|---|---|---|---|---|---|
| Escritório de média densidade (100 m²) | 14 | 65 L/s = 234 m³/h (16,7 m³/h·p) | 372 m³/h | 378 m³/h | **Portaria** (mesmo contra o nível 3) |
| Sala de reunião (50 m²) | 25 | 279 m³/h (11,2 m³/h·p) | 432 m³/h | **675 m³/h** | **Portaria**, com folga grande |
| Restaurante (100 m²) | 70 | 1.282 m³/h | 1.940 m³/h | 1.890 m³/h | Portaria × nível 3 |
| Fitness com aparelhos (100 m²) | 10 | **396 m³/h** | 594 m³/h | 270 m³/h | **NBR** |

Em ambiente denso (reunião, auditório, salão de festas), **a Portaria dobra o ar exterior** em relação ao nível 1. É aí que o projeto costuma estar subdimensionado.

**Por que 27 m³/h por pessoa.** Uma pessoa sedentária gera cerca de 0,0052 L/s de CO₂, ordem de grandeza da ASHRAE 62.1, apêndice D (**B**). Em regime permanente, para limitar o CO₂ interno a **700 ppm acima do externo**, é preciso 0,0052/0,0007 = **7,4 L/s = 26,7 m³/h por pessoa** (cálculo meu, C). Isso coincide com o critério da NBR 17037 e com os 27 m³/h da Portaria. A NBR 16401-3:2024, cancelada, trazia colunas de cálculo para diferenciais de 500 e 700 ppm (ABRAVA, **B**).

### 4.3 Filtragem

**Tabela 5 da NBR 16401-3:2008 — classe mínima** (**A**, texto lido):

| Aplicação típica | Classe mínima |
|---|---|
| **Residências** | **G3** |
| Supermercado, mall, agências bancárias e de correios, lojas de comércio e serviços | **G4** |
| Hotéis comuns e motéis (apartamentos); lanchonete, cafeteria; ginásio, fitness center, boliche, jogos eletrônicos | G4 |
| **Escritórios, sala de reunião, CPD, digitação, call center, consultórios** | **F5** |
| Teatro, cinema, auditório, culto, sala de aula; restaurante, bar, salão de festas, salão de jogos, discoteca | F5 |
| Hotéis de 3 estrelas ou mais (apartamentos, lobby, convenções); aeroporto (saguão e embarque); biblioteca e museu (áreas do público) | F5 |
| Torre de controle; central telefônica; sala de controle eletrônico sensível | G3 + F6 |
| Biblioteca e museu (exposição e depósito de obras sensíveis); impressão (processamento de filmes) | G3 + F8 |
| Impressão (litografia, offset) | G3 + F7 |

Regras associadas (**A**):
- **6.2.2 a):** unidades de pequeno porte (fancoletes, split e multi-split) que não comportem o filtro da tabela podem usar **G3**, desde que o **ar exterior venha de sistema complementar** filtrado na classe da Tabela 5.
- **6.2.2 b):** aparelho de janela exige ar exterior por sistema complementar.
- **6.3.1:** pré-filtro adicional de ar exterior, **no mínimo G4**, junto à veneziana, quando o ar exterior entra na casa de máquinas que serve de plenum de mistura ou é distribuído por dutos a vários condicionadores a partir de ventilador central.
- **6.3.2:** dispensa-se o pré-filtro quando o ar exterior é captado na caixa de mistura ou chega a ela por duto de menos de 2 m.
- **6.3.4:** **não se admite captação de ar exterior diretamente na unidade**, mesmo junto a parede externa. O ar deve ser conduzido por duto até a entrada de retorno.
- **6.4.1:** operar filtros com vazão 10–15% abaixo da nominal.
- **6.4.2:** a classe do filtro deve constar na placa do condicionador.
- Na tabela não há filtro de gases (6.2.4).

**Classes EN 779:2002 (Tabela 4, A):**
- Grossos, por eficiência gravimétrica: G1, 50 ≤ Eg < 65%; G2, 65–80%; G3, 80–90%; **G4, Eg ≥ 90%**.
- Finos, por eficiência média em partículas de 0,4 µm: **F5, 40–60%**; F6, 60–80%; **F7, 80–90%**; F8, 90–95%; F9, ≥ 95%.

**Equivalência com a ISO 16890** (NBR ISO 16890; a NBR 16101 foi descontinuada, Dossiê A, 6.5). **Não existe correlação direta entre os ensaios.** Tabelas indicativas de fabricantes (**B**, com divergência entre fontes):

| EN 779 | ISO 16890 indicativa (Emcel UK, rev. 2025) | ISO 16890 indicativa (Xpair, FR) |
|---|---|---|
| G4 | ISO Coarse (< 50% PM10) | ISO Coarse ≥ 90% (gravimétrico) |
| M5 (antigo F5) | ePM10 ≥ 50% | — |
| M6 (antigo F6) | ePM2,5 50–65%; ePM10 70–80% | ePM2,5 ≥ 50%; ePM10 ≥ 60% |
| F7 | ePM1 50–65%; ePM2,5 65–80%; ePM10 > 85% | ePM1 ≥ 50%; ePM2,5 ≥ 65%; ePM10 ≥ 85% |
| F8 | ePM1 65–80%; ePM2,5 > 80%; ePM10 > 90% | ePM1 ≥ 65% |
| F9 | ePM1 > 80% | ePM1 ≥ 80% |

Especifique sempre a classe ISO com o **relatório de ensaio do fabricante**. Não troque F7 por um "ePM1 50%" genérico sem ver a ficha.

**Impacto energético (INI-C, Tabela 7.10, A).** Para o limite de potência de ventiladores, a INI-C credita **125 Pa** de perda de carga a filtros M5–M6 e **225 Pa** a filtros F7–F9. Essa é a ordem de grandeza da perda de carga de projeto (filtro sujo) a reservar na pressão do ventilador.

### 4.4 CO₂ como indicador

| Critério | Valor | Fonte | Conf. |
|---|---|---|---|
| NBR 17037 (QAI em operação, não residencial) | CO₂ ≤ **700 ppm acima do ar externo medido** (substituiu os 1.000 ppm absolutos da RE 09) | ABRAVA, 05/08/2024 | B |
| PM2,5 / PM10 (NBR 17037) | ≤ 25 / ≤ 50 µg/m³ | ABRAVA | B |
| Controle de ventilação por demanda (DCV) | Obrigatório para classe A na INI-C quando o ar exterior nominal passa de **1.400 L/s**, servindo área maior que 50 m² com densidade acima de 25 pessoas por 100 m² (7.1.2.2.9) | INI-C | A |

Uso de projeto (C): sensor de CO₂ no retorno ou na zona, modulando damper de ar exterior ou velocidade do ventilador de DOAS/ERV. O sensor mede ocupação, não outros poluentes. Mantenha sempre a parcela por área (F_a) como vazão mínima.

### 4.5 Tomada de ar exterior e casa de máquinas (NBR 16401-3:2008, A)

| Requisito | Valor | Item |
|---|---|---|
| Distância mínima de entrada de garagem, estacionamento ou drive-in | **5 m** | Tab. 6 |
| Docas de carga e descarga; estacionamento de ônibus | 7,5 m | Tab. 6 |
| Rua de pouco movimento / tráfego pesado | 1,5 m / 7,5 m | Tab. 6 |
| Telhados, lajes, jardins e outras superfícies horizontais | 1,5 m | Tab. 6 |
| Depósito de lixo e caçambas | 5 m | Tab. 6 |
| Fumódromo | 4 m | Tab. 6 |
| **Torres de resfriamento** | **10 m** | Tab. 6 |
| Captação por shaft | Preferencialmente no topo do edifício ou **4 m acima do piso térreo** | 7.1.7 |
| Duto de ar exterior | Exclusivo, limpável, sem pontos de umidade | 7.1.6 |
| Medição de vazão de ar exterior | Ponto previsto em projeto para verificação rápida | 7.1.2 |
| Casa de máquinas | Piso impermeável, ponto de água, dreno, tomada, **500 lux** (não fluorescente); **caimento de 5 mm/m**; ralo sifonado; **0,7 m livres** ao redor dos equipamentos; proibido transformador, no-break ou bateria | 7.2.2 a 7.2.10 |
| Casa de máquinas usada como plenum de retorno | Estanque; porta estanque, exceto retorno por veneziana na porta | 7.2.11 |
| UTA no entreforro | Acesso de 0,7 m; **bandeja externa** sob o equipamento; plenum de mistura com controle de vazão | 7.3 |
| Bandeja de condensado | Inox, galvanizado pintado a epóxi ou plástico; **caimento de 10 mm/m**; **não se aceita galvanizado sem proteção** | 7.4.1.4 |
| **Selo hídrico do dreno** | **SH (mm c.a.) = 1,2 × (0,1 × P_est em Pa)**. Exemplo: 500 Pa → 60 mm. Dreno com **DN ≥ 19 mm**, sem ligação direta ao ralo | 7.4.1.6 |
| Serpentina | Velocidade frontal **≤ 2,7 m/s** (local ≤ 3,2 m/s); no máximo 6 fileiras e 1,2 m de altura; moldura sem galvanizado | 7.4.3 |
| Umidificador | Só a vapor com tubo difusor (proibido bandeja aquecida) | 7.4.4 |
| Dutos | Acessíveis, com **portas de inspeção** para limpeza conforme a NBR 14679 | 7.5.1 |

Fontes da seção 4:
- NBR 16401-3:2008 (texto OCR): https://pdfcoffee.com/nbr-16401-3-pdf-free.html (Tabelas 1 a 6, itens 5 a 7)
- Dossiê A, seções 2.4 e 3
- ABRAVA, comunicado QAI (05/08/2024): https://abrava.com.br/wp-content/uploads/2024/08/Comunicado-de-Alteracoes-na-legislacao-brasileira-sobre-qualidade-do-ar-interno-Confira.pdf
- ABRAVA, revisão da 16401-3: https://abrava.com.br/revisao-da-nbr-16401-3-provoca-debate-sobre-renovacao-e-tratamento-do-ar-revista-abrava-climatizacao/
- Equivalência EN 779 × ISO 16890: https://www.emcelfilters.co.uk/wp-content/uploads/2025/10/EBM068-BS-EN-ISO-16890-Standard-Overview-REV002-FINAL.pdf ; https://conseils.xpair.com/analyse_reglementation/filtration-air-nouvelle-classification-des-filtres.htm
- INI-C (Portaria Inmetro 309/2022), Tabela 7.10 e item 7.1.2.2.9

---
## 5. Exaustão e ventilação

### 5.1 Banheiros sem janela

| Fonte | Exigência | Conf. |
|---|---|---|
| **Código de Obras de SP** (Lei 16.642/2017 e Decreto 57.776/2017) | **Sem número** para exaustão mecânica de banheiro; remete a "normas pertinentes" | A (Dossiê A, 12.1) |
| Código de Obras de SP de 1992 (Lei 11.228, **revogado**) | Duto vertical de ventilação natural com A_d = 0,06·H_d, mínimo 1 m², círculo inscrito de 0,60 m, tomada na base e saída 1 m acima da cobertura. Duto horizontal ≥ 0,25 m² e até 5 m (15 m com ventilação cruzada) | A (histórico) |
| **Florianópolis**, LC 786/2026 | Sem tabela; o responsável técnico dimensiona "conforme normas técnicas vigentes" | A |
| **NBR 16401-3:2008**, Tab. 1 | **Sanitário público: 35 L/s (126 m³/h) por bacia**; vestiário coletivo: 2,5 L/s·m² | A |
| ASHRAE 62.1-2022, Tab. 6-2 | Sanitário privativo: **12,5 L/s contínuo ou 25 L/s intermitente** (45/90 m³/h). Público: 25/35 L/s por bacia ou mictório. Chuveiro: 10/25 L/s | A |
| ASHRAE 62.2 (residencial) | Banheiro: **50 cfm ≈ 24 L/s (85 m³/h) intermitente** ou **20 cfm ≈ 9,4 L/s (34 m³/h) contínuo** | B (via formulário CEC) |
| Prática de mercado | 5–10 renovações/h; ventilador de 80–150 m³/h por banheiro | C |

**O número a usar em residencial.** Não há valor normativo brasileiro para banheiro privativo de apartamento. A referência defensável é a ASHRAE (**25 L/s intermitente ou 12,5 L/s contínuo**; a ASHRAE 62.2 dá 24/9,4 L/s), citada como referência técnica (C). Atenção: **"25/50 L/s"** é o valor da ASHRAE 62.1 para **cozinha** de unidade residencial, não para banheiro (sub-frente de ventilação, **A**).

**Prumada coletiva × exaustor individual** (C, salvo indicação):

| Critério | Exaustão coletiva (ventilador no topo do shaft) | Exaustor individual por unidade |
|---|---|---|
| Arranjo | Ventilador centrífugo ou inline na cobertura, **operação contínua**; boca autorregulável com **damper antirretorno** em cada banheiro | Inline no forro ou exaustor de parede com saída para fachada ou para o shaft |
| Referência normativa | ASHRAE 62.2, via formulário CEC: unidades diferentes **não podem dividir duto de exaustores individuais**; é admitido um ventilador único a jusante de todas as bocas, se contínuo ou com antirretorno em cada boca (**B**) | Idem |
| Vantagens | Manutenção concentrada; menos ruído no apartamento; nenhum furo de fachada | Liga só no uso; sem rateio de energia; falha isolada |
| Riscos | Retorno de odor se o ventilador parar; consumo contínuo; shaft e acesso à cobertura obrigatórios; balanceamento de muitas bocas | Furo de fachada (condomínio pode vetar; distância de janelas); ruído; manutenção dispersa |
| Itens de levantamento | Ventilador (e reserva, se especificado), quadro, dutos do shaft, bocas reguladoras, dampers antirretorno, grelhas, chapéu ou descarga | Exaustor, duto flexível ou rígido, damper, grelha e veneziana de fachada, ponto elétrico (de preferência ligado à iluminação ou temporizado) |

### 5.2 Cozinhas

| Tema | Exigência | Fonte | Conf. |
|---|---|---|---|
| Norma de cozinha profissional | **ABNT NBR 14518** ("Sistemas de ventilação para cozinhas profissionais"); catálogo indica edição 05/2020 | Dossiê A, 1 e 5.2 | A (título) / conteúdo **não lido** |
| SP, cozinha profissional | **IT-38/2025**: vale para cozinha com equipamentos de risco moderado, severo ou combustível sólido, em edificação acima de 750 m² ou de 12 m | Sub-frente ventilação (IT-38, 2.1) | A |
| **SP, prumada coletiva de coifa em residencial** | A cozinha de apartamento só fica fora da IT-38 se **não houver exaustão comum a mais de uma cozinha** (2.2). Havendo prumada coletiva: duto de **aço carbono ≥ 1,37 mm ou inox ≥ 1,09 mm**, soldado ou flangeado; filtros pela NBR 14518; selagem das travessias; **damper corta-fogo entre coifa e duto** | IT-38/2025 | A |
| Sistema fixo de extinção | Só quando a edificação exige chuveiros automáticos; pode ser substituído por sprinkler de coifa | IT-38/2025 | A |
| Vazão de exaustão geral (sem coifa dimensionada) | Cozinha comercial: **3,5 L/s·m²**; copa ou kitchenette: 1,5 L/s·m² (a NBR 16401-3:2008 também dá 1,5 L/s·m² para copa) | ASHRAE 62.1-2022; NBR 16401-3:2008 | A |
| Cozinha de unidade residencial | **25 L/s contínuo ou 50 L/s intermitente** | ASHRAE 62.1-2022 | A |
| Coifa residencial com saída ao exterior | 100 cfm ≈ 170 m³/h intermitente (ASHRAE 62.2) | Formulário CEC | B |
| Depurador (recirculação) | Retém gordura no filtro, mas **não remove calor, umidade nem gases de combustão**; não atende à exaustão | Juízo técnico | C |
| Ambiente com aparelho a gás | Ventilação permanente obrigatória | Decreto 57.776/2017, item 3.M (SP) | A |
| Parâmetros clássicos de cozinha profissional | Velocidade no duto de gordura ≥ 2,5 m/s; afastamento de combustíveis de 457 mm; filtro de chicanas, não de malha; ar de reposição de 80–90% da exaustão | NFPA 96 e IMC, citados de memória; **não confirmados na NBR 14518** | C |

### 5.3 Garagens

O detalhamento legal está no Dossiê A, seção 11, e na sub-frente de ventilação (`B-work/RELATORIO-dl-vent.md`). Resumo para dimensionamento:

| Regime | Critério | Conf. |
|---|---|---|
| **SP** — IT-15/2025, Parte 9, item 18.2 (subsolo exclusivo de estacionamento) | Natural: abertura ≥ **0,006 m² por m³** de volume (60 cm²/m³), em extremidades opostas; portões vazados contam. **Mecânica alternativa: 5 trocas/h, contínua**, sem exigência de detector. Se o Decreto exigir controle de fumaça no subsolo: extração mecânica de **10 trocas/h** por detecção, ou natural de 1/40 da área de piso (18.3) | A |
| **SC** — IN 10/CBMSC, art. 24 (inclui Florianópolis, São José e Palhoça na falta de regra municipal) | Natural: aberturas ≥ 7% da área de piso em lados opostos. Mecânica: **sensor de CO aciona a 40 ppm**; abaixo disso, liga a cada 3 h por 15 min, das 7h às 20h. **Residencial: 300 m³/h por vaga**, contando todas as vagas. **Comercial: 8.000 m³/h por veículo em operação**, adotando 5% das vagas de cada pavimento | A |
| ASHRAE 62.1-2022 (referência) | **3,7 L/s·m² (13,3 m³/h·m²)**; dispensa se 2 ou mais lados tiverem ≥ 50% de abertura. Equivale a cerca de 4,9 trocas/h com pé-direito de 2,7 m | A |
| NR-15, Anexo 11 (ocupacional, não critério de projeto) | CO: **39 ppm** (43 mg/m³), jornada de até 48 h/semana; teto de 58,5 ppm | A |
| Prática de controle | Estágios de CO em 25, 35 e 50 ppm, alarme perto de 100 ppm; jet fans dimensionados por CFD (empuxo de 50–100 N) | C |

Os três critérios dão ordens de grandeza próximas em garagem residencial: cerca de 30–34 mil m³/h para 100 vagas (Dossiê A, 11). **Em SC, garagem comercial é calculada por pavimento**: 100 vagas por pavimento → 5 veículos × 8.000 = 40.000 m³/h **por pavimento**.

**Ventiladores de garagem** (C): exaustão com dutos e grelhas a 300–600 Pa; jet fans com ventiladores principais a 100–300 Pa. Se a mesma rede fizer controle de fumaça (exigência do Decreto e da IT-15, Parte 9), o ventilador e o cabo precisam de classificação de temperatura e alimentação de emergência (Dossiê A).

### 5.4 Seleção de ventiladores

| Tipo | Uso típico | Eficiência total típica | Observação | Conf. |
|---|---|---|---|---|
| Centrífugo de pás para trás ou airfoil | UTA, pressurização, exaustão com dutos longos | 75–85% | Curva de potência "limit load": não sobrecarrega o motor com vazão alta | C |
| Centrífugo de pás para frente (sirocco) | Fan-coil, evaporadora dutada, exaustor pequeno | 55–70% | Potência cresce com a vazão: sobrecarrega o motor se a rede tiver menos perda que o previsto | C |
| Radial | Gordura, particulado | 55–65% | Robusto, ruidoso | C |
| Axial tubo-axial / vane-axial | Garagem, torre, exaustão geral | 60–70% / 70–85% | Pressão menor; ruído de alta frequência | C |
| Inline / mixed-flow | Exaustão de banheiro e shaft | 65–80% | Compacto; boa pressão | C |
| Jet fan (indução) | Garagem sem dutos | Avaliado por empuxo (N) | Projeto por CFD | C |

Regras de seleção:
- **NBR 16401-1:2008**, 8.6.1: operar no ponto de máxima eficiência ou pouco à direita dele, fora da faixa instável (**A**).
- 8.6.2: considerar o **efeito do sistema**. Conexões de entrada e saída malfeitas reduzem o desempenho de campo em relação ao de catálogo (**A**).
- 8.6.3: em vazão variável, variar a rotação (ou usar registro radial na aspiração), **não fazer by-pass**. Ventiladores até 3,75 kW podem "correr na curva" (**A**).
- A **IT-13/2025** exige considerar o efeito do sistema pela **AMCA 201** na pressurização (**A**, via sub-frente).
- **Leis dos ventiladores:** Q ∝ n; Δp ∝ n²·ρ; P ∝ n³·ρ. O ponto de operação está na interseção da curva do ventilador com a do sistema (Δp ∝ Q²) (**B**).
- **Efeito do sistema** (C): prever cerca de 2,5 diâmetros de duto reto na descarga. Curva ou damper colados na boca podem custar 10–30% da vazão.
- **INI-C, 7.1.2.2.8** (classe A): para sistemas com mais de 3,7 kW de ventiladores, a potência de placa deve ficar **≤ 0,0017·V_s kW** em volume constante, ou ≤ 0,0024·V_s em VAV, com V_s em L/s. Por exemplo, 10.000 L/s (36.000 m³/h) em volume constante → **17 kW** no máximo (**A**).

---

## 6. Pressurização de escada

### 6.1 Princípio e método de cálculo

O objetivo é manter a escada com pressão positiva em relação ao pavimento sinistrado, de modo que a fumaça não entre. Isso exige duas condições:
1. **Diferencial com portas fechadas**, sem ultrapassar a força de abertura da porta.
2. **Velocidade de ar através da porta aberta**, para "varrer" a fumaça.

Método da IT-13/2025 (SP), igual em essência ao da NBR 14880 (**A**, sub-frente de ventilação):
- **Vazão por fresta ou abertura:** **Q = 0,827·A·ΔP^(1/N)**, com Q em m³/s, A em m² e ΔP em Pa. N = 2 para frestas de porta corta-fogo e 1,6 para janelas. Aberturas em série: 1/A² = Σ1/A_i².
- **Áreas de fresta (Tabela 2 da IT-13):**
  - PCF simples de 2,10 × 0,89 m: aberta **1,64 m²**; fechada **0,03 m²** (acesso) ou **0,04 m²** (saída);
  - PCF dupla: 3,28 / 0,045 / 0,06 m².
- **Q_T** = maior entre Q_FT (frestas com portas fechadas a 50 Pa) e Q_AT (portas abertas a 1,0 m/s).
- **Q_TS = Q_T × 1,4** com duto metálico, ou × 1,5 com duto de alvenaria ou misto.

### 6.2 Parâmetros de projeto

Síntese; a tabela completa SP × SC está no Dossiê A, 10.2–10.3, e em `RELATORIO-dl-vent.md`.

| Parâmetro | SP (IT-13/2025) | SC (IN 9/2024 + NBR 14880) | Conf. |
|---|---|---|---|
| ΔP de emergência, portas fechadas | **50 Pa**; máximo 60 Pa | Escada 50 Pa; **antecâmara 45 Pa**; máximo 60 Pa; força na maçaneta ≤ **100 N** | A |
| Dois estágios | 15 Pa contínuo / 50 Pa em emergência (recomendado) | 15 / 50 Pa | A |
| Velocidade na porta aberta | **≥ 1,0 m/s** | ≥ 1,0 m/s nas portas das antecâmaras | A |
| Portas abertas no cálculo | Residencial ≤ 80 m: **1**; > 80 m: **2**; demais ocupações em geral: 2 | 2 da escada + 2 da antecâmara (pavimento do incêndio e o de baixo), térreo, elevador de emergência e smoke vents | A |
| Velocidade no duto | Captação ≤ 8 m/s; distribuição ≤ 10 m/s (alvenaria ou drywall) e **≤ 15 m/s (chapa)** | Captação ≤ 8 m/s; distribuição **≤ 10 m/s** em qualquer material; proporção máxima de 1:4 | A |
| Grelhas | No máximo a cada 2 pavimentos; obrigatórias no térreo e no topo | Idem | A |
| Ventilador | Duplicado, salvo residencial ≤ 80 m, escritório ≤ 60 m e escola ≤ 30 m | **Sempre principal + reserva**, com sensor de fluxo e inversor em "fire mode" | A |
| Alívio de sobrepressão | Registro de sobrepressão, damper motorizado por sensor de ΔP, ou inversor com controlador | Dampers de alívio; 2 em faces distintas se expostos ao vento | A |
| **Damper corta-fogo na rede de pressurização** | **Proibido** | Sem regra específica | A |
| Tomada de ar | No pavimento de descarga ou adjacente; 2,5 m das aberturas laterais (5 m se abaixo do piso de descarga); 2 m abaixo de outras aberturas; separada da extração de fumaça | Até 1 pavimento acima do térreo; 5 m na horizontal; 2 m na vertical; detector de fumaça no duto | A |
| Energia | Gerador com autonomia de 4 h, dispensado no residencial ≤ 80 m | **Gerador sempre**; autonomia de 3 h | A |
| Acionamento | Detecção de fumaça no hall e nos corredores (não dentro do espaço pressurizado); acionador manual; **parada só manual**; **o mesmo comando desliga o HVAC** (4.2.4) | Detector no corredor **e dentro de cada unidade, junto à porta**; central analógica endereçável | A |
| Casa de máquinas | 2 h de resistência ao fogo; porta P-90 | 180 min; porta hermética; 2 detectores que desligam o sistema | A |
| Escape de ar no pavimento | ≥ 15% da vazão de uma PCF aberta, em 2 faces | "Gradiente de pressão": smoke vents (≥ 0,33 m²) ou dutos de exaustão e introdução (≥ 0,84 m²) com extrator reserva | A |
| Teste de aceitação | ΔP com portas fechadas + média de 12 pontos na porta aberta (AMCA 203); laudo e ART | Item 7 da NBR 14880 e item 8 da NBR 17240 | A |

### 6.3 Ordem de grandeza de vazão

| Caso | Vazão | Conf. |
|---|---|---|
| Uma PCF fechada (0,03 m² a 50 Pa) | 0,175 m³/s = **632 m³/h**; com fator 1,4 → cerca de **885 m³/h por pavimento** (1,5 → 950) | C (cálculo) |
| Uma PCF de saída fechada (0,04 m²) | 842 m³/h; com fator 1,4 → cerca de 1.180 m³/h | C |
| Uma PCF aberta a 1,0 m/s (1,64 m²) | **5.904 m³/h** | A (área da IT) / C |
| Exemplo do Anexo F da IT-13 (escritório, 17–18 PCF, 2 portas abertas) | 5,26 m³/s ≈ **18.900 m³/h** (≈ 1.050 m³/h por pavimento) | A |
| Caso real (residencial, 23 pavimentos, SP) | 22.104 m³/h ≈ 960 m³/h por pavimento; **600 Pa** de pressão estática; centrífugo de dupla aspiração "limit load", motor de 12,5 cv | B (TCC Fatec 2026) |
| Quem governa | Residencial com 1 porta aberta: a partir de cerca de 11 pavimentos manda Q_FT (frestas); com 2 portas abertas, a partir de cerca de 22 pavimentos | C |

**Regra de bolso de pré-estudo** (C): **900–1.100 m³/h por pavimento**, com mínimo de cerca de 6.000–12.000 m³/h, conforme o número de portas abertas. Pressão do ventilador de 400–800 Pa. **Em SC, não há atalho:** antecâmara, portas de dois pavimentos, elevador de emergência e smoke vents mudam muito a vazão.

**Erro clássico de obra** (sub-frente de ventilação, **A** no requisito): folga de porta maior que 0,03 m² reprova o teste de comissionamento, porque a vazão necessária cresce e o diferencial não se sustenta. A especificação da PCF (folga, soleira, mola) é parte do sistema de pressurização.

Fontes das seções 5 e 6:
- Sub-frente de ventilação: `B-work/RELATORIO-dl-vent.md`. IT-13/2025: https://guiasegci.com.br/wp-content/uploads/2025/03/IT-13-25-Pressurizacao-de-escada-de-seguranca.pdf. IT-15/2025, Parte 9: https://bombeiros.rs.gov.br/upload/arquivos/202503/25171802-it-15-25-parte-9-situacoes-especificas-em-subsolos-e-edificacoes-sem-janelas.pdf. IT-38/2025: https://guiasegci.com.br/wp-content/uploads/2025/03/IT-38-25-Seguranca-contra-incendio-em-cozinha-profissional.pdf
- IN 9/CBMSC: https://documentoscbmsc.cbm.sc.gov.br/uploads/95f9038e8f2451e50a6693d998ada729.pdf
- IN 10/CBMSC: https://documentoscbmsc.cbm.sc.gov.br/uploads/97cb41f97c62a9963e68adc3b324857c.pdf
- ASHRAE 62.1-2022, Addendum x: https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/62_1_2022_x_20221108.pdf
- ASHRAE 62.2 via CEC: https://images1.energycodeace.com/download/39585/file_path/fieldList/2019-NRCV-MCH-32-LocalMechanicalExhaust.pdf
- NR-15, Anexo 11: https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-15-anexo-11.pdf
- TCC Fatec Itaquera (2026): https://ric.cps.sp.gov.br/bitstream/123456789/47334/1/revac_2026_1_Erick_Silva_Sistema_de_ventila%c3%a7%c3%a3o_pressuriza%c3%a7%c3%a3o.pdf
- Código de Obras de SP de 1992: https://www.saopaulo.sp.leg.br/iah/fulltext/leis/L11228.pdf
- NBR 16401-1:2008, 8.6, e NBR 16401-3:2008, Tab. 1: links da seção 1
- INI-C, 7.1.2.2.8 e Tab. 7.9

---
## 7. Água gelada

### 7.1 Vazão, ΔT e condições de referência

| Grandeza | Valor | Fonte | Conf. |
|---|---|---|---|
| Condição AHRI 551/591 (referência de catálogo) | Evaporador **12,0 → 7,0 °C**; condensador **30,0 → 35,0 °C** | INI-C, nota 3 da Tab. 7.6 | A |
| Escolha do ΔT | "Adotar o maior diferencial condizente com seleção econômica de cada trocador, não um diferencial arbitrário uniforme" | NBR 16401-1:2008, 12.1.2 | A |
| Temperatura de água gelada | Selecionar para otimizar desempenho e custo; valores-padrão "não devem ser adotados sem análise" | NBR 16401-1:2008, 8.1.2 | A |
| **Vazão por TR, água gelada** (Q = P / (ρ·c_p·ΔT)) | ΔT 5,0 K: **0,168 L/s (0,605 m³/h) por TR** · ΔT 5,56 K (10 °F): 0,151 L/s (0,544 m³/h) = 2,4 gpm · ΔT 6,67 K: 0,126 L/s (0,453 m³/h) · ΔT 8 K: 0,105 L/s (0,378 m³/h) | Cálculo | C |
| **Vazão por TR, água de condensação** (rejeição de cerca de 1,15–1,25 × a carga; ΔT 5 K) | **0,19–0,21 L/s (0,70–0,76 m³/h) por TR** ≈ 3 gpm/TR | Cálculo | C |
| Evaporação na torre | Cerca de **6–6,5 L/h por TR** (calor rejeitado ÷ calor latente, cerca de 2.420 kJ/kg); purga = evaporação ÷ (ciclos de concentração − 1); mais arraste | Cálculo | C |
| Reposição total da torre | Evaporação + purga + arraste ≈ **8–9 L/h por TR** com 4 ciclos (≈ 1,1–1,2% da vazão circulante) | Cálculo | C |
| Seleção da torre | **TBU de 0,4%** (SP 23,2 °C; Florianópolis 26,5–26,6 °C) | NBR 16401-1:2008, 8.2.1 | A |

### 7.2 Tubulação

| Item | Valor | Fonte | Conf. |
|---|---|---|---|
| Velocidades econômicas | Recalque de bombas: **2,4–3,6 m/s**; sucção: **1,2–2,1 m/s**; geral: **1,5–3,5 m/s** | NBR 16401-1:2008, Tab. 3 | A |
| Velocidade máxima contra erosão | 1.500 h/ano: 4,6 m/s · 2.000: 4,4 · 3.000: 4,0 · 4.000: 3,7 · 6.000: 3,0 m/s | NBR 16401-1:2008, Tab. 4 | A |
| Critério de dimensionamento usual | **≤ 1,2 m/s até DN 50; ≤ 400 Pa/m acima de DN 50**; meta de energia de bombeamento ≈ 0,04 kW por kW térmico transportado | NBR 16401-1:2008, 12.2.3 | A |
| Referência histórica (circuito fechado, tubo DIN 2440) | 3/4": 1,5 m³/h, 1,2 m/s · 1": 3 m³/h, 1,5 m/s · 2": 17 m³/h, 2,2 m/s · 4": 90 m³/h, 3,1 m/s · 6": 215 m³/h, 3,2 m/s (perda ≤ 10% do comprimento equivalente) | NBR 6401:1980, Tab. 15 (cancelada) | A (histórico) |
| Materiais | Aço carbono preto ou galvanizado (usual); cobre, PVC e outros se atenderem pressão e temperatura de projeto; o projeto define a classe de pressão | NBR 16401-1:2008, 12.3 | A |
| Circuito aberto | Não deixar água parada por mais de 7 dias consecutivos (risco microbiológico) | 12.1.1 | A |
| Dilatação e expansão | Juntas de expansão ou flexibilidade com ancoragem (12.4.5). **Um único tanque de expansão por sistema fechado**, perto da sucção da bomba (12.4.6) | NBR 16401-1:2008 | A |
| Conexões a equipamentos | Conexões flexíveis; meios de isolar equipamentos; pontos de medição e balanceamento | 12.4.1 a 12.4.4 | A |
| Tratamento de água | Especificado por especialista conforme a água local | 12.4.8 | A |
| Isolamento | Água gelada e quente sempre isoladas. Isolante de células abertas exige barreira de vapor; dispensada com µ ≥ 2.500 (UNE 92106). Acessórios com o mesmo isolamento; abraçadeiras não podem esmagar o isolante; água de condensação só se houver recuperação de calor | 12.6 | A |
| Espessura mínima para classe A na INI-C (λ = 0,032–0,040 W/m·K) | Fluido entre 4 e 16 °C: **15 mm** para DN < 40; **25 mm** para DN de 40 a 200 e acima. Fluido abaixo de 4 °C: 15 / 25 / 25 / 25 / **40 mm** (DN < 25 … ≥ 200) | INI-C, Tab. 7.12 (da ASHRAE 90.1-2016) | A |

### 7.3 Arranjos de bombeamento

| Arranjo | Como funciona | Quando usar | Conf. |
|---|---|---|---|
| Primário constante com válvulas de 3 vias | Vazão fixa; a válvula de 3 vias desvia a água | Admitido em sistemas pequenos, com trocadores próximos da central e bombeamento até **3,75 kW** (NBR 16401-1:2008, 12.1.3) | A |
| Primário constante + secundário variável | Primário dedicado por chiller; secundário com inversor e válvulas de 2 vias; desacoplamento por by-pass (common pipe) | Sistemas médios e grandes; vários chillers | C (descrição) |
| Primário variável (VPF) | Uma família de bombas com inversor atende chiller e carga; by-pass de vazão mínima do chiller | Chillers que aceitam variação de vazão; menor custo de bombas | C |
| Exigência de vazão variável | NBR: recomenda vazão variável com válvulas de 2 vias (12.1.3). INI-C classe A, para bombeamento acima de 7,5 kW: reduzir a vazão a **≤ 50% da de projeto**; bomba acima de 3,7 kW com no máximo **30% da potência a 50% da vazão**; sensor de ΔP no trocador mais distante (7.1.2.2.12.1). Com vários chillers, a vazão cai quando um chiller para (7.1.2.2.12.2). Reset da temperatura de água acima de 88 kW (7.1.2.2.12.3) | — | A |
| Bombas | Selecionar no ponto de máxima eficiência; motor dimensionado para uma bomba sozinha em associação; NPSH disponível 20% acima do requerido (NBR 16401-1:2008, 8.7) | — | A |
| Torre | Controle de capacidade por escalonamento ou rotação dos ventiladores (8.2.2); só torres necessárias em operação (8.2.4). INI-C classe A: ventilador de 5,6 kW ou mais capaz de operar a dois terços da rotação ou menos (7.1.2.2.13) | — | A |

**Termoacumulação.** A NBR 16401-1:2008 a lista como medida de conservação, "que reduz a demanda elétrica e o custo da energia elétrica" (7.3 f, **A**). A viabilidade depende da tarifa horo-sazonal (ponta × fora de ponta) e do espaço para tanques de água gelada ou gelo (**C**).

---

## 8. Controle e automação

| Tema | Requisito ou prática | Fonte | Conf. |
|---|---|---|---|
| Tensão de comando | Circuitos de comando e sinalização em 24, 48, 110 ou 220 VCA, ou 24 VCC | NBR 16401-1:2008, 14.2 | A |
| Medição de energia | Quadro geral do sistema com ponto para medição na entrada; **quadro independente por sistema**; splits e fan-coils alimentados pelo quadro do sistema, não por circuitos de iluminação | 14.3 a 14.6 | A |
| Automação | CLP admitido; integração com BMS por **protocolo aberto, preferencialmente BACnet ou Modbus** | 15.1 e 15.2 | A |
| Lógica no projeto | Descritivo funcional da lógica de controle, com componentes, localização, parâmetros e interface com o BMS; descritivo dos quadros com intertravamentos de operação, proteção, manobra, medição e sinalização | 4.4 | A |
| VRF — controle central (exemplo LG) | AC Manager 5, ACP 5, AC Smart 5, PDI (rateio de energia), módulo ACSIO, gateway Modbus RTU (RS-485, 9.600 bps), **BACnet IP / Modbus TCP** para BMS de terceiros; contato seco | Catálogo LG 2023 | A |
| Chillers | Modbus, BACnet e TCP/IP nativos (LG) | Catálogo LG 2023 | A |
| Termostato por zona | Classe A na INI-C exige controle individual por zona (7.1.2.2.2) e **deadband ≥ 3 °C** entre aquecimento e resfriamento (7.1.2.2.3) | INI-C | A |
| Desligamento automático | Pelo menos um destes: programação para 7 tipos de dia com retenção de 10 h; sensor de ocupação (30 min); temporizador de 2 h; **integração com sistema de segurança e alarmes** (7.1.2.2.6) | INI-C | A |
| Agrupamento de zonas | Grupos de no máximo **2.300 m²** e um pavimento, com fechamento automático de suprimento, ar exterior e exaustão (7.1.2.2.7) | INI-C | A |
| VAV | Ventilador de mais de 7,5 kW com variação de rotação por pressão estática; sensor onde o setpoint fique abaixo de 1/3 da pressão total (7.1.2.2.10 e 7.1.2.2.11) | INI-C | A |
| **Intertravamento com SDAI (incêndio)** | Equipamentos que movimentam ar contra as rotas de fuga **devem ser desligados**; os da estratégia de proteção ficam ligados com energia de segurança (NBR 16401-1:2008, 7.6.4). Em SP, **ventilação e ar-condicionado desligam imediatamente, com o mesmo comando que aciona a pressurização** (IT-13/2025, 4.2.4). Acionadores de dampers compatíveis com a estratégia de combate (NBR, 10.7.3) | NBR; IT-13 | A |
| Compatibilização com o projeto de incêndio | Cabe ao projetista de HVAC, conforme requisitos do responsável pelos sistemas de segurança (7.6.7); exigir plantas com compartimentação e rotas de fuga (7.6.2) | NBR 16401-1:2008 | A |

**Pontos típicos de integração com o SDAI** (C, para levantamento):
- contato de alarme da central de incêndio para os quadros de UTA, self e VRF (entrada de parada de emergência no controle central);
- módulos de comando e supervisão para cada damper corta-fogo ou corta-fumaça motorizado;
- comando da pressurização e da extração de fumaça;
- detectores em duto de retorno quando especificados;
- sinalização de estado para a central.

---

## 9. Eficiência e operação

| Equipamento | Indicador | Mínimo para classe A (INI-C, Portaria 309/2022) | Faixa típica de mercado | Conf. |
|---|---|---|---|---|
| Split < 19 kW (inverter e convencional) | IDRS | **5,50 até 31/12/2027 → 7,00 a partir de 01/01/2028** | Mediana de mercado de 5,7–6,0; máximo de 9,71 (ver abaixo) | A (INI-C; tabela Inmetro de 2025) |
| Split, self a ar, splitão, rooftop ≥ 19 kW | ICOP (AHRI 340/360) | 3,78 (19–40 kW) · 3,75 (40–70) · 3,40 (70–223) · 3,28 (≥ 223), sem aquecimento ou com resistência | — | A |
| Self ou split a água | ICOP | 3,60 (< 19 kW) · 4,07 (19–70) · 3,99 (70–223) · 3,96 (≥ 223) | — | A |
| VRF a ar, bomba de calor | ICOP (AHRI 1230) | 4,28 (19–40 kW) · 4,07 (40–70) · **3,72 (≥ 70)**; com recuperação de calor: 4,22 / 4,01 / 3,66; SCOP 3,81 se < 19 kW | LG Multi V 5: EER nominal de 3,6–4,7 e COP de 3,7–5,2 | A |
| VRF a água | ICOP | 4,69 (< 40 kW) · 4,10 (40–70) · 3,52 (≥ 70) | — | A |
| Chiller a ar | COP / IPLV (AHRI 551/591) | Alternativa 1: COP ≥ **2,985 (≈ 1,18 kW/TR)** e IPLV ≥ 4,048 (< 528 kW) ou 4,137 (≥ 528 kW) | — | A |
| Chiller a água, parafuso ou scroll | COP / IPLV | 4,694 (< 264 kW) a 6,286 (≥ 2.110 kW), ou 0,75–0,56 kW/TR | — | A |
| Chiller a água, centrífugo | COP / IPLV | **5,771 (< 1.055 kW) e 6,286 (≥ 1.055 kW)**, ou 0,61 / 0,56 kW/TR; IPLV 6,401–7,041 (0,55–0,50 kW/TR) | Mancal magnético com IPLV alto (LG) | A |
| Ventiladores (sistema > 3,7 kW) | kW de placa por vazão | ≤ 0,0017·V_s (volume constante) ou 0,0024·V_s (VAV), com V_s em L/s | — | A |
| Motores | — | Alta eficiência recomendada a partir de 7,5 kW e em operação 24 h (NBR 16401-1:2008, 8.8.1) | — | A |

**IDRS de split: classes e mercado** (sub-frente elétrica):

| Classe | Fase 1, Portaria 269/2021 (revogada), Tab. A.3 (B) | Fase 2, Tab. A.4 (A, cabeçalho da tabela Inmetro) |
|---|---|---|
| A | ≥ 5,50 | **≥ 7,00** |
| B | ≥ 5,00 | ≥ 6,00 |
| C | ≥ 4,50 | ≥ 5,30 |
| D | ≥ 4,00 | ≥ 4,60 |
| E | ≥ 3,50 | ≥ 3,90 |
| F | ≥ 3,14 | ≥ 3,50 |

- **Mercado** (hi-wall inverter, tabela Inmetro de 2025, medianas calculadas; **A**): IDRS mediano de **5,7 a 6,0** (9.000 a 30.000 BTU/h). Máximos: **9,71** (12.000) e 9,25–9,32 (9.000 e 30.000). Um split mediano é "A" pela fase 1 e **"B" pela fase 2**.
- **Selo Procel Ouro:** IDRS ≥ 8,2. Exemplo: Daikin EcoSwing Smart Gold R-32 com 7,6–8,3 (blog Daikin, **B**).
- **Prazos da fase 2:**
  - texto da 269 (**B**): fabricação até 31/12/2025; venda pelo fabricante até 30/06/2026; varejo até 30/06/2027;
  - **Portaria Inmetro 550, de 10/09/2026**, confirmada no DOU pela Missão A (DOU de 11/09/2026, ed. 172, seção 1, p. 48; em vigor na publicação; **A**):
    - **revoga** a 269/2021 e as portarias 179/2022, 230/2022 e 672/2025 (art. 16);
    - escopo: split, janela e monobloco até 17,58 kW; **ficam fora portáteis, dutados e multi-split**, e portanto também o VRF (art. 3º);
    - prazos: fabricação e importação pela Tabela A.3 desde 31/12/2025; venda por fabricantes e importadores a partir de **31/12/2026**; varejo a partir de **31/12/2027** (arts. 12 e 13);
    - índices mínimos de venda (MEPS): os da Resolução CGIEE/MME nº 1/2022 (art. 9º; não lida);
    - segurança: ensaios pela IEC 60335-1:2016 e pela **IEC 60335-2-40:2018 (ed. 6)**, o que interessa para a área mínima de ambiente com R-32;
    - os valores da Tabela A.3 estão em imagem no DOU e não foram lidos.
  - Fonte: https://www.in.gov.br/web/dou/-/portaria-n-550-de-10-de-setembro-de-2026-731351485 (detalhes no Dossiê A, 7.1).
- Na INI-C, a classe A do sistema muda de IDRS 5,50 para 7,00 em **01/01/2028** (Tab. 7.1, **A**).
- **Especificação:** escreva "IDRS ≥ 7,0" (ou ≥ 8,2 para Procel Ouro), não "classe A".

**Referências ASHRAE 90.1 e faixas de mercado.**
- Por conversão, os mínimos da INI-C para chiller e VRF coincidem com os da ASHRAE 90.1 de 2016 e 2019. Exemplos: centrífugo 0,610/0,550 e 0,560/0,500 kW/TR (Path A); VRF com IEER de 15,5 / 14,9 / 13,9. Numeração da edição 2022 não verificada (**B/C**).
- Faixas de mercado sem fonte primária (**C**):
  - VRF de topo: IEER de 20 a 30;
  - centrífugo com VSD: cerca de 0,55 kW/TR em plena carga e 0,30–0,40 kW/TR em IPLV;
  - chiller a ar parafuso com VSD: 1,0–1,1 kW/TR em plena carga e 0,65–0,80 em IPLV;
  - rooftop: IEER de 12 a 18.

**Refrigerante** (detalhe no Dossiê A, seção 8):
- **Kigali:** Decreto 11.666/2023. Grupo 1 do Artigo 5: congelamento em 2024–2028, depois 90% (2029), 70% (2035), 50% (2040) e 20% (2045) da linha de base (**A**).
- **GWP:** HFC-32 = 675 (Anexo F, **A**); R-410A ≈ 2.088 e R-454B ≈ 465 (cálculo, **B**).
- **Registros Inmetro de 2025:** R-32 domina o hi-wall inverter (860 R-32 × 198 R-410A) e **não há R-454B** (**A**).
- **VRF com A2L** (R-32 ou R-454B): limite de carga por área e altura do ambiente, com detector e válvulas de bloqueio acima do limite (ISO 5149 e IEC 60335-2-40; valores no Dossiê A, seção 4).

**Inverter × convencional.**
- A métrica IDRS é sazonal e premia o inverter, porque mede em carga parcial (ISO 16358-1).
- Fabricantes divulgam economia de 30–60% do inverter sobre o on/off: **[SEM FONTE]** independente nesta pesquisa.
- Fisicamente, o ganho vem de operar a maior parte das horas em carga parcial, com menor relação de compressão. O inverter também mantém a desumidificação melhor que o on/off superdimensionado (C).

**Operação e PMOC** (A, via NBR 16401-3:2008, seção 8, e Dossiê A, 3):
- Manutenção conforme NBR 13971 e NBR 14679 e conforme o PMOC da Portaria 3.523.
- O projetista ou o instalador fornece as referências de cada equipamento (temperaturas, pressões, tensão, corrente) e a **vazão de ar exterior de cada condicionador** (8.4).
- A NBR 16401-1:2008, 16.2.3, recomenda tolerância de **±10% para terminais e ramais e ±5% para dutos principais** no TAB, conforme SMACNA ou ASHRAE 111 (16.1.2).

Fontes das seções 7 a 9:
- NBR 16401-1:2008 (texto OCR, seções 7, 8, 12, 14, 15 e 16): https://pdfcoffee.com/nbr-16401-1-pdf-free.html
- NBR 16401-3:2008, seção 8: https://pdfcoffee.com/nbr-16401-3-pdf-free.html
- NBR 6401:1980, Tab. 15: https://www.portaldoeletrodomestico.com.br/downloads/normas/NBR+06401.pdf
- INI-C, Portaria Inmetro 309/2022, Tabelas 7.1 a 7.13 e itens 7.1.2.2.x (`B-work/dl-elet/inic/inic.txt`)
- Catálogo comercial LG Brasil 2023 (controles, chillers, VRF)
- IT-13/2025 (SP), 4.2.4, via Dossiê A, 10.2
- Dossiê A, seção 7.1 (tabela PBE e IDRS)
- Tabela Inmetro de condicionadores de ar 2025: https://www.gov.br/inmetro/pt-br/assuntos/regulamentacao/avaliacao-da-conformidade/programa-brasileiro-de-etiquetagem/tabelas-de-eficiencia-energetica/condicionadores-de-ar/condicionadores-de-ar-2025.pdf/@@download/file
- Portaria Inmetro 269/2021 (texto): https://www.normasbrasil.com.br/norma/portaria-269-2021_485949.html
- Portaria 672/2025: https://www.legisweb.com.br/legislacao/?id=485875
- Portaria Inmetro 550/2026 (DOU): https://www.in.gov.br/web/dou/-/portaria-n-550-de-10-de-setembro-de-2026-731351485
- INI-C, versão retificada: https://pbeedifica.com.br/sites/default/files/INI/INIC/Port_309_2022_Edificacoes_Retificada%2003_INIC_0.pdf
- Decreto 11.666/2023 (Kigali): https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/D11666.htm
- Daikin, IDRS e Procel: https://www.daikin.com.br/blog/2025/07/21/idrs-o-que-e-para-que-serve/

---
## 10. Interfaces com as demais disciplinas

### 10.1 Elétrica

**(a) O que o HVAC tem de passar à elétrica**

| Dado | Por quê | Fonte | Conf. |
|---|---|---|---|
| Tensão e fases por equipamento | Split até cerca de 30.000 BTU/h é em geral 220 V monofásico. Mini-VRF de 4–6 HP: 220 V 1Ø. VRF de 8 HP ou mais: 220 V ou 380 V trifásico | Manuais; LG 2023 | A |
| **Corrente máxima** (não a nominal) | Dimensiona cabo e disjuntor. Exemplo, Springer Midea AirVolution (220 V 1Ø), corrente máxima resfriamento / aquecimento: **9.000 BTU/h: 4,90 / 6,34 A** · **12.000: 6,40 / 8,59 A** · **18.000: 9,00 / 9,45 A** · **23.000: 11,80 / 10,55 A**. O manual remete cabo e disjuntor à NBR 5410 e pede cabo para 1,25 × a corrente de plena carga | Manual IOM Midea AirVolution (`B-work/dl-elet/fab/midea-airvolution-iom.txt`) | A |
| Circuito exclusivo | **NBR 5410, 9.5.3.1:** equipamento com corrente nominal acima de 10 A exige circuito independente. Os fabricantes exigem circuito e disjuntor dedicados mesmo abaixo disso (LG: "instale sempre um circuito dedicado e um disjuntor") | Dossiê A, 6.4; manual LG cassete 1 via | B / A |
| Disjuntor e cabo do fabricante (exemplo) | **Daikin Advance FTK-P5VL** (R-410A, 220 V): disjuntor de **15 A** para 9.000 e 12.000 BTU/h e de **20 A** para 18.000 e 24.000. Cabo de alimentação de 3 vias com **≥ 2,0 mm²**, ligado na unidade externa. Interligação de **4 vias × ≥ 1,5 mm²**. DR compatível com harmônicos; seccionamento com abertura de contato ≥ 3 mm | Manual Daikin, p. 46, 54 e 78 (via sub-frente elétrica) | A |
| VRF trifásico (exemplo) | **LG Multi V 5:** cabo de alimentação e DR de 4 polos (100 mA, 0,1 s) por número de módulos:<br>• 1 módulo: 2,5–16 mm², DR de 20–60 A;<br>• 2 módulos: 16–50 mm², 75–150 A;<br>• 3 módulos: 50–95 mm², 150–200 A;<br>• 4 módulos: 95–120 mm², 200–250 A.<br>Comunicação: cabo blindado de 1,0–1,5 mm². Subir uma seção por queda de tensão (máximo 10%). Não seccionar evaporadoras individualmente | Manual MFL67221442, p. 23–24 | A |
| Potência real de mercado (inverter hi-wall) | Medianas da tabela Inmetro de 2025, a 35 °C e plena carga: **9.000 BTU/h: 800 W · 12.000: 1.128 W · 18.000: 1.626 W · 24.000: 2.214 W · 30.000: 2.590 W**. Máximos: 1.090 / 1.600 / 2.165 / 2.818 / 3.664 W | Tabela PBE Inmetro de 2025, estatística da sub-frente elétrica | A |
| Quem recebe a alimentação | Na Daikin Advance e na Midea AirVolution, a **condensadora**, que alimenta a evaporadora pelo cabo de interligação ("não ligue o cabo de alimentação à unidade interior"). Conferir por modelo | Manuais Daikin e Midea | A (para esses modelos) |
| **Tensão: SP × SC** | **Enel SP (127/220 V):** 220 V é entre **duas fases**, com disjuntor e DR **bipolares**; balancear fases no quadro. **CELESC (220/380 V):** 220 V é **fase-neutro** | Sub-frente elétrica | B |
| Quadro do sistema | Quadro dedicado com ponto de medição; um quadro por sistema; splits e fan-coils alimentados pelo quadro de HVAC, não por circuitos de iluminação | NBR 16401-1:2008, 14.3 a 14.6 | A |
| Cargas de emergência | Pressurização e extração de fumaça com fonte de segurança: gerador de 4 h em SP, salvo dispensa; gerador de 3 h sempre em SC | Seção 6 | A |
| Potência típica por capacidade (para estimativa de carga) | Tabela 03 da CELESC (220 V): split de **7.000–7.500 BTU/h: 750 W · 9.000: 850 W · 12.000: 1.200 W · 18.000: 1.700 W · 22.000: 2.200 W · 24.000: 2.500 W · 30.000: 3.200 W · 36.000: 4.100 W** | CELESC N-321.0001 (rev. dez/2025) e N-321.0003 (dez/2023) | A |

**(b) Fator de demanda de ar-condicionado das concessionárias**

| Concessionária | Regra | Fonte | Conf. |
|---|---|---|---|
| **CELESC — edifício comercial** (salas e lojas de atividades distintas) | **Tabela 07, número de aparelhos → fator de demanda: 1–10: 100% · 11–20: 90% · 21–30: 82% · 31–40: 80% · 41–50: 77% · 51–75: 75% · 76–100: 72% · acima de 100: 70%**. Notas: central de ar ou edificação de órgão público ou empresa única → 100%; fator de potência de 0,90 | CELESC N-321.0003, ed. dez/2023 (RES DCL 235/2023), Tabela 07 | A |
| **CELESC — edifício residencial** | Demanda provável **D_P = k·(D1 + D2)**, com **k = 1,2**. **D1 = F·D_a**: D_a é a demanda por apartamento em função da área útil (Tabela 02; por exemplo, **71 m² → 1,59 kVA**; até 70 m² → 1,57 kVA; **101 m² → 2,17 kVA**; **151 m² → 3,12 kVA**; **201 m² → 4,03 kVA**; acima de 400 m², fórmula). F é o fator de diversidade pelo número de apartamentos (Tabela 01; por exemplo, 10 aptos → 9,64; **50 → 35,34; 100 → 63,34**; 300 → 83,00). D2 é a demanda do condomínio, com "cargas especiais" (centrais de refrigeração) a 100% | N-321.0003, 5.6.2, Tabelas 01 e 02 | A |
| CELESC — critério mínimo | O projetista pode adotar outro critério, **"desde que não apresente valor inferior ao calculado pelo critério desta Norma"**; o cálculo pela norma é sempre apresentado (5.6.1.2 e 5.6.1.3) | N-321.0003 | A |
| **Enel (SP e demais áreas)** — ET-0018 v2 (08/09/2025), conexão coletiva até 1 kV | Pede a relação de cargas por unidade, com **linha específica "Ar-condicionado"** (Tabela 3), e o memorial de cálculo de demanda em kVA da entrada, dos ramais e dos alimentadores. **"A determinação da demanda prevista é de inteira responsabilidade do Responsável Técnico pelo projeto, utilizando metodologias recomendadas pelas distribuidoras em documentos específicos"** | Enel ET-0018 v2, 7.3.2 i, k e notas | A |
| Enel — sistemas de incêndio | A demanda de prevenção e combate a incêndio pode ficar fora da demanda normal, se a soma não passar de 20% da potência do transformador exclusivo (7.11.9) | ET-0018 v2 | A |
| Enel SP — tabela de fator de demanda de AC | **Não existe na norma vigente.** A ET-0018 v2 (conexão coletiva) e a ET-0017 v02, de 06/03/2025 (conexão individual), foram lidas inteiras e não trazem fator de demanda, kVA por área nem diversidade por número de apartamentos. A ET-0018 **cancela o LIG BT, 12ª edição (2014)** e diversos comunicados técnicos; o PDF do LIG BT saiu do site. A única tabela de "diversidade" (Tab. 34, de 0,90 a 0,60) é para fusíveis NH de quadro. A NT-2.018 (Eletropaulo, 2007) estima demanda na **rede** por curvas típicas; o exemplo dela usa 2.600 W por split de 18.000 BTU/h | ET-0018 v2, p. 3, 21, 42 e 98; ET-0017 v02; NT-2.018 | A |
| Enel SP — tipo de fornecimento (127/220 V, rede aérea) | Monofásico até 12 kW; bifásico de 12 a 20 kW; trifásico até 75 kW (colunas desalinhadas no texto extraído; conferir no PDF) | ET-0018 v2, Tab. 8 | A− |
| **Cemig — alternativa reconhecida** | ND-5.5, Tabela 6 (residencial e não residencial), fator de demanda de ar-condicionado por número de aparelhos: **1–10: 1,00 · 11–20: 0,86 · 21–30: 0,80 · 31–40: 0,78 · 41–50: 0,75 · 51–75: 0,70 · 76–100: 0,65 · acima de 100: 0,60**. Central de ar: 100%. Potências de aparelho de **janela** (Tab. 16): 12.000 BTU/h = 1.600 W / 1.900 VA; 18.000 = 2.600 W / 2.860 VA; 30.000 = 3.600 W / 4.000 VA | Cemig ND-5.5 (2025), p. 6-9 e 6-18: https://www.cemig.com.br/wp-content/uploads/2025/10/nd5_5_000001p.pdf | A |
| **O que fazer em SP** | O memorial deve **declarar o método adotado** (CELESC N-321.0003 ou Cemig ND-5.5, por exemplo) sob responsabilidade do RT. **Citar "fator de demanda da Enel" é erro** | Conclusão da sub-frente elétrica | B |

**Códigos e vigência das normas CELESC** (**A**):
- **N-321.0001**: baixa tensão, unidades individuais. A edição de dez/2025 convive com a de jul/2019 **até 08/02/2027** (Comunicado CELESC nº 51), e há nova versão de redação prevista para out/2026.
- **N-321.0002**: **tensão primária** (até 25 kV, carga acima de 75 kW), edição de maio/2016. **Não** é a norma de edifício coletivo.
- **N-321.0003**: **edificações de uso coletivo**, edição de dez/2023.

**Leitura crítica** (cálculo meu, **C**):
- Pela CELESC, um apartamento de 100 m² entra com cerca de **2,15 kVA** de demanda (interpolação; a tabela dá 2,17 kVA para 101 m²), antes da diversidade. Se o apartamento tiver 4 splits (9k + 9k + 12k + 18k ≈ 4,6 kW pela Tabela 03), só o ar-condicionado do apartamento já supera a demanda tabelada.
- Exemplo com a norma (sub-frente elétrica, **B**): **40 apartamentos de 90 m²**.
  - Pelo método da área: 1,2 × 29,52 × 1,96 ≈ **69 kVA** para todo o residencial.
  - Pelo ar-condicionado, com 2 splits de 9.000 e 1 de 12.000 BTU/h por apartamento: 40 × 2.900 W = 116 kW, ou **129 kVA** com FP de 0,90.
  - Mesmo com o fator de 70% da Tabela 07 (120 aparelhos), ficam **cerca de 90 kVA**, acima do residencial inteiro calculado pela área.
- **A potência de referência muda o resultado.** Para 12.000 BTU/h: CELESC 1.200 W; mediana real de inverter 1.128 W; Cemig "janela" 1.600 W / 1.900 VA. Valores de janela superdimensionam o inverter em 40–60% (sub-frente elétrica, B).
- O critério por área foi calibrado em medições de unidades típicas. Ele embute a diversidade entre apartamentos e o fato de o AC não funcionar todo ao mesmo tempo.
- Em edifício de alto padrão, todo climatizado, em Florianópolis no verão, o projetista elétrico deve verificar se a demanda real não excede a tabelada. A norma permite e obriga adotar o valor maior.
- **Para o analista:** a demanda da concessionária **não serve** para dimensionar o circuito do apartamento nem o quadro do apartamento. Esses usam a corrente máxima dos aparelhos.

### 10.1.1 O que costuma faltar na interface elétrica

1. **Corrente máxima e disjuntor por modelo.** O projeto usa "potência em BTU" ou a potência nominal de entrada. A corrente máxima de catálogo pode ser 30% ou mais acima da corrente correspondente à potência nominal; no modo aquecimento pode passar disso. Exemplo: 8,59 A no AirVolution de 12.000 BTU/h (C, a partir do manual).
2. **Cabo de interligação** (alimentação e comunicação) entre condensadora e evaporadora. Em VRF, o cabo de comunicação é blindado e passa por eletroduto separado da força (manuais; C).
3. **Ponto de força em varanda técnica com proteção IP** e chave seccionadora local para manutenção (prática; C).
4. **Fator de potência e harmônicos de inversores.** A Enel pede informação de "equipamentos especiais" (retificadores, inversores) para cargas relevantes (ET-0018, Tabela 4; **A**). Em grandes VRFs e chillers com VSD, avalie filtros.
5. **Alimentação de emergência** da pressurização e da extração de fumaça, e intertravamento com o SDAI (seções 6 e 8).

### 10.2 Estrutura

| Interface | O que o HVAC deve informar | O que costuma faltar | Conf. |
|---|---|---|---|
| Cargas na cobertura e em pavimento técnico | Peso operacional de cada equipamento e posição: condensadoras VRF de **115–220 kg por módulo** (LG Multi V S e Multi V 5); chillers e torres com água; bases e amortecedores | Peso de chiller e torre **com água**; carga de manutenção; base inercial | A (pesos LG) / C |
| Furos e passagens em vigas e lajes | Dimensões e cotas de shafts, furos para dutos e tubos; a NBR 16401-1:2008 exige a compatibilização com a estrutura já na fase de interfaces (4.3) e pré-formas de todos os pavimentos (4.3, 4.4) | Furo de viga para duto de pressurização e de exaustão de banheiro sem aprovação do estrutural; furo de laje para condensado | A / C |
| Fixações | Suportes de dutos (tirantes conforme Anexo B: Tab. B.2), de tubulações e de linhas frigoríficas | Inserts em laje protendida (não furar cabos) | A / C |
| Vibração | Amortecedores especificados para equipamentos, dutos e tubos (NBR 16401-1:2008, 7.5) | Junta flexível em duto e conexão flexível em tubo omitidas | A |

### 10.3 Hidráulica

| Interface | O que informar | O que costuma faltar | Conf. |
|---|---|---|---|
| **Dreno de condensado** | Um ponto por evaporadora ou UTA; DN ≥ 19 mm na UTA; **sifão com selo SH = 1,2 × (0,1 × P_est)** em mm c.a.; não ligar direto ao ralo (NBR 16401-3:2008, 7.4.1.6). Vazão de condensado: cerca de **1–2 L/h por 12.000 BTU/h** em SP, mais em Florianópolis (C) | Prumada de dreno nos apartamentos com "infraestrutura seca"; caimento; ponto de bomba de dreno; destino (águas pluviais × esgoto com sifão) | A / C |
| Água de reposição de torre | **8–9 L/h por TR** (ver 7.1), mais o enchimento inicial | Hidrômetro dedicado; reservatório; tratamento químico; dreno de purga | C |
| Água e dreno na casa de máquinas | Ponto de água, ralo sifonado, caimento de 5 mm/m (NBR 16401-3:2008, 7.2) | Ponto de água para lavagem | A |
| Gás | Se houver aquecimento a gás ou cozinha: ventilação permanente (Decreto 57.776, 3.M) | — | A |

### 10.4 Arquitetura

| Interface | O que informar | O que costuma faltar | Conf. |
|---|---|---|---|
| **Varanda técnica e nicho de condensadora** | Área livre, afastamentos do manual, **área de veneziana efetiva** para tomada e descarga de ar (evita recirculação de ar quente), acesso para manutenção, dreno e ponto elétrico | Veneziana com área livre insuficiente: a condensadora recircula e perde capacidade, ou desarma por alta pressão. Condensadoras empilhadas sem defletor | C |
| Ruído e calor para o vizinho | O equipamento não pode transmitir ruído, vibração e temperatura ao vizinho e ao logradouro acima dos regulamentos (COE-SP, Anexo I, 7.1; NBR 10151) | Condensadora voltada para a janela do vizinho; descarga sobre o passeio | A |
| Forro | Altura útil para cassete, dutado, plenum, dampers e acessos; planta de forro com luminárias, difusores e **alçapões de inspeção** (NBR 16401-1:2008, 4.3, 4.4; NBR 16401-3:2008, 7.5.1) | Forro de 15–20 cm previsto para duto de 30 cm; ausência de portas de inspeção | A / C |
| Shafts | Dimensão para dutos (com isolamento e folga de montagem), linhas frigoríficas, drenos; **shaft de ar exterior exclusivo** (NBR 16401-3:2008, 7.1.6) | Shaft compartilhado entre exaustão de banheiro e ar exterior | A |
| Tomada de ar exterior | Distâncias da Tab. 6 da NBR 16401-3:2008 (5 m de garagem, 10 m de torre) | Tomada ao lado da rampa da garagem ou do lixo | A |
| Casa de máquinas | 0,7 m livres em volta, 500 lux, ralo, impermeabilização (NBR 16401-3:2008, 7.2) | Casa de máquinas subdimensionada | A |

### 10.5 PPCI

| Interface | O que informar | O que costuma faltar | Conf. |
|---|---|---|---|
| Dampers corta-fogo e corta-fumaça | Em toda travessia de parede ou piso com resistência ao fogo, **mesmo grau de proteção da barreira** (NBR 16401-1:2008, 7.6.6), qualificados por **UL 555, UL 555S ou DIN 4102-6** e instalados conforme o guia SMACNA de dampers (10.7). Em SP, a **IT-09/2025** exige registro EI ancorado + selagem, **fechamento pela detecção automática** (fora de indústria e depósito), estado na central, posição de falha fechada e EI ≥ 60 min (seção 3.9) | Damper ausente em travessia de compartimentação; acesso para rearme e teste; **módulo de comando e supervisão do SDAI por damper** | A |
| Desligamento do HVAC | Lógica de parada no alarme; equipamentos de proteção de rotas mantidos com energia de segurança (7.6.4); em SP, **o mesmo comando aciona a pressurização e desliga o HVAC** (IT-13/2025, 4.2.4) | Ponto de interface com a central de incêndio sem cabo ou módulo orçado | A |
| Pressurização e controle de fumaça | Seção 6; HVAC integrado aos sistemas de segurança (7.6.3) | Rede de pressurização com damper corta-fogo (proibido em SP); dutos aparentes sem proteção de 2 h | A |
| Materiais de duto e isolamento | Ip < 25 (classe A, NBR 9442) e Dm ≤ 450 (ASTM E662) (7.6.8) | Isolante sem laudo de reação ao fogo | A |
| Rotas de fuga usadas como plenum | Minimizar a passagem de fumaça para as rotas (7.6.5) | Retorno por plenum de corredor de rota de fuga | A |

### 10.6 O que o projeto de HVAC tem de entregar às outras disciplinas (checklist)

Baseado na NBR 16401-1:2008, 4.1 a 4.6 (**A**), mais a prática (C):
1. **Elétrica:**
   - lista de cargas com tensão, número de fases, potência, **corrente máxima (MCA/MFA ou equivalente do fabricante)** e disjuntor recomendado por equipamento;
   - localização de quadros e tomadas de serviço;
   - cargas de emergência (pressurização, extração de fumaça) separadas.
2. **Estrutura:** pesos operacionais, bases, furos e shafts com cotas.
3. **Hidráulica:** pontos de dreno, de água de reposição e de lavagem.
4. **Arquitetura:** áreas técnicas, venezianas (área livre), forros, alçapões, shafts, casas de máquinas e afastamentos.
5. **PPCI:** dampers, lógica de intertravamento, dados da pressurização (vazão, ventiladores, tomada, alívio) e da extração de fumaça.
6. **Automação e BMS:** lista de pontos e protocolo.
7. **Documentos de entrega:** memorial de cálculo de carga por ambiente, memorial descritivo, especificações, fluxogramas, manual de operação e manutenção, relatórios de TAB e "as built" (4.4 e 4.6). A edição 2024 acrescenta placa de operação e comissionamento, segundo o Dossiê A, 2.2.

Fontes da seção 10:
- **CELESC:**
  - N-321.0003, dez/2023: https://celesc.com.br/arquivos/normas-tecnicas/padrao-entrada/N-3210003.pdf
  - N-321.0001, dez/2025: https://www.celesc.com.br/arquivos/normas-tecnicas/padrao-entrada/Normas/N-321.0001.pdf
  - N-321.0002 (tensão primária): https://www.celesc.com.br/arquivos/normas-tecnicas/padrao-entrada/norma-N3210002.pdf
  - Comunicados 48, 50 e 51 (cópias em `B-work/dl-elet/`)
- **Enel:**
  - ET-0018 v2, conexão coletiva: https://www.enel.com.br/content/dam/enel-br/normas-t%C3%A9cnicas---3-pra%C3%A7as-2026/GRI-EDBR-CNC-GRI-0018%20(CNC-NDBR-DBR-25-1580-EDBR)%20Conex%C3%A3o%20Coletiva.pdf
  - ET-0017 v02, conexão individual: https://www.eneldistribuicao.com.br/rj/documentos/CNC-OMBR-MAT-24-1569-EDBR%20(GRI-EDBR-CNC-GRI-0017)%20%E2%80%93%20Conex%C3%A3o%20Individual%20BT.pdf
  - NT-2.018: https://www.enel.com.br/content/dam/enel-br/one-hub-brasil---2018/sp/padroes-normas-tecnicas-espec/NT-2018.pdf
- **Cemig** ND-5.5: https://www.cemig.com.br/wp-content/uploads/2025/10/nd5_5_000001p.pdf
- **Manuais de fabricante:**
  - Daikin Advance: https://pdf.webarcondicionado.com.br/daikin/manual/usuario/split-hi-wall-advance-daikin-FTK09P5VL-FTK12P5VL-FTK18P5VL-FTK24P5VL.pdf
  - Midea AirVolution: https://www.midea.com/content/dam/midea-aem/br/climatizacao/hiwall/ar-condicionado-springer-midea-airvolution-inverter/Manual%20de%20Instala%C3%A7%C3%A3o.pdf
  - LG Multi V 5: https://www.lg.com/content/dam/channel/wcms/br/business/download/airsolution/Manual%20de%20Instala%C3%A7%C3%A3o%20MV%205%20HP_20230807_225135203_.pdf
- **Normas e ITs:**
  - NBR 16401-1:2008 (seções 4, 7.5, 7.6, 10.7 e 14) e NBR 16401-3:2008 (7.1 a 7.5): links da seção 1
  - IT-13/2025 e IT-09/2025 (CBPMESP): links das seções 3 e 6
  - COE-SP, Anexo I: https://legislacao.prefeitura.sp.gov.br/leis/lei-16642-de-09-de-maio-de-2017

---
## Lacunas e incertezas

1. **NBR 16401-1:2024 não lida.** Todo o conteúdo normativo da Parte 1 aqui é da **edição 2008** (texto OCR). Pela ABRAVA, a 2024 mudou a base climática (52 localidades), o vazamento de dutos (novo Anexo D), o comissionamento e a documentação de entrega. Itens e tabelas citados (Tab. 3 e 4 de água, Anexo B de dutos, 10.2 e 10.7) podem ter mudado de número ou de valor. **Confira antes de citar item em laudo.**
2. **Condições externas da NBR 16401-1:2024 (Tabela A.2)** para SP e Florianópolis: não obtidas. Usei a 2008 e a ASHRAE 2021, que concordam entre si (diferença ≤ 0,3 °C).
3. **NBR 16401-3:2008:** as células do OCR estão parcialmente desalinhadas. Escritório, sala de reunião, aula, restaurante, fitness, sanitários e Tabelas 5 e 6 foram conferidos linha a linha, mas é OCR de cópia não oficial. A exaustão de "banheiro privativo de hotel" (2,5 ou 25 L/s?) ficou ilegível e não foi usada.
4. **NBR 14518 (cozinhas profissionais):** conteúdo técnico não lido (velocidade no duto, vazão por metro de coifa, espessura de chapa). Os valores da seção 5.2 marcados com C vêm da NFPA 96 e do IMC, de memória.
5. **NBR 16655-3 (carga térmica residencial):** conteúdo não lido. Não sei se ela traz tabela simplificada por m² que possa ser invocada como método normativo no residencial.
6. **Faixas de self-contained e rooftop** e custo relativo dos sistemas: sem fonte primária (C).
7. **Economia do inverter sobre o convencional:** sem fonte independente.
8. **NBR 10152:2017 (níveis de ruído por ambiente: RLAeq e NC):** valores não confirmados nesta pesquisa (ver Dossiê A, 5.4). A seção 3 usa critérios ASHRAE ou de fabricante para NC de difusor.
9. **Enel SP:**
   - A ET-0018 v2 (08/09/2025) e a ET-0017 v02 **não têm tabela** de demanda nem de fator de ar-condicionado, e o LIG BT 2014 foi cancelado.
   - O "documento específico" a que a ET-0018 remete não foi localizado.
   - Em SP, o método de demanda é escolha documentada do RT (CELESC N-321.0003 ou Cemig ND-5.5).
10. **Portaria Inmetro 550/2026:** confirmada no DOU pela Missão A; ela revogou a 269/2021. Os valores da Tabela A.3 (IDRS por classe) estão em imagem e não foram lidos, e os MEPS da Resolução CGIEE/MME nº 1/2022 também não. A tabela de classes da seção 9 vem da 269 e do cabeçalho da tabela Inmetro de 2025.
11. **Classe de vazamento "duto em outra zona":** C_L = 17 no OCR da NBR 16401-1:2008, 34 numa monografia da UFMG.
12. **Tabelas B.8 e B.9 (TDC):** lidas em projeto de norma de jul/2008, via palestra. A numeração e os valores da versão publicada não foram confirmados.
13. **Critério NC por ambiente:** só fonte não normativa (EngineeringToolbox).
14. **Damper corta-fogo em SC (CBMSC) e IT-10 de SP** (controle de materiais de acabamento): não lidos.
15. **Corrente máxima, disjuntor e cabo de split de 30.000 BTU/h:** nenhum manual lido especifica, nem a curva B ou C do disjuntor.
16. **Tabela de bitola × maior lado em uso no mercado:** a única fonte normativa localizada é a NBR 6401:1980, cancelada. O que construtoras e instaladores praticam hoje varia. A conferência deve ser feita pela classe de pressão e pelas tabelas SMACNA (Anexo B da 16401-1:2008).
17. **Força máxima de abertura de porta na NBR 14880** (o "110 N" que circula): não confirmada. Só a IN 9/CBMSC fixa 100 N.

## O que um levantador ou analista de projeto erra aqui

1. **Somar evaporadoras para dimensionar condensadora, entrada de energia ou gerador.** A NBR 16401-1 manda usar a carga máxima simultânea (6.3.1.1 e 6.4.1). O VRF trabalha com taxa de conexão de 50–130%. As concessionárias aplicam diversidade (CELESC, Tabelas 01 e 07).
2. **Tratar "HP" de VRF como TR.** Um módulo de 10 HP entrega 28 kW (8 TR), não 10 TR.
3. **Usar 600/800 BTU/h·m² como cálculo de projeto ou de laudo.** É regra de varejo, sem respaldo normativo. Superdimensiona dormitórios de andar intermediário em 1,6 a 2,5 vezes e pode subdimensionar coberturas e fachadas envidraçadas a oeste.
4. **Usar condições externas da NBR 6401** (SP 31/24 °C). Inflam o latente em SP. As da 16401-1:2008 e da ASHRAE 2021 dão TBUc de cerca de 20 °C. Florianópolis é o caso úmido (TBUc de cerca de 25 °C).
5. **Esquecer o ar exterior em áreas comuns climatizadas com split** (salão de festas, academia, coworking). A Portaria 3.523 exige 27 m³/h por pessoa. A NBR 16401-3:2008 (6.3.4) proíbe captação direta na unidade e exige sistema complementar filtrado (G4 em academia; F5 em salão de festas).
6. **Aplicar só a NBR 16401-3 em ambiente denso.** Em sala de reunião, a Portaria dá 2,4 vezes mais ar exterior que o nível 1 da NBR.
7. **Levantar chapa pela tabela antiga de bitola × maior lado sem olhar a classe de pressão.** Em 500 Pa ou em VAV (classe 500 a montante das caixas, 10.4.1.3), a espessura e os reforços mudam (Anexo B, SMACNA).
8. **Medir duto pela área de face ou pela "área de forro" em vez da área planificada.** O SINAPI quantifica pela **área planificada do trecho reto** (perímetro × comprimento). O consumo de chapa por m² de duto embute cerca de **10–13% de perda** (por exemplo, #26: 4,53 kg de chapa a 4,00 kg/m² por m² de duto). Conexões (curvas, reduções, tês) têm composição própria.
9. **Esquecer acessórios de duto que custam caro:** dampers corta-fogo (em toda travessia de compartimentação), portas de inspeção (NBR 16401-3, 7.5.1), juntas flexíveis, suportes, cantos TDC, fita e selante, isolamento com barreira de vapor (dispensada só com µ ≥ 2.500) e atenuadores.
10. **Dreno sem sifão dimensionado.** A NBR 16401-3:2008 exige selo SH = 1,2 × (0,1 × P_est) mm c.a. (60 mm para 500 Pa), DN ≥ 19 mm e sem ligação direta ao ralo. Em apartamento com "infraestrutura seca", a prumada de dreno costuma não estar no projeto.
11. **Damper corta-fogo na rede de pressurização.** É proibido em SP (IT-13/2025). Inversamente, falta damper nas travessias da rede de HVAC comum.
12. **Pressurização dimensionada só pela porta aberta.** Em residencial com mais de cerca de 11 pavimentos e 1 porta aberta, governa a fresta das portas fechadas. A folga real da PCF reprova o comissionamento. Em SC, o sistema inclui antecâmara a 45 Pa, ventilador reserva, gerador e gradiente de pressão: não copiar o orçamento de SP.
13. **Garagem: misturar SP e SC.** SP aceita 5 trocas/h contínuas sem sensor (IT-15, Parte 9). SC exige CO a 40 ppm e 300 m³/h por vaga residencial, ou 8.000 m³/h por veículo em operação no comercial, **por pavimento** (IN 10, art. 24).
14. **Prumada coletiva de coifa em residencial de SP sem IT-38.** Exige duto de aço ≥ 1,37 mm soldado e damper corta-fogo: item grande de custo e alvo de reengenharia (exaustão individual ou depurador onde for admissível).
15. **Água gelada com ΔT "padrão" de 5 K em toda a rede e válvulas de 3 vias.** A NBR recomenda o maior ΔT econômico e vazão variável. A INI-C exige vazão variável acima de 7,5 kW de bombeamento para classe A.
16. **Linha frigorífica e capacidade.** A NBR 16401-1:2008, 8.4, exige considerar a perda de capacidade pelo comprimento equivalente. Linhas longas em varanda técnica distante ou VRF com desnível acima de 50 m mudam a seleção e a taxa mínima de conexão.
17. **Especificar "classe A Inmetro" sem número.** A régua de split muda de IDRS 5,50 para 7,00 em 01/01/2028. Escreva o IDRS mínimo.
18. **Filtro "F7" trocado por ISO genérico.** Não há correlação direta EN 779 × ISO 16890. Exija o relatório de ensaio.
19. **Ignorar a perda de carga de filtro e de acessórios no ventilador.** A INI-C credita 125 Pa (M5–M6) e 225 Pa (F7–F9). Ventilador de catálogo selecionado para "filtro limpo" entrega menos vazão em operação.
20. **Não pedir o peso operacional ao estrutural** (chiller e torre com água; módulos de VRF de 150–200 kg) nem os furos de viga para dutos de pressurização e exaustão.
21. **Orçar chapa pelo peso SINAPI quando o projeto pede espessura SMACNA/NBR.** A #26 comercial tem 0,50 mm; a da NBR tem 0,55 mm (cerca de 10% a menos de peso). Em TDC de 250 Pa, o inverso: a NBR aceita 0,55 mm até 900 mm, onde a tabela antiga pede #24.
22. **Citar "fator de demanda da Enel".** Não existe na norma vigente de SP. Declarar o método (CELESC ou Cemig) e a responsabilidade do RT.
23. **Ignorar que 220 V em SP é fase-fase** (127/220 V). Exige disjuntor e DR bipolares e balanceamento de fases. Na CELESC (220/380 V), 220 V é fase-neutro.
24. **Usar potência de aparelho de janela para split inverter na demanda.** A Cemig dá 1.600 W / 1.900 VA para 12.000 BTU/h, contra 1.128 W de mediana real. E, no residencial da CELESC, o AC está embutido no kVA por área, que pode ficar abaixo da carga real de AC.
25. **Disjuntor na evaporadora.** Na Daikin e na Midea, a alimentação entra pela condensadora e a evaporadora recebe só o cabo de interligação (4 × 1,5 mm²).
26. **Damper corta-fogo sem automação.** A IT-09/2025 de SP exige fechamento pela detecção automática (fora de indústria e depósito) e estado na central. Orce o módulo do SDAI e o atuador de cada damper.
27. **Flexível longo e comprimido.** A SMACNA pede o menor comprimento possível, sem compressão, raio ≥ 1 diâmetro e suporte a cada 1,5 m. Com 15–30% de compressão, a perda de carga dobra ou quadruplica.
