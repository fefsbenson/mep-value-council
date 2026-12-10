# Levantar — fluxo comum de todo levantamento de quantitativos (todas as disciplinas)

**Task ID:** `levantar`
**Version:** 1.0 — 2026-11-30 (reestruturação 4.2; fusão 1 de `data/AUDITORIA-AGENTES-TASKS.md`)
**Comando:** `*levantar <disciplina>` (os nomes antigos `*levantar-eletrica`, `*levantar-cabos`, `*levantar-hidraulica` e
`*levantar-hvac` continuam valendo)
**Coordena:** `@council-chief` · **Lê:** um agente por frente · **Decide:** o operador
**Fluxo e papéis:** `workflows/wf-levantamento.yaml` (operador decide · coordenador abre, divide, confere e consolida · agentes
leem · ferramenta calcula). Molde de brief: `templates/brief-agente-levantamento.md`.
**Absorve:** a antiga task de levantamento elétrico completo (v1.0, Obra M, arquivada fora do pacote). As Fases 0–4 dela são este fluxo; o que era só da elétrica
(cabos por trecho, memorial de cabos, nome R54.1 das planilhas elétricas) está em `tasks/levantar-cabos.md`. O arquivo antigo
está em `archive/` desde 30/11/2026.

## Para que serve
É o que as cinco obras recentes (Obra U, Obra P2, Obra D, Obra A, Obra V) rodaram copiando BRIEF-COMUM e BRIEF-INTEGRADOR
de uma obra para a outra. Aqui fica a parte que não muda: abertura, frentes com contrato, conferente às cegas, integrador
com verificador, página de dúvidas do operador e rodadas R+1. A disciplina entra pelo método dela:

| Disciplina | Método (chamado por esta task) | Lições para o brief da frente |
|---|---|---|
| Elétrica, telecom, SPDA, luminotécnico | `tasks/levantar-cabos.md` | `--disciplina eletrica` · `spda` · `luminotecnico` |
| Água fria e quente, esgoto, pluvial, piscinas, irrigação | `tasks/levantar-hidraulica.md` | `--disciplina hidraulica` · `esgoto` |
| Climatização (HVAC) | `tasks/levantar-hvac.md` | `--disciplina climatizacao` |
| PCI, sprinkler e gás | `tasks/levantar-pci-gas.md` | `--disciplina incendio` · `gas` |
| Viário e implantação (redes externas) | `tasks/levantar-viario.md` | `--disciplina urbana` |

Depois desta task vêm `precificar-levantamento`, `montar-eap`, `relatar-analise-levantamento` e `revisar-levantamento`.

## Entradas
- Pasta do projeto do cliente (cópia local só leitura, ex.: `$MVC_BIBLIOTECA/projetos/<obra>/…`) e o
  inventário de pranchas (código, revisão, formato, título, responsável).
- Decisões de escopo do operador (disciplinas, executivo × pré-executivo, organização das planilhas, local e zona).
- Bases de planilha do cliente (ex.: bases Construtora C) e o integrador da obra anterior do mesmo cliente, só leitura.
- Lista do projetista e levantamento antigo: REFERÊNCIA para auditar o nosso número, nunca fonte (R58.2, R27.20).
- Lições: `data/licoes-nucleo.md` + `python3 scripts/licoes.py pacote --fase levantamento --disciplina D --max 25`.

## Passos

### F0 — Abertura por disciplina (coordenador + um agente de reconhecimento por disciplina) · GATE do operador
1. Um agente por disciplina com brief no molde `obra-u/levantamento/BRIEF-F0.md`: não levanta quantidade; entrega
   `f0-<disc>/RELATORIO-F0.md` + `fatos.yaml`, com folha e citação literal em cada linha, e grava `PROGRESSO.md` a cada etapa.
2. O que a abertura prova:
   - disciplina pelo título e pela legenda, não pela pasta nem pelo carimbo (R31.1);
   - folhas copiadas e títulos deslocados (R56.4);
   - escala provada por cota ou par de rótulos, nunca pelo carimbo (R39.1, R56.3);
   - texto real × SHX × imagem; DWG/Revit (R33.1–R33.4);
   - revisões vigentes × superadas; unidade-tipo × ocorrências (R31.2);
   - pendências documentais a pedir ao cliente (unifilar, quadro de cargas, cortes).
3. O coordenador monta o `building.yaml`:
   - pavimentos, níveis e modelo vertical por disciplina e prédio (R33.6);
   - multiplicador de cada prancha e convenções para o omitido;
   - decisões da abertura (D1…) e a tabela de fronteiras, cada trecho com UM dono (R27.3).
4. Perguntas de abertura que mudam o plano: no máximo 3, com recomendação (wf-levantamento F0). O operador valida o
   `building.yaml` e as fronteiras antes de lançar frente.
5. O coordenador escreve o `BRIEF-COMUM.md` da rodada com as seções fixas abaixo e um `BRIEF-<DISC>.md` por disciplina, que só
   acrescenta o próprio da disciplina (modelo: `obra-u/levantamento/r00/BRIEF-PCI.md`). As seções fixas:
   - LEIA PRIMEIRO, Decisões do operador, Fontes (só leitura);
   - Regra de dono (tabela frente × folhas × o que é seu), Regras inegociáveis, Contrato de saída;
   - Fronteiras acertadas durante a rodada.

### F1 — Frentes por torre × disciplina (agentes em paralelo; cada um só escreve na sua pasta)
1. Divisão: tipo de maior multiplicador = frente própria; torres parecidas não se copiam (cada uma pelo próprio desenho; a
   comparação é conferência); lotes de até ~7 frentes (R33.10); frente curta, agente novo, brief de uma página (R59.9, R61.3).
2. Cada brief leva colada a saída de `licoes.py pacote --fase levantamento --disciplina D` da disciplina da frente.
3. **Regras inegociáveis** (iguais nas três obras):
   - prevalece o desenho; o agente lê e o script calcula, sem conta de cabeça e nunca "lista − planta" (R27.9);
   - toda quantidade com prancha, `mult`, `qtd` de UMA repetição, método, confiança e evidência;
   - duas leituras independentes sempre que der (DWG × PDF, bloco × símbolo, medido × cota); diferença > 5 % = explicar ou
     pendência;
   - FATO × INFERÊNCIA separados; nome de bloco ou camada é rótulo, não prova (R23.6);
   - "Nx" não multiplica linha já desenhada (R27.49); tubo desenhado duas vezes conta uma (R27.40);
   - mais de 50 % inferido não entra no total (R27.31); o que existe e não está desenhado entra estimado e marcado (R42.2);
   - o projeto como está: otimização é pista de reengenharia no RELATORIO, nunca quantidade (R42.1);
   - se o número não fecha, PARE e diga.
4. **Máquina:**
   - conversão ODA e indexação do `ler-dwg` só sob `flock /tmp/<obra>-dwg.lock` (Linux e Mac; no Windows, uma conversão por vez);
   - Python pesado com `nice -n 10`, uma folha por vez, com `ps` antes;
   - imagem de prancha só em recorte (R8.1);
   - job longo é do coordenador, por `scripts/job.py` (R57.4).
5. **Contrato de saída** (`<frente>/`):
   - `itens.json`: `disciplina, sistema, local, [torres], zona, prancha, folha_titulo, mult, item, unid, qtd, metodo, confianca,
     ref_qtd, ref_fonte, dif_pct, lista_qtd, lista_dif_pct, explicacao, evidencia, obs`. Valores de `metodo`: medido |
     contado | medido+vertical estimada | inferido (topologia) | adotado (regra) | estimado (não desenhado) | lista (não
     conferida). Valores de `confianca`: A | B | C. Tubo e eletroduto em m;
   - `cabos_<frente>.json` + `sobras.json` + `quadros.json` nas elétricas (contrato em `levantar-cabos.md`; R40.8);
   - `analise_critica.json`: cartões ao cliente com constatação citada, onde, impacto, `efeito.classe` (bloqueia |
     imprecisao | confirmacao | sem_efeito), entrega pedida ao projetista e foto limpa em `figuras/` (R42.9, R58.5);
   - `duvidas.json`: perguntas ao operador com opções, recomendação, premissa vigente, impacto em m/un/R$ e foto. O
     levantamento não para por dúvida (R44.9: esgote o desenho antes);
   - `RELATORIO.md`: método; FATO × ESTIMADO por classe (meta < 5 %); 2ª leitura; conferência entre torres; pistas de
     reengenharia; o que ficou fora;
   - `PROGRESSO.md`: registrar ANTES de regerar (R31.7);
   - `mapeamento/*.png`: o medido sobre a prancha, interno (R56.12).
6. **Fronteira nova durante a rodada:** vira ordem numerada (`scripts/ordem.py nova --obra O --para FRENTE --assunto A
   [--supera N]`). A frente aplica só a vigente e grava o recibo; a mensagem leva só o número e o caminho (R56.1, R42.13).
   Toda ordem também entra na seção "Fronteiras acertadas" do BRIEF-COMUM.

### F2 — Conferente às cegas (agente que NÃO leu o bloco)
1. Conta antes de olhar: grava `work/cega_*.json` com hora ANTES de abrir qualquer `itens.json` (modelo
   `obra-u/levantamento/r00/conferente-pci/`).
2. Amostra:
   - as plantas de maior multiplicador e ≥ 10 % dos trechos e pontos de cada frente;
   - a recontagem às cegas da entrega: `python3 scripts/recontagem-amostra.py PASTA_PLANILHAS SAIDA` (3 sorteados por
     disciplina + 5 de maior valor por planilha, R59.1). O conferente recebe só o `amostra_cega.json`, sem quantidade; o
     `gabarito.json` fica com o coordenador.
3. Duas leituras por amostra (vetor × imagem); conciliação item a item em `conciliacao.json` (dentro de 5 % ou com causa);
   checklist das fronteiras e regras únicas do brief (buraco, sobreposição, trecho sem dono).
4. Divergência de contagem se resolve no desenho entre os dois. Achado que muda conceito sobe ao operador (R33.5, R31.3).
   Correções vão para o lote único do fim das frentes (R57.6), por ordem com recibo.

### F3 — Integrador (coordenador ou agente integrador; YAML + verificador + Excel = Python)
1. Congela as frentes ("frente congelada") e grava `md5-entradas-Rxx.txt` (R31.7). `scripts/ordem.py conferir --obra O`
   tem de sair 0.
2. Gera o `obra-integracao-rNN.yaml` com a obra, os caminhos, as frentes × arquivo × seção, as regras de local e zona e a
   limpeza de texto ao cliente (R33.8).
3. Integra:
   - bases do cliente que a squad já conhece: `scripts/levantamento-integrar-bases.py --config OBRA.yaml --saida PASTA
     --rev Rxx`. Ele chama o `planilha-base-preencher.py`, que não sobrescreve, e para se não gerar (R31.18);
   - organização nova: integrador da obra a partir dos de referência (`integrar_r00.py` + `verificar_r00.py` do Obra U e do
     Obra D).
4. Regras da integração:
   - dedup entre frentes pela dona, casada por chave de conteúdo, nunca por índice (R31.8, R31.13);
   - decisões do coordenador aplicadas de forma uniforme, cada uma com assert e registro;
   - dúvida não vira premissa nova;
   - consolidada com uma linha por descrição e unidade única (R31.21, R33.7, R44.1);
   - multiplicador à vista, com nota na célula (R57.11).
5. Verifica:
   - `scripts/levantamento-verificar-bases.py --config OBRA.yaml --pasta PASTA --rev Rxx` (ou o `verificar_*.py` da obra),
     com Σ(qtd × mult) de entrada = Σ de saída por descrição × local, menos as retiradas declaradas;
   - nenhuma linha sem local ou zona; consolidada = soma das abas;
   - itens × cabos reconciliados por (bitola, função) (R31.17);
   - nenhum token proibido nem "None", "nan", "{" ou "}" no texto ao cliente.
6. Excel = Python (R27.6). Abrir e gravar pelo Excel é job longo (`scripts/job.py rodar … -- powershell.exe …`), e
   arquivo aberto no Excel não se sobrescreve (R21.5).
7. Guarda de índices: `tasks/guardar-indices-levantamento.md` (R37.14). Todo alerta sai corrigido ou explicado.
8. Gera `duvidas_consolidadas.json`: uma dúvida por assunto, fundida entre frentes (R33.11, R44.10), com a premissa que a
   planilha integrada contém.

### F4 — Página de dúvidas e decisões do operador
1. Triagem em `DECISOES-DUVIDAS.yaml`, chave = id original da dúvida. Destinos:
   - `operador`: vai para a página (escopo, especificação, verba);
   - `premissa`: a frente já adota e escreve;
   - `cartao`: pergunta ao projetista, vai para a análise crítica;
   - `decidida`: regra já gravada no brief.
2. A página junta, por assunto: foto, contexto citado, opções, recomendação, premissa vigente e impacto em m e R$. Ela
   guarda as respostas no db (modelos: `obra-u/…/r00/duvidas/montar_pagina.py`, `construtora-i-obra-p/…/r00/duvidas/`).
   Antes de publicar: `python3 scripts/pagina-validacao-conferir.py index.html PASTA_IMAGENS` com 0 problema.
3. Registro legível em `DECISOES-PENDENTES.md` (pergunta · recomendação · impacto · "se ninguém responder"), no formato do
   Obra P2. Decisão aplicada vira premissa, nunca "validado" no texto ao cliente (R57.3).

### F5 — Rodada R+1
1. A resposta do operador ("R:" sob cada item, ou o db da página) é aplicada por script idempotente com backup.
2. Cada rodada gera:
   - nova revisão, com a anterior em `Revisões anteriores/`;
   - seção "O que mudou" no RELATORIO;
   - comparativo R × R+1 provado.

   Decisão que só renomeia material não muda quantidade: provar por Ø e pela soma geral (R31.14).
3. Aula do operador numa prancha vira regra escrita + teste contra a contagem dele, aplicada às demais com conferência (R37.3).
   Revisão de projeto do cliente: `tasks/revisar-levantamento.md`.

## Portões
- **Brief de frente:** lições coladas (`licoes.py pacote --fase levantamento --disciplina D`); fronteira e regra única
  escritas antes de lançar (R56.1, R31.5).
- **Ordem com recibo:** toda instrução que muda fronteira entre frentes, quantidade ou preço passa por `scripts/ordem.py`; o
  integrador roda `ordem.py conferir` antes de integrar.
- **Job longo** (Excel, OCR, render, rasterização): `scripts/job.py rodar --obra O --nome N --dono D --timeout S -- CMD`; o
  dono marca `recebido`; `job.py estado` sem ERRO a cada retomada.
- **Planilhas:**
  - `python3 scripts/sanidade-texto.py PASTA [--termos "Obra X|Cliente Y"]` com 0 ERRO;
  - `python3 scripts/lista-precos-coerentes.py ARQ.xlsx` em cada planilha, sem ERRO e com os avisos G e H justificados.
- **Página de dúvidas:** `pagina-validacao-conferir.py` com 0 problema, e conferida pelo operador antes de virar premissa.
- **Antes de copiar para a pasta da obra:** `python3 scripts/portao.py --obra O --revisao Rxx --planilhas PASTA [--crivo …]
  [--pagina … --imagens …] [--recontagem …]`. Ele roda texto, preço, crivo, página e recontagem e grava o selo em
  `data/projects/<obra>/portao/<rev>.json`. Sem selo aprovado, nada sai.
- Entrega ao cliente sem ferramenta, frente, operador, código de regra nem nome de outra obra (R6.11, R31.22). PDF só pela
  skill `mvc-relatorio-tecnico` (R13.1).

## Implementação de referência (caminhos conferidos em 30/11/2026)
- **Obra U R00** (`data/projects/obra-u/`):
  - abertura: `levantamento/BRIEF-F0.md`, `levantamento/f0-eletrica|f0-hidro|f0-lum|f0-pci|f0-cli/`,
    `levantamento/PENDENCIAS-ABERTURA.md`, `building.yaml`;
  - frentes: `levantamento/r00/BRIEF-COMUM.md` e `BRIEF-PCI.md`;
  - conferente: `levantamento/r00/conferente-pci/` (`conciliacao.json`);
  - integrador: `levantamento/r00/integracao/` (`BRIEF-INTEGRADOR.md`, `obra-integracao-r00.yaml`, `integrar_r00.py`,
    `verificar_r00.py`);
  - dúvidas: `levantamento/r00/DECISOES-DUVIDAS.yaml` e `levantamento/r00/duvidas/` (`montar_pagina.py`, `pagina/`).
- **Obra P2 R00** (`data/projects/construtora-i-obra-p/levantamento-obra-p2/`): `r00/BRIEF-COMUM.md` (campo `torres`, 8 torres iguais),
  `DECISOES-PENDENTES.md`, `DECISOES-DUVIDAS.yaml`, `r00/duvidas/`.
- **Obra D R00** (`data/projects/obra-d/levantamento/r00/`): `BRIEF-COMUM.md` (análise crítica junto com o
  levantamento), `integracao/` (`integrar_r00.py`, `preparar_bases.py`, `verificar_r00.py`), `CHECKPOINT-R00.md`.
- **Obra M** (origem da antiga elétrica completa): `data/projects/obra-m/PROCESSO-LEVANTAMENTO-ORCAMENTO.md` e
  `levantamento/integracao/`.
- **Scripts da squad:** `scripts/levantamento-integrar-bases.py`, `levantamento-verificar-bases.py`,
  `planilha-base-preencher.py`, `recontagem-amostra.py`, `pagina-validacao-conferir.py`, `sanidade-texto.py`,
  `lista-precos-coerentes.py`, `portao.py`, `job.py`, `ordem.py`, `estado.py`, `licoes.py`.
