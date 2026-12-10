# Entrevista com o Chief da squad (versão de trabalho 1.46.0), 10/12/2026

**Como foi feita.** Quatro perguntas, na mesma sessão, ao coordenador da squad ativado pela skill dele na versão de
trabalho (`/mepvaluecouncil-council-chief`), em modo só leitura (`--permission-mode plan`, ferramentas Read, Grep, Glob).
A conversa rodou pelo Claude Code em modo não interativo (`claude -p`, com `--resume` entre as perguntas), em vez de
`tmux send-keys`: a mesma conversa, sem depender de ler a tela. As respostas abaixo estão na íntegra, com os nomes de
obra, cliente e pessoa anonimizados pelo mesmo mapa do pacote (Obra A, Construtora C ...).

**Regra de rastreabilidade.** Cada afirmação do Chief usada no pacote ou no dossiê foi conferida no arquivo. O quadro
abaixo traz o que foi conferido e as divergências; vale o arquivo.

| Afirmação do Chief | Conferido em | Resultado |
|---|---|---|
| As versões 1.43.1 a 1.46.0 não estão commitadas no git da versão de trabalho | `git log` e `git status` do `config.yaml` (último commit `b805a219`, 1.43.0; `CHANGELOG.md` e `config.yaml` modificados) | **Confere.** O pacote foi montado da pasta de trabalho (1.46.0), não do último commit |
| A skill do coordenador caiu de 61 para 12 mil caracteres, e o agente para 17 mil | `wc -m` hoje: skill 14.309, agente 19.391 | **Diverge nos números atuais**: os valores citados são os da 1.41.0; os arquivos cresceram depois (regras R64, R65) |
| O `config.yaml` lista 23 tasks vivas | `components.tasks` do `config.yaml` | **Confere** (23) |
| A squad não tem `requirements.txt` | `ls` na versão de trabalho | **Confere.** O pacote passou a ter um, conferido pelos imports dos scripts |
| A recontagem às cegas só é conferida pelo tamanho do arquivo | `scripts/portao.py`: `os.path.getsize(a.recontagem) > 200` | **Confere** |
| O hook `hook-portao-entrega.py` não está registrado | `.claude/settings.json` e `settings.local.json` da versão de trabalho: 0 menções | **Confere** |
| O workflow está atrás das tasks: cita `levantamento-integrar-bases.py` e `build_cabos_premium.py` e não cita o `portao.py` | `workflows/wf-levantamento.yaml` (v1.4, 24/10): 2 menções aos scripts antigos, 0 ao `portao.py` | **Confere** |
| Nenhuma task cita `.claude/rules` | `grep` em `tasks/*.md`: 0 arquivos | **Confere** |
| O coordenador lê só o `licoes-nucleo.md` e não o `lessons-learned.md` inteiro | skill e `agents/council-chief.md` | **Confere no coordenador, mas diverge em dois especialistas:** `agents/ev-mobility-specialist.md` e `agents/hvac-specialist.md` ainda mandam ler o `lessons-learned.md` inteiro ("MANDATORY — Read data/lessons-learned.md"). No pacote, o comando e o subagente de cada especialista mandam ler o núcleo e consultar o resto pelo `licoes.py` |
| Não há obra de teste para o fluxo principal | busca em `tasks/`, `templates/`, `data/modelo/`, `exemplo/` | **Confere.** O pacote ganhou `exemplo/teste_portao.py`, a sugestão do próprio Chief (defeitos plantados) |

---

### Pergunta 1
/mvc-council-chief Sou o operador. Vou dar uma aula hoje com a squad empacotada para rodar fora da versão de trabalho, e o pacote está na versão 1.26.0 (06/11/2026). Pergunta 1: o que mudou na squad desde a 1.26.0 até hoje? Responda pelos arquivos (CHANGELOG.md, config.yaml, agents/, tasks/), citando o arquivo de cada afirmação. Só leitura: não altere nada.

### Resposta 1 (saída 0)
Esta é a resposta, montada só com leitura dos arquivos. Nada foi alterado.

# O que mudou na squad da 1.26.0 (06/11) até hoje (10/12)

**Resumo:** a squad foi da **1.26.0 para a 1.46.0** (`config.yaml`, `pack.version: 1.46.0`). Foram 20 versões, e a maior mudança é de forma: o pacote da sua aula tem outros comandos, outros agentes e outras tasks. Ele roda o fluxo antigo, o `*start-analysis`, que foi arquivado em 30/11.

**Aviso antes da aula:** as versões **1.43.1 a 1.46.0 ainda não foram commitadas**. Estão só na sua pasta de trabalho (`git diff` do `CHANGELOG.md`, `config.yaml`, `agents/` e `tasks/`). No git, a última versão registrada é a 1.43.0 (commit `b805a219`). Se o pacote sair do git, essas cinco versões ficam de fora.

## 1. Mudança de estrutura: a que mais afeta o pacote (1.41.0, 30/11)

Fonte: `CHANGELOG.md` §1.41.0 e `archive/LEIA-ME.md`.
- **O ciclo original foi arquivado.** Uma auditoria nas 28 obras mostrou que ele nunca foi usado. Foram para `archive/` 13 tasks:
  - do ciclo original: `analyze-discipline`, `value-analysis`, `save-reengineering`, `norms-audit`, `briefing-project` e `select-disciplines`, junto com o `wf-value-engineering`;
  - fundidas em outras tasks: `levantar-eletrica-completa`, `validate-reengineerings`, `apply-validation` e `gerar-proposta-pacote`;
  - substituídas: `resume-project`, `update-squad` e `delete-squad`.
- **Agentes:** `norms-auditor` e `special-systems-specialist` saíram. O `electrical-specialist` passou a cobrir também telecom, CFTV, SDAI e SPDA, e o `value-engineer` passou a ser o agente da reengenharia. Hoje são 7 agentes em `agents/`.
- **Tasks novas do fluxo real:** `levantar` (com uma disciplina como parâmetro), `levantar-pci-gas`, `levantar-viario`, `reengenhar`, `validar-reengenharias`, `aplicar-revisao-operador` e `gerar-proposta`, que agora cobre obra única e pacote. O `config.yaml` lista 23 tasks vivas.
- **Coordenador:** a skill caiu de 61 para 12 mil caracteres e o agente, de 61 para 17 mil. Saíram a persona, o `voice_dna` e o `HALT`. Se a ativação já traz um pedido, o coordenador executa o pedido.
- **`config.yaml`:** os blocos `handoff_protocol`, `sinkra_composition` e `token_registry` foram para `archive/config-pipeline-ve.yaml`.

## 2. Memória e execução (1.39.0 e 1.40.0, 30/11)

Fonte: `CHANGELOG.md`.
- **Lições:**
  - O coordenador deixou de ler o `lessons-learned.md` inteiro. Antes, a leitura parava na linha 2.000, e as categorias 27 a 61 nunca entravam.
  - Agora ele lê o `data/licoes-nucleo.md`, com 30 regras, e consulta o resto pelo `scripts/licoes.py`.
  - As decisões do operador ficam em `data/decisoes-operador.jsonl`, com o escopo de cada uma.
- **Scripts de execução:**
  - `job.py`: jobs longos;
  - `estado.py`: escreve o `ESTADO.md` de cada obra;
  - `retomar.py`: retomada depois do limite de uso;
  - `ordem.py`: ordens numeradas, com recibo;
  - `portao.py`: selo com sha256 de cada arquivo entregue;
  - `placar.py`: correções do operador por entrega;
  - `regressao.sh`: regressão única.

## 3. Motor único (1.42.0 e 1.43.0, 30/11)

Fonte: `CHANGELOG.md`.
- **Por quê:** havia 411 mil linhas de código reescritas dentro das pastas das obras. Agora o código fica em `scripts/motor/`, e a obra guarda só dados e configuração, em `data/motor/obras/<obra>.yaml`.
- **Peças novas:** livro de correções, cartões da análise crítica como dados, e uma esteira que só refaz o que mudou.
- **Planilha no modelo do cliente:** sai por `bases.py`, com abas, consolidada, textos e o painel «Dashboard · Orçamento».
- **Prova:** o Obra P2 R01 e o Obra U R01 foram regerados pelo motor e bateram item a item, ao centavo.

## 4. Regras novas de entrega (1.43.1 a 1.46.0, 02 a 09/12, ainda não commitadas)

Fonte: `CHANGELOG.md`.
- **1.43.1:** EAP refeita na estrutura de locais pedida pelo cliente (R63). A `tasks/montar-eap.md` ganhou a Fase 5.
- **1.43.2:** reengenharia que muda rota, posição ou montagem vai ao cliente com corte em 3D em escala e estudo sobre a arquitetura (R64.1, "desse nível para cima"). O `scripts/eng3d.py` subiu para a squad, e as tasks `reengenhar.md` e `generate-report.md` passaram a apontar para essa regra.
- **1.44.0:** conferência de cadastro e mercado antes de fechar a EAP (R65.6), com o `conferir-cadastro.py` e uma página de resposta do operador item a item.
- **1.45.0:** toda EAP sai pronta no padrão da EAP R04 do Obra U (DO-140, R65.13). A `tasks/montar-eap.md` (versão 1.2), o `agents/council-chief.md` e a skill trazem essa regra.
- **1.46.0:**
  - As ITs 2026 do Corpo de Bombeiros de SP (Portaria CCB-021/812/2026) viraram a base da squad, com 43 fichas em `data/normas-sp-cbpmesp/`.
  - O `agents/ev-mobility-specialist.md` passou a seguir a IT-41/2026.
  - A troca 2025 → 2026 entrou em `fire-protection-specialist.md`, `electrical-specialist.md`, `hvac-specialist.md`, `tasks/levantar-hvac.md` e `config.yaml`. O diff do `config.yaml` mostra a troca na lista de normas.

## 5. De 1.27.0 a 1.36.0 (10 a 30/11): mais obras e lições do que estrutura

Fonte: `CHANGELOG.md`.
- **Lições por obra:** Obra D (categorias 46, 49 e 50), Obra L (48 e 52) e Obra A (53 a 55). A 1.33.0 também fixou o nome das planilhas entregues (categoria 54).
- **1.34.0:** a `tasks/revisar-levantamento.md` passou para a versão 2.0, com a variante Obra A.
- **1.35.0 e 1.36.0:** comando novo `*projetar-provisoria` (`tasks/projetar-provisoria.md`, versões 1.0 e 1.1).

## Atenção para o pacote fora da versão de trabalho

- **Mudança sem registro no CHANGELOG:** a `tasks/gerar-proposta.md` tem alterações que nenhuma versão descreve. A proposta passa a ser assinada só pelo contratante e por você (R62.3), e o preço do projeto autoral parte do custo medido, em três opções (R62.1, R62.2, DO-116).
- **Dependências fora da pasta da squad:**
  - as regras por fase ficam em `.claude/rules/mep-licoes-*.md`, na versão de trabalho;
  - a skill fica em `.claude/skills/`;
  - a biblioteca de normas fica em `$MVC_BIBLIOTECA/`, fora do git (`CHANGELOG.md` §1.39.0 e §1.46.0).

  Copiar só `` deixa essas três de fora.

Para a aula, vale gerar o pacote a partir desta versão de trabalho, a 1.46.0, ou commitar antes. Na 1.26.0, a turma vai ver comandos e agentes que já não existem.

### Pergunta 2
Pergunta 2: qual é o fluxo principal da squad, de ponta a ponta (do pedido do operador à entrega), e quais são os fluxos alternativos? Cite a task e o workflow de cada etapa e os portões/pontos de verificação.

### Resposta 2 (saída 0)
# Fluxo da squad, do pedido à entrega

A squad tem **um único workflow vivo**, o `workflows/wf-levantamento.yaml` (v1.4, de 24/10). É o único arquivo em `workflows/`; o antigo `wf-value-engineering` está em `archive/`. O fluxo principal vai do levantamento à entrega e continua na reengenharia. Esse workflow cobre só a primeira parte, do pedido à entrega do levantamento. Da reengenharia em diante, quem amarra o encadeamento são as próprias tasks: cada uma diz qual vem depois.

Princípio do workflow (`wf-levantamento.yaml`): "O agente LÊ, o motor CALCULA, o operador DECIDE."

## Fluxo principal: levantamento até a reengenharia

| # | Etapa | Task | Fase do workflow | Portão ou ponto de verificação |
|---|---|---|---|---|
| 0 | Pedido chega ao coordenador | skill `mvc-council-chief` e `agents/council-chief.md` | — | Lê o `data/licoes-nucleo.md`. Com obra em andamento, roda `scripts/estado.py` e lê o `ESTADO.md` |
| 1 | Abertura | `tasks/levantar.md` F0 | F0_abertura | **Portão do operador:** valida o `building.yaml` (modelo do edifício) e as fronteiras, por perguntas numeradas, no máximo 3 |
| 2 | Ferramentas nas pranchas | `tasks/levantar.md` + método da disciplina (`levantar-cabos`, `-hidraulica`, `-hvac`, `-pci-gas`, `-viario`) | F1_ferramentas | Escala e pontas livres conferidas |
| 3 | Leitura pelas frentes, em paralelo | idem, com o brief de `templates/brief-agente-levantamento.md` | F2_leitura | Brief leva as lições de `licoes.py pacote`. Instrução de fronteira vai por `ordem.py`, com recibo. Job longo vai por `job.py`. Pronto quando: motor com 0 divergência sem justificativa e lista de estimativas com o porquê |
| 4 | Conferência | `levantar.md` + `tasks/guardar-indices-levantamento.md` | F3_conferencia | Conferente às cegas refaz pelo menos 10 % da amostra. Guarda de índices: nenhum alerta sem explicação |
| 5 | Decisões do operador | — | F4_decisao + F6_rodadas | Lista numerada com impacto em m e R$. Cada rodada gera uma revisão R+1 |
| 6 | Preço | `tasks/precificar-levantamento.md` | F7_precificacao | `lista-precos-coerentes.py` com 0 ERRO e avisos G e H justificados. Confiança A só com SINAPI pelo código ou cotação. Conferência linha a linha pelo Excel |
| 7 | EAP | `tasks/montar-eap.md` (v1.2) | F8_eap | `conferir-cadastro.py --estrito` com 0 K2, K3 e K4 (R65.6). Foto de cada aba contra o Obra U R04 (R65.10, R65.13). Painel "EAP confere com a Lista Global" |
| 8 | Análise crítica | `tasks/relatar-analise-levantamento.md` | F9_analise_tecnica | `analise-critica-crivo.py`: nenhum cartão sai sem a marca do operador (R61.2) |
| 9 | Portão de verdade | `checklists/entrega-levantamento-checklist.md` | F9b_portao_de_verdade | Recontagem às cegas (`recontagem-amostra.py`), preço, `sanidade-texto.py` com 0 ERRO e `pagina-validacao-conferir.py` com 0 problema. Depois, `portao.py` grava o selo com o sha256 de cada arquivo (portões da `levantar.md`) |
| 10 | Entrega | `relatar-analise-levantamento.md`, seção «Pacote e e-mail» | F10_entrega | A squad escreve o e-mail e o operador envia. Antes, a pasta do Drive é conferida por nome e tamanho (R55.6) |
| 11 | Reengenharia | `tasks/reengenhar.md` | (fora do workflow) | Entra só depois do levantamento e da análise crítica, por decisão do operador de 16/11. Exige lições no brief, ordem com recibo, crivo e `portao.py` nas planilhas R+1 |
| 12 | Validação pelo operador | `tasks/validar-reengenharias.md` | (fora do workflow) | Página conferida por `pagina-validacao-conferir.py`. Nada se aplica sem a marca do operador. Termina com `validation_status = "validated"` no `state.json` |
| 13 | Relatório de reengenharias | `tasks/generate-report.md` | (fora do workflow) | **Pré-condição:** `validated` no `state.json`. Travas de linguagem ao cliente. A RE que muda rota sai no nível da R64.1, com corte em 3D (`eng3d.py`). PDF pela skill `relatorio-tecnico-pdf` |

## Pontos de verificação que valem em todas as etapas

Fonte: coordenador e `wf-levantamento.yaml`.
- **"CICLO OK" não é prova.** Ele mostra que o resultado é consistente, não que está certo. Sem o selo do `portao.py`, nada vai para a pasta da obra.
- **Prova para o operador:** cada item que ele valida leva o recorte da prancha com pelo menos 1.600 px, o código da prancha e o antes × depois.
- **O que pede o sim do operador:** envio ao cliente, escrita na planilha antes da decisão dele, nome de responsável técnico, retirada de item que ele mandou manter e decisão de uma obra virando regra geral.
- **Fechamento de cada entrega:** a correção vai para o livro (`livro.py`), a decisão para `decisoes-operador.jsonl` e a lição para o `lessons-learned`. A `regressao.sh` passa antes do commit.

## Fluxos alternativos

**A. Ciclos de revisão do fluxo principal**
- **O operador devolve uma entrega anotada** → `tasks/aplicar-revisao-operador.md`. Cada pedido vira uma linha, a squad emite a R+1 e mede no placar. Portões: crivo, `ordem.py conferir`, `job.py estado` e `portao.py` com `--recontagem`.
- **O projetista revisa o projeto** → `tasks/revisar-levantamento.md` (v2.0, variante Obra A). Portões:
  - **GATE 1:** nada se escreve antes de o operador decidir;
  - **GATE 2:** comparativo 100 % explicado;
  - **GATE 3:** o checklist de entrega inteiro.
- **O cliente pede outra estrutura de locais depois da entrega** → `tasks/montar-eap.md`, Fase 5 (R63).

**B. Entregas avulsas, sem workflow, cada uma com os portões da própria task**
- **Proposta comercial** → `tasks/gerar-proposta.md`, de obra única ou de pacote. O `portao.py` não se aplica aqui. O portão é o `validar_proposta.py --proibidos`, a página vista em imagem e a revisão anterior intacta (R48.7).
- **Projeto elétrico de unidade** → `tasks/projetar-eletrica.md`: portões P00–P17 (`CHANGELOG.md` §1.26.0) e conferências por script.
- **Provisória de canteiro** → `tasks/projetar-provisoria.md`: conferências de entrega e travas do `material.py` e do `folhas.py`.
- **Quadro para o fabricante** → `tasks/projetar-quadro.md`: GATE 1 (decisões técnicas) e GATE 2 (rascunho validado).
- **Preço de quadro pelo unifilar** → `tasks/precificar-quadro.md`, com a seção de Gates.
- **Laudo de recarga de veículo elétrico** → `tasks/gerar-laudo-eletromobilidade.md`. No Step 2, a squad pergunta ao operador e nunca assume.
- **Cotação de climatização de obra pequena** → `tasks/cotar-climatizacao.md`.
- **Resposta sobre aditivo** → `tasks/esclarecer-aditivo.md`.

**C. Retomada depois de queda por limite de uso** → `scripts/retomar.py <obra>` gera o re-brief de cada frente que estava rodando. Não há task para isso: a `resume-project` está arquivada (`archive/LEIA-ME.md`).

## Pontos fracos para mostrar na aula

1. **O workflow está atrás das tasks.** O `wf-levantamento.yaml` é de 24/10 e ainda manda integrar por `levantamento-integrar-bases.py` e gerar o memorial por `build_cabos_premium.py` (F5). Desde a 1.42.0 a regra é o motor único (`scripts/motor/`, `bases.py`), e o workflow nem menciona o `portao.py` nem a conferência de cadastro da EAP. Hoje, onde o workflow e as tasks divergem, quem manda são as tasks e o coordenador.
2. **O fluxo da reengenharia não tem workflow.** A ordem `reengenhar` → `validar-reengenharias` → `generate-report` só existe nas linhas "Depois desta" das tasks e na pré-condição do `generate-report`.
3. **Fora do levantamento não há portão único.** Proposta, laudo e projetos dependem do validador de cada task, porque o `portao.py` só aceita planilha de levantamento (seção Portões da `gerar-proposta.md`).

### Pergunta 3
Pergunta 3: quais tasks dependem de recursos exclusivos da versão de trabalho ou desta máquina (skills de fora da squad, .claude/rules, caminhos absolutos, ferramentas de DWG, bibliotecas locais, APIs pagas, Excel/PowerShell)? Para cada uma, como replicar sem o versão de trabalho? Cite os arquivos.

### Resposta 3 (saída 0)
# Dependências das tasks fora da squad

**Resumo:** quase nada depende da versão de trabalho em si. O que prende as tasks é **esta máquina**:
- três skills na sua pasta pessoal, `~/.claude/skills/`, e não no repositório da versão de trabalho;
- o Python em `o ambiente Python do pacote (.venv)`, sem `requirements.txt` na squad;
- a biblioteca em `$MVC_BIBLIOTECA` (7,4 GB);
- o Excel do Windows controlado por PowerShell a partir do WSL;
- ferramentas de DWG e o `cadcraft-cli`, compilados localmente.

Nenhuma task cita `.claude/rules` nem comandos da versão de trabalho. A ligação com o versão de trabalho está só no coordenador e em dois casos da regressão. Nas tasks não achei chamada a API paga: o que se paga é a assinatura do Claude e a licença do Excel.

## 1. O que é da versão de trabalho

| Recurso | Onde aparece | Como replicar |
|---|---|---|
| Skill do coordenador em `.claude/skills/mvc-council-chief/SKILL.md`, dentro do repositório | ativação de todas as tasks | Copiar o `SKILL.md` para `.claude/skills/` do projeto novo, ou usá-lo como `CLAUDE.md`. Os `*comandos` são só texto que o modelo interpreta |
| YAML do agente (`agent`, `commands`, `dependencies`) em `agents/council-chief.md` | ativação por `@agente` na versão de trabalho (`CHANGELOG.md` §1.41.0) | Fora da versão de trabalho, ninguém lê esse YAML. A skill basta |
| Regras por fase em `.claude/rules/mep-licoes-*.md` | carregam sozinhas quando se mexe nos arquivos da fase; nenhuma task as cita | `python3 scripts/licoes.py regras --saida <projeto>/.claude/rules`. Sem `--saida`, o script grava na raiz da versão de trabalho (`scripts/licoes.py:212`). As tasks já usam `licoes.py pacote`, que entrega o mesmo conteúdo sob demanda |
| Regressão e conferência de referências | `scripts/regressao.sh:268` e `scripts/referencias.py:8` procuram a skill em `$RAIZ/.claude/skills/…` | Fora da versão de trabalho, apontar `RAIZ` para o projeto novo. Sem isso, o caso 6b falha |

## 2. Skills de fora da squad

Estão todas em `~/.claude/skills/`, e nenhuma no repositório (conferido).

| Skill | Tasks e linhas | Como replicar |
|---|---|---|
| `relatorio-tecnico-pdf` | `generate-report.md` 19, 31, 56, 64, 70, 109, 113 · `relatar-analise-levantamento.md` 75–76 (usa o `.venv` da skill) · `revisar-levantamento.md` 18, 75 · `gerar-laudo-eletromobilidade.md` 44 · `cotar-climatizacao.md` 35 · `projetar-quadro.md` 26–27 · `levantar.md` 177. O `scripts/quadro-fabricante-pdf.py` também aponta para a skill | Levar a pasta inteira no pacote e recriar o `.venv` dela. Nesta sessão ela também aparece como `anthropic-skills:relatorio-tecnico-pdf`, ou seja, já existe uma cópia no claude.ai |
| `proposta-tecnnika` | `gerar-proposta.md` 57 (`proposta_v2_referencia.py`), 74 (`.venv` da skill), 79 (`validar_proposta.py`), 112 | Mesmo caminho. Também aparece como `anthropic-skills:proposta-tecnnika` |
| `ler-dwg` | `levantar.md` 76 (conversão ODA sob `flock`) · `levantar-hvac.md` 40–43 (inventário, comprimentos, blocos, recorte) | O código está **em outro repositório**, `<repositório pessoal>/.claude/skills/ler-dwg/scripts/`. O venv, o `ODAFileConverter.AppImage` e o LibreDWG ficam em `~/.local/share/dwg-tools/` (`SKILL.md` da ler-dwg, linhas 16–17). Para replicar: levar `dwg_ler.py` e `dwg_indice.py` com o ezdxf e baixar o ODA File Converter, que é gratuito. Sem nada disso, a leitura segue pelo PDF (`levantamento-vetor.py`) |
| `artifact-capabilities` + Artifact/ArtifactData | `validar-reengenharias.md` 50–65 (página publicada com banco; respostas lidas por `ArtifactData list`) · `montar-eap.md` 105 · `projetar-quadro.md` 17, 51 | Recurso do Claude Code com login no claude.ai, não da versão de trabalho. Sem ele: página HTML estática que baixa um JSON de respostas. A página de conferência de cadastro já tem essa saída (`CHANGELOG.md` §1.44.0). Na `validar-reengenharias`, o passo 7 passaria a ler o arquivo baixado em vez do `ArtifactData` |
| `pdf-vision` (MCP) | `generate-report.md` 81 · `levantar-hvac.md` 43 | `pdftoppm` (está no sistema) e leitura da imagem |

## 3. Caminhos fixos e bibliotecas locais

| Recurso | Tasks e scripts | Como replicar |
|---|---|---|
| `o ambiente Python do pacote (.venv)` (615 MB) | `aplicar-revisao-operador.md` 26, 30 · `cotar-climatizacao.md` 40 · `gerar-proposta.md` 55, 74, 79 · `levantar-cabos.md` 54 · `levantar-hidraulica.md` 24. Scripts: `portao.py`, `regressao.sh`, `xlsx-diff-celulas.py`, `pdf-comentarios.py`, `eletrica_cad.py` e outros | **A squad não tem `requirements.txt`** (conferido). Os pacotes do venv são: ezdxf, pdfplumber, pymupdf, pypdfium2, openpyxl, pycel, opencv-headless, shapely, networkx, numpy, reportlab, ifcopenshell, pillow, ruamel e pyyaml. Gerar o arquivo e criar o venv no destino |
| `$MVC_BIBLIOTECA` (7,4 GB: `hvac`, `indices`, `normas`, `projetos`) | `levantar.md` 30 (cópia do projeto do cliente) · `guardar-indices-levantamento.md` 15, 36 e `scripts/indices-levantamento.py:16` (caminho fixo) · `cotar-climatizacao.md` 19 · `esclarecer-aditivo.md` 18 | **Índices:** levar as fichas JSON. **Normas:** as fichas já estão em `data/normas-sp-cbpmesp/`, e os PDFs da portaria são públicos. **Projetos:** são dados dos clientes e não vão no pacote; usar uma obra de exemplo |
| Modelos da EAP em `99 - Finalizadas/…` (Obra U R04, Obra S R05) | `montar-eap.md` 7, 16. O `montar_eap.ps1` abre uma cópia do Obra S | Sem o arquivo-modelo, a EAP não sai. Levar um modelo limpo, sem dados da Construtora C |
| Implementações de referência em `data/projects/<obra>/` | `montar-eap.md` (`obra-a/reports/eap-r02/`), `levantar*.md`, `reengenhar.md`, `validar-reengenharias.md` | Ficam dentro da squad, mas são obras de clientes. Para a aula, uma obra anonimizada |
| `cadcraft-cli` em `~/ferramentas/cadcraft/target/release/` | `projetar-eletrica.md` 80, 139 · `scripts/eletrica_cad.py` | Binário compilado na máquina (`target/release`). Precisa do código-fonte e de compilar de novo. Sem ele, a `*projetar-eletrica` não gera folha CAD |
| Fontes do DWG TrueView em `$MVC_SHX_FONTES` | `levantar-cabos.md` 65 · `scripts/levantamento-comodos.py:30` | O DWG TrueView é gratuito para Windows. Ou passar `--fontes` apontando para qualquer pasta de fontes SHX |
| Conversas do Claude Code em `~/.claude/projects/**.jsonl` | `gerar-proposta.md` 45 (`scripts/custo-api.py`) | Não chama API: lê as conversas e calcula um "custo-sombra". Fora do Claude Code, o operador informa as horas |

## 4. Excel e PowerShell (Windows pelo WSL)

**Tasks:**
- `montar-eap.md` 9, 41, 58, 113: `montar_eap.ps1`, `ux_eap.ps1`, `acabamento_r04.ps1` e `excel-fotos-abas.ps1`, com `powershell -STA`;
- `precificar-levantamento.md` 44, 64: `revisao-apply-ops.ps1` e `excel-conferir.ps1`;
- `precificar-quadro.md` 71 e `revisar-levantamento.md` 28, 67, 130: `revisao-apply-ops.ps1`, pelo Excel COM;
- `levantar.md` 133: abrir e gravar pelo Excel é job longo, rodado via `powershell.exe`.

**Motor e scripts:**
- `scripts/motor/escrever.py` 198–233 usa `tasklist.exe`, `powershell.exe` e `/mnt/c/Users/Public/Documents`;
- `scripts/motor/painel.py` 391–403 também usa o Excel;
- `bases.py` 383 recalcula pelo Excel;
- `regressao.sh` 205 e 222 e `job.py:15` chamam o `powershell.exe`;
- o `email-para-outlook.py` usa o PowerShell para a área de transferência (`relatar-analise-levantamento.md` 97, `revisar-levantamento.md` 125).

**Como replicar:** só em Windows com Excel instalado e licenciado, de preferência com WSL, como nesta máquina. A squad não tem caminho testado sem Excel:
- `bases.py --sem-painel` tira o painel, mas a recalculação continua chamando o Excel (linha 383);
- gravar pelo openpyxl perde formatação e valores calculados (`revisar-levantamento.md` 67, R40.9);
- LibreOffice seria adaptação nova, sem nenhum caso de prova na regressão.

## 5. Conectores e web

- **Google Drive do operador:** `generate-report.md` 85, 95, 120 · `gerar-laudo-eletromobilidade.md` 111, 120 · `relatar-analise-levantamento.md` 92. **Replicar:** cópia manual para a pasta de entrega.
- **Outlook (conector e área de transferência):** `relatar-analise-levantamento.md` 97 · `revisar-levantamento.md` 125. **Replicar:** e-mail em markdown para colar.
- **Web, preço de distribuidores:** `precificar-levantamento.md` 21–22 (mediana VTEX de Dimensional, Andra e outros). Os agentes precisam de acesso à web. O SINAPI é download público (`generate-report.md` 151 usa um dump local).

## Portabilidade por task

- **Rodam com Python + venv, sem Excel:** `reengenhar`, `aplicar-revisao-operador`, `levantar-pci-gas`, `levantar-viario` (com DXF), `levantar-hidraulica`, `guardar-indices-levantamento` (com as fichas), `esclarecer-aditivo` e `projetar-provisoria`.
  - Ressalva: `reengenhar` e `aplicar-revisao-operador` terminam em `portao.py` sobre planilhas R+1, e regerar essas planilhas pelo motor passa pelo Excel.
- **Precisam de skill copiada:** `generate-report`, `relatar-analise-levantamento`, `gerar-laudo-eletromobilidade`, `cotar-climatizacao`, `projetar-quadro` e `gerar-proposta`.
- **Precisam de Windows e Excel:** `montar-eap`, `precificar-levantamento`, `precificar-quadro`, `revisar-levantamento` e a etapa de planilha do `levantar`.
- **Precisam de Claude Code com claude.ai:** `validar-reengenharias` e, em parte, `projetar-quadro` e `montar-eap`.
- **Só nesta máquina:** `projetar-eletrica` (`cadcraft-cli`) e a leitura de DWG (`ler-dwg` + ODA).

**Kit mínimo para a aula, se quiser montar:**
1. a pasta da squad sem `data/projects/` de clientes, mais uma obra de exemplo;
2. as pastas das três skills (`relatorio-tecnico-pdf`, `proposta-tecnnika` e `ler-dwg`, com o código que está no `mega-brain-pro`);
3. um `requirements.txt` gerado do venv;
4. as fichas de índices;
5. um modelo de EAP limpo;
6. o aviso de que EAP, preço e revisão exigem Windows com Excel.

Por ser pergunta de leitura, não criei nem alterei nada.

### Pergunta 4
Pergunta 4: qual é a entrada mínima para um teste completo do fluxo principal fora da versão de trabalho, e como é uma saída de qualidade (o que o portão de entrega confere)? Cite os arquivos.

### Resposta 4 (saída 0)
# Entrada mínima para testar o fluxo fora da versão de trabalho e o que o portão confere

**Resumo:** a squad **não tem obra de teste**. Procurei "obra de teste", "obra de exemplo", "fixture" e "caso mínimo" em `tasks/`, `templates/`, `checklists/`, `data/*.md`, `data/modelo/`, `scripts/*.sh` e no `README.md`, sem resultado. O único caso de ouro completo é o Obra P2, e ele não serve para levar:
- está **fora do git**: 0 arquivos rastreados em `data/projects/construtora-i-obra-p/levantamento-obra-p2/`, que ocupa 1,1 GB no disco;
- é obra de cliente;
- o contrato de integração tem caminhos desta máquina: `preencher: ~/…` e `excel_tmp_win: 'D:\obra-p2-r01'` (`obra-integracao-r00.yaml`, linhas 23–25).

Para a aula, é preciso montar uma obra pequena e anonimizada. A saída de qualidade é a que passa no `scripts/portao.py` e recebe o selo. O portão, porém, confere menos do que o checklist pede (seção 3).

## 1. Entrada mínima

**Minha recomendação para o teste:** uma disciplina só, de leitura por PDF, sem DWG e sem cabos, como água fria ou incêndio, com 2 a 4 pranchas: um térreo e um pavimento-tipo. Pela pergunta 3, são as disciplinas que rodam só com Python. A elétrica exige mais insumos: unifilar, memorial de cabos e `cabos_*.json` (`tasks/levantar-cabos.md`).

| # | Entrada | Para quê | Onde a squad pede |
|---|---|---|---|
| 1 | Pranchas em PDF vetorial + inventário (código, revisão, formato, título, responsável) | abertura e leitura | `tasks/levantar.md` 30–31 |
| 2 | Decisões de escopo do operador: disciplinas, executivo ou pré-executivo, organização das planilhas, local e zona | define as abas e colunas | `levantar.md` 32 |
| 3 | `building.yaml`: pavimentos, piso a piso, multiplicadores, modelo vertical e fronteiras com um dono | portão do operador na F0 | `levantar.md` F0, passo 3. Exemplo: `data/projects/obra-a/building.yaml` |
| 4 | Modelo de planilha do cliente (.xlsx) | escrita das bases | `levantar.md` 33 |
| 5 | Modelo de EAP (Obra S R05 e padrão Obra U R04) | EAP | `tasks/montar-eap.md` 7, 16 |
| 6 | Lista de materiais do projetista (opcional) | só para conferir, nunca como fonte | `levantar.md` 34 (R58.2, R27.20) |
| 7 | Lições: `data/licoes-nucleo.md` + `licoes.py pacote` | brief das frentes | `levantar.md` 35. Já vêm na squad |
| 8 | Contrato de integração `obra-integracao-rNN.yaml` | integração | `levantar.md` F3, passo 2. Chaves mínimas no exemplo do Obra P2: `obra`, `caminhos`, `frentes`, `contrato`, `unidades`, `limpeza`, `tokens_proibidos`, `bases`, `precos`, `termos_cliente` |
| 9 | Camada do motor `data/motor/obras/<obra>.yaml` (`herda`, `motor.colunas`, `precos`, `etapas`) e esteira `data/motor/esteiras/<obra>.yaml` | motor único | Modelos: `data/motor/obras/obra-p2-r01.yaml` (53 linhas) e `data/motor/esteiras/obra-p2-r01.yaml` |
| 10 | Preços: `precos_itens.json` da frente de preço (SINAPI público + mercado) | precificação | `tasks/precificar-levantamento.md` 15–22. Caminho citado em `tasks/reengenhar.md`, nas Entradas |

## 2. O que cada etapa produz

| Etapa | Produz | Fonte |
|---|---|---|
| F0, abertura | `RELATORIO-F0.md` + `fatos.yaml` (folha e citação em cada linha), `building.yaml`, `BRIEF-COMUM.md` | `levantar.md` F0 |
| F1, frentes | Os entregáveis abaixo | `levantar.md` F1, passo 5 |
| F2, conferente às cegas | Conta antes de abrir o gabarito (`cega_*.json`). Concilia item a item em `conciliacao.json`, com diferença até 5 % ou causa escrita | `levantar.md` F2 |
| F3, integrador | Planilhas `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx`. Σ(qtd × mult) de entrada igual à de saída. Excel igual ao Python | `levantar.md` F3. Nome pela R54.1 |
| Preço e EAP | Planilha precificada e `EAP - {Obra} - Rxx.xlsx` | `precificar-levantamento.md`, `montar-eap.md` |
| Análise crítica | Os cartões passam pelo `crivo.json`; o PDF sai pela skill de relatório | `relatar-analise-levantamento.md` |

Entregáveis de cada frente na F1:
- `itens.json`, com os campos obrigatórios de `data/modelo/item.schema.json`: `disciplina`, `sistema`, `local`, `prancha`, `folha_titulo`, `mult`, `item`, `unid`, `qtd`, `metodo`, `confianca` e `evidencia`;
- `analise_critica.json`, `duvidas.json`, `RELATORIO.md` e `PROGRESSO.md`.

## 3. Saída de qualidade: o que o portão confere

Comando:
```
python3 scripts/portao.py --obra O --revisao Rxx --planilhas PASTA [--crivo crivo.json] [--pagina index.html --imagens PASTA] --recontagem ARQ [--regressao]
```
Fonte: `scripts/portao.py`, linhas 8–19. Ele roda o `checklists/entrega-levantamento-checklist.md` sobre as planilhas `Levantamento - *.xlsx` e `EAP - *.xlsx`.

| Etapa | Script | Reprova | Só avisa |
|---|---|---|---|
| 1. Texto | `sanidade-texto.py` | T3 faixa ou alternativa ("A ou B") · T5 termo interno · T6 afirmação que o arquivo desmente ("sem preço" em planilha precificada) · T7 "None", "nan", "0mm", "Ø0" · T8 `#REF!` e outros erros de fórmula · T9 medida em aberto ("Ø a definir") | T1 sem medida · T2 sem material · T4 mesma peça com dois nomes · T10 quadro sem invólucro (vira erro com `--cadastro-cliente`) |
| 2. Preço | `lista-precos-coerentes.py`, em cada planilha | A mesma descrição com dois preços · B unidade diferente · C barra × metro incoerente | D, E, F. Os avisos G (preço cai quando a bitola sobe) e H (ligação mais cara que o registro) vão para o selo como "para justificar" |
| 3. Crivo | `analise-critica-crivo.py` | cartão sem escopo, falha, leitura, efeito ou tipo com prova; cartão retirado sem a marca do operador | — |
| 4. Página | `pagina-validacao-conferir.py` | decisão sem recorte de pelo menos 1.600 px, sem código da prancha ou sem o antes × depois | — |
| 5. Recontagem | arquivo da recontagem às cegas | falta do arquivo ("FALTOU… é obrigatória") | — |
| 6. Regressão | `regressao.sh` (opcional, com `--regressao`) | regressão quebrada | — |

Se passar, o portão grava `data/projects/<obra>/portao/<rev>.json` com `aprovado: true`, o estado de cada etapa e o sha256 de cada arquivo. Se não passar, imprime "REPROVADO · nenhum selo gravado" e sai com código 1.

**Fora do portão, mas parte da saída de qualidade:**
- **Conferência de olho** (checklist §1–§3 e §6):
  - item acima de R$ 10 mil com função e diâmetro provados;
  - peças de montagem contadas pela regra;
  - os 30 itens de maior valor conferidos;
  - confiança A só com SINAPI pelo código ou cotação;
  - quantidade estimada dita na linha que o cliente lê (R59.8);
  - cópia na lixeira antes de sobrescrever.
- **Travas da integração:** Σ de entrada igual à de saída e Excel igual ao Python (`levantar.md` F3). Também a guarda de índices (`tasks/guardar-indices-levantamento.md`).
- **EAP:** `conferir-cadastro.py --estrito` com 0 K2, K3 e K4, foto de cada aba contra o Obra U R04 e o painel "EAP confere" (Gates da `montar-eap.md`).
- **Confiabilidade:** cada linha diz o método e a fonte, e a meta é menos de 5 % dos metros estimados (`wf-levantamento.yaml`, `confiabilidade`).

## 4. Onde o portão é mais fraco do que parece

Conferido no código e nos selos gravados.

1. **A recontagem só é conferida pelo tamanho.** O `portao.py` aprova se o arquivo existe e tem mais de 200 bytes, sem ler o conteúdo. Os 4 selos gravados passaram nessa etapa com um `comparacao.md` da conferência de cadastro, não com uma amostra do `recontagem-amostra.py`. São eles: `obra-a/EAP-R02`, `obra-u/EAP-R04-proposta` e `obra-d/EAP-R04` e `EAP-R05`.
2. **Crivo e página ficam PULADA sem argumento, e PULADA não reprova.** Os 4 selos foram aprovados com crivo e página pulados. O selo registra isso, mas aprova.
3. **PDF só entra no hash.** O PDF passado em `--pdf` ganha sha256 no selo, mas nada confere o conteúdo dele. Proposta e laudo ficam fora do portão (pergunta 2).
4. **Nada barra a cópia sem selo.** O hook que impediria isso, `hook-portao-entrega.py`, está pronto mas não foi registrado (`CHANGELOG.md` §1.40.0). Hoje o portão depende de disciplina.

## 5. Gabarito para a aula

O teste do portão que já existe é o caso 6e da `scripts/regressao.sh`: aprova o Obra P2 R01 e reprova o R00. Ele depende dos arquivos do Obra P2, que estão fora do git.

**Minha sugestão:** um gabarito com defeitos plantados na planilha da obra pequena.
- **Defeitos:** "A ou B" (T3), "0mm" (T7), `#REF!` (T8), a mesma descrição com dois preços (A) e a falta do arquivo de recontagem.
- **Resultado esperado:** o portão reprova com esses defeitos e aprova a versão corrigida.

A regressão já faz isso em pequena escala:
- seção 5b: planilha com `#REF!`;
- seção 4: 6 erros esperados no crivo;
- `data/modelo/exemplos/`: cartões de exemplo.

Respondi só com leitura; nada foi alterado.

