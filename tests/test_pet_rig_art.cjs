// A página monta o bichinho de verdade, sem navegador: a tela é uma memória de pixels, e as pinturas chegam cruas do teste.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const { readFileSync } = require('node:fs');
const [web, folder] = process.argv.slice(2);
const read = name => readFileSync(`${web}/${name}.js`, 'utf8');
const { sizes, big, rares, irises, odds, forms } = JSON.parse(readFileSync(`${folder}/lista.json`, 'utf8'));

class Screen {
  constructor() { this.wide = this.high = 0; this.ink = new Uint32Array(0); }
  get width() { return this.wide; } set width(w) { this.wide = w; this.ink = new Uint32Array(this.wide * this.high); }
  get height() { return this.high; } set height(h) { this.high = h; this.ink = new Uint32Array(this.wide * this.high); }
  setAttribute() {}
  getContext(kind) {
    const cv = this, skip = () => {};
    if (kind === 'webgl2') return new Proxy({ canvas: cv, isContextLost: () => false, getProgramParameter: () => true }, { get: (gl, name) => name in gl ? gl[name] : () => ({}) });  // a placa de vídeo do teste não pinta: só a medida importa
    return { ...Object.fromEntries(['arc', 'beginPath', 'clip', 'ellipse', 'fill', 'lineTo', 'moveTo', 'quadraticCurveTo', 'stroke'].map(name => [name, skip])), createRadialGradient: () => ({ addColorStop: skip }), canvas: cv, save: skip, restore: skip, translate: skip, scale: skip, fillRect: skip, clearRect: skip, setTransform: skip,
      drawImage(im, x, y, w, high) { if (arguments.length === 5 && im.ink && w <= im.width) { for (let r = 0; r < high; r++) for (let q = 0; q < w; q++) cv.ink[r * cv.width + q] = im.ink[(r * im.height / high | 0) * im.width + (q * im.width / w | 0)]; } else if (w === undefined) for (let r = 0; r < im.height; r++) cv.ink.set(im.ink.subarray(r * im.width, (r + 1) * im.width), (y + r) * cv.width + x); else this.drawn = [im, ...arguments].slice(1); },
      createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h }),
      getImageData(x, y, w, h) { const out = new Uint32Array(w * h); for (let r = 0; r < h; r++) out.set(cv.ink.subarray((y + r) * cv.width + x, (y + r) * cv.width + x + w), r * w); return { data: new Uint8ClampedArray(out.buffer), width: w, height: h }; },
      putImageData(d, x, y) { const from = new Uint32Array(d.data.buffer); for (let r = 0; r < d.height; r++) cv.ink.set(from.subarray(r * d.width, (r + 1) * d.width), (y + r) * cv.width + x); } };
  }
}
class Picture {
  set src(path) { [this.width, this.height] = sizes[path]; this.naturalWidth = this.width; const raw = readFileSync(`${folder}/${path.split('/').pop()}.raw`); this.ink = new Uint32Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength)); this.onload?.(); }
}
let calm = false, density = 2;
Object.assign(globalThis, { PET_S: 24, petSceneDensity: () => density, calmMotion: () => calm, Image: Picture, requestAnimationFrame: () => 1, petDraw() {}, document: { createElement: () => new Screen(), querySelector: () => null },
  ImageData: class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } }, HTMLElement: class {}, customElements: { define() {} }, IntersectionObserver: class { observe() {} unobserve() {} } });
const { petRig, petBones, petMoves, PET_MODELS } = vm.runInThisContext(['petpacks', 'petmodels', 'petbones', 'petmoves', 'petfaces', 'petrares', 'petwhole', 'petrig'].map(read).join('\n') + '\n({ petRig, petBones, petMoves, PET_MODELS });');

const look = (model, stage, rest) => ({ rig: { model, stage, rarity: 'comum', iris: irises[0], tone: [0, 0, 0], ...rest } });
const at = (sprite, pose, ms = 0) => { petRig.frame(sprite, pose, ms); return petRig.frame(sprite, pose, ms); };  // a primeira chamada pede as folhas, e elas chegam na hora
const whole = fr => { const out = new Uint32Array(petBones.W * petBones.H), { cv } = fr; for (let r = 0; r < cv.height; r++) out.set(cv.ink.subarray(r * cv.width, (r + 1) * cv.width), (fr.y + 138 + r) * petBones.W + fr.x + 100); return out; };
const apart = (a, b) => { const A = whole(a), B = whole(b); let n = 0; for (let i = 0; i < A.length; i++) if (A[i] !== B[i]) n++; return n; };
const say = {}, bad = [];
const need = (what, who, got, least) => { (say[what] ||= []).push([got, who]); if (got < least) bad.push(`${who} ${what}: ${got} de ${least}`); };

const loose = ({ width: w, height: h, ink }) => {  // o tamanho de cada pedaço que não encosta no resto do corpo
  const seen = new Uint8Array(w * h), sizes = [];
  for (let i = 0; i < w * h; i++) {
    if (seen[i] || !(ink[i] >>> 24)) continue;
    const open = [i]; let n = 0; seen[i] = 1;
    while (open.length) {
      const j = open.pop(), x = j % w, y = j / w | 0; n++;
      for (let b = Math.max(0, y - 1); b <= Math.min(h - 1, y + 1); b++) for (let a = Math.max(0, x - 1); a <= Math.min(w - 1, x + 1); a++) { const q = b * w + a; if (!seen[q] && ink[q] >>> 24) { seen[q] = 1; open.push(q); } }
    }
    sizes.push(n);
  }
  return sizes.sort((a, b) => b - a).slice(1);
};

for (const [, rare] of rares) at(look('bolota-neutro', 'adulto', { rare, rarity: 'lendario' }), 'idle');  // as folhas das peças raras e dos emblemas chegam antes da medida
for (const [model, spec] of Object.entries(PET_MODELS)) for (const stage of Object.keys(spec.idades)) {
  const who = `${model} ${stage}`, sprite = look(model, stage), plain = at(sprite, 'idle');
  assert.ok(plain, `${who}: não montou`);
  for (const act of ['idle', 'attack', 'power', 'sleep', 'defeat']) {
    const fr = at(sprite, act, petRig.release(sprite, act)), x = fr.x + 100, y = fr.y + 138;
    assert.ok(x > 0 && y > 0 && x + fr.cv.width < petBones.W && y + fr.cv.height <= petBones.H, `${who} ${act}: saiu da folha`);
    if (act !== 'idle') need(act, who, apart(plain, fr), 60);
  }
  for (const act of Object.keys(petMoves.ACTS)) {  // nada fica para trás quando ele se mexe: a pata, a antena, a ponta da asa
    const { n, ms, hit, loop } = petMoves.find(spec.idades[stage].corpo || spec.corpo, act);
    for (const k of new Set([hit ?? n >> 1, loop ? 0 : n - 1])) { const bits = loose(at(sprite, act, k * ms + 1).cv); if (bits.length) bad.push(`${who} ${act}, quadro ${k}: pedaço solto de ${bits} pixels`); }
  }
  const extra = (what, rest, least) => need(what, who, apart(plain, at(look(model, stage, rest), 'idle')), least);
  if (stage === 'filhote' || stage === 'jovem' || !spec.idades.filhote) continue;  // o cachorrinho das compras não tem raridade, afinidade nem marca
  for (const rarity of ['incomum', 'raro', 'epico', 'lendario']) extra(rarity, { rarity }, 12);
  for (const el of ['brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha']) if (el !== spec.elemento) extra(`afinidade ${el}`, { element2: el }, 12);
  for (const f of forms) extra(f, { forms: [f] }, 12);
  extra('brilhante', { shiny: true, tone: [180, .12, 0] }, 60);
  extra('orelha', { quirks: { side: 0, droop: true } }, 4);
  extra('mancha', { quirks: { side: 0, patch: true } }, 4);
  extra('dente', { quirks: { side: 0, tooth: true } }, 1);
  extra('dois olhos', { quirks: { side: 0, odd: odds[0] } }, 2);
  extra('cicatriz', { marks: { scar: 1 } }, 2);
  extra('três cicatrizes', { marks: { scar: 3 } }, 4);
  for (const medal of ['bronze', 'prata', 'ouro']) extra(medal, { marks: { medal } }, 4);
  extra('gordinho', { marks: { fat: true } }, 12);
  extra('magrinho', { marks: { thin: true } }, 12);
  extra('mimado', { style: 'mimado' }, 2);
  extra('selvagem', { style: 'selvagem' }, 1);
  for (const [el, rare] of rares) if (el === spec.elemento && rare !== 'orbes') extra(rare, { rare }, 20);
}
if (process.env.VER) for (const [k, list] of Object.entries(say)) { list.sort((a, b) => a[0] - b[0]); console.log(k.padEnd(18), list.slice(0, 6).map(([n, w]) => `${w}:${n}`).join('  ')); }  // quem menos mostra cada coisa
assert.deepEqual(bad, []);

(async () => {  // a pintura inteira, a da ficha: o mesmo corpo, no mesmo lugar, em qualquer ampliação
  for (const model of big) for (const act of ['idle', 'attack']) {
    const sprite = look(model, 'adulto', { rarity: 'raro', marks: { scar: 2 } }), small = at(sprite, act), ask = whole => petRig.frame(sprite, act, 0, { whole });
    ask(4); await new Promise(done => setTimeout(done));
    for (const D of [4, 7.5]) {
      const fr = ask(D);
      assert.equal(fr.fine, D, `${model} ${act}: a ficha ficou com a pele da cena`);
      const past = [small.x - fr.x, small.y - fr.y, fr.x + fr.cv.width / D - small.x - small.cv.width, fr.y + fr.cv.height / D - small.y - small.cv.height];  // quanto ela passa da da cena em cada lado: a folga da malha, e nada mais
      assert.ok(past.every(v => v > -2 && v < 11), `${model} ${act}: a pintura saiu do lugar da cena (${past})`);
    }
    // na cena, quatro pixels por unidade. Ele entra numa fila e é montado aos poucos; até lá, e na tela que não comporta, fica a pele de dois
    for (let i = 0; i < 400 && !petRig.painted(sprite); i++) await new Promise(done => setTimeout(done, 5));
    const fine = petRig.frame(sprite, act, 0, { scene: true, whole: 2 });
    assert.equal(fine.fine, 2, `${model} ${act}: a cena ficou com a pele de dois pixels`);
    assert.ok([small.x - fine.x, small.y - fine.y].every(v => v > -2 && v < 11), `${model} ${act}: na cena, ele saiu do lugar`);
    for (const [dens, S] of [[2, 1], [4, 2], [6, 2]]) {
      density = dens;
      const pen = new Screen().getContext(), put = [];
      pen.drawImage = (cv, ...rest) => put.push([cv, ...rest]);
      petRig.draw(pen, sprite, act, 0, 80, 100, false);
      const [cv, , , , , , , w] = put.at(-1);
      assert.equal(cv.width / w, 2 * S, `${model} ${act}: numa tela de ${dens} por unidade, ele tem ${2 * S}`);
    }
    density = 2;
  }
})().catch(err => { console.error(err); process.exit(1); });

{  // os olhos, a meia largura e o alto servem ao que pousa nele: a cegueira, a aura, o balão. Virado, os olhos passam para o outro lado
  const pen = new Screen().getContext(), units = 24;
  for (const model of Object.keys(PET_MODELS)) {
    const sprite = look(model, 'adulto');
    petRig.draw(pen, sprite, 'idle', 0, 80, 100, false);
    const [x, y, w, h] = petRig.eyes(sprite), half = petRig.girth(sprite), head = 100 + petRig.top(sprite);
    petRig.draw(pen, sprite, 'idle', 0, 80, 100, true);
    const [flipped] = petRig.eyes(sprite);
    assert.ok(Math.abs(x + flipped - 2 * (80 + units / 2)) < .01, `${model}: virado, os olhos viram junto`);
    assert.ok(Math.abs(x - 92) <= half + 1 && y > head && y < 100 + units - 4 && w >= 1.5 && h >= 1, `${model}: os olhos ficam na cara (${[x, y, w, h, half, head]})`);
    assert.ok(half >= 6 && half <= 18, `${model}: a meia largura é a do corpo (${half})`);
  }
}

// Um navegador que altera ou bloqueia a leitura ainda mostra a pintura da idade certa, com olhos.
for (const [model, stage, blocked] of [['bolota-mare', 'veterano', false], ['bolota-raio', 'adulto', true]]) {
  const alias = 'teste-' + model;
  PET_MODELS[alias] = PET_MODELS[model];
  const original = Screen.prototype.getContext;
  let crop, eyes = 0;
  Screen.prototype.getContext = function () {
    const ctx = original.call(this);
    ctx.getImageData = () => {
      if (blocked) throw Object.assign(new Error(), { name: 'SecurityError' });
      return { data: new Uint8Array(4) };
    };
    ctx.drawImage = (_, ...args) => { if (args.length === 8) crop = args; };
    ctx.fillRect = () => eyes++;
    return ctx;
  };
  const sprite = look(alias, stage), fr = at(sprite, 'idle'), F = PET_MODELS[model].idades[stage];
  assert.ok(fr && petRig.has(sprite) && eyes > 0);
  assert.deepEqual(crop, [...F.q, F.w, F.h, 0, 0, F.w, F.h]);
  Screen.prototype.getContext = original;
  delete PET_MODELS[alias];
}
