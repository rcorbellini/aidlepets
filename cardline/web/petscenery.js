// Asset Factory. A pintura e os contatos compartilham o campo lógico de 188 × 300.
// Só a vida à toa consulta o piso. Na luta os pés vêm da simulação do servidor.
const petScenery = (() => {
  const cache = new Map();
  let last;
  function get(key) {
    if (!Object.hasOwn(PET_BUNDLES, key)) return null;
    let old = cache.get(key);
    if (old && old.snow !== petXmas()) { cache.delete(key); old = null; }  // o Natal começou ou acabou com a página aberta
    if (old) {
      if (cache.size > 1 && key !== last) { cache.delete(key); cache.set(key, old); }
      last = key;
      return old.scene;
    }
    const entry = { scene: null, snow: petXmas() };
    // Libera atlas e telas fora de uso quando o jogador percorre o vale e a fronteira.
    last = key;
    cache.set(key, entry);
    if (cache.size > 4) cache.delete(cache.keys().next().value);
    const dir = '/scenes/' + key + '/';
    entry.ready = fetch(dir + PET_BUNDLES[key]).then(r => {
      if (!r.ok) throw Error('Não carregou o manifesto de ' + key);
      return r.json();
    }).then(async plan => {
      const atlas = new Image();
      atlas.src = dir + plan.atlas;
      await atlas.decode();
      if (cache.get(key) !== entry) return;
      entry.scene = compile(plan, entry.snow ? petSnowBundle(plan, atlas, key) : atlas, key);
      if ((S.pet?.pet?.scene.place || 'rancho') === key) petFrame(); // também no modo parado
    }).catch(error => {
      console.warn('Mantendo o desenho anterior do lugar.', error);
      setTimeout(() => { if (cache.get(key) === entry) cache.delete(key); }, 30000);
    });
    return null;
  }

  // As frestas seguem a pintura. Só o material incandescente recebe o pulso de lava.
  function volcano(floor, props) {
    const braziers = [[152,186], [351,143], [559,124], [267,1187], [754,1187]];
    const ribbons = [];
    for (const [x, y, w, h, speed] of [[592,15,354,126,1], [855,137,77,112,3],
      [821,243,197,72,1], [945,315,71,185,3], [0,500,65,423,2], [401,1370,247,166,1]]) {
      const pixels = floor.getImageData(x, y, w, h).data;
      for (let j = 0; j < h; j += 5) for (let i = 0; i < w; i += 5) {
        const k = (j * w + i) * 4;
        if (pixels[k] > 229 && pixels[k+1] > 63 && pixels[k+2] < 78) {
          const along = speed === 1 ? i + j : j + Math.round(6 * Math.sin(i * .2));
          ribbons.push([x+i, y+j, Math.floor(along / 5), speed]);
        }
      }
    }
    const shrub = props.find(o => o.kind === 'bush');
    function heat(c, t) {
      c.save();
      c.fillStyle = '#ffdf57';
      c.globalAlpha = .52;
      for (const [x,y,phase,speed] of ribbons) {
        if (((phase - t * speed) & 15) < 2) c.fillRect(x, y, 5, 6);
      }
      c.globalAlpha = 1;
      for (const [x,y] of braziers) {
        for (let i = 0; i < 5; i++) {
          const age = (t + x + 7*i) % 17;
          const u = x + (i-2)*5 + Math.round(4*Math.sin((t+i)*.8));
          const h = 5 + Math.round(6*(1 + Math.sin(i*5 + t*.9))) + (i === 2 ? 10 : 0);
          c.fillStyle = '#ff7409'; c.fillRect(u, y-h, 5, h);
          c.fillStyle = '#ffea71'; c.fillRect(u, y-h*.55, 5, Math.ceil(h*.55));
          c.fillStyle = age < 9 ? '#ffcf46' : '#fa601c';
          c.fillRect(u + Math.round(age*.6), y-18-age*3, 3, 4);
        }
      }
      c.restore();
    }
    // A mariposa pousa na moita e na flor da encosta. O focinho a espanta.
    function air(c, t, moving) {
      if (!shrub) return;
      const tick = moving ? t : 0;
      const phase = tick % 112;
      const trip = Math.max(0, Math.min(1, (phase - 21) / 32, (104 - phase) / 30));
      const flight = moving && shrub.startled != null ? (t - shrub.startled) / 30 : -1;
      const lift = flight >= 0 && flight < 1 ? Math.sin(flight * Math.PI) : 0;
      const u = (1 - Math.cos(trip * Math.PI)) / 2;
      const x = Math.round(shrub.x + (168 - shrub.x)*u + 8*lift);
      const y = Math.round(shrub.y - 20 - 9*u - Math.sin(u*Math.PI)*15 - 13*lift);
      // Duas asas anteriores e duas caudas curtas. Ao pousar, a asa fecha sobre o dorso.
      const wing = (trip > 0 && trip < 1) || lift > 0 ? [3, 6, 5, 2][tick % 4] : 3;
      c.save(); c.translate(x, y);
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
    return {heat, air};
  }

  // O voo usa as posições do pacote. A libélula volta ao ciclo sem saltar de pouso.
  function woodland(props) {
    const pool = props.find(o => o.kind === 'pond' && o.approach);
    const stone = props.find(o => o.kind === 'rock');
    if (!pool || !stone) return null;
    const lamps = props.filter(o => o.kind === 'lamp');

    function water(c, t) {
      mist(c, t);
      const age = t - pool.sippedAt;
      if (!(age >= 0 && age < 12)) return;
      c.save();
      c.translate(pool.x, pool.y);
      for (const lag of [0, 4]) {
        const r = age - lag;
        if (r < 0 || r >= 8) continue;
        c.globalAlpha = (8 - r) / 9;
        c.fillStyle = '#d4ffef';
        for (let i = 0; i < 24; i++) {
          const a = i * Math.PI / 12;
          const x = Math.round((2 + r) * Math.cos(a)), y = Math.round((1 + r * .48) * Math.sin(a));
          if (x + y >= -1) c.fillRect(x, y, 1, 1);
        }
      }
      c.restore();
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
    return {water, air};
  }

  function desert(props) {
    const find = kind => props.find(o => o.kind === kind);
    const pond = find('pond'), column = find('boulder'), sign = find('sign'), palm = find('palm');
    column.approach = [column.x,column.y+4];
    column.approachByAct = {esconder:[column.x,column.y-6], treinar:[column.x-13,column.y]};
    column.climbHeight = 25;
    sign.approach = [sign.x-14,sign.y];
    palm.approach = [palm.x-9,palm.y-2];

    function water(c,t) {
      c.save();
      // A queda segue a inclinação do canal. O reflexo termina antes das duas margens.
      c.fillStyle = '#c2f4bb';
      for (let i=0;i<3;i++) {
        const h = (t*2+i*5)%13;
        c.fillRect(169-Math.floor(h/3),247+h,1,2);
      }
      for (let i=0;i<5;i++) {
        const x=137+(i*13)%27+Math.round(2*Math.sin(t*.26+i));
        c.fillStyle = i%2 ? '#51c597' : '#8fdfab';
        c.fillRect(x,267+i*4,3+(i+t)%4,1);
      }
      const age=t-pond.sippedAt;
      if (age>=0 && age<13) {
        c.fillStyle='#ddffcc';
        for (let i=0;i<20;i++) {
          const a=i*Math.PI/10;
          c.fillRect(Math.round(pond.x+2+(2+age*.46)*Math.cos(a)),Math.round(pond.y+3+(1+age*.2)*Math.sin(a)),1,1);
        }
      }
      c.restore();
    }

    function air(c,t,moving) {
      // O escaravelho deixa a margem quando o pet chega e volta pelo mesmo caminho.
      const tick=moving?t:0, age=tick-pond.arrivedAt;
      const flee=moving && age>=0 && age<64 ? Math.sin(Math.PI*age/64) : 0;
      const x=145+Math.round(5*Math.sin(tick*.06)+12*flee);
      const y=246+Math.round(2*Math.cos(tick*.11)-19*flee);
      c.save();
      c.fillStyle='#552d28';
      c.fillRect(x-2,y-1,5,3); c.fillRect(x-1,y-2,3,5);
      const step=Math.floor(tick/2)%2;
      for (const side of [-1,1]) {
        c.fillRect(x+side*3,y-1-step,1,1);
        c.fillRect(x+side*3,y+2-step,1,1);
      }
      c.fillStyle='#147369'; c.fillRect(x-1,y-1,3,3);
      c.fillStyle='#64e4b4'; c.fillRect(x-1,y-1,1,2);
      c.fillStyle='#ffd267'; c.fillRect(x+1,y,1,1);
      c.restore();
    }
    return {water,air};
  }

  function glacier(props) {
    const byKind = kind => props.find(o => o.kind === kind);
    const shore = byKind('frozenpond'), rock = byKind('boulder'), ice = byKind('icecrystal');
    rock.approach = [rock.x,rock.y+7];
    rock.approachByAct = {esconder:[rock.x,rock.y-7], treinar:[rock.x+14,rock.y+2]};
    rock.climbHeight = 19;
    ice.approach = [ice.x-13,ice.y+2];

    function bob(c,t,moving,id) {
      if (!moving) return;
      const north = id === 'northfloe';
      const age = t-shore.arrivedAt-14;
      const wake = !north && age>=0 && age<24 ? (1-age/24)*Math.sin(age*.85) : 0;
      c.translate(0,Math.round(2*Math.sin(t/(north?8:6))+wake*4));
      c.rotate(.027*Math.sin(t/(north?11:7))+.08*wake);
    }
    function water(c,t) {
      c.save();
      // Os fios caem atrás do arco. A espuma fica no pé de cada queda.
      for (const [x,y,h,w] of [[41,6,18,6],[54,2,18,5],[152,8,21,9]]) {
        for (let i=0;i<w;i++) {
          c.fillStyle='#efffff'; c.globalAlpha=.25+.15*Math.cos(t+i);
          c.fillRect(x+i,y+(t*(2+i%2)+i*7)%(h-4),1,4);
          c.fillRect(x+i,y+h+Math.round(Math.cos(i+t)),2,1);
        }
      }
      const age=t-shore.sippedAt;
      if (age>=0 && age<11) {
        c.globalAlpha=1-age/11; c.fillStyle='#c5f6ff';
        for (let i=0;i<24;i++) {
          const a=i*Math.PI/12;
          c.fillRect(Math.round(shore.x+3+(2+age*.53)*Math.cos(a)),Math.round(shore.y+(1+age*.23)*Math.sin(a)),1,1);
        }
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
      const x=Math.round(143+32*u), y=Math.round(134+22*u-4*Math.sin(Math.PI*u)-leap);
      c.save();
      if (moving) {
        const gust=Math.max(0,Math.sin(t/18));
        c.fillStyle='#f6ffff'; c.globalAlpha=.6*gust;
        for (let i=0;i<24;i++) c.fillRect((i*37+5*t)%202-8,60+(i*71+t)%187,2+Math.round(4*gust),1);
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
    return {bob,water,air};
  }

  function marsh(props) {
    const byKind = kind => props.find(o => o.kind === kind);
    const bank = byKind('pond'), boat = byKind('boat'), root = byKind('log'), reeds = byKind('bush');
    root.approach = [root.x-6, root.y+6];
    root.climbHeight = 18;
    // O abrigo fica na face de trás dos juncos, fora da colisão da raiz.
    reeds.approach = [reeds.x, reeds.y-6];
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
    function ring(c,x,y,age) {
      if (!(age>=0 && age<14)) return;
      c.globalAlpha = .85*(1-age/14);
      c.fillStyle = '#bffbd3';
      for (let i=0;i<26;i++) {
        const a=i*Math.PI/13;
        c.fillRect(Math.round(x+(2+age*.6)*Math.cos(a)),Math.round(y+(1+age*.23)*Math.sin(a)),1,1);
      }
    }
    function water(c,t) {
      c.save();
      for (const [i,[x,y]] of [[13,70],[8,140],[16,246],[36,259],[143,272],[176,92],[178,239]].entries()) {
        const age=(t+i*27)%65;
        if (age<8) {
          c.globalAlpha=.65; c.fillStyle='#bdeba4';
          c.fillRect(x,y+3-Math.floor(age/2),2,1);
        }
        ring(c,x,y,age-8);
      }
      ring(c,bank.x-2,bank.y,t-bank.sippedAt);
      ring(c,174,86,t-boat.arrivedAt-2);
      c.restore();
    }
    function air(c,t,moving) {
      const tick = moving ? t : 0;
      c.save();
      // A névoa rente às margens deixa livres o miolo da luta e as duas pontes.
      for (let i=0;i<7;i++) {
        const x=(i%2?161:23)+9*Math.sin(tick/37+i), y=85+i*28;
        c.save(); c.translate(x,y); c.scale(1,.22);
        const mist=c.createRadialGradient(0,0,1,0,0,33);
        mist.addColorStop(0,'rgba(206,241,195,.18)'); mist.addColorStop(1,'rgba(206,241,195,0)');
        c.fillStyle=mist; c.fillRect(-33,-33,66,66); c.restore();
      }
      for (let i=0;i<13;i++) {
        const a=tick/13+i*7;
        const x=Math.round((i%2?156:29)+13*Math.sin(a*.47)), y=Math.round(58+i*16+4*Math.cos(a));
        c.globalAlpha=.15+.8*Math.max(0,Math.sin(a));
        c.fillStyle='#ebff85'; c.fillRect(x,y,1,1);
        c.globalAlpha*=.23; c.fillRect(x-1,y-1,3,3);
      }
      c.globalAlpha=1;
      const age=t-bank.arrivedAt;
      const k=moving ? (age>=0 ? age : t+115)%208 : 115;
      const u=Math.max(0,Math.min(1,k/8,(78-k)/10));
      const jump=u>0 && u<1;
      const x=Math.round(bank.x+2-17*u), y=Math.round(bank.y-2-10*u-13*Math.sin(Math.PI*u));
      const rows=frog[+jump];
      for (let j=0;j<rows.length;j++) for (let i=0;i<rows[j].length;i++) {
        const color=inks[rows[j][i]];
        if (color) { c.fillStyle=color; c.fillRect(x+i-4,y+j-rows.length,1,1); }
      }
      if (moving) ring(c,x,y,k-8);
      c.restore();
    }
    return {bob,water,air};
  }

  function quarry(props) {
    const stone = props.find(o => o.kind === 'blocks');
    const pick = props.find(o => o.kind === 'pickaxe');
    // A frente do bloco recebe os pés. O pet sobe até a face de cima.
    for (const o of props) if (o.obj) {
      o.approach = [o.x, o.y + 7];
      o.climbHeight = 24;
    }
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
      const k = t-pick.arrivedAt, age = k%15-11;
      if (k<30 && age>=0) {
        c.globalAlpha = 1-age/5;
        for (let i=0; i<7; i++) {
          c.fillStyle = i%2 ? '#ffefaf' : '#8f4829';
          c.fillRect(149+Math.round((i-3)*(age+1)*.6),62-age*(i%3+2)+age*age,2,1);
        }
      }
      c.restore();
    }
    function air(c,t,moving) {
      // A lagartixa foge pelas lascas e volta depois da escalada.
      const elapsed = t-stone.arrivedAt;
      const k = moving ? (elapsed>=0 ? elapsed%196 : (t+95)%196) : 90;
      const u = Math.max(0,Math.min(1,k/14,(80-k)/19));
      const run = u>0 && u<1;
      const x = Math.round(stone.x-26*u), y = Math.round(stone.y-17+8*u+5*Math.sin(Math.PI*u));
      c.save(); c.translate(x,y); c.scale(k<61 ? -1 : 1,1);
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

  function cavern(props) {
    const pool = props.find(o => o.kind === 'cavepool');
    const crystals = props.filter(o => o.kind === 'crystal');
    function ground(c, t) {
      c.save();
      c.globalCompositeOperation = 'screen';
      for (const o of crystals) {
        const x = Math.round(o.x), y = Math.round(o.y);
        const glow = c.createRadialGradient(x,y,1,x,y,19);
        glow.addColorStop(0, x < 94 ? '#34fff2' : '#dc73ff');
        glow.addColorStop(1, 'transparent');
        c.globalAlpha = .31 + .12*Math.sin((t+o.r*5)/11);
        c.fillStyle = glow; c.fillRect(x-19,y-19,38,38);
      }
      // A espuma fica nas duas soleiras. Os fios correm só dentro da queda.
      c.fillStyle = '#bcffff';
      for (const [x,y,h,w] of [[21,73,13,5],[14,92,21,7]]) {
        for (let i=0; i<w; i++) {
          c.globalAlpha = .32 + .18*Math.sin(t+i);
          c.fillRect(x+i,y+(t*(2+i%2)+i*7)%(h-3),1,3);
          c.fillRect(x+i-1,y+h+Math.round(Math.sin(t+i)),2,1);
        }
      }
      for (let i=0; i<17; i++) {
        c.globalAlpha = .46*Math.max(0,Math.sin(t/3+i*5));
        c.fillRect(3+i*7%14,117+i*11%55,2+i%3,1);
      }
      const age = t-pool.sippedAt;
      if (age>=0 && age<12) {
        c.globalAlpha = 1-age/12;
        for (let i=0;i<24;i++) {
          const a=i*Math.PI/12;
          c.fillRect(Math.round(pool.x-3+(2+age*.55)*Math.cos(a)),Math.round(pool.y+age*.24*Math.sin(a)),1,1);
        }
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
      const age = t-pool.arrivedAt;
      const phase = moving ? (age>=0 ? age%256 : t%256) : 0;
      const u = Math.min(1,phase/68), flight = Math.sin(Math.PI*u);
      const x = Math.round(78-55*flight+13*Math.sin(2*Math.PI*u));
      const y = Math.round(35+51*flight+5*Math.sin(4*Math.PI*u));
      c.save(); c.translate(x,y);
      if (u===0 || u===1) c.scale(1,-1);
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
  function peak(props) {
    const find = kind => props.find(o => o.kind === kind);
    const pool = find('frozenpond'), snowman = find('snowman'), lamp = find('lamp');
    if (!pool?.approach || !snowman || !lamp) return null;
    const wind = t => Math.max(0, Math.sin(t * Math.PI / 48)) ** 3;
    function ground(c, t, moving) {
      const tick = moving ? t : 0;
      c.save();
      c.translate(Math.round(pool.x), Math.round(pool.y));
      // O leito é um recorte da corrente. Só a luz e os anéis se deslocam.
      c.fillStyle = '#e4fbff';
      for (const [x,y,w] of [[-9,-2,4],[-5,-3,3],[2,-3,3],[7,-1,2],[-8,2,3],[-4,3,6],[3,2,4]]) c.fillRect(x,y,w,1);
      c.fillStyle = '#84d7df';
      c.fillRect(-6 + Math.round(Math.sin(tick/5)*2), 1, 4, 1);
      c.fillRect(4, -1, 2, 1);
      const age = t - pool.sippedAt;
      if (moving && age >= 0 && age < 10) {
        c.globalAlpha = 1 - age/10; c.fillStyle = '#f4ffff';
        const r = Math.min(6, 1+age);
        for (let i = 0; i < 20; i++) {
          const a = Math.PI*i/10;
          c.fillRect(-2 + Math.round(r*Math.cos(a)), Math.round(r*.34*Math.sin(a)), 1, 1);
        }
      }
      c.restore();
      if (!moving) return;
      c.save();
      // A corrente corre para fora da ponte em faixas estreitas de espuma.
      for (let i=0; i<24; i++) {
        const v = (i*13 + t*2) % 29;
        const x = 87 + i*7%22 + Math.round(v*.27 + Math.sin(v/5)*3);
        c.fillStyle = v < 10 ? '#7ad9f0' : '#e7fcff';
        c.globalAlpha = .65*Math.sin(v*Math.PI/29);
        c.fillRect(x, 266+v, 2+i%3, 1);
      }
      for (let i=0; i<7; i++) {
        const age = (t + i*6) % 42, size = 2 + Math.floor(age/7);
        const x = 13 + Math.round(age*(.14 + .32*wind(t-age)) + 2*Math.sin((t+i)/6));
        c.fillStyle = '#f5f1ef'; c.globalAlpha = .48*(1-age/42);
        c.fillRect(x-size/2, 49-age, size, Math.ceil(size*.65));
      }
      c.restore();
    }
    function air(c, t, moving) {
      c.save();
      const tick = moving ? t : 0, gust = wind(tick);
      if (gust > 0) {
        c.fillStyle = '#fff'; c.globalAlpha = gust*.68;
        for (let i=0; i<28; i++) {
          const x = (i*31 + tick*(2+i%3))%200 - 10;
          const y = (i*53 + tick + Math.round(3*Math.sin(i+tick/4)))%300;
          c.fillRect(x,y,1+Math.round(gust*(i%5)),1);
        }
      }
      c.globalAlpha = 1;
      // Entre o braço do boneco e o alto do lampião, longe do miolo da luta.
      const phase = tick % 176;
      const trip = Math.max(0, Math.min(1, (phase-38)/42, (156-phase)/42));
      const u = (1-Math.cos(trip*Math.PI))/2;
      const age = moving ? (tick-snowman.arrivedAt)/32 : -1;
      const lift = age >= 0 && age < 1 ? Math.sin(age*Math.PI)*(1-u) : 0;
      const x = Math.round((snowman.x-11)*(1-u) + lamp.x*u + Math.sin(Math.PI*u)*9 - lift*7);
      const y = Math.round((snowman.y-10)*(1-u) + (lamp.y-8)*u - lift*15);
      const flap = lift > 0 || (trip > 0 && trip < 1);
      c.translate(x,y); c.scale(phase < 100 ? 1 : -1, 1);
      c.fillStyle = '#162641'; c.fillRect(-3,-5,4,4); c.fillRect(-2,-4,5,4); c.fillRect(3,-3,3,1);
      c.fillStyle = '#e28344'; c.fillRect(-2,-3,3,2); c.fillRect(-4,-3,1,1);
      c.fillStyle = '#fff8d2'; c.fillRect(-2,-4,1,1); c.fillRect(0,-1,2,1);
      const wing = flap ? [-3,-1,1,-1][tick%4] : 0;
      c.fillStyle = '#375b83'; c.fillRect(0,-3+wing,3,2); c.fillRect(2,-3+wing,2,1);
      if (flap) { c.fillStyle = '#9ac1d6'; c.fillRect(1,-3+wing,3,1); }
      c.restore();
    }
    return {ground, air};
  }

  function compile(plan, atlas, key) {
    const { rects, assets, layers, stream } = plan;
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
    function part(c, p, t, phase) {
      const [x, y] = p.at, [sx, sy, w, h] = rects[p.file];
      if (!p.amplitude || t == null) { put(c, p.file, x, y); return; }
      const bend = Math.sin((t + p.phase + phase) * 2 * Math.PI / p.period) * p.amplitude;
      const pivot = Math.max(1, p.pivot[1]);
      let start = 0, dx = Math.round(bend);
      for (let j = 1; j <= h; j++) {
        const shift = Math.round(bend * Math.max(0, 1 - j / pivot));
        if (shift === dx && j < h) continue;
        c.drawImage(atlas, sx, sy + start, w, j - start, x + dx, y + start, w, j - start);
        start = j; dx = shift;
      }
    }
    const [width, height] = plan.size, sx = 188 / width, sy = 300 / height;
    const painted = width === 1024;
    const floor = buffer(...plan.size), mobile = layers.filter(p => p.amplitude);
    for (const p of layers) if (!p.amplitude) part(floor, p, null, 0);
    const lights = plan.instances.filter(([id]) => assets[id].role === 'glow');
    // Neve acumulada e degelo ficam sob os pés. Só os volumes entram na fila de profundidade.
    for (const [id,x,y] of plan.instances) {
      const obj = assets[id];
      if (obj.role !== 'ground') continue;
      floor.save(); floor.translate(x-obj.anchor[0], y-obj.anchor[1]);
      for (const p of obj.parts) part(floor, p, null, 0);
      floor.restore();
    }
    const rig = plan.instances.filter(([id]) => ['hoist','tool','float'].includes(assets[id].role));
    const props = plan.instances.filter(([id]) => !['glow','ground','hoist','tool','float'].includes(assets[id].role)).map(([id, x, y], i) => {
      const obj = assets[id], [ax, ay] = obj.anchor, [rx, ry] = obj.radius;
      if (key === 'geleira') {
        floor.fillStyle = 'rgba(21,80,135,.23)';
        floor.beginPath(); floor.ellipse(x+14,y+3,rx*1.2,ry,.15,0,Math.PI*2); floor.fill();
      } else if (key === 'pantano' && obj.role === 'log') {
        floor.fillStyle = 'rgba(16,29,14,.31)';
        floor.beginPath(); floor.ellipse(x-34,y+6,44,12,-.3,0,Math.PI*2); floor.fill();
        floor.beginPath(); floor.moveTo(x-35,y); floor.quadraticCurveTo(x+20,y-24,x+114,y-9);
        floor.quadraticCurveTo(x+27,y-6,x-20,y+12); floor.fill();
      } else if (key === 'pedreira') {
        // A sombra acompanha a quina dos blocos e a luz que vem do alto à esquerda.
        floor.save(); floor.translate(x,y);
        floor.fillStyle = 'rgba(89,47,30,.33)';
        floor.beginPath(); floor.moveTo(-rx,-23); floor.lineTo(rx,-28);
        floor.lineTo(rx+44,-5); floor.lineTo(54,33); floor.lineTo(-rx,2);
        floor.closePath(); floor.fill(); floor.restore();
      } else if (obj.role !== 'railing' && !plan.shaded && key !== 'dunas' && key !== 'praia') for (const [radius, alpha] of [[1.8, .18], [1, .32]]) {
        floor.fillStyle = 'rgba(16,26,30,' + alpha + ')';
        floor.beginPath(); floor.ellipse(x, y, rx * radius, ry * radius, 0, 0, Math.PI * 2); floor.fill();
      }
      // Máscara em unidades lógicas, com a mesma origem inteira de petMaskCovers.
      const left = Math.floor((x - ax) * sx), top = Math.floor((y - ay) * sy);
      const extent = n => Math.max(...obj.parts.map(p => p.at[n] + rects[p.file][2 + n]));
      const mask = buffer(Math.ceil(extent(0) * sx) + 1, Math.ceil(extent(1) * sy) + 1);
      mask.scale(sx, sy); mask.translate(x - ax - left / sx, y - ay - top / sy);
      for (const p of obj.parts) part(mask, p, null, 0);
      return { kind: obj.role, x: x * sx, y: y * sy, r: i * 7, obj, left, top, mask: mask.canvas,
        approach: obj.approach && [obj.approach[0] * sx, obj.approach[1] * sy], climbHeight: obj.climb };
    });
    for (const {role, point: [x, y], approach} of plan.contacts) {
      props.push({kind: role, x: x * sx, y: y * sy, contact: [x * sx, y * sy],
        approach: approach && [approach[0] * sx, approach[1] * sy]});
    }
    if (key === 'praia') {
      // A sombra já faz parte da areia. Os apoios ficam fora do casco e das raízes.
      const byKind = kind => props.find(o => o.kind === kind);
      byKind('boat').approach = [147,199];
      byKind('palm').approach = [27,125];
      byKind('shell').approach = [121,249];
      byKind('star').approach = [63,245];
      const rock = byKind('rock');
      rock.approach = [171,114];
      rock.approachByAct = {treinar:[153,107]};
      rock.climbHeight = 16;
    }
    const shore = key === 'dunas' ? desert(props) : key === 'geleira' ? glacier(props) : key === 'pantano' ? marsh(props) : null;
    const yard = key === 'pedreira' ? quarry(props) : null;
    const cave = key === 'gruta' ? cavern(props) : null;
    const summit = key === 'pico' ? peak(props) : null;
    const woods = key === 'bosque' ? woodland(props) : null;

    const forge = key === 'vulcao' ? volcano(floor, props) : null;
    function ground(c, t, moving) {
      c.save(); c.scale(sx, sy);
      if (painted) c.imageSmoothingEnabled = true;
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
        if (role === 'float') shore.bob(c,t,moving,id);
        else c.rotate(yard.angle(role,t,moving));
        c.translate(-anchor[0],-anchor[1]);
        for (const p of parts) part(c,p,null,0);
        c.restore();
      }
      if (moving) forge?.heat(c, t);
      if (stream) put(c, stream.frames[moving ? Math.floor(t * stream.fps / 8) % stream.frames.length : 0], ...stream.at);
      for (const p of mobile) part(c, p, moving ? t : null, 0);
      c.restore();
      if (moving) shore?.water(c,t);
      if (moving) woods?.water(c, t);
      if (moving) yard?.ground(c,t);
      if (moving) cave?.ground(c,t);
      summit?.ground(c, t, moving);
    }
    function draw(c, o, t, moving) {
      const [ax, ay] = o.obj.anchor;
      c.save(); c.scale(sx, sy); c.translate(o.x / sx - ax, o.y / sy - ay);
      for (const p of o.obj.parts) {
        if (p.role === 'fruit' && o.pickedUntil > t) continue;
        part(c, p, moving ? t : null, o.r);
      }
      c.restore();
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
    // A banca cresce com a barraca. O balcão cobre os pés de quem atende.
    function stall(c, key, x, y, level, vendor) {
      if (!assets[key]) return false;
      const {parts, anchor} = assets[key], scale = (52 + level) / 320;
      c.save(); c.translate(x, y); c.scale(scale, scale); c.translate(-anchor[0], -anchor[1]);
      c.imageSmoothingEnabled = true;
      c.fillStyle = 'rgba(54, 29, 20, .26)';
      c.beginPath(); c.ellipse(170, 289, 153, 20, 0, 0, Math.PI * 2); c.fill();
      for (const p of parts) part(c, p, null, 0);
      c.save(); c.beginPath(); c.rect(0, 0, 320, key === 'ferreiro' ? 207 : 192); c.clip();
      c.translate(160, key === 'ferreiro' ? 246 : 235); c.scale(6, 6);
      vendor(c); c.restore();
      if (level >= 6) {
        c.fillStyle = level === 10 ? '#ffdb71' : '#f6bc68';
        for (let i = 0; i < level - 5; i++) {
          c.save(); c.translate(160 + (i - (level - 6) / 2) * 14, 48); c.rotate(Math.PI/4); c.fillRect(-4,-4,8,8); c.restore();
        }
      }
      c.restore();
      return true;
    }
    return {props, ground, draw, path, painted, shaded: !!plan.shaded, stall, air: forge?.air ?? woods?.air ?? summit?.air ?? cave?.air ?? yard?.air ?? shore?.air};
  }
  // A Arena também pode estar aberta fora do mapa, inclusive com a animação parada.
  function whenReady(key, redraw) {
    if (!get(key)) cache.get(key)?.ready.then(() => { if (cache.get(key)?.scene) redraw(); });
  }
  return {get, whenReady};
})();
