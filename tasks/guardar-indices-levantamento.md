# Guardar o Levantamento por Índices de Obras Anteriores

**Task ID:** `guardar-indices-levantamento`
**Version:** 1.0 — 2026-10-24
**Comando:** `*guardar-indices`
**Origem:** operador (24/10/2026): "dá uma vasculhada em todos que a gente fez… criar esses guards… gerar uma série de
índices por tipo de apartamento… quando você for levando para um projeto, você fala, opa, pode ter algum problema aqui".
**Fase:** F3 (conferência) e F5 (antes da entrega) de `workflows/wf-levantamento.yaml`; de novo na F7 para o R$.

## O que é
Uma base de índices tirada de TODAS as obras que a Tecnnika levantou, por grupo de obra (residencial vertical, viário,
casa, retrofit, kit), e um guarda que compara a obra em andamento com as do mesmo grupo e aponta o que sai da faixa.
Não é preço nem regra de projeto: é **sanidade** — item faltando, em dobro, unidade trocada, escopo diferente.

- Dados (fora do git, têm cliente e preço): `$MVC_BIBLIOTECA/indices/`
  - `fichas/<slug>.json` — uma por obra, formato `SCHEMA-FICHA.md` (extração mecânica com fonte em cada linha)
  - `curadoria.yaml` — por obra: unidades e pavimentos corrigidos, o que NÃO serve de referência (`ignorar`) e alertas
    já investigados (`explicado`); `_todas` vale para todas
  - `indices.json` e `PAINEL-INDICES.md` — gerados
- Método: `scripts/indices-levantamento.py` (`calcular`, `painel`, `guardar FICHA`, `itens SLUG INDICE`)

## Índices
- **un.** obra inteira ÷ unidades (inclui áreas comuns e implantação); **tipo.** andar tipo (com hall) ÷ aptos do andar;
  **apto.** uma unidade isolada (blocos de unidade-tipo), ponderada pelos tipos; **torrepav.** ÷ (torres × pavimentos)
  para incêndio, gás e SPDA; **rel.** relações internas (cabo/eletroduto, conexões/m de tubo, alimentador/cabo,
  tubo/hidrante), que não dependem do porte; **un.rs_ / pct.rs_** R$ por unidade e participação (elétrica = elétrica +
  cabos, porque cada obra os põe num lugar).
- Quantidades-chave por NOME do item (início da descrição, sem o contexto entre parênteses), unidade conferida;
  barra/vara/rolo da lista consolidada viram metros; a coluna da prancha das bases já está em metros.
- Tipologia: o painel mostra cada tipo de unidade (A, B, C…) com seus índices — base para comparar unidades parecidas.

## Como rodar numa obra nova
1. Gerar a ficha da obra no formato `SCHEMA-FICHA.md` a partir das planilhas da revisão a conferir (agente extrator com
   o schema, ou à mão para obra pequena). Unidades e pavimentos CONFERIDOS (quadros de apartamento, medidores, quadro de
   áreas) — o Obra A mostrou 160 × 162.
2. `python scripts/indices-levantamento.py guardar $MVC_BIBLIOTECA/indices/fichas/<slug>.json`
3. Para cada CRÍTICO/atenção: `itens <slug> <índice>` mostra as linhas que formaram o número. Classificar:
   **erro** (corrigir o levantamento), **escopo/projeto** (registrar em `curadoria.yaml › explicado` e, se for decisão,
   nas considerações) ou **regra de classificação** (corrigir o script, com o caso no comentário).
4. Só entregar com 0 alertas sem explicação. Ao fechar a obra, a ficha entra na base (`calcular` + `painel`).

## Regras
- Grupo errado compara errado: viário com viário, prédio com prédio; orçamento com mão de obra ou verba não entra no
  R$ de material (curadoria).
- Índice com uma obra só é referência, não faixa. A tolerância cresce quando há poucas obras.
- Nunca "ajustar" o levantamento para caber na faixa: a faixa aponta onde olhar; a prancha decide.

## Antes de justificar um índice fora da faixa (R44.7)
Abrir as linhas que formam o índice (`somar()` do `scripts/indices-levantamento.py`), normalizar por m² do quadro de
áreas e pelo motor físico (pontos, vasos, redes, rota) e só então escrever a justificativa com número. "Pelo porte" sem
número não é justificativa: no Obra D R00, 5 dos 50 eram erro (regra, ficha e uma quantidade).
