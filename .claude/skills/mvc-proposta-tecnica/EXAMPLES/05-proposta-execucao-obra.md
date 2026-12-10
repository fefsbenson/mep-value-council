# EXEMPLO 05 — Proposta de Execução de Obra (multipáginas, a partir de EAP)

**Obra:** Obra E · Construtora E · duas torres (Torre 1 e Torre 2)
**Propostas:** duas — Fase 1 e Escopo Completo
**Natureza:** SOMENTE MÃO DE OBRA + verba de consumíveis

> Caso fictício, montado a partir de um padrão real de uso. Valores e percentuais ilustrativos.

---

## 1. O que era

A proposta anterior era de **material + mão de obra**, duas torres. O cliente mudou o escopo: passou a querer
**somente mão de obra**, em dois recortes:

1. **Fase 1** — só a Torre 1, só subsolo + térreo + área externa
2. **Escopo completo** — duas torres, todos os pavimentos, valores por torre

Pedido adicional: consumíveis de instalação (fixação e suportação) orçados separadamente.

## 2. Como o preço foi construído

A MO da proposta anterior era **verba única** (uma linha por torre) — não havia como recortar a Fase 1 dela. Foi
necessário **ponderar pesos por pavimento** a partir da evidência dos projetos:

- **Elétrica:** 4 indicadores independentes (nº de quadros, pontos de luz, pontos estimados, densidade documental da
  prancha) → convergiram
- **Hidráulica:** chamadas de água fria e esgoto por prancha + densidade documental → convergiram

Resultado: as curvas das duas disciplinas são **radicalmente diferentes**. Elétrica com subsolo dominante; hidráulica
com o térreo empatando com o subsolo, porque o térreo é o ponto de convergência das prumadas e do coletor predial. Um
peso único para as duas disciplinas teria errado nos dois extremos.

> O método fica documentado em `data/projects/<obra>/analysis/`.

## 3. Estrutura do documento (20–21 páginas)

```
1. Sobre esta Proposta      ← inclui a nota de recorte vs. proposta anterior (B12)
2. Dados da Obra
3. Escopo dos Serviços       ← por disciplina, prosa
4. Composição do Investimento
   4.1 / 4.2  detalhe por fase (ou por torre): disciplina × valor
   4.3        resumo por pavimento (só no escopo completo)
   4.4        Resumo do Investimento — os totais, uma vez só
   +          metric-cards (todas as parcelas do total)  (B7, B8)
5. Base Documental
6. Condições Comerciais      ← sem cláusula de material (B9)
7. Considerações e Exclusões ← quase 200 itens, 3 colunas (B6)
8. Aceite e Assinatura
```

## 4. As 6 correções obrigatórias da C&E

A planilha de C&E chega com ambiguidades que **precisam ser resolvidas antes de gerar**. Nesta obra foram sempre as
mesmas seis (posições deslocam entre planilhas — localizar por conteúdo, não por número de linha):

| # | Problema | Decisão |
|---|---|---|
| 1 | "As Builts / ART's / Databook" numa linha só, INCLUSO | Separar em 3; **Databook EXCLUSO** |
| 2 | "Cópias/Andaimes/Ferramentas/EPI/Rádio HT" sem marcação | Quebrar em 2: Ferramentas+EPI INCLUSO; resto EXCLUSO |
| 3 | Tubulações secas de sistemas — sem marcação | SOMENTE MÃO DE OBRA (está orçado na EAP) |
| 4 | Boias elétricas — sem marcação | SOMENTE MÃO DE OBRA |
| 5 | Carregadores veiculares — **marca dupla** | EXCLUSO (marca única) |
| 6 | Perfilados/braçadeiras INCLUSO em orçamento de MO | Manter, + obs "material vem do bloco de consumíveis" |

**Efeito na contagem:** [1] soma +2 e [2] soma +1 → **+3 itens** no PDF em relação à planilha.

## 5. Erros cometidos (e o que evitá-los custou)

| Erro | Consequência | Regra |
|---|---|---|
| Escrever total numa coluna nova | Planilha "com colunas novas"; operador reprovou | mapear colunas do original ANTES de escrever |
| Alterar largura das colunas | Layout descaracterizado | preservar larguras do arquivo-fonte |
| Merges do rodapé sobreviveram ao `delete_rows` | Descrições engolidas; parte da soma sumiu | `unmerge_cells` do corpo antes de reescrever |
| Observação diluída na descrição | Operador leu como ausente | B6 — coluna própria |
| Card de consumíveis faltando | Parcelas não somavam o total exibido | B8 |
| Confiar em busca de string p/ validar tabela | Dezenas de falsos-negativos | validar tabela por **render** |

## 6. Melhorias levadas para o motor de relatório (/mvc-relatorio-tecnico)

1. **`render_table` não trunca mais célula longa** — mede sem teto, com a fonte real e folga de 5 mm.
2. **`data-widths` no dispatcher** — permite `<table data-widths="0.44,0.33,0.23">`. Sem isso, 3 colunas iguais
   espremem a descrição.
3. **Fonte adaptativa nos `metric-cards`** — encolhe até caber (piso 9 pt), o que viabiliza faixas de 4 KPIs.

## 7. Revisões de valor

A Fase 1 sofreu duas revisões de valor na mesma sessão (o operador editou a planilha entre elas, inclusive um
desconto linear na MO). **Como o gerador lê tudo da planilha (B1), regerar foi trocar o caminho e rodar** — o sinal se
recalculou sozinho.
