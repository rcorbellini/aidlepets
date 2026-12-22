"""Servidor de teste para conferir a página no navegador, sem tocar no aidlepets de verdade.

Cria (ou reaproveita) um aidlepets numa pasta à parte, com duas contas: o administrador (dono@teste.dev, @dono) e
uma conta comum (amiga@teste.dev, @amiga, com uma abertura pronta, de onde um bichinho pode nascer). Os sets e, se
pedido, as cartas de alguns sets vêm do banco de verdade, aberto só para leitura.

    uv run python scripts/qa_server.py /tmp/qa --cartas 5,10,pkm-sv03.5

Os cookies de sessão das duas contas ficam em <pasta>/tokens.json ({"boss": …, "friend": …}): no Playwright,
`context.add_cookies([{"name": "cardline_sessao", "value": token, "url": "http://127.0.0.1:8765"}])`.
Para parar: o PID do python está em `ss -ltnp | grep 8765` (o `$!` de um `uv run` em segundo plano é o do uv).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import uvicorn

from cardline import auth, db, server
from cardline.config import Settings

REAL_DB = Path(__file__).resolve().parent.parent / "data" / "cardline.db"


def copy_catalog(con, codes: list[str]) -> None:
    """Os sets (todos) e as cartas dos sets pedidos, do banco de verdade, aberto só para leitura. As colunas vão pelo
    nome: num banco migrado a ordem delas é outra."""
    con.execute(f"ATTACH DATABASE 'file:{REAL_DB}?mode=ro' AS real")
    for table, where, args in (("sets", "", ()),
                               ("cards", f" WHERE set_code IN ({','.join('?' * len(codes))})", tuple(codes))):
        if table == "cards" and not codes:
            continue
        cols = ", ".join(r[1] for r in con.execute(f"PRAGMA real.table_info({table})")
                         if r[1] in {c[1] for c in con.execute(f"PRAGMA main.table_info({table})")})
        con.execute(f"INSERT OR IGNORE INTO main.{table}({cols}) SELECT {cols} FROM real.{table}{where}", args)
    con.commit()
    con.execute("DETACH DATABASE real")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="pasta do cardline de teste (criada se não existir)")
    p.add_argument("--cartas", default="", help="sets cujas cartas vêm do banco de verdade, ex.: 5,10,pkm-sv03.5")
    p.add_argument("--port", type=int, default=8765)
    a = p.parse_args()
    root = a.root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    settings = Settings(root=root, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    if REAL_DB.exists() and not con.execute("SELECT 1 FROM sets").fetchone():
        copy_catalog(con, [c.strip() for c in a.cartas.split(",") if c.strip()])
    boss = auth.upsert_user(con, "dono@teste.dev", "Dono Teste")
    friend = auth.upsert_user(con, "amiga@teste.dev", "Amiga Teste")
    if not con.execute("SELECT 1 FROM runs").fetchone():  # uma abertura pronta da amiga (como as que a cópia trouxe)
        with con:
            con.execute("INSERT INTO runs(kind, video, video_name, video_sha1, dir, status, created_at, finished_at, user_id)"
                        " VALUES ('abertura', '', 'abertura-da-amiga.mp4', 'qa', '', 'done', ?, ?, ?)",
                        (db.now(), db.now(), friend.id))
    tokens = {"boss": auth.new_session(con, boss.id), "friend": auth.new_session(con, friend.id)}
    (root / "tokens.json").write_text(json.dumps(tokens))
    print(f"aidlepets de teste em http://127.0.0.1:{a.port} (sessões em {root / 'tokens.json'})", flush=True)
    uvicorn.run(server.create_app(settings), host="127.0.0.1", port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
