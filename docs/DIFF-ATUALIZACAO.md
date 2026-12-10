# DIFF da atualização: repositório 1.26.0 × squad 1.46.0

Gerado em 10/12/2026 por `gerar_diff.py` a partir do git: base = tag `v-anterior-2026-12-10` (commit `134e3d2`, pacote 1.26.0 de 06/11/2026); alvo = a squad na versão de trabalho 1.46.0 (09/12/2026), já anonimizada e sem dependência do AIOX. O resumo de cada arquivo é a primeira linha da descrição do próprio arquivo (docstring, `whenToUse`, título); o motivo de cada mudança está no `CHANGELOG.md`, versão a versão.

**Totais:** 158 novos · 21 removidos · 98 alterados · 3 renomeados.

## 1. O que mudou na estrutura (resumo)

| Item | 1.26.0 (repositório) | 1.46.0 (agora) | Fonte |
|---|---|---|---|
| Agentes | 9 | 7: saíram `norms-auditor` e `special-systems-specialist` (o elétrico absorveu telecom, CFTV, SDAI e SPDA) | `CHANGELOG.md` 1.41.0 |
| Tasks | 27 | 23: 13 arquivadas (ciclo `*start-analysis` nunca usado em 28 obras), 7 novas (`levantar`, `levantar-pci-gas`, `levantar-viario`, `reengenhar`, `validar-reengenharias`, `aplicar-revisao-operador`, `projetar-provisoria`) | `CHANGELOG.md` 1.35.0–1.41.0 |
| Workflows | 2 | 1 (`wf-levantamento.yaml`); `wf-value-engineering` arquivado | `CHANGELOG.md` 1.41.0 |
| Ponto de entrada | `/mvc-council-chief` (comando) e `*start-analysis` | skill `/mvc-council-chief` e `*levantar <disciplina>` | `.claude/skills/mvc-council-chief/SKILL.md` |
| Especialistas | só comando de barra | comando de barra + subagente `.claude/agents/mvc-*` para as frentes | `ferramentas/gerar_comandos.py` |
| Lições | `lessons-learned.md` lido inteiro | `licoes-nucleo.md` (30 regras) + `scripts/licoes.py` + 14 regras por fase em `.claude/rules/` | `CHANGELOG.md` 1.39.0 |
| Execução | scripts por obra | motor único `scripts/motor/`, portão com selo `scripts/portao.py`, `job.py`, `ordem.py`, `retomar.py`, `placar.py` | `CHANGELOG.md` 1.40.0–1.43.0 |
| Normas | NBR + IT de SP antigas | 43 fichas das ITs 2026 do Corpo de Bombeiros de SP em `data/normas-sp-cbpmesp/` | `CHANGELOG.md` 1.46.0 |

## 2. Referências ao AIOX e como foram resolvidas no pacote

| Referência na versão do AIOX | Onde | Resolução no pacote |
|---|---|---|
| Skill `.claude/skills/mepvaluecouncil-council-chief/` na raiz do AIOX, fora da pasta da squad | ativação | copiada para `.claude/skills/mvc-council-chief/SKILL.md`, com caminhos relativos à raiz do pacote |
| Regras por fase `.claude/rules/mep-licoes-*.md` na raiz do AIOX, com `paths:` `squads/mep-value-council/...` | carregam por fase | copiadas para `.claude/rules/`, com o prefixo removido; `scripts/licoes.py` gera os caminhos sem prefixo (`SQ = '.'`) |
| Bloco YAML dos agentes lido pelas ferramentas do AIOX (`agent`, `commands`, `dependencies`, `base_path: squads/mep-value-council`) | `agents/*.md` | mantido como documentação; `base_path: "."`; comandos e subagentes gerados dele por `ferramentas/gerar_comandos.py` |
| Menção `@agente` (ativação do AIOX) | 32 linhas em agents/tasks | equivale ao subagente `mvc-<agente>` ou ao comando `/mvc-<agente>` (explicado no `CLAUDE.md`) |
| `RAIZ` = dois níveis acima da squad (raiz do AIOX) | `scripts/referencias.py`, `scripts/regressao.sh` | `RAIZ` = a própria raiz do pacote |
| Caminhos desta máquina: `~/.local/share/mvc-venv`, `~/.local/share/mvc-biblioteca`, `~/.local/share/dwg-tools`, fontes do DWG TrueView em `/mnt/c/...`, `cadcraft-cli` em `~/ferramentas/...`, rascunho em `/tmp/claude-1000/...` | 47 linhas em scripts e tasks | variáveis `MVC_PYTHON`, `MVC_BIBLIOTECA`, `MVC_DWG_TOOLS`, `MVC_SHX_FONTES`, `CADCRAFT_CLI`, `MVC_DEBUG_DIR` (tabela no `CLAUDE.md`) |
| Sem `requirements.txt` (o venv vivia em `~/.local/share/mvc-venv`) | — | `requirements.txt` do pacote, conferido pelos imports de todos os scripts (`jsonschema` acrescentado) |
| Skills de fora da squad: `relatorio-tecnico-pdf` (70 menções), `proposta-tecnnika` (17), `ler-dwg` (22) | relatórios, laudos, propostas, DWG | **não incluídas** (são da identidade visual e das ferramentas da casa); o README diz o que funciona sem elas |
| MCP `pdf-vision` (19 menções) e Artifact/`ArtifactData` (6) | leitura de PDF, página de validação | `pdftoppm` + leitura da imagem; página HTML estática (README, seção 4) |
| Excel do Windows por PowerShell (`/mnt/c/...`, `powershell.exe`) | `montar-eap`, `precificar-*`, `revisar-levantamento`, `scripts/motor/escrever.py`, `painel.py` | mantido: só roda em Windows com Excel (README, seção 4) |

## 3. O que ficou fora do pacote (de propósito)

- `data/projects/` (29 obras, 14 GB): obras de cliente.
- `data/pipeline-comercial.md`: propostas e valores; vai um modelo vazio com o mesmo cabeçalho.
- `data/motor/obras|esteiras|livros/`: configuração e livros de correção das obras reais.
- `archive/`, `.data/` (cache de embeddings), `*.bak*`, `data/ARQUITETURA-ALVO.md`, `data/AUTODIAGNOSTICO-SQUAD.md`, `data/reorganizacao-workspace-*`, `validation-report.md`, marca da Empresa R.
- Nomes de obra, cliente, construtora, projetista e pessoas trocados pelo mesmo mapa da 1.26.0 (Obra A, Construtora C ...), CNPJ zerado, e-mails trocados por `contato@exemplo.com.br`.

## 4. Arquivo por arquivo

### (raiz) (5)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `config.yaml` | +510 / −0 | handoff_protocol, sinkra_composition e token_registry descreviam o pipeline wf-value-engineering, arquivado em |
| alterado | `CHANGELOG.md` | +624 / −38 | Changelog - MEP Value Engineering Council |
| alterado | `CLAUDE.md` | +43 / −45 | MEP Value Council — squad de instalações prediais |
| alterado | `README.md` | +59 / −80 | mep-value-council · squad de instalações prediais |
| alterado | `requirements.txt` | +1 / −0 |  |

### .claude (30)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `.claude/agents/mvc-electrical-specialist.md` | +12 / −0 | Frente da squad MEP Value Council: Referência técnica da frente elétrica no levantamento, na análise crítica e na reengenharia: BT, quadros, alimentad |
| novo | `.claude/agents/mvc-ev-mobility-specialist.md` | +12 / −0 | Frente da squad MEP Value Council: Analise de projetos de infraestrutura de recarga para veiculos eletricos em edificacoes residenciais, comerciais e  |
| novo | `.claude/agents/mvc-fire-protection-specialist.md` | +12 / −0 | Frente da squad MEP Value Council: Referência técnica da frente de PCI e gás no levantamento, na análise crítica e na reengenharia: hidrantes e mangot |
| novo | `.claude/agents/mvc-hvac-specialist.md` | +12 / −0 | Frente da squad MEP Value Council: Levantamento, análise crítica e reengenharia de ar-condicionado (split, multi-split, VRF, água gelada), dutos, vent |
| novo | `.claude/agents/mvc-hydro-specialist.md` | +12 / −0 | Frente da squad MEP Value Council: Referência técnica da frente hidráulica no levantamento, na análise crítica e na reengenharia: água fria, água quen |
| novo | `.claude/agents/mvc-value-engineer.md` | +12 / −0 | Frente da squad MEP Value Council: Reengenharia por disciplina sobre o levantamento já conferido e precificado; conferência independente das maiores;  |
| novo | `.claude/rules/mep-licoes-abertura.md` | +40 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-analise.md` | +40 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-eap.md` | +39 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-entrega.md` | +40 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-integracao.md` | +39 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-laudo.md` | +38 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-levantamento.md` | +42 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-preco.md` | +40 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-projeto-eletrico.md` | +39 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-proposta.md` | +39 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-provisoria.md` | +26 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-quadro.md` | +38 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-reengenharia.md` | +42 / −0 | paths: |
| novo | `.claude/rules/mep-licoes-revisao.md` | +40 / −0 | paths: |
| novo | `.claude/skills/mvc-council-chief/SKILL.md` | +169 / −0 | Coordena a squad de instalações prediais (mep-value-council): levantamento de quantitativos, preço, EAP, análise crítica, reengenharia, projetos elétr |
| alterado | `.claude/commands/mvc-electrical-specialist.md` | +6 / −4 | Referência técnica da frente elétrica no levantamento, na análise crítica e na reengenharia: BT, quadros, alimentadores, infraestrutura, iluminação e  |
| alterado | `.claude/commands/mvc-ev-mobility-specialist.md` | +4 / −2 | Analise de projetos de infraestrutura de recarga para veiculos eletricos em edificacoes residenciais, comerciais e mistas |
| alterado | `.claude/commands/mvc-fire-protection-specialist.md` | +6 / −4 | Referência técnica da frente de PCI e gás no levantamento, na análise crítica e na reengenharia: hidrantes e mangotinhos, RTI e bombas de incêndio, sp |
| alterado | `.claude/commands/mvc-hvac-specialist.md` | +5 / −3 | Levantamento, análise crítica e reengenharia de ar-condicionado (split, multi-split, VRF, água gelada), dutos, ventilação, exaustão (banheiro, cozinha |
| alterado | `.claude/commands/mvc-hydro-specialist.md` | +6 / −4 | Referência técnica da frente hidráulica no levantamento, na análise crítica e na reengenharia: água fria, água quente, esgoto e ventilação, pluvial, r |
| alterado | `.claude/commands/mvc-value-engineer.md` | +6 / −4 | Reengenharia por disciplina sobre o levantamento já conferido e precificado; conferência independente das maiores; consolidação da fonte única e 2ª ro |
| removido | `.claude/commands/mvc-council-chief.md` | +0 / −13 | Use para iniciar, coordenar e consolidar analises de engenharia de valor em projetos de instalacoes prediais |
| removido | `.claude/commands/mvc-norms-auditor.md` | +0 / −13 | Auditoria normativa de reengenharias, deteccao de blindspots regulatorios |
| removido | `.claude/commands/mvc-special-systems-specialist.md` | +0 / −13 | Analise de telecomunicacoes, CFTV, cabeamento estruturado, CATV, interfonia, automacao, controle de acesso |

### agents (9)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| alterado | `agents/council-chief.md` | +264 / −942 | Coordenar levantamento de quantitativos, preço, EAP, análise crítica, reengenharia, projetos, laudos, propostas e revisões de obra de instalações pred |
| alterado | `agents/electrical-specialist.md` | +226 / −234 | Referência técnica da frente elétrica no levantamento, na análise crítica e na reengenharia: BT, quadros, alimentadores, infraestrutura, iluminação e  |
| alterado | `agents/ev-mobility-specialist.md` | +886 / −646 | Analise de projetos de infraestrutura de recarga para veiculos eletricos em edificacoes residenciais, comerciais e mistas |
| alterado | `agents/fire-protection-specialist.md` | +220 / −180 | Referência técnica da frente de PCI e gás no levantamento, na análise crítica e na reengenharia: hidrantes e mangotinhos, RTI e bombas de incêndio, sp |
| alterado | `agents/hvac-specialist.md` | +281 / −254 | Levantamento, análise crítica e reengenharia de ar-condicionado (split, multi-split, VRF, água gelada), dutos, ventilação, exaustão (banheiro, cozinha |
| alterado | `agents/hydro-specialist.md` | +224 / −167 | Referência técnica da frente hidráulica no levantamento, na análise crítica e na reengenharia: água fria, água quente, esgoto e ventilação, pluvial, r |
| alterado | `agents/value-engineer.md` | +215 / −205 | Reengenharia por disciplina sobre o levantamento já conferido e precificado; conferência independente das maiores; consolidação da fonte única e 2ª ro |
| removido | `agents/norms-auditor.md` | +0 / −184 | ** Auditoria normativa de reengenharias, deteccao de blindspots regulatorios |
| removido | `agents/special-systems-specialist.md` | +0 / −178 | ** Analise de telecomunicacoes, CFTV, cabeamento estruturado, CATV, interfonia, automacao, controle de acesso |

### checklists (3)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `checklists/entrega-levantamento-checklist.md` | +60 / −0 | Checklist · portão de verdade antes de entregar o levantamento |
| removido | `checklists/briefing-checklist.md` | +0 / −61 | Checklist: Briefing de Projeto |
| removido | `checklists/reengineering-checklist.md` | +0 / −78 | Checklist: Item de Reengenharia |

### data (90)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `data/AUDITORIA-AGENTES-TASKS.md` | +92 / −0 | Auditoria dos agentes e das tasks · tarefa 4.3 do PLANO-SQUAD-10X (30/11/2026) |
| novo | `data/PLANO-SQUAD-10X.md` | +88 / −0 | Plano · squad de instalações 10× melhor (JARVIS + coordenador do Obra U, 30/11/2026) |
| novo | `data/catalogo-series-comerciais.yaml` | +158 / −0 | Séries comerciais conferidas no fabricante — base da conferência de cadastro e mercado (tasks/montar-eap.md, R65.6). |
| novo | `data/catalogo/materiais.yaml` | +18484 / −0 | Catálogo de materiais da squad (gerado por scripts/motor/catalogo.py semear; editar a grafia oficial de uma família |
| novo | `data/composition-rules.yaml` | +66 / −0 | MEP Value Council — Composition Rules |
| novo | `data/decisoes-operador.jsonl` | +141 / −0 |  |
| novo | `data/deviation-registry.yaml` | +19 / −0 | MEP Value Council — Deviation Registry |
| novo | `data/infrastructure-map.yaml` | +60 / −0 | MEP Value Council — Infrastructure Map |
| novo | `data/licoes-indice.json` | +15657 / −0 |  |
| novo | `data/licoes-mapa.yaml` | +78 / −0 | Mapa das lições: categoria → fases e disciplinas (Onda 1, item 1.3 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `data/licoes-nucleo.md` | +85 / −0 | Lições — núcleo inegociável (30 regras) |
| novo | `data/modelo/cartao.schema.json` | +190 / −0 |  |
| novo | `data/modelo/correcao.schema.json` | +41 / −0 |  |
| novo | `data/modelo/decisao.schema.json` | +19 / −0 |  |
| novo | `data/modelo/exemplos/obra-p2-r01-analise.yaml` | +609 / −0 | Configuração do Obra P2 R01 para o gerador único da análise crítica (scripts/motor/cartoes/gerar.py). |
| novo | `data/modelo/exemplos/obra-p2-r01-cartoes.json` | +4325 / −0 |  |
| novo | `data/modelo/item.schema.json` | +172 / −0 |  |
| novo | `data/motor/duplicacao-aceita.txt` | +396 / −0 |  |
| novo | `data/normas-sp-cbpmesp/INDICE.md` | +71 / −0 | Índice por assunto — ITs CBPMESP 2026 (obras em São Paulo) |
| novo | `data/normas-sp-cbpmesp/IT-02.md` | +53 / −0 | IT 02/2026 — Conceitos básicos de segurança contra incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-03.md` | +88 / −0 | IT 03/2026 — Terminologia de segurança contra incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-04.md` | +47 / −0 | IT 04/2026 — Símbolos gráficos para projeto de segurança contra incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-05.md` | +28 / −0 | IT 05/2026 — Segurança contra incêndio: urbanística (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-06.md` | +36 / −0 | IT 06/2026 — Acesso de viatura na edificação e áreas de risco (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-07.md` | +116 / −0 | IT 07/2026 — Separação entre edificações (isolamento de risco) (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-08.md` | +113 / −0 | IT 08/2026 — Segurança estrutural contra incêndio, Partes 1 e 2 (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-09.md` | +188 / −0 | IT 09/2026 — Compartimentação horizontal e compartimentação vertical (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-10.md` | +89 / −0 | IT 10/2026 — Controle de materiais de acabamento e de revestimento (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-11.md` | +227 / −0 | IT 11/2026 — Saídas de emergência (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-12.md` | +57 / −0 | IT 12/2026 — Centros esportivos e de exibição e ocupações temporárias (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-13.md` | +240 / −0 | IT 13/2026 — Pressurização de escada de segurança (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-14.md` | +119 / −0 | IT 14/2026 — Carga de incêndio nas edificações e áreas de risco (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-15.md` | +351 / −0 | IT 15/2026 — Controle de fumaça, Partes 1 a 9 (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-16.md` | +53 / −0 | IT 16/2026 — Gerenciamento de riscos de incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-17.md` | +79 / −0 | IT 17/2026 — Brigada de incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-18.md` | +70 / −0 | IT 18/2026 — Iluminação de emergência (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-19.md` | +137 / −0 | IT 19/2026 — Sistema de detecção e alarme de incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-20.md` | +162 / −0 | IT 20/2026 — Sinalização de emergência (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-21.md` | +128 / −0 | IT 21/2026 — Sistema de proteção por extintores de incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-22.md` | +297 / −0 | IT 22/2026 — Sistemas de hidrantes e de mangotinhos para combate a incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-23.md` | +290 / −0 | IT 23/2026 — Sistemas de chuveiros automáticos (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-24.md` | +122 / −0 | IT 24/2026 — Sistema de chuveiros automáticos para áreas de depósito (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-25.md` | +266 / −0 | IT 25/2026 — Líquidos igníferos (inflamáveis e combustíveis), Partes 1 a 5 (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-26.md` | +52 / −0 | IT 26/2026 — Sistema fixo de gases para combate a incêndio (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-27.md` | +51 / −0 | IT 27/2026 — Armazenamento em silos (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-28.md` | +222 / −0 | IT 28/2026 — Manipulação, armazenamento, comercialização e utilização de gás liquefeito de petróleo (GLP) (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-29.md` | +91 / −0 | IT 29/2026 — Gás natural e biometano: comercialização, distribuição, utilização e produção (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-30.md` | +43 / −0 | IT 30/2026 — Fogos de artifício (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-31.md` | +48 / −0 | IT 31/2026 — Heliponto e heliporto (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-32.md` | +61 / −0 | IT 32/2026 — Produtos perigosos em edificações e áreas de risco (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-33.md` | +43 / −0 | IT 33/2026 — Cobertura de sapé, piaçava e similares (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-35.md` | +82 / −0 | IT 35/2026 — Túnel rodoviário (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-36.md` | +64 / −0 | IT 36/2026 — Pátio de contêineres (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-37.md` | +183 / −0 | IT 37/2026 — Subestação elétrica (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-38.md` | +59 / −0 | IT 38/2026 — Segurança contra incêndio em cozinha profissional (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-39.md` | +40 / −0 | IT 39/2026 — Estabelecimentos destinados à restrição de liberdade (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-40.md` | +45 / −0 | IT 40/2026 — Edificações históricas, museus e instituições culturais com acervos museológicos (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-41.md` | +215 / −0 | IT 41/2026 — Inspeção visual em instalações elétricas de baixa tensão; sistemas de alimentação, geração e armazenamento (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-42.md` | +211 / −0 | IT 42/2026 — Projeto Técnico Simplificado (PTS) (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-43.md` | +211 / −0 | IT 43/2026 — Adaptação às normas de segurança contra incêndio: edificações existentes (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-44.md` | +33 / −0 | IT 44/2026 — Proteção ao meio ambiente (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/IT-45.md` | +81 / −0 | IT 45/2026 — Segurança contra incêndio para sistemas de transporte sobre trilhos (CBPMESP) |
| novo | `data/normas-sp-cbpmesp/LEIA-ME.md` | +47 / −0 | Instruções Técnicas do Corpo de Bombeiros de São Paulo (CBPMESP) — edição 2026 |
| novo | `data/normas-sp-cbpmesp/MEDIDAS-POR-OCUPACAO.md` | +265 / −0 | Medidas de segurança por ocupação em SP — como se enquadra uma edificação (Decreto 69.118/2024 + ITs 2026) |
| novo | `data/pipeline-comercial.md` | +17 / −0 | Pipeline Comercial — Propostas Tecnnika (follow-up) |
| novo | `data/placar-qualidade.csv` | +3 / −0 |  |
| novo | `data/portao-destinos.txt` | +3 / −0 |  |
| alterado | `data/alturas-por-uso.yaml` | +1 / −1 | Altura de tomada/interruptor por USO do cômodo — tabela para a conferência "altura do nó × uso do cômodo" |
| alterado | `data/catalogo-sigas-termofusao.yaml` | +1 / −1 | Sigas Termofusão (Tecnofluidos) — catálogo de referência para levantamento de gás (GN e GLP) |
| alterado | `data/company-profile.yaml` | +11 / −5 | Tecnnika Sistemas Prediais — Perfil da Empresa |
| alterado | `data/gaps-levantamento-autonomo.md` | +51 / −51 | Gaps para levantamento autônomo de qualquer projeto (cabos, eletrodutos, pontos) |
| alterado | `data/hidraulica-alturas-pecas.yaml` | +1 / −1 | H2 — vertical por peça: altura do ponto e cota do tubo, por projetista. Lido por scripts/hidraulica-tubos.py vertical. |
| alterado | `data/hidraulica-regras-material.yaml` | +1 / −1 | H6 — regras de material: o que vem junto de cada metro de tubo e de cada peça. Dono: frente hid-tubos. |
| alterado | `data/hidraulica-sistemas.yaml` | +2 / −2 | Hidráulica — sistemas × camadas do CAD (OCG do PDF) por projetista. |
| alterado | `data/hvac-multisplit-marcas.yaml` | +3 / −3 | ============================================================================= |
| alterado | `data/hvac-pesquisa/C-instalacao-levantamento.md` | +5 / −5 | Dossiê C — Instalação de expansão direta (split, multi-split, VRF) e método de levantamento a partir das pranchas |
| alterado | `data/hvac-pesquisa/CONFERENCIA-tabelas.md` | +2 / −2 | Conferência independente — `hvac-levantamento.yaml` contra as fontes primárias |
| alterado | `data/hvac-pesquisa/D-precos.md` | +2 / −2 | D — Base de preços de referência de HVAC (data-base out/2026, praças SP e SC) |
| alterado | `data/hvac-referencia.md` | +7 / −6 | HVAC — Guia de referência do conselho (climatização, ventilação, exaustão e pressurização) |
| alterado | `data/kit-ponta-hidraulica.yaml` | +1 / −1 | H3a — Kit de PONTA por peça (conexões que a planta não desenha, contadas pelo SÍMBOLO da peça do H4) e conjunto |
| alterado | `data/lessons-learned.md` | +1622 / −107 | Lições Aprendidas — MEP Value Engineering Council |
| alterado | `data/norms-reference.yaml` | +7 / −7 | MEP Value Council - Referencia Normativa Completa |
| alterado | `data/precos-hvac-referencia.yaml` | +2 / −2 | ============================================================================= |
| alterado | `data/precos-itens-referencia-sp-2026-10.json` | +262 / −262 |  |
| alterado | `data/precos-quadros-referencia.yaml` | +1 / −1 | ============================================================================= |
| alterado | `data/reengineering-catalog.md` | +49 / −7 | Catálogo de Reengenharias — Histórico da Squad |
| alterado | `data/regras-montagem.yaml` | +1 / −1 | Origem: cad-ia/montagem/saber-montagem.yaml (sessão Mega Brain, 14/10/2026), integrado na squad. "felipe" = regra do operador como instalador. |
| alterado | `data/regras-viario.yaml` | +4 / −4 | Regras do motor do viário (implantação) — mep-value-council |
| alterado | `data/report-output-contract.md` | +1 / −1 | Contrato de Output de Relatório — MEP Value Council |
| alterado | `data/viario-descricoes.yaml` | +1 / −1 | Descrições dos itens do levantamento do viário (implantação) — padrão das planilhas do operador |

### exemplo (1)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `exemplo/teste_portao.py` | +97 / −0 | Teste do portão de entrega com uma obra fictícia: a R00 tem defeitos plantados e precisa ser REPROVADA; a R01 |

### ferramentas (1)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| alterado | `ferramentas/gerar_comandos.py` | +37 / −7 | Gera, a partir de agents/*.md, a superfície Claude Code de cada especialista: |

### scripts (102)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `scripts/analise-critica-crivo.py` | +98 / −0 | Crivo da análise crítica: o que pode e o que não pode virar cartão (R58.1–R58.5 Obra U; R59.3, R59.4 e R61.2 Obra P2; nov/2026). |
| novo | `scripts/candidatos-cadastro.py` | +59 / −0 | Candidatos da base de insumos do cliente para cada material (apoio à correlação da R65.1 — a escolha é da frente). |
| novo | `scripts/conferir-cadastro.py` | +136 / −0 | Conferência de cadastro e mercado da EAP (R65.6, tasks/montar-eap.md) — a parte que se faz sem ler projeto. |
| novo | `scripts/custo-api.py` | +158 / −0 | Custo de API equivalente das sessões de trabalho (R62.1) — para precificar projeto pelo custo e para |
| novo | `scripts/email-para-outlook.py` | +167 / −0 | Corpo do e-mail de entrega (markdown da squad) -> área de transferência do Windows em HTML, para colar no Outlook. |
| novo | `scripts/eng3d.py` | +131 / −0 | Motor de desenho da squad: axonométrico em SVG (projeção ortográfica, algoritmo do pintor por camada e profundidade). |
| novo | `scripts/estado.py` | +97 / −0 | ESTADO.md da obra em 10 linhas: a porta de entrada no lugar do CHECKPOINT (Onda 2.4 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/excel-fotos-abas.ps1` | +30 / −0 |  |
| novo | `scripts/figuras-termos-ocr.py` | +24 / −0 | Lê por OCR (tesseract, português) o texto de cada figura que vai num documento ao cliente e acusa termos internos: |
| novo | `scripts/hook-portao-entrega.py` | +84 / −0 | Hook PreToolUse (Bash) do portão de entrega da squad de instalações (Onda 3.1 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/job.py` | +118 / −0 | Supervisor de jobs longos da obra (Onda 2.1 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/licoes.py` | +289 / −0 | Lições da squad com busca: o que carrega no lugar de "ler o lessons-learned inteiro" (Onda 1 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/motor/__init__.py` | +16 / −0 | Motor da squad de instalações (arquitetura-alvo, data/ARQUITETURA-ALVO.md, 30/11/2026). |
| novo | `scripts/motor/bases.py` | +403 / −0 | Escritor de bases do motor: a planilha no modelo do cliente (as bases da ConstrutoraC), com a formatação dele (fase B da |
| novo | `scripts/motor/bases_textos.py` | +437 / −0 | Textos do documento escritos no modelo do cliente (bases): CONSIDERAÇÕES · EXCLUSÕES, MENU e LISTA MESTRA, e o pós-processo |
| novo | `scripts/motor/cabos.py` | +148 / −0 | Memorial de cabos no motor: dos `cabos_*.json` das frentes à lista consolidada de compra, com preço (fase B da |
| novo | `scripts/motor/cartoes/__init__.py` | +18 / −0 | Cartões da análise crítica como dados, e a prova visual (fase D da arquitetura-alvo, data/ARQUITETURA-ALVO.md, 30/11/2026). |
| novo | `scripts/motor/cartoes/checklist.py` | +129 / −0 | Checklist de pendências em xlsx: uma linha por item do documento (AC) e por item não levantado (NL), com status, responsável, |
| novo | `scripts/motor/cartoes/esquema.py` | +254 / −0 | Valida o JSON dos cartões da análise crítica contra data/modelo/cartao.schema.json e confere o que o esquema não alcança. |
| novo | `scripts/motor/cartoes/fotos.py` | +143 / −0 | Fotos dos cartões em lote: cada foto é um ou mais recortes LIMPOS da prancha vigente, gravados como figuras/<id>-<n>-<folha>.jpg, |
| novo | `scripts/motor/cartoes/gerar.py` | +725 / −0 | Gerador único da análise crítica: cartões (JSON) + configuração da obra (YAML) → PDF Tecnnika + checklist xlsx. |
| novo | `scripts/motor/cartoes/recorte.py` | +198 / −0 | Recorte LIMPO de prancha PDF (sem marcação) para a prova de cartão, reamostragem e régua de 1.600 px dentro. |
| novo | `scripts/motor/cartoes/teste_cartoes.py` | +102 / −0 | Autoteste do esquema e do crivo dos cartões (casos fixos; validador precisa acusar o ruim e aceitar o bom). |
| novo | `scripts/motor/catalogo.py` | +304 / −0 | Catálogo de materiais da squad: o nome do material nasce de família + atributos, não de texto livre (fase A da |
| novo | `scripts/motor/escrever.py` | +293 / −0 | Gerador da planilha do motor: o motor escreve a planilha com fórmulas, e o Excel a recalcula (fase B da ARQUITETURA-ALVO). |
| novo | `scripts/motor/esteira.py` | +254 / −0 | Esteira com memória: as etapas de uma obra, que só refazem o que mudou (fase E da data/ARQUITETURA-ALVO.md, 30/11/2026). |
| novo | `scripts/motor/familias.py` | +60 / −0 | Família de material de cada linha da consolidada (coluna «Família (aux.)», que o painel de orçamento agrupa), por regras |
| novo | `scripts/motor/levantamento.py` | +604 / −0 | Motor de levantamento da squad: das entregas das frentes aos valores da planilha (fase B da data/ARQUITETURA-ALVO.md). |
| novo | `scripts/motor/livro.py` | +299 / −0 | Livro de correções: a revisão R+1 é a R mais o livro (fase C da data/ARQUITETURA-ALVO.md, 30/11/2026). |
| novo | `scripts/motor/modelo.py` | +150 / −0 | Modelo de dados da squad: esquemas e validador (fase A da data/ARQUITETURA-ALVO.md, 30/11/2026). |
| novo | `scripts/motor/pacote.py` | +421 / −0 | Ferramentas de pacote xlsx do motor: editar a planilha do cliente pelo XML do próprio arquivo, sem Excel e sem perder |
| novo | `scripts/motor/painel.py` | +522 / −0 | Painel de orçamento do motor: a aba «Dashboard · Orçamento» de cada planilha precificada (fase B da ARQUITETURA-ALVO). |
| novo | `scripts/motor/provar.py` | +130 / −0 | Prova de ouro do motor: os valores que ele calcula × os da planilha entregue, item a item (fase B da ARQUITETURA-ALVO). |
| novo | `scripts/motor/provar_textos.py` | +170 / −0 | Prova dos textos do documento (bases_textos.py): o motor escreve CONSIDERAÇÕES · EXCLUSÕES, MENU e LISTA MESTRA na base do |
| novo | `scripts/motor/registro.py` | +43 / −0 | Registro único das extensões do motor: tipos de correção, etapas e ganchos (um módulo só, importado pelo núcleo e pelos |
| novo | `scripts/motor/regras/__init__.py` | +1 / −0 | Tipos de correção e de etapa que uma obra acrescenta ao motor (um módulo por tipo; carregados sozinhos). |
| novo | `scripts/motor/regras/coluna_variante.py` | +16 / −0 | Coluna variante: no arquivo com `coluna_variante_regex`, a linha cujo título de folha casa com a regex ganha coluna própria |
| novo | `scripts/motor/regras/obrap2_textos.py` | +20 / −0 | Título de folha como o cliente lê (Obra P2: `titulo_folha` do integrador): a etapa `titulo_folha` aplica `limpeza.titulo_folha` |
| novo | `scripts/motor/regras/obrau_cab.py` | +234 / −0 | Obra U: memorial de cabos (CAB) no motor, como o gerador da obra na R01 (obra-u/levantamento/r00/integracao/cabos_r00.py, |
| novo | `scripts/motor/regras/obrau_cabos_itens.py` | +147 / −0 | Obra U: cabos de frente que viram ITEM da planilha da disciplina (YAML `cabos_como_itens`), em vez de irem ao memorial de cabos. |
| novo | `scripts/motor/regras/obrau_itens.py` | +222 / −0 | Obra U (contrato das frentes por arquivo): o que o integrador da obra fazia depois de ler o itens.json e que o `carregar` do |
| novo | `scripts/motor/regras/obrau_precos.py` | +63 / −0 | Obra U: preço por DESCRIÇÃO DA PLANILHA × UNIDADE (a da consolidada; tubo em barra = «br»), com os QUADROS PREVALECENDO, como o |
| novo | `scripts/motor/regras/obrau_retiradas.py` | +110 / −0 | Obra U: trecho contado duas vezes (alimentador da ele-alim × frente dona da folha) — retirado da frente (YAML `dedup`), e as |
| novo | `scripts/motor/regras/obrau_textos.py` | +134 / −0 | Obra U: textos do documento (MENU, CONSIDERAÇÕES · EXCLUSÕES, LISTA MESTRA) como o integrador da R01 os montava |
| novo | `scripts/motor/regras/tubo_barra.py` | +42 / −0 | Tubo vendido em barra: a linha em metros vira unidade «br» e a quantidade da linha da aba é ROUNDUP(m ÷ comprimento × (1 + perda)), |
| novo | `scripts/motor/teste_esteira.py` | +92 / −0 | Teste da esteira com memória sobre uma cópia temporária do Obra P2 R01 (nada na pasta da obra é tocado). |
| novo | `scripts/orcamento-mo.py` | +212 / −0 | Orçamento de mão de obra por serviço (execução de obra, Categoria 17). |
| novo | `scripts/ordem.py` | +151 / −0 | Ordens numeradas com recibo entre o coordenador e as frentes (Onda 2.3 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/pagina-conferencia-cadastro.py` | +277 / −0 | Página da conferência de cadastro e mercado para o operador (R65.6): só os itens que sobem (a–d), cada um com o que é, |
| novo | `scripts/pagina-validacao-conferir.py` | +70 / −0 | Confere uma página de validação para o operador ANTES de mandar o link (R61.4, Obra P2, 27/11/2026). |
| novo | `scripts/pdf-anotacoes-extrair.py` | +45 / −0 | Extrai as anotações do operador de um PDF revisado (destaques, comentários, tinta, caixas de texto). |
| novo | `scripts/pdf-comentarios.py` | +34 / −0 | Lê os comentários que o operador fez num PDF (marcações e notas) e lista página, tipo, texto do comentário e trecho marcado. |
| novo | `scripts/placar.py` | +142 / −0 | Placar de qualidade por entrega: a métrica que diz se a squad melhorou (Onda 4.1 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/portao.py` | +104 / −0 | Portão de verdade em um comando, com selo (Onda 3.1 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/recontagem-amostra.py` | +76 / −0 | Sorteia a amostra da recontagem às cegas antes de entregar o levantamento (R59.1, Obra P2, 27/11/2026). |
| novo | `scripts/referencias.py` | +185 / −0 | Confere que os arquivos vivos da squad só citam o que existe (Onda 4.2 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/regressao.sh` | +316 / −0 | Regressão única da squad (Onda 3.3 do PLANO-SQUAD-10X, 30/11/2026). Rode ANTES e DEPOIS de mudar qualquer script |
| novo | `scripts/retomar.py` | +144 / −0 | Retomada depois do limite de uso: lista as frentes vivas e gera o re-brief de cada uma (Onda 2.2 do PLANO-SQUAD-10X, 30/11/2026). |
| novo | `scripts/sanidade-texto.py` | +160 / −0 | Sanidade de texto das planilhas de levantamento antes da entrega (R59.5 e R59.10, Obra P2, 27/11/2026). |
| novo | `scripts/xlsx-diff-celulas.py` | +38 / −0 | Compara duas planilhas célula a célula pelos VALORES gravados pelo Excel (o que o operador alterou em relação à nossa emissão). |
| alterado | `scripts/eletrica_cad.py` | +12 / −4 | eletrica_cad — motor de folha CAD do projeto elétrico autoral (MEP Value Council). |
| alterado | `scripts/eletrica_conferir.py` | +4 / −4 | eletrica_conferir — conferência do projeto elétrico pelos ARQUIVOS GERADOS (DXF, PDF), não pelo gerador (R43.18, R43.27). |
| alterado | `scripts/eletrica_entrega.py` | +1 / −1 | eletrica_entrega — memorial (md → PDF A4), planilha de material (xlsx) e PDF único do projeto elétrico autoral. |
| alterado | `scripts/eletrica_folhas.py` | +103 / −33 | eletrica_folhas — folhas do projeto elétrico autoral no padrão de representação de mercado (MEP Value Council). |
| alterado | `scripts/eletrica_geoloc.py` | +1 / −1 | eletrica_geoloc — geolocalização dos pontos elétricos pelos VETORES da planta da arquitetura (R03 do caso de teste). |
| alterado | `scripts/eletrica_pipeline.py` | +15 / −3 | eletrica_pipeline — roda o *projetar-eletrica de ponta a ponta, do zero, e fecha com os PORTÕES. |
| alterado | `scripts/gerar-proposta-pacote.py` | +16 / −17 |  |
| alterado | `scripts/gerar-proposta.py` | +9 / −9 |  |
| alterado | `scripts/hidraulica-esgoto-conexoes.py` | +2 / −2 | Conexões do esgoto pela TOPOLOGIA da linha de centro (saída do esgoto_centro.py). |
| alterado | `scripts/hidraulica-lista.py` | +1 / −1 | Lista de materiais do AltoQi (texto real na prancha) → JSON normalizado. É REFERÊNCIA para validar o motor, nunca fonte. |
| alterado | `scripts/hidraulica-pecas.py` | +1 / −1 | H4 — Peças de utilização, registros, hidrômetros e blocos por camada; H3 — conexões pela topologia do tubo. |
| alterado | `scripts/hidraulica-prumada.py` | +1 / −1 | Prumadas de hidráulica (H5) — colunas verticais entre pavimentos, em metros por sistema × diâmetro × torre. |
| alterado | `scripts/hidraulica-tubos.py` | +4 / −4 | H1/H2 — Tubo hidráulico por sistema × material × diâmetro: horizontal pela planta, vertical pelas peças e pelo isométrico. |
| alterado | `scripts/indices-levantamento.py` | +17 / −5 | Base de índices de levantamento (guarda de sanidade) — R37.12 generalizada (operador, 24/10/2026: "cria vários índices |
| alterado | `scripts/levantamento-acessorios.py` | +2 / −2 | Acessórios de eletroduto na chegada ao quadro, pelo grafo da squad (C2 de PDF ou grafo do DWG). |
| alterado | `scripts/levantamento-comodos.py` | +5 / −5 | Cômodos (dor 6) — polígono de cada ambiente com nome e o cômodo de cada nó do grafo. |
| alterado | `scripts/levantamento-conferir-circuitos.py` | +3 / −3 | C8 — "todo circuito do unifilar tem linha na planta" (e o contrário), por quadro e por INSTÂNCIA do quadro. |
| alterado | `scripts/levantamento-dwg-c1.py` | +8 / −8 | C10 — DWG → formato do C1 (levantamento-vetor.py), com camada, tipo de linha e blocos. |
| alterado | `scripts/levantamento-dwg-leitura.py` | +6 / −6 | DWG (blocos de ponto + fiação por trecho) → leitura no formato do levantamento-calcular.py (C6). |
| alterado | `scripts/levantamento-dwg-nos.py` | +6 / −6 | Blocos do DWG → nós do grafo (rascunho de tipo/altura) e fiação → circuitos por trecho. |
| alterado | `scripts/levantamento-grafo.py` | +2 / −2 | C2 — Grafo de eletrodutos: corridas (C1) + símbolos da prancha → nós (caixas/pontos/quadro) e arestas (trechos). |
| alterado | `scripts/levantamento-integrar-bases.py` | +2 / −2 | Integração de um levantamento completo nas 4 BASES de planilha da ConstrutoraC (Hidrossanitário, Água Fria, Telecom/Elétrica/SPDA, |
| alterado | `scripts/levantamento-ocupacao.py` | +2 / −2 | C8 — ocupação do eletroduto: nº de condutores × seção × Ø do eletroduto, trecho a trecho. |
| alterado | `scripts/levantamento-quadros.py` | +5 / −5 | Dor 7 — unifilar e quadro de cargas → circuitos por quadro, num formato único (`quadros-motor/1`). |
| alterado | `scripts/levantamento-simbolos.py` | +3 / −3 | C4 — Reconhecimento do tipo de cada ponto pela LEGENDA da própria prancha (casamento vetorial de blocos). |
| alterado | `scripts/levantamento-tracinhos.py` | +9 / −9 | C3 — Leitor de tracinhos (fiação) pela geometria vetorial, sem leitura visual. |
| alterado | `scripts/levantamento-vetor.py` | +1 / −1 | C1 — Extrator vetorial padrão: PDF → trechos de eletroduto em metros. |
| alterado | `scripts/levantar_viario.py` | +1 / −1 | Levantamento da implantação VIÁRIA (critério do operador, 14/10/2026). |
| alterado | `scripts/lista-precos-coerentes.py` | +69 / −0 | Trava de coerência de preço e unidade numa lista de material (consolidada de planilha ou LISTA GLOBAL da EAP). |
| alterado | `scripts/marcar.py` | +3 / −3 | Marca no PDF o que o motor entendeu: área do viário (contorno laranja), trechos VIÁRIO (vermelho tracejado) e |
| alterado | `scripts/planilha-base-preencher.py` | +2 / −2 | Preenche uma PLANILHA BASE do operador (xlsx) com um levantamento novo, editando o XML do próprio arquivo: formatação, |
| alterado | `scripts/regressao-viario.sh` | +4 / −4 | Regressão do motor do viário: roda o Obra F às cegas e compara com o tracejado do operador. |
| alterado | `scripts/revisao-apply-ops.ps1` | +9 / −0 |  |
| alterado | `scripts/revisao-auditar-planilha.py` | +1 / −1 | Auditoria de integridade de planilha de levantamento (task revisar-levantamento, Fase 6 e Fase 8). |
| alterado | `scripts/rodar-viario.sh` | +1 / −1 | Roda as pranchas do viário em paralelo (3 de cada vez) e marca cada uma. Log por prancha em log/. |
| alterado | `scripts/viario-medir-eixo.py` | +1 / −1 | Mede a rede do viário pelo EIXO do tubo e lê Ø e material trecho a trecho (depois do motor levantar_viario.py). |
| alterado | `scripts/viario-planilha.py` | +3 / −3 | Planilha de levantamento do viário (implantação) IDÊNTICA ao modelo do operador, a partir da medição pelo eixo. |
| alterado | `scripts/viario-trechos-dwg.py` | +3 / −3 | Esgoto, gordura e pluvial do viário levantados TRECHO A TRECHO, de caixa a caixa, pelo DWG. |
| alterado | `scripts/xlsx_limpar_pacote.py` | +1 / −1 | Limpa o pacote de uma planilha antes de ir ao cliente: vínculos externos e nomes definidos legados (planilha-base com lixo de |
| renomeado | `scripts/empresa_r_base.py` | +? / −? | renomeado de `scripts/emissor_base.py` (anonimização). Base ReportLab no design system Empresa R (Engineering Premium: navy + ouro). |
| renomeado | `scripts/regressao-tag.sh` | +? / −? | renomeado de `scripts/regressao-obra-t.sh` (anonimização). Regressão obrigatória do motor de levantamento (Obra T, aptos A/B/C). |
| renomeado | `scripts/regua_vila_flora.py` | +? / −? | renomeado de `scripts/regua_obra.py` (anonimização). Régua do motor do viário: compara a saída do motor no Obra F com o tracejado vermelho do operador. |

### tasks (32)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| novo | `tasks/aplicar-revisao-operador.md` | +118 / −0 | Aplicar a revisão do operador — da anotação à R+1 e ao placar |
| novo | `tasks/levantar-pci-gas.md` | +127 / −0 | Levantar PCI, Sprinkler e Gás — hidrantes, alarme, extintores, sinalização, emergência, sprinkler e gás (GLP/GN) |
| novo | `tasks/levantar-viario.md` | +125 / −0 | Levantar Viário — redes enterradas da implantação no viário (hidráulica e gás) |
| novo | `tasks/levantar.md` | +196 / −0 | Levantar — fluxo comum de todo levantamento de quantitativos (todas as disciplinas) |
| novo | `tasks/projetar-provisoria.md` | +112 / −0 | Projetar Provisória — Instalação elétrica provisória de canteiro de obras (implantação, demanda, rede enterrada e quadros) |
| novo | `tasks/reengenhar.md` | +120 / −0 | Reengenhar — Reengenharia por Frentes sobre o Levantamento Precificado |
| novo | `tasks/validar-reengenharias.md` | +132 / −0 | Validar Reengenharias — Página com Banco, Leitura, Aplicação e Liberação do Relatório |
| alterado | `tasks/cotar-climatizacao.md` | +7 / −6 | Cotar Climatização — Pacote de cotação de obra pequena (instalador · distribuidor · cliente) |
| alterado | `tasks/esclarecer-aditivo.md` | +3 / −2 | Esclarecer Aditivo — resposta a questionamento do cliente sobre aditivo de obra |
| alterado | `tasks/generate-report.md` | +54 / −2 | Gerar Relatorio Final |
| alterado | `tasks/gerar-laudo-eletromobilidade.md` | +6 / −5 | Gerar Laudo de Eletromobilidade (Pacote de Entrega Fase 1) |
| alterado | `tasks/gerar-proposta.md` | +126 / −48 | Gerar proposta comercial — obra única ou pacote |
| alterado | `tasks/levantar-cabos.md` | +8 / −8 | Levantar Cabos por Quadro, Circuito e Trecho |
| alterado | `tasks/levantar-hvac.md` | +1 / −1 | Levantar HVAC — Linhas Frigorígenas, Dreno, Interligação, VRF, Dutos e Exaustão |
| alterado | `tasks/montar-eap.md` | +63 / −4 | Montar EAP de Instalações no Padrão Obra S (Lista Global → Mapa de Rateio → EAP → Perdas → Dashboard) |
| alterado | `tasks/precificar-levantamento.md` | +12 / −4 | Precificar Levantamento + Dashboard de Orçamento (padrão TAG) |
| alterado | `tasks/precificar-quadro.md` | +4 / −3 | Precificar Quadros Elétricos pelo Diagrama Unifilar (método de fabricante) |
| alterado | `tasks/projetar-eletrica.md` | +11 / −5 | Projetar Elétrica — Projeto elétrico autoral de reforma ou apartamento (F1 a F8, com portões) |
| alterado | `tasks/projetar-quadro.md` | +2 / −1 | Projetar Quadro para o Fabricante (diagramas + documento de fabricação) |
| alterado | `tasks/relatar-analise-levantamento.md` | +46 / −3 | Relatar a Análise Técnica do Levantamento e Entregar ao Cliente |
| alterado | `tasks/revisar-levantamento.md` | +59 / −12 | Revisar Levantamento por Revisão de Projeto (Motor de Revisão) |
| removido | `tasks/analyze-discipline.md` | +0 / −107 | Analisar Disciplina |
| removido | `tasks/apply-validation.md` | +0 / −115 | Aplicar Validação de Campo (Processar Resumo do Operador) |
| removido | `tasks/briefing-project.md` | +0 / −103 | Briefing de Projeto |
| removido | `tasks/gerar-proposta-pacote.md` | +0 / −60 | Task: gerar-proposta-pacote |
| removido | `tasks/levantar-eletrica-completa.md` | +0 / −64 | Levantamento Elétrico Completo na Base do Operador (frentes em paralelo + conferente) |
| removido | `tasks/norms-audit.md` | +0 / −69 | Auditoria Normativa |
| removido | `tasks/resume-project.md` | +0 / −65 | Retomar Projeto |
| removido | `tasks/save-reengineering.md` | +0 / −49 | Salvar Item de Reengenharia |
| removido | `tasks/select-disciplines.md` | +0 / −50 | Selecionar e Priorizar Disciplinas |
| removido | `tasks/validate-reengineerings.md` | +0 / −108 | Validação de Reengenharias (Documento de Campo) |
| removido | `tasks/value-analysis.md` | +0 / −64 | Analise de Engenharia de Valor |

### templates (5)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| alterado | `templates/brief-agente-levantamento.md` | +8 / −2 | Brief — agente de levantamento ({{papel}}: leitor / ferramenteiro / conferente) |
| alterado | `templates/brief-levantamento-cabos.md` | +2 / −2 | BRIEF — Levantamento de cabos por circuito e por trecho · {EMPREENDIMENTO} · uso interno Tecnnika |
| alterado | `templates/eletrica-simbologia-notas-carimbo.md` | +5 / −3 | Template — Simbologia, notas gerais e carimbo neutro (projeto elétrico autoral) |
| removido | `templates/project-briefing-tmpl.md` | +0 / −57 | Briefing de Projeto - Engenharia de Valor |
| removido | `templates/reengineering-item-tmpl.md` | +0 / −66 | Template: Item de Reengenharia |

### workflows (2)

| Situação | Arquivo | +linhas / −linhas | O que é |
|---|---|---|---|
| alterado | `workflows/wf-levantamento.yaml` | +11 / −2 | WF-002: Levantamento de quantitativos (operador + agentes) |
| removido | `workflows/wf-value-engineering.yaml` | +0 / −530 | WF-001: Value Engineering Analysis |
