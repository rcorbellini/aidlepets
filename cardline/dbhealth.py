"""Saúde do SQLite. O resumo lê só os tamanhos e cabeçalhos, sem varrer o banco ou forçar checkpoint."""

import json
import sqlite3
import sys
import threading
import time
import weakref
from datetime import datetime
from pathlib import Path

_lock = threading.RLock()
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
    global _count, _slow, _total, _peak, _transactions, _busy, _long, _max_hold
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
        owner = _writer(str(path))
        stats.update(transactions=_transactions, busy=_busy, held_100ms=_long, max_held_ms=round(1000 * _max_hold, 2),
                     writer=owner[1] if owner else None,
                     held_ms=round((time.monotonic() - owner[2]) * 1000, 2) if owner else None)
        _transactions = _busy = _long = 0
        _max_hold = 0.0
        _count = _slow = 0
        _total = _peak = 0.0
    emit("sqlite_health", db_bytes=pages * size, free_bytes=free * size, wal_bytes=wal, **stats)


# Só metadados do código. Nunca guarde a conexão, os parâmetros ou o SQL expandido.
_writers = {}
_transactions = _busy = _long = 0
_max_hold = 0.0
SLOW = .1


def _writer(database):
    # Não substitua o finalizador nativo do SQLite. Ele fecha o arquivo na coleta da conexão.
    owner = _writers.get(database)
    if owner and owner[3]() is None:
        _writers.pop(database)
        return None
    return owner


def _site(frame):
    return f"{frame.f_globals.get('__name__', '?')}.{frame.f_code.co_name}:{frame.f_lineno}"


class Connection(sqlite3.Connection):
    """Cronometra as escritas do jogo, inclusive o tempo entre a primeira escrita e o fim da transação."""

    def __init__(self, database, *args, **kwargs):
        super().__init__(database, *args, **kwargs)
        self._database = str(database)
        self._since = None

    def _finish(self, outcome):
        global _transactions, _long, _max_hold
        if self._since is None:
            return
        elapsed = time.monotonic() - self._since
        with _lock:
            if _writers.get(self._database, (None,))[0] == id(self):
                _writers.pop(self._database)
            _transactions += 1
            _long += elapsed >= SLOW
            _max_hold = max(_max_hold, elapsed)
        self._since = None
        if elapsed >= SLOW or outcome == "close":
            emit("sqlite_transaction", origin=self._origin, outcome=outcome, held_ms=round(elapsed * 1000, 2))

    def _run(self, execute, sql, args):
        global _busy
        start = time.monotonic()
        try:
            result = execute(sql, *args)
        except sqlite3.Error as exc:
            code = getattr(exc, "sqlite_errorcode", 0) or 0
            if code & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                with _lock:
                    _busy += 1
                    owner = _writer(self._database)
                now = time.monotonic()
                emit("sqlite_wait", site=_site(sys._getframe(2)), code=exc.sqlite_errorname,
                     wait_ms=round((now - start) * 1000, 2),
                     writer=owner[1] if owner else None, held_ms=round((now - owner[2]) * 1000, 2) if owner else None)
            if not self.in_transaction:
                self._finish("rollback")
            raise
        now = time.monotonic()
        if self.in_transaction and self._since is None:
            self._since = now
            self._origin = _site(sys._getframe(2))
            with _lock:
                _writers[self._database] = (id(self), self._origin, now, weakref.ref(self))
        elif not self.in_transaction:
            self._finish("sql")
        if now - start >= SLOW:
            emit("sqlite_slow", site=_site(sys._getframe(2)), elapsed_ms=round((now - start) * 1000, 2))
        return result

    def execute(self, sql, parameters=(), /):
        if sql.startswith(("SELECT ", "select ", "PRAGMA ")):
            return super().execute(sql, parameters)
        return self._run(super().execute, sql, (parameters,))

    def executemany(self, sql, parameters, /):
        return self._run(super().executemany, sql, (parameters,))

    def executescript(self, sql, /):
        return self._run(super().executescript, sql, ())

    def commit(self):
        super().commit()
        self._finish("commit")

    def rollback(self):
        super().rollback()
        self._finish("rollback")

    def __exit__(self, kind, value, traceback):
        try:
            return super().__exit__(kind, value, traceback)
        finally:
            if not self.in_transaction:
                self._finish("rollback" if kind else "commit")

    def close(self):
        super().close()
        self._finish("close")
