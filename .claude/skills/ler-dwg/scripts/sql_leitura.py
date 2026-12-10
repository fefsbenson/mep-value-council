"""sql_leitura — consulta SQL que só lê, travada no código e não na lembrança.

Três travas independentes, todas antes de o dado responder:

  1. texto: uma instrução só (um ``;`` seguido de mais SQL é recusado, ignorando o que está
     dentro de aspas e de comentário) e a instrução começa por SELECT ou WITH;
  2. conexão: ``PRAGMA query_only = ON`` (o SQLite recusa qualquer escrita);
  3. autorizador do SQLite: só passa SELECT, leitura de coluna, CTE recursiva e função que não
     esteja na lista negra (``load_extension`` e afins). DELETE, UPDATE, INSERT, DROP, CREATE,
     ATTACH, PRAGMA e transação são negados na preparação, inclusive dentro de CTE.

Uso:
    from core.dados.sql_leitura import travar, consultar, ConsultaRecusada
    con = sqlite3.connect(":memory:")   # ou abrir_arquivo(caminho), que já abre em mode=ro
    ... carrega as tabelas ...
    travar(con)                         # a partir daqui a conexão só lê
    colunas, linhas = consultar(con, "SELECT ...")

Stdlib apenas: é importado pelo ``ler-dwg`` (venv próprio) e pelo livro de resultados.
"""
from __future__ import annotations

import re
import sqlite3
import time
from pathlib import Path

PERMITIDOS = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
              getattr(sqlite3, "SQLITE_RECURSIVE", 33)}
FUNCOES_NEGADAS = {"load_extension", "writefile", "readfile", "edit", "fts3_tokenizer"}
TETO_SEGUNDOS = 20.0        # consulta que só lê também pode travar a máquina (CTE recursiva sem fim, produto cartesiano)


class ConsultaRecusada(ValueError):
    """A consulta tentou fazer algo além de ler. Recusar é o comportamento correto."""


def _autorizador(acao, arg1, arg2, banco, gatilho):
    if acao not in PERMITIDOS:
        return sqlite3.SQLITE_DENY
    if acao == sqlite3.SQLITE_FUNCTION and (arg2 or "").lower() in FUNCOES_NEGADAS:
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK


def travar(con: sqlite3.Connection) -> sqlite3.Connection:
    """Liga as travas 2 e 3 na conexão. Depois disto ela não escreve nem destrava."""
    con.commit()
    con.execute("PRAGMA query_only = ON")
    con.set_authorizer(_autorizador)
    return con


def abrir_arquivo(caminho: str | Path) -> sqlite3.Connection:
    """Abre um arquivo SQLite em modo somente leitura (mode=ro) e já travado."""
    uri = Path(caminho).resolve().as_uri() + "?mode=ro"
    return travar(sqlite3.connect(uri, uri=True))


def _sem_literais(sql: str) -> str:
    """Troca strings, identificadores entre aspas e comentários por espaço."""
    out, i, n = [], 0, len(sql)
    while i < n:
        c = sql[i]
        if c in "'\"`[":
            fim = "]" if c == "[" else c
            j = i + 1
            while j < n:
                if sql[j] == fim:
                    if fim != "]" and j + 1 < n and sql[j + 1] == fim:   # aspas dobradas
                        j += 2
                        continue
                    break
                j += 1
            out.append(" ")
            i = j + 1
        elif sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        elif sql.startswith("/*", i):
            j = sql.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        else:
            out.append(c)
            i += 1
    return "".join(out)


def validar_texto(sql: str) -> str:
    """Trava 1. Devolve a instrução limpa (sem ';' final) ou levanta ConsultaRecusada."""
    limpo = _sem_literais(sql)
    corpo = limpo.strip().rstrip(";").strip()
    if ";" in corpo:
        raise ConsultaRecusada("recusado: mais de uma instrução na consulta (só uma, e só de leitura)")
    m = re.match(r"[\s(]*([A-Za-z]+)", corpo)
    if not m or m.group(1).upper() not in ("SELECT", "WITH"):
        primeira = m.group(1).upper() if m else "?"
        raise ConsultaRecusada(f"recusado: '{primeira}' — só SELECT (ou WITH ... SELECT) é aceito")
    return sql.strip().rstrip().rstrip(";")


def consultar(con: sqlite3.Connection, sql: str, params=(), teto: float | None = None) -> tuple[list[str], list[tuple]]:
    """Roda uma consulta de leitura numa conexão já travada, com teto de tempo (TETO_SEGUNDOS)."""
    texto = validar_texto(sql)
    limite = time.monotonic() + (TETO_SEGUNDOS if teto is None else teto)
    con.set_progress_handler(lambda: 1 if time.monotonic() > limite else 0, 20_000)   # 1 interrompe a consulta
    try:
        cur = con.execute(texto, params)
        colunas, linhas = [d[0] for d in cur.description or ()], cur.fetchall()
    except sqlite3.ProgrammingError as ex:            # "one statement at a time" (vem antes: é subclasse de DatabaseError)
        raise ConsultaRecusada(f"recusado: {ex}") from ex
    except sqlite3.OperationalError as ex:
        if "interrupted" in str(ex):
            raise ConsultaRecusada(f"recusado: a consulta passou de {TETO_SEGUNDOS if teto is None else teto:g} s e foi interrompida") from ex
        msg = str(ex)
        if "not authorized" in msg or "readonly" in msg or "query_only" in msg:
            raise ConsultaRecusada(f"recusado pelo SQLite: {msg} (a consulta só pode ler)") from ex
        raise
    except sqlite3.DatabaseError as ex:
        msg = str(ex)
        if "not authorized" in msg or "readonly" in msg or "query_only" in msg:
            raise ConsultaRecusada(f"recusado pelo SQLite: {msg} (a consulta só pode ler)") from ex
        raise
    finally:
        con.set_progress_handler(None, 0)
    return colunas, linhas
