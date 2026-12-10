# Exemplo 03 — Obra C · Estande e canteiro (duas propostas, mesmo cliente)

**Cliente:** Engenheiro — Incorporadora C · **Obra:** Obra C, bairro e cidade do cliente

> Caso fictício, montado a partir de um padrão real de uso. Valores ilustrativos.

## Proposta A — Estande de vendas

Escopo enxuto (ponto de água + ajuste de quadro elétrico do estande). **Somente mão de obra.** Material por conta da
contratante. Pagamento em DDL após a conclusão.

Decisões:
- Caixa de investimento com nota "* Materiais de instalação são de fornecimento da contratante" (Caso C parcial).
- Escopo de 4 itens curtos (visita, ponto de água, ajuste de quadro, testes).

## Proposta B — Canteiro de obras

7 itens de escopo (ponto de água, enfiação, almoxarifados, lava-botas, desmobilização de contêineres e dois grupos de
novos contêineres). **Mão de obra + material, valores separados.**

Decisões de design que valeram:
- **Cards de composição (3 colunas):** MÃO DE OBRA | MATERIAIS | VALOR TOTAL.
- **Material com faturamento direto** (Caso C): card recebe sub-rótulo "Faturamento direto *" e nota explicativa.
  Material NÃO é fornecido pela contratada — faturado direto ao cliente.
- **Observação de reaproveitamento:** para refeitório e vestiário, reaproveitar material e infraestrutura existentes
  no canteiro. Essa observação ficou nas Condições Comerciais (pág. 4), NÃO dentro da caixa de investimento.

## Anti-padrão capturado aqui (AP-02)

Na primeira versão, os textos de prazo de pagamento e de "faturamento direto" ficaram SOBREPOSTOS aos cards de valor.
Correção: altura fixa dos cards (`CARD_H`) e textos posicionados em `TEXT_Y = CARD_TOP - CARD_H`, abaixo deles.

## Lição

Mesmo cliente, duas propostas no mesmo dia: vale criar uma e derivar a outra mudando só escopo e valores. Mas atenção
à composição — estande é só MO, canteiro é MO + material com faturamento direto. Não copiar cegamente.
