// As coisas dos cuidados: a mão do cafuné, os braços do abraço, a pena, a bola, a corda, os potes, as almofadas e a nuvem do castigo.
// São pinturas do pacote `mimos` (docs/cenas/mimos, scripts/pacotes_pintados.py), na grade dos lugares, de dois pixels por unidade. O
// que cada cuidado faz com elas está no PET_FX (app.js); aqui mora só como cada uma se desenha.
const petCares = (() => {
  const U = 2, spun = new Map();
  let art = null;
  function sheet() {  // a folha chega na primeira vez que um cuidado aparece
    if (!art) { art = new Image(); art.onerror = () => { art = null; }; art.src = PET_PACKS.mimos.src; }
    return art.naturalWidth ? art : null;
  }
  const size = name => { const [, , w, h] = PET_PACKS.mimos.pecas[name].q; return [w / U, h / U]; };
  function turned(name, turn, flip) {  // a peça pronta: de lado e em quartos de volta, para o pixel continuar inteiro
    const key = `${name}|${turn}|${flip ? 1 : 0}`;
    let cv = spun.get(key);
    if (cv) return cv;
    const im = sheet();
    if (!im) return null;
    const [x, y, w, h] = PET_PACKS.mimos.pecas[name].q, side = turn % 2;
    cv = petBones.canvas(side ? h : w, side ? w : h);
    const c = cv.getContext('2d');
    c.imageSmoothingEnabled = false; c.translate(cv.width / 2, cv.height / 2); c.rotate(turn * Math.PI / 2);
    if (flip) c.scale(-1, 1);
    c.drawImage(im, x, y, w, h, -w / 2, -h / 2, w, h);
    spun.set(key, cv);
    return cv;
  }
  // (x, y) é o meio da peça, em unidades da cena. `from` e `to` cortam na altura (0 é o alto): a metade que fica atrás dele e a da frente
  function draw(c, name, x, y, { flip = false, turn = 0, from = 0, to = 1, alpha = 1 } = {}) {
    const cv = turned(name, ((turn % 4) + 4) % 4, flip);
    if (!cv) return;
    const grid = v => Math.round(v * U) / U, a = Math.round(cv.height * from), b = Math.round(cv.height * to), was = c.globalAlpha;
    c.globalAlpha = was * alpha;
    c.drawImage(cv, 0, a, cv.width, b - a, grid(x - cv.width / U / 2), grid(y - cv.height / U / 2) + a / U, cv.width / U, (b - a) / U);
    c.globalAlpha = was;
  }
  return { draw, sheet, size };
})();
