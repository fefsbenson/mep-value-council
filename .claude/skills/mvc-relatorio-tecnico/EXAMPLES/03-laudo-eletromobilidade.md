# Estudo de caso — Laudo de Eletromobilidade · Condomínio B

**Tipo:** Laudo Técnico de Eletromobilidade (SAVE) · **Origem:** rebrand de HTML
estilizado (Fluxo A.2) · **Saída:** 13 páginas, R00 · **Código:** ABC-AAAAMM-001.

## Contexto
A fonte era um relatório HTML com CSS e identidade próprios. Pedido: mesmo conteúdo,
identidade da marca configurada. Conteúdo: sumário executivo, metodologia,
caracterização, diagnóstico de capacidade (medições reais), capacidade SAVE por
fator de simultaneidade, modelos A/B de instalação, guia por carregador (IT-41) e
conclusão com responsabilidade técnica.

## Estrutura mapeada (classe-fonte → contrato)
- `h2.sec` → `section-header` (3 níveis hierárquicos com numeração).
- `.note` / `.note.ok` / `.note.warn` → `info-box` / `success-box` / `attention-box`.
- `.cards` (3 KPIs) → `metric-cards`.
- `table.kv` e tabelas → `<table>` (cabeçalho na primária, sem coloração condicional).
- `pre` (árvore ASCII de proteção) → `calc-block` com indentação preservada (nbsp).
- `.sign` → `render_signatures` (assinatura única: só o elaborador).

## Decisões de design
- Só as cores da marca (primária + acento); nenhuma cor da fonte foi herdada.
- Sem logo de parceria → `logo_parceiro_src` vazio.
- Capa: card do empreendimento com padding simétrico, "Sobre este Estudo" em
  painel destacado, rodapé da capa com banda própria.
- Paginação por fluxo natural (sem page-break por seção) + anti-órfão de tabela e
  de título → densidade sem páginas pingadas.

## Anomalias da fonte tratadas
- Listas `<ul>/<ol>` que o dispatcher antigo descartava → renderer de lista.
- `<strong>` perdido no `_clean` → extrator `inline()` preservando negrito.
- `cell_color` pintava "conforme capacidade…" de verde → `color_last=False`.

## Conteúdo que exigiu confirmação do cliente (NUNCA assumir)
Código do documento, datas de emissão/vistoria, escopo da assinatura (1 ou 2
responsáveis) e presença ou não da marca de parceria. Para citações de lei, pedir
a redação oficial — redigir como síntese das determinações quando o verbatim não
estiver disponível, sem inventar número de artigo.

---

## Segundo caso validado — Anexo Técnico (memória de cálculo)

O mesmo motor foi validado no Anexo Técnico do Condomínio B (12 páginas, 7 estudos):
demanda de áreas comuns e unidades, validação cruzada com faturamento, critérios
(FC/FS), reserva e capacidade de SAVE, viabilidade por unidade e por quadro.

Componentes exercitados: calc-blocks com conclusão `»`, metric-cards, listas,
tabelas, boxes (info/sucesso/atenção) e árvore de limites (calc-block indentado).

Lição capturada (virou `sanitize_glyphs` no motor): documentos de cálculo trazem
`√ → − ─` que o Helvetica não renderiza. Converter `√3`→"1,732", setas→"->",
minus→"-" e remover box-drawing — agora automático, mas o autor ainda deve preferir
a forma legível ("1,732" em vez de "raiz 3") ao redigir.
