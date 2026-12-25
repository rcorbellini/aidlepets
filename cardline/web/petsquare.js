// A Praça mora no pacote comum, como os outros lugares (`petScenery`). Aqui ficam só as interações que são dela: a água da
// fonte, as laranjas, as borboletas e a folha que passa. As posições vêm das marcas da cena, em unidades do campo (188 × 300).
const petSquare = (() => {
  let basin = [0, 0], insects = [], crowns = [], picked = null;
  const inks = [['#ffd98a', '#e8923a'], ['#b8f0f4', '#5aa6cc'], ['#ffd2c4', '#e0809a']];
  // A direção da rajada e o tom da folha de cada copa: a da fonte, a cerejeira, a laranjeira e a árvore do meio.
  const foliage = [[1, '#4c7a4a', '#a9c46a'], [-1, '#c25f86', '#ffd3dc'], [1, '#3f6a48', '#e0a94a'], [-1, '#4c7a4a', '#9fbd62']];

  // Cada voo tem uma flor alcançável. A mesma trajetória serve ao olhar do bichinho e ao desenho.
  function insectAt(b, t, moving) {
    if (!moving) return { x: b.perch[0], y: b.perch[1], folded: 1 };
    const k = t + b.phase, x = b.x + 9 * Math.sin(k / 13) + 2.7 * Math.sin(k / 5), y = b.y + 5.3 * Math.sin(k / 9) + 1.6 * Math.cos(k / 3);
    const flight = b.flight;
    if (!flight || t < flight.start || t >= flight.leave + 10) return { x, y, folded: 0 };
    if (t < flight.leave) {
      const a = Math.min(1, (t - flight.start) / 4);
      return { x: flight.x + (flight.fromX - flight.x) * a, y: flight.y + (flight.fromY - flight.y) * a - 1.6 * Math.sin(Math.PI * a), folded: a };
    }
    const a = (t - flight.leave) / 10;
    return { x: flight.fromX + (x - flight.fromX) * a, y: flight.fromY + (y - flight.fromY) * a - 3.3 * Math.sin(Math.PI * a), folded: 1 - a };
  }
  function ripe(f, t) {
    if (!f.visible && t >= f.returnsAt) f.visible = true;
    return f.visible;
  }
  function targets(props, W, t, moving = true) {
    const list = [], tree = props.find(o => o.kind === 'fruittree'), water = props.find(o => o.kind === 'fountain');
    // O focinho chega pela direita, onde o braço da bacia fica livre da coluna e dos jatos.
    if (water) list.push({ kind: 'agua', id: 'bacia', prop: water, x: basin[0], y: basin[1], face: true });
    if (tree) for (const f of tree.fruits) if (ripe(f, t)) list.push({ kind: 'laranja', id: f.id, prop: tree, x: f.x, y: f.y, face: true });
    for (const b of insects) {
      const at = insectAt(b, t, moving);
      list.push({ kind: 'borboleta', id: b.id, prop: b, x: at.x, y: at.y, perch: b.perch, nextPerch: b.next });
    }
    return list;
  }
  function tug(target, t) {
    target.prop.tuggedAt = t;
  }
  function touch(target, t, second = false) {
    if (!target?.prop) return false;
    const o = target.prop;
    if (target.kind === 'agua') { o.sippedAt = t; return true; }
    if (target.kind === 'laranja') {
      const f = o.fruits.find(f => f.id === target.id);
      if (!f || !ripe(f, t)) return false;
      f.visible = false; f.returnsAt = t + 96; o.tuggedAt = t; picked = f; return true;
    }
    if (target.kind !== 'borboleta' || (!second && o.flight && t >= o.flight.start && t < o.flight.leave)) return false;
    const at = insectAt(o, t, true), [fromX, fromY] = second ? o.next : o.perch;
    o.flight = { start: t, leave: t + 18, x: at.x, y: at.y, fromX, fromY };
    return true;
  }
  function release(target, t, immediate = false) {
    if (!target?.prop) return;
    const o = target.prop;
    if (target.kind === 'borboleta' && o.flight && t < o.flight.leave) {
      const at = insectAt(o, t, true);
      Object.assign(o.flight, { leave: t, fromX: at.x, fromY: at.y });
    } else if (immediate && target.kind === 'laranja') {
      const f = o.fruits.find(f => f.id === target.id);
      if (f) f.visible = true;
    }
  }
  function drawFruit(c, W, x, y) {
    picked?.draw(c, x, y);
  }
  function leafAt(t, i) {
    const n = i % crowns.length, [direction, shade, light] = foliage[n % foliage.length], [ox, oy] = crowns[n];
    const age = ((t + i * 23) % 110) / 110, curl = age * 14 + i * 1.7;
    return { x: ox + (i * 29 % 113) * .2 + direction * (age * 37 + 4.3 * Math.sin(curl)),
      y: oy + (i * 37 % 143) * .2 + age * (60 + i % 4 * 10) + 2.1 * Math.sin(curl * 1.4), age, curl, shade, light };
  }
  function nearLeaf(W, t, x, y) {
    for (let i = 0; crowns.length && i < 16; i++) {
      const leaf = leafAt(t, i);
      if (leaf.age > .1 && leaf.age < .8 && Math.hypot(x - leaf.x, y - 12 - leaf.y) < 28) return { kind: 'folha', id: i, x: leaf.x, y: leaf.y };
    }
    return null;
  }
  // A vida da cena, na mesma porta dos outros lugares: a onda de quem bebe no chão, as folhas e as borboletas por cima.
  const half = n => Math.round(n * 2) / 2;  // a grade da pintura
  function life(props, spots, ring, moth) {
    const water = props.find(o => o.kind === 'fountain');
    [basin] = spots.basin; crowns = spots.crowns;
    insects = spots.butterflies.map(([x, y], i) => ({ id: 'borboleta-' + i, x, y, phase: i * 31, inks: inks[i % 3], perch: spots.perches[2 * i], next: spots.perches[2 * i + 1] }));
    function air(c, t, moving) {
      const night = petNight();
      c.save();
      for (let i = 0; moving && i < 16; i++) {
        const { x, y, age, curl, shade, light } = leafAt(t, i), flat = Math.sin(curl) > 0;
        c.globalAlpha = Math.min(1, age * 12, (1 - age) * 10);
        c.fillStyle = shade; c.fillRect(half(x) - 1, half(y), flat ? 2 : 1, flat ? 1 : 2);
        c.fillStyle = light; c.fillRect(half(x) - (flat ? .5 : 1), half(y), 1, .5);
      }
      // Voos curtos entre canteiros deixam a rosa e a linha de combate livres.
      for (const b of insects) {
        const k = moving ? t + b.phase : b.phase, { x, y, folded } = insectAt(b, t, moving);
        c.globalAlpha = 1;
        moth(c, x, y, folded > .5 ? (k % 16 < 8 ? 1 : .5) : [2, 1.5, .5, 1.5][k % 4], night ? ['#f3ddbe', '#c9a37a'] : b.inks);
        if (night) { c.fillStyle = '#ffe898'; c.globalAlpha = .48 + .45 * Math.sin(k / 8); c.fillRect(half(x) + 6.5, half(y + 3.5 + .8 * Math.sin(k / 5)), 1, 1); }
      }
      c.restore();
    }
    return { ground: (c, t) => ring(c, ...basin, t - water.sippedAt, '#eafcff'), air };
  }
  // Pontos abertos ao lado do caminho. As levas continuam pelo eixo entre as duas alas. O primeiro fica na boca do
  // portão de entrada, à esquerda, no gramado embaixo do muro e fora da copa da árvore (mais à esquerda ela o corta),
  // e o último ao lado dos pilares da saída (03/12/2026, pedido do dono).
  const wavePosts = [[.41, 44], [.31, 146], [.68, 176], [.69, 242]];
  // Os oito primeiros cercam o chefão em duas fileiras, deixando a rosa dos ventos livre.
  const bossPosts = [[.32, 182], [.68, 182], [.22, 197], [.78, 197],
    [.36, 211], [.64, 211], [.24, 225], [.76, 225]];
  function post(W, f, siege) {
    const places = siege ? bossPosts : wavePosts;
    const [x, y] = places[f.slot % places.length];
    const row = siege ? f.row || 0 : 0;
    return [Math.round(W * x) - PET_S / 2, Math.min(PET_FLOOR.bottom, y - PET_S + row * 9), W / 2];
  }
  return { life, post, targets, nearLeaf, tug, touch, release, drawFruit, bossFoot: 155 };
})();
