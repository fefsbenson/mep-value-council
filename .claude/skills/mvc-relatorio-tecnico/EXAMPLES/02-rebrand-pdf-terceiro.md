# Exemplo 02 — PDF de terceiro → PDF com a marca configurada · Cliente A

**Fluxo:** B (PDF de terceiro → PDF com a marca) · **Páginas:** 41

## Contexto

Conversão de um Prontuário de Instalações Elétricas (PIE) de 44 páginas, feito
originalmente com a identidade visual de outra empresa, para o padrão do relatório
com a marca configurada, preservando 100% do conteúdo (fotos, tabelas, anexos) e só
trocando o invólucro. Obra de um edifício comercial do Cliente A.

## Pipeline que funcionou

- Texto e tabelas reescritos a partir da extração (pdfplumber / pdftotext).
- Páginas que não viram texto (relatório fotográfico, certificados, anexos)
  rasterizadas e reinseridas como imagem dentro do layout da marca.

Ferramentas: ReportLab (layout), PyMuPDF ou pdftoppm (rasterização), pypdf
(contagem de páginas), pdfplumber (validação textual).

## Padrões técnicos validados

- **Página sem rodapé:** capa e separadores fecham a página sem desenhar o rodapé;
  páginas de conteúdo e de imagem desenham.
- **Rasterização da fonte:** páginas originais em 180 dpi.
- **Rotação por página:** certificados vinham girados no PDF original — algumas
  páginas pediram −90° e outras +90°. Conferir uma a uma.
- **Recorte por tipo de seção:** relatório fotográfico, anexos com título e páginas
  de continuação pediram recortes diferentes de topo e base (cabeçalho e rodapé da
  marca antiga saem no recorte).
- **Margens de imagem reduzidas** para 10 mm (em vez de 18 mm) para ganhar área.
- **Limpar recortes antigos** antes de cada nova geração, para não reaproveitar
  imagem de uma rodada anterior.

## Cuidado com orçamento de imagens

Inspecionar visualmente poucas páginas-chave e confiar no pdfplumber para a
validação textual; abrir dezenas de imagens esgota o contexto da sessão.
