"""Ensaio de 72 horas. Só observa, sem decidir a resposta ou guardar credenciais."""

import asyncio
import hashlib
import json
import secrets
import sqlite3
import time
from collections import Counter, OrderedDict, deque
from pathlib import Path

from . import dbhealth

WINDOW = 72 * 3600
RETENTION = 7 * 86400
MAX_BYTES = 128 * 1024 * 1024
# Reposição por minuto e capacidade de cada balde.
READ = (120, 30)
WRITE = (60, 20)
SPECIAL = {
    ("GET", "/api/pet"): (30, 10),
    ("GET", "/api/pet/defense"): (30, 10),
    ("GET", "/api/pet/lair"): (30, 10),
    ("POST", "/api/pet/spar"): (15, 5),
}


class Trial:
    def __init__(self, directory: Path):
        self.marker = directory / "observacao-72h.inicio"
        self.path = directory / "observacao-72h.jsonl"
        self.end = 0
        self.secret = secrets.token_bytes(32)
        self.buckets = OrderedDict()
        self.streams = Counter()
        self.rows = deque(maxlen=8192)
        self.lost = 0
        self.full = False

    def start(self):
        try:
            self.marker.touch(mode=0o600, exist_ok=False)
        except FileExistsError:
            pass
        except OSError:
            dbhealth.emit("trial_unavailable")
            return
        try:
            self.end = self.marker.stat().st_mtime + WINDOW
            dbhealth.emit("trial_window", until=self.end)
        except OSError:
            dbhealth.emit("trial_unavailable")

    def flush(self):
        if not self.end:
            return
        try:
            if time.time() >= self.end - WINDOW + RETENTION:
                self.path.unlink(missing_ok=True)
                self.end = 0
                return
            if time.time() >= self.end:
                self.buckets.clear()
            if not self.rows:
                return
            batch = [self.rows.popleft() for _ in range(len(self.rows))]
            self.path.touch(mode=0o600, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as out:
                if out.tell() + sum(map(len, batch)) > MAX_BYTES:
                    dbhealth.emit("trial_full")
                    self.full = True
                    return
                out.writelines(batch)
            if self.lost:
                dbhealth.emit("trial_overflow", lost=self.lost)
                self.lost = 0
        except OSError:
            dbhealth.emit("trial_write_error")

    async def drain(self, stop: asyncio.Event):
        while not stop.is_set() and self.end:
            try:
                await asyncio.wait_for(stop.wait(), timeout=5)
            except asyncio.TimeoutError:
                pass
            await asyncio.to_thread(self.flush)

    def simulate(self, key, method, path, now, anonymous=False):
        if anonymous:
            rules = {"anon": (60, 20)}
        elif method in ("GET", "HEAD"):
            rules = {"read": READ}
        else:
            rules = {"write": WRITE}
        if not anonymous and (method, path) in SPECIAL:
            rules[path] = SPECIAL[method, path]
        balances = {}
        for name, (rate, capacity) in rules.items():
            left, last = self.buckets.get((key, name), (capacity, now))
            balances[name] = min(capacity, left + max(0, now - last) * rate / 60)
        reasons = [name for name, left in balances.items() if left < 1]
        for name, left in balances.items():
            self.buckets[key, name] = (left - int(not reasons), now)
            self.buckets.move_to_end((key, name))
        while len(self.buckets) > 8192:
            self.buckets.popitem(last=False)
        return reasons


class Observe:
    def __init__(self, app, trial: Trial):
        self.app = app
        self.trial = trial

    async def __call__(self, scope, receive, send):
        t = self.trial
        at = time.time()
        if scope["type"] != "http" or not scope["path"].startswith("/api/"):
            return await self.app(scope, receive, send)
        start = time.monotonic()
        try:
            if at >= t.end or t.full:
                return await self.app(scope, receive, send)
            return await self._record(scope, receive, send, at, start)
        except sqlite3.Error as exc:
            dbhealth.failure("http", exc, start)
            raise

    async def _record(self, scope, receive, send, at, start):
        t = self.trial
        status = 500
        stream = None
        elapsed = None
        reasons = []
        alias = None
        source = "anon"
        route = "?"
        method = scope["method"] if scope["method"] in ("GET", "HEAD", "POST", "PUT", "DELETE", "PATCH", "OPTIONS") else "?"

        def identify(user, source_name):
            nonlocal alias, source, reasons
            source = source_name
            alias = hashlib.blake2s(str(user).encode(), key=t.secret, digest_size=10).hexdigest()
            reasons = t.simulate(alias, method, scope["path"], time.monotonic())

        scope["observer_identify"] = identify

        def measure():
            nonlocal route, stream, reasons, elapsed
            elapsed = round((time.monotonic() - start) * 1000, 2)
            route = getattr(scope.get("route"), "path", "?")
            if alias is None:
                # Chave efêmera só em memória, sem guardar o IP ou seu resumo no arquivo.
                host = (scope.get("client") or ("?",))[0]
                key = hashlib.blake2s(str(host).encode(), key=t.secret, digest_size=10).hexdigest()
                reasons = t.simulate(key, method, route, time.monotonic(), anonymous=True)
            elif route == "/api/pet/ao-vivo" and status == 200:
                stream = alias
                t.streams[stream] += 1
                if t.streams[stream] > 3:
                    reasons.append("sse")

        async def observe(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                measure()
            await send(message)

        try:
            await self.app(scope, receive, observe)
        finally:
            scope.pop("observer_identify", None)
            if elapsed is None:
                measure()
            if stream:
                t.streams[stream] -= 1
                if not t.streams[stream]:
                    del t.streams[stream]
            if len(t.rows) == t.rows.maxlen:
                t.lost += 1
            t.rows.append(json.dumps(dict(at=round(at, 3), account=alias, source=source, method=method,
                                          route=route, status=status, ms=elapsed, would_429=reasons)) + "\n")
