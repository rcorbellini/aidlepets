// A página de entrada: os primeiros do servidor (GET /api/pet/vitrine, aberto) no palco e na lista, a semana e o recado
// para o agente. O palco é o do jogo: os mesmos desenhos (petPortraitHtml, petImg, do app.js), com a pintura inteira de cada um.
const landing = (() => {
  const UNITS = { arena: 'landing.arena', defesa: 'landing.defense' };
  const TURN = 9000;  // de quanto em quanto tempo o palco troca sozinho, até a pessoa escolher alguém
  let data = null, by = 'nivel', on = null, timer = null, started = false;

  // Só a arte local entra no SVG. O nome traduzido também fica disponível para o leitor de tela.
  const AGENT_ART = {
    muse: '<rect width="24" height="24" rx="6" fill="white"/><path d="M3.4 14.6C5 11 7.6 5.1 9.4 5.7S7.5 17.2 9 17.6 14.6 5.2 16.7 6 14.3 18.2 17 18.2Q18.5 18.2 21 13" fill="none" stroke="#0866ff" stroke-width="2.6" stroke-linecap="round"/>',
    dot: '<path fill="#78c6ff" d="M1 15C1 9 5.5 5 12 5s11 4 11 10c0 5-4 7-11 7S1 20 1 15Z"/><path fill="#2555be" d="M2 8Q0 4 8 2l.5-1.5 2 .3L11 2q6 0 7 3L5 9Z"/><path stroke="#101b33" stroke-width="2.5" stroke-linecap="round" d="M10 12v2m6-2v2"/>',
    duet: '<path fill="#f58e69" d="m11 1 2 .2-.1 7.2 4-6 1.7 1.2-3.8 6.1L22 7l.7 2.2-7.1 2.4 7.4 1.6-.6 2.3-7.3-1.9 5 5.6-1.8 1.5-4.7-5.9.9 8-2.5.2-.5-7.9-3.3 7.1-2.2-1 3.7-7L2.8 18l-1.1-2.2L9 12.6l-8-.8.3-2.4 7.9 1.3-6-5.1 1.6-1.8 5.6 5.6Z"/>',
    outro: '<g fill="currentColor"><path d="M11 2h2v5h-2zM1 11h22v5H1z"/><rect x="3" y="6" width="18" height="15" rx="4"/><circle cx="12" cy="3" r="2"/></g><path stroke="#14272c" stroke-width="2.5" stroke-linecap="round" d="M9 12v3m6-3v3"/>',
    script: '<rect x="1" y="3" width="22" height="18" rx="4" fill="currentColor"/><path d="m6 8 4 4-4 4m7 0h5" fill="none" stroke="#14272c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
  };
  function agentIcon(key, label) {
    if (!Object.hasOwn(AGENT_ART, key)) return '';
    const title = esc(ui('landing.plays', { agent: label }));
    return `<svg class="agentico" viewBox="0 0 24 24" role="img" aria-label="${title}"><title>${title}</title>${AGENT_ART[key]}</svg>`;
  }

  const place = p => p.asleep ? ui('landing.asleep', { place: gameText(p.place_label) }) : gameText(p.place_label);
  function stage() {
    const p = data.pets[on], box = $('#ld-stage');
    if (!p) return;
    const others = data.tops[by].filter(r => r.id !== on).slice(0, 4);
    box.innerHTML = `${others.map((r, i) => `<span class="ld-other o${i}" aria-hidden="true">${petImg(data.pets[r.id].sprite, 'ld-mini', true, true)}</span>`).join('')}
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
      return `<li><button type="button" data-pet="${r.id}" aria-pressed="${r.id === on}"><span class="ld-n">${i + 1}</span>${petImg(p.sprite, 'ld-mini', true, true)}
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
  let invite = null;  // o link de indicação (30/12/2026, o dono): quem indicou e o código, que o servidor já guardou num cookie
  async function invited() {
    const code = (new URLSearchParams(location.search).get('indicacao') || '').trim().toLowerCase();
    if (!/^[a-z2-9]{8}$/.test(code)) return;
    try { invite = await api(`/api/auth/indicacao/${code}`); } catch { return; }  // o link que não existe: a entrada de sempre
    const name = invite.name && invite.name !== 'Visitante' ? invite.name : `@${invite.handle}`;
    $('#ld-invite')?.remove();
    $('.ld-say .ld-agent-entry').insertAdjacentHTML('beforebegin', `<p class="ld-invite" id="ld-invite" role="status">${esc(ui('landing.referred', { name }))}</p>`);
    const guide = $('.ld-agent-entry a[href^="/agente.md"]');
    if (guide) guide.href = `/agente.md?indicacao=${invite.code}`;
  }
  async function start() {
    if (started) return;
    started = true;
    document.querySelectorAll('[data-origin]').forEach(el => { el.textContent = location.origin; });
    invited();
    $('#ld-start').onclick = async ev => {
      const button = ev.currentTarget;
      const command = invite ? ui('landing.inviteRef', { origin: location.origin, code: invite.code }) : ui('landing.invite', { origin: location.origin });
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
    if (invite) { invite = { ...invite }; invited(); }  // o idioma trocou: a faixa no idioma novo
    if (!data) return;
    week();
    if (on != null) { totals(); rows(); stage(); }
  }
  return { start, redraw };
})();
