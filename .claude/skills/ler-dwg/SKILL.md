---
name: ler-dwg
description: >
  Lê arquivos DWG (AutoCAD) de projeto de instalações — sem precisar do PDF — e entrega o mesmo
  material que a análise faz sobre PDF: texto literal citável com posição e camada, imagem da
  prancha e recorte ampliado de qualquer trecho; e mais o que o PDF não dá: contagem de blocos com
  atributos (luminárias, tomadas, caixas, quadros) e comprimento por camada (eletroduto,
  eletrocalha, tubulação). Use SEMPRE que o insumo de um projeto vier em .dwg (ou .dxf), quando
  "não tem PDF", "só veio DWG", "lê esse dwg", "abre o cad", ou quando um levantamento/análise
  precisar de quantidade contada direto do desenho. Funciona para qualquer agente da squad.
---

# Ler DWG

Ferramenta: `ler-dwg`, dentro do pacote. Rode da raiz da squad:

- Windows: `.claude\skills\ler-dwg\ler-dwg.cmd inventario ARQ.dwg`
- Mac e Linux: `.claude/skills/ler-dwg/ler-dwg inventario ARQ.dwg`
- Ou, em qualquer sistema: `python .claude/skills/ler-dwg/scripts/dwg_ler.py inventario ARQ.dwg`

Nos comandos abaixo, `ler-dwg` é qualquer uma dessas formas. O conversor de DWG é o ODA File Converter
(gratuito), instalado pelo `python ferramentas/instalar.py`; o LibreDWG entra como reserva. O leitor acha os dois
pelo PATH, pelas variáveis `ODA_CONVERTER` e `LIBREDWG_DWG2DXF` ou nos locais padrão de cada sistema. Cache por
arquivo em `~/.cache/dwg-ler/` (ou `LER_DWG_CACHE`): a primeira leitura de cada DWG leva de 20 s a alguns minutos;
as seguintes, segundos.

## Comandos

| Comando | O que entrega | Equivalente no fluxo de PDF |
|---|---|---|
| `ler-dwg inventario ARQ.dwg` | pranchas (layouts), viewports, escala do carimbo, **unidade do desenho deduzida**, xrefs (bindadas ou faltando), camadas | ler carimbo e índice |
| `ler-dwg textos ARQ.dwg [--layout L] [--grep RE] [--json]` | todo texto VISÍVEL na prancha, literal, com posição, camada e bloco de origem | `pdftotext -layout` |
| `ler-dwg blocos ARQ.dwg [--layout L] [--grep RE]` | contagem de blocos inseridos + atributos (inclusive os ocultos: modelo de lâmpada, circuito, "vem do quadro") | (não existe no PDF) |
| `ler-dwg comprimentos ARQ.dwg [--layout L] [--grep RE]` | comprimento por camada, em metros, só do que a prancha mostra | (não existe no PDF) |
| `ler-dwg prancha ARQ.dwg [--layout L] --png` | PDF vetorial + PNG da prancha montada (viewports na escala, carimbo, legendas) | abrir a prancha |
| `ler-dwg recorte ARQ.dwg --layout L --regiao fx0,fy0,fx1,fy1 --dpi 300` | recorte ampliado de um trecho (frações da folha, origem no topo-esquerdo) | recorte a 200–600 dpi |
| `ler-dwg recorte ARQ.dwg --janela x0,y0,x1,y1` | recorte por coordenada do model space (as dos comandos `textos`/`blocos`) | — |
| `ler-dwg legenda ARQ.dwg [--layout L] [--saida PREFIXO]` | acha as zonas LEGENDA/SIMBOLOGIA/CONVENÇÕES que a prancha mostra e gera recorte nítido de cada uma — a leitura símbolo → descrição é VISUAL | ler a legenda da prancha |
| `ler-dwg validar ARQ.dwg --pdf ARQ.pdf` | compara a leitura com o PDF plotado da mesma prancha (palavras achadas + imagem lado a lado) | — (teste de regressão) |
| `ler-dwg lote PASTA` | converte e indexa todos os DWG de uma pasta (deixa o cache pronto) | — |
| `ler-dwg comparar REV_A REV_B [--chave TAG] [--texto-tag RE] [--layout L] [--tolerancia T]` | o que mudou entre duas revisões, casando por TAG (atributo `--chave`, ou texto que casa com `--texto-tag`), nunca por posição: INCLUÍDO, REMOVIDO, ALTERADO com o campo; TAG duplicada é avisada e não comparada; unidades diferentes são recusadas | comparar R01 × R02 a olho |
| `ler-dwg sql ARQ "SELECT ..." [--layout L] [--json]` | consulta livre só de leitura num SQLite em memória (tabelas `camadas`, `blocos`, `atributos`, `textos`, `geometrias`; `na_leitura = 1` é o mesmo filtro do `blocos`/`textos`). Escrita, PRAGMA, ATTACH e mais de uma instrução são recusados no código | — |

`--layout` aceita parte do nome. Arquivo com uma prancha só dispensa o `--layout`.

## Método (mesmo rigor do PDF — lessons-learned R1.x, R10.x, R22.2)

1. **Inventário primeiro.** Ver quantas pranchas o arquivo tem, a escala, a unidade e se há
   **xref EXTERNA** (conteúdo fora do arquivo). Xref externa = pedir o arquivo ou o DWG bindado;
   nunca presumir o que ela contém.
2. **Texto antes da imagem.** `textos` dá as citações literais. Citar com a prancha (layout) e o
   texto exato, como se faz com o PDF.
3. **Quantidade com filtro.** `blocos`/`comprimentos` sempre com `--layout` (o model space costuma
   ter o pavimento inteiro e mais coisa; a prancha mostra o recorte). Conferir as camadas: bloco em
   camada de existente, demolir, detalhe ou legenda não é quantidade de obra.
4. **Imagem para confirmar.** `prancha --png` para a visão geral; `recorte` ampliado para ler o
   ponto. Imagens pesam no contexto: em análise de muitas pranchas, gerar e ler as imagens dentro de
   agentes isolados (R8.1) e trazer só o texto das conclusões.
5. **Declarar a fonte.** "Lido do DWG (prancha X, camada Y)" — e os limites abaixo quando pesarem.

## Regras que não se negociam

- **Nome de bloco e de camada é rótulo, não prova de função (R12.3).** "SPHE-EIL-232EM" sugere
  luminária 2×32 W; confirmar pelo atributo, pela legenda e pela imagem.
- **Comprimento por camada mede LINHA desenhada.** Eletroduto desenhado como faixa (duas linhas) sai
  com o dobro; linha repetida em duas xrefs soma duas vezes. Antes de levar metragem a levantamento,
  olhar o recorte e entender como o projetista desenhou.
- **Duas xrefs podem trazer o mesmo objeto** (ex.: arquitetura e implantação com as mesmas vagas).
  Quantidade vinda de xref de arquitetura não é quantidade da disciplina.
- **Unidade:** o inventário diz a unidade e COMO chegou nela: "deduzida" (escala da viewport ×
  formato de folha × escala do carimbo, conferida com a declarada), "PROVÁVEL" (altura de texto e
  extensão — a escala não fechou), "CONFLITO" ou "ambígua". Só medir com "deduzida"; nos outros
  casos, conferir uma cota conhecida e passar `--fator`. Polegada/pé declarados costumam ser
  herança de template.
- **Nome de bloco não se traduz por adivinhação.** Para saber o que é "-hcbp" ou "SPHE-EIL-232EM",
  `ler-dwg legenda` e ler o recorte. O pareamento automático símbolo→texto foi testado e descartado:
  errava demais.
- **Carimbo pode ter campo não avaliado** ("COD XXXX / RXX" no DWG, "0003 / R01" no PDF): código e
  revisão saem do NOME DO ARQUIVO, não do carimbo do DWG.

## O que o leitor reproduz do AutoCAD (validado contra o PDF oficial)

Camada desligada, congelada e não plotável · congelada só numa viewport · congelada no papel ·
camada congelada de um bloco esconde o bloco inteiro · estados de visibilidade de bloco dinâmico ·
atributo invisível fora da prancha (mas presente no `blocos`) · recorte poligonal de viewport ·
viewport com ponto-alvo · xref bindada.

Validação contra PDF oficial: MOOD Butantã ELE-PE-007 (elétrica, escritório A) 98,4% e Ourânia
ARC-0003 (ar-condicionado, escritório B) 98,3% das palavras da camada de texto do PDF encontradas no
DWG; lote de 38+ arquivos de 3 obras lido sem falha; o DWG ainda traz textos que no PDF viraram traço (fonte SHX — ex.: dimensões de
viga "19/80"), que a leitura de PDF não consegue citar.

## Limites conhecidos (declarar quando relevante)

- Desenho plotado direto do model space (layouts vazios): o leitor percebe e lê o model space inteiro
  — que pode ter mais coisa do que o que foi plotado.
- Imagens raster (fotos de detalhe) não aparecem: o DWG só guarda o vínculo para o arquivo.

- Cores são as do CAD, não as penas de impressão (no PDF a arquitetura costuma sair cinza).
- Texto anotativo sai na altura-base (um pouco menor que no PDF); o conteúdo é o mesmo.
- Espessura de pena e padrão de hachura são simplificados (leitura, não plotagem).
- Conversor reserva (LibreDWG) só entra se o ODA falhar e perde ~70% do conteúdo: o comando avisa.
- Sem o ODA instalado, a conversão cai no LibreDWG; sem nenhum dos dois, o comando para e diz o que instalar.

## Falhas e saídas

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| "não foi possível converter" | DWG corrompido ou de versão muito nova | pedir PDF ou o DWG salvo em versão anterior |
| inventário mostra xref EXTERNA | arquivo depende de outro DWG | pedir os arquivos de referência ou o DWG com eTransmit/bind |
| prancha sem nada na viewport | conteúdo está numa xref externa | idem |
| leitura lenta na 1ª vez | DWG grande (implantação): conversão + indexação | rodar `ler-dwg lote PASTA` em segundo plano antes da análise |
