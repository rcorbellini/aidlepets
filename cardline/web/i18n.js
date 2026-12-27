'use strict';
// Só a interface tem idioma. O endereço, as ações, as chaves e os textos de jogadores continuam intactos.
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem('cardline:' + k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem('cardline:' + k, JSON.stringify(v)); } catch {} },
};
let uiLocale = store.get('language') === 'pt-BR' ? 'pt-BR' : 'en';
document.documentElement.lang = uiLocale;

// Texto puro. Em HTML, escape os valores dinâmicos com esc(), como no resto da página.
function ui(key, values = {}) {
  const pair = UI_MESSAGES[key];
  if (!Array.isArray(pair)) return key;
  const text = pair[uiLocale === 'en' ? 0 : 1] ?? pair[0];
  return text.replace(/\{(\w+)\}/g, (token, name) => Object.hasOwn(values, name) ? values[name] : token);
}
// Apenas rótulos do catálogo do jogo. Nunca passe nomes, conversas ou texto livre por aqui.
function gameText(label) {
  return uiLocale === 'en' && Object.hasOwn(GAME_LABELS, label) ? GAME_LABELS[label] : label;
}
const dt = s => s ? new Date(s).toLocaleString(uiLocale, { dateStyle: 'short', timeStyle: 'short' }) : '—';
function localizedText(el, key, values = {}) {
  el.dataset.i18n = key;
  el._uiValues = values;
  el.textContent = ui(key, values);
}
function localizePage(root = document) {
  root.querySelectorAll('time[data-local]').forEach(el => { el.textContent = dt(el.dateTime); });
  root.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = ui(el.dataset.i18n, el._uiValues); });
  for (const attr of ['aria-label', 'title', 'content', 'placeholder', 'data-info']) {
    const key = 'data-i18n-' + attr;
    root.querySelectorAll('[' + key + ']').forEach(el => el.setAttribute(attr, ui(el.getAttribute(key))));
  }
  root.querySelectorAll('[data-language-page]').forEach(el => { el.hidden = el.lang !== uiLocale; });
  root.querySelectorAll('.language').forEach(el => {
    el.lang = el.dataset.language = uiLocale === 'en' ? 'pt-BR' : 'en';
    el.textContent = el.lang === 'en' ? 'English' : 'Português';
  });
}
document.addEventListener('click', ev => {
  const next = ev.target.closest('[data-language]')?.dataset.language;
  if (!['en', 'pt-BR'].includes(next) || next === uiLocale) return;
  document.documentElement.lang = uiLocale = next;
  store.set('language', next);
  localizePage();
  document.dispatchEvent(new Event('languagechange'));
});
localizePage();
// Os links de exclusão já divulgados continuam chegando à seção certa nos dois idiomas.
if (location.hash === '#excluir' || location.hash === '#delete') {
  document.querySelector('[data-language-page]:not([hidden]) h2[id]')?.scrollIntoView();
}
