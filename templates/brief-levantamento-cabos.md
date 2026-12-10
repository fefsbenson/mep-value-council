# BRIEF — Levantamento de cabos por circuito e por trecho · {EMPREENDIMENTO} · uso interno Tecnnika

> Template da task `levantar-cabos`. Referência preenchida: `obra-t/findings/cabos/BRIEF-CABOS.md`.

PRAZO: entregue em até 50 minutos. Completo com estimativas marcadas vale mais que perfeito pela metade.
Responda em português.

## O que o operador quer (palavras dele, resumidas)
1. Para cada QUADRO, cada CIRCUITO que parte dele: quantidade de cabos, quais são fase / neutro / terra (e retorno),
   a bitola e o ENCAMINHAMENTO até os pontos. O mesmo circuito passa por trechos diferentes → medir TRECHO A TRECHO.
   No mesmo trecho vários circuitos podem compartilhar o MESMO TERRA → o terra do trecho conta UMA vez.
2. Distribuição vertical (shafts/prumadas): circuito que sobe/desce entre pavimentos soma o trecho vertical
   (pé-direito × nº de pavimentos atravessados).
3. MULTIPLICAÇÃO: levante UM apartamento de cada tipo e multiplique pela quantidade; idem pavimento-tipo. Não
   levantar unidade por unidade.
4. Alimentadores: de onde parte cada um até o quadro que alimenta (agente próprio).

## Arquivos
- PDFs (vetoriais; texto em traço, sem camada de texto → leitura visual por recorte):
  `<pasta-de-trabalho>/GDL-ELE-EX-0NN-*.pdf`
- Recorte: `pdftoppm -r DPI -png -singlefile -x X*k -y Y*k -W W*k -H H*k ARQ.pdf saida` (k = DPI/72; pontos PDF,
  origem no topo). Visão geral a 25–40 dpi; leitura de tracinhos e "#2,5" a 200–300 dpi.
- Medição vetorial: `pdfplumber` (python3 do sistema) → `page.lines` / `page.curves` / `page.rects` com
  `stroking_color`, `linewidth`, `dash`. Eletroduto de luz e força = AZUL (cheio = laje de teto/parede; tracejado =
  laje de piso/enterrado); ciano = energia essencial; verde/cinza = sistemas (NÃO é cabo elétrico deste levantamento).
  Scripts de referência de medições anteriores (encadeamento de tracejados, filtros por cor):
  `scratchpad/tag/work_M3/*.py`, `scratchpad/tag/work_TER/*.py`. CONFIRA A ESCALA em uma cota da própria prancha
  (plantas de pavimento 1:50 → 1 pt = 0,01764 m; apartamentos 011–017 1:25 → 1 pt = 0,00882 m).
- Quadros e circuitos (lidos dos unifilares, com polos e corrente de cada circuito):
  `data/projects/obra-t/findings/quadros/bom_023A.json`, `bom_023B.json`,
  `bom_024A.json`, `bom_024B.json` (campo `circuitos` / `componentes`). Repo: `~/meu-projeto/`.

## Convenções do projeto (lidas na prancha 012)
- "FIAÇÃO COM SECÇÃO NÃO INDICADA SERÁ DE #1,5mm²". Bitola escrita no trecho (#2,5, #4, #6, #10…) prevalece.
- Legenda: "ELETRODUTO C/4 FIOS: NEUTRO, FASE, RETORNO E TERRA respectivamente" — os tracinhos sobre o eletroduto
  indicam os condutores daquele trecho; conte-os. Circuito identificado pelo número junto à fiação.
- "CHICOTE SOBRE O FORRO DE GESSO — ISOLAÇÃO 0,6/1kV" → marque esses trechos com `especificacao: "chicote_0,6/1kV"`.
- PÉ-DIREITO REAL (regra do operador, R27.7): piso a piso do CORTE ESQUEMÁTICO da prancha (nunca valor padrão).
  H_teto = piso a piso − ~0,12 m (eletroduto dentro da laje). Distribuição pelo TETO: vertical = H_teto − altura do ponto
  (pé-direito 2,70, tomada a 1,20 → desce 1,50). Pelo PISO: sobe a altura do ponto. QD: da laje/piso até a caixa.
  Caixa atravessada fora do plano do eletroduto: desce e sobe. Alturas pela tabela "POSICIONAMENTO DOS INTERRUPTORES E
  TOMADAS / ALTURA DOS DEMAIS PONTOS" da prancha.
- Entregue por circuito o campo `pontos_verticais` = [{ponto, altura, distribuicao teto|piso, vertical_m, condutores}]
  com TODOS os pontos (conferidos contra os símbolos da planta). A folga vai no fator de perdas, não nos trechos.
- Concilie: rota única do cabo (sem multiplicar por condutor) × eletroduto levantado da mesma unidade (R27.8).

## Saída (OBRIGATÓRIA) — `data/projects/obra-t/findings/cabos/cabos_{GRUPO}.json`
Lista de linhas no formato da planilha do operador (uma linha por circuito, por local; trechos explícitos):
```json
[{"grupo": "APT-B", "prancha": "012", "local": "Apartamento tipo B", "repeticoes": 133,
  "origem": "QD-TIPO-1", "circ": "3", "descricao": "Tomadas cozinha", "tipo": "Circuito",
  "especificacao": "circuito_450/750V",            # ou "chicote_0,6/1kV" / "alimentador_0,6/1kV"
  "n_fases": 1, "fase_mm2": 2.5, "neutro_mm2": 2.5, "terra_mm2": 2.5, "retorno_mm2": 1.5,
  "trechos_fase":   [2.5, 3.0, 2.7],               # m (por condutor de fase; o total multiplica por n_fases)
  "trechos_neutro": [2.5, 3.0, 2.7],               # m (onde o neutro desse circuito passa)
  "trechos_terra":  [2.5, 3.0],                    # m (SÓ onde o terra é deste circuito; trecho com terra
                                                   #    compartilhado: atribua a UM circuito e cite em obs)
  "trechos_retorno": [3.1, 2.4],                   # m por condutor de retorno (cada retorno é uma lista à parte
                                                   #    se houver mais de um: use "retornos": [[..],[..]])
  "obs": "terra do trecho QD→caixa 3 compartilhado com circ. 2; ESTIMATIVA de descida",
  "evidencia": "tracinhos lidos a 250 dpi; escala conferida na cota 3,45 m"}]
```
Regras: FATO × ESTIMATIVA (marque em `obs`); bitola não lida = 1,5 (nota da prancha) e diga; circuito sem
desenho de trajeto (só no unifilar) → estime e marque. Ao final, CONFIRA: para 3 trechos quaisquer, a soma de
condutores atribuídos aos circuitos = tracinhos desenhados. Responda com resumo < 300 palavras: circuitos
levantados, total de metros por bitola/função (já com repetições), estimativas e dúvidas.
