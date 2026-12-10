# Exemplo 01 — Estudo de Demanda e Viabilidade SAVE · Condomínio B

**Fluxo:** A (HTML → PDF) · **Código:** ABC-AAAAMM-002 · **Páginas:** 28 (v36)

## Contexto

Estudo de viabilidade para instalação de novos SAVE (Sistema de Alimentação de
Veículo Elétrico) no Condomínio B, usando a infraestrutura elétrica existente.
Cliente final: síndico/conselho. Parte 2 de 2.

Dados-chave do empreendimento (vão na capa e propagam pelo corpo):
38 unidades, 2 garagens (subsolo + térreo), transformador da concessionária
~225 kVA (590A), trifásico 220/127V, 1 SAVE existente.

## Estrutura entregue

Capa → Índice → 13 seções (ver `tom-e-linguagem.md`) → Limitações → Assinaturas.
Usa praticamente todos os componentes do catálogo: `key-question`, os 5 boxes
semânticos, `calc-block`, diagramas (árvore de distribuição + caixa H com SAVE),
`scenario-grid`, `capacity-bar`, `phase-timeline`, `dashboard` (cards A/B/C nas
conclusões), `gargalo-card` e tabelas com `cell_color`.

## Decisões de design que valeram

- A pergunta central foi para um box `key-question` logo no Objetivo.
- Cada análise de cenário seguiu as 3 camadas (determinística → reserva → validação).
- Números consolidados e propagados: A = 2 por caixa H; B = 5; C = 4 sem DLM / 12
  com DLM. Os mesmos valores aparecem nos cards, no comparativo e no resumo final.
- Conclusões de cálculo extraídas para boxes semânticos abaixo dos calc-blocks.

## O que mudou do v12 para o v36 (referência de revisão)

Esta é a melhor lista de "o que faz um relatório ficar bom":

1. **Índice navegável** adicionado após a capa.
2. **`trafo` → `transformador`** em todo o documento (inclusive capa e diagramas).
3. **Correção numérica:** v12 trazia `300.000 ÷ (√3×220) = 590A` (resquício de um
   transformador de 300 kVA); v36 corrige para `225.000 ÷ (√3×220) = 590A`,
   coerente com os 225 kVA declarados. Lição: ao mudar a base, reverificar todos
   os derivados.
4. **Linguagem profissionalizada:** "NÃO CABE" → "não é viável / inviabiliza";
   "cabem N SAVE" → "admite no máximo N"; "bomba-relógio jurídica" → "riscos
   legais e patrimoniais significativos".
5. **`<br/>` literais** na phase-timeline do v12 ("verificação<br/") eliminados no
   v36 (split por `<br>` e desenho linha a linha).
6. **Disclaimer de origem dos dados** adicionado na abertura da seção 3.
7. **Nova subseção 3.3** (Cenários de Alimentação Avaliados) reposicionando o
   bloco de cenários para depois da interpretação, em vez de ficar no Objetivo.
8. **Consolidação do Cenário C** num único cenário de referência (transformador a
   75%), em vez de cinco linhas, simplificando a leitura.
