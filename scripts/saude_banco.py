"""Inventário sob demanda, sem migração, gravação ou exposição do conteúdo das linhas."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("banco", type=Path, nargs="?", default=Path("data/cardline.db"))
    parser.add_argument("--integridade", action="store_true", help="Confere também índices e chaves estrangeiras.")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.banco.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        con.execute("BEGIN")  # os tamanhos e as contagens precisam retratar o mesmo instante
        print("Tabela                         Linhas    Dados MiB  Índices MiB   Total MiB")
        for name, data, indexes in con.execute("""
                SELECT s.tbl_name, SUM(IIF(s.type='table',pgsize,0)), SUM(IIF(s.type='index',pgsize,0))
                FROM dbstat d JOIN sqlite_schema s ON s.name=d.name WHERE aggregate=1
                GROUP BY s.tbl_name ORDER BY SUM(pgsize) DESC"""):
            quoted = name.replace('"', '""')
            count = con.execute(f'SELECT COUNT(*) FROM "{quoted}"').fetchone()[0]
            print(f"{name:28} {count:8} {data/2**20:12.2f} {indexes/2**20:12.2f} {(data+indexes)/2**20:11.2f}")
        if args.integridade:
            if con.execute("PRAGMA integrity_check").fetchall() != [("ok",)] or con.execute("PRAGMA foreign_key_check").fetchone():
                raise SystemExit("Falha de integridade. Confira o banco antes de fazer manutenção.")
            print("Integridade e chaves estrangeiras em ordem.")


if __name__ == "__main__":
    main()
