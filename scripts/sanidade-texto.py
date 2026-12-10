"""Sanidade de texto das planilhas de levantamento antes da entrega (R59.5 e R59.10, Obra P2, 27/11/2026).

As travas da squad conferiam soma, fórmula e termos fixos, e mesmo assim saíram para o operador: peça que não existe
("adaptador CPVC × PEAD 73 × 75"), descrição com alternativa ("caixa de alumínio fundido ou PVC"), rabicho interno no
cabeçalho ("— desenhada uma vez na obra") e uma consideração dizendo "sem preço" numa planilha precificada.

Confere, em todas as planilhas "Levantamento - *.xlsx" de uma pasta:
  T1 descrição sem medida (bitola, seção, capacidade, dimensão) na lista de material ........................ aviso
  T2 conexão, tubo ou válvula sem material (PVC, CPVC, PEAD, cobre, latão, ferro...) ........................... aviso
  T3 descrição que não é uma peça: faixa de bitolas ("3/4" a 1.1/4"") ou alternativa ("A ou B") .................. ERRO
  T4 a mesma peça com dois nomes na mesma planilha (nome normalizado igual) .................................... aviso
  T5 termo interno em qualquer célula (rabicho de frente, código de decisão, nome de ferramenta) ............... ERRO
  T6 afirmação sobre o próprio arquivo que o arquivo desmente: "sem preço" numa planilha com preço ................ ERRO
  T7 valor vazio ou zero na descrição: "None", "nan", "{…}", diâmetro zero ("0mm", "Ø0", "DN0") ..................... ERRO
  T8 erro de fórmula do Excel em qualquer célula (#REF!, #VALUE!, #N/A, #DIV/0!, #NAME?, #NUM!, #NULL!) ........ ERRO
     (Obra P2: tirar as abas vazias, DO-080, quebrou os SUMIF da consolidada em #REF!, B01–B03 e B11; a conferência
      manual "0 #REF!" da R01 virou trava em 30/11/2026)
     (Obra U R00–R02: "Tê 40 x Nonemm" e "Joelho 90° Simples 0mm" passaram por 47 regras do verificador da obra)
  T9 medida em aberto na descrição: "Ø a definir", "não lido", "não identificado", "conforme derivação",
     "símbolo da prancha" ........................................................................................ ERRO
  T10 quadro ou painel sem o invólucro (dimensão A×L×P ou nº de módulos) ...... aviso; ERRO com --cadastro-cliente
     (Obra D EAP R03, 07/12/2026: a ConstrutoraC não cadastrou 144 itens — 45 "Ø a definir" e 68 quadros sem caixa)
Também lê a aba LISTA GLOBAL das «EAP - *.xlsx» da pasta.

Uso: python scripts/sanidade-texto.py PASTA [--termos "Obra X|Cliente Y"] [--aceitos aceitos.txt] [--json saida.json]
     Sai com código 1 se houver ERRO. Os avisos se conferem um a um e se justificam na resposta ao operador.
Implementação de origem: data/projects/construtora-i-obra-p/revisao-operador-r00/sanidade/sanidade_texto.py."""
import argparse
import collections
import glob
import json
import os
import re
import sys
import unicodedata

import openpyxl

ERROS_EXCEL = {'#REF!', '#VALUE!', '#N/A', '#DIV/0!', '#NAME?', '#NUM!', '#NULL!'}

MED = re.compile(r'\d+(?:[.,]\d+)?\s*(?:mm²?|"|”|m³|m3|l\b|L\b|kW|cv|W\b|A\b|kVA|V\b|Btu|x\s*\d|×\s*\d|cm|m\b)|(?:DN|Ø|ø|#)\s?\d|\d+\s?x\s?\d+|\d+/\d+')
MAT = re.compile(r'(?i)pvc|cpvc|pead|pex|cobre|a[çc]o|ferro|lat[ãa]o|bronze|alum[ií]nio|fibra|concreto|polietileno|polipropileno|\bpp\b|inox|'
                 r'policarbonato|galvaniz|ppr|borracha|neoprene|fofo|d[úu]ctil|sold[áa]vel|esgoto|s[ée]rie|ranhurad|cer[âa]mic|marrom|aquatherm|sch|elastom')
PECA = re.compile(r'(?i)^(joelho|t[êe]\b|luva|curva|bucha|adaptador|conector|niple|registro|v[áa]lvula|tubo|cap\b|plug|redu[çc][ãa]o|jun[çc][ãa]o|'
                  r'uni[ãa]o|flange|cotovelo)')
INTERNO = (r'\boperador\b|(?<!por )\bfrente\b(?!\s+(?:de\s+servi|d[oa]s?\s+(?:edif|torre|lote|bloco|rua|loja)))|\bcart[ãa]o\b|\bD-\d\d\b|\bOP-\d\d\b|pelo s[íi]mbolo|desenhad[ao] uma vez|Ø da rede|(?-i:\bTODO\b)|\(\?\)|\?\?|'
           r'\bJARVIS\b|\bclaude\b|\bsquad\b|\bverificador\b|\bgabarito\b(?!\s+(?:com|de)\s+tinta|\s*\(stencil)')
ALTERNATIVA_OK = r'(?i)ou similar|ou equivalente|ou esf[ée]rica|ou mark|ou schneider|ou superior|ref\.[^)]*\bou\b'
# alternativa de material ou de medida ("alumínio ou PVC", "Ø25 ou Ø32", "tela ou veneziana"), não "da chave-boia ou da bomba"
ALTERNATIVA = re.compile(r'(?i)\b(pvc|cpvc|pead|pex|cobre|a[çc]o|ferro|lat[ãa]o|bronze|alum[ií]nio(?: fundido)?|inox|alvenaria|pr[ée]-moldad[ao]|'
                         r'tela|veneziana|solda|conector \S+|esfera|gaveta|flex[íi]vel|r[íi]gido|Ø\s?\d+|\d+(?:[.,]\d+)?\s?(?:mm|")?)\s+ou\s+'
                         r'(?:de\s+)?(pvc|cpvc|pead|pex|cobre|a[çc]o|ferro|lat[ãa]o|bronze|alum[ií]nio|inox|alvenaria|pr[ée]-moldad[ao]|tela|veneziana|'
                         r'solda|esfera|esf[ée]rica|gaveta|flex[íi]vel|r[íi]gido|Ø\s?\d+|\d+(?:[.,]\d+)?\s?(?:mm|"))\b')
# faixa de bitola ("3/4" a 1.1/4""); não é faixa a altura de montagem ("caixa 4"x2" a 1,10 m", Obra U 30/11)
FAIXA = re.compile(r'(?:Ø\s?|DN\s?)?\d+(?:\.\d+/\d+|/\d+)?\s?(?:"|mm)\s+a\s+(?:Ø\s?|DN\s?)?\d(?![\d,.]*\s?m\b)')


# T7: valor vazio ou zero que vazou para a descrição ("1,0 mm", "10 mm" e "Ø0,6" passam)
ABERTO = re.compile(r'(?i)a definir|n[ãa]o lid[oa]\b|n[ãa]o identificad|conforme (?:a )?deriva|s[íi]mbolo da prancha|bitolas? conforme')
QUADRO = re.compile(r'(?i)^(?:quadro (?:de distribui|de for[çc]a|geral|q[a-z0-9]{1,4}-)|painel de comando|qta\b)')
INVOLUCRO = re.compile(r'\d+(?:[.,]\d+)?\s?[x×]\s?\d+(?:[.,]\d+)?\s?(?:[x×]\s?\d+(?:[.,]\d+)?)?\s?(?:cm|mm)|m[óo]dulos')
VAZIO = re.compile(r'None|\bnan\b|\{|\}|(?<![\d,.])0\s?mm\b|(?:Ø|ø|DN)\s?0(?![,.\d])')


def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'com bolsa e rosca|\bpvc\b|marrom|\(.*?\)|para registro', ' ', s)
    s = s.replace('dn', ' ').replace('mm', ' ').replace('ø', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def descricoes(wb):
    """Descrições da lista de material consolidada (linha de cabeçalho com «Descrição» e «Unid.»)."""
    for ws in wb.worksheets:
        if not (ws.title.lower().startswith('lista de material') or ws.title.upper() == 'LISTA GLOBAL'):
            continue
        cab = None
        for row in ws.iter_rows(values_only=True):
            if cab is None:
                if any(isinstance(c, str) and c.strip().lower().startswith('descri') for c in row):
                    cab = [str(c or '').strip().lower() for c in row]
                    d = next(i for i, c in enumerate(cab) if c.startswith('descri'))
                    u = next((i for i, c in enumerate(cab) if c.startswith('unid')), None)
                continue
            if isinstance(row[d], str) and u is not None and row[u] not in (None, ''):
                yield row[d].strip(), str(row[u]).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta')
    ap.add_argument('--termos', default='', help='termos proibidos a mais (nomes de outras obras ou clientes), separados por |')
    ap.add_argument('--aceitos', help='arquivo com um trecho por linha: achado que o operador já aceitou (não volta como ERRO)')
    ap.add_argument('--json')
    ap.add_argument('--cadastro-cliente', action='store_true',
                    help='cliente que casa a lista com a base de insumos dele (ConstrutoraC): quadro sem invólucro (T10) é ERRO')
    a = ap.parse_args()
    trechos = [t.strip() for t in open(a.aceitos, encoding='utf-8')] if a.aceitos else []
    trechos = [t for t in trechos if t and not t.startswith('#')]

    def aceito(txt):
        return any(t in txt for t in trechos)

    interno = re.compile(INTERNO + ('|' + a.termos if a.termos else ''), re.I)
    arqs = sorted(glob.glob(os.path.join(a.pasta, 'Levantamento - *.xlsx')) + glob.glob(os.path.join(a.pasta, 'EAP - *.xlsx')))
    if not arqs:
        sys.exit(f'nenhuma planilha "Levantamento - *.xlsx" ou "EAP - *.xlsx" em {a.pasta}')
    A = {k: [] for k in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10')}
    for f in arqs:
        nome = os.path.basename(f)
        wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
        nomes = collections.defaultdict(set)
        for d, u in descricoes(wb):
            if not MED.search(d) and u.lower() not in ('vb', 'verba', 'cj'):
                A['T1'].append([nome, d])
            if PECA.search(d) and not MAT.search(d):
                A['T2'].append([nome, d])
            if not aceito(d) and (FAIXA.search(d) or (ALTERNATIVA.search(d) and not re.search(ALTERNATIVA_OK, d))):
                A['T3'].append([nome, d])
            if not aceito(d) and VAZIO.search(d):
                A['T7'].append([nome, d])
            if not aceito(d) and ABERTO.search(d):
                A['T9'].append([nome, d])
            if not aceito(d) and QUADRO.search(d) and not INVOLUCRO.search(d):
                A['T10'].append([nome, d])
            nomes[norm(d)].add(d)
        A['T4'] += [[nome, sorted(v)] for v in nomes.values() if len(v) > 1]
        wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
        tem_preco = any('orçamento' in n.lower() or 'preço' in n.lower() for n in wb.sheetnames)
        for ws in wb.worksheets:
            for r, row in enumerate(ws.iter_rows(values_only=True), 1):
                for c, v in enumerate(row, 1):
                    if isinstance(v, str) and v.strip() in ERROS_EXCEL:  # valor calculado pelo Excel: fórmula quebrada
                        A['T8'].append([nome, ws.title, r, c, v.strip()])
                        continue
                    if not isinstance(v, str) or v.startswith('='):
                        continue
                    if aceito(v):
                        continue
                    if tem_preco and len(v.strip()) > 24 and re.search(r'(?i)sem pre[çc]o(?!\s+no total)', v) and not re.search(r'(?i)[àa] parte', v):
                        A['T6'].append([nome, ws.title, r, c, v[:160]])
                    m = interno.search(v)
                    if m:
                        A['T5'].append([nome, ws.title, r, c, m.group(0), v[:160]])
    ERR = ('T3', 'T5', 'T6', 'T7', 'T8', 'T9') + (('T10',) if a.cadastro_cliente else ())
    erros = sum(len(A[k]) for k in ERR)
    print(f"{len(arqs)} planilhas · " + ' · '.join(f'{k} {len(v)}' for k, v in A.items()) + f" · {erros} ERRO")
    for k in ERR:
        for x in A[k][:40]:
            print('ERRO', k, ' | '.join(str(y) for y in x))
    for k in ('T1', 'T2', 'T4') + (() if a.cadastro_cliente else ('T10',)):
        for x in A[k][:15]:
            print('aviso', k, ' | '.join(str(y) for y in x))
    if a.json:
        json.dump(A, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if erros else 0)


if __name__ == '__main__':
    main()
