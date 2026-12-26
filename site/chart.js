document.querySelectorAll('.diagram img').forEach(image => {
  const frame = image.parentElement;
  const button = document.createElement('button');
  button.title = image.closest('article').lang === 'zh-CN' ? '点按放大或还原' : 'Zoom in or out';
  button.setAttribute('aria-pressed', 'false');
  image.replaceWith(button);
  button.append(image);
  button.addEventListener('click', event => {
    const position = event.detail ? event.offsetX / image.clientWidth : 0.5;
    button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'));
    frame.scrollLeft = position * button.offsetWidth - frame.clientWidth / 2;
  });
});

const opponents = JSON.parse(document.getElementById('rounds').textContent);
const goCharts = [...document.querySelectorAll('.go-figure')].map(setupChart);
function selectOpponent(name) {
  goCharts.forEach(draw => draw(name));
}
selectOpponent('Pachi 500');

function setupChart(figure) {
  const lang = figure.closest('article').lang;
  const zh = lang === 'zh-CN';
  const panel = figure.querySelector('.go-chart');
  const choices = panel.querySelector('.opponents');
  const box = panel.querySelector('.inspect');
  const tag = box.querySelector('output');
  const tests = panel.querySelectorAll('.go-test span');
  const lines = panel.querySelectorAll('polyline');
  const baseline = panel.querySelector('line');
  let n = 100;
  let series;

  for (const name of Object.keys(opponents)) {
    const label = document.createElement('label');
    const radio = document.createElement('input');
    radio.type = 'radio';
    radio.name = 'opponent-' + lang;
    radio.value = name;
    radio.addEventListener('change', () => selectOpponent(name));
    label.append(radio, name);
    choices.append(label);
  }
  function ticks(axis, step, end, unit) {
    const row = panel.querySelector(axis);
    for (let i = 0; i <= end; i += step) {
      const tick = document.createElement('span');
      tick.textContent = i + unit;
      tick.style[unit ? 'bottom' : 'left'] = (100 * i / end) + '%';
      row.append(tick);
    }
  }
  ticks('.go-y', 20, 100, '%');
  ticks('.go-x', 50, 300, '');

  function inspect(index, show = true) {
    n = Math.round(Math.max(0, Math.min(300, index)));
    const [a, b] = series.map(s => s.wins[n]);
    box.setAttribute('aria-valuenow', n);
    box.setAttribute('aria-valuetext', zh
      ? '第 ' + n + ' 轮，32 盘中 6.3 赢了 ' + a + ' 盘，6.2 赢了 ' + b + ' 盘'
      : 'Iteration ' + n + ', 6.3 Astra won ' + a + ' of 32, 6.2 Astra won ' + b + ' of 32');
    tag.hidden = !show;
    tag.style.left = (100 * n / 300) + '%';
    tag.classList.toggle('flip', n > 150);
    tag.querySelector('b').textContent = zh ? '第 ' + n + ' 轮' : 'Iteration ' + n;
    tag.querySelectorAll('strong').forEach((el, i) => { el.textContent = series[i].wins[n] + '/32'; });
    tag.querySelectorAll('i').forEach((dot, i) => { dot.style.bottom = 100 * series[i].wins[n] / 32 + '%'; });
  }
  const locate = e => {
    const r = box.getBoundingClientRect();
    inspect((e.clientX - r.left) * 300 / r.width);
  };
  box.lang = lang;
  box.addEventListener('pointermove', locate);
  box.addEventListener('pointerdown', locate);
  box.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') tag.hidden = true; });
  box.addEventListener('pointercancel', () => { tag.hidden = true; });
  box.addEventListener('focus', () => inspect(n));
  box.addEventListener('blur', () => { tag.hidden = true; });
  box.addEventListener('keydown', e => {
    if (e.key === 'Escape') { tag.hidden = true; return; }
    const targets = {ArrowLeft:n-1, ArrowDown:n-1, ArrowRight:n+1, ArrowUp:n+1, PageUp:n+10, PageDown:n-10, Home:0, End:300};
    if (Object.hasOwn(targets, e.key)) {e.preventDefault(); inspect(targets[e.key]);}
  });

  return name => {
    const data = opponents[name];
    series = data.series;
    choices.querySelectorAll('input').forEach(radio => { radio.checked = radio.value === name; });
    box.setAttribute('aria-label', zh ? '逐轮查看对 ' + name + ' 的胜局数' : 'Wins against ' + name + ' by iteration');
    series.forEach(({wins, test}, i) => {
      const points = values => values.map((v, x) => x + ',' + (100 - 100 * v / 32).toFixed(3)).join(' ');
      // Round zero is the untrained player. Average only self-play rounds after it.
      let sum = 0;
      const mean = wins.map((w, t) => {
        if (!t) return w;
        sum += w - (t > 10 ? wins[t - 10] : 0);
        return sum / Math.min(t, 10);
      });
      lines[i].setAttribute('points', points(wins));
      lines[i + 2].setAttribute('points', points(mean));
      tests[i].querySelector('strong').textContent = (100 * test / 512).toFixed(1) + '%';
      tests[i].querySelector('small').textContent = test + '/512';
    });
    const rate = 100 * data.direct / 32;
    baseline.setAttribute('y1', 100 - rate);
    baseline.setAttribute('y2', 100 - rate);
    panel.querySelector('.direct b').textContent = rate + '% (' + data.direct + '/32)';
    inspect(n, false);
    figure.querySelector('img').hidden = true;
    panel.hidden = figure.querySelector('figcaption').hidden = false;
  };
}
