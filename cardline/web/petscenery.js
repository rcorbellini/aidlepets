// A pintura de cada lugar e os contatos dela, no campo lógico de 188 × 300 (docs/cenas-modulares.md).
// Só a vida à toa consulta o piso. Na luta os pés vêm da simulação do servidor.
const petScenery = (() => {
  const cache = new Map();
  let last, fixed;
  // A luz do lugar (29/12/2026). No sol e no calor, a pintura do sol. Nos outros tempos do dia, a mistura das duas. De noite, a
  // de sempre. Só o lugar que já tem a pintura do sol muda. `light` prende uma luz, para as ferramentas de conferência.
  function light(key) {
    const p = S.pet?.pet, weather = p?.scene.place === key ? p.scene.weather : p?.places?.find(x => x.key === key)?.weather;
    return fixed || (petNight() ? 'noite' : ['sol', 'calor'].includes(weather?.key) ? 'sol' : 'dia');
  }
  const sky = (key, plan, want = light(key)) => plan.skies?.[want] ? want : null;
  async function painting(key, plan, name, snow) {
    const atlas = new Image();
    atlas.src = '/scenes/' + key + '/' + (plan.skies?.[name] || plan.atlas);
    await atlas.decode();
    return snow ? petSnowBundle(plan, atlas, key) : atlas;
  }
  // O tempo virou com a página aberta: a cena, as peças e quem as usa ficam. Troca só a pintura, quando a outra chega.
  function turn(key, entry) {
    const want = sky(key, entry.plan);
    if (want === entry.sky || entry.turning) return;
    entry.turning = true;
    painting(key, entry.plan, want, entry.snow).then(atlas => {
      entry.scene.repaint(atlas); entry.sky = want; entry.turning = false;
      if (cache.get(key) === entry && S.pet?.pet?.scene.place === key) petFrame();
    }).catch(() => setTimeout(() => { entry.turning = false; }, 30000));  // a luz de antes fica, e a página tenta de novo
  }
  function get(key) {
    if (!Object.hasOwn(PET_BUNDLES, key)) return null;
    let old = cache.get(key);
    if (old && old.snow !== petXmas()) { cache.delete(key); old = null; }  // o Natal começou ou acabou com a página aberta
    if (old) {
      if (cache.size > 1 && key !== last) { cache.delete(key); cache.set(key, old); }
      last = key;
      if (old.scene) turn(key, old);
      return old.scene;
    }
    const entry = { scene: null, snow: petXmas() };
    // Libera atlas e telas fora de uso quando o jogador percorre o vale e a fronteira.
    last = key;
    cache.set(key, entry);
    if (cache.size > 4) cache.delete(cache.keys().next().value);
    entry.ready = fetch('/scenes/' + key + '/' + PET_BUNDLES[key]).then(r => {
      if (!r.ok) throw Error('Não carregou o manifesto de ' + key);
      return r.json();
    }).then(async plan => {
      entry.plan = plan; entry.sky = sky(key, plan);
      const atlas = await painting(key, plan, entry.sky, entry.snow);
      if (cache.get(key) !== entry) return;
      entry.scene = compile(plan, atlas, key);
      if ((S.pet?.pet?.scene.place || 'rancho') === key) petFrame(); // também no modo parado
    }).catch(error => {
      console.warn('A pintura do lugar não chegou. A mancha fica, e a página tenta de novo.', error);
      setTimeout(() => { if (cache.get(key) === entry) cache.delete(key); }, 30000);
    });
    return null;
  }

  // A pintura demora um instante para chegar. Até lá, o lugar é uma mancha com as cores dela, sem peça nenhuma por cima.
  const stains = new Map();
  function stain(c, key) {
    const lit = `${key}-${light(key)}`, name = PET_PACKS.manchas[lit] ? lit : key;
    let cv = stains.get(name);
    if (!cv) {
      const code = PET_PACKS.manchas[name];
      cv = document.createElement('canvas'); cv.width = 24; cv.height = 38;
      const k = cv.getContext('2d');
      for (let i = 0; i < 24 * 38; i++) {
        const n = 6 * parseInt(code[96 + i], 16);
        k.fillStyle = '#' + code.slice(n, n + 6); k.fillRect(i % 24, Math.floor(i / 24), 1, 1);
      }
      stains.set(name, cv);
    }
    c.save(); c.imageSmoothingEnabled = true;
    c.drawImage(cv, 0, 0, 192, 304);
    if (petXmas()) { c.globalAlpha = .3; c.fillStyle = '#e4ebf8'; c.fillRect(0, 0, 188, 300); }  // a neve que vem na pintura
    c.restore();
  }

  // A moita do esconde-esconde combina com o lugar: a de neve no frio e no Natal, a de fogo no chão escuro e a seca na areia.
  const BUSH = {pico: 'neve', geleira: 'neve', vulcao: 'fogo', gruta: 'fogo', abismo: 'fogo', dunas: 'seca', pedreira: 'seca'};
  let bushes;
  function bush(c, key, x, y, up = 1, sway = 0) {  // o pé dela em (x, y); `up`, de 0 a 1, é quanto já brotou do chão
    const {atlas, tela: [w, h], tipos} = PET_PACKS.moitas;
    if (!bushes) { bushes = new Image(); bushes.src = atlas; }
    if (!c || !bushes.naturalWidth) return;
    const left = w * tipos.indexOf(petXmas() ? 'neve' : BUSH[key] || 'verde'), tall = Math.round(h * up / 2) * 2;
    c.save(); c.globalAlpha = .28; petDisc(c, '#1d2450', x + 1, y, Math.round(14 * up), 2); c.restore();
    for (let row = 0; row < tall; row += 8) {  // a copa balança em fatias, com o pé parado
      const cut = Math.min(8, tall - row), lean = Math.round(sway * (1 - row / h) * 2) / 2;
      c.drawImage(bushes, left, row, w, cut, x - w / 4 + lean, y + 1 - (tall - row) / 2, w / 2, cut / 2);
    }
  }

  // As fagulhas sobem da lava, do fogo e da fenda do Abismo. Cada uma nasce num dos pontos, esfria e some antes de cruzar o campo.
  function embers(c, t, points, inks = ['#ffe79a', '#ff9a48', '#d8553c']) {
    c.save();
    for (let i = 0; i < points.length * 3; i++) {
      const [x, y] = points[i % points.length], span = 26 + i * 7 % 19, age = (t + i * 11) % span, u = age / span;
      c.globalAlpha = .9 * (1 - u) * Math.min(1, age / 3);
      c.fillStyle = inks[u < .35 ? 0 : u < .7 ? 1 : 2];
      const sway = 2.5 * Math.sin((t + i * 5) / 5) * u + (i * 13 % 9 - 4) * (.4 + u);
      c.fillRect(Math.round(2 * (x + sway)) / 2, Math.round(2 * (y - 22 * u)) / 2, .5, u < .4 ? 1 : .5);
    }
    c.restore();
  }

  // A fumaça da chaminé sobe em bolas miúdas e se desfaz no vento.
  function smoke(c, t, [x0, y0], wind = () => .4) {
    c.save(); c.fillStyle = '#e9e6f4';
    for (let i = 0; i < 9; i++) {
      const age = (t + i * 5) % 45, size = 1.5 + Math.floor(age / 6) / 2, x = x0 + age * (.1 + .3 * wind(t - age)) + 1.5 * Math.sin((t + i) / 6);
      c.globalAlpha = .42 * (1 - age / 45);
      c.fillRect(Math.round(2 * (x - size / 2)) / 2, y0 - Math.round(age * 1.2) / 2, size, Math.ceil(size * 1.3) / 2);
    }
    c.restore();
  }

  // A borboleta na grade da pintura. `open` é o quanto a asa abre: um e meio no voo, meio quando pousa.
  function moth(c, x, y, open, [light, deep]) {
    x = Math.round(2 * x) / 2; y = Math.round(2 * y) / 2;
    c.fillStyle = light; c.fillRect(x - open, y - 1, open, 1); c.fillRect(x + .5, y - 1, open, 1);
    c.fillStyle = deep; c.fillRect(x - open, y, open, .5); c.fillRect(x + .5, y, open, .5);
    c.fillStyle = '#2b2440'; c.fillRect(x, y - 1, .5, 1.5);
  }

  // As borboletas rondam as flores: cada uma tem a sua moita e a sua cor, e pousa de vez em quando.
  function butterflies(c, t, points) {
    const inks = [['#fff3d8', '#e8a24a'], ['#cfe4ff', '#6f8fe0'], ['#ffd9ea', '#e0709a'], ['#f4ffd0', '#9fbf4a']];
    c.save();
    for (const [i, [x0, y0]] of points.entries()) {
      const k = t + i * 61, rest = k % 190 > 150, a = (k - (rest ? k % 190 - 150 : 0)) / 19;
      moth(c, x0 + 11 * Math.sin(a) + 4 * Math.sin(a * 2.3), y0 + 5 * Math.sin(a * 1.7) - 3, rest ? (k % 24 < 12 ? 1 : .5) : [1.5, 1, .5, 1][k % 4], inks[i % inks.length]);
    }
    c.restore();
  }

  // O passarinho, na grade da pintura. `beat` é o quadro da batida da asa, ou nada quando ele está pousado.
  function bird(c, x, y, side, beat, [line, body, beak, belly, back, tip], dip = 0) {
    const wing = beat == null ? 0 : [-3, -1, 1, -1][beat % 4];
    c.save(); c.translate(Math.round(2 * x) / 2, Math.round(2 * y) / 2); c.scale(side * .5, .5);
    c.fillStyle = line; c.fillRect(-3, -5 + dip, 4, 4); c.fillRect(-2, -4, 5, 4); c.fillRect(3, -3, 3, 1);
    c.fillStyle = body; c.fillRect(-2, -3 + dip, 3, 2); c.fillRect(-1, -3, 3, 2);
    c.fillStyle = beak; c.fillRect(-4, -3 + dip, 1, 1);
    c.fillStyle = belly; c.fillRect(-2, -4 + dip, 1, 1); c.fillRect(0, -1, 2, 1);
    c.fillStyle = back; c.fillRect(0, -3 + wing, 3, 2); c.fillRect(2, -3 + wing, 2, 1);
    if (beat != null) { c.fillStyle = tip; c.fillRect(1, -3 + wing, 3, 1); }
    c.restore();
  }

  // A pétala e a folha giram na queda, descansam no chão e somem.
  function falling(c, t, crowns, inks, n) {
    c.save();
    for (let i = 0; i < n; i++) {
      const [x0, y0] = crowns[i % crowns.length], span = 96 + i * 13 % 40, age = (t + i * 47) % span, fall = Math.min(1, age / (span - 22));
      c.globalAlpha = Math.min(1, age / 8, (span - age) / 14) * .9;
      c.fillStyle = inks[i % inks.length];
      const x = Math.round(2 * (x0 + (24 + i * 7 % 26) * fall + (1 - fall) * 3 * Math.sin(age / 6 + i))) / 2, y = Math.round(2 * (y0 + (34 + i * 11 % 44) * fall)) / 2, flat = fall === 1 || age % 8 < 4;
      c.fillRect(x, y, flat ? 1 : .5, flat ? .5 : 1);
    }
    c.restore();
  }

  // O anel que abre na água: quem bebe, o peixe que sobe, o sapo que mergulha.
  function ring(c, x, y, age, ink = '#d2f6e8') {
    if (!(age >= 0 && age < 13)) return;
    c.save(); c.fillStyle = ink; c.globalAlpha = .85 * (1 - age / 13);
    for (let i = 0; i < 28; i++) {
      const a = i * Math.PI / 14;
      c.fillRect(Math.round(2 * (x + (2 + age * .55) * Math.cos(a))) / 2, Math.round(2 * (y + (1 + age * .24) * Math.sin(a))) / 2, 1, .5);
    }
    c.restore();
  }

  function volcano(props, spots) {
    const shrub = props.find(o => o.kind === 'bush'), [home, flower] = spots.moth;
    // A mariposa pousa na moita e na flor perto da ponte. O focinho a espanta.
    function air(c, t, moving) {
      if (moving) embers(c, t, spots.embers);
      const tick = moving ? t : 0;
      const phase = tick % 112;
      const trip = Math.max(0, Math.min(1, (phase - 21) / 32, (104 - phase) / 30));
      const flight = moving && shrub.startled != null ? (t - shrub.startled) / 30 : -1;
      const lift = flight >= 0 && flight < 1 ? Math.sin(flight * Math.PI) : 0;
      const u = (1 - Math.cos(trip * Math.PI)) / 2;
      const x = Math.round(home[0] + (flower[0] - home[0]) * u + 14 * Math.sin(u * Math.PI) + 8 * lift);
      const y = Math.round(home[1] + (flower[1] - home[1]) * u - 9 * Math.sin(u * Math.PI) - 13 * lift);
      // Duas asas anteriores e duas caudas curtas. Ao pousar, a asa fecha sobre o dorso.
      const wing = (trip > 0 && trip < 1) || lift > 0 ? [3, 6, 5, 2][tick % 4] : 3;
      c.save(); c.translate(x, y); c.scale(.5, .5);  // na grade da pintura
      for (const side of [-1, 1]) {
        c.save(); c.scale(side, 1);
        const tip = wing - 1, tail = Math.ceil(wing * .62);
        c.fillStyle = '#412537';
        c.fillRect(0, -2, wing, 3); c.fillRect(1, -4, tip, 2); c.fillRect(2, -5, tip, 3);
        c.fillRect(1, 1, tail, 2); c.fillRect(1, 3, 1, 1);
        c.fillStyle = '#df7748'; c.fillRect(1, -2, tip, 2); c.fillRect(1, 1, tail - 1, 1);
        c.fillStyle = '#ffca79'; c.fillRect(2, -4, tip - 1, 2); c.fillRect(1, -2, 2, 1);
        c.fillStyle = '#ffefbf'; c.fillRect(tip, -4, 1, 1);
        c.fillStyle = '#823952'; c.fillRect(Math.ceil(wing / 2), -2, 1, 1);
        c.restore();
      }
      c.fillStyle = '#321f32'; c.fillRect(0, -3, 1, 6);
      c.fillStyle = '#ffdc91'; c.fillRect(0, -2, 1, 2);
      c.restore();
    }
    return {air};
  }

  // O voo usa as posições do pacote. A libélula volta ao ciclo sem saltar de pouso.
  function woodland(props, spots) {
    const pool = props.find(o => o.kind === 'pond' && o.approach);
    const stone = props.find(o => o.kind === 'rock');
    if (!pool || !stone) return null;
    const lamps = props.filter(o => o.kind === 'lamp');

    function ground(c, t) {
      mist(c, t);
      ring(c, pool.x, pool.y, t - pool.sippedAt, '#d4ffef');
    }
    function air(c, t, moving) {
      const tick = moving ? t : 0;
      const phase = tick % 128;
      const progress = Math.max(0, Math.min(1, (phase - 20) / 36, (112 - phase) / 36));
      const u = (1 - Math.cos(progress * Math.PI)) * .5;
      const age = moving ? (t - pool.arrivedAt) / 36 : -1;
      const startled = age >= 0 && age < 1 ? Math.sin(Math.PI * age) * (1 - u) : 0;
      const arc = Math.sin(Math.PI * u);
      const x = Math.round(pool.x + (stone.x - pool.x) * u + arc * 12 + startled * 9);
      const y = Math.round(pool.y - 4 + (stone.y - 4 - pool.y) * u - 12 * startled);
      const wing = arc > .01 || startled > 0 ? [3, 6, 4, 2][tick % 4] : 5;
      c.save(); c.translate(x, y); c.scale(.5, .5);  // na grade da pintura, miúda perto do lampião
      c.fillStyle = '#162e38'; c.fillRect(-1, -3, 3, 4); c.fillRect(0, 1, 1, 5);
      c.fillStyle = '#41ded0'; c.fillRect(0, -2, 1, 5);
      c.fillStyle = '#98ffff'; c.fillRect(0, 4, 1, 1);
      for (const side of [-1, 1]) {
        c.save(); c.scale(side, 1);
        c.fillStyle = '#132e47'; c.fillRect(1, -2, wing, 2); c.fillRect(2, 1, wing-1, 2);
        c.fillStyle = '#7dd6df'; c.fillRect(1, -2, wing, 1); c.fillRect(1, 1, wing-1, 1);
        c.fillStyle = '#edfffa'; c.fillRect(wing-1, -3, 2, 1); c.fillRect(1, -4, 1, 1);
        c.restore();
      }
      c.restore();
      fireflies(c, tick);
      if (moving) falling(c, t, spots.leaves, ['#8fae5e', '#c9a33a', '#6f9a63'], 9);
    }
    // A névoa mora na mata do fundo, atrás do carvalho, e não desce até onde os bichinhos lutam.
    function mist(c, t) {
      c.save(); c.fillStyle = '#b9c6da';
      for (let i = 0; i < 7; i++) {
        const r = 26 + i % 3 * 9, x = (i * 43 + t * (.1 + i % 2 * .06)) % (188 + 2 * r) - r, y = 18 + i * 4;
        for (const k of [1, .72, .45]) {
          c.globalAlpha = .035 + .012 * Math.sin(t / 23 + i);
          c.beginPath(); c.ellipse(x, y, r * k, 6 * k, 0, 0, Math.PI * 2); c.fill();
        }
      }
      c.restore();
    }
    // Os vagalumes rondam os dois lampiões e a beira da mata. O miolo fica livre.
    function fireflies(c, t) {
      c.save();
      for (let i = 0; i < 14; i++) {
        const home = i < 8 && lamps.length ? lamps[i % lamps.length] : {x: i % 2 ? 22 : 164, y: 118 + i * 9};
        const a = t / 15 + i * 2.4;
        const x = Math.round(2 * (home.x + (9 + i % 4 * 3) * Math.cos(a * (.6 + i % 3 * .13)))) / 2;
        const y = Math.round(2 * (home.y - 9 + (6 + i % 3 * 2) * Math.sin(a * .9))) / 2;
        const lit = Math.max(0, Math.sin(a * 1.7 + i));
        c.fillStyle = '#ffe9a0';
        c.globalAlpha = .25 * lit; c.fillRect(x - .5, y - .5, 2, 2);
        c.globalAlpha = .25 + .75 * lit; c.fillRect(x, y, 1, 1);
      }
      c.restore();
    }
    return {ground, air};
  }

  function desert(props, spots) {
    const pond = props.find(o => o.kind === 'pond'), [nest, dune] = spots.scarab;
    function ground(c, t) {
      ring(c, pond.x, pond.y, t - pond.sippedAt, '#ddffcc');
      c.save(); c.fillStyle = '#fff0c8';  // o vento risca a areia em rajadas baixas, da esquerda para a direita
      for (const [i, [x, y]] of spots.sand.entries()) for (let n = 0; n < 7; n++) {
        const age = (t + i * 31 + n * 4) % 88, u = age / 40;
        if (u >= 1) continue;
        c.globalAlpha = .5 * Math.sin(Math.PI * u);
        c.fillRect(Math.round(2 * (x - 20 + 62 * u + n * 5 % 11)) / 2, Math.round(2 * (y + n * 3 - 6 * u + Math.sin((age + n) / 4))) / 2, 1 + n % 3, .5);
      }
      c.restore();
    }
    function air(c, t, moving) {
      // O escaravelho passeia na beira da sombra. Quando alguém vem beber, ele foge duna acima e volta pelo mesmo caminho.
      const tick = moving ? t : 0, age = tick - pond.arrivedAt, walk = (1 - Math.cos(tick * .03)) / 2;
      const flee = moving && age >= 0 && age < 64 ? Math.sin(Math.PI * age / 64) : 0;
      const x = Math.round(2 * (nest[0] + (dune[0] - nest[0]) * walk + 9 * flee)) / 2, y = Math.round(2 * (nest[1] + (dune[1] - nest[1]) * walk - 15 * flee)) / 2;
      const step = moving ? Math.floor(tick / 2) % 2 : 0;
      c.save(); c.translate(x, y); c.scale(.5, .5);  // na grade da pintura
      c.fillStyle = '#2a2440'; c.fillRect(-3, -2, 7, 5); c.fillRect(-2, -3, 5, 7);
      for (const side of [-1, 1]) { c.fillRect(side * 4 + (side < 0 ? 0 : 1), -2 - step, 1, 1); c.fillRect(side * 4 + (side < 0 ? 0 : 1), 1 + step, 1, 1); c.fillRect(side * 4 + (side < 0 ? 0 : 1), 3 - step, 1, 1); }
      c.fillStyle = '#147369'; c.fillRect(-2, -2, 5, 5);
      c.fillStyle = '#64e4b4'; c.fillRect(-2, -2, 2, 3);
      c.fillStyle = '#ffd267'; c.fillRect(1, 0, 1, 1); c.fillRect(0, -3, 1, 1);
      c.restore();
    }
    return {ground, air};
  }

  function glacier(props, spots) {
    const shore = props.find(o => o.kind === 'frozenpond'), ice = props.find(o => o.kind === 'icecrystal'), [home, sea] = spots.penguin;
    // As placas boiam devagar. O mergulho do pinguim balança a de baixo.
    function bob(c, t, moving, id) {
      if (!moving) return;
      const slow = id === 'northfloe' || id === 'westfloe', age = t - shore.arrivedAt - 14;
      const wake = id === 'southfloe' && age >= 0 && age < 24 ? (1 - age / 24) * Math.sin(age * .85) : 0;
      c.translate(0, Math.round(1.6 * Math.sin(t / (slow ? 8 : 6) + id.length) + wake * 4));
    }
    function ground(c, t) {
      ring(c, shore.x, shore.y, t - shore.sippedAt, '#c5f6ff');
      c.save(); c.fillStyle = '#f4ffff';  // o brilho corre de uma ponta de gelo à outra
      for (const [i, [x, y]] of spots.glint.entries()) {
        const age = (t + i * 17) % 85;
        if (age >= 8) continue;
        const r = Math.round(2 * Math.sin(age * Math.PI / 8)) / 2;
        c.globalAlpha = .9 * Math.sin((age + 1) * Math.PI / 9);
        c.fillRect(x, y - r, .5, 2 * r + .5); c.fillRect(x - r, y, 2 * r + .5, .5);
      }
      c.restore();
    }
    const ink={n:'#142440',b:'#315074',s:'#a1c8e2',w:'#fffdf1',g:'#ffb53f'};
    const stand=['...nnnn..','..nbbbnn.','..nnwwnn.','..nnwnwgg','..bnwwwg.','.nbwwwwn.','.nnwwwwwn','nbnwwwwwn','nnnwwwwsn','.bnwwwssn','..nnssnn.','..gg..gg.'];
    const slide=['........nnnn..','.......nbbbnn.','..nnnnnnnwwngg','.nbbbbbbnwwwwg','gnnnnnnwwwwsn.','..sswwwsssss..'];
    function air(c,t,moving) {
      const tick=moving?t:0, age=tick-shore.arrivedAt;
      const k=moving ? (age>=0?age:t+99)%192 : 99;
      const back=k>=51, u=Math.max(0,Math.min(1,k/14,(69-k)/18));
      const swimming=k>=14 && k<51;
      const leap=back && k<59 ? 5*Math.sin((k-51)*Math.PI/8) : 0;
      const x=Math.round(home[0]+(sea[0]-home[0])*u), y=Math.round(home[1]+(sea[1]-home[1])*u-4*Math.sin(Math.PI*u)-leap);
      c.save();
      if (moving) {
        const gust=Math.max(0,Math.sin(t/18));
        c.fillStyle='#f6ffff'; c.globalAlpha=.55*gust;
        for (let i=0;i<30;i++) c.fillRect((i*37+5*t)%202-8,60+(i*71+t)%187,1+Math.round(3*gust),.5);
        const flash=t-ice.arrivedAt;
        if (flash>=0 && flash<20) {
          c.globalAlpha=Math.sin(flash*Math.PI/20);
          c.fillRect(ice.x+5,ice.y-16,1,9); c.fillRect(ice.x+1,ice.y-12,9,1);
        }
      }
      c.translate(x,y); c.scale(back?-1:1,1);
      const afloat=swimming && k>=30;
      if (!swimming) {
        c.fillStyle='#193e68'; c.globalAlpha=.3;
        c.beginPath(); c.ellipse(0,0,6,1.5,0,0,Math.PI*2); c.fill();
      }
      if (!swimming || afloat) {
        c.globalAlpha=1;
        const rows=u>0 && !swimming ? slide : stand;
        const height=afloat ? 4+Math.round(Math.sin(tick/3)) : rows.length;
        for (let j=0;j<height;j++) for (let i=0;i<rows[j].length;i++) {
          const color=ink[rows[j][i]];
          if (color) { c.fillStyle=color; c.fillRect(i-Math.floor(rows[j].length/2),j-height,1,1); }
        }
      }
      if (swimming) {
        c.globalAlpha=.85; c.fillStyle='#d4fbff';
        c.fillRect(-4,0,8,1);
        for (let i=-3;i<=3;i++) {
          const a=Math.min(1,(k-14)/10);
          c.fillRect(Math.round(i*(1+2*a)),Math.round(-Math.sin(a*Math.PI)*(9-Math.abs(i)*2)+a*(i%2)),2,1);
        }
      }
      c.restore();
    }
    return {bob, ground, air};
  }

  function marsh(props, spots) {
    const byKind = kind => props.find(o => o.kind === kind), bank = byKind('pond'), boat = byKind('boat'), [stone, pad] = spots.frog;
    const frog = [
      ['.dd...dd.', 'dgydddygd', 'dgdgggdgd', '.lglllgl.', 'gdgggggdg', 'gdylylydg', 'dd.....dd'],
      ['.dd...dd.', 'dgydddygd', '.dgggggd.', '..lyyyl..', '..dgggd..', '.dg...gd.', 'dg.....gd', 'g.......g'],
    ];
    const inks = {d:'#183b35',g:'#73ac38',l:'#c8e863',y:'#fff5ab'};
    function bob(c,t,moving) {
      if (!moving) return;
      const age = t-boat.arrivedAt;
      const wake = age>=0 && age<32 ? (1-age/32)*Math.sin(age*.65) : 0;
      c.translate(0,Math.round(2*Math.sin(t/6)+wake*4));
      c.rotate(.012*Math.sin(t/9)+.055*wake);
    }
    function ground(c, t) {
      c.save();
      for (const [i, [x, y]] of spots.fish.entries()) {  // um peixe sobe, solta a bolha e o anel abre
        const age = (t + i * 27) % 65;
        if (age < 8) { c.globalAlpha = .65; c.fillStyle = '#d6f4e4'; c.fillRect(x, y + 3 - Math.floor(age / 2), 1, .5); }
        ring(c, x, y, age - 8);
      }
      ring(c, bank.x, bank.y - 1, t - bank.sippedAt);
      ring(c, boat.x + 13, boat.y + 14, t - boat.arrivedAt - 2);
      c.restore();
    }
    function air(c, t, moving) {
      const tick = moving ? t : 0;
      c.save(); c.fillStyle = '#c4d3dc';  // a névoa rente às margens deixa livres o miolo da luta e as duas pontes
      for (const [i, [x0, y]] of spots.haze.entries()) {
        const x = x0 + 10 * Math.sin(tick / 37 + i), r = 24 + i % 3 * 7;
        for (const k of [1, .72, .45]) { c.globalAlpha = .05 + .015 * Math.sin(tick / 23 + i); c.beginPath(); c.ellipse(x, y, r * k, 6 * k, 0, 0, Math.PI * 2); c.fill(); }
      }
      for (let i = 0; i < 18; i++) {
        const a = tick / 13 + i * 7, [hx, hy] = spots.fireflies[i % spots.fireflies.length];
        const x = Math.round(2 * (hx + (7 + i % 4 * 2) * Math.sin(a * .47))) / 2, y = Math.round(2 * (hy - 6 + 5 * Math.cos(a * .8))) / 2, lit = Math.max(0, Math.sin(a));
        c.fillStyle = '#f2ffa0';
        c.globalAlpha = .22 * lit; c.fillRect(x - .5, y - .5, 2, 2);
        c.globalAlpha = .2 + .8 * lit; c.fillRect(x, y, 1, 1);
      }
      c.globalAlpha = 1;
      // O sapo mora na pedra e pula para a folha. Quem vem beber o espanta.
      const age = t - bank.arrivedAt, k = moving ? (age >= 0 ? age : t + 115) % 208 : 115;
      const u = Math.max(0, Math.min(1, k / 8, (78 - k) / 10)), jump = u > 0 && u < 1;
      const x = Math.round(stone[0] + (pad[0] - stone[0]) * u), y = Math.round(stone[1] + (pad[1] - stone[1]) * u - 13 * Math.sin(Math.PI * u));
      const rows=frog[+jump];
      for (let j=0;j<rows.length;j++) for (let i=0;i<rows[j].length;i++) {
        const color=inks[rows[j][i]];
        if (color) { c.fillStyle=color; c.fillRect(x+i-4,y+j-rows.length,1,1); }
      }
      if (moving && k < 60) ring(c, x, y, k - 8);
      c.restore();
    }
    return {bob, ground, air};
  }

  function quarry(props, spots) {
    const stone = props.find(o => o.kind === 'blocks'), pick = props.find(o => o.kind === 'pickaxe'), [sun, hole] = spots.lizard;
    function angle(role,t,moving) {
      if (!moving) return 0;
      if (role === 'hoist') return .044*Math.sin(t*Math.PI/26);
      const k = t-pick.arrivedAt;
      if (!(k>=0 && k<30)) return 0;
      const beat = k%15;
      return beat<8 ? -.54*beat/8 : beat<11 ? -.54+.32*(beat-8) : .42*(15-beat)/4;
    }
    function ground(c,t) {
      c.save();
      // Rajadas baixas de pó junto às duas paredes, longe das barras da defesa.
      for (let i=0; i<34; i++) {
        const age = (t+i*23)%53;
        const x = (i%2 ? 134 : 18) + i*11%16 + age*.45;
        const y = 97+i*31%119 - age*.14 + Math.sin((age+i)/4);
        c.globalAlpha = .51*Math.sin(age*Math.PI/53);
        c.fillStyle = i%3 ? '#fff1bc' : '#ab6331';
        c.fillRect(Math.round(x),Math.round(y),1+i%3,1);
      }
      const k = t - pick.arrivedAt, age = k % 15 - 11;
      if (k < 30 && age >= 0) {
        c.globalAlpha = 1 - age / 5;
        for (let i = 0; i < 7; i++) {
          c.fillStyle = i % 2 ? '#ffefaf' : '#8f4829';
          c.fillRect(pick.x + 6 + Math.round((i - 3) * (age + 1) * .6), pick.y - 6 - age * (i % 3 + 2) + age * age, 1, 1);
        }
      }
      c.restore();
    }
    function air(c,t,moving) {
      // A lagartixa foge pelas lascas e volta depois da escalada.
      const elapsed = t - stone.arrivedAt;
      const k = moving ? (elapsed >= 0 ? elapsed % 196 : (t + 95) % 196) : 90;
      const u = Math.max(0, Math.min(1, k / 14, (80 - k) / 19)), run = u > 0 && u < 1;
      const x = sun[0] + (hole[0] - sun[0]) * u, y = sun[1] + (hole[1] - sun[1]) * u - 4 * Math.sin(Math.PI * u);
      c.save(); c.translate(Math.round(2 * x) / 2, Math.round(2 * y) / 2); c.scale(k < 61 ? -.5 : .5, .5);  // na grade da pintura
      const step = run ? k%2 : 0;
      c.fillStyle='#633f35'; c.globalAlpha=.43; c.fillRect(-5,2,11,1); c.globalAlpha=1;
      c.fillStyle='#14383e';
      for (let i=0;i<9;i++) c.fillRect(-3-i,Math.round(Math.sin(i*.55+(moving?t/5:0))*i*.23),1,i<4?2:1);
      for (const side of [-1,1]) {
        c.fillRect(-3+side*step,2*side,2,1); c.fillRect(2-side*step,2*side,2,1);
        c.fillRect(-4+side*step,3*side,2,1); c.fillRect(3-side*step,3*side,2,1);
      }
      c.fillRect(-4,-1,9,3); c.fillRect(3,-2,4,3);
      c.fillStyle='#248684'; c.fillRect(-3,-1,6,2); c.fillRect(4,-2,2,1);
      c.fillStyle='#a9ddb0'; c.fillRect(-2,-1,4,1);
      if (!moving || k%40!==8) { c.fillStyle='#ffdc66'; c.fillRect(5,-1,1,1); }
      c.restore();
    }
    return {angle,ground,air};
  }

  function cavern(props, spots) {
    const pool = props.find(o => o.kind === 'cavepool'), [perch, away] = spots.bat;
    // As gotas caem das estalactites, cada uma na vez dela, e abrem um anel miúdo na pedra.
    function ground(c, t) {
      ring(c, pool.x, pool.y, t - pool.sippedAt, '#bcffff');
      c.save(); c.fillStyle = '#a9f4f0';
      for (const [i, [x, y]] of spots.drips.entries()) {
        const age = (t + i * 37) % 97;
        if (age < 9) { c.globalAlpha = .85; c.fillRect(x, y + age * age * .5, .5, 1.5); }
        else if (age < 14) for (const side of [-1, 1]) { c.globalAlpha = .7 - (age - 9) * .13; c.fillRect(x + side * (age - 8) * .75, y + 41, 1, .5); }
      }
      c.restore();
    }
    const palette = {d:'#211932',v:'#574184',l:'#b499e8',g:'#ffe092',m:'#966eac'};
    const bat = [
      ['.......ll','..l..llvd','..d.lvvvd','.ddlvvvd','gddvvvvd','dddvvdvd','mvddvd.d','vd.d','d'],
      ['','..l','..d...ll','.dd.llvvl','gddlvvvvvd','dddvvvdvvd','mvddvd..d','vd.d','d'],
      ['','..l','..d','.dd','gddll','dddvvl','mvdvvvl','vddvdvvl','d.d.d.vd','.......d'],
      ['','..l','..d','.dd','vdd','dvl','dvl','dvd','vd','d'],
    ];
    function air(c,t,moving) {
      // O som dos passos antecipa o voo. O morcego volta à mesma estalactite.
      const age = t - pool.arrivedAt;
      const phase = moving ? (age >= 0 ? age % 256 : t % 256) : 0;
      const u = Math.min(1, phase / 68), flight = Math.sin(Math.PI * u);
      const x = perch[0] + (away[0] - perch[0]) * flight + 13 * Math.sin(2 * Math.PI * u);
      const y = perch[1] + (away[1] - perch[1]) * flight + 5 * Math.sin(4 * Math.PI * u);
      c.save(); c.translate(Math.round(2 * x) / 2, Math.round(2 * y) / 2);
      c.scale(.5, u === 0 || u === 1 ? -.5 : .5);  // na grade da pintura
      for (const side of [-1,1]) {
        c.save(); c.scale(side,1);
        // Meia silhueta espelhada. A membrana dobra entre os dedos da asa.
        const flying = u>0 && u<1;
        const wing = flying ? [0,1,2,1][phase%4] : 3;
        const rows = bat[wing];
        for (let j=0; j<rows.length; j++) {
          for (let i=0; i<rows[j].length; i++) {
            const ink = palette[rows[j][i]];
            if (ink) { c.fillStyle=ink; c.fillRect(i,j-5,1,1); }
          }
        }
        c.restore();
      }
      c.restore();
    }
    return {ground,air};
  }

  // A neve solta acompanha a rajada da chaminé. O lago continua firme para a defesa.
  function peak(props, spots) {
    const pool = props.find(o => o.kind === 'frozenpond'), snowman = props.find(o => o.kind === 'snowman');
    const [arm, post] = spots.bird, [chimney] = spots.smoke;
    const wind = t => Math.max(0, Math.sin(t * Math.PI / 48)) ** 3;
    function ground(c, t) {
      ring(c, pool.x, pool.y, t - pool.sippedAt, '#f4ffff');
      smoke(c, t, chimney, wind);
    }
    function air(c, t, moving) {
      const tick = moving ? t : 0, gust = wind(tick);
      if (gust > 0) {
        c.save(); c.fillStyle = '#fff'; c.globalAlpha = gust * .6;
        for (let i = 0; i < 34; i++) {
          const x = (i * 31 + tick * (2 + i % 3)) % 200 - 10, y = (i * 53 + tick + Math.round(3 * Math.sin(i + tick / 4))) % 300;
          c.fillRect(x, y, .5 + Math.round(gust * (i % 5)) / 2, .5);
        }
        c.restore();
      }
      // O passarinho vai do braço do boneco ao alto da placa, longe do miolo da luta. Quem chega o espanta.
      const phase = tick % 176, trip = Math.max(0, Math.min(1, (phase - 38) / 42, (156 - phase) / 42));
      const u = (1 - Math.cos(trip * Math.PI)) / 2, age = moving ? (tick - snowman.arrivedAt) / 32 : -1;
      const lift = age >= 0 && age < 1 ? Math.sin(age * Math.PI) * (1 - u) : 0;
      const x = arm[0] * (1 - u) + post[0] * u + Math.sin(Math.PI * u) * 9 - lift * 7, y = arm[1] * (1 - u) + post[1] * u - lift * 15;
      const flap = lift > 0 || (trip > 0 && trip < 1);
      bird(c, x, y, phase < 100 ? 1 : -1, flap ? tick : null, ['#162641', '#e28344', '#e28344', '#fff8d2', '#375b83', '#9ac1d6']);
    }
    return {ground, air};
  }

  // O Abismo respira pela fenda: a chama fria sobe entre os arcos da ponte.
  function abyss(props, spots) {
    return {air: (c, t, moving) => { if (moving) embers(c, t, spots.wisps, ['#e6dcff', '#a58cff', '#6a58d8']); }};
  }

  // A Cidadela: as pombas descem do altar para beber nos laguinhos, a glicínia solta pétalas e o piso guarda fagulhas de luz.
  function citadel(props, spots) {
    const altar = props.find(o => o.kind === 'statue'), [perch, ...pools] = spots.doves, dove = ['#4d4870', '#fdfbff', '#e59a4c', '#ffffff', '#d9d4ee', '#ffffff'];
    const at = (t, i) => (t + 40 + i * 118) % 236;
    function ground(c, t) {
      for (const [i, [x, y]] of pools.entries()) for (const drink of [138, 166]) ring(c, x + (i ? 3 : -3), y + 2, at(t, i) - drink, '#eaf4ff');
    }
    function air(c, t, moving) {
      const tick = moving ? t : 0;
      if (moving) {
        falling(c, t, spots.petals, ['#c9a2ea', '#e7d0f8', '#a883d4'], 26);
        c.save();
        for (const [i, [x, y]] of spots.motes.entries()) {
          const age = (t + i * 41) % 150, u = age / 150, py = Math.round(2 * (y - 13 * u)) / 2, px = Math.round(2 * (x + 3 * Math.sin(age / 13))) / 2;
          c.globalAlpha = Math.sin(Math.PI * u) * (.72 + .28 * Math.sin(age / 3)); c.fillStyle = '#ffd98a'; c.fillRect(px - .5, py, 1.5, .5); c.fillRect(px, py - .5, .5, 1.5);
          c.fillStyle = '#fffbe6'; c.fillRect(px, py, .5, .5);
        }
        c.restore();
      }
      const scare = moving ? (t - altar.arrivedAt) / 30 : -1, up = scare >= 0 && scare < 1 ? Math.sin(scare * Math.PI) : 0;
      for (const [i, [px, py]] of pools.entries()) {
        const k = at(tick, i), trip = Math.max(0, Math.min(1, (k - 92) / 32, (232 - k) / 32)), u = (1 - Math.cos(trip * Math.PI)) / 2;
        const hx = perch[0] + (i ? 5 : -5), lift = up * (1 - u), away = i ? 1 : -1, fly = lift > 0 || (trip > 0 && trip < 1);
        const x = hx + (px - hx) * u + 8 * away * lift, y = perch[1] + (py - perch[1]) * u - 9 * Math.sin(Math.PI * u) - 14 * lift;
        bird(c, x, y, (k < 178) === !i ? 1 : -1, fly ? tick : null, dove, trip === 1 && (k % 28 > 20) ? 2 : 0);
      }
    }
    return {ground, air};
  }

  // Cada ave tem dois pousos: cisca num, voa até o outro e volta.
  function flock(c, t, perches, inks) {
    for (let i = 0; i < perches.length; i += 2) {
      const k = (t + i * 67) % 260, back = k >= 130, [from, to] = back ? [perches[i + 1], perches[i]] : [perches[i], perches[i + 1]];
      const go = Math.max(0, (k % 130 - 104) / 26), u = (1 - Math.cos(go * Math.PI)) / 2;
      bird(c, from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u - 12 * Math.sin(Math.PI * u), to[0] < from[0] ? 1 : -1, go ? t : null, inks, k % 26 > 19 ? 2 : 0);
    }
  }
  // Os lugares de vida simples: cada marca da receita diz onde sobe a fumaça, cai a folha, ronda a borboleta e pousa a ave.
  function everyday(leaves, fowl) {
    return (props, spots) => ({
      ground(c, t) {
        for (const o of props) if (o.kind === 'pond') ring(c, o.x, o.y, t - o.sippedAt, '#dffcff');
        for (const p of spots.smoke || []) smoke(c, t, p);
      },
      air(c, t, moving) {
        if (moving && spots.leaves) falling(c, t, spots.leaves, leaves, 12);
        butterflies(c, moving ? t : 0, spots.butterflies || []);
        flock(c, moving ? t : 0, spots.birds || [], fowl);
      }});
  }

  const LIFE = {vulcao: volcano, bosque: woodland, dunas: desert, geleira: glacier, pantano: marsh, pedreira: quarry, gruta: cavern, pico: peak, abismo: abyss, cidadela: citadel, rancho: everyday(),
    feira: everyday(null, ['#3a3a58', '#a9b0c8', '#e0a070', '#d6dbe8', '#7d86a6', '#5a6288']),
    campo: everyday(['#7f9a58', '#a8553c', '#58805a'], ['#3a2a30', '#b5835a', '#e6b45a', '#ecd6b0', '#7a5240', '#5a3a34']),
    arena: everyday(['#d8524a', '#4f78c4', '#f0e2c4']),
    forte: everyday(['#5f8a62', '#b08a48', '#4a7466'], ['#141428', '#34365a', '#c9a24a', '#4a4e78', '#24264a', '#5c6494']),
    praia: everyday(null, ['#3c4668', '#ffffff', '#f0a040', '#ffffff', '#b9c4dc', '#4a5478']),
    praca: (props, spots) => petSquare.life(props, spots, ring, moth)};

  function compile(plan, atlas, key) {
    const { rects, assets, layers, streams } = plan;
    const buffer = (w, h) => {
      const cv = document.createElement('canvas');
      cv.width = w; cv.height = h;
      const ctx = cv.getContext('2d');
      ctx.imageSmoothingEnabled = false;
      return ctx;
    };
    function put(c, id, x, y) {
      const [sx, sy, w, h] = rects[id];
      c.drawImage(atlas, sx, sy, w, h, x, y, w, h);
    }
    // A base do gomo fica presa. A ponta se desloca em passos inteiros.
    function part(c, p, t, phase, push = 0) {
      const file = p.frames && t != null ? p.frames[t % p.frames.length] : p.file;  // a chama do braseiro vai com a peça
      const [x, y] = p.at, [sx, sy, w, h] = rects[file];
      if (!p.amplitude || t == null) { put(c, file, x, y); return; }
      const bend = Math.sin((t + p.phase + phase) * 2 * Math.PI / p.period) * p.amplitude + push;
      const pivot = Math.max(1, p.pivot[1]);
      let start = 0, dx = Math.round(bend);
      for (let j = 1; j <= h; j++) {
        const shift = Math.round(bend * Math.max(0, 1 - j / pivot));
        if (shift === dx && j < h) continue;
        c.drawImage(atlas, sx, sy + start, w, j - start, x + dx, y + start, w, j - start);
        start = j; dx = shift;
      }
    }
    const [width, height] = plan.size, sx = 188 / width, sy = 300 / height, dense = width / 376;  // `dense`: 1, ou 2 na pintura com o dobro dos pixels
    const floor = buffer(...plan.size), mobile = layers.filter(p => p.amplitude);
    const lights = plan.instances.filter(([id]) => assets[id].role === 'glow');
    // Cada clarão diz a cor e o alcance. O brilho e a noite usam a mesma lista.
    const lit = lights.map(([id, x, y], i) => [x * sx, y * sy, ...assets[id].light, i * .37]);
    // Neve acumulada e degelo ficam sob os pés. Só os volumes entram na fila de profundidade.
    function base() {
      for (const p of layers) if (!p.amplitude) part(floor, p, null, 0);
      // Parada, a água e a chama são as da pintura, sem a neve que cobriu o terreno.
      for (const s of streams) put(floor, s.frames[0], ...s.at);
      for (const [id,x,y] of plan.instances) {
        const obj = assets[id];
        if (obj.role !== 'ground') continue;
        floor.save(); floor.translate(x-obj.anchor[0], y-obj.anchor[1]);
        for (const p of obj.parts) part(floor, p, null, 0);
        floor.restore();
      }
    }
    base();
    // Outra luz, com cada peça no mesmo lugar do atlas: a silhueta e o caminho não mudam.
    function repaint(other) { atlas = other; floor.clearRect(0, 0, width, height); base(); }
    const rig = plan.instances.filter(([id]) => ['hoist','tool','float'].includes(assets[id].role));
    const props = plan.instances.filter(([id]) => !['glow','ground','hoist','tool','float'].includes(assets[id].role)).map(([id, x, y], i) => {
      const obj = assets[id], [ax, ay] = obj.anchor;
      // Máscara em unidades lógicas, com a mesma origem inteira de petMaskCovers.
      const left = Math.floor((x - ax) * sx), top = Math.floor((y - ay) * sy);
      const extent = n => Math.max(...obj.parts.map(p => p.at[n] + rects[p.file][2 + n]));
      const mask = buffer(Math.ceil(extent(0) * sx) + 1, Math.ceil(extent(1) * sy) + 1);
      mask.scale(sx, sy); mask.translate(x - ax - left / sx, y - ay - top / sy);
      for (const p of obj.parts) part(mask, p, null, 0);
      // Cada fruta tem o seu lugar no pé: quem colhe leva uma, e ela volta depois.
      const fruits = obj.parts.filter(p => p.role === 'fruit').map((p, n) => {
        const [, , w, h] = rects[p.file];
        return { id: `${id}-${n + 1}`, x: (x - ax + p.at[0] + w / 2) * sx, y: (y - ay + p.at[1] + h / 2) * sy, visible: true,
          draw: (c, px, py) => { c.save(); c.translate(Math.round(2 * px) / 2, Math.round(2 * py) / 2); c.scale(sx, sy); put(c, p.file, -(w >> 1), -(h >> 1)); c.restore(); } };
      });
      return { kind: obj.role, x: x * sx, y: y * sy, r: i * 7, obj, left, top, mask: mask.canvas, fruits,
        approach: obj.approach && [obj.approach[0] * sx, obj.approach[1] * sy], climbHeight: obj.climb,
        // Para se esconder, os pés vão para trás da peça. No banco, eles ficam no assento.
        approachByAct: { ...(obj.hide && { esconder: [obj.hide[0] * sx, obj.hide[1] * sy] }), ...(obj.role === 'bench' && { sentar: [x * sx, y * sy - 4] }) } };
    });
    for (const {role, point: [x, y], approach} of plan.contacts) {
      props.push({kind: role, x: x * sx, y: y * sy, contact: [x * sx, y * sy],
        approach: approach && [approach[0] * sx, approach[1] * sy]});
    }

    // As camadas que ninguém vê: por onde cada monstro vem, de onde ele sai, onde um bichinho aparece e as marcas da vida local.
    const at = ([x, y]) => [x * sx, y * sy];
    const routes = plan.routes?.map((way, i) => ({ pts: way.map(at), kind: plan.spawns.monsters[i].kind }));
    const homes = plan.spawns?.pets.map(at);
    const spots = Object.fromEntries(Object.entries(plan.marks || {}).map(([name, list]) => [name, list.map(at)]));
    const loot = plan.loot && { crate: at(plan.loot.crate), pile: at(plan.loot.pile), narrow: plan.loot.narrow };
    const life = LIFE[key]?.(props, spots);
    function ground(c, t, moving) {
      c.save(); c.scale(sx, sy);
      c.drawImage(floor.canvas, 0, 0);
      // A luz nasce nos pontos da pintura, sem deslocar a base de pedra ou a água.
      for (const [i, [id, x, y]] of lights.entries()) {
        const {anchor, parts} = assets[id];
        c.save(); c.translate(x - anchor[0], y - anchor[1]);
        c.globalCompositeOperation = 'screen';
        c.globalAlpha = moving ? .61 + .29 * Math.sin(t * .31 + i * 2.7) : .6;
        for (const p of parts) part(c, p, null, 0);
        c.restore();
      }
      // O apoio é o pivô da corda ou do cabo. Nenhuma das peças bloqueia o caminho.
      for (const [id,x,y] of rig) {
        const {anchor,parts,role} = assets[id];
        c.save(); c.translate(x,y);
        if (role === 'float') { c.scale(dense, dense); life.bob(c, t, moving, id); c.scale(1 / dense, 1 / dense); }
        else c.rotate(life.angle(role, t, moving));
        c.translate(-anchor[0],-anchor[1]);
        for (const p of parts) part(c,p,null,0);
        c.restore();
      }
      if (moving) for (const s of streams) put(c, s.frames[Math.floor(t * s.fps / 8) % s.frames.length], ...s.at);
      for (const p of mobile) part(c, p, moving ? t : null, 0);
      c.restore();
      if (moving) life?.ground?.(c, t);
    }
    function draw(c, o, t, moving) {
      const [ax, ay] = o.obj.anchor;
      // Quem passa rente deita as flores para o lado. O galho cede quando alguém puxa a fruta.
      const age = t - o.tuggedAt, push = !moving ? 0 : o.kind === 'flower' ? petPracaPush(o.x, o.y, 9) : age >= 0 && age < 10 ? 2.6 * Math.sin(age * 1.35) * (1 - age / 10) : 0;
      let n = 0;
      c.save(); c.scale(sx, sy); c.translate(o.x / sx - ax, o.y / sy - ay);
      for (const p of o.obj.parts) {
        if (p.role === 'fruit' && (o.pickedUntil > t || !o.fruits[n++].visible)) continue;
        part(c, p, moving ? t : null, o.r, push * dense);
      }
      c.restore();
    }
    // O lugar inteiro parado, para as telas que mostram só uma foto dele.
    function still(c) {
      ground(c, 0, false);
      for (const o of props.filter(o => o.obj).sort((a, b) => a.y - b.y)) draw(c, o, 0, false);
    }
    // Caminhos em células de dois pixels lógicos. Escolhe o ponto acessível mais próximo
    // do alvo (por exemplo, a beira do poço). Não altera postos nem trajetórias de defesa.
    const grid = buffer(94, 150);
    grid.scale(sx / 2, sy / 2); put(grid, plan.collision, 0, 0);
    grid.fillStyle = '#000';
    for (const o of props) if (o.obj) {
      const [rx, ry] = o.obj.radius;
      grid.beginPath(); grid.ellipse(o.x / sx, o.y / sy, rx + 1.5 / sx, ry + 1 / sy, 0, 0, Math.PI * 2); grid.fill();
    }
    const pixels = grid.getImageData(0, 0, 94, 150).data;
    function open(k) {
      return k % 94 >= 6 && k % 94 <= 87 && k >= 94 * 22 && k < 94 * 139 && pixels[4*k] > 128;
    }
    function path(a, target) {
      const cell = (x, y) => Math.max(0, Math.min(149, Math.round((y + 23) / 2))) * 94 + Math.max(0, Math.min(93, Math.round((x + 11) / 2)));
      const origin = cell(a.x, a.y), goal = cell(target.x, target.y);
      let start = origin;
      if (!open(start)) { // Pode ter chegado da borda ou de um posto no mato.
        let nearest = Infinity;
        for (let k = 0; k < 94 * 150; k++) if (open(k)) {
          const d = (k % 94 - origin % 94) ** 2 + (Math.floor(k / 94) - Math.floor(origin / 94)) ** 2;
          if (d < nearest) { start = k; nearest = d; }
        }
      }
      const prev = new Int16Array(94 * 150).fill(-1), queue = [start];
      let best = start, score = Infinity;
      prev[start] = start;
      for (let n = 0; n < queue.length; n++) {
        const v = queue[n], x = v % 94, y = Math.floor(v / 94);
        const dist = (x - goal % 94) ** 2 + (y - Math.floor(goal / 94)) ** 2;
        if (dist < score) { best = v; score = dist; }
        if (!dist) break;
        for (const k of [v-1, v+1, v-94, v+94, v-95, v-93, v+93, v+95]) {
          if (prev[k] !== -1 || !open(k)) continue;
          prev[k] = v; queue.push(k);
        }
      }
      const steps = [];
      for (let v = best; v !== start; v = prev[v]) {
        if (v === best || v - prev[v] !== prev[v] - prev[prev[v]]) steps.push([v % 94 * 2 - 11, Math.floor(v / 94) * 2 - 23]);
      }
      if (origin !== start) steps.push([start % 94 * 2 - 11, Math.floor(start / 94) * 2 - 23]);
      return steps;
    }
    const free = (x, y) => open(Math.round(y / 2) * 94 + Math.round(x / 2));  // há chão livre debaixo deste pé?
    return {props, ground, draw, still, repaint, path, free, routes, homes, loot, lights: lit, air: life?.air};
  }
  // A Arena também pode estar aberta fora do mapa, inclusive com a animação parada.
  function whenReady(key, redraw) {
    if (!get(key)) cache.get(key)?.ready.then(() => { if (cache.get(key)?.scene) redraw(); });
  }
  return {get, stain, bush, whenReady, light: name => { fixed = name; }};
})();
