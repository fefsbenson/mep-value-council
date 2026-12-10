# Projetar Elétrica — Projeto elétrico autoral de reforma ou apartamento (F1 a F8, com portões)

**Task ID:** `projetar-eletrica`
**Version:** 1.0 — 2026-11-05
**Comando:** `*projetar-eletrica`
**Status:** PADRÃO DE ENTREGA. Estabilizado em duas rodadas no Apto 2703 (R00 e R01). Operador, sobre a R00: *"como
primeiro teste ficou muito bom, mas pode ser melhor"*; sobre a R01: *"melhorou bastante"*.
**Coordena:** `@council-chief` · **Lições:** Categoria 43 (R43.1–R43.28) · **Checklist:** `checklists/projeto-eletrico-checklist.md`
**Implementação de referência (caso de teste):** `data/projects/reforma-cliente-a-2703/eletrico/`

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Projeto elétrico de baixa tensão de uma unidade (apartamento, reforma), da planta da arquitetura ao pacote executivo |
| **responsible_executor** | @council-chief (fases, portões, conferências) + agentes de leitura de planta quando a folha for densa |
| **execution_type** | `Agent` (leitura, decisão de engenharia) + scripts por fase (cálculo e desenho) + ferramenta `scripts/eletrica_*.py` |
| **input** | executivo de arquitetura (planta de layout, forro/iluminação, legenda de luminárias, comandos, vistas) · quadro existente (foto/modelo) · fichas dos equipamentos · decisões do operador |
| **output** | EL-01 planta elétrica · EL-02 unifilar · EL-03 quadro de cargas, demanda, trilhos e etiquetas · EL-04 detalhes · EL-05 anexo de conferência (DXF, PDF, PNG) · memorial (md + PDF A4) · planilha de material (xlsx) · PDF único · `confere_*.json` |
| **orquestração** | uma fase por vez; cada fase termina com arquivo + mensagem (caminho, totais, dúvidas em 3 grupos: decisão do operador · pendência da arquiteta · registro técnico); não avançar sem OK |

## PADRÃO-OURO (R07 do 2703) · ENTRADA → PIPELINE → PORTÕES

- **Entregável e metas:** `data/padrao-ouro-projeto-eletrico-residencial.md`; amostra imutável em
  `data/referencias/projeto-eletrico-2703-R07/`.
- **F0 Entrada mínima (ANTES da F1):** copiar `templates/entrada-projeto-eletrico.yaml` para `eletrico/entrada-projeto.yaml`
  e responder as 13 perguntas. `python3 scripts/eletrica_entrada.py` — item bloqueante "a_confirmar" → PARAR e devolver a
  lista ao operador, sem desenhar (R43.53).
- **Pipeline do zero:** `python3 scripts/eletrica_pipeline.py` na pasta `eletrico/` (ordem em `projeto-eletrica.json`,
  chave `pipeline`: base → F2 → F3 → F4 → F6 → geolocalização → F5 → trechos → F8 material → folhas → entrega).
- **Portões P00–P17:** `python3 scripts/eletrica_portoes.py` (o pipeline já roda) → `revisao-{REV}/portoes-{REV}.md`.
  **Nenhuma entrega com portão REPROVADO**; ATENÇÃO vai para a mensagem (R43.54). A mensagem de entrega cita o relatório,
  não afirma nada que o relatório não mostre (R43.45, R43.51).

## Regra-mãe

1. **Reusar o caso de teste.** Copiar `reforma-cliente-a-2703/eletrico/` para a obra nova e trocar os dados de entrada
   (F1 a F6 são scripts do projeto que seguem o contrato abaixo); desenho, conferência, memorial e planilha saem da
   ferramenta `scripts/eletrica_*.py`, parametrizada por `projeto-eletrica.json`.
2. **Norma em toda decisão de dimensionamento** (NBR 5410, item ou tabela). Demanda: método da distribuidora local; se não
   publicado, substituto documentado (R43.11).
3. **Copiar a convenção, nunca o desenho de terceiros** (R43.19). Carimbo neutro: sem logotipo nem nome de empresa até o
   operador decidir quem assina.
4. **Tabelas e totais gerados por script**, com `assert` de norma e de totais. Nada somado à mão.
5. **Conferência pelos arquivos gerados** (DXF/PDF/xlsx), não pelo gerador (R43.18, R43.27).

## Fases, entradas, saídas e critério de pronto

| Fase | Entrada | Saída (no projeto) | Pronto quando |
|---|---|---|---|
| **F1 Inventário** | folhas de layout, iluminação, comandos, vistas | `F1-inventario.md`: ponto a ponto (ID, folha e posição de origem, tipo, altura, situação manter/alterar/novo), tabela de comandos | todo ponto com origem; símbolos nomeados pela legenda da própria folha; totais por script (R43.1–R43.4) |
| **F1b Geolocalização** | planta vetorial da arquitetura + F1 | `geoloc_f9.py` → `posicoes_f9.json` (`scripts/eletrica_geoloc.py`); sobreposição (`sobrepor_f9.py`) | ponto de parede na FACE (≤ 1 cm), rotação = normal (±2°), mesma caixa lado a lado; os sem parede listados um a um com a decisão; imagem de sobreposição olhada (R43.29–R43.31) |
| **F1c Conferência 1** | planta de pontos do cliente + F1 + desenho | `confere_r04_f9.py` (caso de teste) | planta × projeto nos dois sentidos (falta, sobra, removido presente) e tipo literal × símbolo; ponto criado pelo projetista só com aceite; divergência entre folhas vira registro (R43.36, R43.37) |
| **F2 Carga** | F1 + legenda de luminárias + fichas | `f2_carga.py` → `F2-previsao-carga.md` | ILUM real × mínimo por área (9.5.2.1.2); TUG 9.5.2.2; TUE pela placa; premissas numeradas |
| **F3 Circuitos** | F2 + quadro existente | `f3_circuitos.py` → `F3-divisao-circuitos.md` | 4.2.5.5, 9.5.3.2, 9.5.3.3; mapa para posições existentes; equilíbrio de fases; DR (5.1.3.2.2 + tipo A p/ eletrônica) |
| **F4 Dimensionamento** | F3 + rotas preliminares | `f4_dimensionamento.py` → `F4-dimensionamento.md` | B1, Tab. 33/36/40/42/47/58; Ib ≤ In ≤ Iz (5.3.4.1); ΔV ≤ 4 % (6.2.7); MOP/MFA do fabricante; **demanda contra o geral existente: no limite, PARAR e levar ao operador** |
| **F5 Infra e enfiação** | F4 + planta calibrada | `f5_infra.py` → `f5_rotas.json`, `F5-infra-enfiacao.md` | ≤ 3 circuitos por eletroduto; ocupação ≤ 40 % (6.2.11.1.6); caixa a cada 15 m / 3 curvas (6.2.11.1); F, N, PE em toda caixa de comando |
| **F6 Quadro** | F3–F5 | `f6_quadro.py` → `f6_quadro.json`, `F6-quadro.md` | unifilar, cargas por fase, arranjo dos trilhos, etiquetas, demanda |
| **F7 Desenho** | F1–F6 + `projeto-eletrica.json` | EL-01 a EL-07 (DXF, PDF, PNG): EL-06 cotas de locação, EL-07 detalhes 1:20 | conferências da seção abaixo, todas verdes; PNGs olhados |
| **F8 Entrega** | F6, F7, material | memorial (md + PDF), planilha (xlsx), PDF único | markdown cru = 0; todas as páginas olhadas; aba Resumo e Quadro de cargas |

**Portão de desenho:** a planta EL-01 vai primeiro ao operador (PNG da folha + recorte ampliado de uma área densa). As
demais peças só depois do OK.

## Contrato de dados entre as fases e a ferramenta

| Arquivo | Conteúdo mínimo |
|---|---|
| `F1-inventario.md` | tabela `\| ID \| … \| tipo \|` (a coluna de tipo com "20 A" define tomada de 20 A) |
| `f5_infra.py` (módulo) | `HUB`, `SW` (caixa → x, y, h, tamanho, hub), `LUM` (grupo → x, y, hub), `TOM`, `TOM220_POS`, `GR` (circuito, caixas, tipo, luminárias, nome), `SEMCOMANDO`, `RES` (trecho → tubos com condutores `(circuito, "F/N/PE/R·grupo/V1·grupo", seção)`), `EDGES` |
| `f5_rotas.json` | trecho → `path` (pt da folha base), `tipo` (teto/piso), `eletrodutos` (DN, circuitos, condutores), `comprimento_m` |
| `f6_quadro.json` | `circuitos` (n, descrição, VA, tensão, fases, Ib, In, curva, polos, disjuntor, seções, ΔV, DR, trilho, posições, situação), `grupos` (DR), `arranjo`, `totais` (VA, por fase, demanda) |
| `F7-desenho/base_*.json` | base da arquitetura extraída do PDF vetorial, calibrada por ≥ 3 cotas (erro declarado) |
| `projeto-eletrica.json` | obra, cliente, base, data, revisão, escala, formato da planta, quadro existente, calibração (K, origem), caminho do CADCraft |

## Ferramenta (`scripts/`)

| Arquivo | Papel |
|---|---|
| `scripts/eletrica_cad.py` | folha CAD por LISP `entmake` + `cadcraft-cli` (camadas, estilo TrueType, exportpdf, DXF, PNG pelo PDF), calibração `M()` e papel `P()`, carimbo neutro, colocação de rótulos, geometria (chanfro, chamada que não cruza) |
| `scripts/eletrica_folhas.py` | `configurar(D)` + `gerar(pasta)`: EL-01 planta (marcas, letras, círculo dividido, chamadas curtas), EL-02 unifilar, EL-03 quadro de cargas, EL-04 detalhes, EL-05 anexo |
| `scripts/eletrica_conferir.py` | `conferir(D, pasta)`: marcas × enfiação pelo DXF (registro `ELE-CONF` + contagem de traços por cor), letras de luz × interruptores, pontos da F1, trechos da F5, sobreposição de texto; `markdown_cru(pdf)` |
| `scripts/eletrica_entrega.py` | `memorial(md, pdf, meta)` (capa, sumário, 1/1.1, fórmulas, "página x de y", assinatura, `assert` de markdown cru), `planilha(path, E)` (Resumo-capa, código, origem, Quadro de cargas), `pdf_unico` |

**Revisão sobre projeto entregue (R08 do 2703, 10/11/2026 — adega):** `DESTAQUE` no módulo de dados põe um escopo novo em
cor própria nas plantas (eletroduto exclusivo, símbolos, rótulos, nº do circuito nas marcas e linha na simbologia);
`"numeracao_trechos": "estavel"` no `projeto-eletrica.json` mantém as etiquetas T dos trechos existentes e numera só os
novos; a geolocalização não é refeita para os pontos antigos (ponto novo sem símbolo na planta entra por decisão).

**No projeto (caso de teste `reforma-cliente-a-2703/eletrico/`):** `projeto-eletrica.json` (carimbo, calibração, CADCraft);
`F7-desenho/dados_desenho.py` (módulo D: símbolos, potências, rótulos, textos das folhas); executores `F7-desenho/desenhar.py`,
`F7-desenho/conferir.py` e `f8_entrega.py`; textos e dados de F8 em `f8_memorial_r01.py` e `f8_material_r01.py`.

**Teste de regressão:** rodar a ferramenta no 2703 reproduz a R01 — mesmas entidades por folha, mesma conferência,
memorial e planilha idênticos. Ver `data/projects/reforma-cliente-a-2703/eletrico/LEIA-ME-ferramenta.md`.

## Ponto de generalização PENDENTE (decisão do orquestrador, 05/11/2026)

F1 a F6 continuam como **scripts do projeto** (`f2_carga.py`, `f3_circuitos.py`, `f4_dimensionamento.py`, `f5_infra.py`,
`f6_quadro.py`), com o contrato de dados acima. Motivo: com um caso só, a regra KISS do repositório manda não abstrair
(*"Abstraction with 1 user → inline"*). **Na 2ª obra:** comparar os dois casos e generalizar o que se repetir:
- F2: regras de carga (fita por W/m, mínimos 9.5.2.1.2 e 9.5.2.2) → função genérica, cargas como dado;
- F3: equilíbrio de fases e mapa para posições existentes;
- F4: trocar o cálculo próprio por `scripts/nbr5410-dimensionar.py` (já genérico, tabelas em `data/nbr5410-tabelas.yaml`);
- F5: roteamento por hubs e as conferências de ocupação, ≤ 3 circuitos, 15 m e 3 curvas;
- textos do memorial: modelo com campos da obra.
Até lá, o caminho é copiar o caso de teste e trocar os dados.

## Conferências obrigatórias (todas por script, nos arquivos gerados)

1. Marcas de cada trecho = enfiação da F5, condutor a condutor e por letra; traços do DXF por cor = esperado.
2. Todo ponto de luz com círculo dividido (W, circuito, letra); toda letra existe num interruptor (exceção declarada).
3. Todos os pontos da F1 (POINT por ID) e todos os trechos da F5 (vértices) presentes.
4. 0 texto sobreposto em todas as folhas; chamadas: quantas > 8 mm e quantas cruzam eletroduto (meta: 0 cruzando).
5. Memorial e planilha: 0 markdown cru no PDF (`pdftotext`), tabelas renderizadas = tabelas do markdown; todas as
   páginas olhadas depois de qualquer mudança no gerador (R43.26).
6. Unifilar e quadro de cargas: soma por fase = totais da F6 (`assert`).
11. Planta dividida (EL-01A/EL-01B) quando o texto do original e as marcas não couberem juntos: chamadas do original
    conferidas no DXF (`conferir_chamadas_g1`) e referências cruzadas (`conferir_referencias`) (R43.50–R43.52).
10. Antes da mensagem de entrega: logotipo dentro do carimbo em todas as folhas (`conferir_logo`), 0 trecho sem bloco de
   marcas na planta, EL-08 × EL-05 iguais e auditoria da rede (`auditar_rede`) com 0 divergência (R43.45–R43.47).
9. Tipo por conjunto: literal × desenho × módulos do material, 0 divergência (R43.42); equipamento definido sem o nome
   do candidato descartado no PDF único (R43.41); identidade do emissor só de `projeto-eletrica.json` (R43.43).
8. Conjuntos e infra do grupo: todo conjunto com os itens e "xN" do texto literal; toda luminária de grupo com eletroduto
   desenhado e marcas (R43.38).
7. Geolocalização (`confere_geoloc.py`): ≤ 1 cm da face, rotação ±2°, sem símbolo sobreposto, pontas das cotas da
   arquiteta × nossos pontos (≤ 2 cm); EL-06 (`conferir_cotas`): todo ponto com cota, nenhuma cota cruzando a base,
   paralelas ≥ 4 mm; EL-01 com chamada ≤ 12 mm (as áreas densas vão ao detalhe).

## Representação (Categoria 43, R43.19–R43.28)

Uma planta A1 com tudo; marcas F (vermelho), N (azul, gancho à esquerda), T (verde, "T"), R (preto, letra do comando),
viajantes por grupo ("va", "4×va"); até 8 marcas por linha; chamada ≤ 8 mm sem cruzar eletroduto; eletroduto laranja como
traço mais forte, fita LED fina em traço-ponto; unifilar gráfico e quadro de cargas no formato da referência; simbologia,
notas gerais e carimbo neutro do template `templates/eletrica-simbologia-notas-carimbo.md`.

## Ambiente

`cadcraft-cli` 0.17 (`$CADCRAFT_CLI`), Python 3 com reportlab,
openpyxl, pdfplumber; `pdftoppm`, `pdftotext`, `pdfunite`. O PNG da planilha é renderização das células (sem Excel ou
LibreOffice na máquina) — declarar isso na entrega.
