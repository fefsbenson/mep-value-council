"""Motor da squad de instalações (arquitetura-alvo, data/ARQUITETURA-ALVO.md, 30/11/2026).

O agente faz o que só ele faz (ler a prancha, interpretar, escrever a análise); o resto é este motor, igual em toda obra e
testado pela regressão. A pasta da obra guarda só dados e configuração.

Módulos:
  modelo        esquemas do modelo de dados (item, correção, decisão) e o validador
  catalogo      catálogo de materiais: nome padrão gerado a partir de família + atributos
  levantamento  esteira comum das frentes aos valores da planilha (abas por local, consolidada com o SUMIF, preço)
  cabos         memorial de cabos: circuito × função → consolidado de compra → lista precificada
  registro      registro único das extensões (@regra, @etapa, @gancho); os módulos de obra ficam em regras/
  provar        prova de ouro: valores do motor × planilha entregue, item a item
  livro         livro de correções: a revisão R+1 é a R mais o livro; o placar sai das marcas
  esteira       as etapas da obra com memória: só refaz o que mudou
  cartoes/      cartões da análise crítica como dados: esquema, crivo, recorte e fotos com a régua, gerador do documento
"""
