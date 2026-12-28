// As poses dos bichinhos. Cada ação diz, em cada quadro, o que o corpo faz em poucos canais (a altura, o avanço, a cabeça, a cauda,
// as patas, a cara), e o esqueleto de cada família traduz isso para os ossos dela. Uma ação nova vale para todos de uma vez, e a
// família que faz do jeito dela (o bote da serpente, a marretada do golem) tem a versão dela em OWN.
// As medidas são em pixels da pintura num bichinho de 50 de altura: cada um multiplica pelo tamanho dele.
const petMoves = (() => {
  const { clamp, mix } = petBones, PI = Math.PI, sin = u => Math.sin(u * 2 * PI), cos = u => Math.cos(u * 2 * PI);
  const ease = t => t * t * (3 - 2 * t), up = t => Math.sin(PI * clamp(t, 0, 1));
  function key(list, k) {  // o valor entre quadros-chave [quadro, valor], assentando macio em cada um
    let i = list.findIndex(q => q[0] > k);
    if (i < 0) return list.at(-1)[1];
    if (!i) return list[0][1];
    const [a, x] = list[i - 1], [b, y] = list[i];
    return x + (y - x) * ease((k - a) / (b - a));
  }
  const keys = (table, k) => Object.fromEntries(Object.entries(table).map(([c, list]) => [c, key(list, k)]));
  function stride(u, A, L) {  // a sola: metade do tempo no chão, indo para trás; na outra metade, no ar, indo para a frente
    u = ((u % 1) + 1) % 1;
    if (u < .5) return [mix(A, -A, u * 2), 0];
    const k = (u - .5) * 2;
    return [mix(-A, A, ease(k)), -L * Math.sin(PI * k)];
  }
  const gait = (u, A, L) => leg => stride(u + leg.phase, A, L);  // cada pata no tempo dela
  const leap = (back, front, lift = 0) => leg => [mix(back, front, (leg.fore + 1) / 2), lift];  // no ar: as de trás ficam, as da frente vão

  // Os canais: dx o avanço, up o pulo, sq o corpo que achata (-) ou estica (+), pitch o tronco (+ mergulha, - empina), lean o
  // corpo todo, roll a cambalhota (em voltas), hx hy head a cabeça, tail wave at a cauda, ears a orelha (+ em pé, - para trás),
  // arm os braços (- para a frente), arms os braços abertos (+ para cima), wing a asa (+ para cima), legs as patas, wind o laço ao vento.
  // n: quantos quadros; ms: quanto dura cada um; loop: se repete; hit: o quadro do golpe ou do contato
  const ACTS = {
    idle: { n: 8, ms: 250, loop: true, f: u => ({ sq: .014 * sin(u), hy: .8 * sin(u - .12), tail: .10 * sin(u), wave: .16, at: u, ears: .05 * sin(u - .3), arm: .05 * sin(u), wing: .06 * sin(u), wind: .1 }) },
    walk: { n: 8, ms: 125, loop: true, f: u => ({ up: .7 - .7 * cos(u * 2), hy: .8 * cos(u * 2 - .12), hx: .4 * sin(u * 2), head: .04 * sin(u), pitch: .02 * sin(u * 2), roll2: .03 * sin(u), tail: .1, wave: .3, at: u, ears: .16 * cos(u * 2 - .2), legs: gait(u, 4, 3.4), arm: .5 * sin(u), swing: 1, wing: .1 * sin(u * 2), wind: .5 }) },
    run: { n: 6, ms: 100, loop: true, f: u => ({ up: 1.6 - 1.9 * cos(u), pitch: .08 * sin(u + .1), hy: 1.2 * cos(u - .15), hx: 1.5, lean: .08, roll2: .04 * sin(u), tail: -.35, wave: .3, at: u, ears: -.45 + .2 * cos(u), legs: gait(u, 7, 5), arm: .9 * sin(u), swing: 1, wing: .5 + .4 * sin(u), wind: 1, sq: .03 * sin(u), eyes: 'aberta' }) },
    attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({
      ...keys({ dx: [[0, 0], [2, -6], [4, 17], [5, 16], [7, 2], [9, 0]], up: [[2, 0], [3, 7], [4, 3], [5, 0], [6, 5], [7, 0]], sq: [[0, 0], [2, -.15], [3, .04], [5, -.1], [6, .04], [7, -.05], [9, 0]], pitch: [[0, 0], [2, .12], [3, -.18], [4, .12], [6, .03], [8, 0]],
        hx: [[0, 0], [2, -2], [4, 4], [6, 0]], hy: [[0, 0], [2, 3], [3, -1], [4, 2], [6, 0]], head: [[0, 0], [2, .16], [3, -.2], [4, .1], [6, 0]], ears: [[0, 0], [2, -.6], [4, -.5], [8, .1], [9, 0]], tail: [[0, 0], [2, .5], [4, -.6], [7, .1], [9, 0]], arm: [[0, 0], [2, .9], [4, -1.6], [6, -.4], [8, 0]], wind: [[0, .2], [3, 1.4], [6, 1], [8, .2]] }, k),
      legs: k === 3 ? leap(-7, 7, -4) : k === 4 ? leap(-5, 6, -1) : k === 6 ? leap(1, 2, -3) : null, eyes: 'brava', mouth: k > 2 && k < 6 }) },
    critical: { n: 12, ms: 90, hit: 6, f: (u, k) => ({
      ...keys({ dx: [[0, 0], [3, -9], [6, 21], [7, 20], [9, 3], [11, 0]], up: [[3, 0], [4, 9], [5, 11], [6, 4], [7, 0], [8, 6], [9, 0]], sq: [[0, 0], [3, -.22], [4, .1], [7, -.16], [8, .05], [9, -.05], [11, 0]], pitch: [[0, 0], [3, .16], [4, -.28], [6, .2], [8, 0]],
        hx: [[0, 0], [3, -3], [6, 5], [8, 0]], hy: [[0, 0], [3, 4], [4, -2], [6, 3], [8, 0]], head: [[0, 0], [3, .2], [4, -.3], [6, .16], [8, 0]], ears: [[0, 0], [3, -.8], [6, -.6], [9, .2], [11, 0]], tail: [[0, 0], [3, .7], [6, -.8], [9, .1], [11, 0]], arm: [[0, 0], [3, 1.3], [6, -2], [8, -.4], [10, 0]], wind: [[0, .2], [4, 1.8], [8, 1], [10, .2]] }, k),
      legs: k === 4 || k === 5 ? leap(-8, 8, -5) : k === 6 ? leap(-6, 7, -1) : k === 8 ? leap(1, 2, -4) : null, eyes: 'brava', mouth: k > 3 && k < 8, glow: k > 1 && k < 7 }) },
    power: { n: 13, ms: 90, hit: 8, f: (u, k) => ({
      ...keys({ up: [[0, 0], [3, 0], [6, 5], [7, 6], [8, 2], [9, 0]], sq: [[0, 0], [2, -.14], [6, .05], [8, -.12], [10, 0]], pitch: [[0, 0], [3, .06], [7, -.16], [8, .12], [11, 0]], hy: [[0, 0], [3, 3], [7, -3], [8, 2], [11, 0]], head: [[0, 0], [3, .12], [7, -.24], [8, .14], [11, 0]],
        dx: [[6, 0], [7, -3], [8, 7], [10, 0]], ears: [[0, 0], [3, -.4], [7, .3], [8, -.5], [12, 0]], tail: [[0, 0], [6, .5], [8, -.5], [12, 0]], arms: [[0, 0], [3, .4], [7, 2.2], [8, .3], [11, 0]], arm: [[7, 0], [8, -1.6], [11, 0]], wind: [[0, .2], [6, 1.6], [9, 1.2], [12, .2]] }, k),
      dx2: k > 1 && k < 7 ? (k % 2 ? .6 : -.6) : 0, legs: k > 4 && k < 8 ? leap(-1, 1, 0) : null, eyes: k < 7 ? 'brava' : 'aberta', mouth: k > 6 && k < 11, glow: k > 1 && k < 10 }) },
    hurt: { n: 6, ms: 90, f: (u, k) => ({
      ...keys({ dx: [[0, -3], [1, -7], [3, -5], [5, 0]], up: [[0, 0], [1, 3], [2, 0]], sq: [[0, .03], [1, .05], [2, -.12], [5, 0]], pitch: [[0, -.12], [1, -.18], [3, 0]], head: [[0, -.18], [1, -.3], [3, .06], [5, 0]], hy: [[0, 0], [2, 2], [5, 0]], hx: [[0, -1], [1, -2], [3, 0]], ears: [[0, -.3], [1, -.7], [4, 0]], arm: [[0, .4], [1, 1], [4, 0]], arms: [[0, .4], [1, .9], [4, 0]], tail: [[0, .2], [1, .5], [4, 0]], wing: [[0, .5], [1, 1], [4, 0]] }, k),
      legs: k === 1 ? leap(1, 4, -2) : null, eyes: k < 5 ? 'dor' : 'aberta', mouth: k < 3, flash: k === 0, wind: -.6 }) },
    dodge: { n: 7, ms: 80, f: (u, k) => ({
      ...keys({ dx: [[0, 0], [2, -11], [4, -11], [6, 0]], up: [[0, 0], [1, 5], [2, 6], [3, 0], [5, 3], [6, 0]], sq: [[0, -.1], [1, .05], [3, -.12], [6, 0]], pitch: [[0, 0], [2, -.14], [4, .04], [6, 0]], lean: [[0, 0], [2, -.16], [4, 0]], head: [[0, 0], [2, .14], [6, 0]], ears: [[0, 0], [2, .3], [6, 0]], tail: [[0, 0], [2, .4], [6, 0]], arms: [[0, 0], [2, .8], [5, 0]] }, k),
      legs: k === 1 || k === 2 ? leap(-2, 5, -3) : null, eyes: 'aberta', wind: k < 4 ? -1.2 : .2 }) },
    eat: { n: 8, ms: 125, loop: true, f: (u, k) => ({ pitch: .1, head: [.3, .42, .42, .34, .42, .34, .42, .3][k], hy: [4, 7, 7, 5, 7, 5, 7, 5][k], hx: 2, tail: .1 * sin(u * 2), wave: .2, at: u, ears: -.1, arm: -.5, eyes: 'feliz', mouth: k % 2 === 0 }) },
    drink: { n: 8, ms: 125, hit: 4, f: (u, k) => ({ ...keys({ pitch: [[0, 0], [3, .16], [6, .16], [7, .04]], head: [[0, 0], [3, .5], [6, .5], [7, .1]], hy: [[0, 0], [3, 9], [6, 9], [7, 1]], hx: [[0, 0], [3, 3], [6, 3], [7, 0]] }, k), tail: .12 * sin(u * 2), wave: .1, at: u, ears: -.15, eyes: k > 2 && k < 7 ? 'feliz' : 'aberta', mouth: k === 3 || k === 5 }) },
    pick: { n: 8, ms: 125, hit: 4, f: (u, k) => ({ ...keys({ pitch: [[0, 0], [3, -.24], [5, -.24], [7, 0]], head: [[0, 0], [3, -.34], [5, -.34], [7, 0]], hy: [[0, 0], [3, -4], [5, -4], [7, 0]], hx: [[0, 0], [3, 2], [7, 0]], arm: [[0, 0], [3, -2.3], [5, -2.3], [7, -.6]], wing: [[0, 0], [3, .8], [7, 0]], up: [[1, 0], [3, 2], [5, 2], [7, 0]], sq: [[0, 0], [1, -.08], [3, .06], [6, -.04], [7, 0]] }, k), ears: .2, tail: .2, eyes: 'aberta', mouth: k > 2 && k < 6 }) },
    sleep: { n: 6, ms: 420, loop: true, f: u => ({ low: 1, sq: -.08 + .025 * sin(u), head: .14, hy: 8 + .6 * sin(u - .1), hx: 1, ears: -.35, tail: -.3, wave: .05, at: u, arm: .15, eyes: 'dorme' }) },
    happy: { n: 8, ms: 125, loop: true, f: u => { const j = Math.max(0, Math.sin(u * 4 * PI)); return { up: 7 * j, sq: j > .1 ? .05 : -.1, hy: -1.5 * j, head: -.1 * sin(u), tail: .4 + .3 * sin(u * 2), wave: .5, at: u * 2, ears: .4 * j - .1, arms: 1.7 + .4 * sin(u * 2), wing: .9 + .7 * sin(u * 2), legs: j > .3 ? leap(-2, 2.5, 0) : null, wind: .7, eyes: 'feliz', mouth: j > .3 }; } },
    victory: { n: 12, ms: 110, loop: true, f: (u, k) => { const j = k < 6 ? up(k / 5) : 0, w = k >= 6; return { up: 11 * j, sq: k === 0 || k === 6 ? -.16 : j > .1 ? .06 : -.02, roll: 0, head: w ? -.16 : 0, pitch: w ? -.08 : -.06 * j, hy: w ? -1 : 0, tail: .5, wave: .5, at: u * 3, ears: .35, arms: w ? 2.3 + .2 * sin(u * 4) : 2, arm: 0, wing: w ? .7 : 1.4 * j, legs: j > .2 ? leap(-3, 3, 0) : null, wind: .9, eyes: 'feliz', mouth: k < 9 }; } },
    defeat: { n: 8, ms: 110, f: (u, k) => ({ ...keys({ lean: [[0, 0], [2, -.3], [4, -1.4], [5, -1.25], [6, -1.45], [7, -1.45]], up: [[0, 0], [1, 5], [3, 4], [4, 0], [5, 2], [6, 0]], dx: [[0, 0], [1, 3], [4, 19], [7, 21]], head: [[0, -.1], [4, .1], [7, .05]], ears: [[0, -.3], [7, -.5]], arms: [[0, .4], [4, 1], [7, .5]], tail: [[0, .3], [2, 0]], trail: [[1, 0], [4, 1]] }, k), lie: k > 3, loose: k > 1, eyes: k < 2 ? 'dor' : 'zonza', mouth: k < 4 }) },
    guard: { n: 4, ms: 160, loop: true, f: u => ({ sq: -.12 + .012 * sin(u), dx: -1, hy: 3, head: .12, ears: -.5, tail: -.3, wave: .08, at: u, arm: -1.3, armf: -1.1, wing: .5, eyes: 'brava' }) },
    watch: { n: 8, ms: 250, loop: true, f: (u, k) => ({ sq: .012 * sin(u), hy: -1.5, head: k > 1 && k < 6 ? -.12 : .02, hx: k > 1 && k < 6 ? 1 : 0, ears: .3, tail: .15, wave: .12, at: u, eyes: 'aberta', look: k > 1 && k < 6 ? 1 : 0 }) },
    angry: { n: 6, ms: 100, loop: true, f: (u, k) => ({ dx2: k % 2 ? .6 : -.6, sq: -.05, pitch: .06, lean: .05, hy: 1.5, head: .1, ears: -.7, tail: .3, wave: .25, at: u * 2, arm: k % 2 ? .3 : .1, arms: .35, wing: .4, legs: leg => leg.i === 1 && k < 3 ? [0, -2.5] : [0, 0], eyes: 'brava', mouth: k < 4 }) },
    sad: { n: 6, ms: 320, loop: true, f: u => ({ sq: -.05 + .014 * sin(u), hy: 4 + .6 * sin(u), head: .2, pitch: .03, ears: -.55, tail: -.45, wave: .04, at: u, arm: .12, eyes: 'triste' }) },
    // -- a vida à toa: o que ele faz quando ninguém pediu nada
    sit: { n: 8, ms: 250, loop: true, f: u => ({ seat: 1, sq: .012 * sin(u), hy: .7 * sin(u - .12), tail: -.25, wave: .3, at: u, ears: .06 * sin(u * 2), eyes: 'aberta' }) },
    look: { n: 14, ms: 140, f: (u, k) => ({ ...keys({ head: [[0, 0], [2, -.1], [5, -.1], [7, .12], [11, .12], [13, 0]], hx: [[0, 0], [2, 1.5], [5, 1.5], [7, -2.5], [11, -2.5], [13, 0]], hy: [[0, 0], [2, -1], [11, -1], [13, 0]] }, k), look: k > 1 && k < 6 ? 1 : k > 6 && k < 12 ? -1 : 0, ears: .2, tail: .08, wave: .15, at: u * 2 }) },
    sniff: { n: 10, ms: 120, f: (u, k) => ({ ...keys({ pitch: [[0, 0], [3, .14], [7, .14], [9, 0]], hy: [[0, 0], [3, 6], [7, 6], [9, 0]], hx: [[0, 0], [3, 3], [7, 4], [9, 0]], head: [[0, 0], [3, .24], [7, .24], [9, 0]] }, k), dx2: k > 2 && k < 8 ? (k % 2 ? .5 : -.5) : 0, ears: .1, tail: .25, wave: .25, at: u * 2 }) },
    shake: { n: 10, ms: 80, f: (u, k) => { const s = k < 9 ? (k % 2 ? 1 : -1) * Math.sin(PI * k / 9) : 0; return { head: .34 * s, hx: 1.6 * s, roll2: .06 * -s, ears: .9 * s, tail: .6 * -s, arms: .4 * Math.abs(s), wing: .5 * Math.abs(s), wind: 1.2 * s, eyes: k < 9 ? 'dorme' : 'aberta' }; } },
    scratch: { n: 12, ms: 90, f: (u, k) => { const on = k > 1 && k < 11, j = k % 2; return { seat: on ? .7 : .2, head: on ? .2 + .08 * j : 0, hx: on ? -1 : 0, hy: on ? 2 + j * .6 : 0, ears: on ? .3 * (j ? 1 : -1) : 0, legs: leg => on && leg.i === 0 ? [7, -13 + 3 * j] : [0, 0], arm: on ? -2.2 + .5 * j : 0, tail: .2, wave: .3, at: u * 2, eyes: on ? 'feliz' : 'aberta' }; } },
    yawn: { n: 12, ms: 130, f: (u, k) => ({ ...keys({ head: [[0, 0], [4, -.34], [8, -.34], [11, 0]], hy: [[0, 0], [4, -3], [8, -3], [11, 0]], sq: [[0, 0], [2, -.05], [5, .05], [9, .03], [11, 0]], ears: [[0, 0], [5, -.5], [11, 0]], arms: [[0, 0], [5, 1.4], [8, 1.4], [11, 0]] }, k), eyes: k > 2 && k < 11 ? 'dorme' : 'meia', mouth: k > 2 && k < 9, tail: .1, wave: .1, at: u }) },
    stretch: { n: 12, ms: 130, f: (u, k) => ({ ...keys({ pitch: [[0, 0], [4, .3], [7, .3], [11, 0]], hy: [[0, 0], [4, 2], [7, 2], [11, 0]], hx: [[0, 0], [4, 3], [7, 4], [11, 0]], head: [[0, 0], [4, -.34], [7, -.34], [11, 0]], dx: [[0, 0], [4, -4], [7, -4], [11, 0]], tail: [[0, 0], [4, .5], [7, .5], [11, 0]], arms: [[0, 0], [5, 2.4], [8, 2.4], [11, 0]], sq: [[0, 0], [5, .07], [8, .07], [11, 0]] }, k), legs: k > 2 && k < 9 ? leg => leg.fore > 0 ? [6, 0] : [0, 0] : null, eyes: k > 2 && k < 9 ? 'feliz' : 'aberta', ears: -.2 }) },
    talk: { n: 6, ms: 125, loop: true, f: (u, k) => ({ sq: .02 * sin(u * 2), head: .06 * sin(u), hy: -.8 * Math.abs(sin(u)), ears: .12 * sin(u * 2), arm: -.4 + .3 * sin(u), tail: .2, wave: .25, at: u, eyes: 'aberta', mouth: [1, 0, 1, 1, 0, 0][k] === 1 }) },
    pet: { n: 8, ms: 160, loop: true, f: u => ({ sq: -.05 + .02 * sin(u), head: .16 + .05 * sin(u), hy: 1.5 + sin(u), hx: .8 * sin(u), ears: -.3, tail: .3, wave: .6, at: u * 2, arms: .3, eyes: 'feliz' }) },
    dance: { n: 8, ms: 125, loop: true, f: u => { const s = sin(u), j = Math.abs(s); return { up: 4 * j, dx: 3 * s, lean: .14 * s, head: -.16 * s, hx: 1.5 * s, tail: .3, wave: .6, at: u * 2, ears: .3 * j, arms: 1.2 + 1.1 * s, wing: .8 + .8 * s, legs: leg => leg.phase ? [0, s > 0 ? -3 * j : 0] : [0, s < 0 ? -3 * j : 0], wind: .8 * s, eyes: 'feliz', mouth: j > .7 }; } },
    hug: { n: 8, ms: 160, loop: true, f: u => ({ dx: 2, lean: .1, head: .12 + .04 * sin(u), hx: 2, hy: 1, sq: .01 * sin(u), arm: -1.5, armf: -1.4, wing: .9, ears: -.1, tail: .3, wave: .5, at: u * 2, eyes: 'feliz' }) },
    dig: { n: 6, ms: 90, loop: true, f: (u, k) => ({ pitch: .22, hy: 6, hx: 2, head: .3, legs: leg => leg.fore > 0 ? [mix(5, -3, ((u * 2 + leg.phase) % 1)), -2 * ((u * 2 + leg.phase) % 1)] : [0, 0], arm: -1.2 + .8 * sin(u * 2), tail: .5, wave: .4, at: u * 2, ears: -.2, eyes: 'aberta' }) },
    tug: { n: 6, ms: 100, loop: true, f: (u, k) => ({ lean: -.2, dx: [0, -2, -3, -3, -2, 0][k], dx2: k % 2 ? .6 : -.6, sq: -.08, hy: 2, head: .12, ears: -.6, tail: .4, arm: -1.4, armf: -1.3, legs: leg => leg.fore > 0 || (!leg.fore && leg.phase) ? [5, 0] : [1, 0], wind: -.4, eyes: 'dor', mouth: k % 3 === 0 }) },
    swim: { n: 8, ms: 160, loop: true, f: u => ({ up: 1.4 * sin(u), lean: .12, head: -.12, hy: -.6 * sin(u - .1), arm: 1.2 * sin(u), swing: 1, wing: .5 + .4 * sin(u), legs: gait(u, 3, 3), tail: .2, wave: .5, at: u * 2, ears: -.1, wind: .4, eyes: 'feliz' }) },
    fly: { n: 6, ms: 100, loop: true, f: u => ({ up: 2 + 1.5 * sin(u), sq: .03 * sin(u), pitch: -.06, wing: .7 + 1.1 * sin(u), arms: 1 + .8 * sin(u), legs: leap(-3, 0, 1.5), tail: -.1, wave: .2, at: u, ears: -.2, wind: .8 }) },
    roll: { n: 8, ms: 80, loop: true, f: u => ({ roll: u, up: 2 + 2 * up((u * 2) % 1), tuck: 1, ears: -.8, tail: .8, eyes: 'feliz' }) },
  };
  // -- o que cada família faz do jeito dela
  const flop = { n: 8, ms: 110, f: (u, k) => ({ ...keys({ low: [[0, 0], [2, .2], [4, 1], [7, 1]], up: [[0, 0], [1, 4], [3, 1], [4, 0]], sq: [[0, 0], [1, .04], [4, -.16], [5, -.06], [6, -.1]], hy: [[0, 0], [1, -2], [4, 10], [5, 7], [6, 9]], hx: [[0, 0], [4, 2]], head: [[0, -.16], [1, -.26], [4, .24], [5, .12], [6, .18]], ears: [[0, -.3], [1, .3], [4, -.8]], tail: [[0, .2], [1, .5], [4, -.5], [7, -.45]], arm: [[0, 0], [4, .6]], arms: [[0, .4], [1, .9], [4, .5]] }, k), eyes: k < 2 ? 'dor' : 'zonza', mouth: k < 4 }) };
  const OWN = {
    quadrupede: { defeat: flop },
    bipede: {
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -5], [4, 13], [5, 13], [7, 2], [9, 0]], up: [[2, 0], [3, 3], [4, 0]], lean: [[0, 0], [2, -.18], [4, .24], [5, .2], [8, 0]], head: [[0, 0], [2, .1], [4, -.14], [7, 0]], arm: [[0, 0], [2, 1.5], [3, .6], [4, -1.7], [5, -1.5], [8, 0]], armf: [[0, 0], [2, -.9], [4, .6], [8, 0]], sq: [[0, 0], [2, -.08], [4, .04], [5, -.06], [8, 0]], tail: [[0, 0], [2, -.4], [4, .5], [8, 0]], ears: [[0, 0], [2, -.4], [6, 0]], hx: [[2, 0], [4, 2], [7, 0]] }, k), legs: k > 2 && k < 6 ? leg => leg.phase ? [6, k === 3 ? -3 : 0] : [-4, 0] : null, wind: k > 2 && k < 7 ? 1.4 : .2, eyes: 'brava', mouth: k > 2 && k < 6 }) },
    },
    golem: {
      idle: { n: 8, ms: 300, loop: true, f: u => ({ sq: .016 * sin(u), hy: .6 * sin(u - .1), arm: .04 * sin(u - .2), arms: .05 * sin(u), ears: .02 * sin(u), tail: .05 * sin(u), wind: .1 }) },
      walk: { n: 8, ms: 150, loop: true, f: u => ({ up: .9 - .9 * cos(u * 2), roll2: .07 * sin(u), sq: -.03 * cos(u * 2), arm: .35 * sin(u), swing: 1, legs: gait(u, 3.4, 3), wind: .4 }) },
      // a marretada: o braço de perto sobe por fora, para não passar na frente dos olhos, e desce na frente com o peso do corpo
      attack: { n: 11, ms: 90, hit: 5, f: (u, k) => ({ ...keys({ arm: [[0, 0], [3, 2.75], [4, 2.95], [5, 5.05], [6, 5.2], [9, 2 * PI]], armf: [[0, 0], [3, .5], [4, .5], [5, -1], [6, -.9], [9, 0]], lean: [[0, 0], [3, -.16], [5, .2], [7, .12], [10, 0]], dx: [[0, 0], [3, -4], [5, 11], [7, 9], [10, 0]], up: [[2, 0], [3, 3], [4, 4], [5, 0]], sq: [[0, 0], [2, -.06], [4, .07], [5, -.16], [7, -.05], [10, 0]] }, k), wind: k > 2 && k < 7 ? 1.2 : .2, legs: k === 4 ? leap(-2, 4, -2) : null, quake: k === 5, eyes: 'brava', mouth: k > 2 && k < 7 }) },
    },
    bolota: {
      defeat: { n: 9, ms: 100, f: (u, k) => ({ ...keys({ up: [[0, 0], [1, 6], [3, 3], [4, 0], [5, 2], [6, 0]], dx: [[0, 0], [4, -5], [6, -6]], sq: [[0, .05], [4, -.14], [5, .03], [6, -.05]], arms: [[0, .5], [4, 1.1], [8, .7]], ears: [[0, -.3], [8, -.5]] }, k), roll: key([[0, 0], [1, -.05], [4, -.3], [5, -.24], [6, -.27], [7, -.25], [8, -.26]], k), lie: k > 3, eyes: k < 2 ? 'dor' : 'zonza', mouth: k < 4 }) },
      walk: { n: 8, ms: 125, loop: true, f: u => ({ up: 1 - cos(u * 2), roll2: .08 * sin(u), sq: -.03 * cos(u * 2), arm: .4 * sin(u), swing: 1, tail: .1, wave: .25, at: u, ears: .22 * cos(u * 2 - .2), legs: gait(u, 3.2, 3), wind: .5 }) },
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -6], [4, 17], [5, 15], [7, 2], [9, 0]], up: [[2, 0], [3, 8], [4, 4], [5, 0], [6, 4], [7, 0]], sq: [[0, 0], [2, -.24], [3, .12], [4, -.02], [5, -.16], [6, .06], [9, 0]], lean: [[0, 0], [2, -.2], [4, .32], [6, .05], [8, 0]], arm: [[0, 0], [2, .9], [4, -1.7], [6, -.4], [8, 0]], ears: [[0, 0], [2, -.5], [3, -.8], [6, .2], [9, 0]], tail: [[0, 0], [2, .5], [4, -.5], [8, 0]] }, k), legs: k === 3 || k === 4 ? leap(-3, 1, 0) : null, wind: k > 2 && k < 7 ? 1.5 : .2, eyes: 'brava', mouth: k > 2 && k < 6 }) },
      critical: { n: 12, ms: 80, hit: 7, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -8], [7, 20], [8, 18], [10, 2], [11, 0]], up: [[2, 0], [4, 10], [6, 9], [7, 2], [8, 0], [9, 5], [10, 0]], sq: [[0, 0], [2, -.26], [3, .1], [8, -.18], [9, .06], [11, 0]] }, k), roll: k > 2 && k < 8 ? (k - 2) / 5 : 0, tuck: k > 2 && k < 7 ? 1 : 0, ears: k > 2 && k < 8 ? -.9 : 0, wind: 1.4, eyes: k > 2 && k < 7 ? 'feliz' : 'brava', mouth: k > 6 && k < 9, glow: k > 1 && k < 8 }) },
    },
    ave: {
      walk: { n: 8, ms: 125, loop: true, f: u => ({ up: .9 - .9 * cos(u * 2), hx: 1.6 * sin(u * 2), hy: .6 * cos(u * 2), head: .05 * sin(u * 2), roll2: .03 * sin(u), tail: .14 * sin(u * 2), wing: .12 + .1 * sin(u * 2), legs: gait(u, 3.6, 3.2), wind: .5 }) },
      run: { n: 6, ms: 90, loop: true, f: u => ({ up: 3 + 2.4 * sin(u), lean: .12, wing: .7 + 1.1 * sin(u), tail: -.12 + .1 * sin(u), legs: leap(-4, -1, 1), hx: 1, head: -.08, wind: 1 }) },
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -5], [4, 17], [5, 16], [7, 3], [9, 0]], up: [[0, 0], [1, 0], [3, 10], [4, 5], [5, 1], [6, 6], [8, 0]], lean: [[0, 0], [2, -.2], [4, .34], [6, -.1], [8, 0]], head: [[0, 0], [2, -.2], [4, .2], [7, 0]], hx: [[2, -1], [4, 4], [7, 0]], wing: [[0, 0], [1, .5], [2, 1.7], [3, .2], [4, 1.5], [5, .2], [6, 1.6], [7, .3], [9, 0]], tail: [[0, 0], [2, -.3], [4, .3], [8, 0]], sq: [[0, 0], [1, -.12], [3, .05], [8, -.05], [9, 0]] }, k), legs: k > 1 && k < 8 ? leap(-3, 1, 1) : null, wind: 1.2, eyes: 'brava', mouth: k > 2 && k < 6 }) },
      sleep: { n: 6, ms: 420, loop: true, f: u => ({ low: .8, sq: -.04 + .03 * sin(u), head: .3, hy: 5 + .5 * sin(u - .1), hx: -2, tail: -.1, wing: -.05, eyes: 'dorme' }) },
    },
    serpente: {
      defeat: { n: 8, ms: 110, f: (u, k) => ({ ...keys({ n1: [[0, -.3], [1, -.5], [4, 1.1], [5, .95], [6, 1.05]], n2: [[0, -.2], [1, -.3], [4, .5], [5, .4], [6, .46]], n3: [[0, 0], [4, -.1]], head: [[0, -.2], [1, -.4], [4, -.9], [6, -.8]], long: [[0, 1], [1, 1.1], [4, .85]], up: [[0, 0], [1, 3], [3, 0]], tail: [[0, .4], [4, -.4]], ears: [[0, 0], [4, -.6]] }, k), lie: k > 3, eyes: k < 2 ? 'dor' : 'zonza', mouth: k < 4 }) },
      idle: { n: 8, ms: 250, loop: true, f: u => ({ nk: [.05 * sin(u), .06 * sin(u - .15), -.05 * sin(u - .3)], hy: .5 * sin(u), tail: .16 * sin(u * 2), wave: .2, at: u, ears: .05 * sin(u), sq: .01 * sin(u), wind: .1 }) },
      walk: { n: 8, ms: 125, loop: true, f: u => ({ sq: .05 * sin(u * 2), skew: .16 * sin(u), nk: [.14 * sin(u), -.05 * sin(u - .1), -.12 * sin(u - .2)], hx: 1.2 * sin(u - .1), tail: .3 * sin(u), wave: .5, at: u, wind: .5 }) },
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ n1: [[0, 0], [2, -.5], [4, .75], [5, .7], [7, .1], [9, 0]], n2: [[0, 0], [2, -.3], [4, .5], [5, .45], [7, 0]], n3: [[0, 0], [2, .5], [4, -.1], [7, 0]], long: [[0, 1], [2, .8], [4, 1.35], [5, 1.3], [7, 1]], head: [[0, 0], [2, .3], [4, -.95], [5, -.85], [7, 0]], dx: [[0, 0], [2, -3], [4, 7], [7, 0]], sq: [[0, 0], [2, -.1], [4, .04], [7, 0]], tail: [[0, 0], [2, .6], [4, -.3], [8, 0]] }, k), wave: .4, at: u * 3, wind: k > 2 && k < 7 ? 1.4 : .2, eyes: 'brava', mouth: k > 2 && k < 6 }) },
      sleep: { n: 6, ms: 420, loop: true, f: u => ({ nk: [.62, .5, -.2], long: .72, hy: 2 + .6 * sin(u), head: -.7, sq: -.05 + .03 * sin(u), tail: -.2, eyes: 'dorme' }) },
      sad: { n: 6, ms: 320, loop: true, f: u => ({ sq: -.02 + .016 * sin(u), nk: [.2, .22 + .04 * sin(u), .1 + .06 * sin(u)], long: .9, head: -.1, ears: -.4, tail: -.3, wave: .05, at: u, eyes: 'triste' }) },
    },
    fantasma: {
      defeat: { n: 8, ms: 120, f: (u, k) => ({ ...keys({ up: [[0, 5], [1, 9], [4, 0]], lean: [[0, -.2], [1, -.3], [4, .5], [7, .55]], sq: [[0, .06], [4, -.2], [5, -.12], [7, -.18]], tail: [[0, .2], [4, .7]], arms: [[0, .6], [4, .2]], ears: [[0, 0], [4, -.6]] }, k), lie: k > 3, eyes: k < 2 ? 'dor' : 'zonza', mouth: k < 4 }) },
      idle: { n: 8, ms: 250, loop: true, f: u => ({ up: 3 + 2 * sin(u), sq: .015 * sin(u), tail: .1 * sin(u - .2), wave: .35, at: u, ears: .08 * sin(u - .2), arms: .15 * sin(u), wind: .3 }) },
      walk: { n: 8, ms: 125, loop: true, f: u => ({ up: 3.5 + 1.6 * sin(u), lean: .14, tail: -.25, wave: .45, at: u, ears: -.2, arm: .3, wind: .9 }) },
      run: { n: 6, ms: 100, loop: true, f: u => ({ up: 4 + 1.5 * sin(u), lean: .28, tail: -.4, wave: .5, at: u, ears: -.4, arm: .7, wind: 1.3 }) },
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -7], [4, 19], [5, 18], [7, 4], [9, 0]], up: [[0, 3], [2, 6], [4, 3], [6, 5], [9, 3]], lean: [[0, 0], [2, -.35], [4, .4], [6, .1], [9, 0]], sq: [[0, 0], [2, -.14], [4, .12], [6, 0]], tail: [[0, 0], [2, .6], [4, -.7], [7, .1], [9, 0]], arm: [[0, 0], [2, .8], [4, -1.8], [6, -.4], [9, 0]], ears: [[0, 0], [2, .3], [4, -.7], [8, 0]] }, k), wave: .4, at: u * 2, wind: 1.3, eyes: 'brava', mouth: k > 2 && k < 6 }) },
      sleep: { n: 6, ms: 420, loop: true, f: u => ({ up: 1 + 1.2 * sin(u), lean: .1, sq: -.05 + .02 * sin(u), tail: .1, wave: .15, at: u, ears: -.3, eyes: 'dorme' }) },
      sit: { n: 8, ms: 250, loop: true, f: u => ({ up: 1 + sin(u), tail: .2, wave: .4, at: u, eyes: 'aberta' }) },
    },
    inseto: {
      defeat: { n: 9, ms: 100, f: (u, k) => ({ ...keys({ up: [[0, 0], [2, 9], [4, 0], [5, 3], [6, 0]], sq: [[0, 0], [4, -.1], [6, 0]], ears: [[0, 0], [2, .6], [5, -.4]], wing: [[0, 0], [2, 1], [4, -.1]] }, k), flip: key([[0, 0], [1, .1], [4, 1]], k), lie: k > 3, kick: k > 4 ? (k % 2 ? 1 : -1) * (9 - k) * .12 : 0, eyes: k < 2 ? 'dor' : 'zonza', mouth: k < 4 }) },
      walk: { n: 6, ms: 100, loop: true, f: u => ({ up: .4 - .4 * cos(u * 2), hy: .5 * sin(u * 2), roll2: .02 * sin(u), ears: .2 * sin(u * 2), tail: .06 * sin(u * 2), wing: .15 + .1 * sin(u * 2), legs: gait(u, 2.6, 2.6), wind: .4 }) },
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -7], [4, 17], [5, 17], [7, 3], [9, 0]], up: [[2, 0], [3, 3], [4, 0]], pitch: [[0, 0], [2, -.24], [4, .12], [6, 0]], head: [[0, 0], [2, -.2], [4, .24], [6, 0]], hx: [[2, -2], [4, 3], [7, 0]], tail: [[0, 0], [2, .4], [4, -.3], [7, 0]], ears: [[0, 0], [2, .4], [4, -.7], [8, 0]], wing: [[0, 0], [2, 1], [3, .3], [4, 1.1], [5, .3], [7, 0]], sq: [[0, 0], [2, -.06], [5, -.08], [8, 0]] }, k), legs: k > 2 && k < 7 ? gait(u * 4, 3, 3) : null, wind: 1.2, eyes: 'brava', mouth: k > 2 && k < 6 }) },
    },
    girino: {  // o filhote do Rabo-de-Cuia ainda não tem patas: desliza de barriga, empurrado pela cauda
      idle: { n: 8, ms: 250, loop: true, f: u => ({ sq: .018 * sin(u), tail: .06 * sin(u), wave: .4, at: u, wind: .1 }) },
      walk: { n: 8, ms: 125, loop: true, f: u => ({ up: .3 - .3 * cos(u * 2), skew: .06 * sin(u * 2), sq: -.035 * cos(u * 2 + .2), roll2: .05 * sin(u), tail: -.1, wave: .7, at: u * 2, wind: .5 }) },
      run: { n: 6, ms: 100, loop: true, f: u => ({ up: 1.6 - 1.6 * cos(u), sq: .05 * sin(u), lean: .06, roll2: .04 * sin(u), tail: -.3, wave: .75, at: u * 2, wind: 1 }) },
    },
    anfibio: {
      defeat: flop,
      walk: { n: 8, ms: 125, loop: true, f: (u, k) => { const j = up((k - 1) / 5); return { up: k > 0 && k < 6 ? 7 * j : 0, sq: k === 0 || k === 6 ? -.14 : k === 7 ? -.05 : .04, pitch: k > 0 && k < 3 ? -.14 : k > 3 && k < 6 ? .1 : 0, legs: k > 0 && k < 6 ? leap(-7 * j, 4 * j, k < 3 ? 1 : 0) : null, tail: -.1, wave: .2, at: u, ears: -.2 * j, wind: .6 }; } },
      run: { n: 6, ms: 90, loop: true, f: (u, k) => { const j = up(k / 5); return { up: 9 * j, sq: k === 0 || k === 5 ? -.18 : .06, pitch: k < 3 ? -.18 : .12, legs: leap(-9 * j, 5 * j, 0), ears: -.4 * j, tail: -.2, wind: 1 }; } },
      attack: { n: 10, ms: 90, hit: 4, f: (u, k) => ({ ...keys({ dx: [[0, 0], [2, -5], [4, 13], [5, 12], [7, 2], [9, 0]], up: [[2, 0], [3, 8], [4, 4], [5, 0], [6, 3], [7, 0]], sq: [[0, 0], [2, -.2], [3, .1], [5, -.14], [7, 0]], pitch: [[0, 0], [2, .1], [3, -.24], [4, .05], [6, 0]], puff: [[0, 1], [2, 1.14], [4, .96], [6, 1]], tail: [[0, 0], [2, .4], [4, -.4], [8, 0]], ears: [[0, 0], [2, .3], [4, -.5], [8, 0]] }, k), legs: k === 3 || k === 4 ? leap(-8, 5, 0) : null, wind: 1.2, eyes: 'brava', mouth: k > 2 && k < 7 }) },
      sleep: { n: 6, ms: 420, loop: true, f: u => ({ low: .6, sq: -.1 + .04 * sin(u), puff: 1 + .03 * sin(u), hy: 1.5, ears: -.2, tail: -.2, eyes: 'dorme' }) },
    },
  };
  Object.assign(OWN.girino, { attack: OWN.bolota.attack, defeat: OWN.inseto.defeat });  // ele se joga inteiro, como a bola, e cai de barriga para cima
  // a mesma coisa com outro peso: o crítico de quem não tem o seu é o ataque da família, maior e com a luz
  function find(kind, act) {
    const own = OWN[kind]?.[act];
    if (own) return own;
    if (act === 'critical' && OWN[kind]?.attack) { const A = OWN[kind].attack; return { ...A, ms: A.ms + 8, f: (u, k) => { const c = A.f(u, k); return { ...c, dx: (c.dx || 0) * 1.25, up: (c.up || 0) * 1.35 + (kind === 'golem' && k === 4 ? 4 : 0), sq: (c.sq || 0) * 1.3, glow: k > 0 && k <= A.hit + 1 }; } }; }
    return ACTS[act] || ACTS.idle;
  }

  // -- dos canais para os ossos. `kin` é o corpo: { kind, bones, foot, mid, s (o tamanho diante dos 50 pixels), legs, side }
  const toward = b => Math.sign(b.b[0] - b.a[0]) || 1;
  function pose(kin, act, k) {
    const A = find(kin.kind, act), c = A.f(A.n > 1 ? k / A.n : 0, k), s = kin.s, px = v => Math.round((v || 0) * s), out = {}, kind = kin.kind, low = c.low || 0, seat = c.seat || 0, ball = kind === 'bolota' || kind === 'golem' || kind === 'girino', ghost = kind === 'fantasma';
    // o fantasma continua no ar enquanto come, coça ou dança
    const dx = px(c.dx) + (c.dx2 || 0), lift = px((c.up || 0) + (ghost && A === ACTS[act] ? 3 : 0)), sag = low * kin.sag + seat * kin.sag * (kin.legs.length > 2 ? .4 : .85);
    out.root = { dx, dy: -lift, sx: 1 - (c.sq || 0) * .8, sy: 1 + (c.sq || 0), rot: (c.lean || 0) - (c.trail || 0) * kin.slant + (c.roll || 0) * 2 * PI + (c.flip || 0) * kin.over + (c.roll2 || 0) * (ball ? 1 : .5), about: c.roll || c.flip ? kin.mid : kin.foot };
    out.body = { rot: (c.pitch || 0) - seat * (kind === 'quadrupede' ? .34 : 0), dy: Math.round(sag), sx: c.skew ? 1 + c.skew * .3 : 1 };
    const puff = c.puff || 1, neck = c.nk || (c.n1 !== undefined ? [c.n1, c.n2, c.n3] : null);
    out.head = { rot: (c.head || 0) * (ball || kind === 'fantasma' ? .45 : kind === 'anfibio' ? .5 : 1), dx: px(c.hx) * (ball ? .5 : 1), dy: Math.round(px(c.hy) * (ball ? .4 : kind === 'anfibio' ? .5 : 1) - (low + seat * .3) * kin.sag * .2), sx: puff, sy: puff };
    if (ghost) {  // ele não tem pescoço: inclina e desce inteiro, senão a cabeça se solta do rabicho
      out.root.dx += Math.round(out.head.dx * .7); out.root.dy += Math.round(out.head.dy * .7); out.root.rot += (c.head || 0) * .35;
      out.head = { rot: (c.head || 0) * .08, sx: puff, sy: puff };
    }
    if (kind === 'serpente') {  // a cabeça da serpente mora na ponta do pescoço: inclinar é dobrar a corrente
      const n = neck || [(c.pitch || 0) * .7 + (c.hy || 0) * .05, (c.hy || 0) * .03 + (c.pitch || 0) * .4, -(c.hy || 0) * .05], long = c.long || (1 - low * .25);
      n.forEach((r, i) => { out[`neck${i + 1}`] = { rot: r, sx: long, alone: true }; });
      out.head.rot -= neck ? 0 : (n[0] + n[1] + n[2]) * .7; out.head.dy = 0; out.body.rot = 0;
    }
    for (let i = 1; i <= 3; i++) out[`tail${i}`] = { rot: Math.min(c.tail || 0, kin.rise) * (i > 1 ? .5 : 1) + (c.wave || 0) * Math.sin((c.at || 0) * 2 * PI - i * 1.1) * i * .5 };
    if (ghost) for (let i = 1; i <= 3; i++) out[`tail${i}`].rot *= .8;
    if (c.trail) kin.bones.filter(b => /^tail/.test(b.name)).forEach((bone, i, tails) => {  // caído de costas, a cauda se estende para o lado dos pés
      const dir = ({ a, b }) => Math.atan2(b[1] - a[1], b[0] - a[0]), near = v => Math.atan2(Math.sin(v), Math.cos(v)), p = out[bone.name];
      p.rot = mix(p.rot, i ? near(dir(tails[i - 1]) - dir(bone)) * .5 : near(-.05 - dir(bone) - out.root.rot - out.body.rot), c.trail);
    });
    if (kind === 'inseto' && out.tail1) out.tail1.rot *= .5;
    for (const b of kin.bones) {
      const side = toward(b);
      if (b.name === 'earn' || b.name === 'earf') { const flat = Math.abs(b.b[0] - b.a[0]) > Math.abs(b.b[1] - b.a[1]) && side > 0 ? -1 : 1; out[b.name] = { rot: (c.ears || 0) * flat * (b.name === 'earf' ? .8 : 1) * (kind === 'golem' ? .3 : 1) }; }
      else if (b.name.startsWith('crest')) out[b.name] = { rot: (c.ears || 0) * .5 + (c.wave || 0) * .15 * Math.sin((c.at || 0) * 2 * PI - 1) };
      else if (b.name === 'fin') out.fin = { rot: (c.arm || 0) * .3 + (c.arms || 0) * .24 + (c.wing || 0) * .3 + (low || seat || c.loose ? (c.ears || 0) * .5 - low * .2 : 0) };  // a barbatana da Bibi é asa: abre na preparação, bate no golpe, abana no passo e dobra no sono
      else if (b.name === 'gem') out.gem = { rot: .05 * Math.sin((c.at ?? k / A.n) * 2 * PI - 1.4) - (c.ears || 0) * .08 };  // a gema do Jougofix treme um instante depois do corpo
      else if (b.name === 'armn' || b.name === 'armf') {
        const far = b.name === 'armf', wing = kind === 'ave' || kind === 'inseto', out2 = side < 0 ? 1 : -1;  // para fora: a de trás sobe no sentido do relógio, a da frente ao contrário
        if (wing) { out[b.name] = { rot: (c.wing || 0) * out2 }; continue; }
        const swing = far ? (c.armf ?? (c.swing ? -(c.arm || 0) : (c.arm || 0) * .85)) : c.arm || 0;
        out[b.name] = { rot: swing + (c.arms || 0) * out2 };
      }
    }
    const blow = c.wind || 0, at = (c.at ?? k / A.n) * 2 * PI;
    out.scarfa = { rot: blow * .5 + .12 * Math.sin(at) }; out.scarfb = { rot: blow * .7 + .15 * Math.sin(at - 1) };
    if (c.kick) kin.legs.forEach((leg, i) => { out[kin.bones[leg.at].name] = { rot: c.kick * (i % 2 ? 1 : -1) }; });
    else if (c.tuck) for (const leg of kin.legs) out[kin.bones[leg.at].name] = { sx: .6 };
    else if (!c.roll && !c.flip && !c.loose) for (const leg of kin.legs) {
      const [ox, oy] = c.legs?.(leg) || [0, 0], b = kin.bones[leg.at], fold = low * (leg.fore > 0 ? 8 : leg.fore < 0 ? 5 : 6) + seat * (leg.fore > 0 ? 0 : leg.fore < 0 ? 5 : 7);
      out[b.name] = { to: [b.b[0] + dx + px(ox * kin.step + fold), b.b[1] - lift + px(oy)], flat: oy > -2 };
    }
    return { pose: out, eyes: c.eyes || 'aberta', mouth: !!c.mouth, look: c.look || 0, glow: !!c.glow, flash: !!c.flash, quake: !!c.quake, lie: c.lie ? 2 : c.loose || low || c.roll || c.flip ? 1 : 0, fall: !!c.loose, dx, lift };
  }
  // O corpo que a pintura traz: quem é cada pata, o tamanho, o meio. `bones` já vem de pai para filho
  function body(kind, bones, foot, box, belly) {
    const tall = box[3] - box[1], legs = bones.map((b, at) => ({ b, at })).filter(o => /^leg/.test(o.b.name)), xs = legs.map(o => o.b.b[0]), mid = (Math.min(...xs) + Math.max(...xs)) / 2;
    const list = legs.map(({ at, b }, i) => ({ at, i, fore: legs.length > 2 ? (b.b[0] > mid ? 1 : -1) : 0, phase: 0 }));
    if (list.length === 2) list[1].phase = .5;
    else if (kind === 'quadrupede' || kind === 'anfibio') {  // o trote: a de trás de perto com a da frente de longe
      const by = f => list.filter(l => l.fore === f), pair = (g, first) => g.forEach((l, i) => { l.phase = (i + first) % 2 ? .5 : 0; });
      pair(by(-1), 0); pair(by(1), 1);
    } else list.forEach((l, i) => { l.phase = i % 2 ? .5 : 0; });
    // o quanto a cauda ainda sobe: a que já fica em pé não passa por cima das costas
    const tails = bones.filter(b => /^tail/.test(b.name)), [ta, tb] = tails.length ? [tails[0].a, tails.at(-1).b] : [], back = tails.length && kind !== 'fantasma' && kind !== 'serpente' && tb[0] < ta[0];
    const rise = back ? Math.max(0, (1.7 - Math.atan2(ta[1] - tb[1], ta[0] - tb[0])) / (.5 + tails.length * .5)) : 9;
    const reach = legs.length ? legs.reduce((sum, o) => sum + o.b.b[1] - o.b.a[1], 0) / legs.length : 0;
    const [ha, hb] = [bones.find(b => b.name === 'tail1') || bones[0], bones.find(b => b.name === 'head') || bones[0]], tilt = Math.atan2(hb.b[1] - (ha.a[1] + ha.b[1]) / 2, hb.b[0] - (ha.a[0] + ha.b[0]) / 2);
    const slant = kind === 'ave' && tails.length ? clamp(Math.atan2(hb.b[0] - ta[0], ta[1] - hb.b[1]), 0, .9) * .8 : 0;  // o pássaro já nasce inclinado: precisa cair mais para deitar
    return { kind, bones, foot, rise, slant, over: -PI - tilt, mid: [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2], s: clamp(tall / 50, .5, 1.7), legs: list, step: list.length > 2 ? 1 : .9, half: (box[2] - box[0]) / 2, sag: kind === 'fantasma' ? 4 : clamp(belly ? Math.max(reach - 3.5, foot[1] - belly - 2) : reach - 3.5, 2, 18) };  // o quanto o corpo desce até a barriga encostar no chão
  }
  return { ACTS, body, find, pose };
})();
