"""Quem vê quem no aidlepets: a regra que o bichinho usa para mostrar os das outras contas (o rancho, a praça, as lutas).

Vem do feed do cardline, de onde a cópia do banco trouxe os perfis públicos, os compartilhamentos e quem segue quem. O
feed, os cards e os rankings ficaram no cardline.
"""

from __future__ import annotations

import sqlite3

from . import auth


def visible(con: sqlite3.Connection, user: auth.User) -> set[int]:
    """As contas que a pessoa pode ver (a dela, os perfis públicos, quem compartilhou com ela e quem aceitou o pedido dela
    para seguir), sem o acesso do administrador: o feed é de quem ela escolheu acompanhar."""
    ids = {user.id} | {r[0] for r in con.execute("SELECT id FROM users WHERE public = 1")}
    ids |= {r[0] for r in con.execute("SELECT owner_id FROM shares WHERE email = ?", (user.email,))}
    ids |= {r[0] for r in con.execute("SELECT followee_id FROM follows WHERE follower_id = ? AND status = 'ok'", (user.id,))}
    return ids


def following(con: sqlite3.Connection, user_id: int) -> set[int]:
    return {r[0] for r in con.execute("SELECT followee_id FROM follows WHERE follower_id = ? AND status = 'ok'", (user_id,))}


def _person(con: sqlite3.Connection, user_id: int, cache: dict) -> dict:
    if user_id not in cache:
        u = auth.get_user(con, user_id)  # o nome e o endereço, nunca o e-mail
        cache[user_id] = {"id": user_id, "handle": u.handle, "name": u.name, "picture": u.picture} if u else {"id": user_id}
    return cache[user_id]
