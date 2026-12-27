// A página de entrada: os primeiros do servidor (GET /api/pet/vitrine, aberto) no palco e na lista, a semana e o recado
// para o agente. O palco é o do jogo: os mesmos desenhos (petPortraitHtml, petImg, do app.js), só ampliados.
const landing = (() => {
  const UNITS = { arena: 'landing.arena', defesa: 'landing.defense' };
  const TURN = 9000;  // de quanto em quanto tempo o palco troca sozinho, até a pessoa escolher alguém
  let data = null, by = 'nivel', on = null, timer = null, started = false;

  const place = p => p.asleep ? ui('landing.asleep', { place: gameText(p.place_label) }) : gameText(p.place_label);
  function stage() {
    const p = data.pets[on], box = $('#ld-stage');
    if (!p) return;
    const others = data.tops[by].filter(r => r.id !== on).slice(0, 4);
    box.innerHTML = `${others.map((r, i) => `<span class="ld-other o${i}" aria-hidden="true">${petImg(data.pets[r.id].sprite, 'ld-mini', true)}</span>`).join('')}
      <div class="ld-star">${petPortraitHtml({ ...p, habits: null })}</div>
      <p class="ld-plate"><b>${esc(p.name)}</b><span>${esc(gameText(p.element_label))} · ${esc(gameText(p.stage_label))} · ${ui('landing.level', { level: nint(p.level) })}</span><small>${esc(place(p))}${p.agent ? ` · ${esc(ui('landing.plays', { agent: gameText(p.agent_label) }))}` : ''}</small></p>`;
  }
  function rows() {
    // A data da Arena é a do servidor. Ler como UTC evita que ela caia na véspera.
    $('#ld-unit').textContent = by === 'arena' && data.night
      ? ui('landing.arenaDate', { date: new Date(data.night).toLocaleDateString(uiLocale, { day: '2-digit', month: '2-digit', timeZone: 'UTC' }) })
      : UNITS[by] ? ui(UNITS[by]) : '';
    $('#ld-rows').innerHTML = data.tops[by].map((r, i) => {
      const p = data.pets[r.id];
      return `<li><button type="button" data-pet="${r.id}" aria-pressed="${r.id === on}"><span class="ld-n">${i + 1}</span>${petImg(p.sprite, 'ld-mini', true)}
        <span class="ld-who"><b>${esc(p.name)}</b><small>${esc(gameText(p.element_label))} · ${esc(gameText(p.stage_label))}</small></span>${p.agent ? agentIcon(p.agent, gameText(p.agent_label)) : '<span></span>'}<span class="ld-v">${nint(r.value)}</span></button></li>`;
    }).join('') || `<li class="ld-none">${ui(by === 'arena' ? 'landing.emptyArena' : 'landing.empty')}</li>`;
    document.querySelectorAll('#ld-top5 [data-top]').forEach(b => b.setAttribute('aria-pressed', b.dataset.top === by));
  }
  function mark() { document.querySelectorAll('#ld-rows [data-pet]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.pet === on)); }
  function show(id, chosen = false) {
    on = id;
    stage(); mark();
    if (chosen) { clearInterval(timer); timer = null; }
  }
  function turn() {
    if (document.hidden || $('#login').hidden) return;
    const list = data.tops[by];
    if (list.length > 1) show(list[(list.findIndex(r => r.id === on) + 1) % list.length].id);
  }
  function totals() {
    const { pets, fights, agents } = data.totals;
    $('#ld-totals').innerHTML = [[pets, 'pet'], [fights, 'fight'], [agents, 'account']]
      .filter(([n]) => n > 0).map(([n, label]) => `<div><dt>${ui('landing.' + label + (n === 1 ? '' : 's'))}</dt><dd>${nint(n)}</dd></div>`).join('');
  }
  function week() {
    const hour = n => new Date(Date.UTC(2000, 0, 1, n)).toLocaleTimeString('en', { hour: 'numeric', timeZone: 'UTC' });
    $('#ld-week').innerHTML = data.week.map(e => {
      const hours = uiLocale === 'en' ? `${hour(e.from)} – ${hour(e.to)}` : `${e.from}h às ${e.to || 24}h`;
      const text = uiLocale === 'en' && UI_MESSAGES['week.' + e.key] ? ui('week.' + e.key) : e.text;
      return `<li><p class="ld-when"><b>${esc(gameText(e.day))}</b> ${hours}</p><h3>${esc(gameText(e.label))}</h3><p>${esc(text)}</p></li>`;
    }).join('');
    $('#ld-semana').hidden = !data.week.length;
  }
  async function start() {
    if (started) return;
    started = true;
    document.querySelectorAll('[data-origin]').forEach(el => { el.textContent = location.origin; });
    $('#ld-start').onclick = async ev => {
      const button = ev.currentTarget;
      const command = ui('landing.invite', { origin: location.origin });
      const copied = await copyText(command);
      button.textContent = ui(copied ? 'landing.copied' : 'landing.select');
      setTimeout(() => { button.textContent = ui('landing.copy'); }, 3000);
    };
    $('#ld-copy').onclick = async ev => {
      const b = ev.currentTarget;
      if (await copyText($('#ld-prompt').textContent.trim())) { b.textContent = ui('landing.exampleCopied'); setTimeout(() => { b.textContent = ui('landing.copyExample'); }, 2500); }
    };
    try { data = await api('/api/pet/vitrine'); } catch { return; }  // sem a vitrine, a entrada continua inteira, com o símbolo no palco
    week();
    if (!data.tops.nivel.length) return;
    $('#ld-top5').hidden = false;
    totals();
    on = data.tops.nivel[0].id;
    rows(); stage();
    $('#ld-top5').addEventListener('click', ev => {
      const tab = ev.target.closest('[data-top]'), row = ev.target.closest('[data-pet]');
      if (tab) { by = tab.dataset.top; on = data.tops[by][0]?.id ?? on; rows(); stage(); }
      if (row) show(+row.dataset.pet, true);
    });
    if (!calmMotion()) timer = setInterval(turn, TURN);
  }
  function redraw() {
    if (!data) return;
    week();
    if (on != null) { totals(); rows(); stage(); }
  }
  return { start, redraw };
})();
