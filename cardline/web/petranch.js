// As coisas do rancho na grade da pintura: o que a máquina de cápsulas dá, a própria máquina, os ovos e a chocadeira. A pintura
// de cada uma mora em docs/cenas/itens e chega por petitems.js. Aqui fica o que nelas se mexe (o fogo, a água, as folhas, o
// balanço) e as duas aberturas, a da cápsula e a do ovo. Tudo se mede em unidades da cena, com dois pixels da pintura em cada
// uma, e o (x, y) é o pé. Sem `t`, a coisa está parada: é assim com "reduzir movimento", na máscara e no painel.
const petRanch = (() => {
  const canvas = (w, h = w) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };
  const pen = cv => cv.getContext('2d', { willReadFrequently: true });
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k));
  const light = (r, g, b) => .3 * r + .59 * g + .11 * b, snap = v => Math.round(v * 2) / 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const dot = (c, ink, x, y, w = 1, h = w) => { c.fillStyle = ink; c.fillRect(snap(x), snap(y), w / 2, h / 2); };  // no pixel da pintura
  const piece = name => petItems.piece(name);

  // -- o que se mexe dentro da pintura: cada laço é uma volta de quadros feitos dela mesma, pintados uma vez. Os lugares (a boca do
  //    forno, a corda do balanço) vêm da receita, em pixels da pintura
  const loops = new Map();
  function loop(key, n, i, make) {
    const src = petItems.paint(`rancho-${key}`);
    if (!src) return null;
    if (!loops.has(key)) loops.set(key, []);
    const L = loops.get(key);
    i = ((Math.floor(i) % n) + n) % n;
    if (!L[i]) { const cv = canvas(src.width, src.height), c = pen(cv); c.drawImage(src, 0, 0); make(c, src, i / n * Math.PI * 2, i); L[i] = cv; }
    return L[i];
  }
  function sway(c, src, [x0, y0, x1, y1], by) {  // cada fileira da caixa anda `by(y)` pixels para o lado: a folha no vento, a corda do balanço
    for (let y = y0; y < y1; y++) {
      const dx = Math.round(by(y));
      if (!dx) continue;
      c.clearRect(x0, y, x1 - x0, 1);
      c.drawImage(src, x0, y, x1 - x0, 1, x0 + dx, y, x1 - x0, 1);
    }
  }
  function sag(c, src, [x0, y0, x1, y1], by) {  // o mesmo por coluna, para cima e para baixo: a lona da rede, a nuvem
    for (let x = x0; x < x1; x++) {
      const dy = Math.round(by((x - x0) / (x1 - x0)));
      if (!dy) continue;
      c.clearRect(x, y0, 1, y1 - y0);
      c.drawImage(src, x, y0, 1, y1 - y0, x, y0 + dy, 1, y1 - y0);
    }
  }
  function retouch(c, [x0, y0, x1, y1], fn) {  // cada pixel pintado da caixa passa por `fn(r, g, b, x, y)`, que devolve a cor nova ou nada
    const img = c.getImageData(x0, y0, x1 - x0, y1 - y0), d = img.data, w = x1 - x0;
    for (let i = 0; i < d.length; i += 4) {
      const ink = d[i + 3] && fn(d[i], d[i + 1], d[i + 2], i / 4 % w, i / 4 / w | 0);
      if (ink) d.set(ink, i);
    }
    c.putImageData(img, x0, y0);
  }
  const WHITE = [255, 255, 255];
  const flow = (c, box, i, { step = 8, thick = 3, slope = 0, lift = .45 } = {}) => retouch(c, box, (r, g, b, x, y) => {  // a água corre: faixas claras descem pelo que é azul na caixa
    if (b < r + 18 || light(r, g, b) < 70) return null;
    return (((y + x * slope - i) % step) + step) % step < thick ? mix([r, g, b], WHITE, lift) : null;
  });
  const FIRE = ['#8a2416', '#c8401a', '#f0762a', '#fbb040', '#ffe07a', '#fff8d0'].map(rgb), noise = (x, y, k) => petRcHash(x, y, k);
  const burn = (c, box, i, n) => retouch(c, box, (r, g, b, x, y) => {  // o fogo respira: manchas de calor sobem por dentro do que é laranja
    if (r < 150 || r - b < 70) return null;
    const row = (y + i * 3) % (n * 3), heat = noise(x >> 1, row >> 1, 5) * .6 + noise(x >> 2, row >> 2, 9) * .4, base = (light(r, g, b) - 70) / 32;
    return FIRE[clamp(Math.round(base + (heat - .5) * 2.6), 0, 5)];
  });

  // -- as miudezas, no pixel da pintura
  function stamp(c, rows, inks, x, y, flip = false) {  // um desenho miúdo: cada letra é uma tinta, e o ponto é o vazio. (x, y) é o alto à esquerda
    rows.forEach((row, j) => { for (let i = 0; i < row.length; i++) if (row[i] !== '.') dot(c, inks[row[i]], x + (flip ? row.length - 1 - i : i) / 2, y + j / 2); });
  }
  const NOTE = ['..##.', '..#.#', '..#..', '###..', '###..'], FISH = [['..oo....', 'wooooo.t', 'keooootT', '.wwoo..t'], ['..oo....', 'wooooot.', 'keoooTT.', '.wwoot..']];
  const FISH_INK = { o: '#f07a24', w: '#ffe2b0', e: '#ffb05a', k: '#1a0e10', t: '#f49a3c', T: '#c8561c' };
  function twinkle(c, x, y, k, ink = '#fff6c0') {  // a estrelinha que acende e apaga: `k` de 0 a 1
    const r = Math.round(3 * Math.sin(clamp(k, 0, 1) * Math.PI));
    if (r <= 0) return;
    dot(c, '#ffffff', x, y);
    for (let i = 1; i <= r; i++) for (const [dx, dy] of [[i, 0], [-i, 0], [0, i], [0, -i]]) dot(c, i === r ? ink : '#ffffff', x + dx / 2, y + dy / 2);
  }
  function motes(c, t, n, life, at) {  // o que sobe e some: `at(i, k)` diz onde está o i-ésimo aos k da vida e de que cor
    for (let i = 0; i < n; i++) { const age = t + i * life / n, k = age % life / life, m = at(i, k, Math.floor(age / life)); if (m) { c.globalAlpha = m[3] ?? 1; dot(c, m[2], m[0], m[1], m[4] || 1); } }
    c.globalAlpha = 1;
  }
  function smoke(c, x, y, t) {  // a fumaça da chaminé, em bolas miúdas
    motes(c, t, 7, 36, (i, k) => [x + 4 * k * k + 1.2 * Math.sin(t / 7 + i), y - 13 * k, '#e9e6f4', .5 * (1 - k), k < .25 ? 2 : k < .6 ? 4 : 5]);
  }

  // -- cada coisa que se mexe. `u` leva um ponto da pintura para a cena; P são os lugares dela na receita; `t` são os quadros (8 por
  //    segundo). Quem não está aqui é só a pintura, como a cama, o cocho e a caixa de brinquedos
  const LIVE = {
    bola(c, put, u, P, t, x, y) {  // quica três vezes, cada uma mais baixa, e descansa
      const k = t % 36, [top, at, len] = [[7, 0, 8], [4, 8, 6], [1.5, 14, 4]].find(([, a, n]) => k >= a && k < a + n) || [0, 0, 1], h = top * Math.sin((k - at) / len * Math.PI);
      petMobs.shadow(c, x, y - 1, 7 - h * .4); put(petItems.paint('rancho-bola'), 0, -snap(h));
    },
    forno(c, put, u, P, t) {
      put(loop('forno', 12, t, (k, src, a, i) => burn(k, P.fogo, i, 12)));
      const [x, y] = u(P.luz); petHalo(c, x, y, 9, '#ff9a3a', .3 + .07 * Math.sin(t / 2) + .05 * Math.sin(t / 1.3), .8);
      smoke(c, ...u(P.chamine), t);
    },
    rede(c, put, u, P, t) { put(loop('rede', 32, t / 2, (k, src, a) => sag(k, src, P.lona, v => 1.6 * Math.sin(a) * Math.sin(v * Math.PI)))); },
    ervas(c, put, u, P, t) { put(loop('ervas', 24, t / 2, (k, src, a) => sway(k, src, P.folhas, y => 1.5 * Math.sin(a + y / 9) * (P.folhas[3] - y) / (P.folhas[3] - P.folhas[1])))); },
    braseiro(c, put, u, P, t, x, y) {
      petHalo(c, x, y - 1, 13, '#ff8a24', .2 + .04 * Math.sin(t / 1.7), .35);
      put(loop('braseiro', 12, t, (k, src, a, i) => {
        const [x0, y0, x1, y1] = P.fogo, up = [0, 1, 2, 1, 0, -1, 1, 3, 1, 0, -1, 0][i];  // as línguas crescem e baixam, e se torcem mais no alto
        k.clearRect(x0, y0 - 4, x1 - x0, y1 - y0 + 4);
        for (let r = y0 - up; r < y1; r++) { const v = (r - y0 + up) / (y1 - y0 + up), dx = Math.round(1.8 * Math.sin(a * 2 + r / 3) * (1 - v)); k.drawImage(src, x0, y0 + Math.floor(v * (y1 - y0)), x1 - x0, 1, x0 + dx, r, x1 - x0, 1); }
        burn(k, [x0, Math.max(0, y0 - 4), x1, y1 + 5], i, 12);
      }));
      const [fx, fy] = u([(P.fogo[0] + P.fogo[2]) / 2, P.fogo[1] + 6]); petHalo(c, fx, fy + 3, 11, '#ff7a1a', .17 + .05 * Math.sin(t / 1.3), .9);
      motes(c, t, 5, 20, (i, k, n) => [fx + (noise(i, n, 3) - .5) * 9 + 1.5 * Math.sin(k * 6 + i), fy + 2 - 13 * k, k < .4 ? '#ffe07a' : k < .75 ? '#fb9a3c' : '#c8401a', 1 - k * .6]);
    },
    aquario(c, put, u, P, t) {  // o peixe vai e vem, dando a volta no vidro, e solta bolhas
      put(petItems.paint('rancho-aquario'));
      const [x0, y0, x1, y1] = P.agua, a = t / 11, [x, y] = u([(x0 + x1) / 2 + Math.cos(a) * (x1 - x0) * .3, (y0 + y1) / 2 + Math.sin(a * 1.7) * (y1 - y0) * .16]), right = Math.sin(a) < 0;
      motes(c, t, 3, 26, (i, k, n) => k > .8 ? null : [x + (right ? 2 : -2) + Math.sin(k * 9 + i) * .7, y - k * (y - y0 / 2 - u([0, 0])[1]), '#e8fbff', .9]);
      stamp(c, FISH[t >> 1 & 1], FISH_INK, snap(x) - 2, snap(y) - 1, right);
      put(petItems.paint('rancho-aquario'), 0, 0, P.brilho);
    },
    bonsai(c, put, u, P, t) {  // uma pétala cai de vez em quando
      put(petItems.paint('rancho-bonsai'));
      motes(c, t, 2, 56, (i, k, n) => k > .6 ? null : [u(P.copa)[0] + (noise(i, n, 2) - .5) * 16 + 2 * Math.sin(k * 12), u(P.copa)[1] + 20 * k, i ? '#f8b8cc' : '#ffd8e2', 1 - k, 2]);
    },
    pararaios(c, put, u, P, t) {  // a faísca salta das pontas e desce pelo fio
      put(petItems.paint('rancho-pararaios'));
      const k = t % 28, [x, y] = u(P.ponta), [ox, oy] = u(P.vidro);
      if (k < 4) {
        petHalo(c, x, y, 10, '#8adcff', .5 - k * .1, .9);
        for (const s of [-1, 1]) { let [px, py] = [x, y]; for (let i = 0; i < 7; i++) { dot(c, i % 2 ? '#ffffff' : '#bfeaff', px, py); px += s * (.5 + noise(i, k, s + 4) * .5); py += (noise(i, k, s + 8) - .6) * 1.6; } }
      }
      if (k >= 3 && k < 11) { petHalo(c, ox, oy, 6, '#5ae2d2', .5 * (1 - (k - 3) / 8), .9); dot(c, '#fff6c0', ox + Math.sin(k * 2) * 1.5, y + (k - 3) * 3, 1, 2); }
    },
    lanterna(c, put, u, P, t) {  // o vidro respira, a lanterna pende no gancho, e dois vaga-lumes dão voltas nela
      put(loop('lanterna', 32, t / 2, (k, src, a) => { const [, y0, , y1] = P.vidro; sway(k, src, P.vidro, y => 1.4 * Math.sin(a) * (y - y0) / (y1 - y0)); }));
      const [x, y] = u(P.luz); petHalo(c, x, y, 11, '#9a4af0', .2 + .06 * Math.sin(t / 6), .95);
      for (let i = 0; i < 3; i++) { const a = t / (9 + i * 3) + i * 2.1, on = Math.sin(t / 5 + i * 2) > -.3; if (on) { const px = x + Math.cos(a) * (7 + i), py = y + 1 + Math.sin(a * 1.4) * 4; dot(c, '#c88aff', px, py, 3); dot(c, '#fff0ff', px + .5, py + .5); } }
    },
    fonte(c, put, u, P, t) { put(loop('fonte', 8, t, (k, src, a, i) => { flow(k, P.jato, i); flow(k, P.agua, i / 2, { step: 4, thick: 1, slope: .34, lift: .4 }); })); splash(c, u, P, t, '#e6f8ff'); },
    horta(c, put, u, P, t) { put(loop('horta', 24, t / 2, (k, src, a) => sway(k, src, P.folhas, y => 1.4 * Math.sin(a + y / 11) * (P.folhas[3] - y) / (P.folhas[3] - P.folhas[1])))); },
    balanco(c, put, u, P, t) {  // o assento vai para o fundo e volta para a frente, preso nas cordas, e a armação fica
      const frame = piece('balanco-armacao'), seat = piece('balanco-assento');
      if (!frame || !seat) { put(petItems.paint('rancho-balanco')); return; }
      put(loop('balanco', 40, t, (k, src, a) => {
        const [, y0, , y1] = P.assento, dy = Math.round(-1.2 * Math.sin(a));
        k.clearRect(0, 0, 64, 64); k.drawImage(frame.src, 0, 0);
        for (let y = y0; y < y1; y++) k.drawImage(seat.src, 0, y, 64, 1, Math.round(4 * Math.sin(a) * (y - y0) / (y1 - y0)), y + dy, 64, 1);
      }));
    },
    boneco(c, put, u, P, t) {  // leva um golpe a cada três segundos e volta para o prumo
      const k = t % 26, push = [3, -2, 2, -1, 1, 0][k] || 0;
      put(push ? loop('boneco', 6, k, (q, src) => sway(q, src, [0, 0, 64, P.pe], y => push * 1.2 * (P.pe - y) / P.pe)) : petItems.paint('rancho-boneco'));
      if (k < 7) motes(c, k, 5, 7, (i, v) => [u(P.alvo)[0] + (i - 2) * (1 + v * 5), u(P.alvo)[1] - 2 + v * v * 12 - v * 5, '#ecc862', 1 - v, 2]);
    },
    nuvem(c, put, u, P, t, x, y) {  // flutua, com a sombra no chão
      const h = 3 + Math.sin(t / 8);
      petMobs.shadow(c, x, y, 13 - h); put(petItems.paint('rancho-nuvem'), 0, -snap(h));
      P.estrelas.forEach((at, i) => { const [sx, sy] = u(at); twinkle(c, sx, sy - snap(h), ((t + i * 11) % 32) / 14, i % 2 ? '#f8c8d8' : '#fff0a0'); });
    },
    musica(c, put, u, P, t) {  // a bailarina gira no espelho, e as notas sobem
      put(loop('musica', 4, t / 3, (k, src, a, i) => {
        const [x0, y0, x1, y1] = P.bailarina, w = x1 - x0, h = y1 - y0, img = k.getImageData(x0, y0, w, h), d = img.data, was = d.slice(), pink = i => was[i] > 150 && was[i] > was[i + 1] + 24;
        if (!i) return;
        const thin = i % 2, dx = i === 3 ? 1 : 0;  // de frente, de lado, de costas, de lado: a saia estreita no meio da volta
        for (let y = 0; y < h; y++) {
          for (let x = 0; x < w; x++) { const p = (y * w + x) * 4; if (pink(p)) { let q = x; while (q > 0 && pink((y * w + q) * 4)) q--; d.set(was.subarray((y * w + q) * 4, (y * w + q) * 4 + 4), p); } }  // o forro do fundo, no lugar dela
          for (let x = 0; x < w; x++) { const from = (y * w + (w - 1 - x)) * 4; if (!pink(from)) continue; const to = thin ? Math.round((x - w / 2) * .6 + w / 2) + dx : x; if (to >= 0 && to < w) d.set(was.subarray(from, from + 4), (y * w + to) * 4); }
        }
        k.putImageData(img, x0, y0);
      }));
      for (let i = 0; i < 2; i++) { const v = (t + i * 20) % 40 / 40, [nx, ny] = u(P.notas); c.globalAlpha = v < .8 ? 1 : (1 - v) * 5; stamp(c, NOTE, { '#': i ? '#ffd86a' : '#dcb8ff' }, snap(nx + (i ? 5 : -5) * v + 1.5 * Math.sin(v * 9)), snap(ny - 11 * v)); c.globalAlpha = 1; }
    },
    pomar(c, put, u, P, t) {  // a copa respira no vento, os frutos acendem um de cada vez, e o pó de ouro cai
      put(loop('pomar', 32, t / 2, (k, src, a) => sway(k, src, P.copa, y => 1.3 * Math.sin(a + y / 8) * (P.copa[3] - y) / (P.copa[3] - P.copa[1]))));
      P.frutos.forEach((at, i) => { const [x, y] = u(at), k = ((t + i * 13) % (P.frutos.length * 13)) / 20; if (k < 1) { petHalo(c, x, y, 7, '#ffd84a', .55 * Math.sin(k * Math.PI), 1); twinkle(c, x + 1, y - 1, k); } });
      const [x, y] = u([(P.copa[0] + P.copa[2]) / 2, P.copa[3] - 8]); motes(c, t, 5, 40, (i, k, n) => [x + (noise(i, n, 6) - .5) * 24 + Math.sin(k * 8 + i), y + 13 * k, k < .5 ? '#fff0a4' : '#ecca58', 1 - k]);
    },
    juventude(c, put, u, P, t) {  // a água acesa corre, e a gota de luz sobe e desce em cima da taça
      const [gx, gy] = u([(P.gota[0] + P.gota[2]) / 2, (P.gota[1] + P.gota[3]) / 2]), dy = Math.round(1.6 * Math.sin(t / 7));
      put(loop('juventude', 8, t, (k, src, a, i) => { k.clearRect(P.gota[0], P.gota[1], P.gota[2] - P.gota[0], P.gota[3] - P.gota[1]); flow(k, P.jato, i, { lift: .6 }); flow(k, P.agua, i / 2, { step: 4, thick: 1, slope: .3, lift: .5 }); }));
      petHalo(c, ...u(P.luz), 15, '#4ae8da', .26 + .06 * Math.sin(t / 5), .6); petHalo(c, gx, gy + dy / 2, 8, '#ffc83a', .34 + .08 * Math.sin(t / 4), 1);
      put(petItems.paint('rancho-juventude'), 0, dy / 2, P.gota);
      splash(c, u, P, t, '#d8fffa'); motes(c, t, 5, 34, (i, k, n) => [u(P.luz)[0] + (noise(i, n, 8) - .5) * 22, u(P.luz)[1] - 14 * k, i % 2 ? '#fff0a4' : '#b8fff4', 1 - k]);
    },
    casinha(c, put, u, P, t, x, y) {  // a luz da porta respira, o ouro da cumeeira e da pata cintila, e o cachorrinho das compras descansa na frente
      put(petItems.paint('rancho-casinha'));
      petHalo(c, ...u(P.luz), 7, '#ffb04a', .3 + .07 * Math.sin(t / 6), .8);
      P.ouro.forEach((at, i) => twinkle(c, ...u(at), ((t + i * 17) % 68) / 12, '#ffe9a0'));
      petCourier.rest(c, x, y, t);
    },
    observatorio(c, put, u, P, t) {  // a janela acesa, a lente que brilha e as estrelas que ele acha
      put(petItems.paint('rancho-observatorio'));
      petHalo(c, ...u(P.janela), 6, '#ffd86a', .32 + .05 * Math.sin(t / 9), 1);
      const [x, y] = u(P.lente); twinkle(c, x, y, (t % 30) / 10, '#ffe9a0');
      [[4, -4], [-12, -4], [-23, 1], [3, 7]].forEach(([dx, dy], i) => twinkle(c, x + dx, y + dy, ((t + i * 9) % 40) / 18, i % 2 ? '#bfe0ff' : '#fff6c0'));
    },
  };
  function splash(c, u, P, t, ink) {  // onde o jato cai: os respingos e os anéis na água
    P.queda.forEach((at, i) => {
      const [x, y] = u(at);
      motes(c, t + i * 5, 3, 9, (j, k) => [x + (j - 1) * 3 * k, y - 5 * k * (1.2 - k) * 2, ink, 1 - k * .7]);
      const r = (t + i * 6) % 12 / 12; c.globalAlpha = .7 * (1 - r); for (const s of [-1, 1]) dot(c, ink, x + s * (1 + r * 3), y + .5, 2, 1); c.globalAlpha = 1;
    });
  }
  const feet = new Map();
  function shade(c, id, cv, x, y) {  // a sombra de contato: do tamanho do pé da pintura, um pouco para a direita, como a das coisas do lugar
    if (!feet.has(id)) {
      const w = cv.width, band = 12, d = pen(cv).getImageData(0, cv.height - band - 2, w, band).data, on = Array.from({ length: w }, (_, i) => i).filter(i => { for (let j = 0; j < band; j++) if (d[(j * w + i) * 4 + 3]) return true; return false; });
      feet.set(id, on.length ? [(on[0] + on.at(-1) + 1) / 2 - w / 2 + 2, (on.at(-1) - on[0]) / 2 + 3] : null);
    }
    const foot = feet.get(id);
    if (!foot) return;
    const [dx, r] = foot, h = clamp(Math.round(r * .3), 3, 8);
    c.fillStyle = 'rgba(32,28,92,.3)';
    for (let j = -h; j <= h; j++) { const half = Math.round(r * Math.sqrt(1 - (j / (h + .6)) ** 2)); c.fillRect(x + (dx - half) / 2, y + (j - 2) / 2, half, .5); }
  }
  // Uma coisa do rancho na cena. `list` são os ovos da chocadeira, e `bare` é sem a sombra (a máscara de quem passa atrás)
  function draw(c, key, x, y, t = null, list = [], bare = false) {  // devolve se a pintura já chegou
    if (key === 'chocadeira') return hatchery(c, x, y, t, list, bare);
    const art = petItems.paint(`rancho-${key}`);
    if (!art) return false;
    const put = (cv, dx = 0, dy = 0, box = null) => { if (!cv) return; if (!box) { c.drawImage(cv, x - 16 + dx, y - 31 + dy, 32, 32); return; } const [a, b, e, f] = box; c.drawImage(cv, a, b, e - a, f - b, x - 16 + dx + a / 2, y - 31 + dy + b / 2, (e - a) / 2, (f - b) / 2); };
    if (!bare && (t == null || !HOVERS.has(key))) shade(c, key, art, x, y);
    if (t == null || !LIVE[key]) put(art); else LIVE[key](c, put, ([a, b]) => [x - 16 + a / 2, y - 31 + b / 2], petItems.spots[key] || {}, t, x, y);
    return true;
  }
  const HOVERS = new Set(['bola', 'nuvem']);  // quem sai do chão faz a própria sombra, que encolhe quando ele sobe
  const GLOW = { forno: 'luz', braseiro: 'fogo', lanterna: 'luz', juventude: 'luz', observatorio: 'janela', casinha: 'luz' };  // quem acende o escuro em volta, de noite
  function glow(key, x, y) { const P = GLOW[key] && petItems.spots[key]?.[GLOW[key]]; return P ? [x - 16 + P[0] / 2 + (P.length > 2 ? (P[2] - P[0]) / 4 : 0), y - 31 + P[1] / 2 + 4] : null; }
  const has = key => key === 'chocadeira' || petItems.has(`rancho-${key}`);

  // -- as cores da casca, lidas do ovo que o servidor desenha, e a pintura do ovo vestida com elas
  const PLAIN = { out: '#3a3220', dark: '#d2c49a', mid: '#efe6c8', light: '#ffffff', spot: '#7a6a38' }, tones = new WeakMap();
  const lum = h => light(...rgb(h)), sat = h => { const v = rgb(h); return Math.max(...v) - Math.min(...v); };
  function shell(egg) {  // o contorno, o escuro, o meio, o claro e a pinta
    const frame = egg?.frames?.idle?.[0] || egg?.frames?.[0];
    if (!frame) return PLAIN;  // quem vem sem quadros nasce da casca creme
    if (tones.has(frame)) return tones.get(frame);
    const n = new Map();
    for (const row of frame) for (const ch of row) if (ch !== '.') { const col = egg.palette[PET_IDX[ch]]; if (col) n.set(col, (n.get(col) || 0) + 1); }
    const all = [...n.keys()].sort((a, b) => lum(a) - lum(b)), top = [...n].sort((a, b) => b[1] - a[1]).slice(0, 5).map(x => x[0]);
    const out = all[0], mid = top.find(h => h !== out) || top[0], L = lum(mid), rest = top.filter(h => h !== out && h !== mid);
    const dark = rest.filter(h => lum(h) < L).sort((a, b) => lum(b) - lum(a))[0] || out;  // o tom logo abaixo do meio, não o contorno
    const lit = rest.filter(h => lum(h) > L).sort((a, b) => lum(a) - lum(b))[0] || mid;
    const T = { out, mid, dark, light: lit, spot: rest.filter(h => h !== dark && h !== lit).sort((a, b) => sat(b) - sat(a))[0] || dark };
    tones.set(frame, T);
    return T;
  }
  // O que se sabe do ovo antes de abrir (11/12/2026, o dono: "se o ovo for lendário não tem distinção alguma de um ovo normal"): o de
  // raridade certa e lendária tem a casca de ouro, com a cinta acesa. O de sorteio mostra só o piso, numa cinta fina na cor dele: a
  // surpresa da tabela fica para a abertura
  const GOLD = { out: '#4a2406', ramp: ['#8a4e10', '#b8781e', '#e0a534', '#f6cc58', '#fff2b0'], band: ['#fffbe0', '#fff2b0', '#c0801a', '#6a3a0e'] };
  const FALLBACK = { reuniao: { floor: 'raro' }, rainha: { rarity: 'lendario', floor: 'lendario', legend: 1 }, expedicao: { rarity: 'comum' }, trouxa: { rarity: 'comum' } };
  const known = (e, kind = null) => e?.floor ? { rarity: e.rarity || null, floor: e.floor, best: e.best || e.floor, legend: e.legend || 0 }
    : { rarity: null, floor: 'comum', legend: 0, ...FALLBACK[kind] };  // o baú de antes de 11/12 não diz: sai do tipo dele
  const tier = k => k.rarity || k.floor;

  const eggs = new Map();
  function egg(from, T, k = null) {  // o ovo de uma folha (`ovo`, no ícone) ou de uma peça (`ovo-cena`, `ovinho`) na casca de quem vai nascer
    const src = from === 'ovo' ? petItems.plain('ovo') : piece(from)?.src;
    if (!src) return null;
    const gold = k?.rarity === 'lendario', id = [from, ...Object.values(T), gold ? 'ouro' : k ? tier(k) : ''].join();
    if (eggs.has(id)) return eggs.get(id);
    const w = src.width, h = src.height, cv = canvas(w, h), c = pen(cv);
    c.drawImage(src, 0, 0);
    const img = c.getImageData(0, 0, w, h), d = img.data, out = rgb(gold ? GOLD.out : T.out), spot = rgb(T.spot), white = [255, 255, 255];
    const K = gold ? GOLD.ramp.map(rgb) : [mix(rgb(T.dark), out, .38), rgb(T.dark), rgb(T.mid), rgb(T.light), mix(rgb(T.light), white, .6)];
    const steps = [118, 158, 196, 226], at = (x, y) => (y * w + x) * 4, full = (x, y) => x >= 0 && y >= 0 && x < w && y < h && d[at(x, y) + 3] > 0;
    for (let i = 0; i < d.length; i += 4) {
      if (!d[i + 3]) continue;
      const L = light(d[i], d[i + 1], d[i + 2]);
      if (d[i] === d[i + 2] && d[i + 1] > d[i] + 20) d.set(mix(spot, L < 100 ? out : white, L < 100 ? .35 : L < 160 ? 0 : L < 215 ? .25 : .6), i);  // a pinta, no verde puro da folha
      else if (L < 74) d.set(out, i);
      else { const n = steps.findIndex(s => L < s); d.set(K[n < 0 ? 4 : n], i); }
    }
    const ink = gold ? GOLD.band : k && PET_LOOT_GLOW[tier(k)] ? [PET_LOOT_GLOW[tier(k)][3], PET_LOOT_GLOW[tier(k)][2]] : [];
    if (ink.length) {  // a cinta dá a volta na barriga: desce no meio e some na curva dos lados
      const rows = Array.from({ length: h }, (_, y) => { let a = -1, b = -1; for (let x = 0; x < w; x++) if (full(x, y)) { if (a < 0) a = x; b = x; } return [a, b]; });
      const top = rows.findIndex(r => r[0] >= 0), foot = h - 1 - [...rows].reverse().findIndex(r => r[0] >= 0), y0 = Math.round(top + (foot - top) * .56), [a, b] = rows[y0], cx = (a + b) / 2, half = (b - a) / 2;
      const band = h < 20 ? ink.slice(0, gold ? 2 : 1) : ink;
      for (let x = a + 1; x < b; x++) {
        const u = (x - cx) / half, dip = Math.round((foot - top) * .09 * Math.sqrt(Math.max(0, 1 - u * u)));
        band.forEach((hex, j) => { const y = y0 + dip + j; if (full(x - 1, y) && full(x + 1, y) && full(x, y + 1)) d.set(mix(rgb(hex), out, u > .55 ? .35 : u < -.78 ? .12 : 0), at(x, y)); });
      }
    }
    c.putImageData(img, 0, 0);
    eggs.set(id, cv);
    return cv;
  }
  function lean(c, cv, x, y, dx = 0) {  // o ovo pende: o pé fica, e o alto vai `dx` pixels para o lado
    const { width: w, height: h } = cv, x0 = snap(x - w / 4), y0 = y - h / 2;
    if (!dx) { c.drawImage(cv, x0, y0, w / 2, h / 2); return; }
    for (let r = 0; r < h; r++) c.drawImage(cv, 0, r, w, 1, x0 + Math.round(dx * (1 - r / h) ** 1.3) / 2, y0 + r / 2, w / 2, .5);
  }
  petItems.maker('ovo', (key, how) => egg('ovo', how.shell, how.known));
  const eggImg = (e, k, cls = '') => petItems.img('ovo', { by: 'ovo', cls, size: 48, shell: shell(e), known: k });
  function eggSprite(e, k) {  // o ovo que voa do baú, do tamanho dele
    const src = egg('ovo-cena', shell(e), k) || canvas(24, 40);
    return { src, width: src.width / 2, height: src.height / 2, k: 2 };
  }

  // -- a chocadeira (03/12/2026, o dono: "ter uma chocadeira e usar ela pra abrir, algo parecido mas melhorado do giro de lá"). É a irmã
  //    da máquina de cápsulas: o globo virou a redoma, a base vermelha virou o armário com a lamparina, e o ninho de palha fica entre os
  //    dois. `front` é a beira do ninho, que passa na frente do pé dos ovos
  const front = new Map();
  const TUFT = [0, 1, 0, -1, 1, -2, 0, 1, -1, 0, -2, 1];
  function rim(name, [cx, cy, rx, ry, h]) {  // a frente do ninho: a faixa de palha abaixo da curva da beira, com as pontas desiguais
    if (!front.has(name)) {
      const src = piece(name)?.src;
      if (!src) return null;
      const cv = canvas(src.width, src.height), c = pen(cv);
      for (let x = Math.max(0, cx - rx); x < Math.min(src.width, cx + rx); x++) {
        const y = Math.round(cy + ry * Math.sqrt(Math.max(0, 1 - ((x - cx) / rx) ** 2))) + TUFT[x % TUFT.length];
        c.drawImage(src, x, y, 1, h, x, y, 1, h);
      }
      front.set(name, cv);
    }
    return front.get(name);
  }
  const brief = list => [...list].sort((a, b) => (a.rarity === 'lendario') - (b.rarity === 'lendario')).slice(-3).map(e => ({ shell: shell(e.egg), known: known(e, e.origin) }));  // até três, com o lendário sempre à vista
  const PLACES = [[], [[0, 0]], [[-6, 0], [6, 0]], [[-9, -1], [9, -1], [0, 1]]];  // onde cada ovo pousa no ninho, em pixels da pintura. O último fica na frente
  function dim(c, x, y, r, k = 1) {  // a lamparina apagada: o vidro e a madeira em volta perdem a luz
    const g = c.createRadialGradient(x, y, 0, x, y, r * 2.6);
    for (const [at, a] of [[0, .84], [.38, .78], [.5, .5], [1, 0]]) g.addColorStop(at, `rgba(34,18,40,${a * k})`);
    c.save(); c.globalCompositeOperation = 'source-atop'; c.fillStyle = g; c.fillRect(x - r * 3, y - r * 3, r * 6, r * 6); c.restore();
  }
  function nest(list, wobble = -1) {  // a chocadeira da cena, com os ovos dentro (64 × 64, o pé duas linhas acima da beira)
    const box = piece('armario-p'), dome = piece('redoma-p'), P = box && dome && petItems.spots.chocadeira;
    if (!P) return null;
    const cv = canvas(64), c = pen(cv), x0 = 32 - Math.round(box.src.width / 2), y0 = 62 - box.src.height, [cx, cy] = P.ninho;
    c.drawImage(box.src, x0, y0);
    if (!list.length) dim(c, x0 + P.lampada[0], y0 + P.lampada[1], P.lampada[2]);
    list.forEach((e, i) => {
      const art = egg('ovinho', e.shell, e.known), [dx, dy] = PLACES[list.length][i];
      c.save(); c.scale(2, 2); lean(c, art, (x0 + cx + dx) / 2, (y0 + cy + dy) / 2, i === wobble ? 2 : 0); c.restore();
    });
    c.drawImage(rim('armario-p', P.beira), x0, y0);
    c.drawImage(dome.src, x0 + P.redoma[0], y0 + P.redoma[1]);
    return cv;
  }
  petItems.maker('chocadeira', (key, how) => nest(how.eggs));
  const nestImg = list => petItems.img('chocadeira', { by: 'chocadeira', cls: 'pethatchimg', size: 64, eggs: brief(list) });
  const homes = new Map();
  function hatchery(c, x, y, t, list, bare) {  // na cena: com ovo, a lamparina acende e um deles mexe a cada 5 s
    const eggs = brief(list), n = eggs.length, wobble = t != null && n && t % 40 < 2 ? Math.floor(t / 40) % n : -1, id = JSON.stringify([eggs, wobble]);
    if (!homes.has(id)) { const cv = nest(eggs, wobble); if (!cv) return false; if (homes.size > 24) homes.clear(); homes.set(id, cv); }
    if (!bare) shade(c, 'chocadeira', homes.get(id), x, y);
    c.drawImage(homes.get(id), x - 16, y - 31, 32, 32);
    if (n && t != null) { const P = petItems.spots.chocadeira, box = piece('armario-p').src; petHalo(c, x - box.width / 4 + P.lampada[0] / 2, y + 1 - (box.height - P.lampada[1]) / 2, 8, '#ff9a2a', .2 + .07 * Math.sin(t / 3), .9); }
    return true;
  }

  // -- a manivela da máquina: a roda dela gira de quarto em quarto de volta, pixel por pixel
  const spun = new Map();
  function turned(name, [cx, cy, r], q) {
    const src = piece(name)?.src, k = q % 4, id = `${name}|${k}`;
    if (!src || !k) return src;
    if (!spun.has(id)) {
      const cv = canvas(src.width, src.height), c = pen(cv), n = 2 * r + 1;
      c.drawImage(src, 0, 0);
      const a = c.getImageData(cx - r, cy - r, n, n), b = c.getImageData(cx - r, cy - r, n, n);
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        if ((x - r) ** 2 + (y - r) ** 2 > (r + .4) ** 2) continue;
        let [u, v] = [x, y];
        for (let i = 0; i < k; i++) [u, v] = [v, n - 1 - u];
        b.data.set(a.data.subarray((v * n + u) * 4, (v * n + u) * 4 + 4), (y * n + x) * 4);
      }
      c.putImageData(b, cx - r, cy - r);
      spun.set(id, cv);
    }
    return spun.get(id);
  }

  // -- a manivela da chocadeira, vista de lado: a asa some e volta na altura enquanto gira
  function cranked(name, [x0, y0, x1, y1], q) {
    const src = piece(name)?.src, k = [1, .62, .2, .62][((q % 4) + 4) % 4], id = `${name}|asa${k}`;
    if (!src || k === 1) return src;
    if (!spun.has(id)) {
      const cv = canvas(src.width, src.height), c = pen(cv), h = Math.max(2, Math.round((y1 - y0) * k));
      c.imageSmoothingEnabled = false; c.drawImage(src, 0, 0); c.clearRect(x0, y0, x1 - x0, y1 - y0);
      c.drawImage(src, x0, y0, x1 - x0, y1 - y0, x0, Math.round((y0 + y1 - h) / 2), x1 - x0, h);
      spun.set(id, cv);
    }
    return spun.get(id);
  }

  const ready = () => !!(petItems.paint('rancho-bau') && piece('armario-p') && piece('redoma-p'));  // o baú e a chocadeira, que estão sempre lá, já chegaram

  return { draw, has, glow, ready, lean, egg, piece, rim, dim, turned, cranked, canvas, pen, nestImg, eggs: { shell, known, tier, img: eggImg, sprite: eggSprite, icon: (e, k) => egg('ovo', shell(e), k) } };
})();

// -- as duas aberturas. A tela delas tem 128 × 96 pixels da pintura, e tudo nelas se mede neles
const PET_STAGE = { w: 128, h: 96, cx: 64, foot: 76 };  // o meio e o pé de quem está no palco
function petStage(id, label, name) {  // a tela da abertura e o relógio dela: `tick(segundos)` desenha um quadro, 16 vezes por segundo. `name`: o fundo pintado (docs/cenas/itens/palco-*.png), que é mais alto que a tela: `back(up)` o desenha com a câmera `up` pixels acima
  const cv = $(id), c = petSharp(cv, PET_STAGE.w, PET_STAGE.h, 2), calm = calmMotion(), t0 = performance.now();
  cv.setAttribute('aria-label', label);
  c.imageSmoothingEnabled = false;
  let timer = null, tick = () => {};
  const frame = () => {
    if (!cv.isConnected || !$('#dlg').open) { clearInterval(timer); return; }
    c.clearRect(0, 0, PET_STAGE.w, PET_STAGE.h);
    tick(calm ? 0 : Math.floor((performance.now() - t0) / 62.5) / 16);  // com "reduzir movimento", o tempo não anda: redesenha só para pegar a folha que chegou depois
  };
  const back = (up = 0) => { const im = petItems.stage(name); if (im) c.drawImage(im, 0, PET_STAGE.h - im.height + Math.round(up)); };
  return { cv, c, calm, t0, back, run(fn) { tick = fn; frame(); timer = setInterval(frame, calm ? 250 : 62.5); }, stop() { clearInterval(timer); } };
}
function petStroke(c, ink, points) {  // um risco de um pixel que passa pelos pontos
  c.fillStyle = ink;
  for (let i = 1; i < points.length; i++) {
    const [[x0, y0], [x1, y1]] = [points[i - 1], points[i]], n = Math.max(1, Math.abs(x1 - x0), Math.abs(y1 - y0));
    for (let k = 0; k <= n; k++) c.fillRect(Math.round(x0 + (x1 - x0) * k / n), Math.round(y0 + (y1 - y0) * k / n), 1, 1);
  }
}
function petPrizeGlow(c, x, y, r, K, t, rays = 0) {  // a luz atrás do prêmio: o halo e, no épico e no lendário, os raios que giram devagar
  petHalo(c, x, y, r, K[2], .5, .9);
  if (!rays) return;
  c.save(); c.globalCompositeOperation = 'lighter'; c.translate(x, y);
  for (let i = 0; i < rays; i++) {
    const a = i / rays * Math.PI * 2 + t * .25, w = i % 2 ? .09 : .14, R = r * (i % 2 ? 1.05 : 1.45), g = c.createRadialGradient(0, 0, r * .2, 0, 0, R);
    g.addColorStop(0, petRgba(K[2], .4)); g.addColorStop(1, petRgba(K[2], 0));
    c.fillStyle = g; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.cos(a - w) * R, Math.sin(a - w) * R); c.lineTo(Math.cos(a + w) * R, Math.sin(a + w) * R); c.fill();
  }
  c.restore();
}
const petRarGlow = rarity => PET_LOOT_GLOW[rarity] || (rarity === 'incomum' ? ['#1a4a22', '#3a8a44', '#7cd67c', '#d4f8cc'] : ['#3a3a44', '#9aa0aa', '#e4e8ee', '#ffffff']);  // a raridade em luz: o escuro, o meio, o claro e o branco
const petStageShadow = (c, x, y, r) => { c.save(); c.scale(2, 2); petMobs.shadow(c, x / 2, y / 2, r / 2); c.restore(); };

// -- a máquina de cápsulas: a manivela gira, a cápsula cai, quica, treme com a luz da raridade vazando na emenda, e abre
const PET_CAPSULE_GEM = { comum: '', incomum: 'folha', raro: 'mare', epico: 'sombra', lendario: 'raio' };  // a metade de cima da cápsula, na cor da raridade
const petMachineImg = (size = 64) => petItems.img('rancho-maquina', { cls: 'petdecorimg', size });
function petCapsuleDescription(res) {
  const effect = petCatalogText(res.text);
  if (res.new) return effect;
  if (res.max) return ui('home.max', { coins: uiCount(res.refund, 'moeda', 'moedas') });
  return res.up ? ui('home.up', { stars: '★'.repeat(res.level), effect }) : ui('home.duplicate');
}
function petCapsule(all) {  // com várias, a cor é a da melhor, e depois do clarão vem a grade com tudo o que saiu
  const order = Object.keys(PET_CAPSULE_GEM), many = all.length > 1;
  const res = all.reduce((a, b) => order.indexOf(b.rarity) > order.indexOf(a.rarity) ? b : a), stars = '★'.repeat(res.level);
  $('#dlgbody').innerHTML = `<div class="editcard petgacha petreveal"><button class="iconbtn close" type="button" data-close aria-label="${ui('close')}">✕</button>
    <h2 id="pet-captitle">${ui('home.spinning')}</h2>
    <div class="petlcd"><canvas id="pet-capsule" class="petrevealcv" width="128" height="96" role="img"></canvas></div>
    <p class="petsay" id="pet-capline" role="status"></p>
    <div class="actions" id="pet-capacts"></div></div>`;
  $('#dlg').className = 'dlg narrow';
  if (!$('#dlg').open) $('#dlg').showModal();
  const S0 = petStage('#pet-capsule', gameText('Máquina de cápsulas'), 'capsula'), { c } = S0, K = petRarGlow(res.rarity), gem = PET_CAPSULE_GEM[res.rarity] || '';
  const FALL = 1.3, SHAKE = 2.5, OPEN = SHAKE + (order.indexOf(res.rarity) > 2 ? 1.1 : .7), floor = 90, late = order.indexOf(res.rarity) > 2;
  let skip = S0.calm ? 99 : 0, done = false;
  const ball = (x, y, big, half = null, turn = 0) => {  // a cápsula: inteira, ou só a metade de cima (0) ou a de baixo (1)
    const art = petItems.paint('achado-capsula', { gem }, !big);
    if (!art) return;
    const n = art.width, seam = Math.round(n * petItems.spots.capsula);
    c.save(); c.translate(Math.round(x), Math.round(y)); c.rotate(turn * Math.PI / 2);
    if (half == null) c.drawImage(art, -n / 2, -n / 2);
    else if (half) c.drawImage(art, 0, seam, n, n - seam, -n / 2, seam - n / 2, n, n - seam);
    else c.drawImage(art, 0, 0, n, seam, -n / 2, -n / 2, n, seam);
    c.restore();
  };
  const finish = () => {
    $('#pet-captitle').textContent = `${gameText(res.label)} ${stars}`;
    $('#pet-capline').textContent = `${gameText(res.rarity_label)}. ${petCapsuleDescription(res)}`;
    const free = S.pet?.pet?.ranch?.slots.find(x => !x.item)?.n, stored = S.pet?.pet?.ranch?.stored.some(x => x.key === res.key);
    $('#pet-capacts').innerHTML = (free && stored ? `<button type="button" class="btn" data-pet-place="${free}:${res.key}">${ui('home.place')}</button>` : '')
      + `<button type="button" class="btn${free && stored ? ' ghost' : ''}" data-close>${free && stored ? ui('home.store') : ui('close')}</button>`;
  };
  S0.run(now => {
    S0.back();
    const t = now + skip, box = petRanch.piece('maquina'), P = petItems.spots.maquina, x0 = 6, y0 = floor + 3 - (box ? box.src.height : 0), out = t < OPEN ? 1 : Math.max(0, 1 - (t - OPEN) / .25);
    if (box && out > 0) {  // a máquina: a manivela gira de quarto em quarto, e ela treme a cada volta
      const q = Math.min(8, Math.floor(t / FALL * 8)), jolt = t < FALL && Math.floor(t * 16) % 3 === 0 ? 1 : 0;
      c.globalAlpha = out;
      petStageShadow(c, x0 + box.src.width / 2, floor + 1, box.src.width * .4);
      c.drawImage(petRanch.turned('maquina', P.manivela, q), x0 + jolt, y0);
      if (t >= FALL - .1 && t < SHAKE) petHalo(c, x0 + P.boca[0], y0 + P.boca[1], 12, K[2], .7 * (1 - (t - FALL) / (SHAKE - FALL)), .8);
      c.globalAlpha = 1;
    }
    if (box && t >= FALL && t < OPEN) {
      const u = t - FALL, sx = x0 + P.boca[0], sy = y0 + P.boca[1], to = 92;
      let x = to, y = floor - 11, turn = 0;
      if (u < .3) { x = sx + (to - 14 - sx) * u / .3; y = sy + (floor - 11 - sy) * (u / .3) ** 2; }
      else if (u < 1) { const b = (u - .3) / .7; x = to - 14 + 14 * b; y = floor - 11 - Math.abs(Math.sin(b * Math.PI * 2)) * 12 * (1 - b) ** 1.4; turn = u < .65 ? 3 : 0; }
      petStageShadow(c, x, floor + 1, 9 - (floor - 11 - y) * .2);
      const s = t - SHAKE, beat = s > 0 ? Math.sin(s * 42) * (.6 + s * 1.6) : 0;
      if (s > 0) petHalo(c, x, y, 16 + s * 14, K[2], Math.min(.8, .25 + s * .5), .9);
      ball(x + beat, y - (s > 0 && Math.floor(s * 16) % 5 === 0 ? 1 : 0), false, null, turn);
      if (s > .15) { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = Math.min(1, s); c.fillStyle = K[3]; c.fillRect(Math.round(x + beat) - 8, Math.round(y), 16, 1); c.restore(); }
    }
    if (t < OPEN) return;
    const v = t - OPEN;
    if (many && v > .3) { S0.stop(); petCapsuleGrid(all); return; }
    petPrizeGlow(c, PET_STAGE.cx, 54, 44, K, t, late ? res.rarity === 'lendario' ? 14 : 10 : 0);
    const art = petItems.paint(`rancho-${res.key}`), pop = v < .3 ? Math.round(Math.sin(v / .3 * Math.PI) * 9) : 0;
    petStageShadow(c, PET_STAGE.cx, floor, 24 - pop);
    if (art) c.drawImage(art, PET_STAGE.cx - 32, floor + 1 - 62 - pop);
    if (v < 1.1) {  // as metades voam, cada uma para um lado
      ball(92 + v * 26, 78 - 90 * v + 130 * v * v, false, 0, Math.floor(v * 8));
      ball(92 - v * 84, 80 - 40 * v + 120 * v * v, false, 1, -Math.floor(v * 6));
    }
    for (let i = 0; i < (late ? 7 : 4); i++) { const a = i / (late ? 7 : 4) * Math.PI * 2 + t * .7, r = 1 + (Math.floor(t * 4) + i) % 3; petStar4(c, Math.round(PET_STAGE.cx + Math.cos(a) * 50), Math.round(52 + Math.sin(a) * 34), r, K, i); }
    if (v < .3) { c.globalAlpha = 1 - v / .3; c.fillStyle = v < .08 ? '#ffffff' : K[2]; c.fillRect(0, 0, PET_STAGE.w, PET_STAGE.h); c.globalAlpha = 1; }
    if (!done && (v > .3 || S0.calm)) { done = true; finish(); }
  });
  S0.cv.onclick = () => { if (!done) skip = Math.max(skip, OPEN - (performance.now() - S0.t0) / 1000); };  // o toque pula para o fim
  $('#dlgbody').onclick = async ev => {
    const put = ev.target.closest('[data-pet-place]');
    if (!put) return;
    $('#dlg').close();
    petAct('rancho', `por:${put.dataset.petPlace}`);
  };
}
function petCapsuleGrid(all) {  // o que saiu de várias cápsulas, na ordem: o desenho, o nome, as estrelas e o que mudou
  const fresh = all.filter(x => x.new).length, ups = all.filter(x => x.up).length, back = all.reduce((n, x) => n + x.refund, 0);
  const sum = [fresh && uiCount(fresh, 'item novo', 'itens novos'), ups && uiCount(ups, 'subiu de estrela', 'subiram de estrela'), back && ui('home.refund', { coins: uiCount(back, 'moeda', 'moedas') })].filter(Boolean);
  $('#pet-captitle').textContent = uiCount(all.length, 'cápsula', 'cápsulas');
  $('.petreveal .petlcd').outerHTML = `<ul class="petcapsgrid">${all.map(x => `<li class="petslot${petRar(x.rarity)}">${petDecorImg(x.key)}<small>${esc(gameText(x.label))}</small><i role="img" aria-label="${uiCount(x.level, 'estrela', 'estrelas')}">${'★'.repeat(x.level)}</i>
    <small><b>${x.max ? `+${uiCount(x.refund, 'moeda', 'moedas')}` : gameText(x.new ? 'Novo' : x.up ? 'Subiu' : '+1 cópia')}</b></small></li>`).join('')}</ul>`;
  $('#pet-capline').textContent = sum.length ? `${sum.join(' · ')}.` : ui('home.allCopies');
  $('#pet-capacts').innerHTML = `<button type="button" class="btn" data-close>${ui('close')}</button>`;
}

// -- a abertura do ovo (03/12/2026, o dono: "precisa de experiência visual"), a mesma para todo nascimento: a chocadeira, a pipeline e a
//    fusão. A antecipação: a manivela gira, a lamparina acende, o ovo balança no ninho e a redoma sobe. O suspense: as sacudidas, cada
//    vez mais fortes, e a rachadura que cresce com a luz da raridade vazando (o raro com o halo, o épico com os raios, o lendário com o
//    escuro em volta, o feixe e o silêncio antes). O impacto: o clarão, os cacos voando, ele saindo da casca, as estrelas e o nome
const PET_HATCH_SUS = { comum: [2, 1.5], incomum: [2, 1.7], raro: [3, 2.3], epico: [3, 2.9], lendario: [4, 4.0] };  // por raridade: quantas sacudidas e o tempo do suspense (s)
const PET_HATCH_CRACK = [  // as rachaduras em quatro estágios, em frações do ovo: do alto para os lados
  [[[.5, .1], [.42, .19], [.56, .27]]], [[[.56, .27], [.45, .36], [.62, .44]]],
  [[[.45, .36], [.31, .43], [.25, .54]], [[.62, .44], [.76, .5]]], [[[.25, .54], [.1, .58]], [[.76, .5], [.92, .57]], [[.62, .44], [.52, .58], [.62, .68]]]];
function petHatchShow(res, { wait = false, origin = '', line = null, naming = null } = {}) {  // `wait`: o resultado ainda vem do servidor (`go`); `naming`: dar o nome no fim (o ovo da chocadeira)
  naming ??= wait;
  $('#dlgbody').innerHTML = `<div class="editcard petgacha petreveal pethatchshow"><button class="iconbtn close" type="button" data-close aria-label="${ui('close')}">✕</button>
    <h2 id="pet-revtitle">${ui('incubator.hatching')}</h2>
    <div class="petlcd"><canvas id="pet-reveal" class="petrevealcv" width="128" height="96" role="img"></canvas></div>
    <p class="petsay" id="pet-revline" role="status"></p>
    <div class="pethatchname" id="pet-revname" hidden><label for="pet-ename">${ui('incubator.name')}</label><div class="pethatchrow"><input id="pet-ename" maxlength="${S.pet?.name_max || 16}" autocomplete="off"></div></div>
    <p class="error" id="pet-reverr" role="alert" hidden></p>
    <div class="actions" id="pet-revacts"></div></div>`;
  $('#dlg').className = 'dlg narrow';
  if (!$('#dlg').open) $('#dlg').showModal();
  const Q = petStage('#pet-reveal', gameText('O ovo chocando'), 'ovo'), { c, calm } = Q, { cx, w: W, h: H } = PET_STAGE, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), WIDE = 59;
  let foot = WIDE;  // o pé do ovo. De longe se vê a chocadeira inteira, e quando a redoma sai a câmera sobe até ele
  let R = wait ? null : res, T = petRanch.eggs.shell(res.egg || res.sprite), P = null, go = null, done = false, shards = null;
  const plan = () => {  // as horas de cada tempo, a partir do `go` (s): a redoma sobe, as sacudidas, o clarão
    const [n, sus] = PET_HATCH_SUS[R.rarity] || PET_HATCH_SUS.comum, lift = .8, burst = lift + sus;
    return { n, lift, burst, beats: Array.from({ length: n }, (_, i) => lift + .2 + i * (sus - .5) / n), legend: R.rarity === 'lendario', epic: R.rarity === 'epico' };
  };
  const K = () => petRarGlow(R?.rarity), where = () => petItems.spots.abertura;
  const cradle = (turn, lamp) => {  // a chocadeira de perto, atrás do ovo: o ninho, a lamparina que acende e a manivela girando do lado
    if (!petRanch.piece('armario')) return;
    const { ninho: [nx, ny], lampada: [lx, ly, lr], asa } = where(), x0 = cx - nx, y0 = foot - ny;
    if (lamp > 0) petHalo(c, cx, foot + 6, 62, '#ff9a3a', lamp * .2, .85);  // a luz quente que sobe pela parede
    c.drawImage(petRanch.cranked('armario', asa, Math.floor(turn * 8)), x0, y0);
    if (lamp < 1) petRanch.dim(c, x0 + lx, y0 + ly, lr, 1 - Math.max(0, lamp));
    if (lamp > 0) petHalo(c, x0 + lx, y0 + ly, lr * 3, '#ff9a2a', lamp * (.3 + .08 * Math.sin(turn * 9)), 1);
  };
  const straw = up => {  // a beira do ninho, na frente do pé do ovo, e a redoma: fechada, subindo, ou já fora da tela (`null`)
    const box = petRanch.piece('armario'), dome = petRanch.piece('redoma');
    if (!box || !dome) return;
    const { ninho: [nx, ny], beira, redoma: [dx, dy] } = where();
    c.drawImage(petRanch.rim('armario', beira), cx - nx, foot - ny);
    if (up == null || up >= 1) return;
    c.globalAlpha = 1 - up ** 2;
    c.drawImage(dome.src, cx - nx + dx, foot - ny + dy - Math.round(up * 60));
    c.globalAlpha = 1;
  };
  const shellCv = () => petRanch.egg('ovo-cena', T, res.known || null);
  const put = (dx = 0, tilt = 0, hop = 0) => { const art = shellCv(); if (art) { c.save(); c.scale(2, 2); petRanch.lean(c, art, (cx + dx) / 2, (foot - hop) / 2, tilt); c.restore(); } };
  const crack = (stage, dx, hop, glow) => {  // a rachadura do estágio: escura, e acesa por dentro quando a luz vaza
    const art = shellCv();
    if (!art) return;
    const at = ([u, v]) => [cx + dx - art.width / 2 + u * art.width, foot - hop - art.height + v * art.height];
    PET_HATCH_CRACK.slice(0, stage).forEach((lines, s) => lines.forEach(points => {
      const L = points.map(at), hot = glow > .3;
      if (hot) for (const [ox, oy] of [[-1, 0], [1, 0], [0, 1], [0, -1]]) petStroke(c, petRgba(K()[0], .8), L.map(([x, y]) => [x + ox, y + oy]));  // a beira escura, para a luz se ver também na casca de ouro
      else petStroke(c, T.light, L.map(([x, y]) => [x + 1, y + 1]));
      petStroke(c, hot ? s === stage - 1 ? K()[3] : K()[2] : '#1d1f27', L);
    }));
  };
  const halves = () => {  // a casca partida em zigue-zague, a tampa e o fundo, com a borda clara de quem se abriu
    const art = shellCv();
    if (!art || halves.of === art) return halves.cut;
    const { width: w, height: h } = art, edge = x => Math.round(h * .5) + [0, 2, 3, 1, -1, -2, 0, 3, 2, -1][x % 10];
    halves.of = art;
    return halves.cut = [0, 1].map(low => {
      const cv = petRanch.canvas(w, h), k = petRanch.pen(cv);
      for (let x = 0; x < w; x++) { const y = edge(x); if (low) k.drawImage(art, x, y, 1, h - y, x, y, 1, h - y); else k.drawImage(art, x, 0, 1, y, x, 0, 1, y); }
      k.globalCompositeOperation = 'source-atop'; k.fillStyle = '#fffaf0';
      for (let x = 0; x < w; x++) k.fillRect(x, low ? edge(x) : edge(x) - 1, 1, 1);
      return cv;
    });
  };
  Q.run(q => {
    if (!go || performance.now() < go) {  // a antecipação, enquanto o servidor responde (e no mínimo 0,9 s)
      foot = WIDE; Q.back();
      cradle(q * .9, Math.min(1, q * 1.5)); put(0, Math.round(Math.sin(q * 7) * 2)); straw(0); return;
    }
    const u = calm ? 99 : Math.floor((performance.now() - go) / 62.5) / 16, near = clamp((u - P.lift * .4) / .7, 0, 1);
    foot = Math.round(WIDE + (PET_STAGE.foot - WIDE) * near * near * (3 - 2 * near));
    Q.back((foot - WIDE) / 2);
    if (u < P.burst) {
      const beat = P.beats.findIndex(b => u >= b && u < b + .38), stage = P.beats.filter(b => u >= b + .2).length, leak = stage >= 2 ? Math.min(1, (u - P.beats[1] - .2) / .4) : 0;
      const quiet = P.legend && u > P.burst - .55, dark = P.legend ? clamp((u - P.beats[2]) * .6, 0, .6) : 0;  // o lendário escurece em volta e para de mexer antes de estourar: o silêncio
      cradle(Math.min(u, P.lift) * 1.2 + .5, 1);
      if (dark) { c.globalAlpha = dark; c.fillStyle = '#05040a'; c.fillRect(0, 0, W, H); c.globalAlpha = 1; }
      if (P.legend && u > P.beats[3] - .2) {  // o feixe: sobe do alto do ovo até o céu, abre e pulsa
        const g = Math.min(1, (u - P.beats[3] + .2) / .5), w = 5 + g * 7 + Math.sin(u * 9) * 1.5;
        c.save(); c.globalCompositeOperation = 'lighter';
        for (let y = 0; y < 48; y++) { const wide = Math.round(w * (1.25 - y / 90)); c.fillStyle = petRgba(K()[2], .5 * g * (.35 + y / 70)); c.fillRect(cx - wide, y, wide * 2, 1); c.fillStyle = petRgba(K()[3], .55 * g); c.fillRect(cx - (wide >> 2), y, wide >> 1, 1); }
        c.restore();
        for (let i = 0; i < 5; i++) { const v = (u * .8 + i / 5) % 1; petStar4(c, cx + Math.round(Math.sin(i * 2.1 + u * 2) * 15), Math.round(42 - v * 42), v < .5 ? 3 : 2, K(), i); }
      }
      const live = beat >= 0 && !quiet, sh = live ? Math.round(Math.sin(u * 40) * (1.5 + beat * 1.2)) : 0, hop = live && beat >= P.n - 1 && Math.floor(u * 16) % 4 < 2 ? 2 : 0;
      if (leak > 0) petHalo(c, cx + sh, foot - 20, 22 + stage * 6 + (P.legend ? 12 : 0), K()[2], (.2 + stage * .09) * leak, .95);
      put(sh, live ? Math.round(Math.sin(u * 40) * (1 + beat)) : 0, hop);
      crack(stage, sh, hop, leak);
      if ((P.epic || P.legend) && stage >= 3) {  // os raios que saem da rachadura
        c.save(); c.globalCompositeOperation = 'lighter';
        for (let i = 0; i < 7; i++) { const a = -Math.PI * (i + .5) / 7, r = 26 + 5 * Math.sin(u * 11 + i * 2); for (let d = 12; d < r; d++) { c.fillStyle = petRgba(K()[2], .55 * (1 - d / r) * leak); c.fillRect(Math.round(cx + sh + Math.cos(a) * d), Math.round(foot - 26 + Math.sin(a) * d), 2, 2); } }
        c.restore();
      }
      straw(u < P.lift ? u / P.lift : null);
      return;
    }
    const v = u - P.burst, late = P.epic || P.legend;
    shards ||= Array.from({ length: 16 }, (_, i) => ({ a: -Math.PI / 2 + (i / 15 - .5) * 2.8, sp: 44 + petRcHash(i, 7, 3) * 46, col: [T.light, T.mid, T.mid, T.dark][i % 4], w: 2 + i % 3, h: 2 + (i >> 1) % 2 }));
    cradle(P.lift * 1.2 + .5, 1);
    if (P.legend && v < 2) { c.globalAlpha = .6 * (1 - v / 2); c.fillStyle = '#05040a'; c.fillRect(0, 0, W, H); c.globalAlpha = 1; }
    if (late && v < 2.4) petPrizeGlow(c, cx, foot - 24, 46, K(), u, P.legend ? 14 : 10); else petHalo(c, cx, foot - 24, 40, K()[2], .22, .9);
    const cut = halves();
    if (cut && v > .1) { c.save(); c.translate(cx - 27, foot + 1); c.rotate(-.14); c.drawImage(cut[1], -cut[1].width / 2, -cut[1].height); c.restore(); c.save(); c.translate(cx + 29, foot + 2); c.rotate(.2); c.scale(-1, -1); c.drawImage(cut[0], -cut[0].width / 2, 0); c.restore(); }
    if (v > .1) {  // ele sai da casca num pulo
      const pose = Math.floor(v * 2) % 2 ? 'happy' : 'idle', f = R.sprite.frames[pose] || R.sprite.frames.idle, jump = v < .6 ? Math.sin((v - .1) / .5 * Math.PI) * 6 : 0;
      c.save(); c.scale(2, 2);
      petBlitActor(c, R.sprite, pose, v * 1000, f[Math.floor(v * 4) % f.length], cx / 2 - 12, foot / 2 - 23 - Math.round(jump * 2) / 2, false, { native: true });
      c.restore();
    }
    straw(null);
    if (v < 1) for (const s of shards) { const x = Math.round(cx + Math.cos(s.a) * s.sp * v), y = Math.round(foot - 24 + Math.sin(s.a) * s.sp * v + 86 * v * v); c.fillStyle = T.out; c.fillRect(x - 1, y - 1, s.w + 2, s.h + 2); c.fillStyle = s.col; c.fillRect(x, y, s.w, s.h); }
    if (v < .35) { c.globalAlpha = 1 - v / .35; c.fillStyle = v < .1 ? '#ffffff' : K()[2]; c.fillRect(0, 0, W, H); c.globalAlpha = 1; }  // o clarão: branco, depois na cor da raridade
    const n = R.stars + (R.shiny ? 3 : 0);
    if (v > .3) for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + v * 1.4; petStar4(c, cx + Math.round(Math.cos(a) * 46), foot - 26 + Math.round(Math.sin(a) * 28), 2 + (Math.floor(v * 4) + i) % 2, i < R.stars ? K() : ['#8a93b8', '#c6cce8', '#eef0fc', '#ffffff'], i); }
    if (!done && v > .5) { done = true; finish(); }
  });
  const finish = () => {  // o nome, a frase e os botões
    $('#pet-revtitle').textContent = `${R.name}: ${gameText(R.rarity_label)} ${PET_STARS(R.stars)}`;
    $('#pet-revline').textContent = line ? line(R) : [
      R.shiny && gameText('Brilhante!'), R.species_label && `${R.species_label}.`,
      R.cards?.length && ui('incubator.cards', { cards: petAnd(R.cards) }),
      R.element_label && ui('incubator.element', { element: gameText(R.element_label) }),
      (origin || R.origin_label) && `${origin || gameText(R.origin_label)}.`,
      gameText(R.reserve ? 'Foi para a reserva.' : 'Já está no rancho.'),
    ].filter(Boolean).join(' ');
    if (naming) { $('#pet-revname').hidden = false; $('#pet-ename').value = R.name; }
    $('#pet-revacts').innerHTML = R.reserve ? `<button type="button" class="btn" data-pet-swap="${R.pet}">${gameText('Trocar com o ativo')}</button><button type="button" class="btn ghost" data-rev-close>${gameText('Deixar na reserva')}</button>`
      : `<button type="button" class="btn" data-rev-close>${gameText(naming ? 'Pronto' : 'Ver')}</button>`;
  };
  const start = r => { R = r; P = plan(); T = petRanch.eggs.shell(r.egg || r.sprite); go = calm ? performance.now() - 99e3 : Math.max(performance.now(), Q.t0 + 900); };
  if (!wait) start(res);
  Q.cv.onclick = () => { if (go && !done) go = performance.now() - (P.burst + .45) * 1000; };  // o toque pula para o fim
  $('#dlgbody').onclick = async ev => {
    const swap = ev.target.closest('[data-pet-swap]'), close = ev.target.closest('[data-rev-close]');
    if (!swap && !close) return;
    if (naming && !await petEggName(R, $('#pet-ename').value)) return;
    if (swap) {  // quem acabou de nascer nunca trocou hoje: a troca é grátis, e o ativo vai para a reserva
      try { S.pet = await api('/api/pet/swap', json({ pet_id: +swap.dataset.petSwap, cost: 0 })); PET.actors = new Map(); PET.def = S.def = null; if (S.pet.swap?.text) Object.assign(PET, { say: uiLocale === 'en' ? ui('reserve.switched', { name: S.pet.pet.name }) : S.pet.swap.text, sayAt: Date.now() }); }
      catch (e) { notice(e.message); }
    }
    $('#dlg').close(); renderPet();
  };
  return { go: start };
}
