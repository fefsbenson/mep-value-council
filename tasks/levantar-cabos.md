# Levantar Cabos por Quadro, Circuito e Trecho

**Task ID:** `levantar-cabos`
**Version:** 1.0 — 2026-10-12
**Comando:** `*levantar-cabos`
**Origem:** operador (Obra T): "essa pode ser a maior oportunidade de todos os tempos… você aprender a levantar
cabos… essa é a minha dor."

**Fluxo e papéis:** `workflows/wf-levantamento.yaml` (operador decide · coordenador abre, divide, confere e consolida ·
agentes leem · motor calcula). Briefs: `templates/brief-agente-levantamento.md`.

## Princípios do operador (não negociáveis)
1. **Primeiro o quadro.** Para cada quadro, TODOS os circuitos que partem dele: quantidade de cabos, fase / neutro /
   terra (e retorno), bitola e encaminhamento até os pontos.
2. **Trecho a trecho.** O mesmo circuito passa por trechos diferentes e é medido em cada um. No mesmo trecho, vários
   circuitos podem compartilhar o mesmo terra — o terra do trecho conta UMA vez.
3. **Vertical.** Distribuição horizontal + vertical (shafts/prumadas): quadro no térreo pode alimentar a torre
   inteira → trecho vertical = pé-direito × pavimentos atravessados.
4. **Multiplicação.** Um apartamento por tipo × quantidade; pavimento-tipo × repetições; o horizontal do tipo se
   levanta uma vez e a diferença entre andares é só o vertical.
5. **Alimentadores** depois dos circuitos: de onde parte cada um até o quadro que alimenta.
6. **Consolidar para compra:** metros por especificação × bitola × cor. 2,5 mm² de especificações ou cores
   diferentes são itens diferentes.

## Peças
| Peça | Papel |
|---|---|
| `templates/brief-levantamento-cabos.md` | brief comum dos agentes (convenções, formato JSON por circuito com trechos) |
| `data/projects/obra-t/reports/cabos/build_cabos.py` | gerador da planilha no formato do memorial do operador: Levantamento (uma linha por circuito, trechos explícitos na fórmula), Resumo por Quadro, Consolidado (lista de compra por especificação × bitola × cor, com perdas), Especificacoes |
| `data/projects/obra-t/reports/cabos/build_cabos_premium.py` | **entrega ao cliente** (padrão desde a R01): Dashboard · Lista de Compra com preço (especificação × bitola × cor, rolo de 100 m até 10 mm²) · Levantamento · Resumo por Quadro · Preços e Premissas; design Webflow (branco/#080808/#146EF5) com logo da marca configurada no topo; preços de `data/precos-cabos-referencia.yaml`; Observações saneadas (`limpa_obs`, R6.11) |
| Memorial-modelo do operador | `Memorial - Levantamento de Cabos (...).xlsx` — colunas Prancha · Origem · Circ. · Descrição · Tipo · Nº Fases · Fase/Neutro/Terra (mm² e nº) · Repetições · Metragem · Preto/Azul/Verde/Amarelo (m) |

## Limites conhecidos e roteiro
`data/gaps-levantamento-autonomo.md`: checklist de entrada (pedir DWG de elétrica, bitolas, tabela de alturas),
ferramentas C1–C10 a construir e calibração com gabarito do operador. Exemplo de estimativas e causas:
`data/projects/obra-t/findings/cabos/ESTIMATIVAS-E-CAUSAS.md`.

## Fluxo
### Fase 0 — Convenções do projeto (antes dos agentes)
1. Ler na prancha de apartamento: nota de bitola padrão ("fiação não indicada #1,5"), legenda de tracinhos (ordem
   neutro, fase, retorno, terra), especificações especiais (chicote sobre forro 0,6/1 kV), alturas de pontos.
2. Pé-direito: esquema vertical, cortes ou memorial do busway (TAG: térreo→1º 2,92 m; demais 2,72 m).
3. Quadros e circuitos: `levantamento-quadros.py unifilar|tabela PRANCHA.pdf … --saida quadros.json` (formato
   `quadros-motor/1`: circuito, descrição, potência por fase, disjuntor, polos, curva, seção, DR, com a fonte de cada campo;
   região do quadro pelo título + moldura). Conferir com o BOM dos agentes (`comparar`) quando houver; o
   `quadro-precificar.py` lê o formato (confere, não orça: comando e DPS não são lidos).

### Fase 0.5 — Modelo do edifício (C5) — GATE
`data/projects/{slug}/building.yaml`: pavimentos e piso a piso, H_teto, regra de verticais, tabela de alturas, topo e
base do QD, convenções para o que o projeto omite, multiplicadores, estilos do PDF (cor/espessura do eletroduto) e o
dono de cada fronteira. Nenhum agente começa sem este arquivo (R27.14).

### Fase 1 — Ferramentas por prancha (C1 → C2 → C3 → C6), agente só lê
Ambiente: `python`. Por prancha/vista (clip e escala no `building.yaml`):
1. `levantamento-vetor.py PRANCHA.pdf cfg.yaml v.json`: conferir `conferência: True` (arcos de porta 0,6–0,95 m).
2. `levantamento-grafo.py PRANCHA.pdf v.json planta g.json` e depois `levantamento-overlay.py` para gerar a imagem de auditoria:
   o agente confere nós e trechos na imagem; ponta livre = investigar.
3. `levantamento-tracinhos.py PRANCHA.pdf g.json planta t.json --recortes DIR --modo auto [--convencao CONV.yaml]`:
   lê os dois estilos de projetista: `chamada` (base + linha de chamada, TAG; base encostada no eletroduto sem
   chamada, PJC) e `sobre` (tiques cruzando o próprio eletroduto, PJC/PJA e térreo do TAG). A convenção forma →
   condutor (`convencao_tracinhos`: inteiro, meio, +bandeira, +T, +ponto) vem da legenda da prancha e fica num YAML
   por projetista; o padrão serve para TAG, PJC e PJA. O agente lê no recorte o número do circuito de cada grupo
   (texto SHX não tem OCR, R27.11). Feixe denso (vários eletrodutos a poucos mm): conferir no recorte (R27.19).
3a. **Texto SHX (prancha sem texto real, ex.: TAG):** `levantamento-shx.py PRANCHA.pdf --camadas "<camadas de texto do
   projetista>" --fontes "$MVC_SHX_FONTES" --saida texto.json` →
   `levantamento-shx-leitura.py texto.json t.json g.json --escala N --saida leitura_shx.yaml` (propõe
   `circuitos_por_tracinho` e rótulos/alturas dos nós; o agente só confere os avisos). Conferência:
   `levantamento-shx-comparar.py`. TAG A/B/C: 77/77 circuitos. Autoria: sessão Mega Brain (JARVIS), 13/10/2026.
   Grupo com vários circuitos ("3 MLS" sob "N F F F T"): sai dividido ("3: N F | MLS: F F T") quando o t.json traz
   `pos_pt` (C3 atual) e o texto traz `x_car` (leitor SHX atual); o agente confere no recorte (R27.27).
3b. `levantamento-simbolos.py PRANCHA.pdf g.json planta s.json --legenda-clip … --legenda legenda-<projetista>.yaml
   --rascunho nos.yaml`: tipo de cada ponto pela legenda (rotular a legenda UMA vez por projetista pelo `--mosaico`);
   o rascunho propõe tipo/altura de cada nó. Altura por uso (banho, cozinha) = tabela (R27.16).
   Nó sem símbolo de ponto sai em `sem_legenda`: `levantamento-sem-legenda.py s*.json --mosaico … --proposta …`
   agrupa entre as pranchas; o agente rotula UMA vez (`X01: {tipo, altura, assinatura}` no mesmo yaml) (R27.26).
3c. **Cômodos:** `levantamento-comodos.py` (nomes pelo SHX ou texto real + `--simbolos` + `--alturas --projetista X`):
   cômodo de cada nó, conferência altura × uso (`data/alturas-por-uso.yaml`) e `conferir_leitura` (leitura diz X ×
   desenho diz Y). O leitor confere TODO aviso; em espaço integrado decide a regra de uso (R27.33).
3d. **DWG disponível:** `levantamento-dwg-c1.py PRANCHA.dwg --pdf PRANCHA.pdf --camadas … --bbox-blocos` →
   `levantamento-grafo.py … --blocos-como-simbolo --min-m 0` → `levantamento-dwg-nos.py` (fiação pela SETA da chamada
   MULTILEADER; quadro e seção pelo bloco LINK) → `levantamento-dwg-leitura.py` → `levantamento-calcular.py`; ler
   `avisos_leitura`. Exemplo: `data/projects/obra-m/findings/cabos-motor-dwg/` (RELATORIO.md traz os comandos).
4. Leitura do agente (`leitura_X.yaml`, com `tracinhos:` e `simbolos:`): rótulo e altura de cada nó, `circuitos_por_tracinho` (nome por grupo; "-"
   para variante), `extras` só para o que não está desenhado (com nota), `excluir` (alimentador, variante, contorno).
5a. **Acessórios de eletroduto:** `levantamento-acessorios.py g.json leitura.yaml --diam-padrao … --fonte-diam … [--quadro 'REGEX=metalico|tipo' --quadro-padrao … --fonte-quadro …] --saida a.json`
   (receitas do instalador em `data/regras-montagem.yaml`: chegada de teto OU de piso ao QD = curva/condulete sempre; bucha + arruela
   + unidut juntos SÓ em quadro metálico — QD-Tipo não leva; quadro sem tipo informado → `kit_a_confirmar`, fora da lista).
5. `levantamento-calcular.py leitura_X.yaml calc_X.json`: exige **0 divergências** com os tracinhos (ou cada uma
   justificada em `obs`). A saída já está no formato `cabos_*.json`.
5b. **Conferências C8:** `levantamento-conferir-circuitos.py --quadros q*.json --leitura leitura.yaml --completos QLN-…`
   (todo circuito do unifilar aparece na planta em cada instância do quadro; bitola e descrição planta × unifilar) e
   `levantamento-ocupacao.py fiacao.yaml --dn N --fonte-dn …` (nº de condutores × seção → DN mínimo pela tabela do
   fabricante; Ø só com fonte). Divergência de DESCRIÇÃO aponta erro da LEITURA, não do projeto.
Exemplo completo: `data/projects/obra-t/findings/cabos/motor/` (aptos A e B).
Onde as ferramentas ainda não cobrem (subsolo e térreo densos, alimentadores verticais), seguir o método por
agentes: medição vetorial por cor/tracejado na escala conferida, tracinhos lidos em recorte e conferência
obrigatória de 3 trechos.

### Fase 2 — Fronteiras (o council-chief arbitra)
Toda fronteira vertical e entre pavimentos tem UM dono, nomeado explicitamente: trecho horizontal do quadro até o pé
da prumada, prumada até cada andar, descida ao subsolo, andares de transição. Agentes leem os JSON dos vizinhos
antes de acrescentar. (TAG: três trechos ficaram sem dono até o arbitramento — R27.3.)

### Fase 3 — Planilha
`build_cabos.py`: Levantamento + Resumo por Quadro + Consolidado + Especificacoes; conferir que o cálculo em Python
(`consolidado_python.json`) = fórmulas recalculadas pelo Excel; fator de perdas editável (padrão 10%).

### Fase 4 — Entrega
Memorial na pasta de entregas com o nome `Levantamento - Cabos Elétricos - {obra} - Rxx.xlsx` (R54.1); estimativas marcadas por linha (coluna Observações); lista do que ficou estimado
por zona (não trecho a trecho) para o operador decidir se aprofunda.
