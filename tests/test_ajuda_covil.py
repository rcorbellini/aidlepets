"""O pó de quem ajuda no covil (23/12/2026, rancho #82): o teto da ajuda é a fração do grau novo, para ajudar
grau baixo não render o mesmo pó que subir o próprio — era (.1, .4), até metade do prêmio grande, o dobro de
quem chama grau novo (`NEW_PART`), e sem gastar comida."""

from cardline import petlair


def test_help_po_never_beats_calling_a_new_tier():
    assert sum(petlair.HELP_PO) == petlair.NEW_PART
    for tier in (1, 10, 142, 449):
        # com a parte inteira, quem ajuda leva o mesmo pó de quem chamou o grau novo nesse grau
        assert petlair.help_po(tier, 1.0) == petlair.prize(tier, petlair.NEW_PART)["po"]
        # e estar lá sem bater continua valendo alguma coisa, mas menos que bater
        assert 0 < petlair.help_po(tier, 0.0) < petlair.help_po(tier, 1.0)
