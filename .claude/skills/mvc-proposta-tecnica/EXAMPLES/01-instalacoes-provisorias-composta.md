# Exemplo 01 — Obra A · Instalações provisórias (proposta composta)

**Cliente:** Gerente de Obra — Construtora A · **Páginas:** 4
**Origem:** planilha de EAP das provisórias da Obra A (.xlsx)

> Caso fictício, montado a partir de um padrão real de uso. Valores ilustrativos.

## Contexto

Proposta gerada a partir de uma EAP (Estrutura Analítica de Projeto) em .xlsx. O escopo e os valores foram extraídos
da planilha; só foi perguntado o contato.

## Composição do valor (proposta COMPOSTA)

| Categoria | Valor (ilustrativo) |
|---|---|
| Material Elétrica | R$ X1 |
| Material Hidráulica | R$ X2 |
| Mão de Obra | R$ X3 |
| Laudos + ART | R$ X4 |
| **Total** | **soma das quatro, calculada no gerador** |

## Decisões de design que valeram

- **4 cards de composição** na página de investimento (Material Elétrica / Material Hidráulica / Mão de Obra /
  Laudos+ART), cada um na primária escura com rótulo no topo, valor centralizado e sub-rótulo na base. Abaixo, caixa
  de total com o valor alinhado à direita (AP-03).
- **Pagamento escalonado por categoria:** material num prazo, mão de obra e laudos em outro. Cada um em card de
  condição separado.
- **Escopo de 7 itens** (depois de acrescentar um item pedido na revisão), cada um com círculo numerado na primária.
- **Exclusões explícitas:** quadros elétricos e instalações de um novo canteiro, marcados como objeto de proposta
  dedicada futura.

## O que mudou entre versões

1. A mão de obra subiu com o item acrescentado na revisão.
2. Pagamento: inicialmente um prazo único; corrigido para prazos por categoria.
3. Número dos círculos do escopo: centralizado no centro geométrico (AP-04).
4. Exclusões: removida uma sigla — o operador não quis abreviação no texto ao cliente.

## Lição

Quando vem de planilha EAP, o trabalho é mapear os grupos da EAP em itens de escopo legíveis — não copiar a
estrutura da planilha. O cliente lê "Quadros Elétricos", não "Item 1.1".
