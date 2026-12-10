---
name: mvc-relatorio-tecnico
description: >
  Gera relatório técnico multipáginas em PDF (laudo, parecer, estudo de viabilidade, estudo de demanda,
  análise de conformidade, memória de cálculo) com o layout padrão da squad e a identidade visual da empresa
  que usa o pacote (cores, fontes, logo, responsável técnico). Cobre dois fluxos: (A) HTML semântico → PDF e
  (B) PDF de terceiro → PDF com a marca configurada. Use quando pedirem relatório técnico, laudo, parecer,
  estudo de viabilidade ou "passa esse PDF para a nossa marca". Não usar para levantamento de materiais nem
  para proposta comercial.
user-invocable: true
---

# Relatório técnico em PDF

Produz relatórios técnicos de 5 a 35 páginas: capa, índice, seções em 4 níveis, calc-blocks, boxes
semânticos, cards de métrica, cenários, barras de capacidade, linha de fases, tabelas com coloração de
status, registro fotográfico e bloco de assinaturas. O layout é fixo; a identidade sai da marca de quem usa.

Todos os caminhos abaixo são relativos à raiz do pacote (a pasta que tem `config.yaml`).

## Passo 1 — conferir a marca (sempre, antes de gerar)

```bash
python scripts/marca.py conferir
```

- `MARCA OK`: seguir.
- `FALTA: marca não configurada` ou `MARCA COM ERRO`: chamar `/mvc-configurar-marca` (pede o design system e
  o logo e grava `marca/marca.yaml`) e conferir de novo. Não gerar o relatório sem a marca: o gerador para
  com `FALTA MARCA`.
- Avisos (contraste baixo, responsável sem registro) se mostram ao operador; ele decide se corrige.

A marca fica em `marca/marca.yaml` (ou no caminho da variável `MVC_MARCA`). Dela saem: cores por papel,
fontes `.ttf` (Helvetica se vazio), logo para fundo escuro, nome da empresa, tagline (`descricao`), contato
do rodapé (e-mail, ou o site se não houver e-mail) e responsável técnico (nome, registro, cargo) usado na
capa e nas assinaturas.

## Passo 2 — confirmar os dados do documento com o operador

Nunca tirar de texto livre da fonte sem confirmar: nome do empreendimento e do cliente, código do documento,
datas de emissão e vistoria, revisão, responsáveis que assinam (um ou dois) e disciplina (define o cargo).

Esses dados vão num `meta.yaml` da obra (não se edita o gerador). Campos aceitos, todos opcionais; o que
faltar fica com o padrão do gerador:

```yaml
code: ABC-202612-001
subtitle_running: Laudo Técnico de Continuidade do SPDA   # título corrido no cabeçalho
out_name: Laudo_SPDA
cover:
  badges: [LAUDO TÉCNICO, SPDA]
  title: [Laudo de Continuidade, Elétrica do SPDA]
  subtitle: Ensaio de continuidade das descidas e do anel de aterramento
  empreendimento: Instituição C — Cidade/UF
  emp_lines: [Endereço — Cidade/UF, 4 edificações | 17 pontos medidos]
  kv: [[LAUDO, ABC-202612-001], [EMISSÃO, 10/12/2026], [REVISÃO, R00], [ELABORADO POR, Nome]]
  sobre: Parágrafo curto do que o documento avalia e entrega.
  sobre_titulo: Sobre este Laudo
signatures:
  - {papel: Elaborado por, nome: Nome, cargo: "Engenheiro eletricista — CREA-UF 0000000000"}
sig_footer: [Laudo Técnico de Continuidade do SPDA, Instituição C — Cidade/UF, 10 de dezembro de 2026]
logo_parceiro_src: caminho/do/logo-parceiro.png   # opcional, ao lado do logo da marca
```

Se o `meta.yaml` não trouxer `signatures` nem `cover.kv`, a capa e a assinatura usam o responsável técnico
da marca.

## Passo 3 — gerar

### Fluxo A — HTML semântico → PDF

1. Escrever o HTML seguindo o contrato de classes (`REFERENCE/componentes.md`; gabarito completo em
   `TEMPLATES/demo_relatorio.html`).
2. Rodar:

```bash
python .claude/skills/mvc-relatorio-tecnico/TEMPLATES/relatorio-html-antiorfao-reforcado.py \
    entrada.html saida.pdf meta.yaml
```

Argumentos: `entrada.html` (obrigatório), `saida.pdf` (padrão: `<out_name>_R01.pdf` na pasta atual) e
`meta.yaml` (opcional; também aceito pela variável `RTP_META`). Fotos: `data-src` é relativo à pasta da
variável `RTP_PHOTOS` (padrão: `fotos/` ao lado do gerador). Arquivos intermediários vão para `RTP_WORK`
(padrão: a pasta temporária do sistema). O gerador roda duas passagens para imprimir `Página N/Total`.

### Fluxo A.2 — HTML já estilizado de outra fonte

Extrair o conteúdo, remapear as classes da fonte para o contrato (seção → `section-header`, nota →
`info-box`/`success-box`/`attention-box`, KPIs → `metric-cards`, `pre` → `calc-block`) e seguir o fluxo A.
Exemplo em `EXAMPLES/03-laudo-eletromobilidade.md`.

### Fluxo B — PDF de terceiro → PDF com a marca configurada

Não há gerador dedicado: o fluxo B monta um HTML do contrato a partir do PDF e roda o fluxo A.

1. Texto e tabelas: `pdftotext -layout` ou `pdfplumber` (`page.extract_tables()`); reescrever em HTML do
   contrato, preservando 100% do conteúdo técnico.
2. Fotos, pranchas e anexos que não viram texto: rasterizar (`pdftoppm -r 180 -png`), recortar o miolo e
   girar o que veio girado (PIL), e entrar como `photo` ou `photo-grid`.
3. Gerar pelo fluxo A e conferir, página a página, que nenhum conteúdo da fonte se perdeu.
   Cuidados que já custaram retrabalho estão em `EXAMPLES/02-rebrand-pdf-terceiro.md`.

## Passo 4 — validar antes de entregar

```python
import pdfplumber
with pdfplumber.open("saida.pdf") as pdf:
    for i, pg in enumerate(pdf.pages):
        txt = pg.extract_text() or ''
        for bad in ['<br', '(cid:', 'trafo', 'TRAFO']:
            if bad in txt: print(f"p{i+1}: '{bad}'")
```

Rasterizar (`pdftoppm -r 80 -png saida.pdf prev`) e olhar capa, índice, uma página com calc-block, uma de
tabela e a de assinaturas. Checklist completo em `REFERENCE/anti-padroes.md`. Incrementar a revisão
(`R01`, `R02`…) a cada ajuste.

## Onde aprofundar

| Módulo | Quando consultar |
|---|---|
| `REFERENCE/design-system.md` | Grade, tamanhos, papéis de cor, header/footer, capa, ícones, lei do espaçamento |
| `REFERENCE/componentes.md` | Contrato de classes do HTML e o renderer de cada componente |
| `REFERENCE/anti-padroes.md` | Bugs já resolvidos (título órfão, `<br/>` literal, cell_color) e checklist final |
| `REFERENCE/tom-e-linguagem.md` | Redação técnica, proibições, estrutura típica, assinaturas, códigos |
| `TEMPLATES/helpers.py` | Primitivas de desenho e leitura da marca |
| `TEMPLATES/relatorio-html-antiorfao-reforcado.py` | Gerador do fluxo A (dispatch por classe, anti-órfão, 2 passagens) |
| `EXAMPLES/*.md` | Casos entregues: estrutura e decisões |

## Regras que não se negociam

1. Marca conferida antes de gerar; sem marca, `/mvc-configurar-marca`.
2. Anti-órfão: medir título + início do corpo e chamar `chk()` antes de desenhar.
3. `y` é sempre o topo do bloco; tudo desce abaixo de `y`; `GAP` entre blocos.
4. Sem emoji no PDF; ícones por geometria. Glifos fora do WinAnsi passam por `sanitize_glyphs`.
5. Sem "trafo", sem caixa-alta em frase, sem "!" (ver `tom-e-linguagem.md`).
6. Mudou um parâmetro-base (ex.: kVA do transformador): reverificar todos os derivados.
7. Validar com pdfplumber e imagens antes de entregar.
