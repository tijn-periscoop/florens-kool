{
  // Day / night
  const mode = document.getElementById('mode');
  const setLabel = () => mode && mode.setAttribute('aria-label', document.documentElement.dataset.theme === 'dark' ? 'Switch to day mode' : 'Switch to night mode');
  setLabel();
  if (mode) mode.addEventListener('click', () => {
    const dark = document.documentElement.dataset.theme !== 'dark';
    if (dark) document.documentElement.dataset.theme = 'dark'; else delete document.documentElement.dataset.theme;
    try { localStorage.setItem('fk-theme', dark ? 'dark' : 'light'); } catch (e) {}
    setLabel();
  });

  // Name reveal + progress in the sticky bar
  const w1 = document.getElementById('w1'), w2 = document.getElementById('w2'), prog = document.getElementById('prog');
  const home = document.body.classList.contains('pg-home');
  const onScroll = () => {
    const y = scrollY, h = document.documentElement.scrollHeight - innerHeight;
    const f = home ? Math.min(1, y / (innerHeight * .9)) : 1;
    if (w1) w1.textContent = 'Florens'.slice(0, Math.max(1, Math.round(f * 7)));
    if (w2) w2.textContent = 'Kool'.slice(0, Math.max(1, Math.round(f * 4)));
    if (prog) prog.style.width = (h > 0 ? y / h * 100 : 0) + '%';
  };
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Home: the bar shows the work that is in view
  const nowT = document.getElementById('nowT'), nowD = document.getElementById('nowD');
  if (home && nowT) {
    // Show the work whose centre is nearest to the bar
    const arts = [...document.querySelectorAll('.item, .art')];
    const bar = document.querySelector('.bar');
    let cur = null, tick = false;
    const pick = () => {
      tick = false;
      const line = bar.getBoundingClientRect().top + 15;
      let best = null, bd = Infinity;
      for (const a of arts) {
        const r = a.getBoundingClientRect(), d = Math.abs((r.top + r.bottom) / 2 - line);
        if (d < bd) { bd = d; best = a; }
      }
      if (best && best !== cur && bd < innerHeight * .6) {
        cur = best; nowT.textContent = best.dataset.t; nowD.textContent = best.dataset.d;
      }
    };
    addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(pick); } }, { passive: true });
  }

  // Work page: filter + grid/list
  const wk = document.getElementById('work');
  if (wk) {
    const title = document.getElementById('filterTitle');
    const setFilter = c => {
      document.querySelectorAll('[data-f]').forEach(b => b.classList.toggle('on', b.dataset.f === c));
      document.querySelectorAll('[data-cats]').forEach(el => {
        el.hidden = c !== 'All' && !el.dataset.cats.split('|').includes(c);
      });
      title.textContent = c;
    };
    const setView = v => {
      wk.classList.toggle('view-list', v === 'List');
      document.querySelectorAll('[data-v]').forEach(b => b.classList.toggle('on', b.dataset.v === v));
      try { localStorage.setItem('fk-view', v); } catch (e) {}
    };
    document.querySelectorAll('[data-f]').forEach(b => b.addEventListener('click', () => setFilter(b.dataset.f)));
    document.querySelectorAll('[data-v]').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
    let v = 'Grid';
    try { v = localStorage.getItem('fk-view') || 'Grid'; } catch (e) {}
    setView(v);
  }

  // Project page: click an image to enlarge
  const lb = document.getElementById('lb');
  if (lb) {
    const lbI = lb.querySelector('img');
    document.querySelectorAll('.zoom img').forEach(img => img.addEventListener('click', () => {
      lbI.src = img.src; lbI.alt = img.alt; lb.classList.add('open');
    }));
    lb.addEventListener('click', () => lb.classList.remove('open'));
    addEventListener('keydown', e => { if (e.key === 'Escape') lb.classList.remove('open'); });
  }
}
