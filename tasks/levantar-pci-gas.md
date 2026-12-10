# Levantar PCI, Sprinkler e Gás — hidrantes, alarme, extintores, sinalização, emergência, sprinkler e gás (GLP/GN)

**Task ID:** `levantar-pci-gas`
**Version:** 1.0 — 2026-11-30 (método escrito sobre três obras já rodadas)
**Comando:** `*levantar pci-gas` (via `tasks/levantar.md`)
**Dono técnico:** `@fire-protection-specialist` (a reescrever como referência de frente, no molde do hvac) · **Coordena:**
`@council-chief`
**Origem:** `data/AUDITORIA-AGENTES-TASKS.md` §"O que falta". PCI, sprinkler e gás eram frente própria em Obra U, Obra D e Obra P2, sem método da squad.

**Fluxo:** o comum, em `tasks/levantar.md`: F0 → frentes → conferente às cegas → integrador → página de dúvidas → R+1.
Este arquivo só acrescenta o que é próprio de PCI, sprinkler e gás.

## Para que serve
Levantar, pelo desenho, as quantidades de PCI, sprinkler e gás. Também gera os cartões de análise crítica dos três
sistemas: falta de especificação de bomba, regulador e detector; esquema vertical × planta; classe do laço.

O PCI abrange hidrantes e mangotinhos (SHP), recalque, reserva técnica e casa de bombas, extintores, alarme e detecção
(SDAI), sinalização e iluminação de emergência. Sprinkler: rede e bicos. Gás: central (GLP) ou abrigo de entrada (GN),
rede enterrada, prumadas, abrigos, medidores e cavaletes, ramais e rede interna das unidades.

## Entradas
- `building.yaml` com o modelo vertical da disciplina e o pavimento real de cada folha (o título do Projeto Legal pode estar
  deslocado, R56.4), mais a escala provada de cada folha (R56.3).
- **Qual emissão vale para cada sistema** (pré-executivo × Projeto Legal × executivo): decisão do coordenador, tomada depois
  de uma F0 que compare as emissões. Antes de estimar o "não desenhado", abra todas as emissões (R56.2).
- Memorial do PCI (seções por sistema), com a praça do Corpo de Bombeiros (SC: IN; SP: IT) e o tipo de gás (GLP × GN,
  concessionária).
- Lições: `python3 scripts/licoes.py pacote --fase levantamento --disciplina incendio` e `--disciplina gas`. Regras de gás
  peça a peça: `data/projects/obra-a/levantamento/ppci-gas/LICAO-GAS-001.md` (G1–G18).

## Passos
1. **F0 da disciplina.**
   - Natureza de cada folha (vetor × imagem), escala por cota (vaga PNE, porta), cores da legenda.
   - Duas legendas no mesmo conjunto; folhas copiadas (contam uma vez); pavimentos sem planta própria.
   - Modelo: `obra-u/levantamento/f0-pci/` (`RELATORIO-F0.md`, `RELATORIO-F0B.md`, `fatos.yaml`).
2. **Perguntas de abertura ao operador** (≤ 3, com recomendação), registradas como decisão no BRIEF-PCI:
   - equipamentos: bomba desenhada conta mesmo sem especificação, com a descrição "sem especificação no projeto" e
     confiança C; cilindros e tanque de GLP ficam como exclusão; medidores contam; reguladores de 1º e 2º estágio em linhas
     separadas, com `obs` "a confirmar pelo operador";
   - o que o projeto não desenha (gás das unidades, bicos): estimar com regra escrita, `metodo` "estimado (não desenhado)",
     confiança C, croqui e cartão;
   - medidor de instalação futura e equipamentos da concessionária: espera no total, equipamento listado fora do total;
   - planilha: `Levantamento - Hidrantes, Alarme e Gás - {Obra} - Rxx.xlsx` (R54.1), com o sprinkler como sistema dentro dela.
3. **Frentes e donos.** Uma frente por torre ou par de torres (PCI), uma de subsolo e implantação (rede da garagem, casa de
   bombas, centrais e rede primária de gás), uma de sprinkler e uma de gás das torres. Os cortes valem igual para todas e
   ficam escritos no brief:
   - **SHP e SDAI:** a frente de subsolo conta até o tê ou a curva onde a prumada sai da rede do teto da garagem, inclusive;
     a torre conta dali para cima. Em prédio sem garagem sob a torre, o corte é a saída da casa de máquinas. Cada frente
     mostra o corte com recorte;
   - **gás:** rede primária inteira, da central até a curva do pé de cada prumada, com a frente da implantação; da curva para
     cima, prumadas, abrigos, medidores, cavaletes, ramais e rede interna, com a frente de gás das torres. As frentes de PCI
     das torres não contam gás;
   - **recalque:** conta a frente da torre em cuja planta ele está desenhado (registro, abrigo, tubo até a rede);
   - **PCI das centrais de gás:** conta a folha em que está desenhado, com local "Implantação" (R56.8);
   - **bloco de emergência na cabina do elevador:** não entra (fornecimento do elevador) e vira cartão;
   - **área desenhada em duas folhas:** conta uma vez, pela folha da dona;
   - **elétrica:** o PCI conta o equipamento (bloco, acionador, avisador, central, placas) e a infraestrutura que só a folha
     de PCI desenha; ponto e eletroduto que a ELE já mede não se repetem. A alimentação das bombas sem dono vira cartão.
   Mudança de corte no meio da rodada: `scripts/ordem.py nova … --supera N`. No Obra U, o corte do gás mudou três vezes por
   mensagem.
4. **Contagem e medição** (pelo vetor quando houver; imagem como 2ª leitura):
   - símbolos por assinatura das primitivas e por rótulo; contagem por vista quando o arquivo vem do Revit (o bloco traz o
     nome da vista);
   - tubo pelo eixo. A rede pode vir em meias-faixas ou com as duas bordas (eixo = Σ ÷ 2), e o gás tracejado de traços
     preenchidos conta três vezes se lido pelos lados (R27.46). Ø pela largura e pelo rótulo;
   - conexões peça a peça: todo canto desenhado é curva; derivação é tê; redução onde o Ø muda; válvula com desvio = 4 curvas
     + válvula (G1–G4). Curva do PEX contada por Ø e ângulo (abertura do arco), não rateada pelo comprimento;
   - central e conjunto de manobra na ordem do fluxo, peça a peça (G4–G8); cavalete peça a peça (G14);
   - verticais pelo modelo vertical da disciplina. Isométrico ou esquema calibrado pela régua da arquitetura, não pelo rótulo
     do tubo entre tês;
   - planta prevalece sobre o esquema vertical: o que só o esquema desenha (anel no topo, interligação, retorno) não entra e
     vira cartão (R56.6);
   - cabo do laço de alarme pela topologia do eletroduto desenhado (R56.5): ramal sem saída, 2 passagens; anel ou retorno
     desenhado por outro caminho, 1 passagem; + 0,30 m por dispositivo. Seção adotada e declarada, confiança C. O RELATÓRIO
     diz quantos metros saíram com 2 passagens e quantos com 1;
   - forma de instalação (bainha, proteção mecânica, suporte) só pelo detalhe ou pelo corte, com a prancha citada (R56.10);
   - suportes e luvas não desenhados: por regra declarada, estimado e marcado (G7, R42.2);
   - "espera" no quadro não é rede (R56.11).
5. **Sprinkler:** os bicos contados no desenho, com a metade repetida entre folhas detectada por translação (sem dobra);
   ligação do bico pela topologia (tês + cotovelos). Sem desenho: estimativa pela norma em uma frase ("1 bico a cada
   12 m² de garagem, pelo espaçamento máximo para risco ordinário"), mais cartão.
6. **Contrato** (acréscimos ao comum):
   - `disciplina` ∈ {"PPCI","Sprinkler","Gás"};
   - `sistema` como "Hidrantes", "Alarme e detecção", "Iluminação de emergência", "Casa de bombas", "Sprinkler — bicos",
     "Gás — rede enterrada", "Gás — prumadas", "Gás — medidores e cavaletes", "Gás — rede interna da unidade";
   - `disc` dos cartões ∈ {"PCI","SPK","GAS"};
   - tubos em m por material × Ø; conexões por tipo × Ø; válvulas e equipamentos em un;
   - alarme com `cabos_<frente>.json` (`trechos_fase` = comprimento do cabo, multiplicador 1, R40.8).
7. **Conferente às cegas:**
   - por torre, uma planta de cada tipo (térreo, tipo, garagem) e um setor do sprinkler;
   - no gás, duas unidades e as prumadas (medidores × unidades);
   - checklist de cortes: recalque sem ligação, prumada sem ramal e trecho sem dono são os buracos já achados no Obra U.
8. **Cartões típicos:** bomba sem vazão, altura nem potência; regulador sem modelo nem posição; detector só na legenda;
   classe A sem retorno distinto; esquema vertical × planta; pavimento sem planta no Projeto Legal; gás das unidades não
   desenhado; título ou carimbo de outra torre.
   Ao cliente: "projeto pré-executivo (R00, emissão inicial)" e "Projeto Legal", nunca "PR provisório". Experiência de
   outra obra vira "critério adotado pelo levantamento", sem o nome da obra.

## Portões
- Brief de cada frente com `licoes.py pacote --fase levantamento --disciplina incendio` (PCI e sprinkler) ou
  `--disciplina gas` colado.
- Corte de rede e mudança de fronteira por `scripts/ordem.py` com recibo; `ordem.py conferir` antes de integrar.
- Rasterização e OCR das folhas em imagem, e o Excel da planilha: `scripts/job.py rodar …`. DWG > 50 MB só sob `flock`.
- Planilha: `scripts/sanidade-texto.py PASTA` com 0 ERRO e `scripts/lista-precos-coerentes.py ARQ.xlsx` sem ERRO.
- Dúvidas (reguladores, bombas, estimativa das unidades) na página do operador, conferida por ele; depois disso viram premissa.
- `scripts/portao.py --obra O --revisao Rxx --planilhas PASTA …` antes de copiar para a pasta da obra.

## Implementação de referência (caminhos conferidos em 30/11/2026)
- **Obra U R00 (Projeto Legal + pré-executivo, GLP, 6 torres):** `data/projects/obra-u/levantamento/`.
  - `r00/BRIEF-PCI.md`: decisões do operador, fonte por sistema, cortes 1–10, contrato;
  - `f0-pci/` (abertura F0 e F0-B);
  - frentes `r00/pci-ab`, `pci-cd`, `pci-ef`, `pci-sub`, `spk`, `gas-int`;
  - `r00/conferente-pci/`: `RELATORIO.md`, `conciliacao.json`, `scripts/` (`simbolos_pl.py`, `bicos_pl.py`, `ligacao_bicos.py`,
    `tubos_fs.py`, `tubos_img.py`, `gas_linhas.py`, `imagem_pl.py`).
- **Obra D R00/R01 (Revit, GLP, torre única):** `data/projects/obra-d/levantamento/r00/pci-glp/`.
  - `RELATORIO.md`: método por vista, meias-faixas, isométrico calibrado, curvas por Ø e ângulo, reserva de 10 % por decisão;
  - `itens.json`, `cabos_pci-glp.json`, `duvidas.json`, `mapeamento/`;
  - `scripts/` (`extrair_plantas.py`, `curvas_por_diametro.py`, `iso_grupos.py`, `iso_verticais.py`, `topologia.py`).
- **Obra P2 R00 (GN, concessionária):** `data/projects/construtora-i-obra-p/levantamento-obra-p2/r00/BRIEF-GAS-URB.md` (abrigo de
  entrada, espera do medidor futuro, divisa implantação × torre, abrigo de alvenaria como obra civil) e a frente `r00/gas-urb/`.
- **Obra A (gás peça a peça):** `data/projects/obra-a/levantamento/ppci-gas/` (`LICAO-GAS-001.md`, `itens.json`,
  `aplicar_GAS_R02_*.py`). Obra V: `data/projects/obra-v/levantamento/pci-glp/` e `r01/pci-glp/`.

## Lacunas
- Não há motor de PCI na squad: cada obra mede com os scripts da frente. O que se repetiu nas três obras (contagem por
  assinatura de símbolo, tubo em meias-faixas, curva por Ø e ângulo, laço pela topologia) é candidato a ferramenta (R61.1).
- O agente `fire-protection-specialist` ainda não é referência de frente (veredito "reescrever" da auditoria).
