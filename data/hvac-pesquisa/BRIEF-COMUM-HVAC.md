> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# BRIEF COMUM — Pesquisa HVAC para o MEP Value Engineering Council (Tecnnika)

Data de hoje: 20/10/2026. Seu conhecimento interno pode estar defasado: VERIFIQUE na web o que pode ter mudado em
2025–2026 (revisões de norma, portarias, preços, fases de eliminação de refrigerantes).

## Quem vai usar isto
Uma squad de engenharia que atende construtoras e incorporadoras em **São Paulo (SP)** e **Santa Catarina**
(Florianópolis, São José, Palhoça — concessionária CELESC, bombeiros CBMSC; em SP, Enel e CBPMESP). O trabalho é:
1. **Levantamento quantitativo** de material a partir de pranchas (PDF/DWG/Revit) → planilha e EAP para orçamento;
2. **Análise crítica de projeto** (o que falta, o que está não conforme, o que vai dar problema na obra);
3. **Reengenharia / engenharia de valor** (mesma função com menor custo, sem violar norma);
4. **Precificação** de material e de quadros; laudos e pareceres técnicos.
Obras típicas: edifícios residenciais multifamiliares (split hi-wall por ambiente, infraestrutura "seca" de espera,
condensadoras em varanda técnica), conjuntos com áreas comuns climatizadas, alguns comerciais (VRF, dutos, exaustão),
garagens (ventilação/exaustão), escadas pressurizadas.

A squad está se tornando especialista em HVAC (climatização, ventilação, exaustão, pressurização). O seu dossiê vira a
base de conhecimento permanente dela. Ela será usada por agentes que leem pranchas e por um engenheiro sênior que vai
conferir. **Erro dito com confiança é pior que "não sei".**

## Regras de evidência (NON-NEGOTIABLE)
1. **Toda afirmação técnica relevante tem fonte**: URL ou referência (norma + item/tabela quando conseguir confirmar,
   manual de fabricante com modelo/página, catálogo, SINAPI com código e mês). Sem fonte = marcar `[SEM FONTE]`.
2. **Confiança por item:** `A` = fonte primária lida (texto da norma/lei/portaria, manual de instalação do fabricante,
   catálogo técnico, tabela SINAPI); `B` = fonte secundária confiável (ABRAVA, ASHRAE, artigo técnico, revista do setor,
   material de fabricante não-manual); `C` = blog/fórum/vídeo/inferência sua. Diga qual.
3. **NUNCA inventar número de item de norma.** Se não conseguiu confirmar o item exato, escreva "item não confirmado" e
   dê só a norma. Norma ABNT é paga: use o catálogo ABNT (abntcatalogo.com.br) para vigência/título/data e fontes
   secundárias para conteúdo — e diga que o conteúdo veio de fonte secundária.
4. **Vigência:** para cada norma, confirmar se está em vigor, cancelada ou substituída, e a data da edição atual.
5. **Separar regra prática de exigência normativa.** "600 BTU/m²" é regra de bolso, não norma — diga isso.
6. **Unidades sempre**; dar SI e a unidade do mercado (BTU/h, TR, HP, polegada). 1 TR = 12.000 BTU/h = 3,517 kW.
7. **Contexto Brasil primeiro**, depois referência internacional (ASHRAE, SMACNA, EN, ISO) quando a norma BR remete a
   ela ou é omissa.
8. Onde houver divergência entre fontes, mostrar as duas e dizer qual parece mais confiável e por quê.
9. Português do Brasil com acentuação correta.

## Formato de saída
- Gravar o dossiê em Markdown no caminho indicado na sua missão (sobrescrever se existir).
- Estrutura: seções numeradas; tabelas quando houver dados comparáveis; ao fim de cada seção, linha "Fontes:" com as
  URLs; no fim do documento, **"Lacunas e incertezas"** (o que não conseguiu confirmar) e **"O que um levantador/
  analista de projeto erra aqui"** (armadilhas práticas do seu tema).
- Tamanho: o necessário para ser completo e denso (tipicamente 4.000–9.000 palavras). Sem enchimento, sem marketing.
- **Sua resposta final** (o que você me devolve) é curta: caminho do arquivo + resumo ≤ 250 palavras + as 5 incertezas
  mais importantes. Não cole o dossiê na resposta.

## Ferramentas
Use WebSearch/WebFetch (carregue pelo ToolSearch se necessário) à vontade — rode várias buscas em paralelo. PDFs
públicos de fabricantes (manuais de instalação, data books) são ouro: baixe para a pasta da sua missão e leia o texto
(`pdftotext -layout`). Não trabalhe dentro do repositório da squad; escreva só no caminho indicado.
