# Levantar Viário — redes enterradas da implantação no viário (hidráulica e gás)

**Task ID:** `levantar-viario`
**Version:** 1.0 — 2026-11-30 (método escrito sobre o motor 1.8.0 de 14/10/2026 e as rodadas R01–R05 do Obra P2 e do Obra A)
**Comando:** `*levantar viario` (via `tasks/levantar.md`)
**Coordena:** `@council-chief` · **Dono técnico:** o motor (`scripts/levantar_viario.py` e família) + o operador, que marca
**Origem:** operador, 14/10/2026. "É tudo que é viário, que faz cruzamento no viário, nas ruas… sempre do viário até a caixa
do prédio, a primeira caixa." O motor está desde a 1.8.0 (CHANGELOG, seção [1.8.0]), sem task.

**Fluxo:** o comum (`tasks/levantar.md`). A diferença é o passo de marcação: o motor marca no PDF o que entendeu, o operador
valida, e só depois se mede (`data/regras-viario.yaml` → `fluxo`).

## Para que serve
Levantar, de cada prancha de implantação, o tubo enterrado que corre no viário (vias e estacionamento) ou o cruza, mais a
ligação do viário até a PRIMEIRA caixa de cada prédio, anexo ou casa. A saída é a planilha no padrão do operador, o
mapeamento por folha e o caderno de dúvidas.

Escopo fixado pelo operador (`data/regras-viario.yaml` → `escopo`, cada regra com a frase de origem):
- **entra:** hidráulica (esgoto, gordura, pluvial, água fria, recalque, incêndio) e gás; da torneira de jardim, só o cruzamento;
- **fica fora:** jardim, inclusive o junto à fachada das torres. No gás, o jardim das fachadas não é tirado;
- **fica fora:** interno de prédio ou anexo, depois da 1ª caixa;
- **fica fora:** trecho público (o ramal para na divisa), caixas, PV e conexões além da luva, e a elétrica;
- **material:** só material; PVC enterrado é sempre série R.

A infraestrutura urbana (subadutora, estação elevatória, recalque externo) não passa por este motor: é frente própria,
pelo desenho (modelo `construtora-i-obra-p/levantamento-obra-p2/r00/BRIEF-GAS-URB.md`).

## Entradas
- PDFs vetoriais das pranchas de implantação (HID, GAS) + a prancha de arquitetura/paisagismo com as camadas de vagas, eixo
  de rua, guias e prédios; o DWG, quando houver (2ª leitura e trechos de caixa a caixa).
- Raiz de dados da obra (fora do git para os PDFs): configs, `areas_operador/`, `saida/`, `medicao/`, `render/` e `log/`.
  Hoje é `data/projects/construtora-i-obra-p/viario/`, ou outra por `--dados` / `MEP_VIARIO_DADOS` (`scripts/dados.py`).
- Config por prancha (`cfg_uma/<obra>_<disc>.yaml`):
  - `escala`, `fecho` e `cresce_m`;
  - camadas de `vagas`, `eixos`, `guias` e `predios_linha`;
  - por sistema: camadas, cores, caixas, `material_padrao` e `rotulos_aceitos`.
  Partir da config de obra parecida: `cfg_vila_flora.yaml` (casas), `cfg_uma/obraa_HID.yaml` e `obraa_GAS.yaml` (torres).
- Planilha-modelo do operador (molde do `viario-planilha.py`) e o catálogo `data/viario-descricoes.yaml`.
- Lições: `python3 scripts/licoes.py pacote --fase levantamento --disciplina urbana`. As do viário são R27.37–R27.54:
  - R27.37: a área cresce até a guia, nunca através do prédio;
  - R27.41: outra prancha se alinha pelas vagas;
  - R27.42 e R27.44: portaria sem vaga e projeção da cobertura;
  - R27.46: o gás tracejado lido pelos lados conta três vezes;
  - R27.48: direção do texto na página girada;
  - R27.52: o DWG confere o PDF com as mesmas regras;
  - R27.53: o que não fechou vira pergunta com imagem;
  - R27.54: drenagem trecho a trecho, de caixa a caixa.

## Passos
1. **Config e régua.** Escrever as configs da obra. Antes de confiar no motor, rodar a régua:
   `bash scripts/regressao-viario.sh RAIZ`. Ela roda o Obra F às cegas contra o tracejado do operador; o esperado está
   em `regua_vila_flora_esperado.json` (cobertura 56,8 %, precisão 90,8 %, tolerância de 2 p.p.). Saída 1 = o motor
   regrediu: PARAR.
2. **Motor + marcação.**
   - `bash scripts/rodar-viario.sh RAIZ` roda todas as pranchas de `cfg_uma/lista.txt`, 3 em paralelo, com log por prancha;
   - para uma prancha só: `levantar_viario.py CONFIG.yaml --dados RAIZ` e `marcar.py saida/NOME --dados RAIZ`;
   - a marcação gera `saida/NOME_MARCADO.pdf` e `render/NOME_MARCADO.png`: contorno laranja = área do viário; vermelho
     tracejado = VIÁRIO; azul tracejado = LIGAÇÃO até a 1ª caixa.
3. **Operador valida a marcação** (portão; nada se mede antes). O viário que o motor não pegou (portaria, rotatória) o
   operador desenha em roxo no PDF. `areas_operador.py PDF_MARCADO ESCALA SAIDA.json` grava essas áreas em metros e o motor
   as soma à máscara. Cada correção vira regra em `data/regras-viario.yaml`, com a origem.
4. **Medição pelo eixo.** `viario-medir-eixo.py saida/X.json cfg_uma/X.yaml medicao/X.json [--sistemas …] [--aceita
   SISTEMA=REGEX] [--recusa …] [--raio-herda N]`.
   - Cada ponto (0,25 m) leva um corte transversal: eixo × borda × linha simples, porque esgoto e pluvial vêm com as duas
     bordas e saíam ×2 a ×3.
   - Ø e material por trecho: rótulo → vizinho de mesmo Ø → camada → único na prancha → largura entre bordas.
   - Os argumentos por prancha ficam num `medir.sh` da obra (modelo: `construtora-i-obra-p/viario/medir.sh`).
5. **Esgoto, gordura e pluvial de caixa a caixa pelo DWG**, quando houver. `viario-trechos-dwg.py DXF saida/X.json CONFIG
   medicao/X_trechos.json`: uma bitola por interligação entre caixas; linha de caixa (BL, PV, CEG) não é tubo; eixo tracejado
   somado inteiro.
   2ª leitura da rede inteira: `viario-conferir-dwg.py DXF saida/X.json CONFIG SAIDA`, depois medida com as mesmas regras
   (R27.52).
6. **Planilha.** `viario-planilha.py data/projects/<obra>/viario/planilha-<obra>-Rxx.yaml [--resumo medicao/resumo-…json]`.
   - A config da revisão lista: pranchas × medição, `exclusoes` (caixa + motivo, cada uma com a resposta do operador),
     `marcacoes` do operador, `modelo` e `saida`;
   - a planilha sai idêntica ao modelo: MENU, considerações e exclusões, levantamento por folha e escopo, consolidada e
     lista mestra;
   - ela também grava o `mapa` (cada ponto medido com a linha da planilha);
   - nome usado no Obra A: `Levantamento - Hidráulica e Gás - Implantação (Viário) - {Obra} - Rxx.xlsx`.
7. **Mapeamento e dúvidas.**
   - `viario-mapa.py medicao/mapa-<obra>-Rxx.json PASTA`: PDF por folha, com a legenda das linhas e cada trecho pintado com
     a linha da planilha. O que saiu do levantamento não aparece;
   - `viario-duvidas.py medicao/mapa-<obra>-Rxx.json PASTA [--manuais duvidas-<obra>-Rxx.yaml]`: caderno HTML com recorte,
     o que está na planilha e opções. Tipos: recuo das torres, trecho sem rótulo, trecho fora da planilha, perguntas manuais;
   - "a conferir" escondido na legenda não sai (operador, 14/10: "a gente não pode ter dúvida").
8. **Rodada R+1.** A resposta do operador entra no YAML da próxima revisão: `exclusoes` com o motivo literal, ou `marcacoes`
   lidas por um script da obra a partir das anotações dele no mapeamento (modelos `marcacoes-obra-p2-R05.py` e
   `gas-obraa-R05.py`). Gerar Rxx+1 com o cabeçalho "o que mudou" no YAML e o `resumo-planilha-<obra>-Rxx.json` para o
   comparativo.

## Portões
- **Régua antes de medir:** `regressao-viario.sh` com saída 0. A regressão geral da squad (`scripts/regressao.sh`) também
  roda o caso do viário quando os PDFs do Obra F estão no disco.
- **Marcação validada pelo operador** antes da medição, e caderno de dúvidas respondido antes da entrega: é a página de
  dúvidas deste método.
- **Job longo** (motor das pranchas em paralelo, render, Excel): `scripts/job.py rodar --obra O --nome viario-Rxx --dono
  coordenador -- bash scripts/rodar-viario.sh RAIZ`.
- **Ordem com recibo** (`scripts/ordem.py`) quando a resposta muda a divisa viário × prédio, ou a fronteira com a frente
  que levanta o interno de anexo e a infraestrutura urbana.
- **Planilha:** `scripts/sanidade-texto.py PASTA` com 0 ERRO e `scripts/lista-precos-coerentes.py ARQ.xlsx` sem ERRO. Uma
  descrição tem uma unidade (barra × m) em toda a entrega.
- `scripts/portao.py --obra O --revisao Rxx --planilhas PASTA …` antes de copiar para a pasta da obra.
- Brief de qualquer agente que mexa no viário com `licoes.py pacote --fase levantamento --disciplina urbana` colado.

## Implementação de referência (caminhos conferidos em 30/11/2026)
- **Motor** (`scripts/`):
  - motor e marcação: `levantar_viario.py`, `viario.py` (lib), `mascara.py`, `dados.py`, `marcar.py`, `areas_operador.py`;
  - régua: `regua_vila_flora.py`, `regressao-viario.sh`, `rodar-viario.sh`;
  - medição e saída: `viario-medir-eixo.py`, `viario-trechos-dwg.py`, `viario-conferir-dwg.py`, `viario-planilha.py`,
    `viario-mapa.py`, `viario-duvidas.py`;
  - regras e catálogo: `data/regras-viario.yaml`, `data/viario-descricoes.yaml`.
- **Uso** (`data/projects/construtora-i-obra-p/viario/`):
  - configs: `cfg_uma/` (obraa_HID, obraa_GAS, obraa_ELE, obrap2_IMA, obrap2_IME, obrap2_GAS, obrap2_ELE, `lista.txt`);
  - régua: `cfg_vila_flora.yaml`, `modelo-vila-flora/`, `regua_vila_flora_esperado.json`;
  - viário do operador e medição: `areas_operador/`, `medir.sh`, `medicao/`;
  - revisões: `planilha-obraa*.yaml` e `planilha-obrap2*.yaml` (R00–R05, com o histórico no cabeçalho);
  - dúvidas e marcações: `duvidas-obraa*.yaml`, `marcacoes-operador/`, `marcacoes-obra-p2-R05.py`, `gas-obraa-R05.py`,
    `exclusoes-obrap2-R04.json`.

## Lacunas
- A régua cobre 56,8 % do tracejado do Obra F: o coletor entre fileiras de casas (690 m) fica de fora por decisão do
  operador (resposta 10). A régua não foi rodada nesta escrita.
- `levantar_viario.py` e `marcar.py` não têm `--help`: o uso está na docstring.
- A raiz de dados ainda mora na pasta do Obra P2, também para o Obra A. Uma obra nova deve ter a raiz própria
  (`data/projects/<obra>/viario/`), apontada por `--dados`.
