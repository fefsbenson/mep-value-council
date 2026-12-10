# Checklist · portão de verdade antes de entregar o levantamento

**Quando:** depois da precificação (F7) e da EAP (F8), antes da análise crítica ir ao operador (F9) e de qualquer entrega (F10).
Vale também para cada revisão R+1.
**Origem:** Obra P2, R00 e R01 (17–28/11/2026), Categorias 59 e 61 de `data/lessons-learned.md`. A R00 passou em
todas as travas ("CICLO OK") e o operador achou 63 pontos. As travas conferiam **consistência** (somas, fórmulas, termos,
coerência entre planilhas). Este portão confere **verdade**: a peça está no desenho? O bloco é aquela peça? O item é falha do
projeto? O preço faz sentido ao lado da peça vizinha?

Cada linha tem o comando que a prova. Item sem comando é conferência de olho, e o resultado vai escrito no relatório da revisão.

## 1. Quantidade (R59.1, R59.2)
- [ ] Amostra sorteada e por valor: `python scripts/recontagem-amostra.py PASTA_PLANILHAS SAIDA/` (3 por planilha por sorteio
      + 5 de maior valor). O verificador recebe só `amostra_cega.json`, conta na prancha e grava ANTES de abrir o gabarito.
- [ ] Toda divergência do verificador é conferida pelo coordenador antes de virar achado (no Obra P2, um verificador contou 11
      extintores onde há 267, por buscar o nome do bloco).
- [ ] Item contado por bloco ou símbolo com total acima de R$ 10 mil tem a função e o diâmetro provados (rótulo, item do
      detalhe, relação de materiais), com figura marcada. Bloco na camada de água fria não é "registro de consumo" até a
      linha, o rótulo e o corte dizerem que é.
- [ ] Peças de montagem que o desenho não mostra como símbolo (conector, niple, união, luva) contadas pela regra de montagem
      de cada válvula e passagem: o que liga cada lado.

## 2. Preço (R44.1, R59.6)
- [ ] `python scripts/lista-precos-coerentes.py PLANILHA.xlsx` com 0 ERRO, e cada aviso G (bitola) e H (ligação × registro)
      conferido no mercado e justificado na memória de preços.
- [ ] Confiança A só com SINAPI pelo código ou cotação. Obra anterior, EAP anterior ou varejo = B. Sem fonte = C.
- [ ] Os 30 itens de maior valor de cada planilha com origem e ordem de grandeza conferidas; os de referência (C) entram na
      lista "a cotar" da resposta ao operador.

## 3. Texto (R59.5, R59.10, R31.22)
- [ ] `python scripts/sanidade-texto.py PASTA_PLANILHAS --termos "OBRAS|CLIENTES DE TERCEIROS" [--aceitos aceitos.txt]` com
      0 ERRO: nenhuma descrição com alternativa ("A ou B") ou faixa de bitolas, nenhum termo interno, nenhuma frase sobre o
      próprio arquivo que o arquivo desmente ("sem preço" em planilha precificada) e nenhum valor vazio ou zero na descrição
      ("None", "0mm", "Ø0" — T7, R58.11).
- [ ] Os avisos T1 (sem medida), T2 (sem material) e T4 (dois nomes para a mesma peça) lidos um a um. Peça que não existe no
      catálogo (ex.: "adaptador CPVC × PEAD 73 × 75") vira a composição real do projeto.
- [ ] Quantidade estimada diz que é estimada na linha que o cliente lê (R59.8).

## 4. Análise crítica (R58.9, R59.3, R59.4, R61.2)
- [ ] Todo cartão mantido passa em `scripts/analise-critica-crivo.py` (escopo, falha, leitura, efeito, tipo, com prova).
- [ ] Divergência interna do projeto (planta × detalhe × esquema, diâmetro não escrito, remissão errada, lista inexistente)
      FICA como confirmação, mesmo resolvida por premissa. A premissa vai na consideração E o item fica na análise.
- [ ] Sai: o que não é do nosso escopo, premissa nossa sem defeito no projeto, outra disciplina, cosmético sem efeito em
      compra ou execução, e erro de leitura nosso. Também saem a representação do desenho (setas, símbolo fora da legenda,
      artefato de CAD), a lista de materiais do projetista × desenho (o levantamento é nosso), o consumível e as revisões que
      convivem (vale a mais recente). Quadro de equipamento do fabricante é reescrito: confirmar e reservar valor (R58.1–R58.3).
- [ ] Anotações do operador extraídas com `scripts/pdf-anotacoes-extrair.py`; cada uma com decisão e motivo no
      `DECISOES-Rxx.md` (R58.10). Critério aplicado por analogia à parte não lida é PROPOSTA, não retirada.
- [ ] Nenhum cartão sai sem a marca do operador. Retirada por conta própria é proposta na página de validação.

## 5. Página de validação para o operador (R61.4, R61.5)
- [ ] Cada decisão com: referência completa da prancha, trecho literal do projeto, recorte marcado com lado ≥ 1.600 px dentro
      do cartão, antes × depois da linha da planilha e o efeito em R$.
- [ ] `python scripts/pagina-validacao-conferir.py index.html PASTA_IMAGENS --processo ...` com 0 cartão com problema, rodado
      sobre o index.html BAIXADO da página publicada.
- [ ] Quando várias decisões tocam o mesmo total, a página mostra o quadro único (por local e por peça) e diz que elas não
      se somam.

## 6. Rastro (R59.7)
- [ ] Antes de sobrescrever qualquer planilha, relatório ou log: cópia na lixeira, feita pelo script do ciclo, não à mão.
