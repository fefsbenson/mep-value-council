# -*- coding: utf-8 -*-
"""
dwg_ler.py — leitura de DWG para análise de projeto (MEP Value Council).

Faz com DWG o que o conselho faz com PDF (citar texto, ler prancha, recortar trecho) e
mais: conta blocos e mede comprimentos por camada direto da geometria.

USO
  dwg_ler.py inventario   ARQ                       pranchas, viewports, escala, unidade, xrefs
  dwg_ler.py textos       ARQ [--layout L] [--grep RE] [--json]
  dwg_ler.py blocos       ARQ [--layout L] [--grep RE]
  dwg_ler.py comprimentos ARQ [--layout L] [--grep RE] [--fator M]
  dwg_ler.py prancha      ARQ [--layout L] [--saida X.pdf] [--png --dpi 110]
  dwg_ler.py recorte      ARQ --layout L --regiao fx0,fy0,fx1,fy1 [--dpi 300] [--saida X.png]
  dwg_ler.py recorte      ARQ --janela x0,y0,x1,y1 [--dpi 200]          (coordenadas do model space)
  dwg_ler.py legenda      ARQ [--layout L] [--saida PREFIXO]   acha e recorta as legendas (leitura visual)
  dwg_ler.py validar      ARQ --pdf ARQ.pdf          compara com o PDF plotado (regressão)
  dwg_ler.py lote         PASTA                     converte + indexa todos os DWG (cache)
  dwg_ler.py comparar     REV_A REV_B [--chave TAG] [--texto-tag RE] [--layout L] [--tolerancia T] [--json]
                          o que mudou entre revisões, casando por TAG (atributo ou texto), não por posição
  dwg_ler.py sql          ARQ "SELECT ..." [--layout L] [--json]   consulta só de leitura (SQLite em memória)

ARQ = .dwg (convertido e indexado com cache em ~/.cache/dwg-ler) ou .dxf.
--layout L: nome da prancha; se omitido e houver uma só, usa ela. Restringe ao que a prancha
MOSTRA (janela e polígono de cada viewport, sem camadas congeladas na viewport).
--regiao: fração da folha (0..1, origem no canto superior esquerdo), como recortar um PDF.

O que o leitor respeita (iguais ao AutoCAD na impressão):
  camada desligada / congelada / não plotável · congelada só naquela viewport · congelada só no
  papel · camada congelada de um bloco esconde o bloco inteiro · estados de visibilidade de
  bloco dinâmico (entidades invisible=1) · recorte poligonal de viewport · xref bindada.

Limites conhecidos (declarar ao usar):
  - cores = cores do CAD, não as penas da CTB (no PDF a arquitetura costuma sair cinza);
  - texto anotativo sai com a altura base (um pouco menor que no PDF);
  - xref NÃO bindada = conteúdo fora deste arquivo: o inventário avisa, a leitura não tem;
  - nome de bloco é rótulo, não prova de função (R12.3): conferir na imagem e na legenda.
"""
import argparse
import collections
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import logging

import ezdxf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dwg_indice as di  # noqa: E402

logging.getLogger("ezdxf").setLevel(logging.ERROR)
# Conversores de DWG: ODA File Converter (principal, gratuito) e LibreDWG (reserva). Instalados pelo
# ferramentas/instalar.py; achados pela variável, pelo PATH ou nos locais padrão de Windows, Mac e Linux.
RAIZ_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
CACHE = di.CACHE


def _achar_oda():
    import glob as _g
    cands = [os.environ.get("ODA_CONVERTER", ""), shutil.which("ODAFileConverter") or "",
             os.path.join(RAIZ_REPO, "ferramentas", "bin", "oda", "squashfs-root", "AppRun"),
             os.path.expanduser("~/.local/share/dwg-tools/squashfs-root/AppRun"), "/usr/bin/ODAFileConverter"]
    cands += sorted(_g.glob(r"C:\Program Files\ODA\ODAFileConverter*\ODAFileConverter.exe"), reverse=True)
    cands += ["/Applications/ODAFileConverter.app/Contents/MacOS/ODAFileConverter"]
    return next((c for c in cands if c and os.path.exists(c)), "")


def _achar_libredwg():
    cands = [os.environ.get("LIBREDWG_DWG2DXF", ""), shutil.which("dwg2dxf") or "",
             os.path.join(RAIZ_REPO, "ferramentas", "bin", "libredwg", "bin", "dwg2dxf"),
             os.path.expanduser("~/.local/share/dwg-tools/libredwg/bin/dwg2dxf")]
    return next((c for c in cands if c and os.path.exists(c)), "")


ODA = _achar_oda()
LIBREDWG = _achar_libredwg()
UNIDADES = {0: ("não declarada", None), 1: ("polegada", 0.0254), 2: ("pé", 0.3048),
            4: ("mm", 0.001), 5: ("cm", 0.01), 6: ("m", 1.0)}


def log(*a):
    print(*a, file=sys.stderr)


# ───────────────────────── conversão + índice ─────────────────────────
def _chave(path):
    st = os.stat(path)
    nome = re.sub(r"[^\w.-]+", "_", os.path.splitext(os.path.basename(path))[0])
    h = hashlib.md5(f"{os.path.abspath(path)}|{st.st_size}|{st.st_mtime}".encode()).hexdigest()[:10]
    return f"{nome}.{h}"


def converter(dwg):
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, _chave(dwg) + ".dxf")
    if os.path.exists(out):
        return out
    nome = "entrada"
    if ODA:
        with tempfile.TemporaryDirectory() as tin, tempfile.TemporaryDirectory() as tout:
            shutil.copy(dwg, os.path.join(tin, nome + ".dwg"))
            env = dict(os.environ, DISPLAY=os.environ.get("DISPLAY", ":0"))
            try:
                subprocess.run([ODA, tin, tout, "ACAD2018", "DXB", "0", "1", "*.DWG"],   # DXF binário: −42% disco
                               env=env, capture_output=True, timeout=900)
            except subprocess.TimeoutExpired:
                log("aviso: ODA excedeu o tempo")
            got = os.path.join(tout, nome + ".dxf")
            if os.path.exists(got):
                shutil.move(got, out)
                return out
        log("aviso: ODA não converteu; tentando LibreDWG (reserva)")
    if LIBREDWG:
        subprocess.run([LIBREDWG, "-y", "-o", out, dwg], capture_output=True, timeout=900)
        if os.path.exists(out):
            log("aviso: convertido pelo LibreDWG — conferir textos/blocos contra a imagem")
            return out
    raise SystemExit(f"ERRO: não foi possível converter {dwg}. Instale o ODA File Converter (python ferramentas/instalar.py) "
                     "ou aponte ODA_CONVERTER para o executável.")


def carregar(arq, forcar=False):
    """Devolve (idx, doc_ou_None). O doc só é lido se o índice não estiver em cache."""
    dxf = converter(arq) if arq.lower().endswith(".dwg") else arq
    chave = _chave(arq)
    cache_idx = os.path.join(CACHE, f"{chave}.idx.pkl.gz")
    if os.path.exists(cache_idx) and not forcar:
        import gzip
        import pickle
        with gzip.open(cache_idx, "rb") as f:
            idx = pickle.load(f)
        if idx.get("versao") == di.VERSAO_INDICE:
            return idx
    doc = ezdxf.readfile(dxf)
    idx = di.indexar(doc, chave, forcar=True)
    idx["nomes_efetivos"] = nomes_efetivos(doc)
    _salvar(idx, chave)
    if arq.lower().endswith(".dwg") and dxf.startswith(CACHE) and not os.environ.get("LER_DWG_MANTER_DXF"):
        del doc
        try:
            os.remove(dxf)          # o índice basta; reindexar reconverte (DXF de implantação passa de 200 MB)
        except OSError:
            pass
    return idx


def _salvar(idx, chave):
    import gzip
    import pickle
    with gzip.open(os.path.join(CACHE, f"{chave}.idx.pkl.gz"), "wb", compresslevel=3) as f:
        if "prims_bb" not in idx and idx["prims"]:
            idx["prims_bb"] = di._bboxes(idx["prims"])      # filtro espacial persistido
        pickle.dump(idx, f, protocol=pickle.HIGHEST_PROTOCOL)


def nomes_efetivos(doc):
    """*U123 (cópia anônima de bloco dinâmico) -> nome real do bloco."""
    out = {}
    for br in doc.block_records:
        nome = br.dxf.name
        if not nome.startswith("*U"):
            continue
        try:
            if br.has_xdata("AcDbBlockRepBTag"):
                for code, val in br.get_xdata("AcDbBlockRepBTag"):
                    if code == 1005:
                        orig = doc.entitydb.get(val)
                        if orig is not None:
                            out[nome] = orig.dxf.name
        except Exception:
            pass
    return out


def nome_bloco(idx, nome):
    return idx.get("nomes_efetivos", {}).get(nome, nome)


# ───────────────────────── escala e unidade ─────────────────────────
def escala_carimbo(idx, layout):
    """Procura '1:50', 'ESC. 1/75' etc. no papel."""
    L = idx["layouts"][layout]
    vals = []
    for p in L["prims"]:
        if p[0] == "T":
            for m in re.finditer(r"\b1\s*[:/]\s*(\d{2,4})\b", p[3][5]):
                vals.append(int(m.group(1)))
    return collections.Counter(vals).most_common(1)[0][0] if vals else None


def metros_por_unidade(idx, layout):
    """Unidade real do model space, deduzida: escala da viewport × unidade do papel × escala do
    carimbo. Duas evidências independentes (R2.1): a dedução e o $INSUNITS declarado."""
    decl = UNIDADES.get(idx.get("insunits", 0), ("", None))[1]
    if not layout:
        return _unidade_por_evidencia(idx, decl)
    L = idx["layouts"][layout]
    # tamanho do que está NO papel (viewports + carimbo) ~ largura da folha
    xs, ys = [], []
    for v in L["viewports"]:
        (cx, cy), (w, h) = v["papel_centro"], v["papel_wh"]
        xs += [cx - w / 2, cx + w / 2]; ys += [cy - h / 2, cy + h / 2]
    if L.get("extensao"):
        e = L["extensao"]; xs += [e[0], e[2]]; ys += [e[1], e[3]]
    larguras = set()
    curtos = set()
    fl = di.folha(idx, layout)
    if fl:
        larguras.add(max(fl[2] - fl[0], fl[3] - fl[1]))
        curtos.add(min(fl[2] - fl[0], fl[3] - fl[1]))
    if xs:
        larguras.add(max(max(xs) - min(xs), max(ys) - min(ys)))
    if L.get("extensao"):
        e = L["extensao"]; larguras.add(max(e[2] - e[0], e[3] - e[1]))
    lim = L.get("limites")
    if lim:
        larguras.add(max(lim[2] - lim[0], lim[3] - lim[1]))
    larguras = {w for w in larguras if w > 0}
    vps = sorted([v for v in L["viewports"] if not v["desligada"]], key=lambda v: -v["papel_wh"][0] * v["papel_wh"][1])
    den = escala_carimbo(idx, layout)
    if not (larguras and vps and den):
        return _unidade_por_evidencia(idx, decl)
    esc = vps[0]["escala"]
    # hipóteses: largura medida (limites, folha, extensão do papel) × formato de folha A. Cada
    # escritório desenha o papel numa unidade (m, mm, "metros de modelo"…): só vale a hipótese que
    # dá unidade de modelo usual; se as medidas concordam, a dedução tem duas evidências.
    achados = {}
    medidas = [(l, "longo") for l in larguras] + [(c, "curto") for c in curtos if c > 0]
    LADOS = {"longo": (("A0", 1.189), ("A1", 0.841), ("A2", 0.594), ("A3", 0.420), ("A4", 0.297)),
             "curto": (("A0", 0.841), ("A1", 0.594), ("A2", 0.420), ("A3", 0.297), ("A4", 0.210))}
    for larg, lado in medidas:
        for nome_f, S in LADOS[lado]:
            for margem in (1.0, 0.97, 0.95):           # moldura costuma ficar 3–5% dentro da folha
                m = esc * (S * margem / larg) * den
                for u in (1.0, 0.01, 0.001):
                    if abs(m - u) / u < 0.04:
                        achados.setdefault(u, set()).add(nome_f)
    if len(achados) == 1:
        u, folhas = next(iter(achados.items()))
        como = f"deduzida (viewport × folha {'/'.join(sorted(folhas))} × carimbo 1:{den})"
        if decl and abs(decl - u) / u > 0.06:
            ev2 = _unidade_por_evidencia(idx, None)
            if ev2[0] and abs(ev2[0] - u) / u < 1e-6:
                return u, (f"{como}; altura de texto/extensão concordam — a declarada no arquivo ({decl:g} m) "
                           f"diverge (provável padrão de template)")
            return None, f"CONFLITO: {como} dá {u:g} m × declarada {decl:g} m — conferir uma cota e usar --fator"
        return u, como + (" e confere com a declarada" if decl else "")
    if decl and decl in achados:
        return decl, f"declarada e compatível com viewport × carimbo 1:{den}"
    ev = _unidade_por_evidencia(idx, decl)
    if ev[0] and ev[0] in achados:
        return ev[0], f"viewport × carimbo 1:{den} + altura de texto/extensão"
    if ev[0]:
        return ev[0], (f"PROVÁVEL pela altura de texto/extensão — a escala do carimbo 1:{den} não fecha com a "
                       f"folha (desenho plotado em outra escala?); conferir uma cota antes de medir")
    return None, f"ambígua (viewport × carimbo 1:{den} admite {sorted(achados) or 'nenhuma unidade usual'}) — usar --fator"


def _unidade_por_evidencia(idx, decl):
    """Sem viewport para deduzir: altura típica de texto (1,5–5 mm de papel em escalas 1:25–1:200
    => 0,04–1,0 m de modelo) + extensão do desenho (10–600 m). Polegada/pé declarados em projeto
    brasileiro costumam ser padrão de template — conferir."""
    import statistics
    hs = [p[3][2] for p in idx["prims"] if p[0] == "T" and p[3][2] > 0]
    e = idx.get("extensao")
    ext = max(e[2] - e[0], e[3] - e[1]) if e else None
    cand = []
    for u, nome in ((1.0, "m"), (0.01, "cm"), (0.001, "mm")):
        ok_t = (0.03 <= statistics.median(hs) * u <= 1.0) if hs else True
        ok_e = (5 <= ext * u <= 2000) if ext else True
        if ok_t and ok_e:
            cand.append((u, nome))
    sug = cand[0] if len(cand) == 1 else None
    if decl in (1.0, 0.01, 0.001) and (sug is None or abs(sug[0] - decl) < 1e-9):
        return decl, "declarada" + (" e confere com altura de texto/extensão" if sug else "")
    if sug and decl:
        return None, (f"CONFLITO: declarada {decl:g} m"
                      f"{' (polegada/pé: comum ser padrão de template)' if decl in (0.0254, 0.3048) else ''}"
                      f" × evidência de altura de texto e extensão sugere {sug[1]} — conferir uma cota e usar --fator")
    if sug:
        return sug[0], f"inferida por altura de texto e extensão ({sug[1]}) — conferir uma cota"
    return decl, ("declarada — não confirmada por evidência, conferir uma cota" if decl else "desconhecida — use --fator")


# ───────────────────────── filtro de prancha ─────────────────────────
def _vps_com_poligono(idx, layout):
    from shapely.geometry import Polygon
    out = []
    for v in idx["layouts"][layout]["viewports"]:
        if v["desligada"]:
            continue
        poly = None
        if v.get("contorno_papel"):
            (cx, cy) = v["papel_centro"]
            jan = v["janela"]; k = v["escala"]
            mcx, mcy = (jan[0] + jan[2]) / 2, (jan[1] + jan[3]) / 2
            r = math.radians(v["rotacao"]); cr, sr = math.cos(r), math.sin(r)
            pts = []
            for (qx, qy) in v["contorno_papel"]:
                dx, dy = (qx - cx) / k, (qy - cy) / k
                pts.append((mcx + dx * cr + dy * sr, mcy - dx * sr + dy * cr))
            try:
                poly = Polygon(pts).buffer(0)
            except Exception:
                poly = None
        out.append((v, poly))
    return out


def na_prancha(x, y, cam, anc, vps, idx):
    from shapely.geometry import Point
    for v, poly in vps:
        j = v["janela"]
        if not (j[0] <= x <= j[2] and j[1] <= y <= j[3]):
            continue
        if poly is not None and not poly.contains(Point(x, y)):
            continue
        if di.visivel(idx, cam, v["congeladas"], anc):
            return True
    return False


def pranchas_reais(idx):
    """Layouts que de fato são pranchas: têm viewport ativa ou conteúdo relevante no papel.
    Layout vazio (projetista plotou direto do model space) não conta."""
    out = []
    for n, L in idx["layouts"].items():
        if any(not v["desligada"] for v in L["viewports"]) or len(L["prims"]) > 200:
            out.append(n)
    return out


def escolher_layout(idx, layout):
    nomes = pranchas_reais(idx)
    if layout and layout in idx["layouts"] and layout not in nomes:
        log(f"aviso: o layout '{layout}' está vazio (sem viewport) — lendo o model space inteiro")
        return None
    if layout:
        if layout not in idx["layouts"]:
            cand = [n for n in nomes if layout.lower() in n.lower()]
            if len(cand) == 1:
                return cand[0]
            raise SystemExit(f"layout '{layout}' não encontrado. Disponíveis: {nomes}")
        return layout
    return nomes[0] if len(nomes) == 1 else None


# ───────────────────────── comandos ─────────────────────────
def cmd_inventario(idx, a):
    print(f"Versão DXF: {idx['dxfversion']} · indexado em {idx['segundos']} s")
    e = idx["extensao"]
    if e:
        print(f"Extensão do model space: {e[2]-e[0]:,.1f} × {e[3]-e[1]:,.1f} (unidades do desenho)")
    P = sum(1 for p in idx["prims"] if p[0] == "P"); T = len(idx["prims"]) - P
    print(f"Conteúdo visível indexado: {P:,} geometrias · {T:,} textos · {len(idx['inserts']):,} blocos inseridos")
    reais = pranchas_reais(idx)
    print("\nPRANCHAS (layouts):" + ("" if reais else "  nenhuma com conteúdo — desenho plotado do MODEL SPACE "
                                     "(leitura e imagem saem do model space inteiro)"))
    if not reais:
        m, como = metros_por_unidade(idx, None)
        print(f"  unidade do model space: {('%g m' % m) if m else '?'} — {como}")
    for nome, L in idx["layouts"].items():
        if nome not in reais:
            continue
        m, como = metros_por_unidade(idx, nome)
        den = escala_carimbo(idx, nome)
        vps = [v for v in L["viewports"] if not v["desligada"]]
        print(f"  {nome}: {len(vps)} viewports · escala no carimbo: {'1:' + str(den) if den else 'não achada'}"
              f" · unidade do desenho: {('%g m' % m) if m else '?'} — {como}")
        for v in sorted(vps, key=lambda v: -v['papel_wh'][0] * v['papel_wh'][1])[:6]:
            j = v["janela"]
            print(f"     vp {v['handle']}: janela ({j[0]:,.1f}, {j[1]:,.1f})-({j[2]:,.1f}, {j[3]:,.1f})"
                  f"{' · recorte poligonal' if v.get('contorno_papel') else ''}"
                  f" · {len(v['congeladas'])} camadas congeladas nela")
    print("\nREFERÊNCIAS EXTERNAS (XREF):")
    if not idx["xrefs"]:
        print("  nenhuma")
    for n, pth, externa, ne in idx["xrefs"]:
        st = "EXTERNA — conteúdo NÃO está neste arquivo (pedir o arquivo ou o DWG bindado)" if externa \
            else "bindada (conteúdo incluído)"
        print(f"  {n}: {st} — {pth}")
    cam = collections.Counter(p[1] for p in idx["prims"])
    print(f"\nCAMADAS mais povoadas (de {len(idx['camadas'])}):")
    for n, c in cam.most_common(a.top):
        print(f"  {c:>7}  {n}")


def cmd_textos(idx, a):
    lay = escolher_layout(idx, a.layout)
    vps = _vps_com_poligono(idx, lay) if lay else None
    rx = re.compile(a.grep, re.I) if a.grep else None
    itens, vistos = [], set()
    for kind, cam, rgb, d, *r in idx["prims"]:
        if kind != "T":
            continue
        anc = r[0] if r else ()
        x, y, h, rot, att, s, tipo, bloco = d
        s1 = re.sub(r"\s+", " ", s).strip()
        if rx and not rx.search(s1):
            continue
        if vps is not None:
            if not na_prancha(x, y, cam, anc, vps, idx):
                continue
        elif not di.visivel(idx, cam, (), anc):
            continue
        k = (s1, round(x, 2), round(y, 2))
        if k in vistos:
            continue
        vistos.add(k)
        itens.append({"texto": s1, "camada": cam, "x": round(x, 3), "y": round(y, 3), "altura": round(h, 3),
                      "tipo": tipo, "bloco": bloco, "origem": "model"})
    if lay:
        L = idx["layouts"][lay]
        for kind, cam, rgb, d, *r in L["prims"]:
            if kind != "T" or not di.visivel(idx, cam, L.get("congeladas_papel", ()), r[0] if r else ()):
                continue
            s1 = re.sub(r"\s+", " ", d[5]).strip()
            if rx and not rx.search(s1):
                continue
            itens.append({"texto": s1, "camada": cam, "x": round(d[0], 4), "y": round(d[1], 4),
                          "altura": round(d[2], 4), "tipo": d[6], "bloco": d[7], "origem": "papel"})
    if a.json:
        for it in itens:
            print(json.dumps(it, ensure_ascii=False))
    else:
        for it in sorted(itens, key=lambda d: (d["origem"], -d["y"], d["x"])):
            print(f"[{it['origem']}] ({it['x']:,.2f}, {it['y']:,.2f})  {it['camada'][-34:]:<34}  {it['texto']}")
    log(f"{len(itens)} textos" + (f" na prancha {lay}" if lay else " no model space (sem filtro de prancha)"))


def cmd_blocos(idx, a):
    lay = escolher_layout(idx, a.layout)
    vps = _vps_com_poligono(idx, lay) if lay else None
    rx = re.compile(a.grep, re.I) if a.grep else None
    cont, porcam, attrs = collections.Counter(), collections.defaultdict(collections.Counter), \
        collections.defaultdict(collections.Counter)
    for nome, cam, x, y, ats, caminho, *r in idx["inserts"]:
        anc = r[0] if r else ()
        if nome.startswith("*") and not nome.startswith("*U"):
            continue
        real = nome_bloco(idx, nome)
        if real.startswith("*"):
            continue
        if rx and not rx.search(real):
            continue
        if vps is not None:
            if not na_prancha(x, y, cam, anc, vps, idx):
                continue
        elif not di.visivel(idx, cam, (), anc):
            continue
        cont[real] += 1
        porcam[real][cam] += 1
        for tag, val in ats:
            v = re.sub(r"\s+", " ", val or "").strip()
            if v:
                attrs[real][f"{tag}={v}"] += 1
    for nome, c in cont.most_common(a.top):
        cams = ", ".join(f"{k[-30:]}:{v}" for k, v in porcam[nome].most_common(3))
        print(f"{c:>6}  {nome}   [camadas: {cams}]")
        for kv, n in attrs[nome].most_common(a.attrs):
            print(f"          {n:>4} × {kv}")
    log(f"{sum(cont.values())} inserções em {len(cont)} blocos" + (f" na prancha {lay}" if lay else ""))


def cmd_comprimentos(idx, a):
    from shapely.geometry import LineString
    lay = escolher_layout(idx, a.layout)
    vps = _vps_com_poligono(idx, lay) if lay else None
    rx = re.compile(a.grep, re.I) if a.grep else None
    LINEARES = {"LINE", "LWPOLYLINE", "POLYLINE", "ARC", "SPLINE", "LEADER"}
    tot = collections.Counter()
    for kind, cam, rgb, d, *r in idx["prims"]:
        if kind != "P" or d[3] not in LINEARES - {"LEADER"} or d[2]:
            continue
        if rx and not rx.search(cam):
            continue
        anc = r[0] if r else ()
        pts = d[0]
        if vps is None:
            if di.visivel(idx, cam, (), anc):
                tot[cam] += sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
            continue
        ls = None
        for v, poly in vps:
            if not di.visivel(idx, cam, v["congeladas"], anc):
                continue
            j = v["janela"]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if max(xs) < j[0] or min(xs) > j[2] or max(ys) < j[1] or min(ys) > j[3]:
                continue
            from shapely.geometry import box
            ls = ls or LineString(pts)
            g = ls.intersection(poly if poly is not None else box(*j))
            tot[cam] += g.length
            break                     # conta uma vez (mesma geometria em duas viewports não soma)
    m, como = metros_por_unidade(idx, lay)
    fator = a.fator or m
    print(f"Unidade: {('%g m por unidade' % fator) if fator else 'desconhecida — use --fator'} ({'informada' if a.fator else como})")
    for cam, s in tot.most_common(a.top):
        print(f"{s:>14,.2f} un" + (f"  {s * fator:>12,.1f} m" if fator else "") + f"   {cam}")


def cmd_prancha(idx, a):
    lay = escolher_layout(idx, a.layout)
    if not lay and pranchas_reais(idx):
        raise SystemExit(f"informe --layout. Disponíveis: {pranchas_reais(idx)}")
    saida = a.saida or re.sub(r"[^\w.-]+", "_", lay or "model") + ".pdf"
    pdf = saida if saida.endswith(".pdf") else saida + ".pdf"
    if lay:
        di.render_layout(idx, lay, pdf, mono=a.mono)
    else:                                   # DWG sem prancha: desenha o model space inteiro
        log("arquivo sem prancha (layout): desenhando a extensão do model space")
        di.render_janela(idx, idx["extensao"], pdf, largura_mm=1189, mono=a.mono)
    print("OK", pdf)
    if a.png:
        import pymupdf
        d = pymupdf.open(pdf)
        png = pdf[:-4] + ".png"
        d[0].get_pixmap(dpi=a.dpi).save(png)
        print("OK", png)


def cmd_recorte(idx, a):
    import pymupdf
    saida = a.saida or "recorte.png"
    if a.janela:
        jan = tuple(float(v) for v in a.janela.split(","))
        tmp = saida + ".tmp.pdf"
        di.render_janela(idx, jan, tmp, mono=a.mono)
        d = pymupdf.open(tmp)
        d[0].get_pixmap(dpi=a.dpi).save(saida)
        os.remove(tmp)
    else:
        lay = escolher_layout(idx, a.layout)
        if not lay or not a.regiao:
            raise SystemExit("use --layout L --regiao fx0,fy0,fx1,fy1  ou  --janela x0,y0,x1,y1")
        tmp = saida + ".tmp.pdf"
        di.render_layout(idx, lay, tmp, mono=a.mono)
        d = pymupdf.open(tmp)
        pg = d[0]
        fx0, fy0, fx1, fy1 = (float(v) for v in a.regiao.split(","))
        R = pg.rect
        clip = pymupdf.Rect(R.x0 + fx0 * R.width, R.y0 + fy0 * R.height, R.x0 + fx1 * R.width, R.y0 + fy1 * R.height)
        pg.get_pixmap(dpi=a.dpi, clip=clip).save(saida)
        os.remove(tmp)
    print("OK", saida)


def cmd_legenda(idx, a):
    """Acha as zonas de LEGENDA/SIMBOLOGIA/CONVENÇÕES e gera o recorte em alta resolução de cada
    uma, para leitura visual (símbolo -> descrição). Não casa símbolo com texto automaticamente:
    medido em 2 projetos, o pareamento por posição erra demais (R23.x — afirmar errado é pior que
    não saber). A ferramenta acha e recorta; quem lê é o agente."""
    import statistics
    import pymupdf
    lay = escolher_layout(idx, a.layout)
    RX = re.compile(r"\b(LEGENDA|SIMBOLOGIA|CONVEN[CÇ][OÕ]ES)\b", re.I)
    hs = [d[2] for k_, c, r_, d, *_ in idx["prims"] if k_ == "T" and d[2] > 0]
    hmed = statistics.median(hs) if hs else 1.0
    vps = _vps_com_poligono(idx, lay) if lay else []
    zonas = []
    for k_, c, r_, d, *_ in idx["prims"]:
        if k_ != "T" or not RX.search(d[5]) or len(d[5]) > 80:
            continue
        x, y, h = d[0], d[1], d[2] or hmed
        if lay and not na_prancha(x, y, c, r_[0] if False else (), vps, idx):
            continue                                       # título que a prancha não mostra
        dentro = [v["janela"] for v, poly in vps if v["janela"][0] <= x <= v["janela"][2] and v["janela"][1] <= y <= v["janela"][3]]
        j_ = min(dentro, key=lambda w: (w[2] - w[0]) * (w[3] - w[1])) if dentro else None
        if j_ and (j_[2] - j_[0]) < 120 * h:                # viewport própria da legenda
            zonas.append((j_, d[5].strip()))
        else:
            zonas.append(((x - 10 * h, y - 60 * h, x + 80 * h, y + 2 * h), d[5].strip()))
    if lay:                                                # títulos no papel
        L = idx["layouts"][lay]
        for k_, c, r_, d, *_ in L["prims"]:
            if k_ == "T" and RX.search(d[5]) and len(d[5]) <= 80:
                zonas.append((("papel", d[0], d[1], d[2]), d[5].strip()))
    if not zonas:
        print("Nenhum título LEGENDA/SIMBOLOGIA/CONVENÇÕES na prancha. A legenda pode estar em outro "
              "arquivo (prancha só de legenda: rodar neste) ou sem título — usar 'prancha --png' e procurar.")
        return
    base = a.saida or "legenda"
    for n, (z, tit) in enumerate(zonas, 1):
        out = f"{base}-{n:02d}.png"
        if z[0] == "papel":
            _, x, y, h = z
            tmp = out + ".pdf"
            di.render_layout(idx, lay, tmp)
            pg = pymupdf.open(tmp)[0]
            fx0, fy0, fx1, fy1 = di.folha(idx, lay)
            R = pg.rect
            sx = R.width / (fx1 - fx0)
            clip = pymupdf.Rect((x - 10 * h - fx0) * sx, (fy1 - (y + 2 * h)) * sx, (x + 80 * h - fx0) * sx, (fy1 - (y - 60 * h)) * sx)
            pg.get_pixmap(dpi=a.dpi * 2, clip=clip & R).save(out)
            os.remove(tmp)
        else:
            tmp = out + ".pdf"
            di.render_janela(idx, z, tmp, largura_mm=297)
            pymupdf.open(tmp)[0].get_pixmap(dpi=max(a.dpi, 200)).save(out)
            os.remove(tmp)
        print(f"{out}  ← \"{tit[:60]}\"")
    log("Ler cada recorte (de preferência num agente isolado — R8.1) e citar símbolo -> descrição.")


def cmd_validar(idx, a):
    """Compara a leitura do DWG com o PDF plotado da MESMA prancha: palavras do PDF achadas no
    DWG (recall) + imagem lado a lado. Teste de regressão do leitor (R23.5)."""
    import unicodedata
    import pymupdf
    from PIL import Image
    if not a.pdf:
        raise SystemExit("use: validar ARQ.dwg --pdf ARQ.pdf [--layout L]")
    lay = escolher_layout(idx, a.layout)
    def toks(s):
        s = unicodedata.normalize("NFKC", s).upper()
        return set(re.findall(r"[A-Z0-9ÁÉÍÓÚÂÊÔÃÕÇ][A-Z0-9ÁÉÍÓÚÂÊÔÃÕÇ.,/\-]{2,}", s))
    pdf = pymupdf.open(a.pdf)
    tp = toks(" ".join(pg.get_text() for pg in pdf))
    vps = _vps_com_poligono(idx, lay) if lay else None
    td = set()
    for kind, cam, rgb, d, *r in idx["prims"]:
        if kind == "T" and (vps is None or na_prancha(d[0], d[1], cam, r[0] if r else (), vps, idx)):
            td |= toks(d[5])
    if lay:
        for p in idx["layouts"][lay]["prims"]:
            if p[0] == "T":
                td |= toks(p[3][5])
    rec = len(tp & td) / len(tp) if tp else float("nan")
    print(f"Palavras na camada de texto do PDF: {len(tp)} · no DWG: {len(td)}")
    print(f"Do PDF achadas no DWG (recall): {rec:.1%}")
    print(f"No PDF e não no DWG: {sorted(tp - td)[:40]}")
    print(f"No DWG e não no PDF (texto que o PDF virou traço, ou que a prancha esconde): {len(td - tp)} palavras")
    if not tp:
        print("ATENÇÃO: o PDF não tem camada de texto (tudo virou traço) — validar só pela imagem.")
    saida = a.saida or "validacao.png"
    tmp = saida + ".tmp.pdf"
    if lay:
        di.render_layout(idx, lay, tmp)
    else:
        di.render_janela(idx, idx["extensao"], tmp, largura_mm=1189)
    im1 = Image.open(__import__("io").BytesIO(pdf[0].get_pixmap(dpi=40).tobytes("png")))
    im2 = Image.open(__import__("io").BytesIO(pymupdf.open(tmp)[0].get_pixmap(dpi=40).tobytes("png")))
    os.remove(tmp)
    h = 800
    im1 = im1.resize((int(im1.width * h / im1.height), h)); im2 = im2.resize((int(im2.width * h / im2.height), h))
    o = Image.new("RGB", (im1.width + im2.width + 20, h), "white"); o.paste(im1, (0, 0)); o.paste(im2, (im1.width + 20, 0))
    o.save(saida)
    print(f"Imagem lado a lado (PDF | DWG): {saida}")


# ───────────────────────── comparar revisões e SQL só de leitura ─────────────────────────
def _norm_val(v):
    return re.sub(r"\s+", " ", v or "").strip()


def _bloco_na_leitura(idx, nome, cam, x, y, anc, vps):
    """Mesmo filtro do comando `blocos` (sem o --grep): devolve o nome real ou None."""
    if nome.startswith("*") and not nome.startswith("*U"):
        return None
    real = nome_bloco(idx, nome)
    if real.startswith("*"):
        return None
    if vps is not None:
        return real if na_prancha(x, y, cam, anc, vps, idx) else None
    return real if di.visivel(idx, cam, (), anc) else None


def _itens_por_tag(idx, a):
    """Itens identificáveis de uma revisão: bloco com o atributo-chave e, com --texto-tag, texto
    que casa com a expressão. Devolve (por_tag, duplicadas, sem_tag)."""
    lay = escolher_layout(idx, a.layout)
    vps = _vps_com_poligono(idx, lay) if lay else None
    chave = (a.chave or "TAG").upper()
    grupos, sem_tag = collections.defaultdict(list), 0
    for nome, cam, x, y, ats, caminho, *r in idx["inserts"]:
        real = _bloco_na_leitura(idx, nome, cam, x, y, r[0] if r else (), vps)
        if real is None:
            continue
        atribs = {t.upper(): _norm_val(v) for t, v in ats}
        tag = atribs.pop(chave, "")
        if not ats:
            continue                                   # bloco sem atributo não é item identificável
        if not tag:
            sem_tag += 1
            continue
        grupos[tag.upper()].append({"tipo": "bloco", "tag": tag, "bloco": real, "camada": cam,
                                    "x": x, "y": y, "atributos": atribs})
    if a.texto_tag:
        rx = re.compile(a.texto_tag)
        for kind, cam, rgb, d, *r in idx["prims"]:
            if kind != "T" or d[6] == "ATTRIB":
                continue
            s1 = _norm_val(d[5])
            m = rx.search(s1)
            if not m:
                continue
            anc = r[0] if r else ()
            if vps is not None:
                if not na_prancha(d[0], d[1], cam, anc, vps, idx):
                    continue
            elif not di.visivel(idx, cam, (), anc):
                continue
            tag = m.group(1) if m.groups() else m.group(0)
            grupos[tag.upper()].append({"tipo": "texto", "tag": tag, "bloco": d[7], "camada": cam,
                                        "x": d[0], "y": d[1], "atributos": {"TEXTO": s1}})
    por_tag = {k: v[0] for k, v in grupos.items() if len(v) == 1}
    duplicadas = {k: len(v) for k, v in grupos.items() if len(v) > 1}
    return por_tag, duplicadas, sem_tag


def _sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def comparar(idx_a, idx_b, a):
    """Diferença entre duas revisões casando por TAG normalizada (nunca por posição ou handle)."""
    ua, ub = idx_a.get("insunits", 0), idx_b.get("insunits", 0)
    if ua != ub:
        raise SystemExit(f"recusado: unidades diferentes entre as revisões ($INSUNITS {ua} × {ub}) — "
                         "comparar posição exigiria converter, e a conversão não é deste comando")
    A, dup_a, sem_a = _itens_por_tag(idx_a, a)
    B, dup_b, sem_b = _itens_por_tag(idx_b, a)
    ambiguas = set(dup_a) | set(dup_b)
    incluidos = [B[k] for k in sorted(set(B) - set(A) - ambiguas)]
    removidos = [A[k] for k in sorted(set(A) - set(B) - ambiguas)]
    alterados, iguais = [], 0
    for k in sorted((set(A) & set(B)) - ambiguas):
        x, y = A[k], B[k]
        mud = []
        for campo in ("tipo", "bloco", "camada"):
            if x[campo] != y[campo]:
                mud.append({"campo": campo, "antes": x[campo], "depois": y[campo]})
        dist = math.dist((x["x"], x["y"]), (y["x"], y["y"]))
        if dist > a.tolerancia:
            mud.append({"campo": "posição", "antes": [round(x["x"], 3), round(x["y"], 3)],
                        "depois": [round(y["x"], 3), round(y["y"], 3)], "deslocamento": round(dist, 3)})
        for t in sorted(set(x["atributos"]) | set(y["atributos"])):
            va, vb = x["atributos"].get(t), y["atributos"].get(t)
            if va != vb:
                mud.append({"campo": f"atributo {t}", "antes": va, "depois": vb})
        if mud:
            alterados.append({"tag": y["tag"], "mudancas": mud})
        else:
            iguais += 1
    return {"chave": (a.chave or "TAG").upper(), "texto_tag": a.texto_tag, "tolerancia": a.tolerancia,
            "incluidos": incluidos, "removidos": removidos, "alterados": alterados, "iguais": iguais,
            "tag_duplicada": {"a": dup_a, "b": dup_b}, "sem_tag": {"a": sem_a, "b": sem_b}}


def cmd_comparar(a):
    if not a.extra:
        raise SystemExit("use: comparar REV_A REV_B [--chave TAG] [--texto-tag RE] [--layout L]")
    idx_a, idx_b = carregar(a.arquivo, a.reindexar), carregar(a.extra, a.reindexar)
    r = comparar(idx_a, idx_b, a)
    r["sha256"] = {"a": _sha256(a.arquivo), "b": _sha256(a.extra)}
    r["revisoes"] = {"a": a.arquivo, "b": a.extra}
    if a.json:
        print(json.dumps(r, ensure_ascii=False, default=str))
        return
    print(f"Comparação por TAG (atributo '{r['chave']}'"
          + (f", texto /{a.texto_tag}/" if a.texto_tag else "") + f"): {os.path.basename(a.arquivo)} → "
          f"{os.path.basename(a.extra)}")
    print(f"  sha256 A: {r['sha256']['a']}\n  sha256 B: {r['sha256']['b']}")

    def _onde(it):
        return f"{it['tipo']} {it['bloco'] or '-'} · camada {it['camada']} · ({it['x']:,.2f}, {it['y']:,.2f})"
    for it in r["incluidos"]:
        print(f"INCLUÍDO  {it['tag']}  {_onde(it)}")
    for it in r["removidos"]:
        print(f"REMOVIDO  {it['tag']}  {_onde(it)}")
    for it in r["alterados"]:
        partes = [f"{m['campo']}: {m['antes']} → {m['depois']}" for m in it["mudancas"]]
        print(f"ALTERADO  {it['tag']}  " + "; ".join(partes))
    for lado, dup in r["tag_duplicada"].items():
        for k, n in sorted(dup.items()):
            print(f"AVISO  TAG duplicada na revisão {lado.upper()}: '{k}' aparece {n}× — não comparada "
                  "(identidade ambígua; conferir no desenho)")
    print(f"Resumo: {len(r['incluidos'])} incluído(s) · {len(r['removidos'])} removido(s) · "
          f"{len(r['alterados'])} alterado(s) · {r['iguais']} igual(is) · TAG duplicada: "
          f"{len(r['tag_duplicada']['a']) + len(r['tag_duplicada']['b'])} · bloco com atributo e sem TAG: "
          f"A {r['sem_tag']['a']}, B {r['sem_tag']['b']}")


def _banco(idx, a):
    """SQLite em memória com o índice: camadas, blocos, atributos, textos, geometrias."""
    import sqlite3
    lay = escolher_layout(idx, a.layout)
    vps = _vps_com_poligono(idx, lay) if lay else None
    con = sqlite3.connect(":memory:")
    con.executescript("""
        CREATE TABLE camadas (nome TEXT, desligada INT, congelada INT, plota INT);
        CREATE TABLE blocos (id INT, nome TEXT, nome_original TEXT, camada TEXT, x REAL, y REAL,
                             caminho TEXT, na_leitura INT);
        CREATE TABLE atributos (bloco_id INT, tag TEXT, valor TEXT);
        CREATE TABLE textos (id INT, texto TEXT, camada TEXT, x REAL, y REAL, altura REAL, tipo TEXT,
                             bloco TEXT, origem TEXT, na_leitura INT);
        CREATE TABLE geometrias (id INT, camada TEXT, tipo TEXT, pontos INT, comprimento REAL,
                                 fechada INT, preenchida INT, visivel INT);
    """)
    con.executemany("INSERT INTO camadas VALUES (?,?,?,?)",
                    [(n, int(c["off"]), int(c["frozen"]), int(c.get("plot", True)))
                     for n, c in idx["camadas"].items()])
    blocos, atribs = [], []
    for i, (nome, cam, x, y, ats, caminho, *r) in enumerate(idx["inserts"], 1):
        real = _bloco_na_leitura(idx, nome, cam, x, y, r[0] if r else (), vps)
        blocos.append((i, real or nome_bloco(idx, nome), nome, cam, x, y, caminho, int(real is not None)))
        atribs += [(i, t, _norm_val(v)) for t, v in ats]
    con.executemany("INSERT INTO blocos VALUES (?,?,?,?,?,?,?,?)", blocos)
    con.executemany("INSERT INTO atributos VALUES (?,?,?)", atribs)
    textos, geoms = [], []
    for i, (kind, cam, rgb, d, *r) in enumerate(idx["prims"], 1):
        anc = r[0] if r else ()
        if kind == "T":
            ok = na_prancha(d[0], d[1], cam, anc, vps, idx) if vps is not None else di.visivel(idx, cam, (), anc)
            textos.append((i, _norm_val(d[5]), cam, d[0], d[1], d[2], d[6], d[7], "model", int(ok)))
        else:
            pts = d[0]
            comp = sum(math.dist(pts[j], pts[j + 1]) for j in range(len(pts) - 1))
            geoms.append((i, cam, d[3], len(pts), comp, int(d[1]), int(d[2]), int(di.visivel(idx, cam, (), anc))))
    if lay:
        L = idx["layouts"][lay]
        for j, (kind, cam, rgb, d, *r) in enumerate(L["prims"], 1):
            if kind == "T":
                ok = di.visivel(idx, cam, L.get("congeladas_papel", ()), r[0] if r else ())
                textos.append((-j, _norm_val(d[5]), cam, d[0], d[1], d[2], d[6], d[7], "papel", int(ok)))
    con.executemany("INSERT INTO textos VALUES (?,?,?,?,?,?,?,?,?,?)", textos)
    con.executemany("INSERT INTO geometrias VALUES (?,?,?,?,?,?,?,?)", geoms)
    return con


def cmd_sql(idx, a):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sql_leitura import travar, consultar, ConsultaRecusada
    if not a.extra:
        raise SystemExit('use: sql ARQ "SELECT ..." — tabelas: camadas, blocos, atributos, textos, geometrias')
    try:
        con = travar(_banco(idx, a))
        colunas, linhas = consultar(con, a.extra)
    except ConsultaRecusada as ex:
        log(f"ERRO: {ex}")
        raise SystemExit(2)
    if a.json:
        for ln in linhas[:a.limite]:
            print(json.dumps(dict(zip(colunas, ln)), ensure_ascii=False))
    else:
        print(" | ".join(colunas))
        for ln in linhas[:a.limite]:
            print(" | ".join("" if v is None else str(v) for v in ln))
    log(f"{len(linhas)} linha(s)" + (f" — mostradas {a.limite} (use --limite)" if len(linhas) > a.limite else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["inventario", "textos", "blocos", "comprimentos", "prancha",
                                        "recorte", "lote", "converter", "validar", "legenda",
                                        "comparar", "sql"])
    ap.add_argument("arquivo")
    ap.add_argument("extra", nargs="?", help="comparar: a revisão B · sql: a consulta SELECT")
    ap.add_argument("--chave", default="TAG", help="comparar: atributo que identifica o item (padrão TAG)")
    ap.add_argument("--texto-tag", help="comparar: regex de texto de identificação (grupo 1, se houver, é a TAG)")
    ap.add_argument("--tolerancia", type=float, default=0.01,
                    help="comparar: deslocamento máximo, em unidades do desenho, que não conta como alteração")
    ap.add_argument("--limite", type=int, default=500, help="sql: máximo de linhas impressas")
    ap.add_argument("--layout"); ap.add_argument("--grep"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=60); ap.add_argument("--attrs", type=int, default=5)
    ap.add_argument("--fator", type=float, help="metros por unidade do desenho (sobrepõe a dedução)")
    ap.add_argument("--saida"); ap.add_argument("--png", action="store_true")
    ap.add_argument("--dpi", type=int, default=110); ap.add_argument("--mono", action="store_true")
    ap.add_argument("--regiao"); ap.add_argument("--janela")
    ap.add_argument("--reindexar", action="store_true"); ap.add_argument("--pdf")
    a = ap.parse_args()
    if a.comando in ("lote", "converter"):
        alvos = ([os.path.join(r, f) for r, _, fs in os.walk(a.arquivo) for f in fs if f.lower().endswith(".dwg")]
                 if os.path.isdir(a.arquivo) else [a.arquivo])
        for i, d in enumerate(sorted(alvos), 1):
            try:
                idx = carregar(d, a.reindexar) if a.comando == "lote" else converter(d)
                info = (f"{len(idx['layouts'])} pranchas, {len(idx['prims']):,} primitivas"
                        if a.comando == "lote" else f"DXF: {idx}")
                print(f"[{i}/{len(alvos)}] OK {os.path.basename(d)} — {info}", flush=True)
            except BaseException as ex:  # noqa
                print(f"[{i}/{len(alvos)}] FALHOU {os.path.basename(d)} — {ex}", flush=True)
        return
    if a.comando == "comparar":
        return cmd_comparar(a)
    idx = carregar(a.arquivo, a.reindexar)
    {"inventario": cmd_inventario, "textos": cmd_textos, "blocos": cmd_blocos,
     "comprimentos": cmd_comprimentos, "prancha": cmd_prancha, "recorte": cmd_recorte,
     "validar": cmd_validar, "legenda": cmd_legenda, "sql": cmd_sql}[a.comando](idx, a)


if __name__ == "__main__":
    main()
