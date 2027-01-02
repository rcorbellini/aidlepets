// O bichinho montado: a pintura da espécie na idade dele, o esqueleto, a cara, e o que é só dele (o tom da semente, a afinidade nas
// pontas, o laço na cor da raridade, a medalha, as formas). A cena, a Arena, os chefões e as miniaturas pedem tudo por aqui. O tempo,
// o dano e o lugar continuam sendo da simulação. O catálogo é o PET_MODELS (petmodels.js), que o scripts/pacotes_pintados.py monta.
const petRig = (() => {
  const { H, LUM, PX, PY, W, apply, blend, canvas, clamp, epx, fold, hex, line, mend, mix, own, ring, shade, skin, soft, solve, splat } = petBones;
  const U = 2;  // pixels da pintura por unidade da cena, como nos lugares e nos monstrinhos
  const STAGES = ['filhote', 'jovem', 'adulto', 'veterano'];
  // A cor de cada elemento nas pontas de quem tem afinidade, e a de cada raridade no laço: do escuro ao claro
  const DYE = {
    brasa: ['#7a1f16', '#e8502a', '#ffb648', '#fff0b0'], mare: ['#123f6e', '#2a86c8', '#62c8e8', '#dcf8ff'], folha: ['#1f5a2c', '#4a9e3a', '#93d04e', '#eaf9b4'],
    raio: ['#8a5a10', '#e8b020', '#ffe066', '#fffbd8'], sombra: ['#2a1a4e', '#5f3ea2', '#a883e6', '#f0deff'], rocha: ['#14504f', '#2f9f9a', '#6fe0d4', '#e4fffa'],
  };
  const SCARF = {
    comum: ['#8a6f5c', '#d9c4a4', '#f6ead0', '#fffaf0'], incomum: ['#23512f', '#3f9a50', '#7fd06e', '#dcf8b8'], raro: ['#1c3f7c', '#2f74cf', '#6fb2f4', '#dff0ff'],
    epico: ['#43207a', '#8644cf', '#bd84f4', '#f0dcff'], lendario: ['#7c4a10', '#d8962a', '#f8cc52', '#fff4b8'],
    feira: ['#6e1a1e', '#c63a34', '#ee6a52', '#ffc8a8'],  // o lenço do cachorrinho das compras: não é raridade nenhuma
  };
  const MEDAL = { bronze: ['#7a4522', '#c97f42', '#f0b884'], prata: ['#5c6470', '#b4bcc8', '#f4f7fb'], ouro: ['#8a5a10', '#e8b428', '#fff2a0'] };
  // As reprises de antes de 28/12/2026 guardam o nome do modelo velho
  const LEGACY = { taku: 'bolota-raio', mino: 'bolota-rocha', breu: 'golem-sombra', brotinho: 'bolota-folha', dante: 'bipede-brasa', 'dante-veterano': 'bipede-brasa', 'dragao-rocha': 'bipede-rocha',
    leiteiro: 'golem-brasa', bibi: 'bolota-mare', silvao: 'serpente-sombra', jougofix: 'inseto-folha', samambaia: 'quadrupede-folha', luar: 'fantasma-sombra' };

  const looks = new WeakMap(), keysOf = new WeakMap(), sheets = new Map(), kits = new Map(), frames = new Map(), shown = new WeakMap(), stood = new WeakMap(), repaints = new Map();
  let wake = 0;
  const hash = text => { let h = 2166136261; for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619); return h >>> 0; };

  // -- quem ele é: a ficha do servidor (`sprite.rig`) ou o modelo velho de uma reprise
  function lookOf(sprite) {
    if (!sprite) return null;
    let look = looks.get(sprite);
    if (look === undefined) {
      look = sprite.rig || null;
      if (!look && sprite.modular?.model) {
        const [name, age] = sprite.modular.model.split('/'), model = LEGACY[name];
        if (model) look = { model, stage: age === 'child' ? 'filhote' : age === 'young' ? 'jovem' : age === 'veteran' || sprite.modular.veteran ? 'veterano' : 'adulto', element2: sprite.modular.element2, rarity: sprite.modular.card ? 'lendario' : 'comum' };
      }
      if (look && !PET_MODELS[look.model]?.idades) look = null;
      looks.set(sprite, look);
    }
    return look;
  }
  const keyOf = look => { let key = keysOf.get(look); if (!key) keysOf.set(look, key = JSON.stringify(look)); return key; };

  // -- a pintura: uma folha por espécie, com as idades lado a lado e, em cada uma, as camadas empilhadas
  function sheet(model) {
    let entry = sheets.get(model);
    if (entry && !(entry.failed && performance.now() > entry.retry)) return entry.ages || null;
    entry = { }; sheets.set(model, entry);
    const im = new Image();
    im.onload = () => {
      const cv = canvas(im.width, im.height), c = cv.getContext('2d', { willReadFrequently: true });
      c.drawImage(im, 0, 0);
      // Se a proteção do navegador altera ou bloqueia os pixels, recorta a pintura atual sem ler o mapa dos ossos.
      const stills = () => {
        entry.ages = Object.fromEntries(Object.entries(PET_MODELS[model].idades).map(([stage, F]) => [stage, { F, im }]));
        wakePainters();
      };
      const ages = {};
      for (const [stage, F] of Object.entries(PET_MODELS[model].idades)) {
        const { w, h } = F, n = w * h, read = row => new Uint32Array(c.getImageData(F.q[0], F.q[1] + row * h, w, h).data.buffer);
        let front, map, back, under;
        try { map = read(1); front = read(0); back = read(2); under = read(3); }
        catch (err) { if (err.name === 'SecurityError') return stills(); throw err; }
        if ((map[0] & 0xffffff) !== 0x181008) return stills();
        const one = new Uint8Array(n), two = new Uint8Array(n), k = new Uint8Array(n), below = new Uint8Array(n);
        for (let i = 0; i < n; i++) { one[i] = ((map[i] & 255) >> 3) - 1; two[i] = ((map[i] >> 8 & 255) >> 3) - 1; k[i] = map[i] >> 16 & 255; below[i] = ((under[i] & 255) >> 3) - 1; }
        const skins = front.filter(c => c >>> 24);
        ages[stage] = { F, front, back, one, two, k, below, grey: skins.filter(dull).length > skins.length * .5 };
      }
      entry.ages = ages;
      wakePainters();
    };
    im.onerror = () => { entry.failed = true; entry.retry = performance.now() + 5000; };
    im.src = PET_MODELS[model].src;
    return null;
  }
  function wakePainters() {
    if (wake) return;
    wake = requestAnimationFrame(() => {
      wake = 0;
      const pending = [...repaints];
      repaints.clear();
      for (const [cv, repaint] of pending) if (cv.isConnected) repaint();
      if (calmMotion() && document.querySelector('#pet-scene')) requestAnimationFrame(petDraw);
    });
  }

  // -- a pele dele: a pintura da espécie com o que é só dele por cima
  const ramp = (colors, v) => { const t = clamp(v, 0, .999) * (colors.length - 1), i = Math.floor(t); return blend(colors[i], colors[i + 1], t - i); };
  const inks = Object.fromEntries([...Object.entries(DYE), ...Object.entries(SCARF)].map(([k, list]) => [k, list.map(hex)]));
  petWhole.wake = wakePainters;
  function shift(c, [dh, ds, dl]) {  // gira o tom e mexe na cor e na luz, de leve
    const r = (c & 255) / 255, g = (c >> 8 & 255) / 255, b = (c >> 16 & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn, l = (mx + mn) / 2;
    if (d < .02) return shade(c, 1 + dl);
    let h = mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    h = (h / 6 + dh / 360 + 1) % 1;
    const s = clamp(d / (1 - Math.abs(2 * l - 1) + 1e-6) * (1 + ds), 0, 1), L = clamp(l * (1 + dl), 0, 1), q = L < .5 ? L * (1 + s) : L + s - L * s, p = 2 * L - q;
    const f = t => { t = (t + 1) % 1; return Math.round(255 * (t < 1 / 6 ? p + (q - p) * 6 * t : t < .5 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p)); };
    return (255 << 24 | f(h - 1 / 3) << 16 | f(h) << 8 | f(h + 1 / 3)) >>> 0;
  }
  // O brilhante gira o tom do corpo. Quem é quase todo cinza ou branco não tem tom para girar: ele fica dourado
  const GOLD = ['#4e2f12', '#a86a20', '#e0a638', '#f8d870', '#fff6cc'].map(hex);
  const dull = c => { const mx = Math.max(c & 255, c >> 8 & 255, c >> 16 & 255), mn = Math.min(c & 255, c >> 8 & 255, c >> 16 & 255); return mx - mn < mx * .2; };
  function tips(bones) {  // as pontas que mostram a afinidade: a cauda e as orelhas (ou a crista); quem não tem usa as mãos
    const chain = bones.map((b, i) => ({ b, i })), tail = chain.filter(o => /^tail/.test(o.b.name)), ears = chain.filter(o => /^(ear|crest|fin)/.test(o.b.name)), arms = chain.filter(o => /^arm/.test(o.b.name));
    const out = new Map();
    tail.forEach((o, n) => out.set(o.i, [n / tail.length, 1 / tail.length, .52]));
    ears.forEach(o => out.set(o.i, [0, 1, .5]));
    if (!tail.length || !ears.length) arms.forEach(o => out.set(o.i, [0, 1, .66]));
    if (!out.size) chain.filter(o => /^leg/.test(o.b.name)).forEach(o => out.set(o.i, [0, 1, .66]));
    chain.filter(o => o.b.name === 'gem').forEach(o => out.set(o.i, [1, 0, 0]));  // a gema do Jougofix acende inteira
    return out;
  }
  const patch = (F, side) => { const o = F.olhos[side ? 1 : 0] || F.olhos[0]; return o && ((x, y) => ((x - o[0]) / (o[2] * .5 + 2.6)) ** 2 + ((y - o[1]) / (o[3] * .5 + 2.6)) ** 2 < 1); };
  const glass = c => (c >> 16 & 255) > (c & 255) + 16;
  const water = c => (c >> 16 & 255) > 190 && (c >> 16 & 255) - (c & 255) > 60 && (c >> 16 & 255) >= (c >> 8 & 255);
  function dress(age, look, bones, ink, which, dither = .05) {  // `which`: o osso de cada pixel. `dither`: o xadrez onde a tinta da afinidade começa; na pintura inteira ele viraria chuvisco
    const { w, h } = age.F, scarf = new Set(bones.map((b, i) => /^(knot|scarf)/.test(b.name) ? i : -1).filter(i => i >= 0));
    const out = ink.slice(), n = w * h, dye = DYE[look.element2] && inks[look.element2], where = dye && tips(bones), cloth = inks[look.rarity] || inks.comum, gild = look.shiny && age.grey;
    const spot = look.quirks?.patch && patch(age.F, look.quirks.side), face = new Set([0, bones.findIndex(b => b.name === 'head')]);
    for (let i = 0; i < n; i++) {
      const c = ink[i];
      if (!(c >>> 24)) continue;
      const at = which[i], v = LUM(c) / 255;
      if (scarf.has(at)) { if (look.rarity && look.rarity !== 'comum') out[i] = ramp(cloth, (v - .3) / .66); continue; }
      let d = gild && dull(c) ? ramp(GOLD, v * 1.06) : look.tone ? shift(c, look.tone) : c;
      if (spot && face.has(at) && spot(i % w + .5, Math.floor(i / w) + .5)) d = v > .34 ? shade(blend(d, 0xff3a5a96, .22), .72) : blend(d, 0xffd8e6f4, .5);  // a mancha num olho: escura no pelo claro, clara no escuro
      const tip = where?.get(at);
      if (tip) {
        const { a, b } = bones[at], x = i % w + .5, y = Math.floor(i / w) + .5, l2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 || 1;
        const t = tip[0] + tip[1] * clamp(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / l2, 0, 1), edge = tip[2] + ((x + y | 0) & 1 ? dither : -dither);
        const melt = dither ? +(t > edge) : bones[at].name === 'gem' ? 1 : clamp((t - edge) / .3 + .5, 0, 1);  // na pintura inteira a tinta entra aos poucos
        if (melt && !(look.model === 'anfibio-mare' && water(c)) && (bones[at].name !== 'gem' || glass(c))) d = melt === 1 ? ramp(dye, clamp(v * 1.05, .06, 1)) : blend(d, ramp(dye, clamp(v * 1.05, .06, 1)), melt);  // a água da cuia continua azul em qualquer afinidade
      }
      out[i] = d;
    }
    return out;
  }
  // O emblema do elemento flutua atrás da cabeça do lendário (22/12/2026, decisão do dono), no vão que o corpo menos cobre
  let emblems = null;
  function emblem(look) {
    const pack = PET_PACKS.emblemas, side = Math.max(...pack.lados), j = clamp(STAGES.indexOf(look.stage), 0, pack.lados.length - 1);
    if (!emblems) { emblems = new Image(); emblems.onload = wakePainters; emblems.src = pack.src; }
    return emblems.naturalWidth ? [Math.max(0, pack.ordem.indexOf(PET_MODELS[look.model].elemento)) * side, j * side, pack.lados[j]] : null;
  }
  const kindOf = (model, stage) => { const { corpo, idades } = PET_MODELS[model]; return idades[stage]?.corpo || corpo; };  // o jeito de se mexer: o filhote do Rabo-de-Cuia ainda é um girino
  // Onde a barriga termina, no meio do corpo: é até ali que ele desce para deitar
  function bellyOf(age, bones) {
    const { w, h } = age.F, low = [];
    for (let x = 0; x < w; x++) for (let y = h - 1; y >= 0; y--) if (age.front[y * w + x] >>> 24 && bones[age.one[y * w + x]]?.name === 'body') { low.push(y); break; }
    if (!low.length) return null;
    const mid = low.slice(low.length >> 2, Math.max((low.length >> 2) + 1, low.length - (low.length >> 2))).sort((a, b) => a - b);
    return mid[mid.length >> 1];
  }
  function headBox(age, head) {
    const { w, h } = age.F, box = { x0: w, y0: h, x1: 0, y1: 0 };
    for (let i = 0; i < w * h; i++) if (age.front[i] >>> 24 && age.one[i] === head) { const x = i % w, y = i / w | 0; box.x0 = Math.min(box.x0, x); box.x1 = Math.max(box.x1, x); box.y0 = Math.min(box.y0, y); box.y1 = Math.max(box.y1, y); }
    return box;
  }
  function haloOf(age, head, stage) {
    const { w, h, caixa } = age.F, r = PET_PACKS.emblemas.lados[clamp(STAGES.indexOf(stage), 0, 2)] / 2, { x0, y0, x1, y1 } = headBox(age, head);
    let best = null, low = Infinity;
    for (let turn = 105; turn <= 195; turn += 10) for (const gap of [0, 3, 6]) {
      const t = turn * Math.PI / 180, cx = (x0 + x1) / 2 + Math.cos(t) * ((x1 - x0) / 2 + r * .7 + gap), cy = (y0 + y1) / 2 - Math.sin(t) * ((y1 - y0) / 2 + r * .7 + gap);
      let under = 0, all = 0;
      for (let y = -r; y < r; y++) for (let x = -r; x < r; x++) if (x * x + y * y < r * r) { all++; const px = Math.round(cx + x), py = Math.round(cy + y); if (px >= 0 && py >= 0 && px < w && py < h && age.front[py * w + px] >>> 24) under++; }
      const cost = under / all * 3 + gap * .05 + Math.max(0, caixa[1] - 4 - cy + r) * .08;
      if (cost < low) { low = cost; best = [cx, cy]; }
    }
    return best;
  }
  const lunar = new Map();  // o emblema da ficha, com a diagonal alisada: grande na tela, o de pixel destoava da pintura
  function smooth(ctx, [sx, sy, n], [hx, hy], x, y) {
    const key = `${sx}|${sy}`, bob = calmMotion() ? 0 : Math.sin(performance.now() / 420) * 1.2;
    let cv = lunar.get(key);
    if (!cv) {
      const one = canvas(n, n), c = one.getContext('2d', { willReadFrequently: true }); c.drawImage(emblems, sx, sy, n, n, 0, 0, n, n);
      let ink = new Uint32Array(c.getImageData(0, 0, n, n).data.buffer), side = n;
      for (let i = 0; i < 3; i++) { ink = epx(side, side, ink); side *= 2; }
      cv = canvas(side, side); cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(ink.buffer), side, side), 0, 0); lunar.set(key, cv);
    }
    ctx.save(); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(cv, hx - n / 2 + x, hy - n / 2 + bob + y, n, n); ctx.restore();
  }
  function drawEmblem(ctx, kit, fr, x, y, flip, unit) {  // `x, y` é o pé dele; `unit`, os pixels da pintura por unidade do desenho
    const at = kit.halo && emblem(kit.look);
    if (!at) return;
    if (unit === 1) { smooth(ctx, at, fr.anchors.halo, x, y); return; }
    const [sx, sy, n] = at, bob = calmMotion() ? 0 : Math.round(Math.sin(performance.now() / 420) * 1.5), [hx, hy] = fr.anchors.halo;
    ctx.drawImage(emblems, sx, sy, n, n, Math.round((flip ? -hx : hx) - n / 2) / unit + x, Math.round(hy - n / 2 + bob) / unit + y, n / unit, n / unit);
  }
  // A forma que ele tomou mexe na proporção do corpo: o osso da peça cresce, e a pintura acompanha. Quem não tem a peça mostra a
  // forma em outra: a pata grossa ou o pescoço forte no lugar do braço, a ponta comprida do laço no lugar da cauda
  const SHAPES = {
    vida: () => ({ body: [1.07, 1.1] }), inteligencia: () => ({ head: [1.09, 1.09] }), defesa: () => ({ body: [1.05, 1.06], knot: [1.12, 1.12] }),
    forca: has => has('arm') ? { arm: [1.1, 1.26], leg: [1, 1.18] } : has('neck') ? { neck: [1, 1.18] } : { leg: [1, 1.34] },
    destreza: has => has('tail') ? { tail1: [1.16, .96], leg: [1, .9] } : { scarf: [1.75, 1.1], leg: [1, .88] },
    velocidade: has => has('ear') || has('crest') ? { ear: [1.18, 1.04], crest: [1.2, 1.04], fin: [1.14, 1.04], arm: [1.08, 1] } : { body: [1.06, .97], leg: [1, 1.12] },
  };
  function renew() {  // a peça da forma rara chegou: quem se desperta é montado de novo, agora com ela
    for (const [key, kit] of kits) if (kit.look.rare) kits.delete(key);
    for (const key of frames.keys()) if (key.includes('"rare"')) frames.delete(key);
    wakePainters();
  }
  function stillKit(age, look) {
    const { F, im } = age, { w, h, pe, caixa, olhos } = F, cv = canvas(w, h);
    const pen = cv.getContext('2d'), colors = [petFaces.paint(look.iris || F.iris || '#5a8a3a')];
    if (look.quirks?.odd) colors.push(petFaces.paint(look.quirks.odd));
    pen.drawImage(im, ...F.q, w, h, 0, 0, w, h);
    petFaces.eyes(null, olhos, petFaces.fit(olhos), [1, 0, 0, 1, 0, 0], 0, 0, null, colors, F.olhar, [0, 0], null, -1, pen);
    const offset = ([x, y]) => [x - pe[0], y - pe[1]], mouth = offset(F.bico || F.boca || olhos[0]);
    const eyes = offset(olhos[0]), half = (caixa[2] - caixa[0]) / 2;
    const still = { cv, x: -pe[0], y: -pe[1], dx: 0, lift: 0, band: [half / U, olhos[0][3] / (2 * U)],
      anchors: { eyes, mouth, contact: mouth, handRight: mouth, handLeft: mouth, crest: [0, caixa[1] - pe[1]] } };
    return { still, kin: { half } };
  }
  function kitOf(look) {
    const key = keyOf(look);
    let kit = kits.get(key);
    if (kit) { kits.delete(key); kits.set(key, kit); return kit; }
    const ages = sheet(look.model);
    if (!ages) return null;
    const stage = ages[look.stage] ? look.stage : STAGES.slice(0, STAGES.indexOf(look.stage) + 1).reverse().find(s => ages[s]) || Object.keys(ages)[0], age = ages[stage], F = age.F, { w, h } = F;
    if (age.im) {
      kit = stillKit(age, look);
      kits.set(key, kit);
      if (kits.size > 64) kits.delete(kits.keys().next().value);
      return kit;
    }
    const bones = F.ossos.map(([name, from, ax, ay, bx, by, z]) => ({ name, from, a: [ax, ay], b: [bx, by], z })), Z = bones.map(b => b.z), n = w * h;
    const z = new Float32Array(n), zb = new Float32Array(n);
    for (let i = 0; i < n; i++) { z[i] = Z[age.one[i]] || 0; zb[i] = (Z[age.below[i]] || 0) - .5; }
    const kind = kindOf(look.model, stage), rare = look.rare && petRares.build(look, kind, age, bones, renew);
    const skinned = dress(age, look, bones, age.front, age.one), front = look.rare === 'magma' ? petRares.cracks(age, skinned, bones) : skinned, back = dress(age, look, bones, age.back, age.below), under = { ink: back, one: age.below, two: null, k: null, z: zb };
    const kin = petMoves.body(kind, bones, F.pe, F.caixa || [2, 2, w - 2, F.pe[1]], bellyOf(age, bones));
    const shape = {};
    const grow = (part, sx, sy) => { for (const b of bones) if (b.name.startsWith(part)) { const to = shape[b.name] ||= [1, 1]; to[0] *= sx; to[1] *= sy; } }, has = part => bones.some(b => b.name.startsWith(part));
    for (const f of look.forms || []) for (const [part, by] of Object.entries(SHAPES[f]?.(has) || {})) grow(part, ...by);
    if (look.marks?.fat) grow('body', 1.08, 1.1);
    if (look.marks?.thin) grow('body', .95, .92);
    // a orelha caída: quem não tem as duas (o topete do Taku, a folha na cabeça da Capivara) tem a pálpebra caída
    const ear = has('earf') && has('earn') && look.model !== 'quadrupede-mare' && bones.find(b => b.name === (look.quirks?.side ? 'earf' : 'earn'));
    const at = name => bones.findIndex(b => b.name === name), head = Math.max(0, at('head'));
    const first = bones.length;
    if (rare) { bones.push(...rare.bones); Z.push(...rare.bones.map(b => b.z)); }
    kit = { key, look, F, age, stage, back, rare, dress, cracked: look.rare === 'magma' ? front : null, medal: MEDAL[look.marks?.medal], bones, first, eyes: petFaces.fit(F.olhos), droop: ear && (ear.b[0] > ear.a[0] ? .7 : -.7), Z, kin, kind, shape, head, knot: at('knot'), heads: new Set([head + 1, 1, 0]), limb: bones.map(b => /^(arm|scarf|punho)/.test(b.name)), solid: [false, ...bones.map((b, i) => i < first && !/^(tail|scarf|knot|ear|crest)/.test(b.name))], skin: skin(w, h, [...rare?.layers || [], under, { ink: front, one: age.one, two: age.two, k: age.k, z }]), ink: hex(F.tinta), gaze: ['selvagem', 'disciplinado'].includes(look.style) ? 'firme' : F.olhar || 'aberta', eye: [petFaces.paint(look.iris || F.iris || '#5a8a3a')] };
    if (look.quirks?.odd) { const odd = petFaces.paint(look.quirks.odd); if (F.olhos[1]) kit.eye.push(odd); else kit.eye[0].light = odd.iris; }  // de perfil só se vê um olho: ele tem as duas cores
    if (look.quirks?.droop && !ear) kit.lazy = look.quirks.side && F.olhos[1] ? 1 : 0;
    const skull = age.one.includes(head) ? head : 0, bare = (x, y) => { const i = y * w + x; return age.front[i] >>> 24 && age.one[i] === skull && F.olhos.every(o => Math.abs(x + .5 - o[0]) > o[2] * .5 + 1.4 || Math.abs(y + .5 - o[1]) > o[3] * .5 + 1.4); };
    // A cor da pele do rosto, medida embaixo do olho de perto. O capuz, a tiara e a franja são da cabeça, mas não são pele: marca nenhuma pousa neles
    const [ex, ey, ew, eh] = F.olhos[0] || [w / 2, h / 2, 4, 4], tones = [];
    for (let y = Math.round(ey + eh * .5 + 1); y < ey + eh * 1.3 + 2; y++) for (let x = Math.round(ex - ew * .5); x < ex + ew * .7; x++) if (bare(x, y)) tones.push(age.front[y * w + x]);
    const tone = tones.sort((a, b) => LUM(a) - LUM(b))[tones.length >> 1], like = c => tone == null || Math.hypot((c & 255) - (tone & 255), (c >> 8 & 255) - (tone >> 8 & 255), (c >> 16 & 255) - (tone >> 16 & 255)) < 82;
    const hide = (x, y) => bare(x, y) && like(age.front[y * w + x]), inner = (x, y) => hide(x, y) && bare(x - 1, y) && bare(x + 1, y) && bare(x, y - 1) && bare(x, y + 1), cloth = (x, y) => x >= 0 && x < w && /^(knot|scarf)/.test(bones[age.one[y * w + x]]?.name) && age.front[y * w + x] >>> 24;
    if (look.marks?.scar) kit.scars = petFaces.marks(look.marks.scar, F.olhos[0], bare, inner);
    if (stage === 'veterano') kit.brows = petFaces.browsAt(F.olhos, hide);
    if (kit.knot >= 0) kit.pin = petFaces.pin(bones[kit.knot].b, cloth);
    if (look.style === 'mimado' || look.stage === 'filhote') kit.cheeks = petFaces.cheeks(F.olhos, bare);
    const hung = F.riso && (look.quirks?.tooth || look.style === 'selvagem') && petFaces.toothy(F.riso, look.quirks?.side, bare);
    if (F.riso) kit.smile = hung || F.riso;
    if (F.boca && (look.quirks?.tooth || look.style === 'selvagem')) kit.fang = petFaces.fang(F.boca, look.quirks?.side, bare);
    if (look.rare === 'orbes') { const { x0, y0, x1, y1 } = headBox(age, head); kit.orbit = [(x0 + x1) / 2, Math.min(y0 + (y1 - y0) * .16, ...F.olhos.map(o => o[1] - o[3] / 2 - 10))];  // a volta passa acima dos olhos
      kit.girth = (x1 - x0) / 2; }
    if (look.rarity === 'lendario') { kit.halo = haloOf(age, head, stage); emblem(look); }  // já pede a folha dos emblemas
    const face = headBox(age, head), B = F.caixa || [2, 2, w - 2, F.pe[1]], brow = Math.min(...F.olhos.map(o => o[1] - o[3] / 2));
    kit.crown = [mix(face.x0, face.x1, .45), Math.max(face.y0, brow - (F.pe[1] - B[1]) * .2)];  // onde a mão faz carinho: em cima dos olhos, sem contar o topete nem as antenas
    kit.belly = [mix(B[0], B[2], .62), mix(B[1], F.pe[1], .7)];
    kits.set(key, kit);
    if (kits.size > 64) kits.delete(kits.keys().next().value);
    return kit;
  }

  // O chão de quem caiu: até onde desce o que é firme (o corpo e a cabeça), e a grossura do que é mole e deita em cima dele
  function bedOf(kit, pose) {
    const { bones, F, skin: S } = kit, list = solve(bones, pose, F.pe);
    if (!kit.limp) {
      const thick = kit.limp = bones.map((b, i) => i < kit.first && /^(tail|ear|crest|fin|scarf|arm|leg)/.test(b.name) ? .5 : 0);
      for (let i = 0; i < S.n; i += 4) { const j = S.one[i], b = thick[j] && bones[j]; if (b) { const u = b.b[0] - b.a[0], v = b.b[1] - b.a[1]; thick[j] = Math.max(thick[j], Math.abs((S.x[i] - b.a[0]) * v - (S.y[i] - b.a[1]) * u) / (Math.hypot(u, v) || 1) * .6); } }
    }
    let floor = -Infinity;
    for (let i = 0; i < S.n; i += 4) { const j = S.one[i], m = list[j]; if (kit.solid[j + 1] && !kit.limp[j]) floor = Math.max(floor, m[1] * S.x[i] + m[3] * S.y[i] + m[5]); }
    return { floor, limp: kit.limp };
  }

  // -- um quadro pronto, guardado: a pose, a cara e a linha de fora
  function frameOf(kit, act, k, { gaze = [0, 0], gold = false, glow = null, mood = null } = {}) {
    if (kit.still) return kit.still;
    const key = `${kit.key}|${act}|${k}|${gaze}|${gold ? 1 : 0}|${glow || ''}|${mood || ''}`;
    let fr = frames.get(key);
    if (fr) { frames.delete(key); frames.set(key, fr); return fr; }
    const { F, bones } = kit, ox = Math.round(PX - F.pe[0]), oy = Math.round(PY - F.pe[1]), P = petMoves.pose(kit.kin, act, k);
    for (const [name, [sx, sy]] of Object.entries(kit.shape)) { const p = P.pose[name] ||= {}; p.sx = (p.sx ?? 1) * sx; p.sy = (p.sy ?? 1) * sy; }
    if (kit.look.quirks?.droop && kit.droop) { const ear = P.pose[kit.look.quirks.side ? 'earf' : 'earn']; if (ear) ear.rot += kit.droop; }
    if (bones.length > kit.first) { const A = petMoves.find(kit.kind, act); petRares.pose(P.pose, bones, kit.first, k / A.n, A.hit == null ? null : A.hit / A.n, P.dx); }
    const list = solve(bones, P.pose, F.pe, P.lie === 2 ? bedOf(kit, P.pose) : P.fall ? { ...bedOf(kit, P.pose), floor: F.pe[1] } : null);
    let px = fold(mend(splat(kit.skin, list, ox, oy)), kit.Z, kit.limb);
    const m = list[kit.head];
    petFaces.eyes(px, F.olhos, kit.eyes, m, ox, oy, kit.heads, kit.eye, mood || (P.eyes === 'aberta' ? kit.gaze : P.eyes), [gaze[0] + P.look, gaze[1]], F.aro && hex(F.aro), kit.lazy);
    if (kit.look.rare === 'terceiro_olho') petRares.third(px, F.olhos, m, ox, oy, kit.heads);
    if (kit.brows) petFaces.brows(px, kit.brows, m, ox, oy, kit.heads);
    if (kit.cheeks) petFaces.blush(px, kit.cheeks, m, ox, oy, kit.heads);
    if (F.riso && !P.mouth) petFaces.smile(px, kit.smile, m, ox, oy, kit.heads);
    if (kit.fang && !P.mouth && kit.smile === F.riso) petFaces.tooth(px, kit.fang, m, ox, oy, kit.heads);
    if (kit.scars) petFaces.scars(px, kit.scars, m, ox, oy, kit.heads);
    if (P.mouth && F.boca) petFaces.mouth(px, apply(m, ...F.boca), ox, oy, kit.heads, F.olhos[0][3] * 1.22);
    if (kit.look.stage === 'veterano' && !kit.look.marks?.medal && kit.knot >= 0) petFaces.brooch(px, apply(list[kit.knot], ...kit.pin), ox, oy);
    if (kit.look.marks?.medal && kit.knot >= 0) petFaces.medal(px, apply(list[kit.knot], ...bones[kit.knot].a), ox, oy, MEDAL[kit.look.marks.medal]);
    line(px, kit.ink);
    if (P.flash) for (let i = 0; i < px.length; i++) if (px[i]) px[i] = blend(px[i], 0xffffffff, .62);
    if (P.glow && glow) ring(px, hex(glow));
    soft(px);
    let x0 = W, y0 = H, x1 = 0, y1 = 0;
    for (let i = 0; i < px.length; i++) if (px[i]) { const x = i % W, y = i / W | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    if (x1 < x0) { x0 = y0 = 0; x1 = y1 = 1; }
    let floor = 0;  // deitado ou rolando, quem encosta no chão é o que ficou embaixo: o corpo, não a ponta da cauda nem o laço
    if (P.lie) for (let i = px.length - 1; i >= 0; i--) if (kit.solid[own[i]]) { floor = PY - 1 - (i / W | 0); break; }
    const settle = P.lie === 2 ? floor : Math.min(0, floor);
    let bed = null;  // a sombra de quem está caído ou rolando fica embaixo do corpo, não dos pés
    if (P.lie) { let a = W, b = 0; for (let i = 0; i < px.length; i++) if (kit.solid[own[i]]) { const x = i % W; if (x < a) a = x; if (x > b) b = x; } bed = [(a + b + 1) / 2 - PX, (b - a) / 2]; }
    const w = x1 - x0 + 1, h = y1 - y0 + 1, cv = canvas(w, h), c = cv.getContext('2d'), d = c.createImageData(w, h), data = new Uint32Array(d.data.buffer);
    for (let y = 0; y < h; y++) data.set(px.subarray((y + y0) * W + x0, (y + y0) * W + x0 + w), y * w);
    c.putImageData(d, 0, 0);
    const spot = (at, p) => { const q = apply(at, ...p); return [q[0] - F.pe[0], q[1] - F.pe[1] + settle]; }, bone = name => { const i = bones.findIndex(b => b.name === name); return i < 0 ? null : spot(list[i], bones[i].b); };
    const mouth = spot(m, F.bico || F.boca || bones[kit.head].b), ex0 = Math.min(...F.olhos.map(o => o[0] - o[2] / 2)), ex1 = Math.max(...F.olhos.map(o => o[0] + o[2] / 2));
    const left = x0 - PX, high = y0 - PY + settle;
    fr = { cv, act, bed, list, ring: P.glow && glow,  face: { mood: mood || (P.eyes === 'aberta' ? kit.gaze : P.eyes), open: !!P.mouth, gaze: [gaze[0] + P.look, gaze[1]], flash: P.flash, drop: settle }, x: left, y: high, dx: P.dx, lift: P.lift, quake: P.quake, band: [(ex1 - ex0) / 2 / U, Math.max(...F.olhos.map(o => o[3])) / 2 / U], anchors: { mouth, contact: mouth, eyes: spot(m, [(ex0 + ex1) / 2, F.olhos.reduce((s, o) => s + o[1], 0) / F.olhos.length]), crest: [spot(m, bones[kit.head].b)[0], high], crown: spot(m, kit.crown), belly: spot(list[0], kit.belly), head: spot(m, bones[kit.head].a), handRight: bone('armf') || bone('armn') || mouth, handLeft: bone('armn') || mouth,
      shoulderLeft: [left + w * .22, high + h * .3], shoulderRight: [left + w * .8, high + h * .24], back: spot(list[0], bones[0].a), halo: kit.halo && spot(m, kit.halo), orbit: kit.orbit && spot(m, kit.orbit) } };
    if (gold) {  // a silhueta em ouro do campeão da Arena, um fio para cada lado
      fr.gold = tinted(cv, gold);
    }
    frames.set(key, fr);
    if (frames.size > 700) frames.delete(frames.keys().next().value);
    return fr;
  }

  function tinted(cv, color) {  // a silhueta numa cor só, para o contorno do campeão e o brilho do golpe
    const s = canvas(cv.width, cv.height), g = s.getContext('2d'); g.drawImage(cv, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = color; g.fillRect(0, 0, s.width, s.height); return s;
  }
  // O mesmo quadro com a pintura inteira, `D` pixels da tela por pixel da cena. Enquanto ela não chega, ou sem placa de vídeo, nada
  const whole = new Map(), FINE = 2;  // `FINE`: na cena, quantos pixels dele cabem em um do chão
  let held = 0;  // os pixels guardados: um quadro da ficha pesa como dezenas da cena
  const weigh = f => f.cv.width * f.cv.height;
  function paintedOf(kit, fr, D, scene, gold) {
    if (!fr.list) return null;
    let own = whole.get(fr);
    if (own?.fine === D) { whole.delete(fr); whole.set(fr, own); return own; }
    const made = petWhole.render(kit, fr.list, fr.face, D, scene);
    if (!made) return null;
    if (own) held -= weigh(own);
    whole.set(fr, own = { ...fr, ...made }); held += weigh(own);
    if (gold) own.gold = tinted(own.cv, gold);
    if (scene && fr.ring) own.ring = tinted(own.cv, fr.ring);
    while (held > 12e6 && whole.size > 1) { const [old, f] = whole.entries().next().value; whole.delete(old); held -= weigh(f); }
    return own;
  }

  // -- o tempo de cada ação. Parado, de vez em quando ele faz alguma coisa (olha em volta, coça, boceja), cada um no seu momento
  const HABITS = ['look', 'sniff', 'look', 'scratch', 'shake', 'look', 'yawn', 'stretch'];
  const alias = pose => pose === 'blink' ? 'idle' : pose;
  function beat(kind, pose, elapsed, who) {
    let act = alias(pose), t = Math.max(0, elapsed);
    if (pose === 'idle' && who != null) {
      const span = 5200 + hash(`${who}`) % 5200, turn = Math.floor(t / span), next = HABITS[hash(`${who}:${turn}`) % HABITS.length], len = petMoves.find(kind, next).n * petMoves.find(kind, next).ms;
      if (turn && t % span > span - len) { act = next; t = t % span - span + len; }
    }
    const A = petMoves.find(kind, act), step = Math.floor(t / A.ms);
    return [act, calmMotion() ? (A.loop ? 0 : A.hit ?? A.n - 1) : A.loop ? step % A.n : Math.min(step, A.n - 1)];
  }
  function frame(sprite, pose, elapsed, opts = {}) {
    const look = lookOf(sprite), kit = look && kitOf(look);
    if (!kit) return null;
    if (kit.still) return kit.still;
    const [act, k] = beat(kit.kind, pose, elapsed, opts.who);
    const glow = opts.glow || DYE[PET_MODELS[look.model].elemento]?.[2] || '#fff6d0';
    const fr = frameOf(kit, act, k, { gaze: opts.gaze || [0, 0], gold: opts.gold, glow, mood: pose === 'blink' ? 'dorme' : opts.mood });
    if (!opts.scene) return opts.whole && paintedOf(kit, fr, opts.whole) || fr;
    shown.set(sprite, fr);
    return opts.whole && paintedOf(kit, fr, opts.whole, true, opts.gold) || fr;
  }

  // O bote vai no rumo do alvo e para na frente dele: `aim` é [para o lado, para baixo, meia largura do alvo], do pé dele ao do
  // alvo, em unidades da cena. Quem está longe solta o golpe e volta. Sem alvo, fica o avanço da pose. Devolve a correção da posição
  function painted(sprite) {  // já está pintado para a cena? Para os roteiros de conferência não fotografarem antes
    const look = lookOf(sprite), kit = look && kitOf(look);
    return !look || !!kit && (!!kit.still || !kit.F.pintura || !petWhole.works() || !!frame(sprite, 'idle', 0, { scene: true, whole: FINE }).fine);
  }
  function slide(sprite, fr, aim, flip) {
    if (!aim || !fr.dx) return [0, 0];
    const kit = kitOf(lookOf(sprite)), act = fr.act, full = (kit.lunges ||= {})[act] ??= Math.max(1, ...Array.from({ length: petMoves.find(kit.kind, act).n }, (_, k) => petMoves.pose(kit.kin, act, k).dx)) / U;
    const far = Math.hypot(aim[0], aim[1]) || 1, room = clamp(far - kit.kin.half / U * .62 - (aim[2] ?? 7), 2, full * 1.2) / far, k = fr.dx / U / full, grid = v => Math.round(v * U) / U;
    return k > 0 ? [grid(k * aim[0] * room - (flip ? -1 : 1) * fr.dx / U), grid(k * aim[1] * room)] : [0, 0];  // a preparação recua o de sempre; só o avanço muda
  }
  // Desenha com o pé no meio de baixo da caixa de 24 unidades que começa em (x, y), como as outras peças da cena
  function draw(ctx, sprite, pose, elapsed, x, y, flip, { rows = 0, trophy, repaint, who, gaze, mood, aim } = {}) {
    // Na cena ele tem quatro pixels por unidade, o dobro do chão (o dono, 29/12/2026). A tela que não os tem fica com a pele de dois
    const dens = petSceneDensity(ctx.canvas), fr = frame(sprite, pose, elapsed, { scene: true, whole: dens >= 2 * FINE ? FINE : 0, gold: trophy?.color, who, gaze: gaze && [flip ? -gaze[0] : gaze[0], gaze[1]], mood });
    if (!fr) {
      if (repaint) repaints.set(ctx.canvas, repaint);
      return false;
    }
    if (repaint && !fr.fine && dens >= 2 * FINE) repaints.set(ctx.canvas, repaint);  // a pintura fina está a caminho
    const [mx, my] = slide(sprite, fr, aim, flip);
    x = Math.round(x) + mx; y = Math.round(y) + my;
    stood.set(sprite, [fr, x + PET_S / 2, y + PET_S, flip]);
    const S = fr.fine || 1, src = U * S, left = fr.x / U, top = fr.y / U, w = fr.cv.width / src, full = fr.cv.height / src, h = rows ? clamp(rows - PET_S - top, 0, full) : full;
    if (!h) return true;
    ctx.save(); ctx.imageSmoothingEnabled = false;
    const kit = kitOf(lookOf(sprite)), orbs = near => { if (!rows && kit.orbit) petRares.orbs(ctx, fr.anchors.orbit, kit.girth, x + PET_S / 2, y + PET_S, flip, U, near); };
    if (!rows) drawEmblem(ctx, kit, fr, x + PET_S / 2, y + PET_S, flip, U);
    orbs(false);
    ctx.save(); ctx.translate(x + PET_S / 2, y + PET_S);
    if (flip) ctx.scale(-1, 1);
    ctx.imageSmoothingEnabled = S > 1 && dens % src > 0;  // três pixels da tela para cada dois dele: o do meio é a mistura dos dois, e nenhum sai mais gordo que o outro
    const put = (cv, dx = 0, dy = 0) => ctx.drawImage(cv, 0, 0, cv.width, h * src, left + dx, top + dy, w, h);
    if (fr.ring) for (const d of [-.5, .5]) { if (fr.fine) { put(fr.ring, d); put(fr.ring, 0, d); } }
    if (trophy && fr.gold) {
      ctx.save(); ctx.globalAlpha *= trophy.alpha;
      for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) put(fr.gold, dx, dy);
      ctx.restore();
    }
    put(fr.cv);
    ctx.restore();
    orbs(true);
    ctx.restore();
    return true;
  }
  function top(sprite) {  // a linha do alto da cabeça na caixa de 24, parado; o que fica em volta (a vida, o balão, o halo) se apoia nela
    const look = lookOf(sprite), ages = look && PET_MODELS[look.model].idades, F = ages && (ages[look.stage] || Object.values(ages)[0]);
    return F ? PET_S - Math.round((F.pe[1] - F.caixa[1]) / U) : null;
  }
  // A sombra acompanha o corpo: anda com o bote e encolhe quando ele sai do chão
  function shadow(sprite, pose = 'idle', elapsed = 0, flip = false, { who, aim } = {}) {
    const look = lookOf(sprite), kit = look && kitOf(look), fr = kit && frame(sprite, pose, elapsed, { who });
    if (!fr) return null;
    const lift = fr.lift / U, [mx, my] = slide(sprite, fr, aim, flip);
    const wide = fr.bed && fr.lift < 1 ? Math.max(kit.kin.half, fr.bed[1]) : kit.kin.half;
    return { dx: (flip ? -1 : 1) * (fr.bed ? fr.bed[0] : fr.dx) / U + mx, dy: my, r: Math.max(3, Math.round((wide * .3 + 2.5 - lift * .22) * 2) / 2), alpha: clamp(1 - lift * .035, .45, 1) };
  }

  // -- o golpe: o quadro da batida cai no segundo em que o tiro sai da simulação
  const tracks = new WeakMap();
  const action = kind => kind === 2 ? 'power' : kind === 1 ? 'critical' : 'attack';
  function timing(sprite, kind) {
    const look = lookOf(sprite);
    if (!look) return { release: 180, duration: 480 };
    const A = petMoves.find(kindOf(look.model, look.stage), action(kind));
    return { release: A.ms * A.hit, duration: A.ms * A.n };
  }
  const release = (sprite, pose) => { const look = lookOf(sprite), A = petMoves.find(look ? kindOf(look.model, look.stage) : '', pose); return A.ms * (A.hit ?? 0); };  // o instante da batida, em milissegundos
  function cue(sprite, shots, slot, time) {
    if (slot < 0) return null;
    let bySlot = tracks.get(shots);
    if (!bySlot) {
      bySlot = new Map();
      for (const shot of shots) {
        if (![0, 1, 2, 3, 8, 10].includes(shot[4]) || shot[1] < 0) continue;
        if (!bySlot.has(shot[1])) bySlot.set(shot[1], []);
        bySlot.get(shot[1]).push(shot);
      }
      tracks.set(shots, bySlot);
    }
    const events = bySlot.get(slot);
    if (!events) return null;
    let lo = 0, hi = events.length;
    while (lo < hi) {
      const mid = (lo + hi) >>> 1;
      if (events[mid][0] < time) lo = mid + 1; else hi = mid;
    }
    let best;
    for (const shot of [events[lo - 1], events[lo]]) {
      if (!shot) continue;
      const kind = shot[4] === 10 ? shot[5] : shot[4], clip = timing(sprite, kind), delta = (time - shot[0]) * 1000, elapsed = delta + clip.release;
      if (elapsed >= 0 && elapsed < clip.duration && (!best || Math.abs(delta) < best.distance)) best = { pose: action(kind), elapsed, distance: Math.abs(delta), shot };
    }
    return best;
  }
  const place = (p, x, y, flip) => [x + (flip ? -1 : 1) * p[0] / U, y + p[1] / U];
  const hitFrame = (sprite, act) => { const look = lookOf(sprite), kit = look && kitOf(look); return kit && frameOf(kit, act, petMoves.find(kit.kind, act).hit); };
  function projectile(sprite, kind, footX, footY, flip) {  // de onde o tiro sai: a boca no quadro da batida (o golem, as mãos)
    const fr = hitFrame(sprite, action(kind));
    if (!fr) return null;
    return place(PET_MODELS[lookOf(sprite).model].corpo === 'golem' ? fr.anchors.handRight : fr.anchors.mouth, footX, footY, flip);
  }
  function contactOffset(sprite, pose, flip) {  // do pé até o ponto que encosta na água ou no fruto
    const fr = hitFrame(sprite, pose);
    return fr && [(flip ? -1 : 1) * fr.anchors.mouth[0] / U, fr.anchors.mouth[1] / U];
  }
  function point(sprite, anchor, x, y, flip) {
    const p = shown.get(sprite)?.anchors[anchor];
    return p ? place(p, Math.round(x) + PET_S / 2, Math.round(y) + PET_S, flip).map(Math.round) : null;
  }
  function eyes(sprite) {  // os olhos dele onde foi desenhado por último, com o bote: [x, y, a meia largura, a meia altura]
    const [fr, x, y, flip] = stood.get(sprite) || [];
    return fr ? [...place(fr.anchors.eyes, x, y, flip), ...fr.band] : null;
  }
  const fruitPoint = (sprite, x, y, flip) => point(sprite, 'mouth', x, y, flip);
  const girth = sprite => { const look = lookOf(sprite), kit = look && kitOf(look); return kit ? kit.kin.half / U : PET_S / 2; };  // a meia largura do corpo, em unidades

  // -- as miniaturas e a ficha: o mesmo boneco, inteiro, num quadrado
  const visible = new IntersectionObserver(entries => { for (const entry of entries) entry.target.show(entry.isIntersecting); });
  class PetPortrait extends HTMLElement {
    connectedCallback() { visible.observe(this); }
    play(pose) {  // a demonstração do Monstrodex é só uma volta, sem agir no jogo
      this.preview = { pose };
      this.show(true);
    }
    disconnectedCallback() { visible.unobserve(this); this.show(false); }
    show(on) {
      clearTimeout(this.timer);
      if (!on) return;
      const sprite = this.sprite ||= { rig: JSON.parse(this.dataset.look) }, live = this.hasAttribute('animated');
      const paint = () => {
        if (!this.isConnected) return;
        const moving = live && !calmMotion() && !document.hidden, room = Math.round(this.clientWidth * (window.devicePixelRatio || 1));
        const opts = { who: live ? 'ficha' : null }, now = performance.now();
        let pose = 'idle', time = moving ? now - (this.since ||= now) : 0;
        const kit = kitOf(lookOf(sprite));
        if (kit && !kit.still && this.preview) {
          const clip = petMoves.find(kit.kind, this.preview.pose), duration = clip.ms * clip.n;
          const elapsed = now - (this.preview.start ??= now);
          if (elapsed < duration) {
            pose = this.preview.pose;
            time = moving ? elapsed : 0;
            if (!moving) this.timer = setTimeout(paint, duration - elapsed);
          } else this.preview = null;
        }
        const plain = frame(sprite, pose, time, opts);
        let fr = plain;
        if (plain) {
          if (this.rare !== !!kit.rare) { this.rare = !!kit.rare; this.span = 0; this.mid = null; }  // as asas chegaram depois: a caixa se mede de novo
          const halo = plain.anchors.halo || plain.anchors.orbit, r = halo ? kit.orbit ? kit.girth + 11 : 14 : 0, x0 = Math.min(plain.x, halo ? halo[0] - r : plain.x), y0 = Math.min(plain.y, halo ? halo[1] - Math.min(r, 14) : plain.y);
          const low = this.span ? this.low : this.low = Math.max(0, plain.y + plain.cv.height), span = this.span ||= Math.ceil(Math.max(plain.x + plain.cv.width - x0, low - y0) + (live && this.hasAttribute('whole') ? 18 : live ? 10 : 2)), foot = span - 2 - low, D = room / span;
          this.mid ??= (x0 + plain.x + plain.cv.width) / 2;
          // Na ficha e na página de entrada ele é a pintura inteira. Nas listas do jogo, com dezenas deles, ela seria só peso
          const wants = room && (live && D > 2 || this.hasAttribute('whole')) && !kit.still && kit.F.pintura && petWhole.works();
          if (wants) fr = frame(sprite, pose, time, { ...opts, whole: D });
          const late = wants && !fr.fine && (this.waits = (this.waits || 0) + 1) < 80;
          if (late && this.waits < 12) { clearTimeout(this.timer); this.timer = setTimeout(paint, 90); return; }  // espera um pouco pela pintura, em vez de piscar o desenho de pixel antes dela
          const S = fr.fine || 1, k = fr.fine || clamp(Math.ceil(D - .02), 2, 16);
          if (this.zoom !== k || this.wide !== span) { this.zoom = k; this.wide = span; this.art = canvas(Math.round(span * k), Math.round(span * k)); this.art.setAttribute('aria-hidden', 'true'); this.replaceChildren(this.art); }
          const c = this.art.getContext('2d'), left = pose === 'idle' ? span / 2 - this.mid : clamp(span / 2 - this.mid, -fr.x, span - fr.x - fr.cv.width / S), grid = v => Math.round(v * k) / k; c.setTransform(k, 0, 0, k, 0, 0); c.imageSmoothingEnabled = false; c.clearRect(0, 0, span, span);
          drawEmblem(c, kit, fr, left, foot, false, 1);
          if (kit.orbit) petRares.orbs(c, fr.anchors.orbit, kit.girth, left, foot, false, 1, false);
          c.drawImage(fr.cv, grid(left + fr.x), grid(foot + fr.y), fr.cv.width / S, fr.cv.height / S);
          if (kit.orbit) petRares.orbs(c, fr.anchors.orbit, kit.girth, left, foot, false, 1, true);
          const bare = PET_PACKS.raros.pecas[kit.look.rare] && !kit.rare && (this.lacks = (this.lacks || 0) + 1) < 80;
          if (late || bare || (fr.anchors.halo && !emblems?.naturalWidth)) clearTimeout(this.timer), this.timer = setTimeout(paint, 150);  // a pintura, a asa da forma rara ou o emblema ainda não chegou
        }
        if (!fr || (moving && fr.act)) clearTimeout(this.timer), this.timer = setTimeout(paint, fr ? 110 : 150);
      };
      paint();
    }
  }
  customElements.define('pet-portrait', PetPortrait);

  const clocks = new WeakMap();
  function age(actor, pose, time) {  // há quanto tempo ele está nesta pose; piscar não interrompe o que ele fazia parado
    if (pose === 'blink') pose = 'idle';
    let clock = clocks.get(actor);
    if (!clock || clock.pose !== pose || time < clock.start) clocks.set(actor, clock = { pose, start: time });
    return time - clock.start;
  }
  return { DYE, SCARF, age, contactOffset, cue, draw, eyes, frame, fruitPoint, girth, has: sprite => !!lookOf(sprite), look: lookOf, painted, point, projectile, release, shadow, top };
})();
