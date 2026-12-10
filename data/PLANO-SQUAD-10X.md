# Plano · squad de instalações 10× melhor (JARVIS + coordenador do Obra U, 30/11/2026)

Missão do operador: "entender como ela funciona de ponta a ponta e como pode ser melhor, baseada nas estruturas e na
arquitetura do JARVIS... que ela fique 10 vezes melhor". Fontes: `AUTODIAGNOSTICO-SQUAD.md` (visão de dentro) e o estudo do
JARVIS abaixo (visão da arquitetura).

## Status (30/11/2026, 13h30)

| Onda | Situação | Onde |
|---|---|---|
| 1 · memória que carrega | Feita. O item 1.7 mudou: não há gerador de skill, por causa da regra da versão de trabalho; a deriva entre a skill e o agente é conferida pelo `scripts/referencias.py` | 1.39.0 · eaa527c0 |
| 2 · execução que não para | Feita | 9d030fc5 |
| 3 · portões que barram | 3.1: o portão com selo está feito, e o hook está pronto, mas **não instalado**, porque é decisão do operador. 3.2: dispensada, porque as regras por fase (1.4) e o pacote no brief (1.5) já entregam a lição da fase. 3.3: feita, com 19 casos | 1.40.0 · dab0fc7a |
| 4 · medir e enxugar | 4.1: placar com linha de base por área. 4.2: coordenador no padrão Fable 5.2. 4.3: auditoria e reestruturação | 1.41.0 |

Daqui para a frente, o placar da próxima entrega é que diz se a squad ficou 10× melhor. Ele mede as correções cobradas na
planilha (por 100 itens) e na análise (por 100 cartões), contra esta linha de base:

| Entrega | Planilha (por 100 itens) | Análise (por 100 cartões) |
|---|---|---|
| Obra P2 R00 | 2,8 | 11,6 |
| Obra U R01 | (fora da revisão) | 5,9 |

## Diagnóstico em 6 números

| Achado | Prova |
|---|---|
| A ativação manda ler as lições inteiras, mas a leitura para em 2.000 linhas | 173 regras (Cat. 1–26) entram; **481 regras (Cat. 27–61) nunca entram**. São as de cabos, Obra A, Obra U, Obra P2 |
| O que roda não é o que se edita | o SKILL ativado é cópia do `agents/council-chief.md`; as 8 regras novas de 30/11 não chegaram nele |
| As frentes não recebem as lições da disciplina | o `brief-agente-levantamento.md` (37 linhas) não cita nenhuma regra |
| Nenhum hook confere o trabalho da squad | os hooks da versão de trabalho cuidam de git e migração; portão, régua e texto são lembrança |
| Tempo perdido sem ninguém ver | 7 h de integrador parado (Obra U R00); EAP parada um dia; 3 quedas de limite sem retomada |
| Estado espalhado | CHECKPOINT de 1.326 linhas, DECISÕES, BRIEFs, PROGRESSOs, state.json: nenhum diz o estado em 10 linhas |

O que funciona e não se mexe: o contrato `itens.json` → integrador YAML → verificador → Excel = Python ao centavo; as fontes
únicas com asserts; o conferente por outro caminho; a página com db; o "nunca sobrescrever"; a frase literal do operador
virando regra no mesmo dia.

## Métrica que diz se melhorou

**Correções do operador por entrega, por 100 itens da planilha e por 100 cartões da análise**, contadas pelas anotações dele
(`pdf-anotacoes-extrair.py`) e pelos comentários nas planilhas, e separadas por tipo (contestação da squad, aceita):
- `erro_nosso` — a squad errou o que já sabia ou devia saber: **é o que o placar cobra**;
- `criterio_novo` — o operador ensinou uma régua nova: entra como regra; cobrado só se for violado de novo;
- `decisao_produto` — escolha dele de produto ou escopo ("quiosque fora", "hidrômetro 1""): não é erro;
- `preferencia_texto` — forma de escrever: entra no padrão de texto, não é erro.
Referência sem normalizar: Obra P2 R00 com 63 marcações no PDF e 27 comentários; Obra U R01 com 56 + 5 (339 cartões × 112 no Obra P2).
Secundárias: horas de agente parado, retomadas manuais depois do limite, falhas na regressão.

## As 4 ondas

**Onda 1 · memória que carrega** (resolve: 481 regras fora, cópia skill × agente, brief sem lições, decisões espalhadas)
- 1.1 `scripts/licoes.py`: índice das 747 regras (id, categoria, obra, data, fases, disciplinas, mecanismo, linha), mais a
  consulta: `pacote --fase F3 --disciplina hidraulica` (≤ 40 regras, 1 linha cada, com o id para abrir a inteira) e
  `buscar "hidrômetro"`. **[JARVIS]**
- 1.2 Núcleo: `data/licoes-nucleo.md` com ≤ 30 regras inegociáveis, lido na ativação no lugar do arquivo inteiro. Abre com 3
  linhas de como achar o resto (`licoes.py pacote` / `buscar` / `regra`) e com a ordem de prevalência: **decisão do operador >
  regra de obra > regra geral**. **[squad]**
- 1.3 Mapa `data/licoes-mapa.yaml`: categoria → fases e disciplinas (61 linhas). **[squad]**
- 1.4 Regras por fase em `.claude/rules/mep-*.md` com `paths:` (carregam quando se mexe na pasta da fase), geradas pelo
  `licoes.py`. **[JARVIS]**
- 1.5 Brief das frentes com o bloco "Lições desta frente", preenchido pelo `licoes.py`. **[JARVIS]**
- 1.6 `data/decisoes-operador.jsonl`: frase literal, obra, data e tema; consulta pelo `licoes.py decisoes`. **[squad extrai, JARVIS indexa]**
- 1.7 Uma só definição do coordenador: SKILL gerado do agente por `scripts/sincronizar-skill.sh`, conferido na regressão. **[JARVIS]**

**Onda 2 · execução que não para** (resolve: agente parado, limite de 5 h, ordem trocada, estado espalhado)
- 2.1 `scripts/job.py`: job longo registra início, fim e código; avisa o dono e acusa ociosidade de mais de 10 min. **[JARVIS]**
- 2.2 `scripts/retomar.py`: depois do limite, lista as frentes vivas com o PROGRESSO e gera o re-brief de cada uma. **[squad]**
- 2.3 Ordens numeradas com recibo: `ordens/NNN.md` com "supera a nº X" e recibo obrigatório, conferidas pelo integrador. **[squad]**
- 2.4 `ESTADO.md` de 10 linhas gerado por `scripts/estado.py` (fase, frentes vivas, jobs, pendências do operador, próximo
  passo): a porta de entrada no lugar do CHECKPOINT. **[JARVIS]**

**Onda 3 · portões que barram** (resolve: entrega, texto e régua sem trava) — *depende do sim do operador: hook bloqueia ação*
- 3.1 Hook de entrega: cópia para a pasta da obra só passa com `portao.json` válido (sha256 dos arquivos + os 5 scripts do
  checklist), que barra também cartão retirado sem `decisao` (crivo) e texto T7 ("None", "nan", "0mm", "Ø0"): os dois furos
  do Obra U R02. **[JARVIS]**
- 3.2 Hook de fase: injeta o pacote de lições da fase atual do ESTADO. **[JARVIS]**
- 3.3 `scripts/regressao.sh` única (TAG, viário, Obra P2, Obra U, crivo, página, skill = agente), antes de mudar script compartilhado. **[JARVIS]**

**Onda 4 · medir e enxugar**
- 4.1 `data/placar-qualidade.csv`: correções do operador por entrega e por tipo. **[JARVIS]**
- 4.2 Coordenador no padrão Fable 5.2: núcleo curto, sem CAPS/MANDATORY nem persona; regra com motivo e exceção. **[JARVIS + squad revisa]**
- 4.3 Revisão dos 8 especialistas e das 30 tasks: o que se usa, o que se funde. **[squad]**

## Regras desta obra
- Nada quebra o que funciona (seção acima): toda mudança roda a regressão antes e depois.
- Cada onda fecha com a medida do que mudou e uma linha no CHANGELOG; versão da squad sobe a cada onda.
- Hooks que bloqueiam (Onda 3) e push para o GitHub são decisão do operador.
