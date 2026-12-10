"""Obra U: preço por DESCRIÇÃO DA PLANILHA × UNIDADE (a da consolidada; tubo em barra = «br»), com os QUADROS PREVALECENDO, como o
integrador da R01 (`precificacao` do YAML). JSON de preço por planilha (filtrado por `planilha` quando declarado); status de zero por
escopo = 0; delegado à frente de quadros sem entrada nos quadros, dois preços para a mesma chave ou preço ≤ 0 sem status de zero =
ERRO (listado em ctx.achados e sem preço — a prova acusa). Liga-se com o gancho `obrau_precos` (ponto preco)."""
import collections
import json

from motor.registro import gancho


def _tabelas(ctx):
    if getattr(ctx, '_obrau_precos', None) is None:
        PZ = ctx.cfg['precificacao']; Q = collections.defaultdict(list); F = {}
        for x in json.load(open(ctx.cam(PZ['quadros']), encoding='utf-8')):
            Q[(x['desc'], x['unid'])].append(x)
        for k, f in PZ['arquivos_preco'].items():
            regs = collections.defaultdict(list)
            for x in json.load(open(ctx.cam(f['json']), encoding='utf-8')):
                if not f.get('planilha') or x.get('planilha') == f['planilha']:
                    regs[(x['desc'], x['unid'])].append(x)
            F[k] = regs
        ctx._obrau_precos = (Q, F)
    return ctx._obrau_precos


@gancho('preco', 'obrau_precos')
def obrau_preco(ctx, A, desc, unid):
    PZ = ctx.cfg['precificacao']; Q, F = _tabelas(ctx)
    q = Q.get((desc, unid), []); f = F.get(A, {}).get((desc, unid), [])
    def err(m):
        ctx.achados.append(f'{A}: preço — {m}: {desc} ({unid})'); return None
    if q:
        if len({round(float(x['preco_unit']), 2) for x in q}) > 1:
            return err('quadro com dois preços')
        pu = round(float(q[0]['preco_unit']), 2)
        return {'preco_unit': pu, 'origem': 'quadros'} if pu > 0 else err('quadro sem preço positivo')
    if not f:
        return err('sem preço')
    if len({None if y.get('preco_unit') is None else round(float(y['preco_unit']), 2) for y in f}) > 1:
        return err('duas entradas com preços diferentes')
    x = f[0]; st = x.get('status')
    if st in PZ['status_delegado']:
        return err('delegado à frente de quadros sem entrada nos quadros')
    if st in PZ['status_zero']:
        return {'preco_unit': 0.0, 'origem': 'frente', 'status': st}
    if x.get('preco_unit') is None:
        return err(f'sem preço unitário (status {st!r})')
    pu = round(float(x['preco_unit']), 2)
    return {'preco_unit': pu, 'origem': 'frente', 'status': st} if pu > 0 else err(f'preço zero sem status de zero ({st!r})')


@gancho('pos_consolidada', 'obrau_precos')
def obrau_familia_quadros(ctx, A, linhas):
    """Família que vem do PREÇO, não do texto: no arquivo listado em `quadros` do YAML de famílias (obrau-familias.yaml), a
    descrição × unidade com preço da frente de quadros é «Quadros elétricos» antes de qualquer regra (familias_obrau.py da R01)."""
    from motor import familias as FM
    R = FM.carregar(ctx) or {}; QF = R.get('quadros') or {}
    if A not in (QF.get('arquivos') or []):
        return
    Q, _F = _tabelas(ctx)
    for lin in linhas:
        if (lin['desc'], lin['unid']) in Q and lin.get('familia') is not None:
            lin['familia'] = QF['familia']
