# Contrato de Output de Relatório — MEP Value Council

**Status:** VINCULANTE (harness). Todo output de relatório/laudo em PDF deste squad DEVE seguir este contrato.
**Owner:** council-chief · **Origem:** Categoria 13 do lessons-learned (Obra H R01, 2026-07-02)
**Aplica-se a:** task `generate-report`, qualquer laudo/relatório técnico entregável ao cliente.

---

## Regra-mãe (NON-NEGOTIABLE)

**O PDF do relatório/laudo é SEMPRE gerado pela skill `relatorio-tecnico-pdf` (pipeline ReportLab, design
Tecnnika oficial). NUNCA via chromium, puppeteer, weasyprint ou qualquer HTML→PDF improvisado.**

O entregável final é o **PDF da skill**. Um HTML só existe como **fonte-contrato** (input da skill), nunca
como entregável. Chromium serve, no máximo, para pré-visualizar o HTML durante a redação — jamais para
produzir o arquivo que vai ao cliente.

> Por quê: chromium a partir de HTML reconstruído NÃO replica o padrão de design Tecnnika (capa, tipografia,
> callouts, calc-blocks, assinatura). O operador corrigiu isso na marra em 2026-07-02. Não repetir.

---

## Onde a skill vive

- Skill instalada: `~/.claude/skills/relatorio-tecnico-pdf/`
- Documentação: `~/.claude/skills/relatorio-tecnico-pdf/SKILL.md` + `REFERENCE/` (componentes, anti-padrões)
- Motor (persistido, com melhorias deste squad): `TEMPLATES/helpers.py` + `TEMPLATES/relatorio-html-antiorfao-reforcado.py`
- venv dedicado (PEP 668): `~/.claude/skills/relatorio-tecnico-pdf/.venv` (reportlab, beautifulsoup4, pdfplumber, pillow)
- Assets Tecnnika: `~/.claude/skills/relatorio-tecnico-pdf/ASSETS/`

Se a skill não estiver instalada, instalar a partir do pacote do operador antes de gerar (NÃO improvisar).

---

## Procedimento de execução (passo a passo)

### 1. Produzir o HTML-contrato (fonte, não entregável)
Escrever o conteúdo do relatório usando as **classes semânticas da skill** (NÃO CSS livre):
`section-header`, `section-header-secondary/-tertiary`, `metric-cards`, `calc-block`, `info/success/attention/ev-box`,
`phase-timeline`, `protection-flow`, `table`, `index`, `page-break`, `key-question`, `scenario-grid`, `dashboard`,
`gargalo-card`, `capacity-bar`. Ver contrato completo em `REFERENCE/componentes.md`.
Salvar em `data/projects/{slug}/reports/{nome}-contrato.html`.

> **⚠️ TAGS BEM FECHADAS (bug crítico do parser).** O motor lê os elementos com
> `body.find_all(recursive=False)` do BeautifulSoup `html.parser`. Uma tag mal
> fechada — ex.: abrir `<div class="info-box">` e fechar com `</div>`, mas fechar
> um box com `</p>` (`<div class="info-box">…</p>`) — cria um `</p>` órfão que faz o
> parser aninhar TODO o resto do documento dentro do primeiro elemento. Sintoma:
> o PDF sai com o conteúdo colapsado num único bloco de texto corrido (headers e
> tabelas viram texto), com poucas páginas. **Sempre feche cada `<div class="…">`
> com `</div>`.** Checagem rápida antes de gerar: contar filhos diretos do body —
> `BeautifulSoup(html).body.find_all(recursive=False)` deve retornar dezenas de
> elementos, não ~7. Se vier baixo, há tag mal fechada.

### 2. Adaptar a META do gerador
No topo do gerador (`relatorio-html-antiorfao-reforcado.py`) está o dicionário `META` — ajustar por relatório:
código do documento, badges/título da capa, `emp_lines`, `kv` (emissão, revisão, elaborador), `sobre`,
`signatures`, `sig_footer`, `logo_tk_src`, `logo_rm_src` (`__none__` se sem parceria).

### 3. Gerar o PDF pela skill (comando canônico)
```bash
SKILL=~/.claude/skills/relatorio-tecnico-pdf
cd "$SKILL/TEMPLATES"
RTP_WORK=/tmp/rtp-work "$SKILL/.venv/bin/python" relatorio-html-antiorfao-reforcado.py \
  "data/projects/{slug}/reports/{nome}-contrato.html" \
  "data/projects/{slug}/reports/{nome}.pdf"
```
(Duas passagens automáticas: conta páginas, depois numera N/Total.)

### 4. Validar ANTES de entregar (obrigatório)
Rodar via `$SKILL/.venv/bin/python` + pdfplumber:
- **0 títulos órfãos** (título no rodapé com conteúdo quebrando para a próxima página).
- **0 tokens proibidos**: `<br`, `(cid:`, `trafo`, `787A`, e qualquer valor numérico incoerente do projeto.
- **0 glifos quebrados** (sanitize_glyphs cobre √ → setas → box-drawing).
- Coerência numérica: os números-chave do laudo batem entre capa, corpo e conclusão.

### 5. Conferência visual (pdf-vision)
Carregar o PDF no `pdf-vision` e inspecionar as páginas dos blocos sensíveis (tabelas, fluxogramas,
disclaimers) — confirmar que renderizaram sem sobreposição e sem órfão.

### 6. Entregar
- Salvar o PDF no repo: `data/projects/{slug}/reports/{nome}.pdf`.
- Sincronizar para o Drive do operador (raiz do projeto + `Entrega Cliente/LAUDO/`).
- Se o arquivo canônico do Drive estiver travado (aberto no Windows → Permission denied), gravar cópia-ponte
  `*_ATUALIZADO.pdf`, avisar o operador, e substituir o canônico assim que liberar (remover a ponte depois).
- Atualizar `state.json`, `HANDOFF-SESSAO.md`.

---

## Regras autoimpostas consolidadas (Categoria 13 — ver lessons-learned.md para o texto completo)

- **R13.1** — Laudo/relatório em PDF = skill `relatorio-tecnico-pdf`. NUNCA chromium.
- **R13.2** — Reconhecer ferramentas fornecidas pelo operador (a skill já foi entregue várias vezes).
- **R13.3** — Fluxo A.2: rebrand de HTML estilizado → HTML-contrato com as classes da skill.
- **R13.4** — venv dedicado por causa do PEP 668 (externally-managed).
- **R13.5 / R13.6** — Anti-órfão: renderizar título + conteúdo juntos; auto-auditar órfãos ao fim.
- **R13.7** — Fluxograma vetorial (`protection-flow`), nunca ASCII.
- **R13.8** — Célula de tabela ancorada pelo topo (evita sobreposição em célula multi-linha).
- **R13.9** — Fator de simultaneidade FS = 1,0 é o default normativo (NBR 17019), não escolha opcional.
- **R13.10** — Status "Pendente / A prover / A verificar" renderiza em amarelo (WARN), não neutro.
- **R13.11** — Neutralizar atribuição de responsabilidade quando o cliente pedir, sem perder o lastro jurídico.

## Melhorias já persistidas no motor da skill (não regredir)
`render_table` ancora texto pelo topo · `render_protection_flow` vetorial · anti-órfão acumulativo
(keep-with-next soma até bloco coeso) · `cell_color` pinta PENDENTE/A PROVER/A VERIFICAR/A AVALIAR em amarelo.

---

## Anti-padrões (proibidos)
- Entregar HTML como se fosse o relatório final. ❌
- `chromium-browser --headless --print-to-pdf` para o entregável. ❌
- CSS livre em vez das classes da skill. ❌
- Entregar sem rodar a validação pdfplumber (órfãos/tokens). ❌
- `pip install` global (quebra por PEP 668) em vez do venv da skill. ❌
