// O cachorrinho das compras (01/01/2027, o dono: "o objetivo é usar esse cachorrinho pra ele ir fazer as compras na feira sem
// precisar ir até a feira [...] e todos que estão na cena vê"). Ele mora na Casinha de cachorro, o lendário da máquina do rancho. Quem compra de longe
// vê ele entrar correndo com a compra na boca, jogar para o bichinho e ir embora. Os vizinhos veem a mesma entrega (`petShownCast`).
// O corpo é o do pacote dos bichinhos (docs/cenas/bichinhos/quadrupede-feira), então ele corre, senta e dorme como os outros (`petRig`).
// O servidor só manda o efeito `entrega` com o desenho do que ele leva (`fx.arg`, uma chave do `petItems`): a compra já está feita.
const petCourier = (() => {
  const LOOK = { model: 'quadrupede-feira', stage: 'adulto', rarity: 'feira', iris: '#d07a2a' };
  const COME = 20, TOSS = 23, CATCH = 29, LEAVE = 39, LEN = 58;  // em quadros de 8 por segundo: chega, joga, o bichinho pega, vira e vai embora
  const pups = new Map(), sprite = id => { if (!pups.has(id)) pups.set(id, { rig: LOOK, frames: {} }); return pups.get(id); };  // um por entrega: cada um guarda onde está a boca dele
  const mix = (a, b, k) => a + (b - a) * Math.max(0, Math.min(1, k)), ms = k => k * 125;
  const warm = () => { petRig.frame(sprite('me'), 'idle', 0); petItems.load('comidas', 'conta', 'achados', 'premios'); };  // as folhas chegam antes dele

  function dog(c, pup, pose, elapsed, cx, foot, flip, who) {  // o pé dele em (cx, foot), em unidades da cena
    if (!petRig.frame(pup, pose, elapsed)) return false;  // a pintura ainda não chegou
    petFootShadow(c, pup, null, Math.round(cx), Math.round(foot) - 1, flip, pose, elapsed, { who });
    return petRig.draw(c, pup, pose, elapsed, cx - PET_S / 2, foot - PET_S, flip, { who });
  }
  const parcel = (c, key, cx, cy) => { const art = petItems.has(key) && petItems.sprite(key); if (art) petCvDraw(c, art, Math.round(cx - art.width / 2), Math.round(cy - art.height / 2)); };
  // a casinha dele, quando está posta no lugar que aparece: depois da entrega ele volta para a porta, em vez de sair pela beira
  const house = () => PET.layout?.props.find(o => o.decor && o.kind === 'casinha');
  const porch = o => { const way = o.x > (PET.layout?.W || 188) / 2 ? -1 : 1; return [o.x + way * 21, o.y + 3, way < 0]; };  // do lado que dá para o meio do quintal

  function fx(f, k, a, W) {  // o efeito `entrega`, do jeito dos outros cuidados (`PET_FX`): o que o bichinho faz, e quem entra na cena com ele
    f.since ??= performance.now();
    const still = calmMotion();  // com "reduzir movimento", ele já está do lado, com a compra, e some uns segundos depois
    if (still) { if (performance.now() - f.since > ms(LEN)) return {}; k = COME; }
    const pup = sprite(a.id), gap = petRig.girth(a.sprite) + petRig.girth(pup) + 6, mid = a.x + PET_S / 2;
    f.side ||= (mid < W / 2 ? mid - gap > 16 : W - mid - gap < 16) ? -1 : 1;  // vem da beira mais perto, se couber ali
    const side = f.side, free = !a.post && !a.asleep && !a.moving;
    const say = (c, x, y, W2, top) => { if (k > 5 && k < 14) petBalloon(c, 'bang', x + 12, top, W2, '#e0344d'); else if (k > LEAVE && k < LEAVE + 12) petBalloon(c, 'heart', x + 12, top - (k >> 2) % 2, W2, '#e0344d'); };
    const out = free ? { over: say, pose: k < 8 ? 'idle' : k < CATCH ? 'watch' : k < LEAVE + 4 ? 'happy' : 'idle', flip: k < LEAVE + 4 ? side < 0 : undefined } : {};
    out.cast = (c, x, y, top) => {  // quem entra na cena junto: cada um com o pé dele, para passar atrás e na frente do que estiver lá
      const at = x + PET_S / 2 + side * gap, foot = y + PET_S + 1, home = k >= LEAVE && a.me && house(), edge = side < 0 ? -14 : W + 14;
      const go = (k - LEAVE) / (LEN - LEAVE), [hx, hy] = home ? porch(home) : [edge, foot];
      const cx = k < COME ? mix(edge, at, k / COME) : k < LEAVE ? at : mix(at, hx, go), cy = k < LEAVE ? foot : mix(foot, hy, go);
      const run = !still && (k < COME || k >= LEAVE), flip = k < LEAVE ? side > 0 : hx < at;
      const pose = run ? 'run' : k < TOSS + 3 ? (still ? 'idle' : 'pick') : 'happy', t = run ? k : k - (pose === 'pick' ? COME : TOSS + 3);
      const items = [{ y: cy, lamp: [cx, cy - 10], draw: pen => {
        if (run) for (let i = 1; i < 4; i++) { const u = (k + i * 2) % 6; pen.globalAlpha = .4 - u * .06; petDisc(pen, '#e8d8b4', cx + (flip ? 1 : -1) * (6 + u * 2), cy - 1 - u * .5, 1 + u * .2, .5 + u * .2); pen.globalAlpha = 1; }  // a poeira da corrida
        if (!dog(pen, pup, pose, ms(t), cx, cy, flip, null) || k >= TOSS) return;
        const [mx, my] = petRig.point(pup, 'mouth', cx - PET_S / 2, cy - PET_S, flip) || [cx, cy - 10];
        parcel(pen, f.arg, mx + (flip ? -2 : 2), my + 3);
      } }];
      if (k >= TOSS && k < LEAVE + (a.asleep ? 12 : 0)) {  // no ar até o alto da cabeça. Para quem dorme, fica no chão, do lado dele
        const u = Math.min(1, (k - TOSS) / (CATCH - TOSS)), [tx, ty] = a.asleep ? [mix(x + PET_S / 2, at, .5), foot - 3] : [x + PET_S / 2, top - 5];
        items.push({ y: 998, draw: pen => {
          const px = mix(at - side * 6, tx, u), py = mix(foot - 11, ty, u) - Math.sin(u * Math.PI) * 9;
          parcel(pen, f.arg, px, py - (u === 1 && !a.asleep ? k % 4 < 2 ? 1 : 0 : 0));
          if (u === 1) for (let i = 0; i < 4; i++) { const s = (k - CATCH + i * 2) % 8; if (s < 5) petTrailDraw(pen, PET_TRAIL_ART.star[s < 3 ? 0 : 1], PET_TRAIL_PAL.star, px + [-9, 9, -6, 7][i], py + [-4, -3, 4, 5][i] - s * .5); }
        } });
      }
      return items;
    };
    return out;
  }

  // -- o seu, no diálogo da feira: cada compra de longe espera o diálogo fechar para a cena mostrar a entrega. Várias vão numa trouxa só
  let bag = null;
  function pack(result) {
    if (result.fx?.kind !== 'entrega') return;
    bag = { fx: { ...result.fx, arg: bag && bag.fx.arg !== result.fx.arg ? 'trouxa' : result.fx.arg }, text: bag && bag.fx.arg !== result.fx.arg ? ui('shop.delivered') : result.text };
    PET.fx = null;
    warm();
  }
  function send() {
    if (!bag) return;
    const mine = { ...bag.fx, t0: PET.tick };
    Object.assign(PET, { fx: mine, say: bag.text, sayAt: Date.now(), pose: 'idle', until: Date.now() + 3200 });
    bag = null;
    if (calmMotion()) setTimeout(() => { if (PET.fx === mine) { PET.fx = null; petFrame(); } }, ms(LEN));
    renderPet();
  }
  const away = () => PET.fx?.kind === 'entrega' && PET.tick - PET.fx.t0 < LEN;
  function rest(c, x, y, t) {  // em casa: deitado na frente da porta de noite, e de dia sentado, olhando o quintal
    if (away() || bag) return;
    const [cx, foot, flip] = porch({ x, y }), nap = petNight() || t % 960 > 640;
    dog(c, sprite('casa'), nap ? 'sleep' : 'idle', ms(t), cx, foot, flip, 'cachorrinho');
  }
  const face = () => petImg(sprite('casa'), 'petmini petgearimg');
  return { LEN, face, fx, pack, rest, send, warm };
})();
