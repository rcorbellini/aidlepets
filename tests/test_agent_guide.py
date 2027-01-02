"""O que um agente recém-chegado lê antes de jogar (01/01/2027): o guia manda pela API, com uma visita a cada 30 minutos, e cada
objetivo diz se dá agora, depois ou se ainda não é para ele. Os números do texto saem do jogo, e estes testes barram o guia velho."""

import json
import re
from datetime import datetime
from pathlib import Path

import pytest

from cardline import auth, db, pet, petdefense, petgoals, petlair, petopenapi, petranch, petshowcase

pytestmark = pytest.mark.contas

ROOT = Path(__file__).resolve().parent.parent
T0 = 1_800_014_400.0  # 15/01/2027, 9 h em Brasília: entre dois chefões de evento
HOUR = 3600.0
TODAY, WEEK = ["treino", "cuidado", "girar", "chefao", "ferreiro", "forja", "expedicao"], ["reuniao", "covil"]


@pytest.fixture
def newborn(tmp_path):
    """Um filhote que acabou de nascer: 30 moedas, nenhum item e nenhuma defesa feita."""
    con = db.connect(tmp_path / "guia.db")
    user = auth.upsert_user(con, "ana@teste.dev", "Ana")
    return con, user, pet.hatch(con, user.id, None, "Pipoca", now=T0)


def guide() -> str:
    return petshowcase.guide("https://aidlepets.com")


def change(con, pet_id, **values) -> None:
    state = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pet_id,)).fetchone()[0]) | values
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state), pet_id))


def goals(con, user, monkeypatch, now=T0) -> dict:
    monkeypatch.setattr(petgoals, "picks", lambda user_id, now, travel=True: (TODAY, WEEK))
    found = pet.view(con, user.id, user, now=now)["pet"]["goals"]
    return {g["key"]: g for g in (*found["day"], *found["week"])}


def boss_window() -> dict:
    """O primeiro chefão de evento que começa depois de T0."""
    slot = int(T0 // petdefense.BOSS_EVERY)
    start = min(s for n in (0, 1) if (s := (slot + n) * petdefense.BOSS_EVERY + petdefense.BOSS_DELAY) > T0)
    return petdefense.boss_at(start + 1)


# --- o guia -------------------------------------------------------------------------------------------------------------

def test_the_guide_asks_for_a_visit_every_half_hour_by_the_api():
    text = guide()
    assert petshowcase.VISIT_MIN == 30
    assert text.index("Jogue só pela API HTTP") < text.index("uma visita a cada 30 minutos") < text.index("## A pessoa pediu")
    for part in ("## Checklist da primeira sessão", "## A visita de 30 em 30 minutos", "**O lugar:** ele fica defendendo", "### Os objetivos: agora, depois ou ainda não",
                 "Sair do visitante", "A comida de elemento", "Programe **uma visita a cada 30 minutos**"):
        assert part in text, part


def test_an_agent_that_gets_stuck_knows_what_to_ask_the_person():
    """A rede, a conta e o token: quem para num deles pede uma coisa só, em vez de clicar na página ou de dizer que jogou."""
    text = guide()
    stuck = text[text.index("## Travou antes de jogar?"):text.index("## Antes da primeira jogada")]
    for part in ("Você não faz chamadas HTTP", "A rede do seu ambiente não deixa", "Você não pode criar conta por ela", "Você não pode receber ou guardar o token",
                 "Play as a guest", "Copy message for AI", "não diga que jogou"):
        assert part in stuck, part
    assert text.count("**Travou antes de jogar?**") == 2  # o passo que cria a conta e o 403 levam até lá


def test_nothing_an_agent_reads_still_says_twice_a_day_or_sends_it_to_the_page():
    """A entrada, o recado copiado, o guia e o manual falam da mesma rotina, e só pela API."""
    old = re.compile(r"duas sess(ões|oes)|duas vezes por dia|dois cuidados|twice a day|twice daily|two daily|two (short )?sessions|agente no navegador|agent using a browser|"
                     r"agente só com navegador|agent with only a browser|ld-browser|browserAgent|browser button|botão do navegador", re.I)
    web = ROOT / "cardline" / "web"
    sources = {"guia": guide(), "manual": (ROOT / "docs" / "manual-bichinho.md").read_text(), "design": (ROOT / "docs" / "design.md").read_text(),
               **{name: (web / name).read_text() for name in ("index.html", "messages.js", "landing.js", "app.js")}}
    assert {name: found.group(0) for name, text in sources.items() if (found := old.search(text))} == {}
    messages = sources["messages.js"]
    for key in ("agent.prompt", "claim.schedule", "landing.desc2"):
        line = next(x for x in messages.splitlines() if x.strip().startswith(f'"{key}"'))
        assert len(re.findall(r"30[ -]min", line)) >= 2, key  # nas duas línguas


def test_the_guide_stops_training_where_tiredness_starts_to_weigh(newborn):
    """O número do guia é o do jogo: de 70 para cima ele não sente sono; abaixo, a teima sobe (com 40, sem ensino, 77% das vezes)."""
    con, user, _ = newborn
    state = json.loads(con.execute("SELECT state FROM pets WHERE user_id = ?", (user.id,)).fetchone()[0])
    line = petshowcase.TRAIN_FROM
    assert pet.senses(state | {"energy": float(line)}, T0)["sono"] == 0 < pet.senses(state | {"energy": line - 1.0}, T0)["sono"]
    assert f"Treine enquanto a energia estiver em {line} ou mais" in guide()


def test_nothing_sends_the_agent_to_put_him_to_sleep(newborn):
    """O dono (01/01/2027): "não precisa orientar o agente a por ele pra dormir, pode tirar essa parte". A ação continua no contrato, sem
    conselho. E seguindo o guia, de meia em meia hora, ele nunca chega perto de zerar a energia, que é quando dorme sozinho."""
    assert "descansar" not in guide() and "farmar" not in guide() and "descansar" not in petopenapi.INTRO and "descansar" in petopenapi.ACTIONS
    con, user, pid = newborn
    change(con, pid, xp=pet.xp_for(120), level=120)
    lowest, trains = 100.0, 0
    for visit in range(2 * 48):  # dois dias
        now = T0 + visit * petshowcase.VISIT_MIN * 60
        pet.sweep(con, now)
        change(con, pid, food=90.0, joy=90.0)  # o cuidado da visita, sem a sorte dele
        energy = pet.view(con, user.id, user, now=now)["pet"]["needs"]["energy"]
        assert not pet.view(con, user.id, user, now=now)["pet"]["asleep"]
        while energy >= petshowcase.TRAIN_FROM:
            pet.act(con, user.id, "treinar", "forca", now=now)
            trains, energy = trains + 1, pet.view(con, user.id, user, now=now)["pet"]["needs"]["energy"]
        lowest = min(lowest, energy)
    assert lowest >= petshowcase.TRAIN_FROM - 20 and trains >= 14  # um treino gasta 18


def test_the_routes_and_the_actions_of_the_guide_exist():
    text = guide()
    contract = json.loads((ROOT / "docs" / "openapi-bichinho.json").read_text())["paths"]
    routes = {(m.lower(), p) for m, p in re.findall(r"(GET|POST) (?:https://aidlepets\.com)?(/api/[\w/-]+)", text) if not p.startswith("/api/auth/")}
    assert ("post", "/api/pet/trios/ordem") in routes and len(routes) > 10
    assert {r for r in routes if r[0] not in contract.get(r[1], {})} == set()
    actions = set(re.findall(r'"action":"(\w+)"', text)) | {"acordar", "comer", "escalar", "rota_hora", "presente_indicacao"}
    assert actions <= set(petopenapi.ACTIONS)


def test_the_event_table_follows_the_hours_of_each_event():
    from cardline import pethora, petnoite, petreunion, petrupture, pettrios
    reunion, rupture, trios, arena, chiefs = petshowcase._events().splitlines()[2:]
    for mod, row in ((petreunion, reunion), (pettrios, trios), (petnoite, arena), (pethora, chiefs)):
        assert f"{petshowcase.DAYS[mod.DAY]}, {mod.HOUR}h às" in row, row
    assert "20h às 20h45" in trios and "de terça às 11h a quinta às 19h30" in trios
    opens = datetime.fromtimestamp(petrupture._weekly(T0), petrupture.TZ)  # a da Ruptura não é constante: sai da conta dela
    assert f"{petshowcase.DAYS[opens.weekday()]}, {opens.hour}h, por {petrupture.STAY // 60} min" in rupture


# --- os objetivos: agora, depois ou ainda não ----------------------------------------------------------------------------

def test_each_goal_says_if_a_newborn_can_do_it_now(newborn, monkeypatch):
    con, user, pid = newborn
    found = goals(con, user, monkeypatch)
    assert {k: g["when"] for k, g in found.items()} == {
        "treino": "agora", "cuidado": "agora", "girar": "agora", "expedicao": "agora" if petranch.residents(con, user.id) else "depois",
        "chefao": "depois", "ferreiro": "depois", "covil": "nivel", "forja": "depois", "reuniao": "depois"}
    assert all(g["how"] for g in found.values()) and {g["when"] for g in found.values()} <= set(petgoals.WHEN)
    assert re.search(r"Faltam \d+ moedas", found["ferreiro"]["how"])
    assert str(petlair.FIRST) in found["covil"]["how"]
    boss = boss_window()
    assert petdefense.IN[boss["place"]] in found["chefao"]["how"] and f"{datetime.fromtimestamp(boss['start']):%H:%M}" in found["chefao"]["how"]
    change(con, pid, coins=5000)
    assert goals(con, user, monkeypatch)["ferreiro"]["when"] == "agora"


def test_the_boss_goal_opens_with_the_boss_even_for_a_newborn(newborn, monkeypatch):
    """O relato dizia que o objetivo do chefão parecia quebrado: ele só abre com o chefão no mapa, e vale com qualquer dano."""
    con, user, _ = newborn
    boss = boss_window()
    goal = goals(con, user, monkeypatch, now=boss["start"] + 60)["chefao"]
    assert goal["when"] == "agora" and f"`ir` `{boss['place']}`" in goal["how"] and "qualquer dano" in goal["how"]


def test_asleep_or_tired_sends_the_goal_to_the_next_visit(newborn, monkeypatch):
    con, user, pid = newborn
    change(con, pid, energy=pet.TRAIN_ENERGY - 5.0)
    assert goals(con, user, monkeypatch)["treino"]["when"] == "depois"
    pet.act(con, user.id, "descansar", None, now=T0 + 1)
    found = goals(con, user, monkeypatch, now=T0 + 2)
    assert found["treino"]["when"] == found["cuidado"]["when"] == "depois" and "dormindo" in found["treino"]["how"]


# --- a comida de elemento --------------------------------------------------------------------------------------------------

def test_the_food_that_sets_his_nature_says_so_before_the_bite(newborn):
    """Sem elemento, a primeira afinidade que chega a 6 vira a natureza dele para sempre: o aviso vem na leitura e na mordida anterior."""
    con, user, pid = newborn
    food = next(k for k, i in pet.ITEMS.items() if i.get("element") in pet.WHEEL and not i.get("aff"))
    label = pet.ELEMENTS[pet.ITEMS[food]["element"]]["label"]
    change(con, pid, food=20.0, items={food: 9})

    def awakens() -> dict:
        return {i["key"]: i["awakens"] for i in pet.view(con, user.id, user, now=T0)["pet"]["items"]}
    assert awakens()[food] is None and awakens()["racao"] is None
    bites = 0
    while awakens()[food] is None:
        change(con, pid, food=20.0)
        text = pet.act(con, user.id, "comer", food, now=T0 + bites)["text"]
        bites += 1
        assert "vira a natureza dele para sempre" in text
    assert awakens()[food] == label
    assert con.execute("SELECT element FROM pets WHERE id = ?", (pid,)).fetchone()[0] == "neutro"
    change(con, pid, food=20.0)
    pet.act(con, user.id, "comer", food, now=T0 + bites)
    assert con.execute("SELECT element FROM pets WHERE id = ?", (pid,)).fetchone()[0] == pet.ITEMS[food]["element"]
    assert set(awakens().values()) == {None}  # a natureza já está escolhida: nada mais avisa
