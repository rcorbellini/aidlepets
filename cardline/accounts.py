"""Excluir uma conta pela página (menu da foto): tudo o que é dela sai do aidlepets (LGPD, art. 18, VI).

Saem a conta, as sessões, os bichinhos (com o diário, o baú e as lutas), as sugestões e os votos, os avisos (e os aparelhos
que os recebiam), a foto do perfil e as linhas das cartas que vieram na cópia do banco do cardline (as pipelines, a coleção,
os selados, as listas, o feed), que o bichinho lia. A conta no cardline é outra: excluir aqui não apaga lá. A conta do
administrador não sai por aqui.
"""

from __future__ import annotations

import shutil

from . import auth, pet
from .config import Settings

OWNED_ROWS = ("collection", "sealed", "jobs", "user_values", "lists", "storages")  # o que veio do cardline, além das pipelines


def delete(settings: Settings, con, user_id: int) -> None:
    """Apaga a conta e tudo o que é dela."""
    user = auth.get_user(con, user_id)
    if user is None:
        raise LookupError("Essa conta não existe.")
    if auth.is_admin(con, settings, user):
        raise PermissionError("A conta do administrador não pode ser excluída pela página.")
    with con:  # as linhas das pipelines levam junto passos, cartas, posts, números e agendamentos (ON DELETE CASCADE)
        con.execute("DELETE FROM runs WHERE user_id = ?", (user_id,))
        for table in OWNED_ROWS:
            con.execute(f"DELETE FROM {table} WHERE user_id = ?", (user_id,))
        con.execute("DELETE FROM notifications WHERE trade_id IN (SELECT id FROM trades WHERE ? IN (user_a, user_b))",
                    (user_id,))  # o aviso de uma negociação que some, para a outra pessoa
        con.execute("DELETE FROM trades WHERE ? IN (user_a, user_b)", (user_id,))  # os itens vão junto
        con.execute("DELETE FROM shares WHERE ? IN (owner_id, user_id)", (user_id,))  # os que ela fez e os que recebeu numa negociação
        con.execute("DELETE FROM follows WHERE ? IN (follower_id, followee_id)", (user_id,))  # quem ela seguia e quem a seguia
        con.execute("DELETE FROM reactions WHERE user_id = ?", (user_id,))  # as reações dela nos cards dos outros
        con.execute("DELETE FROM comments WHERE user_id = ?", (user_id,))  # e os comentários
        con.execute("DELETE FROM events WHERE user_id = ?", (user_id,))  # os cards dela no feed (com as reações)
        con.execute("DELETE FROM idea_votes WHERE user_id = ?", (user_id,))  # os votos dela na caixa do rancho
        con.execute("DELETE FROM ideas WHERE user_id = ?", (user_id,))  # as sugestões dela (os votos das outras contas saem junto)
        pet.forget(con, user_id)  # o bichinho, o diário dele e as lutas
        con.execute("DELETE FROM notifications WHERE user_id = ?", (user_id,))
        con.execute("DELETE FROM push_subscriptions WHERE user_id = ?", (user_id,))
        con.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
        con.execute("DELETE FROM users WHERE id = ?", (user_id,))
    for service in ("logos", "fotos", "musicas", "youtube", "instagram"):  # a foto e o que veio do cardline
        shutil.rmtree(auth.account_dir(settings, service, user_id), ignore_errors=True)
