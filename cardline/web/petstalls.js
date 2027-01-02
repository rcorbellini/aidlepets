// As bancas da Feira. Cada feirante tem um visual por nível, do balcão de quatro paus ao telhado de ouro, e uma obra quando
// sobe. Os desenhos saem de docs/cenas/bancas/ (scripts/pacotes_pintados.py), na grade da pintura: dois pixels por unidade
// da cena. Cada banca é uma peça do lugar: entra na fila de quem está na frente, e quem atende fica atrás do balcão.
const PET_STALL_AT = { quitanda: [47, 108.5], boticario: [142.5, 108.5], ferreiro: [47, 200.5], atelie: [142, 200.5] };  // o pé de cada banca na cena
const PET_STALL_NAME = { quitanda: 'Quitanda', boticario: 'Boticário', atelie: 'Ateliê', ferreiro: 'Ferreiro' };
const PET_BUILD_LEN = 30;  // a obra, em quadros de 8 por segundo: o andaime (0–5), as marteladas (6–17), o brilho (18–22) e a festa (23–29)
const PET_STALL_INKS = {  // os confetes da festa, na cor de cada um
  quitanda: ['#3f9a55', '#f4f1e6', '#e0344d'], boticario: ['#7a4fb4', '#f2c14e', '#7ac25a'],
  atelie: ['#e0587a', '#f4f1e6', '#6a9ae8'], ferreiro: ['#c0453d', '#9aa2b0', '#f08a2c'],
};
const petStallLv = key => Math.max(1, Math.min(10, S.pet?.pet?.scene?.stalls?.[key] || 1));

const petStalls = (() => {
  const { atlas, rects, fogo, luzes, clarao, vida, soft } = PET_PACKS.bancas;
  const TOP = -114, FOOT = 14;  // a célula de um nível: 114 pixels acima do pé e 14 abaixo
  let art = null, snowy = null, loading = false;

  function sheet() {  // o atlas chega na primeira vez que alguém olha a Feira. No Natal, uma cópia dele com a neve assentada
    if (art) return petXmas() ? snowy ||= snow() : art;
    if (loading) return null;
    loading = true;
    const im = new Image();
    im.src = atlas;
    im.decode().then(() => {
      art = im;
      if (S.pet?.pet?.scene?.place === 'feira') petFrame();  // também no modo parado
      if ($('[data-stall-art]')) petStallHead();
    }).catch(() => setTimeout(() => { loading = false; }, 30000));
    return null;
  }

  function snow() {  // a neve cobre o piso e assenta no alto do toldo, do telhado e do que fica do lado. Debaixo do toldo é seco
    const cv = petSnowSheet(art, [rects.piso.slice(0, 4)], 2, 1, false, soft), c = cv.getContext('2d', { willReadFrequently: true });
    for (const name of Object.keys(rects)) if (rects[`${name}-f`]) {
      const back = rects[name], front = rects[`${name}-f`], tops = petSnowCaps(c, back.slice(0, 4));
      petSnowCaps(c, front.slice(0, 4), (x, y) => y + front[5] - back[5] > tops[x + front[4] - back[4]] + 1);
    }
    return cv;
  }

  // Daqui para baixo tudo é em pixels da pintura, a partir do pé da banca.
  function put(c, name, x = 0, y = 0, from = -Infinity, to = Infinity) {  // `from` e `to` cortam as fileiras: é assim que a obra levanta a banca
    const [sx, sy, w, h, dx, dy] = rects[name], a = Math.max(0, from - dy), b = Math.min(h, to - dy);
    if (b > a) c.drawImage(sheet(), sx, sy + a, w, b - a, dx + x, dy + y + a, w, b - a);
  }
  const dot = (c, ink, x, y, w = 1, h = w) => { c.fillStyle = ink; c.fillRect(Math.round(x), Math.round(y), w, h); };
  function glint(c, x, y, k, ink = '#ffe9a0') {  // o brilho de quatro pontas: abre, estala e fecha em seis quadros
    const r = [1, 2, 3, 3, 2, 1][k];
    if (!r) return;
    dot(c, ink, x - r, y, 2 * r + 1, 1); dot(c, ink, x, y - r, 1, 2 * r + 1); dot(c, '#fffdf0', x - (r > 2), y, r > 2 ? 3 : 1, 1); dot(c, '#fffdf0', x, y - (r > 2), 1, r > 2 ? 3 : 1);
  }
  const LIVE = {  // o que se mexe em cada banca
    vela(c, x, y, t) { const f = t % 4; dot(c, '#ff9a3c', x - 1, y - 2 - (f === 1), 3, 3 + (f === 1)); dot(c, '#ffe27a', x, y - 3 - (f < 2), 1, 3); },
    brilho(c, x, y, t) { const k = (t + x * 7 + y * 3) % 46; if (k < 6) glint(c, x, y, k); },
    estrela(c, x, y, t) { const k = (t + x * 5) % 38; if (k < 6) glint(c, x, y + k, k, '#ffb7cf'); },
    bolha(c, x, y, t) { const k = t % 18; if (k < 9) { c.globalAlpha = 1 - k / 12; dot(c, '#d9f6ff', x + (k >> 2) % 2, y - k, 2); c.globalAlpha = 1; } },
    folha(c, x, y, t) { const k = t % 34; if (k < 14) { c.globalAlpha = Math.min(1, (14 - k) / 5); dot(c, k % 6 < 3 ? '#b8f0a0' : '#7ac25a', x + 2 * Math.sin(k / 2), y - k, k % 6 < 3 ? 2 : 1, k % 6 < 3 ? 1 : 2); c.globalAlpha = 1; } },
    espelho(c, x, y, t) { const k = t % 44; if (k < 6) for (let i = 0; i < 4; i++) { c.globalAlpha = .8; dot(c, '#fff', x - 5 + k * 2 - i, y - 3 + i * 2, 1, 2); c.globalAlpha = 1; } },
    fumaca(c, x, y, t) { puffs(c, x, y, t, 8, 46, '#d9d5e6', .42); },
    vapor(c, x, y, t) { puffs(c, x, y, t, 5, 26, '#f2f6ff', .5); },
  };
  function puffs(c, x, y, t, n, span, ink, strength) {  // a fumaça sobe em bolas miúdas e se desfaz no vento
    c.fillStyle = ink;
    for (let i = 0; i < n; i++) {
      const age = (t + i * span / n | 0) % span, size = 2 + Math.floor(5 * age / span);
      c.globalAlpha = strength * (1 - age / span);
      c.fillRect(Math.round(x + age * .3 + 2 * Math.sin((t + i * 9) / 6) - size / 2), Math.round(y - age * 1.1), size, Math.ceil(size * .7));
    }
    c.globalAlpha = 1;
  }
  const near = (list, lv) => (list || []).filter(([first, last]) => first <= lv && lv <= last);

  // A banca de um nível, do fundo para a frente: a banca, quem atende, o balcão, o fogo e o que se mexe.
  function whole(c, key, lv, t, pose, from, to) {
    const moving = t != null && !calmMotion(), beat = moving ? t : 0;
    put(c, `${key}-${lv}`, 0, 0, from, to);
    vendor(c, key, t, pose);
    put(c, `${key}-${lv}-f`, 0, 0, from, to);
    for (const frames of fogo[`${key}-${lv}`] || []) put(c, frames[beat % frames.length], 0, 0, from, to);
    if (from == null && moving) for (const [, , x, up, kind] of near(vida[key], lv)) { c.save(); LIVE[kind](c, x, -up, t); c.restore(); }
    else if (from == null) for (const [, , x, up, kind] of near(vida[key], lv)) if (kind === 'vela') LIVE.vela(c, x, -up, 0);
  }
  function vendor(c, key, t, pose) {  // pisca e respira atrás do balcão; na obra, acena e depois comemora
    const moving = t != null && !calmMotion(), blink = moving && (t + key.length * 7) % 30 < 2;
    put(c, `${key}-${pose || (blink ? 'pisca' : 'parado')}`, 0, pose === 'festa' ? -4 * ((t >> 1) % 2) : moving && (t >> 2) % 2 ? 1 : 0);
  }

  // A obra: o andaime sobe, as marteladas levantam a banca nova de baixo para cima, quem atende acena e a festa fecha.
  function build(c, key, t, { from, to, k }) {
    const line = k < 6 ? FOOT : k < 18 ? FOOT - Math.round((FOOT - TOP) * (k - 5) / 12) : TOP;  // daqui para baixo, a banca nova
    if (k < 6) whole(c, key, from, t);
    else if (k < 18) {
      put(c, `${key}-${from}`, 0, 0, TOP, line); put(c, `${key}-${to}`, 0, 0, line, FOOT);
      vendor(c, key, t);
      put(c, `${key}-${from}-f`, 0, 0, TOP, line); put(c, `${key}-${to}-f`, 0, 0, line, FOOT);
    } else whole(c, key, to, t, k < 23 ? 'braco' : 'festa');
    if (k >= 18 && k < 23) shine(c, key, to, (k - 18) / 4);
    const pole = rects.andaime[3], up = k < 6 ? pole * (k + 1) / 6 : k < 18 ? pole : pole * (21 - k) / 4;  // o andaime sobe do chão e desce por ele
    if (up > 0) put(c, 'andaime', 0, 7, -Math.round(up), 0);
    if (k < 21) put(c, 'cavalete', -44, 13);
    if (k >= 6 && k < 18) {
      const side = (k >> 1) % 2 ? 1 : -1, hit = k % 2, x = side * 25, y = Math.min(-2, Math.max(-80, line + 12));
      c.save(); c.translate(x, y); c.scale(side, 1); put(c, `martelo-${hit}`, 0, hit ? 0 : -9);
      if (hit) { for (const [dx, dy] of [[13, -9], [17, -2], [15, 4], [8, 7]]) dot(c, (dx + k) % 3 ? '#ffd24a' : '#fffbe0', dx, dy, 2); glint(c, 11, 1, 2); }
      c.restore();
    }
    if (k < 7 || (k >= 17 && k < 22)) {  // a poeira no pé, quando o andaime sobe e desce
      const d = k < 7 ? k : k - 17;
      for (const [x, r] of [[-50, 6], [-32, 4], [-10, 5], [14, 4], [34, 5], [52, 6]]) {
        const px = Math.round(x + Math.sign(x) * d * 2), py = 9 - d * 2, w = r + (d >> 1);
        c.globalAlpha = Math.max(0, 1 - d * .16);
        petDisc(c, '#8f86ad', px + 1, py + 1, w, 2 + (d >> 1)); petDisc(c, '#fbf6ec', px, py - 1, w - 1, 1 + (d >> 1));
      }
      c.globalAlpha = 1;
    }
    if (k >= 22) party(c, key, k - 22);
  }
  const layer = () => { const cv = document.createElement('canvas'); cv.width = 140; cv.height = FOOT - TOP; return cv.getContext('2d'); };
  function shine(c, key, lv, u) {  // o brilho corre pela banca nova, da esquerda para a direita: só o recorte dela
    const k = layer(), ray = layer();
    k.translate(70, -TOP); put(k, `${key}-${lv}`); k.setTransform(1, 0, 0, 1, 0, 0);
    ray.fillStyle = '#fff6d0';
    for (let y = 0; y < FOOT - TOP; y++) { const x = Math.round(200 * u - y * .5); ray.fillRect(x, y, 16, 1); ray.fillRect(x + 20, y, 5, 1); }
    k.globalCompositeOperation = 'source-in'; k.drawImage(ray.canvas, 0, 0);
    c.save(); c.globalAlpha = .6; c.drawImage(k.canvas, -70, TOP); c.restore();
  }
  function party(c, key, d) {  // os confetes caem na cor da banca e as estrelas estalam em volta
    const inks = [...PET_STALL_INKS[key], '#ffdf7a'];
    for (let i = 0; i < 26; i++) {
      const x = -56 + i * 47 % 113 + 3 * Math.sin((d + i) / 1.5), y = -112 + d * (8 + i % 4) + i * 13 % 34;
      if (y < 6) dot(c, inks[i % inks.length], x, y, (d + i) % 2 ? 3 : 2, (d + i) % 2 ? 2 : 3);
    }
    for (const [i, [x, y]] of [[-38, -98], [36, -92], [-50, -62], [52, -58], [2, -108]].entries()) { const k = d - i; if (k >= 0 && k < 6) glint(c, x, y, k); }
  }

  const scaled = (c, x, y, draw) => { c.save(); c.translate(x, y); c.scale(.5, .5); draw(); c.restore(); };
  const masks = new Map();
  function mask(key, lv) {  // a banca em unidades da cena, só para medir o quanto ela cobre de quem passa atrás
    if (!sheet()) return null;
    const id = key + lv;
    if (!masks.has(id)) {
      const cv = document.createElement('canvas'), k = cv.getContext('2d');
      cv.width = 68; cv.height = 65;
      scaled(k, 34, 57, () => { put(k, `${key}-${lv}`); put(k, `${key}-${lv}-f`); });
      masks.set(id, cv);
    }
    return masks.get(id);
  }
  return {
    ready: () => !!sheet(),
    floor: (c, x, y) => { if (sheet()) scaled(c, x, y, () => put(c, 'piso')); },
    draw: (c, x, y, key, lv, t, pose) => { if (sheet()) scaled(c, x, y, () => whole(c, key, lv, t, pose)); },
    build: (c, x, y, key, t, b) => { if (sheet()) scaled(c, x, y, () => build(c, key, t, b)); },
    covers: (o, key, lv, hero) => { const cv = mask(key, lv); return cv ? petMaskCovers(cv, Math.floor(o.x) - 34, Math.floor(o.y) - 57, hero) : 0; },
    lights: (x, y, key, lv) => near(luzes[key], lv).map(([, , dx, up, kind]) => [x + dx / 2, y - up / 2, ...clarao[kind], dx * .01]),
  };
})();

function petStallBuildAt(key) {  // o quadro da obra na cena, ou nada
  const b = PET.build;
  if (!b || b.key !== key || b.t0 == null) return null;
  const k = Math.floor((performance.now() - b.t0) / 125);
  if (k >= PET_BUILD_LEN || calmMotion()) { PET.build = null; return null; }
  return { from: b.from, to: b.to, k };
}
function petStallShown(key) {  // o nível à vista na cena: na obra, o novo; com o diálogo aberto, a banca espera no de antes
  const b = petStallBuildAt(key);
  return b ? b.to : PET.build?.key === key && PET.build.t0 == null ? PET.build.from : petStallLv(key);
}
function petStallScene(c, x, y, key, t) {
  const b = petStallBuildAt(key);
  if (b) petStalls.build(c, x, y, key, t, b); else petStalls.draw(c, x, y, key, petStallShown(key), t);
}
function petStallLook(key, a, mod) {  // durante a obra, quem está parado na feira vira para a banca e, na festa, comemora junto
  const b = key === 'feira' && PET.build?.t0 != null ? petStallBuildAt(PET.build.key) : null;
  if (!b || a.moving || a.asleep || mod.pose || mod.hide) return null;
  return { flip: PET_STALL_AT[PET.build.key][0] < a.x + 12, pose: b.k >= 23 ? 'happy' : null };
}
// no alto do diálogo, a banca do nível dela, viva; logo depois de investir, a obra
const petStallImg = (key, lv = petStallLv(key)) => `<canvas class="petstallimg" data-stall-art="${key}" data-level="${lv}" width="136" height="122" aria-hidden="true"></canvas>`;
function petStallHead() {
  clearInterval(PET.buildTimer);
  const paint = () => {
    const cv = $('[data-stall-art]');
    if (!cv?.isConnected || document.hidden) { if (!cv) clearInterval(PET.buildTimer); return; }
    const key = cv.dataset.stallArt, c = cv.getContext('2d'), now = performance.now(), b = PET.build?.key === key && PET.build.head ? PET.build : null;
    const k = b && !calmMotion() ? Math.floor((now - b.head) / 125) : PET_BUILD_LEN;
    c.setTransform(1, 0, 0, 1, 0, 0); c.imageSmoothingEnabled = false; c.clearRect(0, 0, cv.width, cv.height); c.scale(2, 2);
    petStalls.floor(c, 34, 53);
    if (k < PET_BUILD_LEN) petStalls.build(c, 34, 53, key, k, { from: b.from, to: b.to, k }); else petStalls.draw(c, 34, 53, key, +cv.dataset.level, Math.floor(now / 125));
    if (calmMotion() && petStalls.ready()) clearInterval(PET.buildTimer);
  };
  PET.buildTimer = setInterval(paint, 125);
  paint();
}
function petStallClosed() {  // o diálogo da feira fechou: a obra que esperava toca na cena (se ele ainda está na feira)
  clearInterval(PET.buildTimer);
  petCourier.send();  // o que foi comprado de longe chega agora
  const b = PET.build;
  if (!b || b.t0 != null) return;
  if (S.pet?.pet?.scene?.place === 'feira' && performance.now() - b.head < 120000) b.t0 = performance.now(); else PET.build = null;
}
