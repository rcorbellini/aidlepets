"""A vitrine dos desenhos do bichinho que moram na página (app.js), em PNG, ampliados e com o nome de cada um.

O petart.py tem a folha dele (scripts/bichinho_folha.py). O resto da arte (as cenas, os monstrinhos, os chefões, as
coisas do cenário, os itens do rancho, as comidas, o equipamento, os ícones e os mapas) é desenhado pelo app.js num
canvas: aqui a página do servidor de teste pinta cada desenho sozinho, parado (quadro 0), e o script monta a folha.
Desenho que dá erro aparece na saída de texto, com a mensagem.

    uv run python scripts/qa_server.py "$SCRATCH/qa" > "$SCRATCH/qa.log" 2>&1 &
    uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte monstros
    uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte cenas --largura 195
    uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte todas

As partes que andam, poderes (o poder de cada elemento, sozinho e com cada segundo elemento) e combos (os 28 pares), saem em folha
(um quadro por coluna) e em GIF, a 24 quadros por segundo, como a camada dos efeitos. No lugar da luta, no tamanho e com os
monstrinhos de verdade, quem tira é o `scripts/qa_magia.py`.

A parte habilidades tira as doze habilidades da build (a árvore v2) pelo mesmo caminho da luta (`petAbilityLayer`): o tempo
inteiro de cada uma em 48 quadros (os modos de 6 s ficam comprimidos), com quem soltou à esquerda e o alvo à direita.

A parte golpes tira, de cada chefão, a folha e o GIF do golpe dele (`PET_BOSS_MOVES`), da carga ao estouro, no tamanho do
covil e no da Reunião: `golpe-<chefão>.png` e `.gif`.

As partes: cenas, salas (as salas das expedições, cada uma nas três variantes, sem ele), monstros (as cinco poses de cada
espécie, na cor da pintura), especies (cada uma nos seis elementos), jeitos (a comum, a gigante e a blindada), pecas (os
golpes que estouram no alvo, em quatro quadros), chefoes (as poses pintadas de cada um: inteiro, furioso, ferido e o que
sobra), rainha (a Rainha das Doze com cada uma das doze cabeças na frente, nas três fases, no bote e cansada), baus (o baú de
cada chefão: fechado, abrindo e aberto), coisas, icones (os do menu, em pixels), talentos (os ladrilhos pintados dos talentos, das
habilidades e dos poderes, nas três medidas, e o desenho que sobe em cima de quem usa), mapas, barracas (cada barraca da feira nos níveis de 1 a 10, lado a
lado) e obra (os quadros da animação de quando a barraca sobe). Os itens pintados, cada um no tamanho grande e no pequeno:
equipamento (as dezoito formas em cada material), unicos, reliquias, armas, comidas, itens (os berrantes, os baús e o bilhete
da encomenda), achados (o que sai do baú, os caixotes e os prêmios) e rancho. A cena sai sem os bichinhos, o tempo e a noite: é o cenário parado, do jeito que a página guarda. O PNG se olha com a
ferramenta de leitura.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_shots import COOKIE, session  # noqa: E402

from cardline import petunique  # noqa: E402

PARTS = ("cenas", "salas", "monstros", "especies", "jeitos", "pecas", "chefoes", "rainha", "baus", "coisas", "rancho", "comidas", "equipamento", "unicos", "reliquias", "armas", "itens", "achados", "icones", "talentos", "mapas", "barracas", "obra",
         "poderes", "combos", "rastros", "emvolta", "golpes", "habilidades")
GOLPE_F = 44  # o golpe de cada chefão: 44 quadros a 24 por segundo, do começo da carga em diante
GOLPE_KEYS = (0, 4, 8, 11, 14, 16, 18, 20, 23, 27, 32, 40)  # os quadros da folha: a carga, a entrega, o acerto e o que fica
ANIM = {"poderes": 32, "combos": 39, "rastros": 24, "emvolta": 24, "habilidades": 48}  # os efeitos que andam: quantos quadros a 24 por segundo, como a camada dos efeitos (o poder dura 1,3 s; o combo, 1,6)
# o que a página pinta para cada parte: uma lista de {name, url} (ou {name, error})
PAINT = r"""
async ([part, W, fundo, uniq]) => {
  const ANIM_JS = { poderes: 32, combos: 39 };
  const out = [], els = ['brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha'];
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const add = (name, fn) => { try { const c = fn(); if (c) out.push({ name, url: c.toDataURL() }); } catch (e) { out.push({ name, error: String(e && e.message || e) }); } };
  const glyph = rows => { const c = mk(rows[0].length, rows.length), x = c.getContext('2d'); x.fillStyle = '#f4f4f4';
    rows.forEach((r, j) => [...r].forEach((ch, i) => { if (ch === '#') x.fillRect(i, j, 1, 1); })); return c; };
  const ready = async (ok) => { for (let i = 0; i < 80 && !ok(); i++) await new Promise(r => setTimeout(r, 100)); };  // a pintura chega em arquivo: espera o atlas
  const pairs = PET_COMBO_ORDER.flatMap((a, i) => PET_COMBO_ORDER.slice(i).map(b => [a, b]));
  if (['poderes', 'combos', 'habilidades'].includes(part)) await ready(() => petMagic.warm({ els: ['neutro', ...els], s: [1], pairs: part === 'combos' ? pairs : [], big: [1.3] }));
  if (part === 'emvolta') for (const key of Object.keys(PET_VEIL_FX)) for (let t = 0; t < 24; t++) add(`${key} ${t}`, () => {  // a aura e as asas em volta de um bichinho parado (a silhueta dá a escala)
    const D = 3, c = mk(60 * D, 44 * D), x = c.getContext('2d');
    x.setTransform(D, 0, 0, D, 0, 0); x.imageSmoothingEnabled = false;
    x.fillStyle = fundo === 'escuro' ? '#2a3a2a' : '#6f9c48'; x.fillRect(0, 0, 60, 44); petSnap(x);
    const px = 18, py = 14, top = py + 3;
    x.globalAlpha = .25; petDisc(x, '#000', px + 12, py + 23, 7, 1); x.globalAlpha = 1;
    PET_VEIL_FX[key](x, px + 12, py + 24, top, t, 'back');
    petPx(x, '#2a2430', px + 5, top, 14, 24 - 3); petPx(x, '#5a5068', px + 6, top + 1, 12, 24 - 5);
    PET_VEIL_FX[key](x, px + 12, py + 24, top, t, 'front');
    return c;
  });
  if (part === 'habilidades') {  // as habilidades da build, pela camada da luta: quem soltou (o volume) à esquerda e o alvo à direita
    const logs = { furia: [[1, 0, 'furia', 0, 7]], tiro: [[1.8, 0, 'tiro', 1]], cambalhota: [[1, 0, 'cambalhota', 1]],
      leque: [[1, 0, 'leque', 0, 7]], meteoro: [[2, 0, 'meteoro', 2]], avatar: [[1, 0, 'avatar', 0, 7]],
      investida: [[1, 0, 'investida', 2]], brado: [[1, 0, 'brado', 3]], carapaca: [[1, 0, 'carapaca', 0], [5, 0, 'carapaca', 2, 120]],
      casca_emprestada: [[1, 0, 'casca_emprestada', 1, 1, 5]], abraco: [[1, 0, 'abraco', 1, 1, 4]], compasso: [[1, 0, 'compasso', 0, 7]] };
    const elOf = { leque: 'raio', meteoro: 'brasa', avatar: 'mare' };
    for (const [key, log] of Object.entries(logs)) {
      const span = petAbilitySpan(log, 0), a0 = span[0] - .15, a1 = span[1];
      for (let k = 0; k < 48; k++) add(`${key} ${k}`, () => {
        const D = 3, c = mk(110 * D, 84 * D), x = c.getContext('2d'), time = a0 + (a1 - a0) * k / 47;
        x.setTransform(D, 0, 0, D, 0, 0); x.imageSmoothingEnabled = false;
        x.fillStyle = fundo === 'escuro' ? '#2a3a2a' : '#6f9c48'; x.fillRect(0, 0, 110, 84);
        const fx = 34, fy = 70, tx = 82, ty = 70, things = [];
        for (const [bx, by, col] of [[fx, fy, '#5a5068'], [tx, ty, '#7a3a3a']]) things.push({ y: by, draw: () => {
          x.globalAlpha = .25; petDisc(x, '#000', bx, by, 7, 1); x.globalAlpha = 1;
          petPx(x, '#2a2430', bx - 7, by - 21, 14, 21); petPx(x, col, bx - 6, by - 20, 12, 19); } });
        petAbilityLayer(things, x, log, time, Math.floor(time * 8), { foot: i => i ? [tx, ty] : [fx, fy], top: () => fy - 21, el: () => elOf[key] || 'brasa',
          foe: () => [tx, ty - 10], land: () => [tx, ty], dir: () => 1 });
        things.sort((p, q) => p.y - q.y).forEach(t => t.draw());
        return c;
      });
    }
  }
  if (part === 'rastros') for (const key of Object.keys(PET_TRAIL_FX)) {  // o rastro andando: o bichinho (a sombra dele) atravessa o chão, na densidade 3 da cena
    const a = { sprite: { trail: key }, moving: true, flip: false };
    for (let t = 0; t < 24; t++) add(`${key} ${t}`, () => {
      const D = 3, c = mk(80 * D, 40 * D), x = c.getContext('2d');
      x.setTransform(D, 0, 0, D, 0, 0); x.imageSmoothingEnabled = false;
      x.fillStyle = fundo === 'escuro' ? '#2a3a2a' : '#6f9c48'; x.fillRect(0, 0, 80, 40);
      const px = 4 + t * 2, py = 12;
      petTrail(x, a, px, py, t);
      x.globalAlpha = .25; petDisc(x, '#000', px + 12, py + 23, 7, 1); x.globalAlpha = 1;
      petPx(x, '#2a2430', px + 6, py + 6, 12, 17); petPx(x, '#5a5068', px + 7, py + 7, 10, 15);  // o bichinho, só o volume (a escala)
      return c;
    });
  }
  if (part === 'cenas') for (const key of Object.keys(PET_SCENES)) {  // o lugar pintado, com as peças soltas dele e as bancas da Feira (as do nível de quem joga)
    petScenery.get(key);
    await ready(() => petScenery.get(key) && (key !== 'feira' || petStalls.ready()));
    add(key, () => {
      const scene = petScenery.get(key), w = 188, c = mk(2 * w, 600), x = c.getContext('2d'), was = [PET_H, PET.layout];
      if (!scene) throw new Error('a pintura não carregou');
      PET_H = 300; PET.layout = { key };
      x.scale(2, 2); x.imageSmoothingEnabled = false;
      scene.ground(x, 0, false);
      for (const o of [...scene.props, ...petLayout(key, w)].filter(o => !o.contact).sort((a, b) => a.y - b.y)) {
        if (o.obj) scene.draw(x, o, 0, false);
        else if (o.decor) petRanch.draw(x, o.kind, o.x, o.y);
        else PET_PROPS[o.kind](x, o.x, o.y, 0);
      }
      [PET_H, PET.layout] = was;
      return c;
    });
  }
  if (part === 'salas') for (const [to, types] of Object.entries(PET_TRIP_TYPES)) for (const type of types) {  // a sala chega em arquivo: espera o atlas dela
    await ready(() => petRooms.ready(type));
    for (let v = 0; v < 3; v++) add(`${to}.${type} ${v}`, () => petTripStill(to, type, v, W, PET_TRIP_SEA.has(type) ? 1 + ((v + types.indexOf(type)) % 4) : 0));
  }
  const mob = (key, el, o) => { const c = mk(120, 100), x = c.getContext('2d'); x.scale(2, 2); x.imageSmoothingEnabled = false; petMobs.shadow(x, 30, 44, petMobs.size(key, o?.mod)[0] * .4); petMobs.draw(x, key, el, 30, 44, o); return c; };
  if (['monstros', 'especies', 'jeitos', 'pecas', 'poderes', 'combos'].includes(part)) for (const name of Object.keys(PET_PACKS.monstros.atlas)) await ready(() => petMobs.sheet(name));
  if (part === 'monstros') for (const key of Object.keys(petMobs.bichos)) ['parado', 'passo', 'prepara', 'ataca', 'apanha'].forEach((name, pose) => add(`${key} ${name}`, () => mob(key, null, { pose })));
  if (part === 'especies') for (const key of Object.keys(petMobs.bichos)) for (const el of els) add(`${key} ${el}`, () => mob(key, el));
  if (part === 'jeitos') for (const key of Object.keys(petMobs.bichos)) for (const mod of [null, 'gigante', 'blindado']) add(`${key} ${mod || 'comum'}`, () => mob(key, null, { mod }));
  if (part === 'pecas') for (const [name, g] of Object.entries(PET_PACKS.monstros.golpes)) for (const el of g.el ? els : [null]) for (let i = 0; i < 4; i++) add(`${name} ${el || ''} ${i}`, () => {
    const c = mk(80, 72), x = c.getContext('2d'); x.scale(2, 2); x.imageSmoothingEnabled = false; petMobs.piece(x, name, el, i, 20, 18); return c; });
  const boss = (w, h, body, o) => { const c = mk(2 * w, 2 * h), x = c.getContext('2d'), cv = body(); x.scale(2, 2); x.imageSmoothingEnabled = false;  // o chefão com o pé no meio, a sombra e o que anda nele
    petChiefs.shadow(x, cv.key, w / 2, h - 6); petCvDraw(x, cv, (w - cv.width) / 2, h - 4 - cv.height); petChiefs.live(x, cv, w / 2, h - 6, { phase: o.phase || 1, tick: o.tick || 0 }); return c; };
  if (part === 'chefoes') for (const key of Object.keys(petChiefs.bichos)) {
    await ready(() => !petChiefs.body(key).waiting);
    for (const [name, o] of [['parado', { rest: true }], ['passo', { walk: true, tick: 4 }], ['prepara', { atk: 1 }], ['ataca', { atk: 2 }], ['cansado', { atk: 5, rest: true }], ['furioso', { phase: 2 }], ['ferido', { phase: 3, rest: true }], ['fica', { relic: true }]])
      add(`${key} ${name}`, () => boss(124, 100, () => petChiefs.body(key, o), o));
  }
  if (part === 'rainha') for (const [i, key] of PET_QUEEN_FORMS.entries()) {  // a Rainha das Doze com cada cabeça na frente: as três fases (a de trás cansada a partir da 2), o bote e o cansaço
    const next = [1, 2].map(j => PET_QUEEN_FORMS[(i + j) % PET_QUEEN_FORMS.length]);
    for (const [name, o] of [['calma', { phase: 1 }], ['furiosa', { phase: 2 }], ['ferida', { phase: 3 }], ['bote', { phase: 2, atk: 2 }], ['cansada', { phase: 3, atk: 5 }]]) {
      const body = () => petChiefs.queen(key, next.map((k, j) => [k, j < o.phase - 1 ? 1 : 0]), { rest: true, ...o });
      await ready(() => !body().waiting);
      add(`${key} ${name}`, () => boss(188, 124, body, o));
    }
  }
  if (part === 'rainha') add('o ninho', () => { const c = mk(376, 248), x = c.getContext('2d'), cv = petChiefs.nest(); x.scale(2, 2); x.imageSmoothingEnabled = false; petCvDraw(x, cv, (188 - cv.width) / 2, 120 - cv.height); return c; });  // o que fica quando ela volta para o fundo do vale
  if (part === 'baus') { await ready(() => petChiefs.chest('reigosma')); for (const key of Object.keys(PET_PACKS.chefes.baus)) for (const [i, name] of ['fechado', 'abrindo', 'aberto'].entries()) add(`${key} ${name}`, () => petChiefs.chest(key, i, i ? null : 'cera').src); }
  if (part === 'coisas') for (const kind of Object.keys(PET_PROPS)) add(kind, () => {
    const c = mk(64, 64); PET_PROPS[kind](c.getContext('2d'), 32, 60, 0); return c; });
  // os itens pintados: cada desenho no tamanho grande e, embaixo dele no canto, o pequeno (o da cena e dos botões)
  const items = { equipamento: /^(elmo|oculos|lenco|amuleto|luvas|botas)-/, unicos: /^unico-/, reliquias: /^reliquia-/, armas: /^arma-/, comidas: /^comida-/, itens: /^(berrante|trombeta|bau)/, achados: /^(achado|caixote|trouxa|taca|medalha)/, rancho: /^rancho-/ };
  if (items[part]) for (const [i, key] of petItems.keys().filter(k => items[part].test(k)).entries()) {
    const own = part === 'unicos' && uniq.find(u => `unico-${u.key}` === key), how = part === 'equipamento' ? { gem: ['', ...els][i % 7] } : own ? { gem: own.element, unique: true } : {};
    await ready(() => petItems.paint(key, how) && petItems.paint(key, how, true));
    add(key.replace(/^(unico|reliquia|arma|comida|achado|rancho)-/, ''), () => {
      const big = petItems.paint(key, how), small = petItems.paint(key, how, true), c = mk(big.width + small.width + 4, big.height), x = c.getContext('2d');
      x.drawImage(big, 0, 0); x.drawImage(small, big.width + 4, big.height - small.height); return c; });
  }
  if (part === 'itens') for (const kind of Object.keys(PET_ORDER_SHAPE)) for (const gem of ['', els[Object.keys(PET_ORDER_SHAPE).indexOf(kind)]]) {  // e o bilhete da encomenda do ferreiro, sem pedra e com uma
    const at = [`${kind}-${PET_ORDER_SHAPE[kind]}-bronze`, { gem, by: 'note' }];
    await ready(() => petItems.url(...at));
    out.push({ name: `encomenda ${kind} ${gem}`, url: petItems.url(...at) });
  }
  if (part === 'icones') {
    for (const [k, rows] of Object.entries(PET_ICONS)) add(`menu ${k}`, () => glyph(rows));
    for (const [k, rows] of Object.entries(PET_SKILL_ICONS)) add(`sinal ${k}`, () => glyph(rows));
  }
  if (part === 'talentos') {
    const { icones: I, glifos: G, atlas } = PET_PACKS.magias, load = url => new Promise(r => { const im = new Image(); im.onload = () => r(im); im.src = url; }), [im, gl] = await Promise.all([atlas.icones, atlas.glifos].map(load));
    for (const [i, key] of I.chaves.entries()) add(key, () => {  // o ladrilho pintado do talento, da escolha, da habilidade ou do poder, nas três medidas dele
      const c = mk(114, 48), x = c.getContext('2d'), rows = Math.ceil(I.chaves.length / I.colunas); let y = 0, at = 0;
      for (const n of I.lados) { x.drawImage(im, i % I.colunas * n, y + Math.floor(i / I.colunas) * n, n, n, at, 48 - n, n, n); y += n * rows; at += n + 2; }
      return c; });
    for (const [i, key] of G.chaves.entries()) add(`em cima ${key}`, () => { const n = G.lado, c = mk(n, n); c.getContext('2d').drawImage(gl, i % G.colunas * n, Math.floor(i / G.colunas) * n, n, n, 0, 0, n, n); return c; });
  }
  if (part === 'mapas') for (const view of ['vale', 'fronteira']) {
    await ready(() => petMap.sheet(view));
    add(view, () => { const c = mk(324, 288), [x, y, w, h] = PET_PACKS.mapas[view].rects.base; c.getContext('2d').drawImage(petMap.sheet(view).pic, x, y, w, h, 0, 0, w, h); return c; });
  }
  if (part === 'barracas' || part === 'obra') await ready(() => petStalls.ready());
  const stall = (draw) => { const c = mk(136, 130), x = c.getContext('2d'); x.scale(2, 2); draw(x); return c; };  // a banca tem dois pixels da pintura em cada unidade da cena
  if (part === 'barracas') for (const key of ['quitanda', 'boticario', 'ferreiro', 'atelie']) for (let lv = 1; lv <= 10; lv++)
    add(`${key} ${lv}`, () => stall(c => petStalls.draw(c, 34, 58, key, lv, 0)));
  if (part === 'obra') for (const [key, from] of [['quitanda', 7], ['boticario', 2], ['ferreiro', 2], ['atelie', 2]]) for (let k = 0; k < PET_BUILD_LEN; k += 3)
    add(`${key} ${from}>${from + 1} q${k}`, () => stall(c => petStalls.build(c, 34, 58, key, k, { from, to: from + 1, k })));
  if (part === 'golpes') for (const key of Object.keys(petChiefs.bichos)) await ready(() => !petChiefs.body(key).waiting);
  if (part === 'golpes') {  // o golpe de cada chefão (`PET_BOSS_MOVES`), o mesmo desenho no tamanho do covil (o chefão de evento, grande, e os três postos) e no da Reunião (o campo solto, o irmão em z 1,1 × 1,3): da carga ao que fica, a 24 quadros por segundo
    const EL = { dragao: 'brasa', kraken: 'mare', ent: 'folha', avetrovao: 'raio', sombra: 'sombra', saporei: 'folha', mamute: 'mare', escorpiao: 'brasa', grifo: 'raio', devoradorrei: 'sombra', golem: 'rocha', reigosma: null };
    const night = fundo === 'escuro';
    const setup = (key, where) => {  // quem solta, os alvos, a onda e quando começa (a carga)
      const mv = PET_BOSS_MOVES[key], covil = where === 'covil', z = covil ? 1.7 : 1.1 * PET_BOSS_GROW, bx = 50, by = covil ? 94 : 90;
      const o = petBossO(key, bx, by, z, 1, 1, EL[key], covil ? PET_WAVE_SY : .72, 0);
      const T = (covil ? [[120, 134], [156, 118], [88, 150]] : [[116, 128], [150, 114], [84, 146]]).map(([px, py], i) => ({ x: px, y: py, top: py - 18, m: [px, py - (covil ? 12 : 9)], main: i === 0 }));
      const TT = !covil && (mv.kind === 'sopro' || mv.kind === 'arrancada') ? [T[0]] : T;  // na Reunião, o sopro e a arrancada vão num só
      if ((covil ? mv.area : mv.area || key === 'mamute') && !(!covil && mv.kind === 'arrancada')) {
        const dist = t => Math.hypot(t.x - bx, (t.y - by) / o.sy), R = Math.max(...TT.map(dist)) + (covil ? 18 : 6);
        petBossAim(o, TT, R, bx, by, covil ? Math.min(...TT.map(t => petWaveAt(R, dist(t)))) : .25);
      }
      if (covil && !mv.area) o.one = true;
      if (!covil) Object.assign(o, { both: true, th: 9, dash: mv.kind === 'arrancada' });
      return { mv, covil, z, bx, by, o, T, TT, from: -((o.R ? o.lead : 0) + mv.early) - .05 };
    };
    for (const key of Object.keys(PET_BOSS_MOVES)) for (const where of ['covil', 'reuniao']) for (let f = 0; f < 44; f++) add(`${key} ${where} ${f} ${(setup(key, where).from + f / 24).toFixed(2)}`, () => {
      const W0 = 180, H0 = 160, cv = mk(W0 * 2, H0 * 2), x = cv.getContext('2d'), { mv, z, bx, by, o, T, TT, from } = setup(key, where), q = from + f / 24, tk = Math.floor((q + 3) * 8);
      x.scale(2, 2); x.imageSmoothingEnabled = false;  // dois pixels da pintura por unidade, como na cena
      x.fillStyle = night ? '#141626' : '#5d7a8c'; x.fillRect(0, 0, W0, 56); x.fillStyle = night ? '#2a3a2a' : '#6f9c48'; x.fillRect(0, 56, W0, H0 - 56);
      const lead = o.R ? o.lead : mv.lead, atk = q < -lead - .4 ? 0 : q < -lead ? 1 : q < -lead + .45 ? 2 : 0;
      petBossMoveDraw(x, o, TT, q, tk, 'far'); petBossMoveDraw(x, o, TT, q, tk, 'floor');
      let ox = bx, oy = by;
      if (o.dash) {  // a arrancada da Reunião: ele salta até o alvo, com o rastro de cada um
        const u = q < -.2 ? 0 : q < 0 ? petOut((q + .2) / .2) : 1, ex = T[0].x - 16, ey = T[0].y - 6;
        if (q >= -.2 && q < .15) (key === 'grifo' ? petGrifoDash : petAveDash)(x, petCvTint(petChiefs.body(key, { atk: 2, tick: tk, el: EL[key] }), '#ffffff'), bx, by, ex, ey, Math.min(1, (q + .2) / .2), tk);
        ox = bx + (ex - bx) * u; oy = by + (ey - by) * u;
      }
      const body = petChiefs.body(key, { atk, tick: tk, el: EL[key] });
      petCvDraw(x, body, Math.round(ox - body.width / 2), Math.round(oy) - body.height + 2);
      for (const t of T) {  // o bichinho, só o volume (a escala)
        x.globalAlpha = .3; petDisc(x, '#000', t.x, t.y, 7, 2); x.globalAlpha = 1;
        petPx(x, '#2a2430', t.x - 6, t.y - 16, 12, 16); petPx(x, '#5a5068', t.x - 5, t.y - 15, 10, 14); petPx(x, '#ffffff', t.x - 3, t.y - 12, 2, 2); petPx(x, '#ffffff', t.x + 1, t.y - 12, 2, 2);
      }
      petBossMoveDraw(x, o, TT, q, tk, 'ground'); petBossMoveDraw(x, o, TT, q, tk, 'air');
      return cv;
    });
  }
  if (part in ANIM_JS) {  // cada quadro do efeito, a 8 por segundo, num chão de grama com dois monstrinhos de escala
    const F = ANIM_JS[part], rows = part === 'combos' ? pairs.map(p => [p.join('+'), ...p]) : [['neutro', 'neutro', null], ...els.flatMap(a => [[a, a, null], ...els.filter(b => b !== a).map(b => [`${a} com ${b}`, a, b])])];  // o poder de cada um e com cada segundo elemento
    for (const [name, e1, e2] of rows) for (let k = 0; k < F; k++) add(`${name} ${k}`, () => {
      const c = mk(120, 100), x = c.getContext('2d');
      const night = fundo === 'escuro';  // de noite: o céu e o chão escuros, onde a luz do efeito aparece
      if (night) { x.fillStyle = '#141626'; x.fillRect(0, 0, 120, 62); }
      x.fillStyle = night ? '#2a3a2a' : '#5f8a3e'; x.fillRect(0, 62, 120, 38); x.fillStyle = night ? '#34463a' : '#6f9c48'; x.fillRect(0, 62, 120, 2);
      x.imageSmoothingEnabled = false; petMobs.draw(x, 'gosma', 'rocha', 30, 84); petMobs.draw(x, 'gosma', 'rocha', 88, 80, { dir: -1 });
      if (part === 'poderes') petPowerFx(e1, null, 0, e2)(x, 60, 84, k / (F - 1), k / 3 | 0, 1, null, e1 === 'raio' ? [[88, 80]] : []);
      else petComboFx(x, 60, 84, k / (F - 1), k / 3 | 0, e1, e2, 1.3);
      return c;
    });
  }
  return out;
}
"""
BIG = {"cenas", "mapas", "salas"}  # as partes de desenho largo: poucas por linha
PAINTED = {"talentos", "rancho", "comidas", "equipamento", "unicos", "reliquias", "armas", "itens", "achados", "cenas", "mapas", "barracas", "obra", "monstros", "especies", "jeitos", "pecas", "chefoes", "rainha", "baus"}  # o que vem pintado, no tamanho da pintura (dois pixels em cada unidade da cena)
GROUNDS = {"neutro": (32, 36, 44), "claro": (244, 244, 244), "grama": (124, 179, 66), "escuro": (12, 14, 20), "feira": (205, 182, 138)}
STALLS = {"barracas", "obra"}  # as barracas da feira: dez colunas (um nível ou um quadro da obra em cada), no chão da feira


def compose(items: list[tuple[str, Image.Image]], scale: int, cols: int, ground: tuple[int, int, int]) -> Image.Image:
    cw = max(im.width for _, im in items) * scale
    ch = max(im.height for _, im in items) * scale
    label, gap = 14, 4
    rows = (len(items) + cols - 1) // cols
    out = Image.new("RGB", (cols * (cw + gap) + gap, rows * (ch + label + gap) + gap), (12, 14, 20))
    draw = ImageDraw.Draw(out)
    for i, (name, im) in enumerate(items):
        x, y = gap + (i % cols) * (cw + gap), gap + (i // cols) * (ch + label + gap)
        cell = Image.new("RGBA", (cw, ch), ground + (255,))
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        cell.alpha_composite(big, ((cw - big.width) // 2, ch - big.height))  # o pé embaixo, no meio
        out.paste(cell.convert("RGB"), (x, y))
        draw.text((x + 2, y + ch + 1), name[: max(6, cw // 6)], fill=(240, 240, 240))
    return out


def save_anim(items: list[tuple[str, Image.Image]], frames: int, base: Path, scale: int) -> None:
    """O efeito que anda: a folha (uma linha por efeito, um quadro em cada três) e o GIF a 24 quadros por segundo."""
    ground = GROUNDS["escuro"]
    compose([it for i, it in enumerate(items) if i % frames % 3 == 0], scale, (frames + 2) // 3, ground).save(f"{base}.png")
    rows = [items[i : i + frames] for i in range(0, len(items), frames)]
    cols = 4 if len(rows) <= 8 else 7
    shots = [compose([(r[k][0].rsplit(" ", 1)[0], r[k][1]) for r in rows], 2, cols, ground) for k in range(frames)]
    shots[0].save(f"{base}.gif", save_all=True, append_images=shots[1:], duration=42, loop=0)
    print(f"{base}.png", f"{base}.gif", f"({len(rows)} efeitos, {frames} quadros)")


def save_golpes(items: list[tuple[str, Image.Image]], out: Path) -> None:
    """O golpe de cada chefão: a folha (a linha do covil e a da Reunião, com os quadros de `GOLPE_KEYS` e o segundo em
    relação ao acerto) e o GIF a 24 quadros por segundo, os dois lugares lado a lado."""
    by: dict[str, dict[str, list[tuple[str, Image.Image]]]] = {}
    for name, im in items:
        key, where, _, q = name.split(" ")
        by.setdefault(key, {}).setdefault(where, []).append((f"{where} {float(q):+.2f} s".replace(".", ","), im))
    ground = GROUNDS["escuro"]
    for key, rows in by.items():
        base = out / f"golpe-{key}"
        compose([rows[where][k] for where in ("covil", "reuniao") for k in GOLPE_KEYS], 1, len(GOLPE_KEYS), ground).save(f"{base}.png")
        shots = [compose([rows["covil"][k], rows["reuniao"][k]], 1, 2, ground) for k in range(GOLPE_F)]
        shots[0].save(f"{base}.gif", save_all=True, append_images=shots[1:], duration=42, loop=0)
        print(f"{base}.png", f"{base}.gif")


# os únicos do petunique, para a parte "unicos": a aura e a marca saem do elemento de cada um
UNIQ = [{"key": key, "element": u["element"]} for key, u in petunique.UNIQUES.items()]


async def no_snow(route) -> None:  # a folha é do desenho de sempre: sem o Natal, os lugares e as bancas saem sem a neve
    got = await (await route.fetch()).json()
    await route.fulfill(json={**got, "natal": None})


async def run(a) -> None:
    token, url = session(a.root, a.conta)
    out = a.saida or a.root / "vitrine"
    out.mkdir(parents=True, exist_ok=True)
    parts = PARTS if a.parte == "todas" else (a.parte,)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context()
        await ctx.add_cookies([{"name": COOKIE, "value": token, "url": url}])
        page = await ctx.new_page()
        page.on("pageerror", lambda e: print("erro de JavaScript:", e))
        await page.route("**/api/pet", no_snow)
        await page.goto(url + "/")
        await page.wait_for_function("typeof PET_SCENES !== 'undefined'")
        for part in parts:
            got = await page.evaluate(PAINT, [part, a.largura, a.fundo, UNIQ])
            items = []
            for it in got:
                if "error" in it:
                    print(f"{part} / {it['name']}: {it['error']}")
                    continue
                items.append((it["name"], Image.open(io.BytesIO(base64.b64decode(it["url"].split(",", 1)[1]))).convert("RGBA")))
            if not items:
                print(f"{part}: nada para mostrar")
                continue
            if part in ("rastros", "emvolta"):  # a folha (um quadro em cada dois) e o GIF a 8 quadros por segundo, o ritmo da cena
                base = out / f"vitrine-{part}"
                compose([it for i, it in enumerate(items) if i % 24 % 3 == 0], 1, 8, GROUNDS["escuro"]).save(f"{base}.png")
                rows = [items[i : i + 24] for i in range(0, len(items), 24)]
                shots = [compose([(r[k][0].rsplit(" ", 1)[0], r[k][1]) for r in rows], 1, 4, GROUNDS["escuro"]) for k in range(24)]
                shots[0].save(f"{base}.gif", save_all=True, append_images=shots[1:], duration=125, loop=0)
                print(f"{base}.png", f"{base}.gif")
                continue
            if part == "golpes":  # uma folha e um GIF por chefão: a linha do covil e a da Reunião
                save_golpes(items, out)
                continue
            if part in ANIM:  # a folha com cada quadro na linha, e o GIF com todos andando juntos
                save_anim(items, ANIM[part], out / f"vitrine-{part}{'-noite' if a.fundo == 'escuro' else ''}", a.escala or 3)
                continue
            scale = a.escala or (1 if part in PAINTED else 2 if part in BIG else 4 if part == "coisas" else 6 if part == "icones" else 4)
            cols = 4 if part == "cenas" else 10 if part in ("equipamento", "unicos", "reliquias", "armas", "itens", "achados", "comidas", "rancho") else 3 if part == "salas" else 5 if part == "rainha" else 8 if part == "chefoes" else 1 if part in BIG else 10 if part in STALLS or part == "monstros" else 12 if part in ("especies", "jeitos", "pecas") else 6
            ground = GROUNDS["feira" if part in STALLS and a.fundo == "neutro" else a.fundo]
            path = out / f"vitrine-{part}.png"
            compose(items, scale, cols, ground).save(path)
            print(path, f"({len(items)} desenhos)")
        await page.unroute_all(behavior="ignoreErrors")  # a página pede o bichinho de tempo em tempo: o último pedido não atrapalha o fim
        await browser.close()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="pasta do servidor de teste ou da cópia")
    p.add_argument("--parte", default="monstros", choices=PARTS + ("todas",))
    p.add_argument("--largura", type=int, default=195, help="a largura da cena e do mapa, em pixels do desenho (390 px de tela ÷ 2)")
    p.add_argument("--escala", type=int, help="quantas vezes ampliar (o padrão depende da parte)")
    p.add_argument("--fundo", default="neutro", choices=tuple(GROUNDS))
    p.add_argument("--conta", default="boss")
    p.add_argument("--saida", type=Path, help="pasta das folhas (padrão: <pasta>/vitrine)")
    asyncio.run(run(p.parse_args()))


if __name__ == "__main__":
    main()
