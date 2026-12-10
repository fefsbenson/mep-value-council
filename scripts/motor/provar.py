"""Prova de ouro do motor: os valores que ele calcula × os da planilha entregue, item a item (fase B da ARQUITETURA-ALVO).

Lê a «LISTA DE MATERIAL · CONSOLIDADA» de cada planilha entregue (valores calculados pelo Excel) e compara, por descrição e
unidade, cada coluna de quantidade, o total, o preço unitário e o preço total. Tolerância: 0,005 na quantidade e no preço
unitário; 0,01 (um centavo) no preço total. Sai com 0 só se tudo bater e nenhuma descrição sobrar de um lado.

Uso: python3 scripts/motor/provar.py CONFIG_DO_MOTOR.yaml PASTA_ENTREGUE [--so AF,HS] [--max 15]
"""
import argparse
import collections
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import levantamento as LV  # noqa: E402


def ler_consolidada(xlsx):
    """→ (cabeçalho, {(desc, unid): {coluna: valor}}). Linhas sem unidade (categoria, TOTAL GERAL) ficam fora."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = next(wb[s] for s in wb.sheetnames if s.lower().startswith('lista de material'))
    cab, out, total_geral = None, collections.OrderedDict(), None
    for row in ws.iter_rows(values_only=True):
        if cab is None:
            if any(isinstance(c, str) and c.strip().lower().startswith('descri') for c in row):
                cab = [str(c or '').strip() for c in row]
            continue
        r = dict(zip(cab, row))
        d = r.get('Descrição'); u = r.get('Unid.')
        if isinstance(d, str) and d.strip().upper() == 'TOTAL GERAL':   # o total em R$ (coluna do preço total), não o de quantidade
            col_pt = next((c for c in cab if c.lower().startswith('preço total') or c.lower() in ('total (r$)', 'total r$')), None)
            total_geral = r.get(col_pt) if col_pt else None
        if not isinstance(d, str) or u in (None, ''):
            continue
        out[(d, str(u))] = r
    return cab, out, total_geral


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def comparar(res_a, xlsx, maximo=15, ctx=None, A=None):
    """Gancho `ler_entregue(ctx, A, xlsx)` (motor.registro): uma obra cuja planilha entregue tem outro formato devolve
    (cabeçalho, {(desc, unid): {coluna: valor}}, total_geral). Sem gancho, a «LISTA DE MATERIAL · CONSOLIDADA»."""
    lido = None
    if ctx is not None:
        from motor.registro import ganchos
        lido = next((x for x in (f(ctx, A, xlsx) for f in ganchos(ctx, 'ler_entregue')) if x is not None), None)
    cab, ent, total_geral = lido or ler_consolidada(xlsx)
    mot = {(l['desc'], l['unid']): l for l in res_a['consolidada']}
    difs, n_ok = [], 0
    so_ent = [k for k in ent if k not in mot]
    so_mot = [k for k in mot if k not in ent]
    col_preco = next((c for c in cab if c.lower().startswith('preço unit')), None)
    col_ptot = next((c for c in cab if c.lower().startswith('preço total') or c.lower() in ('total (r$)', 'total r$')), None)
    col_tot = next((c for c in cab if c.lower().startswith('qtde') or c.lower() == 'total'), None)
    for k in ent:
        if k not in mot:
            continue
        e, m = ent[k], mot[k]
        prob = []
        for col, v in m['valores'].items():
            ve = num(e.get(col))
            if ve is None and abs(v) < 1e-9:
                continue
            if ve is None or abs(ve - v) > 0.005:
                prob.append(f'{col}: entregue {ve} × motor {round(v, 4)}')
        if col_tot and abs((num(e.get(col_tot)) or 0) - m['total']) > 0.005:
            prob.append(f"total: entregue {num(e.get(col_tot))} × motor {round(m['total'], 4)}")
        if col_preco and 'preco_unit' in m:
            pe = num(e.get(col_preco)); pm = m['preco_unit']
            if (pe is None) != (pm is None) or (pe is not None and abs(pe - pm) > 0.005):
                prob.append(f'preço unit.: entregue {pe} × motor {pm}')
            te = num(e.get(col_ptot)); tm = m.get('preco_total')
            if (te is None) != (tm is None) or (te is not None and abs(te - tm) > 0.01):
                prob.append(f'preço total: entregue {te} × motor {None if tm is None else round(tm, 2)}')
        col_fam = next((c for c in cab if c.lower().startswith('família')), None)
        if col_fam and m.get('familia') is not None and (e.get(col_fam) or None) != m['familia']:
            prob.append(f"família: entregue {e.get(col_fam)!r} × motor {m['familia']!r}")
        col_obs = next((c for c in cab if c.lower().startswith('observa')), None)
        if col_obs and 'obs' in m and (e.get(col_obs) or '') != (m.get('obs') or ''):
            prob.append(f"observação: entregue {str(e.get(col_obs))[:60]!r} × motor {str(m.get('obs'))[:60]!r}")
        if prob:
            difs.append((k, prob))
        else:
            n_ok += 1
    tot_m = sum((l.get('preco_total') or 0) for l in res_a['consolidada'])
    return {'itens_entregue': len(ent), 'itens_motor': len(mot), 'iguais': n_ok, 'difs': difs, 'so_entregue': so_ent,
            'so_motor': so_mot, 'total_entregue': total_geral, 'total_motor': tot_m}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config'); ap.add_argument('pasta'); ap.add_argument('--so'); ap.add_argument('--max', type=int, default=12)
    a = ap.parse_args()
    cfg = LV.ler_config(a.config)
    ctx, res = LV.rodar(cfg, a.so.split(',') if a.so else None)
    ruim = 0
    for A, r in res.items():
        x = os.path.join(a.pasta, r['arquivo'])
        if not os.path.exists(x):
            print(f'FALTA   {A}: {r["arquivo"]} não está em {a.pasta}'); ruim += 1; continue
        c = comparar(r, x, a.max, ctx=ctx, A=A)
        ok = not c['difs'] and not c['so_entregue'] and not c['so_motor']
        if c['total_entregue'] is not None and abs(float(c['total_entregue']) - c['total_motor']) > 0.05:
            ok = False; c['difs'].append((('TOTAL GERAL', 'R$'), [f"entregue {c['total_entregue']:,.2f} × motor {c['total_motor']:,.2f}"]))
        tg = '' if c['total_entregue'] is None else f" · TOTAL GERAL entregue R$ {c['total_entregue']:,.2f} × motor R$ {c['total_motor']:,.2f}"
        print(f"{'OK     ' if ok else 'DIFERE '} {A}: {c['iguais']} de {c['itens_entregue']} itens iguais"
              f"{f', {len(c[chr(100)+chr(105)+chr(102)+chr(115)])} com diferença' if c['difs'] else ''}"
              f"{f', {len(c[chr(115)+chr(111)+chr(95)+chr(101)+chr(110)+chr(116)+chr(114)+chr(101)+chr(103)+chr(117)+chr(101)])} só na entregue' if c['so_entregue'] else ''}"
              f"{f', {len(c[chr(115)+chr(111)+chr(95)+chr(109)+chr(111)+chr(116)+chr(111)+chr(114)])} só no motor' if c['so_motor'] else ''}{tg}")
        for k, prob in c['difs'][:a.max]:
            print(f"         · {k[0][:90]} ({k[1]}): " + '; '.join(prob))
        for k in c['so_entregue'][:a.max]:
            print(f"         · só na entregue: {k[0][:100]} ({k[1]})")
        for k in c['so_motor'][:a.max]:
            print(f"         · só no motor: {k[0][:100]} ({k[1]})")
        ruim += 0 if ok else 1
    print('PROVA OK: o motor regera os valores entregues, item a item' if not ruim else f'PROVA FALHOU em {ruim} arquivo(s)')
    sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
