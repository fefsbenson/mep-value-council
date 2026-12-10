"""Ferramentas de pacote xlsx do motor: editar a planilha do cliente pelo XML do próprio arquivo, sem Excel e sem perder
formatação, desenho do cabeçalho, nomes definidos e impressão (fase B da ARQUITETURA-ALVO, escritor de bases).

Origem: preparar_bases.py do Obra U, adaptado no Obra P2 (data/projects/*/levantamento*/r00/integracao/preparar_bases.py). As duas
obras tinham cópias com ~180 linhas diferentes; aqui fica a parte genérica, sem mudança de lógica:
  Pacote          o .xlsx em memória (ordem dos membros preservada), abas, relações, tipos de conteúdo, salvar
  inserir_colunas insere colunas com deslocamento de fórmulas, mesclas, seleções, filtros, validações e larguras
  copiar_aba      copia uma aba com o desenho (cabeçalho com logo e caixas), a impressora e os nomes definidos locais
  apagar_aba      remove uma aba e o que só ela usava; coletar() limpa o que ficou sem referência e a cadeia de cálculo
  texto_celula, congelar, desloca_desenho, texto_caixa, app_xml, validar
O que é da obra (quais locais, quais colunas novas, o texto da caixa) fica em scripts/motor/bases.py, pela configuração.
"""
import collections
import html
import os
import re
import shutil
import xml.parsers.expat
import zipfile

CT_SHEET = "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"
CT_DRAW = "application/vnd.openxmlformats-officedocument.drawing+xml"
T_SHEET = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"


def N(col):
    n = 0
    for ch in col: n = n * 26 + ord(ch) - 64
    return n


def L(n):
    s = ""
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s


def esc(t):
    return html.escape(str(t), quote=True).replace("&#x27;", "&apos;")








# ------------------------------------------------------------------ pacote xlsx em memória (ordem dos membros preservada)
class Pacote:
    def __init__(self, path):
        with zipfile.ZipFile(path) as z:
            self.p = collections.OrderedDict((i.filename, z.read(i.filename)) for i in z.infolist())

    def txt(self, n): return self.p[n].decode("utf-8")

    def put(self, n, s): self.p[n] = s.encode("utf-8") if isinstance(s, str) else s

    def rels_de(self, parte):
        d, b = os.path.split(parte); return f"{d}/_rels/{b}.rels"

    def alvo(self, parte, target):
        if target.startswith("/"): return target.lstrip("/")
        return os.path.normpath(os.path.join(os.path.dirname(parte), target)).replace("\\", "/")

    def abas(self):
        wb = self.txt("xl/workbook.xml"); rels = self.txt("xl/_rels/workbook.xml.rels"); out = []
        for m in re.finditer(r"<sheet\b[^>]*/>", wb):
            el = m.group(0); rid = re.search(r'r:id="([^"]+)"', el).group(1)
            t = re.search(r'<Relationship [^>]*Id="%s"[^>]*/>' % re.escape(rid), rels).group(0)
            out.append({"nome": html.unescape(re.search(r'name="([^"]*)"', el).group(1)), "id": int(re.search(r'sheetId="(\d+)"', el).group(1)),
                        "rid": rid, "el": el, "parte": self.alvo("xl/workbook.xml", re.search(r'Target="([^"]+)"', t).group(1))})
        return out

    def aba(self, nome):
        for a in self.abas():
            if a["nome"] == nome: return a
        raise SystemExit(f"aba não encontrada: {nome!r}")

    def ct_override(self, parte, ct):
        c = self.txt("[Content_Types].xml")
        if f'PartName="/{parte}"' not in c:
            self.put("[Content_Types].xml", c.replace("</Types>", f'<Override PartName="/{parte}" ContentType="{ct}"/></Types>'))

    def proximo(self, prefixo, ext):
        ns = [int(m.group(1)) for n in self.p for m in [re.match(re.escape(prefixo) + r"(\d+)\." + ext + "$", n)] if m]
        return max(ns or [0]) + 1

    def salvar(self, out):
        tmp = out + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for n, b in self.p.items():
                zi = zipfile.ZipInfo(n, date_time=(2026, 11, 17, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; zo.writestr(zi, b)
        shutil.move(tmp, out)


# ------------------------------------------------------------------ deslocamento de colunas (referências A1)
REF = re.compile(r"(?<![A-Za-z_!.'\d$])(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(A-Za-z_])")


def mapa_col(ini, n):
    return lambda c: c + n if c >= ini else c


def desloca_formula(f, mc):
    return REF.sub(lambda m: f"{m.group(1)}{L(mc(N(m.group(2))))}{m.group(3)}{m.group(4)}", f)


def desloca_ref(ref, mc):
    def um(t):
        return re.sub(r"(\$?)([A-Z]{1,3})(\$?)(\d*)", lambda m: f"{m.group(1)}{L(mc(N(m.group(2))))}{m.group(3)}{m.group(4)}", t)
    return " ".join(um(t) for t in ref.split())


ROW = re.compile(r'<row r="(\d+)"([^>]*?)(?:/>|>(.*?)</row>)', re.S)
CEL = re.compile(r'<c r="([A-Z]+)(\d+)"([^>]*?)(?:/>|>(.*?)</c>)', re.S)


def celulas(corpo):
    return [(m.group(1), m.group(0)) for m in CEL.finditer(corpo or "")]


def cel_nova(ref, s, texto=None):
    st = f' s="{s}"' if s is not None else ""
    if texto: return f'<c r="{ref}"{st} t="inlineStr"><is><t xml:space="preserve">{esc(texto)}</t></is></c>'
    return f'<c r="{ref}"{st}/>'


def estilo(cel_xml):
    m = re.match(r'<c [^>]*?\bs="(\d+)"', cel_xml); return m.group(1) if m else None


def inserir_colunas(x, ini, n, fonte, rotulos=None, mesclar_como=None, larg_de=None):
    """Insere n colunas a partir de `ini` (1 = A). Célula nova = estilo da coluna `fonte` (numeração antiga) da mesma linha;
    `rotulos` {linha: texto} na primeira coluna nova."""
    mc = mapa_col(ini, n); rotulos = rotulos or {}
    def linha(m):
        r = int(m.group(1)); attrs = re.sub(r'\s*spans="[^"]*"', "", m.group(2)); cs = celulas(m.group(3)); base = dict(cs)
        out = []; novos_feitos = False
        def novos():
            src = base.get(L(fonte)); res = []
            for k in range(n):
                ref = f"{L(ini + k)}{r}"
                s = estilo(src) if src is not None else (re.search(r'\bs="(\d+)"', attrs).group(1) if re.search(r'\bs="(\d+)"', attrs) else None)
                res.append(cel_nova(ref, s, rotulos.get(r) if k == 0 else None))
            return res
        for col, cx in cs:
            c = N(col)
            if c >= ini and not novos_feitos: out += novos(); novos_feitos = True
            if c >= ini:
                cx = re.sub(r'^<c r="[A-Z]+(\d+)"', lambda q: f'<c r="{L(mc(c))}{q.group(1)}"', cx)
                cx = re.sub(r"(<f\b[^>]*>)(.*?)(</f>)", lambda q: q.group(1) + desloca_formula(q.group(2), mc) + q.group(3), cx, flags=re.S)
                cx = re.sub(r'(<f\b[^>]*\bref=")([^"]+)"', lambda q: q.group(1) + desloca_ref(q.group(2), mc) + '"', cx)
            else:
                cx = re.sub(r"(<f\b[^>]*>)(.*?)(</f>)", lambda q: q.group(1) + desloca_formula(q.group(2), mc) + q.group(3), cx, flags=re.S)
            out.append(cx)
        if not novos_feitos and (base.get(L(fonte)) is not None or r in rotulos): out += novos()
        return f'<row r="{r}"{attrs}>' + "".join(out) + "</row>" if out else f'<row r="{r}"{attrs}/>'
    x = re.sub(r"<sheetData>(.*?)</sheetData>", lambda m: "<sheetData>" + ROW.sub(linha, m.group(1)) + "</sheetData>", x, flags=re.S)
    x = re.sub(r'(<mergeCell ref=")([^"]+)"', lambda q: q.group(1) + desloca_ref(q.group(2), mc) + '"', x)
    if mesclar_como:
        add = "".join(f'<mergeCell ref="{L(ini)}{a}:{L(ini)}{b}"/>' for a, b in mesclar_como)
        if "<mergeCells" in x:
            x = re.sub(r"</mergeCells>", add + "</mergeCells>", x, count=1)
            x = re.sub(r'<mergeCells count="\d+"', lambda q: f'<mergeCells count="{len(re.findall("<mergeCell ", x))}"', x)
    for at in ("sqref", "activeCell", "topLeftCell"):
        x = re.sub(r'(\b%s=")([^"]+)"' % at, lambda q: q.group(1) + desloca_ref(q.group(2), mc) + '"', x)
    x = re.sub(r"(<xm:sqref>)([^<]+)(</xm:sqref>)", lambda q: q.group(1) + desloca_ref(q.group(2), mc) + q.group(3), x)
    x = re.sub(r'(<(?:autoFilter|hyperlink)\b[^>]*\bref=")([^"]+)"', lambda q: q.group(1) + desloca_ref(q.group(2), mc) + '"', x)
    x = re.sub(r'(<dimension ref=")([^"]+)"', lambda q: q.group(1) + desloca_ref(q.group(2), mc) + '"', x)
    x = re.sub(r"(<formula>)(.*?)(</formula>)", lambda q: q.group(1) + desloca_formula(q.group(2), mc) + q.group(3), x, flags=re.S)
    def cols(m):
        defs = []
        for d in re.findall(r"<col [^>]*/>", m.group(1)):
            a, b = int(re.search(r'min="(\d+)"', d).group(1)), int(re.search(r'max="(\d+)"', d).group(1))
            mk = lambda a_, b_: re.sub(r'max="\d+"', f'max="{b_}"', re.sub(r'min="\d+"', f'min="{a_}"', d))
            if b < ini: defs.append((a, mk(a, b)))
            elif a >= ini: defs.append((min(a + n, 16384), mk(min(a + n, 16384), min(b + n, 16384))))
            else:
                defs.append((a, mk(a, ini - 1))); defs.append((ini + n, mk(ini + n, min(b + n, 16384))))
        modelo = next((d for a_, d in defs if int(re.search(r'min="(\d+)"', d).group(1)) <= mc(larg_de or ini) <= int(re.search(r'max="(\d+)"', d).group(1))), None)
        if modelo:
            nd = re.sub(r'\s*hidden="1"', "", re.sub(r'max="\d+"', f'max="{ini + n - 1}"', re.sub(r'min="\d+"', f'min="{ini}"', modelo)))
            nd = re.sub(r'\s*outlineLevel="\d+"', "", nd)
            defs.append((ini, nd))
        defs = [d for d in defs if int(re.search(r'max="(\d+)"', d[1]).group(1)) <= 16384 and int(re.search(r'min="(\d+)"', d[1]).group(1)) <= int(re.search(r'max="(\d+)"', d[1]).group(1))]
        return "<cols>" + "".join(d for _, d in sorted(defs, key=lambda t: t[0])) + "</cols>"
    return re.sub(r"<cols>(.*?)</cols>", cols, x, flags=re.S)


def texto_celula(x, ref, texto):
    """Troca o conteúdo da célula `ref` (mantém o estilo) por texto em linha."""
    m = re.search(r'<c r="%s"([^>]*?)(?:/>|>.*?</c>)' % ref, x, re.S)
    if not m: raise SystemExit(f"célula {ref} não existe na aba-modelo")
    s = re.search(r'\bs="(\d+)"', m.group(1)); s = s.group(1) if s else None
    return x[:m.start()] + cel_nova(ref, s, texto) + x[m.end():]


def congelar(x, xs, ys, top):
    """Painel congelado: xs colunas e ys linhas; seleção no canto de cima da área livre."""
    def sv(m):
        a = m.group(0)
        a = re.sub(r"<pane [^>]*/>", f'<pane xSplit="{xs}" ySplit="{ys}" topLeftCell="{top}" activePane="bottomRight" state="frozen"/>', a)
        a = re.sub(r"<selection [^>]*/>", "", a)
        a = a.replace("</sheetView>", f'<selection pane="topRight"/><selection pane="bottomLeft"/><selection pane="bottomRight" activeCell="{top}" sqref="{top}"/></sheetView>')
        return a
    return re.sub(r"<sheetView\b.*?</sheetView>", sv, x, count=1, flags=re.S)


def desloca_desenho(d, ini, n):
    """Âncoras do desenho (coluna 0 = A) acompanham a inserção."""
    return re.sub(r"(<xdr:(?:from|to)><xdr:col>)(\d+)(</xdr:col>)", lambda q: q.group(1) + str(int(q.group(2)) + n if int(q.group(2)) + 1 >= ini else int(q.group(2))) + q.group(3), d)


def texto_caixa(d, nome_caixa, novo):
    """Troca o texto da caixa do cabeçalho `nome_caixa` (mantém o rótulo da 1ª linha quando a caixa tem rótulo + valor)."""
    def anc(m):
        a = m.group(0)
        if f'name="{nome_caixa}"' not in a: return a
        ts = re.findall(r"<a:t>(.*?)</a:t>", a, re.S)
        if not ts: return a
        junto = html.unescape("".join(ts)); val = (junto.split("\n", 1)[0] + "\n" + novo) if "\n" in junto else novo
        k = [0]
        def t(q):
            k[0] += 1; return f"<a:t>{esc(val) if k[0] == 1 else ''}</a:t>"
        return re.sub(r"<a:t>.*?</a:t>", t, a, flags=re.S)
    return re.sub(r"<xdr:(?:twoCellAnchor|oneCellAnchor|absoluteAnchor)\b.*?</xdr:(?:twoCellAnchor|oneCellAnchor|absoluteAnchor)>", anc, d, flags=re.S)


# ------------------------------------------------------------------ operações de aba (workbook, relações, nomes definidos)
def reindexar_nomes(pk, ordem_antes, extra=()):
    wb = pk.txt("xl/workbook.xml"); ordem = [a["rid"] for a in pk.abas()]
    def dn(m):
        el = m.group(0); l_ = re.search(r'localSheetId="(\d+)"', el)
        if not l_: return el
        rid = ordem_antes[int(l_.group(1))]
        if rid not in ordem: return ""
        return el.replace(l_.group(0), f'localSheetId="{ordem.index(rid)}"')
    wb = re.sub(r"<definedName\b[^>]*>.*?</definedName>", dn, wb, flags=re.S)
    for rid, el in extra:
        el = re.sub(r'(<definedName name="[^"]*")', lambda q: q.group(1) + f' localSheetId="{ordem.index(rid)}"', el, count=1)   # ordem dos atributos que o preenchedor espera
        wb = wb.replace("</definedNames>", el + "</definedNames>") if "</definedNames>" in wb else wb.replace("</sheets>", "</sheets><definedNames>" + el + "</definedNames>")
    wb = re.sub(r'(<workbookView\b[^>]*?)\s(?:activeTab|firstSheet)="\d+"', r"\1", wb)
    wb = re.sub(r'(<workbookView\b[^>]*?)\s(?:activeTab|firstSheet)="\d+"', r"\1", wb)
    pk.put("xl/workbook.xml", wb)


def copiar_aba(pk, modelo, novo, depois_de, transformar=None, transformar_desenho=None):
    abas = pk.abas(); ordem_antes = [a["rid"] for a in abas]; m = pk.aba(modelo)
    ns = pk.proximo("xl/worksheets/sheet", "xml"); parte = f"xl/worksheets/sheet{ns}.xml"
    x = pk.txt(m["parte"]).replace(' tabSelected="1"', ""); x = re.sub(r'\s*codeName="[^"]*"', "", x)
    rr = pk.rels_de(m["parte"])
    if rr in pk.p:
        rels = pk.txt(rr); novos = []
        for rel in re.findall(r"<Relationship [^>]*/>", rels):
            tipo = re.search(r'Type="[^"]*/(\w+)"', rel).group(1); alvo = pk.alvo(m["parte"], re.search(r'Target="([^"]+)"', rel).group(1))
            if tipo == "drawing":
                nd = pk.proximo("xl/drawings/drawing", "xml"); dp = f"xl/drawings/drawing{nd}.xml"; d = pk.txt(alvo)
                pk.put(dp, transformar_desenho(d) if transformar_desenho else d)
                if pk.rels_de(alvo) in pk.p: pk.put(pk.rels_de(dp), pk.p[pk.rels_de(alvo)])
                pk.ct_override(dp, CT_DRAW); novos.append(re.sub(r'Target="[^"]+"', f'Target="../drawings/drawing{nd}.xml"', rel))
            elif tipo == "printerSettings":
                npr = pk.proximo("xl/printerSettings/printerSettings", "bin"); pp = f"xl/printerSettings/printerSettings{npr}.bin"
                pk.put(pp, pk.p[alvo]); novos.append(re.sub(r'Target="[^"]+"', f'Target="../printerSettings/printerSettings{npr}.bin"', rel))
            elif tipo in ("comments", "vmlDrawing"):
                x = re.sub(r"<legacyDrawing [^>]*/>", "", x)
            else:
                raise SystemExit(f"{modelo}: relação não suportada na cópia: {tipo}")
        pk.put(pk.rels_de(parte), re.sub(r"<Relationship [^>]*/>", "", rels).replace("</Relationships>", "") + "".join(novos) + "</Relationships>")
    pk.put(parte, transformar(x) if transformar else x)
    pk.ct_override(parte, CT_SHEET)
    wr = pk.txt("xl/_rels/workbook.xml.rels")
    rid = "rId" + str(max(int(r) for r in re.findall(r'Id="rId(\d+)"', wr)) + 1)
    pk.put("xl/_rels/workbook.xml.rels", wr.replace("</Relationships>", f'<Relationship Id="{rid}" Type="{T_SHEET}" Target="worksheets/sheet{ns}.xml"/></Relationships>'))
    wb = pk.txt("xl/workbook.xml"); sid = max(a["id"] for a in abas) + 1
    el = f'<sheet name="{esc(novo)}" sheetId="{sid}" r:id="{rid}"/>'
    ref = pk.aba(depois_de)["el"]; wb = wb.replace(ref, ref + el, 1); pk.put("xl/workbook.xml", wb)
    idx = ordem_antes.index(m["rid"]); extra = []
    q_old = "'" + esc(modelo).replace("'", "''") + "'!"; q_new = "'" + esc(novo).replace("'", "''") + "'!"
    for d in re.findall(r"<definedName\b[^>]*>.*?</definedName>", wb, re.S):
        if f'localSheetId="{idx}"' in d:
            dd = re.sub(r'\s*localSheetId="\d+"', "", d).replace(q_old, q_new)
            if esc(modelo) + "!" in dd and q_old not in d: dd = dd.replace(esc(modelo) + "!", q_new)
            extra.append((rid, dd))
    reindexar_nomes(pk, ordem_antes, extra)
    return parte


def alcancaveis(pk):
    vistos, fila = set(), []
    for t in re.findall(r'Target="([^"]+)"', pk.txt("_rels/.rels")): fila.append(t.lstrip("/"))
    while fila:
        p = fila.pop()
        if p in vistos or p not in pk.p: continue
        vistos.add(p); rr = pk.rels_de(p)
        if rr in pk.p:
            for rel in re.findall(r"<Relationship [^>]*/>", pk.txt(rr)):
                if 'TargetMode="External"' in rel: continue
                fila.append(pk.alvo(p, re.search(r'Target="([^"]+)"', rel).group(1)))
    return vistos


def apagar_aba(pk, nome):
    ordem_antes = [a["rid"] for a in pk.abas()]; a = pk.aba(nome)
    wb = pk.txt("xl/workbook.xml").replace(a["el"], "")
    qn = ("'" + esc(nome).replace("'", "''") + "'!", esc(nome) + "!")
    wb = re.sub(r"<definedName\b[^>]*>.*?</definedName>", lambda m_: "" if any(q in m_.group(0) for q in qn) else m_.group(0), wb, flags=re.S)
    pk.put("xl/workbook.xml", wb)
    pk.put("xl/_rels/workbook.xml.rels", re.sub(r'<Relationship [^>]*Id="%s"[^>]*/>' % re.escape(a["rid"]), "", pk.txt("xl/_rels/workbook.xml.rels")))
    reindexar_nomes(pk, ordem_antes)
    coletar(pk)


def coletar(pk):
    """Remove o que ficou sem referência (aba apagada, seu desenho, impressora) e a cadeia de cálculo (recalcula ao abrir)."""
    if "xl/calcChain.xml" in pk.p:
        pk.p.pop("xl/calcChain.xml")
        pk.put("xl/_rels/workbook.xml.rels", re.sub(r'<Relationship [^>]*calcChain[^>]*/>', "", pk.txt("xl/_rels/workbook.xml.rels")))
    vivos = alcancaveis(pk)
    for n in list(pk.p):
        if n == "[Content_Types].xml" or n.endswith(".rels"): continue
        if n not in vivos: pk.p.pop(n)
    for n in list(pk.p):
        if n.endswith(".rels") and n != "_rels/.rels":
            dono = n.replace("_rels/", "")[:-5]
            if dono not in pk.p: pk.p.pop(n)
    c = pk.txt("[Content_Types].xml")
    c = re.sub(r'<Override PartName="/([^"]+)"[^>]*/>', lambda m_: m_.group(0) if m_.group(1) in pk.p else "", c)
    pk.put("[Content_Types].xml", c)


def app_xml(pk):
    if "docProps/app.xml" not in pk.p: return
    nomes = [a["nome"] for a in pk.abas()]; x = pk.txt("docProps/app.xml")
    rot = re.search(r"<HeadingPairs>.*?<vt:lpstr>(.*?)</vt:lpstr>", x, re.S); rot = rot.group(1) if rot else "Planilhas"
    hp = f'<HeadingPairs><vt:vector size="2" baseType="variant"><vt:variant><vt:lpstr>{rot}</vt:lpstr></vt:variant><vt:variant><vt:i4>{len(nomes)}</vt:i4></vt:variant></vt:vector></HeadingPairs>'
    tp = f'<TitlesOfParts><vt:vector size="{len(nomes)}" baseType="lpstr">' + "".join(f"<vt:lpstr>{esc(n)}</vt:lpstr>" for n in nomes) + "</vt:vector></TitlesOfParts>"
    x = re.sub(r"<HeadingPairs>.*?</HeadingPairs>", hp, x, flags=re.S); x = re.sub(r"<TitlesOfParts>.*?</TitlesOfParts>", tp, x, flags=re.S)
    x = re.sub(r"<Company>.*?</Company>", "<Company></Company>", x, flags=re.S)
    pk.put("docProps/app.xml", x)


def validar(pk):
    for n, b in pk.p.items():
        if n.endswith((".xml", ".rels", ".vml")): xml.parsers.expat.ParserCreate().Parse(b, True)
    c = pk.txt("[Content_Types].xml"); defs = set(re.findall(r'<Default Extension="([^"]+)"', c))
    for n in pk.p:
        if n == "[Content_Types].xml": continue
        if f'PartName="/{n}"' not in c and n.rsplit(".", 1)[-1] not in defs: raise SystemExit(f"sem tipo de conteúdo: {n}")
    for n in [n for n in pk.p if n.endswith(".rels")]:
        dono = "" if n == "_rels/.rels" else n.replace("_rels/", "")[:-5]
        for rel in re.findall(r"<Relationship [^>]*/>", pk.txt(n)):
            if 'TargetMode="External"' in rel: continue
            t = re.search(r'Target="([^"]+)"', rel).group(1); alvo = t.lstrip("/") if (t.startswith("/") or not dono) else pk.alvo(dono, t)
            if alvo not in pk.p: raise SystemExit(f"relação sem alvo: {n} → {t}")

# ---------------------------------------------------------------- impressão e colunas (do integrador do Obra P2, sem mudança de lógica)
def ocultar_colunas(x, a, b_):
    """Oculta as colunas a..b_ (folhas sem uso): divide as definições que atravessam a faixa."""
    if a > b_: return x
    def cols(m):
        out = []
        for d in re.findall(r"<col [^>]*/>", m.group(1)):
            lo, hi = int(re.search(r'min="(\d+)"', d).group(1)), int(re.search(r'max="(\d+)"', d).group(1))
            mk = lambda a_, b2, h: (lambda s: (s if 'hidden="1"' in s else s.replace("<col ", '<col hidden="1" ', 1)) if h else re.sub(r'\s*hidden="1"', "", s))(
                re.sub(r'max="\d+"', f'max="{b2}"', re.sub(r'min="\d+"', f'min="{a_}"', d)))
            if hi < a or lo > b_: out.append((lo, d)); continue
            if lo < a: out.append((lo, mk(lo, a - 1, 'hidden="1"' in d)))
            out.append((max(lo, a), mk(max(lo, a), min(hi, b_), True)))
            if hi > b_: out.append((b_ + 1, mk(b_ + 1, hi, 'hidden="1"' in d)))
        return "<cols>" + "".join(d for _, d in sorted(out)) + "</cols>"
    return re.sub(r"<cols>(.*?)</cols>", cols, x, flags=re.S)


def largura(x, col, w):
    """Largura da coluna `col` (número) = w, dividindo a definição que a contém."""
    def cols(m):
        out = []
        for d in re.findall(r"<col [^>]*/>", m.group(1)):
            lo, hi = int(re.search(r'min="(\d+)"', d).group(1)), int(re.search(r'max="(\d+)"', d).group(1))
            mk = lambda a_, b_, ww=None: (lambda s_: re.sub(r'width="[^"]*"', f'width="{ww}"', s_) if ww else s_)(re.sub(r'max="\d+"', f'max="{b_}"', re.sub(r'min="\d+"', f'min="{a_}"', d)))
            if hi < col or lo > col: out.append((lo, d)); continue
            if lo < col: out.append((lo, mk(lo, col - 1)))
            out.append((col, mk(col, col, w)))
            if hi > col: out.append((col + 1, mk(col + 1, hi)))
        return "<cols>" + "".join(d for _, d in sorted(out)) + "</cols>"
    return re.sub(r"<cols>(.*?)</cols>", cols, x, flags=re.S)


def pagina(pk, nome, orient, titulos=None):
    """Impressão: 1 página de largura × quantas de altura forem precisas (a base vinha com tudo numa página A4), orientação e
    linhas de título repetidas em cada página."""
    a = pk.aba(nome); x = pk.txt(a["parte"])
    def ps(m):
        t = m.group(0)
        for k, v in (("orientation", orient), ("fitToWidth", "1"), ("fitToHeight", "0"), ("paperSize", "9")):
            t = re.sub(r'\b%s="[^"]*"' % k, f'{k}="{v}"', t) if f'{k}="' in t else t.replace("<pageSetup ", f'<pageSetup {k}="{v}" ', 1)
        return t
    if "<pageSetup" in x: x = re.sub(r"<pageSetup\b[^>]*/>", ps, x)
    else: x = re.sub(r"(<pageMargins\b[^>]*/>)", lambda m: m.group(1) + f'<pageSetup paperSize="9" orientation="{orient}" fitToWidth="1" fitToHeight="0"/>', x, count=1)
    if "<pageSetUpPr" in x: x = re.sub(r"<pageSetUpPr\b[^>]*/>", '<pageSetUpPr fitToPage="1"/>', x)
    elif re.search(r"<sheetPr\b[^>]*/>", x): x = re.sub(r"<sheetPr\b([^>]*)/>", r'<sheetPr\1><pageSetUpPr fitToPage="1"/></sheetPr>', x, count=1)
    elif "<sheetPr" in x: x = x.replace("</sheetPr>", '<pageSetUpPr fitToPage="1"/></sheetPr>', 1)
    else: x = re.sub(r"(<worksheet\b[^>]*>)", r'\1<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>', x, count=1)
    pk.put(a["parte"], x)
    if titulos:
        wb = pk.txt("xl/workbook.xml"); i = [a_["nome"] for a_ in pk.abas()].index(nome); q = "'" + esc(nome).replace("'", "''") + "'"
        wb = re.sub(r'<definedName name="_xlnm\.Print_Titles" localSheetId="%d"[^>]*>[^<]*</definedName>' % i, "", wb)
        wb = wb.replace("</definedNames>", f'<definedName name="_xlnm.Print_Titles" localSheetId="{i}">{q}!${titulos[0]}:${titulos[1]}</definedName></definedNames>')
        pk.put("xl/workbook.xml", wb)


def area_impressao(pk, nome, ate_col, ate_linha):
    wb = pk.txt("xl/workbook.xml"); i = [a["nome"] for a in pk.abas()].index(nome)
    q = "'" + esc(nome).replace("'", "''") + "'"
    novo = f'<definedName name="_xlnm.Print_Area" localSheetId="{i}">{q}!$A$1:${ate_col}${ate_linha}</definedName>'
    rx = r'<definedName name="_xlnm\.Print_Area" localSheetId="%d"[^>]*>[^<]*</definedName>' % i
    if re.search(rx, wb):
        ini = re.search(r"!(\$[A-Z]+)\$1:", re.search(rx, wb).group(0)); col0 = ini.group(1) if ini else "$A"
        wb = re.sub(rx, lambda _: novo.replace("!$A$1:", f"!{col0}$1:"), wb)
    else: wb = wb.replace("</definedNames>", novo + "</definedNames>")
    pk.put("xl/workbook.xml", wb)
