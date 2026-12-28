// Os chefões. Cada um é uma folha de poses pintadas na grade das cenas (dois pixels da pintura por unidade): parado, passo,
// preparando, atacando e cansado, as mesmas cinco com ele ferido, e o que sobra dele com a relíquia. As folhas saem de
// docs/cenas/chefes/ (scripts/pacotes_pintados.py), uma por chefão, e chegam quando alguém precisa delas. A fúria é a mesma
// pintura com outras cores. A Rainha das Doze é montada na hora: a roda das doze joias, a cauda, os pescoços dos
// filhos saindo de dentro da enroscada e, na frente deles, o corpo dela.
// Quem desenha recebe um corpo medido em unidades da cena, com o pé no meio e duas unidades acima da beira de baixo
// (`petCvDraw` o põe na tela), e `at(ponto)` diz de onde sai cada golpe, a partir do pé.
function petCvDraw(c, cv, ...a) {  // o corpo pintado tem dois pixels por unidade, e quem desenha continua pensando em unidades: (x, y) ou o recorte e o destino
  const k = cv.k || 1, src = cv.src || cv;
  if (a.length < 8) c.drawImage(src, a[0], a[1], cv.width, cv.height);
  else c.drawImage(src, a[0] * k, a[1] * k, a[2] * k, a[3] * k, a[4], a[5], a[6], a[7]);
}
function petCvRead(cv) {  // os pontos do corpo, um por unidade da cena: a caixa e a silhueta saem daqui
  let src = cv;
  if (cv.src) { src = document.createElement('canvas'); src.width = cv.width; src.height = cv.height; const g = src.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(cv.src, 0, 0, cv.width, cv.height); }
  return src.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, cv.width, cv.height).data;
}
function petCvLike(cv, paint) {  // outra tela igual a esta, com os pontos mudados por `paint(dados, largura, altura)`
  const src = cv.src || cv, w = document.createElement('canvas'); w.width = src.width; w.height = src.height;
  const c = w.getContext('2d', { willReadFrequently: true }); c.drawImage(src, 0, 0);
  const img = c.getImageData(0, 0, w.width, w.height); paint(img.data, w.width, w.height); c.putImageData(img, 0, 0);
  return cv.src ? { src: w, width: cv.width, height: cv.height, k: cv.k } : w;
}

const petChiefs = (() => {
  const { atlas, bichos, rainha, baus, caixas, tesouro, retratos, pecas } = PET_PACKS.chefes, { canvas, dress, keep } = petMobs.kit;
  const CALM = 0, STEP = 1, READY = 2, STRIKE = 3, TIRED = 4, HURT = 5, RELIC = 10, OPEN = { 1: 11, 0: 16 };  // a ordem da folha; a ferida repete as cinco primeiras, e a Gosmatriz também: com a bolsa pequena aberta e com as duas
  const DEN = 2, INK = '#1e1834';  // os pixels da pintura por unidade da cena e a tinta do contorno
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;
  const dot = (c, ink, x, y, w = 1, h = w) => { c.fillStyle = ink; c.fillRect(Math.round(x * 2) / 2, Math.round(y * 2) / 2, w / 2, h / 2); };  // no pixel da pintura
  const keyOf = key => bichos[key] ? key : 'reigosma';
  const sheet = petSheets(atlas, () => {});

  // -- as cores: a fúria e a lanterna apagada trocam cor por cor; a Gosmatriz ainda veste o elemento do lugar
  const rgb = h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
  function swap(data, table) {
    const to = new Map(Object.entries(table).map(([a, b]) => [parseInt(a, 16), rgb(b)]));
    for (let i = 0; i < data.length; i += 4) { const v = data[i + 3] && to.get(data[i] << 16 | data[i + 1] << 8 | data[i + 2]); if (v) data.set(v, i); }
  }
  const strips = new Map();
  function strip(key, { mood = 1, off = false, el = null }) {  // as poses numa tira só, na cor de agora
    const b = bichos[key], own = b.veste && el && PET_MOB_RAMPS[el] ? el : null, id = `${key}:${mood === 2 ? 'furia' : ''}:${off ? 'off' : ''}:${own || ''}`;
    if (strips.has(id)) return strips.get(id);
    const im = sheet(key);
    return im && keep(strips, id, im, b.q, px => {
      if (own) dress(px.data, own, { cor: b.veste });
      if (mood === 2 && b.furia) swap(px.data, b.furia);
      if (off && b.apaga) swap(px.data, b.apaga);
    });
  }

  // -- a pose: `atk` 1 prepara, 2 bate, 3 é o golpe de longe (cada um tem o seu), 4 o mergulho da Ave-trovão e 5 o cansaço
  const FAR = { saporei: STRIKE, avetrovao: READY, devoradorrei: CALM };
  function pose(key, { atk = 0, tick = 0, walk = false, phase = 1, rest = false, sac = 2 } = {}) {  // `as` é a pose; `i`, a célula dela na folha
    const how = bichos[key].anda, still = rest || calmMotion(), n = +atk || 0, breath = still ? 0 : (tick >> 3) % 2 * 2;
    const cell = (as, low = 0) => ({ as, low, i: as + (phase === 3 ? HURT : bichos[key].bolsas && OPEN[Math.min(sac, phase === 2 ? 1 : 2)] || 0) });  // as bolsas dela estouram com a vida (uma em cada fase) e ficam abertas enquanto ela está exposta
    if (n) return n === 5 ? cell(TIRED, breath) : cell(n === 3 ? FAR[key] ?? READY : n === 1 ? READY : STRIKE);
    const beat = still ? 0 : how === 'ondula' && !walk ? (tick >> 3) % 2 : (tick >> 2) % 2;  // quem voa bate a asa, quem ondula se estica devagar, quem anda dá o passo
    return how !== 'anda' || walk ? cell(beat ? STEP : CALM) : cell(CALM, breath);  // parado, ele respira: o corpo desce um tico
  }
  const cutOf = h => Math.round(h * .62);  // a linha onde o corpo cede quando respira
  function spots(b, which, i, low, dir) {  // os lugares marcados na pintura (a boca, os olhos, os rasgos), a partir do pé
    const p = b.pontos?.[which]?.[i], [, , , h = 0, , dy = 0] = b.q[i] || [];
    return !p ? [] : (Array.isArray(p[0]) ? p : [p]).map(([x, y, r]) => [Math.round(dir * x / DEN), Math.round((y + (y < dy + cutOf(h) ? low : 0)) / DEN), ...(r ? [r / DEN] : [])]);
  }
  const marks = (b, i, low, dir) => ({  // `all` traz todos; `at`, o primeiro, e sem marca nenhuma o meio do corpo
    all: which => spots(b, which, i, low, dir),
    at: which => spots(b, which, i, low, dir)[0] || [0, -Math.round(b.alto / 2)],
  });

  // -- o corpo na tela dele: o pé fica em (width / 2, height - 2), em unidades
  function stand(parts, bits) {  // parts: [tela, sx, sy, w, h, dx, dy, dir], a partir do pé, na ordem de pintar
    const reach = Math.max(...parts.map(([, , , w, , dx]) => Math.max(-dx, dx + w))), up = Math.max(...parts.map(q => -q[6]));
    const width = Math.ceil(reach / DEN + 1) * 2, height = Math.ceil(up / DEN) + 3, src = canvas(width * DEN, height * DEN), g = src.getContext('2d');
    g.imageSmoothingEnabled = false;
    for (const [im, sx, sy, w, h, dx, dy, dir = 1] of parts) {
      g.save(); g.translate(width * DEN / 2, (height - 2) * DEN); g.scale(dir, 1); g.drawImage(im, sx, sy, w, h, dx, dy, w, h); g.restore();
    }
    return { src, width, height, k: DEN, ...bits };
  }
  function shelf(max) {  // o que já foi montado fica guardado; cheio, recomeça
    const kept = new Map();
    return (id, make) => { let b = kept.get(id); if (!b && (b = make())) { if (kept.size >= max) kept.clear(); kept.set(id, b); } return b; };
  }
  const bodies = shelf(140);
  function body(key, o = {}) {  // o chefão nesta pose, na cor e no lado de agora; enquanto a folha não chega, o vulto dele
    key = keyOf(key);
    const b = bichos[key], { phase = 1, dir = 1, el = null } = o, d = dir < 0 ? -1 : 1, off = key === 'devoradorrei' && o.atk === 3, p = o.relic ? { as: RELIC, i: RELIC, low: 0 } : pose(key, o);
    const S = strip(key, { mood: phase, off, el });
    if (!S) return wait(key, b, d);
    if (pecas) sheet('pecas');  // o que os momentos usam chega junto com o corpo
    return bodies(`${key}:${phase === 2 ? 2 : 1}:${off ? 1 : 0}:${b.veste ? el : ''}:${p.i}:${p.low}:${d}`, () => {
      const [sx, w, h, dx, dy] = S.at[p.i], cut = cutOf(h);
      const parts = p.low ? [[S.cv, sx, cut + p.low, w, h - cut - p.low, dx, dy + cut + p.low, d], [S.cv, sx, 0, w, cut, dx, dy + p.low, d]] : [[S.cv, sx, 0, w, h, dx, dy, d]];
      return stand(parts, { key, mad: phase === 2, pose: p.as, dark: off, ...marks(b, p.i, p.low, d) });
    });
  }
  const look = (key, o) => { key = keyOf(key); const p = pose(key, { rest: true, ...o }); return marks(bichos[key], p.i, p.low, o.dir < 0 ? -1 : 1); };
  const at = (key, which, o = {}) => look(key, o).at(which), all = (key, which, o = {}) => look(key, o).all(which);  // o ponto sem o corpo na mão: na pose que `o` disser
  const waist = key => -at(key, 'meio')[1];  // a altura do meio do corpo, onde o golpe acerta
  const sway = (key, t, mad = false) => bichos[keyOf(key)].anda !== 'voa' || calmMotion() ? 0 : Math.round(Math.sin(t / (mad ? 2.5 : 6)) * (mad ? 1 : 2));  // só quem voa sobe e desce no ar
  // De onde sai o golpe de cada um, na pose em que ele solta: quem cospe, bate ou rasga, na do golpe; quem puxa ou mira, na que prepara
  const MUZZLE = { dragao: 'boca', saporei: 'boca', sombra: 'boca', avetrovao: 'crista', escorpiao: 'ferrao', kraken: 'sifao', golem: 'punho', mamute: 'pata', grifo: 'ponta', devoradorrei: 'lanterna', ent: 'bengala' };
  const muzzle = (key, o = {}) => at(key, MUZZLE[key] || 'meio', { ...o, atk: ['saporei', 'avetrovao'].includes(key) ? 3 : ['escorpiao', 'sombra', 'devoradorrei'].includes(key) ? 1 : 2 });
  const waits = shelf(30);
  const wait = (key, b, d) => waits(`${key}:${d}`, () => {  // o vulto: a sombra do tamanho dele, com os olhos acesos
    const w = Math.round(b.largo * DEN * .7), h = Math.round(b.alto * DEN * .8), cv = canvas(w, h), g = cv.getContext('2d');
    petDisc(g, INK, w >> 1, h >> 1, (w >> 1) - 2, (h >> 1) - 2);
    for (const s of [-1, 1]) petPx(g, '#fff2c8', (w >> 1) + d * 14 + s * 9, Math.round(h * .36), 5, 5);
    return stand([[cv, 0, 0, w, h, -(w >> 1), -h, 1]], { key, pose: CALM, waiting: true, ...marks(b, CALM, 0, d) });
  });

  // -- a Rainha das Doze: a serpente em cada humor e, saindo de dentro da enroscada, três pescoços que vão virando a cabeça
  //    de cada filho. O da fase vem na frente; os outros dois, atrás, o de quem já lutou caído. Cada um balança no seu tempo
  const MOODS = ['calma', 'calma', 'furia', 'ferida'], TAIL = ['mamute', 'golem', 'ent', 'escorpiao'];  // com quem bate no chão ou ferroa, a garra da cauda dela desce junto
  const thrones = shelf(72), son = key => rainha.filhos[key] ? key : 'dragao';
  const QUEEN_WAIT = { largo: 118, alto: 102, q: [], pontos: {} };
  function neck(parts, im, [sx, sy, w, h, dx, dy], [bx, by], turn, d, lean, top, from = 0) {  // o pescoço em faixas: de `from` para cima, quanto mais alto, mais ele pende; de `top` para cima, vai inteiro
    for (let j = 0; j < h; j += 3) {
      const u = clamp((dy + j + 1 - from) / (top - from), 0, 1);
      parts.push([im, sx, sy + j, w, Math.min(3, h - j), turn * bx + dx + Math.round(turn * lean * u * u), by + dy + j, d * turn]);
    }
  }
  function queen(front, back = [], { phase = 1, dir = 1, atk = 0, tick = 0, rest = false } = {}) {  // `front` é a cabeça da frente, e `back`, as de trás: [chave, cansada]
    const d = dir < 0 ? -1 : 1, key = son(front), n = +atk || 0, beat = rest || calmMotion() ? -1 : (tick >> 1) % 8, others = back.map(([k, tired]) => [son(k), tired ? 1 : 0]);
    const body = sheet('rainha'), art = [key, ...others.map(b => b[0])].map(k => sheet(`rainha-${k}`));
    if (!body || art.some(im => !im)) return wait('rainha', QUEEN_WAIT, d);
    const mood = n === 5 ? (phase === 3 ? 'cansada-ferida' : 'cansada') : MOODS[phase] || 'calma', bite = n === 2 ? 1 : 0, hit = bite && TAIL.includes(key) ? 1 : 0;
    return thrones(`${key}:${others}:${mood}:${bite}:${n === 1 ? 1 : 0}:${beat}:${d}`, () => {
      const parts = [], R = rainha, wheel = R.corpo[`roda:${phase === 3 ? 'ferida' : mood === 'furia' ? 'furia' : 'calma'}`], wave = i => beat < 0 ? 0 : Math.sin((beat / 8 + i * .37) * 6.283), F = R.filhos[key];
      parts.push([body, ...wheel, d]);
      if (hit) parts.push([body, ...R.corpo['cauda:1'], d]); else neck(parts, body, R.corpo['cauda:0'], [0, 0], 1, d, wave(3) * 4, R.corpo['cauda:0'][5]);
      parts.push([body, ...R.corpo[`${mood}:0`], d]);
      others.forEach(([k, tired], i) => neck(parts, art[i + 1], R.filhos[k].q[2 + tired], (tired ? R.trono.caido : R.trono.tras)[i], i ? 1 : -1, d, wave(i + 1) * (tired ? 1.5 : 3.5), R.filhos[k].gola[2 + tired]));
      const lean = wave(0) * (n ? .8 : 2.4) + (n === 1 ? -7 : n === 2 ? 5 : n === 5 ? 9 : 0), low = n === 5 ? 16 : 0;  // na carga ele recua, no bote avança e, cansado, afunda na enroscada
      neck(parts, art[0], F.q[bite].map((v, i) => i === 3 ? v - low : v), [0, low], 1, d, lean, F.gola[bite]);
      neck(parts, body, R.corpo[`${mood}:1`], [0, 0], 1, d, wave(4) * (n ? 1 : 2), -136, -46);  // ela mesma balança, como uma naja: só o que passa da enroscada
      const goes = ([x, y, ...r]) => [x + lean, y + low, ...r], at = { boca: goes(F.boca[bite]), cabeca: goes(F.cabeca[bite]), garra: R.trono.garra, ferrao: R.trono.ferrao, meio: [0, -84] };
      if (F.lanterna) at.lanterna = goes(F.lanterna[bite]);
      const spot = which => { const [x, y, r] = at[which] || at.meio; return [Math.round(d * x / DEN), Math.round(y / DEN), ...(r ? [r / DEN] : [])]; };
      const cv = stand(parts, { key: 'rainha', front: key, at: spot, all: which => at[which] ? [spot(which)] : [] });
      return Object.assign(cv, { gems: gemsOf(cv, body, wheel, d) });
    });
  }
  function gemsOf(cv, body, [sx, sy, , , dx, dy], d) {  // as joias da roda à vista: a que um pescoço cobre tem ali outra cor, e não brilha por cima dele
    const all = Object.entries(rainha.joias), g = canvas(all.length, 2).getContext('2d', { willReadFrequently: true });
    all.forEach(([, [x, y]], i) => {
      g.drawImage(cv.src, cv.src.width / 2 + (d > 0 ? x : -x - 1), cv.src.height - 2 * DEN + y, 1, 1, i, 0, 1, 1);
      g.drawImage(body, sx + x - dx, sy + y - dy, 1, 1, i, 1, 1, 1);
    });
    const px = g.getImageData(0, 0, all.length, 2).data, same = i => [0, 1, 2].every(k => Math.abs(px[i * 4 + k] - px[(i + all.length) * 4 + k]) < 9);
    return Object.fromEntries(all.filter((_, i) => same(i)).map(([k, [x, y]]) => [k, [Math.round(d * x / DEN), Math.round(y / DEN)]]));
  }
  function nest(dir = 1) {  // o que fica quando ela volta para o fundo do vale: a pele que ela largou e o ovo de nácar
    const im = sheet('rainha'), q = rainha.corpo['resto:0'], p = rainha.trono.ovo;
    return im && q ? thrones(`ninho:${dir}`, () => stand([[im, ...q, dir < 0 ? -1 : 1]], { key: 'rainha', at: () => [Math.round((dir < 0 ? -1 : 1) * p[0] / DEN), Math.round(p[1] / DEN)], all: () => [] })) : null;
  }

  // -- o que anda em cada um por cima da pintura: a luz que pulsa num ponto e o que ele solta. Furioso, solta mais
  const ball = (c, ink, x, y, r) => { c.fillStyle = ink; for (let j = -r; j <= r; j += .5) { const h = Math.round(Math.sqrt(Math.max(0, r * r - j * j)) * 2) / 2; if (h) c.fillRect(Math.round(x * 2) / 2 - h, Math.round((y + j) * 2) / 2, h * 2, .5); } };
  const BITS = {  // (c, x, y, k): k vai de 0 a 1
    brasa(c, x, y, k) { dot(c, k < .35 ? '#fff0b0' : k < .7 ? '#ffb347' : '#d8502c', x + Math.sin(k * 8) * 3, y - k * 16, k < .6 ? 3 : 2); },
    fumaca(c, x, y, k, d) { c.globalAlpha *= .5 * (1 - k); ball(c, '#7d7488', x + d * k * 8, y - k * 13, 1 + k * 1.8); ball(c, '#a49bb0', x + d * k * 8 - .5, y - k * 13 - 1, .5 + k); },
    vapor(c, x, y, k, d) { c.globalAlpha *= .5 * (1 - k); ball(c, '#eaf6ff', x + d * (2 + k * 12), y + k * 2, .5 + k * 2.6); ball(c, '#eaf6ff', x + d * (k * 8), y + k * 3, k * 1.8); },
    pena(c, x, y, k) { const X = x + Math.sin(k * 9) * 6, Y = y + k * 34; dot(c, '#1d2f66', X, Y, 5, 2); dot(c, '#5b8fe0', X + .5, Y, 3, 1); },
    folha(c, x, y, k, d, ink = '#6cae4c') { const X = x + Math.sin(k * 9) * 6, Y = y + k * 36; dot(c, ink, X, Y, k % .3 < .15 ? 5 : 3, k % .3 < .15 ? 2 : 3); },
    bolha(c, x, y, k) { const r = k < .85 ? .5 + k * 1.5 : 2.5, Y = y - k * 6; c.globalAlpha *= k < .85 ? .9 : .4; ball(c, '#a8dcf8', x, Y, r); if (k < .85) { ball(c, '#3f7fc4', x + .5, Y + .5, r - 1); dot(c, '#ffffff', x - r * .5, Y - r * .5, 1); } },
    poeira(c, x, y, k) { c.globalAlpha *= .8 * (1 - k); dot(c, '#b9ab94', x, y + k * k * 26, 3); },
    fiapo(c, x, y, k) { c.globalAlpha *= 1 - k; dot(c, k < .4 ? '#8a6ad8' : '#3a2264', x + Math.sin(k * 6) * 4, y - k * 18, 3, 5); },
    luz(c, x, y, k) { c.globalAlpha *= 1 - k; dot(c, '#e6d6ff', x + Math.sin(k * 7) * 3, y - k * 20, k < .5 ? 3 : 2); },
    floco(c, x, y, k) { const X = x + Math.sin(k * 6) * 4, Y = y + k * 30; dot(c, '#ffffff', X - .5, Y, 3, 1); dot(c, '#ffffff', X, Y - .5, 1, 3); },
    veneno(c, x, y, k) { dot(c, '#2a4a10', x - .5, y - .5 + k * k * 34, 4, 5); dot(c, '#b4f060', x, y + k * k * 34, 2, 3); },
    lama(c, x, y, k) { dot(c, '#4a3320', x, y + k * k * 20, 3, 4); },
    geleia(c, x, y, k) { dot(c, '#7a68c0', x - .5, y - .5 + k * k * 26, 4, 5); dot(c, '#e8defc', x, y + k * k * 26, 2, 3); },
    tinta(c, x, y, k) { dot(c, '#241238', x, y + k * k * 24, 3, 5); },
  };
  const LIGHT = { dragao: ['coracao', '#ff8a2a', 15], golem: ['nucleo', '#5ae2d2', 14], escorpiao: ['bolsa', '#9ae05a', 13], devoradorrei: ['lanterna', '#ffc45a', 17] };  // a luz de dentro: de onde, a cor e o raio
  const FURY = { dragao: '#ffd98a', golem: '#ffa04a', escorpiao: '#c8ff70', devoradorrei: '#ff9a4a' };  // a mesma luz, com ele furioso
  const ARC = { avetrovao: ['crista', 'ponta', ['#f0a81a', '#fffbe0'], 23], grifo: ['fundo', 'ponta', ['#3aaee0', '#ffffff']] };  // o raio que estala entre duas pontas: o amarelo é o da Ave-trovão. O do Grifo é azul-claro, de uma asa à outra, e só na carga e na fúria
  const SHED = {  // o que solta: [o quê, de onde, de quantos em quantos quadros, a partir de qual fase]
    dragao: [['fumaca', 'narina', 22], ['brasa', 'coracao', 13, 2], ['brasa', 'dorso', 9, 3]], avetrovao: [['pena', 'dorso', 17, 3]], grifo: [['pena', 'dorso', 19, 3]],
    kraken: [['bolha', 'poca', 12], ['tinta', 'sifao', 15, 3]], golem: [['poeira', 'ombro', 19, 2]], sombra: [['fiapo', 'alto', 9], ['luz', 'rasgo', 11, 3]],
    ent: [['folha', 'copa', 19]], mamute: [['vapor', 'tromba', 24], ['floco', 'dorso', 15]], escorpiao: [['veneno', 'ferrao', 21, 2]], saporei: [['lama', 'boca', 25]], reigosma: [['geleia', 'dorso', 23, 3]],
  };
  function spark(c, x0, y0, x1, y1, tick, [edge, core]) {  // o raio entre duas pontas: em zigue-zague, com o miolo branco
    const n = Math.max(3, Math.round(Math.hypot(x1 - x0, y1 - y0) / 6)), nx = -(y1 - y0), ny = x1 - x0, l = Math.hypot(nx, ny) || 1, pts = [];
    for (let i = 0; i <= n; i++) { const j = i && i < n ? (petH2(tick, i) - .5) * 9 : 0; pts.push([mix(x0, x1, i / n) + nx / l * j, mix(y0, y1, i / n) + ny / l * j]); }
    for (const [ink, t] of [[edge, 3], [core, 1]]) for (let i = 0; i < n; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], m = Math.max(1, Math.ceil(Math.max(Math.abs(bx - ax), Math.abs(by - ay)) * 2));
      for (let j = 0; j <= m; j++) dot(c, ink, mix(ax, bx, j / m) - t / 4, mix(ay, by, j / m) - t / 4, t);
    }
  }
  function live(c, cv, x, y, { phase = 1, dir = 1, tick = 0 } = {}) {
    if (cv.waiting) return;
    const calm = calmMotion(), alpha = c.globalAlpha, { key } = cv, pick = (which, i) => { const l = cv.all(which); return l[i % l.length]; };
    if (key === 'rainha') return shine(c, cv, x, y, phase, tick, calm);
    const glow = !cv.dark && LIGHT[key], p0 = glow && pick(glow[0], 0);
    const weak = key === 'devoradorrei' && cv.pose === TIRED;  // cansado, a lanterna dele fraqueja. Apagada é só na mordida, quando ninguém o acerta
    if (p0) petHalo(c, x + p0[0], y + p0[1], glow[2] * (weak ? .7 : 1), phase === 2 ? FURY[key] : glow[1], .42 * (weak ? .7 : 1) * (calm ? 1 : (weak || phase === 3) && tick % 13 < 3 ? .25 : 1 + Math.sin(tick / (phase === 2 ? 2 : 5)) * .25), .9);  // pulsa devagar e, ferido, falha
    if (calm) return;
    if (ARC[key] && cv.pose !== TIRED) {  // cansado, o raio dele apaga
      const [a, b, inks, every = 0] = ARC[key], A = pick(a, 0), B = pick(b, tick >> 4), pace = phase === 2 ? 12 : every;
      if (A && B && (cv.pose === READY || pace && tick % pace < 3)) spark(c, x + A[0], y + A[1], x + B[0], y + B[1], tick, inks);
    }
    (SHED[key] || []).forEach(([what, from, every, since = 1], n) => {
      if (phase < since) return;
      const pace = phase === 2 ? Math.max(6, Math.round(every * .55)) : every, t = tick + n * 7, k = t % pace / Math.min(pace, 12), i = Math.floor(t / pace), p = k < 1 && pick(from, i);
      if (!p) return;
      BITS[what](c, x + p[0] + (petH2(i, n) - .5) * 6, y + p[1], k, dir < 0 ? -1 : 1, phase === 3 ? '#d8a03a' : undefined);
      c.globalAlpha = alpha;
    });
  }
  function shine(c, cv, x, y, phase, tick, calm) {  // a roda da Rainha: a joia do filho da fase fica acesa, e o brilho corre pelas outras
    const lit = cv.gems[cv.front], beat = calm ? 0 : Math.sin(tick / (phase === 2 ? 2 : 5)), white = ['#ffffff', '#ffffff', '#ffffff', '#ffffff'];
    for (const [lx, ly] of cv.all('lanterna')) petHalo(c, x + lx, y + ly, 15, '#ffc45a', .42 * (1 + beat * .25), .9);  // a lanterna do Devorador continua acesa na cabeça dela
    if (lit) {
      petHalo(c, x + lit[0], y + lit[1], 11 + Math.round(beat), rainha.trono.cores[cv.front], .8, .95);
      petStar4(c, x + lit[0] - 1, y + lit[1] - 1, calm || tick % 12 > 5 ? 1 : 2, white, tick);
    }
    const seen = Object.values(cv.gems);
    if (calm || tick % 9 > 3 || !seen.length) return;
    const [gx, gy] = seen[Math.floor(petH2(Math.floor(tick / 9), 5) * seen.length)];
    petStar4(c, x + gx, y + gy, 1 + tick % 9 % 3, white, tick);
  }
  function shadow(c, key, x, y, k = 1) {  // a sombra no chão, em degraus: larga em quem pisa, menor e mais clara em quem voa. O pé fica na beira de baixo dela; quem traz a própria poça não faz sombra
    const b = bichos[key] || rainha || bichos.reigosma, air = b.anda === 'voa', r = b.base * k * (air ? .8 : 1), h = Math.max(3, Math.round(r * .15)), Y = Math.round(y) - (air ? 0 : h >> 1);
    if (!b.base) return;
    c.save(); c.fillStyle = `rgba(20,14,40,${air ? .24 : .34})`;
    for (let j = -h * 2; j <= h * 2; j++) { const half = Math.round(r * Math.sqrt(1 - (j / (h * 2 + 1)) ** 2) * 2) / 2; c.fillRect(Math.round(x) - half, Y + j / 2, half * 2, .5); }
    c.restore();
  }

  // -- a queda, igual em tempo para todos (u de 0 a 1): o clarão, ele cede do jeito dele e fica a relíquia no que sobrou
  const ENDS = {  // como o corpo vai embora e as cores do que voa em volta
    reigosma: ['cede', ['#8474d0', '#aea6ec', '#fff0f6']], avetrovao: ['desfaz', ['#1d3f8f', '#5b9be8', '#ffe27a']], dragao: ['desfaz', ['#4a4250', '#8d8390', '#ffb347']],
    kraken: ['afunda', ['#1a0e2a', '#3a2060', '#8a6ad8']], ent: ['cede', ['#4d7a33', '#8abf52', '#a87848']], mamute: ['cede', ['#bfe4f8', '#ffffff', '#7ab8e0']],
    escorpiao: ['afunda', ['#a87840', '#e0b870', '#f6dc9c']], grifo: ['desfaz', ['#e8dcc0', '#7a86d8', '#ffffff']], devoradorrei: ['afunda', ['#10182c', '#2a4060', '#ffc45a']],
    saporei: ['afunda', ['#3a2616', '#6a4a28', '#7cc66e']], sombra: ['desfaz', ['#1a0e36', '#4a2a86', '#d8b8ff']], golem: ['cede', ['#59606c', '#a4a89c', '#5ae2d2']],
    rainha: ['afunda', ['#260c18', '#5e2638', '#ff9a88']],
  };
  function burst(c, x, y, r, h, p, inks, seed) {  // o que voa em volta: sobe da beira do corpo e cai com o peso
    for (let i = 0; i < 26; i++) {
      const from = petH2(seed, i) * .5, k = (p - from) / .5;
      if (k <= 0 || k >= 1) continue;
      const a = Math.PI * (1.08 + .84 * petH2(i, seed + 3)), v = 12 + petH2(i, 9) * 22, sz = 2 + (i % 3) + (k < .4 ? 1 : 0);
      c.globalAlpha = 1 - k * k; dot(c, inks[i % 3], x + (petH2(i, 5) - .5) * r * 1.4 + Math.cos(a) * v * k, y - petH2(i, 7) * h * .6 + Math.sin(a) * v * k + 34 * k * k, sz);
    }
    c.globalAlpha = 1;
  }
  function sink(c, cv, x, y, p, { tick = 0, inks = ENDS[cv.key]?.[1] || ENDS.rainha[1] } = {}) {  // desce para dentro do chão (p de 0 a 1), com o pé em (x, y): a cova se abre, os lados se recolhem, e a beira da frente passa por cima do corte
    const { width: W, height: H } = cv, b = petCvBox(cv), open = Math.min(1, p / .14, (1 - p) / .12), half = Math.min(54, (b.r - b.l) * .36 + 8) * petOut(Math.max(0, open)), low = half * .24;
    const d = Math.round(petSeg(p, .06, .94) ** 1.6 * (H - 2) * 2) / 2, w = Math.round(W * (1 - .42 * petSeg(p, .2, .85)) / 2) * 2, X = Math.round(x) - w / 2, foot = Math.round(y), cut = H - 2 - d, n = Math.round(half * .9);
    const rim = way => {  // a terra revirada na beira: os torrões de tamanhos diferentes, um por cima do outro, com o contorno de todos por baixo
      const lumps = Array.from({ length: n }, (_, i) => { const k = petH2(i + way * 50, 3), a = Math.PI * (i + .15 + petH2(i, way + 7) * .7) / n * way, r = .7 + k * k * 2.8, off = 1 + petH2(i, way + 11) * 2; return [x + Math.cos(a) * (half + off), foot + Math.sin(a) * (low + off * .6) - r * .35 - (k > .5 ? petH2(i, tick >> 1) : 0), r, k]; }).sort((p1, p2) => p1[1] - p2[1]);
      for (const [cx, cy, r] of lumps) ball(c, inks[0], cx, cy + .5, r + .5);
      for (const [cx, cy, r, k] of lumps) { c.globalAlpha = .55 + .45 * k; ball(c, inks[1], cx - .25, cy - .25, Math.max(.5, r - .5)); c.globalAlpha = 1; if (k > .72) dot(c, inks[2], cx - r * .4, cy - r * .6, 2, 1); }
    };
    if (half < 1) { if (p < .5) petCvDraw(c, cv, Math.round(x - W / 2), foot - H + 2); return; }
    petDisc(c, '#0a0610', x - .5, foot - .5, half, low);
    rim(-1);
    if (cut > 0) petCvDraw(c, cv, 0, 0, W, cut, X, foot - cut, w, cut);
    for (let j = 0; j < low && cut + j < H; j += .5) {  // abaixo do pé, só o que cabe na boca da cova
      const m = Math.min(w / 2, Math.round(half * Math.sqrt(1 - (j / low) ** 2) * 2) / 2);
      if (cut + j >= 0) petCvDraw(c, cv, W / 2 - m * W / w, cut + j, m * 2 * W / w, .5, Math.round(x) - m, foot + j, m * 2, .5);
    }
    rim(1);
  }
  function vanish(c, cv, x, y, how, p, tick = 0) {  // o corpo indo embora (p de 0 a 1), com o pé em (x, y)
    const { width: W, height: H } = cv, X = Math.round(x - W / 2), Y = Math.round(y) - H + 2;
    if (p >= 1) return;
    if (how === 'afunda') { sink(c, cv, x, y, p, { tick }); return; }
    if (how === 'cede') {  // desaba no lugar: as linhas somem por igual e o corpo se espalha um pouco
      const h = Math.max(2, Math.round((H - 2) * (1 - p * p * .86))), w = Math.round(W * (1 + p * p * .16));
      c.globalAlpha = p > .75 ? (1 - p) / .25 : 1; petCvDraw(c, cv, 0, 0, W, H - 2, Math.round(x - w / 2), Y + H - 2 - h, w, h); c.globalAlpha = 1;
      return;
    }
    petVeil(c, .96, g => {  // desfaz: some aos pedaços, de cima para baixo
      petCvDraw(g, cv, X, Y);
      for (let j = 0; j < H; j += 2) for (let i = 0; i < W; i += 2) if (petH2(i + 7, j + 3) * .55 + j / H * .55 < p * 1.12) g.clearRect(X + i, Y + j, 2, 2);
    });
  }
  function fall(c, key, x, y, u, { dir = 1, tick = 0, seed = 0, el = null, cv = null, rest = null } = {}) {  // `cv` e `rest`: o corpo e o que sobra da Rainha
    const name = cv ? 'rainha' : keyOf(key), [how, inks] = ENDS[name], calm = calmMotion(), from = cv || body(name, { phase: 3, atk: 5, dir, el, rest: true });
    if (!calm && u < .6) {
      const p = petSeg(u, .12, .58);
      shadow(c, name, x, y, 1 - p * .5);
      if (u < .12) petCvDraw(c, petCvTint(from, '#ffffff'), Math.round(x - from.width / 2), Math.round(y) - from.height + 2);
      else vanish(c, from, x, y, how, p, tick);
      if (name === 'kraken') { const k = petSeg(u, .46, .6); c.globalAlpha = 1 - k; put(c, piece('tinta', 1, dir), x, y + 2, petOut(petSeg(u, .08, .26)) * (1 + k * .15)); c.globalAlpha = 1; }  // ele solta a nuvem de tinta e foge dentro dela
      burst(c, x, y, from.width * .4, from.height * .7, petSeg(u, .06, .75), inks, seed);
    }
    const late = how === 'afunda' ? .56 : .46;  // quem desce pelo chão deixa a cova fechar antes
    if (u >= late || calm) {  // o que sobrou, com a relíquia que brilha
      const a = calm ? 1 : petSeg(u, late, late + .14), left = cv ? rest : body(name, { relic: true, dir }), hop = Math.round((1 - petOut(a)) * -4);
      if (!left) return;
      c.globalAlpha = a; petCvDraw(c, left, Math.round(x - left.width / 2), Math.round(y) - left.height + 2 + hop); c.globalAlpha = 1;
      const p = left.at('reliquia'), k = (tick + seed) % 14;
      if (a >= 1 && (calm || k < 5)) petStar4(c, Math.round(x + p[0]), Math.round(y + p[1]), calm ? 3 : [2, 4, 5, 4, 2][k], ['#7a4a10', '#d8952a', '#ffe27a', '#fffbe0'], k);
    }
  }

  // -- o baú de cada chefão: fechado, abrindo e aberto. O do evento leva o selo de cera, e o do covil, a medalha de ouro
  const SEALS = { cera: ['#3a0f18', '#7a1a26', '#b8323a', '#ee8272'], ouro: ['#4a2a0a', '#a8701a', '#e8b63c', '#fff0a4'] };
  const SEAL = ['..ooooo..', '.olllmmo.', 'ollmmmmmo', 'olmmdmmmo', 'olmdddmdo', 'ommmdmmdo', 'ommmmmddo', '.ommdddo.', '..ooooo..'];
  const chests = shelf(60), owner = key => baus[key] ? key : 'reigosma';
  function chest(key, open = 0, seal = null) {
    const im = baus && sheet('baus');
    if (!im) return null;
    const b = baus[owner(key)], n = open === true ? 2 : +open || 0;
    return chests(`${key}:${n}:${seal}`, () => {
      const cv = stand([[im, ...b.q[n]]], { key, seam: b.fresta.map(v => v / DEN) });
      if (seal) {
        const g = cv.src.getContext('2d'), [o, d, m, l] = SEALS[seal], ink = { o, d, m, l }, x0 = cv.src.width / 2 + b.selo[0] - 4, y0 = (cv.height - 2) * DEN + b.selo[1] - 4;
        SEAL.forEach((row, y) => [...row].forEach((ch, x) => { if (ink[ch]) petPx(g, ink[ch], x0 + x, y0 + y); }));
      }
      return cv;
    });
  }
  function gold(kind, flip = false) {  // o tesouro em volta dos baús: o `monte`, atrás, e o `ouro` que transborda na frente
    const im = baus && sheet('baus'), q = tesouro?.[kind];
    return im && q ? chests(`${kind}:${flip}`, () => stand([[im, ...q, flip ? -1 : 1]], {})) : null;
  }
  const pieces = shelf(60);
  function piece(name, i = 0, dir = 1) {  // as peças pintadas dos momentos (a casca, a tinta, a areia, a poça, as raízes, as presas): o pé, ou o meio do que fica no chão, em (px, py)
    const im = pecas?.[name] && sheet('pecas'), n = im ? i % pecas[name].q.length : 0, d = dir < 0 ? -1 : 1;
    return im ? pieces(`${name}:${n}:${d}`, () => {
      const [sx, sy, w, h, dx, dy] = pecas[name].q[n], px = Math.ceil(Math.max(-dx, dx + w) / DEN) + 1, py = Math.ceil(-dy / DEN) + 1, height = py + Math.max(2, Math.ceil((dy + h) / DEN) + 1), src = canvas(px * 2 * DEN, height * DEN), g = src.getContext('2d');
      g.translate(px * DEN, py * DEN); g.scale(d, 1); g.drawImage(im, sx, sy, w, h, dx, dy, w, h);
      return { src, width: px * 2, height, k: DEN, key: name, px, py };
    }) : null;
  }
  function put(c, cv, x, y, k = 1, kh = k) {  // a peça com o pé em (x, y), inteira ou encolhida (ela abre e fecha no lugar)
    if (cv && k > .02 && kh > .02) petCvDraw(c, cv, 0, 0, cv.width, cv.height, Math.round((x - cv.px * k) * 2) / 2, Math.round((y - cv.py * kh) * 2) / 2, Math.round(cv.width * k * 2) / 2, Math.round(cv.height * kh * 2) / 2);
  }
  const box = key => caixas[owner(key)];  // o baú fechado sozinho, para o pino e a ficha: [endereço, largura, altura], em unidades
  function img(key, cls = 'petmini', size = 48, style = '', alt = '') {  // o retrato, para as listas e os pinos: `size` é o lado, ou [largura, altura]
    const [w, h] = [size].flat().length > 1 ? size : [size, size];
    return `<img class="${cls} petbossface"${style && ` style="${style}"`} src="${retratos[key] || retratos.reigosma}" alt="${alt}" width="${w}" height="${h}">`;
  }

  return { all, at, ball, bichos, body, box, chest, dot, fall, gold, img, keyOf, live, muzzle, nest, piece, put, queen, shadow, sink, size: key => [bichos[keyOf(key)].largo, bichos[keyOf(key)].alto], sway, waist };
})();
