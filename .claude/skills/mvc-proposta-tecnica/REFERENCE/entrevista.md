# Roteiro de Entrevista — Proposta técnica

Conduzir SEMPRE uma pergunta por vez. Só avançar após resposta.

## Sequência base

1. **"Para quem vai a proposta? Nome, cargo e empresa."**
   → cliente_nome, cliente_cargo, cliente_empresa

2. **"Qual a obra e o endereço?"**
   → obra, endereco

3. **"Qual o escopo? Pode listar item por item — peço um por vez."**
   → Para cada item, responder só "Próximo." até o usuário encerrar.
   → itens_escopo[]

4. **"Qual o valor e a forma de pagamento?"**
   → valor, ddl (e composição MO/material se houver)

5. (Opcional) **"Tem prazo de entrega específico?"** — para levantamentos.

## Caso A — Planilha de EAP/orçamento anexada

Não perguntar o escopo item a item. Em vez disso:
1. Ler a planilha com openpyxl (`data_only=True`).
2. Extrair itens, valores e composição (material x mão de obra x laudos).
3. Perguntar apenas: cliente/cargo/empresa, e confirmar valor e DDL.
4. Mapear os grupos da EAP para itens de escopo legíveis.

## Caso B — Mão de obra + material separados

Capturar os dois valores distintos. Na página de investimento, usar cards de
composição (3 ou 4 colunas): MÃO DE OBRA | MATERIAL | (LAUDOS/ART) | TOTAL.

## Caso C — Material com faturamento direto

Quando o material não é fornecido pela empresa (faturamento direto ao cliente):
- Card de material recebe sub-label "Faturamento direto *".
- Nota abaixo dos cards: "* Materiais com faturamento direto ao cliente — não
  fornecidos pela contratada."
- Condição comercial dedicada explicando o faturamento separado.

## Caso D — Levantamento padrão

Escopo de 4 itens já validado:
1. Recebimento e análise dos projetos executivos
2. Levantamento quantitativo — Elétrica
3. Levantamento quantitativo — Hidráulica (ou disciplina combinada)
4. Consolidação e entrega (Excel + PDF + Memorial Descritivo)

Sempre incluir prazo de entrega em data específica, não só DDL.

## Regras invioláveis

- NUNCA inventar dados. Faltou, pergunte.
- O cargo do cliente é o dele; a assinatura da contratada é a do responsável técnico da marca
  (`responsavel` no marca.yaml), não se pergunta.
- Numeração `<PREFIXO>-AAAAMM-NNN` sequencial (prefixo da marca; sequência do operador).
- Valores formatados R$ 0.000,00.
