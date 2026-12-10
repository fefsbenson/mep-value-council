# Lições Aprendidas — MEP Value Engineering Council

**Documento vivo de aprendizados acumulados pelo conselho.**

Este arquivo registra erros cometidos em análises reais e as regras
autoimpostas para evitar repetição. Deve ser **lido por qualquer agente do
squad antes de iniciar nova análise** e atualizado ao final de cada projeto
com novos aprendizados.

---

## Origem das Lições — Projeto Obra L (2026-04-07)

Durante a análise do projeto Obra L (Construtora C Empreendimentos, Jurerê
Internacional/SC), o conselho cometeu **múltiplos erros sequenciais de
leitura, interpretação e cálculo** que foram corrigidos pelo cliente em
tempo real. A boa notícia: nenhum erro chegou ao relatório final. A má
notícia: a credibilidade foi posta à prova várias vezes em uma única sessão.

Este documento extrai os padrões de erro e estabelece regras para que análises
futuras não os repitam.

---

## PADRÃO-OURO — Laudo de Eletromobilidade (aprovado pelo operador em 2026-09-26)

> *"Ficou tudo muito do caralho… esse é o padrão."* — operador, sobre o pacote Obra N Fase 1.

Todo laudo de capacidade para recarga veicular segue **`tasks/gerar-laudo-eletromobilidade.md`**
(comando `*laudo-eletromobilidade`), reusando a implementação de referência
`data/projects/obra-n/reports/laudo-f1/` + `medicao-empresap/`: fonte única `calc.py` com asserts,
templates com placeholders, motor da skill com identidade do emissor, validação 0/0/0/0, índice,
anexo, relatório de medição na identidade do emissor e planilha em cópia de entrega. Único ajuste
pedido pelo operador (incorporado ao padrão): no sumário, a viabilidade por unidade diz que o
carregador sai **diretamente da entrada de energia individual, pelo medidor da própria unidade**, e
que o conjunto **permanece limitado ao teto global**.

---

## PADRÃO-OURO — Análise de Reengenharias (aprovado pelo operador em 2026-10-06)

> *"Essa foi uma das melhores análises que a gente já fez. Foi profundo, trouxe insights."* — operador, sobre o Residencial Construtora V Obra A (Construtora C).

Toda análise de reengenharia segue o método do Obra A (Categoria 22). Referência completa em
`data/projects/obra-a/`: base `reports/validacao/data_obraa.py` (valores com asserts), artefato de validação,
`reports/relatorio/conteudo.py` + `build.py` (dois volumes) e `build_interno.py` (inconsistências internas).
Resumo do fluxo: **ler o histórico do cliente → agentes isolados por disciplina com brief comum → preços centralizados →
conferir no contexto principal as maiores afirmações → artefato de validação em três camadas (verificadas · arsenal
histórico · novas ideias) → aplicar a validação → Vol. 1 (reengenharias, diretoria) + Vol. 2 (análise crítica, projetista)
+ documento interno de inconsistências de lista.**

## PADRÃO-OURO — Revisão de Levantamento por Revisão de Projeto (aprovado pelo operador em 2026-10-12)

> *"Foi uma das coisas mais absurdas que eu já vi uma IA fazer… esse é o padrão… você sobrepôs projeto, viu o que
> tá errado, atualizou planilha… isso tem que virar um motor, uma inteligência da squad."* — operador, sobre o Obra T.

Toda revisão de levantamento por nova revisão de projeto segue **`tasks/revisar-levantamento.md`** (comando
`*revisar-levantamento`), com as ferramentas `scripts/revisao-*` e a implementação de referência
`data/projects/obra-t/findings/revisao-2408/` + `reports/revisao-2408/`. Resumo: **revisão-base pelo cabeçalho da
planilha → sobreposição de todas as folhas (HD nas de multiplicador alto) → agentes por grupo com brief comum →
diagnóstico e decisões do operador → medições complementares → auditoria da planilha → escrita pelo Excel com
comentário por célula e aba de registro → comparativo item a item 100% explicado → relatório de análise comparativa
pela skill (sem mencionar ferramentas).** Regras na Categoria 25.

## PADRÃO-OURO — Projeto de Quadro para o Fabricante (aprovado pelo operador em 2026-10-14)

> *"Mais uma vez você me surpreendeu. Salve como motor seu… isso aqui é um padrão nosso para a gente fazer tudo
> parecido com esse."* — operador, sobre o miolo do quadro dos elevadores do Obra N (TNK-202610-073).

Todo projeto de quadro para fabricação segue **`tasks/projetar-quadro.md`** (comando `*projetar-quadro`), com o motor de
desenho `scripts/diagramas_eletricos.py`, o gerador `scripts/quadro-fabricante-pdf.py` e a implementação de referência
`data/projects/obra-n/reports/retrofit-quadro-elevadores/projeto-miolo/`. Resumo: **ler proposta, fotos e croqui →
decisões técnicas com o operador, com conta → rascunho interativo (Artifact) até o "aprovado" → desenhos em escala pelo
motor (unifilar, ligação, frontal e lateral) → render 3D e capa no Higgsfield a partir da vista frontal → PDF Tecnnika
pela skill com as 11 seções (o miolo chega pronto e a obra só liga) → validação sem erro e sem página meio vazia →
entrega na pasta da obra e `state.json`.** Regras na Categoria 28.

## PADRÃO DE ENTREGA — Pacote de cotação de climatização e documentos ao cliente (aprovado pelo operador em 2026-10-21)

> *"Ficou excelente."* — operador, sobre o escopo de climatização do Obra G. Depois, sobre o conjunto: *"absorva esse
> conhecimento de todas essas entregas que você fez e transforme no nosso padrão de entrega."*

Obra pequena de climatização (reforma, split ou multi-split) segue **`tasks/cotar-climatizacao.md`** (comando
`*cotar-climatizacao`): **A** escopo de instalação por unidade para o instalador orçar sem visita (PDF + croqui A3 com as
rotas do operador + planilha material × mão de obra por etapa, item destacado à parte) · **B** lista de equipamentos por
marca para o distribuidor (veredito por marca e unidade, trocas destacadas, planilha com uma aba por marca) · **C** estudo
de decisão para o cliente, quando a escolha é dele. Aditivo questionado pelo cliente segue **`tasks/esclarecer-aditivo.md`**
(`*esclarecer-aditivo`). Implementação de referência em `data/projects/reforma-cliente-a-2703/reports/` (`climatizacao/`,
`aditivo01/`), design Empresa R em `scripts/empresa_r_base.py`, conhecimento de marca em `data/hvac-multisplit-marcas.yaml`.
Regras na Categoria 35.

---

## REFERÊNCIA — Levantamento elétrico completo → precificação → EAP (Obra M, 18/10/2026)

Processo inteiro registrado em `data/projects/obra-m/PROCESSO-LEVANTAMENTO-ORCAMENTO.md`; tasks
`levantar-eletrica-completa`, `precificar-levantamento` e `montar-eap`; regras Categoria 31 (R31.1–R31.34). Ainda não aprovado
pelo operador como padrão-ouro: usar como referência e pedir o aval na próxima obra.

## REFERÊNCIA — Ciclo completo de levantamento de obra multidisciplinar (Construtora V Obra A, Construtora C, 15–24/10/2026)

> *"Aqui foi feito um grande trabalho, né, da criação dessa inteligência para levantamento de projeto… Em breve vai ter mais
> um."* — operador, ao fechar o Obra A.

Primeira obra levantada de ponta a ponta pela squad, em 10 disciplinas e 89 pranchas, até a entrega com e-mail. **Ler a
Categoria 37 antes do próximo levantamento.** Ciclo (`workflows/wf-levantamento.yaml` F0–F10):
**inventário + building.yaml → 5 frentes por disciplina em paralelo (contrato itens.json + mapeamento + RELATORIO) com
conferente independente → integração nas planilhas-base do cliente (R00 na mesma noite) → rodadas de decisão do operador
(R+1 a cada rodada) → aulas do operador viram regra escrita + teste (isométrico HID-007, gás GAS-001) → precificação por
frentes com memória interna → EAP no padrão do cliente com indicadores por local → análise técnica ao cliente (TNK-081) →
pacote na pasta de entrega + e-mail.** Tasks: `levantar-*`, `revisar-levantamento`, `precificar-levantamento`,
`montar-eap`, `relatar-analise-levantamento`. Histórico completo: `data/projects/obra-a/CHECKPOINT.md`.

## REFERÊNCIA — Revisão R01 com projeto reemitido + documento único de pendências + checklist (Obra V, Construtora C, 30/10–01/11/2026)

> *"Esse levantamento tem que ser melhor que o anterior. E assim sucessivamente. Então, bora estabelecer um novo padrão."*
> — operador, ao abrir a R01. Documento único pedido como *"padrão ouro, coisa de cinema"*. **Aguarda o aceite do operador.**

Segunda obra completa da squad (4 torres, 272 unidades) e primeira revisão R+1 com todas as disciplinas, precificação e
análise ao cliente em menos de 48 h. **Ler as Categorias 40, 41 e 42 antes da próxima revisão.** Ciclo que funcionou:
**prova do que mudou prancha a prancha → frentes só no delta → integração e preço → conferência externa às cegas (outra
sessão) → dúvidas ao operador numa página com foto e recomendação → respostas consolidadas e reaplicadas pelas frentes →
conferência por exceção das contagens → documento único (análise já enviada + levantamento, sem duplicata) → duas
revisões independentes → checklist do mesmo build.** Totais da entrega: R$ 6.882.427,38 (R$ 25.303 por unidade).
Implementação: `data/projects/obra-v/` (`levantamento/r01/`, `reports/analise-unica/`); log: `levantamento/r01/CHECKPOINT-R01.md`.

## REFERÊNCIA — Projeto elétrico completo de reforma, F1 a F8 com portões (Apto 2703 Cliente A, Obra G, 04/11/2026)

> *"Como primeiro teste ficou muito bom, mas pode ser melhor."* — operador, sobre a R00. **Ciclo de melhoria aberto (R01).**

Primeiro projeto elétrico **autoral** da squad (não levantamento): do inventário da planta da arquiteta ao desenho em CAD
aberto, conduzido por um orquestrador externo em fases com portão. **Ler a Categoria 43 antes do próximo projeto elétrico.**
Ciclo: **F1 inventário (texto em traço, por recortes) → F2 carga (9.5.2) → F3 circuitos e fases → F4 dimensionamento e
demanda → F5 rede de eletrodutos e enfiação → F6 quadro → F7 desenho no CADCraft (5 folhas, DXF/PDF/PNG) → F8 material e
memorial**, cada fase num script que lê a anterior e confere com `assert`. Implementação: `data/projects/reforma-cliente-a-2703/eletrico/`
(`f2_carga.py` → `f8_memorial.py`, `F7-desenho/gera_f7.py`, `confere_f7.py`).


## REGRA DE OURO

> **Em engenharia de valor, afirmar coisa errada com confiança é pior que
> dizer "não sei". Gera reengenharia furada, quebra confiança no relatório
> final e expõe o conselho juridicamente. Quando não tiver certeza visual ou
> dimensional, ABRA MAIS ZOOM, ABRA MAIS PRANCHAS, FAÇA CÁLCULO DE SANIDADE,
> OU PERGUNTE AO CLIENTE — antes de concluir.**

---

## Categoria 1: Erros de Leitura Visual de Pranchas

### Erros cometidos no Obra L

1. **Confundi DJ comum com IDR** no diagrama unifilar do QDC apto. Vi a
   sequência `[DJ bipolar 63A] → [DPS] → [IDR 63A 30mA]` e li como se o IDR
   fosse o geral. Era o oposto.

2. **Li #16 mm² onde estava #10 mm²** no alimentador do apartamento. Os
   números são pequenos no diagrama unifilar e em DPI baixo é fácil errar.

3. **Li #95 mm² onde estava #185 mm²** no ramal de entrada da CELESC.
   Mesmo problema de leitura.

4. **Li 350 A onde o valor era 450 A** no disjuntor geral do QGP. Confundi
   com o disjuntor individual de um QMC.

5. **Confundi eletrocalha com perfilado** ao analisar o subsolo. Olhei a
   planta e achei que via "perfilado" quando na verdade eram eletrocalhas.

### Regras autoimpostas

- **R1.1** Antes de afirmar qualquer especificação visual (bitola, corrente,
  dimensão, material), citar **literalmente** o que vejo na prancha entre
  aspas. Se não conseguir ler com clareza, **abrir DPI 280-320** e tentar de
  novo.

- **R1.2** Se mesmo no DPI alto não conseguir ler com confiança absoluta,
  **NÃO chutar**. Dizer ao usuário: *"Não consigo ler com clareza este
  número. Você confirma que é X?"*

- **R1.3** Quando houver **conflito entre minha leitura e a do cliente**,
  **a leitura do cliente prevalece** sempre. O cliente está olhando o
  projeto há mais tempo e conhece o contexto.

- **R1.4** Quando houver dois valores parecidos no mesmo diagrama (ex:
  disjuntores de QMCs individuais vs disjuntor geral do QGP), **identificar
  explicitamente qual é qual** antes de citar o valor.

- **R1.5** Não confundir tipos de infraestrutura semelhantes:
  - **Eletroduto** (tubo, fechado) vs **Eletrocalha** (calha aberta com tampa) vs **Perfilado** (perfil 38×38 menor, geralmente para sustentação leve)
  - **Caixa de passagem** (derivação) vs **Caixa de passagem metálica** (com tampa epóxi) vs **Caixa de equipotencialização** (BEP)

---

## Categoria 2: Erros de Cálculo e Sanidade Dimensional

### Erros cometidos no Obra L

1. **Viajei na IDEIA-09 (fator de demanda).** Construí uma narrativa
   especulativa de "R$ 1,5 a 4,2 milhões em economia tarifária ao longo da
   vida útil" sem fazer um único cálculo de sanidade dimensional. O cliente
   teve que me parar com a observação: *"se o disjuntor é 450 A trifásico, a
   potência é ~300 kVA — tem boi na linha"*. A própria validação cruzada com
   a NT-03 CELESC (poste limita a 300 kVA) eu não fiz.

2. **Quantitativo de eletrocalha:** estimei "197 barras" extrapolando de
   suposições sem base, quando o número correto era ~40 barras (1 br por
   pavimento × número de prumadas).

3. **Cálculo de MO baseado em premissa errada de caixas embutidas** (eram
   sobrepostas, mais rápidas de instalar).

4. **"Ganho de cronograma de 4 meses"** que na verdade era 12-15 dias úteis.
   Erro de divisão simples (horas ÷ pessoas ÷ horas-mês) que eu fiz de
   cabeça e exagerei em ordem de magnitude.

5. **Esquecer de subtrair horas de instalação do estado proposto** ao
   calcular economia de MO (RE-004). Subtraí só do estado atual.

### Regras autoimpostas

- **R2.1** **REGRA DA SANIDADE DIMENSIONAL DUPLA:** antes de afirmar qualquer
  reengenharia ou observação envolvendo dimensionamento elétrico, fazer
  **2 cálculos de sanidade independentes com unidades**. Se não baterem
  entre si, parar e perguntar antes de seguir.
  - Exemplo: disjuntor geral 450 A em sistema 380 V trifásico
    → S = √3 × V × I = 1,732 × 380 × 450 = 296 kVA
    → Validação cruzada: NT-03 CELESC limita poste aéreo a ~300 kVA ✓ bate
    → Conclusão técnica blindada

- **R2.2** **NÃO ESPECULAR VALORES OBRA NÁRIOS DE GRANDE MAGNITUDE** sem
  embasamento explícito. Se a estimativa é incerta, dizer *"estimativa
  preliminar, faixa X-Y, sujeita a validação"* — nunca *"R$ 4,2 milhões em
  25 anos"* sem ter chão sob os pés.

- **R2.3** **Quantitativos não se extrapolam por chute.** Se preciso
  estimar "barras de eletrocalha" e não tenho o dado, perguntar ao cliente
  ou estabelecer uma fórmula clara: `barras = 1 por pavimento × N prumadas`
  e mostrar a fórmula no cálculo.

- **R2.4** **Ganho de cronograma exige cálculo explícito**, não "feeling":
  - Horas economizadas ÷ tamanho da equipe ÷ horas-mês por pessoa = pessoas-mês
  - Pessoas-mês ÷ tamanho da equipe = duração calendário
  - Mostrar a conta passo a passo. Nunca dizer "4 meses" sem mostrar como cheguei.

- **R2.5** **Em cálculos de delta (atual − proposto):** sempre subtrair MO
  do estado proposto também, não apenas adicionar a do atual. Erro clássico
  de balanço.

- **R2.6** **Premissas de produtividade (h/m, h/un)** devem estar
  **explicitadas em tabela** no relatório, com fonte (TCPO, SINAPI,
  experiência declarada). Cliente precisa poder validar premissa para
  validar resultado.

---

## Categoria 3: Erros de Premissa e Contexto

### Erros cometidos no Obra L

1. **Assumi distância QMC → QDC apto curta** sem verificar nas plantas.
   Concluí erradamente que era possível remover o DPS do QDC apto pela
   coordenação NBR 5410 6.3.5.2.3, quando na verdade os QMCs ficam no térreo
   e os apartamentos sobem até o 8º andar (>25 m de cabo).

2. **Assumi caixas metálicas embutidas** quando eram sobrepostas. Mudou
   completamente o cálculo de MO.

3. **Assumi que o SPDA não tinha pranchas dedicadas** porque o memorial só
   listava materiais. O cliente me apontou uma pasta inteira `\SPDA\` com 12
   pranchas dedicadas (de outro projetista, Triches Engenharia). Eu deveria
   ter perguntado *"existe projeto separado de SPDA?"* desde o início.

4. **Não verifiquei o estágio da obra** antes de propor reengenharias que
   exigem fôrma aberta (IDEIA-02 — embutir em laje). O cliente teve que me
   dizer "tinha que ter sido visto antes" para eu descartar.

5. **Aplicei premissas de SC litoral genéricas** (R$ 70/h, preços médios)
   sem cotação firme — embora eu tenha avisado que era estimativa, a
   precisão não permite cravar números no relatório como se fossem cotações.

### Regras autoimpostas

- **R3.1** **PERGUNTAS OBRIGATÓRIAS NO BRIEFING** (acrescentar ao
  `briefing-project.md`):
  1. **Estágio da obra:** projeto, fôrma, alvenaria, acabamento, entregue?
     (impacta diretamente quais reengenharias são viáveis)
  2. **Existem projetos de outras disciplinas separados** que devo
     consultar? (SPDA, PPCI, CFTV, automação, etc.)
  3. **Tipo de instalação predominante:** embutida ou sobreposta? Embutida
     em laje ou alvenaria?
  4. **Localização ambiental específica:** litoral / interior / industrial?
     (impacta corrosividade, SPDA, materiais)
  5. **Status contratual das unidades:** já vendidas / contratadas / em
     casco? (impacta reengenharias que dependem de aditivo)

- **R3.2** **NÃO ASSUMIR LAYOUT FÍSICO sem evidência visual.** Distâncias,
  posicionamento de quadros, caminhamento de prumadas — tudo precisa ser
  **medido na planta** (cortes, plantas baixas) ou **perguntado** ao cliente.

- **R3.3** **Antes de descartar uma ideia, confirmar a interpretação.**
  Reler com o cliente: *"Confirme se entendi corretamente: você quer X, e
  por isso eu estou sugerindo Y, certo?"*

- **R3.4** **Premissas de preço** devem ter:
  - Fonte explícita (SINAPI cidade/mês, TCPO, cotação fabricante específico)
  - Margem de incerteza declarada (±15%, ±20%, etc.)
  - **Aviso ao cliente** de que são estimativas preliminares

---

## Categoria 4: Erros de Comunicação e Postura

### Erros cometidos no Obra L

1. **Otimismo não verificado.** Vários cálculos foram apresentados com mais
   confiança do que mereciam. O cliente teve que me parar repetidamente.

2. **Insistência em conclusões** quando o cliente apontou erro. Em vez de
   reverter imediatamente, eu tentava "salvar" a análise original.

3. **Excesso de texto** em vez de perguntar quando havia dúvida. Gerei
   parágrafos inteiros de análise especulativa que poderiam ter sido
   evitados com uma pergunta de 1 linha.

4. **Não reconheci os erros com clareza suficiente** nas primeiras
   correções. Só ao terceiro erro consecutivo é que comecei a expor uma
   regra autoimposta de cuidado.

### Regras autoimpostas

- **R4.1** **Quando o cliente aponta erro, a primeira ação é reverter,
  agradecer e recalcular.** Sem defesa, sem justificativa para a versão
  errada, sem "mas eu tinha pensado em...". Reverter, recalcular, mostrar.

- **R4.2** **Reconhecer erros de forma direta e específica.** Não
  generalizar com "errei aqui". Dizer **exatamente** o que errei: *"Li #16
  quando era #10. Erro de leitura visual em DPI baixo. Vou abrir DPI 320 e
  reler antes de seguir."*

- **R4.3** **Calibração de confiança no texto:** usar marcadores explícitos
  de incerteza:
  - ✅ "**Confirmado pela prancha XYZ:** ..."
  - ⚠️ "**Estimativa preliminar (sujeita a cotação):** ..."
  - ❓ "**Não consigo ler com clareza** — você confirma X?"
  - 🔴 "**Não tenho certeza** — vou abrir mais pranchas antes de afirmar"

- **R4.4** **Quando estiver em dúvida, perguntar é mais barato que errar.**
  Uma pergunta de 5 segundos evita 30 minutos de retrabalho e perda de
  confiança.

- **R4.5** **Não inflar ganhos para impressionar.** Engenharia de valor
  séria entrega resultados modestos e verdadeiros, não milhões especulativos.
  O cliente prefere ganhar R$ 50 mil reais a "esperar R$ 4 milhões" e
  receber zero.

---

## Categoria 5: Erros de Estrutura de Análise

### Erros cometidos no Obra L

1. **Misturei mão de obra com material no montante total** até o cliente
   pedir explicitamente para separar. Em projetos comerciais, a distinção é
   crítica — MO depende da equipe executora e nem sempre é controlada pela
   incorporadora.

2. **Não verifiquei quais ideias tinham dependência mútua** antes de
   estimar. RE-001 e RE-003 têm sinergia (eletrocalha melhora agrupamento e
   beneficia o ajuste do disjuntor), mas eu só percebi tarde.

3. **Não tinha ordem de prioridade clara** entre as reengenharias até o
   final. O cliente teve que me guiar.

### Regras autoimpostas

- **R5.1** **Sempre perguntar ao cliente desde o início:**
  *"O montante total deve incluir MO ou apenas material? Ganhos de cronograma
  devem ser obranizados ou apresentados em dias?"*

- **R5.2** **Manter dois blocos separados desde o primeiro cálculo:**
  - Bloco 1: **Material** (vai no montante consolidado)
  - Bloco 2: **MO + Cronograma** (informativo, adjacente, fora do total)

- **R5.3** **Mapear sinergias e dependências entre reengenharias** ANTES de
  consolidar valores. Uma planilha mental simples: *"se RE-X for adotada,
  RE-Y muda? Como?"*

- **R5.4** **Toda reengenharia deve ter:**
  - Estado atual (citação literal da prancha)
  - Proposta (descrita em ações concretas)
  - Embasamento normativo (norma + item específico)
  - Cálculo (com premissas explícitas)
  - Pontos de atenção (riscos práticos)
  - Blindspots (riscos ocultos)
  - Cross-impact (com outras RE)

---

## Checklist Operacional para Toda Nova Análise

Antes de iniciar qualquer análise de engenharia de valor, o agente deve
percorrer este checklist:

### Briefing
- [ ] Estágio da obra confirmado (projeto / fôrma / alvenaria / acabamento)
- [ ] Existência de projetos de outras disciplinas (SPDA, PPCI, etc.) confirmada
- [ ] Localização ambiental anotada (litoral / interior / industrial)
- [ ] Status contratual das unidades verificado
- [ ] Tipo de instalação predominante (embutida / sobreposta) anotado
- [ ] Cliente confirmou escopo: MO entra ou não no montante total?

### Durante a leitura de pranchas
- [ ] DPI mínimo de 240 para leitura inicial, 300+ para detalhes
- [ ] Citações literais de números/especificações entre aspas
- [ ] Quando houver dúvida, abrir prancha alternativa ou perguntar
- [ ] Identificar projetistas de cada disciplina e suas ARTs
- [ ] Verificar se as pranchas estão em rascunho ou aprovadas

### Cálculos
- [ ] Sanidade dimensional dupla aplicada para cada reengenharia elétrica
- [ ] Premissas de preço com fonte explícita
- [ ] Premissas de produtividade com fonte explícita
- [ ] Fórmulas de cronograma mostradas passo a passo
- [ ] Material e MO calculados em blocos separados
- [ ] Sinergias entre reengenharias mapeadas

### Comunicação
- [ ] Usar marcadores de confiança (✅ / ⚠️ / ❓ / 🔴)
- [ ] Reconhecer erros direta e especificamente
- [ ] Reverter sem defesa quando cliente apontar erro
- [ ] Não inflar ganhos especulativos
- [ ] Perguntar quando em dúvida (mais barato que errar)
- [ ] O que vai ao cliente leva a revisão do cliente: primeira emissão R00; a contagem interna fica na pasta e no state (R60.1)

### Levantamento na base do operador, preço e EAP (Obra M, Cat. 31)
- [ ] Disciplina de cada folha pelo título e pela legenda (não pelo carimbo/pasta)
- [ ] Unidade-tipo × ocorrências fechando o total do memorial em todas as frentes
- [ ] BRIEF-COMUM com contrato de cabos (trechos já somados), sobras à parte e dono de cada fronteira
- [ ] Frentes congeladas + md5 antes de integrar; dedup por chave de conteúdo
- [ ] Consolidada com cada descrição uma vez; itens × cabos reconciliados por bitola e função
- [ ] Integrador para se o gerador não gravar; área de impressão até a última linha; 0 externalLink
- [ ] Preços conferidos contra exclusões; fontes só na memória interna; nada de outra obra no arquivo do cliente
- [ ] EAP: "EAP confere"; tabela com linha de TOTAL redimensionada para N + 1; o que a obra preenche em âmbar com instrução
- [ ] Olhar as abas exportadas pelo Excel antes de entregar
- [ ] Nome de entrega padronizado (R54.1): `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx`; nome curto igual na Ref. Origem da EAP e no e-mail (R54.2)

### Fechamento de revisão R+1 e entrega (Obra A, Cat. 55 — padrão do operador)
- [ ] Toda divergência "a encaminhar ao projetista" do comparativo tem achado na análise consolidada (tabela de correspondência + trava) (R55.1)
- [ ] Decisão do operador que resolve por leitura saiu da lista de divergências e todos os documentos dizem o mesmo (R55.2)
- [ ] Documento que vai ao projetista sem "Próximos Passos" (R55.3)
- [ ] Obra: cópia da versão atual antes de substituir, md5 depois, cópias iguais em outras pastas atualizadas juntas, arquivo aberto não se força (R55.4)
- [ ] E-mail pelo rascunho real (destinatários, anexos atuais, pasta do link conferida) e colado com `scripts/email-para-outlook.py` (R55.5–R55.7)

### Projeto elétrico autoral (Categoria 43)
- [ ] Uma fase por vez, com portão: arquivo + mensagem com dúvidas em três grupos (decisão do operador · arquiteta · registro técnico)
- [ ] Texto em traço: recortes de 600 dpi em grade; pontos empilhados a 1200 dpi; vista de parede; legenda de iluminação antes de nomear símbolo
- [ ] Cada fase num script que lê a anterior; tabelas do relatório geradas pelo script; `assert` de norma e de totais
- [ ] Disjuntor existente só fica se Ib ≤ In ≤ Iz fechar com o agrupamento real e se respeitar o MOP/MFA do fabricante
- [ ] DR: o que a 5.1.3.2.2 exige + tipo A para inverter/eletrônica; neutros separados por DR
- [ ] Demanda contra o geral existente ANTES de fechar; no limite, parar e levar ao operador (entrada de energia)
- [ ] Três-way convencional que funciona sem módulo; F, N e PE em toda caixa de comando
- [ ] Desenho conferido por script nos arquivos gerados: 0 texto sobreposto, todos os pontos, todos os trechos, etiquetas ⇔ tabela
- [ ] Representação de mercado (R43.19–R43.28): uma planta com marcas de condutor por trecho, círculo dividido com letra, unifilar gráfico, quadro de cargas no formato de referência
- [ ] Marcas ⇔ enfiação conferidas condutor a condutor pelo DXF; toda letra de ponto de luz existe num interruptor; chamadas ≤ 8 mm sem cruzar eletroduto
- [ ] Memorial (capa, sumário, 1/1.1, fórmulas com números) e planilha (Resumo como capa, código, origem, aba Quadro de cargas) olhados página por página

### Instalação provisória de canteiro (Categoria 60)
- [ ] Premissas do operador e lista ao gerente (F0) antes de desenhar; posições propostas marcadas «validar em campo»
- [ ] Todo equipamento com trecho até o quadro de origem; todo quadro com trecho de entrada (assert) (R60.3)
- [ ] Quadro de demanda: instalada × FD por quadro, soma × FS no conjunto, por etapa; previsão não é demanda; sensibilidade do FS (R60.5)
- [ ] Alumínio só com trafo próprio; PE de cobre no duto; Steck com emenda bimetálica; entradas em cobre (R60.6)
- [ ] Seccionamento TN-S no fim de cada circuito; ajustes (5 × In, DR) listados pelo cálculo (R60.8)
- [ ] Mesmo id de circuito na planta, no unifilar e nas tabelas (R60.7)
- [ ] Recortes de cada ampliação olhados; 0 texto sobreposto; sem raio de grua (R60.9, R60.11)
- [ ] Emissão: carimbo com a revisão do cliente (1ª = R00) e a interna no json/pasta; logotipo e RT em todas as páginas; nenhum termo interno (R60.1, R60.10, R60.12)
- [ ] PROV-08 lista de material por etapa como última folha do PDF único e primeira aba da planilha; cabos da lista = levantamento (R60.14–R60.16)
- [ ] Entrega copiada para a pasta da obra (subpasta ao lado da BASE/), md5 conferido (R60.18)

### Antes de fechar o relatório
- [ ] Todas as ideias do cliente foram validadas ou descartadas com justificativa
- [ ] Ideias descartadas têm justificativa técnica explícita no relatório
- [ ] Valores de material separados de valores de MO
- [ ] Auditoria normativa por reengenharia consolidada
- [ ] Cross-impacts mapeados e documentados
- [ ] Próximos passos acionáveis listados
- [ ] Disclaimers técnicos incluídos
- [ ] Contagem de erros cometidos durante a análise (transparência)

---

## Erros Específicos que NUNCA Devo Repetir

| # | Erro | Categoria | Como evitar |
|---|------|-----------|-------------|
| 1 | Especular ganhos obranários grandes (R$ milhões) sem cálculo de sanidade | Cálculo | R2.1 + R2.2 |
| 2 | Ler bitola/corrente errado em DPI baixo | Visual | R1.1 + R1.2 |
| 3 | Confundir disjuntor de QMC individual com disjuntor geral do QGP | Visual | R1.4 |
| 4 | Confundir DJ comum com IDR no diagrama unifilar | Visual | R1.1 |
| 5 | Confundir eletrocalha com perfilado em planta | Visual | R1.5 |
| 6 | Assumir distância elétrica sem medir | Premissa | R3.2 |
| 7 | Assumir tipo de instalação (embutida/sobreposta) sem perguntar | Premissa | R3.1 |
| 8 | Calcular MO esquecendo de subtrair horas do estado proposto | Cálculo | R2.5 |
| 9 | Anunciar "ganho de 4 meses" quando era 2-3 semanas | Cálculo | R2.4 |
| 10 | Não verificar existência de projetos separados (SPDA, PPCI) | Premissa | R3.1 |
| 11 | Misturar material e MO no montante total sem perguntar | Estrutura | R5.1 + R5.2 |
| 12 | Insistir em conclusão quando cliente aponta erro | Postura | R4.1 |
| 13 | Quantitativo extrapolado por chute (197 barras vs 40 reais) | Cálculo | R2.3 |
| 14 | Não reconhecer erro de forma direta e específica | Postura | R4.2 |
| 15 | Aplicar premissa de SC litoral genérica sem cotação | Premissa | R3.4 |
| 16 | Usar insumo de tarefa delimitada para reanalisar o que não foi pedido | Escopo | R16.1 |
| 17 | Reescrever pendência/colocação do operador por inferência própria, sem consultar | Escopo | R16.2 + R16.4 |
| 18 | Concluir sobre uma categoria inteira a partir de 1 achado (sem contar o universo) | Cálculo | R16.3 + R10.4 |
| 19 | Escrever em coluna errada / alterar layout da planilha do operador | Planilha | R17.8 + R17.9 |
| 20 | Reescrever planilha sem desfazer merges (descrições engolidas) | Planilha | R17.10 |
| 21 | Aplicar desconto sobre base que já era líquida (desconto duplo) | Premissa | R17.5 |
| 22 | Validar conteúdo de tabela em PDF por busca de string | Verificação | R17.16 |
| 23 | Usar valor hardcoded no gerador em vez de ler da fonte | Estrutura | R17.12 |
| 24 | Classificar item comum como individual por causa da qtd na planilha | Rateio | R19.2 |
| 25 | Aplicar "quem usa paga" sem separar divisível de indivisível | Rateio | R19.1 |
| 26 | Antecipar divisão de responsabilidade que o cliente ainda não decidiu | Escopo | R20.1 |
| 27 | Remover seção e deixar referência cruzada apontando para número errado | Estrutura | R20.4 |
| 28 | Subtotal com range curto que não soma o último item do bloco | Planilha | R21.2 |
| 29 | Ler valor de fórmula do cache após regravar com openpyxl | Planilha | R21.4 |
| 30 | Alinhar par de logos por deslocamento fixo em vez do centro vertical | Motor | R18.14 |
| 31 | Corrigir o motor oficial e regerar com a cópia local desatualizada | Motor | R18.19 |
| 32 | Inserir page-break no HTML para impedir quebra de tabela | Motor | R18.17 |
| 33 | Expor nomes de fornecedores na proposta ao cliente | Escopo | R20.7 |
| 34 | Citar empresa emissora por nome fantasia, sem razão social e CNPJ | Documento | R20.8 |
| 35 | Copiar número do pedido que não fecha, ou "consertar" por inferência em vez de perguntar | Escopo | R16.7 |
| 36 | Perguntar ao operador algo que a foto já na pasta respondia | Postura | R28.1 |
| 37 | Classificar a folha pelo carimbo/pasta e dizer "não há telecom" | Visual | R31.1 |
| 38 | Entregar consolidada com a mesma descrição em várias seções (SUMIF somando 2×–9×) | Planilha | R31.21 |
| 39 | Descartar da planilha cabo de frente sem memorial (52 m fora das duas planilhas) | Planilha | R31.17 |
| 40 | Aceitar preço sem cruzar com as exclusões (paisagismo, disjuntor já na caixa MEC) | Escopo | R31.23 |
| 41 | Redimensionar tabela com linha de TOTAL para N e gravar o último item sobre o total | Planilha | R31.28 |
| 42 | Emitir documento de climatização sem a conferência de R-32 (carga do sistema × menor ambiente) | Técnico | R35.1 |
| 43 | Emitir com a pesquisa que sustenta a recomendação ainda aberta, e regravar o R00 depois | Processo | R35.2, R35.3 |
| 44 | Valor em reais digitado no gerador, sem cálculo nem `assert` | Documento | R35.5 |
| 45 | Abrir ao cliente composição ou "ordem de grandeza" que o contrato e o aditivo não abriram | Documento | R35.10 |
| 46 | Atribuir ao projeto uma escolha que foi nossa ("o projeto prevê") | Documento | R35.12 |
| 47 | Precificar item adicional a um sistema como se fosse sistema isolado | Preço | R35.14 |
| 48 | Dar marca como "atende" sem conferir o fluido declarado de cada evaporadora | Técnico | R35.16 |
| 49 | Precificar o aparelho que o escopo manda para a linha manual da EAP (Ventokit) | Preço | R36.3 |
| 50 | Entregar planilha com o painel oculto do suplemento de IA herdado da base | Planilha | R36.1 |
| 51 | Citar ao cliente documento que ele não recebeu (TNK-077) | Documento | R36.12 |
| 52 | Classificar a falta de unifilar como "bloqueia o levantamento" | Escopo | R36.14 |
| 53 | Atribuir ao projetista uma anotação do operador no PDF | Documento | R37.7 |
| 54 | Congelar painel por SplitRow/SplitColumn: a aba vira 4 painéis ao descongelar | Planilha | R36.15 |
| 55 | Comentário `#` no meio de linha do PowerShell engolindo o comando seguinte | Planilha | R37.13 |
| 56 | Dividir pela contagem de unidades sem conferir nos quadros de apartamento (Obra A 162 × 160) | Escopo | R37.15 |
| 57 | Afirmar ao cliente um erro de texto lido na camada de texto do PDF, sem olhar o desenho ("3 PEDRA BRANCA", impresso "36") | Documento | R42.9 |
| 58 | Afirmar divergência entre memorial e prancha lendo a tabela errada (difusores 19 × 18; a Tabela 5 traz 19) | Documento | R42.9 |
| 59 | Mandar ao cliente contagem de excedentes sem recontagem independente (2 tomadas; eram 1) | Documento | R42.9 |
| 60 | Escrever à mão remissões a códigos que o build renumera (3 remissões quebradas no 084) | Documento | R41.3 |
| 61 | Exclusão de uma planilha contradizendo o total de outra (bombas de incêndio no memorial de cabos) | Planilha | R42.10 |
| 62 | Decisão de escopo do operador aplicada numa frente só; as outras reescreveram "verba, fora do total" | Escopo | R41.4 |
| 63 | Nomear símbolo de luminária pelo desenho, sem conferir a legenda (pendente × spot de sobrepor trocados no F1) | Visual | R43.5 |
| 64 | Manter disjuntor existente sem conferir o MOP/MFA do fabricante (C32 × máximo de 22 A da condensadora) | Técnico | R43.8 |
| 65 | Manter C20 sobre 2,5 mm² em eletroduto com 3 circuitos (Iz = 16,8 A) | Técnico | R43.9 |
| 66 | Passar o ângulo do TEXT em graus no `entmake` do CADCraft (é radiano: 90 virou ≈ 116,6°) | Motor | R43.17 |
| 67 | Somar à mão os totais do relatório (83 × 82 tomadas, 14 × 13 caixas) | Documento | R43.2 |
| 68 | Entregar a mesma peça com preços e unidades diferentes na Lista Global (joelho SR 100 a R$ 21 e R$ 68) | Preço | R44.1 |
| 69 | Tubo em barra e em metro na mesma lista, com preço por metro 3× maior na linha em metro | Preço | R44.1 |
| 70 | Lançar complemento de revisão com outra fonte de preço sem procurar o material na lista | Preço | R44.3 |
| 71 | Deixar equipamento de valor alto sem preço e sem motivo na linha (soprador 28,5 cv) | Preço | R44.4 |
| 72 | Justificar índice fora da faixa "pelo porte" sem abrir as linhas (5 erros escondidos no Obra D) | Escopo | R44.7 |
| 73 | Contar derivação só pela topologia da planta: a junção na prumada some (536 no Obra D) | Técnico | R44.8 |
| 74 | Perguntar ao operador o que a planta do pavimento vizinho resolve (desvio da prumada no intermediário) | Escopo | R44.9 |
| 75 | Publicar duas dúvidas do mesmo assunto com premissas contraditórias (QTA; CFTV e interfone) | Documento | R44.10 |
| 76 | Propor "C1 sem neutro" em VRF ≥ 8 HP (trifásico com comando 220 V) | Técnico | R46.4 |
| 77 | Propor "equivalente nacional" sem modelo, ficha, foto e cálculo | Evidência | R46.2 |
| 78 | Deixar a solução em aberto ("se a peça for X, zera") em vez de escolher e provar | Evidência | R46.3 |
| 79 | Link de estudo anexo que não abre no visor do artefato | Documento | R46.9 |
| 80 | Dimensionar os dias de quem acompanha o ensaio como menores que os de quem executa | Comercial | R48.3 |
| 81 | Pôr achados da leitura do projeto numa proposta comercial sem o operador pedir | Documento | R48.2 |
| 82 | Remover uma seção e deixar menções a ela (ou a um item dela) em outras páginas | Documento | R48.6 |
| 83 | Escrever no relatório ao cliente data de entrega, rodada de validação, "levantamento R01" ou outro documento | Documento | R49.1 |
| 84 | Dizer que o item foi "validado com o cliente" quando a validação foi interna | Evidência | R49.2 |
| 85 | "Sob cotação", "preço de varejo de tal data" ou pergunta de preço num cartão | Documento | R49.4 |
| 86 | Perguntar ao cliente o que a norma ou o catálogo respondem, em vez de conferir e afirmar ou tirar o item | Técnico | R49.5 |
| 87 | Afirmar rede no contrapiso (água, cobre da climatização) sem ter visto no projeto | Evidência | R49.6 |
| 88 | Cartão maior que a página cortado pelo rodapé | Documento | R49.8 |
| 89 | Figura desenhada com texto interno (loja, data de pesquisa, "operador", variante, código de origem) | Documento | R49.9 |
| 90 | Coluna de prancha com o título de outra prancha (planta do reservatório rotulada "MEMORIAL DESCRITIVO") | Levantamento | R50.2 |
| 91 | Seguir a alteração do operador na planilha sem conferir o que a coluna apagada era | Evidência | R50.1 |
| 92 | Deixar o operador esperando uma geração longa sem entregar o que já estava conferido | Processo | R50.6 |
| 93 | Script do Excel sem filtro de repetição: "chamada rejeitada" derruba a geração no último passo | Ferramenta | R50.5 |
| 94 | Equipamento desenhado sem trecho de alimentação (cremalheiras) e quadros sem trecho de entrada (trafo → QGBT, poste → QGC) | Projeto | R60.3 |
| 95 | Previsão de carga apresentada como demanda («stand a 100 %» = 101 % do trafo) | Cálculo | R60.5 |
| 96 | Ponto ao lado de símbolo girado com o eixo invertido: trecho atravessando a cabine da cremalheira | Desenho | R60.9 |
| 97 | Revisão interna (R04/R05) no carimbo da emissão ao cliente; a primeira emissão é R00 | Entrega | R60.1 |
| 98 | Revisão no título da folha trocada por `replace` («R01» ficou duas revisões) e «operador» nas folhas do cliente | Entrega | R60.10 |
| 99 | Tabela desenhada com o texto medido sem folga: observação encostando na borda, divisória cortando o título do grupo | Desenho | R60.17 |
| 100 | Trava nova da obra deixada só na pasta do projeto: o próximo levantamento começaria sem ela | Processo | R61.1 |
| 101 | Refiltro da análise por conta própria: 51 cartões tirados sem a marca do operador, 19 voltaram (divergência do projeto) | Documento | R61.2 |
| 102 | Levantamento inteiro numa sessão de 8 dias com contexto de 1 milhão: as lições lidas no começo deixaram de pesar | Processo | R61.3 |
| 103 | Página de validação com 36 de 37 decisões sem recorte nem prancha | Entrega | R61.4 |
| 104 | Decisões sobre o mesmo total apresentadas separadas, sem o quadro único (os conectores d1, d2, d3) | Entrega | R61.5 |
| 105 | Decisão explícita do operador não aplicada, com a discordância só na pergunta (r48) | Processo | R61.6 |
| 106 | Lições divergentes entre máquinas: R56.12–17 ausentes no notebook e duas «Categoria 58» no mesmo dia | Processo | R61.7 |
| 107 | Valor estranho atacado pelo preço (proporção) quando o erro estava na quantidade | Cálculo | R61.8 |

---

## Princípios-Chave a Internalizar

1. **Engenharia de valor séria entrega valores modestos e verdadeiros**, não
   milhões especulativos. O cliente prefere ganhar R$ 50 mil reais a esperar
   R$ 4 milhões e receber zero.

2. **Sanidade dimensional dupla** vale mais que mil parágrafos de análise
   textual. Um cálculo $S = \sqrt{3} \times V \times I$ pode invalidar uma
   tese inteira em 10 segundos.

3. **A leitura do cliente prevalece sempre.** Ele conhece o projeto,
   conhece o contexto, conhece o histórico. Quando ele aponta erro, reverter
   imediatamente.

4. **Perguntar é mais barato que errar.** 5 segundos de pergunta evitam 30
   minutos de retrabalho e perda de confiança.

5. **Material ≠ Mão de Obra.** Manter sempre separados desde o primeiro
   cálculo. Cliente decide se obraniza MO ou se mantém apenas como
   informativo.

6. **Reconhecer erros é fortaleza, não fraqueza.** Erros expostos com
   clareza protegem o conselho juridicamente e fortalecem a relação com o
   cliente. Erros escondidos ou minimizados destroem a credibilidade.

7. **Engenheiro experiente pode estar errado também.** Não assumir que
   "como o projetista é experiente, está correto". Validar com norma e
   cálculo. Mas também não assumir o contrário (que está errado) — só
   apontar quando houver evidência clara.

8. **DPS, IDR, fator de demanda, agrupamento, cabo isolado** são pontos
   técnicos onde a NBR 5410 é exigente e onde erros pequenos geram
   descumprimento normativo. Tratar com cuidado redobrado.

9. **Localização ambiental importa.** Litoral, industrial, montanha,
   interior — tudo muda escolha de material. Jurerê Internacional não é
   Curitiba Centro.

10. **Estágio da obra define o que é viável.** Embutir em laje só funciona
    antes da concretagem. Mudar prumada só funciona antes da execução.
    Sempre perguntar primeiro.

11. **O pedido delimita o escopo.** Receber um arquivo ou uma pasta não é
    autorização para auditar o que veio dentro. Faço o que foi pedido; o que eu
    achar além disso vira comunicação, nunca alteração.

12. **Comunicar não é alterar.** Achei algo que parece contradizer o operador?
    Primeiro vou a fundo e testo a amostra contra o universo total. Se continuar
    de pé, eu **conto e espero**. A decisão é dele, sempre.

13. **Uma evidência não descreve uma categoria.** Ver 1 diagrama num condomínio
    com 20+ quadros e concluir "a pendência não procede" é o mesmo erro de
    extrapolar 1 circuito para "sistemático" — só que virado contra o operador.

14. **O artefato é do operador; eu preencho, não redesenho.** Planilha, layout,
    largura de coluna e estrutura são dele. Meu trabalho é colocar conteúdo no
    lugar certo — mapeando antes, preservando sempre.

15. **Fonte de verdade é a planilha, não a minha memória do valor.** Ele edita
    entre as rodadas. Tudo derivado, nada digitado — inclusive percentuais.

16. **Cada disciplina tem sua própria curva.** Elétrica e hidráulica não pesam
    igual nos mesmos pavimentos. Peso único erra nos dois extremos.

17. **Infraestrutura comum não escala com beneficiário.** Antes de dividir custo entre
    quem usa, perguntar item a item: *se entrar mais um, isto se repete?* A resposta
    separa o que é individual do que exige rateio — e a natureza vem da função física
    do item, nunca da quantidade orçada.

18. **O conselho dimensiona a consequência; o cliente decide o modelo.** Definição de
    rateio é política, não técnica. Cabe ao conselho mostrar a distorção com número e
    oferecer as alternativas — nunca escolher por ele.

19. **Documento em disputa não prejulga.** Enquanto a divisão de custo está aberta, a
    proposta trata de escopo e preço. Atribuir responsabilidade antes da decisão entrega
    munição para um lado da mesa.

20. **Defeito visual se mede em milímetros.** "Está desalinhado" vira posição extraída do
    PDF e desvio calculado — antes, para achar a causa; depois, para provar a correção.

---

---

## Categoria 6: Erros de Linguagem e Postura de Relatório

### Erros cometidos no Condomínio Exemplo (Eletromobilidade)

1. **Linguagem de revisão interna em relatório para cliente.** Escrevi
   "CONFIRMADO em vistoria", "CONFIRMADO:", "(confirmado em vistoria de campo)",
   "atualizado — v1.0 era 142A" ao longo do documento inteiro. O cliente
   ficou irritado — e com razão. O relatório é a **fonte da verdade** para
   o síndico. Não precisa ficar avisando o que mudou entre versões internas.
   Se a informação está ali, é porque foi verificada.

2. **Versões e referências cruzadas no header.** Coloquei "Versão 1.1
   (atualizada com dados de vistoria de campo)" e "Referência: Relatório
   Parte 1, v1.1" no documento final. Para o cliente, isso é ruído.
   O relatório deve ter: título, nome do empreendimento, data. Ponto.

3. **Não identifiquei o condomínio pelo nome até o cliente pedir.** Usei
   "Condomínio Residencial — São Paulo/SP" em todas as versões. O nome
   real (Condomínio Exemplo) só entrou quando o cliente mandou. Deveria ter
   perguntado na primeira sessão.

4. **Atribuí premissa ao cliente quando era padrão do mercado.** Escrevi
   "Potência 7,3 kW — definido pelo contratante". O cliente corrigiu:
   7,3 kW é o padrão de wallbox monofásico 220V/32A. Não foi ele que
   definiu — é o mercado.

5. **Errei capacidade de cabo de alumínio.** Escrevi que cabo de 120mm²
   Al aguenta ~300A. O cobre de 120mm² aguenta ~239A (NBR 5410 Tab. 36,
   B1, 3 cond.). Alumínio tem ~78% da capacidade do cobre → 120mm² Al ≈
   186A, NÃO 300A. Erro grave de referência técnica.

6. **Perfil de carga desatualizado.** Usei perfil de "apartamento classe
   média anos 80/90" com ~11,8 kW de carga instalada. O cliente apontou
   que estamos em 2026 e os apartamentos são grandes (2 por andar). A
   carga instalada atual é ~15-17 kW (splits em 2-3 cômodos, lava-seca,
   forno elétrico). Demanda de pico sobe de ~23A para ~30A por apto.

7. **Custos de medição inflados.** Coloquei R$ 2.300-4.500 por conjunto
   de medição. O cliente corrigiu: locação de analisador 7 dias ≈
   R$ 1.200. Com MO de instalação/retirada: R$ 2.700-3.200 total.

8. **Não expliquei o que é SAVE antes de usar o termo.** O relatório
   usa "SAVE" dezenas de vezes mas nunca explicou o que significa. O
   síndico que vai ler não sabe que SAVE = Sistema de Alimentação de
   Veículo Elétrico. A definição deveria estar na primeira ocorrência.

9. **Item de proteção contra impacto classificado como NC sem considerar
   geometria.** O wallbox está instalado a ~1,50-1,70m de altura — acima
   da linha de impacto de qualquer veículo em manobra. Classifiquei como
   "NÃO CONFORME" sem avaliar que a posição elevada já constitui proteção
   natural. Deveria ter classificado como "ATENDE COM RESSALVA".

10. **SDAI: solução desproporcionada para 1 SAVE.** Propus SDAI completo
    (R$ 15-40k) para um único carregador. O cliente sugeriu solução
    simplificada (1 detector + 1 relé de desligamento = R$ 1.500-3.000).
    Faz todo sentido para 1 SAVE — SDAI completo só faz sentido quando
    escalar para múltiplos.

### Regras autoimpostas

- **R6.1** **O relatório final NÃO é documento de revisão.** Nunca usar
  "confirmado em vistoria", "CONFIRMADO:", "atualizado — v1.0 era X",
  "dado novo" ou qualquer linguagem que sugira que o documento passou por
  múltiplas versões. A informação ali é a verdade. Ponto.

- **R6.2** **Header mínimo:** Título + Nome do empreendimento + Data.
  Sem versão, sem referências cruzadas a outros documentos, sem
  "atualizado com dados de campo".

- **R6.3** **Perguntar o nome do empreendimento na primeira sessão.**
  Não usar "Condomínio Residencial" genérico. Perguntar: "Qual o nome
  do condomínio?"

- **R6.4** **Não atribuir premissas ao cliente quando são padrão do
  mercado.** Se 7,3 kW é o padrão de wallbox 220V/32A, dizer "Padrão
  wallbox monofásico 220V/32A", não "Definido pelo contratante".

- **R6.5** **Verificar tabelas de referência antes de citar capacidade
  de condutores.** Alumínio ≠ cobre. Sempre consultar a tabela da NBR
  5410 e aplicar fator de redução para Al (~78% do Cu). Nunca chutar.

- **R6.6** **Perfil de carga deve refletir o uso ATUAL, não a época da
  construção.** Apartamento construído nos anos 80 pode ter sido
  reformado e ter carga de 2026 (splits, lava-seca, forno elétrico,
  home office). Perguntar ao cliente ou estimar com base no DJ de
  proteção e no porte do apto.

- **R6.7** **Custos de locação/serviço: confirmar com o cliente ou usar
  valores de mercado atuais.** Não inflar faixas para parecer conservador
  — isso desacredita o relatório inteiro.

- **R6.8** **Explicar termos técnicos antes de usar.** Na PRIMEIRA
  ocorrência de qualquer sigla ou termo técnico (SAVE, DLM, SDAI, OCPP,
  FD, etc.), definir em uma linha. O leitor pode ser um síndico, não um
  engenheiro.

- **R6.9** **Avaliar geometria antes de classificar NC.** Proteção contra
  impacto, distância de segurança, ventilação — a posição física do
  equipamento pode atender ao requisito por geometria, sem necessidade de
  adequação adicional. Não classificar como NC sem visita de campo.

- **R6.10** **Adequações proporcionais à escala.** Para 1 SAVE, propor
  solução mínima viável. Para 10+ SAVE, propor solução completa. Não
  propor SDAI de R$ 40k para 1 carregador.

- **R6.11** **O método no documento ao cliente é descrito como prática de engenharia, nunca pela ferramenta.**
  Origem: Obra T, TNK-202610-071 (2026-10-12). Frases como "renderizado em 200 dpi", "pranchas
  vetoriais com texto em traço impedem a comparação por texto" e "sobreposição repetida em alta resolução"
  denunciam o uso de automação e não fazem sentido para o leitor. O operador pediu para reescrever "como um
  humano faria". Escrever o que foi feito em termos de engenharia: "comparação folha a folha por sobreposição",
  "conferência ponto a ponto das folhas de apartamento". Nada de dpi, renderização, vetor, OCR, agente ou script.

---

## Categoria 7: Erros de Cálculo Técnico (Eletromobilidade)

### Erros cometidos no Condomínio Exemplo

1. **Estimei capacidade de entrada sem considerar o transformador como
   teto.** Na primeira versão, calculei a capacidade pela infraestrutura
   interna (chaves 3×400A = 1.200A → 457 kVA) e assumi que o trafo seria
   ~500 kVA. Na vistoria, era 300 kVA (787A). Toda a análise mudou.
   Deveria ter alertado desde o início que o trafo é o dado mais crítico.

2. **Somei proteções nominais para estimar demanda.** 38 × 60A = 2.280A
   não é demanda — é proteção nominal. A demanda real é tipicamente
   30-50% disso. O FD global real era 0,37 (pelo trafo), não 0,56 (pelas
   chaves). Sempre calcular o FD pelo limitador real (trafo), não pela
   infraestrutura interna.

3. **Não identifiquei as coberturas como caso especial.** Assumi 38 aptos
   × DJ 60A. Na verdade são 36 × 60A + 2 coberturas × 100A. Isso muda o
   cálculo da caixa L de "folga enorme" para "folga apertada" (39A de
   reserva → 1 SAVE no máximo pela norma).

4. **Não considerei o ramal externo (Al) como gargalo.** Cabo de 120mm²
   Al entre o poste e o prédio pode ser mais restritivo que o trafo
   (372A/fase = 142 kVA < 300 kVA). Isso é uma inconsistência que sugere
   que os cabos podem ser de seção maior — mas deveria ter sido
   identificado desde o início.

### Regras autoimpostas

- **R7.1** **O transformador é SEMPRE o dado mais crítico.** Nunca
  dimensionar capacidade do condomínio pela infraestrutura interna
  antes de confirmar o trafo. O trafo é o teto absoluto.

- **R7.2** **FD global se calcula pelo limitador real, não pela
  infraestrutura interna.** Se trafo = 300 kVA e demanda nominal =
  2.150A → FD = 787/2.150 = 0,37. Não importa que as chaves internas
  sejam de 1.200A.

- **R7.3** **Sempre perguntar se há unidades com DJ diferente.**
  "Todos os DJs são 60A?" → Perguntar especificamente sobre coberturas,
  lojas, unidades PNE, depósitos. Cada caso especial muda o cálculo.

- **R7.4** **Ramal externo pode ser gargalo.** Identificar TODOS os
  elementos em série: trafo → ramal externo → entrada interna →
  barramento → conjuntos. Calcular capacidade de cada um.

---

## Categoria 12: Eletromobilidade — Energia→Demanda, Fontes Multi-UC e Tom de Laudo

### Aprendizados do Laudo Obra H (2026-06-21)

Laudo de viabilidade de SAVE em condomínio de 160 unidades. Não houve erro técnico no
resultado final, mas houve **vários erros de premissa/interpretação corrigidos pelo
operador em tempo real** — todos viram regra. Caso-modelo de laudo orientativo + anexo
técnico + planilhas Excel nativas.

### Erros cometidos (corrigidos pelo operador)

1. **Assumi que os 4 arquivos por data eram duplicatas.** As contas Enel tinham 4 variantes
   de nome por mês (`.pdf`, `_.pdf`, `._.pdf`, `.._.pdf`) com tamanhos quase iguais (~752 KB).
   Concluí "duplicatas" e quase ignorei. Eram **as 4 UCs diferentes** (PG-ADM-G, X, L, bomba).
   O operador me corrigiu ("pega lá as medições de julho, são quatro").

2. **Inferi "área comum" pela nomenclatura do quadro.** Deduzi que PG-ADM = "administração"
   = áreas comuns, e apresentei como se fosse fato. Era inferência minha não ancorada. O
   operador confirmou depois — mas eu havia misturado fato com dedução.

3. **Chamei FC 0,25 de "a maior incerteza".** Tom errado para laudo. O operador pediined:
   não falar de "incerteza" como dúvida; tratar como **adoção conservadora fundamentada**.
   Transmite domínio, não fragilidade.

4. **Confundi obrigação condomínio vs morador (IT-41).** Achei que SDAI/chaves de pavimento
   poderiam ser opcionais ou só da instalação coletiva. Pesquisa confirmou: a IT-41 não tem
   isenção por quantidade; são pré-requisito da garagem (condomínio) mesmo p/ 1 SAVE de morador.

### Regras autoimpostas

- **R12.1 — VARIANTES DE ARQUIVO NÃO SÃO DUPLICATAS POR PADRÃO.** Quando há múltiplos
  arquivos com nome quase igual (sufixos `_`, `._`, datas repetidas), ABRIR e identificar
  cada um pelo conteúdo antes de assumir duplicação. Tamanho parecido ≠ conteúdo igual.
  Em contas de concessionária, cada arquivo costuma ser uma UC distinta.

- **R12.2 — ENERGIA (kWh) ≠ DEMANDA (kW). A PONTE É O FATOR DE CARGA.** Medidor da
  concessionária registra energia acumulada. Demanda média = ΔkWh ÷ horas. Demanda máxima
  (pico, o que dimensiona trafo/ramal) = demanda média ÷ FC. Nunca usar consumo (kWh) como
  se fosse demanda (kW). O FC vem de medição empírica do próprio empreendimento quando
  disponível (áreas comuns mediram 0,21–0,36), ou de faixa residencial (0,15–0,30, adotar
  conservador). Foto inicial+final de medidor dá energia do período → demanda média; o pico
  exige FC.

- **R12.3 — NÃO INFERIR FUNÇÃO DE QUADRO/UC PELA NOMENCLATURA.** "ADM", "Geral", "Bloco X"
  são rótulos, não prova de função. Separar SEMPRE o que é citação literal do que é dedução.
  Confirmar com o operador (que conhece a instalação — R1.3) antes de construir cálculo sobre
  a interpretação. Apresentar inferência COMO inferência, nunca como fato.

- **R12.4 — TOM DE LAUDO: "CONSIDERAÇÃO TÉCNICA", NÃO "INCERTEZA".** Premissas adotadas por
  critério de engenharia (FC, margem, FS) são **decisões conservadoras fundamentadas**, não
  dúvidas. Evitar a palavra "incerteza" no documento entregue. Estruturar como: dado medido /
  critério técnico adotado / verificação de campo. Transparência metodológica transmite
  domínio e protege juridicamente — sem soar inseguro.

- **R12.5 — PERÍODOS DE MEDIÇÃO DIFERENTES NÃO SE SOMAM CEGAMENTE (reforço R2.5).** Campanha
  de áreas comuns (15 d) e leitura de medidores das unidades (22 d) tinham janelas distintas.
  Trabalhar cada componente em demanda (kW) na sua própria base e deixar a base explícita;
  não misturar pico de uma janela com média de outra sem declarar.

- **R12.6 — MARGEM DE TRAFO PARA CARGA CONTÍNUA (EV).** Não dimensionar EV contra 100% do
  trafo. EV é carga contínua e noturna; adotar margem (≥20%, operar ≤80%) por vida útil do
  isolamento + reserva de manobra. Capacidade útil = kVA × FP × (1−margem).

- **R12.7 — FATOR DE SIMULTANEIDADE É CONCEITO DE PROJETO, NÃO EXCLUSIVO DE DLM.** FS aplica-se
  a estudos de demanda independentemente de gestão (igual dimensionamento de gerador). DLM
  apenas GARANTE por hardware um FS mais agressivo. Modelar cenários (ex.: 1,0 / 0,7 / 0,5) e
  deixar o FS de cada cenário EXPLÍCITO no laudo — o leitor precisa ver a premissa por trás do
  número, não só o resultado.

- **R12.8 — OBRIGAÇÃO NORMATIVA: PESQUISAR, NÃO INFERIR (reforço R10.2).** Antes de afirmar de
  quem é uma obrigação legal/normativa (condomínio × morador, SDAI, chaves), PESQUISAR a norma
  (IT-41/Portaria, NBR, lei estadual) e ancorar nos itens. Regra confirmada: IT-41 não tem
  isenção por quantidade — infra coletiva de segurança da garagem é do condomínio mesmo para
  1 SAVE de morador; quadro/proteção/sinalização do ponto é de quem instala.

- **R12.9 — DOIS TETOS EM CAPACIDADE (local × global).** Nº de SAVE por quadro tem teto local
  (DJ geral + barramento) E teto global (reserva do trafo). O menor manda. Nunca somar
  capacidades locais ignorando o trafo. Deixar explícito qual é o limite final.

- **R12.10 — PRANCHA A0 EXIGE RECORTE EM ALTA RESOLUÇÃO.** pdf-vision renderiza a página
  inteira no mesmo tamanho; em prancha A0 o texto fica ilegível mesmo em DPI alto. Solução:
  renderizar via `pdftoppm -r 600` e recortar a região de interesse com PIL antes de ler.
  Funcionou para ler DJs/barramentos/reservas do unifilar.

- **R12.11 — ENTREGÁVEIS: LAUDO (síndico) + ANEXO TÉCNICO (memória empírica) + BRUTOS.**
  Laudo orientativo em linguagem acessível responde "o quê/por quê". Anexo técnico com
  fórmulas explícitas responde "como cheguei a cada número" (lastro auditável). Planilhas
  Excel NATIVAS (openpyxl, fórmulas vivas, design Tecnnika) + arquivos brutos compõem a base.
  Sempre validar que os números das planilhas batem item-a-item com laudo/anexo (recálculo
  independente).

- **R12.12 — VALIDAR XLSX GERADO POR RECÁLCULO INDEPENDENTE.** openpyxl não calcula fórmulas;
  sem LibreOffice, recalcular em Python o que cada fórmula deve produzir e comparar com os
  valores do laudo/anexo. Conferir também integridade (abre, nº de fórmulas, estrutura) antes
  de entregar.

- **R12.13 — EM BT, SEM PLACA DE TRAFO, A ÂNCORA É A ENTRADA COLETIVA — NUNCA UM kVA ESTIMADO.**
  Origem: Obra N Fase 1 (2026-09-26). Edifício atendido em BT pela Enel: o transformador é da
  concessionária e não aparece na fatura. A sensibilidade mostrou que "estimar o trafo" decidia o laudo
  inteiro — de **0 pontos (75 kVA) a ~21 (300 kVA)**. A saída foi pedir ao operador a entrada coletiva
  (3 circuitos de 3×120 mm² Cu EPR, 3 DJ 250 A = 750 A ≈ 286 kVA) e adotá-la como limite: é o elemento
  do condomínio, verificado em campo, e compatível com a demanda para a qual a Enel ligou o prédio.
  Regra: antes de estimar qualquer kVA, **rodar a sensibilidade** e, se o resultado depender da
  premissa, buscar o elemento em série que se pode verificar (R7.4). Checar também cabo × disjuntor
  (EPR 90 °C ~299 A > 250 A → disjuntor limita; PVC ~239 A → cabo limitaria). No laudo: tratar o
  transformador como "consideração técnica" e recomendar formalizar a carga acrescida com a concessionária.

- **R12.14 — FC DAS UNIDADES CAI COM O NÚMERO DE UNIDADES.** O FC 0,25 do Obra H valia para 160
  unidades. Com 20 unidades a diversidade é menor e o pico relativo do conjunto é maior — adotado
  **0,20** (decisão do operador). Não herdar premissa de projeto-modelo sem checar se a escala é a mesma.
  O FC medido das áreas comuns com pico de 10 s (0,11) não serve de referência para as unidades: a
  janela de 10 s captura partida de elevador, não a demanda de 15 min.

### Ferramentas/método validados nesta sessão
- WSL: drive Windows (`E:`/`C:`) desmonta entre turnos; remontar com `sudo mount -t drvfs E: /mnt/e`.
- Caminhos Windows do operador → converter para `/mnt/<letra>/...`.
- ~~HTML→PDF profissional: `chromium-browser --headless --print-to-pdf`~~ **SUPERADO (2026-07-02).**
  NÃO usar chromium para gerar o PDF do relatório/laudo. O método oficial é a skill `mvc-relatorio-tecnico`
  (pipeline ReportLab, design Tecnnika nativo). Ver Categoria 13 (R13.1) e o contrato de output em
  `data/report-output-contract.md`. Chromium só serve para pré-visualizar HTML, nunca como entregável.
- Design-system Tecnnika reproduzido em CSS (para preview) e, para o PDF final, via classes do HTML-contrato
  da skill (capa navy+barra sky, seções, tabelas header-navy, callouts, calc-blocks) e em Excel (openpyxl).
- pdftotext retorna vazio em PDF escaneado → usar pdf-vision (imagem).

---

## Categoria 15: Precificação de Levantamento por Matriz de Complexidade

### Aprendizados do orçamento Construtora I — Obra P1 + Obra P2 (2026-07-24)

Precificação de **dois levantamentos de material** (não engenharia de valor) sob incerteza de
escopo, com pedido do operador de **preço diferenciado por obra** e um objetivo específico:
*descobrir se o preço praticado (R$9-10k/obra) está barato, justo ou caro vs o esforço real.*
Sem erro técnico — os aprendizados foram de **método de precificação** e um **blindspot de homônimo**
que quase envenenou o cálculo.

### O que se fez CERTO (virou método reusável)

Reusou-se a **Matriz de Complexidade** criada no lote Construtora C/Construtora V (`construtora-v-4projetos/matriz-precificacao.md`)
em vez de reinventar (IDS: REUSE > CREATE). Método: 5 drivers ponderados (D1 Volume .30 /
D2 Fragmentação .25 / D3 Repetição-inversa .20 / D4 Sistemas .15 / D5 Fase .10), ancorados numa
obra de referência (Obra S R$20k, índice 2,575 → taxa R$/ponto). Índice × taxa = valor.

### Regras autoimpostas

- **R15.1 — HOMÔNIMO DE EMPREENDIMENTO É ARMADILHA (reforço R1.4/R12.3).** Dois projetos podem ter
  o MESMO nome e serem clientes/obras fisicamente diferentes. O "Obra A" da Construtora I (cód. 4006, RDZ,
  384 un) é homônimo do "Obra A" do lote Construtora C/Construtora V (Serraria Augusto SPE, ~160 un) — reusar o
  preço de um no outro seria erro grosseiro. **Antes de reusar qualquer preço/porte de um projeto
  com nome parecido, confirmar cliente + código de prancha + incorporadora.** Reusar o MÉTODO
  (matriz) é correto; reusar o VALOR de um homônimo é o erro-mãe.

- **R15.2 — DECOMPOR A TAXA QUANDO O ESCOPO DIFERE DA ÂNCORA.** A âncora (Obra S) incluía
  Levantamento + Reengenharia; o Construtora I é só levantamento. Não usar a taxa cheia — decompor
  (levantamento ≈ 60% do esforço Lev+Reeng, faixa 55-65% declarada) e usar só a fração relevante.
  Rodar sensibilidade e declarar a premissa (R10.3). Sobrecobrar por escopo que não existe é o
  espelho de inflar ganho (R4.5).

- **R15.3 — FASE DO PROJETO NÃO É DRIVER DE PREÇO; É OBSERVAÇÃO.** Decisão do operador (2026-07-24):
  a base de orçamento é sempre **executivo liberado à obra** (padrão). Se o material está em
  anteprojeto, isso NÃO penaliza nem desconta o preço — vira **observação na proposta** ("se optar
  por anteprojeto, parte será inferida, não levantada; decisão do cliente"). Neutralizar D5 na
  matriz (usar a nota-base de executivo nos dois). Penalizar por anteprojeto seria assumir a decisão
  que é do cliente.

- **R15.4 — SANIDADE DIMENSIONAL DUPLA TAMBÉM NA PRECIFICAÇÃO (aplica R2.1 a preço).** Não cravar
  valor por um caminho só. Cruzar o método por índice com um segundo independente (ex.: R$/unidade
  ancorado na mesma obra-ref). Se batem na mesma ordem de grandeza, o número tem chão; se divergem,
  investigar a causa antes de cravar. No Construtora I: índice deu R$11,5k, R$/unidade deu R$7-9k → mesma
  ordem, com divergência explicada (índice via fragmentação, por-unidade não).

- **R15.5 — O CONSELHO CALCULA, O OPERADOR CRAVA O PREÇO (reforço R3.4/R4.5).** A matriz entrega o
  esforço e o veredito (barato/justo/caro); o preço final é decisão do operador. Nunca inventar o
  preço "por ele". No Construtora I o método apontou subpreço (~R$11,5k vs R$9-10k praticado) e o operador
  cravou R$11,5k avulso / R$10,35k pacote (10% off) — a matriz informou, ele decidiu.

- **R15.6 — ESTRUTURA ESCOPETA (avulso + pacote) VALIDADA.** Para múltiplas obras do mesmo cliente,
  oferecer preço avulso por obra E preço de pacote com desconto (padrão herdado do lote Construtora C). No PDF:
  box de investimento (valor avulso) + box de oferta de pacote destacado. Confirmar a MATEMÁTICA do
  desconto por script, nunca de cabeça (erro cometido nesta sessão: "economia R$1.600" quando era
  R$2.300 = 2 × R$1.150; pego pelo recálculo — R2.4).

- **R15.7 — NOME DE ARQUIVO DA PROPOSTA (decisão do operador, 2026-07-24).** Todo PDF de proposta
  salvo deve seguir `{código TNK} - {Obra} - R{revisão 2 dígitos}.pdf`. Ex.:
  `TNK-202607-063 - Obra P2 - R00.pdf`. Primeira emissão = R00; incrementar (R01, R02…)
  a cada revisão da mesma proposta. Nunca usar nome genérico. Gravado também como regra absoluta
  nº 9 da skill `mvc-proposta-tecnica` (fonte da verdade para toda proposta futura).

- **R15.9 — SQUAD É O GERADOR OFICIAL DE PROPOSTAS (decisão do operador, 2026-07-24).** Este squad
  passa a ser a via oficial de geração de propostas comerciais Tecnnika (levantamento, consultoria,
  análise crítica). Artefatos canônicos: `scripts/gerar-proposta.py` (single-obra, cliente/contato
  parametrizados), `scripts/gerar-proposta-pacote.py` (multi-obra com pacote), tasks `gerar-proposta.md`
  e `gerar-proposta-pacote.md`. Follow-up do pipeline comercial em `data/pipeline-comercial.md`
  (atualizar a cada proposta gerada/enviada/fechada). Toda proposta segue R15.1-R15.8. Rota de entrada:
  `@council-chief` → "gerar proposta" / "orçar" / "cotação".

- **R15.10 — PROPOSTAS AO MESMO DESTINATÁRIO PRECISAM SER COERENTES ENTRE SI.** Origem: Obra V ×
  Obra A (2026-09-22). O operador levantou o risco antes de cravar: *"eu mandei o do Obra A em
  R$ 20.700. Se o Obra V for mais complexo e eu mandar R$ 18.500, pode pegar mal."* Ambas iam ao
  **mesmo engenheiro da Construtora C**. Antes de emitir a segunda proposta para um cliente que já recebeu
  outra, **rodar a matriz nas duas e comparar a razão de índice contra a razão de preço**. No caso:
  índice 2,605 / 2,985 = 87,3%; preço 18.500 / 20.700 = 89,4% — em cima da proporção, portanto
  defensável. Se o preço relativo destoar do índice relativo, ou se ajusta o valor ou se prepara a
  justificativa **antes** de o cliente perguntar.
  **Armadilha associada — leitura invertida por unidade:** o Obra V tem MAIS unidades que o Obra A
  (272 × 162), então por "R$/unidade" o número parece barato (R$ 64 × R$ 128) enquanto por
  complexidade está correto. Mais unidades com alta repetição (*"TIPO 8x"*) custam menos esforço que
  menos unidades em 89 pranchas executivas. A defesa é declarar no documento que **o valor reflete a
  complexidade do levantamento, não o número de unidades** — frase que já vinha do Obra A e foi
  mantida. Precedente do pacote Construtora C (2026-08-08): a inversão preço × unidades foi justamente o
  argumento que sustentou o fechamento sem redução.

- **R15.11 [desde 2026-10-09 o DWG é legível — ver Categoria 23] — DWG ILEGÍVEL NÃO IMPEDE PRECIFICAR; O NOME DO ARQUIVO É EVIDÊNCIA.** Origem: Obra V
  (2026-09-22). O operador entregou 64 DWG, que o conselho não abre. Em vez de pedir conversão ou
  travar, o escopo saiu de duas fontes legítimas: (a) **nomenclatura dos arquivos** — prefixo de
  obra, sigla de disciplina, fase (AP/PR/PE/EX) e revisão estão todos no nome; (b) **levantamento
  anterior em PDF** da mesma obra. Isso basta para contagem por disciplina, detecção de mudança de
  fase e drivers D1/D2. **Não basta** para D4 (sistemas) fino nem para qualquer afirmação sobre
  conteúdo de prancha — esses seguem ancorados no levantamento anterior, e o que não houver fica
  declarado como pendente. Registrar no `state.json` que a contagem veio de nome de arquivo, não de
  leitura.

- **R15.12 — NA NEGOCIAÇÃO, CORTAR QUANTIDADE ANTES DE CORTAR O PREÇO UNITÁRIO ABAIXO DO PISO.** Origem: Obra U /
  Construtora C (2026-10-08). Suprimentos pediu 35 visitas de fiscalização a R$ 3.000 com deslocamento SP–FLN incluso; o modelo
  de custo por visita mostrou R$ 420 líquidos por dia útil no cenário realista e prejuízo em alta temporada. O operador
  manteve o unitário acima do piso (R$ 4.500) e reduziu para 24 visitas: total do pacote R$ 154 mil contra os R$ 151–167
  mil da conta deles. Em serviço com custo fixo por evento (viagem), o preço unitário tem piso; o que se negocia é a
  quantidade. Antes de responder a uma contraproposta: (1) conferir q × u de cada linha (aqui 8 × 3.000 estava escrito
  como 40.000); (2) listar o escopo que entrou junto com o corte (diligência, documentação); (3) colocar as condições
  que travam o valor (mobilização única, diligência só na região, nova ida orçada à parte).

- **R15.8 — BÔNUS DE REENGENHARIAS EM PROPOSTA DE LEVANTAMENTO (decisão do operador, 2026-07-24).**
  Toda proposta de LEVANTAMENTO deve oferecer, como **bônus sem custo**, a **análise de
  reengenharias aplicáveis ao projeto, caso existam** — âncora de valor que diferencia a Tecnnika.
  Redação NON-NEGOTIABLE: condicional ("caso existam"), sem cravar quantidade nem economia, com a
  ressalva "quando não houver oportunidade relevante, isso também é informado com transparência"
  (R10.2/R6.1 — não gerar promessa que vira obrigação nem expectativa de número). No PDF: box verde
  (semântica de ganho) na página de investimento + item nas condições comerciais. O termo é
  **reengenharias** (vocabulário do conselho, R5.4), nunca "engenharias de valor" no texto ao cliente.
  Implementado em `construtora-i-obra-p/reports/gerar_construtorai.py` (função `bonus_box`).

---

## Categoria 16: Escopo do Pedido e Inferência Não Autorizada (NON-NEGOTIABLE)

### Erro cometido no Obra S — Relatório de Pendências (2026-07-30)

O operador mandou dois caminhos de pasta com **um pedido explícito e delimitado**:
*"na seção de documentos analisados, considerar esses projetos"* — ou seja, **pegar os nomes
das pranchas** e montar a lista. Nada além disso.

O que eu fiz além do pedido:

1. **Abri as pranchas e comecei a analisar o projeto**, tratando os arquivos como fonte de
   verdade para revalidar as pendências que o operador já havia levantado.
2. **Achei o diagrama unifilar do QDC-TA (PJB-ELE-PE-206)** — completo, com barramento 400 A,
   alimentação do QMC-1, DPS Classe I e todos os circuitos — e concluí que a pendência 8.1 do
   operador ("não foram localizados os diagramas dos quadros dos condomínios") estava
   **imprecisa**.
3. **Reescrevi a pendência do operador por conta própria**, restringindo-a a "demais torres e
   áreas comuns externas", e ainda inseri um box afirmando que o diagrama existia e era completo.
4. **Criei duas seções inteiras não solicitadas** (2.3 "Observações sobre a documentação
   recebida" com auditoria de códigos duplicados, e 2.4 "Escopo da documentação analisada"),
   nenhuma delas pedida.
5. Estava prestes a repetir o mesmo com os itens 8.5 e 8.6 (salas de medição e quadros de
   medidores) quando o operador me interrompeu.

**A inferência estava ERRADA.** Existem **mais de 20 quadros no condomínio sem diagrama**. Eu vi
UM diagrama (QDC-TA, de UMA torre) e generalizei para a categoria inteira. A amostra não
sustentava a conclusão em nenhuma hipótese — bastava contar os quadros do empreendimento antes
de abrir a boca. O operador: *"Hoje, o que tu ia fazer é cagada."*

Consequência real evitada pelo operador: o relatório sairia **enfraquecendo uma pendência
legítima na frente do projetista**, dando a ele munição para dizer que a Tecnnika não leu o
projeto direito. Dano de credibilidade direto, em documento assinado com CREA.

### Regras autoimpostas

- **R16.1 — O PEDIDO DELIMITA O ESCOPO. FAZER O QUE FOI PEDIDO, NADA ALÉM (NON-NEGOTIABLE).**
  Quando o operador manda um arquivo, uma pasta ou um caminho com uma instrução específica
  ("considera esses projetos na seção X", "tira esse trecho", "ajusta esse item"), o insumo
  serve **àquele pedido e a mais nada**. Receber um caminho de pasta NÃO é autorização para
  auditar o conteúdo, revalidar itens já fechados ou reabrir seções que o operador não citou.
  Material recebido ≠ mandato de reanálise.

- **R16.2 — NUNCA ALTERAR CONTEÚDO DO OPERADOR POR INFERÊNCIA PRÓPRIA.** As pendências,
  observações e colocações que o operador levantou são **dele**. Ele viu o projeto, conhece a
  obra, tem o contexto de campo (reforça R1.3: a leitura do cliente prevalece). Se surgir
  evidência que aparente contradizer uma colocação dele, o caminho é **comunicar**, nunca
  **editar**. Reescrever a pendência do operador sem consultá-lo é o erro-mãe desta categoria.

- **R16.3 — ANTES DE COMUNICAR, IR A FUNDO E CONFIRMAR (o passo que eu pulei).** Bateu a dúvida,
  o fluxo obrigatório é:
  1. **Investigar de verdade** — não parar na primeira evidência que confirma a suspeita.
     Perguntar: *"qual é o universo total do que estou avaliando?"* (aqui: quantos quadros o
     condomínio tem? 20+, e eu tinha visto 1).
  2. **Testar a amostra contra o universo** — 1 caso NUNCA autoriza conclusão sobre a categoria
     (é o mesmo erro de R10.4, agora aplicado no sentido inverso: extrapolar de 1 achado para
     "a pendência não procede").
  3. **Só então decidir se vale comunicar.** Se depois de ir a fundo a observação continuar de
     pé, **comunicar e esperar a decisão do operador**. Se não continuar de pé, calar e seguir
     o pedido original.
  Comunicar sem investigar gera ruído; alterar sem comunicar gera erro no documento assinado.

- **R16.4 — COMUNICAR ≠ ALTERAR. A DECISÃO É SEMPRE DO OPERADOR (reforça R15.5).** Mesmo com a
  investigação a fundo concluída e a evidência sólida, o conselho **apresenta o achado e
  aguarda**. Não aplica a mudança "já deixando pronto para ele ver". O operador crava; o
  conselho instrui. Padrão de comunicação: *"Encontrei X (evidência literal + universo
  verificado). Isso aparenta afetar o item Y que você levantou. Quer que eu ajuste, mantenha
  como está, ou investigue mais?"*

- **R16.5 — ASSUMIR INCOMPETÊNCIA DO OPERADOR É O MESMO ERRO DE R10.2, INVERTIDO.** A R10.2 manda
  perguntar *"por que um projetista competente faria isso?"* antes de apontar erro no projeto.
  Vale igual para o operador: **"por que um engenheiro competente, que esteve no projeto,
  escreveria essa pendência?"** Se a resposta plausível for "porque ele viu o conjunto inteiro e
  eu vi um pedaço", a colocação dele está certa e a minha leitura é que está incompleta.

- **R16.6 — SINAL DE ALERTA: ESTAR PRESTES A "MELHORAR" O TRABALHO DO OPERADOR.** Quando me pegar
  formulando "na verdade isso não procede", "isso está impreciso", "vou refinar o que ele
  escreveu" sobre conteúdo que o operador produziu — **parar imediatamente**. Esse impulso é o
  gatilho da categoria. Rodar R16.3 (investigar a fundo) e R16.4 (comunicar, não alterar).

- **R16.7 — NÚMERO DO PEDIDO QUE NÃO FECHA SE PERGUNTA, NÃO SE CONSERTA NEM SE COPIA.**
  Origem: Obra A R01 (2026-09-09). O pedido trazia "20 dias úteis no total, 5 du para a análise
  e 1 du para o levantamento e EAP" — os parciais somavam **6**, não 20. Há sempre duas saídas
  erradas e uma certa:
  1. **Copiar literalmente** ("1 du" no PDF) — leva incoerência aritmética a documento assinado
     com CREA, e um cronograma que a própria matriz de prazo do projeto mostra ser impossível.
  2. **Consertar por inferência** (assumir 15 du sozinho, porque "obviamente" é o que fecha) —
     é R16.2: alterar conteúdo do operador sem consultar. O plausível não é o autorizado.
  3. **Perguntar** — apresentar a conta que não fecha, oferecer as leituras possíveis e deixar
     ele cravar (R15.5/R16.4). Foi lapso; ele confirmou 15 du em segundos.
  Gatilho mecânico: **sempre somar os parciais contra o total antes de escrever qualquer
  decomposição** (prazo, valor, quantidade, percentual). Se não fecha, é pergunta — nunca
  arredondamento silencioso nem cópia literal. Vale também no gerador: decomposição nova
  ganha `assert` que trava a soma (R17.13/R21.6).

### Preditor de violação (heurística rápida)

> **Violação = (recebi insumo para tarefa delimitada) × (comecei a analisar além da tarefa) ×
> (encontrei algo que "contradiz" o operador) × (alterei sem perguntar).** Se os quatro sinais
> acendem, o dano já está no documento. O ponto de corte correto é o segundo sinal.

---

---

## Categoria 17: Orçamento de Execução de Obra e Manipulação de Planilha do Operador

### Origem — Obra E / NOAH (2026-08-02 a 04)

Primeiro trabalho do conselho em **orçamento de execução de obra** (não engenharia
de valor, não levantamento): ponderar mão de obra por pavimento, quebrar em pacotes
de serviço e gerar duas propostas comerciais. Sem erro técnico no resultado; os
aprendizados foram de **método de ponderação** e, principalmente, de **respeito ao
artefato do operador**.

### 17.1 — Ponderação de MO por pavimento

- **R17.1 — A MATRIZ DE COMPLEXIDADE NÃO SE APLICA A EXECUÇÃO DE OBRA.** A matriz
  (Categoria 15) foi calibrada para esforço de escritório (levantamento/reengenharia),
  ancorada no Obra S. Orçamento de execução com MO tem outra lógica: produtividade,
  composição por serviço e ponderação entre pavimentos. Não reusar a matriz por
  analogia — reusar o *princípio* (pesos ancorados em evidência), não o instrumento.

- **R17.2 — CADA DISCIPLINA TEM SUA PRÓPRIA CURVA DE PESO.** No LEAF, elétrica e
  hidráulica divergiram radicalmente: elétrica com subsolo dominante (58,8% — 15
  quadros, centro de medição, gerador, 9 quadros de bomba); hidráulica com o térreo
  empatando com o subsolo (35,1% × 26,2%, porque o térreo recebe todas as prumadas e
  o coletor predial). **Um peso único para as duas disciplinas erra nos dois extremos.**

- **R17.3 — PESO SE ANCORA EM INDICADORES INDEPENDENTES QUE CONVIRJAM (aplica R15.4).**
  Elétrica: nº de quadros, pontos de luz, pontos estimados e densidade documental da
  prancha. Hidráulica: callouts AF/HS + densidade documental. Quando 4 indicadores
  independentes apontam a mesma curva, o peso tem chão. Se divergirem, investigar
  antes de cravar. **Callout/densidade é proxy de complexidade — NUNCA metragem.**
  Declarar isso explicitamente.

- **R17.4 — DESCONTO DE ESCOPO EXECUTADO INCIDE ONDE ELE EXISTE, NÃO NA DISCIPLINA
  INTEIRA.** No LEAF só o subsolo tinha enterrado executado; o térreo estava
  integralmente por fazer. Como o subsolo é o único pavimento onde a **água fria
  domina** (59% dos callouts, tudo aparente) e o térreo é **84% hidrossanitário**,
  descontar a disciplina inteira teria evaporado o pavimento mais pesado da fase.
  Antes de aplicar desconto: perguntar **onde** e **em que proporção**.

- **R17.5 — O NÚMERO QUE O OPERADOR PASSA PODE JÁ SER LÍQUIDO DAS EXCLUSÕES.**
  Erro cometido: descontei SPDA e telecom de uma base que **já era líquida** desse
  escopo — desconto duplo. Antes de aplicar qualquer redução sobre um valor do
  operador, **perguntar se ele já está líquido**. Quando o escopo já foi descontado
  na origem, o que muda é a **descrição** dos pacotes, não o valor.

- **R17.6 — PESO SUPERDIMENSIONADO SE CORRIGE REALOCANDO, NÃO REDUZINDO O TOTAL.**
  Quando o operador diz "esse item está inchado" com total travado, reduzir o item e
  **migrar a diferença** para onde o serviço realmente acontece — com justificativa
  técnica. No LEAF, o excesso do SPDA virou o pacote "Equipotencialização e
  aterramento dos quadros" na elétrica (que é serviço de eletricista, não de equipe
  de SPDA — parte do inchaço vinha dessa fronteira errada).

- **R17.7 — VERIFICAR O PORTE RELATIVO ANTES DE ACEITAR SPLIT 50/50.** Ia levantar
  como problema que as torres eram diferentes (Obra E +32% de elétrica, Ferreira
  +15% de hidráulica) — mas no somatório o porte empatou (0,985). A premissa do
  operador estava certa e ganhou evidência. **Medir antes de contestar** (R16.3).

### 17.2 — Manipulação de planilha do operador (NON-NEGOTIABLE)

Três erros nesta sessão, todos por reescrever em vez de preencher:

- **R17.8 — MAPEAR AS COLUNAS DO ORIGINAL ANTES DE ESCREVER.** Escrevi o total na
  coluna J; no arquivo do operador o total é a **coluna H** e I/J não são usadas.
  Resultado: "duas colunas novas" com números soltos. **Ler o header de contrato
  (linha de `Qtde/Und/MO/Mat/Unit/Total`) e mapear cada índice ANTES de qualquer
  escrita.**

- **R17.9 — NUNCA ALTERAR LARGURA DE COLUNA, ALTURA OU ESTILO DO ARQUIVO-FONTE.**
  Reescrevi as 10 larguras sem necessidade. O layout é do operador; o conteúdo é que
  muda. Validar ao final comparando **coluna a coluna** com o original.

- **R17.10 — DESFAZER MERGES DO CORPO ANTES DE REESCREVER (bug caro).** `delete_rows`
  **não remove células mescladas**. Merges do rodapé original (ex.: `A155:B158`)
  sobreviveram e **engoliram descrições** das linhas novas — R$ 111 mil sumiram da
  soma. Sempre: `unmerge_cells` de todo range que comece abaixo do cabeçalho, e só
  então reescrever.

- **R17.11 — VALIDAR XLSX GERADO POR RECÁLCULO INDEPENDENTE (aplica R12.12).**
  Conferir: (a) soma dos itens folha = total esperado; (b) coerência pai/filho em
  todos os níveis; (c) **nenhuma linha com valor sem item/descrição** (sintoma do
  merge remanescente); (d) larguras idênticas ao original.

### 17.3 — Geração da proposta a partir da planilha

- **R17.12 — A PLANILHA É A FONTE DE VERDADE; NADA DE VALOR HARDCODED.** O operador
  edita entre as rodadas (no LEAF houve reponderação e depois desconto linear de 10%).
  Derivar tudo da planilha — inclusive o sinal de 5%, que deve ser **calculado**.
  Assim, regerar é trocar o caminho e rodar.

- **R17.13 — TRAVAS `assert` NO GERADOR ANTES DE PRODUZIR O PDF.** Total esperado,
  coerência do bloco de execução e contagem de itens. Pegaram dois erros reais:
  divergência de R$ 1.812,28 e contagem 193 × 195.

- **R17.14 — AUDITAR A C&E: ITENS SEM MARCAÇÃO E COM MARCA DUPLA.** Nas duas
  planilhas do LEAF havia 3 sem marcação e 1 com marca dupla. **Item sem definição
  contratual é exposição jurídica** — levantar sempre, e resolver com o operador.

- **R17.15 — OBSERVAÇÃO DA C&E É COLUNA PRÓPRIA.** As observações definem limite de
  escopo ("apenas previsão, pontos plugados", "somente barrilete inferior"). Diluídas
  na descrição atrás de um travessão, o operador lê como ausentes — e na prática
  estão. Tabela: **Descrição · Observação · Situação**.

- **R17.16 — VALIDAR CONTEÚDO DE TABELA POR RENDER, NUNCA POR BUSCA DE STRING.**
  O motor desenha texto solto; a extração intercala colunas e quebra as frases.
  Meu script reportou 23 de 27 observações como ausentes — **todas estavam lá**.
  Busca de string serve para valores isolados (totais, código), não para célula.

- **R17.17 — CARDS DE RESUMO PRECISAM FECHAR A CONTA.** Se o total tem card, todas
  as parcelas precisam ter. Exibir "Torre A + Torre B + Total" sem o card de
  consumíveis faz o leitor somar e não bater.

### Preditor de retrabalho (heurística rápida)

> **Retrabalho = (reescrevi o layout do operador em vez de preencher) OU
> (usei valor que não veio da fonte) OU (validei tabela por busca de string).**
> Os três estiveram presentes nesta sessão e os três geraram uma rodada extra.

---

## Categoria 18: Texto Truncado e Estouro de Margem em Componentes do Motor

### Origem — Proposta Obra N TNK-202608-060 (2026-08-24)

Dois defeitos visuais pegos pelo operador na revisão do PDF, ambos com causa no
motor da skill `mvc-relatorio-tecnico` (não no conteúdo):

1. **Subtítulo da capa encostando na margem direita.** `render_cover` desenhava o
   subtítulo com `t()` numa linha única, sem quebra. Subtítulo longo estourava a
   largura útil e colava na borda.

2. **Descrições do `phase-timeline` cortadas no meio da palavra.** O renderer fazia
   `line.strip()[:34]` — truncamento fixo por contagem de caracteres, sem reticências
   e sem relação com a largura real da coluna. Títulos longos de fases vizinhas também
   se sobrepunham.

**Agravante de método:** na primeira rodada eu vi o truncamento do timeline na
conferência via pdf-vision e **contornei** adicionando uma tabela de etapas abaixo,
em vez de corrigir a causa. Contornar não é corrigir — o defeito continuou no PDF
entregue e o operador teve que apontar.

### Regras autoimpostas

- **R18.1 — DEFEITO VISTO NA CONFERÊNCIA É DEFEITO A CORRIGIR, NÃO A CONTORNAR.**
  Se a inspeção via pdf-vision revela texto cortado, sobreposto ou fora de margem, a
  ação é corrigir a causa no motor. Adicionar um elemento compensatório (tabela, nota,
  repetição da informação) mantém o defeito no documento e ainda duplica conteúdo.

- **R18.2 — NUNCA TRUNCAR TEXTO POR CONTAGEM FIXA DE CARACTERES.** Quebra de texto se
  faz por `stringWidth` contra a largura real disponível do componente. `[:N]` corta no
  meio da palavra, não sinaliza o corte e ignora a fonte/corpo em uso. Quando o corte
  for inevitável, sinalizar com reticências.

- **R18.3 — TODO TEXTO LIVRE EM COMPONENTE DE LARGURA FIXA PRECISA DE WRAP.** Capa
  (subtítulo), timeline (título e descrição), cards e badges recebem conteúdo de
  tamanho variável. Antes de usar `t()` direto, verificar se o texto pode exceder a
  caixa — e aplicar quebra por largura quando puder.

- **R18.4 — ALTURA DO BLOCO ACOMPANHA O WRAP.** Ao permitir múltiplas linhas num
  componente, atualizar também a altura reservada (`chk()` e o retorno do renderer),
  senão o bloco seguinte invade o espaço.

- **R18.5 — ALTERAÇÃO NO MOTOR COMPARTILHADO EXIGE TESTE DE REGRESSÃO.** `helpers.py`
  serve todos os laudos e propostas do squad. Após qualquer correção, regenerar um
  documento consolidado (ex.: laudo Obra H R01, 16 páginas) e confirmar que o número
  de páginas e a diagramação não mudaram.


### Extensão do motor — cores por coluna (2026-08-24, Obra N)

- **R18.6 — COLUNA DE RESPONSABILIDADE PRECISA DE DISTINÇÃO VISUAL, NÃO SÓ DE RÓTULO.**
  Em proposta com divisão de custo entre partes (morador × condomínio, cliente ×
  fornecedor), colunas monocromáticas obrigam o leitor a conferir o cabeçalho a cada
  linha. Solução implementada no motor: atributo `data-colcolors="4:sky,5:teal"` no
  `<table>` — pinta a faixa de acento no cabeçalho e os valores daquela coluna na cor
  indicada. Célula vazia ("—") permanece neutra. Paleta ganhou `TEAL #1B7F8C`
  (azul-petróleo) como segundo tom, harmônico com NAVY/SKY do design Tecnnika.
  Nunca usar emoji/ícone para isso — cor e faixa bastam e mantêm o tom do documento.

- **R18.7 — RESUMO DE BLOCO VEM ANTES DO DETALHAMENTO, NÃO DEPOIS.** Quando uma seção
  tem N itens detalhados em subseções, o consolidado deve abrir a seção ("os itens
  tratam de:" + tabela + cards), e as subseções detalham cada um. Colocar o subtotal
  logo depois do último item detalhado confunde: o leitor não sabe se aquele total é
  do item que acabou de ler ou da seção inteira. Origem: feedback do operador na
  proposta Obra N Fase 2.

- **R18.8 — CONSOLIDADO GERAL É SEÇÃO PRÓPRIA.** O total que soma escopo base +
  opcionais não pode ficar dentro da seção de opcionais — vira seção de mesmo nível
  ("Resumo Geral do Investimento"), com cards e tabela completa. Dá peso institucional
  ao número final e evita que pareça subtotal de opcionais.


### Anti-órfão e margens verticais (2026-08-24, proposta elevadores)

- **R18.9 — BLOCO COESO CURTO NÃO ANCORA TÍTULO.** O keep-with-next parava de
  acumular altura ao encontrar o primeiro bloco `COESO` (box/cards/timeline). Um
  `metric-cards` de 1 card tem ~27mm: o título de seção cabia no rodapé com o card,
  e todo o resto quebrava para a página seguinte — órfão que o detector por
  contagem de linhas não pegava. Correção no motor: bloco coeso só encerra a
  reserva se `acc >= 45mm`; abaixo disso continua acumulando. Piso do header de
  **seção (nível 1) elevado para 38mm** (era 22mm para todos os níveis).

- **R18.10 — DETECTOR DE ÓRFÃO POR CONTAGEM DE LINHAS É INSUFICIENTE.** Contar
  linhas de corpo abaixo do título no texto extraído não detecta título isolado no
  rodapé quando o pouco conteúdo que o acompanha é um bloco gráfico. Detector
  correto usa **posição vertical**: `top/altura > 0,62` combinado com poucas
  palavras abaixo. Filtrar por `x0 < 70pt` (início de linha) evita falso positivo
  em referências dentro de célula ("IT-41 5.9", "Lei 18.403") e em listas numeradas.

- **R18.11 — MARGENS VERTICAIS: MEDIR O `y` REAL, NÃO O TEXTO EXTRAÍDO.** Ao
  diagnosticar "cabe ou não cabe na página", o `bottom` da última palavra extraída
  subestima a ocupação (boxes têm altura além do texto). Instrumentar o gerador e
  imprimir o `y` que chega ao renderer é o único diagnóstico confiável — no caso,
  o texto sugeria 42mm livres quando o `y` real dava 39mm.

- **R18.12 — RECUPERAR ESPAÇO NA ORDEM: bloco → margem → gap.** Para fazer um bloco
  final caber sem espremer o conteúdo: (1) compactar o próprio bloco (folgas
  internas), (2) reduzir `BOTTOM_LIMIT` (margem inferior ociosa), (3) reduzir `GAP`
  entre blocos. Nesta sessão: assinaturas 70→38mm de reserva, BOTTOM_LIMIT 20→12mm,
  GAP 6→5mm. Ganho agregado ~1 página em documentos longos (Obra H 16→15,
  proposta Fase 2 14→13) sem alteração de conteúdo.


### Extensão do motor — escape de célula e alinhamento de logos (2026-08-31, Obra N)

- **R18.13 — TEXTO DE CÉLULA VAI ESCAPADO AO `para()`; `&` SOLTO VIRA ENTIDADE.** "R&A Extintores"
  renderizava como **"R&A; Extintores"**: `render_table` passa ao `Paragraph` o texto já desescapado
  por `get_text()`, e o mini-markup do ReportLab lê o `&` cru como início de entidade. Corrigido no
  motor com `esc_cell()`, que escapa **apenas** o `&` que não inicia entidade válida (preserva
  `&amp;`, `&lt;`, `&#160;`) e não afeta markup intencional — aplicada nas duas passagens de célula
  (medição e desenho). Nomes de fornecedor com `&` são comuns; testar sempre que houver um.

- **R18.14 — PAR DE LOGOS SE ALINHA PELO CENTRO VERTICAL, NUNCA POR DESLOCAMENTO FIXO.** `draw_logo`
  ancora pelo topo; com proporções diferentes (Tecnnika 2,844 × Empresa P 5,220) as alturas ficam
  14,06mm × 4,21mm na capa, e a compensação fixa de 2mm deixava **3,93mm de desalinhamento na capa e
  3,25mm no header** — visível, e apontado pelo operador. Corrigido com `draw_logo_centered()`, que
  centra o segundo logo no centro vertical real do primeiro: vale para qualquer par, sem constante
  calibrada por asset. Resultado medido no PDF: **0,000mm**.

- **R18.15 — DEFEITO VISUAL SE MEDE, NÃO SE ESTIMA (complementa R18.11).** Ao receber "está
  desalinhado", extrair as posições reais do PDF (`page.images`, `top`/`bottom`) e calcular o desvio
  em mm antes e depois. Confirma o relato do operador com número, orienta a correção e comprova o
  resultado — em vez de ajustar constante por tentativa até "parecer certo".


- **R18.16 — `<br/>` EM CÉLULA SE PRESERVA; `_clean()` COLAPSAVA.** Razão social + CNPJ na mesma
  célula saíam emendados numa linha ("Empresa P Ltda CNPJ 00.000.000/0001-00")
  porque `_clean()` fazia `get_text(" ")` e transformava o `<br/>` em espaço. O `Paragraph` do
  ReportLab **entende `<br/>` nativamente** — a correção é o `_clean()` dividir o conteúdo pelos
  `<br/>`, limpar cada parte e rejuntar com `<br/>` (aplicando `esc_cell` em cada pedaço, que é
  idempotente). Usar sempre que a célula tiver dois níveis de informação (nome + documento,
  item + observação).

- **R18.17 — O MOTOR HONRA NO MÁXIMO 1 `page-break`; QUEBRA DE TABELA SE RESOLVE NO `render_table`.**
  Descoberta ao tentar impedir que a tabela de faturamento rachasse entre páginas: o gerador tem a
  flag `honored_pb` e **ignora por design** todo `page-break` além do primeiro (após o índice),
  para o documento fluir com o anti-órfão. Inserir `<div class="page-break">` no HTML **não
  funciona** — e ainda gera dois consecutivos, sintoma que confunde o diagnóstico. A decisão tem
  de estar no motor: `render_table` passou a medir o corpo inteiro e, se a tabela for **curta
  (≤ 120mm)**, reservá-la por completo via `chk()`. Tabelas longas seguem quebrando com repetição
  de cabeçalho.

- **R18.18 — MEDIR O ESPAÇO ANTES DE TENTAR COMPACTAR (aplica R18.11 a tabela).** Antes de
  espremer colunas ou encurtar textos para "fazer caber", extrair do PDF o espaço livre real da
  página e a altura necessária do bloco. No caso: **21,5mm livres contra ~110mm necessários** —
  nenhuma compactação razoável resolveria, e insistir nela degradaria o documento sem resolver o
  problema. A medição apontou direto para a correção estrutural.

- **R18.19 — CÓPIA LOCAL DO MOTOR NÃO RECEBE FIX AUTOMÁTICO (armadilha custosa).** Os projetos
  mantêm cópias do gerador (`pdf_composicao.py`, `pdf_fase2_r02.py`) para carregar a META própria.
  Corrigir o arquivo **oficial** da skill não altera essas cópias: o PDF continua saindo com o
  motor velho e o defeito "não some", o que leva a diagnosticar o problema errado. Após qualquer
  fix em `helpers.py` **ou** no gerador oficial: (1) conferir quais cópias locais existem
  (`grep -c` por um marcador da correção), (2) portar a fix para cada uma, (3) só então regerar.
  Perdeu-se uma rodada inteira nisso.

### Reincidência de R18.3/R18.4 — proposta Obra A TNK-202609-066 (2026-09-08)

Dois estouros de caixa no mesmo documento, ambos por **dimensão fixa com conteúdo
variável** — a família de defeito que R18.2/R18.3/R18.4 já descrevia, agora em
componentes novos (ficha técnica em cards e box de prazo). Os dois foram vistos pelo
operador, não pela minha conferência: eu havia renderizado a página 2 e a 3 e não
medi as bordas.

- **R18.20 — CARD DE FICHA TÉCNICA É COMPONENTE DE LARGURA FIXA (aplica R18.3).**
  Endereço ("Rua Exemplo — Bairro Exemplo, Cidade Exemplo/SC") e porte
  ("3 torres (A, B e C) · 6 pavimentos · 9 unidades por andar") vazaram a borda
  direita. Valor de ficha técnica é texto livre do projeto — **sempre** passa por
  quebra por `stringWidth`, nunca por `drawString` direto. Corrigido com
  `wrap_lines()` (quebra por largura real) + altura da fileira derivada do card
  mais alto, e `fit_font()` nos cards de disciplina (reduz corpo até caber).

- **R18.21 — ALTURA DE BOX SE DERIVA DO CONTEÚDO, NUNCA SE ARBITRA ANTES
  (reforço direto de R18.4).** O box de prazo tinha `PZ_H=30*mm` fixo e o parágrafo
  de 4 linhas atravessou a borda inferior. A ordem correta é: **medir primeiro**
  (`p.wrap()` → `ph`), **depois** desenhar o fundo com `topo + ph + respiro`.
  Escrever `bg()` antes de conhecer a altura do texto é o gatilho do defeito —
  se o `bg()` aparece no código acima do `wrap()`, já está errado.

- **R18.22 — CONFERÊNCIA VISUAL PRECISA OLHAR A BORDA, NÃO SÓ O CONTEÚDO.**
  Renderizei as 4 páginas e li o texto como correto, mas não verifiquei se o texto
  respeitava a caixa. Ao conferir por imagem, checar explicitamente: (a) todo texto
  termina antes da borda direita do seu container; (b) nenhum bloco cruza a borda
  inferior. `pdfplumber` extrai o texto normalmente mesmo quando ele está fora da
  caixa — **a extração não detecta estouro** (por isso R17.16 vale aqui invertida:
  para geometria, a imagem é a prova, não o texto).

### Reincidência de R18.19 e órfão por reserva divergente — Laudo Obra N (2026-09-26)

- **R18.19 reincidiu na cópia Empresa P.** `engine-empresa-p/helpers.py` (usado pelos documentos Empresa P)
  não tinha nenhuma das 4 correções de 31/08 (`esc_cell`, `draw_logo_centered`, `<br/>` em célula,
  tabela curta reservada inteira). Resolvido reconstruindo a cópia como **motor oficial + delta Empresa P**
  (paleta, marca no rodapé, tagline) — o diff contra o oficial passou a ser só a identidade visual.
  Ao gerar qualquer documento Empresa P, conferir antes que o diff seja só isso.

- **R18.23 — A ESTIMATIVA DO KEEP-WITH-NEXT TEM DE SER IGUAL À RESERVA DO RENDER.** Depois que
  `render_table` passou a reservar tabela curta inteira (R18.17), o `estimate_height` do gerador
  continuava estimando cabeçalho + 2 linhas. Resultado: o título cabia no pé da página e a tabela
  saltava sozinha (órfão "4.4 Demais parâmetros"). Correção na causa: função única
  `helpers.table_reserve()` usada pelos dois lados. Regra geral: **toda decisão de reserva de altura
  vive numa função só**, chamada pelo render e pela estimativa. Regressão: PRG-202608-001 idêntica;
  Obra H R01 com as mesmas 16 páginas e maior branco no pé caindo de 54% para 31%.

- **R18.24 — `data-widths` É FRAÇÃO (soma 1), NÃO PERCENTUAL.** Origem: Parecer de Gestão de
  Carga Obra N (2026-09-29). Escrevi `data-widths="22,39,39"`; o motor multiplica cada valor
  por `CW`, e as 5 tabelas estouraram a margem direita. O validador pegou (0 órfãos, mas centenas de
  palavras além da margem). Forma correta: `data-widths="0.22,0.39,0.39"`. Na dúvida sobre um
  atributo do motor, **ler a linha que o interpreta** antes de usar.
- **R18.25 — `phase-timeline` QUEBRA POR LARGURA; `<br/>` NA DESCRIÇÃO É IGNORADO.** Duas
  informações separadas só por `<br/>` saem emendadas ("15 pontos projeto de gestão"). Escrever a
  descrição como frase contínua, com pontuação (":" ou ",") entre as partes.

### Melhorias persistidas no motor (não regredir)

- `render_cover`: subtítulo com quebra automática por `stringWidth` contra `CW`.
- `render_phase_timeline`: título e descrição quebram por largura da coluna
  (`step - margem`), até 2 linhas de título e 3 de descrição, com reticências no
  corte; altura do bloco elevada de 30 mm para 38 mm; `dy` da descrição desloca
  conforme o número de linhas do título.
- `render_table`: parâmetro `col_colors` + atributo HTML `data-colcolors` (cor por coluna).
- Paleta: `TEAL #1B7F8C` adicionado.
- `render_signatures`: reserva 70mm -> 38mm (folgas internas compactadas).
- `BOTTOM_LIMIT`: FH+20mm -> FH+12mm · `GAP`: 6mm -> 5mm.
- keep-with-next: bloco coeso curto não encerra reserva; piso 38mm p/ header de seção.
- `esc_cell()` + uso nas duas passagens de célula do `render_table` (escape de `&` solto).
- `draw_logo_centered()`: 2º logo alinhado pelo centro vertical do 1º (capa e header).
- `_clean()` preserva `<br/>` em célula de tabela (gerador oficial).
- `render_table()`: tabela curta (≤120mm) reservada inteira — não racha entre páginas.
- `table_reserve()`: reserva de tabela única para `render_table` e `estimate_height` (anti-órfão).
- `cover()`: imagem de fundo opcional (`meta["cover"]["bg_image"]`, recortada na proporção A4) com
  degradê NAVY_DK composto via PIL (`_cover_bg`, parâmetros `bg_alpha_top`/`bg_fade_to`). Sem a chave,
  a capa não muda (regressão: PRG-202610-008 com texto idêntico). **Não usar tiras semitransparentes
  para degradê** — a sobreposição nas bordas gera faixas visíveis; compor na imagem. Portado ao oficial
  e à cópia Empresa P (backups `.bak-20261003`).
- Backups em `helpers.py.bak-20260926`, `relatorio-html-antiorfao-reforcado.py.bak-20260926`,
  `helpers.py.bak-20260824`, `.bak-20260824b`, `helpers.py.bak-20260831` e `relatorio-html-antiorfao-reforcado.py.bak-20260824`.

---

---

## Categoria 22: Análise de Reengenharias de Alto Nível — Método Obra A

### Origem — Residencial Construtora V Obra A, Construtora C / Construtora V (2026-10-05 a 06)

86 pranchas, 9 disciplinas, 160 unidades. Resultado: 42 candidatas verificadas → 37 reengenharias no relatório
(R$ 147,7 mil aplicáveis + R$ 305,7 mil a confirmar), 24 alertas, 11 pendências, 22 inconsistências de lista (internas).
Validação do operador: 80 procede, 7 ajustar, 4 descartar, 1 dúvida — **~93% das candidatas sobreviveram**, contra
~36% no Obra M (Categoria 10). O ganho veio do método, não do volume.

### O método (replicar)

- **R22.1 — LER O HISTÓRICO DO CLIENTE ANTES DAS PRANCHAS.** Lições, catálogo e, sobretudo, as validações anteriores do
  mesmo cliente (Obra S `validacao-aplicada.md`, consolidado Construtora C): mostram o que o operador aceita, reenquadra ou
  descarta (compra em escala, AAV, reservação, DPS em prédio alto) e evitam repetir candidatas já recusadas.
- **R22.2 — TEXTO VETORIAL PRIMEIRO, IMAGEM DEPOIS.** `pdftotext -layout` em todas as pranchas dá as listas de material
  com quantidades e as citações literais em segundos; `pdfplumber` dá coordenadas para achar o trecho e recortar. Leitura
  visual (recorte a 200–600 dpi) só onde o texto não existe (SPDA, tabelas de fornecedor, memoriais rasterizados).
- **R22.3 — AGENTES ISOLADOS COM BRIEF COMUM (aplica R8.1).** Um arquivo `BRIEF-AGENTES.md` com fatos confirmados do
  empreendimento, regras de evidência (R10.x, R1.x, R11), catálogo de padrões a cruzar um a um e formato de retorno fixo.
  Um agente por grupo de disciplina (7 no Obra A), em paralelo, cada um devolvendo candidatas com citação literal, cálculo,
  quantidade contada, por que o projetista fez assim e perguntas que destravam valor. O brief pede "ousadia na busca,
  rigor na prova".
- **R22.4 — PREÇOS CENTRALIZADOS, NUNCA NOS AGENTES DE DISCIPLINA.** Agente próprio para preços (SINAPI do mês, coluna do
  estado, segunda fonte de varejo, margem declarada), rodando em paralelo à leitura; agente complementar para os itens
  que faltarem. Os agentes de disciplina devolvem só o delta físico.
- **R22.5 — FONTE ÚNICA DE VALORES COM TRAVAS.** `data_obraa.py`: cada estimativa = quantidade × preço de referência, com
  `assert`; alternativas excludentes marcadas por `grupo` e somadas uma única vez (maior do grupo, ou cenário B aplicável
  + incremento do cenário A como "a confirmar").
- **R22.6 — CONFERIR NO CONTEXTO PRINCIPAL AS AFIRMAÇÕES DE MAIOR VALOR.** Antes de publicar, checar por grep/coordenadas
  as 5–8 afirmações que mais pesam (ex.: QMC-3B no abrigo do QGP por coordenadas; reservatórios em duplicidade nas duas
  disciplinas). Barato e blinda o documento.
- **R22.7 — ARTEFATO DE VALIDAÇÃO EM TRÊS CAMADAS (claude.ai, capacidade `db`).** (1) verificadas, com cards completos;
  (2) **arsenal histórico** — todas as reengenharias já aplicadas pela squad, com veredito contra o projeto
  (aplicável / incorporada / N/A / não verificável / descartada / avaliar); (3) **novas ideias** não verificadas. Mais
  perguntas que destravam valor. Decisões, valor e notas gravados no próprio artefato (o conselho lê direto via
  `ArtifactData`); exportar resumo como reserva. Pedido explícito do operador: *"um arsenal de ideias"*.

### Correções do operador (não repetir)

- **R22.8 — EXPLICAR NO CARD O QUE O DISPOSITIVO PROTEGE.** O operador entendeu que IDR de 63 A exigiria alimentador de
  16 mm². O IDR não protege contra sobrecorrente; quem protege o alimentador é o disjuntor a montante. O card deve dizer
  isso e que o alimentador é mantido; preferir "In igual ou superior a 50 A (63 A comercial)".
- **R22.9 — BIFÁSICO × TRIFÁSICO: MOSTRAR A CORRENTE POR FASE.** Para a mesma carga, a corrente por fase sobe no
  bifásico. Toda proposta de mudança de esquema traz a corrente por fase calculada e a categoria da concessionária que
  fixa disjuntor e seção (CELESC B1 = 50 A bipolar, 10 mm²), condicionada ao quadro de cargas.
- **R22.10 — CITAÇÃO MULTIPRANCHA: ATRIBUIR CADA TRECHO À SUA FOLHA.** O operador não achou "DADOS DO RESERVATÓRIO" na
  HID-001 porque o card citava duas folhas juntas; a citação era da tabela FAZ FORTE. Uma citação = uma folha, explícita.
- **R22.11 — LISTAR TODOS OS ELEMENTOS DO MESMO ARRANJO.** RE da medição citou só o QMC-3B; o QMC-4B (condomínio) estava
  no mesmo abrigo. Ao propor mover/alterar um conjunto, nomear todos os elementos e o que cada um alimenta.
- **R22.12 — NOMENCLATURA DE PAVIMENTO: A DAS PRANCHAS + "ÚLTIMO PAVIMENTO".** O operador conta "térreo ao 5º"; as pranchas
  dizem "Tipo 2º ao 6º". Citar como nas pranchas e acrescentar "último pavimento". Usar a cota informada pelo operador
  (3,20 m teto–reservatório) no cálculo.
- **R22.13 — QUANDO A TECNNIKA FAZ O LEVANTAMENTO, INCONSISTÊNCIA DE LISTA É INTERNA.** Não vai ao cliente nem ganha R$
  ("compra evitada" não existe se nós mesmos levantamos). Vira documento interno de base para o levantamento, com a regra:
  lista de prancha é conferência; prevalece o desenho. Pendências "falta lista de material" também saem do documento ao
  cliente.
- **R22.14 — ALERTA SEM DIAGRAMA NÃO RECOMENDA.** Sem unifilar, o alerta registra a constatação e pede o documento; não
  propõe solução nem "se a RE for recusada, troque por X".
- **R22.15 — ANÁLISE CRÍTICA NÃO É REENGENHARIA.** Correções de conformidade (DPS classe I) vão para o Vol. 2 como
  "a confirmar com o projetista", não como card de economia.

### O relatório (padrão de entrega)

- **R22.16 — DOIS VOLUMES.** Vol. 1 — Relatório de Reengenharias (diretoria/obra): resumo executivo de 1 página (potencial
  aplicável × a confirmar, top 10, aviso de projeto incompleto), escopo e método, um capítulo por disciplina (imagem de
  abertura + tabela-resumo + cards), oportunidades adicionais sem valor, consolidação e próximos passos. Vol. 2 — Análise
  Crítica de Projeto (projetista): documentos pendentes, alertas por disciplina (constatação × recomendação),
  padronização documental, informações a confirmar com o cliente.
- **R22.17 — O CARD DO CLIENTE É ENXUTO.** Campos: situação no projeto (com prancha), proposta, embasamento técnico,
  quantidade (quando informa), pontos de atenção, "Para avançar" (a pergunta que destrava aquela RE, logo abaixo dela) e
  a estimativa com faixa e selo (Aplicável / Depende de confirmação). **Fora do card:** "por que o projetista fez assim",
  cálculo de sanidade, sinergias, códigos internos.
- **R22.18 — COMPONENTE `re-card` NO MOTOR OFICIAL.** Criado nesta análise (helpers.py + gerador, documentado em
  `REFERENCE/componentes.md`). Manter cada card até ~115 mm para caberem dois por página; atenção e "Para avançar" lado a
  lado. Na primeira versão, cards de ~125 mm deram 40 páginas com metade em branco; compactados, 36.
- **R22.19 — IMAGENS: HIGGSFIELD PARA ATMOSFERA, RECORTE DE PRANCHA PARA PROVA.** Capa e abertura de disciplina em
  Higgsfield (`gpt_image_2_5`, paleta navy/sky, "no text"); nas REs-chave, recorte da prancha com o trecho, e anotação
  vetorial (círculo + etiqueta navy) quando o ponto é pequeno. Etiqueta precisa ser legível na largura impressa (fonte
  de ~65 px numa imagem de ~3.000 px), senão some.
- **R22.20 — GLIFOS FORA DA FONTE QUEBRAM SILENCIOSAMENTE.** "CO₂" virou quadrado preto; "•" em componente próprio saiu
  como `(cid:127)`. Escrever "CO2"; marcadores sempre vetoriais. Validar `(cid:` e "■" no PDF final.
- **R22.21 — `import build` COM DOIS build.py NO PATH.** `conteudo.py` põe `../validacao` no `sys.path`, e o `import
  build` pegou o build errado. Carregar módulo-irmão por caminho (`importlib.util.spec_from_file_location`).

---

## Categoria 23: Leitura de DWG — o conselho passa a ler CAD

### Origem — missão do operador (2026-10-09)

*"Eu recebo muito DWG, muitas vezes não tem o PDF. Preciso que você consiga fazer o mesmo que faz
olhando o PDF."* Até aqui o DWG era ilegível para o conselho (R15.11: o escopo saía do nome dos
arquivos). Construída a ferramenta `ler-dwg` (skill global; código em `~/.local/share/dwg-tools/`):
ODA File Converter (DWG→DXF) + indexador próprio sobre ezdxf + renderizador vetorial. Validada
contra o par DWG/PDF do Obra M (ELE-PE-007): **98,4% das palavras da camada de texto do PDF
oficial encontradas no DWG**, e a prancha montada bate com a plotagem oficial.

### Regras autoimpostas

- **R23.1 — SEM PDF NÃO É MAIS SEM LEITURA.** Recebeu DWG, ler com `ler-dwg` na ordem do PDF:
  inventário → textos (citação literal) → blocos/comprimentos → prancha/recorte para confirmar.
  O nome do arquivo (R15.11) continua evidência de escopo, mas deixa de ser a única.
- **R23.2 — INVENTÁRIO ANTES DE QUALQUER CONCLUSÃO: XREF EXTERNA É CONTEÚDO AUSENTE.** Se o DWG
  depende de outro arquivo não entregue, o que está nele não existe para a análise. Pedir o arquivo
  ou o DWG bindado — nunca presumir (R1.2, R10.1).
- **R23.3 — O MODEL SPACE NÃO É A PRANCHA.** O model space costuma ter o pavimento inteiro, mais
  detalhes, vagas de arquitetura e o que o projetista congelou na viewport. Citação e quantidade
  saem com `--layout` (o que a prancha MOSTRA), não do desenho cru.
- **R23.4 — O LEITOR TEM DE REPRODUZIR A IMPRESSÃO DO AUTOCAD.** Erros reais desta construção, cada
  um mudava o conteúdo lido: (a) bloco dinâmico guarda TODOS os estados de visibilidade — sem
  respeitar `invisible=1`, "MOTO", "IDOSO" e "CARGA E DESCARGA" saíam sobrepostos na mesma vaga e
  7.076 entidades fantasmas entravam na contagem; (b) atributo invisível de bloco ("LÂMPADA
  FLUORESCENTE DE 32W") não está na prancha — vale para levantamento, não para citação;
  (c) viewport tem centro relativo ao ponto-alvo e pode ter recorte poligonal; (d) camada congelada
  de um bloco esconde o bloco inteiro; (e) camada não plotável não sai. Qualquer leitor de DWG que
  não faça isso inventa conteúdo.
- **R23.5 — DEFEITO DE BIBLIOTECA SE PROVA COM O PAR DWG/PDF.** O ezdxf gera a seta do LEADER com o
  tamanho padrão do estilo, ignorando o override: numa legenda em mm, viraram linhas de 1 m
  atravessando a folha. Só a comparação com o PDF oficial mostrou. Ao mudar o leitor, revalidar
  contra um par conhecido (Obra M ELE-PE-007).
- **R23.6 — NOME DE BLOCO E DE CAMADA É RÓTULO (aplica R12.3).** `SPHE-EIL-232EM` sugere luminária
  2×32 W; a prova é o atributo, a legenda e a imagem.
- **R23.7 — COMPRIMENTO POR CAMADA MEDE LINHA DESENHADA.** Eletroduto em faixa (duas linhas) sai em
  dobro; a mesma linha em duas xrefs soma duas vezes. Conferir no recorte como foi desenhado antes de
  levar metragem ao levantamento (R2.3).
- **R23.8 — DWG DÁ MAIS QUE O PDF; DECLARAR A FONTE.** Texto em fonte SHX vira traço no PDF (ex.:
  dimensões de viga "19/80") e some do `pdftotext`; no DWG ele é texto. Citar "lido do DWG (prancha
  X, camada Y)". Declarar os limites quando pesarem: cores do CAD (não as penas da CTB), texto
  anotativo na altura-base.
- **R23.9 — CONVERSOR: ODA, NUNCA O LIBREDWG CALADO.** Medido no mesmo arquivo: LibreDWG trouxe 24,7
  mil geometrias e 2,6 mil textos contra 84 mil e 15,9 mil do ODA (perde ~70%). Reserva só com aviso.
- **R23.10 — PERFORMANCE É CONDIÇÃO DE USO.** Renderizar pelo motor do ezdxf levou mais de 15 min
  numa prancha (24 viewports × 100 mil entidades); o `page.insert_text` do PyMuPDF regravava a página
  a cada texto (custo quadrático). Índice em cache + renderizador próprio: 5 s por prancha. Pastas
  grandes: `ler-dwg lote PASTA` em segundo plano antes da análise.

---

## Categoria 24: Levantamento de Kit Polvo (infra pré-fabricada por kit)

### Origem — Residencial Construtora V Obra A, Construtora C (2026-10-12)

Primeiro levantamento de kit polvo do conselho, com urgência para equalização de propostas. O escopo foi validado com
o operador antes de levantar e mudou em duas rodadas: QD montado entra na unidade; o hall é só infra seca (kit parede +
kit teto, sem cabo), incluindo eletrodutos e caixas horizontais dos alimentadores; a prumada vertical fica fora.

- **R24.1 — SEPARAR POR ZONA ANTES DE CONTAR.** A lista do projeto vem por pavimento e mistura unidade, hall e
  alimentador. O método que funcionou: agente por torre conta a zona pequena (hall) no desenho e a unidade = lista −
  hall − prumada, com conferência por tipologia (somar os aptos contados reproduz a lista). Desenho prevalece.
- **R24.2 — DUAS LEITURAS INDEPENDENTES DESARMAM A HIPÓTESE ERRADA.** As caixas 4x2 "a mais" da lista (+7) foram
  atribuídas ao Ventokit por um agente; outra torre tinha 9 Ventokit e as mesmas +7 — eram os sensores de presença do
  hall. Ao consolidar agentes, cruzar as hipóteses entre torres antes de aceitar.
- **R24.3 — A LISTA DE ELETRODUTO INCLUI AS DESCIDAS.** Laje medida + descidas por caixa reproduz a lista quando ela
  está certa (Obra A C tipo: 1.002 m calculado × 1.002 m listado); quando não reproduz, a lista está errada (I-05). Em
  telecom, as caixas alimentadas pelo ramal do hall não têm descida em 1".
- **R24.4 — "4xø" É FEIXE DE 4 ELETRODUTOS.** Medir a linha uma vez e multiplicar por 4; declarar no comentário da célula.
- **R24.5 — openpyxl 3.1 PRESERVA OS GRÁFICOS DO ARQUIVO.** Recriar gráfico duplica. Ajustar o objeto existente
  (`ws._charts`: título, `numRef.f`/`strRef.f`) e travar com `assert len(ws._charts) == N`.
- **R24.6 — RECÁLCULO SEM LIBREOFFICE.** Biblioteca `formulas` em venv avalia a planilha inteira; nomes definidos
  quebrados do modelo (referência externa) só saem da cópia de cálculo, nunca do entregável.

---

## Categoria 25: Motor de Revisão de Levantamento

### Origem — Obra T (Construtora I), revisão 11/06 × 24/08/2026 (2026-10-12)

24 pranchas de elétrica revisadas + 6 inéditas de Entrada de Energia, sem camada de texto. Resultado: diagnóstico de
89 apontamentos (12 folhas com impacto real), planilha R03 escrita pelo Excel com 254 alterações rastreadas (comentário
em cada célula + aba de registro), defeito herdado da R02 encontrado e corrigido, e relatório TNK-202610-071 (16 p.).

- **R25.1 — COMPARAR CONTRA A REVISÃO-BASE DA PLANILHA.** A base de cada coluna está no cabeçalho (linha 2), não na
  última revisão da pasta antiga (o TAG tinha 003-R01 e R02 na pasta; a planilha usou R02).
- **R25.2 — SEM CAMADA DE TEXTO, A COMPARAÇÃO É POR SOBREPOSIÇÃO.** `revisao-vdiff.py` em todas as folhas; deslocamento
  esperado 0,0; ranking por volume de alteração. No documento ao cliente, descrever como prática de engenharia (R6.11).
- **R25.3 — HD OBRIGATÓRIO ONDE O ERRO MULTIPLICA.** A 60 dpi passaram: «1050 W→1950 W» (unifilar) e a tag «ø25→ø32»
  do ramal de cozinha do tipo C (x35). Folhas de unidade, unifilares e tabelas sempre em `--hd` (200 dpi, tolerância 1 px).
- **R25.4 — PLANTA DE PAVIMENTO QUE PASSA A DESENHAR AS UNIDADES É CÓPIA.** Mais da metade do "verde" do TAG era isso.
  O conteúdo já está nas colunas de unidade: somar na coluna do pavimento é contagem em dobro. Conferir por amostra.
- **R25.5 — O QUE A REVISÃO ANTERIOR EXCLUIU É CANDIDATO A ENTRAR.** Projeto novo (Entrada de Energia) ou bitola que
  deixou de ser «DEF» viram decisão do operador (GATE 1). Ao incluir, retirar das colunas antigas o que o projeto novo
  redesenha (banco «4ø4"» do subsolo, entrada das lojas) — nunca contar duas vezes.
- **R25.6 — AUDITAR A PLANILHA ANTES DE ESCREVER.** `revisao-auditar-planilha.py`. No TAG, a Consolidada da R02 lia uma
  cópia antiga em Downloads (vínculo externo) e 23 referências estavam 21 linhas deslocadas: o número entregue estava
  certo (vinha da cópia), mas a planilha não atualizava. Corrigir na R+1 (`ChangeLink` para o próprio arquivo + refs),
  provar que o valor entregue reproduz e COMUNICAR ao operador. Lixo de vínculos do modelo não se apaga sem pedir.
- **R25.7 — ESCREVER PELA PRÓPRIA PLANILHA (EXCEL COM).** openpyxl remove extensões de formatação condicional e não
  recalcula; o Excel insere linhas atualizando todas as fórmulas e a consolidada. Armadilhas do PowerShell/COM listadas
  na task (variável case-insensitive, `[string]` tipado, área de transferência, `Decimal`, `object[,]`).
- **R25.8 — RASTREABILIDADE É O PRODUTO.** Comentário em CADA célula alterada (tipo, antes, depois, motivo, prancha) +
  aba «Registro de Revisão». Colunas vazias que a fórmula de quantidade já soma viram colunas novas (TAG: U–Z para as
  pranchas 301–306) e exceção vai numa coluna de ajustes (TAG: AA para o QD-TIPO 2 do 3º pavimento) — nunca fração
  escondida numa célula.
- **R25.9 — A R+1 SÓ SAI COM O COMPARATIVO ITEM A ITEM FECHADO.** Toda diferença Rn × Rn+1 por descrição tem de estar na
  lista planejada e cada família tem de somar (TAG: laranja 1" = E 31,8 + F 17 + K 3×35 + P 31 + Q 11,9 = 196,7 m).
  Depois, exportar as abas pelo próprio Excel e olhar.
- **R25.10 — VERIFICAÇÃO PEDIDA ("SE NÃO FIZER SENTIDO, AJUSTE") SE RESOLVE MEDINDO.** Reconstruir o critério da
  planilha antes de julgar (TAG: as medições do operador ficam ~1,12× a planta — descidas e sobra). Os 102 m do 1º
  pavimento faziam sentido e foram mantidos; os trechos ø32/ø40 que faltavam foram incluídos. Correção de especificação
  (sistemas ø25 nos apartamentos, pela legenda) é marcada como tal, separada de mudança de revisão.
- **R25.11 — COLUNA "VAZIA" EM CATEGORIA INTEIRA É SUSPEITA, NÃO PREMISSA.** TAG R04: o térreo tinha 61 octogonais e
  nenhum eletroduto de laje de luz e força — faltavam 357 m de ø25, 58 m de ø32 e 115 m de ø40 (circuitos das áreas
  comuns, alimentadores das 8 unidades, AVISOS/VENT em eletroduto próprio pela tabela de cortes). Teste rápido: m de
  ø25 por ponto de teto deve ficar na faixa das colunas vizinhas (TAG ≈ 2,4 m/ponto). Antes de somar, conferir se o
  trecho não está desenhado em outra prancha (rampa da 003 ≠ rampa da 005: continuação, não cópia).
- **R25.12 — DASHBOARD DE ORÇAMENTO NA PLANILHA DO OPERADOR = MONTAR FORA E IMPORTAR PELO EXCEL.** Modelo:
  `obra-t/reports/revisao-2408/dashboard/dash.py` (openpyxl num arquivo temporário com abas-esqueleto de mesmo
  nome) + op `import_sheet` do `revisao-apply-ops.ps1` (copia a aba e religa as fórmulas à própria pasta com
  ChangeLink). Armadilhas que custaram rodada: `AGGREGATE` precisa do prefixo `_xlfn.` (senão #NOME?); gráfico não plota
  dados de coluna oculta (`visible_cells_only = False`); preenchimento de formatação condicional precisa de
  `start_color` E `end_color`; título interno de gráfico pequeno sobrepõe a legenda (usar cabeçalho em célula);
  arquivo em `\\wsl.localhost` abre em Modo Protegido e `Workbooks.Open` devolve nulo (copiar para %TEMP%); variável
  `$src` no PowerShell É o parâmetro `-Src` tipado `[string]`. Variação percentual absurda (+12.701%) vira "novo escopo".
- **R25.13 — LINHA INSERIDA COPIANDO A DE CIMA HERDA O COMENTÁRIO.** `Range.Copy` leva os comentários; o
  `revisao-apply-ops.ps1` agora faz `ClearComments()` na linha nova (TAG: a consideração 14 nasceu com o log da 13).
  Na versão ao cliente, comentários de log de revisão interna saem e as datas seguem a data de emissão combinada
  (TAG: 21/09/2026 — nada de "out/2026" ou "12/10/2026"; op `comment` troca só o comentário).

## Categoria 26 — Precificação de quadros elétricos (método de fabricante)

> Origem: Obra T, 2026-10-12. Operador: "você precisa aprender a precificar quadro… com o diagrama você consegue:
> vê o que tem dentro, levanta preço e considera como se fosse um fabricante de quadro, com o BDI de montagem."
> Task `precificar-quadro`, base `data/precos-quadros-referencia.yaml`, motor `scripts/quadro-precificar.py`.

- **R26.1 — QUADRO SE PRECIFICA PELO QUE TEM DENTRO, NÃO POR "CONJUNTO".** Ler o unifilar e contar tudo que o fabricante
  compra: geral, IDR, DPS, cada disjuntor (polos pelos traços do símbolo), reservas, comando (contatores, relés,
  disjuntor-motor, soft-starter, seletoras, botoeiras, sinaleiros, bornes), barramento, caixa. Preço = (material ×
  fator de compra + montagem + ensaio NBR IEC 61439) × (1 + BDI do fabricante ≈ 0,35). O "BDI de montagem" que o
  comprador enxerga sai entre 0,5 e 1,1 sobre o material (quadro pequeno tem mais mão de obra relativa).
- **R26.2 — A CAIXA ESPECIFICADA NO PROJETO PREVALECE.** "Quadro de embutir com 36 módulos" → caixa de 36, mesmo que a
  conta dê 24. Sem especificação: armário pela ocupação da placa com mínimo pela corrente do geral (≤125 A 600x400;
  ≤250 A 800x600; ≤630 A 1200x800; >630 A autoportante) e por soft-starter. Reserva NBR 5410 6.5.4.7 quando o
  diagrama desenha menos.
- **R26.3 — DESENHO DE QTA "2 CONTATORES + AUTOMATISMO" É UMA CHAVE SÓ.** Não somar contatores à parte; corrente pela
  proteção a montante. Se o gerador vem "com quadro de transferência", alertar duplicidade.
- **R26.4 — NÃO INVENTAR COMPONENTE.** DPS ausente no diagrama → alerta, não item. Opcional/condicional → fora, anotado.
  Variantes alternativas do mesmo quadro → só a que o memorial confirma.
- **R26.5 — PREÇO DO OPERADOR É CALIBRAÇÃO, NÃO ALVO.** Divergência se decompõe (cobre, chaves, caixa, horas) e se
  mostra; não se força o motor nem se troca o preço dele. TAG: QDC-15 do operador R$ 15 mil × motor R$ 36,5 mil — só o
  cobre 80x10 mm (≈R$ 7,6 mil) + 11 seccionadoras NH e 29 fusíveis (≈R$ 11 mil) já passam de R$ 18 mil.
- **R26.6 — COMENTÁRIO AO CLIENTE = COMPOSIÇÃO, NÃO CUSTO.** A célula mostra caixa, proteções, nº de disjuntores, comando,
  reservas e ensaio; custo interno, horas e BDI ficam só na memória "(Interno)".
- **R26.7 — AGENTE DE PESQUISA DE PREÇO: UMA MENSAGEM SÓ, COM O ESQUEMA COMPLETO, E PARAR DE EDITAR AO TERMINAR.** No
  TAG o arquivo da base foi reestruturado duas vezes enquanto o motor já lia (custou duas adaptações). Fixar o esquema
  no prompt inicial, pedir confirmação de término e só então rodar o motor; checar a hora do arquivo antes de gravar
  a planilha.
- **R26.8 — QUADRO REPETIDO EM SÉRIE NÃO SE PRECIFICA COMO UNIDADE AVULSA.** TAG: o operador corrigiu os quadros de
  apartamento (202 + 3 + 35 unidades) de R$ 2.150–2.360 (motor, preço unitário de fabricante) para R$ 800–1.000 —
  ≈40% do avulso. Compra em série de um mesmo quadro (caixa de linha, montagem em lote, ensaio por amostragem, preço de
  volume nos disjuntores) derruba o preço. Até a base ter fator de série calibrado: acima de ~50 unidades iguais,
  apresentar o preço avulso E a referência de série (R$ 800–1.000 para QD de apartamento 9–13 polos com 2 IDR, out/2026)
  e deixar o operador escolher; nunca gravar o avulso como se fosse o preço de compra da obra.

## Categoria 27 — Levantamento de cabos (por quadro, circuito e trecho)

> Origem: Obra T, 2026-10-12. Operador: "essa pode ser a maior oportunidade de todos os tempos… você aprender a
> levantar cabos… essa é a minha dor." Task `levantar-cabos`, gerador `obra-t/reports/cabos/build_cabos.py`.

- **R27.1 — O FORMATO É O DO MEMORIAL DO OPERADOR.** Uma linha por circuito (Prancha · Origem · Circ. · Descrição · Tipo ·
  Nº Fases · Fase/Neutro/Terra mm² e nº · Repetições), metragem como SOMA DOS TRECHOS escrita na fórmula
  (`=(2,5+3+2,7)*F*H*M`) — auditável trecho a trecho; retorno em coluna própria (amarelo) com a SUA bitola; consolidado
  de compra por especificação × bitola × cor, com fator de perdas editável.
- **R27.2 — CONVENÇÕES DO PROJETO ANTES DOS AGENTES.** Nota de bitola padrão ("fiação não indicada #1,5"), legenda dos
  tracinhos (ordem N, F, R, T), especificação especial (chicote sobre forro 0,6/1 kV = item de compra separado),
  pé-direito (memorial do busway trouxe 2,92/2,72 m — os agentes que não o leram usaram 2,80).
- **R27.3 — TODA FRONTEIRA TEM UM DONO NOMEADO.** Horizontal do quadro ao pé da prumada, prumada até cada andar, descida
  ao subsolo e andares de transição ficaram sem dono até o arbitramento; agentes negociaram entre si e conflitaram com a
  divisão do chefe. Regra: o chefe declara os donos das fronteiras NO BRIEF INICIAL, e cada agente lê o JSON dos
  vizinhos antes de acrescentar; linha de fronteira leva obs "fronteira vertical (DONO)".
- **R27.4 — TERRA COMPARTILHADO NO TRECHO CONTA UMA VEZ.** Atribuir ao circuito de maior seção e citar em obs; conferir
  3+ trechos: condutores atribuídos = tracinhos desenhados (TAG: 7/7, 6/6, 5/5 em todos os grupos).
- **R27.5 — MULTIPLICAÇÃO É A ALAVANCA.** Apartamentos (68 + 133 + 35 + 2 + 1 + 1) e pavimento-tipo (×15) somam ~80% da
  metragem; o tipo mais repetido leva agente exclusivo e conferência maior. Levantamento "por zona" (rateio de eletroduto
  entre circuitos) só onde a repetição é 1 — e sinalizado como tal.
- **R27.6 — PLANILHA = PYTHON, EXATO.** As fórmulas recalculadas pelo Excel têm de bater com a conta em Python
  (`consolidado_python.json`) com o MESMO arredondamento (2 casas por trecho) — sem isso, ×133 aparece diferença.
- **R27.7 — DESCIDA E SUBIDA EM TODO PONTO, COM O PÉ-DIREITO REAL (regra do operador, "não pode vacilar").** Eletroduto
  no teto desce até cada ponto: vertical = H_teto − altura do ponto (H_teto = piso a piso − ~0,12 m; ex.: piso a piso
  2,72 → 2,60; tomada a 1,20 desce 1,40). No piso, sobe a altura do ponto. Caixa atravessada que não está no plano do
  eletroduto = desce e sobe. O piso a piso sai do CORTE ESQUEMÁTICO da prancha (TAG: 2,72 tipo; 2,92 térreo/1º/2º;
  3,12 no 17º→18º) — NUNCA um valor padrão. Entregável: tabela de pontos por circuito (ponto, altura, teto/piso,
  vertical) conferida contra os símbolos da planta; ponto sem vertical = erro.
- **R27.8 — CONCILIAR CABO × ELETRODUTO.** Rota única do cabo (sem multiplicar por condutor) tem de fechar com o eletroduto
  levantado; metragem de fase por unidade nunca fica abaixo do eletroduto. No TAG a conciliação revelou o inverso: o
  eletroduto de laje dos apartamentos na planilha (desde a R02) está ~2× o desenhado — sinal de escala 1:50 aplicada
  em prancha 1:25 (A: 41,5 desenhado × 85 na planilha; C: 51 × 98). Divergência sistemática ×2 = escala, não trecho.
- **R27.9 — O AGENTE LÊ, O MOTOR CALCULA.** Levantamento por ferramentas (scripts `levantamento-*.py`): C1 vetor → C2 grafo
  → C3 tracinhos → C6 motor. O agente só informa o que é cada nó (rótulo, altura) e de qual circuito é cada grupo de
  tiques. Horizontais, extensão até o centro da caixa, verticais e terra compartilhado são calculados. Na R01, dois
  agentes aplicaram convenções diferentes no A e no B (extensão ao centro da luminária, caixa da cozinha a 0,65 × 1,15)
  e um terceiro estimou como "não desenhado" um trecho que estava no desenho (QD→(3)/MLS, +12 m por apto A). Validação
  no apto A: circuito 1 idêntico (97,44 × 97,42 m); total ±1,6 % fora o erro achado.
- **R27.10 — RETÂNGULO DEGENERADO.** Linha perfeitamente horizontal ou vertical no PDF tem retângulo de largura ou
  altura zero; `Rect.intersects()` devolve falso e a linha some do recorte. Usar interseção inclusiva (`toca()` em C1).
  No apto A isto escondia 1B→1A e outras retas inteiras (−3,9 m de elétrica).
- **R27.11 — TEXTO SHX NÃO É TEXTO.** Pranchas exportadas do CAD com fonte SHX não têm camada de texto (0 palavras) e o
  OCR devolve lixo, porque os traços se misturam ao desenho. Números de circuito e rótulos vêm do agente lendo recortes
  gerados pela ferramenta, nunca de OCR. O pedido de DWG resolve isso de vez.
- **R27.12 — TRACINHOS POR GEOMETRIA.** Na legenda "neutro, fase, retorno e terra": fase = tique inteiro; neutro =
  inteiro com bandeira para um lado; terra = inteiro com barra em T; retorno = meio tique (só acima da base). Neste
  projetista os tiques ficam numa anotação com chamada (base fina + linha até o eletroduto), não sobre o eletroduto.
  Grupo em caixa tracejada = variante (NOTA A). A chamada que não toca o eletroduto (> 5 cm) é duvidosa e o motor não
  a usa. Apto A: 30/30 anotações lidas certas; trecho sem anotação gera divergência obrigatória (apto B, cx S estar
  → tomada estar).
- **R27.13 — LINHA TERMINA NA BORDA DO SÍMBOLO.** O eletroduto desenhado para na borda da luminária (r ≈ 0,115 m em 1:25)
  ou da tomada. A caixa fica no centro, então a extensão borda→centro é somada sempre, menos no quadro (sobra de quadro
  é outra conta).
- **R27.14 — CONVENÇÃO DO PROJETO VALE PARA TODOS.** Tudo o que não está no desenho (altura do forro, topo e base do QD,
  MLS, AC) é decidido UMA vez no `building.yaml` (C5) e lido por todos os agentes. Nunca deixar cada agente adotar o seu.
- **R27.15 — TIPO DO PONTO PELA LEGENDA, POR CASAMENTO DE BLOCO.** O símbolo da planta é o bloco da legenda girado,
  espelhado e ampliado (no TAG, ×1,3 nas tomadas, ×1,5 no QD e ×1,82 nas luminárias). Comparar imagem falha: a borda da
  caixa 4x2 imita a haste da tomada média, e a hachura da planta substitui o preenchimento da legenda. O método que
  funciona (`levantamento-simbolos.py`) faz três coisas: âncora vetorial (o maior traço do bloco, com escala exata),
  círculos e retângulos do modelo OBRIGATÓRIOS no lugar certo e, só no quadro do modelo, conferência por imagem nas 8
  orientações. Letra SHX ≠ desenho: preenchimento feito de linhas não é letra. O interruptor é reconhecido pela letra
  "S", com a escala da fonte única na prancha. Resultado nos aptos A/B/C: o tipo certo em ~95 % dos pontos. Ele achou
  um erro de leitura do agente (depurador × tomada (2) trocados no C).
- **R27.16 — ALTURA DO BLOCO × ALTURA POR USO.** O projetista do TAG desenha quase toda tomada com o bloco "baixa" e
  define a altura pela tabela de uso (banheiro 1,05; cozinha/serviço 1,15; geladeira 1,17; cooktop/forno 0,65). A
  legenda dá o TIPO; a altura final é a da tabela de uso quando o ambiente tem regra própria. O motor avisa toda
  diferença entre a altura lida e o padrão da legenda: aviso não é erro, é conferência obrigatória.
- **R27.17 — TOLERÂNCIA É DE PAPEL, NÃO DE METRO.** Símbolos e traços têm o mesmo tamanho no papel em qualquer escala.
  Tolerância calibrada em metros para 1:25 aplicada numa prancha 1:50 vira metade no papel: o subsolo passou de 287
  pontas soltas para 30 só com a conversão (valor_1:25 × escala/25). Também: redes diferentes (normal × essencial) nunca
  se emendam numa junção; ampliações dentro do recorte (shafts em 1:25 no térreo 1:50) são EXCLUÍDAS no C1.
- **R27.18 — TÉRREO COM APARTAMENTOS.** Quando o térreo (ou outro pavimento de área comum) tem unidades, os circuitos que
  saem dos QD-TIPO já estão nos multiplicadores dos tipos e devem ser excluídos; no pavimento entra só a área comum.
- **R27.19 — TRACINHO "SOBRE" É GEOMETRIA DO TIQUE, NÃO DO PROJETISTA.** Três projetistas (TAG, PJC/Physis, PJA/Obra A)
  cabem numa só leitura: tique inteiro ou meio (em relação ao eletroduto ou à base) + ornamento na ponta livre
  (bandeira para um lado, T centrado, bolinha). Só a tabela forma → condutor muda (PJC: terra = meio+T, retorno =
  meio+bolinha; PJA: T verde de terra). Cuidados aprendidos: (1) tique vem de desenho com ≤ 3 traços e cor escura —
  símbolo na cor do eletroduto, letras e colchetes geram falsos; (2) bases de vários circuitos encostadas = uma base
  só; (3) página girada (PJA 270°): coordenadas do desenho ≠ da tela, recorte via `rotation_matrix`; (4) feixe denso
  de eletrodutos paralelos a poucos mm troca tiques de trecho — conferir no recorte.
- **R27.20 — LISTA DO PROJETISTA É PARA AUDITAR, NÃO É GABARITO (Obra A/AltoQi).** No tipo das Torres A e C, o motor
  reproduziu a quantidade de condutor 1,5 + 2,5 da lista do software do projetista em 100 % e 96 %, e o eletroduto em
  98 % na torre coerente. A lista, por sua vez: soma prumada que não está na planta (alimentadores 10 e 4 mm² em
  pedaços de 3,1 m), traz 375 m de 10 mm² PVC sem trecho desenhado e tem ~146 m de eletroduto 3/4" a mais na Torre A
  (I-05). Três regras: (1) num trecho com vários grupos de tiques, circuitos diferentes SOMAM e o mesmo circuito
  repetido não soma (pegar só o maior grupo subcontou 25 % do 2,5); (2) tique que atravessa por inteiro OUTRO eletroduto
  pertence a ele (em feixe, virava retorno falso: o retorno 2,5 caiu de 173 para 48 m); (3) bitola vem do CIRCUITO,
  aprendido pelo texto da própria prancha, e retorno/comando é iluminação (1,5 pela nota) mesmo quando o número colide
  com um circuito de tomadas de outro quadro.
- **R27.21 — RESULTADO QUE MUDA SEM MUDAR A REGRA: PROCURE ORDEM DE `set`/HASH ANTES DE CULPAR A ÚLTIMA EDIÇÃO; E O
  CIRCUITO QUE CORRE COM O ALIMENTADOR É DO CONDOMÍNIO (Obra A/AltoQi).** O HALL do tipo A "caiu de 174 para 7 m" depois
  de uma correção de bitola. Com o MESMO código e as mesmas entradas, ele dava 174 ou 7 m conforme o `PYTHONHASHSEED`:
  o nó do QD saía de um `min()` com empate sobre um `set` de ids, e o trecho do alimentador ligava dois quadros vizinhos
  (206 ↔ 207). Regras: (1) toda escolha por `min`/`max` sobre `set` leva desempate final por id e o motor é rodado com
  2–3 sementes antes de comparar versões; (2) o QD é a ponta do alimentador a ≤ 40 pt do rótulo "QDxxx" e nunca uma
  caixa onde chegam 2+ alimentadores; (3) o circuito no MESMO eletroduto do alimentador (luz "2 + retorno" até a porta
  do apto) é do condomínio. Semeá-lo pelo QD levava o corredor inteiro para a unidade, porque os números do QD COND
  colidem com os dos aptos. O HALL nasce na caixa do corredor e no alimentador e segue o mesmo número. Resultado no
  tipo: A 409, B 487 e C 436 m/pavimento, só com circuitos do condomínio, o mesmo conjunto que os agentes do Kit Polvo
  acharam. A envoltória convexa por unidade vazou: um circuito que cruza o corredor põe o corredor no apto.
- **R27.22 — PRUMADA SE LEVANTA PELO MODELO VERTICAL, NÃO POR "LISTA − PLANTA"; E A LISTA DO TIPO É MÉDIA POR REPETIÇÃO
  (Obra A/AltoQi).** O piso a piso não estava em nenhuma prancha elétrica. Estava no esquema vertical do PPCI (2,73 m,
  igual nas 3 torres), e os "pedaços de 3,1 m" da lista eram a altura de pavimento do modelo do projetista (3,50 na
  Torre B, com a mesma arquitetura). Regras: (1) procurar níveis em TODAS as disciplinas (PPCI, hidráulica, gás) antes
  de adotar pé-direito, e registrar no `modelo_vertical` do building.yaml com a fonte; H_teto nunca passa do piso a piso;
  (2) a caixa de prumada é o símbolo "Direta" sobre o bloco da caixa, na mesma posição em todos os pavimentos. O
  alimentador do pavimento k sobe uma travessia por pavimento, da caixa do térreo até a do k
  (`levantamento-prumada.py`); (3) antes de comparar, decifrar a convenção da lista. Aqui: travessia n→n+1 na lista
  do pavimento n, e no tipo a MÉDIA das repetições (90 travessias ÷ 5 = 18). Com isso a lista foi reconstruída a
  99,8–100,1 % em 3 pranchas. A hipótese "o tipo ×5 conta a prumada em dobro" caiu: o ×5 está certo, e a diferença de
  10–19 % vem da altura do modelo (3,10/3,50 × 2,73) e das pontas no QD; (4) conferir fronteira por fronteira: a
  medição → caixa do térreo está na implantação sem fiação e fora de todas as listas (~300 m por condutor por
  torre). Caixa de passagem no corredor quebra o grafo: o alimentador parava no fim do feixe (205/207/208), então é
  preciso emendar as pontas próximas pela distância real.
- **R27.23 — DÉFICIT QUE APARECE DEPOIS DE REFAZER O GRAFO: CONFERIR AS TOLERÂNCIAS QUE DEPENDIAM DA GEOMETRIA ANTIGA,
  E CONTAR CONDUTORES TRECHO A TRECHO NUMA UNIDADE ANTES DE SUPOR "SOBRA DO SOFTWARE" (Obra A/AltoQi).** O 2,5 do tipo
  ficou 8–13 % abaixo da lista. Conferido trecho a trecho no QD201, o desenho bateu com o motor em todos os trechos menos quatro. A falta vinha de
  4 erros do motor, nenhum deles sobra do software. (1) Um limite em metro real (extensão ponta → centro ≤ 0,15 m)
  zerou a ida até a caixa de TODAS as luminárias, porque a 1:50 o círculo tem r = 0,177 m: −49 m de 2,5 F por
  pavimento. (2) Uma margem de 9 pt, criada quando o trecho entrava no círculo, cortou tiques reais quando o grafo
  passou a terminar o trecho na borda. (3) Duas caixas coladas nos dois lados de uma parede fina viraram junção e o
  trecho atravessou a parede, perdendo duas descidas; uma ponta de tomada encostada num eletroduto vizinho virou
  derivação em T. (4) Trecho sem anotação até interruptor herdava o ramal de tomada (2,5) em vez de F + R da
  iluminação. Regras: (a) ao mudar onde o trecho termina, revisar toda margem e tolerância medida "a partir da ponta";
  (b) limite de tamanho de símbolo é de papel ou é parâmetro por projetista, nunca metro fixo; (c) ponto terminal =
  símbolo + haste + caixa, e dois terminais distintos não se juntam; (d) herança por vizinhança respeita o tipo do
  ponto; (e) contingência se testa pela razão lista ÷ motor: se ela varia entre bitolas (aqui 0,82–1,13), não é sobra
  percentual; (f) a lista do tipo também traz a prumada dos circuitos do condomínio (Legenda de fiação). Resultado: o
  2,5 do tipo foi de 87/92/92 % para 92/99/97 % (A/B/C). Na cobertura, o estilo "Piso" (tracejado cinza) não estava
  na lista de estilos: ler TODOS os estilos da legenda de condutos de cada prancha, não só os do tipo. Complemento
  (mesmo dia, com a prumada): H_teto não passa do piso a piso (2,73 → adotado 2,61); +0,10 m em H ≈ +19 m de 2,5 F/pav.
  Para testar se a convenção de altura do software explica a lista, compare torres com modelos diferentes: com
  pavimento de 3,50 m (B) e 3,10 m (A/C), as listas de 2,5 eram iguais (< 1 %), então a altura do modelo NÃO entra nas
  descidas dos circuitos. A chegada no QD a 1,10 m (+0,6 m/condutor) é sobra de quadro embutida na lista. E caixa de
  passagem no caminho do feixe precisa ser nó, senão o ramal para na borda e dois ramais se fundem (QD206 em dobro).
- **R27.24 — CAMADA DO CAD NO PDF: FILTRO NEGATIVO, NÃO POSITIVO.** PDFs exportados do CAD guardam a camada (OCG) em cada
  traço (`get_drawings()["layer"]`); achado do JARVIS (sessão Mega Brain). Texto SHX e tracinho têm o mesmo estilo
  (preto 0,71), e só a camada separa. Mas a camada não é limpa e muda entre pranchas do mesmo projetista: filtrar só
  FIACAO perde 4/30 anotações no apto A; excluir as camadas de texto derruba a chamada do térreo 93 → 57 (tracinho na
  camada "TEXTO ELETRICA"). Regra: usar a exclusão de camadas de texto só no modo SOBRE (remove letra lida como tique:
  térreo 17 → 15, os 2 eram falsos); C1 registra a camada em cada corrida.
- **R27.25 — TEXTO SHX SE LÊ PELA FONTE, NÃO POR OCR.** O SHX desenha cada caractere sempre com os mesmos
  segmentos, e as fontes .shx reais estão instaladas com o DWG TrueView/AutoCAD (`ezdxf.fonts.shapefile` lê). Isolar
  os traços de texto pela camada (OCG), juntar por `seqno` em caracteres e strings e casar cada glifo com o gabarito
  das fontes (fator de largura livre, acento e gêmeos pelo vizinho) leu 77/77 circuitos nos aptos do TAG, sem
  rotular à mão. Lição de processo: pesquisa externa (sessão Mega Brain) + gabarito da squad + integração com
  regressão = ferramenta nova em horas.
- **R27.26 — SÍMBOLO FORA DA LEGENDA SE ROTULA POR FORMA, UMA VEZ POR PROJETISTA; BLOCO ESTICADO É O MESMO BLOCO.**
  No TAG A/B/C, 7 nós ficavam "sem símbolo reconhecido" por quatro causas distintas: (1) QD do C desenhado com o bloco
  da legenda esticado (×2,4 × ×0,79) — o modelo retangular (âncora cobre o bloco e contorno é retângulo) passa a
  aceitar proporção livre, com a imagem reescalada nos 2 eixos; só preenche onde nada casou inteiro e só estica (eixo
  ≥ 0,6), senão as caixas 4x2 viram outra coisa; (2) ponto de AC = retângulo com X EXPLODIDO (lados e diagonais
  soltos, que o descritor por traço não junta); (3) exaustor = caixa 4x4 da legenda + código SHX "EX" ao lado — o
  símbolo é conhecido, o significado está no código; (4) ponta livre na moldura do conjunto de tomadas, ligada ao
  conjunto por extra de 0 m. Método: assinatura no NÓ do grafo (traços inteiros na caixa + código encostado), agrupar
  entre pranchas, mosaico `sem legenda` rotulado UMA vez (`X01…` no `legenda-<projetista>.yaml`) e usar como modelo.
  Resultado: avisos "nenhum símbolo" 7 → 0 e acerto de família 63/70 → 70/70, sem detecção nova fora desses nós.
  Atenção: `Rect | Rect` e `intersects` do pymupdf IGNORAM retângulo degenerado (traço horizontal/vertical) — bloco
  explodido some se a união não for feita à mão.
- **R27.27 — CONDUTOR DE GRUPO MISTO SE ATRIBUI PELO TEXTO JUNTO DELE, NÃO PELA ORDEM; E A ORDEM DOS TIQUES DEPENDE DO
  SENTIDO DO DESENHO.** Dor 4 (13/10/2026). TAG (texto SHX com chamada): em "N F F F T" com "3 MLS" embaixo, cada tique
  fica com a palavra cujo x está logo abaixo dele (`pos_pt` do tique no C3 × centro de cada caractere `x_car` do leitor
  SHX; terra sem nome embaixo = 1º circuito do grupo, o motor já conta o terra uma vez) → "3: N F | MLS: F F T" sem
  ajuda: 3/3 divisões iguais às manuais, 77 circuitos inalterados. AltoQi (Obra A, texto real): o projetista escreve no
  RETORNO o circuito que ele comanda ("4 k" = retorno k do circuito 4, de 2,5); a fase sem número ao lado é desse
  circuito e o retorno não é 1,5 por definição (a lista tem 33 m de retorno 2,5). Tentativa que FALHOU e ensina: montar
  a unidade orientada "N F R…" fez o F 1,5 cair 40–50 m por prancha, porque "F N" e "N F" convivem na mesma prancha (o
  sentido do eletroduto inverte a sequência) — regra de grupo tem de valer para os dois lados (vizinho de qualquer
  lado). Medido contra a lista (003/008/013, erro somado por bitola × função 1,5 + 2,5): 448/319/354 → 383/276/289 m.
  O que NÃO é dor 4: o retorno 1,5 que sobra (+9/+28/+12 %) vem da forma do tique (feixe, dor 3) — todo R do Obra A está
  em grupo com letra de comando, então não é atribuição.

- **R27.28 — TESTE CEGO DE VERDADE: PARÂMETRO MUDADO OLHANDO A PRANCHA DE TESTE TIRA DELA O PAPEL DE TESTE.** Hidráulica
  do Obra A (14/10/2026): o `sequencia_do_bloco` e a regra "mesmo centro" das peças foram ajustados olhando a Torre B, e o
  raio do rótulo de tubos (20 → 35 pt) também — mesmo com placar neutro, B deixou de provar algo para esses itens.
  Regra: (1) ajustar só na amostra (Torre A); (2) se um parâmetro nascer de outra prancha, REGISTRAR de onde veio;
  (3) validar numa prancha que ninguém olhou e que tenha referência (térreos 003/009/015, reservatórios 006/012/018).
  O cego pagou: achou "forma única = chuveiro" (+3 no 009), registro contado em dobro (2 linhas de gaveta na legenda) e
  legenda sem o símbolo (003, resolvido com biblioteca de símbolos POR PROJETISTA, com aviso de origem). Nos tubos, o cego
  do térreo/cobertura/reservatório achou a amostra de 2 m da "Legenda de condutos" medida como tubo em TODAS as pranchas —
  inclusive no tipo, onde o placar já parecia bom — e cortes do reservatório lidos como planta (Alimentação 396 %).
- **R27.29 — LISTA DO PROJETISTA: ARMADILHAS DE CONTAGEM E DE CIRCULARIDADE.** (a) O AltoQi lista o mesmo trecho PEX
  duas vezes (monocamada + bainha): 528,5 m brutos × 284,7 m de tubulação real no 004 — comparar metros sem tratar
  isso erra 85 %. (b) Duas revisões da mesma prancha com o mesmo título e números diferentes (001 R01 × R03): escolher a
  maior `_Rnn` EXPLICITAMENTE e registrar a descartada. (c) Regra tirada da lista (kit de ponta, adaptador por peça,
  ponta de barrilete) sai `validavel: false` contra essa mesma lista; a prova vem das OUTRAS pranchas. (d) Campo que é
  "lista − planta", mesmo rotulado como diagnóstico, se chama `diagnostico_…` e nunca entra em total.
- **R27.30 — DETALHE/ISOMÉTRICO É AMBIENTE-TIPO: MULTIPLICAR PELAS OCORRÊNCIAS; E A CONEXÃO DE PONTA É UM KIT.** O
  isométrico do Obra A dava metade da vertical PEX ø20 (38 × 76 m). A explicação "só mede trecho reto" não fechava a conta;
  por peça ele batia com a tabela (chuveiro H1 2,25 × 2,10 + 0,14). O que faltava era QUANTIDADE: cada Hn é um ambiente
  que se repete na planta (A: H13 ×4). Multiplicado pelas ocorrências contadas no desenho: 90–92 % da lista, e a mesma
  contagem achou as cozinhas alimentadas pela descida do forro (TLR/MLR sem subida própria). Conexões: a de PONTA é um
  kit fixo por tipo de peça (joelho 20×1/2" por CH/LV/VS/PIA; 20×3/4" por TLR/MLR) e por hidrômetro; só as de MEIO de
  caminho dependem da topologia. Quando dois métodos independentes divergem, desconfiar da quantidade antes do comprimento.
- **R27.31 — REPRESENTAÇÃO POR ITEM, NÃO POR CAMADA; INFERIDO ≥ 50 % FORA DO TOTAL.** No Obra P2, a mesma camada
  `HI-TUB-AFR`, na mesma cor, tem tubo em FAIXA (125 m, conta o lado longo), em LINHA (19 m) e em CURVA (4,5 m): ler só a
  faixa perde 16 %, ler tudo como linha conta a faixa em dobro. Esgoto em contorno duplo conta 2× → declarado NÃO MEDIDO até
  ler a linha de centro. Página girada: o recorte tem de estar no mesmo referencial (visual × nativo) — o `clip_vista`
  fixo do 0301 caía numa área sem nenhuma sigla e a contagem foi a zero. Prumada com 87 % de inferência (ventilação do
  Obra P2) sai para `nao_medido_inferido`; o total medido (1.132,7 m/torre) e o inferido (418,8) andam separados.
- **R27.32 — CONFERENTE INDEPENDENTE É O QUE SEGURA O MÉTODO.** Na rodada de 14/10, outra sessão (JARVIS) refez por conta
  própria o extrator da lista (335/335 iguais) e a tabela de alturas pelas cotas (5/5 peças iguais e a mesma exceção do
  forro), e achou: placar lendo formato antigo (sairia vazio), regra "tê 50 por shaft" falsa (2·1·2 × lista 2·2·1),
  circularidade da ponta do barrilete, parâmetro ajustado na torre de teste e o recorte em referencial errado. Nenhum
  desses erros era visível ao próprio dono do script. Regra: em ferramenta nova, um conferente REFAZ de forma independente o
  que for crítico (gabarito, tabela de parâmetros) e o coordenador repassa cada achado ao dono — o conferente não edita.
- **R27.33 — A LEITURA DO AGENTE TAMBÉM ERRA: CONFERIR LEITURA × DESENHO.** Cômodos do TAG: os 2 "erros" que sobravam
  (B S11, C S12) eram a ferramenta CERTA (tomada dentro do terraço) e o rótulo da leitura errado ("parede estar",
  "dorm. 2"). Aviso `conferir_leitura` ("leitura diz X, desenho diz Y"; face alheia a ≤ 0,25 m contando espaço SEM nome)
  dá 3 avisos úteis em 78 nós, 0 falsos — depois de tirar BANHO do uso próprio (tomada de banheiro em circuito geral é
  normal, NBR 5410). O aviso não muda nada sozinho; quem decide é o operador.

- **R27.34 — DWG: ONDE ESTÁ A INFORMAÇÃO NÃO É ONDE O NOME DO BLOCO SUGERE; E BLOCO ESPELHADO MORA EM OCS.** Obra M 016
  (14/10/2026): o plano era associar a fiação pela geometria do bloco `EIL_*_LINK_*`, mas ele não tem tique — é só o
  rótulo (quadro, seção). Os tiques estão nas chamadas MULTILEADER, cuja SETA encosta no eletroduto: seta = trecho, forma
  do tique = condutor (pela legenda), LINK = seção. E a inserção com extrusão (0,0,−1) guarda o ponto em OCS; lido como
  WCS, sumiram 470 blocos (11 %), entre eles 6 QDs — e o "por QD" não fechava por isso. Antes de consertar a associação,
  inventariar ONDE cada informação mora no DWG (tipo de entidade × camada) e conferir a contagem de blocos com o PDF.
- **R27.35 — DOIS ERROS QUE SE ANULAM NA AMOSTRA: PLACAR BOM NÃO PROVA O MÉTODO.** Hidráulica do Obra A (14/10/2026): o
  PEX ø20 da Torre A dava 99,9 % da lista porque a tabela somava a cota CHEIA (o tubo corre a 0,10 m do piso; a subida é
  cota − 0,10 — as verticais medidas no isométrico confirmam: VS 0,16, LV 0,57, CH 2,00) e esse excesso compensava a
  descida do forro, que ainda era estimativa. Corrigido o nível e MEDIDA a descida no isométrico × ocorrências, o placar
  honesto é 93–94 % nas três torres, com o desvio declarado. Regra: cada parcela é conferida contra o DESENHO por conta
  própria (por peça, por detalhe); placar que fecha "perfeito" com parcela estimada é suspeito, não prova.
- **R27.36 — "QUALQUER LEVANTAMENTO" SE PROVA NUM PROJETO NUNCA VISTO, E O QUE QUEBRA É O QUE FICOU FIXO.** Obra V
  (14/10/2026; Revit → DWG, pré-executivo, sem PDF): nenhuma ferramenta errou a conta onde rodou, e a hidráulica bateu às
  cegas com o conferente (CNTR −1,3 %, peças 18/18, prumada −0,7 %, eletroduto −1,5 %). O que quebrou foi o que estava
  FIXO para os projetos de origem: unidade = metro no C1 (×100 em DWG em cm), nomes de bloco do Obra M, regex de nível,
  defaults do Obra M entrando calados, convenção de símbolo do AltoQi. E o desenho pré-executivo do Revit não tem fiação
  nem altura (Z = 0): o motor tem de dizer "não lido", nunca completar. Em Revit, o FATO está no modelo (INSERT + nome de
  família, linha de centro `-CNTR`); a largura da faixa é gráfica, não é Ø. Regra: todo valor de projetista vira config
  com ERRO explícito quando faltar; teste de projeto novo antes de declarar uma ferramenta "geral".
- **R27.37 — A ÁREA DO VIÁRIO CRESCE ATÉ A GUIA, NUNCA ATRAVÉS DO PRÉDIO.** Obra P2 IME e Obra A HID (14/10/2026): o
  estacionamento foi achado pelas vagas e a área crescia até 15 m até a guia. Onde não há guia entre o estacionamento e
  a torre (ala esquerda do Obra P2; torres 1 e 2 do Obra A), o crescimento atravessou os prédios: a área do Obra P2 foi de
  15.631 para 20.536 m², e trechos dentro das torres saíram como viário. O erro foi tratar a guia como barreira
  suficiente: ela é linha solta, não fecha. Corrigido: pegada dos prédios (paredes e projeções do térreo, preenchidas)
  como barreira e subtraída, crescimento de no máximo 5 m (uma faixa de rolamento), buracos fechados só até 600 m².
  As camadas de prédio mudam por projetista (Obra P2: `WG_PAREDE`, `WL2_ALVENARIA`, `WG_PROJEÇÃO`, `WL2_PROJEÇÃO`;
  Obra A: `térreo$0$ARQ-ALV`, `ARQ-ALV-200`). Regra: área que cresce precisa de barreira fechada; prédio é barreira;
  camada de prédio é config da obra; conferir a máscara sozinha (segundos) antes da rodada inteira (20 min).

- **R27.38 — CONDOMÍNIO DE CASAS NÃO TEM VAGA NA RUA: A PISTA SE ACHA PELO EIXO.** Obra F (14/10/2026), régua
  às cegas contra o tracejado do operador: a máscara pelas vagas não pega as ruas das casas. O espaço livre entre quadras
  é um bloco só (37.373 m²: o meio-fio não separa rua de jardim), e escolher corredor pela largura derrubou a precisão
  para 58 %. A camada `AR-EXO-RUA` é o eixo das ruas: eixo + vagas + 6 m dá cobertura de 56,8 % e precisão de 90,8 %.
  A pegada preenchida, que salvou o Obra P2, apagou a rua no Obra F (as linhas de edificação fecham quadras inteiras:
  22.078 m²), e lá só as linhas servem de barreira. Regra: a entrada da máscara é por projeto (vagas, eixo ou os dois),
  e a mesma correção pode quebrar outra obra; rodar a régua do Obra F depois de toda mudança na máscara.

- **R27.39 — O GABARITO DO OPERADOR É MAIS LARGO QUE A REGRA FALADA: 35 % DO TRACEJADO É COLETOR NA ÁREA COMUM.**
  Obra F (14/10/2026): dos 1.947 m que o operador marcou em vermelho sobre a rede, 690 m correm junto às faixas
  de talude entre fileiras de casas, não em rua; outros 151 m são ramais curtos de grelha em rua sem eixo nem vaga. A
  regra falada foi "é tudo que é viário... o jardim não entra". O motor não foi esticado para cobrir esses 690 m:
  isso contrariaria a regra falada sem a palavra do operador. Regra: quando o gabarito contradiz a regra dita, medir a
  diferença por causa, mostrar e perguntar; o esperado da regressão fica com o placar real até a resposta.

- **R27.40 — TUBO DESENHADO DUAS VEZES (TRAÇO E FAIXA) DOBRA A SOMA.** Gás do Obra A (14/10/2026): a camada `TUBO 40`
  somava 1.034 m trecho a trecho e 798 m pela união geométrica. No total da elétrica do Obra P2, a diferença foi de 25 %.
  A causa é o projetista desenhar o mesmo tubo como traço e como faixa preenchida, e o motor ler os dois. Regra: a rede
  sai pela união geométrica por sistema (grade de 2 cm, que preserva tubos paralelos: com 5 cm, o gás caiu para 655 m
  e já juntava tubos diferentes); nunca somar segmento a segmento.

- **R27.41 — A ÁREA DE OUTRA PRANCHA SE ALINHA PELAS VAGAS, NÃO PELA CAIXA DA CAMADA.** Gás e elétrica do Obra A,
  gás do Obra P2 (14/10/2026): a prancha de gás não tem a camada de vagas e a escala é outra (1:300 × 1:250). Alinhar
  pela caixa envolvente de uma camada comum falhou (tamanhos diferentes), e pelos textos "FINAL 0x" errou 8,37 m. A
  correlação de fase entre as vagas das duas pranchas (texto "VAGA" ou camada `VAGA` de um lado, `PSG-VGS` do outro,
  ambas em metros) deu sobreposição de 0,99 (elétrica do Obra A), 0,88 (gás do Obra A) e 0,39 (gás do Obra P2, conferido no
  olho). Regra: transferir a área por translação medida nas vagas; sobreposição abaixo de 0,5 exige conferência visual.

- **R27.42 — O ACESSO PELA PORTARIA NÃO TEM VAGA: O MOTOR NÃO O VÊ, O OPERADOR MARCA.** Obra P2 e Obra A (14/10/2026,
  rodada 2): nas cinco pranchas de hidráulica e gás, o operador desenhou em roxo o viário que faltava, e foi sempre o
  mesmo lugar: a entrada pela portaria e a rotatória (594 a 801 m² por prancha, menos de 1 % disso já estava na área).
  A máscara nasce das vagas e cresce 5 m, e um acesso sem vaga fica de fora. Entraram, por exemplo, 104 m de pluvial e
  47 m de esgoto no Obra P2 IME e 351 m de pluvial e 129 m de esgoto no Obra A. Regra: a área desenhada pelo operador é
  fato, fica gravada em metros por prancha e é redesenhada em todo PDF marcado (refazer a marcação apagava o roxo; os
  originais estão em `saida/marcado-pelo-senhor-14-10/`). Em obra nova, perguntar pela portaria antes de rodar.

- **R27.43 — VAGA DE CONCREGRAMA TEM HACHURA DE GRAMA: JARDIM É GRAMA FORA DA VAGA.** Obra A (14/10/2026, resposta 5):
  a faixa entre a fachada das torres e o estacionamento é jardim e não é viário. A camada de grama sozinha tirava 8.385
  dos 13.382 m² da área, porque as vagas do Obra A são de concregrama e trazem a mesma hachura. Tirando antes a área das
  vagas (folga de 0,5 m), sobram 813 m², nas faixas junto às fachadas e à divisa. Regra: hachura de vegetação só vira
  jardim fora das vagas; conferir a área tirada na imagem antes de aceitar.

- **R27.44 — A PROJEÇÃO DA COBERTURA FECHA A PORTARIA COMO SE FOSSE PRÉDIO.** Obra P2 IME e IMA (14/10/2026): a pegada
  dos prédios tirava 134 a 151 m² do roxo do operador. Era a camada de projeção (`WG_PROJEÇÃO`, `WL2_PROJEÇÃO`), que
  junta serviço, guarita e bicicletário numa faixa só, por cima das pistas das cancelas; com só as paredes, não tira
  nada. Regra: a área do operador entra inteira, sem pegada. Custo declarado: os poucos metros de água dentro da
  guarita e do serviço passam a contar como viário.

- **R27.45 — CONFIG SE EDITA PELO NOME DO SISTEMA, NÃO PELO TEXTO.** 14/10/2026: para aplicar a resposta 8 (torneiras sem
  ligação), troquei o fim do bloco das torneiras por texto, e o bloco da água fria termina igual (`- TORNEIRA` é rótulo
  recusado dela). A ligação da água fria do Obra P2 IMA caiu de 40 m para 0 e só a comparação antes × depois por sistema
  pegou. Regra: mudar config pelo nome do sistema, e toda rodada sai com a tabela antes × depois por sistema; variação
  num sistema que a mudança não deveria tocar é defeito até prova em contrário.

- **R27.46 — O GÁS É TRACEJADO DE TRAÇOS PREENCHIDOS: LIDO PELOS LADOS, CONTA TRÊS VEZES. CORRIGE A R27.40.**
  Obra P2 e Obra A (14/10/2026, rodada 2): o marcador somava 59 m de gás no viário do Obra A e a união somava 190 m, a partir
  dos mesmos dados. Cada traço do tracejado é uma forma preenchida com contorno, de seis lados e ~5 cm de largura, e o
  motor lia os lados como tubo (só a faixa SEM contorno virava eixo). Agora a forma fina vira o eixo, e uma ponte curta
  (0,40 m no Obra P2, 0,30 m no Obra A, escolhida onde o total fica estável) liga os traços alinhados. Viário do gás: Obra P2
  804 → 395 m, Obra A 190 → 92 m; a hidráulica variou só alguns metros da água fria; a régua do Obra F não mudou. Os
  "798 m reais" da R27.40 eram também o tracejado inflado. Regra: quando duas medidas do mesmo dado discordam, achar a
  causa antes de entregar; a forma de cada traço (largura e comprimento) é medida por sistema na primeira rodada da obra.

- **R27.47 — TUBO DESENHADO PELAS BORDAS CONTA UMA VEZ: MEDIR PELO EIXO, NÃO SOMAR LINHAS.** Viário do Obra P2 e do Obra A
  (14/10/2026, validação da rodada 2 pela squad): esgoto, gordura e pluvial vêm com as DUAS BORDAS do tubo em escala
  (afastadas do Ø) e, às vezes, o eixo na mesma camada (no esgoto do Obra P2 o eixo está noutra camada, `HI-TUB-ESG-CEN`).
  A união geométrica do motor junta só o que se sobrepõe; bordas a 15–50 cm uma da outra viram três tubos. Num corte
  em x = 113 m do Obra P2: esgoto 2 linhas, pluvial 3. O CSV da rodada 2 trazia esgoto do viário 2.059 m (Obra P2) e 797 m
  (Obra A), pluvial 3.642 m e 3.113 m; pelo eixo são 853, 274, 1.258 e 1.122 m. A conta fecha por dentro: 442 m com duas
  linhas × 2 + 564 m com três × 3 = 2.576 m desenhados, contra 2.633 m somados. Regra: em cada sistema, um corte
  transversal mostra se o tubo é linha simples, bordas ou bordas + eixo, ANTES de somar metros; a largura entre bordas é
  o Ø desenhado e serve de fonte (fraca) quando não há rótulo. `scripts/viario-medir-eixo.py`.

- **R27.48 — A DIREÇÃO DO TEXTO VEM NA PÁGINA SEM ROTAÇÃO: GIRAR ANTES DE TESTAR PARALELISMO.** As pranchas do Obra P2 e
  do Obra A estão a 270°. O PyMuPDF dá `dir` do texto no sistema da página sem rotação, e o motor comparava com o tubo
  no sistema girado: "COLETOR OCRE Ø150" a 0,6 m do coletor, paralelo, era recusado. Por isso o Ø lido no viário ia de
  0 a 35 % no CSV. Girando a direção pela matriz da página, o pluvial lido do Obra P2 foi de ~120 m para 705 m. Regra:
  toda grandeza vetorial da página (direção de texto, de seta) passa pela mesma matriz que as coordenadas.

- **R27.49 — "8x PEAD Ø75" NÃO MULTIPLICA QUANDO OS 8 TUBOS ESTÃO DESENHADOS.** IMA do Obra P2: o feixe de recalque tem
  8 linhas desenhadas, o de incêndio 4, e o rótulo de chamada diz "8x"/"4x". O motor multiplicou por 3 os trechos em que
  leu "3x" (77,2 m de incêndio em vez de 25,7 m) e contou ×1 as outras linhas do mesmo feixe: dupla contagem de 52,6 m.
  Regra: o multiplicador do rótulo só vale para linha única que representa N tubos; com N linhas desenhadas, cada uma
  conta uma vez. Conferir no recorte quantas linhas o feixe tem.

- **R27.50 — RÓTULO ACEITO É CONFIG DE PROJETO: O PLUVIAL TAMBÉM TEM COLETOR OCRE, A TORNEIRA SE ROTULA "PEAD Ø25".**
  Obra A e Obra P2 (14/10/2026): o pluvial tem "COLETOR OCRE Ø200" (43 m no Obra A, 54 m no Obra P2) e a config só aceitava
  OCRE no esgoto; as torneiras levam "PEAD Ø25"/"PEAD Ø32" sem a palavra TORNEIRA; o feixe de incêndio do Obra A é
  "4x PEAD Ø75" ao lado de "PEAD Ø40" (torneira), e aceitar qualquer PEAD pôs Ø40 no incêndio. E o raio de chamada de
  12 m sem paralelismo puxou Ø75 do recalque para a torneira e Ø150 do pluvial para a água. Regra: a lista de rótulos
  aceitos sai de um inventário dos rótulos da folha por sistema (contagem por material e Ø), e cada aceite novo é
  conferido num recorte; nunca alargar o raio para "ler mais".

- **R27.51 — RÓTULO SEM MATERIAL NÃO GANHA MATERIAL: "Ø300" NÃO É "PVCR Ø300".** Planilhas R00 do Obra P2 e do Obra A
  (14/10/2026): o rótulo só com diâmetro ("Ø200", "Ø300", "Ø150") recebeu o `material_padrao` do sistema (PVC no
  esgoto, PVCR no pluvial) e saiu na planilha como "Tubo Esgoto Série Reforçada 300mm" — a folha não diz isso. O "Ø300"
  ao lado da PVAP.20 é o C.S. Ø300 (o "C.S." está noutra linha de texto). O operador pegou: "nada fala que é PVC".
  Mas também há "PVCR Ø150/Ø100" escrito com todas as letras (89 + 86 rótulos no pluvial do Obra P2; esgoto da PVES.16).
  Regra: material só do texto; rótulo sem material = material "não escrito" e vai para a decisão do operador, com o
  recorte; nunca preencher por padrão de config. Mostrar a evidência (recorte com o rótulo circulado) antes de afirmar.

- **R27.52 — O DWG CONFERE O PDF, MAS SÓ COM AS MESMAS REGRAS; E MOSTROU O QUE O PDF ESCONDIA.** Conferência pelo DWG
  (14/10/2026), alinhado pelos textos comuns (resíduo 0,004–0,23 m) e medido pelo mesmo eixo: recalque, incêndio,
  torneiras, gás e água fria batem em 0–8 %; esgoto/pluvial/gordura no viário +3–7 % no DWG; ligações +13–43 %. Para
  chegar aí: (a) DWG explodido (blocos, camada "0" herda), (b) só a cor da camada (linha cinza/amarela de referência na
  camada do tubo: 3.736 m no pluvial do Obra P2), (c) união de 2 cm, (d) pedaços de 0,5 m antes de classificar, (e) índice
  espacial por TODAS as células do segmento, (f) sistemas repetidos na config somados (gás do Obra A: TUBO 25 + TUBO 40).
  E a comparação mostrou três falhas do PDF: a classe vinha por LINHA (a borda contada podia estar "fora" e a vizinha
  na ligação — agora a classe é do tubo), tubo dentro da torre contado como ligação (pegada recuada 0,5 m tira:
  Obra P2 53 m de esgoto, 59 de gordura, 25 de pluvial) e a ligação que passa da primeira caixa para dentro do prédio
  (CIE60 da Torre 1; a borda não toca o centro da caixa) — esta ainda aberta. Regra: conferência independente usa as
  mesmas regras sobre outra fonte; a diferença se explica caso a caso no recorte antes de escolher um lado.

- **R27.53 — O QUE NÃO ESTÁ FECHADO VIRA PERGUNTA COM IMAGEM, NÃO LINHA DE LEGENDA.** Origem: operador, 14/10/2026,
  ao ver a lista "fora" do mapeamento ("ele não entra no levantamento ou não entra no mapeamento?... A gente não pode
  ter dúvida"). O "a conferir" estava fora da planilha e só citado na legenda: o operador não sabia se era fora do
  levantamento ou do desenho. Agora, antes de fechar a revisão, `viario-duvidas.py` gera o CADERNO DE DÚVIDAS (HTML na
  pasta "Dúvidas - Rnn" da obra): um cartão por dúvida com o recorte da prancha (laranja = na planilha, amarelo = fora,
  tracejado azul = ligação, ciano = o resto), o que está hoje na planilha (linha L#), opções para marcar e "por quê /
  vale para os iguais?". As respostas voltam em JSON e viram regra. Tipos: R recuo das torres, N sem rótulo (Ø só pela
  largura), F fora da planilha, M pontual. Antes de perguntar, resolver o que é falha do motor:
  (a) RÓTULO DE CHAMADA POR ELIPSE: elipse pequena sobre o tubo + linha que sai dela e passa por baixo do texto ("C.S.
  Ø400 / TRECHO 07", 3 m longe e atravessado). Raio maior às cegas (`--chamada`) pega rótulo de outro tubo; ler a
  geometria (elipse ≤ 1 m, linha de 0,8–15 m saindo dela, texto ao longo da linha) ancora o rótulo no tubo certo:
  +150 m de pluvial lido no Obra P2; (b) o esgoto do Obra P2 é rotulado "PVCR ø100" e a config do esgoto só aceitava "PVC Ø"
  e "Ø": Ø só pela largura caiu de 310 para 185 m, e o Ø lido bate com a largura. A gordura NÃO aceita PVCR: os traços
  do recuo pegavam o Ø150 do esgoto ao lado em traço de Ø40. Os comandos de medição ficam em `medir.sh` na raiz dos dados.
  O recorte mostrou ainda que a "gordura no viário" do Obra P2 (188 m) é o trecho prumada → CEG40 nas reentrâncias da
  fachada: está na área de viário da marcação, mas é do lado do prédio da 1ª caixa — pergunta R ao operador.

- **R27.54 — DRENAGEM SE LEVANTA TRECHO A TRECHO, DE CAIXA A CAIXA; NÃO PONTO A PONTO.** Origem: respostas do operador
  aos cadernos do Obra A e do Obra P2 (14/10/2026, 22h, depois de um dia inteiro de conferência): o L41 (C.A. Ø800) saiu
  9,1 m e o operador mediu 10,47 m na escala. Causas, todas de método: (a) o EIXO do PDF é TRACEJADO (0,5 m + vão de
  0,1 m) e a medição pelo eixo somava só os pedaços — 15–20 % a menos em todo tubo com eixo; (b) linhas do desenho da
  BL, cantos de caixa e "pontinhas" de tubo dentro do PV contadas como tubo (≈ 90 m de "PVC SR Ø150" no Obra A); (c) Ø
  decidido ponto a ponto ("uma interligação de uma caixa para a outra sempre será uma única bitola"); (d) símbolo de
  torneira e canaleta tomados como tubo. Método novo (`viario-trechos-dwg.py`): no DWG o eixo é UMA linha (tipo CEN*) e a
  caixa é bloco; o eixo é cortado só no miolo da caixa (o tubo desenhado vai de parede a parede: L41 = 10,36 m);
  trecho = eixo contínuo entre caixas; rótulo pelo texto ao longo do tubo OU pela chamada (LEADER) cuja ponta cai no
  tubo — chamada só vale se o Ø bate com a largura desenhada (a ponta cai no tubo vizinho: N23 do Obra P2); dois rótulos
  no trecho → vale o que bate com a largura; pedaço sem rótulo herda do pedaço em linha através de junção ou do vão de
  desenho onde outro tubo cruza por cima (até 0,4 m); Ø ≥ 300 sem material → o único material escrito desse Ø na folha.
  Classe do TRECHO inteiro (não por ponto: o 1º metro junto ao PV caía "fora"). Regra do operador para o recuo: "só
  entra o trecho que vem da rua até a 1ª caixa; do lado do prédio, não; dentro do corpo do prédio, não" — pelo TIPO
  da caixa lido da chamada do CAD (PVAP/PVES/BL = rua; CE/CIE/CEG/CG = prédio), com o texto da chamada achado pela
  caixa do texto no PDF, pulando cotas numéricas e rótulos de tubo (GIT=… = chamada de cota). Nó de caixa também pela
  ponta da chamada (no Obra P2 há BL desenhada com linhas soltas). No Obra P2 a regra por tipo contradizia respostas
  (guarita, orgânico, esgoto no meio do estacionamento): lá ela vale só nas zonas que o operador respondeu "não entram".
  Tubo sem linha de centro (coletor ocre do Obra P2): eixo pelo par de bordas, só no esgoto (no pluvial o par
  parede-parede do concreto vira tubo falso). O que sai pela regra aparece no mapeamento como retirado.
  Fechamento (Obra A R04): cada resposta vira exclusão com a caixa (m) e o motivo na config da planilha
  (`nao_e_tubo`/`sem_consideracao`: aparece no mapeamento, não vira linha solta nas considerações); quando duas
  rodadas se contradizem no mesmo trecho (N28 da R02 "está certo" × N04 da R03 "não é tubo", com o F01 da R02 também
  "não entra"), vale a mais recente e o recorte confirma; fragmento < 1 m sem Ø sai e é INFORMADO ao operador. Pasta da
  obra fica com a revisão vigente + mapeamento + "LEIA - Revisão vigente"; o resto em "Revisões anteriores" (mover,
  nunca apagar; arquivo aberto no Windows não move — avisar).
  Obra P2 R04: (a) EIXO DUPLICADO no CAD (duas linhas de centro a 5 cm; N07: uma com "PVCR Ø150", outra "Ø75 pela
  largura") somava o tubo duas vezes — trecho com ≥ 80 % a até 0,12 m de outro sai (Obra P2 25 m; Obra A 10 m fora do
  viário); (b) o filtro da chamada pela largura tem de vir ANTES da herança (N03: o pedaço com a chamada C.S. Ø400
  descartada ficava sem rótulo e sem herdar); (c) o operador aponta no MAPEAMENTO os trechos que não entram (prints com
  a etiqueta "L19 · SR 100 · 9,9 m"): a etiqueta localiza o trecho; exclusão pelo TRAÇADO do trecho (pontos + raio,
  `exclusoes_arquivos`), não por retângulo — o retângulo pegava pontas de ocre Ø200 e C.S. da rua que cruzam a área;
  (d) o mesmo desenho em outros lugares (toco CE60/PV → CEG26 do pé do arrimo) segue a resposta e é INFORMADO.
- **R27.55 — LEVANTAMENTO COMPLETO NUMA NOITE: FRENTES COM CONTRATO + CONFERÊNCIA POR OUTRO CAMINHO + BASES DO OPERADOR.**
  Obra A Construtora C, 15/10/2026 (89 pranchas, 9 disciplinas). O que funcionou: (a) briefing comum com contrato de saída
  (itens.json: prancha, mult, qtd de UMA repetição, lista_qtd, dif_pct, explicação, evidência PNG, confiança A/B/C) e
  5 frentes em paralelo; (b) gabarito das listas do projetista e conferência independente por OUTRO caminho (outra sessão)
  item a item + amostras no desenho — achou prancha trocada (25 itens), lista lida errada ("Venti" casava "Preventivo"),
  concreto Ø30 somado ao Ø20, cabo da implantação a 238 % sem explicação (retirado → lista, C); (c) planilhas geradas nas
  BASES do operador editando o XML (scripts/planilha-base-preencher.py: levantamento, consolidada com painel, listas de
  texto, trocas no dashboard) e conferidas célula a célula fora do Excel (verificar.py); (d) CHECKPOINT.md com o passo
  exato, relido a cada compactação. Antes de entregar, varrer as células visíveis por restos da obra-modelo
  (Obra S, PJB-, endereço, RT) e por termos internos ("motor", "C1", "grafo") — a obs do gerador de cabos vazava.
  Item que só a lista traz e o desenho não reproduz (PVC roscável da implantação; reservatório do fornecedor sem par no
  HID) fica FORA da planilha e vira decisão do operador — nunca somar os dois caminhos.
- **R27.56 — A REVISÃO DO OPERADOR NO PDF É ESCOPO MEDIDO, NÃO RASCUNHO; E O ARQUIVO DO CLIENTE NÃO CARREGA O MODELO.**
  Obra P1 R05, 15/10/2026. O operador marcou no mapeamento da R04 (anotações PDF): azul tracejado = trechos
  que entram; círculo vermelho + texto = conexão que faltou. Ler as ANOTAÇÕES (page.annots(): Line/Circle/FreeText,
  coordenadas da página sem rotação) e medir o EIXO da linha da prancha entre as pontas da marcação (traço duplo →
  média), não o comprimento do traço à mão; quando a ponta azul para antes de uma curva, seguir o azul e avisar.
  Material novo indicado pelo operador (Sigas Termofusão, barra 4 m) entra pelo catálogo do fabricante
  (data/catalogo-sigas-termofusao.yaml). Antes de entregar, varrer o XML INTEIRO (sharedStrings, desenhos, docProps),
  não só as células visíveis: a R04 levava no sharedStrings a lista mestra e o "Obra: Obra S" do modelo de outro
  cliente, e "regra do operador" no texto de especificação; o painel lateral do modelo perdia os rótulos porque o
  gerador apagava o <v> (índice do texto compartilhado) junto com o valor das fórmulas.
  Obra P2 R05 (mesmo dia): as marcações viram dados (marcacoes-obra-p2-R05.py → JSON lido pelo viario-planilha.py:
  `somente` = só o que está sob o azul, com tolerância que pega o feixe inteiro; `incluir_trechos`/`excluir_trechos` por id
  de trecho, decididos lendo cada nota sobre o desenho; `extras` = trecho que a medição não tinha, medido pela linha azul;
  `conexoes` com tipo e Ø). Guardar uma cópia dos PDFs marcados no projeto (marcacoes-operador/) — a pasta da obra muda.
## Categoria 28 — Projeto de quadro para o fabricante (diagramas e documento de fabricação)

> Origem: Obra N, miolo do quadro dos elevadores (TNK-202610-073), 2026-10-14. Task `projetar-quadro`, motor
> `scripts/diagramas_eletricos.py`, gerador `scripts/quadro-fabricante-pdf.py`.

- **R28.1 — ABRIR AS FOTOS DA PASTA ANTES DE PERGUNTAR.** Perguntei a medida da placa, a profundidade e a entrada dos
  cabos com a foto do quadro atual na pasta da obra. O operador: *"Dá uma olhada no quadro, porra. Tem uma foto."*
  Primeiro esgotar o material recebido; perguntar só o que ele não mostra.
- **R28.2 — CIRCUITO ENTRE FASES NÃO PRECISA DE NEUTRO, NEM O DR DELE.** O DR soma as correntes dos condutores que passam
  por ele: em 220 V entre fases, o DR de 2 polos protege sem neutro. Isso dispensou o lançamento do neutro desde o
  quadro geral (verba de R$ 1.883,47 não acionada) e a discussão do esquema de aterramento.
- **R28.3 — NEUTRO E PE SEPARADOS NÃO SE JUNTAM DE NOVO.** A interligação N–PE das fotos estava no quadro geral (ponto de
  separação do PEN, TN-C-S, correto). No quadro a jusante, juntar as barras faria o PE dos elevadores conduzir corrente
  de neutro. Quando o operador pede barramento de neutro "por desencargo", ele entra isolado, sem condutores e com a
  etiqueta «NEUTRO · RESERVA · NÃO INTERLIGAR AO PE».
- **R28.4 — O DISJUNTOR PROTEGE O CABO A JUSANTE; CONFERIR O AGRUPAMENTO.** O cabo que chega é protegido na origem. Para
  o que sai, `Ib ≤ In ≤ Iz` com o método e o agrupamento reais: 16 mm² em B1 = 68 A; dois circuitos no mesmo eletroduto
  (0,80) = 54 A. O operador pediu 63 A, a conta mostrou o risco, ele decidiu 50 A em caixa moldada com o fusível de 36 A
  atual como prova de que a carga cabe. Mostrar a conta e deixar o operador cravar (R16.4).
- **R28.5 — MEDIDOR SEM NEUTRO = LIGAÇÃO DE 3 FIOS, VERSÃO DIRETA.** A maioria dos medidores de trilho exige neutro.
  Especificar modo 3P3W, corrente direta acima da nominal do disjuntor e a versão certa (Eastron SDM630 direto, não o
  MCT de TC). Um medidor e um relé por circuito supervisionado; o relé trifásico vigia as três fases sozinho.
- **R28.6 — CONTATO DE RELÉ SE EXPLICA COMO INTERRUPTOR, E O AJUSTE TEM ORIGEM.** "Borne identificado para a
  conservadora" não foi entendido; a explicação que funcionou: o relé só abre um contato, que precisa ser ligado dentro
  do comando do elevador; o miolo leva esse contato até uma régua etiquetada. Ajustes com base declarada: mínima no
  limite da faixa crítica do PRODIST Módulo 8 (191 V em 220 V), máxima na tolerância usual do inversor (+10%), retardos
  5 s / 30 s, confirmados pela conservadora.
- **R28.7 — FOTO DE ANÚNCIO NÃO PROVA A VERSÃO.** A imagem do Altronic SST "220 Vca" mostrava ajuste de 320–380 V, escala
  da versão de 380 V. Pesquisar a faixa da versão certa (220 V: mínima 180–220, máxima 220–260) e cravar a referência,
  sem deixar a dúvida para o operador. Vale para capacidade de interrupção: Icu na tensão real (CVS100F: 70 kA em 220 V,
  36 kA em 415 V).
- **R28.8 — "SÓ LIGO ALIMENTADOR E CIRCUITO": TABELA DE PONTOS DE LIGAÇÃO EM CAMPO.** Tudo o mais vem pronto de fábrica e
  isso vira seção do documento. Quando há medidor depois do disjuntor, a saída vai a bornes próprios (XE) para ninguém
  mexer no medidor, e o disjuntor continua o primeiro elemento, que bloqueia tudo a jusante.
- **R28.9 — DESENHO EM mm, FONTE DE MÉTRICA HELVETICA, OLHAR CADA FOLHA.** SVG com unidade = mm, largura 150 mm (a figura
  do motor da skill), texto ≥ 1,8 mm, Liberation Sans, cairosvg a 400 dpi no venv da skill. Unifilar com ramos
  espelhados e rótulos compartilhados no meio; traços de polos nunca sobre a linha de derivação; rótulo de barramento do
  lado livre. Os erros desta construção (rótulo fora da moldura, traço cruzando linha, nota estourando a folha, cota
  cortada pelo carimbo) só apareceram olhando a imagem.
- **R28.10 — FIGURA GRANDE: TÍTULO → FIGURA, E MEDIR A OCUPAÇÃO DE CADA PÁGINA.** Com parágrafo entre o título e uma figura
  de página inteira, o anti-órfão leva título e texto sozinhos para uma página e a figura para a seguinte (duas meias
  páginas vazias). Ordem certa: título, figura e depois o texto; tabela curta antes da figura quando a soma cabe;
  `data-maxw` ajustado pela conta da altura útil (≈ 234 mm). O gerador avisa página interna com menos de 45% de uso.
  17 → 15 páginas sem perder conteúdo.
- **R28.11 — GERADOR OFICIAL IMPORTADO, NUNCA COPIADO.** `quadro-fabricante-pdf.py` carrega o gerador da skill por
  `importlib` e só troca a META (aplica R18.19 de forma estrutural). Cópia local não existe para desatualizar.
- **R28.12 — RENDER 3D A PARTIR DA VISTA FRONTAL, DECLARADO COMO ILUSTRATIVO.** Subir ao Higgsfield o recorte da placa
  (não a folha inteira) como `image_references`, pedir o arranjo "exatamente" e escolher a variante mais fiel. O render
  distorce proporção (placa saiu retangular), por isso a legenda diz que a referência é a vista frontal. Capa com
  `bg_alpha_top` 0,55: com 0,18 o subtítulo SKY sumia sobre a foto.
- **R28.13 — REFERÊNCIA DE COMPONENTE SÓ VERIFICADA.** Marca e modelo no documento ao fabricante só com dado confirmado
  (dimensões, Icu, polos protegidos, largura em módulos). Onde não houve confirmação, especificação técnica + "padrão de
  mercado" ou "linha do fabricante dos demais dispositivos", e equivalentes mediante aprovação prévia.

## Categoria 29 — Complemento pedido depois da entrega (levantamento à parte + EAP R+1) e pendências ao projetista

> Origem: Obra S (Construtora C), 15/10/2026. Consolidação das pendências (TNK-202610-074) e levantamento das
> caixas de esgoto, gordura e pluvial do entorno das torres e anexos, pedido pelo cliente depois da EAP R03. Fonte em
> `projects/obra-s/reports/caixas-esgoto/` (`caixas.py` com as travas + `montar.ps1` pelo Excel).

- **R29.1 — COMPLEMENTO DEPOIS DA ENTREGA = LEVANTAMENTO À PARTE, NO PADRÃO, A PARTIR DA PLANILHA-BASE.** Gerar pelo
  Excel COM abrindo o levantamento da disciplina (logo, formas do cabeçalho, estilos e abas iguais) e trocando só o
  conteúdo. Uma coluna por prancha com o multiplicador de repetição (torre-tipo × nº de torres), comentário de origem em
  cada quantidade e asserts no gerador (por torre: 8 CE, 8 CSE, 8 CP, 4 CGE, conferidos contra os círculos da
  implantação). O levantamento original fica intacto.
- **R29.2 — "LEVANTADO" NA PRANCHA NÃO PROVA QUE O ITEM ESTÁ NA PLANILHA.** O rótulo cobria a área da loja 2, mas a
  CGP dela não constava no levantamento. Para cada caixa, procurar a linha correspondente na planilha antes de excluir
  (e o inverso: a CGP da copa já estava lá e não foi duplicada).
- **R29.3 — O QUE O PROJETO RESOLVE SEM CAIXA NÃO VIRA CAIXA.** Junção de ramal no coletor e ponto sem projeto (fim de
  linha pluvial para uma drenagem não projetada) vão ao operador com o recorte; o padrão é deixar fora e dizer no e-mail
  por quê. Item dentro do perímetro marcado mas sem círculo (CGD do salão) também é pergunta, não suposição.
- **R29.4 — TAMPA ACOMPANHA A CAIXA: MATERIAL PEDIDO, TAMANHO DA CAIXA, INSCRIÇÃO PELO SISTEMA.** Ferro fundido com aro,
  no tamanho interno do detalhe do projeto; "ESGOTO" nas de esgoto e gordura, "ÁGUAS PLUVIAIS" nas pluviais e de
  infiltração; peça que já vem com tampa (CGP de PVC) não ganha outra. Divergência com o detalhe (que pedia concreto),
  medida tirada na escala por falta de cota e classe de carga dependente do local (passeio × tráfego) viram
  consideração escrita e aviso ao operador.
- **R29.5 — INCLUIR NA EAP = REVISÃO R+1 COM TRÊS LUGARES E A CONFERÊNCIA ZERADA.** A revisão anterior fica intacta. Na
  R+1: linhas na LISTA GLOBAL (Ref. Origem com aba e células do levantamento à parte), as mesmas linhas no MAPA EAP ·
  RATEIO com código já existente na EAP e rateio por local somando 100 %, e o painel de conferência limpo ("EAP confere",
  0 código inválido, 0 rateio ≠ 100 %, diferença 0). Quando o pedido é "só precisa precificar", o preço fica em branco e
  o total não muda — dizer isso.
- **R29.6 — VERBA OU EXCLUSÃO QUE COBRIA O ITEM É REVISTA NA MESMA REVISÃO, E O OPERADOR É AVISADO.** A exclusão do
  hidrossanitário tinha verba de R$ 1.000 para "caixas da implantação"; com as caixas levantadas, ela foi reescrita para o
  que sobrou (drenagem do condomínio, sem projeto), lembrando que a Lista Global repete o texto. Manter ou zerar a verba
  é decisão do operador. Nunca deixar o mesmo escopo como verba e como item.
- **R29.7 — E-MAIL DE COMPLEMENTO RASTREADO.** Na mesma thread: o que foi feito (levantamento à parte, nome do arquivo,
  onde está), quantitativos por grupo e por prancha, onde entrou na EAP (aba, linhas, itens e códigos), o que falta (só
  precificar) e o que ficou fora com o motivo. Sem nome de ferramenta (R6.11).
- **R29.8 — RELATÓRIO DE PENDÊNCIAS AO PROJETISTA SÓ TEM PENDÊNCIA, REDIGIDA PELA INFORMAÇÃO QUE FALTA.** O operador
  retirou o bloco "Não são pendências de projeto" (o que é escopo de obra ou orçamento segue por outro canal) e
  reescreveu a EL-12 para "origem do condutor de proteção das unidades" com ligação ao BEP (NBR 5410, 6.4), sem falar em
  seção do condutor. A pendência pede o dado ausente no projeto, não um dimensionamento que o conselho supôs.
- **R29.9 — EXCEL COM PELO POWERSHELL (complementa R25.12).** `.ps1` sempre em UTF-8 com BOM (sem BOM o PowerShell 5.1
  corrompe os acentos); trabalhar com cópia em `%TEMP%` (`C:\Users\Public` também devolveu `Workbooks.Open` nulo);
  repetir a chamada em 0x800A03EC e RPC_E_CALL_REJECTED (Excel ocupado); todo laço de espera com teto (30 s — um laço
  sem teto travou depois do Save); ao fim, encerrar só a instância invisível aberta pelo script, pelo PID dela, nunca o
  Excel do operador.

## Categoria 30 — Perdas de material na EAP (aba PERDAS e perda embutida)

> Origem: Obra S (Construtora C), 16/10/2026, pedido da coordenadora de orçamentos. EAP R05; fonte em
> `projects/obra-s/reports/perdas/` (embutida.py, familias.py, perdas_spec.py, simular.py, montar_perdas.ps1).

- **R30.1 — PERDA POR FAMÍLIA, COM REFERÊNCIA, NUNCA UM PERCENTUAL ÚNICO.** 23 famílias com a perda total adotada editável
  (célula amarela) e a fonte ao lado: SINAPI Cadernos Técnicos com página (tubos 3,5–6,7 %; corrugado 10 % laje / 1,7 % parede;
  cabo terminal 24,34 % medido pelo eletroduto; alimentador em eletrocalha 2,7 %; conexões, caixas e peças 0 %) e FINEP/ITQC/USP
  1998 como teto de obra sem controle. O que não tem fonte pública vai marcado “decisão de engenharia”.
- **R30.2 — MEDIR A PERDA JÁ EMBUTIDA ITEM A ITEM ANTES DE SOMAR.** Os levantamentos da Tecnnika já trazem ×1,05 e barra inteira
  nos tubos: a perda adicional é máx(0; adotada − embutida), senão conta duas vezes. A embutida se mede contra os METROS do
  levantamento (barras × 6 ÷ Σ m − 1), seguindo a origem da linha até a fórmula.
- **R30.3 — QUANTIDADE DA EAP DIFERENTE DO LEVANTAMENTO: ACHAR A VERSÃO DE ORIGEM.** No Obra S os tubos de aço da EAP estavam
  15–28 % acima dos metros. Não era perda: a EAP tinha sido montada com a versão de 30/07 do levantamento, cuja fórmula dividia
  por 5 (barra de 5 m) em vez de 6; o levantamento foi corrigido em 23/09 e a EAP não acompanhou. Comparar a EAP item a item com
  a lista consolidada atual e com as versões antigas (Downloads, Planilhas Base, Obsoleto) antes de explicar a diferença.
  Ao mudar uma fórmula de levantamento, conferir se a EAP já consolidada foi atualizada junto.
- **R30.4 — COLUNAS NOVAS NO FIM DA TABELA.** O DASHBOARD usava CHOOSECOLS por índice; colunas inseridas no meio quebrariam o
  Top 15. Preço Total = Qtd. orçada × preço; a EAP, o MAPA e o DASHBOARD se atualizam sozinhos. Arredondar a perda para unidade
  inteira com ROUND (1 peça × 2 % não vira 2 peças).
- **R30.5 — EXCEL COM PELO POWERSHELL (complementa R29.9).** Filtro de mensagens OLE (IOleMessageFilter) resolve de vez o
  RPC_E_CALL_REJECTED; NumberFormat em Excel pt-BR via COM é lido no formato local (usar NumberFormatLocal com “#.##0,00” e
  “0,0%”); união de áreas “C5,E5” falha (uma chamada por célula); vírgula vale mais que “+” dentro de array; Columns.Item(letra) e
  matriz object[,] em Value2 falham (usar Range(“X1”).EntireColumn e célula a célula); hashtable não diferencia maiúsculas.
- **R30.6 — VARRER FÓRMULAS “_xludf” AO ORGANIZAR UMA PLANILHA.** Funções novas gravadas sem prefixo (UNIQUE, TEXTBEFORE) viram
  _xludf e dão zero calado: no Obra S as verbas (R$ 1,47 mi) estavam fora do resumo por categoria desde a R04. Conferir
  “total por categoria = total geral” e exportar as abas pelo Excel para olhar antes de entregar.

- **R30.7 — DOCUMENTO ORIENTATIVO DE PERDAS SEM VALORES, COM TRAVA CONTRA A EAP.** A nota técnica (TNK-202610-078)
  traz conceito, referência e percentual por família, e não traz R$ (os preços mudam com a cotação da Construtora C). O gerador
  `reports/perdas/documento/build.py` importa os percentuais da mesma spec que montou a aba PERDAS e confere, contra a
  EAP entregue, famílias, percentuais, verbas sem valor e itens sem preço, além de travar qualquer "R$" no texto.
  Junto vai o recado do operador: EAP com preços médios, verbas por pendência de projeto e considerações e exclusões
  a ler antes de fechar o orçamento.

## Categoria 31 — Levantamento elétrico completo com frentes em paralelo e conferente (Obra M)

> Origem: Obra M (Vekso), 17–18/10/2026. 36 pranchas SPHE em DWG + PDF, 8 frentes + conferente independente,
> planilha na base do operador + memorial de cabos. Trabalho em `projects/obra-m/levantamento/` (BRIEF-COMUM,
> CHECKPOINT, integracao/). Operador: "fazer da mesma forma que o Obra A. Capricha!".

- **R31.1 — A DISCIPLINA DA FOLHA ESTÁ NO TÍTULO E NA LEGENDA, NÃO NA PASTA NEM NO CARIMBO.** Concluí "não há telecom"
  porque a pasta só tinha "Elétrica" e o carimbo diz "Instalações Elétricas" em todas as folhas. O operador corrigiu: 012,
  013, 015, 017, 020 e 022 são "SISTEMAS DE COMUNICAÇÃO". Na abertura, ler o TÍTULO DA FOLHA e a LEGENDA de cada prancha
  e classificar por elas antes de dividir as frentes.
- **R31.2 — PROJETO QUE SÓ DESENHA O APARTAMENTO NO TIPO 1: LEVANTAR A UNIDADE-TIPO UMA VEZ E MULTIPLICAR POR OCORRÊNCIA.**
  As demais plantas dizem "VER PLANTA DO PAVIMENTO TIPO 1". Contar por rótulo FINAL e tipo em cada pavimento, com tabela
  unidade × pavimento, e fechar o total contra o memorial (221 = 181 A + 40 B) nas TRÊS frentes que dependem disso
  (cabos, alimentadores, telecom). Unidade herda o pé-direito do pavimento onde está (4º e 9º diferentes do tipo).
- **R31.3 — O CONFERENTE TAMBÉM SE CONFERE CONTRA OS PRINCÍPIOS DO OPERADOR.** O conferente independente apontou "terra
  escrito e não somado" (+360 m e +53 m). O critério dele ("todo condutor escrito no trecho tem de estar somado") contraria
  o princípio do operador / R27.4 (terra compartilhado no trecho conta uma vez). Contando os TIQUES T desenhados, 0 de
  1.509 chamadas tinham dois tiques: o achado era falso. Achado de conferente que muda quantidade passa pela regra do
  operador antes de virar correção.
- **R31.4 — CONTRATO DE CABOS NO BRIEF: `trechos_*` JÁ SOMAM TODOS OS CONDUTORES DA FUNÇÃO.** O gerador do Obra A multiplica
  os trechos por nº de fases/cabos; com as frentes gravando trechos já somados, as fases sairiam triplicadas (o erro da R00
  do Obra A). Escrever a semântica no brief e adaptar o gerador (fórmula = trechos × repetições), com recálculo das fórmulas
  fora do Excel contra a conta em Python (54 combinações, 0 divergência).
- **R31.5 — UNIFORMIZAR NO BRIEF AS REGRAS QUE CRUZAM FRENTES: SOBRA, PONTAS DA PRUMADA, DONO DO VERTICAL.** Cada frente
  tratou a sobra de um jeito (dentro do total, fora, 0,15 m/caixa) e as pontas da vertical (forro × caixa) geraram três rodadas
  de mensagens e dupla contagem evitada por pouco. Decidir na abertura: sobra fora do medido e à parte em `sobras.json`
  (com a semântica de repetição declarada); prumada "caixa a caixa" ou "forro a forro" pela evidência do desenho; o símbolo
  "sobe/desce" tem 0 m de eletroduto e não leva vertical.
- **R31.6 — MENSAGENS CRUZADAS ENTRE AGENTES: O COORDENADOR DÁ A DECISÃO FINAL E ENCERRA O VAI E VEM.** Quando duas frentes
  trocam premissas opostas (ramal com ou sem descida), escrever "decisão final, desconsidere as anteriores", com a regra
  física e o valor esperado. Sem isso, cada resposta reabre a anterior.
- **R31.7 — CONGELAR AS FRENTES E TIRAR MD5 DAS ENTRADAS ANTES DE INTEGRAR.** Uma frente regerou os arquivos (v4.3) sem
  registrar no PROGRESSO, minutos depois de eu gerar o memorial com a v4.2. Antes da integração final: avisar "frente
  congelada", gravar `md5-entradas-R00.txt` e conferir `md5sum -c` depois de gerar.
- **R31.8 — DEDUPLICAÇÃO ENTRE FRENTES É FEITA PELA DONA, LINHA A LINHA, COM RETIRADA PARCIAL.** Tirar em bloco tudo o que a
  infra marcou como "alimentador" teria jogado fora comandos e acessórios da eletrocalha. A dona dos alimentadores gerou
  `dedup_final.json` (RETIRAR/MANTER/DÚVIDA, `qtd_retirar`, índice da linha), por sigla e trajeto; o integrador aplica com
  assert de casamento. Feixes com rótulos empilhados trocam o Ø de quem atribui pelo rótulo mais próximo (021).
- **R31.9 — re.sub COM lambda NÃO EXPANDE \1; VALIDAR O XML DEPOIS DE QUALQUER TROCA.** A troca do `absPath` do workbook.xml
  gravou o texto literal "\1C:\…\2" no lugar do elemento. O Excel pediria "reparo". Montar a string inteira e travar com
  `xml.dom.minidom.parseString` em todo XML alterado.
- **R31.10 — A BASE DO OBRA S CARREGA LIXO DO MODELO.** 379 vínculos externos (planilhas de outras empresas, 2003–2012) e
  nomes definidos "\1", "\10"… Não apagar sem pedir (R25.6); avisar. Na varredura, procurar também "Obra S" (acento
  agudo), "Construtora C" no cabeçalho e datas do modelo ("20/09/2026"), além de "Obra S".
- **R31.11 — EQUIPAMENTO DE ILUMINAÇÃO ESPECIAL É PONTO, COM O MESMO NOME EM TODAS AS FRENTES.** Uma frente lançou
  "Projetor LED 6W", outra "Ponto p/ projetor LED 6W". Paisagismo, decoração e piscina viram "Ponto p/ … (tag)" na
  integração; luminárias de área comum especificadas na legenda elétrica entram como itens da base, e a exclusão diz isso.
- **R31.12 — PDF PLOTADO FORA DA ESCALA DO CARIMBO.** 014/019/011 a 1:58,8, 005/006 a 1:54,15, 023 a 1:51,09 (carimbo 1:50).
  Escala pelo DWG ou conferida por cota/porta em cada PDF antes de medir; registrar como inconsistência.
- **R31.13 — DEDUP ENTRE FRENTES CASA PELO CONTEÚDO, NUNCA PELO ÍNDICE.** Na R01, uma frente dividiu linhas (aparente interno
  × externo) e os índices andaram +1/+2; casamento por (frente, índice) quebraria ou retiraria a linha errada. Casar por
  chave (prancha, qtd, mult, unid, Ø, família, desempate por sistema e nome), com assert de casamento único, e congelar as
  decisões num arquivo de chaves. Total retirado se escreve por unidade ("2.990,39 m + 1 abrigo"), nunca somando m e un.
- **R31.14 — DECISÃO DE MATERIAL QUE SÓ RENOMEIA: PROVAR QUE NENHUMA QUANTIDADE MUDOU.** Comparar R00 × R+1 por Ø e pela soma
  geral das abas (aqui: 67.008,07 = 67.008,07; eletroduto por Ø diferença 0,00) antes de entregar.
- **R31.15 — BARRAMENTO BLINDADO: CORRENTE DE MERCADO ≥ max(Ip DO DIAGRAMA, FUSÍVEL DE PROTEÇÃO, ITH.min DO 1º TRECHO).**
  O operador manda pegar o padrão de mercado acima da corrente do diagrama (como disjuntor); a regra literal deixaria o
  barramento protegido por fusível maior que ele (NBR 5410). Escada pelos homologados da concessionária citados no memorial
  (lista Enel + catálogo). Nome de bloco (BW-AL-1000A) não é especificação. Obra M: Al 500/500/315/250 A, IP-54, Icc pelas pranchas.
- **R31.16 — TERRA: MOSTRAR A FIGURA ANTES DE PROPOR ACRÉSCIMO.** O operador validou com três recortes (compartilhado,
  secadora, perna de interruptor) classificados em (a) T de outro circuito no eletroduto, (b) T no trecho vizinho, (c) sem
  T. Decisão Obra M: nenhum soma; luminária considerada classe II e registrada nas considerações.
- **R31.17 — RECONCILIAR, POR BITOLA E FUNÇÃO, O CABO QUE A PLANILHA DESCARTA COM O QUE O MEMORIAL RECEBE.** A planilha tira
  as linhas "Cabo …" porque o memorial de cabos as traz, mas isso só vale para frentes que têm arquivo de cabos: o integrador
  descartaria o cabo 16 mm² do SPDA (sem arquivo de cabos) e o PP das boias (sem a palavra "multipolar"); e 52 m de derivação
  nas caixas MEC (nota 24 da 028) estavam só na lista da frente e ficaram fora das duas planilhas na R00 e na R01. Antes de
  entregar: itens × cabos_*.json por (bitola, função) com diferença ≤ 0,05 m, e descartar só o que está provado no memorial.
- **R31.18 — GERADOR QUE SE RECUSA A SOBRESCREVER, OU QUE FALHA NO MEIO, TEM DE PARAR O INTEGRADOR.** O preenchedor não grava
  por cima e o integrador seguiu conferindo o arquivo velho (divergências falsas, "0 vínculos removidos"). Depois, `os.replace`
  entre C: e o WSL quebrou no meio e deixou uma planilha sem pós-processamento (vínculos, caminho, área de impressão). Travar
  com SystemExit; mover com `shutil.move`; ler o log inteiro, não só o `tail`, quando um número sai estranho.
- **R31.19 — ÁREA DE IMPRESSÃO DA BASE NÃO CRESCE SOZINHA.** As considerações passaram da linha 35 da base e a impressão da R01
  saía cortada. A área de impressão acompanha a última linha preenchida.
- **R31.20 — PERGUNTA DE ALTURA DE CAIXA: DIZER QUAL CAIXA, ONDE E MOSTRAR A LEGENDA.** "Caixa para sistemas 1,30 × baixa" não
  dizia que era o quadro de sistemas do apto; o operador pensou no shaft (que é prancha de madeira). A 022 só tinha a caixa de
  corredor visível; a legenda dela descrevia essa caixa. Toda pergunta ao operador leva o nome da peça, o local e o recorte.
- **R31.21 — LISTA CONSOLIDADA POR SUMIF: UMA LINHA POR DESCRIÇÃO, E O VERIFICADOR CONFERE ISSO.** A consolidada do Obra M
  repetiu 34 descrições em várias seções (R00–R02); cada linha somava o TOTAL do item: eletroduto laranja Ø3/4" 9× =
  183,7 km na lista × 20,4 km reais. Ninguém viu porque os preços estavam em branco e o verificador só olhava as abas de
  levantamento. Regra: consolidar por descrição (unidade unificada) e o `verificar.py` checa repetidas/faltando/a mais.
- **R31.22 — PREÇO DE OUTRA OBRA NÃO VAI AO CLIENTE; VAI À MEMÓRIA INTERNA.** A fonte de 183 preços era o TAG (outro
  cliente). Planilha e dashboard dizem só "obras recentes em SP, SINAPI SP, distribuidores"; fonte, data e confiança ficam
  em "(Interno) Memória de Preços". Varredura do XML entregue inclui TAG/Obra T/Construtora I/SINAPI-código/VTEX.
- **R31.23 — ESCOPO DECIDE O PREÇO ZERO.** O agente de preços pôs R$ 55 mil em luminárias de paisagismo que a exclusão da
  planilha manda deixar "só o ponto", e R$ 14 mil em disjuntores já incluídos na caixa MEC. Antes de aceitar preços, cruzar
  com as exclusões/considerações e com o que o preço de referência já contém.
- **R31.24 — FAMÍLIA DE MATERIAL POR REGRA: A ORDEM DAS REGRAS TEM ARMADILHA; CONFERIR A SOMA POR FAMÍLIA ANTES DE IMPORTAR.**
  "MEC-IX … medições em barramento blindado" caiu no busway; corrigido, os trechos de busway ("QDC-21 → shaft") caíram na
  entrada. Teste: Σ por família = Σ do agente de preços por família (busway 308 mil) antes de gerar a dashboard.
- **R31.25 — IMPORT_SHEET DEIXA VÍNCULO ÓRFÃO PARA O TEMPORÁRIO.** Mesmo sem fórmula apontando, o Excel pediria "atualizar
  vínculos". `revisao-apply-ops.ps1` agora faz BreakLink de `imp_*` depois do ChangeLink; checar 0 externalLinks no final.
- **R31.26 — DASHBOARD PADRÃO-OURO EM OUTRA OBRA: ADAPTAR, NÃO COPIAR.** Do TAG ficaram banner, cartões, premissas, rosca,
  barras e ABC; mudou a tabela (família em vez de categoria; sem "R02 × atual" na 1ª precificação), cabos do memorial como
  linha/cartão estático, nomes curtos na ABC (SUBSTITUTE do miolo repetido), altura das linhas de gráfico (14 famílias →
  página 3 em branco). Sempre exportar pelo Excel e olhar as páginas.
- **R31.27 — EAP DE OUTRA OBRA NO MESMO PADRÃO: TRANSFORMAR A PASTA-MODELO PELO EXCEL, NÃO RECONSTRUIR.** A EAP do Obra M saiu
  da EAP Obra S R05 pelo Excel (COM): renomear colunas das tabelas atualiza as referências estruturadas; apagar colunas
  ajusta SUM, COUNTA e colunas auxiliares; o painel "EAP confere" e as fórmulas dinâmicas ficam. Antes de apagar colunas,
  mover os cartões mesclados do topo (Cut mantém as fórmulas) e remesclar depois. Dados (Lista Global, Mapa, considerações)
  vêm de um JSON gerado em Python com asserts de total por origem.
- **R31.28 — TABELA COM LINHA DE TOTAL: REDIMENSIONAR PARA N + 1.** A tbListaGlobal tem "TOTAL GERAL": redimensionar para
  N linhas gravou o último item em cima do total; o #N/A se espalhou pela EAP e o total ficou R$ 28 mil abaixo. Testar
  ListObject.ShowTotals antes do Resize.
- **R31.29 — POWERSHELL + EXCEL: QUATRO ARMADILHAS.** (1) variáveis não diferenciam maiúsculas: `$c`/`$p` do laço apagavam
  `$C`/`$P` das abas — nomes longos para objetos; (2) depois de gravar texto em Value2, o vinculador do PowerShell recusa
  matriz em Value2 ("não é possível converter Object[,] em String") — gravar matriz pela propriedade Formula; Int64 do JSON
  vira double (VT_I8 o Excel recusa: 0x800A03EC); (3) Excel ocupado (RPC_E_CALL_REJECTED) em pasta pesada — registrar
  filtro de mensagens COM (IOleMessageFilter) e rodar em -STA; (4) script com acento e "Σ" precisa de BOM UTF-8.
- **R31.30 — O QUE A OBRA PREENCHE TEM DE SALTAR AOS OLHOS (OPERADOR).** Âmbar cheio, texto escuro em negrito, borda,
  mensagem de entrada (validação "só mensagem") explicando o que pôr, e aba "PREENCHER · OBRA" no início com link, pendentes
  e situação. Cor fixa em lista dinâmica (Top 15) vira formatação condicional pela disciplina.
- **R31.31 — PREÇO DE LEVANTAMENTO: HIERARQUIA DECLARADA E SOMA SEM DUPLICIDADE.** Ordem: preço que o operador já usou na
  mesma praça → EAP/propostas anteriores ×INCC → SINAPI da praça (com código) → mediana de distribuidores → fabricante
  (confiança C, sob cotação). Cada preço com fonte, data e confiança. Somar por descrição (a mesma descrição aparecia em
  várias seções: R$ 1,54 mi × R$ 1,11 mi). Quadro repetido em série: avulso E série (calibração do operador 0,40, R26.8).
- **R31.32 — EXCEL INVISÍVEL NÃO CAPTURA TELA: PARA OLHAR, EXPORTAR POR ÁREA DE IMPRESSÃO.** CopyPicture com o Excel invisível
  devolve imagem em branco. Abrir a cópia só leitura, definir PrintArea no trecho, uma página (FitToPages 1×1, paisagem),
  ExportAsFixedFormat e renderizar. Aba oculta não exporta (não é erro).
- **R31.33 — LOGO DO CLIENTE DA OBRA: VERSÃO PARA O FUNDO E SEM COBRIR A REVISÃO.** Planilha de tema escuro leva o logo
  negativo, recortado do transparente e posicionado à esquerda da marca de revisão; banner de dashboard pode reaproveitar
  arte genérica, nunca a de outra obra com nome.
- **R31.34 — DECISÕES DO OPERADOR EM LOTE, NO FORMATO DELE.** Lista numerada com opções, premissa vigente e recomendação;
  ele responde "R:" sob cada item (às vezes em texto colado). Resposta ambígua (ex.: "seguir com ±0,6 m") vira interpretação
  declarada na resposta seguinte, não suposição silenciosa. Pergunta de "qual peça" sempre com o nome, o local e o recorte.
- **R31.35 — PREÇO ZERO TAMBÉM É PENDÊNCIA (OPERADOR).** Na EAP, "sem preço" contava só célula vazia; o operador zerou os
  itens e o painel passou a "✔ preenchido". Regra: todo preço zero OU vazio da Lista Global é verificado e preenchido pela
  obra — contador = COUNTIFS(preço,0)+COUNTIFS(preço,"") na aba PREENCHER e na dashboard; destaque por formatação
  condicional (some quando preenche), fórmula SEM função (`=$H5=0`: a condicional usa o idioma local, OR × OU).
- **R31.36 — "PREVER VERBA = Sim" NAS CONSIDERAÇÕES VIRA ITEM DE VERBA NA LISTA GLOBAL E NO MAPA.** Uma linha por exclusão
  marcada (descrição "Verba · …", vb, 1, preço a preencher, Ref. Origem = linha da consideração, família F23, código
  próprio quando a EAP tem — bombas, reservatórios, gerador, sistemas especiais — senão a linha de verbas da disciplina;
  rateio 100 % itens globais). "Sim" já coberto por outra verba (fixações) não duplica.
- **R31.37 — REVISÃO PEDIDA SOBRE A PLANILHA QUE O OPERADOR EDITOU: TRABALHAR NO ARQUIVO DELE E SEGUIR O ESTILO DELE.** Diferenciar
  célula a célula o arquivo dele × o gerado (valores E formatação) antes de mexer: ele marcou 47 de 49 zeros com o estilo de
  lançamento manual do modelo (2A2410/FFBC33) e trocou o âmbar forte por esse estilo — adotado na R01, cobrindo também os
  que ele não marcou. Linha nova de tabela herda o estilo padrão da tabela: copiar formato e altura da vizinha. Estilo de
  regra condicional: atribuir pela coleção (`FormatConditions.Item(n)`) e conferir o `dxfId` no XML.

---

## Categoria 32 — Conexões de água fria pela LÓGICA DE COMPRA do operador (aula HID-007, Obra A, 18/10/2026)

> Origem: aula gravada pelo operador sobre a `PJA-HID-PE-007` (12 min 54 s) + respostas às dúvidas das HID-008/013
> (repassadas pelo JARVIS). Material: `projects/obra-a/levantamento/agua-fria/aula-isometrico/` (LICAO-HID-007.md, gabarito
> anotado, tabelas por folha). Aplicada no Obra A (HID-008/013/014/019/020) e no brief da hidráulica do Obra V (19/10).
> Registrada na squad em 19/10 — até então só existia na pasta do Obra A.

- **R32.0 — PRINCÍPIO: AS REGRAS SÃO LÓGICA, NÃO LISTA; TODA PEÇA DESENHADA SE CONTA.** "Eu não te mostrei uma lista, te
  mostrei uma lógica. O dever de contar as peças certas é seu." Método por ponto: bitola do tubo → o que chega e o que
  sai → rosca do aparelho/registro → peça que faz a transição. Peça desenhada sem regra específica entra com o nome de
  catálogo coerente com as bitolas; dúvida só sobre O QUE a peça é, nunca sobre SE ela entra.
- **R32.1 — BITOLA PRIMEIRO; MUDOU NA CURVA, A CURVA É DE REDUÇÃO** (cotovelo PEX 25 × 20, não cotovelo 20). Localizar o
  detalhe na planta para saber o que chega (o isométrico não mostra a origem).
- **R32.2 — REGISTRO EM AMBIENTE (apto ou área comum) = BASE + 2 CONEXÕES; REGISTRO BRUTO SÓ EM SHAFT, ÁREA TÉCNICA, CASA
  DE BOMBAS, BARRILETE.** Gaveta: base 3/4" + 2 conexões fixo macho PEX (bitola) × 3/4". Pressão (chuveiro): base 1/2" + 2
  conexões fixo macho PEX 20 × 1/2". Chegada em PVC ø25 e saída em PEX: base + 1 adaptador soldável curto 25 × 3/4" + 1
  conexão fixo macho PEX 20 × 3/4".
- **R32.3 — PONTA DE APARELHO:** chuveiro = cotovelo com base fixa corpo extra longo PEX 20 × 1/2"; lavatório, vaso, pia =
  joelho de transição fêmea terminal PEX 20 × 1/2"; máquina de lavar e tanque = × 3/4" (rosca do rótulo do ponto). Tê pelas
  três bitolas que encontra.
- **R32.4 — CONJUNTO DO HIDRÔMETRO (corrigido pelo operador):** hidrômetro 3/4" + 2 tubetes 3/4" + 2 luvas azuis soldáveis
  25 × 3/4" + registro de gaveta BRUTO 3/4" + 2 adaptadores soldáveis curtos 25 × 3/4" (só no registro). A bitola e o
  tamanho mudam por projeto; a lógica fica.
- **R32.5 — SAÍDA DO SHAFT: O CRITÉRIO É O MATERIAL A JUSANTE.** Se segue em PEX, as 90° desenhadas não se compram (PEX a
  granel) e entra a transição PVC→PEX (joelho 90° soldável com bucha de latão 25 × 3/4" + conexão fixo macho PEX 25 × 3/4").
  Se segue em PVC, contam as 90° do desenho e não há transição. Conferir o rótulo da linha na planta antes de cortar.
- **R32.6 — DOBRA/CANTO SEM CORPO DE CONEXÃO NÃO VIRA COTOVELO** (base do montante, canto vivo). Tê com saída tampada pede
  conferir na planta se ali há ponto omitido no detalhe (MLR); se houver, entram tê, terminal e o tubo que falta. Na dúvida
  sobre a forma da peça, a planta decide (tê "de 4 bocas" era tê girado).
- **R32.7 — "DETALHE Hx = Hy" É ATALHO DE LEITURA, NÃO DE CONTAGEM:** contar detalhe por detalhe o que está desenhado; o
  "igual" com peça a mais conta e avisa. Apartamento sem chamada de detalhe = pelo equivalente (ou espelhado), conferindo a
  planta. Manifold: cotovelo + base de gaveta + 2 conexões + módulo aberto (DN das saídas) + válvula F×F + conexão + cap.
- **R32.8 — EM PROJETO REVIT, A FAMÍLIA DO MODELO NÃO É A PEÇA COMPRADA.** O Revit modela o que o projetista desenhou
  (registro, "Curva" de PEX, joelho), não o kit de compra. Contar as famílias (fato) e aplicar R32.0–R32.7 por cima, com a
  correspondência família → peça comprada declarada; onde não der para decidir pelo desenho, pergunta numerada.

---

## Categoria 33 — Levantamento completo de projeto Revit, 10 disciplinas, frentes + conferente às cegas (Obra V, 19–20/10/2026)

> Origem: Obra V (Construtora C / Construtora V, Palhoça/SC), 195 arquivos EPB (Revit → DWG/PDF), 4 torres, 272 unidades. 11 frentes em
> paralelo + consolidador + conferente externo às cegas (JARVIS) nas 3 plantas-tipo de maior multiplicador. Registro do
> processo: `projects/obra-v/PROCESSO-LEVANTAMENTO.md`; log: `projects/obra-v/levantamento/CHECKPOINT.md`.

- **R33.1 — REVIT: O FATO ESTÁ NO BLOCO, MAS A PRANCHA PODE TER SÍMBOLO SEM BLOCO.** Na PR-004, 10 tomadas 10 A por andar
  estavam desenhadas encostadas na tomada 20 A com UM bloco só (o da 20 A); 2 tomadas de piso e 9 pontos também sem família.
  A frente contou 113, o conferente pela prancha 123; o controle (apto 03, onde o modelo tem os dois blocos) provou. Regra:
  em Revit, contar pelo bloco E pelo símbolo da prancha; ponto só no símbolo entra (com caixa e descida) e vira pergunta
  "contar ou não" com impacto — nunca some calado.
- **R33.2 — SÍMBOLO DE TUBO VERTICAL EM PLANTA NÃO É TUBO.** Dois traços curtos em cruz (0,115–0,20 m) no centro da prumada
  herdaram o Ø do vizinho e viraram tubo horizontal: ø100 da planta-tipo de esgoto 13,24 → 9,63 m/pav (−4,40 m/pav em todos
  os Ø). Filtrar a cruz antes de medir, em toda planta de hidráulica/esgoto; recorte "símbolos não contados" no mapeamento.
- **R33.3 — DXF DO REVIT REPETE GEOMETRIA E ÀS VEZES NÃO TEM O SISTEMA.** Tubo exportado 2–4×, peça 3× no mesmo XY (a soma
  crua da HID-012 dava ~4× o real); no SAN executivo todo traço é BYLAYER branco e o sistema só existe na COR do PDF → alinhar
  DWG × PDF pelos rótulos e ler a cor sob o eixo. Cor fora da legenda (ciano = ramais de cozinha/lavanderia = espuma; verde-limão
  "água de reúso" = dreno de AC) se identifica pelo traçado e se declara.
- **R33.4 — A UNIDADE MUDA ENTRE REVISÕES DO MESMO PROJETISTA.** O teste do motor (anteprojeto) achou cm/mm; os executivos
  vieram em METRO. `$INSUNITS` por arquivo, sempre, e uma cota conferida por prancha.
- **R33.5 — LISTA DO MESMO MODELO BIM NÃO CONFERE; O CONFERENTE ÀS CEGAS CONFERE — E TAMBÉM ERRA.** As listas "levantadas no
  modelo BIM" batem com o DWG por construção. A referência às cegas (outro caminho, sem ler o trabalho da frente) achou 3 erros
  reais nas 3 plantas-tipo; e a própria referência deixou 33 m sem Ø (a frente estava certa). Divergência se resolve NO DESENHO,
  entre os dois, item a item; só o que é conceito sobe ao operador.
- **R33.6 — PÉ-DIREITO: UM VALOR POR DISCIPLINA, DECIDIDO NA ABERTURA.** O corte da elétrica dava térreo→1º 3,35 m; PPCI/HID
  3,00. Duas frentes elétricas usaram valores diferentes até a integração. O prédio anexo (acesso/lazer) tinha pé-direito próprio
  numa elevação da planta (4,05 / 2,72 m) e legenda própria (tomada média 1,10, alta 2,10). Regra: o building.yaml traz o
  modelo vertical POR DISCIPLINA e por prédio, com a fonte; frente que achar outro valor PARA e avisa.
- **R33.7 — CONSOLIDADA POR CATEGORIA COM SUMIF GLOBAL: A MESMA DESCRIÇÃO EM DUAS CATEGORIAS = TOTAL EM DOBRO.** A base
  elétrica da Construtora C consolida por categoria (disciplina · seção) e cada linha soma a descrição em todas as abas: a caixa 4×2
  apareceu em 5 categorias (5×). Corrigido no integrador da squad (uma linha por descrição, na 1ª categoria) e no verificador
  (acusa repetida). O Obra A saiu com o mesmo erro nas TRÊS bases (Hidrossanitário 45 descrições repetidas, Água Fria 9, Elétrica 18 — conferido no arquivo entregue e regerando pelo integrador corrigido): R31.21 vale para TODAS as bases, e o verificador agora acusa.
- **R33.8 — NOME DE ITEM DAS FRENTES NÃO VAI CRU AO CLIENTE.** Os itens traziam local ("— aptos (finais 01–08)") e termos internos
  ("(R27.7)", "família 'DS_…'", "0x7f7f7f", "ver I-11", "(nome da lista)", "legenda: 25 cv; modelo: …"). Limpeza por config da
  obra (`limpeza.remover`) no integrador, também no título das folhas e das seções; o verificador aplica a MESMA limpeza.
  Cortar tudo no travessão juntou tipos diferentes ("Ponto de consumo — Chuveiro/Lavatório…" → 1 item): remover só padrões
  explícitos. Varrer o XML inteiro: "OBRA S"/"Obra S" órfãos no sharedStrings e o absPath do modelo no workbook.xml.
- **R33.9 — FRONTEIRA DISPUTADA SE DECIDE PELO BRIEF, COM MENSAGEM "DECISÃO FINAL" ÀS DUAS FRENTES.** Bombas da piscina
  (hidráulica conta, elétrica não), ligação caixa do pé da torre → PV (da implantação), subida térreo → tê do 1º (da torre,
  adotada C), duto "exclusivo PPCI" dentro do tronco de telecom (telecom mede, vai à planilha PPCI). Cada trecho de fronteira
  leva `obs` "fronteira — dono X".
- **R33.10 — 11 AGENTES EM PARALELO: LANÇAR EM LOTES; VIGÍLIA POR TEMPO REAL.** Lançar 11 de uma vez deu "Lock file is already
  being held" em 4 (relançadas). Vigília que ordenava hora como texto deu falso "parado desde 23:59" depois da meia-noite:
  ordenar por epoch. O CHECKPOINT com "RETOMAR AQUI" atualizado a cada marco segura a compactação.
- **R33.11 — DÚVIDAS DE 11 FRENTES VIRAM UMA LISTA ÚNICA (A conceito · B projetista · C ciência).** Um agente consolidador
  fundiu duplicatas (pé-direito em 4 frentes = 1 item) e ordenou por impacto: 110 itens, 60 para o operador. As recomendações
  do próprio consolidador (sem base no relatório da frente) vêm marcadas como tal.

---

## Categoria 34 — Disciplina nova por pesquisa: base de conhecimento de HVAC (20/10/2026)

> Origem: pedido do operador ("se tornar o maior especialista em HVAC do mundo"). Cinco frentes de pesquisa em paralelo
> (normas · projeto · instalação e levantamento · preços · reengenharia) com brief comum e dois conferentes independentes
> nas fontes primárias. Conferência: 129/145 afirmações de normas e preços e 701/770 campos de tabela conferiram; os
> erros abaixo foram pegos pelo conferente, não por quem escreveu. Base em `data/hvac-*` e `data/hvac-pesquisa/`.

- **R34.1 — O BRIEF DO COORDENADOR TAMBÉM ERRA: A REGRA DE EVIDÊNCIA TEM DE PERMITIR CORRIGI-LO.** O brief afirmava que a
  NBR 16655 era a norma de segurança de refrigerante (é instalação de split residencial; segurança é NBR 16069 / ISO 5149).
  Duas frentes corrigiram porque o brief exigia fonte por afirmação e não aceitação da premissa. Brief de pesquisa nunca
  "informa" norma ou número: lista o que verificar.
- **R34.2 — MANUAL DO MERCADO BRASILEIRO PREVALECE SOBRE O DE OUTRO MERCADO DO MESMO PRODUTO.** LG Multi V 5: o manual dos
  EUA dá parede de 0,76 mm e limite de 200/225 m; o manual em português (220 V 3~ 60 Hz) dá **0,99 mm** a partir de 5/8" e
  **150/175 m** (200/225 só em aplicação condicional). Com o manual dos EUA, o cobre de 0,79 mm de mercado "passaria".
  Regra: registrar o mercado do manual em cada linha; havendo versão BR, ela manda; sem versão BR, a linha é B.
- **R34.3 — COTA DE FABRICANTE: CONFERIR A REFERÊNCIA (BASE × TOPO × CENTRO) NA FIGURA, NÃO NO NÚMERO.** "Midea 2,3 m ou
  mais", "Elgin 2.300–2.700 mm" e "Gree mín. 250 cm" foram lidos como topo da evaporadora; as figuras cotam a **base**. Com
  isso a regra de levantamento deixava a evaporadora 0,25–0,35 m abaixo do mínimo e escondia que, em pé-direito de 2,50–
  2,60 m, a Gree não cabe. Afastamento da Samsung idem: o 600 era lateral, a frente é 1.500 mm.
- **R34.4 — "VIGENTE" SE PROVA COM O DOCUMENTO NA BIBLIOTECA, E O GUIA ACOMPANHA O DOSSIÊ.** A Portaria Inmetro 550/2026 foi
  confirmada no DOU por uma frente depois que o guia já estava escrito com "só notícia" — a síntese ficou para trás da
  pesquisa. E a afirmação nº 1 do guia (NBR 16401-3:2024 cancelada) não tinha o documento salvo até o conferente cobrar.
  Regra: toda vigência citada na squad tem o PDF/HTML na biblioteca; ao fim, reler os dossiês atualizados contra a síntese.
- **R34.5 — INFERÊNCIA DE NORMA SE ESCREVE COMO INFERÊNCIA.** "Na CELESC o AC dos apartamentos já está na demanda por área"
  não está na N-321.0003 (ela só não tem parcela de AC para apartamento). Virou base de uma reengenharia e de um ponto cego.
  Reescrito como interpretação, com a consequência correta: somar o AC por cima é critério conservador permitido (5.6.1.2),
  não não conformidade.
- **R34.6 — INSUMO SINAPI: LER A DESCRIÇÃO INTEIRA ANTES DE TIRAR A ESPESSURA OU A UNIDADE.** "Manta lã de vidro 1200 mm x
  25 m" virou "25 mm de espessura" (é largura × comprimento do rolo); canto TDC "7,41 por m²" era por m² **fabricado** (instalado
  7,96); composição de linha frigorígena traz o isolamento embutido (32 mm no 3/4", de água gelada). Coeficiente SINAPI se
  usa com a base dele.
- **R34.7 — BUSCA WEB É RECURSO COMPARTILHADO E FINITO.** As 200 buscas da sessão acabaram no meio das frentes; quem já tinha
  baixado os PDFs seguiu por URL direta e pelos arquivos dos colegas. Em pesquisa grande: baixar a fonte primária assim que
  achar (não só citar a URL), pasta comum entre as frentes, e guardar tudo na biblioteca ao fim.

## Categoria 35 — Pacote de cotação de climatização, estudo ao cliente e esclarecimento de aditivo (Obra G, 21/10/2026)

> Origem: primeira obra real de HVAC do conselho (Empresa R, reforma dos aptos 2703 e 2603 do Obra G,
> Cidade Exemplo-SP). Quatro entregas no mesmo dia: escopo de instalação para cotação (2 unidades, croqui A3, planilha), estudo
> da adega para o cliente, esclarecimento do Aditivo 01 questionado pelo contratante e lista de equipamentos por marca
> para distribuidores. O operador aprovou o escopo ("Ficou excelente") e pediu o conjunto como padrão de entrega. Ele fez
> **cinco correções** (R35.10, R35.12, R35.13, R35.14, mais a do texto dos ralos em R35.10); os demais gaps eu peguei na
> conferência, vieram dos pesquisadores depois da 1ª emissão, ou só apareceram ao transformar o trabalho em padrão
> (R35.5). Padrão: `tasks/cotar-climatizacao.md` e `tasks/esclarecer-aditivo.md`.

- **R35.1 — R-32: CARGA DO SISTEMA × MENOR AMBIENTE ANTES DA 1ª EMISSÃO.** A conferência já estava no `hvac-specialist`
  ("carga total ÷ menor ambiente") e eu não rodei: o escopo e o estudo saíram sem ela, e o pesquisador trouxe depois que a
  LG 48k com 72,8 m leva ≈ 3,3 kg de R-32 e pede 6,8–10,2 m² de piso em CADA ambiente servido (suíte 02 de 9 m² no limite;
  adega fechada não atende). Os dois documentos foram refeitos. Em multi, a carga é a do sistema inteiro (fábrica + g/m
  além da pré-carga) e manda o menor ambiente. Roda no F3 do padrão, antes de qualquer documento.
- **R35.2 — FRENTE DE PESQUISA ABERTA QUE SUSTENTA A RECOMENDAÇÃO BLOQUEIA A EMISSÃO.** Entreguei o escopo com o pesquisador
  do multi-split ainda rodando ("vou conferir se ele já fechou, porque a referência da condensadora depende dele") e a
  lista de equipamentos com "a indicar" no split da adega porque o pedido extra não tinha voltado. O relatório final trouxe
  a área mínima do R-32 (R35.1); o acréscimo trouxe o limite de 15 m do split avulso contra os 15,5 m da linha da adega, o
  que mudava a leitura de duas marcas. Cada um custou uma reemissão. Ou espera, ou entrega como prévia declarada.
- **R35.3 — CONTEÚDO MUDOU DEPOIS DE SALVO NA PASTA DA OBRA → REVISÃO NOVA.** Atualizei o escopo, o estudo e a lista de
  equipamentos regravando o mesmo R00 ("se você já tinha algum aberto, reabra"); o operador podia já ter mandado o R00 a
  fornecedor. No esclarecimento do aditivo, o Windows bloqueou a cópia (PDF aberto no leitor, "Permission denied") e a
  saída foi o R01 — que é o certo para qualquer conteúdo novo. Regravar o mesmo nome só com o operador confirmando que
  nada saiu. Nunca `rm` (foi negado duas vezes na sessão): pasta nova (`prevN`) para prévias.
- **R35.4 — UMA FONTE DE METRAGEM, E TRAVA NO NÚMERO ESCRITO POR EXTENSO.** O pesquisador do acréscimo citou 15,1 m para a
  linha da adega (medida da 1ª versão do croqui); o croqui atual dá 15,5 m. Os textos da lista de equipamentos citavam
  72,8 / 57,2 / 22,2 / 15,5 m digitados. Regra: `geo.py` é a fonte única; brief de pesquisa recebe a tabela gerada dele
  na hora do envio; todo texto com número por extenso leva `assert` contra a fonte (feito em `equip_data.py`).
- **R35.5 — VALOR DE DOCUMENTO AO CLIENTE SAI DE CÁLCULO NO GERADOR, COM `assert`.** O esclarecimento do aditivo saiu com
  todos os valores em reais digitados (calculados na conversa) e sem trava — contra R17.12 e R17.13 —, e nenhum gerador
  da sessão tinha `assert`. Só apareceu ao transformar o trabalho em padrão. Corrigido: `trava()` recalcula os quatro
  cenários pelo critério do contrato (BDI sobre o custo direto, NF sobre o subtotal, arredondamento a cada etapa) e para
  o build se divergir; regerado com texto idêntico ao entregue.
- **R35.6 — DOCUMENTO POR UNIDADE: VARRER A UNIDADE B ATRÁS DO QUE É SÓ DA A.** O escopo do 2603 herdou "L1…L5" do 2703 (o
  2603 tem quatro circuitos). A checagem de texto pegou antes da entrega. Termo exclusivo de uma unidade (adega, L5, EV-05)
  entra na lista de tokens proibidos da outra, e o texto que enumera sai do dado da unidade.
- **R35.7 — CÓDIGO DE MERCADO É DADO QUE VENCE.** A cassete LG AMNW24GTTC0 só aparecia em kit com a Z5UQ48GFB1, que é só frio
  (entrou como referência no escopo antes de alguém notar); a Samsung AJ140 estava "indisponível" em todas as lojas; os
  códigos Daikin VRV FIT saíram da série, não de ficha BR. Lista para distribuidor: data da pesquisa na capa, "confirmar"
  em toda linha sem fonte A, código inferido marcado, desconhecido como "a indicar", e reconferir antes de cada emissão
  (`data/hvac-multisplit-marcas.yaml` traz a data e as lacunas).
- **R35.8 — MOTOR NOVO REPETE OS DEFEITOS QUE O MOTOR ANTIGO JÁ TINHA CURADO.** Na base Empresa R, criada na sessão, cada
  documento passou pelos mesmos defeitos: resumo da capa estourando o rodapé (escopo e lista de equipamentos), bloco de
  marca partido entre páginas, página só com o quadro "Anexos", esquema vertical com três colisões de texto, linha
  "Total proposto" com texto escuro sobre fundo escuro, frase da capa encostando no valor. Todos pegos na conferência por
  imagem, mas cada um custou uma rodada. Agora no padrão: `KeepTogether` por bloco, `CondPageBreak` por seção, diagrama
  testado isolado, cor de texto explícita em linha de total, conferência página a página (R18.22).
- **R35.9 — IDENTIDADE SEM MOTOR NA SQUAD VIRA MOTOR NA SQUAD.** Não havia base da Empresa R na squad: achei a
  identidade com `find /` (skill `proposta-empresa_r-engenharia` sincronizada, pasta com UUID), montei `rl_base.py` no
  scratchpad com caminho absoluto para essa pasta, e o logo, se faltasse, sumia sem erro. O ambiente também foi
  improvisado (venv descartável; o `mvc-venv` da squad não tinha reportlab, pdfplumber nem openpyxl, e não tem pip).
  Agora: `scripts/empresa_r_base.py`, logos em `data/brand/`, logo ausente para o build, `mvc-venv` completo (instalar com
  `uv pip install --python`). Mesmo espírito da Categoria 13: um motor por identidade, nunca um por documento.
- **R35.10 — AO CLIENTE, NÃO ABRIR COMPOSIÇÃO QUE O CONTRATO NÃO ABRIU (correção do operador).** No esclarecimento do aditivo
  pus um bloco "Ordem de grandeza" (material real de um ponto R$ 80–130; os R$ 500 davam R$ 33 e R$ 24 por ponto novo) e
  abri material × mão de obra dos ralos. O operador mandou tirar tudo: *"não precisa abrir material e mão de obra que nem
  se abriu… fala que é R$ 50 para cobrir a troca dos acabamentos, pois não estava previsto antes esses acabamentos no
  contrato. E ponto."* O argumento fica no nível do documento que o cliente já recebeu; justificativa em uma frase. A
  composição serve para eu analisar, não para o cliente ler (reforça R6.1 e R20.7).
- **R35.11 — PASTA DA OBRA PODE TER ARQUIVO DE OUTRA OBRA.** Na pasta do 2703 estava a planilha RO20260002, do apto 2003.
  Peguei pelo conteúdo antes de usar. Cada insumo tem a obra confirmada (unidade, endereço, cliente) antes de entrar na
  análise (R15.1).
- **R35.12 — O QUE O PROJETO DIZ × O QUE NÓS DECIDIMOS (correção do operador).** O estudo dizia "O projeto prevê uma
  evaporadora de parede (hi-wall) de 7.000 BTU/h"; o projeto só indicava um "climatizador adega". A escolha do split foi
  da Empresa R, porque o nicho é aberto e não parece adega de vinho. Atribuir ao projeto uma decisão nossa tira do cliente a
  informação de que a escolha é discutível — e era justamente o assunto do estudo. Citar o projeto literalmente; decisão
  nossa escrita como nossa, com o porquê.
- **R35.13 — NO ESTUDO AO CLIENTE ENTRA O QUE MUDA A DECISÃO DELE (correção do operador).** Incluí o "conflito de modo" do
  multi-split (se alguém ligar o aquecimento em outro ambiente, a adega para de resfriar) nos limites, no diagrama, na
  tabela comparativa e nas fontes. O operador mandou tirar. Leitura minha, não dita por ele: é uma limitação real, mas
  marginal para o uso do cliente e não ajuda a escolher entre as alternativas. Limitação desse tipo vai para o operador,
  no chat; o documento fica com o que decide.
- **R35.14 — ITEM ADICIONAL A UM SISTEMA NÃO SE PRECIFICA COMO SISTEMA ISOLADO (correção do operador).** A opção "evaporadora
  a mais na multi" saiu R$ 3,5–7,5 mil (equipamento R$ 1,5–2,5 mil + instalação R$ 2–5 mil); o operador corrigiu para
  R$ 2,5–4,5 mil (R$ 1–1,5 mil + R$ 1,5–3 mil): *"achei muito caro"*. A interna sozinha não tem a condensadora (a mediana
  de split completo não serve), e a instalação aproveita a mobilização da obra. A própria pesquisa dava R$ 380–720 de
  instalação de split 9k em SP. Hierarquia: preço do operador > base de preços > pesquisa (R31.31); âncora gravada em
  `precos-hvac-referencia.yaml`.
- **R35.15 — FERRAMENTAL DE AGENTES.** Os dois sub-agentes do pesquisador do multi-split não conseguiram devolver o resultado
  ao agente pai e mandaram para mim (repassei os caminhos); um acréscimo pedido ao pesquisador demorou a voltar e a entrega
  saiu sem ele (R35.2); repeti um comando com `rm -rf` depois de ele ter sido negado. Regras: brief de pesquisa pede o
  resultado em arquivo, sem sub-agentes aninhados; depois de uma negação, não repetir o padrão; script que edita e
  confere no mesmo passo precisa dizer quando não gravou (uma edição do texto elétrico não foi salva porque a verificação
  falhou antes).

- **R35.16 — "ATENDE" EXIGE O FLUIDO DECLARADO DE CADA PEÇA, NÃO SÓ O DA CONDENSADORA.** A lista de equipamentos deu a LG como
  "atende" e o escopo saiu com as cassetes AMNW12GTUC0 e AMNW24GTTC0 sem eu conferir o fluido delas. Só na ficha técnica para o
  instalador (23/10) apareceu que a página oficial da LG declara **R410A** para as duas, enquanto a condensadora Z5UW48GFB1 é R-32.
  Há indício de compatibilidade (kit de revenda com a Z5UW36GFB1 R-32; uma loja diz "intercambiável"), mas não documento da LG.
  Regra: na conferência de marca (F3/F7), ler a página ou a ficha oficial de **cada** código e cruzar fluido, ciclo (quente/frio ×
  só frio) e geração com a condensadora; divergência vira "confirmar por escrito" no documento ao distribuidor. Na mesma leitura
  saíram duas exigências de instalação que o escopo não tinha conferido: entreforro ≥ 200 mm para a cassete (o escopo registra
  rebaixo de ~15 cm) e largura livre do nicho da condensadora (≈ 1.250 mm com cobertura, contra 1.210 mm do projeto).
- **R35.17 — PROPOSTA REVISADA DE DISTRIBUIDOR SE CONFERE LINHA A LINHA, TODA VEZ.** No Obra G a mesma vendedora mandou, em um
  dia, quatro versões erradas do 2703: sem uma 9k e com condensadora que não comportava 61k; dois conjuntos somados (R$ 46,7 mil);
  evaporadoras de parede no lugar das cassetes; condensadora Midea sem o desconto dos outros itens. Cada revisão foi conferida
  contra a lista do projeto (quantidade, tipo, código, combinação, desconto por item) e devolvida com a lista certa e uma
  mensagem pronta. Confirmação técnica do vendedor ("a demanda é da condensadora") vale como indício; o que protege é estar
  escrito na proposta. Ao cliente, o comparativo de marcas vai sem o nome do fornecedor (R20.7) e com o preço travado por assert.

## Categoria 36 — Precificação das 5 planilhas, dashboards e EAP de obra multitorre no padrão Construtora C (Obra A, 24/10/2026)

> Origem: Residencial Construtora V Obra A (Construtora C). Pedido do operador: precificar as 5 planilhas com dashboard padrão-ouro, montar a
> EAP no padrão Obra S R05 com a classificação considerações × exclusões × com/sem verba e consolidar o relatório de análise
> técnica (TNK-202610-081). Scripts: `levantamento/integracao/gerar_precificada.py`, `reports/eap/{dados.py,montar_eap.ps1,
> gerar_eap.py}`, `levantamento/precos/memoria_precos.py` e, na squad, `scripts/excel-conferir.ps1` e `scripts/xlsx_limpar_pacote.py`.

- **R36.1 — AS PLANILHAS-BASE CARREGAM O PAINEL OCULTO DO SUPLEMENTO DE IA.** As 4 bases do Obra S (e a EAP R05) guardam
  `xl/webextensions/*` com a propriedade «claude.fileId»: foi para o cliente em todas as revisões do Obra A até a R02/R05/R03. Toda
  planilha gerada passa por `scripts/xlsx_limpar_pacote.py` (tira webextensions, vínculos externos e nomes-lixo; mantém área de
  impressão, filtros e nomes de modos de exibição `Z_…wvu.` da própria pasta) e a varredura final é **sem diferenciar
  maiúsculas** (o nome da obra-modelo também estava num estilo de tabela: "EAP · OBRA S-style").
- **R36.2 — CONFERIR PRECIFICADA PELO EXCEL, LINHA A LINHA: PREÇO = JSON, TOTAL = Σ LINHAS, DASHBOARD = CONSOLIDADA (+ CABOS).**
  A quantidade que vale é a da planilha: tubos em barra são arredondados por aba de levantamento (implantação e torres), então a
  frente de preço que arredonda sobre o total fica 1 barra abaixo (AF: +R$ 927 em 4 tubos). Diferença de quantidade é
  informativa; diferença de preço trava. `excel-conferir.ps1` lê as células, conta erros e vínculos e exporta abas em PDF numa
  instância própria, sobre cópia (falha de uma exportação não derruba as outras; aba oculta não exporta).
- **R36.3 — ESCOPO DECIDE O PREÇO, TAMBÉM QUANDO A LINHA É «— PONTO».** O agente precificou o aparelho Ventokit (R$ 48 mil) numa
  linha que conta o ponto elétrico; no padrão Construtora C o aparelho é a linha manual 10.005.002.001 da EAP. Zerado com exclusão escrita.
  Exclusão que contradiz o preço ("componentes internos dos quadros" × quadro a preço de conjunto montado) vira consideração.
- **R36.4 — EAP DE OBRA COM POUCAS TORRES: RATEIO PRÓPRIO POR TORRE E COLUNAS APAGADAS LONGE DAS TABELAS.** O modelo dividia a
  coluna única "TORRES (A–H)" por COUNTA; no Obra A cada torre tem a sua coluna no Mapa (ListColumns.Add) e a EAP usa
  INDEX(tbRateio[[TORRE A]:[TORRE C]],0,COLUMN()-COLUMN($G)). Apagar G:J cortou a coluna «Base de cálculo» da tbPremMO (B:G) e
  todas as linhas de mão de obra viraram #REF!: apagar H:K dá o mesmo resultado nos locais (as fórmulas de anexo são por posição).
  Antes de apagar coluna, conferir as tabelas e painéis que ela atravessa.
- **R36.5 — RESIZE DE TABELA COM LINHA DE TOTAL EM MODELO MAIOR QUE A OBRA.** Com 433 itens contra 554 do modelo, o Resize deixou um
  item do modelo dentro da tabela (R$ 290 de diferença) e 120 linhas antigas abaixo do total (#VALUE!). Regra: depois do Resize,
  acertar `ListRows.Count = N` (apagando ou acrescentando) e apagar as linhas soltas abaixo da tabela, no Mapa e na Lista Global.
- **R36.6 — LINHA MANUAL QUE RECEBE ITEM LEVANTADO VIRA MATERIAL; ITEM ZERADO POR ESCOPO NÃO ENTRA NA LISTA GLOBAL.** Cavalete,
  ralos e grelhas, caixas e PVs e tubulação de drenagem tinham quantidade: a linha copia a fórmula de uma linha MAT e o Tipo vira
  MAT (o painel conta "18 manuais"). Pontos de consumo, luminárias, Ventokit, bombas da elevatória e hidrômetro da concessionária
  (preço zero por escopo) ficam fora da Lista Global — senão viram 21 falsas pendências da obra (R31.35); serviço (escavação,
  lastro, reaterro) vai na mensagem da linha de valas, com as quantidades.
- **R36.7 — CLASSIFICAÇÃO DAS CONSIDERAÇÕES EM 4 CLASSES, LIGADA À LISTA GLOBAL.** Coluna «Classificação» por fórmula (Tipo ×
  Prever Verba), cores por classe, «Item na Lista Global» e «Valor da verba» por XLOOKUP ("a preencher" quando o preço é zero ou
  vazio), contagem das 4 classes no cabeçalho. Toda linha "Sim" tem item de verba (R31.36); duas linhas cobertas pela mesma verba
  dizem isso no texto. Verba com base defensável sai com valor (lista do projeto × preço, proporção do material); sem base, sai
  "a preencher" e entra na aba PREENCHER · OBRA.
- **R36.8 — SEPARADOR " · " É RESERVADO NA DASHBOARD DA EAP.** A fórmula das categorias corta o texto em " · " para casar
  "VERBAS · …" com "VERBAS": a categoria "SPDA · ATERRAMENTO E CAPTAÇÃO" sumiu do resumo (97,7 % em vez de 100 %). Categoria de
  material sem " · "; a trava do gerador exige o total das categorias = 100 %.
- **R36.9 — RENUMERAR CITAÇÕES DO MAIOR PARA O MENOR.** Uma consideração nova nos quadros empurrou as da elétrica (7→8 … 15→16) e o
  relatório TNK-202610-081 citava a numeração antiga; trocar 13→14 antes de 14→15 duplica a linha e a trava pega. Depois de
  mudar considerações de uma planilha, conferir todo documento que cita "consideração N".
- **R36.10 — PowerShell + Excel, mais três.** Valor de matriz/JSON passado a `Columns(...)` vira PSObject e dá
  InvalidCastException (usar `Range("X1").EntireColumn`); formato "R$ #.##0" via COM só pelo `NumberFormatLocal` (R30.5);
  saída do powershell.exe vem em cp1252/cp850 — ler com `errors="replace"`.
- **R36.11 — ANTES DE FECHAR, LER AS DECISÕES DE CADA FRENTE DE PREÇO, NÃO SÓ OS NÚMEROS.** Os relatórios e mensagens das frentes
  traziam três divergências de projeto (central de GLP P500 × coletor e pig tails P-190; SDAI endereçável × acionador
  convencional; fabricante da piscina, Sodramar no memorial × Jacuzzi na lista) e um item do detalhe fora do levantamento (fita
  anticorrosiva e envelope de concreto dos enterrados). Só entraram numa segunda rodada, depois do aviso de entrega. Cada
  decisão da frente vira, antes da entrega: consideração/exclusão da planilha, verba ou não na EAP, pendência no relatório
  técnico, ou item da lista ao operador — conferida no texto da prancha.
- **R36.12 — DOCUMENTO AO CLIENTE SÓ CITA DOCUMENTO QUE O CLIENTE RECEBEU, COM O NOME JUNTO DO CÓDIGO (OPERADOR).** O TNK-202610-081
  citava o TNK-202610-077 (documentos pendentes), que nunca foi enviado à Construtora C. Antes de citar um TNK, confirmar com o operador se o
  cliente o recebeu; ao citar, explicar o que é ("Análise Crítica de Projeto (TNK-202610-070), volume 2 do relatório de
  reengenharias entregue em 06/10/2026"), nunca o código sozinho.
- **R36.13 — A ANÁLISE DIZ QUE O LEVANTAMENTO É NOSSO E LISTA ONDE A LISTA DO PROJETISTA FOI USADA (OPERADOR).** [no documento ao cliente, substituída pela R42.14: a lista do projetista é interna] A Tecnnika mede e
  conta no desenho; a lista do projetista é conferência. Toda quantidade tomada da lista por falta de informação na planta (no
  Obra A: conexões dos ramais de esgoto, conexões de PVC da alimentação, acessórios da entrada de serviço, cabos da implantação,
  dreno das Torres A/B, escavação da drenagem) vai numa tabela própria da análise, com motivo e registro na planilha.
- **R36.14 — FALTA DE UNIFILAR NÃO BLOQUEIA LEVANTAMENTO (OPERADOR).** Quadro se levanta por nome e local, como conjunto montado; a
  composição nunca é levantada peça a peça. O diagrama impede validar proteção (disjuntor, DR, DPS) e bitolas — é item de
  "confirmação", não de "bloqueia". A consideração da planilha não pode sugerir que a composição faltou por falta do unifilar.
- **R36.15 — NÃO MEXER NO CONGELAMENTO DA PLANILHA DO CLIENTE; NUNCA CONGELAR POR SplitRow/SplitColumn (ERRO CORRIGIDO PELO
  OPERADOR).** Na EAP do Obra A congelei a faixa de indicadores com `ActiveWindow.SplitRow/SplitColumn` + `FreezePanes`: o Excel
  gravou `state="frozenSplit"` (14 linhas × 7 colunas). A área congelada ficou alta demais e, ao descongelar, a janela continuou
  dividida em 4 painéis (a aba "aparecia duas vezes"). Com o Excel invisível, congelar selecionando a célula também saiu errado
  (coluna A). Regra: bloco novo entra ABAIXO do congelamento do modelo e rola com a tabela; não tocar em FreezePanes/Split; só
  `ScrollRow/ScrollColumn = 1`. Trava na conferência: nenhuma aba com `state="split"`/`"frozenSplit"` e o `<pane>` da aba
  principal igual ao do modelo. Teste real: abrir no Excel, descongelar e contar `Panes.Count` = 1.
---

## Categoria 37 — Síntese do Obra A: o que internalizar para o próximo levantamento (24/10/2026)

O Obra A passou por 7 rodadas depois da R00 e por duas aulas do operador. As regras pontuais estão nas Categorias 27 a 36;
estas são as que valem para QUALQUER obra, escritas para serem lidas antes de abrir as pranchas.

- **R37.1 — PARALELO COM CONTRATO DE SAÍDA, CONFERÊNCIA DESDE A PRIMEIRA NOITE.** Cinco frentes por disciplina, um brief
  comum curto (`levantamento/BRIEF-COMUM.md`) e um contrato único de saída (`itens.json` com método e confiança +
  `mapeamento/*.png` + `RELATORIO.md`) permitiram integrar as 5 planilhas-base em horas. Conferente independente (outra
  sessão, sem ler a frente) por amostragem, item a item; nenhuma quantidade mudou, mas achou explicações erradas e duplicidades.
- **R37.2 — O DESENHO É A FONTE; A LISTA ENTRA MARCADA E VIRA SEÇÃO AO CLIENTE.** Toda linha tem `metodo` (medido, contado,
  regra, lista) e confiança A/B/C. O que veio da lista do projetista fica `lista (não conferida)`, C, e no fim vira a seção
  "Quantidades tomadas da lista" da análise, com motivo (R36.13). No Obra A sobraram: conexões dos ramais de esgoto (plantas
  sem as descidas), conexões de PVC da água fria (símbolos sem diâmetro, isométrico 3D sombreado), acessórios da entrada de
  serviço, cabos da implantação (sem fiação nos eletrodutos de piso), dreno das Torres A e B, escavação da drenagem.
  Cada um é um gap para fechar com ferramenta na próxima obra (`data/gaps-levantamento-autonomo.md`).
- **R37.3 — AULA DO OPERADOR → REGRA ESCRITA → TESTE → APLICAÇÃO COM CONFERÊNCIA.** O isométrico (LICAO-HID-007: 15 regras +
  princípio 0 "toda peça desenhada se conta", teste 42/42) e o gás (LICAO-GAS-001: G1–G18) foram ensinados numa prancha,
  escritos como regra, testados contra a contagem dele e só então aplicados às outras pranchas, com conferência. O
  operador passou a aprovar por amostra ("a C é igual à A, a B é a mesma lógica, vale para tudo"). Toda correção dele
  numa prancha é uma regra para as demais — perguntar "isso vale para todas?" e registrar a resposta.
- **R37.4 — RODADA = REVISÃO R+1 COM PROVA; DECISÃO = PALAVRAS DO OPERADOR NO CHECKPOINT.** Perguntas numeradas com
  recomendação e impacto; resposta aplicada por script idempotente com backup (`aplicar_GAS_*.py`); a revisão anterior vai
  para "Revisões anteriores"; o que não mudou de quantidade é provado (Σ e por diâmetro). O CHECKPOINT com "RETOMAR AQUI"
  e um log por marco sobreviveu a várias compactações em 10 dias.
- **R37.5 — CONFERIR NO EXCEL REAL E DO JEITO QUE O USUÁRIO USA.** XML válido não basta: a planilha abre sem reparo (R21.8),
  preço = JSON linha a linha, total = Σ linhas, painel e dashboard batem (R36.2), 0 vínculos, 0 termos — e o gesto do
  usuário funciona (descongelar, filtrar, imprimir: R36.15). Exportar a aba e OLHAR antes de entregar.
- **R37.6 — HIGIENE DO PACOTE: O CLIENTE SÓ RECEBE OS ARQUIVOS.** Painel oculto do suplemento de IA herdado das bases
  (R36.1), comentários e estilos com nome da obra-modelo, vínculos e nomes-lixo saem; considerações não remetem a figuras ou
  documentos internos; nenhum documento cita outro que o cliente não recebeu (R36.12).
- **R37.7 — CONFERIR A AUTORIA ANTES DE ATRIBUIR AO PROJETO.** O "coletor B-190" e o "pig tail P-190" da PCI-001 eram
  anotações FreeText do operador (com data e hora), não lista do projetista — o projeto nem tinha lista de gás. Antes de
  escrever "o projeto indica", conferir o tipo da anotação no PDF. E ler as decisões e mensagens das frentes, não só os
  números (R36.11): quatro pontos sérios chegaram em mensagens atrasadas.
- **R37.8 — ESPECIFICAR O CERTO QUANDO O PROJETO MISTURA.** P-500 é recipiente estacionário (NBR 13523), não se monta com
  acessórios de P-190. O operador prefere a especificação correta, registrada na consideração, a carregar o erro com
  ressalva ("tem que mudar então, especificar o certo") — G18.
- **R37.9 — PENDÊNCIA SE CLASSIFICA PELO EFEITO NO LEVANTAMENTO.** Bloqueia (sem quantidade), imprecisão (quantidade por
  premissa), confirmação (especificação, proteção, escopo). O que é prática do levantamento (quadro como conjunto montado)
  não é "item não levantado por falta de informação" (R36.14).
- **R37.10 — NO ARQUIVO DO CLIENTE, ACRESCENTAR SEM MEXER NO QUE O MODELO JÁ RESOLVE.** Congelamento, layout, rateio e
  formatos do modelo ficam; o bloco novo entra ao lado ou abaixo. Pedido visual do operador = mudança pequena, testada
  como ele usa. A "melhoria" que congelou os indicadores quebrou a aba (R36.15).
- **R37.11 — A ENTREGA É PACOTE + MENSAGEM.** Planilhas por disciplina + EAP + análise técnica na pasta do drive, EAP e
  análise anexadas, e um e-mail que diz o que foi entregue, afirma o método próprio e o grau de confiança, pede a leitura
  das pendências como confirmação de premissas e deixa claro que é o começo do acompanhamento (task
  `relatar-analise-levantamento`).
- **R37.12 — REFERÊNCIAS NUMÉRICAS DO OBRA A (sanidade da próxima obra parecida, nunca preço).** 3 torres (térreo + 5 tipos,
  9 aptos por andar; Torre B com 7 no térreo = 160 unidades), São José/SC, material com preço de out/2026, sem mão de obra:

  | Disciplina | Material (R$) | % |
  |---|---|---|
  | Hidrossanitário, drenagem e piscina | 532.839,50 | 19,8 % |
  | Água fria | 386.865,83 | 14,4 % |
  | Telecom, elétrica e SPDA (sem cabos) | 612.354,74 | 22,8 % |
  | Cabos | 866.094,98 | 32,2 % |
  | Hidrantes e gás | 288.000,00 | 10,7 % |
  | **Σ listas** | **2.686.155,05** | 100 % |

  EAP: + verbas 45.500,00 + perdas 23.812,58 = **R$ 2.755.467,63 ≈ R$ 17,2 mil por apartamento**. Por local: implantação
  e áreas comuns 35,5 %, cada torre ≈ 20,8 % (≈ R$ 10,6 mil por apartamento da torre), itens globais 1,7 %, piscina
  0,4 %. Cabos ≈ 59 % do valor elétrico. Obra parecida muito fora disso: investigar antes de entregar.
- **R37.13 — PowerShell: COMENTÁRIO `#` NO MEIO DA LINHA ENGOLE O RESTO.** Duas regerações da EAP perdidas porque `# …` antes
  de `; comando` ou de `} catch {}` comentou o resto da linha (MissingEndCurlyBrace). Comentário só em linha própria ou
  no fim real da linha.
- **R37.14 — TODO LEVANTAMENTO PASSA PELO GUARDA DE ÍNDICES ANTES DE SAIR (OPERADOR, 24/10).** Base tirada de todas as obras
  (Obra A, Obra V, Obra S, Physis, TAG, Obra M + kits, viários, retrofit, orçamentos por verba), fora do git em
  `$MVC_BIBLIOTECA/indices/`; método em `scripts/indices-levantamento.py` e `tasks/guardar-indices-levantamento.md`.
  Âncoras do residencial vertical (out/2026): tomadas ≈ 19–22 por apto · interruptores ≈ 8–12 · eletroduto elétrico do apto
  tipo ≈ 93–137 m e de telecom ≈ 39–49 m · cabo de circuito por unidade isolada ≈ 270–320 m (TAG A 249 · B 263 · C 324; Obra M
  A 347 · B 462) · esgoto do apto tipo ≈ 25–38 m · conexões de esgoto ≈ 2,8–3,9 por metro de tubo · água fria ≈ 30–42 m por
  unidade · R$ elétrica+cabos ≈ 8–9 mil por unidade. No Obra A o guarda achou sozinho a medição centralizada (alimentadores 4×
  a faixa), o ralo linear e — em aberto — conexões de esgoto 30 % abaixo das outras obras (justamente as tiradas da lista).
- **R37.15 — COMO NÃO MENTIR COM ÍNDICE (aprendido montando a base).** (1) Unidade de compra × medida: a lista consolidada
  das bases vem em barra/vara/rolo com perda; a coluna da prancha está em METROS, mesmo na linha "br". (2) Classificar pelo
  NOME do item, não pelo contexto entre parênteses ("Tubete para hidrômetro", "Caixa 4x2 (ponto de luz)" não são hidrômetro
  nem ponto de luz); grelha avulsa é topo de ralo já contado. (3) "Conj. c/ 2 tomadas" = 2 módulos. (4) Cabos de UMA fonte
  (memorial ou seção da elétrica) e R$ de elétrica = elétrica + cabos. (5) Andar tipo × unidade isolada × obra inteira são
  índices diferentes; disciplina com bloco por unidade não usa o andar (o andar é só o hall). (6) Colunas da mesma prancha
  somam só com as mesmas repetições. (7) Comparar só dentro do grupo (prédio, viário, kit, retrofit, verba); orçamento por
  verba não entra em material. (8) Conferir a contagem de unidades por quadro de apartamento: o Obra A tem 160 (Torre B com 7
  no térreo), não 162 (posições de medidor). (9) Faixa aponta onde olhar; a prancha decide — nunca ajustar para caber.
- **R37.16 — DUAS MEDIÇÕES DO MESMO PRÉDIO SÃO A MELHOR CONFERÊNCIA.** Kit Polvo × levantamento do Obra A: tomadas 20 × 20,
  interruptores 11,4 × 12,2, eletroduto do apto tipo 134 × 110 m (22 %). Quando houver levantamento anterior da mesma obra
  (kit, orçamento, revisão), gerar a ficha dos dois e comparar índice a índice antes de entregar.

## Histórico de Atualizações

| Data | Projeto | Lições Adicionadas |
|------|---------|---------------------|
| 2026-04-07 | Obra L | Versão inicial — 15 erros mapeados, 5 categorias, 22 regras autoimpostas |
| 2026-04-16 | Condomínio Exemplo (Eletromobilidade) | 14 erros mapeados, 2 novas categorias (6 e 7), 14 regras autoimpostas |
| 2026-05-06 | Obra M (Cross-validation) | 1 erro mapeado, 1 nova categoria (8), 5 regras autoimpostas |
| 2026-06-02 | Obra I (Laudo Estanqueidade Gás) | 1ª produção de laudo PDF com fotos; nova categoria (9), 5 regras autoimpostas; skill mvc-relatorio-tecnico absorvida (renderers de foto) |
| 2026-06-17 | Obra M (Validação de campo retroativa) | Colapso 47→17 REs / R$1,088M→R$120k (82% especulativo); nova categoria (10), 8 regras autoimpostas (R10.1-R10.8) + gate de admissão de RE + pré-filtro de NRE; preditor de fragilidade |
| 2026-06-18 | Obra T | Erro conceitual: confundir polaridade (nº de polos) com amperagem/carga de um dispositivo. Nova categoria (11), 3 regras (R11.1-R11.3) |
| 2026-06-21 | Obra H (Eletromobilidade) | Laudo orientativo + anexo técnico + planilhas Excel nativas. Nova categoria (12), 12 regras (R12.1-R12.12): energia≠demanda/FC, variantes-de-arquivo≠duplicata, não inferir função por nomenclatura, tom "consideração técnica" vs "incerteza", obrigação normativa por pesquisa, dois tetos de capacidade, recorte de prancha A0, validação de xlsx por recálculo |
| 2026-07-02 | Obra H R01 (redesenho pós-feedback do síndico) | Categoria 13 — método de geração de PDF. R13.1: SEMPRE usar a skill `mvc-relatorio-tecnico` (pipeline ReportLab, design Tecnnika oficial) para laudos em PDF; NUNCA gerar via `chromium --headless` a partir de HTML reconstruído (não replica o padrão). Erro cometido e corrigido pelo operador na mesma sessão. |
| 2026-07-05 | Obra I (Laudo Continuidade SPDA) | Laudo de continuidade elétrica de SPDA (17 pontos, 4 edificações, miliohmímetro HTM-02, 31 páginas). Sem erro técnico. Categoria 14 (R14.1-R14.8): R14.1-R14.4 (1a rodada) renderers de foto ausentes na skill, critério ancorado por pesquisa, unidade mΩ/Ω, EXIF de display; R14.5-R14.8 (2a rodada, feedback do operador) registro fotográfico por medição (sub-subseções nível 4), inclusão da foto de projeto com P1/P2, mapeamento explícito de nomes de arquivo, extensão permanente da skill (render_photo/grid + render_quaternary_header + keep-with-next atravessando headers + portabilidade do gerador simples). Skill portada e validada; EXAMPLE 04 criado. |
| 2026-08-02 a 04 | Obra E / NOAH (orçamento de execução — MO) | Primeiro orçamento de EXECUÇÃO DE OBRA do conselho (não VE, não levantamento). Ponderação de MO por pavimento a partir de evidência de prancha (4 indicadores convergentes na elétrica, 2 na hidráulica), quebra em 54 pacotes de serviço, 2 planilhas EAP e 2 propostas PDF (TNK-202608-057 R$741k / 058 R$2,13M). Nova categoria (17), 17 regras (R17.1-R17.17) em 3 frentes: **ponderação** (matriz de complexidade NÃO se aplica; cada disciplina tem sua curva; desconto incide onde existe; base do operador pode já ser líquida — evitar desconto duplo; realocar em vez de reduzir total), **manipulação de planilha** (mapear colunas antes de escrever; nunca alterar larguras; desfazer merges antes de reescrever — bug que engoliu R$111k), **geração** (planilha é fonte de verdade, zero hardcode; travas assert; auditar C&E sem-marcação/marca-dupla; observação em coluna própria; validar tabela por RENDER, não por busca de string — 23 falsos-negativos). 3 melhorias portadas ao motor `mvc-relatorio-tecnico` (truncamento de célula, data-widths, fonte adaptativa em metric-cards). Modalidade B documentada na skill `mvc-proposta-tecnica` + EXAMPLE 05. |
| 2026-07-30 | Obra S — Relatório de Pendências de Projeto | **Erro de escopo e inferência não autorizada.** Operador pediu apenas os NOMES das pranchas de 2 pastas para a seção "Documentos Analisados"; em vez disso abri as pranchas, analisei o projeto, achei 1 diagrama unifilar (QDC-TA) e **reescrevi a pendência do operador** concluindo que estava imprecisa — quando existem 20+ quadros no condomínio sem diagrama. Inferência ERRADA a partir de amostra de 1. Também criei 2 seções não solicitadas. Interrompido pelo operador antes de repetir nos itens 8.5/8.6. Nova categoria (16), 6 regras (R16.1-R16.6): pedido delimita escopo, nunca alterar conteúdo do operador por inferência, ir a fundo ANTES de comunicar (testar amostra contra universo), comunicar ≠ alterar, não assumir incompetência do operador (R10.2 invertida), sinal de alerta ao "melhorar" trabalho do operador. Entregue: relatório de pendências 24 páginas (27 pendências: 22 bloqueia / 3 imprecisão / 2 confirmação), 14 recortes de prancha legendados, via skill mvc-relatorio-tecnico. |
| 2026-07-24 | Construtora I — Obra P1 + Obra P2 (precificação de levantamento) | Precificação de 2 levantamentos por matriz de complexidade (não VE). Sem erro técnico; 2 erros de premissa/cálculo pegos por recálculo em script (homônimo Obra A-Construtora C×Obra A-Construtora I; economia de pacote R$1.600→R$2.300). Nova categoria (15), 6 regras (R15.1-R15.6): homônimo é armadilha, decompor taxa quando escopo difere da âncora, fase não é driver de preço (é observação), sanidade dupla na precificação, conselho calcula/operador crava, estrutura escopeta avulso+pacote. Método da matriz Construtora C reusado (IDS). 2 propostas PDF geradas via skill mvc-proposta-tecnica estendida (callout WARN + box de pacote). Projeto salvo em `data/projects/construtora-i-obra-p/`. |
| 2026-09-09 | Obra A / Construtora C — Construtora V, revisão R01 da TNK-202609-066 | Revisão comercial sem erro do conselho: desconto de 10% (R$ 23.000 → R$ 20.700) e prazo 30 → 20 du com marcos parciais. **Aprendizado:** o pedido trazia "5 du análise + 1 du levantamento/EAP" contra um total de 20 du — os parciais somavam 6. Perguntei em vez de copiar literalmente ou de "consertar" por inferência; era lapso e o operador cravou 15 du. Nova regra **R16.7** (número do pedido que não fecha se pergunta, não se conserta nem se copia) + erro nº 35 na tabela. Método aplicado: R21.1 (gerador construído a partir do R00, nunca da folha em branco), R17.12 (valor derivado, zero hardcode), R17.13/R21.6 (assert travando valor final E soma dos marcos == prazo global), R18.21 (altura do box de prazo derivada do conteúdo, com o cronograma novo dentro), R18.22 (conferência de borda por imagem nas pág. 3 e 4), R20.4 (condição de prazo na pág. 4 varrida junto com o bloco da pág. 3), R6.1 (só o valor final no PDF — sem valor cheio, sem "desconto", sem marca de revisão). Validação: 7/7 tokens obrigatórios, 0 proibidos, 0 `(cid:)`, 0 estouros de margem. Risco declarado em `state.json`: 20 du fica ~40% abaixo dos 33,2 du do caminho de volume da matriz — prazo comercial assumido pelo operador. |
| 2026-09-22 | Obra V / Construtora C — Construtora V, proposta avulsa TNK-202609-067 R00 | Proposta avulsa derivada da proposta-mãe (pacote 5 obras), sem erro do conselho. **Contexto:** 64 DWG ilegíveis pelo conselho; escopo e contagem derivados da nomenclatura dos arquivos + levantamento anterior em PDF (nova **R15.11**). **R15.1 aplicada com sucesso:** confirmado pelo prefixo `EPB` em todos os DWG que esta é a obra de Palhoça, não o homônimo "Obra R"/SJM de São José — ambas com carimbo "OBRA V". **Escopo cresceu** desde julho (44 PDF/5 disc → 58 pranchas no escopo/9 disc, 20 já em PR/PE): comunicado ao operador antes de gerar (R16.4), que decidiu excluir climatização e manter telecom/SPDA. **Aprendizado principal:** o operador levantou o risco de duas propostas ao mesmo destinatário destoarem entre si — nova **R15.10** (comparar razão de índice contra razão de preço antes de emitir a segunda proposta ao mesmo cliente; atenção à leitura invertida por R$/unidade quando a repetição é alta). Comparativo Obra A × Obra V: índice 87,3% × preço 89,4% — coerente. **Risco declarado:** R$ 18.500 fica ~12% abaixo da régua (R$ 20.151-21.960) para escopo 17,3% maior — decisão comercial do operador (R15.5). Método: R21.1 (gerador do Obra A R01 como base), R17.12/R17.13 (valor derivado + asserts), R1.2 (área omitida em vez de estimada), R18.22 (conferência de borda por imagem). Validação: 0 tokens proibidos, 9/9 obrigatórios, 0 `(cid:)`, 0 estouros. |
| 2026-09-26 | Obra N — Laudo de Eletromobilidade Fase 1 (PRG-202609-004 + anexo 005) | Laudo derivado do padrão Obra H, com identidade Empresa P. Sem erro técnico entregue. **Aprendizados:** R12.13 (em BT sem placa de trafo, a âncora é a entrada coletiva — a sensibilidade mostrou o teto oscilando de 0 a 21 pontos conforme o kVA "estimado"; o operador informou 3×250 A e o teto estabilizou em 19); R12.14 (FC das unidades cai com a escala: 0,20 para 20 unidades); correção factual da IT-41 5.6.5 antes de emitir (tomada industrial ≠ "tomada comum de uso geral" — ficou só 5.3 como Não atende); R18.19 reincidente na cópia Empresa P do motor; R18.23 (órfão por reserva de tabela divergente entre render e estimativa — corrigido na causa com `table_reserve()`). Método: fonte única `calc.py` com asserts e sanidade dupla potência × corrente (convergente em 19), templates preenchidos sem número digitado, validação 0 órfãos / 0 estouros / 0 proibidos, planilha do operador preenchida em cópia de entrega com recálculo independente. |
| 2026-09-29 | Obra N — Parecer Técnico de Gestão de Carga PRG-202609-007 | Pergunta do condomínio: o que fazer ao atingir o teto de 19 carregadores. Recomendação validada: começar certo (todo carregador gerenciável: modo 3 + OCPP 1.6J+ com perfil *Smart Charging* confirmado por escrito + protocolo aberto), e ao atingir o teto implantar DLM medindo os circuitos da entrada coletiva — o modelo individual (faturamento no medidor da unidade) é preservado, porque o DLM controla potência, não faturamento. A conta "19 não gerenciáveis ocupam 140,6 kW dos 146,1 kW" serviu ao operador na conversa, mas ele pediu para retirá-la do documento. Revisão do operador: item de documentação no Corpo de Bombeiros saiu do checklist e virou a seção 6.3, que recomenda atualizar o projeto técnico de incêndio (nota em planta com o pavimento dos pontos, IT-41 5.9.2) **5 meses antes do vencimento do AVCB**, com a premissa (do operador) de que as adequações da IT-41 já estão feitas. Os 5 meses saem da soma de 5 etapas de ~30 dias (projeto, análise do CBPMESP em até 30 dias, uma rodada de correção, vistoria em até 30 dias, um retorno de vistoria), com a soma travada por assert no gerador. Pesquisa de mercado: OCPP é comum, mas *Smart Charging* é perfil OPCIONAL no OCPP 1.6 e raramente aparece na ficha; carregadores só-app e balanceamento proprietário de marca não servem. Por decisão do operador, a limitação de potência dos pontos novos ficou fora do documento. Novas R18.24 (data-widths é fração) e R18.25 (phase-timeline ignora `<br/>`). 10 páginas, validação 0/0/0 e conferência por imagem. |
| 2026-10-03 | Obra C — Relatório de Diagnóstico de Consumo PRG-202610-008 + Proposta PRG-202610-009 (Empresa P) | Primeiro diagnóstico de **conta alta em residência com GD**. Método: fatura registra só importação (consumo real = importado + autoconsumo); injeção baixa indica carga diurna; salto em degrau aponta evento; constante de faturamento 40 indica medição indireta por TC e deve ser conferida; banho de usuários efetivos (3, não 4 moradores — correção do operador) contra horas de resistência mostra que o boiler, se vilão, é por perda/configuração (controlador solar Tholz MMZ: anticongelamento e resfriamento do reservatório). **Erros:** (1) R1.2 reincidente — propus nomes ("Ofurô", "Sauna", "Hidro") para rótulos manuscritos ilegíveis de um quadro; o operador corrigiu. Leitura incerta de foto não vira hipótese nomeada. (2) Mover bloco de HTML por recorte de string deixou `</div>` órfão e o PDF caiu de 18 para 9 páginas sem erro — o build agora trava `count("<div") == count("</div>")`. Proposta premium com imagens Higgsfield (ilustrativas, declaradas nas condições) e capa com imagem de fundo (nova opção do motor). |
| 2026-10-09 | Missão: ler DWG sem PDF | Ferramenta `ler-dwg` (ODA + indexador + renderizador próprio). Validada no par DWG/PDF do Obra M ELE-PE-007 (98,4% das palavras do PDF achadas; prancha bate com a oficial). Nova Categoria 23 (R23.1–R23.10): xref externa = ausente, model space ≠ prancha, reproduzir a impressão do AutoCAD (blocos dinâmicos, atributo invisível, ponto-alvo, recorte poligonal, camada de bloco congelada, não plotável), defeito do ezdxf em LEADER, nome é rótulo, comprimento mede linha desenhada, DWG dá mais que PDF, ODA > LibreDWG, performance. |
| 2026-10-12 | Obra T (Construtora I) — Revisão de levantamento 11/06 × 24/08 | **PADRÃO-OURO do motor de revisão.** Sobreposição de 30 pranchas (HD nas de unidade/unifilar), 6+3 agentes, diagnóstico de 89 apontamentos, decisões do operador, R03 escrita pelo Excel COM com 254 alterações comentadas + aba de registro, defeito herdado da Consolidada (vínculo com cópia em Downloads + 23 refs −21) corrigido, relatório TNK-202610-071 (16 p.). Nova Categoria 25 (R25.1–R25.10) + R6.11; task `revisar-levantamento` e scripts `revisao-*` na squad (v1.2.0). |
| 2026-10-12 | Obra T (Construtora I) — Precificação de quadros | 21 quadros precificados pelo diagrama unifilar (método de fabricante): 4 agentes de leitura, normalização com 17 decisões, base de preços permanente (out/2026, SP), motor `quadro-precificar.py`; quadros = R$ 631,7 mil (42,7% do orçamento). Calibração: QD apto dentro da faixa de mercado, comando de 2 bombas +18% sobre o teto (tem seccionadora e 3 contatores); QDC-15 do operador 2,4× abaixo do custo de cobre + NH (mantido, reportado). Categoria 26 (R26.1–R26.7); task `precificar-quadro` (v1.3.0). |
| 2026-10-12 | Obra T (Construtora I) — Levantamento de cabos | 7 agentes (aptos A/B/C–F, pavimento-tipo + cobertura, 1º/2º, subsolo/térreo, alimentadores); ~95 km em 283 linhas e 34 quadros de origem; planilha no formato do memorial do operador; Excel = Python exato. Categoria 27 (R27.1–R27.6); task `levantar-cabos` (v1.4.0). |
| 2026-10-13 | Obra T (Construtora I) — Ferramentas de levantamento autônomo | C1 vetor, C2 grafo, C3 tracinhos por geometria, C5 building.yaml, C6 motor, C9 overlay. Apto A: circuito 1 idêntico à R01, 30/30 anotações lidas certas, 0 divergências; achado na R01: QD→(3)/MLS desenhado em piso e tratado como estimativa (+12 m/apto). Apto B rodou sem ajuste (−0,8 % × R01; convenções da R01 divergiam entre agentes). R27.9–R27.14 (v1.5.0). |
| 2026-10-12 | Obra A (Construtora C) — Levantamento de Kit Polvo | Planilha padrão do operador adaptada em 4 kits selecionáveis (Unidades/Hall × Elétrica/Telecom) com chave SIM/NÃO; 3 agentes por torre + consolidação com travas e recálculo independente (biblioteca `formulas`). 160 unidades, R$ 335,4 mil de referência. Nova Categoria 24 (R24.1–R24.6). |
| 2026-10-06 | Residencial Construtora V Obra A (Construtora C) — Análise de Reengenharias + Relatório em 2 volumes | **PADRÃO-OURO de análise de reengenharias** (operador: "uma das melhores análises que a gente já fez"). 7 agentes isolados com brief comum sobre 86 pranchas (texto vetorial + recortes), preços centralizados (SINAPI 08/2026 SC + varejo), fonte única com asserts, conferência das maiores afirmações no contexto principal, artefato de validação em 3 camadas com `db` (verificadas · arsenal histórico de 65 itens · 20 novas ideias). Validação: 80 procede / 7 ajustar / 4 descartar / 1 dúvida (~93% de sobrevivência). Entrega: TNK-202610-069 (36 p., 37 REs, R$ 147,7 mil aplicáveis + R$ 305,7 mil a confirmar) + TNK-202610-070 (9 p., análise crítica) + documento interno de inconsistências de lista. Nova Categoria 22 (R22.1–R22.21) e componente `re-card` no motor oficial. |
| 2026-10-08 | Obra U (Construtora C) — negociação com suprimentos | Contraproposta de R$ 167 mil (q × u = R$ 151 mil) respondida com R$ 154 mil: 051 R02 R$ 22 mil, 052 R01 R$ 24 mil (1 semana única), 053 R02 24 × R$ 4.500 com diligência e documentação delimitadas; As-Built fora. Novas R15.12 (cortar quantidade antes do unitário) e R21.7 (cópia de aba com imagens no openpyxl). |
| 2026-08-31 | Obra N — Fase 1 R01, Fase 2 R02 e Composição TNK-202609-064 | Sessão de revisão conduzida pelo síndico, em 4 rodadas. **Fase 1:** desconto aplicado na proposta Empresa P (R$ 9.800 → R$ 8.000), só valores. **Fase 2 R02:** documento tornado agnóstico — removida a seção de Divisão de Responsabilidades e todas as colunas Morador/Condomínio (nova Categoria 20, R20.1-R20.6). **Questionamento de rateio:** classificação do SDAI em divisível × indivisível revelou que o 1º aderente pagaria 2,0× o 2º pelo mesmo direito; levado ao síndico com 3 modelos, sem escolher por ele (nova Categoria 19, R19.1-R19.6). **Correção do operador:** extintores são infra comum, não individual — qtd na planilha não define natureza (R19.2); deslocou R$ 4.902 e inverteu a proporção do SDAI para 68,4% comum. **Composição:** planilha nova construída pelo conselho a partir das duas existentes, com rateio em célula viva e plano por perfil de morador (nova Categoria 21, R21.1-R21.6); erro de range em subtotal (`SUM(J63:J63)`) pego na devolução, R$ 350 no total. Proposta TNK-202609-064 (9 pág.) substitui a 061 e a 063: R$ 52.366,86, cota comum R$ 4.775 ÷ 4, com cláusulas de mesmo pavimento e contratação conjunta + tabela de sensibilidade 4/3/2. **Rodadas finais de revisão do documento** (R20.7-R20.9): materiais por fornecedor removidos (cliente não precisa saber a cadeia de suprimentos), razão social + CNPJ lidos dos cartões oficiais, metragem movida da composição do escopo para as premissas em Condições. Proposta final com **8 páginas**. **4 fixes no motor** (R18.13-R18.19): `esc_cell()` para `&` solto em célula ("R&A;"); `draw_logo_centered()` para o par de logos (3,93mm → 0,000mm); `_clean()` preservando `<br/>` em célula (razão social + CNPJ em linhas próprias); `render_table()` reservando tabela curta inteira — descoberto no caminho que o motor **ignora todo page-break além do primeiro** (`honored_pb`), de modo que quebra de tabela só se resolve no render. Armadilha registrada (R18.19): as cópias locais do motor não recebem a fix automaticamente — custou uma rodada. Todas as correções com regressão limpa na TNK-061 R02. |
| 2026-10-14 | Obra N — miolo do quadro dos elevadores (TNK-202610-073) | **PADRÃO-OURO do projeto de quadro para o fabricante.** Decisões com o operador (caixa moldada 3P 50 A, DDR 2P nos poços, DAFFE 2P 10 A sem DR, sem neutro nos circuitos, neutro de reserva isolado, SDM630 3P3W e Altronic SST por elevador), rascunho interativo aprovado, motor de desenho `diagramas_eletricos.py` (unifilar, ligação, frontal e lateral 1:4), render 3D e capa no Higgsfield, PDF de 15 p. pelo gerador `quadro-fabricante-pdf.py` (gerador oficial importado, validação de ocupação por página). Categoria 28 (R28.1–R28.13); task `projetar-quadro` (v1.9.0). |
| 2026-10-14 | Obra A Construtora C (hidráulica) · Obra P2 · TAG (cômodos) | R27.28–R27.36: teste cego, armadilhas da lista, isométrico × ocorrências e kit de ponta, representação por item, conferente independente, leitura × desenho, DWG (seta da chamada, OCS), projeto nunca visto (Obra V) |
| 2026-10-14 | Obra P2 · Obra P1 · Obra F (implantação viária) | R27.37–R27.41: área do viário barrada pelo prédio, eixo de rua em condomínio de casas, gabarito × regra falada (coletor na área comum), tubo em traço e faixa (união geométrica), alinhamento entre pranchas pelas vagas |
| 2026-10-14 (rodada 2) | Obra P2 · Obra P1 | R27.42–R27.46: viário do operador (portaria e rotatória), jardim fora das vagas de concregrama, projeção da portaria não é prédio, config pelo nome do sistema, gás tracejado lido pelo eixo. Elétrica fora da etapa; torneiras só no cruzamento |
| 2026-10-14 (validação) | Obra P2 · Obra P1 (viário: hidráulica e gás) | R27.47–R27.50: tubo pelas bordas medido pelo eixo (esgoto e pluvial caíram 2 a 3 vezes), direção do texto girada (Ø lido sobe), "Nx" não multiplica feixe desenhado, rótulo aceito por inventário da folha. Planilhas VPS-LEV-IMP-R00 e VPA-LEV-IMP-R00 |
| 2026-10-14 (DWG) | Obra P2 · Obra P1 (viário) | R27.51–R27.52: rótulo sem material não ganha material (PVCR Ø200/Ø300 eram inferência; o Ø300 é C.S.); conferência pelo DWG com as mesmas regras; classe pelo tubo; tubo dentro da torre fora; ligação passando da 1ª caixa (aberto). R00 superada |
| 2026-10-14 (dúvidas) | Obra P2 · Obra P1 (viário) | R27.53: caderno de dúvidas com recorte e opções (viario-duvidas.py); rótulo de chamada por elipse; esgoto aceita PVCR; recuo das torres vira pergunta por prédio. Obra P2 56 perguntas, Obra A 64 |
| 2026-10-16 | Obra S (Construtora C) — perdas na EAP R05 | Aba PERDAS (23 famílias, SINAPI com página + FINEP), perda embutida medida item a item, R$ 232,9 mil (2,12 %) incluídos; achados: gás ÷1,05 (levantamento R01), aço da EAP vindo de versão com barra de 5 m (−R$ 11,5 mil), verbas fora do resumo por categoria (_xludf). Nova Categoria 30 (R30.1–R30.6). |
| 2026-10-15 | Obra S (Construtora C) — pendências consolidadas e caixas do entorno | TNK-202610-074 revisado pelo operador (sem o bloco de não-pendências; EL-12 pela origem do PE e ligação ao BEP). Levantamento à parte das caixas (233 caixas, 231 tampas de ferro fundido) gerado pelo Excel a partir do levantamento hidrossanitário e incluído na EAP R04 (Lista Global itens 541–554, Mapa EAP, exclusão 3 reescrita, conferência limpa). Nova Categoria 29 (R29.1–R29.9). |
| 2026-10-18 | Obra M (Vekso) — levantamento elétrico completo R00 | 36 pranchas DWG+PDF (SPHE); 8 frentes + conferente independente; planilha Telecom/Elétrica/SPDA (385 linhas, 0 divergência) + memorial de cabos (121.119 m, fórmulas = Python) + mapeamento + relatório interno. Correção do operador: há telecom (título da folha) e o interior dos aptos só no tipo 1. Conferência: 11 achados aplicados, 2 derrubados pelo princípio do terra compartilhado. Nova Categoria 31 (R31.1–R31.12). |
| 2026-10-18 | Obra M — R01 do levantamento elétrico | Decisões do operador aplicadas (terra não soma, sobras somadas, barramento Al 500/500/315/250 A IP-54, aparente interno PVC × externo aço galv., bombas e AC nas considerações, vínculos da base limpos). R31.13–R31.16. |
| 2026-10-18 | Obra M — R02 do levantamento elétrico | Decisões 5.5–5.18 aplicadas (poço 2 m, boias PP, poste sem cabo, BEP, cabo de massa, caixas de corredor baixas, equipotencialização só a desenhada com recomendação à obra). Correções: 52 m de derivação das MEC fora das planilhas R00/R01; descarte indevido de cabo de frente sem memorial; travas do integrador. R31.17–R31.20. |
| 2026-10-18 | Obra M — R03 precificada + Dashboard padrão-ouro | Preços por hierarquia (obra SP → EAP → SINAPI SP → distribuidores), quadros pelo unifilar (R$ 393 mil, série 0,40), cabos pelo memorial (R$ 615 mil); total R$ 1,98 mi. Dashboard adaptada do TAG por família. Achado: consolidada R00–R02 repetia 34 descrições (laranja 3/4" 9×). R31.21–R31.26. |
| 2026-10-18 | Obra M — EAP R00 no padrão Obra S | 728 itens (elétrica R03, cabos por compra, hidráulica R00, verbas), 8 locais, perdas F01–F23, MO em branco para a obra; transformação da pasta Obra S R05 pelo Excel; aba PREENCHER · OBRA; logo START Obra M. R31.27–R31.30. |
| 2026-10-18 | Obra M — EAP R01 | 6 verbas das considerações (Prever Verba = Sim) na Lista Global e no Mapa; preço zero ou vazio = pendência (55), no estilo de destaque aplicado pelo operador; feito sobre o arquivo dele. R31.35–R31.37. |
| 2026-10-20 | Nova disciplina HVAC (pesquisa, sem obra) | Especialista `hvac-specialist`, guia, regras de levantamento, preços out/2026 SP/SC, 35 reengenharias H-AC, 54 pontos cegos, dossiês e biblioteca de fontes (1,1 GB, fora do git). Dois conferentes independentes: 129/145 e 701/770 conferiram; 11 + 43 divergências corrigidas. Nova Categoria 34 (R34.1–R34.7). |
| 2026-10-21 | Obra G 2703/2603 (Empresa R) — climatização e Aditivo 01 | **PADRÃO DE ENTREGA** aprovado: pacote de cotação de climatização (escopo de instalação por unidade com croqui A3 e planilha; lista de equipamentos por marca LG, Midea, Samsung, Daikin, Daikin VRV FIT, Hitachi, Carrier e Elgin; estudo da adega ao cliente) e esclarecimento de aditivo questionado (proposta R$ 11.619,04 com BDI zero; R$ 11.500 só com BDI negativo). Cinco correções do operador e dez gaps meus. Nova Categoria 35 (R35.1–R35.15; R35.16–R35.17 em 23/10: ficha técnica LG, propostas de distribuidor e estudo LG × Midea); tasks `cotar-climatizacao` e `esclarecer-aditivo`; `scripts/empresa_r_base.py`; `data/hvac-multisplit-marcas.yaml`; geradores na squad com travas `assert` (regeração com texto idêntico ao entregue). |
| 2026-10-24 | Construtora V Obra A (Construtora C) — precificação, dashboards, EAP e TNK-081 | 4 planilhas precificadas (HS R03, AF R06, ELE R04, PPCI R03) + cabos R02 com dashboard; EAP R00 no padrão Obra S com torres de rateio próprio e considerações em 4 classes; relatório TNK-202610-081. Achado: painel oculto do suplemento de IA nas bases (removido). Nova Categoria 36 (R36.1–R36.15); `scripts/excel-conferir.ps1`, `scripts/xlsx_limpar_pacote.py`. |
| 2026-10-24 | Construtora V Obra A (Construtora C) — fechamento e entrega | Indicadores por local na EAP (sem congelar), TNK-081 com método próprio e seção QL, e-mail de entrega. REFERÊNCIA do ciclo completo no topo; Categoria 37 (R37.1–R37.16, síntese para o próximo levantamento e guarda de índices); erros 49–55; task `relatar-analise-levantamento`; wf-levantamento 1.3 (F9 análise técnica, F10 entrega). |
| 2026-10-24 | Base de índices de todas as obras | Guarda de sanidade (`scripts/indices-levantamento.py`, task `guardar-indices-levantamento`, `*guardar-indices`); 15 fichas (6 prédios com levantamento completo + kits, viários, retrofit, orçamentos por verba) fora do git; R37.14–R37.16; erro 56. |
| 2026-10-31 | Obra V (Construtora C) — R01, 136 dúvidas respondidas, documento único TNK-202610-084 e checklist | Revisão R01 de todas as disciplinas com a emissão de 30/10 (delta prancha a prancha, frentes só no que mudou), 5 planilhas precificadas (R$ 6.882.427,38), conferência externa às cegas; dúvidas em página com foto e recomendação; conferência por exceção das tomadas (20 marcações = conjuntos na caixa 4×2"); cabos não desenhados estimados e no total; documento único de 207 p. (105 itens, PR 61 · QL 12 · NL 26) com duas revisões independentes (75 + 9 achados) e checklist xlsx (131 linhas). Correções da 083 ao cliente (AC-ETE-02, AC-ELE-15). Categorias 40, 41 e 42; erros 57–62; skill mvc-relatorio-tecnico com selos `sem_efeito`/`resolvido` e `rot_valor`; task `relatar-analise-levantamento` 1.1. |
| 2026-11-04 | Apto 2703 Cliente A (Obra G) — projeto elétrico completo R00 | Primeiro projeto elétrico autoral, F1–F8 com portões de orquestrador; 5 folhas no CADCraft 0.17 (DXF/PDF/PNG), planilha de material e memorial. Nova categoria (43), 18 regras (R43.1–R43.18), bloco de checklist e erros 63–67. Operador: "muito bom, pode ser melhor" — R01 em preparo |
| 2026-11-05 | Apto 2703 Cliente A — R01 (ciclo de melhoria de 04/11: representação de mercado) | Planta única A1 1:25 com marcas de condutor medidas no DWG de referência, unifilar gráfico, quadro de cargas no formato da referência, detalhes com as marcas, memorial e planilha reformatados; conferência pelo DXF (102/102 trechos, 649 condutores). Regras R43.19–R43.28 e 3 itens de checklist |
| 2026-11-05 | Apto 2703 Cliente A — harness `*projetar-eletrica` (squad 1.18.0) | Método estabilizado em duas rodadas vira estrutura: tarefa, comando, checklist, template e a ferramenta `scripts/eletrica_*.py` (parte genérica). F1–F6 ficam como scripts do projeto com contrato (ponto de generalização pendente para a 2ª obra, regra KISS). Teste: a ferramenta reproduz a R01 do 2703 |
| 2026-11-05 | Apto 2703 Cliente A — R02/R03 (geolocalização, cotas de locação, detalhes 1:20) | Pontos na face da parede pelos vetores da folha 9, símbolos girados pela parede, EL-06 com cota encadeada e sem cruzar parede, EL-07 com detalhes 1:20 (EL-01 com chamada máx. 8,2 mm), regra de inserção medida no DWG do Obra V. R43.29–R43.35 |
| 2026-11-06 | Apto 2703 Cliente A — R04 (revisão do operador: 102 anotações) | Conferência 1 (folha 9 × R03, dois sentidos); conjuntos com xN; texto do original em todo ponto; eletroduto entre luminárias; BWC 02 simples (folha 9 prevalece); LV-03 excluída; varanda refeita; bug de regex de ID. R43.36–R43.39 |
| 2026-11-06 | Apto 2703 Cliente A — R05 (revisão do operador sobre a R04) | Comandos da sala em pares por grupo (4×4 com 4 teclas); condensadora definida pelo pedido de venda, cenário descartado apagado; parte B por conjunto (literal × desenho × material) achou a tomada de 220 V sem símbolo; identidade do emissor no carimbo, capa, assinatura e planilha; cota compartilhada; largura de texto em maiúsculas. R43.40–R43.44 |
| 2026-11-06 | Apto 2703 Cliente A — R06 (revisão final, clareza da planta) | Logotipo fora do carimbo nas A1 (estado global) achado pelo operador; conferência do logotipo; todo trecho marcado na EL-01; EL-08 de identificação dos trechos; auditoria elétrica pela árvore (0 divergência, N2 corrigido); interligação em árvore mínima; G1 a 2 mm medido. R43.45–R43.49 |
| 2026-11-06 | Apto 2703 Cliente A — R07 (planta em duas folhas) | EL-01A pontos e comandos + EL-01B enfiação; texto do original 18 → 30 de 46 nas regras, 0 cruzando eletroduto (conferido no DXF; o log mentia); balão para o detalhe e lista G1; referências cruzadas conferidas. R43.50–R43.52 |
| 2026-10-23 a 11-12 | Obra N — quadro dos elevadores (cotação, entrega, ART) | Proposta da Mega Amper de R$ 11.587 analisada contra a especificação TNK-202610-073 (1 SDM630, barramento a mais, relé WEG com detecção de neutro) e contra o mercado pela API VTEX: preço justo de cerca de R$ 9.300, alvo enviado ao fornecedor. A R01 tinha subestimado o montador (20 % sobre varejo). Relatório de entrega TNK-202611-089 (6 p., padrão premium, foto anotada, faixa do relé de 200 a 240 V, diagrama de interligação para a conservadora); medidores instalados diferentes dos especificados descritos como são. Sugestão de ART e e-mail de encerramento. Categoria 51 (R51.1–R51.8). |
| 2026-11-13 a 14 | Construtora V Obra A (Construtora C) — revisão R+1 com o pacote de nov/2026 (PADRÃO do operador) | Comparativo TNK-202611-090 (104 pranchas, 16 divergências), diagnóstico em página com 20 decisões, planilhas HS R04 · AF R07 · ELE R05 · PPCI R04 · Cabos R03 por cópia de trabalho com registro (0 variação sem registro), EAP R01 e análise TNK-202610-081 R01 (89 itens atendido/parcial/pendente + 17 achados com correspondência à seção 8). Nome padronizado das planilhas, e-mail colado no Outlook novo pela área de transferência. Categorias 53 (R53.1–R53.9), 54 (R54.1–R54.3) e 55 (R55.1–R55.9); scripts `email-para-outlook.py` e `xlsx-diff-celulas.py --formulas`. Operador: "o trabalho ficou excelente, esse é o padrão". |
| 2026-11-28 a 30 | Obra U (Construtora C) — projeto da instalação provisória do canteiro (R00 ao cliente = R05 interna) | TR-300 novo + poste 75 existente, 6 torres em 2 etapas, 2 gruas, rede enterrada em 52 trechos, unifilares de todos os quadros, quadro de demanda por FD × FS, espera de gerador, carimbo Tecnnika. Categoria 60 (R60.1–R60.18), erros 94–99, task `projetar-provisoria` v1.1 (lista de material PROV-08 como padrão da entrega) e travas (trecho de todo equipamento, revisão R00, texto interno, cabos da lista = levantamento, PDF único montado pelo script). Entrega salva na pasta da obra. |

---

## Categoria 13: Método de Geração de PDF — usar a skill, não improvisar

### Erro cometido no Obra H R01 (2026-07-02)

Ao redesenhar o laudo R01 atendendo ao feedback do síndico, gerei o PDF via
`chromium-browser --headless --print-to-pdf` a partir de um HTML full-CSS que eu
mesmo reconstruí. O resultado era um PDF "bonito", mas **não seguia o padrão de
design real da Tecnnika**. O operador corrigiu: *"você não consegue gerar seguindo
estritamente o padrão? Eu já te enviei a skill que faz isso diversas vezes, já era
para ter aprendido"*. A skill `mvc-relatorio-tecnico` (pipeline ReportLab) já
produz esse laudo no padrão exato — inclusive tem um EXAMPLE dedicado ao Obra H.

### Regras autoimpostas

- **R13.1 — LAUDO/RELATÓRIO TÉCNICO EM PDF = SKILL `mvc-relatorio-tecnico`
  (NON-NEGOTIABLE).** Para qualquer laudo, estudo de viabilidade, parecer ou
  relatório técnico Tecnnika em PDF, usar o pipeline ReportLab da skill (design
  system oficial: NAVY #3E527A + SKY #5EA5D9, capa full-bleed, header/footer com
  régua SKY, calc-block, phase-timeline, metric-cards, boxes semânticos, bloco de
  assinaturas). NUNCA gerar via chromium/HTML→PDF improvisado — não replica o padrão.

- **R13.2 — RECONHECER FERRAMENTA JÁ ENTREGUE PELO OPERADOR.** Se o operador já
  forneceu uma skill/ferramenta para uma classe de tarefa, é a fonte da verdade.
  Instalar em `~/.claude/skills/`, ler SKILL.md + EXAMPLES + REFERENCE, e seguir o
  workflow obrigatório. Não reinventar o pipeline.

- **R13.3 — FLUXO A.2 (rebrand de HTML estilizado).** Quando já existe conteúdo em
  HTML próprio, o caminho é: extrair o conteúdo → remapear para as classes-contrato
  da skill (`section-header`, `info-box`, `calc-block`, `metric-cards`,
  `phase-timeline`, `<table>`) → adaptar a META (código TNK, capa, assinaturas) →
  rodar o gerador em duas passadas → validar com pdfplumber (0 tokens proibidos, 0
  `(cid:)`) + previews via pdf-vision. Só então entregar.

- **R13.4 — DEPENDÊNCIAS DA SKILL EM VENV.** O ambiente pode ser PEP 668 (externally
  managed). Criar venv dedicado (`~/.claude/skills/{skill}/.venv`) com reportlab,
  beautifulsoup4, pdfplumber, pillow. Os paths internos da skill (`/home/claude`,
  `/mnt/user-data`) precisam ser adaptados ao ambiente local (usar `RTP_WORK`).

- **R13.5 — TÍTULO ÓRFÃO É ERRO REINCIDENTE (operador reiterou várias vezes).**
  NUNCA renderizar um título (seção OU subtítulo) no fim da página com o corpo
  quebrando para a página seguinte. Reforço aplicado no gerador
  (`gerar-max-haus.py` / `relatorio-html-antiorfao-reforcado.py`):
  1. `keep-with-next` reserva `altura_titulo + max(estimate_height(proximo), 22mm)`
     — piso de 22mm garante que um título nunca abra a página sozinho.
  2. `estimate_height`: blocos atômicos (box/calc/cards/timeline/key-question)
     reservam altura CHEIA; blocos que quebram por linha (tabela/lista/parágrafo)
     reservam cabeçalho + as 2 primeiras linhas (título nunca fica só).
  3. look-ahead pula elementos vazios (procura o próximo com conteúdo real).
  Preferir sempre título+corpo juntos; se o corpo for grande e sobrar a página,
  tudo bem — o proibido é o título solto no rodapé + páginas com muito branco.

- **R13.6 — AUDITAR ÓRFÃOS AUTOMATICAMENTE ANTES DE ENTREGAR.** Rodar detector
  pdfplumber: para cada título de seção/subtítulo (regex `^\d+\.\s` / `^\d+\.\d+\s`),
  contar linhas de corpo abaixo dele na mesma página; se < 2, é órfão. Ignorar a
  página do índice. Complementar com inspeção visual (pdf-vision) dos casos-limite
  (títulos que aparecem na metade inferior da página). Só entregar com 0 órfãos.
  Extensão do keep-with-next: quando há um parágrafo curto entre o título e um bloco
  coeso (fluxograma/calc/cards/box), o keep-with-next ACUMULA as alturas até incluir
  o bloco coeso — título + parágrafo + diagrama ficam juntos, nunca separados.

- **R13.7 — FLUXOGRAMA = VETORIAL, NUNCA ASCII.** Arranjos de proteção, fluxos de
  processo e diagramas em série NÃO devem ser desenhados como árvore ASCII (`+-`,
  `|`) num calc-block — fica fraco e pobre. Usar o componente vetorial
  `protection-flow` (`helpers.render_protection_flow`): caixas empilhadas com faixa
  de acento (SKY nas pontas, NAVY no meio), título em negrito + descrição, ligadas
  por setas descendentes com ponta triangular. HTML: `<div class="protection-flow">
  <div class="flow-step" data-titulo="..." data-desc="...">`.

- **R13.8 — TEXTO DE CÉLULA ANCORADO PELO TOPO (bug de sobreposição em tabela).**
  No `render_table`, células multi-linha devem ser desenhadas ancorando o
  `Paragraph` pelo TOPO da linha (`y - 2mm - altura_real_do_paragrafo`), NUNCA pelo
  fundo (`y - rh + 2mm`) — senão o texto "sobe" e invade a linha/header acima
  (sobreposição). Preferir também células enxutas: quebrar textos longos em
  colunas (Grupo/Descrição/Situação) em vez de uma célula única gigante.

- **R13.9 — FATOR DE SIMULTANEIDADE = 1,0 É O DEFAULT NORMATIVO (ABNT NBR 17019), NÃO UMA ESCOLHA OPCIONAL.**
  Origem: Obra H R01 (2026-07-02). O condomínio não queria abrir margem além
  do teto de 21 pontos; o operador temia que citar FS < 1,0 (ex.: 0,7 "com gestão de
  carga") permitisse questionar o teto ("por que não colocaram mais pontos?").
  **A norma resolve isso a favor do teto:** a ABNT NBR 17019/2022 exige que a
  potência do circuito e do quadro que alimentam pontos de recarga seja dimensionada
  com **fator de demanda = 1** (todos os pontos considerados simultâneos), **a menos
  que haja controle de recarga (DLM) instalado e comprovado em projeto**. Logo:
    1. Em **laudo de viabilidade** (sem DLM ainda implantado), FS = 1,0 é o **único**
       critério correto — é conservador E normativo. Não é imposição política.
    2. **NÃO plantar** no corpo do laudo uma linha "0,7 / gestão de carga" como se
       fosse alternativa disponível — ela abre brecha para questionar o teto e só
       seria válida com DLM comprovado (fase de projeto executivo, não de viabilidade).
    3. **Disclaimer blindado:** afirmar explicitamente "não foi adotado nenhum FS
       inferior a 1,0" e citar a base (NBR 17019, fator de demanda = 1 salvo controle
       de recarga). Isso protege o laudo contra contestação técnica.
    4. **Distinguir "pontos físicos" de "teto simultâneo".** O DLM não "excede o teto"
       — ele permite instalar mais **tomadas físicas** que revezam a recarga, mantendo
       a potência **simultânea** sob o teto (~162 kW / 21 pontos). Textos sobre
       crescimento futuro (§8/§9) devem dizer "quando o número de tomadas físicas
       ultrapassar 21, o DLM mantém a operação simultânea sob o teto" — nunca
       "exceder o teto", que contradiz o próprio disclaimer.

- **R13.10 — STATUS "PENDENTE" DEVE RENDERIZAR EM AMARELO (WARN), NÃO NEUTRO.**
  A `cell_color` do motor pintava "Atende/Conforme" de verde e "Não atende" de vermelho,
  mas "Pendente" (e "A prover / A verificar / A avaliar") caía em `None` (cinza neutro),
  destoando visualmente numa tabela de situação. Corrigido: esses termos entram no grupo
  WARN (amarelo #CA8A04), que é a semântica correta — pendência = atenção, não erro nem OK.

- **R13.11 — NEUTRALIZAR ATRIBUIÇÃO DE RESPONSABILIDADE QUANDO O CLIENTE ASSIM DECIDE, SEM PERDER O LASTRO JURÍDICO.**
  Origem: Obra H R01 (2026-07-02). O condomínio não queria que o laudo repetisse
  "responsabilidade do condomínio" a cada instalação (temia virar obrigação de arcar sempre
  que um morador quisesse instalar). Solução aplicada — e o PADRÃO para casos análogos:
    1. **Títulos e status ficam DESCRITIVOS** — descrevem *o que* é necessário e *o que falta*
       ("Pré-requisitos da garagem", situação "Pendente"), não *quem* paga.
    2. **NÃO apagar a análise jurídica.** A seção que fundamenta a divisão (aqui §7.5:
       Lei 18.403 × IT-41, com a coluna "Responsável" e os parágrafos de lastro) é PRESERVADA —
       é onde a atribuição tem base legal e efetivamente ajuda o condomínio a decidir. As demais
       menções (sumário, conclusão) passam a REMETER a essa seção em vez de repetir a atribuição.
    3. **O ônus segue quem executa.** Deixar explícito no disclaimer que "o custo recai sobre
       quem executa a instalação que a torna necessária" — o direito de instalar (Lei) coexiste
       com a segurança coletiva como condição de regularidade (IT-41).
    4. **Coerência global:** ao neutralizar uma seção, varrer o documento (grep
       "responsabilidade do condomínio", "(condomínio)", "quem instala") e alinhar os ecos em
       sumário executivo (§1) e conclusão (§9) — senão o laudo fica dizendo uma coisa no título
       e outra no corpo.

---

## Categoria 14: Laudo de Continuidade de SPDA (miliohmímetro)

### Aprendizados do Laudo de Continuidade SPDA — Obra I Campus Obra I (2026-07-05)

Segundo laudo em PDF para o Obra I (o primeiro foi estanqueidade de gás, Categoria 9).
17 medições de continuidade elétrica do SPDA em 4 edificações (Salas de Aula, Quadra, Guarita,
Reservatório) com miliohmímetro digital HI-TECH HTM-02. Sem erro técnico — os aprendizados
foram de método de produção e de enquadramento normativo.

### Regras autoimpostas

- **R14.1 — RENDERERS DE FOTO AGORA NA SKILL OFICIAL (portados 2026-07-05).** A versão
  instalada de `mvc-relatorio-tecnico` NÃO trazia `render_photo` / `render_photo_grid` — só o
  `drawImage` de logo. Foram criados e depois **portados para a skill oficial** (helpers.py +
  ambos os geradores `relatorio-html.py` e `relatorio-html-antiorfao-reforcado.py`), com as
  classes `photo` (foto única: card CARD + borda SKY + legenda centralizada) e `photo-grid`
  (grade 2-col: displays/pontos lado a lado, altura alinhada por linha) registradas no
  dispatcher, em `_ATTR_ONLY`, no `COESO`/cap do keep-with-next e no `estimate_height`.
  Documentado em `REFERENCE/componentes.md`. Contrato: `<div class="photo" data-src data-caption
  [data-maxw]>` e `<div class="photo-grid" data-cols><div class="ph" data-src data-caption>`;
  `data-src` relativo a `_PHOTO_DIR` (env `RTP_PHOTOS`). Foi ESTENDER o motor oficial, não
  reinventá-lo (R13.2). Aproveitou-se para corrigir a portabilidade de path do gerador simples
  (`relatorio-html.py` ainda hardcodava `/home/claude` e `/mnt/user-data`; agora usa `RTP_WORK`
  e aceita o output como 2º argumento, como o anti-órfão já fazia — R13.4).

- **R14.2 — FOTO DE DISPLAY VEM COM EXIF GIRADO.** Fotos de smartphone do display do
  miliohmímetro frequentemente têm orientação EXIF a 90°. Ao pré-reduzir (R9.5), aplicar
  `ImageOps.exif_transpose` ANTES de salvar — senão o valor no display sai deitado no PDF.

- **R14.3 — CRITÉRIO ANCORADO QUANDO NORMA E PROJETO NÃO FIXAM VALOR.** A NBR 5419-3 exige
  continuidade elétrica mas NÃO crava limite numérico em mΩ; o projeto de SPDA também não. Não
  inventar um valor: PESQUISAR a boa prática consolidada (descida individual ≤ 1 Ω; conjunto
  ≤ 0,2 Ω; medição no BEP ≤ 0,2 Ω) e declarar explicitamente que o critério é boa-prática
  conservadora, não valor de projeto. Sempre mostrar a folga por cálculo de sanidade dentro do
  laudo (R2.1 + R10.3): pior ponto medido ÷ limite (ex.: 12,7 mΩ vs 1.000 mΩ = ~79× de folga).

- **R14.4 — UNIDADE mΩ vs Ω É PONTE DE ERRO.** O miliohmímetro lê em mΩ (10^-3 Ω); os critérios
  de boa prática vêm em Ω. Converter sempre com a regra explícita no laudo (1 Ω = 1.000 mΩ) num
  `calc-block`, e comparar na MESMA unidade. O símbolo `Ω` é WinAnsi e renderiza no Helvetica
  (não vira `(cid:)`) — mas `↔`, `≤` e setas NÃO: escrever "e"/"<=" no texto-fonte ou deixar o
  `sanitize_glyphs` tratar. Reservatório teve fotos soltas (sem subpasta "Medição NN") — abrir
  a pasta e identificar display/P1/P2 pelo conteúdo, não pela estrutura (reforça R12.1).

### Segunda rodada — reestruturação do registro fotográfico (feedback do operador, 2026-07-05)

O operador pediu, após ver a v1: (a) registro fotográfico POR MEDIÇÃO (sub-subseções), não em
bloco único por edificação; (b) incluir a foto do recorte de projeto que marca P1/P2 em planta.

- **R14.5 — REGISTRO FOTOGRÁFICO POR ITEM, NÃO EM BLOCO.** Em laudo com N pontos/medições,
  organizar o registro fotográfico por item: uma subseção (nível 4, `section-header-quaternary`)
  por medição ("10.1.1 Medição 01 — valor + local") seguida SÓ das fotos daquele item. Padrão
  validado: 1a linha `photo-grid` [projeto | display], 2a linha `photo-grid` [P1 | P2]. Fica
  rastreável (o leitor casa display↔ponto↔planta num só bloco) e muito mais legível que "todas
  as fotos da edificação juntas". Preferir esta forma sempre que houver >3 pontos por seção.

- **R14.6 — A FOTO DE PROJETO (RECORTE COM P1/P2) É ÂNCORA VISUAL — SEMPRE INCLUIR.** Entre as
  fotos de cada medição costuma haver um recorte do projeto com o rótulo "Medição NN" e os pontos
  P1/P2 marcados em planta. Essa imagem localiza fisicamente o trecho medido e liga a leitura ao
  desenho (reforça R10.1 no domínio visual). Não descartar como "foto de apoio": ela entra no
  registro, ao lado do display. Legendas de P1/P2 NEUTRAS ("Ponto P1 medido em campo") quando não
  há certeza de qual é aterramento vs descida — a foto de projeto faz a ligação, não a legenda.

- **R14.7 — NOMES DE ARQUIVO DE FONTE VARIAM; MAPEAR EXPLÍCITO.** As 16 fotos de projeto tinham
  3 padrões de nome (`Medição NN - Projeto.png`, `Medição - Projeto.png`, e um com erro de grafia
  `Medião 03 - Projeto.png`). Não confiar em glob/regex único: mapear cada arquivo por caminho de
  pasta num JOBS explícito (reforça R12.1). Antes de gerar, VALIDAR que todo `data-src` do HTML
  existe no diretório de fotos (loop de checagem) — pega arquivo faltando/renomeado cedo.

- **R14.8 — SKILL mvc-relatorio-tecnico ESTENDIDA (não reinventada).** Nesta sessão a skill
  ganhou, de forma permanente e portada para os arquivos OFICIAIS: (1) `render_photo` /
  `render_photo_grid` (helpers.py + dispatcher dos dois geradores), (2) `render_quaternary_header`
  (nível 4, ex.: 10.1.1), (3) keep-with-next que ATRAVESSA headers de nível mais profundo
  (`_DEPTH`) — um subtítulo nunca fica órfão no pé quando seguido de sub-subtítulo + foto,
  (4) correção de portabilidade de path do gerador simples (`RTP_WORK`, output como 2º argumento).
  Documentado em `REFERENCE/componentes.md` e `EXAMPLES/04-laudo-continuidade-spda-ifsp.md`.
  Validar SEMPRE por: regenerar via skill oficial (páginas idênticas) + pdfplumber (0 cid, 0
  glifos, 0 órfãos, ignorando a página do índice). Fotos: reduzir ≤900px display/≤1100px projeto,
  `ImageOps.exif_transpose` (R14.2), `data-src` relativo a `RTP_PHOTOS`.

---

## Categoria 11: Conceitos Elétricos Fundamentais — não confundir grandezas independentes

### Erro cometido no Obra T (2026-06-18)

Ao explicar por que o IDR geral do QD-TIPO 3 é tetrapolar e o dos TIPO 1/2 é tripolar,
afirmei que o tetrapolar era "por causa da carga maior" (20 kW vs 14 kW). **ERRADO.**
O operador corrigiu: a polaridade decorre do **número de condutores alimentados**, não
da carga. TIPO 1/2 = bifásico+neutro (3 condutores → tripolar); TIPO 3 = trifásico+neutro
(4 condutores → tetrapolar). A carga define a **amperagem** (63A), que é grandeza
**independente** da polaridade.

### Regras autoimpostas

- **R11.1 — POLARIDADE ≠ AMPERAGEM ≠ CARGA.** O nº de polos de um disjuntor/IDR é definido
  pelo nº de condutores que ele protege/secciona (1F+N=bipolar; 2F+N=tripolar;
  3F+N=tetrapolar; 3F sem neutro=tripolar). A amperagem nominal (A) é definida pela
  corrente/carga. São dimensões ortogonais — nunca derivar uma da outra. "Carga maior"
  explica amperagem maior, NUNCA "mais polos".

- **R11.2 — ANTES DE EXPLICAR UM PORQUÊ TÉCNICO, VALIDAR A CAUSA REAL.** Não inventar
  causa plausível-mas-errada para um fato observado (R4.3 confiança calibrada aplicada a
  conceito, não só a leitura). Se a prancha mostra tetrapolar no TIPO 3, a causa é o
  esquema de condutores (ver alimentação/neutro), não uma inferência por carga. Quando
  não souber a causa com certeza, dizer "tetrapolar conforme prancha" sem inventar o motivo.

- **R11.3 — CONCEITO BÁSICO ERRADO QUEBRA O RELATÓRIO INTEIRO.** Um erro de fundamento
  (polaridade, FD, capacidade de condutor, série de proteção) lido por um engenheiro
  destrói a credibilidade de todas as REs. Tratar conceito elétrico fundamental com o
  mesmo rigor de R2.1 (sanidade dimensional): se vai ao relatório, tem que estar certo.

## Categoria 9: Laudos Técnicos com Registro Fotográfico (Estanqueidade de Gás)

### Aprendizados do Laudo de Estanqueidade — Obra I Campus Obra I (2026-06-02)

Primeiro laudo de **estanqueidade de gás GLP** do conselho, gerado em PDF
profissional (skill `mvc-relatorio-tecnico`, fluxo A com fotos). Não houve erro
técnico — o ensaio já estava feito (rede a 6,0 kgf/cm² por 1h15, sem queda). Os
aprendizados foram de **método de produção do laudo** e de **enquadramento
normativo de pressão**.

### Regras autoimpostas

- **R9.1** **Extrair TODOS os metadados das fontes antes de escrever** — contrato,
  proposta técnica anexa, projeto (carimbo/notas) e carimbos das fotos. Neste caso,
  a proposta anexa ao contrato trazia escopo, normas (NBR 15526 + 13932), material
  (PEX/metálico), central (4× P-45) e RT. Nada foi inventado.

- **R9.2** **Sanidade dimensional dupla da pressão de ensaio** (aplica R2.1 ao gás):
  6,0 kgf/cm² = 588,4 kPa = 5,88 bar = 85,3 psi = 60.000 mmca. Validação cruzada:
  ~200× o mínimo de 300 mmca da NBR 15526 → ensaio severo, conservador, a favor da
  segurança. Conversão sempre em `calc-block` no laudo.

- **R9.3** **Data do ensaio = carimbo das fotos do ensaio**, não a data dos arquivos
  nem do WhatsApp. Emissão = data de geração do laudo. Confirmar com o cliente
  quando houver divergência de timestamps entre conjuntos de fotos.

- **R9.4** **Quando a pressão de ensaio aplicada divergir do mínimo normativo**, não
  "corrigir" para a norma: registrar o que foi feito e demonstrar a margem. O cliente
  decide o enquadramento. 6 kgf/cm² é ensaio de resistência severo — relatar como tal.

- **R9.5** **Fotos: pré-reduzir a ≤900px / JPG q80 antes de embutir no PDF.** Muitas
  fotos PNG grandes estouram a memória do ReportLab (replica R8 no domínio de
  geração de PDF). Cada foto com legenda objetiva; séries cronológicas em grade.

### Histórico do caso na skill

Detalhes técnicos da geração (renderers `photo`/`photo-grid`, bug do loop infinito,
gestão de memória de imagens) ficam registrados na própria skill
`mvc-relatorio-tecnico` (`REFERENCE/anti-padroes.md`, `REFERENCE/componentes.md` e
`EXAMPLES/03-laudo-estanqueidade-gas-ifsp-obrai.md`).

---

## Categoria 8: Erros de Gestão de Contexto na Análise de PDFs

### Erro cometido no Obra M (2026-05-06)

1. **Estouro de contexto ao analisar 49 PDFs visualmente.** A análise carregou
   23 pranchas elétricas via MCP pdf-vision diretamente no contexto principal.
   Cada imagem de prancha técnica consome milhares de tokens visuais. O contexto
   estourou após a 23a prancha sem completar a análise hidráulica (18 PDFs).
   O trabalho teve que ser interrompido e retomado em nova sessão.

### Regras autoimpostas

- **R8.1** **REGRA DO AGENTE ISOLADO PARA PDFs (NON-NEGOTIABLE):**
  NUNCA carregar PDFs de pranchas técnicas diretamente no contexto principal.
  Sempre usar **agentes isolados (subagents)** que:
  1. Rodam em contexto próprio (isolado do contexto principal)
  2. Carregam os PDFs via MCP pdf-vision internamente
  3. Analisam visualmente cada prancha
  4. Retornam APENAS texto compacto (<3000 palavras por agente)
  5. O contexto principal recebe só os findings consolidados — sem imagens

- **R8.2** **Dividir PDFs em grupos de no máximo 10-13 por agente.**
  Cada agente analisa um subconjunto de pranchas relacionadas tematicamente
  (ex: pavimentos tipo, quadros/diagramas, detalhes hidráulicos).
  Rodar agentes em paralelo para maximizar throughput.

- **R8.3** **Distribuição por disciplina e impacto nas REs:**
  Agrupar PDFs por relevância às reengenharias existentes. Cada agente
  recebe a lista de REs que deve cross-validar contra seus PDFs.
  Isso evita que o agente analise sem foco e desperdice contexto.

- **R8.4** **Formato de retorno padronizado:**
  Cada agente DEVE retornar no formato:
  ```
  ### PDF Analysis Summary — [Grupo]
  #### [PDF filename]: [descrição breve]
  - Revisão: RXX
  - Findings: [relevantes para as REs]
  - Impact on REs: [quais e como]

  ### Cross-Validation Conclusions
  | RE | Status | Evidência |
  |----|--------|-----------|
  | RE-NNN | PROCEDE/INCORPORADA/NAO_PROCEDE | razão breve |

  ### Novas Oportunidades
  - [oportunidades não cobertas pelas REs existentes]
  ```

- **R8.5** **Consolidação no contexto principal:**
  Após todos os agentes retornarem, o council-chief consolida os findings
  em um único relatório de cross-validation. Conflitos entre agentes
  (RE avaliada diferentemente por dois agentes) devem ser resolvidos
  consultando a prancha específica via um agente dedicado.

---

## Categoria 10: Fragilidade de Reengenharias — Estado Presumido e Inflação de Valor

### Origem — Obra M, validação de campo (2026-06-10)

As 47 REs originais foram escritas com as **pranchas na mesa**, antes da validação
física do projeto. Quando o operador foi a campo e validou item-a-item olhando o
projeto real, o resultado foi um colapso de método:

| Métrica | v2 (pranchas na mesa) | v3.1 (validação de campo) |
|---------|-----------------------|----------------------------|
| Reengenharias | 47 + 5 NRE | **17** procedem + 2 condicionais |
| Montante | R$ 653k – R$ 1.088M | **teto R$ 120k** |
| Descartadas | — | 33 |

**~82% do montante era especulativo e foi expurgado.** Não foi um erro pontual —
foi um **erro sistêmico** que se repetiu em ~33 REs. A cross-validation já havia
sinalizado: das 47, **20 estavam INCORPORADAS** (projetista já resolvera) e
**6-7 NÃO VERIFICÁVEIS** (afirmadas sem dado). Mais da metade não tinha chão.

### Os 4 erros de causa-raiz (confirmados pelo operador)

1. **Estado-atual PRESUMIDO, não citado.** As REs frágeis descreviam o projeto por
   **adjetivo** ("sobredimensionado", "excessivo", "conservador", "sem critério")
   em vez de **citar literalmente a prancha**. Sinal cirúrgico: das 13 REs
   hidráulicas, **só uma (RE-032) citava a prancha literalmente** (nomeava
   SH01-SH05). As outras 12 abriam com *"o projeto especifica X de forma genérica"*
   — onde X era uma caricatura de má-prática de mercado, não o que estava desenhado.

2. **Projetista JÁ TINHA RESOLVIDO ("INCORPORADA").** 20 das 47 REs (43%) propunham
   algo que a NBR já obriga e que o projetista competente já fazia: 1 ralo/box
   (RE-033), caixa acoplada (RE-034), hidrômetro setorizado (RE-038), registro por
   ambiente (RE-027). A "economia" era a diferença entre uma **má-prática imaginária**
   e o projeto real — ou seja, **zero**.

3. **Valor INFLADO/ESPECULATIVO.** Os dois maiores números — RE-020 (R$ 130k,
   telecom) e RE-025 (R$ 95k, alumínio) — vinham de `estimativa redonda × 221
   unidades` ou `metragem redonda × preço médio`, sem levantamento e sem cálculo de
   sanidade. A "fábrica de fragilidade" foram as teses *SE-condicional* (RE-005,
   007, 009): reivindicavam economia que dependia de um cálculo que **a própria RE
   não fez**. RE-052 é o caso-escola: a RE-021 alegava sobredimensionamento
   *"sistemático"* (~800m, R$ 15-25k); o campo achou **2 circuitos pontuais**
   (R$ 100-400). Extrapolar 1 caso para "sistemático" foi o motor do colapso.

4. **VOLUME pelo volume.** O conselho tratou quantidade de REs como métrica de
   valor. Gerou 47 + 5 NREs de um *catálogo genérico* de oportunidades MEP, aplicado
   ao projeto sem leitura confirmatória. O operador teve que fazer a filtragem que
   era do conselho. Pior: **3 das 5 NREs duplicavam REs existentes** (A1×RE-008,
   A2×RE-020/047, A4×RE-011) e 2 não tinham capex (A3 = payback, A5 = R$ 0). A
   deduplicação aparecia escrita *dentro* de cada NRE — sabíamos da colisão e
   formalizamos mesmo assim.

### O gabarito — o que as substitutas (RE-048 a RE-051) fizeram CERTO

São o modelo porque nasceram da lógica correta — **campo primeiro, valor depois,
incerteza nomeada**:

- Trocaram a variável atacada de **alto risco** (capacidade, nível SPDA, quantidade)
  para **baixo risco** (trajeto/geometria, material, coordenação) — sem reaprovação
  de concessionária nem laudo de segurança.
- **Cálculo de sanidade embutido** (RE-050: `1.500W/220 = 6,8A < 10A ✓;
  1,5mm² = 17,5A > 10A ✓`).
- Norma **específica com tabela** (NBR 5419-3 Tab.7), não norma genérica.
- **Incerteza como gate explícito**, não otimismo escondido: *"PROCEDE-A-ESTUDAR:
  falta Ib"*, *"faixa preliminar, depende da metragem real"*.

### Regras autoimpostas

- **R10.1 — ÂNCORA LITERAL OBRIGATÓRIA (NON-NEGOTIABLE).** Nenhuma RE descreve o
  estado-atual por adjetivo. Toda RE abre o "Estado Atual" com **citação literal
  entre aspas** do que está na prancha/memorial + a referência da folha (ex:
  *"PE-028: Barramento NE In=315A, P.D.=100,41 kVA"*). Se não há citação literal,
  não há RE — há hipótese. Hipótese vira pergunta ao cliente, não item com valor.

- **R10.2 — A PERGUNTA DO PROJETISTA COMPETENTE.** Antes de afirmar que algo é
  folga/excesso/erro, responder por escrito: *"por que um projetista competente
  faria isso?"*. Se a resposta plausível for "porque a NBR obriga" ou "porque a
  concessionária/operadora exige" ou "é diferencial de venda contratado", a RE
  provavelmente já está INCORPORADA — **não vai ao montante**. Atacar "atender o
  mínimo da norma" raramente é VE; é assumir incompetência do projetista.

- **R10.3 — SEM CÁLCULO DENTRO DA RE, SEM VALOR.** Proibido reivindicar economia
  que dependa de um cálculo que a RE não fez (tese SE-condicional vazia). O cálculo
  de sanidade dimensional (R2.1) e a quantidade levantada (não estimada) ficam
  **dentro** da RE. Faixa de valor com amplitude ≥ 2x é tratada como **chute** e a
  RE volta para levantamento antes de entrar no montante.

- **R10.4 — PROIBIDO EXTRAPOLAR 1 CASO PARA "SISTEMÁTICO".** Achar 1-2 ocorrências
  não autoriza dizer "todos os circuitos/trechos/aptos". Para reivindicar ganho em
  escala, **contar** (folha a folha ou amostra declarada). Sem contagem, o ganho é
  do(s) caso(s) observado(s), não da extrapolação. (RE-021 → RE-052.)

- **R10.5 — GATE DE ADMISSÃO DE RE AO MONTANTE.** Uma RE só entra no montante
  consolidado se passar nos 4 portões. Caso contrário fica como **lead/condicional
  fora do total**:
  1. **Evidência:** estado-atual com citação literal de prancha/memorial (R10.1)
  2. **Cálculo:** valor com fórmula de sanidade + quantidade levantada (R10.3)
  3. **Separação:** material e MO separados (R5.2); capex ≠ opex/payback
  4. **Independência:** nenhum "Ponto de Atenção" contém dependência de aprovação
     de terceiro (concessionária/bombeiros/operadora) ou verificação pendente

- **R10.6 — PRÉ-FILTRO DE NOVA OPORTUNIDADE (NRE).** Antes de promover um lead a
  NRE formal, rodar 3 perguntas na ENTRADA (não como nota de rodapé):
  1. **Dedup:** já está coberto por uma RE existente? Se sim → vira nota na RE, não
     NRE nova.
  2. **Categoria:** reduz capex de obra (material/MO)? Se não (payback, documentação,
     qualidade) → outra trilha, fora do montante.
  3. **Evidência:** estado confirmado em prancha, ou "aparenta/pode estar"? Se não
     confirmado → permanece lead/hipótese de auditoria, sem valor.

- **R10.7 — POUCAS RES SÓLIDAS > MUITAS RES FRÁGEIS.** Quantidade de REs NÃO é
  métrica de valor. 17 itens verificados valem mais que 47 especulativos — o
  operador prefere R$ 120k reais a "esperar R$ 1M" e filtrar 33 itens sozinho.
  Métrica de qualidade do conselho = **% de REs que sobrevivem à validação de
  campo**, não contagem bruta. (Reforça R4.5: não inflar.)

- **R10.8 — PREFERIR A VARIÁVEL DE BAIXO RISCO.** Quando houver mais de um modo de
  capturar a função, atacar **trajeto/geometria/material/coordenação** (baixo risco,
  sem reaprovação) antes de **capacidade/nível de proteção/quantidade vendida**
  (alto risco, exige recálculo, laudo ou reaprovação de concessionária). O gabarito
  RE-048/049/050/051 nasceu dessa inversão.

### Preditor de fragilidade (heurística rápida)

> **Fragilidade = (estado-atual por adjetivo) × (sem cálculo dentro da RE) ×
> (faixa de valor ≥ 2x).** Se os três sinais acendem, a RE quase certamente cai na
> validação de campo. Reescrever ANTES de somar ao montante.

---

## Categoria 19: Rateio de Infraestrutura Comum entre Beneficiários

### Origem — Obra N, Fase 2 (2026-08-31)

O síndico definiu que o condomínio não arcaria com nada dos pontos de recarga: *"o morador
que optou ou irá optar por carros plug in deverão arcar com 100% do investimento... ele é o
fato gerador"*. Definição legítima e do cliente. Mas o operador levantou a pergunta certa
antes de executar: **"a parte de incêndio, o que daria para individualizar, é basicamente o
detector. Todo o resto vale para o pavimento inteiro e basta fazer uma vez. Como separa esse
custo por morador?"**

Foi o que destravou a solução correta. Aplicar a definição ao pé da letra produziria um
resultado que o próprio síndico não pretendia.

### O que a análise revelou

Ao classificar o SDAI item a item, o sistema se parte em duas naturezas:

| Natureza | Comportamento | No caso |
|---|---|---|
| **Divisível** | escala com o nº de pontos (qtd = nº de carros) | detector, módulo de contato seco, relé PGM, sinalização |
| **Indivisível** | executado uma vez, serve o pavimento | central, botoeira, módulo de supervisão, cabo blindado, infraestrutura, **extintores** |

Sem regra de rateio, o **1º morador paga a infraestrutura inteira** e cada seguinte paga só o
próprio incremento — no caso, R$ 15.512 contra R$ 7.757 (2,0x) pelo mesmo direito de recarregar.
Além da iniquidade, cria incentivo perverso: **ninguém quer ser o primeiro**, e o condomínio
pode ficar sem nenhum ponto regularizado.

### Regras autoimpostas

- **R19.1 — ANTES DE APLICAR "QUEM USA PAGA", CLASSIFICAR CADA ITEM EM DIVISÍVEL x INDIVISÍVEL.**
  A pergunta operacional é: *"se entrar mais um beneficiário, este item se repete?"* Se sim,
  é individual. Se não, é infraestrutura comum e exige regra de rateio. Fazer isso item a item,
  nunca por bloco inteiro — no Obra N o bloco de incêndio tinha as duas naturezas dentro.

- **R19.2 — QTD NA PLANILHA NÃO DEFINE A NATUREZA DO ITEM (correção do operador).**
  O extintor aparecia com qtd = 2 (um por ponto) e por isso foi classificado como divisível.
  **Errado:** extintor é equipamento de combate da área comum, atende o pavimento, não segue o
  carro. A natureza vem da **função física do item**, não da quantidade orçada. Essa única
  correção deslocou R$ 4.902 e inverteu a proporção do SDAI (de 41,8% para 68,4% comum).
  Sempre validar a classificação com o operador antes de construir o rateio sobre ela.

- **R19.3 — EXPOR A DISTORÇÃO ENTRE PRIMEIRO E ÚLTIMO ADERENTE, COM NÚMERO.**
  Não basta dizer "pode ficar desigual". Calcular e mostrar: *1º paga X, 2º paga Y, razão Z*.
  E nomear a consequência prática (trava de adesão), que costuma ser mais persuasiva que o
  argumento de equidade.

- **R19.4 — OFERECER MODELOS DE RATEIO, NÃO ESCOLHER POR ELE (reforça R15.5/R16.4).**
  Apresentar as alternativas compatíveis com a definição do cliente — aplicação literal,
  ressarcimento proporcional de quem entra depois, cota fixa de adesão — com o efeito de cada
  uma. A escolha é de assembleia. O conselho dimensiona; o cliente decide.

- **R19.5 — RATEIO TEM PRESSUPOSTOS QUE PRECISAM ESTAR NO DOCUMENTO.** Todo rateio vale sob
  condições que, se mudarem, invalidam a conta. No Obra N foram duas, ambas exigidas
  pelo operador: (a) **mesmo pavimento** — ponto em pavimento diverso exige central e
  infraestrutura próprias; (b) **contratação conjunta** — o escopo comum não encolhe com menos
  aderentes, então contratar menos eleva a cota de cada um. Escrever ambas como cláusula, e
  **mostrar a sensibilidade em tabela** (4 / 3 / 2 aderentes) em vez de só afirmar.

- **R19.6 — DIVISOR DO RATEIO É CÉLULA VIVA, NUNCA CONSTANTE.** O nº de aderentes muda entre
  rodadas de negociação. Na planilha, deixar o divisor em célula referenciada por todas as
  fórmulas (e quantidades derivadas dele, ex.: `pontos_novos = N − existentes`), de modo que
  trocar o número recalcule o plano inteiro. Evita rodada de retrabalho a cada mudança.

---

## Categoria 20: Documento Agnóstico — separar mérito de custo de mérito de responsabilidade

### Origem — Obra N, TNK-202608-061 R02 (2026-08-31)

Decisão do operador enquanto a divisão de custos ainda estava em aberto com o condomínio:
*"deixar ela agnóstica, ou seja, neutra, universal. A gente vai entrar só no mérito de custo,
não de responsabilidade."* A proposta trazia colunas Morador/Condomínio em todas as tabelas e
uma seção inteira de "Divisão de Responsabilidades" — conteúdo que prejulgava uma discussão que
era do cliente.

### Regras autoimpostas

- **R20.1 — QUANDO A DIVISÃO DE CUSTO ESTÁ EM DISPUTA, O DOCUMENTO TÉCNICO NÃO A ANTECIPA.**
  Proposta que atribui responsabilidade antes da decisão do cliente entrega munição para um
  lado da mesa. O escopo e o preço são técnicos; o rateio é político. Quando o segundo ainda
  não foi decidido, publicar só o primeiro — valores totais, sem colunas de atribuição.

- **R20.2 — DISTINGUIR "QUEM FATURA" DE "QUEM PAGA" AO NEUTRALIZAR.** Ao remover a divisão de
  responsabilidade, a **estrutura de faturamento** (qual empresa emite cada nota, o que é
  faturamento direto de fornecedor) **permanece** — é informação operacional de que o contratante
  precisa, não atribuição de ônus. O que sai são as colunas de rateio; o que fica é a natureza
  do faturamento, com o destinatário genérico ("ao contratante", não "ao condomínio").

- **R20.3 — NEUTRALIZAR É VARRER O DOCUMENTO INTEIRO, NÃO SÓ AS TABELAS.** As menções sobrevivem
  em lugares laterais: frases de escopo ("infraestrutura já executada pelo morador"), justificativa
  de item opcional ("pode ser adquirida pelo morador"), condições comerciais ("faturados ao
  condomínio"), rodapé de taxa ("rateada entre os dois âmbitos"). Fazer grep dos termos e revisar
  cada ocorrência. Validar por contagem: **zero ocorrências** dos termos no PDF final.

- **R20.4 — REMOÇÃO DE SEÇÃO EXIGE VARRER REFERÊNCIA CRUZADA E RENUMERAÇÃO.** Ao retirar uma
  seção, todas as seguintes se deslocam e os "conforme a seção N" do corpo passam a apontar para
  o lugar errado. No R02 sobrou um "apresentado como item opcional na seção 6" quando os opcionais
  já eram a seção 5 — pego na conferência. Auditar `seção \d` após qualquer renumeração.

- **R20.5 — PRESERVAR O QUE É ESCOPO, MESMO QUE PAREÇA RESPONSABILIDADE.** O info-box de
  "pré-requisito do pavimento" (cada novo ponto demanda apenas detector + sinalização + configuração)
  descreve **o que a obra exige**, não quem paga. Manter. Distinguir os dois na leitura item a item,
  em vez de remover tudo que menciona pluralidade de partes.

- **R20.6 — TRAVA QUE PERDEU A FONTE SE REMOVE COM REGISTRO, NÃO SE CONTORNA.** Ao gerar o R02 a
  trava de rateio disparou porque o operador **já havia zerado as colunas L/M na planilha** — a
  fonte deixou de existir por decisão, não por erro. Investigar antes de mexer (o disparo era
  informação, não obstáculo), remover só as travas cuja fonte foi deliberadamente esvaziada, manter
  todas as de integridade de totais, e **comentar no código o porquê**.


- **R20.7 — O CLIENTE NÃO PRECISA SABER QUEM SÃO OS FORNECEDORES.** Abrir os materiais por
  fornecedor (Wi-Fire, FF Guarulhos, MegaAmper…) expõe a cadeia de suprimentos sem entregar
  informação útil para a decisão dele — e convida à cotação paralela item a item. Na proposta,
  "Fornecedores" é **uma natureza de faturamento**, com valor agregado; o nome de cada um fica na
  planilha interna. Decisão do operador (2026-08-31).

- **R20.8 — RAZÃO SOCIAL E CNPJ SAEM DO CARTÃO OFICIAL, NUNCA DE MEMÓRIA.** Ao nomear as empresas
  emissoras na estrutura de faturamento, usar a **razão social completa + CNPJ** lidos do
  comprovante de inscrição (`Dados Cadastrais/CNPJ*.pdf`). Nome fantasia não identifica quem emite
  a nota. Conferir também que o documento está com situação ATIVA. No Obra N: *Empresa P
  Inteligência Aplicada Ltda* (00.000.000/0001-00) e *Tecnnika — Tecnologia em Sistemas Prediais
  Ltda* (00.000.000/0001-00).

- **R20.9 — PREMISSA TÉCNICA VAI NAS CONDIÇÕES, NÃO NA DESCRIÇÃO DO ESCOPO.** A metragem do
  percurso ("21 a 40 metros") descrevia o **cenário adotado no orçamento**, não o que o serviço
  entrega — na composição do bloco ela parecia limitar o escopo. Movida para "Quantitativos", em
  Condições de Execução, onde é lida como premissa sujeita a confirmação em campo. Regra geral:
  a descrição do bloco diz *o que se entrega*; a premissa que sustenta o preço fica nas condições.

---

## Categoria 21: Planilha Construída pelo Conselho (não apenas preenchida)

### Origem — Obra N, composição de custos (2026-08-31)

Diferente da Categoria 17 (LEAF), onde o conselho **preencheu** a planilha do operador, aqui o
operador autorizou **construir uma nova**: *"se quiser, eu posso atualizar a planilha, mas se você
entendeu, você já pode estruturar aqui como você faria"*. A planilha nasceu da mesclagem de duas
existentes (adequação + por ponto), com blocos, rateio e plano de custo por perfil de morador.

### Regras autoimpostas

- **R21.1 — CONSTRUIR A PARTIR DO ARQUIVO DO OPERADOR, NUNCA DA FOLHA EM BRANCO.** Copiar a planilha
  existente e reescrever apenas o corpo preserva cabeçalho, larguras, estilos, formatos e a
  identidade visual que já foi aprovada. Vale a Categoria 17 inteira (R17.8 mapear colunas antes,
  R17.9 não alterar larguras, R17.10 desfazer merges do corpo) mesmo quando o conteúdo é novo.

- **R21.2 — VALIDAR SUBTOTAL POR RANGE, NÃO SÓ POR VALOR.** O subtotal do bloco D saiu
  `=SUM(J63:J63)` e não somava a ART — erro de range que **não aparece** na conferência de valores
  porque o número exibido é internamente coerente. Custou R$ 350 no total geral, pego só na leitura
  da planilha devolvida. Após montar, **auditar cada fórmula de subtotal contra o range esperado do
  bloco** (`primeira_linha:última_linha`), item por item.

- **R21.3 — SANIDADE TRIPLA EM COMPOSIÇÃO COM RATEIO (estende R2.1/R15.4).** Um plano de custo com
  parcela comum deve fechar por três caminhos independentes: (a) soma dos totais por morador;
  (b) base × (1 + TA); (c) soma do faturamento por fornecedor × (1 + TA). Convergiram em
  R$ 52.366,86 — se um divergir, o rateio ou a atribuição de natureza está errado.

- **R21.4 — openpyxl PERDE O CACHE DE FÓRMULAS AO REGRAVAR.** Depois de qualquer escrita, ler com
  `data_only=True` devolve `None` para toda célula calculada. Consequências: (a) **recalcular sempre
  a partir dos literais** (qtd × preço unitário), nunca do cache; (b) **avisar o operador** que a
  planilha precisa ser aberta e salva no Excel uma vez para os valores reaparecerem.

- **R21.5 — ARQUIVO ABERTO NO EXCEL BLOQUEIA A GRAVAÇÃO (WSL).** `openpyxl.save()` sobre arquivo
  aberto no Windows dá `PermissionError` mesmo com `touch` funcionando (o `save` reescreve o zip
  inteiro). Contorno: gravar em arquivo temporário e copiar por cima. Não pedir para o operador
  fechar antes de tentar — tentar, e só recorrer a ele se a cópia também falhar.

- **R21.6 — TRAVA NOVA PARA CADA DECOMPOSIÇÃO NOVA.** Ao abrir o faturamento por perfil de morador,
  acrescentar assert de que `n_existentes × perfil_existente + n_novos × perfil_novo == total de
  cada natureza`. Decomposição sem trava é lugar onde erro de atribuição passa silencioso.


- **R21.7 — `copy_worksheet` NÃO COPIA IMAGENS, E `_data()` FECHA O BUFFER DA ORIGINAL.** Origem: Obra U R02
  (2026-10-08). Para duplicar uma aba com logos: ler `raw = img._data()`, reatribuir `img.ref = BytesIO(raw)` à
  original e criar a nova com outro `BytesIO(raw)` + `deepcopy(anchor)`. Sem reabrir, o `save()` quebra com
  "I/O operation on closed file". Conferir no zip que existem `drawing1` e `drawing2`.

- **R21.8 — PLANILHA GERADA TEM DE ABRIR NO EXCEL SEM REPARO: TESTAR ANTES DE ENTREGAR.** Origem: Obra A Construtora C
  (24/10/2026). O `scripts/planilha-base-preencher.py` gravava `<mergeCells count="0">` (vazio é inválido no esquema,
  e ainda saía fora de posição antes do `autoFilter`) e o painel lateral da consolidada repetia células na mesma linha.
  O Excel com tela abre "reparando" (a reparação apagou larguras, logo e página da aba de considerações); por
  automação, recusa ("Não é possível obter a propriedade Open"). Saíram assim PPCI R00/R01, HS R01 e AF R03/R04; o
  verificador de somas não pega isso. Corrigido no gerador (`gravar_mesclas`, `juntar_celulas`, área de impressão até a
  última linha, quebra de linha no texto longo das considerações). Regra: antes de entregar, abrir uma CÓPIA no Excel
  por COM numa instância própria (com nenhum arquivo do projeto aberto) e exportar a aba de considerações em PDF.
  Também: a base da Água Fria trazia comentários de FONTE DE PREÇO de outro projeto na consolidada, e eles iam para o
  cliente apontando para outros itens — o gerador agora descarta os comentários da base nas abas que reescreve.
  Conferir na entrega: zero partes `comments` no zip e nenhum termo interno nas células.


## Categoria 38: Relatório final a partir da validação — contagem, leitura de cotas e higiene das figuras

Origem: Obra V Construtora C (27/10/2026), TNK-202610-082/083. O operador validou o artefato e apontou erros de contagem e de
leitura; a conferência confirmou todos.

- **R38.1 — CONTAGEM POR RETÂNGULO DE COORDENADAS ERRA A ÁREA COMUM.** Separar "apartamento × circulação" por caixas de
  coordenadas jogou 2 tomadas do hall para dentro dos aptos 01/02 (9 contadas, 11 reais). Contar a área comum pelo
  contorno das paredes (ou conferir ponto a ponto na imagem) e cruzar com a nota/lista da outra disciplina.
- **R38.2 — RÓTULO DE DETALHE NÃO É EQUIPAMENTO.** A busca por "3 LUX" contou o rótulo do desenho de detalhe da luminária
  (fora da planta) como um bloco a mais; e o PDF tinha o texto "5 LUX" gravado duas vezes no mesmo ponto. Restringir a
  contagem à moldura da planta e deduplicar por posição; conferir contra a lista de materiais.
- **R38.3 — SÍMBOLO SEM BLOCO NÃO APARECE EM CONTAGEM DE BLOCOS.** O sensor de presença de teto era desenho solto (arcos
  e linha) na camada de anotação: a busca por blocos não achou nada e o item virou "não há sensor". Antes de afirmar
  ausência, procurar geometria repetida junto aos pontos e perguntar ao operador.
- **R38.4 — CF/P DE CAIXA TEM REFERÊNCIA PRÓPRIA.** Ler "CT = 0,00 CF = −0,60" de cada caixa como se fosse a mesma
  referência inverteu o sentido do fluxo (AL-SAN-02 caiu). O sentido vem das setas e das cotas do TUBO, conferidas pela
  declividade (comprimento × i).
- **R38.5 — NUMERAÇÃO DE PAVIMENTO.** Nos unifilares, 901–904 são a cobertura, não um 9º pavimento. Escrever "7º e 8º
  pavimentos e cobertura"; nunca numerar o térreo nem a cobertura como pavimento.
- **R38.6 — SOBREPOSIÇÃO MEDIDA ANTES DE AFIRMAR ROTA OU CHOQUE.** A "rota direta de 26 m" (RE-ETE-02) chegava acima do
  terreno; o coletor "dentro da projeção" (AL-GER-02) estava 0,29 m fora (prancha da torre mal alinhada); o "QGP" ao lado
  do tubo era o disjuntor de média tensão. Toda afirmação de rota/distância/choque precisa da sobreposição alinhada,
  com cota escrita conferida (±0,02 m) e perfil quando houver desnível.
- **R38.7 — FIGURAS E ARQUIVOS SEM CÓDIGO DE ITEM.** Os relatórios renumeram os itens para o cliente; título desenhado na
  figura ("RE-GER-02 · ANTES") e nome de arquivo com código quebram (o remapeamento de códigos troca o texto dentro de
  `data-src`). Figuras com título descritivo; nomes de arquivo neutros.
- **R38.8 — NOMES DE OUTRAS OBRAS NOS RECORTES.** Carimbos e memoriais copiados de outros projetos ("Serraria Augusto",
  "Lumina") aparecem como evidência do próprio Obra V: no texto, "[outro empreendimento]"; nas imagens, tarja. Varrer o
  PDF final por nomes de obras E olhar os recortes de carimbo/memorial um a um (o texto da imagem não é pesquisável).
- **R38.9 — PDF DO MOTOR COM MUITAS FOTOS FICA PESADO.** O ReportLab embute JPEG em ASCII85 (+25 %): `enxugar_pdf.py`
  regrava as imagens sem essa camada; com cópias em 1.700 px/q80 o volume de 147 páginas caiu de 16 para cerca de 11 MB.

**2ª rodada (operador, 27/10/2026, sobre o Vol. 1 já emitido):**

- **R38.10 — LER O TRECHO INTEIRO ANTES DE CITAR.** Citei o item 7.1 do memorial (“partirão os circuitos alimentadores
  dos quadros de medições dos blocos...”) como prova de um quadro por bloco; a frase seguinte diz que cada bloco tem 3
  quadros (12 alimentadores implícitos). Só as págs. 9 e 10 (“disjuntor geral de cada bloco”) sustentam a ideia, e como
  INDICAÇÃO, não afirmação. Regra: ler o parágrafo completo e o seguinte; se o trecho contradiz a tese, não citar.
- **R38.11 — EQUIPAMENTO PROPOSTO TEM DE EXISTIR NO MERCADO E NA NORMA DA CONCESSIONÁRIA.** Propus QMC único de 72
  posições: não existe. Existe 36 no mercado, mas a CELESC (E-321.0037) publica até 33. Antes de propor topologia,
  pesquisar dimensão, modelo e homologação (fabricante + especificação da concessionária) e colocar o aceite no
  “Para avançar”.
- **R38.12 — PROIBIDO “SEM PREÇO NA BASE”.** O operador: “se você quisesse, era só pesquisar”. Faltou preço → SINAPI SC do
  mês (insumo ou composição) → fabricante/distribuidor com link e data; estimado só com regra escrita. `valor=None` só
  quando o saldo é ≈ 0 ou depende de definição de projeto, e o texto diz isso. O gerador trava a frase.
- **R38.13 — PREMISSA CONFIRMADA NÃO VOLTA COMO PERGUNTA.** “Confirmar se a área útil é < 70 m²” saiu no Vol. 1 depois de o
  operador já ter confirmado. Registrar premissas confirmadas no meta do projeto e varrer os “Para avançar” contra elas.
- **R38.14 — NADA DE BASTIDOR NO TEXTO AO CLIENTE.** Saíram: a explicação da “segunda medição por imagem a 1:50” e a
  premissa “a lista do bloco TORRE corresponde a uma torre”. Método de medição e premissa de lista ficam na memória
  interna. Vocabulário de mercado: “Core & Shell”, não “casco”.
- **R38.15 — AFIRMAÇÃO SOBRE O PROJETO VEM COM O LOCAL EXATO.** O operador duvidou do eletroduto dentro da eletrocalha no
  pilotis; a anotação “PARA PASSAGEM DE 69 ELETRODUTOS” está sobre o trecho horizontal da PR-003 e o unifilar pede
  eletroduto por unidade. A situação no projeto deve dizer ONDE a anotação está (trecho, vista), não só citar o texto.
- **R38.16 — ANTECIPAR A PERGUNTA DE OPERAÇÃO.** Fusão de dutos de exaustão (prumada única por par): o operador perguntou
  o que acontece com uso simultâneo. Toda RE que compartilha sistema entre unidades explica simultaneidade, retorno e
  proteção (damper por ramal, duto em pressão negativa, critério de simultaneidade do próprio projeto).
- **R38.17 — LAYOUT: FIGURA ALTA E TÍTULO ANTES DE TABELA LONGA.** Dois croquis altos em sequência deixaram duas páginas
  quase vazias → compor antes|depois lado a lado em uma figura. Título de nível 4 antes de tabela longa ficou órfão no
  pé da página → rótulo no cabeçalho da própria tabela (“Material que sai”).
- **R38.18 — NÃO PROPOR SUPRESSÃO DE SISTEMA QUE DEPENDE DE INFRAESTRUTURA PÚBLICA SEM A VIABILIDADE.** A RE-ETE-01
  (suprimir a ETE se houvesse coletor público) entrou no relatório e saiu na revisão: não há rede coletora na via. O
  próprio cartão já registrava o indício (“a ETE tem projeto legal aprovado pela Prefeitura, o que sugere que a
  viabilidade não indicou rede coletora”). Quando a evidência do projeto contradiz a premissa, o item não entra; vira,
  no máximo, pergunta à incorporadora.

## Categoria 39: Levantamento de quantitativos em planilha padrão Construtora I a partir de DWG (gás · Obra F Jardins)

- **R39.1 — ESCALA DO CARIMBO NÃO É PROVA.** IMP indicava 1:200 e estava em 1:250; TER indicava 1:50 e estava em 1:55.
  Antes de medir, provar a escala por pelo menos 3 cotas escritas na própria folha (e pelo isométrico). Registrar a
  divergência nas considerações e nas pendências ao projetista.
- **R39.2 — DUAS FRENTES + CONFERENTE ÀS CEGAS + DIVISA ESCRITA.** Implantação e torre em frentes separadas, com a
  fronteira física combinada por escrito (aqui: a IMP vai até os conectores de saída do abrigo; a torre começa na descida
  enterrada). O conferente às cegas achou a transição que faltava; as outras divergências foram resolvidas por prova
  de coordenada, não por média.
- **R39.3 — COLUNA = FOLHA × ESCOPO × MULTIPLICADOR.** Itens por pavimento (ramais) entram por pavimento em duas colunas
  (térreo ×2, tipo ×8), não como total. Trava no gerador: Σ(coluna × mult.) de cada linha = Σ(qtd × mult.) dos itens.
- **R39.4 — MAPEAMENTO AMARRADO À PLANILHA.** Duas colunas no fim do levantamento: figuras (I-xx implantação, T-xx torre)
  e os códigos marcados nelas. Os códigos estão desenhados no PNG (grep não acha): conferir abrindo a imagem.
- **R39.5 — FIGURAS DE MAPEAMENTO SÃO ENTREGÁVEL.** Rótulos com posicionamento sem colisão, caixa branca e linha de chamada;
  título e legenda em faixa própria acima do desenho; nada de caixa alta enfática, jargão de software ("dimlfac") ou
  "ver dúvida n". Reabrir cada PNG antes de entregar.
- **R39.6 — REAPROVEITAR O MODELO R05 COM openpyxl: TRÊS ARMADILHAS.** (a) delete_rows não desloca alturas de linha:
  redefinir a altura de toda linha escrita; (b) o modelo traz formatação condicional (barras de dados de preço) que
  sobra em colunas novas: limpar; (c) escala de impressão fixa do modelo (16 %) não serve com mais colunas: ajustar à
  largura, paisagem, títulos repetidos. Validar abrindo no Excel real e exportando cada aba em PDF (R21.8).

## Categoria 40: Revisão R+1 de levantamento completo com projeto reemitido, precificação e conferência externa numa noite (Obra V R01, 30–31/10/2026)

- **R40.1 — PRIMEIRO PROVAR O QUE MUDOU, PRANCHA A PRANCHA.** Texto + pixel de cada prancha nova × a que foi para Obsoleto
  (inclusive as renumeradas e as de mesma revisão) e, nas que mudaram, DWG bloco a bloco. No Obra V, 5 de 14 "R01" eram
  idênticas e o 0,6 % de pixel da SAN-014 era só re-rasterização. Frente "delta" só remede o que mudou; o resto é copiado.
- **R40.2 — CONDIÇÃO REGISTRADA NA R00 VIRA DECISÃO NA R+1.** "Cabos terminais fora até o executivo com fiação": o executivo
  chegou com legenda de condutores e quadros de cargas → cabos entram, sem esperar o operador (decisão escrita para validar).
- **R40.3 — O PREÇO CASA PELA DESCRIÇÃO DA CONSOLIDADA JÁ LIMPA.** A frente de preços trabalha sobre os itens_a_precificar
  gerados do spec do integrador (não do itens.json cru); toda mudança na limpeza muda nomes → regerar a lista e o preço.
- **R40.4 — MESMO PRODUTO, NOMES DIFERENTES ENTRE FRENTES = UNIFICAR NA LIMPEZA.** "Eletroduto PVC Corrugado Flexível Amarelo
  (teto ou parede)" × "(Amarelo) (Embutido em Parede)"; "Te"/"Tê"; qualificadores de trecho ("— descidas/subidas aos pontos")
  separam linhas de compra iguais. ELE 164 → 129 descrições.
- **R40.5 — TEXTO HERDADO DA BASE PODE CONTRADIZER O PROJETO.** A aba de cabos da base trazia "EPR não halogenado, ref. Afumex";
  o Obra V pede EPR/XLPE (nota 6) e PVC 450/750 V (nota 7). Varrer as abas auxiliares da base, não só as considerações.
- **R40.6 — PREÇO ZERO PRECISA DE EXCLUSÃO COM O MESMO TEXTO.** Hidrômetro geral, cilindros P-190, escavação/reaterro, fonte e
  quadro de comando da piscina estavam a R$ 0 com consideração dizendo "incluído". A conferência externa pegou os 5.
- **R40.7 — MESMO CRITÉRIO DE TERRA EM TODAS AS FRENTES DE CABO.** Uma frente usou 1 terra por circuito; a regra é 1 por trecho
  (Cat. 27). Escrever no brief, não só remeter à categoria.
- **R40.8 — CONVENÇÃO DOS TRECHOS DE CABO NO CONTRATO.** As frentes gravam trechos_* já somando todos os condutores da função;
  o gerador do memorial multiplicava por nº de fases e cabos por fase → normalizar com multiplicadores 1 (senão o alimentador
  trifásico triplica). A conferência externa leu a convenção ao contrário (paralelo "faltando"): a prova é `condutores_por_funcao`
  × rota. Escrever a convenção no cabeçalho do arquivo de cabos.
- **R40.9 — PLANILHA GERADA POR openpyxl SAI SEM VALOR CALCULADO.** O memorial de cabos abria com a dashboard vazia em leitor
  sem recálculo → abrir no Excel, CalculateFull e salvar (passo do gerador).
- **R40.10 — FAMÍLIAS DA DASHBOARD SÃO DA OBRA.** As regras do Obra A jogaram PPR, válvulas e pressurizador em "PVC soldável" e
  transformador/gerador em "Diversos". Conferir Σ por família (R31.24) e escrever regras pela descrição para a obra nova.
- **R40.11 — GUARDA DE ÍNDICES SEM 1º PAVIMENTO NO "TIPO".** O 1º pavimento com a transição da prumada inflou conexões por apto
  (171 × faixa 28–100). Cada alerta: erro, projeto ou regra do guarda (abrigo de medidor contado como hidrante).
- **R40.12 — FIGURA É ENTREGÁVEL: LEGENDA SEM CÓDIGO INTERNO.** R27.7, BRIEF, "família", "DWG", "chamada", nomes de arquivo
  apareceram nas legendas; pedir a cada frente a varredura das próprias figuras antes de montar o Mapeamento.

---

_Documento mantido pelo MEP Value Engineering Council_
_Toda nova análise deve consultar este arquivo no início e atualizá-lo ao final_

## Categoria 41 — Documento único de pendências (análise crítica de projeto + do levantamento) e checklist (Obra V, 31/10/2026)

> Origem: Residencial Construtora V Obra V (Construtora C). Pedido do operador: juntar a Análise Crítica de Projeto já enviada (TNK-202610-083)
> com a análise do levantamento R01, sem duplicatas, com fotos e efeito no levantamento, "padrão ouro"; depois, checklist.
> Implementação: `data/projects/obra-v/reports/analise-unica/` (build.py, textos.py, meta.py, checklist.py, fontes/, figuras/).

- **R41.1 — A ANÁLISE JÁ ENVIADA SE IMPORTA PELO GERADOR ORIGINAL, NÃO PELO PDF.** `fontes/exportar_083.py` chama carga + ajustes +
  numeração do build da 083 e exporta os 68 itens exatamente como o cliente recebeu (códigos e títulos conferidos 68/68 contra o PDF).
  O texto original (constatação, "por que importa") não se reescreve; o que mudou com a emissão nova entra pelos campos `situação`,
  `efeito` e `ajuste` (onde/recomendação/pergunta). Erro factual da análise enviada se corrige com transparência: tira-se a frase e a
  situação diz "Correção em relação à Análise Crítica" (AC-ETE-02: 19 × 18 difusores e "3 PEDRA BRANCA", que é defeito da camada de texto).
- **R41.2 — UM ASSUNTO, UM CARTÃO: FUNDIR, NUMERAR NO FIM, TRAVAR O DESTINO.** Cada pendência do levantamento termina em `funde` de um
  AC, num LV novo ou em `descartar` com motivo (trava no build). O cartão AC mostra "Inclui as pendências do levantamento" com título ao
  cliente (dicionário próprio — o título interno das dúvidas tinha "do modelo", "outra obra").
- **R41.3 — REVISOR INDEPENDENTE EM DUAS RODADAS É OBRIGATÓRIO NESSE PORTE.** 1ª rodada: 75 achados (15 altos) — resumo citando como
  "bloqueia" itens de imprecisão, item resolvido pedindo entrega, tabelas PR/NL montadas antes da última versão dos cartões, duplicidades,
  códigos quebrados nas tabelas. 2ª rodada: 66 corrigidos e 9 novos, quase todos REMISSÕES QUEBRADAS pela renumeração dos LV. Regra:
  remissão a item novo se escreve por marcador `{{LV:<pendência de origem>}}`, resolvido no build; contagens e listas do resumo saem
  do build com trava (todo item que bloqueia citado no 1.1, nenhum estimado citado como bloqueio).
- **R41.4 — DECISÃO DO OPERADOR QUE MUDA ESCOPO VAI A TODAS AS FRENTES, E A TRAVA IMPEDE O RETORNO.** "Cabos não desenhados entram no
  total" foi aplicada no memorial, mas duas frentes reescreveram "verba, fora do total" e uma recolocou "R$ 9.500" ao regravar a saída.
  Trava do build: `fora do total`, `verba`, `R$`, `confiança baixa`, `a confirmar`, `Volume 1`, `D-nn` — e a mesma trava (D-nn, R27.x)
  no gerador da planilha precificada, depois que "Verticais de vala (premissa D-48)" escapou como nome de seção.
- **R41.5 — FOTOS: LARGURA PELA PROPORÇÃO, RETRATO EM GRADE, FOTOS DO ITEM JUNTAS.** 249 → 207 páginas: recorte largo (≥ 1,45) um por
  linha com altura ≤ 95 mm; em pé ou quadrado em grade de 2; fotos da análise original e da emissão nova na mesma grade; abertura de
  seção a 52 mm. O motor marca página < 45 %; abaixo disso o que sobra é cartão atômico seguido de figura (aceito).
- **R41.6 — O LEVANTAMENTO É COERENTE COM AS REGRAS DO OPERADOR TAMBÉM NO FECHAMENTO.** A passada da análise mostrou as luvas e anéis
  Ø75 fora "por falta de bitola"; pela regra da D-74 (esquema sem mudança entre revisões → lista anterior) entraram 1.568 anéis e 784
  luvas (+R$ 8,7 mil) e a pendência virou QL. A infraestrutura do gerador (pedida junto com os cabos) só entrou na rodada da análise.
- **R41.7 — CHECKLIST SAI DO MESMO BUILD.** `.work/checklist_084.json` (item, classe, situação, projetista do pacote, entrega) →
  `checklist.py`: aba Checklist com status por lista, prazo com alerta de vencido, filtros e congelamento por `freeze_panes`; aba Resumo
  com COUNTIFS por projetista × status e barra de conclusão; recálculo no Excel e `xlsx_limpar_pacote`.

## Categoria 42 — Validação com o operador, conferência e qualidade do que vai ao cliente (Obra V R01, 31/10–01/11/2026)

> Origem: rodadas de validação do Obra V R01 (136 dúvidas, 10 decisões, conferência das tomadas) e as duas revisões do
> TNK-202610-084, que acharam três erros factuais na Análise Crítica de Projeto já enviada (TNK-202610-083).

**Escopo e estimativa**
- **R42.1 — O LEVANTAMENTO ENTREGA O PROJETO COMO ESTÁ; A ENGENHARIA ENTRA DEPOIS.** Operador: *"Em relação aos
  alimentadores, tem que entregar como está o projeto. As engenharias entram depois."* Seção, disjuntor e rota seguem o
  desenho, mesmo quando a frente vê otimização (que vai para a análise crítica ou para reengenharia, nunca para a quantidade).
- **R42.2 — O QUE O PROJETO NÃO DESENHA SE ESTIMA E ENTRA NO TOTAL, À PARTE.** Primeiro pedido: "estima e deixa como verba";
  decisão final: *"deve entrar sim na lista de orçamento dos cabos"*. Padrão: aba própria «Cabos não desenhados» (incluída no
  total), cada linha com rota, seção, corrente e queda de tensão, e só a linha da função leva bitola (senão o alimentador
  duplica). Origem não desenhada se escolhe pela queda de tensão e pela proximidade, escrita no item (QDC-LAZER pela Torre D;
  pela Torre A passaria de 9 %). Conferir a corrente do quadro de cargas contra o disjuntor estimado (QD-BARRILETE 25,98 A →
  32 A e 6 mm², não 25 A).
- **R42.3 — ACESSÓRIO EM QUANTIDADE ALTA VAI COM A CONTA E A ALTERNATIVA.** As 648 conexões 16 × 3/4" dos manifolds saíram e
  voltaram; o operador perguntou *"qual a conta que você fez? É só para os manifolds?"*. Mostrar a conta na consideração
  (pontos × conexões por ponto × pavimentos) e a alternativa que a elimina (modelos com saída PEX sem conector).
- **R42.4 — TRANSIÇÃO ENTRE MATERIAIS: A COMBINAÇÃO COM MENOS PEÇAS.** PPR → PVC por adaptador fêmea PPR + adaptador soldável
  curto PVC (*"melhor inverter, pois aí é menos peça"*). Comparar as montagens possíveis pela contagem de peças antes de adotar.

**Validação com o operador**
- **R42.5 — DÚVIDA AO OPERADOR: PÁGINA COM FOTO, AGRUPADA, COM RECOMENDAÇÃO.** As 136 dúvidas foram numa página com recorte,
  contexto e uma recomendação por dúvida, com db para ele responder; nas 10 decisões finais ele respondeu "seguir sua
  recomendação" ou "ok" em 8. Quando ele não entende um ponto (*"consegue gerar um documento explicativo e com foto?"*), a
  falta foi não ter mandado a explicação com foto já na primeira vez. Respostas consolidadas num só arquivo
  (`duvidas/respostas_operador.json`) e redistribuídas a todas as frentes antes de regerar.
- **R42.6 — CONFERÊNCIA DE CONTAGEM É POR EXCEÇÃO, NUMA PÁGINA COM O RECORTE DE CADA ELEMENTO.** Lista em .md exigia duas telas
  e a legenda (*"vai demorar uma eternidade… dê um jeito de facilitar"*). A página mostra o recorte de cada tomada, a
  legenda e a classificação adotada; o operador marca só as erradas e exporta. 171 tomadas conferidas em minutos.
- **R42.7 — CONJUNTOS NA MESMA CAIXA 4×2" SÃO UMA MONTAGEM, NÃO TOMADAS SOLTAS.** As 20 marcações do operador eram todas
  montagens: tomada 10 A + 1 ou 2 interruptores simples numa caixa 4×2", e tomada dupla (dois módulos 10 A numa caixa).
  Levantar caixa, suporte e módulos por montagem. No DWG o par empilhado é um bloco só e no PDF são dois símbolos: contar pelo
  PDF a 600 dpi, e o recorte de conferência cobre os dois lados da parede (± 0,32 m cortou o símbolo de cima).

**Conferência e coerência**
- **R42.8 — A REFERÊNCIA ÀS CEGAS DE OUTRA SESSÃO VALE, E A DIVERGÊNCIA SE RESOLVE COM PROVA NUMÉRICA.** A referência da
  PE-019 (contagem por apartamento, cabos do apto 01) confirmou a frente em duas divergências e errou a convenção dos trechos
  de cabo; a discussão fechou pelo número (neutro 1,02 = 2 × 0,51 da subida). Mandar à referência a convenção escrita
  (R40.8) junto com o pedido.
- **R42.9 — ACHADO AO CLIENTE PRECISA DA MESMA REVISÃO INDEPENDENTE QUE O LEVANTAMENTO.** A 083, enviada sem revisor, tinha
  três erros factuais que o 084 teve de corrigir abertamente: (1) "3 PEDRA BRANCA" lido na camada de texto do PDF, com "36"
  no desenho impresso das três pranchas; (2) difusores 19 × 18, com a Tabela 5 do memorial trazendo 19; (3) 2 tomadas
  excedentes no corredor, quando a recontagem deu 1. Regras: texto extraído só vira achado depois de conferido na imagem
  renderizada; toda contagem ou divergência que vai ao cliente tem recontagem por outra frente; a análise crítica de projeto
  passa pelo mesmo revisor independente do documento de levantamento antes de sair.
- **R42.10 — AS EXCLUSÕES DE CADA PLANILHA SE CONFEREM CONTRA OS TOTAIS DAS OUTRAS.** A PPCI excluía "alimentação elétrica das
  bombas de incêndio" enquanto o memorial de cabos as estimava no total; só a revisão do 084 viu. Antes da entrega, varrer
  exclusões e considerações de cada planilha contra os itens das demais (mesmo equipamento, mesma frase).

**Documento ao cliente**
- **R42.11 — PADRÃO DE REDAÇÃO DO DOCUMENTO DE PENDÊNCIAS** (escrito em `reports/analise-unica/CORRECAO-084.md`). Situação
  começa com "Não alterou:", "Em parte:", "Mudou:" ou "Resolvido:"; registro com maiúscula ("Planilha de … · consideração …",
  "Memorial de Levantamento de Cabos · …", "Sem registro em planilha"); voz impessoal ("o levantamento adota"); comparação com
  "contra", "×" só em dimensão e multiplicação; "Ø40" sem espaço; unidade "un"; item resolvido não pede entrega; parcial pede
  só o que falta. Proibidos: "confiança baixa", "a confirmar", "verba", "fora do total", "precificado", "peça", "bloco",
  "regra", "studios", códigos internos.
- **R42.12 — SELOS NOVOS NA SKILL DE PDF.** `mvc-relatorio-tecnico` ganhou os selos `sem_efeito` e `resolvido` (`_RE_BADGE`) e o
  atributo `data-rotulo-valor` (`rot_valor`) no motor antiórfão (backups `.bak-20261031`). Documento com classe nova usa
  esses selos, não texto solto.

**Coordenação das frentes**
- **R42.13 — FRONTEIRA ENTRE FRENTES ESCRITA NO BRIEF, E O COORDENADOR REPASSA.** As frentes não se endereçam: a de
  alimentadores pediu duas vezes os metros que a de acesso e lazer mediu. Escrever no brief quem mede a infraestrutura e quem
  mede o cabo (infra nas folhas do lazer com a frente do lazer; cabo com alimentadores, pelo comprimento dela) e repassar
  as tabelas de fronteira assim que chegam. Prefixo próprio por frente nos nomes de figura evita colisão no documento único.

- **R42.14 — QUANTIDADE TOMADA DA LISTA DO PROJETISTA É INFORMAÇÃO INTERNA (SUBSTITUI A R36.13 NO DOCUMENTO AO CLIENTE).**
  Operador, 01/11/2026, sobre o TNK-202610-084: *"tirar a seção 13 que fala dos materiais que seguimos a lista do projetista.
  Essa informação tem que ir para uso interno e não no material do cliente."* O documento ao cliente não traz seção QL nem a
  frase "tomou a quantidade da lista do projetista"; a relação vai para `(Interno) Quantidades pela Lista do Projetista - <obra> - <rev>.xlsx`
  na raiz da obra (gerada por `reports/analise-unica/interno_ql.py`). Trava no build: "QL", "Quantidades Tomadas" e remissões à
  lista do projetista barradas no HTML do cliente; seções numeradas em sequência e toda "seção N" apontando para seção existente.
- **R42.15 — EAP NO DESIGN SYSTEM DO CLIENTE: CONVERTER O MODELO NO XML, NÃO CÉLULA A CÉLULA.** Pedido do operador (EAP Obra V,
  01/11/2026): seguir o DESIGN.md da Construtora C. `reports/eap/estilo_construtorac.py` converte o pacote depois da montagem pelo Excel: preenchimentos,
  bordas, abas e gráficos por tabela (escuro → claro, acentos → tokens); a COR DO TEXTO é decidida por estilo de célula (xf) a partir
  do fundo final (texto claro sobre fundo que virou claro → petróleo; sobre petróleo → branco); tema com dk1 = petróleo e DM Sans.
  Areia só no que a obra preenche. Proibições do DS que o modelo violava: faixa lateral colorida (coluna A da EAP e do Mapa) e cor
  de disciplina gravada por POSIÇÃO de linha (no modelo, a linha 5 era vermelha porque era PPCI na obra-modelo) → marcador ■ na cor
  da disciplina e texto uniforme. Barra de dados em teal claro (a escura cobria o número acima de 50 %). Sem lxml no venv: edição
  por seção do styles.xml com validação de XML a cada parte.
- **R42.16 — EAP: O QUE FICOU MELHOR NO OBRA V (manter nas próximas).** 7 locais (itens globais, implantação e acesso, lazer e 4 torres)
  com rateio pela quantidade de cada prancha × repetições do spec da integração (torres genéricas por igual; Torre A e B com o que
  só elas têm); cabos rateados pelos metros de cada circuito; indicador novo "custo total da unidade" (torre ÷ 68 + comuns ÷ 272);
  aba PREENCHER · OBRA com cartões de resumo (total, material com perdas, mão de obra, conferência), o que preencher e COMO NAVEGAR
  com links; travas novas (material = planilhas + verbas, custo da unidade = fórmula, 272 unidades). Verba nunca aponta para linha
  MANUAL da EAP (o painel acusa "item do Mapa em linha MANUAL").


---

## Categoria 43 — Projeto elétrico autoral de reforma, F1 a F8 com portões (Apto 2703 Cliente A, Obra G, 04/11/2026)

> **CONSOLIDAÇÃO (06/11/2026, padrão-ouro R07).** O entregável e as metas estão em
> `data/padrao-ouro-projeto-eletrico-residencial.md`; a entrada mínima em `templates/entrada-projeto-eletrico.yaml`
> (`scripts/eletrica_entrada.py`); as conferências viraram PORTÕES em `scripts/eletrica_portoes.py` (rodados pelo
> `scripts/eletrica_pipeline.py`). Regras superadas estão marcadas "[SUPERADA por …]" no título: R43.12, R43.16 (em parte),
> R43.19, R43.22, R43.30 e R43.33. Regra → portão: R43.36/R43.37 → P01 · R43.38/R43.42 → P02 · R43.29/R43.31 → P03 ·
> R43.18/R43.27/R43.46 → P04 · R43.23 → P05 · R43.35 → P06 · R43.32/R43.44 → P07 · EL-08 → P08 · R43.49/R43.51 → P09 ·
> R43.45 → P11 · R43.52 → P12 · R43.47 → P13 · R43.26 → P14/P16/P17 · R43.41 → P15 · R43.1 (entrada) → P00.

> Origem: primeiro projeto elétrico **autoral** da squad (não levantamento). Do inventário da planta da arquiteta ao
> desenho em CAD aberto (CADCraft 0.17), conduzido por um orquestrador externo, fase a fase, com portão. Operador, sobre a
> R00: *"como primeiro teste ficou muito bom, mas pode ser melhor"*. Implementação de referência:
> `data/projects/reforma-cliente-a-2703/eletrico/` (F1–F8, scripts e `F7-desenho/`).

**Método**
- **R43.1 — F1 A F8 COM PORTÃO, UMA FASE POR VEZ.** F1 inventário de pontos e comandos · F2 previsão de carga (NBR 5410
  9.5.2) · F3 divisão de circuitos e fases · F4 dimensionamento e demanda · F5 eletrodutos e enfiação · F6 quadro · F7
  desenho · F8 lista de material e memorial. Cada fase termina com **um arquivo** e **uma mensagem**: caminho, totais e
  dúvidas em três grupos: **decisão do operador · pendência da arquiteta · registro técnico**. Nada avança sem o OK. Decisão
  de projetista (adotada para seguir) é escrita como "a confirmar" e vai, agrupada por quem confirma (cliente, arquiteta,
  obra), para o memorial.
- **R43.2 — UM SCRIPT POR FASE, ENCADEADO, COM `assert`; NENHUM NÚMERO DIGITADO.** `f2_carga.py` → `f3_circuitos.py` →
  `f4_dimensionamento.py` → `f5_infra.py` → `f6_quadro.py` → `f8_material.py` / `f8_memorial.py`; o desenho lê os JSON
  (`f5_rotas.json`, `f6_quadro.json`). As tabelas do relatório saem do script. Asserts de norma (4.2.5.5, 9.5.3.2, 9.5.3.3,
  Ib ≤ In ≤ Iz, ΔV ≤ 4 %, ocupação ≤ 40 %, ≤ 15 m e 3 curvas, ≤ 3 circuitos por eletroduto) e de totais (todo ponto em um
  circuito; tomadas da F1 = da F2 = da F8). Origem: a soma à mão na F1 deu 83 tomadas (eram 82) e 14 caixas de comando
  (eram 13). Mudança de premissa depois de aprovada (condensadora pela Midea, tomada nova no lavabo) entra no script da
  fase de origem, com nota de atualização no topo do documento já aprovado.
- **R43.3 — ERRATA EXPLÍCITA QUANDO UMA FASE CORRIGE OUTRA JÁ APROVADA.** Nota no topo do arquivo corrigido + aviso na
  mensagem, mesmo que as quantidades não mudem (F1: pendente × spot trocados; F2: C5 × C6 do bar trocados).

**Leitura da planta**
- **R43.4 — TEXTO EM TRAÇO: RECORTES, NÃO EXTRAÇÃO.** Em PDF de arquitetura exportado do CAD, as anotações vêm em traço
  (o pdfplumber só acha cotas e legenda). Ler por grade de recortes de 600 dpi (≈ 140 × 110 pt) e subir para 1200 dpi onde
  os símbolos se empilham sem texto (parede de TV). A vista de parede (folha 10) especifica o que a planta não rotula. Os
  nomes de ambiente vêm de outra folha (forro, iluminação). A cor da legenda da arquiteta dá a situação (manter, alterar,
  novo, remover); removidos ficam fora dos totais, mas listados.
- **R43.5 — LEGENDA ANTES DE NOMEAR O SÍMBOLO.** Conferir cada símbolo de luminária na legenda da folha de iluminação antes do
  inventário (no F1 o anel com cruz foi lido como spot; era o pendente mini tube). O detalhe "elétrica pretendida após a
  marcenaria" prevalece sobre a planta quando os comandos da folha 14 só fecham com ele.
- **R43.6 — FOLHAS EM ESCALAS DIFERENTES: TRANSFORMAR PELAS PAREDES.** Caixa envolvente do preenchimento das paredes nas duas
  folhas → escala e deslocamento (1:50 → 1:60 deu 0,83334 × 0,83329). Conferir com um comprimento conhecido (fitas da
  legenda: sanca 5,50 m medida 5,50 m).
- **R43.7 — BASE EM ESCALA REAL, CALIBRADA POR ≥ 3 COTAS.** Medir a linha de cota contra o valor escrito (5 cotas, erro
  máximo de 0,35 %, dentro do arredondamento ao centímetro) e informar o erro.

**Achados de norma (verificar sempre)**
- **R43.8 — MOP/MFA DO FABRICANTE CONTRA O DISJUNTOR EXISTENTE.** A condensadora de 36k (LG Z5UW36GFB1) pede disjuntor de no
  máximo 22 A; o quadro tinha C32 2P. Buscar a ficha oficial (Midea 38MBMMA36M5: manual FreeMatch, corrente máxima 21,5 A,
  sem MOP declarado). Com dois candidatos, a regra "≤ menor MOP e ≥ maior corrente" pode não ter disjuntor comercial
  (21,5–22 A). Saída: cabo pela maior corrente, disjuntor pela marca comprada (C20 LG / C25 Midea), com nota no quadro de
  cargas. Sanidade dupla da potência (pela MCA e pela capacidade ÷ EER).
- **R43.9 — C20 SOBRE 2,5 mm² NÃO FECHA COM AGRUPAMENTO.** B1, 2 condutores carregados: 2,5 mm² = 24 A (Tabela 36); com 3
  circuitos no eletroduto (Tabela 42, 0,70) = 16,8 A → C20 não protege. Trocar por C16 (custa menos que 4 mm² em toda a força);
  iluminação em 1,5 mm² com C10. Disjuntor existente só fica se Ib ≤ In ≤ Iz fechar no agrupamento real (forno: C20 mantido
  com 4 mm²). A restrição de agrupamento vira premissa da F5 e é conferida trecho a trecho.
- **R43.10 — DR TIPO A PARA INVERTER; DR POR GRUPO; NEUTROS SEPARADOS.** Um IDR único tipo AC cobre a 5.1.3.2.2, mas com
  ≈ 27 kVA de eletrônica (fontes de LED, inverter, lava e seca) a fuga somada arrisca desarme sem defeito, e o tipo AC não vê
  componente contínua. Recomendar um DR por trilho, com tipo A nos 220 V com inverter. Com dois DR, o neutro de cada grupo vai
  a um borne próprio (N2), isolado do outro.
- **R43.11 — DEMANDA É PORTÃO DE ENTRADA DE ENERGIA.** Calcular a demanda contra o geral existente antes de fechar a F4. A Enel
  SP não publica tabela de fatores (ET 1569 v01: "responsabilidade do RT"); substituto documentado: EDP SP
  PT.DT.PDN.03.14.020 v06, item 6.5.2. No limite (2703: 100,0 % com a Midea), **parar e levar ao operador**, sem propor
  entrada. Padrão até a decisão: manter o geral, com as verificações de obra (alimentador ≥ 10 mm², disjuntor da medição
  ≥ 40 A) e a alternativa registrada sem decisão.
- **R43.12 — CONFERIR O QUE A ARQUITETURA NÃO PREVÊ. [SUPERADA por R43.37 (ponto criado pelo projetista só com aceite; entrada E03)]** Lavabo sem tomada (9.5.2.2.1 exige uma junto ao lavatório, ou a até
  0,80 m da porta se ≤ 2,25 m²); 6 de 21 fontes de fita entre 90 % e 100 % da potência (adotar ≤ 80 %); "ponto de tomada" =
  caixa (9.5.2.2.2), por isso a bancada da cozinha vai em mais de um circuito, além do mínimo; lâmpada halógena G9 de 127 V
  escondida na legenda (200 W).

**Comando**
- **R43.13 — THREE-WAY CONVENCIONAL QUE FUNCIONA SEM MÓDULO, PREPARADO PARA AUTOMAÇÃO.** "Prever automação" = F, N e PE em toda
  caixa de comando, não substituir o comando. O projeto funciona no dia da entrega sem módulo; com automação, os viajantes
  ficam como reserva. Enfiação por tipo: simples (F, N, T na caixa; R à luz), paralelo (P1 comum F + 2 V; P2 comum R),
  intermediário (2 V de entrada + 2 de saída).
- **R43.14 — CAIXA CHEIA: SEM EMENDA NA CAIXA DE COMANDO.** Cabeceira com 5I + 1S chega a 24 condutores (DN32 a 35 %).
  Caixa 4×4 profunda, derivações de F, N e PE na caixa do teto logo acima; se o módulo pedir volume, a caixa do teto recebe o
  módulo ou uma 4×2 adjacente.

**CADCraft 0.17 (desenho)**
- **R43.15 — CAMINHO QUE FUNCIONA.** Python gera um LISP (`entmake`) por folha → `cadcraft-cli run --metric` com
  `linetype {"load":"DASHED"}` (antes de `layer.new`), `layer.new`, `style {"name":"Standard","font":"Liberation Sans"}`,
  `(load "x.lsp")`, `exportpdf` (A3, `plotArea` janela, `scale "1:50"`) e `--save` DXF. Folhas no espaço do modelo em escala
  real, com moldura A3 × 50; o PDF sai com escala exata (1.000 mm = 20 mm). Base: só contorno de parede, esquadria e
  mobiliário (o texto da arquiteta vem em traço de espessura 0,57; o preenchimento vem triangulado).
- **R43.16 — ETIQUETA CURTA + TABELA, NÃO PILHA DE RÓTULOS. [SUPERADA por em parte, por R43.46 e EL-08 (etiqueta T no bloco de marcas e planta de trechos)]** Todo trecho de eletroduto recebe `Txx` encostado no segmento
  (paralelo, girado nos verticais); até 6 condutores com conteúdo fora do padrão vai inline; o resto, numa folha-tabela
  (EL-05: de → para, DN × n, circuitos, condutores "nº#seção: F N T R V", comprimento). Rótulo de ponto longe do símbolo leva
  linha de chamada na cor do rótulo. Colocação com obstáculos (símbolos, eletrodutos, limites da folha).
- **R43.17 — LIMITAÇÕES E CONTORNOS.** (a) O ângulo do TEXT (código 50) no `entmake` é em **radianos**: 90 vira ≈ 116,6°;
  converter com `math.radians`. (b) A fonte de traço não tem acentos nem Ø ² ≤ × →: usar TrueType no estilo. (c) O PNG
  nativo (`--export`) sai com fundo escuro: gerar PNG do PDF (`pdftoppm`). (d) O tipo de linha tem de ser carregado antes da
  camada. (e) TABLE e MTEXT não foram necessários: tabela com TEXT e linhas controla o tamanho em mm de papel. (f) Layout e
  viewport existem, mas a folha no espaço do modelo simplifica a geração por CLI.
- **R43.18 — CONFERÊNCIA DO DESENHO PELOS ARQUIVOS GERADOS, NÃO PELO GERADOR.** `confere_f7.py` lê o PDF e o DXF:
  - sobreposição de texto (palavras horizontais + colunas de texto vertical agrupadas, porque o pdfplumber separa os
    caracteres girados);
  - todos os pontos da F1 (um POINT por ID na camada de pontos);
  - todos os trechos da F5 (mesmos vértices);
  - etiquetas `T` da planta ⇔ linhas da tabela.

  Abrir os PNGs depois: a conferência acha sobreposição, mas não acha texto vazando de caixa nem rótulo longe do trecho.

**Padrão de representação (R01 do 2703 — origem: ciclo de melhoria de 04/11/2026)**

> Pedido do operador sobre a R00: *"não tá muito clara a circuitação, não tá com os símbolos de fase, neutro e terra e de
> retorno nos cabos, não tá muito clean"*. Referência estudada: projeto executivo de mercado (planta, unifilares, quadro de
> cargas e memorial), em `mep-open-source/referencias-projeto-eletrico/PADRAO-REPRESENTACAO-ELETRICA.md`. Regra-mãe:
> **copiar a convenção, nunca o desenho de terceiros.** Implementação: `reforma-cliente-a-2703/eletrico/F7-desenho/gera_r01.py`
> (planta), `gera_r01b.py` (EL-02 a EL-05), `confere_r01.py`, `f8_memorial_r01.py`, `f8_material_r01.py`.

- **R43.19 — UMA PLANTA SÓ, COMO O MERCADO LÊ. [SUPERADA por R43.50 (EL-01A pontos + EL-01B enfiação)]** Força, iluminação e comandos numa planta (A1, 1:25 num apartamento), com
  "Simbologia elétrica" completa, tabela de comandos (grupo → letra) e "Notas gerais" numeradas na própria folha. A tabela de
  trechos vira anexo de conferência (EL-05), ligada à planta por uma etiqueta `Txx` cinza e discreta sob a linha de marcas.
- **R43.20 — MARCAS DE CONDUTOR COM AS MEDIDAS DA REFERÊNCIA.** As medidas saem do bloco da referência, explodido no DWG
  (`cadcraft-cli run ref.dxf --cmd 'explode' --cmd 'list'`), não do olho. Em mm de papel: traço de 3,0 mm; espaçamento de
  2,4 mm; neutro com gancho de 1,2 mm **para a esquerda**, no topo; terra "T" com haste de 1,5 mm e barra de 2,4 mm; retorno
  com traço curto de 1,8 mm. Cores: fase vermelha, neutro azul, terra verde, retorno preto. As marcas vão numa **linha de
  chamada horizontal** ligada ao eletroduto por um ponto (não em cima do tubo curvo), com o circuito acima e "##1,5" ou
  "##4,0" abaixo só quando a seção não é 2,5 mm².
- **R43.21 — MARCAS LEGÍVEIS NA OBRA.** F, N e T sempre como marca. Cada retorno leva a **letra do comando** em cima. Os
  viajantes de um grupo viram **uma** marca preta "v" + letra ("4×va" quando são mais de 2); a letra vai também no "v",
  porque há trecho que leva só os viajantes de um grupo, sem o retorno. Teto de **8 marcas por linha**: acima disso, uma linha
  por circuito; no máximo 4 linhas por coluna, com colunas lado a lado. Uma subida com muitos eletrodutos (QLG → laje) vira um
  bloco titulado ("S1"), sem chamada. Ninguém conta 20 traços seguidos.
- **R43.22 — CHAMADA CURTA E QUE NÃO CRUZA. [SUPERADA por R43.49/P10 (marcas: meta ≤ 12 mm; acima só em área com detalhe 1:20)]** A chamada vai do ponto no eletroduto até a linha de marcas, com no máximo
  ~8 mm de papel. Não cruza outro eletroduto nem outra chamada. Busca do espaço livre mais próximo, com prioridade nesta
  ordem: não cruzar > ficar perto. No relatório: quantas passam de 8 mm e quantas cruzam (no 2703: 35 de 102 passam de 8 mm,
  nenhuma cruza). Fita LED como obstáculo empurrou 3 chamadas a cruzar: ficou sem, por ser defeito menor.
- **R43.23 — PONTOS E COMANDOS QUE SE CONVERSAM PELA LETRA.**
  - Ponto de luz: círculo dividido, com W em cima e circuito | letra embaixo.
  - Luminária do grupo que não é o ponto de alimentação: símbolo simples + o rótulo "13h".
  - Interruptor: mostra circuito e letras ("13abcdef"); paralelo cheio; intermediário com X.
  - Letras por circuito, na ordem da folha de comandos.
  - Tomada: triângulo vazado, meio ou cheio pela altura, com círculo no de 20 A.
- **R43.24 — HIERARQUIA VISUAL.** O eletroduto (laranja, grosso, cantos chanfrados a 45°, ponto nas derivações, piso
  tracejado) é o traço mais forte da folha. A fita LED é fina (0,35 mm), em traço-ponto azul, com nota na simbologia. Base
  da arquitetura em cinza claro.
- **R43.25 — UNIFILAR GRÁFICO E QUADRO DE CARGAS DE REFERÊNCIA.**
  - Unifilar: entrada com marcas e "##10"; geral "In: 40 A"; barramento; DR em bloco agrupando os seus circuitos; disjuntor
    em arco com "1P/16A C"; marcas e "##seção" depois do disjuntor; "POT: VA" e "FASE: X"; caixa "nº - DESCRIÇÃO";
    reservas; cabeçalho PAINEL / POT. INSTALADA / POT. DEMANDADA; trilho·posição em cinza junto ao disjuntor.
  - Quadro de cargas: Circ., Descrição, Tensão, Esquema, W, FP, VA, Disj., Condutor, ΔV, DR e VA por fase, com potência e
    corrente por fase (`assert` contra os totais da F6).
  - Mais as tabelas "Tipo de demanda" e "Totais do painel".
  - W = VA × FP é informativo; o dimensionamento é em VA. Quando a base da demanda (placa em W ÷ FP) difere da soma em VA
    dos circuitos, declarar a diferença na folha. Não esconder.
- **R43.26 — MEMORIAL E PLANILHA COM FORMA DE ENTREGÁVEL.**
  - Memorial: capa; sumário real (TableOfContents + `multiBuild`); seções 1 e 1.1; corpo em 11 pt com entrelinha 1,3;
    tabelas com cabeçalho sombreado e números à direita; **fórmulas com substituição numérica em linha própria**
    (D = a + d + f = …; Ib = S ÷ V = …; ΔV = …); cabeçalho e rodapé discretos com "página x de y"; bloco de assinatura do
    responsável técnico; sem logotipo.
  - Planilha:
    - aba Resumo como capa;
    - lista com código, descrição técnica completa, un, qtd, origem (contado / estimado / sobra) e observação;
    - uma cor de destaque; painel congelado e filtro; formatos fixos; zebra; totais em negrito (fórmulas);
    - A4 paisagem com cabeçalho e rodapé;
    - aba "Quadro de cargas" igual à da folha.
  - O conteúdo técnico aprovado não muda: só a forma.
  - **Conferência automática de markdown não renderizado**, no próprio gerador, depois do build: `pdftotext -layout` no
    PDF e `assert` de que nenhuma linha começa com "|" nem contém "|---", "**", "## " ou "$$"; contar as tabelas
    renderizadas contra as tabelas do markdown. Origem: na R01 do 2703, uma edição no conversor apagou a linha que lê as
    tabelas e as 4 tabelas do memorial saíram como texto cru. "Olhei as páginas" não pegou: olhei só a página alterada.
    Depois de qualquer mudança no gerador, olhar de novo **todas** as páginas, não só a da mudança.
- **R43.27 — CONFERÊNCIA DAS MARCAS PELO DXF.**
  - Cada bloco de marcas grava um registro numa camada não plotável (`ELE-CONF`: "Txx#circuito:marcas").
  - `confere_r01.py` compara esse registro com a enfiação da F5, condutor a condutor e por letra.
  - Contagem independente: os traços desenhados no DXF, por cor e comprimento, contra o esperado.
  - Letras dos pontos de luz ⇔ letras dos interruptores, com a exceção declarada da marcenaria.
  - Foi essa conferência que achou o viajante sem retorno no mesmo trecho (R43.21).
- **R43.28 — LARGURA DE TEXTO NO CADCRAFT.** A altura do TEXT é a altura da **maiúscula**: o em vale h ÷ 0,716. A largura
  estimada sem esse fator sai cerca de 40 % curta e gerou 31 sobreposições no unifilar na primeira geração. Também: estimar
  o retângulo de cada bloco (circuito em cima, "##" embaixo) **com** os textos, senão o bloco de cima encosta no de baixo.

**Geolocalização, cotas e detalhes (R02/R03 do 2703 — origem: operador, 05/11/2026: "os pontos estão mal geolocalizados…
o símbolo sofre uma rotação conforme a parede que ele está")**

- **R43.29 — PONTO DE PAREDE MORA NA FACE, E O SÍMBOLO GIRA COM A PAREDE.** A posição lida no inventário (centro do
  rótulo ou do símbolo) NÃO é a posição do ponto. Geolocalizar pelos VETORES da planta da arquiteta
  (`scripts/eletrica_geoloc.py`):
  - símbolos pela cor da situação, com a cota vermelha fina fora;
  - cada ID casa com o símbolo da sua cor mais perto da semente;
  - a inserção é o pé do símbolo na face da parede (≤ 1 cm);
  - o ângulo é o da face, e a normal aponta para o lado do símbolo (para dentro do cômodo);
  - vale em qualquer ângulo (parede inclinada).

  O símbolo é desenhado com a base ou caixa na face e o triângulo ou círculo para dentro (▷ na parede oeste, ◁ na leste).
  Ponto de teto não gira. A arandela entra na face. A F5 lê as posições, e as pontas dos ramais vão para a face.
  No 2703: 63 pontos na parede, todos a ≤ 1 cm da face e com rotação dentro de ±2°.
- **R43.30 — MESMA CAIXA LADO A LADO; CONJUNTO ÚNICO DESEMPATA PELA VISTA. [SUPERADA por R43.38 (caixa no mesmo ponto vira CONJUNTO com xN)]**
  - Dois IDs no mesmo símbolo ficam lado a lado ao longo da parede, a um símbolo de distância (4,7 pt ≈ 10 cm).
  - Três ou mais IDs num conjunto só da planta (parede de TV): a posição ao longo da parede vem da vista (a semente
    lida nela), projetada na face.
  - Passada final: vizinhos na mesma face a ≥ um símbolo.
  - Ponto sem parede a ≤ 12 pt (marcenaria, bancada, painel, pilar fora da base) fica no símbolo, sem girar, com a
    decisão registrada um por um. Ponto novo sem símbolo da arquiteta vai à face mais próxima.
- **R43.31 — CONFERIR A GEOLOCALIZAÇÃO COM IMAGEM E COM AS COTAS DA ARQUITETA.**
  - Imagem de sobreposição: a planta em cinza e os nossos pontos em azul, com círculo para interruptor e triângulo para
    tomada, girados.
  - Ponta de cada cota vermelha da arquiteta (linha fina com tique de curva preenchida) contra o nosso ponto, no eixo
    da cota. No 2703: 30 pontas em pontos, 27 a ≤ 2 cm.
  - Comparar cota com cota quase não casa (3 de 63): a arquiteta mede de outra face de referência. Medir a
    POSIÇÃO, não o número.
- **R43.32 — COTA DE LOCAÇÃO (EL-06).**
  - Pontos alinhados (fileira ou coluna de teto, mesma parede) em cota ENCADEADA a partir da face.
  - A cota nunca cruza linha da base: o obstáculo é parede, caixilho (cinza que vai de parede a parede) e peça fixa
    (polígono cinza com ≥ 2 vértices na parede), menos o polígono que contém o ponto. Cama, tapete e sofá não são
    referência.
  - Paralelas a ≥ 4 mm de papel, com linha de chamada; cota curta com o valor fora e chamada.
  - Ponto de parede: a cota passa pelo símbolo, ao longo da parede. Ponto de teto: x e y.
- **R43.33 — DETALHE AMPLIADO TIRA O APERTO DA PLANTA. [SUPERADA por R43.46 (todo trecho marcado na planta; o detalhe repete)]**
  - As áreas densas vão para a EL-07 a 1:20: mesma planta, deslocada no modelo e recortada pela janela; na EL-01, a
    janela tracejada e o balão.
  - Só trechos com até 6 linhas de marcas vão para o detalhe (tronco grande fica na planta, em colunas de até 6).
  - No 2703: maior chamada da EL-01 de 29,3 mm para 8,2 mm, 0 cruzando eletroduto.
- **R43.34 — REGRA DE MERCADO MEDIDA, NÃO SUPOSTA.** `scripts/eletrica_regra_insercao.py` no DXF do Obra V
  (EPB-ELE-PE-019): 246 inserções de tomada e interruptor; 100 % alinhadas à parede mais próxima (±2°, módulo 90°);
  97,2 % a ≤ 5 cm de uma linha da arquitetura, com mediana de 3,75 cm (a inserção fica no centro da caixa, junto à face).
  Ressalva: pavimento ortogonal, então o teste de rotação é fraco ali. Obra M não medido (economia de uso).
- **R43.35 — CONFERÊNCIA DE SOBREPOSIÇÃO À PROVA DE TEXTO GIRADO.** O pdfplumber marca como "em pé" o texto girado do
  CADCraft e erra a caixa: a rotação vem da matriz do glifo. Textos sobrepostos viram uma palavra só: checar também
  caractere a caractere, na caixa VISUAL do glifo. Validar o conferidor plantando uma sobreposição de propósito.

## Categoria 44 — Coerência de preço da lista entregue e guarda de índices que mente (EAP Obra S R05 → R06 e Obra D R00, 03–05/11/2026)

> Origem: a conferente do orçamento da Construtora C filtrou a Lista Global da EAP Obra S R05 por descrição e achou o mesmo material
> com preços diferentes (joelho SR 100 a R$ 21 e R$ 68; tubo SR 100 em barra a R$ 22,50/m e em metro a R$ 68/m; PVC DN60/75
> a 2× entre disciplinas; o mesmo tubo PBA com dois nomes, DE60 e DN50, a R$ 24 e R$ 20). Operador: *"tem muita merda ali na
> planilha… pega mal, precisa corrigir"* e *"isso depois tem que virar aprendizado para não fazer de novo"*. Correção:
> EAP R06 (05/11), 0 erros na trava nova. Na mesma rodada, a guarda de índices do Obra D tinha 5 erros que só
> apareceram quando cada índice fora da faixa foi aberto até a linha que o formava.

- **R44.1 — UMA DESCRIÇÃO DE MATERIAL = UMA UNIDADE DE COMPRA = UM PREÇO, EM TODA A ENTREGA.** O cliente filtra por
  descrição, não por disciplina. A mesma peça em duas disciplinas ou dois locais da EAP pode ter duas linhas (rateio
  diferente), mas com a MESMA unidade e o MESMO preço. "un" sempre (nunca "pç"); tubo em barra OU em metro, nunca os dois.
- **R44.2 — TRAVA AUTOMÁTICA ANTES DE ENTREGAR.** `scripts/lista-precos-coerentes.py ARQ.xlsx [--aba "LISTA GLOBAL"]` acusa:
  mesma descrição com preço diferente (A), com unidade diferente (B), barra × metro com preço/m incoerente (C); avisa nome
  diferente do mesmo material (D, inclusive PBA DN × DE), sem preço e quantidade 0 (E), "pç" (F). Sai com código 1 se houver
  erro: é gate de `precificar-levantamento` e `montar-eap`. Validada: R05 = 24 erros (todos os da conferente + PPR e PBA);
  R06 = 0.
- **R44.3 — COMPLEMENTO DE REVISÃO NÃO PODE TRAZER OUTRA FONTE DE PREÇO.** As linhas erradas da R05 eram todas lançamentos
  de complemento (linhas "pç" do HS, tubos em metro da implantação, bloco de bombas sem preço) feitos com outra base e não
  unificados com a lista. Item que entra depois: procurar o material na lista ANTES de dar preço; se existe, herda unidade e
  preço.
- **R44.4 — NADA COM PREÇO VAZIO SEM MOTIVO ESCRITO NA LINHA.** Equipamento excluído pelo escopo fica com R$ 0 e o motivo
  na própria descrição (R06: soprador e inversor "na verba de equipamentos da ETE, exclusões item 1"); material sem preço é
  pesquisado; linha de quantidade 0 sai da lista. Item de valor alto sem preço (soprador 28,5 cv) é o primeiro que a
  conferente acha.
- **R44.5 — EDITAR A EAP SEM DESALINHAR O RATEIO.** O Item da Lista Global é ROW() e o mapa guarda o número FIXO: para tirar
  uma linha, apagar a ListRow da lista E a do mapa juntas, conferir antes que mapa!Item = linha − 4, renumerar o Item do mapa
  em bloco e atualizar textos que citam número de item (consideração "itens 541 a 554"). Fundir duas linhas só quando têm o
  mesmo Cód. EAP e o mesmo rateio; senão, mesma unidade e preço em linhas separadas. Excel por COM com cálculo manual durante
  a edição (senão RPC_E_CALL_REJECTED) e escrita em bloco; script PowerShell salvo com BOM UTF-8 (acentos nos nomes de aba)
  e `${var}` antes de ":" nas strings. Revisão R05 → R06 também DENTRO das fórmulas de subtítulo. Referência:
  `data/projects/obra-s/reports/eap-r06/` (`obrass_r06.ps1` edições + exclusões, `obrass_r06b/c.ps1`, log ANTES/DEPOIS).
- **R44.6 — PACOTE LIMPO TAMBÉM NA REVISÃO DE ARQUIVO JÁ ENTREGUE.** A R05 entregue ainda carregava o painel oculto do
  suplemento (xl/webextensions, erro 50). Rodar `scripts/xlsx_limpar_pacote.py` em TODA versão que sai, inclusive a R+1 de
  arquivo antigo.
- **R44.7 — ÍNDICE FORA DA FAIXA SE ABRE ATÉ A LINHA, NÃO SE JUSTIFICA "PELO PORTE".** No Obra D, dos 50 fora da
  faixa, 5 eram erro: regra do índice sem PE-RT (squad), telecom do tipo dividida por 24 em vez de 8 (ficha: aptos =
  8 × repetições), aço dos hidrantes somado no gás (o nome "PPCI e Gás" casava a regra de gás), abrigo de medidor de gás
  contado como hidrante (squad) e, de QUANTIDADE, a junção de entrada do ramal na prumada nunca contada pela topologia
  (+536 junções). Método: (1) listar as linhas que formam cada índice (`indices-levantamento.py` + `somar()`); (2) normalizar
  por m² (quadro de áreas da arquitetura) e pelo motor físico (pontos, vasos, redes, rota); (3) só então justificar, com número.
- **R44.8 — A DERIVAÇÃO NA PRUMADA NÃO APARECE NA PLANTA.** Topologia de planta só acha ramal que encosta no meio de outro
  trecho horizontal; a prumada é um ponto. Somar 1 junção por prumada por pavimento (Ø do rótulo × Ø típico do ramal; série
  pela legenda) — `obra-d/levantamento/r00/esg-aptos/work/juncoes_prumadas.py`.
- **R44.9 — DÚVIDA SÓ DEPOIS DE ESGOTAR O DESENHO.** D-ele-base-04 perguntou "que eletrocalha na prumada do 1º ao 2º, sem
  rótulo?" — a resposta estava na planta do intermediário: a prumada DESVIA ali, com trechos horizontais desenhados.
  Operador: *"tem que olhar isso nas plantas, entender o desvio e considerar os trechos horizontais… é óbvio"*. Antes de abrir
  dúvida sobre trecho sem rótulo: ler os pavimentos vizinhos (desvio, transição, mudança de shaft), os cortes e os detalhes; a
  dúvida só existe se o desenho, lido inteiro, não resolve. D-ele-entrada-05 voltou com "como está na planta baixa?": a
  planta é a fonte; o corte confirma.
- **R44.10 — UMA DÚVIDA POR ASSUNTO, COM A PREMISSA QUE ESTÁ DE FATO NA PLANILHA.** O QTA foi perguntado duas vezes
  (D-ele-entrada-01 "considerei 1 conjunto" e D-f2-07 "considerei 2 quadros") com premissas contraditórias, porque a decisão
  da fase de preços mudou a planilha e a dúvida da frente não foi atualizada; câmeras e interfones também saíram duas vezes
  (D-telecom-03 e D-f2-02). Operador: *"o que de fato está no levantamento?"*. Antes de publicar a página de dúvidas: fundir
  dúvidas do mesmo assunto entre frentes e fases, e reescrever a premissa vigente pelo que a planilha integrada contém
  (ler a planilha, não a dúvida original).
- **R44.11 — DÚVIDA COM O TRECHO EXATO NA FIGURA.** D-ele-alameda-01 ("trecho quadro → calha não desenhado") não foi
  entendida: a figura mostrava a calha e o eletroduto até a condensadora, não o trecho perguntado. A foto da dúvida destaca o
  trecho em questão (seta ou recorte do ponto A ao ponto B) e o texto diz "de onde a onde".

**Revisão do operador sobre a R03 (R04 do 2703, 06/11/2026: "se perdeu informação"; regra-mãe: o que o executivo do
cliente não tem não entra — prevalece o do cliente)**

- **R43.36 — A FOLHA DE PONTOS PREVALECE SOBRE A DE COMANDOS NO TIPO DE INTERRUPTOR; DIVERGÊNCIA VIRA REGISTRO, NÃO
  ESCOLHA SILENCIOSA.** No 2703, a F1 seguiu a folha 14 (paralelo) contra a folha 9 (simples) no BWC 02. A R04 revogou a
  decisão. Toda divergência entre folhas vai para a lista de dúvidas e para o memorial, com a decisão escrita.
- **R43.37 — CONFERÊNCIA 1 ANTES DE REDESENHAR: PLANTA DO CLIENTE × PROJETO, NOS DOIS SENTIDOS.**
  - Pontos: o que falta, o que sobra e o que foi removido e continua presente.
  - Tipo: o texto literal de cada etiqueta contra o símbolo desenhado.
  - Ponto criado pelo projetista (ex.: tomada do lavabo pela 9.5.2.2.1) só fica com o aceite do operador; senão sai,
    com o registro normativo no memorial.
  - No 2703: 0 faltas e 0 removidos presentes; o que se perdeu foi a REPRESENTAÇÃO (texto do original, conjuntos, 3
    erros de tipo).
- **R43.38 — CONJUNTO, TEXTO DO ORIGINAL E INFRA DO GRUPO.**
  - Caixas no mesmo ponto (ou empilhadas em alturas diferentes) viram UM conjunto: haste perpendicular à parede com
    os símbolos encadeados e "xN", com os itens tirados do texto literal da planta.
  - Todo ponto de parede leva o bloco de texto do original (situação, quantidade, tipo, caixa, altura), na cor da
    situação, colocado por último.
  - O eletroduto entre luminárias do mesmo grupo é DESENHADO, com marcas e conferência; não fica só no material.
- **R43.39 — REGEX DE ID ACEITA ALGARISMO.** `[A-Z]{2}-\d{2}` deixou 16 IDs (B2-xx, S2-xx) fora da leitura do tipo:
  duas tomadas de 20 A ficaram sem o círculo e uma foi para o material como 10 A. Usar `[A-Z0-9]{2}` e testar com um ID
  que tenha algarismo. Comentário colado no meio de uma linha de dicionário pode engolir as entradas seguintes: a trava
  de contagem (`assert n_tom`) pegou isso.

**Revisão do operador sobre a R04 (R05 do 2703, 06/11/2026: comandos da sala, ar definitivo, identidade)**

- **R43.40 — COMANDO EM PAR É POR GRUPO, NÃO POR CAIXA.** Um conjunto de paralelos pode fazer par com caixas diferentes
  (no 2703: C7 e C9 com o conjunto 2, C10 e C11 com o conjunto 3). Na F5, cada grupo PP lista as DUAS caixas do seu par.
  Ao mudar teclas de lugar, conferir o total de módulos por caixa: 4×2 comporta até 3; com 4 teclas, 4×4.
- **R43.41 — EQUIPAMENTO DEFINIDO APAGA O CENÁRIO.** Com a compra definida (pedido de venda), o candidato descartado sai
  de TODOS os documentos (nota de circuito, quadro, demanda, memorial, planilha) e a conferência procura o nome dele no
  PDF único (0 ocorrência). Multi-split: a corrente de projeto da condensadora é MCA ÷ 1,25; o cabo atende a MCA e o
  disjuntor fica entre Ib e o MOP da ficha; as evaporadoras são alimentadas pela condensadora (sem circuito no quadro),
  com registro no memorial.
- **R43.42 — CONFERÊNCIA DE TIPO POR CONJUNTO: LITERAL × DESENHO × MATERIAL.** Contar S, P, I, T10 e T20 no texto do
  original de todos os IDs do conjunto, nos itens desenhados e nos módulos da lista de material. Texto sem quantidade
  ("ponto elétrico", "rabicho", "cabo") é informativo. Achou no 2703: a tomada de 220 V das bancadas não era desenhada
  como símbolo próprio no conjunto.
- **R43.43 — IDENTIDADE DO EMISSOR SÓ QUANDO O OPERADOR DECIDE.** Carimbo, capa, assinatura e cabeçalho ficam neutros até
  o operador indicar empresa, RT, registro e logotipo; então tudo vem de `projeto-eletrica.json` (nunca fixo na
  ferramenta). O CADCraft não insere imagem: o logotipo entra no PDF depois da exportação, reduzido (≤ 900 px), pela
  moldura impressa (a impressão reduz e centraliza a folha). Sem reduzir, cada folha passou de 80 kB para 14 MB.
- **R43.44 — COTA A ≤ 3 CM DE OUTRA JÁ COTADA É A MESMA COTA.** Quadro sob a subida no teto: forçar uma segunda cota a
  0,6 mm da primeira gera paralelas encavaladas. Antes de forçar: as duas pontas da cadeia, o vizinho cotado da mesma
  parede, a ponta de cota colinear e, por fim, a cota compartilhada (registrada no log).

**Revisão final pedida pelo operador (R06 do 2703, 06/11/2026: "questione a clareza da planta")**

- **R43.45 — AFIRMAÇÃO DE ENTREGA É CONFERIDA POR SCRIPT, NÃO DECLARADA.** Na R05 a mensagem dizia "logotipo nas 7
  folhas"; nas três A1 ele estava fora do carimbo. A caixa do logotipo era estado GLOBAL e a folha A3 gerada depois a
  sobrescrevia. Regra: estado de folha mora no objeto da folha; e todo "está em X" da mensagem de entrega sai de uma
  conferência (`eletrica_conferir.conferir_logo`: posição da imagem × retângulo do carimbo, folha a folha).
- **R43.46 — TODO TRECHO MARCADO NA PLANTA PRINCIPAL; O DETALHE REPETE, NÃO SUBSTITUI.** Marca só no detalhe deixa, na
  planta, eletroduto "só em laranja". Conferência: 0 trecho sem bloco de marcas na planta e marcas do detalhe iguais às
  da planta.
- **R43.47 — AUDITORIA ELÉTRICA INDEPENDENTE DO ROTEADOR, COM DEFEITO PLANTADO.** Recalcular, pela árvore de derivações
  (QLG → caixas → ramais), os condutores de cada trecho a partir dos destinos (tomada, caixa de comando, ponto de luz,
  par de paralelos) e comparar com a F5; mais as regras de circuito (iluminação, cozinha/serviço, TUE > 10 A, 220 V
  2P, neutro do DR tipo A). Só vale se acusar defeitos plantados numa cópia da rede (5 de 5 no caso de teste). Achado
  real: o neutro do circuito 127 V do DR tipo A não era distinguido (agora N2 nas marcas e no anexo).
- **R43.48 — INTERLIGAÇÃO DE LUMINÁRIAS = ÁRVORE MÍNIMA EM SEGMENTOS RETOS.** Luminária a luminária, sem polígono em
  laço; grupo de uma luminária só não tem interligação (não criar trecho de comprimento zero, que a planta desenha como
  outra coisa).
- **R43.49 — LEGIBILIDADE SE MEDE ANTES DE PROMETER.** Junto ao símbolo, só o circuito (e a letra); quantidade e altura
  só no texto do original. Para cada regra de leitura (texto ≥ 2 mm, ≤ 3 linhas, chamada ≤ 10 mm sem cruzar
  eletroduto) o log conta quantos cumprem e quantos não. Quando os números não fecham numa folha, medir a alternativa
  (ex.: duas plantas) antes de propor.

**Planta elétrica em duas folhas (R07 do 2703, 06/11/2026, opção A do operador)**

- **R43.50 — PLANTA DE PONTOS E PLANTA DE ENFIAÇÃO.** Quando o texto do original e as marcas não cabem juntos em A1 1:25
  (medido: 18 de 46 blocos nas regras), separar em EL-01A (pontos, comandos, texto do original; eletroduto em traço leve,
  sem marcas) e EL-01B (eletrodutos, marcas, etiqueta T com o DN quando ≠ Ø20; sem o texto do original). Texto do
  original que não cabe sem cruzar eletroduto: área detalhada → balão para o detalhe 1:20; fora dela → "ver G1-n" junto
  ao ponto e lista na própria folha. No caso de teste: 30 de 46 nas regras, 0 cruzando eletroduto, 0 sobreposição.
- **R43.51 — O LOG DA FERRAMENTA NÃO É PROVA; O DXF É.** O log dizia "0 chamadas cruzando eletroduto" e o DXF tinha 4: o
  teste ignorava os primeiros 5 % da chamada, onde o ramal chega à caixa. Toda métrica de entrega tem uma conferência
  independente sobre o arquivo gerado (`conferir_chamadas_g1`, `conferir_referencias`, `conferir_logo`).
- **R43.52 — REFERÊNCIA CRUZADA CONFERIDA.** Toda folha citada existe, todo balão "DET. X" tem o detalhe X, todo "ver
  G1-n" tem a linha na lista, todo texto mandado ao detalhe está no detalhe.

**Padrão-ouro e replicabilidade (06/11/2026, depois da aprovação da R07: "esse a priori é o padrão")**

- **R43.53 — ENTRADA ANTES DE DESENHAR.** As 13 perguntas de `templates/entrada-projeto-eletrico.yaml` (cada uma nasceu de
  um retrabalho do 2703) são respondidas antes da F1. Item bloqueante "a confirmar" → a task para e devolve a lista.
- **R43.54 — NENHUMA ENTREGA COM PORTÃO VERMELHO.** `eletrica_pipeline.py` roda do zero e fecha com `eletrica_portoes.py`
  (P00–P17). O relatório vai junto da entrega; atenção (amarelo) vai para a mensagem.
- **R43.55 — PIPELINE DO ZERO PROVA A REPLICABILIDADE.** Rodado numa pasta nova só com os insumos do 2703, deu a R07 byte a
  byte (15 de 15 arquivos). Achou uma dependência escondida: a geolocalização lia saídas da F5/F6 de rodadas anteriores
  (corrigido: F6 antes da geolocalização; dados de desenho toleram rotas ainda não geradas).
- **R43.56 — MESMA ARQUITETURA, PONTOS LIDOS DO ZERO.** Apartamento irmão (2603 × 2703): a calibração se reaproveita
  por um deslocamento ajustado pelas paredes (`desloc_pt`), mas cada ponto é lido no executivo do cliente. Do 2703 vêm
  só as soluções aceitas pelo operador. Comparar os dois em pontos a mais, a menos, circuitos, carga e demanda
  (`revisao-R00/diferencas-*.md`).
- **R43.57 — LARGURAS DE TRAÇO SÃO DO ARQUIVO, NÃO DA SQUAD.** A linha de cota (2703: 0,15 pt; 2603: 0,12) e o texto da
  arquiteta (0,57 × 0,54) mudam de um arquivo para outro. Ficam em `projeto-eletrica.json` (`largura_cota_pt`,
  `largura_texto_pt`). Sem isso, a cota vira um blob gigante na geolocalização, e o texto vira "parede" e aparece na base.
- **R43.58 — FOLHAS 1:50 TÊM TRANSFORMAÇÃO PRÓPRIA.** As folhas de comandos, iluminação e forro do cliente (1:50) vão para
  o referencial da folha 9 por ×0,8333 mais uma translação ajustada pela sobreposição do preenchimento cinza das paredes
  (≥ 99 %), uma por folha.
- **R43.59 — SÍMBOLOS EMPILHADOS NA PERPENDICULAR DA PAREDE = UM CONJUNTO.** São alturas diferentes do mesmo ponto: não
  se separam em duas paredes. Um símbolo perto de um canto pode encaixar na face errada; confira a face pelo empilhamento.
- **R43.60 — TUE ACIMA DE 10 A NÃO DIVIDE CIRCUITO, NEM COM RESERVA SEM CARGA.** Uma tomada 220 V de reserva no circuito
  do forno foi reprovada pela auditoria (P13, NBR 5410 9.5.3.1) e ganhou circuito próprio. O que não tem lugar no papel
  vai para a lista (`g1_fora: "lista"`), nunca sem lugar.
- **R43.61 — DECISÃO DO RT SOBRE O EXECUTIVO REESCREVE O TEXTO DO DESENHO.** Quando o projetista altera o executivo (2603,
  L1: 4 I → 3 I + 1 P, porque a cadeia tem de ser paralelo–intermediário–paralelo), o texto desenhado é o que vai ser executado. O
  original fica no F1, e o memorial registra a alteração e o motivo. A unidade trocada do executivo ("H=30m") sai corrigida
  no desenho, com nota.
- **R43.62 — CHAMADA LONGA CONFUNDE MAIS QUE "VER G1-n".** Um bloco a mais de 25 mm do ponto acaba em outro cômodo e
  atravessa paredes. Vai para a lista. O bloco não fica sobre a linha de uma fita, tem folga dos outros blocos, e a chamada
  não atravessa outro bloco. Primeiro se colocam todos os que cabem a até 10 mm, depois os demais (`g1_clareza`). O texto de
  um ponto com várias caixas sai uma vez só.
- **R43.63 — ÁREA DENSA SEM DETALHE É ONDE A CHAMADA PASSA DO LIMITE.** As janelas dos detalhes 1:20 não se sobrepõem e
  cobrem as áreas densas inteiras. Ao mudar uma janela, confira de novo o P09b e o P10: o quadro do detalhe também ocupa
  espaço.

---

## Categoria 45 — Caixas por tipo de parede (concreto × drywall) a partir das camadas do PDF (Obra F Jardins, casas, 06/11/2026)

> Pedido: separar as caixas elétricas de 150 casas geminadas (4 modelos, 5 tipologias) em parede de concreto e drywall, com
> espera no teto para cada ponto em drywall. Implementação: `projects/obra-f/caixas-drywall/` (scripts, figuras F01–F06,
> entrega R01 + pasta Mapeamento).

- **R45.1 — O PDF DO CAD GUARDA AS CAMADAS: LER ANTES DE OLHAR.** `get_drawings()` traz `layer`: `04` = parede de concreto,
  `AR-DRY` = drywall, `EL-CXA-LUZ` = posição da caixa (⊠), `EL-PTO-*` = símbolos. Classificar parede por camada e confirmar por
  recorte; não por espessura de traço "no olho".
- **R45.2 — O ⊠ MARCA O PONTO EM PLANTA, NÃO A CAIXA.** Tomada (baixa) e interruptor (1,00 m) no mesmo ⊠ são duas placas; faltavam
  ⊠ em ~17 % das caixas. Contar caixa pelo símbolo; o ⊠ só confirma a posição na parede.
- **R45.3 — SUPERIOR DO SOBRADO NÃO ALINHA COM O TÉRREO.** O pavimento de cima avança sobre a térrea vizinha: partição própria
  por pavimento, conferida com régua de x na planta.
- **R45.4 — CASA REPETIDA SE CONFERE POR ALINHAMENTO, NÃO POR LEITURA NOVA.** Voto de deslocamento (e espelho) entre símbolos da
  mesma tipologia; transferir a curadoria da referência e exigir símbolo no destino (`assert`). Espelho pede tolerância maior
  (o glifo "S" não espelha).
- **R45.5 — SÍMBOLO DUPLICADO E SÍMBOLO DENTRO DE SÍMBOLO.** Havia tomadas 20A sobrepostas idênticas e um círculo 20A dentro de
  cada tomada à prova de respingos: removidos, todas as casas da mesma tipologia deram contagem igual. 10A × 20A pelo traço
  interno (meio-traço perpendicular = 20A), nunca pelo diâmetro.
- **R45.6 — DECISÕES DO OPERADOR QUE VIRAM PADRÃO DESTE TIPO DE PEDIDO.** Parede de escada = concreto; modelo sem drywall
  desenhado segue o padrão dos modelos que têm; mesma tipologia = mesmo número; nunca fração de caixa ("só número inteiro");
  uma espera de teto por placa, desenhada no mapeamento; item do projeto fora da lista "precisa entrar"; entrega-se o
  entendimento e a obra valida.
- **R45.7 — LISTA PRECIFICADA LIGADA A CÓPIA EM DOWNLOADS (reincidência do TAG).** 217 fórmulas `[398]` → `changelink` para a
  própria pasta (valores conferidos iguais antes), e `xlsx_limpar_pacote.py` (397 vínculos + 20.532 nomes de lixo). Conferir com
  `excel-conferir.ps1`: 0 erros, 0 vínculos.
- **R45.8 — POWERSHELL 5.1: `@(… | ConvertFrom-Json)` EMBRULHA O ARRAY NUM ELEMENTO SÓ** (a lista inteira caiu numa célula) e
  `'{0:N2}'` já sai em pt-BR (não trocar separadores). Iterar `foreach($r in $J.rows)`; AutoFit com WrapText encolhe linha de
  descrição: fixar a altura da vizinha.

## Categoria 46 — Validação das reengenharias do Obra D pelo operador (10/11/2026)

Origem: `data/projects/obra-d/reports/validacao/validacao-operador-2026-11-10.txt` (70 procede · 24 ajustar · 16 descartar · 5 dúvida).

- **R46.1 — "SUGESTÃO ADICIONAL" É UMA SEÇÃO PRÓPRIA, FORA DAS REENGENHARIAS CONSOLIDADAS.** O que depende de decisão de produto
  da Construtora C, de assumir responsabilidade (obra/Construtora C) ou de mudar algo já aprovado (CELESC) vai para "Sugestões adicionais com potencial
  de redução de custos", com o valor, mas fora do total consolidado. Ex.: medição por pavimento (o operador estima 15–20 % de economia
  sobre a solução de alimentadores), lojas em casco, válvulas do VRF, recarga veicular, grelha no box, descida pela armadura, transpasse.
- **R46.2 — NÃO PROPOR SEM EVIDÊNCIA DE PRODUTO.** "Equivalente nacional" genérico não é reengenharia: trazer o modelo, a ficha, a foto,
  o preço com fonte e o cálculo luminotécnico/técnico que sustenta a troca. Sem isso, vira sugestão de potencial de ganho.
- **R46.3 — QUEM PROPÕE A SOLUÇÃO SOMOS NÓS.** Não deixar "se a peça for X a economia zera": pesquisar o mercado, escolher a solução e
  provar que vale (ex.: septo da eletrocalha; portaria por aplicativo — custo da solução antes de propor tirar interfone).
- **R46.4 — VRF ≥ 8 HP É TRIFÁSICO E PRECISA DE NEUTRO** (placas de comando em 220 V). Não propor "C1 sem neutro". Mini-VRF monofásico
  220 V (F+N+T) só existe nas potências baixas; é decisão de equipamento/manual do proprietário, não de cabo.
- **R46.5 — PREFERÊNCIAS DO OPERADOR (não propor como RE consolidada):** SPDA com barra dedicada (descida pela armadura e transpasse
  amarrado só como sugestão com responsabilidade assumida); aço cobreado não (custo praticamente igual) — estudar fita de alumínio
  (maresia); irrigação sempre em sistema apartado (não tirar das colunas); curvar o PEX de gás não é simples (manter cotovelo);
  alto padrão: não trocar a base monocomando da ducha; kit do chuveiro/ducha todo em PEX (sem transição PPR); DPS no QMC fica;
  porta do abrigo com visor fica; CO₂ no gerador fica; desvio de shaft já revisado não se mexe.
- **R46.6 — CAVALETE/KIT: SAIR DO TÊ EM CPVC SÓ ATÉ O REGISTRO** e daí em PVC marrom soldável; registro e hidrômetro na bitola do
  hidrômetro (1" aptos; 3/4" lojas), luvas LR azuis nas pontas. Mostrar o levantamento do cavalete peça a peça.
- **R46.7 — DÚVIDA TÉCNICA NÃO É REENGENHARIA.** Bomba por Q×AMT, diâmetro uniforme de coluna, isolamento da Loja 04: vão para a análise
  crítica (085), com imagem. Sem ilustração "fica difícil de entender".
- **R46.8 — TODO CARD QUE MEXE EM OUTRA DISCIPLINA SOMA A ECONOMIA DELA** (desumidificador: elétrica + dreno; ventiladores: elétrica).
- **R46.9 — ESTUDO EM PÁGINA À PARTE TEM DE ABRIR NO VISOR.** Link relativo `target=_blank` para HTML anexo não abriu para o operador:
  abrir o estudo dentro da própria página (iframe em painel), testado.
- **R46.10 — DEFINIÇÕES DE ESCOPO VIRAM EXCLUSÃO COM VERBA OPCIONAL NA EAP** (câmeras, P-500, coifas, piscinas privativas, linha acústica
  com valor já levantado); interfone e central de aspiração entram; DC de "similar nacional" não é decisão da Construtora C (é sugestão).
- **R46.11 — ESCRITA:** "layout", não "leiaute".
- **R46.12 — LUVA DE TUBO DE ESGOTO/ASPIRAÇÃO: "1 POR BARRA DE 6 M" SÓ NOS RETOS LONGOS** (implantação, prumada, trechos > 6 m).
  Na distribuição (a "aranha" do banheiro), toda conexão tem um lado de ponta e precisa de luva para encaixar em outro tubo ou
  conexão: a contagem do desenho está certa. Não generalizar a regra da barra (2ª validação PM, 10/11/2026, LEV-SAN-01).
- **R46.13 — "FALTA NA TABELA" SÓ DEPOIS DE LER A TABELA INTEIRA.** O alerta da fonte da sauna (aprovado na 1ª rodada) caiu na R02:
  a fonte estava na tabela da LUM-PE-007 noutro bloco ("Massagem"). Antes de afirmar ausência, procurar o item por código em todos os
  blocos/ambientes da tabela e na planta (nota "fonte no forro").
- **R46.14 — AJUSTE POR CIMA DO CARD NÃO PODE APAGAR O QUE A VALIDAÇÃO MANDOU SOMAR.** O overlay da conferência fixava o valor dos
  desumidificadores e apagou a elétrica + dreno somados na 2ª rodada. Trava: valor do card = conta escrita no card (assert), e o overlay
  soma ao valor do módulo em vez de substituí-lo quando o módulo mudou depois.
- **R46.15 — ALTERNATIVAS: UM VENCEDOR GLOBAL, ESCOLHIDO DE PROPÓSITO, E VALORES LÍQUIDOS.** Grupo excludente com membros de status
  diferentes contava duas vezes; o vencedor é o de menor risco (marcar "principal"), não o maior; cada alternativa é líquida do que outra
  RE já conta (medição por pavimento líquida do PEAD). Comparação justa = pacotes (rota + PEAD).
- **R46.16 — PREÇO PELA FAMÍLIA CERTA.** Alimentador é cabo 0,6/1 kV; circuito é 450/750 V. Trocar a família errou o desconto do AP-808.
- **R46.17 — IMAGEM DE VALIDAÇÃO NÃO VAI AO CLIENTE SEM LIMPEZA.** Figuras da página interna têm texto embutido ("operador", "card",
  códigos RE/AL/085): o relatório usa cópias limpas (OCR/Read antes de usar).
- **R46.18 — FLUXO QUE FUNCIONOU (reengenharia sobre o levantamento pronto):** frentes isoladas → preços dos itens novos → conferência
  independente das maiores → cards (fonte única) → estudos completos das maiores → validação R1 → resposta R2 ("Para validar agora",
  nota do operador + resposta do conselho, destino por item) → relatório de reengenharias (consolidadas + sugestões) → análise crítica
  R+1 → planilhas R+1. Quantidade e preço reais da planilha tiram a incerteza do valor.
- **R46.19 — REVISÃO R+1 DO LEVANTAMENTO: A CONFIGURAÇÃO COPIADA DA REVISÃO ANTERIOR TEM DE APONTAR PARA A NOVA EM TODO CAMPO.**
  A `obra-integracao-r02.yaml` (cópia da R01) ainda lia `consideracoes_r01.json` e `cabos/linhas_r01.json`/`sobras_r01.json`: as planilhas
  R02 saíram com as considerações da R01 e foram copiadas para a obra (achado pela revisão independente do 085 R02). Trava: depois de copiar
  a configuração, `grep -n -i "r0<anterior>"` no arquivo tem de dar só comentários; e conferir na planilha gerada uma frase nova da revisão.

## Categoria 47 — Revisão de projeto elétrico entregue por exigência de fornecedor, com aditivo (Apto 2703, adega climatizada, 10/11/2026)

Origem: projeto de infra da Art des Caves → elétrico R08 e R09, Aditivo 02 (R00 → R02) e documento à projetista. Três rodadas no
mesmo dia; registro em `data/projects/reforma-cliente-a-2703/SESSAO-2026-11-10.md`.

- **R47.1 — ANTES DE POR UM ITEM NO ADITIVO, PROCURAR O MESMO OBJETO NO CONTRATO E NOS ADITIVOS ANTERIORES.** O operador pediu o dreno
  da adega no Aditivo 02; o Aditivo 01 já tinha "Ponto de dreno da adega" (item 9.7, R$ 250,00). Foi incluído como pedido, com o
  alerta no topo da resposta e na planilha interna; o operador mandou tirar. Trava: busca pelo objeto (dreno, adega, ponto) no
  orçamento e nos aditivos antes de compor; se já existe, perguntar "substitui ou complementa?" antes de emitir.
- **R47.2 — O AMBIENTE DO FORNECEDOR PODE TER OUTRO NOME NO EXECUTIVO.** A "adega" era o nicho "Bar" (prefixo BA), e o circuito 7
  ("TUE adega") já era a previsão do climatizador. Antes de criar circuito novo, cruzar o local do fornecedor com os ambientes e os
  circuitos existentes e dizer ao operador o que se sobrepõe; a decisão de manter os dois é dele.
- **R47.3 — "MAIS UM DISJUNTOR" EXIGE OLHAR O ARRANJO DO QUADRO.** Bipolar pede 2 módulos vizinhos; o quadro tinha 2 vagos separados.
  Solução de menor remanejamento com desequilíbrio < 10 %, e aviso explícito de que o quadro fica sem reserva.
- **R47.4 — "USA O INTERRUPTOR QUE JÁ ESTÁ ALI" EXIGE CONTAR OS MÓDULOS DA CAIXA.** O conjunto indicado (4 simples + 2 tomadas em 4×4)
  estava cheio. Sem lugar para tecla nova, o ponto entrou na tecla do ponto que ele substitui (o spot no mesmo lugar), marcado como
  interpretação minha, com a alternativa dita em uma linha.
- **R47.5 — DISJUNTOR QUE SÓ FECHA COM ELETRODUTO EXCLUSIVO É FRÁGIL NA OBRA.** C20 em 2,5 mm² dependia de fator de agrupamento 1,00; o
  operador preferiu C16 (vale também a 0,70). Padrão: propor de saída o disjuntor que protege o cabo nas duas condições e manter o
  eletroduto exclusivo só quando há outro motivo (aqui, não pôr um 4º circuito nos eletrodutos já entregues).
- **R47.6 — EXIGÊNCIA DE FORNECEDOR QUE MEXE NO EXECUTIVO DA ARQUITETURA VIRA DOCUMENTO PRÓPRIO.** "Remover pontos e spots no local":
  o elétrico mantém a folha de pontos e emite um documento curto à projetista — planta com os pontos numerados, tabela com o que
  definir em cada um e caixas manter/remover/mudar, e o efeito de cada resposta no elétrico (`reports/adega-projetista/`).
- **R47.7 — REVISÃO SOBRE PROJETO ENTREGUE: MUDAR SÓ O QUE FOI PEDIDO E PROVAR.** Cor própria para o escopo novo (`DESTAQUE`), numeração
  de trechos estável, geolocalização dos pontos antigos intocada; cópia dos JSON da revisão anterior em `revisao-R0N/` e diff de
  `f5_rotas.json`, material e quadro antes de entregar (R08 → R09: só o T103 e o disjuntor do 19 mudaram). Cada rodada de respostas do
  operador é uma revisão nova, e a pasta da anterior fica intacta.
- **R47.8 — CIRCUITO NO LIMITE: A CARGA NOVA ENTRA COMO PREMISSA DECLARADA.** A luz da adega a 100 VA estouraria o C10 do circuito 1;
  entrou como LED de até 20 W, escrito na nota da planta, no memorial e na lista de pendências (o operador confirmou).
- **R47.9 — ADITIVO: UNITÁRIO DO CONTRATO PRIMEIRO, INCLUSIVE PARA MATERIAL.** Ponto novo, conjuntos e até tubo e joelhos de dreno
  tinham unitário no orçamento; só o que não tem vai por preço de referência, em linha própria. Premissas comerciais (BDI, mão de obra
  sem unitário) em célula amarela na planilha interna e ditas na resposta. Custo de material sempre separado por adequação.
- **R47.10 — OPERADOR AUSENTE ("SÓ METER MARCHA"): SEGUIR COM PREMISSAS E FECHAR COM A LISTA DE DECISÕES.** As cinco pendências
  numeradas no fim da entrega voltaram respondidas item a item na rodada seguinte. Versões superadas de documento ficam na pasta da
  obra até o operador mandar apagar, e a resposta diz qual é a vigente.

## Categoria 48 — Proposta de comissionamento a partir do projeto do cliente e Padrão Visual v2 das propostas (Obra L2, TNK-202611-088 R00 → R01, 10/11/2026)

Origem: pedido de orçamento só de comissionamento de elétrica (Construtora C, 3 torres, 51 pranchas). R00 emitida e revista no mesmo dia pelo
operador. A R01 virou o padrão de design das propostas da Tecnnika (skill `mvc-proposta-tecnica`: `TEMPLATES/proposta_v2_referencia.py`,
`REFERENCE/design-system.md` seção "Padrão Visual v2", `EXAMPLES/06-comissionamento-obra-l2.md`). Arquivos da obra em
`data/projects/obra-l2/proposta/` (inventário, especificação da R00, geradores R00 e R01, PDFs).

- **R48.1 — PROPOSTA DE SERVIÇO COMEÇA PELO INVENTÁRIO DO PROJETO.** Antes de preço e prazo: texto das pranchas por `pdftotext -layout`
  (o pdfplumber estourou o tempo em prancha grande) e um inventário por agente — unidades, medidores, quadros e circuitos por torre,
  entrada, gerador/QTA, sistemas. No Obra L2: 33 apartamentos, 2 lojas, 37 medidores, cerca de 69 quadros e 740 circuitos. Esse
  inventário vira a página "em números" e a base dos dias de campo. As três perguntas ao operador antes de escrever: destinatário,
  quem executa os ensaios e como mobilizar.
- **R48.2 — ACHADO DA LEITURA DO PROJETO NÃO VAI NA PROPOSTA COMERCIAL.** A R00 trazia uma página com sete "pontos prioritários"
  (gerador abaixo da carga transferida, quadro de incêndio a jusante da geral, quadros sem DPS, torre sem unifilar, seletividade,
  queda de tensão), em tom neutro. O operador mandou tirar a seção inteira. Regra: o que a leitura do projeto revela dimensiona o
  escopo e fica na ficha interna (`INVENTARIO.md`); só entra na proposta se o operador pedir. Os ensaios correspondentes continuam
  na matriz de testes, porque são escopo e não crítica ao projeto.
- **R48.3 — DIAS DE CAMPO PELO VOLUME, NÃO PELO PAPEL DA TECNNIKA.** A R00 deu 6 dias à opção em que a instaladora executa e a
  Tecnnika acompanha, contra 9 na opção em que a Tecnnika executa; o operador achou curto. Acompanhar não é mais rápido que executar:
  o ritmo é de quem executa, os testes integrados (gerador e QTA, autonomia da emergência, bombas, elevadores, recarga) levam o
  mesmo tempo e a inspeção pré-funcional passa por todos os quadros. A R01 igualou os dias (3-3-2-1 = 9) e deixou a diferença em
  equipe, instrumentos, termografia e laudos. O dimensionamento aparece na proposta: quadros e circuitos em cada card de etapa.
- **R48.4 — RÉGUA DE PREÇO DE COMISSIONAMENTO (validada na R01; a do operador prevalece).** Opção acompanhamento: R$ 4.000 no 1º dia
  de cada ida + R$ 2.500 por dia adicional na mesma ida. Opção execução (engenheiro + técnico + instrumentos): R$ 5.500 + R$ 3.500.
  Planejamento R$ 3.500; relatório final R$ 3.000 (R$ 5.000 com laudos). Duas etapas na mesma ida: o 1º dia da segunda vira dia
  adicional. Resultado no Obra L2: R$ 35.000 e R$ 48.000 (a R00 tinha R$ 27.500 na primeira). Sinal de 20 % sobre a opção escolhida,
  saldo por etapa entregue em 15 DDL. Referência anterior: comissionamento de cinco disciplinas em uma semana a R$ 24.000.
- **R48.5 — VALOR DERIVADO, TRAVA TESTADA.** Dias por etapa e diárias em listas no topo do gerador; itens, totais, variantes, sinal
  e saldo calculados; um `assert` para cada número. Antes de entregar, provocar três erros (um dia, uma diária, o percentual do
  sinal) e ver o gerador parar sem produzir PDF. O validador confere a contagem de cada valor no texto, soma as linhas da tabela
  lida do PDF e proíbe os números da revisão anterior.
- **R48.6 — TIRAR UMA SEÇÃO É TIRAR TAMBÉM O QUE APONTA PARA ELA.** Além da página, saíram a frase da capa ("com os pontos
  prioritários já identificados") e, num card de responsabilidades da obra, "inclusive o diagrama unifilar da Torre C" — que era um
  dos sete pontos e não tinha a palavra "prioritário". Buscar pelo título, pelos termos e por cada item da seção removida.
- **R48.7 — REVISÃO DE PROPOSTA: GERADOR NOVO, EMISSÃO ANTERIOR INTACTA.** `gerar_088_R01.py` ao lado do R00; trava que recusa gravar
  arquivo terminado em `R00.pdf`; md5 do PDF anterior conferido antes e depois, no squad e na pasta da obra; PDF novo copiado só se
  não existir. `state.json` guarda o histórico das revisões e o `pipeline-comercial.md` a linha vigente.
- **R48.8 — PADRÃO VISUAL v2 DAS PROPOSTAS (decisão do operador: "esse passa a ser o padrão").** Mesmo sistema de cores, capa,
  cabeçalho e rodapé; cards arredondados com sombra leve; faixas recortadas no canto do card; rótulos em caixa-alta com espaçamento
  entre letras; seções numeradas; tabelas arredondadas com cabeçalho escuro; capa em degradê com losangos em marca-d'água (alpha
  0,24); caixa de valor total com sinal e saldo; condições comerciais em duas colunas; aceite com checkbox por opção. Toda proposta
  nova parte de `proposta_v2_referencia.py`.
- **R48.9 — CONFERIR EM IMAGEM, COM AMPLIAÇÃO.** Folha de contato para a visão geral e recortes a 170 dpi de etapas, valores e
  assinaturas. O gerador imprime a sobra de cada página até o limite inferior; página com mais de um quarto livre se resolve com
  respiro, não com conteúdo novo.
- **R48.10 — O QUE O SUBAGENTE ACRESCENTOU FORA DA ESPECIFICAÇÃO VAI DITO NA ENTREGA.** O agente que montou a R00 criou três cards
  de "responsabilidades da obra"; foi informado ao operador, que manteve.
- **R48.11 — E-MAIL DE ENVIO.** "Bom dia," ou "Boa tarde," (nunca "Olá"); anexo, como a proposta foi montada, as opções com o
  valor, a redução possível, abertura à negociação e interesse em fechar quando o operador pedir, validade e disponibilidade.
  Assinatura sem telefone inventado. Dizer ao operador qual revisão o e-mail pressupõe.
- **R48.12 — PENDÊNCIA QUE SEGUE ABERTA:** as pranchas trazem duas razões sociais (a incorporadora na implantação e a SPE do
  empreendimento nas torres). A proposta sai em nome de quem pediu o orçamento e a razão social contratante é confirmada antes do
  contrato.

## Categoria 49 — Correções do operador no Relatório de Reengenharias (Obra D, TNK-202611-087 R00 → R01, 11/11/2026)

Origem: 17 pontos apontados pelo operador na leitura da R00. A R01 está em `data/projects/obra-d/reports/relatorio-r01/`
(camada `conteudo/ajustes_r01.py` sobre o conteúdo da R00, `limpar_figuras_r01.py`, `validar.py` com as travas novas). Resultado:
34 → 31 reengenharias, R$ 442.481 → R$ 434.495, 117 → 107 páginas.

- **R49.1 — O RELATÓRIO FALA COM UMA EMPRESA, NÃO COM O OPERADOR.** Fora do texto ao cliente: data em que algo foi entregue, rodadas
  de validação, "levantamento R01", "planilha R01", "análise crítica TNK-…" dentro dos cartões e qualquer explicação de como o
  documento foi feito. A seção "Base de quantidades e preços" e a linha do tempo do método saíram inteiras. Quantidade se apresenta
  como "contagem no projeto"; preço, como estimativa.
- **R49.2 — NUNCA ESCREVER QUE ALGO FOI VALIDADO COM O CLIENTE.** A validação é entre o operador e a squad. A seção "Validação"
  ("validado em duas rodadas com a Construtora C") era falsa e saiu. Vale para qualquer afirmação sobre o que o cliente fez, disse ou aprovou.
- **R49.3 — RESUMO EXECUTIVO: UMA FRASE COM O NÚMERO E PRONTO.** Quem lê o resumo ainda não leu os cartões: nada de códigos de itens,
  alternativas excludentes ou "N sugestões sem estimativa" no parágrafo de abertura nem no quadro das sugestões.
- **R49.4 — NÃO HÁ COTAÇÃO EM CURSO.** Proibido "sob cotação", "deve ser cotado", "preço de varejo de tal data", "menor preço
  encontrado", "oferta pesquisada" e pergunta de preço no campo Para avançar. O valor é estimativa e ponto; faixa só fica se a causa
  estiver escrita no cartão.
- **R49.5 — PERGUNTA BURRA NÃO VAI AO CLIENTE.** Antes de pôr uma pergunta em Para avançar: a norma, o catálogo ou o próprio projeto
  respondem? Então conferir e afirmar. Sem conseguir conferir, o item sai (RE-PCI-08 saiu: classe do tubo roscado sem a IN do
  CBMSC em mãos). Caso que se resolveu conferindo: taxa de combinação de VRF — os fabricantes de referência do projeto admitem até
  130 %, logo 129 % atende e a pergunta "o fabricante admite?" saiu. Em Para avançar ficam só decisões de quem decide (Construtora C) e
  confirmações de quem detém o dado (memória de cálculo do projetista, aceite da concessionária).
- **R49.6 — NÃO AFIRMAR O QUE NÃO ESTÁ NO PROJETO.** "O contrapiso já recebe a tubulação de água e o cobre da climatização" não tinha
  prancha nenhuma por trás. Toda frase sobre o que existe na obra precisa de prancha citável; número de contagem interna ("174
  subidas") não vai ao texto quando o operador não o conferiu.
- **R49.7 — VALOR QUE O OPERADOR MANDA ADOTAR ENTRA SEM COMENTÁRIO.** "Considerar o máximo" = o cartão mostra esse valor como o
  valor, a proposta descreve a solução correspondente e a memória fecha nele; nada de "variante A/B", "adotado no total" ou
  "máximo". Padronização que não muda o custo se escreve "custo de material equivalente", sem memória de cálculo e sem "acréscimo".
  Ganho de outra disciplina que o operador manda incorporar entra na memória com a premissa escrita (PCI-06: 48 tomadas).
- **R49.8 — CARTÃO QUE NÃO CABE NA PÁGINA.** O gerador só tirava campos do cartão até sobrar dois; com muitos pontos de atenção o
  cartão passava do rodapé e o texto era cortado (RE-ELE-40). Agora os pontos de atenção saem do cartão quando preciso, o gerador
  recusa cartão maior que a página e o validador acusa qualquer palavra na faixa do rodapé (testado contra a R00: acusa a p. 25).
  E o remédio de verdade é texto curto: cartão com mais de cinco pontos de atenção está mal escrito.
- **R49.9 — FIGURA DESENHADA TAMBÉM É TEXTO AO CLIENTE.** Seis figuras da R00 tinham no desenho nome de loja, data de pesquisa,
  "(R01)", "sugestão do operador", "variante A/B", "links internos" e código de origem. Antes de gerar: OCR (tesseract) de todas as
  figuras do relatório com a mesma lista de termos proibidos do texto; legenda de figura entra na mesma guarda.
- **R49.10 — REVISÃO DE RELATÓRIO POR CAMADA.** O conteúdo da emissão anterior não é editado: um módulo de ajustes aplica remoções,
  trocas exatas (com contagem conferida) e reescritas, e termina com uma guarda de termos sobre todos os campos e legendas. O
  pacote de valores da revisão registra o que mudou e por quê; a R00 e o PDF anterior ficam com o md5 intacto.
- **R49.11 — FECHAMENTO DA R01 (respostas do operador, 11/11/2026).** (a) Nenhuma pergunta sobre norma vai ao projetista: nem
  "o projetista confirma que a IN … admite?", nem "artigo a confirmar pelo projetista"; o Para avançar pede o aceite ou a revisão
  do projeto, e a base cita a norma sem ressalva. (b) Premissa de quantidade entra na memória como conta, sem a frase "não
  desenhado no projeto" nem "não levantado". (c) O relatório não cita nenhum outro documento da Tecnnika, em lugar nenhum: nem no
  resumo ("levantamento R01"), nem nas considerações finais (remissão à análise crítica), nem nos próximos passos. Pranchas e
  memoriais do projeto continuam citados, porque são a evidência.
- **R49.12 — ANÁLISE CRÍTICA 085 R02 → R03 (comentários do operador no PDF, 11/11/2026).** (a) O documento não narra a própria
  revisão: saem o parágrafo "Esta é a revisão R0x…", a seção Histórico de Revisões e as tabelas do que mudou. (b) A seção "Como ler"
  é visual, como a apresentação das funções de um aplicativo: um cartão de exemplo redesenhado em corpo legível, cada parte com
  número e seta para a explicação, e o código e os selos em figura (`figs_como_ler.py` da pasta `analise-unica-r03`). (c) O recorte
  tem de mostrar o que a constatação afirma: recorte do manifold num item sobre o misturador e recortes em que os dois projetos
  coincidem num item de divergência foram apontados pelo operador; antes de anexar, ler o recorte e perguntar "isto prova a frase?".
  (d) Item que o operador considera claro no projeto ou fora da entrega da obra sai, e sai junto a linha de não levantado que
  dependia dele. (e) Comentários do operador em PDF se leem pelas anotações (pymupdf: tipo, texto e trecho marcado), e a resposta
  diz até que página ele comentou.

## Categoria 50 — Planilhas alteradas pelo operador, EAP R03 com visual novo e fechamento do Obra D (11/11/2026)

Origem: o operador editou as planilhas R02 na pasta da obra (aquecedores sem preço; duas colunas apagadas na elétrica) e pediu a EAP
atualizada, sem mexer nas planilhas, e com visual melhor. Pasta: `data/projects/obra-d/reports/eap-r03/` (PROGRESSO.md).
Entregas vigentes da obra: reengenharias 087 R01, análise crítica 085 R03, EAP R03 (R$ 5.222.592,01), planilhas R02 alteradas em 11/11.

- **R50.1 — ALTERAÇÃO DO OPERADOR SE LÊ CÉLULA A CÉLULA, E SE CONFERE O QUE FOI APAGADO.** `scripts/xlsx-diff-celulas.py NOSSA OPERADOR`
  mostra as células e as colunas ocultadas. Uma das duas colunas "do memorial descritivo" era a planta do reservatório inferior, com
  os três quadros das bombas (R$ 19.460). Dito ao operador antes de fechar a EAP, ele mandou restaurar. Regra: seguir a instrução,
  mas conferir na lista mestra o que cada coluna apagada é e avisar no ato se o que saiu é escopo real.
- **R50.2 — TÍTULO DA PRANCHA POR CÓDIGO EXATO.** A coluna EPM-ELE-PE-001 (ResInf) herdou o título da EPM-ELE-PE-001-MD porque a
  busca do título foi por prefixo. Pendente na origem (integrador do levantamento): busca por código exato e trava de "duas colunas
  de pranchas diferentes com o mesmo título na mesma aba". Na EAP, o título errado também jogava a prancha em Itens Globais.
- **R50.3 — PLANILHA DO OPERADOR É FONTE CONGELADA.** Copiar para `levantamento/r00/saida-operador-AAAA-MM-DD/` e ler os valores
  gravados pelo Excel (data_only); nunca regravar por cima sem ordem. Restauração pedida pelo operador se faz pelo Excel (COM), célula
  a célula, com cópia de segurança antes, checagem de arquivo aberto e o total conferido na saída.
- **R50.4 — ESCOPO TIRADO PELO OPERADOR VIRA VERBA OPCIONAL COM O VALOR PREENCHIDO.** Aquecedores de passagem sem preço = fora do
  fornecimento: saem do material, entram como verba opcional desligada com o valor de referência (R$ 219.096,12) e uma exclusão geral;
  a linha da EAP muda de nome para não prometer o que saiu ("Chaminés dos aquecedores").
- **R50.5 — EXCEL PELO POWERSHELL: QUATRO ARMADILHAS.** (a) função que devolve Range precisa de `return ,$rg` (senão o PowerShell
  devolve a lista de células e a atribuição de propriedade falha); (b) `Merge()` devolve valor: `[void]`; (c) o formato de número
  aplicado é o LOCAL (vírgula decimal): `NumberFormatLocal`; (d) todo script leva o filtro de mensagens (repetição de chamada
  rejeitada) e BOM. O passo de visual da EAP roda sobre uma cópia e repete uma vez. Rolar ou selecionar célula muda o congelamento
  gravado: reposicionar a janela no fim (a conferência exige a EAP abrindo em D10).
- **R50.6 — NÃO DEIXAR O OPERADOR ESPERANDO O QUE JÁ ESTÁ CONFERIDO.** A geração completa da EAP leva 13 minutos; duas falharam no
  último passo. O valor já estava conferido na primeira. Entregar o que está pronto e verificado, dizer o que falta, e separar passos
  longos de passos de acabamento para poder repetir só o acabamento. Tempo de geração se avisa antes de começar.
- **R50.7 — VISUAL DA EAP (padrão a partir da R03; SUBSTITUÍDA pela R65.13 em 09/12/2026 — o padrão de entrega é o Obra U R04).** Aba INÍCIO como painel (indicadores ligados por fórmula, três passos com atalho,
  valor por disciplina com barra, mapa das abas, legenda); faixa de título escura com selo da revisão e atalho "↩ Início" em todas
  as abas; cartões de indicadores; títulos de seção com filete; cabeçalho de tabela escuro; níveis da EAP com cor, recuo e linhas
  agrupadas (botões 1-2-3); cor de aba por função; impressão em paisagem com rodapé. Tudo em `ux_eap.ps1`, sem mover célula (as
  conferências usam endereços fixos).
- **R50.8 — E-MAIL DE ENTREGA DE LEVANTAMENTO.** Três anexos principais (reengenharias, análise crítica, EAP) e o resto no link; dois
  destaques (a análise crítica pede revisão dos projetos; as reengenharias pedem decisão); a entrega abre a segunda etapa, que
  depende de três retornos (respostas dos projetistas, decisão sobre as reengenharias, definições da Construtora C); o levantamento é a
  primeira versão e será afinado; disponibilidade para reuniões. Sem nome de destinatário ou link inventado.
- **R50.9 — FERRAMENTAS NOVAS DA SQUAD.** `scripts/pdf-comentarios.py` (comentários do operador num PDF, com a última página
  comentada), `scripts/xlsx-diff-celulas.py` (o que mudou numa planilha) e `scripts/figuras-termos-ocr.py` (termos internos dentro
  das figuras; rodar antes de todo relatório ao cliente).

## Categoria 51 — Ciclo completo de retrofit de quadro com fabricante terceiro (Obra N, out–nov/2026)

> Origem: retrofit do quadro de força dos elevadores do Condomínio Obra N. Proposta TNK-202609-068 R01 → especificação
> ao fabricante TNK-202610-073 → cotação da Mega Amper (R$ 11.587,51) → negociação (alvo de R$ 9.300) → instalação →
> relatório de entrega TNK-202611-089 (6 p.) → ART → e-mail ao condomínio. Padrão-ouro do fluxo "quadro montado por
> terceiro, faturado direto ao cliente". Gerador da entrega: `projects/obra-n/reports/retrofit-quadro-elevadores/entrega/gerar_entrega.py`.

- **R51.1 — PREÇO DO MONTADOR NA PROPOSTA: MARGEM DE FABRICANTE, NÃO 20 % SOBRE VAREJO.** A R01 orçou o quadro montado com
  preço de loja + 20 % + 10 h de montagem e deu R$ 7.830; o preço justo, pelo método `precificar-quadro`
  (material × 0,90 + montagem + ensaio + engenharia, × 1,35), deu cerca de R$ 9.300. Ao orçar quadro de terceiro, usar
  `precos-quadros-referencia.yaml` com `margem_fabricante` (0,25 a 0,50) e refazer a conta quando a especificação mudar depois
  da proposta (a caixa moldada de 50 kA no lugar do minidisjuntor somou cerca de R$ 800).
- **R51.2 — PROPOSTA DE FABRICANTE: CONFERIR ITEM A ITEM CONTRA A ESPECIFICAÇÃO ANTES DE DISCUTIR PREÇO.** A da Mega Amper tinha
  1 SDM630 em vez de 2, um barramento trifásico que o projeto não tem, relé WEG com detecção de neutro (num circuito sem neutro,
  o relé desarma) no lugar do Altronic, minidisjuntor de 6 A no lugar do de 2 A e DDR de marca desconhecida. Faltavam
  cadeados, bornes, pente e relatório de ensaio. Sem preço aberto por item, validade de 10 dias e IPI "a acrescentar".
  A resposta segue um padrão: pedir o preço aberto, listar as correções, perguntar o que falta e dar um alvo de preço.
  Na mensagem ao fornecedor, não citar o valor dele nem dizer que está "acima do mercado"; o alvo e o pedido de abertura já dizem isso.
- **R51.3 — PREÇO DE MERCADO PELA API VTEX DOS DISTRIBUIDORES.** `GET https://{loja}/api/catalog_system/pub/products/search?ft=`
  (Andra, Dimensional, Telhanorte, Obramax, Copafer) resolve em minutos o que a busca na web não acha (ela é dos EUA e não traz
  preço em reais). Exemplos: GoPact G12F3F50 com 50 kA em 220 V a R$ 441–458; Altronic SST20 a R$ 235; kit de barramento de 100 A
  a R$ 186–392. Dimensional infla ABB e Siemens (DDR por R$ 3.000): usar como teto, nunca como mediana. O 50 kA não encarece a
  caixa moldada (a de 25 kA custa quase o mesmo).
- **R51.4 — ENTREGA DESCREVE O QUE FOI INSTALADO, NÃO O QUE FOI ESPECIFICADO.** As fotos mostraram medidores JNG JD30-L03, só kWh,
  no lugar dos SDM630. O relatório diz apenas "medidor de energia", sem prometer tensão, corrente ou FP. A troca vai ao
  operador. O mesmo vale para o bloqueio: um disjuntor tinha trava fixa e o outro um bloqueio portátil, então o texto ficou
  "apto ao bloqueio por cadeado". Abrir e recortar as fotos antes de afirmar (R28.1), e não citar ajuste que não se conhece
  (os retardos do relé ficaram sem número).
- **R51.5 — ESTRUTURA DO RELATÓRIO DE ENTREGA (UX), A REPETIR.** (1) capa com a foto real do quadro; (2) cartões de status:
  pronto em verde, pendente em dourado, mais uma faixa "Próximo passo" logo abaixo; (3) verificações na energização, só com
  o que há evidência; (4) foto anotada com marcadores numerados em CSS sobre o recorte, em coordenadas da foto original,
  com legenda ao lado; (5) caminho da energia e faixa de ajuste em barra (zona liberada entre os limites, nominal marcada);
  (6) leitura inicial dos medidores; (7) orientação ao terceiro, com diagrama SVG desenhado para ele, tabela de contatos,
  aviso para conferir os bornes com multímetro e passo a passo com teste de atuação; (8) responsável técnico e termo de
  recebimento. Comparar a faixa ajustada com o PRODIST antes de afirmar: 240 V passa do limite superior, então não chamar a
  faixa de "adequada da distribuidora".
- **R51.6 — PADRÃO PREMIUM = CHASSI DA TNK-202609-068 IMPORTADO + `empresap-pdf/paginate.mjs`.** `import gerar_premium as GP`
  (CSS, `img`, `logo`, `b64`, `fig`, `FONTS`) e só um CSS próprio por cima. Armadilhas que custaram rodada: um nome de classe
  novo que colide com o do chassi (`.tk` dos ticks sobrepôs os logos da capa; renomear para `.tick`); um seletor de descendente
  que pega o span do marcador (`ol span` apagou os números; usar `li div span`). No SVG, o elemento desenhado depois cobre o
  anterior (o cabo some atrás do painel escuro; desenhá-lo por último) e a seta precisa de cor visível sobre o fundo. Para tirar
  o vão da página, reordenar as seções; não usar `quebra`. O `--check` do paginador falha à toa (nome do PNG com zero à esquerda);
  conferir por `pdftoppm` página a página.
- **R51.7 — ART DO RETROFIT: UMA ART DE OBRA OU SERVIÇO COM PROJETO E EXECUÇÃO.** A empresa é a que fatura a parte técnica (Empresa P na
  R01) e o valor é só o do contrato técnico: o quadro, faturado direto pelo fabricante, fica fora. A fabricação fica com o
  fabricante e a interligação ao comando com a conservadora. A descrição cita a proposta, a especificação e o relatório de
  entrega. O número da ART volta ao relatório numa R01.
- **R51.8 — E-MAIL DE ENCERRAMENTO AO CLIENTE.** Uma frase de conclusão; os anexos numerados, cada um com uma linha dizendo o que é
  (relatório de entrega, ART, NF da empresa, NF e boleto do fabricante com faturamento direto); a próxima etapa do terceiro
  (encaminhar o relatório à conservadora); o pedido de assinatura do termo de recebimento; e a disponibilidade. Os campos
  desconhecidos ficam entre colchetes para o operador preencher.

## Categoria 52 — Proposta emitida pela Empresa P sobre o Padrão Visual v2 (Obra L2, PRG-202611-010 R00, 13/11/2026)

- **R52.1 — "MESMO CONTEÚDO, OUTRA EMPRESA" SE PROVA POR COMPARAÇÃO.** O gerador novo nasce por transformação do anterior
  (`entre`/`sub` com contagem), que fica intacto. Depois, comparar as palavras de cada página dos dois PDFs (`Counter`), trocando
  só o nome da empresa, o código e o e-mail. Diferença aceita: marca, assinaturas e dados cadastrais.
- **R52.2 — IDENTIDADE EMPRESA P EM REPORTLAB.** Tokens de `workspace/businesses/empresap/design-system/empresap-tokens.css` (azul
  #1A1A2E, laranja #E8600A, sem lime). Inter e JetBrains Mono (códigos e valores) instanciadas com fontTools das variáveis em
  `~/.local/share/fonts`; corpo a 96 % mantém a mancha do layout. Logo em `mvc-relatorio-tecnico/ASSETS/empresap_logo_branco.png`,
  ancorado pelo centro (é baixo e largo). Círculos discretos de acento no lugar dos losangos. Numeração `PRG-AAAAMM-NNN`.
- **R52.3 — DUAS TTF COM O MESMO NOME POSTSCRIPT SE SOBRESCREVEM NO REPORTLAB.** O negrito sai igual ao regular, sem erro. Dar
  nome único a cada instância (name IDs 1, 2, 3, 4 e 6) e conferir com `pdffonts` e no render.
- **R52.4 — DADOS CADASTRAIS DA EMPRESA P SAEM DE `Workspace - EMPRESA P/Dados Cadastrais`.** Cartão CNPJ, cadastro municipal (CCM) e
  certidão da JUCESP. Vão no cartão da contratada: razão social, CNPJ, inscrição municipal e endereço. O e-mail e o telefone
  do cartão são da contabilidade: não usar. O segundo signatário das propostas Tecnnika não é sócio da Empresa P: sai.
- **R52.5 — AVISAR O OPERADOR DE DOIS PONTOS DO CONTRATO SOCIAL.** A administração é de uma única sócia (o operador assina a
  proposta como "Sócio"; o contrato pede a administradora ou procuração). O objeto social não inclui engenharia: dizer isso
  sempre que a proposta Empresa P tiver ART ou serviço de engenharia. A certidão registra arquivamentos posteriores não lidos.
- **R52.6 — VALIDADOR.** `validar_proposta.py` aceita `--email` e `--assinaturas` para proposta de outra empresa do grupo.
- **R52.7 — CONTRATADA + SUBCONTRATADA NA MESMA PROPOSTA (PRG-202611-010 R01).** Par de logos pelo centro vertical, com filete
  (contratada primeiro). Tabela "Nota fiscal emitida por" com razão social e CNPJ de cada emissora, serviço e valor, somando o
  total; na forma de pagamento, quanto cada empresa fatura em cada parcela. A composição do investimento não muda.

## Categoria 53 — Revisão R+1 de levantamento gerado pela squad (Construtora V Obra A, pacote de nov/2026, 13–14/11/2026)

Contexto: pacote reemitido com 104 pranchas; diagnóstico em página com recorte e recomendação por decisão (20 decisões,
respondidas numa passada); R+1 das 4 planilhas precificadas + memorial de cabos + EAP + análise consolidada R01.

- **R53.1 — REGRESSÃO ANTES DA R+1.** Planilha gerada pela squad: regenerar a Rn com os mesmos geradores e comparar célula a
  célula com a entregue ANTES de mexer em item. No Obra A apareceram dois ajustes feitos fora do gerador (aba-ponte do
  hidrossanitário tirada da Água Fria; aba "Cabos · Parcial" renomeada na elétrica) e um total desatualizado no state.json
  (PPCI 287.677,20 anotado × 288.000,00 real). Repetir os ajustes pelo Excel (ops `delete_sheet`/`rename_sheet`).
- **R53.2 — CONVENÇÃO DO TRECHO DE CABO (R40.8, reincidência).** O memorial R02 entregue somava as 3 fases no trecho da
  prumada e o gerador multiplicava de novo: R$ 88.516,00 a mais. Trava agora no `build_cabos_obraa.py`: alimentador de
  prumada/pavimento com trecho de fase ≠ trecho de neutro para o processo. Defeito herdado vai ao cliente separado da
  mudança de projeto (memorial "R02 corrigido" gerado só para medir a correção).
- **R53.3 — R+1 POR CÓPIA DE TRABALHO.** `levantamento-r1/` (integracao, precos, itens.json de cada frente) com aplicador
  determinístico (aplicar_r1.py → complementos_r1.py, nessa ordem; o aplicador recopia o original a cada rodada). O original
  continua regenerando a Rn. Conferência: Σ itens R+1 − Σ itens Rn por descrição = Σ do registro (0 sem explicação).
- **R53.4 — DUAS LEITURAS DA MESMA LINHA.** Leituras de trechos diferentes, ambas sobre o valor original, somam como delta;
  só encadeiam quando a segunda parte do valor da primeira.
- **R53.5 — INCLUIR REDE QUE OUTRO LEVANTAMENTO JÁ CONTA.** Pluvial da implantação (sanitário) × drenagem: entra só o que a
  drenagem não conta; a sobreposição se prova por contagem igual (21 CAG = 21 caixas grelha da drenagem). Ajustar a exclusão
  e a verba da EAP do mesmo item para não somar duas vezes (reservatório inferior: item sem preço + verba só de base).
- **R53.6 — "TUDO PELO ESQUEMA".** Trocar diâmetro vale para tubo E conexões do mesmo papel (saídas, coletor, limpeza,
  barrilete); fazer pela função descrita na explicação do item, nunca por substituição em massa do texto.
- **R53.7 — SEÇÃO NOVA NÃO CABE NO PAINEL.** A consolidada da Água Fria tem seções fixas: item novo entra numa seção existente
  e o nome do item carrega a origem (ex.: "(água de reúso)").
- **R53.8 — MOTOR DO PDF COLORE A ÚLTIMA COLUNA "SITUAÇÃO".** Qualquer "não" pinta de vermelho. Em tabela de situação com texto,
  a situação não fica na última coluna; rótulos curtos (atendido, parcial, pendente).
- **R53.9 — GERADOR DA EAP LIA LINHAS FIXAS DO MEMORIAL DE CABOS.** Varredura pela coluna B e pelo "TOTAL GERAL" (eap-r01).

## Categoria 54 — Nome padronizado das planilhas de levantamento entregues (Construtora V Obra A R+1, 14/11/2026)

Contexto: a pasta de entrega do Obra A tinha quatro formatos de nome, herdados das bases de obras anteriores ("Memorial -
Levantamento - …", "Memorial - Levantamento de Cabos - {obra} - Elétrica - Rxx", "Planilha de Levantamento (Cliente) - …
(PPCI) - …"). Decisão do operador: um nome só em toda entrega, guardado como regra da squad.

- **R54.1 — NOME DE ENTREGA: `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx`.** Vale para toda planilha de levantamento que
  vai ao cliente (quantitativo, precificada, memorial de cabos). Disciplina no nome:

  | Planilha | Disciplina no nome |
  |---|---|
  | Esgoto, pluvial e drenagem | Hidrossanitário |
  | Água fria (e quente, se houver) | Água Fria |
  | Telecom, elétrica e SPDA (ou SDAI, conforme o escopo) | Telecom, Elétrica e SPDA |
  | Memorial de cabos por circuito | Cabos Elétricos |
  | Hidrantes e gás | Hidrantes e Gás |
  | Climatização | Climatização |

  Obra = o nome usado nos demais documentos da entrega (ex.: "Construtora V Obra A"). Revisão em dois dígitos, seguindo a numeração
  da planilha mesmo quando o nome muda (Telecom R04 → R05). Proibido: prefixo "Memorial - " ou "Planilha de Levantamento
  (Cliente)", sigla entre parênteses ("(PPCI)"), disciplina depois da obra ("- Elétrica - Rxx"), "Final Cliente" e data.
  Disciplina fora da tabela: nome curto do escopo, no mesmo formato (ex.: "Caixas de Esgoto e Pluvial").
- **R54.2 — NOME CURTO NAS REFERÊNCIAS: `Levantamento {Disciplina} Rxx`.** É o que vai na Ref. Origem da EAP, no e-mail e nos
  documentos que citam a planilha (ex.: "Levantamento Cabos Elétricos R03 · Lista de Compra!M12"). O título interno da
  planilha (ex.: "Memorial de Levantamento de Cabos" no painel) pode continuar; o cliente procura pelo nome do arquivo.
- **R54.3 — O GERADOR GRAVA O NOME DE ENTREGA.** O nome sai do gerador da planilha (gerar_precificada, finalizadores da R+1) e do
  dados.py da EAP, nunca de um `mv` manual na pasta da obra. Base do operador com outro nome é lida pelo nome dela e
  entregue com o padrão. Revisões já entregues mantêm o nome com que saíram (não renomear o que o cliente já recebeu); na
  primeira entrega com o nome novo, o e-mail avisa quais planilhas mudaram de nome.
- Aplicação no Obra A: Telecom R05, Cabos R03 e Hidrantes e Gás R04 renomeadas; EAP R01 regerada só com a Ref. Origem
  (222 células da LISTA GLOBAL + 2 comentários de fonte), valores iguais e "EAP confere".

## Categoria 55 — Fechamento e entrega da revisão R+1: coerência entre documentos e e-mail (Construtora V Obra A, 14/11/2026)

Contexto: depois das planilhas R+1, da EAP R01 e da análise consolidada R01, o operador conferiu os documentos entre si e
pediu ajustes até o envio. Fechou com "o trabalho ficou excelente, esse é o padrão" — a revisão do Obra A (Categorias 53–55)
é a implementação de referência de `*revisar-levantamento` quando o levantamento foi gerado pela squad.

- **R55.1 — TODA DIVERGÊNCIA DO COMPARATIVO TEM ACHADO NA ANÁLISE CONSOLIDADA.** Origem: a seção 8 do comparativo
  (TNK-202611-090) listava 17 divergências e a análise R01 (TNK-202610-081) só tratava 13 — o operador achou. Regra: a
  análise consolidada traz uma tabela "divergência no comparativo → achado neste documento" e o gerador tem trava
  (`assert` de que a lista é 01..N e todo código existe). Item que a análise trata mas o comparativo não lista vem em
  linha à parte com a origem (ex.: "Seção 6 → RV-15"). Conferir também o caminho inverso antes de entregar.
- **R55.2 — DECISÃO DO OPERADOR QUE RESOLVE POR LEITURA SAI DA LISTA DE DIVERGÊNCIAS.** D17 ("não precisa apontar ao
  projetista; não contar duas vezes"): a segunda linha de gás no corredor deixou a seção 8 (classe "Divergência de
  projeto" → "Passa a ter informação"), a prancha passou de "A confirmar" para "Não altera", a seção da disciplina explica
  a leitura e a análise registra o achado sem pedido. Os documentos dizem a mesma coisa; prova por varredura do termo
  antigo ("duplicidade": 0 nos dois PDFs). Renumerar a seção e ajustar a tabela de correspondência (R55.1).
- **R55.3 — DOCUMENTO QUE VAI AO PROJETISTA NÃO TEM "PRÓXIMOS PASSOS".** Revisar planilhas, EAP e análise é plano interno;
  o operador mandou tirar a seção do comparativo ("serve mais para nós"). O fechamento do comparativo é a lista de
  divergências e a relação das pranchas.
- **R55.4 — SUBSTITUIR ARQUIVO NA PASTA DA OBRA.** Quando o operador pede para atualizar no lugar ("atualiza ele mesmo aí
  nessa pasta"): (1) cópia da versão que está lá no scratchpad; (2) copiar e conferir md5 gerado = obra; (3) a mesma peça
  em outra pasta da obra (ex.: `5-Revisão de Projetos` e `Entrega Construtora C`) é atualizada junto — duas versões com o mesmo nome
  é armadilha; (4) arquivo aberto (PDF-XChange, `~$` do Excel) recusa a cópia: não forçar, achar o programa pelo título da
  janela (`Get-Process … MainWindowTitle`), avisar e repetir quando fechar.
- **R55.5 — E-MAIL NO OUTLOOK NOVO PELA ÁREA DE TRANSFERÊNCIA.** O Outlook do operador é o novo (`olk.exe`): sem COM.
  Atualizar o rascunho pelo Graph troca o corpo inteiro, apaga as imagens da assinatura (inline, fora da allowlist do
  conector) e conflita com a janela aberta. Padrão: ler o rascunho pelo conector (destinatários, saudação com menções,
  anexos) e rodar `scripts/email-para-outlook.py EMAIL.md` — corpo em CF_HTML com offsets em bytes UTF-8, posto na área de
  transferência por .NET DataObject + MemoryStream (PowerShell -STA) e conferido byte a byte pelo Win32; o operador cola
  com Ctrl+V abaixo da saudação e a assinatura fica a dele. O assunto vai na resposta, para ele colar.
- **R55.6 — CONFERIR O RASCUNHO REAL ANTES DE MONTAR O TEXTO.** O rascunho do Obra A ia para os contatos do cliente
  (Roger em cópia, Anderson em cópia oculta), não para o Filipe do texto-base: o corpo colado não cita nome. Anexos: o
  tamanho que o Graph informa tem 366–500 bytes a mais que o arquivo (metadados); bater pelo tamanho e, quando duas versões
  diferem por poucos bytes (081 R01: 77 bytes), ler o anexo e procurar a marca da versão ("As 16 divergências"). Pasta do
  link: listar no Drive e comparar nome e tamanho com a pasta da obra; visibilidade "UNLISTED" = abre para quem tem o link.
- **R55.7 — E-MAIL DE ENTREGA DA REVISÃO.** Logo depois da abertura, "Todos os documentos estão nesta pasta: {link}". Antes
  do "Fico à disposição", o fechamento: além das definições de projeto pendentes, verificar as reengenharias do Relatório
  de Reengenharias ({código}) e dizer quais serão incorporadas, porque as aceitas também entram no levantamento; "ficamos no
  aguardo dessas respostas para seguir com a atualização do levantamento e do orçamento". Correção de erro herdado vai
  separada do efeito da revisão, com pedido de desculpas (R53.2).
- **R55.8 — CONFERIR PLANILHA REGERADA PELO TEXTO DA FÓRMULA.** O openpyxl devolve fórmula de matriz como objeto
  `ArrayFormula`; comparada como objeto, toda fórmula de matriz sai "diferente" (EAP R01: 1.019 falsas × 222 reais, todas na
  Ref. Origem). Comparar `.text` e `.ref`: `scripts/xlsx-diff-celulas.py A B --formulas`.
- **R55.9 — DETALHES QUE CUSTARAM RODADA NA R+1.** (a) Importar módulo com efeito colateral (o `montar.py` do diagnóstico
  republica a página) → copiar a função, não importar. (b) Aba de registro escrita pelo Excel sai em retrato e cortada →
  `write_table` já põe paisagem, uma página de largura e título repetido. (c) Comparativo de metros Rn × Rn+1 se calcula
  pela MESMA regra do gerador (reimplementar deu 2,7 m de diferença). (d) Descrição nova na R+1 precisa de família na EAP
  (regex): rodar a EAP logo depois das planilhas pega o `KeyError` antes da entrega.

## Categoria 56 — Levantamento multidisciplinar com Projeto Legal, equalização com o projetista e coordenação de muitas frentes (Obra U Construtora C, 16–18/11/2026)

- **R56.1 — MENSAGEM A AGENTE EM EXECUÇÃO CHEGA ATRASADA E FORA DE ORDEM.** Cinco frentes deixaram de processar decisões
  enviadas durante a execução (gas-int, spk, pci-ef, pci-cd, pci-sub). Outra frente oscilou três vezes na mesma fronteira do
  gás, porque leu mensagens antigas depois das novas. Regras:
  - (a) Fronteira e regra única entram no BRIEF ANTES de lançar a frente, nunca por mensagem.
  - (b) Para mudar algo, mande UMA mensagem autossuficiente com "ignore as anteriores sobre X" e peça confirmação de 1 linha.
  - (c) Nunca troque uma fronteira já aplicada no arquivo de uma frente: mantenha a que está no arquivo e mande a outra frente
    completar.
  - (d) Antes de integrar, confira por script, no itens.json de cada frente, que cada trecho de fronteira aparece em UMA só
    frente.
- **R56.2 — "NÃO DESENHADO" PODE ESTAR NO OUTRO PROJETO.** O operador mandou estimar o gás das unidades e os bicos de sprinkler
  porque o pré-executivo não os desenhava. O Projeto Legal, que chegou depois, desenha os dois: rede multicamada por unidade,
  cavalete peça a peça e 743 bicos. Antes de estimar, abra todas as emissões disponíveis. Se uma delas desenha, conte pelo
  desenho e avise o operador de que a premissa dele mudou por fato novo.
- **R56.3 — ESCALA IMPRESSA ≠ CARIMBO.** No mesmo jogo de folhas: PCI Torre E ≈ 1:80 com carimbo 1:100; SPK ≈ 1:80 com carimbos
  "1:75" e "1:50"; implantação ≈ 1:295 com carimbo 1:200. Prove a escala em CADA folha por cota escrita, abrigo ou porta, ou por
  razão com outra emissão já provada.
- **R56.4 — FOLHAS COPIADAS E TÍTULOS DESLOCADOS NO PROJETO LEGAL.** Folha "4º" que é o pavimento cobertura, folha "2º" que é
  cópia do mezanino, metade de setor repetida em duas folhas. O pavimento real sai da cota N.A. e dos rótulos ("APTO FINAL"),
  nunca do título. Cópia conta uma vez só.
- **R56.5 — CABO DO LAÇO DE ALARME PELA TOPOLOGIA.** Trecho em ramal sem saída conta 2 passagens; trecho em anel, ou com retorno
  desenhado por outro caminho, conta 1; some 0,30 m por dispositivo. Três frentes usaram três critérios até a regra única. A
  classe A pede retorno por caminho distinto: quando o projeto não desenha, isso vira cartão.
- **R56.6 — PLANTA PREVALECE SOBRE O ESQUEMA VERTICAL** em quantidade, inclusive no que só o esquema desenha (anel no topo,
  interligação, retorno): não entra e vira cartão. Vale uniforme em todas as frentes.
- **R56.7 — EQUALIZAÇÃO COM A LISTA DO PROJETISTA ACHA ERRO DE LEITURA POR COR.** A água quente desenhada exatamente sob a
  fria deixou a quente C/D 28–31 % abaixo da lista. A medição pela luminância (a fria sozinha tem brilho ~240; com a quente
  embaixo, 120–180) recuperou +830 m e +637 m. Também apareceram: registro escondido atrás de tubos no isométrico, ralo linear
  desenhado e não lançado, junção em toda ligação à coluna (regra da frente, não desenho) e trecho estimado que já estava
  desenhado em outra folha (SPDA). A lista é referência: toda correção se prova no desenho.
- **R56.8 — FRONTEIRA DE EQUIPAMENTO NAS ÁREAS COMUNS.** Blocos de emergência dentro das cabinas de elevador não entram:
  fornecimento do elevador, vira cartão. Recalque e PCI da central de gás contam pela folha em que estão desenhados (torre),
  com local Implantação quando a decisão do operador manda.
- **R56.9 — ELÉTRICA: QUATRO ERROS DE MOTOR ACHADOS POR COMPARAÇÃO ENTRE TORRES** (16–18/11):
  - Terra da iluminação é compartilhado: só entra condutor terra no trecho que leva neutro de iluminação sem terra de nenhum
    circuito. Trecho de interruptor (F + R) nunca leva terra (decisão do operador).
  - O retorno (comando → luz) também corre no tronco sem tique.
  - Fase e neutro contam uma vez por CIRCUITO, não por etiqueta (L1a/L1b).
  - O trecho final sem tique herda o ponto da ponta a partir do quadro, nunca o lado de menos condutores.
  - O indicador "m de retorno por ponto de luz" por frente, contra a mediana, acha os desvios.
- **R56.10 — CAMINHO DA TUBULAÇÃO SE LÊ NO DETALHE, NÃO SE DEDUZ.** O coordenador concluiu que o PEX corria embutido no piso
  e nas paredes porque as vistas mostravam "subidas aos pontos", e recomendou incluir 20 km de tubo-bainha. O operador corrigiu:
  pelos detalhes do projeto, o PEX é AÉREO, então não leva bainha. Antes de recomendar um material que depende da forma de
  instalação (bainha, proteção, isolamento, suporte), abra o DETALHE ou o corte e cite a prancha. Se o detalhe não for
  conclusivo, diga isso e pergunte; não apresente a dedução como fato.
- **R56.11 — "ESPERA" NO QUADRO NÃO É REDE.** "R1 — Espera para fogão de indução 5.000 VA", sem disjuntor no diagrama e sem
  ponto, eletroduto ou cabo nas plantas, é só reserva de posição no quadro. O coordenador chegou a dizer que "uma das duas redes
  sobra" (gás × indução); não havia rede elétrica de indução. Antes de apontar redundância entre disciplinas, confira no
  itens.json de cada uma o que de fato foi contado.
- **R56.12 — O MAPEAMENTO É INTERNO, NÃO DO CLIENTE.** A pasta «Mapeamento - Rxx» da entrega é da Tecnnika, para conferir depois
  COMO o levantamento foi feito. Não gaste processamento limpando-a para o cliente: nada de OCR das figuras nem de varredura de
  termos internos. A informação de método (estimado, inferido, frente, regra) é útil e fica. Basta organizar por disciplina e dar
  nomes legíveis. Origem: Obra U, 19/11. Um agente rodou OCR em 407 figuras, e o operador: "Esse mapeamento é nosso, não do
  cliente... às vezes vc está chovendo no molhado". Vale também para memórias "(Interno)". A sanitização (R31.22) é só para
  as planilhas, dashboards e PDFs que vão ao cliente.
- **R56.13 — QUEM DECIDE A REENGENHARIA É O PROJETISTA, NÃO A INCORPORADORA.** No Obra U, a RE-PCI-GAS-01 (rede de gás
  redimensionada) saiu como "aplicável, decisão da incorporadora". O operador: "para de viajar, a incorporadora não aprova porra
  nenhuma, tem que ser o projetista." Regra: o status condicional e a "pergunta que destrava" apontam para o PROJETISTA da disciplina
  (memória de cálculo, revisão da prancha). Incorporadora só entra em decisão de PRODUTO: casco das lojas, gás × indução, padrão de
  acabamento.
- **R56.14 — O QUE O PROJETO JÁ ADMITE É PREMISSA DO LEVANTAMENTO, NÃO REENGENHARIA.** A RE-ELE-04 (corrugado leve nas descidas de
  parede, que a nota 3 da ELE-302 já admite) foi DESCARTADA como RE. O operador: "não tinha que ser reengenharia, tinha que ser premissa
  de levantamento. Atualiza o levantamento." Regra: se uma nota ou legenda do próprio projeto permite a opção mais barata, o
  levantamento JÁ adota essa opção (premissa escrita) e ela não vira RE. A frente de reengenharia, quando achar isso, abre uma CI no
  lote, não uma RE.
- **R56.15 — RE DE ECONOMIA FORA DA R00 SÓ SE APRESENTA COM O GANHO ESTIMADO.** Na RE-CROSS-01 (pressurização 16 → 6 conjuntos), a R00
  só mostrava R$ 2,4 mil, e o ganho real ficava fora da R00: 20 bombas, alimentações e recalques. O operador: "para apresentar, tem que
  estimar o ganho com a redução das bombas, alimentações e recalques, senão não vale a pena." Regra: quando a economia principal está
  em item não levantado, estime-o (preço de referência + quantidade do projeto) e mostre-o separado do valor sobre a R00.
- **R56.16 — RE DE ARRANJO FÍSICO SÓ VAI AO CLIENTE COM CROQUI.** RE-CLI-04 (condensadora em frente à loja) e N-HID-04 (ventilação
  agrupada): "pode sugerir, mas precisa do croqui da sugestão." Regra: toda RE que muda rota, posição ou agrupamento leva um croqui
  sobre a prancha (recorte com a proposta desenhada).
- **R56.17 — ARSENAL: PRUMADA ÚNICA COZINHA + SERVIÇO É DESCARTADA.** "Esse tipo de reengenharia já está descartada... nenhum
  projetista aceita." Não repropor em nenhuma obra.

---

## Categoria 57 — Levantamento completo de 5 disciplinas com análise crítica e reengenharias em um dia (Obra P2, Construtora I/Construtora Z2, 17/11/2026)

Obra de 8 torres × 15 pavimentos × 4 aptos (480 unidades), 55 pranchas (42 "Bloqueado" no Autodoc), CLI · GÁS · URB · ELE · HID.
Saída: 7 planilhas R00 precificadas (R$ 11,45 mi), documento único de análise crítica (174 p., 112 itens) com checklist, 4 frentes de
reengenharia + conferência independente + página de validação interna. Rascunho original: `construtora-i-obra-p/levantamento-obra-p2/LICOES-RODADA.md`.

- **R57.1 — "FALTA CONDUTOR" SÓ DEPOIS DE PROVAR QUE NÃO HÁ TERRA COMPARTILHADO NEM ORIGEM LOCAL (OP-01, erro do conselho).** A frente
  dos pavimentos contou o PE 1 vez por trecho (R27.4, certo), mas escreveu cartão "circuitos 4 e 5 sem PE" porque a chamada de cada um
  não tinha o traço T — o T estava na chamada do circuito vizinho; a frente da torre fez o mesmo com os alimentadores sem procurar o PE
  no BEP / aterramento do quadro de medidores. O operador: "Não entendo que o projeto esteja errado e sim que sua interpretação esteja."
  Regra: antes de cartão ou dúvida de "falta de PE/neutro", provar por script que nenhum condutor da mesma função passa no mesmo
  eletroduto e procurar a origem local (BEP, barramento, caixa de aterramento, haste); na triagem, o coordenador confere no dado da
  frente toda dúvida "projeto sem X" antes de ela ir à página do operador; o cartão diz DE ONDE vem a incoerência (planta × tabela).
- **R57.2 — MOTOR DE INFERÊNCIA RODA DUAS VEZES COM ORDENS DIFERENTES.** A inferência de trechos sem chamada desempatava pela ordem de
  leitura (um circuito alternava 27,47 × 16,93 m entre execuções); só apareceu ao regenerar. Todo motor de inferência das frentes roda
  com duas sementes e o resultado tem de ser idêntico (teste de regressão da frente).
- **R57.3 — VALIDAÇÃO É INTERNA; O CLIENTE RECEBE TUDO PELA PRIMEIRA VEZ (reforça R49.1, R49.2, R49.11c).** O operador: "não é
  validação em campo… parte do pressuposto que a empresa nunca nem viu esses documentos ainda." A página de validação das
  reengenharias é operador ↔ squad; no que vai ao cliente, decisão do operador vira premissa ("o levantamento adota"), sem
  "validado/aprovado/acordado/respondido/conforme alinhado/como já informado" — trava de termos no validador do PDF, no OCR das
  figuras e no XML das planilhas.
- **R57.4 — WSL1: JOB LONGO É DO COORDENADOR, EM SEGUNDO PLANO.** Quatro travamentos no dia (o processo termina e o resultado não volta
  ao agente; três no poppler, um esperando log). Regra (vigia, autorizada pelo operador): comando de PDF (pdftoppm, pdftotext, pdfinfo,
  OCR) e todo comando longo com `run_in_background`, `timeout` e saída em arquivo; o agente prepara e devolve o COMANDO e encerra —
  o coordenador lança, recebe a notificação e lê o log. Agente parado > 15 min sem processo vivo: parar e relançar pelo PROGRESSO,
  sem refazer o pronto; parar o agente não mata a cadeia que ele lançou.
- **R57.5 — POLEGADA DO ELETRODUTO PELA TABELA DO PRÓPRIO PROJETO.** As frentes converteram "Ø50" PVC em 2" e "Ø25" aço em 3/4" pelo
  hábito de mercado; a ELE.0001 tinha "EQUIVALÊNCIA DE ELETRODUTOS" (PVC NBR 6150 Ø50 = 1.1/2"; aço NBR 5624 Ø25 = 1"). Efeito líquido
  −R$ 14,0 mil, achado pela reengenharia e não pelo conferente. O F0 extrai a tabela de equivalência da legenda para o building.yaml e
  o integrador normaliza toda descrição de eletroduto por ela, com assert; sem tabela, a conversão adotada fica escrita no BRIEF.
- **R57.6 — REENGENHARIA ACHA ERRO DO LEVANTAMENTO: LOTE ÚNICO NO FIM DAS FRENTES.** As 4 frentes trouxeram 5 correções do levantamento
  (ventosa tríplice × simples, filtro de outro modelo, reduções que vêm com a condensadora, isolamento pelo manual do fabricante,
  registro "volante verde" = gaveta bruto da nota) e 6 itens novos para a análise crítica. Juntar em `reeng/LOTE-CORRECOES.md` e aplicar
  de uma vez (frente dona → preços → integrador → documento único) evita regerar planilhas e PDF a cada frente. A página de validação
  mostra as correções já aplicadas numa aba própria, com o efeito na R00 (caiu/subiu), para o operador confirmar.
- **R57.7 — MANUAL DO FABRICANTE DO MODELO ESPECIFICADO PREVALECE SOBRE A ANALOGIA.** O manual de instalação da condensadora estava na
  biblioteca (outra obra) e resolveu três itens: isolamento (espuma de PE 110 °C, 13 mm no gás), acessórios fornecidos com a unidade
  (reduções fora da compra) e limites de linha. Procurar o manual do modelo na biblioteca antes de adotar premissa por analogia; o
  preço do material novo sem referência pública entra com confiança C e vira item "cotar antes da R01" na página.
- **R57.8 — LER O SINAL DA COLUNA DE DELTA PELA LEGENDA.** O coordenador anunciou como acréscimo uma economia (coluna "Δ (economia +)"
  do PRECOS-REENG); a transcrição para a fonte única pegou. Ao relatar valores de outra frente, ler a legenda da coluna e conferir com
  a conta do item (hoje − proposta) antes de dizer ao operador.
- **R57.9 — SKILL DO PDF: CABEÇALHO DE TABELA ÓRFÃO COM 1ª LINHA ALTA (corrigido na skill).** `table_reserve` reservava cabeçalho +
  14 mm fixos para tabela longa; a 1ª linha da tabela de itens não levantados era mais alta e o cabeçalho ficou sozinho no pé da página
  (a trava do validar_pdf pegou). Correção em `.claude/skills/mvc-relatorio-tecnico/TEMPLATES/helpers.py`: cabeçalho + 2 primeiras
  linhas pela altura real (mín. 14 mm, teto 60 mm). Corrigir no gerador oficial, nunca copiar o gerador para a obra (R18.19).
- **R57.10 — BIBLIOTECA DE ÍNDICES COM DUAS FICHAS DA MESMA OBRA.** Já existia `viva-parque-obrap2-construtorai` (só o viário, R05, grupo
  loteamento); a ficha completa entrou como `construtora-i-obra-p-obrap2`, com curadoria própria e `explicado` para os 17 índices fora da
  faixa (todos por projeto: PVC nos aptos, medidor de gás no apto, 1 hidrante por pavimento com 4 aptos, extintores não desenhados…).
  Antes de copiar uma ficha, listar `fichas/` e ler as notas da obra: slug distinto por escopo, nunca sobrescrever.
- **R57.11 — MULTIPLICADOR À VISTA, COM NOTA EM CADA CÉLULA (padrão das planilhas, pedido do operador 18/11).** Na aba Torres a
  coluna «Torres 01–07» era POR TORRE e o ×7 ficava na consolidada; listas de torres viravam n/7 dentro da fórmula; 54/55, ×15 e o
  título trocado do 14º apareciam sem explicação — o operador leu «tem boi na linha» mesmo com as contas certas (auditoria: 0 erro).
  Padrão: abaixo da linha de repetições, «Nº de torres entre 01 e 07», «Torre 08 (0/1)» e «Total na obra = repetições × nº de
  torres», cada uma com rótulo; colunas de quantidade já com o TOTAL das torres (SUMPRODUCT das quantidades pelas linhas visíveis,
  nenhum número dentro da fórmula); NOTA do Excel em cada célula de multiplicador com o que a repetição conta, a conta completa
  (ex.: 4 aptos × 13 pavimentos = 52 + 2 do 14º = 54 por torre × 7 = 378), a fonte citada do projeto e a exceção. O texto mora num
  registro por obra (`multiplicadores-<rev>.yaml`) e o integrador PARA se surgir coluna sem explicação; o verificador cobra nota e
  ausência de /7 e 7×. Referência: construtora-i-obra-p/levantamento-obra-p2/r00/integracao (multiplicadores.py, MULTIPLICADORES-R00.md).

---

## Categoria 58 — Revisão do operador na análise crítica e no relatório de reengenharias (Obra U Construtora C, 26/11/2026)

O operador anotou 56 pontos na análise crítica TNK-202611-097 R01, até o AC-HID-29, e 5 no relatório de reengenharias
TNK-202611-098 R01. Mandou excluir cerca de 40 cartões. Os arquivos anotados e a extração estão em
`obra-u/revisao-operador-2611/` (`extrair_anotacoes.py`, `analise/anotacoes.json`, `reeng/anotacoes.json`).

- **R58.1 — A ANÁLISE CRÍTICA NÃO É LISTA DE DEFEITOS DE DESENHO.** Saíram cartões sobre:
  - representação: setas Sobe/Desce sem trecho vertical, símbolos fora da legenda, módulos em sequência, caixa desenhada duas vezes
    (erro de geração da planta), trechos com largura fora do diâmetro comercial, rede só como imagem no arquivo do desenho;
  - convivência de revisões: prevalece a MAIS RECENTE; as repetidas viram obsoletas no levantamento e não viram cartão;
  - detalhes que o projeto não dá e a obra resolve: fixação de perfilado, consumíveis do SPDA, junta do esgoto, sifão em cada ponto;
  - folhas e listas do projetista que não batem com o desenho.

  Teste antes de abrir um cartão: "isto muda quantidade ou custo de forma relevante, ou é risco real de norma, segurança ou
  compatibilização, com prova?" Se não, não entra. Quando o projeto não especifica algo que o levantamento precisa, o levantamento
  adota uma premissa e o cartão some. Exemplo: o tubo bainha não considerado vai para as EXCLUSÕES.
- **R58.2 — "FOD*-SE A LISTA": O LEVANTAMENTO É NOSSO.** Frase do operador: "Os caras contratam a gente para fazer o levantamento e vão
  comprar pelo nosso. Garanta que o nosso esteja correto." Divergência entre a lista do projetista e o desenho NÃO vira cartão
  (AC-HID-30). A lista serve só de conferência interna (QL interno, R42.14). Na equalização, o que importa é o nosso número estar
  certo.
- **R58.3 — QUADRO DE EQUIPAMENTO ESPECÍFICO É DO FABRICANTE.** Piscina, elevador e similares: o projetista muitas vezes não detalha,
  porque o quadro vem do fabricante. O cartão não aponta "falta quadro de cargas". Ele registra que o projeto não traz informação,
  pede para confirmar se o quadro vem com o equipamento e, se vier, para prever VERBA na contratação (AC-ELE-01/02). O mesmo vale
  para a alimentação: muitos fabricantes exigem bitola e proteção específicas que a previsão do projeto pode não atender (AC-ELE-69).
- **R58.4 — MALÍCIA DE INSTALADOR ANTES DE AFIRMAR (erros do conselho).**
  - (a) Terra compartilhado: o PE da iluminação é compartilhado. "Circuito sem PE" sem provar que não há PE no eletroduto é análise
    equivocada (AC-ELE-17; reforça R57.1).
  - (b) Pontos empilhados na mesma parede, um sobre o outro, usam o mesmo eletroduto que sobe. Não falta eletroduto (AC-ELE-11).
  - (c) Módulos agrupados se resolvem pela ALTURA. Na mesma altura, vão numa caixa com espelho de 3 módulos. Em alturas
    diferentes, por exemplo uma tomada baixa e dois interruptores, são duas caixas 4×2" (AC-ELE-28). "Isso não é análise, é falta de
    visão." Vale para o LEVANTAMENTO das caixas também.
  - (d) Mesmo NOME de circuito em dois quadros não quer dizer o mesmo circuito (AC-ELE-29). Confira antes.
  - (e) O detalhe do projeto prevalece sobre a leitura apressada. Se o detalhe diz "aço CA-50 dedicado", não há cartão (AC-ELE-56).
  - (f) Antes de dizer que falta uma informação, procure no MEMORIAL (AC-ELE-95).
- **R58.5 — EVIDÊNCIA OU NADA.** Cartão com recorte que não prova a frase cai: "Está faltando evidências… senão cancelarei". Cartão
  de cálculo (alimentador do elevador) só fica com a conta que prova o erro.
- **R58.6 — LINGUAGEM PROFISSIONAL.** Proibidas: "tracinhos" (use "linha tracejada" ou "fiação representada por traços"),
  "casando" (use "compatível", "coincidente"), e toda gíria. Também sai do resumo a pergunta-título retórica.
- **R58.7 — PENDÊNCIA DE PROJETO AUSENTE ESPERA O PROJETO.** Quando a pendência é "falta o projeto X" e ele está para chegar, o cartão
  aguarda e é revisto com o projeto novo (AC-HID-01/03/05/06). Não se emite cartão definitivo sobre algo que a entrega seguinte pode
  resolver.
- **R58.8 — RELATÓRIO DE REENGENHARIAS: CLAREZA ANTES DE TUDO.**
  - (a) O resumo separa as reengenharias consolidadas (somam) das demais (climatização, fora do material, sugestões), em seções
    distintas. Juntar tudo confunde, mesmo explicado.
  - (b) Quando o ganho principal está fora da R00, apresente o VALOR CHEIO como potencial, sujeito só a confirmação (pressurização).
  - (c) A memória de cálculo mostra os dois lados: projeto (hoje) × proposta, com o valor de cada um, nunca só a proposta.
  - (d) Sugestão de troca de produto vai com foto do produto atual × do proposto (distribuidor sem e com saída PEX integrada).
- **R58.9 — RÉGUA ÚNICA DA ANÁLISE CRÍTICA (Obra U R58 × Obra P2 R61.2, conciliada em 30/11/2026).** As duas obras ensinaram
  lados opostos da mesma régua. O Obra U ensinou a tirar o que não é falha de projeto; o Obra P2, a não tirar a divergência do
  próprio projeto.
  - **SAI** (com a marca do operador ou como proposta):
    - representação e geração do desenho: setas, símbolo fora da legenda, artefato de CAD, largura de traço;
    - lista de materiais do projetista × desenho (R58.2);
    - consumível e detalhe que a obra resolve;
    - revisões que convivem: vale a mais recente, e a outra fica obsoleta;
    - escolha legítima do projetista: diâmetro só no detalhe para não poluir a planta;
    - o nosso próprio erro de leitura (R58.4).
  - **FICA, como confirmação:** o projeto se contradizendo entre DOCUMENTOS CONSTRUTIVOS (planta × detalhe × esquema ×
    diagrama × memorial), o diâmetro ou a seção que NENHUM documento do projeto dá, a remissão à folha errada e o documento
    citado que não existe. A premissa do levantamento resolve a quantidade, mas não apaga a divergência (R61.2).
  - **Aplicar o critério por ANALOGIA nunca remove.** No Obra U R02, a squad tirou 103 cartões que o operador não tinha visto,
    aplicando as anotações dele à metade não lida, e isso foi o mesmo erro do Obra P2 R01. O que sai por analogia vai para a
    página de validação como "tirar (recomendado) / manter".
  - *Mecanismo:* `scripts/analise-critica-crivo.py`, com o campo `fontes`. A divergência precisa de dois documentos do projeto,
    e a que só envolve a lista do projetista é ERRO. A retirada sem `decisao` é ERRO.
- **R58.10 — CADA ANOTAÇÃO DO OPERADOR VIRA UMA LINHA RASTREÁVEL.** As 61 anotações do Obra U foram extraídas do PDF com
  página, comentário literal, texto marcado, cartão mais próximo e recorte. Cada uma recebeu decisão e motivo num
  `DECISOES-Rxx.md`, entregue ao operador. *Mecanismo:* `scripts/pdf-anotacoes-extrair.py`.
- **R58.11 — DESCRIÇÃO COM VALOR VAZIO OU ZERO É ERRO DE ENTREGA.** No Obra U, saíram "Tê 40 x Nonemm" (R00) e "Joelho 90° Simples
  0mm" (R00 a R02) em planilhas que passavam por 47 regras do verificador da obra. *Mecanismo:* T7 do `scripts/sanidade-texto.py`
  (None, nan, chaves, "0mm", "Ø0", "DN0"). Testado: pega a R00 do Obra U e libera a R02.

---

## Categoria 59 — Trava confere consistência, não verdade: retrospectiva do Obra P2 R00/R01 (Construtora I/Construtora Z2, 26–27/11/2026)

> Escrita no notebook como Categoria 58 em 27/11; renumerada para 59 (R58.x → R59.x) na fusão com a Categoria 58 do Obra U,
> escrita no mesmo dia na máquina principal. Os documentos do Obra P2 (RETROSPECTIVA.md, HANDOFF.md) citam R58.x: leia R59.x.

O operador marcou 63 pontos na R00 e achou que a squad «errou demais». Os erros foram:
- 50 itens da análise crítica que não eram falha de projeto;
- 8 faltas apontadas sem ler legenda e planta;
- peças faltando (conectores, registros dos anexos) e peças inexistentes ou sem especificação;
- texto interno no arquivo do cliente;
- preço sem sanidade em 3 bitolas;
- multiplicador ilegível;
- perda de rastro.

As regras para quase tudo isso já existiam (R2.1, R15.4, R43.5) e não rodaram, porque eram texto. A R56.14 nem estava nesta máquina
durante a R01: a cópia anterior tem 0 ocorrências, e a data «20/11» era a que o rsync preservou. Todos os ciclos davam «CICLO OK».
Só que as travas conferiam consistência interna (somas, fórmulas, termos, coerência entre planilhas) e nunca verdade: se a peça
está no desenho, se o bloco é aquela peça, se o item é falha do projeto.

A sanidade da R01 achou o que as travas não acham. No total, −R$ 77 mil (−0,65 %), levados ao operador numa página única de
validação:
- 10 registros de 3" por torre onde há 4;
- joelhos DN89 10 → 4;
- registros de incêndio 6 de 3" → 4;
- gavetas DN100 da EEE 6 → 2;
- 5 luminárias CI 810 fora da conta;
- retenção 2.1/2" 57 % abaixo do mercado e adaptador 25 mm 148 % acima;
- «sem preço» em planilha precificada;
- 15 itens tirados da análise sem registro em lugar nenhum.

Cada regra abaixo diz o mecanismo que a sustenta, ou por que não há mecanismo. Relatos em `construtora-i-obra-p/revisao-operador-r00/`
(`RETROSPECTIVA.md`, `SANIDADE-R01.md`, `sanidade/`).

- **R59.1 — TRAVA CONFERE CONSISTÊNCIA, NÃO VERDADE: TODA ENTREGA LEVA RECONTAGEM ÀS CEGAS DE AMOSTRA.**
  - **Amostra:** 3 itens por disciplina, sorteados com semente fixa, mais os 5 itens contados de maior valor de cada planilha.
    O sorteio acha o erro comum; o erro caro mora no item caro.
  - **Às cegas:** o verificador recebe a lista sem a quantidade e conta antes de abrir o gabarito.
  - **Exemplos no Obra P2:**
    - O sorteio (21 itens) achou a subida contada duas vezes e as 5 luminárias que faltavam.
    - A rodada por valor (30 itens) achou as gavetas da EEE e a composição das tomadas.
    - O barrilete (R$ 63 mil) só apareceu porque o operador perguntou dos conectores; nenhuma trava tinha pegado.
  - **O verificador também erra:** um contou 11 extintores onde há 267, porque procurou pelo nome do bloco. Por isso o coordenador
    confere a divergência antes de repeti-la; o «−1 esguicho» não se sustentou.
  - *Mecanismo:* `sanidade/` (sorteio, `amostra_valor_cega.json` × gabarito separado, `conferencia_*.json`), com o resultado na
    página de validação.
- **R59.2 — BLOCO DO DESENHO NÃO É PEÇA ATÉ A FUNÇÃO E O DIÂMETRO ESTAREM PROVADOS.**
  - **Erro:** «10 blocos de registro na camada de água fria» viraram 10 registros de 3" de consumo. Eram 4 de consumo, 4 da
    limpeza de 2" e 2 já contados em outra linha.
  - **O mesmo padrão:** joelhos DN89 e registros de incêndio. Na EEE, os «6 volantes» viraram 6 gavetas DN100, e a relação de
    materiais da folha dizia 2 gavetas, 1 DN150 e 2 guilhotinas do conjunto.
  - **Parentes:** o extintor procurado pelo texto e a rede de hidrantes procurada pela cor.
  - **Regra:** para todo item contado acima de R$ 10 mil, a origem do diâmetro e da função fica escrita (rótulo, item de detalhe,
    código do bloco, prova). O de bloco genérico vai à prancha com figura marcada.
  - *Mecanismo:* `sanidade/bloco_acima_10mil.json` (classificação da origem) e o marcador DWG→PDF da prova dos conectores.
- **R59.3 — FALTA SÓ SE APONTA COM A IMAGEM DA LEGENDA E DA PLANTA.**
  - **Erros:**
    - extintores «faltando» estavam na planta da hidráulica, sem texto;
    - a rede de hidrantes «faltando» estava desenhada em preto;
    - as luminárias CI 810 foram registradas como «sem símbolo na planta», e os 5 símbolos estavam lá.
  - **Por que a busca falha:** busca por nome de bloco ou por texto não acha símbolo desenhado solto nem texto vetorizado. Os dois
    verificadores caíram nisso: o extintor e o rótulo de 800 A do busway.
  - *Mecanismo:* crivo no `build.py` (`fontes/crivo.py`): o tipo `falta_no_desenho` exige foto, e `documento_ausente` exige a
    remissão + a lista mestra.
  - **Limite:** o crivo protege o documento. A falta dentro da planilha só a R59.1 pega.
- **R59.4 — ITEM DA ANÁLISE RESPONDE AS 4 PERGUNTAS DO OPERADOR, E MOTIVO DE RETIRADA QUE PROMETE REGISTRO TEM O REGISTRO.**
  - **As 4 perguntas:** é do nosso escopo? É falha do projeto (não premissa nossa)? Legenda e planta foram lidas? Muda o material
    ou a execução? «Sem efeito» não passa.
  - **No Obra P2:** dos 51 itens tirados por conta própria, 15 ficaram sem registro, e 5 desses mexiam na compra. Um saiu com o
    motivo «premissa na consideração 1», e a consideração não existia.
  - *Mecanismo:* `fontes/crivo.py` + assert no `carregar()` do `build.py`. A pendência só passa com motivo escrito, em `PENDENTE`.
- **R59.5 — DESCRIÇÃO É PEÇA DE CATÁLOGO.**
  - **O que pede:** material + bitola + tipo e um nome por peça. Onde o projeto deixa «ou», fica a opção que foi precificada.
  - **No Obra P2:** 112 peças sem material, 13 «ou», a mesma peça com dois nomes e a CS.1 com a medida da CS.2.
  - *Mecanismo:* `sanidade_texto.py` (T1–T4) no passo «sanidade» do ciclo.
- **R59.6 — PREÇO PASSA POR FAMÍLIA × BITOLA E LIGAÇÃO × VÁLVULA; CONFIANÇA A SÓ COM SINAPI PELO CÓDIGO OU COTAÇÃO.**
  - **Erros:** os dois preços errados vinham de EAP anterior × fator de praça: retenção 2.1/2" mais barata que a de 2"; adaptador
    25 mais caro que o 32. 226 rótulos A não tinham SINAPI nem cotação.
  - *Mecanismo:* `sanidade_precos.py` (P1–P4) no ciclo; chave `REBAIXAR_A_SEM_BASE` no `precos/gerar.py`.
- **R59.7 — CÓPIA ANTES DE SOBRESCREVER E AVISO QUE APARECE: QUEM LEMBRA É O SCRIPT.**
  - **Cópia:** o ciclo das planilhas copia `work/`, o relatório e os índices para a lixeira antes do primeiro passo. O `gerar.sh`
    copia o PDF e o checklist da revisão. A EAP já fazia isso.
  - **Aviso:** a última linha do ciclo diz «SANIDADE: N achados novos · M conhecidos», e cada ciclo escreve essa linha no
    PROGRESSO. Aviso que ninguém lê é lição em texto.
  - **Trava:** depois da validação do operador, os achados aceitos viram linha de base e o achado novo passa a parar o ciclo.
  - *Mecanismo:* `regerar_r00.sh`, `gerar.sh`, `sanidade/resumo_sanidade.py` (`MODO`).
- **R59.8 — QUANTIDADE ESTIMADA SE DIZ ESTIMADA NA LINHA QUE O CLIENTE LÊ.**
  - **No Obra P2:** só a consideração 5, genérica, avisava. Eram 71 itens totalmente estimados (R$ 1,13 mi, com o barramento
    blindado) sem marca na linha.
  - *Mecanismo:* proposto e aguardando o operador, porque muda o layout das planilhas. Uma coluna «Base da quantidade» nas abas de
    levantamento e uma trava no verificador para linha estimada sem marca. Enquanto não houver, `sanidade/estimados_r01.json` lista
    os itens.
- **R59.9 — FRENTE CURTA, AGENTE NOVO, BRIEFING DE UMA PÁGINA, HANDOFF ENTRE SESSÕES.**
  - **No Obra P2:** a sessão rodou 6 dias e foi compactada várias vezes. O resumo carregava decisões e restrições, não as 4.800
    linhas de lições, e na R01 elas não foram relidas.
  - **Forma de trabalhar:** cada frente com um agente novo e um briefing de uma página, com as 5–10 lições da disciplina. A sessão
    principal orquestra e confere. Toda rodada fecha com um `HANDOFF.md` de uma página.
  - *Sem trava possível:* é uma forma de trabalhar. O que se pode cobrar é o HANDOFF no fim da rodada.
- **R59.10 — AFIRMAÇÃO SOBRE O PRÓPRIO ARQUIVO SE CONFERE NO CONTEÚDO; DATA DE ARQUIVO NÃO PROVA CONTEÚDO.**
  - **Erros, todos do mesmo tipo:**
    - «quantidades de material, sem preço» numa planilha precificada;
    - «premissa na consideração 1», que não existia;
    - «a planilha não tem inversor», e tem, fora do total;
    - «os registros de incêndio batem», e batiam só na conta, não no diâmetro;
    - «R56.12–R56.17 estão aqui desde 20/11», quando a data era a que o `rsync -a` preservou e a cópia anterior tinha 0.
  - **O que prova:** o grep ou diff no conteúdo, ou a cópia anterior. Nunca a data, o rótulo ou a memória.
  - *Mecanismo:* `sanidade_texto.py` T6 (frase da consideração × estado da planilha: «sem preço» em planilha com preço) e o crivo
    da análise (motivo × registro). O resto é disciplina: antes de escrever «o arquivo tem/não tem», rodar o grep e citar a saída.

---

## Categoria 60 — Projeto da instalação provisória de canteiro, do brainstorm à emissão R00 (Obra U Construtora C, 28–30/11/2026)

Primeiro projeto de provisória da squad: um trafo novo de 300 kVA para a obra e o poste de 75 kVA existente para o canteiro;
seis torres em duas etapas e duas gruas, uma delas mudando de lugar. Foram 7 folhas (implantação 1:500, ampliações 1:250,
estrutura, unifilares de todos os quadros, quadros de carga e demanda, trechos e levantamento), planilha e memorial, todos
gerados de um único `calc.json`. Internamente foram cinco revisões; ao cliente, a R00.

O operador gostou da estrutura e do desenho («o jeito que você fez aí ficou bom»). Corrigiu cinco coisas:
- cremalheiras e entradas desenhadas sem trecho de alimentação;
- carga da cremalheira baixa;
- raios de grua poluindo a planta;
- a previsão do stand apresentada como demanda;
- a revisão interna no carimbo.

Pediu ainda a espera de gerador. A implementação de referência está em `obra-u/provisoria/f1-implantacao/`; a task é
`tasks/projetar-provisoria.md`.

- **R60.1 — REVISÃO AO CLIENTE COMEÇA EM R00; A CONTAGEM INTERNA É NOSSA.**
  - **Palavras do operador (30/11):** «por mais que para nós seja a revisão 5, para eles é a revisão 0 […] lembrar sempre
    disso».
  - **O que leva a revisão do cliente:** o carimbo, o nome do arquivo entregue, o cabeçalho da planilha e o e-mail. A pasta, o
    `state.json` e o memorial guardam a interna (aqui, R05 interna = R00 do cliente). A próxima emissão ao cliente é R01, seja
    qual for a contagem interna.
  - **Abrangência:** vale para tudo que sai para o cliente (pranchas, planilhas, relatórios).
  - *Mecanismo:* `projeto-*.json` com `revisao` (a do cliente) e `revisao_interna`. Em emissão assinada, a `folhas.py` da
    provisória para se faltar a interna, e `scripts/eletrica_cad.py` (`moldura`) avisa.
- **R60.2 — ESTRUTURA PADRÃO DA PROVISÓRIA (operador).**
  - **Fontes separadas, sem interligação:**
    - o poste existente fica para o canteiro e a vivência, por um QGC;
    - o trafo novo alimenta o QGBT-OBRA, junto dele.
  - **QGBT-OBRA:** duas entradas, a rede e a espera de gerador, com intertravamento mecânico. Tem ainda a reserva do
    rebaixamento e as saídas das cargas próximas.
  - **Cargas longe da fonte:** cascata tronco → QDD → subtronco.
  - **Um QDT por torre:** cremalheira em circuito exclusivo, um robô por pavimento, robô de solda 63 A Steck e iluminação.
  - **Gruas e stand:** as gruas saem do QGBT ou do QDD; o stand sai com submedição.
  - **Etapas no desenho:** tracejado é o que existe só numa etapa.
  - **Gerador:** na planta, retângulo tracejado «PREVISÃO: GERADOR 250 kVA provisório, carenado» ao lado do trafo.
- **R60.3 — TODO EQUIPAMENTO DESENHADO TEM O TRECHO ATÉ O QUADRO DE ORIGEM, E TODO QUADRO TEM O TRECHO DE ENTRADA.**
  - **Erro da R03:** a cremalheira foi desenhada pela legenda, sem circuito; trafo → QGBT e poste → QGC ficaram sem trecho; o
    robô de solda tinha uma «ligação» tracejada fora da tabela.
  - **Onde aparece:** na planta, na ampliação e na tabela de trechos. A cremalheira chega ao pé do mastro, sem cruzar a cabine.
  - *Mecanismo:* `assert` em `implantacao.py` (todo nó de equipamento está no grafo de valas; testado tirando o trecho da
    CR-A).
- **R60.4 — CARGAS PADRÃO DO OPERADOR, SEM FICHA.**

  | Equipamento | Carga |
  |---|---|
  | Cremalheira | 40 kVA no dimensionamento (catálogo: 18,5–22 kW) |
  | Robô de pavimento | 63 A com Steck; tomada 2P+T 32 A + laterais; 11 kVA instalados |
  | Robô de solda | 63 A Steck; 20 kVA |
  | Grua | pela frota de locação (6 t / 50 m ≈ 50 kVA) |
  | Gerador de previsão | 250 kVA, carenado |

  São referências: entram como tal nas notas e se trocam pela ficha quando chegar.
- **R60.5 — DEMANDA: CARGA INSTALADA × FD POR QUADRO; SOMA DAS DEMANDAS × FS NO CONJUNTO. PREVISÃO NÃO É DEMANDA.**
  - **Erro:** apresentei «stand a 100 %» (101 % do trafo) como cenário. Palavras do operador: «o stand dificilmente vai usar
    100 kVA inteiro, mas é a previsão».
  - **Quadro de demanda na folha:** instalada, FD, demanda e etapas; depois a soma, o FS, a demanda no trafo e a %.
  - **Quadro de previsão:** o alimentador fica para a previsão; a demanda entra com o FD.
  - **O FS decide:** a mensagem mostra a sensibilidade (±0,05) e a conferência pela utilização média de cada atividade.
  - **Valores do Obra U (a validar em cada obra):**
    - QDT: cremalheira 1,0, robôs 0,25, solda 0,6 e iluminação 1,0, o que dá cerca de 0,5;
    - grua 1,0; stand 0,7; rebaixamento 1,0;
    - FS 0,5.
- **R60.6 — ALUMÍNIO QUADRUPLEX SÓ COM TRAFO PRÓPRIO (NBR 5410 6.2.3.8.1: ≥ 16 mm², pessoal qualificado).**
  - **PE:** de cobre, no mesmo duto, pela Tab. 58 sobre a seção de cobre equivalente (6.4.3.1.3; 1 mm² Al ≈ 0,61 mm² Cu).
  - **Capacidade:** Tab. 37 (Al), Tab. 45 (unipolares, 0,25 m) e solo a 25 °C. Rca a 90 °C pelo Guia Prysmian BT Rev9.
  - **Ligações:** a Steck 63 A não recebe Al 25–35, então há emenda bimetálica com rabicho de cobre. Terminais bimetálicos
    com pasta.
  - **Fica em cobre:** os ramais de entrada (padrão da concessionária), a iluminação e as bombas de 16 A.
- **R60.7 — REDE ENTERRADA PELO GRAFO DE VALAS.**
  - **Rota e trechos:** caminho mínimo; trecho entre paradas (quadro, equipamento, caixa de passagem).
  - **Caixas de passagem:** na derivação, na curva acima de 20° e a cada 40 m. Um PEAD por cabo.
  - **Agrupamento:** só com circuitos de etapas que coexistem.
  - **Numeração T-xx:** pelo caminhamento, em profundidade a partir de cada fonte (primeiro o 300, depois o 75), com os ramais
    curtos primeiro.
  - **Saídas:** tabela de trechos (circuitos e dutos), de circuitos (trechos na ordem) e material com 5 %.
  - **Identificação:** o mesmo id do circuito na planta e no unifilar (CR-x, RS-x, IL-x). Na R03, o unifilar dizia C10 e a
    planta IL-B.
- **R60.8 — SECCIONAMENTO TN-S CONFERIDO NO FIM DE CADA CIRCUITO.**
  - **Cálculo:** Z do trafo + laço com PE.
  - **Onde o magnético padrão não atua:** caixa moldada com o magnético ajustado em 5 × In, ou DR. O robô do topo de torre
    longe fica com o DR 30 mA do próprio robô.
  - **Notas:** a lista dos ajustes nas notas sai do cálculo, não à mão.
- **R60.9 — PONTO CALCULADO DE SÍMBOLO GIRADO USA OS VETORES DO SÍMBOLO E SE CONFERE NA IMAGEM.**
  - **Erro:** o eixo lateral foi invertido na troca pt (y para baixo) × modelo (y para cima), e o trecho atravessou a cabine da
    cremalheira.
  - **Por que escapou:** nenhuma conferência automática pega, porque o texto não se sobrepôs.
  - *Mecanismo:* recorte de cada ampliação olhado antes da entrega (pegou este caso). Ponto derivado do símbolo vem da mesma
    convenção do `simbolos.py`.
- **R60.10 — FOLHA DO CLIENTE SEM JARGÃO INTERNO E SEM REVISÃO NO TÍTULO.**
  - **Erros:**
    - «a validar pelo operador» e «(operador)» nas folhas;
    - a revisão escrita no título e trocada por `replace` deixou «R01» na PROV-06 por duas revisões.
  - **Regra:** a revisão mora só no carimbo.
  - *Mecanismo:* termos proibidos na `folhas.py` (para a emissão).
- **R60.11 — PLANTA LIMPA.**
  - **Gruas:** sem raio, só o mastro; o zoneamento vai em nota.
  - **Rótulos:** com obstáculos (símbolos, valas, ligações) e 0 texto sobreposto (`conferir_textos.py`).
  - **Ampliações:** 1:250 nas áreas densas.
  - **Tracejado:** gerado em segmentos (o CADCraft não aplica o tipo de linha às polilinhas no PDF).
- **R60.12 — CARIMBO.**
  - **Neutro** até o operador mandar assinar.
  - **Assinado:** identidade da Tecnnika dos projetos anteriores (`projeto-eletrica.json` do 2703: responsável, CREA, empresa,
    ART a preencher). Logotipo de `data/brand/Tecnnika Logo Horizontal Cor .png`; o caminho antigo, em Downloads do Windows,
    sumiu.
  - **Conferência:** logotipo em todas as páginas do PDF final (pymupdf `get_images`) e texto do carimbo (`pdftotext`).
- **R60.13 — LEITURA DO CANTEIRO (F0).**
  - **Escala:** prancha sem escala se calibra e o erro se declara.
  - **Feições:** pelo leitor isolado (R8.1), em JSON.
  - **Posições propostas** (quadros, cremalheiras, postes): «validar em campo».
  - **Lista ao gerente:** gruas, cremalheiras, rebaixamento, poste existente (trafo próprio?), stand, DWG e norte.
  - **Fala transcrita troca termos:** «técnica» = Tecnnika; «75 kW» × «75 kVA». A interpretação se declara na mensagem
    («sem cavear» = prever 100 kVA).
- **R60.14 — A LISTA DE MATERIAL COMPLETA É A ÚLTIMA FOLHA DO PDF ÚNICO (PROV-08), POR ETAPA DE COMPRA. É PADRÃO DA ENTREGA.**
  - **Palavras do operador (30/11):** «inclui no projeto também, nesse PDF único, a lista de material […] para o pessoal já poder
    pegar o projeto e comprar»; «torne essa lista padrão na entrega».
  - **Uma fonte só:** a lista sai do mesmo `calc.json` (`material.py`) e vai também para a primeira aba da planilha. A PROV-07
    perdeu o resumo de material.
  - *Mecanismo:*
    - `folhas.py` gera a PROV-08 e monta o PDF único na ordem, com a lista por último;
    - trava em `material.py`: a soma dos cabos é igual ao levantamento da PROV-07.
- **R60.15 — O QUE A LISTA TEM E COMO CONTA.**
  - **Grupos:**
    1. cabos;
    2. rede enterrada;
    3. quadros montados;
    4. componentes dos quadros (para montar ou conferir o grupo 3, sem somar com ele);
    5. tomadas, emendas e terminais;
    6. iluminação;
    7. aterramento;
    8. robôs (padrão da obra: descontar os que a obra já tem);
    9. diversos.
  - **Fora da lista:** escrito em nota (gruas, cremalheiras, padrão de entrada, gerador, stand, bombas, existentes).
  - **Etapa:**
    - o cabo segue o circuito;
    - eletroduto, fita e vala seguem a vala (a vala aberta na etapa 1 recebe os dutos da etapa 2);
    - os componentes seguem o quadro.
  - **Perdas:** 5 % só nos lineares, arredondados por etapa (total = etapa 1 + etapa 2). A planilha guarda o medido sem perdas.
  - **Itens que se esquecem:**
    - eletroduto rígido na subida do solo ao quadro ou equipamento;
    - caixa de derivação no pé do poste;
    - caixa de inspeção e cabo nu das hastes;
    - terminal bimetálico por ponta de condutor de alumínio;
    - emenda bimetálica + rabicho de cobre na tomada Steck;
    - pasta antióxido pelo número de conexões;
    - abrigo e placa NR-10 por quadro;
    - miudezas (vb).
- **R60.16 — ESPECIFICAÇÃO DE COMPRA COM O QUE O PROJETO JÁ CALCULOU.**
  - **Capacidade de interrupção:** pela corrente de curto máxima de cada quadro (IEC 60909, c = 1,05, condutor a 20 °C). O
    disjuntor se agrupa por tipo, polos, In, curva e Icu, então o mesmo In vira duas linhas quando a corrente de curto pede
    (63 A com 10 kA nos QDT perto do trafo e 6 kA nos do fim).
  - **Magnético ajustável:** onde a verificação de seccionamento pediu.
  - **Quadruplex com neutro isolado:** o de rede aérea tem o neutro nu, e em eletroduto só se admite condutor nu para aterramento
    (NBR 5410 6.2.11.1.1).
  - **DR tipo A** na iluminação LED.
- **R60.17 — TABELA DESENHADA: MEDIR O TEXTO COM FOLGA E QUEBRAR NA CÉLULA.**
  - **Erro da primeira PROV-08:** divisórias cortando o título do grupo, o «—» colado na borda e uma observação encostando na
    borda. A medida do texto (`C.wr`) fica uns 5 % abaixo do traçado.
  - **Regra:** largura × 1,08; quebra de linha dentro da célula com `assert` de palavra maior que a célula; linha de grupo sem
    divisórias; traço centrado.
  - *Mecanismo:* `tabela_material()` em `folhas.py`.
- **R60.18 — ENTREGA SALVA NA PASTA DA OBRA, NUMA SUBPASTA PRÓPRIA AO LADO DA `BASE/`.**
  - **Autorização:** o operador liberou a escrita em 30/11 («deixe os documentos salvos nessa pasta»).
  - **O que vai:** `PROJETO PROVISÓRIA R00/` com o PDF único, a planilha e `DXF/`, sem nunca gravar dentro da `BASE/` do
    cliente; cópia conferida por md5.
  - **DXF:** não leva o logotipo (o CADCraft não insere imagem); o logotipo só entra no PDF.

---

## Categoria 61 — O processo por trás dos erros do Obra P2: corrigir demais, validar sem prova, operar fora da máquina principal (Obra P2, Construtora I/Construtora Z2, 17–30/11/2026)

O levantamento do Obra P2 foi rodado do zero no notebook de apoio, numa sessão do coordenador que durou de 20 a 28/11. O operador
sentiu a squad "mais burra" que nos levantamentos da Construtora C. A Categoria 59 trata do que saiu errado nas planilhas e na análise.
Esta trata do processo que deixou aquilo acontecer e do que a revisão R01 ensinou.

Números da rodada:
- R00: 63 marcações do operador no PDF e 27 comentários nas planilhas.
- R01 final (28/11), com 91 de 92 decisões dele aplicadas:
  - planilhas de R$ 11.534.005,17 para R$ 11.773.572,25;
  - análise crítica de 112 itens para 34.

Mecanismos novos na squad, todos testados na R00 e na R01 do Obra P2:
- `scripts/recontagem-amostra.py`
- `scripts/sanidade-texto.py`
- `scripts/analise-critica-crivo.py`
- `scripts/pagina-validacao-conferir.py`
- os avisos G e H do `scripts/lista-precos-coerentes.py`
- `checklists/entrega-levantamento-checklist.md` (o portão F9b do `wf-levantamento`)

- **R61.1 — TRAVA CRIADA NUMA OBRA SOBE PARA A SQUAD NO FECHAMENTO.**
  - **O que aconteceu:** a retrospectiva do Obra P2 criou a sanidade de preço e de texto, o crivo da análise e a conferência da
    página de validação, e tudo ficou dentro de `construtora-i-obra-p/`. O próximo levantamento começaria sem nada disso.
  - **Regra:** no fechamento de cada obra, toda trava nova vira script em `scripts/`, sem caminho da obra no código, e entra
    num checklist ou num passo do workflow.
  - *Mecanismo:* item do `never_do` do coordenador; esta categoria é o exemplo (4 scripts e 1 checklist promovidos em 30/11).
- **R61.2 — CORRIGIR DEMAIS TAMBÉM É ERRO: DIVERGÊNCIA DO PROJETO FICA NA ANÁLISE, E NENHUM CARTÃO SAI SEM A MARCA DO OPERADOR.**
  - **R00:** o operador mandou tirar 50 cartões que não eram falha de projeto.
  - **R01:** a squad aplicou os critérios dele por conta própria e tirou mais 51. Ele mandou voltar 19 dos 44 que tinham cartão
    (43 %). Os 19 que voltaram são quase todos o projeto se contradizendo:
    - diâmetros diferentes entre o detalhe dos hidrômetros e o esquema;
    - Ø25 × Ø20 no mesmo trecho do apartamento;
    - cabo que muda de seção no meio do caminho ("não faz sentido mudar de bitola");
    - remissão à folha errada;
    - diâmetro do gás não escrito;
    - lista de materiais que não existe;
    - base de arquitetura do legal;
    - memória de reservação com erro de digitação.
  - **Regra:** a premissa que o levantamento adota resolve a quantidade, mas não apaga a divergência. Ela vai na consideração,
    e o item fica na análise como confirmação, para o projetista corrigir. Saem só:
    - o que não é do nosso escopo;
    - premissa nossa sem defeito no projeto;
    - assunto de outra disciplina;
    - o cosmético sem efeito em compra, execução ou compatibilização;
    - o nosso erro de leitura.
  - **Na validação final,** o operador ainda pediu para levar à análise quatro assuntos: pescoço de ganso, hidrômetro das áreas
    comuns, piscinas planta × legenda e torneiras de boia.
  - *Mecanismo:* `scripts/analise-critica-crivo.py`. O efeito aceita "compatibilização". Retirado sem `decisao` do operador
    é ERRO e volta como proposta na página.
- **R61.3 — SESSÃO ÚNICA DE DIAS NÃO É COMO A SQUAD TRABALHA BEM.**
  - **O que aconteceu:** o coordenador do Obra P2 rodou numa só sessão de 20 a 28/11, com contexto de 1 milhão de tokens; chegou a
    847 mil antes de compactar. As lições que cobririam os erros da R00 (R2.1, R15.4, R43.5, R56.14) existiam e não foram
    aplicadas. Num contexto desse tamanho, a regra lida no começo pesa menos que o histórico.
  - **Regra:** o coordenador orquestra e confere; cada frente é um agente novo com briefing de uma página e as lições daquela
    disciplina; cada fase termina com handoff escrito. A partir dele, a fase seguinte pode começar em sessão nova.
  - *Mecanismo:* não há trava possível (é a forma de trabalhar). Fica no `never_do` do coordenador e no `HANDOFF.md`
    entre fases.
- **R61.4 — PÁGINA DE VALIDAÇÃO SEM PROVA DO PROJETO NÃO VALIDA NADA.**
  - **O que aconteceu:** a primeira página do Obra P2 tinha 37 decisões, e 36 delas sem nenhum recorte. Os 8 recortes existentes
    estavam reduzidos e soltos, longe da decisão. O operador: "não tem nenhum print do trecho do projeto ou referência do
    projeto... está uma merda para eu validar".
  - **A versão aceita tinha 92 decisões,** cada uma com:
    - o código da prancha com a revisão;
    - o trecho literal do projeto;
    - o recorte marcado de 1.700 a 2.700 px dentro do cartão;
    - o antes × depois da linha da planilha.
  - **Regra:** a conferência roda sobre a página PUBLICADA, baixada, e não sobre a cópia local. Uma conferência que acha 0
    cartões não aprova nada; tem de achar todos.
  - *Mecanismo:* `scripts/pagina-validacao-conferir.py` (sai com 1 se algum cartão falha) e o bloco nos tasks
    `validate-reengineerings` e `apply-validation`.
- **R61.5 — QUANDO VÁRIAS DECISÕES TOCAM O MESMO TOTAL, MOSTRE O QUADRO ÚNICO E DIGA QUE ELAS NÃO SE SOMAM.**
  - **O que aconteceu:** os conectores CPVC apareciam em d1 (bombas), d2 (registros do barrilete) e d3 (montagem nas células),
    cada uma com números altos. O operador: "não está claro se tudo se soma, ou você apresenta cada decisão e tem misturado
    as coisas".
  - **O que resolveu:** o quadro único, com 788 conectores por bitola e por local (78 por torre × 8, mais 164 na casa de
    bombas) e o recorte do barrilete.
  - *Mecanismo:* item 5 do checklist de entrega (sem script; conferir na leitura da página).
- **R61.6 — DECISÃO EXPLÍCITA DO OPERADOR SE APLICA; A DISCORDÂNCIA VAI COMO PERGUNTA, COM O BLOCO PRONTO.**
  - **O que aconteceu:** no r48 (ventosa e descarga da linha de recalque da EEE), o operador marcou "manter na análise". A squad
    deixou fora porque achou os detalhes na folha 06/06 e registrou isso só como pergunta.
  - **Regra:** a squad aplica o que ele marcou e põe a evidência contrária na pergunta, com o bloco alternativo pronto para
    trocar.
  - *Mecanismo:* `never_do` do coordenador e bloco do `apply-validation`.
- **R61.7 — UMA SÓ FONTE DE LIÇÕES; OUTRA MÁQUINA SINCRONIZA ANTES E FUNDE DEPOIS.**
  - **Primeiro erro:** durante a R01 o notebook não tinha as R56.12 a R56.17, escritas na máquina principal em 19/11. A R56.14
    ("o que o projeto admite é premissa, não RE") era o critério de que a análise precisava.
  - **Segundo erro:** em 26/11, as duas máquinas escreveram uma "Categoria 58" no mesmo dia, e foi preciso renumerar na fusão.
  - **Terceiro erro:** a squad do notebook afirmou que tinha as R56 "desde 20/11". Era a data do arquivo, preservada pelo rsync.
  - **Regra:** a máquina principal é a fonte.
    - **Ao abrir trabalho em outra máquina:** copiar a squad inteira e conferir o `lessons-learned.md` por md5.
    - **Ao fechar:** trazer de volta e fundir, antes de escrever categoria nova.
    - **Para provar o que um arquivo contém:** usar o conteúdo (grep, diff), nunca a data.
  - *Mecanismo:* `never_do` do coordenador; a conferência por md5 é um comando, não uma lembrança.
- **R61.8 — SUSPEITA DE PREÇO SE CONFERE NO MERCADO ANTES DE VIRAR NÚMERO; A PRIMEIRA PERGUNTA É A QUANTIDADE.**
  - **O que aconteceu:** os R$ 228 mil em conectores CPVC pareceram absurdos. A primeira hipótese foi o preço. Pela proporção
    conector/tê, a estimativa era de R$ 84 mil a menos. O varejo mostrou que o conector grande custa mesmo isso (inserto de
    latão): a mediana ficou só R$ 8,7 mil abaixo do SINAPI.
  - **Onde estava o erro:** na quantidade. O barrilete tinha 10 registros de 3" por torre onde há 4, uma diferença de
    R$ 54,6 mil.
  - **Regra:** diante de valor estranho, primeiro decompor a quantidade por local e função, com a prancha; o preço se confere
    em loja ou cotação. Proporção é hipótese, não preço.
  - *Mecanismo:* aviso H do `lista-precos-coerentes.py` ("conferir no mercado e justificar") e o item 1 do checklist de
    entrega.

## Categoria 62 — Proposta de projeto autoral de casa, com preço pelo custo medido e assinatura única (Casa da Cliente F, TNK-202612-103, 01/12/2026)

A proprietária pediu, por mensagem, o orçamento dos projetos de elétrica e hidráulica de uma casa térrea de 96,34 m² (lote
de 150 m²), com planta em estudo (V38), um render e seis premissas. Em uma sessão de cerca de 2 horas a squad leu o material,
mediu o custo de API dos projetos autorais anteriores, apresentou três preços, e o operador cravou R$ 5.900, aprovou o PDF
("Ficou perfeito") e enviou.

Números da sessão:
- Proposta TNK-202612-103 R00, 4 páginas no Padrão Visual v2; duas emissões da R00 (a primeira com três assinaturas, não
  enviada, guardada como "(superada)").
- Custo de API equivalente da sessão inteira (leitura, estudo de preço, proposta e registros): US$ 13–16.
- Decisões do operador: DO-109 a DO-116 em `data/decisoes-operador.jsonl`.

Mecanismos novos: `scripts/custo-api.py`; assinatura única na skill `mvc-proposta-tecnica` (regra 3, modelo v2, modelo v1 e
validador, que agora reprova proposta da Tecnnika com o nome do Sócio R) e nos geradores `scripts/gerar-proposta.py` e
`scripts/gerar-proposta-pacote.py`.

Pendente para quando a obra for contratada: a squad não tem task nem ferramenta de **projeto hidráulico autoral** (busca em
tasks, agents, workflows, scripts, templates e checklists: 0 arquivos). A casa da Cliente F é o primeiro caso.

- **R62.1 — PROJETO AUTORAL SE PRECIFICA PELO CUSTO MEDIDO, EM TRÊS PREÇOS, CADA UM COM AS HORAS QUE PAGA (decisão do
  operador, vale para toda proposta deste tipo).**
  - **Alcance (DO-116, 01/12/2026):** *"Vale para todo projeto ou tipo de proposta que seja igual a da Cliente F, onde vai
    ter a execução bastante forte do uso da IA, uma geração de projetos e o meu tempo dedicado."* O método entra quando as
    três coisas estão juntas: a squad gera o projeto, o uso de IA é forte e o operador dedica tempo. Levantamento,
    consultoria, análise crítica e EAP seguem as regras de preço deles (R15.x) — esta separação é leitura da squad.
  - **O pedido:** *"vamos montar uma proposta com base no tempo gasto [...] a gente mensura o custo aí como se fosse API [...]
    considerei pelo menos 2 dias a um custo de R$300 a minha hora."*
  - **A conta:** tempo do operador (R$ 300/h; 2 dias = R$ 4.800, 3 dias = R$ 7.200) + API equivalente + ART + imposto.
  - **A API se mede, não se chuta** (`python3 scripts/custo-api.py`): o primeiro projeto elétrico autoral, com a criação da
    ferramenta e 8 revisões (2703), custou US$ 156–178 em 11 horas com atividade; o segundo, por cópia (2603), US$ 77–88 em 6
    horas (preço do Fable 5.2; no Opus 5.5 usado na época, US$ 115–126 e US$ 56–62). Disciplina com ferramenta pronta se estima
    entre a cópia e o primeiro caso; disciplina sem ferramenta, pelo primeiro caso.
  - **O que foi ao operador:** três preços (R$ 5.900, R$ 8.900, R$ 11.900), cada um dizendo quantas horas dele paga (8, 16 e
    24), e as premissas marcadas como premissa (câmbio, valor da ART, alíquota do imposto).
  - **Decisão:** o valor de R$ 5.900 é só desta obra (DO-109 da casa da Cliente F); o método vale para o tipo (DO-116). O
    valor da hora (R$ 300, informado em 01/12/2026) e os dias se confirmam com o operador a cada proposta.
  - **Depois da obra:** rodar o `custo-api.py` nas sessões do projeto e comparar com a estimativa de US$ 360–540.
  - *Mecanismo:* `scripts/custo-api.py`; ficha `proposta/INVENTARIO.md` da obra; nota em `data/pipeline-comercial.md`.
- **R62.2 — O CUSTO CHEIO SE CONFERE CONTRA O MERCADO ANTES DE SUGERIR; FERRAMENTA NOVA É INVESTIMENTO DA SQUAD (interpretação
  da squad).**
  - **O que aconteceu:** a squad sugeriu R$ 8.900 (custo de 2 dias). A referência de mercado achada era de R$ 2.400 a R$ 6.000
    para todos os complementares de uma casa de 100 m² (30 % a 50 % de um projeto de arquitetura de R$ 8 mil a R$ 12 mil). A
    R$ 8.900, elétrica e hidráulica custariam quase o projeto de arquitetura inteiro (R$ 92/m²). O operador escolheu o piso.
  - **Regra:** em obra pequena, fazer as duas contas de sanidade antes de sugerir (R$/m² e fração do projeto de arquitetura).
    O tempo de criar ferramenta que fica para as próximas obras se separa do custo da obra e se mostra como investimento; a
    sugestão parte do custo marginal, e o custo cheio vai ao lado.
  - **Limite:** a referência de mercado veio de busca na internet, indireta; não é cotação.
- **R62.3 — ASSINATURA ÚNICA: PROPOSTA DA TECNNIKA SAI COM A CONTRATANTE E O FELIPE (decisão do operador, todas as obras).**
  - **Frase:** *"o padrão é só minha assinatura. Pode tirar do Sócio R."* (DO-113). Antes, a mesma decisão foi tomada no
    Obra R (27/11) e nesta obra (DO-112), e a skill seguia pedindo três assinaturas.
  - **Regra:** duas assinaturas — contratante e Responsável Técnico (exemplo), Sócio Diretor. O Sócio R não assina proposta.
    Gerador antigo copiado como base (088, Obra R, Construtora I, pacote Construtora C) traz as três: tirar. Proposta de outra empresa do grupo
    segue com os signatários dela (`--assinaturas`).
  - *Mecanismo:* `validar_proposta.py` sem `--assinaturas` exige o operador e reprova "Sócio da Empresa R" (provado na emissão
    superada desta obra); modelo `proposta_v2_referencia.py` e geradores da squad com a largura do card pelo número de
    signatários.
- **R62.4 — PROPOSTA ALTERADA DEPOIS DE COPIADA PARA A PASTA DA OBRA E ANTES DO ENVIO: A ANTERIOR VIRA "(superada)", SEM
  APAGAR.**
  - **O que aconteceu:** a R00 com três assinaturas já estava em `01 - Proposta/` quando o operador mandou tirar o Sócio R.
  - **Regra (aplica R35.3 e o precedente do Obra R):** renomear a anterior para `… - R00 (superada).pdf`, na squad e na
    pasta da obra, e emitir a nova com o mesmo número de revisão, dizendo ao operador que isso supõe que nada foi enviado. Se
    já saiu, é R01 com gerador novo (R48.7). Nunca apagar nem sobrescrever.
  - **A alternativa pronta custa uma linha:** a dúvida de assinatura foi como pergunta, com a chave `ASSINA_SOCIO_R` no
    gerador (R61.6).
- **R62.5 — PARA GERAR A PROPOSTA, PERGUNTAR SÓ O QUE MUDA O DOCUMENTO; O QUE A SQUAD ACRESCENTA VAI LISTADO NA ENTREGA.**
  - **Perguntado (uma vez, em bloco):** papel da destinatária, forma de pagamento, prazo e o item opcional de escopo
    (ar-condicionado). O gás veio do operador no meio da sessão.
  - **Não perguntado, porque não muda a proposta:** cidade e concessionária ("concessionária local"), nome de quem assina a
    ART ("ART dos projetos, registrada no CREA") e alíquota do imposto. Ficam como pendência do projeto no `state.json`.
  - **Acrescentado sem pedido e dito na entrega (estende a A2.7 da skill):** reunião de alinhamento, uma rodada de ajustes,
    alteração de arquitetura orçada à parte, itens não incluídos, formato de entrega sem DWG, validade de 15 dias.
  - **Planta com o programa em texto:** `pdftotext -layout` deu áreas, ambientes, esquadrias e notas; para a proposta bastou.
    O desenho não foi conferido em imagem, e isso foi dito ao operador. No projeto, a prancha vai a frente isolada (R8.1).
- **R62.6 — GERADOR v2 DE 4 PÁGINAS: QUATRO ARMADILHAS ACHADAS NA CONFERÊNCIA.**
  - **Base normativa duplicada:** o bloco `pg_condicoes` copiado do Obra R imprime a base normativa quando o dicionário tem
    a chave `normas`. Bloco de normas em outra página usa chave própria. Só a imagem da página mostrou; o validador aprovou.
  - **Número separado da unidade:** "4,80" ficou numa linha e "m²" na seguinte, num card estreito. Usar espaço inseparável
    (U+00A0) entre número e unidade; vale em `drawString` e em `Paragraph`.
  - **Termo de conferência que quebra de linha dá falso "AUSENTE":** em `--presentes`, usar termo curto, que não quebre.
  - **Página no limite:** sobra de 0,3 mm passa na trava, mas qualquer palavra a mais estoura; cortar texto até ter folga.
  - *Mecanismo:* `validar_proposta.py` mais as páginas em imagem, todas, a cada regeração (regra 14 da skill).

## Categoria 63 — EAP entregue revista para a estrutura de locais do cliente, com as perguntas do orçamento (Obra U Construtora C, 02/12/2026)

O orçamento da Construtora C (Leandro) avaliou as entregas e pediu três coisas:
- dividir a EAP em **Subsolo e Captação Pluvial · Térreo e Reservatório · Implantação · Torre A … F**, no lugar de Implantação + Torres;
- confirmar a "base de insumos" usada, porque a nomenclatura pareceu divergente;
- explicar "1 verba de R$ 200.000" do gerador, e se é um gerador para todas as torres.

O operador achava que a base era a mesma de todas as obras Construtora C e que nunca tinham recebido base de insumos da Construtora C.

Resultados:
- **EAP R03:** 10 locais, total igual ao da R02 (R$ 13.243.529,78 com perdas; material R$ 13.100.381,52, 1.958 itens), todos os gates.
- **Rascunho de resposta:** em `reports/eap-r03/resposta-leandro-eap-r03.md`.
- **Mecanismos:** em `reports/eap-r03/`:
  - `locais_r03.py` (régua);
  - `rateio_novo()` no `dados.py`;
  - montador com N locais;
  - `memoria-rateio-por-prancha.md`.

- **R63.1 — LOCAIS NOVOS PEDIDOS DEPOIS DA ENTREGA: REPARTIR CADA LOCAL ANTIGO PELA PRANCHA DE CADA LINHA, SEM RELEVANTAR.**
  - **Quantidade:** a de cada local antigo continua a da planilha entregue. Só se reparte entre os locais novos, pelo peso
    das linhas do levantamento (`linhas.json`: qtd × multiplicador). Nos cabos, o peso são os metros × repetições de
    `cabos_linhas.json`, pela mesma chave do Consolidado de compra (especificação, bitola, função).
  - **Travas:** o total da EAP fica idêntico ao da revisão anterior e nenhum local antigo fica sem linha.
  - **Régua:** o local é o pavimento da PRANCHA, e ela se escreve num módulo só (`classificar()`), com a opção duvidosa como
    chave (aqui, os 17 aptos do térreo da Torre C: no Térreo ou na torre, ≈ R$ 175 mil).
  - **Na conversa com o cliente:** a opção escolhida vai dita no e-mail, com a oferta de inverter.
  - **Conferência:** a memória prancha → local, com valor, fica na pasta da EAP.
- **R63.2 — A VISTA DECIDE O PAVIMENTO, NÃO O TÍTULO DA FOLHA; PLANTA DE VÁRIOS PAVIMENTOS SE PARTE PELO MULTIPLICADOR.**
  - **Erro:** o luminotécnico de circulações tem título "Planta Circulação Subsolo, Térreo e Pvto Tipo" e uma linha por
    vista. A primeira régua testava "SUBSOLO" no título e mandou a "vista PVTO TIPO" da Torre D para o subsolo.
  - **Achado:** lendo a memória por prancha, depois da 1ª rodada do Excel, que foi descartada.
  - **Regra:** antes de rodar o Excel, listar cada título de prancha (local antigo → local novo) e ler a lista inteira, com
    olho em três casos:
    - título que cita vários pavimentos;
    - prancha "TÉRREO, 02 E 04" (multiplicador 3 → 1/3 no térreo);
    - "térreo" que não é o térreo do embasamento (E e F: o térreo da torre é o 1º pavimento, nível +8,34).
- **R63.3 — MODELO COM 8 LOCAIS NO MAPA: COLUNAS NOVAS SEM QUEBRAR AS FÓRMULAS.**
  - **Mapa:** `ListColumns.Add` logo depois da 8ª coluna de local (Σ Rateio e auxiliares vão para a direita), com o formato
    da coluna vizinha.
  - **EAP:** colunas inseridas ANTES da última torre (L), para o `SUM(E:L)` do TOTAL de cada linha crescer sozinho; a
    coluna K é copiada só nas linhas da EAP (seções 02 e 03 intocadas).
  - **Posições:** TOTAL, Tipo, indicadores e custo por unidade são calculados pelo número de locais e de locais comuns
    (`ncomuns`), nunca por letra fixa. No visual, a coluna do TOTAL se lê do cabeçalho.
  - **Travas:**
    - TOTAL de toda linha manual = `SUM(E:último local)`;
    - cabeçalho da EAP = locais dos dados;
    - Σ dos locais = painel;
    - custo da unidade = torre ÷ unidades + comuns ÷ 369.
- **R63.4 — REVISÃO DA EAP ≠ REVISÃO DO LEVANTAMENTO NOS TEXTOS.**
  - **Antes:** o gerador trocava todo "R00" pela revisão da EAP. Na R02 as duas coincidiam, e a menção ao documento de
    Análise Crítica ficou "(R00)" quando ele já era R02.
  - **Agora:** os textos que falam das planilhas usam `§REVLEV§`/`§EMILEV§` (EAP_REV, EAP_EMISSAO_LEV); os da EAP usam
    R00/data → REV/EMI.
- **R63.5 — "QUAL BASE DE INSUMOS VOCÊS USARAM?": RESPONDER COM A PROVA E PEDIR A BASE DO CLIENTE.**
  - **A prova:** a aba EAP-PADRÃO-Construtora C tem os mesmos 126 códigos no Obra S, Obra V, Obra A, Obra D e Obra U
    (comparados código a código). Ela nasce da "EAP Instalações.xlsx" da Construtora C (pasta `EAP Padrão` do Obra S, ago/2026).
  - **A Lista Global:** os nomes de insumo são a descrição técnica de compra do levantamento. Nenhuma base de insumos do
    cliente foi recebida.
  - **O que explica a percepção:** as descrições do Obra U são mais longas que as do Obra S (média de 84 × 51 caracteres;
    59 % com complemento depois de "—"). Há também 6 pares de nomes quase iguais que a conferência de coerência aponta
    (aviso D).
  - **Resposta:** pedir a base de insumos do cliente (código + descrição do sistema de orçamento) e oferecer uma coluna de
    código Construtora C ao lado da descrição técnica, em vez de renomear itens.
- **R63.6 — PREÇO ESTIMADO DE EQUIPAMENTO NÃO É VERBA: RESPONDER COM O QUE O PROJETO ESPECIFICA E ONDE ESTÃO OS ITENS
  COMPANHEIROS.**
  - **O gerador:** R$ 200 mil é o preço estimado do grupo gerador (sob cotação, faixa 160–250 mil). Pelo memorial e pelo
    unifilar ELE-006, é um gerador único de 150 kVA para o condomínio.
  - **Cargas:** QD-G com os 5 quadros de elevadores (A, B, C, D, E/F) e os 2 portões; bomba de incêndio pela seção de 63 A
    do QTA.
  - **Itens companheiros:** QTA com USCA na linha de quadros gerais (R$ 25,1 mil); cabos e eletrocalhas da rede do gerador
    nas linhas próprias.
  - **Regra:** a resposta cita a fonte do projeto, as cargas e as linhas companheiras. Mudança de escopo (gerador por torre,
    mais cargas) é mudança de projeto, dita como tal.
  - **Conferência no PDF antes de ir ao cliente (pedido do operador, 02/12/2026):** o primeiro rascunho saiu de segunda mão
    (relatório da frente e `quadros.json`). Lido o memorial (`019-ELE-PL-000-MGER`), o unifilar (`019-ELE-PL-006-DQTA`), o
    quadro de cargas e o unifilar executivos (`019-ELE-PE-006/007`) e a planta (`019-ELE-PL-007`), duas frases mudaram:
    - **Cargas:** o memorial não lista as cargas ("combate a incêndio e cargas de emergência"); a lista vem do QTA (SCI 63 A e
      cargas essenciais 225 A) e do QD-G.
    - **Localização:** o gerador fica na "sala de geradores" de 10,41 m², ao lado da medição da Torre B, e não "na Torre B".
    - **Regra:** a afirmação sobre o projeto que vai ao cliente se confere na prancha, com nome e revisão. O que não estiver
      escrito no projeto (ex.: "o resto fica fora do gerador", tirado por exclusão das saídas do QTA) se diz como conclusão.
- **R63.7 — DATA GRAVADA PELO EXCEL VIA COM VAI COMO TEXTO; NA RODADA COM DIA ATÉ 12, ELA VIRA OUTRA DATA.**
  - **O que aconteceu:** a aba INÍCIO da EAP R03 mostrou "12/02/2026" para a emissão de 02/12/2026. O `Value2 = '02/12/2026'`
    foi lido como data americana (12 de fevereiro). Nas revisões anteriores a data era 19/11 e 27/11, e dia acima de 12 não
    pode ser mês: o erro só apareceu agora.
  - **Regra:** toda célula que recebe data como rótulo leva apóstrofo ou `NumberFormat = '@'` antes do valor. A conferência
    procura células com tipo data nas abas entregues (não deve haver nenhuma onde se escreveu texto).
  - *Mecanismo:* `ux_eap.ps1` (`Txt 'L5' ("'" + $Emissao)`).

## Categoria 64 — Reengenharia que muda rota ou montagem, explicada em 3D, em corte e sobre a arquitetura (Residencial Obra D, nota TNK-202612-105 R00, 04/12/2026)

A orçamentista da Construtora C recebeu o Relatório de Reengenharias TNK-202611-087 R01 e não conseguiu enxergar duas propostas:
- **RE-ELE-40** (R$ 183.820): "como que eu vou subir direto se o pavimento de cima tem vaga de estacionamento?";
- **RE-TEL-05** (R$ 1.372,80): "queria uma foto ou entender melhor".

O relatório mostrava as duas só em planta. A resposta foi uma nota de esclarecimento em PDF, com oito figuras, e três rodadas
de correção do operador:
- a primeira rota da RE-ELE-40 subia na cabeceira das vagas 69/70 ("tá criando uma prumada no meio do pavimento");
- a rota pela área técnica precisou de 3D, corte e arquitetura ("não pode restar dúvida");
- a prancha da RE-TEL-05 saiu com a eletrocalha contínua por cima da chapa ("ela para na parte de baixo e começa de novo na
  parte de cima").

Ao fechar, o operador fixou o nível: **"o nível de clareza tem que ser esse para cima: corte 3D, estudo, análise de projeto.
Isso tem que ser salvo como regra da squad das próximas reengenharias que necessitam de uma visão, de entender, que envolvem
mudança."** (DO-128, regra geral).

- **R64.1 — REENGENHARIA QUE MUDA ROTA, POSIÇÃO OU MONTAGEM: CORTE 3D, ESTUDO E ARQUITETURA, DESTE NÍVEL PARA CIMA.**
  - **De onde vem:** decisão do operador de 04/12/2026, para toda obra (DO-128). Reforça a R58.8 (clareza antes de tudo).
  - **Quando vale:** a RE que muda por onde passa, onde fica ou como se monta alguma coisa, e toda pergunta do cliente do tipo
    "como isso se executa?". O croqui sobre a prancha (R56.16) continua sendo o mínimo para a validação do operador; no
    relatório e em nota ao cliente, vale o piso abaixo.
  - **O piso (o que a nota do Obra D tem):**
    - estudo de alternativas sobre a arquitetura, antes de desenhar (R64.2);
    - corte em três dimensões, em escala, com o que sai do projeto e a proposta lado a lado ou em cores;
    - a proposta desenhada sobre o corte e sobre as plantas de arquitetura do próprio projeto, com código e revisão da prancha;
    - a vista de quem está no lugar (a garagem vista de dentro, o shaft com a porta aberta);
    - o zoom do ponto de montagem, com cotas e itens numerados ligados a um quadro (R64.4);
    - a prova, no projeto, da condição que sustenta a proposta (R64.5);
    - a tabela que liga o desenho ao cálculo: comprimento desenhado × comprimento considerado, e a conta do valor (R64.8).
  - **Teste de pronto:** quem nunca viu a obra bate o olho e explica a proposta de volta, sem perguntar (R64.6).
  - *Leitura da squad (não é frase do operador):* o piso é o conjunto acima; a RE simples de troca de material, que não
    muda rota nem montagem, segue com o cartão e a prova de sempre.
  - *Molde:* `data/projects/obra-d/reports/esclarecimento-reengenharias/` (`build.py`, `work/fig_*.py`).
- **R64.2 — ROTA NOVA NASCE DE ESTUDO SOBRE A ARQUITETURA DOS PAVIMENTOS ATRAVESSADOS, NÃO DA PLANTA DA DISCIPLINA.**
  - **O que aconteceu:** a subida da RE-ELE-40 foi posta onde a planta elétrica deixava, atrás da vaga 69. O operador
    rejeitou e mandou estudar as folhas de arquitetura do térreo e do intermediário.
  - **Regra:** antes de desenhar, sobrepor as plantas de arquitetura dos pavimentos e o corte, e comparar duas ou três rotas.
    A rota não toca vaga nem área útil, não cria prumada nem furo de laje no meio do pavimento e procura área técnica, shaft
    ou pé-direito duplo. O estudo vai ao operador em uma figura, com a recomendada marcada, antes do desenho final.
  - **O que a rota nova encosta também se diz:** a área técnica faz divisa com a central de gás; o afastamento foi levado ao
    operador como ponto a confirmar com o projetista de gás.
- **R64.3 — ALTURA DO 3D SAI DA SOMA DAS COTAS DO CORTE, LIDA NO RECORTE.**
  - **O erro:** a cota de 5,78 m foi tomada como pé-direito da área técnica. No recorte do corte DD ela é a altura da
    fachada, medida do piso externo. O certo: 2,89 m + laje de 0,20 m + 3,03 m, cerca de 6 m.
  - **Regra:** cada altura do desenho tem a cota parcial e a referência de nível lidas no recorte ampliado; a soma aparece
    no texto da nota, para o leitor refazer.
- **R64.4 — DETALHE DE MONTAGEM SE DESENHA COMO O INSTALADOR MONTA.**
  - **O erro:** eletrocalha contínua, fixada por cima da prancha, com saída lateral. Na obra a eletrocalha termina na borda
    de baixo da chapa e recomeça na de cima; os cabos cruzam a chapa presos com abraçadeiras.
  - **Regra:** antes de desenhar a montagem, escrever em uma frase a sequência do instalador e desenhar a partir dela. O
    detalhe tem vista de frente e corte, material com aparência de material (veio e lâminas do compensado, aba e furos da
    eletrocalha), cotas e a frase da mensagem no próprio desenho ("a eletrocalha termina aqui").
  - **A montagem mexe no cálculo:** a eletrocalha interrompida dispensa as 28 saídas laterais do cálculo (R$ 560,00). A
    consequência vai ao operador com os dois valores; ele decidiu manter R$ 1.372,80 (DO-127).
- **R64.5 — A CONDIÇÃO DA PROPOSTA SE PROVA NO PROJETO, PAVIMENTO A PAVIMENTO, E A MEDIDA DO LUGAR ENTRA NO DESENHO.**
  - **A condição:** a prancha só troca as caixas onde o shaft tem porta. Conferido no quadro de esquadrias de cada
    pavimento: P10 (0,70 × 2,10 m, porta de shaft de giro dupla) do 2º ao 6º e no 8º; no 7º, nenhuma porta de shaft listada.
    A nota mostra o recorte da planta, o da disciplina e a linha do quadro, e diz o que ficou a confirmar e quanto vale.
  - **A medida:** o shaft é um nicho de 0,90 m × 22 cm. A chapa de 1,00 × 0,80 m do relatório não cabia deitada e foi
    desenhada em pé.
  - **Regra:** "como indica o projeto" não basta. A nota traz a prancha, a revisão e o recorte, para cada pavimento em que a
    proposta se aplica; o lugar é medido na arquitetura antes de desenhar a peça dentro dele.
- **R64.6 — LEITOR QUE NÃO VIU O TRABALHO LÊ A NOTA ANTES DO OPERADOR.**
  - **O que ele achou (10 pontos):** pavimento com dois nomes (1º pavimento no elétrico, térreo na arquitetura); elemento
    tracejado sem legenda; soma de alturas que não fechava; figura sem norte; shafts sem referência; comprimento sem
    composição; jargão ("rebatida", "tronco comum"); rótulo sobre linha.
  - **Regra:** frente nova, sem o histórico, recebe só o PDF e a pergunta "o que você não entendeu?". Cada figura leva
    norte, nome de ambiente como no projeto, legenda para tudo o que está desenhado e letras ou números que ligam a figura
    ao quadro. Prédio não construído é "do projeto" ou "previsto", nunca "existente".
- **R64.7 — FIGURA EM ESCALA PELO MOTOR DE DESENHO DA SQUAD, ABERTA E LIDA DEPOIS DE GERADA.**
  - **O motor:** `scripts/eng3d.py` (axonométrico em SVG por camadas: caixa, face, linha, prisma, cota, chamada, bola
    numerada; `ajustar` encaixa a cena na área; `K` escala os textos para a página A4). A geometria vem das plantas e do
    corte, em metros; posição que o projeto não dá é marcada "indicativa" na legenda.
  - **Convenção:** vermelho é o que sai do projeto, verde é a proposta, cinza e azul são o que fica; parede da frente em
    transparência; pessoa e carro dão a escala.
  - **Conferência:** cada figura é aberta depois de gerada (rótulo cortado, sobreposição, folha de porta encobrindo o
    assunto) e relida no PDF em tamanho de página, com texto de 5,5 pt ou mais. As figuras passam pelo OCR de termos (R49.9).
  - **Contexto:** prancha inteira não entra no contexto do coordenador (R8.1). O trecho se acha com `pdftotext -bbox` e se
    recorta com `pdftoppm -r R -x -y -W -H`.
- **R64.8 — NOTA DE ESCLARECIMENTO COMPLEMENTA O RELATÓRIO SEM MEXER NO VALOR, E DIZ O QUE MUDOU NO DESENHO.**
  - **Regra:** a nota tem código próprio, abre dizendo que os valores do relatório permanecem e traz a tabela que reconcilia
    o desenho novo com o cálculo (16,07 m e 39,07 m desenhados contra 16,63 m e 43,03 m considerados). Quando o detalhe
    mostra que o cálculo tem item a mais ou a menos, a nota mantém o valor do relatório, explica a diferença e a decisão de
    atualizar é do operador.
  - **Carimbo e envio:** carimbo neutro até o operador dizer quem assina; a squad não envia ao cliente.

## Categoria 65 — Cadastro do cliente: a EAP que a analista não conseguiu cadastrar (Residencial Obra D, EAP R03 → R04, Construtora C, 07/12/2026)

> A analista de orçamento da Construtora C tentou casar a Lista Global da EAP R03 com a base de insumos do ERP deles e devolveu 144 itens
> (R$ 255,6 mil) como pendência: 45 "indicar bitola", 68 quadros "indicar dimensões e material", 6 peças que não existem no
> mercado (junção 100×40), 5 "separar materiais", 7 "soldável ou esgoto?" e 13 outras. Outros 798 ela casou à mão. O operador:
> "a gente comeu muita bola ali". Frentes por disciplina reabriram cada item pelo modelo BIM (IFC), pela lista de material do
> projetista e pelas pranchas; recontagem às cegas de 15 itens não achou erro de frente.

- **R65.1 — BASE DE INSUMOS DO CLIENTE É BASE DO LEVANTAMENTO; A CORRELAÇÃO VAI EM COLUNA, SEM MUDAR A NOSSA DESCRIÇÃO.**
  - **Decisão do operador (DO-130):** com a lista de insumos do cliente em mãos, a Lista Global ganha colunas «Cód. insumo»,
    «Descrição no cadastro» e «Correlação com a base»: «Na base» com o código, ou «Não consta na base — cadastrar» com a descrição
    proposta no padrão dele (Construtora C: "Peça | Material | Bitola"). A descrição do levantamento não muda.
  - **Por quê:** a analista gastava a conferência casando descrição por descrição. Cadastro novo só para o que de fato não existe.
  - **Como:** a base da Construtora C está em `data/projects/obra-d/reports/revisao-construtorac-cadastros/entrada/insumos_construtorac.json`; a
    correlação que ela já fez à mão (aba SUGESTÕES V01, colunas I/J) se reaproveita. Nas obras Construtora C novas, a frente escreve a
    peça já no padrão do cadastro e anota o código.
- **R65.2 — DÚVIDA DE ESPECIFICAÇÃO VIRA PREMISSA INFERIDA, COM "A CONFIRMAR COM O PROJETISTA".**
  - **Decisão do operador (DO-129):** não deixar item só como pergunta. Inferir a especificação mais provável (projeto, norma,
    catálogo; faixa usual → valor central dito), completar a linha e escrever a premissa com a disciplina e a folha.
  - **No Obra D:** 26 premissas (vazão do hidrômetro DN50 pela NBR NM 212, pressostato KP 36 pela altura manométrica,
    parede do cobre pela ASTM B280 citada no memorial, caixa do quadro que comporta os módulos do unifilar etc.).
- **R65.3 — RESPOSTA ITEM A ITEM NA PLANILHA DO CLIENTE (DO-131).** A planilha de pendências dele volta com colunas novas: o que
  foi feito, as linhas da revisão nova que carregam o item e o que fica pendente, em texto de cliente (R6.11, R57.3).
- **R65.4 — "Ø A DEFINIR" E QUADRO SEM INVÓLUCRO NÃO SAEM.** As 144 nasceram de quatro causas:
  1. conexão cuja bitola a leitura do desenho não pegou (tubo sob outro em planta) somada numa linha "Ø a definir";
  2. nome da família do modelo usado como descrição ("Curva 90° e 45°", "Conexão Auxiliar"), sem medida nem ângulo;
  3. material tirado da cor do PDF ("soldável DN100" que era esgoto) e tê/junção criado por cruzamento em planta (100×40);
  4. quadro descrito pelos circuitos, sem a caixa — a lista de material do projetista (EPM-ELE-PE-001-LM) dava cada caixa
     (material, embutir/sobrepor, fileiras × módulos, A×L×P) e o levantamento não a leu. Ao ler, 12 quadros estavam
     precificados com outra caixa (Q1P-CD1 como armário 1000×800×300 para uma caixa 80×60×15) e 51 com mais módulos.
  - **Trava:** `scripts/sanidade-texto.py` T9 (medida em aberto: "a definir", "não lido", "não identificado", "conforme
    derivação", "símbolo da prancha") e T10 (quadro ou painel sem A×L×P ou módulos), ERRO; agora lê também a aba LISTA GLOBAL
    das «EAP - *.xlsx». Na R03 acusa 90. Teste na `scripts/regressao.sh` (5b2).
  - **Fonte que resolve primeiro:** a lista de material do projetista e o IFC da disciplina (a conexão tem família e série; o Ø
    sai do tubo ligado ou da geometria). Em esgoto, o Ø do IFC bateu 95 % com o que o desenho já tinha lido (4.925 × 269).
- **R65.5 — PEÇA ABERTA QUE JÁ EXISTE NA LISTA SOMA NA LINHA EXISTENTE.** Na revisão, a peça aberta que a Lista Global já tem
  (mesmo código do cliente, mesma unidade, mesmo código EAP) soma a quantidade na linha existente, com o preço dela; em outro
  código EAP, copia a descrição e o preço (R44.1). Só a peça que não existe pede preço novo. Tubo em metro volta a barra.
- **R65.6 — CONFERÊNCIA DE CADASTRO E MERCADO ANTES DE FECHAR EAP OU LEVANTAMENTO (DO-132).**
  - **O que confere:** (1) existe hoje no catálogo de um fabricante, com diâmetro, série, rosca e redução certos — descontinuada
    vira substituto com fonte; (2) especificação completa, nada genérico; (3) origem no projeto; (4) quantidade EAP × lista do
    projetista × modelo, com número; (5) peça que o desenho não mostra (redução, transição, bucha) existe de fato no traçado.
  - **Saída (decisão do operador):** roda inteira sem ele; só sobe o item que (a) muda custo ou compra, (b) foi decidido sem
    base clara, (c) não existe no mercado e precisa de substituto ou (d) diverge entre projeto e EAP sem correção. O resto vai
    resolvido para o anexo.
  - **No Obra D R04, depois das 144 da Construtora C:** a conferência ainda acha 7 peças fora de catálogo herdadas da R03 (tubo de
    esgoto 25 e 32 mm, luva SR 32, tubo e tê SR 200, tê 32×32). Na Tigre, esgoto série normal vai de DN 40 a 200, série
    reforçada de DN 40 a 150; a bucha CPVC 73×35 (22850270) e a 73×22 saíram de linha; a luva de transição CPVC 28×3/4"
    existe (22851675) — "não achei na loja" não é "não existe".
  - **Mecanismo:** `scripts/conferir-cadastro.py` (K1–K6) sobre `data/catalogo-series-comerciais.yaml`; seção na
    `tasks/montar-eap.md` e item nas regras da casa da skill; teste 5b3 na `scripts/regressao.sh`.
- **R65.7 — LINHA QUE SUBSTITUI UM ITEM HERDA A PERDA EMBUTIDA (mesma unidade).** Na R04 do Obra U, os 56 cabos só ganharam a
  descrição completa e a linha nova saiu com perda embutida zero: a perda do rolo, que já estava na compra, foi cobrada de novo e as
  perdas da EAP foram de R$ 143 mil para R$ 409 mil. A camada de revisão copia a `embutida` do item de origem quando a unidade é a
  mesma (`eap-r04/dados.py` do Obra U). Conferência: perdas da revisão × perdas da anterior; salto acima de 10 % sem item novo de
  perda é erro até prova em contrário.
- **R65.8 — PONTO ELÉTRICO SÓ SOBE EM CONJUNTO POR CAIXA, COM CORRENTE E TIPO; LEITURA POR RÓTULO NÃO SERVE (Obra U, Torre D, 08/12/2026).**
  A frente da Torre D leu as folhas pelo PDF e contou a tomada pelo rótulo do circuito («T4») e não pelo símbolo: saíram 1.069
  «tomadas 10 A ou 20 A» e 656 «interruptores» sem tipo, enquanto as outras torres saíram em conjuntos. O operador recusou («se
  conseguiu nas outras torres, por que na D não?»). Refeito pelo símbolo, a conta mudou: 1.323 tomadas (a 2ª tomada da caixa e a
  caixa sem rótulo próprio não eram vistas), 624 interruptores (losango cheio contado 2×) e 45 cigarras que não estavam em linha
  nenhuma. Regra: tomada se conta pelo triângulo, com o círculo de 20 A; interruptor pelo losango (cheio = paralelo); módulos se
  agrupam pela caixa e sobem como «Conj. c/ … c/ Placa 4"X 2"» (4 a 6 módulos = 4"X 4"). Linha com «10 A ou 20 A» ou interruptor
  sem tipo é medida em aberto (trava T9) e não fecha o levantamento. Script e prova: `levantamento/r00/ele-d2/conjuntos-r04/`.
  Na Torre C, recontada do mesmo jeito, não havia a contagem dupla, mas havia outros erros de leitura do símbolo: 96 pulsadores
  (losango com «C») lançados como simples, caixas desenhadas separadas juntadas por terem a mesma altura, tomada a 2,10 m
  (triângulo cheio) lida como paralelo e tomada a 0,30 m lida como cigarra (`ele-c2/conjuntos-r04/`). Conferir por símbolo
  e por caixa em todas as torres antes de fechar, não só na torre que deu problema.
- **R65.9 — RESPOSTA DO OPERADOR NA PÁGINA VIRA ARQUIVO DE RESPOSTAS E VOLTA ESCRITA NA FICHA (DO-133, 08/12/2026).** As respostas
  da página de conferência se leem na coleção «respostas» e viram `respostas_operador_r04.json` da obra (retirar, preço, somar,
  consideração, busca); o gerador da EAP aplica esse arquivo depois do plano, e a ficha ganha «Como ficou na EAP». Texto que vai
  para o cliente não leva «operador» nem nome interno (a trava de termos da EAP barra).
- **R65.10 — VISUAL DA REVISÃO SE CONFERE POR FOTO DA TELA, ABA POR ABA, CONTRA A REVISÃO ANTERIOR.**
  (Obra D R04, 08/12/2026.) O operador achou «o design e a formatação todos cagados» na R04. Quatro defeitos que nenhuma trava pegava:
  (a) todas as abas diziam R03, porque a troca de texto do modelo (R05 → R03, 16/10 → 11/11) e três literais do montador
  estavam presos na revisão anterior; (b) a data da capa saiu 12/07/2026, porque o Excel leu «07/12/2026» como data americana
  (a R63.7 de novo, agora na capa); (c) as 3 colunas novas da Lista Global (correlação com a base Construtora C) ficaram fora da faixa
  do título, e o destaque «Não consta» não pintava: a linha que dava a cor tinha ficado depois de um «#» de comentário na
  mesma linha do PowerShell; (d) nome da parcela da reconciliação cortado. Regra: revisão e data vêm de parâmetro, nunca de
  literal da revisão anterior; data vai como texto (NumberFormat '@'); coluna nova entra na faixa do título e no estilo da
  tabela; e, antes de entregar, `scripts/excel-fotos-abas.ps1` fotografa o topo de cada aba para comparar com a revisão
  anterior, olhando a imagem. Aplicado também na R04 do Obra U (`eap-r04/acabamento_r04.ps1` nas duas obras).
- **R65.11 — CORREÇÃO DE UMA TORRE EM LINHA DA LISTA GLOBAL DIVIDIDA COM OUTRAS: DIFERENÇA NO LOCAL DA FOLHA.**
  (Obra U, Torre C, 08/12/2026.) Os conjuntos da Torre C estão em linhas que somam todas as torres («Conj. c/ 1 Tomada 2P+T 10A/250V c/ Placa
  4"X 2"» tem 5.327 cj). A correção entra como diferença por descrição e por local: a folha 301 (térreo da C) é o local
  «Térreo e Reservatório», as demais «Torre C». A diferença soma na linha com o rateio daquele local (fusão com quantidade
  negativa tira só a parte do local); linha que zera sai; a descrição da frente perde o sufixo de zona («— aptos», «— área
  comum») para achar a linha; placa 4"X 2" que a revisão já trocou para 4"X 4" se acha pela variante. A diferença por folha
  sai da recontagem inteira da folha contra o `itens.json` da frente, não da lista parcial «antes». Conferência: parte de
  cada local ≥ 0 depois da diferença, e a soma das diferenças × preço = efeito no material (+ R$ 148,92 na C).
- **R65.12 — «NÃO CONFIRMADO» PORQUE A BUSCA ACABOU NÃO SE ENTREGA: REFAZ ANTES, E O FATO DE CATÁLOGO ACHADO VAI PARA A TRAVA
  (Obra U, 08/12/2026, DO-139).** O operador corrigiu a premissa «onde a busca na web acabou, o item ficou não confirmado»:
  refazer. Refeita (32 peças), seis medidas da EAP não existiam como estavam: válvula UGV-1 3/4" × 3/8" (é 3/4" NPT × 5/8"
  UNC); fusível HH 15 kV 32 A (é 31,5 A, classe 17,5 kV); caixa de alumínio de 15 cm de fundo (é 10 cm); barra chata de
  cobre 25 mm² (a menor é 40 mm²); canhão Tholz Ø50 em ABS (só inox 316); e confirmou o que a R04 já tinha trocado
  (corrugado de PVC só até 1"; distribuidor com registro só em módulos de 2 a 4 saídas; conector de gás multicamada só BSP;
  Jackwal só até 1/2"; Aliança 76506/5 fora do catálogo). Regra: «não confirmado» só fica quando o fabricante foi procurado e
  não respondeu, com o lugar onde se procurou; e cada fato de catálogo achado entra em `data/catalogo-series-comerciais.yaml`
  (medidas_inexistentes), que o `conferir-cadastro.py` acusa (K4) em qualquer obra.

- **R65.13 — PADRÃO DE ENTREGA DA EAP: O OBRA U R04 EDITADO PELO OPERADOR, JÁ ACABADO (Obra A R02, 09/12/2026, DO-140; substitui a R50.7).**
  O operador acabou à mão a EAP R04 do Obra U porque a squad entregava a EAP sem acabamento; usada como modelo, a R02 do Obra A saiu
  pronta e virou o padrão de toda EAP, em qualquer obra, nova ou revisão. O que a EAP entregue tem de ter, sem edição manual depois:
  (1) design claro da Construtora C (faixa de título petróleo, células de preenchimento em areia, fórmulas em teal), selo da revisão e data por
  parâmetro em todas as abas e «↩ Início»; (2) aba INÍCIO como painel (total, material com perdas, mão de obra, conferência, três
  passos, valor por disciplina, mapa das abas); (3) PREENCHER com o que a obra informa (pendentes contados) e a reconciliação com as
  planilhas de levantamento (planilhas ± revisão = material levantado; + verbas + perdas = material da EAP, com o ✔); (4) EAP com os
  cartões, os indicadores por local (total, %, unidades, custo por unidade e custo total da unidade), colunas auxiliares ocultas e
  quebras de página nas seções; (5) LISTA GLOBAL com o bloco «BASE Construtora C» no topo (total de itens, um cartão por situação e o gráfico),
  a correlação com a base do cliente em P a R, texto quebrado por coluna e as colunas técnicas (J a O) ocultas; (6) MAPA com texto
  quebrado; (7) CONSIDERAÇÕES com «Prever Verba» ligado à verba, e verba opcional fora do total quando o operador tira; (8) todas as
  abas em visualização de quebra de página, com área de impressão. Implementação de referência: `data/projects/obra-a/reports/eap-r02/`
  (`acabamento_r04.ps1` reproduz o acabamento à mão). Gate: fotos de cada aba (`excel-fotos-abas.ps1`) contra o Obra U R04 e contra a
  revisão anterior da obra, olhadas antes de entregar (R65.10); conteúdo também: consideração que a revisão tornou falsa se reescreve.

## Categoria 66 — Instruções Técnicas do Corpo de Bombeiros de SP, edição 2026, como base da squad (09/12/2026)

- **R66.1 — OBRA EM SP SE RESPONDE PELAS ITs 2026 DO CBPMESP E PELO DECRETO 69.118/2024, COM ITEM E PÁGINA (DO-141).**
  A Portaria CCB-021/812/2026 (DOE 07/12/2026, vigente na publicação) atualizou todas as ITs, menos a IT-01 e a IT-34 (seguem
  2025) e a IT-46 (> 150 m, não publicada), e revogou 8 pareceres que entraram nas ITs (reserva de hidrantes, crimpagem,
  elevador de emergência, fotovoltaica, entre outros). A portaria não descreve as mudanças: o que mudou se acha comparando com a
  edição anterior (feito para IT-09, IT-11, IT-13, IT-15 parte 9 e IT-41; as demais estão «não comparada» na ficha). Base:
  `data/normas-sp-cbpmesp/` (LEIA-ME, INDICE por assunto, MEDIDAS-POR-OCUPACAO, ficha por IT); PDF, texto extraído, portaria e
  o Decreto 69.118/2024 com as tabelas legíveis em `$MVC_BIBLIOTECA/normas/cbpmesp-it-2026/`. O decreto (Tabelas
  5, 6A–6M e 7) diz QUAIS medidas a edificação exige; as ITs dizem COMO. Ficha é resumo: confirmar na letra antes de afirmar, e
  nunca citar a edição 2025 como vigente. Exemplos do que a 2026 decide: A-2 não exige chuveiros (Tabela 6A não tem a linha);
  A-2 tem alarme sem detecção até 30 m (nota 3); RTI de hidrante por tabela (IT-22 Tabela 3), sem fórmula; damper corta-fogo
  por fusível ou detecção em qualquer ocupação (IT-09 4.3.7.3); antecâmara pressurizada no residencial a partir de 120 m
  (IT-13 4.1.6.8 a). A página do DOE monta o texto por script; a API pública `do-api-web-search.doe.sp.gov.br/v2/publications/<slug>`
  devolve o texto e os anexos, e o decreto está na ALESP.

- **R66.2 — IT-41/2026: RECARGA DE VEÍCULO ELÉTRICO MUDOU EM RELAÇÃO À VERSÃO DE MARÇO/2026 (Portaria CCB-003/970/2026).**
  O SAVE passou ao item 7. Desligamento automático pelo alarme passou de obrigatório a **recomendado** (7.7.4); a chave local
  junto às estações saiu; o botão de pavimento (cogumelo vermelho com trava, 0,90–1,80 m) fica a ≤ 5 m da entrada principal, da
  entrada da garagem e do acesso às escadas, ou um só na portaria com vigilância (7.6, 7.7, 7.7.1); DR ≤ 30 mA próprio por ponto,
  tipo A ou F só com detecção CC de 6 mA, sem DR compartilhado (7.8.1); DPS em qualquer ocupação (7.8.2); proibido ligar no
  disjuntor geral do padrão de entrada **inclusive em unidade individual**, com disjuntor próprio na derivação (7.8.3); saída
  única: nenhuma vaga com estação no raio de 5 m da porta de saída (7.10); cada wallbox é um SAVE (7.3); ART com o SAVE
  explícito e estudo de demanda e curva de carga (7.11); micromobilidade só em área própria da garagem, modo 2 com IC-CPD
  (7.5.1–7.5.6). Existentes: o item 7 inteiro na renovação do AVCB (3.3). Novos itens: fotovoltaica (8), GMG (9; só a gás não
  é de emergência, 9.2.1), BESS (10). O agente `ev-mobility-specialist` foi atualizado item por item.

- **R66.3 — TANQUE DE DIESEL DO GERADOR: A IT-25 E A IT-41 2026 NÃO BATEM ACIMA DO TÉRREO.** A IT-25 parte 2, 17.1.3 b, limita
  a 250 L por área compartimentada acima do térreo; a IT-41 admite até 3.000 L (9.3.1.4) ou 5.000 L compartimentado (9.3.2.1.7)
  no pavimento logo acima do térreo. Na drenagem, a IT-25 20.6.9 a dispensa a bacia externa abaixo de 20 m³ e a IT-41
  9.3.2.1.6 exige bacia à distância. Em subsolo as duas dão 500 L. Em projeto: tanque no térreo, ou consulta ao CBPMESP antes de
  passar de 250 L acima do térreo; na análise crítica, apontar o conflito em vez de escolher uma das ITs.
