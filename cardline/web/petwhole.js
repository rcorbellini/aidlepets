// A pintura inteira do bichinho, com os mesmos ossos e os mesmos movimentos. Na ficha e na página de entrada ela vem no tamanho em que foi feita
// (o dono, 29/12/2026: "se o desenho original já sai em qualidade alta pq não usa ele na ficha?"). Na cena, em meia medida: quatro pixels por
// unidade, o dobro do chão ("Vamos de opcao 2"). Cada osso leva o pedaço dele, numa malha que a placa de vídeo dobra. O petRig diz a pose.
const petWhole = (() => {
  const { LUM, apply, blend, canvas, clamp, hex, shade } = petBones;
  const FULL = 8, HALF = 4, UNDER = 4;  // pixels da pintura por pixel da cena, na ficha e na própria cena; quanto cada peça continua por baixo da que está na frente dela
  const SLICE = 7, line = new Map();  // na cena, os bichinhos esperam em fila e são montados aos poucos, em fatias de milissegundos: a Praça cheia não pode engasgar
  const sheets = new Map(), painted = new Map();
  const css = c => `rgb(${c & 255},${c >> 8 & 255},${c >> 16 & 255})`;

  // -- a placa de vídeo: uma tela só, que desenha para todos
  let gl = null, off = false, prog, size, veil, spots, order, edge, tint, step, page, sheetOf, wideOf = [0, 0];
  function start() {
    if (gl && !gl.isContextLost()) return gl;
    if (off) return null;
    const cv = canvas(16, 16);
    gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false });
    if (!gl) { off = true; return null; }
    painted.clear();  // o que estava na placa se foi com ela
    const make = (kind, text) => { const s = gl.createShader(kind); gl.shaderSource(s, text); gl.compileShader(s); return s; };
    prog = gl.createProgram();
    gl.attachShader(prog, make(gl.VERTEX_SHADER, '#version 300 es\nin vec4 at; uniform vec2 size; out vec2 uv; void main() { uv = at.zw; gl_Position = vec4(at.x / size.x * 2. - 1., 1. - at.y / size.y * 2., 0., 1.); }'));
    gl.attachShader(prog, make(gl.FRAGMENT_SHADER, '#version 300 es\nprecision mediump float; in vec2 uv; uniform sampler2D art; uniform float veil; out vec4 ink; void main() { ink = texture(art, uv, -.4); ink.rgb = mix(ink.rgb, vec3(ink.a), veil); }'));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { off = true; gl = null; return null; }
    // A segunda passada, só na cena: a beira da silhueta pronta ganha a linha de fora, também onde o golpe ou o sono descobriu a pele
    edge = gl.createProgram();
    gl.attachShader(edge, make(gl.VERTEX_SHADER, '#version 300 es\nvoid main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }'));
    gl.attachShader(edge, make(gl.FRAGMENT_SHADER, '#version 300 es\nprecision mediump float; uniform sampler2D art; uniform vec3 tint; uniform ivec2 size; out vec4 ink; float at(ivec2 p) { return any(lessThan(p, ivec2(0))) || any(greaterThanEqual(p, size)) ? 0. : texelFetch(art, p, 0).a; } void main() { ivec2 p = ivec2(gl_FragCoord.xy); ink = texelFetch(art, p, 0); float low = min(min(at(p + ivec2(1, 0)), at(p - ivec2(1, 0))), min(at(p + ivec2(0, 1)), at(p - ivec2(0, 1)))); ink.rgb = mix(ink.rgb, min(ink.rgb, tint * ink.a), .92 * (1. - smoothstep(.15, .6, low))); }'));
    gl.linkProgram(edge);
    if (!gl.getProgramParameter(edge, gl.LINK_STATUS)) { off = true; gl = null; return null; }
    tint = gl.getUniformLocation(edge, 'tint'); step = gl.getUniformLocation(edge, 'size');
    page = gl.createFramebuffer(); sheetOf = gl.createTexture(); wideOf = [0, 0];
    gl.useProgram(prog);
    size = gl.getUniformLocation(prog, 'size'); veil = gl.getUniformLocation(prog, 'veil');
    spots = gl.createBuffer(); order = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, spots); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, order);
    const at = gl.getAttribLocation(prog, 'at');
    gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 4, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    return gl;
  }
  function texture(cv) {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }

  // -- a pintura: a pele sem os olhos em cima, os olhos embaixo; ao lado, de que osso é cada pixel
  function fetched(name, files, open, part = 1) {  // `part`: a parte da medida inteira que se lê  // o que já chegou, ou nada enquanto não chega
    let entry = sheets.get(name);
    if (entry && !(entry.failed && performance.now() > entry.retry)) return entry.art || null;
    sheets.set(name, entry = {});
    const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
    const read = (im, n) => { const w = im.width * part, h = im.height * part, cv = canvas(w, h), c = cv.getContext('2d', { willReadFrequently: true }); c.imageSmoothingEnabled = !n;  /* o mapa dos ossos não se mistura: a média de dois ossos seria um terceiro */ c.imageSmoothingQuality = 'high'; c.drawImage(im, 0, 0, w, h); return new Uint32Array(c.getImageData(0, 0, w, h).data.buffer); };
    Promise.all(files.map(load)).then(all => {
      entry.art = open(all.map(read));
      if (!entry.art) { entry.failed = true; entry.retry = Infinity; }
      else api.wake?.();
      if (sheets.size > 16) sheets.delete(sheets.keys().next().value);
    }).catch(() => { entry.failed = true; entry.retry = performance.now() + 5000; });
    return null;
  }
  function sheet(model, stage, Z = FULL) {
    const F = PET_MODELS[model].idades[stage];
    if (!F?.pintura || !start()) return null;
    return fetched(`${model}/${stage}/${Z}`, [F.pintura, F.partes], ([all, map]) => {
      const n = F.w * Z * F.h * Z;
      if (map.some(c => (c & 255) !== (c >> 8 & 255) || (c & 255) > F.ossos.length)) return null;  // o navegador que altera os pixels fica com a pele da cena
      return { one: Uint8Array.from(map, c => (c & 255) - 1), ink: all.slice(0, n), eyes: all.slice(n) };
    }, Z / FULL);
  }

  // -- o que é só dele, desenhado na própria pele: as marcas que na cena são de poucos pixels aqui são um traço
  function mark(c, kit, tone) {  // `tone(x, y)`: a cor da pele ali. Tudo na medida da cena
    const { F, look, scars, brows, cheeks, fang, pin, bones, knot } = kit;
    const stroke = (color, wide, path) => { c.strokeStyle = color; c.lineWidth = wide; c.lineCap = c.lineJoin = 'round'; c.beginPath(); path(); c.stroke(); };
    c.globalCompositeOperation = 'source-atop';
    (cheeks || []).forEach((at, n) => {
      if (!at) return;
      const x = at[0] + (n ? 1.5 : 2), y = at[1] + 1, r = n ? 2.3 : 3.1, g = c.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(240,120,138,.75)'); g.addColorStop(.6, 'rgba(240,120,138,.45)'); g.addColorStop(1, 'rgba(240,120,138,0)');
      c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2);
    });
    // um risco de ponta fina: gordo no meio, como uma pincelada
    const slash = (color, [x0, y0], [cx, cy], [x1, y1], fat) => {
      const l = Math.hypot(x1 - x0, y1 - y0) || 1, u = -(y1 - y0) / l * fat, v = (x1 - x0) / l * fat;
      c.fillStyle = color; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(cx + u, cy + v, x1, y1); c.quadraticCurveTo(cx - u, cy - v, x0, y0); c.fill();
    };
    for (const [rows, [x, y]] of scars || []) {
      const n = rows.length, down = rows[0].endsWith('s'), skin = tone(x + n / 2, y + n / 2), light = LUM(skin) <= 160, a = [x + (down ? n + .3 : -.3), y - .3], b = [x + (down ? -.3 : n + .3), y + n + .3], mid = [x + n * (down ? .62 : .38), y + n * .62];
      slash(css(shade(skin, .55)), a, mid, b, 1.15); slash(light ? '#f9dccb' : '#c8566c', a, mid, b, .7);
    }
    (brows || []).forEach((at, n) => {
      if (!at) return;
      const [x, y] = at, dark = LUM(tone(x + 2, y + 1)) > 172, [a, mid, b] = n ? [[x - .2, y + .6], [x + 2.4, y - .6], [x + 4, y + 1.8]] : [[x, y + 2], [x + 2.2, y - .9], [x + 6.2, y + .8]];
      slash('rgba(42,22,32,.5)', a, mid, b, 1.15); slash(dark ? '#8f95aa' : '#eceef6', a, mid, b, .78);
    });
    if (fang) {
      const [x, y] = fang;
      c.beginPath(); c.moveTo(x - .25, y - .1); c.lineTo(x + 1.25, y - .1); c.quadraticCurveTo(x + 1.1, y + 1.3, x + .5, y + 2.1); c.quadraticCurveTo(x - .1, y + 1.3, x - .25, y - .1);
      c.fillStyle = '#fffdf6'; c.fill(); c.strokeStyle = 'rgba(74,34,40,.8)'; c.lineWidth = .2; c.stroke();
    }
    c.globalCompositeOperation = 'source-over';
    const disc = (x, y, r, [dark, mid, light]) => {
      const g = c.createRadialGradient(x - r * .35, y - r * .4, r * .1, x, y, r);
      g.addColorStop(0, light); g.addColorStop(.45, mid); g.addColorStop(1, dark);
      c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = g; c.fill(); c.strokeStyle = '#3a1c10'; c.lineWidth = .3; c.stroke();
      c.beginPath(); c.ellipse(x - r * .32, y - r * .42, r * .3, r * .17, -.6, 0, 7); c.fillStyle = 'rgba(255,255,255,.85)'; c.fill();
    };
    if (knot >= 0 && look.marks?.medal) { const [x, y] = bones[knot].a; disc(x, y + 3.6, 2.5, kit.medal); c.beginPath(); c.arc(x, y + 3.6, 1.55, 0, 7); c.strokeStyle = kit.medal[0]; c.lineWidth = .28; c.stroke(); }
    else if (knot >= 0 && look.stage === 'veterano') disc(pin[0], pin[1], 1.7, ['#8a5210', '#e8b030', '#fff4b0']);
  }
  function lava(c, kit) {  // o magma: os veios da cena, no mesmo lugar, como um risco aceso
    const { age, cracked, F } = kit, { w } = F, hot = new Set(['#ff6a1f', '#ffd76a'].map(hex)), on = i => hot.has(cracked[i]) && age.front[i] >>> 24;
    const ways = [];
    for (let i = 0; i < cracked.length; i++) if (on(i)) {
      if (on(i + 1)) ways.push([i, i + 1]);
      if (on(i + w)) ways.push([i, i + w]);
      if (on(i + w + 1) && !on(i + 1) && !on(i + w)) ways.push([i, i + w + 1]);
      if (on(i + w - 1) && !on(i - 1) && !on(i + w)) ways.push([i, i + w - 1]);
    }
    const root = new Map(), find = i => { while (root.has(i)) i = root.get(i); return i; }, trail = ways.filter(([i, j]) => { const a = find(i), b = find(j); if (a !== b) root.set(a, b); return a !== b; });  // sem volta fechada: dois veios juntos viravam uma escada
    const spot = i => [i % w + .5 + Math.sin(i * 12.9) * .3, (i / w | 0) + .5 + Math.sin(i * 7.3) * .3];  // um pouco fora da grade: rachadura não anda em quadradinho
    for (const [color, wide] of [['rgba(48,12,6,.85)', 1.25], ['#ff6a1f', .72], ['#ffe08a', .26]]) {
      c.strokeStyle = color; c.lineWidth = wide; c.lineCap = c.lineJoin = 'round'; c.beginPath();
      for (const [i, j] of trail) { c.moveTo(...spot(i)); c.lineTo(...spot(j)); }
      c.stroke();
    }
  }

  // -- o recorte: cada osso com o pedaço dele, e a malha que o dobra
  function* build(kit, Z) {  // cada `yield` é um ponto em que a fila pode parar e continuar depois
    const { F, age, bones, look } = kit, art = sheet(look.model, kit.stage, Z);
    const spec = kit.rare && PET_PACKS.raros.pecas[look.rare], extra = spec && fetched(`${look.rare}/${Z}`, [spec.pintura], ([ink]) => ink, Z / FULL);  // a peça da forma rara, também inteira
    if (!art || (spec && !extra)) return null;
    const { w, h } = F, W = w * Z, H = h * Z, first = kit.first;
    const wide = bones.slice(0, first).map(b => ({ ...b, a: b.a.map(v => v * Z), b: b.b.map(v => v * Z) }));
    const inked = kit.dress({ F: { ...F, w: W, h: H, olhos: F.olhos.map(o => o.map(v => v * Z)) }, grey: age.grey }, look, wide, art.ink, art.one, 0);
    const cloth = new Set(bones.map((b, i) => /^(scarf|knot)/.test(b.name) ? i : -1));
    for (let i = 0; i < inked.length; i++) { if (kit.cracked && !cloth.has(art.one[i])) inked[i] = shade(inked[i], .74); inked[i] = (inked[i] & 0xffffff | art.ink[i] & 0xff000000) >>> 0; }
    yield;
    const skin = canvas(W, H), c = skin.getContext('2d', { willReadFrequently: true });
    c.putImageData(new ImageData(new Uint8ClampedArray(inked.buffer), W, H), 0, 0);
    c.scale(Z, Z);
    if (kit.cracked) { c.globalCompositeOperation = 'source-atop'; lava(c, kit); c.globalCompositeOperation = 'source-over'; }
    mark(c, kit, (x, y) => inked[clamp(Math.floor(y * Z), 0, H - 1) * W + clamp(Math.floor(x * Z), 0, W - 1)]);
    const px = new Uint32Array(c.getImageData(0, 0, W, H).data.buffer), one = art.one.slice();
    for (let i = 0; i < px.length; i++) if (px[i] >>> 24 && one[i] === 255) {  // a beira suave é do osso ao lado; o que sobra é o broche que passou do pano
      const near = [i - 1, i + 1, i - W, i + W, i - W - 1, i - W + 1, i + W - 1, i + W + 1, i - 2, i + 2, i - 2 * W, i + 2 * W].find(j => art.one[j] < 255);
      one[i] = near != null ? art.one[near] : kit.knot >= 0 ? kit.knot : 0;
    }
    yield;
    if (Z === HALF) {  // o que está solto no ar (a faísca, a semente do dente-de-leão) nesse tamanho parecia sujeira
      const seen = new Uint8Array(px.length);
      for (let i = 0; i < px.length; i++) {
        if (seen[i] || !(px[i] >>> 24)) continue;
        const group = [i]; seen[i] = 1;
        for (let k = 0; k < group.length; k++) for (const d of [-1, 1, -W, W]) { const j = group[k] + d; if (px[j] >>> 24 && !seen[j]) { seen[j] = 1; group.push(j); } }
        if (group.length < 90) for (const j of group) { px[j] = 0; one[j] = 255; }
      }
    }
    yield;
    // A linha escura entre duas peças é da que está na frente e vai com ela: no corpo, ficava o risco do braço que já saiu dali
    const dim = [], rim = new Map(), reach = Z * 5 / 4 | 0, look8 = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]], before = one.slice(), over = (a, b) => a !== 255 && a < first && (kit.Z[a] > kit.Z[b] || (kit.Z[a] === kit.Z[b] && a > b));
    const near = new Map();  // quem está perto de uma peça da frente: qual, e a que distância
    for (let i = 0; i < px.length; i++) {
      const o = before[i];
      if (o === 255 || (before[i - 1] === o && before[i + 1] === o && before[i - W] === o && before[i + W] === o)) continue;
      for (const [u, v] of look8) for (let r = 1; r <= reach; r++) { const j = i + (v * W + u) * r, b = before[j]; if (b === undefined || b === 255 || b >= first || b === o || !(px[j] >>> 24) || !over(o, b)) continue; const had = near.get(j); if (!had || had[1] > r) near.set(j, [o, r]); }
    }
    for (const [i, [front, far]] of near) {
      const b = before[i];
      if (look8.some(([u, v]) => !(px[i + (v * W + u) * (Z * 3 / 4)] >>> 24))) continue;  // a linha de fora fica onde está
      let light = 0;
      for (const [u, v] of look8) for (const r of [reach + 1, reach * 2]) { const j = i + (v * W + u) * r; if (before[j] === b) light = Math.max(light, LUM(px[j])); }
      if (light && LUM(px[i]) < light * .66) { if (far <= Z / 2) rim.set(i, front); else dim.push(i); }  // a sombra larga é do corpo: ela se apaga, com a cor de quem está em volta
    }
    for (let more = true; more;) {  // só o que encosta na peça da frente: um risco solto viraria um cisco no ar
      more = false;
      for (const [i, front] of rim) if (one[i - 1] === front || one[i + 1] === front || one[i - W] === front || one[i + W] === front) { one[i] = front; rim.delete(i); more = true; }
    }
    const dull = new Set(dim);
    for (const i of dim) {
      let r = 0, g = 0, l = 0, k = 0;
      for (const [u, v] of look8) for (let d = 2; d <= reach * 2; d += 2) { const j = i + (v * W + u) * d; if (one[j] === one[i] && !dull.has(j)) { r += px[j] & 255; g += px[j] >> 8 & 255; l += px[j] >> 16 & 255; k++; break; } }
      if (k) px[i] = (px[i] & 0xff000000 | l / k << 16 | g / k << 8 | r / k) >>> 0;
    }
    const pieces = [];
    // Por baixo de quem está na frente, a peça continua um pouco, com a cor dela: a beira de uma cai sempre em cima da outra
    const reaches = Array.from({ length: first }, () => [W, H, -1, -1]);
    for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i++) if (one[i] < first) { const q = reaches[one[i]]; if (x < q[0]) q[0] = x; if (y < q[1]) q[1] = y; if (x > q[2]) q[2] = x; if (y > q[3]) q[3] = y; }
    for (let b = 0; b < first; b++) {
      yield;
      let [x0, y0, x1, y1] = reaches[b];
      if (x1 < 0) continue;
      x0 = Math.max(0, x0 - UNDER); y0 = Math.max(0, y0 - UNDER); x1 = Math.min(W - 1, x1 + UNDER); y1 = Math.min(H - 1, y1 + UNDER);
      const n = x1 - x0 + 1, m = y1 - y0 + 1, out = new Uint32Array(n * m);
      let edge = [];
      for (let y = 0; y < m; y++) for (let x = 0; x < n; x++) if (one[(y + y0) * W + x + x0] === b) { out[y * n + x] = px[(y + y0) * W + x + x0]; edge.push(y * n + x); }
      for (let step = 0; step < UNDER; step++) {
        const next = new Set();
        for (const i of edge) for (const j of [i % n ? i - 1 : -1, i % n < n - 1 ? i + 1 : -1, i - n, i + n]) {
          if (j < 0 || j >= out.length || out[j]) continue;
          const o = one[(j / n + y0 | 0) * W + j % n + x0];
          if (o !== 255 && o < first && (kit.Z[o] > kit.Z[b] || (kit.Z[o] === kit.Z[b] && o > b))) next.add(j);
        }
        const grown = [...next].map(j => {  // a média de quem está em volta: copiar um só deixava a beira listrada
          let r = 0, g = 0, l = 0, k = 0;
          for (let v = -2; v <= 2; v++) for (let u = -2; u <= 2; u++) { const x = j % n + u, i = j + v * n + u; if (x < 0 || x >= n || !(out[i] >>> 24)) continue; r += out[i] & 255; g += out[i] >> 8 & 255; l += out[i] >> 16 & 255; k++; }
          return k ? ((px[(j / n + y0 | 0) * W + j % n + x0] & 0xff000000) | l / k << 16 | g / k << 8 | r / k) >>> 0 : 0;
        });
        edge = [...next]; edge.forEach((j, i) => { out[j] = grown[i]; });
      }
      pieces.push({ bone: b, z: kit.Z[b], x: x0, y: y0, w: n, h: m, ink: out });
    }
    // A pele que a peça da frente esconde: a da cena, onde ela existe, e a cor do próprio membro estendida no resto. A forma é a do membro
    // inteiro, sem furo e ligada pelo osso (a pata que aparece embaixo do lenço é da mesma perna), e alisada, para não sair em degraus
    const n = w * h, cell = i => px[Math.min(H - 1, ((i / w | 0) + .5) * Z | 0) * W + ((i % w + .5) * Z | 0)];
    for (let b = 0; b < first; b++) {
      yield;
      const mine = i => age.one[i] === b && age.front[i] >>> 24, veiled = i => age.front[i] >>> 24 && over(age.one[i], b), [ax, ay] = bones[b].a, [bx, by] = bones[b].b, len = (bx - ax) ** 2 + (by - ay) ** 2 || 1;
      const ink = new Uint32Array(n), limb = /^(leg|arm)/.test(bones[b].name);
      let shape = new Float32Array(n), some = false;
      for (let i = 0; i < n; i++) {
        const hidden = age.below[i] === b && kit.back[i] >>> 24;
        if (hidden) ink[i] = (kit.back[i] | 0xff000000) >>> 0;
        else if (mine(i) && mine(i - 1) && mine(i + 1) && mine(i - w) && mine(i + w)) ink[i] = (cell(i) | 0xff000000) >>> 0;
        let on = hidden || mine(i);
        if (!on && limb && veiled(i)) { const x = i % w + .5, y = (i / w | 0) + .5, t = clamp(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / len, 0, 1); on = Math.hypot(x - ax - (bx - ax) * t, y - ay - (by - ay) * t) < 3; }
        if (on) { shape[i] = 1; some ||= !mine(i); }
      }
      const out = new Uint8Array(n), open = [0]; out[0] = 1;  // o que não se alcança pela borda é furo
      while (open.length) { const i = open.pop(); for (const d of [-1, 1, -w, w]) { const j = i + d; if (j >= 0 && j < n && !out[j] && !shape[j] && (Math.abs(d) > 1 || (j / w | 0) === (i / w | 0))) { out[j] = 1; open.push(j); } } }
      for (let i = 0; i < n; i++) if (!out[i] && !shape[i] && veiled(i)) { shape[i] = 1; some = true; }
      if (!some) continue;
      if (!ink.some(Boolean)) for (let i = 0; i < n; i++) if (mine(i)) ink[i] = (cell(i) | 0xff000000) >>> 0;  // da perna quase toda coberta só se vê a ponta
      for (let k = 0; k < 2; k++) shape = shape.map((v, i) => (v * 4 + 2 * (shape[i - 1] + shape[i + 1] + shape[i - w] + shape[i + w]) + shape[i - w - 1] + shape[i - w + 1] + shape[i + w - 1] + shape[i + w + 1]) / 16 || 0);
      let bare = [];
      for (let i = 0; i < n; i++) if (!ink[i] && shape[i] > .15) bare.push(i);
      for (let k = 0; k < 12 && bare.length; k++) {  // a cor chega aonde a forma chega
        const more = [];
        for (const i of bare) {
          let r = 0, g = 0, l = 0, m = 0;
          for (let q = 0; q < 4; q++) { const c = ink[i + (q === 0 ? -1 : q === 1 ? 1 : q === 2 ? -w : w)]; if (c) { r += c & 255; g += c >> 8 & 255; l += c >> 16 & 255; m++; } }
          if (m) more.push(i, (0xff000000 | l / m << 16 | g / m << 8 | r / m) >>> 0);
        }
        if (!more.length) break;
        for (let q = 0; q < more.length; q += 2) ink[more[q]] = more[q + 1];
        bare = bare.filter(i => !ink[i]);
      }
      let x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (let i = 0; i < n; i++) if (shape[i] > .2) { const x = i % w, y = i / w | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 < 0) continue;
      x0 *= Z; y0 *= Z; x1 = (x1 + 1) * Z; y1 = (y1 + 1) * Z;
      const w2 = x1 - x0, h2 = y1 - y0, cut = new Uint32Array(w2 * h2);
      for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
        const solid = px[y * W + x] >>> 24;  // nunca passa da silhueta do desenho
        if (!solid) continue;
        const u = clamp((x + .5) / Z - .5, 0, w - 1.001), v = clamp((y + .5) / Z - .5, 0, h - 1.001), i = (v | 0) * w + (u | 0), p = u % 1, q = v % 1;
        const a = clamp(((shape[i] * (1 - p) + shape[i + 1] * p) * (1 - q) + (shape[i + w] * (1 - p) + shape[i + w + 1] * p) * q - .4) * 5, 0, 1);
        if (!a) continue;
        let r = 0, g = 0, l = 0, m = 0;
        for (let k = 0; k < 4; k++) { const c = ink[i + (k & 1) + (k >> 1) * w], z = (k & 1 ? p : 1 - p) * (k >> 1 ? q : 1 - q); if (c) { r += (c & 255) * z; g += (c >> 8 & 255) * z; l += (c >> 16 & 255) * z; m += z; } }
        if (m) cut[(y - y0) * w2 + x - x0] = (Math.round(solid * a) << 24 | l / m << 16 | g / m << 8 | r / m) >>> 0;
      }
      pieces.push({ bone: b, z: kit.Z[b] - .5, x: x0, y: y0, w: w2, h: h2, ink: cut, rigid: true });
    }
    for (const { one: own, size: [pw, ph], put, dim = 1 } of kit.rare?.layers || []) pieces.push({ bone: own[0], z: kit.Z[own[0]], x: 0, y: 0, w: pw * Z, h: ph * Z, ink: dim === 1 ? extra.slice() : extra.map(c => (shade(c, dim) & 0xffffff | c & 0xff000000) >>> 0), put });
    pieces.sort((a, b) => a.z - b.z);
    yield;
    // tudo numa folha só, em fileiras
    const span = 2048;
    let x = 24, y = 24, tall = 0;  // com folga: a célula da beira da malha não pode alcançar a peça vizinha
    for (const p of [...pieces].sort((a, b) => b.h - a.h)) { if (x + p.w + 24 > span) { x = 24; y += tall + 24; tall = 0; } p.at = [x, y]; x += p.w + 24; tall = Math.max(tall, p.h); }
    const atlas = canvas(span, y + tall + 24), a = atlas.getContext('2d');
    for (const p of pieces) { a.putImageData(new ImageData(new Uint8ClampedArray(p.ink.buffer), p.w, p.h), ...p.at); mesh(p, kit, atlas, Z); delete p.ink; yield; }
    return { Z, art: texture(atlas), pieces, faces: new Map(), eyes: art.eyes, bare: art.ink, box: boxes(F, art, W, H, Z), rare: !!kit.rare, W, H };
  }
  // O tamanho do olho pintado, pela linha escura dele: o da cena é maior em quem nasceu de olho miúdo
  const apartOf = (ink, skin) => Math.hypot((ink & 255) - (skin & 255), (ink >> 8 & 255) - (skin >> 8 & 255), (ink >> 16 & 255) - (skin >> 16 & 255));
  function boxes(F, art, W, H, Z) {
    return F.olhos.map(([x, y, w, h], n) => {
      const o = F.olhos[1 - n], cols = new Map(), rows = new Map();
      for (let v = Math.max(0, Math.floor((y - h * .8) * Z)); v < Math.min(H, (y + h * .8) * Z); v++) for (let u = Math.max(0, Math.floor((x - w * .8) * Z)); u < Math.min(W, (x + w * .8) * Z); u++) {
        const ink = art.eyes[v * W + u], white = LUM(ink) > 175 && Math.max(ink & 255, ink >> 8 & 255, ink >> 16 & 255) - Math.min(ink & 255, ink >> 8 & 255, ink >> 16 & 255) < 34;
        if (ink >>> 24 < 128 || (LUM(ink) > 90 && !white) || apartOf(ink, art.ink[v * W + u]) < 60 || (o && Math.abs(u / Z - o[0]) < Math.abs(u / Z - x))) continue;
        cols.set(u, (cols.get(u) || 0) + 1); rows.set(v, (rows.get(v) || 0) + 1);
      }
      const span = (all, least) => { const on = [...all].filter(([, n]) => n >= least).map(([i]) => i); return on.length ? [Math.min(...on) / Z, (Math.max(...on) + 1) / Z] : null; };
      const a = span(cols, h * Z * .22), b = span(rows, w * Z * .22);
      return a && b && a[1] - a[0] > w * .3 && b[1] - b[0] > h * .3 ? [(a[0] + a[1]) / 2, (b[0] + b[1]) / 2, a[1] - a[0], b[1] - b[0]] : [x, y, w, h];
    });
  }
  // Onde cada canto da malha fica preso: a média dos pixels da cena em volta dele que são do mesmo osso, com o vizinho de cada um
  function holds(kit, b, gx, gy) {
    const { age, F: { w, h } } = kit, out = [];
    for (let r = 1; r < 6 && !out.length; r++) for (let y = gy - r; y < gy + r; y++) for (let x = gx - r; x < gx + r; x++) {
      const i = y * w + x;
      if (x < 0 || y < 0 || x >= w || y >= h || !(age.front[i] >>> 24) || (b >= 0 && age.one[i] !== b)) continue;
      const two = age.two[i] === 255 ? age.one[i] : age.two[i], k = age.two[i] === 255 ? 1 : age.k[i] / 255, same = out.find(o => o[0] === age.one[i] && o[1] === two);
      if (same) { same[2] += k; same[3]++; } else out.push([age.one[i], two, k, 1]);
    }
    const all = out.reduce((sum, o) => sum + o[3], 0);
    return all ? out.map(([p, q, k, n]) => [p, q, k / n, n / all]) : [[Math.max(0, b), Math.max(0, b), 1, 1]];
  }
  function mesh(p, kit, sheetCv, Z) {
    const spots = [], faces = [], [ax, ay] = p.at, step = FULL / Z, side = Z * step;  // na cena, a malha é de dois em dois pixels
    if (p.put || p.rigid) {
      const k = 1 / Z, m = p.put || [1, 0, 0, 1, p.x * k, p.y * k];
      for (const [u, v] of [[0, 0], [p.w, 0], [0, p.h], [p.w, p.h]]) spots.push({ x: m[0] * u * k + m[2] * v * k + m[4], y: m[1] * u * k + m[3] * v * k + m[5], u: (ax + u) / sheetCv.width, v: (ay + v) / sheetCv.height, hold: [[p.bone, p.bone, 1, 1]] });
      faces.push(0, 1, 2, 1, 3, 2);
    } else {
      const known = new Map(), corner = (gx, gy) => {
        const key = gy * 1000 + gx;
        if (!known.has(key)) { known.set(key, spots.length); spots.push({ x: gx, y: gy, u: (ax + gx * Z - p.x) / sheetCv.width, v: (ay + gy * Z - p.y) / sheetCv.height, hold: holds(kit, p.bone, gx, gy) }); }
        return known.get(key);
      };
      const full = new Set();
      for (let i = 0; i < p.ink.length; i++) if (p.ink[i] >>> 24) full.add((((i / p.w | 0) + p.y) / side | 0) * 1000 + ((i % p.w + p.x) / side | 0));
      for (const cell of [...full]) for (const d of [-1, 1, -1000, 1000]) full.add(cell + d);  // uma célula de folga, para a beira lisa caber
      for (const cell of full) { const gx = cell % 1000, gy = cell / 1000 | 0; if (gx > 990 || gy < 0) continue; const x = gx * step, y = gy * step, a = corner(x, y), b = corner(x + step, y), c = corner(x, y + step), d = corner(x + step, y + step); faces.push(a, b, c, b, d, c); }
    }
    p.spots = spots; p.faces = faces;
  }

  // -- a cara: os olhos da pintura, com a íris dele; a pálpebra e a boca aberta são um traço
  function faceOf(P, kit, mood, open) {
    const key = `${mood}|${open ? 1 : 0}`;
    let face = P.faces.get(key);
    if (face) return face;
    const { F } = kit, { W, H, Z } = P, cv = canvas(W, H), c = cv.getContext('2d', { willReadFrequently: true });
    const lids = [];
    P.box.forEach(([x, y, w, h], n) => {
      const moody = n === kit.lazy ? 'meia' : mood, closed = ['feliz', 'dorme', 'dor', 'zonza'].includes(moody), tone = kit.eye[n] || kit.eye[0], hide = P.bare[clamp(y * Z | 0, 0, H - 1) * W + clamp(x * Z | 0, 0, W - 1)], line = closed && LUM(hide) < 62 ? css(blend(hide, 0xffffffff, .62)) : '#2a1620';  // na máscara escura, a pálpebra é clara
      c.save(); c.scale(Z, Z);
      if (closed) {
        const r = w * .46, side = n ? -1 : 1;
        lids.push(() => {
          c.strokeStyle = line; c.lineWidth = Math.max(.75, w * .13); c.lineCap = c.lineJoin = 'round'; c.beginPath();
          if (moody === 'dorme') { c.moveTo(x - r, y); c.quadraticCurveTo(x, y + h * .34, x + r, y); }
          else if (moody === 'feliz') { c.moveTo(x - r, y + h * .16); c.quadraticCurveTo(x, y - h * .4, x + r, y + h * .16); }
          else if (moody === 'dor') { c.moveTo(x - r * side * .8, y - h * .28); c.lineTo(x + r * side * .7, y); c.lineTo(x - r * side * .8, y + h * .28); }
          else { const far = Z === FULL ? 14 : 8.6, wide = Z === FULL ? r : r * 1.25; if (Z !== FULL) c.lineWidth = .7; for (let t = 0; t < far; t += .3) c.lineTo(x + Math.cos(t) * wide * t / far, y + Math.sin(t) * wide * t / far); }  // na cena, uma volta e meia: mais que isso fecha num borrão
          c.stroke();
        });
      } else {
        const bit = canvas(W, H), b = bit.getContext('2d'), d = b.createImageData(W, H), to = new Uint32Array(d.data.buffer), other = P.box[1 - n], [X, Y, w2, h2] = F.olhos[n];
        const dark = shade(tone.iris, .5), pale = blend(tone.light, 0xffffffff, .35);
        for (let v = Math.max(0, Math.floor((Y - h2) * Z)); v < Math.min(H, (Y + h2) * Z); v++) for (let u = Math.max(0, Math.floor((X - w2) * Z)); u < Math.min(W, (X + w2) * Z); u++) {
          const ink = P.eyes[v * W + u];
          if (!(ink >>> 24) || (other && Math.hypot((u / Z - other[0]) / other[2], (v / Z - other[1]) / other[3]) < Math.hypot((u / Z - x) / w, (v / Z - y) / h))) continue;
          const skin = P.bare[v * W + u], apart = apartOf(ink, skin);
          if (apart < 10) continue;  // é a pele em volta, e não o olho
          const far = Math.hypot((u / Z - x) / (w * .5), (v / Z - y) / (h * .5)), mx = Math.max(ink & 255, ink >> 8 & 255, ink >> 16 & 255), mn = Math.min(ink & 255, ink >> 8 & 255, ink >> 16 & 255), l = LUM(ink) / 255;
          const k = clamp(((mx - mn) / (mx + 1) - .1) / .14, 0, 1) * clamp((.92 - far) * 7, 0, 1) * clamp((l - .1) * 8, 0, 1) * clamp((apart - 50) / 40, 0, 1), solid = (ink >>> 24) * clamp((apart - 10) / 26, 0, 1) << 24;  // só o que tem cor, dentro do olho: a íris
          to[v * W + u] = k ? (blend(ink, l < .5 ? blend(dark, tone.iris, l * 2) : blend(tone.iris, pale, l * 2 - 1), k) & 0xffffff | solid) >>> 0 : (ink & 0xffffff | solid) >>> 0;
        }
        b.putImageData(d, 0, 0);
        const slant = { firme: [.16, .3], brava: [.1, .42], triste: [.42, .12], meia: [.44, .44] }[moody];
        if (slant) {
          const [l, r] = n ? [slant[1], slant[0]] : slant, top = y - h * .62, x0 = x - w * .62, x1 = x + w * .62, y0 = y - h / 2 + h * l, y1 = y - h / 2 + h * r;
          b.scale(Z, Z); b.globalCompositeOperation = 'destination-out'; b.beginPath(); b.moveTo(x0, top - 2); b.lineTo(x1, top - 2); b.lineTo(x1, y1); b.lineTo(x0, y0); b.fill();
          lids.push(() => {
            const l = [x - w * .57, y0 + (y1 - y0) * .04], r = [x + w * .57, y0 + (y1 - y0) * .96], my = (y0 + y1) / 2;
            c.fillStyle = line; c.beginPath(); c.moveTo(...l); c.quadraticCurveTo(x, my - h * .3, ...r); c.quadraticCurveTo(x, my + h * .1, ...l); c.fill();
          });
        }
        c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(bit, 0, 0);
      }
      c.restore();
    });
    c.save(); c.scale(Z, Z); lids.forEach(draw => draw());
    if (kit.look.rare === 'terceiro_olho') {
      const [a, b = a] = F.olhos, x = (a[0] + b[0]) / 2, y = Math.min(a[1] - a[3] / 2, b[1] - b[3] / 2) - 3.5, almond = (r, q) => { c.beginPath(); c.moveTo(x, y - q); c.quadraticCurveTo(x + r * 1.5, y, x, y + q); c.quadraticCurveTo(x - r * 1.5, y, x, y - q); };
      const g = c.createRadialGradient(x, y, .5, x, y, 5); g.addColorStop(0, 'rgba(217,168,255,.7)'); g.addColorStop(1, 'rgba(217,168,255,0)'); c.fillStyle = g; c.fillRect(x - 5, y - 5, 10, 10);
      almond(2.7, 4); c.fillStyle = '#2b1636'; c.fill(); almond(2, 3.1); c.fillStyle = '#d9a8ff'; c.fill();
      c.beginPath(); c.ellipse(x, y + .3, .85, 1.7, 0, 0, 7); c.fillStyle = '#8d4fe0'; c.fill(); c.beginPath(); c.arc(x - .5, y - .9, .5, 0, 7); c.fillStyle = '#fff3ff'; c.fill();
    }
    if (open && F.boca) {
      const [x, y] = F.boca, r = clamp(F.olhos[0][3] * .58, 1.6, 4), q = r * .68;
      c.beginPath(); c.ellipse(x, y + q * .7, r, q, 0, 0, 7); c.fillStyle = '#54141f'; c.fill(); c.save(); c.clip();
      c.beginPath(); c.ellipse(x, y + q * 1.35, r * .78, q * .72, 0, 0, 7); c.fillStyle = '#f07f86'; c.fill(); c.restore();
      c.lineWidth = .5; c.strokeStyle = '#2a1018'; c.beginPath(); c.ellipse(x, y + q * .7, r, q, 0, 0, 7); c.stroke();
    }
    c.restore();
    const p = { at: [0, 0], x: 0, y: 0, w: W, h: H, bone: -1, ink: new Uint32Array(c.getImageData(0, 0, W, H).data.buffer) };
    mesh(p, kit, cv, Z); delete p.ink;
    P.faces.set(key, face = { art: texture(cv), piece: p });
    return face;
  }

  function keep(name, P) {
    painted.set(name, P);
    if (painted.size > 40) { const [last, old] = painted.entries().next().value; painted.delete(last); gl.deleteTexture(old.art); for (const f of old.faces.values()) gl.deleteTexture(f.art); }
  }
  function work() {
    if (!line.size || !start()) { line.clear(); return; }
    const from = performance.now(), until = from + SLICE, [name, job] = line.entries().next().value;
    job.steps ||= build(job.kit, HALF);
    let step;
    do step = job.steps.next(); while (!step.done && performance.now() < until);
    if (step.done) { line.delete(name); if (step.value) { keep(name, step.value); api.wake?.(); } }
    if (line.size) setTimeout(work, Math.max(12, performance.now() - from));  // no aparelho lento, no mínimo metade do tempo é da cena
  }

  // -- um quadro: `list`, a matriz de cada osso; `D`, os pixels da tela por pixel da cena. Devolve a tela e o canto dela, a partir do pé
  function render(kit, list, { mood, open, gaze, flash, drop = 0 }, D, scene = false) {
    if (!start()) return null;
    const Z = scene ? HALF : FULL, name = `${kit.key}@${Z}`;
    let P = painted.get(name);
    if (!P || P.rare !== !!kit.rare) {  // a peça rara pode chegar depois dele
      if (scene) { if (sheet(kit.look.model, kit.stage, Z) && !line.has(name)) { line.set(name, { kit }); if (line.size === 1) setTimeout(work, 0); } return null; }
      const steps = build(kit, Z);
      let step;
      do step = steps.next(); while (!step.done);
      if (!(P = step.value)) return null;
      keep(name, P);
    } else { painted.delete(name); painted.set(name, P); }
    const face = faceOf(P, kit, mood, open), runs = [], at = [], faces = [], level = kit.Z[kit.head] + .05;
    let count = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    const add = (p, art, gx = 0, gy = 0) => {
      const from = faces.length;
      for (const { x, y, u, v, hold } of p.spots) {
        let X = gx, Y = gy;
        for (const [a, b, k, share] of hold) {
          const m = list[a], q = list[b], s = share * k, t = share * (1 - k);
          X += (m[0] * x + m[2] * y + m[4]) * s; Y += (m[1] * x + m[3] * y + m[5]) * s;
          if (t) { X += (q[0] * x + q[2] * y + q[4]) * t; Y += (q[1] * x + q[3] * y + q[5]) * t; }
        }
        at.push(X, Y, u, v);
        if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; if (Y > y1) y1 = Y;
      }
      for (const i of p.faces) faces.push(i + count);
      count += p.spots.length;
      const last = runs.at(-1);
      if (last?.art === art) last.n = faces.length - last.from; else runs.push({ art, from, n: faces.length - from });
    };
    let seen = false;
    for (const p of P.pieces) { if (!seen && p.z > level) { add(face.piece, face.art, ...gaze); seen = true; } add(p, P.art); }
    if (!seen) add(face.piece, face.art, ...gaze);
    const [fx, fy] = kit.F.pe, left = Math.floor((x0 - fx) * D) - 1, high = Math.floor((y0 - fy) * D) - 1, w = Math.ceil((x1 - fx) * D) + 1 - left, h = Math.ceil((y1 - fy) * D) + 1 - high;
    for (let i = 0; i < at.length; i += 4) { at[i] = (at[i] - fx) * D - left; at[i + 1] = (at[i + 1] - fy) * D - high; }
    const G = gl.canvas;
    if (G.width < w || G.height < h) { G.width = Math.max(G.width, w); G.height = Math.max(G.height, h); }
    if (scene) {
      gl.bindTexture(gl.TEXTURE_2D, sheetOf);
      if (wideOf[0] < w || wideOf[1] < h) {
        wideOf = [Math.max(wideOf[0], w), Math.max(wideOf[1], h)];
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, ...wideOf, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, page); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, sheetOf, 0);
    }
    gl.useProgram(prog); gl.viewport(0, scene ? 0 : G.height - h, w, h); gl.uniform2f(size, w, h); gl.uniform1f(veil, flash ? .62 : 0);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(at), gl.STREAM_DRAW); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(faces), gl.STREAM_DRAW);
    for (const run of runs) { gl.bindTexture(gl.TEXTURE_2D, run.art); gl.drawElements(gl.TRIANGLES, run.n, gl.UNSIGNED_SHORT, run.from * 2); }
    if (scene) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, sheetOf); gl.useProgram(edge);
      gl.viewport(0, 0, w, h); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform3f(tint, (kit.ink & 255) / 255, (kit.ink >> 8 & 255) / 255, (kit.ink >> 16 & 255) / 255); gl.uniform2i(step, w, h);
      gl.disable(gl.BLEND); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.enable(gl.BLEND);
    }
    const cv = canvas(w, h);
    cv.getContext('2d').drawImage(G, 0, scene ? G.height - h : 0, w, h, 0, 0, w, h);
    return { cv, x: left / D, y: high / D + drop, fine: D };
  }
  const api = { ready: (model, stage) => !!sheet(model, stage), render, wake: null, works: () => !!start() };  // `wake`: quem redesenha a cena parada quando um deles fica pronto
  return api;
})();
