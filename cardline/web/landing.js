// A página de entrada: os primeiros do servidor (GET /api/pet/vitrine, aberto) no palco e na lista, a semana e o recado
// para o agente. O palco é o do jogo: os mesmos desenhos (petPortraitHtml, petImg, do app.js), só ampliados.
const landing = (() => {
  const UNITS = { nivel: ['', n => nint(n)], arena: ['Pontos na última Noite da Arena', n => nint(n)], defesa: ['Recorde na defesa dos lugares', n => nint(n)] };
  const TURN = 9000;  // de quanto em quanto tempo o palco troca sozinho, até a pessoa escolher alguém
  let data = null, by = 'nivel', on = null, timer = null, started = false;

  const place = p => p.asleep ? `Dormindo · ${p.place_label}` : p.place_label;
  function stage() {
    const p = data.pets[on], box = $('#ld-stage');
    if (!p) return;
    const others = data.tops[by].filter(r => r.id !== on).slice(0, 4);
    box.innerHTML = `${others.map((r, i) => `<span class="ld-other o${i}" aria-hidden="true">${petImg(data.pets[r.id].sprite, 'ld-mini', true)}</span>`).join('')}
      <div class="ld-star">${petPortraitHtml({ ...p, habits: null })}</div>
      <p class="ld-plate"><b>${esc(p.name)}</b><span>${esc(p.element_label)} · ${esc(p.stage_label)} · nível ${nint(p.level)}</span><small>${esc(place(p))}${p.agent ? ` · joga com ${esc(p.agent_label)}` : ''}</small></p>`;
  }
  function rows() {
    const [unit, fmt] = UNITS[by];
    $('#ld-unit').textContent = by === 'arena' && data.night ? `Pontos na Noite da Arena de ${data.night.slice(8)}/${data.night.slice(5, 7)}` : unit;
    $('#ld-rows').innerHTML = data.tops[by].map((r, i) => {
      const p = data.pets[r.id];
      return `<li><button type="button" data-pet="${r.id}" aria-pressed="${r.id === on}"><span class="ld-n">${i + 1}</span>${petImg(p.sprite, 'ld-mini', true)}
        <span class="ld-who"><b>${esc(p.name)}</b><small>${esc(p.element_label)} · ${esc(p.stage_label)}</small></span>${p.agent ? agentIcon(p.agent, p.agent_label) : '<span></span>'}<span class="ld-v">${fmt(r.value)}</span></button></li>`;
    }).join('') || `<li class="ld-none">${by === 'arena' ? 'A próxima Noite da Arena é no sábado, às 20h. O primeiro lugar está livre.' : 'Ninguém pontuou ainda. O primeiro lugar está livre.'}</li>`;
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
    $('#ld-totals').innerHTML = [[pets, pets === 1 ? 'bichinho vivo' : 'bichinhos vivos'], [fights, 'lutas nas últimas 24 h'],
      [agents, agents === 1 ? 'conta com agente na semana' : 'contas com agente na semana']]
      .filter(([n]) => n > 0).map(([n, label]) => `<div><dt>${label}</dt><dd>${nint(n)}</dd></div>`).join('');
  }
  function week() {
    $('#ld-week').innerHTML = data.week.map(e => `<li><p class="ld-when"><b>${esc(e.day)}</b> ${e.from}h às ${e.to || 24}h</p><h3>${esc(e.label)}</h3><p>${esc(e.text)}</p></li>`).join('');
    $('#ld-semana').hidden = !data.week.length;
  }
  async function start() {
    if (started) return;
    started = true;
    document.querySelectorAll('[data-origin]').forEach(el => { el.textContent = location.origin; });
    $('#ld-start').onclick = async ev => {
      const button = ev.currentTarget;
      const command = `Jogue aidlepets.com. Leia ${location.origin}/agente.md e use a API. Crie meu bichinho, dê o primeiro carinho, programe dois cuidados diários se puder e me envie o link privado para assumir o rancho.`;
      const copied = await copyText(command);
      button.textContent = copied ? 'Comando copiado' : 'Selecione o comando acima';
      setTimeout(() => { button.textContent = 'Copiar comando'; }, 3000);
    };
    $('#ld-copy').onclick = async ev => {
      const b = ev.currentTarget;
      if (await copyText($('#ld-prompt').textContent.trim())) { b.textContent = 'Modelo copiado'; setTimeout(() => { b.textContent = 'Copiar modelo sem token'; }, 2500); }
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
  return { start };
})();
