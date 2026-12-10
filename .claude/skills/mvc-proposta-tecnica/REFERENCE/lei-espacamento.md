# Lei do Espaçamento (obrigatória)

A regra de ouro descoberta empiricamente. Vale para TODOS os geradores de PDF
do pacote (proposta, levantamento, relatório). Violar isto = títulos colados ou sobrepostos.

## Princípio

**`y` é SEMPRE o TOPO do bloco. Tudo desce ABAIXO de `y`. Nunca desenhar acima.**

## O erro clássico (NÃO fazer)

```python
def sec_hdr(c, y, title):
    bg(c, ML, y-1*mm, 3, 7*mm, SKY)      # barra sobe ACIMA de y (até y+6mm)
    t(c, ML+5*mm, y+3*mm, title, ...)     # texto ACIMA de y
    return y - 9*mm
```

Com `y -= GAP` antes, o topo do título cai exatamente no fundo do conteúdo
anterior → colado. O bug é silencioso.

## A forma correta

```python
def sec_hdr(c, y, title, sub=None):
    """y = TOPO do bloco. Barra desce de y até y-7mm."""
    bg(c, ML, y-7*mm, 3, 7*mm, SKY)
    t(c, ML+5*mm, y-5.5*mm, title.upper(), "Helvetica-Bold", 12, NAVY_DK)
    if sub: t(c, ML+5*mm, y-9.5*mm, sub, "Helvetica", 7.5, G400)
    return y - (11*mm if sub else 9*mm)
```

## Sequência obrigatória

```python
GAP = 6*mm   # valor único, nunca varia

# [conteúdo anterior desenhado]
y -= altura_do_conteudo_anterior   # só o conteúdo, SEM GAP
y -= GAP                           # espaço ACIMA do título  (= GAP)
y = sec_hdr(c, y, "Título")        # título ocupa 9mm descendo
y -= GAP                           # espaço ABAIXO do título  (= GAP)
# [próximo conteúdo começa aqui]
```

## Resultado garantido

- Espaço acima de cada título = GAP
- Espaço abaixo de cada título = GAP
- Espaço entre blocos = GAP
- Visual respirado, profissional, nada colado

## Controle de quebra de página

```python
SAFE_Y = 22*mm   # limite acima do rodapé
if y - altura_do_bloco < SAFE_Y:
    footer(c, pg); c.showPage(); pg += 1
    bg(c, 0, 0, W, H, OFF); page_hdr(c, subtitle)
    y = H - 38*mm
```

Medir a altura TOTAL do bloco (título + corpo + margens) e checar ANTES de
desenhar a primeira primitiva — nunca desenhar o título e depois descobrir que o
corpo não cabe (anti-órfão).
