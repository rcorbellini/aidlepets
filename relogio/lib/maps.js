// Gerado por scripts/relogio_arte.py: não edite à mão.
// `WALKS`: o passeio de cada lugar, em pontos do pé dele na cena de 188 × 300. `MODELS`: os bichinhos com arte pronta.
export const MAP = { zoom: 3, top: 20, w: 564, h: 840 }
export const PET = { zoom: 4, box: 160 }
// a cor da beirada de cada mapa, para o fundo
export const EDGES = {"rancho": 7235894, "praca": 6709564, "campo": 6445882, "feira": 9265477, "pantano": 2509617, "geleira": 6390943, "dunas": 12483910, "cidadela": 11641271, "abismo": 3352666, "vulcao": 8076838, "praia": 9013578, "bosque": 4545121, "pico": 6975884, "gruta": 3356756, "pedreira": 10249009, "arena": 7035183, "forte": 5393717}
// o cenário da página de onde saiu cada mapa: o teste reclama quando a página troca o dela
export const SCENES = {"abismo": "scene-0dd452091405a477.json", "arena": "scene-906f45bfd96412ae.json", "bosque": "scene-e48ee790d1f66010.json", "campo": "scene-fee84dc89bcb6171.json", "cidadela": "scene-c9d526c612f5c470.json", "dunas": "scene-b4dc5c5a854aadaf.json", "feira": "scene-b2fe2d6684330f1c.json", "forte": "scene-50e0c63803a27894.json", "geleira": "scene-583473037df5e34c.json", "gruta": "scene-579f866dfc7e5de8.json", "pantano": "scene-dcae64416680dbf7.json", "pedreira": "scene-b377ea2dcb69cbfd.json", "pico": "scene-f6c3b7d5171b55bd.json", "praia": "scene-620f5a755e574c9b.json", "rancho": "scene-27f018cf99e42021.json", "vulcao": "scene-8579f282ebdaa024.json"}
export const WALKS = {
  rancho: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  praca: [[94, 172], [126, 160], [104, 200], [66, 176]],
  campo: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  feira: [[97, 175], [99, 175], [109, 173], [119, 165], [129, 163], [127, 163], [117, 165], [115, 169], [113, 197], [107, 203], [105, 203], [97, 201], [73, 177], [66, 176], [73, 177], [75, 177], [97, 175]],
  pantano: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  geleira: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  dunas: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  cidadela: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  abismo: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  vulcao: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  praia: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  bosque: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  pico: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  gruta: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  pedreira: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  arena: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
  forte: [[97, 175], [99, 175], [119, 173], [129, 163], [129, 165], [127, 183], [107, 203], [105, 203], [91, 201], [69, 179], [71, 179], [95, 177], [97, 175]],
}
export const MODELS = ["bibi", "bibi-child", "bibi-young", "breu", "breu-child", "breu-young", "brotinho", "brotinho-child", "brotinho-young", "dante-veterano", "dante-veterano-child", "dante-veterano-young", "dragao-rocha", "dragao-rocha-child", "dragao-rocha-young", "jougofix", "jougofix-child", "jougofix-veteran", "jougofix-young", "leiteiro", "leiteiro-child", "leiteiro-young", "luar-child", "mino", "mino-child", "mino-young", "samambaia-child", "silvao", "silvao-child", "silvao-young", "taku", "taku-child", "taku-young"]
// o pé de cada chefão na imagem dele
export const BOSSES = {"reigosma": [93, 129], "dragao": [117, 129], "kraken": [102, 129], "ent": [63, 129], "avetrovao": [90, 132], "sombra": [114, 120], "saporei": [69, 123], "mamute": [102, 108], "escorpiao": [108, 126], "grifo": [108, 126], "devoradorrei": [102, 117], "golem": [81, 114], "rainha-dragao": [141, 135], "rainha-kraken": [141, 135], "rainha-ent": [141, 135], "rainha-avetrovao": [141, 135], "rainha-sombra": [141, 135], "rainha-saporei": [141, 135], "rainha-mamute": [141, 135], "rainha-escorpiao": [141, 135], "rainha-grifo": [141, 135], "rainha-devoradorrei": [141, 135], "rainha-golem": [141, 135]}
