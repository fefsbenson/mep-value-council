# Design System · Proposta técnica (regra de layout)

O layout é fixo e vale para qualquer empresa; a identidade vem da marca do pacote (`marca/marca.yaml`, lida por
`scripts/marca.py`). Aqui as cores são descritas pelo **papel**, nunca pelo hex de uma empresa: o gerador lê
`M['cor'][papel]` e deriva os tons de apoio da primária e do acento. Qualquer desvio precisa ser justificado.

## Paleta por papel

### Papéis da marca (marca.yaml → `M['cor']`)

| Constante no gerador | Papel no marca.yaml | Uso |
|---|---|---|
| `NAVY` | `primaria` (obrigatória) | círculos numerados, checkbox, número do entregável |
| `NAVY_DK` | `primaria_escura` (derivada: primária 30 % mais escura) | cabeçalho e rodapé, faixas de título dos cards, cabeçalho e total das tabelas, caixas de valor |
| `NAVY_MD` (v1) | `primaria_media` (derivada: 16 % mais escura) | box do destinatário na capa do v1 |
| `SKY` | `acento` (obrigatória) | barras, filetes, rótulos espaçados, marcadores, setas |
| `SKY_LT` (v1) | `acento_claro` (derivada: acento 28 % mais claro) | texto de destaque sobre o escuro |
| `OFF` | `fundo` (derivada: primária 95 % clara) | fundo das páginas internas |

### Tons de apoio do v2 (derivados; cada um pode ser fixado no marca.yaml, em `cores.<chave>`)

| Constante | Chave opcional | Derivação padrão | Uso |
|---|---|---|---|
| `NAVY_MD` (v2) | `primaria_clara` | primária + 7,9 % de branco | card do destinatário na capa (alpha 0,86), losangos dentro de cards escuros, fios sobre o escuro |
| `COVER_DK` | `capa_fim` | primária escura + 13 % de preto | fim do degradê da capa |
| `SKY_BG` | `acento_fundo` | acento + 86 % de branco | card de destaque e bloco do número nos cards |
| `SKY_LN` | `acento_borda` | acento + 59 % de branco | borda do card de destaque |
| `SKY_TX` | `acento_texto` | acento + 43 % de branco | texto secundário sobre o escuro |
| `ZEBRA` | `zebra` | acento + 95 % de branco | linha alternada das tabelas |
| `SHADOW` | `sombra` | primária + 86 % de branco | sombra dos cards e das tabelas |
| `NUMC` | `numero_secao` | primária + 75 % de branco | número grande da seção (01…07) |
| `G200` | `borda` | primária + 80 % de branco | bordas |
| `G400` | `legenda` | primária + 38 % de branco | legendas, rótulos secundários |
| `G600` | `corpo` | primária escura + 12,5 % de branco | texto corrido |
| `LOSANGO` | `capa_losango` | primária + 38 % de branco | losangos da capa (traço 0,9 pt, alpha 0,24) |
| `FIO_CAPA` | `capa_fio` | primária + 28 % de branco | fios do card e dos metadados da capa |
| `TX_CAPA` | `capa_texto` | acento + 66 % de branco | linha da obra no card da capa |
| `G100` (v1) | `zebra_v1` | primária + 91 % de branco | zebra do v1 |

Os neutros (`G200`, `G400`, `G600`) saem levemente tingidos da primária de propósito: a página fica da cor da marca
sem perder legibilidade. Cores de estado (ok, não conforme, atenção) são fixas em `scripts/marca.py`, iguais em
qualquer marca, para o significado não mudar de empresa para empresa.

**Contraste:** `python scripts/marca.py conferir` mede branco sobre a primária e a primária escura (mínimo 4,5) e o
acento sobre a capa (mínimo 3). Marca reprovada ali sai ilegível na capa e nas faixas.

### Cores por disciplina (chips de identificação, fixas)

```python
DISC_COLORS = {"Água Fria": '#3B82B8', "Esgoto e Pluvial": '#6B6B6B', "Incêndio": '#B5394D',
               "Gás": '#E5A82A', "Climatização": '#5DAEB5', "Elétrica": '#D97A2C'}
```

## Espaçamento e medidas

```python
ML = MR = 22*mm          # margens (retrato e paisagem)
CW = W - ML - MR         # 166 mm em A4 retrato
GAP    = 6*mm            # gap padrão entre elementos — nunca varia
SAFE_Y = 22*mm           # limite inferior (acima do rodapé)
Y0     = H - 36*mm       # topo do conteúdo nas páginas internas (v2)
RAD    = 2.2*mm          # raio dos cards (3 mm no card da capa)
```

## Lei do Espaçamento

`y` é sempre o TOPO do bloco; tudo desce abaixo de `y`. Detalhe em `lei-espacamento.md`.

```
y -= altura_do_conteúdo_anterior
y -= GAP
y = sec(c, y, "Título")    # desenha PARA BAIXO de y e devolve a base do bloco
y -= GAP
[próximo conteúdo]
```

## Tipografia

Três fontes vêm da marca (`M['fonte']`): `texto` (F), `negrito` (FB) e `titulo` (FT); sem `.ttf` no marca.yaml, as três
são Helvetica/Helvetica-Bold. Com fonte própria, o gerador registra a família para o `<b>` dos Paragraphs usar o
negrito da marca. Símbolos fora da fonte (Ω, ≥) entram por `<font face="Symbol">` no `mk()`.

| Uso | Fonte | Corpo | Cor (papel) |
|---|---|---|---|
| Título da capa | FT | 25 pt, duas linhas | branco + acento |
| Título de seção | FT | 13 pt | primária escura |
| Subtítulo de seção | F | 7,4 pt | legenda |
| Rótulo em caixa-alta espaçado | FB | 6,6–7,8 pt, charSpace 0,9–1,3 | acento |
| Título de card | FB | 8,1–10,2 pt | primária escura (ou branco sobre faixa escura) |
| Texto de card / corpo | F | 7,3–8,2 pt | corpo |
| Cabeçalho e total de tabela | FB | 7,5–8,6 pt | branco |
| Valor total | FB | 18 pt | branco, alinhado à direita |
| Rodapé | F | 6,5 pt | legenda / acento |

Nome longo (empresa, responsável) em título de card ou metadado da capa encolhe pela função `fit()` até caber, com
piso de 6,5 pt; não quebra linha nem sai da margem.

## Logo

Usa-se só a versão para fundo escuro (`logo.sobre_escuro`): capa e cabeçalho são escuros. A altura é calculada antes
de posicionar (AP-05); logo mais alto que o lugar (capa 26 mm, cabeçalho 13 mm) encolhe mantendo a proporção.
`mask='auto'` é obrigatório (transparência). Sem logo na marca, sai o nome da empresa em FT branco.

---

# Padrão Visual v2 — vigente para TODAS as propostas

Implementação de referência: `TEMPLATES/proposta_v2_referencia.py` — copiar e trocar o conteúdo; as primitivas não
se reescrevem.

## Componentes (nomes das funções da referência)

| Componente | Regra |
|---|---|
| `rcard` | Todo card tem canto arredondado (RAD) e sombra deslocada 0,35 mm × −0,75 mm em SHADOW. Card escuro e card de destaque (SKY_BG) não levam sombra forte: escuro sem borda; destaque com borda SKY_LN. |
| `Clip` | Faixa, barra lateral ou bloco colorido DENTRO de card arredondado é sempre desenhado com `with Clip(...)`, para acompanhar o canto. Sem isso a faixa "vaza" o canto. |
| `lt` / `lct` | Rótulos em caixa-alta (ETAPA 1, OPÇÃO A, DESTINADO A, VALOR TOTAL, CONTRATANTE) com espaçamento entre letras, na cor de acento. Para centralizar texto espaçado usar `lct` (a largura inclui o espaçamento). |
| `sec` | Título 13 pt na primária escura com barra de acento de 1,6 mm, subtítulo 7,4 pt, fio de borda embaixo e, nas seções principais, o número da seção (24 pt, NUMC) à direita. Subseções (ABRANGÊNCIA, PRAZOS, BASE NORMATIVA, ACEITE) não levam número. |
| `page_hdr` / `footer` | Faixa na primária escura de 26 mm no topo e 16 mm no rodapé, cada uma com filete de acento. No topo: logo à esquerda; à direita, código + revisão em negrito branco e, embaixo, destinatário e obra. No rodapé: empresa · contato · código + revisão · "Página i / N". |
| `table` | Cabeçalho na primária escura, zebra ZEBRA, linha de total na primária escura, recortada em canto arredondado, com sombra e contorno de borda. A soma das larguras é conferida por assert. |
| `pbox` / `pbox_row` | Card com barra lateral de acento, título 8,6 pt e Paragraph. `pbox_row` põe cards lado a lado com a MESMA altura (condições comerciais em 2 colunas; avisos em par). |
| Capa | Degradê diagonal primária → COVER_DK; três losangos em marca-d'água (traço 0,9 pt, alpha 0,24 — acima disso a linha briga com o título); logo; linha `descricao` da marca; título 25 pt em duas linhas (branco + acento), filete de acento curto, linha de escopo; card do destinatário arredondado e translúcido; quatro metadados separados por fio; faixa branca "Sobre esta Proposta" com filete de acento. |
| Cards de torre / bloco | Primária escura com filete de acento no topo e dois losangos recortados no canto direito; número grande 20 pt. |
| Cards de número | Bloco SKY_BG de 27 mm com o número na primária escura e fio de acento; título 8,5 pt e descrição em Paragraph, com assert de que o texto cabe. |
| Etapas | Um card por etapa: faixa escura (rótulo + título), base de dimensionamento, fio, dias por opção; seta de acento entre os cards; barra escura com o total de dias. |
| Opções lado a lado | Card com faixa de título, descrição, marcadores redondos de acento, fio e rodapé (dias à esquerda, equipe à direita). |
| Caixa de valor total | Primária escura com barra de acento; rótulo espaçado à esquerda, valor 18 pt à direita (AP-03), fio e, na linha de baixo, sinal e saldo — com assert de largura. |
| Entregáveis | Card com bloco SKY_BG de 16 mm e o número 01…04 na primária, 13 pt. |
| Aceite | Um card por opção com checkbox arredondado, rótulo, título e "valor · dias"; dois cards de assinatura (contratante e responsável técnico da marca) com faixa escura e linha de legenda; cidade da marca e data embaixo. |

## Regras do v2

1. Símbolos fora da fonte (Ω, ≥) entram por `<font face="Symbol">` no `mk()`; nunca crus.
2. Toda página interna devolve o `y` final; o gerador imprime a sobra até o limite inferior por página. Alvo: 6 a 35 mm.
   Página com mais de um quarto livre se resolve com respiro (padding, entrelinhas), não com conteúdo novo.
3. Texto de card sempre em Paragraph medido antes de desenhar a caixa (altura derivada do texto).
4. Nenhum valor escrito à mão no texto: totais, variantes, sinal, saldo e dias saem das listas e entram por f-string.
5. Nenhuma identidade escrita à mão: cor, fonte, logo, empresa, responsável e contato saem de `M`.
6. Estrutura-padrão da proposta com opções (8 páginas): capa · empreendimento em números · escopo e plano ·
   matriz de testes · etapas e prazos · modalidades e investimento · entregáveis, normas e responsabilidades ·
   condições comerciais e aceite. Proposta simples (4 páginas) usa as mesmas primitivas.
