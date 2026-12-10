"""Título de folha como o cliente lê (Obra P2: `titulo_folha` do integrador): a etapa `titulo_folha` aplica `limpeza.titulo_folha`
(e depois `limpeza.trocar`) ao título de cada linha — tira o código da prancha, a escala e a revisão «(R02)», que o M-09 proíbe no
texto ao cliente. Sem a etapa, o escritor de bases punha o título cru na linha de títulos das abas por local e a varredura de
termos (bases_textos.pos_pacote) parava a esteira. Não muda valor nenhum (a coluna é pela prancha, não pelo título).
A obra liga em `motor.etapas`, depois de `extras` (os equipamentos herdam o título das linhas da frente)."""
from motor.registro import etapa


@etapa('titulo_folha')
def titulo_folha(ctx):
    from motor import bases_textos as BT
    n = 0
    for x in ctx.linhas:
        t = x.get('folha_titulo')
        if t is None:
            continue
        novo = BT.titulo_folha(ctx, t)
        if novo != t:
            x['folha_titulo'] = novo; n += 1
    ctx.correcoes.append({'id': 'titulo_folha', 'acao': 'título de folha limpo (código, escala, revisão)', 'linhas': n, 'delta': 0})
