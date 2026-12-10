# Auditoria dos agentes e das tasks · tarefa 4.3 do PLANO-SQUAD-10X (30/11/2026)

Método: `grep` do nome de cada arquivo em todos os `.md/.yaml/.json/.py/.sh/.txt` de `data/projects/` (8 obras-alvo e as
demais), mais `command_loader`/REQUEST-RESOLUTION do `agents/council-chief.md`, `config.yaml` e `CHANGELOG.md`. O mtime não serve
como prova: o git restaurou quase tudo em 21/09 e 30/11. Por isso a data do "último uso" é a citada no arquivo-prova.
Abreviação: `P/` = `data/projects/`. "Cmd" = existe comando no `command_loader`.

**Achado central:** as 5 obras recentes (Obra U, Obra P2, Obra A, Obra D, Obra V) rodam o ciclo **levantamento → preço → EAP →
análise crítica → reengenharia por frentes → página de validação → relatório**. O ciclo original da squad (`*start-analysis` →
analyze → value-analysis → norms-audit → save-reengineering) tem **zero** citações em todas as 28 obras. Os especialistas de
disciplina só aparecem fora dessas 5 obras, exceto o hvac.

## Agentes

| Agente | Cmd | Obras em que foi usado (prova) | Último uso | Veredito | Motivo |
|---|---|---|---|---|---|
| council-chief | s | as 5: `P/obra-u/levantamento/BRIEF-F0.md:5`, `P/construtora-i-obra-p/levantamento-obra-p2/r00/BRIEF-COMUM.md:8`, `P/obra-d/levantamento/r00/BRIEF-COMUM.md:7`, `P/obra-v/building.yaml:2`, `P/obra-a/levantamento/BRIEF-COMUM.md:5` | 30/11 | reescrever (4.2) | É o coordenador de fato. O loader ainda liga 5 comandos mortos (abaixo) |
| hvac-specialist | n | Obra U `P/obra-u/levantamento/f0-cli/PROGRESSO.md:7`; Obra P2 `…/levantamento-obra-p2/r00/BRIEF-CLI.md:6`; PM `…/levantamento/r00/cli/PROGRESSO.md:8` | 18/11 | manter | Único especialista que as frentes leem, e é o molde para os outros |
| ev-mobility-specialist | n | Obra N `P/obra-n/reports/orcamentos-ev-escritorio/MISSAO-EV.md:9`; SAVE `P/condominio-sp-save/HANDOFF-SESSAO.md:4` | 14/11 | manter | Serviço próprio (laudo EV), fora do ciclo de levantamento |
| electrical-specialist | n | só Mason `…/MISSAO-ELETRICA.md:22`; 0 nas 5 obras | 14/11 | reescrever | Passa a ser referência da frente elétrica, no molde do hvac. Hoje as frentes leem só a Cat. 27 |
| special-systems-specialist | n | nenhuma (0 em 28 obras) | — | fundir com electrical | Telecom, CFTV e SPDA são levantados pela frente elétrica (`levantar-eletrica-completa`) |
| hydro-specialist | n | só `P/construtora-c-reuso-torre/estimativa-conselho.md:9` | 23/09 | reescrever | Referência das frentes hid (Obra U `BRIEF-HID.md`), no molde do hvac |
| fire-protection-specialist | n | nenhuma | — | reescrever | PCI, sprinkler e gás são frente própria (`P/obra-u/levantamento/r00/BRIEF-PCI.md:1`, PM `r00/pci-glp/`) e não têm referência |
| value-engineer | n | `P/construtora-c-reuso-torre/estimativa-conselho.md:9` (23/09); `P/obra-s/reengineerings/triagem-consolidada.md:6` (27/06); TAG `HANDOFF-SESSAO.md:5` (18/06) | 23/09 | reescrever | Vira o agente das frentes de reengenharia (task nova `reengenhar`, Cat. 22) |
| norms-auditor | n | nenhuma | — | arquivar | A norma é conferida na frente e no `data/norms-reference`. A task `norms-audit` também está morta |

## Tasks

| Task | Cmd | Obras em que foi usada (prova) | Último uso | Veredito | Motivo |
|---|---|---|---|---|---|
| levantar-cabos | s | Obra U `P/obra-u/levantamento/r00/BRIEF-COMUM.md:38` (59 arq.); Obra P2 `…/r00/BRIEF-ELE.md:6`; PM `r00/BRIEF-COMUM.md:31`; Obra V `r01/BRIEF-R01.md:37` | 18/11 | manter | É a mais citada. Fica como método da disciplina elétrica |
| levantar-eletrica-completa | s | Obra U `r00/integracao/BRIEF-INTEGRADOR.md:41`; Obra P2 `r00/BRIEF-ELE.md:6`; Obra M `levantamento/CHECKPOINT.md:245` | 18/11 | fundir → `levantar` | As Fases 0–4 (F0, frentes, conferente, integração) são o fluxo comum de todas as disciplinas |
| levantar-hidraulica | s | Obra U `r00/BRIEF-HID.md:7`, `r00/pis/PROGRESSO.md:8` | 18/11 | manter | Método da disciplina. Falta PCI (ver "o que falta") |
| levantar-hvac | s | Obra P2 `r00/BRIEF-CLI.md:5`; PM `r00/cli/PROGRESSO.md:8` | 17/11 | manter | Método da disciplina; v0.1 já rodada em 2 obras |
| precificar-levantamento | s | Obra U `r00/BRIEF-PRECIFICADA.md:3`; Obra P2 `r00/BRIEF-PRECOS.md:5`; Obra A `levantamento-r1/precos/BRIEF-PRECOS.md:6`; PM `r00/BRIEF-FASE2.md:63` | 19/11 | manter | Em uso nas 5 |
| precificar-quadro | s | Obra U `r00/precos/quadros/PROGRESSO.md:3`; PM `r00/quadros/PROGRESSO.md:3`; Obra V `r01/quadros/PROGRESSO.md:3`; Mason `MISSAO-ELETRICA.md:27` | 18/11 | manter | Também é usada avulsa (Mason) |
| montar-eap | s | Obra U `reports/eap-r00/PROGRESSO.md:4`; Obra P2 `reports/eap-r00/PROGRESSO.md:3` | 19/11 | manter | Em uso |
| guardar-indices-levantamento | s | Obra U `r00/integracao/ficha_obrau.py:11`; PM `r00/BRIEF-FASE2.md:63` | 18/11 | manter | É portão do integrador |
| relatar-analise-levantamento | s | PM `reports/analise-unica/BRIEF-085.md:11`; Obra V `r01/CHECKPOINT-R01.md:159`; Obra A `CHECKPOINT.md:261`; Obra P2 `revisao-operador-r00/PARA-SESSAO-OBRA U-1.37.md:21` | 30/11 | manter | Tem o crivo desde 30/11. A do Obra U foi montada sem ela, por script de obra (AUTODIAGNÓSTICO §2.4) |
| revisar-levantamento | s | Obra A `findings/revisao-2026-11/CHECKPOINT-REVISAO.md:4`; Obra P2 `DECISOES-PENDENTES.md:11` (previsto) | 11/2026 | manter | Padrão-ouro Obra A |
| validate-reengineerings | s | por nome, só TAG `state.json:146` (06/2026). A etapa rodou em Obra U `reeng/CHECKPOINT-REENG.md:106`, Obra P2 `reeng-obrap2/CHECKPOINT-REENG.md:53` e Obra V `reeng/CHECKPOINT.md:47` | 19/11 | fundir → `validar-reengenharias` | Página com db e leitura do db formam um ciclo só |
| apply-validation | s | PM `state.json:101`, `reeng/CHECKPOINT-REENG.md:21`; Obra V `reeng/CHECKPOINT.md:78` | 11/2026 | fundir → `validar-reengenharias` | Idem; o formato "colar resumo" é anterior ao db |
| generate-report | s | Obra U `reports/relatorio-reeng-r01/build.py:7` (TNK-098, 21/11); Obra M e TAG `HANDOFF-SESSAO` (06/2026) | 21/11 | manter (enxugar) | Em uso; cortar o Step 7.5 (log SINKRA) e os tokens |
| projetar-provisoria | s | Obra U `state.json:410` | 30/11 | manter | Padrão de entrega |
| projetar-eletrica | s | `P/obra-k-14andar/state.json:11` (09/11); 2703 `eletrico/LEIA-ME-ferramenta.md:1` | 09/11 | manter | Padrão de entrega |
| projetar-quadro | s | só Mason `MISSAO-ELETRICA.md:27` | 14/11 | manter | Sob demanda |
| cotar-climatizacao | s | 2703 `SESSAO-2026-10-23.md:36` | 23/10 | manter | Padrão de entrega aprovado |
| esclarecer-aditivo | s | 2703 `SESSAO-2026-10-23.md:36` | 23/10 | manter | Padrão de entrega aprovado |
| gerar-laudo-eletromobilidade | s | sem citação; implementação de referência `P/obra-n/reports/laudo-f1/` (CHANGELOG 1.1.0) | 26/09 | manter | Sob demanda |
| gerar-proposta | n | 2703 usa o script, não a task (`reports/_base.py:2`) | 10/2026 | fundir → `gerar-proposta` | Fora do config. A task diz que a squad é a geradora oficial |
| gerar-proposta-pacote | n | `P/construtora-v-4projetos/state.json:140` | 09/2026 | fundir → `gerar-proposta` | Contradiz a outra: manda usar a skill `mvc-proposta-tecnica` para obra única |
| resume-project | s | Obra M `HANDOFF-SESSAO.md:99`, TAG `HANDOFF-SESSAO.md:103` (06/2026); 0 nas 5 | 06/2026 | reescrever | Retomada passa a ser `ESTADO.md` (`estado.py`) + `retomar.py` (Onda 2) |
| briefing-project | s | nenhuma | — | arquivar | Substituída pela F0 + `building.yaml` |
| select-disciplines | n | nenhuma | — | arquivar | Idem; fora do `dependencies` do chief |
| analyze-discipline | s | nenhuma | — | arquivar | Substituída pela reengenharia por frentes |
| value-analysis | s | nenhuma | — | arquivar | Idem |
| save-reengineering | s | nenhuma; `reengineerings/` vazio em Obra U, Obra P2, PM e Obra V | — | arquivar | A saída real é `reeng/agentes/R*.md` + `_calc.py/json` |
| norms-audit | s | nenhuma | — | arquivar | Ninguém roda auditoria normativa separada |
| update-squad | n | nenhuma | — | arquivar | Meta; o squad-creator cobre |
| delete-squad | n | nenhuma | — | arquivar | Meta; nunca usada |

## Fusões propostas

1. **`levantar`**: nasce de `levantar-eletrica-completa` (F0 → frentes → conferente → integrador YAML + verificador + Excel →
   decisões R+1), com o que hoje se copia de obra para obra no BRIEF-COMUM e no BRIEF-INTEGRADOR. `levantar-cabos`,
   `levantar-hidraulica` e `levantar-hvac` ficam como métodos de disciplina, chamados por ela. Os comandos `*levantar-eletrica`,
   `*levantar-cabos`, `*levantar-hidraulica` e `*levantar-hvac` viram `*levantar <disciplina>`.
2. **`validar-reengenharias`** = `validate-reengineerings` + `apply-validation` (publicar a página com db → ler o db → aplicar → liberar o relatório).
3. **`gerar-proposta`** = `gerar-proposta` + `gerar-proposta-pacote` (variante pacote). Ligar o comando e registrar no config.
   **Decisão do operador:** a squad ou a skill `mvc-proposta-tecnica` é a geradora oficial?
4. **Agentes:** special-systems vai para electrical. Electrical, hydro e fire-protection são reescritos como referência de frente,
   no molde do `hvac-specialist`. Value-engineer passa a ser o agente da reengenharia.

## Para `archive/` (mover, não apagar)

Tasks `analyze-discipline`, `value-analysis`, `save-reengineering`, `norms-audit`, `briefing-project`, `select-disciplines`,
`update-squad` e `delete-squad`; agentes `norms-auditor` e `special-systems-specialist` (depois da fusão). Os comandos `*start-analysis`,
`*analyze`, `*value-analysis`, `*norms-audit` e `*save-reengineering` saem do loader; o `workflows/wf-value-engineering.yaml` não é
citado por obra nenhuma. Antes de mover, conferir quem ainda referencia `templates/reengineering-item-tmpl.md`,
`project-briefing-tmpl.md` e `checklists/briefing-checklist.md`. O `config.yaml` não lista 8 tasks vivas (apply-validation,
validate-reengineerings, levantar-eletrica-completa, precificar-levantamento, montar-eap, guardar-indices, relatar-analise e
gerar-proposta).

## O que falta (fluxos que as obras rodam só por brief de obra)

| Fluxo | Prova | Task proposta |
|---|---|---|
| Reengenharia por frentes: Cat. 22, catálogo, `_calc.py` com asserts, croquis, conferente, LOTE-CORRECOES, consolidação | `P/obra-u/reeng/BRIEF-AGENTES.md:6`, `P/construtora-i-obra-p/reeng-obrap2/BRIEF-AGENTES.md:5`, `P/obra-d/reeng/BRIEF-AGENTES.md:41` ("siga a seção 3 do Obra V") | `reengenhar` |
| Levantamento de PCI, sprinkler e gás (frente própria, sem método) | `P/obra-u/levantamento/r00/BRIEF-PCI.md:1` (e `conferente-pci/`), PM `r00/pci-glp/`, Obra P2 `r00/BRIEF-GAS-URB.md` | `levantar-pci-gas` |
| Aplicar a revisão do operador: anotações do PDF → R01 | `P/obra-u/revisao-operador-2611/extrair_anotacoes.py`, `P/construtora-i-obra-p/revisao-operador-r00/BRIEFING-APLICAR.md` | `aplicar-revisao-operador` (base do placar 4.1) |
| Página de dúvidas e decisões pendentes com o operador | `P/construtora-i-obra-p/levantamento-obra-p2/DECISOES-PENDENTES.md`, `P/obra-u/levantamento/r00/DECISOES-DUVIDAS.yaml`, PM `r00/CHECKPOINT-R00.md:83` | parte de `levantar` (Fase 4) |
| Viário e implantação (motor existe, CHANGELOG:543) | `P/construtora-i-obra-p/viario/` (configs Obra A e Obra F) | `levantar-viario` |
