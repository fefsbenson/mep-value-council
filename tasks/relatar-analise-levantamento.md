# Relatar a Análise Técnica do Levantamento e Entregar ao Cliente

**Task ID:** `relatar-analise-levantamento`
**Version:** 1.2 — 2026-11-14 (variante consolidação R+1, Obra A TNK-202610-081 R01 — padrão do operador)
**Comando:** `*relatar-analise-levantamento`
**Origem:** Construtora V Obra A (Construtora C), TNK-202610-081 e e-mail de entrega (24/10/2026). Operador: "aqui foi feito um grande
trabalho, né, da criação dessa inteligência para levantamento de projeto… em breve vai ter mais um".
**Fase:** F9–F10 de `workflows/wf-levantamento.yaml` (depois da precificação F7 e da EAP F8).
**Lições:** Categoria 36 (R36.12–R36.14) e Categoria 37 de `data/lessons-learned.md`.

## Para que serve
Fechar o levantamento com UM documento ao cliente que diga: o que falta de projeto, o que adotamos no lugar, o que
ficou fora, onde a lista do projetista entrou e o que cada entrega do projetista destrava. É o documento que transforma
pendência em plano de ação, e o que sustenta as próximas revisões de orçamento.

## Entradas
- Planilhas finais por disciplina (considerações e exclusões numeradas: são o "registro" de cada item).
- `levantamento/<frente>/itens.json` (campo `metodo`: tudo que é `lista (…)` vai à seção QL) e os RELATORIO.md das frentes.
- Documentos que o cliente JÁ RECEBEU (perguntar ao operador quais; no Obra A: TNK-069 Vol. 1 e TNK-070 Vol. 2) e as
  pendências já declaradas neles (P-xx, A-xx, H-xx).
- Recortes das pranchas que provam cada item (figuras/), divergências encontradas na releitura.

## Estrutura (ordem do TNK-081)
1. **Resumo executivo** — de que documentos parte (nome + código + o que é + data de entrega), 3 cartões (documentos
   pendentes · itens em aberto · bloqueiam), tabela disciplina × classe, caixa **Método** ("a Tecnnika fez o próprio
   levantamento, prancha a prancha; a lista do projetista serviu de conferência"), **"o que destrava a maior parte"**.
2. **Situação dos documentos pendentes** — P-xx, impacto (Alto/Médio/Baixo pelo efeito na QUANTIDADE), item que trata,
   situação na data.
3. **Como ler** — cartão, classes e encaminhamento.
4. **Seções por disciplina** com cartões: Constatação · Onde (prancha e revisão) · Por que importa · Origem e situação ·
   Premissa adotada no levantamento · Entrega solicitada · recorte da prancha.
5. **Itens não levantados (NL)** — só o que ficou fora por FALTA DE INFORMAÇÃO (não prática do levantamento).
6. **Quantidades tomadas da lista do projetista (QL)** — cada caso com motivo e registro na planilha.
7. **Premissas (PR)**, **Definições a cargo do cliente**, **Plano de entrega por projetista** (pacotes em ordem do que
   destrava), **Rastreabilidade** (item → planilha → consideração → o que muda quando a informação chegar), normas.

## Classificação dos itens (pelo efeito no LEVANTAMENTO, não na obra)
| Classe | Quando |
|---|---|
| **Bloqueia** | Sem a informação não há quantidade para o trecho (prancha ausente, revisão desatualizada, projeto inexistente). |
| **Imprecisão** | Há quantidade, mas por premissa que pode mudar o número (estimado, divergência planta × detalhe). |
| **Confirmação** | A quantidade não muda ou muda pouco; falta validar especificação, proteção, fornecedor ou escopo. |
Diagrama unifilar ausente = **confirmação** (quadro se levanta por nome e local como conjunto montado — R36.14).

## Crivo: o que vira cartão e o que não vira (desde 30/11/2026, R59.3, R59.4, R61.2)
Obra P2: na R00 o operador mandou tirar 50 cartões que não eram falha de projeto; na R01 a squad tirou mais 51 por
conta própria e ele mandou voltar 19. Os dois erros têm a mesma raiz: não separar **premissa nossa** de **projeto que se
contradiz**.

| Fica (falha do projeto) | Sai |
|---|---|
| documento citado e não enviado (com a remissão e a lista mestra como prova) | o que não é do nosso escopo: cabeamento e central que o projeto não traz; levantamos infraestrutura seca e dispositivos |
| divergência interna: planta × detalhe × esquema, diâmetro não escrito, remissão à folha errada, lista inexistente, base de arquitetura errada — **mesmo resolvida por premissa** (a premissa vai na consideração e o item fica como confirmação) | premissa nossa sem defeito no projeto (ex.: luminária a critério da decoração) |
| especificação incompleta para comprar | definir conexões e composição é escopo do levantamento, não falha do projetista |
| falta no desenho **provada com a imagem da legenda e da planta** | assunto de outra disciplina (arquitetura, concessionária, paisagismo) |
| | cosmético sem efeito em compra, execução ou compatibilização (escala plotada, cota de terreno, nome no carimbo) |
| | erro de leitura nosso: ler a legenda e a planta antes de apontar falta (bandeja desenhada, conjunto poste + cruzeta + projetor, extintor sem texto, traço preto) |

- Cada cartão mantido tem o crivo escrito (escopo, falha, leitura, efeito, tipo) e passa em `scripts/analise-critica-crivo.py`
  (ou na cópia em `fontes/` do relatório), chamado no `carregar()` do `build.py`.
- **Nenhum cartão sai sem a marca do operador.** O refiltro da squad é proposta: vai à página de validação como
  "tirar (recomendado) / manter", com o recorte que justifica.
- Quando o operador pedir "levar à análise crítica" um assunto de validação (ex.: certidão do SAAE × projeto, planta ×
  legenda das piscinas), ele entra como confirmação com a premissa adotada.
- Implementação de referência: `data/projects/construtora-i-obra-p/reports/analise-unica-r00/fontes/crivo.py` (34 itens na R01 final).

## Regras do texto ao cliente
- Citar só documentos que o cliente recebeu, sempre com o nome junto do código (R36.12); nunca IA, ferramentas, fontes
  de preço, obras ou clientes de terceiros, nem "operador".
- Afirmar o método próprio; a relação das quantidades tomadas da lista do projetista é INTERNA (R42.14), não vai ao cliente. Separar fato do desenho de inferência.
- Anotação do operador num PDF não é projeto: conferir a autoria (FreeText com data) antes de citar (R37.7).
- Itens novos entram no FIM da seção (citações das planilhas não mudam); renumerar do maior para o menor (R36.9).

## Geração e travas
- Gerador único `build.py` (dados + travas `assert`) → `contrato.html` → motor da skill `relatorio-tecnico-pdf`
  (`~/.claude/skills/relatorio-tecnico-pdf/.venv/bin/python scripts/quadro-fabricante-pdf.py .`). Nunca chromium.
- Travas no `build.py`: códigos em sequência por prefixo; todo item citado em documentos/premissas/pacotes existe;
  pacotes cobrem todos os itens; rastreabilidade na ordem; figuras existem; contadores (n, bloqueia, imprecisão,
  confirmação) fixados por `assert`; varredura de termos proibidos; código RE/A/H sempre perto do documento de origem.
- Validação do PDF com pdfplumber: 0 termos proibidos, 0 `(cid:`, contadores coerentes no topo, no texto e na tabela;
  olhar as páginas alteradas (capa, resumo, uma seção de cartões, QL, plano).
- Gravar em `3-Levantamento` e na pasta de entrega; se o PDF estiver aberto num leitor, avisar e regravar depois (R55.4).

## Pacote e e-mail de entrega (F10)
- Pasta de entrega com as planilhas finais (nome `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx`, R54.1), a EAP e a análise (link do drive do operador); anexos do e-mail = EAP + análise.
- E-mail (texto pronto para colar, o operador envia): o que está sendo entregue (planilhas por disciplina com revisão,
  EAP com custo por local e a aba de preenchimento da obra, análise técnica com o que contém); levantamento próprio,
  prancha a prancha, com alto grau de confiança e a lista do projetista só como conferência; pedido de leitura da
  análise e das pendências, deixando claro que as entregas pedidas servem para CONFIRMAR premissas, com as 3 que mais
  destravam; "é o começo": apoio no processo com o projeto e atualização do orçamento a cada revisão.
- Valor no e-mail só com o que ele é (material com perdas, sem mão de obra) e oferecendo tirar a frase.
- Logo depois da abertura: "Todos os documentos estão nesta pasta: {link}" — antes, listar a pasta do Drive e comparar
  nome e tamanho com a pasta da obra; conferir que abre para quem tem o link (R55.6).
- Fechamento, antes do "Fico à disposição": além das pendências de projeto, pedir o retorno das reengenharias do
  Relatório de Reengenharias ({código}) — quais serão incorporadas — e "ficamos no aguardo dessas respostas para seguir
  com a atualização do levantamento e do orçamento" (R55.7).
- No Outlook: ler o rascunho real pelo conector (destinatários, saudação, anexos atuais) e colar o corpo com
  `scripts/email-para-outlook.py EMAIL.md` (R55.5); o assunto vai na resposta para o operador colar.

## Implementação de referência
`data/projects/obra-a/reports/analise-tecnica-consolidada/` (`build.py`, `meta.py`, `figuras/`) — TNK-202610-081
R00, 38 p., 25 itens (4 · 7 · 14), 11 documentos, 12 QL, 7 NL.

## Variante — consolidação R+1 depois de revisão de projeto (v1.2, Obra A TNK-202610-081 R01 — PADRÃO)
Quando o pacote de projetos é reemitido (`*revisar-levantamento`, variante Obra A), a análise entregue ganha revisão:
1. Gerador `build_r01.py` importa o `build.py` da Rn (mesmos itens e cartões) e acrescenta a situação de cada item:
   **Atendido · Parcial · Pendente**, com o texto do que a revisão trouxe. Rótulos curtos; a situação não fica na última
   coluna da tabela (o motor pinta "não" de vermelho — R53.8). Contadores por `assert`.
2. Seção «Achados da Revisão»: um cartão RV-xx por achado (constatação · onde · como o levantamento tratou · entrega
   solicitada · recorte da prancha), com a tabela-resumo.
3. Tabela de correspondência «divergência no comparativo → achado» com trava: toda divergência da seção de
   encaminhamento do comparativo tem achado; o que a análise trata por leitura do projeto entra em linha à parte (R55.1).
4. Decisão do operador que resolve por leitura muda o comparativo junto (sai da lista de divergências) — os dois
   documentos dizem o mesmo (R55.2).
Implementação: `data/projects/obra-a/reports/analise-tecnica-r01/` (`build_r01.py`, `meta.py`, figuras rv*) — 66 p.,
89 itens (7 atendidos · 20 parciais · 62 pendentes), 17 achados, correspondência com as 16 divergências do TNK-202611-090.

## Variante — documento único com a análise crítica já enviada (v1.1, Obra V TNK-202610-084)
Quando o cliente já recebeu uma Análise Crítica de Projeto, o documento do levantamento a INCORPORA (Categoria 41):
1. Exportar os itens da análise enviada pelo gerador original (`fontes/exportar_083.py`), sem reescrever constatação nem
   "por que importa"; o que mudou com a emissão nova entra em `situação`, `efeito` e `ajuste` (onde, recomendação, pergunta).
2. Cada pendência do levantamento termina em `funde` (cartão AC), LV novo ou `descartar` com motivo; trava no build.
3. Classe pelo efeito no levantamento + `sem efeito` e `resolvido`; tabelas PR, QL e NL geradas DEPOIS dos cartões finais,
   com trava de vínculo (todo "não levantado" tem linha NL e vice-versa).
4. Remissões a LV por marcador `{{LV:<pendência de origem>}}`; resumo e lista do que bloqueia saem do build com trava.
5. Erro factual da análise enviada se corrige no próprio cartão ("Correção em relação à Análise Crítica de Projeto").
6. Duas revisões independentes do PDF (R41.3) e conferência cruzada das planilhas (R42.10) antes da entrega.
7. Checklist xlsx do mesmo build (`checklist.py`): status, responsável, prazo, resumo por projetista.
Redação: R42.11. Implementação: `data/projects/obra-v/reports/analise-unica/` (`build.py`, `textos.py`, `meta.py`,
`checklist.py`, `fontes/`, `figuras/`, `BRIEF-084.md`, `CORRECAO-084.md`) — 207 p., 105 itens (68 AC + 37 LV), PR 61 · QL 12 · NL 26.
