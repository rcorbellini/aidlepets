// O mapa (a aba Lugares): o vale e a fronteira, pintados na mesma mão dos lugares (docs/cenas/mapas/ e
// scripts/pacotes_pintados.py). Aqui mora o desenho: a pintura, o que se mexe nela, o tempo de cada lugar, a névoa dos que
// não abriram, o chefão de evento e a rota da expedição. Os lugares são botões por cima (`petPinsHtml`): o toque escolhe, e
// o cartão embaixo (`petMapCardHtml`) diz o que tem lá e leva ele.
const PET_MAP_W = 162, PET_MAP_H = 144;  // o mapa em unidades; a pintura tem dois pixels em cada uma
const petMapSpots = spots => Object.fromEntries(Object.entries(spots).map(([key, [x, y]]) => [key, [x / 324, y / 2]]));
// O chão de cada lugar, em pixels da pintura: quem está lá fica de pé nele, o anel do chefão abre em volta e o nome vem logo embaixo.
const PET_MAP = petMapSpots({
  ruinas: [53, 71], pico: [143, 75], vulcao: [276, 88], trilha: [20, 113], arena: [112, 131], campo: [219, 135], gruta: [288, 181], bosque: [36, 188],
  rancho: [103, 197], praca: [185, 194], forte: [247, 222], pedreira: [62, 241], feira: [132, 255], praia: [200, 257], ilha: [294, 264],
});
const PET_MAP2 = petMapSpots({ geleira: [62, 114], cidadela: [240, 74], pantano: [56, 208], dunas: [254, 187], abismo: [170, 262] });
const petMapAt = (key, W) => [Math.round(PET_MAP[key][0] * W), PET_MAP[key][1]];
const petPinAt = ([x, y]) => `left:${(x * 100).toFixed(2)}%;top:min(${(y / PET_MAP_H * 100).toFixed(2)}%, calc(100% - 31px))`;  // no mapa pequeno, a placa de baixo sobe para caber
// Onde fica o desenho do tempo, ao lado de cada lugar e longe dos nomes. E o miolo de cada lugar da fronteira, para a névoa.
const PET_MAP_SKY_AT = {
  rancho: [131, 176], praca: [213, 183], campo: [247, 108], vulcao: [312, 74], praia: [229, 250], bosque: [66, 152], pico: [169, 62], gruta: [312, 163],
  pedreira: [97, 214], forte: [287, 226], arena: [150, 110], feira: [103, 232], geleira: [108, 100], cidadela: [222, 40], pantano: [100, 170], dunas: [302, 176], abismo: [226, 232],
};
const PET_MAP_FOG = { geleira: [62, 92, 52, 26], cidadela: [248, 60, 56, 36], pantano: [56, 178, 54, 42], dunas: [258, 158, 44, 32], abismo: [170, 246, 58, 30] };

const petMap = (() => {
  const art = {};
  function sheet(view) {  // o atlas do mapa à vista. No Natal, o terreno ganha a neve; o mar, a lava e as luzes seguem à vista
    const a = art[view] ||= {}, M = PET_PACKS.mapas[view];
    if (!a.atlas) {
      if (a.loading) return null;
      a.loading = true;
      const im = new Image();
      im.src = M.atlas;
      im.decode().then(() => { a.atlas = im; petMapDraw(); }).catch(() => setTimeout(() => { a.loading = false; }, 30000));
      return null;
    }
    if (a.snow !== petXmas()) { a.snow = petXmas(); a.pic = a.snow ? petSnowSheet(a.atlas, [M.rects.base], 2, 1, view === 'vale', .5) : a.atlas; }
    return a;
  }
  const dot = (c, ink, x, y, w = 1, h = 1) => { c.fillStyle = ink; c.fillRect(Math.round(x), Math.round(y), w, h); };

  // O tempo de cada lugar: um desenho miúdo com contorno, que se lê em cima de qualquer chão. Cada quadro é pintado uma vez.
  const CLOUD = ['....www....', '..wwwwwww..', '.wwwwwwwwww', 'wwwwwwwwwww', 'mwwwwwwwwmm', '.mmmmmmmmm.'];
  const icons = new Map();
  function cloud(c, x, y, light = '#ffffff', deep = '#c4c2dc') { CLOUD.forEach((row, j) => [...row].forEach((k, i) => { if (k !== '.') dot(c, k === 'w' ? light : deep, x + i, y + j); })); }
  function sun(c, x, y, f, [ink, lit, deep]) {
    for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) if (i * i + j * j < 12) dot(c, i + j < -2 ? lit : i + j > 3 ? deep : ink, x + i, y + j);
    for (const [i, j] of f % 4 < 2 ? [[0, -5], [0, 5], [-5, 0], [5, 0]] : [[-4, -4], [4, -4], [-4, 4], [4, 4]]) dot(c, ink, x + i, y + j);
  }
  const SKY = {
    sol(c, f) { sun(c, 9, 8, f, ['#ffd45a', '#fff6c4', '#f0a03a']); },
    nublado(c, f) { cloud(c, 3 + (f >> 2) % 2, 4); },
    chuva(c, f) { cloud(c, 3, 2, '#dfe3f2', '#9aa2c4'); for (let i = 0; i < 4; i++) dot(c, '#7cc4f4', 4 + i * 3 - (f + i) % 4 / 2, 9 + (f + i * 2) % 4, 1, 2); },
    tempestade(c, f) { cloud(c, 3, 2, '#8f8cab', '#5d5a7c'); if (f % 8 < 5) for (const [x, y, w] of [[9, 8, 2], [8, 9, 2], [7, 10, 4], [8, 11, 2], [7, 12, 2]]) dot(c, f % 8 < 2 ? '#fffbe0' : '#ffd84a', x, y, w); },
    neve(c, f) { cloud(c, 3, 2, '#ffffff', '#b8c4e4'); for (let i = 0; i < 4; i++) dot(c, '#ffffff', 4 + i * 3 + (f + i) % 2, 9 + (f + i * 3) % 5); },
    nevoa(c, f) { for (let j = 0; j < 3; j++) dot(c, j % 2 ? '#c4c2dc' : '#eceaf6', 3 + ((f >> 1) + j * 2) % 4, 4 + j * 3, 10, 1); },
    calor(c, f) { sun(c, 9, 6, f, ['#ff9a4a', '#ffe08a', '#e0603a']); for (let i = 0; i < 9; i++) dot(c, '#ffb45a', 5 + i, 13 + ((i + f) % 4 < 2 ? 0 : 1)); },
    vento(c, f) { for (let j = 0; j < 3; j++) { const x = 2 + (f + j * 3) % 5; dot(c, '#f4f6ff', x, 4 + j * 3, 9 - j, 1); dot(c, '#f4f6ff', x + 9 - j, 3 + j * 3); dot(c, '#f4f6ff', x + 8 - j, 2 + j * 3); } },
  };
  function icon(key, f) {
    const id = `${key}:${f}`;
    if (!icons.has(id)) {
      const cv = document.createElement('canvas'), c = cv.getContext('2d', { willReadFrequently: true });
      cv.width = 19; cv.height = 17;
      SKY[key](c, f);
      const img = c.getImageData(0, 0, 19, 17), a = new Uint8Array(19 * 17);
      for (let i = 0; i < a.length; i++) a[i] = img.data[i * 4 + 3] > 0;
      for (let y = 0; y < 17; y++) for (let x = 0; x < 19; x++) {
        const i = y * 19 + x;
        if (!a[i] && ((x && a[i - 1]) || (x < 18 && a[i + 1]) || a[i - 19] || a[i + 19])) img.data.set([38, 30, 62, 235], i * 4);
      }
      c.putImageData(img, 0, 0);
      icons.set(id, cv);
    }
    return icons.get(id);
  }

  function puffs(c, x, y, t, n, span, ink) {
    c.fillStyle = ink;
    for (let i = 0; i < n; i++) {
      const age = (t + i * span / n | 0) % span, size = 2 + Math.floor(6 * age / span);
      c.globalAlpha = .55 * (1 - age / span);
      c.fillRect(Math.round(x + age * .35 + 2 * Math.sin((t + i * 9) / 7) - size / 2), Math.round(y - age * .7), size, Math.ceil(size * .7));
    }
    c.globalAlpha = 1;
  }
  function life(c, M, view, t) {  // o que anda por cima da pintura, na grade dela
    for (const [i, [x, y]] of M.marks.smoke.entries()) puffs(c, x, y, t + i * 13, view === 'vale' && i === 1 ? 9 : 5, i === 1 ? 44 : 30, i === 1 ? '#6a5a72' : '#eeeaf6');
    for (const [i, [x0, y0]] of (M.marks.birds || []).entries()) for (let n = 0; n < 2; n++) {  // as aves rondam o céu
      const a = t / 34 + i * 2 + n * .35, x = x0 + 34 * Math.sin(a) + n * 7, y = y0 + 5 * Math.sin(a * 2.1) + n * 4, up = [2, 1, 0, 1][(t + n) % 4];
      for (const s of [-1, 1]) { dot(c, '#4a4268', x + s, y); dot(c, '#4a4268', x + 2 * s, y - (up > 0)); dot(c, '#4a4268', x + 3 * s, y - up); }
    }
    for (const [i, [x0, y0]] of (M.marks.swim || []).entries()) {  // um peixe salta e o anel abre onde ele cai
      const k = (t + i * 71) % 132, u = k / 11;
      if (u <= 1) { const x = x0 + 16 * u, y = y0 - 9 * Math.sin(Math.PI * u); dot(c, '#2b2a4c', x - 3, y - 1, 7, 3); dot(c, '#c9d8ec', x - 2, y - 1, 5, 1); dot(c, '#8fa6cc', x - 2, y, 5, 1); dot(c, '#2b2a4c', x - 5, y + (u < .5 ? 1 : -2), 2, 2); }
      for (const [at, x] of [[0, x0], [11, x0 + 16]]) { const age = k - at; if (age >= 0 && age < 12) { c.globalAlpha = .8 * (1 - age / 12); for (let a = 0; a < 16; a++) dot(c, '#eef8ff', x + (2 + age * .7) * Math.cos(a * Math.PI / 8), y0 + 2 + (1 + age * .28) * Math.sin(a * Math.PI / 8)); c.globalAlpha = 1; } }
    }
    for (const [i, [x, y]] of (M.marks.stars || []).entries()) { const k = (t + i * 23) % 70; if (k < 6) { const r = [0, 1, 2, 2, 1, 0][k]; dot(c, '#fff', x - r, y, 2 * r + 1, 1); dot(c, '#fff', x, y - r, 1, 2 * r + 1); } }
    if (view === 'fronteira' && t % 64 < 4) for (const [x, y, w, h] of [[214, 84, 2, 6], [211, 89, 5, 2], [210, 90, 2, 7], [207, 96, 5, 2], [206, 97, 2, 8]]) dot(c, t % 64 < 2 ? '#fffbe0' : '#ffd84a', x, y, w, h);  // o raio da Cidadela
  }
  const banks = {};
  function bank(key) {  // o banco de névoa de um lugar: faixas compridas de nuvem, de cima para baixo, cada uma pintada uma vez
    if (banks[key]) return banks[key];
    const [x, y, rx, ry] = PET_MAP_FOG[key], n = Math.round(ry / 4.5), out = [];
    for (let i = 0; i < n; i++) {
      const u = 2 * (i + .5) / n - 1, half = Math.round(rx * (.62 + .46 * Math.sqrt(1 - u * u)) - (i % 2) * 7), w = 2 * half + 8, cv = document.createElement('canvas'), c = cv.getContext('2d');
      cv.width = w; cv.height = 24;
      const lumps = Array.from({ length: 5 }, (_, k) => [w * (.16 + .17 * k) + (i * 11 + k * 7) % 9 - 4, 13 - (k * 5 + i * 3) % 4 - (k % 4 ? 2 : 0), 8 + (k * 7 + i * 5) % 7]);
      for (const [ink, dy, less] of [['#7f779f', 1, 0], ['#a79fc6', 0, 1], ['#c6bfde', -2, 4], ['#ded9ee', -4, 7]]) {
        petDisc(c, ink, w >> 1, 16 + dy, half - less * 2, 6 - (less >> 1));
        for (const [lx, ly, r] of lumps) petDisc(c, ink, Math.round(lx - less / 3), Math.round(ly + dy), Math.max(1, r - less), Math.max(1, Math.round((r - less) * .55)));
      }
      out.push([cv, x - (w >> 1) + (i % 2 ? 5 : -5), Math.round(y + u * ry) - 14]);
    }
    return banks[key] = out;
  }
  function fog(c, key, t) {  // a névoa nos lugares que não abriram: as faixas passam devagar, uma para cada lado, e deixam só o vulto
    c.globalAlpha = .5;
    for (const [i, [cv, x, y]] of bank(key).entries()) c.drawImage(cv, x + Math.round(5 * Math.sin(t / 34 + i * 2.1)), y);
    c.globalAlpha = 1;
  }
  function lamps(c, M, t, boost) {  // as janelas, as tochas, a lava, os cristais e o portal
    c.save(); c.globalCompositeOperation = 'lighter';
    for (const [i, [x, y, ink, r]] of M.lights.entries()) {
      const flick = calmMotion() ? 1 : .84 + .16 * Math.sin(t / 3 + i * 2.7);
      for (const [k, a] of [[1, .07], [.66, .09], [.36, .14]]) { c.globalAlpha = a * boost * flick; petDisc(c, ink, x, y, Math.round(r * k), Math.max(1, Math.round(r * k * .8))); }
    }
    c.restore();
  }
  return { sheet, icon, life, fog, lamps, has: key => !!SKY[key] };
})();

function petMapDraw() {  // um quadro do mapa: a pintura, o que se mexe nela, a noite e, por cima, o que é do jogo
  const cv = $('#pet-map'), p = S.pet?.pet;
  if (!cv || !p) return;
  const box = Math.min(cv.closest('.petmapbox')?.clientWidth || 324, 648), view = petMapView(p), W = PET_MAP_W, H = PET_MAP_H, M = PET_PACKS.mapas[view];
  const k = Math.max(1, Math.min(4, Math.ceil(box * (window.devicePixelRatio || 1) / 324)));  // a pintura num número inteiro de vezes; a página só encolhe até a largura da caixa
  if (cv.width !== 324 * k) { cv.width = 324 * k; cv.height = 288 * k; }
  cv.style.width = `${box}px`; cv.style.height = `${Math.round(box * H / W)}px`;
  const c = cv.getContext('2d'), calm = calmMotion(), t = calm ? 0 : PET.tick, a = petMap.sheet(view), set = view === 'fronteira' ? PET_MAP2 : PET_MAP, night = petNight();
  c.imageSmoothingEnabled = false;
  c.setTransform(k, 0, 0, k, 0, 0);
  if (!a) { c.fillStyle = '#5f7f6c'; c.fillRect(0, 0, 324, 288); }
  else {
    const put = (pic, [sx, sy, w, h], x, y) => c.drawImage(pic, sx, sy, w, h, x, y, w, h);
    put(a.pic, M.rects.base, 0, 0);
    for (const s of M.streams) put(a.atlas, M.rects[s.frames[Math.floor(t / s.every) % s.frames.length]], ...s.at);
    if (view === 'vale') { c.globalAlpha = .1; for (let i = 0; i < 2; i++) petDisc(c, '#241d4a', Math.round((t * .7 + i * 214) % 430 - 53), 128 + i * 62, 46, 13); c.globalAlpha = 1; }  // a sombra das nuvens
    if (!calm) petMap.life(c, M, view, t);
  }
  for (const x of p.places) if (x.locked && set[x.key] && PET_MAP_FOG[x.key]) petMap.fog(c, x.key, t);
  c.setTransform(2 * k, 0, 0, 2 * k, 0, 0);
  petRuptureMapFx(c, W, p, t, set);
  if (petXmas() && !calm) petXmasFall(c, W, t, H);
  if (night) { c.globalCompositeOperation = 'multiply'; petPx(c, '#6c74bc', 0, 0, W, H); c.globalCompositeOperation = 'source-over'; }  // a noite puxa tudo para o azul, sem lavar o escuro
  c.setTransform(k, 0, 0, k, 0, 0);
  petMap.lamps(c, M, t, night ? 1.6 : .55);
  for (const x of p.places) {
    if (set[x.key] && !x.locked && x.weather && petMap.has(x.weather.key)) { const [ix, iy] = PET_MAP_SKY_AT[x.key]; c.drawImage(petMap.icon(x.weather.key, (t >> 1) % 8), ix - 9, iy - 8); }  // o tempo, ao lado do lugar
  }
  c.setTransform(2 * k, 0, 0, 2 * k, 0, 0);
  petMapBossRings(c, W, p, t, set);  // o chefão de evento e os chamados: o anel pulsando (a miniatura vem no pino)
  if (view === 'fronteira') return;
  for (const away of [...(p.trip ? [p.trip] : []), ...petExs(p)]) {  // a rota de cada expedição, de onde ele saiu (o morador, do rancho) até lá
    if (!PET_MAP[away.to]) continue;
    const [ax, ay] = petMapAt(away === p.trip ? p.scene.place : 'rancho', W), [bx, by] = petMapAt(away.to, W), n = Math.max(Math.abs(bx - ax), Math.abs(by - ay), 1);
    for (let i = 4; i <= n - 3; i++) {  // o tracejado que anda para o destino, com a sombra embaixo: lê no mapa cheio, mesmo com três viagens
      if (((i - t) % 6 + 6) % 6 >= 3) continue;
      const x = ax + Math.round((bx - ax) * i / n), y = ay + Math.round((by - ay) * i / n);
      petPx(c, '#2a1a08', x, y + 1, 1, 1); petPx(c, '#ffe066', x, y, 1, 1);
    }
  }
}
