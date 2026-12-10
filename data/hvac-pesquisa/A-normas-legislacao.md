> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Dossiê A — Mapa normativo e legal de HVAC no Brasil (foco SP e SC)

**Missão A — MEP Value Engineering Council (Tecnnika)** · Pesquisa feita em 20/10/2026 · Português do Brasil

**Legenda de confiança.** **A** = li a fonte primária: texto de lei, portaria, IT/IN, norma, catálogo oficial ou manual de instalação. **B** = fonte secundária confiável: ABRAVA, revendedor oficial ABNT (Target/normas.com.br), material técnico de fabricante, portal que reproduz texto oficial. **C** = memória, blog ou inferência minha. `[SEM FONTE]` = não achei fonte nesta pesquisa.

**Como ler o conteúdo das normas ABNT.** As normas ABNT são pagas e eu não li o texto integral de nenhuma. Vigência, título e histórico vêm do catálogo do revendedor Target/normas.com.br, que reproduz o catálogo ABNT. Nesse catálogo, a página de quase toda norma traz um aviso genérico de "cancelada, uso pode trazer riscos", mesmo nas vigentes. Desconsiderei esse aviso e usei o campo **Histórico**, que lista as datas de edição, confirmação e cancelamento. O conteúdo técnico das normas ABNT vem de fontes secundárias, e isso está indicado em cada caso.

**Limitação.** A cota de buscas web da sessão acabou no meio desta pesquisa. A partir daí usei só fetch de URLs conhecidas e documentos já baixados por outras missões (pastas `B-work` e `C-manuais`). Por isso, alguns pontos aparecem em "Lacunas".

---

## 0. Cinco achados que mudam a prática em 2026

1. **A NBR 16401 foi revista em 19/11/2024, nas três partes.** A **Parte 3 (QAI), edição 2024, foi cancelada "sem substituição" em 06/2025.** O CB-055 recomendou usar a edição de 2008 para vazão de ar exterior e filtragem até sair a nova revisão. As Partes 1 e 2 de 2024 seguem vigentes. Projeto ou memorial que cite "NBR 16401-3:2024" está apoiado em norma cancelada (A/B; seção 2).
2. **A RE ANVISA 09/2003 foi revogada** pela RDC 886/2024 (art. 3º, XI), em vigor desde a publicação no DOU de 12/07/2024. O mercado e a ABRAVA tratam a **NBR 17037:2023** como referência de QAI para o PMOC. Já a **Portaria GM/MS 3.523/1998** (27 m³/h por pessoa) continua sem revogação localizada (A; seção 3).
3. **Florianópolis tem Código de Obras novo:** LC nº 786, de 24/03/2026, que revogou a LC 60/2000 e a LC 707/2021. É um código de desempenho: o responsável técnico dimensiona a ventilação "em conformidade com as normas técnicas vigentes", sem tabelas próprias. Como o código não traz regra de garagem, valem os números da **IN 10/CBMSC, art. 24**: **300 m³/h por vaga** em garagem residencial e **8.000 m³/h por veículo em operação** em garagem comercial, com sensor de CO acionando a **40 ppm** (A; seções 11 e 12).
4. **São Paulo publicou novas ITs** (Portaria CCB-003/800/2025, DOE de 20/03/2025) sob o **Decreto 69.118/2024**, que revogou o 63.911/2018. Pressurização agora é pela **IT-13/2025** e controle de fumaça pela **IT-15/2025**, em 9 partes. Citar "IT-13/2019" ou "Decreto 63.911" em projeto novo é erro (A; seção 10).
5. **A escada pressurizada de SC é bem mais cara que a de SP.** A IN 9/CBMSC (2024) exige antecâmara pressurizada a 45 Pa em todos os pavimentos, smoke vents ou dutos de extração ("gradiente de pressão"), TRRF de 180 min na caixa, P-90, motogerador sempre, ventilador reserva sempre, inversor com "fire mode", central de monitoramento unificada e detector dentro de cada unidade autônoma. Em SP, o residencial até 80 m dispensa motogerador e ventilador duplicado (A; seção 15).

---

## 1. Tabela-resumo (vigência e natureza)

| Documento | Título (resumido) | Edição vigente | Status (out/2026) | Obrigatório × recomendado | Aplicabilidade | Conf. |
|---|---|---|---|---|---|---|
| ABNT NBR 16401-1 | Instalações de condicionamento de ar — Sist. centrais e unitários — Parte 1: Projetos das instalações | 11/2024 (95 p.) | Vigente | Norma técnica; obrigatória por remissão (Lei 13.589, art. 3º, § único) e por responsabilidade técnica (ART) | Comercial e coletivo; residencial com sistema central | A (catálogo) |
| ABNT NBR 16401-2 | … Parte 2: Parâmetros de conforto térmico | 11/2024 (86 p.) | Vigente | Idem | Idem | A (catálogo) |
| ABNT NBR 16401-3 | … Parte 3: Qualidade do ar interior | 2024 cancelada em 06/2025 "sem substituição"; o CB-055 recomenda a de 2008 | **Cancelada** | Referência provisória | Idem | A (catálogo) / B (CB-055 via imprensa setorial) |
| ABNT NBR 6401:1980 | Instalações centrais de ar-condicionado para conforto | — | Substituída pela 16401 (2008) | Não usar | — | A (catálogo) |
| ABNT NBR 17037 | QAI em ambientes não residenciais climatizados — Padrões referenciais | 04/2023; nova edição com errata em 06/2023 e 10/2024 | Vigente | Referência do PMOC após revogação da RE 09 | Não residencial | A (catálogo) / B (conteúdo) |
| ABNT NBR 13971 | Sistemas de refrigeração, condicionamento de ar, ventilação e aquecimento — Manutenção programada | 01/2014 (confirmada em 11/2018 e 08/2023) | Vigente | Base do PMOC (Portaria 3.523 a cita) | Todos | A (catálogo) |
| ABNT NBR 15848 | Sistemas de condicionamento de ar e ventilação — construção, reforma, operação e manutenção que afetam a QAI | 03/2024 | Vigente | Recomendada; vira contratual | Obra e operação | A (catálogo) |
| ABNT NBR 14679 | Execução de serviços de higienização | 06/2012 | Vigente | Recomendada | Operação | A (catálogo) |
| ABNT NBR 16069 | Segurança em sistemas frigoríficos | 04/2018 (confirmada em 10/2023) | Vigente | Norma de segurança | VRF, chiller, câmaras | A (catálogo) |
| ABNT NBR ISO 5149-1/-2/-3/-4 | Sistemas de refrigeração e bombas de calor — Segurança e requisitos ambientais | -1: 04/2020; -2: 02/2022; -3: 04/2020; -4: 03/2026 | Vigentes | Norma de segurança | Idem | A (catálogo) |
| ABNT NBR 16666 | Fluidos refrigerantes — Designação e classificação de segurança | 09/2025 | Vigente | Classificação A1/A2L/A3 | Todos | A (catálogo) |
| ABNT NBR 16655-1/-2/-3 | Instalação de sistemas residenciais de ar-condicionado — Split e compacto: (1) projeto e instalação; (2) estanqueidade, desidratação e carga; (3) cálculo de carga térmica residencial | -1 e -2: 02/2018 (confirmadas em 10/2023); -3: 07/2019 | Vigentes | Norma de instalação | Split/compacto até 18 kW (60.000 BTU/h) | A (catálogo) |
| ABNT NBR 7541 | Tubo de cobre sem costura para refrigeração e ar-condicionado — Requisitos | 07/2004 (confirmada em 07/2024) | Vigente | Especificação de material | Linhas frigorígenas | A (catálogo) |
| ABNT NBR 16235 | Dutos fabricados em painéis pré-isolados | 11/2013 | Vigente | Especificação | Dutos PIR/PU | A (catálogo) |
| ABNT NBR 14518 | Sistemas de ventilação para cozinhas profissionais | 05/2020 no catálogo | Vigente | Norma técnica | Cozinhas profissionais | A (catálogo) |
| ABNT NBR 7256 | Tratamento de ar em EAS — Requisitos para projeto e execução | 08/2021 + emenda 10/2022 (catálogo lista "10/2022") | Vigente | Obrigatória por remissão da RDC 50/2002 | Saúde | A (catálogo) / B |
| ABNT NBR 10152 | Acústica — Níveis de pressão sonora em ambientes internos | 11/2017 + errata 03/2020 | Vigente | Critério de ruído | Todos | A (catálogo) / B |
| ABNT NBR 15575 (partes) | Edificações habitacionais — Desempenho | 2013 com emendas de 2021 (-3 e -6 listadas como 09/2021) | Vigente | Obrigatória para habitacional (CDC + contrato) | Residencial | B |
| ABNT NBR 15220-2 / -3 | Desempenho térmico de edificações | -2: 2022; -3: 2005 + ABNT TR 15220-3-1 | Vigentes | Base de cálculo e zoneamento | Todos | A (citadas na INI-C) |
| ABNT NBR 14880 | Saídas de emergência — Escada de segurança — Controle de fumaça por pressurização | 01/2014 (confirmada em 11/2018 e 11/2023) | Vigente | **Obrigatória em SC** (IN 9, art. 93, § 2º); em SP prevalece a IT-13 | Escadas | A (catálogo + IN 9) |
| ABNT NBR 16983 | Controle de fumaça e calor em incêndio | 10/2022 | Vigente | Preferencial em SC (IN 10, art. 7º) | Controle de fumaça | B (DIN/Beuth; IN 10) |
| ABNT NBR 5410 | Instalações elétricas de baixa tensão | 2004 (com errata) | Vigente | Obrigatória | Alimentação HVAC | B |
| ABNT NBR 17207 | Ventilação e climatização em TI, comunicação e data center | 07/2025 | Vigente | Norma técnica | Data center / CPD | A (catálogo) |
| ABNT NBR 10080 | Instalações de ar-condicionado para salas de computadores | 11/1987 | "Vigente", porém obsoleta | Preferir a NBR 17207 | CPD | A (catálogo) |
| ABNT NBR 17168 | Medição de sistemas de ventilação — Desempenho em campo | 07/2024 | Vigente | Base de TAB e medição | Comissionamento | A (catálogo) |
| ABNT NBR 13598 | Aplicação de vasos de pressão para refrigeração | 10/2025 | Vigente | Norma técnica | Chiller, NR-13 | A (catálogo) |
| Lei 13.589/2018 | PMOC | 04/01/2018 | Em vigor | **Obrigatória** | Edifícios de uso público e coletivo climatizados | A |
| Portaria GM/MS 3.523/1998 | Regulamento técnico de limpeza e manutenção; 27 m³/h por pessoa | 28/08/1998 | Em vigor (revogação não localizada) | **Obrigatória** (infração sanitária, art. 9º) | Ambientes climatizados de uso coletivo | A |
| RE ANVISA 09/2003 | Padrões referenciais de QAI | — | **Revogada** pela RDC 886/2024, art. 3º, XI (DOU 12/07/2024; retificação 25/07/2024) | — | — | A |
| RDC ANVISA 50/2002 | Projeto físico de EAS | 21/02/2002 | Em vigor (sem nota de revogação na BVS) | Obrigatória | Saúde | A |
| Portaria Inmetro 550/2026 | RAC de condicionadores de ar — Consolidado (IDRS + segurança IEC 60335-2-40 ed. 6) | 10/09/2026 (DOU 11/09/2026) | Em vigor; **revogou a 269/2021, 179/2022, 230/2022 e 672/2025** | Obrigatória para o produto (split/janela até 60.000 BTU/h; exclui dutos e multi-split) | Equipamentos | A |
| Portaria Inmetro 309/2022 | INI-C e INI-R (PBE Edifica) | 06/09/2022 (vigência em 03/10/2022) | Em vigor | Voluntária, salvo compulsoriedade (CGIEE 4/2025) | Edificações | A |
| Decreto 11.666/2023 | Promulga a Emenda de Kigali | 24/08/2023 | Em vigor (internacionalmente desde 17/01/2023) | Obrigação do país (cotas de HFC) | Refrigerantes | A |
| NR-13 | Caldeiras, vasos de pressão, tubulações e tanques | Portaria MTP 4.219/2022 (texto consolidado de 2023) | Em vigor | Obrigatória | Chiller (condensador/evaporador) | A |
| SP Decreto 69.118/2024 + ITs 2025 | Regulamento de segurança contra incêndio de SP | 09/12/2024; ITs desde 20/03/2025 | Em vigor | Obrigatório | SP | A/B |
| SC IN 9 e IN 10/CBMSC | Saídas de emergência; controle de fumaça | Vigentes desde 24/04/2024 | Em vigor | Obrigatórias | SC | A |
| SP Lei 16.642/2017 + Dec. 57.776/2017 | Código de Obras e Edificações de SP | 2017 (com alterações até 2026) | Em vigor | Obrigatório | Município de SP | A |
| Florianópolis LC 786/2026 | Código de Obras de Florianópolis | 24/03/2026 | Em vigor | Obrigatório | Florianópolis | A (via LegisWeb) |

Fontes: catálogo CB-055 — https://www.normas.com.br/produto/normas-brasileiras-e-mercosul/pesquisar/cb-055/refrigeracao-ar-condicionado-ventilacao-e-aquecimento/1 e …/2 ; páginas individuais citadas nas seções seguintes.

---

## 2. Família NBR 16401 (edição 2024) — o que vale

### 2.1 Vigência e histórico (A — catálogo ABNT via Target)

| Parte | Histórico no catálogo | Situação |
|---|---|---|
| 16401-1 | 08/2008 edição → confirmações em 10/2014, 12/2019 e 07/2024 → **11/2024 nova edição** | Vigente |
| 16401-2 | Idem → **11/2024 nova edição** | Vigente |
| 16401-3 | Idem → 11/2024 nova edição → **06/2025 "Cancelada sem substituição"** | Cancelada |

- A versão final da revisão foi publicada em **19/11/2024**, depois de cerca de 10 anos de trabalho: a primeira reunião foi em 23/10/2013 e houve consultas nacionais em fev/2022 e dez/2023 (B — Revista ABRAVA, maio/2025, artigo de W. C. Hoffmann).
- A suspensão da Parte 3 foi comunicada pelo ABNT/CB-055 por volta de 21/05/2025, assinada pelo secretário da CE-055 (Prof. A. L. de C. Mariani), segundo o PNQAI e a imprensa setorial de 29/05/2025. A recomendação foi **"adotem a edição de 2008 da mesma ABNT NBR 16401"** até a nova revisão. Motivos apontados: equações de vazão de ar exterior mal apresentadas, todas concentradas na subseção 5.5; notas de tabela que distorcem o cálculo; terminologia incompleta. Já existiam relatos de "vazões exageradas" em alguns casos (B).
- **Ponto jurídico:** no catálogo, a Parte 3 consta como "cancelada sem substituição". A edição de 2008 não foi formalmente restabelecida. Ela é **referência técnica recomendada pelo comitê**, não "norma vigente". Num laudo, escreva: *"vazão de ar exterior conforme ABNT NBR 16401-3:2008 (referência indicada pelo ABNT/CB-055 após o cancelamento da edição 2024 em 06/2025)"* (inferência minha sobre a redação, C).
- Não achei notícia de nova consulta nacional da Parte 3 em 2026 (lacuna).

### 2.2 Parte 1 (2024) — Projetos das instalações

Escopo (B — resumo do catálogo): parâmetros básicos e requisitos de projeto para sistemas centrais e unitários. Aplica-se também a ambientes sem norma específica (salas limpas, laboratórios, centros cirúrgicos, processos). Não é retroativa: vale para sistemas novos e reformas. O resumo em inglês diz que, **havendo divergência de parâmetros entre normas, usa-se a mais restritiva**.

Mudanças relevantes (B — Revista ABRAVA, maio/2025):
- Dados climáticos ampliados de **34 para 52 localidades**.
- **Novo algoritmo para limites de vazamento de dutos**, com Anexo D e exemplos de classes de vazamento.
- **Seção explícita de comissionamento** de projeto e instalação.
- Conteúdo mínimo do projeto ampliado, com limites de fornecimento entre projeto e instalação definidos.
- **Item 4.7 "Documentos de entrega da obra":** manual de operação e manutenção (memorial, recomendações, esquemas, desenhos) e **placa junto aos comandos** com temperatura do ar, classes de filtragem, vazão de recirculação e vazão de ar exterior. O número do item foi citado pela ABRAVA; não conferi no texto.
- Remissão ao **PBE Edifica para o COP de chillers**. É a única menção a COP, sem detalhar.
- Tabelas de carga interna de equipamentos ampliadas.

Dutos: na edição de 2008 circulava a prática de remeter à SMACNA para construção. Não confirmei o item, nem se a 2024 mantém a remissão (item não confirmado). A SMACNA continua referência explícita na IT-13/2025 de SP para dutos de pressurização (A).

**Impacto em levantamento e custo:** a placa de operação, o manual de O&M e a documentação de comissionamento passam a ser entregáveis normativos. Coloque-os na EAP: "documentação as built, O&M e comissionamento". A nova classe de vazamento de duto afeta especificação de vedação de juntas e o ensaio de estanqueidade de dutos.

### 2.3 Parte 2 (2024) — Conforto térmico

- Baseada na **ASHRAE 55-2017**, com participação do LabEEE/UFSC (B). Escopo (B — catálogo): adultos saudáveis, altitude até 3.000 m, permanência acima de 15 min. Não trata de QAI, acústica nem iluminação.
- **Não existe mais um único binômio temperatura e umidade.** Há o método PMV/PPD (analítico ou por software) e um segundo método para velocidade do ar acima de 0,2 m/s na zona ocupada, que permite velocidades maiores se os demais parâmetros compensarem (B — ABRAVA).
- A faixa de projeto "verão 23–26 °C / 35–65% UR" da edição de 2008 não é mais o critério normativo da Parte 2. Para ambientes não residenciais com PMOC, o critério de aceitação em operação vem da NBR 17037: **21–26 °C, 35–65% UR, velocidade ≤ 0,20 m/s** (B — ABRAVA). Não confundir critério de projeto com critério de inspeção.

### 2.4 Parte 3 — Qualidade do ar interior (o que usar em 2026)

**Edição 2024 (cancelada), para entender projetos já feitos (B):**
- Vazão de ar exterior por modelo híbrido entre a ASHRAE 62.1 e o balanço de CO₂ (metabolismo dos ocupantes, CO₂ externo), com vazão mínima para ambientes de baixa ocupação.
- Filtragem pela **NBR ISO 16890** (ePM1, ePM2,5, ePM10), com balanço de PM2,5 combinando filtros de ar exterior, de recirculação e de mistura. Limite de PM2,5 de 25 µg/m³ (média de 24 h, Anexo B).
- As classes G4, M5, F7 e F8 (NBR 16101, já descontinuada) "caíram".

**Edição 2008 (referência provisória), método conhecido:**
- Vazão eficaz: **V_ef = P_z·F_p + A_z·F_a**, onde F_p está em L/s por pessoa e F_a em L/s por m², com valores da Tabela 1 e três níveis de qualidade (B — memorial descritivo HFA/BST7, que cita a edição de 2008).
- **Tabela 1 (2008), escritórios e sala de reunião** (B — cópia OCR pública do texto da norma, lida por mim e pela Missão B; a extração embaralha partes da tabela, então confira na norma original):

| Local | D (pessoas/100 m²) | Nível 1 F_p / F_a | Nível 2 | Nível 3 |
|---|---|---|---|---|
| Escritório de diretoria | 6 | 2,5 / 0,3 | 3,1 / 0,4 | 3,8 / 0,5 |
| Escritório de baixa densidade | 11 | 2,5 / 0,3 | 3,1 / 0,4 | 3,8 / 0,5 |
| Escritório de média densidade | 14 | 2,5 / 0,3 | 3,1 / 0,4 | 3,8 / 0,5 |
| Escritório de alta densidade | 20 | 2,5 / 0,3 | 3,1 / 0,4 | 3,8 / 0,5 |
| Sala de reunião | 50 | 2,5 / 0,3 | 3,1 / 0,4 | 3,8 / 0,5 |

F_p em L/s·pessoa; F_a em L/s·m². O nível 1 coincide com o par Rp/Ra da ASHRAE 62.1. Na mesma tabela, **sanitário público: exaustão de 35 L/s por bacia**.
- **Item 6.3.1 (2008):** pré-filtro adicional de ar exterior, **no mínimo G4**, junto à veneziana de captação, quando o ar exterior entra na sala que serve de plenum de mistura do condicionador ou quando é distribuído por dutos a vários condicionadores a partir de ventilador central (B — mesma cópia OCR).
- **Tabela 5 (2008), classe mínima de filtragem por aplicação** (B−; células desalinhadas no OCR, confira na norma):
  - G3: residências.
  - G4: lojas, supermercados, shopping, bancos, lanchonetes, hotéis comuns, academias.
  - F5: escritórios, salas de reunião, CPD, call center, consultórios, salas de aula, auditórios, restaurantes, hotéis de 3 estrelas ou mais.
  - G3 + F6/F7/F8: centrais telefônicas, salas de controle, gráficas, acervos.
- **NBR 16401-1:2008** (B — cópia OCR, relatada pela Missão B): 10.3.1.1 pede chapa galvanizada grau B, Z250, conforme NBR 7008. O Anexo B reproduz a SMACNA 2005, com classes de pressão de 125, 250 e 500 Pa e maior lado até 1.800 mm. O 7.6.8 pede Ip < 25 (NBR 9442) e Dm ≤ 450 (ASTM E662) para dutos e isolamento. Se a edição 2024 manteve esses itens: não confirmado.

**Conflito com a Portaria 3.523/1998.** A portaria exige **27 m³/h por pessoa** (7,5 L/s). Exemplo (cálculo meu): escritório de 100 m² com 10 pessoas (próximo da "baixa densidade", D = 11) no nível 1 da 2008 dá 10×2,5 + 100×0,3 = 55 L/s = **198 m³/h (19,8 m³/h por pessoa)**. Pela portaria, seriam **270 m³/h**. A portaria é ato sanitário em vigor e a NBR 16401-1:2024 manda usar o critério mais restritivo. Logo, **dimensione o ar exterior pelo maior valor**: isso afeta capacidade da serpentina de ar externo, rede de ar exterior e consumo (inferência, B/C).

Fontes: cópias OCR não oficiais do texto de 2008: https://pdfcoffee.com/nbr-16401-3-pdf-free.html e https://pdfcoffee.com/nbr-16401-1-pdf-free.html ; https://www.normas.com.br/visualizar/abnt-nbr-nm/27416/abnt-nbr16401-1-instalacoes-de-condicionamento-de-ar-sistemas-centrais-e-unitarios-parte-1-projetos-das-instalacoes ; https://www.normas.com.br/visualizar/abnt-nbr-nm/27423/abnt-nbr16401-2-instalacoes-de-condicionamento-de-ar-sistemas-centrais-e-unitarios-parte-2-parametros-de-conforto-termico ; https://www.normas.com.br/visualizar/abnt-nbr-nm/27411/abnt-nbr16401-3-instalacoes-de-condicionamento-de-ar-sistemas-centrais-e-unitarios-parte-3-qualidade-do-ar-interior ; https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf ; https://blogdofrio.com.br/suspensa-mudanca-feita-ha-6-meses-na-norma-abnt-nbr-16401/ ; https://mundodoaredarefrigeracao.com.br/atencao-a-nbr-16401-3-2024-esta-suspensa/ ; https://www.pnqai.com.br/post/suspens%C3%A3o-da-abnt-nbr-16401-parte-3-edi%C3%A7%C3%A3o-2024 ; https://www.gov.br/hfa/pt-br/acesso-a-informacao/licitacoes-e-contratos/pregao-eletronico/10MemorialDescritivo_Climatizao_R01.pdf

---

## 3. Qualidade do ar interior, PMOC e manutenção

### 3.1 Lei 13.589/2018 — PMOC (A, texto do Planalto)
- **Art. 1º:** todos os edifícios de uso público e coletivo com ambientes climatizados artificialmente devem ter PMOC. O § 1º estende a regra a ambientes de uso restrito (processos, laboratórios, hospitais), que seguem regulamentos próprios.
- **Art. 3º, § único:** padrões de temperatura, umidade, velocidade, taxa de renovação e grau de pureza são os da RE ANVISA 09/2003 "e posteriores alterações, assim como as normas técnicas da ABNT".
- **Art. 4º:** 180 dias para sistemas já instalados, contados da regulamentação. Não localizei decreto regulamentador (lacuna).
- **A lei não tem limiar de capacidade.** O limiar de **5 TR (60.000 BTU/h)** vem da Portaria 3.523, art. 6º, e trata da exigência de **responsável técnico habilitado**, não da existência do PMOC.

### 3.2 Portaria GM/MS 3.523/1998 (A, texto da BVS/MS)
- Art. 5º: (e) captação de ar externo protegida e com **filtro mínimo classe G1**; (f) **renovação de no mínimo 27 m³/h por pessoa**; (c) verificação e troca periódica de filtros; (d) caixa de mistura exclusiva.
- Art. 6º: sistemas **acima de 5 TR** (15.000 kcal/h = 60.000 BTU/h) precisam de responsável técnico, que mantém o PMOC no imóvel (Anexo I e NBR 13971).
- Art. 9º: o descumprimento é infração sanitária (Lei 6.437/1977).
- A página oficial não marca revogação, e termos de referência federais de 2026 ainda a citam (A — TR do TRF2, 2026).

### 3.3 RE 09/2003 revogada → NBR 17037
- **RDC ANVISA nº 886, de 10/07/2024**, art. 3º, XI, revoga "a Resolução-RE nº 9, de 16 de janeiro de 2003". Vigência na publicação (DOU de 12/07/2024, seção 1), com retificação em 25/07/2024 (A — texto no AnvisaLegis). A RDC 886 é um ato de consolidação e **não criou parâmetros substitutos** (B).
- A ABRAVA comunicou, em 05/08/2024, que a partir de 25/07/2024 vale a **NBR 17037** como referência. Principais mudanças segundo a ABRAVA (B):
  - CO₂: de 1.000 ppm fixos para **até 700 ppm acima do ar externo medido**.
  - Aerodispersóides substituídos por **PM10 ≤ 50 µg/m³** e **PM2,5 ≤ 25 µg/m³**.
  - Velocidade do ar: de 0,25 para **0,20 m/s**.
  - **21–26 °C e 35–65% UR**, sem faixas de inverno e verão.
  - Amostra de ar externo no mesmo período da interna.
  - Laboratório acreditado (ISO/IEC 17025).
  - Programa de gestão da QAI conforme **ISO 16000-40**, que tem versão ABNT NBR ISO 16000-40:2024.
- Limites de fungos e relação I/E (750 UFC/m³ e I/E ≤ 1,5 na antiga RE 09): **não confirmei se a NBR 17037 os mantém.** Há TRs de 2026 que calculam I/E (A, mas sem o valor-limite).
- Sobre a força legal: a Lei 13.589 remete a "normas técnicas da ABNT", o que dá à NBR 17037 base de exigibilidade. Revogada a RE 09, porém, **a taxa de 27 m³/h passa a se apoiar só na Portaria 3.523**. É questão em aberto que pode gerar disputa em fiscalização (C).

### 3.4 Normas de manutenção e obra
- **NBR 13971:2014** (manutenção programada; confirmada em 2023) é a base do plano do PMOC (A — catálogo).
- **NBR 15848:2024** trata de procedimentos durante construção, reforma, operação e manutenção que afetam a QAI. Exemplos: proteção de dutos e equipamentos na obra e limpeza antes do start-up (A — título; conteúdo C).
- **NBR 14679:2012** trata da higienização.

**Impacto:** em condomínio residencial, as áreas comuns climatizadas (salão, academia, coworking) tendem a ser tratadas como "uso coletivo", e o PMOC é exigido pela Lei 13.589 (interpretação C; a lei não define "uso coletivo"). No orçamento, entram tomadas de ar externo com filtro, renovação de 27 m³/h por pessoa (caixas de ventilação, dutos, grelhas) e o custo recorrente do PMOC.

Fontes: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13589.htm ; https://bvsms.saude.gov.br/bvs/saudelegis/gm/1998/prt3523_28_08_1998.html ; https://anvisalegis.datalegis.net/action/ActionDatalegis.php?acao=abrirTextoAto&link=S&tipo=RDC&numeroAto=00000886&seqAto=000&valorAno=2024&orgao=RDC%2FDC%2FANVISA%2FMS&cod_modulo=310&cod_menu=9431 ; https://abrava.com.br/wp-content/uploads/2024/08/Comunicado-de-Alteracoes-na-legislacao-brasileira-sobre-qualidade-do-ar-interno-Confira.pdf ; https://www.normas.com.br/visualizar/abnt-nbr-nm/13597/nbr17037-qualidade-do-ar-interior-em-ambientes-nao-residenciais-climatizados-artificialmente-padroes-referenciais ; https://www.produttivo.com.br/blog/nbr-17037/ ; https://www.trf2.jus.br/system/files/2026/03/sei_0695076_termo_de_referencia-ter.pdf ; https://www.normas.com.br/visualizar/abnt-nbr-nm/10612/nbr13971-sistemas-de-refrigeracao-condicionamento-de-ar-ventilacao-e-aquecimento-manutencao-programada

---

## 4. Segurança de refrigerantes e limite de carga por ambiente

### 4.1 Correção de premissa: a NBR 16655 não é a ISO 5149 brasileira
- **NBR 16655-1/-2/-3** tratam da *instalação de sistemas residenciais split e compacto até 18 kW (60.000 BTU/h)*. A Parte 1 cobre projeto e instalação, inclusive projeto e fabricação de suportes de unidade externa. A Parte 2 cobre estanqueidade, desidratação e carga. A Parte 3 é um método simplificado de carga térmica residencial (A — catálogo).
- A segurança de sistemas frigoríficos está em **NBR 16069:2018** (54 p.; confirmada em 10/2023) e na série **ABNT NBR ISO 5149** (-1:2020, -2:2022, -3:2020, -4:2026). A classificação de fluidos está na **NBR 16666:2025** (A — catálogo). A RENABRAVA 13 (set/2025) diz textualmente que *"a menor sala não ventilada que o sistema atende determina a carga máxima de fluido refrigerante"* e remete o cálculo à série NBR ISO 5149 e à NBR 16069 (B).
- **Não li o texto da NBR 16069 nem da NBR ISO 5149**, então não cito número de item nem tabela. Os valores abaixo vêm de EN 378, IEC 60335-2-40 e manuais de fabricante.

### 4.2 Limites de referência

| Fluido | Classe | LFL | Limite usado na prática | GWP (Kigali, Anexo F, AR4) | Fonte / conf. |
|---|---|---|---|---|---|
| R-410A | A1 | — | **0,44 kg/m³** (limite de toxicidade EN 378, carga total ÷ volume do menor ambiente); ASHRAE 34 RCL ≈ 0,42 kg/m³ (26 lb/1.000 ft³) | 2.088 (média de HFC-32 675 e HFC-125 3.500) | Daikin, guia de segurança (B); GWP A |
| R-32 | A2L | 0,307 kg/m³ (cerca de 14% vol.) | Inflamabilidade (IEC 60335-2-40): 75% do LFL = **230 g/m³**, mais restritivo que a toxicidade de 300 g/m³ da EN 378 | 675 | Daikin (B); RENABRAVA 13 (B); GWP A |
| R-454B | A2L | 0,296 kg/m³ `[memória — ASHRAE 34; conferir na FDS]` | Mesma lógica da IEC 60335-2-40 | ≈ 466 (68,9% HFC-32; o R-1234yf não é controlado) | C |

**Ordem de precedência (B — Daikin):** a IEC 60335-2-40, norma de produto, prevalece sobre a EN 378 nos limites de carga de produtos A2L. Para o R-410A (A1), que está fora do escopo de inflamabilidade da IEC, vale a EN 378 (0,44 kg/m³). No Brasil, a referência equivalente seria a NBR ISO 5149/NBR 16069. Não conferi se os valores são idênticos.

### 4.3 Consequências para VRF e multi-split em dormitórios (cálculos meus, C, com premissas)
- **VRF R-410A:** um dormitório de 9 m² com pé-direito de 2,6 m tem 23,4 m³, o que dá carga máxima do sistema de 0,44 × 23,4 = **10,3 kg** sem medidas adicionais. Um VRF residencial ou de hotel de 10–20 HP costuma ter de 10 a 30 kg de carga total, incluindo carga adicional de linha. No exemplo da Daikin, **13,94 kg exigem 31,7 m³, ou seja 12,7 m² de piso** (B). **Ultrapassar o limite é comum em VRF que atende quartos pequenos.** Saídas típicas: dividir o sistema em circuitos menores; abertura permanente para ambiente contíguo (soma de volumes, conforme as condições do manual); detecção de vazamento com alarme e válvulas de bloqueio; ventilação mecânica.
- **Split R-32 hi-wall:** o manual LG (MFL72153505, UL 60335-2-40) dá **"sem restrição" até 1,842 kg**, valor que corresponde a 6 m³ × LFL. Acima disso, a área mínima depende da edição da norma: para 2,0 kg, **13,03 m²** na edição 3 (2019) e **6,54 m²** na edição 4 (2022); para 2,5 kg, 16,29 m² e 8,17 m²; para 3,0 kg, 19,54 m² e 9,80 m² (A — manual de instalação). Hi-walls de 9.000 a 24.000 BTU/h têm cargas de fábrica de 0,26 a 1,0 kg (A — tabela PBE INMETRO), então **ficam abaixo de 1,84 kg salvo linhas muito longas com carga adicional.**
- **Divergência:** a fórmula M = 2,5 × LFL^(5/4) × h0 × A^(1/2), citada de forma secundária como IEC 60335-2-40 com h0 = 1,8 m para unidade de parede, dá cerca de 5,9 m² para 2,5 kg de R-32 (meu cálculo). É bem menos que os 16,29 m² e 8,17 m² da tabela LG. **Fórmula e tabela variam com a edição e com a norma usada (IEC × UL).** Use sempre a tabela do manual brasileiro do modelo. O Inmetro (Portaria 550/2026) adota a **IEC 60335-2-40:2018, ed. 6.0** nos ensaios de segurança de split até 60.000 BTU/h; prefira tabelas e gráficos feitos por essa edição; o manual LG BR multi-inverter de 03/2025 traz gráficos de "Minimum Floor Area" por edição IEC.
- **VRF R-32:** o limite é verificado por porta de derivação da caixa BS (válvulas de bloqueio isolam o trecho com vazamento). O que vale é a área da menor sala atendida por cada porta. Salas ligadas só por forro ou dutos não somam área; aberturas permanentes com Anv,mín ≥ 0,012 m² podem somar (A — Daikin VRV 5 REYA, manual em PT, seções 13.3 e 13.4).

**Impacto em levantamento:** para cada sistema VRF ou multi-split, a planilha deve registrar a carga total (fábrica + adicional por metro de linha) e a área e o volume do menor ambiente atendido. Sem isso, a análise crítica não detecta a não conformidade. Os custos de mitigação (sensores de vazamento, válvulas, alarme, venezianas de transferência) costumam não estar no orçamento.

Fontes: https://www.normas.com.br/visualizar/abnt-nbr-nm/29445/nbr16069-seguranca-em-sistemas-frigorificos ; https://www.normas.com.br/visualizar/abnt-nbr-nm/12167/abnt-nbr16655-2-instalacao-de-sistemas-residenciais-de-ar-condicionado-split-e-compacto-parte-2-procedimento-para-ensaio-de-estanqueidade-desidratacao-e-carga-de-fluido-frigorifico ; https://normas.com.br/visualizar/abnt-nbr-nm/12168/abnt-nbr16655-3-instalacao-de-sistemas-residenciais-de-ar-condicionado-split-e-compacto-parte-3-metodo-de-calculo-da-carga-termica-residencial ; https://abrava.com.br/wp-content/uploads/2026/05/RENABRAVA-13-final-set-2025.pdf ; https://www.daikin.eu/content/dam/internet-denv/catalogues_brochures/commercial/Practical_guide_to_the_relevant_safety_standards_Focus%20topic_ECPEN26-228_English.pdf ; manuais locais: `$MVC_BIBLIOTECA/hvac/C-manuais/lg-R32-wall-NA-MFL72153505-IM.txt` (seção 10), `daikin-VRV5-REYA-IM-PT.txt` (13.3/13.4), `lg-BR-PDB-multi-inverter-condensadora-202503.txt` ; GWP: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/D11666.htm (Anexo F)

---

## 5. Ambientes especiais

### 5.1 Saúde — NBR 7256 e RDC 50/2002
- **NBR 7256** (3ª edição de 08/2021 + emenda de 10/2022): requisitos mínimos de projeto e execução de tratamento de ar em EAS, inclusive isolamento de infecção por aerossóis (AII) e ambiente protegido (B — catálogo). Não confirmei valores de tabelas (trocas, pressão relativa, filtragem).
- **RDC 50/2002**, item 7.5.1 (A — texto da BVS): ambientes de conforto (administração, internação) seguem a **"NBR 6401"**, e ambientes de assepsia (cirurgia, UTI, berçário, nutrição parenteral) seguem a **NBR 7256**. A remissão à NBR 6401 está desatualizada, porque ela foi substituída pela 16401 em 2008. Na prática, aplica-se a NBR 16401 (inferência). A RDC também traz o conteúdo exigido dos projetos de climatização de EAS (estudo preliminar, básico e executivo).

### 5.2 Cozinhas profissionais — NBR 14518 + IT-38/2025 (SP)
- **NBR 14518** (catálogo: 05/2020): sistemas de ventilação para cozinhas profissionais (A — título). Não confirmei velocidades de duto nem classificação de cocção.
- **IT-38/2025 (SP)**, "Segurança contra incêndio em cozinha profissional": requisitos de segurança dos sistemas de ventilação da cocção (calor, gordura, efluentes) (A — texto da IT, só o objetivo lido).

### 5.3 Data center / CPD
- **NBR 17207:2025** (nova) é preferível à **NBR 10080:1987**, que é obsoleta (A — catálogo).

### 5.4 Acústica — NBR 10152:2017 (errata 2020) e NBR 10151
- A NBR 10152:2017 traz, na Tabela 3, valores de referência em **RLAeq, RLASmax e RLNC** para 48 ambientes. A errata de 03/2020 alinhou o texto com a NBR 10151 (B — CBIC, ArchDaily). **Valores por ambiente (dormitório, escritório) não confirmados.**
- Ruído de condensadoras para o vizinho ou o logradouro: o **COE-SP, Anexo I, item 7.1**, diz que todo equipamento mecânico deve ser instalado de forma a não transmitir ruído, vibração e temperatura acima dos regulamentos oficiais ao imóvel vizinho e ao logradouro público (A). A medição externa segue a NBR 10151:2019 (B).

### 5.5 Desempenho térmico — NBR 15575 e NBR 15220
- **NBR 15575** (habitacional): as emendas de 2021 introduziram o procedimento simplificado e a simulação com indicadores de temperatura operativa e carga térmica (B/C). Não li o texto.
- **NBR 15220-2:2022** foi revisada. A **NBR 15220-3:2005** (zoneamento) continua citada, complementada pelo **ABNT TR 15220-3-1** (classificação climática). A INI-C usa nomenclatura de zonas como "2R, 4A, 4B, 5B, 6B" (A — lista de referências da INI-C, Portaria 309/2022).
- **Regra de bolso não é norma:** "600 BTU/h por m²" ou "800 BTU/h por m²" não aparece em norma. A NBR 16655-3 (residencial) e a NBR 16401-1 (geral) definem os métodos de cálculo de carga térmica.

Fontes: https://www.normas.com.br/visualizar/abnt-nbr-nm/5659/nbr7256-tratamento-de-ar-em-estabelecimentos-assistenciais-de-saude-eas-requisitos-para-projeto-e-execucao-das-instalacoes ; https://bvsms.saude.gov.br/bvs/saudelegis/anvisa/2002/rdc0050_21_02_2002.html ; https://guiasegci.com.br/legislacoes/it-38-2025-sci-cozinha-profissional/ ; https://cbic.org.br/inovacao/2020/04/03/publicadas-as-erratas-das-normas-abnt-nbr-10151-e-abnt-nbr-10152/ ; https://www.normas.com.br/visualizar/abnt-nbr-nm/5283/nbr10152-acustica-niveis-de-pressao-sonora-em-ambientes-internos-a-edificacoes ; COE-SP: https://legislacao.prefeitura.sp.gov.br/leis/lei-16642-de-09-de-maio-de-2017

---

## 6. Componentes e instalação

### 6.1 Tubo de cobre — NBR 7541 (A — catálogo)
- **ABNT NBR 7541:2004, "Tubo de cobre sem costura para refrigeração e ar-condicionado — Requisitos"**: edições de 1982, 2001 e 2004; confirmações em 2011, 2015, 2019 e **07/2024**. A premissa do líder estava correta.
- Normas correlatas listadas na NBR 16069: NBR 11720 (conexões para brasagem), NBR 5028 (tubo capilar) e NBR 15757 (ensaios) (A — catálogo).
- **Impacto:** exija no orçamento tubo conforme NBR 7541, desidratado e tamponado, e brasagem com nitrogênio. Espessura de parede para R-410A e R-32 fica para a missão de materiais; a pressão de trabalho é alta (RENABRAVA 13).

### 6.2 Dutos
- NBR 16401-1:2024 traz o novo método de limites de vazamento, Anexo D (B). **NBR 16235:2013** cobre dutos em painéis pré-isolados (A — catálogo). A SMACNA (*HVAC Duct Construction Standards* e *HVAC Air Duct Leakage Test Manual*) é a referência internacional, citada explicitamente pela IT-13/2025 (A).

### 6.3 Isolamento térmico de linhas — INI-C, Tabela 7.13 (A — Portaria Inmetro 309/2022)
Espessura mínima para **expansão direta (split convencional e inverter)**, fluido entre 0 e 16 °C, condutividade de 0,032 a 0,040 W/(m·K) ensaiada a 20 °C:

| Diâmetro nominal | d ≤ 10 mm | 10 < d ≤ 30 mm | d > 30 mm |
|---|---|---|---|
| Espessura mínima | **9 mm** | **13 mm** | **19 mm** |

É requisito para a **classificação A do sistema de condicionamento na INI-C**. Só é obrigatório onde a ENCE for exigida (contrato, edital, edifício público ou compulsoriedade da CGIEE 4/2025). Não localizei norma ABNT específica de espessura de isolamento de linha frigorígena (lacuna). Fora desse contexto, valem o manual do fabricante e o catálogo do isolante.

### 6.4 Elétrica — NBR 5410
- **Item 9.5.3.1:** *"Todo ponto de utilização previsto para alimentar, de modo exclusivo ou virtualmente dedicado, equipamento com corrente nominal superior a 10 A deve constituir um circuito independente"* (B — O Setor Elétrico e material do IFSC reproduzem o texto). Na prática, a regra vale para quase todo ar-condicionado acima de cerca de 2,2 kW de entrada em 220 V. Mesmo abaixo de 10 A, o fabricante normalmente exige circuito exclusivo (manual).

### 6.4b Estanqueidade, vácuo e carga — NBR 16655-2:2018
Valores lidos numa cópia não oficial do texto, com erros de extração na Tabela 2 (confiança B; conferir na norma comprada). Escopo: até 18 kW.

| Etapa | Requisito | Item |
|---|---|---|
| Estanqueidade: gás | **Somente nitrogênio** | 4.8 |
| Baixa pressão | **300 kPa**, aguardar 5 min, sem queda | 4.8.1 |
| Média pressão | **1.500 kPa**, aguardar 5 min, sem queda | 4.8.2 |
| Resistência mecânica | Pressão de saturação conforme NBR 13598 (exemplo com 63 °C) | 4.8.3 |
| Microvazamento | Manter a pressão do 4.8.3 por **24 h**, registrando a temperatura ambiente e corrigindo pela variação, sem fórmula na norma | 4.8.4 |
| Teste da bomba | ≤ **0,010 kPa abs (75 µmHg)** | 4.9.2 a |
| Teste das mangueiras e interligações | **0,020 kPa abs (150 µmHg)**, estável por 5 min sem a bomba | 4.9.2 b |
| Vácuo do circuito com quebra | Até **0,60 kPa abs (4.500 µmHg)**, quebra com N₂ a 50 kPa manométrico, **repetir uma vez** | 4.9.2 d |
| Vácuo final | **0,200 kPa abs (1.500 µmHg)** com bomba ligada **por no mínimo 3 h**; fechada a bomba, ≤ **0,400 kPa abs (3.000 µmHg) em 5 min** | 4.9.2 e |
| Verificação de 24 h | Após 24 h, ≤ **0,400 kPa abs (3.000 µmHg)** | 4.9.2 g |
| Falha da bomba | Sem 150 µmHg em 5 min: trocar o óleo; persistindo, trocar a bomba | 4.9.2.1 |
| Carga | Por peso, com balança eletrônica; abrir o cilindro só com ≤ 1.500 µmHg; adicional por metro conforme o fabricante | 4.10.1–4.10.2 |
| Verificação da carga | Com válvula termostática: sub-resfriamento de 5–10 °C e superaquecimento de 8–12 °C; com capilar: retirar e recarregar por peso; VRF: autodiagnóstico do fabricante | 4.10.3 |

**Diferença em relação à prática:** o padrão de mercado (manuais e SINAPI) é 500 µm e ≤ 1.500 µm após 5 min. **A NBR 16655-2 é mais longa:** exige 3 h de bomba, uma quebra com nitrogênio e verificação de 24 h tanto da pressão quanto do vácuo. Isso tem impacto direto na composição de mão de obra e no cronograma de testes.

Fonte: https://pdfcoffee.com/abnt-nbr-16655-2-climatizaao-residencial-pdf-free.html (cópia não oficial) ; catálogo: https://www.normas.com.br/visualizar/abnt-nbr-nm/12167/abnt-nbr16655-2-instalacao-de-sistemas-residenciais-de-ar-condicionado-split-e-compacto-parte-2-procedimento-para-ensaio-de-estanqueidade-desidratacao-e-carga-de-fluido-frigorifico

### 6.5 Filtros
- A **NBR 16101** (G1–G4, M5–M6, F7–F9) "já foi descontinuada há algum tempo". O mercado migra para a **ABNT NBR ISO 16890** (ePM1, ePM2,5, ePM10, Grosso) (B — ABRAVA). A Portaria 3.523 ainda fala em "classe G1" na tomada de ar externo (A). Mantenha a equivalência na especificação: G4 corresponde a cerca de "Grosso 60–65%", sempre conforme a ficha do fabricante (C).

Fontes: https://www.normas.com.br/visualizar/abnt-nbr-nm/405/abnt-nbr7541-tubo-de-cobre-sem-costura-para-refrigeracao-e-ar-condicionado-requisitos ; https://www.osetoreletrico.com.br/?p=509 ; INI-C (Portaria Inmetro 309/2022), cópia local `$MVC_BIBLIOTECA/hvac/B-work/dl-elet/inic/inic.txt` (Tabelas 7.1 e 7.13) ; https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf

---

## 7. Eficiência energética: INMETRO, Procel, PBE Edifica

### 7.1 RAC de condicionadores de ar — Portaria Inmetro 550/2026 (substitui a 269/2021)
- **Portaria Inmetro nº 550, de 10/09/2026** (DOU de 11/09/2026, ed. 172, seção 1, p. 48; vigência na publicação), *"Aprova os Requisitos de Avaliação da Conformidade para Condicionadores de Ar — Consolidado"*. O **art. 16 revoga as Portarias Inmetro 269/2021, 179/2022, 230/2022 e 672/2025** (A — texto do DOU lido; a pista veio da Missão B).
- **Escopo (art. 3º):** janela, monobloco e **split até 17,58 kW (60.000 BTU/h)**. **Excluídos:** portáteis, **dutos e multi-split**, veiculares e com condensadora solar. Ou seja, **VRF, multi-split e dutados não têm ENCE compulsória** por este RAC. A avaliação é por Declaração do Fornecedor, com registro no Inmetro e licenciamento de importação não automático (arts. 6º a 8º).
- **Prazos (arts. 12 e 13):**
  - Fabricantes e importadores: fabricar ou importar com as classes da **Tabela A.3** (split) desde **31/12/2025**; comercializar só nesse padrão a partir de **31/12/2026**.
  - **Comércio varejista:** vender só produtos com a nova etiqueta a partir de **31/12/2027**.
- **Índices mínimos (MEPS):** a vigilância de mercado fiscaliza os índices mínimos da **Resolução CGIEE/MME nº 1, de 29/04/2022, "ou substitutiva"** (art. 9º, § único). Os valores dessa resolução não foram lidos (lacuna).
- **Segurança (Anexo I, 6.1.1.1.2.1.1):** ensaios obrigatórios pela **IEC 60335-1:2016 (ed. 5.2)** e pela **IEC 60335-2-40:2018 (ed. 6.0)**. Isso fixa a edição 6.0 da IEC 60335-2-40 como referência para splits até 60.000 BTU/h no Brasil. **Consequência:** para área mínima com R-32, use as tabelas do manual brasileiro feitas pela IEC ed. 6, não as tabelas UL norte-americanas (ver 4.3) (A/C).
- A tabela A.3 com os valores de IDRS por classe não veio no HTML do DOU, provavelmente porque está em imagem. O cabeçalho da tabela PBE (A ≥ 7,00 … F ≥ 3,50) é, muito provavelmente, essa nova régua (C).
- A métrica continua sendo o **IDRS** (ISO 16358-1:2013).
- **A régua de classe A muda em 2028:** *"Eficiência mínima para a classificação A: 5,50 IDRS, até 31/12/2027. A partir de 01/01/2028, este valor passa a ser 7,00 IDRS"* (A — INI-C, nota da Tabela 7.1, para split abaixo de 19 kW).
- A tabela PBE do INMETRO de 31/12/2025 traz no cabeçalho a escala de split **A ≥ 7,00; B ≥ 6,00; C ≥ 5,30; D ≥ 4,60; E ≥ 3,90; F ≥ 3,50**. Ainda assim, centenas de modelos com IDRS 5,50 aparecem como "A" (A — tabela; leitura minha). Interpretação: o cabeçalho já mostra a régua nova, mas os registros antigos seguem com a classificação anterior até o varejo ser obrigado a vender só produtos com a nova etiqueta, em 31/12/2027. Isso é coerente com a nota da INI-C (01/01/2028) (C). O IDRS mínimo de comercialização está na Resolução CGIEE 1/2022, não lida.
- Na mesma tabela, cerca de **84% das linhas ativas usam R-32** (1.263 de cerca de 1.511) e cerca de 16% usam R-410A (248). Não há R-454B, R-290 nem R-22 entre os splits registrados (A — contagem minha na tabela).
- **Impacto:** em obras com entrega a partir de 2028, especificar "classe A" muda de patamar (5,5 → 7,0). Isso afeta preço e disponibilidade. Escreva o IDRS mínimo em número, não a letra.

### 7.2 PBE Edifica — INI-C e INI-R (Portaria Inmetro 309/2022)
- A Portaria 309, de 06/09/2022 (vigência em 03/10/2022), consolida as INIs e revogou as portarias do RTQ-C/RTQ-R (372/2010 etc.) e a 42/2021 (A).
- **Desde 01/11/2024, ENCE de projeto nova só pelas INIs** (B — portal PBE Edifica).
- **Compulsoriedade:** a **Resolução CGIEE nº 4/2025** (publicada entre o fim de set e o início de out/2025) fixa índices mínimos de eficiência para **edificações novas residenciais, comerciais, de serviços e públicas**, com prazos escalonados por tipologia e porte do município. No RS, vale a partir de 01/01/2028. A **CGIEE nº 5/2025** (26/09/2025) trata da governança (B — portal PBE Edifica). **Não consegui o texto**: o link do gov.br/MME retornou "NotFound". Prazos para SP e SC: lacuna crítica.
- Requisitos da INI-C relevantes para HVAC (A): eficiência mínima por tipo de equipamento (Tabela 7.1; chillers na Tabela 7.6); isolamento de tubulações (Tabelas 7.11 a 7.13). Se o equipamento não atende, a classe do sistema é limitada a "B".

Fontes: https://www.in.gov.br/web/dou/-/portaria-n-550-de-10-de-setembro-de-2026-731351485 (Portaria Inmetro 550/2026) ; https://www.legisweb.com.br/legislacao/?id=485875 (Portaria 672/2025, revogada) ; https://pbeedifica.com.br/ ; https://pbeedifica.com.br/node/915 ; cópia local da Portaria 309/2022 (INI-C) em `$MVC_BIBLIOTECA/hvac/B-work/dl-elet/inic/inic.txt` ; tabela PBE INMETRO de condicionadores (31/12/2025), cópia local em `$MVC_BIBLIOTECA/hvac/B-work/dl-elet/inmetro/inmetro-cond-2025.pdf`

---

## 8. Refrigerantes — Montreal, HCFC, Kigali, CONAMA, IBAMA

### 8.1 Emenda de Kigali (A)
- **Decreto nº 11.666, de 24/08/2023** (DOU de 25/08/2023), promulga a Emenda de Kigali, com reserva ao Artigo 4. Aprovação pelo Decreto Legislativo 95/2022; ratificação depositada em 19/10/2022; **em vigor para o Brasil desde 17/01/2023**.
- O Brasil é Parte do **Artigo 5, Grupo 1**. A linha de base é a média de HFC de 2020–2022 mais 65% da linha de base de HCFC, em CO₂ equivalente.

| Período | Consumo permitido (% da linha de base) |
|---|---|
| 2024–2028 | 100% (congelamento) |
| 2029–2034 | 90% |
| 2035–2039 | 70% |
| 2040–2044 | 50% |
| 2045 em diante | 20% |

(A — texto da emenda, UNEP Ozone Secretariat.)
- **Consequência prática (C):** como a cota é em CO₂ equivalente, o R-410A (GWP 2.088) "gasta" três vezes mais cota por kg que o R-32 (675). A partir de 2029, o custo de reposição do R-410A tende a subir. **Não localizei ato federal que proíba equipamento novo com R-410A no Brasil** nem o desenho das cotas de importação de HFC do IBAMA (lacuna).

### 8.2 HCFC (R-22) — Programa Brasileiro de Eliminação dos HCFCs
- Pela imprensa setorial (B — ABRAVA, maio/2025): em 2025 houve **corte de 67,5%**, o preço do R-22 subiu cerca de 40% sobre 2024, e **"em 2030 o Brasil deixará de importar o R-22"**. O cronograma do Artigo 5 do Protocolo de Montreal (congelamento em 2013, −10% em 2015, −35% em 2020, −67,5% em 2025, −97,5% em 2030, −100% em 2040, com resíduo para serviço) é coerente, mas **não li o texto oficial do PBH** (B/C).
- **Impacto:** em retrofit de prédio existente com R-22, o projeto de substituição precisa trocar o sistema (R-32/R-410A exigem outra pressão e outro óleo) ou usar drop-in com laudo. Nunca orce "recarga de R-22" como solução de longo prazo.

### 8.3 CONAMA 267/2000 e IBAMA
- CONAMA 267/2000: proibição do uso de CFCs e regras de recolhimento `[SEM FONTE lida nesta pesquisa — memória; conferir no portal CONAMA]`.
- IBAMA: quem importa, comercializa ou utiliza substâncias controladas deve ter **Cadastro Técnico Federal (CTF/APP)** (B — RENABRAVA 13 cita o CTF/APP). Instruções normativas específicas: não verificadas.
- Recolhimento, reciclagem e regeneração: **NBR 15960:2021** (3R) (A — catálogo). Detecção de vazamento em refrigeração comercial: NBR 16186:2024 (A — catálogo).

### 8.4 Escolha R-410A × R-32 × R-454B em 2026 (síntese, B/C)
- **Split residencial:** o R-32 domina o registro INMETRO (cerca de 84%). Está abaixo de 1,84 kg na maioria dos hi-walls, sem restrição de área. Exige ferramental A2L (bomba de vácuo e recolhedora) e treinamento (RENABRAVA 13). **O R-32 não é drop-in para sistemas de R-410A** (RENABRAVA 13, item 4.3.4).
- **VRF:** o R-410A ainda tem a maior oferta. O R-32 VRF já existe (por exemplo, Daikin VRV 5) com mitigação de fábrica. Para R-454B não achei registro no PBE de split.
- **Critério de análise crítica:** em empreendimento com vida útil de 20 a 30 anos, um projeto novo com R-410A carrega risco de custo de manutenção pós-2029. Isso é argumento de engenharia de valor e de risco, não exigência legal.

Fontes: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/D11666.htm ; https://ozone.unep.org/treaties/montreal-protocol/amendments/kigali-amendment-2016-amendment-montreal-protocol-agreed ; https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf ; https://abrava.com.br/wp-content/uploads/2026/05/RENABRAVA-13-final-set-2025.pdf

---

## 9. Normas Regulamentadoras (MTE)

- **NR-13** (texto consolidado de 2023; última alteração pela Portaria MTP 4.219/2022) (A):
  - 13.2.1(b): aplica-se a vaso com **P·V > 8** (P em kPa, V em m³).
  - 13.2.2: exclui (c) vasos de sistemas auxiliares de pacote de máquinas e (f) vasos com **diâmetro interno abaixo de 150 mm**.
  - O **"Perguntas e Respostas" oficial da NR-13** diz que a exclusão de "pacote de máquinas" vale só para sistemas auxiliares. *"Condensadores e evaporadores integrantes de sistemas de resfriamento ('chiller')"* devem ser enquadrados no 13.2.1.
  - **Impacto:** chiller com casco acima de 150 mm e P·V > 8 entra na NR-13. Exige prontuário, placa, inspeção periódica por PLH e categoria do vaso. Orce o primeiro "laudo NR-13 / inspeção de segurança inicial" e cite também a NBR 13598:2025.
- **NR-15, Anexo 11:** limite de tolerância do **monóxido de carbono de 39 ppm** (até 48 h por semana) (A). É coerente com os 40 ppm de acionamento da IN 10/CBMSC para garagens.
- **NR-35** (trabalho acima de 2 m) entra em condensadora em fachada ou varanda técnica sem guarda-corpo. **NR-10** entra em quadros e alimentação (B/C — não li os textos nesta pesquisa).

Fontes: https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-13-atualizada-2023-b.pdf ; https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/perguntas-e-respostas-nr13_2023_04_28.pdf ; https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/norma-regulamentadora-no-15-nr-15

---

## 10. Pressurização de escadas e controle de fumaça

### 10.1 ABNT NBR 14880:2014
Saídas de emergência em edifícios — escada de segurança — controle de fumaça por pressurização. Edição de 01/2014, confirmada em 11/2018 e 11/2023 (A — catálogo). Conceitos, princípios, parâmetros de projeto e checklist de testes (B). **Em SC é obrigatória** (IN 9, art. 93, § 2º). Em SP, a IT-13/2025 tem regras próprias.

### 10.2 São Paulo — Decreto 69.118/2024, IT-11/2025, IT-13/2025 e IT-15/2025
- O **Decreto 69.118, de 09/12/2024**, revogou o 63.911/2018. A **Portaria CCB-003/800/2025** (DOE de 20/03/2025, vigência na publicação) substituiu as ITs de 2019/2020 (A — texto da portaria via Guia SegCI).

**Quando é exigido (IT-11/2025, Tabela 3, Anexo C)** (A/B — reprodução da IT):

| Ocupação | 12 < H ≤ 30 m | H > 30 m |
|---|---|---|
| A-2 residencial multifamiliar | EP | **PF** (nota 1: com pavimento ≤ 750 m² e H até 50 m, admite EP) |
| B hospedagem | EP | PF |
| C-1 comercial | EP | PF |
| D serviço profissional | EP | PF |
| G-1/G-2 garagem | EP | EP |
| H-2/H-3 saúde | PF | PF |

- **Item 4.7.12:** escada pressurizada "pode sempre substituir" a EP e a PF, desde que atenda à IT-13. A PF clássica usa antecâmara com dutos de ventilação natural DE/DS (4.7.10.2–4.7.10.3: aberturas de 0,84 m², DS = 0,105 × n, mínimo 0,84 m²). **A pressurização é uma alternativa, não obrigação geral.** Ela vira obrigatória, por exemplo, em subsolo onde a altura ascendente exija escada protegida (nota k).
- **Decreto 57.776/2017 (COE-SP), 6.E.3:** em andares enterrados exclusivamente de estacionamento, dispensa-se a antecâmara de acesso à escada PF (A).

**Parâmetros da IT-13/2025** (A — PDF oficial lido para os números principais; demais itens via reprodução integral):

| Parâmetro | Valor | Item |
|---|---|---|
| Pressão (1 estágio) | 50 Pa | 4.1.5 / Anexo A, Tab. 1 |
| Pressão (2 estágios) | 15 Pa normal / 50 Pa emergência (2 estágios recomendados, 4.1.2.1.3) | Anexo A |
| Pressão máxima, todas as PCF fechadas | 60 Pa | 4.1.5.1 |
| Velocidade nas PCF abertas | ≥ 1,0 m/s | 4.1.6.4 |
| Portas abertas consideradas | Residencial ≤ 80 m: **1**; > 80 m: 2. Demais ocupações em geral: 2 (serviço profissional ≤ 21 m: 1) | Anexo B |
| Vazão | Q = 0,827·A·ΔP^(1/N); Q_T = maior entre frestas fechadas e portas abertas a 1 m/s; **fator de segurança ×1,4 (duto metálico) ou ×1,5 (alvenaria ou misto)** | 4.1.6, 4.1.6.6 |
| Velocidade em duto | Captação ≤ 8 m/s; distribuição ≤ 10 m/s (alvenaria ou drywall) e ≤ 15 m/s (chapa) | 4.1.5.3 |
| Motogerador (autonomia 4 h) | Não exigido: residencial ≤ 80 m e serviço profissional com pavimento < 750 m². Exigido nos demais casos | Anexo B, notas 2 e 5 |
| Ventilador em duplicata | Dispensado: residencial ≤ 80 m, escritório ≤ 60 m, escola ≤ 30 m (ou 2 grupos de 50% de vazão e 100% de pressão) | 4.3.1 c |
| Antecâmara de segurança | Residencial ≥ 120 m; demais ocupações ≥ 90 m | 4.1.6.8 / nota 6 |
| Dutos | Chapa com costura lacrada (SMACNA); TRRF de 2 h se aparentes; **sem registro corta-fogo** na rede; ruído ≤ 85 dB(A) na escada vazia | 4.3.3 |
| Casa de máquinas | Compartimento de 2 h, acesso por **P-90**; em subsolo, antecâmara + porta estanque | 4.2.5 |
| Tomada de ar | 2,5 m das aberturas laterais (5 m se abaixo do piso de descarga), 2 m abaixo de outras aberturas; não pode compartilhar com extração de fumaça de subsolo | 4.3.2 |
| Escape de ar | Em 2 faces, ≥ 15% da vazão de uma PCF aberta, por pavimento | 4.3.8 |
| Acionamento | Detecção de fumaça no hall e nos corredores, sem depender do alarme sonoro; manual complementar; parada só manual | 4.3.7 |
| **Interface com HVAC** | **Sistemas de ventilação e ar-condicionado devem ser desligados imediatamente na emergência, com o mesmo comando que aciona a pressurização** | 4.2.4 b, d |
| Comissionamento | Medir ΔP com todas as portas fechadas e velocidade nas portas abertas (média de 12 pontos, AMCA 203); teste de fumaça não basta; laudo + ART | 4.5 |

- Exemplo de ordem de grandeza (Anexo F da IT): edifício com 17 PCF, Q_TS = **5,26 m³/s (cerca de 18.900 m³/h)** (A).
- **IT-15/2025** (9 partes) cobre controle de fumaça natural e mecânico, rotas horizontais, átrios e subsolos (Parte 9). Garagens: ver seção 11.

### 10.3 Santa Catarina — IN 9/CBMSC (2024) e IN 10/CBMSC (2024)
- **IN 9 — Saídas de emergência** (Separata ao BOECBM nº 01, de 25/04/2024; vigente a partir de 24/04/2024) (A — PDF do CBMSC).
- **Tabela 6 (Anexo A), residencial A-2:** H ≤ 12 m ECM; 12–21 m **EPT**; 21–30 m **EEE** (enclausurada com exaustão); 30–75 m **EEV** (enclausurada com ventilação: antecâmara ventilada por dutos de extração de fumaça e de entrada de ar, P-90 na antecâmara); **H > 75 m: EPF ×2** (2 escadas a partir de 100 m; nota 2 admite substituir uma EPF por elevador de emergência ou reduto, dentro de limites). A **EPF** pode ser pressurizada, enclausurada com ventilação para o exterior ou aberta externa (art. 65). Para comercial C-1/C-2, D e B, EPF a partir de 30–75 m conforme a tabela; várias notas admitem 2 EEV no lugar de 1 EPF até 45–50 m.
- **Subsolos (nota geral b):** a escada deve ser protegida com P-90. Com profundidade acima de 12 m e ocupação diferente de garagem G-1/G-2, a escada deve ser pressurizada.

**Escada pressurizada — requisitos da IN 9, arts. 92 a 111** (A):

| Parâmetro | SC (IN 9) |
|---|---|
| Configuração de vazão | 2 portas da escada + 2 da antecâmara abertas (pavimento sinistrado e o de baixo), térreo aberto, porta do elevador de emergência aberta, smoke vents abertas; **≥ 1,0 m/s** nas portas das antecâmaras |
| Pressões | Escada **50 Pa**; **antecâmara 45 Pa**; máximo **60 Pa**; força na maçaneta ≤ **100 N** |
| Dois estágios | 15 Pa contínuo / 50 Pa emergência (art. 101) |
| Portas | **P-90** na escada e na antecâmara, em todos os pavimentos |
| Antecâmara | **Obrigatória e pressurizada em todos os pavimentos** (4 arranjos admitidos, art. 94, V) |
| TRRF | **180 min** na caixa, antecâmara, estrutura e casa de máquinas; **90 min** em dutos de tomada e distribuição, smoke vents, dutos de exaustão, extratores e dampers |
| Autonomia | **3 h** |
| Energia | **Motogerador obrigatório** com partida automática (art. 102, § 3º) |
| Ventiladores | **Sempre 2** (principal + reserva, mesma capacidade), comutação automática, sensor de fluxo em cada um, **inversor com função "fire mode"** |
| Gradiente de pressão | Obrigatório: smoke vents em 2 fachadas no corredor ou dutos de extração e introdução de ar (arts. 110–111) |
| Tomada de ar | Até 1 pavimento acima do térreo; 5 m das aberturas na horizontal (2,5 m se sanitário); 2 m na vertical; ou ortogonal à fachada com muros de 2 m (art. 96) |
| Dutos | Tomada ≤ 8 m/s; distribuição ≤ 10 m/s; proporção ≤ 1:4; grelha a cada 2 pavimentos, no térreo e no topo (arts. 97 e 98) |
| Alívio | Damper de sobrepressão; **2 dampers em faces distintas** se expostos a vento (art. 99) |
| Casa de máquinas | Exclusiva; porta hermética; 2 detectores (teto + duto de tomada) que desligam a pressurização (art. 100) |
| Detecção/alarme | Central **analógica endereçável** (art. 103); acionamento por detector nos corredores **e dentro das unidades autônomas, junto à porta de entrada** (art. 108, I) |
| Monitoramento | Central unificada com estados, falhas, posição de smoke vents e dampers, comandos ON/AUTO/OFF para usuário e bombeiro, registro de 60 dias (arts. 104–106) |
| Testes periódicos | 2 estágios: 1 por semana em emergência; estágio único: **3 por dia** (art. 102) |
| Norma | **NBR 14880 obrigatória**, além da IN (art. 93, § 2º) |

- **IN 10 — Sistema de controle de fumaça** (vigente desde 24/04/2024) (A): projeto preferencialmente pela **NBR 16983**; aceita NFPA 92, BS EN 12101 e IT 246; usa como referência a IT-15/2019 de SP. Isenção para edifícios verticais com caminhamento ≤ 10 m até a escada e unidades < 300 m² com divisórias de 60 min (art. 6º; para A-2, regras específicas no § 1º). Para A-2, o controle de fumaça é exigido em **átrios com mais de 6 m** e corredores ligados a eles (Anexo A). Subsolos de estacionamento exigem só renovação de ar (art. 21, § único).

Fontes: https://www.fef.unicamp.br/wp-content/uploads/sites/70/2026/03/Decreto-69.118_24-Institui-o-regulamento-de-Seguranca-Contra-Incendios-das-edificacoes-e-areas-de-risco-no-Estado-de-Sao-Paulo.pdf ; https://guiasegci.com.br/legislacoes/portaria-ccb-003-800-2025-instrucoes-tecnicas-relativas-ao-decreto-69-118/ ; https://guiasegci.com.br/legislacoes/it-11-2025-saidas-de-emergencia/ ; https://guiasegci.com.br/legislacoes/it-13-2025-pressurizacao-de-escada-de-seguranca/ ; PDF oficial da IT-13/2025 (cópia local `$MVC_BIBLIOTECA/hvac/B-work/dl-vent/it13sp_2025.pdf`) ; https://documentoscbmsc.cbm.sc.gov.br/uploads/cb297905e20e7b97dd6488780ff316f1.pdf (IN 9/2024) ; https://documentoscbmsc.cbm.sc.gov.br/uploads/97cb41f97c62a9963e68adc3b324857c.pdf (IN 10/2024) ; https://normas.com.br/visualizar/abnt-nbr-nm/22284/abnt-nbr14880-saidas-de-emergencia-em-edificios-escada-de-seguranca-controle-de-fumaca-por-pressurizacao ; https://www.din.de/de/wdc-beuth:din21:361192693

---

## 11. Garagens — ventilação e exaustão

**Não localizei NBR específica de ventilação mecânica de garagem** (B; a NBR 17175:2024 é de túneis e a NBR 16983 é de controle de fumaça). A regra vem do código de obras ou do corpo de bombeiros, e a ASHRAE serve de referência.

| Fonte | Regra | Conf. |
|---|---|---|
| **SP — IT-15/2025, Parte 9, item 18.2** | Subsolo exclusivo de estacionamento: ventilação e exaustão permanentes **conforme o Código de Obras**; sem regra municipal, aberturas naturais ≥ **0,006 × volume** do compartimento, em extremidades opostas (18.2.2); portões vazados contam (18.2.3); ventilação mecânica alternativa de **5 trocas por hora, contínua**, sem depender de detecção (18.2.4). Controle de fumaça em subsolo (18.3): extração natural ≥ 1/40 da área ou mecânica ≥ **10 trocas por hora** acionada por detecção, quando exigido pela Tabela 7 do Decreto | B (reprodução da IT) |
| **COE-SP (Lei 16.642/2017 e Decreto 57.776/2017)** | **Não encontrei regra explícita** de ventilação mecânica de garagem nem de banheiro sem janela. O item 5.3 diz "observadas as normas pertinentes"; o 5.A.6 do decreto exige conforto térmico e acústico e proteção contra umidade. Logo, vale o fallback da IT-15, P9 | A (anexos lidos) |
| **SC — IN 10/CBMSC, art. 24** | Garagens e estacionamentos, inclusive em subsolo: pelo **Código de Obras**, se houver regra; senão, ventilação natural ou mecânica. **§ 1º:** mecânica ligada a **sensores de CO que acionam a ≥ 40 ppm**. **§ 2º:** se o limiar não for atingido, ligar **a cada 3 h por 15 min, das 7h às 20h**. **§ 3º:** garagem residencial sem ventilação natural adequada: **300 m³/h por veículo**, contando todas as vagas. **§ 4º:** garagem comercial: **8.000 m³/h por veículo em operação**, adotando 5% das vagas por pavimento, arredondando para cima. **§ 5º:** trocas por hora ou vazão no memorial e no PPCI | A |
| **Florianópolis — LC 786/2026** | Sem regra de garagem; o RT dimensiona "conforme normas técnicas vigentes". Portanto, vale a IN 10, art. 24, §§ 3º–4º (inferência minha) | A (texto) / C (conclusão) |
| ASHRAE 62.1-2022, tabela de exaustão mínima | Garagem: **3,7 L/s·m²** (0,75 cfm/ft²), dispensada se 2 ou mais lados forem ≥ 50% abertos | A (cópia da norma baixada) |
| NR-15, Anexo 11 | CO: 39 ppm (limite de tolerância ocupacional) | A |

**Comparação de ordem de grandeza (cálculo meu, C).** Garagem residencial com 100 vagas, cerca de 25 m² brutos por vaga (2.500 m²) e pé-direito de 2,7 m:
- SC (300 m³/h por vaga): **30.000 m³/h**.
- SP (5 trocas por hora × 6.750 m³): **33.750 m³/h**.
- ASHRAE (3,7 L/s·m² × 2.500 m²): **33.300 m³/h**.

As três regras convergem para cerca de 30–34 mil m³/h. Já uma **garagem comercial em SC** com 100 vagas por pavimento dá 5 veículos × 8.000 = **40.000 m³/h por pavimento**, contado por pavimento e não pelo total.

**Impacto:** garagem sem ventilação natural comprovada no PPCI vira item grande de orçamento: ventiladores, poços ou dutos, sensores de CO, quadro com temporizador, energia. A análise crítica deve conferir se a área de abertura natural (0,006 × volume em SP) foi realmente atendida antes de aceitar "ventilação natural".

Fontes: https://guiasegci.com.br/legislacoes/it-15-2025-controle-de-fumaca-parte-9/ ; https://documentoscbmsc.cbm.sc.gov.br/uploads/97cb41f97c62a9963e68adc3b324857c.pdf ; https://legislacao.prefeitura.sp.gov.br/leis/decreto-57776-de-07-de-julho-de-2017 ; ASHRAE 62.1-2022 (cópia local `$MVC_BIBLIOTECA/hvac/B-work/dl-vent/ashrae/621x.txt`) ; NR-15 (link na seção 9)

---

## 12. Códigos municipais

### 12.1 São Paulo — Lei 16.642/2017 (COE) e Decreto 57.776/2017 (A — anexos oficiais lidos)
- O COE de 2017 é **enxuto e baseado em normas**: um § 1º (localizado após o art. 11 no texto consolidado; número exato do artigo não conferido) manda o projeto observar o Anexo I e "as normas pertinentes". Não há tabelas de ventilação mecânica.
- **Anexo I, 5.1:** afastamento lateral e de fundo A = (H − 6)/10, mínimo de 3 m, para edificação, **instalação ou equipamento** acima de 10 m. Em tese, isso alcança condensadoras em altura. **5.3:** aeração e insolação "observadas as normas pertinentes".
- **Anexo I, 7.1:** equipamento mecânico não pode transmitir ruído, vibração e **temperatura** ao vizinho ou ao logradouro acima dos regulamentos. É o fundamento para recusar descarga de ar quente de condensadora sobre o vizinho ou o passeio (A).
- **Decreto 57.776, Anexo IV, Tabela 1:** casas de máquinas e **"centrais de ar condicionado isoladas"** podem avançar sobre recuos da LPUOS, mas não sobre o passeio (A).
- Banheiro sem janela e exaustão: não encontrei regra no COE; vale a norma técnica de ventilação (fica com a missão de ventilação).
- O COE teve alteração pela Lei 18.386/2026 (acresce item 9.4, sobre instalações sanitárias) (A — página da lei).

### 12.2 Florianópolis — LC nº 786, de 24/03/2026 (A — texto via LegisWeb)
- **Novo Código de Obras.** O art. 132 **revoga a LC 60/2000 e a LC 707/2021**. O art. 129 dá transição: projetos protocolados antes da vigência podem seguir integralmente a LC 60/2000.
- **Código de responsabilidade técnica:** o RT deve "definir e dimensionar as soluções relativas às fundações, estruturas, vedações, **ventilação**, iluminação… em conformidade com as normas técnicas vigentes" (art. 115, § 3º — localização do artigo inferida pela ordem do texto). Não há tabelas de ventilação, garagem ou condensadoras. Regulamentação complementar fica para decreto e instruções normativas (art. 128).
- A LC 60/2000, revogada, tinha regras de ar-condicionado (ver 12.3).
- O art. 121 prevê parâmetros de sustentabilidade (por exemplo, "sistemas passivos de climatização" e "índices mínimos de desempenho energético") para empreendimentos de maior porte, verificados por ficha técnica autodeclaratória e ainda dependentes de regulamentação.

### 12.3 São José e Palhoça
- **Não consegui acessar** os códigos de obras: leismunicipais.com.br bloqueia por Cloudflare. Lacuna.
- A IN 10/CBMSC, art. 24, se aplica aos três municípios na falta de regra municipal de garagem.
- **Referência histórica** útil para projetos protocolados sob a LC 60/2000 de Florianópolis (A — texto revogado):
  - Art. 231: instalações de ar-condicionado "deverão obedecer às normas da ABNT".
  - Art. 232: em edificação no alinhamento, aparelho a **2,20 m acima do passeio** e coleta de condensado ligada à rede.
  - Saliências para contorno de aparelhos de até 0,70 m, individuais, até 1,00 × 1,00 m, a 1,50 m das divisas.

Fontes: https://legislacao.prefeitura.sp.gov.br/leis/lei-16642-de-09-de-maio-de-2017 (Anexos I–III em PDF na página) ; https://legislacao.prefeitura.sp.gov.br/leis/decreto-57776-de-07-de-julho-de-2017 (anexo D57776_2017_anexos.pdf) ; Florianópolis LC 786/2026 e LC 60/2000 via LegisWeb (cópias locais `$MVC_BIBLIOTECA/hvac/B-work/dl-vent/fln/lc786.html` e `lc60.html`)

---

## 13. Comissionamento e TAB

- **NBR 16401-1:2024:** seção explícita de comissionamento, com documentos de entrega e placa de operação (4.7) (B — ABRAVA).
- **NBR 17168:2024**, "Medição de sistemas de ventilação — Desempenho em campo": base normativa brasileira para medições de vazão e pressão em campo, útil para especificar o TAB (A — título no catálogo; conteúdo não lido).
- **ASHRAE Guideline 0** (*The Commissioning Process*) e **ASHRAE Standard 202** (*Commissioning Process for Buildings and Systems*) são as referências internacionais de processo: OPR, BOD, plano, verificação, relatório (B — edições vigentes não confirmadas). Para medição e balanceamento: ASHRAE 111, NEBB e AABC (C).
- **Pressurização:** a IT-13/2025, item 4.5, exige **comissionamento com medição**: ΔP com portas fechadas, velocidade com portas abertas, laudo + ART, modelos de relatório nos Anexos G e H. A **IN 9/CBMSC**, art. 102, exige testes periódicos semanais ou 3 por dia. A **IN 10/CBMSC** tem Anexo B (comissionamento) e Anexo C (inspeção) do controle de fumaça (A).
- **Impacto em orçamento:** TAB, comissionamento e laudos são itens separados de serviço. Somem quando o orçamento é feito só por "material + mão de obra de montagem".

Fontes: https://abrava.com.br/wp-content/uploads/2025/05/Maio-de-2025.pdf ; catálogo CB-055 (NBR 17168) ; IT-13/2025 e IN 9/IN 10 (links na seção 10)

---

## 14. Qual norma rege o quê — por sistema ou ambiente

| Sistema / ambiente | Projeto e dimensionamento | QAI / renovação | Segurança | Execução / material | Operação | Bombeiros SP / SC |
|---|---|---|---|---|---|---|
| Split hi-wall residencial (dormitório, sala) | NBR 16655-3 (carga); NBR 16655-1 (projeto, suporte) | Não se aplica PMOC à unidade privativa (C) | IEC 60335-2-40 via manual (R-32 > 1,84 kg) | NBR 16655-2 (vácuo, estanqueidade); NBR 7541; NBR 5410 9.5.3.1; manual | — | — |
| Infraestrutura seca (espera) | Manual do fabricante (linhas, dreno); NBR 16655-1 | — | — | NBR 7541; isolamento (INI-C Tab. 7.13 se houver ENCE) | — | — |
| Condensadora em varanda técnica ou fachada | Manual (afastamentos, recirculação); COE-SP 5.1 e 7.1 | — | NR-35 na instalação | NBR 16655-1 (suportes) | — | — |
| Áreas comuns climatizadas (salão, academia) | NBR 16401-1/-2:2024 | **Portaria 3.523 (27 m³/h por pessoa)**; NBR 16401-3:2008 (provisória); NBR 17037 | — | NBR 15848 | **Lei 13.589 (PMOC)**; NBR 13971 | Desligamento do HVAC na emergência (SP IT-13 4.2.4) |
| Comercial VRF / dutos / AHU | NBR 16401-1/-2:2024; NBR 16401-3:2008 | Portaria 3.523; NBR 17037; ISO 16890 | NBR 16069; NBR ISO 5149; NBR 16666 (carga ÷ menor sala) | Dutos: NBR 16401-1 + SMACNA; NBR 16235 | PMOC; NBR 13971; NBR 14679 | Interligação com alarme |
| Chiller / água gelada | NBR 16401-1; PBE Edifica (COP) | — | **NR-13** (condensador e evaporador); NBR 13598:2025; NBR 16069 | — | PMOC | — |
| Saúde (EAS) | **NBR 7256** + RDC 50/2002 | NBR 7256 | — | — | PMOC (art. 1º, § 1º) | IT-11 H-2/H-3 |
| Cozinha profissional | **NBR 14518** | — | **IT-38/2025 (SP)** | — | Limpeza de dutos | IT-38 |
| Data center / CPD | **NBR 17207:2025** | — | — | — | — | — |
| Garagem | Sem NBR; código de obras | — | NR-15 (CO 39 ppm) | — | Sensor de CO | SP IT-15 P9 18.2 / SC IN 10 art. 24 |
| Escada pressurizada | NBR 14880 | — | — | Dutos SMACNA | Testes periódicos | SP IT-11 + IT-13/2025 / SC IN 9 arts. 92–111 + NBR 14880 |
| Controle de fumaça (átrio, subsolo, rotas) | NBR 16983 | — | — | — | Anexo C (inspeção) | SP IT-15/2025 / SC IN 10 |
| Desempenho térmico habitacional | NBR 15575; NBR 15220 | — | — | — | — | — |
| Eficiência (ENCE) | INI-C / INI-R (Portaria 309/2022); CGIEE 4/2025 | — | — | Equipamento: Portaria Inmetro 550/2026 (IDRS); MEPS: Resolução CGIEE 1/2022 | — | — |
| Acústica | NBR 10152 (interno); NBR 10151 (externo); COE-SP 7.1 | — | — | — | — | — |

---

## 15. SP × SC — exigências de bombeiro relevantes para HVAC

| Tema | São Paulo (Decreto 69.118/2024; ITs 2025) | Santa Catarina (NSCI; IN 9 e IN 10 de 2024) |
|---|---|---|
| Escada exigida, residencial A-2 | > 30 m: PF (EP até 50 m se pavimento ≤ 750 m²) | 21–30 m EEE; 30–75 m EEV; > 75 m EPF ×2 (2 escadas a partir de 100 m) |
| A pressurização é obrigatória? | Não por si: PF pode ser por antecâmara ventilada (DE/DS); pressurizada "pode sempre substituir" (4.7.12) | Só quando se adota EPF pressurizada; EPF também pode ser "enclausurada com ventilação para o exterior" ou aberta externa |
| ΔP | 50 Pa (ou 15/50 Pa); máx. 60 Pa | Escada 50 Pa + **antecâmara 45 Pa**; máx. 60 Pa; ≤ 100 N na porta |
| Velocidade na porta | ≥ 1 m/s | ≥ 1 m/s nas portas das antecâmaras |
| Portas abertas no cálculo | Residencial ≤ 80 m: 1; demais em geral: 2 | Configuração fixa: 2 pavimentos (escada + antecâmara), térreo, elevador de emergência e smoke vents |
| Antecâmara | Só residencial ≥ 120 m / demais ≥ 90 m | **Sempre**, pressurizada |
| PCF | P-90 na casa de máquinas; escada conforme IT-11 | **P-90 na escada e na antecâmara** |
| TRRF | Dutos 2 h; casa de máquinas 2 h | **Caixa e estrutura 180 min**; dutos, smoke vents e extratores 90 min |
| Motogerador | Dispensado no residencial ≤ 80 m (exige alimentação independente); 4 h nos demais | **Sempre**; autonomia 3 h |
| Ventilador reserva | Dispensado no residencial ≤ 80 m, escritório ≤ 60 m, escola ≤ 30 m | **Sempre** (principal + reserva), sensor de fluxo e VFD com "fire mode" |
| Escape / gradiente | Escape em 2 faces (≥ 15% da vazão de 1 porta) | **Gradiente obrigatório**: smoke vents em 2 fachadas no corredor ou dutos de extração e introdução |
| Detecção | Hall e corredores | Corredores **e dentro de cada unidade, junto à porta**; central analógica |
| Monitoramento | Acionadores na central, portaria e casa de máquinas | Central unificada com estados, falhas e registro de 60 dias |
| Testes periódicos | Semanais dos sistemas de emergência; ΔP anual | Semanal (2 estágios) ou 3 por dia (estágio único) |
| Norma ABNT | IT própria (NBR 14880 como referência bibliográfica) | **NBR 14880 obrigatória** |
| Garagem | COE silencioso → IT-15 P9: 0,006 × V natural ou 5 trocas por hora contínuas | IN 10 art. 24: 300 m³/h por vaga (residencial), 8.000 m³/h por veículo em operação (comercial), CO a 40 ppm, temporização |
| Controle de fumaça | IT-15/2025 (9 partes) | IN 10 (NBR 16983 preferencial); A-2 só em átrio acima de 6 m |
| HVAC na emergência | Desligar ventilação e ar-condicionado com o mesmo sinal da pressurização (IT-13 4.2.4) | Compatibilizar sistemas (IN 9 art. 92 § 4º; IN 10 art. 10). Desligamento explícito do HVAC não localizado |

**Leitura para custo (C):** num residencial de 30 a 75 m, SC pede EEV (dutos naturais), e a pressurização é opcional. Acima de 75 m, a EPF pressurizada catarinense soma itens que o projetista acostumado a SP costuma esquecer: pressurização da antecâmara, smoke vents ou extração por pavimento, motogerador, ventilador reserva, VFD com fire mode, central unificada, detector por apartamento, TRRF de 180 min.

---

## 16. Lacunas e incertezas

1. **NBR 16401-3:** status pós-cancelamento (06/2025) e eventual nova consulta nacional em 2026 não confirmados. Os valores F_p/F_a da Tabela 1 e a Tabela 5 de filtros (edição 2008) vêm de **cópia OCR não oficial**, com células desalinhadas (confiança B; conferir na norma comprada).
2. **NBR 17037:** valores além de CO₂, PM, temperatura, UR e velocidade (fungos, I/E, formaldeído, TVOC) não confirmados. Também não sei se a edição de 10/2024, com errata, alterou valores.
3. **Taxa de 27 m³/h por pessoa:** com a RE 09 revogada, ela se apoia só na Portaria 3.523/1998. Não confirmei se a portaria foi revogada ou consolidada em ato posterior do MS. Não há regulamentação da Lei 13.589 localizada.
4. **NBR 16069 / NBR ISO 5149:** os limites práticos por fluido no texto ABNT não foram lidos. Usei EN 378, IEC 60335-2-40 e manuais. O LFL do R-454B veio de memória. A fórmula de área mínima diverge entre edições IEC e UL.
5. **INMETRO:** a Portaria 550/2026 (que revogou a 269/2021) foi lida, com prazos e exigência da IEC 60335-2-40 ed. 6.0. Ficaram sem leitura os valores da Tabela A.3 (classes de IDRS para split), que estão em imagem no DOU, e os índices mínimos da Resolução CGIEE/MME 1/2022.
6. **Resolução CGIEE 4/2025** (compulsoriedade do PBE Edifica): prazos e classes mínimas por tipologia e município não obtidos; o link do MME estava quebrado.
7. **Kigali no Brasil:** desenho de cotas de importação de HFC (IBAMA) e eventual restrição a R-410A em equipamento novo não localizados. CONAMA 267/2000 e INs do IBAMA não lidas.
8. **Códigos de obras de São José e Palhoça:** não acessados. O de Florianópolis foi lido (LC 786/2026), mas pode ganhar regulamentação por decreto.
9. **SP:** a Tabela 7 do Decreto 69.118/2024 (quando o controle de fumaça é exigido em subsolo ou residencial) não foi lida. Itens da IT-15 Parte 9 vieram de reprodução.
10. **NBR 7256, NBR 14518, NBR 10152, NBR 15575:** conteúdo numérico não confirmado. A edição exata da NBR 14518 (2019 × 2020) aparece como 05/2020 no catálogo.
11. Comissionamento: edições vigentes de ASHRAE Guideline 0 e Std 202 não confirmadas.

---

## 17. O que um levantador ou analista de projeto erra aqui

1. **Citar a NBR 16401-3:2024** em memorial ou laudo: ela foi cancelada em 06/2025. O correto é "2008, por recomendação do CB-055". Atenção: até o **Caderno Técnico SINAPI "Instalações de Ar Condicionado" (aferido em 06/2026, p. 10)** lista a "NBR 16401 Parte 3, 2024" (A — caderno lido). Não copie a lista de referências do SINAPI para o laudo sem conferir a vigência. Ao contrário, citar NBR 16401-1/-2 de 2008 também está errado: as vigentes são de 2024.
2. **Dimensionar ar externo só pela NBR 16401-3**, esquecendo os **27 m³/h por pessoa da Portaria 3.523**. Em escritório e área comum, a portaria costuma governar e subdimensiona a renovação se ignorada. E esquecer que a NBR 16401-1:2024 manda usar a mais restritiva.
3. **Achar que o PMOC só vale acima de 60.000 BTU/h.** A Lei 13.589 não tem limiar; os 5 TR são para exigir responsável técnico.
4. **Citar a RE 09/2003 como vigente** (revogada em 07/2024) ou o Decreto 63.911/2018 e as ITs 2019 de SP (substituídos em 2024/2025).
5. **Confundir a NBR 16655 com norma de segurança de refrigerante.** Ela é de instalação residencial (≤ 18 kW). Segurança é NBR 16069 + NBR ISO 5149 + IEC 60335-2-40 via manual.
6. **Não checar carga de refrigerante contra o menor ambiente** em VRF ou multi-split. Dormitório de 7 a 10 m² num VRF de R-410A de 15 a 30 kg é não conformidade típica (0,44 kg/m³). Mitigação (detecção, válvulas, transferência) quase nunca está orçada. No R-32, acima de 1,84 kg passa a valer área mínima.
7. **Orçar "classe A" sem número.** A régua de split muda de 5,5 para 7,0 IDRS em 2028. Especifique o IDRS mínimo.
8. **Especificar R-22** em retrofit ou aceitar "recarga" como solução: a importação acaba em 2030 (corte de 67,5% em 2025). Tratar R-410A como sem risco em projeto novo de longa vida útil ignora o congelamento do Kigali (2024) e o −10% de 2029.
9. **Esquecer a NR-13 em chiller:** condensador e evaporador entram (Q&A oficial). Faltam prontuário, inspeção inicial e PLH no orçamento.
10. **Copiar o padrão de pressurização de SP para obra em SC.** SC exige antecâmara pressurizada, gradiente (smoke vents ou extração), P-90, TRRF de 180 min, motogerador, ventilador reserva, VFD com fire mode, central unificada e **detector em cada apartamento**. O inverso também vale: em SP, residencial até 80 m dispensa motogerador e ventilador duplicado. Não superdimensione.
11. **Assumir que pressurização é obrigatória acima de 30 m em SP.** A PF pode ser por antecâmara com DE/DS, e a pressurização é alternativa. Isso abre engenharia de valor (área de dutos × custo de sistema e operação).
12. **Orçar a pressurização sem o fator de segurança de vazão** (×1,4 para chapa, ×1,5 para alvenaria) e sem o escape de ar em 2 faces. Ou colocar **registro corta-fogo na rede de pressurização**, o que a IT-13 proíbe.
13. **Esquecer a interface HVAC × incêndio:** em SP, o ar-condicionado e a ventilação devem desligar no acionamento da pressurização (IT-13 4.2.4). Isso exige módulos e relés por equipamento ou quadro, cabeamento e lógica na central.
14. **Garagem:** aceitar "ventilação natural" sem conferir área de abertura (SP: 0,006 × volume) ou, em SC, esquecer **sensores de CO (40 ppm) e temporização** (3 h / 15 min). Usar 300 m³/h por vaga em garagem comercial em SC, quando o certo é 8.000 m³/h por veículo em operação, com 5% das vagas por pavimento.
15. **Usar regra de bolso** (600 a 800 BTU/h por m²) como se fosse norma no laudo. O cálculo é pela NBR 16655-3 (residencial) ou pela NBR 16401-1.
16. **Esquecer entregáveis normativos**: placa de operação e manual de O&M (NBR 16401-1:2024, 4.7), comissionamento, TAB, laudo de pressurização com ART, PMOC inicial. São serviços com custo próprio.
17. **Usar o Código de Obras de Florianópolis antigo (LC 60/2000)** em projeto protocolado depois de 24/03/2026. A regra de 2,20 m sobre o passeio e a das saliências de 0,70 m só valem para projetos na transição do art. 129.
18. **Especificar filtro como "G4/F7" pela NBR 16101**, que foi descontinuada, sem a equivalência ISO 16890 (ePM). E ignorar o filtro mínimo G1 na tomada de ar externo da Portaria 3.523.
19. **Isolamento de linha frigorígena:** em obra com ENCE ou edital público, a espessura mínima da INI-C é 9, 13 ou 19 mm conforme o diâmetro. Orçar 6 a 9 mm "padrão de mercado" em todas as bitolas derruba a classe do sistema.

---
*Arquivos de apoio desta missão:* `$MVC_BIBLIOTECA/hvac/A-fontes/` (ABRAVA maio/2025, comunicado ABRAVA 2024, RENABRAVA 13, guia Daikin R-32, NR-13 e Q&A, IN 9 e IN 10/CBMSC, anexos do COE-SP, Decreto 11.666, RDC 50, Lei 13.589). Também usei documentos baixados por outras missões em `$MVC_BIBLIOTECA/hvac/B-work/` e `$MVC_BIBLIOTECA/hvac/C-manuais/`.
