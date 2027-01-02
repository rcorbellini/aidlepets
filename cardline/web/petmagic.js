// As magias pintadas (docs/magias-producao.md). O dono (28/12/2026): "as skill do elemento primário ditam a forma mas a
// secundária ainda deveria mudar visualmente em algo, exemplo fogo + pedra diferente de fogo + agua". Cada poder é uma folha por
// elemento, com uma linha por segundo elemento e quatro quadros: nasce, cheia, quebra e o resto no chão. Elas saem de
// docs/cenas/magias/ (scripts/pacotes_pintados.py) em três tamanhos, e cada folha chega na primeira vez que alguém solta. A luz e
// o caminho das partículas continuam sendo conta (`petParts`), por cima da pintura.
const petMagic = (() => {
  const { atlas, poderes, miudezas, golpes, habilidades, armas, rumos, combos, icones, glifos } = PET_PACKS.magias;
  const sheet = petSheets(atlas, () => {});
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), seg = (p, a, b) => clamp((p - a) / (b - a)), out = t => 1 - (1 - t) ** 3;
  const SIZES = [[.92, '', 1], [.72, '-m', .8], [0, '-p', .65]];  // do tamanho pedido para a folha: a pintura nunca é esticada
  const sized = s => SIZES.find(([from]) => s >= from);

  // O jeito de cada forma se mexer. `sobe`: em que ponto do poder ela acabou de sair do chão; `ginga`: quantos pixels da pintura cada
  // altura (v, de 0 no pé a 1 no alto) vai para o lado no segundo t; `anda`: de onde a onda vem e até onde vai, em unidades.
  const WAYS = {
    chama: { sobe: .17, ginga: (v, t) => Math.sin(v * 7 - t * 13) * 2.6 * v + Math.sin(v * 15 - t * 21) * v },
    onda: { sobe: .2, ginga: (v, t) => Math.sin(v * 5 - t * 8) * 1.4 * v, anda: [-13, 5] },
    cipo: { sobe: .24, ginga: (v, t) => Math.sin(v * 4 + t * 5) * 2 * v * v },
    raio: { desce: .06, pisca: true },
    olho: { sobe: .22, ginga: (v, t) => Math.sin(v * 8 + t * 6) * 1.5 * v },
    laje: { sobe: .12, treme: .2 },
    estrela: { paira: t => Math.sin(t * 7) * 1.5 },
  };
  const FULL = .1, BREAK = .56, REST = .8;  // quando entram o cheio, a quebra e o resto (o poder dura 1,3 s)

  // Um quadro no chão (x, y). `sink`: quanto dele ainda está embaixo da terra; `drop`: quanto do raio já desceu; `way`: a ginga
  function stamp(c, im, [sx, sy, w, h, dx, dy], x, y, { flip = false, sink = 0, drop = 1, way = null, t = 0 } = {}) {
    const under = Math.round(h * sink), left = h - under, tall = Math.round(left * drop);
    if (tall <= 0) return;
    c.save();
    c.translate(Math.round(x * 2) / 2, Math.round(y * 2) / 2); c.scale(flip ? -.5 : .5, .5);
    if (!way) c.drawImage(im, sx, sy, w, tall, dx, dy + under, w, tall);
    else for (let j = 0, from = 0, was = null; j < tall + 2; j += 2) {  // as linhas que andam igual saem num pedaço só
      const go = j < tall ? Math.round(way(clamp(-(dy + under + j) / Math.max(1, -dy)), t)) : null;
      if (go === was && j < tall) continue;
      if (was !== null) { const n = Math.min(j, tall) - from; c.drawImage(im, sx, sy + from, w, n, dx + was, dy + under + from, w, n); }
      from = j; was = go;
    }
    c.restore();
  }

  // O poder: a forma de quem é o elemento, com a matéria do segundo. Devolve o tamanho em que saiu (a luz e as partículas usam o
  // mesmo), ou 0 enquanto a pintura não chega. `from` é de onde ele veio: a onda corre para longe de quem a soltou
  function power(c, x, y, p, s, el, own = null, from = null) {
    const [, tail, z] = sized(s), L = poderes[el], im = L && sheet(el + tail);
    if (!im) return 0;
    const Q = L['q' + tail], q = Q[own] || Q[''], W = WAYS[L.jeito], calm = calmMotion(), t = p * 1.3;
    const right = from ? x >= from[0] : (Math.round(x) & 1) === 0, flip = W.anda ? right : W.pisca ? !calm && Math.floor(t * 14) % 2 === 1 : right;
    let X = x, Y = y;
    if (W.anda) X += (right ? 1 : -1) * z * (W.anda[0] + (W.anda[1] - W.anda[0]) * out(seg(p, 0, BREAK)));
    if (W.treme && p < W.treme && !calm) X += (Math.floor(t * 30) % 2 ? 1 : -1) * (1 - p / W.treme);
    if (W.paira && !calm) Y += W.paira(t);
    const way = calm ? null : W.ginga, put = (c2, i, o) => stamp(c2, im, q[i], X, Y, { flip, way: i < 3 ? way : null, t, ...o });
    if (calm) { petFade(c, 1 - seg(p, .85, 1), c2 => put(c2, p < BREAK ? 1 : p < REST ? 2 : 3)); return z; }
    if (W.desce) {  // o raio desce do céu num instante, pisca e se apaga
      if (p < W.desce) put(c, 1, { drop: seg(p, 0, W.desce) });
      else if (p < BREAK) put(c, p < .3 || Math.floor(t * 22) % 3 ? 1 : 0);  // no fim, o tronco afina e volta
      else if (p < REST) { if (Math.floor(t * 22) % 4) put(c, 2); }
      else petFade(c, 1 - seg(p, .88, 1), c2 => put(c2, 3));
      return z;
    }
    if (!W.sobe) {  // a estrela não sai do chão: acende, cheia, e se desfaz
      if (p < REST) put(c, p < .06 ? 0 : p < BREAK ? 1 : 2);
      else petFade(c, 1 - seg(p, .88, 1), c2 => put(c2, 3));
      return z;
    }
    if (p < FULL) put(c, 0, { sink: .6 * (1 - out(seg(p, 0, FULL))) });
    else if (p < BREAK) { const low = 1 - Math.min(1, q[0][3] / q[1][3]); put(c, 1, { sink: low * (1 - out(seg(p, FULL, W.sobe + .06))) }); }
    else if (p < REST) put(c, 2, { sink: .25 * seg(p, REST - .08, REST) });
    else petFade(c, 1 - seg(p, .88, 1), c2 => put(c2, 3));
    return z;
  }
  // -- as miudezas: a fumaça, a poeira, a labareda, a gota, a folha, a pedra, a faísca e o fiapo, pintadas uma vez em quatro tons
  //    (0 o contorno, 1 a sombra, 2 o corpo, 3 a luz) e tingidas aqui com a rampa de cada efeito. São elas que `petParts` solta, e
  //    por isso a fumaça do poder, a do combo e a do chefão são a mesma pintura
  const TINTED = new Map(), LADDER = Object.fromEntries(Object.entries(miudezas).map(([k, b]) => [k, Object.keys(b.s).map(Number)]));
  const rgb = hex => { const n = parseInt(hex.slice(1), 16); return [n >> 16, n >> 8 & 255, n & 255]; }, MIXED = new Map();
  function mix(a, b, k) {  // a cor a, com k de b
    const key = a + b + k, got = MIXED.get(key);
    if (got) return got;
    const to = rgb(b), hex = '#' + rgb(a).map((v, i) => Math.round(v + (to[i] - v) * k).toString(16).padStart(2, '0')).join('');
    if (MIXED.size > 2000) MIXED.clear();
    MIXED.set(key, hex); return hex;
  }
  let greys = null;
  function tinted(kind, tones) {  // a faixa daquela peça nas quatro cores pedidas
    const key = kind + tones.join(''), got = TINTED.get(key);
    if (got) return got;
    const im = sheet('miudezas');
    if (!im) return null;
    if (!greys) { const cv = Object.assign(document.createElement('canvas'), { width: im.width, height: im.height }), g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); greys = g.getImageData(0, 0, cv.width, cv.height); }
    const { y, h } = miudezas[kind], W = greys.width, from = greys.data, cols = tones.map(rgb), cv = Object.assign(document.createElement('canvas'), { width: W, height: h }), g = cv.getContext('2d'), out = g.createImageData(W, h);
    for (let i = 0, j = y * W * 4; i < W * h * 4; i += 4, j += 4) if (from[j + 3]) { const q = cols[Math.round(from[j] / 85)]; out.data[i] = q[0]; out.data[i + 1] = q[1]; out.data[i + 2] = q[2]; out.data[i + 3] = 255; }
    g.putImageData(out, 0, 0);
    if (TINTED.size > 400) TINTED.clear();
    TINTED.set(key, cv); return cv;
  }
  // Uma peça com o meio em (x, y). `px` é o tamanho em pixels da pintura (dois por unidade): vai a folha mais perto, nunca esticada
  function bit(c, kind, x, y, px, tones, seed = 0, flip = false) {
    const t = tinted(kind, tones);
    if (!t) return false;
    const size = LADDER[kind].reduce((a, b) => Math.abs(b - px) < Math.abs(a - px) ? b : a), list = miudezas[kind].s[size], [sx, sy, w, h] = list[(seed % list.length + list.length) % list.length];
    const X = Math.round(x * 2 - w / 2) / 2, Y = Math.round(y * 2 - h / 2) / 2;
    if (!flip) c.drawImage(t, sx, sy, w, h, X, Y, w / 2, h / 2);
    else { c.save(); c.translate(X + w / 2, Y); c.scale(-1, 1); c.drawImage(t, sx, sy, w, h, 0, 0, w / 2, h / 2); c.restore(); }
    return true;
  }

  // -- o que voa em volta: cada poder solta o que é da forma dele, e a matéria do segundo elemento entra junto. São poucas peças,
  //    porque a pintura já conta quase tudo: a conta aqui faz a luz, o estouro do começo e o que cai ou sobe depois
  const FIRE = ['#fff4c0', '#ffd060', '#ff9a30', '#f05a20', '#c8301c', '#7a1a12'];
  const SPARK = {  // o que esfria: do branco à cor funda de cada elemento
    neutro: ['#ffffff', '#fff6c0', '#f0d870', '#c8a040'], brasa: ['#ffffff', '#fff4c0', '#ffb038', '#f05a20', '#a8301e'], mare: ['#ffffff', '#bfe6ff', '#7ab8f0', '#4a8ee0'],
    folha: ['#f8ffc0', '#c8f080', '#4ab05a', '#2e7a3a'], raio: ['#ffffff', '#fff8c0', '#f0c820', '#c09000'], sombra: ['#ffffff', '#d0a0ff', '#8a50c0', '#5a2e8a'], rocha: ['#ffffff', '#efe2c4', '#b8a684', '#7a6a54'],
  };
  const MIST = {  // a fumaça de cada matéria: a sombra, o corpo e a luz
    neutro: ['#b89a50', '#e8d89a', '#fff8dc'], brasa: ['#4a4248', '#6e646a', '#968c92'], mare: ['#8ab4d8', '#cfe6f6', '#ffffff'], folha: ['#3a6a3a', '#6aa050', '#b0dc88'],
    raio: ['#4a4a5a', '#74748a', '#a8a8bc'], sombra: ['#1e0e30', '#42206a', '#6e40a0'], rocha: ['#8a785c', '#bcaa88', '#e8dcc0'],
  };
  const STONE = ['#2a2420', '#5e5248', '#918472', '#d0c2a6'], EARTH = ['#2a1a0e', '#54381e', '#7e5830', '#b08850'], CHAR = ['#241410', '#54301e', '#8a4a2a', '#ffb060'], LEAF = ['#2e7a3a', '#4ab05a', '#a0e090'];
  const GLOW = { neutro: '#fff2b0', brasa: '#ff8a30', mare: '#4a9ee0', folha: '#70d070', raio: '#fff090', sombra: '#9a50e0', rocha: '#e8c890' };
  // A luz e a sombra vão atrás da pintura e o que voa vai na frente: por cima, a luz lavava o preto do Eclipse. A mesma conta corre
  // duas vezes, e cada passada desenha só a sua parte (0, tudo junto)
  let pass = 0;
  const halo = (...a) => { if (pass !== 2) petHalo(...a); }, shade = (...a) => { if (pass !== 2) petShade(...a); }, fly = (...a) => { if (pass !== 1) petParts(...a); };
  function layers(around, paint) { try { pass = 1; around(); pass = 0; paint(); pass = 2; around(); } finally { pass = 0; } }
  function matter(el, c, T, x, y, w, h, s, n = 1, seed = 300, t0 = .1, t1 = .9) {  // a matéria solta do elemento, na caixa de w × h com o pé em (x, y)
    const put = (m, o) => fly(c, T, { n: Math.round(m * n), seed, t0, t1, x, y: y - h / 2, w, h, sp: 1, ramp: SPARK[el], ...o });
    if (el === 'brasa') { put(14, { kind: 'ember', v: [14 * s, 36 * s], g: -12 * s, sway: 2, life: [.5, 1], ramp: FIRE }); put(4, { seed: seed + 1, y: y - h * .7, kind: 'fire', v: [8 * s, 22 * s], g: -18 * s, life: [.3, .55], ramp: FIRE, z: [1.8 * s, 3 * s] }); }
    else if (el === 'mare') put(15, { kind: 'drop', y: y - h * .7, sp: 2.2, v: [16 * s, 46 * s], g: 130 * s, floor: y + 2, life: [.45, .85], ramp: SPARK.mare.slice(1) });
    else if (el === 'folha') put(9, { kind: 'leaf', y: y - h * .75, sp: 2.4, v: [10 * s, 30 * s], k: 1.4, g: 14 * s, sway: 3, life: [.6, 1.1], ramp: LEAF });
    else if (el === 'raio') put(11, { kind: 'zap', sp: Math.PI * 2, v: [0, 6 * s], life: [.09, .18], z: [2.5 * s, 4.5 * s] });
    else if (el === 'sombra') { put(6, { kind: 'wisp', v: [6 * s, 18 * s], g: -6 * s, sway: 2.5, life: [.6, 1], z: [2.4 * s, 4.4 * s] }); put(8, { seed: seed + 1, kind: 'mote', v: [6 * s, 18 * s], g: -6 * s, sway: 2, life: [.5, .9] }); }
    else if (el === 'rocha') { put(8, { kind: 'chunk', y: y - h * .6, sp: 2, v: [24 * s, 62 * s], g: 200 * s, floor: y + 2, life: [.6, 1], z: [1, 2.4], ramp: STONE }); put(4, { seed: seed + 1, kind: 'dust', y, h: 2, dir: 0, sp: Math.PI * 2, flat: .3, v: [6 * s, 20 * s], k: 2, life: [.5, .9], z: [2 * s, 3 * s], grow: 4 * s, alpha: .4, ramp: MIST.rocha }); }
    else put(14, { kind: 'star', dir: Math.PI / 2, v: [2, 10 * s], g: 6 * s, life: [.4, .9] });
  }
  const FLY = {  // o que é da forma: (x, y) é o pé, T o segundo (de 0 a 1,3), m a matéria do segundo, s o tamanho
    chama(c, x, y, p, T, s, m) {
      const env = Math.min(1, T / .05) * (1 - petSeg(p, .6, .95));
      halo(c, x, y - 24 * s, 44 * s, GLOW.brasa, .45 * env); halo(c, x, y, 34 * s, '#ff6a20', .5 * env, .35);
      fly(c, T, { n: 30, seed: 11, t1: .05, x, y: y - 2, sp: 2.2, v: [60 * s, 170 * s], k: 1, g: 150 * s, floor: y + 2, life: [.3, .7], kind: 'spark', ramp: SPARK.brasa });
      fly(c, T, { n: 8, seed: 15, t1: .04, x, y: y - 2, sp: 2.4, v: [40 * s, 90 * s], g: 220 * s, floor: y + 2, life: [.7, 1.1], kind: 'chunk', ramp: CHAR, z: [1, 2] });
      fly(c, T, { n: 5, seed: 14, t0: .7, t1: 1, x, y: y - 40 * s, w: 16 * s, h: 16 * s, sp: .9, v: [8 * s, 18 * s], k: .5, g: -8 * s, life: [.5, .8], kind: 'smoke', ramp: MIST[m === 'raio' ? 'brasa' : m], z: [3 * s, 4 * s], grow: 6 * s, alpha: .5 });
      matter(m, c, T, x, y - 6 * s, 30 * s, 40 * s, s, 1, 301);
    },
    onda(c, x, y, p, T, s, m) {
      const env = Math.min(1, T / .1) * (1 - petSeg(p, .65, 1));
      halo(c, x, y - 14 * s, 42 * s, GLOW.mare, .35 * env); halo(c, x, y, 34 * s, '#7ab8f0', .3 * env, .3);
      fly(c, T, { n: 16, seed: 21, t0: .1, t1: .7, x, y: y - 40 * s, w: 24 * s, h: 8 * s, sp: 2, v: [10 * s, 34 * s], g: 130 * s, floor: y + 2, life: [.4, .7], kind: 'drop', ramp: SPARK.mare.slice(1) });
      fly(c, T, { n: 26, seed: 22, t0: .72, t1: .82, x, y: y - 4, w: 26 * s, sp: 2.2, v: [30 * s, 95 * s], g: 190 * s, floor: y + 2, life: [.35, .65], kind: 'drop', ramp: SPARK.mare.slice(1) });
      fly(c, T, { n: 7, seed: 23, t0: .72, t1: .95, x, y: y - 6 * s, w: 40 * s, h: 8 * s, sp: 1.2, v: [4 * s, 14 * s], k: 1, g: -6 * s, life: [.4, .7], kind: 'smoke', ramp: MIST.mare, z: [2.5 * s, 4 * s], grow: 6 * s, alpha: .5 });
      if (m !== 'mare') matter(m, c, T, x, y - 12 * s, 40 * s, 36 * s, s, 1, 311);
    },
    cipo(c, x, y, p, T, s, m) {
      const env = Math.min(1, T / .1) * (1 - petSeg(p, .7, 1));
      halo(c, x, y - 14 * s, 38 * s, GLOW.folha, .3 * env); halo(c, x, y, 30 * s, '#a0e090', .25 * env, .3);
      fly(c, T, { n: 14, seed: 31, t1: .12, x, y: y - 2, w: 30 * s, sp: 2, v: [30 * s, 75 * s], g: 200 * s, floor: y + 2, life: [.5, .9], kind: 'chunk', ramp: EARTH, z: [1, 2] });
      fly(c, T, { n: 5, seed: 32, t1: .12, x, y, w: 30 * s, dir: 0, sp: Math.PI * 2, flat: .3, v: [10 * s, 30 * s], k: 3, g: -4 * s, life: [.5, .8], kind: 'dust', ramp: ['#54381e', '#8a6a44', '#b89a70'], z: [2 * s, 3 * s], grow: 5 * s, alpha: .5 });
      matter('folha', c, T, x, y - 8 * s, 44 * s, 34 * s, s, m === 'folha' ? 1.4 : .5, 33, .25, 1.05);
      if (m !== 'folha') matter(m, c, T, x, y - 6 * s, 42 * s, 34 * s, s, 1, 321, .2, .95);
    },
    raio(c, x, y, p, T, s, m) {
      const on = Math.floor(T * 22) % 3 ? 1 : .45;
      halo(c, x, y - 24 * s, 64 * s, '#fff8c0', .6 * (1 - petSeg(p, 0, .4)) * on); halo(c, x, y, 36 * s, GLOW.raio, .5 * (1 - petSeg(p, 0, .65)) * on, .3);
      fly(c, T, { n: 40, seed: 41, t1: .08, x, y: y - 3, sp: 2.6, v: [60 * s, 210 * s], k: 1, g: 260 * s, floor: y + 2, life: [.2, .6], kind: 'spark', ramp: SPARK.raio });
      matter('raio', c, T, x, y - 1, 38 * s, 10 * s, s, 1, 42, .06, .95);
      fly(c, T, { n: 4, seed: 43, t0: .4, t1: .8, x, y: y - 4, w: 14 * s, sp: .8, v: [5 * s, 12 * s], g: -10 * s, life: [.5, .8], kind: 'smoke', ramp: MIST.raio, z: [2 * s, 3 * s], grow: 5 * s, alpha: .45 });
      if (m !== 'raio') matter(m, c, T, x, y - 2 * s, 34 * s, 26 * s, s, 1, 331, .04, .7);
    },
    olho(c, x, y, p, T, s, m) {
      const env = Math.min(1, T / .1) * (1 - petSeg(p, .65, 1));
      halo(c, x, y - 18 * s, 44 * s, GLOW.sombra, .4 * env); shade(c, x, y, 20 * s, 4 * s, .3 * env);
      fly(c, T, { n: 18, seed: 53, t1: .25, x, y: y - 14 * s, inward: 40 * s, swirl: 2.5, life: [.25, .4], kind: 'mote', ramp: SPARK.sombra });
      matter('sombra', c, T, x, y - 2, 44 * s, 14 * s, s, m === 'sombra' ? 1.6 : .7, 51);
      if (m !== 'sombra') matter(m, c, T, x, y - 8 * s, 40 * s, 32 * s, s, 1, 341, .15, .85);
    },
    laje(c, x, y, p, T, s, m) {
      const env = Math.min(1, T / .05) * (1 - petSeg(p, .05, .5));
      halo(c, x, y, 40 * s, GLOW.rocha, .35 * env, .35);
      fly(c, T, { n: 14, seed: 61, t1: .2, x, y: y - 2, w: 50 * s, sp: 1.8, v: [36 * s, 95 * s], g: 240 * s, floor: y + 2, life: [.6, 1.1], kind: 'chunk', ramp: STONE, z: [1, 3] });
      fly(c, T, { n: 10, seed: 62, t0: .02, t1: .3, x, y, w: 50 * s, dir: 0, sp: Math.PI * 2, flat: .3, v: [10 * s, 40 * s], k: 2, g: -5 * s, life: [.5, 1], kind: 'dust', ramp: MIST.rocha, z: [2 * s, 4 * s], grow: 7 * s, alpha: .5 });
      fly(c, T, { n: 16, seed: 63, t1: .2, x, y: y - 2, w: 46 * s, sp: 1.8, v: [40 * s, 110 * s], g: 220 * s, floor: y + 2, life: [.2, .45], kind: 'spark', ramp: SPARK.rocha });
      if (m !== 'rocha') matter(m, c, T, x, y - 6 * s, 44 * s, 28 * s, s, 1, 351, .12, .85);
    },
    estrela(c, x, y, p, T, s) {
      const cy = y - 16 * s, env = Math.min(1, T / .05) * (1 - petSeg(p, .45, 1));
      halo(c, x, cy, 46 * s, GLOW.neutro, .35 * env); halo(c, x, y, 34 * s, GLOW.neutro, .3 * env, .3);
      fly(c, T, { n: 20, seed: 1, t1: .05, x, y: cy, v: [20 * s, 80 * s], k: 3, g: 10 * s, life: [.5, 1.1], kind: 'mote', ramp: SPARK.neutro, z: [1, 2] });
      fly(c, T, { n: 18, seed: 2, t1: .04, x, y: cy, v: [60 * s, 150 * s], k: 5, g: 60 * s, life: [.2, .5], kind: 'spark', ramp: SPARK.neutro });
      matter('neutro', c, T, x, y, 52 * s, 44 * s, s, 1, 3, .1, .85);
    },
  };

  // -- o tempero do arcano (24/11/2026, o dono: "nada deve ser só visual, o visual deve refletir o real"): quem pende para o arcano
  //    solta o poder com uma parte do efeito do segundo elemento (`petpower.spiced`), e a reprise diz qual entrou. A matéria do
  //    segundo já está na pintura (é quem ele é); o tempero põe as formas dele de pé na beira do estouro, na medida do que entra
  //    de verdade: f é a fração, e a quantidade e o tamanho das formas crescem com ela
  const RIM = { neutro: ['faisca', 12, 0], brasa: ['labareda', 22, 0], mare: ['gota', 12, 3], folha: ['broto', 18, 0], raio: ['faisca', 16, 0], sombra: ['fiapo', 20, 0], rocha: ['pedra', 18, 3] };
  const toneOf = el => el === 'brasa' ? ['#c8301c', '#f05a20', '#ffb038', '#fff4c0'] : el === 'rocha' ? STONE : el === 'mare' ? ['#2a5ea8', '#4a8ee0', '#a0d0ff', '#ffffff'] : [mix(petK(el)[0], '#0a0612', .2), petK(el)[1], petK(el)[2], el === 'raio' ? '#ffffff' : petK(el)[3]];
  function spice(c, x, y, p, tk, s, el, f, hops) {
    const R = RIM[el], A = Math.min(1, f / .5), n = 2 + Math.round(4 * A), T = p * 1.3, calm = calmMotion();
    if (!R || !(f > 0)) return;
    const [kind, px, at] = R, tones = toneOf(el), gone = 1 - petSeg(p, .66, .95);
    halo(c, x, y - 4 * s, 32 * s, GLOW[el], .35 * A * gone, .4);
    petFade(c, gone, c2 => {
      for (let i = 0; i < n; i++) {
        const an = (i + .5) / n * Math.PI * 2 + .4, g = petOut(petSeg(p, .05 + .02 * i, .2 + .02 * i)), rx = 25 * s * (.9 + .2 * petN(i, 281)), size = px * s * (.75 + .25 * A) * (.8 + .4 * petN(i, 282)) * g;
        if (g <= 0 || (el === 'raio' && !calm && (tk + i) % 3 === 0)) continue;
        const live = calm ? i : kind === 'labareda' || kind === 'fiapo' ? i + Math.floor(T * 9) : kind === 'gota' ? 3 : at + (kind === 'pedra' ? 0 : i);
        bit(c2, kind, x + Math.cos(an) * rx, y + Math.sin(an) * rx * .34 - size / 4, size, tones, live, i % 2 > 0);
      }
    });
    matter(el, c, T, x, y - 2 * s, 46 * s, 14 * s, s, .7 * A, 361, .05, .8);
    if (el === 'raio' && p < .35 && (p < .12 || tk % 2)) for (const [hx, hy] of hops) bolt(c, x, y - 6 * s, hx, hy, tk + 5);  // o salto da Corrente que o tempero deu, até quem levou
  }

  function leap(c, x, y, p, tk, hops) {  // os saltos da Corrente: de um em um, com o estalo em cada um que levou
    if (!hops.length || p > .7 || (p > .4 && tk % 2)) return;
    let from = [x, y - 6];
    hops.forEach(([hx, hy], i) => {
      if (p < i * .05) return;
      bolt(c, from[0], from[1], hx, hy - 6, tk + i);
      bit(c, 'faisca', hx, hy - 6, 20, toneOf('raio'), tk + i, (tk + i) % 2 > 0);
      from = [hx, hy - 6];
    });
  }

  // O poder inteiro no chão (x, y), com p de 0 a 1 em 1,3 s: a pintura, o que voa em volta e o tempero. `hops`: em quem a Corrente saltou
  function cast(c, x, y, p, tk, s, el, { own = null, extra = null, share = 0, from = null, hops = [] } = {}) {
    const key = poderes[el] ? el : 'neutro', mine = own && own !== key && poderes[own] && own !== 'neutro' ? own : null, L = poderes[key];
    const z = sized(s)[2];
    layers(() => { if (!calmMotion() || p < .7) FLY[L.jeito](c, x, y, p, p * 1.3, z, mine || key); }, () => { power(c, x, y, p, s, key, mine, from); if (key === 'raio') leap(c, x, y, p, tk, hops); });
    if (extra && extra !== key && share > 0) spice(c, x, y, p, tk, z, extra, share, hops);
  }

  // -- o golpe de todo dia: a cabeça é do primeiro elemento, o rastro e as lascas do acerto são do segundo. A pedra vai em arco, a
  //    folha sobe um pouco, a sombra ondula, e o raio não voa: acende de ponta a ponta
  const TRAIL = { neutro: ['brilho', 9], brasa: ['labareda', 12], mare: ['gota', 9], folha: ['folha', 9], raio: ['faisca', 11], sombra: ['fiapo', 12], rocha: ['pedra', 8] };
  const ARC = { rocha: 10, folha: 4 };
  // O raio de ponta a ponta, no pixel da pintura: a beira de âmbar, o corpo amarelo e o fio branco. O curto corre em dentes miúdos; o
  // que cai de longe dobra em lances compridos com um recuo curto, engrossa em cima e solta galhos, como o do poder pintado
  function bolt(c, x0, y0, x1, y1, t, big = false) {
    const L = Math.hypot(x1 - x0, y1 - y0) || 1, far = L > 34, step = far ? Math.min(17, 8 + L / 18) : big ? 6 : 5, n = Math.max(3, Math.round(L / step)), nx = -(y1 - y0) / L, ny = (x1 - x0) / L, pts = [[x0, y0]];
    for (let i = 1; i < n; i++) {  // cada dobra vai para um lado, e o fio nunca corre reto
      const side = (i + t) % 2 ? 1 : -1, v = petN(i, 411 + t), o = side * (far ? step * (.12 + .46 * v) * (petN(i, 431 + t) < .2 ? -.6 : 1) : 1.2 + v * (big ? 5 : 3.6));
      const q = (i + (far ? (i % 2 ? .34 : -.16) : 0) + (petN(i, 421 + t) - .5) * (far ? .44 : .7)) / n;
      pts.push([x0 + (x1 - x0) * q + nx * o, y0 + (y1 - y0) * q + ny * o]);
    }
    pts.push([x1, y1]);
    const line = (ax, ay, bx, by, w0, w1 = w0) => {  // meio pixel por passo; os que ficam na mesma coluna ou na mesma linha viram um retângulo só
      const k = Math.max(1, Math.ceil(Math.max(Math.abs(bx - ax), Math.abs(by - ay)) * 2));
      let X, Y, W = 0, H = 0, was = 0;
      for (let j = 0; j <= k; j++) {
        const w = Math.max(.5, Math.round((w0 + (w1 - w0) * j / k) * 2) / 2), x = Math.round((ax + (bx - ax) * j / k - w / 2) * 2) / 2, y = Math.round((ay + (by - ay) * j / k - w / 2) * 2) / 2;
        if (w === was && x === X && W === w) { const top = Math.min(Y, y); H = Math.max(Y + H, y + w) - top; Y = top; }
        else if (w === was && y === Y && H === w) { const left = Math.min(X, x); W = Math.max(X + W, x + w) - left; X = left; }
        else { if (was) c.rect(X, Y, W, H); X = x; Y = y; W = H = was = w; }
      }
      c.rect(X, Y, W, H);
    };
    const forks = far ? [] : pts.slice(1, -1).filter((_, i) => i % 3 === t % 3).map(([x, y], i) => [[x, y], [x + (petN(i, 451 + t) - .5) * 9, y + 2 + petN(i, 461 + t) * 5]]);
    if (far) for (let i = 1; i < n; i += 2) {  // o galho sai da dobra para fora, com um cotovelo, e morre antes do chão
      const [x, y] = pts[i], out = Math.sign((x - x0 - (x1 - x0) * i / n) * nx + (y - y0 - (y1 - y0) * i / n) * ny) || 1, len = step * (.5 + .7 * petN(i, 451 + t)), dx = (x1 - x0) / L, dy = (y1 - y0) / L;
      const a = [x + nx * out * len * .6 + dx * len * .35, y + ny * out * len * .6 + dy * len * .35];
      forks.push([[x, y], a], [a, [a[0] + nx * out * len * .2 + dx * len * .7, a[1] + ny * out * len * .2 + dy * len * .7]]);
    }
    const fat = i => (big && far ? 1.45 - .7 * i / n : 1) * (far && !i && y0 > 3 ? .3 : 1);  // no meio da cena ele nasce fino; do alto dela, inteiro
    for (const [w, col] of [[big ? 2.5 : 2, '#b06a10'], [big ? 1.5 : 1, '#ffd23a'], [big ? 1 : .5, '#fffbe6']]) {
      c.fillStyle = col; c.beginPath();
      if (w > .5) for (const [a, b] of forks) line(...a, ...b, Math.max(.5, w - 1), .5);
      for (let i = 1; i < pts.length; i++) line(...pts[i - 1], ...pts[i], w * fat(i - 1), w * fat(i));
      c.fill();
    }
    return pts;
  }
  function shot(c, el, own, sx, sy, tx, ty, k, tk, crit = false) {
    const second = TRAIL[own] && own !== el ? own : el, [kind, px] = TRAIL[second], tones = toneOf(second), L = Math.hypot(tx - sx, ty - sy) || 1, big = crit ? 1.35 : 1;
    if (el === 'raio') {
      if (k > .75) return;
      const t = Math.floor(k * 5), pts = bolt(c, sx, sy, tx, ty, t, crit);
      petHalo(c, tx, ty, 12 * big, GLOW.raio, .35, 1);
      pts.forEach(([x, y], i) => { if (i % 2) bit(c, kind, x + (petN(i, 431 + t) - .5) * 6, y + (petN(i, 441 + t) - .5) * 6, px * big, tones, i + t, i % 4 > 1); });
      return;
    }
    const at = q => [sx + (tx - sx) * q, sy + (ty - sy) * q - Math.sin(Math.min(1, q) * Math.PI) * (ARC[el] || 0) + (el === 'sombra' ? Math.sin(q * 9) * 1.5 : 0)], n = crit ? 5 : 4, step = crit ? 4.4 : 3.5;
    const [x, y] = at(k), im = sheet('golpes'), beat = Math.floor(k * 6);
    petHalo(c, x, y, 11 * big, GLOW[el], .28, 1);
    for (let i = n; i >= 1; i--) {  // o rastro, colado na cabeça e mais miúdo quanto mais longe
      const q = k - (i * step + (crit ? 3 : 2)) / L, j = beat * 7 + i;
      if (q < 0) continue;
      const [bx, by] = at(q);
      bit(c, kind, bx + (petN(j, 401) - .5) * 3, by + (petN(j, 402) - .5) * 3, px * big * (1.1 - i / (n + 2)), tones, j, j % 2 > 0);
    }
    if (im) stamp(c, im, golpes[el].tiro[crit ? 1 : 0][beat % 2], x, y, { flip: tx < sx }); else petDisc(c, petK(el)[2], x, y, 2);
  }
  function hit(c, el, own, x, y, q, tk, crit = false) {  // o acerto: o clarão, o estouro, a roda que abre e o que sobra; as lascas do segundo voam para fora
    const im = sheet('golpes'), second = TRAIL[own] && own !== el ? own : el, i = q < .18 ? 0 : q < .52 ? 1 : q < .82 ? 2 : 3, big = crit ? 1.4 : 1;
    petHalo(c, x, y, 17 * big, GLOW[el] || '#ffffff', .35 * (1 - q), 1);
    if (im && golpes[el]) { const a0 = c.globalAlpha; c.globalAlpha = a0 * (i < 3 ? 1 : 1 - (q - .82) / .25); stamp(c, im, golpes[el].acerto[crit ? 1 : 0][i], x, y); c.globalAlpha = a0; }
    if (!TRAIL[second] || calmMotion()) return;
    const [kind, px] = TRAIL[second], tones = toneOf(second), n = crit ? 7 : 4, seed = Math.round(x * 3 + y * 7), d = petOut(q) * 12 * big + 3;
    for (let j = 0; j < n; j++) {
      const a = (j + petN(j, seed)) / n * Math.PI * 2, r = d * (.7 + .5 * petN(j, seed + 1));
      bit(c, kind, x + Math.cos(a) * r, y + Math.sin(a) * r * .8 + 7 * q * q, px * big * (1.05 - .6 * q), tones, j + Math.floor(q * 4), Math.cos(a) < 0);
    }
  }

  // -- o combo: dois soltam juntos. As duas cabeças giram para o meio puxando a matéria de cada uma, encontram-se no clarão, e o que nasce
  //    é o desenho próprio do par, que conta o nome e a regra dele (`petpower._PAIRS`): o Vapor é a poça que ferve, a Muralha é pedra
  //    amarrada em raiz, o Eclipse é o sol negro. Dois iguais fazem a ressonância, e com a Estrela cai a Estrela cadente. p vai de 0 a 1 em
  //    1,6 s: o encontro até 0,2, e o desenho do par (q) dali até o fim
  const SPANS = [[1.15, '', 1.2], [.85, '-m', .96], [0, '-p', .75]];  // do tamanho pedido para a folha, como no poder
  const TURNS = {  // o jeito de cada desenho se mexer: `sobe`, sai do chão; `ginga`, quanto cada altura vai para o lado; `paira`, flutua; `treme`; `pisca`, vira de lado
    vapor: { sobe: true, ginga: (v, t) => Math.sin(v * 5 - t * 6) * 1.6 * v }, chama: { sobe: true, ginga: (v, t) => Math.sin(v * 8 - t * 13) * 1.8 * v * v },
    cipo: { sobe: true, ginga: (v, t) => Math.sin(v * 3 + t * 5) * 1.8 * v * v }, laje: { sobe: true, treme: .3 }, vaga: { sobe: true, ginga: (v, t) => Math.sin(v * 4 - t * 8) * 1.4 * v },
    estouro: { treme: .8 }, poco: { gira: 7 }, paira: { paira: t => Math.sin(t * 5) * 1.5 }, tomba: { paira: t => Math.sin(t * 9) * 1.2, cai: .45 }, nuvem: { paira: t => Math.sin(t * 4) * 1.2, ginga: (v, t) => Math.sin(v * 6 + t * 5) * 1.6 },
    pisca: { pisca: 11 }, estala: { gira: 9 }, cadente: {},
  };
  function meet(c, x, y, p, tk, a, b, z) {  // as duas forças: as cabeças em espiral para o meio, com o rastro da matéria e a luz no chão, e o clarão do encontro
    const g = petSeg(p, 0, .2), cy = y - 13 * z, T = p * 1.6, im = sheet('golpes');
    const at = (v, off) => { const ang = off + v * 4.6, d = (1 - petOut(v)) * 30 * z + 1; return [x + Math.cos(ang) * d, cy + Math.sin(ang) * d * .5]; };
    if (g < 1) [[a, Math.PI], [b, 0]].forEach(([el, off]) => {
      const [X, Y] = at(g, off), [kind, px] = TRAIL[el] || TRAIL.neutro, tones = toneOf(el), G = golpes[el] || golpes.neutro, head = G.tiro[1]?.length ? G.tiro[1][tk % 2] : G.acerto[0][1];
      petHalo(c, X, y, 20 * z, GLOW[el], .4, .35);
      for (let i = 7; i >= 1; i--) { const v = g - i * .06, j = i + tk * 3; if (v < 0) continue; const [bx, by] = at(v, off); bit(c, kind, bx + (petN(j, 541) - .5) * 4, by + (petN(j, 542) - .5) * 4, px * 1.7 * (1.1 - i / 9), tones, j, j % 2 > 0); }
      petHalo(c, X, Y, 18 * z, GLOW[el], .55, 1); if (im) stamp(c, im, head, X, Y);
    });
    const boom = petSeg(p, .14, .2) * (1 - petSeg(p, .2, .33));
    petHalo(c, x, cy, 38 * z, mix(GLOW[a], GLOW[b], .5), .5 * boom, .9); petHalo(c, x, cy, 15 * z, '#fffbe8', .8 * boom, 1);
    for (const [el, n] of [[a, 0], [b, 1]]) {  // no encontro, a matéria das duas voa para todo lado e corre no chão
      const [kind, px] = TRAIL[el] || TRAIL.neutro, tones = toneOf(el), q = petSeg(T, .29, .76);
      petParts(c, T, { n: 22, seed: 73 + n, t0: .28, t1: .32, x, y: cy, v: [50 * z, 150 * z], k: 2, g: 90 * z, floor: y + 2, life: [.25, .6], kind: 'spark', ramp: SPARK[el] || SPARK.neutro });
      if (q > 0 && q < 1) for (let i = 0; i < 8; i++) {  // cada uma no seu passo: saindo juntas, viravam uma roda de ícones
        const h = j => petN(i, 551 + n * 7 + j), an = (i + n * .5 + (h(0) - .5) * .9) / 8 * Math.PI * 2, R = (5 + 38 * petOut(q)) * z * (.45 + .65 * h(1)), up = (3 + 11 * h(2)) * z * Math.sin(Math.PI * Math.min(1, q * 1.2));
        bit(c, kind, x + Math.cos(an) * R, y + Math.sin(an) * R * .4 - up, px * (1.2 + 1.1 * h(3)) * (1 - q * .7), tones, i + Math.floor(T * 9 + h(1) * 3), Math.cos(an) < 0);
      }
    }
  }
  // O que voa em volta de cada desenho (T em segundos, de 0 a 1,6; o desenho começa em 0,32): poucas peças, no caminho que a pintura pede
  const MUD = ['#2a1c10', '#5a4024', '#7a5a34', '#b8905e'], LAVA = ['#3a0e08', '#a8301e', '#ff9030', '#ffe070'], PETAL = ['#b03a68', '#f078a0', '#ffc8dc'];
  const SPARKLE = {
    'brasa+mare'(c, x, y, p, T, z, env) {
      halo(c, x, y - 4 * z, 44 * z, '#ff9a50', .4 * env, .5);
      fly(c, T, { n: 16, seed: 81, t0: .5, t1: 1.4, x, y: y - 26 * z, w: 34 * z, h: 14 * z, sp: 1.6, v: [6 * z, 18 * z], g: -10 * z, life: [.5, .9], kind: 'smoke', ramp: ['#8ea4b8', '#d8e4ee', '#ffffff'], z: [3 * z, 5 * z], grow: 6 * z, alpha: .75 });
      fly(c, T, { n: 14, seed: 82, t0: .4, t1: 1.3, x, y: y - 8 * z, w: 30 * z, sp: 1.4, v: [24 * z, 54 * z], g: 150 * z, floor: y + 2, life: [.3, .6], kind: 'drop', ramp: ['#ffffff', '#a0d0ff', '#4a8ee0'] });
    },
    'brasa+folha'(c, x, y, p, T, z, env) {
      halo(c, x, y - 14 * z, 48 * z, '#ff8a30', .45 * env); halo(c, x, y, 38 * z, '#ff6a20', .4 * env, .3);
      fly(c, T, { n: 34, seed: 91, t0: .35, t1: 1.4, x, y: y - 18 * z, w: 48 * z, h: 16 * z, sp: .9, v: [14 * z, 42 * z], g: -14 * z, sway: 2, life: [.5, 1], kind: 'ember', ramp: FIRE });
      fly(c, T, { n: 10, seed: 92, t0: .4, t1: 1.3, x, y: y - 26 * z, w: 46 * z, h: 10 * z, sp: 1.2, v: [10 * z, 30 * z], g: -8 * z, sway: 3, life: [.6, 1], kind: 'leaf', ramp: ['#c8301c', '#f05a20', '#ffb038'] });
      fly(c, T, { n: 7, seed: 93, t0: 1, t1: 1.45, x, y: y - 24 * z, w: 40 * z, h: 10 * z, sp: .9, v: [6 * z, 14 * z], g: -8 * z, life: [.4, .7], kind: 'smoke', ramp: MIST.brasa, z: [3 * z, 5 * z], grow: 6 * z, alpha: .55 });
    },
    'brasa+raio'(c, x, y, p, T, z, env, tk) {
      const cy = y - 22 * z, pop = .32 + .44 * 1.28;
      halo(c, x, cy, 52 * z, '#ffe0a0', .5 * env * (tk % 2 ? 1 : .75)); shade(c, x, y + 1, 16 * z, 3 * z, .4 * (1 - petSeg(p, .7, .8)));
      fly(c, T, { n: 18, seed: 101, t0: .36, t1: pop, x, y: cy, inward: 34 * z, swirl: 4, life: [.25, .45], kind: 'mote', ramp: ['#ffffff', '#fff090', '#ffb04a'] });
      fly(c, T, { n: 46, seed: 102, t0: pop, t1: pop + .04, x, y: cy, v: [70 * z, 210 * z], k: 2, g: 120 * z, floor: y + 2, life: [.3, .75], kind: 'spark', ramp: ['#ffffff', '#fff090', '#ffb04a', '#e0563a'] });
      fly(c, T, { n: 14, seed: 103, t0: .5, t1: 1.35, x, y: cy, w: 56 * z, h: 40 * z, v: [0, 5], life: [.08, .16], kind: 'zap', ramp: SPARK.raio, z: [3 * z, 5 * z] });
      fly(c, T, { n: 10, seed: 104, t0: 1.15, t1: 1.35, x, y: y - 8 * z, w: 30 * z, h: 8 * z, sp: 1.4, v: [8 * z, 18 * z], g: -10 * z, life: [.3, .5], kind: 'smoke', ramp: MIST.brasa, z: [3 * z, 5 * z], grow: 6 * z, alpha: .55 });
    },
    'brasa+sombra'(c, x, y, p, T, z, env) {
      halo(c, x, y - 16 * z, 46 * z, '#a050ff', .4 * env); halo(c, x, y - 16 * z, 26 * z, '#ff9a40', .25 * env);
      fly(c, T, { n: 26, seed: 111, t0: .35, t1: 1.4, x, y: y - 14 * z, w: 44 * z, h: 20 * z, sp: .7, v: [6 * z, 18 * z], g: -10 * z, sway: 3, life: [.5, .9], kind: 'mote', ramp: ['#ffffff', '#ffb04a', '#d0a0ff', '#8a50c0'] });
      fly(c, T, { n: 9, seed: 112, t0: .35, t1: 1.35, x, y: y - 6 * z, w: 42 * z, h: 6 * z, sp: .8, v: [8 * z, 18 * z], g: -8 * z, sway: 2, life: [.6, 1], kind: 'wisp', ramp: SPARK.sombra, z: [3 * z, 5 * z] });
    },
    'brasa+rocha'(c, x, y, p, T, z, env) {
      halo(c, x, y - 8 * z, 46 * z, '#ff7a30', .5 * env, .55); halo(c, x, y, 34 * z, '#ffb040', .35 * env, .3);
      fly(c, T, { n: 26, seed: 121, t0: .35, t1: 1.35, x, y: y - 12 * z, w: 30 * z, h: 8 * z, sp: 1, v: [16 * z, 44 * z], g: -12 * z, sway: 2, life: [.5, 1], kind: 'ember', ramp: FIRE });
      fly(c, T, { n: 13, seed: 122, t0: .4, t1: 1.05, x, y: y - 14 * z, w: 16 * z, sp: 1.5, v: [44 * z, 98 * z], g: 220 * z, floor: y + 2, life: [.7, 1.1], kind: 'chunk', ramp: LAVA, z: [1, 2.6] });
      fly(c, T, { n: 7, seed: 123, t0: 1, t1: 1.45, x, y: y - 10 * z, w: 32 * z, h: 6 * z, sp: .8, v: [6 * z, 14 * z], g: -8 * z, life: [.4, .7], kind: 'smoke', ramp: MIST.brasa, z: [3 * z, 5 * z], grow: 6 * z, alpha: .55 });
    },
    'folha+mare'(c, x, y, p, T, z, env) {
      halo(c, x, y - 8 * z, 44 * z, '#90c060', .35 * env, .5);
      fly(c, T, { n: 14, seed: 131, t0: .4, t1: 1.35, x, y: y - 12 * z, w: 40 * z, h: 12 * z, sp: .8, v: [6 * z, 16 * z], g: -6 * z, sway: 2, life: [.4, .8], kind: 'drop', ramp: ['#f0ffd0', '#b8e088', '#6aa050'] });
      fly(c, T, { n: 16, seed: 132, t0: .4, t1: 1.05, x, y: y - 6 * z, w: 34 * z, sp: 1.8, v: [30 * z, 70 * z], g: 180 * z, floor: y + 2, life: [.4, .7], kind: 'drop', ramp: ['#d8f0b0', '#8ab060', '#4a7038'] });
      fly(c, T, { n: 8, seed: 133, t0: .4, t1: 1.3, x, y: y - 3, w: 50 * z, h: 4 * z, dir: 0, flat: .3, v: [3 * z, 10 * z], g: -5 * z, life: [.7, 1.1], kind: 'dust', ramp: ['#2a3a20', '#5a7040', '#9ab070'], z: [3 * z, 5 * z], grow: 6 * z, alpha: .5 });
    },
    'folha+raio'(c, x, y, p, T, z, env, tk) {
      halo(c, x, y - 20 * z, 44 * z, '#f0f070', .45 * env * (tk % 2 ? 1 : .6));
      fly(c, T, { n: 20, seed: 141, t0: .4, t1: 1.35, x, y: y - 20 * z, w: 38 * z, h: 34 * z, v: [0, 6], life: [.08, .17], kind: 'zap', ramp: SPARK.raio, z: [3 * z, 5.5 * z] });
      fly(c, T, { n: 26, seed: 142, t0: .4, t1: 1.3, x, y: y - 22 * z, w: 26 * z, h: 24 * z, v: [20 * z, 70 * z], k: 3, g: 80 * z, life: [.15, .4], kind: 'spark', ramp: SPARK.raio });
      fly(c, T, { n: 9, seed: 143, t0: .45, t1: 1.3, x, y: y - 30 * z, w: 34 * z, h: 12 * z, dir: Math.PI / 2, sp: 1.6, v: [6 * z, 16 * z], g: 12 * z, sway: 3, life: [.5, .9], kind: 'leaf', ramp: LEAF });
    },
    'folha+sombra'(c, x, y, p, T, z, env) {
      halo(c, x, y - 12 * z, 44 * z, '#8a50c0', .4 * env);
      fly(c, T, { n: 18, seed: 151, t0: .4, t1: 1.4, x, y: y - 14 * z, w: 44 * z, h: 24 * z, sp: .8, v: [6 * z, 16 * z], g: -8 * z, sway: 2, life: [.5, 1], kind: 'mote', ramp: SPARK.sombra });
      fly(c, T, { n: 12, seed: 152, t0: .55, t1: 1.4, x, y: y - 28 * z, w: 40 * z, h: 14 * z, dir: Math.PI / 2, sp: 1.6, v: [6 * z, 16 * z], g: 12 * z, sway: 3, life: [.5, .9], kind: 'leaf', ramp: ['#5a2e8a', '#9a50e0', '#e0b0ff'] });
    },
    'folha+rocha'(c, x, y, p, T, z, env) {
      halo(c, x, y, 40 * z, '#e8dcc0', .35 * env * (1 - petSeg(p, .2, .6)), .35);
      fly(c, T, { n: 16, seed: 161, t0: .33, t1: .7, x, y: y - 2, w: 50 * z, sp: 1.8, v: [34 * z, 88 * z], g: 240 * z, floor: y + 2, life: [.6, 1], kind: 'chunk', ramp: STONE, z: [1, 3] });
      fly(c, T, { n: 13, seed: 162, t0: .33, t1: .75, x, y, w: 50 * z, dir: 0, flat: .3, v: [12 * z, 42 * z], k: 2, g: -5 * z, life: [.5, 1], kind: 'dust', ramp: MIST.rocha, z: [2.4 * z, 4 * z], grow: 8 * z, alpha: .65 });
      fly(c, T, { n: 9, seed: 163, t0: .5, t1: 1.3, x, y: y - 28 * z, w: 44 * z, h: 10 * z, dir: Math.PI / 2, sp: 1.4, v: [4 * z, 12 * z], g: 12 * z, sway: 3, life: [.5, .9], kind: 'leaf', ramp: LEAF });
    },
    'raio+mare'(c, x, y, p, T, z, env, tk) {
      halo(c, x, y - 6 * z, 46 * z, '#fff090', .4 * env * (tk % 2 ? 1 : .55), .5); halo(c, x, y, 38 * z, '#4a9ee0', .35 * env, .3);
      fly(c, T, { n: 18, seed: 171, t0: .4, t1: 1.4, x, y: y - 6 * z, w: 52 * z, h: 14 * z, v: [0, 6], life: [.08, .17], kind: 'zap', ramp: SPARK.raio, z: [3 * z, 5.5 * z] });
      fly(c, T, { n: 22, seed: 172, t0: .36, t1: 1.15, x, y: y - 4, w: 44 * z, h: 6 * z, sp: 1.6, v: [28 * z, 74 * z], g: 180 * z, floor: y + 2, life: [.35, .7], kind: 'drop', ramp: SPARK.mare });
    },
    'mare+sombra'(c, x, y, p, T, z, env) {
      halo(c, x, y - 10 * z, 46 * z, '#5a60e0', .35 * env, .55);
      fly(c, T, { n: 34, seed: 181, t0: .33, t1: 1.35, x, y: y - 11 * z, inward: 46 * z, swirl: 5, life: [.45, .8], kind: 'mote', ramp: ['#ffffff', '#bfe6ff', '#8a50c0', '#3a1a5a'] });
      fly(c, T, { n: 11, seed: 182, t0: .36, t1: 1.3, x, y: y - 11 * z, inward: 42 * z, swirl: 4, life: [.4, .7], kind: 'wisp', ramp: SPARK.sombra, z: [2.6 * z, 4.4 * z] });
    },
    'rocha+mare'(c, x, y, p, T, z) {
      fly(c, T, { n: 15, seed: 191, t0: .34, t1: .95, x, y: y - 10 * z, w: 20 * z, sp: 1.9, v: [36 * z, 96 * z], g: 220 * z, floor: y + 2, life: [.5, .9], kind: 'chunk', ramp: MUD, z: [1, 3] });
      fly(c, T, { n: 22, seed: 192, t0: .34, t1: 1.05, x, y: y - 10 * z, w: 24 * z, sp: 2, v: [34 * z, 88 * z], g: 200 * z, floor: y + 2, life: [.4, .8], kind: 'drop', ramp: ['#d8b080', '#8a6238', '#5a4024'] });
      fly(c, T, { n: 7, seed: 193, t0: .36, t1: .9, x, y, w: 44 * z, dir: 0, flat: .3, v: [10 * z, 28 * z], k: 2, life: [.5, .9], kind: 'dust', ramp: ['#4a3420', '#7a5a34', '#b8905e'], z: [2.4 * z, 4 * z], grow: 6 * z, alpha: .55 });
    },
    'raio+sombra'(c, x, y, p, T, z, env, tk) {
      const cy = y - 25 * z;
      halo(c, x, cy, 46 * z, '#fff090', .5 * env * (tk % 3 ? 1 : .6), 1);
      fly(c, T, { n: 30, seed: 201, t0: .4, t1: 1.3, x, y: cy, v: [30 * z, 90 * z], k: 3, life: [.25, .5], kind: 'spark', ramp: ['#ffffff', '#fff8c0', '#f0c820'] });
      fly(c, T, { n: 10, seed: 202, t0: .45, t1: 1.4, x, y: cy + 4 * z, w: 34 * z, h: 10 * z, dir: Math.PI / 2, sp: 1.2, v: [6 * z, 18 * z], g: 16 * z, sway: 2, life: [.5, .9], kind: 'wisp', ramp: SPARK.sombra, z: [2.6 * z, 4.4 * z] });
    },
    'rocha+raio'(c, x, y, p, T, z, env, tk) {
      const slam = .32 + .45 * 1.28;
      halo(c, x, y - 18 * z, 42 * z, '#fff090', .45 * env * (tk % 2 ? 1 : .65)); shade(c, x, y + 1, 12 * z, 3, .45 * (1 - petSeg(T, slam - .05, slam)));
      fly(c, T, { n: 20, seed: 211, t0: .32, t1: slam, x, y: y - 20 * z, inward: 48 * z, swirl: 1.5, life: [.3, .55], kind: 'chunk', ramp: STONE, z: [1, 2.6] });
      fly(c, T, { n: 30, seed: 212, t0: slam, t1: slam + .04, x, y: y - 3, sp: 2.4, v: [50 * z, 150 * z], k: 1, g: 220 * z, floor: y + 2, life: [.2, .6], kind: 'spark', ramp: SPARK.raio });
      fly(c, T, { n: 11, seed: 213, t0: slam, t1: slam + .08, x, y, w: 14 * z, dir: 0, flat: .3, v: [24 * z, 60 * z], k: 3, life: [.45, .8], kind: 'dust', ramp: MIST.rocha, z: [2.6 * z, 4.4 * z], grow: 7 * z, alpha: .65 });
    },
    'rocha+sombra'(c, x, y, p, T, z, env) {
      halo(c, x, y - 14 * z, 44 * z, '#9a50e0', .4 * env);
      fly(c, T, { n: 22, seed: 221, t0: .4, t1: 1.4, x, y: y - 12 * z, w: 40 * z, h: 12 * z, sp: .5, v: [12 * z, 28 * z], g: -6 * z, sway: 3, life: [.5, 1], kind: 'mote', ramp: SPARK.sombra });
      fly(c, T, { n: 7, seed: 222, t0: .45, t1: 1.3, x, y: y - 14 * z, w: 36 * z, h: 8 * z, sp: .6, v: [10 * z, 22 * z], g: -6 * z, sway: 2, life: [.6, 1], kind: 'wisp', ramp: SPARK.sombra, z: [3 * z, 4.8 * z] });
      fly(c, T, { n: 10, seed: 223, t0: .33, t1: .6, x, y: y - 2, w: 40 * z, sp: 1.6, v: [30 * z, 70 * z], g: 220 * z, floor: y + 2, life: [.6, 1], kind: 'chunk', ramp: ['#1a1210', '#3a2a24', '#5a4a40', '#8a7a70'], z: [1, 2.6] });
    },
    'brasa+brasa'(c, x, y, p, T, z, env) {
      halo(c, x, y - 22 * z, 52 * z, '#ff8a30', .5 * env, .9); halo(c, x, y, 38 * z, '#ff6a20', .45 * env, .32);
      fly(c, T, { n: 34, seed: 231, t0: .35, t1: 1.4, x, y: y - 14 * z, w: 34 * z, h: 24 * z, sp: 1, v: [20 * z, 56 * z], g: -14 * z, sway: 2, life: [.5, 1], kind: 'ember', ramp: FIRE });
      fly(c, T, { n: 8, seed: 232, t0: .5, t1: 1.35, x, y: y - 30 * z, w: 24 * z, h: 12 * z, sp: 1.2, v: [10 * z, 28 * z], g: -20 * z, life: [.3, .6], kind: 'fire', ramp: FIRE, z: [2 * z, 3.4 * z] });
    },
    'mare+mare'(c, x, y, p, T, z, env) {
      const crash = .32 + .44 * 1.28;
      halo(c, x, y - 16 * z, 48 * z, GLOW.mare, .35 * env);
      fly(c, T, { n: 12, seed: 241, t0: .5, t1: crash, x, y: y - 34 * z, w: 34 * z, h: 8 * z, sp: 2, v: [10 * z, 34 * z], g: 130 * z, floor: y + 2, life: [.4, .7], kind: 'drop', ramp: SPARK.mare });
      fly(c, T, { n: 34, seed: 242, t0: crash, t1: crash + .1, x, y: y - 14 * z, w: 20 * z, h: 14 * z, sp: 2.2, v: [40 * z, 120 * z], g: 190 * z, floor: y + 2, life: [.4, .8], kind: 'drop', ramp: SPARK.mare });
    },
    'folha+folha'(c, x, y, p, T, z, env) {
      halo(c, x, y - 30 * z, 40 * z, '#ffb0d0', .35 * env); halo(c, x, y, 34 * z, GLOW.folha, .3 * env, .32);
      fly(c, T, { n: 9, seed: 251, t0: .33, t1: .5, x, y: y - 2, w: 34 * z, sp: 1.8, v: [30 * z, 74 * z], g: 220 * z, floor: y + 2, life: [.5, .9], kind: 'chunk', ramp: EARTH, z: [1, 2.6] });
      fly(c, T, { n: 14, seed: 252, t0: .6, t1: 1.4, x, y: y - 36 * z, w: 34 * z, h: 12 * z, sp: 3, v: [10 * z, 30 * z], k: 1.4, g: 16 * z, sway: 3, life: [.6, 1], kind: 'leaf', ramp: PETAL });
    },
    'raio+raio'(c, x, y, p, T, z, env, tk) {
      halo(c, x, y - 24 * z, 60 * z, '#fff8c0', .5 * env * (tk % 2 ? 1 : .5), 1); halo(c, x, y, 40 * z, GLOW.raio, .5 * env, .32);
      fly(c, T, { n: 40, seed: 261, t0: .36, t1: .9, x, y: y - 3, sp: 2.6, v: [60 * z, 210 * z], k: 1, g: 260 * z, floor: y + 2, life: [.2, .6], kind: 'spark', ramp: SPARK.raio });
      fly(c, T, { n: 18, seed: 262, t0: .4, t1: 1.45, x, y: y - 3 * z, w: 54 * z, h: 12 * z, v: [0, 6], life: [.08, .17], kind: 'zap', ramp: SPARK.raio, z: [3 * z, 5.5 * z] });
    },
    'sombra+sombra'(c, x, y, p, T, z, env) {
      halo(c, x, y - 18 * z, 50 * z, GLOW.sombra, .4 * env); shade(c, x, y, 18 * z, 3 * z, .35 * env);
      fly(c, T, { n: 22, seed: 271, t0: .33, t1: .9, x, y: y - 18 * z, inward: 46 * z, swirl: 3, life: [.35, .6], kind: 'mote', ramp: SPARK.sombra });
      fly(c, T, { n: 11, seed: 272, t0: .45, t1: 1.4, x, y: y - 16 * z, w: 50 * z, h: 24 * z, sp: 1.6, v: [8 * z, 22 * z], g: -6 * z, sway: 3, life: [.6, 1], kind: 'wisp', ramp: SPARK.sombra, z: [3 * z, 5 * z] });
    },
    'rocha+rocha'(c, x, y, p, T, z, env) {
      halo(c, x, y, 44 * z, GLOW.rocha, .4 * env * (1 - petSeg(p, .2, .6)), .35);
      fly(c, T, { n: 20, seed: 281, t0: .33, t1: .9, x, y: y - 3, w: 44 * z, sp: 1.8, v: [44 * z, 112 * z], g: 240 * z, floor: y + 2, life: [.6, 1.1], kind: 'chunk', ramp: STONE, z: [1.2, 3.6] });
      fly(c, T, { n: 14, seed: 282, t0: .33, t1: .8, x, y, w: 48 * z, dir: 0, flat: .3, v: [14 * z, 50 * z], k: 2, g: -5 * z, life: [.5, 1], kind: 'dust', ramp: MIST.rocha, z: [2.6 * z, 4.4 * z], grow: 8 * z, alpha: .65 });
    },
    neutro(c, x, y, p, T, z, env) {  // a Estrela cadente: o rastro na queda e as estrelinhas que ela levanta; a matéria do outro vem por cima (`combo`)
      const at = tt => { const f = petSeg(tt / 1.6, 0, .24) ** 1.5; return [x + 46 * z * (1 - f), y - 62 * z * (1 - f) - 4]; };
      if (T < .384) { const [sx, sy] = at(T); halo(c, sx, sy, 24 * z, GLOW.neutro, .55, 1); } else halo(c, x, y - 14 * z, 48 * z, GLOW.neutro, .45 * env);
      fly(c, T, { n: 30, seed: 290, t1: .37, at, w: 4 * z, h: 4 * z, v: [4 * z, 16 * z], g: 20 * z, life: [.25, .5], kind: 'mote', ramp: SPARK.neutro });
      fly(c, T, { n: 26, seed: 291, t0: .4, t1: .5, x, y: y - 8 * z, v: [30 * z, 110 * z], k: 2.5, g: 40 * z, life: [.4, .9], kind: 'mote', ramp: SPARK.neutro, z: [1, 2] });
      fly(c, T, { n: 18, seed: 292, t0: .4, t1: 1.4, x, y: y - 14 * z, w: 54 * z, h: 30 * z, dir: Math.PI / 2, v: [2, 10 * z], g: 6 * z, life: [.4, .8], kind: 'star', ramp: SPARK.neutro });
    },
  };
  const comboKey = (a, b) => { const fix = e => golpes[e] ? e : 'neutro', both = [fix(a), fix(b)]; return both.includes('neutro') ? 'neutro' : combos[both.join('+')] ? both.join('+') : `${both[1]}+${both[0]}`; };
  function combo(c, x, y, p, tk, a, b, s) {
    if (p < 0 || p > 1) return;
    const key = comboKey(a, b), L = combos[key], [, tail, z] = SPANS.find(([from]) => s >= from), im = L && sheet(L.folha + tail), W = TURNS[L?.jeito] || {}, calm = calmMotion(), q = petSeg(p, .2, 1), t = q * 1.28, T = p * 1.6;
    const el = key === 'neutro' ? (a !== 'neutro' && poderes[a] ? a : b !== 'neutro' && poderes[b] ? b : 'neutro') : null, [e1, e2] = key === 'neutro' ? ['neutro', el] : key.split('+');
    if (!calm && key !== 'neutro') meet(c, x, y, p, tk, e1, e2, z);
    layers(() => { if (!calm) SPARKLE[key]?.(c, x, y, p, T, z, 1 - petSeg(p, .75, 1), tk); }, () => {
      const fall = key === 'neutro' && !calm ? petSeg(p, 0, .24) ** 1.5 : 1;  // a Estrela cadente vem do alto, à direita, e só então estoura
      if (!im || (q <= 0 && fall >= 1)) return;
      const Q = L['q' + tail], i = calm ? (q < .7 ? 1 : 3) : fall < 1 || (q < .1 && key !== 'neutro') ? 0 : q < .44 ? 1 : q < .78 ? 2 : 3, tall = Math.min(1, Q[0][3] / Q[1][3]);
      const sink = !W.sobe || calm ? 0 : i === 0 ? .7 * (1 - petOut(q / .1)) : i === 1 ? (1 - tall) * (1 - petOut(petSeg(q, .1, .26))) : i === 3 ? .5 * petSeg(q, .9, 1) : 0;
      let X = x, Y = y;
      if (W.treme && q < W.treme && !calm) X += (Math.floor(t * 30) % 2 ? .5 : -.5) * (q < .3 ? 2 : 1);
      if (W.paira && !calm && !(W.cai && q > W.cai)) Y += W.paira(t);
      if (fall < 1) { X += 46 * z * (1 - fall); Y -= 62 * z * (1 - fall) + 4; }
      const flip = !calm && (W.pisca ? Math.floor(t * W.pisca) % 2 > 0 : W.gira ? Math.floor(t * W.gira) % 2 > 0 : false);
      petFade(c, (W.sobe || calm || fall < 1 ? 1 : petSeg(q, 0, .06) + .2) * (1 - petSeg(q, .88, 1)), c2 => stamp(c2, im, Q[i], X, Y, { sink, flip, way: calm || i === 3 ? null : W.ginga, t }));
    });
    if (!calm && el && el !== 'neutro') matter(el, c, T, x, y - 4 * z, 50 * z, 30 * z, z, 1.6, 571, .4, 1.3);
  }

  // -- as habilidades da build. Cada uma tem até quatro camadas: `floor`, o que fica no chão embaixo de todos; `back` e `front`, atrás e na
  //    frente do corpo; `air`, por cima. Recebem o pé (x, y), o alto da cabeça, u (os segundos desde a hora do registro; antes dela,
  //    negativo) e, em o: end (os segundos até acabar), half (a meia largura do corpo), el e own (os dois elementos), friend, foe, land,
  //    area, dir, tk, calm e seed (`petAbilityLayer`). As peças grandes e os sinais são pintura (`habilidades`); o que voa são as miudezas
  const RAGE = ['#5a0814', '#b81c24', '#f4503a', '#ffd8a8'], STEAM = ['#8a4a50', '#d8a49c', '#f8e0d4', '#ffffff'], AID = ['#0f4a3c', '#2f9a78', '#7ee0b8', '#eafff4'], AMBER = ['#5a3208', '#c87820', '#ffb83a', '#fff0b8'], GOLD = ['#8a5a10', '#e0a020', '#ffe066', '#ffffff'];
  const half = ([x, y, w, h, dx, dy], side) => side < 0 ? [x, y, w, -dy, dx, dy] : [x, y - dy, w, h + dy, dx, 0];  // só a metade de lá (-1) ou a de cá (1) de uma roda no chão
  function piece(c, name, x, y, i = 0, o = {}) {  // uma peça pintada com a âncora em (x, y): o meio, ou o pé
    const own = habilidades[name], q = (own || armas[name])?.[i], im = q && sheet(own ? 'habilidades' : 'armas');
    if (im) stamp(c, im, o.side ? half(q, o.side) : q, x, y, o);
    return !!im;
  }
  // O que sobe em volta do corpo enquanto um modo dura: as peças nascem no pé, sobem coladas na silhueta e se desfazem. Quem está atrás
  // do corpo (side -1) sai antes dele, e quem está na frente fica baixo, para não tapar o rosto
  function rise(c, x, y, top, wide, T, side, calm, { kind, tones, n = 14, px = 20, seed = 1, speed = 1.2, other = null }) {
    for (let i = 0; i < n; i++) {
      const a = (i + petN(i, seed) * .6) / n * Math.PI * 2, sn = Math.sin(a), edge = Math.abs(Math.cos(a));
      if ((sn < 0 ? -1 : 1) !== side) continue;
      const p = calm ? petN(i, seed + 1) * .5 : (T * speed * (.8 + .4 * petN(i, seed + 2)) + petN(i, seed + 1)) % 1, up = (y - top) * (side < 0 ? 1.15 : .3 + .8 * edge ** 3);
      const size = px * (.55 + .55 * Math.sin(Math.PI * Math.min(1, p * 1.5))) * (1 - .6 * petSeg(p, .6, 1)), [k, cols] = other && i % 3 === 2 ? other : [kind, tones];
      const still = k === 'pedra' || k === 'gota' ? i : i + Math.floor(T * 9);
      bit(c, k, x + Math.cos(a) * (wide + 1) * (1 - .25 * p), y + sn * 3.5 - p * up, size, cols, still, (i + Math.floor(T * 7)) % 2 > 0);
    }
  }
  function ribbon(c, x, y, rx, ry, tones, T, { side = 0, wave = 1.2, alpha = 1, part = 1 } = {}) {  // uma fita de luz em volta de um ponto, que ondula; `part`, quanto dela já fechou
    const n = Math.round(rx * 9), a0 = c.globalAlpha;
    for (let i = 0; i < n * part; i++) {
      const a = i / n * Math.PI * 2 - Math.PI * .5, sn = Math.sin(a);
      if (side && (sn < 0 ? -1 : 1) !== side) continue;
      const X = x + Math.cos(a) * rx, Y = y + sn * ry + Math.sin(a * 5 + T * 5) * wave;
      c.globalAlpha = a0 * alpha * .7; petPx(c, tones[1], X, Y + .5, 1, 1);
      c.globalAlpha = a0 * alpha; petPx(c, Math.cos(a + .8) < -.2 ? tones[3] : tones[2], X, Y, 1, .5);
    }
    c.globalAlpha = a0;
  }
  function lance(c, x0, y0, x1, y1, from, tones) {  // o tiro que passou: um risco de luz que engrossa até a ponta; `from`, de onde o rabo já se apagou
    const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2);
    for (const [col, fat] of [[tones[1], 1], [tones[2], .6], [tones[3], .25]]) for (let i = Math.round(n * from); i <= n; i++) {
      const q = i / n, w = Math.max(.5, Math.round((.5 + 3 * q) * fat * 2) / 2);
      petPx(c, col, x0 + (x1 - x0) * q - w / 2, y0 + (y1 - y0) * q - w / 2, w, w);
    }
  }
  const HEAD = { neutro: ['faisca', 14], brasa: ['labareda', 20], mare: ['gota', 12], folha: ['folha', 13], raio: ['faisca', 16], sombra: ['fiapo', 18], rocha: ['pedra', 12] };  // o que cada elemento faz subir do corpo no Avatar
  const pair = o => TRAIL[o.own] && o.own !== o.el ? o.own : o.el;
  // O que corre de quem soltou até o ponto do combo (q de 0 a 1): a matéria do elemento em fila curva, a cabeça na frente e o rabo miúdo
  function stream(c, x0, y0, x1, y1, q, el, tk, big = 1) {
    const lead = HEAD[el] ? el : 'neutro', [kind, px] = HEAD[lead], L = Math.hypot(x1 - x0, y1 - y0) || 1, bow = Math.min(16, L * .2) * (x1 >= x0 ? 1 : -1), tones = toneOf(lead), n = 8;
    for (let i = n - 1; i >= 0; i--) {
      const v = petOut(clamp(q)) * (1 + n * .055) - i * .055;
      if (v <= 0 || v >= 1) continue;
      const b = Math.sin(v * Math.PI) * bow, X = x0 + (x1 - x0) * v + (y1 - y0) / L * b, Y = y0 + (y1 - y0) * v - (x1 - x0) / L * b;
      if (!i) petHalo(c, X, Y, 11 * big, GLOW[lead], .55, 1);
      bit(c, kind, X + (petN(i, 661) - .5) * 3, Y + (petN(i, 662) - .5) * 3, px * big * (1.15 - i * .1), tones, i + tk, i % 2 > 0);
    }
  }
  // A carga: ele junta a força antes de soltar o poder (q de 0 a 1, em 0,35 s). A matéria dos dois elementos corre para ele em espiral, o
  // chão acende e a peça do primeiro cresce em cima da cabeça. `extra` e `share` são o tempero do arcano, como no `cast`
  function charge(c, x, y, top, el, q, tk, { own = null, extra = null, share = 0 } = {}) {
    const lead = HEAD[el] ? el : 'neutro', mid = (y + top) / 2, high = top - 7 - 2 * q, [kind, px] = HEAD[lead], n = 14, second = pair({ el: lead, own });
    petHalo(c, x, y, 9 + 13 * q, GLOW[lead], .25 + .4 * q, .36); petHalo(c, x, mid, 9 + 13 * q, GLOW[lead], .1 + .45 * q, 1);
    if (!calmMotion()) for (let i = 0; i < n; i++) {
      const born = petN(i, 651) * .5, u = (q - born) / .5;
      if (u <= 0 || u >= 1) continue;
      const of = HEAD[extra] && (i * 5) % n < share * n ? extra : i % 3 === 2 ? second : lead, a = i / n * Math.PI * 2 + petN(i, 652) + u * 1.8, d = 5 + 24 * (1 - u * u);
      bit(c, HEAD[of][0], x + Math.cos(a) * d, mid + Math.sin(a) * d * .6, HEAD[of][1] * (.85 - .35 * u), toneOf(of), i + tk, Math.cos(a) > 0);
    }
    petHalo(c, x, high, 5 + 9 * q, GLOW[lead], .35 + .5 * q, 1);
    bit(c, kind, x, high, px * (.55 + .85 * q), toneOf(lead), tk, tk % 2 > 0);
    if (q > .5) petHalo(c, x, high, 3 + 5 * q, '#ffffff', .7 * q, 1);
  }
  function shell(c, x, y, top, wide, u, end, name, tones, o) {  // a casca de âmbar em volta do corpo: sobe do chão, racha em três tempos e estoura em lascas
    const kind = wide <= 13 && y - top <= 28 ? name + '-p' : name, mid = (y + top) / 2, after = u - end;
    if (after >= 0) {
      if (o.calm) return;
      petHalo(c, x, mid, 26, tones[2], .7 * (1 - petSeg(after, 0, .3)), 1);
      if (after < .1) piece(c, kind, x, y + 2, 3);
      petParts(c, after, { n: 13, seed: o.seed, t1: .03, x, y: mid, w: wide, h: (y - top) * .6, v: [40, 95], g: 190, floor: y + 2, life: [.45, .75], kind: 'chunk', ramp: tones, z: [1.6, 3.6] });
      petParts(c, after, { n: 12, seed: o.seed + 1, t1: .03, x, y: mid, v: [50, 120], k: 3, life: [.15, .35], kind: 'spark', ramp: [tones[3], tones[2], tones[1]] });
      return;
    }
    const life = u / Math.max(.1, end), i = life < .4 ? 0 : life < .75 ? 1 : 2, open = o.calm ? 1 : petOut(Math.min(1, u / .28)), shake = !o.calm && end - u < .35 ? Math.floor(o.tk) % 2 : 0;
    petHalo(c, x, y, wide * 2, tones[2], .3, .35);
    piece(c, kind, x + shake, y + 2, i, { sink: (1 - open) * .9 });
    if (open < 1) petParts(c, u, { n: 8, seed: o.seed, t1: .15, x, y, w: wide * 2, dir: 0, flat: .3, v: [8, 24], k: 3, g: -4, life: [.3, .5], kind: 'dust', ramp: MIST.rocha, z: [2, 3], grow: 4, alpha: .6 });
    if (!o.calm && open === 1 && (o.tk >> 1) % 7 < 2) bit(c, 'brilho', x - wide * .7, top + 1, 12, [tones[1], tones[2], tones[3], '#ffffff'], o.tk >> 1);  // o brilho que passa no alto, do lado da luz
  }
  const skills = {
    furia: (() => {  // pega fogo de raiva: as labaredas carmim sobem coladas no corpo, o chão fica vermelho e a cabeça solta vapor
      const flames = (c, x, y, top, u, o, side) => {
        if (u >= o.end) return;
        rise(c, x, y, top, o.half, u, side, o.calm, { kind: 'labareda', tones: RAGE, n: 14, px: 30, seed: 501, speed: 1.35 });
        if (o.calm || u > .45) return;
        const q = u / .45;  // ao abrir, o fogo sai do pé dele para fora
        for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + .2, sn = Math.sin(a), R = o.half + 16 * petOut(q); if ((sn < 0 ? -1 : 1) === side) bit(c, 'labareda', x + Math.cos(a) * R, y + sn * R * .36 - 4 * (1 - q), 26 * (1 - q * .7), RAGE, i + Math.floor(u * 10), i % 2 > 0); }
      };
      return {
        back(c, x, y, top, u, o) {
          if (u >= o.end) return;
          const k = Math.min(1, u / .15) * (o.calm ? 1 : 1 + .15 * Math.sin(u * 15));
          petHalo(c, x, (y + top) / 2, o.half * 2.4, '#e02018', .5 * k, 1.2); petHalo(c, x, y, o.half * 2.3, '#e02018', .55 * k, .35);
          flames(c, x, y, top, u, o, -1);
        },
        front(c, x, y, top, u, o) {
          flames(c, x, y, top, u, o, 1);
          if (u >= o.end && !o.calm) petParts(c, u - o.end, { n: 7, seed: o.seed, t1: .08, x, y: (y + top) / 2, w: o.half * 2, h: (y - top) * .6, sp: 1, v: [8, 20], g: -10, life: [.22, .4], kind: 'smoke', ramp: ['#3a2028', '#6a4a50', '#a08488'], z: [2, 3.4], grow: 4, alpha: .7 });
        },
        air(c, x, y, top, u, o) {  // a raiva escapa em dois jatos de vapor, um de cada lado da cabeça, em sopros
          if (u >= o.end) return;
          const a0 = c.globalAlpha;
          for (const side of [-1, 1]) for (let i = 0; i < 4; i++) {
            const v = o.calm ? .2 + i * .2 : (u * 1.7 + i * .16 + (side > 0 ? .06 : 0)) % 1;
            c.globalAlpha = a0 * Math.min(1, (1 - v) * 2.4, v * 9);
            bit(c, 'fumaca', x + side * (o.half * .5 + 15 * petOut(v)), top + 6 - 9 * v, 9 + 10 * v, STEAM, i, side < 0);
          }
          c.globalAlpha = a0;
        },
      };
    })(),
    tiro: {  // a mira de ouro fecha no alvo, os pontos da visada correm até ele, e o tiro sai numa lança de luz
      air(c, x, y, top, u, o) {
        const [tx, ty] = o.foe || [x + 26 * (o.dir || 1), y - 12], dir = tx < x ? -1 : 1, sx = x + dir * o.half * .6, sy = (y + top) / 2 - 1, L = Math.hypot(tx - sx, ty - sy) || 1;
        if (u < 0) {
          const q = 1 + u / PET_ABILITY.tiro.aim, i = o.calm ? 1 : q < .4 ? 0 : q < .75 ? 1 : 2;
          if (!o.calm) for (let d = 4 + (q * 40) % 6; d < L - 4; d += 6) bit(c, 'brilho', sx + (tx - sx) * d / L, sy + (ty - sy) * d / L, 7, GOLD, 0);
          petHalo(c, tx, ty, 16, '#ffd84a', q > .75 && o.tk & 1 ? .55 : .25, 1);
          petFade(c, Math.min(1, q * 5), c2 => piece(c2, 'mira', tx, ty, i));
          bit(c, 'brilho', sx, sy - 3, q > .75 ? 14 : 10, GOLD, o.tk >> 1);  // o brilho no olho de quem mira
          return;
        }
        const q = u / .5, im = sheet('golpes'), i = o.calm ? 1 : q < .2 ? 0 : q < .5 ? 1 : q < .8 ? 2 : 3;
        if (!o.calm && q < .4) lance(c, sx, sy, tx, ty, petSeg(q, .05, .4), GOLD);
        petHalo(c, tx, ty, 24, '#ffd84a', .7 * (1 - q), 1);
        if (im) petFade(c, q < .8 ? 1 : (1 - q) / .2, c2 => stamp(c2, im, golpes.neutro.acerto[1][i], tx, ty));
        if (!o.calm) petParts(c, u, { n: 18, seed: o.seed, t1: .03, x: tx, y: ty, dir: Math.atan2(ty - sy, tx - sx), sp: 1.5, v: [60, 170], k: 4, g: 60, life: [.18, .45], kind: 'spark', ramp: SPARK.raio });
      },
    },
    cambalhota: {  // o vento faz a volta por cima dele, a poeira abre onde ele cai e a estrela do golpe que vai critar fica armada
      front(c, x, y, top, u, o) {
        if (o.calm) return;
        const q = u / .5;
        if (q < 1) petFade(c, q < .8 ? 1 : (1 - q) / .2, c2 => piece(c2, 'arco', x, y + 1, q < .14 ? 0 : q < .55 ? 1 : q < .82 ? 2 : 3, { flip: (o.dir || 1) < 0 }));
        petParts(c, u, { n: 9, seed: o.seed, t0: .2, t1: .28, x, y, w: o.half, dir: 0, flat: .3, v: [14, 36], k: 3, g: -5, life: [.35, .65], kind: 'dust', ramp: MIST.rocha, z: [2, 3.4], grow: 5, alpha: .7 });
      },
      air(c, x, y, top, u, o) {
        const pop = o.calm ? 1 : petOut(petSeg(u, .3, .5));
        if (pop <= 0) return;
        const bob = o.calm ? 0 : Math.sin(u * 8);
        petHalo(c, x, top - 8, 12, '#ffd84a', .5 * pop, 1); piece(c, pop < .6 ? 'sinal-estrela-p' : 'sinal-estrela', x, top - 8 * pop + bob);
        if (!o.calm && (o.tk >> 1) % 3 === 0) bit(c, 'brilho', x + 5, top - 12 + bob, 10, GOLD, o.tk >> 1);
      },
    },
    leque: (() => {  // três cabeças do poder abrem em leque e ficam girando em volta dele: é o que cada poder vai soltar de uma vez
      const orbit = (c, x, y, top, u, o, side) => {
        const mid = (y + top) / 2 + 1, R = o.half + 8, left = o.end - u, second = pair(o), [kind, px] = TRAIL[second] || TRAIL.neutro, tones = toneOf(second), open = o.calm ? 1 : petOut(Math.min(1, u / .35));
        for (let j = 0; j < 3; j++) {
          const a = (o.calm ? .5 : u * 2.8) + j * 2.094, sn = Math.sin(a), at = q => [x + Math.cos(q) * R * open, mid + Math.sin(q) * 6.5 * open];
          if ((sn < 0 ? -1 : 1) !== side) continue;
          const [X, Y] = at(a);
          if (left < 0) { if (!o.calm) hit(c, golpes[o.el] ? o.el : 'neutro', o.own, X, Y, Math.min(1, -left / .4), o.tk); continue; }
          petHalo(c, X, Y, 10, GLOW[o.el] || GLOW.neutro, .35, 1);
          if (!o.calm) for (let b = 4; b >= 1; b--) { const [bx, by] = at(a - b * .24 - .1); bit(c, kind, bx + (petN(b + o.tk, 511) - .5) * 2, by + (petN(b + o.tk, 512) - .5) * 2, px * (1.05 - b * .16), tones, b + o.tk, b % 2 > 0); }
          const im = sheet('golpes'), G = golpes[o.el] || golpes.neutro, head = G.tiro[0]?.length ? G.tiro[0][(o.tk >> 1) % 2] : G.acerto[0][1];
          if (im) stamp(c, im, head, X, Y, { flip: sn > 0 });
        }
      };
      return { back: (c, x, y, top, u, o) => orbit(c, x, y, top, u, o, -1), front: (c, x, y, top, u, o) => orbit(c, x, y, top, u, o, 1) };
    })(),
    meteoro: {  // o chão avisa com a área de verdade e a sombra cresce; a pedra do elemento cai com o rastro da matéria do segundo; o poder estoura maior e fica a cratera
      floor(c, x, y, top, u, o) {
        const [lx, ly] = o.land || [x, y], [rx, ry] = o.area || [18, 8], q = 1 + u / PET_ABILITY.meteoro.delay;
        if (u < 0) { petShade(c, lx, ly, 4 + 13 * q, 1.5 + 4.5 * q, .3 + .35 * q); probe(c, [lx, ly], oval(rx, ry), o.el, { tick: o.tk * 3, asked: true, size: o.calm ? 1 : out(Math.min(1, q * 3)) }); return; }
        petFade(c, 1 - petSeg(u, 1, 1.4), c2 => piece(c2, 'cratera', lx, ly, u < .12 ? 0 : u < .8 ? 1 : 2));
      },
      land(c, x, y, top, u, o) {
        if (u < 0) return;
        const [lx, ly] = o.land || [x, y], q = u / 1.4;
        petHalo(c, lx, ly - 8, 50, '#fff0c0', .55 * (1 - petSeg(u, 0, .22)), .8);
        if (o.burst && !o.calm) cast(c, lx, ly, Math.min(.999, q * 1.08), o.tk, 1, o.el, { own: o.own });
        if (o.calm) return;
        petParts(c, u, { n: 14, seed: o.seed, t1: .05, x: lx, y: ly - 3, w: 20, sp: 2, v: [50, 130], g: 230, floor: ly + 3, life: [.6, 1.1], kind: 'chunk', ramp: STONE, z: [1.4, 3.6] });
        petParts(c, u, { n: 12, seed: o.seed + 1, t1: .06, x: lx, y: ly, w: 16, dir: 0, flat: .34, v: [40, 95], k: 3, g: -4, life: [.5, .9], kind: 'dust', ramp: MIST.rocha, z: [3, 4.6], grow: 7, alpha: .7 });
      },
      air(c, x, y, top, u, o) {
        const [lx, ly] = o.land || [x, y], q = 1 + u / PET_ABILITY.meteoro.delay, el = GLOW[o.el] ? o.el : 'neutro', second = pair(o), [kind, px] = TRAIL[second] || TRAIL.neutro, tones = toneOf(TRAIL[second] ? second : 'neutro');
        if (u >= 0 || (q < .45 && !o.calm)) return;
        const e = o.calm ? .82 : ((q - .45) / .55) ** 1.7, at = v => [lx - 46 * (1 - v), ly - 8 - 128 * (1 - v)], [mx, my] = at(e);
        if (!o.calm) for (let b = 9; b >= 1; b--) {  // o rastro solto: a matéria do segundo, com o fogo ou a água do primeiro no meio
          const v = e - b * .05, [bx, by] = at(v), j = b + o.tk * 3, w = b * .8, mine = b % 3 === 0 ? [TRAIL[el], toneOf(el)] : [[kind, px], tones];
          if (v > 0) bit(c, mine[0][0], bx + (petN(j, 521) - .5) * w * 1.4 - 4, by + (petN(j, 522) - .5) * w - 8, mine[0][1] * (1.9 - b * .13), mine[1], j, j % 2 > 0);
        }
        petHalo(c, mx, my, 26, GLOW[el], .55, 1); piece(c, 'meteoro-' + el, mx, my, 0, { flip: el === 'brasa' });
      },
    },
    avatar: (() => {  // vira o elemento: a roda da matéria acesa no chão, a matéria subindo do corpo (com a do segundo no meio) e a luz em volta
      const live = (c, x, y, top, u, o, side) => {
        const el = HEAD[o.el] ? o.el : 'neutro', [kind, px] = HEAD[el], second = pair(o), flick = !o.calm && { brasa: 5, raio: 9, mare: 3 }[el];
        if (u >= o.end) return;
        petFade(c, Math.min(1, u / .2), c2 => piece(c2, 'roda-' + el, x, y + 1, 0, { side, flip: !!flick && Math.floor(u * flick) % 2 > 0 }));
        rise(c, x, y, top - 3, o.half, u, side, o.calm, { kind, tones: toneOf(el), n: 15, px, seed: 531, speed: el === 'rocha' ? .7 : 1.1, other: second !== el && TRAIL[second] ? [HEAD[second][0], toneOf(second)] : null });
      };
      return {
        back(c, x, y, top, u, o) {
          if (u >= o.end) return;
          const col = GLOW[o.el] || GLOW.neutro, k = Math.min(1, u / .2) * (o.calm ? 1 : 1 + .12 * Math.sin(u * 9));
          petHalo(c, x, (y + top) / 2 - 3, o.half * 2.4, col, .3 * k, 1.35); petHalo(c, x, y, o.half * 2.5, col, .35 * k, .38);
          if (!o.calm && u < .4) petHalo(c, x, top - 4, 30, '#ffffff', .4 * (1 - u / .4), 1.8);  // a luz que desce quando ele vira
          live(c, x, y, top, u, o, -1);
        },
        front(c, x, y, top, u, o) {
          live(c, x, y, top, u, o, 1);
          if (!o.calm && u < .5) petParts(c, u, { n: 20, seed: o.seed, t1: .05, x, y: (y + top) / 2, v: [50, 120], k: 3, life: [.2, .45], kind: 'spark', ramp: SPARK[o.el] || SPARK.neutro });
          if (!o.calm && u >= o.end) matter(HEAD[o.el] ? o.el : 'neutro', c, u - o.end, x, y, o.half * 2, y - top, .7, .7, o.seed, 0, .05);
        },
        air(c, x, y, top, u, o) {  // a coroa: três peças da matéria dele em cima da cabeça
          const el = HEAD[o.el] ? o.el : 'neutro', [kind, px] = HEAD[el];
          if (u < o.end) for (let j = -1; j <= 1; j++) bit(c, kind, x + j * 5, top - (j ? 3 : 6) + (o.calm ? 0 : Math.sin(u * 6 + j)), px * (j ? .75 : 1), toneOf(el), kind === 'pedra' || kind === 'gota' ? j + 1 : (o.calm ? 0 : Math.floor(u * 8)) + j + 1, j < 0);
        },
      };
    })(),
    investida: (() => {  // cai como pedra: o chão afunda, a poeira abre, e as placas de pedra giram coladas nele até o fim da guarda
      const belt = (c, x, y, top, u, o, side) => {
        const G = PET_ABILITY.investida.guard, fall = Math.max(0, u - (G - .25)) / .45, h = y - top;
        if (u >= G + .2) return;
        for (let j = 0; j < 8; j++) {
          const a = j * .785 + (o.calm ? .4 : Math.min(u, G - .25) * 1.6), sn = Math.sin(a), lift = [.22, .62][j % 2] * h * (sn > 0 && Math.abs(Math.cos(a)) < .6 ? .5 : 1), Y = Math.min(y + 1, y + sn * 4 - lift + fall * fall * 34);
          if ((sn < 0 ? -1 : 1) !== side) continue;
          bit(c, 'pedra', x + Math.cos(a) * (o.half + 4 + fall * 4), Y, j % 3 ? 14 : 20, STONE, j % 4, j % 2 > 0);
        }
      };
      return {
        floor(c, x, y, top, u, o) { petFade(c, 1 - petSeg(u, 1.2, 1.6), c2 => piece(c2, 'cratera', x, y, u < .1 ? 0 : u < .7 ? 1 : 2)); },
        back: (c, x, y, top, u, o) => belt(c, x, y, top, u, o, -1),
        front(c, x, y, top, u, o) {
          belt(c, x, y, top, u, o, 1);
          if (o.calm) return;
          petHalo(c, x, y - 4, 44, '#ffe8b8', .6 * (1 - petSeg(u, 0, .2)), .5);
          petParts(c, u, { n: 16, seed: o.seed, t1: .04, x, y: y - 2, w: 26, sp: 1.9, v: [44, 115], g: 240, floor: y + 3, life: [.6, 1], kind: 'chunk', ramp: STONE, z: [1.4, 3.8] });
          petParts(c, u, { n: 14, seed: o.seed + 1, t1: .05, x, y, w: 18, dir: 0, flat: .34, v: [40, 100], k: 3, g: -4, life: [.45, .9], kind: 'dust', ramp: MIST.rocha, z: [3, 4.8], grow: 7, alpha: .75 });
        },
      };
    })(),
    brado: {  // o grito: as ondas saem dos dois lados da boca, a poeira corre no chão e o "!" chama todo mundo enquanto dura
      floor(c, x, y, top, u, o) { const T = PET_ABILITY.brado.taunt; petHalo(c, x, y, 34, '#ff9a30', .4 * Math.min(1, u / .1, (T - u) / .3) * (o.calm ? 1 : .8 + .2 * Math.sin(u * 7)), .38); },
      front(c, x, y, top, u, o) {
        if (o.calm) return;
        petParts(c, u, { n: 16, seed: o.seed, t1: .12, x, y: y + 1, dir: 0, flat: .36, v: [60, 120], k: 2.4, g: -3, life: [.4, .7], kind: 'dust', ramp: ['#b87a30', '#e8b060', '#ffe8b0'], z: [2, 3.6], grow: 6, alpha: .6 });
        for (let j = 0; j < 3; j++) {
          const q = (u - j * .16) / .6;
          if (q <= 0 || q >= 1) continue;
          const i = q < .3 ? 0 : q < .65 ? 1 : 2, d = o.half + 1 + 24 * petOut(q), Y = top + 9;
          petFade(c, 1 - petSeg(q, .55, 1), c2 => { piece(c2, 'grito', x + d, Y, i); piece(c2, 'grito', x - d, Y, i, { flip: true }); });
        }
      },
      air(c, x, y, top, u, o) {
        const T = PET_ABILITY.brado.taunt, hop = o.calm || u > .35 ? 0 : -5 * Math.sin(u / .35 * Math.PI);
        if (u > T - .4 && (o.tk >> 1) % 2) return;
        petHalo(c, x, top - 11, 14, '#ffb040', .45, 1); piece(c, 'sinal-exclama', x, top - 11 + hop);
      },
    },
    carapaca: { front: (c, x, y, top, u, o) => shell(c, x, y, top, o.half, u, o.end, 'casca', AMBER, o) },
    casca_emprestada: {  // a mesma casca, verde, que sai dele e fecha em volta do amigo, com a cruz da ajuda no alto
      air(c, x, y, top, u, o) {
        if (!o.friend || o.calm || u >= .35) return;
        const [fx, fy] = o.friend, at = q => [x + (fx - x) * q, y - 11 + (fy - y) * q - Math.sin(q * Math.PI) * 10], q = u / .35;
        for (let b = 5; b >= 1; b--) { const [bx, by] = at(Math.max(0, q - b * .07)); bit(c, 'brilho', bx, by, 14 - b * 2, AID, b + o.tk); }
        const [px, py] = at(q); petHalo(c, px, py, 14, AID[2], .7, 1); bit(c, 'brilho', px, py, 20, AID, o.tk);
      },
      mate(c, x, y, top, u, o) {
        const [fx, fy, ftop, wide] = o.friend, v = o.calm ? u : u - .35;
        if (v < 0) return;
        shell(c, fx, fy, ftop, wide, v, o.end - (u - v), 'ajuda', AID, o);
        if (u < o.end) piece(c, 'sinal-cruz', fx, fy - (wide <= 13 && fy - ftop <= 28 ? 35 : 45) + (o.calm ? 0 : Math.sin(u * 5)));
      },
    },
    abraco: (() => {  // a fita de luz fecha em volta dos dois, com os corações correndo nela, e o coração bate em cima do amigo
      const hug = (c, x, y, top, u, o, side) => {
        if (!o.friend || u >= o.end) return;
        const [fx, fy, , wide] = o.friend, mx = (x + fx) / 2, my = (y + fy) / 2 - 9, rx = Math.abs(fx - x) / 2 + Math.max(o.half, wide) + 5, ry = 9 + Math.abs(fy - y) / 2, part = o.calm ? 1 : petOut(Math.min(1, u / .4)), n = Math.max(7, Math.round(rx / 3)), T = o.calm ? 0 : u;
        petFade(c, Math.min(1, (o.end - u) / .25), c2 => {
          ribbon(c2, mx, my, rx, ry, AID, T, { side, part });
          for (let j = 0; j < n * part; j++) {
            const a = j / n * Math.PI * 2 - Math.PI * .5 + T * .9, sn = Math.sin(a);
            if ((sn < 0 ? -1 : 1) !== side) continue;
            const X = mx + Math.cos(a) * rx, Y = my + sn * ry + Math.sin(a * 5 + T * 5) * 1.2;
            if (j % 2) bit(c2, 'brilho', X, Y, 10, AID, j + (o.tk >> 1)); else piece(c2, 'sinal-coracao-p', X, Y);
          }
        });
      };
      return {
        back: (c, x, y, top, u, o) => hug(c, x, y, top, u, o, -1),
        mate(c, x, y, top, u, o) { hug(c, x, y, top, u, o, 1); },
        air(c, x, y, top, u, o) {
          if (!o.friend || u >= o.end) return;
          const [fx, , ftop] = o.friend, beat = o.calm ? 1 : u % .7 < .16 || (u % .7 > .26 && u % .7 < .4);
          petHalo(c, fx, ftop - 11, 15, '#ff6a98', beat ? .5 : .3, 1); piece(c, beat ? 'sinal-coracao' : 'sinal-coracao-m', fx, ftop - 11);
        },
      };
    })(),
    compasso: {  // a cada batida, uma volta de luz corre no chão até os amigos, e as notas sobem dele
      floor(c, x, y, top, u, o) {
        if (u >= o.end) return;
        const beat = o.calm ? .45 : u % .75 / .75, R = 7 + 30 * petOut(beat);
        petHalo(c, x, y, 30, AID[2], .45 * (1 - beat) + .1, .38);
        ribbon(c, x, y, R, R * .4, AID, u, { wave: 1.4, alpha: 1 - beat * beat });
        petFade(c, 1 - petSeg(beat, .6, 1), c2 => { for (let j = 0; j < 9; j++) { const a = j / 9 * Math.PI * 2 + Math.floor(u / .75) * .35; bit(c2, 'brilho', x + Math.cos(a) * R, y + Math.sin(a) * R * .4, 12 - 4 * beat, AID, j + (o.tk >> 1)); } });
      },
      air(c, x, y, top, u, o) {
        if (u >= o.end) return;
        if (o.calm) { piece(c, 'sinal-nota', x, top - 9); return; }
        for (let j = 0; j < 3; j++) {
          const q = (u / 1.5 + j / 3) % 1, side = j % 2 ? 1 : -1;
          petFade(c, Math.min(1, q * 6) * (1 - petSeg(q, .65, 1)), c2 => piece(c2, j === 1 || q > .7 ? 'sinal-nota-p' : 'sinal-nota', x + side * (o.half + 2 + 3 * q) + Math.sin(q * 6.3 + j) * 3, top + 8 - q * 26));
        }
      },
    },
  };

  // -- o que fica em quem levou, enquanto dura: miúdo, colado no corpo e cada um no seu lugar (no pé, escorrendo ou em cima da cabeça), para
  //    se ler no meio da briga e caber com os outros. (x, y) é o pé dele; top, o alto da cabeça
  const BLOOD = ['#4a0410', '#8a1020', '#d02a38', '#ff9a90'], GORE = ['#2a0410', '#7a0c1c', '#c01828', '#f04a50'], WATER = toneOf('mare');  // a gota que cai, a que já caiu e a da água
  const drip = (c, x, y, top, tk, tones) => { for (let i = 0; i < 2; i++) { const p = ((tk + i * 5) % 10) / 10; bit(c, 'gota', x + (i ? 5 : -5), top + 4 + p * Math.max(6, y - top - 5), 7, tones, 0); } };
  // A impressão do núcleo do Golem, com a mesma quina turquesa do Sinete. Cada linha tem meio ponto da cena.
  function seal(c, x, y) {
    for (const [r, ink] of [[4, '#291926'], [3, '#b16e33'], [2, '#60f8eb'], [1, '#105762']]) {
      for (let j = -r; j <= r; j++) {
        const w = r - Math.abs(j);
        petPx(c, ink, x - w / 2, y + j / 2, w + .5, .5);
      }
    }
    petPx(c, '#fffce0', x - .5, y - .5, .5, .5);
  }
  const marks = {
    burn(c, x, y, top, tk) { const h = y - top; for (const [i, dx, v, px] of [[0, -8, .12, 17], [1, 8, .4, 12], [2, 2, 1, 12]]) bit(c, 'labareda', x + dx, y - h * v - 2, px, toneOf('brasa'), tk + i * 2, (tk + i) % 4 > 1); },
    slow(c, x, y, top, tk) { drip(c, x, y, top, tk, WATER); bit(c, 'gota', x - 4, y, 10, WATER, 3); bit(c, 'gota', x + 5, y - 1, 7, WATER, 3, true); },
    root(c, x, y) { for (const [dx, dy, px, i] of [[-6, -1, 18, 0], [6, -1, 18, 1], [0, 1, 12, 0]]) bit(c, 'broto', x + dx, y + dy - px / 5, px, toneOf('folha'), i, dx > 0); },
    stun(c, x, y, top, tk) { for (let i = 0; i < 3; i++) { const a = tk * .55 + i * 2.094; if (Math.sin(a) < -.3) bit(c, 'brilho', x + Math.cos(a) * 7, top - 3 + Math.sin(a) * 2, 7, GOLD, 0); else piece(c, 'sinal-estrela-p', x + Math.cos(a) * 7, top - 3 + Math.sin(a) * 2); } },
    vuln(c, x, y, top, tk) { petHalo(c, x, top - 9, 9, GLOW.sombra, .3, 1); piece(c, 'sinal-caveira', x, top - 9 - (tk >> 2) % 2 * .5); },
    crack(c, x, y, top) { piece(c, 'sinal-rachado', x + 9, top + 3); },
    bleed(c, x, y, top, tk) { drip(c, x, y, top, tk + 3, BLOOD); },  // a da Sangria: cada golpe renova a mesma ferida, então é sempre uma
    cut(c, x, y, top, tk, n) {  // as que somam (as Pinças do Escorpião-rei): uma gota no chão, na frente do pé, para cada ferida aberta, até seis; a partir da terceira, cai mais uma do corpo
      const k = Math.min(6, n), boss = y - top > 44;  // no chefão, quem luta colado cobre o pé dele: a fila vai para baixo da barra de vida, ao lado do corta-cura
      for (let i = 0; i < k; i++) { const u = i - (k - 1) / 2; bit(c, 'gota', boss ? x - 2 + i * 4 : x + u * 4, boss ? top + 3 : y + 4 - Math.abs(u) * .6, 7, GORE, 0); }
      drip(c, x, y, top, tk + 3, BLOOD);
      if (k > 2) { const p = ((tk + 7) % 10) / 10; bit(c, 'gota', x + (k > 4 ? -1 : 1), top + 10 + p * Math.max(4, y - top - 10), k > 4 ? 10 : 7, BLOOD, 0); }
    },
    sinete(c, x, y, top, tk, n) {  // ao lado do alvo, longe da barra e das feridas no chão
      const k = Math.min(3, n), mid = (top + y) / 2, h = y - top, side = x + (h > 44 ? 19 : h < 18 ? 9 : 14);
      for (let i = 0; i < k; i++) seal(c, side, mid + (i - (k - 1) / 2) * 5);
    },
    scar(c, x, y, top, tk) {  // a ferida que não fecha (o Dente do Devorador): a cruz da cura partida, que quase junta e abre de novo
      petHalo(c, x - 10, top + 4, 8, GLOW.sombra, tk % 8 < 2 ? .5 : .28, 1); piece(c, 'sinal-corte', x - 10, top + 4, tk % 8 < 2 ? 0 : 1);
    },
    disrupt(c, x, y, top, tk) { piece(c, 'sinal-espiral', x, top - 7, 0, { flip: (tk >> 1) % 2 > 0 }); },
    slip(c, x, y, top, tk) {  // ele se atrapalhou com a arma (`petarms`, só na Arena): a gota de suor e o bafo cinza que não virou nada
      const k = tk % 6;
      bit(c, 'gota', x + 9, top + 1 + k * .5, 10, WATER, 0); petFade(c, 1 - k / 8, c2 => bit(c2, 'fumaca', x - 10, top + 3 - k * .6, 14, ['#3a3e48', '#5a606c', '#8a909c', '#b8bec8'], tk >> 2));
    },
  };
  const mark = (c, kind, x, y, top, tk, n = 1) => marks[kind]?.(c, x, y, top, calmMotion() ? 2 : tk, n);
  // Tudo o que está em alguém agora. `fx` é a lista da reprise, [de, até, qual] ou, na Arena, [de, até, qual, em quem]. A mesma marca aberta mais
  // de uma vez se desenha uma só, com quantas são: repetida por cima, a segunda não se via
  function wear(c, fx, time, x, y, top, tk, who) {
    const open = {};
    for (const [t0, t1, kind, on] of fx || []) if (time >= t0 && time < t1 && on === who) open[kind] = (open[kind] || 0) + 1;
    for (const kind in open) mark(c, kind, x, y, top, tk, open[kind]);
  }

  // -- as armas em uso: a habilidade de cada arma é o golpe do chefão de quem ela veio, em miniatura (`petarms.ARMS`). As partes são as
  //    das habilidades: `floor`, embaixo de todos; `back` e `near`, atrás e na frente de quem usa; `air`, por cima. u: os segundos desde a
  //    regra (antes dela, negativo); o.D: quanto o efeito dura; o.foes: em quem está, [x, o pé, o alto, a meia largura]; o.spot: o ponto
  //    da regra; o.area: a área de verdade em volta dele; o.R: até o mais longe que ela pegou; o.el: o elemento de quem usa
  const BREU = ['#0c0616', '#2a1444', '#5a3a8a', '#b79be0'], ICE = ['#2a4a78', '#7ab8e0', '#cfeefc', '#ffffff'], VENOM = ['#123a1c', '#2f8a34', '#7ed04a', '#e0ffb0'];
  const TONGUE = ['#5a1430', '#c04066', '#ee7096', '#ffc2d2'], GOO = ['#0f3a2c', '#1f9a68', '#7dffb0', '#eafff4'], WIND = ['#5f7f9e', '#b8d4e8', '#f4fbff', '#ffffff'], SOOT = ['#2a2024', '#4a3e42', '#6e6266', '#988e90'];
  const pour = (tones, n = 3) => tones.slice(-n).reverse();  // a rampa do que esfria: da luz à sombra
  function tube(c, pts, tones) {  // um volume comprido no pixel da pintura (a língua): cada ponto é [x, y, raio]; o contorno, o corpo e a luz de cima
    for (const [k, col, dx, dy] of [[.5, tones[0], 0, 0], [0, tones[1], 0, 0], [-.5, tones[2], -.25, -.5], [-1.35, tones[3], -.25, -.75]]) {
      for (let i = 0; i < pts.length; i++) {
        const [x, y, r] = pts[i], R = r + k;
        if (R < .5 || (k < -1 && i % 9 > 5)) continue;  // o brilho vem em pedaços
        for (let v = -R; v <= R; v += .5) { const w = Math.sqrt(Math.max(0, R * R - v * v)); petPx(c, col, Math.round((x + dx - w) * 2) / 2, Math.round((y + dy + v) * 2) / 2, Math.max(.5, Math.round(w * 4) / 2), .5); }
      }
    }
  }
  const arms = {
    trovao: {  // a nuvem da Ave-trovão junta em cima do ponto, o chão avisa com a área de verdade, e o raio cai com a matéria do elemento dele
      floor(c, x, y, top, u, o) {
        if (!o.D) return;  // a queda traz o seu resto (`cast`)
        const [lx, ly] = o.spot, [rx, ry] = o.area || [14, 7], q = u / o.D;
        petShade(c, lx, ly, 6 + 11 * q, 2.5 + 4 * q, .2 + .3 * q);
        probe(c, [lx, ly], oval(rx, ry), 'raio', { tick: o.tk * 3, asked: true, size: o.calm ? 1 : out(Math.min(1, q * 3)) });
        if (!o.calm && q > .35) for (let i = 0; i < 4; i++) { const j = i + (o.tk >> 1) * 5, a = petN(j, 601) * 6.283, r = Math.sqrt(petN(j, 602)) * .85; if ((o.tk + i) % 3) bit(c, 'faisca', lx + Math.cos(a) * rx * r, ly + Math.sin(a) * ry * r - 2, 6 + 7 * q, toneOf('raio'), j, i % 2 > 0); }
      },
      air(c, x, y, top, u, o) {
        const [lx, ly] = o.spot, cy = Math.max(13, ly - 60) + (o.calm ? 0 : Math.sin(u * 5) * .5), flick = !o.calm && o.tk % 3 === 0;
        if (o.D) {
          const q = o.calm ? 1 : u / o.D;
          petHalo(c, lx, cy + 6, 22, GLOW.raio, (flick ? .55 : .2) * q, .7);
          petFade(c, Math.min(1, u / .12), c2 => piece(c2, 'nuvem', lx, cy, q < .4 ? 0 : 1));
          if (!o.calm) petParts(c, u, { n: 9, seed: o.seed, t1: o.D * .7, x: lx, y: cy, inward: 26, swirl: 2, life: [.3, .5], kind: 'smoke', ramp: ['#1e2c4a', '#3e5474', '#6a86a4'], z: [2, 3.6], alpha: .6 });
          return;
        }
        if (u < .75) petFade(c, u < .3 ? 1 : 1 - (u - .3) / .45, c2 => piece(c2, 'nuvem', lx, cy - 3 * u, u < .18 ? 1 : 2));
        cast(c, lx, ly, Math.min(.999, u), o.tk, 1, 'raio', { own: o.el });
      },
    },
    vulto: {  // o breu fecha em volta dele, e só os olhos ficam acesos; no fim a fumaça abre e devolve ele
      floor(c, x, y, top, u, o) { petShade(c, x, y, o.half + 5, 4.5, .6 * Math.min(1, .4 + u / .2, (o.D + .4 - u) / .3)); },
      back(c, x, y, top, u, o) { if (u < o.D) petFade(c, Math.min(1, u / .3, (o.D - u) / .2), c2 => rise(c2, x, y, top, o.half, u, -1, o.calm, { kind: 'fiapo', tones: BREU, n: 10, px: 22, seed: 611, speed: .7 })); },
      air(c, x, y, top, u, o) {
        const on = u < o.D, v = on ? u : u - o.D, mid = (y + top) / 2 + 1, [ex, ey, ew] = o.eyes || [x, top + 8, 4];
        if (on) {
          petFade(c, Math.min(1, u / .3, (o.D - u) / .2), c2 => {
            petFade(c2, .58, c3 => piece(c3, 'breu', x, mid - 1 + (o.calm ? 0 : Math.sin(u * 3) * .8), o.calm ? 0 : Math.floor(u * 3) % 2));  // o breu fica, translúcido: dá para ver que ele está ali e que nada pega
            rise(c2, x, y, top, o.half, u, 1, o.calm, { kind: 'fiapo', tones: BREU, n: 10, px: 20, seed: 612, speed: .7 });
          });
          const shut = !o.calm && o.tk % 13 === 0;
          for (const s of [-1, 1]) { const px = ex + s * ew * .6; petHalo(c, px, ey, 5, '#a03ae0', .5, 1); if (!shut) { petPx(c, '#3a1060', px - 1, ey - 1.5, 2, 3); petPx(c, '#d890ff', px - .5, ey - 1, 1, 2); petPx(c, '#ffffff', px - .5, ey - 1, .5, 1); } }
        }
        if (o.calm || v >= .5) return;
        const q = v / .5;
        petFade(c, q < .55 ? 1 : (1 - q) / .45, c2 => { if (q < .62) piece(c2, 'breu', x, mid - 2 - 4 * q, q < .3 ? 0 : 1, { flip: !on }); piece(c2, 'breu-pe', x, y + 2, q < .5 ? 0 : 1); });
        petParts(c, v, { n: 13, seed: o.seed, t1: .1, x, y: mid, w: o.half, h: 10, v: [18, 46], k: 2.4, g: -14, life: [.3, .55], kind: 'smoke', ramp: ['#1a0c2c', '#3b1d5e', '#7a5ab0'], z: [2.6, 4.4], grow: 5, alpha: .85 });
        petParts(c, v, { n: 9, seed: o.seed + 1, t1: .12, x, y: mid, v: [26, 60], k: 3, life: [.25, .5], kind: 'mote', ramp: SPARK.sombra });
      },
    },
    onda: (() => {  // a onda do Kraken sai dele em volta, feita de pedaços de onda pintados: cresce, abre até o mais longe que ela pegou e se desmancha em espuma
      const ring = (c, x, y, u, o, side) => {
        const q = u / .85, n = Math.max(9, Math.round(o.R * .36));
        if (q >= 1 || o.calm) return;
        const R = 9 + (o.R - 9) * petOut(q), crest = [];
        for (let j = 0; j < n; j++) {  // cada pedaço no seu passo: uns mais altos, uns mais à frente, para a volta nunca sair redonda
          const a = (j + .5 + .5 * (petN(j, 641) - .5)) / n * Math.PI * 2, sn = Math.sin(a), r = R * (.94 + .12 * petN(j, 642));
          if ((sn < 0 ? -1 : 1) === side) crest.push([y + sn * r * .42, x + Math.cos(a) * r, sn, Math.cos(a), j]);
        }
        crest.sort((a, b) => a[0] - b[0]);
        petFade(c, 1 - petSeg(q, .75, 1), c2 => crest.forEach(([Y, X, sn, cs, j]) => {
          const roll = Math.abs(cs) > .6, fall = .32 * petN(j, 643) + .55 * q * q;
          piece(c2, sn > .1 ? 'crista-g' : 'crista', X, Y + 4, roll ? 1 : sn < 0 ? 2 : 0, { flip: roll ? cs > 0 : j % 2 > 0, sink: Math.min(.9, fall) });
        }));
      };
      return {
        floor(c, x, y, top, u, o) {
          petHalo(c, x, y, 12 + (o.R - 8) * petOut(Math.min(1, u / .85)), GLOW.mare, .4 * (1 - petSeg(u, .5, 1)), .42);
          if (u < o.D) for (const [fx, fy, , w] of o.foes) petHalo(c, fx, fy, w + 7, '#4a8ee0', .5 * Math.min(1, u / .2, (o.D - u) / .4), .32);
          ring(c, x, y, u, o, -1);
        },
        air(c, x, y, top, u, o) {
          if (o.calm && u < .8) { ribbon(c, x, y, 20, 8, WATER, 0); return; }
          ring(c, x, y, u, o, 1);
          if (u < .85) {
            const at = (b, i) => { const a = petN(i, 9) * 6.283, r = 9 + (o.R - 9) * petOut(Math.min(1, b / .85)); return [x + Math.cos(a) * r, y - 6 + Math.sin(a) * r * .42]; };
            petParts(c, u, { n: 30, seed: o.seed, t1: .55, at, sp: 1.8, v: [20, 52], g: 160, life: [.3, .55], kind: 'drop', ramp: SPARK.mare });
            petParts(c, u, { n: 10, seed: o.seed + 1, t0: .3, t1: .7, at, sp: 1, v: [4, 12], g: -4, life: [.3, .5], kind: 'smoke', ramp: MIST.mare, z: [2, 3.4], grow: 4, alpha: .55 });
          }
          if (u < o.D) for (const [fx, fy, ftop, w] of o.foes) mark(c, 'slow', fx + (w > 14 ? w - 8 : 0), fy, ftop, o.tk);
        },
      };
    })(),
    sopro: {  // o Dragão engarrafado: a brasa entra, o jato sai da boca no rumo do rosto do alvo, e a fumaça sobe do rosto de quem não consegue bater
      air(c, x, y, top, u, o) {
        const f = o.foes[0];
        if (!f) return;
        const [fx, fy, ftop, w] = f, far = w > 14, dir = fx < x ? -1 : 1, mx = x + dir * o.half * .75, my = top + 9, tx = fx - dir * Math.min(w, 9) * .5, ty = far ? (fy + ftop) / 2 : ftop + 8;
        const dx = Math.max(1, Math.abs(tx - mx)), dy = ty - my, L = Math.hypot(dx, dy), turn = clamp(Math.round(Math.atan2(dy, dx) / (Math.PI / 6)), -3, 3), way = turn >= 0 ? turn : 3 - turn, cs = dx / L * dir, sn = dy / L;
        if (o.on && u < 0 && !o.calm) {  // a puxada: as brasas correm para a boca
          petHalo(c, mx, my, 14, '#ff8a30', .6 * (1 + u / .25), 1);
          petParts(c, u + .25, { n: 14, seed: o.seed, t1: .12, x: mx, y: my, inward: 20, swirl: 1.5, life: [.12, .22], kind: 'ember', ramp: FIRE });
        }
        if (o.on && u >= 0 && u < .55) {
          const i = o.calm ? 0 : u < .06 ? 1 : Math.floor(u * 15) % 2, stop = 1 - petSeg(u, .38, .55);
          petHalo(c, mx + cs * L * .55, my + sn * L * .55, 20 + L * .45, '#ff8a30', .55 * stop, .8); petHalo(c, tx, ty, 18, '#ffd070', .5 * stop, 1);
          petFade(c, stop, c2 => {
            if (L > 40) piece(c2, 'bafo', mx + cs * (L - 34), my + sn * (L - 34), (1 - i) * 7 + way, { flip: dir < 0 });  // longe, um segundo jato leva o fogo até lá
            piece(c2, 'bafo', mx, my, i * 7 + way, { flip: dir < 0 });
          });
          if (!o.calm) petParts(c, u, { n: 26, seed: o.seed + 1, t1: .38, x: mx, y: my, dir: Math.atan2(sn, cs), sp: .5, v: [70, 170], k: 1.6, g: -20, life: [.25, .5], kind: 'ember', ramp: FIRE });
        }
        if (u > .1 && u < o.D && !o.calm) {
          petParts(c, u, { n: Math.ceil(o.D * 9), seed: o.seed + 2, t0: .15, t1: o.D - .1, x: tx, y: ty - 2, w: 10, h: 5, sp: .8, v: [8, 18], g: -12, life: [.4, .7], kind: 'smoke', ramp: SOOT, z: [2, 3.2], grow: 4, alpha: .8 });
          bit(c, 'labareda', tx - 4, ty + 3, 12, toneOf('brasa'), o.tk); bit(c, 'labareda', tx + 5, ty, 8, toneOf('brasa'), o.tk + 2, true);
        }
      },
    },
    raizes: {  // as raízes do Ent: a terra abre num anel, dois troncos sobem cruzados na frente do pé e fecham em volta dele, e no fim quebram
      air(c, x, y, top, u, o) {
        const end = Math.max(o.D, .5), LOW = .24;  // os troncos cruzam no pé dele e abraçam os lados: o rosto fica à vista
        for (const [j, [fx, fy, , w]] of o.foes.entries()) {
          const name = w > 14 ? 'raiz-g' : 'raiz', flip = j % 2 > 0;
          if (o.calm) { if (u < end) piece(c, name, fx, fy + 3, 1, { flip, sink: LOW }); continue; }
          petHalo(c, fx, fy, w + 10, GLOW.folha, .35 * (1 - petSeg(u, .1, .5)), .4);
          if (u >= end) petFade(c, 1 - (u - end) / .25, c2 => piece(c2, name, fx, fy + 3 + 20 * (u - end), 2, { flip, sink: LOW + (u - end) * 2 }));
          else if (u < .1) piece(c, name, fx, fy + 3, 0, { flip, sink: .5 * (1 - u / .1) });
          else piece(c, name, fx + (end - u < .15 ? o.tk % 2 - .5 : 0), fy + 3, 1, { flip, sink: LOW + (.95 - LOW) * (1 - out(petSeg(u, .1, .26))) });
          if (u > .1) petFade(c, u < end ? 1 : 1 - (u - end) / .25, c2 => { for (let i = 0; i < 6; i++) bit(c2, 'pedra', fx + (i - 2.5) * (w > 14 ? 7 : 4.6), fy + 3 + (i % 2), (w > 14 ? 17 : 12) - (i * 5) % 4, EARTH, i, i % 2 > 0); });  // a terra revirada no pé dos troncos
          petParts(c, u, { n: 14, seed: o.seed + j, t1: .16, x: fx, y: fy, w: 2 * w + 8, h: 3, sp: 1.8, v: [26, 66], g: 190, floor: fy + 3, life: [.4, .7], kind: 'chunk', z: [1, 2.6], ramp: EARTH });
          petParts(c, u, { n: 6, seed: o.seed + j + 5, t0: .12, t1: .3, x: fx, y: fy - 16, w: 2 * w, h: 10, sp: 2, v: [8, 22], g: 20, sway: 3, life: [.5, .8], kind: 'leaf', ramp: LEAF });
        }
      },
    },
    gelo: {  // o chão do Mamute: a placa abre em volta do alvo com os cristais na beira, a de cada um que ela pegou fecha no pé dele, e a neve cai
      floor(c, x, y, top, u, o) {
        const [lx, ly] = o.spot, sheet = (name, X, Y, at) => {
          const v = u - at, left = o.D - u;
          if (v < 0) return;
          petHalo(c, X, Y, name === 'gelo' ? 26 : 18, '#9fe8ff', .4 * Math.min(1, left / .5), .42);
          petFade(c, Math.min(1, left / .45), c2 => piece(c2, name, X, Y + 1, o.calm ? 1 : v < .1 ? 0 : left < .45 ? 2 : 1));
        };
        sheet('gelo', lx, ly, 0);
        for (const [fx, fy, , w] of o.foes) if (Math.hypot(fx - lx, (fy - ly) * 2) > 12) sheet(w > 14 ? 'gelo' : 'gelo-p', fx, fy, .1);
      },
      air(c, x, y, top, u, o) {
        const [lx, ly] = o.spot;
        if (o.calm) return;
        petParts(c, u, { n: 16, seed: o.seed, t1: .06, x: lx, y: ly - 1, w: 22, sp: 2.2, v: [26, 74], g: 200, floor: ly + 3, life: [.35, .65], kind: 'chunk', ramp: ICE, z: [1, 2.4] });
        petParts(c, u, { n: 8, seed: o.seed + 1, t1: .3, x: lx, y: ly, w: 26, dir: 0, flat: .35, v: [6, 20], k: 2, g: -5, life: [.5, .9], kind: 'smoke', ramp: MIST.mare, z: [2.4, 4], grow: 5, alpha: .5 });
        if (u < o.D - .3) for (const [j, [fx, fy, ftop, w]] of o.foes.entries()) for (let i = 0; i < 3; i++) {  // a neve miúda em quem ficou lento
          const p = (u * .7 + i / 3 + j * .2) % 1;
          petFade(c, Math.min(1, p * 5, (1 - p) * 4), c2 => bit(c2, 'brilho', fx - w + (i * 9 + 4) % (2 * w) + Math.sin(u * 4 + i * 2) * 2, ftop - 4 + p * (fy - ftop), i ? 7 : 10, ICE, i));
        }
      },
    },
    lingua: {  // a língua do Sapo-rei: sai dele num estalo, gruda no alvo, dá a volta nele e segura
      air(c, x, y, top, u, o) {
        const f = o.foes[0];
        if (!f) return;
        const [fx, fy, ftop, w] = f, dir = fx < x ? -1 : 1, ty = (fy + ftop) / 2 + 1, sx = x + dir * o.half * .6, sy = top + 11, end = Math.max(o.D, .4), wide = Math.min(w, 14) + 1.5;
        const p = o.calm ? 1 : u < 0 ? petOut(1 + u / .2) : u > end ? Math.max(0, 1 - (u - end) / .2) : 1, ex = sx + (fx - dir * wide - sx) * p, ey = sy + (ty - sy) * p, L = Math.hypot(ex - sx, ey - sy), n = Math.max(4, Math.ceil(L * 1.5));
        const pull = o.calm || u < 0 ? 0 : Math.sin(u * 22) * .6, sag = u < 0 || u > end ? 3 * (1 - p) + 1 : 1 + pull, held = u >= 0 && u <= end;
        const band = side => {  // a volta em torno dele, a de trás antes e a da frente depois
          const pts = [];
          for (let a = 0; a <= Math.PI + .01; a += .09) pts.push([fx - dir * Math.cos(a) * wide, ty + side * Math.sin(a) * wide * .36, 1.7]);
          tube(c, pts, TONGUE);
        };
        tube(c, Array.from({ length: n + 1 }, (_, i) => { const q = i / n; return [sx + (ex - sx) * q, sy + (ey - sy) * q + Math.sin(q * Math.PI) * sag, 2.6 - 1.1 * Math.sin(Math.min(1, q * 1.1) * Math.PI * .5)]; }), TONGUE);
        if (held) band(1); else tube(c, [[ex, ey, 2.8], [ex + dir * .8, ey, 2.8]], TONGUE);  // a ponta grudenta
        if (o.calm || u < 0) return;
        if (u < .3) { petHalo(c, ex, ey, 14, '#ffb3c1', .6 * (1 - u / .3), 1); bit(c, 'brilho', ex, ey, 20 - 30 * u, ['#c04066', '#ff9ab8', '#ffe0ea', '#ffffff'], 0); }
        petParts(c, u, { n: 12, seed: o.seed, t1: .06, x: ex, y: ey, dir: dir > 0 ? Math.PI : 0, sp: 2.4, v: [20, 60], g: 130, life: [.25, .5], kind: 'drop', ramp: ['#ffffff', '#ffd0dc', '#ff9ab8'] });
      },
    },
    vento: (() => {  // o catavento do Grifo: dois anéis de vento giram em volta dele, cada um para um lado, com as penas no meio
      const ring = (c, x, y, top, u, o, side) => {
        const off = Math.max(0, u - o.D) / .3, h = y - top, T = o.calm ? 0 : u, wide = o.half > 12 ? 0 : 1;
        if (off >= 1) return;
        petFade(c, Math.min(1, o.calm ? 1 : u / .15) * (1 - off), c2 => {
          for (const [v, dir, name] of [[.16, 1, 'vento'], [.62, -1, wide ? 'vento-p' : 'vento']]) piece(c2, name, x, y - h * v - off * 5 * dir, Math.floor(T * 15) % 12, { side, flip: dir < 0 });
          for (let j = 0; j < 3; j++) {
            const a = T * 3.4 + j * 2.094, sn = Math.sin(a);
            if ((sn < 0 ? -1 : 1) === side) piece(c2, 'pena', x + Math.cos(a) * (o.half + 7 + off * 9), y - h * (.3 + .22 * j) + sn * 5, 1 + (j + Math.floor(T * 5)) % 3, { flip: sn < 0 });
          }
        });
      };
      return {
        floor(c, x, y, top, u, o) { if (u < o.D + .3) petHalo(c, x, y, o.half + 12, '#cfe6f6', .35 * Math.min(1, u / .2, (o.D + .3 - u) / .3), .38); },
        back(c, x, y, top, u, o) { ring(c, x, y, top, u, o, -1); },
        air(c, x, y, top, u, o) {
          ring(c, x, y, top, u, o, 1);
          if (!o.calm && u < .4) petParts(c, u, { n: 10, seed: o.seed, t1: .1, x, y, dir: 0, flat: .34, v: [30, 70], k: 3, g: -4, life: [.35, .6], kind: 'dust', ramp: ['#8aa4bc', '#cfe0ee', '#ffffff'], z: [2, 3.2], grow: 5, alpha: .55 });
        },
      };
    })(),
    veneno: {  // os espinhos do Escorpião abrem dele para todo lado, e o veneno borbulha em quem levou, com a poça no pé
      floor(c, x, y, top, u, o) {
        const v = u - .12, left = o.D - u;
        if (v < 0 || left <= 0) return;
        for (const [fx, fy, , w] of o.foes) { petHalo(c, fx, fy, w + 9, '#7ed04a', .4 * Math.min(1, v / .2, left / .5), .36); petFade(c, Math.min(1, left / .4), c2 => piece(c2, 'poca', fx, fy + 1, o.calm ? 1 : v < .12 ? 0 : left < .5 ? 2 : 1)); }
      },
      air(c, x, y, top, u, o) {
        const cy = y - 8, q = u / .42;
        if (q < 1 && !o.calm) {
          petHalo(c, x, cy, 24, '#c8e070', .5 * (1 - q), .7);
          petFade(c, q < .7 ? 1 : (1 - q) / .3, c2 => rumos.espinho.forEach((a, j) => {
            const r = 6 + (o.R - 6) * petOut(q) * (.86 + .14 * petN(j, 621)), X = x + Math.cos(a) * r, Y = cy + Math.sin(a) * r * .55;
            piece(c2, 'espinho', X, Y, j); if (q > .15) bit(c2, 'gota', X - Math.cos(a) * 9, Y - Math.sin(a) * 6, 6, VENOM, 0);
          }));
        }
        if (u < .12 || u >= o.D) return;
        for (const [k, [fx, fy, ftop, w]] of o.foes.entries()) {
          for (let j = 0; j < 4; j++) {  // a bolha incha, sobe pelo lado e estoura
            const p = o.calm ? .5 : (u * .9 + j * .27 + k * .13) % 1, side = j % 2 ? 1 : -1;
            piece(c, 'bolha', fx + side * (w * .55 + 3 * petN(j, 623 + k)) + Math.sin(p * 9 + j) * 1.2, fy - 2 - p * (fy - ftop) * .95, p < .3 ? 0 : p < .6 ? 1 : p < .88 ? 2 : 3);
          }
          drip(c, fx, fy, ftop, o.calm ? 2 : o.tk, VENOM);
        }
      },
    },
    mordida: {  // a boca do Devorador, pequena, abre em volta do alvo e fecha; fica a boquinha que come a cura
      floor(c, x, y, top, u, o) { const f = o.foes[0]; if (f && u < .6) petShade(c, f[0], f[1], f[3] + 7, 5, .55 * (1 - petSeg(u, .3, .6))); },
      air(c, x, y, top, u, o) {
        const f = o.foes[0];
        if (!f) return;
        const [fx, fy, ftop, w] = f, cy = Math.round((fy + ftop) / 2) + 1, side = fx < x ? 1 : -1;
        if (u < .6) petFade(c, Math.min(1, (.6 - u) / .2), g => petDevoradorChomp(g, fx, cy, fy + 2, o.calm ? 0 : u < 0 ? 1 : Math.max(0, .5 - u * 5), side, true));
        if (u >= 0 && u < .6 && !o.calm) {
          petHalo(c, fx, cy, 24, '#c45aff', .6 * (1 - u / .5), 1);
          petParts(c, u, { n: 20, seed: o.seed, t1: .04, x: fx, y: cy, v: [50, 140], k: 3, g: 60, life: [.18, .42], kind: 'spark', ramp: ['#ffffff', '#e4d8ff', '#b79be0', '#6a4aa0'] });
          petParts(c, u, { n: 8, seed: o.seed + 1, t1: .06, x: fx, y: cy, w: 2 * w, h: 10, v: [14, 34], k: 2, g: -8, life: [.3, .55], kind: 'wisp', ramp: SPARK.sombra, z: [2.4, 4] });
        }
        if (u > .5 && o.D > .8) petDevoradorHunger(c, fx, fy, w > 14 ? ftop + 12 : ftop, u - .5, o.D - .5, o.tk);
      },
    },
    gosmas: (() => {  // três filhotes da Gosmatriz pulam do frasco, ficam na frente dele aos pulinhos, amassam a cada golpe que levam e estouram
      const kids = (c, x, y, u, o, ks) => {
        for (const j of ks) {
          const gx = x + o.dir * [12, 21, 15][j], gy = y + [-4, 1, 7][j], p = o.calm ? 1 : Math.min(1, u / (.28 + j * .06)), after = u - o.D;
          if (after >= 0) {
            if (after < .5 && !o.calm) { if (after < .22) piece(c, 'gosminha', gx, gy, 3); petHalo(c, gx, gy - 4, 13, GOO[2], .6 * (1 - after / .5), .8); petParts(c, after, { n: 11, seed: o.seed + j, t1: .03, x: gx, y: gy - 4, sp: 2.6, v: [30, 80], g: 200, floor: gy + 1, life: [.3, .55], kind: 'drop', ramp: pour(GOO) }); }
            continue;
          }
          const beat = o.calm ? 0 : (u * 2.1 + j * .37) % 1, up = p < 1 ? Math.sin(p * Math.PI) * 16 : beat < .4 ? Math.sin(beat / .4 * Math.PI) * 4 : 0, flat = p >= 1 && ((o.hit && j === o.hit % 3) || (beat >= .4 && beat < .52));
          const X = x + (gx - x) * p, Y = y - 8 + (gy - y + 8) * p;
          petShade(c, X, gy, 6 - up * .15, 1.8, .4); piece(c, 'gosminha', X, Y - up, up > 2 ? 0 : flat ? 2 : 1, { flip: o.dir < 0 });
          if (o.hit && j === o.hit % 3 && !o.calm) petHalo(c, X, Y - 5, 10, '#ffffff', .6, .8);
        }
      };
      return { back: (c, x, y, top, u, o) => kids(c, x, y, u, o, [0]), near: (c, x, y, top, u, o) => kids(c, x, y, u, o, [1, 2]) };
    })(),
    sinete: {  // voa antes da marca, imprime o losango e solta as lascas. A contagem em quem levou vem da reprise.
      air(c, x, y, top, u, o) {
        if (!o.foes.length) return;
        const [fx, fy, ft] = o.foes[0], mid = (ft + fy) / 2;
        if (u < 0) {
          if (!o.calm) {
            const q = 1 + u / .25;
            seal(c, x + (fx - x) * q, top + (mid - top) * q - Math.sin(Math.PI * q) * 8);
          }
          return;
        }
        petHalo(c, fx, mid, 11, '#5ae2d2', o.calm ? .25 : .6 * (1 - petSeg(u, 0, .35)), 1);
        if (!o.calm) petParts(c, u, { n: 5, seed: o.seed, t1: .03, x: fx, y: mid, v: [15, 35], g: 50, life: [.12, .35], kind: 'spark', ramp: ['#ffffff', '#a8fff4', '#5ae2d2', '#1f8a80'] });
      },
    },
    pisao: {  // a marreta do Golem: o baque abre a cratera, uma fileira de pedras salta do chão até cada um que ela pegou, e as estrelas giram em quem ficou tonto
      floor(c, x, y, top, u, o) {
        const hx = x + o.dir * 10;
        if (u < 0) { petShade(c, hx, y, 6 + 24 * (.25 + u), 3 + 8 * (.25 + u), .4); return; }
        petHalo(c, hx, y, 34, '#5ae2d2', .5 * (1 - petSeg(u, 0, .5)), .4);
        petFade(c, 1 - petSeg(u, 1, 1.35), c2 => piece(c2, 'cratera', hx, y, u < .1 ? 0 : u < .7 ? 1 : 2));
        if (o.calm || u > .8) return;
        for (const [k, [fx, fy, , w]] of o.foes.entries()) {
          const L = Math.hypot(fx - hx, fy - y), n = Math.floor((L - w * .5) / 6);
          for (let j = 1; j <= n; j++) {
            const q = petSeg(u, j * .025, j * .025 + .45), s = j * 6 / L;
            if (q > 0 && q < 1) bit(c, 'pedra', hx + (fx - hx) * s + (petN(j, 631 + k) - .5) * 5, y + (fy - y) * s - Math.sin(Math.min(1, q * 1.4) * Math.PI) * 5, (10 + 8 * petN(j, 632 + k)) * (1 - .4 * q), STONE, j, j % 2 > 0);
          }
        }
      },
      air(c, x, y, top, u, o) {
        const hx = x + o.dir * 10;
        if (u < .45 && !o.calm) petFade(c, Math.min(1, (.45 - u) / .15), g => petArmIcon(g, 'pisao', hx - 12, u < 0 ? y - 44 - 26 * (.25 + u) : y - 22, 2, true));
        if (u >= 0 && !o.calm) {
          petHalo(c, hx, y - 3, 30, '#d8fff8', .65 * (1 - petSeg(u, 0, .22)), .6);
          petParts(c, u, { n: 15, seed: o.seed, t1: .04, x: hx, y: y - 2, w: 18, sp: 1.9, v: [46, 120], g: 240, floor: y + 3, life: [.6, 1], kind: 'chunk', ramp: STONE, z: [1.4, 3.6] });
          petParts(c, u, { n: 15, seed: o.seed + 1, t1: .05, x: hx, y, w: 12, dir: 0, flat: .36, v: [50, 40 + o.R * 2.4], k: 3, g: -4, life: [.45, .85], kind: 'dust', ramp: MIST.rocha, z: [2.6, 4.6], grow: 7, alpha: .75 });
          petParts(c, u, { n: 10, seed: o.seed + 2, t1: .03, x: hx, y: y - 3, sp: 2.2, v: [60, 150], k: 2, g: 120, life: [.18, .4], kind: 'spark', ramp: ['#ffffff', '#b8fff4', '#5ae2d2', '#1f8a80'] });
        }
        if (u >= 0 && u < o.D) for (const [fx, fy, ftop] of o.foes) mark(c, 'stun', fx, fy, ftop, o.tk);
      },
    },
  };

  // -- a sonda: até onde vai o alcance dele. O dono (28/12/2026): "uma sonda no chão pra mostrar até onde vai o alcance sem poluir
  //    muito, hoje não dá pra saber". É o alcance da regra, ponto a ponto, no chão de verdade daquele lugar (na defesa, o campo
  //    redondo é dobrado pelas rotas da pintura). O contorno sai em volta do pé, com um raio por direção, e nunca se cruza.
  const RAYS = 64, SOFT = 3;
  function outline([cx, cy], ring, [lx, ly] = [0, 0]) {  // ring(a): o ponto da cena no fim do alcance, na direção a da regra; [lx, ly], o espaço da briga em volta dele. Devolve o raio de cada direção da tela
    const pts = Array.from({ length: 96 }, (_, i) => { const [x, y] = ring(i / 96 * Math.PI * 2); return [x - cx, y - cy]; });
    const reach = new Array(RAYS).fill(0);
    const turn = ([x, y]) => Math.atan2(y, x) / (Math.PI * 2) * RAYS;
    for (let j = 0, next = turn(pts[0]); j < 96; j++) {  // cada trecho da volta só olha as direções que cobre; onde ela dobra, vale o ponto mais longe
      const [ax, ay] = pts[j], [bx, by] = pts[(j + 1) % 96], dx = bx - ax, dy = by - ay, from = next;
      next = turn([bx, by]);
      const more = next - from - Math.round((next - from) / RAYS) * RAYS;
      for (let i = Math.ceil(Math.min(from, from + more) - 1e-6); i <= Math.max(from, from + more) + 1e-6; i++) {
        const a = i / RAYS * Math.PI * 2, ux = Math.cos(a), uy = Math.sin(a), den = dx * uy - dy * ux, n = (i % RAYS + RAYS) % RAYS;
        if (Math.abs(den) < 1e-6) continue;
        const k = clamp((ay * ux - ax * uy) / den), r = (ax + k * dx) * ux + (ay + k * dy) * uy;
        if (r > reach[n]) reach[n] = r;
      }
    }
    const soft = (list, n) => list.map((_, i) => { let sum = 0; for (let j = -n; j <= n; j++) sum += list[(i + j + RAYS) % RAYS]; return sum / (2 * n + 1); });
    // sempre uma volta cheia: na quina do campo, a dobra das rotas e o espaço da briga davam uma forma de escudo. Cada quarto dela vai, no
    // mínimo, até a elipse que passa pelas suas duas pontas
    const full = list => list.map((r, i) => {
      const a = i / RAYS * Math.PI * 2, C = Math.cos(a), S = Math.sin(a), rx = list[C >= 0 ? 0 : RAYS / 2], ry = list[S >= 0 ? RAYS / 4 : RAYS * 3 / 4];
      return Math.max(r, rx * ry / Math.hypot(ry * C, rx * S));
    });
    const smooth = soft(soft(reach, SOFT), SOFT), least = lx && oval(lx, ly), out = soft(full(least ? smooth.map((r, i) => Math.max(r, least[i])) : smooth), 1);
    return out;
  }
  const far = (radii, a) => { const t = ((a / (Math.PI * 2) * RAYS) % RAYS + RAYS) % RAYS, i = Math.floor(t), f = t - i; return radii[i] * (1 - f) + radii[(i + 1) % RAYS] * f; };
  // O traço: uma faixa bem fraca por dentro, que diz de que lado da linha fica o alcance, e tracinhos claros com a sombra escura embaixo,
  // para ler na areia e na noite. `foes`: o pé de cada um que ele enfrenta. Longe deles a sonda descansa, quase apagada; quem chega perto a
  // acende, e o trecho por onde ele cruza fica branco. `asked`: alguém pediu para ver (o toque na barra); `size` abre e fecha
  function probe(c, [cx, cy], radii, el, { tick = 0, foes = [], asked = false, size = 1, tones = petK(el) } = {}) {
    if (size <= .02) return;
    const k = tones, a0 = c.globalAlpha, marks = [], steps = Math.max(90, Math.min(480, Math.ceil(radii.reduce((n, r) => n + r, 0) / RAYS * size * 8.6)));  // um ponto a cada .7 de unidade
    const at = a => { const r = far(radii, a) * size; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; };
    let len = 0, last = at(0);
    for (let i = 1; i <= steps; i++) { const a = i / steps * Math.PI * 2, p = at(a); len += Math.hypot(p[0] - last[0], p[1] - last[1]); marks.push([p[0], p[1], len, a]); last = p; }
    const seen = foes.map(([x, y]) => { const a = Math.atan2(y - cy, x - cx); return [a, Math.hypot(x - cx, y - cy) / Math.max(1, far(radii, a))]; });
    const force = asked ? 1.15 : .5 + .5 * seen.reduce((m, [, q]) => Math.max(m, clamp((1.9 - q) / .6)), 0), near = seen.map(([a, q]) => [a, clamp(1 - Math.abs(q - 1) / .24)]).filter(([, w]) => w > 0);
    const hot = a => near.reduce((m, [b, w]) => { let d = Math.abs(a - b) % (Math.PI * 2); d = Math.min(d, Math.PI * 2 - d); return Math.max(m, w * clamp(1.4 - d / .3)); }, 0);
    const edge = q => { for (let i = 0; i < steps; i += 3) { const X = cx + (marks[i][0] - cx) * q, Y = cy + (marks[i][1] - cy) * q; if (i) c.lineTo(X, Y); else c.moveTo(X, Y); } c.closePath(); };
    if (asked) { c.fillStyle = k[2]; c.beginPath(); edge(1); c.globalAlpha = a0 * .13; c.fill(); }  // o toque pinta o chão inteiro do alcance; sozinha, a sonda é só a beira
    c.fillStyle = k[1];
    for (const [q0, q1, alpha] of [[1, .93, .16], [.93, .84, .08]]) { c.beginPath(); edge(q0); edge(q1); c.globalAlpha = a0 * alpha * force * (asked ? 1.5 : 1); c.fill('evenodd'); }
    const run = calmMotion() ? 0 : tick * .25, lots = [[], [], []];  // os tracinhos, por quanto o inimigo está perto da linha ali: longe, chegando e em cima dela
    for (const [x, y, d, a] of marks) if (((d + run) % 9 + 9) % 9 < 5) lots[Math.round(2 * hot(a))].push([Math.round(x * 2) / 2, Math.round(y * 2) / 2]);
    lots.forEach((lot, g) => {
      if (!lot.length) return;
      const draw = (col, alpha, dy, h) => { c.fillStyle = col; c.globalAlpha = a0 * Math.min(1, alpha * force); c.beginPath(); for (const [x, y] of lot) c.rect(x, y + dy, 1, h); c.fill(); };
      draw(k[0], (asked ? .5 : .4) + .15 * g, .5, .5);
      draw(g ? '#ffffff' : k[3], (asked ? .85 : .75) + .125 * g, asked ? -.5 : 0, asked ? 1 : .5);
    });
    c.globalAlpha = a0;
  }
  const oval = (rx, ry) => Array.from({ length: RAYS }, (_, i) => { const a = i / RAYS * Math.PI * 2; return rx * ry / Math.hypot(ry * Math.cos(a), rx * Math.sin(a)); });  // a área redonda de um poder, no mesmo traço

  // -- os ícones --
  // Um ladrilho pintado por talento, escolha, habilidade e poder, com o fundo na cor do galho. São três medidas da mesma pintura, e
  // nenhuma se estica: quem pede diz qual quer. A folha é fundo de CSS, e só baixa quando o primeiro aparece
  const tile = new Map(icones.chaves.map((key, i) => [key, i]));
  document.documentElement.style.setProperty('--petmi', `url("${atlas.icones}")`);
  function icon(key, n = 48, cls = '') {
    const i = tile.get(key) ?? tile.get('brilho'), cols = icones.colunas, rows = Math.ceil(icones.chaves.length / cols), top = icones.lados.slice(0, icones.lados.indexOf(n)).reduce((y, l) => y + l * rows, 0);
    return `<i class="petmi${cls ? ` ${cls}` : ''}" data-n="${n}" style="--x:${-(i % cols) * n}px;--y:${-(top + Math.floor(i / cols) * n)}px" aria-hidden="true"></i>`;
  }
  const CHIP = { brasa: ['labareda', 17], mare: ['gota', 14], folha: ['folha', 16], raio: ['faisca', 14], sombra: ['fiapo', 18], rocha: ['pedra', 14] }, chips = new Map();
  function chip(el) {  // a matéria do segundo elemento, solta no canto do poder: o fogo com pedra não é o fogo com água
    if (!CHIP[el]) return '';
    if (!chips.has(el)) {
      if (!sheet('miudezas')) return '';
      const cv = Object.assign(document.createElement('canvas'), { width: 20, height: 20 }), c = cv.getContext('2d'), [kind, px] = CHIP[el], ink = Array(4).fill('#0c1f27');
      c.scale(2, 2);  // a miudeza tem dois pixels por unidade
      for (const [dx, dy] of [[-.5, 0], [.5, 0], [0, -.5], [0, .5]]) bit(c, kind, 5 + dx, 5 + dy, px, ink, 1);
      bit(c, kind, 5, 5, px, toneOf(el), 1);
      chips.set(el, cv.toDataURL());
    }
    return `<img class="petmichip" src="${chips.get(el)}" width="20" height="20" alt="">`;
  }
  function glyph(c, key, x, y) {  // o mesmo desenho sem o ladrilho, com contorno, para subir em cima da cabeça na luta: o meio em x, o pé em y
    const i = glifos.chaves.indexOf(key), im = sheet('glifos'), n = glifos.lado;
    if (i < 0 || !im) return;
    c.drawImage(im, i % glifos.colunas * n, Math.floor(i / glifos.colunas) * n, n, n, Math.round(x * 2) / 2 - n / 4, Math.round(y * 2) / 2 - n / 2, n / 2, n / 2);
  }

  // Pede as folhas antes da hora: as que todos usam, o poder de cada elemento (`s`, os tamanhos), o desenho de cada par (`big`) e as
  // peças das armas. Devolve se já chegaram todas
  function warm({ els = [], s = [1], pairs = [], big = [1.3], arms = false } = {}) {
    const need = new Set(['miudezas', 'golpes', 'habilidades', 'glifos', ...(arms ? ['armas'] : [])]);
    for (const el of els) for (const size of s) need.add((poderes[el] ? el : 'neutro') + sized(size)[1]);
    for (const [a, b] of pairs) for (const size of big) need.add(combos[comboKey(a, b)].folha + SPANS.find(([from]) => size >= from)[1]);
    return [...need].map(k => !!sheet(k)).every(Boolean);
  }

  return { sheet, cast, charge, stream, leap, shot, hit, bolt, matter, warm, stamp, sized, poderes, combo, comboKey, skills, arms, mark, marks, wear, icon, chip, glyph, piece, bit, mix, outline, probe, oval, far, SPARK, MIST, STONE, EARTH, GLOW };
})();
