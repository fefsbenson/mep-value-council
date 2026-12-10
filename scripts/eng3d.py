# -*- coding: utf-8 -*-
"""Motor de desenho da squad: axonométrico em SVG (projeção ortográfica, algoritmo do pintor por camada e profundidade).

Para as figuras de reengenharia que muda rota, posição ou montagem (R64.1, R64.7): corte em 3D, vista de quem está no lugar,
percurso entre pavimentos. A geometria entra em metros, lida das plantas e do corte do projeto.

Uso, a partir do roteiro de figura da obra (data/projects/<obra>/reports/<entrega>/work/fig_*.py):
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), *['..'] * 6, 'scripts'))
    import eng3d; eng3d.K = 1.5                      # textos maiores, para a figura que vai em página A4
    from eng3d import Cena, salvar, ajustar
    def montar(c):                                   # c.caixa, c.face, c.linha, c.extr, c.cota, c.rot, c.bola, c.raw
        c.caixa(0, 0, 0, 1, 0.2, 2.9, '#dfe3ea'); return c
    c = ajustar(montar, (60, 60, 1700, 1100), phi=20, eps=12)
    salvar('img/figura.svg', 1760, 1160, c.corpo())  # grava o SVG e o PNG (chrome sem interface só rasteriza)

Molde: data/projects/obra-d/reports/esclarecimento-reengenharias/work/ (fig_ele40_corte3d.py, fig_tel05_shaft.py;
fig_tel05_detalhe.py para vista de frente e corte em SVG direto). Conferência: abrir cada PNG depois de gerar."""
import math, html, os

K = float(os.environ.get('FIG_K', '1'))   # escala de textos, chamadas e afastamentos (variante para página A4)

def _mix(c, f):
    c = c.lstrip('#'); r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    if f >= 0: r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else: r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return '#%02x%02x%02x' % (r, g, b)

class Cena:
    def __init__(s, phi=30, eps=28, esc=60, zex=1.0, ox=0, oy=0):
        s.cp, s.sp = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        s.ce, s.se = math.cos(math.radians(eps)), math.sin(math.radians(eps))
        s.esc, s.zex, s.ox, s.oy = esc, zex, ox, oy
        s.it = []; s.over = []; s.bb = [1e9, 1e9, -1e9, -1e9]; s.setas = set()
    def P(s, x, y, z):
        z *= s.zex
        u = x * s.cp + y * s.sp; t = -x * s.sp + y * s.cp
        return (s.ox + u * s.esc, s.oy - (z * s.ce + t * s.se) * s.esc), (t * s.ce - z * s.se)
    def xy(s, p):
        q = s.P(*p)[0]; b = s.bb
        b[0] = min(b[0], q[0]); b[1] = min(b[1], q[1]); b[2] = max(b[2], q[0]); b[3] = max(b[3], q[1])
        return q
    def _poly(s, pts, fill, stroke, sw, op, dash=None):
        d = ' '.join('%.1f,%.1f' % s.xy(p) for p in pts)
        a = ' stroke-dasharray="%s"' % dash if dash else ''
        return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" opacity="%s" stroke-linejoin="round"%s/>' % (d, fill, stroke, sw, op, a)
    def face(s, pts, fill, stroke='#333', sw=0.8, op=1, lay=0, dash=None, dz=0):
        dep = sum(s.P(*p)[1] for p in pts) / len(pts) + dz
        s.it.append((lay, -dep, s._poly(pts, fill, stroke, sw, op, dash)))
    def caixa(s, x0, y0, z0, x1, y1, z1, cor, stroke='#333', sw=0.8, op=1, lay=0, dash=None, dz=0, topo=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        xf = x1 if s.sp > 0 else x0; yf = y0 if s.cp > 0 else y1
        c = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        dep = s.P(*c)[1] + dz
        g = [s._poly([(xf, y0, z0), (xf, y1, z0), (xf, y1, z1), (xf, y0, z1)], cor if cor == 'none' else _mix(cor, -0.22), stroke, sw, op, dash),
             s._poly([(x0, yf, z0), (x1, yf, z0), (x1, yf, z1), (x0, yf, z1)], cor if cor == 'none' else _mix(cor, -0.10), stroke, sw, op, dash),
             s._poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], topo or (cor if cor == 'none' else _mix(cor, 0.12)), stroke, sw, op, dash)]
        s.it.append((lay, -dep, ''.join(g)))
    def linha(s, pts, cor, sw=2, op=1, lay=0, dash=None, dz=0, cap='round', seta=False):
        dep = sum(s.P(*p)[1] for p in pts) / len(pts) + dz
        d = ' '.join('%.1f,%.1f' % s.xy(p) for p in pts)
        a = ' stroke-dasharray="%s"' % dash if dash else ''
        m = ' marker-end="url(#seta-%s)"' % cor.lstrip('#') if seta else ''
        if seta: s.setas.add(cor)
        s.it.append((lay, -dep, '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" opacity="%s" stroke-linecap="%s" stroke-linejoin="round"%s%s/>' % (d, cor, sw, op, cap, a, m)))
    def extr(s, perfil, eixo, a, b, cor, stroke='#333', sw=0.8, op=1, lay=0, dz=0):
        """Prisma: perfil (p, q) no plano perpendicular ao eixo ('x': (y, z); 'y': (x, z); 'z': (x, y)), extrudado de a até b."""
        p3 = {'z': lambda p, q, w: (p, q, w), 'x': lambda p, q, w: (w, p, q), 'y': lambda p, q, w: (p, w, q)}[eixo]
        A = [p3(p, q, a) for p, q in perfil]; B = [p3(p, q, b) for p, q in perfil]; n = len(perfil)
        ax = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[eixo]
        faces = [(A, ax), (B, ax)]
        for i in range(n):
            f = [A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]]
            u = [f[1][k] - f[0][k] for k in range(3)]; v = [f[2][k] - f[1][k] for k in range(3)]
            faces.append((f, (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])))
        out = []
        for f, (nx, ny, nz) in faces:
            m = (nx * nx + ny * ny + nz * nz) or 1
            sh = 0.12 * nz * nz / m - 0.22 * nx * nx / m - 0.10 * ny * ny / m
            dep = sum(s.P(*q)[1] for q in f) / len(f)
            out.append((-dep, s._poly(f, cor if cor == 'none' else _mix(cor, sh), stroke, sw, op)))
        out.sort(key=lambda t: t[0])
        cen = [sum(c) / (2 * n) for c in zip(*(A + B))]
        s.it.append((lay, -(s.P(*cen)[1] + dz), ''.join(o[1] for o in out)))
    def cota(s, a, b, t, cor='#1c2333', dx=0, dy=0, tam=18, anc='middle', lay=9, sw=1.6):
        """Linha de cota entre dois pontos 3D, com traços nas pontas e o texto no meio."""
        (x0, y0), (x1, y1) = s.xy(a), s.xy(b)
        L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L * 6, (x1 - x0) / L * 6
        s.over.append('<g stroke="%s" stroke-width="%s"><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/></g>'
                      % (cor, sw, x0, y0, x1, y1, x0 - nx, y0 - ny, x0 + nx, y0 + ny, x1 - nx, y1 - ny, x1 + nx, y1 + ny))
        s.txt((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, t, tam=tam, cor=cor, peso=700, anc=anc)
    # ---- sobreposições em coordenadas de tela
    def txt(s, x, y, t, tam=15, cor='#1c2333', peso=400, anc='start', halo=True, it=False):
        h = ' paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"' if halo else ''
        st = ' font-style="italic"' if it else ''
        s.over.append('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" font-weight="%s" text-anchor="%s"%s%s>%s</text>' % (x, y, round(tam * K, 1), cor, peso, anc, h, st, html.escape(t)))
    def rot(s, p3, t, dx=0, dy=0, **k):
        x, y = s.xy(p3); s.txt(x + dx * K, y + dy * K, t, **k)
    def bola(s, p3, n, dx=0, dy=0, cor='#3E527A', r=13):
        x, y = s.xy(p3); bx, by = x + dx * K, y + dy * K; r = r * K
        if dx or dy:
            s.over.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.6"/><circle cx="%.1f" cy="%.1f" r="3.2" fill="%s"/>' % (x, y, bx, by, cor, x, y, cor))
        s.over.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="#fff" stroke-width="2"/><text x="%.1f" y="%.1f" font-size="%s" font-weight="700" fill="#fff" text-anchor="middle">%s</text>' % (bx, by, r, cor, bx, by + 5.2 * K, 15 * K, n))
    def raw(s, svg): s.over.append(svg)
    def corpo(s):
        ms = ''.join('<marker id="seta-%s" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>' % (c.lstrip('#'), c) for c in s.setas)
        return '<defs>%s</defs>' % ms + ''.join(i[2] for i in sorted(s.it, key=lambda i: (i[0], i[1]))) + ''.join(s.over)

def svg(w, h, corpo, fundo='#ffffff'):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="DejaVu Sans, Arial, sans-serif">'
            '<rect width="100%%" height="100%%" fill="%s"/>%s</svg>') % (w, h, w, h, fundo, corpo)

def salvar(caminho_svg, w, h, corpo, escala=2):
    import subprocess, os, tempfile
    open(caminho_svg, 'w', encoding='utf-8').write(svg(w, h, corpo))
    png = caminho_svg[:-4] + '.png'
    htm = tempfile.mktemp(suffix='.html', dir=os.path.dirname(caminho_svg))
    open(htm, 'w', encoding='utf-8').write('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff}</style>' + svg(w, h, corpo))
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=%s' % escala,
                    '--window-size=%d,%d' % (w, h), '--screenshot=' + png, 'file://' + htm], check=True, capture_output=True, timeout=120)
    os.remove(htm)
    return png

def ajustar(montar, alvo, **k):
    """Monta a cena duas vezes: a primeira mede, a segunda encaixa o desenho no retângulo alvo (x0, y0, x1, y1)."""
    c = montar(Cena(esc=100, ox=0, oy=0, **k)); b = c.bb
    e = min((alvo[2] - alvo[0]) / (b[2] - b[0]), (alvo[3] - alvo[1]) / (b[3] - b[1])) * 100
    w, h = (b[2] - b[0]) * e / 100, (b[3] - b[1]) * e / 100
    ox = alvo[0] + ((alvo[2] - alvo[0]) - w) / 2 - b[0] * e / 100
    oy = alvo[1] + ((alvo[3] - alvo[1]) - h) / 2 - b[1] * e / 100
    return montar(Cena(esc=e, ox=ox, oy=oy, **k))
