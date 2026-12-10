"""Catálogo de materiais da squad: o nome do material nasce de família + atributos, não de texto livre (fase A da
data/ARQUITETURA-ALVO.md, 30/11/2026).

Por que existe: na R01 do Obra P2, as 875 descrições eram texto escrito pelas frentes (867 distintas). Das 22 correções do
operador que contam contra a squad na planilha, 14 foram de nome, especificação ou material inexistente, e 7 de conector.

Como funciona:
- Uma descrição de planilha tem duas partes: o MATERIAL ("Eletroduto enterrado de PEAD corrugado flexível Ø1" (Ø32mm)") e,
  depois de " — ", o CONTEXTO da linha ("interfone (trechos de telecom D)"). O catálogo cuida do material; o contexto é livre.
- O material vira um MODELO com atributos tipados no lugar das medidas: "Cabo de cobre {tensao}, {temp} — {secao}".
  Família = modelo normalizado (sem acento, caixa e espaço). A grafia oficial da família é a variante mais usada nas
  planilhas aprovadas; as outras grafias ficam como variantes e são listadas como diferença.
- `descrever` monta o nome a partir do código e dos atributos; `reconhecer` faz o caminho inverso (texto → código +
  atributos), para migrar planilhas antigas e conferir o que as frentes escrevem.

Comandos:
  semear --obra NOME PASTA_PLANILHAS [...]   aprende as famílias das planilhas aprovadas (Levantamento - *.xlsx) e grava o
                                              catálogo em data/catalogo/materiais.yaml (acrescenta; não apaga família)
  conferir PASTA_PLANILHAS [--saida md]      gera de novo cada descrição pelo catálogo e lista cada diferença
  reconhecer "texto"                          código, atributos e o nome padrão
  descrever CODIGO atributo=valor ...         o nome padrão
  resumo                                      famílias, obras e grafias
"""
import argparse
import collections
import glob
import hashlib
import os
import re
import sys
import unicodedata

import yaml

SQ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CATALOGO = os.path.join(SQ, 'data', 'catalogo', 'materiais.yaml')
SEP_CONTEXTO = ' — '

# Atributos tipados, na ordem em que se procuram (o mais específico primeiro). Cada tipo vira {tipo} no modelo.
_POL = r'(?:\d+(?:[.,]\d+)?(?:[ .]\d/\d)?|\d/\d)\s?["”]'
TIPOS = [
    ('dim', r'\d+(?:[.,]\d+)?\s?["”]?\s?[x×X]\s?\d+(?:[.,]\d+)?\s?["”]?(?:\s?[x×X]\s?\d+(?:[.,]\d+)?["”]?)?(?:\s?(?:mm|cm|m)\b)?'),
    ('diam_pol', r'[Øø]\s?' + _POL),
    ('diam_mm', r'(?:[Øø]|DN)\s?\d+(?:[.,]\d+)?(?:\s?mm\b)?'),
    ('pol', _POL),
    ('secao', r'\d+(?:[.,]\d+)?\s?mm²'),
    ('mm', r'\d+(?:[.,]\d+)?\s?mm\b'),
    ('tensao', r'\d+(?:[.,]\d+)?(?:/\d+(?:[.,]\d+)?)?\s?k?V(?:ac|cc|dc)?(?![-\w])'),
    ('corrente', r'\d+(?:[.,]\d+)?\s?k?A(?![-\w])'),
    ('potencia', r'\d+(?:[.,]\d+)?\s?(?:kW|W|kVA|VA|cv|CV|HP)\b|\d+(?:[.,]\d+)?\s?(?:BTU|Btu)s?(?:/h)?'),
    ('temp', r'\d+\s?°\s?C\b|\d{4}\s?K\b'),
    ('angulo', r'\d+(?:[.,]\d+)?\s?°'),
    ('cor', r'(?i)\b(?:verde[- ]amarel[oa]|azul(?: clar[oa])?|pret[oa]|vermelh[oa]|verde|branc[oa]|cinza|marrom|amarel[oa]|laranja)\b'),
    ('num', r'(?<![\w/.,])\d+(?:[.,]\d+)?(?![\w/])'),
]
RX_TIPOS = [(t, re.compile(rx)) for t, rx in TIPOS]


def sem_acento(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def dividir(descricao):
    """(material, contexto). O contexto é o que vem depois do primeiro ' — '."""
    d = re.sub(r'\s+', ' ', descricao.strip())
    if SEP_CONTEXTO in d:
        m, c = d.split(SEP_CONTEXTO, 1)
        return m.strip(), c.strip()
    return d, ''


def modelo_de(material):
    """Troca cada medida por {tipo}. Devolve (modelo, [(tipo, valor), ...]) na ordem em que aparecem."""
    achados = []
    ocupado = [False] * len(material)
    for tipo, rx in RX_TIPOS:
        for m in rx.finditer(material):
            if any(ocupado[m.start():m.end()]):
                continue
            achados.append((m.start(), m.end(), tipo, m.group(0)))
            for i in range(m.start(), m.end()):
                ocupado[i] = True
    achados.sort()
    partes, pos, valores = [], 0, []
    for ini, fim, tipo, val in achados:
        partes.append(material[pos:ini]); partes.append('{' + tipo + '}'); valores.append((tipo, val)); pos = fim
    partes.append(material[pos:])
    return ''.join(partes), valores


def chave(modelo):
    """Família: o modelo sem acento, caixa, espaço repetido e pontuação solta."""
    k = sem_acento(modelo).lower()
    k = re.sub(r'\s*([,;:/()\-–])\s*', r'\1', k)
    return re.sub(r'\s+', ' ', k).strip(' .,;')


def codigo(k):
    pal = re.findall(r'[a-z]+', k)
    pref = (pal[0][:3] if pal else 'mat').upper()
    return f"{pref}-{hashlib.sha1(k.encode()).hexdigest()[:6]}"


_UNID = r'(mm²|mm|cm|kV|V|kA|A|kW|W|kVA|VA|cv|CV|HP|BTU|Btu|°|K|m)\b'


def estilo(v):
    """Como o valor está escrito: (espaço entre número e unidade?, espaço entre símbolo e número?, aspas curvas?)."""
    return [bool(re.search(r'\d\s+' + _UNID, v)), bool(re.match(r'(?:Ø|ø|DN)\s+\d', v)), '”' in v]


def aplicar_estilo(v, est):
    """Reescreve o valor no estilo da família. Sem estilo conhecido, o valor fica como veio."""
    if not est:
        return v
    esp_u, esp_s, curvas = est
    v = re.sub(r'(\d)\s*' + _UNID, (r'\1 \2' if esp_u else r'\1\2'), v)
    v = re.sub(r'^(Ø|ø|DN)\s*(\d)', (r'\1 \2' if esp_s else r'\1\2'), v)
    v = v.replace('"', '”') if curvas else v.replace('”', '"')
    return v


def normalizar_valor(tipo, v, est=None):
    return aplicar_estilo(v.strip(), est)


def preencher(modelo, valores):
    it = iter(valores)
    return re.sub(r'\{(\w+)\}', lambda m: next(it, ('', '?'))[1], modelo)


# ---------------------------------------------------------------- catálogo em disco
def ler():
    if not os.path.exists(CATALOGO):
        return {'versao': 1, 'familias': {}}
    c = yaml.safe_load(open(CATALOGO, encoding='utf-8')) or {}
    c.setdefault('familias', {})
    return c


def gravar(cat):
    os.makedirs(os.path.dirname(CATALOGO), exist_ok=True)
    tmp = CATALOGO + '.tmp'
    cab = ('# Catálogo de materiais da squad (gerado por scripts/motor/catalogo.py semear; editar a grafia oficial de uma família\n'
           '# em `modelo` é permitido e preservado). Família = modelo normalizado; atributos tipados entre chaves.\n')
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(cab)
        yaml.safe_dump(cat, f, allow_unicode=True, sort_keys=False, width=140)
    os.replace(tmp, CATALOGO)


def indice(cat):
    """chave normalizada → código, e o regex de reconhecimento de cada família."""
    por_chave = {f['chave']: cod for cod, f in cat['familias'].items()}
    return por_chave


def descricoes_planilhas(pasta):
    """(arquivo, descrição, unidade) da lista de material consolidada de cada «Levantamento - *.xlsx»."""
    import openpyxl
    out = []
    for f in sorted(glob.glob(os.path.join(pasta, 'Levantamento - *.xlsx'))):
        wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
        for ws in wb.worksheets:
            if not ws.title.lower().startswith('lista de material'):
                continue
            cab = None
            for row in ws.iter_rows(values_only=True):
                if cab is None:
                    if any(isinstance(c, str) and c.strip().lower().startswith('descri') for c in row):
                        cab = [str(c or '').strip().lower() for c in row]
                        di = next(i for i, c in enumerate(cab) if c.startswith('descri'))
                        ui = next((i for i, c in enumerate(cab) if c.startswith('unid')), None)
                    continue
                if isinstance(row[di], str) and row[di].strip() and ui is not None and row[ui] not in (None, ''):
                    out.append((os.path.basename(f).split(' - ')[1], row[di].strip(), str(row[ui]).strip()))
            break
    return out


def reconhecer(texto, cat=None):
    cat = cat or ler()
    material, contexto = dividir(texto)
    modelo, valores = modelo_de(material)
    k = chave(modelo)
    cod = indice(cat).get(k)
    if not cod:
        return {'codigo': None, 'material': material, 'contexto': contexto, 'modelo': modelo, 'atributos': valores}
    fam = cat['familias'][cod]
    ests = fam.get('estilo') or []
    oficial = preencher(fam['modelo'], [(t, normalizar_valor(t, v, ests[i] if i < len(ests) else None)) for i, (t, v) in enumerate(valores)])
    nome = oficial + (SEP_CONTEXTO + contexto if contexto else '')
    return {'codigo': cod, 'material': material, 'contexto': contexto, 'modelo': modelo, 'atributos': valores,
            'nome_padrao': nome, 'unidade': fam.get('unidade')}


def cmd_semear(a):
    cat = ler()
    fams = cat['familias']
    por_chave = indice(cat)
    novas = collections.Counter(); grafias = collections.defaultdict(collections.Counter); unid = collections.defaultdict(collections.Counter)
    exemplos = {}; estilos = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for pasta in a.pastas:
        for arq, desc, u in descricoes_planilhas(pasta):
            material, _ = dividir(desc)
            modelo, valores = modelo_de(material)
            # grafia oficial com os valores já normalizados não muda o modelo; a variante conta pela forma do texto
            k = chave(modelo)
            grafias[k][modelo] += 1; unid[k][u] += 1; exemplos.setdefault(k, material)
            for i, (_t, v) in enumerate(valores):
                estilos[k][i][tuple(estilo(v))] += 1
    for k, cont in grafias.items():
        cod = por_chave.get(k) or codigo(k)
        f = fams.get(cod)
        if f is None:
            f = fams[cod] = {'chave': k, 'modelo': cont.most_common(1)[0][0], 'unidade': unid[k].most_common(1)[0][0],
                             'obras': [], 'variantes': [], 'exemplo': exemplos[k]}
            novas[a.obra] += 1
        if a.obra not in f['obras']:
            f['obras'].append(a.obra)
        if 'estilo' not in f and estilos[k]:
            f['estilo'] = [list(estilos[k][i].most_common(1)[0][0]) for i in sorted(estilos[k])]
        for g, _n in cont.most_common():
            if g != f['modelo'] and g not in f['variantes']:
                f['variantes'].append(g)
        outras = sorted(x for x in unid[k] if x != f['unidade'])
        if outras:
            f['unidades_vistas'] = sorted(set(f.get('unidades_vistas', [])) | set(outras) | {f['unidade']})
    gravar(cat)
    print(f"{a.obra}: {sum(sum(c.values()) for c in grafias.values())} descrições → {len(grafias)} famílias "
          f"({novas[a.obra]} novas); catálogo com {len(fams)} famílias → {os.path.relpath(CATALOGO, SQ)}")


def cmd_conferir(a):
    cat = ler()
    linhas = descricoes_planilhas(a.pasta)
    iguais, difs, fora, unid_dif = 0, [], [], []
    for arq, desc, u in linhas:
        r = reconhecer(desc, cat)
        if not r['codigo']:
            fora.append((arq, desc)); continue
        if r['nome_padrao'] == re.sub(r'\s+', ' ', desc.strip()):
            iguais += 1
        else:
            difs.append((arq, desc, r['nome_padrao'], r['codigo']))
        if r['unidade'] and u != r['unidade']:
            unid_dif.append((arq, desc, u, r['unidade'], r['codigo']))
    n = len(linhas)
    lin = [f"# Conferência do catálogo · {a.pasta}", '',
           f"{n} descrições: {iguais} geradas iguais pelo catálogo, {len(difs)} com grafia diferente da oficial, "
           f"{len(fora)} fora do catálogo, {len(unid_dif)} com unidade diferente da família.", '']
    if difs:
        lin += ['## Grafia diferente da oficial da família', '', '| Arquivo | Na planilha | Nome padrão | Família |', '|---|---|---|---|']
        lin += [f"| {x[0]} | {x[1]} | {x[2]} | {x[3]} |" for x in difs]
        lin.append('')
    if unid_dif:
        lin += ['## Unidade diferente da família', '', '| Arquivo | Descrição | Na planilha | Da família | Família |', '|---|---|---|---|---|']
        lin += [f"| {x[0]} | {x[1]} | {x[2]} | {x[3]} | {x[4]} |" for x in unid_dif]
        lin.append('')
    if fora:
        lin += ['## Fora do catálogo', ''] + [f"- {x[0]}: {x[1]}" for x in fora] + ['']
    txt = '\n'.join(lin)
    if a.saida:
        open(a.saida, 'w', encoding='utf-8').write(txt)
    print(lin[2])
    sys.exit(0 if not fora else 1)


def cmd_resumo(a):
    cat = ler(); F = cat['familias']
    obras = collections.Counter(o for f in F.values() for o in f['obras'])
    print(f"{len(F)} famílias · por obra: {dict(obras)} · com mais de uma grafia: {sum(1 for f in F.values() if f['variantes'])} · "
          f"com unidade divergente: {sum(1 for f in F.values() if f.get('unidades_vistas'))}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('semear'); s.add_argument('--obra', required=True); s.add_argument('pastas', nargs='+')
    c = sub.add_parser('conferir'); c.add_argument('pasta'); c.add_argument('--saida')
    r = sub.add_parser('reconhecer'); r.add_argument('texto')
    d = sub.add_parser('descrever'); d.add_argument('codigo'); d.add_argument('atributos', nargs='*')
    sub.add_parser('resumo')
    a = ap.parse_args()
    if a.cmd == 'semear':
        cmd_semear(a)
    elif a.cmd == 'conferir':
        cmd_conferir(a)
    elif a.cmd == 'reconhecer':
        import json
        print(json.dumps(reconhecer(a.texto), ensure_ascii=False, indent=1))
    elif a.cmd == 'descrever':
        cat = ler(); f = cat['familias'].get(a.codigo)
        if not f:
            sys.exit(f'família {a.codigo} não existe')
        vals = [tuple(x.split('=', 1)) for x in a.atributos]
        ests = f.get('estilo') or []
        print(preencher(f['modelo'], [(t, normalizar_valor(t, v, ests[i] if i < len(ests) else None)) for i, (t, v) in enumerate(vals)]))
    elif a.cmd == 'resumo':
        cmd_resumo(a)


if __name__ == '__main__':
    main()
