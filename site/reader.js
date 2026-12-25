const html = document.documentElement;
const toggle = document.querySelector('#theme-toggle');
const langs = ['en', 'zh'];
const langKey = 'beating-neural-nets-lang';
let current = '';

function theme() {
  const dark = html.dataset.theme === 'dark';
  toggle.textContent = current === 'zh' ? (dark ? '浅色' : '深色') : (dark ? 'Light' : 'Dark');
  toggle.setAttribute('aria-pressed', String(dark));
}
toggle.addEventListener('click', () => {
  html.dataset.theme = html.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('learning_beyond_gradient_theme_v1', html.dataset.theme); } catch {}
  theme();
});

function display(lang) {
  if (current && current !== lang) {
    const tables = key => document.querySelectorAll('#article-' + key + ' details');
    const previous = tables(current);
    tables(lang).forEach((table, i) => { table.open = !!previous[i]?.open; });
  }
  current = lang;
  html.lang = lang === 'zh' ? 'zh-CN' : 'en';
  langs.forEach(key => {
    document.getElementById('article-' + key).hidden = lang !== key;
    const button = document.getElementById('lang-' + key);
    button.classList.toggle('active', lang === key);
    button.setAttribute('aria-pressed', String(lang === key));
  });
  try { localStorage.setItem(langKey, current); } catch {}
  theme();
}

function followHash() {
  const hash = location.hash.slice(1);
  let lang = hash.split('-')[0];
  if (!langs.includes(lang)) {
    try { lang = localStorage.getItem(langKey); } catch {}
  }
  display(langs.includes(lang) ? lang : 'en');
  if (hash.length > 2) document.getElementById(hash)?.scrollIntoView({behavior: 'instant'});
  else if (hash) window.scrollTo({top: 0, behavior: 'instant'});
}

langs.forEach(lang => document.getElementById('lang-' + lang).addEventListener('click', () => {
  if (current === lang) return;
  const offsets = key => [...document.querySelectorAll('#article-' + key + ' :is(h2,h3,h4)')]
    .map(h => ({top: h.getBoundingClientRect().top + scrollY - 80, id: h.id}));
  const sections = offsets(current);
  const i = sections.findLastIndex(s => s.top <= scrollY + 1);
  const start = sections[i]?.top ?? 0;
  const frac = (scrollY - start) / ((sections[i+1]?.top ?? html.scrollHeight) - start);
  display(lang);
  const target = offsets(lang);
  const top = target[i]?.top ?? 0;
  history.replaceState(null, '', '#' + (target[i]?.id ?? lang));
  window.scrollTo({top: top + frac * ((target[i+1]?.top ?? html.scrollHeight) - top), behavior: 'instant'});
}));
window.addEventListener('hashchange', followHash);
followHash();
