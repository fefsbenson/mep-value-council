# Cotar Climatização — Pacote de cotação de obra pequena (instalador · distribuidor · cliente)

**Task ID:** `cotar-climatizacao`
**Version:** 1.0 — 2026-10-21
**Comando:** `*cotar-climatizacao`
**Status:** PADRÃO DE ENTREGA. Operador, sobre o escopo do Obra G: *"Ficou excelente."* Depois, sobre o conjunto:
*"absorva esse conhecimento de todas essas entregas… e transforme no nosso padrão de entrega."*
**Dono técnico:** `@hvac-specialist` · **Coordena:** `@council-chief` · **Lições:** Categoria 35 (R35.1–R35.15) e 34.

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Pacote para cotar a climatização de reforma ou obra residencial pequena (split, multi-split, mini-VRF) sem visita |
| **responsible_executor** | @council-chief (abertura, documentos, conferência) + @hvac-specialist (critério técnico) + agentes de pesquisa |
| **execution_type** | `Agent` + geradores Python da implementação de referência (ReportLab, pymupdf, openpyxl) |
| **input** | projeto executivo (folha de AC, layout, forro, elétrica, hidráulica) · croqui do operador sobre o projeto · fotos do local · decisões do operador (F0) |
| **output** | **A** escopo de instalação por unidade (PDF + croqui A3 + planilha) · **B** lista de equipamentos por marca (PDF + planilha) · **C** estudo de decisão para o cliente, quando houver escolha dele (PDF) · **D** ficha técnica para o instalador depois da escolha do equipamento (PDF) · `state.json` |
| **implementação de referência** | `data/projects/reforma-cliente-a-2703/reports/climatizacao/` (LEIA-ME com o papel de cada módulo); insumos em `$MVC_BIBLIOTECA/projetos/gran-alpha-2703-2603-climatizacao/` |

## Regra-mãe

1. **Reusar a implementação de referência, nunca começar da folha em branco (R21.1).** Copiar `reports/climatizacao/`
   para a obra nova e trocar dados: `geo.py`, `cfg_condensadora.json`, `equip_data.py` e os textos que citam a obra.
2. **Um documento por público.** O instalador recebe o escopo; o distribuidor, a lista de equipamentos; o cliente, o
   estudo. Nada de um entra no outro: preço de instalação não vai ao cliente, decisão do cliente não vai ao instalador.
   Operador: *"são duas coisas separadas… não confunda."*
3. **Orçar sem visita.** O escopo tem de bastar: croqui com rotas numeradas e metragem, fotos com a posição de cada vista,
   quantitativos e premissas. A visita é opcional.

## Ferramentas

| Peça | Papel |
|---|---|
| `scripts/empresa_r_base.py` | design Empresa R (navy + ouro), cabeçalho, rodapé, `Sec`, `tabela`, `callout`, estilos. Logo em `data/brand/` (sem logo o build para). Para emitir na marca configurada, usar a skill `mvc-relatorio-tecnico` (R13.1) |
| `rl_base.py` (por obra) | 3 linhas: põe `scripts/` no `sys.path` e importa `empresa_r_base` |
| `data/hvac-multisplit-marcas.yaml` | conferência de compatibilidade, regras de troca, condensadoras, evaporadoras e o que NÃO existe por marca, splits avulsos, mini-VRF, lacunas (out/2026) |
| `data/hvac-referencia.md` §4.11 e §9 | multi-split, R-32 em multi, adega, armadilhas 17–20 |
| `data/precos-hvac-referencia.yaml` | `multi_split_reforma_residencial_sp`, `climatizador_adega_dedicado`, `instalacao_split_referencias` |
| Ambiente | `python` (pymupdf, reportlab, pdfplumber, openpyxl, pycel). Instalar com `uv pip install --python …` (o venv não tem pip) |

## Fluxo

### F0 — Abertura com o operador (perguntar; nunca assumir)
1. Quais folhas e revisões valem por unidade; **o que é croqui do operador e o que é traço do arquiteto que não vale**
   (Obra G: tracejado preto = frigorígena e roxo = dreno do operador; verde e rosa do arquiteto, descartados).
2. Quem fornece o equipamento (Empresa R fornece, instalador só instala?) e as etapas (1ª infra frigorígena e dreno;
   2ª equipamentos, testes e comissionamento).
3. Itens com **preço destacado** e o que entra neles (Obra G: adega = evaporadora + rede + dreno só daquele ponto).
4. Unidades parecidas: o que muda entre elas (2603 = 2703 sem a adega; no nicho, home office).
5. Sistema pretendido e alternativa a consultar com o fornecedor (multi-split; perguntar se executa VRF e o que acha).
6. Emissor (Empresa R, a empresa ou Empresa P), destinatários e pasta de entrega.
7. Fotos disponíveis e de onde cada uma foi tirada.
8. Que decisões são do cliente (viram o estudo **C**) e não do instalador.

### F1 — Ler o projeto (agente isolado, R8.1)
Folha de AC, layout (nomes e **áreas dos ambientes**, que a conferência de R-32 usa), forro e cortes (pé-direito e
rebaixo), elétrica (ponto de força da condensadora), hidráulica (drenos prontos, ralo do nicho). Anotar **literalmente**
o que o projeto diz de cada equipamento (Obra G: só "climatizador adega", sem tipo) — R35.12.

### F2 — Geometria: `geo.py` é a fonte única (R35.4)
Rotas do croqui do operador digitalizadas e ortogonalizadas nas coordenadas da folha; escala; verticais por tipo de
evaporadora (subida ao entreforro, descida no shaft, trecho no nicho, sobra de 0,5 m); drenos só os do operador, com
destino; drenos prontos só com conexão. **Todo número com metro**, em documento, planilha, lista de equipamentos ou brief
de pesquisa, sai daqui; texto que cita número por extenso leva `assert` contra o `geo.py`.

### F3 — Equipamento de referência e conferências, ANTES de qualquer documento
1. Rodar a `conferencia` de `hvac-multisplit-marcas.yaml` para a condensadora de referência e gravar em
   `cfg_condensadora.json`, com a página do manual.
2. **R-32: carga do sistema × menor ambiente servido** pela tabela do manual (R35.1). Ambiente que não passa vira aviso
   no escopo e, se for decisão do cliente, entra no estudo.
3. Elétrica: MCA, disjuntor e cabo contra o ponto existente → item de "Confira antes de enviar".
4. Pesquisa só do que falta ou está velho na base (briefs com a tabela atual do `geo.py`, retorno em arquivo, sem
   sub-agentes aninhados — R35.15). **Nenhum documento sai com frente de pesquisa aberta que sustenta a recomendação**
   (R35.2).

### F4 — Croqui A3, fichas e esquema vertical
Base vetorial da folha de layout, esmaecida, alinhada à folha de AC por translação; traços do arquiteto que não valem
**removidos**, não só ressalvados; rotas do operador redesenhadas e numeradas (L1…, D-…), com metragem; shaft, nicho,
ponto de força, ralo, painel; setas numeradas das fotos (Anexo C). Fichas por circuito (Anexo B: rota destacada, demais em
cinza). Esquema vertical testado isolado até não haver colisão de texto antes de entrar no documento (R35.8).

### F5 — Documento A: escopo de instalação (um por unidade)
Esqueleto de `escopo.py`: **1** Objeto e premissas (o que está incluído; premissas para orçar sem visita; anexos) ·
**2** A obra · **3** Equipamentos (fornecimento do contratante) e execução em duas etapas · **4** 1ª etapa (rede frigorígena
por circuito e Ø, isolamento, cabos de interligação, drenos — só os do croqui, caixas de passagem, infraestrutura de
painel, aberturas e fixações, teste de estanqueidade com registro) · **5** 2ª etapa (equipamentos, vácuo, carga, testes,
comissionamento) · **6** Interfaces com a obra (quem faz o quê) · **7** Item destacado (quando houver) · **8**
Quantitativos de referência (medição final pelo executado) · **9** Consulta técnica (VRF: executa? recomenda? ordem de
grandeza) · **10** Formato da proposta (material × mão de obra, por etapa, item destacado à parte) · **11** Critérios de
aceite · Anexos A croqui A3, B rotas por circuito, C fotos. Gerado do dado da unidade; **varrer a unidade B atrás de termos
exclusivos da A** (L5, EV-05, adega) — R35.6.

### F6 — Planilha de cotação do instalador
Material e mão de obra em colunas separadas, 1ª e 2ª etapa, item destacado em bloco próprio com subtotal, preço unitário
em amarelo, totais por fórmula. **Teste:** preencher preços fictícios numa cópia e conferir os totais com avaliador
independente (pycel), inclusive o subtotal do item destacado.

### F7 — Documento B: lista de equipamentos por marca (para o distribuidor)
Um documento para todas as unidades, com quantidade por unidade (o distribuidor cota junto). Esqueleto de `equip.py`:
capa com o veredito por marca e unidade · **1** o que o projeto pede, condições que valem para qualquer marca, regras de
troca, multi × mini-VRF · **2** matriz por unidade, agrupada em MULTI-SPLIT / MINI-VRF / SEM OPÇÃO · **3** um bloco por
marca (`KeepTogether`): itens com código e quantidade por unidade, alternativas fora da soma, conferência (combinação em %,
linhas, maior linha), notas · **4** marcas que não atendem e outras marcas · **5** o que pedimos na cotação · anexo de
limites. Vereditos: *Atende* · *Atende com N trocas* · *Só com X à parte* · *Não atende*. Código sem fonte A vai com
"confirmar"; código inferido pela série, marcado; desconhecido, "a indicar"; data da pesquisa na capa (R35.7).
Planilha: aba Resumo com totais ligados por fórmula a cada aba, uma aba por marca, preço em amarelo, Qtd × preço,
alternativas fora da soma, aba "Outra marca", células sem HTML (`limpa()`).

### F8 — Documento C: estudo de decisão para o cliente (quando a escolha é dele)
Esqueleto de `estudo_adega.py`: **1** O que está previsto hoje — o que o projeto diz, citado, e o que **nós** decidimos,
escrito como nosso e com o porquê (R35.12) · **2** Como funciona na prática · **3** O que define a escolha · **4**
Alternativas lado a lado, com faixa de preço ancorada (operador > base de preços > pesquisa) e composta (equipamento +
instalação); item adicional a um sistema que já será instalado não se precifica como sistema isolado (R35.14) · **5**
Dimensionamento, se aplicável · **6** Nossa recomendação · **7** Perguntas para você · Fontes. Entra só o que muda a
decisão do cliente; limitação técnica marginal fica com o operador, no chat (R35.13).

### F8b — Documento D: ficha técnica para o instalador (depois da escolha do equipamento)
Quando a marca e os códigos fecham, gerar a ficha do instalador (`ficha_lg.py`): bitolas por circuito saídas do `geo.py`,
conexão na condensadora (adaptador quando a evaporadora tem gás maior que a porta), dimensões e peso, abertura no forro e
pernos da cassete, afastamentos, dreno (subida máxima da bomba), cabos, limites, carga adicional e procedimentos do
fabricante (brasagem, flange, torque, estanqueidade, vácuo), com recortes das figuras do manual e uma seção "pontos a
confirmar". Ler a página/ficha oficial de **cada** código: fluido, ciclo e geração cruzados com a condensadora (R35.16).

### F9 — Validar e entregar
1. Texto (pdfplumber): resíduo de código, chave sem preencher, palavra sem acento, termo da outra unidade, número que não
   bate com o `geo.py`.
2. Imagem, página por página: capa, tabelas, rodapé, bloco partido, página quase vazia, texto escuro sobre fundo escuro
   (R35.8, R18.22).
3. Copiar para a pasta da obra (`03 - Climatização/Fornecedores - cotação/`, `Fornecedores - equipamentos/`,
   `Cliente - …/`). **Conteúdo mudou depois de salvo → revisão nova**; arquivo bloqueado pelo leitor do Windows →
   revisão nova e aviso (R35.3). Nunca `rm`.
4. Código na pasta do projeto na squad, insumos no kit da biblioteca, `state.json` atualizado.
5. Resposta ao operador com **"Confira antes de enviar"**: ponto de força, áreas de R-32, códigos a confirmar, limites de
   linha no limite, decisões em aberto.

## Acceptance Criteria
- [ ] F0 respondido pelo operador; traços que não valem identificados e removidos do croqui
- [ ] Metragens só do `geo.py`; textos com número por extenso travados por `assert`
- [ ] Conferência de compatibilidade e de R-32 (sistema × menor ambiente) feitas antes da 1ª emissão
- [ ] Nenhuma frente de pesquisa aberta sustentando recomendação no momento da emissão
- [ ] Escopo por unidade sem resíduo da outra; planilha testada com preços fictícios
- [ ] Lista por marca com veredito, trocas destacadas, "confirmar" e "a indicar" onde cabe, data da pesquisa
- [ ] Estudo ao cliente separado, com autoria das decisões correta e preços ancorados
- [ ] Fluido, ciclo e geração de cada código conferidos na página/ficha oficial contra a condensadora
- [ ] Conferência por texto e por imagem limpa; revisão nova para conteúdo novo
