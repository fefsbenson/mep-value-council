"""Prova dos textos do documento (bases_textos.py): o motor escreve CONSIDERAÇÕES · EXCLUSÕES, MENU e LISTA MESTRA na base do
cliente (pelo scripts/planilha-base-preencher.py, como o integrador fazia), passa o pós-processo do pacote e compara, CÉLULA A
CÉLULA (valor ou fórmula de cada célula), com as mesmas abas da planilha entregue.

Nada é gravado na pasta da obra: a planilha escrita vai para uma pasta temporária (--manter PASTA para guardá-la).
Uso: python3 scripts/motor/provar_textos.py CAMADA.yaml PASTA_ENTREGUE [--so ELE,AF] [--max 8] [--manter PASTA]
Sai com 0 só se todas as células das três abas de todos os arquivos baterem."""
import argparse
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(AQUI) not in sys.path:
    sys.path.insert(0, os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
import levantamento as LV  # noqa: E402
from motor import bases_textos as BT  # noqa: E402

PREENCHER = os.path.join(os.path.dirname(AQUI), 'planilha-base-preencher.py')


class Pacote:
    """xlsx em memória (ordem dos membros preservada): .p {parte: bytes}, .txt, .put, .salvar."""
    def __init__(self, arq):
        z = zipfile.ZipFile(arq); self.ordem = z.namelist(); self.p = collections.OrderedDict((n, z.read(n)) for n in self.ordem)

    def txt(self, n):
        return self.p[n].decode('utf-8')

    def put(self, n, t):
        self.p[n] = t.encode('utf-8') if isinstance(t, str) else t

    def salvar(self, arq):
        with zipfile.ZipFile(arq, 'w', zipfile.ZIP_DEFLATED) as zo:
            for n in list(self.ordem) + [n for n in self.p if n not in self.ordem]:
                if n in self.p:
                    zo.writestr(n, self.p[n])


def abas_xml(base):
    """{nome da aba: parte xml} pela pasta de trabalho e as relações."""
    z = zipfile.ZipFile(base); wb = z.read('xl/workbook.xml').decode(); rels = z.read('xl/_rels/workbook.xml.rels').decode()
    alvo = {m.group(1): m.group(2) for m in re.finditer(r'<Relationship [^>]*Id="([^"]+)"[^>]*Target="([^"]+)"', rels)}
    alvo.update({m.group(2): m.group(1) for m in re.finditer(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="([^"]+)"', rels)})
    import html
    out = {}
    for m in re.finditer(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb):
        t = alvo[m.group(2)].lstrip('/')
        out[html.unescape(m.group(1))] = t if t.startswith('xl/') else 'xl/' + t
    return out


def nome_aba(b, local):
    return b['aba_local'].replace('{local}', local).replace('{LOCAL}', local.upper())


def escrever(ctx, A, pasta):
    """Escreve as três abas de texto do arquivo A na base preparada; devolve (caminho, abas comparadas, resultado do pós-processo)."""
    cfg = ctx.cfg; cfg_a = cfg['arquivos'][A]; b = cfg['bases'][cfg_a['base']]
    base = os.path.join(ctx.cam(cfg['caminhos']['bases']), f"{cfg_a['base']}.xlsx")
    ax = abas_xml(base)
    locais = cfg['contrato']['locais']
    if ((ctx.m.get('textos') or {}).get('local_vazio') or 'apagar') == 'apagar':
        locais_a = [l for l in locais if any(x['arq'] == A and x['local'] == l for x in ctx.linhas)]
    else:
        locais_a = list(locais)
    bl = BT.blocos(ctx, A, b, {l: nome_aba(b, l) for l in locais}, locais_a, ax)
    spec = {'modelo': base, 'saida': os.path.join(pasta, f'{A}.xlsx'), 'textos': cfg.get('textos') or [], 'levantamento': [], **bl}
    sp = os.path.join(pasta, f'spec-{A}.json'); json.dump(spec, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, PREENCHER, sp], capture_output=True, text=True)
    if r.returncode or not os.path.exists(spec['saida']):
        raise SystemExit(f'PARADO: {A} não foi escrito\n{r.stdout[-800:]}\n{r.stderr[-1500:]}')
    abas = [b['consid']['aba'], b['menu']['aba'], b['lista_mestra']['aba']]
    pk = Pacote(spec['saida']); res = BT.pos_pacote(ctx, A, pk, passos=['textos_fixos', 'compactar']); pk.salvar(spec['saida'])
    # varredura de termos só no que esta prova escreveu (as abas de local e a consolidada da base não foram reescritas aqui e
    # ainda têm o texto da obra-modelo; na esteira inteira, pos_pacote varre o pacote todo)
    res['termos'] = dict(BT.varrer_pacote(ctx, reduzido(pk, [ax[a_] for a_ in abas])))
    return spec['saida'], abas, res


def reduzido(pk, partes):
    """Cópia do pacote só com as abas dadas, os desenhos e comentários delas e os textos compartilhados que elas usam."""
    r = Pacote.__new__(Pacote); r.ordem = []; r.p = collections.OrderedDict()
    for x in partes:
        r.p[x] = pk.p[x]
        rel = x.replace('worksheets/', 'worksheets/_rels/') + '.rels'
        if rel in pk.p:
            for t_ in re.findall(r'Target="([^"]+)"', pk.txt(rel)):
                alvo = os.path.normpath(os.path.join(os.path.dirname(x), t_)).replace(os.sep, '/')
                if alvo in pk.p:
                    r.p[alvo] = pk.p[alvo]
    if 'xl/sharedStrings.xml' in pk.p:
        r.p['xl/sharedStrings.xml'] = pk.p['xl/sharedStrings.xml']
        BT.compactar_textos(r)   # só os textos compartilhados que as abas dadas usam
    return r


def celulas(xlsx, aba):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    ws = wb[aba]; out = {}
    for row in ws.iter_rows():
        for c in row:
            v = getattr(c, 'value', None)
            if v not in (None, ''):
                out[c.coordinate] = v
    wb.close()
    return out


def igual(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-9
    return a == b


def comparar(gerado, entregue, abas):
    difs = []; n = 0
    for aba in abas:
        g, e = celulas(gerado, aba), celulas(entregue, aba)
        for ref in sorted(set(g) | set(e), key=lambda r: (int(re.sub(r'\D', '', r)), re.sub(r'\d', '', r))):
            n += 1
            if not igual(g.get(ref), e.get(ref)):
                difs.append((aba, ref, e.get(ref), g.get(ref)))
    return n, difs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config'); ap.add_argument('pasta'); ap.add_argument('--so'); ap.add_argument('--max', type=int, default=8)
    ap.add_argument('--manter')
    a = ap.parse_args()
    cfg = LV.ler_config(a.config)
    ctx, res = LV.rodar(cfg, a.so.split(',') if a.so else None)
    pasta = a.manter or tempfile.mkdtemp(prefix='provar_textos_')
    os.makedirs(pasta, exist_ok=True)
    ruim = 0
    try:
        for A in res:
            if 'base' not in cfg['arquivos'][A]:
                continue
            ent = os.path.join(a.pasta, LV.nome_arquivo(ctx, A))
            if not os.path.exists(ent):
                print(f'FALTA   {A}: {os.path.basename(ent)}'); ruim += 1; continue
            gerado, abas, rp = escrever(ctx, A, pasta)
            n, difs = comparar(gerado, ent, abas)
            print(f"{'OK     ' if not difs and not rp.get('termos') else 'DIFERE '} {A}: {n - len(difs)} de {n} células iguais em {', '.join(abas)}"
                  f"{f' · {len(difs)} diferentes' if difs else ''} · textos compartilhados tirados {rp.get('textos_removidos', '—')} · termos proibidos {sum((rp.get('termos') or {}).values())}")
            for aba, ref, e, g in difs[:a.max]:
                print(f'         · {aba}!{ref}: entregue {str(e)[:90]!r} × motor {str(g)[:90]!r}')
            for (n_, t_), k_ in list((rp.get('termos') or {}).items())[:a.max]:
                print(f'         · termo proibido: {n_}: {t_} (×{k_})')
            ruim += bool(difs) or bool(rp.get('termos'))
    finally:
        if not a.manter:
            shutil.rmtree(pasta, ignore_errors=True)
    print('PROVA DOS TEXTOS OK: considerações, menu e lista mestra iguais à entregue, célula a célula' if not ruim
          else f'PROVA DOS TEXTOS FALHOU em {ruim} arquivo(s)')
    sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
