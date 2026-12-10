"""Gerador da planilha do motor: o motor escreve a planilha com fórmulas, e o Excel a recalcula (fase B da ARQUITETURA-ALVO).

Por que existe: o motor calculava os valores, mas a planilha era montada pelo código de cada obra. Aqui o motor escreve a planilha
no formato padrão da squad, com a conta à vista e em fórmula, e a prova é feita por um motor de cálculo independente: o Excel
recalcula a planilha escrita e a consolidada dele é comparada, item a item, com a planilha entregue.

Formato padrão (uma planilha por arquivo da obra):
  LEV · <local>   uma aba por local: Descrição | Unid. | uma coluna por coluna da consolidada daquele local (SUMPRODUCT das
                  células × repetições × nº de torres do grupo) | Zona | uma coluna por folha. Linhas de cabeçalho: Folha,
                  Repetições e, nos locais por torre, uma linha de nº de torres por grupo. Linha cujo valor foi ajustado por regra
                  (ex.: tubo em barra) leva o valor do motor e uma nota com a regra.
  LEV · CABOS     memorial de cabos: uma linha por circuito e função; colunas por local = m por repetição × repetições × fator
  LISTA DE MATERIAL · CONSOLIDADA
                  Descrição | Unid. | colunas (SUMIF da descrição na aba do local; nos cabos, SUMIFS por isolação × bitola ×
                  função) | Qtde. Total | Preço Unit. (R$) | Preço Total (R$) = SE(preço vazio; ""; qtde × preço) | TOTAL GERAL
Uso:
  python3 scripts/motor/escrever.py CAMADA.yaml --saida PASTA [--so AF,HS]
  python3 scripts/motor/escrever.py CAMADA.yaml --saida PASTA --excel --provar PASTA_ENTREGUE
      escreve, recalcula no Excel (Windows, via PowerShell) e compara a consolidada recalculada com a entregue
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(AQUI) not in sys.path:
    sys.path.insert(0, os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
import levantamento as LV  # noqa: E402

CONS = 'LISTA DE MATERIAL · CONSOLIDADA'


def nome_aba(local):
    n = re.sub(r'[\[\]:*?/\\]', '-', f'LEV · {local}'.upper())
    return n[:31]


def ref_aba(nome):
    return "'" + nome.replace("'", "''") + "'"


def escrever_arquivo(ctx, A, r, caminho):
    from openpyxl import Workbook
    from openpyxl.comments import Comment  # noqa: F811
    from openpyxl.utils import get_column_letter as CL
    wb = Workbook(); wb.remove(wb.active)
    cols = ctx.m['colunas']; T = ctx.m.get('torres') or {}; locais_t = set(T.get('locais') or [])
    col_da_aba = {}   # (local, nome da coluna) → (nome da aba, letra da coluna)
    if r.get('memorial') is not None:
        ws = wb.create_sheet('LEV · CABOS')
        cab = ['Isolação', 'Bitola (mm²)', 'Função', 'Cor', 'Local', 'm por repetição', 'Repetições']
        fat_i = {c['nome']: len(cab) + 1 + i for i, c in enumerate(cols)}
        val_i = {c['nome']: len(cab) + 1 + len(cols) + i for i, c in enumerate(cols)}
        ws.append(['MEMORIAL DE CABOS (motor)'])
        ws.append(cab + [f'Fator · {c["nome"]}' for c in cols] + [c['nome'] for c in cols])
        FUN = ctx.cfg['cabos']['funcoes']
        for x in r['memorial']:
            fatores = []
            for c in cols:
                if c['local'] != x['local']:
                    fatores.append(0)
                elif c.get('grupo') is not None:
                    fatores.append(len(x['torres_set'] & set(c['grupo'])))
                else:
                    fatores.append(1)
            n = ws.max_row + 1
            vals = [f'=F{n}*G{n}*{CL(fat_i[c["nome"]])}{n}' for c in cols]
            ws.append([x['isolacao'], x['bitola'], FUN[x['funcao']], x['cor'], x['local'], x['m_rep'], x['rep']] + fatores + vals)
        for c in cols:
            col_da_aba[('_cabos', c['nome'])] = ('LEV · CABOS', CL(val_i[c['nome']]))
    for loc, linhas in (r.get('abas') or {}).items():
        nome = nome_aba(loc); ws = wb.create_sheet(nome)
        meus = [c for c in cols if c['local'] == loc]
        chaves = []
        for la in linhas:
            for k in la['celulas']:
                if k not in chaves:
                    chaves.append(k)
        n_ag = len(meus); c_zona = 3 + n_ag; c_f0 = c_zona + 1
        ws.cell(1, 1, f'LEVANTAMENTO · {loc.upper()}')
        ws.cell(2, 1, 'Descrição'); ws.cell(2, 2, 'Unid.')
        for i, c in enumerate(meus):
            ws.cell(2, 3 + i, c['nome']); col_da_aba[(loc, c['nome'])] = (nome, CL(3 + i))
        ws.cell(2, c_zona, 'Zona')
        ws.cell(3, 1, 'Folha'); ws.cell(4, 1, 'Repetições')
        grupos = [c for c in meus if c.get('grupo') is not None]
        lin_g = {c['nome']: 5 + i for i, c in enumerate(grupos)}
        for c in grupos:
            ws.cell(lin_g[c['nome']], 1, f'Nº de torres · {c["nome"]}')
        for j, k in enumerate(chaves):
            col = c_f0 + j
            ws.cell(2, col, 'Folha'); ws.cell(3, col, str(k[0])); ws.cell(4, col, float(k[1]))
            if loc in locais_t:
                ts = LV.torres_da_linha(ctx, k[2], loc) or frozenset()
                for c in grupos:
                    ws.cell(lin_g[c['nome']], col, len(ts & set(c['grupo'])))
        r0 = 5 + len(grupos) + 1
        ult = CL(c_f0 + max(len(chaves), 1) - 1); pri = CL(c_f0)
        for i, la in enumerate(linhas):
            n = r0 + i
            ws.cell(n, 1, la['desc']); ws.cell(n, 2, la['unid']); ws.cell(n, c_zona, la.get('zona'))
            soma_py = {}
            for j, k in enumerate(chaves):
                if k in la['celulas']:
                    q = LV.celula(ctx, la['celulas'][k]); ws.cell(n, c_f0 + j, q)
                    for c in meus:
                        if c.get('grupo') is not None:
                            ts = LV.torres_da_linha(ctx, k[2], loc) or frozenset()
                            soma_py[c['nome']] = soma_py.get(c['nome'], 0.0) + q * k[1] * len(ts & set(c['grupo']))
                        else:
                            soma_py[c['nome']] = soma_py.get(c['nome'], 0.0) + q * k[1]
            for ci, c in enumerate(meus):
                v_motor = la['valores'].get(c['nome'], 0.0)
                if abs(soma_py.get(c['nome'], 0.0) - v_motor) < 1e-9:
                    f = f'SUMPRODUCT({pri}{n}:{ult}{n},{pri}$4:{ult}$4' + (f',{pri}${lin_g[c["nome"]]}:{ult}${lin_g[c["nome"]]}' if c.get('grupo') is not None else '') + ')'
                    ws.cell(n, 3 + ci, '=' + f)
                else:   # valor ajustado por regra da obra depois das células (ex.: tubo em barra): o valor do motor, com nota
                    cel = ws.cell(n, 3 + ci, v_motor)
                    cel.comment = Comment(f'Valor ajustado por regra da obra (motor): soma das células × repetições = '
                                          f'{soma_py.get(c["nome"], 0.0):g}; ajustado para {v_motor:g}.', 'motor')
    # consolidada
    ws = wb.create_sheet(CONS, 0)
    ws.cell(1, 1, 'LISTA CONSOLIDADA DE MATERIAIS (motor)')
    compra = any('compra_m' in l for l in r['consolidada'])   # regra de compra da obra (ex.: cabo com perda e rolo)
    hdr = ['Descrição', 'Unid.'] + [c['nome'] for c in cols] + ['Qtde. Total'] + (['Qtde. de compra'] if compra else []) + \
          ['Preço Unit. (R$)', 'Preço Total (R$)']
    for j, h in enumerate(hdr, 1):
        ws.cell(2, j, h)
    cQ = 3 + len(cols); cC = cQ + 1 if compra else None; cP = (cC or cQ) + 1; cT = cP + 1
    n = 3
    for lin in r['consolidada']:
        ws.cell(n, 1, lin['desc']); ws.cell(n, 2, lin['unid'])
        for i, c in enumerate(cols):
            if r.get('memorial') is not None:
                aba, col = col_da_aba[('_cabos', c['nome'])]; R = ref_aba(aba)
                f = (f'SUMIFS({R}!${col}:${col},{R}!$A:$A,"{lin["isolacao"].replace(chr(34), chr(34) * 2)}",{R}!$B:$B,{lin["bitola"]},'
                     f'{R}!$C:$C,"{lin["funcao"]}")')
                ws.cell(n, 3 + i, '=' + f)
            elif (c['local'], c['nome']) in col_da_aba:
                aba, col = col_da_aba[(c['local'], c['nome'])]; R = ref_aba(aba)
                ws.cell(n, 3 + i, f'=SUMIF({R}!$A:$A,$A{n},{R}!${col}:${col})')
            else:
                ws.cell(n, 3 + i, 0)
        ws.cell(n, cQ, f'=SUM({CL(3)}{n}:{CL(cQ - 1)}{n})')
        if lin.get('preco_unit') is not None:
            ws.cell(n, cP, lin['preco_unit'])
        base = cQ
        if compra and 'compra_m' in lin:
            cel = ws.cell(n, cC, lin['compra_m']); base = cC
            cel.comment = Comment(f"Quantidade de compra pela regra da obra (perda e rolo): levantado {lin.get('levantado_m', lin['total']):g} "
                                  f"→ compra {lin['compra_m']:g}.", 'motor')
        ws.cell(n, cT, f'=IF({CL(cP)}{n}="","",{CL(base)}{n}*{CL(cP)}{n})')
        n += 1
    ws.cell(n, 1, 'TOTAL GERAL'); ws.cell(n, cT, f'=SUM({CL(cT)}3:{CL(cT)}{n - 1})')
    wb.save(caminho)


def escrever(cfg, saida, so=None):
    ctx, res = LV.rodar(cfg, so)
    os.makedirs(saida, exist_ok=True)
    feitos = []
    for A, r in res.items():
        p = os.path.join(saida, r['arquivo']); escrever_arquivo(ctx, A, r, p); feitos.append(p)
    return ctx, res, feitos


PS_RECALC = r"""
$ErrorActionPreference = 'Stop'
$x = New-Object -ComObject Excel.Application; $x.DisplayAlerts = $false; $x.Visible = $false
try {
  foreach ($f in Get-ChildItem -LiteralPath '__DIR__' -Filter *.xlsx) {
    $wb = $x.Workbooks.Open($f.FullName); $x.CalculateFull(); $wb.Save(); $wb.Close($true)
    Write-Output ('recalculado: ' + $f.Name)
  }
} finally { $x.Quit() }
"""


def com_repeticao(fazer, ok, rotulo, tentativas=3, espera=30):
    """Chamada ao Excel (COM) com repetição: com duas sessões usando o Excel ao mesmo tempo ele recusa a chamada
    (RPC_E_CALL_REJECTED) ou sai sem mensagem; espera 30 s, 60 s e tenta de novo (o integrador do Obra P2 fazia isso, R50.5).
    `fazer()` devolve (código, saída, erro); `ok(código, saída)` diz se deu certo."""
    for t in range(1, tentativas + 1):
        rc, sai, err = fazer()
        if ok(rc, sai):
            return sai
        if t < tentativas:
            print(f'  {rotulo}: o Excel falhou (tentativa {t} de {tentativas}, código {rc}); nova tentativa em {espera * t} s', file=sys.stderr)
            time.sleep(espera * t)
    raise SystemExit(f'{rotulo}: o Excel falhou {tentativas} vezes (código {rc})\n{sai[-600:]}\n{err[-600:]}')


TASKLIST = '/mnt/c/Windows/System32/tasklist.exe'


def pids_excel():
    """PIDs dos EXCEL.EXE abertos no Windows (vazio se não der para listar)."""
    try:
        r = subprocess.run([TASKLIST, '/FI', 'IMAGENAME eq EXCEL.EXE', '/FO', 'CSV', '/NH'], capture_output=True, timeout=30)
        return {int(l.split('","')[1]) for l in r.stdout.decode('cp850', errors='replace').splitlines() if l.upper().startswith('"EXCEL.EXE"')}
    except Exception:
        return set()


def powershell(args, timeout=1800, espera_excel=90):
    """PowerShell com o Excel por COM. O Quit() volta antes de o EXCEL.EXE sair; um Excel aberto em seguida, com o anterior
    ainda fechando, recusa a chamada (RPC_E_CALL_REJECTED, achado da sessão do Obra U). Por isso espera até `espera_excel` s
    os EXCEL.EXE que ESTA chamada abriu (PIDs antes × depois); um Excel que o operador já tinha aberto não entra na conta."""
    antes = pids_excel()
    r = subprocess.run(['powershell.exe', '-NoProfile'] + args, capture_output=True, timeout=timeout)
    fim = time.time() + espera_excel
    while pids_excel() - antes and time.time() < fim:
        time.sleep(1)
    return r.returncode, r.stdout.decode('cp850', errors='replace'), r.stderr.decode('cp850', errors='replace')   # console do Windows


def recalcular_excel(pasta):
    """Copia para uma pasta do Windows sem acento, recalcula no Excel (PowerShell/COM) e traz de volta."""
    win_tmp = f'/mnt/c/Users/Public/Documents/mep-motor-{os.getpid()}-{int(time.time())}'
    os.makedirs(win_tmp, exist_ok=True)
    try:
        for f in os.listdir(pasta):
            if f.endswith('.xlsx'):
                shutil.copy2(os.path.join(pasta, f), os.path.join(win_tmp, f))
        win = subprocess.run(['wslpath', '-w', win_tmp], capture_output=True, text=True).stdout.strip()
        script = PS_RECALC.replace('__DIR__', win)
        n = sum(1 for f in os.listdir(win_tmp) if f.endswith('.xlsx'))
        sai = com_repeticao(lambda: powershell(['-Command', script]), lambda rc, sai: rc == 0 and sai.count('recalculado:') == n,
                            'recálculo')
        for f in os.listdir(win_tmp):
            if f.endswith('.xlsx'):
                shutil.copy2(os.path.join(win_tmp, f), os.path.join(pasta, f))
        return sai.strip().splitlines()
    finally:
        for f in os.listdir(win_tmp):
            os.remove(os.path.join(win_tmp, f))
        os.rmdir(win_tmp)


def provar_escritas(res, pasta_escrita, entregue, ctx):
    """A consolidada que o Excel recalculou × a entregue, item a item (pelo provar.comparar)."""
    import provar as PV
    ruim = 0
    for A, r in res.items():
        cab, esc, total = PV.ler_consolidada(os.path.join(pasta_escrita, r['arquivo']))
        col_p = 'Preço Unit. (R$)'; col_t = 'Preço Total (R$)'
        cons = []
        for (d, u), e in esc.items():
            vals = {c['nome']: PV.num(e.get(c['nome'])) or 0.0 for c in ctx.m['colunas']}
            item = {'desc': d, 'unid': u, 'valores': vals, 'total': PV.num(e.get('Qtde. Total')) or 0.0,
                    'preco_unit': PV.num(e.get(col_p)), 'preco_total': PV.num(e.get(col_t))}
            if 'Família (aux.)' in cab:
                item['familia'] = e.get('Família (aux.)') or None
            if 'Observação' in cab and e.get('Observação'):
                item['obs'] = e.get('Observação')
            cons.append(item)
        c = PV.comparar({'consolidada': cons}, os.path.join(entregue, r['arquivo']), ctx=ctx, A=A)
        ok = not c['difs'] and not c['so_entregue'] and not c['so_motor']
        if total is not None and c['total_entregue'] is not None and abs(float(total) - float(c['total_entregue'])) > 0.05:
            ok = False
        print(f"{'OK     ' if ok else 'DIFERE '} {A}: {c['iguais']} de {c['itens_entregue']} itens iguais · TOTAL GERAL recalculado pelo Excel "
              f"R$ {float(total or 0):,.2f} × entregue R$ {float(c['total_entregue'] or 0):,.2f}")
        for k, prob in c['difs'][:6]:
            print(f"         · {k[0][:90]} ({k[1]}): " + '; '.join(prob))
        ruim += 0 if ok else 1
    return ruim


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config'); ap.add_argument('--saida', required=True); ap.add_argument('--so')
    ap.add_argument('--excel', action='store_true'); ap.add_argument('--provar')
    a = ap.parse_args()
    cfg = LV.ler_config(a.config)
    ctx, res, feitos = escrever(cfg, a.saida, a.so.split(',') if a.so else None)
    print(f'{len(feitos)} planilha(s) escrita(s) em {a.saida}')
    if a.excel:
        for l in recalcular_excel(a.saida):
            print('  ' + l)
    if a.provar:
        ruim = provar_escritas(res, a.saida, a.provar, ctx)
        print('PROVA DA PLANILHA OK: o Excel recalculou a planilha do motor e deu a entregue item a item' if not ruim
              else f'PROVA DA PLANILHA FALHOU em {ruim} arquivo(s)')
        sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
