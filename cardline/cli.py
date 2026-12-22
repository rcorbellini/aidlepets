"""aidlepets: o bichinho que vive, luta e aprende com você (o pacote ainda se chama `cardline`, de onde ele saiu).

Fluxo comum:  cardline serve --site aidlepets   (a página, na porta 8000; a produção usa a 8001)
              cardline google --web             (o cliente OAuth do Google, uma vez)
"""

from __future__ import annotations

import argparse

from .config import Settings, load_settings


def cmd_serve(s: Settings, a: argparse.Namespace) -> None:
    from .config import for_site
    from .server import serve

    s = for_site(s, a.site)
    if a.ensaio:
        s.rehearsal = True
    serve(s, a.host, a.port)


def cmd_google(s: Settings, a: argparse.Namespace) -> None:
    """Salva um cliente OAuth do Google: o de TV (entrar pelo código e conectar o YouTube) ou, com --web, o de
    Aplicativo da Web (o botão "Fazer login com o Google" no endereço público, com https)."""
    from getpass import getpass

    from . import auth, youtube

    client_id = a.client_id or input("ID do cliente (…apps.googleusercontent.com): ")
    secret = getpass("Chave secreta do cliente (não aparece ao digitar): ")
    try:
        (auth.save_web_client if a.web else youtube.save_client)(s, client_id, secret)
    except ValueError as e:
        raise SystemExit(str(e)) from e
    if a.web:
        uri = auth.redirect_uri(s) if s.public_url else "<public_url>/api/auth/google/callback"
        print(f"Cliente web salvo (fora do git). No Google Cloud, o URI de redirecionamento autorizado é {uri}")
    else:
        print(f"Cliente salvo em {youtube.folder(s) / 'client.json'} (fora do git). Já dá para entrar na página.")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="cardline", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True, metavar="comando")

    sp = sub.add_parser("serve", help="abre a página local do bichinho")
    sp.add_argument("--host", default="127.0.0.1", help="use 0.0.0.0 para acessar de outro aparelho na rede")
    sp.add_argument("--port", type=int, default=8000)
    sp.add_argument("--site", choices=["cardline", "aidlepets"], default="aidlepets",
                    help="aidlepets: só o bichinho, com o endereço público do aidlepets_url")
    sp.add_argument("--ensaio", action="store_true",
                    help="o ensaio da virada, numa cópia do banco: sem a agenda e sem avisos no celular")
    sp.set_defaults(func=cmd_serve)

    sp = sub.add_parser("google", help="configura o cliente OAuth do Google (entrar na página)")
    sp.add_argument("client_id", nargs="?", help="ID do cliente (a chave secreta é pedida sem aparecer na tela)")
    sp.add_argument("--web", action="store_true",
                    help="cliente do tipo Aplicativo da Web: o botão do Google no endereço público (https)")
    sp.set_defaults(func=cmd_google)

    a = p.parse_args(argv)
    a.func(load_settings(), a)


if __name__ == "__main__":
    main()
