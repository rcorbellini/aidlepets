"""Ações de suporte compartilhadas pela arena, defesa e chefões."""

from __future__ import annotations

from dataclasses import dataclass, field


# Chave da ficha, chave de combate, nome e descrição que aparecem na árvore.
TALENTS = {
    "socorro": ("aid_heal", "Golpe de Socorro", "Troca um golpe pela cura do aliado com a menor porcentagem de vida. Gasta o golpe mesmo sozinho."),
    "bolha": ("aid_shield", "Bolha de Guarda", "Troca um poder por quatro segundos de proteção. Divide a absorção entre os aliados próximos."),
    "ombro": ("aid_cover", "Ombro Amigo", "Recebe na própria vida uma parcela da pancada de um aliado próximo. Esse dano pode derrubá-lo."),
    "partilha_garra": ("aid_share", "Partilha de Fôlego", "Cede parte da garra gerada ao aliado próximo que está mais perto de soltar o poder."),
    "limpar_ferida": ("aid_cleanse", "Limpar a Ferida", "Gasta um ataque para apagar o veneno, a queimadura ou o sangramento que ainda causaria mais dano a um aliado."),
    "abrir_guarda": ("aid_open", "Abrir a Guarda", "Cede parte do próprio golpe. Outro aliado tem três segundos para recuperar essa parcela acertando o mesmo alvo."),
    "passo_resgate": ("aid_step", "Passo de Resgate", "Interrompe um ataque para alcançar um aliado distante com menos de 30% de vida."),
    "reserva_vida": ("aid_reserve", "Reserva de Vida", "Separa parte da própria vida máxima ao entrar. Usa a reserva uma vez na luta para socorrer um aliado que cairia."),
}

PATHS = {
    10: {"dupla_confianca": ("aid_bond", "Dupla de Confiança", "O primeiro aliado curado recebe 30% mais cura sua. Os demais recebem 20% menos enquanto durar a aliança.")},
    20: {"cupula_emergencia": ("aid_dome", "Cúpula de Emergência", "Segura a bolha por até seis segundos, até a primeira pancada em alguém protegido. Enquanto espera, deixa de gerar garra.")},
    30: {"tomar_frente": ("aid_front", "Tomar a Frente", "Ao alcançar alguém com Passo de Resgate, provoca por dois segundos o inimigo que o atacava, se ele aceitar provocação.")},
    50: {"mare_socorro": ("aid_tide", "Maré de Socorro", "Destina 70% do golpe de cura ao mais ferido e 30% ao segundo. A segunda parte se perde quando só há um ferido.")},
    60: {"ultimo_de_pe": ("aid_last", "Último de Pé", "Se a reserva for insuficiente, gasta a própria vida para completar o salvamento, uma vez na luta."),
         "chamado_volta": ("aid_call", "Chamado de Volta", "Gasta um poder para cortar 30% do tempo restante de retorno de um aliado. Uma vez por queda, enquanto o modo permitir voltar.")},
}

MODS = tuple(v[0] for v in TALENTS.values()) + tuple(
    v[0] for options in PATHS.values() for v in options.values()
) + ("aid_range", "aid_force", "aid_mantle", "aid_relay", "aid_triage", "aid_spill")

# as pedras-chave (`petskills.STONES`) e as habilidades do galho (23/12/2026, o dono: "sem as habilidades de marco de 20 e 40 pontos e
# sem os poderes que pode ficar alternando igual as outras builds"). A ajuda valia pelo golpe dele, que é fraco (no 400, a cura dava
# menos de 1% da vida do amigo). Com a Triagem ela vale pela vida dele, o atributo que quem ajuda tem (o dono: "sim")
TRIAGE_HIT, TRIAGE_POWER = .05, .08  # a fração da vida dele que faz de golpe na cura, e de poder na bolha
TRIAGE_LOW = .5  # com um amigo abaixo disto da vida, todo golpe é cura
SPILL_TOP = .15  # a Cura que Transborda: a bolha vai até esta fração da vida do amigo
SKILLS = ("casca_emprestada", "abraco", "compasso")  # as habilidades do galho: o que elas fazem mora aqui, igual nos três campos
SKILL_LOW = .7  # na defesa e nos chefões (o Automático), a Casca e o Abraço saem com um amigo abaixo disto da vida


def protects(f):
    """Ele segura dano de alguém: o campo só pergunta ao apoio quando há um assim na luta."""
    return bool(f.get("aid_shield") or f.get("aid_cover") or f.get("aid_reserve") or f.get("aid_spill")
                or (f.get("skill") or {}).get("key") in ("casca_emprestada", "abraco"))

HEAL_EVERY = (0, 6, 5, 4, 4, 3)
SHIELD_EVERY = (0, 3, 3, 3, 2, 2)


def grade_text(key, rank):
    """O efeito do grau comprado, com a mesma régua usada pela luta."""
    return {
        "socorro": f"Cada {HEAL_EVERY[rank]}º golpe cura {50 + 7.5 * (rank - 1):g}% do dano-base.",
        "bolha": f"Cada {SHIELD_EVERY[rank]}º poder reparte {40 + 10 * rank}% de sua força em bolhas.",
        "ombro": f"Assume {10 + 3.75 * (rank - 1):g}% da pancada.",
        "partilha_garra": f"Cede {5 + 5 * rank}% da garra que gera.",
        "limpar_ferida": f"Pode intervir a cada {15.5 - 1.5 * rank:g} segundos.",
        "abrir_guarda": f"Reserva {25 + 6.25 * (rank - 1):g}% do golpe" + (" e entrega uma vez e meia essa parcela." if rank == 5 else "."),
        "passo_resgate": f"Alcança até {34 + 4 * rank} de distância a cada {20 - 2 * rank} segundos, antes dos nós de alcance.",
        "reserva_vida": f"Separa {5 + 3 * rank}% da própria vida máxima.",
    }[key]


def grade_gain(key, rank):
    """A diferença que a ficha mostra antes de gastar mais um ponto."""
    return {
        "socorro": "mais 7,5 pontos percentuais de cura" + (" e um golpe a menos entre curas" if HEAL_EVERY[rank] < HEAL_EVERY[rank - 1] else ""),
        "bolha": "mais 10 pontos percentuais de absorção" + (" e um poder a menos entre bolhas" if SHIELD_EVERY[rank] < SHIELD_EVERY[rank - 1] else ""),
        "ombro": "assume mais 3,75 pontos percentuais da pancada",
        "partilha_garra": "cede mais 5 pontos percentuais da própria garra",
        "limpar_ferida": "reduz a espera entre limpezas em 1,5 segundo",
        "abrir_guarda": "cede mais 6,25 pontos percentuais do golpe",
        "passo_resgate": "alcança mais 4 unidades e espera 2 segundos a menos",
        "reserva_vida": "separa mais 3 pontos percentuais da vida máxima",
    }[key]


@dataclass
class Member:
    basics: int = 0
    powers: int = 0
    reserve: float = 0
    next_cleanse: float = 0
    next_step: float = 0
    bonded: int | None = None
    called: bool = False
    # Proteção por alvo. A bolha maior prevalece.
    shield: tuple | None = None
    mantle: dict = field(default_factory=dict)
    mantle_next: dict = field(default_factory=dict)
    dome: tuple | None = None


def reach_of(f):
    """Até onde vai a ajuda dele, em volta dele."""
    return 24 + f.get("aid_range", 0) * .12


class Support:
    """Estado de uma luta. O motor informa os aliados e aplica os custos aos relógios locais."""

    def __init__(self, fighters):
        self.f = fighters
        self.active = any(any(f.get(k) for k in MODS) for f in fighters)
        self.state = [Member() for _ in fighters]
        self.dome_users = [i for i, f in enumerate(fighters) if f.get("aid_dome")]
        self.credit = [0.0] * len(fighters)
        self.healing = [0.0] * len(fighters)
        self.protection = [0.0] * len(fighters)
        self.events = []
        self.time = 0.0
        self.openings = {}
        self.life = [f.get("hp_max", 0) for f in fighters]  # a vida máxima de cada um (a Triagem mede a ajuda por ela)
        self.shells = {}  # a Casca Emprestada: o amigo -> [até quando, o quanto ainda segura, quem emprestou, {quem bateu: quanto}, a volta, o evento, a linha da reprise]
        self.broken = []  # as cascas que acabaram: o campo cobra a volta (`payback`)
        self.hugs = {}  # o Abraço: o amigo -> (até quando, quem abraçou, a parte, o que segura dela)
        self.tempo = {}  # o Compasso: quem marca -> (até quando, o ritmo)

    def event(self, t, i, j, kind, amount, duration=0):
        entry = [round(t, 2), i, j, kind, round(amount, 2), duration]
        self.events.append(entry)
        return entry

    @staticmethod
    def end_effect(entry, t):
        entry[5] = round(min(entry[5], max(0.0, t - entry[0])), 2)

    def clear_protection(self, s):
        if s.shield:
            self.end_effect(s.shield[3], self.time)
            s.shield = None
        for _, _, entry in s.mantle.values():
            self.end_effect(entry, self.time)
        s.mantle.clear()

    def reach(self, i):
        return reach_of(self.f[i])

    def rescue_reach(self, i):
        return 34 + 4 * self.f[i].get("aid_step", 0) + self.f[i].get("aid_range", 0) * .12

    def strength(self, i):
        return 1 + self.f[i].get("aid_force", 0) * .003

    def reserve(self, i, maxhp):
        rank = self.f[i].get("aid_reserve", 0)
        pool = maxhp * (.05 + .03 * rank) if rank else 0
        self.state[i].reserve = pool
        self.life[i] = maxhp - pool
        return maxhp - pool

    def reset_life(self, i):
        s = self.state[i]
        s.called = False
        s.dome = None
        self.clear_protection(s)
        self.drop_skills(i)
        for j in self.dome_users:
            ally = self.state[j]
            if ally.dome and i in ally.dome[1]:
                until, targets, power, element = ally.dome
                ally.dome = (until, tuple(j for j in targets if j != i), power, element)

    def reset_alliances(self):
        self.openings.clear()
        for i in range(len(self.state)):
            self.drop_skills(i)
        for s in self.state:
            s.bonded = s.dome = None
            self.clear_protection(s)

    def drop_skills(self, i):
        """Quem caiu (ou trocou de time) perde o que tinha emprestado e o que recebia."""
        self.tempo.pop(i, None)
        for held, src in ((self.shells, 2), (self.hugs, 1)):
            for j in [j for j, v in held.items() if j == i or v[src] == i]:
                if held is self.shells:
                    self.end_effect(held[j][5], self.time)
                    held[j][6][5] = round(min(held[j][6][5], self.time), 1)
                del held[j]

    def ready(self, key, allies, hp, maxhp):
        """A ocasião no Automático (a defesa e os chefões): a Casca e o Abraço esperam um amigo ferido; o Compasso, um amigo perto."""
        if key == "compasso":
            return bool(allies)
        return any(0 < hp[j] < SKILL_LOW * maxhp[j] for j in allies)

    def use(self, i, sk, t, allies, hp, maxhp):
        """A habilidade sai. Devolve a linha da reprise, [hora, quem, a habilidade, 1, o amigo que a recebeu, até quando]; no Compasso,
        que é um modo e não vai num amigo só, None."""
        self.time = max(self.time, t)
        if sk["key"] == "compasso":
            self.tempo[i] = (t + sk["dur"], sk["rate"])
            return None
        j = min(allies, key=lambda j: hp[j] / maxhp[j])
        row = [round(t, 1), i, sk["key"], 1, j, round(t + sk["dur"], 1)]
        if sk["key"] == "casca_emprestada":
            if j in self.shells:
                self.broken.append((j, self.shells.pop(j)))
            pool = sk["cap"] * self.life[i]
            self.shells[j] = [t + sk["dur"], pool, i, {}, sk["back"], self.event(t, i, j, "shell", pool, sk["dur"]), row]
        else:
            self.hugs[j] = (t + sk["dur"], i, sk["k"], sk["guard"])
            self.event(t, i, j, "hug", 0, sk["dur"])
        return row

    def haste(self, i, t, allies):
        """O ritmo que o Compasso dá a `i`: o maior entre os amigos ao alcance."""
        return max((rate for j, (until, rate) in self.tempo.items() if j != i and t < until and j in allies), default=1.0)

    def payback(self, t):
        """A volta das cascas que acabaram ou encheram: [quem emprestou, quem bateu, o quanto volta]."""
        for j in [j for j, s in self.shells.items() if t >= s[0] or s[1] <= 0]:
            self.broken.append((j, self.shells.pop(j)))
        out = [(s[2], enemy, held * s[4]) for _, s in self.broken for enemy, held in s[3].items()]
        for _, s in self.broken:
            self.end_effect(s[5], t)
            s[6][5] = round(min(s[6][5], t), 1)  # a casca que encheu antes: o desenho acaba com ela
        self.broken.clear()
        return out

    def step(self, i, t, allies, hp, maxhp):
        rank = self.f[i].get("aid_step")
        if rank and t >= self.state[i].next_step:
            options = [j for j in allies if j != i and 0 < hp[j] < .30 * maxhp[j]]
            if options:
                self.state[i].next_step = t + 20 - 2 * rank
                j = min(options, key=lambda j: hp[j] / maxhp[j])
                self.event(t, i, j, "step", 0)
                return j
        return None

    def basic(self, i, t, allies, hp, maxhp, damage, cleanse, relay):
        f, s = self.f[i], self.state[i]
        s.basics += 1
        allies = [j for j in allies if j != i and hp[j] > 0]
        rank = int(f.get("aid_heal", 0))
        urgent = f.get("aid_triage") and any(hp[j] < TRIAGE_LOW * maxhp[j] for j in allies)
        if rank and (urgent or s.basics % HEAL_EVERY[rank] == 0):
            if f.get("aid_triage"):
                damage = max(damage, TRIAGE_HIT * self.life[i])
            injured = sorted((j for j in allies if hp[j] < maxhp[j] and self.f[j].get("mend", 1.0)), key=lambda j: hp[j] / maxhp[j])  # quem nada cura (a Coleira da Fome) não toma a vez
            if not injured and f.get("aid_spill"):  # ninguém ferido: a cura inteira transborda em quem tem a menor bolha
                injured = sorted(allies, key=lambda j: self.bubble(j, t))[:1]
            splits = (.7, .3) if f.get("aid_tide") else (1,)
            for j, fraction in zip(injured, splits):
                amount = damage * (.5 + .075 * (rank - 1)) * fraction * self.strength(i) * self.f[j].get("mend", 1.0)  # e quem se cura menos pelo que veste
                if f.get("aid_bond"):
                    if s.bonded is None:
                        s.bonded = j
                    amount *= 1.3 if j == s.bonded else .8
                restored = min(maxhp[j] - hp[j], amount)
                hp[j] += restored
                self.credit[i] += restored
                self.healing[i] += restored
                if restored or not f.get("aid_spill"):
                    self.event(t, i, j, "heal", restored)
                if f.get("aid_spill") and amount > restored:
                    self.spill(i, j, t, amount - restored, maxhp[j])
            return True
        rank = f.get("aid_cleanse")
        if rank and allies and t >= s.next_cleanse:
            threat, j = max((cleanse(j, False), j) for j in allies)
            if threat > 0:
                cleanse(j, True)
                s.next_cleanse = t + (7 if rank == 5 and not f.get("aid_relay") else 15.5 - 1.5 * rank)
                if f.get("aid_relay"):
                    relay(i, j)
                self.event(t, i, j, "cleanse", threat)
                return True
        return False

    def bubble(self, j, t):
        shield = self.state[j].shield
        return shield[2] if shield and t < shield[1] else 0.0

    def spill(self, i, j, t, extra, maxhp):
        """A Cura que Transborda: o que passou da vida cheia engrossa a bolha do amigo, até `SPILL_TOP` da vida dele."""
        now = self.bubble(j, t)
        pool = min(SPILL_TOP * maxhp, now + extra)
        if pool <= now:
            return
        s = self.state[j]
        if s.shield:
            self.end_effect(s.shield[3], t)
        s.shield = (i, t + 4, pool, self.event(t, i, j, "shield", pool, 4))

    def hit(self, i, enemy, t, damage, allies):
        payout = 0
        mark = self.openings.get(enemy)
        if mark and mark[1] <= t:
            del self.openings[enemy]
        elif mark and mark[0] != i and mark[0] in allies:
            src, _, payout = self.openings.pop(enemy)
            self.credit[src] += payout
            self.event(t, src, i, "opening", payout)
        rank = self.f[i].get("aid_open")
        if rank:
            ceded = damage * (.25 + .0625 * (rank - 1))
            damage -= ceded
            self.openings[enemy] = (i, t + 3, ceded * (1.5 if rank == 5 else 1) * self.strength(i))
        return damage + payout

    def share(self, i, gain, allies, charge, capacity):
        rank = self.f[i].get("aid_share")
        if not rank or gain <= 0:
            return gain
        gift = gain * (.05 + .05 * rank)
        eligible = [j for j in allies if j != i and charge[j] < capacity[j]]
        if eligible:
            j = min(eligible, key=lambda j: capacity[j] - charge[j])
            charge[j] = min(capacity[j], charge[j] + gift * self.strength(i))
        return gain - gift

    def aid_due(self, i):
        rank = int(self.f[i].get("aid_shield", 0))
        return bool(rank and (self.state[i].powers + 1) % SHIELD_EVERY[rank] == 0)

    def holding(self, i, t):
        dome = self.state[i].dome
        return bool(dome and t < dome[0])

    def tick(self, t):
        """A cúpula que esperou os seis segundos solta a proteção mesmo sem pancada."""
        self.time = t
        for i in self.dome_users:
            s = self.state[i]
            if s.dome and t >= s.dome[0]:
                _, targets, power, element = s.dome
                s.dome = None
                self.protect(i, t, targets, power, element)

    def protect(self, i, t, allies, power, element):
        if not allies:
            return
        f = self.f[i]
        amount = power * (.4 + .1 * f["aid_shield"]) * self.strength(i) / len(allies)
        for j in allies:
            s = self.state[j]
            if f.get("aid_mantle"):
                if t >= s.mantle_next.get(element, 0):
                    entry = self.event(t, i, j, "mantle", 0, 2)
                    s.mantle[element] = (i, t + 2, entry)
                    s.mantle_next[element] = t + 12
            elif not s.shield or s.shield[1] <= t or s.shield[2] <= amount:
                if s.shield:
                    self.end_effect(s.shield[3], t)
                entry = self.event(t, i, j, "shield", amount, 4)
                s.shield = (i, t + 4, amount, entry)

    def cast(self, i, t, allies, power, element, down, advance):
        f, s = self.f[i], self.state[i]
        due = self.aid_due(i)
        s.powers += 1
        if f.get("aid_triage"):
            power = max(power, TRIAGE_POWER * self.life[i])
        if f.get("aid_call"):
            for j in down:
                if j != i and not self.state[j].called:
                    advance(j, .30)
                    self.state[j].called = True
                    self.event(t, i, j, "call", 30)
                    return True
        if due:
            targets = tuple(j for j in allies if j != i)
            if f.get("aid_dome") and targets:
                s.dome = (t + 6, targets, power, element)
            else:
                self.protect(i, t, targets, power, element)
        return due

    def incoming(self, j, t, damage, element, allies, hp, members=None, attacker=None):
        """`attacker`: quem bateu, na chave do campo (a volta da Casca Emprestada); None, ninguém leva de volta."""
        if damage <= 0:
            return damage
        shell = self.shells.get(j)
        if shell and t < shell[0] and shell[1] > 0:
            held = min(damage, shell[1])
            shell[1] -= held
            damage -= held
            self.credit[shell[2]] += held
            self.protection[shell[2]] += held
            if attacker is not None:
                shell[3][attacker] = shell[3].get(attacker, 0.0) + held
            if damage <= 0:
                return 0.0
        hug = self.hugs.get(j)
        if hug and t < hug[0] and hp[hug[1]] > 0:
            _, i, part, guard = hug
            paid = min(hp[i], damage * part * (1 - guard))
            taken = paid / (1 - guard)
            hp[i] -= paid
            damage -= taken
            self.credit[i] += taken
            self.protection[i] += taken
            self.event(t, i, j, "cover", paid)
        friends = [i for i in allies if i != j and hp[i] > 0]
        members = friends if members is None else members
        for i in members:
            dome = self.state[i].dome
            if dome and j in dome[1] and hp[i] > 0 and t < dome[0]:
                self.state[i].dome = None
                self.protect(i, t, [a for a in dome[1] if hp[a] > 0], dome[2], dome[3])
        s = self.state[j]
        elements = element if isinstance(element, (tuple, list)) else (element,)
        portion = damage / max(1, len(elements))
        for part in elements:
            mantle = s.mantle.get(part)
            if mantle and mantle[0] in members and t < mantle[1]:
                self.credit[mantle[0]] += portion
                self.protection[mantle[0]] += portion
                damage = max(0.0, damage - portion)
        if s.shield:
            src, until, left, entry = s.shield
            if t < until and src in members:
                absorbed = min(damage, left)
                damage -= absorbed
                self.credit[src] += absorbed
                self.protection[src] += absorbed
                if left > absorbed:
                    s.shield = (src, until, left - absorbed, entry)
                else:
                    self.end_effect(entry, t)
                    s.shield = None
        guards = [i for i in friends if self.f[i].get("aid_cover")]
        if guards and damage:
            i = max(guards, key=lambda i: self.f[i]["aid_cover"])
            rank = self.f[i]["aid_cover"]
            taken = min(hp[i], damage * (.10 + .0375 * (rank - 1)))
            hp[i] -= taken
            damage -= taken
            self.credit[i] += taken
            self.protection[i] += taken
            self.event(t, i, j, "cover", taken)
        if damage >= hp[j] > 0:
            rescuers = [i for i in friends if hp[i] > 0 and self.state[i].reserve > 0]
            if rescuers:
                i = max(rescuers, key=lambda i: self.state[i].reserve)
                need = damage - hp[j] + 1
                pool = self.state[i].reserve
                self.state[i].reserve = 0
                saved = min(need, pool)
                short = need - saved
                if short and self.f[i].get("aid_last") and hp[i] >= short:
                    hp[i] -= short
                    saved += short
                damage = max(0, damage - saved)
                self.credit[i] += saved
                self.protection[i] += saved
                self.event(t, i, j, "reserve", saved)
        return damage
