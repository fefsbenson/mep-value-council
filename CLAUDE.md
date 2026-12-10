# MEP Value Council — squad de instalações prediais

Squad de agentes para **instalações prediais**: levantamento de quantitativos de todas as disciplinas
(elétrica com telecom e SPDA, hidráulica, climatização, PCI e gás, viário), preço, EAP, análise crítica do projeto,
reengenharia, projeto elétrico de unidade, provisória de canteiro, quadros, laudo de recarga de veículo elétrico,
cotação de climatização, resposta a aditivo e revisões de projeto. Roda no **Claude Code** com **Python 3.10+**, sem
nenhum outro framework. Versão 1.47.0 (`config.yaml`).

## Como ativar

| Superfície | Arquivo | Para quê |
|---|---|---|
| `/mvc-council-chief` | `.claude/skills/mvc-council-chief/SKILL.md` | **Ponto de entrada.** O coordenador recebe o pedido, escolhe o comando e abre as frentes |
| `/mvc-<especialista>` | `.claude/commands/mvc-*.md` | Conversar direto com um especialista (elétrica, hidráulica, PCI e gás, climatização, recarga de VE, reengenharia) |
| subagente `mvc-<especialista>` | `.claude/agents/mvc-*.md` | Frente: o coordenador delega uma disciplina ou um recorte a ele, que trabalha em contexto próprio |
| regras por fase | `.claude/rules/mep-licoes-*.md` | Lições de cada fase, que carregam sozinhas quando se mexe nos arquivos daquela fase |

Os comandos e subagentes dos especialistas saem de `agents/*.md` por `python ferramentas/gerar_comandos.py`. Depois de
ativado, o coordenador aceita **comandos com `*`** escritos no chat (`*help` lista todos). Os principais:

| Comando | Task | O que faz |
|---|---|---|
| `*levantar <disciplina>` | `tasks/levantar.md` | Levantamento de quantitativos: `eletrica`, `hidraulica`, `hvac`, `pci-gas`, `viario` |
| `*precificar-levantamento` · `*precificar-quadro` | `tasks/precificar-*.md` | Preço de todos os itens e de quadro montado pelo unifilar |
| `*montar-eap` | `tasks/montar-eap.md` | EAP de instalações: lista global, rateio, perdas |
| `*relatar-analise-levantamento` | `tasks/relatar-analise-levantamento.md` | Análise crítica ao cliente, com pacote e e-mail de entrega |
| `*reengenhar` → `*validar-reengenharias` → `*generate-report` | `tasks/*.md` | Reengenharia por frentes, decisão do operador e relatório |
| `*revisar-levantamento` · `*aplicar-revisao-operador` | `tasks/*.md` | Revisão do projetista e revisão anotada pelo operador |
| `*projetar-eletrica` · `*projetar-provisoria` · `*projetar-quadro` | `tasks/projetar-*.md` | Projetos com portões |
| `*laudo-eletromobilidade` · `*cotar-climatizacao` · `*esclarecer-aditivo` · `*gerar-proposta` | `tasks/*.md` | Entregas avulsas |

Uma menção como `@hydro-specialist` num arquivo da squad quer dizer "o agente desse nome": aqui, o subagente
`mvc-hydro-specialist` ou o comando `/mvc-hydro-specialist`.

## Organização

- `agents/`: os 7 agentes (bloco YAML com nome, comandos e dependências, e as instruções de trabalho em Markdown).
- `tasks/` (23), `workflows/` (1), `templates/` (8), `checklists/` (2): o passo a passo de cada comando.
- `data/`: normas (incluindo as 43 ITs 2026 do Corpo de Bombeiros de SP), tabelas, catálogos, preços de referência e
  as lições. **Não leia o `data/lessons-learned.md` inteiro** (centenas de regras): leia o `data/licoes-nucleo.md` e
  consulte o resto por `python scripts/licoes.py pacote|buscar|regra|decisoes`.
- `scripts/`: as ferramentas em Python, com o motor único (`scripts/motor/`), o portão de entrega (`scripts/portao.py`)
  e o projeto elétrico (`scripts/eletrica_*.py`).
- `data/projects/<obra>/`: a pasta de cada obra do usuário (fora do git; nenhuma obra acompanha o pacote).
- `exemplo/`: dados fictícios, o teste de fumaça (`python exemplo/smoke_test.py`) e o teste do portão
  (`python exemplo/teste_portao.py`).

## Qualidade (vale para todos os agentes)

- Nenhuma solução viola norma, e cada afirmação técnica cita a norma e o item.
- Número em documento vem de cálculo, nunca digitado à mão. Quantidade antes de preço.
- Nada vai para a pasta da obra sem o selo de `python scripts/portao.py`.
- Os textos citam obras como "Obra A" e "Construtora C": são exemplos anonimizados das lições, não dados reais.

## Marca e instalação

- Instalação de tudo que a squad usa: `python ferramentas/instalar.py` (conferir sem instalar: `--conferir`).
- Antes do primeiro relatório ou proposta em PDF: `python scripts/marca.py conferir`. Sem `MARCA OK`, rodar a skill
  `/mvc-configurar-marca`, que pede o design system e o logo e grava `marca/marca.yaml`. Nenhum gerador tem nome,
  cor ou logo de empresa fixo: tudo vem de `scripts/marca.py`.
- Skills do pacote: `mvc-relatorio-tecnico` (relatório, laudo, parecer), `mvc-proposta-tecnica` (proposta),
  `mvc-configurar-marca` e `ler-dwg` (DWG: `.claude/skills/ler-dwg/ler-dwg inventario ARQ.dwg`, ou `ler-dwg.cmd` no
  Windows).

## Configuração

Variáveis de ambiente, todas opcionais:

| Variável | Uso | Padrão |
|---|---|---|
| `MVC_PYTHON` | Python com as bibliotecas do `requirements.txt` (portão, regressão) | o Python que roda o script |
| `MVC_MARCA` | arquivo da marca (cores, logo, responsável técnico) | `marca/marca.yaml` |
| `CADCRAFT_CLI` | binário `cadcraft-cli` para desenhar as folhas do projeto elétrico | o que o instalador baixou em `ferramentas/bin/cadcraft/`, depois o PATH |
| `ODA_CONVERTER` | ODA File Converter, para ler DWG | o que o instalador pôs (Arquivos de Programas, Aplicativos ou `ferramentas/bin/oda/`) |
| `MVC_BIBLIOTECA` | biblioteca local de manuais, índices de obras e projetos (fora do pacote) | `./biblioteca` |
| `MVC_SHX_FONTES` | pasta de fontes SHX para ler texto de DWG | — |
| `MVC_DWG_TOOLS` | ferramentas de leitura de DWG (`dwg_ler`, `dwg_indice`) | `.claude/skills/ler-dwg/scripts` |
| `LER_DWG_CACHE` | cache das conversões de DWG | `~/.cache/dwg-ler` |
| `MVC_DEBUG_DIR` | imagens de depuração de `levantamento-simbolos.py` | `/tmp` |
