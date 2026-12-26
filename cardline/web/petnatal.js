// A Semana do Natal (24/12/2026, o pedido do dono; as datas e o presente estão em petnatal.py): a neve em todos os lugares, os
// baús com cara de presente, o Ladrão de Presentes e o cartão do evento. É só desenho: o tempo sorteado de cada lugar e os prêmios são os de sempre.
// A neve assentada se pinta uma vez, por cima da arte de cada lugar; só os flocos mexem a cada quadro.
const petXmas = () => !!S.pet?.natal && Date.now() < Date.parse(S.pet.natal.ends_at);

// -- a neve assentada: pega a luz da própria pintura. O que é claro (o alto da copa, o telhado, o chão) embranquece, a
//    sombra fica, e a água, a lava e o fogo continuam à vista. As manchas saem de um ruído largo, para o chão não virar uma
//    folha branca. `cell` é quantos pixels da arte cabem num pixel da cena; `amount`, o quanto cobre;
//    `hot`, o lugar de lava, onde todo laranja fica como está (nos outros, laranja é areia e telhado, que a neve cobre)
function petSnowOver(c, x0, y0, w, h, cell = 1, amount = 1, hot = false, soft = 0) {
  const img = c.getImageData(x0, y0, w, h), d = img.data, step = 13 * cell, cols = Math.ceil(w / step) + 2, rows = Math.ceil(h / step) + 2;
  const grid = Float32Array.from({ length: cols * rows }, (_, i) => petRcHash(i % cols, Math.floor(i / cols), 25));
  const ease = u => u * u * (3 - 2 * u);
  for (let y = 0; y < h; y++) {
    const py = Math.floor(y / cell) * cell, gy = Math.floor(py / step), fy = ease(py / step - gy);
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      if (d[i + 3] < 8) continue;
      const r = d[i], g = d[i + 1], b = d[i + 2], light = (r * .3 + g * .59 + b * .11) / 255;
      if (b > r + 14 && b > g - 10 && g > r) continue;  // a água e o gelo
      if (hot ? r > 140 && r - b > 80 : r > 235 && b < 80) continue;  // a lava, o fogo e a brasa
      if (soft) {  // a pintura que já traz a luz dela: a neve cobre por igual e a sombra pintada vira lilás, sem manchas novas. `soft` é a luz do chão do lugar
        if (r > 190 && r - b > 70) continue;  // a chama do lampião
        const k = Math.max(0, Math.min(1, (light - soft + .06) / .19)), a = .8 * amount * Math.max(0, Math.min(1, (light - soft + .16) / .12));
        d[i] += (142 + 92 * k - r) * a; d[i + 1] += (152 + 82 * k - g) * a; d[i + 2] += (198 + 42 * k - b) * a;
        continue;
      }
      const px = Math.floor(x / cell) * cell, gx = Math.floor(px / step), fx = ease(px / step - gx), k = gy * cols + gx;
      const drift = (grid[k] * (1 - fx) + grid[k + 1] * fx) * (1 - fy) + (grid[k + cols] * (1 - fx) + grid[k + cols + 1] * fx) * fy;
      const lit = Math.max(0, Math.min(1, (light - .16) / .3)), a = amount * lit * (drift > .47 ? .94 : drift > .37 ? .8 : .58);
      const v = Math.min(1, .5 + light * .75);  // a neve na sombra puxa para o azul
      d[i] += (238 * v - r) * a;
      d[i + 1] += (247 * Math.min(1, v + .02) - g) * a;
      d[i + 2] += (255 * Math.min(1, v + .09) - b) * a;
    }
  }
  c.putImageData(img, x0, y0);
}
function petSnowSheet(source, rects, cell, amount, hot, soft) {  // uma cópia da folha de arte com a neve nos recortes pedidos (sem `rects`, nela toda)
  const cv = document.createElement('canvas'), c = cv.getContext('2d', { willReadFrequently: true });
  cv.width = source.width; cv.height = source.height; c.drawImage(source, 0, 0);
  for (const rect of rects || [[0, 0, cv.width, cv.height]]) petSnowOver(c, ...rect, cell, amount, hot, soft);
  return cv;
}
function petSnowCaps(c, [x0, y0, w, h], roof = null) {  // a capa de neve no alto de uma peça solta: cada coluna, a partir da primeira fileira pintada. Devolve o alto de cada uma
  const img = c.getImageData(x0, y0, w, h), d = img.data, tops = new Int16Array(w).fill(-1);
  for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) if (d[(y * w + x) * 4 + 3] > 200) { tops[x] = y; break; }
  for (let x = 0; x < w; x++) {
    if (tops[x] < 0 || (roof && roof(x, tops[x]))) continue;  // o que está debaixo do telhado fica seco
    const edge = [1, 2, 3].findIndex(k => [x - k, x + k].some(i => !(tops[i] >= 0) || Math.abs(tops[i] - tops[x]) > 6));  // na beira de cada coisa a capa afina
    const thick = Math.min(edge < 0 ? 9 : edge + 1, 3 + Math.round(1.6 * Math.sin(x * .55) + 1.1 * Math.sin(x * .23 + 2)));
    for (let k = 0; k < Math.max(1, thick); k++) {
      const i = ((tops[x] + k) * w + x) * 4;
      if (tops[x] + k >= h || d[i + 3] < 200) break;
      const ink = k === 0 ? [255, 255, 255] : k < thick - 1 ? [233, 238, 253] : [176, 186, 224];
      for (let n = 0; n < 3; n++) d[i + n] = ink[n];
    }
  }
  c.putImageData(img, x0, y0);
  return tops;
}
function petSnowBundle(plan, atlas, key) {  // o pacote de um lugar: o terreno, as copas e as coisas. A luz, a correnteza e a máscara do chão ficam de fora
  const ids = new Set(plan.layers.map(p => p.file)), soft = Math.min(.56, plan.light);  // no chão escuro a neve começa mais cedo e cobre menos
  for (const a of Object.values(plan.assets)) if (a.role !== 'glow' && a.role !== 'lamp') for (const p of a.parts) if (p.role !== 'fruit') ids.add(p.file);
  return petSnowSheet(atlas, [...ids].map(id => plan.rects[id]), plan.size[0] / 188, soft < .4 ? .62 : 1, key === 'vulcao', soft);
}

// -- os flocos: três camadas, a de longe miúda e lenta, a de perto maior; cada um balança na vez dele. Muda só o que se vê
function petXmasFall(c, W, t, H) {
  c.save();
  for (let i = 0, n = Math.round(W * H / 430); i < n; i++) {
    const z = i % 6 === 0 ? 2 : 1, far = i % 3 === 1, speed = z === 2 ? 1.5 : far ? .6 : 1;
    const x = (i * 41 + Math.round(Math.sin((t + i * 7) / 9) * 3 + t * .25) + W * 9) % W, y = Math.floor(i * 29 + t * speed) % (H + 4) - 2;
    c.globalAlpha = far ? .55 : .9;
    petPx(c, '#ffffff', x, y, z, z);
    if (z === 2) { c.globalAlpha = .5; petPx(c, '#b8d0ea', x + 1, y + 1); }
  }
  c.restore();
}

// -- os presentes no lugar dos baús. Cada um cabe na mesma tela e tem a boca na mesma altura do baú que troca, então a pilha,
//    o brilho, a abertura e o toque não mudam. A cor do papel diz de onde veio: vermelho e ouro no chefão, verde e ouro no
//    covil, vinho e nácar na Reunião, roxo e prata na Ruptura e azul e branco na defesa. A expedição tem o saco
const PET_GIFT = {
  defesa: { K: ['#0e1630', '#1f3a74', '#2f5ba6', '#4a80cc', '#86b2ee'], R: ['#7a90b0', '#d4e0ee', '#ffffff'], dots: '#a9c8f4' },
  chefao: { K: ['#2e0a14', '#7a1a26', '#ae2a32', '#d2433f', '#f07a66'], R: ['#8a5410', '#e8b63c', '#fff0a4'], stripe: '#c03338' },
  covil: { K: ['#0c2216', '#1a4a2c', '#29703e', '#3f9450', '#7cc472'], R: ['#8a5410', '#e8b63c', '#fff0a4'], dots: '#f4f8ec' },
  reuniao: { K: ['#1a0a1e', '#45193f', '#6a2a56', '#8c3f68', '#bb6a88'], R: ['#a86a78', '#fbe2dc', '#ffffff'], dots: '#d8a2a4' },
  ruptura: { K: ['#170f28', '#3a2766', '#5c4096', '#7f60bc', '#b49ae4'], R: ['#6a7088', '#c4ccda', '#ffffff'], stripe: '#6c4ca8' },
};
function petBow(c, x, y, R, ink) {  // o laço: as duas voltas, o nó e as pontas (x, y: o nó)
  for (const s of [-1, 1]) {
    for (const [dx, dy, w] of [[1, -1, 2], [2, -3, 3], [2, -2, 4], [2, 0, 3]]) petPx(c, ink, s > 0 ? x + dx : x - dx - w + 1, y + dy - 1, w, 2);
    for (const [dx, dy, w] of [[2, -3, 2], [2, -2, 3], [2, -1, 3]]) petPx(c, R[1], s > 0 ? x + dx : x - dx - w + 1, y + dy, w, 1);
    petPx(c, R[2], x + s * 3, y - 3); petPx(c, ink, x + s * 3, y - 1);
  }
  petPx(c, ink, x - 1, y - 2, 3, 3); petPx(c, R[2], x, y - 1); petPx(c, R[1], x, y);
}
function petGiftBox(c, x0, w, top, fy, P, open = false) {  // a caixa em três quartos (o tampo claro e a frente), com a fita em cruz
  const [ink, dark, mid, light, hi] = P.K, x1 = x0 + w - 1, rib = x0 + (w >> 1) - 1, body = top + 5;
  petPx(c, ink, x0 + 1, body - 1, w - 2, fy - body + 1);  // o corpo, um pixel para dentro da tampa
  petPx(c, mid, x0 + 2, body, w - 4, fy - body - 1);
  petPx(c, light, x0 + 2, body, 2, fy - body - 1); petPx(c, dark, x1 - 3, body, 2, fy - body - 1); petPx(c, dark, x0 + 2, fy - 2, w - 4, 1);
  for (let y = body + 1; y < fy - 2; y++) for (let x = x0 + 3; x < x1 - 3; x++) {
    if (P.dots && (y - body) % 4 === 2 && (x - x0 + ((y - body) >> 2) * 3) % 6 === 4) petPx(c, P.dots, x, y);
    if (P.stripe && (x + y) % 6 < 2) petPx(c, hi, x, y);
  }
  petPx(c, P.R[1], rib, body, 3, fy - body - 1); petPx(c, P.R[2], rib, body, 1, fy - body - 1); petPx(c, P.R[0], rib + 2, body, 1, fy - body - 1);
  if (open) {  // aberta: a boca escura e o papel de seda para fora
    petPx(c, ink, x0 + 1, top + 2, w - 2, 4); petPx(c, dark, x0 + 2, top + 3, w - 4, 2);
    for (let x = x0 + 2; x < x1 - 1; x++) { const h = 1 + Math.floor(petRcHash(x >> 1, w, 3) * 3); petPx(c, x % 3 ? '#ffffff' : '#c9d9ea', x, top + 4 - h, 1, h); }
    return;
  }
  petPx(c, ink, x0, top, w, 6); petPx(c, hi, x0 + 1, top + 1, w - 2, 2); petPx(c, light, x0 + 1, top + 3, w - 2, 2); petPx(c, dark, x1 - 1, top + 3, 1, 2);
  petPx(c, P.R[2], rib, top + 1, 3, 2); petPx(c, P.R[1], rib, top + 3, 3, 2); petPx(c, P.R[0], rib + 2, top + 1, 1, 4);
  petPx(c, P.R[1], x0 + 1, top + 2, w - 2, 1);  // a outra volta da fita, no tampo
  petBow(c, rib + 1, top, P.R, ink);
}
function petGiftCrate(fill, open = false) {  // o da defesa: um presente; cheio, ganha o menor do lado
  return petRcSprite(`natal-caixote-${fill}-${open}`, 22, 22, s => {
    s.shadow(9);
    if (fill === 2 && !open) petGiftBox(s.c, 11, 10, 4, 16, PET_GIFT.chefao);
    petGiftBox(s.c, 2, 16 + (fill ? 2 : 0), 9, s.fy + 1, PET_GIFT.defesa, open);
  });
}
function petGiftChest(kind, open = false) {  // o de cada chefão
  const [W, H] = kind === 'reuniao' ? [28, 28] : [28, 26];
  return petRcSprite(`natal-arca-${kind}-${open}`, W, H, s => {
    s.shadow(12);
    if (open) { const P = PET_GIFT[kind] || PET_GIFT.chefao; petPx(s.c, P.K[0], 4, H - 21, 20, 5); petPx(s.c, P.K[2], 5, H - 20, 18, 3); petPx(s.c, P.R[1], 13, H - 20, 3, 3); }  // a tampa, atrás
    petGiftBox(s.c, 2, 24, H - 17, H, PET_GIFT[kind] || PET_GIFT.chefao, open);
  });
}
function petGiftSack() {  // o da expedição: o saco vermelho do Papai Noel no lugar da trouxinha, com a barra de pelo branco, a corda de ouro e, na boca, um presente e a bengala doce
  return petRcSprite('natal-saco', 24, 22, S => {
    const c = S.c, fy = S.fy, [ink, dark, mid, light, hi] = PET_GIFT.chefao.K, O = PET_GIFT.chefao.R, D = PET_GIFT.defesa; S.shadow(9);
    const Sk = S.part([ink, '#58121f', dark, mid, light, hi], { rough: .1, tex: (x, y, v) => v + (y < fy - 4 && (x === 8 || x === 12) ? -.2 : 0) });  // as pregas que descem da corda
    const Fur = S.part(['#5a6f92', '#8ea6c4', '#c9d9ea', '#e6eff8', '#ffffff', '#ffffff']);
    S.ball(12, fy - 3.5, 10, 6.5, Sk, { cut: fy + .5 });
    S.tube([[12, fy - 6, 5], [12, fy - 7, 4.5]], Sk);
    S.tube([[7, fy - 11, 1.9], [17, fy - 11, 1.9]], Fur);
    // o que sai da boca vem antes do saco: a barra de pelo cobre o pé dos dois
    petPx(c, D.K[0], 5, fy - 18, 9, 8); petPx(c, D.K[2], 6, fy - 17, 7, 6); petPx(c, D.K[4], 6, fy - 17, 7, 1); petPx(c, D.K[1], 12, fy - 16, 1, 5);
    petPx(c, D.R[2], 8, fy - 17, 2, 6); petPx(c, D.R[1], 10, fy - 17, 1, 6);
    petPx(c, D.K[0], 6, fy - 20, 3, 2); petPx(c, D.K[0], 10, fy - 20, 3, 2); petPx(c, D.R[2], 7, fy - 19, 2, 1); petPx(c, D.R[1], 10, fy - 19, 2, 1); petPx(c, D.R[2], 9, fy - 18);  // o laço
    const cane = [[16, 12], [16, 13], [16, 14], [16, 15], [16, 16], [16, 17], [17, 18], [18, 19], [19, 19], [20, 18], [20, 17], [20, 16]];
    for (const [x, y] of cane) { petPx(c, ink, x - 1, fy - y, 3, 1); petPx(c, ink, x, fy - y - 1, 1, 3); }
    cane.forEach(([x, y], i) => petPx(c, i % 4 < 2 ? '#ffffff' : light, x, fy - y));
    S.render();
    petPx(c, O[0], 8, fy - 8, 9, 1); petPx(c, O[1], 8, fy - 9, 8, 1); petPx(c, O[2], 9, fy - 9, 3, 1);  // a corda, com as duas pontas
    petPx(c, O[1], 14, fy - 7, 1, 3); petPx(c, O[2], 14, fy - 4); petPx(c, O[1], 16, fy - 7, 1, 2); petPx(c, O[2], 16, fy - 5);
  });
}

// -- o Ladrão de Presentes (25/12/2026, a sugestão #85 da caixa; o dono: "deixa ele uns segundos invulnerável pra conseguir ver ele, dá um
//    destaque visual"): o ladrão de presentes que aparece entre as ondas da defesa. O servidor diz tudo no caminho dele
//    (`kind` 'ladrao', `safe`: até quando nada pega nele). O destaque: o escuro em volta, o facho de luz e a bolha de ouro enquanto
//    ele está intocável; depois a bolha estoura, os cinco corações de vida aparecem e os bichinhos vão nele
const PET_THIEF = { W: 40, H: 40, fur: ['#0e2410', '#23501c', '#3f7f26', '#62a834', '#92cc4c', '#cdee86'] };
function petThiefArt(f, flash) {  // f: 0 e 1 o passo, 2 e 3 a provocação (os braços para cima, a língua)
  return petRcSprite(`thief-${f}-${flash}`, PET_THIEF.W, PET_THIEF.H, S => {
    const c = S.c, fy = S.fy, ink = '#0e2410', step = f === 1 ? 1 : 0, up = f > 1, hop = f === 3 ? 1 : 0;
    const Fur = S.part(PET_THIEF.fur, { rough: .28 }), Red = S.part(PET_RC.red, { rough: .08 }), Fluff = S.part(PET_RC.cloud, { rough: .2 }), Sack = S.part(PET_RC.burlap, { rough: .12 });
    if (!up) { S.ball(10, fy - 14, 8, 8.5, Sack, { cut: fy }); S.tube([[14, fy - 21, 2], [18, fy - 19, 2]], Sack); }  // o saco nas costas; na provocação ele está no chão
    else S.ball(8, fy - 6, 7, 6.5, Sack, { cut: fy });
    S.tube([[18, fy - 8, 2.6], [17 - step, fy - 1.6 - step, 2.4]], Fur); S.tube([[24, fy - 8, 2.6], [25 + step, fy - 1.6 - (1 - step), 2.4]], Fur);  // as pernas finas
    S.ball(21, fy - 12 - hop, 7.6, 7.4, Fur);  // a pança
    S.ball(21, fy - 13 - hop, 7.8, 5, Red);  // o casaco
    S.tube([[15, fy - 9 - hop, 1.5], [21, fy - 8 - hop, 1.7], [27, fy - 9 - hop, 1.5]], Fluff);
    if (up) { S.tube([[15, fy - 15 - hop, 2.1], [9, fy - 20 - hop, 1.9], [7, fy - 25 - hop, 2.2]], Fur); S.tube([[27, fy - 15 - hop, 2.1], [33, fy - 20 - hop, 1.9], [35, fy - 25 - hop, 2.2]], Fur); }
    else { S.tube([[15, fy - 15, 2.1], [12, fy - 17, 1.9], [14, fy - 20, 2]], Fur); S.tube([[27, fy - 15, 2.1], [31, fy - 12, 1.9], [33, fy - 13 + step, 2]], Fur); }
    S.ball(22, fy - 22 - hop, 7.2, 6.4, Fur);  // a cabeça, larga embaixo
    S.tube([[15, fy - 20 - hop, 2.2], [29, fy - 20 - hop, 2.4]], Fur);
    S.tube([[17, fy - 28 - hop, 1.7], [28, fy - 27 - hop, 1.7]], Fluff);  // o gorro
    S.tube([[22, fy - 29 - hop, 4.6], [19, fy - 33 - hop, 3], [13, fy - 33 - hop + step, 1.6]], Red);
    S.ball(10.5, fy - 31 - hop + step, 2.4, 2.4, Fluff);
    S.render();
    const y = fy - 23 - hop;
    petPx(c, '#f8e05a', 19, y, 3, 3); petPx(c, '#f8e05a', 25, y, 3, 3); petPx(c, '#fff6b8', 19, y, 1, 1); petPx(c, '#fff6b8', 25, y, 1, 1);  // os olhos amarelos
    petPx(c, '#a11e22', 21, y + 1, 1, 2); petPx(c, '#a11e22', 25, y + 1, 1, 2);
    petPx(c, ink, 18, y - 2, 2); petPx(c, ink, 20, y - 1, 2); petPx(c, ink, 25, y - 1, 2); petPx(c, ink, 27, y - 2, 2);  // a sobrancelha de quem apronta
    petPx(c, ink, 18, y + 4); petPx(c, ink, 19, y + 5, 9); petPx(c, ink, 28, y + 4); petPx(c, ink, 29, y + 3);  // o sorriso torto
    for (const x of [20, 22, 24, 26]) petPx(c, '#fffbe0', x, y + 5);
    if (up) { petPx(c, '#e86a7a', 23, y + 6, 3, 2); petPx(c, '#b03a4a', 24, y + 6, 1, 1); }
    if (flash) { c.globalCompositeOperation = 'source-atop'; c.fillStyle = '#ffffff'; c.fillRect(0, 0, PET_THIEF.W, PET_THIEF.H); c.globalCompositeOperation = 'source-over'; }
  });
}
// -- o baú dele (o dono: "não faço a menor ideia se já encontrei e derrotei um ou não, precisa ficar um baú bem diferente dele"): a
//    cara do ladrão virou a arca, com o pelo, os olhos, o sorriso torto, o gorro e a fita vermelha. Aberto, a boca é a tampa
function petThiefChestArt(open = false) {
  return petRcSprite(`thief-bau-${open}`, 30, 32, S => {
    const c = S.c, fy = S.fy, ink = '#0e2410', up = open ? 6 : 0; S.shadow(13);
    const Fur = S.part(PET_THIEF.fur, { rough: .28 }), Red = S.part(PET_RC.red, { rough: .08 }), Fluff = S.part(PET_RC.cloud, { rough: .2 }), Gold = S.part(PET_RC.gold);
    S.box(3, fy - 9, 24, 9, 2, Fur);  // a caixa
    S.tube([[6, fy - 13 - up, 4.6], [24, fy - 13 - up, 4.6]], Fur);  // a tampa abaulada, que é a cabeça
    for (const x of [4.5, 25.5]) S.tube([[x, fy - 1.5, 1.6], [x, fy - 5, 1.4]], Gold);  // as quinas
    S.tube([[8, fy - 18 - up, 1.7], [22, fy - 18 - up, 1.7]], Fluff);  // o gorro
    S.tube([[15, fy - 20 - up, 4.2], [19, fy - 23 - up, 2.8], [24, fy - 22 - up, 1.5]], Red);
    S.ball(26, fy - 20 - up, 2.3, 2.3, Fluff);
    S.render();
    const y = fy - 14 - up;
    for (const x of [9, 18]) { petPx(c, ink, x - 1, y - 1, 5, 5); petPx(c, '#f8e05a', x, y, 3, 3); petPx(c, '#fff6b8', x, y); petPx(c, '#a11e22', x === 9 ? x + 2 : x, y + 1, 1, 2); }
    if (open) {  // a boca aberta, com o ouro aceso dentro
      petPx(c, ink, 3, fy - 13, 24, 6); petPx(c, '#c0801a', 4, fy - 10, 22, 3); petPx(c, '#ffd84a', 5, fy - 11, 20, 2); petPx(c, '#fff6b8', 9, fy - 11, 10, 1);
    } else {  // o sorriso torto é a fresta
      petPx(c, ink, 5, fy - 9, 20, 2); petPx(c, ink, 24, fy - 10, 2, 1); petPx(c, ink, 4, fy - 10, 1, 1);
    }
    for (let x = 6; x < 24; x += 3) petPx(c, '#fffbe0', x, open ? fy - 13 : fy - 9, 2, open ? 2 : 1);
    petPx(c, '#7a1a26', 13, fy - 6, 5, 6); petPx(c, '#d2433f', 14, fy - 6, 3, 6); petPx(c, '#e8b63c', 13, fy - 5, 5, 3); petPx(c, '#fff0a4', 14, fy - 5, 2, 1);  // a fita e o fecho
  });
}
function petThiefCount(c, x, y, n) {  // "×3" numa etiqueta vermelha, com os números de 3×5
  const D = { '×': ['...', 'x.x', '.x.', 'x.x', '...'], 0: ['xxx', 'x.x', 'x.x', 'x.x', 'xxx'], 1: ['.x.', 'xx.', '.x.', '.x.', 'xxx'], 2: ['xxx', '..x', 'xxx', 'x..', 'xxx'], 3: ['xxx', '..x', '.xx', '..x', 'xxx'], 4: ['x.x', 'x.x', 'xxx', '..x', '..x'],
    5: ['xxx', 'x..', 'xxx', '..x', 'xxx'], 6: ['xxx', 'x..', 'xxx', 'x.x', 'xxx'], 7: ['xxx', '..x', '..x', '.x.', '.x.'], 8: ['xxx', 'x.x', 'xxx', 'x.x', 'xxx'], 9: ['xxx', 'x.x', 'xxx', '..x', 'xxx'] };
  const s = [...`×${Math.min(99, n)}`], w = s.length * 4 + 1;
  petPx(c, '#2e0a14', x - 1, y - 1, w + 2, 9); petPx(c, '#c22a30', x, y, w, 7);
  s.forEach((ch, i) => D[ch].forEach((row, j) => [...row].forEach((v, k) => { if (v === 'x') petPx(c, '#ffffff', x + 1 + i * 4 + k, y + 1 + j); })));
}
function petThiefChest(c, x, y, n, t, open = false) {  // no chão do lugar: sempre aceso, com o pulinho e quantos sacos juntou
  const calm = calmMotion(), hop = !open && !calm && t % 2.4 < .25 ? 2 : 0;
  petHalo(c, x, y - 12, 24, '#ffd84a', .34 + (calm ? 0 : .1 * Math.sin(t * 3)), .8);
  petRcPut(c, petThiefChestArt(open), x, y - hop);
  if (open) return;
  for (let i = 0; i < 3; i++) { const k = calm ? 1 : Math.floor(t * 2 + i * 1.4) % 4; if (k < 3) petStar4(c, x + [-15, 14, -9][i], y - [22, 15, 4][i], 1 + k % 2, PET_LOOT_GLOW.lendario, k); }
  if (n > 1) petThiefCount(c, x + 5, y - 6 - hop, n);
}
function petThiefScene(c, W, D, m, road, time, tick, things) {
  if (time < m.keys[0][0]) return;
  const calm = calmMotion(), fell = m.fate === 'caiu', gone = time - m.end, safe = time < m.safe, H = PET_THIEF.H;
  const said = D.thief = D.thief || {};
  const say = (key, text) => { if (!said[key]) { said[key] = true; petBanner(text); } };
  if (gone > (fell ? 1.8 : 0)) return;
  const u = Math.min(petTrack(m, time), 100), [x0, y0, dir] = petAlong(road, u);
  const x = Math.round(Math.max(18, Math.min(W - 18, x0))), y = Math.round(Math.max(H + 6, y0));
  if (gone > 0) {  // pego: o saco estoura e os presentes voam
    say('fell', 'O ladrão foi pego! O saco é de vocês');
    things.push({ y: 997, draw: () => {
      const k = calm ? .6 : gone / 1.8;
      c.globalAlpha = Math.max(0, 1 - k * 1.6); petDisc(c, '#ffffff', x, y - 12, 6 + Math.round(k * 16), 4 + Math.round(k * 11)); c.globalAlpha = Math.min(1, 2.4 - k * 2.4);
      [PET_GIFT.chefao, PET_GIFT.covil, PET_GIFT.defesa, PET_GIFT.chefao, PET_GIFT.ruptura].forEach((P, i) => {
        const gx = Math.round(x + (i - 2) * 24 * Math.min(1, k * 1.5)), gy = Math.round(y - 4 - Math.sin(Math.min(1, k * 1.5) * Math.PI) * (30 - Math.abs(i - 2) * 6));
        petPx(c, P.K[0], gx - 4, gy - 7, 9, 8); petPx(c, P.K[2], gx - 3, gy - 6, 7, 6); petPx(c, P.K[4], gx - 3, gy - 6, 7, 1);
        petPx(c, P.R[1], gx, gy - 6, 1, 6); petPx(c, P.R[2], gx - 1, gy - 8, 3, 1);
      });
      for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283; petPx(c, i % 2 ? '#ffe27a' : '#ffffff', x + Math.cos(a) * (10 + k * 34), y - 12 + Math.sin(a) * (6 + k * 22), 1, 1); }
      c.globalAlpha = 1;
    } });
    return;
  }
  if (safe) say('in', 'O Ladrão de Presentes apareceu!'); else say('loose', 'Agora! Peguem o ladrão');
  const left = m.safe - time, blink = safe && left < 1.5 && !calm && tick % 2, taunt = safe && u >= 50;
  const cv = petThiefArt(taunt ? 2 + (calm ? 0 : (tick >> 1) % 2) : calm ? 0 : (tick >> 1) % 2, petHitFlash(D, m.id, time, .12));
  if (safe) things.push({ y: -1, draw: () => {  // o escuro em volta, que deixa só ele aceso
    c.globalAlpha = .38 * Math.min(1, (time - m.keys[0][0]) / .5, left / .5); c.fillStyle = '#0a0c24'; c.fillRect(0, 0, W, PET_H); c.globalAlpha = 1;
  } });
  things.push({ y: y + 2, draw: () => {
    if (safe) {  // o facho, a roda no chão
      for (let i = 0; i < 5; i++) { c.globalAlpha = .1; petPx(c, '#ffe9a0', x - 8 - i * 2, y - 70 + i * 4, 17 + i * 4, 70 - i * 4); }
      c.globalAlpha = .35; petDisc(c, '#ffe27a', x, y, 20, 5); c.globalAlpha = 1;
    } else { c.globalAlpha = .25; petDisc(c, '#000000', x, y, 9, 2); c.globalAlpha = 1; }
    c.save(); c.translate(x, 0); if (dir > 0 ? false : dir < 0) c.scale(-1, 1); c.drawImage(cv, -20, y - H + 1); c.restore();
    if (safe && !blink) {  // a bolha de ouro, com o brilho correndo
      const n = 44, r = calm ? 0 : tick;
      for (let i = 0; i < n; i++) { const a = i / n * 6.283, lit = (i + r * 2) % n < 6; petPx(c, lit ? '#ffffff' : i % 2 ? '#ffd84a' : '#f0a92c', x + Math.cos(a) * 23, y - 19 + Math.sin(a) * 23, lit || i % 2 ? 2 : 1, lit || i % 2 ? 2 : 1); }
      for (let i = 0; i < 5; i++) { const k = calm ? 4 : (tick + i * 5) % 14; petPx(c, '#fff4b0', x - 20 + i * 10, y - 2 - k * 3, 1, 2); }
    }
    if (!safe) for (let i = 0; i < m.hp; i++) {  // os acertos que faltam
      const hx = x - Math.round(m.hp * 2.5) + i * 5, on = i < m.hp - (D.hp.get(m.id) || 0);
      petPx(c, '#1d1f27', hx, y - H - 5, 5, 5); petPx(c, on ? '#e8433c' : '#4a4e58', hx + 1, y - H - 4, 3, 3); if (on) petPx(c, '#ffb0a0', hx + 1, y - H - 4);
    }
  } });
}

// -- a aura Flocos de Natal: seis flocos de seis pontas em órbita, em duas alturas, e o anel de neve no chão. Eles giram e
//    balançam, sem subir (os pontinhos que sobem são a marca da raridade)
const PET_FLAKE = [
  ['..w..', 'w.b.w', '.bwb.', 'w.b.w', '..w..'],
  ['.w.w.', '..b..', 'wbwbw', '..b..', '.w.w.'],
  ['.w.', 'wbw', '.w.'],
];
const PET_XMAS_VEIL = { flocos_natal(c, cx, foot, top, k, layer, r = 1) {
  const P = { w: '#ffffff', b: '#8fc4f4', o: '#3d6ea8' }, tall = foot - top;
  for (let i = 0; i < 22; i++) {  // o anel de neve no chão, com o brilho correndo
    const th = i / 22 * Math.PI * 2, sn = Math.sin(th);
    if ((sn < 0) !== (layer === 'back')) continue;
    const x = cx + Math.cos(th) * 11.5 * r, y = foot - 1 + sn * 3 * r;
    petHalf(c, '#7fb0de', x, y + .5, 1, .5); petHalf(c, (k + i * 3) % 11 < 2 ? '#ffffff' : '#dcecfb', x, y, 1, .5);
  }
  for (let i = 0; i < 6; i++) {
    const th = k * .07 * (i % 2 ? 1 : .8) + i / 6 * Math.PI * 2, sn = Math.sin(th);
    if ((sn < 0) !== (layer === 'back')) continue;
    const art = PET_FLAKE[sn < -.35 ? 2 : ((k >> 3) + i) % 2], x = cx + Math.cos(th) * 13 * r;
    const y = top + tall * (i % 2 ? .3 : .72) + sn * 3 + Math.sin(k / 5 + i * 2) * 1.2;
    for (const [dx, dy] of [[-.5, 0], [.5, 0], [0, -.5], [0, .5]]) petTrailDraw(c, art.map(q => q.replace(/[wb]/g, 'o')), P, x + dx, y + 1.5 + dy);  // o contorno: lê também na neve
    petTrailDraw(c, art, P, x, y + 1.5);
  }
} };  // o app.js junta às outras em `PET_VEIL_FX`

// -- o presente do primeiro Natal (24/12/2026, o dono: "vamos dá uma arma a escolha do jogador, coloque um ícone no mapa, com
//    contagem de tempo até o natal [...] ao abrir vai mostrar todos as opções dos itens de arma sem mostrar os bônus/ou debuff do
//    clima. Precisa ser um baú e interface toda decorada do natal"). O servidor diz tudo em `S.pet.natal.arm`; aqui ficam o baú
//    de presente, o pino e o aviso do mapa, o cartão de Eventos e o diálogo. A virada da hora sai de `opens_at` (`petXmasTick`)
const PET_XMAS_ARM = { view: null, pick: null, busy: false, seen: false, was: null, gift: null, t0: 0, timer: null };
const PET_XMAS_PAPER = { arcano: '#2b5599', golpe: '#a12a32', tanque: '#256a3a' };  // o papel de cada build na janela da arma
const PET_XMAS_AT = [.62, 39];  // no mapa do vale, na serra entre o Pico e o Vulcão
function petXmasArm() {  // o presente que esta conta ainda vê: só no próprio bichinho, e até o fim da semana
  const A = S.pet?.mine && S.pet.pet && !RO() && S.pet.natal?.arm;
  return A && Date.now() < Date.parse(A.ends_at) ? A : null;
}
const petXmasArmOpen = A => A.open || Date.now() >= Date.parse(A.opens_at);
function petXmasTimer(iso) {  // o relógio da Ruptura, com o número posto logo depois do desenho: o HTML não muda a cada segundo, e o `patch` não tira o foco de ninguém
  queueMicrotask(petRuptureClocks);
  return `<time class="num" datetime="${esc(iso)}" data-pet-rupture-clock></time>`;
}
function petXmasTick() {  // a contagem zerou com a tela aberta: o mapa e o diálogo passam a "abrir" sem recarregar a página
  const X = PET_XMAS_ARM, A = petXmasArm(), on = A && !A.taken ? petXmasArmOpen(A) : null, turned = X.was === false && on;
  X.was = on;
  if (!turned) return;
  if (X.view === 'espera' && petXmasDlgOn()) petXmasShow('fechado');
  loadPet(true);
}
function petXmasTrunk(open = false) {  // o baú de presente: a arca de tampa abaulada, embrulhada de vermelho, com a fita verde, as quinas de ouro, a neve em cima e o laço
  return petRcSprite(`natal-bau-${open}`, 34, 32, s => {
    const c = s.c, [ink, dark, mid, light, hi] = PET_GIFT.chefao.K, G = ['#14502e', '#2f9e5a', '#8fe0a0'], O = PET_GIFT.chefao.R, y0 = 18, fy = s.fy;
    s.shadow(15);
    petPx(c, ink, 2, y0 - 1, 30, fy - y0 + 2);  // o corpo
    petPx(c, mid, 3, y0, 28, fy - y0); petPx(c, light, 3, y0, 3, fy - y0); petPx(c, dark, 27, y0, 4, fy - y0); petPx(c, dark, 3, fy - 1, 28, 1);
    for (let y = y0 + 2; y < fy - 1; y += 4) for (let x = 6 + (y >> 2) % 2 * 3; x < 28; x += 6) petPx(c, '#ffe9dc', x, y);
    petPx(c, G[1], 14, y0, 6, fy - y0); petPx(c, G[2], 14, y0, 1, fy - y0); petPx(c, G[0], 19, y0, 1, fy - y0);
    for (const x of [3, 28]) { petPx(c, O[1], x, fy - 3, 3, 3); petPx(c, O[2], x, fy - 3, 2, 1); petPx(c, O[0], x, fy - 1, 3, 1); }
    if (open) {  // a tampa em pé atrás, a boca acesa e o papel de seda para fora
      petPx(c, ink, 3, 5, 28, 13); petPx(c, ink, 5, 4, 24, 1); petPx(c, dark, 4, 6, 26, 11); petPx(c, mid, 5, 5, 24, 2); petPx(c, G[0], 14, 5, 6, 12); petPx(c, '#ffffff', 5, 3, 24, 2); petPx(c, '#c9d9ea', 7, 5, 9, 1);
      petPx(c, ink, 2, 15, 30, 4); petPx(c, '#ffe08a', 4, 16, 26, 2); petPx(c, '#fff6d0', 9, 16, 16, 2);
      for (let x = 3; x < 31; x++) { const h = 1 + Math.floor(petRcHash(x >> 1, 7, 3) * 4); petPx(c, x % 3 ? '#ffffff' : '#c9d9ea', x, 19 - h, 1, h); }
      return;
    }
    [[6, 22], [4, 26], [3, 28], [2, 30], [2, 30], [2, 30], [2, 30], [2, 30], [2, 30]].forEach(([x, w], i) => {  // a tampa abaulada, clara em cima
      const y = 8 + i; petPx(c, ink, x, y, w, 1); if (i) { petPx(c, i < 3 ? hi : i < 6 ? light : mid, x + 1, y, w - 2, 1); petPx(c, dark, x + w - 4, y, 3, 1); petPx(c, G[1], 14, y, 6, 1); petPx(c, G[2], 14, y, 1, 1); petPx(c, G[0], 19, y, 1, 1); }
    });
    petPx(c, ink, 2, 17, 30, 1); petPx(c, O[1], 3, 16, 28, 1); petPx(c, O[2], 3, 16, 9, 1);
    petPx(c, '#ffffff', 7, 7, 20, 1); petPx(c, '#ffffff', 5, 8, 24, 2); petPx(c, '#ffffff', 4, 10, 4, 2); petPx(c, '#ffffff', 10, 10, 3, 1); petPx(c, '#ffffff', 21, 10, 4, 1); petPx(c, '#c9d9ea', 25, 10, 5, 1); petPx(c, '#c9d9ea', 5, 12, 2, 1);  // a neve em cima
    petPx(c, ink, 14, 15, 6, 6); petPx(c, O[1], 15, 16, 4, 4); petPx(c, O[2], 15, 16, 3, 1); petPx(c, ink, 16, 18, 2, 2);  // o fecho
    petBow(c, 16, 6, O, ink);
  });
}
const petXmasUrls = {};
function petXmasUrl(id, w, h, draw) {  // um desenho parado como imagem, pintado uma vez
  if (!petXmasUrls[id]) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d')); petXmasUrls[id] = cv.toDataURL(); }
  return petXmasUrls[id];
}
const petXmasTrunkImg = cls => `<img class="${cls}" src="${petXmasUrl('bau', 34, 32, c => c.drawImage(petXmasTrunk(), 0, 0))}" alt="" width="34" height="32">`;
const petXmasArmImg = key => petGearImg({ kind: 'arma', shape: 0, arm: { key }, colors: PET_ARMS[key].k });

// o pino no mapa do vale e a linha de aviso em cima dos dois mapas
function petXmasPin() {
  const A = petXmasArm();
  if (!A || A.taken) return '';
  const open = petXmasArmOpen(A);
  return `<button type="button" class="petpin petxpin${open ? ' open' : ''}" data-pet-xmas-arm style="${petPinAt(PET_XMAS_AT)}"
    aria-label="${esc(open ? 'Presente de Natal: abra e escolha uma arma' : `Presente de Natal, abre ${petRuptureDate(A.opens_at)}`)}">${petXmasTrunkImg('petxpinimg')}<b>${open ? 'Abra!' : petXmasTimer(A.opens_at)}</b></button>`;
}
function petXmasMapNotice() {
  const A = petXmasArm();
  if (!A || A.taken) return '';
  return `<button type="button" class="petmapalert petxalert" data-pet-xmas-arm>${petXmasTrunkImg('petxalertimg')}<span><b>Presente de Natal</b><small>${petXmasArmOpen(A) ? 'Abra e escolha a sua arma' : `Uma arma à sua escolha · abre em ${petXmasTimer(A.opens_at)}`}</small></span><span class="chev" aria-hidden="true">›</span></button>`;
}

// o palco: a noite de neve, as luzinhas e o baú, com a abertura (treme, o clarão, as doze saem em leque) e a arma ganha em cima
const PET_XMAS_OPEN = 2;  // quanto a abertura dura (s)
function petXmasStage(c, W, H, t, view, u) {
  const sky = ['#0c1534', '#101d44', '#162755', '#1e3468', '#2a477f'], gy = H - 13, x = W >> 1, calm = calmMotion();
  for (let y = 0; y < H; y++) petPx(c, sky[Math.min(4, Math.floor(y / gy * 5))], 0, y, W, 1);
  for (let i = 0; i < W / 5; i++) petPx(c, (i + (t >> 2)) % 7 ? '#8fa8d8' : '#ffffff', Math.floor(petRcHash(i, 3, 5) * W), 12 + Math.floor(petRcHash(i, 9, 5) * (gy - 26)));
  for (let i = 0; i * 13 < W + 13; i++) {  // os pinheiros com neve, mais altos nas beiras
    const px = i * 13 + Math.floor(petRcHash(i, 1, 8) * 5), h = 12 + Math.round(petRcHash(i, 2, 8) * 5 + Math.abs(px - x) / W * 22);
    for (let r = 0; r < h; r++) { const w = 1 + Math.floor((r % 6 + r * .45) * .62), y = gy + 2 - h + r; petPx(c, '#0f2c33', px - w, y, 2 * w + 1); petPx(c, r % 6 < 2 ? '#dcecfb' : '#1d4a48', px - w, y, Math.max(1, w)); }
  }
  petDisc(c, '#c3d8ee', x, H + 2, Math.round(W * .62), 15); petDisc(c, '#eef6ff', x, H + 4, Math.round(W * .6), 15);  // o chão de neve
  for (let i = 0; i < W; i++) {  // as luzinhas num fio, três barrigas
    const y = 3 + Math.round(Math.sin(i / W * Math.PI * 3) ** 2 * 5); petPx(c, '#07101f', i, y);
    if (i % 9 === 4) { const k = (i / 9 | 0) % 4, on = calm || (k + (t >> 3)) % 4 !== 0, col = ['#ff5a4a', '#ffd24a', '#5ad27a', '#6ab4ff'][k]; if (on) petHalo(c, i, y + 2, 6, col, .5, 1); c.globalAlpha = on ? 1 : .45; petPx(c, col, i - 1, y + 1, 2, 3); petPx(c, '#ffffff', i - 1, y + 1); c.globalAlpha = 1; }
  }
  const foot = H - 5, v = u - .55, open = view === 'escolha' || view === 'resultado' || (view === 'abrindo' && v >= 0);
  const dx = view === 'abrindo' && v < 0 && !calm ? Math.floor(u * 16) % 2 ? 1 : -1 : 0, hop = view === 'fechado' && !calm && t % 16 < 3 ? 1 : 0;
  if (view === 'fechado' || open) petHalo(c, x, foot - 16, 40, '#ffd24a', open ? .6 : .3, .8);
  petRcPut(c, petXmasTrunk(open), x + dx, foot - hop);
  if (view === 'abrindo' && v >= 0) {
    Object.keys(PET_ARMS).forEach((key, i) => {  // as doze em leque, uma atrás da outra
      const a = v - .05 * i; if (a < 0) return;
      const q = Math.min(1, a / .5), e = 1 - (1 - q) ** 2, ang = Math.PI * (1.04 - i / 11 * 1.08), rx = Math.min(W / 2 - 8, 74), ry = i % 2 ? 34 : 24;
      petArmIcon(c, key, x + Math.cos(ang) * rx * e - 6, foot - 18 - Math.sin(ang) * ry * e - 6);
    });
    if (v < .3) { c.globalAlpha = .85 * (1 - v / .3); petPx(c, '#fff6d0', 0, 0, W, H); c.globalAlpha = 1; }
  }
  if (view === 'resultado' && PET_XMAS_ARM.gift) {
    c.save(); c.globalCompositeOperation = 'lighter';
    for (let d = 0; d < 40; d++) { c.fillStyle = petRgba('#f6c64a', .3 * (1 - d / 40)); c.fillRect(x - 5 - (d >> 2), foot - 16 - d, 11 + (d >> 2) * 2, 1); }
    c.restore();
    const y = foot - 46 + (calm ? 0 : Math.round(Math.sin(t / 5)));
    petArmIcon(c, PET_XMAS_ARM.gift.arm.key, x - 12, y, 2);
    petStar4(c, x + 17, y + 4, 2 + (t >> 2) % 2, PET_LOOT_GLOW.lendario, t); petStar4(c, x - 17, y + 16, 2 + (t >> 3) % 2, PET_LOOT_GLOW.lendario, t + 1);
  }
  if (!calm) petXmasFall(c, W, t, H);
}
const petXmasDlgOn = () => $('#dlg').open && !!$('#petx');
function petXmasLoop() {  // o palco anda a 8 quadros por segundo enquanto o diálogo é dele
  const X = PET_XMAS_ARM;
  clearInterval(X.timer);
  const frame = () => {
    if (!petXmasDlgOn()) { clearInterval(X.timer); X.view = null; return; }
    const cv = $('#petx-stage'), box = cv.parentElement.clientWidth, z = box >= 560 ? 4 : 3, W = Math.ceil(box / z), H = z === 4 ? 66 : 64, now = performance.now();
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; cv.style.width = `${W * z}px`; cv.style.height = `${H * z}px`; }
    petXmasStage(cv.getContext('2d'), W, H, calmMotion() ? 0 : Math.floor(now / 125), X.view, (now - X.t0) / 1000);
    petRuptureClocks();
    if (X.view === 'abrindo' && now - X.t0 > PET_XMAS_OPEN * 1000) petXmasShow('escolha');
  };
  frame();
  X.timer = setInterval(frame, 125);
}
function petXmasCard(o) {  // uma arma para escolher: a janela de papel de presente na cor da build, a etiqueta com o ícone, e o que ela faz
  const id = `petx-${o.key}`;
  return `<label class="petxarm" style="--paper:${PET_XMAS_PAPER[o.build] || PET_XMAS_PAPER.golpe}">
    <span class="petxwin"><span class="petxtag">${petXmasArmImg(o.key)}</span><span class="petxname" id="${id}-n"><b>${esc(o.label)}</b><small>${esc(o.skill)}</small></span>
      <input type="radio" name="petxarm" value="${esc(o.key)}" aria-labelledby="${id}-n" aria-describedby="${id}-d"${PET_XMAS_ARM.pick === o.key ? ' checked' : ''}></span>
    <span class="petxbody" id="${id}-d"><span class="petxfrom"><i class="petxbuild">${esc(PET_BUILDS[o.build] || o.build)}</i> ${esc(o.boss_label)}</span>
      <span>${esc(o.text)}</span><b>${esc(o.value_text)}</b>
      <span class="petxmore"><q>${esc(o.lore)}</q><span>Recarga de ${petNum1(o.cd)} s.</span><span><b>Arena:</b> ${esc(o.fields.arena)}</span><span><b>Defesa:</b> ${esc(o.fields.defesa)}</span><span><b>Chefões:</b> ${esc(o.fields.chefoes)}</span></span></span></label>`;
}
function petXmasShow(view, error = '') {  // desenha o diálogo num dos estados: espera, fechado, abrindo, escolha, resultado
  const X = PET_XMAS_ARM, A = S.pet.natal?.arm, g = X.gift, first = !petXmasDlgOn(), moved = X.view !== view;
  X.view = view;
  if (view === 'escolha') X.seen = true;
  const bow = `<img class="petxbow" src="${petXmasUrl('laco', 13, 11, c => petBow(c, 6, 5, PET_GIFT.chefao.R, '#2e0a14'))}" alt="" width="39" height="33">`;
  const snow = petXmasUrl('beira', 48, 5, c => { for (let i = 0; i < 48; i++) { const h = 2 + Math.round(Math.sin(i / 48 * Math.PI * 4) + petRcHash(i >> 2, 5, 2) * 2); petPx(c, '#ffffff', i, 0, 1, h); petPx(c, '#b8d0ea', i, h - 1); } });
  const list = () => `<h3 id="petx-title" tabindex="-1">${view === 'escolha' ? 'Escolha a sua arma' : 'Espie as doze armas'}</h3>
    <p class="petxnote">O clima, o entalhe, a qualidade e o conjunto são surpresa: aparecem depois de abrir.</p>
    <div class="petxarms" role="radiogroup" aria-labelledby="petx-title">${(A?.options || []).map(petXmasCard).join('')}</div>`;
  const body = {
    espera: () => `<p class="petxcount"><small>Abre no Natal, em</small>${petXmasTimer(A.opens_at)}</p>
      <p class="petxlead">Uma arma lendária à sua escolha, de graça, para cada conta. Volte até ${esc(petRuptureDate(new Date(Date.parse(A.ends_at) - 6e4).toISOString()))}.</p>${list()}`,
    fechado: () => `<p class="petxlead"><b>Feliz Natal!</b> O seu presente chegou: dentro dele, doze armas, e uma é sua.</p>
      <div class="petxcta"><button type="button" class="btn" data-xmas-unwrap>Abrir o presente</button></div>`,
    abrindo: () => '<p class="petxlead" role="status">Abrindo…</p>',
    escolha: () => `${list()}<div class="petxfoot"><p id="petx-say" role="status"></p><button type="button" class="btn" data-xmas-take data-write>Quero esta</button><p class="petxerror" role="alert"></p></div>`,
    resultado: () => `<h3 id="petx-title" tabindex="-1">${esc(g.name)} é sua!</h3>
      <ul class="petshoplist petchestlist"><li class="petchestrow petcardrow prar prar-${petRarKey(g.rarity)}"><div class="petchestitem">${petGearImg(g)}<span class="petoptname"><b>${esc(g.name)}</b><small>${petRarChip(g.rarity, g.rarity_label)}</small></span></div>
        <div class="petchestfacts">${petGearDetails(g)}</div></li></ul>
      <p class="petxerror" role="alert">${esc(error)}</p>
      <div class="petxcta"><button type="button" class="btn ghost" data-xmas-chest>Ver no baú</button><button type="button" class="btn" data-xmas-wear data-write>Usar agora</button></div>`,
  }[view]();
  $('#dlgbody').innerHTML = `<div id="petx" class="petx" style="--petxsnow:url(${snow})"><button class="iconbtn close" type="button" data-close aria-label="Fechar">✕</button>
    <div class="petxstage${view === 'fechado' ? ' tap' : ''}"><canvas id="petx-stage" aria-hidden="true"></canvas></div>
    <div class="petxribbon">${bow}<h2>Presente de Natal</h2>${bow}</div><div class="petxpane">${body}</div></div>`;
  const root = $('#petx'), dlg = $('#dlg');
  root.addEventListener('click', petXmasClick);
  root.addEventListener('change', ev => { if (ev.target.name === 'petxarm') { X.pick = ev.target.value; petXmasFoot(); } });
  if (view === 'escolha') petXmasFoot(error);
  if (first) { dlg.className = 'dlg petxmasdlg'; if (!dlg.open) dlg.showModal(); }
  $('#dlgbody').scrollTop = 0;
  petXmasLoop();
  if (moved && !first) (root.querySelector('[data-xmas-unwrap]') || $('#petx-title'))?.focus({ preventScroll: true });  // o botão que se tocou sumiu: o foco segue para o que veio
}
function petXmasFoot(error = '') {  // o pé da escolha: quem está escolhida, o botão e o erro, sem redesenhar a lista
  const X = PET_XMAS_ARM, o = S.pet.natal?.arm?.options.find(q => q.key === X.pick), btn = $('#petx [data-xmas-take]');
  if (!btn) return;
  $('#petx-say').textContent = o ? o.label : 'Toque numa arma para ver mais';
  btn.disabled = !o || X.busy;
  $('#petx .petxerror').textContent = error;
}
async function petXmasClick(ev) {
  const X = PET_XMAS_ARM, hit = q => ev.target.closest(q);
  if (hit('[data-xmas-unwrap]') || (X.view === 'fechado' && hit('.petxstage'))) {
    X.t0 = performance.now();
    petXmasShow(calmMotion() ? 'escolha' : 'abrindo');
  } else if (hit('[data-xmas-chest]')) { petChest('arma', X.gift.id);
  } else if (hit('[data-xmas-take], [data-xmas-wear]') && !X.busy) {
    const wear = !!hit('[data-xmas-wear]'), o = S.pet.natal?.arm?.options.find(q => q.key === X.pick), btn = hit('button');
    if (!wear && !o) return;
    X.busy = btn.disabled = true;  // antes da pergunta: o toque duplo não abre duas
    let error = '';
    try {
      if (!wear && !await ask(`Ficar com esta arma: ${o.label}?`, { text: 'É uma arma por conta, e a escolha não volta.', ok: 'Quero esta', cancel: 'Voltar' })) return;
      S.pet = await api('/api/pet/act', json(wear ? { action: 'vestir', arg: String(X.gift.id) } : { action: 'presente_natal', arg: o.key }));
      petSay(S.pet.result);
      if (!wear) X.gift = S.pet.result.gift;
      renderPet();
      if (petXmasDlgOn()) wear ? $('#dlg').close() : petXmasShow('resultado');
    } catch (e) { error = e.message; } finally {
      X.busy = false;
      if (btn.isConnected) { btn.disabled = false; $('#petx .petxerror').textContent = error; }
    }
  }
}
function petXmasGift() {  // abre o diálogo no estado de agora
  const A = petXmasArm(), X = PET_XMAS_ARM;
  if (!A || A.taken) return;
  X.gift = null;
  petXmasShow(!petXmasArmOpen(A) ? 'espera' : X.seen ? 'escolha' : 'fechado');
}

// -- o cartão na aba Eventos: até quando vai e os presentes, cada um com o seu botão
function petXmasArmRow() {
  const A = petXmasArm();
  if (!A) return '';
  const open = petXmasArmOpen(A), sub = A.taken ? 'você já escolheu a sua arma' : open ? 'uma arma à sua escolha' : `uma arma à sua escolha · abre em ${petXmasTimer(A.opens_at)}`;
  return `<li>${petXmasTrunkImg('petxrowimg')}<span class="petoptname"><b>Presente de Natal</b><small>${sub}</small></span>${A.taken ? '<button type="button" class="btn ghost" data-pet-chest="arma">Ver no baú</button>'
    : `<button type="button" class="btn${open ? '' : ' ghost'}" data-pet-xmas-arm>${open ? 'Abrir' : 'Espiar'}</button>`}</li>`;
}
function petThiefRow(T) {  // quantos você já pegou, e onde tem baú dele para abrir
  if (!T || T.caught == null) return '';
  const at = Object.entries(S.pet?.chests || {}).filter(([, q]) => q.thief).map(([k]) => (S.pet?.pet?.places || []).find(x => x.key === k)?.label || k);
  return `<li><img class="petxrowimg" src="${petXmasUrl('ladrao', 30, 32, c => c.drawImage(petThiefChestArt(), 0, 0))}" alt="" width="30" height="32"><span class="petoptname"><b>${T.caught ? `Você já pegou o ladrão ${nint(T.caught)} ${T.caught > 1 ? 'vezes' : 'vez'}` : 'Você ainda não pegou o ladrão'}</b>
    <small>${esc(at.length ? `baú dele para abrir: ${petAnd(at)}` : `ele passa uma vez a cada ${T.every_min} minutos em cada lugar da defesa`)}</small></span></li>`;
}
function petXmasHtml(N, p) {
  if (!N) return '';
  const g = N.gift, worn = p.sprite.veil === g.key, last = new Date(Date.parse(N.ends_at) - 1000).toLocaleDateString('pt-BR', { weekday: 'long', day: '2-digit', month: '2-digit' });
  const arm = petXmasArm(), main = arm && !arm.taken && petXmasArmOpen(arm);  // com a arma para abrir, a ação principal é ela
  const act = !g.owned ? `<button type="button" class="btn${main ? ' ghost' : ''}" data-pet-act="estilo" data-arg="resgatar:${esc(g.key)}" data-write>Resgatar grátis</button>`
    : worn ? '<button type="button" class="btn ghost" data-pet-act="estilo" data-arg="tirar:aura" data-write>Tirar</button>'
    : `<button type="button" class="btn ghost" data-pet-act="estilo" data-arg="usar:${esc(g.key)}" data-write>Usar</button>`;
  return `<section class="panel tradegroup petpane petxmas"><div class="blockhead"><h3>${esc(N.label)}</h3>${infoBtn(`Na semana do dia 25 de dezembro, todo ano, neva em todos os lugares e os baús viram presentes. O tempo de cada lugar e os prêmios de sempre não mudam. O Ladrão de Presentes aparece entre as ondas da defesa, uma vez a cada ${N.thief.every_min} minutos em cada lugar, em hora sorteada: ninguém o acerta nos primeiros ${N.thief.safe} segundos, e depois ele cai em ${N.thief.hits} acertos, de qualquer força. Quem está no lugar ganha o saco: três comidas raras e um açaí ou um remédio. A aura fica com a sua conta depois do evento.`, 'Como funciona a Semana do Natal')}</div>
    <p class="kvnote">Até ${esc(last)}, neva em todos os lugares e os baús viram presentes. O Ladrão de Presentes anda solto na defesa: pegue o saco dele e ganhe comida rara, açaí ou remédio. O baú verde no chão é dele.</p>
    <ul class="petshoplist">${petXmasArmRow()}<li>${petVeilImg(g.key)}<span class="petoptname"><b>${esc(g.label)}</b><small>${g.owned ? worn ? 'em uso' : 'é seu' : 'aura do ateliê, um presente por conta'}</small></span>${act}</li>${petThiefRow(N.thief)}</ul></section>`;
}
