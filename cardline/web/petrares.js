// As formas raras (`sprite.rig.rare`): o que só quem despertou tem. Nove são pinturas presas aos ossos: as asas, a nadadeira, a cauda de
// peixe, a casca, o manto e as placas ficam atrás do corpo, e os punhos, na ponta dos braços. O magma, as esferas e o terceiro olho são
// feitos aqui, na pele dele. A folha é a do pacote `raros` (scripts/pacotes_pintados.py), e quem monta tudo é o petRig.
const petRares = (() => {
  const { LUM, apply, blend, canvas, clamp, hex, shade } = petBones;
  const FLAT = new Set(['quadrupede', 'anfibio', 'inseto']);  // o dorso deles é deitado; o dos outros fica de pé
  const DARK = hex('#2b1636'), IRIS = ['#fff3ff', '#d9a8ff', '#8d4fe0'].map(hex), LAVA = ['#ff6a1f', '#ffd76a'].map(hex);
  let art = null;
  function sheet(wake) {  // { nome: { w, h, ink, root } }, quando a folha chega
    if (art) return art.ready;
    const pack = PET_PACKS.raros, im = new Image();
    art = {};
    im.onload = () => {
      const cv = canvas(im.width, im.height), c = cv.getContext('2d', { willReadFrequently: true });
      c.drawImage(im, 0, 0);
      art.ready = Object.fromEntries(Object.entries(pack.pecas).map(([name, { q: [x, y, w, h], raiz }]) => [name, { w, h, root: raiz, ink: new Uint32Array(c.getImageData(x, y, w, h).data.buffer.slice(0)) }]));
      wake();
    };
    im.onerror = () => { art = null; };
    im.src = pack.src;
    return null;
  }
  // Onde a peça nasce, medido na silhueta dele: o dorso, a nuca, a ponta da cauda e as mãos
  function spots(kind, age, bones) {
    const { w, caixa: [, y0, , y1], pe } = age.F, find = re => bones.findIndex(b => re.test(b.name)), trunk = new Set(bones.map((b, i) => /^(body|neck|head)/.test(b.name) ? i : -1));
    const on = (x, y) => { const i = Math.round(y) * w + Math.round(x); return age.front[i] >>> 24 && trunk.has(age.one[i]); };
    const left = y => { for (let x = 0; x < w; x++) if (on(x, y)) return x; return pe[0]; }, up = x => { for (let d = 0; d < w; d++) for (const u of [x - d, x + d]) for (let y = 0; y < y1; y++) if (u >= 0 && u < w && on(u, y) && age.one[Math.round(y) * w + Math.round(u)] === 0) return y; return y0; };  // se a barbatana da Bibi tapa o dorso ali, vale o mais perto
    const knot = bones[find(/^knot/)], tail = bones.findLastIndex(b => /^tail/.test(b.name)), root = bones[find(/^tail/)], flat = FLAT.has(kind), ball = ['bolota', 'golem', 'fantasma', 'girino'].includes(kind);
    const nape = knot && !ball ? knot.a : [left(y0 + (y1 - y0) * .3) + 4, y0 + (y1 - y0) * .3], shoulder = ball ? y0 + (y1 - y0) * .5 : nape[1] + (y1 - nape[1]) * (kind === 'serpente' ? .3 : .2);
    const mid = flat ? nape[0] * .55 + (root ? root.a[0] : left(nape[1] + 6)) * .45 : 0;
    const back = flat ? [mid, up(mid) + 3] : [left(shoulder) + 3, shoulder];
    let hands = bones.map((b, i) => /^arm/.test(b.name) ? i : -1).filter(i => i >= 0);
    if (!hands.length) hands = bones.map((b, i) => /^leg/.test(b.name) ? i : -1).filter(i => i >= 0).sort((a, b) => bones[b].b[0] - bones[a].b[0]).slice(0, 2);
    if (!hands.length && tail >= 0) hands = [tail];
    // onde a casca e as placas encaixam: na linha que vai da nuca à base da cauda, na beira do corpo. A asa e o braço empurram um pouco, e, se
    // ainda tapam a peça, ela desce pela linha até metade ficar à vista
    const drop = flat ? .2 : kind === 'serpente' ? .5 : ball ? .58 : .72, low = nape[1] + (y1 - nape[1]) * drop, rump = root && kind !== 'serpente' ? root.a : [left(low) + 3, low], du = nape[0] - rump[0], dv = nape[1] - rump[1], long = Math.hypot(du, dv) || 1, turn = Math.atan2(dv, du);
    const way = (t, s) => [rump[0] + du * t + dv / long * s, rump[1] + dv * t - du / long * s], inside = (x, y) => x >= 0 && y >= 0 && x < w - 1 && age.front[Math.round(y) * w + Math.round(x)] >>> 24;
    const edge = (t, re) => { let far = 0; for (let s = 0; s < w; s++) { const [x, y] = way(t, s); if (inside(x, y) && re.test(bones[age.one[Math.round(y) * w + Math.round(x)]]?.name)) far = s; } return far; };
    const seat = ({ w: pw, h: ph, root: [rx, ry], ink }, size) => {
      const scale = size * clamp(long * 1.15 / pw, .8, 1.1), c = Math.cos(turn) * scale, s = Math.sin(turn) * scale, spots = [.5, .38, .62, .26, .14].map(t => {
        const body = edge(t, ball ? /^(body|neck|head)/ : /^(body|neck)/), at = way(t, clamp(edge(t, /^arm/), body, body + 9) - 3);
        let seen = 0, all = 0;
        for (let i = 0; i < pw * ph; i += 3) if (ink[i] >>> 24) { const u = i % pw - rx, v = (i / pw | 0) - ry; all++; if (!inside(at[0] + c * u - s * v, at[1] + s * u + c * v)) seen++; }
        return { at, turn, scale, seen: seen / all };
      });
      return spots.find(p => p.seen > .5) || spots.reduce((a, b) => b.seen > a.seen ? b : a);
    };
    return { flat, back, seat, nape: [nape[0] - 2, nape[1]], tail, stump: [left(y1 - (y1 - y0) * .22) + 3, y1 - (y1 - y0) * .22], hands };
  }
  const WINGS = /^asas/, turnOf = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]);
  // As camadas e os ossos a mais. `first` é o número do primeiro osso novo. Sem peça pintada (ou enquanto ela não chega), nada
  function build(look, kind, age, bones, wake) {
    const all = PET_PACKS.raros?.pecas[look.rare] && sheet(wake), piece = all?.[look.rare];
    if (!piece) return null;
    const S = spots(kind, age, bones), { w, h, root, ink } = piece, first = bones.length, out = { bones: [], layers: [] }, big = look.stage === 'veterano' ? 1.12 : 1;
    const way = turnOf(root, [w / 2, h / 2]);  // para onde a peça aponta na folha
    const add = (from, at, turn, z, { scale = big, dim = 1, name = 'raro' } = {}) => {
      const c = Math.cos(turn) * scale, s = Math.sin(turn) * scale, i = first + out.bones.length, tip = [at[0] + Math.cos(way + turn) * w * .8, at[1] + Math.sin(way + turn) * w * .8];
      out.bones.push({ name: `${name}${out.bones.length + 1}`, from, a: at, b: tip, z });
      out.layers.push({ size: [w, h], dim, ink: dim === 1 ? ink : ink.map(p => p >>> 24 ? shade(p, dim) : 0), one: new Uint8Array(w * h).fill(i), two: null, k: null, z: new Float32Array(w * h).fill(z),
        put: [c, s, -s, c, at[0] - c * root[0] + s * root[1], at[1] - s * root[0] - c * root[1]] });
    };
    if (WINGS.test(look.rare)) { add(0, [S.back[0] + 4, S.back[1] - 2], S.flat ? .5 : .42, -19, { scale: big * .9, dim: .72, name: 'asa' }); add(0, S.back, S.flat ? .1 : -.08, -18, { name: 'asa' }); }
    else if (look.rare === 'manto') add(0, S.nape, S.flat ? .95 : .12, -18, { name: 'manto' });
    else if (look.rare === 'barbatanas') { const head = Math.max(0, bones.findIndex(b => b.name === 'head')), H = bones[head]; add(0, S.back, S.flat ? -.15 : -.7, -18, { scale: big * 1.1, name: 'nada' }); add(head, [H.a[0] * .3 + H.b[0] * .7 - 2, H.a[1] * .35 + H.b[1] * .65], -.35, -18, { scale: big * .8, name: 'nada' }); }
    // a cauda do Rabo-de-Cuia leva a tigela: a de peixe nasce ao lado
    else if (look.rare === 'cauda_peixe') { const last = bones[S.tail], base = bones.find(b => /^tail/.test(b.name)), t = look.model !== 'anfibio-mare' && last && Math.hypot(last.b[0] - base.a[0], last.b[1] - base.a[1]) > 7 && last, to = t && turnOf(t.a, t.b);  // o toquinho de rabo da Capivara não segura uma cauda: ela nasce no corpo
      add(t ? S.tail : 0, t ? [t.b[0] - Math.cos(to) * 5, t.b[1] - Math.sin(to) * 5] : S.stump, t ? to - way : .1, (t ? t.z : -17) - .5, { name: 'nada' }); }
    else if (look.rare === 'punhos') for (const i of S.hands) { const b = bones[i], to = turnOf(b.a, b.b), up = b.name.startsWith('leg') ? 10 : 3; add(i, [b.b[0] - Math.cos(to) * up, b.b[1] - Math.sin(to) * up], to - way, b.z + .4, { name: 'punho' }); }
    else { const { at, turn, scale } = S.seat(piece, big); add(0, at, turn, -18, { scale, name: 'casco' }); }  // a casca e as placas, encaixadas nas costas
    return out;
  }
  // A asa bate, o manto fica para trás no avanço e a nadadeira abana; o resto é rígido. `u` é a fração da ação, e `hit`, a da batida
  function pose(P, bones, first, u, hit, dx) {
    for (let i = first; i < bones.length; i++) {
      const name = bones[i].name, wave = Math.sin(u * Math.PI * 2 + (i - first) * .5), burst = hit == null ? 0 : u < hit ? -.3 * u / hit : .5 * Math.max(0, 1 - (u - hit) * 2.4);
      if (name.startsWith('asa')) P[name] = { rot: wave * .11 + burst };
      else if (name.startsWith('manto')) P[name] = { rot: wave * .06 + clamp(dx * .035, -.2, .55) };
      else if (name.startsWith('nada')) P[name] = { rot: wave * .13 };
    }
  }
  // O magma: a pele racha em veios acesos, sempre os mesmos na espécie, longe dos olhos
  function cracks(age, ink, bones) {
    const { w, h, olhos } = age.F, out = ink.slice(), skin = [], body = new Set(bones.map((b, i) => /^(scarf|knot)/.test(b.name) ? -1 : i)), veins = new Set();
    const free = i => ink[i] >>> 24 && body.has(age.one[i]) && !olhos.some(o => ((i % w + .5 - o[0]) / (o[2] * .5 + 2)) ** 2 + (((i / w | 0) + .5 - o[1]) / (o[3] * .5 + 2)) ** 2 < 1);
    for (let i = 0; i < w * h; i++) if (free(i)) skin.push(i);
    let seed = 7 + w * 131 + h;
    const roll = () => (seed = Math.imul(seed ^ seed >>> 15, 2246822519) + 0x6d2b79f5 >>> 0) / 4294967296;
    for (let n = 0; n < Math.round(skin.length / 58); n++) {
      let at = skin[Math.floor(roll() * skin.length)], way = roll() * 6.28, x = at % w, y = at / w | 0;
      for (let s = 0; s < 11; s++) { const i = Math.round(y) * w + Math.round(x); if (!free(i)) break; veins.add(i); way += (roll() - .5) * 1.3; x += Math.cos(way); y += Math.sin(way); }
    }
    for (const i of skin) if (!veins.has(i)) out[i] = shade(ink[i], [i - 1, i + 1, i - w, i + w].some(j => veins.has(j)) ? .5 : .74);  // a pele escurece, e a rachadura acende
    for (const i of veins) out[i] = LAVA[[i - 1, i + 1, i - w, i + w].filter(j => veins.has(j)).length > 1 ? 1 : 0];
    return out;
  }
  const EYE = ['ggdgg', 'gdwdg', 'dwwid', 'dwiid', 'djjjd', 'gdjdg', 'ggdgg'], THIRD = { d: DARK, w: IRIS[0], i: IRIS[1], j: IRIS[2], g: c => blend(c, IRIS[1], .55) };
  function third(px, eyes, m, ox, oy, heads) {  // o terceiro olho: em pé, no meio da testa
    const [a, b = a] = eyes, [cx, cy] = apply(m, (a[0] + b[0]) / 2, Math.min(a[1] - a[3] / 2, b[1] - b[3] / 2) - 3.5);
    petFaces.stamp(px, EYE, Math.round(cx + ox - 2.5), Math.round(cy + oy - 3.5), THIRD, heads, true);
  }
  const ORB = ['..ooo..', '.oyyyo.', 'oywwyyo', 'oywyyyo', 'oyyyyyo', '.oyyyo.', '..ooo..'], TONES = { o: '#a86410', y: '#ffd640', w: '#fffbe0' };
  let orb = null, ball = null;
  function orbs(ctx, head, half, x, y, flip, unit, front) {  // três esferas de energia em volta da cabeça: metade da volta passa por trás
    if (!orb) { orb = canvas(7, 7); const c = orb.getContext('2d'); ORB.forEach((row, j) => [...row].forEach((k, i) => { if (TONES[k]) { c.fillStyle = TONES[k]; c.fillRect(i, j, 1, 1); } })); }
    if (unit === 1 && !ball) {  // na ficha, a esfera lisa: a de pixel destoava da pintura
      ball = canvas(112, 112); const c = ball.getContext('2d'), g = c.createRadialGradient(42, 38, 4, 56, 56, 52);
      g.addColorStop(0, '#fffbe0'); g.addColorStop(.4, '#ffd640'); g.addColorStop(1, '#c47a14'); c.beginPath(); c.arc(56, 56, 48, 0, 7); c.fillStyle = g; c.fill(); c.strokeStyle = '#7c4a10'; c.lineWidth = 6; c.stroke();
    }
    const t = calmMotion() ? 0 : performance.now() / 900, smooth = ctx.imageSmoothingEnabled;
    ctx.imageSmoothingEnabled = unit === 1;
    for (let i = 0; i < 3; i++) {
      const a = t + i * 2.0944, near = Math.sin(a) > 0;
      if (near === front) ctx.drawImage(unit === 1 ? ball : orb, Math.round((flip ? -1 : 1) * head[0] + Math.cos(a) * (half + 7) - 3.5) / unit + x, Math.round(head[1] + Math.sin(a) * 5 - 3.5) / unit + y, 7 / unit, 7 / unit);
    }
    ctx.imageSmoothingEnabled = smooth;
  }
  return { build, cracks, orbs, pose, third };
})();
