// A Semana do Natal (24/12/2026, o pedido do dono; as datas e o presente estão em petnatal.py): a neve em todos os lugares, os
// baús com cara de presente e o cartão do evento. É só desenho: o tempo sorteado de cada lugar e os prêmios são os de sempre.
// A neve assentada se pinta uma vez, por cima da arte de cada lugar; só os flocos mexem a cada quadro.
const petXmas = () => !!S.pet?.natal && Date.now() < Date.parse(S.pet.natal.ends_at);

// -- a neve assentada: pega a luz da própria pintura. O que é claro (o alto da copa, o telhado, o chão) embranquece, a
//    sombra fica, e a água, a lava e o fogo continuam à vista. As manchas saem de um ruído largo, para o chão não virar uma
//    folha branca. `cell` é quantos pixels da arte cabem num pixel da cena; `amount`, o quanto cobre;
//    `hot`, o lugar de lava, onde todo laranja fica como está (nos outros, laranja é areia e telhado, que a neve cobre)
function petSnowOver(c, x0, y0, w, h, cell = 1, amount = 1, hot = false) {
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
function petSnowSheet(source, rects, cell, amount, hot) {  // uma cópia da folha de arte com a neve nos recortes pedidos (sem `rects`, nela toda)
  const cv = document.createElement('canvas'), c = cv.getContext('2d', { willReadFrequently: true });
  cv.width = source.width; cv.height = source.height; c.drawImage(source, 0, 0);
  for (const [x, y, w, h] of rects || [[0, 0, cv.width, cv.height]]) petSnowOver(c, x, y, w, h, cell, amount, hot);
  return cv;
}
function petSnowBundle(plan, atlas, key) {  // o pacote de um lugar: o terreno, as copas e as coisas. A luz, a correnteza e a máscara do chão ficam de fora
  const ids = new Set(plan.layers.map(p => p.file));
  for (const a of Object.values(plan.assets)) if (a.role !== 'glow') for (const p of a.parts) ids.add(p.file);
  return petSnowSheet(atlas, [...ids].map(id => plan.rects[id]), plan.size[0] / 188, 1, key === 'vulcao');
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
//    covil, vinho e nácar na Reunião, roxo e prata na Ruptura e azul e branco na defesa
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

// -- o cartão na aba Eventos: até quando vai e o presente, com o botão de resgatar
function petXmasHtml(N, p) {
  if (!N) return '';
  const g = N.gift, worn = p.sprite.veil === g.key, last = new Date(Date.parse(N.ends_at) - 1000).toLocaleDateString('pt-BR', { weekday: 'long', day: '2-digit', month: '2-digit' });
  const act = !g.owned ? `<button type="button" class="btn" data-pet-act="estilo" data-arg="resgatar:${esc(g.key)}" data-write>Resgatar grátis</button>`
    : worn ? '<button type="button" class="btn ghost" data-pet-act="estilo" data-arg="tirar:aura" data-write>Tirar</button>'
    : `<button type="button" class="btn ghost" data-pet-act="estilo" data-arg="usar:${esc(g.key)}" data-write>Usar</button>`;
  return `<section class="panel tradegroup petpane petxmas"><div class="blockhead"><h3>${esc(N.label)}</h3>${infoBtn('Na semana do dia 25 de dezembro, todo ano, neva em todos os lugares e os baús viram presentes. É só enfeite: o tempo de cada lugar e os prêmios são os de sempre. A aura fica com a sua conta depois do evento.', 'Como funciona a Semana do Natal')}</div>
    <p class="kvnote">Até ${esc(last)}, neva em todos os lugares e os baús viram presentes.</p>
    <ul class="petshoplist"><li>${petVeilImg(g.key)}<span class="petoptname"><b>${esc(g.label)}</b><small>${g.owned ? worn ? 'em uso' : 'é seu' : 'aura do ateliê, um presente por conta'}</small></span>${act}</li></ul></section>`;
}
