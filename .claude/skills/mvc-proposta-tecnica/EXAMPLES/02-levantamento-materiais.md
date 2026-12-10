# Exemplo 02 — Obra B · Levantamento de materiais

**Cliente:** Coordenadora de Projetos — Incorporadora B · **Páginas:** 4

> Caso fictício, montado a partir de um padrão real de uso. Valores ilustrativos.

## Contexto

Proposta de levantamento quantitativo (Elétrica + Hidráulica). Caso D do roteiro de entrevista (levantamento
padrão). Valor único, pagamento em DDL após a entrega, entrega em data específica.

## Escopo padrão de levantamento (4 itens)

1. Recebimento e análise dos projetos executivos
2. Levantamento quantitativo — Elétrica
3. Levantamento quantitativo — Hidráulica
4. Consolidação e entrega (Excel + PDF + Memorial Descritivo)

## Decisões de design que valeram

- **Proposta simples** (sem composição): caixa de investimento com itens inclusos em duas colunas + valor total à
  direita, abaixo da linha divisória.
- **Prazo de entrega em data**, não só DDL — levantamento tem deadline real.
- **Assinatura da contratada = o responsável técnico da marca**, com o cargo do marca.yaml.
- Rodapé com o contato da marca.

## O e-mail de envio (padrão de transparência)

O e-mail desta proposta virou referência: explica um desconto dado porque havia semelhança entre as torres da Obra B
e empreendimentos já levantados, permitindo partir de uma base estruturada. Mas deixa CLARO que o levantamento será
feito do zero, prancha por prancha — a base só acelera a organização das categorias.

Lição: quando há reaproveitamento de base, ser transparente sobre o desconto e sobre o fato de o levantamento ainda
ser integral protege a credibilidade.

## Reuso

Esta proposta foi a base da função `gerar()` reutilizável de `TEMPLATES/proposta_base.py`, usada depois para outras
obras do mesmo cliente, mudando só obra, valor e prazo.
