"""O cliente OAuth do Google (as credenciais do login, em data/google/, fora do git) e a chamada HTTP que o login usa.

Dois clientes: o de "TVs e dispositivos de entrada limitada" (`client.json`), que entra pelo código em google.com/device
onde não há https, e o de "Aplicativo da Web" (`web.json`, `auth.save_web_client`), do botão no endereço público.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .config import Settings

DEVICE_URL = "https://oauth2.googleapis.com/device/code"
TOKEN_URL = "https://oauth2.googleapis.com/token"


def folder(settings: Settings) -> Path:
    return settings.data_dir / "google"


def _read(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.chmod(0o600)  # segredo do cliente: só o dono lê
    tmp.replace(path)


def client(settings: Settings) -> dict | None:
    return _read(folder(settings) / "client.json")


def save_client(settings: Settings, client_id: str, client_secret: str) -> None:
    client_id, client_secret = client_id.strip(), client_secret.strip()
    if not client_id.endswith(".apps.googleusercontent.com") or not client_secret:
        raise ValueError("Use o ID e a chave secreta de um cliente OAuth do Google (o ID termina em "
                         ".apps.googleusercontent.com).")
    _write(folder(settings) / "client.json", {"client_id": client_id, "client_secret": client_secret})


def _request(method: str, url: str, *, form: dict | None = None, body: dict | None = None,
             headers: dict | None = None, data: bytes | None = None, timeout: float = 60):
    """Faz a chamada e devolve (status, cabeçalhos, JSON). Erros HTTP voltam como status, não como exceção."""
    headers = dict(headers or {})
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return resp.status, resp.headers, json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            payload = json.loads(raw) if raw.strip() else {}
        except ValueError:
            payload = {"error": raw.decode(errors="replace")[:300]}
        return e.code, e.headers, payload


def _message(payload: dict) -> str:
    err = payload.get("error")
    if isinstance(err, dict):
        return err.get("message", "erro")
    return str(payload.get("error_description") or err or payload)
