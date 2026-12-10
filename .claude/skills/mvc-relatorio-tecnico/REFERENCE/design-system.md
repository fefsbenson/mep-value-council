# Design system — layout do relatório técnico

O layout (grade, tamanhos, componentes, ordem da capa) é o mesmo para qualquer empresa. A identidade
(cores, fontes, logo, nome, contato, responsável técnico) vem da marca do pacote, lida por
`scripts/marca.py` a partir de `marca/marca.yaml` (ou `MVC_MARCA`). Nada de cor, fonte ou nome de empresa
fica escrito no gerador.

## Cores por papel

`helpers.py` mantém os nomes históricos das constantes; cada uma aponta para um papel da marca.

| Constante | Papel na marca (`cores.`) | Onde aparece |
|---|---|---|
| `NAVY` | `primaria` (obrigatória) | barra de seção, título L2 e régua, cabeçalho de tabela, card da capa, rodapé da capa, círculos da timeline |
| `NAVY_DK` | `primaria_escura` | fundo da capa, banda do cabeçalho e do rodapé internos, texto dos badges |
| `SKY` | `acento` (obrigatória) | réguas, badges da capa, subtítulo da capa, faixa à esquerda de cards, quadradinho L3, bullets, ícone `i` |
| `OFF` | `fundo` | fundo das páginas internas |
| `CARD` | `cartao` | fundo de calc-block e cards claros |
| `PANEL` | `painel` | painel "Sobre este Estudo" da capa |
| `LIGHT` | `texto_claro` | texto claro sobre a capa e o rodapé da capa |
| `TEAL` | `segundo_tom` (fixa) | segundo tom para distinguir colunas (`data-colcolors`) |
| `OK_COL` `NOK_COL` `WARN_COL` `EV_COL` | `ok` `nok` `atencao` `evidencia` (fixas) | estados: positivo, crítico, atenção, evidência |
| `G200` `G400` `G600` | neutros fixos | bordas leves, rótulos e texto secundário, texto corrido |

Só `primaria` e `acento` são obrigatórias; `marca.py` deriva os demais tons delas. As cores de estado
são iguais em qualquer marca, para verde, vermelho e âmbar não mudarem de significado.

### Tons finos (opcionais)

Cinco tons de detalhe saem derivados; quem quiser fixá-los põe a chave em `cores:` do `marca.yaml`.

| Chave | Derivação padrão | Uso |
|---|---|---|
| `gradiente_fim` | primária, mesmo matiz, mais clara | fim do degradê da barra de seção (L1) |
| `titulo_n3` | primária, mesmo matiz, levemente mais clara | texto do título L3 |
| `pergunta_fim` | primária 16% mais escura | fim do degradê da `key-question` |
| `texto_faixa` | `texto_claro` com 10% da primária | faixa de valor do `re-card` |
| `fundo_avancar` | acento 87% clareado | fundo do bloco "Para avançar" do `re-card` |

## Fontes

`fontes.texto`, `fontes.texto_negrito` e `fontes.titulo` no `marca.yaml` (arquivos `.ttf`). Vazio = Helvetica.
Em `helpers.py`: `F_REG` (corpo), `F_BOLD` (rótulos, negrito, cabeçalhos de tabela) e `F_TIT` (título da
capa e barra de seção L1). A família é registrada para `<b>` funcionar dentro dos parágrafos.
Com Helvetica, só renderizam glifos WinAnsi: `sanitize_glyphs` troca `√ → − ─ ≤ ≥ • ∞ …` antes de desenhar.

## Geometria da página

```python
W, H = A4                    # 210 × 297 mm
ML = MR = 22*mm              # margens laterais
CW = W - ML - MR             # largura útil ~166 mm
GAP = 5*mm                   # espaço entre blocos
FH = 13*mm                   # altura do rodapé
HDR_H = 20*mm                # altura do cabeçalho interno
TOP_Y = H - 38*mm            # início do conteúdo nas páginas internas
BOTTOM_LIMIT = FH + 12*mm    # abaixo disso, quebra de página
```

## Tamanhos de texto

| Elemento | Fonte | Tamanho | Cor |
|---|---|---|---|
| Título da capa | `F_TIT` | 26 pt, 13 mm entre linhas | branco |
| Subtítulo da capa | `F_REG` | 11 pt, quebra pela largura útil | acento |
| Nome do empreendimento | `F_BOLD` | 13 pt | branco |
| Seção L1 | `F_TIT` | 10 pt, barra de 10 mm com degradê | branco |
| Seção L2 | `F_BOLD` | 9 pt + régua de 1,2 pt | primária |
| Seção L3 | `F_BOLD` | 8 pt + quadradinho 3 mm do acento | `titulo_n3` |
| Seção L4 | `F_BOLD` | 7,5 pt + ponto G400 | primária |
| Corpo | `F_REG` | 9 pt (`lead`: 9,5 pt), entrelinha 1,35 | G600 |
| Box semântico | `F_REG` | 8,5 pt | G600 |
| Tabela (cabeçalho / célula) | `F_BOLD` / `F_REG` (1ª coluna em `F_BOLD`) | 7,5 pt | branco sobre primária / G600 (1ª coluna na primária) |
| Cabeçalho e rodapé internos | `F_REG` | 7,5 pt / 7 pt | G400 |

## Lei do espaçamento (obrigatória)

`y` é sempre o topo do bloco. Tudo desce abaixo de `y`; nunca desenhar acima nem usar `y + offset`.

```
y = render_bloco(c, y, ...)    # devolve o novo topo, já descontado o GAP
```

## Controle de quebra — `chk()`

```python
def chk(c, y, need, ps):
    if y - need < BOTTOM_LIMIT:
        footer(c, ps, ps.pg, ps.total)
        c.showPage(); ps.pg += 1
        bg(c, 0, 0, W, H, OFF); page_header(c, ps)
        return TOP_Y
    return y
```

Anti-órfão: medir a altura total do bloco (título + corpo) e chamar `chk()` com esse total antes da
primeira primitiva. Ver `anti-padroes.md`.

## Cabeçalho interno (todas as páginas, menos a capa)

Banda `NAVY_DK` de `HDR_H`; logo da marca (versão para fundo escuro) à esquerda com 34 mm de largura e
proporção do próprio arquivo; logo de parceria opcional (18 mm) a partir de `ML + 40 mm`, centrado na altura do primeiro; título
corrido à direita (7,5 pt G400); régua do acento de 1 pt sob a banda.

## Rodapé (todas as páginas internas)

Banda `NAVY_DK` de `FH`, uma linha 7 pt G400 em quatro posições fixas:
`{empresa}` · `{contato.email ou contato.site}` · `{código}` · `Página N/Total`.
Numeração em duas passagens: a primeira conta as páginas, a segunda imprime o total.

## Capa (página 1) — fundo `NAVY_DK` de ponta a ponta

De cima para baixo:
1. Logo da marca (40 mm) no topo à esquerda; logo de parceria opcional ao lado.
2. Régua curta do acento (45 mm).
3. Tagline (`descricao` da marca), 8 pt G400; omitida se vazia.
4. Badges retangulares no acento, texto 7 pt `NAVY_DK`.
5. Título em até duas linhas, branco 26 pt.
6. Subtítulo no acento, 11 pt, com quebra automática.
7. Card EMPREENDIMENTO: fundo primária, borda G400, faixa do acento de 1,6 mm à esquerda, padding
   simétrico (altura calculada do conteúdo): rótulo, nome e linhas de detalhe em `texto_claro`.
8. Linha de metadados em colunas iguais (rótulo G400 7 pt, valor branco 9 pt): código, emissão, revisão,
   elaborado por.
9. Painel "Sobre este Estudo" (`PANEL`, faixa do acento, título branco 11 pt, texto `texto_claro` 9 pt).
   O rótulo muda por `cover.sobre_titulo`.
10. Rodapé da capa com banda própria: primária + régua do acento; empresa em branco, demais em `texto_claro`.

Imagem de fundo opcional (`cover.bg_image`): degradê da primária escura por cima, mais leve no topo.

## Ícones (nunca emoji)

| Ícone | Desenho |
|---|---|
| `i` (info) | círculo do acento + "i" branco |
| `!` (atenção / erro) | círculo `WARN_COL` ou `NOK_COL` + "!" branco |
| `+` (positivo) | círculo `OK_COL` + "+" branco |
| `E` (evidência) | círculo `EV_COL` + "E" branco |

## Logo

`logo.sobre_escuro` da marca (versão clara, para a capa e as bandas escuras). `prepare_logo` torna
transparentes os pixels quase pretos (limiar 30) e mede a proporção; o desenho usa `mask='auto'`.
Sem logo, a capa e o cabeçalho saem só com o texto.

## Paginação

Não forçar quebra antes de cada seção. O gerador honra no máximo um `page-break` (depois do índice) e o
resto flui com os controles anti-órfão: tabela mantém as duas últimas linhas juntas; título reserva
espaço de si e do início do bloco seguinte (keep-with-next). O bloco de responsabilidade técnica pode
fechar sozinho na última página.
