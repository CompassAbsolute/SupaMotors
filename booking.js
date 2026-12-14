// The test-drive booking: a full-screen, one-question-a-step flow, after the Compass 2nd Gen intake
// (progress bar, numbered option rows, Enter to continue, answers kept for the tab session, a honeypot,
// a recap, and an email fallback when the send fails).
// shortcut: no backend on this static site, so with no data-endpoint the last step opens the visitor's
// email app with the booking filled in; set data-endpoint on #booking to POST JSON to a real service.

const dlg = document.getElementById('booking');
const ENDPOINT = dlg.dataset.endpoint || '';
const EMAIL = dlg.dataset.email;
const DRAFT_KEY = 'sm-booking-draft';
const TOTAL = 4;

import STOCK from './stock.js';

const CARS = [...STOCK, { title: 'Something else', desc: 'Tell us which car in step 3' }];
const PAY = ['Cash or bank transfer', 'Finance', 'Part-exchange plus balance'];
const HANDOVER = ['Collect from Riverside', 'Deliver it to me'];
const TIMES = ['10:00', '11:30', '13:00', '14:30', '16:00'];
const LICENCES = ['Full UK licence', 'International licence', 'Provisional licence'];
const PX = ['No part-exchange', 'I have a car to part-exchange'];

// the next twelve open days (the showroom is closed on Sundays)
const DAYS = [];
for (let d = new Date(); DAYS.length < 12;) {
  d.setDate(d.getDate() + 1);
  if (d.getDay() !== 0) DAYS.push(d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }));
}

const blank = () => ({ step: 1, intent: 'drive', pay: PAY[0], handover: HANDOVER[0], car: '', day: '', time: '', licence: LICENCES[0], px: PX[0], notes: '', name: '', email: '', phone: '' });
let s = blank();
let sent = false;
let sending = false;
let openedAt = 0;

try { const d = JSON.parse(sessionStorage.getItem(DRAFT_KEY)); if (d && typeof d === 'object') s = { ...s, ...d }; } catch { /* storage blocked: the flow still works */ }
const save = () => { try { sessionStorage.setItem(DRAFT_KEY, JSON.stringify(s)); } catch { /* not kept */ } };
// never resume past a step whose answer is missing
const buy = () => s.intent === 'buy';
const maxStep = () => (!s.car ? 1 : !buy() && !(s.day && s.time) ? 2 : TOTAL);

const $ = (sel) => dlg.querySelector(sel);
const body = $('.bk-body');
const alertBox = $('.bk-alert');
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// one tab stop per group: the chosen option, else the first
const stop = (list, key, v, i) => (s[key] === v || (i === 0 && !list.some((o) => (o.title ?? o) === s[key])) ? 0 : -1);
function rows(list, key, label) {
  return `<div class="bk-options" role="radiogroup" aria-label="${label}">${list.map((o, i) => `
    <button type="button" role="radio" tabindex="${stop(list, key, o.title, i)}" aria-checked="${s[key] === o.title}" class="bk-row${s[key] === o.title ? ' is-selected' : ''}" data-key="${key}" data-val="${esc(o.title)}" data-n="${i + 1}">
      <span class="bk-badge">${i + 1}</span><span class="bk-row__text"><span class="bk-row__title">${esc(o.title)}</span><span class="bk-row__desc">${esc(o.desc)}</span></span><span class="bk-radio" aria-hidden="true"></span>
    </button>`).join('')}</div>`;
}
function chips(list, key, label) {
  return `<div class="bk-chips" role="radiogroup" aria-label="${label}">${list.map((v, i) => `
    <button type="button" role="radio" tabindex="${stop(list, key, v, i)}" aria-checked="${s[key] === v}" class="bk-chip${s[key] === v ? ' is-selected' : ''}" data-key="${key}" data-val="${esc(v)}">${esc(v)}</button>`).join('')}</div>`;
}
const pane = (eyebrow, q, hint, inner) => `<div class="bk-pane"><span class="bk-eyebrow">${buy() ? 'Reservation' : 'Test drive'} · ${eyebrow}</span><h2 class="bk-q" tabindex="-1">${q}</h2><p class="bk-hint">${hint}</p>${inner}</div>`;
const field = (id, label, type, key, extra = '') => `<div class="bk-group"><label class="bk-label" for="${id}">${label}</label><input class="bk-input" id="${id}" type="${type}" data-field="${key}" value="${esc(s[key])}" ${extra}></div>`;

function render() {
  const step = s.step;
  dlg.setAttribute('aria-label', buy() ? 'Reserve a car' : 'Book a test drive');
  $('.bk-fill').style.width = (sent ? 100 : Math.round((step / TOTAL) * 100)) + '%';
  $('.bk-counter').innerHTML = sent ? '' : `Step <strong>0${step}</strong> / 0${TOTAL}`;
  $('.bk-foot').hidden = sent;
  $('.bk-back').hidden = step === 1;
  $('.bk-next span').textContent = sending ? 'Sending…' : step === TOTAL ? (ENDPOINT ? (buy() ? 'Reserve the car' : 'Book the test drive') : 'Send by email') : 'Continue';

  if (sent) {
    body.innerHTML = `<div class="bk-pane bk-done">
      <span class="bk-eyebrow">${ENDPOINT ? 'Request received' : 'Almost there'}</span>
      <h2 class="bk-q" tabindex="-1">${ENDPOINT ? `Thank you, ${esc(s.name)}.` : 'Send the email to finish.'}</h2>
      <p class="bk-hint">${ENDPOINT ? `We will confirm your ${what()} at <strong>${esc(s.email)}</strong> within a day.` : `If your email app opened, press send there. If it did not, copy the ${what()} below and email it to <strong>${esc(EMAIL)}</strong>. We confirm within a day.`}</p>
      <dl class="bk-recap"><div><dt>Car</dt><dd>${esc(s.car)}</dd></div>${buy() ? `<div><dt>Paying by</dt><dd>${esc(s.pay)}</dd></div><div><dt>Handover</dt><dd>${esc(s.handover)}</dd></div>` : `<div><dt>When</dt><dd>${esc(s.day)}, ${esc(s.time)}</dd></div><div><dt>Licence</dt><dd>${esc(s.licence)}</dd></div>`}</dl>
      <div class="btn-row"><button type="button" class="btn btn--primary bk-close-done">Back to the cars</button>${ENDPOINT ? '' : `<button type="button" class="btn btn--secondary bk-copy">Copy the ${what()}</button>`}</div></div>`;
  } else if (step === 1) {
    body.innerHTML = pane('Car', `Which car do you want to ${buy() ? 'reserve' : 'drive'}?`, 'Click a car, or press 1 to 9.', rows(CARS, 'car', 'Car'));
  } else if (step === 2 && buy()) {
    body.innerHTML = pane('Payment', 'How would you like to buy it?', 'We hold the car for 48 hours while we confirm. No payment is taken on this site.',
      `<span class="bk-label">Paying by</span>${chips(PAY, 'pay', 'Paying by')}<span class="bk-label bk-gap">Handover</span>${chips(HANDOVER, 'handover', 'Handover')}`);
  } else if (step === 2) {
    body.innerHTML = pane('Day and time', 'When suits you?', 'Monday to Saturday. Each drive takes about 45 minutes.',
      `<span class="bk-label">Day</span>${chips(DAYS, 'day', 'Day')}<span class="bk-label bk-gap">Time</span>${chips(TIMES, 'time', 'Time')}`);
  } else if (step === 3) {
    body.innerHTML = pane('About you', `A few things before you ${buy() ? 'buy' : 'drive'}`, buy() ? 'A part-exchange is valued when you bring it in.' : 'We check your licence at the showroom before the keys change hands.',
      `${buy() ? '' : `<span class="bk-label">Driving licence</span>${chips(LICENCES, 'licence', 'Driving licence')}`}
       <span class="bk-label${buy() ? '' : ' bk-gap'}">Part-exchange</span>${chips(PX, 'px', 'Part-exchange')}
       <div class="bk-group bk-gap"><label class="bk-label" for="bk-notes">Anything we should know? (optional)</label><textarea class="bk-input" id="bk-notes" rows="3" data-field="notes" placeholder="The car you would part-exchange, or a car not listed here">${esc(s.notes)}</textarea></div>`);
  } else {
    body.innerHTML = pane('Your details', 'Where should we confirm it?', 'We reply within a day.',
      `<div class="bk-hp" aria-hidden="true"><input type="text" name="website_url" tabindex="-1" autocomplete="off"></div>
       ${field('bk-name', 'Name <span class="bk-req">*</span>', 'text', 'name', 'autocomplete="name" required')}
       ${field('bk-email', 'Email <span class="bk-req">*</span>', 'email', 'email', 'autocomplete="email" inputmode="email" required')}
       ${field('bk-phone', 'Phone (optional)', 'tel', 'phone', 'autocomplete="tel" inputmode="tel"')}`);
  }
  const h = body.querySelector('.bk-q');
  if (h) h.focus({ preventScroll: true });
}

function say(msg, html = false) {
  alertBox.hidden = !msg;
  alertBox[html ? 'innerHTML' : 'textContent'] = msg || '';
}

function next() {
  say('');
  if (s.step === 1 && !s.car) return say('Choose a car to continue.');
  if (s.step === 2 && !buy() && !s.day) return say('Choose a day to continue.');
  if (s.step === 2 && !buy() && !s.time) return say('Choose a time to continue.');
  if (s.step === TOTAL) return submit();
  s.step++; save(); render();
}
function back() { say(''); if (s.step > 1) { s.step--; save(); render(); } }

const what = () => (buy() ? 'reservation' : 'test drive');
const subject = () => (buy() ? `Reserve: ${s.car}` : `Test drive: ${s.car}, ${s.day} ${s.time}`);
const summary = () => [`Name: ${s.name.trim()}`, `Email: ${s.email.trim()}`, s.phone.trim() && `Phone: ${s.phone.trim()}`, `Car: ${s.car}`,
   ...(buy() ? [`Paying by: ${s.pay}`, `Handover: ${s.handover}`] : [`When: ${s.day}, ${s.time}`, `Licence: ${s.licence}`]), `Part-exchange: ${s.px}`, s.notes.trim() && `\nNotes:\n${s.notes.trim()}`].filter(Boolean).join('\n');
const mailto = () => `mailto:${EMAIL}?subject=${encodeURIComponent(subject())}&body=${encodeURIComponent(summary())}`;

async function submit() {
  if (sending) return;
  if (!s.name.trim()) return say('Write the name the booking is under.');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s.email.trim())) return say('Write an email address with an @, like name@example.com.');
  if (dlg.querySelector('.bk-hp input')?.value) return; // a bot filled the hidden field

  if (!ENDPOINT) { window.location.href = mailto(); finish(); return; }
  sending = true; render();
  try {
    const res = await fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...s, step: undefined, elapsedMs: Date.now() - openedAt }) });
    if (!res.ok) throw new Error(String(res.status));
    finish();
  } catch {
    // nothing was received, so never claim it was
    say(`<strong>Your booking wasn’t sent.</strong> Your answers are still here. Try again, or <a href="${mailto()}">email it to us</a>.`, true);
  } finally { sending = false; if (!sent) render(); }
}
function finish() {
  sent = true;
  try { sessionStorage.removeItem(DRAFT_KEY); } catch { /* nothing to clear */ }
  render();
}

dlg.addEventListener('click', (e) => {
  const opt = e.target.closest('[data-key]');
  if (opt) {
    s[opt.dataset.key] = opt.dataset.val; save(); say('');
    render();
    if (opt.dataset.key === 'car') setTimeout(() => { s.step = 2; save(); render(); }, 220);
    return;
  }
  if (e.target.closest('.bk-next')) next();
  else if (e.target.closest('.bk-back')) back();
  else if (e.target.closest('.bk-exit, .bk-close-done')) dlg.close();
  else if (e.target.closest('.bk-copy')) {
    const btn = e.target.closest('.bk-copy');
    navigator.clipboard.writeText(`${subject()}\n\n${summary()}`)
      .then(() => { btn.textContent = 'Copied'; }, () => say(`Copying was blocked. Email ${EMAIL} with the details above.`));
  }
});
dlg.addEventListener('input', (e) => { const k = e.target.dataset.field; if (k) { s[k] = e.target.value; save(); } });
dlg.addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || sent) return;
  const t = e.target.tagName;
  if (e.key === 'Enter' && (t === 'BUTTON' || t === 'A' || t === 'TEXTAREA')) return;
  if (e.key === 'Enter') { e.preventDefault(); next(); return; }
  if (t === 'INPUT' || t === 'TEXTAREA') return;
  const dir = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
  if (dir && e.target.matches('[role="radio"]')) {
    e.preventDefault();
    const group = [...e.target.closest('[role="radiogroup"]').querySelectorAll('[role="radio"]')];
    const to = group[(group.indexOf(e.target) + dir + group.length) % group.length];
    s[to.dataset.key] = to.dataset.val; save(); say(''); render();
    dlg.querySelector(`[data-key="${to.dataset.key}"][data-val="${CSS.escape(to.dataset.val)}"]`).focus();
    return;
  }
  if (s.step === 1) { const o = dlg.querySelector(`.bk-row[data-n="${e.key}"]`); if (o) o.click(); }
});
dlg.addEventListener('close', () => { document.documentElement.classList.remove('bk-lock'); if (sent) { sent = false; s = blank(); } });

function open(car, intent = 'drive') {
  if (intent !== s.intent) { s.intent = intent; s.step = 1; }
  if (car && car !== s.car) { s.car = car; s.step = 2; } else if (car) s.step = Math.max(s.step, 2);
  s.step = Math.min(s.step, maxStep());
  openedAt = Date.now(); say(''); render();
  document.documentElement.classList.add('bk-lock');
  dlg.showModal();
}

// every "Book a test drive" link and every featured car opens the flow (without JS they still go to #book)
document.addEventListener('click', (e) => {
  const a = e.target.closest('a[href$="#book"], [data-book]');
  if (!a || dlg.contains(a)) return;
  e.preventDefault();
  open(a.dataset.car, a.dataset.intent === 'buy' ? 'buy' : 'drive');
});

// self-check, on a local copy only: the open days skip Sunday and the draft never resumes past a missing answer
if (/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) {
console.assert(DAYS.length === 12 && !DAYS.some((d) => d.startsWith('Sun')), 'booking: days');
console.assert((() => { const k = s; s = blank(); const ok = maxStep() === 1; s = { ...blank(), car: 'x', intent: 'buy' }; const ok2 = maxStep() === TOTAL; s = k; return ok && ok2; })(), 'booking: resume guard');
console.assert(CARS.length === STOCK.length + 1 && STOCK.length >= 12, 'booking: every car in stock is listed');
}
