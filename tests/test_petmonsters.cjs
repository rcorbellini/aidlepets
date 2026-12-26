// O monstrinho que morde sai do caminho, chega no alvo no segundo do dano e volta. O caminho aqui é uma linha reta.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const { readFileSync } = require('node:fs');
const read = name => readFileSync(`${process.argv[2]}/${name}`, 'utf8');

let calm = false;
const mobs = vm.runInNewContext(`${read('petpacks.js')}\n${read('petmonsters.js')}\npetMobs;`, {
  PET_BOSS_ART: {}, calmMotion: () => calm,
  petTrack: (m, t) => Math.max(0, Math.min(1, t / m.end)) * 100,
  petAlong: (road, u) => [20 + u * 1.4, 60, 1],
  petDefAims: rp => ({ tracks: new Map(rp.tracks.map(m => [m.id, m])) }),
  petDefActor: (D, slot) => D.pets[slot],
  petDefFootAt: (D, road, W, slot) => D.pets[slot],
});
const { READY, STRIKE } = mobs, BITE = 10, W = 188, PET = [94, 150], ROAD = { lanes: [{}], center: [94, 142] };
const walker = (id, key, rest) => ({ id, kind: key.split('.').at(-1), species: key, element: null, mod: null, lane: 0, keys: [[0, 0]], end: 40, ...rest });
const fight = (tracks, bites, core) => ({ pets: [PET], data: { replay: { tracks, bites, ...core } } });
const at = (D, m, time) => mobs.act(D, ROAD, W, m, time, 0);

for (const [key, beast] of Object.entries(mobs.bichos)) {
  const m = walker(1, key), D = fight([m], [[BITE, 1, 0, 3]]), far = a => Math.abs(a.x - PET[0]) - mobs.size(key)[0] / 2;
  const before = at(D, m, BITE - 3), aim = at(D, m, BITE - .3), hit = at(D, m, BITE), after = at(D, m, BITE + 3);
  assert.equal(before.y, 60, `${key}: antes da mordida ele está no caminho`);
  assert.equal(aim.pose, beast.golpe === 'rola' ? STRIKE : READY, `${key}: o preparo avisa`);  // quem rola já recua enrolado
  assert.equal(hit.pose, STRIKE, `${key}: no segundo do dano ele está batendo`);
  assert.equal(hit.dir, Math.sign(PET[0] - hit.x) || hit.dir, `${key}: vira para quem apanha`);
  assert.ok(Math.abs(hit.y - PET[1]) <= 12, `${key}: bate na altura do alvo`);
  if (beast.tiro) assert.ok(far(hit) > 15, `${key}: quem cospe fica longe`);
  else { assert.ok(far(hit) < 10, `${key}: encosta no alvo`); assert.ok(far(aim) > far(hit) + 8, `${key}: vem de trás`); }
  assert.equal(after.y, 60, `${key}: volta para o caminho`);
}
{  // cada atacante tem o lugar dele em volta do alvo
  const pack = Array.from({ length: 6 }, (_, i) => walker(i + 1, 'besouro')), D = fight(pack, pack.map(m => [BITE, m.id, 0, 1]));
  const spots = pack.map(m => at(D, m, BITE - .55)).map(a => `${Math.round(a.x)}:${Math.round(a.y)}`);
  assert.equal(new Set(spots).size, pack.length, 'dois no mesmo lugar');
}
{  // no Forte, quem apanha é o cristal
  const m = walker(1, 'tatu'), hit = at(fight([m], [], { core_log: [[BITE, 1, 2]] }), m, BITE);
  assert.equal(hit.pose, STRIKE); assert.ok(Math.abs(hit.x - ROAD.center[0]) < 30);
}
{  // a Múmia cai em dois novelos de faixa, e o Cogumelo em dois cogumelinhos
  const kids = [walker(1, 'mumia', { end: 5 }), walker(2, 'cogumelinho', { keys: [[5, 40]] }), walker(3, 'cogumelinho', { keys: [[9, 40]] })], D = fight(kids, []);
  assert.equal(at(D, kids[1], 6).key, 'mumiazinha'); assert.equal(at(D, kids[2], 10).key, 'cogumelinho');
}
{  // com "reduzir movimento" ninguém salta: só a pose conta quem bateu
  calm = true;
  const m = walker(1, 'morcego'), D = fight([m], [[BITE, 1, 0, 3]]), aim = at(D, m, BITE - .3), hit = at(D, m, BITE);
  assert.equal(hit.pose, STRIKE); assert.equal(hit.x, aim.x); assert.equal(hit.up, aim.up);
}
