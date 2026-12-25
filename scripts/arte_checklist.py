"""Publica a lista de revisão a partir do catálogo, sem ler contas ou o banco."""

import json
from pathlib import Path

from cardline import pet, petart, petdefense as defense, petdex

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "cardline/web"
REPORT = ROOT / "docs/checklist-arte.md"

# A aprovação é visual. Cinco arquivos ou vinte chaves não provam que há movimento.
SCENES = {
    "dunas": (
        "Dentro",
        "[Oásis das Dunas](cenas-modulares.md#dunas). Obelisco, coluna e palmeira com máscara. Queda, folhas e escaravelho. Beber, explorar, cochilar e escalar.",
    ),
    "geleira": (
        "Dentro",
        "[Arco da Geleira](cenas-modulares.md#geleira). Rocha e cristais com máscara. Placas, cascatas, neve e pinguim. Beber, explorar, subir e se esconder.",
    ),
    "pantano": (
        "Dentro",
        "[Brejo do Pântano](cenas-modulares.md#pântano). Tronco e juncos com máscara. Sapo, vagalumes, névoa e barco. Beber, explorar, subir e se esconder.",
    ),
    "pedreira": (
        "Dentro",
        "[Grua da Pedreira](cenas-modulares.md#pedreira). Bloco e carga com máscara. Pó, grua, picareta e lagartixa. Explorar, escalar e vasculhar.",
    ),
    "gruta": (
        "Dentro",
        "[Cascata da Gruta](cenas-modulares.md#gruta). Ametista e água-marinha com máscara. Quedas, reflexos e morcego. Beber, explorar, cheirar e se aquecer.",
    ),
    "pico": (
        "Dentro",
        "[Lago do Pico](cenas-modulares.md#pico). Ponte, pinheiro e granito. Neve, fumaça, riacho e pássaro. Aquecer, beber, explorar, escalar e se esconder.",
    ),
    "praca": (
        "Dentro",
        "[Fonte, laranjas e borboletas](cenarios-producao.md). Copa, fonte e muros com máscara.",
    ),
    "vulcao": (
        "Dentro",
        "[Mina, basalto, obsidiana e moita](cenas-modulares.md#vulcão). Lava, fogo, folhagem e mariposa. Aquecer, explorar, escalar e cheirar.",
    ),
    "bosque": (
        "Dentro",
        "[Poço do Bosque](cenas-modulares.md#bosque). Bosque na névoa: carvalho, queda, lampiões, libélula e vagalumes. Bebida pela margem seca e coleta no arbusto.",
    ),
    "praia": (
        "Dentro",
        "[Enseada do Kraken](cenas-modulares.md#praia). Barco e palmeira encobrem o ator. Maré, folhas e gaivota. Banho nas duas margens e exploração do barco, concha e estrela.",
    ),
    "rancho": (
        "Dentro",
        "[Quintal do Rancho](cenas-modulares.md#rancho). Poço, casinha, feno e banco com máscara. Folhagem, laguinho, fumaça e borboletas. Beber, explorar, cheirar a horta e cochilar.",
    ),
    "campo": (
        "Dentro",
        "[Aparelhos do Campo](cenas-modulares.md#campo-de-treino). Poste, lenha, alvos e barreiras com máscara. Copa, bandeirolas e quedinha d'água. Treinar nos seis aparelhos, beber e colher.",
    ),
    "feira": (
        "Dentro",
        "[Bancas da Feira](cenas-modulares.md#feira). As quatro bancas encobrem quem passa atrás, com dez visuais e a obra. Panos, forja, fumaça e pombos. Comprar, cheirar as flores e vasculhar os caixotes.",
    ),
    "cidadela": (
        "Dentro",
        "[Terraço da Cidadela](cenas-modulares.md#cidadela-do-céu). Os dois vasos floridos com máscara. Glicínias, quedas, pétalas e pombas. Explorar e cheirar.",
    ),
    "abismo": (
        "Fora",
        "[Costelas do Abismo](cenas-modulares.md#abismo). Brilho, chama fria e névoa. Explorar, cheirar e escalar. Só o lampião tem frente e fundo: falta uma segunda passagem no campo.",
    ),
    "arena": (
        "Dentro",
        "[Roda da Arena](cenas-modulares.md#arena). Corda em 13 trechos, com frente e fundo. Toldos, tendas e bandeiras. Treinar nos bonecos e explorar as armas.",
    ),
    "forte": (
        "Dentro",
        "[Pátio do Forte](cenas-modulares.md#forte). Árvores, armas e alvos com máscara. Copas, estandartes e lampiões. Treinar, explorar e descansar no banco.",
    ),
}
GESTURES = {
    "gosma": "comprimir e saltar",
    "morcego": "alternar asas e planeio",
    "besouro": "mostrar o peso da defesa",
    "fantasma": "distinguir esquiva de dano",
    "cogumelo": "separar o corpo das crias",
    "cogumelinho": "mostrar a divisão e a primeira passada",
    "lesma": "alongar e recuperar",
    "curandeira": "separar emissão e cura",
    "tatu": "separar proteção e carapaça",
}


def rows():
    for place, info in pet.PLACES.items():
        status, note = SCENES.get(
            place,
            ("Fora", "Separar dois volumes com máscara e provar ritmos e contatos."),
        )
        yield "Cenários", place, info["label"], status, note
    for body, label in petart.BODIES.items():
        for element in petdex.ELEMENTS:
            model = petart.MODULAR_SPECIES.get((body, element)) or petart.NURSERY.get(
                (body, element)
            )
            if (body, element) == ("bolota", "raio"):
                model = "taku"
            name = label + " de " + pet.ELEMENTS[element]["label"]
            note = "Arte procedural. Definir silhueta e separar as quatro idades."
            if model:
                name += f" ({model})"
                folder = WEB / "pets" / model
                files = sorted(folder.rglob("manifest.json"))
                clips = [json.loads(f.read_text())["animations"] for f in files]
                actions = min(len(c) for c in clips)
                frames = min(sum(len(a["frames"]) for a in c.values()) for c in clips)
                note = f"{len(files)} manifestos, mínimo de {actions} ações e {frames} quadros. "
                if model in petart.NURSERY.values():
                    note += "Só filhote. Produzir jovem, adulto e veterano."
                elif model in {"mino", "breu", "brotinho"}:
                    note += "Seis aparências. Desenhar idades próprias em vez de repetir a escala."
                elif model == "jougofix":
                    note += "Rever contornos e gema, separar anatomia e alongar clipes."
                elif actions < 20:
                    note += "Completar ações e conferir idades e afinidades."
                else:
                    note += "Completar poses e conferir as 24 aparências."
            yield "Pets", f"{body}.{element}", name, "Fora", note
    yield (
        "Pets",
        "rabo_de_cuia",
        "Rabo de Cuia",
        "Conferir",
        "Forma especial fora das 63. Conferir anatomia, afinidades e ações nativas.",
    )
    for place in defense.SURVIVAL:
        local = pet.PLACES[place]["label"]
        kinds = [
            k
            for k, m in defense.MONSTERS.items()
            if m.get("region") == (place if place in defense.REGIONS else None)
        ]
        if "cogumelo" in kinds:
            kinds.append("cogumelinho")
        for kind in kinds:
            key = defense.species(place, kind)
            name = "Cogumelinho" if key == "cogumelinho" else defense.species_label(key)
            note = GESTURES.get(
                kind,
                "mostrar " + defense.MONSTERS.get(kind, {}).get("text", "a locomoção"),
            )
            if key in ("gosma", "morcego", "besouro"):
                note = "Preservar o estudo da Praça e " + note
            if key == "praia.besouro":
                note = "[Piloto](monstrinhos-producao.md). Comparar duas silhuetas e montar o kit de pinças"
            yield (
                "Monstrinhos",
                key,
                f"{local} · {name}",
                "Fora",
                note.rstrip(".") + ".",
            )
        boss = defense.BOSSES[place]
        yield (
            "Chefões",
            boss["key"],
            f"{local} · {boss['label']}",
            "Conferir",
            "Auditar corpo, fases, aviso, golpe e impacto.",
        )
    yield (
        "Chefões",
        "rainha",
        "Rainha das Doze",
        "Conferir",
        "Revisar a entrada, as fases e a queda.",
    )
    for key, stall in pet.STALLS.items():
        yield (
            "Personagens de apoio",
            key,
            stall["who"],
            "Conferir",
            "Conferir gesto, atendimento e oclusão do balcão.",
        )
    yield (
        "Personagens de apoio",
        "treinador",
        "Professor Apito",
        "Conferir",
        "Conferir treino, sinal e reprise.",
    )


def render():
    items = list(rows())
    out = [
        """# Checklist de arte do AIdlePets

**Dentro** indica que há prova do mínimo. **Fora** indica uma lacuna conhecida. **Conferir** reserva o item sem prova suficiente ou sem régua própria. Só marque a caixa depois da revisão. A caixa mede a régua mínima, não a aprovação final de estilo.

Em cenários, “Dentro” mede interação e profundidade. O acabamento segue o tom de Eastward e tem avaliação própria na [revisão dos cenários](revisao-cenarios/README.md): o Bosque está aprovado, e os outros 16 esperam o aval do dono. Para cada rodada registre o material, a lacuna, a prova e a revisão. Atualize a avaliação em `scripts/arte_checklist.py` e rode `uv run python scripts/arte_checklist.py`. O teste confere a lista contra os catálogos.

| Grupo | Dentro | Fora | Conferir | Total |
| --- | ---: | ---: | ---: | ---: |"""
    ]
    groups = {
        "Cenários": "[Régua](cenarios-producao.md) · marco, duas passagens, três ritmos e dois tipos de interação. Duas margens do mesmo banho contam uma vez.",
        "Pets": "[Régua](pets-producao.md) · anatomia separada, quatro idades próprias, seis aparências por idade onde aplicáveis, vinte ações e prova nos dois sentidos. Manifestos medem arquivos, não anatomias. A versão antiga de Dante não é uma segunda espécie.",
        "Monstrinhos": "[Régua](monstrinhos-producao.md) · falta validar um kit de seis clipes, 25 poses e uma leva nos dois sentidos para cada espécie abaixo. O Forte reutiliza a base. As crias entram separadamente.",
        "Chefões": "Controle à parte. A Reunião reúne os mesmos chefões e precisa de uma prova em conjunto.",
        "Personagens de apoio": "Controle à parte. A equipe da Feira e o treinador têm funções próprias.",
    }
    for group in groups:
        states = [r[3] for r in items if r[0] == group]
        out.append(
            f"| {group} | {states.count('Dentro')} | {states.count('Fora')} | {states.count('Conferir')} | {len(states)} |"
        )
    for group, legend in groups.items():
        out.extend(["", f"## {group}", "", legend, ""])
        for category, key, name, status, note in items:
            if category == group:
                mark = "x" if status == "Dentro" else " "
                out.append(f"- [{mark}] **{name}** · `{key}` · {status} — {note}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    REPORT.write_text(render())
