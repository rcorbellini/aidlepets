"""As pipelines nos testes do bichinho: o aidlepets não roda pipelines (elas ficaram no cardline), mas a cópia do banco
traz as de antes, e o bichinho nasce delas e lê as cartas delas na coleção. Aqui elas entram direto no banco, como vieram."""

from __future__ import annotations

import hashlib

from cardline import db


def add_run(con, user_id: int, name: str = "abertura.mp4", status: str = "queued", kind: str = "abertura",
            game: str = "lorcana") -> int:
    """Uma linha de pipeline (sem vídeo nem pasta: o aidlepets não abre nenhuma)."""
    with con:
        cur = con.execute("INSERT INTO runs(kind, video, video_name, video_sha1, dir, status, created_at, user_id, game)"
                          " VALUES (?, ?, ?, ?, '', ?, ?, ?, ?)",
                          (kind, name, name, hashlib.sha1(f"{user_id}:{name}".encode()).hexdigest(), status, db.now(),
                           user_id, game))
    return cur.lastrowid


def add_cards(con, run_id: int, user_id: int, cards: list[tuple[str, float | None]]) -> None:
    """As cartas da pipeline na coleção do dono (o que o `register` do cardline gravava)."""
    with con:
        con.executemany("INSERT INTO collection(card_id, foil, price_usd, added_at, pack, slot, video_time, scan_uid, run_id,"
                        " user_id, crop) VALUES (?, 0, ?, ?, 1, ?, ?, ?, ?, ?, ?)",
                        [(cid, price, db.now(), n, float(n), f"{n:02d}", run_id, user_id, f"crops/{n:02d}.jpg")
                         for n, (cid, price) in enumerate(cards, 1)])
