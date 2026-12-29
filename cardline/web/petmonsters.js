// Os monstrinhos das fases. Cada espécie é uma linha de cinco poses pintadas (parado, passo, preparando, atacando e
// apanhando), na grade das cenas: dois pixels da pintura por unidade. Elas saem de docs/cenas/monstros/
// (scripts/pacotes_pintados.py), um atlas por lugar, que chega na primeira vez que alguém precisa dele. O corpo é um só, e o
// resto são peças: o elemento troca a cor da parte principal, o jeito da leva vai por cima e o golpe estoura no alvo. Quem
// tira vida ataca à vista (o dono, 25/12/2026: "não precisa ser um bloco por monstro, pode fazer assets separado, hoje também
// me incomodam que eles não atacam mas dao dano").
const PET_MOB_RAMPS = {  // sete luzes por elemento, da sombra ao brilho. A pérola é das crias da Gosmatriz
  brasa: ['#2a0a18', '#7a1a26', '#b8322c', '#e2583a', '#f6924a', '#ffc878', '#fff2c8'], mare: ['#0e1c44', '#1e4484', '#2f76c4', '#4aa6e2', '#86d2f2', '#c8f0fa', '#ffffff'],
  folha: ['#0c2a26', '#1a5236', '#2f8040', '#58ae4a', '#96d25e', '#d0ee94', '#f8ffd8'], raio: ['#3a2410', '#7c4e14', '#b8821a', '#e6b426', '#fbdc4e', '#fff2a0', '#fffbe0'],
  sombra: ['#1a0e36', '#3c2270', '#6238a6', '#8e58d2', '#b98af0', '#dcc0ff', '#f6eaff'], rocha: ['#1c2230', '#3e4858', '#626f80', '#8a97a6', '#b2bdc8', '#d6dde4', '#f6f8fa'],
  perola: ['#2e2458', '#5a48a0', '#8474d0', '#aea6ec', '#d6d4f8', '#fff0f6', '#ffffff'],
};

function petSheets(atlas, ready) {  // as folhas de um pacote: cada uma chega quando alguém precisa dela, e quem esperava é desenhado de novo
  const sheets = new Map();
  return name => {
    const got = sheets.get(name);
    if (got) return got.ready ? got : null;
    const im = new Image();
    sheets.set(name, im);
    im.src = atlas[name];
    im.decode().then(() => { im.ready = true; if ($('#pet-scene')) petFrame(); ready(name); })
      .catch(() => setTimeout(() => sheets.delete(name), 30000));
    return null;
  };
}

const petMobs = (() => {
  const { atlas, bichos, golpes } = PET_PACKS.monstros;
  const STAND = 0, STEP = 1, READY = 2, STRIKE = 3, HURT = 4;
  const INK = '#1e1834', BIG = 1.3;  // a tinta do contorno e o tamanho do gigante
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;
  const dot = (c, ink, x, y, w = 1, h = w) => { c.fillStyle = ink; c.fillRect(Math.round(x * 2) / 2, Math.round(y * 2) / 2, w / 2, h / 2); };  // no pixel da pintura
  const canvas = (w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };
  const keyOf = (kind, species) => bichos[species] ? species : bichos[kind] ? kind : 'gosma';
  const flies = key => ['voa', 'flutua'].includes(bichos[key].anda);
  const size = (key, mod) => { const b = bichos[key], k = mod === 'gigante' ? BIG : 1; return [b.largo * k, b.alto * k]; };

  const sheet = petSheets(atlas, () => fill());

  // -- a cor do elemento: a parte principal da espécie troca de rampa na mesma luz, e o resto do corpo puxa um pouco para ela
  const light = (r, g, b) => (r * .3 + g * .59 + b * .11) / 255;
  const lift = { raio: .09, rocha: .05 };  // o amarelo escuro vira marrom e o cinza escuro some no chão: os dois clareiam
  const ramps = Object.fromEntries(Object.entries(PET_MOB_RAMPS).map(([el, inks]) => [el, inks.map(h => {
    const c = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
    return [light(...c), ...c];
  })]));
  function tone(el, l) {
    const R = ramps[el], i = R.findIndex(([at]) => at >= l);
    if (i <= 0) return (i ? R.at(-1) : R[0]).slice(1);
    const k = (l - R[i - 1][0]) / (R[i][0] - R[i - 1][0]);
    return [1, 2, 3].map(j => Math.round(mix(R[i - 1][j], R[i][j], k)));
  }
  function dress(data, el, { el: own, cor, tinge = 0, sobe = 0 }) {
    if (!ramps[el] || el === own) return;
    const main = cor && new Set(cor.map(h => parseInt(h, 16))), seen = new Map(), up = sobe + (lift[el] || 0);
    for (let i = 0; i < data.length; i += 4) {
      if (!data[i + 3]) continue;
      const id = data[i] << 16 | data[i + 1] << 8 | data[i + 2];
      let to = seen.get(id);
      if (!to) {
        const c = [data[i], data[i + 1], data[i + 2]], l = light(...c);
        if (main ? main.has(id) : l > .16) to = tone(el, clamp(l + up, .05, .98));
        else to = tinge ? tone(el, clamp(l, .06, .95)).map((v, j) => Math.round(mix(c[j], v, tinge))) : c;
        seen.set(id, to);
      }
      data.set(to, i);
    }
  }
  function plate({ data, width }, [x0, w, h]) {  // o blindado: uma chapa de aço no alto do corpo, na luz da própria pintura
    const runs = Array.from({ length: h }, (_, y) => {  // o maior trecho cheio de cada linha: chifre, orelha e antena ficam de fora
      let best = [0, 0];
      for (let x = 0, from = -1; x <= w; x++) {
        const on = x < w && data[(y * width + x0 + x) * 4 + 3] > 0;
        if (on && from < 0) from = x;
        if (!on && from >= 0) { if (x - from > best[1] - best[0]) best = [from, x]; from = -1; }
      }
      return best;
    });
    const wide = Math.max(...runs.map(([a, b]) => b - a)), body = runs.map(([a, b]) => b - a >= wide * .5), top = body.indexOf(true), base = top + Math.round((body.lastIndexOf(true) - top) * .4);
    for (let y = top; y <= base; y++) for (let x = runs[y][0]; x < runs[y][1]; x++) {
      const i = (y * width + x0 + x) * 4, l = light(data[i], data[i + 1], data[i + 2]), edge = x === runs[y][0] || x === runs[y][1] - 1;
      if (edge || (l < .13 && y > top + 1)) continue;
      const rivet = (x + 2) % 8 === 0 && y === base - 3;
      data.set(y === base ? [30, 24, 52] : y === base - 1 ? tone('rocha', .5) : rivet ? [246, 248, 250] : tone('rocha', clamp(.3 + l * .75, .2, .95)), i);
    }
  }
  const looks = new Map();
  function look(key, el, mod) {  // as cinco poses numa tira só, com a cor e a chapa: pintada uma vez e copiada depois
    const big = mod === 'gigante', steel = mod === 'blindado', id = `${key}:${el}:${big ? 'g' : steel ? 'b' : ''}`;
    if (looks.has(id)) return looks.get(id);
    const b = bichos[key], im = sheet(b.f + (big ? '-g' : ''));
    return im && keep(looks, id, im, big ? b.g : b.q, (px, at) => { dress(px.data, el, b); if (steel) at.forEach(q => plate(px, q)); });
  }
  function keep(shelf, id, im, frames, paint) {
    const w = frames.reduce((n, q) => n + q[2] + 1, 0), h = Math.max(...frames.map(q => q[3])), c = canvas(w, h).getContext('2d', { willReadFrequently: true });
    let x = 0;
    const at = frames.map(([sx, sy, fw, fh, dx, dy]) => { c.drawImage(im, sx, sy, fw, fh, x, 0, fw, fh); x += fw + 1; return [x - fw - 1, fw, fh, dx, dy]; });
    const px = c.getImageData(0, 0, w, h), cv = canvas(w, h);
    paint(px, at);
    cv.getContext('2d').putImageData(px, 0, 0);
    const made = { cv, at };
    shelf.set(id, made);
    return made;
  }
  function flat(L, ink) {  // a silhueta numa cor só: o clarão do acerto e o contorno
    const all = L.flat ||= {};
    if (!all[ink]) {
      const cv = all[ink] = canvas(L.cv.width, L.cv.height), c = cv.getContext('2d');
      c.drawImage(L.cv, 0, 0); c.globalCompositeOperation = 'source-in'; c.fillStyle = ink; c.fillRect(0, 0, cv.width, cv.height);
    }
    return all[ink];
  }
  function rim(L, ink) {  // só a beira de dentro da silhueta, com um pixel da pintura
    const all = L.rim ||= {};
    if (!all[ink]) {
      const body = flat(L, ink), { width, height } = body, core = canvas(width, height), k = core.getContext('2d'), cv = all[ink] = canvas(width, height), c = cv.getContext('2d');
      k.drawImage(body, 0, 0); k.globalCompositeOperation = 'destination-in';
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) k.drawImage(body, dx, dy);
      c.drawImage(body, 0, 0); c.globalCompositeOperation = 'destination-out'; c.drawImage(core, 0, 0);
    }
    return all[ink];
  }

  // O monstrinho com o pé em (x, y), em unidades da cena. `turn` são os quartos de volta (o tatu que rola); `sink` é quanto
  // dele ainda está no chão, de 0 a 1; `edge` pinta só o contorno.
  function draw(c, key, el, x, y, { mod, pose = STAND, dir = 1, up = 0, turn = 0, ink = null, edge = null, sink = 0 } = {}) {
    const L = look(key, el, mod);
    if (!L) { if (!edge) shade(c, key, x, y); return; }
    const [sx, w, h, dx, dy] = L.at[pose], cv = edge ? rim(L, edge) : ink ? flat(L, ink) : L.cv, cut = Math.round(h * sink);
    c.save();
    c.translate(Math.round(x * 2) / 2, Math.round((y - up) * 2) / 2); c.scale(dir < 0 ? -.5 : .5, .5);
    if (turn) { c.translate(dx + (w >> 1), dy + (h >> 1)); c.rotate(turn * Math.PI / 2); c.drawImage(cv, sx, 0, w, h, -(w >> 1), -(h >> 1), w, h); }
    else if (cut < h) c.drawImage(cv, sx, 0, w, h - cut, dx, dy + cut, w, h - cut);
    c.restore();
  }
  function shade(c, key, x, y) {  // enquanto a pintura não chega: um vulto de olhos acesos
    const [w, h] = size(key);
    petDisc(c, INK, x, y - h * .4, Math.round(w * .3), Math.round(h * .38));
    dot(c, '#fff2c8', x - 3, y - h * .5, 3); dot(c, '#fff2c8', x + 2, y - h * .5, 3);
  }
  function shadow(c, x, y, r, air) {  // a sombra no chão, em degraus de meia unidade: menor e mais clara para quem voa
    c.fillStyle = `rgba(24,18,48,${air ? .2 : .3})`;
    const X = Math.round(x * 2) / 2, Y = Math.round(y * 2) / 2, k = air ? .75 : 1;
    for (let j = -3; j <= 3; j++) { const half = Math.round(r * k * Math.sqrt(1 - (j / 3.6) ** 2) * 2) / 2; c.fillRect(X - half, Y + j / 2, half * 2, .5); }
  }

  // -- as peças: o golpe que estoura no alvo, a fumaça de quem cai e a chama do furioso, em quatro quadros cada uma
  const suits = new Map();
  function piece(c, name, el, i, x, y, dir = 1, zoom = 1) {
    const g = golpes[name], own = !g.el || !ramps[el] ? null : el, id = `${name}:${own}`, im = sheet('golpes');
    const L = suits.get(id) || (im && keep(suits, id, im, g.q, px => { if (own) dress(px.data, own, { el: g.el }); }));
    if (!L) return;
    const [sx, w, h, dx, dy] = L.at[clamp(i, 0, 3)];
    c.save(); c.translate(Math.round(x * 2) / 2, Math.round(y * 2) / 2); c.scale(dir < 0 ? -.5 * zoom : .5 * zoom, .5 * zoom); c.drawImage(L.cv, sx, 0, w, h, dx, dy, w, h); c.restore();
  }
  const beat = p => p < .16 ? 0 : p < .48 ? 1 : p < .76 ? 2 : 3;  // o cheio dura mais que o começo e o fim

  // -- a briga: quem ataca quem, de que lado e em que segundos. As mordidas já vêm na reprise (`bites` nos bichinhos,
  //    `core_log` no cristal do Forte), e cada atacante ganha um lugar ao lado do alvo, para a briga se ver
  const NEAR = 5, FAR = 17, CORE = 'ovo';  // a folga até o alvo: de quem salta nele e de quem cospe
  const plans = new WeakMap();
  function plan(D, road, W) {
    const rp = D.data.replay, got = plans.get(rp), { key: here, scene } = PET.layout || {}, ground = here === D.data.place ? scene?.free : null;  // o chão livre deste lugar
    if (got && got.W === W && got.ground === ground) return got;
    const P = { W, ground, of: new Map(), kids: new Map(), rooms: new Map() }, tracks = petDefAims(rp).tracks, fights = [];
    const hits = [...(rp.bites || []).map(([t, id, slot, n]) => [t, id, slot, n]), ...(rp.core_log || []).map(([t, id, n]) => [t, id, CORE, n])];
    for (const [t, id, slot, n] of hits) {
      const m = tracks.get(id);
      if (!m || m.event || petChiefs.bichos[m.kind]) continue;
      const list = P.of.get(id) || P.of.set(id, []).get(id), last = list.at(-1);
      const fight = last?.fight.slot === slot && t - last.t < 3.6 ? last.fight : { m, slot, from: t, to: t };
      if (fight !== last?.fight) fights.push(fight);
      fight.to = t;
      list.push({ t, n, slot, fight });
    }
    const seats = new Map();
    for (const f of fights.sort((a, b) => a.from - b.from)) {
      const [x, , turn] = lane(road, f.m, f.from), at = foot(D, road, W, f.slot, f.from), side = Math.sign(x - (at?.[0] ?? W / 2)) || -turn || (f.m.id % 2 ? 1 : -1);
      const taken = seats.get(f.slot) || seats.set(f.slot, []).get(f.slot), now = taken.filter(o => o.from < f.to + 1 && f.from < o.to + 1), load = s => now.filter(o => o.seat[0] === s).length;
      const key = keyOf(f.m.kind, f.m.species), air = flies(key), options = [], sides = load(side) > load(-side) ? [-side, side] : [side, -side];
      for (const ring of [0, 1, 2]) for (const row of air ? [0, -1, 1] : [0, 1, -1]) for (const s of sides) options.push([s, row, ring]);  // o lado mais vazio primeiro. Depois quem anda fica na frente, e quem voa, atrás e por cima
      const empty = options.filter(([s, row, ring]) => !now.some(o => o.seat[0] === s && o.seat[1] === row && o.seat[2] === ring));
      const lands = o => { const q = spot(at, W, key, f.m.mod, o); return ground(q.x, q.y); };  // quem anda não pisa na pedra nem na água
      f.seat = (at && ground && !air && empty.find(lands)) || empty[0] || options[f.m.id % options.length];
      taken.push(f);
    }
    // quem cai em dois nas Dunas: a cria da Múmia é uma bola de faixas, e a do Cogumelo continua cogumelinho
    for (const m of rp.tracks) if (m.kind === 'cogumelinho' && rp.tracks.some(o => o.kind === 'mumia' && o.lane === m.lane && Math.abs(o.end - m.keys[0][0]) < .25)) P.kids.set(m.id, 'mumiazinha');
    plans.set(rp, P);
    return P;
  }
  const lane = (road, m, time) => petAlong(road.lanes?.[m.lane || 0] || road, Math.min(petTrack(m, time), 100));
  function foot(D, road, W, slot, time) {  // o pé de quem apanha
    if (slot === CORE) return road.center && [road.center[0], road.center[1] + 8];
    const a = petDefActor(D, slot);
    return a || D.data.replay.hunter_paths?.[slot]?.length ? petDefFootAt(D, road, W, slot, time, a || { x: 0, y: 0 }) : null;
  }
  const species = (D, road, W, m) => plan(D, road, W).kids.get(m.id) || keyOf(m.kind, m.species);
  function seat(D, road, W, m, hit) {  // o lugar dele ao lado do alvo, na hora daquela mordida
    const at = foot(D, road, W, hit.slot, hit.t);
    return at && spot(at, W, species(D, road, W, m), m.mod, hit.fight.seat);
  }
  function spot(at, W, key, mod, [s0, row, ring]) {  // o ponto de um lugar em volta de quem apanha: o lado, a fileira e a volta
    const half = size(key, mod)[0] / 2, gap = half + 9 + (bichos[key].tiro ? FAR : NEAR) + ring * 12 - Math.abs(row) * 3;
    const s = at[0] + s0 * gap < half - 3 || at[0] + s0 * gap > W - half + 3 ? -s0 : s0;  // na beira da cena, passa para o outro lado
    return { x: at[0] + s * gap, y: at[1] + row * (row < 0 ? 15 : 11) + (ring ? 3 - ring : 0), dir: -s, reach: gap - half - 2, foe: at };
  }
  // O quanto a briga abre em volta de quem apanha nesta rodada, em meia largura e meia altura: até o lugar mais longe que algum deles
  // ocupou. A sonda (`petDefReach`) nunca passa por dentro disso, porque quem morde está sempre ao alcance
  function room(D, road, W, slot) {
    const P = plan(D, road, W), got = P.rooms.get(slot);
    if (got) return got;
    let far = 0;
    for (const hits of P.of.values()) for (const h of hits) if (h.slot === slot && !h.fight.seen) {
      h.fight.seen = true;
      const [, row, ring] = h.fight.seat, gap = spot([0, 0], 1e6, keyOf(h.fight.m.kind, h.fight.m.species), h.fight.m.mod, [1, row, ring]);
      far = Math.max(far, Math.hypot(gap.x, gap.y * 2));
    }
    far = far && Math.min(46, far + 3);
    P.rooms.set(slot, [far, far / 2]);
    return P.rooms.get(slot);
  }
  // Onde ele está: no caminho e, na briga, no lugar ao lado do alvo. Os golpes e os poderes miram aqui também.
  function where(D, road, W, m, time) {
    const [x, y, turn] = lane(road, m, time), dir = turn || Math.sign((road.center?.[0] ?? W) - x) || 1, hits = plan(D, road, W).of.get(m.id);
    if (!hits) return { x, y, dir };
    let i = hits.findIndex(h => h.t > time);
    if (i < 0) i = hits.length;
    const prev = hits[i - 1], next = hits[i];
    const A = prev && time < prev.t + 1.1 || prev && next && next.t - prev.t < 3.6 ? seat(D, road, W, m, prev) : null;
    const B = next && time > next.t - 1.2 || A && next && next.t - prev.t < 3.6 ? seat(D, road, W, m, next) : null;
    if (A && B && next.t - prev.t < 3.6) {  // entre duas mordidas: fica, ou muda de lugar atrás do alvo que andou
      const a = prev.t + .42, b = Math.max(a + .1, next.t - .5), k = clamp((time - a) / (b - a), 0, 1);
      return { x: mix(A.x, B.x, k), y: mix(A.y, B.y, k), dir: k < .5 ? A.dir : B.dir, going: k > 0 && k < 1 && Math.hypot(B.x - A.x, B.y - A.y) > 2, seat: k < .5 ? A : B, hit: k < .5 ? prev : next };
    }
    let out = { x, y, dir };
    if (A) { const k = clamp((time - prev.t - .42) / .6, 0, 1); out = k < 1 ? { x: mix(A.x, x, k), y: mix(A.y, y, k), dir: k ? Math.sign(x - A.x) || dir : A.dir, going: k > 0, seat: A, hit: prev } : out; }
    if (B) { const k = clamp((time - next.t + 1.2) / .7, 0, 1); if (k > 0) out = { x: mix(out.x, B.x, k), y: mix(out.y, B.y, k), dir: k < 1 && Math.abs(B.x - out.x) > 6 ? Math.sign(B.x - out.x) : B.dir, going: k < 1, seat: B, hit: next }; }
    return out;
  }

  // O golpe em quadros-chave: o segundo (o contato é o 0), a pose, quanto avançou até o alvo (0 a 1), a altura e as voltas.
  // São três tempos: recua, bate e volta.
  const MOVES = {
    bote: [[-.5, STAND, 0, 0], [-.4, READY, -.2, 0], [-.15, READY, -.35, 0], [-.07, STRIKE, .45, 9], [0, STRIKE, 1, 4], [.17, STRIKE, 1, 1], [.29, STEP, .5, 6], [.42, STAND, 0, 0]],
    cabecada: [[-.5, STAND, 0, 0], [-.4, READY, -.25, 0], [-.13, READY, -.4, 0], [0, STRIKE, 1, 3], [.17, STRIKE, .9, 0], [.29, STEP, .45, 3], [.42, STAND, 0, 0]],
    carga: [[-.5, STEP, 0, 0], [-.4, READY, -.3, 0], [-.12, READY, -.5, 0], [0, STRIKE, 1.1, 0], [.17, STRIKE, 1, 0], [.42, STEP, 0, 0]],
    mergulho: [[-.5, STEP, 0, 0], [-.36, READY, -.25, 6], [-.12, READY, -.3, 9], [0, STRIKE, 1, 1], [.17, STRIKE, 1.1, 0], [.29, STEP, .6, 6], [.42, STAND, 0, 0]],
    agarra: [[-.5, STAND, 0, 0], [-.38, READY, -.15, 2], [-.13, READY, .1, 3], [0, STRIKE, 1.1, 0], [.24, STRIKE, 1.1, 0], [.42, STAND, 0, 0]],
    garra: [[-.5, STEP, 0, 0], [-.38, READY, .1, 0], [-.12, READY, .2, 0], [0, STRIKE, .9, 0], [.2, STRIKE, .9, 0], [.42, STEP, 0, 0]],
    rola: [[-.5, READY, 0, 0, 0], [-.36, STRIKE, -.2, 0, 0], [-.12, STRIKE, -.4, 0, 2], [0, STRIKE, 1, 0, 4], [.13, STRIKE, .6, 7, 3], [.28, STRIKE, .15, 1, 1], [.34, READY, 0, 0, 0], [.42, STAND, 0, 0, 0]],
    cuspe: [[-.62, STAND, 0, 0], [-.52, READY, -.1, 0], [-.26, READY, -.3, 0], [-.25, STRIKE, .3, 0], [.04, STRIKE, .1, 0], [.3, STAND, 0, 0]],
    magia: [[-.62, STAND, 0, 0], [-.52, READY, 0, 1], [-.26, READY, -.1, 2], [-.25, STRIKE, .2, 1], [.1, STRIKE, .1, 0], [.3, STAND, 0, 0]],
  };
  const SHOT = .25;  // o voo do cuspe e da magia
  function strike(move, u) {
    const K = MOVES[move] || MOVES.bote, i = K.findIndex(k => k[0] > u);
    if (i <= 0) return null;
    const a = K[i - 1], b = K[i], k = (u - a[0]) / (b[0] - a[0]);
    return { pose: a[1], go: mix(a[2], b[2], k), up: mix(a[3], b[3], k), turn: a[4] == null ? 0 : Math.round(mix(a[4], b[4] ?? 0, k)) };
  }
  const HOP = [0, 0, 3, 5, 4, 1];  // o pulinho de quem anda pulando
  function gait(key, going, tick, id) {  // o andar de cada corpo: a pose e a altura
    const t = tick + id * 3, how = bichos[key].anda, sway = Math.sin(t / 3.2);
    if (how === 'voa') return { pose: t % 2 ? STEP : STAND, up: 6 + sway };
    if (how === 'flutua') return { pose: (t >> 2) % 2 ? STEP : STAND, up: 3 + sway * 1.5 };
    if (!going) return { pose: how !== 'pulo' && (t >> 3) % 4 === 3 ? STEP : STAND, up: how === 'pulo' && t % 14 === 6 ? 1 : 0 };
    if (how === 'pulo') { const k = t % HOP.length; return { pose: HOP[k] > 1 ? STEP : STAND, up: HOP[k] }; }
    if (how === 'rasteja') return { pose: (t >> 2) % 2 ? STEP : STAND, up: 0 };
    return { pose: (t >> 1) % 2 ? STEP : STAND, up: (t >> 1) % 2 ? .5 : 0 };
  }

  function pace(kind, tick, { id = 0, going = true, hit = null } = {}) {  // quem anda fora da leva: a cria da Gosmatriz na Reunião e o bicho da expedição. `hit` são os segundos desde a mordida (antes dela, negativo)
    const key = keyOf(kind.split('.').at(-1), kind), calm = calmMotion(), s = hit == null ? null : strike(bichos[key].golpe, hit), base = calm ? { pose: STAND, up: 0 } : gait(key, going, tick, id);
    return { key, ...base, turn: 0, go: 0, ...s && (calm ? { pose: s.pose } : s) };
  }

  function act(D, road, W, m, time, tick) {  // o que ele faz neste quadro
    const key = species(D, road, W, m), at = where(D, road, W, m, time), hits = plan(D, road, W).of.get(m.id) || [], calm = calmMotion();
    const hit = hits.find(h => time >= h.t - .62 && time < h.t + .42), s = hit && strike(bichos[key].golpe, time - hit.t), S0 = s && seat(D, road, W, m, hit);
    const air = flies(key), base = calm ? { pose: STAND, up: air ? 4 : 0 } : gait(key, at.going || (!at.seat && moving(m, time)), tick, m.id);
    if (!s || !S0) return { ...at, key, pose: base.pose, up: base.up, turn: 0, air };
    if (calm) return { ...at, key, pose: s.pose, up: base.up, turn: 0, air, dir: S0.dir };
    const reach = bichos[key].tiro ? 6 : S0.reach + 5, k = clamp(1 - s.go, 0, 1);
    return { ...at, key, x: at.x + S0.dir * reach * s.go, y: mix(S0.foe[1], at.y, k), pose: s.pose, up: s.up + base.up * k, turn: s.turn * (S0.dir < 0 ? -1 : 1), air, dir: S0.dir, front: s.go > .3, hit, seat: S0 };
  }
  const moving = (m, time) => Math.abs(petTrack(m, time + .06) - petTrack(m, time - .06)) > .02;
  const chest = (key, mod, up = 0) => up + size(key, mod)[1] * .5;  // a altura do meio do corpo: onde o golpe do bichinho acerta
  function aim(D, road, W, m, time) {
    const at = where(D, road, W, m, time), key = species(D, road, W, m), how = bichos[key].anda;
    return [at.x, at.y, at.dir, chest(key, m.mod, how === 'voa' ? 6 : how === 'flutua' ? 3 : 0)];
  }

  // -- o que cada um solta pelo caminho: uma partícula de vez em quando
  const SHED = {  // (c, x, y, w, h, k): k vai de 0 a 1
    brasa(c, x, y, w, h, k) { dot(c, k < .4 ? '#ffe27a' : k < .7 ? '#ff9a3c' : '#c2452c', x + Math.sin(k * 7) * 2, y - h * .8 - k * 9, k < .6 ? 2 : 1); },
    fumaca(c, x, y, w, h, k) { c.globalAlpha *= .6 * (1 - k); dot(c, '#6a6078', x - 1 + k * 3, y - h * .9 - k * 9, 3 + Math.round(k * 3)); },
    gota(c, x, y, w, h, k) { dot(c, '#e8fbff', x, y - h * .5 + k * k * h * .5, 1, 2); dot(c, '#7cc8ea', x, y - h * .5 + k * k * h * .5 + 1, 1); },
    folha(c, x, y, w, h, k) { dot(c, k < .5 ? '#b5d36a' : '#6f9a4a', x + Math.sin(k * 9) * 3, y - h * .8 + k * h * .8, k % .3 < .15 ? 3 : 2, k % .3 < .15 ? 1 : 2); },
    floco(c, x, y, w, h, k) { const X = x + Math.sin(k * 6) * 3, Y = y - h + k * h; dot(c, '#ffffff', X - .5, Y, 3, 1); dot(c, '#ffffff', X, Y - .5, 1, 3); },
    brilho(c, x, y, w, h, k) { const r = k < .3 || k > .7 ? 0 : 1, X = x, Y = y - h * .7 - k * 6; if (r) { dot(c, '#fff6c0', X - 1, Y, 5, 1); dot(c, '#fff6c0', X, Y - 1, 1, 5); } dot(c, '#ffffff', X, Y, 1); },
    poeira(c, x, y, w, h, k) { c.globalAlpha *= .7 * (1 - k); dot(c, '#d9c8a4', x - k * 4, y - 1 - k * 3, 3); },
    bolha(c, x, y, w, h, k) { const Y = y - h * .7 - k * 10; dot(c, '#d8f6ff', x - .5, Y, 3, 1); dot(c, '#d8f6ff', x - .5, Y + 1, 3, 1); dot(c, '#d8f6ff', x - 1, Y + .5, 1); dot(c, '#d8f6ff', x + 1, Y + .5, 1); },
    faisca(c, x, y, w, h, k) { if (k > .5) return; const Y = y - h * .75; dot(c, '#fffbe0', x, Y, 2, 1); dot(c, '#fbdc4e', x + 1, Y + .5, 2, 1); dot(c, '#fffbe0', x + .5, Y + 1, 2, 1); },
  };

  // -- a bolha do protegido: o corpo inteiro num anel da cor do elemento que ele não sente, com a luz de cima e da esquerda
  function bubble(c, x, y, w, h, el, part, tick, lit) {
    const R = PET_MOB_RAMPS[el] || PET_MOB_RAMPS.rocha, rx = Math.round(w * .5 + 3) * 2, ry = Math.round(h * .5 + 3) * 2, X = Math.round(x * 2), Y = Math.round((y - h * .5) * 2);
    c.save(); c.scale(.5, .5);
    if (part === 'atras') { c.globalAlpha *= .2; petDisc(c, R[4], X, Y, rx - 1, ry - 1); c.restore(); return; }
    const n = Math.round((rx + ry) * 3.4), seen = new Set(), run = calmMotion() ? 99 : tick % 34;
    for (let i = 0; i < n; i++) {
      const a = i / n * 2 * Math.PI, ux = Math.cos(a), uy = Math.sin(a), px = X + Math.round(ux * rx), py = Y + Math.round(uy * ry), sun = -ux * .6 - uy * .8;
      if (seen.has(px * 4096 + py)) continue;
      seen.add(px * 4096 + py);
      petPx(c, lit || Math.abs(a - Math.PI * (1.1 + run * .09)) < .1 ? '#ffffff' : sun > .5 ? R[5] : sun > -.35 ? R[4] : R[2], px, py);
      if (sun < .2) petPx(c, sun < -.35 ? R[0] : R[2], px + Math.sign(Math.round(ux * 1.4)), py + Math.sign(Math.round(uy * 1.4)));
    }
    petPx(c, '#ffffff', X - Math.round(rx * .52), Y - Math.round(ry * .62), 5, 2); petPx(c, '#ffffff', X - Math.round(rx * .64), Y - Math.round(ry * .46), 2, 3);
    c.restore();
  }
  function clank(c, D, road, W, m, time, sx, sy, q) {  // o golpe que bate na bolha: do lado de quem bateu
    const [x, y, , mid] = aim(D, road, W, m, time), [w, h] = size(species(D, road, W, m), m.mod), ang = Math.atan2(sy - (y - mid), sx - x);
    petSealTink(c, Math.round(x + Math.cos(ang) * (w * .5 + 3)), Math.round(y - mid + Math.sin(ang) * (h * .5 + 3)), ang, q, PET_EL[m.immune] || PET_EL.rocha);
  }

  // -- a leva na cena
  function push(things, c, D, road, W, m, time, tick, { left, inn, rise }) {
    const rp = D.data.replay, a = act(D, road, W, m, time, tick), { key } = a, el = m.element, [w, h] = size(key, m.mod), calm = calmMotion(), look0 = { mod: m.mod, dir: a.dir };
    if (time > m.end) { fall(things, c, D, m, a, w, h, time); return; }
    blow(things, c, D, m, a, w, h, time);
    const flash = petHitFlash(D, m.id, time, .1), since = time - (D.flashFrom?.get(m.id) ?? -9), hurt = since < .26 && !(a.hit && time > a.hit.t - .16 && time < a.hit.t + .2);
    const x = a.x - (hurt && !calm ? a.dir : 0), y = a.y, pose = hurt ? HURT : a.pose, up = a.up, Y = y - up;
    things.push({ y: Math.round(y) + 2 + (a.front ? 12 : 0), draw: () => {
      const br = rise >= 1 ? petBreath(m, rp, time) : null, shield = m.shield_hits ? 2 - m.shield_hits.filter(at => at <= time).length : 0;
      if ((m.hide || []).some(([t0, t1]) => time >= t0 && time < t1)) c.globalAlpha = .28;
      if (inn < 1) c.globalAlpha *= Math.min(1, .15 + inn * 1.1);
      const alpha = c.globalAlpha;
      shadow(c, x, a.y, w * .4, a.air);
      if (br) petBreathDraw(c, br, x, y, tick, m, 'chao');
      if (rise < 1) petDisc(c, (PET_MOB_RAMPS[el] || PET_MOB_RAMPS.perola)[2], x, y, 6, 1);
      const sealed = (m.immune || shield > 0) && rise >= 1, lit = time - (D.sealAt?.get(m.id) ?? -9) < .2;
      if (sealed) { bubble(c, x, Y, w, h, m.immune || el, 'atras', tick, lit); c.globalAlpha = alpha; }
      if (m.mod === 'furioso') for (const [i, dx, dy] of [[0, -.26, .8], [2, .22, .84], [1, 0, .96]]) piece(c, 'chama', null, calm ? i : ((tick >> 1) + i) % 4, x + a.dir * w * dx, Y - h * dy - 5, 1);
      if (m.mod === 'esquivo' && !calm) for (const k of [2, 1]) { c.globalAlpha = alpha * (k === 2 ? .2 : .38); draw(c, key, el, x - a.dir * k * 4 + Math.sin(tick * .8 + k), y, { ...look0, pose, up, turn: a.turn }); c.globalAlpha = alpha; }
      if (m.mod === 'veloz' && !calm) trail(c, x, Y, w, h, a.dir, tick + m.id);
      draw(c, key, el, x, y, { ...look0, pose, up, turn: hurt ? 0 : a.turn, ink: flash ? '#ffffff' : null, sink: rise < 1 ? 1 - rise : 0 });
      if (bichos[key].lingua && a.hit && Math.abs(time - a.hit.t) < .16) tongue(c, x, Y, w, h, a);
      if (sealed) bubble(c, x, Y, w, h, m.immune || el, 'frente', tick + m.id * 5, lit);
      if (shield > 0) for (let i = 0; i < shield; i++) petPx(c, '#ffffff', Math.round(x) - 2 + i * 3, Math.round(Y - h) - (br ? 12 : 9), 2, 2);
      const drop = bichos[key].solta, beat0 = (tick + m.id * 7) % 18;
      if (drop && !calm && beat0 < 9 && rise >= 1) { SHED[drop](c, x + (petH2(m.id, (tick + m.id * 7) / 18 | 0) - .5) * w * .7, y - (a.air ? up : 0), w, h, beat0 / 9); c.globalAlpha = alpha; }
      c.globalAlpha = 1;
      const healed = time - (D.healAt?.get(m.id) ?? -9);
      if (healed >= 0 && healed < .5) for (let i = 0; i < 2; i++) petGlyph(c, PET_GLYPHS.plus, x - 5 + i * 8, Y - h - 2 - ((tick + i * 2) % 4), '#7cf09a');
      if (br) petBreathDraw(c, br, x, Y, tick, m, 'ar');
      bar(c, W, x, Y - h - (sealed ? 7 : 4), left, br);
      for (const [t0, t1, kind] of m.fx || []) if (time >= t0 && time < t1) petMagic.mark(c, kind, Math.round(x), Math.round(y), Math.round(Y - h), tick);
    } });
  }
  function bar(c, W, x, y, left, br) {  // a vida que falta e, na entrada, o fôlego por cima dela
    if (left >= 1 && !br) return;
    const w = 12, bx = clamp(Math.round(x - w / 2), 1, W - w - 1), by = Math.round(y);
    c.globalAlpha = .6; petPx(c, INK, bx - 1, by - (br ? 3 : 1), w + 2, br ? 6 : 4); c.globalAlpha = 1;
    if (br) {  // esvazia com o tempo; o pedaço do último acerto fica branco meio segundo
      const fill = Math.max(1, Math.round(w * br.f));
      petPx(c, PET_BREATH.back, bx, by - 2, w, 2); petPx(c, PET_BREATH.fill, bx, by - 2, fill, 2); petPx(c, PET_BREATH.hi, bx, by - 2, fill, 1);
      if (br.cut) { const a = Math.round(w * br.cut[0]), b = Math.max(a + 1, Math.round(w * br.cut[1])); petPx(c, '#ffffff', bx + a, by - 2, Math.min(w, b) - a, 2); }
    }
    petPx(c, left > .5 ? '#6ad06a' : left > .25 ? '#f2c14e' : '#e04a3a', bx, by, Math.max(1, Math.round(w * left)), 2);
  }
  function trail(c, x, y, w, h, dir, t) {  // o veloz: os riscos do vento e a poeira do pé
    for (const [dy, len, off] of [[.72, 9, 0], [.45, 13, 2], [.2, 8, 5]]) { c.globalAlpha = .8 - off * .08; dot(c, '#ffffff', x - dir * (w * .5 + 2) - (dir > 0 ? len / 2 : 0) - dir * ((t + off) % 4), y - h * dy, len, 1); }
    c.globalAlpha = 1;
    if (t % 6 < 4) { c.globalAlpha = .6 - (t % 6) * .13; dot(c, '#e6d8ba', x - dir * (w * .4 + (t % 6)), y - 1 - (t % 6) / 2, 4, 3); c.globalAlpha = 1; }
  }
  function tongue(c, x, y, w, h, a) {  // a língua do sapo: sai da boca, gruda no alvo e volta
    const x0 = x + a.dir * w * .3, y0 = y - h * .5, x1 = a.seat.foe[0] - a.dir * 3, y1 = a.seat.foe[1] - 11, n = Math.max(2, Math.round(Math.abs(x1 - x0) * 2));
    for (const [ink, t] of [['#5a1430', 4], ['#e8607a', 2]]) for (let i = 0; i <= n; i++) dot(c, ink, mix(x0, x1, i / n) - t / 4, mix(y0, y1, i / n) - t / 4, t);
    petDisc(c, '#5a1430', x1, y1, 2, 2); petDisc(c, '#ff8aa0', x1, y1, 1, 1);
  }
  function blow(things, c, D, m, a, w, h, time) {  // o golpe no alvo: o que voa até ele e o que estoura nele
    if (!a.hit || !a.seat) return;
    const { hit, seat: s, key } = a, b = bichos[key], tx = s.foe[0] - s.dir * 3, ty = s.foe[1] - (hit.slot === CORE ? 15 : 11), lag = hit.t - SHOT;
    const show = (id, from, len, paint) => { if (time < from || time >= from + len) return; if (!petLive(`${id}${m.id}:${hit.t}`, from, time, len, paint)) things.push({ y: 998, draw: () => paint(c, (time - from) / len) }); };
    if (b.tiro) {
      const x0 = a.x + s.dir * w * .42, y0 = a.y - a.up - h * .55, arc = b.golpe === 'cuspe' ? 7 : 0;
      show('mt', lag, SHOT, (c2, p) => { for (const k of [.18, .09, 0]) { const q = p - k; if (q < 0) continue; c2.globalAlpha = 1 - k * 4; piece(c2, b.peca, m.element, 0, mix(x0, tx, q), mix(y0, ty, q) - Math.sin(q * Math.PI) * arc, s.dir, .8 - k * 2); c2.globalAlpha = 1; } });
    }
    if (hit.n > 0) show('mg', hit.t, .42, (c2, p) => piece(c2, b.peca, m.element, beat(p), tx, ty, s.dir));
  }
  function fall(things, c, D, m, a, w, h, time) {  // quem caiu: o clarão, o empurrão e a fumaça com as faíscas do elemento
    const k = (time - m.end) / .6, R = PET_MOB_RAMPS[m.element] || PET_MOB_RAMPS.perola, x = a.x - a.dir * Math.min(4, k * 24), y = a.y - a.up - h * .45;
    const puff = (c2, p) => {
      piece(c2, 'fumaca', null, beat(p), x, y);
      for (let i = 0; i < 7; i++) { const g = i / 7 * Math.PI * 2 + m.id, far = 4 + p * (9 + (i % 3) * 4); c2.globalAlpha = 1 - p; dot(c2, R[i % 2 ? 3 : 5], x + Math.cos(g) * far, y + Math.sin(g) * far * .7 + p * p * 8, i % 3 ? 2 : 3); }
      c2.globalAlpha = 1;
    };
    if (k < .3) things.push({ y: Math.round(a.y) + 2, draw: () => draw(c, a.key, m.element, x, a.y, { mod: m.mod, dir: a.dir, pose: HURT, up: a.up, ink: k < .16 ? '#ffffff' : null }) });
    if (!petLive(`mf${m.id}:${m.end}`, m.end + .06, time, .54, puff)) things.push({ y: Math.round(a.y) + 3, draw: () => puff(c, clamp(k, 0, .99)) });
  }
  function flinch(D, slot, time) {  // quem levou a mordida: um passo para trás e, de vez em quando, a pose de machucado
    const last = D.data.replay.bites?.findLast?.(b => b[0] <= time && b[2] === slot && b[1] >= 0 && b[3] > 0), age = last ? time - last[0] : 9;
    if (age >= .22 || calmMotion()) return null;
    const f = plans.get(D.data.replay)?.of.get(last[1])?.find(h => h.t === last[0])?.fight;
    return { dx: f ? -f.seat[0] * (age < .12 ? 2 : 1) : 0, hurt: petHitOnce(D, slot, last[0], time) };
  }
  function petHitOnce(D, slot, at, time) {  // a pose de machucado descansa 1 s: debaixo de muita mordida, o bichinho continua lutando à vista
    const seen = D.ouch ||= new Map();
    let from = seen.get(slot) ?? -9;
    if (from > time) from = -9;
    if (at - from >= 1) seen.set(slot, from = at);
    return time - from < .22;
  }

  // -- a miniatura das listas: entra vazia e ganha o desenho quando a folha chega
  const urls = new Map();
  function url(key, el) {
    const id = `${key}:${el}`, L = !urls.has(id) && look(key, el);
    if (L) {
      const [sx, w, h] = L.at[STAND], side = Math.max(48, w + 4, h + 4), cv = canvas(side, side);
      cv.getContext('2d').drawImage(L.cv, sx, 0, w, h, (side - w) >> 1, side - h - Math.max(2, (side - h) >> 2), w, h);
      urls.set(id, cv.toDataURL());
    }
    return urls.get(id);
  }
  function fill() {
    for (const im of document.querySelectorAll('img[data-mob]')) { const [key, el] = im.dataset.mob.split(':'), src = url(key, el); if (src) { im.src = src; im.removeAttribute('data-mob'); } }
  }
  const EMPTY = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';
  function img(kind, el) {
    const key = keyOf(kind.split('.').at(-1), kind), src = url(key, el);
    return `<img class="petmini" src="${src || EMPTY}"${src ? '' : ` data-mob="${key}:${el}"`} alt="" width="48" height="48">`;
  }

  return { act, aim, beat, bichos, clank, draw, flinch, img, keyOf, kit: { canvas, dress, keep }, look, pace, piece, push, room, shadow, sheet, size, STAND, STEP, READY, STRIKE, HURT };
})();
