"""Configuração do projeto: caminhos e preferências lidas de `cardline.toml`."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field, fields, replace
from pathlib import Path


@dataclass
class Settings:
    root: Path
    # o endereço público do processo (o login do Google volta para ele); no `--site aidlepets`, é o `aidlepets_url`
    public_url: str = ""
    aidlepets_url: str = ""
    admin_email: str = ""  # quem administra; vazio = o primeiro a entrar
    # quem pode criar conta: "*" = qualquer conta do Google; uma lista fecha a entrada
    allowed_emails: list[str] = field(default_factory=lambda: ["*"])
    rehearsal: bool = False  # interno: o ensaio da virada (`cardline serve --ensaio`): sem a agenda e sem avisos no celular
    site: str = "cardline"  # interno: qual dos dois sites este processo atende (`cardline serve --site`; não vem do toml)

    @property
    def data_dir(self) -> Path:
        return self.root / "data"

    @property
    def cache_dir(self) -> Path:
        return self.data_dir / "cache"

    @property
    def images_dir(self) -> Path:
        return self.cache_dir / "images"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "cardline.db"


def load_settings(root: Path | None = None) -> Settings:
    """`cardline.toml` (no git) e, por cima, `data/config.toml`: o que é só desta instalação (e-mails das contas)."""
    root = Path(root or os.environ.get("CARDLINE_HOME") or Path.cwd()).resolve()
    cfg: dict = {}
    known = {f.name for f in fields(Settings)} - {"root", "site", "rehearsal"}
    for path in (root / "cardline.toml", root / "data" / "config.toml"):
        if path.exists():
            part = tomllib.loads(path.read_text())
            unknown = set(part) - known
            if unknown:
                raise SystemExit(f"{path.name}: chaves desconhecidas: {', '.join(sorted(unknown))}")
            cfg.update(part)
    return Settings(root=root, **cfg)


SITES = ("cardline", "aidlepets")


def for_site(settings: Settings, site: str) -> Settings:
    """O site do aidlepets (`cardline serve --site aidlepets`): só o bichinho, com o endereço público dele (o login do Google
    volta para lá). Desde a virada, o aidlepets tem a casa e o banco dele (~/aidlepets)."""
    if site not in SITES:
        raise SystemExit(f"site desconhecido: {site} (use {' ou '.join(SITES)})")
    if site == "cardline":
        return settings
    return replace(settings, site=site, public_url=settings.aidlepets_url)
