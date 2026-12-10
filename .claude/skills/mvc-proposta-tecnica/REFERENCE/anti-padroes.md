# Anti-Padrões — Proposta técnica

Bugs de layout já resolvidos em produção. LER ANTES de mexer no layout.

## AP-01 · sec_hdr desenhando acima de y → título colado
**Causa:** barra/texto desenhados em `y+offset`. **Solução:** ver
`lei-espacamento.md` — tudo desce de `y` para baixo.

## AP-02 · Texto sobreposto no box de investimento
**Causa:** textos de pagamento posicionados com offset relativo ao topo do box,
invadindo os cards de valor. **Solução:** `TEXT_Y = CARD_TOP - CARD_H` e desenhar
tudo abaixo dessa linha.
```python
CARD_TOP = y - 9*mm
# cards desenhados de CARD_TOP para baixo, altura CARD_H
TEXT_Y = CARD_TOP - CARD_H
hl(c, ML+4*mm, TEXT_Y, CW-8*mm, ...)
t(c, ..., TEXT_Y-7*mm, "Pagamento...", ...)
```

## AP-03 · Valor total invade o label "VALOR TOTAL"
**Causa:** `ct()` centraliza o número grande sobre o label. **Solução:** label à
esquerda com `t()`, valor à direita com `rt()`.
```python
t(c, ML+6*mm, y-41*mm, "VALOR TOTAL", "Helvetica-Bold", 8, SKY)
rt(c, ML+CW-4*mm, y-46*mm, fmt(valor), "Helvetica-Bold", 22, WHITE)
```

## AP-04 · Número do círculo deslocado para baixo
**Causa:** `drawCentredString(y-5mm)` vs centro do círculo em `y-3.5mm`.
**Solução:** `drawCentredString(ML+4*mm, y-3.5*mm-1.5*mm, num)` (correção baseline).

## AP-05 · Logo cortado no topo
**Causa:** posicionar em `H-12mm` sem descontar a altura. **Solução:**
```python
_img = ImageReader(LOGO); _iw,_ih = _img.getSize()
LW = 52*mm; LH = LW*(_ih/_iw); LY = H-12*mm-LH
c.drawImage(LOGO, ML, LY, width=LW, height=LH, mask='auto')
```

## AP-06 · Blocos atrás do rodapé / fora da página
**Causa:** não checar `SAFE_Y` antes de desenhar bloco de altura variável.
**Solução:** `if y - BH < SAFE_Y: quebra_pagina()` antes de desenhar.

## AP-07 · E-mail profissional começando com "Olá"
**Regra:** sempre "Bom dia," ou "Boa tarde,". "Olá" é informal demais para B2B
de engenharia.

## AP-08 · Ligadura "fi" aparecendo solta (ex.: "fi nanceiro")
**Causa:** Paragraph/encoding com fonte que aplica ligadura. **Solução:** usar
`drawString` direto com encoding latin-1 seguro:
`s.encode('latin-1','replace').decode('latin-1')`.

## AP-09 · Tabela mais larga que a página
**Causa:** soma das larguras de coluna > CW (166mm). **Solução:** somar as
larguras e garantir `sum(cws) == CW` antes de desenhar; assert no código.

## AP-10 · Faixa colorida "vazando" o canto do card arredondado
**Causa:** desenhar a faixa de título ou a barra lateral com `rect` sobre um card de canto arredondado.
**Solução:** desenhar dentro de `with Clip(c, x, y, w, h):` (recorte no mesmo retângulo arredondado do card).

## AP-11 · Rótulo espaçado fora do centro
**Causa:** `drawCentredString` com `charSpace` — a largura calculada ignora o espaçamento.
**Solução:** `lct()`: largura = `stringWidth` + `charSpace × (n − 1)`.

## AP-12 · Losangos da capa brigando com o título
**Causa:** marca-d'água com alpha alto (0,34) cruzando "PROPOSTA TÉCNICA COMERCIAL" e a linha de escopo.
**Solução:** traço 0,9 pt com alpha 0,24, centro deslocado para a direita.

## AP-13 · Seção removida que continua citada em outras páginas
**Caso:** tirar a página de "pontos prioritários" e deixar a menção na capa ("com os pontos prioritários já
identificados") e num card de responsabilidades ("inclusive o diagrama unifilar da Torre C", que era um dos pontos).
**Solução:** ao remover uma seção, buscar no gerador o título, os termos e CADA item dela; depois, busca negativa no PDF.

## AP-14 · Revisão que herda número da revisão anterior
**Caso:** mudar os dias de uma opção e deixar o valor, a variante, o sinal ou "6 dias em campo" antigos em algum card.
**Solução:** valores derivados (dias × diária), travas `assert` para cada número e, no validador, a lista dos números da
revisão anterior como termos proibidos.

## AP-15 · Gerador da revisão gravando por cima da emissão anterior
**Solução:** gerador novo por revisão (`gerar_<NNN>_R01.py`), o anterior intacto, e trava em `main()` que recusa gravar
arquivo terminado na revisão anterior. Conferir o md5 do PDF anterior antes e depois.
