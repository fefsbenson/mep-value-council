"""Marca da empresa que usa a squad: cores, fontes, logo e dados do responsável técnico.

Os geradores de PDF (relatório técnico e proposta) leem a marca daqui, para sair o mesmo padrão de documento com a
identidade de quem usa. A marca mora em `marca/marca.yaml` na raiz do pacote (ou no caminho de `MVC_MARCA`).

Uso:
  python scripts/marca.py conferir            valida o marca.yaml, o logo e o contraste; imprime o que falta
  python scripts/marca.py amostra [saida.pdf] gera uma página de amostra com cores, fontes e logo, para aprovar
  python scripts/marca.py mostrar             imprime a marca carregada, com as cores derivadas
  python scripts/marca.py logo ARQUIVO        de um logo só, gera a versão clara e a sem fundo em marca/

Nos geradores:
  from marca import carregar
  M = carregar()            # dict com cores (reportlab.lib.colors.Color), fontes registradas, logos e textos
  NAVY = M['cor']['primaria']

Só `primaria` e `acento` são obrigatórias; os demais tons saem derivados delas quando não vierem no arquivo.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PADRAO = os.path.join(RAIZ, 'marca', 'marca.yaml')
EXEMPLO = os.path.join(RAIZ, 'marca', 'marca.exemplo.yaml')

# papel de cada tom (nome no marca.yaml) e como derivar quando ausente: (base, mistura com, fração)
DERIVA = {
    'primaria_escura': ('primaria', '#000000', 0.30),
    'primaria_media':  ('primaria', '#000000', 0.16),
    'acento_claro':    ('acento', '#FFFFFF', 0.28),
    'fundo':           ('primaria', '#FFFFFF', 0.95),
    'cartao':          ('primaria', '#FFFFFF', 0.975),
    'painel':          ('primaria', '#000000', 0.14),
    'texto_claro':     ('primaria', '#FFFFFF', 0.75),
}
FIXAS = {  # cores de estado: iguais em qualquer marca, para o significado não mudar de empresa para empresa
    'ok': '#16A34A', 'nok': '#DC2626', 'atencao': '#CA8A04', 'evidencia': '#0EA5E9', 'segundo_tom': '#1B7F8C',
    'texto': '#1E293B', 'texto_suave': '#64748B', 'linha': '#E2E8F0',
}


def _hex(h):
    h = str(h).strip().lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6 or any(c not in '0123456789abcdefABCDEF' for c in h):
        raise ValueError(f'cor inválida: #{h} (use o formato #RRGGBB)')
    return '#' + h.upper()


def _mistura(a, b, f):
    a, b = _hex(a), _hex(b)
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * f):02X}' for x, y in zip(ca, cb))


def _lum(h):
    def c(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    h = _hex(h)
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b)


def contraste(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _ler_yaml(caminho):
    try:
        import yaml
    except ImportError:
        raise SystemExit('falta o PyYAML: pip install -r requirements.txt')
    with open(caminho, encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def caminho_marca():
    c = os.environ.get('MVC_MARCA') or PADRAO
    return c if os.path.exists(c) else None


def bruto(caminho=None):
    """O marca.yaml como está, com os tons completados (strings #RRGGBB)."""
    caminho = caminho or caminho_marca()
    if not caminho:
        raise FileNotFoundError(
            'marca não configurada: falta marca/marca.yaml. Rode o /mvc-configurar-marca (pede o design system e o logo) '
            'ou copie marca/marca.exemplo.yaml para marca/marca.yaml.')
    d = _ler_yaml(caminho)
    base = os.path.dirname(os.path.abspath(caminho))
    cores = {k: _hex(v) for k, v in (d.get('cores') or {}).items() if v}
    for obrig in ('primaria', 'acento'):
        if obrig not in cores:
            raise ValueError(f'{caminho}: falta cores.{obrig}')
    for k, (origem, com, f) in DERIVA.items():
        cores.setdefault(k, _mistura(cores[origem], com, f))
    for k, v in FIXAS.items():
        cores.setdefault(k, v)
    d['cores'] = cores

    def abs_(p):
        return None if not p else (p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p)))
    logo = d.get('logo') or {}
    d['logo'] = {'sobre_escuro': abs_(logo.get('sobre_escuro')), 'sobre_claro': abs_(logo.get('sobre_claro'))}
    if not d['logo']['sobre_claro']:
        d['logo']['sobre_claro'] = d['logo']['sobre_escuro']
    fontes = d.get('fontes') or {}
    d['fontes'] = {k: abs_(fontes.get(k)) for k in ('texto', 'texto_negrito', 'titulo')}
    d.setdefault('empresa', 'Sua Empresa')
    d.setdefault('responsavel', {})
    d.setdefault('contato', {})
    d['_arquivo'] = os.path.abspath(caminho)
    return d


def carregar(caminho=None):
    """Marca pronta para o reportlab: cores como Color, fontes registradas (nomes em M['fonte'])."""
    from reportlab.lib import colors
    d = bruto(caminho)
    d['cor'] = {k: colors.HexColor(v) for k, v in d['cores'].items()}
    fonte = {'texto': 'Helvetica', 'negrito': 'Helvetica-Bold', 'titulo': 'Helvetica-Bold'}
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        for papel, chave, nome in (('texto', 'texto', 'MarcaTexto'), ('negrito', 'texto_negrito', 'MarcaNegrito'),
                                   ('titulo', 'titulo', 'MarcaTitulo')):
            p = d['fontes'].get(chave)
            if p and os.path.exists(p):
                pdfmetrics.registerFont(TTFont(nome, p))
                fonte[papel] = nome
    except Exception as e:  # fonte ruim não derruba o documento: cai na Helvetica e avisa
        print(f'aviso: fonte da marca não carregou ({e}); usando Helvetica', file=sys.stderr)
    d['fonte'] = fonte
    return d


def nome_empresa(padrao='Sua Empresa'):
    """Nome da empresa para cabeçalhos e metadados; sem marca configurada, devolve o padrão (não para o trabalho)."""
    try:
        d = bruto()
        return d.get('nome_curto') or d['empresa']
    except Exception:
        return padrao


def logo(papel='sobre_escuro'):
    """Caminho do logo da marca ('sobre_escuro' ou 'sobre_claro'), ou '' se não houver."""
    try:
        return bruto()['logo'].get(papel) or ''
    except Exception:
        return ''


def hex_cor(papel, padrao):
    """Cor da marca em hex sem '#', para o openpyxl; sem marca, o padrão."""
    try:
        return bruto()['cores'][papel].lstrip('#')
    except Exception:
        return padrao.lstrip('#')


def conferir(caminho=None):
    d = bruto(caminho)
    c = d['cores']
    probs, avisos = [], []
    for papel, p in d['logo'].items():
        if p and not os.path.exists(p):
            probs.append(f'logo.{papel}: arquivo não encontrado ({p})')
    if not d['logo']['sobre_escuro']:
        avisos.append('sem logo: a capa sai só com o nome da empresa')
    for k, p in d['fontes'].items():
        if p and not os.path.exists(p):
            probs.append(f'fontes.{k}: arquivo não encontrado ({p})')
    pares = [('primaria_escura', '#FFFFFF', 'texto branco sobre a capa'), ('primaria', '#FFFFFF', 'texto branco sobre a faixa'),
             ('fundo', c['texto'], 'texto sobre o fundo das páginas'), ('acento', c['primaria_escura'], 'acento sobre a capa')]
    for cor, outra, uso in pares:
        r = contraste(c[cor], outra)
        alvo = 3.0 if cor == 'acento' else 4.5
        if r < alvo:
            (avisos if r >= 3.0 else probs).append(f'{uso}: contraste {r:.1f} (mínimo {alvo})')
    for k in ('nome', 'registro'):
        if not d['responsavel'].get(k):
            avisos.append(f'responsavel.{k} vazio: o carimbo e a assinatura saem em branco')
    return d, probs, avisos


def amostra(saida, caminho=None):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    M = carregar(caminho)
    W, H = A4
    cv = canvas.Canvas(saida, pagesize=A4)
    cv.setFillColor(M['cor']['primaria_escura']); cv.rect(0, H - 300, W, 300, fill=1, stroke=0)
    lg = M['logo']['sobre_escuro']
    if lg and os.path.exists(lg):
        cv.drawImage(lg, 40, H - 110, width=160, height=60, preserveAspectRatio=True, mask='auto', anchor='sw')
    cv.setFillColor(colors_white()); cv.setFont(M['fonte']['titulo'], 28); cv.drawString(40, H - 180, 'Relatório técnico')
    cv.setFillColor(M['cor']['acento']); cv.setFont(M['fonte']['texto'], 13); cv.drawString(40, H - 205, M['empresa'])
    y = H - 360
    for k, v in M['cores'].items():
        cv.setFillColor(M['cor'][k]); cv.rect(40, y, 40, 18, fill=1, stroke=0)
        cv.setFillColor(M['cor']['texto']); cv.setFont(M['fonte']['texto'], 10); cv.drawString(90, y + 5, f'{k}  {v}')
        y -= 24
    r = M['responsavel']
    cv.setFont(M['fonte']['negrito'], 10); cv.drawString(320, H - 360, 'Responsável técnico')
    cv.setFont(M['fonte']['texto'], 10)
    cv.drawString(320, H - 376, f"{r.get('nome') or '(vazio)'} · {r.get('registro') or '(sem registro)'}")
    cv.showPage(); cv.save()
    return saida


def logo_variantes(entrada, pasta=None):
    """De um logo só, faz as duas versões que os documentos usam: clara (capa escura) e escura (páginas claras).
    Fundo branco ou quase branco vira transparente; a forma do logo fica, só a cor muda. Devolve (claro, escuro)."""
    from PIL import Image
    pasta = pasta or os.path.join(RAIZ, 'marca')
    os.makedirs(pasta, exist_ok=True)
    im = Image.open(entrada).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and min(r, g, b) >= 240:          # fundo branco do JPG/PNG sem transparência
                px[x, y] = (r, g, b, 0)
    base = os.path.splitext(os.path.basename(entrada))[0]
    saidas = []
    for nome, cor in (('claro', (255, 255, 255)), ('escuro', None)):
        out = im.copy()
        if cor:
            q = out.load()
            for y in range(out.height):
                for x in range(out.width):
                    a = q[x, y][3]
                    q[x, y] = cor + (a,)
        caminho = os.path.join(pasta, f'{base}-{nome}.png')
        out.save(caminho)
        saidas.append(caminho)
    return tuple(saidas)


def colors_white():
    from reportlab.lib import colors
    return colors.white


if __name__ == '__main__':
    acao = sys.argv[1] if len(sys.argv) > 1 else 'conferir'
    if acao == 'conferir':
        try:
            d, probs, avisos = conferir()
        except (FileNotFoundError, ValueError) as e:
            print(f'FALTA: {e}'); sys.exit(1)
        print(f"marca: {d['empresa']} ({d['_arquivo']})")
        for a in avisos:
            print(f'  aviso: {a}')
        for p in probs:
            print(f'  ERRO:  {p}')
        print('MARCA OK' if not probs else 'MARCA COM ERRO'); sys.exit(1 if probs else 0)
    elif acao == 'amostra':
        print(amostra(sys.argv[2] if len(sys.argv) > 2 else os.path.join(RAIZ, 'marca', 'amostra-marca.pdf')))
    elif acao == 'logo':
        if len(sys.argv) < 3:
            print('uso: python scripts/marca.py logo ARQUIVO_DO_LOGO'); sys.exit(2)
        claro, escuro = logo_variantes(sys.argv[2])
        print(f'sobre_escuro: {os.path.basename(claro)}   (versão clara, para a capa)')
        print(f'sobre_claro:  {os.path.basename(escuro)}   (versão original sem fundo, para páginas claras)')
    elif acao == 'mostrar':
        d = bruto()
        print(d['empresa'], d['_arquivo'])
        for k, v in d['cores'].items():
            print(f'  {k:16} {v}')
        print('  logo', d['logo']); print('  fontes', d['fontes']); print('  responsavel', d['responsavel'])
    else:
        print(__doc__); sys.exit(2)
