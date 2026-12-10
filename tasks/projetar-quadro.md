# Projetar Quadro para o Fabricante (diagramas + documento de fabricação)

**Task ID:** `projetar-quadro`
**Version:** 1.0 — 2026-10-14
**Comando:** `*projetar-quadro`
**Padrão-ouro:** Obra N, miolo do quadro dos elevadores (TNK-202610-073). Operador: *"mais uma vez você me
surpreendeu… isso aqui é um padrão nosso para a gente fazer tudo parecido com esse."*

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Projeto de quadro elétrico (novo ou miolo de retrofit) pronto para o fabricante montar e a obra só ligar |
| **responsible_executor** | @council-chief (decisões técnicas com o operador, desenhos, documento) |
| **execution_type** | `Agent` + motor de desenho (`scripts/diagramas_eletricos.py`) + gerador (`scripts/quadro-fabricante-pdf.py`) |
| **input** | proposta ganha ou escopo · fotos e croqui da vistoria · decisões do operador (disjuntores, cabos, alimentações, o que fica e o que sai) |
| **output** | rascunho interativo validado (Artifact) · desenhos SVG/PNG (unifilar, ligação, frontal e lateral em escala) · render 3D ilustrativo · PDF Tecnnika para o fabricante · registro no `state.json` |
| **implementação de referência** | `data/projects/obra-n/reports/retrofit-quadro-elevadores/projeto-miolo/` (`desenhos.py`, `meta.py`, `miolo-fabricante-contrato.html`, `projeto-miolo.html`, `figuras/`, `higgsfield/`) |

## Ferramentas

| Peça | Papel |
|---|---|
| `scripts/diagramas_eletricos.py` | motor de desenho: `Folha` (cabeçalho + carimbo + `salvar` 400 dpi), primitivas `T L R C E` em mm, símbolos `disjuntor` (× + lâmina + polos) e DR (elipse), componentes em escala `mccb`, `modular` (dj, ddr, sdm, sst, res), `canaleta`, `barramento`, `bornes`, cotas `cota_h`/`cota_v`. `configurar(codigo, rev, pasta)` define carimbo e saída |
| `desenhos.py` (por projeto) | copia o do padrão-ouro e troca dados e posições: `unifilar()`, `ligacao()`, `frontal()` com o dicionário `LAY` de posições em mm da placa, `lateral()` |
| `scripts/quadro-fabricante-pdf.py PASTA` | importa o gerador OFICIAL da skill `relatorio-tecnico-pdf` (nunca cópia, R18.19), aplica `PASTA/meta.py`, gera em duas passadas, valida (tokens, glifos, margem, órfão, ocupação por página) e grava `conferir-paginas.png`. Sai 1 se houver erro |
| venv da skill | `~/.claude/skills/relatorio-tecnico-pdf/.venv` (tem `cairosvg`); rodar os dois scripts com esse Python |
| Higgsfield (`gpt_image_2_5`, high, 2k) | render 3D e capa, com o recorte da placa da vista frontal como `image_references` |

## Fluxo

### F0 — Insumos e leitura (antes de perguntar)
1. Ler a proposta ganha (escopo prometido ao cliente) e o parecer anterior, se houver.
2. **Abrir as fotos que já estão na pasta antes de perguntar qualquer coisa do quadro** (R28.1).
3. Desenhar mentalmente o esquema atual a partir do croqui do operador: alimentações, o que cada dispositivo protege, o
   que está errado (polos × condutores, DR sem função, bitola × disjuntor).

### F1 — Decisões técnicas com o operador (GATE 1)
Fechar, um a um, com conta na mão:
- **Escopo físico:** quadro novo ou só o miolo; medida da placa; entrada e saída dos cabos.
- **Proteção de cada circuito:** `Ib ≤ In ≤ Iz` com o método e o agrupamento reais (R28.4); capacidade de interrupção na
  tensão real.
- **Neutro:** se os circuitos são entre fases, o DR de 2 polos dispensa neutro (R28.2). Nunca religar N e PE depois do
  ponto de separação; barramento N de reserva só isolado e etiquetado (R28.3).
- **DR:** onde a NBR 5410 (5.1.3.2.2) e o laudo exigem; equipamento fixo de comando, em regra, sem DR.
- **Supervisão e medição:** um relé trifásico e um medidor por circuito supervisionado; medidor de 3 fios quando não há
  neutro (R28.5); versão certa do relé pela tensão (R28.7).
- **Interface:** o que vem pronto de fábrica e o que se liga em campo (R28.8).

### F2 — Rascunho interativo para validação (GATE 2)
Publicar uma página (Artifact) com unifilar, esquema de ligação, ocupação da placa em escala, lista de materiais,
decisões e pendências. Modelo: `projeto-miolo.html` do padrão-ouro. Atualizar no mesmo link a cada resposta. O documento
formal só começa com o "aprovado" do operador.

### F3 — Desenhos (motor)
1. Copiar `desenhos.py` do padrão-ouro para `reports/<frente>/projeto-<quadro>/`, chamar `configurar()` com o código novo.
2. Dimensões de componentes **de catálogo verificado** (largura × altura × profundidade); onde não há dado, envelope
   declarado e "o montador confirma".
3. Rodar, olhar cada folha por imagem e corrigir sobreposição de texto, rótulo fora do quadro e traço que cruza
   rótulo (R28.9). Uma folha por desenho: 1/4 unifilar, 2/4 ligação, 3/4 frontal 1:4, 4/4 lateral 1:4.

### F4 — Render 3D e capa (Higgsfield)
Recortar a placa da vista frontal, subir com `media_upload` + PUT + `media_confirm` e gerar: (a) render 3/4 em fundo
navy, 4:3; (b) capa vertical 3:4 do quadro instalado, espaço escuro embaixo. Escolher a variante mais fiel ao arranjo.
No documento, o render é **imagem ilustrativa** e a vista frontal é a referência (R28.12).

### F5 — Documento do fabricante
1. `meta.py` (copiar do padrão-ouro): código TNK novo, capa com `bg_image`, `bg_alpha_top` 0,55.
2. `contrato.html` com as 11 seções do padrão-ouro: objeto do fornecimento (fornece / não fornece) · dados de projeto ·
   unifilar e quadro de circuitos · ligação do relé e do medidor (réguas e lógica do contato) · arranjo físico (frontal,
   lateral, render, gabarito de fixação) · lista de materiais com referências verificadas · fiação e etiquetas ·
   configuração e ajustes · ensaios de rotina (NBR IEC 61439-1) e entrega · interface com a obra · condições.
3. `quadro-fabricante-pdf.py PASTA` até validação OK **e sem aviso de ocupação** (R28.10); olhar a capa e as folhas dos
   desenhos em 80 dpi.

### F6 — Entrega
Copiar PDF e figuras para `…/<obra>/Fabricante - <quadro>/` na pasta do operador, registrar decisões e pendências no
`state.json`, e listar ao operador o que falta antes de enviar (gabarito de fixação, confirmações da conservadora etc.).

## Regras

Categoria 28 de `data/lessons-learned.md` (R28.1–R28.13), mais R6.11 (sem ferramentas no documento), R13.x (PDF pela
skill), R16.x (escopo do pedido) e R18.19 (motor importado, nunca copiado).
