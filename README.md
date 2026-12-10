# MEP Value Council

Squad de agentes para o **Claude Code** que faz o trabalho de engenharia de instalações prediais de uma obra:
**levantamento de quantitativos** de todas as disciplinas (elétrica com telecom e SPDA, hidráulica, climatização, PCI e
gás, viário), **preço**, **EAP**, **análise crítica do projeto**, **reengenharia**, projeto elétrico de unidade,
provisória de canteiro, quadros, laudo de recarga de veículo elétrico, cotação de climatização e revisões de projeto.

Um coordenador recebe o pedido e abre **frentes** (especialistas que leem cada um o seu recorte do projeto), um motor em
Python calcula, e um **portão** confere tudo antes da entrega. O operador (o engenheiro) decide. A squad aprende a cada
obra: são mais de 700 regras tiradas de obras reais, consultáveis por fase.

> Versão **1.46.0** (10/12/2026). Uso para avaliação e estudo: veja `LICENSE`. Os exemplos citados nas lições
> ("Obra A", "Construtora C" etc.) são anonimizados. Nenhum dado de cliente acompanha o pacote.

## Pré-requisitos

- **Claude Code**: no app Claude Desktop (aba Code) ou no terminal, com um plano Pro, Max, Team ou Enterprise.
- **Python 3.10 ou mais novo**.
- **Git**, para clonar.
- Opcionais: poppler (`pdftoppm`, para imagem das pranchas), Tesseract (OCR), CADCraft (desenho do projeto elétrico),
  Windows com Excel (EAP, preço e revisões; ver seção 4).

## Instalação

```bash
git clone https://github.com/fefsbenson/mep-value-council.git
cd mep-value-council
python3 -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python exemplo/smoke_test.py && python exemplo/teste_portao.py   # os dois terminam com código 0
```

No Claude Desktop: aba **Code** → **Open folder…** → a pasta `mep-value-council`. Pode também pedir ao Claude, numa
pasta vazia: *"clone https://github.com/fefsbenson/mep-value-council.git aqui e instale as dependências"*.

## Primeiro uso

1. Digite `/mvc-council-chief` e envie. O coordenador se apresenta e mostra a tabela de comandos.
2. Peça em português, como pediria a um engenheiro. Por exemplo:
   - `*levantar hidraulica` com as pranchas em PDF da obra numa pasta (`data/projects/minha-obra/`);
   - `*laudo-eletromobilidade` para um laudo de capacidade de recarga de veículo elétrico num condomínio;
   - `*consultar` para tirar uma dúvida de norma (NBR 5410, ITs 2026 do Corpo de Bombeiros de SP).
3. Para conversar com um especialista sem o coordenador: `/mvc-hydro-specialist`, `/mvc-electrical-specialist`,
   `/mvc-fire-protection-specialist`, `/mvc-hvac-specialist`, `/mvc-ev-mobility-specialist` ou `/mvc-value-engineer`.

Para ver a squad trabalhando sem projeto nenhum: `python exemplo/teste_portao.py` monta duas planilhas de uma obra
fictícia, uma com cinco defeitos plantados e outra corrigida, e roda o portão de entrega nas duas. A primeira é
reprovada com o motivo de cada defeito; a segunda é aprovada e ganha o selo.

## Como o pacote está organizado

| Pasta | O que tem |
|---|---|
| `.claude/skills/mvc-council-chief/` | o coordenador (ponto de entrada) |
| `.claude/commands/` e `.claude/agents/` | os especialistas, como comando de barra e como subagente de frente |
| `.claude/rules/` | as lições de cada fase, que carregam sozinhas |
| `agents/` | os 7 agentes da squad |
| `tasks/`, `workflows/`, `templates/`, `checklists/` | o passo a passo e os portões de cada comando |
| `data/` | normas, tabelas, catálogos, preços de referência (SP, out/2026) e as lições |
| `scripts/` | as ferramentas em Python: motor, portão, levantamentos, projeto elétrico |
| `exemplo/` | dados fictícios e os dois testes |
| `docs/` | o dossiê da squad, o diff desta atualização e a entrevista com o coordenador |

O `CLAUDE.md` traz a tabela completa de comandos e as variáveis de ambiente.

## 4. O que precisa de peça externa

| Para | Precisa de | Sem a peça |
|---|---|---|
| EAP, preço, revisão de projeto, painel de orçamento | Windows com Excel (os scripts chamam o Excel pelo PowerShell) | o levantamento e o portão rodam; a planilha final no modelo do cliente não |
| Relatório, laudo e proposta em PDF na identidade visual | as skills `relatorio-tecnico-pdf` e `proposta-tecnnika`, que não fazem parte do pacote | o conteúdo sai em Markdown; o memorial do projeto elétrico (`scripts/eletrica_entrega.py`) funciona |
| Leitura de DWG | a skill `ler-dwg` e as ferramentas de DWG (`MVC_DWG_TOOLS`, `MVC_SHX_FONTES`) | a leitura segue pelo PDF vetorial |
| Desenho do projeto elétrico (folhas EL-01 a EL-08) | CADCraft (`CADCRAFT_CLI`) | dimensionamento, memorial e planilha funcionam |
| Guarda de índices de obras anteriores | as fichas em `$MVC_BIBLIOTECA/indices` | não roda |
| Página de validação com respostas gravadas | Artifact do claude.ai | página HTML estática |
| Regressão completa (`scripts/regressao.sh`) | as obras reais | 14 casos rodam, 18 ficam PULADOS por falta de obra |

## O que mudou nesta versão (1.26.0 → 1.46.0)

- **Fluxo real no lugar do antigo:** o ciclo `*start-analysis` (nunca usado em 28 obras) foi arquivado. O fluxo
  principal agora é `*levantar <disciplina>` → preço → EAP → análise crítica → portão → entrega, e depois
  `*reengenhar` → `*validar-reengenharias` → `*generate-report`.
- **7 agentes** (eram 9): o especialista elétrico absorveu telecom, CFTV, SDAI e SPDA; o engenheiro de valor virou o
  agente da reengenharia.
- **23 tasks** (eram 27): 7 novas, entre elas `levantar-pci-gas`, `levantar-viario`, `projetar-provisoria`,
  `reengenhar` e `aplicar-revisao-operador`.
- **Motor único** em `scripts/motor/` e **portão com selo** (`scripts/portao.py`): nada vai para a obra sem passar.
- **Lições por fase:** 30 regras no núcleo, o resto consultável por `scripts/licoes.py` e em `.claude/rules/`.
- **Normas:** as 43 ITs 2026 do Corpo de Bombeiros de SP viraram a base da squad (`data/normas-sp-cbpmesp/`).
- **No pacote:** o coordenador virou skill, os especialistas ganharam subagente de frente, todos os caminhos da máquina
  de origem viraram variáveis de ambiente, e entrou o teste do portão (`exemplo/teste_portao.py`).

Detalhe versão a versão no `CHANGELOG.md`; arquivo a arquivo em `docs/DIFF-ATUALIZACAO.md`.
