# Projetar Provisória — Instalação elétrica provisória de canteiro de obras (implantação, demanda, rede enterrada e quadros)

**Task ID:** `projetar-provisoria`
**Version:** 1.1 — 2026-11-30 (a lista de material PROV-08 passa a ser padrão da entrega; entrega salva na pasta da obra)
**Comando:** `*projetar-provisoria`
**Status:** PADRÃO DE ENTREGA. Estabilizado no Obra U (Construtora C) em 5 revisões internas, emitido ao cliente como R00.
Operador, sobre a estrutura e o desenho: *"o jeito que você fez aí ficou bom"*; as correções dele viraram regras (Categoria 60).
**Coordena:** `@council-chief` · **Lições:** Categoria 60 (R60.1–R60.18), R8.1 (prancha só por agente isolado), R43.11
(demanda no limite: parar e levar ao operador) · **Checklist:** seção «Instalação provisória de canteiro» no checklist
operacional de `data/lessons-learned.md`
**Implementação de referência:** `data/projects/obra-u/provisoria/f1-implantacao/` (scripts) + `provisoria/F0-*.md`,
`provisoria/F1-implantacao-demanda.md` (memorial gerado) e emissão `f1-implantacao/R05/` (R00 do cliente)

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Projeto da instalação elétrica provisória de um canteiro: fontes, quadros, demanda, rede enterrada, iluminação, aterramento e unifilares |
| **responsible_executor** | @council-chief (premissas, portões, conferência) + agente isolado para ler as pranchas do canteiro (R8.1) |
| **execution_type** | `Agent` (leitura e decisão de engenharia) + scripts do projeto (cálculo e desenho pelo CADCraft, `scripts/eletrica_cad.py`) |
| **input** | projeto de canteiro (fases, locação de gruas, vivência) · cronograma das torres · poste/entrada existente · premissas do operador · respostas do gerente de obra |
| **output** | PROV-01 implantação 1:500 · PROV-02 ampliações 1:250 · PROV-03 estrutura (blocos) · PROV-04 unifilares dos quadros gerais · PROV-05 unifilares dos QDT · PROV-06 quadros de carga, quadro de demanda e seccionamento · PROV-07 trechos e levantamento · **PROV-08 lista de material por etapa de compra** (DXF, PDF, PNG) · PDF único (8 folhas, a lista por último) · planilha (lista de material na 1ª aba, trechos, circuitos) · memorial (md) · `state.json` · cópia da entrega na pasta da obra |
| **orquestração** | portões com o operador: F0 premissas → F1 estrutura (diagrama de blocos) → F2–F4 cálculo e desenho → F5 emissão. Cada portão: arquivo + mensagem com o que mudou, números-chave e dúvidas |

## Regra-mãe

1. **Reusar a referência.** Copiar `obra-u/provisoria/f1-implantacao/` para a obra nova e trocar os dados (posições,
   torres, gruas, etapas, cargas). Um `calc.json` alimenta as folhas, a planilha e o memorial: nada digitado duas vezes.
2. **Estrutura padrão do operador (R60.2)** e **cargas padrão (R60.4)** até a ficha do equipamento chegar.
3. **Todo equipamento desenhado tem trecho até o quadro de origem, e todo quadro tem trecho de entrada (R60.3)**: `assert`
   em `implantacao.py`.
4. **Demanda pelo critério do operador (R60.5):** carga instalada × FD por quadro; soma das demandas × FS no conjunto.
   Previsão não é demanda. No limite da fonte: parar e levar ao operador (R43.11).
5. **Norma em toda decisão** (NBR 5410: Tab. 37, 40, 45, 58; 6.2.3.8.1 alumínio; 6.2.7 queda; 5.1.3.2.2 DR; seccionamento TN).
6. **Emissão ao cliente (R60.1, R60.10, R60.12):** carimbo com a revisão do cliente (1ª = R00) e a contagem interna no json e na
   pasta; sem jargão interno; carimbo neutro até o operador mandar assinar.
7. **A lista de material completa é parte da entrega (R60.14–R60.16):** última folha do PDF único (PROV-08) e primeira aba da
   planilha, por etapa de compra, com especificação de compra e quantidade; o pessoal da obra compra direto por ela.

## Fases, entradas, saídas e critério de pronto

| Fase | Entrada | Saída | Pronto quando |
|---|---|---|---|
| **F0 Leitura e premissas** | pasta do cliente (somente leitura) | `F0-leitura-canteiro.md` (agente isolado), `F0-brainstorm.md` (premissas P1–Pn com as palavras do operador), `base_fase2.json` (`extrai_base.py`), `feicoes_base.json` (torres, divisa, vias, áreas, postes) | calibração px/m declarada com erro; premissas confirmadas pelo operador; lista ao gerente enviada (gruas, cremalheiras, rebaixamento, poste existente, stand, DWG, norte) (R60.13) |
| **F1 Estrutura** | F0 | PROV-03 (diagrama de blocos: fontes, QGBT/QGC, tronco, QDD, QDT, gruas, reservas, gerador) | operador aprova a estrutura antes do desenho da planta |
| **F2 Implantação e demanda** | F1 + feições | `calculo.py` (cargas, FD, FS, tabelas Al/Cu) + `implantacao.py` (posições, grafo de valas, circuitos, dimensionamento, falta, quadro de demanda) → `calc.json` | Ib ≤ In ≤ Iz; queda ≤ limites; seccionamento verificado; quadro de demanda por etapa; asserts verdes |
| **F3 Rede enterrada** | F2 | trechos T-xx, caixas CP-xx, dutos, levantamento (no `calc.json`) | CP nas derivações, curvas e a cada 40 m; um PEAD por cabo; agrupamento só com circuitos que coexistem; numeração pelo caminhamento (R60.7) |
| **F4 Folhas** | `calc.json` | `folhas.py` (+ `simbolos.py`, `unifilar.py`, `diagrama.py`, `desenhar_r02.py`) → PROV-01..07 | 0 texto sobreposto (`conferir_textos.py`); 0 falha de rótulo; recortes de cada ampliação olhados (R60.9, R60.11) |
| **F5 Emissão** | F4 | PDF único (montado pela `folhas.py`, lista de material por último), `planilha.py` → xlsx, `relatorio.py` → memorial, `state.json`, cópia na pasta da obra (`PROJETO PROVISÓRIA Rxx/` ao lado da `BASE/`, R60.18) | conferências de entrega abaixo, todas verdes |

## Critérios de cálculo (referência Obra U; validar a cada obra)

| Item | Critério |
|---|---|
| Demanda de cada quadro | carga instalada × FD. QDT: cremalheira 1,0 (maior motor) + robôs 0,25 + solda 0,6 + iluminação 1,0 (≈ 0,5); grua 1,0; quadro de previsão (stand) 0,7 com o alimentador para a previsão; rebaixamento 1,0 |
| Demanda no trafo | soma das demandas dos quadros × FS do conjunto (0,5 no Obra U); sensibilidade ±0,05 e conferência pela utilização média por atividade na mensagem |
| Tronco e subtronco | 1,2 × utilização média do conjunto a jusante (cremalheira 40 %, grua 60 %, 2 kVA por pavimento ativo, solda 40 %/10 %) e pico ≤ 1,3 × In; escolhidos juntos pelo menor volume de alumínio com a queda acumulada |
| Queda | QDD ≤ 3 %, QDD do fim ≤ 4,5 %, QDT ≤ 5 %, gruas ≤ 5 %, total ≤ 7 % e terminal ≤ 4 % (6.2.7) |
| Cabos | quadruplex Al + PE Cu no duto com trafo próprio (R60.6); cobre nos ramais de entrada, na iluminação e nas bombas pequenas |
| Seccionamento | falta fase-PE no fim de cada circuito (Z do trafo + laço); não atua → magnético ajustável 5 × In ou DR (R60.8) |
| Cargas padrão | cremalheira 40 kVA; robô de pavimento 63 A Steck (11 kVA inst.); robô de solda 63 A Steck (20 kVA); grua pela frota; gerador de previsão 250 kVA (R60.4) |

## Folhas (padrão)

| Folha | Conteúdo |
|---|---|
| PROV-01 (A1 1:500) | implantação geral: fontes, gerador (previsão), quadros com haste, gruas (só mastro), cremalheiras, robôs de solda, postes, trechos T-xx, CPs, travessias, hastes do tapume; legenda, notas, ATENÇÃO, demanda (resumo), rede, índice |
| PROV-02 (A1 1:250) | ampliações das áreas densas, cada trecho com os circuitos («T-07 · AL-05») |
| PROV-03 (A3) | estrutura de distribuição (blocos) com ramal de entrada e espera do gerador |
| PROV-04 (A1) | unifilares dos quadros gerais (QGBT com as duas entradas intertravadas, QDD, QGC) |
| PROV-05 (A1) | unifilares dos QDT (ids iguais aos da planta: CR-x, R1..Rn, RS-x, IL-x) |
| PROV-06 (A1) | quadros de carga, quadro de demanda (FD × FS por etapa), critério e seccionamento |
| PROV-07 (A1) | tabela de trechos, tabela de circuitos (trechos na ordem) e robôs de pavimento |
| PROV-08 (A1) | **lista de material completa, por etapa de compra** (etapa 1 · etapa 2 · total): 1 cabos · 2 rede enterrada · 3 quadros montados · 4 componentes dos quadros (não somar com o 3) · 5 tomadas, emendas e terminais · 6 iluminação · 7 aterramento · 8 robôs · 9 diversos; notas (perdas, etapas, Icc de cada quadro, alumínio, o que fica fora) |

## Ferramenta (na implementação de referência)

| Arquivo | Papel | O que muda numa obra nova |
|---|---|---|
| `extrai_base.py` | base vetorial do PDF do canteiro (PyMuPDF) | caminho da prancha |
| `feicoes_base.json` | feições lidas pelo agente isolado | tudo (nova leitura) |
| `projeto-provisoria.json` | obra, cliente, base, calibração, `revisao` (cliente), `revisao_interna`, identidade do carimbo | dados da obra |
| `calculo.py` | REF (cargas), ROBOS, FA/FB, FD_Q, FS_CONJUNTO, vivência, tabelas Al/Cu, dimensionamento | cargas, robôs por torre, vivência |
| `implantacao.py` | POS, CREM, GRUAS, ETAPA2, NOS/TRECHOS (valas), circuitos, DV, QDT, falta, demanda, rede, levantamento → `calc.json` | posições, valas, circuitos, etapas, gerador |
| `simbolos.py`, `diagrama.py`, `unifilar.py` | símbolos, blocos e unifilar (com a entrada de gerador intertravada) | nada |
| `desenhar_r02.py` | PROV-03 (blocos) e PROV-06 (quadros de carga e demanda) | nomes de blocos |
| `folhas.py` | PROV-01, 02, 04, 05, 07, 08 (`tabela_material`, com quebra na célula), ampliações (`ZONAS`), notas, travas de emissão, PDF único | zonas, notas, posições de rótulos fixos |
| `material.py` | lista de material por grupo e etapa (cabos, dutos, vala, quadros, disjuntores com Icu pela corrente de curto, DPS, DR, tomadas, terminais, iluminação, aterramento, robôs); trava: cabos = levantamento | especificações de padrão da obra (robôs, postes, refletores) |
| `conferir_textos.py` · `planilha.py` · `relatorio.py` | conferência de sobreposição · xlsx · memorial | cabeçalho e textos do memorial |

Rodar: `python3 implantacao.py && python3 material.py && python3 folhas.py R0x && python3 conferir_textos.py R0x &&
python3 planilha.py R0x && python3 relatorio.py` (a `folhas.py` já monta o PDF único com as 8 folhas). Depois, copiar PDF único,
planilha e `DXF/` para a pasta da obra e conferir o md5.

## Conferências de entrega (todas verdes antes de enviar)

- [ ] `implantacao.py` sem erro (asserts: trechos de todo equipamento, dimensionamento)
- [ ] `conferir_textos.py`: 0 sobreposição em todas as folhas; `folhas.py`: 0 falha de rótulo
- [ ] Recorte de cada ampliação olhado (trecho chegando ao equipamento sem cruzar símbolo; rótulos legíveis)
- [ ] Números refeitos à mão: um circuito de cremalheira, o tronco e o ramal de entrada
- [ ] Carimbo em todas as páginas: revisão do cliente (1ª = R00), RT, registro, logotipo (`pdftotext` + `get_images`)
- [ ] Nenhum termo interno nas folhas (trava da `folhas.py`) e nenhuma revisão fora do carimbo
- [ ] PDF único com as 8 folhas, a PROV-08 (lista de material) por último; planilha (lista na 1ª aba) e memorial do mesmo `calc.json`
- [ ] Lista de material: cabos = levantamento (trava); contagens de disjuntores, DPS e terminais refeitas à mão; recorte da PROV-08 olhado
- [ ] Cópia na pasta da obra (subpasta ao lado da `BASE/`), md5 igual
- [ ] `state.json`: revisão interna × revisão do cliente, entregáveis, pendências

## Pendências típicas ao cliente

Fichas das gruas e cremalheiras (e tipo de partida: direta → curva D); rebaixamento (existe? onde? quanto?); poste
existente (trafo próprio? disjuntor geral? circuitos atuais); chuveiros da vivência (elétricos não cabem num 75 kVA); tapume
metálico; área do gerador; DWG e norte; ART (registrada no CREA do estado da obra).
