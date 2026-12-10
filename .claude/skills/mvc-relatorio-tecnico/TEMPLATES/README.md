# TEMPLATES — geradores

- `helpers.py` — primitivas do layout (tokens, capa, header/footer, índice, boxes, calc-block, tabela,
  scenario-grid, barras, timeline, dashboard, gargalo-card, re-card, fotos, assinaturas, cell_color, ícones).
  Lê a marca do pacote ao ser importado: sobe a partir do próprio arquivo até achar `config.yaml` e carrega
  `scripts/marca.py` (ou usa a variável `MVC_RAIZ` com a raiz do pacote). As constantes de cor mantêm os
  nomes históricos (`NAVY` = primária, `SKY` = acento…); a tabela de papéis está em
  `REFERENCE/design-system.md`.

- `relatorio-html-antiorfao-reforcado.py` — FLUXO A. Lê HTML semântico (BeautifulSoup), faz dispatch por
  classe CSS, aplica o anti-órfão (keep-with-next de título, tabela sem última linha sozinha) e gera o PDF
  em duas passagens. Os dados do documento vêm do `META` padrão sobrescrito por um `meta.yaml`:

  ```bash
  python .claude/skills/mvc-relatorio-tecnico/TEMPLATES/relatorio-html-antiorfao-reforcado.py \
      entrada.html saida.pdf meta.yaml
  ```

- `demo_relatorio.html` — HTML de demonstração que exercita os componentes (gabarito do contrato de
  classes; ver `REFERENCE/componentes.md`). Serve também de teste de regressão do layout.

## Dependências

`reportlab`, `beautifulsoup4`, `Pillow` e `PyYAML` (este já usado por `scripts/marca.py`). Para validar:
`pdfplumber` e o `pdftoppm` (poppler).
