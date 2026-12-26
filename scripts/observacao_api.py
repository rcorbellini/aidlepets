"""Resume por conta e rota os picos da API e as recusas hipotéticas das 72 horas."""

import argparse
import json
from collections import Counter, defaultdict
from math import ceil
from pathlib import Path


def summary(rows):
    times = sorted(r["ms"] for r in rows)
    second = Counter(int(r["at"]) for r in rows)
    minute = Counter(int(r["at"] // 60) for r in rows)
    return (len(times), max(second.values()), max(minute.values()), times[ceil(len(times) * .95) - 1],
            sum(r["status"] >= 400 for r in rows), sum(r["status"] == 429 for r in rows),
            sum(bool(r["would_429"]) for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", nargs="?", type=Path, default=Path("data/observacao-72h.jsonl"))
    parser.add_argument("--detalhar", action="store_true", help="Separa cada conta por origem e rota.")
    args = parser.parse_args()
    groups = defaultdict(list)
    causes = Counter()
    with args.arquivo.open(encoding="utf-8") as file:
        for line in file:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                print("Linha incompleta ignorada.")
                continue
            account = row["account"] or "anônimos"
            route = f'{row["method"]} {row["route"]}'
            causes.update(row["would_429"])
            groups["Total"].append(row)
            groups[account].append(row)
            groups[route].append(row)
            if args.detalhar:
                groups[f'{account} {row["source"]} {route}'].append(row)
    print("Pedidos  Pico/s  Pico/min  P95 ms  Erros  429 reais  429 simulados  Grupo")
    for name, rows in groups.items():
        n, sec, minute, p95, errors, actual, simulated = summary(rows)
        print(f"{n:7} {sec:7} {minute:9} {p95:7.1f} {errors:6} {actual:10} {simulated:14}  {name}")
    print("Motivos das recusas simuladas (um pedido pode ter mais de um)", dict(causes))


if __name__ == "__main__":
    main()
