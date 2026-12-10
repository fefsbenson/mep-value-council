"""Página da conferência de cadastro e mercado para o operador (R65.6): só os itens que sobem (a–d), cada um com o que é,
onde está, por que importa, a recomendação, o que conferir e a confiança; decisões no topo; premissas e anexo no fim.

Uso: python scripts/pagina-conferencia-cadastro.py DADOS.json SAIDA.html
DADOS.json: {"titulo", "obra", "subtitulo", "arquivo", "data", "link", "resumo": [linhas], "itens": [{"id", "titulo", "criterio": ["a".."d"],
  "efeito_rs": número ou null, "efeito_txt", "o_que_e", "onde", "por_que", "recomendacao", "conferir", "confianca": "alta|média|baixa",
  "fontes": [{"texto","url"}], "aplicado": texto opcional (como a resposta do operador ficou na EAP)}], "numeros": [{"rotulo","valor"}], "premissas": [linhas], "anexo": [linhas], "lacunas": [linhas]}

Resposta do operador (DO-133): cada ficha e cada premissa tem a decisão (aceito / aceito com ajuste / não aceito; premissa:
confirmo / corrijo) e um campo de observação. Na página publicada (Artifact com capabilities {"db": {}}) cada resposta é um
documento da coleção «respostas», com o nome fixo do item: "id" da ficha (ou "_k", ou o título) e "p-" + 8 letras do hash da
premissa. Campos: tipo, ref (nº da ficha ou P1..), titulo, decisao, texto, atualizado. Ler com ArtifactData list respostas no
endereço da página ("link"); publicar com capabilities {"db": {}, "downloads": true}. Fora da página publicada (cópia na pasta da obra) a resposta fica no navegador e sai pelo botão
«Baixar respostas» no mesmo formato.
"""
import hashlib
import html
import json
import re
import sys
import unicodedata

E = lambda s: html.escape(str(s or ''), quote=True)
CRIT = {'a': 'muda custo ou compra', 'b': 'decidido sem base clara', 'c': 'não existe no mercado', 'd': 'diverge do projeto'}


def chave(i):
    """Nome fixo da ficha para guardar a resposta (letras, números, - e _)."""
    k = i.get('id') or i.get('_k') or i['titulo']
    k = unicodedata.normalize('NFKD', str(k)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9_-]+', '-', k).strip('-')[:60]


def resp(cid, tipo, ref, titulo, opcoes, dica, linhas):
    ops = ''.join(f'<label><input type="radio" name="d-{E(cid)}" value="{E(v)}"> {E(t)}</label>' for v, t in opcoes)
    return (f'<div class="resp{" mini" if tipo == "premissa" else ""}" data-id="{E(cid)}" data-tipo="{tipo}" data-ref="{E(ref)}" '
            f'data-titulo="{E(titulo)}"><div class="resp-h"><b>{"Sua resposta" if tipo == "ficha" else "Resposta"}</b>'
            f'<span class="st" aria-live="polite"></span></div><div class="opc" role="radiogroup" aria-label="Decisão">{ops}</div>'
            f'<textarea rows="{linhas}" placeholder="{E(dica)}" aria-label="Observação"></textarea></div>')


OP_FICHA = [('aceito', 'Aceito a recomendação'), ('ajuste', 'Aceito com ajuste'), ('nao', 'Não aceito')]
OP_PREM = [('confirmo', 'Confirmo'), ('corrijo', 'Corrijo')]


def brl(v):
    if v is None:
        return '—'
    s = f"{abs(v):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    return ('+ ' if v > 0 else '− ' if v < 0 else '') + 'R$ ' + s


def main():
    D = json.load(open(sys.argv[1], encoding='utf-8'))
    itens = D['itens']
    mx = max([abs(i['efeito_rs']) for i in itens if i.get('efeito_rs')] + [1])
    barras = []
    for n, i in enumerate(itens, 1):
        v = i.get('efeito_rs')
        w = 0 if v is None else max(2, abs(v) / mx * 100)
        lado = 'neg' if (v or 0) < 0 else 'pos'
        barras.append(
            f'<div class="row"><a class="rt" href="#i{n}"><b>{n}</b> {E(i["titulo"])} <span class="ok" data-ok="{E(chave(i))}"></span></a>'
            f'<div class="track"><span class="zero"></span><span class="bar {lado}" style="width:{w/2:.1f}%"></span></div>'
            f'<span class="val {lado}{" txt" if len(i.get("efeito_txt") or "") > 16 else ""}">{E(i.get("efeito_txt") or brl(v))}</span>'
            f'<span class="conf c-{E(i["confianca"][:2])}">{E(i["confianca"])}</span></div>')
    cards = []
    for n, i in enumerate(itens, 1):
        crit = ''.join(f'<span class="tag" title="{E(CRIT[c])}">{E(c)} · {E(CRIT[c])}</span>' for c in i.get('criterio', []))
        fontes = ''.join(f'<li>{E(f["texto"])}' + (f' — <a href="{E(f["url"])}">{E(f["url"])}</a>' if f.get('url') else '') + '</li>'
                         for f in i.get('fontes', []))
        cards.append(f'''<article class="card" id="i{n}">
<header><span class="num">{n}</span><h3>{E(i["titulo"])}</h3><span class="conf c-{E(i["confianca"][:2])}">confiança {E(i["confianca"])}</span></header>
<div class="tags">{crit}</div>
<dl>
<dt>O que é</dt><dd>{E(i["o_que_e"])}</dd>
<dt>Onde está</dt><dd class="onde">{E(i["onde"])}</dd>
<dt>Por que importa</dt><dd>{E(i["por_que"])}</dd>
<dt>Recomendação</dt><dd class="rec">{E(i["recomendacao"])}</dd>
<dt>O que conferir</dt><dd>{E(i["conferir"])}</dd>{f'<dt>Como ficou na EAP</dt><dd class="apl">{E(i["aplicado"])}</dd>' if i.get("aplicado") else ''}
</dl>{f'<details><summary>Fontes</summary><ul>{fontes}</ul></details>' if fontes else ''}
{resp(chave(i), 'ficha', n, i["titulo"], OP_FICHA, 'Observação ou resposta: o que muda, o que você conferiu, o que perguntar ao projetista', 3)}
</article>''')
    lista = lambda k: ''.join(f'<li>{E(x)}</li>' for x in D.get(k, []))
    prem = ''.join(f'<li><span>{E(x)}</span>' + resp('p-' + hashlib.sha1(x.encode()).hexdigest()[:8], 'premissa', f'P{n}', x, OP_PREM,
                                                     'Correção ou observação', 2) + '</li>'
                   for n, x in enumerate(D.get('premissas', []), 1))
    cfg = json.dumps({'link': D.get('link') or '', 'obra': D['obra'], 'arquivo': 'respostas - ' + D['titulo'] + '.json'},
                     ensure_ascii=False).replace('<', '\\u003c')
    nums = ''.join(f'<div><b>{E(x["valor"])}</b><span>{E(x["rotulo"])}</span></div>' for x in D.get('numeros', []))
    out = f'''<title>{E(D["titulo"])}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600;7..72,700&display=swap" rel="stylesheet">
<style>
/* VOICE work: folha de verificação para decidir
   IDEA a folha de conferência de material da obra: itens numerados, carimbo de confiança, decisão no topo
   PICTURE régua de efeito em R$ de cada item em torno do zero, com a confiança ao lado
   COLOUR branco, tinta #10131a, carmim #c1121f (sobe custo), prussiano #0b4f8a (baixa custo)
   TYPE Literata 600 + Literata
   LAYOUT topo: título e decisões lado a lado; régua larga; fichas em uma coluna larga; celular empilha */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0f1217);--ink:light-dark(#10131a,#e8eaee);--mut:light-dark(#555b66,#a5abb6);--line:light-dark(#d9dce1,#2b313b);--pane:light-dark(#f4f5f7,#171b22);--car:light-dark(#c1121f,#ff6b74);--pru:light-dark(#0b4f8a,#6fb2ee);--amb:light-dark(#9a6700,#e3b341)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 Literata,Georgia,serif;margin:0;overflow-x:clip}}
.band{{padding-block:clamp(24px,4vw,48px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:1180px;margin:0 auto}}
h1{{font-size:clamp(30px,4.2vw,46px);line-height:1.08;letter-spacing:-.02em;margin:0 0 8px;font-weight:700}}
h2{{font-size:24px;margin:0 0 14px;letter-spacing:-.01em}}
.sub{{color:var(--mut);margin:0 0 4px}}
.top{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(20px,3vw,40px);align-items:start}}
.dec{{border:1px solid var(--ink);padding:16px 18px;background:var(--pane)}}
.dec h2{{font-size:18px;margin-bottom:8px}}
.dec ol{{margin:0;padding-left:22px}}.dec li{{margin:6px 0}}
.nums{{display:grid;grid-template-columns:repeat(auto-fit,minmax(9em,1fr));gap:10px;margin-top:18px}}
.nums div{{border-top:2px solid var(--ink);padding-top:6px}}.nums b{{display:block;font-size:24px;white-space:nowrap}}.nums span{{color:var(--mut);font-size:14px}}
.regua{{border-top:1px solid var(--line)}}
.row{{display:grid;grid-template-columns:minmax(0,2.2fr) minmax(0,2fr) 8.5em 5.5em;gap:12px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line)}}
.rt{{color:var(--ink);text-decoration:none;font-size:15px}}.rt b{{display:inline-block;width:1.6em}}
.rt:hover{{text-decoration:underline}}
.track{{position:relative;height:18px}}.zero{{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:1px solid var(--mut)}}
.bar{{position:absolute;top:3px;height:12px}}.bar.pos{{left:50%;background:var(--car)}}.bar.neg{{right:50%;background:var(--pru)}}
.val{{font-variant-numeric:tabular-nums;white-space:nowrap;text-align:right;font-size:14px}}.val.txt{{white-space:normal;text-wrap:balance}}.val.pos{{color:var(--car)}}.val.neg{{color:var(--pru)}}
.conf{{font-size:13px;padding:2px 8px;border:1px solid currentColor;white-space:nowrap;text-align:center}}
.c-al{{color:var(--pru)}}.c-mé{{color:var(--amb)}}.c-ba{{color:var(--car)}}
.leg{{color:var(--mut);font-size:14px;margin-top:10px}}
.card{{border:1px solid var(--line);padding:18px 20px;margin:0 0 18px;background:var(--bg);scroll-margin-top:16px}}
.card header{{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline}}
.card h3{{font-size:20px;margin:0;flex:1 1 20em;line-height:1.25}}
.num{{font-weight:700;font-size:20px;min-width:1.6em}}
.tags{{margin:8px 0 4px;display:flex;flex-wrap:wrap;gap:6px}}.tag{{font-size:13px;background:var(--pane);padding:2px 8px}}
dl{{display:grid;grid-template-columns:11em minmax(0,1fr);gap:8px 18px;margin:12px 0 0}}
dt{{color:var(--mut);font-size:14px;padding-top:2px}}dd{{margin:0}}
.onde{{font-size:15px;overflow-wrap:anywhere}}.apl{{border-left:3px solid var(--pru);padding-left:10px}}.rec{{font-weight:600}}
details{{margin-top:10px;font-size:14px;color:var(--mut)}}details a{{color:var(--pru);overflow-wrap:anywhere}}
.fim{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,22em),1fr));gap:24px}}
.fim ul{{margin:0;padding-left:20px}}.fim li{{margin:6px 0;font-size:15px}}
.resp{{margin-top:16px;border-top:1px dashed var(--line);padding-top:12px}}
.resp-h{{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline;justify-content:space-between}}
.opc{{display:flex;flex-wrap:wrap;gap:6px 10px;margin:8px 0}}
.opc label{{display:inline-flex;gap:6px;align-items:center;font-size:15px;cursor:pointer;padding:4px 10px;border:1px solid var(--line)}}
.opc label:has(input:checked){{border-color:var(--ink);background:var(--pane);font-weight:600}}
textarea{{display:block;width:100%;font:inherit;font-size:15px;color:var(--ink);background:var(--bg);border:1px solid var(--line);padding:8px 10px;resize:vertical}}
textarea:focus-visible,.opc input:focus-visible,.acoes a:focus-visible,.acoes button:focus-visible{{outline:2px solid var(--pru);outline-offset:2px}}
textarea:disabled,.opc input:disabled{{opacity:.6}}
.st{{font-size:13px;color:var(--mut)}}.st.erro{{color:var(--car)}}
.resp.feito{{border-top:2px solid var(--pru)}}
.ok{{color:var(--pru);font-weight:700}}
.mini .opc label{{font-size:14px;padding:2px 8px}}.mini textarea{{font-size:14px}}
.prem>li{{margin:10px 0 18px}}
.cont{{margin-top:14px;border-top:1px solid var(--line);padding-top:10px;font-size:15px}}.cont p{{margin:6px 0}}
.aviso{{color:var(--car)}}.aviso a{{color:var(--pru);overflow-wrap:anywhere}}
.acoes{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}}.acoes a{{color:var(--pru)}}
.acoes button{{font:inherit;font-size:14px;color:var(--ink);background:var(--bg);border:1px solid var(--ink);padding:4px 12px;cursor:pointer}}
@media(max-width:760px){{.top{{grid-template-columns:minmax(0,1fr)}}.row{{grid-template-columns:minmax(0,1fr) 7.5em;}}.track{{grid-column:1/-1;order:3}}.conf{{justify-self:start}}dl{{grid-template-columns:minmax(0,1fr)}}dt{{padding-top:8px}}}}
</style>
<section class="band"><div class="wrap top">
<div><p class="sub">{E(D["obra"])} · {E(D["data"])}</p><h1>{E(D["titulo"])}</h1><p class="sub">{E(D["subtitulo"])}</p>
<p class="sub" style="overflow-wrap:anywhere">Arquivo: {E(D["arquivo"])}</p><div class="nums">{nums}</div></div>
<div class="dec"><h2>Decisões que só você toma, da que mais pesa para a que menos pesa</h2><ol>{lista("resumo")}</ol>
<div class="cont"><p id="cont">Responda em cada ficha e em cada premissa, mais abaixo. O que você marcar e escrever fica guardado nesta página, e eu leio depois para atualizar a EAP.</p>
<p id="aviso" class="aviso" hidden></p><p class="acoes"><a href="#" id="prox">Ir para a próxima sem resposta</a><button type="button" id="baixar" hidden>Baixar respostas</button></p></div></div>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap"><h2>Efeito de cada item na EAP</h2><div class="regua">{"".join(barras)}</div>
<p class="leg">Barra vermelha: aumenta o custo. Barra azul: reduz. Sem barra: não muda o valor (a decisão é de compra ou de especificação). Clique no item para ir à ficha.</p></div></section>
<section class="band" style="padding-top:0"><div class="wrap"><h2>Itens para conferir</h2>{"".join(cards)}</div></section>
<section class="band" style="padding-top:0"><div class="wrap fim">
<div><h2>Premissas assumidas</h2><ul class="prem">{prem}</ul></div>
<div><h2>Resolvido e registrado no anexo</h2><ul>{lista("anexo")}</ul>{('<h2 style="margin-top:20px">Lacunas de projeto</h2><ul>' + lista("lacunas") + '</ul>') if D.get("lacunas") else ''}</div>
</div></section>
<script>
(() => {{
const CFG = {cfg};
const boxes = [...document.querySelectorAll('.resp')];
const marks = new Map([...document.querySelectorAll('[data-ok]')].map(m => [m.dataset.ok, m]));
const fichas = boxes.filter(b => b.dataset.tipo === 'ficha'), prems = boxes.filter(b => b.dataset.tipo === 'premissa');
const ultimo = new Map(), ocupado = new Set(), denovo = new Set(), tempo = new Map();
const LS = 'respostas:' + CFG.obra;
let col = null, modo = 'carregando';
const $ = id => document.getElementById(id);
const val = b => {{ const r = b.querySelector('input:checked'); return {{decisao: r ? r.value : '', texto: b.querySelector('textarea').value.trim()}}; }};
const st = (b, t, erro) => {{ const e = b.querySelector('.st'); e.textContent = t; e.classList.toggle('erro', !!erro); }};
const hora = () => new Date().toLocaleTimeString('pt-BR', {{hour: '2-digit', minute: '2-digit'}});
function marca(b) {{
  const v = val(b), ok = !!(v.decisao || v.texto);
  b.classList.toggle('feito', ok);
  const m = marks.get(b.dataset.id); if (m) m.textContent = ok ? '✓ respondida' : '';
}}
function conta() {{
  const f = fichas.filter(b => b.classList.contains('feito')).length, p = prems.filter(b => b.classList.contains('feito')).length;
  $('cont').textContent = `Respondidas: ${{f}} de ${{fichas.length}} fichas e ${{p}} de ${{prems.length}} premissas. ` +
    'O que você marcar e escrever em cada ficha fica guardado nesta página, e eu leio depois para atualizar a EAP.';
}}
function preenche(b, d) {{
  if (b.contains(document.activeElement)) return;
  b.querySelectorAll('input').forEach(i => {{ i.checked = i.value === (d.decisao || ''); }});
  b.querySelector('textarea').value = d.texto || '';
  ultimo.set(b.dataset.id, JSON.stringify(val(b)));
  if (d.atualizado) st(b, 'salva em ' + new Date(d.atualizado).toLocaleString('pt-BR', {{dateStyle: 'short', timeStyle: 'short'}}));
  marca(b);
}}
function lerLocal() {{ try {{ return JSON.parse(localStorage.getItem(LS) || '{{}}'); }} catch (e) {{ return {{}}; }} }}
async function salva(b) {{
  const id = b.dataset.id, v = val(b), j = JSON.stringify(v);
  marca(b); conta();
  if (j === ultimo.get(id)) return;
  if (ocupado.has(id)) {{ denovo.add(id); return; }}
  ocupado.add(id); st(b, 'salvando…');
  const doc = {{tipo: b.dataset.tipo, ref: b.dataset.ref, titulo: b.dataset.titulo, decisao: v.decisao, texto: v.texto, atualizado: new Date().toISOString()}};
  try {{
    if (col) await col.doc(id).set(doc);
    else {{ const t = lerLocal(); t[id] = doc; localStorage.setItem(LS, JSON.stringify(t)); }}
    ultimo.set(id, j); st(b, (col ? 'salva às ' : 'salva neste navegador às ') + hora());
  }} catch (e) {{
    st(b, 'não salvou (' + ((e && e.code) || 'erro') + '): mexa de novo no campo para tentar outra vez', true);
  }} finally {{
    ocupado.delete(id);
    if (denovo.delete(id)) salva(b);
  }}
}}
function libera() {{ boxes.forEach(b => b.querySelectorAll('input,textarea').forEach(e => {{ e.disabled = false; }})); }}
boxes.forEach(b => {{
  b.querySelectorAll('input,textarea').forEach(e => {{ e.disabled = true; }});
  b.querySelectorAll('input').forEach(i => i.addEventListener('change', () => salva(b)));
  const t = b.querySelector('textarea');
  t.addEventListener('input', () => {{ marca(b); conta(); clearTimeout(tempo.get(b)); tempo.set(b, setTimeout(() => salva(b), 1500)); }});
  t.addEventListener('blur', () => {{ clearTimeout(tempo.get(b)); salva(b); }});
}});
$('prox').addEventListener('click', ev => {{
  ev.preventDefault();
  const b = boxes.find(x => !x.classList.contains('feito'));
  if (!b) {{ $('prox').textContent = 'Tudo respondido'; return; }}
  b.scrollIntoView({{behavior: 'smooth', block: 'center'}}); setTimeout(() => b.querySelector('textarea').focus({{preventScroll: true}}), 400);
}});
const salvaArquivo = window.claude && window.claude.use ? window.claude.use('downloads') : Promise.resolve(null);
$('baixar').addEventListener('click', async () => {{
  const txt = JSON.stringify(lerLocal(), null, 1), dl = await salvaArquivo;
  if (dl) {{ try {{ await dl.save({{filename: CFG.arquivo, data: txt}}); }} catch (e) {{ $('aviso').append(' Não deu para baixar (' + ((e && e.code) || 'erro') + ').'); }} return; }}
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([txt], {{type: 'application/json'}}));
  a.download = CFG.arquivo; document.body.appendChild(a); a.click(); a.remove();
}});
function local(motivo) {{
  if (modo !== 'carregando') return;
  modo = 'local';
  const t = lerLocal(); boxes.forEach(b => {{ if (t[b.dataset.id]) preenche(b, t[b.dataset.id]); }});
  const av = $('aviso'); av.hidden = false; av.textContent = motivo + ' O que você escrever fica só neste navegador. Para eu ler, responda na página publicada';
  if (/^https:\\/\\//.test(CFG.link)) {{ av.append(' ('); const a = document.createElement('a'); a.href = CFG.link; a.textContent = CFG.link; av.append(a, ')'); }}
  av.append(' ou clique em «Baixar respostas» e salve o arquivo na pasta da revisão.');
  $('baixar').hidden = false; libera(); conta();
}}
conta();
const use = window.claude && window.claude.use;
if (!use) local('Esta cópia está fora da página publicada.');
else {{
  const espera = setTimeout(() => local('Não consegui ligar a página ao lugar onde as respostas ficam guardadas.'), 15000);
  use('db').then(db => {{
    if (!db) {{ clearTimeout(espera); local('Esta visualização não guarda respostas na página.'); return; }}
    col = db.collection('respostas');
    let primeira = true;
    const lento = setTimeout(() => {{ if (primeira) {{ $('aviso').hidden = false; $('aviso').textContent = 'As respostas já salvas ainda não carregaram; se escrever agora, pode substituir uma resposta anterior.'; libera(); }} }}, 10000);
    col.onSnapshot(snap => {{
      snap.docs.forEach(d => {{ const b = boxes.find(x => x.dataset.id === d.id); if (b) preenche(b, d.data() || {{}}); }});
      if (primeira) {{ primeira = false; clearTimeout(espera); modo = 'pagina'; libera(); }}
      if (!snap.metadata.fromCache) {{ clearTimeout(lento); if (modo === 'pagina' && /carregaram/.test($('aviso').textContent)) $('aviso').hidden = true; }}
      conta();
    }}, e => {{ clearTimeout(lento); $('aviso').hidden = false; $('aviso').textContent = 'A ligação com as respostas caiu (' + e.code + '). O que já foi salvo continua guardado; recarregue a página mais tarde.'; }});
  }}, () => {{ clearTimeout(espera); local('Esta visualização não guarda respostas na página.'); }});
}}
}})();
</script>
'''
    open(sys.argv[2], 'w', encoding='utf-8').write(out)
    print('página:', sys.argv[2], '·', len(itens), 'itens')


if __name__ == '__main__':
    main()
