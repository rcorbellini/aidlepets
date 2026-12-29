// A cara dos bichinhos: os olhos e a boca são da página, em cima do rosto limpo da pintura. Todo bichinho tem a mesma construção
// de olho (grande, escuro, com o brilho em cima e a íris clara embaixo): é o que diz, de longe, que ele é de casa. O olho pisca,
// muda de jeito e olha para quem está na frente dele.
const petFacesAt = bones => {
  const { H, LUM, S, W, apply, blend, hex, own, shade } = bones;
  // Os desenhos daqui são na medida da cena. Na folha da ficha (`S` 2) cada um dobra, com a diagonal lisa (Scale2x)
  const doubled = new Map();
  function big(rows) {
    if (S === 1) return rows;
    const key = rows.join('/');
    let out = doubled.get(key);
    if (!out) {
      const at = (x, y) => rows[y]?.[x] ?? '.';
      out = rows.flatMap((row, y) => {
        const up = [], low = [];
        [...row].forEach((p, x) => {
          const a = at(x, y - 1), b = at(x + 1, y), c = at(x - 1, y), d = at(x, y + 1);
          up.push(c === a && c !== d && a !== b ? a : p, a === b && a !== c && b !== d ? b : p);
          low.push(d === c && d !== b && c !== a ? c : p, b === d && b !== a && d !== c ? d : p);
        });
        return [up.join(''), low.join('')];
      });
      doubled.set(key, out);
    }
    return out;
  }
  const corner = v => Math.floor((v - .5) * S + .5);  // o canto de cima de um pixel da cena, dado o meio dele
  // # a pálpebra; w o brilho; p a pupila; i a íris; l a íris clara; s o branco. Por largura × altura; o de longe é mais estreito
  const OPEN = {
    '8x9': ['.######.', '#wwwppp#', '#wwwppp#', '#wwwppp#', '#ppppwi#', '#pppiii#', '#piiill#', '#iillll#', '.#llll#.'],
    '7x8': ['.#####.', '#wwwpp#', '#wwwpp#', '#wwppp#', '#pppwi#', '#ppiii#', '#iilll#', '.#lll#.'],
    '6x8': ['.####.', '#wwpp#', '#wwpp#', '#pppp#', '#ppwi#', '#piil#', '#illl#', '.#ll#.'],
    '5x7': ['.###.', '#wwp#', '#wwp#', '#ppp#', '#ppi#', '#iil#', '.#l#.'],
    '6x7': ['.####.', '#wwpp#', '#wwpp#', '#ppppi', '#ppii#', '#iill#', '.#ll#.'],
    '5x6': ['.###.', '#wwp#', '#wppi', '#ppi#', '#iil#', '.###.'],
    '4x6': ['.##.', '#wp#', '#wp#', '#pi#', '#il#', '.##.'],
    '4x5': ['.##.', '#wp#', '#pp#', '#il#', '.##.'],
    '3x5': ['.#.', '#w#', '#p#', '#i#', '.#.'],
    '3x4': ['###', '#wp', '#pi', '.#.'],
    '2x4': ['##', 'wp', 'pi', '.#'],
  };
  const near = [[8.7, '8x9'], [6.4, '7x8'], [5.2, '6x7'], [4.2, '5x6'], [3.3, '4x5'], [0, '3x4']], far = [[8.7, '6x8'], [6.4, '5x7'], [4.2, '4x6'], [4.2, '4x6'], [3.3, '3x5'], [0, '2x4']];
  const pick = (list, h) => list.find(([m]) => h >= m)[1];
  function fit(list, grow = 1.22) {  // o tamanho de cada olho: o maior que cabe sem encostar no outro. De perfil, o de longe é só uma ponta, e pode encostar
    const [a, b] = list, size = (all, h, k) => all[Math.min(all.length - 1, all.findIndex(([m]) => h >= m) + k)][1], wide = name => +name[0];
    for (let k = 0; ; k++) {
      const names = [size(near, a[3] * grow, k), b && size(far, b[3] * grow, k)];
      if (!b || k > 2 || b[2] < a[2] * .6 || (wide(names[0]) + wide(names[1])) / 2 + .8 <= Math.abs(b[0] - a[0])) return names;
    }
  }
  function shut(w, h, kind, right) {  // os olhos fechados: a curva de quem dorme, a de quem ri, a dor
    const mid = h >> 1, rows = Array.from({ length: h }, () => Array(w).fill('.')), put = (x, y) => { if (rows[y] && x >= 0 && x < w) rows[y][x] = '#'; };
    if (kind === 'dor') { const s = right ? -1 : 1; for (let i = 0; i < 3; i++) { const x = s > 0 ? 1 + (i === 1 ? 2 : 0) : w - 2 - (i === 1 ? 2 : 0); put(x, mid - 1 + i); if (i !== 1) put(x + s, mid - 1 + i); } return rows.map(r => r.join('')); }
    if (kind === 'zonza') { for (let i = 0; i < 3; i++) { put((w >> 1) - 1 + i, mid - 1 + i); put((w >> 1) + 1 - i, mid - 1 + i); } return rows.map(r => r.join('')); }
    const up = kind === 'feliz';
    for (let x = 0; x < w; x++) { const edge = x === 0 || x === w - 1; put(x, mid + (edge ? (up ? 1 : -1) : 0) + (up ? 0 : 1)); }
    return rows.map(r => r.join(''));
  }
  function lid(rows, kind, right) {  // a pálpebra que desce: a brava cai para o focinho, a triste para fora, a de sono inteira
    const w = rows[0].length, out = rows.map(r => [...r]);
    for (let x = 0; x < w; x++) {
      const inner = right ? w - 1 - x : x, k = inner / Math.max(1, w - 1);  // 0 do lado de fora, 1 do lado do focinho
      const drop = kind === 'firme' ? Math.round(k) : kind === 'brava' ? Math.round(k * 2) : kind === 'triste' ? Math.round((1 - k) * 2) : kind === 'meia' ? Math.round(rows.length * .42) : 0;
      for (let y = 0; y < drop; y++) out[y][x] = '.';
      if (drop && out[drop] && out[drop][x] !== undefined) out[drop][x] = '#';
    }
    return out.map(r => r.join(''));
  }
  // Desenha os olhos na folha `out`. `list` são [x, y, largura, altura] na grade da pintura; `sizes`, os tamanhos do `fit`; `m`, a matriz da cabeça; `look`, para onde olha
  // `lazy`, o número do olho de pálpebra caída
  function eyes(out, list, sizes, m, ox, oy, head, colors, mood = 'aberta', look = [0, 0], rim = null, lazy = -1, pen = null) {
    list.forEach(([x, y], n) => {
      const tone = colors[n] || colors[0], ink = { '#': tone.lid, p: tone.pupil, i: tone.iris, l: tone.light, w: 0xffffffff };
      const right = n > 0, base = OPEN[sizes[n]], w1 = base[0].length, h1 = base.length;
      const open = big(base), w0 = w1 * S, h0 = h1 * S;
      const rows = big(['feliz', 'dorme', 'dor', 'zonza'].includes(mood) ? shut(w1, h1, mood, right) : n === lazy ? lid(base, 'meia', right) : ['firme', 'brava', 'triste', 'meia'].includes(mood) ? lid(base, mood, right) : base);
      const [cx, cy] = apply(m, x, y), x0 = Math.round((cx + ox + look[0]) * S - w0 / 2), y0 = Math.round((cy + oy + look[1]) * S - h0 / 2);  // olhar para o lado é o olho que corre um pixel no rosto
      if (rim && rows === open) for (let r = -S; r < h0 + S; r++) for (let c = -S; c < w0 + S; c++) {  // o aro claro de quem tem o rosto escuro demais para o olho aparecer
        const i = (y0 + r) * W + x0 + c, near = [[0, S], [0, -S], [S, 0], [-S, 0]].some(([dy, dx]) => (rows[r + dy]?.[c + dx] || '.') !== '.');
        if ((rows[r]?.[c] || '.') === '.' && near && out[i] && head.has(own[i])) out[i] = rim;
      }
      rows.forEach((row, r) => {
        for (let c = 0; c < w0; c++) {
          let ch = row[c];
          if (ch === '.') continue;
          const i = (y0 + r) * W + x0 + c;
          if (pen) {  // retrato sem leitura de pixels
            const color = ink[ch];
            pen.fillStyle = `rgb(${color & 255},${color >> 8 & 255},${color >> 16 & 255})`;
            pen.fillRect(x0 + c, y0 + r, 1, 1);
            continue;
          }
          if (i < 0 || i >= W * H || !out[i] || (head && !head.has(own[i]))) continue;
          out[i] = ink[ch];
        }
      });
    });
    return out;
  }
  // A boca aberta, o que ficou das lutas e a medalha da defesa: desenhos de poucos pixels, presos ao osso deles
  const MOUTH = [[7.4, ['.ddddd.', 'dtttttd', 'dtttttd', '.ddddd.']], [6.2, ['dddddd', 'dttttd', '.dddd.']], [5.2, ['ddddd', 'dtttd', '.ddd.']], [4.2, ['dddd', 'dttd', '.dd.']], [3.3, ['ddd', 'dtd']], [0, ['dd', 'tt']]];
  const pale = hex('#f7d9c4'), rosy = hex('#b0566a'), MARKS = { d: hex('#54141f'), t: hex('#f07f86'), s: c => LUM(c) > 160 ? rosy : pale };  // a cicatriz é clara na pele escura e escura na clara
  function stamp(out, rows, x0, y0, ink, head, over = false) {  // `over`: o desenho pode passar da beira do corpo
    rows = big(rows);
    rows.forEach((row, r) => { for (let c = 0; c < row.length; c++) { const i = (y0 + r) * W + x0 + c; if (row[c] !== '.' && (out[i] || over && !ink[row[c]].call) && (!head || head.has(own[i]))) { const tone = ink[row[c]]; out[i] = tone.call ? tone(out[i]) : tone; } } });
    return out;
  }
  function mouth(out, [x, y], ox, oy, head, size) { const rows = pick(MOUTH, size); return stamp(out, rows, Math.round((x + ox - rows[0].length / 2) * S), Math.round((y + oy - .5) * S), MARKS, head); }  // `y` é o meio da boca pintada: a aberta começa nela
  // A boca fechada, com o traço da pintura (`riso`: o canto, as linhas e a cor). Carimbada, ela não se parte quando o rosto achata
  function smile(out, [x, y, rows, tone], m, ox, oy, head) { const [cx, cy] = apply(m, x + rows[0].length / 2, y + rows.length / 2); return stamp(out, rows, Math.round((cx + ox - rows[0].length / 2) * S), Math.round((cy + oy - rows.length / 2) * S), { d: hex(tone), w: 0xffffffff }, head); }
  function toothy([x, y, rows, tone], side, bare) {  // a mesma boca com o dente pendurado no traço, do lado dele (ou onde ainda há queixo embaixo)
    const wide = rows[0].length, under = c => rows.findIndex(row => row[c] !== '.') + 1, cols = [...Array(wide).keys()], c = (side ? cols.reverse() : cols).find(c => TOOTH.every((_, i) => bare(x + c, y + under(c) + i)));
    if (c === undefined) return null;
    const r = under(c), out = [...rows];
    while (out.length < r + 2) out.push('.'.repeat(wide));
    return [x, y, out.map((row, i) => i === r || i === r + 1 ? row.slice(0, c) + 'w' + row.slice(c + 1) : row), tone];
  }
  // Onde cabem o dente, a bochecha e as cicatrizes: a pele mais perto do lugar pedido, medida uma vez na pintura. Assim a marca aparece em todo
  // corpo e não pula de um quadro para o outro. `bare` diz se o pixel é pele da cabeça, fora dos olhos
  const TOOTH = ['w', 'w'], LONG = ['...s', '..s.', '.s..', 's...'], CUT = ['s..', '.s.', '..s'];
  function seat(rows, x, y, bare, taken = [], reach = 99) {
    let best = null, far = reach;
    for (let dy = -9; dy <= 9; dy++) for (let dx = -9; dx <= 9; dx++) {
      const x0 = Math.round(x) + dx, y0 = Math.round(y) + dy, d = Math.hypot(dx, dy);
      if (d < far && rows.every((row, r) => [...row].every((ch, c) => ch === '.' || (bare(x0 + c, y0 + r) && !taken.some(([p, q]) => Math.abs(p - x0) < 3 && Math.abs(q - y0) < 3))))) { best = [x0, y0]; far = d; }
    }
    return best;
  }
  // `inner` é a pele longe da beira do rosto: a cicatriz na beira parece sujeira no pescoço ou no braço
  function marks(n, [x, y, w, h], bare, inner = bare) {  // a primeira corta a sobrancelha (curta, em quem não tem testa); as outras, a bochecha
    const at = [];
    for (const [rows, dx, dy] of [[LONG, -w * .7, -h * .9], [CUT, -w * 1.1, h * .5], [CUT, -w * 1.45, h * .8]].slice(0, n)) {
      const taken = at.map(o => o[1]), cut = [inner, bare].flatMap(skin => [[rows, seat(rows, x + dx - 1, y + dy - 1, skin, taken, rows === LONG ? 5 : 99)], [CUT, seat(CUT, x - w * 1.1 - 1, y + h * .5 - 1, skin, taken)]]).find(o => o[1]);
      if (cut) at.push(cut);
    }
    return at;
  }
  // as bochechas coradas, embaixo dos olhos, do lado de fora. A de longe some quando o rosto acaba antes dela
  const rose = hex('#f0788a'), BLUSH = { a: c => blend(c, rose, .6), b: c => blend(c, rose, .4) }, CHEEK = [['aaaa', 'bbbb'], ['aaa', 'bbb']];
  const cheeks = (eyes, bare) => eyes.map(([x, y, w, h], n) => seat(CHEEK[n], x + (n ? w * .3 - 1.5 : -w * .5 - 2), y + h * 1.05, bare, [], n ? 3 : 99));
  function blush(out, at, m, ox, oy, head) {
    at.forEach((spot, n) => { if (!spot) return; const [cx, cy] = apply(m, spot[0] + .5, spot[1] + .5); stamp(out, CHEEK[n], corner(cx + ox), corner(cy + oy), BLUSH, head); });
    return out;
  }
  function scars(out, at, m, ox, oy, head) {
    for (const [rows, [x, y]] of at) { const [cx, cy] = apply(m, x + .5, y + .5); stamp(out, rows, corner(cx + ox), corner(cy + oy), MARKS, head); }
    return out;
  }
  // O veterano ficou grisalho: a sobrancelha prateada, escura no rosto claro. Ela pousa na pele logo acima do olho, nunca na franja, na tiara nem no laço
  const pewter = hex('#878da2'), silver = hex('#f2f3f8'), BROW = [['.bbbbb', 'b.....'], ['bbb.', '...b']], GREY = { b: c => LUM(c) > 172 ? pewter : silver };
  const browsAt = (eyes, bare) => eyes.map(([x, y, w, h], n) => seat(BROW[n], x - (n ? 2 : 3), y - h * .5 - 3, bare, [], 5));
  function brows(out, at, m, ox, oy, head) {
    at.forEach((spot, n) => { if (!spot) return; const [cx, cy] = apply(m, spot[0] + .5, spot[1] + .5); stamp(out, BROW[n], corner(cx + ox), corner(cy + oy), GREY, head); });
    return out;
  }
  const fang = ([x, y], side, bare) => seat(TOOTH, x + (side ? 1 : -2), y, bare);
  function tooth(out, [x, y], m, ox, oy, head) { const [cx, cy] = apply(m, x + .5, y + .5); return stamp(out, TOOTH, corner(cx + ox), corner(cy + oy), { w: 0xffffffff }, head); }  // o dente torto, para fora da boca fechada
  function medal(out, [x, y], ox, oy, [dark, mid, light]) { return stamp(out, ['.mm.', 'mllm', 'mlmd', 'dmmd', '.dd.'], Math.round((x + ox) * S) - 2 * S, Math.round((y + oy) * S) + S, { d: hex(dark), m: hex(mid), l: hex(light) }); }
  const PIN = ['.dd.', 'dlmd', 'dmmd', '.dd.'], pin = ([x, y], cloth) => { const at = seat(PIN, x - 2, y - 2, cloth); return at ? [at[0] + 2, at[1] + 2] : [x, y]; };  // o broche fica no pano do laço
  const brooch = (out, [x, y], ox, oy) => stamp(out, PIN, Math.round((x + ox) * S) - 2 * S, Math.round((y + oy) * S) - 2 * S, { d: hex('#8a5210'), m: hex('#e8b030'), l: hex('#fff4b0') });  // o broche de quem chegou a veterano
  function paint(iris) {  // as cores do olho a partir da íris
    const c = hex(iris);
    return { iris: c, light: blend(c, 0xffffffff, .45), pupil: blend(shade(c, .22), hex('#1c1024'), .55), lid: hex('#2a1620') };
  }
  return { blush, brooch, brows, browsAt, cheeks, eyes, fang, fit, marks, medal, mouth, paint, pin, scars, smile, stamp, tooth, toothy };
};
const petFaces = petFacesAt(petBones), petFacesFine = petFacesAt(petBonesFine);
