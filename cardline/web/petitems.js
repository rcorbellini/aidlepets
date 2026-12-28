// Os itens pintados (docs/cenas/itens, o pacote `itens` de scripts/pacotes_pintados.py): o equipamento, os únicos, as
// relíquias, as armas, as comidas, o que é da conta, o que se acha e as coisas do rancho. Cada família é uma folha, que chega
// na primeira vez que alguém precisa dela, com dois desenhos de cada coisa: o grande, das listas, e o pequeno, da cena e dos
// botões. Um nunca é o outro esticado. A raridade muda do que a peça é feita, e a pedra dela vem no verde puro da folha: quem
// dá a cor é o elemento.
const petItems = (() => {
  const { folhas, materiais, pecas, palcos, pontos: spots } = PET_PACKS.itens;  // `pontos`: onde fica, em cada pintura, o que se mexe nela
  const GEMS = {  // a pedra em cinco luzes, da sombra ao brilho. Sem elemento, ela é clara
    brasa: ['#5a0f12', '#c22a22', '#ff5a3a', '#ff9a62', '#ffe0b0'], mare: ['#0c2a6a', '#1c6cc8', '#3ab4ff', '#8adcff', '#eafaff'],
    folha: ['#0e4a28', '#279a3c', '#5adc5a', '#a8f088', '#f0ffd8'], raio: ['#6a3c08', '#c88a12', '#ffd21e', '#fff07a', '#fffde0'],
    sombra: ['#30106a', '#7a2cc8', '#c45aff', '#e0a0ff', '#faeaff'], rocha: ['#0c4a4e', '#1e9a92', '#5ae2d2', '#a8f8ea', '#f0fffc'],
    '': ['#6a6e92', '#aab0d0', '#dfe2f4', '#f6f7fe', '#ffffff'],
  };
  const CUTS = [75, 145, 200, 238];  // o verde da folha (de 0 a 255) que separa uma luz da outra
  const BLANK = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';
  const at = new Map(Object.entries(folhas).flatMap(([name, f]) => f.chaves.map((key, i) => [key, { ...f, name, i }])));
  const sheet = petSheets(Object.fromEntries(Object.entries(folhas).map(([name, f]) => [name, f.src])), () => fill());
  const cvs = new Map(), urls = new Map(), sprites = new Map();
  const canvas = n => { const cv = document.createElement('canvas'); cv.width = cv.height = n; return cv; };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), gems = gem => (GEMS[gem] || GEMS['']).map(rgb);
  const idOf = (key, how, small) => `${key}|${small ? 1 : 0}|${JSON.stringify(how)}`;
  const isGem = (d, i) => d[i] === d[i + 2] && d[i + 1] > d[i] + 20;  // o verde puro, que na folha só a pedra tem

  function put(c, key, small) {  // a casa da folha, do jeito que ela é
    const f = at.get(key), im = f && sheet(f.name);
    if (!im) return false;
    const n = f.lados[small ? 1 : 0];
    c.drawImage(im, f.i % f.colunas * n, (small ? f.y : 0) + Math.floor(f.i / f.colunas) * n, n, n, 0, 0, n, n);
    return true;
  }
  function inlay(d, gem) {  // a pedra na cor do elemento
    const inks = gems(gem);
    for (let i = 0; i < d.length; i += 4) {
      if (!d[i + 3] || !isGem(d, i)) continue;
      const g = d[i + 1], k = CUTS.findIndex(cut => g < cut);
      d.set(inks[k < 0 ? 4 : k], i);
    }
  }
  function ghost(d) {  // o lugar vazio: a peça sem cor, só a forma dela
    for (let i = 0; i < d.length; i += 4) { const l = (d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11) * .62; d[i] = 40 + l; d[i + 1] = 44 + l; d[i + 2] = 54 + l; }
  }
  function aura(c, n, gem, small) {  // a luz em volta do único, na cor da pedra que está nele
    const d = c.getImageData(0, 0, n, n), a = d.data, ink = gems(gem)[2], full = (x, y) => x >= 0 && y >= 0 && x < n && y < n && a[(y * n + x) * 4 + 3] === 255;
    const near = (x, y, r) => { for (let v = -r; v <= r; v++) for (let u = -r; u <= r; u++) if (Math.abs(u) + Math.abs(v) <= r && full(x + u, y + v)) return true; return false; };
    const glow = [];
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!full(x, y)) { if (near(x, y, 1)) glow.push([x, y, 170]); else if (!small && near(x, y, 2)) glow.push([x, y, 70]); }
    for (const [x, y, k] of glow) a.set([...ink, k], (y * n + x) * 4);
    c.putImageData(d, 0, 0);
  }
  function paint(key, how = {}, small = false) {  // o desenho pronto, ou null enquanto a folha não chega. `how`: a pedra (`gem`), se é único (`unique`) e se é o lugar vazio (`empty`)
    const id = idOf(key, how, small);
    if (cvs.has(id)) return cvs.get(id);
    if (!at.has(key)) return null;
    const n = at.get(key).lados[small ? 1 : 0], cv = canvas(n), c = cv.getContext('2d', { willReadFrequently: true });
    if (!put(c, key, small)) return null;
    const d = c.getImageData(0, 0, n, n);
    inlay(d.data, how.gem);
    if (how.empty) ghost(d.data);
    c.putImageData(d, 0, 0);
    if (how.unique) { aura(c, n, how.gem, small); put(c, `marca-${how.gem}`, small); }  // e o emblema do elemento no canto, o mesmo do bichinho lendário
    cvs.set(id, cv);
    return cv;
  }
  const COAL = [[70, [62, 48, 36]], [125, [104, 84, 60]], [185, [154, 128, 92]], [256, [206, 184, 142]]];  // o carvão em quatro forças, da linha ao esfumado
  function sketch(key, gem) {  // o bilhete da encomenda: a peça riscada a carvão no papel do ferreiro, com a pedra pedida já na cor dela
    const paper = paint('papel'), n = 48, art = canvas(n), a = art.getContext('2d', { willReadFrequently: true });
    if (!paper || !put(a, key)) return null;
    const img = a.getImageData(0, 0, n, n), d = img.data, inks = gems(gem);
    for (let i = 0; i < d.length; i += 4) {
      if (!d[i + 3]) continue;
      const stone = isGem(d, i), k = CUTS.findIndex(cut => d[i + 1] < cut), lum = .3 * d[i] + .59 * d[i + 1] + .11 * d[i + 2];
      d.set(stone && gem ? inks[k < 0 ? 4 : k] : COAL.find(([top]) => lum < top)[1], i);
    }
    a.putImageData(img, 0, 0);
    const cv = canvas(paper.width), c = cv.getContext('2d');
    c.drawImage(paper, 0, 0); c.drawImage(art, 6, 5);
    return cv;
  }
  const makers = { note: (key, how) => sketch(key, how.gem) };  // quem monta um desenho que não é uma casa da folha (`how.by`): o bilhete daqui, o ovo e a chocadeira do petranch.js
  function url(key, how, small) {
    const id = idOf(key, how, small);
    if (!urls.has(id)) { const cv = how.by ? makers[how.by](key, how) : paint(key, how, small); if (!cv) return null; urls.set(id, cv.toDataURL()); }
    return urls.get(id);
  }
  // O desenho como imagem, no tamanho pedido em pixels da tela: abaixo de dois terços do grande vai o pequeno. Quem é pedido antes de a
  // folha chegar fica vazio e se preenche sozinho
  function img(key, { cls = '', size = 48, attrs = '', ...how } = {}) {
    const small = !how.by && size < (at.get(key)?.lados[0] || 48) * .67, src = url(key, how, small);
    return `<img class="${cls}" src="${src || BLANK}" alt="" width="${size}" height="${size}"${attrs}${src ? '' : ` data-item="${esc(JSON.stringify([key, how, small]))}"`}>`;
  }
  function fill() {
    for (const el of document.querySelectorAll('img[data-item]')) {
      const src = url(...JSON.parse(el.dataset.item));
      if (src) { el.src = src; el.removeAttribute('data-item'); }
    }
  }
  const raw = new Map();
  function plain(key, small = false) {  // a casa da folha sem mexer em nada: quem pinta por cima dela (o ovo, a cápsula) precisa do verde
    const id = `${key}|${small ? 1 : 0}`, f = at.get(key);
    if (!raw.has(id)) { const cv = canvas(f.lados[small ? 1 : 0]); if (!put(cv.getContext('2d'), key, small)) return null; raw.set(id, cv); }
    return raw.get(id);
  }
  const bits = new Map(), loose = petSheets({ pecas: pecas.src }, () => fill());
  function piece(name) {  // uma peça solta, da medida dela: { src, width, height } em unidades da cena, ou null enquanto a folha não chega
    if (!bits.has(name)) {
      const im = loose('pecas'), [x, y, w, h] = pecas.rects[name];
      if (!im) return null;
      const cv = document.createElement('canvas'); cv.width = w; cv.height = h; cv.getContext('2d').drawImage(im, x, y, w, h, 0, 0, w, h);
      bits.set(name, { src: cv, width: w / 2, height: h / 2, k: 2 });
    }
    return bits.get(name);
  }
  const stages = petSheets(palcos, () => {});  // o fundo das duas aberturas, que só chega quando uma delas começa
  function sprite(key, how = {}, big = false) {  // o desenho em cena, medido em unidades dela, com dois pixels em cada uma (`petCvDraw`): 12 de lado, ou 24 no grande
    const id = idOf(key, how, !big), n = (at.get(key)?.lados[big ? 0 : 1] || 24) / 2;
    if (!sprites.has(id)) {
      const src = paint(key, how, !big);
      if (!src) return { src: canvas(n * 2), width: n, height: n, k: 2, foot: 1 };
      sprites.set(id, { src, width: n, height: n, k: 2, foot: 1 });  // `foot`: o que fica de pé encosta uma unidade acima da beira de baixo
    }
    return sprites.get(id);
  }
  function look(g) {  // qual é o desenho de uma peça do baú: [a chave, como ela se veste]
    if (g.unique) return [`unico-${g.unique.key}`, { gem: g.element || g.unique.element, unique: true }];  // a pedra se troca na forja; o único é o mesmo
    if (g.kind === 'reliquia') return [`reliquia-${g.relic || 'golem'}`, { empty: !g.relic }];
    if (g.kind === 'arma') return [`arma-${g.arm?.key || 'vazia'}`, { empty: !g.arm }];
    const made = materiais[g.colors[1]];
    return [`${g.kind}-${g.shape}-${made || 'prata'}`, { gem: g.element || '', empty: !made }];
  }
  const note = (key, gem) => img(key, { cls: 'petorderimg', size: 64, attrs: ' data-order-sketch', gem, by: 'note' });
  return { spots, img, sprite, paint, plain, piece, stage: name => stages(name), look, note, maker: (name, fn) => { makers[name] = fn; }, url: (key, how = {}, small = false) => url(key, how, small), has: key => at.has(key), load: (...names) => names.forEach(sheet), keys: () => [...at.keys()] };
})();
