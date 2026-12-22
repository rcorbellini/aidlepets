"""Os jogos de cartas de onde os bichinhos nasceram: Disney Lorcana, Magic: The Gathering e Pokémon TCG.

As cartas ficaram no Cardline. Aqui resta o que o bichinho lê da cópia do banco: o nome do jogo da abertura de onde ele
veio, a ordem das raridades (a carta mais rara pesa no gacha) e a extensão da imagem da carta (a cor dela). Os sets e as
cartas de Lorcana não têm prefixo ("1", "crd_…"); os outros têm ("mtg-fra", "pkm-sv01").
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Game:
    key: str
    name: str  # "Disney Lorcana"
    short: str  # "Lorcana"
    prefix: str  # dos códigos de set e ids de carta
    image_ext: str
    rarities: tuple[str, ...]  # da mais comum para a mais rara

    def rarity_rank(self, rarity: str | None) -> int:
        return self.rarities.index(rarity) if rarity in self.rarities else -1


LORCANA = Game(
    key="lorcana", name="Disney Lorcana", short="Lorcana", prefix="", image_ext=".avif",
    rarities=(
        "Common", "Uncommon", "Rare", "Super_rare", "Legendary", "Epic", "Enchanted", "Iconic", "Promo",
    ),
)

MAGIC = Game(
    key="magic", name="Magic: The Gathering", short="Magic", prefix="mtg-", image_ext=".jpg",
    rarities=(
        "token", "common", "uncommon", "rare", "mythic", "special", "bonus",
    ),
)

POKEMON = Game(
    key="pokemon", name="Pokémon TCG", short="Pokémon", prefix="pkm-", image_ext=".webp",
    rarities=(
        "Common", "Uncommon", "Rare", "Rare Holo", "Holo Rare", "Holo Rare V", "Holo Rare VMAX", "Holo Rare VSTAR",
        "Double rare", "Radiant Rare", "Amazing Rare", "ACE SPEC Rare", "Shiny rare", "Ultra Rare",
        "Full Art Trainer", "Shiny Ultra Rare", "Illustration rare", "Secret Rare", "Special illustration rare",
        "Black White Rare", "Hyper rare", "Mega Hyper Rare", "Promo",
    ),
)

GAMES: dict[str, Game] = {g.key: g for g in (LORCANA, MAGIC, POKEMON)}


def get(key: str | None) -> Game:
    return GAMES.get(key or "lorcana", LORCANA)


def of_code(code: str | None) -> Game:
    """O jogo de um código de set ou de um id de carta, pelo prefixo."""
    for g in (MAGIC, POKEMON):
        if (code or "").startswith(g.prefix):
            return g
    return LORCANA
