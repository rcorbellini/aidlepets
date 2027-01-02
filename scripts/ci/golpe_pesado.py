"""Fotografia do tanque de Golpe Pesado. A régua instala o equipamento e o clima só neste processo."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import bichinho_golpe_pesado as heavy
from cardline import petfighter
from ci_norm import norm


def picture():
    heavy.setup()
    args = SimpleNamespace(vestidos=True, kit_chefes=True, arma="meio", lutas=1)
    out = {}
    for variant in ("lenço", "completo"):
        kit = heavy.make("tanque", "rocha", 11, variant, args)
        for profile in sorted(petfighter.profiles()):
            fighter = petfighter.fighter(*kit, heavy.arena.NOW, "praca", profile)
            out[f"{variant} · ficha · {profile}"] = {
                k: v for k, v in fighter.items() if type(v) in (float, int)}
        sheet = heavy.petarena.fighter(*kit, heavy.arena.NOW)
        for seconds in (1, 5):
            wind = petfighter.Windup(sheet, 10)
            for tick in range(seconds):
                wind.hold(1, sheet["hp_max"] * 0.3)
                wind.mark(tick, 1, None)
            counter = wind.counterblow(seconds, 1)
            guard, back = wind.incoming(seconds), wind.returned(seconds)
            hit, crit = wind.attack(seconds, 1)
            out[f"{variant} · espera · {seconds} s"] = {
                "dano recebido": guard, "retorno": back, "revide": counter, "impacto": hit,
                "crítico": crit, "revide após atacar": wind.counterblow(seconds, 1),
                "alvo após atacar": wind.priority([1])}
        for foe in heavy.gear.FOES:
            for i, element in enumerate(heavy.pet.WHEEL):
                seed = i * (len(heavy.pet.WHEEL) + 1)  # mesmo elemento dos dois lados
                win, rate, hit = heavy.duel((variant, foe, seed, args))
                out[f"{variant} · arena · {foe} · {element}"] = {
                    "venceu": win, "golpes/s": rate, "maior golpe": hit}
        for place in heavy.PLACES:
            out[f"{variant} · defesa · {place}"] = heavy.field((variant, place, "rocha", False, args))

    # O kit de chefões veste o Lenço e o Sinete. Uma semente por fase mantém o teste curto.
    for place in heavy.petlair.bosses():
        bar, down, tier = heavy.solo((place, "rocha", "pesado", args))
        out[f"lenço · chefão · {place}"] = {"barra": bar, "segundos caído": down, "grau do Covil": tier}
    return norm(out)


if __name__ == "__main__":
    print(json.dumps(picture()))
