# Changelog - MEP Value Engineering Council

## [Pacote 1.47.0] - 2026-12-10

Pacote completo e agnóstico de marca: instalador único e as três skills que ficavam fora.

### Added
- `ferramentas/instalar.py`: cria o `.venv`, instala o `requirements.txt` e as ferramentas do sistema (winget, Homebrew
  ou apt): Poppler, Tesseract com português (tessdata em `ferramentas/bin/tessdata`), CADCraft 0.17.1 do GitHub com
  SHA-256 conferido, ODA File Converter pelo link do fabricante (download com retomada) e LibreDWG. Termina com a
  tabela OK/FALTA/MANUAL e grava `ferramentas/conferencia.json`; `--conferir` só confere.
- `.claude/skills/mvc-relatorio-tecnico/` (era `relatorio-tecnico-pdf`), `.claude/skills/mvc-proposta-tecnica/` (era
  `proposta-tecnnika`) e `.claude/skills/ler-dwg/`, com os exemplos anonimizados.
- `.claude/skills/mvc-configurar-marca/` e `scripts/marca.py` (`conferir`, `amostra`, `mostrar`, `logo`): a marca de
  quem usa em `marca/marca.yaml` (fora do git); exemplo em `marca/marca.exemplo.yaml`.

### Changed
- Relatório, proposta (`gerar-proposta*.py`), análise crítica, lista mestra, painel, bases de texto, checklist e
  diagramas leem nome, cores e logo de `scripts/marca.py`; nenhum nome de empresa fica fixo no código.
- `eletrica_cad.py` acha o CADCraft do instalador; `levantamento-dwg-c1.py`, `cartoes/fotos.py` e as tasks usam o
  `ler-dwg` do pacote.
- `data/company-profile.yaml` aponta para a marca; registros profissionais dos exemplos trocados por `CREA-UF 0000000000`.

## [Pacote 1.46.0] - 2026-12-10

Atualização do pacote independente, da 1.26.0 para a 1.46.0 da squad (as versões 1.27.0 a 1.46.0 estão abaixo).

### Changed
- Coordenador como skill (`.claude/skills/mvc-council-chief/SKILL.md`); especialistas como comando de barra e como
  subagente de frente (`.claude/agents/mvc-*`), gerados por `ferramentas/gerar_comandos.py`.
- Regras por fase em `.claude/rules/mep-licoes-*.md`, com caminhos relativos à raiz do pacote.
- Caminhos da máquina de origem trocados por variáveis (`MVC_PYTHON`, `MVC_BIBLIOTECA`, `MVC_DWG_TOOLS`,
  `MVC_SHX_FONTES`, `CADCRAFT_CLI`, `MVC_DEBUG_DIR`); `RAIZ` da regressão e das referências = raiz do pacote.
- `requirements.txt` conferido pelos imports (entrou `jsonschema`).

### Added
- `exemplo/teste_portao.py`: o portão de entrega reprova uma revisão com cinco defeitos plantados e aprova a corrigida.
- `docs/DIFF-ATUALIZACAO.md`, `docs/entrevista-chief.md` e o dossiê da squad em `docs/`.

### Removed
- Comandos dos agentes arquivados (`/mvc-norms-auditor`, `/mvc-special-systems-specialist`) e o comando do
  coordenador (a skill tem o mesmo nome e vence o comando).

## [1.46.0] - 2026-12-09

Instruções Técnicas do Corpo de Bombeiros de SP, edição 2026 (Portaria CCB-021/812/2026), como base da squad.

### Added
- `data/normas-sp-cbpmesp/`: LEIA-ME (situação legal e como consultar), INDICE por assunto, MEDIDAS-POR-OCUPACAO (roteiro de
  enquadramento com as Tabelas 5, 6A, 6C, 6D e 6G-1 do Decreto 69.118/2024) e 43 fichas (uma por IT; IT 08, 15 e 25 com as partes).
- Biblioteca fora do git: `$MVC_BIBLIOTECA/normas/cbpmesp-it-2026/` com os 56 PDFs da portaria, o texto extraído,
  a portaria e o Decreto 69.118/2024 com as tabelas legíveis.
- DO-141 e categoria 66 de lições (R66.1 a R66.3): ITs 2026 como base de obra em SP; mudanças da IT-41 no SAVE; conflito IT-25 ×
  IT-41 no tanque de diesel do gerador.

### Changed
- `agents/ev-mobility-specialist.md`: IT-41 pela edição 2026 (item 7), com interligação ao alarme recomendada, botão de
  pavimento, DR com detecção CC de 6 mA e raio de 5 m da saída única.
- `agents/fire-protection-specialist.md`, `electrical-specialist.md`, `hvac-specialist.md`, `data/norms-reference.yaml`,
  `data/hvac-referencia.md`, `tasks/levantar-hvac.md` e `config.yaml`: referências das ITs 2025 trocadas pelas 2026 (damper por
  fusível ou detecção, antecâmara a 120 m, garagem com comando manual remoto).

## [1.45.0] - 2026-12-09

Padrão de entrega da EAP e revisão R02 do Construtora V Obra A.

### Added
- **DO-140 e R65.13:** toda EAP sai no formato da EAP R04 do Obra U acabada pelo operador, já pronta; implementação de referência
  em `data/projects/obra-a/reports/eap-r02/`; foto de cada aba contra o Obra U R04 antes de entregar. Substitui a R50.7.
- **Trava de cadastro:** 8 fatos de catálogo novos (sifão de copo 1" × 2", boia de 3", cotovelo PEX 25 × 20, bucha longa 32 × 25,
  bainha de PVC do PEX 25, extintor CO2 20-B:C, redução SR 100 × 50, flange livre 60 × 2" descontinuada); a regra do corrugado de
  PVC acima de 1" reconhece o laranja e o amarelo; caso 5b3 da regressão ampliado.

### Changed
- `tasks/montar-eap.md` 1.2: padrão de entrega no topo; `agents/council-chief.md` e a skill com o princípio «EAP sai pronta».

## [1.44.0] - 2026-12-08

Conferência de cadastro e mercado antes de fechar a EAP e resposta do operador item a item, a partir da análise da Construtora C na EAP do
Residencial Obra D e da revisão do Obra U (R04 das duas obras).

### Added
- **Categoria 65 de lições (R65.1–R65.12):**
  - base de insumos do cliente e correlação em coluna (R65.1–R65.5);
  - conferência de cadastro e mercado antes de fechar a EAP (R65.6, DO-132);
  - linha que substitui herda a perda embutida (R65.7);
  - ponto elétrico só em conjunto por caixa, com corrente e tipo, conferido em todas as torres (R65.8, Torres D e C do Obra U);
  - resposta do operador pela página (R65.9);
  - visual da revisão conferido por foto (R65.10);
  - correção de uma torre em linha dividida (R65.11);
  - busca de mercado interrompida se refaz, e o fato de catálogo vai para a trava (R65.12).
- **Decisões DO-133 a DO-139:**
  - resposta na própria página;
  - anel PEX incluído na conexão;
  - especificação de projeto prevalece na EAP;
  - item genérico não sobe;
  - respostas do PM e do Obra U;
  - busca refeita.
- **Página de conferência (`scripts/pagina-conferencia-cadastro.py`):**
  - em cada ficha: decisão (aceito / com ajuste / não aceito), observação e «Como ficou na EAP»;
  - em cada premissa: confirmo / corrijo.
  - As respostas ficam na coleção «respostas» da página publicada; a cópia fora da página guarda no navegador e baixa um arquivo.
- **`scripts/excel-fotos-abas.ps1`:** foto do topo de cada aba como aparece no Excel, para comparar com a revisão anterior.
- **`data/catalogo-series-comerciais.yaml` → `medidas_inexistentes`:** 9 medidas que não existem no catálogo, de qualquer
  família, todas com fonte. O `conferir-cadastro.py` acusa como K4, e a regressão testa o corrugado de PVC de 2".

### Changed
- **`tasks/montar-eap.md`:** gates da conferência (medida fora do catálogo, busca refeita) e do visual da revisão.
- **Geradores das R04 (PM e Obra U):**
  - revisão e data por parâmetro;
  - data como texto;
  - faixa da Lista Global até as colunas da Construtora C (`acabamento_r04.ps1`);
  - arquivo `respostas_operador_r04.json` aplicado depois do plano.

## [1.43.2] - 2026-12-04

Nível de clareza das reengenharias que mudam rota, posição ou montagem, fixado pelo operador na nota de esclarecimento do
Residencial Obra D (TNK-202612-105 R00): corte em 3D, estudo e análise do projeto de arquitetura, "desse nível para cima".

### Added
- **Categoria 64 de lições (R64.1–R64.8):**
  - o piso de clareza da RE que muda rota, posição ou montagem (regra geral, DO-128);
  - rota nova nasce de estudo sobre a arquitetura dos pavimentos atravessados;
  - altura do 3D pela soma das cotas do corte;
  - detalhe de montagem como o instalador monta;
  - condição provada no projeto, pavimento a pavimento;
  - leitor que não viu o trabalho antes do operador;
  - figura em escala pelo motor de desenho, aberta e lida depois de gerada;
  - nota de esclarecimento sem mexer no valor do relatório.
- **`scripts/eng3d.py`:** motor de desenho axonométrico em SVG, que estava na pasta da obra, sobe para a squad.

### Changed
- **Tasks `reengenhar` (passo 6) e `generate-report` (detalhamento das REs):** apontam para a R64.1 e para o motor.

## [1.43.1] - 2026-12-02

EAP entregue revista para a estrutura de locais pedida pelo cliente (Obra U R03: Subsolo e Captação Pluvial · Térreo e
Reservatório · Implantação · Torres A–F), sem relevantar e com o total igual ao da R02.

### Added
- **Categoria 63 de lições (R63.1–R63.6):**
  - repartir cada local antigo pela prancha das linhas;
  - a vista decide o pavimento;
  - colunas de local além das 8 do modelo;
  - revisão da EAP separada da do levantamento;
  - resposta à pergunta de "base de insumos";
  - preço estimado de equipamento não é verba.
- **Task `montar-eap` v1.1:** Fase 5 (locais do cliente depois da entrega).

## [1.43.0] - 2026-11-30

O motor passou a escrever as planilhas no modelo do cliente (as bases da Construtora C, com a formatação delas). A planilha sai inteira:
abas por local, consolidada com família e observação, textos do documento e o painel de orçamento. A prova é a planilha
entregue, comparada valor a valor, aba a aba e célula a célula.

### Added
- **Escritor de bases do cliente** (`scripts/motor/bases.py` e `scripts/motor/pacote.py`):
  - copia a aba-modelo de cada local, insere as colunas de zona e de grupo de torres e as linhas de nº de torres;
  - consolida com o SUMIF, o preço e o total da planilha;
  - o Excel recalcula, e a consolidada recalculada é a entregue item a item.
  - Obra P2 R01: 6 planilhas, 802 itens.
  - Obra U R01 (sessão do Obra U, geometria das bases na camada): 7 planilhas, valores pelo Excel iguais aos entregues, mesmas abas, textos com 3.177 de 3.177 células.
  - **Local sem itens.** Com `motor.textos.local_vazio: manter`, como no Obra U, a aba do local fica, com o aviso da obra. Com
    `apagar`, como no Obra P2, ela sai.
- **Textos do documento** (sessão do Obra U: `scripts/motor/bases_textos.py`, `provar_textos.py`, `regras/obrau_textos.py`,
  `regras/obrap2_textos.py`):
  - considerações, menu e lista mestra;
  - Obra U R01: 3.177 de 3.177 células iguais às entregues;
  - Obra P2 R01: 1.330 de 1.330 células.
- **Famílias de material como dado** (`scripts/motor/familias.py`, `data/motor/obras/obrap2-familias.yaml`). As regras do
  `familias_obrap2.py` viraram dado, e a primeira regra que casa decide. Resultado no Obra P2 R01: a família dos 857 itens é a
  da coluna «Família (aux.)» entregue. O `provar.py` passa a conferir família e observação. No Obra U R01, a sessão do Obra U
  levou as regras do `familias_obrau.py` para o `obrau-familias.yaml`, com os quadros pela origem do preço; a família confere
  nas 8 planilhas.
- **Painel «Dashboard · Orçamento»** (`scripts/motor/painel.py`, `data/motor/obras/obrap2-painel.yaml`):
  - um desenho só, no lugar de `dash_pm`, `dash_obrap2` e `dash_obrau`, uma cópia por obra;
  - o conteúdo de cada planilha é dado da obra, idêntico ao do `dash_obrap2.py`, conferido campo a campo;
  - o painel tem banner, cartões, material por coluna da consolidada, famílias, rosca, barras, curva ABC e premissas;
  - tudo em fórmula sobre a consolidada;
  - entra pelo Excel com os comentários de composição dos quadros.
  - **Conferência:** total, locais, famílias, rosca e maior família são iguais aos do motor, e a aba é igual à entregue.
  - **Obra P2 R01:** 6 painéis iguais, com 225 células na elétrica; o teste negativo acusa 216 diferenças.
  - **Opção:** `--sem-painel` desliga.

### Changed
- **Chamadas ao Excel com repetição** (`escrever.com_repeticao`, no recálculo e na importação do painel). Com duas sessões
  usando o Excel, ele recusava a chamada ou saía sem mensagem, e a regressão falhava de forma intermitente. Agora são 3
  tentativas, com espera de 30 s e de 60 s. O sucesso passou a ser a marca do roteiro, e não a existência do arquivo: o
  roteiro de operações copia o arquivo de saída logo no início.
- **Causa de fundo da falha intermitente** (achada pela sessão do Obra U). O `Quit()` volta antes de o EXCEL.EXE sair, e o
  Excel seguinte, aberto com o anterior ainda fechando, recusa a chamada. O `escrever.powershell` agora espera até 90 s os
  EXCEL.EXE que a própria chamada abriu. Ele compara os PIDs de antes e de depois, de modo que uma planilha que o operador
  tenha aberta não entra na conta.
- **`scripts/regressao.sh`** (sessão do Obra U):
  - **5j:** com os textos. Compara o painel quando a camada tem `painel_de`, e o caso do Obra U foi incluído.
  - **5k:** prova dos textos do Obra P2 (1.330/1.330) e do Obra U (3.177/3.177).
  - Resultado: 37 casos OK, nenhum pulado.

### Fixed
- Arquivo apontado por uma camada (`motor.familias_de`, `motor.painel_de`) resolve pela camada que o declarou. Antes, a esteira
  de teste o procurava na pasta temporária.
- **Rosca do painel.** As células auxiliares da rosca dividiam a coluna T com a curva ABC, e a rosca da elétrica lia o 15º
  item da curva. O erro foi visto na imagem exportada pelo Excel, antes do commit. Agora as auxiliares ficam em Y:Z, e a
  conferência cobre a rosca.
- **Coordenador (skill e agente).** A frase de precedência das regras («vale a mais específica») tinha ficado partida pela
  regra «Motor único». A regra agora diz de onde saem as planilhas no modelo do cliente.
- **`scripts/indices-levantamento.py`.** Agora mostra quanto o valor está fora da faixa quando passa só pela tolerância, por
  exemplo «ok (tol. +15 %)». A mudança veio do notebook, onde estava fora do git desde a validação do Obra P2 de 28/11.

### Pendente
- Memorial de cabos no modelo do cliente. Hoje ele sai do `cabos_memorial.py` da pasta do Obra P2; os valores já são provados
  pelo `provar.py`.
- **Desenho do painel do Obra U.** O conteúdo já está transcrito em `obrau-painel.yaml`. O que falta são variantes daquela
  obra:
  - a linha de cartões menores;
  - os cabos somados ao total da elétrica;
  - o R$/Wp do fotovoltaico;
  - os cabos lidos do consolidado de compra.

  Ficou para depois porque só serve para regerar um painel já entregue. O desenho único está provado nas seis planilhas do
  Obra P2.

## [1.42.0] - 2026-11-30

A arquitetura-alvo (`data/ARQUITETURA-ALVO.md`) foi implantada e provada contra obras reais. A medição que motivou: a squad tinha
21 mil linhas de código próprio e 411 mil linhas reescritas dentro das pastas das obras (3.366 programas). O cartoes.py existia
em 31 versões e o recorte.py em 17, e o integrador foi reescrito por Obra U, Obra D e Obra P2. Agora o motor é um só, e a
obra guarda só dados e configuração.

### Added
- **A · modelo de dados e catálogo.**
  - `data/modelo/*.schema.json` (item, decisão, correção, cartão) e `scripts/motor/modelo.py`. O Obra P2 passa com 2.114
    itens. O Obra U R01 acusa 84 itens que chegaram à planilha fora do contrato: 76 sem evidência e 8 sem prancha.
  - Catálogo de materiais (`data/catalogo/materiais.yaml`, 1.481 famílias) e `scripts/motor/catalogo.py`. Ele gera 856 das
    857 descrições do Obra P2 R01; a única diferença é uma inconsistência real da própria R01.
- **B · motor único** (`scripts/motor/levantamento.py`, `cabos.py`, `registro.py`, `provar.py`, `escrever.py`):
  - **Esteira comum:** carregar com contrato, extras, livro de correções por tipo, fora do total, travas e unidades.
  - **Abas por local:** a célula por folha, como a planilha.
  - **Consolidada:** com o SUMIF da planilha e o preço.
  - **Memorial de cabos.**
  - **Configuração por obra:** numa camada (`data/motor/obras/<obra>.yaml`).
  - **Extensão por módulo** (`scripts/motor/regras/`, com @regra, @etapa e @gancho), sem tocar no núcleo.
  - **Provas:**
    - O Obra P2 R01 sai inteiro: 7 planilhas, 857 itens, R$ 11.773.572,25.
    - O Obra P2 R00 também sai: 784 itens.
    - O Obra U R01 sai inteiro (módulos da sessão do Obra U): 8 planilhas, 1.989 itens, R$ 12.327.285,78 sem o fotovoltaico.
    - As duas obras batem item a item, com quantidade por coluna e preço ao centavo.
    - O motor também escreve as planilhas com fórmulas. O Excel as recalcula, e a consolidada recalculada é igual à
      entregue nas duas obras.
- **C · livro de correções** (`scripts/motor/livro.py`, `data/motor/livros/obra-p2-r01.yaml`). O livro do Obra P2 reúne:
  - a cópia da R00 trazida do notebook;
  - os 9 lotes gravados, com 655 operações, cada uma com o pedido do operador;
  - as 3 edições feitas fora dos lotes, achadas pela conferência contra as cópias de cada momento;
  - os insumos, com sha256;
  - as 104 marcas do operador.

  A R00 mais o livro dá exatamente as frentes da R01. O motor sobre elas dá a R01 entregue, e o placar sai do livro igual ao
  registrado: 22 correções cobradas na planilha e 13 na análise.
- **D · cartões da análise como dados** (sessão do Obra U: `scripts/motor/cartoes/`, `data/modelo/cartao.schema.json`):
  - **Prova:** a análise do Obra P2 R01 regerada dos cartões é idêntica à entregue, com 34 cartões, 175 imagens, 85 páginas e o
    HTML-contrato igual byte a byte.
  - **Achado:** o crivo acusou 2 retiradas da R01 sem a marca do operador, URB-06 (o operador votou «manter») e URB-03. O
    gerador para nelas e as manda como proposta. A decisão é do operador.
- **E · esteira com memória** (`scripts/motor/esteira.py`, `data/motor/esteiras/obra-p2-r01.yaml`):
  - Cada etapa guarda a impressão digital do que usou e só refaz o que mudou.
  - As entradas do cálculo são os arquivos que o motor de fato leu.
  - O teste com 4 rodadas numa cópia do Obra P2 entrou na regressão.

### Changed
- **Coordenador** (skill e agente): regra «Motor único». A correção do operador entra no livro, e as etapas rodam pela
  esteira.
- **`scripts/referencias.py`:** a verificação 6 acusa programa novo dentro de `data/projects/` que repete uma função do
  motor. Os 390 que já existiam estão em `data/motor/duplicacao-aceita.txt`.
- **`scripts/regressao.sh`:** passa a ter 33 casos, todos OK. O caso do viário agora grava numa pasta temporária, e a
  regressão não altera nada nas obras.

## [1.41.0] - 2026-11-30

Ondas 4.2 e 4.3 do `data/PLANO-SQUAD-10X.md`: a squad passa a ter a forma do trabalho que ela faz. A auditoria 4.3
(`data/AUDITORIA-AGENTES-TASKS.md`, sessão do Obra U) mediu o uso real nas 28 obras:
- **Ciclo original:** zero uso. É o `*start-analysis`, que passa por analyze, value-analysis, norms-audit e save-reengineering.
- **Fluxo real:** só existia em briefs copiados de obra para obra. Vai do levantamento ao relatório, passando por preço, EAP,
  análise crítica, reengenharia por frentes e validação.

### Added
- Tasks do fluxo real (squad, commit 81928e3f):
  - `levantar` é o fluxo comum, com os métodos de cabos, hidráulica, HVAC, PCI e gás e viário;
  - `levantar-pci-gas` e `levantar-viario`;
  - `reengenhar`;
  - `validar-reengenharias`, que junta a validação e a aplicação;
  - `aplicar-revisao-operador`;
  - `gerar-proposta`, que une obra única e pacote. A geradora oficial está em aberto, para decisão do operador.
- `scripts/referencias.py` confere três coisas:
  - todo arquivo e todo `*comando` citado nos arquivos vivos existe;
  - o `config.yaml` lista as tasks vivas;
  - a skill e o agente do coordenador têm os mesmos comandos e o mesmo texto de trabalho.

  No estado anterior, achou 36 problemas.
- `scripts/sanidade-texto.py` ganha a checagem T8: erro de fórmula do Excel em qualquer célula (`#REF!`, `#VALUE!`, `#N/A` e
  outros) é ERRO. Ela substitui a conferência manual de "0 `#REF!`" feita na R01 do Obra P2, porque tirar uma aba vazia (DO-080)
  quebra os SUMIF da consolidada.
- `scripts/placar.py` separa as correções cobradas por área, com uma trava que confere a soma, e ganha uma coluna para as
  anotações das reengenharias. Linha de base:
  - Obra P2 R00: 2,8 cobradas por 100 itens da planilha e 11,6 por 100 cartões da análise;
  - Obra U R01: 5,9 por 100 cartões da análise. A planilha não entrou na revisão do operador.

### Changed
- Coordenador no padrão Fable 5.2:
  - **Tamanho:** a skill caiu de 61 para 12 mil caracteres, e o agente, de 61 para 17 mil.
  - **Removido:**
    - persona em camadas, `voice_dna` e frases de assinatura;
    - exemplos e objeções do ciclo morto;
    - `CRITICAL`, `HALT` e "ALWAYS ask for clarification".
  - **Mantido:**
    - roteamento para as 23 tasks vivas, com os nomes antigos como equivalentes;
    - regras da casa com motivo e exceção dentro de cada uma: norma, quantidade antes de preço, prova, decisão do operador,
      análise crítica, portão, PDF e documento ao cliente;
    - regras das frentes: quando abrir, brief, ordem, job e conferência;
    - o que pede o sim do operador e o que não pede;
    - o fechamento do aprendizado em cada entrega.
  - **Ativação:** quando vem com um pedido, o coordenador executa o pedido. Antes, o `HALT` parava mesmo com o pedido dado.
- Agente do coordenador:
  - fica com o YAML mínimo que as ferramentas da versão de trabalho leem (`agent`, `commands`, `dependencies`) e o mesmo texto de trabalho
    da skill;
  - o `commands` antigo não declarava 5 comandos que o roteador usava, entre eles `montar-eap` e `precificar-levantamento`.
- Especialistas (squad):
  - `electrical-specialist` absorve o `special-systems-specialist`;
  - `hydro-specialist` e `fire-protection-specialist` são reescritos como referência de frente, no molde do
    `hvac-specialist`;
  - `value-engineer` passa a ser o agente da reengenharia;
  - `hvac-specialist` e `ev-mobility-specialist` deixam de citar o ciclo arquivado.
- `config.yaml`:
  - 23 tasks vivas (13 faltavam), 7 agentes, templates, checklists e dados novos;
  - capacidades e descrição do que a squad faz;
  - `state_management` com `ESTADO.md`, jobs, ordens, retomada e portão;
  - `handoff_protocol`, `sinkra_composition` e `token_registry`, que descreviam o pipeline morto, foram para
    `archive/config-pipeline-ve.yaml`.
- `scripts/licoes.py pacote`:
  - com disciplina, traz as regras dela e também as gerais da fase. Antes, a frente de climatização recebia 11 regras de
    levantamento, todas da categoria do Obra P2 e nenhuma de climatização, sem as 146 gerais;
  - os nomes de comando viram nomes do mapa: `hvac` vira climatizacao; `pci-gas`, incendio e gas; `viario`, urbana;
    `telecom`, eletrica;
  - `spda`, que não tem regra na fase, cai para eletrica;
  - os caminhos por fase apontam para as tasks novas, e as 14 regras por fase foram regeradas.
- `tasks/generate-report.md`: a pré-condição "só depois da validação aplicada", que estava só no coordenador, passou para a
  task.
- `scripts/regressao.sh`: 19 casos. Entram a T8, o pacote por disciplina e as referências; sai a checagem antiga de deriva
  por regex.
- `README.md` novo. O antigo descrevia o ciclo original.

### Removed
- Foram para `archive/`, sem apagar nada; o motivo de cada um está em `archive/LEIA-ME.md`:
  - 13 tasks: o ciclo original, as fundidas e a `resume-project`;
  - os agentes `norms-auditor` e `special-systems-specialist`;
  - o `wf-value-engineering`;
  - 3 templates e 2 checklists.

## [1.40.0] - 2026-11-30

Ondas 2, 3 e 4.1 do `data/PLANO-SQUAD-10X.md`: execução que não para, portão que barra e placar que mede.

### Added
- `scripts/retomar.py` (squad, Onda 2.2): depois do limite de uso, lista as frentes vivas e grava o re-brief de cada uma
  (brief, últimos registros, jobs e ordens sem recibo) em `retomada/<data>/`.
- `scripts/ordem.py` (squad, Onda 2.3):
  - ordens numeradas com destinatário, assunto e `--supera`;
  - o recibo recusa ordem superada e destinatário errado;
  - o `conferir` acusa ordem vigente sem recibo e duas vigentes no mesmo assunto.
- `scripts/portao.py` (Onda 3.1): o checklist de entrega em um comando. Roda texto, preço, crivo, página, recontagem e,
  opcionalmente, a regressão. Grava o selo `data/projects/<obra>/portao/<rev>.json` com o sha256 de cada arquivo aprovado.
  Testado: aprova a R01 final do Obra P2, reprova a R00.
- `scripts/hook-portao-entrega.py` + `data/portao-destinos.txt` (Onda 3.1): hook PreToolUse que barra a cópia de entregável
  sem selo para a pasta da obra (escape consciente `MEP_PORTAO_LIBERAR=1`, registrado). **Pronto e não registrado no
  settings: instalar só com o sim do operador.**
- `scripts/placar.py` + `data/placar-qualidade.csv` (Onda 4.1): correções do operador por entrega, por 100 itens e por 100
  cartões, com os tipos (erro_nosso, criterio_novo, repetido, decisao_produto, preferencia_texto). Linha de base do Obra P2 R00:
  5,2 por 100 itens e 56,2 por 100 cartões (ainda sem classificar).

### Changed
- `scripts/regressao.sh`: mais dois casos:
  - todos os scripts compilam;
  - o portão aprova a R01 e reprova a R00 do Obra P2.
- `scripts/licoes.py decisoes`: mostra o escopo e avisa "vale SÓ para esta obra".
- `never_do` do coordenador (agente e skill): job longo pelo `job.py`, instrução de fronteira por ordem numerada com
  recibo, e entrega só com o selo do portão.

## [1.39.0] - 2026-11-30

Onda 1 do `data/PLANO-SQUAD-10X.md` (memória que carrega), feita pelo JARVIS e pela sessão do Obra U a pedido do operador
("melhorar ela de forma absurda"). O defeito corrigido: a ativação mandava ler o `lessons-learned.md` inteiro (747 regras,
~130 mil tokens) e a leitura parava na linha 2.000. As Categorias 27 a 61 (481 regras: cabos, Obra A, Obra U, Obra P2) nunca
entravam.

### Added
- `scripts/licoes.py`: índice das 747 regras (`data/licoes-indice.json`, refeito sozinho quando as lições ou o mapa mudam).
  Comandos:
  - `pacote --fase --disciplina`: ordenado pela relevância da própria regra;
  - `buscar`;
  - `regra ID`;
  - `decisoes`: mostra o escopo e avisa quando a decisão vale só para a obra de origem;
  - `regras`: gera as regras por fase.
- `data/licoes-nucleo.md` (squad): 30 regras inegociáveis (~2 mil tokens), com o "como achar o resto" e a prevalência
  decisão do operador > regra de obra > regra geral.
- `data/licoes-mapa.yaml` (squad): as 61 categorias → fases e disciplinas.
- `data/decisoes-operador.jsonl` (squad): 100 decisões do operador com a frase literal (Obra U 68, Obra P2 32), com escopo.
- `.claude/rules/mep-licoes-*.md` (14 fases, na versão de trabalho): carregam sozinhas pelo `paths:` quando se mexe nos arquivos da fase.
  São geradas pelo `licoes.py regras`; não editar à mão.
- `scripts/job.py` (Onda 2.1): job longo com início, fim, código, dono e recibo. `estado` acusa o job terminado que
  ninguém pegou, para não repetir as 7 h paradas do Obra U R00.
- `scripts/estado.py` (Onda 2.4): `data/projects/<obra>/ESTADO.md` em 10 linhas, a porta de entrada da retomada.
- `scripts/regressao.sh` (Onda 3.3): regressão única com 15 casos:
  - motores de cabos e viário;
  - sanidade de texto;
  - preço G/H;
  - crivo;
  - página de validação;
  - lições, núcleo, pacote, regras por fase e decisões;
  - ativação;
  - skill × agente.

### Changed
- Ativação do coordenador (`agents/council-chief.md` e a skill `mvc-council-chief`): lê o núcleo e consulta o
  resto pelo `licoes.py`; ao retomar, lê primeiro o `ESTADO.md` da obra.
- A skill que roda voltou a ter tudo do agente; ficava 8 regras atrás. Pela regra da versão de trabalho (skill não se gera de agente), as
  duas se escrevem à mão, e a regressão acusa a deriva.
- `templates/brief-agente-levantamento.md`: bloco "Lições desta frente", preenchido pelo `licoes.py pacote`.

## [1.38.0] - 2026-11-30

Conciliação das lições do Obra U (Construtora C, 16–30/11/2026) com a retrospectiva do Obra P2 (1.37.0), feita em
conjunto pelas duas sessões a pedido do operador. As duas obras ensinaram lados opostos da mesma régua da análise crítica:
o Obra U, a tirar o que não é falha de projeto; o Obra P2, a não tirar a divergência do próprio projeto. Agora a régua é uma só.

### Added
- `scripts/pdf-anotacoes-extrair.py`: extrai as anotações do operador num PDF revisado, com página, comentário literal, texto
  marcado, cartão mais próximo e recorte. Cada anotação vira uma linha de decisão rastreável (R58.10). Testado nos PDFs
  anotados do Obra U: 56 anotações na análise e 5 no relatório.
- `data/lessons-learned.md`: R58.9 (régua única, Obra U × Obra P2), R58.10 (anotação rastreável) e R58.11 (valor vazio ou zero
  na descrição). Categorias 56–58 do Obra U.

### Changed
- `scripts/analise-critica-crivo.py`: campo `fontes`. A divergência precisa de dois documentos do projeto, e a divergência só
  entre a lista de materiais do projetista e o desenho é ERRO (R58.2).
- `scripts/sanidade-texto.py`:
  - T7 nova: "None", "nan", chaves e diâmetro zero ("0mm", "Ø0", "DN0") na descrição são ERRO. Pega o "Joelho 90° Simples
    0mm" da R00 do Obra U.
  - Menos falso positivo: a altura de montagem ("caixa 4"x2" a 1,10 m") não é faixa de bitola; "frente do edifício" e
    "gabarito com tinta" não são termos internos; rótulo curto de painel ("ITENS SEM PREÇO") não é afirmação.
  - Regressão: Obra P2 R00 com 68 ERRO (igual), Obra P2 R01 com 1 (alternativa que já existia), Obra U R02 com 0.
- `checklists/entrega-levantamento-checklist.md`: T7 no texto; seção 4 com a régua do Obra U (representação, lista do
  projetista, consumível, revisões, quadro de fabricante) e a extração das anotações.

## [1.37.0] - 2026-11-30

Retrospectiva do Obra P2 (Construtora I/Construtora Z2, 17–30/11/2026), pedida pelo operador: "transformar isso em regra, em
aprendizados para a própria squad de instalações". As travas que a squad criou durante a revisão R01 viviam só na pasta da
obra; agora são da squad e rodam em todo levantamento.

### Added
- `checklists/entrega-levantamento-checklist.md`: portão de verdade antes de entregar (quantidade, preço, texto, análise
  crítica, página de validação, rastro), com o comando que prova cada item.
- `scripts/recontagem-amostra.py`: amostra da recontagem às cegas (sorteio com semente + maior valor), com a amostra sem
  quantidade separada do gabarito.
- `scripts/sanidade-texto.py`: T1–T6. Erro para alternativa e faixa na descrição, termo interno e afirmação falsa sobre o
  próprio arquivo; `--aceitos` para o que o operador já aceitou. Testado: R00 do Obra P2 com 68 ERRO, R01 final com 0.
- `scripts/analise-critica-crivo.py`: crivo do cartão (escopo, falha, leitura, efeito, tipo com prova). A divergência do
  projeto passa como "compatibilização"; o cartão retirado sem a marca do operador é ERRO.
- `scripts/pagina-validacao-conferir.py`: cada decisão com recorte ≥ 1.600 px, código da prancha e antes × depois; 0 cartão
  achado = falha. Testado: página final do Obra P2 com 92 de 92 OK.
- `data/lessons-learned.md`: Categoria 61 (R61.1–R61.8) e erros 100–107.

### Changed
- `scripts/lista-precos-coerentes.py`: avisos G (preço que cai ou salta com a bitola) e H (ligação mais cara que o
  registro da mesma rosca). Testado na R00 do Obra P2: acha o adaptador 25 × 32 e o conector CPVC 3".
- `workflows/wf-levantamento.yaml`: passo F9b (portão de verdade) e o crivo no F9.
- `tasks/revisar-levantamento.md`: GATE 3 (portão de verdade).
- `tasks/precificar-levantamento.md`: sanidade do preço (G e H) e a regra da confiança A.
- `tasks/relatar-analise-levantamento.md`: seção do crivo, com a tabela do que fica e do que sai, e retirada só com a marca
  do operador.
- `tasks/validate-reengineerings.md` e `tasks/apply-validation.md`:
  - página de validação com a prova em cada decisão;
  - quadro único quando as decisões tocam o mesmo total;
  - a decisão do operador sempre aplicada.
- `agents/council-chief.md`: o checklist novo e 7 itens no `never_do`:
  - CICLO OK não é prova;
  - página sem prova;
  - retirada sem marca;
  - decisão do operador;
  - sessão única de dias;
  - trava que fica na obra;
  - outra máquina.

## [1.36.0] - 2026-11-30

### Added
- Lista de material completa como padrão da entrega de `*projetar-provisoria` (pedido do operador): folha PROV-08, última do PDF
  único, e primeira aba da planilha.
  - **Conteúdo:** por etapa de compra, com especificação e quantidade, em 9 grupos (cabos, rede enterrada, quadros, componentes,
    tomadas e terminais, iluminação, aterramento, robôs, diversos), com o que fica fora em nota.
  - **Implementação de referência:** `material.py`, do mesmo `calc.json`.
- `tasks/projetar-provisoria.md` v1.1 (PROV-08, `material.py`, entrega copiada para a pasta da obra).
- `data/lessons-learned.md`:
  - R60.14–R60.18 (lista de material, especificação de compra, tabela desenhada, entrega na pasta da obra);
  - erro 99;
  - itens no checklist da provisória.
- Travas:
  - `material.py` confere que os cabos da lista são o levantamento da PROV-07;
  - `folhas.py` monta o PDF único com a lista por último.

## [1.35.0] - 2026-11-30

### Added
- `tasks/projetar-provisoria.md` v1.0 e comando `*projetar-provisoria` no `council-chief` (e na skill): instalação elétrica
  provisória de canteiro, PADRÃO DE ENTREGA do Obra U (Construtora C). Cobre fontes, quadros, demanda por FD de cada quadro × FS
  do conjunto, rede enterrada em trechos, unifilares, 7 folhas PROV, planilha, memorial e emissão. Implementação de referência
  em `data/projects/obra-u/provisoria/f1-implantacao/`.
- `data/lessons-learned.md`:
  - Categoria 60 (R60.1–R60.13);
  - erros 94–98;
  - seção «Instalação provisória de canteiro» no checklist operacional;
  - linha no histórico.
- Regra geral R60.1: o que vai ao cliente leva a revisão do cliente; a primeira emissão é sempre R00 e a contagem interna fica
  em `revisao_interna`, na pasta e no `state.json`. Também como item do checklist «Comunicação».
- Travas na implementação de referência:
  - `implantacao.py` para se algum equipamento desenhado ficar sem trecho de alimentação (R60.3);
  - `folhas.py` para a emissão assinada sem `revisao_interna` ou com termo interno nas folhas (R60.1, R60.10).
  Testadas com caso que deve falhar.

### Changed
- `scripts/eletrica_cad.py` (`moldura`): aviso único quando a emissão assinada não separa a revisão do cliente da interna (R60.1).
- `templates/eletrica-simbologia-notas-carimbo.md`: campos `revisao` (cliente) e `revisao_interna` e o logotipo em `data/brand/`.

## [1.34.0] - 2026-11-14

### Added
- Revisão R+1 do Construtora V Obra A como PADRÃO de `*revisar-levantamento` quando o levantamento é da squad (operador: "o trabalho
  ficou excelente, esse é o padrão"): `tasks/revisar-levantamento.md` v2.0 (variante Obra A, 9 passos e gates) e
  `tasks/relatar-analise-levantamento.md` v1.2 (consolidação R+1: atendido/parcial/pendente, achados RV, correspondência com
  o comparativo; e-mail com link da pasta e retorno das reengenharias).
- `data/lessons-learned.md` Categoria 55 (R55.1–R55.9), checklist "Fechamento de revisão R+1 e entrega" e linha no histórico.
- `scripts/email-para-outlook.py`: corpo do e-mail (markdown) em CF_HTML na área de transferência do Windows, conferido byte a
  byte, para colar no Outlook novo sem perder a assinatura.
- `scripts/xlsx-diff-celulas.py --formulas`: compara o texto gravado; fórmula de matriz pelo texto e pelo intervalo.
- `agents/council-chief.md` (e a skill): gatilhos "igual ao Obra A" / "revisão R+1" e referências da variante.

### Fixed
- Obra A `comparar_xlsx.py`: fórmula de matriz comparada pelo texto (antes, 1.019 diferenças falsas na EAP R01).

## [1.33.0] - 2026-11-14

### Added
- Regra de nome das planilhas de levantamento entregues: `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx` e nome curto
  `Levantamento {Disciplina} Rxx` nas referências (`data/lessons-learned.md` Categoria 54, R54.1–R54.3, e item no checklist
  operacional); tasks levantar-eletrica-completa, levantar-cabos, precificar-levantamento, revisar-levantamento, montar-eap e
  relatar-analise-levantamento apontam a regra.

### Changed
- Construtora V Obra A: Telecom R05, Cabos R03 e Hidrantes e Gás R04 renomeadas pelo padrão; geradores da R+1 e da EAP gravam o nome
  novo; EAP R01 regerada (só a Ref. Origem mudou); TNK-202611-090 com 16 divergências na seção 8 (segunda linha de gás vira
  leitura do projeto) e TNK-202610-081 R01 com 17 achados e tabela de correspondência.

## [1.32.0] - 2026-11-14

### Added
- Construtora V Obra A (Construtora C), revisão de projeto de nov/2026: comparativo TNK-202611-090 (PDF + planilha), página de diagnóstico com
  20 decisões, planilhas R+1 (HS R04, AF R07, ELE R05, PPCI R04) com comentário por célula e aba Registro de Revisão,
  Memorial de Cabos R03 (correção da R02 + unifilar), EAP R01 e TNK-202610-081 R01 (89 itens com situação + 13 achados).
- `scripts/revisao-apply-ops.ps1`: ops `delete_sheet` e `rename_sheet`; `write_table` com impressão em paisagem.
- `data/lessons-learned.md` Categoria 53 (R53.1–R53.9).

### Fixed
- `reports/cabos/build_cabos_obraa.py` (Obra A): trava da convenção do trecho de fase dos alimentadores (defeito da R02).

## [1.31.0] - 2026-11-13

### Added
- Obra L2 (Construtora C): TNK-202611-088 R02 e R03 (escopo único, R$ 35.000,00, mobilização única, sinal de 40 %) e a mesma
  proposta emitida pela Empresa P, PRG-202611-010 R00 e R01 (Tecnnika subcontratada para laudos e ART), no design
  system Empresa P sobre o Padrão Visual v2.
- `data/lessons-learned.md` Categoria 52 (R52.1–R52.7): proposta emitida pela Empresa P.

## [1.30.0] - 2026-11-11

### Added
- Obra D (Construtora C): análise crítica TNK-202611-085 R03 (133 itens, seção "Como ler" visual, sem histórico de revisões) e EAP R03
  (R$ 5.222.592,01; aquecedores como verba opcional; aba INÍCIO e camada de visual `ux_eap.ps1`).
- `scripts/pdf-comentarios.py`, `scripts/xlsx-diff-celulas.py`, `scripts/figuras-termos-ocr.py`.
- `data/lessons-learned.md` Categoria 50 (R50.1–R50.9), R49.12 e erros 90–93; `tasks/generate-report.md`: travas de linguagem ao cliente.
### Pending
- Integrador do levantamento: título de prancha por código exato (R50.2).

## [1.29.0] - 2026-11-11

### Changed
- Obra D (Construtora C): relatório de reengenharias TNK-202611-087 **R01** (17 correções do operador) — 31 consolidadas,
  R$ 434.495; saíram RE-ELE-29, RE-GAS-02 e RE-PCI-08; RE-ELE-40 resumida; RE-HID-09 e RE-PIS-02 pelo valor cheio; RE-PCI-06 com o
  ganho da elétrica; RE-HID-10 com custo equivalente; introdução e resumo enxutos; seis figuras limpas.
### Added
- `data/lessons-learned.md` Categoria 49 (R49.1–R49.10) e erros 83–89: o relatório fala com a empresa; nada de validação com o
  cliente, cotação ou outro documento; pergunta que a norma responde não vai ao cliente; cartão não passa do rodapé; OCR das figuras.

## [1.28.0] - 2026-11-10

### Added
- Obra L2 (Construtora C): proposta de comissionamento das instalações elétricas TNK-202611-088 — R00 (9 páginas, Opção A R$ 27.500)
  e R01 (8 páginas, 9 dias de campo nas duas opções, Opção A R$ 35.000 · Opção B R$ 48.000), a partir do inventário das 51 pranchas.
- `data/lessons-learned.md` Categoria 48 (R48.1–R48.12) e erros 80–82: inventário antes do preço; achado de projeto fora da proposta
  comercial; dias de campo pelo volume; régua de diária do comissionamento; valores derivados com trava testada; remoção de seção
  com busca das menções; revisão com gerador novo; conferência em imagem; e-mail de envio.
- **Padrão Visual v2 das propostas da Tecnnika** (decisão do operador): registrado na skill `proposta-tecnnika` —
  `TEMPLATES/proposta_v2_referencia.py`, `TEMPLATES/validar_proposta.py`, `REFERENCE/design-system.md` (seção v2),
  `REFERENCE/anti-padroes.md` (AP-10 a AP-15), `EXAMPLES/06-comissionamento-obra-l2.md` e Modalidade A2 no `SKILL.md`.
- `data/pipeline-comercial.md`: linha da TNK-202611-088 R01.

## [1.27.0] - 2026-11-10

### Added
- Obra D (Construtora C): reengenharia feita sobre o levantamento R01 (quantidade e preço reais da planilha), validada em 2 rodadas
  → relatório TNK-202611-087 R00 (34 consolidadas R$ 442.481 + 16 sugestões adicionais R$ 239.810), análise crítica 085 R02 e
  planilhas R02 (R$ 5.341.927,26).
- `data/reengineering-catalog.md`: padrões H-P64 a H-P88 (validados) e a lista de descartados do Obra D.
- `data/lessons-learned.md` Categoria 46 (R46.1–R46.18) e erros 76–79: sugestão adicional como seção própria; evidência de produto;
  quem propõe a solução somos nós; VRF ≥ 8 HP precisa de neutro; preferências do operador (SPDA, irrigação, PEX, alto padrão);
  cavalete; dúvida técnica vai à análise crítica; somar a economia das outras disciplinas; estudo abre dentro da página; definições
  de escopo como exclusão com verba na EAP; luvas só nos retos > 6 m; ler a tabela inteira antes de dizer que falta; overlay não apaga
  soma; alternativas com vencedor escolhido e valores líquidos; preço pela família de cabo certa; imagem limpa ao cliente; fluxo.
- `tasks/validate-reengineerings.md`: PADRÃO-OURO ATUAL (Obra D) — 1ª e 2ª rodada ("Para validar agora", sugestões,
  análise crítica R+1, levantamento R+1, definições com EAP, descartadas).

## [1.26.0] - 2026-11-06

### Added
- R01 do 2603 (Cliente B): decisões L1, L2 e L4 do RT e uma rodada de clareza. Portões P00–P17: 19 aprovados, 0 em atenção.
  Texto do original nas 3 regras: de 47 % para 60 %; maior chamada: de 60 para 25 mm.
- Opção de planta `g1_clareza` (`eletrica_folhas`): duas passadas, chamada > 25 mm vira lista, o bloco não fica sobre a
  linha de uma fita, folga entre blocos, a chamada não atravessa outro bloco, e o texto de cada ponto sai uma vez só.
- `TEXTOS.el07_notas_xy`: posição das notas da EL-07 (o 4º detalhe ocupa a faixa de baixo).
- Cat 43: R43.61–R43.63.

### Notes
- Todas as opções novas ficam desligadas por padrão: a réplica do 2703 continua idêntica à R07 (14/14) e aprovada.

## [1.25.0] - 2026-11-06

### Added
- Primeiro projeto pelo padrão-ouro: Apto 2603 (Cliente B), R00, portões P00–P17 aprovados, com o documento de diferenças
  em relação ao 2703 e a lista de premissas em `revisao-R00/`.
- Opções por arquivo em `projeto-eletrica.json`: `largura_texto_pt` e `desloc_pt` (desloca os pontos da folha 9).
  Opções da planta: `g1_fora` (o texto sem lugar vai para a lista) e `xn_ocupa` (o "xN" conta como área ocupada).
- `eletrica_geoloc`: `separa_ao_longo` (opcional).
- Cat 43: R43.56–R43.60.

### Fixed
- O conjunto com dois IDs e o mesmo texto do original contava o texto duas vezes (desenho e conferência).
- Ponto de forro com o símbolo de teto; tolerância de arredondamento por fase no quadro de cargas.
- Chamada do G1: o cruzamento junto à ponta da haste (≤ 0,5 mm) não conta como cruzar o eletroduto.
- A réplica do 2703 continua byte a byte igual à R07 (14/14) e aprovada.

## [1.24.0] - 2026-11-06

### Added
- PADRÃO-OURO do projeto elétrico residencial: `data/padrao-ouro-projeto-eletrico-residencial.md` e a amostra imutável
  `data/referencias/projeto-eletrico-2703-R07/` (SHA256SUMS).
- Entrada mínima antes da F1: `templates/entrada-projeto-eletrico.yaml` (13 perguntas, uma por retrabalho do 2703) e
  `scripts/eletrica_entrada.py` (para e devolve a lista se houver bloqueante em aberto).
- Portões bloqueantes: `scripts/eletrica_portoes.py` (P00–P17, relatório aprovado/reprovado, código 1 se vermelho),
  inclusive equipamento × proposta e memorial × cálculo; testado com defeitos plantados.
- Pipeline do zero: `scripts/eletrica_pipeline.py` (entrada → fases → folhas → entrega → portões); prova de
  replicabilidade em `data/projects/replica-2703-r07/` (15 de 15 arquivos iguais à R07).
- Categoria 43 consolidada (regras superadas marcadas; regra → portão); R43.53–R43.55.

### Fixed
- Dependência escondida do pipeline: a geolocalização lia saídas da F5/F6 de rodadas anteriores.

## [1.23.0] - 2026-11-06

### Added
- `*projetar-eletrica`: planta dividida opcional (`PLANTA["dividida"]`): EL-01A pontos e comandos e EL-01B eletrodutos e
  enfiação; texto do original sem lugar vai ao detalhe (balão) ou à lista "G1-n" da folha; DN ≠ Ø20 na etiqueta do trecho.
- `scripts/eletrica_conferir.py`: `conferir_referencias`, `conferir_chamadas_g1`; marcas lidas da EL-01B e pontos/letras
  da EL-01A quando a planta é dividida.
- `data/lessons-learned.md`: R43.50–R43.52.

### Fixed
- Teste de cruzamento da chamada do texto do original (folga fixa de 0,3 mm em vez de 5 %).
- Ponto de luz sem posição livre agora reserva a área (texto não cai mais por cima).

## [1.22.0] - 2026-11-06

### Added
- `*projetar-eletrica`: EL-08 (planta de identificação dos trechos: etiqueta T/L e circuitos), interligações L no anexo
  EL-05, neutro N2 do DR tipo A nas marcas e no anexo, interligação de luminárias em árvore mínima de segmentos retos.
- `scripts/eletrica_conferir.py`: `conferir_logo` (imagem dentro do carimbo), `conferir_trechos` (EL-08 × EL-05),
  `auditar_rede` (condutores recalculados pela árvore de derivações + regras de circuito; testada com defeitos plantados);
  conferência de marcas exige bloco na EL-01 para todo trecho e detalhe igual à planta.
- Bloco do texto do original (G1) a 2,0 mm, até 3 linhas, chamada medida (≤ 10 mm, sem cruzar eletroduto) e contada.
- `data/lessons-learned.md`: R43.45–R43.49.

### Fixed
- Logotipo fora do carimbo nas folhas A1 (caixa global sobrescrita pela folha A3); agora mora na folha.
- Rótulo junto ao símbolo só com o circuito; "xN" e "220V" afastados de qualquer símbolo (conferido).

## [1.21.0] - 2026-11-06

### Added
- `*projetar-eletrica`: identidade do emissor opcional (empresa, RT, registro, ART, logotipo) no carimbo das folhas
  (`scripts/eletrica_cad.py`, logotipo carimbado no PDF e reduzido), na capa e na assinatura do memorial e no resumo da
  planilha (`scripts/eletrica_entrega.py`); sem esses campos tudo continua neutro.
- Tomada de 220 V na mesma caixa vira símbolo próprio no conjunto; "xN" e "220V" alinhados pelo sentido da parede.
- `data/lessons-learned.md`: R43.40–R43.44.

### Fixed
- EL-06: cadeia sem lugar não é mais forçada (tenta as duas pontas, o vizinho, a cota colinear e a cota compartilhada);
  0 cota forçada e 0 paralela a menos de 4 mm no caso de teste.
- EL-01: mais pontos de ancoragem e posições para as marcas (maior chamada 10,9 mm no caso de teste); largura de texto em
  maiúsculas; título da subida dentro da área ocupada.

## [1.20.0] - 2026-11-06

### Added
- `*projetar-eletrica`: CONJUNTO (haste com símbolos encadeados e "xN", itens do texto literal), bloco de texto do original
  por ponto (cor da situação), eletroduto entre luminárias do mesmo grupo (marcas e conferência) em
  `scripts/eletrica_folhas.py`; passo F1c (conferência 1: planta do cliente × projeto) na tarefa. Caso de teste: R04 do 2703.
- `data/lessons-learned.md`: R43.36–R43.39.

### Fixed
- Leitura de tipo por ID com algarismo (`[A-Z0-9]{2}`): tomadas de 20 A do BWC 02 do caso de teste.

## [1.20.0] - 2026-11-05

### Added
- `scripts/lista-precos-coerentes.py`: trava de coerência de preço e unidade (mesma descrição = mesma unidade e mesmo
  preço; barra × metro; DN × DE do PBA; sem preço; quantidade 0; "pç"). Gate de `precificar-levantamento` e `montar-eap`.
- `data/lessons-learned.md`: Categoria 44 (R44.1–R44.8) e erros 68–73 — EAP Obra S R05 → R06 e guarda de índices do Obra D.

### Fixed
- `scripts/indices-levantamento.py`: `af.tubo_pex_m` reconhece PE-RT; `shp.hidrantes_un` não conta abrigo de medidor de gás.

## [1.19.0] - 2026-11-05

### Added
- `*projetar-eletrica`: passo F1b de geolocalização (`scripts/eletrica_geoloc.py`), símbolos girados pela parede, EL-06
  (cotas de locação encadeadas, sem cruzar parede) e EL-07 (detalhes 1:20 com balões) em `scripts/eletrica_folhas.py`;
  `conferir_cotas` e conferidor de sobreposição à prova de texto girado em `scripts/eletrica_conferir.py`;
  `scripts/eletrica_regra_insercao.py` (regra de inserção medida em DXF de mercado). Caso de teste: R03 do 2703.
- `data/lessons-learned.md`: R43.29–R43.35.

## [1.18.0] - 2026-11-05

### Added
- **`*projetar-eletrica` — projeto elétrico autoral F1–F8 com portões (PADRÃO DE ENTREGA)**, estabilizado em duas rodadas no
  Apto 2703 (R00 04/11 e R01 05/11/2026; operador: "melhorou bastante"). `tasks/projetar-eletrica.md` (fases, entradas,
  saídas, critérios de pronto, contrato de dados, conferências obrigatórias e o **ponto de generalização pendente**: F1–F6
  ficam como scripts do projeto até a 2ª obra, pela regra KISS), comando no `council-chief`,
  `checklists/projeto-eletrico-checklist.md` e `templates/eletrica-simbologia-notas-carimbo.md`.
- Ferramenta em `scripts/`: `eletrica_cad.py` (folha CAD via LISP + cadcraft-cli 0.17, carimbo neutro, rótulos, geometria),
  `eletrica_folhas.py` (EL-01 planta com marcas de condutor, EL-02 unifilar, EL-03 quadro de cargas, EL-04 detalhes, EL-05
  anexo), `eletrica_conferir.py` (marcas × enfiação pelo DXF, letras, pontos, trechos, sobreposição, markdown cru),
  `eletrica_entrega.py` (memorial A4, planilha, PDF único). Caso de teste: `data/projects/reforma-cliente-a-2703/eletrico/`
  (`LEIA-ME-ferramenta.md`): a ferramenta reproduz a R01 (mesma conferência; memorial e planilha idênticos).
- `data/lessons-learned.md`: Categoria 43 com R43.19–R43.28 (padrão de representação, ciclo de melhoria de 04/11) e a
  conferência automática de markdown cru na R43.26.

## [1.17.0] - 2026-11-01

### Added
- **Ciclo Obra V R01 + documento único** (Construtora C, 30/10–01/11/2026; operador: "registre todos os aprendizados… para
  continuarmos o nosso ciclo de melhoria contínua"). `data/lessons-learned.md`: bloco REFERÊNCIA do ciclo (aguarda aceite),
  Categoria 40 (R40.1–R40.12, revisão R+1), Categoria 41 (R41.1–R41.7, documento único e checklist), Categoria 42
  (R42.1–R42.13, validação com o operador, conferência por exceção, revisão do que vai ao cliente, redação), erros 57–62.
- `tasks/relatar-analise-levantamento.md` 1.1: variante documento único com a análise crítica já enviada. Referência:
  `data/projects/obra-v/reports/analise-unica/` (TNK-202610-084 e `checklist.py`).

## [1.16.0] - 2026-10-28

### Added
- **PADRÃO-OURO v2 do relatório final** (Obra V, Construtora C, 27/10/2026; operador: "internalize tudo isso… o que ficou bom,
  harness; tudo que você errou, lição aprendida"). `tasks/generate-report.md`: dois volumes + documento interno com
  evidência em cada ponto; fan-out de agentes (verificação, detalhamento, sobreposição de projetos, redação, preços);
  montagem com prevalência de ajustes, renumeração por disciplina com mapa interno, trava de frases vetadas e de códigos
  inexistentes, totais com alternativas e ordem de grandeza; PDF enxuto (`enxugar_pdf.py`). Referência:
  `data/projects/obra-v/reports/relatorio/`.
- `data/reengineering-catalog.md`: H-P44 a H-P63 (alimentadores de medição pela demanda, QMC por torre com limite da
  CELESC, quadros junto ao núcleo, exaustão de churrasqueira em pré-moldado, reservatório pela população real etc.).
- `data/lessons-learned.md`: Categoria 38 (R38.1–R38.17) — contagem e leitura de cotas, sobreposição antes de afirmar,
  higiene de figuras e nomes de outras obras, citação incompleta de memorial, equipamento inexistente/não homologado,
  proibição de "sem preço na base", premissa confirmada, bastidor fora do texto ao cliente, layout.
- Motor `relatorio-tecnico-pdf`: selos de prioridade alta/média/baixa no `re-card`.

## [1.15.0] - 2026-10-24

### Added
- **Guarda de índices de levantamento** (operador: "dá uma vasculhada em todos que a gente fez… criar esses guards…
  índices por tipo de apartamento"). `scripts/indices-levantamento.py` (`calcular`, `painel`, `guardar`, `itens`) e
  `tasks/guardar-indices-levantamento.md` (`*guardar-indices`), ligado à F3 do `wf-levantamento` (1.4). Índices por
  unidade, por apto do andar tipo, por unidade isolada (e por tipo de unidade), por torre × pavimento, relações internas e
  R$; curadoria por obra (o que não vale de referência e alertas já explicados). Dados (15 fichas, curadoria, painel)
  fora do git em `$MVC_BIBLIOTECA/indices/`.
- Lições R37.14–R37.16 e erro 56.

## [1.14.0] - 2026-10-24

### Added
- **REFERÊNCIA — ciclo completo de levantamento de obra multidisciplinar** (Construtora V Obra A, Construtora C, 15–24/10/2026; operador:
  "aqui foi feito um grande trabalho… da criação dessa inteligência para levantamento de projeto").
  - `tasks/relatar-analise-levantamento.md` (`*relatar-analise-levantamento`): análise técnica do levantamento ao cliente
    (documentos pendentes, cartões por disciplina com classe bloqueia/imprecisão/confirmação, NL, QL, premissas, plano de
    entrega, rastreabilidade) e pacote + e-mail de entrega. Implementação de referência: TNK-202610-081.
  - Lições: bloco REFERÊNCIA no topo, Categoria 37 (R37.1–R37.13: síntese para o próximo levantamento, com as referências
    numéricas do Obra A) e erros 49–55; Categoria 36 completada (R36.12–R36.15).
- Council-chief (agente e skill): comando `*relatar-analise-levantamento`.

### Changed
- `workflows/wf-levantamento.yaml` 1.3: aulas do operador viram regra + teste (F6), indicadores por local na EAP sem
  congelar (F8), F9 análise técnica e F10 entrega.
- `tasks/montar-eap.md`: indicadores por local fora da área congelada e conferência das janelas (nenhuma aba dividida;
  congelamento igual ao modelo).

## [1.13.0] - 2026-10-21

### Added
- **PADRÃO DE ENTREGA — pacote de cotação de climatização e documentos ao cliente** (Obra G 2703/2603, Empresa R
  Engenharia; operador: "Ficou excelente" e "transforme no nosso padrão de entrega").
  - `tasks/cotar-climatizacao.md` (`*cotar-climatizacao`): escopo de instalação por unidade (PDF + croqui A3 + planilha
    material × MO por etapa), lista de equipamentos por marca para o distribuidor (PDF + planilha por marca) e estudo de
    decisão ao cliente; gates de R-32 e de pesquisa fechada antes da 1ª emissão.
  - `tasks/esclarecer-aditivo.md` (`*esclarecer-aditivo`): resposta item por item ao contratante, conferência do cálculo
    dele, proposta de fechamento só a pedido, valores com trava `assert`.
  - `scripts/empresa_r_base.py` + logos em `data/brand/`: base ReportLab da Empresa R (antes improvisada por sessão).
  - `data/hvac-multisplit-marcas.yaml`: conferência de compatibilidade, regras de troca, condensadoras e limites,
    evaporadoras e o que não existe por marca (LG, Midea, Samsung, Daikin, Gree, Fujitsu), splits avulsos, mini-VRF
    (Daikin VRV FIT, Hitachi air365, LG Multi V S, Atom), marcas sem multi (Carrier, Elgin, Hitachi), lacunas.
  - Implementação de referência em `data/projects/reforma-cliente-a-2703/reports/climatizacao/` e `aditivo01/`, com travas
    `assert` (metragens contra `geo.py`; valores do aditivo recalculados); regeração conferida com texto idêntico ao entregue.
    Insumos fora do git em `$MVC_BIBLIOTECA/projetos/gran-alpha-2703-2603-*`.
- `data/hvac-referencia.md` v1.1: §4.11 (multi-split por marca, multi × mini-VRF, adega, item tirado da multi), R-32 em
  multi no §1 e armadilhas 17–20 no §9. `data/precos-hvac-referencia.yaml`: `multi_split_reforma_residencial_sp` (âncora do
  operador) e `climatizador_adega_dedicado`.
- Council-chief (agente e skill) e `hvac-specialist`: comandos `*cotar-climatizacao` e `*esclarecer-aditivo`.
- Lições: seção PADRÃO DE ENTREGA no topo, Categoria 35 (R35.1–R35.15: cinco correções do operador e dez gaps meus) e
  erros 42–47 na tabela.

### Changed
- `o ambiente Python do pacote (.venv)` passa a ter reportlab, pdfplumber, openpyxl e pycel (instalados com `uv`, o venv não tem pip).

## [1.12.0] - 2026-10-20

### Added
- **Nova disciplina: Climatização, ventilação, exaustão e pressurização (HVAC).** Pedido do operador: "se tornar o maior
  especialista em HVAC do mundo". Base montada por 5 frentes de pesquisa em paralelo (normas · projeto · instalação e
  levantamento · preços · reengenharia e análise crítica) com brief e regra de evidência comuns, mais conferente independente.
  - `agents/hvac-specialist.md` (T1) — comandos `*analyze-hvac`, `*levantar-hvac`, `*consult-hvac`.
  - `data/hvac-referencia.md` — guia lido na ativação: normas vigentes, SP × SC, critérios de projeto, 54 pontos cegos,
    reengenharias, aditivos e dono de escopo, lacunas e armadilhas.
  - `data/hvac-levantamento.yaml` — linhas frigorígenas por fabricante e capacidade (7 fabricantes de split, 5 de VRF, com
    manual e página), parede do cobre, isolamento, dreno, elétrica de interface, afastamentos, kits, VRF, dutos (SMACNA ×
    tabela antiga), listas-modelo de descrição.
  - `data/precos-hvac-referencia.yaml` — base out/2026 SP e SC (SINAPI 09/2026, SIURB jul/2026, Compras.gov.br, 11 lojas).
  - `data/hvac-pesquisa/` — dossiês completos com fonte e confiança de cada número; fontes primárias (manuais, ITs/INs,
    cadernos SINAPI, tabelas INMETRO) em `$MVC_BIBLIOTECA/hvac/`, fora do git.
  - `tasks/levantar-hvac.md` (v0.1, método por pesquisa, ainda sem obra: a primeira é teste cego).
  - `data/norms-reference.yaml` → disciplina `hvac`; `data/reengineering-catalog.md` → H-AC1 a H-AC35.
- Council-chief (agente e skill): roteamento `hvac`, comando `*levantar-hvac`, saudação com 8 disciplinas; briefing,
  seleção de disciplinas, templates e workflows com HVAC.
- Conferência independente nas fontes primárias: normas, SP × SC, elétrica e preços 129/145 (52/52 códigos SINAPI ao
  centavo); tabelas de levantamento 701/770 campos. 11 + 43 divergências corrigidas (relatórios em
  `data/hvac-pesquisa/CONFERENCIA-*.md`). Lições Categoria 34 (R34.1–R34.7).

### Changed
- H-P6 (agrupar circuitos): **não procede para split** — o manual exige circuito exclusivo e a garantia depende disso.
- H-P36 (central convencional): **não procede em SC com escada pressurizada** (IN 9/2024 art. 103: central analógica).

## [1.11.0] - 2026-10-20

### Added
- `scripts/levantamento-integrar-bases.py` (integrador das bases Construtora C por config de obra; promovido do Obra A, G12 fechado) e
  `scripts/levantamento-verificar-bases.py` (Σ folha × mult × itens.json, consolidada sem repetida).
- Lições Categoria 32 (lógica de compra de conexões de água fria — aula HID-007 do operador) e Categoria 33 (Obra V: Revit,
  conferente às cegas, consolidada sem repetida, limpeza de textos, pé-direito por disciplina, lançamento em lotes).
- `workflows/wf-levantamento.yaml` 1.2; `tasks/levantar-hidraulica.md` com a lógica de compra; gaps G12 fechado, G17–G19.

### Fixed
- Consolidada por categoria repetia descrição (SUMIF global → total em dobro) — uma linha por descrição (R33.7).

## [1.10.1] - 2026-10-18

### Changed
- `tasks/montar-eap.md`: Fase 4 (rodada do operador sobre o arquivo dele: verbas das considerações "Prever Verba = Sim",
  preço zero ou vazio = pendência, estilo de destaque do operador); referência `reports/eap/montar_eap_r01.ps1`.
- Lições R31.35–R31.37.

## [1.10.0] - 2026-10-18

### Added
- **Levantamento elétrico completo → precificação → EAP** (referência Obra M, a confirmar como padrão-ouro):
  tasks `levantar-eletrica-completa.md` (`*levantar-eletrica`), `precificar-levantamento.md` (`*precificar-levantamento`) e
  `montar-eap.md` (`*montar-eap`), registradas no council-chief (agente e skill). Processo, decisões e erros em
  `data/projects/obra-m/PROCESSO-LEVANTAMENTO-ORCAMENTO.md`.
- `workflows/wf-levantamento.yaml` 1.1: travas de entrega (consolidada única, reconciliação itens × cabos, md5, gerador que
  não grava para o integrador) e fases F6 rodadas R+1, F7 precificação, F8 EAP.
- `scripts/memorial-cabos-custo.py`: valor de compra do memorial de cabos fora do Excel (perdas + rolo).
- `data/precos-itens-referencia-sp-2026-10.json`: 308 itens + 25 quadros com fonte, data e confiança (SP, out/2026).
- Lições: Categoria 31 (R31.1–R31.34), referência Obra M no topo, bloco no checklist operacional, erros nº 37–41.
- Gaps §5d (G1–G11, ferramentas de leitura) e §5e (G12–G16, peças do Obra M a generalizar).

### Changed
- `scripts/planilha-base-preencher.py`: itens da consolidada aceitam `extra_txt` e `extra_num` (família, preço) — opcional,
  sem efeito nas obras anteriores.
- `scripts/revisao-apply-ops.ps1`: filtro de mensagens COM (Excel ocupado em pasta pesada) e BreakLink do temporário no
  `import_sheet` (vínculo órfão pedia "atualizar vínculos").

## [1.9.0] - 2026-10-14

### Added
- **Motor de projeto de quadro para o fabricante** (PADRÃO-OURO Obra N, TNK-202610-073): task
  `tasks/projetar-quadro.md` e comando `*projetar-quadro` no council-chief.
- `scripts/diagramas_eletricos.py`: motor de desenho técnico em SVG (mm) + PNG 400 dpi — folha com cabeçalho e carimbo,
  símbolos unifilares (disjuntor com polos, DR), componentes em escala (caixa moldada, modulares, medidor, relé,
  canaleta, barramentos, bornes) e cotas. O `desenhos.py` do padrão-ouro passou a usá-lo (saída idêntica, md5).
- `scripts/quadro-fabricante-pdf.py PASTA`: gera o PDF Tecnnika importando o gerador oficial da skill com a META da
  pasta, valida tokens, glifos, margem, órfão e ocupação por página e grava `conferir-paginas.png`.
- Lições: PADRÃO-OURO de projeto de quadro, Categoria 28 (R28.1–R28.13) e erro nº 36.

## [1.8.0] - 2026-10-14

### Added
- **Motor do viário (implantação)** incorporado depois do aval do operador à marcação: `levantar_viario.py`, `viario.py`,
  `mascara.py`, `dados.py`, `marcar.py`, `areas_operador.py`, `regua_vila_flora.py`, `regressao-viario.sh` (config da
  régua lida da raiz dos dados) e `rodar-viario.sh`; `data/regras-viario.yaml`. Configs, áreas do operador e saídas em
  `data/projects/construtora-i-obra-p/viario/` (PDFs por link). Regressão do Obra F: 56,8 % · 90,8 % (PASSOU).
- `viario-medir-eixo.py`: metros pelo eixo do tubo (bordas × eixo × linha simples por corte transversal), Ø e material
  trecho a trecho (rótulo → vizinho de mesmo Ø desenhado → camada → único na prancha → largura entre bordas), direção do
  texto girada pela página, `--aceita`/`--recusa` de rótulo por sistema.
- `viario-planilha.py` + `data/viario-descricoes.yaml`: planilha no padrão do operador (MENU, considerações, levantamento
  por folha e escopo, lista consolidada por escopo como o Obra F, memória da origem do Ø, lista mestra). Gerada para
  o Obra P2 (VPS-LEV-IMP-R00) e o Obra A (VPA-LEV-IMP-R00).
- Lições R27.37–R27.50.

### Fixed (frente ao CSV da rodada 2)
- Esgoto, gordura e pluvial contados 2–3 vezes (bordas do tubo); multiplicador "Nx" aplicado a feixe já desenhado;
  rótulos paralelos recusados nas pranchas giradas; OCRE do pluvial e PEAD da torneira não aceitos.

## [1.7.1] - 2026-10-14

### Changed
- `data/regras-montagem.yaml` atualizado com as respostas do operador de 14/10 (manhã): conjunto bucha + arruela + unidut
  só em quadro metálico (QD-Tipo não leva), RP e eletrocalha com `varia_por_projeto`, PEX curvado com fonte "felipe",
  receita nova da eletrocalha descendo a quadro/rack no piso, regra geral das duas alturas por ponta.
- `levantamento-acessorios.py`: tipo do quadro (rótulo QD-TIPO, `--quadro REGEX=metalico|tipo`, `--quadro-padrao`,
  padrão `a_confirmar` → `kit_a_confirmar` fora da lista); a curva/condulete da descida continua sempre. TAG e Obra M
  rodados de novo: o conjunto sai (todos QD-Tipo), ficam as curvas. Chegada pelo piso com a mesma receita (resposta
  1.3 do operador): TAG 9/9/6 curvas por apto (teto 3/3/2 + piso 6/6/4); Obra M 016 148 Ø3/4" (teto 113 + piso 35).
  Regressão TAG OK.

## [1.7.0] - 2026-10-14

### Added
- **Hidráulica v1 (dor 8)** — task `levantar-hidraulica` (`*levantar-hidraulica`), mesmo fluxo WF-002:
  `hidraulica-lista.py` (gabarito AltoQi, bainha `conta_em_dobro`, última `_Rnn`), `hidraulica-tubos.py` (H1 tubo por
  camada × Ø; H2 vertical por peças × alturas e por isométrico × ocorrências; placar), `hidraulica-pecas.py` (H4 peças,
  registros, hidrômetros; H3a kit de ponta; H3b tês), `hidraulica-prumada.py` (H5 modo planta/esquema) + dados
  `hidraulica-sistemas.yaml`, `hidraulica-alturas-pecas.yaml`, `hidraulica-regras-material.yaml`, `kit-ponta-hidraulica.yaml`.
  Obra A tipo A/B/C: água fria 92,5–93,3 % da lista nas três sem ajuste entre elas (térreos cegos 92–93 %) (subida = cota − nível do tubo); registros/hidrômetros 100 % nos 3 térreos cegos.
  Obra P2: AF, pontos e prumadas (1.132,7 m/torre medidos + 418,8 inferidos à parte).
- **Cômodos (dor 6)** — `levantamento-comodos.py` + `data/alturas-por-uso.yaml`: TAG 29/31; conferência
  `conferir_leitura` (3 avisos, 0 falsos).
- **Tabelas de quadro (dor 7)** — `levantamento-quadros.py` (unifilar SHX/texto real · tabela · comparar), formato
  `quadros-motor/1`, região pelo título + moldura, disjuntor-motor pela tabela de ajuste, DR por circuito; TAG 023
  148/152 e 024 19/20 sem o BOM. `quadro-precificar.py` aceita o formato (regressão byte a byte com o BOM).
- **DWG (dores 1/4)** — `levantamento-dwg-c1.py`, `levantamento-dwg-nos.py`, `levantamento-dwg-leitura.py` + opções
  `--blocos-como-simbolo` (C2) e `metodo`/`avisos_leitura` (C6), padrão inalterado. Fiação pela seta da chamada
  MULTILEADER; OCS de bloco espelhado corrigido. Obra M 016: pontas livres 605 → 1, trechos sem fiação 221 → 49, pedaços
  sem QD 471 → 25; bitola 244/245 com a tabela do quadro.
- Integrados da sessão Mega Brain (madrugada de 14/10): `hidraulica-esgoto.py` (esgoto em contorno duplo → linha de centro; Obra P2
  ES 52/53 no ajuste, 51/52 nos cegos), `hidraulica-esgoto-conexoes.py` (conexões do esgoto pela topologia; CS/RS pela forma, 8/8) e `levantamento-acessorios.py` (acessórios de eletroduto na chegada ao QD pela regra do
  instalador; Obra M 113 chegadas, TAG 3/3/2) + `data/regras-montagem.yaml` (receitas com fonte felipe/altoqi/inferido).
- Conferências C8: `levantamento-conferir-circuitos.py` (circuito do unifilar × planta, bitola e descrição) e
  `levantamento-ocupacao.py` (DN mínimo pela tabela do fabricante). Obra M: achou troca de circuito na leitura DWG e a nota
  de eletroduto inconsistente (DN 20 × 3/4").
- `scripts/regressao-tag.sh`: regressão única do motor (TAG A/B/C 263,17 / 260,87 / 335,74 m/unid).
- Lições R27.28–R27.33.

### Changed
- C3 (`levantamento-tracinhos.py`): 3 regras da convenção PJA (`data/tracinhos-convencao-projetista-a.yaml`), desligadas por
  padrão — TAG byte a byte igual. Obra A: QD "só centro" + dor 4 por padrão no `estudo_obraa.py`.
- C2 (`levantamento-grafo.py`): ramal curto entre símbolos vira trecho marcado (opção desligada por padrão; TAG e Obra M
  byte a byte iguais). Obra A: R 1,5 A 97 · B 101 · C 94 % da lista (era 124–134 %); gabarito QD208 31/31, 0 erro. Decisões novas D9/D10 no `obra-a/RETOMADA-LEVANTAMENTO.md`.

## [1.6.0] - 2026-10-13

### Added
- **Correção (C3):** a união de bases encostadas (feita para o PJC) juntava duas bases na mesma linha mesmo distantes em x
  e engolia a 2ª: o apto C do TAG perdia a anotação R056. Agora só une se encostam em x. Regressão: A 30/30, C 32/32;
  no B aparece 1 anotação falsa (sublinhado de "VIDE ELEVAÇÕES"), descartada pelo filtro de distância do motor.
- C1: estilo com `linha: cheia|tracejada` declarado (legenda/camada) encadeia todos os pedaços, `gap_max_pt` por estilo
  e sem comprimento mínimo. Obra M 016 contra o DWG: teto +0,08 %, piso e parede exatos (antes −8 %, −31 % e −94 %).
  Leitura DWG → C1 (`dwg_para_c1.py`, sessão Mega Brain) validada como gabarito; integração pendente (blocos → nós).
- Leitor de texto SHX (dor 2): `scripts/levantamento-shx.py` + `shx_glifos.py` (glifos casados com as fontes SHX reais
  via ezdxf, 3 rotações), `levantamento-shx-leitura.py` (texto → `circuitos_por_tracinho` e rótulos de nó) e
  `levantamento-shx-comparar.py`. TAG A/B/C: 77/77 circuitos por trecho; rótulos ~85 %. Autoria: sessão Mega Brain
  (JARVIS); integrado e reproduzido no venv da squad (ezdxf 1.4.4).
- Camadas do CAD (OCG) no PDF: C1 grava `camada` em cada corrida e aceita `camadas` por estilo; C3 `--camadas` e
  `--excluir-camadas` (só modo sobre: remove texto SHX lido como tique). Achado em parceria com a sessão Mega Brain.
- `workflows/wf-levantamento.yaml` (WF-002): dinâmica operador + agentes para levantamento (papéis, fases F0–F5, gates,
  confiabilidade por método, ciclo de gaps) + `templates/brief-agente-levantamento.md` (leitor/ferramenteiro/conferente);
  ligado ao `*levantar-cabos`. Origem: pedido do operador de escalar levantamentos com confiança e organização.
- Estudo Obra A (Construtora C, AltoQi) — motor × lista do projetista: `data/projects/obra-a/findings/cabos-motor/`
  (`ESTUDO-MOTOR-OBRA A.md`, `estudo_obraa.py`, `extrair_lista.py`) + `obra-a/building.yaml`. C3: texto real por tique
  (circuito/bitola/comando) nos modos sobre e chamada, `margem_ponta_pt`, tique que atravessa outro eletroduto é dele.
  C2: `--cor-simbolo-livre` + `--tam-simbolo-livre-pt`. Lição R27.20.
- Obra A — UNIDADE × HALL × PRUMADA nas 3 torres (`cabos-motor/CONSOLIDADO-OBRA A.md`): `estudo_obraa.py` determinístico
  (QD pela ponta do alimentador a ≤ 40 pt do rótulo; HALL semeado pela caixa do corredor e pelo eletroduto do
  alimentador; sobra por proximidade com aviso). HALL do tipo A 7 → 409 m (174 ↔ 7 era ordem de hash). Inconsistências
  I-23 (10 mm² em EPR + PVC) e I-24 (numeração do hall entre torres). Lição R27.21. Sem mudança em scripts
  compartilhados (TAG 263,17 / 260,87 / 335,74 m conferido).
- C4 — `scripts/levantamento-simbolos.py`: tipo de cada ponto pela legenda da própria prancha (âncora vetorial + componentes
  geométricos obrigatórios + conferência por imagem nas 8 orientações; letras "S" para interruptores); mosaico da legenda
  para o agente rotular uma vez por projetista (`obra-t/legenda-hpf.yaml`); `--rascunho` com tipo/altura por nó.
- Motor C6: conferência automática leitura × símbolos da legenda (família e altura), além de leitura × tracinhos.
- Dor 5 (símbolos fora da legenda): C4 aceita bloco retangular ESTICADO (QD do apto C, ×2,4 × ×0,79) e reconhece no
  nó do grafo os modelos `X01…` do `legenda-<projetista>.yaml`; `scripts/levantamento-sem-legenda.py` agrupa por forma
  (traços + código SHX ao lado) entre pranchas e gera o mosaico para rotular UMA vez; `scripts/simbolos_assinatura.py`
  (assinatura/comparação compartilhadas); C6 trata extra de 0 m como mesma caixa na conferência de símbolos. TAG A/B/C:
  avisos "nenhum símbolo" 7 → 0, família certa 63/70 → 70/70; totais 263,17 / 260,87 / 335,74 m inalterados. R27.26.
- `scripts/levantamento-mosaico.py`: mosaico numerado das anotações de tracinhos para leitura do número do circuito.
- C1: `excluir` (ampliações/detalhes dentro do recorte). C2: tolerâncias de papel (escala/25), várias redes no mesmo
  grafo (`--estilo eletrica,essencial`) sem emendar redes diferentes, ponte colinear de tracejado que passa sob caixa,
  laço que volta à mesma junção.
- Apto C (013) pelo motor: 335,74 m/unid (R01 323,65; diferença = extensão até o centro da caixa, que o agente da R01 não
  aplicou no C). Subsolo (001) e térreo (003) preparados (grafo, tracinhos, símbolos) para leitura.
- Lições R27.15–R27.18.
- C2: derivação em T (ponta que termina no meio de outro eletroduto da mesma rede e plano divide o trecho); aptos A/B/C
  sem alteração. Subsolo (001) e térreo (003) do TAG pelo motor: `findings/cabos/motor/SUBSOLO-MOTOR.md` e `TERREO-MOTOR.md`.
- C7 — dimensionamento de condutores pela NBR 5410: `scripts/nbr5410-dimensionar.py` (seção mínima, capacidade com
  fatores de temperatura e agrupamento, coordenação Ib ≤ In ≤ Iz, queda de tensão, partida de motor, neutro e PE; modo
  lote; `--teste` 6/6) e `data/nbr5410-tabelas.yaml` (Tab. 36/37/38/39/40/42/47/48/58, 6.2.7; itens com `conferir`).
  Aplicação no TAG: `findings/cabos/bitolas_nbr5410.py` → `bitolas-nbr5410.json` + `BITOLAS-NBR5410.md`.
- Prumada — `scripts/levantamento-prumada.py` (genérico): lê o `modelo_vertical` do building.yaml (níveis com fonte,
  caixa de prumada, regra do nome do QD, pranchas por torre) e o grafo/est do motor. Calcula o horizontal do alimentador
  pelo caminho mínimo caixa → QD (emenda pontas ≤ 30 pt), a vertical por travessia de pavimento, os circuitos do
  condomínio que saem da caixa e a medição → caixa do térreo, e só depois compara com a lista. Obra A: piso a piso 2,73 m
  (esquema vertical do PPCI). EPR 10 = 3.311 m/condutor nas 3 torres (prumada 1.106), contra 3.837 na lista. Lista
  reconstruída a 99,8–100,1 %: altura de modelo 3,10/3,50, pontas e tipo = média por repetição. I-02/I-22 refutada.
  Novas I-PR1–3. `obra-a/findings/cabos-motor/PRUMADA-OBRA A.md`, `prumada_obra-a.json` e
  `cabos_OBRAA_{A,B,C}_prumada.json`. Lição R27.22.
- Obra A — causa do déficit do 2,5 no tipo e leitura da cobertura (`cabos-motor/CONSOLIDADO-OBRA A.md` §7,
  `recortes-investigacao/`). C2: `--ext-max-m` (ponta → centro de símbolo maior que 0,15 m; luminária AltoQi 1:50) e
  `--cor-terminal` (tomadas de lados opostos da parede não se juntam nem derivam em T); padrão inalterado (grafo
  idêntico, TAG 263,17 / 260,87 / 335,74 m). Convenção PJA: `margem_ponta_pt` 9 → 0. `estudo_obraa.py`: interruptor sem
  anotação = F + R da iluminação. `rodar_prancha.py`: estilo "Piso". 2,5 do tipo 87/92/92 → 92/99/97 % (A/B/C);
  cobertura 27–30 → 81–92 % do 1,5 + 2,5; I-23 verificada (nenhum 10 mm² nos aptos além de alimentador). Lição R27.23.
  Com a prumada: H_teto 2,80 → 2,61 (piso a piso 2,73 − 0,12 adotado), C2 `--cor-caixa` (caixa 400×400 vira nó) e emenda
  do alimentador até o QD no `estudo_obraa.py` (QD206 deixa de contar em dobro; QD205/207/208 vão até o quadro).
- Dor 4 (fio ao circuito em grupo misto de tracinhos, PDF). C3 grava `pos_pt` de cada tique; leitor SHX grava `x_car`
  (centro de cada caractere); `levantamento-shx-leitura.py` divide o grupo pelo nome escrito sob cada tique
  ("3: N F | MLS: F F T"), aceita o `base` novo do C3 e cai no aviso antigo sem `pos_pt`; `levantamento-shx-comparar.py`
  confere a divisão condutor a condutor. TAG A/B/C: divisões automáticas 0/3 → 3/3; 263,17 / 260,87 / 335,74 m e 30
  anotações do apto A inalterados. `estudo_obraa.py`: `--fase-do-retorno` e `--retorno-do-circuito` (desligadas por
  padrão, saída padrão idêntica); com as duas, erro por bitola × função contra a lista 448/319/354 → 383/276/289 m
  (003/008/013). Lição R27.27.

## [1.5.0] - 2026-10-13

### Added
- Ferramentas de levantamento autônomo (operador: "olha para o seu interior… o que falta para mim?" e "pode começar"):
  - `scripts/levantamento-vetor.py` (C1): PDF → corridas de eletroduto em metros por cor/espessura, cheia × tracejada
    (tracejado encadeado por proximidade e direção, curvas Bézier), conferência de escala pelos arcos de porta.
  - `scripts/levantamento-grafo.py` (C2): nós (símbolos, junções, pontas livres) e trechos; fusão de junções de grau 2;
    extensão borda→centro da caixa.
  - `scripts/levantamento-tracinhos.py` (C3): leitura dos tracinhos pela geometria (F/N/T/R), grupos por circuito,
    ligação ao trecho pela chamada, recorte de cada anotação para o agente ler o número do circuito.
  - `scripts/levantamento-calcular.py` (C6): motor determinístico (regra de verticais do operador, terra compartilhado,
    sobra estimada); modo "circuitos por tracinho" (agente só rotula grupos); conferência automática motor × tracinhos;
    saída no formato `cabos_*.json` do memorial.
  - `scripts/levantamento-overlay.py` (C9): imagem de auditoria do grafo sobre a planta.
  - `data/projects/obra-t/building.yaml` (C5): modelo do edifício e convenções únicas.
  - `data/gaps-levantamento-autonomo.md`: diagnóstico e roteiro C1–C10.
- Ambiente: `o ambiente Python do pacote (.venv)` (pymupdf, shapely, networkx, opencv, pyyaml).
- Validação: TAG apto A (circuito 1 idêntico à R01; 0 divergências com tracinhos) e apto B (generalizou sem ajuste).
- Lições R27.9–R27.14.

## [1.4.0] - 2026-10-12

### Added
- Levantamento de cabos — task `levantar-cabos` + comando `*levantar-cabos` (pedido do operador: "você aprender a
  levantar cabos… essa é a minha dor"): por quadro, circuito e trecho (fase/neutro/terra/retorno, bitola,
  encaminhamento), verticais por prumada, multiplicação por tipo, alimentadores; consolidado de compra por
  especificação × bitola × cor no formato do memorial do operador.
- Template `brief-levantamento-cabos.md`; gerador de referência `obra-t/reports/cabos/build_cabos.py`.
- Lições: Categoria 27.

## [1.3.0] - 2026-10-12

### Added
- Precificação de quadros elétricos pelo diagrama unifilar (método de fabricante) — task `precificar-quadro` +
  comando `*precificar-quadro` (pedido do operador: "você precisa aprender a precificar quadro").
- Base permanente `data/precos-quadros-referencia.yaml` (out/2026, SP): disjuntores DIN e caixa moldada, IDR, DPS,
  comando e força, NH, caixas, barramentos, miudezas, horas de montagem, ensaio NBR IEC 61439, BDI do fabricante
  e referências de calibração.
- Motor `scripts/quadro-precificar.py` (caixa do projeto ou mínima por corrente, reserva NBR 5410, barramento,
  miudezas, horas, fator de compra, BDI; saída linha a linha com a chave da base; `--calibrar`).
- Template `brief-bom-quadros.md` (leitura de BOM por agentes).
- `revisao-apply-ops.ps1`: ops `delete_row` e `import_sheet` (aba montada fora + religação das fórmulas).
- Implementação de referência: `data/projects/obra-t/findings/quadros/` e `reports/quadros/` (21 quadros).
- Lições: Categoria 26.

## [1.2.0] - 2026-10-12

### Added
- Motor de revisão de levantamento — task `revisar-levantamento` + comando `*revisar-levantamento` (padrão-ouro
  aprovado pelo operador no Obra T: "esse é o padrão… tem que virar um motor da squad").
- Scripts: `revisao-vdiff.py` (sobreposição de revisões, modo `--hd`), `revisao-pair.py` (recorte antiga | nova |
  diferença), `revisao-auditar-planilha.py` (vínculos externos, referências deslocadas, erros — com autoteste),
  `revisao-apply-ops.ps1` (escrita pela própria planilha via Excel COM, preservando formatação e extensões).
- Template `brief-revisao-agentes.md` (brief comum dos agentes de diff).
- Implementação de referência: `data/projects/obra-t/findings/revisao-2408/` e `reports/revisao-2408/`
  (R03 com 254 alterações rastreadas + PDF TNK-202610-071).
- Lições: Categoria 25 (R25.1–R25.10) e R6.11 (documento ao cliente sem menção a ferramentas).

## [1.1.0] - 2026-09-26

### Added
- Task `gerar-laudo-eletromobilidade` + comando `*laudo-eletromobilidade` (padrão-ouro aprovado pelo
  operador). Implementação de referência: `data/projects/obra-n/reports/laudo-f1/` e `medicao-empresap/`.
- Motor `relatorio-tecnico-pdf`: `table_reserve()` — reserva de tabela única para render e keep-with-next
  (corrige título órfão antes de tabela curta).

### Changed
- `engine-empresa-p/helpers.py` reconstruído como motor oficial + delta de identidade Empresa P.
- Skill `.claude/skills/mvc-council-chief/SKILL.md` ressincronizada com `agents/council-chief.md`
  (estava sem o contrato de output de julho).

## [1.0.0] - 2026-03-09

### Added
- Squad completo com 7 agentes (1 orchestrator, 4 T1 specialists, 2 T2 cross-disciplina)
- Workflow principal de engenharia de valor (6 fases)
- 9 tasks cobrindo todo o ciclo de analise
- 3 templates (reengenharia, briefing, relatorio final HTML)
- 2 checklists (briefing, reengenharia)
- Design system corporativo (baseado em Tecnnika, elevado a nivel institucional)
- Referencia normativa completa para 6 disciplinas
- State management multi-projeto com persistencia em arquivo
- Relatorio final HTML corporativo com dashboard e cards por disciplina
- Suporte a modo guiado e modo direto de analise
- Comandos de resume/continue para projetos de longa duracao
