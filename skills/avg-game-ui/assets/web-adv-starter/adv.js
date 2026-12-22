'use strict';
const $ = (s) => document.querySelector(s);
const box = $('#box'), shown = $('#shown'), live = $('#live');

/* ---------- Storage: three separate lifetimes ----------
 * settings: per device. seen: global, survives new games. saves: per slot. */
const PREFIX = 'adv-starter.';
const store = {
  get(key, fallback) {
    try { return JSON.parse(localStorage.getItem(PREFIX + key)) ?? fallback; } catch { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem(PREFIX + key, JSON.stringify(value)); return true; } catch { return false; }
  },
};
const SAVE_VERSION = 1;
const DEFAULTS = {
  lang: 'zh-Hant-TW', size: 100, speed: 30, delay: 1.2, opacity: 72, font: 'story',
  contrast: matchMedia('(prefers-contrast: more)').matches,
  motion: matchMedia('(prefers-reduced-motion: reduce)').matches,
  skipAll: false, keys: true, volMaster: 80, volUi: 60, volBlip: 40,
};
const cfg = { ...DEFAULTS, ...store.get('settings', {}) };
const seen = new Set(store.get('seen', []));     // read lines and picked choices
const byId = new Map(STORY.map((n, i) => [n.id, i]));

/* ---------- Text ---------- */
const langIndex = () => Object.keys(LANGS).indexOf(cfg.lang);
const tr = (pair) => pair[langIndex()] ?? pair[0];
const t = (key, args = {}) => tr(UI[key]).replace(/\{(\w+)\}/g, (_, k) => args[k]);
const clusters = (text) => globalThis.Intl?.Segmenter
  ? [...new Intl.Segmenter(cfg.lang, { granularity: 'grapheme' }).segment(text)].map((s) => s.segment)
  : [...text];

/* ---------- Sound: separate buses so blips never cut story effects ---------- */
let audio;
function tone(bus, freq, seconds) {
  const gain = (cfg.volMaster / 100) * (cfg[bus] / 100) * 0.15;
  if (!gain || !navigator.userActivation?.hasBeenActive) return;
  audio ??= new AudioContext();
  const osc = audio.createOscillator(), amp = audio.createGain(), now = audio.currentTime;
  osc.frequency.value = freq;
  amp.gain.setValueAtTime(gain, now);
  amp.gain.exponentialRampToValueAtTime(0.0001, now + seconds);
  osc.connect(amp).connect(audio.destination);
  osc.start(now); osc.stop(now + seconds);
}

/* ---------- Game state ---------- */
let state = null;            // { id, vars, bg, scene, log: [{ id, snap }] }
let mode = 'manual';         // manual | auto | skip
let typing = null, timer = 0, dirty = false;
const node = () => STORY[byId.get(state.id)];
const snapshot = () => ({ id: state.id, vars: { ...state.vars }, bg: state.bg, scene: state.scene });

function markSeen(key) {
  if (!seen.has(key)) { seen.add(key); store.set('seen', [...seen]); }
}

function setMode(next) {
  mode = next;
  clearTimeout(timer);
  for (const m of ['auto', 'skip']) $(`#quick [data-act="${m}"]`).setAttribute('aria-pressed', String(mode === m));
  if (state && !typing && box.classList.contains('done')) schedule();
}

function go(id) {
  state.id = id;
  render(true);
}

function next() {
  const n = node();
  go(n.goto ?? STORY[byId.get(n.id) + 1].id);
}

/* render(true) enters a line; render(false) redraws it after a load or language change. */
function render(entering) {
  clearTimeout(timer);
  stopTyping();
  let n = node();
  while (n.scene) {                       // directives run without waiting for input
    state.scene = n.id; state.bg = n.bg ?? state.bg;
    state.id = STORY[byId.get(n.id) + 1].id;
    n = node();
  }
  if (n.bg) state.bg = n.bg;
  $('#bg').dataset.bg = state.bg;
  $('#choices').hidden = !n.choice;
  box.classList.remove('done');
  if (n.end) return showTitle(t('end'));
  if (n.choice) return renderChoice(n, entering);

  const who = drawSpeaker(n.who);
  const text = tr(n.text);
  live.textContent = (who ? tr(who.name) + ': ' : '') + text;

  const wasSeen = seen.has(n.id);
  if (entering) { state.log.push({ id: n.id, snap: snapshot() }); dirty = true; }
  if (mode === 'skip' && !wasSeen && !cfg.skipAll) { setMode('manual'); toast(t('unread')); }
  if (mode === 'skip' || cfg.speed >= 100 || !entering) return reveal(text);
  type(text, who?.pitch);
}

function drawSpeaker(speaker) {
  const who = CAST[speaker];
  $('#who').textContent = who ? tr(who.name) : '';
  $('#who').style.color = who?.color ?? '';
  const cast = Object.entries(CAST).map(([key, c]) => {
    const el = document.createElement('div');
    el.className = `sprite ${c.side}` + (!speaker || speaker === key ? ' speaking' : '');
    el.style.setProperty('--c', c.color);
    return el;
  });
  $('#sprites').replaceChildren(...cast);
  return who;
}

/* The whole line is laid out first; typing only flips visibility. */
function type(text, pitch) {
  const chars = clusters(text), done = document.createElement('span'), todo = document.createElement('span');
  todo.className = 'todo'; todo.textContent = text;
  shown.replaceChildren(done, todo);
  let i = 0, due = performance.now();
  const step = (now) => {
    let advanced = false;
    while (i < chars.length && due <= now) {
      const ch = chars[i++];
      const pause = /[。！？!?…]/.test(ch) ? 6 : /[，、；：,;]/.test(ch) ? 3 : 1;
      due += (1000 / cfg.speed) * pause;
      advanced ||= /\S/.test(ch);
    }
    if (advanced) {
      done.textContent = chars.slice(0, i).join('');
      todo.textContent = chars.slice(i).join('');
      if (pitch && i % 2) tone('volBlip', pitch, 0.04);
    }
    if (i < chars.length) typing.raf = requestAnimationFrame(step);
    else reveal(text);
  };
  typing = { text, raf: requestAnimationFrame(step) };
}
function stopTyping() { if (typing) cancelAnimationFrame(typing.raf); typing = null; }
function reveal(text) {
  stopTyping();
  shown.textContent = text;
  box.classList.add('done');
  markSeen(node().id);                    // read only once the full line was available
  schedule();
}

/* With voice acting, auto must wait for max(voice end, reading time). */
function schedule() {
  clearTimeout(timer);
  if (document.querySelector('dialog[open]') || box.hidden || $('#stage').hidden) return;
  if (mode === 'skip') timer = setTimeout(next, 60);
  if (mode === 'auto') {
    const length = clusters(shown.textContent).length;
    const perSecond = cfg.lang.startsWith('zh') ? 9 : 18;
    timer = setTimeout(next, (cfg.delay + length / perSecond) * 1000);
  }
}

/* One input, one meaning: restore UI, stop auto/skip, finish line, then advance. */
function advance() {
  if (!state || $('#stage').hidden) return;
  if (box.hidden) return toggleUi();
  if (mode !== 'manual') return setMode('manual');
  if (typing) return reveal(typing.text);
  if (!node().choice) next();
}

function renderChoice(n, entering) {
  setMode('manual');
  const last = state.log.at(-1) && STORY[byId.get(state.log.at(-1).id)];
  drawSpeaker(last?.who);                 // keep the prompting line readable while choosing
  shown.textContent = last ? tr(last.text) : '';
  if (entering) save('auto');
  const list = $('#choices'), since = performance.now();
  list.setAttribute('aria-label', t('choose'));
  list.replaceChildren(...n.choice.map((c) => {
    const key = `${n.id}/${c.id}`, b = document.createElement('button');
    b.type = 'button';
    b.textContent = tr(c.text);
    if (seen.has(key)) {
      const mark = document.createElement('span');
      mark.className = 'seen'; mark.textContent = `✓ ${t('chosen')}`;
      b.append(mark);
    }
    b.addEventListener('click', () => {
      if (performance.now() - since < 300) return;   // the tail of rapid advancing is not a decision
      markSeen(key);
      Object.assign(state.vars, c.set);
      tone('volUi', 660, 0.08);
      go(c.goto);
    });
    return b;
  }));
  live.textContent = t('choose');
}

/* ---------- Saves ---------- */
function save(slot) {
  const line = state.log.at(-1);
  const ok = store.set('save.' + slot, {
    version: SAVE_VERSION, at: Date.now(), line: line?.id, ...snapshot(), log: state.log.slice(-200),
  });
  if (ok) dirty = false;
  if (!ok || slot !== 'auto') toast(t(ok ? 'saved' : 'saveFailed'));
  return ok;
}
function readSave(slot) {
  const s = store.get('save.' + slot, null);
  // Migrate older versions here. Reject saves whose line no longer exists.
  return s && s.version === SAVE_VERSION && byId.has(s.id) ? s : null;
}
function load(s) {
  setMode('manual');
  state = { id: s.id, vars: { ...s.vars }, bg: s.bg, scene: s.scene, log: s.log.filter((e) => byId.has(e.id)) };
  dirty = false;
  showStage();
  render(false);
}
const SLOTS = ['auto', 1, 2, 3, 4, 5];
const newest = () => SLOTS.map(readSave).filter(Boolean).sort((a, b) => b.at - a.at)[0];

function openSlots(kind) {
  const dialog = $('#slots-dialog');
  $('#slots-h').textContent = t(kind);
  $('#slots').replaceChildren(...SLOTS.map((slot) => {
    const s = readSave(slot), b = document.createElement('button');
    b.type = 'button';
    const thumb = document.createElement('span');
    thumb.className = 'thumb'; thumb.dataset.bg = s?.bg ?? '';
    b.append(thumb);
    const line = s && STORY[byId.get(s.line)];
    const info = [slot === 'auto' ? t('autoslot') : t('slot', { n: slot })];
    if (s) {
      info.push(new Date(s.at).toLocaleString(cfg.lang, { dateStyle: 'medium', timeStyle: 'short' }));
      info.push(tr(STORY[byId.get(s.scene)].scene));
      if (line?.text) info.push(tr(line.text).slice(0, 24));
    } else info.push(t('empty'));
    b.append(...info.map((x) => Object.assign(document.createElement('span'), { textContent: x })));
    b.disabled = kind === 'save' ? slot === 'auto' : !s;
    b.addEventListener('click', async () => {
      if (kind === 'save') {
        if (s && !(await confirmBox(t('askOverwrite'), t('overwrite')))) return;
        if (save(slot)) dialog.close();
      } else {
        if (state && dirty && !(await confirmBox(t('askLoad'), t('load')))) return;
        dialog.close();
        load(s);
      }
    });
    return b;
  }));
  openDialog(dialog);
}

/* ---------- Dialogs ---------- */
function openDialog(d) {
  clearTimeout(timer);
  if (d.open) return;
  d.showModal();
  // Browsers may focus the scroll container; players need the first control.
  if (!d.querySelector('[autofocus]')) d.querySelector('button:enabled, select, input')?.focus();
}
for (const d of document.querySelectorAll('dialog')) {
  d.addEventListener('close', () => { if (state && box.classList.contains('done')) schedule(); });
}
function confirmBox(message, yes) {
  const d = $('#confirm-dialog');
  $('#confirm-h').textContent = message;
  $('#confirm-yes').textContent = yes;
  openDialog(d);
  return new Promise((resolve) => d.addEventListener('close', () => {
    resolve(d.returnValue === 'yes');
    d.returnValue = '';                   // Esc leaves the previous value in some browsers
  }, { once: true }));
}

function openLog() {
  if (!state) return;
  $('#log-list').replaceChildren(...state.log.map((entry, i) => {
    const n = STORY[byId.get(entry.id)], li = document.createElement('li');
    const who = Object.assign(document.createElement('b'), { textContent: n.who ? tr(CAST[n.who].name) : '' });
    const what = Object.assign(document.createElement('span'), { textContent: tr(n.text) });
    const jump = Object.assign(document.createElement('button'), { type: 'button', textContent: t('jump') });
    jump.addEventListener('click', () => {
      const log = state.log.slice(0, i + 1);
      state = { ...entry.snap, vars: { ...entry.snap.vars }, log };
      dirty = true;
      setMode('manual');
      $('#log-dialog').close();
      render(false);
    });
    li.append(who, what, jump);
    return li;
  }));
  openDialog($('#log-dialog'));
  const list = $('#log-list');
  list.scrollTop = list.scrollHeight;
  list.lastElementChild?.querySelector('button').focus({ preventScroll: true });
}

const SETTINGS = [
  ['lang', 'language', 'select', () => LANGS],
  ['size', 'size', 'range', [80, 200, 10], (v) => `${v}%`],
  ['speed', 'speed', 'range', [10, 100, 5], (v) => (v >= 100 ? t('instant') : v)],
  ['delay', 'delay', 'range', [0.2, 10, 0.2], (v) => `${(+v).toFixed(1)} s`],
  ['opacity', 'opacity', 'range', [0, 100, 5], (v) => `${v}%`],
  ['font', 'font', 'select', () => ({ story: t('fontStyle'), plain: t('fontPlain') })],
  ['contrast', 'contrast', 'checkbox'], ['motion', 'motion', 'checkbox'],
  ['skipAll', 'skipAll', 'checkbox'], ['keys', 'keys', 'checkbox'],
  ['volMaster', 'volMaster', 'range', [0, 100, 5], (v) => v],
  ['volUi', 'volUi', 'range', [0, 100, 5], (v) => v],
  ['volBlip', 'volBlip', 'range', [0, 100, 5], (v) => v],
];
function buildSettings() {
  const rows = SETTINGS.map(([key, label, kind, spec, format]) => {
    const row = document.createElement('label'), out = document.createElement('output');
    row.className = 'row';
    row.append(Object.assign(document.createElement('span'), { textContent: t(label) }));
    const input = document.createElement(kind === 'select' ? 'select' : 'input');
    if (kind === 'select') {
      for (const [value, text] of Object.entries(spec())) input.add(new Option(text, value, false, cfg[key] === value));
    } else {
      input.type = kind;
      if (kind === 'range') { [input.min, input.max, input.step] = spec; input.value = cfg[key]; }
      else input.checked = cfg[key];
    }
    input.name = key;
    out.textContent = format ? format(cfg[key]) : '';
    input.addEventListener('input', () => {
      cfg[key] = kind === 'checkbox' ? input.checked : kind === 'range' ? +input.value : input.value;
      if (format) out.textContent = format(cfg[key]);
      store.set('settings', cfg);
      applySettings();                    // every change previews immediately
      if (key === 'lang') { translate(); buildSettings(); $('#settings [name="lang"]').focus(); }
    });
    row.append(input, out);
    return row;
  });
  const title = Object.assign(document.createElement('button'), { type: 'button', textContent: t('toTitle') });
  title.hidden = !state;
  title.addEventListener('click', async () => {
    if (await confirmBox(t('askTitle'), t('toTitle'))) { $('#settings-dialog').close(); showTitle(); }
  });
  $('#settings').replaceChildren(...rows, title);
}
function applySettings() {
  const root = document.documentElement;
  root.style.setProperty('--text-scale', cfg.size / 100);
  if (cfg.contrast) root.style.removeProperty('--box-alpha');
  else root.style.setProperty('--box-alpha', cfg.opacity / 100);
  root.style.setProperty('--story-font', cfg.font === 'plain' ? 'var(--sans)' : 'var(--serif)');
  root.dataset.contrast = cfg.contrast ? 'high' : '';
  root.dataset.motion = cfg.motion ? 'reduce' : '';
}
function translate() {
  document.documentElement.lang = cfg.lang;
  document.title = t('title');
  for (const el of document.querySelectorAll('[data-t]')) el.textContent = t(el.dataset.t);
  if (state && !$('#stage').hidden) render(false);
}

let toastTimer;
function toast(message) {
  const el = $('#toast');
  el.textContent = message;
  if (!el.matches(':popover-open')) el.showPopover();
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.hidePopover(), 3000);
}

/* ---------- Screens and commands ---------- */
function showStage() { $('#title').hidden = true; $('#stage').hidden = false; box.hidden = false; $('#restore').hidden = true; }
function showTitle(message) {
  setMode('manual');
  stopTyping();
  state = null;
  $('#stage').hidden = true; $('#title').hidden = false;
  const cont = $('#title [data-act="continue"]');
  cont.disabled = !newest();
  $(cont.disabled ? '#title [data-act="start"]' : '#title [data-act="continue"]').focus();
  if (message) toast(message);
}
function toggleUi() {
  const hide = !box.hidden;
  setMode('manual');
  box.hidden = hide;
  $('#restore').hidden = !hide;
  $('#choices').hidden = hide || !node().choice;
  if (hide) $('#restore').focus();
}
const COMMANDS = {
  start() { state = { id: STORY[0].id, vars: {}, bg: '', scene: null, log: [] }; showStage(); render(true); },
  continue() { const s = newest(); if (s) load(s); },
  save() { openSlots('save'); }, load() { openSlots('load'); },
  settings() { buildSettings(); openDialog($('#settings-dialog')); },
  log: openLog, hide: toggleUi,
  auto() { setMode(mode === 'auto' ? 'manual' : 'auto'); },
  skip() {
    if (mode === 'skip') return setMode('manual');
    if (typing) reveal(typing.text);
    setMode('skip');
  },
};
document.addEventListener('click', (e) => {
  const act = e.target.closest('[data-act]')?.dataset.act;
  if (!act) return;
  // A mouse click must not leave focus behind, or Space would press this button again.
  if (e.detail > 0 && inGame()) document.activeElement.blur();
  tone('volUi', 520, 0.05);
  COMMANDS[act]();
});
$('#advance-area').addEventListener('click', advance);
$('#box-inner').addEventListener('click', advance);
$('#stage').addEventListener('wheel', (e) => {
  if (e.deltaY < 0 && !document.querySelector('dialog[open]')) openLog();
}, { passive: true });

/* ---------- Keyboard and gamepad ---------- */
const inGame = () => state && !$('#stage').hidden && !document.querySelector('dialog[open]');

/* Move to the nearest control in a direction, measured from live layout. */
function moveFocus(dir) {
  const scope = document.querySelector('#confirm-dialog[open]') ?? [...document.querySelectorAll('dialog[open]')].at(-1) ?? $('#game');
  const items = [...scope.querySelectorAll('button, select, input')].filter((el) => !el.disabled && el.checkVisibility());
  const from = document.activeElement;
  if (!items.includes(from)) { items[0]?.focus(); return items.length > 0; }
  const a = from.getBoundingClientRect(), vertical = dir === 'up' || dir === 'down', sign = dir === 'down' || dir === 'right' ? 1 : -1;
  let best = null, bestScore = Infinity;
  for (const el of items) {
    if (el === from) continue;
    const b = el.getBoundingClientRect();
    const gap = vertical ? (sign > 0 ? b.top - a.bottom : a.top - b.bottom) : (sign > 0 ? b.left - a.right : a.left - b.right);
    if (gap < -2) continue;
    const overlap = vertical ? b.left < a.right && b.right > a.left : b.top < a.bottom && b.bottom > a.top;
    const offset = vertical ? Math.abs(b.left + b.right - a.left - a.right) / 2 : Math.abs(b.top + b.bottom - a.top - a.bottom) / 2;
    const score = gap + (overlap ? offset * 0.01 : 10000 + offset * 2);
    if (score < bestScore) { best = el; bestScore = score; }
  }
  best?.focus();
  best?.scrollIntoView({ block: 'nearest' });
  return Boolean(best);
}

document.addEventListener('keydown', (e) => {
  if (e.altKey || e.metaKey || e.ctrlKey) return;
  const el = document.activeElement, field = el.matches('input, select');
  const dir = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }[e.key];
  if (dir) {
    // Ranges own left/right; selects own every arrow.
    if (el.matches('select') || (el.matches('input[type="range"]') && !['up', 'down'].includes(dir))) return;
    if (moveFocus(dir)) e.preventDefault();
    return;
  }
  if (!inGame()) return;
  if ((e.key === 'Enter' || e.key === ' ') && !el.matches('button')) { e.preventDefault(); if (!e.repeat) advance(); }
  else if (e.key === 'Escape') { e.preventDefault(); box.hidden ? toggleUi() : COMMANDS.settings(); }
  else if (e.key === 'PageUp') { e.preventDefault(); openLog(); }
  else if (cfg.keys && !field && !e.repeat) {
    const act = { a: 'auto', s: 'skip', l: 'log', h: 'hide' }[e.key.toLowerCase()];
    if (act) COMMANDS[act]();
  }
});

/* Standard mapping. Real games must also show glyphs for the active device. */
const held = {};
function pollPad() {
  const pad = navigator.getGamepads?.().find(Boolean);
  if (pad) {
    const press = (i, fn) => { const down = pad.buttons[i]?.pressed; if (down && !held[i]) fn(); held[i] = down; };
    const dialog = [...document.querySelectorAll('dialog[open]')].at(-1);
    press(12, () => moveFocus('up')); press(13, () => moveFocus('down'));
    for (const [i, dir, sign] of [[14, 'left', -1], [15, 'right', 1]]) press(i, () => {
      const el = document.activeElement;
      if (el.matches('input[type="range"]')) {
        sign > 0 ? el.stepUp() : el.stepDown();
        el.dispatchEvent(new Event('input', { bubbles: true }));
      } else moveFocus(dir);
    });
    press(0, () => {
      const el = document.activeElement;
      if (el.matches('button, input[type="checkbox"]')) el.click(); else if (inGame()) advance();
    });
    press(1, () => { if (dialog) dialog.close(); else if (inGame() && box.hidden) toggleUi(); else document.activeElement?.blur(); });   // back to reading
    press(2, () => { if (inGame()) openLog(); });
    press(9, () => { if (inGame()) COMMANDS.settings(); });
  }
  requestAnimationFrame(pollPad);
}
addEventListener('gamepadconnected', () => requestAnimationFrame(pollPad), { once: true });

document.addEventListener('visibilitychange', () => { if (document.hidden && mode !== 'manual') setMode('manual'); });

applySettings();
translate();
showTitle();
