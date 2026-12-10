---
name: mvc-proposta-tecnica
description: >
  Gera proposta técnica comercial em PDF (levantamento de materiais, consultoria, laudo, comissionamento,
  fiscalização, serviço vendido por dias de campo) com o layout padrão da squad e a identidade visual da
  empresa que usa o pacote (cores, fontes, logo, responsável técnico, contato). Conduz uma entrevista
  estruturada antes de escrever, monta o escopo a partir das respostas ou de uma planilha de EAP/orçamento
  e entrega o PDF conferido: 4 páginas na proposta simples, 8 na proposta com plano, etapas e duas opções.
  Use quando pedirem para criar, gerar ou montar uma proposta, orçamento ou documento comercial para
  cliente ("manda uma proposta pra", "faz um orçamento de", "proposta técnica", "proposta comercial",
  "gera a proposta"), ou quando vier uma planilha .xlsx de EAP para virar proposta. Relatório técnico e
  laudo vão pela /mvc-relatorio-tecnico.
user-invocable: true
---

# Proposta técnica comercial em PDF

Gera um PDF padronizado a partir de uma entrevista estruturada ou de uma planilha de EAP/orçamento. O layout
(Padrão Visual v2) é fixo; a identidade sai da marca de quem usa o pacote.

Todos os caminhos abaixo são relativos à raiz do pacote (a pasta que tem `config.yaml`).

Arquivos de apoio (ler sob demanda):
- `REFERENCE/design-system.md` — regras de layout, cores por papel, medidas, tipografia e componentes do v2
- `REFERENCE/anti-padroes.md` — bugs de layout já resolvidos (LER ANTES DE EDITAR LAYOUT; AP-10 a AP-15 são do v2)
- `REFERENCE/lei-espacamento.md` — a regra de ouro de espaçamento
- `REFERENCE/entrevista.md` — roteiro da entrevista e casos especiais
- `TEMPLATES/proposta_v2_referencia.py` — **gerador de referência do v2** (copiar e adaptar)
- `TEMPLATES/validar_proposta.py` — conferência do PDF (margem, rodapé, sobreposição, valores, termos, signatário)
- `TEMPLATES/proposta_base.py` e `TEMPLATES/helpers.py` — gerador e primitivas do v1 (estrutura de 4 páginas)
- `EXAMPLES/*.md` — casos de estudo (fictícios) com as decisões de design que valeram

Dependências: `reportlab`, `pdfplumber`, `PyYAML` e `Pillow` (todas no `requirements.txt` do pacote);
`pdftoppm` (poppler) para olhar as páginas em imagem.

---

## Passo 1 — conferir a marca (sempre, antes de gerar)

```bash
python scripts/marca.py conferir
```

- `MARCA OK`: seguir.
- `FALTA: marca não configurada` ou `MARCA COM ERRO`: chamar `/mvc-configurar-marca` (pede o design system e
  o logo e grava `marca/marca.yaml`) e conferir de novo. Não gerar a proposta sem a marca: o gerador para com
  a mesma mensagem.
- Avisos (contraste baixo, responsável sem registro) se mostram ao operador; ele decide se corrige.

A marca fica em `marca/marca.yaml` (ou no caminho da variável `MVC_MARCA`). A proposta usa dela:

| Campo do marca.yaml | Onde aparece |
|---|---|
| `cores.primaria`, `cores.acento` (obrigatórias) e os tons derivados | toda a paleta (ver `REFERENCE/design-system.md`) |
| `fontes` (.ttf; vazio = Helvetica) | texto, negrito e títulos |
| `logo.sobre_escuro` | capa e cabeçalho (sem logo: o nome da empresa em texto) |
| `empresa`, `descricao` | rodapé, "Sobre esta Proposta", linha abaixo do logo na capa |
| `nome_curto` (opcional) | como a empresa é citada no corpo ("a X acompanha os ensaios"); sem ele, `empresa` |
| `responsavel.nome`, `responsavel.cargo` | "Elaborado por" da capa e assinatura da contratada |
| `contato.email` (ou `site`), `contato.cidade` | rodapé; local e data acima das assinaturas |
| `prefixo_proposta` (opcional) | prefixo do código da proposta; sem ele, `PRP` |

## Passo 2 — entrevista estruturada

Roteiro completo em `REFERENCE/entrevista.md`. Resumo: uma pergunta por vez, nesta ordem — (1) cliente, cargo e
empresa, (2) obra e endereço, (3) escopo item por item, (4) valor e forma de pagamento. Se houver planilha anexa
(EAP/orçamento), extrair o escopo dela e perguntar só o que faltar.

**NUNCA inventar** valores, nomes, endereços, CNPJs ou normas. Faltou dado, pergunte.

## Passo 3 — numeração

Código `<PREFIXO>-AAAAMM-NNN` (prefixo da marca). Consultar a sequência de propostas do operador para o próximo
número; não repetir numeração.

## Passo 4 — gerar o PDF

Copiar a referência para a pasta do projeto e trocar metadados, valores e conteúdo (as primitivas não se reescrevem):

```bash
mkdir -p data/projects/<obra>/proposta
cp .claude/skills/mvc-proposta-tecnica/TEMPLATES/proposta_v2_referencia.py data/projects/<obra>/proposta/gerar_<NNN>_R00.py
python data/projects/<obra>/proposta/gerar_<NNN>_R00.py "data/projects/<obra>/proposta/<CÓDIGO> - <Obra> - R00.pdf"
```

O gerador acha a raiz do pacote sozinho (sobe de pasta até o `config.yaml`) e lê a marca; fora do pacote, definir
`MVC_RAIZ`. Ele imprime os totais e a sobra até o limite inferior de cada página (alvo: 6 a 35 mm).

Proposta simples de 4 páginas (levantamento, consultoria): as mesmas primitivas do v2, com capa, escopo,
entregáveis + investimento, condições + aceite. `TEMPLATES/proposta_base.py` mostra essa estrutura no v1.

## Passo 5 — validar

```bash
python .claude/skills/mvc-proposta-tecnica/TEMPLATES/validar_proposta.py "<pdf>" --num <CÓDIGO> --rev R00 \
    --valores "R$ 33.000,00:3;R$ 44.900,00:3" --presentes "<destinatário>" --proibidos "<números da revisão anterior>"
pdftoppm -r 80 -png "<pdf>" data/projects/<obra>/proposta/pagina
```

O validador confere margem, rodapé (empresa e contato da marca, código + revisão, "Página i / N"), sobreposição,
valores, termos proibidos e a assinatura do responsável da marca. Depois, olhar todas as páginas em imagem, com
ampliação nos valores, nas etapas e nas assinaturas.

## Passo 6 — entregar e oferecer o e-mail

Entregar o caminho do PDF. Depois perguntar se o operador quer o e-mail de envio (profissional, "Bom dia,"/"Boa
tarde,", nunca "Olá").

---

## Estrutura das 4 páginas (proposta simples)

| Pág | Conteúdo |
|---|---|
| 1 | **Capa** — fundo escuro da marca, logo, título do serviço, card do destinatário, grid de metadados, "Sobre esta Proposta" |
| 2 | **Escopo** — itens numerados com círculos na cor primária, descrição em Paragraph |
| 3 | **Entregáveis + Investimento** — cards de entrega + caixa de valor + base normativa |
| 4 | **Condições + Assinatura** — cards de condições + 2 blocos de assinatura (contratante e responsável da marca) |

---

## Regras absolutas

1. Logo SEMPRE pré-calculado (altura antes de posicionar) — ver anti-padrões AP-05. Logo alto demais encolhe
   até a altura máxima do lugar; sem logo na marca, sai o nome da empresa.
2. Lei do Espaçamento em todos os títulos — `sec`/`sec_hdr` desenha ABAIXO de `y`.
3. **2 assinaturas: CONTRATANTE + o responsável técnico da marca** (`responsavel.nome` e `responsavel.cargo`).
   Outro signatário só a pedido do operador, e aí o validador recebe `--assinaturas "Nome;Cargo"`.
4. Rodapé: empresa e contato da marca; nada de e-mail ou nome digitado no gerador.
5. Valores formatados `R$ 0.000,00` (ponto milhar, vírgula decimal).
6. Sem emojis (Helvetica não renderiza — viram quadrado). Ícones por geometria.
7. Nenhuma cor, fonte, logo, nome de empresa, responsável ou contato escrito no gerador: tudo vem de `M`
   (`scripts/marca.py`). Cor nova de componente sai de um papel da marca, nunca de um hex digitado.
8. E-mail profissional nunca começa com "Olá".
9. **Nome do arquivo PDF:** SEMPRE `{código} - {Obra} - R{revisão 2 dígitos}.pdf`. Ex.:
   `PRP-202612-014 - Residencial Exemplo - R00.pdf`. Primeira emissão = R00; incrementar a revisão (R01, R02…) a
   cada nova versão da mesma proposta. Nunca nome genérico tipo `Proposta_<slug>.pdf` no entregável final.
10. **Padrão Visual v2 em toda proposta:** cards arredondados com sombra, faixas recortadas (`Clip`), rótulos
    espaçados, seções numeradas, tabela arredondada, capa em degradê, caixa de valor com sinal e saldo. Ver
    `REFERENCE/design-system.md`.
11. **Nenhum número digitado no texto.** Dias, valores, totais, variantes, sinal e saldo saem de listas no topo do
    gerador e têm trava `assert`. Antes de entregar, testar a trava com um erro proposital.
12. **Revisão = gerador novo.** `gerar_<NNN>_R01.py` ao lado do R00, que não é tocado; conferir o md5 do PDF anterior
    antes e depois; os números da revisão anterior entram no validador como termos proibidos.
13. **Achado de projeto não vai na proposta comercial**, salvo pedido expresso do operador. A leitura do projeto
    dimensiona escopo, prazo e preço e fica na ficha interna; o que se descobriu vira conteúdo do serviço contratado.
14. **Validar com `TEMPLATES/validar_proposta.py` e olhar todas as páginas em imagem** (`pdftoppm -r 80`).

---

## Modalidade A2 — Proposta de SERVIÇO TÉCNICO com plano, etapas e opções (8 páginas)

> Implementada em `TEMPLATES/proposta_v2_referencia.py`; caso de estudo em
> `EXAMPLES/06-comissionamento-residencial.md`. Serve a comissionamento, fiscalização, as-built e qualquer serviço
> vendido por dias de campo a partir do projeto do cliente.

- **A2.1 — LER O PROJETO ANTES DE PRECIFICAR.** Texto das pranchas por `pdftotext -layout` (pdfplumber não aguenta
  prancha grande) e um inventário do que será atendido: unidades, medidores, quadros e circuitos por torre, entrada,
  gerador, sistemas. Esse inventário é a página "em números" e a base dos dias.
- **A2.2 — TRÊS PERGUNTAS ANTES DE ESCREVER:** para quem vai (nome e cargo); quem executa (se houver dúvida, oferecer
  as duas modalidades com o preço de cada uma); como mobilizar (por etapa da obra, com ida extra por falta de
  prontidão orçada à parte).
- **A2.3 — DIAS PELO VOLUME, NÃO PELO PAPEL DE QUEM ACOMPANHA.** Acompanhar ensaio não é mais rápido que executar: o
  ritmo é de quem executa e os testes integrados levam o mesmo tempo. Mostrar no card de cada etapa quantos quadros e
  circuitos ela tem e explicar o dimensionamento num card. A diferença entre as opções fica na equipe, nos
  instrumentos e nos laudos.
- **A2.4 — PREÇO POR RÉGUA DE DIÁRIA:** 1º dia de cada ida + dia adicional na mesma ida, por opção, mais planejamento
  e relatório final. Duas etapas na mesma ida: o 1º dia da segunda vira dia adicional. A régua é do operador e se
  confirma com ele a cada proposta; a do exemplo é fictícia.
- **A2.5 — PRAZOS QUE FECHAM COM AS ETAPAS:** plano em dias úteis após o kick-off e o recebimento do projeto vigente;
  agendamento com antecedência e checklist de prontidão; execução em dias úteis consecutivos; relatório parcial
  proporcional ao tamanho da etapa (contado do recebimento dos registros quando é o terceiro que executa); relatório
  final.
- **A2.6 — ACEITE COM A OPÇÃO MARCADA:** um card por opção com checkbox, valor e dias, acima das assinaturas. Forma de
  pagamento: sinal sobre a opção escolhida e saldo por etapa entregue.
- **A2.7 — O QUE UM SUBAGENTE ACRESCENTAR FORA DA ESPECIFICAÇÃO** (um card, uma seção) é dito ao operador na entrega,
  para ele manter ou tirar.

---

## Modalidade B — Proposta de EXECUÇÃO DE OBRA (multipáginas, a partir de EAP)

> Caso de estudo: `EXAMPLES/05-proposta-execucao-obra.md`.

A modalidade de 4 páginas serve a levantamento e consultoria. Proposta de **execução de obra** é outro produto: 20+
páginas, valores derivados de uma planilha de EAP e uma seção de Considerações e Exclusões com centenas de itens.

**Motor:** usar o pipeline da skill `/mvc-relatorio-tecnico` (HTML-contrato → ReportLab, com a mesma marca), NÃO o
gerador de 4 páginas desta skill. O HTML é montado por um script Python que lê a planilha; o PDF sai pelo motor.

### Regras absolutas da modalidade B

- **B1 — A PLANILHA É A FONTE DE VERDADE.** Nunca digitar valor no gerador. Ler sempre da planilha e derivar tudo
  (inclusive o sinal, que deve ser calculado — nunca escrito). O operador edita a planilha entre as rodadas; um valor
  hardcoded vira erro silencioso na próxima revisão.
- **B2 — AUDITAR A PLANILHA ANTES DE GERAR.** Rodar, obrigatoriamente: (a) coerência pai/filho em todos os níveis
  (subtotal = soma dos filhos); (b) itens da C&E **sem marcação** de status; (c) itens com **marca dupla** (duas
  colunas assinaladas). Item sem definição contratual na C&E é exposição jurídica — levantar SEMPRE.
- **B3 — DIVERGÊNCIA DE VALOR É DECISÃO DO OPERADOR.** Quando a planilha divergir de um handoff, de uma versão
  anterior ou de outra fonte, **parar e perguntar** qual prevalece. Não escolher sozinho.
- **B4 — TRAVAS DE CONFERÊNCIA NO GERADOR (`assert`).** O script deve falhar antes de produzir PDF errado. Mínimo:
  total esperado, coerência do bloco de execução e contagem de itens da C&E.
- **B5 — CONTAGEM DE ITENS: SOMAR O EFEITO DAS CORREÇÕES.** Quebrar um item em três soma **+2**, não +1. Recontar
  após aplicar as correções, nunca herdar o número de um documento anterior.
- **B6 — OBSERVAÇÃO DA C&E É COLUNA PRÓPRIA, NUNCA DILUÍDA NA DESCRIÇÃO.** Tabela de C&E = **Descrição · Observação ·
  Situação** (`data-widths="0.44,0.33,0.23"`). As observações definem limite de escopo ("apenas previsão, pontos
  plugados", "somente barrilete inferior", "do quadro em diante, excluso") e são conteúdo contratual.
- **B7 — COMPOSIÇÃO DO INVESTIMENTO: DETALHE E RESUMO SEPARADOS.** Não misturar subtotais no meio da lista de itens.
  Uma tabela por fase/torre (só disciplina e valor), depois um **Resumo do Investimento** com os totais, e só então os
  metric-cards.
- **B8 — OS METRIC-CARDS PRECISAM FECHAR A CONTA.** Se o card do total é exibido, todas as parcelas que o compõem
  precisam ter card.
- **B9 — SÓ-MO NÃO CARREGA CLÁUSULA DE MATERIAL.** Remover reajuste por INCC, LME do cobre, base dólar do PVC,
  faturamento direto de material, prazo de entrega e frete. Manter medições, sinal, retenção, dissídio, ART,
  garantias. Validar por busca no PDF que nenhuma sobreviveu.
- **B10 — ITEM "INCLUSO (MAT E MO)" EM ORÇAMENTO DE MO EXIGE JUSTIFICATIVA** evidente no documento (entregável
  documental, tributo, custo de equipe, ou material vindo da verba de consumíveis).
- **B11 — CUSTO DILUÍDO SE DECLARA.** Bloco com valor R$ 0,00 (mobilização, canteiro, EPI, ferramentas) leva nota
  explícita de que está diluído na mão de obra.
- **B12 — RECORTE DIFERENTE DA PROPOSTA ANTERIOR SE EXPLICITA** no "Sobre esta Proposta" (escopo ou natureza
  distintos de uma proposta anterior da mesma obra).

### Validação da modalidade B

| Verificação | Como |
|---|---|
| Total e parcelas | busca de string no texto extraído |
| Nenhum valor da versão anterior sobrevivente | busca negativa dos valores antigos |
| Cláusulas de material ausentes | busca negativa: INCC, LME, dólar, faturamento direto |
| Contagem por bloco da C&E | conferir no HTML (`(N itens)`) e somar |
| Observações da C&E | **INSPEÇÃO VISUAL** — ver armadilha abaixo |
| Títulos órfãos / glifos | pdfplumber, como no padrão |

> **Armadilha de verificação:** em tabela de múltiplas colunas, o motor desenha texto solto e o `extract_text`
> **intercala as colunas linha a linha**, quebrando as frases. Buscar a observação inteira por string dá
> **falso-negativo**. Para conteúdo de tabela, a prova é o **render da página**.
