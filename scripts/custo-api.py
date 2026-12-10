#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Custo de API equivalente das sessões de trabalho (R62.1) — para precificar projeto pelo custo e para
conferir, depois da obra, a estimativa contra o que ela consumiu.

Lê as transcrições das sessões (~/.claude/projects/**.jsonl, com os subagentes), soma os tokens de cada
resposta uma vez só (por id de mensagem) e aplica o preço de tabela de cada modelo. O plano de assinatura
não cobra por token: o número é custo-sombra, "como se fosse API".

Uso:
  python3 scripts/custo-api.py "reforma-cliente-b-2603/eletrico" "reforma-cliente-a-2703/eletrico"
      lista cada sessão que cita algum dos termos: período, citações, tokens e custo
  python3 scripts/custo-api.py --sessao f7d8e217 --corte 2026-11-06T01:45
      uma sessão (id ou começo do id) com os subagentes dela, fatiada antes/depois do corte (UTC)
  --pasta meu-projeto   só as pastas de projeto cujo nome contém o texto (a varredura inteira leva minutos)
  --como fable-5-2          recalcula tudo ao preço de um modelo (o que custaria hoje)

Limites: a sessão que cita a obra pode ter feito outras coisas (olhar as citações e o período antes de usar o
número); "horas com atividade" são horas do relógio com resposta do modelo, não horas dedicadas do operador.
Saída 0 = achou sessão; 2 = nenhuma sessão casa; 3 = argumento inválido.
"""
import argparse, collections, glob, json, os, sys

# US$ por milhão de tokens: (entrada, saída, leitura de cache). Tabela da skill claude-api, de 03/11/2026.
PRECO = {
    "fable-5-2": (8.0, 40.0, 0.20), "mythos-5-2": (8.0, 40.0, 0.20),
    "fable-5-1": (10.0, 50.0, 0.25), "fable-5": (10.0, 50.0, 1.00),
    "opus-5-5": (4.0, 20.0, 0.20), "opus-5": (5.0, 25.0, 0.50), "opus-4": (5.0, 25.0, 0.50),
    "sonnet-5-5": (2.0, 10.0, 0.10), "sonnet-5": (2.0, 10.0, 0.20), "sonnet-4": (3.0, 15.0, 0.30),
    "haiku-5-5": (0.10, 0.50, 0.01), "haiku-4": (1.0, 5.0, 0.10),
}
ESCRITA = (1.25, 2.0)          # escrita de cache: 5 min e 1 h, em múltiplos do preço de entrada


def preco_de(modelo):
    for k in sorted(PRECO, key=len, reverse=True):      # o nome mais longo primeiro: opus-5-5 antes de opus-5
        if k in (modelo or ""):
            return PRECO[k]
    return None


def custo(tok, modelo):
    p = preco_de(modelo)
    if not p:
        return None
    base = tok["in"]*p[0] + tok["out"]*p[1] + tok["cr"]*p[2]
    return tuple((base + tok["cw"]*p[0]*m)/1e6 for m in ESCRITA)


def ler(arquivo, corte=None):
    """Devolve {fatia: {modelo: tokens}}, as horas com atividade por fatia e o período da sessão."""
    fat = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    horas = collections.defaultdict(set)
    vistos, t0, t1 = set(), None, None
    with open(arquivo, errors="ignore") as f:
        for linha in f:
            try:
                o = json.loads(linha)
            except ValueError:
                continue
            ts = o.get("timestamp") or ""
            if ts:
                t0 = ts if t0 is None or ts < t0 else t0
                t1 = ts if t1 is None or ts > t1 else t1
            m = o.get("message") or {}
            u = m.get("usage")
            if o.get("type") != "assistant" or not u or m.get("id") in vistos:
                continue
            vistos.add(m.get("id"))
            k = "tudo" if not corte else ("antes do corte" if ts < corte else "depois do corte")
            horas[k].add(ts[:13])
            c = fat[k][m.get("model", "?")]
            c["in"] += u.get("input_tokens", 0) or 0
            c["cw"] += u.get("cache_creation_input_tokens", 0) or 0
            c["cr"] += u.get("cache_read_input_tokens", 0) or 0
            c["out"] += u.get("output_tokens", 0) or 0
            c["msgs"] += 1
    return fat, horas, (t0 or "")[:16], (t1 or "")[:16]


def linha_custo(por_modelo, como):
    tot = collections.Counter()
    lo = hi = 0.0
    sem_preco = []
    for modelo, tok in por_modelo.items():
        tot.update(tok)
        c = custo(tok, como or modelo)
        if c is None:
            if tok["out"]:
                sem_preco.append(modelo)
            continue
        lo += c[0]; hi += c[1]
    s = (f"respostas {tot['msgs']} | entrada {tot['in']/1e6:.2f} M | escrita de cache {tot['cw']/1e6:.2f} M | "
         f"leitura de cache {tot['cr']/1e6:.1f} M | saída {tot['out']/1e6:.2f} M | US$ {lo:,.0f}–{hi:,.0f}")
    if sem_preco:
        s += f" | sem preço na tabela: {', '.join(sorted(set(sem_preco)))}"
    return s


def main():
    ap = argparse.ArgumentParser(description="Custo de API equivalente das sessões (ver o cabeçalho do arquivo).")
    ap.add_argument("termos", nargs="*", help="textos procurados nas sessões (caminho da obra, por exemplo)")
    ap.add_argument("--sessao", help="id da sessão, ou o começo dele")
    ap.add_argument("--corte", help="instante UTC (AAAA-MM-DDTHH:MM) para fatiar a sessão em antes/depois")
    ap.add_argument("--pasta", default="", help="só pastas de projeto cujo nome contém este texto")
    ap.add_argument("--como", help="recalcula ao preço deste modelo, ex.: fable-5-2")
    ap.add_argument("--base", default=os.path.expanduser("~/.claude/projects"))
    a = ap.parse_args()
    if not a.termos and not a.sessao:
        print("informe ao menos um termo ou --sessao", file=sys.stderr); return 3
    if a.como and not preco_de(a.como):
        print(f"modelo sem preço na tabela: {a.como}", file=sys.stderr); return 3
    if a.corte and not a.sessao:
        print("--corte só vale com --sessao", file=sys.stderr); return 3

    arquivos = sorted(set(glob.glob(os.path.join(a.base, "*", "*.jsonl")) +
                          glob.glob(os.path.join(a.base, "*", "*", "subagents", "*.jsonl"))))
    arquivos = [f for f in arquivos if a.pasta in os.path.relpath(f, a.base).split(os.sep)[0]]

    if a.sessao:
        alvo = [f for f in arquivos if os.path.basename(f).startswith(a.sessao)
                or (os.sep + a.sessao) in os.path.dirname(f)]
        if not alvo:
            print("nenhuma sessão com esse id"); return 2
        fat = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        horas = collections.defaultdict(set)
        for f in alvo:
            ff, hh, _, _ = ler(f, a.corte)
            for k, pm in ff.items():
                for modelo, tok in pm.items():
                    fat[k][modelo].update(tok)
                horas[k] |= hh[k]
        print(f"sessão {a.sessao}: {len(alvo)} arquivo(s), com os subagentes" + (f" | preço de {a.como}" if a.como else ""))
        for k in sorted(fat):
            print(f"  {k}: {linha_custo(fat[k], a.como)} | horas com atividade {len(horas[k])}")
        return 0

    achou = 0
    for f in arquivos:
        try:
            bruto = open(f, errors="ignore").read()
        except OSError:
            continue
        cit = {t: bruto.count(t) for t in a.termos}
        if not any(cit.values()):
            continue
        achou += 1
        fat, horas, t0, t1 = ler(f)
        print(f"{t0} → {t1} | {os.path.relpath(f, a.base)[-64:]} | citações {cit} | "
              f"{linha_custo(fat['tudo'], a.como)} | horas {len(horas['tudo'])}")
    if not achou:
        print("nenhuma sessão cita os termos"); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
