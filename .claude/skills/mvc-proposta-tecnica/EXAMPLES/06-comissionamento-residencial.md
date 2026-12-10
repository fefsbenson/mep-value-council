# Exemplo 06 — Residencial Exemplo · Comissionamento das Instalações Elétricas (PADRÃO VISUAL v2)

**Código:** PRP-202612-014 · R00 e R01 · **Cliente:** Ana Souza (Gerente de Obra) — Construtora Exemplo ·
**Páginas:** 8 (a R00 tinha 9) · **Gerador:** `TEMPLATES/proposta_v2_referencia.py` (é a própria R01)

> Caso fictício que acompanha o gerador de referência. Valores e quantidades ilustrativos.

## Contexto

Pedido de orçamento só de comissionamento, só de elétrica, de um residencial com 3 torres. O cliente mandou o projeto
executivo; a proposta foi montada a partir da leitura dele: 26 apartamentos, 3 lojas, 31 medidores, entrada em baixa
tensão, gerador de 115 kVA com QTA, cerca de 58 quadros e 620 circuitos.

## Perguntas feitas antes de escrever (as três mudaram a proposta)

1. Para quem vai (nome e cargo).
2. Quem executa os ensaios → o operador pediu **as duas opções com o preço de cada uma**.
3. Como mobilizar → **por torre**, mais uma etapa para entrada, medição, gerador e áreas comuns; ida extra por falta
   de prontidão é orçada à parte.

## Estrutura (8 páginas)

1. Capa · 2. O empreendimento em números · 3. Escopo e plano (6 fases) + abrangência · 4. Matriz de testes e critérios
de aceitação (9 sistemas × ensaio × critério × norma) · 5. Etapas em campo e prazos · 6. Duas modalidades e
investimento · 7. Entregáveis, base normativa e responsabilidades da obra · 8. Condições comerciais e aceite (com
caixa para marcar a opção).

## Régua de preço (a do exemplo; a real é do operador)

| Parcela | Opção A — instaladora executa, a contratada acompanha e valida | Opção B — a contratada executa |
|---|---:|---:|
| 1º dia de cada ida | R$ 3.800 | R$ 5.200 |
| Dia adicional na mesma ida | R$ 2.400 | R$ 3.300 |
| Planejamento (plano + fichas) | R$ 3.000 | R$ 3.000 |
| Relatório final | R$ 2.800 | R$ 4.600 (com laudos) |

Dias por etapa nas duas opções: 3 (entrada, medição, gerador/QTA e áreas comuns) · 3 (Torre A e lojas) · 2 (Torre B) ·
1 (Torre C) = 9. Totais: A R$ 33.000,00 · B R$ 44.900,00. Duas etapas na mesma ida: o 1º dia da segunda vira dia
adicional (−R$ 1.400 na A, −R$ 1.900 na B). Sinal de 20 % no aceite; saldo por etapa entregue, 15 DDL.

## O que o operador corrigiu da R00 para a R01

- **Tirou a página de "pontos prioritários"** (achados da leitura do projeto: gerador abaixo da carga transferida,
  quadros sem DPS, torre sem unifilar…). Achado de projeto não entra em proposta comercial, nem em tom neutro, salvo
  pedido do operador; fica na ficha interna e serve para dimensionar o plano.
- **Achou curtos os dias da Opção A** (menos que os da B). Acompanhar não é mais rápido que executar: o ritmo é de quem
  executa, os testes integrados levam o mesmo tempo e a inspeção pré-funcional passa por todos os quadros. A R01
  igualou os dias e deixou a diferença de preço em equipe, instrumentos, termografia e laudos.
- **Pediu design mais premium** mantendo o padrão anterior → nasceu o Padrão Visual v2.

## Decisões de design que valeram

- Dimensionamento à vista: cada card de etapa mostra quantos quadros e circuitos tem, e um card explica como os dias
  foram calculados. O cliente vê de onde sai o prazo.
- Caixa de valor total já com sinal e saldo; condições comerciais em duas colunas; aceite com checkbox por opção.
- Prazo do relatório parcial proporcional à etapa (7 dias úteis nas de 3 dias, 5 nas menores) e, na opção em que a
  instaladora executa, contado do recebimento dos registros dela.

## Conferência (o comando que aprovou o PDF)

```bash
python .claude/skills/mvc-proposta-tecnica/TEMPLATES/validar_proposta.py "PRP-202612-014 - Residencial Exemplo - R01.pdf" \
    --num PRP-202612-014 --rev R01 --valores "R$ 33.000,00:3;R$ 44.900,00:3;R$ 6.600,00:2;R$ 8.980,00:2" \
    --proibidos "30.000" --presentes "Ana Souza;9 dias em campo"
```

## E-mail de envio

"Bom dia, Ana," · o que segue anexo · como a proposta foi montada · as duas opções com o valor · a redução com duas
etapas na mesma ida · **abertura à negociação e interesse em fechar** (ajuste de escopo, etapas e condições) ·
validade · disponibilidade para apresentar. Sem telefone inventado na assinatura.
