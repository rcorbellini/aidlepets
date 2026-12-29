// O esqueleto dos bichinhos. Cada idade de cada espécie é uma pintura só, no pixel das cenas (dois por unidade), com ossos por
// cima: a página dobra a pele em volta deles e refaz a linha de fora em cada quadro. Assim uma pintura rende todos os
// movimentos, e o pixel continua inteiro. Aqui mora a conta; as poses estão em petmoves.js e a cara, em petfaces.js.
const petBonesAt = (S = 1) => {  // `S`: quantos pixels a folha tem por pixel da cena. A cena usa 1; a ficha, que mostra o bichinho grande, usa 2
  const UP = 4;  // cada pixel da pintura vira 4 × 4 antes de dobrar (o da fina, 2 × 2): a beira girada sai lisa, sem pixel quebrado
  const PX = 100, PY = 138, W = 200 * S, H = 168 * S;  // o lugar do pé, na medida da cena, e a folha de trabalho
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;
  const canvas = (w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };
  const LUM = c => ((c & 255) * 77 + (c >> 8 & 255) * 150 + (c >> 16 & 255) * 29) >> 8;  // a cor na ordem da memória do canvas (ABGR)
  const hex = h => { const n = parseInt(h.replace('#', ''), 16); return (255 << 24 | (n & 255) << 16 | (n >> 8 & 255) << 8 | n >> 16) >>> 0; };
  const shade = (c, k) => (255 << 24 | clamp((c >> 16 & 255) * k, 0, 255) << 16 | clamp((c >> 8 & 255) * k, 0, 255) << 8 | clamp((c & 255) * k, 0, 255)) >>> 0;
  const blend = (c, d, k) => (255 << 24 | mix(c >> 16 & 255, d >> 16 & 255, k) << 16 | mix(c >> 8 & 255, d >> 8 & 255, k) << 8 | mix(c & 255, d & 255, k)) >>> 0;

  function epx(w, h, px) {  // dobra o tamanho sem inventar cor: a diagonal em degrau vira diagonal lisa (Scale2x)
    const out = new Uint32Array(w * h * 4), at = (x, y) => x < 0 || y < 0 || x >= w || y >= h ? 0 : px[y * w + x];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const p = px[y * w + x], a = at(x, y - 1), b = at(x + 1, y), c = at(x - 1, y), d = at(x, y + 1), i = y * 4 * w + x * 2;
      out[i] = c === a && c !== d && a !== b ? a : p;
      out[i + 1] = a === b && a !== c && b !== d ? b : p;
      out[i + w * 2] = d === c && d !== b && c !== a ? c : p;
      out[i + w * 2 + 1] = b === d && b !== a && d !== c ? d : p;
    }
    return out;
  }

  // Uma pele: os grãos da pintura, cada um com o osso dele, o vizinho e quanto acompanha cada um. `layers` são as camadas
  // { ink, one, two, k, z } na grade da pintura: a de trás (o que a peça da frente esconde) e a da frente. A peça solta (a asa da
  // forma rara) traz o tamanho dela, `size`, e o lugar dela no corpo, a matriz `put`. `dense` são os pixels da camada por pixel da cena.
  let room = 0, bins;  // a mesa de montar, uma só para todos: cada pele leva dela a cópia do tamanho certo
  function skin(across, down, layers) {
    const whole = [across, down], most = layers.reduce((sum, { size: [w, h] = whole, dense = 1 }) => sum + w * h * (UP / dense) ** 2, 0);
    if (most > room) bins = [Float32Array, Float32Array, Uint32Array, Uint8Array, Uint8Array, Float32Array, Float32Array].map(Kind => new Kind(room = most));
    const [X, Y, INK, ONE, TWO, K, Z] = bins;
    let m = 0;
    for (const { ink, one, two, k, z, size: [w, h] = whole, put, dense = 1 } of layers) {
      const up = UP / dense, once = epx(w, h, ink), big = up === 2 ? once : epx(w * 2, h * 2, once), n = w * up;
      for (let y = 0; y < h * up; y++) for (let x = 0; x < n; x++) {
        const c = big[y * n + x], i = (y / up | 0) * w + (x / up | 0);
        if (!(c >>> 24)) continue;
        let at = i;
        if (!(ink[i] >>> 24)) {  // o pixel que o alisamento encheu fora da pintura usa os ossos do vizinho
          const dx = x % up < up / 2 ? -1 : 1, dy = y % up < up / 2 ? -w : w;
          at = ink[i + dx] >>> 24 ? i + dx : ink[i + dy] >>> 24 ? i + dy : -1;
          if (at < 0) continue;
        }
        const a = one[at], b = two ? two[at] : 255;
        let share = 1;
        if (b !== 255) {  // o peso no meio do caminho entre quatro pixels: a dobra sai lisa
          const u = (x + .5) / up - .5, v = (y + .5) / up - .5, x0 = Math.floor(u), y0 = Math.floor(v);
          let sum = 0, all = 0;
          for (let q = 0; q < 4; q++) {
            const cx = x0 + (q & 1), cy = y0 + (q >> 1);
            if (cx < 0 || cy < 0 || cx >= w || cy >= h) continue;
            const j = cy * w + cx;
            if (!(ink[j] >>> 24)) continue;
            const part = one[j] === a ? (two[j] === b ? k[j] / 255 : two[j] === 255 ? 1 : -1) : one[j] === b ? (two[j] === a ? 1 - k[j] / 255 : 0) : -1;
            if (part < 0) continue;
            const f = (q & 1 ? u - x0 : 1 - u + x0) * (q >> 1 ? v - y0 : 1 - v + y0);
            sum += part * f; all += f;
          }
          share = all ? sum / all : k[at] / 255;
        }
        const u = (x + .5) / up / dense, v = (y + .5) / up / dense;
        X[m] = put ? put[0] * u + put[2] * v + put[4] : u; Y[m] = put ? put[1] * u + put[3] * v + put[5] : v;
        INK[m] = c; ONE[m] = a; TWO[m] = b === 255 ? a : b; K[m] = share; Z[m++] = z ? z[at] : 0;
      }
    }
    return { n: m, x: X.slice(0, m), y: Y.slice(0, m), ink: INK.slice(0, m), one: ONE.slice(0, m), two: TWO.slice(0, m), k: K.slice(0, m), z: Z.slice(0, m) };
  }

  // -- a conta dos ossos: cada um gira em volta da junta e leva os filhos junto. A matriz é [a, b, c, d, e, f], como no canvas
  const mul = (m, n) => [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]];
  const apply = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
  function turn(px, py, { rot = 0, dx = 0, dy = 0, sx = 1, sy = 1 } = {}, axis = 0) {  // gira, estica (no rumo de `axis`) e anda em volta de (px, py)
    const c = Math.cos(rot), s = Math.sin(rot), u = Math.cos(axis), v = Math.sin(axis);
    const m = mul([c, s, -s, c, 0, 0], [u * u * sx + v * v * sy, u * v * (sx - sy), u * v * (sx - sy), v * v * sx + u * u * sy, 0, 0]);
    return [m[0], m[1], m[2], m[3], px + dx - m[0] * px - m[2] * py, py + dy - m[1] * px - m[3] * py];
  }
  // `bones` vem de pai para filho: { name, from (o número do pai, -1 é o corpo todo), a, b }. `pose` traz por osso { rot, dx, dy, sx, sy }
  // ou, para a pata que pisa, `to`: o lugar da sola (com `flat`, no chão). A pata gira e estica até lá. Com `alone`, só ele estica: quem vem depois
  // vai com a ponta dele, do tamanho de sempre (a cabeça da serpente no bote).
  // `bed` é o chão de quem caiu: { floor, limp (de cada osso mole, a grossura) }. A cauda, a orelha e o laço que passariam dele deitam em cima.
  function solve(bones, pose, foot, bed) {
    const out = [], rest = [], root = pose.root || {}, mid = root.about || foot;
    const base = mul(turn(foot[0], foot[1], { dx: root.dx, dy: root.dy, sx: root.sx, sy: root.sy }), turn(mid[0], mid[1], { rot: root.rot }));
    for (const b of bones) {
      const up = b.from < 0 ? base : rest[b.from] || out[b.from], p = pose[b.name];
      if (!p) { out.push(up); continue; }
      if (p.to) {
        const [jx, jy] = apply(up, b.a[0], b.a[1]), len = Math.hypot(b.b[0] - b.a[0], b.b[1] - b.a[1]) || 1, axis = Math.atan2(b.b[1] - b.a[1], b.b[0] - b.a[0]);
        if (p.flat && jy > p.to[1] + 1) { out.push([0, 0, 0, 0, jx, p.to[1] - 2]); continue; }  // o corpo deitou por cima dela: a pata some embaixo dele, em vez de virar do avesso
        const far = Math.hypot(p.to[0] - jx, p.to[1] - jy), k = clamp(far / len, .2, 1.35);
        out.push(mul([1, 0, 0, 1, jx - b.a[0], jy - b.a[1]], turn(b.a[0], b.a[1], { rot: Math.atan2(p.to[1] - jy, p.to[0] - jx) - axis, sx: k, sy: p.sy }, axis)));
      } else out.push(mul(up, turn(b.a[0], b.a[1], p, Math.atan2(b.b[1] - b.a[1], b.b[0] - b.a[0]))));
      const thick = bed?.limp[out.length - 1];
      if (thick) {
        const m = out.at(-1), [x0, y0] = apply(m, b.a[0], b.a[1]), [x1, y1] = apply(m, b.b[0], b.b[1]), rest = bed.floor - thick;
        if (y1 > rest) { const sin = clamp((rest - y0) / (Math.hypot(x1 - x0, y1 - y0) || 1), -1, 1), to = x1 < x0 ? Math.PI - Math.asin(sin) : Math.asin(sin); out[out.length - 1] = mul(turn(x0, y0, { rot: to - Math.atan2(y1 - y0, x1 - x0) }), m); }
      }
      if (p.alone && (p.sx !== 1 || p.sy)) {
        const m = mul(up, turn(b.a[0], b.a[1], { rot: p.rot })), [x, y] = apply(out[out.length - 1], b.b[0], b.b[1]), [x0, y0] = apply(m, b.b[0], b.b[1]);
        rest[out.length - 1] = [m[0], m[1], m[2], m[3], m[4] + x - x0, m[5] + y - y0];
      }
    }
    return out;
  }

  const deep = new Float32Array(W * H), off = new Float32Array(W * H), own = new Uint8Array(W * H), tint = new Float32Array(W * H * 4);
  let spot = new Int32Array(0);
  // Põe cada grão no lugar novo. Em cada pixel fica a peça que está na frente, com a cor do grão dela mais perto da média dos que caíram
  // ali. Pegar um grão qualquer fazia a linha fina entrar num pixel e faltar no outro. Ficar com a média inventava uma cor no meio do
  // caminho, e o rosto saía esfumaçado (o dono, 29/12/2026).
  function splat(G, list, ox, oy, front) {
    const out = new Uint32Array(W * H), M = new Float32Array(list.length * 6);
    list.forEach((m, i) => M.set(m, i * 6));
    deep.fill(-1e9); off.fill(9); own.fill(0); tint.fill(0);
    if (spot.length < G.n) spot = new Int32Array(G.n);
    for (let i = 0; i < G.n; i++) {
      const x = G.x[i], y = G.y[i], a = G.one[i] * 6, b = G.two[i] * 6, k = G.k[i];
      let u = M[a] * x + M[a + 2] * y + M[a + 4], v = M[a + 1] * x + M[a + 3] * y + M[a + 5];
      if (k < 1) { const q = 1 - k; u = u * k + (M[b] * x + M[b + 2] * y + M[b + 4]) * q; v = v * k + (M[b + 1] * x + M[b + 3] * y + M[b + 5]) * q; }
      u = (u + ox) * S; v = (v + oy) * S;
      const c = Math.floor(u), r = Math.floor(v);
      spot[i] = -1;
      if (c < 0 || r < 0 || c >= W || r >= H) continue;
      const at = r * W + c, d = G.z[i] + (front ? front[G.one[i]] || 0 : 0), e = Math.max(Math.abs(u - c - .5), Math.abs(v - r - .5));
      spot[i] = at;
      if (d > deep[at] || (d === deep[at] && e < off[at])) { out[at] = G.ink[i]; deep[at] = d; off[at] = e; own[at] = G.one[i] + 1; }
    }
    for (let i = 0; i < G.n; i++) {
      const at = spot[i];
      if (at < 0 || own[at] !== G.one[i] + 1 || G.z[i] + (front ? front[G.one[i]] || 0 : 0) < deep[at]) continue;
      const c = G.ink[i], j = at * 4;
      tint[j] += c & 255; tint[j + 1] += c >> 8 & 255; tint[j + 2] += c >> 16 & 255; tint[j + 3]++;
    }
    for (let i = 0, j = 0; i < W * H; i++, j += 4) { const n = tint[j + 3]; if (n > 1) { tint[j] /= n; tint[j + 1] /= n; tint[j + 2] /= n; off[i] = 1e9; } else off[i] = 0; }
    for (let i = 0; i < G.n; i++) {
      const at = spot[i];
      if (at < 0 || off[at] < 30) continue;  // já tem um grão quase igual à média
      const c = G.ink[i], j = at * 4, r = (c & 255) - tint[j], g = (c >> 8 & 255) - tint[j + 1], b = (c >> 16 & 255) - tint[j + 2], e = r * r + g * g + b * b;
      if (e < off[at] && own[at] === G.one[i] + 1 && G.z[i] + (front ? front[G.one[i]] || 0 : 0) >= deep[at]) { off[at] = e; out[at] = c; }
    }
    return out;
  }
  function mend(out) {  // fecha o furo de um pixel e tira o pixel que ficou sozinho
    const fix = [];
    for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
      const i = y * W + x, l = out[i - 1], r = out[i + 1], u = out[i - W], d = out[i + W];
      if (!out[i]) { if ((l && r && (u || d)) || (u && d && (l || r))) fix.push(i, l || r); }
      else if (!l && !r && !u && !d) fix.push(i, 0);
    }
    for (let j = 0; j < fix.length; j += 2) { out[fix[j]] = fix[j + 1]; if (fix[j + 1] && !own[fix[j]]) own[fix[j]] = own[fix[j] - 1] || own[fix[j] + 1]; }
    return out;
  }
  // Onde uma peça passa na frente de outra, a de trás escurece um tom na beira: o braço não some em cima da barriga.
  function fold(out, z, limb) {
    const dark = [];
    for (let i = W; i < W * (H - 1); i++) {
      const a = own[i];
      if (!a) continue;
      for (const j of [i - 1, i + 1, i - W, i + W]) {
        const b = own[j];
        if (b && b !== a && limb[b - 1] && z[b - 1] > z[a - 1] + .3 && LUM(out[i]) > 70 && LUM(out[j]) > 62) { dark.push(i); break; }
      }
    }
    for (const i of dark) out[i] = shade(out[i], .62);
    return out;
  }
  // A linha de fora, de um pixel e sempre fechada: na sombra, a cor escura do corpo; no lado da luz, um tom entre ela e a
  // pele que ela contorna. Linha que some e volta vira uma beira pontilhada, e o bichinho parece serrilhado.
  function line(out, ink) {
    const add = [];
    for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
      const i = y * W + x;
      if (out[i]) continue;
      const r = out[i + 1], d = out[i + W], l = out[i - 1], u = out[i - W];
      if (r || d || l || u) add.push(i, l || u ? ink : blend(shade(r || d, .5), ink, .4));  // quem tem o corpo embaixo ou à direita está do lado da luz
    }
    for (let j = 0; j < add.length; j += 2) out[add[j]] = add[j + 1];
    return out;
  }
  function soft(out, k = .4) {  // o canto de fora de cada degrau ganha a cor da linha, meio transparente: a curva sai lisa em qualquer chão
    const add = [];
    for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
      const i = y * W + x;
      if (out[i]) continue;
      const a = out[i - 1] || out[i + 1], b = out[i - W] || out[i + W];
      if (a && b) add.push(i, (blend(a, b, .5) & 0xffffff | Math.round(255 * k) << 24) >>> 0);
    }
    for (let j = 0; j < add.length; j += 2) out[add[j]] = add[j + 1];
    return out;
  }
  function ring(out, ink) {  // um fio a mais por fora (o ouro do campeão, a força que junta)
    const add = [];
    for (let i = W; i < W * (H - 1); i++) if (!out[i] && (out[i - 1] || out[i + 1] || out[i - W] || out[i + W])) add.push(i);
    for (const i of add) out[i] = ink;
    return out;
  }
  return { H, LUM, PX, PY, S, UP, W, apply, blend, canvas, clamp, epx, fold, hex, line, mend, mix, mul, own, ring, shade, skin, soft, solve, splat, turn };
};
const petBones = petBonesAt(), petBonesFine = petBonesAt(2);
