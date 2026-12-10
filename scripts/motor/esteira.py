"""Esteira com memória: as etapas de uma obra, que só refazem o que mudou (fase E da data/ARQUITETURA-ALVO.md, 30/11/2026).

Por que existe: a cada ajuste, a obra rodava o ciclo inteiro (regerar_r00.sh: 11 passos, até 50 min no WSL1) ou o coordenador
escolhia de memória o que rodar de novo. Aqui cada etapa declara de que depende; a esteira guarda a impressão digital (sha256) do
que cada etapa usou e, na próxima vez, refaz só a etapa cuja impressão mudou, e as que dependem dela.

Impressão de uma etapa = sha256 de: o tipo e os parâmetros da etapa + o conteúdo de cada arquivo de entrada + o código do motor que
ela usa + as impressões das etapas de que depende. Saída sumida também refaz.

Tipos de etapa (parâmetros no YAML da esteira; caminhos relativos ao YAML):
  validar   {itens: [glob...], contrato: obra.yaml, max_erros: 0}        modelo de dados (scripts/motor/modelo.py)
  calcular  {motor: camada.yaml}                                          motor de levantamento → valores.json
  provar    {entregue: pasta}                                             valores × planilha entregue, item a item
  livro     {livro: livro.yaml, final: pasta_das_frentes}                 a revisão anterior mais o livro = as frentes
  portao    {planilhas: pasta, args: [...]}                               scripts/portao.py (selo)
Cada etapa pode ter `depende: [nomes]`.

Uso:
  python3 scripts/motor/esteira.py rodar  ESTEIRA.yaml [--estado PASTA] [--forcar etapa,...]
  python3 scripts/motor/esteira.py estado ESTEIRA.yaml [--estado PASTA]     o que está em dia e o que mudou, sem rodar
O estado fica em `--estado` (padrão: .data/esteira/<nome da esteira>/ na squad, fora do git e fora da pasta da obra).
"""
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

import yaml

AQUI = os.path.dirname(os.path.abspath(__file__))
SQ = os.path.dirname(os.path.dirname(AQUI))
if os.path.dirname(AQUI) not in sys.path:
    sys.path.insert(0, os.path.dirname(AQUI))

CODIGO = {   # o código do motor que cada tipo de etapa usa (mudou o código, a etapa refaz)
    'validar': ['modelo.py', 'catalogo.py', '../../data/modelo/item.schema.json'],
    'calcular': ['levantamento.py', 'registro.py', 'cabos.py', 'regras/*.py'],
    'provar': ['provar.py'],
    'livro': ['livro.py'],
    'portao': ['../portao.py', '../sanidade-texto.py', '../lista-precos-coerentes.py', '../analise-critica-crivo.py',
               '../pagina-validacao-conferir.py'],
}


def h_arquivo(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def expandir(base, padroes):
    out = []
    for pd in padroes or []:
        cam = pd if os.path.isabs(pd) else os.path.normpath(os.path.join(base, pd))
        achados = sorted(glob.glob(cam, recursive=True))
        out += [a for a in achados if os.path.isfile(a)] if achados else [cam]
    return out


class Esteira:
    def __init__(self, caminho, estado=None):
        self.caminho = os.path.abspath(caminho)
        self.base = os.path.dirname(self.caminho)
        self.E = yaml.safe_load(open(self.caminho, encoding='utf-8'))
        nome = os.path.splitext(os.path.basename(self.caminho))[0]
        self.dir = os.path.abspath(estado) if estado else os.path.join(SQ, '.data', 'esteira', nome)
        os.makedirs(self.dir, exist_ok=True)
        self.arq_estado = os.path.join(self.dir, 'estado.json')
        self.estado = json.load(open(self.arq_estado, encoding='utf-8')) if os.path.exists(self.arq_estado) else {}

    def c(self, p):
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(self.base, p))

    # ------------------------------------------------------------ entradas de cada etapa
    def entradas(self, nome, et):
        t = et['tipo']; P = et
        arqs = []
        if t == 'validar':
            arqs = expandir(self.base, P['itens']) + [self.c(P['contrato'])]
        elif t == 'calcular':
            # as entradas são o que o motor leu na rodada anterior (ctx.lidos) mais a cadeia de configuração; na primeira vez,
            # a lista estática (frentes e preços)
            lidos = (self.estado.get(nome) or {}).get('lidos')
            arqs = self._cadeia(self.c(P['motor'])) + ([p for p in lidos] if lidos else self._entradas_motor(self.c(P['motor'])))
        elif t == 'provar':
            arqs = expandir(self.base, [os.path.join(P['entregue'], '*.xlsx')])
        elif t == 'livro':
            import livro as LB  # noqa: F401
            L = yaml.safe_load(open(self.c(P['livro']), encoding='utf-8'))
            ld = os.path.dirname(self.c(P['livro']))
            arqs = [self.c(P['livro'])] + [os.path.normpath(os.path.join(ld, l['arquivo'])) for l in L.get('lotes') or []]
            arqs += expandir(ld, [os.path.join(L['base'], '*', '*.json')])
            arqs += expandir(self.base, [os.path.join(P['final'], '*', '*.json')])
        elif t == 'portao':
            arqs = expandir(self.base, [os.path.join(P['planilhas'], 'Levantamento - *.xlsx')])
        cod = expandir(AQUI, CODIGO.get(t, []))
        return sorted(set(arqs)), sorted(set(cod))

    def _cadeia(self, camada):
        out, cam = [], camada
        while True:
            out.append(cam)
            c = yaml.safe_load(open(cam, encoding='utf-8')) or {}
            if not c.get('herda'):
                return out
            cam = os.path.normpath(os.path.join(os.path.dirname(cam), c['herda']))

    def _entradas_motor(self, camada):
        """A camada, a configuração herdada, as frentes, os preços e os arquivos que as regras da obra leem."""
        sys.path.insert(0, AQUI)
        import levantamento as LV
        cfg = LV.ler_config(camada)
        out = []
        cam = camada
        while True:   # a cadeia de `herda`
            out.append(cam)
            c = yaml.safe_load(open(cam, encoding='utf-8')) or {}
            if not c.get('herda'):
                break
            cam = os.path.normpath(os.path.join(os.path.dirname(cam), c['herda']))
        lev = os.path.normpath(os.path.join(cfg['_raiz'], cfg['caminhos']['levantamento']))
        for fr in (cfg.get('frentes') or {}):
            out += sorted(glob.glob(os.path.join(lev, fr, '*.json')))
        pc = cfg.get('precos') or {}
        for k in ('itens', 'quadros', 'cabos'):
            if pc.get(k):
                out.append(os.path.normpath(os.path.join(cfg['_raiz'], pc[k])))
        for extra in (cfg.get('motor') or {}).get('entradas_extras') or []:
            out += expandir(cfg['_raiz'], [extra])
        return [p for p in out if os.path.exists(p)]

    def impressao(self, nome, impressoes_dep):
        et = self.E['etapas'][nome]
        arqs, cod = self.entradas(nome, et)
        h = hashlib.sha256()
        h.update(json.dumps({k: v for k, v in et.items() if k != 'depende'}, sort_keys=True, ensure_ascii=False).encode())
        for p in arqs + cod:
            h.update(p.encode()); h.update((h_arquivo(p) if os.path.exists(p) else 'AUSENTE').encode())
        for d in sorted(impressoes_dep):
            h.update(impressoes_dep[d].encode())
        return h.hexdigest(), len(arqs), len(cod)

    def ordem(self):
        E = self.E['etapas']; feito, out = set(), []
        def visita(n, pilha=()):
            if n in feito:
                return
            if n in pilha:
                raise SystemExit(f'ciclo nas dependências: {pilha + (n,)}')
            for d in E[n].get('depende') or []:
                visita(d, pilha + (n,))
            feito.add(n); out.append(n)
        for n in E:
            visita(n)
        return out

    # ------------------------------------------------------------ execução de cada tipo
    def executar(self, nome, et):
        t = et['tipo']; saida = os.path.join(self.dir, nome); os.makedirs(saida, exist_ok=True)
        if t == 'validar':
            import modelo as MD
            cfg = yaml.safe_load(open(self.c(et['contrato']), encoding='utf-8')) or {}
            n, por_tipo, _ = MD.validar('item', expandir(self.base, et['itens']), cfg.get('contrato') or cfg)
            erros = sum(por_tipo.values())
            json.dump({'registros': n, 'erros': erros, 'por_tipo': dict(por_tipo)}, open(os.path.join(saida, 'validar.json'), 'w'), ensure_ascii=False, indent=1)
            return erros <= et.get('max_erros', 0), f'{n} itens, {erros} erros'
        if t == 'calcular':
            import levantamento as LV
            cfg = LV.ler_config(self.c(et['motor']))
            ctx, res = LV.rodar(cfg)
            self._lidos = sorted(ctx.lidos)
            vals = {A: {'arquivo': r['arquivo'], 'consolidada': r['consolidada']} for A, r in res.items()}
            json.dump(vals, open(os.path.join(saida, 'valores.json'), 'w'), ensure_ascii=False, indent=1, default=list)
            tot = sum((l.get('preco_total') or 0) for r in res.values() for l in r['consolidada'])
            return True, f"{len(res)} planilhas, {sum(len(r['consolidada']) for r in res.values())} itens, R$ {tot:,.2f}"
        if t == 'provar':
            import provar as PV
            dep = next(d for d in et.get('depende') or [] if self.E['etapas'][d]['tipo'] == 'calcular')
            vals = json.load(open(os.path.join(self.dir, dep, 'valores.json'), encoding='utf-8'))
            ruim, n = 0, 0
            for A, r in vals.items():
                c = PV.comparar(r, os.path.join(self.c(et['entregue']), r['arquivo']))
                n += c['iguais']
                bad = c['difs'] or c['so_entregue'] or c['so_motor'] or (c['total_entregue'] is not None and abs(float(c['total_entregue']) - c['total_motor']) > 0.05)
                ruim += 1 if bad else 0
            json.dump({'iguais': n, 'arquivos_com_diferenca': ruim}, open(os.path.join(saida, 'prova.json'), 'w'), indent=1)
            return ruim == 0, f'{n} itens iguais, {ruim} planilha(s) com diferença'
        if t == 'livro':
            import livro as LB
            L = LB.ler_livro(self.c(et['livro']))
            _e, _l, resid = LB.cmd_aplicar(L, final=self.c(et['final']))
            return not resid, ('a base mais o livro dá as frentes' if not resid else f'{len(resid)} arquivo(s) fora do livro')
        if t == 'portao':
            cmd = [sys.executable, os.path.join(SQ, 'scripts', 'portao.py'), '--planilhas', self.c(et['planilhas'])] + [str(x) for x in et.get('args') or []]
            r = subprocess.run(cmd, capture_output=True, text=True)
            open(os.path.join(saida, 'portao.log'), 'w').write(r.stdout + r.stderr)
            return r.returncode == 0, (r.stdout.strip().splitlines() or ['sem saída'])[-1][:160]
        raise SystemExit(f'tipo de etapa desconhecido: {t}')

    def rodar(self, forcar=(), so_ver=False):
        imp = {}; rel = []
        for nome in self.ordem():
            et = self.E['etapas'][nome]
            deps = {d: imp[d] for d in et.get('depende') or []}
            h, na, nc = self.impressao(nome, deps)
            imp[nome] = h
            ant = self.estado.get(nome) or {}
            saida_ok = os.path.isdir(os.path.join(self.dir, nome)) and os.listdir(os.path.join(self.dir, nome))
            em_dia = ant.get('impressao') == h and ant.get('ok') and saida_ok and nome not in forcar
            if so_ver:
                rel.append((nome, 'em dia' if em_dia else ('mudou' if ant else 'nunca rodou'), ''))
                continue
            if em_dia:
                rel.append((nome, 'em dia', ant.get('resumo', ''))); continue
            t0 = time.time()
            self._lidos = None
            ok, resumo = self.executar(nome, et)
            if self._lidos is not None:   # o cálculo registra o que leu; a impressão passa a ser a dessas entradas
                self.estado[nome] = {'lidos': self._lidos}
                h, na, nc = self.impressao(nome, deps); imp[nome] = h
            self.estado[nome] = {'impressao': h, 'ok': ok, 'resumo': resumo, 'quando': time.strftime('%Y-%m-%d %H:%M:%S'),
                                 'duracao_s': round(time.time() - t0, 1), 'entradas': na, 'codigo': nc,
                                 **({'lidos': self._lidos} if self._lidos is not None else {})}
            json.dump(self.estado, open(self.arq_estado, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            os.makedirs(os.path.join(self.dir, nome), exist_ok=True)   # toda etapa deixa o próprio resultado (saída sumida = refaz)
            json.dump({'ok': ok, 'resumo': resumo, 'impressao': h}, open(os.path.join(self.dir, nome, 'resultado.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
            rel.append((nome, 'rodou' if ok else 'FALHOU', resumo))
            if not ok:
                break
        return rel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('rodar'); r.add_argument('esteira'); r.add_argument('--estado'); r.add_argument('--forcar', default='')
    e = sub.add_parser('estado'); e.add_argument('esteira'); e.add_argument('--estado')
    a = ap.parse_args()
    sys.path.insert(0, AQUI)
    E = Esteira(a.esteira, a.estado)
    rel = E.rodar(forcar=set(filter(None, a.forcar.split(','))) if a.cmd == 'rodar' else (), so_ver=a.cmd == 'estado')
    for nome, st, resumo in rel:
        print(f'{st:12} {nome:10} {resumo}')
    rodou = sum(1 for _, st, _ in rel if st == 'rodou'); dia = sum(1 for _, st, _ in rel if st == 'em dia')
    falhou = any(st == 'FALHOU' for _, st, _ in rel)
    print(f'ESTEIRA: {rodou} etapa(s) rodaram, {dia} em dia' + (' · FALHOU' if falhou else ''))
    sys.exit(1 if falhou else 0)


if __name__ == '__main__':
    main()
