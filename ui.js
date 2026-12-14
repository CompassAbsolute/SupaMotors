// Inventory filter and sort, and the car-page photo viewer. Both animate with View Transitions where the browser has them.
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const swap = (fn) => (document.startViewTransition && !calm.matches) ? document.startViewTransition(fn) : (fn(), {});

// Inventory: price bands and sort order, reflowed in place.
const stock = document.querySelector('[data-stock]');
if (stock) {
  const grid = stock.querySelector('.grid');
  const tiles = [...grid.children];
  const count = stock.querySelector('[data-count]');
  const chips = [...stock.querySelectorAll('[data-band]')];
  const sort = stock.querySelector('[data-sort]');
  const order = { 'price-up': (a, b) => a.dataset.price - b.dataset.price, 'price-down': (a, b) => b.dataset.price - a.dataset.price,
    miles: (a, b) => a.dataset.miles - b.dataset.miles, year: (a, b) => b.dataset.year - a.dataset.year };
  let band = 'all';
  const apply = () => swap(() => {
    const [lo, hi] = band === 'all' ? [0, Infinity] : band.split('-').map(Number);
    const shown = tiles.filter((t) => { const p = +t.dataset.price; const on = p >= lo && p < hi; t.hidden = !on; return on; });
    (order[sort.value] ? [...tiles].sort(order[sort.value]) : tiles).forEach((t) => grid.append(t));
    count.textContent = `Showing ${shown.length} of ${tiles.length} cars`;
  });
  chips.forEach((c) => c.addEventListener('click', () => {
    band = c.dataset.band;
    chips.forEach((x) => { x.classList.toggle('is-selected', x === c); x.setAttribute('aria-pressed', x === c); });
    apply();
  }));
  sort.addEventListener('change', apply);
  if (['localhost', '127.0.0.1'].includes(location.hostname)) {
    console.assert(tiles.every((t) => +t.dataset.price > 0 && +t.dataset.miles > 0), 'every tile carries its price and miles');
  }
}

// Car pages: open a gallery photo full size, step with the arrows.
const viewer = document.querySelector('[data-viewer]');
if (viewer) {
  const thumbs = [...document.querySelectorAll('[data-photo]')];
  const big = viewer.querySelector('img');
  const step = viewer.querySelector('[data-step-count]');
  let at = 0;
  const show = (i) => {
    at = (i + thumbs.length) % thumbs.length;
    big.src = thumbs[at].dataset.photo; big.alt = thumbs[at].querySelector('img').alt;
    step.textContent = `${at + 1} of ${thumbs.length}`;
  };
  const name = (el, on) => { el.style.viewTransitionName = on ? 'photo' : ''; };
  thumbs.forEach((t, i) => t.addEventListener('click', () => {
    const img = t.querySelector('img');
    name(img, true);
    swap(() => { name(img, false); show(i); name(big, true); viewer.showModal(); }).finished?.then(() => name(big, false));
  }));
  const close = () => {
    const img = thumbs[at].querySelector('img');
    name(big, true);
    swap(() => { name(big, false); viewer.close(); name(img, true); }).finished?.then(() => name(img, false));
  };
  const move = (d) => swap(() => show(at + d));
  viewer.querySelector('[data-prev]').addEventListener('click', () => move(-1));
  viewer.querySelector('[data-next]').addEventListener('click', () => move(1));
  viewer.querySelector('[data-close]').addEventListener('click', close);
  viewer.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  viewer.addEventListener('click', (e) => { if (e.target === viewer) close(); });
  viewer.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') move(-1);
    if (e.key === 'ArrowRight') move(1);
  });
}

// Home page: the recently sold row moves sideways as the pinned section scrolls past.
const run = document.querySelector('[data-sold-run]');
if (run) {
  const track = run.querySelector('.sold-run__track');
  const wide = matchMedia('(min-width: 768px)');
  let span = 0;
  const size = () => {
    const on = wide.matches && !calm.matches;
    run.classList.toggle('is-pinned', on);
    track.style.transform = '';
    const last = track.lastElementChild, pad = parseFloat(getComputedStyle(track).paddingLeft);
    span = on ? Math.max(0, last.offsetLeft + last.offsetWidth + pad - track.clientWidth) : 0; // last card ends on the wrap's right edge
    run.style.height = on ? `calc(100vh + ${span}px)` : '';
    move();
  };
  const move = () => {
    if (!span) return;
    const p = Math.min(1, Math.max(0, -run.getBoundingClientRect().top / span));
    track.style.transform = `translateX(${-p * span}px)`;
  };
  addEventListener('scroll', () => requestAnimationFrame(move), { passive: true });
  addEventListener('resize', size);
  wide.addEventListener('change', size); calm.addEventListener('change', size);
  // a card reached by Tab scrolls the page to where that card is in view
  track.addEventListener('focusin', (e) => {
    if (!span) return;
    const card = e.target.closest('.sold-card'); const i = [...track.children].indexOf(card);
    scrollTo({ top: run.offsetTop + span * i / (track.children.length - 1), behavior: 'instant' });
  });
  size();
}
