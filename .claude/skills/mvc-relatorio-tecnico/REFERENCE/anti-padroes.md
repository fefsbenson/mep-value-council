# Anti-padrões (bugs reais já resolvidos)

Cada linha evita um bug específico que ocorreu em produção. A coluna "Evidência"
aponta onde o erro apareceu.

## Tabela de bugs eliminados

| Bug | Causa | Fix | Evidência |
|---|---|---|---|
| Título órfão | Desenhar título e depois `chk()` do corpo → corpo pula de página sozinho | Medir altura total (título+corpo) e `chk()` ANTES de desenhar | calc-blocks "Balanço Geral" |
| `787A` em vez de `590A` | Resquício de `300.000` no cálculo `÷(√3×220)` | Ao mudar a base (300→225 kVA), reverificar TODOS os derivados | v12 p.4 trazia `300.000 ÷ (√3×220) = 590A` (inconsistente); v36 p.5 corrige para `225.000 ÷ (√3×220) = 590A` |
| `<br/` literal no PDF | `clean_text()` devolvia `<br/>` e `drawCentredString` imprimia como texto | `re.split` no `<br>` e desenhar em linhas separadas | phase-timeline v12 p.16 ("verificação<br/", "projeto<br/>1-2 s") — corrigido no v36 p.18 |
| "Não (folga)" pintado de vermelho | `cell_color` via "NÃO" como negativo | Regra P2: `^N[ÃA]O\s*[\(,]` é positivo | tabela de elementos limitantes |
| Texto vazando da barra de capacidade | Barra estreita com texto longo | Threshold adaptativo + fallback para número | barras "Reserva: 148A (25%)" |
| Cenário C aparecendo no diagrama 2.2 | Renderer hardcoded com QD-SAVE | Flag `show_qdsave` condicional | diagrama de distribuição (v12 mostrava QD-SAVE na config atual; v36 separa) |
| Custo na posição errada | Regex `</table>` casou a tabela errada | Buscar a partir do header da seção, não globalmente | seção de custos |

## Aprendizados capturados no diff v12 → v36

O v36 é o padrão-ouro. As mudanças do v12 para o v36 são regras a respeitar:

1. **Adicionar índice navegável** logo após a capa (v12 não tinha; v36 p.2 tem).
2. **`trafo` → `transformador`** em 100% das ocorrências (case-preserving:
   `TRAFO/Trafo/trafo`). O v12 ainda dizia "TRAFO ~225 kVA" na capa e no diagrama;
   o v36 usa "TRANSFORMADOR ~225 kVA".
3. **Sem CABE/NÃO CABE.** v12: "→ NÃO CABE", "cabem 2 SAVE". v36: "inviabiliza a
   solução pela norma", "ADMITE NO MÁXIMO 1 SAVE", "NÃO É VIÁVEL".
4. **Sem linguagem informal/alarmista.** v12 p.23: "bomba-relógio jurídica". v36
   p.23: "impõe riscos legais e patrimoniais significativos… recomenda-se a adoção
   de medidas de regularização com a máxima brevidade".
5. **Adicionar disclaimer de origem dos dados** no início da seção de capacidade
   (v36 p.5 abre a 3.1 explicando que potência do transformador e seções foram
   estimadas visualmente e devem ser confirmadas junto à concessionária).
6. **Conclusões extraídas para boxes semânticos** em vez de ficarem soltas no
   calc-block (v36 move observações do ramal/infra interna para success-box).
7. **Coerência numérica única.** O v36 consolidou os cenários (A=2/caixa H,
   B=5, C=4 sem DLM / 12 com DLM) e propagou esses números em TODAS as tabelas,
   cards e no resumo final. Ao alterar um número-chave, atualizar todas as
   ocorrências (capa, corpo, comparativos, conclusões).
8. **Renumeração consistente de seções** ao remover blocos: manter mapa explícito
   `{'9. ':'8. ', '10. ':'9. ', …}` e aplicar em headers e referências cruzadas.

## Regras de edição segura de HTML

- `view` o arquivo ANTES de cada `str_replace`; usar contexto suficiente para
  match único.
- Substituição global case-preserving:
  ```python
  for a, b in [('TRAFO','TRANSFORMADOR'), ('Trafo','Transformador'), ('trafo','transformador')]:
      content = content.replace(a, b)
  ```
- Remover múltiplos blocos de **baixo para cima** (bottom-to-top) para não
  invalidar índices das remoções seguintes.
- Manter backups versionados do HTML ativo (`-BACKUP-vNN.html`) antes de
  reestruturações grandes.

## Checklist pré-entrega

- [ ] Logos renderizaram com transparência (`mask='auto'`, alpha 30)
- [ ] Índice presente após a capa
- [ ] Nenhum `<br/` literal no texto extraído
- [ ] Nenhuma ocorrência de "trafo"
- [ ] Nenhuma exclamação ou CAPS em frases; sem "CABE/NÃO CABE" nem informalidade
- [ ] Títulos não órfãos (título + corpo na mesma página)
- [ ] `cell_color` correto (verde positivo / vermelho negativo / âmbar atenção)
- [ ] Números coerentes entre capa, corpo, comparativos e conclusões
- [ ] Barras de capacidade com texto visível mesmo em segmentos estreitos
- [ ] Rodapé com numeração correta em todas as páginas
- [ ] Bloco de assinaturas com nomes e registros profissionais corretos (confirmados com o operador)
- [ ] `python scripts/marca.py conferir` sem erro antes de gerar
- [ ] Versão incrementada no nome do arquivo

## Bugs eliminados na sessão Eletromobilidade (Condomínio B)

| Bug | Causa | Fix | Evidência |
|---|---|---|---|
| Listas somem do PDF | dispatcher não tinha handler para `<ul>/<ol>` | `render_list` + branch no dispatch | metodologia/diretrizes do laudo |
| Negrito apagado | `_clean` faz `get_text()` e remove `<strong>` | extrator `inline()` preservando `<b>/<i>` | parágrafos e boxes |
| Coloração condicional falsa | `cell_color` pinta de verde célula descritiva com "conforme/atende" (ex.: "conforme capacidade dos quadros") | `color_last` só quando o cabeçalho da última coluna é de status | tabela comparativa 6.3 |
| Última linha de tabela órfã | `render_table` quebra por linha e sobra 1 sozinha numa página quase vazia | manter as 2 últimas linhas juntas (look-ahead na penúltima) | quadro-resumo da seção 1 |
| Título órfão no rodapé | header reserva espaço só de si, não do conteúdo seguinte | look-ahead `keep-with-next`: `chk(header_h + min(estimate_next, 34mm))` | título 7.4 (v01) |
| Indentação de árvore some no calc-block | `Paragraph` colapsa espaço à esquerda | converter espaços iniciais em ` ` (nbsp) em `calc_lines` | arranjo de proteção 7.3 |
| Página com pouco conteúdo | `page-break` forçado antes de cada seção | fluxo natural; honrar no máximo 1 quebra (após o índice) | 17 → 13 páginas |

## Checklist pré-entrega (itens adicionais)

- [ ] Listas `<ul>/<ol>` renderizadas (não descartadas)
- [ ] Negrito preservado em parágrafos e boxes (via `inline()`, não `_clean()`)
- [ ] Coloração condicional só em tabelas de status
- [ ] Sem última linha de tabela órfã (2 últimas juntas)
- [ ] Sem título no rodapé sem conteúdo (keep-with-next)
- [ ] Sem página de conteúdo quase vazia (fluxo natural, sem page-break por seção)
- [ ] Capa: card com padding simétrico; "Sobre" em painel; rodapé com banda

## Glifos não-WinAnsi (sessão Anexo Técnico)

| Bug | Causa | Fix | Evidência |
|---|---|---|---|
| `(cid:)` / quadrado no PDF | `√ → − ─ ≤ ≥ • …` não existem no Helvetica/WinAnsi | `sanitize_glyphs()` automático no dispatcher; `× ÷` ficam | calc-blocks e ASCII do anexo |
| Marcador `→` não destaca conclusão | `render_calc_block` aceitava `»` ou `→`, mas `→` não renderiza | padronizar **só `»`** | calc-blocks do anexo |
| Bullet `•` vira `(cid:127)` na extração | glifo Unicode desenhado por `drawString` | bullet vetorial (círculo) + `•`→`·` no sanitize | listas (4.2) |

Checklist adicional:
- [ ] `find_unsafe_glyphs()` vazio no texto final (ou `sanitize_glyphs` aplicado)
- [ ] Conclusão de calc-block marcada só com `»` (nunca `→`)

## Tabelas de múltiplas colunas (propostas de execução)

| Bug | Causa | Fix | Evidência |
|---|---|---|---|
| Texto **cortado no fim da célula** em linhas longas | `render_table` desenhava com `p.wrap(cw-6mm, rh)` — o teto `rh` fazia o ReportLab truncar | medir e desenhar com `wrap(..., 999)` (sem teto) | tabela de custos, 1ª linha do bloco DIVERSOS |
| Altura de linha **subestimada** → texto vaza para a linha seguinte | `row_height` media todas as células em `Helvetica`, mas col. 0 e status são desenhadas em `Helvetica-Bold` (mais largo → mais linhas) | medir com a **fonte real** de cada coluna + folga de 5 mm | mesma tabela |
| 3+ colunas ficam espremidas (descrição ilegível) | dispatcher não passava `widths` → divisão igual | atributo `data-widths="0.44,0.33,0.23"` no `<table>` | C&E Descrição/Observação/Situação |
| Valor de `metric-cards` **vaza** a caixa com 4+ KPIs | fonte fixa de 18pt | fonte adaptativa: encolhe até caber (piso 9pt) | faixa com quatro totais por equipe |

### Armadilha de VERIFICAÇÃO (não é bug de render — é de método)

Em tabela de múltiplas colunas o motor desenha **texto solto**, não estrutura de
tabela. Consequência: `pdfplumber.extract_text()` **intercala as colunas linha a
linha**, quebrando as frases no meio; e `extract_tables()` não reconhece a
tabela. Buscar por string dá **falso-negativo**.

Num caso real isso reportou 23 de 27 observações como "ausentes" — todas estavam no
PDF. **Para conteúdo de tabela, a prova é o render da página** (pdf2image + Read).
Busca de string vale para valores isolados (totais, código do documento), não
para texto de célula.

Checklist adicional:
- [ ] Célula longa não truncada (conferir a linha mais longa de cada tabela)
- [ ] Tabela de 3+ colunas com `data-widths` explícito
- [ ] `metric-cards` com 4+ itens: valores não vazam a caixa
- [ ] Conteúdo de tabela validado por **render**, não por busca de string
