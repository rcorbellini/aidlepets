// As salas da expedição. Cada sala é uma pintura (docs/cenas/expedicao/, scripts/pacotes_pintados.py), mais larga que a cena:
// a peça dela fica no meio, e a variante da sala só desloca o enquadramento. O que passa na frente de quem anda vem recortado,
// com a linha do pé. A água corre em fileiras, e a folha da frente balança, como nos jogos de 16 bits.
const petRooms = (() => {
  const { rooms, bits } = PET_PACKS.salas, sheets = new Map();

  function sheet(url) {  // o atlas chega na primeira vez que alguém olha a sala
    if (sheets.has(url)) return sheets.get(url);
    const im = new Image();
    sheets.set(url, null);
    im.src = url;
    im.decode().then(() => { sheets.set(url, im); if (petTripOn()) petFrame(); }).catch(() => setTimeout(() => sheets.delete(url), 30000));
    return null;
  }
  // Uma peça do atlas: [x, y, largura, altura, e o canto dela na pintura]. A pintura tem dois pixels por unidade da cena.
  const part = (c, im, [sx, sy, w, h, x, y], x0) => c.drawImage(im, sx, sy, w, h, x / 2 - x0, y / 2, w / 2, h / 2);
  function rows(c, im, [sx, sy, w, h, x, y], x0, lean) {  // em fileiras de dois pixels, cada uma com o seu desvio (em pixels da pintura)
    for (let j = 0; j < h; j += 2) { const n = Math.min(2, h - j); c.drawImage(im, sx, sy + j, w, n, (x + lean(y + j)) / 2 - x0, (y + j) / 2, w / 2, n / 2); }
  }
  const swell = t => y => Math.round((.7 + y / 160) * (Math.sin(y * .31 + t * .4) + .5 * Math.sin(y * .13 - t * .23)));  // a água: um pixel lá longe, dois aqui perto
  const breeze = (t, foot, x) => y => Math.round(Math.max(0, foot - y) / 46 * Math.sin(t * .22 + x * .05 + y * .03));  // a folha: o pé fica parado

  function build(type, W, x0) {  // a sala no enquadramento pedido. Sem a pintura ainda, só o chão e a trilha, na cor dela
    const P = rooms[type], im = P && sheet(P.atlas), ink = P?.ground || ['#8a9a72', '#a08a72'];
    if (!im) return { ink, props: [], layers: [], lights: [], floor: c => { petPx(c, ink[0], 0, 0, W, PET_TRIP_H); petPx(c, ink[1], 0, 65, W, 15); } };
    return {
      ink, lights: P.lights.map(([x, y]) => [x / 2 - x0, y / 2]),
      props: P.things.map(([kind, x, y]) => ({ kind, x: x / 2 - x0, y: y / 2, r: .5 })),  // as coisas pintadas em que ele mexe quando está à toa
      floor(c, t) {
        part(c, im, [...P.base, 0, 0], x0);
        if (t) for (const w of P.water) rows(c, im, w, x0, swell(t));
        for (const s of P.streams) part(c, im, [...s.frames[Math.floor(t / s.every) % s.frames.length], ...s.at], x0);
      },
      layers: P.front.filter(p => p[7] !== 'ripas').map(p => {
        const [, , , , x, , foot, as] = p, cv = petTripCanvas(W, PET_TRIP_H);
        part(cv.getContext('2d'), im, p, x0);  // em unidades da cena, só para medir o quanto ela cobre dele
        return { y: foot / 2, cv, solid: as === 'oco', draw: (c, t) => as === 'folha' && t ? rows(c, im, p, x0, breeze(t, foot, x)) : part(c, im, p, x0) };
      }),
      // uma peça comprida em ripas, cada uma com a sua altura: as tábuas da ponte cedem onde ele pisa
      planks(c, wide, sink) {
        for (const [sx, sy, w, h, x, y, , as] of P.front) if (as === 'ripas')
          for (let j = 0; j < w; j += wide) { const n = Math.min(wide, w - j); c.drawImage(im, sx + j, sy, n, h, (x + j) / 2 - x0, y / 2 + sink((x + j + n / 2) / 2 - x0), n / 2, h / 2); }
      },
    };
  }
  function bit(c, name, x, y) {  // uma peça solta, presa pelo ponto de apoio dela
    const im = sheet(bits.atlas), r = bits.rects[name];
    if (im && r) c.drawImage(im, r[0], r[1], r[2], r[3], x + r[4] / 2, y + r[5] / 2, r[2] / 2, r[3] / 2);
  }
  function ready(type) {  // pede a pintura e diz se ela já chegou
    const loose = sheet(bits.atlas);
    return (!rooms[type] || !!sheet(rooms[type].atlas)) && !!loose;
  }
  return { build, bit, ready };
})();
