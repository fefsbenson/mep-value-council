# MEP Value Council

Squad de agentes para o **Claude Code** que faz o trabalho de engenharia de instalações prediais de uma obra:
**levantamento de quantitativos** de todas as disciplinas (elétrica com telecom e SPDA, hidráulica, climatização, PCI e
gás, viário), **preço**, **EAP**, **análise crítica do projeto**, **reengenharia**, projeto elétrico de unidade,
provisória de canteiro, quadros, laudo de recarga de veículo elétrico, cotação de climatização e revisões de projeto.

Um coordenador recebe o pedido e abre **frentes** (especialistas que leem cada um o seu recorte do projeto), um motor em
Python calcula, e um **portão** confere tudo antes da entrega. O operador (o engenheiro) decide. A squad aprende a cada
obra: são mais de 700 regras tiradas de obras reais, consultáveis por fase.

> Versão **1.47.0** (10/12/2026). Uso para avaliação e estudo: veja `LICENSE`. Os exemplos citados nas lições
> ("Obra A", "Construtora C" etc.) são anonimizados. Nenhum dado de cliente acompanha o pacote.

## Pré-requisitos

- **Claude Code**: no app Claude Desktop (aba Code) ou no terminal, com um plano Pro, Max, Team ou Enterprise.
- **Python 3.10 ou mais novo**.
- **Git**, para clonar.
- O resto o instalador põe sozinho: Poppler (imagem das pranchas), Tesseract com português (OCR), CADCraft (desenho
  do projeto elétrico), ODA File Converter e LibreDWG (leitura de DWG). Fica de fora só o Microsoft Excel, que é pago
  (ver seção 4).

## Instalação

```bash
git clone https://github.com/fefsbenson/mep-value-council.git
cd mep-value-council
python ferramentas/instalar.py
```

O instalador funciona no Windows, no Mac e no Linux. Ele cria o `.venv` da squad, instala o `requirements.txt`, instala
as ferramentas do sistema (winget no Windows, Homebrew no Mac, apt no Linux), baixa o CADCraft do GitHub oficial com o
SHA-256 conferido e o ODA File Converter do site do fabricante. No fim mostra uma tabela com cada peça: `OK`, `FALTA`
(com o que fazer) ou `MANUAL`. Para só conferir, sem instalar: `python ferramentas/instalar.py --conferir`.

Depois, os dois testes (terminam com código 0):

```bash
.venv/bin/python exemplo/smoke_test.py && .venv/bin/python exemplo/teste_portao.py   # Windows: .venv\Scripts\python
```

No Claude Desktop: aba **Code** → **Open folder…** → a pasta `mep-value-council`. Pode também pedir ao Claude, numa
pasta vazia: *"clone https://github.com/fefsbenson/mep-value-council.git aqui, entre na pasta e rode
python ferramentas/instalar.py"*.

## Primeiro uso

1. Digite `/mvc-configurar-marca` e entregue o design system da empresa (as cores, ou o manual da marca, ou o site) e
   o logo. A skill grava `marca/marca.yaml` e mostra uma página de amostra para aprovar. Relatório, proposta,
   planilha e diagrama saem no mesmo padrão de documento, com a sua marca. Se pular este passo, a squad pede a marca
   na primeira vez que for gerar um PDF.
2. Digite `/mvc-council-chief` e envie. O coordenador se apresenta e mostra a tabela de comandos.
3. Peça em português, como pediria a um engenheiro. Por exemplo:
   - `*levantar hidraulica` com as pranchas em PDF da obra numa pasta (`data/projects/minha-obra/`);
   - `*laudo-eletromobilidade` para um laudo de capacidade de recarga de veículo elétrico num condomínio;
   - `*consultar` para tirar uma dúvida de norma (NBR 5410, ITs 2026 do Corpo de Bombeiros de SP).
4. Para conversar com um especialista sem o coordenador: `/mvc-hydro-specialist`, `/mvc-electrical-specialist`,
   `/mvc-fire-protection-specialist`, `/mvc-hvac-specialist`, `/mvc-ev-mobility-specialist` ou `/mvc-value-engineer`.

Para ver a squad trabalhando sem projeto nenhum: `python exemplo/teste_portao.py` monta duas planilhas de uma obra
fictícia, uma com cinco defeitos plantados e outra corrigida, e roda o portão de entrega nas duas. A primeira é
reprovada com o motivo de cada defeito; a segunda é aprovada e ganha o selo.

## Como o pacote está organizado

| Pasta | O que tem |
|---|---|
| `.claude/skills/mvc-council-chief/` | o coordenador (ponto de entrada) |
| `.claude/skills/mvc-relatorio-tecnico/`, `mvc-proposta-tecnica/` | relatório, laudo e proposta em PDF, na marca configurada |
| `.claude/skills/mvc-configurar-marca/` e `marca/` | a marca da empresa (cores, fontes, logo, responsável) |
| `.claude/skills/ler-dwg/` | leitura de DWG: texto, imagem, blocos e comprimentos |
| `ferramentas/` | o instalador e o gerador dos comandos dos especialistas |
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
| Relatório, laudo e proposta em PDF | a marca da empresa (`/mvc-configurar-marca`); as skills vêm no pacote | o gerador para e pede a marca |
| Leitura de DWG | ODA File Converter (o instalador põe; LibreDWG é a reserva) | a leitura segue pelo PDF vetorial |
| Texto de DWG com fonte SHX | as fontes SHX do projetista (`MVC_SHX_FONTES`) | o texto sai com a fonte substituta |
| Desenho do projeto elétrico (folhas EL-01 a EL-08) | CADCraft (o instalador põe) | dimensionamento, memorial e planilha funcionam |
| Guarda de índices de obras anteriores | as fichas em `$MVC_BIBLIOTECA/indices` | não roda |
| Página de validação com respostas gravadas | Artifact do claude.ai | página HTML estática |
| Regressão completa (`scripts/regressao.sh`) | as obras reais | 14 casos rodam, 18 ficam PULADOS por falta de obra |

## O que mudou na 1.47.0

- **Instalador** (`python ferramentas/instalar.py`): Python, Poppler, Tesseract com português, CADCraft, ODA File
  Converter e LibreDWG num comando só, em Windows, Mac ou Linux, com a conferência no fim.
- **Marca de quem usa:** `/mvc-configurar-marca` pede o design system e o logo e grava `marca/marca.yaml`. Relatório,
  proposta, planilhas, análise crítica e diagramas leem a marca dali; nenhum nome de empresa fica fixo no código.
- **Skills que estavam fora, agora no pacote:** `mvc-relatorio-tecnico` (relatório, laudo, parecer), `mvc-proposta-tecnica`
  (proposta v2 com validador) e `ler-dwg` (leitura de DWG). Com a marca da empresa original, o relatório e a proposta
  saem iguais pixel a pixel aos da origem.

## O que mudou na 1.46.0 (1.26.0 → 1.46.0)

- **Fluxo real no lugar do antigo:** o ciclo antigo de análise, `start-analysis` (nunca usado em 28 obras), foi arquivado. O fluxo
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
