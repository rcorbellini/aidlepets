"""Confere uma cena em seis telas no servidor de QA com o bichinho já no local."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
from qa_shots import COOKIE, session

# Compara o cenário isolado, para os golpes e o relógio da defesa não falsearem a prova.
CHECK = """() => {
  const { scene, props, W } = PET.layout;
  const draw = (t, moving) => {
    const cv = document.createElement('canvas');
    cv.width = W * 2; cv.height = 600;
    const ctx = cv.getContext('2d');
    ctx.scale(2,2); ctx.imageSmoothingEnabled = false;
    scene.ground(ctx,t,moving);
    for (const o of props) if (o.obj) scene.draw(ctx,o,t,moving);
    return cv.toDataURL();
  };
  return {
    still: draw(3,false) === draw(9,false),
    live: draw(3,true) !== draw(9,true),
    tall: PET_H === 300 && W === 188,
    fits: document.documentElement.scrollWidth <= innerWidth,
    canvas: PET_DRAW_ERR.size === 0,
    walk: scene.path({x:75,y:125},{x:15,y:105}).length > 0,
  };
}"""


# Na Praia, a rota até a espuma deve terminar nos dois contatos, sem atravessar a tela.
BATH = """() => {
  const tick = PET.tick, random = Math.random;
  const ponds = PET.layout.props.filter(p => p.kind === 'pond');
  try {
    const {props,W}=PET.layout;
    for (const [act,kind] of [['explorar','boat'],['explorar','shell'],['explorar','star'],
      ['cochilar','palm'],['escalar','rock'],['treinar','rock']]) {
      const near=props.filter(o=>PET_ACT_SPOTS[act].includes(o.kind));
      const target=near.find(o=>o.kind===kind);
      const a={x:82,y:124,habits:{acts:{[act]:1}}};
      const rolls=[0,.5,.5,(near.indexOf(target)+.5)/near.length];
      Math.random=()=>rolls.shift()??.5;
      petPlan(a,W);
      if (!target || a.plan.prop!==target) throw Error('Alvo incorreto em '+act+' '+kind);
      const arrived=target.arrivedAt;
      try {
        for (let i=0;i<650 && a.plan?.phase==='go';i++) { PET.tick++; petStep(a,W,true); }
        if (a.plan?.phase!=='do' || Math.hypot(a.x-a.plan.x,a.y-a.plan.y)>2)
          throw Error('Aproximação interrompida em '+act+' '+kind);
        petStep(a,W,false);
        if (a.plan) return false;
      } finally { target.arrivedAt=arrived; }
    }
    for (const o of props.filter(o=>['palm','boat'].includes(o.kind))) {
      const a={x:o.x-12,y:o.y-26,rows:Array(24).fill('#'.repeat(24))};
      if (petMaskCovers(o.mask,o.left,o.top,a)<=PET_SEE_THROUGH) throw Error('Cobertura de '+o.kind);
    }
    return ponds.length === 2 && ponds.every((o, i) => {
      const a = {x: 85, y: 140, habits: {acts: {agua: 1}}};
      // Força a escolha da margem e o banho só neste quadro de QA.
      const rolls = [0, .5, .5, (i+.5)/ponds.length, 0];
      Math.random = () => rolls.shift() ?? 0;
      petPlan(a, PET.layout.W);
      if (!a.plan.swim || a.plan.prop !== o) return false;
      for (let k=0; k<600 && a.plan.phase === 'go'; k++) {
        PET.tick++;
        petStep(a, PET.layout.W, true);
      }
      return a.plan.phase === 'do' && a.x === o.x-12 && a.y === o.y-24;
    });
  } finally { PET.tick = tick; Math.random = random; }
}"""


# No meio da viagem, a primeira bola cruza o topo do arco. Só depois vem a mancha.
INK = """() => {
  const cv = document.createElement('canvas');
  cv.width = 160; cv.height = 100;
  const c = cv.getContext('2d');
  const o = {key:'kraken', src:[20,60], s:1, k:petBossK('kraken')};
  const targets = [{x:120,y:60,m:[120,60],at:.5}];
  const alpha = (x,y) => c.getImageData(x,y,1,1).data[3];
  petBossMoveDraw(c,o,targets,.35,0,'air');
  const arc = alpha(70,50) && !alpha(120,60);
  c.clearRect(0,0,160,100);
  petBossMoveDraw(c,o,targets,.5,0,'air');
  return !!arc && !!alpha(120,60);
}"""


# As peças da pintura têm escala diferente da do Bosque. A prova usa o compositor
# do jogo, o passeio real, os dois sentidos e as mesmas máscaras que a defesa.
VOLCANO = """() => {
  const { scene, props, W } = PET.layout, tick = PET.tick, random = Math.random;
  const objects = props.filter(o => o.obj);
  const shrub = objects.find(o => o.kind === 'bush');
  const startled = shrub.startled;
  try {
    const coverage = objects.map(o => {
      const a = {x:o.x-12, y:o.y-26, rows:Array(24).fill('#'.repeat(24))};
      const mask = () => o.y > a.y + 24 && petMaskCovers(o.mask,o.left,o.top,a) > PET_SEE_THROUGH;
      const behind = mask();
      a.y += 6;
      return behind && !mask() && o.mask.width < 32 && o.mask.height < 32;
    });
    const sample = (t, moving, air) => {
      const cv = document.createElement('canvas');
      cv.width=376; cv.height=600;
      const c=cv.getContext('2d'); c.scale(2,2);
      if (air) scene.air(c,t,moving);
      else scene.ground(c,t,moving);
      return cv.toDataURL();
    };
    const fauna = sample(0,true,true) !== sample(36,true,true)
      && sample(0,false,true) === sample(36,false,true);
    const actions = {};
    if (!calmMotion()) for (const [act,kind,side=0] of [['cheirar','bush'],['aquecer','torch'],['aquecer','torch',1],['aquecer','lava'],
        ['explorar','minecart'],['explorar','obsidian'],['escalar','boulder']]) {
      const near = props.filter(o => PET_ACT_SPOTS[act].includes(o.kind));
      const index = near.findIndex(o => o.kind === kind) + side;
      const a = {x:82,y:124,habits:{acts:{[act]:1}}};
      const rolls = [0,.5,.5,(index+.5)/near.length];
      Math.random = () => rolls.shift() ?? 0;
      petPlan(a,W);
      const target = a.plan.prop;
      for (let i=0;i<600 && a.plan.phase==='go';i++) {
        PET.tick++; petStep(a,W,true);
      }
      const reached = a.plan.phase==='do' && target.kind===kind
        && Math.hypot(a.x-a.plan.x,a.y-a.plan.y) <= 4;
      PET.tick++;
      const gesture = petStep(a,W,true);
      petStep(a,W,false);
      actions[kind+side] = reached && !!gesture?.pose && !a.plan
        && (kind!=='bush' || shrub.startled===PET.tick-1);
    }
    return {depth:coverage.length===3 && coverage.every(Boolean), fauna, ...actions};
  } finally { PET.tick=tick; Math.random=random; shrub.startled=startled; }
}"""


# O apoio fica em terra mesmo quando a boca toca a água. A reação só começa
# depois da chegada. Use o plano do jogo para conferir também a interrupção.
WOODLAND = """() => {
  const { scene, props, W } = PET.layout, tick = PET.tick;
  const pond = props.find(o => o.kind === 'pond');
  const berry = props.find(o => o.kind === 'berrybush');
  const {arrivedAt, sippedAt} = pond, picked = berry.pickedUntil;
  const sample = (t, moving, air) => {
    const cv = document.createElement('canvas');
    cv.width=376; cv.height=600;
    const c=cv.getContext('2d'); c.scale(2,2);
    if (air) scene.air(c,t,moving); else scene.ground(c,t,moving);
    return cv.toDataURL();
  };
  const result = {};
  try {
    result.fauna = sample(0,true,true) !== sample(46,true,true)
      && sample(0,false,true) === sample(46,false,true);
    result.depth = props.filter(o => o.obj && ['tree','pine'].includes(o.kind)).filter(o => {
      const actor = {x:o.x-12,y:o.y-28,rows:Array(24).fill('#'.repeat(24))};
      return petMaskCovers(o.mask,o.left,o.top,actor) > PET_SEE_THROUGH;
    }).length >= 2;
    if (calmMotion()) return result;
    const start = (act,x,y) => {
      const a = {x,y,habits:{acts:{[act]:1}}};
      petPlan(a,W);
      return a;
    };
    const step = a => { PET.tick++; return petStep(a,W,true); };
    const walk = a => {
      for (let n=0;n<650 && a.plan?.phase==='go';n++) step(a);
      return a.plan?.phase==='do';
    };
    const interrupted = start('agua',82,124);
    step(interrupted); petStep(interrupted,W,false);
    result.cancel = !interrupted.plan && pond.sippedAt===sippedAt && pond.arrivedAt===arrivedAt;
    result.shore = [[82,124],[46,175],[112,90]].every(([x,y]) => {
      const a = start('agua',x,y);
      if (!walk(a) || a.x+12!==pond.approach[0] || a.y+24!==pond.approach[1]) return false;
      const hits = [];
      for (let i=1;i<=44;i++) {
        const gesture = step(a);
        if (pond.sippedAt===PET.tick && gesture?.pose==='drink' && !gesture.flip) hits.push(i);
      }
      return hits.join(',')==='4,20' && !a.plan;
    });
    pond.sippedAt = undefined;
    const water = sample(10,true,false);
    pond.sippedAt = 7;
    result.ripple = sample(10,true,false)!==water && sample(10,false,false)===sample(20,false,false);
    // As samambaias também servem para forragear: a prova escolhe o arbusto das frutas.
    const near = props.filter(o => PET_ACT_SPOTS.forragear.includes(o.kind)), random = Math.random;
    const rolls = [0,.5,.5,(near.indexOf(berry)+.5)/near.length];
    Math.random = () => rolls.shift() ?? .5;
    const a = start('forragear',82,124);
    Math.random = random;
    a.plan.found = true;
    if (walk(a)) for (let i=1;i<=24;i++) step(a);
    result.harvest = berry.pickedUntil === PET.tick+48;
    return result;
  } finally {
    PET.tick = tick; pond.arrivedAt = arrivedAt; pond.sippedAt = sippedAt; berry.pickedUntil = picked;
  }
}"""


# Confira a aproximação, a reação da fauna e a interrupção da ação.
VISIT = """place => {
  const yard=place==='pedreira', swamp=place==='pantano';
  const {water,trigger,visits,frame=90,moment=100,volumes=2} = {
    dunas: {water:'pond',trigger:'pond',volumes:3,frame:12,visits:[
      ['agua','pond'],['explorar','sign'],['explorar','statue'],['cheirar','flower'],
      ['cochilar','palm'],['escalar','boulder'],['esconder','boulder'],['treinar','boulder']]},
    geleira: {water:'frozenpond',trigger:'frozenpond',frame:12,visits:[
      ['agua','frozenpond'],['explorar','icecrystal'],['escalar','boulder'],['esconder','boulder'],['treinar','boulder'],['cochilar','pine']]},
    pantano: {water:'pond',trigger:'pond',visits:[
      ['agua','pond'],['explorar','boat'],['cheirar','mushroom'],['cochilar','tree'],
      ['forragear','fern'],['escalar','log'],['esconder','bush']]},
    pedreira: {trigger:'blocks',frame:12,visits:[
      ['explorar','minecart'],['explorar','pickaxe'],['escalar','blocks'],['forragear','pile']]},
    gruta: {water:'cavepool',trigger:'cavepool',frame:32,visits:[
      ['agua','cavepool'],['aquecer','torch'],['cheirar','glowshroom'],
      ['explorar','crystal',0],['explorar','crystal',1]]},
    pico: {water:'frozenpond',trigger:'snowman',moment:16,volumes:3,visits:[
      ['explorar','snowman'],['explorar','cabin'],['agua','frozenpond'],
      ['aquecer','lamp'],['escalar','boulder'],['esconder','pine']]},
  }[place];
  const {scene,props,W}=PET.layout, tick=PET.tick, random=Math.random;
  const objects=props.filter(o=>o.obj), contacts=props.filter(o=>o.approach);
  const before=contacts.map(o=>[o,o.arrivedAt,o.sippedAt]);
  try {
    const flight = (t,moving,layer=scene.air) => {
      const cv=document.createElement('canvas');
      cv.width=376; cv.height=600;
      const c=cv.getContext('2d'); c.scale(2,2); layer(c,t,moving);
      return cv.toDataURL();
    };
    const result={
      wings:flight(0,true)!==flight(frame,true) && flight(0,false)===flight(90,false),
      depth:objects.length===volumes && objects.every(o=>{
        const a={x:o.x-12,y:o.y-26,rows:Array(24).fill('#'.repeat(24))};
        const obscured=()=>o.y>a.y+24 && petMaskCovers(o.mask,o.left,o.top,a)>PET_SEE_THROUGH;
        const covered=obscured(); a.y+=6;
        return covered && !obscured();
      })
    };
    if (calmMotion()) return result;
    for (const [act,kind,offset=0] of visits) {
      const near=props.filter(o=>PET_ACT_SPOTS[act].includes(o.kind));
      const index=near.findIndex(o=>o.kind===kind)+offset;
      const a={x:82,y:124,habits:{acts:{[act]:1}}};
      const rolls=[0,.5,.5,(index+.5)/near.length];
      Math.random=()=>rolls.shift()??0;
      petPlan(a,W);
      const target=a.plan.prop;
      for (let i=0;i<650 && a.plan?.phase==='go';i++) { PET.tick++; petStep(a,W,true); }
      const reached=a.plan?.phase==='do' && target===near[index] && target.kind===kind &&
        Math.hypot(a.x-a.plan.x,a.y-a.plan.y)<=(target.approach?2:4);
      if (kind===trigger) {
        target.arrivedAt=undefined;
        const perched=flight(moment,true);
        target.arrivedAt=moment-16;
        result.startled=perched!==flight(moment,true);
      }
      if (['geleira','dunas'].includes(place) && act==='esconder') result.behind=reached && a.y+24<target.y;
      if (['geleira','dunas'].includes(place) && act==='escalar') result.front=reached && a.y+24>target.y;
      if (swamp && kind==='boat') {
        const moment=PET.tick+3, rocked=flight(moment,true,scene.ground);
        target.arrivedAt=undefined;
        result.boatWake=rocked!==flight(moment,true,scene.ground);
      }
      if (yard && kind==='pickaxe') {
        const strike=PET.tick+11, active=flight(strike,true,scene.ground);
        target.arrivedAt=undefined;
        result.chips=active!==flight(strike,true,scene.ground);
      }
      let gesture;
      const frames=act==='escalar'?8:4;
      for (let i=0;i<frames;i++) { PET.tick++; gesture=petStep(a,W,true); }
      if (kind===water && (swamp || ['geleira','dunas'].includes(place))) {
        const ripple=flight(PET.tick,true,scene.ground);
        const sip=target.sippedAt; target.sippedAt=undefined;
        result.ripple=ripple!==flight(PET.tick,true,scene.ground);
        target.sippedAt=sip;
      }
      if (yard && kind==='blocks') result.climb=Math.abs(a.y+24+gesture.dy-(target.y-17))<2;
      petStep(a,W,false);
      result[act+kind+offset]=!!(reached && gesture?.pose && !a.plan &&
        (kind!==water || (gesture.pose==='drink' && target.sippedAt===PET.tick)));
    }
    return result;
  } finally {
    for (const [o,arrived,sipped] of before) { o.arrivedAt=arrived; o.sippedAt=sipped; }
    PET.tick=tick; Math.random=random;
  }
}"""


def run(root: Path, place: str):
    token, url = session(root, "boss")
    out = root / "scenes" / place
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        for width in (390, 320, 1200):
            for theme in ("light", "dark"):
                context = browser.new_context(
                    viewport={"width": width, "height": 970},
                    color_scheme=theme,
                    reduced_motion="reduce" if width == 320 else "no-preference",
                )
                context.add_cookies([{"name": COOKIE, "value": token, "url": url}])
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e, log=errors: log.append(str(e)))
                page.goto(url + "/#/inicio/bichinho", wait_until="domcontentloaded")
                page.wait_for_function(
                    "key => PET.layout?.key === key && !!PET.layout.scene",
                    arg=place,
                    timeout=15000,
                )
                result = page.evaluate(CHECK)
                if place in ("gruta", "pico", "pedreira", "pantano", "geleira", "dunas"):
                    result.update(page.evaluate(VISIT, place))
                if place == "bosque":
                    result.update(page.evaluate(WOODLAND))
                if place == "vulcao":
                    result.update(page.evaluate(VOLCANO))
                if place == "praia" and width == 390:
                    result["bath"] = page.evaluate(BATH)
                    result["ink"] = page.evaluate(INK)
                page.locator("#pet-scene").screenshot(path=out / f"{width}-{theme}.png")
                assert all(result.values()) and not errors, (
                    width,
                    theme,
                    result,
                    errors,
                )
                print(width, theme, "ok")
                context.close()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--place", default="bosque")
    opt = parser.parse_args()
    run(opt.root, opt.place)
