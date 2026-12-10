# Levantar Hidráulica — Tubos, Peças, Conexões e Prumadas

**Task ID:** `levantar-hidraulica`
**Version:** 1.0 — 2026-10-14
**Comando:** `*levantar-hidraulica`
**Origem:** operador (13/10/2026): "depois virá a hidráulica — acho que é até mais complicada que a elétrica"; "a
dificuldade é imaginar o isométrico a partir da planta e as conexões, tem muita malícia".

**Fluxo e papéis:** o mesmo da elétrica, `workflows/wf-levantamento.yaml` (operador decide · coordenador abre, divide,
confere e consolida · agentes leem · motor calcula). Briefs: `templates/brief-agente-levantamento.md`.

## Princípios (além dos da elétrica)
1. **A lista do projetista é REFERÊNCIA, nunca fonte.** Nenhum número sai de "lista − planta"; campo de diagnóstico que
   compara com a lista nunca entra em total. Regra tirada da própria lista (kit, adaptador por peça) sai com
   `validavel: false` contra essa lista — bater com ela não prova nada (R27.29).
2. **Ajuste numa amostra, teste cego nas outras.** Parâmetro mudado olhando a prancha de teste tira dela o papel de
   teste: registrar e validar numa prancha que ninguém olhou (térreo, reservatório) (R27.28).
3. **Mais de 50 % inferido não entra em total** — vai para `nao_medido_inferido`, com valor e razão (R27.31).
4. **Um dono por trecho:** coluna entre pavimentos = H5; tudo dentro do pavimento (inclusive coluna → hidrômetros) = H1.
5. **Conexões pela LÓGICA DE COMPRA do operador (Categoria 32, aula HID-007):** base × registro bruto, kit de ponta por
   aparelho, conjunto do hidrômetro, transição PVC→PEX pelo material a jusante, "toda peça desenhada se conta". Em Revit,
   a família do modelo é o FATO e a peça comprada sai da lógica aplicada sobre ela (R32.8).

## Ferramentas (venv `python`)
| Passo | Script | O que dá |
|---|---|---|
| Gabarito | `hidraulica-lista.py --pasta "<pasta HID>" --saida lista.json` | lista do AltoQi por prancha (última `_Rnn`; bainha marcada `conta_em_dobro`) |
| H1 | `hidraulica-tubos.py planta PRANCHA.pdf --saida T.json --projetista X --png` | tubo por sistema × material × Ø (camada do CAD; Ø pelo rótulo paralelo; herança pelo grafo; sem rótulo: regra tronco/ramal) |
| H2 | `hidraulica-tubos.py vertical` (peças × alturas) e `isometrico` (detalhes × ocorrências) | vertical por duas vias independentes |
| H6 | `data/hidraulica-regras-material.yaml` | bainha = monocamada; adaptadores etc. com fonte |
| Placar | `hidraulica-tubos.py placar … --lista lista.json --prancha …` | motor × lista por material × Ø; lista os sistemas fora do placar |
| H3/H4 | `hidraulica-pecas.py` (config por projetista) | peças pela camada + código; registros/hidrômetros pela legenda (biblioteca por projetista); kit de ponta `data/kit-ponta-hidraulica.yaml`; tês pela topologia + símbolo |
| Esgoto | `hidraulica-esgoto.py PRANCHA.pdf --sistema ES --camada … --cor … --centro …-CEN --rotulos … --saida E.json --png` | contorno duplo → linha de centro; Ø pela distância entre as paredes; coerência com os rótulos (sem lista) |
| Esgoto H3 | `hidraulica-esgoto-conexoes.py E.json PRANCHA.pdf --saida C.json --png` | joelho 45/90, junção/tê, redução pela topologia da linha de centro; CS/RS pela FORMA (rótulo só dá o nome) — tudo INFERIDO, sem gabarito |
| H5 | `hidraulica-prumada.py` modo `planta` (AltoQi) ou `esquema` (EVA/EVI/EVE) | colunas por sistema × Ø × torre; `quadro_colunas`; `nao_medido_inferido` |

Configs: `data/hidraulica-sistemas.yaml` (camadas por sistema e projetista), `data/hidraulica-alturas-pecas.yaml`
(altura por peça com fonte por detalhe e exceções, ex.: TLR/MLR pela descida do forro, chuveiro alimentado pelo teto).

## Fluxo
1. **F0 — Convenções:** legenda (sistemas, materiais, símbolos), notas (PEX com bainha, soldável × roscável), cota do
   tubo (piso/teto) por sistema, detalhes/isométricos e esquemas verticais disponíveis. Pedir DWG.
2. **F0.5 — Modelo do edifício:** `building.yaml` (níveis, pavimentos, multiplicadores, torres idênticas com fonte).
3. **F1 — Motor por prancha:** lista (se houver) → H1 → H2 (as duas vias) → H3/H4 → H5. Ajustar na amostra; rodar as
   demais sem mudança e o teste cego.
4. **F2 — Conferência:** placar por item; detalhes × ocorrências na planta; o conferente refaz de forma independente
   o que for crítico (extrator da lista, tabela de alturas).
5. **F3 — Consolidação e entrega:** como na elétrica (formato premium, sem citar ferramentas ao cliente, R6.11).

## Estado medido (14/10/2026)
- **Obra A (AltoQi), tipo A/B/C:** água fria 92,5–93,3 % da lista nas três (térreos cegos 92–93 %; coberturas 101–102 %; reservatórios 66–71 %, cortes não medidos) (PEX ø20 90–96 %, ø25 99–105 %; PVC ø25 81–94 %; ponta de peça sempre ramal ø20).
  Subida = cota − nível do tubo (0,10 m, lido no detalhe); descida do forro medida no isométrico × ocorrências. Desvio
  no ø20 (−10/−17/−12 m) declarado, sem fechar pela lista: curva do PEX, descida a menos em B/C, saídas do distribuidor. Peças/registros/hidrômetros 10/10 no tipo e nos térreos cegos; prumada AF ø50
  A 34,4 · B 17,2 · C 34,4 m, AL ø85 22,6 m/torre.
- **Obra P2 (sem lista):** AF horizontal 34,6 m/apto; 11 pontos/apto; prumada 1.132,7 m/torre medidos + 418,8 inferidos
  à parte. Esgoto (ES/EG) pela linha de centro: 0202 ES 33,4 m · EG 23,0 m por pavimento; EE/VE não validados.
- **Abertos:** PVC do shaft (conexões emendadas no isométrico sombreado), registro ABNT × industrial no reservatório,
  conexões do esgoto sem gabarito (Obra P2 0202: 12 joelhos 45 ø40, 8 junções 45, CS/RS 8/8 pela forma), vertical da cobertura e do reservatório (só nos cortes), material do tronco do térreo sem rótulo.
