"""Saúde do SQLite. O resumo lê só os tamanhos e cabeçalhos, sem varrer o banco ou forçar checkpoint."""

import json
import sqlite3
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

_lock = threading.Lock()
_count = _slow = 0
_total = _peak = 0.0


def emit(event: str, **values) -> None:
    try:
        print(json.dumps(dict(at=datetime.now().astimezone().isoformat(timespec="seconds"),
                              event=event, **values)), file=sys.stderr, flush=True)
    except OSError:
        pass  # Uma falha no log não derruba o jogo.


def opened(seconds: float) -> None:
    global _count, _slow, _total, _peak
    with _lock:
        _count += 1
        _slow += seconds >= .1
        _total += seconds
        _peak = max(_peak, seconds)


def failure(stage: str, exc: Exception, start: float | None = None) -> None:
    if isinstance(exc, sqlite3.Error):
        emit("sqlite_error", stage=stage, code=getattr(exc, "sqlite_errorname", type(exc).__name__),
             elapsed_ms=round((time.monotonic() - start) * 1000) if start is not None else None)


def snapshot(path: Path) -> None:
    global _count, _slow, _total, _peak
    try:
        con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=.2)
        try:
            pages = con.execute("PRAGMA page_count").fetchone()[0]
            size = con.execute("PRAGMA page_size").fetchone()[0]
            free = con.execute("PRAGMA freelist_count").fetchone()[0]
        finally:
            con.close()
        try:
            wal = Path(str(path) + "-wal").stat().st_size
        except FileNotFoundError:
            wal = 0
    except (sqlite3.Error, OSError) as exc:
        emit("sqlite_snapshot_error", code=getattr(exc, "sqlite_errorname", type(exc).__name__))
        return
    with _lock:
        stats = dict(opens=_count, slow_100ms=_slow, avg_ms=round(1000 * _total / max(_count, 1), 2),
                     max_ms=round(1000 * _peak, 2))
        _count = _slow = 0
        _total = _peak = 0.0
    emit("sqlite_health", db_bytes=pages * size, free_bytes=free * size, wal_bytes=wal, **stats)
