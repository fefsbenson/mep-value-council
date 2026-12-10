# Catálogo de Componentes

Cada componente é disparado por uma classe CSS no HTML (fluxo A). O dispatcher lê
o `class` de cada `<div>`/`<p>`/`<table>` e chama o renderer correspondente.

## Tabela de dispatch (classe CSS → renderer)

| Classe CSS | Componente | Renderer |
|---|---|---|
| `section-header` | Barra navy nível 1 | `render_sec_header()` |
| `section-header-secondary` | Título nível 2 + régua | `render_sub_header()` |
| `section-header-tertiary` | Título nível 3 + quadradinho SKY | `render_tertiary_header()` |
| `section-header-quaternary` | Título nível 4 + bolinha G400 (ex.: 10.1.1) | `render_quaternary_header()` |
| `key-question` | Box destaque (objetivo) | fundo navy gradient, texto branco centralizado |
| `info-box` | Informação | borda SKY + ícone `i` |
| `success-box` | Positivo | borda OK_COL + ícone `+` |
| `error-box` | Crítico | borda NOK_COL + ícone `!` |
| `attention-box` | Atenção | borda WARN_COL + ícone `!` |
| `ev-box` | EV/SAVE | borda EV_COL + ícone `E` |
| `calc-block` | Cálculo técnico | título L3 externo + card de corpo |
| `diagram-block` | Diagrama vetorial | detecção auto (árvore ou caixa H) |
| `scenario-grid` | Cenários comparativos | cards com label + big-number |
| `capacity-bar-container` | Barras proporcionais | segmentos com texto adaptativo |
| `phase-timeline` | Roadmap de fases | círculos numerados + 2 linhas de desc |
| `dashboard` | Cards de métrica (A/B/C) | grid de cards com letra grande |
| `gargalo-card` | Card de adequação/gargalo | header + badge de status |
| `legend` | Legenda | texto pequeno cinza |
| `photo` | Foto única com legenda | `render_photo()` |
| `photo-grid` | Grade de fotos (N colunas) | `render_photo_grid()` |
| `page-break` | Quebra forçada | footer + showPage + page_header |
| `<table>` | Tabela | header navy + linhas alternadas + `cell_color` |

## Detalhes dos principais

### key-question (box do objetivo)
Caixa de fundo navy gradient, largura total, texto branco bold centralizado.
Usada para a pergunta central do estudo. Ex.: *"É viável instalar mais SAVE…?"*

### Boxes semânticos (info/success/error/attention/ev)
Borda colorida à ESQUERDA (4–5pt) + fundo levemente tingido da mesma cor +
ícone geométrico em círculo na coluna esquerda + texto em `Paragraph` à direita.
Largura do texto = `CW - 21mm` (descontando a coluna do ícone).

**Padrão de extração:** quando um calc-block termina em conclusão, extrair essa
conclusão para um box semântico abaixo dele (success/info/ev), em vez de deixá-la
dentro do card de cálculo.

### calc-block
Título FORA do card (como sub-header L3 com quadradinho SKY). Corpo num card
CARD (papel `cartao` da marca) com borda G200 e faixa de acento SKY à esquerda. Linhas que começam
com `»` ou `→` são **conclusões**: bold, sobre faixa levemente destacada.
Procedimento: (1) parse das linhas; (2) medir altura total; (3) `chk()` do total;
(4) desenhar título; (5) desenhar card. NUNCA desenhar título e depois testar o corpo.

### diagram-block (vetorial)
Dois tipos, detectados pelo texto:
- **Árvore de distribuição** (Concessionária → Transformador → Barramento → Caixas):
  gatilhos `BARRAMENTO`, `TRANSFORMADOR`.
- **Caixa H com SAVE** (barramento interno RST → medidores → SAVE): gatilho `Caixa H`.
Fundo escuro (estilo "janela"), caixas coloridas com linhas de conexão. Pontos
novos/SAVE destacados em verde/âmbar. Flag `show_qdsave` controla se o QD-SAVE
(Cenário C) aparece. NUNCA renderizar ASCII-art com `drawString` — desenhar vetorial.

### scenario-grid (cards de cenário)
Header de ~12mm: label de status no topo-esquerda (CONDICIONAL / NÃO RECOMENDADO /
RECOMENDADO P/ ESCALA) na cor correspondente; título do cenário na base-esquerda;
`big_label` (5.5pt G400) no topo-direita; `big_num` (14pt bold NAVY) abaixo dele.
Empilhar label em `y-4mm` e número em `y-10.5mm` (nunca sobrepor). Corpo: lista de
`+` / `×` / `!` com ícones coloridos.

### capacity-bar-container
Barra proporcional segmentada (ex.: Aptos / ADM / Reserva). Threshold adaptativo
para o texto dentro do segmento: `bw>18mm` fonte 5.5pt texto completo; `10–18mm`
fonte 5pt texto que couber; `<10mm` só número (fallback) ou nada.

### phase-timeline
Círculos numerados ligados por linha; abaixo de cada um, título + descrição em até
2 linhas. Dividir a descrição por `<br/>` com `re.split(r'<br\s*/?>', raw)` e
desenhar linha a linha — nunca passar HTML cru para `drawCentredString`.

### gargalo-card / ADQ-card
Header com título + badge de status à direita: `CRÍTICO` (NOK_COL), `ALTO`
(WARN_COL), `ELIMINADO` (OK_COL), ou referência de norma (ex.: `IT-41 §5.4.1`).
Faixa de acento à esquerda na cor do status. Corpo com campos Fato / Implicação /
Solução / Situação atual / O que fazer / Custo estimado.

### cell_color (coloração condicional de tabela)
Prioridade de detecção — **a ordem importa** (ver `anti-padroes.md`):

```python
import re
def cell_color(text):
    tt = text.upper().strip()
    # P1: negativas compostas explícitas
    if re.search(r'\bN[ÃA]O\s+(CONFORME|ATENDE|RECOMENDAD|VI[ÁA]VEL)', tt): return NOK_COL
    if 'TETO ABSOLUTO' in tt or 'GARGALO' in tt: return NOK_COL
    # P2: "Não (..." = ausência de problema = POSITIVO  (ex.: "Não (folga)")
    if re.match(r'^N[ÃA]O\s*[\(,]', tt): return OK_COL
    # P3: warnings
    if any(w in tt for w in ['PARCIAL', 'CONDICIONAL', 'POSSÍVEL']): return WARN_COL
    # P4: positivos explícitos
    if any(w in tt for w in ['CONFORME', 'ATENDE', 'SIM']): return OK_COL
    # Fallback: NÃO isolado → negativo
    if 'NÃO' in tt: return NOK_COL
    return None
```

### Bloco de assinaturas (última página)
Título `RESPONSABILIDADE TÉCNICA` centralizado. Dois cards lado a lado:
`ELABORADO POR` e um segundo signatário (ou um só card), cada um com linha de
assinatura + nome + cargo/registro. Abaixo, 3 linhas centralizadas: nome do relatório,
empreendimento, data por extenso. Ver `tom-e-linguagem.md` → Responsabilidade técnica.

## Componentes/regras adicionados (sessão Eletromobilidade)

### Listas — `<ul>` / `<ol>`
Renderer `render_list(c, y, items, ps, ordered)`. Marcador `1.` (ordenada) ou
`•` (não ordenada) em NAVY bold; itens em `Paragraph` (quebra automática) com
indentação à esquerda. Itens extraídos com `inline()` (preserva negrito).

### metric-cards — faixa de KPIs
HTML: `<div class="metric-cards"><div data-label data-value data-accent="navy|sky"></div>…</div>`.
Renderer `render_metric_cards`. Cada card: faixa de cabeçalho colorida (navy/sky) +
label em caixa-alta + valor grande (18pt). Usar para o resumo numérico do sumário
executivo. Incluir `metric-cards` em `_ATTR_ONLY` (divs sem texto não são puladas).

### inline() — preservar negrito
Sempre usar `inline(el)` (não `_clean`) ao alimentar `render_box` e parágrafos:
`_clean` faz `get_text()` e remove `<strong>/<b>`. `inline()` mantém `<b>/<i>`,
que o `Paragraph` do ReportLab renderiza.

### cell_color — quando aplicar
Aplicar `color_last=True` SOMENTE quando o cabeçalho da última coluna for de status
(situação, status, conformidade, viabilidade, resultado). Em tabelas descritivas,
manter `color_last=False` para não pintar texto comum de verde por conter
"conforme/atende".

## Segurança de glifos e convenções de calc-block (sessão Anexo Técnico)

### sanitize_glyphs() — rede de segurança WinAnsi
O Helvetica padrão do ReportLab só renderiza WinAnsi (cp1252); glifos comuns de
engenharia viram quadrado/`(cid:)`. O dispatcher aplica `hp.sanitize_glyphs()`
automaticamente em `_clean`, `inline`, `calc_lines` e nos atributos de
`metric-cards`/`calc-block`. Mapa: `→`/`←`/`⇒` → `->`/`<-`/`=>`; `−` (minus) → `-`;
`√` → `raiz `; `≤`/`≥`/`≠`/`≈`/`∞` → `<=`/`>=`/`!=`/`~`/`inf`; `•` → `·`;
box-drawing (`─│└┘├…`) → `-`. **`×` e `÷` são WinAnsi e ficam intactos.**
`find_unsafe_glyphs(text)` retorna o que ainda não renderiza (usar na validação).

### Convenções de calc-block (memória de cálculo)
- **Marcador de conclusão: somente `»`** (o `→` não renderiza). Linha de resultado
  começa com `» `.
- **Um calc-block por grupo de rótulo** (`.lbl`). Se a fonte tem vários rótulos
  num mesmo bloco, dividir em vários calc-blocks (cada `.lbl` vira `data-title`).
- **Não alinhar por espaços internos** — o `Paragraph` os colapsa (Helvetica é
  proporcional). Escrever linhas autocontidas "rótulo: conta = resultado". A
  indentação à esquerda (árvores) sobrevive via nbsp.

### metric-cards — comprimento do valor
O valor é desenhado a 18pt; valores longos (ex.: "5,77 kWh/dia·un") estouram o
card de 1/3. Encurtar a unidade no card ("5,77 kWh/un") e manter a precisão cheia
no calc-block/texto.

## Registro fotográfico — `photo` e `photo-grid` (sessão Laudo SPDA)

Renderers de foto para laudos com registro de campo (validados no *Laudo de
Continuidade do SPDA — Instituição C*, 21 páginas, 47 fotos). Ambos em `helpers.py`
(`render_photo`, `render_photo_grid`) e disparados pelo dispatcher do gerador.

### `photo` — foto única com legenda
HTML: `<div class="photo" data-src="foto.jpg" data-caption="legenda" data-maxw="110"></div>`.
Card CARD com faixa de acento SKY à esquerda, imagem centralizada e emoldurada
(borda G200), legenda 7,8pt G600 centralizada abaixo. `data-maxw` (mm) é opcional;
sem ele, paisagem usa ~108mm e retrato ~66mm de largura. Altura da imagem limitada
à página útil. Mede a altura antes de desenhar (`chk` anti-órfão).

### `photo-grid` — grade de N colunas
HTML: `<div class="photo-grid" data-cols="2"><div class="ph" data-src="a.jpg"
data-caption="A"></div><div class="ph" data-src="b.jpg" data-caption="B"></div></div>`.
Cada `.ph` é uma célula (foto + legenda). Fotos de uma mesma linha compartilham a
maior altura (alinhamento). Teto de 78mm por foto na grade. `data-cols` default 2.
Uso típico no laudo: display do instrumento + ponto físico lado a lado.

### Registro fotográfico por item (sub-subseções nível 4)
Para laudos com muitos pontos (ex.: N medições), organizar o registro fotográfico
por item, não em bloco único: uma `section-header-quaternary` por medição
("10.1.1 Medição 01 — valor") seguida das fotos daquele item. Padrão validado no
Laudo SPDA: 1a linha `photo-grid` [projeto | display], 2a linha `photo-grid` [P1 | P2].
O keep-with-next atravessa headers de nível mais profundo (10.1 → 10.1.1 → 1a foto
ficam juntos) — ver `_DEPTH` no loop de build dos geradores.

### Convenções de foto
- **`data-src` é relativo a `_PHOTO_DIR`** (env `RTP_PHOTOS`; default: subpasta
  `fotos/` ao lado do gerador). Setar `RTP_PHOTOS` para a pasta das imagens.
- **Pré-reduzir a ≤900px / JPG q82** antes de embutir (evita estouro de memória —
  R9.5 do lessons-learned MEP) e **aplicar `ImageOps.exif_transpose`** — fotos de
  display de instrumento (miliohmímetro, manômetro) vêm com orientação EXIF a 90°.
- O `ImageReader` é cacheado (`_IMG_CACHE`) — a imagem não é reaberta nas duas
  passadas de numeração.
- `photo` e `photo-grid` estão em `_ATTR_ONLY` (divs sem texto não são puladas) e
  no conjunto `COESO` do keep-with-next (título + primeira foto ficam juntos).

### re-card (card de reengenharia) — 2026-10-06
Card premium atômico para reengenharias/propostas técnicas: cabeçalho NAVY_DK com código ·
disciplina, selo (`aplicavel` verde · `condicional` âmbar "DEPENDE DE CONFIRMAÇÃO" · `analise` ·
`oportunidade`), título com quebra por largura e bloco de estimativa à direita; campos rotulados
(`<p data-label>`); faixa "Pontos de atenção" (`<ul class="att">`) e "Para avançar"
(`<p class="avancar">`) lado a lado quando ambos existem. Altura medida antes de desenhar
(`re_card_height`, usada também no keep-with-next). Marcadores vetoriais (sem glifo •).
```html
<div class="re-card" data-codigo="RE-01" data-disciplina="Instalações Elétricas"
     data-titulo="..." data-badge="aplicavel" data-valor="R$ 00,0 mil" data-faixa="faixa de ...">
  <p data-label="Situação no projeto">…</p><p data-label="Proposta">…</p>
  <p data-label="Embasamento técnico">…</p><p data-label="Quantidade envolvida">…</p>
  <ul class="att"><li>…</li></ul><p class="avancar">…</p>
</div>
```
Origem: relatório de reengenharias de um residencial (Cliente A).
