'use strict';

/* A script error or a rejected promise in this page is sent to the server's log, where
   it can be read later; otherwise it lives only in the browser console. Twenty a page
   load at most, each different one once. */
(function () {
  var sent = 0;
  var seen = {};
  function report(payload) {
    var key = payload.message + '|' + payload.source + '|' + payload.line;
    if (sent >= 20 || seen[key]) { return; }
    seen[key] = true;
    sent += 1;
    try {
      fetch('/api/logs/client', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload), keepalive: true }).catch(function () { /* nowhere to report it */ });
    } catch (err) { /* nowhere to report it */ }
  }
  window.addEventListener('error', function (event) {
    if (!event.message) { return; }
    report({ message: String(event.message).slice(0, 300), source: String(event.filename || '').split('/').pop().split('?')[0],
             line: event.lineno || 0, column: event.colno || 0,
             stack: event.error && event.error.stack ? String(event.error.stack).slice(0, 1000) : '',
             page: window.location.pathname });
  });
  window.addEventListener('unhandledrejection', function (event) {
    var reason = event.reason;
    report({ message: t('Unhandled promise: {String}', { String: String((reason && reason.message) || reason).slice(0, 300) }), source: '',
             line: 0, column: 0, stack: reason && reason.stack ? String(reason.stack).slice(0, 1000) : '',
             page: window.location.pathname });
  });
}());

/* What the left column is about. One object, and only setSelection may write it.
   Four separate fields used to say this (editorTakeId, editorSourceId, leftTakeId,
   planTakeId) and they drifted apart three times: a cover was rendered from another
   recording's score, a new plan was never shown, and a card's score was credited to
   a recording that had never been transcribed. Reads go through the helpers below.

     formTakeId  the take the form describes, and whose card is highlighted
     boxKind     who owns the score in the box: 'none', 'take' or 'source'
     boxId       that take's or recording's id
     awaiting    a take whose plan is being written; it owns nothing until it lands */
var Selection = { formTakeId: null, boxKind: 'none', boxId: null, awaiting: null };

function paintTakeHighlights() {
  if (typeof selectedTakeId !== 'function' || !document.getElementById('takes')) { return; }
  var activeId = selectedTakeId() || (typeof takeIdInEditor === 'function' ? takeIdInEditor() : '');
  var activeTake = typeof takeById === 'function' ? takeById(activeId) : null;
  var tone = activeTake ? ({ song: 'tone-song', instrumental: 'tone-inst' }[activeTake.kind] || 'tone-cover') : '';
  var cards = document.querySelectorAll('#takes .take');
  Array.prototype.forEach.call(cards, function (card) {
    var isCur = card.dataset.id === activeId;
    card.classList.toggle('editing', isCur);
    card.classList.remove('tone-song', 'tone-inst', 'tone-cover');
    if (isCur && tone) {
      card.classList.add(tone);
    }
  });
  if (typeof paintSheet === 'function') { paintSheet(); }
}

function setSelection(next) {
  Selection = {
    formTakeId: next.formTakeId || null,
    boxKind: next.boxKind || 'none',
    boxId: next.boxId || null,
    awaiting: next.awaiting || null
  };
  syncEditor();
  paintTakeHighlights(); // the highlight follows the form without re-rendering card DOM
  setScoreActions();     // so do Render and Replan
  // and Checkpoints, which is not for a take kept inside another
  if (typeof paintStepsButton === 'function') { try { paintStepsButton(); } catch (err) { /* the page is still being set up */ } }
  saveForm();
  if (next.formTakeId && typeof activateTakeRecording === 'function') {
    var t = (typeof takeById === 'function' ? takeById(next.formTakeId) : null) ||
            (State.formTake && State.formTake.id === next.formTakeId ? State.formTake : null);
    if (t) { activateTakeRecording(t); }
  }
}

/* Used when restoring the form on a reload, before the painters are ready. */
function restoreSelection(saved) {
  Selection = { formTakeId: null, boxKind: 'none', boxId: null, awaiting: null };
  if (saved && saved.boxKind && saved.boxId) { Selection.boxKind = saved.boxKind; Selection.boxId = saved.boxId; }
  if (saved && saved.formTakeId) { Selection.formTakeId = saved.formTakeId; }
  if (saved && saved.awaiting) { Selection.awaiting = saved.awaiting; }
}

function selectedTakeId() { return Selection.formTakeId; }
function scoreTakeId() { return Selection.boxKind === 'take' ? Selection.boxId : null; }
function awaitingPlanId() { return Selection.awaiting; }

/* Is the score in the box this recording's? A cover take's transcribed score came
   from its recording, so the take owns the box while the recording still matches. */
function boxShowsSource(sourceId) {
  if (!sourceId) { return false; }
  if (Selection.boxKind === 'source') { return Selection.boxId === sourceId; }
  if (Selection.boxKind === 'take') {
    var take = takeById(Selection.boxId);
    return Boolean(take && take.source_id === sourceId);
  }
  return false;
}

var State = { normalising: {}, sources: [], takes: [], options: {}, filter: 'all', playing: null, busy: false, mode: 'song',
  layout: 'compact',
  takesRaw: '', takesTotal: 0, takeLimit: 300, takesAt: 0, paintedAt: 0, draft: null, audition: null,
  // The list the space shows, and the take whose insides are open: { id, takes, fresh }.  `takes` above is both together.
  listed: [], inside: null,
  picked: {},
  activeView: 'library', playlists: [], activePlaylistId: 'liked', activePlaylist: null, playlistSort: 'added_desc',
  playlistSearch: '', playlistFilter: '', playlistQueue: [], playlistPickerTakeId: null, playlistEditingId: null,
  formEdited: false, spaces: [], spaceId: 'default', moveTakeId: null, search: '', searchAll: false };
var LAYOUT_KEY = 'yue2.layout';
var SHEET_KEY = 'yue2.sheet';   // the take panel folded away, or not
// Set here, before the page is wired, which happens partway through this file.
var SHEET_KIND = { song: t('Song from a prompt'), cover: t('Cover of a recording'), instrumental: t('Instrumental') };
var Editor = { page: 'song', step: 0 };   // the editor window's page and step
var WIDTH_KEY = 'yue2.width';
var SPACE_KEY = 'yue2.space';
var FILTER_KEY = 'yue2.filter';
var KINDS_KEY = 'yue2.kinds';
var SEARCHES_KEY = 'yue2.searches';
var COMPARE_MOST = 6;   // takes the compare window holds

/* All or Starred, kept across a reload like the layout. */
function applyFilter(filter) {
  State.filter = filter === 'favourite' ? 'favourite' : 'all';
  Array.prototype.forEach.call(document.querySelectorAll('.filters [data-filter]'), function (chip) {
    chip.classList.toggle('active', chip.dataset.filter === State.filter);
  });
  try { localStorage.setItem(FILTER_KEY, State.filter); } catch (err) { /* private mode */ }
}

/* Song, Cover and Instrumental toggles: the kinds shown, none ticked meaning every kind.  Kept across a reload, and the
   same in every space. */
function applyKinds(kinds) {
  State.kinds = ['song', 'cover', 'instrumental'].filter(function (kind) { return (kinds || []).indexOf(kind) >= 0; });
  Array.prototype.forEach.call(document.querySelectorAll('.filters [data-takekind]'), function (chip) {
    var on = State.kinds.indexOf(chip.dataset.takekind) >= 0;
    chip.classList.toggle('active', on);
    chip.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  var group = document.querySelector('.filters .kinds');
  if (group) { group.classList.toggle('some', State.kinds.length > 0); }
  try { localStorage.setItem(KINDS_KEY, JSON.stringify(State.kinds)); } catch (err) { /* private mode */ }
}

/* Search: every word typed must appear in a take's title, style, lyrics or LoRA
   name. It looks through this space, or every space with the All spaces chip.
   The search starts empty on a reload; the last few are kept to pick from. */
function searchingEverywhere() {
  return !!(State.search && State.searchAll);
}

function spaceName(id) {
  var space = State.spaces.filter(function (s) { return s.id === id; })[0];
  return space ? space.name : t('another space');
}

function recentSearches() {
  try {
    var got = JSON.parse(localStorage.getItem(SEARCHES_KEY) || '[]');
    return Array.isArray(got) ? got.filter(function (s) { return typeof s === 'string'; }) : [];
  } catch (err) {
    return [];
  }
}

/* Kept once it has found something, so a typo is not offered again. */
function rememberSearch(text) {
  text = (text || '').trim().replace(/\s+/g, ' ');
  if (!text) { return; }
  var kept = recentSearches().filter(function (s) { return s.toLowerCase() !== text.toLowerCase(); });
  kept.unshift(text);
  try { localStorage.setItem(SEARCHES_KEY, JSON.stringify(kept.slice(0, 8))); } catch (err) { /* private mode */ }
}

function paintSearchCount() {
  var wrap = $('take-search-wrap');
  if (!wrap) { return; }
  var on = !!State.search;
  wrap.classList.toggle('has-text', on || !!$('take-search').value);
  $('take-search-count').textContent = on ? t('{takesTotal} found', { takesTotal: State.takesTotal }) : '';
  paintTakesHeading();
  var all = $('search-all');
  if (all) {
    all.classList.toggle('hidden', !on);
    all.classList.toggle('active', State.searchAll);
  }
}

/* The recent searches, under the box while it has focus. Those that contain what
   is typed so far, and not the search already showing. */
function paintRecent() {
  var list = $('take-search-recent');
  var box = $('take-search');
  var typed = box.value.trim().toLowerCase();
  var items = recentSearches().filter(function (s) {
    var low = s.toLowerCase();
    return low !== typed && (!typed || low.indexOf(typed) !== -1);
  });
  State.recentPick = -1;
  if (document.activeElement !== box || !items.length) {
    list.classList.add('hidden');
    return;
  }
  list.innerHTML = '<div class="search-recent-head">' + t('Recent searches') + '</div>' +
    items.map(function (s, i) {
      return '<button type="button" class="search-recent-item" data-search="' + esc(s) + '" data-i="' + i + '">' + esc(s) + '</button>';
    }).join('') +
    '<button type="button" class="search-recent-clear" data-clear-recent="1">' + t('Clear recent searches') + '</button>';
  list.classList.remove('hidden');
}

function runSearch(text) {
  var search = (text || '').trim().replace(/\s+/g, ' ');
  if (search === State.search) { paintSearchCount(); return; }
  State.search = search;
  State.takesRaw = '';
  State.takeLimit = 300;
  clearPicked();
  paintSearchCount();
  loadTakes();
}

function wireSearch() {
  var box = $('take-search');
  if (!box) { return; }   // a page from before the search, on a new script
  var list = $('take-search-recent');
  var timer = null;
  var pick = function (text) {
    box.value = text;
    clearTimeout(timer);
    var search = text.trim().replace(/\s+/g, ' ');
    if (search === State.search) {
      if (State.takesTotal) { rememberSearch(search); }
    } else {
      State.rememberWhenFound = search;   // kept when its answer arrives, if it found any
    }
    runSearch(text);
    paintRecent();
  };
  box.addEventListener('input', function () {
    $('take-search-wrap').classList.toggle('has-text', !!box.value);
    clearTimeout(timer);
    timer = setTimeout(function () { runSearch(box.value); }, 250);
    paintRecent();
  });
  box.addEventListener('focus', paintRecent);
  box.addEventListener('blur', function () {
    if (State.search && State.takesTotal) { rememberSearch(State.search); }
    list.classList.add('hidden');
  });
  box.addEventListener('keydown', function (event) {
    var items = list.classList.contains('hidden') ? [] : list.querySelectorAll('.search-recent-item');
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      if (!items.length) { return; }
      event.preventDefault();
      // Down from the box goes to the first; past either end, back to the box.
      var next = State.recentPick + (event.key === 'ArrowDown' ? 1 : -1);
      State.recentPick = next < -1 ? items.length - 1 : (next >= items.length ? -1 : next);
      Array.prototype.forEach.call(items, function (item, i) { item.classList.toggle('on', i === State.recentPick); });
    } else if (event.key === 'Enter') {
      event.preventDefault();
      pick(State.recentPick >= 0 && items[State.recentPick] ? items[State.recentPick].dataset.search : box.value);
    } else if (event.key === 'Escape') {
      if (!list.classList.contains('hidden')) {
        list.classList.add('hidden');
      } else {
        box.value = '';
        clearTimeout(timer);
        runSearch('');
      }
    }
  });
  // Held on mousedown, so the box keeps its focus and the list is still there for the click.
  list.addEventListener('mousedown', function (event) { event.preventDefault(); });
  list.addEventListener('click', function (event) {
    var item = event.target.closest('[data-search]');
    if (item) { pick(item.dataset.search); return; }
    if (event.target.closest('[data-clear-recent]')) {
      try { localStorage.removeItem(SEARCHES_KEY); } catch (err) { /* private mode */ }
      paintRecent();
    }
  });
  $('take-search-clear').addEventListener('click', function () {
    box.value = '';
    clearTimeout(timer);
    runSearch('');
    box.focus();
  });
  if ($('search-all')) {
    $('search-all').addEventListener('click', function () {
      State.searchAll = !State.searchAll;
      State.takesRaw = '';
      clearPicked();
      paintSearchCount();
      loadTakes();
    });
  }
}

function applyLayout(mode) {
  State.layout = mode === 'comfy' ? 'comfy' : 'compact';
  var wide = State.layout === 'comfy';
  $('takes').classList.toggle('comfy', wide);
  // The two card sizes are icons side by side, the one on show lit.
  Array.prototype.forEach.call(document.querySelectorAll('.view-tools [data-layout]'), function (button) {
    var on = button.dataset.layout === State.layout;
    button.classList.toggle('active', on);
    button.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  try { localStorage.setItem(LAYOUT_KEY, State.layout); } catch (err) { /* private mode */ }
}

/* How wide the dashboard is. Wide fills the window and fits the most cards;
   fit centres the same 1500px column the app used before. Separate from the card
   size, so the two combine. */
function applyWidth(mode) {
  State.width = mode === 'fit' ? 'fit' : 'wide';
  var fit = State.width === 'fit';
  document.querySelector('main').classList.toggle('fit', fit);
  // An icon, lit while the takes fill the window; its tip says what a click does.
  var button = $('width-toggle');
  button.classList.toggle('active', !fit);
  button.setAttribute('aria-pressed', fit ? 'false' : 'true');
  button.title = fit
    ? t('Fill the window: the most cards at once')
    : t('A centred column, rather than the whole window');
  try { localStorage.setItem(WIDTH_KEY, State.width); } catch (err) { /* private mode */ }
}

function loadWidth() {
  var saved = null;
  try { saved = localStorage.getItem(WIDTH_KEY); } catch (err) { /* private mode */ }
  applyWidth(saved || 'wide');
}

function loadLayout() {
  var saved = null;
  try { saved = localStorage.getItem(LAYOUT_KEY); } catch (err) { saved = null; }
  applyLayout(saved === 'comfy' ? 'comfy' : 'compact');
  var filter = null;
  try { filter = localStorage.getItem(FILTER_KEY); } catch (err) { filter = null; }
  applyFilter(filter);
  var kinds = [];
  try { kinds = JSON.parse(localStorage.getItem(KINDS_KEY) || '[]'); } catch (err) { kinds = []; }
  applyKinds(Array.isArray(kinds) ? kinds : []);
}

function $(id) { return document.getElementById(id); }
function esc(text) {
  return String(text == null ? '' : text)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}
function secs(value) {
  if (!value && value !== 0) { return '--:--'; }
  var total = Math.round(value);
  var m = Math.floor(total / 60);
  var s = total % 60;
  return m + ':' + (s < 10 ? '0' : '') + s;
}
function age(ts) {
  var d = Math.floor(Date.now() / 1000 - ts);
  if (d < 60) { return t('just now'); }
  if (d < 3600) { return t('{n} min ago', { n: Math.floor(d / 60) }); }
  if (d < 86400) { return t('{n} h ago', { n: Math.floor(d / 3600) }); }
  return t('{n} d ago', { n: Math.floor(d / 86400) });
}
function initials(text) {
  var clean = String(text || '?').trim();
  return clean ? clean[0].toUpperCase() : '?';
}

async function api(path, options) {
  options = options || {};
  if (options.body && typeof options.body === 'string' && (!options.headers || !options.headers['Content-Type'])) {
    options.headers = Object.assign({}, options.headers, { 'Content-Type': 'application/json' });
  }
  var response = await fetch(path, options);
  if (!response.ok) {
    var detail = await response.text();
    try {
      var parsed = JSON.parse(detail);
      if (typeof parsed.detail === 'string') { detail = parsed.detail; }
      else if (Array.isArray(parsed.detail)) {
        detail = parsed.detail.map(function (item) { return (item.loc || []).slice(-1)[0] + ': ' + item.msg; }).join('; ');
      }
    } catch (err) { /* plain text */ }
    // The server writes English; the page shows its message in the page's language (i18n.js).
    throw new Error(tr(String(detail)).slice(0, 300));
  }
  var type = response.headers.get('content-type') || '';
  return type.indexOf('application/json') >= 0 ? response.json() : response.text();
}

/* ------------------------------------------------------------------ state */
/* A page loads its scripts once, and the app behind it can be updated and restarted while the
   page stays open: it then runs the old scripts against the new server, and what it does may no
   longer be what the server expects.  The state says which scripts a page loaded now would get,
   and a page whose own are different says so, in the header, until it is reloaded. */
var PAGE_ASSETS = (function () {
  var me = document.currentScript;
  var found = me && me.src ? me.src.match(/[?&]v=([^&#]+)/) : null;
  return found ? decodeURIComponent(found[1]) : null;
})();

function paintStalePage(assets) {
  if (!assets || !PAGE_ASSETS || assets === PAGE_ASSETS || $('reload-pill')) { return; }
  var right = document.querySelector('.topbar-right');
  if (!right) { return; }
  var pill = document.createElement('button');
  pill.id = 'reload-pill';
  pill.className = 'pill pill-wait reload';
  pill.textContent = t('Reload to update');
  pill.title = t('Yeufonic was updated after this page was opened. Reload the page to use the new version.');
  pill.addEventListener('click', function () { window.location.reload(); });
  right.insertBefore(pill, right.firstChild);
}

async function pollState() {
  try {
    // The tags of the options and settings this page holds: while they are unchanged the server leaves them out
    // (null), and they were most of every two-second answer (the LoRA catalogue with every learned style).
    var data = await api('/api/state?options_tag=' + encodeURIComponent(State.optionsTag || '') +
                         '&settings_tag=' + encodeURIComponent(State.settingsTag || ''));
    if (data.options) { State.optionsTag = data.options_tag || ''; } else if (data.options === null && State.options) { data.options = State.options; }
    if (data.settings) { State.settingsTag = data.settings_tag || ''; } else if (data.settings === null && State.settingSpec) { data.settings = State.settingSpec; }
    try { paintStalePage(data.assets); } catch (e) {}
    State.pictures = Boolean(data.pictures);
    // Made when asked for, whether or not each new take gets one by itself (a server from before says only that).
    State.canDraw = data.pictures_drawable === undefined ? Boolean(data.pictures) : Boolean(data.pictures_drawable);
    State.klein = data.klein || State.klein || null;
    paintKleinFallback();
    if (Boolean(data.pictures_possible) !== Boolean(State.picturesPossible)) {
      State.picturesPossible = Boolean(data.pictures_possible);
      try { paintSettingRequirements(); } catch (e) {}
    }
    var pill = $('engine-pill');
    var engine = data.engine;
    State.options = data.options || {};
    State.training = data.training || null;
    State.currentJob = data.current || null;
    State.gpu = engine.online ? engine.gpu || null : null;
    if ($('train-modal') && !$('train-modal').classList.contains('hidden')) { paintTrainMemory(); }
    // No way in to a workflow that is switched off. Here rather than at
    // wiring time, because the options this reads arrive with the state, not before it.
    // Hidden rather than disabled: a greyed-out row invites a hunt for how to enable it.
    // Shown with or without training: without it (yue2.cpp, or training switched off) the window lists the installed
    // LoRAs alone, to look through, import and delete (showLoraLibrary).
    var corporaRow = $('menu-identities');
    if (corporaRow) { corporaRow.classList.remove('hidden'); }
    paintCorporaBadge();
    lockGpuControls();
    pill.title = '';
    if (engine.stuck) {
      // Its job thread died and it stayed up: it takes jobs and never runs them.
      pill.className = 'pill pill-off';
      pill.textContent = t('Engine needs a restart');
      pill.title = t('A job ran out of GPU memory and the engine stopped running jobs. Restart the engine; jobs wait until then.');
    } else if (engine.online && engine.compat && engine.compat.ok) {
      if (State.training) {
        pill.className = 'pill pill-wait';
        var vramInfo = '';
        var vramHover = '';
        if (engine.gpu && typeof engine.gpu.vram_free === 'number') {
          var freeGb = Math.max(0, engine.gpu.vram_free / 1073741824);
          if (engine.gpu.vram_total) {
            var usedGb = Math.max(0, (engine.gpu.vram_total - engine.gpu.vram_free) / 1073741824);
            var totalGb = Math.round(engine.gpu.vram_total / 1073741824);
            vramInfo = ' \u00b7 ' + usedGb.toFixed(1).replace(/\.0$/, '') + ' / ' + totalGb + ' GB';
            vramHover = ' ' + t('({usedGb} GB used · {freeGb} GB free of {totalGb} GB VRAM)', { usedGb: usedGb.toFixed(1), freeGb: freeGb.toFixed(1), totalGb: totalGb });
          } else {
            vramInfo = ' ' + t('· {freeGb} GB free', { freeGb: Math.round(freeGb) });
          }
        }
        pill.textContent = t('Training LoRA{vramInfo}', { vramInfo: vramInfo });
        pill.title = t('LoRA “{value}” is training and holds the GPU{vramHover}. Click to view in Corpora.', { value: State.training.lora_name || t('custom'), vramHover: vramHover });
        pill.style.cursor = 'pointer';
      } else {
        pill.className = 'pill pill-on';
        pill.textContent = t('Engine ready{value}', { value: engine.gpu ? ' ' + t('· {n} GB free', { n: Math.round(engine.gpu.vram_free / 1073741824) }) : '' });
        pill.style.cursor = '';
      }
    } else if (engine.problem) {
      // The engine's start script found it cannot run (a driver too old for its PyTorch) and is waiting.
      pill.className = 'pill pill-off';
      pill.textContent = engine.problem.problem === 'driver' ? t('Engine can’t start: driver too old') : t('Engine can’t start');
      pill.title = tr(engine.problem.message || '');
    } else if (engine.starting) {
      // Up before the engine: the page opens early, and a job asked for now waits.
      pill.className = 'pill pill-wait';
      pill.textContent = t('Engine starting…');
    } else if (engine.online) {
      pill.className = 'pill pill-off';
      pill.textContent = t('Engine incompatible: {value}', { value: (engine.compat.missing || []).join(', ') || (engine.compat.notes || []).join('; ') });
    } else {
      pill.className = 'pill pill-off';
      pill.textContent = t('Engine offline');
    }
    State.stemsOptions = data.stems || State.stemsOptions || {};
    if (data.settings) { adoptSettings(data.settings); }
    if (data.version) { $('app-version').textContent = 'v' + data.version; }
    State.about = { version: data.version || '', build: data.build || '', branch: data.branch || '', model: data.model || '',
                    engine: data.engine_build || (State.about && State.about.engine) || null, modelSlow: Boolean(data.model_slow),
                    trainModel: data.train_model || '',
                    engineName: (data.engine && data.engine.kind !== 'comfyui' && data.engine.name) || '',
                    engineVersion: (data.engine && data.engine.version) || '' };
    paintSystemStats(data.system);
    paintUpdate(data.update);
    paintLLMStatus(data.llm_status);
    paintOptions();
    paintJob(data.current, data.queue || [], data.options);
    watchPlan();
  } catch (err) {
    paintSystemStats(null);
    $('engine-pill').className = 'pill pill-off';
    $('engine-pill').textContent = t('App unreachable');
  }
}

function paintSystemStats(sys) {
  var gpuEl = $('gpu-stat');
  var gpuText = $('gpu-stat-text');
  if (gpuEl && gpuText) {
    if (sys && typeof sys.gpu === 'number' && !isNaN(sys.gpu)) {
      gpuText.textContent = sys.gpu + '%';
      gpuEl.title = t('GPU usage: {gpu}%', { gpu: sys.gpu });
      gpuEl.classList.remove('hidden');
    } else {
      gpuEl.classList.add('hidden');
    }
  }
  var cpuEl = $('cpu-stat');
  var cpuText = $('cpu-stat-text');
  if (cpuEl && cpuText) {
    if (sys && typeof sys.cpu === 'number' && !isNaN(sys.cpu)) {
      cpuText.textContent = sys.cpu + '%';
      cpuEl.title = t('CPU usage: {cpu}%', { cpu: sys.cpu });
      cpuEl.classList.remove('hidden');
    } else {
      cpuEl.classList.add('hidden');
    }
  }
}

/* How the render reads the score.  The same six the server knows, by id. */
var INTERPRETATIONS = {
  standard: { name: t('Standard'), hint: t('YuE2’s usual reading of the score.') },
  tight: { name: t('Tight'), hint: t('More controlled and polished.') },
  loose: { name: t('Loose'), hint: t('Rougher and more spontaneous.') },
  settled: { name: t('Settled'), hint: t('Free to repeat a figure and sit in a groove.') },
  restless: { name: t('Restless'), hint: t('Keeps the parts moving and avoids repeating itself.') },
  wide: { name: t('Wide'), hint: t('Reaches for less obvious sounds.') }
};

function paintInterpretation() {
  var item = INTERPRETATIONS[$('interpretation').value] || INTERPRETATIONS.standard;
  $('interpretation-hint').textContent = item.hint;
  // What each option does, on the option itself, so it can be read before choosing it.
  Array.prototype.forEach.call($('interpretation').options, function (option) {
    var each = INTERPRETATIONS[option.value];
    if (each) { option.title = each.name + ': ' + each.hint; }
  });
}

/* The yue2.cpp engine renders, plans and transcribes; training, Gemma, pictures drawn here
   and the harmony control are the ComfyUI engine's.  What it lacks is said as that, not as
   something to fetch or rebuild. */
function cppEngine() {
  return Boolean(State.options && State.options.engine_kind === 'yue2cpp');
}

function paintOptions() {
  paintHarmony();
  if ($('adv-cfg-field')) { $('adv-cfg-field').classList.toggle('hidden', !State.options.cfg_available); }
  paintNoScore();
  paintInterpretation();
  var canInst = State.options.instrumental_available !== false;
  $('create-inst').disabled = !canInst;
  $('create-inst').title = canInst ? '' : (cppEngine()
    ? t('The instrumental LoRA is not in the LoRA folder. Run scripts/fetch-models.sh.')
    : t('The engine has no instrumental LoRA. Run scripts/fetch-models.sh, then restart the engine.'));
  var canWrite = State.options.lyrics_available !== false;
  var writeTitle = canWrite
    ? (WRITE.id ? t('Drafting lyrics in progress… Click to view status or stop') : t('Draft lyrics from a short description'))
    : (cppEngine() ? t('Gemma is not installed beside the yue2.cpp engine (scripts/fetch-models.sh --cpp --gemma). An external LLM, set up in Settings, can draft lyrics instead.')
      : t('The engine has no lyric writer. Run scripts/fetch-models.sh, then restart the engine.'));
  ['lyrics-write', 'lyrics-modal-write'].forEach(function (wid) {
    var wb = $(wid);
    if (!wb) { return; }
    wb.disabled = !canWrite;
    wb.title = writeTitle;
    if (canWrite) { wb.textContent = WRITE.id ? t('Drafting…') : t('Write lyrics'); }
  });
  var canRealaudio = State.options.realaudio !== false;
  $('realaudio').disabled = !canRealaudio;
  if (!canRealaudio) {
    $('realaudio').checked = false;
    $('realaudio-field').title = cppEngine() ? t('The Realaudio LoRA is not in the LoRA folder. Run scripts/fetch-models.sh.')
      : t('The engine has no Realaudio LoRA. Run scripts/fetch-models.sh, then restart the engine.');
  } else {
    var tip = t('Applies Mothersuperior v9 real-audio decoder LoRA for studio-grade acoustic clarity, frequency separation, and clean lead vocals.');
    $('realaudio-field').title = tip;
    var raw = null;
    try { raw = localStorage.getItem(FORM_KEY); } catch (e) {}
    if (!raw || raw.indexOf('"realaudio"') === -1) {
      $('realaudio').checked = true;
    }
  }
  paintStyleLoras();
}

/* The style LoRA picker: whatever the engine can load, minus the two the app
   applies itself.  A file tells us which halves it holds, so a strength that
   would do nothing is not offered. */
var LORA_KINDS = { both: t('score and sound'), planner: t('score only'), decoder: t('sound only'),
  other: t('not a YuE2 LoRA'), unknown: '' };

/* Every LoRA that belongs to one of the Identities.  Those have a control of
   their own, where both of their strengths now live, so offering them here as
   well would be the same file in two places with two sets of settings. */
/* LoRAs trained here, from a corpus. They are ordinary LoRAs and belong in the one
   list with the rest: the picker already carries a planner strength and a sound
   strength, which is everything the corpus screen used to offer separately. */
function corpusLoras() {
  var found = {};
  (Array.isArray(IDENTITIES_LIST) ? IDENTITIES_LIST : []).forEach(function (identity) {
    getIdentityLoRAs(identity).forEach(function (name) {
      found[name] = { trigger: identity.trigger_word || '', corpus: identity.name || '' };
    });
  });
  return found;
}

function loraCatalogue() {
  var mine = corpusLoras();
  return (State.options.loras || []).filter(function (item) {
    return item && !item.reserved && item.kind !== 'other';
  }).map(function (item) {
    var own = mine[item.name];
    if (!own) { return item; }
    var merged = {};
    for (var key in item) { merged[key] = item[key]; }
    merged.trigger = merged.trigger || own.trigger;
    merged.corpus = own.corpus;
    merged.title = merged.title || item.name;
    return merged;
  });
}

function loraKind(name) {
  var found = loraCatalogue().filter(function (item) { return item.name === name; })[0];
  return found ? found.kind : 'unknown';
}

/* A collection grows into dozens, and authors already name a set for what it
   is: mltnt_roots, chnsn_cabaret, slider-metal.  The word in front is the
   family, so the list groups itself without anything being hard-coded here.
   A family of one is no help to anyone, so those gather under Other. */
function loraFamily(name) {
  var head = name.replace(/\.safetensors$/i, '').split(/[-_]/)[0];
  return head.length > 1 ? head.toLowerCase() : 'other';
}

/* A named family is the set its author published, so two prefixes that share a
   name share a group: qwwl and drksf are one repository and belong together.
   Only the unnamed fall back to the word in the file name, and a lone one of
   those has nothing to head a group with. */
function loraGroupKey(item) {
  return item.family || loraFamily(item.name);
}

var LORA_CHECKPOINTS = t('Training checkpoints');

/* A training run's checkpoint (name_stepN) and the finished LoRA it belongs to. */
function loraCheckpoint(name) {
  var found = /^(.*)_step(\d+)\.safetensors$/i.exec(name || '');
  return found ? { parent: found[1] + '.safetensors', step: parseInt(found[2], 10) } : null;
}

function loraGroups(list) {
  var counts = {};
  list.forEach(function (item) {
    var key = loraGroupKey(item);
    counts[key] = (counts[key] || 0) + 1;
  });
  var groups = {};
  list.forEach(function (item) {
    var key = loraGroupKey(item);
    if (!item.family && counts[key] < 2) { key = 'other'; }
    (groups[key] = groups[key] || []).push(item);
  });
  return groups;
}

function paintStyleLoras() {
  var select = $('style-lora');
  if (!select) { return; }
  var list = loraCatalogue();
  $('style-lora-field').classList.remove('hidden');
  var chosen = select.value;
  var groups = loraGroups(list);
  // A run's checkpoints go under the LoRA they belong to, not in a heap of their
  // own: four runs came to 61 entries there. A previous run's go under its dated
  // LoRA the same way. Only one whose LoRA is gone stays where it was.
  var byName = {};
  list.forEach(function (item) { byName[item.name] = item; });
  var stepsOf = {};
  Object.keys(groups).forEach(function (key) {
    groups[key] = groups[key].filter(function (item) {
      var run = loraCheckpoint(item.name);
      if (!run || !byName[run.parent] || loraCheckpoint(run.parent)) { return true; }
      (stepsOf[run.parent] = stepsOf[run.parent] || []).push(item);
      return false;
    });
    if (!groups[key].length) { delete groups[key]; }
  });
  // Other goes last, and a training run's checkpoints just above it, under every
  // finished LoRA.  Their steps are counted, not spelt: 50 comes before 100.
  var rank = function (name) { return name === 'other' ? 2 : name === LORA_CHECKPOINTS ? 1 : 0; };
  var names = Object.keys(groups).sort(function (a, b) {
    return rank(a) - rank(b) || a.localeCompare(b);
  });
  if (groups[LORA_CHECKPOINTS]) {
    groups[LORA_CHECKPOINTS].sort(function (a, b) {
      return (a.title || a.name).localeCompare(b.title || b.name, undefined, { numeric: true });
    });
  }
  var option = function (item, parent) {
    var note = LORA_KINDS[item.kind] ? ' \u2014 ' + LORA_KINDS[item.kind] : '';
    // The author's own name for it beats a file name every time.
    var label = item.title || loraShortLabel(item.name);
    // On the option itself, so the list can be read before anything is chosen.
    var tip = [item.trigger ? t('Trigger: {trigger}', { trigger: item.trigger }) : '', plainNote(item.note), item.name]
      .filter(Boolean).join('\n\n');
    // A step keeps its full name here, for the picker's button, and a short one
    // for the menu, where its LoRA is the row above it.
    var step = parent ? ' data-parent="' + esc(parent) + '" data-short="step ' + loraCheckpoint(item.name).step + '"' : '';
    var searchHay = [label, item.name, item.trigger || '', item.family || ''].join(' ').toLowerCase();
    return '<option value="' + esc(item.name) + '" title="' + esc(tip) + '"' +
      ' data-title="' + esc(label) + '" data-kind="' + esc(item.kind || '') + '" data-search="' + esc(searchHay) + '"' +
      step + '>' + esc(label) + esc(note) + '</option>';
  };
  var withSteps = function (item) {
    var steps = (stepsOf[item.name] || []).slice().sort(function (a, b) {
      return loraCheckpoint(a.name).step - loraCheckpoint(b.name).step;
    });
    return option(item) + steps.map(function (step) { return option(step, item.name); }).join('');
  };
  select.innerHTML = '<option value="">' + t('None') + '</option>' + names.map(function (family) {
    var inner = groups[family].map(withSteps).join('');
    // One group and nothing to compare it with: the heading is noise.
    if (names.length < 2) { return inner; }
    // A named family is already its heading; an unnamed one is a bare file-name
    // prefix, and Other is a bag of odds and ends that must not borrow a name
    // from whichever of them happens to be first.
    var heading = family === 'other' ? t('Other')
      : (groups[family][0].family ? family : family.charAt(0).toUpperCase() + family.slice(1));
    return '<optgroup label="' + esc(heading) + '">' + inner + '</optgroup>';
  }).join('');
  // A remembered name waits here only until the list it names exists, and is
  // then spent.  Left in place it outlives the choice: the state poll repaints
  // this picker every couple of seconds, and would put the old LoRA back every
  // time None was chosen.
  if (!chosen && select.dataset.wanted) { chosen = select.dataset.wanted; }
  delete select.dataset.wanted;
  if (chosen) {
    select.value = chosen;
    var item = loraChosen();
    if (item && item.trigger) { State.loraTrigger = item.trigger; }
  }
  paintStyleLoraStrengths();
  paintLoraPicker();
}

/* A note is written for a web page, so it arrives with emphasis and code
   marks in it.  Nothing here renders those, and a stray asterisk reads as a
   mistake, so they come out. */
function plainNote(text) {
  return String(text || '')
    .replace(/\*\*/g, '').replace(/`/g, '')
    // A blank line is a paragraph and is kept; a single wrap is not and is not.
    .replace(/[ \t]*\n[ \t]*\n\s*/g, '\u0001')
    .replace(/\s*\n\s*/g, ' ')
    .replace(/\u0001/g, '\n')
    .trim();
}

/* The file name is what the engine wants, but not what anyone wants to read. */
function loraLabel(name) {
  return name.replace(/\.safetensors$/i, '').replace(/[_-]+/g, ' ');
}

/* Inside a family the shared word is already the heading above it. */
function loraShortLabel(name) {
  var label = loraLabel(name);
  var family = loraFamily(name);
  var head = label.split(' ')[0];
  return (head.toLowerCase() === family && label.indexOf(' ') > 0) ? label.slice(head.length + 1) : label;
}

/* A file name says nothing about what a LoRA does, so whatever its author
   wrote is shown under the picker, and the trigger word is shown as something
   to click, because it has to reach the style box to do anything. */
/* Training is offered when the engine image carries the trainer node pack and the
   app has TRAINING_ENABLED set, both the defaults. The server answers both in one
   flag, so the page never offers a button that would 501. */
function trainingAvailable() {
  return Boolean(State.options && State.options.training_available);
}

/* Is this one of ours?  A file trained by this app is labelled custom; one
   downloaded from elsewhere is not. */
function loraTrainedHere(name) {
  return Boolean(name && corpusLoras()[name]);
}

/* ------------------------------------------------------ Style LoRA picker
   The select stays the source of truth: every path that sets or reads the style
   LoRA goes through it, and this draws its groups as a menu that folds.  Which groups
   are open is remembered in the browser.  If drawing fails, the select is left in
   view and works as it always did. */
var LORA_OPEN_KEY = 'yue2.lora-groups';

function loraOpenGroups() {
  try { return JSON.parse(localStorage.getItem(LORA_OPEN_KEY) || '[]') || []; } catch (err) { return []; }
}

function saveLoraOpenGroups(list) {
  try { localStorage.setItem(LORA_OPEN_KEY, JSON.stringify(list)); } catch (err) { /* private mode */ }
}

function chosenLoraGroup() {
  var select = $('style-lora');
  var option = select && select.options[select.selectedIndex];
  return option && option.parentNode && option.parentNode.tagName === 'OPTGROUP' ? option.parentNode.label : null;
}

/* Shared compact SVGs for dropdown search headers, group chevrons and active checkmarks. */
var PICKER_SEARCH_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
var PICKER_CHEV_SVG = '<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';
var PICKER_CHECK_SVG = '<svg class="picker-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>';

function loraKindPillHtml(kind) {
  var text = LORA_KINDS[kind];
  if (!text || kind === 'other' || kind === 'unknown') { return ''; }
  var cls = kind === 'both' ? 'kind-both' : (kind === 'decoder' ? 'kind-decoder' : (kind === 'planner' ? 'kind-planner' : ''));
  return '<span class="kind-pill ' + cls + '">' + esc(text) + '</span>';
}

/* The picker's list, from the select: groups that fold, a LoRA's training checkpoints under its row, the kind of
   each, and the search.  `chosen` and `query` are the caller's (the editor's, or Jam's own); which groups are open
   is shared.  Returns { html, groupLabels, anyOpen, searching }. */
function loraMenuList(chosen, query) {
  var select = $('style-lora');
  if (!select) { return { html: '', groupLabels: [], anyOpen: false, searching: false }; }
  var open = loraOpenGroups();
  query = (query || '').trim().toLowerCase();
  var words = query ? query.split(/\s+/).filter(Boolean) : [];
  var searching = words.length > 0;
  var matches = function (option, groupLabel) {
    if (!searching) { return true; }
    var hay = ((option.dataset.search || option.textContent || '') + ' ' + (groupLabel || '')).toLowerCase();
    return words.every(function (w) { return hay.indexOf(w) >= 0; });
  };
  // A LoRA with a run's checkpoints folds them under its own row, remembered
  // with the groups as "steps:" and its name.
  var stepCount = {};
  Array.prototype.forEach.call(select.querySelectorAll('option[data-parent]'), function (option) {
    stepCount[option.dataset.parent] = (stepCount[option.dataset.parent] || 0) + 1;
  });
  var entry = function (option, flat, groupLabel) {
    var parent = option.dataset.parent;
    if (parent && !searching && open.indexOf('steps:' + parent) < 0) { return ''; }
    if (searching && !matches(option, groupLabel)) { return ''; }
    var isNone = option.value === '';
    var isSel = option.value === chosen;
    var count = stepCount[option.value];
    var stepsOpen = searching || open.indexOf('steps:' + option.value) >= 0;
    var toggle = count && !searching ? '<span class="lora-steps-toggle" role="button" aria-expanded="' + stepsOpen + '" data-steps="' +
      esc(option.value) + '" title="' + t('{value} the checkpoints its training run kept', { value: stepsOpen ? t('Hide') : t('Show') }) + '">' +
      (stepsOpen ? '\u25BE' : '\u25B8') + ' ' + tn(count, '{n} step', '{n} steps') + '</span>' : '';
    var title = parent ? option.dataset.short : (option.dataset.title || option.textContent);
    var pill = isNone || parent ? '' : loraKindPillHtml(option.dataset.kind);
    return '<div class="source-picker-item lora-item' + (flat ? ' flat' : '') + (parent ? ' lora-step' : '') +
      (isNone ? ' is-none' : '') + (isSel ? ' selected' : '') +
      '" role="option" data-value="' + esc(option.value) + '" title="' + esc(option.title || '') + '">' +
      '<span class="source-item-title">' + esc(title) + '</span>' + pill + toggle + (isSel ? PICKER_CHECK_SVG : '') + '</div>';
  };
  var groupLabels = [];
  var html = '';
  var shown = 0;
  Array.prototype.forEach.call(select.children, function (child) {
    if (child.tagName !== 'OPTGROUP') {
      if (child.value === '') {
        if (!searching) { html += '<div class="picker-none-wrap">' + entry(child, true, '') + '</div>'; }
        return;
      }
      var row = entry(child, true, '');
      if (row) { html += row; shown++; }
      return;
    }
    groupLabels.push(child.label);
    var matchingChildren = '';
    var matchingCount = 0;
    Array.prototype.forEach.call(child.children, function (option) {
      if (searching) {
        var r = entry(option, false, child.label);
        if (r) { matchingChildren += r; if (!option.dataset.parent) { matchingCount++; } }
      }
    });
    if (searching && !matchingChildren) { return; }
    var isOpen = searching || open.indexOf(child.label) >= 0;
    var totalCount = searching ? matchingCount : child.querySelectorAll('option:not([data-parent])').length;
    html += '<div class="lora-group" role="button" aria-expanded="' + isOpen + '" data-group="' + esc(child.label) + '">' +
      PICKER_CHEV_SVG + '<span class="group-label">' + esc(child.label) + '</span>' +
      '<span class="count">' + totalCount + '</span></div>';
    if (isOpen) {
      var rows = searching ? matchingChildren : Array.prototype.map.call(child.children, function (option) {
        return entry(option, false, child.label);
      }).join('');
      if (rows) {
        html += '<div class="picker-children">' + rows + '</div>';
        shown++;
      }
    }
  });
  if (searching && !shown) {
    html = '<div class="style-picker-empty muted">' + esc(t('No matching LoRAs')) + '</div>';
  }
  var anyOpen = groupLabels.some(function (g) { return open.indexOf(g) >= 0; });
  return { html: html, groupLabels: groupLabels, anyOpen: anyOpen, searching: searching };
}

/* A heading or a steps toggle in the list, folded or opened: `name` is a group's label or "steps:" and a LoRA's.
   Fold all: every group closed, or, when none is open, every group open. */
function toggleLoraGroup(name) {
  var open = loraOpenGroups();
  var at = open.indexOf(name);
  if (at >= 0) { open.splice(at, 1); } else { open.push(name); }
  saveLoraOpenGroups(open);
}

function foldAllLoraGroups() {
  var select = $('style-lora');
  var allGroups = select ? Array.prototype.map.call(select.querySelectorAll('optgroup'), function (g) { return g.label; }) : [];
  var open = loraOpenGroups();
  var anyOpen = allGroups.some(function (g) { return open.indexOf(g) >= 0; });
  saveLoraOpenGroups(anyOpen ? [] : allGroups);
}

function paintLoraPicker() {
  var select = $('style-lora');
  var picker = $('lora-picker');
  var menu = $('lora-picker-menu');
  if (!select || !picker || !menu) { return; }
  try {
    var chosen = select.value;
    var current = select.options[select.selectedIndex];
    var btnLabel = !chosen ? t('None') : (current && current.dataset.title ? current.dataset.title : (current ? current.textContent : t('None')));
    $('lora-picker-label').textContent = btnLabel;
    var built = loraMenuList(chosen, State.loraFilter);
    var html = built.html, groupLabels = built.groupLabels, anyOpen = built.anyOpen, searching = built.searching;
    var foldBtn = $('lora-fold-all');
    var listEl = menu.querySelector('.lora-picker-list');
    if (!$('lora-filter') || !listEl) {
      menu.innerHTML =
        '<div class="picker-search-bar">' +
          '<div class="picker-search-field">' + PICKER_SEARCH_SVG +
            '<input type="search" id="lora-filter" placeholder="' + esc(t('Search LoRAs…')) + '" aria-label="' + esc(t('Search LoRAs…')) + '" autocomplete="off" value="' + esc(State.loraFilter || '') + '" />' +
          '</div>' +
          '<button type="button" id="lora-fold-all" class="picker-fold-btn' + (groupLabels.length < 2 || searching ? ' hidden' : '') + '">' +
            esc(anyOpen ? t('Collapse all') : t('Expand all')) + '</button>' +
        '</div>' +
        '<div class="picker-scroll lora-picker-list" role="listbox">' + html + '</div>';
      menu.dataset.html = html;
    } else {
      if (foldBtn) {
        foldBtn.classList.toggle('hidden', groupLabels.length < 2 || searching);
        foldBtn.textContent = anyOpen ? t('Collapse all') : t('Expand all');
      }
      // The state poll repaints every few seconds; an unchanged list is left alone so
      // it does not jump under the pointer or steal focus from the search box.
      if (menu.dataset.html !== html) { listEl.innerHTML = html; menu.dataset.html = html; }
    }
    select.classList.add('hidden');
    picker.classList.remove('hidden');
  } catch (err) {
    select.classList.remove('hidden');
    picker.classList.add('hidden');
  }
}

function openLoraPicker() {
  var menu = $('lora-picker-menu');
  var btn = $('lora-picker-btn');
  closeSourcePicker();
  closeStylePicker();
  closePersonaPicker();
  State.loraFilter = '';
  if ($('lora-filter')) { $('lora-filter').value = ''; }
  // The group holding the current choice opens with the menu, so it is never hidden.
  var group = chosenLoraGroup();
  var open = loraOpenGroups();
  if (group && open.indexOf(group) < 0) { open.push(group); saveLoraOpenGroups(open); }
  // And a chosen checkpoint's LoRA opens its steps.
  var select = $('style-lora');
  var current = select && select.options[select.selectedIndex];
  var parent = current && current.dataset.parent;
  if (parent && open.indexOf('steps:' + parent) < 0) { open.push('steps:' + parent); saveLoraOpenGroups(open); }
  paintLoraPicker();
  // It sits near the bottom of the column, so it opens whichever way has the room.
  var box = btn.getBoundingClientRect();
  var panel = btn.closest('.panel');
  var bounds = panel ? panel.getBoundingClientRect() : { top: 0, bottom: window.innerHeight };
  var below = Math.min(bounds.bottom, window.innerHeight) - box.bottom;
  var above = box.top - Math.max(bounds.top, 0);
  var up = above > below;
  menu.classList.toggle('up', up);
  menu.style.maxHeight = Math.max(180, Math.min(380, (up ? above : below) - 12)) + 'px';
  menu.classList.remove('hidden');
  btn.setAttribute('aria-expanded', 'true');
  var selected = menu.querySelector('.selected');
  if (selected) { selected.scrollIntoView({ block: 'nearest' }); }
  if ($('lora-filter')) { $('lora-filter').focus({ preventScroll: true }); }
}

function closeLoraPicker() {
  var menu = $('lora-picker-menu');
  var btn = $('lora-picker-btn');
  if (!menu || !btn) { return; }
  menu.classList.add('hidden');
  btn.setAttribute('aria-expanded', 'false');
}

/* Whether the take in the editor is kept inside another.  Checkpoints makes a set of takes, as Variations and
   Try more do, and a take inside another has none of its own: it is taken out first. */
function editingTakeInside() {
  var id = selectedTakeId();
  var take = id ? (takeById(id) || (State.formTake && State.formTake.id === id ? State.formTake : null)) : null;
  return Boolean(take && take.parent_id);
}

/* The Checkpoints button: there for a LoRA, live when it has checkpoints and the take in the editor may have a
   set made from it.  Painted with the LoRA's note, and again whenever the take in the editor changes. */
function paintStepsButton(item) {
  var steps = $('lora-steps');
  if (!steps) { return; }
  if (item === undefined) { item = loraChosen(); }
  var hasSteps = Boolean(item) && loraSteps(item.name).length > 0;
  var inside = editingTakeInside();
  steps.classList.toggle('hidden', !item);
  steps.disabled = !hasSteps || inside;
  steps.title = !hasSteps ? t('This LoRA has no training checkpoints')
    : inside ? t('This take is kept inside another, and a take inside another has no set of its own. Take it out first, then try the checkpoints from it')
    : t('Render what this panel makes once on each training checkpoint of this LoRA, to compare them by ear');
}

function paintStyleLoraNote() {
  paintLoraPicker();
  var item = loraChosen();
  var download = $('lora-download');
  if (download) {
    download.classList.toggle('hidden', !item);
    download.href = item ? '/api/loras/' + encodeURIComponent(item.name) + '/download' : '#';
  }
  if ($('lora-delete')) { $('lora-delete').classList.toggle('hidden', !item); }
  paintStepsButton(item);
  if ($('lora-strengths')) { $('lora-strengths').classList.toggle('hidden', !item); }
  var label = document.querySelector('label[for="style-lora"]');
  if (label) {
    label.textContent = loraTrainedHere(item && item.name) ? t('Style LoRA — custom') : t('Style LoRA');
  }
  // The list is read from the engine, so a file added by hand needs a nudge. The app
  // looks again every five minutes; this is for when five minutes is too long.
  var hint = $('style-lora-hint');
  if (!item) {
    hint.innerHTML = t('Planner shapes what is played, Sound how it sounds.');
    return;
  }
  var parts = [];
  if (item.trigger) {
    parts.push(styleHas($('style').value, item.trigger)
      ? t('Trigger word <b>{trigger}</b> is in the style.', { trigger: esc(item.trigger) })
      : t('<b>{trigger}</b> goes in the style when you render.', { trigger: esc(item.trigger) }));
  }
  if (item.strengths) {
    var pair = t('Planner {planner} / Sound {sound}', { planner: Number(item.strengths.planner).toFixed(2), sound: Number(item.strengths.sound).toFixed(2) });
    // Off its saved pair (a take made at other strengths, or the sliders moved): offer
    // the way back, here rather than as another button in the row.
    var held = loraKind(item.name);
    var off = ((held === 'both' || held === 'planner') && Math.abs(Number($('style-lora-clip').value) - item.strengths.planner) > 0.004) ||
              ((held === 'both' || held === 'decoder') && Math.abs(Number($('style-lora-model').value) - item.strengths.sound) > 0.004);
    parts.push(off
      ? t('Saved: <b>{pair}</b>', { pair: pair }) + ' <button type="button" id="lora-use-saved" class="chip action compact" title="' + t('Put this LoRA’s saved strengths back on the sliders') + '">' + t('use') + '</button>'
      : t('Starts at <b>{pair}</b>.', { pair: pair }));
  }
  if (item.styles && item.styles.length) {
    parts.push(t('<b>Learned styles:</b> {stylesCount} corpus songs. Click any style chip under the Style box to write in that sound.', { stylesCount: item.styles.length }));
  }
  if (item.note) { parts.push(esc(plainNote(item.note)).replace(/\n/g, '<br>')); }
  // What the file needs to do anything, and whether it currently is.
  var kind = loraKind(item.name);
  // A file with both halves is the usual case and needs no remark.
  var holds = { planner: t('Planner only: Sound has no effect with this file.'),
                decoder: t('Sound only: Planner has no effect with this file.') }[kind];
  if (holds) { parts.push(holds); }
  var asleep = [];
  if ((kind === 'both' || kind === 'planner') && Number($('style-lora-clip').value) === 0) { asleep.push(t('Planner')); }
  if ((kind === 'both' || kind === 'decoder') && Number($('style-lora-model').value) === 0) { asleep.push(t('Sound')); }
  if (asleep.length) {
    parts.push(t('<b>{value} at 0.00</b>, so this file is doing nothing.', { value: asleep.join(' and ') }));
  }
  if (State.mode === 'inst') {
    var clipVal = Number($('style-lora-clip') ? $('style-lora-clip').value : 0);
    var harmVal = Number($('harmony') ? $('harmony').value : 0);
    if (clipVal > 0.70 || harmVal > 0) {
      var warnings = [];
      if (clipVal > 0.70) { warnings.push(t('Planner above 0.70 ({clipVal})', { clipVal: clipVal.toFixed(2) })); }
      if (harmVal > 0) { warnings.push(t('Varied harmony')); }
      parts.push('<span style="color: #f59e0b;">' + t('⚠️ <b>Instrumental note:</b> The instrumental model is already active on the planner. {value} can cause token conflicts during score planning. Recommended: <b>Planner ~0.50–0.60</b> with <b>Familiar</b> harmony.', { value: warnings.join(' and ') }) + '</span>');
    } else {
      parts.push(t('<b>Instrumental note:</b> with the instrumental model active, keeping style Planner around <b>0.50–0.60</b> avoids score planner conflicts.'));
    }
    if (loraTrainedHere(item.name)) {
      parts.push(t('<b>Sound texture:</b> Sound strength around <b>~0.55–0.60</b> applies the corpus acoustic texture cleanly.'));
    }
  } else if (loraTrainedHere(item.name) && !item.strengths && State.mode === 'cover') {
    parts.push(t('<b>In a cover</b>, keep Sound near 0.50: your recording sets the tune.'));
  }
  hint.innerHTML = parts.join('<br>');
}

/* The engine's list is read once, and looked at again every few minutes. A file
   added by hand can wait; this is for when it should not. */
async function reloadLoras() {
  var button = $('lora-reload');
  if (button) { button.textContent = t('Scanning…'); }
  try {
    var found = await api('/api/engine/reload-options', { method: 'POST' });
    await pollState();
    paintStyleLoras();
    statusLine(t('The engine lists {loras} LoRAs.', { loras: found.loras }), 'good');
  } catch (err) {
    statusLine(t('Could not read the engine’s list: {message}', { message: err.message }), 'bad');
  }
  if (button) { button.textContent = t('Rescan'); }
}

/* A strength of zero on a half the file does hold is the same as not choosing the
   file at all: it loads and multiplies by nothing.  saveForm stores a zero for a half
   a file cannot use, so choosing a file that needs that half brought the zero with
   it.  Choosing a file now wakes the strengths it can use, once, at the moment of
   choosing — never on a repaint, so a slider deliberately left at zero stays there. */
function wakeStyleLoraStrengths() {
  var name = $('style-lora').value;
  if (!name) { return; }
  var kind = loraKind(name);
  var hasPlanner = kind === 'both' || kind === 'planner' || kind === 'unknown';
  var hasSound = kind === 'both' || kind === 'decoder' || kind === 'unknown';
  var isInst = State.mode === 'inst';
  // A LoRA with strengths of its own starts at them.
  var item = loraChosen();
  if (item && item.strengths) {
    if (hasPlanner) { $('style-lora-clip').value = item.strengths.planner; }
    if (hasSound) { $('style-lora-model').value = item.strengths.sound; }
    return;
  }
  if (hasPlanner && (Number($('style-lora-clip').value) === 0 || (isInst && $('style-lora-clip').value === '1'))) {
    $('style-lora-clip').value = isInst ? 0.6 : 1;
  }
  if (hasSound && Number($('style-lora-model').value) === 0) {
    $('style-lora-model').value = isInst ? 0.6 : 1;
  }
}

/* One strength: an editable number and a slider that agree with each other.  A half
   the file does not hold has no number to edit, so the box goes empty and says why on
   hover; the note under the picker says it in words as well. */
function paintStrengthValue(sliderId, held, force) {
  var slider = $(sliderId);
  var box = $(sliderId + '-value');
  if (!slider || !box) { return; }
  box.disabled = !held;
  if (!held) {
    box.value = '';
    box.placeholder = '\u2014';
    box.title = t('This file holds no {value} half', { value: sliderId.indexOf('clip') >= 0 ? t('planner') : t('sound') });
    return;
  }
  // Skipped while the box has focus, so a half-typed number is not overwritten — but
  // not when the slider itself moved, which is the user saying the opposite.
  if (force || document.activeElement !== box) { box.value = Number(slider.value).toFixed(2); }
  box.title = t('Type an exact strength');
}

function setStrength(sliderId, value) {
  var slider = $(sliderId);
  if (!slider) { return; }
  var number = Number(value);
  if (!isFinite(number)) { return; }
  slider.value = String(Math.max(0, Math.min(3, number)));
  paintStyleLoraStrengths();
  saveForm();
}

function paintStyleLoraStrengths() {
  paintStyleLoraNote();
  paintPresets();
  var name = $('style-lora').value;
  var kind = name ? loraKind(name) : '';
  $('style-lora-strengths').classList.toggle('hidden', !name);
  if (!name) { return; }
  // A strength for a half the file does not hold is a control that lies.
  var hasPlanner = kind === 'both' || kind === 'planner' || kind === 'unknown';
  var hasSound = kind === 'both' || kind === 'decoder' || kind === 'unknown';
  $('style-lora-clip').disabled = !hasPlanner;
  $('style-lora-model').disabled = !hasSound;
  // The number beside each slider is editable: typing sets the slider; the slider updates the number.
  paintStrengthValue('style-lora-clip', hasPlanner);
  paintStrengthValue('style-lora-model', hasSound);
}

/* Adds the chosen LoRA to a request body, or nothing at all when none is
   chosen.  A strength whose half is missing from the file is sent as zero. */
/* A LoRA trained on captions that begin with its trigger does very little
   without it, and the app knows which word it needs, so the app puts it there.
   Choosing a different LoRA takes the old word out again; one already typed is
   left where it is. */
function removeStyleWord(text, word) {
  if (!word || !text) { return text || ''; }
  var w = word.trim().toLowerCase();
  var tags = text.split(',').map(function (t) { return t.trim(); }).filter(Boolean);
  var filtered = tags.filter(function (t) { return t.toLowerCase() !== w; });
  var joined = filtered.join(', ');
  if (styleHas(joined, w)) {
    joined = joined.replace(new RegExp('\\b' + w + '\\b', 'gi'), '');
  }
  return tidyStyle(joined);
}

function allKnownLoraTriggers() {
  var triggers = {};
  if (State.loraTrigger) {
    triggers[State.loraTrigger.trim().toLowerCase()] = true;
  }
  (loraCatalogue() || []).forEach(function (item) {
    if (item && item.trigger) {
      triggers[item.trigger.trim().toLowerCase()] = true;
    }
  });
  (Array.isArray(IDENTITIES_LIST) ? IDENTITIES_LIST : []).forEach(function (id) {
    if (id && id.trigger_word) {
      triggers[id.trigger_word.trim().toLowerCase()] = true;
    }
  });
  return Object.keys(triggers);
}

function applyLoraTrigger(trigger) {
  var style = $('style');
  if (!style) { return; }
  var text = style.value || '';
  var newTrigger = (trigger || '').trim().toLowerCase();

  // Strip any other known LoRA or identity trigger words currently in the style
  var known = allKnownLoraTriggers();
  known.forEach(function (t) {
    if (t && t !== newTrigger) {
      text = removeStyleWord(text, t);
    }
  });

  if (State.loraTrigger) {
    var prev = State.loraTrigger.trim().toLowerCase();
    if (prev && prev !== newTrigger) {
      text = removeStyleWord(text, prev);
    }
  }

  // Prepend new trigger word to the style text if specified and not already present
  if (newTrigger && !styleHas(text, newTrigger)) {
    text = tidyStyle(newTrigger + (text ? ', ' + text : ''));
  }

  text = tidyStyle(text);
  State.loraTrigger = trigger ? trigger.trim() : null;
  if (text !== style.value) {
    style.value = text;
    style.dataset.touched = '1';
    saveForm();
  }
}

/* Put a take's LoRA back in the picker.  Its style already carries the trigger
   word, so the word is remembered rather than inserted: nothing about the text
   changes, but choosing a different LoRA can still take the old one out. */
function showStyleLora(take) {
  var select = $('style-lora');
  if (!select) { return; }
  select.value = take.style_lora || '';
  select.dataset.wanted = take.style_lora || '';
  if (take.style_lora) {
    $('style-lora-model').value = take.style_lora_model === undefined ? 1 : take.style_lora_model;
    $('style-lora-clip').value = take.style_lora_clip === undefined ? 1 : take.style_lora_clip;
  }
  var item = loraChosen();
  State.loraTrigger = (item && item.trigger) || null;
  paintStyleLoraStrengths();
  saveForm();
}

function loraChosen() {
  var select = $('style-lora');
  if (!select || !select.value) { return null; }
  return loraCatalogue().filter(function (entry) { return entry.name === select.value; })[0] || null;
}

function withStyleLora(data) {
  var select = $('style-lora');
  if (!select || !select.value) { return data; }
  var item = loraChosen();
  if (item && item.trigger) {
    // A style typed or restored without it would render as if no LoRA were on.
    applyLoraTrigger(item.trigger);
    if (typeof data.style === 'string') { data.style = $('style').value; }
  }
  data.style_lora = select.value;
  data.style_lora_model = $('style-lora-model').disabled ? 0 : parseFloat($('style-lora-model').value);
  data.style_lora_clip = $('style-lora-clip').disabled ? 0 : parseFloat($('style-lora-clip').value);
  return data;
}

/* ============================================== who sings: voice cues in the lyrics */
/* A whole line in square brackets or parentheses that names a voice says who sings the lines
   under it: [male voice], [female voice], [both].  The server reads them (voices.py); this is
   the same reading, to know when to offer the tick. */
var VOICE_WORDS = {
  strong: /(^|[^\w])(male|female|masculine?|feminine?|masculin[eo]?|f[eé]minine?|femenin[ao]|m[aä]nnlich|weiblich)(?![\w])/i,
  weak: /(^|[^\w])(man|men|boy|boys|him|he|baritone|tenor|homme|hombre|mann|woman|women|girl|girls|her|she|soprano|alto|femme|mujer|frau)(?![\w])/i,
  both: /(^|[^\w])(both|duet|duo|together|unison|ensemble|tous les deux)(?![\w])/i,
  singing: /(^|[^\w])(voice|voices|vocal|vocals|sing|sings|singer|singers|singing|voix|voz|stimme)(?![\w])/i
};

function hasVoiceCues(lyrics) {
  return String(lyrics || '').split('\n').some(function (line) {
    var found = line.match(/^\s*(?:\[([^\]]*)\]|\(([^)]*)\))\s*$/);
    if (!found) { return false; }
    var square = found[1] !== undefined, text = square ? found[1] : found[2];
    var plain = square || VOICE_WORDS.singing.test(text);
    return VOICE_WORDS.strong.test(text) || (plain && (VOICE_WORDS.weak.test(text) || VOICE_WORDS.both.test(text)));
  });
}

/* The tick is offered once the lyrics have a cue, and the Score page's button where there are words to cue. */
function paintVoiceCues() {
  var words = State.mode !== 'inst';
  var wrap = $('voices-wrap'), button = $('fit-voices');
  if (wrap) { wrap.classList.toggle('hidden', !(words && $('lyrics') && hasVoiceCues($('lyrics').value))); }
  if (button) { button.style.display = words ? '' : 'none'; }
}

async function fitVoices() {
  var abc = $('abc').value;
  if (!abc.trim()) { statusLine(t('There is no score yet.'), 'bad'); return; }
  var button = $('fit-voices');
  button.disabled = true;
  try {
    var answer = await api('/api/voices/fit', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ abc: abc, lyrics: $('lyrics').value })
    });
    if (answer.changed) {
      $('abc').value = answer.abc;
      if ($('chart').textContent) { setChart(chordChart(answer.abc)); }
      syncEditor();
      statusLine(t('{message} Save the score, then render.', { message: tr(answer.message) }), 'good');
    } else {
      statusLine(answer.cues ? tr(answer.message) : t('The lyrics have no voice cues: put [male voice], [female voice] or [both voices] on a line above the words.'),
                 answer.cues ? 'good' : 'hint');
    }
  } catch (err) {
    statusLine(String((err && err.message) || err), 'bad');
  } finally {
    button.disabled = false;
  }
}

/* ============================================== advanced take settings (#32) */
var ADVANCED_DEFAULTS = {
  sampler_steps: 32,
  avoid: '',
  target_key: '',
  target_bpm: null,
  target_meter: '',        // Auto: the planner's own time signature
  max_abc_tokens: 8192,
  chord_hold_limit: 8,
  chord_outside_bonus: 0.0,
  chord_sections: null,
  follow_structure: null,
  voice_cues: 1,          // on for a new take; it only acts on lyrics that cue a voice
  target_lufs: -14.0,
  fade_out_seconds: 3.0,
  cfg_scale: 1.0,         // shown as 1.0; sent as null (the engine's own) unless changed
  sampling: null          // values set by hand over Plan variety and the Interpretation (#72); null follows them
};

/* ------------------------------------------------- sampling values set by hand (#72)
   A folded section at the foot of Advanced: the planner's four values and the music stage's four.  A blank box
   follows Plan variety (the planner) or the Interpretation (the music stage), and shows its value greyed; a value
   typed replaces that one alone.  The server checks the limits (jobs.clean_sampling) and sends each preset's values
   in its options. */
var SAMPLING_KEYS = ['temperature', 'top_p', 'top_k', 'repetition_penalty'];
var SAMPLING_STEPS = { temperature: 0.05, top_p: 0.01, top_k: 1, repetition_penalty: 0.005 };
var SAMPLING_LIMITS = { temperature: [0.1, 2.0], top_p: [0.1, 1.0], top_k: [1, 500], repetition_penalty: [1.0, 2.0] };
// What the engine cannot take at all (the ComfyUI nodes' own limits): refused, with the reason.
var SAMPLING_HARD = { temperature: [0.01, 5], top_p: [0.01, 1], top_k: [1, 32768], repetition_penalty: [0.01, 10] };

function samplingLimits() {
  return (State.options && State.options.sampling && State.options.sampling.limits) || SAMPLING_LIMITS;
}

/* The preset a stage follows now: Plan variety's for the planner, the Interpretation's for the music stage. */
function samplingPreset(stage) {
  var presets = (State.options && State.options.sampling) || {};
  if (stage === 'plan') {
    var variety = $('variety') ? $('variety').value : 'normal';
    return (presets.plan || {})[variety] || (presets.plan || {}).normal || {};
  }
  var interpretation = $('interpretation') ? $('interpretation').value : 'standard';
  return (presets.render || {})[interpretation] || (presets.render || {}).standard || {};
}

/* A take's values as an object, from its column's JSON or the form's object; null when none. */
function samplingObject(value) {
  if (!value) { return null; }
  if (typeof value === 'string') { try { value = JSON.parse(value); } catch (e) { return null; } }
  if (typeof value !== 'object') { return null; }
  var out = {};
  ['plan', 'render'].forEach(function (stage) {
    var given = value[stage];
    if (!given || typeof given !== 'object') { return; }
    var kept = {};
    SAMPLING_KEYS.forEach(function (key) { if (given[key] != null && given[key] !== '') { kept[key] = Number(given[key]); } });
    if (Object.keys(kept).length) { out[stage] = kept; }
  });
  return Object.keys(out).length ? out : null;
}

function samplingSection() {
  var box = $('adv-sampling');
  if (box) { return box; }
  var grid = document.querySelector('#advanced-take-modal .adv-grid');
  if (!grid) { return null; }
  var stage = function (name, title, note) {
    return '<div class="adv-sampling-stage">' +
      '<div class="adv-sampling-title">' + esc(title) + ' <span class="muted">' + esc(note) + '</span></div>' +
      '<div class="adv-sampling-row">' + SAMPLING_KEYS.map(function (key) {
        var limits = samplingLimits()[key] || SAMPLING_LIMITS[key];
        return '<label class="adv-sampling-box"><span>' + key + '</span>' +
          '<input type="number" data-stage="' + name + '" data-key="' + key + '" step="' + SAMPLING_STEPS[key] + '" min="' + limits[0] +
          '" max="' + limits[1] + '" inputmode="decimal"></label>';
      }).join('') + '</div></div>';
  };
  box = document.createElement('details');
  box.id = 'adv-sampling';
  box.className = 'adv-sampling';
  box.innerHTML =
    '<summary>' + esc(t('Sampling')) + ' <span class="muted">' + esc(t('(custom values)')) + '</span>' +
      '<span id="adv-sampling-on" class="adv-sampling-on hidden">' + esc(t('in use')) + '</span></summary>' +
    '<p class="hint">' + esc(t('A blank box follows Plan variety or the Interpretation, and shows its value. A value typed here replaces that one. Values far from the presets can make a score that will not render.')) + '</p>' +
    stage('plan', t('Writing the score'), t('(planner, follows Plan variety)')) +
    '<p class="hint adv-sampling-unused hidden" id="adv-sampling-unused">' + esc(t('Not used here: a cover, or an instrumental from a recording, plays the recording’s score, so nothing is planned.')) + '</p>' +
    stage('render', t('Performing it'), t('(music stage, follows the Interpretation)')) +
    '<div class="adv-sampling-foot"><span id="adv-sampling-bad" class="status bad"></span>' +
      '<button type="button" id="adv-sampling-reset" class="ghost">' + esc(t('Clear these')) + '</button></div>';
  grid.appendChild(box);     // the last of the grid, full width, so it scrolls with the rest
  Array.prototype.forEach.call(box.querySelectorAll('input[data-key]'), function (input) {
    // A value is kept as typed: one outside the limits is marked and named, and the server refuses it, rather than
    // the page changing it behind the person's back.
    input.addEventListener('input', function () { delete input.dataset.notice; paintSampling(); updateAdvancedButtonState(); saveForm(); });
    input.addEventListener('change', function () {
      var hard = ((State.options && State.options.sampling && State.options.sampling.hard) || SAMPLING_HARD)[input.dataset.key];
      if (holdToEngine(input, hard, input.dataset.key === 'top_k')) { updateAdvancedButtonState(); saveForm(); }
      paintSampling();
    });
  });
  $('adv-sampling-reset').addEventListener('click', function () {
    Array.prototype.forEach.call(box.querySelectorAll('input[data-key]'), function (input) { input.value = ''; });
    paintSampling(); updateAdvancedButtonState(); saveForm();
  });
  // The greyed values follow the two presets as they change.
  ['variety', 'interpretation'].forEach(function (id) { if ($(id)) { $(id).addEventListener('change', paintSampling); } });
  return box;
}

/* A value the engine would certainly refuse (past its hard limit, or a fraction where it takes whole numbers) is set,
   once the box is left, to the nearest it takes, and the box says so; a value merely unusual is never touched.
   Returns the notice, or '' when the value stood. */
function holdToEngine(box, hard, whole) {
  var value = parseFloat(box.value);
  delete box.dataset.notice;
  if (box.value.trim() === '' || isNaN(value)) { return ''; }
  var held = Math.min(hard[1], Math.max(hard[0], value));
  if (whole) { held = Math.round(held); }
  if (held === value) { return ''; }
  box.value = String(held);
  var notice = held !== value && (value > hard[1]) ? t('set to {value}: the most the engine takes', { value: held })
    : value < hard[0] ? t('set to {value}: the least the engine takes', { value: held })
    : t('set to {value}: the engine takes whole numbers', { value: held });
  box.dataset.notice = notice;
  return notice;
}

/* The other Advanced numbers: each one's usual range (the one its row names) and its hard limits (what the server
   takes, main.AdvancedRenderSettingsMixin).  Outside the usual range the box is amber and its hint says so, and the
   value is used as typed; past a hard limit it is red with the reason, and the server refuses it.  Never changed. */
var ADV_NUMBERS = {
  'adv-sampler-steps': { usual: [16, 64], hard: [1, 10000], whole: true },
  'adv-target-bpm': { usual: [40, 240], hard: [1, 999], whole: true },
  'adv-max-abc-tokens': { usual: [512, 8192], hard: [1, 8192], whole: true },
  'adv-chord-hold-limit': { usual: [1, 32], hard: [0, 64], whole: true },
  'adv-chord-outside-bonus': { usual: [0, 10], hard: [0, 20] },
  'adv-target-lufs': { usual: [-24, -6], hard: [-70, 0] },
  'adv-fade-out-seconds': { usual: [0.5, 15], hard: [0.1, 60] }
};

function paintAdvancedFlags() {
  Object.keys(ADV_NUMBERS).forEach(function (id) {
    var box = $(id);
    if (!box) { return; }
    var rule = ADV_NUMBERS[id];
    var row = box.closest ? box.closest('.adv-row') : null;
    var hint = row ? row.querySelector('label .muted') : null;
    if (hint && hint.dataset.usual == null) { hint.dataset.usual = hint.textContent; }
    var value = parseFloat(box.value);
    var typed = box.value.trim() !== '';
    var why = '', odd = false;
    var notice = box.dataset.notice || '';
    if (typed && isNaN(value)) { why = t('must be a number'); }
    else if (typed && (value < rule.hard[0] || value > rule.hard[1])) { why = t('must be between {low} and {high}', { low: rule.hard[0], high: rule.hard[1] }); }
    else if (typed && rule.whole && value !== Math.round(value)) { why = t('must be a whole number'); }
    else if (typed && (value < rule.usual[0] || value > rule.usual[1])) { odd = true; }
    box.classList.toggle('bad', Boolean(why));
    box.classList.toggle('warn', odd);
    if (hint) {
      hint.textContent = why || notice || (odd ? t('outside the usual {low}–{high}, used as typed', { low: rule.usual[0], high: rule.usual[1] }) : hint.dataset.usual);
      hint.classList.toggle('flagged', odd || Boolean(notice));
      hint.classList.toggle('refused', Boolean(why));
    }
  });
}

/* Follow the style/CFG past what an engine takes: the box is marked and its hint says so, and the value is still
   sent as typed.  Below 0 nothing takes it, and the server refuses it. */
function paintCfgFlag() {
  var box = $('adv-cfg-scale');
  if (!box) { return; }
  var hint = box.parentNode && box.parentNode.querySelector('label .muted');
  if (hint && hint.dataset.usual == null) { hint.dataset.usual = hint.textContent; }
  var value = parseFloat(box.value);
  var high = !isNaN(value) && value > 100, low = !isNaN(value) && value < 0;
  box.classList.toggle('warn', high);
  box.classList.toggle('bad', low);
  if (hint) {
    var notice = box.dataset.notice || '';
    hint.textContent = low ? t('below 0: no engine takes it') : notice || (high ? t('above 100: ComfyUI refuses it, yue2.cpp takes it') : hint.dataset.usual);
    hint.classList.toggle('flagged', high || Boolean(notice));
    hint.classList.toggle('refused', low);
  }
}

function readSampling() {
  var box = samplingSection();
  if (!box) { return null; }
  var out = {};
  Array.prototype.forEach.call(box.querySelectorAll('input[data-key]'), function (input) {
    var value = parseFloat(input.value);
    if (input.value.trim() === '' || isNaN(value)) { return; }
    out[input.dataset.stage] = out[input.dataset.stage] || {};
    out[input.dataset.stage][input.dataset.key] = value;
  });
  return Object.keys(out).length ? out : null;
}

function writeSampling(value) {
  var box = samplingSection();
  if (!box) { return; }
  var given = samplingObject(value) || {};
  Array.prototype.forEach.call(box.querySelectorAll('input[data-key]'), function (input) {
    var v = (given[input.dataset.stage] || {})[input.dataset.key];
    input.value = v != null ? String(v) : '';
  });
  // Opened when a take has values set, so they are seen; folded otherwise.
  box.open = Boolean(samplingObject(value));
  paintSampling();
}

/* A cover, and an instrumental from a recording, play the recording's score: nothing is planned, so the planner's
   values would do nothing.  Their boxes are greyed and say so, and are not sent. */
function samplingPlanUnused() {
  return State.mode === 'cover' || (typeof instFromRecording === 'function' && instFromRecording());
}

function paintSampling() {
  var box = $('adv-sampling');
  if (!box) { return; }
  var unused = samplingPlanUnused();
  Array.prototype.forEach.call(box.querySelectorAll('input[data-stage="plan"]'), function (input) { input.disabled = unused; });
  if ($('adv-sampling-unused')) { $('adv-sampling-unused').classList.toggle('hidden', !unused); }
  var presets = { plan: samplingPreset('plan'), render: samplingPreset('render') };
  // Two kinds of flag, and neither changes the value: one the sampler cannot take at all (red: the server refuses it,
  // saying why), and one merely outside the usual range (amber: it is used, for anyone experimenting).
  var refused = [], unusual = [];
  Array.prototype.forEach.call(box.querySelectorAll('input[data-key]'), function (input) {
    var key = input.dataset.key;
    var v = presets[input.dataset.stage][key];
    input.placeholder = v != null ? String(v) : '';
    var limits = samplingLimits()[key] || SAMPLING_LIMITS[key];
    var value = parseFloat(input.value);
    var typed = !input.disabled && input.value.trim() !== '';
    var why = '';
    var hard = ((State.options && State.options.sampling && State.options.sampling.hard) || SAMPLING_HARD)[key];
    if (typed && isNaN(value)) { why = t('{key} must be a number', { key: key }); }
    else if (typed && (value < hard[0] || value > hard[1])) { why = t('{key} must be between {low} and {high}', { key: key, low: hard[0], high: hard[1] }); }
    else if (typed && key === 'top_k' && value !== Math.round(value)) { why = t('{key} must be a whole number', { key: key }); }
    var odd = typed && !why && (value < limits[0] || value > limits[1]);
    input.classList.toggle('bad', Boolean(why));
    input.classList.toggle('warn', odd);
    if (why && refused.indexOf(why) < 0) { refused.push(why); }
    if (!why && input.dataset.notice) { unusual.push(key + ' ' + input.dataset.notice); }
    if (odd) {
      var said = t('{key} is outside the usual {low}–{high}: it may not plan or render', { key: key, low: limits[0], high: limits[1] });
      if (unusual.indexOf(said) < 0) { unusual.push(said); }
    }
  });
  var flag = $('adv-sampling-bad');
  if (flag) {
    flag.textContent = refused.concat(unusual).join('; ');
    flag.className = 'status ' + (refused.length ? 'bad' : 'warn');
  }
  var inUse = readSampling();
  if (inUse && unused) { delete inUse.plan; }
  if ($('adv-sampling-on')) { $('adv-sampling-on').classList.toggle('hidden', !(inUse && Object.keys(inUse).length)); }
}

function readAdvancedSettings() {
  if (!$('adv-sampler-steps')) { return Object.assign({}, ADVANCED_DEFAULTS); }
  // Every number is sent as typed: one outside its usual range is flagged (paintAdvancedFlags), and only the server
  // refuses one it cannot take.  A box left empty is its default.
  var typed = function (id, fallback) { var v = parseFloat($(id).value); return isNaN(v) ? fallback : v; };
  var steps = typed('adv-sampler-steps', ADVANCED_DEFAULTS.sampler_steps);
  var avoid = ($('adv-avoid').value || '').trim();
  var targetKey = ($('adv-target-key').value || '').trim();
  var targetBpm = typed('adv-target-bpm', null);
  var meter = $('adv-target-meter') ? $('adv-target-meter').value : '';
  if (['4/4', '2/4', '3/4', '6/8'].indexOf(meter) < 0) { meter = ''; }
  var tokens = typed('adv-max-abc-tokens', ADVANCED_DEFAULTS.max_abc_tokens);
  var hold = typed('adv-chord-hold-limit', ADVANCED_DEFAULTS.chord_hold_limit);
  var outside = typed('adv-chord-outside-bonus', ADVANCED_DEFAULTS.chord_outside_bonus);
  var sectionsRaw = $('adv-chord-sections') ? $('adv-chord-sections').value : '';
  var sections = sectionsRaw === '1' ? 1 : (sectionsRaw === '0' ? 0 : null);
  var follow = $('follow-structure') && $('follow-structure').checked ? 1 : null;
  // 0, not null, when it is off: null would be taken as "the default", which is on.
  var voiceCues = $('voice-cues') ? ($('voice-cues').checked ? 1 : 0) : ADVANCED_DEFAULTS.voice_cues;
  var lufs = typed('adv-target-lufs', ADVANCED_DEFAULTS.target_lufs);
  var fade = typed('adv-fade-out-seconds', ADVANCED_DEFAULTS.fade_out_seconds);
  // Used as typed: one above 100 is flagged (ComfyUI's node refuses it; yue2.cpp takes it), never changed.
  var cfg = $('adv-cfg-scale') ? parseFloat($('adv-cfg-scale').value) : NaN;
  cfg = isNaN(cfg) ? ADVANCED_DEFAULTS.cfg_scale : cfg;
  var sampling = readSampling();
  return {
    sampler_steps: steps,
    avoid: avoid,
    target_key: targetKey,
    target_bpm: targetBpm,
    target_meter: meter,
    max_abc_tokens: tokens,
    chord_hold_limit: hold,
    chord_outside_bonus: outside,
    chord_sections: sections,
    follow_structure: follow,
    voice_cues: voiceCues,
    target_lufs: lufs,
    fade_out_seconds: fade,
    cfg_scale: cfg,
    sampling: sampling
  };
}

function isAdvancedDirty() {
  var cur = readAdvancedSettings();
  return cur.sampler_steps !== ADVANCED_DEFAULTS.sampler_steps ||
    cur.avoid !== ADVANCED_DEFAULTS.avoid ||
    cur.target_key !== ADVANCED_DEFAULTS.target_key ||
    cur.target_bpm !== ADVANCED_DEFAULTS.target_bpm ||
    cur.target_meter !== ADVANCED_DEFAULTS.target_meter ||
    cur.max_abc_tokens !== ADVANCED_DEFAULTS.max_abc_tokens ||
    cur.chord_hold_limit !== ADVANCED_DEFAULTS.chord_hold_limit ||
    Math.abs(cur.chord_outside_bonus - ADVANCED_DEFAULTS.chord_outside_bonus) > 0.001 ||
    cur.chord_sections !== ADVANCED_DEFAULTS.chord_sections ||
    Math.abs(cur.target_lufs - ADVANCED_DEFAULTS.target_lufs) > 0.001 ||
    Math.abs(cur.fade_out_seconds - ADVANCED_DEFAULTS.fade_out_seconds) > 0.001 ||
    Math.abs(cur.cfg_scale - ADVANCED_DEFAULTS.cfg_scale) > 0.001 ||
    Boolean(cur.sampling);
}

function updateAdvancedButtonState() {
  var btn = $('btn-advanced-toggle');
  var dot = $('adv-active-dot');
  var resetBtn = $('adv-reset-btn');
  if (!btn) { return; }
  var dirty = isAdvancedDirty();
  if (dirty) {
    btn.classList.add('is-active');
    if (dot) { dot.classList.remove('hidden'); }
    btn.title = t('Advanced take settings (custom values active)');
    if (resetBtn) { resetBtn.disabled = false; }
  } else {
    btn.classList.remove('is-active');
    if (dot) { dot.classList.add('hidden'); }
    btn.title = t('Advanced take settings (all defaults)');
    if (resetBtn) { resetBtn.disabled = true; }
  }
}

function writeAdvancedSettings(data) {
  if (!$('adv-sampler-steps')) { return; }
  data = data || {};
  // Blank or unreadable (a take or a saved form can carry an empty value): the default, shown, not an empty box.
  var steps = Number(data.sampler_steps) >= 1 ? Number(data.sampler_steps) : ADVANCED_DEFAULTS.sampler_steps;
  $('adv-sampler-steps').value = steps;
  if ($('adv-sampler-steps-range')) { $('adv-sampler-steps-range').value = steps; }
  $('adv-avoid').value = data.avoid || '';
  // A key lock names the note; a take from before may have named a mode too (Am), which the plan never followed.
  var lockedKey = String(data.target_key || '').replace(/\s*(m|min|minor|maj|major)\s*$/i, '');
  $('adv-target-key').value = lockedKey;
  if ($('adv-target-key').value !== lockedKey) { $('adv-target-key').value = ''; }
  $('adv-target-bpm').value = data.target_bpm != null ? data.target_bpm : '';
  if ($('adv-target-meter')) { $('adv-target-meter').value = data.target_meter || ''; }
  $('adv-max-abc-tokens').value = data.max_abc_tokens != null ? data.max_abc_tokens : ADVANCED_DEFAULTS.max_abc_tokens;
  $('adv-chord-hold-limit').value = data.chord_hold_limit != null ? data.chord_hold_limit : ADVANCED_DEFAULTS.chord_hold_limit;
  $('adv-chord-outside-bonus').value = data.chord_outside_bonus != null ? data.chord_outside_bonus : ADVANCED_DEFAULTS.chord_outside_bonus;
  if ($('adv-chord-sections')) { $('adv-chord-sections').value = data.chord_sections === 1 ? '1' : (data.chord_sections === 0 ? '0' : ''); }
  if ($('follow-structure')) { $('follow-structure').checked = data.follow_structure === 1; }
  if ($('voice-cues')) { $('voice-cues').checked = (data.voice_cues == null ? ADVANCED_DEFAULTS.voice_cues : data.voice_cues) === 1; }
  $('adv-target-lufs').value = data.target_lufs != null ? data.target_lufs : ADVANCED_DEFAULTS.target_lufs;
  $('adv-fade-out-seconds').value = data.fade_out_seconds != null ? data.fade_out_seconds : ADVANCED_DEFAULTS.fade_out_seconds;
  if ($('adv-cfg-scale')) { $('adv-cfg-scale').value = data.cfg_scale != null ? data.cfg_scale : ADVANCED_DEFAULTS.cfg_scale; }
  paintCfgFlag();
  paintAdvancedFlags();
  writeSampling(data.sampling);
  updateAdvancedButtonState();
}

function resetAdvancedSettings() {
  var follow = $('follow-structure') && $('follow-structure').checked;    // lives under the lyrics, not in this window
  var voiceCues = $('voice-cues') && $('voice-cues').checked;             // and so does this
  writeAdvancedSettings(ADVANCED_DEFAULTS);
  if ($('follow-structure')) { $('follow-structure').checked = follow; }
  if ($('voice-cues')) { $('voice-cues').checked = voiceCues; }
  saveForm();
}

function loadAdvancedTakeSettings(take) {
  if (!take) {
    writeAdvancedSettings(ADVANCED_DEFAULTS);
    return;
  }
  writeAdvancedSettings({
    sampler_steps: take.sampler_steps != null ? take.sampler_steps : ADVANCED_DEFAULTS.sampler_steps,
    avoid: take.avoid || '',
    target_key: take.target_key || '',
    target_bpm: take.target_bpm != null ? take.target_bpm : null,
    target_meter: take.target_meter || '',
    max_abc_tokens: take.max_abc_tokens != null ? take.max_abc_tokens : ADVANCED_DEFAULTS.max_abc_tokens,
    chord_hold_limit: take.chord_hold_limit != null ? take.chord_hold_limit : ADVANCED_DEFAULTS.chord_hold_limit,
    chord_outside_bonus: take.chord_outside_bonus != null ? take.chord_outside_bonus : ADVANCED_DEFAULTS.chord_outside_bonus,
    chord_sections: take.chord_sections === 1 || take.chord_sections === 0 ? take.chord_sections : null,
    follow_structure: take.follow_structure === 1 ? 1 : null,
    voice_cues: take.voice_cues === 1 ? 1 : 0,      // a take from before the tick was made without it
    target_lufs: take.target_lufs != null ? take.target_lufs : ADVANCED_DEFAULTS.target_lufs,
    fade_out_seconds: take.fade_out_seconds != null ? take.fade_out_seconds : ADVANCED_DEFAULTS.fade_out_seconds,
    cfg_scale: take.cfg_scale != null ? take.cfg_scale : ADVANCED_DEFAULTS.cfg_scale,
    sampling: take.sampling || null
  });
}

function withAdvancedSettings(body) {
  var adv = readAdvancedSettings();
  body.sampler_steps = adv.sampler_steps;
  body.avoid = adv.avoid || null;
  body.target_key = adv.target_key || null;
  body.target_bpm = adv.target_bpm != null ? adv.target_bpm : null;
  body.target_meter = adv.target_meter || null;
  body.max_abc_tokens = adv.max_abc_tokens;
  body.chord_hold_limit = adv.chord_hold_limit;
  body.chord_outside_bonus = adv.chord_outside_bonus;
  body.chord_sections = adv.chord_sections;
  body.follow_structure = adv.follow_structure;
  body.voice_cues = adv.voice_cues;
  body.target_lufs = Math.abs(adv.target_lufs - ADVANCED_DEFAULTS.target_lufs) > 0.001 ? adv.target_lufs : null;
  body.fade_out_seconds = adv.fade_out_seconds;
  // Left at 1.0 it is the engine's own guidance (1.01 with no score), so it is sent only when changed, and only to
  // an engine that has it.
  var cfgOn = State.options && State.options.cfg_available;
  body.cfg_scale = cfgOn && Math.abs(adv.cfg_scale - ADVANCED_DEFAULTS.cfg_scale) > 0.001 ? adv.cfg_scale : null;
  // {} rather than nothing, so boxes cleared take a take's values away instead of keeping them.
  var sampling = adv.sampling ? JSON.parse(JSON.stringify(adv.sampling)) : {};
  if (samplingPlanUnused()) { delete sampling.plan; }      // nothing is planned: kept in the boxes, not sent
  body.sampling = sampling;
  return body;
}

function openAdvancedModal() {
  if ($('advanced-take-modal')) {
    paintSampling();
    updateAdvancedButtonState();
    $('advanced-take-modal').classList.remove('hidden');
    paintAdvancedDefaults(true);
  }
}

/* As the Sampling boxes show it: a box at its default is empty, showing the default muted as its placeholder, and
   reads as the default; a value the person set is bold.  A field's default is the value the page gives it (a
   select's, its first or marked option).  `settle` (on opening, and when a box is left) also empties a box typed
   back to its default; while typing it is left alone. */
function paintAdvancedDefaults(settle) {
  var modal = $('advanced-take-modal');
  if (!modal) { return; }
  Array.prototype.forEach.call(modal.querySelectorAll('input[type="number"]'), function (el) {
    var def = el.getAttribute('value');
    if (def === null || def === '') { return; }
    if (!el.placeholder) { el.placeholder = String(parseFloat(def)); }
    if (settle && el.value !== '' && Number(el.value) === Number(def) && document.activeElement !== el) { el.value = ''; }
  });
  Array.prototype.forEach.call(modal.querySelectorAll('input[type="number"], input[type="text"], select'), function (el) {
    var isDefault;
    if (el.tagName === 'SELECT') {
      var marked = Array.prototype.filter.call(el.options, function (o) { return o.defaultSelected; })[0] || el.options[0];
      isDefault = !marked || el.value === marked.value;
    } else if (el.value === '') {
      isDefault = true;
    } else {
      var def = el.getAttribute('value');
      isDefault = def !== null && def !== '' && Number(el.value) === Number(def);
    }
    el.classList.toggle('adv-default', isDefault);
    el.classList.toggle('adv-set', !isDefault);
  });
}

function closeAdvancedModal() {
  if ($('advanced-take-modal')) {
    $('advanced-take-modal').classList.add('hidden');
  }
}

function wireAdvancedSettings() {
  var toggleBtn = $('btn-advanced-toggle');
  var modal = $('advanced-take-modal');
  if (modal) {
    modal.addEventListener('input', function () { paintAdvancedDefaults(); });
    modal.addEventListener('change', function () { paintAdvancedDefaults(true); });
  }
  var closeBtn = $('adv-close-btn');
  var doneBtn = $('adv-done-btn');
  var resetBtn = $('adv-reset-btn');

  if (toggleBtn) {
    toggleBtn.addEventListener('click', function () {
      if (modal && !modal.classList.contains('hidden')) {
        closeAdvancedModal();
      } else {
        openAdvancedModal();
      }
    });
  }

  if (closeBtn) { closeBtn.addEventListener('click', closeAdvancedModal); }
  if (doneBtn) { doneBtn.addEventListener('click', closeAdvancedModal); }
  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      resetAdvancedSettings();
      updateAdvancedButtonState();
      paintAdvancedDefaults(true);
    });
  }

  if (modal) {
    modal.addEventListener('click', function (event) {
      if (backdropClick(event, modal)) { closeAdvancedModal(); }
    });
  }

  var syncRangeNum = function (rangeId, numId) {
    var r = $(rangeId);
    var n = $(numId);
    if (!r || !n) { return; }
    r.addEventListener('input', function () {
      n.value = r.value;
      updateAdvancedButtonState();
      saveForm();
    });
    n.addEventListener('input', function () {
      r.value = n.value === '' ? (n.getAttribute('value') || r.value) : n.value;   // emptied: back to the default
      updateAdvancedButtonState();
      saveForm();
    });
  };

  syncRangeNum('adv-sampler-steps-range', 'adv-sampler-steps');
  // Follow the style/CFG keeps what is typed; one the engine may refuse is flagged, not changed.
  if ($('adv-cfg-scale')) {
    $('adv-cfg-scale').addEventListener('input', function () { delete $('adv-cfg-scale').dataset.notice; paintCfgFlag(); });
    // Below 0 no engine takes it: set to 0, saying so.  Above 100 only ComfyUI refuses it, so it stands, flagged.
    $('adv-cfg-scale').addEventListener('change', function () {
      if (holdToEngine($('adv-cfg-scale'), [0, Infinity], false)) { updateAdvancedButtonState(); saveForm(); }
      paintCfgFlag();
    });
    paintCfgFlag();
  }
  Object.keys(ADV_NUMBERS).forEach(function (id) {
    var box = $(id);
    if (!box) { return; }
    box.addEventListener('input', function () { delete box.dataset.notice; paintAdvancedFlags(); });
    box.addEventListener('change', function () {
      if (holdToEngine(box, ADV_NUMBERS[id].hard, ADV_NUMBERS[id].whole)) {
        if (id === 'adv-sampler-steps' && $('adv-sampler-steps-range')) { $('adv-sampler-steps-range').value = box.value; }
        updateAdvancedButtonState(); saveForm();
      }
      paintAdvancedFlags();
    });
  });
  if ($('adv-sampler-steps-range')) { $('adv-sampler-steps-range').addEventListener('input', paintAdvancedFlags); }
  paintAdvancedFlags();

  var inputs = [
    'adv-sampler-steps', 'adv-avoid', 'adv-target-key', 'adv-target-bpm',
    'adv-max-abc-tokens', 'adv-chord-hold-limit',
    'adv-chord-outside-bonus', 'adv-chord-sections', 'follow-structure', 'voice-cues', 'adv-target-lufs', 'adv-fade-out-seconds',
    'adv-cfg-scale'
  ];
  inputs.forEach(function (id) {
    var el = $(id);
    if (!el) { return; }
    el.addEventListener('input', function () {
      updateAdvancedButtonState();
      saveForm();
    });
    if (el.tagName === 'SELECT') {
      el.addEventListener('change', function () {
        updateAdvancedButtonState();
        saveForm();
      });
    }
  });

  updateAdvancedButtonState();
}

/* The form survives a reload. Nothing here is precious, but losing a verse is annoying. */
var FORM_KEY = 'yue2.form.v1';
var FORM_FIELDS = ['title', 'style', 'lyrics', 'mode', 'seed', 'interpretation', 'max-duration', 'variety', 'harmony'];

/* The page's HTML is read once at start-up and the script on every load, so the
   box may not exist yet; then nothing is normalised, as before it was added. */
function normaliseWanted() {
  var box = $('normalise');
  return Boolean(box && box.checked);
}

function saveForm() {
  try {
    var data = {};
    FORM_FIELDS.forEach(function (id) { data[id] = $(id).value; });
    data.auto_render = $('auto-render').checked;
    data.seed_fixed = $('seed-fixed').checked;
    data.realaudio = $('realaudio').checked;
    data.normalise = normaliseWanted();
    data.source = $('source-select') ? $('source-select').value : '';
    data.style_lora = $('style-lora') ? $('style-lora').value : '';
    data.style_lora_model = $('style-lora-model') ? $('style-lora-model').value : '1';
    data.style_lora_clip = $('style-lora-clip') ? $('style-lora-clip').value : '1';
    data.lora_trigger = State.loraTrigger || '';
    data.left_take = selectedTakeId() || '';
    data.box_kind = Selection.boxKind;
    data.box_id = Selection.boxId || '';
    data.awaiting = awaitingPlanId() || '';
    data.structure = { kind: STRUCTURE.kind, sections: STRUCTURE.sections };
    data.song_plan = SONGPLAN.sections;
    data.feel = FEEL.value;
    data.ui_mode = State.mode;
    data.advanced = readAdvancedSettings();
    data.cap_typed = Boolean(State.capTyped);
    localStorage.setItem(FORM_KEY, JSON.stringify(data));
  } catch (err) { /* private mode, or storage full. Not worth a message. */ }
}

/* Cover, Song or Instrumental, as the page was left.  A song the first time: it needs nothing but words and a
   style, where a cover needs a recording first. */
function savedMode() {
  try {
    var mode = JSON.parse(localStorage.getItem(FORM_KEY) || '{}').ui_mode;
    return ['cover', 'song', 'inst'].indexOf(mode) >= 0 ? mode : 'song';
  } catch (err) { return 'song'; }
}

function loadForm() {
  var raw;
  try { raw = localStorage.getItem(FORM_KEY); } catch (err) { return; }
  if (!raw) { return; }
  var data;
  try { data = JSON.parse(raw); } catch (err) { return; }
  FORM_FIELDS.forEach(function (id) {
    if (typeof data[id] === 'string' && data[id]) { $(id).value = data[id]; }
  });
  paintVocals();
  if (typeof data.auto_render === 'boolean') { $('auto-render').checked = data.auto_render; }
  if (typeof data.seed_fixed === 'boolean') { $('seed-fixed').checked = data.seed_fixed; }
  if (typeof data.realaudio === 'boolean') { $('realaudio').checked = data.realaudio; }
  else { $('realaudio').checked = true; }
  if ($('normalise')) { $('normalise').checked = data.normalise === true; }
  // The list arrives from the server, so the name is held until it exists.
  if (typeof data.source === 'string') { State.wantedSource = data.source; }
  if (data.lora_trigger) { State.loraTrigger = data.lora_trigger; }
  if ($('style-lora')) {
    if (data.style_lora_model) { $('style-lora-model').value = data.style_lora_model; }
    if (data.style_lora_clip) { $('style-lora-clip').value = data.style_lora_clip; }
    // The list arrives with the options, so the name is held until it can be set.
    $('style-lora').dataset.wanted = data.style_lora || '';
  }
  if (data.style) { $('style').dataset.touched = '1'; }
  restoreSelection({ formTakeId: data.left_take || null, boxKind: data.box_kind || 'none',
                     boxId: data.box_id || null, awaiting: data.awaiting || null });
  if (FEELS[data.feel]) { FEEL.value = data.feel; }
  if (data.structure && Array.isArray(data.structure.sections)) {
    STRUCTURE.kind = ['free', 'sections', 'timed'].indexOf(data.structure.kind) >= 0 ? data.structure.kind : 'free';
    STRUCTURE.sections = data.structure.sections.filter(function (item) {
      return item && SECTIONS.indexOf(item.name) >= 0;
    }).map(function (item) { return { name: item.name, seconds: Math.max(4, Math.min(180, Number(item.seconds) || 20)) }; });
  }
  if (Array.isArray(data.song_plan)) {
    var kept = data.song_plan.filter(function (name) { return SONG_SECTIONS.indexOf(name) >= 0; });
    if (kept.length) { SONGPLAN.sections = kept; }
  }
  if (data.advanced) { writeAdvancedSettings(data.advanced); }
  else { updateAdvancedButtonState(); }
  State.capTyped = data.cap_typed === true;
}

/* A title from the first real lyric line. Section tags and genre tags do not count. */
function guessTitle(lyrics) {
  var lines = String(lyrics || '').split('\n');
  for (var i = 0; i < lines.length; i++) {
    var text = lines[i].trim();
    if (!text) { continue; }
    if (text.charAt(0) === '[' || text.charAt(0) === '(' || text.charAt(0) === '#') { continue; }
    return text.slice(0, 60);
  }
  return '';
}

/* ------------------------------------------------------------ lyrics editor */
function lyricsStats(text) {
  var lines = String(text || '').split('\n');
  var words = String(text || '').trim() ? String(text).trim().split(/\s+/).length : 0;
  return { lines: lines.length, words: words, chars: String(text || '').length };
}

function updateLyricsCount() {
  var stats = lyricsStats($('lyrics-big').value);
  $('lyrics-count').textContent = t('{words} words · {lines} lines · {chars} characters', { words: stats.words, lines: stats.lines, chars: stats.chars });
}

/* The score gets the same full size editor as the lyrics, for long ABC. */
function updateScoreCount() {
  var text = $('score-big').value;
  var bars = text.split('\n').length;
  $('score-count').textContent = t('{textCount} characters, {bars} lines', { textCount: text.length, bars: bars });
}

/* Three ways to read the score: the chord chart, real staves, and the lyrics
   with each section's chords. The lyrics view stops at the section on purpose:
   measured words per melody note runs from 0.41 to 1.25 between sections, so a
   word-by-word alignment would drift. */
/* Undo for the score text. A global chord replace cannot be undone by the browser,
   because setting .value directly drops its own history. Kept per editing session and
   reset when a different score is loaded. Typing runs coalesce; a replace does not. */
var SCORE_HISTORY_LIMIT = 120;
var scoreStack = { items: [], index: -1, at: 0, applying: false };

function pushScoreHistory(text) {
  if (scoreStack.applying) { return; }
  var now = Date.now();
  var top = scoreStack.items[scoreStack.index];
  if (top === text) { return; }
  // Coalesce a typing run, but never the entry the editor opened on, and never
  // when there is a redo tail to cut off.
  var atTip = scoreStack.index === scoreStack.items.length - 1;
  var smallEdit = atTip && scoreStack.index > 0 && typeof top === 'string' &&
                  Math.abs(top.length - text.length) <= 3 && now - scoreStack.at < 900;
  if (smallEdit) {
    scoreStack.items[scoreStack.index] = text;
  } else {
    scoreStack.items = scoreStack.items.slice(0, scoreStack.index + 1);
    scoreStack.items.push(text);
    if (scoreStack.items.length > SCORE_HISTORY_LIMIT) { scoreStack.items.shift(); }
    scoreStack.index = scoreStack.items.length - 1;
  }
  scoreStack.at = now;
  paintScoreHistory();
}

function scoreReset(text) {
  scoreStack.items = [text];
  scoreStack.index = 0;
  scoreStack.at = Date.now();
  paintScoreHistory();
}

/* The tempo lives in the score, as Q:1/4=. This edits that line, which is what the
   render follows: YuE2 keeps the tempo its plan carries, within a couple of BPM. */
function scoreTempo() {
  var match = /^Q:1\/4=(\d+)/m.exec($('score-big').value || '');
  return match ? parseInt(match[1], 10) : null;
}

function paintScoreTempo() {
  var field = $('score-tempo');
  if (!field || document.activeElement === field) { return; }
  var bpm = scoreTempo();
  field.value = bpm === null ? '' : String(bpm);
  field.disabled = ($('score-big').value || '').length < 20;
}

function setScoreTempo(bpm) {
  var box = $('score-big');
  var text = box.value || '';
  if (!text.trim() || !bpm) { return; }
  var line = 'Q:1/4=' + bpm;
  if (/^Q:1\/4=\d+/m.test(text)) {
    box.value = text.replace(/^Q:1\/4=\d+.*$/m, line);
  } else {
    // A score with no tempo line: put one under the note length, where ABC wants it.
    var lines = text.split('\n');
    var at = lines.findIndex(function (l) { return /^L:/.test(l.trim()); });
    lines.splice(at >= 0 ? at + 1 : 1, 0, line);
    box.value = lines.join('\n');
  }
  syncScoreFromBig();
}

function paintScoreHistory() {
  var canUndo = scoreStack.index > 0;
  var canRedo = scoreStack.index < scoreStack.items.length - 1;
  if ($('score-undo')) { $('score-undo').disabled = !canUndo; }
  if ($('score-redo')) { $('score-redo').disabled = !canRedo; }
  if ($('roll-undo-btn')) { $('roll-undo-btn').disabled = !canUndo; }
  if ($('roll-redo-btn')) { $('roll-redo-btn').disabled = !canRedo; }
}

function applyScoreHistory() {
  var text = scoreStack.items[scoreStack.index];
  scoreStack.applying = true;
  $('abc').value = text;
  $('score-big').value = text;
  $('abc').dispatchEvent(new Event('input'));
  scoreStack.applying = false;
  scoreStack.at = Date.now();
  paintScoreHistory();
  if (scoreView() === 'roll' && window.PianoRoll) {
    window.PianoRoll.loadAbc(text || '');
  }
}

function undoScore() {
  if (scoreStack.index <= 0) { return; }
  scoreStack.index -= 1;
  applyScoreHistory();
}

function redoScore() {
  if (scoreStack.index >= scoreStack.items.length - 1) { return; }
  scoreStack.index += 1;
  applyScoreHistory();
}

var SCORE_VIEW_KEY = 'yue2.scoreview';

function scoreView() {
  return State.scoreView || 'chart';
}

function abcSections(abc) {
  var sections = [];
  var current = null;
  var voice = null;
  (abc || '').split('\n').forEach(function (raw) {
    var line = raw.trim();
    if (!line) { return; }
    if (line.charAt(0) === '%') {
      current = { name: line.replace(/^%\s*/, ''), bars: [] };
      sections.push(current);
      return;
    }
    var v = line.match(/^V:\s*(\S+)/);
    if (v) { voice = v[1]; return; }
    if (!current) { current = { name: 'song', bars: [] }; sections.push(current); }
    if (voice !== 'Vocal' && voice !== 'Ins') { return; }
    line.split('|').forEach(function (chunk) {
      if (!chunk.trim()) { return; }
      var chords = chunk.match(/"([^"]+)"/g);
      current.bars.push(chords ? chords.map(function (c) { return c.replace(/"/g, ''); }) : []);
    });
  });
  return sections;
}

function sectionChords(section) {
  var out = [];
  section.bars.forEach(function (bar) {
    bar.forEach(function (chord) {
      if (out[out.length - 1] !== chord) { out.push(chord); }
    });
  });
  return out;
}

/* --------------------------------------------------------------- hearing a plan
   The Notation tab draws the score with abcjs, whose vendored build carries a
   synthesiser as well: it fetches one small MP3 per note it needs from
   /soundfonts/, plays the score, and writes the same score out as a MIDI file.
   Nothing here goes near the engine: it is the ABC in the box, as you edited it. */
var NOTATION = { synth: null, tune: null, tuned: null, tunedChords: null, transpose: 0, notes: 0,
                 playable: false, hasScore: false, empty: true, text: '', marked: [], sounds: null, message: '',
                 busy: false, at: -1, shift: 0, lead: 0, inserts: [], choice: null, fetching: 0,
                 tunedRange: null, preparing: false };
// The note samples are one file per key of a piano, A0 to C8.
var PIANO_LOW = 21, PIANO_HIGH = 108;

/* ------------------------------------------------- what each voice plays with
   A score names no instruments: YuE2 writes a melody, a second line and chord symbols.
   The style the take was made with does name them, so the preview reads it and plays
   each voice with something that fits instead of a piano throughout.  First match wins,
   so the list runs from the most particular word to the most general.  The number is a
   General MIDI program and the id is the sample set of that name (app/soundfonts.py);
   the score, the staves and the box are untouched — this is how the preview sounds. */
var PREVIEW_PIANO = { id: 'acoustic_grand_piano', label: t('piano'), program: 0, words: ['piano', 'keys', 'ballad'] };
var PREVIEW_INSTRUMENTS = [
  { id: 'distortion_guitar', label: t('distorted guitar'), program: 30,
    words: ['distortion', 'distorted', 'heavy metal', 'hard rock', 'punk', 'grunge', 'metal'] },
  { id: 'overdriven_guitar', label: t('overdriven guitar'), program: 29, words: ['overdriven', 'fuzz', 'garage'] },
  { id: 'acoustic_guitar_nylon', label: t('nylon guitar'), program: 24,
    words: ['nylon', 'classical guitar', 'flamenco', 'spanish guitar'] },
  { id: 'acoustic_guitar_steel', label: t('steel guitar'), program: 25,
    words: ['acoustic guitar', 'fingerpick', 'fingerpicking', 'strummed', 'unplugged', 'singer-songwriter'] },
  { id: 'banjo', label: t('banjo'), program: 105, words: ['banjo', 'bluegrass'] },
  { id: 'violin', label: t('violin'), program: 40, words: ['violin', 'fiddle'] },
  { id: 'cello', label: t('cello'), program: 42, words: ['cello'] },
  { id: 'string_ensemble_1', label: t('strings'), program: 48,
    words: ['string', 'orchestral', 'orchestra', 'chamber', 'cinematic', 'baroque'] },
  { id: 'brass_section', label: t('brass'), program: 61,
    words: ['brass', 'trumpet', 'trombone', 'horn section', 'big band'] },
  { id: 'alto_sax', label: t('saxophone'), program: 65, words: ['sax'] },
  { id: 'flute', label: t('flute'), program: 73, words: ['flute', 'whistle', 'recorder'] },
  { id: 'marimba', label: t('marimba'), program: 12, words: ['marimba', 'kalimba', 'mallet'] },
  { id: 'vibraphone', label: t('vibraphone'), program: 11, words: ['vibraphone', 'glockenspiel', 'xylophone', 'bells'] },
  { id: 'drawbar_organ', label: t('organ'), program: 16, words: ['organ', 'hammond', 'gospel', 'church'] },
  { id: 'electric_piano_1', label: t('electric piano'), program: 4,
    words: ['rhodes', 'wurlitzer', 'electric piano', 'lo-fi', 'lofi', 'lo fi'] },
  { id: 'pad_2_warm', label: t('warm pad'), program: 89, words: ['pad', 'ambient', 'atmospheric', 'shoegaze'] },
  { id: 'lead_2_sawtooth', label: t('synth lead'), program: 81,
    words: ['synth', 'synthesizer', 'electronic', 'edm', 'dance', 'techno', 'house'] },
  { id: 'electric_guitar_clean', label: t('clean guitar'), program: 27,
    words: ['electric guitar', 'jangly', 'jangle', 'twangy', 'guitar'] },
  PREVIEW_PIANO
];
// What plays the chord symbols, and their bass notes.
var PREVIEW_COMP = [
  { id: 'electric_piano_1', label: t('electric piano'), program: 4,
    words: ['rhodes', 'electric piano', 'lo-fi', 'lofi', 'lo fi', 'soul'] },
  { id: 'drawbar_organ', label: t('organ'), program: 16, words: ['organ', 'hammond', 'gospel', 'church'] },
  { id: 'pad_2_warm', label: t('warm pad'), program: 89, words: ['synth', 'electronic', 'ambient', 'dream pop'] },
  // The strummed ones come before the electric: "acoustic guitar" has "guitar" in it,
  // and a folk or country song wants the steel, not a clean electric.
  { id: 'acoustic_guitar_steel', label: t('steel guitar'), program: 25,
    words: ['acoustic guitar', 'folk', 'country', 'bluegrass', 'banjo', 'strummed', 'unplugged'] },
  { id: 'electric_guitar_clean', label: t('clean guitar'), program: 27,
    words: ['indie', 'rock', 'jangle', 'punk', 'grunge', 'guitar'] }
];
var PREVIEW_BASS = [
  { id: 'slap_bass_1', label: t('slap bass'), program: 36, words: ['slap', 'funk'] },
  { id: 'synth_bass_1', label: t('synth bass'), program: 38,
    words: ['synth', 'electronic', 'edm', 'dance', 'techno', 'house', 'hip hop', 'hip-hop'] },
  { id: 'acoustic_bass', label: t('upright bass'), program: 32, words: ['jazz', 'upright', 'double bass', 'swing'] },
  { id: 'electric_bass_pick', label: t('pick bass'), program: 34, words: ['pick', 'punk', 'rock'] }
];
var PREVIEW_BASS_DEFAULT = { id: 'electric_bass_finger', label: t('finger bass'), program: 33 };
/* The drums, when the style names them.  abcjs writes the part itself from one of
   these: a rhythm of hits and rests, then a pitch and a volume for each hit, scaled to
   fit a bar of the score's own metre.  C2 is a kick, D2 a snare, Gb2 a closed hi-hat,
   F#3 a ride — the usual general-MIDI drum numbers. */
var PREVIEW_DRUMS = [
  { id: 'club', label: t('drums'),
    words: ['dance', 'house', 'techno', 'edm', 'disco', 'electronic', 'trance', 'club', 'synth-pop', 'synthpop'],
    rhythm: 'd2d2d2d2d2d2d2d2', pitches: [36, 42, 36, 42, 36, 42, 36, 42],
    volumes: [104, 50, 100, 50, 104, 50, 100, 50] },
  { id: 'jazz', label: t('drums'), words: ['jazz', 'swing', 'bebop', 'big band', 'blues'],
    rhythm: 'd2d2d2d2d2d2d2d2', pitches: [51, 51, 38, 51, 51, 51, 38, 51],
    volumes: [70, 60, 90, 60, 70, 60, 90, 60] },
  { id: 'sparse', label: t('drums'),
    words: ['ballad', 'gentle', 'slow', 'soft', 'acoustic', 'singer-songwriter', 'lullaby', 'ambient'],
    rhythm: 'd2z2d2z2d2z2d2z2', pitches: [36, 38, 36, 38],
    volumes: [80, 76, 80, 76] },
  { id: 'backbeat', label: t('drums'), words: ['drum', 'percussion', 'breakbeat', 'shaker'],
    rhythm: 'd2d2d2d2d2d2d2d2', pitches: [36, 42, 38, 42, 36, 42, 38, 42],
    volumes: [100, 52, 104, 52, 100, 52, 104, 52] }
];
// Words that mean a kit or a drum machine is there.  A dance style rarely says "drums",
// and one that says "no drums" means it.
var PREVIEW_DRUM_WORDS = ['drum', 'percussion', 'breakbeat', 'beat', 'shaker', 'brushes', '808',
                          'house', 'techno', 'edm', 'dance', 'disco', 'trance', 'club',
                          'jazz', 'swing', 'bebop'];
var PREVIEW_NO_DRUMS = ['no drums', 'no percussion', 'without drums', 'drumless', 'no beat', 'unaccompanied'];

// A sung line wants a voice, and a style that asks for a choir gets one.
var PREVIEW_VOICE = { id: 'voice_oohs', label: t('voice'), program: 53 };
var PREVIEW_CHOIR = { id: 'choir_aahs', label: t('choir'), program: 52,
                      words: ['choir', 'choral', 'harmonies', 'backing vocals', 'vocal harmony'] };

function notationStyleText() { return (($('style') && $('style').value) || '').toLowerCase(); }

function notationMatch(list, style) {
  var found = null;
  list.some(function (item) {
    if (item.words.some(function (word) { return style.indexOf(word) >= 0; })) { found = item; return true; }
    return false;
  });
  return found;
}

/* Whether a voice has any notes in it — the Vocal voice of an instrumental is rests
   carrying the chords, and a stand-in for a singer would be wrong there. */
function notationVoiceHasNotes(text, name) {
  var inside = false;
  var lines = (text || '').split('\n');
  for (var i = 0; i < lines.length; i++) {
    var line = lines[i].trim();
    var voice = /^V:\s*(\w+)/.exec(line);
    if (voice) { inside = voice[1] === name; continue; }
    if (!inside || /^[A-Za-z]:/.test(line) || line.charAt(0) === '%') { continue; }
    var bare = line.replace(/"[^"]*"/g, ' ');
    if (/[A-Ga-g]/.test(bare)) { return true; }
  }
  return false;
}

/* What the preview will play, or null to leave it the piano it always was.  Nothing is
   guessed from the audio: this reads the style the take was made with, which is the
   only thing here that names instruments. */
function notationChoice(text, styleText) {
  var box = $('notation-instruments');
  var style = styleText !== undefined ? styleText : notationStyleText();
  if ((box && !box.checked) || !style) { return null; }
  var lead = notationMatch(PREVIEW_INSTRUMENTS, style);
  var comp = notationMatch(PREVIEW_COMP, style);
  var bass = notationMatch(PREVIEW_BASS, style);
  var drum = null;
  var drumless = PREVIEW_NO_DRUMS.some(function (word) { return style.indexOf(word) >= 0; });
  if (!drumless && PREVIEW_DRUM_WORDS.some(function (word) { return style.indexOf(word) >= 0; })) {
    drum = notationMatch(PREVIEW_DRUMS, style) || PREVIEW_DRUMS[PREVIEW_DRUMS.length - 1];
  }
  // A style can name only the backing — a jazz trio is its bass and its drums, with the
  // piano understood.  So the melody falls back to a piano rather than giving up on all
  // of it; only a style that names nothing we can play is left alone.
  if (!lead && !comp && !bass && !drum) { return null; }
  if (!lead) { lead = PREVIEW_PIANO; }
  if (!comp) { comp = PREVIEW_PIANO; }
  if (!bass) { bass = PREVIEW_BASS_DEFAULT; }
  var choir = notationMatch([PREVIEW_CHOIR], style) || null;
  var sung = notationVoiceHasNotes(text || (($('score-big') && $('score-big').value) || ''), 'Vocal');
  var voice = sung ? (choir || PREVIEW_VOICE) : null;
  var chordsOn = !$('notation-chords') || $('notation-chords').checked;
  var words = [];
  if (voice) { words.push(voice.label); }
  words.push(lead.label);
  if (drum) { words.push(drum.label); }
  if (chordsOn) { words.push(comp.label, bass.label); }
  return { voice: voice ? voice.program : null, voiceId: voice ? voice.id : null, voiceLabel: voice ? voice.label : '',
           lead: lead.program, leadId: lead.id, leadLabel: lead.label,
           chord: chordsOn ? comp.program : null, chordId: chordsOn ? comp.id : null, chordLabel: comp.label,
           bass: chordsOn ? bass.program : null, bassId: chordsOn ? bass.id : null, bassLabel: bass.label,
           // abcjs writes the drum part from this: a rhythm, then a pitch and a volume
           // for each of its hits.
           drumId: drum ? 'percussion' : null, drumBars: 1,
           drumPattern: drum ? [drum.rhythm].concat(drum.pitches, drum.volumes).join(' ') : null,
           words: words.filter(function (w, i) { return words.indexOf(w) === i; }).join(', ') };
}

/* What the preview can make of a score: how many notes it holds, and how far it has to
   shift to fit the piano's 88 keys.  A plan can carry a note outside them — a runaway
   one does — and one missing sample stops the whole preview, so the tune is moved by
   whole octaves until it fits.  The score is untouched: this is how it sounds here.
   No notes at all is a different answer from notes nothing can reach.

   The instruments are not all the same size — a bass stops at Gb5 and a voice at Gb6 —
   so the range to fit comes from the sets this score will play through, and a set that
   is not here yet is taken as a piano's.  The chord track's bass part is left out of it:
   abcjs writes that low by itself, and a bass's narrow range would otherwise drag a
   whole song down an octave. */
function notationFitRange() {
  var low = PIANO_LOW, high = PIANO_HIGH;
  var choice = NOTATION.choice;
  var ranges = (NOTATION.sounds && NOTATION.sounds.ranges) || {};
  var ids = choice ? [choice.voiceId, choice.leadId, choice.chordId] : ['acoustic_grand_piano'];
  ids.forEach(function (id) {
    var range = id ? ranges[id] : null;
    if (range && range.length === 2) { low = Math.max(low, range[0]); high = Math.min(high, range[1]); }
  });
  return high >= low ? { low: low, high: high } : { low: PIANO_LOW, high: PIANO_HIGH };
}

function notationPlayable(chordsOff) {
  var fit = notationFitRange();
  var flat = NOTATION.tune.setUpAudio({ chordsOff: chordsOff, midiTranspose: 0 });
  var pitches = [];
  var lo = 999, hi = -1;
  flat.tracks.forEach(function (track) {
    track.forEach(function (note) {
      if (typeof note.pitch !== 'number') { return; }
      pitches.push(note.pitch);
      lo = Math.min(lo, note.pitch);
      hi = Math.max(hi, note.pitch);
    });
  });
  if (!pitches.length) { return { notes: 0, shift: 0, fits: false, partial: false }; }
  var bestShift = 0;
  var bestInRange = -1;
  var exactFit = false;
  var shifts = [0, -12, 12, -24, 24, -36, 36];
  for (var i = 0; i < shifts.length; i++) {
    var cand = shifts[i];
    var cLo = lo + cand;
    var cHi = hi + cand;
    var inRange = 0;
    for (var j = 0; j < pitches.length; j++) {
      var p = pitches[j] + cand;
      if (p >= fit.low && p <= fit.high) {
        inRange += 1;
      }
    }
    if (cLo >= fit.low && cHi <= fit.high) {
      bestShift = cand;
      bestInRange = inRange;
      exactFit = true;
      break;
    }
    if (inRange > bestInRange) {
      bestInRange = inRange;
      bestShift = cand;
    }
  }
  return {
    notes: pitches.length,
    shift: bestShift,
    fits: true,
    partial: !exactFit
  };
}

/* The score as it is drawn, and where the lines the preview added went in.  It is drawn
   as it is written: filtering the header out lost the per-voice M: lines a plan uses for
   a change of metre.  Only an empty T: is filled, and each voice is told what to play;
   both are recorded, so a click on a note still finds its place in the box. */
function notationAbc() {
  var raw = ($('score-big') && $('score-big').value) || '';
  var lead = raw.length - raw.replace(/^\s+/, '').length;
  var title = (($('title') && $('title').value) || '').trim() || t('Score');
  var lines = raw.slice(lead).split('\n');
  var choice = notationChoice(raw);
  NOTATION.choice = choice;      // what the sounds and the hand-over read after this
  var out = [], inserts = [], at = -1, shift = 0, pos = 0, chars = 0, inBody = false, given = {};
  var hasTitle = lines.some(function (line) { return /^T:/.test(line); });
  function emit(line, injected) {
    // the line and the newline it brought, which is what the offsets have to take off
    if (injected) { inserts.push({ at: chars, len: line.length + 1 }); }
    out.push(line);
    chars += line.length + 1;
  }
  for (var i = 0; i < lines.length; i++) {
    var line = lines[i];
    var trimmed = line.trim();
    if (!hasTitle && (i === 0 || /^X:/.test(trimmed))) {
      // No title line at all: abcjs would call the tune Untitled.  It goes after X:.
      emit(line, false);
      pos += line.length + 1;
      at = pos;
      shift = ('T: ' + title + '\n').length;
      emit('T: ' + title, true);
      continue;
    }
    if (/^T:/.test(trimmed) && !line.slice(2).trim()) {
      var filled = 'T: ' + title;
      at = pos;
      shift = filled.length - line.length;
      line = filled;
    }
    if (/^K:/.test(trimmed)) {
      if (choice && choice.chord !== null) { emit('%%MIDI chordprog ' + choice.chord, true); }
      if (choice && choice.bass !== null) { emit('%%MIDI bassprog ' + choice.bass, true); }
      inBody = true;
    }
    emit(line, false);
    var voice = /^V:\s*(\w+)/.exec(trimmed);
    if (inBody && voice && choice && !given[voice[1]]) {
      var program = voice[1] === 'Vocal' ? choice.voice : choice.lead;
      if (program !== null && program !== undefined) { given[voice[1]] = true; emit('%%MIDI program ' + program, true); }
    }
    pos += lines[i].length + 1;
  }
  return { text: out.join('\n'), at: at, shift: shift, lead: lead, inserts: inserts };
}

/* Where a character in what is drawn came from in the box: the preview's own lines come
   back off, then the title that was filled in, then the blank space the drawing skipped. */
function notationSourceIndex(index) {
  var removed = 0;
  (NOTATION.inserts || []).forEach(function (ins) { if (ins.at < index) { removed += ins.len; } });
  var trimmed = index - removed - NOTATION.lead;
  if (NOTATION.at >= 0 && trimmed >= NOTATION.at) { trimmed -= NOTATION.shift; }
  return Math.max(0, trimmed + NOTATION.lead);
}

/* Clicking a note puts the cursor on the ABC it came from. */
function notationPickNote(abcelem) {
  var box = $('score-big');
  if (!box || !abcelem || typeof abcelem.startChar !== 'number' || typeof abcelem.endChar !== 'number') { return; }
  var start = notationSourceIndex(abcelem.startChar);
  var end = Math.max(start, notationSourceIndex(abcelem.endChar));
  try {
    box.focus();
    box.setSelectionRange(start, end);
  } catch (err) { /* a hidden box cannot take a selection */ }
}

function notationUnmark() {
  NOTATION.marked.forEach(function (el) { if (el && el.classList) { el.classList.remove('notation-playing'); } });
  NOTATION.marked = [];
}

function notationMark(event) {
  if (!event || !event.elements) { return; }
  notationUnmark();
  event.elements.forEach(function (group) {
    Array.prototype.forEach.call(group || [], function (el) {
      if (el && el.classList) { el.classList.add('notation-playing'); NOTATION.marked.push(el); }
    });
  });
}

var NOTATION_CURSOR = {
  // The first moment there is sound: until this fires the page is preparing the song.
  onStart: function () {
    NOTATION.preparing = false;
    notationPaintNote();
    // Two transports over one pair of speakers is unusable: the player stops.
    var main = $('audio');
    if (main && !main.paused) { main.pause(); }
  },
  onEvent: notationMark,
  onFinished: function () { NOTATION.preparing = false; notationUnmark(); notationPaintNote(); }
};

function notationNote(text) { NOTATION.message = text || ''; notationPaintNote(); }

/* The sample sets this score is about to use: what the style chose, or the piano when it
   chose nothing.  A set is fetched whole or not at all, so readiness is per instrument. */
function notationNeeded() {
  var choice = NOTATION.choice;
  var ids = choice ? [choice.voiceId, choice.leadId, choice.chordId, choice.bassId, choice.drumId]
                   : ['acoustic_grand_piano'];
  ids = ids.filter(function (id) { return Boolean(id); });
  return ids.filter(function (id, i) { return ids.indexOf(id) === i; });
}

function notationMissing() {
  var have = (NOTATION.sounds && NOTATION.sounds.installed) || [];
  return notationNeeded().filter(function (id) { return have.indexOf(id) < 0; });
}

function notationSoundSize(count) {
  var each = (NOTATION.sounds && NOTATION.sounds.megabytes) || 7;
  return each * (count === undefined ? notationMissing().length : count);
}

function notationSoundsReady() { return Boolean(NOTATION.sounds) && notationMissing().length === 0; }

function notationTransposeWords(shift) {
  var octaves = Math.abs(shift) / 12;
  if (shift < 0) {
    return tn(octaves, 'Played an octave lower, to fit what these instruments can play.', 'Played {n} octaves lower, to fit what these instruments can play.');
  }
  return tn(octaves, 'Played an octave higher, to fit what these instruments can play.', 'Played {n} octaves higher, to fit what these instruments can play.');
}

/* What the line beside the player says.  Everything here is worked out from the state
   as it is now: a message kept from an earlier look at the score would outlive it, and
   the line would go on saying a score has no notes while it plays.  NOTATION.message
   holds a failure only — a fetch that did not work, a file that would not write. */
function notationPaintNote() {
  var note = $('notation-note');
  if (!note) { return; }
  if (NOTATION.message) { note.textContent = NOTATION.message; return; }
  if (NOTATION.busy) {
    var many = notationMissing().length;
    note.textContent = many > 1
      ? t('Getting the note samples ({fetching} of {many})…', { fetching: NOTATION.fetching, many: many })
      : t('Getting the note samples…');
    return;
  }
  // Building the song for the first time takes a moment — a whole score is prepared as one
  // buffer before any of it sounds — and a control that looks dead while that happens reads
  // as broken.
  if (NOTATION.preparing) { note.textContent = t('Getting the preview ready…'); return; }
  if (NOTATION.empty) { note.textContent = ''; return; }        // the staves say "No score yet."
  if (!NOTATION.hasScore) { note.textContent = t('This score has no notes in it yet.'); return; }
  if (NOTATION.playable && NOTATION.partial) {
    note.textContent = t('Some notes exceed browser piano range. Use Studio Audio (SF2) for complete orchestral playback.');
    return;
  }
  if (!NOTATION.playable) {
    note.textContent = t('Some notes exceed browser piano range. Use Studio Audio (SF2) for complete orchestral playback.');
    return;
  }
  if (!notationSoundsReady()) {
    var short = notationMissing().length;
    note.textContent = t('Play, or Get the sounds, fetches {value} once — about {notationSoundSize} MB — and it works offline afterwards.', { value: short === 1 ? t('one instrument') : t('{short} instruments', { short: short }), notationSoundSize: notationSoundSize(short) });
    return;
  }
  var said = [];
  if (NOTATION.choice) { said.push(t('Played as {words}, from the style.', { words: NOTATION.choice.words })); }
  if (NOTATION.transpose) { said.push(notationTransposeWords(NOTATION.transpose)); }
  note.textContent = said.join(' ');
}

function notationPaintBar() {
  var ready = notationSoundsReady();
  var button = $('notation-sounds');
  if (button) {
    button.textContent = NOTATION.busy ? t('Getting the sounds…')
      : t('Get the sounds ({notationSoundSize} MB)', { notationSoundSize: notationSoundSize() });
    button.classList.toggle('hidden', ready);
    button.disabled = NOTATION.busy;
  }
  // The transport stays on screen from the first look: hiding it until the samples
  // arrive reads as controls that are missing rather than one step still to take.
  var widget = $('notation-audio');
  if (widget) { widget.classList.toggle('hidden', !NOTATION.hasScore); }
  notationPaintNote();
}

async function notationSoundsState() {
  try { NOTATION.sounds = await api('/api/soundfonts'); }
  catch (err) { NOTATION.sounds = null; }
  // The answer decides whether the controls are live and what can be played at all, so
  // the score is handed over first and the bar painted from what that settled.
  notationSetTune();
  notationPaintBar();
  return NOTATION.sounds;
}

async function notationGetSounds(thenPlay, thenAt) {
  if (NOTATION.busy) { return; }
  var missing = notationMissing();
  if (!missing.length) {
    if (thenPlay) { notationResume(thenAt || 0, true); }
    return;
  }
  NOTATION.busy = true;
  NOTATION.fetching = 0;
  notationNote('');
  notationPaintBar();
  try {
    for (var i = 0; i < missing.length; i++) {
      NOTATION.fetching = i + 1;
      notationPaintBar();
      await api('/api/soundfonts/' + encodeURIComponent(missing[i]) + '/download', { method: 'POST' });
    }
    NOTATION.message = '';      // whatever went wrong before, it is here now
    await notationSoundsState();
    notationSetTune();          // they are here now: hand the score over
    if (thenPlay) { notationResume(thenAt || 0, true); }
  } catch (err) {
    notationNote(t('Could not fetch the sounds: {message}', { message: err.message }));
  } finally {
    NOTATION.busy = false;
    notationPaintBar();
  }
}

/* Carry on from where the preview was.  Handing the score over stops it — that is how
   abcjs changes a tune — so playing resumes, and the place in the song comes back with
   it; one that was paused keeps its place instead. */
function notationResume(at, playing) {
  var synth = NOTATION.synth;
  if (!synth || !NOTATION.playable) { return; }
  if (playing) {
    NOTATION.preparing = true;
    notationPaintNote();
    var started = synth.play();
    if (started && typeof started.then === 'function') {
      started.then(function () { if (at) { synth.seek(at); } });
    }
  } else if (at) {
    synth.setProgress(at, 1);
    synth.seek(at);
  }
}

/* A tick-box changed: look at the score again, for the lines it plays and the samples
   it needs, and let it carry on rather than fall silent under the pointer. */
function notationRepaint() {
  var synth = NOTATION.synth;
  var playing = Boolean(synth && synth.isStarted);
  var at = synth ? (synth.percent || 0) : 0;
  renderNotationView();
  notationPaintBar();
  if (!playing && !at) { return; }
  if (!notationSoundsReady()) { notationGetSounds(playing, at); return; }
  notationResume(at, playing);
}

/* The score as a MIDI file: the two written voices, and, unless Chords is unticked,
   the part abcjs writes from the chord symbols, which is the only way the harmony
   reaches a DAW as notes. */
function notationMidiBytes(abc) {
  var options = notationPlayOptions();
  // The octave shift is only there to fit the sample sets: a DAW has no such limit, so
  // the file is written as the score stands.
  delete options.midiTranspose;
  delete options.soundFontUrl;
  // The file is written from the sequence that plays the preview (midiwrite.js), because abcjs's
  // own file writer garbles the drums and puts every instrument change on channel 1. A page
  // loaded before that script existed has no writer, and falls back to abcjs's.
  if (typeof writeMidi === 'function') {
    try {
      var tune = ABCJS.renderAbc('*', abc, {})[0];
      var meter = tune && tune.getMeterFraction ? tune.getMeterFraction() : null;
      var made = writeMidi(tune.setUpAudio(options), {
        meter: meter ? { num: meter.num, den: meter.den } : null,
        title: (($('title') && $('title').value) || '').trim()
      });
      if (made && made.length) { return made; }
    } catch (err) { /* fall through to abcjs's own writer */ }
  }
  options.midiOutputType = 'binary';
  var result = ABCJS.synth.getMidiFile(abc, options);
  var first = Array.isArray(result) ? result[0] : result;      // abcjs hands back [Uint8Array]
  if (first instanceof Uint8Array) { return first; }
  if (typeof first === 'string') { return new Uint8Array(first.split(',').map(Number)); }
  if (Array.isArray(first)) { return new Uint8Array(first); }
  if (first && first.data) { return new Uint8Array(first.data); }
  return null;
}

function notationDownloadMidi() {
  if (typeof ABCJS === 'undefined' || !ABCJS.synth || !ABCJS.synth.getMidiFile) { return; }
  var score = notationAbc();
  if (!score.text.trim()) { notationNote(t('There is no score to save yet.')); return; }
  var bytes = null;
  try { bytes = notationMidiBytes(score.text); } catch (err) { bytes = null; }
  if (!bytes || !bytes.length) { notationNote(t('This score could not be written as MIDI.')); return; }
  var name = (($('title') && $('title').value) || 'score').trim().toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'score';
  var url = URL.createObjectURL(new Blob([bytes], { type: 'audio/midi' }));
  var link = document.createElement('a');
  link.href = url;
  link.download = name + '.mid';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
}

async function initScoreSf2Select() {
  var sel = $('score-sf2-select');
  if (!sel) return;
  try {
    var data = await api('/api/soundfonts/sf2');
    sel.innerHTML = '';
    if (!data.soundfonts || data.soundfonts.length === 0) {
      var opt = document.createElement('option');
      opt.value = '';
      opt.textContent = t('(No .sf2 SoundFonts installed)');
      sel.appendChild(opt);
      sel.disabled = true;
      var hint = t('Place .sf2 files in data/models/soundfonts/sf2 to enable studio rendering');
      if ($('score-render-sf2')) $('score-render-sf2').title = hint;
      if ($('notation-render-sf2')) $('notation-render-sf2').title = hint;
      return;
    }
    sel.disabled = false;
    data.soundfonts.forEach(function (sf) {
      var opt = document.createElement('option');
      opt.value = sf.filename;
      opt.textContent = t('{name} ({size_mb}MB)', { name: sf.name, size_mb: sf.size_mb });
      if (sf.filename === data.selected) {
        opt.selected = true;
      }
      sel.appendChild(opt);
    });
    sel.onchange = function () {
      api('/api/soundfonts/sf2/select', {
        method: 'POST',
        body: JSON.stringify({ filename: sel.value })
      }).then(function () {
        var opt = sel.selectedOptions && sel.selectedOptions[0];
        statusLine(t('Active SoundFont set to {value}', { value: opt ? opt.textContent : sel.value }), 'ok');
      }).catch(function (err) {
        statusLine(t('Could not select SoundFont: {message}', { message: err.message }), 'bad');
      });
    };
  } catch (err) {
    sel.innerHTML = '<option value="">' + t('(SoundFonts unavailable)') + '</option>';
    sel.disabled = true;
  }
}

function studioScoreAbc() {
  var score = notationAbc();
  return (window.PianoRoll && scoreView() === 'roll')
    ? (window.PianoRoll.model ? window.serializeToAbc(window.PianoRoll.model) : '')
    : (score.text || ($('score-big') && $('score-big').value) || '');
}

async function renderScoreSf2() {
  // The button is a switch: pressed again, it puts the score back on the ordinary preview.
  if (STUDIO.mode) { studioModeOff(); return; }
  var abc = studioScoreAbc();

  if (!abc.trim()) {
    notationNote(t('There is no score to render yet.'));
    return;
  }

  var sel = $('score-sf2-select');
  var chosenSf2 = sel && sel.value ? sel.value : null;

  // The same score with the same SoundFont is already rendered: play that.
  var held = $('audio');
  if (STUDIO.url && STUDIO.abc === abc && STUDIO.sf2 === chosenSf2 && held &&
      (held.src || held.currentSrc || '').indexOf(STUDIO.url) >= 0) {
    if (window.PianoRoll && window.PianoRoll.isPlaying) { window.PianoRoll.stop(); }
    notationStop();
    STUDIO.mode = true;
    held.currentTime = 0;
    held.play().catch(function () {});
    paintRollStudio();
    return;
  }

  var btns = [$('score-render-sf2'), $('notation-render-sf2')].filter(Boolean);
  btns.forEach(function (b) { b.disabled = true; b.textContent = t('Rendering...'); });

  try {
    var bytes = null;
    try { bytes = notationMidiBytes(abc); } catch (e) { bytes = null; }
    if (!bytes || !bytes.length) {
      notationNote(t('Could not convert score to MIDI.'));
      return;
    }

    var binary = '';
    var len = bytes.byteLength;
    for (var i = 0; i < len; i++) {
      binary += String.fromCharCode(bytes[i]);
    }
    var b64 = window.btoa(binary);

    var res = await api('/api/score/render-sf2', {
      method: 'POST',
      body: JSON.stringify({ midi_base64: b64, sf2: chosenSf2 || undefined })
    });

    if (res.status === 'unavailable') {
      notationNote(tr(res.detail) || t('No SoundFonts installed. Place .sf2 files in data/models/soundfonts/sf2.'));
      return;
    }

    if (res.status === 'ok' && res.audio_url) {
      var audio = $('audio');
      if (audio) {
        if (window.PianoRoll && window.PianoRoll.isPlaying) { window.PianoRoll.stop(); }
        notationStop();
        State.audition = null;
        State.loadedId = null;
        audio.src = res.audio_url;
        STUDIO.url = res.audio_url;
        STUDIO.abc = abc;
        STUDIO.sf2 = chosenSf2;
        STUDIO.mode = true;
        audio.play().catch(function () {});
        var sfLabel = res.soundfont ? res.soundfont.replace(/_/g, ' ').replace(/\.sf2$/i, '') : 'SoundFont';
        npTitle(($('title') && $('title').value) || t('Score'));
        $('np-meta').textContent = t('Score (Studio Audio: {sfLabel})', { sfLabel: sfLabel });
        $('np-cover').className = 'np-cover grad-cover';
        if (res.peaks_url) {
          loadWave(res.audio_url, res.peaks_url);
        }
        notationNote(t('Playing studio audio rendered with {sfLabel}', { sfLabel: sfLabel }));
      }
    }
  } catch (err) {
    notationNote(t('Render failed: {value}', { value: err.message || err }));
  } finally {
    btns.forEach(function (b) {
      b.disabled = false;
      if (b.id === 'score-render-sf2') b.textContent = t('Studio Audio');
      else b.textContent = t('Studio Audio (SF2)');
    });
    paintRollStudio();
  }
}
window.renderScoreSf2 = renderScoreSf2;

/* Only one thing plays at a time.  Studio Audio runs through the main player, the roll and
   the notation preview each have a transport of their own, and starting any of them stops the
   others.  Studio Audio is a mode: while it is on its button is lit, and the roll's Play, Pause
   and seek controls act on the studio audio instead of the roll's own sounds. */
var STUDIO = { url: null, abc: null, sf2: null, mode: false };

function studioAudioPlaying() {
  var audio = $('audio');
  return !!(STUDIO.url && audio && !audio.paused && (audio.src || audio.currentSrc || '').indexOf(STUDIO.url) >= 0);
}

function paintStudioButtons() {
  ['score-render-sf2', 'notation-render-sf2'].forEach(function (id) {
    var el = $(id);
    if (!el) { return; }
    el.classList.toggle('active', STUDIO.mode);
    el.title = STUDIO.mode ? t('Studio audio is on. Press to go back to the ordinary preview')
                          : t('Render score with SoundFont via FluidSynth');
  });
  // The roll's own instrument is not what is heard while the studio audio plays.
  var sound = $('roll-sound-val');
  if (sound) {
    sound.disabled = STUDIO.mode;
    sound.title = STUDIO.mode ? t('Not used while studio audio is on') : t('Interactive piano roll preview instrument');
  }
}

function paintRollStudio() {
  var audio = $('audio');
  if (STUDIO.mode && !(STUDIO.url && audio && (audio.src || audio.currentSrc || '').indexOf(STUDIO.url) >= 0)) {
    STUDIO.mode = false;       // something else has taken the main player
  }
  if (window.PianoRoll && window.PianoRoll.followAudio) {
    // The roll's cursor follows the studio audio while it plays, and lets go when it stops.
    if (studioAudioPlaying()) { window.PianoRoll.followAudio(audio); }
    else { window.PianoRoll.stopFollowing(); }
  }
  paintStudioButtons();
  var btn = $('roll-play');
  if (!btn) { return; }
  if (STUDIO.mode) {
    var playing = studioAudioPlaying();
    btn.dataset.studio = '1';
    btn.textContent = playing ? t('⏸ Pause') : t('▶ Play');
    btn.title = playing ? t('Pause the studio audio (Space)') : t('Play the studio audio (Space)');
  } else if (btn.dataset.studio === '1') {
    delete btn.dataset.studio;
    var rolling = window.PianoRoll && window.PianoRoll.isPlaying;
    btn.textContent = rolling ? t('⏸ Pause') : t('▶ Play');
    btn.title = rolling ? t('Pause (Space)') : t('Play (Space)');
  }
}

function studioModeOff() {
  var audio = $('audio');
  STUDIO.mode = false;
  if (audio && !audio.paused && (audio.src || audio.currentSrc || '').indexOf(STUDIO.url || '\u0000') >= 0) { audio.pause(); }
  paintRollStudio();
}

window.studioAudio = {
  playing: studioAudioPlaying,
  mode: function () { return STUDIO.mode; },
  stop: studioModeOff,
  // The roll's Play button while the mode is on: pause or resume the studio audio.  False
  // when the mode is off, or the score has been edited since the render, and the roll plays.
  toggle: function () {
    if (!STUDIO.mode) { return false; }
    var audio = $('audio');
    if (!audio) { return false; }
    if (STUDIO.abc !== studioScoreAbc()) {
      studioModeOff();
      notationNote(t('The score has changed since the studio render, so this is the ordinary preview.'));
      return false;
    }
    if (studioAudioPlaying()) {
      audio.pause();
    } else {
      if (window.PianoRoll && window.PianoRoll.isPlaying) { window.PianoRoll.stop(); }
      notationStop();
      audio.play().catch(function () {});
    }
    return true;
  },
  // The roll's seek controls move the studio audio too.
  seekTick: function (tick) {
    var model = window.PianoRoll && window.PianoRoll.model;
    var audio = $('audio');
    if (!STUDIO.mode || !model || !audio) { return false; }
    var perBeat = Math.max(1, Math.round((model.unitLength || 16) / 4));
    audio.currentTime = Math.max(0, tick * (60 / (model.bpm || 120)) / perBeat);
    return true;
  },
  // Called by whatever is about to play: the main player and the notation preview give way.
  takeOver: function () {
    var audio = $('audio');
    if (audio && !audio.paused) { audio.pause(); }
    notationStop();
    paintRollStudio();
  }
};

function notationInit() {
  if (NOTATION.synth) { return NOTATION.synth; }
  if (typeof ABCJS === 'undefined' || !ABCJS.synth || !ABCJS.synth.SynthController || !$('notation-audio')) { return null; }
  NOTATION.synth = new ABCJS.synth.SynthController();
  NOTATION.synth.load('#notation-audio', NOTATION_CURSOR, {
    displayPlay: true, displayProgress: true, displayWarp: true, displayRestart: true, displayLoop: false
  });
  // abcjs's own words for these are not the app's: say what they do, in its voice.
  var words = { '.abcjs-midi-start': t('Play the score, or pause it'),
                '.abcjs-midi-reset': t('Back to the beginning'),
                '.abcjs-midi-progress-background': t('Click or drag to move through the score'),
                '.abcjs-midi-tempo': t('Speed of this preview only: the score keeps its own tempo') };
  Object.keys(words).forEach(function (selector) {
    var el = document.querySelector('#notation-audio ' + selector);
    if (el) { el.title = words[selector]; el.setAttribute('aria-label', words[selector]); }
  });
  // abcjs would run its own play and fail on samples that are not there yet, so the
  // first press fetches them and then starts: the transport is never a dead control.
  var holder = $('notation-audio');
  if (holder) {
    holder.addEventListener('click', function (event) {
      if (NOTATION.synth && !NOTATION.synth.isStarted) {
        if (window.PianoRoll && window.PianoRoll.isPlaying) { window.PianoRoll.stop(); }
        studioModeOff();
      }
      if (notationSoundsReady()) {
        // Let abcjs handle it, but say what is happening until sound starts.
        if (!NOTATION.synth.isStarted && !NOTATION.preparing) { NOTATION.preparing = true; notationPaintNote(); }
        return;
      }
      event.preventDefault();
      event.stopPropagation();
      notationGetSounds(true);
    }, true);
  }
  var midi = $('notation-midi');
  if (midi) { midi.addEventListener('click', notationDownloadMidi); }
  var notSf2 = $('notation-render-sf2');
  if (notSf2) { notSf2.addEventListener('click', renderScoreSf2); }
  var sounds = $('notation-sounds');
  if (sounds) { sounds.addEventListener('click', function () { notationGetSounds(true, 0); }); }
  var chords = $('notation-chords');
  var instruments = $('notation-instruments');
  // Both of these change what plays, and which samples it needs, without stopping it.
  if (chords) { chords.addEventListener('change', notationRepaint); }
  if (instruments) { instruments.addEventListener('change', notationRepaint); }
  notationSoundsState();
  return NOTATION.synth;
}

/* What the preview plays with, as abcjs options: the same set feeds the synthesiser and
   the MIDI file, so what is heard is what is exported.  The chord part, its bass notes
   and the drums are abcjs's own writing rather than lines in the score, and this is how
   it is told about them. */
function notationPlayOptions() {
  var chords = $('notation-chords');
  var choice = NOTATION.choice;
  var options = {
    soundFontUrl: '/soundfonts/',
    chordsOff: chords ? !chords.checked : false,
    program: 0,
    midiTranspose: NOTATION.transpose
  };
  if (choice) {
    if (choice.chord !== null) { options.chordprog = choice.chord; }
    if (choice.bass !== null) { options.bassprog = choice.bass; }
    if (choice.drumPattern) { options.drum = choice.drumPattern; options.drumBars = choice.drumBars; }
  }
  return options;
}

/* Hand the drawn score to the synthesiser.  What the score can do is worked out whatever
   state the samples are in — that answer decides whether the transport is on screen at all —
   and only the hand-over itself waits for them, so Play cannot fail quietly on a 404. */
function notationSetTune() {
  if (!NOTATION.synth || !NOTATION.tune) { return; }
  var chords = $('notation-chords');
  // A score other than the one handed over last: abcjs keeps both the buffer it primed
  // and the flags that say the tune is ready, and setTune resets neither, so Play would
  // sound the take before this one.  Clearing the flag primes this tune on the next
  // Play; setTune has already stopped whatever was playing, and the marks the cursor
  // left on the drawing that has just gone are cleared here.
  var chordsOff = chords ? !chords.checked : false;
  var rangeKey = JSON.stringify(notationFitRange());
  if (NOTATION.tuned !== NOTATION.tune || NOTATION.tunedChords !== chordsOff || NOTATION.tunedRange !== rangeKey) {
    NOTATION.synth.isLoaded = false;
    notationUnmark();
    NOTATION.tuned = NOTATION.tune;
    NOTATION.tunedChords = chordsOff;
    NOTATION.tunedRange = rangeKey;
    var playable = notationPlayable(chordsOff);
    NOTATION.notes = playable.notes;
    NOTATION.transpose = playable.shift;
    NOTATION.playable = playable.fits;
    NOTATION.partial = playable.partial;
    NOTATION.hasScore = playable.notes > 0;
  }
  if (!NOTATION.hasScore) {
    // Nothing in the score. What the line says about it is worked out
    // in notationPaintNote from the state as it stands, not kept from an earlier look.
    NOTATION.synth.disable(true);
    notationPaintNote();
    return;
  }
  if (!notationSoundsReady()) {
    // One fetch away rather than a fault: the transport stays as it is, and pressing Play
    // fetches the samples and starts (see the click interceptor in notationInit).
    NOTATION.synth.disable(false);
    notationPaintNote();
    return;
  }
  NOTATION.synth.disable(false);
  NOTATION.synth.setTune(NOTATION.tune, false, notationPlayOptions());
  notationPaintNote();
}

/* Stop the preview.  abcjs has no stop of its own: handing the same score over again
   pauses it, rewinds it and clears the flag its play button toggles — which pausing
   alone leaves set, so the next click would only pause it again. */
function notationStop() {
  var synth = NOTATION.synth;
  if (synth && synth.isStarted) { notationSetTune(); }
  notationUnmark();
}

function renderNotationView() {
  var host = $('notation-big');
  if (!host) { return; }
  var box = (($('score-big') && $('score-big').value) || '').trim();
  var score = notationAbc();
  var abc = score.text.trim();
  if (!box || !abc || typeof ABCJS === 'undefined') {
    host.innerHTML = '<p class="hint">' + t('No score yet.') + '</p>';
    // Nothing to hand over, and nothing to leave behind from the last one either.
    NOTATION.tune = null;
    NOTATION.tuned = null;
    NOTATION.hasScore = false;
    NOTATION.playable = false;
    NOTATION.empty = true;
    NOTATION.message = '';
    notationUnmark();
    if (NOTATION.synth) { NOTATION.synth.disable(true); }
    notationPaintBar();
    return;
  }
  // A score other than the one looked at last: a failure kept from that one is not this
  // one's, and the line is worked out again from what is here now.
  if (NOTATION.text !== abc) { NOTATION.message = ''; }
  NOTATION.empty = false;
  NOTATION.at = score.at;
  NOTATION.shift = score.shift;
  NOTATION.lead = score.lead;
  NOTATION.inserts = score.inserts || [];
  var drawn = null;
  try {
    // No responsive mode: abcjs then positions the SVG in the flow, so it scrolls
    // inside its pane instead of painting over the editor.
    drawn = ABCJS.renderAbc('notation-big', abc, {
      scale: 1.15, staffwidth: 980,
      foregroundColor: themeColour('--text') || '#f4f4f7', staffColor: themeColour('--muted') || '#9b9ba8',
      clickListener: notationPickNote
    });
  } catch (err) {
    host.innerHTML = '<p class="hint">' + t('This score will not render as notation.') + '</p>';
    return;
  }
  NOTATION.tune = drawn && drawn[0] ? drawn[0] : null;
  NOTATION.text = abc;
  NOTATION.hasScore = Boolean(NOTATION.tune);
  notationInit();
  notationSetTune();
  notationPaintBar();
}

/* An instrumental's third view: each section of the plan with its chords.  The
   lyrics box is hidden in this mode and may hold another take's words. */
function renderSectionsView() {
  var sections = abcSections($('score-big').value || '');
  $('score-view-note').textContent = t('Sections as the plan names them, with the chords of their bars.');
  $('lyrics-view').innerHTML = sections.length ? sections.map(function (section) {
    var chords = sectionChords(section);
    return '<div class="lyric-section"><span class="lyric-head">' + esc(section.name) + '</span>' +
      (chords.length ? '<span class="lyric-chords">' + esc(chords.join('  ')) + '</span>' : '') + '</div>';
  }).join('') : '<p class="hint">' + t('No sections in this score yet.') + '</p>';
}

function renderLyricsView() {
  if (State.mode === 'inst') { renderSectionsView(); return; }
  var host = $('lyrics-view');
  var lyrics = ($('lyrics-big').value || $('lyrics').value || '').trim();
  if (!lyrics) {
    host.innerHTML = '<p class="hint">' + t('No lyrics yet.') + '</p>';
    return;
  }
  var sections = abcSections($('score-big').value || '');
  var out = [];
  var current = null;
  lyrics.split('\n').forEach(function (raw) {
    var line = raw.trim();
    if (!line) { return; }
    var tag = line.match(/^\[(.+)\]$/);
    if (tag) {
      current = tag[1];
      var key = current.toLowerCase().replace(/\s*\d+$/, '');
      var match = null;
      for (var i = 0; i < sections.length; i++) {
        var name = sections[i].name.toLowerCase();
        if (name === key || name === current.toLowerCase()) { match = sections[i]; }
      }
      var chords = match ? sectionChords(match) : [];
      out.push('<div class="lyric-section"><span class="lyric-head">' + esc(current) + '</span>' +
        (chords.length ? '<span class="lyric-chords">' + esc(chords.join('  ')) + '</span>' : '') + '</div>');
      return;
    }
    out.push('<div class="lyric-line">' + esc(line) + '</div>');
  });
  $('score-view-note').textContent =
    t('Chords are per section, from the bars of that section. The model does not place words on notes, so no word level alignment is claimed.');
  host.innerHTML = out.join('');
}

function paintScoreView() {
  var view = scoreView();
  $('score-views').querySelector('[data-view="lyrics"]').textContent = State.mode === 'inst' ? t('Sections') : t('Lyrics');
  Array.prototype.forEach.call(document.querySelectorAll('#score-views .chip'), function (chip) {
    chip.classList.toggle('active', chip.dataset.view === view);
  });
  ['chart', 'notation', 'roll', 'lyrics'].forEach(function (name) {
    var box = $('view-' + name);
    if (box) { box.classList.toggle('hidden', name !== view); }
  });
  var scoreModalBox = $('score-modal') ? $('score-modal').querySelector('.modal-box.score') : null;
  if (scoreModalBox) {
    scoreModalBox.classList.toggle('roll-active', view === 'roll');
  }
  if (view === 'chart') {
    notationStop();          // nothing on screen would stop it
    if (window.PianoRoll) { window.PianoRoll.stop(); }
    $('chart-big').textContent = chordChart($('score-big').value || '') || '';
    $('score-view-note').textContent = '';
  } else if (view === 'notation') {
    if (window.PianoRoll) { window.PianoRoll.stop(); }
    $('score-view-note').textContent = '';
    renderNotationView();
  } else if (view === 'roll') {
    notationStop();
    $('score-view-note').textContent = '';
    if (window.PianoRoll) {
      window.PianoRoll.render($('score-big').value || $('abc').value || '');
    }
  } else {
    notationStop();
    if (window.PianoRoll) { window.PianoRoll.stop(); }
    renderLyricsView();
  }
}

function setScoreView(name) {
  State.scoreView = name;
  try { localStorage.setItem(SCORE_VIEW_KEY, name); } catch (err) { /* private mode */ }
  paintScoreView();
}

function isScoreMaximized() {
  var modal = $('score-modal');
  return modal ? modal.classList.contains('maximized') : false;
}

function paintScoreMaximized() {
  var isMax = isScoreMaximized();
  var scoreMaxBtn = $('score-maximize');
  var rollMaxBtn = $('roll-maximize');
  if (scoreMaxBtn) {
    scoreMaxBtn.textContent = isMax ? t('Restore') : t('Maximize');
    scoreMaxBtn.title = isMax ? t('Restore standard size') : t('Maximize (Full width)');
  }
  if (rollMaxBtn) {
    rollMaxBtn.textContent = isMax ? t('Restore') : t('Maximize');
    rollMaxBtn.title = isMax ? t('Restore standard size') : t('Maximize to full browser width');
  }
}

function toggleScoreMaximized() {
  var modal = $('score-modal');
  var box = modal ? modal.querySelector('.modal-box.score') : null;
  if (!modal || !box) { return; }
  var nextState = !modal.classList.contains('maximized');
  modal.classList.toggle('maximized', nextState);
  box.classList.toggle('maximized', nextState);
  try {
    localStorage.setItem('yeufonic_score_max', nextState ? '1' : '0');
  } catch (err) {}
  paintScoreMaximized();
  if (window.PianoRoll && scoreView() === 'roll') {
    window.PianoRoll.ensurePlayheadVisible();
  }
}
window.toggleScoreMaximized = toggleScoreMaximized;

function loadScoreMaximized() {
  var saved = null;
  try { saved = localStorage.getItem('yeufonic_score_max'); } catch (err) {}
  if (saved === '1') {
    var modal = $('score-modal');
    var box = modal ? modal.querySelector('.modal-box.score') : null;
    if (modal && box) {
      modal.classList.add('maximized');
      box.classList.add('maximized');
    }
  }
  paintScoreMaximized();
}

function openScoreEditor(view) {
  $('score-big').value = $('abc').value;
  initScoreSf2Select();
  paintScoreTempo();
  if (scoreStack.items[scoreStack.index] !== $('abc').value) { scoreReset($('abc').value); }
  if (view) { State.scoreView = view; }
  paintScoreView();
  paintScoreMaximized();
  updateScoreCount();
  $('score-modal').classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  setTimeout(function () { $('score-big').focus(); }, 30);
}

function closeScoreEditor() {
  notationStop();            // a preview left playing has no controls to stop it with
  if (window.PianoRoll) { window.PianoRoll.stop(); }
  if (scoreIsDirty() && (takeIdInEditor() || (State.mode === 'cover' && currentSource()))) {
    saveScore(true);
  }
  $('score-modal').classList.add('hidden');
  document.body.style.overflow = '';
  $('abc').focus();
}

function syncScoreFromBig() {
  $('abc').value = $('score-big').value;
  // Fire the event the small box would, so the chart, the length and the save all run.
  $('abc').dispatchEvent(new Event('input'));
  paintScoreView();
  updateScoreCount();
  scheduleScoreAutoSave();
}

/* A window closes when its backdrop is clicked, but only a click that began there.
   Pressing inside a window (to select text, or drag its scrollbar) and letting go a
   little outside it makes the browser report a click on the backdrop, and the window
   closed under the pointer. */
var PRESSED_ON = null;
document.addEventListener('pointerdown', function (event) { PRESSED_ON = event.target; }, true);

function backdropClick(event, backdrop) {
  return event.target === backdrop && PRESSED_ON === backdrop;
}

/* ----------------------------------------------------------- confirm modal */
var CONFIRM_RESOLVE = null;
var CONFIRM_PREV_FOCUS = null;
var CONFIRM_IS_INPUT = false;

function closeConfirmModal(result) {
  var modal = $('confirm-modal');
  var inputEl = $('confirm-input');
  if (modal) { modal.classList.add('hidden'); }
  if (inputEl) { inputEl.classList.add('hidden'); }
  if (CONFIRM_RESOLVE) {
    var resolve = CONFIRM_RESOLVE;
    CONFIRM_RESOLVE = null;
    if (CONFIRM_IS_INPUT) {
      resolve(result ? (inputEl ? inputEl.value.trim() : '') : null);
    } else {
      resolve(Boolean(result));
    }
    CONFIRM_IS_INPUT = false;
  }
  if (CONFIRM_PREV_FOCUS && typeof CONFIRM_PREV_FOCUS.focus === 'function') {
    try { CONFIRM_PREV_FOCUS.focus(); } catch (e) {}
    CONFIRM_PREV_FOCUS = null;
  }
}

function confirmModal(options) {
  var modal = $('confirm-modal');
  if (!modal) {
    if (options && options.input) {
      return Promise.resolve(window.prompt(options.message || options.title || '', options.defaultValue || ''));
    }
    var msg = typeof options === 'string' ? options : (options && options.message) || '';
    return Promise.resolve(window.confirm(msg));
  }
  if (typeof options === 'string') {
    options = { message: options };
  }
  options = options || {};
  var title = options.title || t('Confirm');
  var message = options.message || '';
  var confirmText = options.confirmText || 'OK';
  var cancelText = options.cancelText || t('Cancel');
  var danger = Boolean(options.danger);
  var isInput = Boolean(options.input);

  $('confirm-title').textContent = title;
  $('confirm-message').textContent = message;

  var okBtn = $('confirm-ok');
  var cancelBtn = $('confirm-cancel');
  var inputEl = $('confirm-input');

  okBtn.textContent = confirmText;
  cancelBtn.textContent = cancelText;

  if (danger) {
    okBtn.className = 'primary danger';
  } else {
    okBtn.className = 'primary';
  }

  if (inputEl) {
    if (isInput) {
      inputEl.value = options.defaultValue || '';
      inputEl.placeholder = options.placeholder || '';
      inputEl.classList.remove('hidden');
    } else {
      inputEl.value = '';
      inputEl.classList.add('hidden');
    }
  }

  if (CONFIRM_RESOLVE) {
    CONFIRM_RESOLVE(isInput ? null : false);
  }

  CONFIRM_IS_INPUT = isInput;
  CONFIRM_PREV_FOCUS = document.activeElement;

  return new Promise(function (resolve) {
    CONFIRM_RESOLVE = resolve;
    modal.classList.remove('hidden');

    if (isInput && inputEl) {
      setTimeout(function () {
        inputEl.focus();
        inputEl.select();
      }, 20);
    } else if (danger) {
      cancelBtn.focus();
    } else {
      okBtn.focus();
    }
  });
}
if (typeof window !== 'undefined') {
  window.confirmModal = confirmModal;
}

var _lyricsTarget = null;

function syncLyricsResetButton() {
  var btn = $('lyrics-reset');
  if (!btn) { return; }
  if (!_lyricsTarget || typeof _lyricsTarget.seedValue !== 'string') {
    btn.classList.add('hidden');
    return;
  }
  btn.classList.remove('hidden');
  btn.disabled = $('lyrics-big').value === _lyricsTarget.seedValue;
}

function openLyricsEditor(opts) {
  var custom = (opts && typeof opts === 'object' && typeof opts.onChange === 'function') ? opts : null;
  _lyricsTarget = custom;
  $('lyrics-big').value = custom ? String(custom.value || '') : $('lyrics').value;
  var titleEl = $('lyrics-modal-title');
  if (titleEl) { titleEl.textContent = (custom && custom.title) ? custom.title : t('Lyrics'); }
  // A popup of someone else's words offers Write lyrics only when it says how a draft lands (Jam does).
  if ($('lyrics-modal-write')) { $('lyrics-modal-write').classList.toggle('hidden', Boolean(custom && !custom.write)); }
  if ($('lyrics-jam-hint')) { $('lyrics-jam-hint').classList.toggle('hidden', !custom); }
  updateLyricsCount();
  syncLyricsResetButton();
  $('lyrics-modal').classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  setTimeout(function () { $('lyrics-big').focus(); }, 30);
}
if (typeof window !== 'undefined') {
  window.openLyricsEditor = openLyricsEditor;
}

function closeLyricsEditor() {
  var target = _lyricsTarget;
  _lyricsTarget = null;
  $('lyrics-modal').classList.add('hidden');
  document.body.style.overflow = '';
  syncLyricsResetButton();
  if (target) {
    // Restore the editor's own buffer so the main score/lyrics view never reads Jam's text.
    $('lyrics-big').value = $('lyrics') ? $('lyrics').value : '';
    if (typeof target.onClose === 'function') { target.onClose(); }
    return;
  }
  $('lyrics').focus();
}

function syncLyricsFromBig() {
  if (_lyricsTarget) {
    _lyricsTarget.onChange($('lyrics-big').value);
    syncLyricsResetButton();
    updateLyricsCount();
    return;
  }
  $('lyrics').value = $('lyrics-big').value;
  // Fire the same event the small box would, so saving and the title hint still run.
  $('lyrics').dispatchEvent(new Event('input'));
  updateLyricsCount();
}

function insertTag(tag) {
  var box = $('lyrics-big');
  var text = box.value;
  var start = box.selectionStart;
  var end = box.selectionEnd;
  var before = text.slice(0, start);
  var after = text.slice(end !== undefined ? end : start);
  var prefix = (!before || before.endsWith('\n')) ? '' : '\n';
  if ((!before || before.endsWith('\n')) && after.startsWith('\n')) {
    after = after.slice(1);
  }
  var insert = prefix + tag + '\n';
  box.value = before + insert + after;
  box.selectionStart = box.selectionEnd = start + insert.length;
  box.focus();
  syncLyricsFromBig();
}

function refreshTitleHint() {
  // An instrumental has no words to borrow a title from.
  if (State.mode === 'inst') { $('title').placeholder = t('Name the piece, or leave blank'); return; }
  var guess = guessTitle($('lyrics').value);
  $('title').placeholder = guess ? t('Leave blank to use: {guess}', { guess: guess }) : t('Leave blank and the first lyric line is used');
}

var JOB_KINDS = { render: t('Render'), plan: t('Score plan'), transcribe: t('Transcription'), separate: t('Stem separation'), hear: t('Lyric hearing'), lyrics: t('Lyrics'), text: t('Text generation'), train: t('LoRA training'), other: t('Engine job'),
  identity_score: t('Corpus analysis'), identity_style: t('Corpus analysis'), persona_score: t('Corpus analysis'), persona_style: t('Corpus analysis'),
  identity_prep: t('Corpus prep'), persona_prep: t('Corpus prep'), art: t('Picture'), voice: t('Recorded voice') };

/* The take a job is for, where it is one of the app's own: a plan, a render or a picture.  Its title in the job card
   goes to that take. */
var TAKE_JOBS = ['render', 'plan', 'art'];
function jobTake(item) {
  return item && !item.outside && item.id && TAKE_JOBS.indexOf(item.kind) >= 0 ? item.id : '';
}

// A picture's title comes as "Picture: <take>", which the kind already says.
function jobTitle(item) {
  var title = (item && item.title) || '';
  return item && item.kind === 'art' ? title.replace(/^Picture: /, '') : title;
}

function jobTakeLink(item, text) {
  var id = jobTake(item);
  return id ? '<button type="button" class="q-take" data-take="' + esc(id) + '" title="' + t('Show this take') + '">' + esc(text) + '</button>' : esc(text);
}

/* While a LoRA trains it holds the GPU — 12.5 GB of 16, measured — so everything
   else that would ask for the card is disabled rather than left to fail. The server
   refuses them too; this is so nobody has to find out that way. */
function lockGpuControls() {
  var training = Boolean(State.training);
  var loraName = (State.training && State.training.lora_name) || t('a LoRA');
  var title = training
    ? t('LoRA “{loraName}” is currently training and holds the GPU. Planning and rendering are paused until training finishes or is stopped.', { loraName: loraName })
    : '';

  // The buttons' own tooltips are put back when training ends, not blanked: a button that says what it does
  // keeps saying it, and only while the GPU is held does the reason replace it.
  var hold = function (button) {
    button.disabled = training;
    if (training) {
      if (button.dataset.idleTitle === undefined) { button.dataset.idleTitle = button.title || ''; }
      button.title = title;
    } else if (button.dataset.idleTitle !== undefined) {
      button.title = button.dataset.idleTitle;
      delete button.dataset.idleTitle;
    }
  };
  ['create-song', 'create-cover', 'create-inst', 'render-take', 'steps-go'].forEach(function (id) {
    var button = $(id);
    if (button) { hold(button); }
  });
  Array.prototype.forEach.call(document.querySelectorAll('.takes [data-act]'), function (button) {
    var act = button.dataset.act || '';
    if (['render', 'again', 'variations', 'tries', 'revoice', 'replan', 'reroll'].indexOf(act) >= 0) { hold(button); }
  });

  paintEditorTrainingNotice(training);
}

function paintEditorTrainingNotice(training) {
  var status = $('render-status');
  if (!status) { return; }
  if (training && State.training) {
    var name = State.training.lora_name || 'custom';
    var pct = State.training.progress ? Math.round(State.training.progress * 100) + '%' : '';
    status.dataset.training = '1';
    status.className = 'status wait';
    var html = '<span class="status-training-msg">' + t('LoRA <strong>{name}</strong> is training{value} — GPU is reserved', { name: esc(name), value: pct ? ' (' + pct + ')' : '' }) + '</span> ' +
      '<button type="button" class="link status-training-view" id="ed-training-view">' + t('View / Stop') + '</button>';
    if (status.innerHTML !== html) {
      status.innerHTML = html;
      var viewBtn = $('ed-training-view');
      if (viewBtn) {
        viewBtn.addEventListener('click', function () {
          if (State.training && State.training.identity_id) {
            openIdentities();
            showIdentity(State.training.identity_id);
          }
        });
      }
    }
  } else if (status.dataset.training) {
    delete status.dataset.training;
    status.className = 'status';
    status.innerHTML = '';
  }
}

function weakRender(take) {
  var limit = State.options && typeof State.options.weak_render_db === 'number' ? State.options.weak_render_db : -24;
  return typeof take.loudness === 'number' && take.loudness < limit;
}

function queueWhat(item) {
  var kind = '<span class="q-kind">' + esc(JOB_KINDS[item.kind] || t('Engine job')) + '</span>';
  if (item.outside) {
    return kind + ' <span class="q-outside">' + t('from outside the app{value}', { value: item.client ? ' (' + esc(item.client) + ')' : '' }) + '</span>';
  }
  if (!item.title) {
    return kind + ' <span class="q-outside">' + esc(tr(item.note) || t('from the app')) + '</span>';
  }
  return kind + ' \u00b7 ' + jobTakeLink(item, jobTitle(item));
}

function queueWhen(item) {
  if (item.state === 'running') { return 'running ' + secs(item.seconds || 0); }
  if (item.state === 'pending') { return item.seconds ? t('sent, waiting {time}', { time: secs(item.seconds) }) : t('sent'); }
  return t('queued in the app');
}

/* The card shows the job the GPU is on, whoever sent it, and lists what follows.
   The engine shares live progress only with the app that sent a job, so a job from
   outside the app gets a time estimate instead of a stage. */
/* The transcription's progress under the recording's own buttons, as the main
   page's job card shows it: the editor covers that card, in Cover and Instrumental
   alike. Made here when the page predates it, so an unrestarted app still gets it. */
function paintTranscribeJob(current, queue) {
  var source = currentSource();
  var box = $('transcribe-job');
  if (!box) {
    var row = $('cover-only') ? $('cover-only').querySelector('.source-row') : null;
    if (!row) { return; }
    box = document.createElement('div');
    box.id = 'transcribe-job';
    box.className = 'hear-job hidden';
    box.innerHTML = '<div class="bar"><div id="transcribe-bar"></div></div>' +
      '<div class="hear-job-line"><span id="transcribe-stage" class="muted">' + t('Waiting') + '</span><span id="transcribe-time" class="muted"></span></div>';
    row.parentNode.insertBefore(box, row.nextSibling);
  }
  var mine = function (item) { return item && item.kind === 'transcribe' && source && item.id === source.id; };
  var running = mine(current) ? current : null;
  var waiting = !running && (queue || []).some(mine);
  box.classList.toggle('hidden', !running && !waiting);
  if (running) {
    $('transcribe-bar').style.width = Math.max(3, Math.round((running.progress || 0) * 100)) + '%';
    var label = tr(running.label) || t('Transcribing');
    if (running.value && running.max) { label += ' \u00b7 ' + running.value + '/' + running.max; }
    $('transcribe-stage').textContent = label;
    $('transcribe-time').textContent = secs(running.elapsed || 0);
  } else if (waiting) {
    $('transcribe-bar').style.width = '0%';
    $('transcribe-stage').textContent = t('Queued behind another job');
    $('transcribe-time').textContent = '';
  }
}

/* And a plan or render of the take the editor shows, say one opened from its card while it
   plans or renders: the editor's bottom bar carries its progress, in the status line's place. */
function paintRenderJob(current, queue) {
  var target = Selection.formTakeId || awaitingPlanId();
  var box = $('render-job');
  if (!box) {
    var status = $('render-status');
    if (!status || !status.parentNode) { return; }
    box = document.createElement('div');
    box.id = 'render-job';
    box.className = 'hear-job hidden';
    box.innerHTML = '<div class="bar"><div id="render-bar"></div></div>' +
      '<div class="hear-job-line"><span id="render-stage" class="muted">' + t('Waiting') + '</span><span id="render-time" class="muted"></span></div>';
    status.parentNode.insertBefore(box, status);
  }
  var mine = function (item) {
    return item && (item.kind === 'render' || item.kind === 'plan') && target && item.id === target;
  };
  var running = mine(current) ? current : null;
  var waitingItem = !running && (queue || []).find(mine);
  var shown = Boolean(running || waitingItem);
  box.classList.toggle('hidden', !shown);
  if ($('render-status')) { $('render-status').classList.toggle('hidden', shown); }
  if (running) {
    $('render-bar').style.width = Math.max(3, Math.round((running.progress || 0) * 100)) + '%';
    var defaultLabel = running.kind === 'plan' ? t('Writing the score plan') : t('Rendering');
    var label = tr(running.label) || defaultLabel;
    if (running.value && running.max) { label += ' \u00b7 ' + running.value + '/' + running.max; }
    $('render-stage').textContent = label;
    $('render-time').textContent = secs(running.elapsed || 0);
  } else if (waitingItem) {
    $('render-bar').style.width = '0%';
    $('render-stage').textContent = t('{value} queued behind another job', { value: waitingItem.kind === 'plan' ? t('Score plan') : t('Render') });
    $('render-time').textContent = '';
  }
}

function paintWriteJob(current, queue) {
  var box = $('lyrics-write-job');
  if (!box) {
    var field = $('lyrics-field');
    var labelRow = field ? field.querySelector('.label-row') : null;
    if (!field || !labelRow) { return; }
    box = document.createElement('div');
    box.id = 'lyrics-write-job';
    box.className = 'hear-job hidden';
    box.innerHTML = '<div class="bar indeterminate"><div id="lyrics-write-bar"></div></div>' +
      '<div class="hear-job-line"><span id="lyrics-write-stage" class="muted">' + t('Drafting lyrics…') + '</span>' +
      '<span style="display:inline-flex;gap:8px;align-items:center"><span id="lyrics-write-time" class="muted"></span>' +
      '<button type="button" id="lyrics-write-stop-btn" class="chip action compact">' + t('stop') + '</button></span></div>';
    labelRow.parentNode.insertBefore(box, labelRow.nextSibling);
    var stopBtn = $('lyrics-write-stop-btn');
    if (stopBtn) { stopBtn.addEventListener('click', stopWrite); }
  }

  if (box.classList.contains('bad')) { return; }

  var targetId = WRITE.id;
  var mine = function (item) {
    if (!item || item.kind !== 'lyrics') { return false; }
    return targetId ? item.id === targetId : true;
  };
  var running = mine(current) ? current : null;
  var waitingItem = !running && (queue || []).find(mine);
  var isActive = Boolean(targetId || running || waitingItem);

  box.classList.toggle('hidden', !isActive);
  if (!isActive) { return; }

  var bar = box.querySelector('.bar');
  var barFill = $('lyrics-write-bar');
  var stageEl = $('lyrics-write-stage');
  var timeEl = $('lyrics-write-time');
  var stopBtn = $('lyrics-write-stop-btn');
  if (stopBtn) { stopBtn.style.display = ''; }

  var elapsed = 0;
  if (WRITE.started) {
    elapsed = Math.round((Date.now() - WRITE.started) / 1000);
  } else if (running && running.elapsed) {
    elapsed = running.elapsed;
  }
  if (timeEl) { timeEl.textContent = elapsed ? secs(elapsed) : ''; }

  if (running && running.progress && running.progress > 0) {
    if (bar) { bar.classList.remove('indeterminate'); }
    if (barFill) { barFill.style.width = Math.max(5, Math.round(running.progress * 100)) + '%'; }
    var label = tr(running.label) || t('Writing lyrics');
    if (running.value && running.max) { label += ' \u00b7 ' + running.value + '/' + running.max; }
    if (stageEl) { stageEl.textContent = label; }
  } else if (waitingItem) {
    if (bar) { bar.classList.remove('indeterminate'); }
    if (barFill) { barFill.style.width = '0%'; }
    if (stageEl) { stageEl.textContent = t('Queued behind another job'); }
  } else {
    if (bar) { bar.classList.add('indeterminate'); }
    if (barFill) { barFill.style.width = ''; }
    var text = (WRITE.status === 'running' || (running && running.stage))
      ? t('Writing lyrics…')
      : t('Waiting for the engine…');
    if (stageEl) { stageEl.textContent = text; }
  }
}

function showWriteError(message) {
  var box = $('lyrics-write-job');
  if (!box) { return; }
  box.classList.remove('hidden');
  box.classList.add('bad');
  var bar = box.querySelector('.bar');
  if (bar) { bar.classList.remove('indeterminate'); }
  var fill = $('lyrics-write-bar');
  if (fill) { fill.style.width = '100%'; }
  var stage = $('lyrics-write-stage');
  if (stage) { stage.textContent = message; }
  var time = $('lyrics-write-time');
  if (time) { time.textContent = ''; }
  var stopBtn = $('lyrics-write-stop-btn');
  if (stopBtn) { stopBtn.style.display = 'none'; }
  setTimeout(function () {
    if (!WRITE.id && box.classList.contains('bad')) {
      box.classList.add('hidden');
      box.classList.remove('bad');
      if (stopBtn) { stopBtn.style.display = ''; }
    }
  }, 6000);
}

/* Work done in this page rather than by the server (the rack rendering a download): shown in the job card and pill
   while nothing on the server is, with its time, and gone when done.  window.pageWork(title, stage) starts it and
   answers { done }. */
var LAST_JOB = [null, [], {}];

window.pageWork = function (title, stage, progress) {
  var work = { title: title, stage: stage, started: Date.now(), progress: progress == null ? null : progress };
  State.pageWork = work;
  var tick = setInterval(function () { if (State.pageWork === work) { paintJob.apply(null, LAST_JOB); } }, 1000);
  paintJob.apply(null, LAST_JOB);
  return {
    // A new stage, and how far it has got (0 to 1) where that is known; without it the bar creeps by the time.
    update: function (nextStage, nextProgress) {
      work.stage = nextStage;
      work.progress = nextProgress == null ? null : nextProgress;
      if (State.pageWork === work) { paintJob.apply(null, LAST_JOB); }
    },
    done: function () {
      clearInterval(tick);
      if (State.pageWork === work) { State.pageWork = null; paintJob.apply(null, LAST_JOB); }
    }
  };
};

function paintJob(current, queue, options) {
  LAST_JOB = [current, queue || [], options || {}];
  var oldPlanBox = $('plan-job');
  if (oldPlanBox) { oldPlanBox.remove(); }
  paintTranscribeJob(current, queue);
  paintRenderJob(current, queue);
  paintWriteJob(current, queue);
  var card = $('job-card');
  if (!current && !queue.length) {
    if (State.training) {
      State.busy = true;
      card.classList.remove('hidden');
      $('job-stop').style.display = '';
      $('job-title').textContent = t('Training LoRA: {value}', { value: State.training.lora_name || t('custom') });
      $('job-title').dataset.take = '';
      $('job-title').classList.remove('job-take-link');
      var p = State.training.progress || 0;
      var elapsed = State.training.elapsed || 0;
      var eta = p > 0.02 && elapsed ? Math.max(0, (elapsed / p) - elapsed) : 0;
      $('job-time').textContent = secs(elapsed) + (eta ? ' / about ' + secs(elapsed + eta) : '');
      $('job-bar').style.width = Math.max(3, Math.round(p * 100)) + '%';
      var stageText = tr(State.training.stage) || t('Training');
      if (State.training.steps) { stageText += ' \u00b7 ' + State.training.steps + ' steps'; }
      $('job-stage').textContent = stageText;
      $('job-next').classList.add('hidden');
      paintJobPill(0);
      return;
    }
    if (State.pageWork) {
      var work = State.pageWork, seconds = (Date.now() - work.started) / 1000;
      card.classList.remove('hidden');
      $('job-stop').style.display = 'none';
      $('job-title').textContent = work.title;
      $('job-title').dataset.take = '';
      $('job-title').classList.remove('job-take-link');
      $('job-time').textContent = secs(seconds);
      $('job-bar').style.width = (work.progress != null ? Math.max(3, Math.round(work.progress * 100)) : Math.min(90, 3 + seconds * 3)) + '%';
      $('job-stage').textContent = (work.stage || '') + (work.progress != null ? ' \u00b7 ' + Math.round(work.progress * 100) + '%' : '');
      $('job-next').classList.add('hidden');
      paintJobPill(0);
      return;
    }
    if (State.busy) { State.busy = false; loadTakes(); loadSources(); }
    // A short transcription can start and finish between two polls, so the engine is never seen busy and the
    // recording would stay "Queued for transcription" until something else reloaded the list.
    else if ((State.sources || []).some(function (s) { return s.transcribe_state === 'queued' || s.transcribe_state === 'running'; })) {
      loadSources();
    }
    card.classList.add('hidden');
    closeJobPanel();
    return;
  }
  if (current) { State.busy = true; }
  card.classList.remove('hidden');
  var head = queue[0] && queue[0].state === 'running' ? queue[0] : null;
  var mineRunning = current && head && !head.outside && head.id === current.id;
  var titles = { render: t('Rendering your song'), plan: t('Writing the score plan'), transcribe: t('Transcribing the recording'),
    lyrics: t('Writing lyrics'), train: t('Training the LoRA'), identity_score: t('Analysing a corpus song'),
    identity_style: t('Analysing a corpus song'), persona_score: t('Analysing a corpus song'), persona_style: t('Analysing a corpus song'),
    identity_prep: t('Preparing corpus song'), persona_prep: t('Preparing corpus song'), art: t('Drawing a picture'), voice: t('Training a voice') };
  var shown = null;   // the job whose title the card shows, so a click on it can go to its take
  // Only the render has an average, measured from this machine's own history.
  // The others show the time they have taken and claim nothing about the rest.
  var average = function (kind) {
    // Training says how far through it is, step by step, so the rest of it can be
    // worked out rather than guessed.  A render uses this machine's own history.
    if (kind === 'train') {
      var p = (current && current.progress) || 0;
      return p > 0.02 && current.elapsed ? current.elapsed / p : 0;
    }
    return kind === 'render' ? (options.avg_render_seconds || 0) : 0;
  };
  var rest = queue;
  $('job-stop').style.display = current ? '' : 'none';
  if (current && (mineRunning || !head)) {
    rest = head ? queue.slice(1) : queue.filter(function (item) { return item.id !== current.id; });
    shown = head && head.title ? head : current;
    $('job-title').textContent = (titles[current.kind] || t('Working')) + (jobTitle(shown) ? ': ' + jobTitle(shown) : '');
    var avg = average(current.kind);
    var eta = avg > 0 ? Math.max(0, avg - (current.elapsed || 0)) : 0;
    $('job-time').textContent = secs(current.elapsed) + (eta ? ' / about ' + secs(avg) : '');
    $('job-bar').style.width = Math.max(3, Math.round((current.progress || 0) * 100)) + '%';
    var label = tr(current.label) || (head ? t('Starting') : t('Waiting for the engine'));
    if (current.value && current.max) { label += ' \u00b7 ' + current.value + '/' + current.max; }
    $('job-stage').textContent = label;
  } else if (head) {
    rest = queue.slice(1);
    $('job-title').textContent = head.outside
      ? t('Engine busy: {toLowerCase} from outside the app', { toLowerCase: (JOB_KINDS[head.kind] || t('Engine job')).toLowerCase() })
      : (titles[head.kind] || t('Working')) + (jobTitle(head) ? ': ' + jobTitle(head) : '');
    shown = head;
    var guess = average(head.kind);
    $('job-time').textContent = secs(head.seconds || 0) + (guess ? ' / about ' + secs(guess) : '');
    $('job-bar').style.width = (guess ? Math.max(3, Math.min(95, Math.round(100 * (head.seconds || 0) / guess))) : 3) + '%';
    $('job-stage').textContent = head.outside
      ? t('Sent by {value}. Its progress is estimated from your average {toLowerCase} time.', { value: head.client || t('another program'), toLowerCase: (JOB_KINDS[head.kind] || 'job').toLowerCase() })
      : (tr(head.note) || t('Working'));
  } else {
    $('job-title').textContent = t('Queued');
    $('job-time').textContent = '';
    $('job-bar').style.width = '0%';
    $('job-stage').textContent = t('Waiting for the engine');
  }
  if (State.pageWork) {
    var also = State.pageWork;
    $('job-stage').textContent += ' \u00b7 ' + also.title + (also.progress != null ? ' ' + Math.round(also.progress * 100) + '%' : '\u2026');
  }
  var titleTake = jobTake(shown);
  $('job-title').dataset.take = titleTake;
  $('job-title').classList.toggle('job-take-link', Boolean(titleTake));
  $('job-title').title = titleTake ? t('Show this take') : '';
  $('job-next').classList.toggle('hidden', !rest.length);
  var html = rest.map(function (item) {
    // Only the app's own jobs that have not started can be taken back here; the one
    // running has the card's stop, and a job from outside the app is not ours.
    var cancel = item.state === 'waiting' && !item.outside && item.id
      ? '<button class="link q-cancel" data-kind="' + esc(item.kind) + '" data-id="' + esc(item.id) + '" title="' + t('Take this job out of the queue') + '">' + t('cancel') + '</button>'
      : '';
    return '<li><span class="q-what">' + queueWhat(item) + '</span><span class="q-when">' + esc(queueWhen(item)) + '</span>' + cancel + '</li>';
  }).join('');
  if ($('job-queue').dataset.html !== html) {
    $('job-queue').innerHTML = html;
    $('job-queue').dataset.html = html;
  }
  paintJobPill(rest.length);
}

/* The pill in the top bar says what the card under it says, in one line: the job, its time, how far it has got,
   and how many wait after it. */
function paintJobPill(waiting) {
  if (!$('job-pill')) { return; }
  $('job-pill-text').textContent = $('job-title').textContent;
  $('job-pill-time').textContent = $('job-time').textContent;
  $('job-pill-fill').style.width = $('job-bar').style.width;
  $('job-pill-more').textContent = waiting ? t('+{waiting} waiting', { waiting: waiting }) : '';
  $('job-pill-more').classList.toggle('hidden', !waiting);
  paintEditorJobPill();
}

/* The editor covers the top bar, so it carries a copy of the pill: the same line, time and bar, shown while the
   pill is.  Built here rather than in the markup, so an old page picks it up on a refresh.  A click closes the
   editor and opens the job card, where a job can be stopped. */
function editorJobPill() {
  var made = $('ed-job');
  if (made || !$('job-card')) { return made; }
  var head = document.querySelector('#editor .ed-head');
  if (!head) { return null; }
  made = jobPillCopy('ed-job', 'ed-job');
  // Straight after the Song / Cover / Instrumental switch, so a take's own tools, which come and go, do not move it.
  var modes = head.querySelector('.modes');
  head.insertBefore(made, modes ? modes.nextSibling : $('btn-advanced-toggle'));
  return made;
}

/* Jam covers the top bar too: its copy of the pill sits in Jam's own top bar, which places it on each repaint.  It
   leaves out the one job Jam already shows, its own pass being rolled, when nothing else is waiting. */
function jamJobPill() {
  var made = $('jam-job');
  if (made || !$('job-card')) { return made; }
  made = jobPillCopy('jam-job', 'jam-job', function () {
    var job = State.currentJob, waiting = (LAST_JOB && LAST_JOB[1] ? LAST_JOB[1].length : 0);
    return Boolean(job && window.Jam && typeof window.Jam.cookingId === 'function' && job.id === window.Jam.cookingId() && !waiting);
  });
  return made;
}
if (typeof window !== 'undefined') { window.jamJobPill = jamJobPill; }

/* A copy of the top bar's job pill for a window that covers it: the same line, time and bar, shown while the pill
   is (and `skip` does not say otherwise).  A click opens the queue under it, over the window. */
function jobPillCopy(id, cls, skip) {
  var made = document.createElement('button');
  made.type = 'button';
  made.id = id;
  made.className = 'pill job-pill ' + cls;
  made.innerHTML = '<span class="job-pill-dot" aria-hidden="true"></span><span class="job-pill-text"></span>' +
    '<span class="job-pill-time"></span><span class="job-pill-bar" aria-hidden="true"><span></span></span>';
  made.title = t('What the engine is doing, and what comes next');
  // The queue opens here, under this pill, over the editor: the panel is lent to the page's body while it is open
  // (the top bar's own card sits behind the editor) and goes back to its card when it closes.
  made.addEventListener('click', function () {
    var panel = $('job-panel');
    if (!panel.classList.contains('hidden') && panel.classList.contains('floating')) { closeJobPanel(); return; }
    var box = made.getBoundingClientRect();
    panel.classList.add('floating');
    document.body.appendChild(panel);
    panel.style.top = Math.round(box.bottom + 8) + 'px';
    panel.style.left = Math.round(Math.max(15, Math.min(box.left, window.innerWidth - panel.offsetWidth - 15))) + 'px';
    panel.classList.remove('hidden');
    panel.style.left = Math.round(Math.max(15, Math.min(box.left, window.innerWidth - panel.offsetWidth - 15))) + 'px';
  });
  var mirror = function () {
    var idle = $('job-card').classList.contains('hidden') || Boolean(skip && skip());
    made.classList.toggle('hidden', idle);
    if (idle && $('job-panel').classList.contains('floating')) { closeJobPanel(); }
  };
  made.mirror = mirror;
  new MutationObserver(mirror).observe($('job-card'), { attributes: true, attributeFilter: ['class'] });
  mirror();
  return made;
}

function paintEditorJobPill() {
  [editorJobPill(), $('jam-job')].forEach(function (pill) {
    if (!pill) { return; }
    pill.querySelector('.job-pill-text').textContent = $('job-pill-text').textContent;
    pill.querySelector('.job-pill-time').textContent = $('job-pill-time').textContent;
    pill.querySelector('.job-pill-bar > span').style.width = $('job-pill-fill').style.width;
    if (pill.mirror) { pill.mirror(); }
  });
}

function closeJobPanel() {
  var panel = $('job-panel');
  if (!panel) { return; }
  panel.classList.add('hidden');
  if (panel.classList.contains('floating')) {     // lent to the editor's pill: back to its own card
    panel.classList.remove('floating');
    panel.style.top = panel.style.left = '';
    $('job-pill').insertAdjacentElement('afterend', panel);
  }
  $('job-pill').setAttribute('aria-expanded', 'false');
}

function wireJobPill() {
  if (!$('job-pill')) { return; }
  $('job-pill').addEventListener('click', function () {
    var open = $('job-panel').classList.contains('hidden');
    $('job-panel').classList.toggle('hidden', !open);
    $('job-pill').setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  document.addEventListener('mousedown', function (event) {
    var inside = $('job-card').contains(event.target) || $('job-panel').contains(event.target) ||
      Boolean(event.target.closest && event.target.closest('.ed-job'));
    if (!inside) { closeJobPanel(); }
  });
  // Open under the editor's pill, the panel is out of its card: Escape closes it before the editor sees the key.
  document.addEventListener('keydown', function (event) {
    var panel = $('job-panel');
    if (event.key === 'Escape' && panel.classList.contains('floating') && !panel.classList.contains('hidden')) {
      event.stopPropagation();
      event.preventDefault();
      closeJobPanel();
    }
  }, true);
  $('job-card').addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && !$('job-panel').classList.contains('hidden')) {
      event.stopPropagation();
      closeJobPanel();
      $('job-pill').focus();
    }
  });
}

/* --------------------------------------------------------------- sources */
async function loadSources() {
  var res = await api('/api/sources');
  State.sources = Array.isArray(res) ? res : [];
  var select = $('source-select');
  var previous = select.value;

  var recordings = State.sources.filter(function (s) { return s.origin === 'recording'; });
  var uploads = State.sources.filter(function (s) { return s.origin !== 'recording'; });

  function optionHtml(source) {
    var mark = source.has_score ? ' \u2713 ' + t('score') : '';
    return '<option value="' + source.id + '">' + esc(source.title) + mark + '</option>';
  }

  var optHtml = '<option value="">' + t('Choose a recording…') + '</option>';
  if (recordings.length > 0 && uploads.length > 0) {
    optHtml += '<optgroup label="' + t('Your Recordings') + '">' + recordings.map(optionHtml).join('') + '</optgroup>';
    optHtml += '<optgroup label="' + t('Uploaded Audio') + '">' + uploads.map(optionHtml).join('') + '</optgroup>';
  } else {
    optHtml += State.sources.map(optionHtml).join('');
  }
  select.innerHTML = optHtml;

  if (previous) { select.value = previous; }
  // Spent on use, like the LoRA picker's: left in place it would put the
  // remembered recording back every time another was chosen.
  // Only a cover must have a recording: an instrumental starts without one.
  var needsOne = State.mode !== 'inst';
  if (!select.value && needsOne && State.wantedSource) { select.value = State.wantedSource; }
  if (needsOne) { State.wantedSource = null; }
  // A first visit has nothing to remember, and the newest recording is the one
  // most likely wanted.
  if (!select.value && needsOne && State.sources.length) { select.value = State.sources[0].id; }
  paintSourcePickerMenu();
  paintSource();
}

function paintSourcePickerMenu() {
  var menu = $('source-picker-menu');
  if (!menu) { return; }
  var currentId = $('source-select') ? $('source-select').value : '';
  // One search for everything the menu lists: recordings, uploads and corpus songs, by every word typed.
  var words = (State.sourceFilter || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
  var matches = function (title) {
    var text = String(title || '').toLowerCase();
    return words.every(function (word) { return text.indexOf(word) >= 0; });
  };
  var itemsHtml = words.length ? '' : '<div class="picker-none-wrap"><div class="source-picker-item is-none' + (!currentId ? ' selected' : '') + '" data-id="" role="option">' +
    '<div class="source-item-main"><span class="source-item-title">' +
      (State.mode === 'inst' ? t('No recording: write a score plan') : t('Choose a recording…')) + '</span></div>' +
      (!currentId ? PICKER_CHECK_SVG : '') +
    '</div></div>';

  var listed = State.sources.filter(function (s) { return matches(s.title); });
  var recordings = listed.filter(function (s) { return s.origin === 'recording'; });
  var fromTakes = listed.filter(function (s) { return s.origin === 'take'; });
  var uploads = listed.filter(function (s) { return s.origin !== 'recording' && s.origin !== 'take'; });

  function sourceItemHtml(source) {
    var isMidi = Boolean(source.filename && source.filename.match(/\.midi?$/i));
    var isRec = source.origin === 'recording';
    var scoreBadge = isMidi
      ? '<span class="source-item-score midi-tag">MIDI</span>'
      : (isRec
          ? (source.instrument
              ? '<span class="source-item-score rec-tag" title="' + t('Played on an instrument') + '">INST</span>'
              : '<span class="source-item-score rec-tag" title="' + t('Sung or hummed') + '">MIC</span>')
          : (source.has_score ? '<span class="source-item-score">\u2713 ' + t('score') + '</span>' : ''));
    var isSel = source.id === currentId;
    return '<div class="source-picker-item' + (isSel ? ' selected' : '') + '" data-id="' + esc(source.id) + '" role="option">' +
      '<div class="source-item-main">' +
        '<span class="source-item-title">' + esc(source.title) + '</span>' +
        scoreBadge +
      '</div>' +
      (isSel ? PICKER_CHECK_SVG : '') +
      '<button type="button" class="source-item-del" data-del="' + esc(source.id) + '" title="' + t('Delete this recording') + '" aria-label="' + t('Delete {title}', { title: esc(source.title) }) + '">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
          '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>' +
          '<line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/>' +
        '</svg>' +
      '</button>' +
    '</div>';
  }

  var groups = [[t('Voice Recordings'), recordings], [t('From takes'), fromTakes], [t('Uploaded Audio'), uploads]]
    .filter(function (group) { return group[1].length > 0; });
  if (groups.length > 1) {
    groups.forEach(function (group) {
      itemsHtml += '<div class="source-picker-group-head">' + group[0] + '</div><div class="picker-children">';
      itemsHtml += group[1].map(sourceItemHtml).join('') + '</div>';
    });
  } else {
    itemsHtml += listed.map(sourceItemHtml).join('');
  }
  var corpora = corpusSongsHtml(currentId, matches, words.length > 0);
  if (words.length && !listed.length && !corpora) {
    itemsHtml += '<div class="source-corpora-none muted">' + t('No recording matches.') + '</div>';
  }
  itemsHtml += corpora;
  // As the style picker does: the search box is made once and stays; typing redraws only the list under it.
  var list = menu.querySelector('.source-picker-list');
  if (!$('source-filter') || !list) {
    menu.innerHTML = '<div class="picker-search-bar"><div class="picker-search-field">' + PICKER_SEARCH_SVG +
      '<input type="search" id="source-filter" placeholder="' + esc(t('Search recordings…')) +
      '" aria-label="' + esc(t('Search recordings…')) + '" autocomplete="off" value="' + esc(State.sourceFilter || '') + '" />' +
      '</div></div><div class="source-picker-list" role="listbox">' + itemsHtml + '</div>';
  } else {
    list.innerHTML = itemsHtml;
  }
}

/* ------------------------------------------ corpus songs, to cover as they are
   A corpus's analysis already made what a cover needs from a recording: the score,
   the heard words and the separated vocal. Its songs are offered below the
   recordings, folded by corpus, and picking one makes it a recording in one step. */
var SOURCE_CORPORA_KEY = 'yue2.source-corpora';

function sourceCorporaOpen() {
  try { return JSON.parse(localStorage.getItem(SOURCE_CORPORA_KEY) || '[]') || []; } catch (err) { return []; }
}

function saveSourceCorporaOpen(list) {
  try { localStorage.setItem(SOURCE_CORPORA_KEY, JSON.stringify(list)); } catch (err) { /* private mode */ }
}

async function loadCorpusSongs() {
  try {
    State.corpusSongs = await api('/api/corpus-songs');
  } catch (err) {
    State.corpusSongs = [];   // a server from before this: nothing to offer
  }
  paintSourcePickerMenu();
}

function corpusSongsHtml(currentId, matches, searching) {
  var groups = State.corpusSongs || [];
  var total = groups.reduce(function (sum, group) { return sum + group.songs.length; }, 0);
  if (!total) { return ''; }
  matches = matches || function () { return true; };
  var open = sourceCorporaOpen();
  var html = '<div class="source-corpora-head"><span>' + t('From your corpora') + '</span></div>';
  var shown = 0;
  groups.forEach(function (group) {
    var songs = group.songs.filter(function (song) { return matches(song.title); });
    if (!songs.length) { return; }
    shown += songs.length;
    var isOpen = Boolean(searching) || open.indexOf(group.id) >= 0;
    html += '<div class="lora-group" role="button" aria-expanded="' + isOpen + '" data-cgroup="' + esc(group.id) + '">' +
      PICKER_CHEV_SVG + '<span class="group-label">' + esc(group.name) + '</span>' +
      '<span class="count">' + songs.length + '</span></div>';
    if (!isOpen) { return; }
    html += '<div class="picker-children">';
    songs.forEach(function (song) {
      var meta = [song.key, song.tempo ? song.tempo + ' BPM' : ''].filter(Boolean).join(', ');
      var tip = song.source_id ? t('Already one of your recordings') :
        t('Use this song as a recording: its score and words come from the corpus, with nothing run again');
      var isSel = Boolean(song.source_id && song.source_id === currentId);
      html += '<div class="source-picker-item corpus-song' + (isSel ? ' selected' : '') +
        '" role="option" data-corpus-song="' + esc(song.id) + '" title="' + esc(tip) + '">' +
        '<div class="source-item-main"><span class="source-item-title">' + esc(song.title) + '</span>' +
        (song.source_id ? '<span class="source-item-score">\u2713 ' + t('added') + '</span>' : '') +
        (meta ? '<span class="source-item-meta">' + esc(meta) + '</span>' : '') +
        (song.caveat ? '<span class="source-item-caveat" title="' + t('Transcribe it again for the whole score with its chords') + '">' + t('score: {caveat}', { caveat: esc(tr(song.caveat)) }) + '</span>' : '') +
        '</div>' + (isSel ? PICKER_CHECK_SVG : '') + '</div>';
    });
    html += '</div>';
  });
  if (!shown) { return searching ? '' : html + '<div class="source-corpora-none muted">' + t('No corpus song matches.') + '</div>'; }
  return html;
}

async function useCorpusSong(songId) {
  var song = null;
  (State.corpusSongs || []).forEach(function (group) {
    group.songs.forEach(function (item) { if (item.id === songId) { song = item; } });
  });
  var id = song && song.source_id;
  closeSourcePicker();
  try {
    if (!id) {
      statusLine(t('Adding “{value}” from its corpus…', { value: song ? song.title : t('the song') }));
      var made = await api('/api/sources/from-corpus/' + encodeURIComponent(songId), { method: 'POST' });
      id = made.id;
      await loadSources();
      loadCorpusSongs();
      statusLine(t('Added “{title}” with its score{value} from the corpus.', { title: made.title, value: made.lyrics ? ' ' + t('and words') : '' }), 'good');
    }
    $('source-select').value = id;
    $('source-select').dispatchEvent(new Event('change'));
    fillCorpusSongStyle(songId, true);
    await takeRecordingWords(id);
  } catch (err) {
    statusLine(t('Could not add it: {message}', { message: err.message }), 'bad');
  }
}

function openSourcePicker() {
  var menu = $('source-picker-menu');
  var btn = $('source-picker-btn');
  if (!menu || !btn) { return; }
  menu.classList.remove('hidden');
  btn.setAttribute('aria-expanded', 'true');
  closeStylePicker();            // one list open at a time: each button stops its click reaching the other's
  closeLoraPicker();
  closePersonaPicker();
  State.sourceFilter = '';
  if ($('source-filter')) { $('source-filter').value = ''; }
  paintSourcePickerMenu();
  if ($('source-filter')) { $('source-filter').focus(); }
  loadCorpusSongs();
}

function closeSourcePicker() {
  var menu = $('source-picker-menu');
  var btn = $('source-picker-btn');
  if (!menu || !btn) { return; }
  menu.classList.add('hidden');
  btn.setAttribute('aria-expanded', 'false');
}

function toggleSourcePicker() {
  var menu = $('source-picker-menu');
  if (!menu) { return; }
  if (menu.classList.contains('hidden')) {
    openSourcePicker();
  } else {
    closeSourcePicker();
  }
}

function currentSource() {
  var id = $('source-select') ? $('source-select').value : '';
  for (var i = 0; i < State.sources.length; i++) { if (State.sources[i].id === id) { return State.sources[i]; } }
  return null;
}

/* The words follow the recording.  Words the app put in from one recording, unedited,
   give way to the next one's, or go if it has none: left in, a cover of one song
   was sung with another's words.  Words typed or edited in the box stay unless the
   user agrees to replace them, as Extract lyrics asks. */
var RECORDING_WORDS_KEY = 'yue2.recordingWords';

function sameWords(a, b) {
  return String(a || '').replace(/\r\n?/g, '\n').trim() === String(b || '').replace(/\r\n?/g, '\n').trim();
}

function recordingWords(text) {
  try {
    if (arguments.length) { localStorage.setItem(RECORDING_WORDS_KEY, text || ''); return text; }
    return localStorage.getItem(RECORDING_WORDS_KEY) || '';
  } catch (err) {
    if (arguments.length) { State.recordingWords = text || ''; }
    return State.recordingWords || '';
  }
}

async function takeRecordingWords(sourceId) {
  var box = $('lyrics');
  if (!box || State.mode !== 'cover' || !sourceId) { return; }
  var source = sourceById(sourceId);
  var words = '';
  try {
    // The words heard in the recording, else the words last used for a cover of it.
    var heard = await api('/api/sources/' + encodeURIComponent(sourceId) + '/lyrics');
    words = (heard && (heard.lyrics || heard.last_used)) || '';
  } catch (err) { return; }
  if ($('source-select').value !== sourceId || sameWords(box.value, words)) { return; }
  var theirs = !box.value.trim() || sameWords(box.value, recordingWords());
  if (!theirs) {
    if (!words) { return; }
    var name = source && source.title ? '\u201c' + source.title + '\u201d' : t('this recording');
    if (!await confirmModal({
      title: t('Replace lyrics'),
      message: t('Replace the words in the box with the words of {name}?', { name: name }),
      confirmText: t('Replace'),
      danger: true
    })) { return; }
  }
  box.value = words;
  recordingWords(words);
  box.dispatchEvent(new Event('input'));
  saveForm();
}

function sourceById(id) {
  for (var i = 0; i < State.sources.length; i++) { if (State.sources[i].id === id) { return State.sources[i]; } }
  return null;
}

function shouldShowWriteLyrics() {
  if (State.mode === 'song') { return true; }
  if (State.mode === 'cover') {
    var source = currentSource();
    if (!source) { return false; }
    var isMidi = Boolean(source.filename && source.filename.match(/\.midi?$/i));
    var isRec = Boolean(source.origin === 'recording');
    return isRec || isMidi;
  }
  return false;
}

function updateLyricsWriteVisibility() {
  var showBtn = shouldShowWriteLyrics();
  var btn = $('lyrics-write');
  if (btn) {
    btn.style.display = showBtn ? '' : 'none';
    if (showBtn && State.mode === 'cover') {
      btn.title = t('Draft lyrics to fit what was hummed, sung or played');
    } else if (showBtn) {
      btn.title = t('Draft lyrics from a short description');
    }
  }
}

/* A cover in the editor whose recording is not on this PC (#60: imported without it, or its recording deleted): it
   renders its own score, and what needs the recording stays greyed.  Choosing a recording links it. */
function recordingLessCover() {
  if (State.mode !== 'cover') { return null; }
  var owner = scoreOwner() || editorTake();
  if (!owner || !owner.id || owner.kind !== 'cover') { return null; }
  var here = owner.source_id && (State.sources || []).some(function (src) { return src.id === owner.source_id; });
  return here ? null : owner;
}

function paintRecordingLess() {
  var orphan = recordingLessCover();
  var alone = Boolean(orphan && !currentSource());
  var picker = $('source-picker');
  var note = $('recording-missing-note');
  if (!note && picker && picker.parentNode) {
    note = document.createElement('div');
    note.id = 'recording-missing-note';
    note.className = 'hint recording-missing hidden';
    picker.parentNode.insertBefore(note, picker.nextSibling);
  }
  if (note) {
    var ref = null;
    try { ref = orphan && orphan.recording_ref ? JSON.parse(orphan.recording_ref) : null; } catch (e) { ref = null; }
    note.textContent = alone ? t('Its recording is not on this PC ({value}): this cover renders its own score. Choose its recording here, or import it, to link it.',
      { value: (ref && (ref.title || ref.file)) || t('not named') }) : '';
    note.classList.toggle('hidden', !alone);
  }
  if ($('create-cover')) {
    if ($('create-cover').dataset.usual == null) { $('create-cover').dataset.usual = $('create-cover').textContent; }
    $('create-cover').textContent = alone ? t('Render this score') : $('create-cover').dataset.usual;
  }
}

async function linkRecording(take, sourceId) {
  try {
    await api('/api/takes/' + take.id + '/recording', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ source_id: sourceId })
    });
  } catch (err) {
    statusLine(t('Could not link the recording: {message}', { message: err.message }), 'bad');
    return;
  }
  take.source_id = sourceId;
  take.recording_ref = null;
  var listed = takeById(take.id);
  if (listed) { listed.source_id = sourceId; listed.recording_ref = null; }
  var src = (State.sources || []).filter(function (item) { return item.id === sourceId; })[0];
  statusLine(t('“{value}” is now this cover’s recording.', { value: src ? src.title : t('the recording') }), 'good');
  paintSource();
  loadTakes();
}

function paintSource() {
  var source = currentSource();
  var badge = $('score-badge');
  paintRecordingLess();
  if (HEAR.shown && (!source || source.id !== HEAR.shown)) { clearHearError(); }
  paintHearButton();
  paintAudition();
  updateLyricsWriteVisibility();

  var pickerLabel = $('source-picker-label');
  var isMidi = Boolean(source && source.filename && source.filename.match(/\.midi?$/i));
  var isRec = Boolean(source && source.origin === 'recording');
  if (pickerLabel) {
    var tag = isMidi ? ' [MIDI]' : (isRec ? (source.instrument ? ' [INST]' : ' [MIC]') : (source && source.has_score ? ' \u2713 ' + t('score') : ''));
    pickerLabel.textContent = source
      ? source.title + tag
      : t('Choose a recording…');
  }
  var items = document.querySelectorAll('.source-picker-item');
  items.forEach(function (el) {
    el.classList.toggle('selected', el.dataset.id === (source ? source.id : ''));
  });
  if ($('transcribe')) {
    $('transcribe').disabled = !source || isMidi;
    $('transcribe').title = isMidi ? t('MIDI files are converted to score on upload and do not need transcription') : '';
  }
  if ($('source-lyrics')) {
    $('source-lyrics').disabled = !source || isMidi || Boolean(source.instrument);
    $('source-lyrics').title = isMidi ? t('MIDI files do not have audio vocals for lyric extraction')
      : (source && source.instrument) ? t('Played on an instrument: there are no words to hear. Use Write lyrics.')
      : t('Write down the words this recording sings');
  }
  if ($('source-expand-song')) {
    var hasMelody = Boolean(source && (source.has_score || isMidi || $('abc').value.trim()));
    var holdsTune = !State.options || State.options.hook_available !== false;
    $('source-expand-song').disabled = !source || !holdsTune;
    $('source-expand-song').title = !source ? t('Choose a recording first')
      : !holdsTune ? t('The engine cannot hold a tune in a plan: rebuild the engine to use this.')
      : (hasMelody
        ? t('Expand this melody motif into a full multi-section song structure')
        : t('Transcribe this recording first to get melody notes to expand'));
  }
  if ($('audition')) { $('audition').disabled = !source; }
  if ($('source-delete')) { $('source-delete').disabled = !source; }
  if ($('source-tracks')) {
    $('source-tracks').classList.toggle('hidden', !source || !isMidi);
    $('source-tracks').disabled = !source || !isMidi;
  }

  if (!source) {
    badge.textContent = t('no score');
    badge.className = 'badge';
    paintSourceTempo(null);
    // An instrumental let go of its recording: the recording's score goes with it.
    if (State.mode === 'inst' && Selection.boxKind === 'source') { clearRecordingScore(); }
    followRecordingCap();
    paintInstSource();
    if (State.mode === 'cover') {
      statusLine(t('Choose a recording to start a cover.'));
    }
    return;
  }
  if (isMidi) {
    badge.className = 'badge ok';
    badge.textContent = t('MIDI score');
    if (State.mode === 'cover') {
      statusLine(t('Imported MIDI file. Score is ready to edit or cover.'), 'good');
    }
  } else {
    badge.className = 'badge' + (source.has_score ? ' ok' : '');
    badge.textContent = source.has_score ? t('score ready') : t('no score');
    if (State.mode === 'cover') {
      var map = {
        none: t('Not transcribed yet. Transcribe it to get a score.'),
        queued: t('Queued for transcription.'),
        running: t('Transcribing…'),
        done: t('Transcribed. The score is ready to edit.'),
        failed: t('Transcription failed: {value}', { value: tr(source.transcribe_error) || t('unknown error') })
      };
      var kind = source.transcribe_state === 'failed' ? 'bad' : (source.transcribe_state === 'done' ? 'good' : (source.transcribe_state === 'running' || source.transcribe_state === 'queued' ? 'wait' : ''));
      statusLine(map[source.transcribe_state] || (source.has_score ? t('Score ready to edit or cover.') : ''), kind);
    }
  }
  paintSourceTempo(source);
  // The box must hold this recording's score or nothing. Comparing ids matters:
  // this tested whether editorSourceId was set at all, so choosing a second
  // recording left the first one's score in the box, and a cover of the second was
  // rendered from the first one's melody.
  if ((State.mode === 'cover' || State.mode === 'inst') && !scoreTakeId() && !boxShowsSource(source.id)) {
    if (source.transcribe_state === 'done') {
      loadScore();
    } else if ($('abc').value.trim()) {
      $('abc').value = '';
      scoreBaseline('');
      setSelection({ formTakeId: Selection.formTakeId });
      setChart('');
      syncEditor();
    }
  }
  followRecordingCap();
  paintInstSource();
}

/* A score transcribed from a recording can describe a different length of music,
   and then its tempo is wrong: the cover follows the score, so it plays too slow
   or too fast. Both numbers are known here, so say so, with the tempo that fits. */
function paintSourceTempo(source) {
  var node = $('source-tempo');
  if (!node) { return; }
  var seconds = source && source.duration ? Number(source.duration) : 0;
  var estimate = source && source.score_seconds
    ? { seconds: Number(source.score_seconds), bpm: Number(source.score_bpm) || 120 }
    : null;
  // Not for a new take that kept its recording (an instrumental): it is old news there until the recording is chosen again.
  if (!estimate || !seconds || source.id === State.tempoQuiet) { node.textContent = ''; node.className = 'status'; return; }
  var ratio = estimate.seconds / seconds;
  if (ratio > 0.85 && ratio < 1.15) { node.textContent = ''; node.className = 'status'; return; }
  var fits = Math.round(estimate.bpm / ratio);
  node.textContent = t('The score describes {seconds}s of music for a {seconds2}s recording ({ratio}x), so its tempo is probably wrong. The score says {bpm} BPM and about {fits} fits the recording. {value} follows the score, so it plays at that tempo. Expand the score to change it.', { seconds: Math.round(estimate.seconds), seconds2: Math.round(seconds), ratio: ratio.toFixed(2), bpm: estimate.bpm, fits: fits, value: State.mode === 'inst' ? t('An instrumental') : t('A cover') });
  node.className = 'status bad';
}

async function deleteSource() {
  var source = currentSource();
  if (!source) { return; }
  await deleteSourceById(source.id);
}

async function deleteSourceById(id) {
  var source = sourceById(id);
  if (!source) { return; }
  var covers = source.take_count ? ' ' + t('Its {take_count} cover take(s) keep their audio and score, but cannot be rendered again from it.', { take_count: source.take_count }) : '';
  if (!await confirmModal({
    title: t('Delete recording'),
    message: t('Delete the recording “{title}” and its stems?{covers}', { title: source.title, covers: covers }),
    confirmText: t('Delete'),
    danger: true
  })) { return; }
  try {
    await api('/api/sources/' + id, { method: 'DELETE' });
  } catch (err) {
    statusLine(t('Could not delete: {message}', { message: err.message }), 'bad');
    return;
  }
  if ($('source-select').value === id) {
    $('source-select').value = '';
    // The box held this recording's score, or a cover take's copy of it.
    if (boxShowsSource(id)) {
      $('abc').value = '';
      scoreBaseline('');
      setChart('');
    }
    claimEditorFor(null);
  }
  await loadSources();
}

async function loadScore() {
  var source = currentSource();
  if (!source) { return; }
  // A take in the editor outranks a source transcription.  Without this guard a
  // finished job (paintJob reloads the sources) overwrites the plan that just
  // landed, and the render button then has nothing to point at.
  if (scoreTakeId()) { return; }
  // Already showing this recording's score: leave the box alone, edits and all.
  // This is the same mistake as in paintSource below it: the test was whether
  // editorSourceId was set, not whether it named THIS recording, so a cover of a
  // second recording was rendered from the first one's melody.
  if (boxShowsSource(source.id)) { return; }
  var selected = selectedTakeId();
  var full = await api('/api/sources/' + source.id);
  // Selecting a cover take switches to cover mode, which starts this load, and the
  // take is loaded into the column before the score arrives.  The take wins.  Going
  // on here cleared leftTakeId, and the next card click then took the take's own
  // words for an unsaved draft.
  if (scoreTakeId() || selectedTakeId() !== selected || currentSource() !== source) { return; }
  $('abc').value = full.abc || '';
  scoreBaseline(full.abc || '');
  // The recording owns the box now, empty score and all, so this does not fetch again.
  setSelection({ formTakeId: null, boxKind: 'source', boxId: source.id });
  setChart('');
  followRecordingCap();
  paintInstSource();
}

/* ------------------------------------------------ an instrumental from a recording
   The recording's transcription is the score, as a cover's is, so there is no plan
   to write. The score's own sections are the structure, one tag each, in the names
   the instrumental LoRA knows: a render pairs the two, and a tag short it stops a
   section early. Worked out here from the score in the box, which is what is sent;
   the server works them out again from the same score. */
var SCORE_SECTION_AS = { interlude: 'bridge', prechorus: 'pre-chorus', 'pre chorus': 'pre-chorus', solo: 'bridge',
  'break': 'bridge', breakdown: 'bridge', coda: 'outro', ending: 'outro' };

/* The length cap follows a recording's score: the score fixes the length, and 360
   seconds would cut a longer one short. Rounded up with about ten seconds to spare:
   a render that doesn't stop at the end of its score plays on to the cap, so the
   less room past the score, the shorter that overrun (#24). A cap typed by hand, or
   a take's own, is left alone; letting go of the recording goes back to the default. */
var DEFAULT_CAP = 360;

/* What a new take's cap starts at: the one in Settings (which starts at 360). */
function defaultCap() {
  var seconds = parseInt(setting('takes.cap', DEFAULT_CAP), 10);
  return seconds >= 10 && seconds <= 900 ? seconds : DEFAULT_CAP;
}

/* The cap the Length cap box stands for: what is in it, or, emptied, the one in Settings (an empty box is no cap of
   anyone's, not a cap of 360 seconds typed by hand). */
function capInBox() {
  var seconds = parseFloat(($('max-duration') || {}).value);
  return seconds >= 10 ? Math.min(900, seconds) : defaultCap();
}

function capForScore(abc) {
  var length = planLength(abc);
  if (!length || !length.seconds) { return null; }
  return Math.min(900, Math.ceil((length.seconds + 10) / 10) * 10);
}

function followRecordingCap() {
  var box = $('max-duration');
  if (!box || State.capTyped) { return; }
  var fromRecording = (State.mode === 'cover' || State.mode === 'inst') && Selection.boxKind === 'source' &&
    Boolean(currentSource()) && Selection.boxId === currentSource().id;
  var cap = fromRecording ? capForScore($('abc').value) : null;
  if (cap) {
    box.value = cap;
    State.capFromScore = true;
  } else if (State.capFromScore && !fromRecording) {
    box.value = defaultCap();
    State.capFromScore = false;
  } else {
    return;
  }
  if (State.mode === 'inst') { paintStructure(); }
  saveForm();
}

function clearRecordingScore() {
  $('abc').value = '';
  scoreBaseline('');
  setSelection({ formTakeId: Selection.formTakeId });
  setChart('');
  syncEditor();
}

function instFromRecording() { return State.mode === 'inst' && Boolean(currentSource()) && !State.newStructure; }

/* An instrumental open in the editor whose sections are being written afresh (Write a new structure): the structure
   is the editable list a new instrumental has, and the main button writes a plan from it into a new take. */
function newStructure() { return State.mode === 'inst' && Boolean(State.newStructure); }

/* A planned instrumental open in the editor: its score has sections, so they are listed to rearrange,
   as a recording's are. Without a plan, the structure is still only the brief for one. */
/* The kind of the take open in the editor: song, cover or instrumental ('' with none). */
function kindInEditor() {
  var id = takeIdInEditor();
  if (!id) { return ''; }
  if (State.formTake && State.formTake.id === id && State.formTake.kind) { return State.formTake.kind; }
  return (takeById(id) || {}).kind || '';
}

function instScored() {
  return State.mode === 'inst' && !currentSource() && !State.newStructure && Boolean(takeIdInEditor()) &&
    typeof scoreSectionSpans === 'function' && scoreSectionSpans($('abc').value).length > 0;
}

/* An instrumental open with its plan: the main button renders that score. */
function instPlanned() {
  return instScored() && kindInEditor() === 'instrumental';
}

/* An instrumental open with its plan, with Harmony or Plan variety changed from what that plan was written with: they
   steer the planner only, so Render this score would play the same plan; the main button writes a new one instead. */
function planSettingsChanged() {
  if (!instPlanned()) { return false; }
  var take = editorTake();
  if (!take) { return false; }
  var harmony = take.harmony !== null && take.harmony !== undefined && Number(take.harmony) !== harmonyStep();
  var variety = Boolean(take.variety) && $('variety') && take.variety !== $('variety').value;
  return Boolean(harmony || variety);
}

/* A song or a cover open with Instrumental chosen: the main button makes an instrumental of its score, in a new take
   (Make an instrumental), rather than rendering the song again. */
function instOfOpenTake() {
  return instScored() && kindInEditor() !== 'instrumental';
}

function scoreSections(abc) {
  var names = [];
  String(abc || '').replace(/^%[ \t]*([A-Za-z][\w -]*?)[ \t]*$/gm, function (whole, name) { names.push(name.trim().toLowerCase()); return whole; });
  return names.map(function (name, index) {
    if (SECTIONS.indexOf(name) >= 0) { return name; }
    if (name === 'silence') { return index === 0 ? 'intro' : (index === names.length - 1 ? 'outro' : 'bridge'); }
    return SCORE_SECTION_AS[name] || 'verse';
  });
}

/* Each section of the score, where it runs and what it was called there: the
   header, then that section alone, measured as planLength measures a whole score. */
function scoreSectionSpans(abc) {
  var text = String(abc || '');
  var pattern = /^%[ \t]*([A-Za-z][\w -]*?)[ \t]*$/gm;
  var marks = [];
  var found;
  while ((found = pattern.exec(text))) { marks.push({ at: found.index, after: pattern.lastIndex, was: found[1].trim().toLowerCase() }); }
  if (!marks.length) { return []; }
  var header = text.slice(0, marks[0].at);
  var names = scoreSections(text);
  var clockAt = 0;
  return marks.map(function (mark, index) {
    var body = text.slice(mark.after, index + 1 < marks.length ? marks[index + 1].at : text.length);
    var length = planLength(header + '\n' + body);
    var span = { name: names[index], was: mark.was, start: clockAt, end: clockAt + (length ? length.seconds : 0) };
    clockAt = span.end;
    return span;
  });
}

/* Notes in the Vocal voice: an instrumental whose score has any would sing, so the
   server gives them to the Ins voice first. */
/* The notes the Vocal voice sings, each a syllable's place.  A note tied on from the one before is that note held,
   not another to sing, so it is not counted. */
function vocalNotes(abc) {
  var voice = null, notes = 0, tied = false;
  String(abc || '').split('\n').forEach(function (raw) {
    var line = raw.trim();
    if (line.indexOf('V:') === 0) { voice = line.slice(2).trim().split(/\s+/)[0] || null; return; }
    if (!line || line.charAt(0) === '%' || /^[A-Za-z]:/.test(line) || voice !== 'Vocal') { return; }
    var body = line.replace(/"[^"]*"/g, '').replace(/![^!]*!/g, '').replace(/\[[A-Za-z]:[^\]]*\]/g, '');
    var note = /[_^=]*[A-Ga-g][,']*[0-9\/]*(-?)/g, found;
    while ((found = note.exec(body))) {
      if (!tied) { notes += 1; }
      tied = found[1] === '-';
    }
  });
  return notes;
}

function instRecordingProblem() {
  if (!$('abc').value.trim()) { return t('Transcribe this recording first: its score is what the instrumental plays.'); }
  return '';
}

/* What an instrumental shows with a recording chosen and without: the planner's
   controls go, since nothing is planned, and the main button renders. */
function paintInstSource() {
  if (State.mode !== 'inst') { return; }
  var fromRecording = instFromRecording();
  ['harmony-field', 'variety-field', 'plan-actions'].forEach(function (id) {
    if ($(id)) { $(id).style.display = fromRecording ? 'none' : ''; }
  });
  if ($('auto-wrap')) { $('auto-wrap').style.display = fromRecording ? 'none' : ''; }
  if ($('create-inst')) { $('create-inst').textContent = fromRecording ? t('Create instrumental') : (instPlanned() ? (planSettingsChanged() ? t('Write a new plan') : t('Render this score')) : (instOfOpenTake() ? t('Make an instrumental') : t('Write score plan')));
    $('create-inst').title = planSettingsChanged() ? t('Harmony and Plan variety apply to a new plan, written into a new take. Render this score keeps this take\'s plan.') : '';
  }
  // The hint the mode switch left says to write a plan, which a recording does without.
  var hint = t('Write a score plan to start a song from scratch.');
  var played = t('Create instrumental plays the recording\'s score, with no vocal and no plan to write.');
  var shown = $('render-status') ? $('render-status').textContent : '';
  if (fromRecording && shown === hint) { statusLine(played); }
  if (!fromRecording && shown === played) { statusLine(hint); }
  // A sung melody is given to an instrument by the server, as the tune the render plays.
  if (fromRecording && $('abc').value.trim() && vocalNotes($('abc').value)) {
    statusLine(t('The score has a sung melody: the instrumental plays it on an instrument.'));
  }
  paintStructure();
}

/* Each mode keeps its own recording: a cover's is not an instrumental's, and an
   instrumental starts with none. */
function rememberSourceFor(before, after) {
  var select = $('source-select');
  if (!select || before === after) { return; }
  State.sourceByMode = State.sourceByMode || {};
  if (before === 'inst' || select.value) { State.sourceByMode[before] = select.value; }
  if (after === 'inst') {
    select.value = State.sourceByMode.inst || '';
  } else if (after === 'cover') {
    if (State.sourceByMode.cover) { select.value = State.sourceByMode.cover; }
    if (!select.value && State.sources.length) { select.value = State.sources[0].id; }
  }
}

/* ------------------------------------------------------------------ vocal ---
   YuE2 has no vocal parameter: the model reads a [Tags] block, which is the style
   field, and a [Lyrics] block. So these chips edit the style text itself. That way
   the take stores the choice and a re-render reproduces it. */
var VOCAL_SEX = [
  { value: 'any', label: t('Any'), phrase: '' },
  { value: 'female', label: t('Female'), phrase: 'female vocal' },
  { value: 'male', label: t('Male'), phrase: 'male vocal' },
  { value: 'duet', label: t('Duet'), phrase: 'duet, male and female voices' }
];
var VOCAL_TONE = ['breathy', 'raspy', 'powerful', 'soft', 'deep', 'youthful', 'airy', 'gritty'];

function styleHas(text, word) {
  return new RegExp('\\b' + word + '\\b', 'i').test(text);
}

function tidyStyle(text) {
  return text
    .replace(/\s*,\s*,+/g, ', ')
    .replace(/^[\s,]+/, '')
    .replace(/[\s,]+$/, '')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

/* A style can say "female" anywhere, not only in the chips' own phrase: a learned
   style reads "intimate female lead vocals". Whichever the text names last is the
   voice it asks for. \bmale\b does not match inside "female". */
function currentVocalSex() {
  var style = $('style').value;
  if (/\bduet\b/i.test(style)) { return 'duet'; }
  var female = style.toLowerCase().lastIndexOf('female');
  var male = -1;
  style.replace(/\bmale\b/gi, function (word, at) { male = at; return word; });
  if (female < 0 && male < 0) { return 'any'; }
  return female > male ? 'female' : 'male';
}

/* Edits the style part by part, keeping what each part says about the voice: choosing
   Male turns "intimate female lead vocals" into "intimate male lead vocals" rather than
   leaving it to contradict a "male vocal" added at the end. Any drops the word; Duet
   drops it and adds its own phrase. */
function setVocalSex(value) {
  var option = VOCAL_SEX.filter(function (item) { return item.value === value; })[0] || VOCAL_SEX[0];
  var bare = /^(vocal|vocals|voice|voices|lead|lead vocal|lead vocals|singer)$/i;
  var parts = $('style').value.split(',').map(function (part) { return part.trim(); }).filter(function (part) {
    // The chips' own phrases go; they are put back below if still wanted.
    return part && !/^(male|female)\s+(vocal|vocals|voice|voices)$/i.test(part) && !/^duet\b/i.test(part) &&
      !/^male and female voices$/i.test(part) &&
      // Scraps of the duet phrase ("male and") that an earlier version left behind.
      !/^((fe)?male|and|\s)+$/i.test(part);
  }).map(function (part) {
    if (value === 'male') { return part.replace(/\bfemale\b/gi, function (w) { return w[0] === 'F' ? 'Male' : 'male'; }); }
    if (value === 'female') { return part.replace(/\bmale\b/gi, function (w) { return w[0] === 'M' ? 'Female' : 'female'; }); }
    return part.replace(/\b(fe)?male\b\s*/gi, '').replace(/\s{2,}/g, ' ').trim();
  }).filter(function (part) { return part && !bare.test(part); });
  var said = parts.some(function (part) { return value !== 'any' && value !== 'duet' && new RegExp('\\b' + value + '\\b', 'i').test(part); });
  if (option.phrase && !said) { parts.push(option.phrase); }
  $('style').value = tidyStyle(parts.join(', '));
  paintVocals();
}

function toggleVocalTone(word) {
  var style = $('style').value;
  if (styleHas(style, word)) {
    style = style.replace(new RegExp('\\s*,?\\s*' + word + '\\b', 'i'), '');
  } else {
    style = style ? style + ', ' + word : word;
  }
  $('style').value = tidyStyle(style);
  paintVocals();
}

function paintVocals() {
  var sex = currentVocalSex();
  var style = $('style').value;
  $('vocal-sex').innerHTML = VOCAL_SEX.map(function (item) {
    return '<button class="chip' + (item.value === sex ? ' active' : '') + '" data-sex="' + item.value + '">' +
      esc(item.label) + '</button>';
  }).join('');
  $('vocal-tone').innerHTML = VOCAL_TONE.map(function (word) {
    return '<button class="chip' + (styleHas(style, word) ? ' active' : '') + '" data-tone="' + word + '">' +
      esc(word) + '</button>';
  }).join('');
  if (typeof syncStylePickerLabel === 'function') { syncStylePickerLabel(); }
}

var IDENTITIES_LIST = [];
var PERSONAS_LIST = IDENTITIES_LIST;

async function loadVocalIdentities(preferredId, preferredLora) {
  try {
    IDENTITIES_LIST = await api('/api/identities');
  } catch (err) {
    IDENTITIES_LIST = [];
  }
  PERSONAS_LIST = IDENTITIES_LIST;
  paintStyleLoras();
}

var loadVocalPersonas = loadVocalIdentities;

/* The main page says what the app is doing. Renders and plans show on the engine card
   already; a corpus being prepared works on the CPU lane and says nothing outside its
   own screen, so closing that screen leaves the app looking idle while it works.
   This badge is that missing line: the corpus name is not shown because there is one
   number worth reading — how many of its songs are done. */
var CORPUS_POLL_BUSY = 4000;
var CORPUS_POLL_IDLE = 30000;

/* A stage that has settled is finished, whether it worked or not. Counting only
   successes would leave a corpus that failed one song reading "10 of 11" for ever,
   with nothing running and no way to tell it from work in progress.  So the count
   is what has settled, and a failure lands where it can be seen: on the corpus. */
var CORPUS_STAGES = ['vocals_state', 'lyrics_state', 'score_state', 'style_state'];

function corpusProgressOf(detail) {
  var songs = (detail.songs || []).filter(function (song) { return song.include; });
  var settled = 0;
  var failed = 0;
  var active = 0;
  var started = false;
  songs.forEach(function (song) {
    var states = CORPUS_STAGES.map(function (key) { return song[key]; });
    if (states.some(function (state) { return state && state !== 'none'; })) { started = true; }
    if (states.indexOf('queued') >= 0 || states.indexOf('running') >= 0) { active += 1; return; }
    if (states.every(function (state) { return state === 'done' || state === 'failed'; })) {
      settled += 1;
      if (states.indexOf('failed') >= 0) { failed += 1; }
    }
  });
  return {
    id: detail.id,
    name: detail.name,
    done: settled,
    total: songs.length || Number((detail.summary || {}).included) || 0,
    failed: failed,
    started: started,
    busy: Boolean(detail.busy) || active > 0
  };
}

/* The page's HTML is read into memory once at start-up, so a change to it needs a
   restart; the scripts and styles are read from disk every time. This builds the
   badge when the markup does not have it yet, so the page and the script can be
   deployed separately and the badge appears either way. */
function corporaBadge() {
  var button = $('corpora-badge');
  if (button) { return button; }
  var right = document.querySelector('.topbar-right');
  if (!right) { return null; }
  button = document.createElement('button');
  button.id = 'corpora-badge';
  button.className = 'pill corpora hidden';
  button.title = t('Corpora, and what the app is preparing');
  button.innerHTML = '<span class="corpora-dot" aria-hidden="true"></span>' +
    '<span id="corpora-text">' + t('Corpora') + '</span>';
  right.appendChild(button);
  wireCorporaBadge(button);
  return button;
}

/* The listener goes on once, from whichever path produced the element: the markup
   has it now, the script may have built it, and only one of those runs. */
function wireCorporaBadge(button) {
  if (!button || button.dataset.wired) { return; }
  button.dataset.wired = '1';
  button.addEventListener('click', function () {
    openIdentities();
    var target = State.activeCorpus || State.openCorpus;
    if (target) { showIdentity(target); }
  });
}

function paintCorporaBadge() {
  var button = corporaBadge();
  if (!button) { return; }
  // Only hide if options have definitively arrived and training is not available.
  if (State.options && !trainingAvailable()) {
    button.classList.add('hidden');
    button.classList.remove('shown');
    return;
  }
  var progress = State.corpusProgress || {};
  var ids = Object.keys(progress);
  if (!ids.length) {
    button.classList.add('hidden');
    button.classList.remove('shown');
    return;
  }
  var busy = null;
  var unfinished = null;
  var started = null;
  ids.forEach(function (id) {
    var item = progress[id];
    if (item.busy && !busy) { busy = item; }
    if (item.total && item.done < item.total && !unfinished) { unfinished = item; }
    if (item.started && !started) { started = item; }
  });
  // A corpus whose LoRA is training is the one to show, and it is busy until it ends.
  var training = State.training ? progress[State.training.identity_id] : null;
  var savedActive = null;
  try { savedActive = localStorage.getItem('yue2_active_corpus'); } catch (e) {}
  // Active corpus takes precedence: training, open in view, busy working, unfinished,
  // recently active/opened, saved in storage, or most recent.
  var active = training || (IDENTITY.id && progress[IDENTITY.id]) ||
               busy ||
               unfinished ||
               (State.activeCorpus && progress[State.activeCorpus]) ||
               (savedActive && progress[savedActive]) ||
               (State.openCorpus && progress[State.openCorpus]) ||
               started ||
               progress[ids[0]];
  var shown = active || progress[ids[0]];
  State.openCorpus = shown ? shown.id : null;
  State.activeCorpus = shown ? shown.id : null;
  button.classList.remove('hidden');
  button.classList.add('shown');
  var isBusy = Boolean((shown && shown.busy) || training);
  button.classList.toggle('busy', isBusy);
  var failed = shown ? (Number(shown.failed) || 0) : 0;
  // A settled failure is not work in progress, so it gets its own mark rather than
  // a pulse: the count alone would read as a corpus that never finished.
  button.classList.toggle('trouble', failed > 0 && !isBusy);
  var name = shown ? shown.name : t('Corpora');
  var text = esc(name || t('Corpora'));
  var job = training && State.currentJob && State.currentJob.kind === 'train' ? State.currentJob : null;
  var trainPct = job && job.progress ? ' ' + Math.round(job.progress * 100) + '%' : '';
  if (training) {
    text += ' <span class="count">' + t('training') + trainPct + '</span>';
  } else if (shown && (shown.started || shown.total)) {
    text += ' <span class="count">' + shown.done + ' of ' + shown.total + '</span>';
  }
  if ($('corpora-text').innerHTML !== text) { $('corpora-text').innerHTML = text; }
  var trouble = failed ? ' ' + tn(failed, '{n} song did not analyse.', '{n} songs did not analyse.') : '';
  button.title = training
    ? t('{name}: training its LoRA{value}. Click to open it.', { name: training.name, value: job && job.value && job.max ? t(', step {value} of {max}', { value: job.value, max: job.max }) : '' })
    : (shown && shown.busy)
    ? t('{name}: {done} of {total} songs settled, still working. Click to open it.', { name: shown.name, done: shown.done, total: shown.total })
    : (shown ? t('{name}: {done} of {total} settled.{trouble} Click to open it.', { name: shown.name, done: shown.done, total: shown.total, trouble: trouble })
             : t('Your corpora. Click to open them.'));
}

async function pollCorpora() {
  var busy = false;
  try {
    IDENTITIES_LIST = await api('/api/identities');
  } catch (err) {
    // Try again: returning here without a next time left the badge frozen on its last
    // count, still pulsing, after one failed call during a restart.
    clearTimeout(State.corpusTimer);
    State.corpusTimer = setTimeout(pollCorpora, CORPUS_POLL_IDLE);
    return;
  }
  var progress = {};
  for (var i = 0; i < IDENTITIES_LIST.length; i++) {
    var item = IDENTITIES_LIST[i];
    var id = item.id;
    if (item.progress) {
      // The list says how far each corpus has got: no need to fetch them whole, every song of every corpus.
      progress[id] = { id: id, name: item.name, done: item.progress.done, total: item.progress.total,
                       failed: item.progress.failed, started: item.progress.started, busy: item.progress.busy };
      if (item.progress.busy) { busy = true; }
      continue;
    }
    try {
      var detail = await api('/api/identities/' + id);   // a server from before the list carried progress
      progress[id] = corpusProgressOf(detail);
      IDENTITIES_LIST[i] = detail;
      if (detail.busy) { busy = true; }
    } catch (err) { /* leave this one out rather than lie about it */ }
  }
  State.corpusProgress = progress;
  PERSONAS_LIST = IDENTITIES_LIST;
  paintCorporaBadge();
  paintCorpusCards();
  if (typeof paintStyleLoras === 'function') { paintStyleLoras(); }
  clearTimeout(State.corpusTimer);
  State.corpusTimer = setTimeout(pollCorpora, busy ? CORPUS_POLL_BUSY : CORPUS_POLL_IDLE);
}

/* Whether a newer release is out.  The app asks once a day on its own — the answer rides
   in the state it already polls — and the menu's Check for updates asks now, whatever the
   daily setting says.  The item answers where it was clicked: a notice that sends you
   somewhere else to read it is a notice nobody reads. */
State.updateChecking = false;
State.updateAnswer = null;

function updatePill() {
  var pill = $('update-pill');
  if (pill) { return pill; }
  var right = document.querySelector('.topbar-right');
  if (!right) { return null; }
  pill = document.createElement('button');
  pill.id = 'update-pill';
  pill.className = 'pill update hidden';
  pill.innerHTML = '<span class="update-dot" aria-hidden="true"></span><span id="update-text"></span>';
  var version = $('app-version');
  if (version && version.parentNode === right) { right.insertBefore(pill, version.nextSibling); }
  else { right.insertBefore(pill, right.firstChild); }
  pill.addEventListener('click', function () { actOnUpdate(); });
  return pill;
}

/* Built here as well as in the markup, so the script and the page can be deployed apart:
   the page's HTML is read at start-up, the script on every load. */
function updateMenuItem() {
  var item = $('menu-update');
  if (!item) {
    var menu = $('brand-menu');
    if (!menu) { return null; }
    item = document.createElement('button');
    item.id = 'menu-update';
    item.className = 'menu-item';
    item.setAttribute('role', 'menuitem');
    item.innerHTML = '<svg class="menu-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="2"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><polyline points="21 3 21 9 15 9"/></svg>' +
      '<span id="menu-update-text">' + t('Check for updates') + '</span>';
    menu.appendChild(item);
  }
  if (!item.dataset.wired) {
    item.dataset.wired = '1';
    item.addEventListener('click', function () {
      // A version to get is the action: the same click gets it, as the pill does.  Asking
      // is for when there is nothing to act on yet.
      if ((State.update || {}).newer) { actOnUpdate(); return; }
      checkForUpdates();
    });
  }
  return item;
}

/* Open a link in the system's default browser rather than inside the launcher's
   app window, so downloads and SmartScreen prompts appear in the user's regular browser. */
function openExternal(url) {
  if (!url) { return; }
  api('/api/update/open', {
    method: 'POST',
    body: JSON.stringify({ url: url })
  }).then(function (res) {
    if (!res || !res.opened) {
      window.open(url, '_blank', 'noopener');
    }
  }).catch(function () {
    window.open(url, '_blank', 'noopener');
  });
}

/* Somewhere to go.  A Windows install has an installer to run, which is the whole of its
   update, and a Mac a disk image to drag the new app from; a Docker copy has to be pulled and rebuilt, so what it wants is the release page
   — its notes end with the two commands — and the installer beside it would be no use to it
   at all.  Neither install updates itself: the app only ever tells you. */
function updateLink() {
  var info = State.update || {};
  if (info.install === 'windows' || info.install === 'macos') { return info.installer || info.notes || ''; }
  return info.notes || info.installer || '';
}

function updateAdvice(info) {
  if (info.install === 'windows') { return t('Download the installer and run it over this one; your library and models are kept.'); }
  if (info.install === 'macos') { return t('Download it, quit Yeufonic, and drag the new one into Applications; your library and models are kept.'); }
  return t('Then {value}.', { value: info.line || 'git pull && docker compose up -d --build' });
}

/* The installer is not signed, so its hash is the one thing that says a download arrived
   whole.  Nobody memorises a SHA-256, but showing it costs nothing and it is checkable. */
function updateHash(info) {
  return info.sha256 ? ' SHA-256 ' + String(info.sha256).replace(/^sha256:/, '') : '';
}

/* Two lines for a terminal, on the clipboard.  A Docker copy is updated by hand, and
   sending someone to a page to copy them out of it is a step for nothing.  The page is
   still there to read what changed. */
function copyForTerminal(text) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    return navigator.clipboard.writeText(text);
  }
  // A copy served over plain http on a LAN address has no clipboard API at all, so the
  // old way, with a box nobody sees.
  var box = document.createElement('textarea');
  box.value = text;
  box.setAttribute('readonly', '');
  box.style.position = 'fixed';
  box.style.top = '-1000px';
  document.body.appendChild(box);
  box.select();
  var copied = false;
  try { copied = document.execCommand('copy'); } catch (err) { copied = false; }
  document.body.removeChild(box);
  return copied ? Promise.resolve() : Promise.reject(new Error(t('the browser refused the copy')));
}

var UPDATE_MODAL_POLL = null;

function formatUpdateBytes(bytes) {
  if (!bytes || bytes <= 0) { return '0 B'; }
  if (bytes < 1024 * 1024) { return (bytes / 1024).toFixed(1) + ' KB'; }
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

function closeUpdateModal() {
  if (UPDATE_MODAL_POLL) {
    clearInterval(UPDATE_MODAL_POLL);
    UPDATE_MODAL_POLL = null;
  }
  var modal = $('update-modal');
  if (modal) { modal.classList.add('hidden'); }
}

function openUpdateModal(info) {
  info = info || State.update || {};
  var modal = $('update-modal');
  if (!modal) { return; }

  var titleEl = $('update-modal-title');
  var closeBtn = $('update-modal-close');
  var bodyEl = $('update-modal-body');
  var actionsEl = $('update-modal-actions');
  var version = info.latest || '';

  closeBtn.onclick = function () {
    closeUpdateModal();
  };

  function renderPrompt() {
    titleEl.textContent = t('Update to Yeufonic {version}', { version: version });
    closeBtn.textContent = t('Cancel');
    closeBtn.onclick = closeUpdateModal;

    bodyEl.innerHTML =
      '<p class="update-modal-desc">' + t('A newer version of Yeufonic is available (<strong>v{value}</strong> → <strong>v{version}</strong>).', { value: info.current || '0.0.0', version: version }) + '</p>' +
      '<p class="update-modal-desc" style="margin-top: 8px;">' + t('Yeufonic will download the installer directly to your <strong>Downloads</strong> folder and verify it.') + '</p>' +
      '<p class="muted small" style="margin-top: 8px;">' + t('Your library, settings, LoRAs and models will all be kept.') + '</p>';

    actionsEl.innerHTML = '';

    var cancelBtn = document.createElement('button');
    cancelBtn.type = 'button';
    cancelBtn.className = 'ghost';
    cancelBtn.textContent = t('Cancel');
    cancelBtn.onclick = closeUpdateModal;
    actionsEl.appendChild(cancelBtn);

    var dlBtn = document.createElement('button');
    dlBtn.type = 'button';
    dlBtn.className = 'primary';
    dlBtn.textContent = t('Download update');
    dlBtn.onclick = function () { startDownloadFlow(); };
    actionsEl.appendChild(dlBtn);
  }

  function renderDownloading(dlState) {
    titleEl.textContent = t('Downloading Yeufonic {version}', { version: version });
    closeBtn.textContent = t('Cancel');
    closeBtn.onclick = function () {
      api('/api/update/download/cancel', { method: 'POST' }).catch(function () {});
      closeUpdateModal();
    };

    var progress = Math.min(100, Math.round((dlState.progress || 0) * 100));
    var bytesInfo = formatUpdateBytes(dlState.downloaded_bytes);
    if (dlState.total_bytes > 0) {
      bytesInfo += ' / ' + formatUpdateBytes(dlState.total_bytes);
    }

    bodyEl.innerHTML =
      '<p class="update-modal-desc">' + t('Downloading <code>{value}</code>...', { value: dlState.filename || ('Yeufonic-Setup-' + version + '.exe') }) + '</p>' +
      '<div class="update-progress-wrap">' +
        '<div class="update-progress-bar">' +
          '<div class="update-progress-fill" style="width: ' + progress + '%;"></div>' +
        '</div>' +
        '<div class="update-progress-info">' +
          '<span>' + bytesInfo + '</span>' +
          '<span>' + progress + '%</span>' +
        '</div>' +
      '</div>';

    actionsEl.innerHTML = '';
    var cancelBtn = document.createElement('button');
    cancelBtn.type = 'button';
    cancelBtn.className = 'ghost';
    cancelBtn.textContent = t('Cancel');
    cancelBtn.onclick = function () {
      api('/api/update/download/cancel', { method: 'POST' }).catch(function () {});
      closeUpdateModal();
    };
    actionsEl.appendChild(cancelBtn);
  }

  function renderDone(dlState) {
    if (UPDATE_MODAL_POLL) {
      clearInterval(UPDATE_MODAL_POLL);
      UPDATE_MODAL_POLL = null;
    }
    titleEl.textContent = t('Update ready to install');
    closeBtn.textContent = '✕';
    closeBtn.onclick = closeUpdateModal;

    var fname = dlState.filename || ('Yeufonic-Setup-' + version + '.exe');
    bodyEl.innerHTML =
      '<div class="update-success-badge">' +
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>' +
        '<span>' + t('Download complete &amp; verified') + '</span>' +
      '</div>' +
      '<p class="update-modal-desc">' + t('<strong>{fname}</strong> has been saved to your <strong>Downloads</strong> folder.', { fname: fname }) + '</p>' +
      '<p class="muted small" style="margin-top: 8px;">' + t('Click <strong>Run installer</strong> to start updating now. The installer will ask you to quit Yeufonic first (right-click its icon by the clock, then Quit), and carries on when you have.') + '</p>';

    actionsEl.innerHTML = '';

    var revealBtn = document.createElement('button');
    revealBtn.type = 'button';
    revealBtn.className = 'ghost';
    revealBtn.textContent = t('Show in folder');
    revealBtn.onclick = function () {
      api('/api/update/reveal', { method: 'POST' }).catch(function (err) {
        statusLine(t('Could not open folder: {value}', { value: err.message || err }), 'bad');
      });
    };
    actionsEl.appendChild(revealBtn);

    var closeActionBtn = document.createElement('button');
    closeActionBtn.type = 'button';
    closeActionBtn.className = 'ghost';
    closeActionBtn.textContent = t('Close');
    closeActionBtn.onclick = closeUpdateModal;
    actionsEl.appendChild(closeActionBtn);

    var installBtn = document.createElement('button');
    installBtn.type = 'button';
    installBtn.className = 'primary';
    installBtn.textContent = t('Run installer');
    installBtn.onclick = async function () {
      installBtn.disabled = true;
      installBtn.textContent = t('Starting installer…');
      try {
        await api('/api/update/launch', { method: 'POST' });
        bodyEl.innerHTML =
          '<p class="update-modal-desc">' + t('Starting installer... You may close this Yeufonic window.') + '</p>';
      } catch (err) {
        installBtn.disabled = false;
        installBtn.textContent = t('Run installer');
        statusLine(t('Could not launch installer: {value}', { value: err.message || err }), 'bad');
      }
    };
    actionsEl.appendChild(installBtn);
  }

  function renderError(msg) {
    if (UPDATE_MODAL_POLL) {
      clearInterval(UPDATE_MODAL_POLL);
      UPDATE_MODAL_POLL = null;
    }
    titleEl.textContent = t('Download failed');
    closeBtn.textContent = '✕';
    closeBtn.onclick = closeUpdateModal;

    bodyEl.innerHTML =
      '<p class="update-error-text">' + t('Could not complete download:') + '</p>' +
      '<p class="muted small" style="margin-top: 6px; word-break: break-word;">' + (msg || t('Unknown error occurred.')) + '</p>' +
      '<p class="update-modal-desc" style="margin-top: 10px;">' + t('You can retry, or download the installer directly via your browser.') + '</p>';

    actionsEl.innerHTML = '';

    var browserBtn = document.createElement('button');
    browserBtn.type = 'button';
    browserBtn.className = 'ghost';
    browserBtn.textContent = t('Download in browser');
    browserBtn.onclick = function () {
      openExternal(info.installer || info.notes);
      closeUpdateModal();
    };
    actionsEl.appendChild(browserBtn);

    var closeActionBtn = document.createElement('button');
    closeActionBtn.type = 'button';
    closeActionBtn.className = 'ghost';
    closeActionBtn.textContent = t('Close');
    closeActionBtn.onclick = closeUpdateModal;
    actionsEl.appendChild(closeActionBtn);

    var retryBtn = document.createElement('button');
    retryBtn.type = 'button';
    retryBtn.className = 'primary';
    retryBtn.textContent = t('Try again');
    retryBtn.onclick = function () { startDownloadFlow(); };
    actionsEl.appendChild(retryBtn);
  }

  async function pollDownload() {
    try {
      var dl = await api('/api/update/download');
      if (!dl) { return; }
      if (dl.status === 'downloading') {
        renderDownloading(dl);
      } else if (dl.status === 'done') {
        renderDone(dl);
      } else if (dl.status === 'error') {
        renderError(dl.error);
      }
    } catch (err) {
      // transient network error while polling local backend
    }
  }

  async function startDownloadFlow() {
    renderDownloading({ progress: 0, downloaded_bytes: 0, total_bytes: 0, filename: 'Yeufonic-Setup-' + version + '.exe' });
    try {
      var res = await api('/api/update/download', { method: 'POST' });
      if (res && res.status === 'done') {
        renderDone(res);
        return;
      }
    } catch (err) {
      renderError(err.message || t('Could not initiate download.'));
      return;
    }
    if (UPDATE_MODAL_POLL) { clearInterval(UPDATE_MODAL_POLL); }
    UPDATE_MODAL_POLL = setInterval(pollDownload, 400);
  }

  modal.classList.remove('hidden');

  // Check current status before deciding view:
  api('/api/update/download').then(function (dl) {
    if (dl && dl.status === 'downloading') {
      renderDownloading(dl);
      if (UPDATE_MODAL_POLL) { clearInterval(UPDATE_MODAL_POLL); }
      UPDATE_MODAL_POLL = setInterval(pollDownload, 400);
    } else if (dl && dl.status === 'done' && dl.filename && dl.filename.indexOf(version) !== -1) {
      renderDone(dl);
    } else {
      renderPrompt();
    }
  }).catch(function () {
    renderPrompt();
  });
}

/* Acting on it: a Windows install runs the installer, and a Docker copy gets the commands
   to paste.  Neither updates itself, so this is as far as the app can take anyone. */
async function actOnUpdate() {
  var info = State.update || {};
  if (info.install !== 'windows' && info.line) {
    copyForTerminal(info.line).then(function () {
      State.updateAnswer = t('Copied — paste it in a terminal');
      paintUpdateMenuItem();
      seenUpdate();
    }).catch(function () {
      var url = updateLink();
      if (url) { openExternal(url); }
      State.updateAnswer = t('Could not copy — here is the release page');
      paintUpdateMenuItem();
      seenUpdate();
    });
    return;
  }
  var url = updateLink();
  if (!url) { return; }

  if (info.install === 'windows') {
    openUpdateModal(info);
    seenUpdate();
    return;
  }

  openExternal(url);
  seenUpdate();
}

function seenUpdate() {
  var info = State.update || {};
  if (!info.newer || info.seen) { return; }
  info.seen = true;
  paintUpdate(info);
  api('/api/update/seen', { method: 'POST', headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ version: info.latest }) }).catch(function () {});
}

async function checkForUpdates() {
  if (State.updateChecking) { return; }
  State.updateChecking = true;
  var label = $('menu-update-text');
  if (label) { label.textContent = t('Checking…'); }
  try {
    var info = await api('/api/update/check', { method: 'POST' });
    State.updateAnswer = updateAnswerOf(info);
    paintUpdate(info);
  } catch (err) {
    State.updateAnswer = t('Could not check for updates.');
  } finally {
    State.updateChecking = false;
    paintUpdateMenuItem();
  }
}

function updateAnswerOf(info) {
  if (!info || !info.latest) { return t('Could not check for updates.'); }
  if (!info.newer) { return t('Up to date (v{current}).', { current: info.current }); }
  return t('{latest} is out — get it.', { latest: info.latest });
}

function paintUpdateMenuItem() {
  var label = $('menu-update-text');
  if (!label || State.updateChecking) { return; }
  var info = State.update || {};
  if (State.updateAnswer) { label.textContent = State.updateAnswer; return; }
  // Something to get is an action, so it says so, in one line; otherwise the item asks.
  label.textContent = (info.newer && info.latest) ? t('Get {latest}', { latest: info.latest }) : t('Check for updates');
  var item = $('menu-update');
  if (item) {
    if (info.newer && info.latest) {
      item.title = t('Version {latest} is out. {updateAdvice}{updateHash}', { latest: info.latest, updateAdvice: updateAdvice(info), updateHash: updateHash(info) });
    } else {
      item.removeAttribute('title');
    }
  }
}

function paintUpdate(info) {
  if (info) { State.update = info; }
  var known = State.update || {};
  var pill = updatePill();
  var show = Boolean(known.newer && known.latest && !known.seen);
  if (pill) {
    pill.classList.toggle('hidden', !show);
    pill.classList.toggle('shown', show);
    var text = $('update-text');
    if (text && show) { text.textContent = t('{latest} available', { latest: known.latest }); }
    if (show) {
      pill.title = t('Version {latest} is out; this build is v{current}. {updateAdvice}{updateHash}', { latest: known.latest, current: known.current, updateAdvice: updateAdvice(known), updateHash: updateHash(known) });
    } else {
      pill.removeAttribute('title');
    }
  }
  updateMenuItem();
  paintUpdateMenuItem();
}

function identityName(id) {
  if (!id) { return null; }
  for (var i = 0; i < IDENTITIES_LIST.length; i++) {
    if (IDENTITIES_LIST[i].id === id) { return IDENTITIES_LIST[i].name; }
  }
  return null;
}

var personaName = identityName;

/* The LoRA a training run's other files belong to, as loras.run_lora on the server:
   its checkpoints (name_step950), the trainer's best copy, and a previous run set
   aside under a date (name_20260920_step50). */
function loraRunOf(file) {
  var stem = String(file || '').replace(/\.safetensors$/i, '');
  var found = /^(.+?)(?:_\d{8}(?:_\d{4})?)?(?:_step\d+|_best)?$/.exec(stem);
  return (found ? found[1] : stem) + '.safetensors';
}

function getIdentityLoRAs(identity) {
  if (!identity) { return []; }
  // The engine's list became a catalogue of entries when the style picker was
  // added; this one only ever wanted the names.
  var allLoras = ((State.options && State.options.loras) || []).map(function (item) {
    return typeof item === 'string' ? item : item.name;
  });
  var matches;
  if (identity.lora) {
    // The corpus records its LoRA's file name: that file, its checkpoints and any
    // previous run set aside. A name search missed "First Second" in first_second_lora.
    matches = allLoras.filter(function (l) { return l === identity.lora || loraRunOf(l) === identity.lora; });
  } else {
    var trigger = (identity.trigger_word || '').toLowerCase();
    var name = (identity.name || '').toLowerCase().replace(/[^a-z0-9]/g, '');
    matches = allLoras.filter(function (l) {
      var lower = l.toLowerCase();
      return (trigger && lower.indexOf(trigger) !== -1) || (name && lower.indexOf(name) !== -1);
    });
  }
  matches.sort(function (a, b) {
    var aBest = a.indexOf('_best') !== -1;
    var bBest = b.indexOf('_best') !== -1;
    if (aBest && !bBest) { return -1; }
    if (!aBest && bBest) { return 1; }
    var aStep = (a.match(/step(\d+)/) || [])[1];
    var bStep = (b.match(/step(\d+)/) || [])[1];
    if (aStep && bStep) { return parseInt(bStep, 10) - parseInt(aStep, 10); }
    return a.localeCompare(b);
  });
  return matches;
}

var getPersonaLoRAs = getIdentityLoRAs;


/* ---------------------------------------------------------------- settings */
var SETTINGS_GROUPS = [
  { id: 'audio', title: t('Audio, Takes & Stems'), summary: t('Output format, loudness, length cap, stem separation and SoundFonts') },
  { id: 'training', title: t('LoRA Training'), summary: t('Planner and acoustic branches, prior preservation, semantic tokens and song limits') },
  { id: 'voice', title: t('Voice Training'), summary: t('How much singing a recorded voice learns from, and for how long') },
  { id: 'llm', title: t('External LLM & Lyrics'), summary: t('Provider, API connection, model selection and recording transcription') },
  { id: 'art', title: t('Take Pictures'), summary: t('Automatic artwork generation, local klein or external image model') },
  { id: 'system', title: t('Appearance & System'), summary: t('Theme, backdrop tint, update checks and MCP server') }
];

function setting(key, fallback) {
  var value = (State.settings || {})[key];
  return value === undefined || value === null || value === '' ? fallback : value;
}

function renderSettingRow(item) {
  var control;
  if (item.type === 'select') {
    control = '<select data-key="' + esc(item.key) + '">' + item.options.map(function (option) {
      var label = option.custom ? option.label : tr(option.label);
      return '<option value="' + esc(option.value) + '"' + (option.value === item.value ? ' selected' : '') +
        (option.disabled ? ' disabled' : '') + '>' + esc(label) + '</option>';
    }).join('') + '</select>';
    if (item.key === 'appearance.theme' && window.CustomThemes && typeof window.CustomThemes.themeActionsHtml === 'function') {
      control = '<div class="theme-setting-control">' + control + window.CustomThemes.themeActionsHtml(item.value) + '</div>';
    }
  } else if (item.type === 'password') {
    // The saved key never comes back from the server, only whether there is one,
    // so the box starts empty and a new key typed into it replaces the old.
    control = '<div class="api-key-control">' +
      '<input type="text" class="setting-masked-input" autocomplete="off" spellcheck="false" ' +
      'data-lpignore="true" data-1p-ignore="true" data-bwignore="true" data-form-type="other" ' +
      'data-secret="1" data-key="' + esc(item.key) + '" value="" placeholder="' +
      (item.saved ? t('Saved. Type a new key to replace it') : t('Paste your key')) + '">' +
      '<button type="button" class="ghost small btn-toggle-mask" title="' + t('Reveal or hide what you type') + '">' + t('Show') + '</button>' +
      (item.saved ? '<button type="button" class="ghost small btn-remove-secret" data-remove="' + esc(item.key) + '">' + t('Remove') + '</button>' : '') +
    '</div>';
  } else if (item.type === 'backdrop') {
    control = backdropControl(item);
  } else if (item.key === 'llm.model') {
    var models = State.llmModels || [];
    var hasModels = models.length > 0;
    var curVal = item.value || '';
    var selectHtml = '<select id="select-llm-model" class="llm-model-select' + (hasModels ? '' : ' hidden') + '" style="' + (hasModels ? 'display:block;' : 'display:none;') + '">' +
      '<option value="">-- ' + (hasModels ? t('Select from {modelsCount} available models', { modelsCount: models.length }) : t('Select model')) + ' --</option>' +
      models.map(function (m) {
        var isSel = (m.id === curVal);
        return '<option value="' + esc(m.id) + '"' + (isSel ? ' selected' : '') + '>' + esc(m.label || m.name || m.id) + '</option>';
      }).join('') +
    '</select>';

    control = '<div class="llm-model-control">' +
      '<div class="llm-model-input-group">' +
        '<input type="text" spellcheck="false" data-key="' + esc(item.key) + '" id="input-llm-model" value="' + esc(item.value) + '" placeholder="' + t('e.g. gemini-2.5-flash') + '">' +
        '<button type="button" id="btn-fetch-models" class="ghost small" title="' + t('Fetch available models from provider API') + '">' + t('Fetch Models') + '</button>' +
      '</div>' +
      selectHtml +
      '<div id="fetch-models-status" class="hint llm-models-status">' +
        (hasModels ? t('✓ Loaded {modelsCount} models', { modelsCount: models.length }) : '') +
      '</div>' +
    '</div>';
  } else if (item.type === 'textarea') {
    // Words rather than a name: a box of two lines that grows with what is typed (fitSettingBox).
    control = '<textarea rows="2" spellcheck="true" data-key="' + esc(item.key) + '"' +
      (item.max_length ? ' maxlength="' + item.max_length + '"' : '') + '>' + esc(item.value || '') + '</textarea>';
  } else {
    control = '<input type="text" spellcheck="false" data-key="' + esc(item.key) + '" value="' + esc(item.value) + '"' +
      (item.max_length ? ' maxlength="' + item.max_length + '"' : '') + '>';
  }
  // A setting that only means something when another one has a given value, such
  // as the lyrics method with an external LLM, carries a note saying what it needs.
  var needs = item.requires
    ? '<div class="setting-help hidden" data-needs="' + esc(item.key) + '">' + esc(tr(item.requires_note || '')) + '</div>'
    : '';
  // The klein size chosen may not be installed; the other then draws, and this says so.
  if (item.key === 'art.klein') { needs += '<div class="setting-help hidden" id="klein-fallback"></div>'; }
  return '<div class="setting-row">' +
    '<div class="setting-text">' +
      '<div class="setting-label">' + esc(tr(item.label)) + '</div>' +
      '<div class="setting-help">' + esc(tr(item.help || '')) + '</div>' +
      needs +
    '</div>' +
    '<div class="setting-control">' + control + '<span class="saved" data-saved="' + esc(item.key) + '"></span></div>' +
  '</div>';
}

/* A settings text box as tall as its words, from two lines up to the CSS's max-height. */
function fitSettingBox(box) {
  if (!box || box.tagName !== 'TEXTAREA' || !box.offsetParent) { return; }
  box.style.height = 'auto';
  box.style.height = box.scrollHeight + 2 + 'px';
}

function fitSettingBoxes(root) {
  Array.prototype.forEach.call((root || document).querySelectorAll('.setting-control textarea'), fitSettingBox);
}

function paintSettings() {
  // The settings about disk space live in the Storage window, beside what they act on.
  var list = (State.settingSpec || []).filter(function (item) { return item.section !== 'storage'; });
  var container = $('settings-list');
  if (!container) { return; }
  if (!State.openSettingGroups) {
    State.openSettingGroups = { audio: false, training: false, llm: false, art: false, system: false };
  } else {
    Array.prototype.forEach.call(container.querySelectorAll('details.settings-group[data-group]'), function (el) {
      State.openSettingGroups[el.dataset.group] = el.open;
    });
  }
  var byGroup = {};
  list.forEach(function (item) {
    var g = item.group || 'system';
    if (!byGroup[g]) { byGroup[g] = []; }
    byGroup[g].push(item);
  });
  container.innerHTML = SETTINGS_GROUPS.map(function (group) {
    var items = byGroup[group.id] || [];
    if (!items.length) { return ''; }
    var isOpen = Boolean(State.openSettingGroups[group.id]);
    var sessionLocal = Boolean(State.llmStatus && State.llmStatus.session_local_only);
    var headBanner = group.id === 'llm'
      ? '<div id="settings-llm-session-banner" class="llm-session-banner' + (sessionLocal ? '' : ' hidden') + '">' +
          '<span>' + t('Switched to <strong>local LLMs</strong> for this session after an external API error. Your saved External LLM settings remain intact for next restart.') + '</span>' +
          '<button type="button" id="btn-resume-external-llm" class="ghost small">' + t('Resume External LLM') + '</button>' +
        '</div>'
      : '';
    var foot = group.id === 'llm'
      ? '<div id="settings-llm-test" class="setting-group-foot">' +
          '<button type="button" id="btn-test-llm" class="ghost small">' + t('Test LLM Connection') + '</button>' +
          '<span id="test-llm-status" class="hint"></span>' +
        '</div>'
      : '';
    return '<details class="settings-group" data-group="' + esc(group.id) + '"' + (isOpen ? ' open' : '') + '>' +
      '<summary class="settings-group-head">' +
        '<span class="settings-group-title">' + esc(group.title) + '</span>' +
        '<span class="settings-group-summary">' + esc(group.summary) + '</span>' +
      '</summary>' +
      '<div class="settings-group-body">' +
        headBanner +
        items.map(renderSettingRow).join('') +
        foot +
      '</div>' +
    '</details>';
  }).join('');
  Array.prototype.forEach.call(container.querySelectorAll('details.settings-group[data-group]'), function (el) {
    el.addEventListener('toggle', function () {
      if (State.openSettingGroups) { State.openSettingGroups[el.dataset.group] = el.open; }
    });
  });
  paintSettingRequirements();
  paintBackdropRow();
  fitSettingBoxes(container);
}

function renderLLMAlertBody(alert) {
  var model = alert.model || t('External LLM');
  var code = alert.status_code ? 'HTTP ' + alert.status_code : t('Connection Error');
  var countNote = alert.count > 1 ? ' ' + t('({count} failed requests)', { count: alert.count }) : '';
  return '<p class="hint">' + t('The external LLM (<strong>{model}</strong>) returned <strong>{code}</strong>{countNote}:', { model: esc(model), code: esc(code), countNote: esc(countNote) }) + '</p>' +
    '<div class="llm-alert-error">' + esc(tr(alert.message) || t('The external LLM request could not be completed.')) + '</div>' +
    '<p class="hint">' + t('The current task automatically fell back to local processing on this PC.') + '</p>' +
    '<p class="hint">' + t('You can switch to <strong>local LLMs for the rest of this session</strong> (until Yeufonic is restarted) so remaining tasks do not keep retrying the external API, or <strong>keep trying the external LLM</strong> if you have resolved the issue (for example, after increasing your API spending cap).') + '</p>';
}

function openLLMAlertModal(alert) {
  var modal = $('llm-alert-modal');
  if (!modal || !alert) { return; }
  State.seenLlmAlertId = alert.id;
  var title = alert.status_code === 429 ? t('External LLM Quota / Spending Cap Reached') : t('External LLM Error');
  if ($('llm-alert-title')) { $('llm-alert-title').textContent = title; }
  if ($('llm-alert-body')) { $('llm-alert-body').innerHTML = renderLLMAlertBody(alert); }
  modal.classList.remove('hidden');
}

function closeLLMAlertModal() {
  var modal = $('llm-alert-modal');
  if (modal) { modal.classList.add('hidden'); }
}

async function handleLLMSessionAction(action) {
  closeLLMAlertModal();
  try {
    var res = await api('/api/llm/session-fallback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: action })
    });
    paintLLMStatus(res);
  } catch (err) {
    /* next pollState will sync */
  }
}

function paintLLMStatus(status) {
  State.llmStatus = status || { session_local_only: false, configured_external: false, alert: null };
  var sessionLocal = Boolean(State.llmStatus.session_local_only);
  var pill = $('llm-session-pill');
  if (pill) {
    pill.classList.toggle('hidden', !sessionLocal);
  }
  var banner = $('settings-llm-session-banner');
  if (banner) {
    banner.classList.toggle('hidden', !sessionLocal);
  }
  var alert = State.llmStatus.alert;
  var modal = $('llm-alert-modal');
  if (alert && alert.id) {
    if (State.seenLlmAlertId !== alert.id) {
      openLLMAlertModal(alert);
    } else if (modal && !modal.classList.contains('hidden') && $('llm-alert-body')) {
      $('llm-alert-body').innerHTML = renderLLMAlertBody(alert);
    }
  } else if (modal && !modal.classList.contains('hidden')) {
    closeLLMAlertModal();
  }
}

/* Grey out a setting whose requirement is not met, and say why.  Separate from
   paintSettings because a save updates the values without redrawing the sheet,
   which would take the cursor out of a field being typed in. */
function paintSettingRequirements() {
  var list = $('settings-list');
  if (!list) { return; }
  (State.settingSpec || []).forEach(function (item) {
    if (!item.requires) { return; }
    var met = Object.keys(item.requires).every(function (key) {
      // "pictures" is not a setting: it is whether anything here can draw a take's picture
      if (key === 'pictures') { return Boolean(State.picturesPossible) === (item.requires[key] === 'possible'); }
      var wanted = item.requires[key];
      var actual = setting(key, '');
      return Array.isArray(wanted) ? wanted.indexOf(actual) >= 0 : actual === wanted;
    });
    var control = list.querySelector('[data-key="' + item.key + '"]');
    if (control) { control.disabled = !met; }
    var note = list.querySelector('[data-needs="' + item.key + '"]');
    if (note) { note.classList.toggle('hidden', met); }
  });
  paintKleinFallback();
}

/* "The 9B is not installed here, so the 4B draws": when the klein chosen in Settings cannot draw on
   this PC and another one does, rather than leaving the choice to look as if it had taken. */
var KLEIN_NAMES = { '4b': t('FLUX.2 klein 4B'), '9b': t('FLUX.2 klein 9B'), flux3: t('FLUX 3 klein'), fibo2: t('FIBO 2.0') };
function paintKleinFallback() {
  var note = $('klein-fallback');
  if (!note) { return; }
  var klein = State.klein || {};
  var chosen = setting('art.klein', '4b');
  var have = klein.installed || [];
  var shown = Boolean(have.length && KLEIN_NAMES[chosen] && have.indexOf(chosen) < 0);
  // The server says which draws; an older server did not, and then the 9B came first.
  var drawing = klein.drawing || (have.indexOf('9b') >= 0 ? '9b' : (have[0] || ''));
  if (shown) {
    var why = chosen === '9b' && klein.engine === 'yue2cpp'
      ? t('The 9B is not set up here (it needs its model and Qwen 3 8B as GGUF in the models folder: see the guide)')
      : chosen === 'flux3' && klein.engine === 'yue2cpp'
        ? t('FLUX 3 klein is not set up here (it needs its GGUF model and Qwen3-VL 4B as GGUF in the models folder: see the guide)')
        : chosen === 'fibo2' && klein.engine === 'yue2cpp'
          ? t('FIBO 2.0 does not draw with the yue2.cpp engine')
          : t('{value}’s files are not installed here', { value: KLEIN_NAMES[chosen] });
    note.textContent = t('{why}, so {value} draws.', { why: why, value: KLEIN_NAMES[drawing] || t('another') });
  }
  note.classList.toggle('hidden', !shown);
}

async function fetchLLMModels(isBackground) {
  var btn = $('btn-fetch-models');
  var status = $('fetch-models-status');
  var sel = $('select-llm-model');
  var urlEl = $('settings-list') ? $('settings-list').querySelector('input[data-key="llm.api_url"]') : null;
  var keyEl = $('settings-list') ? $('settings-list').querySelector('input[data-key="llm.api_key"]') : null;
  var modelInput = $('input-llm-model');

  var apiUrl = (urlEl ? urlEl.value.trim() : '') || setting('llm.api_url', '');
  var apiKey = (keyEl ? keyEl.value.trim() : '') || setting('llm.api_key', '');

  if (isBackground && !apiKey && apiUrl.indexOf('localhost') === -1 && apiUrl.indexOf('127.0.0.1') === -1) {
    return;
  }

  if (btn) { btn.disabled = true; }
  if (status) {
    status.style.color = 'var(--muted)';
    status.textContent = t('Fetching models…');
  }

  try {
    var body = {};
    if (apiUrl) { body.api_url = apiUrl; }
    if (apiKey) { body.api_key = apiKey; }

    var res = await api('/api/settings/llm-models', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });

    var models = (res && res.models) || [];
    State.llmModels = models;

    if (sel) {
      var currentVal = (modelInput ? modelInput.value.trim() : '') || setting('llm.model', '');
      var optionsHtml = '<option value="">' + t('-- Select from {modelsCount} available models --', { modelsCount: models.length }) + '</option>';
      models.forEach(function (m) {
        var isSel = (m.id === currentVal);
        optionsHtml += '<option value="' + esc(m.id) + '"' + (isSel ? ' selected' : '') + '>' + esc(m.label || m.name || m.id) + '</option>';
      });
      sel.innerHTML = optionsHtml;
      sel.classList.remove('hidden');
      sel.style.display = 'block';
    }

    if (status) {
      status.style.color = 'var(--good, #4ade80)';
      status.textContent = t('✓ Found {modelsCount} models', { modelsCount: models.length });
    }
  } catch (err) {
    if (!isBackground) {
      if (status) {
        status.style.color = 'var(--bad, #f87171)';
        status.textContent = '\u2717 ' + (err.message || t('Could not fetch models'));
      }
    } else {
      if (status) { status.textContent = ''; }
    }
  } finally {
    if (btn) { btn.disabled = false; }
  }
}

async function testLLMConnection() {
  var btn = $('btn-test-llm');
  var status = $('test-llm-status');
  if (!btn || !status) { return; }
  btn.disabled = true;
  status.style.color = 'var(--muted)';
  status.textContent = t('Testing connection…');
  try {
    var body = {};
    var urlEl = $('settings-list') ? $('settings-list').querySelector('input[data-key="llm.api_url"]') : null;
    var keyEl = $('settings-list') ? $('settings-list').querySelector('input[data-key="llm.api_key"]') : null;
    var modelEl = $('settings-list') ? $('settings-list').querySelector('input[data-key="llm.model"]') : null;
    if (urlEl && urlEl.value) { body.api_url = urlEl.value.trim(); }
    if (keyEl && keyEl.value) { body.api_key = keyEl.value.trim(); }
    if (modelEl && modelEl.value) { body.model = modelEl.value.trim(); }

    var res = await api('/api/settings/test-llm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    paintLLMStatus({ session_local_only: false, configured_external: setting('llm.provider') === 'external', alert: null });
    status.style.color = 'var(--good, #4ade80)';
    status.textContent = t('✓ Connected! ({value}, {value2}ms)', { value: res.model || '', value2: res.latency_ms || 0 });
  } catch (err) {
    status.style.color = 'var(--bad, #f87171)';
    status.textContent = '\u2717 ' + (err.message || t('Connection failed'));
  } finally {
    btn.disabled = false;
  }
}

async function saveSetting(input) {
  var key = input.dataset.key;
  // An empty secret box means "keep the saved one": it starts empty, so leaving it
  // must not wipe the key. Remove is the way to clear it.
  if (input.dataset.secret && !input.value.trim()) { return; }
  var mark = $('settings-list').querySelector('[data-saved="' + key + '"]');
  try {
    var data = await api('/api/settings', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: key, value: input.value })
    });
    adoptSettings(data.settings);
    // The page's words come with the page (app/locales.py), so another language is another page.
    if (key === 'ui.language') { window.location.reload(); return; }
    if (data.llm_status) { paintLLMStatus(data.llm_status); }
    paintSettingRequirements();
    if (input.dataset.secret) {
      // Saved, so it leaves the page: the box goes back to saying there is one.
      input.value = '';
      input.placeholder = t('Saved. Type a new key to replace it');
    }
    if (key === 'appearance.theme') { paintSettings(); }
    if (key === 'llm.model') {
      var sel = $('select-llm-model');
      if (sel) { sel.value = input.value; }
    }
    if (mark) {
      mark.textContent = t('saved');
      setTimeout(function () { if (mark) { mark.textContent = ''; } }, 1800);
    }
  } catch (err) {
    if (mark) { mark.textContent = err.message; mark.style.color = 'var(--bad)'; }
  }
}

function adoptSettings(spec) {
  State.settingSpec = spec || [];
  var values = {};
  State.settingSpec.forEach(function (item) {
    values[item.key] = item.value;
    if (item.key === 'appearance.theme' && Array.isArray(item.custom_themes)) {
      State.customThemes = item.custom_themes;
    }
  });
  var capWas = State.settings ? State.settings['takes.cap'] : undefined;
  State.settings = values;
  // The cap in the box follows the one in Settings while it is nobody's: not typed, not a recording's,
  // not a take's.  The first time the settings arrive, that means a box still at the page's own 360.
  var box = $('max-duration');
  if (box && values['takes.cap'] && !State.capTyped && !State.capFromScore && !State.formTake &&
      (capWas === undefined ? String(box.value) === String(DEFAULT_CAP) : capWas !== values['takes.cap'])) {
    box.value = defaultCap();
  }
  applyTheme();
  applyUiStyle();
  adoptBackdrop();
  adoptVisualizerSettings();
  if (typeof editorOpen === 'function' && editorOpen()) { paintEditor(); }
}

/* The visualizer's settings as the server last said them.  Only a change there (Settings, or another browser) is taken
   up: re-applying the same value on every poll put back a scene chosen in the visualizer whenever its save had not
   landed yet, or had been refused. */
var VIS_SEEN = {};

function adoptVisualizerSettings() {
  if (!window.Visualizer) { return; }
  var vis = window.Visualizer;
  var wanted = {
    mini: setting('appearance.mini_visualizer', 'on') === 'on',
    art: setting('appearance.visualizer_art', 'sleeve'),
    mode: setting('appearance.visualizer_mode', 'yeufonic'),
  };
  var fresh = function (key) {
    var moved = VIS_SEEN[key] !== wanted[key];
    VIS_SEEN[key] = wanted[key];
    return moved;
  };
  var changed = false;
  if (fresh('mini') && vis.miniEnabled !== wanted.mini) {
    vis.miniEnabled = wanted.mini;
    changed = true;
    if (wanted.mini && typeof vis.startMini === 'function') { vis.startMini(); }   // its loop runs only while on
  }
  if (fresh('art') && vis.artMode !== wanted.art) {
    vis.artMode = wanted.art;
    changed = true;
    if (vis.isOpen) { vis.updateArtworkDisplay(); }
  }
  if (fresh('mode') && vis.mode !== wanted.mode) {
    vis.mode = wanted.mode;
    changed = true;
    if (vis.isOpen) { vis.updateArtworkDisplay(); }
  }
  if (changed && vis.isOpen) {
    vis.updateButtonsState();
  }
}

/* ------------------------------------------------------------------- themes
   The theme is a setting, shown as data-theme on the page's root, which the style
   sheet's theme blocks key on. Dark is the style sheet's own. "Match the computer"
   follows the system's light or dark, and changes with it. Remembered in the
   browser too, so a reload paints in the right theme before the settings arrive. */
var THEMES = ['dark', 'light', 'studio', 'contrast'];
var SYSTEM_LIGHT = window.matchMedia ? window.matchMedia('(prefers-color-scheme: light)') : null;

var _lastAppliedThemeSig = '';

function applyTheme() {
  var chosen = setting('appearance.theme', 'studio');
  var root = document.documentElement;
  if (chosen && chosen.indexOf('custom:') === 0 && window.CustomThemes) {
    var customObj = window.CustomThemes.findSavedById(chosen.slice(7));
    if (customObj) {
      var sig = 'custom:' + customObj.id + ':' + (customObj.updated_at || '') + ':' + JSON.stringify(customObj.colors || {}) + ':' + (customObj.base || '');
      try { localStorage.setItem('yue2.theme', chosen); } catch (err) { /* private mode */ }
      if (sig !== _lastAppliedThemeSig) {
        _lastAppliedThemeSig = sig;
        window.CustomThemes.applyCustomObject(customObj, true);
        repaintTheme();
      }
      return;
    }
  }
  if (window.CustomThemes) {
    window.CustomThemes.clearApplied();
    window.CustomThemes.clearCache();
  }
  var theme = chosen === 'system' ? (SYSTEM_LIGHT && SYSTEM_LIGHT.matches ? 'light' : 'dark') : chosen;
  if (THEMES.indexOf(theme) < 0) { theme = 'studio'; }
  try { localStorage.setItem('yue2.theme', chosen); } catch (err) { /* private mode */ }
  var before = _lastAppliedThemeSig || root.dataset.theme || 'dark';
  if (theme === 'dark') { delete root.dataset.theme; } else { root.dataset.theme = theme; }
  _lastAppliedThemeSig = theme;
  if (before !== theme) { repaintTheme(); }
}

if (SYSTEM_LIGHT && SYSTEM_LIGHT.addEventListener) {
  SYSTEM_LIGHT.addEventListener('change', function () {
    if (setting('appearance.theme', 'studio') === 'system') { applyTheme(); }
  });
}

var UI_STYLES = ['slate', 'default'];

function applyUiStyle() {
  var chosen = setting('appearance.ui_style', 'slate');
  if (UI_STYLES.indexOf(chosen) < 0) { chosen = 'slate'; }
  try { localStorage.setItem('yue2.uiStyle', chosen); } catch (err) { /* private mode */ }
  var root = document.documentElement;
  if (chosen === 'default') { delete root.dataset.uiStyle; } else { root.dataset.uiStyle = chosen; }
}

/* ------------------------------------------------------- the backdrop's colour
   The page behind the takes tinted with a hue of the user's choosing, at a strength from a breath of colour
   to a rich one.  The cards, the bar at the top and every window keep the theme's own colours, and the high
   contrast theme is left black.  A setting of the app's (appearance.backdrop, "on:<hue>:<strength>" or
   "off:..." with the choice kept), so every window onto the app has it; this browser keeps a copy only to
   draw it before the settings arrive. */
var BACKDROP_COPY = 'yue2.backdropCopy';
var BACKDROP_TRIAL = 'yue2.backdrop';          // where the first trial of it was kept, by this browser alone
var BACKDROP_MOVING = false;                  // a slider held: the settings read meanwhile do not take it back

function backdropFrom(text) {
  var parts = String(text || '').split(':');
  var hue = Number(parts[1]), strength = Number(parts[2]);
  return {
    on: parts[0] === 'on',
    hue: parts.length === 3 && isFinite(hue) ? Math.min(359, Math.max(0, Math.round(hue))) : 265,
    strength: parts.length === 3 && isFinite(strength) ? Math.min(1, Math.max(0.1, strength)) : 0.5
  };
}

function backdropText(choice) {
  return (choice.on ? 'on' : 'off') + ':' + choice.hue + ':' + (Math.round(choice.strength * 100) / 100);
}

function backdropChoice() {
  if (State.settings && State.settings['appearance.backdrop'] !== undefined) {
    return backdropFrom(State.settings['appearance.backdrop']);
  }
  var copy = null;
  try { copy = localStorage.getItem(BACKDROP_COPY); } catch (err) { copy = null; }
  return backdropFrom(copy);
}

function applyBackdrop(choice) {
  choice = choice || backdropChoice();
  var root = document.documentElement;
  if (!root) { return; }
  root.classList.toggle('backdrop-hue', choice.on);
  root.style.setProperty('--backdrop-h', String(choice.hue));
  root.style.setProperty('--backdrop-s', String(choice.strength));
  try { localStorage.setItem(BACKDROP_COPY, backdropText(choice)); } catch (err) { /* private mode */ }
}
applyBackdrop();

/* Once the settings have arrived: the trial's choice, kept only by this browser, becomes the setting if the
   app has none yet; then the setting is drawn. */
function adoptBackdrop() {
  var trial = null;
  try { trial = JSON.parse(localStorage.getItem(BACKDROP_TRIAL) || 'null'); } catch (err) { trial = null; }
  if (trial && typeof trial === 'object') {
    try { localStorage.removeItem(BACKDROP_TRIAL); } catch (err) { /* private mode */ }
    if (!setting('appearance.backdrop', '')) {
      var kept = backdropText(backdropFrom((trial.on ? 'on' : 'off') + ':' + trial.hue + ':' + trial.strength));
      saveBackdrop(kept);
      return;
    }
  }
  if (!BACKDROP_MOVING) { applyBackdrop(); }
}

function saveBackdrop(text) {
  if (State.settings) { State.settings['appearance.backdrop'] = text; }
  applyBackdrop(backdropFrom(text));
  return api('/api/settings', {
    method: 'PUT', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ key: 'appearance.backdrop', value: text })
  }).catch(function () { /* an app from before the setting: it stays as drawn until the next reload */ });
}

/* Its row in Settings, where the spec puts it: a switch, the hue and the strength, each seen at once as it
   moves, and kept when let go. */
function backdropControl(item) {
  var choice = backdropFrom(item.value);
  return '<div class="backdrop-control" data-backdrop-row>' +
    '<label class="backdrop-on"><input type="checkbox" data-backdrop="on"' + (choice.on ? ' checked' : '') + '> ' + t('Tint') + '</label>' +
    '<label class="backdrop-slider">' + t('Hue') + ' <input type="range" class="backdrop-hue" data-backdrop="hue" min="0" max="359" step="1" value="' + choice.hue + '"></label>' +
    '<label class="backdrop-slider">' + t('Strength') + ' <input type="range" class="backdrop-strength" data-backdrop="strength" min="0.1" max="1" step="0.05" value="' + choice.strength + '"></label>' +
  '</div>';
}

function paintBackdropRow() {
  var row = document.querySelector('#settings-list [data-backdrop-row]');
  if (!row) { return; }
  function chosen(event) {
    if (!event.target.dataset || !event.target.dataset.backdrop) { return; }
    event.stopPropagation();          // the settings list's own handlers save text boxes; this saves itself
    var on = row.querySelector('[data-backdrop="on"]');
    if (event.target.dataset.backdrop !== 'on') { on.checked = true; }   // moving a slider means wanting it
    var next = {
      on: on.checked,
      hue: Number(row.querySelector('[data-backdrop="hue"]').value),
      strength: Number(row.querySelector('[data-backdrop="strength"]').value)
    };
    paintBackdropSliders(row, next);
    BACKDROP_MOVING = event.type === 'input';
    if (event.type === 'input') { applyBackdrop(next); } else { saveBackdrop(backdropText(next)); }
  }
  row.addEventListener('input', chosen);
  row.addEventListener('change', chosen);
  paintBackdropSliders(row, backdropChoice());
}

/* The strength slider runs from grey to the chosen hue, so it shows what it will do. */
function paintBackdropSliders(row, choice) {
  var strength = row.querySelector('.backdrop-strength');
  if (strength) {
    strength.style.background = 'linear-gradient(to right, hsl(' + choice.hue + ' 10% 30%), hsl(' + choice.hue + ' 75% 50%))';
  }
}

/* A colour the theme sets, for what the script draws itself. */
function themeColour(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/* What the script draws in colour, drawn again in the new theme's. */
function repaintTheme() {
  if (typeof wave !== 'undefined') { wave._cachedColors = null; }
  if (typeof drawWave === 'function') { try { drawWave(); } catch (err) { /* nothing on show */ } }
  var big = $('notation-big');
  if (big && big.offsetParent && typeof renderNotationView === 'function') { try { renderNotationView(); } catch (err) { /* ditto */ } }
  // the equalizer's graph is drawn in the theme's colours too
  if (window.Rack) {
    if (typeof window.Rack.invalidateTheme === 'function') { window.Rack.invalidateTheme(); }
    if (typeof window.Rack.drawPeq === 'function') { try { window.Rack.drawPeq(); } catch (err) { /* no rack yet */ } }
  }
}

function openBrandMenu() {
  var menu = $('brand-menu');
  if (menu) { menu.classList.remove('hidden'); }
  var brand = $('brand');
  if (brand) { brand.setAttribute('aria-expanded', 'true'); }
}

/* About: who made it, how it is licensed, and which build this is.  The same version number can
   be rebuilt, so the build (a commit and a date) is what pins a copy down. */
/* ------------------------------------------------------------ what a take was made with
   Everything the take stores about how it was made, in words, for reading, comparing two takes or pasting into a message. */
var MODE_WORDS = { full: t('full: keeps the chords'), melody: t('melody: free accompaniment'), off: t('no score: composed as it was sung') };

/* What the take was asked to be, and what the planner wrote: the lyrics' tags, with how many lines each has, and the
   score's sections with where each begins.  A song planned from an instrumental's structure has tags only. */
function structureDetails(take) {
  var pairs = [];
  var asked = [];
  String(take.lyrics || '').split(/\n(?=\[)/).forEach(function (block) {
    var lines = block.split('\n');
    var tag = /^\[([^\]]+)\]/.exec(lines[0]);
    if (!tag) { return; }
    var count = lines.slice(1).filter(function (line) { return line.trim(); }).length;
    asked.push(tag[1] + (take.kind === 'instrumental' || !count ? '' : ' (' + count + ')'));
  });
  if (asked.length) { pairs.push([take.kind === 'instrumental' ? t('Structure sent') : t('Lyrics asked for'), asked.join(', ')]); }
  var spans = typeof scoreSectionSpans === 'function' ? scoreSectionSpans(take.abc) : [];
  if (spans.length) {
    pairs.push([t('Plan wrote'), spans.map(function (span) { return (span.was || span.name) + ' ' + clock(span.start); }).join(', ')]);
    pairs.push([t('Plan length'), clock(spans[spans.length - 1].end)]);
  }
  return pairs;
}

/* The take's recorded voice with what it was sung at: the take's own settings over the voice's defaults. */
function voiceDetail(take) {
  var v = VOICES.list.filter(function (x) { return x.id === take.voice_id; })[0];
  if (!v) { return t('a voice since deleted'); }
  var mix = {};
  try { mix = typeof take.voice_mix === 'string' ? JSON.parse(take.voice_mix || '{}') : (take.voice_mix || {}); } catch (err) { mix = {}; }
  var m = Object.assign(voiceDefaults(v), mix || {});
  var signed = function (n) { n = Number(n) || 0; return (n > 0 ? '+' : n < 0 ? '\u2212' : '') + Math.abs(n); };
  var room = Number(m.room) < 0.07 ? t('Dry') : (Number(m.room) > 0.21 ? t('More') : t('Subtle'));
  var protect = Number(m.protect) < 0.24 ? t('Kept') : (Number(m.protect) > 0.42 ? t('Converted') : t('Balanced'));
  var dynamics = Number(m.dynamics) < 0.37 ? t('Follow the take') : (Number(m.dynamics) > 0.75 ? t("The voice's own") : t('Even'));
  return v.name + ' ' + t('(octave {octave}, vocal {vocal} dB, instruments {backing} dB, likeness {likeness}%, room {room}, brightness {brightness}, breaths and consonants {protect}, dynamics {dynamics})', {
    octave: signed(m.octave), vocal: signed(m.level_db), backing: signed(m.backing_db),
    likeness: Math.round((m.likeness == null ? 0.75 : Number(m.likeness)) * 100),
    room: room.toLowerCase(), brightness: (Number(m.brightness) ? t('Auto') : t('Off')).toLowerCase(),
    protect: protect.toLowerCase(), dynamics: dynamics.toLowerCase() });
}

function detailGroups(take) {
  var yes = function (flag) { return flag ? 'yes' : 'no'; };
  var kind = take.kind === 'song' ? t('Song from a prompt') : (take.kind === 'instrumental' ? t('Instrumental') : t('Cover'));
  var made = [[t('Kind'), kind]];
  if (take.created_at) { made.push([t('Made'), new Date(take.created_at * 1000).toLocaleString()]); }
  if (take.duration) { made.push([t('Length'), secs(take.duration)]); }
  if (take.max_duration) { made.push([t('Length cap'), secs(take.max_duration)]); }
  if (take.checkpoint) { made.push([t('Model'), take.checkpoint.replace(/\.safetensors$/, '')]); }
  if (take.kind !== 'cover' || take.mode) { made.push([t('Mode'), MODE_WORDS[take.mode] || take.mode || 'full']); }
  if (take.seed != null) { made.push([t('Seed'), String(take.seed)]); }
  if (take.sound_seed) { made.push([t('Sound seed'), String(take.sound_seed)]); }

  var sound = [[t('Interpretation'), (INTERPRETATIONS[take.interpretation] || INTERPRETATIONS.standard).name]];
  if (take.kind !== 'cover') {
    sound.push([t('Harmony'), HARMONY_WORDS[take.harmony || 0] || HARMONY_WORDS[0]]);
    sound.push([t('Plan variety'), take.variety || 'normal']);
  }
  sound.push([t('Production polish'), yes(take.realaudio)]);
  sound.push([t('Normalise volume'), yes(take.normalise)]);
  if (take.normalised) {
    var level = take.normalised_to == null ? -14 : take.normalised_to;
    sound.push([t('Normalised to'), (level < 0 ? '\u2212' : '') + Math.abs(level) + ' LUFS']);
  }
  if (take.style_lora) {
    sound.push([t('Style LoRA'), take.style_lora.replace(/\.safetensors$/, '') + ' ' +
      t('(planner {planner}, sound {sound})', { planner: Number(take.style_lora_clip || 0).toFixed(2), sound: Number(take.style_lora_model || 0).toFixed(2) })]);
  }
  if (take.voice_id) {
    sound.push([t('Recorded voice'), voiceDetail(take)]);
  }
  if (take.voice_lora) {
    sound.push([t('Voice LoRA'), take.voice_lora.replace(/\.safetensors$/, '') + ' (' + Number(take.voice_lora_strength || 0).toFixed(2) + ')']);
  }
  var groups = [[t('Made'), made], [t('Sound'), sound]];
  var structure = structureDetails(take);
  if (structure.length) { groups.push([t('Structure'), structure]); }

  var advanced = [];
  var set = function (label, value, shown) { if (value != null && value !== '' && value !== false) { advanced.push([label, shown || String(value)]); } };
  set(t('Sampler steps'), take.sampler_steps);
  set(t('Avoid'), take.avoid);
  set(t('Key lock'), take.target_key);
  set(t('Tempo lock'), take.target_bpm, take.target_bpm ? take.target_bpm + ' BPM' : '');
  set(t('Time signature'), take.target_meter, take.target_meter || '');
  set(t('Longest score'), take.max_abc_tokens, take.max_abc_tokens ? take.max_abc_tokens + ' tokens' : '');
  set(t('Chord hold limit'), take.chord_hold_limit);
  set(t('Out-of-key chord bonus'), take.chord_outside_bonus);
  set(t('Follow my structure'), take.follow_structure === 1 ? 1 : null, 'exactly');
  set(t('Voice cues'), take.voice_cues === 1 && hasVoiceCues(take.lyrics) ? 1 : null, t('follow the cues'));
  set(t('Sections open differently'), take.chord_sections, take.chord_sections === 1 ? 'always' : (take.chord_sections === 0 ? 'never' : ''));
  set(t('Loudness target'), take.target_lufs, take.target_lufs != null ? take.target_lufs + ' LUFS' : '');
  set(t('Fade out'), take.fade_out_seconds, take.fade_out_seconds != null ? take.fade_out_seconds + ' s' : '');
  set(t('Follow the style/CFG'), take.cfg_scale, take.cfg_scale != null ? Number(take.cfg_scale).toFixed(1) : '');
  var sampled = samplingObject(take.sampling) || {};
  var said = function (values) { return Object.keys(values).map(function (key) { return key + ' ' + values[key]; }).join(', '); };
  if (sampled.plan) { advanced.push([t('Sampling, planner'), said(sampled.plan)]); }
  if (sampled.render) { advanced.push([t('Sampling, music stage'), said(sampled.render)]); }
  groups.push([t('Advanced'), advanced.length ? advanced : [['', t('none changed')]]]);
  if (take.style) { groups.push([t('Style'), [['', take.style]]]); }
  return groups;
}

function detailsText(take) {
  return [take.title].concat(detailGroups(take).map(function (group) {
    return group[0] + '\n' + group[1].map(function (pair) { return pair[0] ? '  ' + pair[0] + ': ' + pair[1] : '  ' + pair[1]; }).join('\n');
  })).join('\n\n');
}

function openDetails(take) {
  if (!take || !$('details-modal')) { return; }
  State.detailsTake = take;
  $('details-title').textContent = take.title || t('Take');
  $('details-body').innerHTML = detailGroups(take).map(function (group) {
    return '<div class="sheet-blk"><h3>' + esc(group[0]) + '</h3><dl class="sheet-pairs">' + group[1].map(function (pair) {
      return pair[0] ? '<dt>' + esc(pair[0]) + '</dt><dd>' + esc(pair[1]) + '</dd>' : '<dd class="wide">' + esc(pair[1]) + '</dd>';
    }).join('') + '</dl></div>';
  }).join('');
  $('details-copied').textContent = '';
  $('details-modal').classList.remove('hidden');
}

function closeDetails() {
  $('details-modal').classList.add('hidden');
}

async function copyDetails() {
  var text = State.detailsTake ? detailsText(State.detailsTake) : '';
  try {
    await navigator.clipboard.writeText(text);
    $('details-copied').textContent = t('Copied');
  } catch (err) {
    // No clipboard here: select the text so Ctrl+C takes it.
    var range = document.createRange();
    range.selectNodeContents($('details-body'));
    var picked = window.getSelection();
    picked.removeAllRanges();
    picked.addRange(range);
    $('details-copied').textContent = t('Selected: press Ctrl+C');
  }
}

function wireDetails() {
  if (!$('details-modal')) { return; }
  $('details-close').addEventListener('click', closeDetails);
  $('details-copy').addEventListener('click', copyDetails);
  $('details-modal').addEventListener('click', function (event) { if (event.target === $('details-modal')) { closeDetails(); } });
}

function openAbout() {
  var about = State.about || {};
  var line = about.version ? t('Version {version}', { version: about.version }) : '';
  if (about.build) { line += (line ? ' \u00b7 build ' : t('Build') + ' ') + about.build; }
  $('about-build').textContent = line;
  if ($('about-branch')) {
    if (about.branch && about.branch !== 'main' && about.branch !== 'master') {
      if ($('about-branch-name')) { $('about-branch-name').textContent = about.branch; }
      else { $('about-branch').textContent = about.branch; }
      $('about-branch').style.display = 'inline-flex';
    } else {
      $('about-branch').style.display = 'none';
    }
  }
  if ($('about-model')) { $('about-model').textContent = about.model ? t('Model: {model}', { model: about.model }) : ''; }
  if ($('about-engine')) {
    var built = about.engine;
    $('about-engine').textContent = about.engineName
      ? t('Engine: {engineName}{value}', { engineName: about.engineName, value: about.engineVersion ? ' ' + about.engineVersion : '' })
      : !built ? '' : t('Engine: PyTorch {torch}{value}{value2}', { torch: built.torch, value: built.cuda ? t(', CUDA {cuda}', { cuda: built.cuda }) : '', value2: about.modelSlow ? ' ' + t('· the low-memory model is slow on CUDA 12') : '' });
  }
  $('about-modal').classList.remove('hidden');
}

function closeAbout() {
  $('about-modal').classList.add('hidden');
}

function wireAbout() {
  var item = $('menu-about');
  if (item) {
    item.addEventListener('click', function (event) {
      event.stopPropagation();
      closeBrandMenu();
      openAbout();
    });
  }
  var modal = $('about-modal');
  if (!modal) { return; }
  if ($('about-close')) { $('about-close').addEventListener('click', closeAbout); }
  modal.addEventListener('click', function (event) {
    // Links open in the system's browser, as the update links do, not inside the app's window.
    var link = event.target.closest('a[data-external]');
    if (link) { event.preventDefault(); openExternal(link.href); return; }
    if (backdropClick(event, modal)) { closeAbout(); }
  });
}

function openHotkeys() {
  var modal = $('hotkeys-modal');
  if (modal) { modal.classList.remove('hidden'); }
  if ($('btn-hotkeys')) { $('btn-hotkeys').classList.add('active'); }
}

function closeHotkeys() {
  var modal = $('hotkeys-modal');
  if (modal) { modal.classList.add('hidden'); }
  if ($('btn-hotkeys')) { $('btn-hotkeys').classList.remove('active'); }
}

function toggleHotkeys() {
  var modal = $('hotkeys-modal');
  if (!modal) { return; }
  if (modal.classList.contains('hidden')) {
    openHotkeys();
  } else {
    closeHotkeys();
  }
}

function wireHotkeys() {
  if ($('btn-hotkeys')) {
    $('btn-hotkeys').addEventListener('click', function () {
      this.blur();
      toggleHotkeys();
    });
  }
  var modal = $('hotkeys-modal');
  if (!modal) { return; }
  if ($('hotkeys-close')) { $('hotkeys-close').addEventListener('click', closeHotkeys); }
  modal.addEventListener('click', function (event) {
    if (backdropClick(event, modal)) { closeHotkeys(); }
  });
}

function lockEscape() {
  if (navigator.keyboard && typeof navigator.keyboard.lock === 'function') {
    navigator.keyboard.lock(['Escape']).catch(function () {});
  }
}

function unlockEscape() {
  if (navigator.keyboard && typeof navigator.keyboard.unlock === 'function') {
    try { navigator.keyboard.unlock(); } catch (e) {}
  }
}

function toggleFullscreen() {
  var doc = document;
  var fsEl = doc.fullscreenElement || doc.webkitFullscreenElement || doc.mozFullScreenElement || doc.msFullscreenElement;
  if (!fsEl) {
    var el = doc.documentElement;
    var req = el.requestFullscreen || el.webkitRequestFullscreen || el.mozRequestFullScreen || el.msRequestFullscreen;
    if (req) {
      try {
        var p = req.call(el);
        if (p && typeof p.then === 'function') {
          p.then(lockEscape).catch(function () {});
        } else {
          lockEscape();
        }
      } catch (e) {}
    }
  } else {
    unlockEscape();
    var exit = doc.exitFullscreen || doc.webkitExitFullscreen || doc.mozCancelFullScreen || doc.msExitFullscreen;
    if (exit) {
      try {
        var p = exit.call(doc);
        if (p && typeof p.catch === 'function') { p.catch(function () {}); }
      } catch (e) {}
    }
  }
}
window.toggleFullscreen = toggleFullscreen;

document.addEventListener('fullscreenchange', function () {
  if (document.fullscreenElement) {
    lockEscape();
  } else {
    unlockEscape();
  }
});

function closeBrandMenu() {
  var menu = $('brand-menu');
  if (menu) { menu.classList.add('hidden'); }
  var brand = $('brand');
  if (brand) { brand.setAttribute('aria-expanded', 'false'); }
}

function toggleBrandMenu() {
  var menu = $('brand-menu');
  if (!menu) { return; }
  if (menu.classList.contains('hidden')) {
    openBrandMenu();
  } else {
    closeBrandMenu();
  }
}

/* ------------------------------------------------------------------ Storage
   What is using disk space and what can be given back.  The server measures; this lists the items
   that were made by Yeufonic and can be made again, each with what it costs to remove, and removes
   the ones that are ticked after one more look. */
var STORAGE = { report: null };

function sizeText(bytes) {
  if (bytes === null || bytes === undefined) { return '?'; }
  var units = ['B', 'KB', 'MB', 'GB', 'TB'];
  var value = bytes, i = 0;
  while (value >= 1024 && i < units.length - 1) { value /= 1024; i += 1; }
  return (i < 2 ? Math.round(value) : value.toFixed(1)) + ' ' + units[i];
}

// Items that cost the person nothing they would notice: the ones the button ticks.
var STORAGE_FREE_IDS = ['working-copies', 'engine-uploads', 'engine-training-copies'];

async function openStorage() {
  $('settings-modal').classList.add('hidden');
  $('storage-modal').classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  await loadStorage();
}

function closeStorage() {
  clearTimeout(STORAGE.timer);
  $('storage-modal').classList.add('hidden');
  document.body.style.overflow = '';
}

async function loadStorage() {
  $('storage-summary').textContent = t('Measuring… a large library takes a few seconds.');
  $('storage-result').textContent = '';
  try {
    STORAGE.report = await api('/api/storage');
    paintStorage();
  } catch (err) {
    $('storage-summary').textContent = t('Could not measure: {message}', { message: err.message });
  }
}

function paintStorage() {
  var report = STORAGE.report;
  if (!report) { return; }
  var total = report.areas.reduce(function (sum, area) { return sum + area.bytes; }, 0);
  var disk = report.disk && report.disk.free !== null
    ? ' ' + t('The disk has {sizeText} free of {sizeText2}.', { sizeText: sizeText(report.disk.free), sizeText2: sizeText(report.disk.total) }) : '';
  $('storage-summary').textContent = t('Yeufonic is using {sizeText}.{disk} {sizeText2} of it can be given back.', { sizeText: sizeText(total), disk: disk, sizeText2: sizeText(report.reclaimable) });

  $('storage-items').innerHTML = report.items.length ? report.items.map(function (item) {
    if (item.kind === 'compress') {
      // Not ticked and removed with the rest: it converts in the background and says how far it has got.
      return '<div class="storage-item' + (item.blocked ? ' blocked' : '') + '"><span></span>' +
        '<span class="storage-title"><span>' + esc(tr(item.title)) + '</span><span class="storage-size">' +
          sizeText(item.bytes) + ' · ' + item.files + ' files</span></span>' +
        '<p>' + t('{what} It frees about {sizeText}.', { what: esc(tr(item.what)), sizeText: sizeText(item.saves) }) + '</p><p>' + t('<b>If you convert them:</b> {consequence}', { consequence: esc(tr(item.consequence)) }) + '</p>' +
        '<div class="storage-convert"><button type="button" id="storage-convert" class="ghost small"' +
          (item.blocked ? ' disabled data-blocked="1"' : '') + '>' + t('Convert to FLAC') + '</button>' +
          '<button type="button" id="storage-convert-stop" class="ghost small hidden">' + t('Stop') + '</button>' +
          '<span id="storage-convert-status" class="hint"></span></div>' +
        (item.blocked ? '<span class="storage-why">' + t('Not now: {blocked}.', { blocked: esc(tr(item.blocked)) }) + '</span>' : '') + '</div>';
    }
    return '<label class="storage-item' + (item.blocked ? ' blocked' : '') + '">' +
      '<input type="checkbox" data-item="' + esc(item.id) + '"' + (item.blocked ? ' disabled' : '') + '>' +
      '<span class="storage-title"><span>' + esc(tr(item.title)) + '</span><span class="storage-size">' +
        sizeText(item.bytes) + ' · ' + tn(item.files, '{n} file', '{n} files') + '</span></span>' +
      '<p>' + esc(tr(item.what)) + '</p>' +
      '<p>' + t('<b>If you remove it:</b> {consequence}', { consequence: esc(tr(item.consequence)) }) + '</p>' +
      (item.blocked ? '<span class="storage-why">' + t('Not now: {blocked}.', { blocked: esc(tr(item.blocked)) }) + '</span>' : '') +
      '</label>';
  }).join('') : '<p class="hint">' + t('Nothing here can be given back at the moment.') + '</p>';
  paintStorageSelection();
  pollCompress();

  var spec = (State.settingSpec || []).filter(function (item) { return item.section === 'storage'; });
  $('storage-auto').innerHTML = spec.map(function (item) {
    return '<div class="storage-auto-row"><label for="auto-' + esc(item.key) + '">' + esc(tr(item.label)) + '</label>' +
      '<select id="auto-' + esc(item.key) + '" data-storage-key="' + esc(item.key) + '">' +
      item.options.map(function (option) {
        return '<option value="' + esc(option.value) + '"' + (option.value === item.value ? ' selected' : '') + '>' +
          esc(tr(option.label)) + '</option>';
      }).join('') + '</select><p>' + esc(tr(item.help || '')) + '</p></div>';
  }).join('');

  var biggest = Math.max.apply(null, report.areas.map(function (a) { return a.bytes; }).concat([1]));
  $('storage-areas').innerHTML = report.areas.map(function (area) {
    return '<div class="storage-area"><span>' + esc(tr(area.name)) + '</span>' +
      '<span class="storage-bar"><i style="width:' + Math.max(1, Math.round(100 * area.bytes / biggest)) + '%"></i></span>' +
      '<span style="text-align:right">' + sizeText(area.bytes) + '</span><small>' + esc(tr(area.note)) + '</small></div>';
  }).join('');

  $('storage-corpora').innerHTML = report.corpora.length ?
    '<table class="storage-table"><tr><th>' + t('Corpus') + '</th><th>' + t('Songs and vocals') + '</th><th>' + t('Working copies') + '</th>' +
    '<th>' + t('Training set') + '</th><th>' + t('Checkpoints') + '</th><th>' + t('Total') + '</th></tr>' + report.corpora.map(function (c) {
      return '<tr><td>' + esc(c.name) + '</td><td>' + sizeText(c.songs) + '</td><td>' + sizeText(c.working_copies) +
        '</td><td>' + sizeText(c.training_set) + '</td><td>' + sizeText(c.checkpoints) + '</td><td>' +
        sizeText(c.songs + c.working_copies + c.training_set + c.checkpoints) + '</td></tr>';
    }).join('') + '</table>' : '<p class="hint">' + t('No corpora yet.') + '</p>';
}

function storageChosen() {
  return Array.prototype.map.call(document.querySelectorAll('#storage-items input[data-item]:checked'),
    function (box) { return box.dataset.item; });
}

function paintStorageSelection() {
  var chosen = storageChosen();
  var items = (STORAGE.report && STORAGE.report.items) || [];
  var bytes = items.filter(function (i) { return chosen.indexOf(i.id) >= 0; })
    .reduce(function (sum, i) { return sum + i.bytes; }, 0);
  $('storage-reclaim').disabled = !chosen.length;
  // Only some items cost nothing to remove (copies the app can make again); with none listed, the button says so
  // rather than doing nothing.
  var free = items.some(function (i) { return STORAGE_FREE_IDS.indexOf(i.id) >= 0 && !i.blocked; });
  if ($('storage-free-ones')) {
    $('storage-free-ones').disabled = !free;
    $('storage-free-ones').title = free ? t('Tick the items that cost you nothing') : t('Nothing listed costs nothing to remove: each item says what it costs');
  }
  $('storage-selected').textContent = chosen.length ? t('{chosenCount} selected · {sizeText}', { chosenCount: chosen.length, sizeText: sizeText(bytes) }) : '';
}

async function reclaimStorage() {
  var chosen = storageChosen();
  var items = ((STORAGE.report && STORAGE.report.items) || []).filter(function (i) { return chosen.indexOf(i.id) >= 0; });
  if (!items.length) { return; }
  var total = items.reduce(function (sum, i) { return sum + i.bytes; }, 0);
  var message = tn(items.length, 'Remove {n} item, {sizeText}?\n\n{list}\n\nThis cannot be undone.', 'Remove {n} items, {sizeText}?\n\n{list}\n\nThis cannot be undone.', { sizeText: sizeText(total), list: items.map(function (i) { return '• ' + tr(i.title) + ' (' + sizeText(i.bytes) + '): ' + tr(i.consequence); }).join('\n\n') });
  var yes = await confirmModal({ title: t('Remove these files?'), message: message, confirmText: t('Remove'), danger: true });
  if (!yes) { return; }
  $('storage-reclaim').disabled = true;
  try {
    var result = await api('/api/storage/reclaim', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ids: chosen })
    });
    var text = t('Freed {sizeText}.', { sizeText: sizeText(result.freed) });
    if (result.skipped.length) {
      text += ' ' + t('Left alone: {value}.', { value: result.skipped.map(function (s) { return tr(s.reason); }).join('; ') });
    }
    await loadStorage();
    if (chosen.indexOf('trash') >= 0) {
      loadSpaces();
      loadTakes();
    }
    $('storage-result').textContent = text;
  } catch (err) {
    $('storage-result').textContent = t('Could not remove: {message}', { message: err.message });
    paintStorageSelection();
  }
}

/* Converting the vocals runs in the background, so this asks how far it has got until it ends. */
async function pollCompress() {
  clearTimeout(STORAGE.timer);
  var status = $('storage-convert-status');
  if (!status || $('storage-modal').classList.contains('hidden')) { return; }
  var state;
  try { state = await api('/api/storage/compress-vocals'); } catch (err) { return; }
  var running = state.state === 'running';
  $('storage-convert').disabled = running || $('storage-convert').dataset.blocked === '1';
  $('storage-convert-stop').classList.toggle('hidden', !running);
  if (running) {
    STORAGE.watching = true;      // one that finishes while this window is open is announced; an old result is not
    status.textContent = t('Converting {value} of {total}… {sizeText} saved so far.', { value: state.done + 1, total: state.total, sizeText: sizeText(state.saved) });
    STORAGE.timer = setTimeout(pollCompress, 2000);
  } else if ((state.state === 'done' || state.state === 'stopped') && STORAGE.watching) {
    STORAGE.watching = false;
    var text = t('{value} converted, {sizeText} saved{value2}.', { value: (state.state === 'stopped' ? t('Stopped.') + ' ' : t('Done.') + ' ') + state.done, sizeText: sizeText(state.saved), value2: state.kept ? t('; {kept} left as WAV because they did not check out', { kept: state.kept }) : '' });
    await loadStorage();
    $('storage-result').textContent = text;
  } else if (state.state === 'failed') {
    status.textContent = t('Stopped by an error: {error}', { error: tr(state.error) });
  }
}

async function startCompress() {
  try {
    await api('/api/storage/compress-vocals', { method: 'POST' });
    STORAGE.watching = true;
    pollCompress();
  } catch (err) {
    $('storage-result').textContent = err.message;
  }
}

async function saveStorageSetting(select) {
  try {
    var data = await api('/api/settings', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: select.dataset.storageKey, value: select.value })
    });
    adoptSettings(data.settings);
    $('storage-result').textContent = t('Saved.');
  } catch (err) {
    $('storage-result').textContent = t('Could not save: {message}', { message: err.message });
  }
}

function wireStorage() {
  var open = $('open-storage');
  if (!open || !$('storage-modal')) { return; }
  open.addEventListener('click', openStorage);
  $('storage-close').addEventListener('click', closeStorage);
  $('storage-refresh').addEventListener('click', loadStorage);
  $('storage-reclaim').addEventListener('click', reclaimStorage);
  $('storage-free-ones').addEventListener('click', function () {
    Array.prototype.forEach.call(document.querySelectorAll('#storage-items input[data-item]'), function (box) {
      box.checked = !box.disabled && STORAGE_FREE_IDS.indexOf(box.dataset.item) >= 0;
    });
    paintStorageSelection();
  });
  $('storage-items').addEventListener('change', paintStorageSelection);
  $('storage-items').addEventListener('click', function (event) {
    if (event.target.id === 'storage-convert') { startCompress(); }
    if (event.target.id === 'storage-convert-stop') { api('/api/storage/compress-vocals/stop', { method: 'POST' }); }
  });
  $('storage-auto').addEventListener('change', function (event) {
    if (event.target.dataset && event.target.dataset.storageKey) { saveStorageSetting(event.target); }
  });
  $('storage-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('storage-modal'))) { closeStorage(); }
  });
}

function openSettings() {
  closeBrandMenu();
  State.openSettingGroups = null;   // every section folded, so the five can be seen at once and one chosen
  paintSettings();
  $('settings-note').textContent = '';
  $('settings-modal').classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  if (setting('llm.provider') === 'external' && (!State.llmModels || !State.llmModels.length)) {
    fetchLLMModels(true);
  }
}

function closeSettings() {
  $('settings-modal').classList.add('hidden');
  var list = $('settings-list');
  if (list) { list.innerHTML = ''; }
  document.body.style.overflow = '';
}

/* ------------------------------------------------ lyrics from a recording */
/* Separating a vocal and listening to it takes minutes, so it is asked for, runs
   in the CPU lane beside stems, and shows how far along it is. A recording keeps
   what was heard, so asking twice costs nothing. */
var HEAR = { id: null, timer: 0, misses: 0, shown: null };
/* How long a job is waited for while the app cannot be reached, as when it restarts: the job goes on there. */
var HEAR_PATIENCE = 40;

/* A failure shown for one recording is not about the next thing done: choosing another recording, or making the
   cover, takes it away. */
function clearHearError() {
  var box = $('lyrics-hear-job');
  if (!box || !box.classList.contains('bad')) { return; }
  box.classList.add('hidden');
  box.classList.remove('bad');
  HEAR.shown = null;
}

function paintHearButton() {
  var button = $('source-lyrics');
  if (!button) { return; }
  var source = currentSource();
  button.disabled = !source;
  // The label stays an instruction. "Lyrics heard" read as a status, and a
  // status is not something anyone thinks to press.
  button.title = !source ? t('Choose a recording first')
    : source.instrument ? t('Played on an instrument: there are no words to hear. Use Write lyrics.')
    : source.origin === 'recording' ? t('Extract words heard in recording (or use Write lyrics if you hummed)')
    : source.has_lyrics ? t('Put the words heard earlier in the box, and offer to hear them again')
    : t('Separate the vocal from this recording and write down what it sings. English recordings only: Whisper hears nothing else, and would write down nonsense.');
}

/* Auditioning the recording itself, through the player at the foot of the page.
   It is not a take, so it owns no score and no card. */
function playRecording() {
  var source = currentSource();
  if (!source) { return; }
  var isMidi = Boolean(source.filename && source.filename.match(/\.midi?$/i));
  var audio = $('audio');

  if (isMidi) {
    if (window.PianoRoll && window.PianoRoll.isPlaying) {
      window.PianoRoll.stop();
    }
    if (State.audition === source.id && !audio.paused) {
      audio.pause();
      State.audition = null;
      State.auditionLoading = false;
      paintAudition();
      return;
    }
    var sel = $('score-sf2-select');
    var activeSf2 = sel && sel.value ? sel.value : '';
    var sf2Param = activeSf2 ? '?sf2=' + encodeURIComponent(activeSf2) : '';
    var url = '/api/sources/' + source.id + '/rendered-audio' + sf2Param;
    var sfLabel = (sel && sel.selectedOptions && sel.selectedOptions[0])
      ? sel.selectedOptions[0].textContent
      : (activeSf2 ? activeSf2.replace(/_/g, ' ').replace(/\.sf2$/i, '') : 'SoundFont');

    State.loadedId = null;
    State.playing = null;
    State.audition = source.id;
    State.auditionLoading = true;
    State.playRequestedAt = Date.now();
    audio.src = url;
    audio.play().catch(function (err) {
      console.warn("MIDI audio audition play failed:", err);
      State.auditionLoading = false;
      paintAudition();
      statusLine(t('Could not play MIDI audio: {value}', { value: err.message || err }), "bad");
    });
    npTitle(source.title);
    $('np-meta').textContent = t('Synthesizing with {sfLabel}…', { sfLabel: sfLabel });
    $('np-cover').className = 'np-cover grad-cover';
    updateMediaSession({ title: source.title, style: 'MIDI Recording (' + sfLabel + ')' });
    statusLine(t('Preparing MIDI audio with {sfLabel}…', { sfLabel: sfLabel }), 'hint');
    loadWave(url, '/api/sources/' + source.id + '/peaks' + sf2Param);
    paintTakes();
    paintAudition();
    return;
  }

  if (window.PianoRoll && window.PianoRoll.isPlaying) {
    window.PianoRoll.stop();
  }
  if (State.audition === source.id && !audio.paused) {
    audio.pause();
    State.audition = null;
    State.auditionLoading = false;
    paintAudition();
    return;
  }
  var url = '/api/sources/' + source.id + '/audio';
  State.loadedId = null;      // a recording is not a take, so Play must not resume one
  State.playing = null;
  State.audition = source.id;
  State.auditionLoading = false;
  State.playRequestedAt = Date.now();
  audio.src = url;
  audio.play().catch(function () {});
  npTitle(source.title);
  $('np-meta').textContent = t('the recording being covered');
  $('np-cover').className = 'np-cover grad-cover';
  updateMediaSession({ title: source.title, style: 'the recording being covered' });
  loadWave(url, '/api/sources/' + source.id + '/peaks');
  paintTakes();
  paintAudition();
}

function paintAudition() {
  var button = $('audition');
  if (!button) { return; }
  var source = currentSource();
  var playing = Boolean(source && State.audition === source.id && !$('audio').paused);
  var loading = Boolean(source && State.audition === source.id && $('audio').paused && State.auditionLoading);
  button.disabled = !source || loading;
  button.title = !source ? t('Choose a recording first')
    : loading ? t('Synthesizing studio MIDI audio with SoundFont...')
    : playing ? t('Pause this recording')
    : t('Play this recording through the player, to hear what you are covering');
  button.classList.toggle('on', playing);
  button.classList.toggle('loading', loading);
  if (loading) {
    button.textContent = t('⏳ Preparing…');
  } else if (playing) {
    button.textContent = t('⏸ Audition');
  } else {
    button.textContent = t('Audition');
  }
}

function paintHearJob(state) {
  var box = $('lyrics-hear-job');
  var running = state && (state.state === 'queued' || state.state === 'running');
  box.classList.toggle('hidden', !running);
  box.classList.remove('bad');
  if (!running) { return; }
  $('lyrics-hear-bar').style.width = Math.round((state.progress || 0) * 100) + '%';
  $('lyrics-hear-stage').textContent = tr(state.stage) || t('Waiting');
}

/* A job that fails says so where the bar was, not only in the status line at the
   far end of the panel: a bar that stops at nought reads as a hang. */
function showHearError(message) {
  HEAR.shown = HEAR.id;
  clearInterval(HEAR.timer);
  HEAR.timer = 0;
  HEAR.id = null;
  var box = $('lyrics-hear-job');
  box.classList.remove('hidden');
  box.classList.add('bad');
  $('lyrics-hear-bar').style.width = '100%';
  $('lyrics-hear-stage').textContent = message;
  paintHearButton();
  paintAudition();
}

async function useHeardLyrics(text) {
  var box = $('lyrics');
  // Another recording's words, as the app put them in, go without asking.
  if (box.value.trim() && !sameWords(box.value, text) && !sameWords(box.value, recordingWords())) {
    if (!await confirmModal({
      title: t('Replace lyrics'),
      message: t('Replace the lyrics in the box with the words heard in the recording?'),
      confirmText: t('Replace'),
      danger: true
    })) { return; }
  }
  box.value = text;
  recordingWords(text);
  State.formEdited = true;
  saveForm();
  refreshTitleHint();
}

async function pollHear(id) {
  var state;
  try {
    state = await api('/api/sources/' + id + '/lyrics');
  } catch (err) {
    if (HEAR.id !== id) { return; }
    // The app restarting, or a moment's loss of the network: the job carries on there, so keep asking.
    if (++HEAR.misses < HEAR_PATIENCE) {
      $('lyrics-hear-stage').textContent = t('Reaching the app again…');
      return;
    }
    showHearError(t('Lost touch with the job: {message}', { message: err.message }));
    return;
  }
  if (HEAR.id !== id) { return; }
  HEAR.misses = 0;
  paintHearJob(state);
  if (state.state === 'done') {
    stopHearPoll();
    if (state.lyrics) { await useHeardLyrics(state.lyrics); }
    var isFallback = state.warning || (state.method && state.method.startsWith('Whisper (') && (state.method.indexOf('could not') !== -1 || state.method.indexOf('held back') !== -1 || state.method.indexOf('failed') !== -1));
    if (isFallback) {
      statusLine(t('Wrote down what the recording sings{value}. Read it before you plan.', { value: state.method ? t(', heard by {method}', { method: state.method }) : '' }), 'bad');
    } else {
      statusLine(t('Wrote down what the recording sings{value}. Read it before you plan.', { value: state.method ? t(', heard by {method}', { method: state.method }) : '' }), 'good');
    }
    loadSources();
  } else if (state.state === 'failed') {
    showHearError(state.error === 'cancelled' ? t('Stopped.') : t('Could not hear the words: {value}', { value: tr(state.error) || t('unknown') }));
  }
}

function stopHearPoll() {
  clearInterval(HEAR.timer);
  HEAR.timer = 0;
  HEAR.id = null;
  paintHearJob(null);
  paintHearButton();
  paintAudition();
}

/* Which method a new extraction would use, as the server decides it: the external
   LLM only when Settings asks for it and an external LLM is the provider. */
function hearMethodNow() {
  var wanted = setting('lyrics.transcriber', 'whisper') === 'llm';
  var external = setting('llm.provider', 'local') === 'external';
  return wanted && external ? t('{setting}, timed by Whisper', { setting: setting('llm.model', t('the external LLM')) }) : t('Whisper');
}

async function hearLyrics() {
  var source = currentSource();
  if (!source) { return; }
  // Words heard before go straight back in the box, which is often all that was
  // wanted.  But there are two ways to hear them now, so a second try is offered
  // rather than refused: the button used to stop here, and so looked dead.
  // By the words, not the state: a second try that failed or was stopped leaves the
  // first try's words in place, and they should still come back first.
  var state = await api('/api/sources/' + source.id + '/lyrics');
  var busy = state.state === 'queued' || state.state === 'running';
  if (state.lyrics && !busy) {
    await useHeardLyrics(state.lyrics);
    var before = state.method ? ' ' + t('(heard by {method})', { method: state.method }) : '';
    if (!await confirmModal({
      title: t('Extract lyrics again'),
      message: t('Lyrics already present{before}. Extract again with {hearMethodNow}?', { before: before, hearMethodNow: hearMethodNow() }),
      confirmText: t('Extract again'),
      danger: false
    })) {
      statusLine(t('These words were heard in the recording earlier.'), 'good');
      return;
    }
  }
  await api('/api/sources/' + source.id + '/lyrics', { method: 'POST' });
  HEAR.id = source.id;
  HEAR.misses = 0;
  HEAR.shown = null;
  paintHearJob({ state: 'queued', progress: 0, stage: t('Waiting') });
  clearInterval(HEAR.timer);
  HEAR.timer = setInterval(function () { pollHear(source.id); }, 1500);
}

/* ------------------------------------------------------------------- stems */
/* Builds the model and format lists, then the stem checkboxes for the chosen model.
   Preferred values come from Settings when the sheet opens, and are left alone when
   the user changes the model by hand. The lists must exist before a value is set on
   them, or the assignment is silently dropped. */
function paintStemChoices(preferred) {
  var options = State.stemsOptions || {};
  var models = options.models || [];
  var select = $('stems-model');
  var formatSelect = $('stems-format');
  var firstFill = select.dataset.filled !== '1';
  if (firstFill) {
    select.innerHTML = models.map(function (m) {
      return '<option value="' + esc(m.id) + '">' + esc(m.label) + '</option>';
    }).join('');
    formatSelect.innerHTML = (options.formats || ['wav']).map(function (f) {
      return '<option value="' + esc(f) + '">' + (f === 'mp3' ? 'mp3, 320 kbps' : esc(f)) + '</option>';
    }).join('');
    select.dataset.filled = '1';
  }
  if (preferred && preferred.model) {
    select.value = preferred.model;
  } else if (firstFill) {
    select.value = setting('stems.model', options.default_model || 'htdemucs');
  }
  if (preferred && preferred.format) {
    formatSelect.value = preferred.format;
  } else if (firstFill) {
    formatSelect.value = setting('stems.format', options.default_format || 'flac');
  }
  var chosen = null;
  for (var i = 0; i < models.length; i++) { if (models[i].id === select.value) { chosen = models[i]; } }
  if (!chosen) { chosen = models[0] || { stems: [] }; }
  var all = [];
  models.forEach(function (m) { m.stems.forEach(function (s) { if (all.indexOf(s) < 0) { all.push(s); } }); });
  // Beside the vocal it is the other half of.
  if (all.indexOf('instruments') > 1) { all.splice(all.indexOf('instruments'), 1); all.splice(1, 0, 'instruments'); }
  $('stems-list').innerHTML = all.map(function (name) {
    var on = chosen.stems.indexOf(name) >= 0;
    return '<label class="stem-choice' + (on ? '' : ' off') + '">' +
      '<input type="checkbox" value="' + esc(name) + '"' + (on ? ' checked' : ' disabled') + '> ' + esc(name) + '</label>';
  }).join('');
}

/* target: { kind: 'take' | 'source', id, title } */
function openStemsModal(target) {
  var options = State.stemsOptions || {};
  if (!options.available) {
    statusLine(t('Stem separation is not available in this container.'), 'bad');
    return;
  }
  State.stemsTarget = target;
  $('stems-heading').textContent = t('Extract stems: {title}', { title: target.title });
  // Settings decide what a new run starts with; the sheet can still override.
  $('stems-dir').value = setting('stems.folder', options.default_dir || '/data/stems');
  paintStemChoices({
    model: setting('stems.model', options.default_model || 'htdemucs'),
    format: setting('stems.format', options.default_format || 'flac')
  });
  var estimate = options.avg_seconds
    ? t('The last run took {avg_seconds} seconds.', { avg_seconds: Math.round(options.avg_seconds) })
    : t('A four minute song takes about three minutes.');
  $('stems-note').textContent = t('Runs on this machine on {value} CPU threads, so the GPU stays free for renders. {estimate}', { value: options.threads || 4, estimate: estimate });
  $('stems-modal').classList.remove('hidden');
  document.body.style.overflow = 'hidden';
}

function closeStemsModal() {
  $('stems-modal').classList.add('hidden');
  document.body.style.overflow = '';
  State.stemsTarget = null;
}

async function runStems() {
  var target = State.stemsTarget;
  if (!target) { return; }
  var wanted = Array.prototype.slice.call($('stems-list').querySelectorAll('input:checked'))
    .map(function (box) { return box.value; });
  if (!wanted.length) {
    $('stems-note').textContent = t('Choose at least one stem.');
    return;
  }
  $('stems-run').disabled = true;
  try {
    var base = target.kind === 'source' ? '/api/sources/' : '/api/takes/';
    await api(base + target.id + '/stems', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        model: $('stems-model').value,
        stems: wanted,
        format: $('stems-format').value,
        save_dir: $('stems-dir').value
      })
    });
    closeStemsModal();
    loadTakes();
  } catch (err) {
    $('stems-note').textContent = t('Could not start: {message}', { message: err.message });
  } finally {
    $('stems-run').disabled = false;
  }
}

function playStem(setId, file) {
  var audio = $('audio');
  State.loadedId = null;   // a stem is not a take, so Play must not resume a take
  State.playing = null;
  State.audition = null;
  wave.kind = null;        // and it gets the neutral tone
  audio.src = '/api/stem-sets/' + setId + '/' + encodeURIComponent(file);
  audio.play().catch(function () {});
  npTitle(file.replace(/\.[a-z0-9]+$/i, ''));
  $('np-meta').textContent = t('stem from take {setId}', { setId: setId });
  $('np-cover').className = 'np-cover grad-cover';
  loadWave(audio.src, '/api/stem-sets/' + setId + '/' + encodeURIComponent(file) + '/peaks');
}

/* ---------------------------------------------------------------- save */
/* Asks for the format and whether the take's recipe goes too, starting from what was saved last time (nothing, the
   first time); the server converts as it hands the file over. */
function openSaveModal(take) {
  if (window.Rack && typeof window.Rack.flushSave === 'function') {
    window.Rack.flushSave();
  }
  State.saveTakeId = take.id;
  State.saveTake = take;
  $('save-heading').textContent = t('Save “{title}”', { title: take.title });
  // What was saved last time in this browser; nothing chosen the first time.
  var last = {};
  try { last = JSON.parse(localStorage.getItem(SAVE_CHOICE_KEY) || '{}') || {}; } catch (err) { last = {}; }
  // A video only for a take with a picture: the picture its card shows.
  var video = $('save-video');
  if (video) { video.classList.toggle('hidden', !take.art); }
  var offered = ['flac', 'wav', 'mp3', 'daw'].concat(video && take.art ? ['mp4'] : []);
  // A take made from a recording can carry it, as uploaded (#60): a tick under Take, remembered like the rest.
  var row = saveRecordingRow();
  var hasRecording = Boolean(take.source_id && (State.sources || []).some(function (src) { return src.id === take.source_id; }));
  if (row) {
    row.classList.toggle('hidden', !hasRecording);
    $('save-recording').checked = hasRecording && Boolean(last.recording);
  }
  pickSaveFormat(offered.indexOf(last.fmt) >= 0 ? last.fmt : null);
  pickSaveRecipe(Boolean(last.recipe));
  paintSaveAsRecording(take);
  paintSaveSpace(take, last);
  $('save-modal').classList.remove('hidden');
  $('save-run').focus();
}

/* With the take's 3D Space in (the mastering rack), its downloads are offered here too: for headphones, and 5.1 as
   FLAC or AC-3.  They are rendered in this page by the rack.  The row is made here, not in the page's markup. */
var SAVE_SPACE = [['space-hp', 'Headphones'], ['space-flac', '5.1 FLAC'], ['space-ac3', '5.1 AC-3']];
function saveSpaceRow() {
  var row = $('save-space-row');
  if (row || !$('save-format')) { return row; }
  row = document.createElement('div');
  row.id = 'save-space-row';
  row.className = 'save-space hidden';
  row.innerHTML = '<span class="save-space-label">' + esc(t('3D Space')) + '</span><div class="seg" id="save-space" role="radiogroup">' +
    SAVE_SPACE.map(function (o) {
      return '<button type="button" role="radio" data-format="' + o[0] + '">' + esc(o[0] === 'space-hp' ? t('Headphones') : o[1]) + '</button>';
    }).join('') + '</div>';
  $('save-format').closest('.save-choices').insertAdjacentElement('afterend', row);
  row.addEventListener('click', function (event) {
    var b = event.target.closest('button[data-format]');
    if (b) { pickSaveFormat(b.classList.contains('active') ? null : b.dataset.format); }
  });
  return row;
}

async function paintSaveSpace(take, last) {
  var row = saveSpaceRow();
  if (!row) { return; }
  row.classList.add('hidden');
  var on = false;
  try { on = Boolean(window.Rack && typeof window.Rack.spaceOnFor === 'function' && await window.Rack.spaceOnFor(take.id)); } catch (err) { on = false; }
  if (State.saveTakeId !== take.id) { return; }
  row.classList.toggle('hidden', !on);
  if (on && last && /^space-/.test(last.fmt || '') && !saveChoice().fmt) { pickSaveFormat(last.fmt); }
  if (!on && /^space-/.test(saveChoice().fmt || '')) { pickSaveFormat(null); }
}

/* The audio format, or none: pressing the one chosen leaves the audio out, so the take's recipe can be saved alone. */
function pickSaveFormat(format) {
  var buttons = Array.prototype.slice.call($('save-format').querySelectorAll('button'))
    .concat($('save-space') ? Array.prototype.slice.call($('save-space').querySelectorAll('button')) : []);
  buttons.forEach(function (b) {
    var on = b.dataset.format === format;
    b.classList.toggle('active', on);
    b.setAttribute('aria-checked', on ? 'true' : 'false');
  });
  paintSaveChoice();
}

/* The take's recipe (#58), on or off beside the format.  Both are remembered in this browser as they were last
   saved, so the next Save starts there. */
var SAVE_CHOICE_KEY = 'yeufonic.saveChoice';
function pickSaveRecipe(on) {
  var b = $('save-recipe');
  if (!b) { return; }
  b.classList.toggle('active', Boolean(on));
  b.setAttribute('aria-pressed', on ? 'true' : 'false');
  paintSaveChoice();
}

/* Use as a recording: the take, as it plays, becomes a recording to cover or play as an instrumental, with its score
   and words, so it is ready at once.  Nothing is downloaded: the server links the file in. */
function saveAsRecordingRow() {
  var row = $('save-as-recording');
  if (row || !$('save-run')) { return row; }
  row = document.createElement('div');
  row.id = 'save-as-recording';
  row.className = 'save-as-recording';
  row.innerHTML = '<button type="button" class="ghost" id="save-as-recording-run">' + esc(t('Use as a recording')) + '</button>' +
    '<div class="hint" id="save-as-recording-note"></div>';
  $('save-run').insertAdjacentElement('afterend', row);
  $('save-as-recording-run').addEventListener('click', useTakeAsRecording);
  return row;
}

function paintSaveAsRecording(take) {
  var row = saveAsRecordingRow();
  if (!row) { return; }
  var ready = Boolean(take && take.status === 'done' && take.has_audio);
  row.classList.toggle('hidden', !ready);
  var made = ready && (State.sources || []).filter(function (src) { return src.take_id === take.id; })[0];
  $('save-as-recording-run').disabled = Boolean(made);
  row.classList.remove('made');
  $('save-as-recording-note').textContent = made
    ? t('Already a recording: pick it under From takes when you make a cover or an instrumental.')
    : t('Keeps this take in Yeufonic as a recording, to cover or play as an instrumental, with its score and words. No extra space.');
}

async function useTakeAsRecording() {
  var take = State.saveTake;
  if (!take) { return; }
  $('save-as-recording-run').disabled = true;
  try {
    var made = await api('/api/sources/from-take/' + encodeURIComponent(take.id), { method: 'POST' });
    await loadSources();
    // Said here, in the dialog, which stays open: the library has no status line of its own to say it in.
    $('save-as-recording-note').textContent = (made.transcribe_state === 'done'
      ? t('“{title}” is a recording now: pick it under From takes when you make a cover or an instrumental.', { title: made.title })
      : t('“{title}” is a recording now. It has no score: transcribe it before you cover it.', { title: made.title }));
    $('save-as-recording').classList.add('made');
  } catch (err) {
    $('save-as-recording-run').disabled = false;
    $('save-as-recording-note').textContent = t('Could not make it a recording: {message}', { message: err.message });
  }
}

function saveRecordingRow() {
  var row = $('save-recording-row');
  if (row || !$('save-recipe')) { return row; }
  var choices = $('save-recipe').closest('.save-choices');
  if (!choices) { return null; }
  row = document.createElement('label');
  row.id = 'save-recording-row';
  row.className = 'check save-recording hidden';
  row.innerHTML = '<input type="checkbox" id="save-recording"> <span>' + esc(t('with its recording')) + '</span>';
  row.title = t('The recording this take was made from, as it was uploaded, under recording/ in the zip, so the take can be imported whole');
  choices.insertAdjacentElement('afterend', row);
  $('save-recording').addEventListener('change', paintSaveChoice);
  return row;
}

function saveChoice() {
  var chosen = ($('save-format') && $('save-format').querySelector('button.active')) ||
    ($('save-space') && $('save-space').querySelector('button.active'));
  var recipe = Boolean($('save-recipe') && $('save-recipe').classList.contains('active'));
  var row = $('save-recording-row');
  return { fmt: chosen ? chosen.dataset.format : null, recipe: recipe,
           recording: Boolean(recipe && row && !row.classList.contains('hidden') && $('save-recording').checked) };
}

function paintSaveChoice() {
  var c = saveChoice(), note = $('save-note');
  if ($('save-run')) { $('save-run').disabled = !c.fmt && !c.recipe; }
  if ($('save-recording')) {
    $('save-recording').disabled = !c.recipe || c.fmt === 'daw';
    $('save-recording-row').classList.toggle('off', !c.recipe || c.fmt === 'daw');
  }
  if (!note) { return; }
  note.textContent = c.recording && c.fmt && c.fmt !== 'daw' ? t('The audio, the take’s recipe and its recording, in one zip.')
    : c.recording && !c.fmt ? t('The take’s recipe and its recording, in one zip, to import whole.')
    : c.fmt && c.recipe ? t('The audio and the take’s recipe, in one zip.')
    : c.recipe ? t('The take’s recipe: its words, score and settings, to keep, share or import. No audio.')
    : !c.fmt ? t('Choose what to save.')
    : c.fmt === 'mp4' ? t('The song with its picture, as an MP4 video that messaging apps send as a video.')
    : c.fmt === 'daw' ? t('One zip for a DAW: the take as a 24-bit WAV, its stems if it has them, the score as MIDI and ABC, a chord chart with the tempo and key, and the recipe.')
    : c.fmt === 'space-hp' ? t('The take with its 3D Space, for headphones, as a WAV: rendered in this page.')
    : /^space-/.test(c.fmt) ? t('The take in 5.1, for surround speakers: rendered in this page.') : '';
}

function closeSaveModal() {
  State.saveTakeId = null;
  State.saveTake = null;
  $('save-modal').classList.add('hidden');
}

/* A take the mastering rack changes is rendered here, in the page, by the chain that plays it,
   so the file sounds as the take does; the server only converts it and adds its tags.  Any
   other take is handed over as it is kept.  A render that fails saves nothing rather than a
   file that sounds different. */
function runSave() {
  if (window.Rack && typeof window.Rack.flushSave === 'function') {
    try { window.Rack.flushSave(); } catch (e) {}
  }
  var id = State.saveTakeId;
  var choice = saveChoice();
  if (!id || (!choice.fmt && !choice.recipe)) { return; }
  var fmt = choice.fmt;
  var withRecipe = choice.recipe;
  var withRecording = choice.recording;
  var recordingParam = withRecording ? 'recording=1' : '';
  try {
    var kept = $('save-recording-row') && !$('save-recording-row').classList.contains('hidden') ? $('save-recording').checked : undefined;
    var before = {};
    try { before = JSON.parse(localStorage.getItem(SAVE_CHOICE_KEY) || '{}') || {}; } catch (e) { before = {}; }
    localStorage.setItem(SAVE_CHOICE_KEY, JSON.stringify({ fmt: fmt, recipe: withRecipe, recording: kept === undefined ? before.recording : kept }));
  } catch (err) { /* private mode */ }
  closeSaveModal();
  if (/^space-/.test(fmt || '')) {   // 3D Space: rendered by the rack, with the recipe beside it when asked for
    var title = (State.saveTake && State.saveTake.title) || '';
    if (withRecipe) {
      var recipe = document.createElement('a');
      recipe.href = '/api/takes/' + id + '/recipe' + (recordingParam ? '?' + recordingParam : '');
      recipe.download = '';
      document.body.appendChild(recipe);
      recipe.click();
      recipe.remove();
    }
    if (fmt === 'space-hp') { window.Rack.downloadForHeadphones(id, title); } else { window.Rack.downloadSurround(fmt === 'space-ac3' ? 'ac3' : 'flac', id, title); }
    return;
  }
  if (fmt === 'daw') { saveForDaw(id); return; }
  if (!fmt) {   // the recipe alone
    var only = document.createElement('a');
    only.href = '/api/takes/' + id + '/recipe' + (recordingParam ? '?' + recordingParam : '');
    only.download = '';
    document.body.appendChild(only);
    only.click();
    only.remove();
    return;
  }

  (async function () {
    if (window.Rack && typeof window.Rack.flushSave === 'function') {
      try { await window.Rack.flushSave(); } catch (e) {}
    }

    var mastered = false;
    try {
      if (window.Rack && typeof window.Rack.renderAndDownload === 'function') {
        if (typeof window.Rack.hasActiveMasteringAsync === 'function') {
          mastered = await window.Rack.hasActiveMasteringAsync(id);
        } else if (typeof window.Rack.hasActiveMastering === 'function') {
          mastered = Boolean(window.Rack.hasActiveMastering(id));
        }
      }
    } catch (e) {}

    if (mastered) {
      statusLine(t('Mastering the file to save…'), 'wait');
      try {
        var mastering = savingWork(id, t('Mastering in this page'), null);
        try {
          await window.Rack.renderAndDownload(id, fmt, withRecipe, withRecording, function (stage) {
            mastering.update(stage === 'encode' ? t('Making the {value}', { value: SAVE_NAMES[fmt] || fmt.toUpperCase() }) : t('Mastering in this page'), null);
          });
        } finally { mastering.done(); }
        statusLine(t('Mastered file ready to save.'), 'good');
      } catch (err) {
        statusLine(t('Could not master the file, so nothing was saved: {value}', { value: (err && err.message) || err }), 'bad');
      }
      return;
    }

    await prepareDownload(id, fmt, withRecipe, withRecording);
  })();
}

/* A file being made to save, shown in the top bar's job pill as a render is ("Saving “Night drive” · Making the MP3 ·
   42%"): the server makes it in the background and says how far it has got, and the page fetches it once done. */
var SAVE_NAMES = { flac: 'FLAC', wav: 'WAV', mp3: 'MP3', mp4: t('video file') };
function savingWork(id, stage, progress) {
  var take = takeById(id) || State.saveTake || {};
  return window.pageWork(t('Saving “{title}”', { title: take.title || t('the take') }), stage, progress);
}

async function prepareDownload(id, fmt, withRecipe, withRecording) {
  var label = t('Making the {value}', { value: SAVE_NAMES[fmt] || fmt.toUpperCase() });
  var work = savingWork(id, label, 0);
  try {
    var job = await api('/api/takes/' + id + '/prepare-download', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ format: fmt, recipe: Boolean(withRecipe), recording: Boolean(withRecording) })
    });
    var state;
    for (;;) {
      await new Promise(function (done) { setTimeout(done, 400); });
      state = await api('/api/downloads/' + job.token);
      if (state.state !== 'working') { break; }
      work.update(label, state.progress);
    }
    if (state.state === 'failed') { throw new Error(tr(state.error) || t('failed')); }
    work.done();
    var link = document.createElement('a');
    link.href = '/api/downloads/' + job.token + '/file';
    link.download = '';
    document.body.appendChild(link);
    link.click();
    link.remove();
  } catch (err) {
    work.done();
    statusLine(t('Could not save it: {message}', { message: err.message || err }), 'bad');
  }
}

/* The take for a DAW (app/daw.py): the server gathers the audio, the stems, the score, a chord chart and the recipe;
   this page adds what only it can make, the MIDI file (from the sequence the score preview plays) and, when the
   mastering rack changes the take, the audio as the rack renders it. */
async function saveForDaw(id) {
  var take = takeById(id) || State.saveTake || {};
  var form = new FormData();
  statusLine(t('Putting the take together for a DAW…'), 'wait');
  var dawWork = savingWork(id, t('Putting it together for a DAW'), null);
  try {
    var abc = take.abc || '';
    if (abc.trim() && typeof ABCJS !== 'undefined' && typeof writeMidi === 'function') {
      var midi = null;
      try { midi = dawMidiBytes(take); } catch (err) { midi = null; }
      if (midi && midi.length) { form.append('midi_file', new Blob([midi], { type: 'audio/midi' }), 'score.mid'); }
    }
    var mastered = false;
    try {
      mastered = Boolean(window.Rack && typeof window.Rack.hasActiveMasteringAsync === 'function' &&
                         typeof window.Rack.renderMasterWav === 'function' && await window.Rack.hasActiveMasteringAsync(id));
    } catch (err) { mastered = false; }
    if (mastered) { form.append('master_file', await window.Rack.renderMasterWav(id), 'master.wav'); }
    var res = await fetch('/api/takes/' + id + '/daw-bundle', { method: 'POST', body: form });
    if (!res.ok) {
      var detail = '';
      try { detail = (await res.json()).detail || ''; } catch (err) { /* not JSON */ }
      throw new Error(detail ? tr(String(detail)) : String(res.status));
    }
    var made = await res.json();
    var link = document.createElement('a');
    link.href = made.download_url;
    link.download = '';
    document.body.appendChild(link);
    link.click();
    link.remove();
    dawWork.done();
    statusLine(t('Ready for a DAW.'), 'good');
  } catch (err) {
    dawWork.done();
    statusLine(t('Could not put the take together for a DAW: {message}', { message: err.message }), 'bad');
  }
}

/* A take's score as a MIDI file, with the instruments its style names, as the score preview would play it. */
function dawMidiBytes(take) {
  var raw = take.abc || '';
  var choice = notationChoice(raw, (take.style || '').toLowerCase());
  // Each voice told what to play, as the preview tells it (notationAbc), without the preview's bookkeeping.
  var out = [], inBody = false, given = {};
  raw.split('\n').forEach(function (line) {
    var trimmed = line.trim();
    if (/^K:/.test(trimmed) && choice) {
      if (choice.chord !== null) { out.push('%%MIDI chordprog ' + choice.chord); }
      if (choice.bass !== null) { out.push('%%MIDI bassprog ' + choice.bass); }
    }
    if (/^K:/.test(trimmed)) { inBody = true; }
    out.push(line);
    var voice = /^V:\s*(\w+)/.exec(trimmed);
    if (inBody && voice && choice && !given[voice[1]]) {
      var program = voice[1] === 'Vocal' ? choice.voice : choice.lead;
      if (program !== null && program !== undefined) { given[voice[1]] = true; out.push('%%MIDI program ' + program); }
    }
  });
  var abc = out.join('\n');
  var options = { chordsOff: false, program: 0 };
  if (choice) {
    if (choice.chord !== null) { options.chordprog = choice.chord; }
    if (choice.bass !== null) { options.bassprog = choice.bass; }
    if (choice.drumPattern) { options.drum = choice.drumPattern; options.drumBars = choice.drumBars; }
  }
  var tune = ABCJS.renderAbc('*', abc, {})[0];
  var meter = tune && tune.getMeterFraction ? tune.getMeterFraction() : null;
  return writeMidi(tune.setUpAudio(options), { meter: meter ? { num: meter.num, den: meter.den } : null,
                                               title: (take.title || '').trim() });
}

function statusLine(message, kind) {
  var node = $('render-status');
  if (node) {
    node.textContent = message || '';
    node.className = 'status' + (kind ? ' ' + kind : '');
  }
}

if (typeof window !== 'undefined') {
  window.toast = function (msg, kind) {
    statusLine(msg, kind || 'good');
  };
}

/* ---------------------------------------------------------------- harmony ---
   How predictable the chords of a score plan are. Each step is a setting of the
   engine's yue2_harmony node; the server holds the mapping, and these are only the
   words. Songs from a prompt only: a cover takes its chords from the recording. */
var HARMONY_WORDS = [t('Familiar'), t('Varied'), t('Colourful'), t('Adventurous'), t('Outside')];
var HARMONY_HINTS = [
  t('YuE2’s own chords. Often one four-chord loop for the whole song.'),
  t('Avoids repeating the same chords. Stays in the key.'),
  t('Verse and chorus get different progressions, with richer chords.'),
  t('Keeps the harmony moving, and borrows chords from outside the key.'),
  t('Adventurous, and reaches further outside the key.')
];

/* Familiar on an engine without the harmony control, whatever the slider was left at: the form
   starts at Varied, and a saved form or a take being edited may hold more. */
function harmonyStep() {
  if (State.options && State.options.harmony_available === false) { return 0; }
  var step = parseInt($('harmony').value, 10);
  return isNaN(step) ? 0 : Math.max(0, Math.min(HARMONY_WORDS.length - 1, step));
}

function paintHarmony() {
  var available = State.options.harmony_available !== false;
  var step = harmonyStep();
  // With no score there is no plan for it to steer.
  $('harmony').disabled = !available || noScore();
  if (!available) { $('harmony').value = '0'; }
  $('harmony-word').textContent = HARMONY_WORDS[step];
  // The same node follows a structure exactly and sets the chord details, so they go with it.
  var follow = $('follow-structure');
  if (follow) {
    follow.disabled = !available;
    if (!available) { follow.checked = false; }
    if ($('follow-wrap')) {
      $('follow-wrap').classList.toggle('disabled', !available);
      if (!available) { $('follow-wrap').title = t('Following a structure exactly needs the harmony control: rebuild the engine to use it.'); }
    }
  }
  ['adv-chord-hold-limit', 'adv-chord-outside-bonus', 'adv-chord-sections'].forEach(function (id) {
    if ($(id)) { $(id).disabled = !available; }
  });
  $('harmony-hint').textContent = available
    ? HARMONY_HINTS[step]
    : t('The engine has no harmony control. Rebuild the engine to use this.');
  if ($('style-lora') && $('style-lora').value) { paintStyleLoraNote(); }
}

/* ---------------------------------------------------------------- no score ---
   A song can be sung with no score: no plan is written, and YuE2 composes the tune and the chords as it sings.
   It is the Mode list's third choice, for songs only: a cover is its recording's score, and an instrumental needs a
   score to keep its voice out.  What steers a plan has nothing to act on, so it is greyed out while it is chosen. */
function noScore() {
  return State.mode === 'song' && Boolean($('mode')) && $('mode').value === 'off';
}

function paintNoScore() {
  var option = $('mode-off');
  if (!option || !$('mode')) { return; }
  var song = State.mode === 'song';
  option.hidden = !song;
  option.disabled = !song;
  if (!song && $('mode').value === 'off') { $('mode').value = 'full'; }
  var off = noScore();
  if ($('mode-hint')) {
    $('mode-hint').classList.toggle('hidden', !off);
    $('mode-hint').textContent = off
      ? t('No plan: YuE2 writes the tune as it sings.')
      : '';
  }
  if ($('variety')) { $('variety').disabled = off; }
  if ($('variety-field')) { $('variety-field').classList.toggle('disabled', off); }
  if ($('harmony-field')) { $('harmony-field').classList.toggle('disabled', off); }
  if ($('words-changed')) { $('words-changed').classList.toggle('disabled', off); }
  if ($('keep-tune')) { $('keep-tune').disabled = off; }
  if ($('follow-structure')) {
    $('follow-structure').disabled = off || State.options.harmony_available === false;
    if ($('follow-wrap')) { $('follow-wrap').classList.toggle('disabled', $('follow-structure').disabled); }
  }
  paintHarmony();
}

function setMode(mode) {
  rememberSourceFor(State.mode, mode);
  State.newStructure = false;
  State.mode = mode;
  Array.prototype.forEach.call(document.querySelectorAll('.modes .mode'), function (button) {
    button.classList.toggle('active', button.dataset.mode === mode);
  });
  var cover = mode === 'cover';
  var inst = mode === 'inst';
  var show = function (id, on) { $(id).style.display = on ? '' : 'none'; };
  // An instrumental can be played from a recording's score, as a cover is.
  show('cover-only', cover || inst);
  if ($('source-lyrics')) { show('source-lyrics', cover); }
  var sourceLabel = $('cover-only') ? $('cover-only').querySelector('label') : null;
  if (sourceLabel) { sourceLabel.textContent = inst ? t('From a recording (optional)') : t('Source recording'); }
  paintSourcePickerMenu();
  updateLyricsWriteVisibility();
  // It acts on a recording, so it lives with the recording's own buttons, which
  // the whole cover-only block already shows and hides.
  show('auto-wrap', !cover);
  // Both steer the score writer, which a cover never uses: its score is the transcription.
  show('harmony-field', !cover);
  show('variety-field', !cover);
  // A cover has no plan to write or render again, but its score can still be played as an instrumental.
  show('plan-actions', true);
  // Its buttons wear the colour of the mode, as the editor's main button does.
  if ($('plan-actions')) { $('plan-actions').dataset.mode = State.mode; }
  ['render-take', 'reroll'].forEach(function (id) { if ($(id)) { $(id).style.display = cover ? 'none' : ''; } });
  // An instrumental has no words and no voice; its structure takes the lyrics' place.
  show('lyrics-field', !inst);
  show('vocal-field', !inst);
  if (typeof paintPersonaField === 'function') { paintPersonaField(); }   // nor a recorded voice
  show('structure-field', inst);
  show('follow-wrap', State.mode === 'song');
  paintSongPlan();
  if (cover) { paintStructure(); }
  show('mode-field', !inst);
  paintNoScore();
  $('headline').textContent = cover ? t('Cover a song') : (inst ? t('Write an instrumental') : t('Write a song'));
  $('sub').textContent = cover
    ? t('Your own recording in. A new arrangement, new vocals, and an editable score out.')
    : inst ? t('Style and structure in. YuE2 writes the melody and the chords, then plays it with no vocal.')
    : t('Style and lyrics in. YuE2 writes the melody and the chords, then sings it.');
  $('score-label').textContent = cover ? t('Score') : t('Score plan');
  show('create-cover', cover);
  show('create-song', mode === 'song');
  show('create-inst', inst);
  var button = $('start-fresh');
  button.textContent = cover ? t('New cover') : (inst ? t('New instrumental') : t('New song'));
  button.classList.remove('type-cover', 'type-song', 'type-inst');
  button.classList.add(inst ? 'type-inst' : (cover ? 'type-cover' : 'type-song'));
  refreshTitleHint();
  paintPresets();
  if (inst) {
    if (typeof paintInstSource === 'function') { paintInstSource(); } else { paintStructure(); }
    paintFeel();
    if ($('style-lora') && $('style-lora').value && $('style-lora-clip') && $('style-lora-clip').value === '1') {
      $('style-lora-clip').value = 0.6;
      paintStyleLoraStrengths();
    }
  }
  paintStyleLoraNote();
  var ownedByTake = Boolean(takeIdInEditor());
  if (cover) {
    claimEditorFor(null);
    $('score-badge').textContent = t('no score');
    $('score-badge').className = 'badge';
    paintSource();
  } else if (inst && currentSource()) {
    // Its recording's score, as a cover's: a song's plan must not stay in the box.
    claimEditorFor(null);
    paintSource();
  } else if (!ownedByTake) {
    // The editor held a transcription of an uploaded recording. A song must not reuse it.
    // Cleared by the app, not by anyone's edit, so nothing is left unsaved: without the
    // baseline going too, + Song asked whether to discard changes nobody had made.
    $('abc').value = '';
    scoreBaseline('');
    setSelection({});
    $('score-badge').textContent = t('no plan yet');
    $('score-badge').className = 'badge';
    setChart('');
    statusLine(inst ? t('Choose an instrument and structure to start an instrumental.') : t('Write a score plan to start a song from scratch.'));
  }
  followRecordingCap();
  if (inst) { paintInstSource(); }
  // No recording on show, so no word about one's tempo.
  if (!cover && !(inst && currentSource())) { paintSourceTempo(null); }
}

/* The working score and the take it belongs to survive a reload, so the render
   button still knows what it is rendering. */
function saveWorkingScore() {
  try {
    localStorage.setItem('yue2.abc', $('abc').value);
    localStorage.setItem('yue2.take', takeIdInEditor() || '');
  } catch (err) { /* private mode */ }
}

function loadWorkingScore() {
  var abc = null;
  var id = null;
  try {
    abc = localStorage.getItem('yue2.abc');
    id = localStorage.getItem('yue2.take');
  } catch (err) { return; }
  if (abc) { $('abc').value = abc; scoreBaseline(abc); }
  if (id) {
    // The box holds this take's score, and the form describes it.
    restoreSelection({ formTakeId: id, boxKind: 'take', boxId: id });
  }
}

/* Say why the buttons are unusable instead of doing nothing when clicked. */
/* The Save score button says when there is something to save, and says so when it
   has saved. The baseline is the text the editor last loaded or saved, so a plan
   that arrives from the engine counts as already saved. */
function scoreBaseline(text) {
  State.savedAbc = text || '';
  State.sectionsOriginal = '';
  State.wordsOriginal = '';
  State.wordsFollowed = false;
  if (State.mode === 'cover' && $('structure-body')) { paintStructure(); }
  if (State.mode === 'inst' && $('structure-body')) { paintInstSource(); }
  paintStructureNotice();
  paintScoreDirty();
}

function scoreIsDirty() {
  if (!State.savedAbc) { return false; }
  return ($('abc').value || '') !== State.savedAbc;
}

function paintScoreDirty() {
  var dirty = scoreIsDirty();
  ['save-score', 'score-save'].forEach(function (id) {
    var button = $(id);
    if (!button || button.dataset.confirming === '1') { return; }
    button.classList.toggle('needs-save', dirty);
    button.textContent = dirty ? (id === 'score-save' ? t('Save') : t('Save score')) : t('Saved');
    button.title = dirty ? t('This score has changes that are not saved yet')
                         : t('No changes since the last save');
    button.disabled = !dirty;
  });
}

function confirmScoreSaved() {
  ['save-score', 'score-save'].forEach(function (id) {
    var button = $(id);
    if (!button) { return; }
    button.dataset.confirming = '1';
    button.classList.remove('needs-save');
    button.textContent = t('Saved');
    button.disabled = true;
    setTimeout(function () {
      delete button.dataset.confirming;
      paintScoreDirty();
    }, 1600);
  });
}

var titleAutoSaveTimer = null;
var titleSaveInProgress = false;

function setTitleSaveStatus(text, kind) {
  var el = $('title-save-status');
  if (!el) { return; }
  el.textContent = text || '';
  el.className = 'title-save-status' + (kind ? ' ' + kind : '');
}

function titleSaveStatusText() {
  var el = $('title-save-status');
  return el ? el.textContent : '';
}

function scheduleTitleAutoSave() {
  if (titleAutoSaveTimer) {
    clearTimeout(titleAutoSaveTimer);
    titleAutoSaveTimer = null;
  }
  var take = editorTake();
  if (!take || !take.id) {
    setTitleSaveStatus('');
    return;
  }
  var newTitle = ($('title').value || '').trim();
  if (!newTitle || newTitle === take.title) {
    setTitleSaveStatus('');
    return;
  }
  titleAutoSaveTimer = setTimeout(function () {
    saveTitleIfDirty();
  }, 1200);
}

/* The title box renames the take open in the editor as it is typed in.  When the editor is left by making a new
   take instead (Write score plan, Create cover), the new title was meant for the new take: the one it was made
   from gets its own name back. */
async function titleBack() {
  if (titleAutoSaveTimer) { clearTimeout(titleAutoSaveTimer); titleAutoSaveTimer = null; }
  for (var waited = 0; titleSaveInProgress && waited < 50; waited++) {
    await new Promise(function (done) { setTimeout(done, 100); });
  }
  var before = State.titleBefore;
  State.titleBefore = null;
  if (!before) { return; }
  try {
    await api('/api/takes/' + before.id + '/rename', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: before.title })
    });
    var listed = takeById(before.id);
    if (listed) { listed.title = before.title; }
    paintTakes();
    paintSheet();
  } catch (err) { /* the old take keeps the new name: nothing lost */ }
}

async function saveTitleIfDirty() {
  if (titleAutoSaveTimer) {
    clearTimeout(titleAutoSaveTimer);
    titleAutoSaveTimer = null;
  }
  var take = editorTake();
  if (!take || !take.id) { return; }
  var newTitle = ($('title').value || '').trim();
  if (!newTitle || newTitle === take.title) { return; }

  if (titleSaveInProgress) {
    scheduleTitleAutoSave();
    return;
  }

  titleSaveInProgress = true;
  var takeId = take.id;
  var prevTitle = take.title;

  // Optimistically update in-memory state so any immediate close or UI paint reflects the new name
  take.title = newTitle;
  if (State.formTake && State.formTake.id === takeId) {
    State.formTake.title = newTitle;
  }
  for (var i = 0; i < State.takes.length; i++) {
    if (State.takes[i].id === takeId) {
      State.takes[i].title = newTitle;
      break;
    }
  }
  saveForm();
  if (State.playing === takeId) {
    $('np-title').textContent = newTitle;
    if (window.Visualizer) { window.Visualizer.updateTakeInfo(); }
  }
  paintTakes();
  paintSheet();

  setTitleSaveStatus(t('Saving…'), 'saving');

  try {
    var updated = await api('/api/takes/' + takeId + '/rename', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: newTitle })
    });
    take.title = updated.title;
    if (State.formTake && State.formTake.id === takeId) {
      State.formTake.title = updated.title;
    }
    // The first name it had in this editor session, so a new take made from here can give it back (titleBack).
    if (!State.titleBefore || State.titleBefore.id !== takeId) { State.titleBefore = { id: takeId, title: prevTitle }; }
    setTitleSaveStatus(t('Saved'), 'saved');
    setTimeout(function () {
      if (titleSaveStatusText() === 'Saved') {
        setTitleSaveStatus('');
      }
    }, 2000);
  } catch (err) {
    take.title = prevTitle;
    if (State.formTake && State.formTake.id === takeId) {
      State.formTake.title = prevTitle;
    }
    paintTakes();
    paintSheet();
    setTitleSaveStatus(t('Could not save'), 'error');
  } finally {
    titleSaveInProgress = false;
    var currentInput = ($('title').value || '').trim();
    if (currentInput && currentInput !== take.title) {
      scheduleTitleAutoSave();
    }
  }
}

var scoreAutoSaveTimer = null;
function scheduleScoreAutoSave() {
  if (scoreAutoSaveTimer) { clearTimeout(scoreAutoSaveTimer); }
  if (!takeIdInEditor() && !(State.mode === 'cover' && currentSource())) { return; }
  scoreAutoSaveTimer = setTimeout(function () {
    if (scoreIsDirty()) {
      saveScore(true);
    }
  }, 1200);
}

async function saveScore(silent) {
  if (scoreAutoSaveTimer) { clearTimeout(scoreAutoSaveTimer); scoreAutoSaveTimer = null; }
  if (!scoreIsDirty()) { return true; }
  // A Jam pass open in the editor keeps the score it was made with: an edit goes with the render, onto the new take.
  if (jamPassInEditor()) { return true; }
  // Sections rearranged here are not saved over the recording or the take as they go: they are made into the next
  // cover or render, and Reset undoes them.  Saving them was what made a recording forget its own order.
  if (silent && sectionsRearranged()) { return true; }
  var takeId = takeIdInEditor();
  var source = currentSource();
  var url = takeId ? '/api/takes/' + takeId + '/score'
                   : (State.mode === 'cover' && source ? '/api/sources/' + source.id + '/score' : '');
  if (!url) {
    if (!silent) {
      statusLine(State.mode !== 'cover'
        ? I18N.t('A score plan is saved with its take. Write a score plan first.')
        : I18N.t('Choose a recording to save this score to.'), 'bad');
    }
    return false;
  }
  var abcVal = $('abc').value;
  var oldBaseline = State.savedAbc;
  scoreBaseline(abcVal);
  var t = takeId ? takeById(takeId) : null;
  var oldTakeAbc = t ? t.abc : null;
  if (t) { t.abc = abcVal; }
  if (State.formTake && State.formTake.id === takeId) { State.formTake.abc = abcVal; }
  if (source && (!takeId || State.mode === 'cover')) { source.abc = abcVal; }
  confirmScoreSaved();
  paintScoreDirty();

  try {
    await api(url, {
      method: 'PUT', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ abc: abcVal })
    });
    if (!silent) { statusLine(I18N.t('Score saved.'), 'good'); }
    loadSources();
    loadTakes();
    return true;
  } catch (err) {
    scoreBaseline(oldBaseline);
    if (t) { t.abc = oldTakeAbc; }
    paintScoreDirty();
    statusLine(I18N.t('Could not save the score: {message}', { message: err.message }), 'bad');
    return false;
  }
}

/* A song open with its score: one whose plan is ready and not yet rendered (an imported take, or one planned without
   Render as soon as the plan is ready, or one whose render failed), or one already rendered. Render this score is the
   likelier next step, so the foot offers it as the main button, and Write score plan, which writes a new tune, steps
   back beside its tick box. Rendered, it makes a new take beside the original, with the editor's settings as they are
   now: a new voice, a new LoRA, the same seed. */
function paintFootRender() {
  var btn = $('foot-render');
  if (!btn) {
    // Before the tick box, which belongs to Write score plan and stays beside it.
    var before = $('auto-wrap') || $('create-song');
    if (!before || !before.parentNode) { return; }
    btn = document.createElement('button');
    btn.id = 'foot-render';
    btn.className = 'primary hidden';
    btn.type = 'button';
    btn.textContent = t('Render this score');
    btn.addEventListener('click', function () { doRenderTake(); });
    before.parentNode.insertBefore(btn, before);
  }
  var take = editorOpen() && State.mode === 'song' && takeIdInEditor() ? editorTake() : null;
  var rendered = Boolean(take && take.status === 'done' && take.has_audio);
  var unrendered = Boolean(take && (take.status === 'planned' || take.status === 'failed') && !take.has_audio);
  // Changed words have Sing with new words, no score Sing with no score, and a Jam pass Render this score, as the main button.
  var show = Boolean((rendered || unrendered) && take.abc && take.abc.trim() &&
    !noScore() && !wordsChanged() && !jamPassInEditor());
  btn.classList.toggle('hidden', !show);
  btn.title = rendered
    ? t('Sings this score again in a new take, with the settings as they are now: the style and its voice, the Style LoRA, the seed. The original take stays as it is.')
    : (show ? t('Renders this take\'s plan, with the settings as they are now.') : '');
  // Render this score leads; Write score plan steps back beside its tick box.
  if (btn.parentNode) { btn.parentNode.classList.toggle('foot-rerender', show); }
  // Shown here, it is not shown twice: the score's own row loses its copy meanwhile.
  if ($('render-take')) { $('render-take').classList.toggle('hidden', show); }
}

function setScoreActions() {
  var enabled = Boolean(takeIdInEditor());
  ['render-take', 'reroll', 'make-instrumental'].forEach(function (name) {
    var node = $(name);
    if (!node) { return; }
    node.disabled = !enabled;
    node.style.opacity = enabled ? '' : '0.45';
    node.style.cursor = enabled ? '' : 'not-allowed';
  });
  var fresh = enabled && wordsChanged();
  // Words with more sections than the tune has: the tune cannot sing them, so a new plan is written unless asked otherwise.
  var gap = fresh && State.mode === 'song' ? tuneGap() : null;
  var owner = scoreOwner();
  if (gap && owner && State.gapSeen !== owner.id) {
    State.gapSeen = owner.id;
    if ($('keep-tune')) { $('keep-tune').checked = false; }
  }
  if (!gap) { State.gapSeen = null; }
  if ($('keep-tune-note')) {
    $('keep-tune-note').classList.toggle('hidden', !gap);
    if (gap) {
      $('keep-tune-note').textContent = $('keep-tune') && $('keep-tune').checked ? gap.keep : gap.fresh;
    }
  }
  var keep = keepTune();
  // A cover's score is its recording's, so there is no plan to write again, unless the planner wrote it around the recording's tune.
  if (State.mode === 'cover' && $('reroll')) { $('reroll').style.display = owner && owner.hook_section ? '' : 'none'; }
  var off = noScore();
  $('render-take').textContent = fresh ? t('Sing with new words') : (off ? t('Render with no score') : t('Render this score'));
  // Already an instrumental: nothing to make.  With no score, nothing to play on an instrument.
  if ($('make-instrumental')) { $('make-instrumental').style.display = State.mode === 'inst' || off ? 'none' : ''; }
  // The switch is for a song: its main button would otherwise write a new tune.
  if ($('words-changed')) { $('words-changed').classList.toggle('hidden', !(fresh && State.mode === 'song')); }
  // A Jam pass opened in the editor is made into a take by rendering its own score, as Full Song does: a new plan would
  // be a different song, not the pass.  Write a new plan on the Score page is still there for that.
  var passRender = jamPassInEditor() && !fresh && !off;
  $('create-song').textContent = passRender ? t('Render this score')
    : (keep ? t('Sing with new words') : (off ? t('Sing with no score') : t('Write score plan')));
  // With no score there is no plan to wait for, so nothing to render once it is written.
  if ($('auto-wrap')) { $('auto-wrap').style.visibility = keep || off || passRender ? 'hidden' : ''; }
  $('score-note').textContent = !enabled
    ? (off ? t('With no score, YuE2 writes the tune and the chords as it sings.')
      : t('Nothing to render yet. Write a score plan, or press Score on a take in the library.'))
    : off ? t('With no score, YuE2 writes the tune as it sings. Render with no score sings these words again in a new take; Write a new plan writes a score for them.')
    : (State.mode === 'cover'
      ? t('Make an instrumental plays this score on an instrument, with no voice, in a new take; the cover stays as it is.')
      : (fresh
        ? t('The words have changed. Sing with new words keeps this score\'s tune and makes a new take; the original stays as it is.')
        : t('Render this score makes audio from the score above, keeping its melody and chords. Write a new plan asks YuE2 for a different melody, same words.')));
  paintFootRender();
}

/* Changed words on a song with a score, and Keep this tune ticked: the main button
   sings the score with them rather than writing a new plan. A page from before the
   switch had a button in its place, which does the same. */
function keepTune() {
  if (State.mode !== 'song' || !wordsChanged() || noScore()) { return false; }
  return !$('keep-tune') || $('keep-tune').checked;
}

/* Everything the editor shows that a render uses, so a render is made from what is
   on screen rather than from what the take last had. */
function editorRenderSettings() {
  var data = withStyleLora({
    style: $('style').value,
    max_duration: capInBox(),
    mode: $('mode').value,
    seed: pickSeed(),
    interpretation: $('interpretation').value,
    realaudio: $('realaudio').checked, normalise: normaliseWanted()
  });
  // The voice the editor shows, none included: a voice chosen for a planned take is sung by its render.
  if ($('persona-select')) {
    var sung = State.mode !== 'inst';      // an instrumental is never sung in a recorded voice
    data.voice_id = sung ? VOICES.pick || '' : '';
    data.voice_mix = sung ? voiceMixWanted() || {} : {};
  }
  if ($('style-lora') && !data.style_lora) {
    // None, chosen from a list that holds the take's LoRA, turns it off. A list
    // without it, not loaded yet or with the file gone, is no choice at all.
    var had = (scoreOwner() || {}).style_lora;
    var listed = had && Array.prototype.some.call($('style-lora').options, function (o) { return o.value === had; });
    if (!had || listed) { data.style_lora = ''; }
  }
  return withAdvancedSettings(data);
}

/* Same tune, new words. The planner reads every word before it writes a note, so a
   plan for changed words is a new tune. Sung to the score in the box instead, they
   keep this one: the take that owns the score, and whether the words have moved on. */
function scoreOwner() {
  var id = takeIdInEditor();
  if (!id) { return null; }
  return (State.takes || []).find(function (t) { return t.id === id; }) ||
    (State.formTake && State.formTake.id === id ? State.formTake : null);
}

/* How many sections the words ask for against how many the tune's score has, when the words ask for more. */
function tuneSectionGap() {
  var spans = scoreSectionSpans($('abc').value);
  var asked = String($('lyrics').value || '').split('\n').filter(function (line) { return /^\[[^\]]+\]\s*$/.test(line.trim()); }).length;
  return spans.length && asked > spans.length ? { asked: asked, have: spans.length } : null;
}

/* A rough count of the syllables in some lyrics: runs of vowels in each word, the silent final e left out.  Close enough to
   compare with the notes a tune has, which is all it is for. */
function lyricSyllables(text) {
  var total = 0;
  String(text || '').split('\n').forEach(function (line) {
    line = line.trim();
    if (!line || line.charAt(0) === '[' || /^title\s*:/i.test(line)) { return; }
    (line.toLowerCase().match(/[a-z']+/g) || []).forEach(function (word) {
      var base = word.length > 3 && !/(le|ee)$/.test(word) ? word.replace(/e$/, '') : word;
      total += Math.max(1, (base.match(/[aeiouy]+/g) || []).length);
    });
  });
  return total;
}

/* Why the take's tune cannot sing the words in the box, if it cannot: more sections than it has, far more
   syllables than it has notes (long lines on a tune made for short ones), or far fewer (short lines on a tune made
   for long ones, which leave notes for the singer to fill).  Songs written to fit run at about
   one syllable to a note; well beyond that the lines are repeated or dropped. */
/* Past this many syllables a note, a tune cannot sing the words: they are crammed onto its notes and come out
   garbled, unless that is the style (rap can run past it): Keep this tune is unticked, and can be ticked again. */
var WORDS_PER_NOTE = 1.3;
/* Below this many syllables a note, the words leave much of the tune with nothing to sing, and the singer fills those
   notes with words of its own: Keep this tune is unticked the same way.  Plans written to fit run at about one. */
var FEWEST_WORDS_PER_NOTE = 0.75;

function tuneGap() {
  var sections = tuneSectionGap();
  if (sections) {
    return { keep: t('Your words have {asked} sections and this tune has {have}. Keeping the tune sings only the first {have}.', { asked: sections.asked, have: sections.have }),
             fresh: t('Your words have {asked} sections and this tune has {have}. A new plan is written, so all of them are used.', { asked: sections.asked, have: sections.have }) };
  }
  var notes = vocalNotes($('abc').value);
  var syllables = lyricSyllables($('lyrics').value);
  if (notes >= 20 && syllables >= 40 && syllables > notes * WORDS_PER_NOTE) {
    var about = Math.round(syllables / 10) * 10;
    return { keep: t('Your words need about {about} syllables and this tune has {notes} notes, so they are crammed onto them: expect garbled or dropped words.', { about: about, notes: notes }),
             fresh: t('Your words need about {about} syllables and this tune has {notes} notes. A new plan is written to fit them.', { about: about, notes: notes }) };
  }
  if (notes >= 40 && syllables >= 20 && syllables < notes * FEWEST_WORDS_PER_NOTE) {
    var few = Math.round(syllables / 10) * 10;
    return { keep: t('Your words have about {few} syllables and this tune has {notes} notes, so the singer fills the rest with words of its own.', { few: few, notes: notes }),
             fresh: t('Your words have about {few} syllables and this tune has {notes} notes. A new plan is written to fit them.', { few: few, notes: notes }) };
  }
  return null;
}

function wordsChanged() {
  var take = scoreOwner();
  if (!take || take.kind === 'instrumental' || State.mode === 'inst') { return false; }
  if (($('abc').value || '').trim().length <= 50) { return false; }
  var norm = function (text) { return (text || '').replace(/\r\n/g, '\n').trim(); };
  var words = norm($('lyrics').value);
  return Boolean(words) && words !== norm(take.lyrics);
}

async function doSingNewWords() {
  var take = scoreOwner();
  if (!take) { statusLine(t('Nothing to sing yet. Write a score plan first.'), 'bad'); return; }
  var payload = editorRenderSettings();
  payload.lyrics = $('lyrics').value;
  payload.brief = $('write-brief') ? $('write-brief').value.trim() : undefined;
  payload.abc = $('abc').value;
  payload.title = $('title').value.trim();
  try {
    var made = await api('/api/takes/' + take.id + '/words', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    // The form now describes the new take, which owns the score and the words.
    State.formTake = { id: made.id, kind: take.kind, lyrics: payload.lyrics, abc: payload.abc };
    $('title').value = made.title;
    scoreBaseline($('abc').value);
    setSelection({ formTakeId: made.id, boxKind: 'take', boxId: made.id });
    State.formEdited = false;
    saveForm();
    statusLine(t('Singing the same tune with the new words…'));
    loadTakes();
    closeEditor();
  } catch (err) {
    statusLine(t('Could not sing: {message}', { message: err.message }), 'bad');
  }
}

function syncEditor() {
  saveWorkingScore();
  setScoreActions();
}

/* Which take owns the score currently in the box.  A take we are still waiting on
   does NOT own it: there is nothing to render until its score arrives. */
function takeIdInEditor() {
  return scoreTakeId() || selectedTakeId() || (State.formTake ? State.formTake.id : '') || '';
}

function claimEditorFor(takeId) {
  setSelection({ formTakeId: takeId || null, boxKind: takeId ? 'take' : 'none', boxId: takeId || null });
}

function stopAwaiting() {
  if (!Selection.awaiting) { return; }
  setSelection({ formTakeId: Selection.formTakeId, boxKind: Selection.boxKind, boxId: Selection.boxId });
}

async function watchPlan() {
  var waiting = awaitingPlanId();
  if (!waiting) { return; }
  var take;
  try {
    take = await api('/api/takes/' + waiting);
  } catch (err) {
    stopAwaiting();
    return;
  }
  if (take.abc && take.abc.length > 50 && scoreTakeId() !== take.id) {
    $('abc').value = take.abc;
    scoreBaseline(take.abc);
    // The plan is here, so the take owns the box from now on.
    setSelection({ formTakeId: take.id, boxKind: 'take', boxId: take.id });
    $('score-badge').textContent = t('plan ready');
    $('score-badge').className = 'badge ok';
    $('score-box').open = true;
    setChart(chordChart(take.abc));
    // The plan may have raised the take's cap to fit it; the box follows unless it was typed in.
    if (!State.capTyped && take.max_duration) { $('max-duration').value = Math.round(take.max_duration); }
    showPlanLength(take.abc);
    statusLine(t('Plan ready. Edit it, or press render.'), 'good');
    loadTakes();
    return;
  }
  if (take.status === 'failed') {
    statusLine(t('Plan failed: {value}', { value: tr(take.error) || t('unknown error') }), 'bad');
    stopAwaiting();
    loadTakes();
  } else if (take.status === 'planned' || take.status === 'done') {
    // It finished between two polls: if the box never received the plan, it is
    // still on the take, and the call above will have filled it.
    stopAwaiting();
    loadTakes();
  }
}

/* The seed field's value when it is fixed, else a new one, shown in the field. */
function pickSeed() {
  var seed = parseInt($('seed').value, 10);
  if (!($('seed-fixed').checked) || isNaN(seed)) {
    seed = Math.floor(Math.random() * 4294967295);
    $('seed').value = seed;
  }
  return seed;
}

function songProblem() {
  return $('lyrics').value.trim() ? '' : t('Write some lyrics first. The planner needs words to shape the melody.');
}

function songBody(seed) {
  return withAdvancedSettings(withStyleLora({
    title: $('title').value.trim() || guessTitle($('lyrics').value),
    style: $('style').value,
    lyrics: $('lyrics').value,
    brief: $('write-brief') ? $('write-brief').value.trim() || null : null,
    mode: noScore() ? 'off' : undefined,      // no score: rendered at once, with no plan
    seed: seed,
    interpretation: $('interpretation').value,
    max_duration: capInBox(),
    cap_typed: Boolean(State.capTyped),      // a cap nobody typed rises to fit the plan
    auto_render: $('auto-render').checked,
    variety: $('variety').value,
    harmony: harmonyStep(),
    space_id: targetSpaceId(),
    voice_id: VOICES.pick || null,
    voice_mix: voiceMixWanted(),
    realaudio: $('realaudio').checked, normalise: normaliseWanted()
  }));
}

async function doPlan() {
  if (jamPassInEditor() && !wordsChanged() && !noScore()) { await renderInPlace(); return; }   // see setScoreActions
  if (keepTune()) { await doSingNewWords(); return; }
  var problem = songProblem();
  if (problem) { statusLine(problem, 'bad'); return; }
  var seed = pickSeed();
  statusLine(t('Queued…'));
  try {
    var take = await api('/api/songs', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(songBody(seed))
    });
    titleBack();
    if (noScore()) {   // no plan to wait for: it is rendered at once, as a cover is
      setSelection({ formTakeId: take.id, boxKind: 'take', boxId: take.id });
      statusLine(t('Singing it with no score…'));
      loadTakes();
      closeEditor();
      return;
    }
    setSelection({ formTakeId: take.id, boxKind: 'none', boxId: null, awaiting: take.id });
    statusLine(t('Writing the score plan…'));
    loadTakes();
    editorAfterPlan();
  } catch (err) {
    statusLine(t('Could not start: {message}', { message: err.message }), 'bad');
  }
}

/* Render this score: a take that already has audio gets a new take beside it, so a render never
   overwrites one that may be worth keeping.  A take with no audio yet is filled in. */
async function doRenderTake() {
  var take = scoreOwner();
  if (!take || take.status !== 'done' || take.kind === 'cover' || wordsChanged()) { await renderInPlace(); return; }
  var payload = editorRenderSettings();
  payload.abc = $('abc').value;
  payload.title = $('title').value.trim();
  try {
    var made = await api('/api/takes/' + take.id + '/rearrange', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    setSelection({ formTakeId: made.id, boxKind: 'take', boxId: made.id });
    statusLine(t('Rendering…'));
    loadTakes();
    closeEditor();
  } catch (err) {
    statusLine(t('Could not render: {message}', { message: err.message }), 'bad');
  }
}

async function renderInPlace() {
  var id = takeIdInEditor();
  if (!id) {
    statusLine(t('Nothing to render yet. Write a score plan first.'), 'bad');
    $('score-note').textContent = t('Nothing to render yet. Write a score plan, or press Score on a take in the library.');
    return;
  }
  if (wordsChanged()) { await doSingNewWords(); return; }
  try {
    var fromJam = jamPassInEditor();
    if (!noScore() && !fromJam) {   // with no score, none is sent, and the take keeps any it has
      await api('/api/takes/' + id + '/score', {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ abc: $('abc').value })
      });
    }
    var payload = editorRenderSettings();
    if (fromJam && !noScore()) { payload.abc = $('abc').value; }   // onto the new take, not the pass
    var rendering = await api('/api/takes/' + id + '/render', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    // A Jam pass is not rendered in place: the server makes a new take from it, and that is the one to follow.
    var made = rendering && rendering.id && rendering.id !== id ? rendering.id : null;
    var follow = made || takeIdInEditor() || selectedTakeId();
    setSelection({ formTakeId: follow, boxKind: 'take', boxId: follow });
    statusLine(t('Rendering…'));
    loadTakes();
    closeEditor();
  } catch (err) {
    statusLine(t('Could not render: {message}', { message: err.message }), 'bad');
  }
}

/* A new plan is on its way for this take.  The old score leaves the box and the
   take gives up the editor, so watchPlan loads the new plan when it lands instead
   of treating the old one as current. */
function awaitNewPlan(id) {
  $('abc').value = '';
  scoreBaseline('');
  // The take is what the form describes, but it owns nothing until the plan lands.
  setSelection({ formTakeId: id, boxKind: 'none', boxId: null, awaiting: id });
  $('score-badge').textContent = t('writing a new plan');
  $('score-badge').className = 'badge';
  setChart('');
  showPlanLength('');
}

async function doMakeInstrumental() {
  var id = takeIdInEditor();
  if (!id) {
    statusLine(t('Nothing to make an instrumental of yet. Write a score plan first.'), 'bad');
    return;
  }
  try {
    // The score as the box has it, without saving it over the original's.
    await api('/api/takes/' + id + '/instrumental', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ abc: $('abc').value })
    });
    statusLine(t('Making the instrumental…'), 'good');
    loadTakes();
    closeEditor();
  } catch (err) {
    statusLine(t('Could not make it: {message}', { message: err.message }), 'bad');
  }
}

async function doReroll() {
  var id = takeIdInEditor();
  if (!id) { statusLine(t('Nothing to replan yet.'), 'bad'); setScoreActions(); return; }
  // A new plan is a score: a take sung with no score goes back to one (the server does the same).
  if (noScore()) { $('mode').value = 'full'; paintNoScore(); }
  try {
    // The slider and the variety menu apply to the new plan.
    var payload = withAdvancedSettings({ harmony: harmonyStep(), variety: $('variety').value });
    var planning = await api('/api/takes/' + id + '/replan', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    // A Jam pass is not planned again in place: the new plan is a new take's, made from it.
    awaitNewPlan(planning && planning.id ? planning.id : id);
    statusLine(t('Writing a new plan for the same words…'));
    loadTakes();
  } catch (err) {
    statusLine(t('Could not replan: {message}', { message: err.message }), 'bad');
  }
}

/* ------------------------------------------------------------------ takes */
async function loadTakes() {
  var space = State.spaceId, search = State.search, everywhere = searchingEverywhere(), open = insideOpen();
  var filters = (State.filter === 'favourite' ? '&favourite=true' : '') +
    (State.kinds && State.kinds.length ? '&kinds=' + State.kinds.join(',') : '');
  var url = '/api/takes?limit=' + State.takeLimit +
    (everywhere ? '' : '&space_id=' + encodeURIComponent(space)) +
    (search ? '&q=' + encodeURIComponent(search) : '') + filters +
    (open ? '&keep=' + encodeURIComponent(open) : '');   // the take whose insides are open stays, whatever the filters say
  var response = await fetch(url, { cache: 'no-cache' });   // revalidates: unchanged is a 304
  if (!response.ok) { return; }
  var listedText = await response.text();
  // The takes inside the open one: the same filters, asked for beside the list.
  var insideText = '';
  if (open) {
    var within = await fetch('/api/takes?limit=1000&inside=' + encodeURIComponent(open) + filters, { cache: 'no-cache' });
    if (!within.ok) { return; }
    insideText = await within.text();
  }
  // The space, the search or the open take changed while this was on its way: the answer is out of date.
  if (space !== State.spaceId || search !== State.search || everywhere !== searchingEverywhere() || open !== insideOpen()) { return; }
  var text = listedText + '\u0000' + insideText;
  if (text !== State.takesRaw) { loadSpaces(); }   // the counts in the menu may have moved
  State.takesAt = Date.now();
  State.takesTotal = parseInt(response.headers.get('X-Total-Count') || '0', 10) || 0;
  paintSearchCount();
  if (State.rememberWhenFound === search) {
    if (State.takesTotal) { rememberSearch(search); }
    State.rememberWhenFound = '';
  }
  // Nothing new: leave the cards alone, so hover, focus and the play pulse survive.
  // Repaint once a minute anyway, so "2 min ago" keeps moving.
  if (text === State.takesRaw && Date.now() - State.paintedAt < 60000) { return; }
  State.takesRaw = text;
  try {
    var parsedListed = JSON.parse(listedText);
    State.listed = Array.isArray(parsedListed) ? parsedListed : [];
  } catch (err) {
    State.listed = [];
  }
  if (open && State.inside) {
    State.inside.takes = insideText ? JSON.parse(insideText) : [];
    // Its take was deleted or moved away while its insides were open, or the last take inside it was taken
    // out or deleted: there is nothing left to hold open.
    if (!State.listed.some(function (take) { return take.id === open && heldBy(take) > 0; })) { State.inside = null; }
  }
  State.takes = State.listed.concat(insideTakes());
  paintTakes();
  var curPlayingId = State.playing || State.loadedId;
  if (curPlayingId && typeof takeById === 'function') {
    var curPlaying = takeById(curPlayingId);
    if (curPlaying) {
      if (typeof paintNpCover === 'function') {
        paintNpCover(curPlaying);
      }
      if (window.Visualizer && window.Visualizer.currentTake && window.Visualizer.currentTake.id === curPlaying.id) {
        if (curPlaying.art) {
          if (!window.Visualizer.currentTake.art || window.Visualizer.currentTake.art !== curPlaying.art) {
            window.Visualizer.applyArtwork(curPlaying.art);
          }
        } else if (window.Visualizer.currentTake.art && typeof window.Visualizer.clearArtwork === 'function') {
          window.Visualizer.clearArtwork(curPlaying.id);
        }
      }
      if (curPlaying.art && typeof updateMediaSession === 'function') {
        updateMediaSession(curPlaying);
      }
    }
  }
  if (!State.loadedId && !State.audition && !State.playing && typeof activateTakeRecording === 'function') {
    var activeTake = typeof selectedTakeId === 'function' && selectedTakeId() && typeof takeById === 'function' ? takeById(selectedTakeId()) : null;
    if (activeTake) {
      activateTakeRecording(activeTake);
    }
  }
}

/* ----------------------------------------------------------------- spaces
   Each take lives in one space. Which space is on show is this browser's choice. */
async function loadSpaces() {
  var spaces = await api('/api/spaces');
  State.spaces = Array.isArray(spaces) ? spaces : [];
  if (!State.spaces.some(function (space) { return space.id === State.spaceId; })) {
    showSpace('default');   // deleted elsewhere, or never existed here
  }
  paintSpaces();
}

function currentSpace() {
  return (Array.isArray(State.spaces) ? State.spaces : []).filter(function (space) { return space.id === State.spaceId; })[0] || null;
}

function targetSpaceId() {
  return State.spaceId === 'trash' ? 'default' : (State.spaceId || 'default');
}

function releaseAudioIf(ids) {
  var idList = Array.isArray(ids) ? ids : [ids];
  var playingHit = State.playing && idList.indexOf(State.playing) !== -1;
  var loadedHit = State.loadedId && idList.indexOf(State.loadedId) !== -1;
  if (!playingHit && !loadedHit) { return; }
  var audio = $('audio');
  if (audio) {
    audio.pause();
    audio.removeAttribute('src');
    try { audio.load(); } catch (err) { /* ignore */ }
  }
  if (playingHit) { State.playing = null; }
  if (loadedHit) { State.loadedId = null; State.loadedTake = null; }
  paintTransport();
}

function paintSpaces() {
  var select = $('space');
  var html = (Array.isArray(State.spaces) ? State.spaces : []).map(function (space) {
    return '<option value="' + esc(space.id) + '">' + esc(space.name) + ' (' + space.takes + ')</option>';
  }).join('');
  if (select.dataset.html !== html) {
    select.innerHTML = html;
    select.dataset.html = html;
  }
  select.value = State.spaceId;
  $('space-delete').disabled = State.spaceId === 'default' || State.spaceId === 'trash';
  if ($('space-rename')) { $('space-rename').disabled = State.spaceId === 'trash'; }
  paintTakesHeading();
}

function paintTakesHeading() {
  var space = currentSpace();
  var everywhere = searchingEverywhere();
  $('takes-heading').textContent = everywhere ? t('All spaces') : (space ? space.name : t('Your takes'));
  if ($('space-count')) {
    $('space-count').textContent = everywhere || !space ? '' : tn(space.takes, '{n} take', '{n} takes');
  }
  if ($('trash-empty')) {
    $('trash-empty').classList.toggle('hidden', everywhere || State.spaceId !== 'trash' || !space || !space.takes);
  }
  if ($('space-menu') && !$('space-menu').classList.contains('hidden')) { paintSpaceList(); }
}

/* The spaces chosen lately, newest first, kept in this browser like the space on show. */
var RECENT_SPACES_KEY = 'yue2.recentSpaces';
function recentSpaceIds() {
  try {
    var got = JSON.parse(localStorage.getItem(RECENT_SPACES_KEY) || '[]');
    return Array.isArray(got) ? got.filter(function (id) { return typeof id === 'string'; }) : [];
  } catch (err) {
    return [];
  }
}

function rememberSpace(id) {
  var kept = recentSpaceIds().filter(function (other) { return other !== id; });
  kept.unshift(id);
  try { localStorage.setItem(RECENT_SPACES_KEY, JSON.stringify(kept.slice(0, 12))); } catch (err) { /* private mode */ }
}

/* The list under the space's name: what is typed finds a space by name; with nothing typed, the five used
   lately come first, then every space. */
function paintSpaceList() {
  var list = $('space-list');
  if (!list) { return; }
  var pin = $('space-trash-pin');
  if (!pin && list.parentNode) {
    pin = document.createElement('div');
    pin.id = 'space-trash-pin';
    pin.className = 'space-trash-pin';
    list.parentNode.insertBefore(pin, list.nextSibling);
  }
  var typed = $('space-find').value.trim().toLowerCase();
  var spaces = Array.isArray(State.spaces) ? State.spaces : [];
  var byId = {};
  spaces.forEach(function (space) { byId[space.id] = space; });
  var regular = spaces.filter(function (space) { return space.id !== 'trash'; });
  var trashSpace = byId.trash || null;
  var row = function (space) {
    var current = space.id === State.spaceId;
    var isTrash = space.id === 'trash';
    var nameHtml = isTrash
      ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONS.trash + '</svg>' + esc(space.name)
      : esc(space.name);
    return '<button type="button" class="space-row' + (current ? ' current' : '') + (isTrash ? ' space-row-trash' : '') + '" role="option" aria-selected="' +
      (current ? 'true' : 'false') + '" data-space="' + esc(space.id) + '"><span class="space-row-name">' + nameHtml +
      '</span><span class="space-row-n">' + space.takes + '</span></button>';
  };
  var html;
  var showPin = false;
  if (typed) {
    var found = regular.filter(function (space) { return space.name.toLowerCase().indexOf(typed) >= 0; });
    showPin = Boolean(trashSpace && trashSpace.name.toLowerCase().indexOf(typed) >= 0);
    html = (found.length || showPin) ? found.map(row).join('') : '<p class="space-none">' + t('No space has that in its name.') + '</p>';
  } else {
    showPin = Boolean(trashSpace);
    var recent = recentSpaceIds().filter(function (id) { return id !== 'trash'; }).map(function (id) { return byId[id]; }).filter(Boolean).slice(0, 5);
    var head = function (text) { return '<div class="space-list-head">' + text + '</div>'; };
    html = (recent.length > 1 && regular.length > 6 ? head(t('Recent')) + recent.map(row).join('') + head(t('All spaces')) : '') +
      regular.map(row).join('');
  }
  list.innerHTML = html;
  if (pin) { pin.innerHTML = showPin && trashSpace ? row(trashSpace) : ''; }
  var menu = $('space-menu') || list;
  var rows = menu.querySelectorAll('.space-row');
  var first = typed ? rows[0] : menu.querySelector('.space-row.current') || rows[0];
  if (first) { first.classList.add('hl'); }
}

function openSpaceMenu() {
  $('space-menu').classList.remove('hidden');
  $('space-pick').setAttribute('aria-expanded', 'true');
  $('space-find').value = '';
  paintSpaceList();
  $('space-find').focus();
}

function closeSpaceMenu() {
  if (!$('space-menu') || $('space-menu').classList.contains('hidden')) { return; }
  $('space-menu').classList.add('hidden');
  $('space-pick').setAttribute('aria-expanded', 'false');
}

function chooseSpace(id) {
  closeSpaceMenu();
  if (!id) { return; }
  $('space').value = id;
  showSpace(id);
}

function wireSpaceMenu() {
  var wrap = $('space-pick-wrap');
  if (!wrap || !$('space-menu')) { return; }
  $('space-pick').addEventListener('click', function () {
    if ($('space-menu').classList.contains('hidden')) { openSpaceMenu(); } else { closeSpaceMenu(); }
  });
  $('space-find').addEventListener('input', paintSpaceList);
  $('space-menu').addEventListener('click', function (event) {
    var row = event.target.closest('.space-row');
    if (row) { chooseSpace(row.dataset.space); }
  });
  // New, Rename, Import and Delete do their own work; the list closes behind them.
  wrap.querySelector('.space-menu-foot').addEventListener('click', function (event) {
    if (event.target.closest('.menu-item')) { closeSpaceMenu(); }
  });
  wrap.addEventListener('keydown', function (event) {
    if ($('space-menu').classList.contains('hidden')) { return; }
    if (event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      closeSpaceMenu();
      $('space-pick').focus();
      return;
    }
    if (event.target !== $('space-find')) { return; }
    var rows = Array.prototype.slice.call($('space-menu').querySelectorAll('.space-row'));
    var at = rows.findIndex(function (row) { return row.classList.contains('hl'); });
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault();
      if (!rows.length) { return; }
      var next = event.key === 'ArrowDown' ? Math.min(rows.length - 1, at + 1) : Math.max(0, at - 1);
      rows.forEach(function (row, i) { row.classList.toggle('hl', i === next); });
      rows[next].scrollIntoView({ block: 'nearest' });
    } else if (event.key === 'Enter') {
      event.preventDefault();
      if (at >= 0) { chooseSpace(rows[at].dataset.space); }
    }
  });
  document.addEventListener('mousedown', function (event) {
    if (!wrap.contains(event.target)) { closeSpaceMenu(); }
  });
}

function showSpace(id) {
  if (id === State.spaceId) { return; }
  State.spaceId = id;
  try { localStorage.setItem(SPACE_KEY, id); } catch (err) { /* private mode */ }
  rememberSpace(id);
  State.takes = [];
  State.listed = [];
  State.inside = null;    // and so does an open take
  State.takesRaw = '';
  State.takesTotal = 0;
  State.takeLimit = 300;
  clearPicked();          // a pick belongs to the space it was made in
  paintSpaces();
  paintTakes();
  loadTakes();
}

function loadSpaceChoice() {
  try { State.spaceId = localStorage.getItem(SPACE_KEY) || 'default'; } catch (err) { State.spaceId = 'default'; }
  rememberSpace(State.spaceId);
}

async function newSpace() {
  var name = await confirmModal({
    title: t('New space'),
    message: t('Name the new space:'),
    input: true,
    confirmText: t('Create space')
  });
  if (name === null || !name.trim()) { return; }
  try {
    var space = await api('/api/spaces', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name.trim() })
    });
    State.spaces.push(space);
    showSpace(space.id);
    await loadSpaces();
    statusLine(t('New space {name}. Takes you create now land here.', { name: space.name }), 'good');
  } catch (err) {
    statusLine(t('Could not create the space: {message}', { message: err.message }), 'bad');
  }
}

async function renameSpace() {
  var space = currentSpace();
  if (!space || space.id === 'trash') { return; }
  var name = await confirmModal({
    title: t('Rename space'),
    message: t('Rename the space:'),
    input: true,
    defaultValue: space.name,
    confirmText: t('Rename')
  });
  if (name === null || !name.trim() || name.trim() === space.name) { return; }
  try {
    await api('/api/spaces/' + space.id, {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name.trim() })
    });
    await loadSpaces();
  } catch (err) {
    statusLine(t('Could not rename the space: {message}', { message: err.message }), 'bad');
  }
}

async function deleteSpace() {
  var space = currentSpace();
  if (!space || space.id === 'default' || space.id === 'trash') { return; }
  var held = space.takes ? ' ' + tn(space.takes, 'Its {n} take moves to Trash, where you can restore it or delete it permanently.', 'Its {n} takes move to Trash, where you can restore them or delete them permanently.') : '';
  if (!await confirmModal({
    title: t('Delete space'),
    message: t('Delete the space “{name}”?{held}', { name: space.name, held: held }),
    confirmText: t('Delete'),
    danger: true
  })) { return; }
  try {
    await api('/api/spaces/' + space.id, { method: 'DELETE' });
    showSpace('default');
    await loadSpaces();
  } catch (err) {
    statusLine(t('Could not delete the space: {message}', { message: err.message }), 'bad');
  }
}

async function emptyTrash() {
  var space = State.spaces.filter(function (s) { return s.id === 'trash'; })[0];
  var count = space ? space.takes : 0;
  if (!count) { return; }
  if (!await confirmModal({
    title: t('Empty Trash'),
    message: tn(count, 'Permanently delete {n} take in Trash?\n\nIts audio, stems and artwork will be removed from disk. This cannot be undone.', 'Permanently delete {n} takes in Trash?\n\nTheir audio, stems and artwork will be removed from disk. This cannot be undone.'),
    confirmText: t('Empty Trash'),
    danger: true
  })) { return; }
  if (State.spaceId === 'trash') {
    releaseAudioIf((State.takes || []).map(function (t) { return t.id; }));
  }
  try {
    await api('/api/spaces/trash/empty', { method: 'POST' });
    clearPicked();
    await loadSpaces();
    await loadTakes();
    statusLine(t('Trash emptied.'), 'good');
  } catch (err) {
    statusLine(t('Could not empty Trash: {message}', { message: err.message }), 'bad');
  }
}

function openMoveModal(take) {
  State.moveTakeId = take.id;
  $('move-heading').textContent = t('Move “{title}” to', { title: take.title });
  $('move-name').value = '';
  $('move-status').textContent = '';
  $('move-list').innerHTML = State.spaces.filter(function (space) { return space.id !== 'trash'; }).map(function (space) {
    var here = space.id === take.space_id;
    return '<button class="ghost" data-space="' + esc(space.id) + '"' + (here ? ' disabled' : '') + '>' +
      '<span>' + esc(space.name) + '</span><span class="muted">' +
      (here ? t('here now') : tn(space.takes, '{n} take', '{n} takes')) + '</span></button>';
  }).join('');
  $('move-modal').classList.remove('hidden');
}

function closeMoveModal() {
  State.moveTakeId = null;
  $('move-modal').classList.add('hidden');
}

async function moveTake(spaceId) {
  var id = State.moveTakeId;
  if (!id) { return; }
  var moved = await api('/api/takes/' + id + '/move', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ space_id: spaceId })
  });
  closeMoveModal();
  statusLine(t('Moved to {name}.', { name: moved.name }), 'good');
  loadTakes();
  loadSpaces();
}

/* Style presets: songs name a voice, instrumentals name the lead instrument. */
var PRESETS = {
  vocal: [
    'English, warm indie rock, expressive male vocal, guitars, bass, drums, 110 BPM',
    'English, soulful jazz-pop, expressive male vocal, Rhodes, upright bass, brushed drums, 88 BPM',
    'English, synthwave, female vocal, analog pads, gated drums, 100 BPM',
    'English, acoustic ballad, intimate vocal, fingerpicked guitar, strings',
    'English, heavy rock, gritty male vocal, distorted guitars, driving drums',
    'English, modern pop, bright female vocal, punchy drums, synth bass, catchy hooks, 118 BPM',
    'English, country, warm male vocal, acoustic guitar, pedal steel, upright bass, brushed drums, 96 BPM',
    'English, hip hop, rhythmic male rap vocal, heavy 808 bass, crisp hi-hats, dark piano loop, 90 BPM',
    'English, smooth R&B, silky female vocal, electric piano, deep bass, laid-back drums, 78 BPM',
    'English, dance pop, energetic female vocal, four-on-the-floor kick, bright synths, pumping bass, 124 BPM'
  ],
  inst: [
    'cinematic, ambient, piano, strings, slow build, 70 BPM',
    'lo-fi hip hop, Rhodes, vinyl crackle, mellow drums, 85 BPM',
    'surf rock, twangy lead guitar, spring reverb, driving drums, 160 BPM',
    'synthwave, analog synth lead, arpeggios, gated drums, 110 BPM',
    'jazz trio, piano, upright bass, brushed drums, swing, 120 BPM',
    'acoustic pop, strummed acoustic guitar, piano, warm bass, light drums, 96 BPM',
    'piano ballad, grand piano, soft strings, gentle, emotional, 66 BPM',
    'rock band, electric guitars, bass guitar, punchy drums, driving, 128 BPM',
    'worship ballad, piano, ambient pads, electric guitar swells, building drums, 72 BPM',
    'country, acoustic guitar, pedal steel, fiddle, brushed drums, 104 BPM',
    'funk, slap bass, clean rhythm guitar, horn section, tight drums, 108 BPM',
    'blues, electric guitar, Hammond organ, bass, shuffle drums, 92 BPM',
    'reggae, offbeat guitar, deep bass, organ, one drop drums, 76 BPM',
    'dance, four-on-the-floor kick, synth bass, bright synth lead, 124 BPM',
    'orchestral, full orchestra, strings, brass, timpani, epic, 90 BPM'
  ]
};

/* Canned styles dropdown: 200 styles alphabetized by short name. */
var CANNED_STYLES = [
  {
    name: '80s synth-pop',
    prompt: '1980s Synth-Pop, new romantic pop, shimmering analog synth leads, punchy drum machine, pulsing sequenced bassline, glossy chorus-drenched pads, neon nostalgic mood, 118 BPM, yearning melodic male vocals'
  },
  {
    name: '90s r&b',
    prompt: '90s R&B, new jack swing, smooth synth bass, snappy programmed drums, lush keyboard pads, silky guitar licks, sleek romantic groove, 96 BPM, soulful layered female vocals with ad-libs'
  },
  {
    name: 'acid jazz',
    prompt: 'Acid Jazz, groove-driven jazz-funk, warm Hammond organ, wah-wah rhythm guitar, fat round bass, crisp breakbeat drums, tight horn stabs, cool urban swagger, 105 BPM, smooth soulful male vocals'
  },
  {
    name: 'adult contemporary',
    prompt: 'Adult Contemporary, polished soft pop, warm electric piano, clean acoustic guitar, gentle string pads, restrained drums, heartfelt romantic mood, 84 BPM, smooth sincere female vocals'
  },
  {
    name: 'afro house',
    prompt: 'Afro House, deep house with African percussion, rolling congas and shakers, warm sub-bass, hypnotic chord stabs, sunset dancefloor vibe, 120 BPM, chanted soulful vocal phrases'
  },
  {
    name: 'afro trap',
    prompt: 'Afro Trap, trap with African rhythm, log-drum bass, bright guitar plucks, rolling hi-hats, shaker percussion, sunny late-night mood, 130 BPM, autotuned melodic male vocals in French'
  },
  {
    name: 'afro-cuban jazz',
    prompt: 'Afro-Cuban Jazz, salsa fusion, energetic conga and bongo tumbao, intricate montuno piano riffs, blazing trumpet solos, tight walking upright bass, vibrant 130 BPM, rhythmic Spanish vocal improvisations'
  },
  {
    name: 'afrobeats',
    prompt: 'Afrobeats, West African dance-pop, syncopated log-drum percussion, melodic kalimba accents, warm sub-bass, buoyant infectious groove, 104 BPM, auto-tuned smooth male vocals'
  },
  {
    name: 'alt-country',
    prompt: 'Alt-Country, Americana, jangly electric guitar, weeping pedal steel, rootsy upright bass, shuffling drums, wistful dusty mood, 100 BPM, raspy heartfelt male vocals'
  },
  {
    name: 'alternative hip-hop',
    prompt: 'Alternative Hip-Hop, left-field production, off-kilter sampled loops, warm tape-saturated drums, quirky synth bass, playful experimental mood, 94 BPM, laid-back offbeat male rap vocals'
  },
  {
    name: 'alternative rock',
    prompt: '90s Alternative Rock, guitar-driven rock, crunchy distorted guitars, melodic bass, dynamic loud-quiet drums, restless moody energy, 124 BPM, earnest raw male vocals'
  },
  {
    name: 'amapiano',
    prompt: 'South African Amapiano, deep house fusion, iconic resonant log-drum basslines, airy piano keys, syncopated shaker percussion, lounge club vibe, hypnotic 113 BPM, smooth soulful Zulu vocal phrases'
  },
  {
    name: 'ambient drone',
    prompt: 'Ambient Drone, dark ambient, massive evolving synthesizer textures, subterranean sub-bass rumbles, bowed acoustic instruments, zero-tempo, meditative vast atmosphere, wordless distant female vocal chants'
  },
  {
    name: 'arena rock',
    prompt: 'Arena Rock, stadium anthem, soaring layered guitars, big gated drums, driving bass, shimmering synth pads, singalong chorus, 118 BPM, powerful soaring male vocals'
  },
  {
    name: 'bachata',
    prompt: 'Bachata, Dominican romantic guitar music, bright arpeggiated lead guitar, rounded bass, bongo and guira percussion, sensual dance mood, 130 BPM, passionate tender male vocals'
  },
  {
    name: 'baile funk',
    prompt: 'Rio Baile Funk, favela funk, syncopated tamborzão beat pattern, distorted vocal horn stabs, booming sub-bass punches, raw DIY street party chaos, high-energy 130 BPM, rhythmic Portuguese call-and-response MC chants'
  },
  {
    name: 'baroque pop',
    prompt: 'Baroque Pop, chamber pop, harpsichord runs, lush string quartet, gentle timpani, sophisticated brass flourishes, whimsical theatrical mood, 112 BPM, theatrical warm tenor vocals'
  },
  {
    name: 'bass house',
    prompt: 'Bass House, club bass music, growling mid-bass wobbles, thumping four-on-the-floor kick, snappy claps, sharp sub-drops, sweaty club energy, 126 BPM, chopped vocal shouts'
  },
  {
    name: 'bebop',
    prompt: 'Bebop, fast small-group jazz, blazing saxophone and trumpet unison lines, walking upright bass, swinging ride cymbal, angular piano comping, smoky late-night energy, 200 BPM, agile scat vocal improvisation'
  },
  {
    name: 'bedroom pop',
    prompt: 'Bedroom Pop, lo-fi indie pop, dreamy detuned guitar, soft drum machine, warm tape-saturated bass, intimate hushed production, cozy introspective mood, 92 BPM, breathy whispered female vocals'
  },
  {
    name: 'big room edm',
    prompt: 'Big Room EDM, festival main stage, massive supersaw drops, pumping sidechained kick, rising white-noise risers, huge snare builds, euphoric crowd energy, 128 BPM, anthemic processed female vocals'
  },
  {
    name: 'black metal',
    prompt: 'Second-Wave Black Metal, atmospheric raw black metal, relentless tremolo-picked minor chord guitars, icy blast-beat drums, freezing lo-fi production, misanthropic bleak mood, frantic 180 BPM, high-pitched shrieking male vocals'
  },
  {
    name: 'blues rock',
    prompt: 'Blues Rock, electric blues-rock, overdriven guitar riffs and bending solos, growling Hammond organ, thick bass, heavy shuffling drums, sweaty barroom energy, 108 BPM, gritty powerful male vocals'
  },
  {
    name: 'bolero',
    prompt: 'Bolero, Latin romantic ballad, nylon string guitar arpeggios, soft bongo and maracas, warm upright bass, gentle string swells, candlelit slow-dance mood, 72 BPM, tender velvety male vocals in Spanish'
  },
  {
    name: 'bollywood',
    prompt: 'Bollywood Pop, Hindi film music, lush sweeping strings, tabla and dholak rhythms, sitar and bansuri accents, glossy synth bass, colourful romantic mood, 110 BPM, expressive melodic female vocals'
  },
  {
    name: 'boom bap',
    prompt: '90s Boom Bap, East Coast hip-hop, dusty sampled drums, hard-hitting kick and snare, jazzy piano loop, deep upright bass sample, vinyl scratches, gritty confident mood, 92 BPM, sharp rhythmic male rap vocals'
  },
  {
    name: 'bossa nova',
    prompt: 'Bossa Nova, Brazilian jazz, classical nylon-string guitar, soft syncopated brushes on snare, upright acoustic bass, warm gentle flute, relaxing 95 BPM, intimate whispery Portuguese female vocals'
  },
  {
    name: 'breakcore',
    prompt: 'Breakcore, digital hardcore, chaotic hyper-chopped Amen breakbeats, abrupt rhythmic glitches, aggressive screeching acid bass, manic overload, blistering 200 BPM, frantic distorted vocal chops'
  },
  {
    name: 'britpop',
    prompt: 'Britpop, 90s British guitar pop, jangly bright guitars, melodic bassline, big singalong drums, chiming piano, cheeky anthemic mood, 116 BPM, nasal swaggering male vocals'
  },
  {
    name: 'bubblegum pop',
    prompt: 'Bubblegum Pop, bright teen pop, sparkling synths, bouncy programmed drums, handclaps, sugary hooks, carefree sunny mood, 120 BPM, sweet cheerful female vocals'
  },
  {
    name: 'cabaret',
    prompt: 'Cabaret, 1930s theatrical chanson, tinkling upright piano, oompah bass, brushed snare, muted trumpet, sultry smoky club mood, 96 BPM, dramatic expressive female vocals'
  },
  {
    name: 'calypso',
    prompt: 'Trinidadian Calypso, Caribbean carnival, steel pan melodies, bright acoustic guitar, hand percussion, bouncing bassline, sunny playful mood, 118 BPM, witty rhythmic male vocals'
  },
  {
    name: 'carnival samba',
    prompt: 'Rio de Janeiro Samba Enredo, carnival batucada, massive surdo bass drums, ringing agogô bells, rattling tamborims, sweeping cavaquinho chords, explosive celebratory euphoria, high-energy 140 BPM, ecstatic Portuguese group vocal chants'
  },
  {
    name: 'celtic punk',
    prompt: 'Celtic Punk, folk punk, distorted electric power chords, fast tin whistle leads, raucous fiddle, pounding drum cadence, rowdy tavern energy, 155 BPM, gravelly gang-chorus male vocals'
  },
  {
    name: 'chicago blues',
    prompt: 'Chicago Blues, electric city blues, slide guitar, wailing blues harmonica, walking bass, shuffling backbeat drums, honky barrelhouse piano, smoky juke joint mood, 96 BPM, gravelly soulful male vocals'
  },
  {
    name: 'chicago drill',
    prompt: 'Drill Rap, dark trap, sliding pitch-bent 808 glides, sinister minor-key piano loops, rapid-fire hi-hat triplets, gritty street tension, aggressive 142 BPM, cold monotone rap delivery'
  },
  {
    name: 'children\'s song',
    prompt: 'Children\'s Song, playful nursery pop, bright ukulele, xylophone and glockenspiel, bouncy bass, simple clapping drums, cheerful singalong mood, 112 BPM, warm friendly female vocals with children\'s chorus'
  },
  {
    name: 'chillout lounge',
    prompt: 'Chillout Lounge, downtempo electronica, warm ambient pads, soft fingered bass, gentle brushed beat, soft Rhodes chords, relaxed sunset mood, 90 BPM, breathy ethereal female vocals'
  },
  {
    name: 'chiptune bitpop',
    prompt: '8-Bit Chiptune, tracker video-game pop, NES square-wave melodies, noisy 4-bit white-noise percussion, rapid arpeggiator chord runs, hyperactive retro nostalgia, upbeat 152 BPM, sweet glitched-out vocoder female vocals'
  },
  {
    name: 'chopped and screwed',
    prompt: 'Chopped and Screwed, Houston slowed-down hip-hop, syrupy pitched-down samples, heavy sub-bass, skipping record-scratch edits, hazy codeine-slow mood, 64 BPM, drawled deep male rap vocals'
  },
  {
    name: 'choral sacred',
    prompt: 'Sacred Polyphony, Renaissance choral, cavernous cathedral acoustic reverb, intricate counterpoint vocal lines, solemn transcendent peace, non-metric fluid tempo, pure unadorned mixed SATB choir'
  },
  {
    name: 'christmas',
    prompt: 'Classic Christmas, festive holiday pop, sleigh bells, warm orchestral strings, jazzy piano, gentle brushed drums, upright bass, cozy joyful mood, 100 BPM, warm crooning male vocals'
  },
  {
    name: 'city pop',
    prompt: '80s Japanese City Pop, funk-pop fusion, bright brass section, crisp slap bass, shimmering electric piano, breezy groove, 118 BPM, silky melodic female vocals'
  },
  {
    name: 'classic funk',
    prompt: 'Classic Funk, 70s groove, slap bass, choppy clean rhythm guitar, tight syncopated drums, punchy horn section, clavinet stabs, infectious dancefloor groove, 104 BPM, energetic call-and-response male vocals'
  },
  {
    name: 'classic rock',
    prompt: 'Classic Rock, 70s guitar rock, crunchy riffs, bluesy lead guitar, thumping bass, hard-hitting drums, Hammond organ swells, raw live energy, 122 BPM, powerful gritty male vocals'
  },
  {
    name: 'cloud rap',
    prompt: 'Cloud Rap, ethereal hip-hop, hazy reverb-soaked synth pads, slow trap hi-hats, deep 808 bass, dreamy sampled vocal chops, woozy drifting mood, 70 BPM, mumbled melodic male rap vocals'
  },
  {
    name: 'conscious rap',
    prompt: 'Conscious Rap, lyrical hip-hop, soulful sampled keys, warm round bass, crisp dusty breakbeats, reflective urgent mood, 88 BPM, introspective articulate male rap vocals'
  },
  {
    name: 'contemporary worship',
    prompt: 'Contemporary Worship, modern church anthem, shimmering delay guitars, ambient pads, steady piano chords, building drums, soaring dynamic crescendos, uplifting reverent mood, 74 BPM, earnest powerful vocals with congregation backing'
  },
  {
    name: 'cool jazz',
    prompt: 'Cool Jazz, 1950s West Coast jazz, muted trumpet, mellow tenor saxophone, light brushed drums, gentle walking bass, understated piano, relaxed sophisticated mood, 108 BPM, smooth understated male vocals'
  },
  {
    name: 'country bluegrass',
    prompt: 'Bluegrass, traditional Appalachian folk, lightning-fast banjo rolls, acoustic flatpicked guitar, rhythmic upright slap bass, lively fiddle leads, high-tempo 145 BPM, twangy high-lonesome male vocal harmonies'
  },
  {
    name: 'crunk',
    prompt: 'Crunk, Southern hip-hop club anthem, aggressive 808 kick, booming bass, repetitive synth stabs, hard snare claps, call-and-response chants, rowdy party energy, 76 BPM, shouted hype male vocals'
  },
  {
    name: 'dancehall',
    prompt: 'Dancehall, Jamaican digital riddim, hard punchy drum machine, deep bass pulses, skanking synth stabs, sparse dubby effects, sweaty sunny dance mood, 98 BPM, rhythmic patois male toasting'
  },
  {
    name: 'dark synthpop',
    prompt: 'Dark Synthpop, coldwave, icy analog synthesizers, punchy vintage LinnDrum beats, detached pulsing bassline, moody nocturnal dance aesthetic, driving 122 BPM, aloof melancholic female vocals'
  },
  {
    name: 'dark trap',
    prompt: 'Dark Trap, horror-tinged trap, ominous minor-key piano, distorted 808 bass, sparse hi-hats, eerie reverb stabs, menacing mood, 140 BPM, low menacing male rap vocals'
  },
  {
    name: 'death metal',
    prompt: 'Death Metal, brutal technical metal, down-tuned chugging riffs, rapid double-bass drums, blast beats, tremolo-picked guitar runs, dark crushing mood, 190 BPM, deep guttural growled male vocals'
  },
  {
    name: 'deathcore',
    prompt: 'Modern Deathcore, extreme metal, downtuned eight-string guitar chugs, massive drop-tune breakdowns, thunderous double-kick bass drums, terrifying oppressive heaviness, brutal 130 BPM, pig-squeal gutturals and demonic screams'
  },
  {
    name: 'deep house',
    prompt: 'Deep House, warm club music, soft Rhodes chords, round sub-bass, crisp hi-hats, steady four-on-the-floor kick, late-night smooth groove, 122 BPM, soulful airy female vocals'
  },
  {
    name: 'delta blues',
    prompt: 'Pre-War Delta Blues, country blues, slide resonator guitar in open tuning, rhythmic foot-stomping percussion, warm raw vinyl hiss, lonesome porch atmosphere, unhurried 80 BPM, raspy gravelly male holler'
  },
  {
    name: 'desert blues',
    prompt: 'Saharan Desert Blues, Tishoumaren, hypnotic interlocking electric guitar grooves, clapping rhythm, hand-percussion calabash, expansive barren landscape feel, meditative 108 BPM, soulful call-and-response Tuareg male vocals'
  },
  {
    name: 'desert rock',
    prompt: 'Desert Rock, stoner rock, fuzz-heavy drop-tuned guitar riffs, hypnotic groove, thunderous loose drumming, dry psychedelic atmosphere, 95 BPM, howling bluesy male vocals'
  },
  {
    name: 'disco funk',
    prompt: 'Nu-Disco, 70s funk revival, bouncy energetic slap bassline, chic rhythm guitar chops, lush string sweeps, soaring brass stabs, four-on-the-floor 122 BPM, vibrant falsetto male vocals'
  },
  {
    name: 'doo-wop',
    prompt: '1950s Doo-Wop, vocal group harmony, gentle triplet piano, soft upright bass, light brushed drums, finger snaps, wistful malt-shop romance, 76 BPM, tight smooth male vocal harmonies with falsetto lead'
  },
  {
    name: 'downtempo illbient',
    prompt: '90s Illbient, Brooklyn dark dub, sluggish vinyl-dusted hip-hop beat, heavily modulated sub-bass rumble, eerie turntable scratches, smoky industrial loft tension, gritty 78 BPM, murmuring spoken-word male voice'
  },
  {
    name: 'dreampop',
    prompt: 'Dream Pop, ethereal wave, lush chorus-soaked guitars, wash of analog synthesizer pads, delicate muted drum machine, hazy romantic daydream mood, slow-drifting 88 BPM, whispery reverb-drenched female vocals'
  },
  {
    name: 'drum and bass',
    prompt: 'Liquid Drum and Bass, jungle, fast rolling breakbeats at 174 BPM, deep sub-bass reese, ambient lush pads, soul-sampled piano chords, smooth soulful female vocals'
  },
  {
    name: 'dubstep',
    prompt: '2010s Brostep, heavy dubstep, aggressive screeching wavetable growl bass, punchy snare on the third beat, massive sub-bass drops, intense robotic violence, half-time 140 BPM, hype vocal riser shouts'
  },
  {
    name: 'electro house',
    prompt: 'Electro House, big-room club banger, buzzing detuned saw leads, distorted pumping bass, rolling kick, white-noise sweeps, peak-time energy, 128 BPM, processed hype vocal chants'
  },
  {
    name: 'electro swing',
    prompt: 'Electro Swing, vintage big band dance, 1930s swing clarinet and brass samples, driving 128 BPM house kick drum, bouncy sub-bassline, theatrical speakeasy energy, jazzy energetic female vocals'
  },
  {
    name: 'electropop',
    prompt: 'Electropop, glossy modern pop, bright synth hooks, punchy electronic drums, pulsing sub-bass, shimmering pads, euphoric glittering mood, 116 BPM, sleek airy female vocals'
  },
  {
    name: 'eurobeat',
    prompt: '90s Eurobeat, high-speed electronic dance, aggressive brass synth leads, unrelenting four-on-the-floor kick, dramatic key shifts, adrenaline-fueled racing mood, 158 BPM, operatic soaring male vocals'
  },
  {
    name: 'fado',
    prompt: 'Portuguese Fado, melancholic urban folk, Portuguese guitar arpeggios, gentle classical guitar, soft double bass, sorrowful saudade mood, 64 BPM, deeply expressive female vocals'
  },
  {
    name: 'festival trap',
    prompt: 'Festival Trap, EDM-trap hybrid, huge distorted 808 drops, rising snare rolls, brass stabs, aggressive crowd-jumping energy, 150 BPM, shouted hype male vocal chants'
  },
  {
    name: 'flamenco nuevo',
    prompt: 'Nuevo Flamenco, Spanish guitar fusion, rapid rasgueado nylon-guitar, cajón percussive rhythm, hand claps, emotional acoustic bass, fiery 110 BPM, raspy impassioned cante jondo vocals'
  },
  {
    name: 'flamenco trap',
    prompt: 'Spanish Flamenco Trap, urbano fusion, rapid nylon-string guitar rasgueado, snappy 808 sub-bass, stuttering hi-hat rolls, palmas handclaps, seductive dark swagger, 130 BPM, autotuned passionate Melisma vocals'
  },
  {
    name: 'folk singer-songwriter',
    prompt: 'Folk Singer-Songwriter, intimate acoustic folk, fingerpicked acoustic guitar, soft harmonica, warm upright bass, light brushed percussion, honest storytelling mood, 90 BPM, gentle earnest male vocals'
  },
  {
    name: 'forro',
    prompt: 'Brazilian Forro, Northeastern dance music, lively accordion, zabumba bass drum, bright triangle, rhythmic acoustic guitar, festive sunny mood, 132 BPM, joyful sing-along male vocals in Portuguese'
  },
  {
    name: 'french chanson',
    prompt: 'Classic 1950s French Chanson, Paris cabaret, romantic musette accordion sweeps, walking acoustic upright bass, brush-snare waltz timing, nostalgic bohemian street cafe vibe, sentimental 84 BPM, expressive dramatic French female vocals'
  },
  {
    name: 'french house',
    prompt: 'French House, filter disco, side-chained vinyl sample loops, funky slap bassline, 909 four-on-the-floor kick, euphoric club energy, 126 BPM, pitched-down soulful vocal chops'
  },
  {
    name: 'future bass',
    prompt: 'Future Bass, emotional festival EDM, wide detuned supersaw chords, pitched vocal chops, bouncing sidechained drums, heavy sub drops, bittersweet euphoric mood, 150 BPM, airy pitched female vocals'
  },
  {
    name: 'future garage',
    prompt: 'Future Garage, atmospheric UK bass, syncopated skippy percussion, heavy reese bass swells, rain ambience, melancholic vinyl warmth, 134 BPM, chopped pitched-up R&B female vocal fragments'
  },
  {
    name: 'g-funk',
    prompt: '90s West Coast G-Funk, hip-hop, high-pitched Portamento sine synth leads, deep rolling Moog bassline, classic Parliament-style groove, laid-back sunny atmosphere, 92 BPM, smooth relaxed male rap flow'
  },
  {
    name: 'gangsta rap',
    prompt: 'Gangsta Rap, hard-hitting drum machine, menacing synth bass, sampled funk guitar, sirens, gritty street mood, 94 BPM, aggressive gruff male rap vocals'
  },
  {
    name: 'garage rock',
    prompt: 'Garage Rock, raw lo-fi rock and roll, fuzzy overdriven guitars, simple pounding drums, buzzing bass, jangly organ, rowdy basement energy, 150 BPM, snarling shouted male vocals'
  },
  {
    name: 'glam rock',
    prompt: '70s Glam Rock, glitter rock, stomp-stomp-clap drum groove, fuzz-laden crunchy electric guitar riffs, theatrical piano flourishes, flamboyant stadium energy, stomping 116 BPM, theatrical high-register male vocals'
  },
  {
    name: 'glitch hop',
    prompt: '2010s Glitch Hop, neuro-funk, squelchy neuro-bass stabs, swing-quantized heavy boombap beat, vinyl scratching, razor-sharp digital chops, swaggering funk groove, bouncing 108 BPM, robotic processed hip-hop hype vocals'
  },
  {
    name: 'goa trance',
    prompt: '90s Oldschool Goa Trance, psychedelic dance, spiraling 303 acid lines, hypnotic layered sitar synth arpeggios, punchy four-on-the-floor kick, mystical cosmic momentum, relentless 145 BPM, pitched transcendental vocal samples'
  },
  {
    name: 'gospel choir',
    prompt: 'Gospel Choir, uplifting black gospel, thundering Hammond organ, rolling piano, handclap backbeat, tambourine, full choir harmonies, joyful testifying mood, 96 BPM, powerful soulful lead vocals with call-and-response choir'
  },
  {
    name: 'gqom',
    prompt: 'South African Gqom, dark minimal club, menacing repetitive sub-bass thuds, syncopated dry tribal percussion, ominous synth stabs, raw basement rave tension, raw 127 BPM, sporadic echoing male chant shouts'
  },
  {
    name: 'grime',
    prompt: 'UK Grime, London MC music, cold square-wave synths, sparse stuttering drums, heavy sub-bass, dark militant energy, 140 BPM, fast aggressive British male rap vocals'
  },
  {
    name: 'grunge',
    prompt: 'Grunge, 90s alternative rock, sludgy heavy-gain electric guitars, dynamic quiet-loud transitions, raw room drums, gritty aggressive mood, 110 BPM, raspy passionate male vocals'
  },
  {
    name: 'gypsy jazz',
    prompt: '1930s Gypsy Jazz, jazz manouche, blistering acoustic Selmer guitar arpeggios, steady la pompe rhythm guitar, violin lead, swinging upbeat acoustic swing, 200 BPM, spirited male vocal scats'
  },
  {
    name: 'hair metal',
    prompt: '80s Hair Metal, glam rock, shredding lead guitar solos, chunky palm-muted riffs, pounding gated drums, shiny keyboards, party anthem mood, 128 BPM, high-pitched screaming male vocals with gang chorus'
  },
  {
    name: 'hard rock',
    prompt: 'Hard Rock, heavy riff-driven rock, thick distorted guitar riffs, wailing guitar solos, punchy bass, powerful backbeat drums, swaggering aggressive mood, 130 BPM, raspy high-energy male vocals'
  },
  {
    name: 'hardstyle',
    prompt: 'Hardstyle, hard dance, distorted reverse bass kick, euphoric supersaw synth melodies, dramatic build-ups and risers, intense festival energy, 150 BPM, pitched energetic hype-man vocals'
  },
  {
    name: 'heavy metal',
    prompt: 'Classic Heavy Metal, galloping twin guitar riffs, harmonised lead solos, thundering bass, fast double-kick drums, epic dark mood, 144 BPM, soaring powerful male vocals'
  },
  {
    name: 'highlife',
    prompt: 'West African Highlife, palm-wine guitar, bright interlocking guitar lines, bubbling bass, horn section, shuffling hand percussion, joyful festive mood, 112 BPM, smooth warm male vocals with chorus'
  },
  {
    name: 'hip-hop soul',
    prompt: 'Hip-Hop Soul, gritty hip-hop drums with R&B, smooth sampled soul loop, warm bass, vinyl crackle, sultry street-romance mood, 92 BPM, soulful female vocals with a guest male rap verse'
  },
  {
    name: 'honky-tonk',
    prompt: 'Classic 50s Honky-Tonk, traditional country, weeping pedal steel guitar, twangy Fender Telecaster leads, bouncing two-step upright bass, smoky Texas dancehall swing, lively 126 BPM, nasal sorrowful male vocal drawl'
  },
  {
    name: 'house',
    prompt: 'Classic House, Chicago four-on-the-floor, driving kick drum, offbeat open hi-hats, piano stabs, rolling bassline, handclaps, euphoric dancefloor mood, 124 BPM, uplifting soulful female vocals'
  },
  {
    name: 'hyperpop',
    prompt: 'Hyperpop, glitch pop, distorted 808 bass, metallic synth leads, erratic pitch-shifted vocal chops, manic energy, 160 BPM, autotuned sugary female vocals'
  },
  {
    name: 'indie folk',
    prompt: 'Indie Folk, warm acoustic folk, fingerpicked guitar, soft banjo, gentle upright bass, stomping kick drum, layered group harmonies, wistful woodland mood, 96 BPM, hushed tender male vocals'
  },
  {
    name: 'indie pop',
    prompt: 'Indie Pop, bright jangly guitars, buoyant bass, light danceable drums, glockenspiel and synth accents, breezy charming mood, 120 BPM, sweet quirky female vocals'
  },
  {
    name: 'indie rock',
    prompt: 'Indie Rock, 2000s guitar rock, angular overdriven guitars, driving bassline, tight punchy drums, reverberant chorus, urgent youthful mood, 138 BPM, cool detached male vocals'
  },
  {
    name: 'indie sleaze',
    prompt: '2000s Electroclash, indie dance-punk, raw distorted bass synthesizer, blown-out four-on-the-floor acoustic drums, scratchy garage rock guitar riff, messy sweaty club hedonism, rowdy 128 BPM, bratty detached female vocals'
  },
  {
    name: 'industrial metal',
    prompt: 'Industrial Metal, cyber-metal, down-tuned mechanical guitar riffs, distorted electronic beats, pounding factory percussion, dark hostile atmosphere, 135 BPM, harsh processed male vocals'
  },
  {
    name: 'irish folk',
    prompt: 'Irish Folk, traditional pub session, lively fiddle, tin whistle, bodhran frame drum, strummed acoustic guitar, accordion, spirited foot-stomping mood, 120 BPM, hearty rousing male vocals'
  },
  {
    name: 'italo disco',
    prompt: '80s Italo Disco, Euro disco, spacey synthesizer arpeggios, punchy LinnDrum patterns, melodic electric bass pulse, romantic campy electronic groove, 124 BPM, heavily accented passionate male vocals'
  },
  {
    name: 'j-pop',
    prompt: 'J-Pop, Japanese pop, bright layered synths, upbeat bouncy drums, funky bass, crisp electric guitar, catchy hooks, sparkling optimistic mood, 128 BPM, high clear female vocals in Japanese'
  },
  {
    name: 'jazz rap',
    prompt: 'Jazz Rap, hip-hop over live jazz, muted trumpet sample, walking upright bass, dusty swung drums, vibraphone, smooth cerebral mood, 90 BPM, relaxed fluent male rap vocals'
  },
  {
    name: 'jump blues',
    prompt: 'Jump Blues, 1940s swing-blues, honking tenor saxophone, boogie-woogie piano, walking upright bass, swinging shuffle drums, lively dancehall mood, 148 BPM, shouting playful male vocals'
  },
  {
    name: 'jungle',
    prompt: 'Jungle, 90s UK breakbeat, chopped Amen break, deep rolling sub-bass, ragga sirens, atmospheric pads, dark rave energy, 165 BPM, ragga MC chants'
  },
  {
    name: 'k-pop boy band',
    prompt: 'K-Pop Boy Band, polished Korean pop, hard-hitting trap beat, glossy synth hooks, deep bass drops, dramatic pre-chorus build, high-energy choreographed mood, 125 BPM, layered male vocals alternating melodic singing and rap'
  },
  {
    name: 'k-pop girl group',
    prompt: 'Modern K-Pop, dance-pop, bubblegum EDM, punchy 808 bass, brass stabs, clean synth arpeggios, dynamic beat switches, hyper-energetic 128 BPM, bright crisp female vocals and tight syncopated rap delivery'
  },
  {
    name: 'kawaii future bass',
    prompt: 'Kawaii Future Bass, anime pop EDM, bright detuned supersaws, bubbly water-drop synth effects, bouncy syncopated kicks, cheerful high-energy mood, 150 BPM, high-pitched cute female vocals'
  },
  {
    name: 'klezmer',
    prompt: 'Klezmer, Eastern European Jewish folk, soulful clarinet runs, lively fiddle, accordion, tuba oompah bass, bouncing frame drum, wedding celebration mood, 130 BPM, joyful chanting male vocals'
  },
  {
    name: 'krautrock',
    prompt: '70s Krautrock, kosmische musik, continuous hypnotic motorik 4/4 drum pulse, swirling modular synthesizer loops, repetitive minimal bassline, driving experimental groove, trance-inducing 124 BPM, detached monotone German male vocals'
  },
  {
    name: 'latin jazz',
    prompt: 'Latin Jazz, Afro-Cuban jazz groove, congas and timbales, virtuosic piano montuno, muted trumpet, walking upright bass, smoky nightclub mood, 120 BPM, smooth scatting male vocals'
  },
  {
    name: 'latin pop',
    prompt: 'Latin Pop, glossy modern pop with Latin rhythm, nylon string guitar, dembow-tinged drums, warm synth bass, bright brass hits, sunny romantic mood, 100 BPM, sensual melodic male vocals in Spanish'
  },
  {
    name: 'latin trap',
    prompt: 'Latin Trap, Spanish-language trap, rolling 808 bass, skittering hi-hats, dark minor-key synth bells, atmospheric pads, moody street swagger, 140 BPM, autotuned melodic male vocals in Spanish'
  },
  {
    name: 'liquid drum and bass',
    prompt: 'Liquid Drum and Bass, smooth melodic dnb, rolling breakbeats, warm deep sub-bass, lush Rhodes and string pads, uplifting soulful mood, 174 BPM, silky emotive female vocals'
  },
  {
    name: 'lo-fi hip-hop',
    prompt: 'Lo-Fi Hip Hop, chillhop, dusty tape-wobbly Rhodes chords, muted vinyl-crackle boombap drums, warm hollow bass, mellow nostalgic study vibe, 82 BPM, soft melancholic spoken-word male samples'
  },
  {
    name: 'lullaby',
    prompt: 'Lullaby, gentle bedtime song, soft music box, light fingerpicked acoustic guitar, warm harp, whisper-quiet strings, peaceful sleepy mood, 60 BPM, soft soothing female vocals'
  },
  {
    name: 'mariachi',
    prompt: 'Mexican Mariachi, traditional ranchera, bright trumpets, sweeping violins, vihuela and guitarron rhythm, proud romantic mood, 108 BPM, powerful dramatic male vocals in Spanish'
  },
  {
    name: 'math rock',
    prompt: 'Math Rock, progressive indie rock, clean twangy dual guitars, metric modulation and complex 7/8 time signatures, tight dynamic drumming, bright playful mood, 138 BPM, clean earnest male vocals'
  },
  {
    name: 'melodic dubstep',
    prompt: 'Melodic Dubstep, emotive half-time bass music, soaring piano and strings, crisp heavy snare, warm wobbling bass, cinematic drop, 150 BPM, soaring emotional female vocals'
  },
  {
    name: 'melodic rap',
    prompt: 'Melodic Rap, sung-rap hybrid, emotive guitar loop, soft 808 bass, rolling hi-hats, lonely late-night mood, 138 BPM, autotuned sing-rap male vocals'
  },
  {
    name: 'melodic techno',
    prompt: 'Melodic Techno, emotive driving techno, arpeggiated synth sequences, deep rolling bassline, crisp hypnotic drums, wide cinematic pads, nocturnal euphoric mood, 124 BPM, ethereal wordless female vocals'
  },
  {
    name: 'melodic trap',
    prompt: 'Melodic Trap, emotional trap, shimmering guitar and bell melodies, deep 808 bass, rolling hi-hats, sad late-night mood, 142 BPM, autotuned melodic male vocals'
  },
  {
    name: 'merengue',
    prompt: 'Dominican Merengue, fast Caribbean dance, tambora and guira percussion, blaring saxophones, accordion runs, bouncing bass, festive party mood, 150 BPM, energetic call-and-response male vocals in Spanish'
  },
  {
    name: 'metalcore',
    prompt: 'Metalcore, heavy melodic hardcore, down-tuned chugging breakdowns, melodic twin guitar leads, double-kick drums, dark intense mood, 150 BPM, alternating screamed and soaring clean male vocals'
  },
  {
    name: 'miami bass',
    prompt: 'Miami Bass, booty-bass party music, booming 808 kick, electro synth stabs, rapid handclaps, car-stereo energy, 130 BPM, shouted playful male and female chants'
  },
  {
    name: 'mid-tempo bass',
    prompt: 'Cyberpunk Midtempo Bass, dark synthwave, crunchy distorted saw bass stabs, industrial clockwork percussion, aggressive cybernetic drive, brooding sci-fi mood, 105 BPM, processed vocoderized male whispering'
  },
  {
    name: 'midwest emo',
    prompt: 'Midwest Emo, math rock, intricate clean guitar tapping, odd-time signatures, dynamic build-ups, raw emotional energy, 140 BPM, strained confessional male vocals'
  },
  {
    name: 'modern country',
    prompt: 'Modern Country Pop, radio-ready Nashville, bright acoustic strumming, slick electric guitar, programmed drums, stomp-clap groove, feel-good truck-bed mood, 98 BPM, relaxed warm male vocals'
  },
  {
    name: 'moombahton',
    prompt: 'Moombahton, slowed-down dance, Dutch-house synths with dembow drums, heavy bass, tropical percussion, sweaty summer club mood, 108 BPM, sensual Spanish-language male vocals'
  },
  {
    name: 'motown soul',
    prompt: 'Motown, 60s classic soul, melodic walking bassline, tambourine backbeat, vibrant horn section, clean rhythm guitar chops, uplifting 120 BPM, powerful gospel-infused female vocals'
  },
  {
    name: 'musical theatre',
    prompt: 'Broadway Musical Theatre, show tune, grand piano, full pit orchestra, sweeping strings, bright brass, dramatic key changes, show-stopping emotional mood, 104 BPM, big expressive belted female vocals'
  },
  {
    name: 'neo-soul',
    prompt: 'Neo-Soul, 90s organic R&B, warm Rhodes chords, deep rounded bass, loose behind-the-beat drums, jazzy guitar licks, intimate groove, 84 BPM, smooth melismatic female vocals'
  },
  {
    name: 'neoclassical piano',
    prompt: 'Neoclassical Piano, modern minimalist classical, intimate solo grand piano, slow-building string quartet, soft felt hammers, reflective cinematic mood, 68 BPM, soft wordless female vocalise'
  },
  {
    name: 'neofolk',
    prompt: 'Neofolk, dark folk, acoustic fingerpicked twelve-string guitar, militaristic snare marches, mournful cello, atmospheric field recordings, solemn 90 BPM, deep ritualistic baritone vocals'
  },
  {
    name: 'new age',
    prompt: 'New Age, meditative ambient, flowing synthesizer pads, soft harp, gentle flutes, crystal bowl chimes, nature textures, serene spiritual mood, 60 BPM, gentle wordless choir vocals'
  },
  {
    name: 'new wave',
    prompt: 'New Wave, late 70s art-pop, angular jangly guitar, driving synth riffs, tight dance drums, melodic bass, quirky cool mood, 134 BPM, deadpan stylish male vocals'
  },
  {
    name: 'norteno',
    prompt: 'Norteno, northern Mexican folk, bright button accordion, bajo sexto rhythm, tuba bass, polka-driven drums, rustic cantina mood, 118 BPM, heartfelt nasal male vocals in Spanish'
  },
  {
    name: 'nu-disco',
    prompt: 'Nu-Disco, modern disco revival, funky slap bass, shimmering rhythm guitar, lush strings, four-on-the-floor kick, glittering sunset mood, 118 BPM, silky falsetto male vocals'
  },
  {
    name: 'nu-metal',
    prompt: 'Nu-Metal, 2000s downtuned groove metal, heavy syncopated riffs, rapped verses, turntable scratches, thumping bass, aggressive angsty mood, 98 BPM, alternating rapped and screamed male vocals'
  },
  {
    name: 'old school rap',
    prompt: '1980s Old School Rap, early hip-hop, boxy 808 drum machine, electro funk bass, turntable scratching, handclaps, block party energy, 100 BPM, boastful rhythmic male rap vocals in call-and-response'
  },
  {
    name: 'orchestral pop',
    prompt: 'Orchestral Pop, cinematic chamber pop, sweeping strings, grand piano, french horn swells, soft timpani, gentle acoustic guitar, bittersweet uplifting mood, 76 BPM, rich emotional female vocals'
  },
  {
    name: 'outlaw country',
    prompt: 'Outlaw Country, 70s rebel Nashville, twangy telecaster, weeping pedal steel, walking bass, boom-chick snare, rugged rambling mood, 112 BPM, deep weathered male vocals'
  },
  {
    name: 'phonk',
    prompt: 'Drift Phonk, Memphis rap revival, heavily distorted cowbell melody, chopped 808 sub-bass slides, lo-fi drum machine patterns, aggressive dark energy, 140 BPM, pitched-down gritty rap samples'
  },
  {
    name: 'piano ballad pop',
    prompt: 'Piano Ballad Pop, emotional power pop ballad, expressive grand piano, swelling strings, soft kick and brushes, building dynamic climax, heartfelt tearful mood, 70 BPM, soaring emotional female vocals'
  },
  {
    name: 'pop punk',
    prompt: 'Pop Punk, fast melodic punk, palm-muted power chords, bright guitar leads, driving bass, energetic snare-heavy drums, youthful restless energy, 168 BPM, catchy nasal male vocals with gang backing'
  },
  {
    name: 'pop rap',
    prompt: 'Pop Rap, radio hip-hop, catchy piano riff, bouncy 808 bass, crisp claps, glossy feel-good mood, 100 BPM, charismatic male rap verses with a sung female hook'
  },
  {
    name: 'pop rock',
    prompt: 'Pop Rock, radio-friendly guitar pop, bright strummed guitars, punchy drums, melodic bass, tasteful synth layers, catchy singalong hooks, upbeat feel-good mood, 122 BPM, clear energetic male vocals'
  },
  {
    name: 'post-punk',
    prompt: 'Post-Punk, darkwave, chorus-drenched jangly guitar, prominent driving bassline, motorik drum machine, moody gothic aesthetic, 130 BPM, deadpan baritone male vocals'
  },
  {
    name: 'post-rock',
    prompt: 'Post-Rock, cinematic crescendo rock, ambient volume-swell guitars, shimmering tremolo melodies, gradual slow-burn build-up to thunderous drum explosion, cathartic 90 BPM, wordless ethereal vocal textures'
  },
  {
    name: 'power ballad',
    prompt: '80s Power Ballad, big emotional rock ballad, clean arpeggiated guitar into soaring overdriven solo, lush synth strings, slow thundering drums, dramatic build, 68 BPM, powerful passionate high male vocals'
  },
  {
    name: 'power metal',
    prompt: 'European Power Metal, speed metal, blistering twin-guitar harmonized leads, galloping double-kick drum assault, triumphant orchestral symphonic pads, heroic fantasy atmosphere, epic 165 BPM, soaring operatic wide-vibrato male tenor'
  },
  {
    name: 'progressive house',
    prompt: 'Progressive House, melodic club epic, pulsing arpeggios, evolving layered pads, warm rolling bassline, steady four-on-the-floor kick, slow euphoric build, 126 BPM, emotive airy male vocals'
  },
  {
    name: 'progressive metal',
    prompt: 'Progressive Metal, technical odd-meter metal, intricate downtuned riffs, shifting time signatures, virtuosic guitar solos, double-kick drum patterns, atmospheric keyboards, epic cerebral mood, 132 BPM, dynamic clean-to-harsh male vocals'
  },
  {
    name: 'progressive rock',
    prompt: 'Progressive Rock, 70s symphonic art rock, sprawling Mellotron, analog synth solos, intricate bass runs, complex odd-meter drums, clean electric guitar, epic cerebral mood, 112 BPM, high ethereal male vocals'
  },
  {
    name: 'psychedelic rock',
    prompt: 'Psychedelic Rock, 60s acid rock, swirling phaser guitars, fuzz bass, hypnotic drums, wobbly organ, sitar drones, trippy kaleidoscopic mood, 118 BPM, dreamy reverb-soaked male vocals'
  },
  {
    name: 'psychobilly',
    prompt: 'Psychobilly, horror punk rockabilly, furious slap acoustic upright bass, twangy overdriven Gretsch guitar, frantic surf drum rhythms, campy sinister energy, 175 BPM, snarling theatrical male vocals'
  },
  {
    name: 'psytrance',
    prompt: 'Full-On Psytrance, psy-electronic, rolling 16th-note rolling bassline, laser-like squelch synth leads, galloping kick drum, hypnotic psychedelic momentum, relentless 142 BPM, trippy robotic voice samples'
  },
  {
    name: 'punk rock',
    prompt: 'Punk Rock, fast raw punk, buzzsaw power chords, simple pounding drums, thudding bass, rebellious snarling energy, 184 BPM, shouted defiant male vocals with gang backing'
  },
  {
    name: 'rage rap',
    prompt: 'Rage Rap, hyper-aggressive trap, blown-out distorted synth leads, hard-clipped 808s, rapid hi-hats, chaotic mosh-pit energy, 150 BPM, shouted ad-lib-heavy male vocals'
  },
  {
    name: 'reggae dub',
    prompt: 'Dub Reggae, roots reggae, heavy syncopated sub-bass, rimshot snare drenched in spring reverb, tape-echo guitar skank, spacious psychedelic mix, 75 BPM, meditative chanted male vocals'
  },
  {
    name: 'reggaeton',
    prompt: 'Neo-Reggaeton, perreo, heavy Dembow drum rhythm, booming 808 sub kick, synthetic steel-drum synth hooks, sensual club atmosphere, infectious dance groove, 94 BPM, melodic autotuned Spanish male vocals'
  },
  {
    name: 'rock and roll',
    prompt: '1950s Rock and Roll, early rock, twangy hollow-body guitar, rolling boogie piano, slap upright bass, lively backbeat drums, honking saxophone, jukebox dance mood, 160 BPM, energetic youthful male vocals'
  },
  {
    name: 'rockabilly',
    prompt: 'Rockabilly, 50s Memphis rock, slapback-echo electric guitar, slap upright bass, snappy snare drums, hiccuping energy, greaser dancehall mood, 150 BPM, playful twangy male vocals'
  },
  {
    name: 'roots reggae',
    prompt: 'Roots Reggae, 70s Jamaican reggae, deep melodic bass, one drop drums, offbeat rhythm guitar skank, warm organ bubble, mellow spiritual mood, 72 BPM, soulful male vocals with harmonies'
  },
  {
    name: 'salsa',
    prompt: 'Salsa, New York Latin dance, driving congas and timbales, bright trumpets and trombones, piano montuno, rolling bass tumbao, hot dancefloor mood, 180 BPM, powerful call-and-response male vocals in Spanish'
  },
  {
    name: 'sea shanty',
    prompt: '19th Century Sea Shanty, maritime folk, wooden deck foot-stomping, rhythmic rigging-rope pulls, lone accordion drones, raw nautical camaraderie, buoyant marching 100 BPM, booming baritone lead with rowdy call-and-response pirate gang chorus'
  },
  {
    name: 'shoegaze',
    prompt: 'Shoegaze, dream pop, wall of fuzzy distorted guitars, heavy reverb and delay, wash of white noise, buried drums, ethereal 100 BPM, soft whispering female vocals'
  },
  {
    name: 'ska punk',
    prompt: '90s Ska Punk, skate punk, fast upstroke guitar skanks, punchy trumpet and trombone horn lines, galloping walking bassline, high-speed energetic drums, rowdy 165 BPM, raspy upbeat male vocals'
  },
  {
    name: 'smooth jazz',
    prompt: 'Smooth Jazz, 80s radio fusion, silky soprano saxophone, polished electric piano, mellow fretless bass, light programmed groove, lush sunset mood, 92 BPM, warm breathy female vocals'
  },
  {
    name: 'soca',
    prompt: 'Soca, Caribbean carnival dance, fast synthesized drums, bouncing electric bass, bright horn riffs, steel pan accents, jubilant fete mood, 128 BPM, energetic call-to-dance male vocals'
  },
  {
    name: 'soft rock',
    prompt: 'Soft Rock, 70s California easy listening, mellow acoustic guitar, warm Rhodes, soft rounded bass, gentle laid-back drums, silky harmonies, nostalgic sunny mood, 94 BPM, smooth gentle male vocals'
  },
  {
    name: 'southern hip-hop',
    prompt: 'Southern Hip-Hop, Atlanta club rap, slow rolling 808 bass, snapping snares, eerie synth keys, laid-back swagger, 76 BPM, drawling melodic male rap vocals'
  },
  {
    name: 'southern rock',
    prompt: 'Southern Rock, 70s boogie rock, twin lead guitars, slide guitar, honky-tonk piano, shuffling drums, thick bass, sweet-tea sunset mood, 118 BPM, raspy soulful male vocals'
  },
  {
    name: 'speed garage',
    prompt: 'Late 90s UK Speed Garage, 4x4 bassline, warped time-stretched vocal chops, heavy bouncing 808 sub-bass glides, swinging snare rolls, euphoric underground pirate radio energy, driving 136 BPM, soulful pitched-up female vocal loops'
  },
  {
    name: 'stoner doom',
    prompt: 'Stoner Doom Metal, sludge, massive wall of fuzz-drenched drop-F guitars, agonizingly slow groove, cavernous room reverb drums, hypnotic monolithic weight, 55 BPM, raw bellowing male vocals'
  },
  {
    name: 'surf rock',
    prompt: '60s Surf Rock, instrumental rock, Fender Jaguar spring-reverb drippy guitars, fast tremolo picking, energetic rolling tom-tom drums, sun-drenched retro beach vibe, 148 BPM, sporadic wild male vocal shouts'
  },
  {
    name: 'symphonic metal',
    prompt: 'Symphonic Metal, orchestral power metal, crushing palm-muted guitars, full orchestra and choir, fast double-kick drums, dramatic string runs, epic gothic mood, 140 BPM, soaring operatic female vocals'
  },
  {
    name: 'synthwave',
    prompt: 'Synthwave, 80s retrowave, analog synthesizers, punchy gated reverb snare, driving arpeggiated bassline, nostalgic atmosphere, 115 BPM, smooth emotive male vocals'
  },
  {
    name: 'tango nuevo',
    prompt: 'Tango Nuevo, contemporary Argentine tango, expressive bandoneon runs, dramatic piano accents, virtuosic violin solos, romantic tension, syncopated 120 BPM, rich passionate baritone vocals'
  },
  {
    name: 'techno',
    prompt: 'Techno, Detroit-inspired club techno, relentless pounding kick, metallic hi-hats, hypnotic acid sequences, dark industrial atmosphere, warehouse mood, 132 BPM, sparse processed spoken male vocal samples'
  },
  {
    name: 'trance',
    prompt: 'Uplifting Trance, euphoric club anthem, soaring supersaw leads, rolling offbeat bassline, driving four-on-the-floor kick, building snare rolls, emotional breakdown, 138 BPM, ethereal soaring female vocals'
  },
  {
    name: 'trap',
    prompt: 'Trap, modern hip-hop, rapid rolling hi-hats, booming 808 bass, sharp snares, dark synth melodies, bell accents, menacing confident mood, 140 BPM, autotuned melodic male rap vocals'
  },
  {
    name: 'trap metal',
    prompt: 'Trap Metal, aggressive trap, distorted metal guitar riffs, hard 808 bass, double-time hi-hats, mosh-pit energy, 145 BPM, screamed and shouted male vocals'
  },
  {
    name: 'trap soul',
    prompt: 'Trap Soul, moody R&B-trap, lush Rhodes chords, slow 808 bass, sparse crisp hi-hats, dim late-night mood, 66 BPM, silky autotuned melodic male vocals'
  },
  {
    name: 'trip-hop',
    prompt: 'Trip-Hop, downtempo, dusty vinyl-sampled breakbeats, deep sub-bass, moody upright piano, cinematic noir strings, hazy 85 BPM, sultry breathy female vocals'
  },
  {
    name: 'tropical house',
    prompt: 'Tropical House, sunny chill dance, marimba plucks, steel drum synth, warm deep bass, soft four-on-the-floor kick, breezy beach mood, 100 BPM, light airy female vocals'
  },
  {
    name: 'twee pop',
    prompt: '90s Twee Pop, indie pop, clean jangly Rickenbacker guitar, playful toy piano and glockenspiel, simple four-on-the-floor drumming, naive innocent charm, bouncy 132 BPM, delicate breathy boy-girl vocal duets'
  },
  {
    name: 'two-tone ska',
    prompt: 'Two-Tone Ska, late 70s British ska, bright offbeat guitar, bouncing walking bass, punchy horn section, lively skank organ, upbeat checkerboard dance mood, 140 BPM, energetic male vocals'
  },
  {
    name: 'uk drill',
    prompt: 'UK Drill, dark London street rap, sliding 808 bass, bouncy staccato hi-hats, ominous piano and string loop, cold menacing mood, 142 BPM, deadpan British male rap vocals'
  },
  {
    name: 'uk garage',
    prompt: 'UK Garage, 2-step, skippy shuffled drums, warm sub-bass, chopped pitched-up vocal samples, bright organ stabs, late-night London mood, 132 BPM, smooth soulful female vocals'
  },
  {
    name: 'vaporwave',
    prompt: 'Vaporwave, mallsoft, slowed and pitched-down 80s adult contemporary samples, heavy phaser and chorus modulation, lush luxury synth pads, eerie consumerist nostalgia, sluggish 78 BPM, distorted pitched-down male vocals'
  },
  {
    name: 'vocal jazz',
    prompt: 'Vocal Jazz, classic standards, upright bass, brushed drums, warm jazz guitar, soft piano, muted horn, intimate supper-club mood, 90 BPM, silky expressive female vocals'
  },
  {
    name: 'yacht rock',
    prompt: 'Late 70s Yacht Rock, West Coast soft rock, smooth electric piano Rhodes, clean compressed guitar solos, breezy syncopated drums, glossy studio production, laid-back 96 BPM, silky harmonized male vocals'
  },
  {
    name: 'zydeco',
    prompt: 'Louisiana Zydeco, Creole folk, fast syncopated button accordion, rasping metal frottoir washboard, funky backbeat drums, buoyant party groove, 135 BPM, lively call-and-response Creole French male vocals'
  }
];

function formatCannedStyle(prompt, trigger) {
  if (trigger === undefined) {
    var item = typeof loraChosen === 'function' ? loraChosen() : null;
    trigger = (item && item.trigger) || '';
  }
  return trigger ? trigger + ', ' + prompt : prompt;
}

function currentCannedStyle() {
  var val = tidyStyle($('style') ? $('style').value : '');
  if (!val) { return null; }
  var cleanVal = val;
  if (typeof allKnownLoraTriggers === 'function') {
    allKnownLoraTriggers().forEach(function (t) { cleanVal = removeStyleWord(cleanVal, t); });
    cleanVal = tidyStyle(cleanVal);
  }
  // The LoRA chosen is looked up once, not once for each canned style: with a few hundred LoRAs installed, that
  // lookup two hundred times over took most of half a second on every click on a take that uses one.
  var chosen = typeof loraChosen === 'function' ? loraChosen() : null;
  var trigger = (chosen && chosen.trigger) || '';
  for (var i = 0; i < CANNED_STYLES.length; i++) {
    var s = CANNED_STYLES[i];
    var tidy = tidyStyle(s.prompt);
    if (tidy === val || tidy === cleanVal || tidyStyle(formatCannedStyle(s.prompt, trigger)) === val) {
      return s;
    }
  }
  return null;
}

function syncStylePickerLabel() {
  var lbl = $('style-picker-label');
  if (!lbl) { return; }
  var match = currentSavedStyle() || currentCannedStyle();
  lbl.textContent = match ? match.name : t('Choose a style…');
  paintStyleSave();
}

/* ------------------------------------------------------------ saved styles
   A style someone wrote, kept under a name to choose again: the first thing in the style menu, under a
   heading that opens onto them, and found by the menu's search with the canned ones.  They are kept by
   the app, not the browser, so every window onto it has them.  A style is kept without the chosen
   LoRA's trigger word, which is put back for whichever LoRA is chosen when the style is used, as a
   canned style's is. */
State.savedStyles = [];
var SAVED_STYLES_OPEN_KEY = 'yue2.savedStylesOpen';

function savedStylesOpen() {
  try { return localStorage.getItem(SAVED_STYLES_OPEN_KEY) === '1'; } catch (err) { return false; }
}

async function loadSavedStyles() {
  try {
    var list = await api('/api/styles');
    State.savedStyles = Array.isArray(list) ? list : [];
  } catch (err) { State.savedStyles = []; }   // an app not yet restarted has no such route
  syncStylePickerLabel();
}

/* The Style box as it would be kept: tidied, and without the trigger word of the LoRA in use. */
function styleToSave() {
  var val = tidyStyle($('style') ? $('style').value : '');
  var item = typeof loraChosen === 'function' ? loraChosen() : null;
  var trigger = (item && item.trigger) || State.loraTrigger || '';
  if (trigger) { val = removeStyleWord(val, trigger); }
  return tidyStyle(val);
}

function currentSavedStyle() {
  var val = styleToSave();
  if (!val) { return null; }
  for (var i = 0; i < State.savedStyles.length; i++) {
    if (tidyStyle(State.savedStyles[i].prompt) === val) { return State.savedStyles[i]; }
  }
  return null;
}

function savedStyleById(id) {
  return State.savedStyles.filter(function (s) { return s.id === id; })[0] || null;
}

function paintStyleSave() {
  var btn = $('style-save');
  if (!btn) { return; }
  var kept = currentSavedStyle();
  btn.disabled = !styleToSave() || Boolean(kept);
  btn.textContent = kept ? t('Saved') : t('Save');
  btn.title = kept ? t('Saved as {name}', { name: kept.name }) : t('Save this style to use again');
}

async function saveCurrentStyle() {
  var prompt = styleToSave();
  if (!prompt) { return; }
  await saveStyleAs(prompt, prompt.split(',')[0].trim());
}

/* Keep a style under a name the user confirms (offered: `suggested`), asking before one of the same name is replaced.
   True once it is saved. */
async function saveStyleAs(prompt, suggested) {
  var name = await confirmModal({
    title: t('Save style'),
    message: t('Name this style:'),
    input: true,
    defaultValue: (suggested || '').slice(0, 60),
    confirmText: t('Save')
  });
  if (name === null || !name.trim()) { return; }
  name = name.trim().replace(/\s+/g, ' ').slice(0, 60);
  var same = State.savedStyles.filter(function (s) { return s.name.toLowerCase() === name.toLowerCase(); })[0];
  if (same && !(await confirmModal({
    title: t('Save style'),
    message: t('There is already a saved style called {name}. Replace it?', { name: same.name }),
    confirmText: t('Replace')
  }))) { return; }
  try {
    await api('/api/styles', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name, prompt: prompt })
    });
    await loadSavedStyles();
    try { localStorage.setItem(SAVED_STYLES_OPEN_KEY, '1'); } catch (err) { /* private mode */ }
    if (typeof paintStyleSave === 'function') { paintStyleSave(); }
    return true;
  } catch (err) {
    await confirmModal({ title: t('Save style'), message: t('Could not save the style: {message}', { message: err.message }), confirmText: 'OK' });
    return false;
  }
}

async function deleteSavedStyle(id) {
  var style = savedStyleById(id);
  if (!style) { return; }
  if (!(await confirmModal({
    title: t('Delete saved style'),
    message: t('Delete the saved style {name}?', { name: style.name }),
    confirmText: t('Delete'),
    danger: true
  }))) { return; }
  try {
    await api('/api/styles/' + encodeURIComponent(id), { method: 'DELETE' });
  } catch (err) { /* gone already: the list is read again below */ }
  await loadSavedStyles();
  if ($('style-picker-menu') && !$('style-picker-menu').classList.contains('hidden')) { paintStylePickerMenu(); }
}

function paintStylePickerMenu(filterText) {
  var menu = $('style-picker-menu');
  if (!menu) { return; }
  var searchInput = $('style-picker-search');
  var query = typeof filterText === 'string' ? filterText : (searchInput ? searchInput.value : '');
  query = (query || '').trim().toLowerCase();
  var match = currentCannedStyle();
  var kept = currentSavedStyle();
  function has(s) { return !query || s.name.toLowerCase().indexOf(query) >= 0 || s.prompt.toLowerCase().indexOf(query) >= 0; }
  var filtered = CANNED_STYLES.filter(has);
  var saved = State.savedStyles.filter(has);

  // Saved styles first: a heading that opens onto them.  A search opens it by itself, and leaves it
  // out when none of them matches.
  var open = query ? saved.length > 0 : savedStylesOpen();
  var savedHtml = '';
  if (!query || saved.length) {
    savedHtml = '<div class="style-picker-group' + (open ? ' open' : '') + '" data-style-group="saved" role="button" aria-expanded="' + open + '">' +
      PICKER_CHEV_SVG + '<span>' + t('Saved styles') + '</span><span class="count">' + (query ? saved.length + '/' : '') + State.savedStyles.length + '</span></div>';
    if (open) {
      savedHtml += '<div class="picker-children style-picker-saved">' + (saved.length ? saved.map(function (s) {
        var isSel = Boolean(kept && kept.id === s.id);
        return '<div class="style-picker-item saved' + (isSel ? ' selected' : '') + '" role="option" data-style-saved="' + esc(s.id) + '" title="' + esc(s.prompt) + '">' +
          '<div class="style-item-top"><span class="style-item-name">' + esc(s.name) + '</span>' + (isSel ? PICKER_CHECK_SVG : '') + '</div>' +
          '<div class="style-item-preview">' + esc(s.prompt) + '</div>' +
          '<button type="button" class="style-item-del" data-style-del="' + esc(s.id) + '" title="' + t('Delete this saved style') + '" aria-label="' + t('Delete the saved style {name}', { name: esc(s.name) }) + '">' + icon('trash') + '</button>' +
          '</div>';
      }).join('') : '<div class="style-picker-empty muted">' + t('None yet. Save keeps the style in the box here.') + '</div>') + '</div>';
    }
  }

  var cannedRows = filtered.map(function (s) {
    var isSelected = !kept && match && match.name === s.name;
    return '<div class="style-picker-item' + (isSelected ? ' selected' : '') + '" role="option" data-style-name="' + esc(s.name) + '" title="' + esc(s.prompt) + '">' +
      '<div class="style-item-top"><span class="style-item-name">' + esc(s.name) + '</span>' + (isSelected ? PICKER_CHECK_SVG : '') + '</div>' +
      '<div class="style-item-preview">' + esc(s.prompt) + '</div>' +
      '</div>';
  }).join('');
  var cannedHtml = cannedRows
    ? '<div class="style-picker-group open static"><span>' + esc(t('Built-in presets')) + '</span><span class="count">' + filtered.length + '</span></div>' +
      '<div class="picker-children">' + cannedRows + '</div>'
    : '';
  var listHtml = savedHtml + cannedHtml;
  if (!filtered.length && !(query && saved.length)) {
    listHtml += '<div class="style-picker-empty muted">' + t('No matching styles') + '</div>';
  }

  var listEl = menu.querySelector('.style-picker-list');
  if (!searchInput || !listEl) {
    menu.innerHTML = '<div class="picker-search-bar"><div class="picker-search-field">' + PICKER_SEARCH_SVG +
      '<input type="search" id="style-picker-search" class="style-picker-search" placeholder="' + t('Search styles…') + '" autocomplete="off" />' +
      '</div></div>' +
      '<div class="style-picker-list" role="listbox">' + listHtml + '</div>';
  } else {
    listEl.innerHTML = listHtml;
  }
}

function openStylePicker() {
  var menu = $('style-picker-menu');
  var btn = $('style-picker-btn');
  if (!menu || !btn) { return; }
  closeSourcePicker();
  closeLoraPicker();
  closePersonaPicker();
  paintStylePickerMenu('');
  var searchInput = $('style-picker-search');
  if (searchInput) { searchInput.value = ''; }
  paintStylePickerMenu('');
  var box = btn.getBoundingClientRect();
  var panel = btn.closest('.panel');
  var bounds = panel ? panel.getBoundingClientRect() : { top: 0, bottom: window.innerHeight };
  var below = Math.min(bounds.bottom, window.innerHeight) - box.bottom;
  var above = box.top - Math.max(bounds.top, 0);
  var up = above > below && below < 280;
  menu.classList.toggle('up', up);
  menu.classList.remove('hidden');
  btn.setAttribute('aria-expanded', 'true');
  var selected = menu.querySelector('.selected');
  if (selected) { selected.scrollIntoView({ block: 'nearest' }); }
  if (searchInput) { searchInput.focus({ preventScroll: true }); }
}

function closeStylePicker() {
  var menu = $('style-picker-menu');
  var btn = $('style-picker-btn');
  if (!menu || !btn) { return; }
  menu.classList.add('hidden');
  btn.setAttribute('aria-expanded', 'false');
}

function toggleStylePicker() {
  var menu = $('style-picker-menu');
  if (menu && menu.classList.contains('hidden')) {
    openStylePicker();
  } else {
    closeStylePicker();
  }
}

function applyCannedStyle(styleName) {
  var found = null;
  for (var i = 0; i < CANNED_STYLES.length; i++) {
    if (CANNED_STYLES[i].name === styleName) {
      found = CANNED_STYLES[i];
      break;
    }
  }
  applyStyleText(found && found.prompt);
}

function applySavedStyle(id) {
  var found = savedStyleById(id);
  applyStyleText(found && found.prompt);
}

/* A style chosen from the menu goes into the Style box, behind the trigger word of the LoRA in use. */
function applyStyleText(prompt) {
  if (!prompt) { return; }
  var item = typeof loraChosen === 'function' ? loraChosen() : null;
  var trigger = (item && item.trigger) || '';
  if (trigger) {
    $('style').value = trigger + ', ' + prompt;
    State.loraTrigger = trigger;
  } else {
    $('style').value = prompt;
    State.loraTrigger = null;
  }
  $('style').dataset.touched = '1';
  paintVocals();
  paintStyleLoraNote();
  saveForm();
  syncStylePickerLabel();
  closeStylePicker();
}

/* ----------------------------------------------- a big LoRA's learned styles
   A corpus gives a chip per song, 136 of them for a big one. Past a dozen, a filter
   box and a row of the tags that recur across the corpus narrow them, and the list
   shows its first dozen until asked for the rest. The tags come from the analysis,
   so every corpus gets its own. Kept per LoRA, reset when another is chosen. */
var LORA_STYLES_FOLD = 12;
var LORA_STYLE_VIEW = { lora: null, text: '', tags: [], all: false };

function loraStyleTags(styles) {
  var count = {};
  styles.forEach(function (s) {
    var seen = {};
    (s.prompt || '').split(',').forEach(function (raw) {
      var tag = raw.trim().toLowerCase();
      // The key and the voice say nothing about what a song is like.
      if (!tag || seen[tag] || /^key of /.test(tag) || /\bvocals?\b/.test(tag)) { return; }
      seen[tag] = true;
      count[tag] = (count[tag] || 0) + 1;
    });
  });
  // Worth a button when it picks out a few songs but not nearly all of them.
  return Object.keys(count).filter(function (tag) {
    return count[tag] >= 3 && count[tag] < styles.length * 0.9;
  }).sort(function (a, b) { return count[b] - count[a] || a.localeCompare(b); }).slice(0, 14)
    .map(function (tag) { return { tag: tag, count: count[tag] }; });
}

function loraStyleMatches(s, view) {
  var text = ((s.title || '') + ' ' + (s.prompt || '')).toLowerCase();
  var tags = (s.prompt || '').toLowerCase().split(',').map(function (t) { return t.trim(); });
  if (view.text && text.indexOf(view.text.toLowerCase()) < 0) { return false; }
  return view.tags.every(function (tag) { return tags.indexOf(tag) >= 0; });
}

function loraStylesShown(lora, wrap, box) {
  var view = LORA_STYLE_VIEW;
  if (view.lora !== lora.name) { LORA_STYLE_VIEW = view = { lora: lora.name, text: '', tags: [], all: false }; }
  var tools = $('lora-style-tools');
  var all = lora.styles || [];
  if (all.length <= LORA_STYLES_FOLD) {
    if (tools) { tools.classList.add('hidden'); }
    return { shown: all, more: '' };
  }
  if (!tools) {
    // Made here rather than in the page, so a page loaded before this still gets it.
    tools = document.createElement('div');
    tools.id = 'lora-style-tools';
    tools.className = 'lora-style-tools';
    wrap.insertBefore(tools, box);
    tools.addEventListener('input', function (event) {
      if (event.target.id !== 'lora-style-filter') { return; }
      LORA_STYLE_VIEW.text = event.target.value.trim();
      paintPresets();
    });
    tools.addEventListener('click', function (event) {
      var button = event.target.closest('[data-style-tag]');
      if (!button) { return; }
      var at = LORA_STYLE_VIEW.tags.indexOf(button.dataset.styleTag);
      if (at >= 0) { LORA_STYLE_VIEW.tags.splice(at, 1); } else { LORA_STYLE_VIEW.tags.push(button.dataset.styleTag); }
      paintPresets();
    });
    box.addEventListener('click', function (event) {
      if (!event.target.closest('[data-style-more]')) { return; }
      LORA_STYLE_VIEW.all = true;
      paintPresets();
    });
  }
  tools.classList.remove('hidden');
  var matching = all.filter(function (s) { return loraStyleMatches(s, view); });
  var tagHtml = loraStyleTags(all).map(function (item) {
    var on = view.tags.indexOf(item.tag) >= 0;
    return '<button type="button" class="chip compact style-tag' + (on ? ' active' : '') + '" data-style-tag="' + esc(item.tag) +
      '" title="' + t('{count} songs', { count: item.count }) + '">' + esc(item.tag) + '</button>';
  }).join('');
  var head = '<div class="lora-style-find"><input id="lora-style-filter" type="search" placeholder="' + t('Filter {allCount} styles', { allCount: all.length }) + '" value="' + esc(view.text) + '"><span class="muted small">' +
    (view.text || view.tags.length ? matching.length + ' of ' + all.length : '') + '</span></div>' +
    '<div class="chips style-tags">' + tagHtml + '</div>';
  // Rebuilt only when the tags change, so the filter box keeps its caret while typing.
  var key = lora.name + '|' + view.tags.join(',') + '|' + (view.text || view.tags.length ? matching.length : '');
  if (tools.dataset.key !== key) {
    var typing = document.activeElement && document.activeElement.id === 'lora-style-filter';
    tools.innerHTML = head;
    tools.dataset.key = key;
    if (typing) {
      var input = $('lora-style-filter');
      input.focus();
      input.setSelectionRange(input.value.length, input.value.length);
    }
  }
  var narrowed = Boolean(view.text || view.tags.length);
  var shown = narrowed || view.all ? matching : matching.slice(0, LORA_STYLES_FOLD);
  var more = shown.length < matching.length
    ? '<button type="button" class="chip action compact" data-style-more="1">' + t('Show all {matchingCount}', { matchingCount: matching.length }) + '</button>'
    : (narrowed && !matching.length ? '<span class="muted small">' + t('No style matches.') + '</span>' : '');
  return { shown: shown, more: more };
}

function loraStylePrompt(s) {
  return (s.prompt || '') + (s.tempo ? ', ' + s.tempo + ' BPM' : '');
}

/* What a style chip does: its style in the box, after the LoRA's trigger word. */
function applyLoraStyle(prompt, trigger) {
  if (trigger) {
    $('style').value = trigger + ', ' + prompt;
    State.loraTrigger = trigger;
  } else {
    $('style').value = prompt;
    State.loraTrigger = null;
  }
  $('style').dataset.touched = '1';
  paintVocals();
  paintStyleLoraNote();
  saveForm();
}

/* A corpus song as the recording: the style it was captioned with in training goes in
   the box, as its chip would put it, after the chosen LoRA's trigger word if there is
   one.  Choosing the song replaces whatever style was there; choosing a LoRA afterwards
   only replaces an empty style or a learned one, never one someone wrote. */
function corpusSong(test) {
  var found = null;
  (State.corpusSongs || []).forEach(function (group) {
    (group.songs || []).forEach(function (song) { if (!found && test(song)) { found = song; } });
  });
  return found;
}

function corpusSongStyle(song) {
  return song && song.style ? loraStylePrompt({ prompt: song.style, tempo: song.tempo }) : '';
}

function styleIsReplaceable() {
  var text = $('style').value || '';
  allKnownLoraTriggers().forEach(function (t) { text = removeStyleWord(text, t); });
  text = tidyStyle(text);
  if (!text) { return true; }
  var learned = function (prompt) { return tidyStyle(prompt) === text; };
  return loraCatalogue().some(function (lora) {
    return (lora.styles || []).some(function (s) { return learned(loraStylePrompt(s)); });
  }) || Boolean(corpusSong(function (song) { return learned(corpusSongStyle(song)); }));
}

function fillCorpusSongStyle(songId, chosen) {
  if (State.mode !== 'cover') { return; }
  var sourceId = $('source-select') ? $('source-select').value : '';
  if (!songId && !sourceId) { return; }
  if (!State.corpusSongs) {
    // A recording restored with the page, before the picker has listed the corpora.
    loadCorpusSongs().then(function () { if (State.corpusSongs) { fillCorpusSongStyle(songId, chosen); } });
    return;
  }
  var song = corpusSong(function (item) { return songId ? item.id === songId : item.source_id === sourceId; });
  var style = corpusSongStyle(song);
  if (!style || (!chosen && !styleIsReplaceable())) { return; }
  var lora = loraChosen();
  applyLoraStyle(style, (lora && lora.trigger) || '');
}

function paintPresets() {
  var lora = loraChosen();
  var wrap = $('lora-presets-wrap');
  var labelEl = $('lora-presets-label');
  var loraBox = $('lora-presets');
  if (wrap && labelEl && loraBox) {
    if (lora && lora.styles && lora.styles.length) {
      wrap.classList.remove('hidden');
      // Its own name: the group is shared by every corpus LoRA.
      var artistName = lora.title || lora.family || lora.name.replace(/\.safetensors$/, '');
      labelEl.textContent = t('Learned styles for {artistName} (click to apply):', { artistName: artistName });
      var styles = loraStylesShown(lora, wrap, loraBox);
      var loraHtml = styles.shown.map(function (s) {
        var prompt = loraStylePrompt(s);
        // Labelled by the song's own style, not the corpus description every chip shares.
        var genreHint = s.hint ? s.hint.split(',')[0].trim() : '';
        var chipLabel = s.title ? esc(s.title) + (genreHint ? ' <span class="muted">\u00b7 ' + esc(genreHint) + '</span>' : '') : esc(genreHint || s.prompt);
        var fullTitle = (s.title ? s.title + ': ' : '') + prompt;
        return '<button type="button" class="chip lora-style-chip" data-lora-style="' + esc(prompt) + '" data-trigger="' + esc(lora.trigger || '') + '" title="' + esc(fullTitle) + '">' + chipLabel + '</button>';
      }).join('') + styles.more;
      if (loraBox.dataset.html !== loraHtml) {
        loraBox.innerHTML = loraHtml;
        loraBox.dataset.html = loraHtml;
      }
    } else {
      wrap.classList.add('hidden');
      loraBox.innerHTML = '';
      loraBox.dataset.html = '';
    }
  }

  var list = State.mode === 'inst' ? PRESETS.inst : PRESETS.vocal;
  var html = list.map(function (text) {
    var label = State.mode === 'inst' ? text.split(',')[0] : (text.split(',')[1] || text);
    return '<button class="chip" data-preset="' + esc(text) + '">' + esc(label.trim()) + '</button>';
  }).join('');
  if ($('presets').dataset.html !== html) { $('presets').innerHTML = html; $('presets').dataset.html = html; }
}

/* ------------------------------------------------------ instrumental structure
   What goes into the lyrics slot for an instrumental: [instrumental], a list of
   section tags, or tags with times.  The LoRA only knows these six sections. */
var SECTIONS = ['intro', 'verse', 'pre-chorus', 'chorus', 'bridge', 'outro'];
/* How firmly the instrumental LoRA holds the model: Steady at full strength, Varied a little looser. */
/* There was a Feel control here, loosening the instrumental LoRA for more
   movement between sections. Measured at real song lengths, any loosening let
   the vocal back in, so it is gone: instrumentals always render at full
   strength. Takes made while it existed keep their saved feel, which now
   renders the same as Steady. */
var FEELS = { steady: t('Sticks to its loop: repetitive and laid-back.') };
var FEEL = { value: 'steady' };

function paintFeel() {}
var SECTION_SECONDS = { intro: 15, verse: 30, 'pre-chorus': 15, chorus: 25, bridge: 20, outro: 15 };
/* The sections a new instrumental starts with: a plain song shape, to add to. */
function usualSections() {
  return ['intro', 'verse', 'chorus', 'verse', 'chorus', 'bridge', 'chorus', 'outro'].map(function (name) {
    return { name: name, seconds: SECTION_SECONDS[name] };
  });
}

var STRUCTURE = {
  kind: 'free',
  sections: usualSections()
};

function clock(total) {
  var whole = Math.round(total);          // rounded first, so 119.6 s reads 2:00 and not 1:60
  var m = Math.floor(whole / 60);
  var s = whole % 60;
  return m + ':' + (s < 10 ? '0' : '') + s;
}

function structureText() {
  if (STRUCTURE.kind === 'free') { return '[instrumental]'; }
  var at = 0;
  return STRUCTURE.sections.map(function (item) {
    if (STRUCTURE.kind === 'sections') { return '[' + item.name + ']'; }
    var tag = '[' + item.name + ' ' + clock(at) + '-' + clock(at + item.seconds) + ']';
    at += item.seconds;
    return tag;
  }).join('\n');
}

/* An instrumental take's structure back into the builder: '[instrumental]', tags, or
   tags with times.  Lengths come from the times when there are any. */
function loadStructure(text) {
  var lines = String(text || '').split('\n').map(function (line) { return line.trim(); }).filter(Boolean);
  var parsed = [];
  var timed = false;
  lines.forEach(function (line) {
    var m = /^\[([a-z-]+)(?:\s+(\d+):(\d\d)-(\d+):(\d\d))?\]$/.exec(line);
    if (!m || SECTIONS.indexOf(m[1]) < 0) { return; }
    var seconds = SECTION_SECONDS[m[1]];
    if (m[2] !== undefined) {
      timed = true;
      seconds = (Number(m[4]) * 60 + Number(m[5])) - (Number(m[2]) * 60 + Number(m[3]));
    }
    parsed.push({ name: m[1], seconds: seconds });
  });
  if (parsed.length) {
    STRUCTURE.sections = parsed;
    STRUCTURE.kind = timed ? 'timed' : 'sections';
  } else {
    STRUCTURE.kind = 'free';
  }
  paintStructure();
}

function instProblem() {
  return STRUCTURE.kind !== 'free' && !STRUCTURE.sections.length ? t('Add at least one section, or choose Let YuE2 decide.') : '';
}

function instBody(seed) {
  return withAdvancedSettings(withStyleLora({
    title: $('title').value.trim(),
    style: $('style').value,
    structure: structureText(),
    seed: seed,
    interpretation: $('interpretation').value,
    feel: FEEL.value,
    max_duration: capInBox(),
    cap_typed: Boolean(State.capTyped),      // a cap nobody typed rises to fit the plan
    auto_render: $('auto-render').checked,
    variety: $('variety').value,
    harmony: harmonyStep(),
    space_id: targetSpaceId(),
    voice_id: VOICES.pick || null,
    voice_mix: voiceMixWanted(),
    realaudio: $('realaudio').checked, normalise: normaliseWanted()
  }));
}

async function doInstrumental() {
  if (instFromRecording()) { await doInstrumentalFromRecording(); return; }
  var replan = planSettingsChanged();
  var planTake = replan ? editorTake() : null;
  if (instPlanned() && !replan) { await doRenderPlanned(); return; }
  if (instOfOpenTake()) { await doMakeInstrumental(); return; }
  var problem = instProblem();
  if (problem) { statusLine(problem, 'bad'); return; }
  var seed = pickSeed();
  statusLine(t('Queued…'));
  try {
    var body = instBody(seed);
    // A new plan for an open instrumental keeps to its structure, in a new take beside it.
    if (planTake && planTake.lyrics) { body.structure = planTake.lyrics; }
    var take = await api('/api/instrumentals', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    titleBack();
    setSelection({ formTakeId: take.id, boxKind: 'none', boxId: null, awaiting: take.id });
    statusLine(t('Writing the score plan…'));
    loadTakes();
    editorAfterPlan();
  } catch (err) {
    statusLine(t('Could not start: {message}', { message: err.message }), 'bad');
  }
}

var doRenderPlanned = doRenderTake;   // a planned instrumental's main button is Render this score too

async function doInstrumentalFromRecording() {
  var problem = instRecordingProblem();
  if (problem) { statusLine(problem, 'bad'); return; }
  var body = instBody(pickSeed());
  body.source_id = currentSource().id;
  body.abc = $('abc').value;
  body.auto_render = false;
  statusLine(t('Queued…'));
  try {
    await api('/api/instrumentals', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    titleBack();
    statusLine(t('Rendering…'));
    loadTakes();
    closeEditor();
  } catch (err) {
    statusLine(t('Could not start: {message}', { message: err.message }), 'bad');
  }
}

/* The sections of a recording's score, in the list the structure uses: for an instrumental made from a
   recording, and for a cover. They come from the "% name" lines of the score in the box, and each row can
   be moved, copied or taken out, which rewrites the score (the Score window shows it). */
function sectionsFromScore() {
  if (State.mode === 'inst') { return instFromRecording() || instScored(); }
  return State.mode === 'cover' && scoreSectionSpans($('abc').value).length > 0;
}

/* Reset, beside the Structure heading: an undo for rearranging the sections while editing.  It shows only once the
   sections have been moved, copied or taken out here, and puts the score, and the words that moved with it, back as
   the editor opened them.  A rearrangement is not saved over the recording or the take (sectionsRearranged): it goes
   with the cover or render made from it, so leaving the editor and opening it again shows the sections as they were. */
function sectionMusic(abc) {
  if (typeof ScoreSections === 'undefined') { return ''; }
  return ScoreSections.parse(abc).parts.map(function (part) {
    return part.split('\n').filter(function (line) { return !/^\s*w:/i.test(line) && line.charAt(0) !== '%'; }).join('\n').trim();
  }).join('\n\u00a7\n');
}
function sectionsRearranged() {
  return Boolean(State.sectionsOriginal) && sectionMusic(State.sectionsOriginal) !== sectionMusic($('abc').value);
}
function paintStructureReset() {
  var total = $('structure-total');
  if (!total) { return; }
  var button = $('structure-reset');
  if (!button) {
    button = document.createElement('button');
    button.type = 'button';
    button.id = 'structure-reset';
    button.className = 'chip action compact structure-reset';
    button.addEventListener('click', function () { changeSections('restore'); });
    total.insertAdjacentElement('beforebegin', button);
  }
  button.textContent = t('Reset');
  button.title = t('Put the sections back as they were');
  button.classList.toggle('hidden', !(sectionsFromScore() && sectionsRearranged()));
}

/* What a cover's words need after its sections changed (see ScoreSections.wordsNote). */
function sectionWordsNote(spans) {
  if (typeof ScoreSections === 'undefined' || !State.sectionsOriginal || State.wordsFollowed) { return ''; }
  var before = scoreSectionSpans(State.sectionsOriginal).map(function (span) { return span.was; });
  var after = spans.map(function (span) { return span.was; });
  var reordered = before.length === after.length && before.join('|') !== after.join('|');
  var text = ScoreSections.wordsNote(before.length, after.length, reordered);
  return text ? '<p class="struct-note over">' + esc(text) + '</p>' : '';
}

/* A render that ends well before its score has its sections right early and out later, since the music it made is shorter than
   the music it was given.  Said once under the list, in the take's own terms. */
function endedShortNote(total) {
  var take = editorTake();
  var heard = take && take.status === 'done' && take.duration ? Number(take.duration) : 0;
  if (!heard || !total) { return ''; }
  var gap = total - heard;
  if (gap < 6 || heard > total * 0.95) { return ''; }
  return '<p class="struct-note over">' + t('This take ended {gap} s short of its score, so the list can be out of step with the audio, more so later in the song.', { gap: Math.round(gap) }) + '</p>';
}

function paintStructure() {
  var cover = State.mode === 'cover';
  if ($('structure-reset') && !sectionsFromScore()) { $('structure-reset').classList.add('hidden'); }
  if ($('structure-field') && (cover || State.mode === 'inst')) {
    $('structure-field').style.display = (State.mode === 'inst' || sectionsFromScore()) ? '' : 'none';
  }
  var sent = $('structure-preview') ? $('structure-preview').parentNode : null;
  if (sent) { sent.style.display = cover ? 'none' : ''; }
  if ($('structure-kind')) { $('structure-kind').style.display = (cover || sectionsFromScore()) ? 'none' : ''; }
  if (cover && !sectionsFromScore()) { return; }
  if (sectionsFromScore()) {
    var spans = scoreSectionSpans($('abc').value);
    var total = spans.length ? spans[spans.length - 1].end : 0;
    var cap = parseFloat($('max-duration').value) || 0;
    var fit = typeof ScoreSections !== 'undefined' ? ScoreSections.capCheck(total, cap) : { over: false };
    $('structure-total').textContent = total ? t('{time} in all{value}', { time: clock(total), value: cap ? ' ' + t('· cap {time}', { time: clock(cap) }) : '' }) : '';
    $('structure-total').classList.toggle('over', fit.over);
    paintStructureReset();
    var changed = Boolean(State.sectionsOriginal) && State.sectionsOriginal !== $('abc').value;
    var button = function (act, index, label, title, off) {
      return '<button type="button" class="struct-btn" data-sec-act="' + act + '" data-i="' + index + '" title="' + title + '"' +
        (off ? ' disabled' : '') + '>' + label + '</button>';
    };
    $('structure-body').innerHTML = spans.length
      ? '<ol class="struct-list">' + spans.map(function (span, index) {
          return '<li class="struct-row struct-fixed" draggable="true" data-i="' + index + '" title="' + t('Drag to move') + '"><span class="struct-name">' + esc(span.name) +
            (span.was !== span.name ? ' <span class="struct-was">' + t('{was} in the score', { was: esc(span.was) }) + '</span>' : '') + '</span>' +
            '<span class="struct-time">' + clock(span.start) + '–' + clock(span.end) + '</span>' +
            '<span class="struct-acts">' +
            button('up', index, '\u2191', t('Move up'), index === 0) +
            button('down', index, '\u2193', t('Move down'), index === spans.length - 1) +
            button('copy', index, 'copy', t('Add a copy of this section after it')) +
            button('remove', index, '\u2715', t('Take this section out'), spans.length < 2) +
            '</span></li>';
        }).join('') + '</ol><p class="struct-note">' + (cover || currentSource()
          ? t('The sections of the recording\'s score{value} Moving, copying or removing one rewrites the score.', { value: cover ? t('. The words are matched to them in order, so change those to suit.') : '.' })
          : t('The sections of this take\'s score. Moving, copying or removing one rewrites the score.')) + '</p>' +
          (changed ? '' : endedShortNote(total)) +
          (fit.over ? '<p class="struct-note over">' + t('The cap is {time}, so the render would stop {time2} before the end of the score.', { time: clock(cap), time2: clock(fit.short) }) + ' <button type="button" class="chip action" data-sec-act="cap">' + t('Raise the cap to {time}', { time: clock(fit.raiseTo) }) + '</button></p>' : '') +
          (cover && changed ? sectionWordsNote(spans) : '') +
          (cover ? '' : '<p class="struct-note"><button type="button" class="chip action" data-sec-act="restructure">' + t('Write a new structure') + '</button></p>')
      : '<p class="struct-note">' + t('The sections come from the recording\'s score once it is transcribed.') + '</p>';
    if (!cover) { $('structure-preview').textContent = spans.length ? spans.map(function (span) { return '[' + span.name + ']'; }).join(' ') : '[instrumental]'; }
    paintEdTransport();
    return;
  }
  Array.prototype.forEach.call(document.querySelectorAll('#structure-kind button'), function (button) {
    button.classList.toggle('active', button.dataset.kind === STRUCTURE.kind);
  });
  var body = $('structure-body');
  var total = STRUCTURE.sections.reduce(function (sum, item) { return sum + item.seconds; }, 0);
  var cap = capInBox();
  $('structure-total').textContent = STRUCTURE.kind === 'timed' ? t('{time} in all{value}', { time: clock(total), value: total > cap ? t(', longer than the length cap') : '' }) : '';
  $('structure-total').classList.toggle('over', STRUCTURE.kind === 'timed' && total > cap);
  if (STRUCTURE.kind === 'free') {
    body.innerHTML = '<p class="struct-note">' + t('YuE2 chooses the sections and how long each one runs.') + '</p>';
  } else {
    var at = 0;
    var rows = STRUCTURE.sections.map(function (item, index) {
      var options = SECTIONS.map(function (name) {
        return '<option value="' + name + '"' + (name === item.name ? ' selected' : '') + '>' + name + '</option>';
      }).join('');
      var timed = '';
      if (STRUCTURE.kind === 'timed') {
        timed = '<input type="number" min="4" max="180" step="1" value="' + item.seconds + '" data-row="' + index + '" data-field="seconds" title="' + t('Seconds') + '">' +
          '<span class="struct-time">' + clock(at) + '–' + clock(at + item.seconds) + '</span>';
        at += item.seconds;
      }
      return '<li class="struct-row"><select data-row="' + index + '" data-field="name">' + options + '</select>' + timed +
        '<button class="struct-btn" data-row="' + index + '" data-move="-1" title="' + t('Move up') + '">↑</button>' +
        '<button class="struct-btn" data-row="' + index + '" data-move="1" title="' + t('Move down') + '">↓</button>' +
        '<button class="struct-btn" data-row="' + index + '" data-remove="1" title="' + t('Remove') + '">×</button></li>';
    }).join('');
    var adds = SECTIONS.map(function (name) {
      return '<button class="chip" data-add="' + name + '">+ ' + name + '</button>';
    }).join('');
    body.innerHTML = '<ol class="struct-list">' + rows + '</ol><div class="struct-add">' + adds + '</div>' +
      (STRUCTURE.kind === 'sections' ? '<p class="struct-note">' + t('YuE2 chooses how long each section runs.') + '</p>' : '');
  }
  if (newStructure()) {
    body.insertAdjacentHTML('beforeend', '<p class="struct-note">' + t('Write score plan makes a new take from this structure; the one open stays as it is.') +
      ' <button type="button" class="chip action" data-sec-act="back">' + t('Back to this take\'s sections') + '</button></p>');
  }
  $('structure-preview').textContent = structureText().replace(/\n/g, ' ');
  saveForm();
}

/* A render's sections begin a little before the score's times say (measured: a beat or so, and steady
   through a song), so the take is taken, and the list lit, a beat and a half early (the score's own
   tempo): landing a touch before a section is heard as its start, landing after it as late. */
function sectionLead(abc) {
  var found = /^Q:\s*(?:\d+\/\d+\s*=\s*)?(\d+(?:\.\d+)?)/m.exec(String(abc || ''));
  var tempo = found ? Number(found[1]) : 120;
  var beat = tempo > 0 ? 60 / tempo : 0.5;
  return Math.min(0.9, Math.max(0.3, beat * 1.5));
}

function sectionStart(span, index, lead) { return index === 0 ? 0 : Math.max(0, span.start - lead); }

/* While a take plays and the sections have been rearranged since, the status line says the audio is the old
   arrangement and what makes the new one. It stays when playback stops and goes when the sections are put
   back or another score is loaded, and only if it is still the message on show, so nothing else is wiped. */
function paintStructureNotice() {
  var node = $('render-status');
  var audio = $('audio');
  var take = editorTake();
  if (!node || !audio) { return; }
  var playing = Boolean(take && State.loadedId === take.id && !audio.paused && !audio.ended);
  var changed = Boolean(State.sectionsOriginal) && State.sectionsOriginal !== $('abc').value;
  var message = t('Song structure has changed. {value} to render this into a take.', { value: State.mode === 'inst' ? t('Create instrumental') : t('Create cover') });
  if (changed && (playing || State.sectionNotice)) {
    if (playing && node.textContent !== message) { statusLine(message, 'wait'); }
    State.sectionNotice = message;
  } else if (State.sectionNotice) {
    if (node.textContent === State.sectionNotice) { statusLine(''); }
    State.sectionNotice = '';
  }
}

/* Double-clicking a section takes the take to where that section starts. The list's times are the score's,
   which the render follows closely; once the sections are rearranged the audio is still in its first order,
   so this says so and does nothing. */
function jumpToSection(index) {
  var take = editorTake();
  if (!take || !take.has_audio) { return; }
  if (State.sectionsOriginal && State.sectionsOriginal !== $('abc').value) {
    statusLine(t('The sections have been rearranged; the take still plays in its first order.'));
    return;
  }
  var spans = scoreSectionSpans($('abc').value);
  if (!spans[index]) { return; }
  var audio = $('audio');
  var start = sectionStart(spans[index], index, sectionLead($('abc').value));
  var seek = function () {
    var limit = audio.duration && isFinite(audio.duration) ? Math.max(0, audio.duration - 0.2) : start;
    try { audio.currentTime = Math.min(start, limit); } catch (e) { /* not ready: the next one will do */ }
    paintTransport();
  };
  if (State.loadedId === take.id && audio.src && audio.readyState > 0) {
    seek();
    if (audio.paused || audio.ended) { audio.play().catch(function () {}); State.playing = take.id; paintTransport(); paintTakes(); }
  } else {
    playTake(take.id);
    audio.addEventListener('loadedmetadata', function once() { audio.removeEventListener('loadedmetadata', once); seek(); });
  }
}

/* One change to the score's sections, written into the score box as if typed there. The score as it was
   before the first change is kept, so the original sections can be put back until another score is loaded. */
function changeSections(act, index, to) {
  var box = $('abc');
  if (act === 'restructure' || act === 'back') {
    if (act === 'restructure') {
      // The take's sections, with the lengths it has, to start from; the way the structure is given stays as it was
      // (YuE2 decides becomes Sections, since there is now a list to keep to).
      STRUCTURE.sections = scoreSectionSpans(box.value).map(function (span) {
        var name = SECTIONS.indexOf(span.name) >= 0 ? span.name : 'verse';
        return { name: name, seconds: Math.max(4, Math.min(180, Math.round(span.end - span.start))) };
      });
      if (!STRUCTURE.sections.length) { STRUCTURE.sections = usualSections(); }
      if (STRUCTURE.kind === 'free') { STRUCTURE.kind = 'sections'; }
    }
    State.newStructure = act === 'restructure';
    paintInstSource();
    paintStructure();
    return;
  }
  if (act === 'cap') {
    var need = ScoreSections.capCheck(planLength(box.value) ? planLength(box.value).seconds : 0, parseFloat($('max-duration').value) || 0);
    if (need.over) {
      $('max-duration').value = need.raiseTo;
      $('max-duration').dispatchEvent(new Event('input'));      // typed by hand from here on, as if the person had
    }
    paintStructure();
    return;
  }
  var lyricsBox = $('lyrics');
  if (act === 'restore') {
    if (!State.sectionsOriginal) { return; }
    box.value = State.sectionsOriginal;
    if (State.wordsOriginal && lyricsBox) { lyricsBox.value = State.wordsOriginal; lyricsBox.dispatchEvent(new Event('input')); }
    State.wordsOriginal = '';
    State.wordsFollowed = false;
  } else {
    if (typeof ScoreSections === 'undefined') { return; }
    var op = { act: act, index: index, to: to };
    var next = ScoreSections.change(box.value, op);
    if (next === null || next === box.value) { return; }
    // The words go with their sections: they are paired with the score's sections in order, so a section moved
    // without its words is sung with another's.  Words that cannot be paired that way stay, and the note says so.
    var words = lyricsBox && State.mode !== 'inst' && lyricsHaveWords(lyricsBox.value) && ScoreSections.changeWords
      ? ScoreSections.changeWords(box.value, lyricsBox.value, op) : null;
    if (!State.sectionsOriginal) { State.sectionsOriginal = box.value; }
    box.value = next;
    if (words !== null && words !== lyricsBox.value) {
      if (!State.wordsOriginal) { State.wordsOriginal = lyricsBox.value; }
      lyricsBox.value = words;
      lyricsBox.dispatchEvent(new Event('input'));
    }
    State.wordsFollowed = words !== null;
  }
  box.dispatchEvent(new Event('input'));
  followRecordingCap();               // a cap the score set follows the score, as it does when the recording is chosen
  setChart(chordChart(box.value));
  showPlanLength(box.value);
  paintStructure();
  paintStructureNotice();
}

function wireStructure() {
  /* Dragging a row to a new place: the row under the pointer shows a line above or below it, and dropping
     moves the section there. Touch screens have no drag, so the arrows stay. */
  var body = $('structure-body');
  var clearDrop = function () {
    Array.prototype.forEach.call(body.querySelectorAll('.drop-before, .drop-after, .dragging'), function (el) {
      el.classList.remove('drop-before', 'drop-after', 'dragging');
    });
  };
  var dropAt = function (event) {
    var row = event.target.closest ? event.target.closest('.struct-row[data-i]') : null;
    if (!row || State.dragSection === undefined || State.dragSection === null) { return null; }
    var box = row.getBoundingClientRect();
    var after = event.clientY > box.top + box.height / 2;
    var target = Number(row.dataset.i) + (after ? 1 : 0);
    if (State.dragSection < target) { target -= 1; }
    return { row: row, after: after, to: target };
  };
  body.addEventListener('dragstart', function (event) {
    var row = event.target.closest ? event.target.closest('.struct-row[data-i]') : null;
    if (!row) { return; }
    State.dragSection = Number(row.dataset.i);
    row.classList.add('dragging');
    if (event.dataTransfer) { event.dataTransfer.effectAllowed = 'move'; event.dataTransfer.setData('text/plain', String(State.dragSection)); }
  });
  body.addEventListener('dragover', function (event) {
    var drop = dropAt(event);
    if (!drop) { return; }
    event.preventDefault();
    Array.prototype.forEach.call(body.querySelectorAll('.drop-before, .drop-after'), function (el) { el.classList.remove('drop-before', 'drop-after'); });
    if (drop.to !== State.dragSection) { drop.row.classList.add(drop.after ? 'drop-after' : 'drop-before'); }
  });
  body.addEventListener('drop', function (event) {
    var drop = dropAt(event);
    var from = State.dragSection;
    State.dragSection = null;
    clearDrop();
    if (!drop) { return; }
    event.preventDefault();
    if (drop.to !== from) { changeSections('move', from, drop.to); }
  });
  body.addEventListener('dragend', function () { State.dragSection = null; clearDrop(); });
  body.addEventListener('dblclick', function (event) {
    if (event.target.closest('button')) { return; }
    var row = event.target.closest('.struct-row[data-i]');
    if (row) { jumpToSection(Number(row.dataset.i)); }
  });
  $('structure-kind').addEventListener('click', function (event) {
    var button = event.target.closest('[data-kind]');
    if (!button) { return; }
    STRUCTURE.kind = button.dataset.kind;
    paintStructure();
  });
  $('structure-body').addEventListener('click', function (event) {
    var button = event.target.closest('button');
    if (!button) { return; }
    if (button.dataset.secAct) { changeSections(button.dataset.secAct, Number(button.dataset.i)); return; }
    var list = STRUCTURE.sections;
    if (button.dataset.add) {
      list.push({ name: button.dataset.add, seconds: SECTION_SECONDS[button.dataset.add] });
    } else if (button.dataset.remove) {
      list.splice(Number(button.dataset.row), 1);
    } else if (button.dataset.move) {
      var from = Number(button.dataset.row);
      var to = from + Number(button.dataset.move);
      if (to < 0 || to >= list.length) { return; }
      list.splice(to, 0, list.splice(from, 1)[0]);
    }
    paintStructure();
  });
  $('structure-body').addEventListener('change', function (event) {
    var field = event.target.dataset.field;
    if (!field) { return; }
    var item = STRUCTURE.sections[Number(event.target.dataset.row)];
    if (field === 'name') { item.name = event.target.value; }
    if (field === 'seconds') { item.seconds = Math.max(4, Math.min(180, Math.round(Number(event.target.value) || 0))); }
    paintStructure();
  });
  $('max-duration').addEventListener('input', function () {
    // Typed by hand: a recording's score no longer sets it.  Emptied, it is nobody's again.
    State.capTyped = $('max-duration').value.trim() !== '';
    State.capFromScore = false;
    if (State.mode === 'inst' || State.mode === 'cover') { paintStructure(); }
  });
  $('max-duration').addEventListener('change', function () {
    // Left empty: it shows the cap that applies, the one in Settings, which rises to fit a longer plan.
    if ($('max-duration').value.trim() === '') {
      $('max-duration').value = defaultCap();
      State.capTyped = false;
    }
  });
  $('create-inst').addEventListener('click', doInstrumental);
}


/* ------------------------------------------------- the structure of a song
   Before any words exist, a song's sections are built here, as an instrumental's are: the lyric writer
   follows them, and they can be put in the lyrics box as empty sections to write under.  Once the box has
   words, the lyrics are what is sung and the builder steps aside. */
var SONGPLAN = { sections: ['Verse', 'Chorus', 'Verse', 'Chorus', 'Bridge', 'Chorus'], dragged: null };
var SONGPLAN_USUAL = 10;               // measured: a plan comes out with 8 to 10 sections whatever the words ask for
var SONGPLAN_USUAL_WORDS = '8 to 10';
var SONG_SECTIONS = ['Intro', 'Verse', 'Pre-Chorus', 'Chorus', 'Bridge', 'Interlude', 'Outro'];
// The sections by name on screen; the names above are what the plan and the lyrics hold.
var SONG_SECTION_WORDS = { Intro: t('Intro'), Verse: t('Verse'), 'Pre-Chorus': t('Pre-Chorus'), Chorus: t('Chorus'), Bridge: t('Bridge'),
  Interlude: t('Interlude'), Outro: t('Outro') };

function lyricsHaveWords(text) {
  return String(text || '').split('\n').some(function (line) {
    line = line.trim();
    return line && !/^\[[^\]]*\]$/.test(line);
  });
}

function paintSongPlan() {
  paintVoiceCues();     // both follow the words in the box, and this runs wherever they change
  var field = $('song-structure-field');
  if (!field) { return; }
  var shown = State.mode === 'song' && !lyricsHaveWords($('lyrics').value);
  field.style.display = shown ? '' : 'none';
  if (!shown) { return; }
  var preset = $('song-structure-preset');
  var shapes = (State.options && State.options.lyric_structures) || [];
  if (preset && shapes.length && preset.options.length !== shapes.length + 1) {
    preset.innerHTML = '<option value="">' + t('Start from…') + '</option>' + shapes.map(function (shape) {
      return '<option value="' + esc(shape.id) + '" title="' + esc(shape.hint || '') + '">' + esc(shape.sections.join(', ')) + '</option>';
    }).join('');
  }
  var rows = SONGPLAN.sections.map(function (name, index) {
    var options = SONG_SECTIONS.map(function (item) {
      return '<option value="' + item + '"' + (item === name ? ' selected' : '') + '>' + (SONG_SECTION_WORDS[item] || item) + '</option>';
    }).join('');
    return '<li class="struct-row" draggable="true" data-sp="' + index + '"><select data-sp-row="' + index + '">' + options + '</select>' +
      '<button type="button" class="struct-btn" data-sp-act="up" data-sp-row="' + index + '" title="' + t('Move up') + '"' + (index === 0 ? ' disabled' : '') + '>↑</button>' +
      '<button type="button" class="struct-btn" data-sp-act="down" data-sp-row="' + index + '" title="' + t('Move down') + '"' + (index === SONGPLAN.sections.length - 1 ? ' disabled' : '') + '>↓</button>' +
      '<button type="button" class="struct-btn" data-sp-act="remove" data-sp-row="' + index + '" title="' + t('Remove') + '"' + (SONGPLAN.sections.length < 2 ? ' disabled' : '') + '>×</button></li>';
  }).join('');
  var adds = SONG_SECTIONS.map(function (name) {
    return '<button type="button" class="chip" data-sp-add="' + name + '"' +
      (name === 'Interlude' ? ' title="' + t('An instrumental passage: no lines are written under it') + '"' : '') + '>+ ' + (I18N.language === 'en' ? name.toLowerCase() : (SONG_SECTION_WORDS[name] || name)) + '</button>';
  }).join('');
  var long = SONGPLAN.sections.length > SONGPLAN_USUAL
    ? '<p class="struct-note over">' + t('The planner usually writes {SONGPLAN_USUAL_WORDS} sections, so a longer list gets condensed and the words of the sections it drops are not sung. For a longer song, give each section more lines when you write the lyrics.', { SONGPLAN_USUAL_WORDS: SONGPLAN_USUAL_WORDS }) + '</p>' : '';
  $('song-structure-body').innerHTML = '<ol class="struct-list">' + rows + '</ol><div class="struct-add">' + adds + '</div>' + long;
}

function wireSongPlan() {
  var body = $('song-structure-body');
  if (!body) { return; }
  $('lyrics').addEventListener('input', paintSongPlan);
  $('song-structure-preset').addEventListener('change', function (event) {
    var shape = ((State.options && State.options.lyric_structures) || []).filter(function (item) { return item.id === event.target.value; })[0];
    if (shape) { SONGPLAN.sections = shape.sections.slice(); }
    event.target.value = '';
    paintSongPlan();
    saveForm();
  });
  body.addEventListener('click', function (event) {
    var add = event.target.closest('[data-sp-add]');
    var act = event.target.closest('[data-sp-act]');
    if (add) { SONGPLAN.sections.push(add.dataset.spAdd); }
    else if (act) {
      var from = Number(act.dataset.spRow);
      if (act.dataset.spAct === 'remove') { SONGPLAN.sections.splice(from, 1); }
      else {
        var to = from + (act.dataset.spAct === 'up' ? -1 : 1);
        if (to < 0 || to >= SONGPLAN.sections.length) { return; }
        SONGPLAN.sections.splice(to, 0, SONGPLAN.sections.splice(from, 1)[0]);
      }
    } else { return; }
    paintSongPlan();
    saveForm();
  });
  body.addEventListener('change', function (event) {
    if (event.target.dataset.spRow === undefined) { return; }
    SONGPLAN.sections[Number(event.target.dataset.spRow)] = event.target.value;
    paintSongPlan();
    saveForm();
  });
  body.addEventListener('dragstart', function (event) {
    var row = event.target.closest ? event.target.closest('[data-sp]') : null;
    if (row) { SONGPLAN.dragged = Number(row.dataset.sp); if (event.dataTransfer) { event.dataTransfer.effectAllowed = 'move'; event.dataTransfer.setData('text/plain', String(SONGPLAN.dragged)); } }
  });
  body.addEventListener('dragover', function (event) {
    if (SONGPLAN.dragged !== null && event.target.closest && event.target.closest('[data-sp]')) { event.preventDefault(); }
  });
  body.addEventListener('drop', function (event) {
    var row = event.target.closest ? event.target.closest('[data-sp]') : null;
    var from = SONGPLAN.dragged;
    SONGPLAN.dragged = null;
    if (!row || from === null) { return; }
    event.preventDefault();
    var to = Number(row.dataset.sp);
    if (to !== from) { SONGPLAN.sections.splice(to, 0, SONGPLAN.sections.splice(from, 1)[0]); paintSongPlan(); saveForm(); }
  });
  $('song-structure-fill').addEventListener('click', function () {
    var box = $('lyrics');
    box.value = SONGPLAN.sections.map(function (name) {
      return '[' + name + ']' + (name === 'Interlude' ? '' : '\n');
    }).join('\n\n').replace(/\n+$/, '') + '\n';
    box.dispatchEvent(new Event('input'));
    box.focus();
  });
}

/* ---------------------------------------------------------------- variations
   The same score and seed, rendered in other interpretations, each as a new take. */
var VARIATIONS = { take: null };

function openVariations(take) {
  VARIATIONS.take = take;
  $('variations-heading').textContent = t('Variations of “{title}”', { title: take.title });
  var own = INTERPRETATIONS[take.interpretation] ? take.interpretation : 'standard';
  $('variations-list').innerHTML = Object.keys(INTERPRETATIONS).filter(function (key) { return key !== own; })
    .map(function (key) {
      return '<label><input type="checkbox" value="' + key + '" checked><strong>' + INTERPRETATIONS[key].name +
        '</strong><span class="muted">' + esc(INTERPRETATIONS[key].hint) + '</span></label>';
    }).join('');
  $('variations-status').textContent = '';
  // A take with music-stage values set by hand can keep them on every variation, over each one's interpretation.
  var keepRow = $('variations-keep-row');
  if (!keepRow && $('variations-list')) {
    keepRow = document.createElement('label');
    keepRow.id = 'variations-keep-row';
    keepRow.className = 'check variations-keep';
    keepRow.innerHTML = '<input type="checkbox" id="variations-keep-sampling"> <span>' + esc(t('Keep this take’s own sampling values on each')) + '</span>';
    keepRow.title = t('Off, each variation is heard as its interpretation alone. On, the values set under Advanced → Sampling replace the same values in each interpretation.');
    $('variations-list').parentNode.insertBefore(keepRow, $('variations-list').nextSibling);
  }
  if (keepRow) {
    keepRow.classList.toggle('hidden', !(samplingObject(take.sampling) || {}).render);
    $('variations-keep-sampling').checked = false;
  }
  // Starts from the left panel's cap; a change here is for these takes only.
  $('variations-cap').value = capInBox();
  paintVariationsEstimate();
  $('variations-modal').classList.remove('hidden');
}

function closeVariations() {
  VARIATIONS.take = null;
  $('variations-modal').classList.add('hidden');
}

function chosenVariations() {
  return Array.prototype.map.call(document.querySelectorAll('#variations-list input:checked'), function (box) { return box.value; });
}

function paintVariationsEstimate() {
  var count = chosenVariations().length;
  var average = State.options.avg_render_seconds || 0;
  $('variations-go').disabled = !count;
  $('variations-go').textContent = count === 1 ? t('Render 1 variation') : t('Render {count} variations', { count: count });
  $('variations-estimate').textContent = count && average ? t('about {Math} min of rendering', { Math: Math.max(1, Math.round(count * average / 60)) }) : '';
}

async function doVariations() {
  var take = VARIATIONS.take;
  var chosen = chosenVariations();
  if (!take || !chosen.length) { return; }
  var cap = parseFloat($('variations-cap').value);
  if (!(cap >= 10 && cap <= 900)) {
    $('variations-status').textContent = t('The length cap must be between 10 and 900 seconds.');
    $('variations-status').className = 'status bad';
    return;
  }
  var body = { interpretations: chosen, max_duration: cap,
    keep_sampling: Boolean($('variations-keep-sampling') && $('variations-keep-sampling').checked &&
      !$('variations-keep-row').classList.contains('hidden')) };
  try {
    var reply = await api('/api/takes/' + take.id + '/variations', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    closeVariations();
    openInside(take.id);
    statusLine(tn(reply.created.length, 'Queued {n} variation of {title}. They are kept inside it, and each shows there when it finishes.', 'Queued {n} variations of {title}. They are kept inside it, and each shows there when it finishes.', { title: take.title }), 'good');
    loadTakes();
  } catch (err) {
    $('variations-status').textContent = t('Could not queue: {message}', { message: err.message });
    $('variations-status').className = 'status bad';
  }
}

async function openTracksModal() {
  var source = currentSource();
  if (!source) { return; }
  var modal = $('tracks-modal');
  var listEl = $('tracks-list');
  var statusEl = $('tracks-status');
  if (!modal || !listEl) { return; }
  modal.classList.remove('hidden');
  statusEl.textContent = t('Loading MIDI tracks…');
  statusEl.className = 'status';
  try {
    var res = await api('/api/sources/' + source.id + '/tracks');
    var tracks = res.tracks || [];
    if (!tracks.length) {
      statusEl.textContent = t('No tracks found in this MIDI file.');
      listEl.innerHTML = '';
      return;
    }
    statusEl.textContent = '';
    listEl.innerHTML = tracks.map(function (t) {
      var isVocal = t.role === 'vocal';
      var octNote = (isVocal && t.avg_pitch < 64) ? ' ' + I18N.t('· +1 oct vocal transposed') : '';
      return '<div style="display:flex; justify-content:space-between; align-items:center; padding:8px 12px; background:var(--card-2); color:var(--text); border-radius:6px; border:1px solid ' + (isVocal ? 'var(--accent-a)' : 'var(--line)') + '">' +
        '<div>' + I18N.t('<strong>Track {track}: {esc}</strong>', { track: t.track, esc: esc(t.name || I18N.t('Unnamed')) }) +
        '<div class="muted small">' + I18N.t('{count} notes', { count: t.note_count }) + ' · ' + esc(t.role) + octNote + ' · ' + I18N.t('mono {pct}%', { pct: Math.round(t.mono_ratio * 100) }) + ' · ' + I18N.t('score {score}', { score: t.vocal_score }) + '</div></div>' +
        '<button class="chip action select-vocal-track" data-track="' + t.track + '">' + (isVocal ? I18N.t('Lead Vocal ✓') : I18N.t('Set as Vocal')) + '</button>' +
        '</div>';
    }).join('');

    listEl.querySelectorAll('.select-vocal-track').forEach(function (btn) {
      btn.addEventListener('click', async function () {
        var trk = parseInt(btn.dataset.track, 10);
        statusEl.textContent = t('Retracking with Track {trk} as Vocal…', { trk: trk });
        statusEl.className = 'status';
        try {
          var updated = await api('/api/sources/' + source.id + '/retrack', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ vocal_track: trk })
          });
          $('abc').value = updated.abc || '';
          scoreBaseline(updated.abc || '');
          statusEl.textContent = t('Vocal track updated!');
          statusEl.className = 'status good';
          source.abc = updated.abc;
          setTimeout(function () { closeTracksModal(); }, 600);
        } catch (err) {
          statusEl.textContent = t('Error: {message}', { message: err.message });
          statusEl.className = 'status bad';
        }
      });
    });
  } catch (err) {
    statusEl.textContent = t('Could not load tracks: {message}', { message: err.message });
    statusEl.className = 'status bad';
  }
}

function closeTracksModal() {
  if ($('tracks-modal')) {
    $('tracks-modal').classList.add('hidden');
  }
}


/* ------------------------------------------------------------- compare
   Two to six takes on one shared position: switching keeps the place in the song, so
   the same moment is heard in each.  Each take has an audio element of its own, loaded
   up front, and only the chosen one plays.  Levels can be matched (quieter takes always
   sound better to the ear, so the louder ones are turned down to the quietest), and the
   names hidden, for a blind listen. */
var COMPARE = { items: [], active: 0, timer: null, ctx: null, sources: null, startedAt: 0, offset: 0, playing: false,
                length: 0, loaded: 0, token: 0 };

function compareOpen() {
  return !!$('compare-modal') && !$('compare-modal').classList.contains('hidden');
}

/* The picked takes that have audio to play. */
function comparable() {
  return pickedIds().map(takeById).filter(function (take) {
    return take && take.status === 'done' && take.has_audio;
  });
}

function paintCompareButton() {
  var button = $('compare-picked');
  if (!button) { return; }
  var picked = pickedIds().length, ready = comparable().length;
  button.classList.toggle('hidden', picked < 2);
  button.textContent = t('Compare {ready}', { ready: ready });
  button.disabled = ready < 2 || ready > COMPARE_MOST;
  button.title = ready > COMPARE_MOST ? t('Compare holds up to {COMPARE_MOST} takes: untick some', { COMPARE_MOST: COMPARE_MOST })
    : ready < 2 ? t('Waiting for two ticked takes to finish rendering')
    : t('Play the ticked takes against each other, from the same place in the song');
}

/* The level a take plays at, in dB, or null when the app has not read it. */
function compareLevel(take) {
  var level = take.normalised ? take.normalised_to : take.loudness;
  return typeof level === 'number' && isFinite(level) ? level : null;
}

function compareGain(take, quietest) {
  var level = compareLevel(take);
  if (!$('compare-level').checked || level === null || quietest === null) { return 1; }
  return Math.max(0.05, Math.min(1, Math.pow(10, (quietest - level) / 20)));
}

function applyCompareLevels() {
  var levels = COMPARE.items.map(function (item) { return compareLevel(item.take); });
  var quietest = levels.every(function (level) { return level !== null; }) ? Math.min.apply(null, levels) : null;
  COMPARE.items.forEach(function (item) { item.level = compareGain(item.take, quietest); });
  compareGains();
}

/* Every take plays at once, from the same sample, each through a gain of its own; the one chosen is heard and the
   rest are silent.  Switching only moves the gains, over a few milliseconds so it does not click, so the change
   lands on the same instant of the song with no gap. */
function compareGains() {
  var ctx = COMPARE.ctx;
  if (!ctx) { return; }
  var now = ctx.currentTime;
  COMPARE.items.forEach(function (item, i) {
    if (!item.gain) { return; }
    var param = item.gain.gain;
    var target = i === COMPARE.active ? (item.level == null ? 1 : item.level) : 0;
    param.cancelScheduledValues(now);
    param.setValueAtTime(param.value, now);
    param.linearRampToValueAtTime(target, now + 0.008);
  });
}

function comparePosition() {
  if (!COMPARE.playing || !COMPARE.ctx) { return COMPARE.offset; }
  return Math.min(COMPARE.length, COMPARE.offset + Math.max(0, COMPARE.ctx.currentTime - COMPARE.startedAt));
}

function compareStopSources() {
  (COMPARE.sources || []).forEach(function (source) {
    if (!source) { return; }
    try { source.stop(); } catch (err) { /* not started */ }
    source.disconnect();
  });
  COMPARE.sources = null;
}

function compareStart(at) {
  var ctx = COMPARE.ctx;
  if (!ctx || COMPARE.loaded < COMPARE.items.length) { return; }
  compareStopSources();
  if (ctx.state === 'suspended') { ctx.resume(); }
  var when = ctx.currentTime + 0.05;
  COMPARE.sources = COMPARE.items.map(function (item) {
    if (!item.buffer || at >= item.buffer.duration) { return null; }   // a shorter take has ended here: silence
    var source = ctx.createBufferSource();
    source.buffer = item.buffer;
    source.connect(item.gain);
    source.start(when, at);
    return source;
  });
  COMPARE.startedAt = when;
  COMPARE.offset = at;
  COMPARE.playing = true;
  paintCompareTransport();
}

function comparePause() {
  COMPARE.offset = comparePosition();
  COMPARE.playing = false;
  compareStopSources();
  paintCompareTransport();
}

function openCompare() {
  var takes = comparable();
  if (takes.length < 2 || takes.length > COMPARE_MOST) { return; }
  // The main player would talk over it.
  var main = $('audio');
  if (main && !main.paused) { main.pause(); }
  if ($('compare-blind').checked) { shuffleInPlace(takes); }
  var Context = window.AudioContext || window.webkitAudioContext;
  var ctx = new Context();
  var token = ++COMPARE.token;
  COMPARE.ctx = ctx;
  COMPARE.items = takes.map(function (take) {
    var gain = ctx.createGain();
    gain.gain.value = 0;
    gain.connect(ctx.destination);
    return { take: take, buffer: null, gain: gain, level: 1, failed: false };
  });
  COMPARE.active = 0;
  COMPARE.offset = 0;
  COMPARE.playing = false;
  COMPARE.length = 0;
  COMPARE.loaded = 0;
  applyCompareLevels();
  paintCompare();
  $('compare-modal').classList.remove('hidden');
  COMPARE.timer = setInterval(paintCompareTransport, 120);
  // Each take decoded whole, so every switch is to audio already in hand.
  COMPARE.items.forEach(function (item) {
    var url = '/api/takes/' + item.take.id + '/audio' + (item.take.normalised ? '?level=normalised' : '');
    fetch(url).then(function (res) {
      if (!res.ok) { throw new Error(String(res.status)); }
      return res.arrayBuffer();
    }).then(function (data) { return ctx.decodeAudioData(data); }).then(function (buffer) {
      if (token !== COMPARE.token) { return; }
      item.buffer = buffer;
      COMPARE.length = Math.max(COMPARE.length, buffer.duration);
    }).catch(function () {
      if (token === COMPARE.token) { item.failed = true; }
    }).then(function () {
      if (token !== COMPARE.token) { return; }
      COMPARE.loaded += 1;
      paintCompare();
    });
  });
}

function closeCompare() {
  clearInterval(COMPARE.timer);
  COMPARE.token += 1;
  compareStopSources();
  COMPARE.playing = false;
  if (COMPARE.ctx) { COMPARE.ctx.close().catch(function () {}); }
  COMPARE.ctx = null;
  COMPARE.items = [];
  $('compare-modal').classList.add('hidden');
}

function shuffleInPlace(list) {
  for (var i = list.length - 1; i > 0; i--) {
    var j = Math.floor(Math.random() * (i + 1)), swap = list[i];
    list[i] = list[j];
    list[j] = swap;
  }
}

function compareMeta(take) {
  var bits = ['seed ' + take.seed];
  if (take.style_lora) { bits.push(t('Planner {Number}', { Number: Number(take.style_lora_clip != null ? take.style_lora_clip : 1).toFixed(2) })); }
  return bits.join(' · ');
}

function paintCompare() {
  var blind = $('compare-blind').checked;
  $('compare-list').innerHTML = COMPARE.items.map(function (item, i) {
    var take = item.take;
    return '<div class="compare-item' + (i === COMPARE.active ? ' active' : '') + (item.failed ? ' failed' : '') + '" role="button" tabindex="0" data-i="' + i + '">' +
      '<kbd>' + (i + 1) + '</kbd>' +
      '<span class="ci-name">' + (blind ? t('Take {fromCharCode}', { fromCharCode: String.fromCharCode(65 + i) }) : esc(take.title)) + '</span>' +
      (blind ? '' : '<span class="ci-meta">' + esc(item.failed ? t('Could not load this take') : compareMeta(take)) + '</span>') +
      '<span class="ci-star' + (take.favourite ? ' on' : '') + '" role="button" data-star="' + i + '" title="' +
        (take.favourite ? t('Starred. Click to remove the star') : t('Star this take')) + '">' + (take.favourite ? '★' : '☆') + '</span>' +
    '</div>';
  }).join('');
  paintCompareTransport();
}

function paintCompareTransport() {
  if (!COMPARE.items.length) { return; }
  var loading = COMPARE.loaded < COMPARE.items.length;
  var at = comparePosition();
  if (COMPARE.playing && at >= COMPARE.length) { comparePause(); COMPARE.offset = COMPARE.length; at = COMPARE.length; }
  $('compare-play').disabled = loading;
  $('compare-play').textContent = COMPARE.playing ? t('Pause') : t('Play');
  if (document.activeElement !== $('compare-seek')) {
    $('compare-seek').value = COMPARE.length ? Math.round(1000 * at / COMPARE.length) : 0;
  }
  $('compare-time').textContent = loading
    ? t('Loading {done} of {all}…', { done: COMPARE.loaded, all: COMPARE.items.length })
    : secs(at) + ' / ' + secs(COMPARE.length);
}

function compareSwitch(i) {
  if (i === COMPARE.active || !COMPARE.items[i]) { return; }
  COMPARE.active = i;
  compareGains();
  paintCompare();
}

function compareToggle() {
  if (COMPARE.playing) { comparePause(); return; }
  compareStart(COMPARE.offset >= COMPARE.length ? 0 : COMPARE.offset);
}

function compareSeek(at) {
  at = Math.max(0, Math.min(COMPARE.length, at));
  if (COMPARE.playing) { compareStart(at); } else { COMPARE.offset = at; paintCompareTransport(); }
}

function compareNudge(seconds) {
  compareSeek(comparePosition() + seconds);
}

async function compareStar(i) {
  var item = COMPARE.items[i];
  if (!item) { return; }
  var take = item.take, want = !take.favourite;
  try {
    await api('/api/takes/' + take.id + '/favourite?value=' + (want ? 'true' : 'false'), { method: 'POST' });
    take.favourite = want ? 1 : 0;
    var listed = takeById(take.id);
    if (listed) { listed.favourite = take.favourite; }
    paintCompare();
    loadTakes();
  } catch (err) {
    statusLine(t('Could not star that take: {message}', { message: err.message }), 'bad');
  }
}

function compareKey(event) {
  var digit = /^[1-9]$/.test(event.key) ? Number(event.key) - 1 : -1;
  var tag = (document.activeElement && document.activeElement.tagName) || '';
  if (event.key === 'Escape') { closeCompare(); return true; }
  if (tag === 'INPUT' && document.activeElement.type !== 'range' && document.activeElement.type !== 'checkbox') { return false; }
  if (digit >= 0 && digit < COMPARE.items.length) { compareSwitch(digit); return true; }
  if (event.code === 'Space') { compareToggle(); return true; }
  if (event.key === 'ArrowLeft') { compareNudge(-5); return true; }
  if (event.key === 'ArrowRight') { compareNudge(5); return true; }
  return false;
}

function wireCompare() {
  if (!$('compare-modal')) { return; }   // a page from before Compare, on a new script
  $('compare-picked').addEventListener('click', openCompare);
  $('compare-close').addEventListener('click', closeCompare);
  $('compare-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('compare-modal'))) { closeCompare(); return; }
    var star = event.target.closest('[data-star]');
    if (star) { compareStar(Number(star.dataset.star)); return; }
    var item = event.target.closest('[data-i]');
    if (item) { compareSwitch(Number(item.dataset.i)); }
  });
  $('compare-play').addEventListener('click', compareToggle);
  $('compare-level').addEventListener('change', applyCompareLevels);
  $('compare-blind').addEventListener('change', function () {
    // Hiding the names shuffles the takes, so their order gives nothing away; the take
    // playing keeps playing, wherever it lands.
    if ($('compare-blind').checked && COMPARE.items.length) {
      var playing = COMPARE.items[COMPARE.active];
      shuffleInPlace(COMPARE.items);
      COMPARE.active = COMPARE.items.indexOf(playing);
    }
    paintCompare();
  });
  $('compare-seek').addEventListener('input', function () {
    compareSeek(COMPARE.length * Number($('compare-seek').value) / 1000);
  });
}

/* ------------------------------------------------------------- try more
   The same score and words again as a set of new takes: with fresh seeds, or at other
   Planner strengths on this take's seed.  Which roll suits a song is heard, not
   predicted, so the set is made together, and picked ready to compare. */
var TRIES = { take: null };
var TRY_PLANNER = [0.6, 0.8, 1.0];

function triesMode() {
  var chosen = document.querySelector('#tries-modes input:checked');
  return chosen ? chosen.value : 'seeds';
}

function triesPlannerValues() {
  return Array.prototype.map.call(document.querySelectorAll('#tries-values input:checked'), function (box) {
    return parseFloat(box.value);
  });
}

function openTries(take) {
  if (!$('tries-of')) { statusLine(t('Try more needs the app restarted: this page is from before it.'), 'bad'); return; }
  TRIES.take = take;
  $('tries-of').textContent = '\u201c' + take.title + '\u201d';
  // Planner strengths only make sense for a style LoRA with a planner half.
  var kind = take.style_lora ? loraKind(take.style_lora) : '';
  var canPlan = !!take.style_lora && kind !== 'decoder' && kind !== 'other';
  var own = take.style_lora_clip != null ? Number(take.style_lora_clip) : 1;
  $('tries-planner-row').classList.toggle('off', !canPlan);
  $('tries-planner-row').querySelector('input').disabled = !canPlan;
  $('tries-planner-hint').textContent = canPlan
    ? t('this seed, at other Planner strengths (this take: {own})', { own: own.toFixed(2) })
    : (take.style_lora ? t('this LoRA has no planner half') : t('needs a style LoRA'));
  $('tries-values').innerHTML = TRY_PLANNER.map(function (value) {
    var same = Math.abs(value - own) < 0.005;
    return '<label' + (same ? ' class="own"' : '') + '><input type="checkbox" value="' + value.toFixed(2) + '"' +
      (same ? ' disabled' : ' checked') + '>' + value.toFixed(2) + '</label>';
  }).join('');
  document.querySelector('#tries-modes input[value="seeds"]').checked = true;
  $('tries-count').value = 4;
  $('tries-cap').value = Math.round(take.max_duration || capInBox());
  $('tries-status').textContent = '';
  paintTries();
  $('tries-modal').classList.remove('hidden');
}

function closeTries() {
  TRIES.take = null;
  $('tries-modal').classList.add('hidden');
}

function triesCount() {
  if (triesMode() === 'planner') { return triesPlannerValues().length; }
  var n = parseInt($('tries-count').value, 10);
  return n >= 1 ? Math.min(n, 8) : 0;
}

function paintTries() {
  var planner = triesMode() === 'planner';
  $('tries-count-field').classList.toggle('hidden', planner);
  $('tries-planner-field').classList.toggle('hidden', !planner);
  var count = triesCount();
  var average = State.options.avg_render_seconds || 0;
  $('tries-go').disabled = !count;
  $('tries-go').textContent = count === 1 ? t('Render 1 take') : t('Render {count} takes', { count: count });
  $('tries-estimate').textContent = count && average ? t('about {Math} min of rendering', { Math: Math.max(1, Math.round(count * average / 60)) }) : '';
}

async function doTries() {
  var take = TRIES.take;
  if (!take || !triesCount()) { return; }
  var cap = parseFloat($('tries-cap').value);
  if (!(cap >= 10 && cap <= 900)) {
    $('tries-status').textContent = t('The length cap must be between 10 and 900 seconds.');
    $('tries-status').className = 'status bad';
    return;
  }
  var planner = triesMode() === 'planner';
  var body = { mode: planner ? 'planner' : 'seeds', max_duration: cap };
  if (planner) { body.planner = triesPlannerValues(); } else { body.count = triesCount(); }
  try {
    var reply = await api('/api/takes/' + take.id + '/tries', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    });
    closeTries();
    // They used to be ticked with the original, ready for Compare.  Kept in a panel of their own they are
    // one Select all away from that, and a take that turns up ticked reads as marked for deleting.
    openInside(take.id);
    statusLine(tn(reply.created.length, 'Queued {n} take of {title}, kept inside it. Each shows there when it finishes.', 'Queued {n} takes of {title}, kept inside it. Each shows there when it finishes.', { title: take.title }), 'good');
    loadTakes();
  } catch (err) {
    $('tries-status').textContent = t('Could not queue: {message}', { message: err.message });
    $('tries-status').className = 'status bad';
  }
}

/* ------------------------------------------------------------- checkpoints
   What this panel would make, once on each checkpoint a training run kept for the
   chosen LoRA, all with one seed, so the LoRA is what differs between them. */
var STEPS = { mode: null };

/* The finished LoRA and its run's checkpoints (name_stepN), in step order, the
   finished one last.  Empty when there are no checkpoints to compare. */
function loraSteps(name) {
  var base = (name || '').replace(/\.safetensors$/i, '').replace(/_step\d+$/i, '');
  if (!base) { return []; }
  var pattern = new RegExp('^' + base.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(_step(\\d+))?\\.safetensors$', 'i');
  var steps = [];
  (State.options.loras || []).forEach(function (item) {
    var found = item && pattern.exec(item.name);
    if (found) { steps.push({ name: item.name, step: found[2] ? parseInt(found[2], 10) : null }); }
  });
  if (!steps.some(function (s) { return s.step !== null; })) { return []; }
  steps.sort(function (a, b) {
    return (a.step === null ? Infinity : a.step) - (b.step === null ? Infinity : b.step);
  });
  return steps;
}

function stepLabel(step) {
  return step.step === null ? 'full' : 'step ' + step.step;
}

var STEP_MODES = {
  cover: { problem: coverProblem, body: coverBody, url: '/api/takes',
           hint: t('Covers this recording once on each checkpoint, with one seed.') },
  song: { problem: songProblem, body: songBody, url: '/api/songs',
          hint: t('Writes and renders a plan on each checkpoint, with one seed. The LoRA shapes the plan too, so each has its own tune.') },
  inst: { problem: instProblem, body: instBody, url: '/api/instrumentals',
          hint: t('Writes and renders a plan on each checkpoint, with one seed. The LoRA shapes the plan too, so each has its own tune.') }
};

/* The take that holds what Checkpoints makes: the one in the editor, when there is one, it is a take of
   its own and it is in the space the new takes are for.  A new song has no take yet, and then none. */
function checkpointsHolder() {
  var take = selectedTakeId() ? takeById(selectedTakeId()) : null;
  return take && !take.parent_id && take.space_id === State.spaceId ? take : null;
}

function openLoraSteps() {
  var item = loraChosen();
  var steps = item ? loraSteps(item.name) : [];
  var mode = STEP_MODES[State.mode] ? State.mode : 'song';
  if (!steps.length) { return; }
  if (editingTakeInside()) { statusLine(t('This take is kept inside another. Take it out first, then try the checkpoints from it.'), 'bad'); return; }
  var problem = STEP_MODES[mode].problem();
  if (problem) { statusLine(problem, 'bad'); return; }
  STEPS.mode = mode;
  // Named after the finished LoRA, whichever step is chosen.
  var finished = steps.filter(function (s) { return s.step === null; })[0];
  var named = finished && loraCatalogue().filter(function (e) { return e.name === finished.name; })[0];
  $('steps-heading').textContent = t('Checkpoints of {value}', { value: (named && named.title) || item.name.replace(/\.safetensors$/i, '').replace(/_step\d+$/i, '') });
  $('steps-hint').textContent = STEP_MODES[mode].hint + (checkpointsHolder()
    ? ' ' + t('Each is a take named after its step, kept inside this take.')
    : ' ' + t('Each is a take named after its step, and the last of them holds the others inside it.'));
  $('steps-cap').value = capInBox();
  $('steps-list').innerHTML = steps.map(function (s) {
    return '<label><input type="checkbox" value="' + esc(s.name) + '" data-label="' + stepLabel(s) + '" checked><strong>' +
      (s.step === null ? t('Full') : t('Step {step}', { step: s.step })) + '</strong><span class="muted">' +
      (s.step === null ? t('The LoRA the training run kept') : '') + '</span></label>';
  }).join('');
  $('steps-status').textContent = '';
  paintStepsEstimate();
  $('steps-modal').classList.remove('hidden');
}

function closeLoraSteps() {
  STEPS.mode = null;
  $('steps-modal').classList.add('hidden');
}

function chosenSteps() {
  return Array.prototype.slice.call(document.querySelectorAll('#steps-list input:checked'));
}

function paintStepsEstimate() {
  var count = chosenSteps().length;
  var average = (State.options.avg_render_seconds || 0) + (STEPS.mode === 'cover' ? 0 : State.options.avg_plan_seconds || 0);
  $('steps-go').disabled = !count;
  $('steps-go').textContent = count === 1 ? t('Render 1 take') : t('Render {count} takes', { count: count });
  $('steps-estimate').textContent = count && average ? t('about {Math} min of rendering', { Math: Math.max(1, Math.round(count * average / 60)) }) : '';
}

async function runLoraSteps() {
  var mode = STEP_MODES[STEPS.mode];
  var chosen = chosenSteps();
  if (!mode || !chosen.length) { return; }
  var cap = parseFloat($('steps-cap').value);
  if (!(cap >= 10 && cap <= 900)) {
    $('steps-status').textContent = t('The length cap must be between 10 and 900 seconds.');
    $('steps-status').className = 'status bad';
    return;
  }
  var problem = mode.problem();
  if (problem) { $('steps-status').textContent = problem; $('steps-status').className = 'status bad'; return; }
  var seed = pickSeed();
  $('steps-go').disabled = true;
  var queued = 0;
  // One set, kept together.  Made from a take, they go inside it, as Variations and Try more do, and it
  // keeps its name.  A new song has no take to hold them, so the take on the last checkpoint ticked (the
  // finished LoRA, when it is one of them) is made first and holds the others.
  var origin = checkpointsHolder();
  var order = origin ? chosen : chosen.slice(-1).concat(chosen.slice(0, -1));
  var holder = origin;
  try {
    for (var i = 0; i < order.length; i++) {
      var body = mode.body(seed);
      body.style_lora = order[i].value;
      body.title = (body.title || (STEPS.mode === 'inst' ? t('Untitled instrumental') : t('Untitled'))) + ' \u00b7 ' + order[i].dataset.label;
      body.max_duration = cap;
      // To be heard, so a plan goes straight on to its render.
      if (STEPS.mode !== 'cover') { body.auto_render = true; }
      if (holder) { body.parent_id = holder.id; }
      var made = await api(mode.url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      if (!holder) { holder = made; }
      queued += 1;
    }
    closeLoraSteps();
    if (origin) { openInside(origin.id); }
    statusLine(tn(queued, 'Queued {n} take, one on each checkpoint, with seed {seed}.{kept}', 'Queued {n} takes, one on each checkpoint, with seed {seed}.{kept}', { seed: seed, kept: origin ? ' ' + t('They are kept inside “{title}”.', { title: origin.title })
        : (queued > 1 && holder ? ' ' + t('The others are kept inside “{title}”.', { title: holder.title }) : '') }), 'good');
    // Back to the library, where the takes are: the editor left open looked as if nothing had happened.
    closeEditor();
  } catch (err) {
    $('steps-status').textContent = (queued ? t('Queued {queued}, then could not queue the rest:', { queued: queued }) + ' ' : t('Could not queue:') + ' ') + err.message;
    $('steps-status').className = 'status bad';
  } finally {
    $('steps-go').disabled = false;
    loadTakes();
  }
}

/* ------------------------------------------------------------------ lyrics
   A draft from a short brief, written on the engine.  It lands in the lyrics box
   even if this window was closed while it was being written. */
var WRITE = { id: null, timer: null, started: null, status: null, target: null, pendingTarget: null };

var FEEL_KEY = 'yue2.lyricfeel';

/* The choices for how the lines sound come with the page's options; the last one picked is remembered. */
function paintWriteFeel() {
  var select = $('write-feel');
  var feels = (State.options && State.options.lyric_feels) || [];
  if (!select || !feels.length) { return; }
  if (select.options.length !== feels.length) {
    var saved = null;
    try { saved = localStorage.getItem(FEEL_KEY); } catch (err) { saved = null; }
    select.innerHTML = feels.map(function (feel) {
      return '<option value="' + esc(feel.id) + '" title="' + esc(feel.hint) + '">' + esc(feel.label) + '</option>';
    }).join('');
    if (saved && feels.some(function (feel) { return feel.id === saved; })) { select.value = saved; }
  }
  var picked = feels.filter(function (feel) { return feel.id === select.value; })[0];
  if ($('write-feel-hint')) { $('write-feel-hint').textContent = picked ? picked.hint : ''; }
}

function writeTargetSections(target) {
  if (target && typeof target.getSections === 'function') {
    var own = target.getSections();
    if (Array.isArray(own) && own.length) { return own; }
  }
  if (target && typeof target.getExisting === 'function') {
    var parsed = expandSectionsOf(target.getExisting());
    if (parsed.length) { return parsed; }
  }
  return SONGPLAN.sections;
}

function openWrite(target) {
  var custom = (target && typeof target === 'object' && typeof target.onLand === 'function') ? target : null;
  WRITE.pendingTarget = custom;
  paintWriteFeel();
  if ($('write-structure-sent')) {
    if (custom) {
      $('write-structure-sent').textContent = writeTargetSections(custom).join(', ');
    } else if (State.mode === 'cover') {
      var source = currentSource();
      var isMidi = Boolean(source && source.filename && source.filename.match(/\.midi?$/i));
      var srcType = isMidi ? t('MIDI melody') : t('recorded melody');
      $('write-structure-sent').textContent = t('Fitting {srcType} ({value})', { srcType: srcType, value: SONGPLAN.sections.join(', ') });
    } else {
      $('write-structure-sent').textContent = SONGPLAN.sections.join(', ');
    }
  }
  paintWriteCaution(custom);
  $('write-modal').classList.remove('hidden');
  if (!WRITE.id) { $('write-status').textContent = ''; }
  $('write-brief').focus();
}

/* A warning a target asks the Write lyrics window to show (Jam: new words need Plan & Roll), and where the structure
   comes from.  Made here rather than in the page, so a page loaded before this script still gets it. */
function paintWriteCaution(target) {
  var box = $('write-caution');
  if (!box) {
    var anchor = $('write-brief') && $('write-brief').closest('.field');
    if (!anchor) { return; }
    box = document.createElement('div');
    box.id = 'write-caution';
    box.className = 'write-caution hidden';
    box.setAttribute('role', 'note');
    anchor.parentNode.insertBefore(box, anchor);
  }
  var text = target && target.caution ? String(target.caution) : '';
  box.textContent = text;
  box.classList.toggle('hidden', !text);
  var hint = $('write-structure-sent') && $('write-structure-sent').nextElementSibling;
  if (hint && hint.classList.contains('hint')) {
    if (!hint.dataset.own) { hint.dataset.own = hint.textContent; }
    hint.textContent = target ? t('From the section tags in the lyrics box. The draft follows them.') : hint.dataset.own;
  }
}

function closeWrite() {
  $('write-modal').classList.add('hidden');
}

function setWriting(on) {
  $('write-go').disabled = on;
  $('write-stop').classList.toggle('hidden', !on);
  ['lyrics-write', 'lyrics-modal-write'].forEach(function (wid) {
    var btn = $(wid);
    if (!btn) { return; }
    btn.textContent = on ? t('Drafting…') : t('Write lyrics');
    btn.classList.toggle('active', on);
  });
  if (!on) {
    var box = $('lyrics-write-job');
    if (box && !box.classList.contains('bad')) {
      box.classList.add('hidden');
    }
  }
}

function writeStatus(text, tone) {
  $('write-status').textContent = text;
  $('write-status').className = 'status' + (tone ? ' ' + tone : '');
}

async function doWrite() {
  var brief = $('write-brief').value.trim();
  if (!brief) { writeStatus(t('Say in a few words what the song is about.'), 'bad'); $('write-brief').focus(); return; }
  var target = WRITE.pendingTarget;
  var existing = target && typeof target.getExisting === 'function' ? target.getExisting() : $('lyrics').value;
  if (String(existing || '').trim() && !await confirmModal({
    title: t('Replace lyrics'),
    message: t('The draft will replace the lyrics in the box. Write it?'),
    confirmText: t('Write lyrics'),
    danger: true
  })) { return; }
  var styleText = (target && typeof target.getStyle === 'function') ? target.getStyle() : $('style').value;
  var sections = writeTargetSections(target);
  try {
    var draft = await api('/api/lyrics', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ brief: brief, style: styleText, sections: sections, lines: Number($('write-lines').value) || 6, feel: $('write-feel') ? $('write-feel').value : undefined })
    });
    WRITE.id = draft.id;
    WRITE.started = Date.now();
    WRITE.status = draft.status || 'queued';
    WRITE.target = target;
    setWriting(true);
    writeStatus(t('Waiting for the engine… The words land in the lyrics box.'));
    statusLine(t('Drafting lyrics… The words land in the lyrics box.'), 'wait');
    paintWriteJob(State.currentJob, []);
    closeWrite();      // the progress is shown beside the lyrics box now
    clearTimeout(WRITE.timer);
    WRITE.timer = setTimeout(pollWrite, 1500);
  } catch (err) {
    writeStatus(t('Could not start: {message}', { message: err.message }), 'bad');
  }
}

async function pollWrite() {
  if (!WRITE.id) { return; }
  var draft;
  try {
    draft = await api('/api/lyrics/' + WRITE.id);
  } catch (err) {
    WRITE.id = null;
    WRITE.started = null;
    WRITE.target = null;
    setWriting(false);
    var errText = t('Lost the draft: {message}', { message: err.message });
    writeStatus(errText, 'bad');
    statusLine(errText, 'bad');
    showWriteError(errText);
    return;
  }
  WRITE.status = draft.status;
  if (draft.status === 'done' || draft.status === 'failed') {
    WRITE.id = null;
    WRITE.started = null;
    setWriting(false);
    if (draft.status === 'done') {
      var box = $('lyrics-write-job');
      if (box) { box.classList.add('hidden'); box.classList.remove('bad'); }
      landDraft(draft);
    } else {
      WRITE.target = null;
      var msg = draft.error === 'cancelled' ? t('Stopped drafting lyrics.') : (t('Could not write the lyrics: {error}', { error: tr(draft.error) }));
      writeStatus(msg, 'bad');
      statusLine(msg, 'bad');
      showWriteError(msg);
    }
    return;
  }
  var statusMsg = draft.status === 'running' ? t('Writing lyrics…')
    : t('Waiting for the engine… The words land in the lyrics box.');
  writeStatus(statusMsg);
  paintWriteJob(State.currentJob, []);
  WRITE.timer = setTimeout(pollWrite, 2000);
}

function landDraft(draft) {
  var target = WRITE.target;
  WRITE.target = null;
  var modalOpen = Boolean($('lyrics-modal') && !$('lyrics-modal').classList.contains('hidden'));
  if (target) {
    target.onLand(draft.lyrics);
    if (modalOpen && _lyricsTarget) {
      $('lyrics-big').value = draft.lyrics;
      syncLyricsResetButton();
      updateLyricsCount();
    }
    closeWrite();
    writeStatus('');
    return;
  }
  $('lyrics').value = draft.lyrics; paintSongPlan();
  if (modalOpen && !_lyricsTarget) {
    $('lyrics-big').value = draft.lyrics;
    updateLyricsCount();
  }
  if (!$('title').value.trim() && draft.title) { $('title').value = draft.title; }
  State.formEdited = true;
  $('lyrics').dispatchEvent(new Event('input'));
  saveForm();
  closeWrite();
  writeStatus('');
  var nextStep = State.mode === 'cover' ? t('then Create cover.') : t('then Write score plan.');
  if (draft.warning) {
    statusLine(t('Draft lyrics are in the box ({warning}). Read them and make them yours, {nextStep}', { warning: tr(draft.warning), nextStep: nextStep }), 'bad');
  } else {
    statusLine(t('Draft lyrics are in the box. Read them and make them yours, {nextStep}', { nextStep: nextStep }), 'good');
  }
}

async function stopWrite() {
  if (!WRITE.id) { return; }
  var stageEl = $('lyrics-write-stage');
  if (stageEl) { stageEl.textContent = t('Stopping…'); }
  writeStatus(t('Stopping…'));
  statusLine(t('Stopping lyrics draft…'), 'wait');
  try { await api('/api/lyrics/' + WRITE.id + '/cancel', { method: 'POST' }); } catch (err) { /* the poll reports it */ }
}

/* ------------------------------------------------ hum to song
   A recording's tune made into a whole song: the planner writes it with the tune held in every
   chorus (or verse), in the tune's own key and tempo.  The words in the lyrics box come with it,
   and their sections are the song's structure; with none, the structure chosen here. */
/* The tune is the recording's own score: the box's, edited or not, while the box holds it, and
   otherwise the stored transcription.  A take's plan in the box is a whole song, not the tune. */
function expandBoxIsTune(source) {
  return Boolean(source) && Selection.boxKind === 'source' && Selection.boxId === source.id;
}

/* The sections a plan follows, as the server reads them (lyrics.plan_names): known tags in
   order, a verse number dropped, and Instrumental played as an interlude. */
var EXPAND_TAGS = ['verse', 'chorus', 'bridge', 'intro', 'outro', 'pre-chorus', 'interlude'];
function expandSectionsOf(words) {
  var out = [];
  (words || '').split('\n').forEach(function (line) {
    var found = line.trim().match(/^\[\s*([A-Za-z -]+?)\s*(?:\d+)?\s*\]$/);
    if (!found) { return; }
    var name = found[1].trim().toLowerCase();
    if (name === 'instrumental') { name = 'interlude'; }
    if (EXPAND_TAGS.indexOf(name) < 0) { return; }
    out.push(name.replace(/(^|-)([a-z])/g, function (all, dash, letter) { return dash + letter.toUpperCase(); }));
  });
  return out;
}

async function openExpandModal() {
  var source = currentSource();
  var motifAbc = expandBoxIsTune(source) ? $('abc').value.trim() : '';
  if (!motifAbc && source && source.has_score) {
    try {
      var full = await api('/api/sources/' + source.id);
      motifAbc = (full.abc || '').trim();
    } catch (err) {
      console.warn('Could not fetch source score:', err);
    }
  }

  if (!motifAbc) {
    if (source && !source.has_score) {
      statusLine(t('This recording has not been transcribed yet. Transcribe it first.'), 'bad');
      return;
    }
    statusLine(t('There is no tune to make a song from yet. Transcribe a recording first.'), 'bad');
    return;
  }

  var keyMatch = motifAbc.match(/^K:\s*([^\n\r]+)/m);
  var bpmMatch = motifAbc.match(/^Q:\s*1\/4\s*=\s*(\d+)/m);
  if ($('expand-motif-summary')) {
    $('expand-motif-summary').textContent = t('Your tune: {value} · {value2} BPM', { value: keyMatch ? keyMatch[1].trim() : 'C', value2: bpmMatch ? bpmMatch[1] : '120' });
  }
  var words = ($('lyrics') ? $('lyrics').value : '').trim();
  // A tune played on an instrument has nothing to sing without words of its own.
  var needsWords = Boolean(source && source.instrument) && !words;
  // With words in the box their sections are the structure, so they are shown in place of the
  // menu: a menu that cannot be used should not look as if it could.
  var fromWords = expandSectionsOf(words);
  if ($('expand-preset')) {
    $('expand-preset').classList.toggle('hidden', Boolean(words) || needsWords);
    $('expand-preset').disabled = Boolean(words);
  }
  if ($('expand-structure-words')) {
    $('expand-structure-words').classList.toggle('hidden', !words);
    $('expand-structure-words').textContent = fromWords.length ? fromWords.join(', ') : t('No sections in the lyrics');
  }
  if ($('expand-preset-hint')) {
    $('expand-preset-hint').textContent = words
      ? t('From the lyrics in the box. Change their sections to change it.')
      : needsWords ? t('Comes from the lyrics, once they are written.')
      : t('No lyrics in the box, so the song is planned without words.');
  }
  if ($('expand-voice')) {
    var voice = '';
    try { voice = localStorage.getItem('yue2.expandVoice') || ''; } catch (e) { /* no storage */ }
    if (voice === 'male' || voice === 'female') { $('expand-voice').value = voice; }
  }
  if ($('expand-status')) {
    $('expand-status').textContent = needsWords
      ? t('This tune was played on an instrument, so it needs words to sing. Write lyrics first.') : '';
    $('expand-status').className = needsWords ? 'status bad' : 'status';
  }
  if ($('expand-go')) { $('expand-go').disabled = needsWords; }
  $('expand-modal').classList.remove('hidden');
}

function closeExpandModal() {
  $('expand-modal').classList.add('hidden');
}

async function doExpandToSong() {
  var source = currentSource();
  var role = $('expand-role') ? $('expand-role').value : 'chorus';
  var voice = $('expand-voice') ? $('expand-voice').value : 'male';
  try { localStorage.setItem('yue2.expandVoice', voice); } catch (e) { /* no storage */ }
  var style = ($('expand-style') ? $('expand-style').value.trim() : '') || ($('style') ? $('style').value.trim() : '');
  var title = ($('title') ? $('title').value.trim() : '') || (source ? t('{title} (Full Song)', { title: source.title }) : '');

  if ($('expand-status')) {
    $('expand-status').textContent = t('Queuing the plan…');
    $('expand-status').className = 'status wait';
  }
  if ($('expand-go')) { $('expand-go').disabled = true; }

  try {
    var res = await api('/api/composer/expand', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source_id: source ? source.id : null,
        abc: expandBoxIsTune(source) ? ($('abc').value.trim() || null) : null,
        preset: $('expand-preset') ? $('expand-preset').value : 'standard',
        role: role,
        voice: voice,
        style: style,
        title: title,
        lyrics: $('lyrics') ? $('lyrics').value : '',
        space_id: targetSpaceId()
      })
    });
    closeExpandModal();
    setSelection({ formTakeId: res.take_id, boxKind: 'none', boxId: null, awaiting: res.take_id });
    editorAfterPlan();
    if (typeof loadTakes === 'function') { await loadTakes(); }
    statusLine(t('Making a cover with your tune ({bars} bars) in every {section}, in {key} at {bpm} BPM{value}: the plan first, then the render.', { bars: res.bars, section: res.section, key: res.key, bpm: res.bpm, value: !res.octaves ? '' : res.octaves > 0
      ? tn(Math.abs(res.octaves), ', moved {n} octave up', ', moved {n} octaves up')
      : tn(Math.abs(res.octaves), ', moved {n} octave down', ', moved {n} octaves down') }), 'good');
  } catch (err) {
    if ($('expand-status')) {
      $('expand-status').textContent = t('Could not plan it: {value}', { value: err.message || err });
      $('expand-status').className = 'status bad';
    }
    if ($('expand-go')) { $('expand-go').disabled = false; }
  }
}

/* ---------------------------------------------------------------- identities
   A folder of songs (an artist, a genre, a few similar artists), prepared for
   training a style LoRA.  The folder is only read;
   the app keeps its own copies, and the review happens here, song by song. */
var IDENTITY = { view: 'list', id: null, data: null, open: {}, timer: null, browse: null };
var STEP_NAMES_ALL = [['vocals_state', 'Vocal'], ['score_state', t('Key & tempo')], ['lyrics_state', t('Lyrics')], ['style_state', t('Style')]];
var STEP_NAMES = STEP_NAMES_ALL;
var STEP_MARKS = { none: '', queued: '· ' + t('queued'), running: '…', done: '✓', failed: '✕' };

function getIdentityModal() { return $('identities-modal') || $('personas-modal'); }
function getIdentityHeading() { return $('identities-heading') || $('personas-heading'); }
function getIdentityBack() { return $('identities-back') || $('personas-back'); }
function getIdentityClose() { return $('identities-close') || $('personas-close'); }
function getIdentityBody() { return $('identities-body') || $('personas-body'); }

function openIdentities() {
  closeBrandMenu();
  var modal = getIdentityModal();
  if (modal) { modal.classList.remove('hidden'); }
  document.body.style.overflow = 'hidden';
  return showIdentityList();       // awaitable, so a corpus shown next is not painted over by the list arriving late
}
var openPersonas = openIdentities;

function closeIdentities() {
  var modal = getIdentityModal();
  if (modal) {
    modal.classList.add('hidden');
    // Hidden, a song under review would play on with no way to stop it.
    Array.prototype.forEach.call(modal.querySelectorAll('audio'), function (audio) { audio.pause(); });
  }
  document.body.style.overflow = '';
  clearTimeout(IDENTITY.timer);
  IDENTITY.timer = null;
  loadVocalIdentities();
}
var closePersonas = closeIdentities;

/* ------------------------------------------------ the LoRAs alone
   With no training (the yue2.cpp engine, or training switched off) there is no corpus to make, analyse or train, so
   the Corpora window lists the style LoRAs installed instead: import one, look through the styles it learned (using
   one in a new song, or keeping it as a style), download it to share, or delete it. */
function loraLibraryItems() {
  return loraCatalogue().slice().sort(function (a, b) {
    return String(a.title || loraLabel(a.name)).toLowerCase().localeCompare(String(b.title || loraLabel(b.name)).toLowerCase());
  });
}

/* Yours (trained here, or brought in with Import LoRA) or someone else's (the Starter Pack, or a file put in the LoRA
   folder by hand): the note's group says which, as the picker's groups do. */
function loraIsYours(item) {
  return Boolean(corpusLoras()[item.name]) || item.family === 'Your corpora' || item.family === 'Installed';
}

function loraCardHtml(item) {
  var styles = (item.styles || []).length;
  return '<div class="identity-card persona-card lora-card" data-lora-card="' + esc(item.name) + '" data-filter="' +
      esc(((item.title || '') + ' ' + item.name + ' ' + (item.trigger || '')).toLowerCase()) + '">' +
    '<div class="card-main">' +
      '<div class="card-head-row"><strong>' + esc(item.title || loraLabel(item.name)) + '</strong>' + loraKindPillHtml(item.kind) + '</div>' +
      '<span class="muted">' + (item.trigger ? t('trigger') + ' <code>' + esc(item.trigger) + '</code>' : esc(item.name)) +
        (styles ? ' · ' + tn(styles, '{n} learned style', '{n} learned styles') : '') + '</span>' +
    '</div></div>';
}

function loraSectionHtml(heading, hint, items) {
  if (!items.length) { return ''; }
  return '<h3 class="lora-section-head">' + esc(heading) + ' <span class="muted">' + items.length + '</span></h3>' +
    (hint ? '<p class="muted small lora-section-hint">' + esc(hint) + '</p>' : '') +
    '<div class="identity-cards persona-cards">' + items.map(loraCardHtml).join('') + '</div>';
}

function thirdPartyLorasHtml(items) {
  return loraSectionHtml(t('Third-party LoRAs'), t('Installed with the Starter Pack, or put in the LoRA folder by hand.'),
    items.filter(function (item) { return !loraIsYours(item); }));
}

function showLoraLibrary() {
  IDENTITY.view = 'loras';
  IDENTITY.id = null;
  IDENTITY.lora = null;
  var heading = getIdentityHeading();
  if (heading) { heading.textContent = t('Corpora'); }
  var back = getIdentityBack();
  if (back) { back.classList.add('hidden'); }
  var body = getIdentityBody();
  if (!body) { return; }
  var items = loraLibraryItems();
  body.innerHTML =
    '<p class="identity-intro persona-intro">' + t('The style LoRAs installed. Making and training a corpus need the ComfyUI engine with its trainer; here you can import a LoRA someone shared, look through the styles it learned, and delete one.') + '</p>' +
    '<div class="row grid-toolbar">' +
    '<button id="identity-import" class="ghost" title="' + t('Add a LoRA someone shared: the zip from their Download LoRA, or a .safetensors file') + '">' + t('Import LoRA') + '</button>' +
    '<input id="identity-import-file" type="file" accept=".zip,.safetensors" class="hidden">' +
    '<span id="identity-import-status" class="status"></span>' +
    '<input id="identity-filter" class="grid-filter" type="search" placeholder="' + esc(t('Filter LoRAs…')) + '" aria-label="' + esc(t('Filter LoRAs…')) + '"></div>' +
    (items.length
      ? loraSectionHtml(t('Your LoRAs'), t('Trained here, or brought in with Import LoRA.'), items.filter(loraIsYours)) + thirdPartyLorasHtml(items)
      : '<p class="muted">' + t('No style LoRAs are installed yet.') + '</p>');
  var filter = $('identity-filter');
  if (filter) {
    filter.addEventListener('input', function () {
      var q = filter.value.trim().toLowerCase();
      Array.prototype.forEach.call(body.querySelectorAll('[data-lora-card]'), function (card) {
        card.classList.toggle('hidden', Boolean(q && (card.getAttribute('data-filter') || '').indexOf(q) < 0));
      });
    });
  }
}

function showLoraDetail(name) {
  var item = loraLibraryItems().filter(function (entry) { return entry.name === name; })[0];
  if (!item) { showLoraLibrary(); return; }
  IDENTITY.view = 'lora';
  IDENTITY.lora = name;
  var heading = getIdentityHeading();
  if (heading) { heading.textContent = item.title || loraLabel(item.name); }
  var back = getIdentityBack();
  if (back) { back.classList.remove('hidden'); back.textContent = trainingAvailable() ? t('All corpora') : t('All LoRAs'); }
  var body = getIdentityBody();
  if (!body) { return; }
  var styles = item.styles || [];
  var facts = [esc(item.name)];
  if (item.trigger) { facts.push(t('trigger') + ' <code>' + esc(item.trigger) + '</code>'); }
  if (item.family) { facts.push(esc(item.family)); }
  body.innerHTML =
    '<div class="lora-detail-head"><p class="muted">' + facts.join(' · ') + ' ' + loraKindPillHtml(item.kind) + '</p>' +
    (item.description ? '<p>' + esc(item.description) + '</p>' : '') +
    '<div class="row">' +
      '<a class="chip action" href="/api/loras/' + encodeURIComponent(item.name) + '/download" title="' + t('This LoRA and its note, learned styles included, in one zip to give to someone else') + '">' + t('Download LoRA') + '</a>' +
      '<button type="button" class="ghost danger" data-lora-delete="' + esc(item.name) + '">' + t('Delete LoRA') + '</button>' +
      '<span id="lora-library-status" class="status"></span>' +
    '</div></div>' +
    (styles.length
      ? '<h3 class="lora-styles-head">' + tn(styles.length, '{n} learned style', '{n} learned styles') + '</h3>' +
        '<p class="muted">' + t('What it was trained on, song by song. Use one in a new song with this LoRA, or keep it in the style list.') + '</p>' +
        '<div class="lora-style-rows">' + styles.map(function (style, index) {
          var prompt = loraStylePrompt(style);
          return '<div class="lora-style-row">' +
            '<div class="lora-style-text"><strong>' + esc(style.title || t('Style {n}', { n: index + 1 })) + '</strong>' +
              (style.key ? ' <span class="muted">' + esc(style.key) + '</span>' : '') +
              '<div class="muted small">' + esc(prompt) + '</div></div>' +
            '<div class="row"><button type="button" class="ghost" data-lora-use="' + index + '" title="' + t('Open a new song with this LoRA and this style in its Style box') + '">' + t('Use in a new song') + '</button>' +
            '<button type="button" class="ghost" data-lora-keep="' + index + '" title="' + t('Keep this style in the style list, to use for any song or cover') + '">' + t('Save as a style') + '</button></div>' +
          '</div>';
        }).join('') + '</div>'
      : '<p class="muted">' + t('This LoRA came with no learned styles: start a song with it from the Style LoRA picker in the editor.') + '</p>');
}

async function loraLibraryClick(target) {
  var card = target.closest('[data-lora-card]');
  if (card) { showLoraDetail(card.dataset.loraCard); return true; }
  var item = IDENTITY.lora ? loraLibraryItems().filter(function (entry) { return entry.name === IDENTITY.lora; })[0] : null;
  var use = target.closest('[data-lora-use]');
  var keep = target.closest('[data-lora-keep]');
  var style = item && (use || keep) ? (item.styles || [])[Number((use || keep).dataset[use ? 'loraUse' : 'loraKeep'])] : null;
  if (use && style) {
    closeIdentities();
    await newTake('song');
    if (editorOpen() && $('style-lora') && $('style')) {
      $('style-lora').value = item.name;
      $('style-lora').dispatchEvent(new Event('change', { bubbles: true }));
      applyLoraStyle(loraStylePrompt(style), item.trigger || '');
    }
    return true;
  }
  if (keep && style) {
    if (await saveStyleAs(tidyStyle(loraStylePrompt(style)), style.title || '')) {
      keep.textContent = t('Saved');
      keep.disabled = true;
    }
    return true;
  }
  var del = target.closest('[data-lora-delete]');
  if (del && item) {
    var label = item.title || loraLabel(item.name);
    if (!await confirmModal({
      title: t('Delete LoRA'),
      message: t('Delete {label}?\n\n{name} and its note are removed from models/loras. Takes made with it keep their audio but cannot be rendered with it again.', { label: label, name: item.name }),
      confirmText: t('Delete'),
      danger: true
    })) { return true; }
    try {
      await api('/api/loras/' + encodeURIComponent(item.name), { method: 'DELETE' });
      if ($('style-lora') && $('style-lora').value === item.name) {
        $('style-lora').value = '';
        $('style-lora').dispatchEvent(new Event('change', { bubbles: true }));
      }
      await pollState();
      showLoraLibrary();
    } catch (err) {
      var said = $('lora-library-status');
      if (said) { said.textContent = err.message; said.className = 'status bad'; }
    }
    return true;
  }
  return false;
}

async function showIdentityList() {
  if (State.options && !trainingAvailable()) { showLoraLibrary(); return; }
  IDENTITY.view = 'list';
  IDENTITY.id = null;
  clearTimeout(IDENTITY.timer);
  var heading = getIdentityHeading();
  if (heading) { heading.textContent = t('Corpora'); }
  var back = getIdentityBack();
  if (back) { back.classList.add('hidden'); }
  var list = [];
  try { list = await api('/api/identities'); } catch (err) {
    try { list = await api('/api/personas'); } catch (e) { list = []; }
  }
  var body = getIdentityBody();
  if (!body) { return; }
  // The LoRAs that are not a corpus here: yours (imported, or one whose corpus has gone) beside the corpora, and
  // others' in a section of their own.  One trained here opens through its corpus, so it is not listed twice.
  var mine = corpusLoras();
  var LOOSE = { all: loraLibraryItems().filter(function (item) { return !mine[item.name]; }) };
  LOOSE.yours = LOOSE.all.filter(loraIsYours);
  body.innerHTML =
    '<p class="identity-intro persona-intro">' + t('A corpus is a folder of recordings, prepared as a training set. Point at a folder: the app separates each vocal, finds its key and tempo, and drafts its lyrics for you to check. Then export the set and train it{value}.', { value: trainingAvailable() ? ' ' + t('— here, or anywhere else') : ' ' + t('with the trainer of your choice') }) + '</p>' +
    '<div class="row grid-toolbar"><button id="identity-new" class="ghost">' + t('New corpus') + '</button>' +
    '<button id="identity-import" class="ghost" title="' + t('Add a LoRA someone shared: the zip from their Download LoRA, or a .safetensors file') + '">' + t('Import LoRA') + '</button>' +
    '<input id="identity-import-file" type="file" accept=".zip,.safetensors" class="hidden">' +
    '<span id="identity-import-status" class="status"></span>' +
    '<input id="identity-filter" class="grid-filter" type="search" placeholder="' + esc(t('Filter corpora…')) + '" aria-label="' + esc(t('Filter corpora')) + '"></div>' +
    '<h3 class="lora-section-head">' + t('Your corpora and LoRAs') + '</h3>' +
    '<div class="identity-cards persona-cards">' + list.map(function (item) {
      var inc = Number(item.included) || 0;
      var total = Number(item.songs) || 0;
      var complete = total > 0 && inc >= total;
      var pct = total > 0 ? Math.min(100, Math.round((inc / total) * 100)) : 0;
      var words = String(item.name || '?').trim().split(/\s+/);
      var initials = (words.length > 1 ? words[0][0] + words[1][0] : String(item.name || '?').slice(0, 2)).toUpperCase();
      // The dot and the word are always here and shown by the card's class: the poll marks
      // a card rather than redrawing the list, which would move it out from under a click.
      return '<div class="identity-card persona-card" data-identity="' + esc(item.id) + '" data-persona="' + esc(item.id) + '" data-complete="' + (complete ? 'true' : 'false') + '" data-filter="' + esc((item.name + ' ' + (item.trigger_word || '')).toLowerCase()) + '">' +
        '<span class="corpus-avatar" aria-hidden="true">' + esc(initials) + '</span>' +
        '<div class="card-main">' +
          '<div class="card-head-row">' +
            '<strong><span class="corpus-dot" aria-hidden="true"></span>' + esc(item.name) + '</strong>' +
            '<span class="corpus-ratio">' + inc + '/' + total + '</span>' +
          '</div>' +
          '<span class="muted">' + t('trigger') + ' <code>' + esc(item.trigger_word) + '</code> · ' +
          t('{included} of {songs} songs', { included: inc, songs: total }) + (item.exported_at ? ' · ' + t('exported') : '') + '</span>' +
          '<span class="corpus-preparing">' + t('preparing…') + '</span>' +
        '</div>' +
        '<span class="corpus-progress" aria-hidden="true"><span style="width:' + pct + '%"></span></span>' +
      '</div>';
    }).join('') + LOOSE.yours.map(loraCardHtml).join('') + '</div>' + thirdPartyLorasHtml(LOOSE.all);
  var cFilter = $('identity-filter');
  if (cFilter) {
    cFilter.addEventListener('input', function () {
      var q = cFilter.value.trim().toLowerCase();
      Array.prototype.forEach.call(body.querySelectorAll('.identity-card[data-identity], .identity-card[data-lora-card]'), function (card) {
        var hay = card.getAttribute('data-filter') || '';
        card.classList.toggle('hidden', Boolean(q && hay.indexOf(q) < 0));
      });
    });
  }
  paintCorpusCards();
}

/* Which corpora are being prepared, said on their own cards.  The top bar's badge knows it
   already, but it shows one corpus and this screen may hold a dozen: whoever is looking at
   the cards is looking here.  Marking rather than redrawing keeps clicks and the scroll
   where they were, and the progress comes from the poll that is already running. */
function paintCorpusCards() {
  var cards = document.querySelectorAll('.identity-card[data-identity]');
  Array.prototype.forEach.call(cards, function (card) {
    var item = (State.corpusProgress || {})[card.getAttribute('data-identity')];
    var busy = Boolean(item && item.busy);
    card.classList.toggle('busy', busy);
    if (busy) {
      card.title = t('{name}: {done} of {total} songs settled, still working.', { name: esc(item.name), done: item.done, total: item.total });
    } else if (card.title) {
      card.removeAttribute('title');
    }
  });
}
var showPersonaList = showIdentityList;

function triggerFrom(name) {
  return String(name || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 24);
}

async function showIdentityNew() {
  IDENTITY.view = 'new';
  var heading = getIdentityHeading();
  if (heading) { heading.textContent = t('New corpus'); }
  var back = getIdentityBack();
  if (back) { back.classList.remove('hidden'); }
  var body = getIdentityBody();
  if (!body) { return; }
  body.innerHTML =
    '<div class="identity-form persona-form">' +
      '<div class="field"><label for="pn-name">' + t('Name') + '</label><input id="pn-name" type="text" maxlength="80" placeholder="' + t('Paul Shields') + '"></div>' +
      '<div class="field"><label for="pn-trigger">' + t('Trigger word') + '</label><input id="pn-trigger" type="text" maxlength="40" placeholder="' + t('paulshields') + '">' +
        '<div class="hint">' + t('Starts every style caption, so a trained LoRA knows when to act. Letters and digits only.') + '</div></div>' +
      '<div class="field"><label for="pn-voice">' + t('Voice') + '</label><select id="pn-voice"><option value="male">' + t('male') + '</option>' +
        '<option value="female">' + t('female') + '</option><option value="">' + t('not stated') + '</option><option value="none">' + t('none') + '</option></select>' +
        '<div class="hint">' + t('None is for songs without vocals: they are not separated or listened to for words.') + '</div></div>' +
      '<div class="field"><label for="pn-desc">' + t('The sound, for every song') + '</label><input id="pn-desc" type="text" maxlength="400" ' +
        'placeholder="pop rock, electric guitars, bass, drums">' +
        '<div class="hint">' + t('Goes into each caption, with each song’s own key and tempo.') + '</div></div>' +
      '<div class="field wide"><label>' + t('Folder of songs') + '</label><div id="pn-folder" class="folder-pick"></div>' +
        '<div class="hint">' + t('Only read: nothing in it is changed.') + '</div></div>' +
      '<label class="check wide"><input id="pn-consent" type="checkbox"> ' + t('I have the right to train on these recordings.') + '</label>' +
      '<div class="wide row" style="margin-top:10px"><button id="pn-scan" class="ghost">' + t('Scan the folder') + '</button>' +
        '<span id="pn-status" class="status"></span></div>' +
    '</div>';
  $('pn-name').addEventListener('input', function () {
    if (!$('pn-trigger').dataset.touched) { $('pn-trigger').value = triggerFrom($('pn-name').value); }
  });
  $('pn-trigger').addEventListener('input', function () { $('pn-trigger').dataset.touched = '1'; });
  browseFolder(null);
  $('pn-name').focus();
}
var showPersonaNew = showIdentityNew;

async function browseFolder(path) {
  var host = $('pn-folder');
  try {
    var data = await api('/api/import/browse' + (path ? '?path=' + encodeURIComponent(path) : ''));
    IDENTITY.browse = data;
    // Up a level, and from the top of an import folder back to the list of them: the
    // server gives no parent there, and without this the only way back was to close
    // the window and start again. It sits in the header, apart from the folders, and
    // the header stays in view while the list scrolls.
    var back = data.parent ? '<button class="folder-back" data-folder="' + esc(data.parent) + '">\u2190 ' + t('up') + '</button>'
      : '<button class="folder-back" data-folder="">' + t('← all folders') + '</button>';
    var html = data.path ? '<div class="here"><span>' + esc(data.path) + ' · ' +
      tn(data.songs, '{n} song here', '{n} songs here') + '</span>' + back + '</div>' : '';
    html += data.folders.map(function (folder) {
      // The list of import folders shows them whole; inside one, a folder is its own
      // name. Windows paths use backslashes, which a split on "/" never found.
      var name = data.path ? folder.split(/[\\/]/).filter(Boolean).pop() || folder : folder;
      return '<button data-folder="' + esc(folder) + '">▸ ' + esc(name) + '</button>';
    }).join('');
    if (!data.path && !data.folders.length) { html = '<div class="here">' + t('No import folders are mounted. See the README.') + '</div>'; }
    host.innerHTML = html;
  } catch (err) {
    host.innerHTML = '<div class="here">' + esc(err.message) + '</div>';
  }
}

async function scanNewIdentity() {
  var status = $('pn-status');
  var folder = IDENTITY.browse && IDENTITY.browse.path;
  if (!folder) { status.textContent = t('Open the folder that holds the songs.'); status.className = 'status bad'; return; }
  if (!$('pn-consent').checked) { status.textContent = t('Confirm that the voice is yours, or that you have permission.'); status.className = 'status bad'; return; }
  status.textContent = t('Scanning…');
  status.className = 'status';
  $('pn-scan').disabled = true;
  try {
    var made = await api('/api/identities', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: $('pn-name').value.trim() || t('My voice'), trigger_word: $('pn-trigger').value || triggerFrom($('pn-name').value) || 'myvoice',
        voice: $('pn-voice').value, description: $('pn-desc').value, folder: folder, consent: true })
    });
    showIdentity(made.id, made);
  } catch (err) {
    status.textContent = err.message;
    status.className = 'status bad';
    $('pn-scan').disabled = false;
  }
}
var scanNewPersona = scanNewIdentity;

function stepChips(song) {
  // A corpus without vocals has no vocal to separate, and its lyrics are section tags.
  var names = IDENTITY.data && IDENTITY.data.vocalless
    ? [['score_state', t('Key & tempo')], ['lyrics_state', t('Sections')], ['style_state', t('Style')]] : STEP_NAMES_ALL;
  return names.map(function (step) {
    var state = song[step[0]] || 'none';
    return '<span class="step ' + state + '">' + step[1] + (STEP_MARKS[state] ? ' ' + STEP_MARKS[state] : '') + '</span>';
  }).join('');
}

function identitySummary(data) {
  var sum = data.summary;
  return '<span>' + t('<strong>{included}</strong> of {songs} songs included · {minutes} min', { included: sum.included, songs: sum.songs, minutes: sum.minutes }) + '</span>' +
    '<span>' + sum.analysed + ' analysed' + (data.vocalless ? '' : ' ' + t('· {checked} lyrics checked', { checked: sum.checked })) + '</span>' +
    '<span class="muted">' + t('trigger') + ' <code>' + esc(data.trigger_word) + '</code> · ' + esc(data.vocalless ? t('no vocals') : (data.voice || t('voice not stated'))) +
    ' · ' + esc(data.description || t('no description')) + '</span>';
}
var personaSummary = identitySummary;

function songRow(song) {
  var detail = IDENTITY.open[song.id]
    ? '<tr class="identity-detail persona-detail" data-detail="' + song.id + '"><td colspan="5">' + songDetail(song) + '</td></tr>' : '';
  return '<tr data-song="' + song.id + '"' + (song.include ? '' : ' class="off"') + '>' +
    '<td><input type="checkbox" data-include="' + song.id + '"' + (song.include ? ' checked' : '') +
      (song.too_long ? ' disabled title="' + t('Too long to analyse: split it into tracks first') + '"' : ' title="' + t('Include in the training set') + '"') + '></td>' +
    // A track cut from an album is stored by its full path; its name is enough here.
    '<td>' + esc(song.title) + '<span class="file">' + esc(String(song.file).split('/').pop()) + '</span>' +
      (song.flag ? '<span class="flag">' + esc(song.flag) + '</span>' : '') +
      (song.cue ? ' <button class="link" data-split="' + song.id + '" title="' + t('{file} says where each track starts. Each becomes a song in this corpus; the folder is not changed', { file: esc(song.cue.file) }) + '">' + t('Split into {tracks} tracks', { tracks: song.cue.tracks }) + '</button>' : '') + '</td>' +
    '<td>' + secs(song.duration) + (song.trained_to
      ? '<div class="muted" title="' + t('Songs longer than the training limit are cut for training, at the end of a section where one is near, and faded out. Its words stop there too.') + '">first ' +
        t('{time} trained', { time: secs(song.trained_to) }) + '</div>' : '') + '</td>' +
    '<td data-steps="' + song.id + '">' + stepChips(song) + '<div class="muted" data-keytempo="' + song.id + '">' +
      esc([song.key, song.tempo ? song.tempo + ' BPM' : ''].filter(Boolean).join(', ')) + '</div></td>' +
    '<td><button class="link" data-open="' + song.id + '">' + (IDENTITY.open[song.id] ? t('Close') : t('Review')) + '</button></td>' +
  '</tr>' + detail;
}

/* When both versions of a song's words were kept, a switch for which one is in use. */
function lyricsSourceRow(song) {
  var v = song.lyrics_versions;
  if (!v || !v.llm || !v.whisper) { return ''; }
  var chip = function (key, label, words) {
    return '<button type="button" class="chip' + (v.active === key ? ' active' : '') + '" data-lyrics-source="' + key +
      '" data-song="' + song.id + '" title="' + t('Use the words {value}. They go in the box, replacing what is there', { value: key === 'llm' ? t('the external model heard') : t('Whisper heard') }) + '">' + esc(label) + ' · ' + tn(words, '{n} word', '{n} words') + '</button>';
  };
  return '<div class="lyrics-source" data-for="' + song.id + '" data-active="' + esc(v.active || '') + '">' + t('Words from {chip}{chip2}', { chip: chip('llm', v.llm.model || t('the external model'), v.llm.words), chip2: chip('whisper', t('Whisper'), v.whisper.words) }) + '</div>';
}

function songDetail(song) {
  var vocalless = Boolean(IDENTITY.data && IDENTITY.data.vocalless);
  var base = '/api/identities/' + IDENTITY.id + '/songs/' + song.id + '/audio';
  var players = song.stored_path
    ? '<div class="muted">' + t('Your recording') + '</div><audio controls preload="none" src="' + base + '?which=original"></audio>' +
      (song.vocals_state === 'done' && !vocalless ? '<div class="muted">' + t('The separated vocal') + '</div><audio controls preload="none" src="' + base + '?which=vocals"></audio>' : '')
    : '<p class="muted">' + t('Press Analyse to copy this song in.') + '</p>';
  return '<div class="grid"><div>' +
      (vocalless
        ? '<div class="label-row"><label>' + t('Sections') + '</label></div>'
        : '<div class="label-row"><label>' + t('Lyrics') + (song.lyrics_state === 'done' && !song.lyrics_checked ? ' <span class="muted">' + t('(a draft)') + '</span>' : '') +
          '</label><label class="check"><input type="checkbox" data-checked="' + song.id + '"' + (song.lyrics_checked ? ' checked' : '') + '> ' + t('checked') + '</label></div>' +
          lyricsSourceRow(song)) +
      '<textarea data-lyrics="' + song.id + '" spellcheck="false" placeholder="[Verse]&#10;...">' + esc(song.lyrics || '') + '</textarea>' +
      '<div class="row" style="margin-top:6px"><button class="ghost" data-save="' + song.id + '">' + t('Save') + '</button>' +
      (song.lyrics_state === 'done' && !vocalless && IDENTITY.data && IDENTITY.data.external_llm
        ? '<button class="ghost" data-redraft="' + song.id + '" title="' + t('Draft the lyrics again from what was heard: the same words, with the sections marked afresh. Replaces what is in the box') + '">' + t('Redraft') + '</button>'
        : '') +
      '<span class="status" data-saved="' + song.id + '"></span></div>' +
    '</div><div>' + players +
      '<div class="field" style="margin:10px 0 0"><label for="pd-' + song.id + '">' + t('This song’s sound') + '</label>' +
      '<input id="pd-' + song.id + '" type="text" maxlength="400" data-description="' + song.id + '" value="' + esc(song.description || '') + '" ' +
      'placeholder="' + esc((IDENTITY.data && IDENTITY.data.description) || 'the corpus\u2019s description') + '">' +
      '<div class="hint">' + t('Only where it differs from the rest, say stripped back or acoustic. Blank uses the corpus’s. Saved with Save.') + '</div></div>' +
      '<div class="muted" style="margin-top:8px">' + t('Style caption') + '</div><div class="caption" data-caption="' + song.id + '">' + esc(song.caption) + '</div>' +
      (song.style_hint ? '<div class="muted" style="margin-top:8px; display:flex; justify-content:space-between; align-items:center"><span>' + t('Style suggestion') + '</span><button class="restyle" data-restyle="' + song.id + '">' + t('Re-analyse') + '</button></div><div class="caption">' + esc(song.style_hint) + '</div>' +
        '<div class="row style-hint-use" style="margin-top:6px"><button class="ghost" data-use-style="' + song.id + '" title="' + t('Open a new song with this style in its Style box') + '">' + t('Use in a new song') + '</button>' +
        '<button class="ghost" data-keep-style="' + song.id + '" title="' + t('Keep this style in the style list, to use for any song or cover') + '">' + t('Save as a style') + '</button></div>' : '<div style="margin-top:8px"><button class="restyle" data-restyle="' + song.id + '">' + t('Analyse style') + '</button></div>') +
      (song.error ? '<div class="status bad" style="margin-top:8px">' + esc(tr(song.error)) + '</div>' : '') +
    '</div></div>';
}

function renderIdentityActions(data) {
  var sum = data.summary || {};
  var included = sum.included || 0;
  var analysed = sum.analysed || 0;
  var isAnalysed = included > 0 && analysed >= included;
  var isAnalysing = Boolean(data.busy && !isAnalysed);
  var isExported = Boolean(data.exported_at);
  var isTrained = Boolean(data.lora);
  var isTraining = Boolean(State.training && State.training.identity_id === data.id);

  // Determine current active step (1: analyse, 2: export, 3: train, 4: all done)
  var nextStep = 1;
  if (isAnalysed) {
    nextStep = isExported ? 3 : 2;
  }
  if (isTrained) {
    nextStep = 4;
  }

  // 1. Analyse button
  var analyseLabel = isAnalysing ? t('Analysing…') : (isAnalysed ? t('Analysed ✓') : t('Analyse'));
  var analyseClass = 'ghost' + (isAnalysed ? ' done' : (nextStep === 1 ? ' next-step' : ''));
  var analyseTitle = isAnalysed ? t('All {included} songs analysed (click to re-analyse)', { included: included }) : t('Analyse vocals, chords, key, tempo and lyrics');

  // 2. Export button
  var isExporting = Boolean(data.exporting);
  var exportLabel = isExporting ? t('Exporting…') : (isExported ? t('Exported ✓') : t('Export training set'));
  var exportClass = 'ghost' + (isExported ? ' done' : (nextStep === 2 ? ' next-step' : ''));
  var exportDisabled = ((!isAnalysed && !isExported) || isExporting) ? ' disabled' : '';
  var exportTitle = isExported ? t('Training set exported (click to export again)') : (isAnalysed ? t('Export audio and captions for training') : t('Analyse songs first'));

  // 3. Train button (if training available)
  var trainHtml = '';
  if (trainingAvailable()) {
    var trainLabel = isTraining ? t('Training…') : (isTrained ? t('Trained ✓') : t('Train a LoRA'));
    var trainClass = 'ghost' + (isTrained ? ' done' : (nextStep === 3 ? ' next-step' : ''));
    var trainDisabled = (!isExported || isTraining || isExporting) ? ' disabled' : '';
    var trainTitle = isTrained ? t('LoRA trained ({lora}). Click to re-train.', { lora: esc(data.lora) }) : (isExported ? t('Train a dual-branch LoRA from this corpus') : t('Export the training set first'));
    trainHtml = '<span class="pipeline-sep">\u203a</span><button id="identity-train" class="' + trainClass + '"' + trainDisabled + ' title="' + trainTitle + '">' + trainLabel + '</button>';
  }

  // 4. Run all: the three, one after the other, on the server. It stays plain, so it
  // still stands out once the three have turned green.
  var runAll = data.run_all || null;
  var chaining = Boolean(runAll && ['analysing', 'exporting', 'waiting'].indexOf(runAll.stage) >= 0);
  var runAllHtml = '';
  if (trainingAvailable()) {
    var runAllBusy = chaining || isAnalysing || isExporting || Boolean(State.training);
    runAllHtml = '<button id="identity-run-all" class="ghost run-all"' + (runAllBusy ? ' disabled' : '') +
      ' title="' + t('Analyse, export and train, one after the other, without waiting for each') + '">' +
      (chaining ? t('Running all…') : t('Run all')) + '</button>';
  }

  return '<div class="identity-actions persona-actions">' +
    '<div class="identity-pipeline">' +
      '<button id="identity-analyse" class="' + analyseClass + '"' + (isAnalysing ? ' disabled' : '') + ' title="' + analyseTitle + '">' + analyseLabel + '</button>' +
      (isAnalysing && !chaining ? '<button id="identity-stop" class="ghost small" title="' + t('Stop the analysis. Finished steps are kept, and Analyse carries on from here') + '">' + t('Stop') + '</button>' : '') +
      '<span class="pipeline-sep">›</span>' +
      '<button id="identity-export" class="' + exportClass + '"' + exportDisabled + ' title="' + exportTitle + '">' + exportLabel + '</button>' +
      trainHtml + runAllHtml +
    '</div>' +
    '<div class="identity-utils">' +
      '<button id="identity-edit-open" class="ghost small">' + t('Edit') + '</button>' +
      '<button id="identity-install" class="ghost small" title="' + t('Install an external LoRA safetensors file') + '">' + t('Install a LoRA') + '</button>' +
      (data.lora ? '<button id="identity-download" class="ghost small" title="' + t('This corpus’s LoRA and its note, learned styles included, in one zip to give to someone else') + '">' + t('Download LoRA') + '</button>' : '') +
      '<button id="identity-delete" class="ghost small danger">' + t('Delete corpus') + '</button>' +
    '</div>' +
    '<input id="identity-lora-file" type="file" accept=".safetensors" class="hidden">' +
    '<span id="identity-status" class="status"></span>' +
    (isAnalysing ? '<div class="identity-working">' + identityWorking(data) + '</div>' : '') +
    (isExporting ? '<div class="identity-working">' + identityExporting(data.exporting) + '</div>' : '') +
    (isTraining ? '<div class="identity-working">' + identityTraining(State.training) + '</div>' : '') +
    identityRunAll(runAll) +
    (isTraining ? '' : identityLastRun(data)) +
  '</div>';
}

/* How the corpus's last training run ended, when it did not simply finish: when,
   why, how far it got, and, when it saved enough, a way to finish it from that
   without training again. */
function identityLastRun(data) {
  var run = data.last_run;
  if (!run) { return ''; }
  var when = function (stamp) {
    if (!stamp) { return ''; }
    var at = new Date(stamp * 1000);
    var today = at.toDateString() === new Date().toDateString();
    return ' at ' + at.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) +
      (today ? '' : ' on ' + at.toLocaleDateString([], { day: 'numeric', month: 'short' }));
  };
  if (run.state === 'failed' || run.state === 'cancelled') {
    var saved = run.saved || {};
    var why = run.state === 'cancelled' || run.error === 'cancelled' ? t('stopped') : (tr(run.error) || t('failed'));
    var after = saved.last_step ? t(', after step {last_step} of {steps}', { last_step: saved.last_step, steps: run.steps }) : '';
    return '<div class="identity-working bad">' + t('Training ended early{when}: {why}{after}.{value}', { when: when(run.finished_at), why: esc(why), after: esc(after), value: saved.finishable ? ' <button id="identity-finish-run" class="ghost small" data-run="' + esc(run.id) + '" title="' +
        t('Make what it saved the LoRA, as a finished run does, with its checkpoints under it. No GPU time.') + '">' +
        t('Finish with what it saved') + '</button>' : '' }) + '</div>';
  }
  if (run.state === 'done' && run.stage && run.stage.indexOf('finished from') === 0) {
    return '<div class="identity-working muted">' + t('The LoRA was {stage}{when}.', { stage: esc(tr(run.stage)), when: when(run.finished_at) }) + '</div>';
  }
  return '';
}

/* Where Run all has got to, with its Stop, and the songs it had to leave out. */
function identityRunAll(run) {
  if (!run) { return ''; }
  var next = { analysing: t('analysing, then export and train'), exporting: t('exporting, then train'),
               waiting: t('waiting for the engine to be free, then train') }[run.stage];
  var html = '';
  if (next) {
    html += '<div class="identity-working">' + t('Run all: {next}.', { next: next }) + ' ' +
      '<button id="identity-run-all-stop" class="ghost small" title="' + t('Stop here. Finished steps are kept') + '">' + t('Stop') + '</button></div>';
  } else if (run.stage === 'failed') {
    html += '<div class="identity-working bad">' + t('Run all stopped: {esc}', { esc: esc(tr(run.error) || t('unknown error')) }) + '</div>';
  }
  if (run.left_out && run.left_out.length && run.stage !== 'analysing') {
    html += '<div class="identity-working muted">' + t('Left out, as their analysis did not finish: {esc}.', { esc: esc(run.left_out.join(', ')) }) + '</div>';
  }
  return html;
}

/* Training, from the corpus window: what it will do, and what happens to a LoRA an
   earlier run left under the same name -- kept under a dated name, or deleted. */
async function openTrain(all) {
  var data = IDENTITY.data || {};
  var included = (data.songs || []).filter(function (song) { return song.include; }).length;
  State.trainAll = Boolean(all);
  $('train-heading').textContent = (all ? t('Run all for') + ' ' : t('Train a LoRA from') + ' ') + (data.name || t('this corpus'));
  if (all) {
    var unchecked = data.vocalless ? 0 : included - ((data.summary && data.summary.checked) || 0);
    $('train-about').textContent = tn(included, 'Analyses the {n} included song where it still needs it, writes the training set, then trains a LoRA from it, one after the other. It carries on with this page closed. A song whose analysis fails is left out, and named.{unchecked}', 'Analyses the {n} included songs where they still need it, writes the training set, then trains a LoRA from it, one after the other. It carries on with this page closed. A song whose analysis fails is left out, and named.{unchecked}', { unchecked: unchecked > 0 ? ' ' + tn(unchecked, '{n} song’s lyrics haven’t been checked: its draft is used as it is.', '{n} songs’ lyrics haven’t been checked: their drafts are used as they are.') : '' });
  } else {
    $('train-about').textContent = tn(included, 'From {n} song. It can take a long time, and the GPU is not available to the app until it finishes. Progress shows here and on the main screen, where you can stop it.', 'From {n} songs. It can take a long time, and the GPU is not available to the app until it finishes. Progress shows here and on the main screen, where you can stop it.');
  }
  $('train-go').textContent = all ? t('Run all') : t('Train');
  var previous = data.previous_lora;
  $('train-previous').classList.toggle('hidden', !previous);
  if (previous) {
    $('train-previous-label').textContent = t('This corpus already has a LoRA, trained {day}.', { day: previous.day });
    $('train-keep-text').textContent = t('Keep it, as “{keep_as}”', { keep_as: previous.keep_as });
    document.querySelector('input[name="train-previous"][value="keep"]').checked = true;
  }
  $('train-status').textContent = '';
  $('train-go').disabled = false;
  $('train-modal').classList.remove('hidden');

  // If memory appears tight, proactively ask the engine to unload any models it holds
  // from earlier renders before showing a warning, so we don't alarm the user unnecessarily.
  var gb = function (bytes) { return bytes / 1073741824; };
  var gpu = State.gpu;
  var total = (gpu && gpu.vram_total) ? gb(gpu.vram_total) : 0;
  var free = (gpu && gpu.vram_free) ? gb(gpu.vram_free) : 0;
  var isLowMemory = trainsLowMemory();
  var needsGb = isLowMemory ? 6.0 : TRAIN_NEEDS_GB;
  if (total >= needsGb && free < needsGb) {
    var note = $('train-memory');
    if (note) { note.classList.add('hidden'); }
    try {
      var res = await api('/api/engine/free', { method: 'POST' });
      if (res && res.gpu) { State.gpu = res.gpu; }
    } catch (e) {}
  }
  paintTrainMemory();
}

/* Whether a LoRA would learn from the low-memory model, which needs less of the card. */
function trainsLowMemory() {
  var about = State.about || {};
  return (about.trainModel || about.model || '').indexOf('Low memory') >= 0;
}

/* Training needs about 12.5 GB of GPU memory, measured on a 16 GB card, most of it
   while it prepares the songs, so short of that it can fail some minutes in. Said
   before it starts, and kept current while the window is open. A warning, not a
   refusal: whatever holds the memory may let go of it in time. */
var TRAIN_NEEDS_GB = 12.5;
var TRAIN_NEEDS_RAM_GB = 28.0;

function paintTrainMemory() {
  var note = $('train-memory');
  if (!note) { return; }
  var gpu = State.gpu;
  var gb = function (bytes) { return bytes / 1073741824; };
  var isLowMemory = trainsLowMemory();
  var needsGb = isLowMemory ? 6.0 : TRAIN_NEEDS_GB;
  var warnings = [];
  if (gpu && gpu.vram_total) {
    // What the engine holds itself, it lets go of before training.
    var usable = gb((gpu.vram_free || 0) + (gpu.engine_vram || 0));
    if (gb(gpu.vram_total) < needsGb) {
      warnings.push(t('This GPU has {gb} GB, and training needs about {needsGb} GB. It may run out of memory.', { gb: gb(gpu.vram_total).toFixed(1), needsGb: needsGb }));
    } else if (usable < needsGb) {
      warnings.push(t('Only {usable} GB of GPU memory is free, and training needs about {needsGb} GB. Close anything else using the GPU first, or it may run out.', { usable: usable.toFixed(1), needsGb: needsGb }));
    }
  }
  if (gpu && gpu.ram_total && gb(gpu.ram_total) < TRAIN_NEEDS_RAM_GB) {
    warnings.push(t('System RAM visible to the engine is {gb} GB, and LoRA training recommends at least 32 GB, or the OS may stop the engine mid-run.', { gb: gb(gpu.ram_total).toFixed(1) }));
  }
  var text = warnings.join(' ');
  note.textContent = text;
  note.classList.toggle('hidden', !text);
}

function closeTrain() { $('train-modal').classList.add('hidden'); }

async function runTrain() {
  var data = IDENTITY.data || {};
  var body = {};
  if (data.previous_lora) { body.previous = document.querySelector('input[name="train-previous"]:checked').value; }
  $('train-go').disabled = true;
  try {
    if (State.trainAll) {
      await api('/api/identities/' + IDENTITY.id + '/run-all', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
      });
      closeTrain();
      pollIdentity();
      return;
    }
    var started = await api('/api/identities/' + IDENTITY.id + '/train', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    });
    closeTrain();
    await pollState();
    pollIdentity();
    var note = $('identity-status');
    if (note) {
      note.textContent = t('Training {lora_name} from {songs} songs, {steps} steps.', { lora_name: started.lora_name, songs: started.songs, steps: started.steps });
      note.className = 'status good';
    }
  } catch (err) {
    $('train-status').textContent = err.message;
    $('train-status').className = 'status bad';
    $('train-go').disabled = false;
  }
}

/* How far the training of this corpus's LoRA has got. */
function identityTraining(run) {
  var job = State.currentJob && State.currentJob.kind === 'train' ? State.currentJob : null;
  var what = tr((job && (job.label || job.stage)) || run.stage) || (run.state === 'queued' ? t('Waiting for the engine') : t('Starting'));
  var steps = job && job.value && job.max ? ' \u00b7 ' + job.value + ' of ' + job.max : '';
  var progress = job && job.progress ? job.progress : run.progress;
  var pct = progress > 0 ? ', ' + Math.round(progress * 100) + '%' : '';
  var elapsed = (job && job.elapsed) || run.elapsed;
  var since = elapsed ? ' \u00b7 ' + clock(elapsed) : '';
  return t('Training {esc}: {what}{steps}{pct}{since}', { esc: esc(run.lora_name || t('the LoRA')), what: esc(what), steps: steps, pct: pct, since: since });
}

/* How far writing the training set has got. */
function identityExporting(e) {
  var since = e.since ? ' \u00b7 ' + clock(Math.max(0, Date.now() / 1000 - e.since)) : '';
  return t('Exporting the training set: “{esc}”, {Math} of {total}{since}', { esc: esc(e.song || ''), Math: Math.min(e.done + 1, e.total), total: e.total, since: since });
}

/* What the analysis is doing right now, so a long step does not look stuck. */
function identityWorking(data) {
  var w = data.working;
  if (!w) { return t('Waiting for its turn behind other jobs…'); }
  var pct = typeof w.progress === 'number' ? ', ' + Math.round(w.progress * 100) + '%' : '';
  var since = w.since ? ' \u00b7 ' + clock(Math.max(0, Date.now() / 1000 - w.since)) : '';
  return esc(tr(w.stage) || t('Working')) + ': \u201c' + esc(w.song || '') + '\u201d' + pct + since;
}

async function showIdentity(id, preloaded) {
  if (getIdentityBack()) { getIdentityBack().textContent = t('All corpora'); }   // the LoRA list calls it All LoRAs
  IDENTITY.view = 'identity';
  IDENTITY.id = id;
  IDENTITY.open = {};
  State.activeCorpus = id;
  State.openCorpus = id;
  try { localStorage.setItem('yue2_active_corpus', id); } catch (e) {}
  paintCorporaBadge();
  var back = getIdentityBack();
  if (back) { back.classList.remove('hidden'); }
  var data = preloaded || await api('/api/identities/' + id);
  IDENTITY.data = data;
  var heading = getIdentityHeading();
  if (heading) { heading.textContent = data.name; }
  var body = getIdentityBody();
  if (!body) { return; }
  body.innerHTML =
    '<div id="identity-summary" class="identity-summary persona-summary">' + identitySummary(data) + '</div>' +
    '<div id="identity-edit" class="identity-form persona-form hidden"></div>' +
    renderIdentityActions(data) +
    (data.lora ? '<p class="hint">' + t('LoRA installed from this corpus: <b>{lora}</b>. Choose it in the Style LoRA list to write with it.', { lora: esc(data.lora) }) + '</p>' : '') +
    (trainingAvailable()
      ? '<p class="hint">' + t('<b>Dual-branch LoRA training:</b> Trains a combined Planner LoRA (musical structure and chords) and Sound LoRA (audio timbre). A single-era corpus can take Planner ~0.85 / Sound ~0.80; a mixed one up to about 0.70 / 0.70.') + '</p>'
      : '') +
    '<p class="hint">' + t('<b>Export training set</b> writes the audio, lyrics, and style caption per song — the layout a trainer reads — and <b>Install a LoRA</b> takes a trained file back, naming it and giving it this corpus’s trigger word.') + '</p>' +
    '<p class="hint">' + t('Analyse separates each included song’s vocal, finds its key, tempo and sections with SheetSage, and drafts its lyrics with Whisper, tagged by section. Songs with no detected vocals are automatically tagged as <b>[instrumental]</b> so they train cleanly for instrumental workflows.') + '</p>' +
    '<table class="identity-songs persona-songs"><thead><tr><th></th><th>' + t('Song') + '</th><th>' + t('Length') + '</th><th>' + t('Progress') + '</th><th></th></tr></thead>' +
    '<tbody id="identity-rows">' + data.songs.map(songRow).join('') + '</tbody></table>' +
    '<div id="identity-export-result" class="identity-export persona-export"></div>';
  pollIdentity();
}
var showPersona = showIdentity;

/* Keeps the table current without touching what is being typed: only the progress,
   key and tempo, and a lyrics draft that lands in a box nobody has edited. */
async function pollIdentity() {
  clearTimeout(IDENTITY.timer);
  var modal = getIdentityModal();
  if (IDENTITY.view !== 'identity' || (modal && modal.classList.contains('hidden'))) { return; }
  var data;
  try { data = await api('/api/identities/' + IDENTITY.id); } catch (err) { data = null; }
  if (data && IDENTITY.view === 'identity' && data.id === IDENTITY.id) {
    IDENTITY.data = data;
    var sumEl = $('identity-summary') || $('persona-summary');
    if (sumEl) { sumEl.innerHTML = identitySummary(data); }
    var actionsEl = document.querySelector('.identity-actions');
    if (actionsEl && (!document.activeElement || !actionsEl.contains(document.activeElement))) {
      actionsEl.outerHTML = renderIdentityActions(data);
    }
    data.songs.forEach(function (song) {
      var steps = document.querySelector('[data-steps="' + song.id + '"]');
      if (steps) {
        steps.innerHTML = stepChips(song) + '<div class="muted" data-keytempo="' + song.id + '">' +
          esc([song.key, song.tempo ? song.tempo + ' BPM' : ''].filter(Boolean).join(', ')) + '</div>';
      }
      var box = document.querySelector('[data-lyrics="' + song.id + '"]');
      if (box && !box.dataset.edited && document.activeElement !== box && box.value !== (song.lyrics || '')) { box.value = song.lyrics || ''; }
      var drafting = document.querySelector('[data-saved="' + song.id + '"]');
      if (drafting && song.lyrics_state !== 'running' && drafting.textContent === 'Drafting\u2026') {
        drafting.textContent = t('Redrafted.');
        drafting.className = 'status good';
      }
      var cap = document.querySelector('[data-caption="' + song.id + '"]');
      if (cap) { cap.textContent = song.caption; }
      // Which version of the words is in use may have been switched.
      var sourceRow = document.querySelector('.lyrics-source[data-for="' + song.id + '"]');
      if (sourceRow && song.lyrics_versions && sourceRow.dataset.active !== (song.lyrics_versions.active || '')) {
        sourceRow.outerHTML = lyricsSourceRow(song);
      } else if (!sourceRow && box && song.lyrics_versions && song.lyrics_versions.llm && song.lyrics_versions.whisper) {
        box.insertAdjacentHTML('beforebegin', lyricsSourceRow(song));
      }
    });
  }
  var trainingHere = State.training && data && State.training.identity_id === data.id;
  IDENTITY.timer = setTimeout(pollIdentity, data && (data.busy || data.exporting || trainingHere) ? 2000 : 8000);
}
var pollPersona = pollIdentity;

/* The identity's own settings.  Changing the description or trigger word changes every
   caption that has no song description of its own; export again afterwards. */
function openIdentityEdit() {
  var data = IDENTITY.data;
  var box = $('identity-edit') || $('persona-edit');
  if (!box) { return; }
  box.innerHTML =
    '<div class="field"><label for="pe-name">' + t('Name') + '</label><input id="pe-name" type="text" maxlength="80" value="' + esc(data.name) + '"></div>' +
    '<div class="field"><label for="pe-trigger">' + t('Trigger word') + '</label><input id="pe-trigger" type="text" maxlength="40" value="' + esc(data.trigger_word) + '"></div>' +
    '<div class="field"><label for="pe-voice">' + t('Voice') + '</label><select id="pe-voice"><option value="male">' + t('male') + '</option>' +
      '<option value="female">' + t('female') + '</option><option value="">' + t('not stated') + '</option><option value="none">' + t('none') + '</option></select></div>' +
    '<div class="field"><label for="pe-desc">' + t('The sound, for every song') + '</label><input id="pe-desc" type="text" maxlength="400" ' +
      'value="' + esc(data.description || '') + '" placeholder="' + t('pop rock, electric guitars, bass, drums') + '"></div>' +
    '<div class="wide row"><button id="pe-save" class="ghost">' + t('Save') + '</button><button id="pe-cancel" class="ghost">' + t('Cancel') + '</button>' +
      '<span id="pe-status" class="status"></span></div>' +
    '<div class="wide identity-checkpoints" id="pe-checkpoints"></div>';
  $('pe-voice').value = data.voice || '';
  box.classList.remove('hidden');
  loadCorpusCheckpoints();
  $('pe-desc').focus();
}
var openPersonaEdit = openIdentityEdit;

/* The checkpoints this corpus's training runs kept, to clear out: a run keeps one
   every 50 steps, and they add up. Step files only: the finished LoRA has Delete
   LoRA of its own. Deleting acts at once, apart from Save and Cancel above. */
function bytesLabel(bytes) {
  return bytes >= 1e9 ? (bytes / 1e9).toFixed(1) + ' GB' : Math.max(1, Math.round(bytes / 1e6)) + ' MB';
}

async function loadCorpusCheckpoints(note) {
  var box = $('pe-checkpoints');
  if (!box) { return; }
  var data;
  try {
    data = await api('/api/identities/' + IDENTITY.id + '/checkpoints');
  } catch (err) {
    box.innerHTML = '<label>' + t('Training checkpoints') + '</label><p class="status bad">' + esc(err.message) + '</p>';
    return;
  }
  var all = [];
  data.runs.forEach(function (run) { all = all.concat(run.checkpoints); });
  var total = all.reduce(function (sum, item) { return sum + item.bytes; }, 0);
  var status = '<span id="pe-ck-status" class="status' + (note ? ' good' : '') + '">' + esc(note || '') + '</span>';
  if (!all.length) {
    box.innerHTML = '<label>' + t('Training checkpoints') + '</label><p class="hint">' +
      (data.visible ? t('None kept.') : t('The app cannot see the LoRA folder, so it cannot list them.')) + ' ' + status + '</p>';
    return;
  }
  box.innerHTML =
    '<div class="label-row"><label>' + t('Training checkpoints') + '</label><span class="muted">' + t('{allCount} kept, {bytesLabel} · select', { allCount: all.length, bytesLabel: bytesLabel(total) }) + ' <a href="#" data-ck-all="1">' + t('all') + '</a> · <a href="#" data-ck-all="0">' + t('none') + '</a></span></div>' +
    data.runs.map(function (run) {
      return '<div class="ck-run"><div class="ck-run-head">' + esc(run.label) + ' <span class="muted">' +
        run.checkpoints.length + ' \u00d7 ' + bytesLabel(run.checkpoints[0].bytes) + '</span></div><div class="ck-steps">' +
        run.checkpoints.map(function (item) {
          return '<label class="ck-step"><input type="checkbox" class="ck-box" value="' + esc(item.name) + '" data-bytes="' +
            item.bytes + '"> ' + t('step {step}', { step: item.step }) + '</label>';
        }).join('') + '</div></div>';
    }).join('') +
    '<div class="row"><button id="pe-ck-delete" class="ghost danger" disabled>' + t('Delete selected') + '</button>' + status + '</div>';
}

function checkpointsPicked() {
  return Array.prototype.slice.call(document.querySelectorAll('#pe-checkpoints .ck-box:checked'));
}

function paintCheckpointsPicked() {
  var button = $('pe-ck-delete');
  if (!button) { return; }
  var picked = checkpointsPicked();
  var bytes = picked.reduce(function (sum, box) { return sum + Number(box.dataset.bytes || 0); }, 0);
  button.disabled = !picked.length;
  button.textContent = picked.length
    ? tn(picked.length, 'Delete {n} checkpoint ({bytesLabel})', 'Delete {n} checkpoints ({bytesLabel})', { bytesLabel: bytesLabel(bytes) })
    : t('Delete selected');
}

async function deleteCorpusCheckpoints() {
  var picked = checkpointsPicked();
  if (!picked.length) { return; }
  var bytes = picked.reduce(function (sum, box) { return sum + Number(box.dataset.bytes || 0); }, 0);
  var what = tn(picked.length, '{n} checkpoint', '{n} checkpoints');
  if (!await confirmModal({
    title: t('Delete checkpoints'),
    message: t('Delete {what} of {value}, {bytesLabel}?\n\nTakes made with them keep their audio but cannot be rendered with them again.', { what: what, value: IDENTITY.data.name || t('this corpus'), bytesLabel: bytesLabel(bytes) }),
    confirmText: t('Delete'),
    danger: true
  })) { return; }
  var button = $('pe-ck-delete');
  button.disabled = true;
  button.textContent = t('Deleting…');
  try {
    var done = await api('/api/identities/' + IDENTITY.id + '/checkpoints/delete', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ names: picked.map(function (box) { return box.value; }) })
    });
    await loadCorpusCheckpoints(tn(done.deleted, 'Deleted {n} checkpoint, {bytesLabel} freed.', 'Deleted {n} checkpoints, {bytesLabel} freed.', { bytesLabel: bytesLabel(done.bytes) }));
    // The Style LoRA list loses them too.
    await pollState();
    paintStyleLoras();
  } catch (err) {
    paintCheckpointsPicked();
    var status = $('pe-ck-status');
    if (status) { status.textContent = err.message; status.className = 'status bad'; }
  }
}

async function saveIdentityEdit() {
  try {
    var data = await api('/api/identities/' + IDENTITY.id, {
      method: 'PUT', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: $('pe-name').value.trim() || IDENTITY.data.name, trigger_word: $('pe-trigger').value,
        voice: $('pe-voice').value, description: $('pe-desc').value })
    });
    IDENTITY.data = data;
    var heading = getIdentityHeading();
    if (heading) { heading.textContent = data.name; }
    var editBox = $('identity-edit') || $('persona-edit');
    if (editBox) { editBox.classList.add('hidden'); }
    var status = $('identity-status') || $('persona-status');
    if (status) {
      status.textContent = IDENTITY.data.exported_at ? t('Saved. Export again to update the training set.') : t('Saved.');
      status.className = 'status good';
    }
    pollIdentity();
  } catch (err) {
    $('pe-status').textContent = err.message;
    $('pe-status').className = 'status bad';
  }
}
var savePersonaEdit = saveIdentityEdit;

function identitySong(id) {
  return ((IDENTITY.data && IDENTITY.data.songs) || []).filter(function (song) { return song.id === id; })[0] || null;
}
var personaSong = identitySong;

async function identityClick(event) {
  var target = event.target;
  if ((IDENTITY.view === 'loras' || IDENTITY.view === 'lora' || target.closest('[data-lora-card]')) && await loraLibraryClick(target)) { return; }
  var card = target.closest('[data-identity]') || target.closest('[data-persona]');
  if (card) { showIdentity(card.dataset.identity || card.dataset.persona); return; }
  if (target.closest('#identity-new') || target.closest('#persona-new')) { showIdentityNew(); return; }
  if (target.closest('#identity-import')) { $('identity-import-file').click(); return; }
  var folder = target.closest('[data-folder]');
  if (folder) { browseFolder(folder.dataset.folder); return; }
  if (target.closest('#pn-scan')) { scanNewIdentity(); return; }
  var open = target.closest('[data-open]');
  if (open) {
    IDENTITY.open[open.dataset.open] = !IDENTITY.open[open.dataset.open];
    var rows = $('identity-rows') || $('persona-rows');
    if (rows) { rows.innerHTML = IDENTITY.data.songs.map(songRow).join(''); }
    return;
  }
  var save = target.closest('[data-save]');
  if (save) {
    var sid = save.dataset.save;
    var box = document.querySelector('[data-lyrics="' + sid + '"]');
    var note = document.querySelector('[data-saved="' + sid + '"]');
    try {
      var sound = document.querySelector('[data-description="' + sid + '"]');
      await api('/api/identities/' + IDENTITY.id + '/songs/' + sid, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ lyrics: box.value, description: sound ? sound.value : undefined })
      });
      delete box.dataset.edited;
      note.textContent = t('Saved.');
      pollIdentity();
      note.className = 'status good';
    } catch (err) { note.textContent = err.message; note.className = 'status bad'; }
    return;
  }
  var picked = target.closest('[data-lyrics-source]');
  if (picked) {
    var pickedId = picked.dataset.song, wanted = picked.dataset.lyricsSource;
    var held = identitySong(pickedId);
    if (held && held.lyrics_versions && held.lyrics_versions.active === wanted) { return; }
    var pickedBox = document.querySelector('[data-lyrics="' + pickedId + '"]');
    var pickedSaid = document.querySelector('[data-saved="' + pickedId + '"]');
    // What was saved comes back when this version does; only changes not yet saved would be lost.
    if (pickedBox && pickedBox.dataset.edited &&
        !await confirmModal({
          title: t('Unsaved changes'),
          message: t('The box has changes that are not saved. Switch and lose them?'),
          confirmText: t('Switch'),
          danger: true
        })) { return; }
    picked.disabled = true;
    try {
      var reply = await api('/api/identities/' + IDENTITY.id + '/songs/' + pickedId + '/lyrics/source', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ source: wanted })
      });
      if (pickedBox) { delete pickedBox.dataset.edited; }
      var pickedTick = document.querySelector('[data-checked="' + pickedId + '"]');
      if (reply && reply.restored) {
        // Drafted before: its words are back as they were left, with nothing to wait for.
        if (pickedBox) { pickedBox.value = reply.lyrics; }
        if (pickedTick) { pickedTick.checked = Boolean(reply.checked); }
        if (pickedSaid) { pickedSaid.textContent = t('Words restored.'); pickedSaid.className = 'status good'; }
      } else {
        if (pickedTick) { pickedTick.checked = false; }
        if (pickedSaid) { pickedSaid.textContent = t('Drafting…'); pickedSaid.className = 'status'; }
      }
      pollIdentity();
    } catch (err) {
      if (pickedSaid) { pickedSaid.textContent = err.message; pickedSaid.className = 'status bad'; }
    } finally {
      picked.disabled = false;
    }
    return;
  }
  var redraft = target.closest('[data-redraft]');
  if (redraft) {
    var redraftId = redraft.dataset.redraft;
    var box = document.querySelector('[data-lyrics="' + redraftId + '"]');
    var said = document.querySelector('[data-saved="' + redraftId + '"]');
    var was = identitySong(redraftId);
    if (((was && was.lyrics_checked) || (box && box.dataset.edited)) &&
        !await confirmModal({
          title: t('Replace lyrics'),
          message: t('Replace the lyrics in the box with a new draft?'),
          confirmText: t('Replace'),
          danger: true
        })) { return; }
    redraft.disabled = true;
    try {
      await api('/api/identities/' + IDENTITY.id + '/songs/' + redraftId + '/lyrics/redraft', { method: 'POST' });
      // The new draft lands in the box when it is ready, as the first one did.
      if (box) { delete box.dataset.edited; }
      var tick = document.querySelector('[data-checked="' + redraftId + '"]');
      if (tick) { tick.checked = false; }
      if (said) { said.textContent = t('Drafting…'); said.className = 'status'; }
      pollIdentity();
    } catch (err) {
      if (said) { said.textContent = err.message; said.className = 'status bad'; }
    } finally {
      redraft.disabled = false;
    }
    return;
  }
  // A song's style suggestion, used for a new song (the corpus window gives way to the editor) or kept as a saved style.
  var useStyle = target.closest('[data-use-style]');
  if (useStyle) {
    var heard = identitySong(useStyle.dataset.useStyle);
    if (heard && heard.style_hint) {
      closeIdentities();
      await newTake('song');
      if (editorOpen() && $('style')) { applyStyleText(heard.style_hint); }
    }
    return;
  }
  var keepStyle = target.closest('[data-keep-style]');
  if (keepStyle) {
    var kept = identitySong(keepStyle.dataset.keepStyle);
    if (kept && kept.style_hint && await saveStyleAs(tidyStyle(kept.style_hint), kept.title || kept.file || '')) {
      keepStyle.textContent = t('Saved');
      keepStyle.disabled = true;
    }
    return;
  }
  var restyle = target.closest('[data-restyle]');
  if (restyle) {
    var restyleId = restyle.dataset.restyle;
    var label = restyle.textContent;
    restyle.disabled = true;
    restyle.textContent = t('Queueing…');
    try {
      await api('/api/identities/' + IDENTITY.id + '/songs/' + restyleId + '/style', { method: 'POST' });
      pollIdentity();
    } catch (err) {
      // In the screen's status line, like its other failures, not a modal.
      var failed = $('identity-status') || $('persona-status');
      if (failed) { failed.textContent = err.message; failed.className = 'status bad'; }
      restyle.disabled = false;
      restyle.textContent = label;
    }
    return;
  }
  if (target.closest('#identity-edit-open') || target.closest('#persona-edit-open')) { openIdentityEdit(); return; }
  if (target.closest('#pe-cancel')) {
    var editBox = $('identity-edit') || $('persona-edit');
    if (editBox) { editBox.classList.add('hidden'); }
    return;
  }
  if (target.closest('#pe-save')) { saveIdentityEdit(); return; }
  var every = target.closest('[data-ck-all]');
  if (every) {
    event.preventDefault();
    Array.prototype.forEach.call(document.querySelectorAll('#pe-checkpoints .ck-box'), function (box) {
      box.checked = every.dataset.ckAll === '1';
    });
    paintCheckpointsPicked();
    return;
  }
  if (target.closest('.ck-box')) { paintCheckpointsPicked(); return; }
  if (target.closest('#pe-ck-delete')) { deleteCorpusCheckpoints(); return; }
  var status = $('identity-status') || $('persona-status');
  if (target.closest('#identity-stop')) {
    try {
      await api('/api/identities/' + IDENTITY.id + '/stop', { method: 'POST' });
      if (status) { status.textContent = t('Stopped. Finished steps are kept; Analyse carries on from here.'); status.className = 'status good'; }
    } catch (err) { if (status) { status.textContent = err.message; status.className = 'status bad'; } }
    pollIdentity();
    return;
  }
  var split = target.closest('[data-split]');
  if (split) {
    var album = identitySong(split.dataset.split);
    var before = (IDENTITY.data && IDENTITY.data.songs.length) || 1;
    split.disabled = true;
    split.textContent = t('Splitting…');
    try {
      var after = await api('/api/identities/' + IDENTITY.id + '/songs/' + split.dataset.split + '/split', { method: 'POST' });
      showIdentity(IDENTITY.id, after);
      var note = $('identity-status');
      if (note) {
        var made = after.songs.length - before + 1;
        note.textContent = t('{value} is now {made} songs in this corpus. Press Analyse when ready.', { value: album ? album.title : t('The album'), made: made });
        note.className = 'status good';
      }
    } catch (err) {
      split.disabled = false;
      split.textContent = t('Split into tracks');
      if (status) { status.textContent = err.message; status.className = 'status bad'; }
    }
    return;
  }
  if (target.closest('#identity-analyse') || target.closest('#persona-analyse')) {
    try {
      var sum = (IDENTITY.data && IDENTITY.data.summary) || {};
      var isAnalysed = (sum.included || 0) > 0 && (sum.analysed || 0) >= (sum.included || 0);
      var query = '';
      if (isAnalysed) {
        var isShift = Boolean(event && event.shiftKey);
        var msg = isShift
          ? t('Re-analyse all {included} songs from scratch?\n\nThis will re-run stem separation, chords/key, transcription and style analysis.', { included: sum.included })
          : t('All {included} songs in this corpus are already analysed.\n\nRe-analyse style suggestions for all songs with the latest prompts?', { included: sum.included });
        var ok = await confirmModal({
          title: isShift ? t('Re-analyse entire corpus') : t('Re-analyse styles'),
          message: msg,
          confirmText: isShift ? t('Re-analyse all') : t('Re-analyse styles'),
          cancelText: t('Cancel')
        });
        if (!ok) { return; }
        query = isShift ? '?step=all' : '?step=style';
      }
      var queued = await api('/api/identities/' + IDENTITY.id + '/analyse' + query, { method: 'POST' });
      if (status) {
        status.textContent = queued.queued ? tn(queued.queued, 'Queued {n} step. It carries on if you close this window.', 'Queued {n} steps. It carries on if you close this window.')
          : t('Nothing left to analyse.');
        status.className = 'status good';
      }
      pollIdentity();
    } catch (err) { if (status) { status.textContent = err.message; status.className = 'status bad'; } }
    return;
  }
  if (target.closest('#identity-export') || target.closest('#persona-export')) {
    // Shown at once; the window's refresh then keeps the progress line current.
    IDENTITY.data.exporting = { done: 0, total: (IDENTITY.data.songs || []).filter(function (s) { return s.include; }).length,
                                song: '', since: Date.now() / 1000 };
    var rowEl = document.querySelector('.identity-actions');
    if (rowEl) { rowEl.outerHTML = renderIdentityActions(IDENTITY.data); }
    pollIdentity();
    try {
      var out = await api('/api/identities/' + IDENTITY.id + '/export', { method: 'POST' });
      IDENTITY.data.exporting = null;
      if (status) { status.textContent = ''; }
      // The action row was drawn before this export existed, so Train a LoRA was
      // disabled — and a disabled button says nothing when it is pressed.  It is
      // enabled here rather than redrawing the row, which would clear this message.
      IDENTITY.data.exported_at = IDENTITY.data.exported_at || out.exported_at || 1;
      var actionsEl = document.querySelector('.identity-actions');
      if (actionsEl) {
        actionsEl.outerHTML = renderIdentityActions(IDENTITY.data);
      }
      var expRes = $('identity-export-result') || $('persona-export-result');
      if (expRes) {
        expRes.innerHTML = tn(out.written.length, 'Wrote {n} song to <code>{folder}</code>.{unchecked}{cut}{skipped}', 'Wrote {n} songs to <code>{folder}</code>.{unchecked}{cut}{skipped}', { folder: esc(out.folder), unchecked: out.unchecked.length ? '<br><span class="muted">' + tn(out.unchecked.length, '{n} song uses its lyric draft as drafted.', '{n} songs use their lyric draft as drafted.') + '</span>' : '', cut: out.cut && out.cut.length ? '<br><span class="muted">' + tn(out.cut.length, '{n} song is longer than the training limit, and cut to fit.', '{n} songs are longer than the training limit, and cut to fit.') + '</span>' : '', skipped: out.skipped.length ? '<br><span class="muted">' + t('Skipped, not analysed or no lyrics: {esc}', { esc: esc(out.skipped.join(', ')) }) + '</span>' : '' });
      }
    } catch (err) {
      IDENTITY.data.exporting = null;
      var row = document.querySelector('.identity-actions');
      if (row) { row.outerHTML = renderIdentityActions(IDENTITY.data); }
      var failed = $('identity-status');
      if (failed) { failed.textContent = err.message; failed.className = 'status bad'; }
    }
    return;
  }
  if (target.closest('#identity-train') || target.closest('#persona-train')) {
    openTrain();
    return;
  }
  var finishRun = target.closest('#identity-finish-run');
  if (finishRun) {
    finishRun.disabled = true;
    finishRun.textContent = t('Finishing…');
    try {
      var finished = await api('/api/lora-runs/' + encodeURIComponent(finishRun.dataset.run) + '/finish', { method: 'POST' });
      var said = $('identity-status');
      if (said) { said.textContent = t('Finished: {lora} is in the Style LoRA list.', { lora: finished.lora }); said.className = 'status good'; }
      await pollState();
      paintStyleLoras();
    } catch (err) {
      var bad = $('identity-status');
      if (bad) { bad.textContent = err.message; bad.className = 'status bad'; }
    }
    pollIdentity();
    return;
  }
  if (target.closest('#identity-run-all')) {
    openTrain(true);
    return;
  }
  if (target.closest('#identity-run-all-stop')) {
    try {
      await api('/api/identities/' + IDENTITY.id + '/run-all/stop', { method: 'POST' });
    } catch (err) {
      var said = $('identity-status');
      if (said) { said.textContent = err.message; said.className = 'status bad'; }
    }
    pollIdentity();
    return;
  }
  if (target.closest('#identity-install') || target.closest('#persona-install')) {
    $('identity-lora-file').click();
    return;
  }
  if (target.closest('#identity-download')) {
    if (IDENTITY.data && IDENTITY.data.lora) { window.location.href = '/api/loras/' + encodeURIComponent(IDENTITY.data.lora) + '/download'; }
    return;
  }
  if (target.closest('#identity-delete') || target.closest('#persona-delete')) {
    // The corpus and the copies the app made go; a trained LoRA is a model file, and
    // nothing here deletes those. So say which ones look like they came from it.
    var matching = getIdentityLoRAs(IDENTITY.data);
    var leftover = matching.length
      ? '\n\n' + tn(matching.length, 'Not deleted: {n} LoRA file in models/loras that looks like it came from this corpus —\n{files}', 'Not deleted: {n} LoRA files in models/loras that look like they came from this corpus —\n{files}', { files: matching.slice(0, 6).join('\n') })
      : '';
    if (!await confirmModal({
      title: t('Delete corpus'),
      message: t('Delete the corpus “{name}” and the app’s copies of its songs?\n\nThe original files are not touched.{leftover}', { name: IDENTITY.data.name, leftover: leftover }),
      confirmText: t('Delete'),
      danger: true
    })) { return; }
    try {
      await api('/api/identities/' + IDENTITY.id, { method: 'DELETE' });
      showIdentityList();
    } catch (err) { if (status) { status.textContent = err.message; status.className = 'status bad'; } }
  }
}
var personaClick = identityClick;

async function saveLoraStrengths() {
  var item = loraChosen();
  if (!item) { return; }
  var planner = Number($('style-lora-clip').value);
  var sound = Number($('style-lora-model').value);
  var status = $('lora-install-status');
  try {
    await api('/api/loras/' + encodeURIComponent(item.name) + '/strengths', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ planner: planner, sound: sound })
    });
    await pollState();
    paintStyleLoras();
    status.textContent = t('Saved: it starts at Planner {planner} / Sound {sound}.', { planner: planner.toFixed(2), sound: sound.toFixed(2) });
    status.className = 'status good';
  } catch (err) {
    status.textContent = err.message;
    status.className = 'status bad';
  }
}

async function deleteLora() {
  var item = loraChosen();
  if (!item) { return; }
  var label = item.title || loraLabel(item.name);
  if (!await confirmModal({
    title: t('Delete LoRA'),
    message: t('Delete {label}?\n\n{name} and its note are removed from models/loras. Takes made with it keep their audio but cannot be rendered with it again.', { label: label, name: item.name }),
    confirmText: t('Delete'),
    danger: true
  })) { return; }
  var status = $('lora-install-status');
  try {
    await api('/api/loras/' + encodeURIComponent(item.name), { method: 'DELETE' });
    $('style-lora').value = '';
    $('style-lora').dispatchEvent(new Event('change', { bubbles: true }));
    await pollState();
    paintStyleLoras();
    status.textContent = t('Deleted {label}.', { label: label });
    status.className = 'status good';
  } catch (err) {
    status.textContent = err.message;
    status.className = 'status bad';
  }
}

/* Peek at a .safetensors header in the browser so we can tell the user right away when an upstream YuE2 LoRA
   is being converted to ComfyUI format before installing. */
async function peekUpstreamLora(file) {
  try {
    if (!file || !/\.safetensors$/i.test(file.name || '') || file.size < 16) { return false; }
    var head = await file.slice(0, 8).arrayBuffer();
    var view = new DataView(head);
    var lo = view.getUint32(0, true), hi = view.getUint32(4, true);
    var len = lo + hi * 4294967296;
    if (!len || len > 4 * 1024 * 1024 || 8 + len > file.size) { return false; }
    var text = new TextDecoder('utf-8').decode(await file.slice(8, 8 + len).arrayBuffer());
    var keys = Object.keys(JSON.parse(text)).filter(function (k) { return k !== '__metadata__'; });
    if (!keys.length) { return false; }
    var hasComfy = keys.some(function (k) { return k.indexOf('diffusion_model.') === 0 || k.indexOf('text_encoders.') === 0; });
    if (hasComfy) { return false; }
    return keys.some(function (k) {
      return /(^|\.)(llm2vae|vae2llm|nar_mlp|nar_self_attn|ar_mlp|ar_self_attn)\./.test(k) ||
        /(^|\.)model\.layers\.\d+\.(mlp|self_attn)\./.test(k);
    });
  } catch (err) {
    return false;
  }
}

async function installSharedLora(event) {
  var picked = event.target.files && event.target.files[0];
  event.target.value = '';
  if (!picked) { return; }
  var status = $('lora-install-status');
  var converting = await peekUpstreamLora(picked);
  status.textContent = converting
    ? t('Converting {name} to ComfyUI format and installing…', { name: picked.name })
    : t('Installing {name}…', { name: picked.name });
  status.className = 'status';
  try {
    var form = new FormData();
    form.append('file', picked);
    var done = await api('/api/loras/install', { method: 'POST', body: form });
    await pollState();
    paintStyleLoras();
    $('style-lora').value = done.name;
    $('style-lora').dispatchEvent(new Event('change', { bubbles: true }));
    var extra = done.styles ? t(', with {styles} learned styles.', { styles: done.styles }) : '.';
    status.textContent = done.converted
      ? t('Converted to ComfyUI format and installed{value}', { value: extra })
      : t('Installed{value}', { value: extra });
    status.className = 'status good';
  } catch (err) {
    status.textContent = err.message;
    status.className = 'status bad';
  }
}

async function identityChange(event) {
  var target = event.target;
  if (target.id === 'identity-import-file') {
    var chosen = target.files && target.files[0];
    target.value = '';
    if (!chosen) { return; }
    var said = $('identity-import-status');
    var convertingImport = await peekUpstreamLora(chosen);
    said.textContent = convertingImport
      ? t('Converting {name} to ComfyUI format and installing…', { name: chosen.name })
      : t('Installing {name}…', { name: chosen.name });
    said.className = 'status';
    try {
      var data = new FormData();
      data.append('file', chosen);
      var made = await api('/api/loras/install', { method: 'POST', body: data });
      await pollState();
      var stylesPart = made.styles ? t(', with {styles} learned styles', { styles: made.styles }) : '';
      var saidText = made.converted
        ? t('Converted {name} to ComfyUI format and installed{value}. It is in the Style LoRA list.', { name: made.name, value: stylesPart })
        : t('Installed {name}{value}. It is in the Style LoRA list.', { name: made.name, value: stylesPart });
      if (IDENTITY.view === 'loras') { showLoraLibrary(); said = $('identity-import-status'); }   // listed with the rest
      said.textContent = saidText;
      said.className = 'status good';
    } catch (err) {
      said.textContent = err.message;
      said.className = 'status bad';
    }
    return;
  }
  if (target.id === 'identity-lora-file') {
    var picked = target.files && target.files[0];
    target.value = '';
    if (!picked) { return; }
    var status = $('identity-status');
    var convertingLora = await peekUpstreamLora(picked);
    status.textContent = convertingLora
      ? t('Converting {name} to ComfyUI format and installing…', { name: picked.name })
      : t('Installing {name}…', { name: picked.name });
    status.className = 'status';
    try {
      var form = new FormData();
      form.append('file', picked);
      var done = await api('/api/identities/' + IDENTITY.id + '/lora', { method: 'POST', body: form });
      status.textContent = done.converted
        ? t('Converted {name} ({kind}) to ComfyUI format and installed. It is in the Style LoRA list.', { name: done.name, kind: done.kind })
        : t('Installed {name} ({kind}). It is in the Style LoRA list.', { name: done.name, kind: done.kind });
      status.className = 'status good';
      await pollState();
      paintStyleLoras();
      showIdentity(IDENTITY.id);
    } catch (err) {
      status.textContent = err.message;
      status.className = 'status bad';
    }
    return;
  }
  if (target.dataset.include) {
    await api('/api/identities/' + IDENTITY.id + '/songs/' + target.dataset.include, {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ include: target.checked })
    });
    var song = identitySong(target.dataset.include);
    if (song) { song.include = target.checked ? 1 : 0; }
    target.closest('tr').classList.toggle('off', !target.checked);
    pollIdentity();
  }
  if (target.dataset.checked) {
    await api('/api/identities/' + IDENTITY.id + '/songs/' + target.dataset.checked, {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ lyrics_checked: target.checked })
    });
    pollIdentity();
  }
}
var personaChange = identityChange;

/* Action tiles. Colour carries meaning: green acts, violet inspects, blue keeps,
   amber reworks, gold remembers, red removes. */
var ICONS = {
  unfold: '<path d="M7 9l5-5 5 5"/><path d="M7 15l5 5 5-5"/>',
  refold: '<path d="M7 4l5 5 5-5"/><path d="M7 20l5-5 5 5"/>',
  play: '<path d="M8 5.4v13.2L19 12z" fill="currentColor" stroke="none"/>',
  pause: '<path d="M9 5.5v13M15 5.5v13" stroke-width="2.4" stroke-linecap="round"/>',
  render: '<path d="M12 3.5v11m0 0l-4-4m4 4l4-4M5 19.5h14"/>',
  score: '<circle cx="7" cy="17.6" r="2.2"/><circle cx="17" cy="15.6" r="2.2"/><path d="M9.2 17.6V6l10-2v11.4"/>',
  save: '<path d="M12 4v10m0 0l-4-4m4 4l4-4M5 19h14"/>',
  again: '<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 4.2v3.9h-3.9"/>',
  star: '<path d="M12 3.6l2.6 5.5 6.1.9-4.4 4.3 1 6-5.3-2.9-5.3 2.9 1-6L3.4 10l6-.9z"/>',
  check: '<path d="M20 6.5L9.5 17 4 11.5"/>',
  trash: '<path d="M4.5 7h15M9.5 7V4.8h5V7M6.5 7l1 12.2h9l1-12.2"/>',
  restore: '<path d="M4.5 9.5h5v-5"/><path d="M4.8 9.5A7.5 7.5 0 1 1 6.2 16.5"/>',
  stems: '<path d="M12 3.2l8 4.2-8 4.2-8-4.2z"/><path d="M4 12.4l8 4.2 8-4.2"/><path d="M4 16.6l8 4.2 8-4.2"/>',
  move: '<path d="M3.5 7.5V18a1.5 1.5 0 0 0 1.5 1.5h14a1.5 1.5 0 0 0 1.5-1.5V9.5A1.5 1.5 0 0 0 19 8h-7l-2-2.5H5A1.5 1.5 0 0 0 3.5 7v.5"/><path d="M10 13.5h6m0 0l-2.5-2.5m2.5 2.5L13.5 16"/>',
  voice: '<path d="M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3z"/><path d="M19 11a7 7 0 0 1-14 0"/><path d="M12 18v3"/>',
  variations: '<path d="M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1L5 10.5l5.1-1.9z"/><path d="M18.5 15.2l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
  stop: '<rect x="6.5" y="6.5" width="11" height="11" rx="1.6"/>',
  dice: '<path d="M12 2.8l7.8 4.5v9.4L12 21.2l-7.8-4.5V7.3z"/><path d="M4.2 7.3L12 12l7.8-4.7M12 12v9.2"/><circle cx="12" cy="7.55" r="1.05" fill="currentColor" stroke="none"/><circle cx="7.4" cy="12.9" r="1.05" fill="currentColor" stroke="none"/><circle cx="9.5" cy="16.3" r="1.05" fill="currentColor" stroke="none"/><circle cx="14.6" cy="13" r="1.05" fill="currentColor" stroke="none"/><circle cx="16.6" cy="15.4" r="1.05" fill="currentColor" stroke="none"/>',
  info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.2"/><circle cx="12" cy="7.9" r="0.6" fill="currentColor"/>',
  mastering: '<circle cx="12" cy="12" r="8.5"/><path d="M8 15.5V8.5l4 3.8 4-3.8v7"/>',
  level: '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6"/><path d="M18 6.5a7.5 7.5 0 0 1 0 11"/>',
  inside: '<rect x="3.5" y="9" width="17" height="11" rx="2"/><path d="M6 6.2h12M8.5 3.5h7"/>',
  out: '<path d="M9 4.5H6A1.5 1.5 0 0 0 4.5 6v12A1.5 1.5 0 0 0 6 19.5h3"/><path d="M10.5 12h9m0 0l-3.5-3.5m3.5 3.5L16 15.5"/>',
  note: '<path d="M15.2 5.3l3.5 3.5L8.5 19H5v-3.5z"/><path d="M13 7.5l3.5 3.5"/>',
  playlist: '<path d="M21 15V6"/><path d="M18.5 18a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z"/><path d="M12 12H3"/><path d="M16 6H3"/><path d="M12 18H3"/>'
};

function icon(name) {
  return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" ' +
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONS[name] + '</svg>';
}

function tile(kind, iconName, label, attrs, title) {
  var tip = title || label;
  return '<button class="act ' + kind + '" ' + (attrs || '') + ' title="' + esc(tip) + '" aria-label="' + esc(tip) + '">' +
    icon(iconName) + '<span>' + label + '</span></button>';
}

function downloadTile(take) {
  return tile('save', 'save', t('Save'), 'data-act="save" data-id="' + take.id + '"', t('Save — Download the audio file (FLAC)'));
}

function stemsBlock(take) {
  var sets = take.stem_sets || [];
  if (!sets.length) { return ''; }
  var rows = sets.map(function (set) {
    var busy = set.status === 'queued' || set.status === 'running';
    var remove = '<button class="stem-chip" data-act="stem-del" data-set="' + set.id + '" title="' +
      (busy ? t('Stop and delete these stems') : t('Delete these stems')) + '">x</button>';
    if (set.status === 'done') {
      var chips = (set.files || []).map(function (file) {
        return '<button class="stem-chip" data-act="stem-play" data-set="' + set.id + '" data-file="' + esc(file.file) + '">' +
          esc(file.name) + '</button>';
      }).join('');
      return '<div class="stem-row"><span class="stem-label">' + t('stems') + '</span>' + chips +
        '<a class="stem-chip" href="/api/stem-sets/' + set.id + '/zip" download>zip</a>' + remove + '</div>';
    }
    if (set.status === 'failed') {
      return '<div class="stem-row"><span class="stem-label" style="color:var(--bad)">' + t('stems failed: {slice}', { slice: esc(tr(set.error || '').slice(0, 70)) }) + '</span>' + remove + '</div>';
    }
    var pct = Math.round((set.progress || 0) * 100);
    return '<div class="stem-row"><span class="stem-label">' + t('stems: {stage} {pct}%', { stage: esc(tr(set.stage) || set.status), pct: pct }) + '</span>' + remove + '</div>';
  });
  return '<div class="take-stems">' + rows.join('') + '</div>';
}

/* Load a take into the left column: the matching mode, its title, style, lyrics,
   score and settings, and the highlight on its card. Every tile that acts on a
   take calls this first, so the panel always describes the take you just touched. */
function selectTake(take) {
  if (!take) { return; }
  // The take already on show, with words typed over it: leave the form as it is. Play,
  // Score and the other buttons on a card select their take first, and reloading it
  // here threw the edit away in favour of words that were already there.
  if (take.id === selectedTakeId() && formIsDraft()) {
    paintTakeHighlights();
    activateTakeRecording(take);
    return;
  }
  if (formIsDraft()) { stashDraft(); }
  State.formTake = take;
  State.newStructure = false;
  if ($('write-brief')) { $('write-brief').value = take.brief || ''; }   // what this song was said to be about
  if ($('keep-tune')) { $('keep-tune').checked = true; }
  // Songs and instrumentals are both written from a prompt; only a cover has a recording.
  var isInst = take.kind === 'instrumental';
  var isSong = take.kind === 'song' || isInst;
  var hasScore = Boolean(take.abc && take.abc.length > 50);
  var planning = isSong && !hasScore && (take.status === 'queued' || take.status === 'running');
  setMode(isInst ? 'inst' : (isSong ? 'song' : 'cover'));
  State.tempoQuiet = null;   // an opened take shows what its recording's score says
  if (!isSong) { $('source-select').value = take.source_id || ''; }
  if (isInst && $('source-select')) { $('source-select').value = take.source_id || ''; }
  $('title').value = take.title;
  setTitleSaveStatus('');
  $('style').value = take.style || '';
  $('style').dataset.touched = '1';
  paintVocals();
  // Before the structure: timed sections are laid out against the cap.
  if (take.max_duration) { $('max-duration').value = Math.round(take.max_duration); }
  // The take's own cap, which a recording's score does not replace.  One set by hand is still
  // set by hand in what is made from this take.
  State.capTyped = take.cap_typed === 1;
  State.capFromScore = false;
  // An instrumental keeps its structure where a song keeps its lyrics.  The lyrics box
  // is left alone, so browsing instrumentals cannot wipe the words of a song.
  if (isInst) {
    loadStructure(take.lyrics);
    FEEL.value = FEELS[take.feel] ? take.feel : 'steady';
    paintFeel();
  } else {
    $('lyrics').value = take.lyrics || ''; paintSongPlan();
  }
  $('abc').value = take.abc || '';
  scoreBaseline(take.abc || '');
  if (take.mode) { $('mode').value = take.mode; }
  paintNoScore();
  if (isSong) {
    $('harmony').value = take.harmony || 0;
    if (take.variety) { $('variety').value = take.variety; }
    paintHarmony();
  }
  if (take.realaudio !== undefined) {
    $('realaudio').checked = Boolean(take.realaudio);
  }
  if (take.normalise !== undefined && $('normalise')) {
    $('normalise').checked = Boolean(take.normalise);
  }
  if (take.seed != null) {
    $('seed').value = take.seed;
    $('seed-fixed').checked = true;
  }
  if (take.style_lora !== undefined) { showStyleLora(take); }
  $('interpretation').value = INTERPRETATIONS[take.interpretation] ? take.interpretation : 'standard';
  paintInterpretation();
  loadAdvancedTakeSettings(take);
  // The take owns the score in the box: its own for a song, its recording's
  // transcription for a cover, which boxShowsSource recognises by the take's
  // source_id. A plan still being written owns nothing until it lands.
  setSelection({
    formTakeId: take.id,
    boxKind: planning ? 'none' : 'take',
    boxId: planning ? null : take.id,
    awaiting: planning ? take.id : null
  });
  $('score-badge').textContent = take.abc
    ? (take.status === 'planned' ? t('plan ready') : t('saved score'))
    : t('no plan yet');
  $('score-badge').className = take.abc ? 'badge ok' : 'badge';
  if (take.abc) { $('score-box').open = true; }
  setChart(chordChart(take.abc || ''));
  showPlanLength(take.abc || '');
  if (isInst) { paintSource(); }
  syncEditor();
  refreshTitleHint();
  paintSource();
  State.formEdited = false;
  saveForm();
  paintTakeHighlights();
  activateTakeRecording(take);
  if (typeof setPersonaFromTake === 'function') { setPersonaFromTake(take); }
}

/* One click on a card replaces the form.  If the form holds words that are not
   simply the take it already shows, keep them, so a click cannot lose a verse. */
function formIsDraft() {
  // Moving between takes must not look like an unsaved draft.  Only words the user
  // typed, or took back with Restore, count; loading a take or a recording clears it.
  if (!State.formEdited) { return false; }
  // A text box turns \r\n into \n, so compare text the way the box holds it.
  var same = function (a, b) { return String(a || '').replace(/\r\n?/g, '\n') === String(b || '').replace(/\r\n?/g, '\n'); };
  var title = $('title').value;
  var style = $('style').value;
  var lyrics = State.mode === 'inst' ? '' : $('lyrics').value;
  if (!lyrics.trim() && !title.trim()) { return false; }
  var shown = selectedTakeId() ? takeById(selectedTakeId()) : null;
  if (State.mode === 'inst') { return Boolean(shown) && (!same(title, shown.title) || !same(style, shown.style)); }
  if (!shown) { return Boolean(lyrics.trim()); }
  return !same(title, shown.title) || !same(style, shown.style) || !same(lyrics, shown.lyrics);
}

function stashDraft() {
  var next = { mode: State.mode, title: $('title').value, style: $('style').value, lyrics: $('lyrics').value };
  var current = State.draft;
  // The words may be stashed again on the next card click.  Only keep one copy, so
  // the bar does not churn through the same verse.
  if (current && current.title === next.title && current.style === next.style && current.lyrics === next.lyrics) { return; }
  State.draft = next;
  paintDraft();
}

function paintDraft() {
  var bar = $('draft-bar');
  if (!bar) { return; }
  bar.classList.toggle('hidden', !State.draft);
  if (State.draft) {
    var words = (State.draft.title || State.draft.lyrics || '').trim().split('\n')[0].slice(0, 40);
    $('draft-text').textContent = t('Your unsaved words were kept{value}.', { value: words ? ': \u201c' + words + '\u201d' : '' });
  }
}

function restoreDraft() {
  var draft = State.draft;
  if (!draft) { return; }
  setMode(draft.mode === 'song' ? 'song' : 'cover');
  setSelection({});
  $('title').value = draft.title || '';
  setTitleSaveStatus('');
  $('style').value = draft.style || '';
  $('lyrics').value = draft.lyrics || ''; paintSongPlan();
  dismissDraft();
  paintVocals();
  refreshTitleHint();
  // The words are back in the form and nowhere else, so a later card click must
  // offer them again rather than drop them.
  State.formEdited = true;
  saveForm();
  paintTakes();
  statusLine(t('Your words are back.'), 'good');
}

function dismissDraft() {
  State.draft = null;
  paintDraft();
}

/* Start a new song, or a new cover, from the take on show.  The words and the score
   go; the settings stay (style, vocal, Harmony, plan variety, length, interpretation,
   seed), so the next song can be in the same vein.  The loaded take lets go of the
   column, so Render and Replan cannot act on it by mistake.  A cover keeps its
   recording and goes back to that recording's own transcription. */
async function startFresh() {
  var noun = { cover: 'cover', song: 'song', inst: 'instrumental' }[State.mode] || 'song';
  if (scoreIsDirty() && !await confirmModal({
    title: t('Discard score changes'),
    message: t('The score has changes that are not saved. Start a new {noun} and discard them?', { noun: noun }),
    confirmText: t('Discard changes'),
    danger: true
  })) {
    return false;
  }
  if (formIsDraft()) { stashDraft(); }
  var cover = State.mode === 'cover';
  setSelection({});
  // The editor reads its take from here: left behind, it kept the last take's player on a new one.
  State.formTake = null;
  $('title').value = '';
  setTitleSaveStatus('');
  if (State.mode !== 'inst') {
    $('lyrics').value = '';
    if ($('write-brief')) { $('write-brief').value = ''; }
    paintSongPlan();
  } else {
    // A new instrumental keeps the way its structure is given (YuE2 decides, sections, timed) like a setting, but
    // starts from the usual sections, not the last one's: a long list left from before is not what a new piece wants.
    STRUCTURE.sections = usualSections();
    State.newStructure = false;
  }
  $('abc').value = '';
  scoreBaseline('');
  setChart('');
  showPlanLength('');
  if (cover || State.mode === 'inst') {
    // A new cover or instrumental starts with no recording, like any new take: its score and sections go with it.
    // Left chosen, an instrumental from a recording opened before showed that recording's sections on a new one.
    if ($('source-select')) { $('source-select').value = ''; }
    State.sourceByMode = State.sourceByMode || {};
    State.sourceByMode[State.mode] = '';
    paintSource();
    paintStructure();
  }
  if (!cover) {
    $('score-badge').textContent = t('no plan yet');
    $('score-badge').className = 'badge';
  }
  // A new take starts from the defaults, not from whatever the last one used.
  $('style').value = '';
  delete $('style').dataset.touched;
  // No style LoRA either: one chosen for the last take would bring its trigger word back into the style.
  showStyleLora({});
  if (typeof clearPersonaPick === 'function') { clearPersonaPick(); }
  $('max-duration').value = defaultCap();
  State.capTyped = false;
  State.capFromScore = false;
  followRecordingCap();
  if ($('variety')) { $('variety').value = 'normal'; }
  // Varied and Wide: where a new song starts (our own testing found it a good starting point).
  if ($('harmony')) { $('harmony').value = 1; paintHarmony(); }
  $('interpretation').value = 'wide';
  paintInterpretation();
  if ($('realaudio') && !$('realaudio').disabled) { $('realaudio').checked = true; }
  if ($('normalise')) { $('normalise').checked = false; }
  // A fresh seed, and not held: opening a take ticks "keep this seed" with its seed,
  // and a new take would otherwise reuse it.
  $('seed-fixed').checked = false;
  $('seed').value = Math.floor(Math.random() * 4294967295);
  if ($('mode')) { $('mode').value = 'full'; }
  // The Advanced settings too, and the ticks under the lyrics with them: a new take starts from the defaults.
  writeAdvancedSettings(ADVANCED_DEFAULTS);
  // And no message left from the last take: the recording's tempo warning, a LoRA install.
  paintSourceTempo(null);
  State.tempoQuiet = currentSource() ? currentSource().id : null;
  if ($('lora-install-status')) { $('lora-install-status').textContent = ''; $('lora-install-status').className = 'status'; }
  paintVocals();
  if (State.mode === 'inst' && typeof paintStructure === 'function') { paintStructure(); }
  State.formEdited = false;
  refreshTitleHint();
  syncEditor();
  saveForm();
  paintTakes();
  statusLine(cover
    ? t('New cover. Choose a recording, then add a title and lyrics.')
    : State.mode === 'inst' ? (instFromRecording()
      ? t('New instrumental. The recording stays selected: choose a style, then Create instrumental.')
      : t('New instrumental. Choose a style and a structure, then Write score plan.'))
    : t('New song. Write a title, style and lyrics, then Write score plan.'), 'good');
  $('title').focus();
  return true;
}

/* The take whose Jam pass is playing on the page (a pass is not in the library, so its Seed's card is the one that
   shows it playing), or null.  Read from the Jams kept in this browser, once for each pass played. */
var JAM_SEED_SEEN = { pass: null, seed: null };
function jamSeedPlaying() {
  var id = State.playing;
  if (!id || takeById(id)) { return null; }
  if (JAM_SEED_SEEN.pass === id) { return JAM_SEED_SEEN.seed; }
  var seed = null;
  try {
    var all = JSON.parse(localStorage.getItem('yue2.jam.sessions') || '{}');
    Object.keys(all).some(function (key) {
      var session = all[key];
      if (!session || !Array.isArray(session.passes) || !session.passes.some(function (p) { return p && p.id === id; })) { return false; }
      var first = session.passes.filter(function (p) { return p && p.isSeed; })[0];
      seed = (first && first.id) || (key.indexOf('take:') === 0 ? key.slice(5) : null);
      return true;
    });
  } catch (err) { seed = null; }
  JAM_SEED_SEEN = { pass: id, seed: seed };
  return seed;
}

/* How many passes this take's Jam holds (its session, kept in this browser), so its card can show it has a Jam. */
function jamPasses(id) {
  try {
    var all = JSON.parse(localStorage.getItem('yue2.jam.sessions') || '{}');
    var session = all['take:' + id];
    return session && Array.isArray(session.passes) ? session.passes.filter(function (p) { return p && !p.isSeed && p.id !== id; }).length : 0;
  } catch (err) { return 0; }
}

function takeById(id) {
  return State.takes.filter(function (take) { return take.id === id; })[0] ||
    // A Jam pass open in the editor is not in the library's list, but it is the take on show.
    (State.formTake && State.formTake.id === id && State.formTake.space_id === '__jam__' ? State.formTake : null);
}

/* Whether the take in the editor is a Jam pass (opened from its card in Jam): what the editor makes from it is a new
   take in the Jam's space, and nothing is written back onto the pass. */
function jamPassInEditor() {
  return Boolean(State.formTake && State.formTake.space_id === '__jam__' && State.formTake.id === takeIdInEditor());
}

/* Deleting takes one at a time is slow in a space with many, so cards can be
   picked and one button removes the lot. The button names the count and the
   confirmation names the takes, because this cannot be undone. */
function pickedIds() {
  return Object.keys(State.picked).filter(function (id) { return State.picked[id]; });
}

/* ---------------------------------------------------------- takes inside a take
   Takes made from a take with Variations, Try more or Checkpoints are kept inside it.  The
   list shows the take; its Inside button opens a panel under its card with the takes it
   holds, and while that is open the list's tools (Select all, the filters, Compare, Delete,
   previous and next) work on the takes in the panel.  A search finds takes wherever they
   are, so while one is on there are no panels: what is found is shown flat. */
function insideOpen() {
  return State.inside && !State.search ? State.inside.id : null;
}

function insideTakes() {
  return insideOpen() ? (State.inside.takes || []) : [];
}

function passesFilters(take) {
  if (State.kinds && State.kinds.length && State.kinds.indexOf(take.kind) < 0) { return false; }
  return State.filter === 'all' || (State.filter === 'favourite' && take.favourite);
}

// The cards of the space: the take whose insides are open stays whatever the filters say.
function listedTakes() {
  var open = insideOpen();
  return (State.listed || []).filter(function (take) { return take.id === open || passesFilters(take); });
}

// The takes the list's tools act on: those inside the open take, or the space's.
function visibleTakes() {
  return insideOpen() ? insideTakes().filter(passesFilters) : listedTakes();
}

function toggleInside(id) {
  var closing = State.inside && State.inside.id === id;
  State.inside = closing ? null : { id: id, takes: [], fresh: true };
  State.takes = State.listed.slice();
  State.takesRaw = '';
  clearPicked();          // a pick belongs to the list it was made in
  // Closing is at once.  Opening waits the moment it takes to fetch what is inside, so the panel unfolds with its takes in it.
  if (closing) { paintTakes(); }
  return loadTakes().then(function () { if (State.inside && State.inside.fresh) { paintTakes(); } });
}

// Open a take's insides without disturbing what is ticked: for the moment its new takes are queued.
function openInside(id) {
  if (State.search || (State.inside && State.inside.id === id)) { return; }
  if (!(State.listed || []).some(function (take) { return take.id === id; })) { return; }
  State.inside = { id: id, takes: [], fresh: true };
  State.takes = State.listed.slice();
  State.takesRaw = '';
}

function heldBy(take) {
  return (take.children || 0) + (take.children_pending || 0);
}

/* The kinds of take a filter shows, in words: "song or cover". */
function kindWordsOf(kinds) {
  var words = { song: t('song'), cover: t('cover'), instrumental: t('instrumental') };
  return kinds.map(function (kind) { return words[kind] || kind; }).join(' ' + t('or') + ' ');
}

function insideWords(take) {
  var done = take.children || 0, making = take.children_pending || 0;
  if (!done && !making) { return t('Nothing inside this take yet'); }
  if (done && making) { return tn(done, '{n} take', '{n} takes') + ', ' + tn(making, 'and {n} more being made', 'and {n} more being made'); }
  return done ? tn(done, '{n} take', '{n} takes') : tn(making, '{n} take being made', '{n} takes being made');
}

// The panel under a take's card: the takes inside it, as cards of their own.
function insidePanel(mother, cardOf) {
  var all = insideTakes(), shown = all.filter(passesFilters), making = mother.children_pending || 0;
  var empty = '';
  if (!shown.length) {
    empty = all.length
      ? t('No {value}{value2}takes inside this one.', { value: State.filter === 'favourite' ? t('starred') + ' ' : '', value2: State.kinds && State.kinds.length ? kindWordsOf(State.kinds) + ' ' : '' })
      : making ? t('Each take shows here when it is finished.')
      : t('Variations, Try more and Checkpoints put the takes they make in here.');
  }
  var fresh = State.inside && State.inside.fresh;
  if (State.inside) { State.inside.fresh = false; }
  return '<section class="take-inside' + (fresh ? ' opening' : '') + '" data-inside="' + mother.id + '">' +
    '<header>' + t('<strong>Inside “{title}”</strong>', { title: esc(mother.title) }) +
    '<span class="muted">' + esc(insideWords(mother)) + '</span>' +
    '<button class="chip action compact" data-act="inside" data-id="' + mother.id + '" title="' + t('Close, and show the space’s takes only') + '">' + t('Close') + '</button></header>' +
    (shown.length ? '<div class="take-inside-list">' + shown.map(cardOf).join('') + '</div>' : '<p class="hint">' + esc(empty) + '</p>') +
    '</section>';
}

function paintBulk() {
  paintCompareButton();
  var count = pickedIds().length;
  var inTrash = State.spaceId === 'trash';
  // While takes are picked, the row offers what can be done with them in place of what to show.
  var tools = $('pick-tools');
  if (tools) {
    tools.classList.toggle('hidden', !count);
    document.querySelector('.show-tools').classList.toggle('hidden', Boolean(count));
    $('picked-count').textContent = t('{count} picked', { count: count });
  }
  if (inTrash && $('compare-picked')) {
    $('compare-picked').classList.add('hidden');
  }
  var restoreBtn = $('bulk-restore');
  if (restoreBtn) {
    var canRestore = inTrash && count > 0;
    restoreBtn.classList.toggle('hidden', !canRestore);
    restoreBtn.textContent = count ? t('Restore {count}', { count: count }) : t('Restore');
    restoreBtn.disabled = !canRestore;
  }
  var button = $('bulk-delete');
  if (button) {
    button.classList.toggle('hidden', !count);
    button.textContent = count ? t('Delete {count}', { count: count }) : t('Delete');
    button.disabled = !count;
  }
  var selAll = $('select-all');
  if (selAll) {
    var visible = visibleTakes();
    var allPicked = visible.length > 0 && visible.every(function (take) {
      return !!State.picked[take.id];
    });
    selAll.disabled = visible.length === 0;
    var label = selAll.querySelector('.lbl') || selAll;
    label.textContent = allPicked ? t('Deselect all') : t('Select all');
    selAll.classList.toggle('active', allPicked);
    selAll.title = allPicked
      ? (insideOpen() ? t('Deselect all takes inside the open one') : t('Deselect all takes in this space'))
      : (visible.length === 0 ? t('No takes to select')
        : t('Select all {visibleCount}{value}', { visibleCount: visible.length, value: State.search ? ' ' + t('takes found') : (insideOpen() ? ' ' + t('takes inside the open one') : ' ' + t('takes in this space')) }));
  }
}

function toggleSelectAll() {
  var visible = visibleTakes();
  if (!visible.length) { return; }
  var allPicked = visible.every(function (take) {
    return !!State.picked[take.id];
  });
  if (allPicked) {
    visible.forEach(function (take) {
      delete State.picked[take.id];
    });
  } else {
    visible.forEach(function (take) {
      State.picked[take.id] = true;
    });
  }
  markPickedCards();
}

/* The cards on the page ticked as State.picked says. */
function markPickedCards() {
  var cards = document.querySelectorAll('#takes .take');
  Array.prototype.forEach.call(cards, function (card) {
    var id = card.dataset.id;
    var box = card.querySelector('input[data-act="pick"]');
    var isPicked = !!State.picked[id];
    if (box) { box.checked = isPicked; }
    card.classList.toggle('picked', isPicked);
  });
  paintBulk();
}

function clearPicked() {
  State.picked = {};
  paintBulk();
}

async function bulkRestore() {
  var ids = pickedIds();
  if (!ids.length) { return; }
  var done = 0;
  for (var i = 0; i < ids.length; i++) {
    statusLine(t('Restoring {value} of {idsCount}…', { value: done + 1, idsCount: ids.length }));
    try {
      await api('/api/takes/' + ids[i] + '/restore', { method: 'POST' });
      done += 1;
    } catch (err) {
      statusLine(t('Could not restore {value}: {message}', { value: takeById(ids[i]) ? takeById(ids[i]).title : ids[i], message: err.message }), 'bad');
      break;
    }
  }
  clearPicked();
  loadSpaces();
  loadTakes();
  if (done) { statusLine(tn(done, 'Restored {n} take.', 'Restored {n} takes.'), 'good'); }
}

async function bulkDelete() {
  var ids = pickedIds();
  if (!ids.length) { return; }
  var inTrash = State.spaceId === 'trash' || ids.every(function (id) { var take = takeById(id); return take && take.space_id === 'trash'; });
  var names = ids.map(function (id) {
    var take = takeById(id);
    return take ? take.title : id;
  });
  var shown = names.slice(0, 8).map(function (name) { return '• ' + name; }).join('\n');
  var more = names.length > 8 ? '\n' + t('and {n} more', { n: names.length - 8 }) : '';
  // A take goes with the takes inside it, so the warning counts those too.
  var within = ids.reduce(function (sum, id) { var take = takeById(id); return sum + (take ? heldBy(take) : 0); }, 0);
  if (!await confirmModal({
    title: inTrash
      ? tn(ids.length, 'Delete {n} take permanently', 'Delete {n} takes permanently')
      : tn(ids.length, 'Move {n} take to Trash', 'Move {n} takes to Trash'),
    message: inTrash
      ? tn(ids.length, 'Delete {n} take permanently?\n\n{shown}{more}{inside}\n\nIts audio and stems will be removed from disk. This cannot be undone.', 'Delete {n} takes permanently?\n\n{shown}{more}{inside}\n\nTheir audio and stems will be removed from disk. This cannot be undone.', { shown: shown, more: more, inside: within ? '\n\n' + (ids.length === 1 ? tn(within, 'The {n} take inside it will be deleted too.', 'The {n} takes inside it will be deleted too.') : tn(within, 'The {n} take inside them will be deleted too.', 'The {n} takes inside them will be deleted too.')) : '' })
      : tn(ids.length, 'Move {n} take to Trash?\n\n{shown}{more}{inside}\n\nYou can restore it from the Trash space or delete it permanently later.', 'Move {n} takes to Trash?\n\n{shown}{more}{inside}\n\nYou can restore them from the Trash space or delete them permanently later.', { shown: shown, more: more, inside: within ? '\n\n' + (ids.length === 1 ? tn(within, 'The {n} take inside it will move to Trash too.', 'The {n} takes inside it will move to Trash too.') : tn(within, 'The {n} take inside them will move to Trash too.', 'The {n} takes inside them will move to Trash too.')) : '' }),
    confirmText: inTrash ? t('Delete permanently') : t('Move to Trash'),
    danger: true
  })) {
    return;
  }
  releaseAudioIf(ids);
  var done = 0;
  for (var i = 0; i < ids.length; i++) {
    statusLine(inTrash
      ? t('Deleting {value} of {idsCount}…', { value: done + 1, idsCount: ids.length })
      : t('Moving {value} of {idsCount} to Trash…', { value: done + 1, idsCount: ids.length }));
    try {
      await api('/api/takes/' + ids[i], { method: 'DELETE' });
      done += 1;
    } catch (err) {
      statusLine(t('Could not delete {value}: {message}', { value: takeById(ids[i]) ? takeById(ids[i]).title : ids[i], message: err.message }), 'bad');
      break;
    }
  }
  clearPicked();
  loadSpaces();
  loadTakes();
  statusLine(inTrash
    ? tn(done, 'Deleted {n} take.', 'Deleted {n} takes.')
    : tn(done, 'Moved {n} take to Trash.', 'Moved {n} takes to Trash.'), 'good');
}

/* ------------------------------------------------------------- folding the takes ---
   A view, as Comfy and Fit are: folded, every card shows its head line — the title, the kind, the length
   and the age — the small row of its own buttons with the space at the left for notices, and the row of
   icons.  It is every card, so the takes inside a take, a new take and another space's takes come folded
   too, and it is kept on this browser across a reload.  (It was once kept as the ids of the cards folded,
   so a card that was not on the page at the time came open; a list kept from then means folded.) */
var FOLDED_KEY = 'yue2.takes.folded';
var FOLDED = null;

function foldedView() {
  if (FOLDED !== null) { return FOLDED; }
  FOLDED = false;
  try {
    var saved = JSON.parse(localStorage.getItem(FOLDED_KEY) || 'false');
    FOLDED = saved === true || (Array.isArray(saved) && saved.length > 0);
  } catch (err) { /* private mode: the view lasts as long as the page */ }
  return FOLDED;
}

/* Cards opened on their own while every card is folded: a folded card with stems opens from its Stems pill. */
var UNFOLDED = {};

function isFolded(id) { return foldedView() && !(id && UNFOLDED[id]); }

function saveFolded(on) {
  FOLDED = Boolean(on);
  try { localStorage.setItem(FOLDED_KEY, JSON.stringify(FOLDED)); } catch (err) { /* private mode */ }
}

function foldCard(card, on) {
  if (card) { card.classList.toggle('collapsed', Boolean(on)); }
}

/* A card opened on its own folds again at a click anywhere outside it. */
document.addEventListener('click', function (event) {
  // The path as the click went down: the button that opened the card redraws its icon, so the element clicked may
  // no longer be inside it by now.
  var path = event.composedPath ? event.composedPath() : [event.target];
  Array.prototype.forEach.call(document.querySelectorAll('#takes .take.opened'), function (card) {
    if (path.indexOf(card) < 0) { openOneCard(card, card.dataset.id, false); }
  });
});

/* One card opened, or folded again, while every card is folded: from its button top right, or its Stems pill. */
function openOneCard(card, id, open) {
  UNFOLDED[id] = Boolean(open);
  if (!card) { return; }
  foldCard(card, isFolded(id));
  card.classList.toggle('opened', Boolean(open) && foldedView());
  var pill = card.querySelector('.stems-pill');
  if (pill) {
    pill.setAttribute('aria-expanded', open ? 'true' : 'false');
    pill.title = open ? t('Fold this take again') : t('This take has stems: open it to see them');
  }
  var button = card.querySelector('.take-unfold');
  if (button) {
    var tip = open ? t('Fold this take again') : t('Open this take');
    button.setAttribute('aria-expanded', open ? 'true' : 'false');
    button.title = tip;
    button.setAttribute('aria-label', tip);
    button.innerHTML = icon(open ? 'refold' : 'unfold');
  }
}

/* An icon, lit while every take is folded; its tip says what a click does. */
function paintFoldAll() {
  var button = $('fold-toggle');
  if (!button) { return; }
  var folded = foldedView();
  button.classList.toggle('active', folded);
  button.setAttribute('aria-pressed', folded ? 'true' : 'false');
  button.title = folded ? t('Open every take again') : t('Fold every take down to its head line and its icons');
}

function paintTakes() {
  if (document.querySelector('.take-title-input')) { return; }
  if (_coverPopupAnchor && !_coverPopupAnchor.isConnected) { closeCoverPopup(true); }
  var list = listedTakes();
  State.paintedAt = Date.now();
  paintEdTakeTools();
  $('empty').style.display = list.length ? 'none' : 'block';
  var others = State.spaces.some(function (space) { return space.id !== State.spaceId && space.takes; });
  var kindWords = kindWordsOf(State.kinds || []);
  $('empty').textContent = State.kinds && State.kinds.length && !State.search
    ? t('No {value}{kindWords} takes in this space.', { value: State.filter === 'favourite' ? t('starred') + ' ' : '', kindWords: kindWords })
    : State.search
    ? t('No {value}takes match “{search}”{value2}', { value: State.filter === 'favourite' ? t('starred') + ' ' : '', search: State.search, value2: searchingEverywhere() ? ' ' + t('in any space.') : ' ' + t('in this space.') })
    : State.filter === 'favourite' ? t('No starred takes in this space.')
    : State.spaceId === 'trash' ? t('Trash is empty.')
    : others ? t('This space is empty. Create a take while it is on show, or move takes here with Move.')
    : t('Nothing yet. Start one with + Song, + Cover or + Instrumental.');
  var more = State.takesTotal - State.listed.length;
  $('takes-more').classList.toggle('hidden', more <= 0);
  $('takes-more').textContent = t('Show {more} more of {more2} older takes', { more: Math.min(more, 300), more2: more });
  var open = insideOpen();
  // The take that is playing, when it is one kept inside another: its card is only on show while that
  // take's panel is open, so with the panel shut the take that holds it says something inside is playing.
  var playingIn = State.playing && State.loadedTake && State.loadedTake.id === State.playing ? (State.loadedTake.parent_id || null) : null;
  var cardOf = function (take) {
    var status = take.status;
    var heardInside = Boolean(playingIn) && playingIn === take.id && take.id !== open;
    var meta = [];
    if (take.space_id && take.space_id !== State.spaceId) { meta.push(t('In {spaceName}', { spaceName: spaceName(take.space_id) })); }
    // Found by a search, a take inside another says which: in its own panel that is plain to see.
    if (take.parent_id && State.search) { meta.push(t('Inside {value}', { value: take.parent_title || t('another take') })); }
    var kindWord = take.kind === 'song' ? t('from a prompt') : (take.kind === 'instrumental' ? t('instrumental') : t('cover'));
    meta.push(kindWord);
    // The same three things in short, for a folded card: what it is, how long, how old.
    var shortMeta = [kindWord];
    if (take.duration) { shortMeta.push(secs(take.duration)); }
    if (take.duration) { meta.push(secs(take.duration)); }
    // The settings that shaped it come first, named, so a card can be read back
    // as the recipe that made it. Always shown, defaults included, so two cards
    // can be compared at a glance. A cover's plan is its recording, so Harmony and
    // Plan are only for takes whose plan was written.
    var written = take.kind === 'song' || take.kind === 'instrumental';
    if (written) { meta.push(t('Harmony: {toLowerCase}', { toLowerCase: (HARMONY_WORDS[take.harmony || 0] || HARMONY_WORDS[0]).toLowerCase() })); }
    var customised = samplingObject(take.sampling) || {};
    meta.push(t('Interpretation: {name}', { name: (INTERPRETATIONS[take.interpretation] || INTERPRETATIONS.standard).name.toLowerCase() }) +
      (customised.render ? ' ' + t('(custom)') : ''));
    // The recorded voice that sang it, by its name as it is now (none once the voice is deleted).
    var sungBy = take.voice_id && typeof VOICES !== 'undefined' && VOICES.list
      ? VOICES.list.filter(function (v) { return v.id === take.voice_id; })[0] : null;
    if (sungBy) { meta.push(t('Voice: {name}', { name: sungBy.name })); }
    if (written) { meta.push(t('Plan: {value}', { value: take.variety || 'normal' }) + (customised.plan ? ' ' + t('(custom)') : '')); }
    if (take.style_lora) {
      var kind = loraKind(take.style_lora);
      var clip = Number(take.style_lora_clip != null ? take.style_lora_clip : 1).toFixed(2);
      var model = Number(take.style_lora_model != null ? take.style_lora_model : 1).toFixed(2);
      var str = (kind === 'planner') ? ' (' + clip + ')'
              : (kind === 'decoder') ? ' (' + model + ')'
              : ' (' + clip + '/' + model + ')';
      meta.push(t('Style: {loraLabel}{str}', { loraLabel: loraLabel(take.style_lora), str: str }));
    }
    if (take.realaudio) { meta.push('realaudio'); }
    meta.push('seed ' + take.seed);
    if (take.sound_seed) { meta.push('voice ' + take.sound_seed); }
    if (take.mode === 'off') { meta.push(t('no score')); }
    // Which engine rendered it, where the app recorded one (renders from 0.0.53 on).
    if (take.engine) { meta.push(t('Engine: {value}', { value: { comfyui: 'ComfyUI', yue2cpp: 'yue2.cpp' }[take.engine] || take.engine })); }
    meta.push(age(take.created_at));
    shortMeta.push(age(take.created_at));
    var live = '';
    if (status === 'running' && take.live) {
      live = '<div class="take-meta">' + esc(tr(take.live.label) || t('working')) + ' \u00b7 ' + Math.round((take.live.progress || 0) * 100) + '%</div>';
    } else if (status === 'failed') {
      live = '<div class="take-status failed" title="' + esc(tr(take.error) || t('failed')) + '">' + esc(tr(take.error) || t('failed')) + '</div>';
    } else if (status === 'planned') {
      // An instrumental whose plan holds a vocal line is flagged before it is
      // rendered, so the warning arrives while it still saves you something.
      live = take.error
        ? '<button class="take-status sung" data-act="render" data-id="' + take.id + '">' + esc(tr(take.error)) + '</button>'
        : '<div class="take-status ready">' + t('plan ready') + '</div>';
    } else if (status !== 'done') {
      live = '<div class="take-meta">' + esc(status === 'queued' ? t('waiting for the engine') : status) + '</div>';
    } else if (State.normalising[take.id]) {
      // Takes a few seconds, and the cards are redrawn meanwhile, so the state is
      // kept here rather than on the button that was clicked.
      live = '<div class="take-status working">' + t('Normalising…') + '</div>';
    } else if (weakRender(take) && !(take.normalised && take.weak_dismissed)) {
      // A render that loses its footing comes out quiet from end to end, and
      // sounds thin or distorted. Another seed usually fixes it.
      // Normalising raises the level and nothing else, so a take that was quiet as
      // rendered keeps saying so, and a listen tells a good quiet take from a bad one.
      live = take.normalised
        ? '<div class="take-status weak with-x" title="' + t('Came out at {loudness} dB as rendered, far below the usual level, and has been normalised. Takes like this often sound thin or distorted, and some were only quiet.', { loudness: take.loudness.toFixed(1) }) + '">' +
          '<button class="status-undo" data-act="unnormalise" data-id="' + take.id + '" title="' + t('{normalisedTo} Click to undo it.', { normalisedTo: normalisedTo(take) }) + '">' +
          t('Weak render, normalised: try another seed if it sounds thin') + '</button>' +
          '<button class="status-x" data-act="dismiss-weak" data-id="' + take.id + '" title="' + t('It sounds fine: dismiss') + '" aria-label="' + t('Dismiss') + '">×</button></div>'
        : '<button class="take-status weak" data-act="normalise" data-id="' + take.id + '" title="' + t('Came out at {loudness} dB, far below the usual level. Takes like this often sound thin or distorted, and some are only quiet. If it still sounds wrong once normalised, try another seed.', { loudness: take.loudness.toFixed(1) }) + '">' + t('Weak render: click here to normalise, or try another seed') + '</button>';
    } else if (take.stopped_early && !take.note_dismissed) {
      // The model wrote the song's end before its score's last section, twice: the app
      // had already tried once more with a new seed.
      live = '<div class="take-status weak with-x" title="' + t('The render ended at {time}, before the last section of its score began, and did again when the app tried once more with a new seed. Render again for another try.', { time: clock(take.duration || 0) }) + '">' +
        '<span>' + t('Stopped before the last section: render again for the full song') + '</span>' +
        '<button class="status-x" data-act="dismiss-note" data-id="' + take.id + '" title="' + t('The end is fine: dismiss') + '" aria-label="' + t('Dismiss') + '">×</button></div>';
    } else if (take.ran_to_cap && !take.note_dismissed) {
      // The model never wrote the song's end, so it ran on until the Length cap, and was faded out there.
      live = '<div class="take-status weak with-x" title="' + t('The score ends well before the {max_duration} s cap, but the music kept going until the cap, where it was faded out. The end may loop or wander. Another seed usually ends properly.', { max_duration: Math.round(take.max_duration) }) + '">' +
        '<span>' + t('Ran to the length cap: may not end cleanly') + '</span>' +
        '<button class="status-x" data-act="dismiss-note" data-id="' + take.id + '" title="' + t('The end is fine: dismiss') + '" aria-label="' + t('Dismiss') + '">×</button></div>';
    } else if (take.normalised) {
      live = '<button class="take-status normalised" data-act="unnormalise" data-id="' + take.id +
        '" title="' + t('{normalisedTo} Click to go back to the level it was rendered at (N).', { normalisedTo: normalisedTo(take) }) + '">' + t('Normalised') + '</button>';
    }
    // While cards are folded, a take with stems says so, and the pill opens its card to them (the pill is shown
    // only on a folded card, or one it opened: styles.css).
    if ((take.stem_sets || []).length) {
      var stemsOpen = Boolean(UNFOLDED[take.id]);
      live += '<button class="take-status stems-pill" data-act="stems-open" data-id="' + take.id + '" aria-expanded="' + stemsOpen + '"' +
        ' title="' + esc(stemsOpen ? t('Fold this take again') : t('This take has stems: open it to see them')) + '">' + icon('stems') + t('Stems') + '</button>';
    }
    var id = ' data-id="' + take.id + '"';
    var inTrash = take.space_id === 'trash';
    var actions = '';
    if (inTrash) {
      if (take.has_audio) {
        var isTrashLive = State.playing === take.id;
        actions += tile('play' + (isTrashLive ? ' playing' : ''), isTrashLive ? 'pause' : 'play',
                        isTrashLive ? t('Pause') : t('Play'), 'data-act="play"' + id,
                        isTrashLive ? t('Pause — Pause audio playback') : t('Play — Listen to this take (Spacebar)'));
      }
      actions += tile('restore', 'restore', t('Restore'), 'data-act="restore"' + id,
                      t('Restore — Move this take back out of Trash'));
      actions += tile('del', 'trash', t('Delete permanently'), 'data-act="del"' + id,
                      t('Delete permanently (D) — Remove this take and its files for good'));
    } else {
      if (status === 'queued' || status === 'running') {
        actions += tile('del', 'stop', t('Cancel'), 'data-act="cancel"' + id,
                        t('Cancel — Stop this job and remove from queue'));
      }
      if (status === 'planned') {
        actions += tile('go', 'render', t('Render'), 'data-act="render"' + id,
                        t('Render — Synthesize audio for this take'));
        actions += tile('again', 'again', t('Replan'), 'data-act="replan"' + id,
                        t('Replan — Generate a new song plan from prompt'));
      }
      if (status === 'failed') {
        // A failure leaves a dead end unless it can be retried. A take with a score
        // failed while rendering; one without failed while planning.
        if (take.abc && take.abc.length > 50) {
          actions += tile('go', 'render', t('Render'), 'data-act="render"' + id,
                          t('Render — Retry synthesizing audio for this take'));
        } else {
          actions += tile('again', 'again', t('Replan'), 'data-act="replan"' + id,
                          t('Replan — Try planning again from prompt'));
        }
        // A restarted job leaves a take that often still holds its audio or its score.
        // Clear puts it back to whatever it reached, without another run.  A take that
        // failed while planning holds neither, so there is nothing to go back to: the
        // server refuses, and the button would only look broken.
        if (take.has_audio || (take.abc && take.abc.trim())) {
          actions += tile('go', 'check', t('Clear'), 'data-act="clear"' + id,
                          t('Clear — Reset failed state and restore take'));
        }
        // Again comes from the branches below when there is audio, and from here when
        // there is not, so a failed take never shows it twice.
        if (!take.has_audio) {
          actions += tile('again', 'again', t('Again'), 'data-act="again"' + id,
                          t('Again — Re-plan this song with a fresh seed'));
        }
      }
      if (take.abc && take.abc.length > 50) {
        actions += tile('score', 'score', t('Score'), 'data-act="open"' + id,
                        t('Score — View and edit the ABC score notation and piano roll'));
      }
      if (take.has_audio) {
        // Named carefully: `live` above already holds the status line for this card,
        // and var is function scoped, so reusing the name printed true or false there.
        var isLive = State.playing === take.id;
        actions += tile('play' + (isLive ? ' playing' : '') + (heardInside ? ' inside-playing' : ''), isLive ? 'pause' : 'play',
                        isLive ? t('Pause') : t('Play'), 'data-act="play"' + id,
                        heardInside ? t('A take inside this one is playing: “{title}”. Open Inside to see it, or click to play this take instead', { title: State.loadedTake.title })
                          : (isLive ? t('Pause — Pause audio playback') : t('Play — Listen to this take (Spacebar)')));
        actions += downloadTile(take);
        actions += tile('stems', 'stems', t('Stems'), 'data-act="stems"' + id,
                        t('Stems — Separate vocals, instruments, drums, and bass tracks'));
        actions += tile('again', 'again', t('Again'), 'data-act="again"' + id,
                        t('Again — Re-plan this song with a fresh seed'));
        actions += tile('playlist', 'playlist', t('Playlist'), 'data-act="playlist"' + id,
                        t('Add to playlist (P)'));
      }
      actions += tile('star' + (take.favourite ? ' on' : ''), 'star', t('Star'), 'data-act="star"' + id,
                      take.favourite ? t('Starred (S) — Click to remove from favourites') : t('Star (S) — Add to favourites'));
      actions += tile('del', 'trash', t('Delete'), 'data-act="del"' + id,
                      t('Move to Trash (D) — Move this take to the Trash space'));
    }
    var classes = 'take';
    if (State.picked[take.id]) { classes += ' picked'; }
    if (State.playing === take.id || jamSeedPlaying() === take.id) { classes += ' playing'; }
    if (take.id === open) { classes += ' holding'; }
    if (!take.parent_id && heldBy(take) > 0) { classes += ' has-inside'; }     // a take that holds takes is a shade lighter
    // The Inside button is on a take that holds takes, lit, and its tip says how many.  A take that holds
    // none has no such button: there is nothing for it to open.
    var holds = !take.parent_id && !State.search && heldBy(take) > 0;
    var insideTile = holds
      ? '<button class="take-move inside lit' + (take.id === open ? ' active' : '') + (heardInside && !take.has_audio ? ' inside-playing' : '') +
        '" data-act="inside"' + id + ' title="' + t('Inside — {insideWords}', { insideWords: esc(insideWords(take)) }) + '" aria-label="' + t('Takes inside this one') + '"' +
        ' aria-expanded="' + (take.id === open ? 'true' : 'false') + '">' + icon('inside') + '</button>'
      : '';
    // The rack's button is lit when the rack changes how this take sounds.
    var mastered = Boolean(window.Rack && typeof window.Rack.hasActiveMastering === 'function' && window.Rack.hasActiveMastering(take.id));
    // The left column points at a take either through the editor, or through a
    // cover retake, where the score in the box belongs to the source.
    if ((selectedTakeId() || takeIdInEditor()) === take.id) {
      // tone-*, not song/cover: a plain .cover class belongs to the 46px tile.
      classes += ' editing ' + ({ song: 'tone-song', instrumental: 'tone-inst' }[take.kind] || 'tone-cover');
    }
    var coverTip = take.kind === 'song'
      ? t('Song — written from a prompt')
      : (take.kind === 'instrumental'
          ? t('Instrumental — created without vocal tracks')
          : t('Cover — reimagined from a source recording'));
    // The small buttons for what is done now and then.  They sit on the status line, to the right, and not
    // beside the title, which on a narrow card they left room for a letter or two of.  Takes in Trash keep
    // only the three action tiles (play, restore, delete permanently).
    var corner = inTrash ? '' : '<div class="take-corner">' +
          (take.abc && take.abc.length > 50 && status !== 'queued' && status !== 'running'
            ? '<button class="take-move" data-act="revoice"' + id + ' title="' + t('Sing again — The same score with a new seed. The backing and phrasing come out new; with a style LoRA the voice usually stays close') + '"' +
              ' aria-label="' + t('Sing again') + '">' + icon('voice') + '</button>' +
              (take.parent_id ? '' :
              '<button class="take-move" data-act="variations"' + id + ' title="' + t('Variations (Shift+V) — Render this score in other interpretations. They are kept inside this take') + '"' +
              ' aria-label="' + t('Variations') + '">' + icon('variations') + '</button>' +
              '<button class="take-move" data-act="tries"' + id + ' title="' + t('Try more (T) — The same score and words again with new seeds, or at other Planner strengths. They are kept inside this take') + '"' +
              ' aria-label="' + t('Try more') + '">' + icon('dice') + '</button>')
            : '') +
          insideTile +
          (take.parent_id
            ? '<button class="take-move" data-act="promote"' + id + ' title="' + t('Take out — Make this a take of its own, in the space’s list') + '"' +
              ' aria-label="' + t('Take out') + '">' + icon('out') + '</button>'
            : '') +
          (status === 'done' && take.has_audio && !take.normalised && !State.normalising[take.id]
            ? '<button class="take-move" data-act="normalise"' + id + ' title="' + t('Normalise (N) — Bring this take to the usual loudness. The file as rendered is kept') + '"' +
              ' aria-label="' + t('Normalise') + '">' + icon('level') + '</button>'
            : '') +
          (jamPasses(take.id)
            ? '<button class="take-move jammed' + (jamSeedPlaying() === take.id ? ' jam-live' : '') + '" data-act="jam"' + id + ' title="' + tn(jamPasses(take.id), 'Jam (J) — This take has {n} Jam pass. Open it in Jam', 'Jam (J) — This take has {n} Jam passes. Open it in Jam') + '" aria-label="' + t('Jam') + '">' +
              '<span class="jam-j" aria-hidden="true">J</span></button>'
            : '') +
          '<button class="take-move' + (window.Rack && window.Rack.isOpen && window.Rack.currentTakeId === take.id ? ' active' : '') + (mastered ? ' mastered' : '') +
            '" data-act="mastering"' + id + ' title="' + t('Mastering Rack (M) — Vintage EQ, Compressor, Limiter{value}', { value: mastered ? t('. This take is mastered') : '' }) + '" aria-label="' + t('Mastering Rack') + '">' +
            icon('mastering') + '</button>' +
          '<button class="take-move" data-act="details"' + id + ' title="' + t('Details (I) — What this take was made with') + '" aria-label="' + t('Details') + '">' +
            icon('info') + '</button>' +
          '<button class="take-move note' + (take.take_note ? ' lit' : '') + '" data-act="note"' + id + ' title="' + esc(noteTip(take)) + '" aria-label="' + t('Note') + '">' +
            icon('note') + '</button>' +
          (take.parent_id ? '' :
          '<button class="take-move" data-act="move"' + id + ' title="' + t('Move — Move to another space{value}', { value: heldBy(take) ? t(', with the takes inside it') : '' }) + '" aria-label="' + t('Move') + '">' +
            icon('move') + '</button>') +
        '</div>';
    // The take's picture, made while it rendered, lies faintly behind the card.
    // The playing take's edge pulses on its beat, from its score's tempo, in step with where the song is.
    var beat = State.playing === take.id || jamSeedPlaying() === take.id ? takeBeat(take) : null;
    var looks = (take.art ? '--take-art: url(&quot;' + esc(artThumb(take.art)) + '&quot;);' : '') + (beat ? beatStyle(beat) : '');
    if (beat) { classes += ' on-beat'; }
    var art = looks ? ' style="' + looks + '"' : '';
    var hasArt = Boolean(take.art);
    var coverCls = 'cover ' + ({ song: 'grad-song', instrumental: 'grad-inst' }[take.kind] || 'grad-cover') + (hasArt ? ' has-art' : '');
    var coverTipText = hasArt
      ? t('{value}Album cover (hover or click to view)', { value: take.title ? esc(take.title) + ' \u2014 ' : '' })
      : esc(coverTip);
    var coverAttr = hasArt
      ? ' data-act="cover-pic" data-id="' + take.id + '" data-art="' + esc(take.art) + '" data-title="' + esc(take.title) + '" role="button" tabindex="0" title="' + coverTipText + '" aria-label="' + coverTipText + '"'
      : ' data-act="cover-make" data-id="' + take.id + '" data-title="' + esc(take.title) + '" title="' + coverTipText + '" aria-label="' + coverTipText + '"';
    var folded = isFolded(take.id);
    return '<article class="' + classes + (take.art ? ' with-art' : '') + (folded ? ' collapsed' : '') +
      (foldedView() && UNFOLDED[take.id] ? ' opened' : '') + '" data-id="' + take.id + '"' + art + '>' +
      '<div class="take-head">' +
        '<div class="take-icon">' +
          '<div class="' + coverCls + '"' + coverAttr + '>' + initials(take.title) + '</div>' +
          '<label class="pick" title="' + t('Select this take for bulk actions or batch deleting') + '">' +
            '<input type="checkbox" data-act="pick"' + id + (State.picked[take.id] ? ' checked' : '') + '>' +
          '</label>' +
        '</div>' +
        // Folded, a card can open on its own: this button, top right, shown only while cards are folded.
        '<button class="take-unfold" data-act="unfold" data-id="' + take.id + '" aria-expanded="' + Boolean(UNFOLDED[take.id]) + '"' +
          ' title="' + esc(UNFOLDED[take.id] ? t('Fold this take again') : t('Open this take')) + '" aria-label="' +
          esc(UNFOLDED[take.id] ? t('Fold this take again') : t('Open this take')) + '">' + icon(UNFOLDED[take.id] ? 'refold' : 'unfold') + '</button>' +
        '<div class="take-headtext">' +
          '<div class="take-title" data-act="rename" data-id="' + take.id + '" title="' + t('{title} — double-click to rename', { title: esc(take.title) }) + '">' + esc(take.title) + '</div>' +
          '<div class="take-meta" title="' + esc(meta.join(' \u00b7 ')) + '">' + esc(meta.join(' \u00b7 ')) + '</div>' +
          '<div class="take-meta take-meta-short" title="' + esc(meta.join(' \u00b7 ')) + '">' + esc(shortMeta.join(' \u00b7 ')) + '</div>' +
        '</div>' +
      '</div>' +
      '<div class="take-style" title="' + esc(take.style) + '">' + esc(take.style) + '</div>' +
      '<div class="take-live">' + live + corner + '</div>' +
      '<div class="take-actions">' + actions + '</div>' +
      stemsBlock(take) +
    '</article>';
  };
  $('takes').innerHTML = list.map(function (take) {
    return cardOf(take) + (take.id === open ? insidePanel(take, cardOf) : '');
  }).join('');
  paintBulk();
  paintSheet();
  paintFoldAll();
}

/* Takes normalised before the level could be chosen have none recorded; all were -14. */
/* How often the playing take's edge pulses, in seconds of the song: every other beat of its score's tempo line
   (Q:1/4=), or of "NN BPM" in its style (on every beat it was too busy); null when it has neither. */
function takeBeat(take) {
  var match = /^Q:\s*1\/4\s*=\s*(\d+)/m.exec(take.abc || '') || /(\d{2,3})\s*bpm\b/i.exec(take.style || '');
  var bpm = match ? parseInt(match[1], 10) : 0;
  return bpm >= 40 && bpm <= 240 ? 120 / bpm : null;
}

/* The pulse's length and where in it to start, so its flash falls on the beat at the point the song is at; in the
   player's time, so it follows the speed control. */
function beatStyle(beat) {
  var audio = $('audio');
  var rate = (audio && audio.playbackRate) || 1;
  var into = audio ? (audio.currentTime || 0) % beat : 0;
  // The delay twice: the card's own, and as a value the J of a playing Jam pass takes up, so it beats in step.
  return '--take-beat: ' + (beat / rate).toFixed(4) + 's; animation-delay: -' + (into / rate).toFixed(4) + 's; --take-beat-at: -' + (into / rate).toFixed(4) + 's;';
}

/* Back in step when playback starts, jumps or changes speed: the pulse is set again from where the song is. */
function keepBeat() {
  if (!State.playing) { return; }
  var shown = jamSeedPlaying() || State.playing;     // a Jam pass beats on its Seed's card
  var card = document.querySelector('.take.on-beat[data-id="' + shown + '"]');
  var take = card && takeById(shown);
  var beat = take && takeBeat(take);
  if (!beat) { return; }
  var parts = beatStyle(beat).split(';');
  card.style.setProperty('--take-beat', parts[0].split(':')[1].trim());
  card.style.animation = 'none';
  void card.offsetWidth;                       // let the animation go, so it starts again from the delay below
  card.style.animation = '';
  card.style.animationDelay = parts[1].split(':')[1].trim();
  card.style.setProperty('--take-beat-at', parts[1].split(':')[1].trim());
  var j = card.querySelector('.take-move.jam-live .jam-j');
  if (j) { j.style.animation = 'none'; void j.offsetWidth; j.style.animation = ''; }
}

function normalisedTo(take) {
  var level = take.normalised_to == null ? -14 : take.normalised_to;
  return t('Normalised to {value}{level} LUFS.', { value: level < 0 ? '\u2212' : '', level: Math.abs(level) });
}

function startRenameTake(titleEl, takeId) {
  var take = takeById(takeId);
  if (!take) { return; }
  if (titleEl.querySelector('input')) { return; }

  var currentTitle = take.title;
  var input = document.createElement('input');
  input.type = 'text';
  input.className = 'take-title-input';
  input.value = currentTitle;
  input.maxLength = 200;
  input.title = t('Press Enter to save, Esc to cancel');

  titleEl.textContent = '';
  titleEl.appendChild(input);
  if (window.getSelection) {
    var sel = window.getSelection();
    if (sel && sel.removeAllRanges) { sel.removeAllRanges(); }
  }
  input.focus();
  input.select();

  var finished = false;

  async function finish(save) {
    if (finished) { return; }
    finished = true;
    var newTitle = input.value.trim();
    if (save && newTitle && newTitle !== currentTitle) {
      try {
        var updated = await api('/api/takes/' + takeId + '/rename', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ title: newTitle })
        });
        take.title = updated.title;
        if ((selectedTakeId() || takeIdInEditor()) === takeId) {
          $('title').value = updated.title;
          saveForm();
        }
        var card = titleEl.closest('.take');
        if (card) {
          var cover = card.querySelector('.cover');
          if (cover) {
            cover.textContent = initials(updated.title);
            if (cover.dataset.art) {
              cover.dataset.title = updated.title;
              cover.title = t('{title} — Album cover (hover or click to view)', { title: updated.title });
              cover.setAttribute('aria-label', t('{title} — Album cover', { title: updated.title }));
            }
          }
        }
        statusLine(t('Renamed take to “{title}”.', { title: updated.title }), 'good');
      } catch (err) {
        statusLine(t('Could not rename take: {message}', { message: err.message }), 'bad');
      }
    }
    titleEl.textContent = take.title;
  }

  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') {
      e.preventDefault();
      finish(true);
    } else if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      finish(false);
    }
  });

  input.addEventListener('blur', function () {
    finish(true);
  });

  input.addEventListener('click', function (e) {
    e.stopPropagation();
  });
  input.addEventListener('dblclick', function (e) {
    e.stopPropagation();
  });
}

/* The play tile is a toggle. The active one pulses, shows a pause icon, and stops
   the audio when pressed again, so the live take is obvious at a glance. */
function togglePlay(id) {
  if (window.Rack && typeof window.Rack.resume === 'function') {
    window.Rack.resume();
  }
  var audio = $('audio');
  if (State.playing === id && !audio.paused) {
    audio.pause();          // keeps currentTime, so Play resumes where it stopped
    State.playing = null;
    paintTakes();
    paintBulk();
    paintTransport();
    return;
  }
  playTake(id);
}

/* The small copy of a take's picture, for the faint backgrounds and the little cover: the picture itself is a
   megabyte or more, and a page of cards fetched every one whole.  A server from before sends the picture. */
function artThumb(url) {
  if (!url || url.indexOf('/art.png') < 0 || url.indexOf('drawn') >= 0) { return url || ''; }
  return url + (url.indexOf('?') >= 0 ? '&' : '?') + 'thumb=1';
}

function paintNpCover(take) {
  var el = $('np-cover');
  if (!el) { return; }
  el.className = 'np-cover ' + ({ song: 'grad-song', instrumental: 'grad-inst' }[(take && take.kind) || ''] || 'grad-cover');
  if (take && take.art) {
    var bg = 'url("' + artThumb(take.art).replace(/"/g, '') + '")';
    if (el.style.backgroundImage !== bg) {
      el.style.backgroundImage = bg;
      el.style.backgroundSize = 'cover';
      el.style.backgroundPosition = 'center';
    }
  } else {
    el.style.backgroundImage = '';
  }
}
window.paintNpCover = paintNpCover;

function playTake(id, fallbackTake) {
  if (window.Jam && typeof window.Jam.stopSyncForMain === 'function') {
    window.Jam.stopSyncForMain();
  }
  if (window.Rack && typeof window.Rack.resume === 'function') {
    window.Rack.resume();
  }
  if (window.PianoRoll && window.PianoRoll.isPlaying) {
    window.PianoRoll.stop();
  }
  var take = State.takes.filter(function (t) { return t.id === id; })[0];
  // The take loaded in the player may belong to a space no longer on screen.
  if (!take && State.loadedTake && State.loadedTake.id === id) { take = State.loadedTake; }
  if (!take && State.playlistQueue) {
    for (var pqi = 0; pqi < State.playlistQueue.length; pqi++) {
      if (State.playlistQueue[pqi].id === id) { take = State.playlistQueue[pqi]; break; }
    }
  }
  if (!take && State.activePlaylist && State.activePlaylist.items) {
    for (var api_i = 0; api_i < State.activePlaylist.items.length; api_i++) {
      if (State.activePlaylist.items[api_i].id === id) { take = State.activePlaylist.items[api_i]; break; }
    }
  }
  if (!take && fallbackTake && fallbackTake.id === id) { take = fallbackTake; }
  if (!take) { return; }
  State.loadedTake = take;
  State.playing = id;
  State.audition = null;
  State.playRequestedAt = Date.now();
  wave.kind = take.kind;   // the waveform takes the colour of what is playing
  var audio = $('audio');
  var version = take.normalised ? '?level=normalised' : '';
  var url = '/api/takes/' + id + '/audio' + version;
  if (State.loadedId === id && audio.src) {
    // Same take: resume.  Assigning src again would reload the media and throw the
    // position away, which is what made Pause behave like Stop.
    if (audio.ended) { audio.currentTime = 0; }
    audio.play().catch(function () {});
  } else {
    State.loadedId = id;
    audio.src = url;
    audio.play().catch(function () {});
    loadWave(url, '/api/takes/' + id + '/peaks' + version);
  }
  npTitle(take.title, id, take.space_id === '__jam__' ? t('Open in Jam') : '');
  var position = take._jamLabel ? null : takePosition(id);
  $('np-meta').textContent = take._jamLabel
    ? take._jamLabel + (take.duration ? ' \u00B7 ' + secs(take.duration) : '')
    : (position ? t('take {index} of {total} ·', { index: position.index, total: position.total }) + ' ' : '') +
      (take.duration ? secs(take.duration) : (take.style || '').slice(0, 60));
  paintNpCover(take);
  updateMediaSession(take);
  if (window.Rack) { window.Rack.onTake(take); }
  if (window.Visualizer) { window.Visualizer.setTake(take); }
  paintTransport();
  paintTakes();
  if (typeof paintPlaylistActiveRow === 'function') { paintPlaylistActiveRow(); }
}

/* ------------------------------------------------------------- transport ---
   The bar is the only way to control playback: the native audio element is
   hidden, so these buttons are it. Previous and next walk the library in the
   order the cards are shown. */
var SPEEDS = [0.75, 1, 1.25, 1.5];
var SPEED_LABELS = ['0.75x', '1.0x', '1.25x', '1.5x'];
var speedIndex = 1;

function playableTakes() {
  if (State.activeView === 'playlists' && State.playlistQueue && State.playlistQueue.length) {
    return State.playlistQueue;
  }
  return (insideOpen() ? insideTakes() : State.listed).filter(function (take) { return take.has_audio; });
}

function currentTakeId() {
  return State.playing || State.loadedId || null;
}

function currentTake() {
  var id = currentTakeId();
  for (var i = 0; i < State.takes.length; i++) {
    if (State.takes[i].id === id) { return State.takes[i]; }
  }
  return State.loadedTake && State.loadedTake.id === id ? State.loadedTake : null;
}

function takePosition(id) {
  var list = playableTakes();
  for (var i = 0; i < list.length; i++) {
    if (list[i].id === id) { return { index: i + 1, total: list.length }; }
  }
  return null;
}

function activateTakeRecording(take) {
  if (!take) { return; }
  var audio = $('audio');
  if (!audio) { return; }

  // If audio is currently playing, do not stop or interrupt playback,
  // and do not alter the active playback's mastering rack settings.
  // The selected take remains highlighted and will be played if Spacebar or the play icon is pressed.
  if (!audio.paused && !audio.ended) {
    return;
  }

  // 1. If the take has rendered audio, load its audio into the transport bar
  if (take.has_audio) {
    var version = take.normalised ? '?level=normalised' : '';
    var url = '/api/takes/' + take.id + '/audio' + version;
    var peaksUrl = '/api/takes/' + take.id + '/peaks' + version;
    var isLoaded = (State.loadedId === take.id && (audio.src || audio.currentSrc));

    if (audio && !audio.paused) {
      audio.pause();
    }
    State.playing = null;
    State.audition = null;
    State.loadedId = take.id;
    State.loadedTake = take;
    wave.kind = take.kind;

    if (!isLoaded) {
      audio.src = url;
      loadWave(url, peaksUrl);
    }
    npTitle(take.title, take.id);
    var position = takePosition(take.id);
    $('np-meta').textContent = (position ? t('take {index} of {total} ·', { index: position.index, total: position.total }) + ' ' : '') +
      (take.duration ? secs(take.duration) : (take.style || '').slice(0, 60));
    paintNpCover(take);
    $('t-now').textContent = secs(audio.currentTime || 0);
    $('t-total').textContent = take.duration ? secs(take.duration) : '--:--';
    updateMediaSession(take);
    if (window.Rack) { window.Rack.onTake(take); }
    if (window.Visualizer) { window.Visualizer.setTake(take); }
    paintTransport();
    return;
  }

  // 2. Otherwise if the take has a source recording (cover / instrumental from recording), load that
  if (take.source_id && typeof sourceById === 'function') {
    var source = sourceById(take.source_id);
    if (source) {
      if (State.audition === source.id && !audio.paused && !audio.ended) {
        return;
      }
      var isMidi = Boolean(source.filename && source.filename.match(/\.midi?$/i));
      var sel = $('score-sf2-select');
      var activeSf2 = sel && sel.value ? sel.value : '';
      var sf2Param = activeSf2 ? '?sf2=' + encodeURIComponent(activeSf2) : '';
      var sfLabel = (sel && sel.selectedOptions && sel.selectedOptions[0])
        ? sel.selectedOptions[0].textContent
        : (activeSf2 ? activeSf2.replace(/_/g, ' ').replace(/\.sf2$/i, '') : 'SoundFont');
      var url = isMidi
        ? '/api/sources/' + source.id + '/rendered-audio' + sf2Param
        : '/api/sources/' + source.id + '/audio';
      var peaksUrl = '/api/sources/' + source.id + '/peaks' + (isMidi ? sf2Param : '');
      var isLoaded = (State.audition === source.id && (audio.src || audio.currentSrc));

      if (audio && !audio.paused) {
        audio.pause();
      }
      State.playing = null;
      State.loadedId = null;
      State.loadedTake = null;
      State.audition = source.id;
      State.auditionLoading = false;
      wave.kind = 'cover';

      if (!isLoaded) {
        audio.src = url;
        loadWave(url, peaksUrl);
      }
      npTitle(source.title);
      $('np-meta').textContent = isMidi ? (t('MIDI Recording ({sfLabel})', { sfLabel: sfLabel })) : t('the recording being covered');
      $('np-cover').className = 'np-cover grad-cover';
      updateMediaSession({ title: source.title, style: isMidi ? ('MIDI Recording (' + sfLabel + ')') : 'the recording being covered' });
      paintTransport();
      paintAudition();
      return;
    }
  }

  // 3. Take has neither rendered audio nor a source recording (planned / queued prompt song)
  if (audio && !audio.paused) {
    audio.pause();
  }
  State.playing = null;
  State.audition = null;
  State.loadedId = null;
  State.loadedTake = take;
  audio.removeAttribute('src');
  wave.peaks = null;
  wave.rmss = null;
  wave.ratio = 0;
  drawWave();
  npTitle(take.title || t('Untitled take'), take.id);
  $('np-meta').textContent = take.status === 'planned' ? t('plan ready (no audio yet)') : (take.status ? t('{status} (no audio yet)', { status: take.status }) : t('no audio yet'));
  paintNpCover(take);
  $('t-now').textContent = '0:00';
  $('t-total').textContent = '--:--';
  if (window.Rack) { window.Rack.onTake(take); }
  if (window.Visualizer) { window.Visualizer.setTake(take); }
  paintTransport();
}

function stepTake(delta) {
  if (window.Jam && window.Jam.isOpen() && typeof window.Jam.stepPass === 'function' && window.Jam.stepPass(delta)) {
    return;
  }
  var list = playableTakes();
  if (!list.length) { return; }
  var id = currentTakeId();
  var index = -1;
  for (var i = 0; i < list.length; i++) { if (list[i].id === id) { index = i; } }
  var next = index === -1 ? 0 : (index + delta + list.length) % list.length;
  // The left column follows, as it does for Play on a card: a take you are hearing
  // is the take whose seed and settings you see.
  selectTake(list[next]);
  playTake(list[next].id);
}

function nudge(seconds) {
  if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
    window.Jam.syncNudge(seconds);
    ABLOOP.last = (window.Jam.syncClock() || {}).currentTime || 0;
    return;
  }
  var audio = $('audio');
  if (!audio.duration || !isFinite(audio.duration)) { return; }
  audio.currentTime = Math.max(0, Math.min(audio.duration, audio.currentTime + seconds));
  updateTimes();
}

function editorTake() {
  if (State.formTake && State.formTake.id) {
    return takeById(State.formTake.id) || State.formTake;
  }
  var id = selectedTakeId();
  return id ? takeById(id) : null;
}

var _lastSecsCur = -1;
var _lastSecsDur = -1;

function updateTimes() {
  var cur = 0;
  var dur = 0;
  if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
    var clk = window.Jam.syncClock();
    cur = clk.currentTime || 0;
    dur = clk.duration || 0;
  } else {
    var audio = $('audio');
    cur = audio.currentTime || 0;
    dur = audio.duration;
  }
  var hasDur = dur && isFinite(dur);
  var floorCur = Math.floor(cur);
  var floorDur = hasDur ? Math.floor(dur) : -1;

  if (floorCur !== _lastSecsCur || floorDur !== _lastSecsDur) {
    _lastSecsCur = floorCur;
    _lastSecsDur = floorDur;
    $('t-now').textContent = secs(cur);
    $('t-total').textContent = hasDur ? secs(dur) : '--:--';
    var edTake = editorTake();
    if (editorOpen() && edTake && State.loadedId === edTake.id) {
      paintPlayingSection(cur);
    }
  }
}

function paintTransport() {
  var audio = $('audio');
  // What is playing may be a stem rather than a take, and a stem deliberately
  // owns no take. The button follows the sound, so it shows Pause whenever
  // something is sounding.
  var syncActive = Boolean(window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive());
  var playing = syncActive
    ? Boolean(window.Jam.isSyncPlaying && window.Jam.isSyncPlaying())
    : Boolean(audio.currentSrc || audio.src) && !audio.paused && !audio.ended;
  var playBtn = $('btn-play');
  var playState = playing ? 'pause' : 'play';
  var playSvg = playing
    ? '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M9 5h2.6v14H9zM13.4 5H16v14h-2.6z"/></svg>'
    : '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.4v13.2L19 12z"/></svg>';
  var playTitle = playing ? t('Pause') : t('Play');
  if (playBtn) {
    if (playBtn.dataset.state !== playState) {
      playBtn.dataset.state = playState;
      playBtn.innerHTML = playSvg;
      playBtn.title = playTitle;
      playBtn.setAttribute('aria-label', playTitle);
    }
  }
  var titleEl = $('np-title');
  if (titleEl) {
    titleEl.classList.toggle('playing', Boolean(playing && titleEl.dataset.take));
  }
  $('btn-repeat').classList.toggle('on', Boolean(audio.loop));
  var take = currentTake();
  var isJamScratch = Boolean(take && take.space_id === '__jam__');
  $('btn-star').disabled = !take || isJamScratch;
  $('btn-star').classList.toggle('on', Boolean(take && !isJamScratch && take.favourite));
  var canStep = (window.Jam && window.Jam.isOpen() && typeof window.Jam.canStep === 'function')
    ? window.Jam.canStep()
    : playableTakes().length >= 2;
  $('btn-prev').disabled = !canStep;
  $('btn-next').disabled = !canStep;
  $('btn-mute').classList.toggle('on', Boolean(audio.muted || Number($('volume').value) === 0));   // not an end fade
  paintEndFade();
  paintEdTransport();
  paintSheet();
  if (window.Jam && window.Jam.isOpen() && typeof window.Jam.onTransportChange === 'function') {
    window.Jam.onTransportChange();
  }
}

/* The editor window's way to the mastering rack.  The button is there when the take in the window has
   sound, and lit while the rack changes how that take sounds, as the button on the take's card is.
   A rack opened from here stands over the window (Editor.rackUp) until it or the window is closed. */
/* The take's own small buttons, as on its card, in the editor window's top row: larger, since there is room, and
   lit or worded by what the take is.  The same actions as the card's (takeAction), so they do the same thing. */
/* A take's note (#71): the person's own words on it, kept with the take and in its recipe file.  The button's tip
   shows the note, so a hover reads it back without opening anything. */
function noteTip(take) {
  var note = String(take.take_note || '').trim();
  if (!note) { return t('Note — Add a note to this take'); }
  return t('Note — {note}', { note: note.length > 300 ? note.slice(0, 300) + '…' : note });
}

/* Hovering the lit pen shows the note whole, in a card laid out as the picture's is: the note where the picture
   would be, the take's title, and a click to edit it.  The pointer can move onto the card, and the button's own tip
   is held back meanwhile, so the two do not show at once. */
var _notePopupTimer = null;

function notePopup() {
  var pop = $('note-popup');
  if (pop) { return pop; }
  pop = document.createElement('div');
  pop.id = 'note-popup';
  pop.className = 'note-popup hidden';
  pop.setAttribute('role', 'button');
  pop.tabIndex = -1;
  pop.innerHTML =
    '<div class="note-popup-card">' +
      '<div class="note-popup-text"></div>' +
      '<div class="cover-popup-meta">' +
        '<div class="cover-popup-title note-popup-title"></div>' +
        '<div class="note-popup-hint">' + t('Click to edit note') + '</div>' +
      '</div>' +
    '</div>';
  document.body.appendChild(pop);
  pop.addEventListener('mouseenter', function () { clearTimeout(_notePopupTimer); });
  pop.addEventListener('mouseleave', function () { scheduleNotePopupClose(); });
  pop.addEventListener('click', function () {
    var take = takeById(pop.dataset.id);
    hideNotePopup();
    if (take) { openNoteModal(take); }
  });
  return pop;
}

function showNotePopup(button) {
  var take = takeById(button.dataset.id);
  var note = take ? String(take.take_note || '').trim() : '';
  if (!note) { return; }
  clearTimeout(_notePopupTimer);
  var pop = notePopup();
  pop.dataset.id = take.id;
  pop.querySelector('.note-popup-text').textContent = note;
  pop.querySelector('.note-popup-title').textContent = take.title || '';
  pop.setAttribute('aria-label', t('Click to edit note'));
  if (button.title) { button.dataset.tip = button.title; button.removeAttribute('title'); }
  pop._button = button;
  pop.classList.remove('hidden');
  // Beside the pen, as the picture's card sits beside its square: to the right where there is room, else to the left.
  var rect = button.getBoundingClientRect();
  var w = pop.offsetWidth, h = pop.offsetHeight, gap = 12;
  var left = rect.right + gap;
  if (left + w > window.innerWidth - 12) { left = rect.left - w - gap; }
  if (left < 12) { left = Math.max(12, Math.min(window.innerWidth - w - 12, rect.left)); }
  var top = Math.max(12, Math.min(rect.top - 4, window.innerHeight - h - 12));
  pop.style.left = Math.round(left) + 'px';
  pop.style.top = Math.round(top) + 'px';
}

function hideNotePopup() {
  clearTimeout(_notePopupTimer);
  var pop = $('note-popup');
  if (!pop) { return; }
  pop.classList.add('hidden');
  var button = pop._button;
  if (button && button.dataset.tip && !button.title) { button.title = button.dataset.tip; }
  pop._button = null;
}

function scheduleNotePopupClose() {
  clearTimeout(_notePopupTimer);
  _notePopupTimer = setTimeout(hideNotePopup, 160);
}

document.addEventListener('mouseover', function (event) {
  var button = event.target.closest && event.target.closest('button[data-act="note"]');
  if (button) {
    if (!(event.relatedTarget && button.contains(event.relatedTarget))) { showNotePopup(button); }
    return;
  }
  // The cards are redrawn under the pointer now and then, and a button taken away says nothing as it goes: the
  // card closes once the pointer is over anything but the pen or the card itself.
  var pop = $('note-popup');
  if (pop && !pop.classList.contains('hidden') && !pop.contains(event.target)) { scheduleNotePopupClose(); }
});
document.addEventListener('click', function (event) {
  if (event.target.closest && event.target.closest('button[data-act="note"]')) { hideNotePopup(); }
}, true);
// The page scrolling moves the pen from under the card, so the card goes; the note scrolling inside the card does not.
window.addEventListener('scroll', function (event) {
  var pop = $('note-popup');
  if (pop && event.target instanceof Node && pop.contains(event.target)) { return; }
  hideNotePopup();
}, true);

function closeNoteModal() {
  var modal = $('note-modal');
  if (modal) { modal.classList.add('hidden'); }
}

function openNoteModal(take) {
  var modal = $('note-modal');
  if (!modal) {
    // Made here, not in the page, so a page from before the note still gets it.
    modal = document.createElement('div');
    modal.id = 'note-modal';
    modal.className = 'modal hidden';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.innerHTML =
      '<div class="modal-box narrow note-box">' +
        '<div class="modal-head"><strong id="note-title"></strong></div>' +
        '<textarea id="note-text" maxlength="20000" spellcheck="true"></textarea>' +
        '<div class="row confirm-actions">' +
          '<span id="note-status" class="status"></span>' +
          '<button id="note-cancel" class="ghost" type="button">' + t('Cancel') + '</button>' +
          '<button id="note-save" class="primary" type="button">' + t('Save') + '</button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(modal);
    modal.addEventListener('click', function (event) { if (event.target === modal) { closeNoteModal(); } });
    $('note-cancel').addEventListener('click', closeNoteModal);
    $('note-save').addEventListener('click', saveNote);
    // Kept here: the page's own keys (Escape closing the editor, S, D…) never see what is typed in the note.
    modal.addEventListener('keydown', function (event) {
      event.stopPropagation();
      if (event.key === 'Escape') { event.preventDefault(); closeNoteModal(); }
      if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) { event.preventDefault(); saveNote(); }
    });
  }
  modal.dataset.id = take.id;
  $('note-title').textContent = t('Note: {title}', { title: take.title || '' });
  $('note-text').value = take.take_note || '';
  $('note-text').placeholder = t('What this take is for: the part to keep, what to cut…');
  $('note-status').textContent = '';
  $('note-status').className = 'status';
  modal.classList.remove('hidden');
  $('note-text').focus();
}

async function saveNote() {
  var modal = $('note-modal');
  var id = modal && modal.dataset.id;
  if (!id) { return; }
  try {
    var res = await api('/api/takes/' + id + '/note', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ note: $('note-text').value })
    });
    var take = takeById(id);
    if (take) { take.take_note = res.take_note; }
    closeNoteModal();
    paintTakes();
  } catch (err) {
    $('note-status').textContent = t('Could not save the note: {message}', { message: err.message || err });
    $('note-status').className = 'status bad';
  }
}

function edTakeTools(take) {
  var id = esc(take.id), status = take.status;
  var tool = function (act, iconName, label, title, extra, disabled) {
    return '<button type="button" class="ed-tool' + (extra ? ' ' + extra : '') + '" data-act="' + act + '" data-id="' + id + '"' +
      ' title="' + esc(title) + '" aria-label="' + esc(label) + '"' + (disabled ? ' disabled' : '') + '>' + icon(iconName) + '</button>';
  };
  var html = '';
  if (take.abc && take.abc.length > 50 && status !== 'queued' && status !== 'running') {
    html += tool('revoice', 'voice', t('Sing again'), t('Sing again — The same score with a new seed. The backing and phrasing come out new; with a style LoRA the voice usually stays close'));
    if (!take.parent_id) {
      html += tool('variations', 'variations', t('Variations'), t('Variations — Render this score in other interpretations. They are kept inside this take'));
      html += tool('tries', 'dice', t('Try more'), t('Try more — The same score and words again with new seeds, or at other Planner strengths. They are kept inside this take'));
    }
  }
  if (!take.parent_id && heldBy(take) > 0) {
    html += tool('inside', 'inside', t('Takes inside this one'), t('Inside — {insideWords}. Closes this window and opens them under the take', { insideWords: insideWords(take) }), 'lit');
  }
  if (take.parent_id) {
    html += tool('promote', 'out', t('Take out'), t('Take out — Make this a take of its own, in the space’s list'));
  }
  if (status === 'done' && take.has_audio) {
    if (State.normalising[take.id]) {
      html += tool('normalise', 'level', t('Normalising'), t('Normalising…'), 'busy', true);
    } else if (take.normalised) {
      html += tool('unnormalise', 'level', t('Normalised'), t('{normalisedTo} Click to go back to the level it was rendered at', { normalisedTo: normalisedTo(take) }), 'on');
    } else {
      html += tool('normalise', 'level', t('Normalise'), t('Normalise — Bring this take to the usual loudness. The file as rendered is kept'));
    }
  }
  html += tool('note', 'note', t('Note'), noteTip(take), take.take_note ? 'lit' : '');
  if (!take.parent_id) {
    html += tool('move', 'move', t('Move'), t('Move — Move to another space{value}', { value: heldBy(take) ? t(', with the takes inside it') : '' }));
  }
  return html;
}

/* Keys for the take chosen in the list (the one in the left panel), on the page itself: never while typing, never
   through a window, never with Ctrl, Alt or the system key, which belong to the browser.  Each does what the card's
   button does, and says why when the take cannot. */
var runTakeAction = null;
function takeKey(event) {
  if (event.ctrlKey || event.metaKey || event.altKey || event.repeat || !runTakeAction) { return false; }
  var key = (event.key || '').toLowerCase();
  if (event.key === '?' || (event.code === 'Slash' && event.shiftKey)) {
    toggleHotkeys();
    return true;
  }
  if (key.length !== 1 || 'meivntsdj'.indexOf(key) < 0) { return false; }
  if (key === 'v' && !event.shiftKey) { return false; }     // V alone is the visualizer; Shift+V is Variations
  // In playlist view, ignore any take-specific hot keys apart from M for Mastering and J for Jam:
  if (State.activeView === 'playlists' && key !== 'm' && key !== 'j') {
    return false;
  }
  var take = null;
  if (State.activeView === 'playlists') {
    take = State.loadedTake || (State.playing ? (takeById(State.playing) || (State.activePlaylist && State.activePlaylist.items ? State.activePlaylist.items.filter(function (t) { return t.id === State.playing; })[0] : null)) : null) || takeById(selectedTakeId());
  } else {
    take = takeById(selectedTakeId()) || (State.playing ? takeById(State.playing) : null);
  }
  if (!take) {
    if (State.activeView !== 'playlists') {
      statusLine(t('Choose a take first: click its card.'), 'bad');
    }
    return true;
  }
  var scored = take.abc && take.abc.length > 50 && take.status !== 'queued' && take.status !== 'running';
  var says = function (why) { statusLine(why, 'bad'); return true; };
  if (key === 'j') {
    if (!take.has_audio) { return says(t('This take has no sound yet.')); }
    if (window.Jam) { window.Jam.openFromTake(take); }
    return true;
  }
  if (key === 'm') {
    if (window.Rack && window.Rack.isOpen && String(window.Rack.currentTakeId) === String(take.id)) { window.Rack.toggle(false); return true; }
    runTakeAction('mastering', take.id, t('open the mastering rack'));
  } else if (key === 'e') {
    selectTake(take);
    openEditor(take.status === 'planned' ? 'score' : 'song');
  } else if (key === 'i') {
    openDetails(take);
  } else if (key === 's') {
    runTakeAction('star', take.id, take.favourite ? 'unstar' : 'star');
  } else if (key === 'p') {
    runTakeAction('playlist', take.id, t('add to playlist'));
  } else if (key === 'd') {
    runTakeAction('del', take.id, t('delete the take'));     // asks first, as the card's bin does
  } else if (key === 'n') {
    if (take.status !== 'done' || !take.has_audio) { return says(t('Only a finished take can be normalised.')); }
    if (State.normalising[take.id]) { return true; }
    runTakeAction(take.normalised ? 'unnormalise' : 'normalise', take.id, take.normalised ? t('undo the normalise') : 'normalise');
  } else if (key === 'v' || key === 't') {
    var what = key === 'v' ? t('Variations') : t('Try more');
    if (!scored) { return says(t('{what} needs a take with a score, and not one being made.', { what: what })); }
    if (take.parent_id) { return says(t('{what} is for a take of its own: this one is inside another.', { what: what })); }
    runTakeAction(key === 'v' ? 'variations' : 'tries', take.id, what);
  }
  return true;
}

function paintEdTakeTools() {
  var box = $('ed-take-tools');
  if (!box) {
    // A page from before the row: made here, beside the Picture button.
    var picture = $('ed-btn-picture');
    if (!picture) { return; }
    box = document.createElement('div');
    box.id = 'ed-take-tools';
    box.className = 'ed-take-tools';
    box.setAttribute('role', 'toolbar');
    box.setAttribute('aria-label', t('This take'));
    picture.parentNode.insertBefore(box, picture);
  }
  var shown = editorOpen() ? editorTake() : null;
  var take = shown && shown.id ? takeById(shown.id) : null;     // a take in the list, not a song still being written
  var html = take ? edTakeTools(take) : '';
  if (box.innerHTML !== html) { box.innerHTML = html; }          // redrawn only on a change, so a hover and its tip hold
  box.classList.toggle('hidden', !html);
  paintFootRender();     // a take's status moves with the list: once it is queued, the foot's Render goes
}

function paintEdMastering() {
  paintEdPicture();
  paintEdTakeTools();
  var rack = window.Rack;
  if (!editorOpen() || !rack || !rack.isOpen) { Editor.rackUp = false; }
  document.body.classList.toggle('rack-over-editor', Boolean(Editor.rackUp));
  var btn = $('ed-btn-mastering');
  if (!btn) { return; }   // a page from before the button
  var take = editorTake();
  var show = Boolean(rack && editorOpen() && take && take.has_audio);
  btn.classList.toggle('hidden', !show);
  if (!show) { return; }
  var mastered = rack.hasActiveMastering(take.id);
  btn.classList.toggle('mastered', mastered);
  btn.title = t('Mastering Rack{value}', { value: mastered ? t('. This take is mastered') : '' });
}

/* ------------------------------------------------------------ a take's picture
   Made by itself while a take renders, where an image model is set up, and shown behind the take's card.  The
   editor's Picture button has the two things to do about it: make it again, or go back to the default background. */
var ART_STATES = { queued: t('Waiting its turn…'), writing: t('Writing the description…'), drawing: t('Drawing…'),
  cutting: t('Taking out the background…') };

function paintEdPicture() {
  var btn = $('ed-btn-picture');
  if (!btn) { return; }   // a page from before the button
  var take = editorTake();
  // Wherever something can draw, even with pictures off for new takes: one can still be made for this take.
  var show = Boolean(editorOpen() && take && take.id && (State.canDraw || State.picturesPossible || take.art));
  btn.classList.toggle('hidden', !show);
  btn.classList.toggle('has-art', Boolean(show && take.art));
  // An icon among the take's others since it lost its word: its tip says what it holds, as theirs do.
  btn.title = show && take.art
    ? t('Picture — The take’s picture, behind its card and this window: make a new one, or use the default background')
    : t('Picture — None yet: make one for this take');
  // A page from before the icon has the old button, with its word: it takes the icon's look.
  if (!btn.classList.contains('ed-tool')) {
    btn.classList.remove('ed-advanced-btn');
    btn.classList.add('ed-tool');
    var word = btn.querySelector('span');
    if (word) { word.remove(); }
  }
  if (!show) { closePictureMenu(); }
  // and the picture behind the editor window itself
  var box = $('editor');
  if (box) {
    var art = editorOpen() && take && take.art ? take.art : '';
    box.classList.toggle('with-art', Boolean(art));
    if (art) {
      if (box.style.setProperty) { box.style.setProperty('--take-art', 'url("' + artThumb(art).replace(/"/g, '') + '")'); }
    } else {
      if (box.style.removeProperty) { box.style.removeProperty('--take-art'); }
    }
  }
}

var _coverPopup = null;
var _coverPopupTimer = null;
var _coverPopupPinned = false;
var _coverPopupAnchor = null;

function ensureCoverPopup() {
  if (_coverPopup && document.body.contains(_coverPopup)) {
    return _coverPopup;
  }
  var pop = $('cover-popup');
  if (!pop) {
    pop = document.createElement('div');
    pop.id = 'cover-popup';
    pop.className = 'cover-popup hidden';
    pop.setAttribute('role', 'dialog');
    pop.setAttribute('aria-label', t('Album cover preview'));
    pop.innerHTML =
      '<div class="cover-popup-card">' +
        '<div class="cover-popup-preview">' +
          '<img class="cover-popup-img" alt="' + t('Album cover') + '" />' +
        '</div>' +
        '<div class="cover-popup-meta">' +
          '<div class="cover-popup-title"></div>' +
          '<div class="cover-popup-hint">' + t('Click for full view') + '</div>' +
          '<div class="cover-popup-none">' + t('No picture yet.') + '</div>' +
          '<button type="button" class="chip cover-popup-make">' + t('Make a new picture') + '</button>' +
          '<button type="button" class="chip cover-popup-make cover-popup-make-own">' + t('Make a new picture with a new prompt') + '</button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(pop);

    pop.addEventListener('mouseenter', function () {
      clearTimeout(_coverPopupTimer);
    });

    pop.addEventListener('mouseleave', function () {
      if (!_coverPopupPinned) {
        scheduleCoverPopupClose();
      }
    });

    pop.addEventListener('click', function (e) {
      e.stopPropagation();
      e.preventDefault();
      if (e.target.closest('.cover-popup-make-own')) { makeCoverPicture(pop, true); return; }
      if (e.target.closest('.cover-popup-make')) { makeCoverPicture(pop); return; }
      var artSrc = pop.dataset.art;
      if (artSrc) {
        var takeId = pop.dataset.take || '';
        closeCoverPopup(true);
        showPicture(artSrc, takeId);
      }
    });
  }
  _coverPopup = pop;
  return pop;
}

function showCoverPopup(anchorEl, artSrc, title, pin) {
  if (!anchorEl) { return; }

  if (!pin && _coverPopupPinned && _coverPopupAnchor !== anchorEl) {
    return;
  }

  var pop = ensureCoverPopup();

  if (pin && _coverPopupPinned && _coverPopupAnchor === anchorEl && !pop.classList.contains('hidden')) {
    closeCoverPopup(true);
    return;
  }

  clearTimeout(_coverPopupTimer);
  _coverPopupAnchor = anchorEl;
  if (pin) {
    _coverPopupPinned = true;
  }

  pop.dataset.art = artSrc || '';
  var card = anchorEl && anchorEl.closest ? anchorEl.closest('.take') : null;
  pop.dataset.take = (card && card.dataset.id) || '';
  // A take with no picture: its square offers to make one, as the enlarged picture does.
  pop.classList.toggle('no-art', !artSrc);
  if (!artSrc) { paintCoverMake(pop, pop.dataset.take); }
  var img = pop.querySelector('.cover-popup-img');
  if (img) {
    if (img.src !== artSrc) {
      img.src = artSrc;
    }
    img.alt = title ? t('{title} album cover', { title: title }) : t('Album cover');
  }
  var titleEl = pop.querySelector('.cover-popup-title');
  if (titleEl) {
    titleEl.textContent = title || t('Album cover');
    titleEl.title = title || '';
  }

  pop.classList.remove('hidden');
  pop.classList.toggle('pinned', _coverPopupPinned);
  positionCoverPopup(pop, anchorEl);
}

function positionCoverPopup(pop, anchor) {
  if (!pop || !anchor) { return; }
  var rect = anchor.getBoundingClientRect();
  var popW = 256;
  var popH = 310;
  var gap = 12;

  var left = rect.right + gap;
  var top = rect.top - 4;

  if (left + popW > window.innerWidth - 12) {
    left = rect.left - popW - gap;
  }
  if (left < 12) {
    left = Math.max(12, Math.min(window.innerWidth - popW - 12, rect.left));
    top = rect.bottom + gap;
  }
  if (top + popH > window.innerHeight - 12) {
    top = Math.max(12, window.innerHeight - popH - 12);
  }
  if (top < 12) {
    top = 12;
  }

  pop.style.left = Math.round(left) + 'px';
  pop.style.top = Math.round(top) + 'px';
}

function scheduleCoverPopupClose() {
  if (_coverPopupPinned) { return; }
  clearTimeout(_coverPopupTimer);
  _coverPopupTimer = setTimeout(function () {
    closeCoverPopup(false);
  }, 160);
}

function closeCoverPopup(force) {
  clearTimeout(_coverPopupTimer);
  var pop = $('cover-popup');
  if (!pop) { return; }
  if (_coverPopupPinned && !force) { return; }
  _coverPopupPinned = false;
  _coverPopupAnchor = null;
  pop.classList.add('hidden');
  pop.classList.remove('pinned');
}

/* Make a new picture with a new prompt: either a direct image prompt (drawn verbatim, skipping the LLM and
   Settings) or an art style for this one picture (in place of Settings' art style, which stays as it is).
   Resolves to { style, direct }, or null when cancelled. */
function askPictureStyle(takeId) {
  return new Promise(function (resolve) {
    var modal = $('picstyle-modal');
    if (modal) { modal.remove(); }
    modal = document.createElement('div');
    modal.id = 'picstyle-modal';
    modal.className = 'modal picstyle-modal';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.innerHTML =
      '<div class="modal-box narrow note-box">' +
        '<div class="modal-head"><strong>' + esc(t('Make a new picture with a new prompt')) + '</strong></div>' +
        '<div class="picstyle-modes" role="radiogroup" aria-label="' + esc(t('Prompt mode')) + '">' +
          '<button type="button" class="picstyle-mode active" data-mode="direct" aria-pressed="true">' + esc(t('Draw this prompt directly')) + '</button>' +
          '<button type="button" class="picstyle-mode" data-mode="style" aria-pressed="false">' + esc(t('Use as art style')) + '</button>' +
        '</div>' +
        '<p class="hint" id="picstyle-hint" style="margin:0">' + esc(t('Sent straight to the image model as written — skips the LLM, art style, and Settings prompt.')) + '</p>' +
        '<textarea id="picstyle-text" maxlength="4000" spellcheck="true" placeholder="' + esc(t('Describe the exact picture you want drawn…')) + '"></textarea>' +
        '<div class="row confirm-actions">' +
          '<button id="picstyle-cancel" class="ghost" type="button">' + esc(t('Cancel')) + '</button>' +
          '<button id="picstyle-go" class="primary" type="button">' + esc(t('Make the picture')) + '</button>' +
        '</div>' +
      '</div>';
    var host = document.fullscreenElement ||
      (window.Visualizer && window.Visualizer.isOpen && $('visualizer-modal')) ||
      document.body;
    host.appendChild(modal);
    var mode = 'direct';
    var fetchedStyle = '';
    var fetchedPrompt = '';
    var setMode = function (next) {
      mode = next === 'style' ? 'style' : 'direct';
      modal.querySelectorAll('.picstyle-mode').forEach(function (b) {
        var on = b.dataset.mode === mode;
        b.classList.toggle('active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      var hint = $('picstyle-hint');
      var box = $('picstyle-text');
      if (mode === 'direct') {
        if (hint) { hint.textContent = t('Sent straight to the image model as written — skips the LLM, art style, and Settings prompt.'); }
        if (box) {
          box.placeholder = t('Describe the exact picture you want drawn…');
          if (box.value === fetchedStyle) { box.value = fetchedPrompt; }
        }
      } else {
        if (hint) { hint.textContent = t('The art style for this picture only, in place of the one in Settings, which stays as it is.'); }
        if (box) {
          box.placeholder = t('Describe the art style for the LLM…');
          if (!box.value.trim() && fetchedStyle) { box.value = fetchedStyle; box.select(); }
        }
      }
      if (box) { box.focus(); }
    };
    modal.querySelectorAll('.picstyle-mode').forEach(function (b) {
      b.addEventListener('click', function () { setMode(this.dataset.mode); });
    });
    var done = function (value) { modal.remove(); resolve(value); };
    modal._cancel = function () { done(null); };
    var go = function () {
      var text = $('picstyle-text').value.trim();
      if (!text) { $('picstyle-text').focus(); return; }
      done({ style: text, direct: mode === 'direct' });
    };
    modal.addEventListener('click', function (event) { event.stopPropagation(); if (event.target === modal) { done(null); } });
    $('picstyle-cancel').addEventListener('click', function () { done(null); });
    $('picstyle-go').addEventListener('click', go);
    modal.addEventListener('keydown', function (event) {
      event.stopPropagation();
      if (event.key === 'Escape') { event.preventDefault(); done(null); }
      if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) { event.preventDefault(); go(); }
    });
    $('picstyle-text').focus();
    api('/api/takes/' + takeId + '/art').then(function (art) {
      if (!art) { return; }
      fetchedStyle = art.style || '';
      fetchedPrompt = art.prompt || '';
      var box = $('picstyle-text');
      if (box && !box.value && mode === 'direct' && fetchedPrompt) { box.value = fetchedPrompt; box.select(); }
      if (box && !box.value && mode === 'style' && fetchedStyle) { box.value = fetchedStyle; box.select(); }
    }).catch(function () {});
  });
}

/* A new picture for a take, with a direct prompt or an art style of its own when given. */
function makePictureRequest(takeId, choice) {
  var options = { method: 'POST' };
  if (choice) {
    var payload = typeof choice === 'string'
      ? { style: choice }
      : { style: choice.style, direct: Boolean(choice.direct) };
    options.headers = { 'Content-Type': 'application/json' };
    options.body = JSON.stringify(payload);
  }
  return api('/api/takes/' + takeId + '/art', options);
}

/* The popup over a square with no picture: Make a new picture, unless one is being made or nothing here can make one. */
async function paintCoverMake(pop, takeId) {
  var makes = pop.querySelectorAll('.cover-popup-make');
  var note = pop.querySelector('.cover-popup-none');
  if (!makes.length || !note) { return; }
  var able = function (on) { Array.prototype.forEach.call(makes, function (b) { b.disabled = !on; }); };
  able(State.canDraw);
  note.textContent = t('No picture yet.');
  if (!takeId) { return; }
  var art;
  try { art = await api('/api/takes/' + takeId + '/art'); } catch (err) { return; }
  if (pop.dataset.take !== takeId) { return; }   // the popup has moved to another take since
  var making = Boolean(ART_STATES[art.state]);
  able(!making && State.canDraw);
  note.textContent = making ? ART_STATES[art.state]
    : art.state === 'failed' ? t('The last try failed: {value}', { value: tr(art.error) || t('no reason given') })
    : art.plain ? t('This take has the default background.') : t('No picture yet.');
}

async function makeCoverPicture(pop, own) {
  var takeId = pop.dataset.take;
  var make = pop.querySelector(own ? '.cover-popup-make-own' : '.cover-popup-make');
  if (!takeId || !make || make.disabled) { return; }
  var style = null;
  if (own) {
    _coverPopupPinned = true;                     // held open while the prompt is typed
    style = await askPictureStyle(takeId);
    if (!style) { return; }
  }
  make.disabled = true;
  // The take a picture is asked for becomes the one on show, as a click on its card would make it.
  var take = takeById(takeId);
  if (take) { selectTake(take); }
  try {
    await makePictureRequest(takeId, style);
  } catch (err) {
    make.disabled = false;
    statusLine(err.message, 'bad');
    return;
  }
  closeCoverPopup(true);
  pollState();
}

// A take's whole picture, over everything; a click anywhere or Escape puts it away (and only it: the editor stays).
function showPicture(src, takeId) {
  closePicture();
  var view = document.createElement('div');
  view.id = 'picture-view';
  view.className = 'picture-view';
  view.setAttribute('role', 'dialog');
  view.setAttribute('aria-label', t('The take\'s picture'));
  view.title = t('Click or press Escape to close');

  var frame = document.createElement('div');
  frame.className = 'picture-view-frame';
  var img = document.createElement('img');
  img.src = src;
  img.alt = t('The take\'s picture');
  frame.appendChild(img);

  // The two picture actions the editor's menu offers, under the picture itself: a new one at the
  // bottom left, the default background back at the bottom right.  Only for the take it is the
  // picture of; a picture with no take behind it is just a picture.
  if (takeId) {
    var bar = document.createElement('div');
    bar.className = 'picture-view-bar';
    var make = document.createElement('button');
    make.type = 'button';
    make.className = 'chip';
    make.dataset.pic = 'make';
    make.textContent = t('Make a new picture');
    var makeOwn = document.createElement('button');
    makeOwn.type = 'button';
    makeOwn.className = 'chip';
    makeOwn.dataset.pic = 'make-own';
    makeOwn.textContent = t('Make a new picture with a new prompt');
    var plain = document.createElement('button');
    plain.type = 'button';
    plain.className = 'chip';
    plain.dataset.pic = 'plain';
    plain.textContent = t('Use the default background');
    // What is happening while a new picture is made, between the two buttons.
    var note = document.createElement('span');
    note.className = 'picture-view-note';
    note.setAttribute('aria-live', 'polite');
    bar.appendChild(make);
    bar.appendChild(makeOwn);
    bar.appendChild(note);
    bar.appendChild(plain);
    bar.addEventListener('click', function (e) { e.stopPropagation(); });
    make.addEventListener('click', function () { pictureViewAction(takeId, 'make'); });
    makeOwn.addEventListener('click', function () { pictureViewAction(takeId, 'make-own'); });
    plain.addEventListener('click', function () { pictureViewAction(takeId, 'plain'); });
    frame.appendChild(bar);
    paintPictureViewButtons(takeId, make, plain);
  }

  view.appendChild(frame);
  view.addEventListener('click', closePicture);
  document.body.appendChild(view);
  window.addEventListener('keydown', pictureKey, true);
}

/* The same two questions the editor's picture menu answers: is a picture being made, can this PC
   make one, and has this take the default background already.  One being made is watched, so the
   view turns to it when it is done. */
async function paintPictureViewButtons(takeId, make, plain) {
  var art;
  try { art = await api('/api/takes/' + takeId + '/art'); } catch (err) { return; }
  var making = Boolean(ART_STATES[art.state]);
  make.disabled = making || !State.canDraw;
  var own = make.parentNode && make.parentNode.querySelector('[data-pic="make-own"]');
  if (own) { own.disabled = make.disabled; }
  plain.disabled = making || Boolean(art.plain);
  if (making) { watchPictureView(takeId, art); }
}

/* A new picture asked for from the whole picture: the old one stays up while the new one is made,
   with what is happening under it, and the view turns to the new one once it is there.  Escape or a
   click away still closes it, and the watching stops with it. */
function watchPictureView(takeId, art) {
  var view = $('picture-view');
  if (!view) { return; }
  clearTimeout(view._artPoll);
  var note = view.querySelector('.picture-view-note');
  var img = view.querySelector('.picture-view-frame img');
  var make = view.querySelector('[data-pic="make"]');
  var plain = view.querySelector('[data-pic="plain"]');
  var state = art && art.state;
  if (ART_STATES[state] || !art) {
    if (note) { note.textContent = ART_STATES[state] || ART_STATES.queued; note.classList.remove('bad'); }
    view._artPoll = setTimeout(async function () {
      var now = await api('/api/takes/' + takeId + '/art').catch(function () { return { state: 'queued' }; });
      if ($('picture-view') === view) { watchPictureView(takeId, now); }
    }, 2000);
    return;
  }
  // Done, one way or the other.
  if (state === 'failed') {
    if (note) { note.textContent = t('The last try failed: {value}', { value: tr(art.error) || t('no reason given') }); note.classList.add('bad'); }
    if (make && plain) { paintPictureViewButtons(takeId, make, plain); }
    return;
  }
  (async function () {
    await loadTakes();
    if (typeof paintEdPicture === 'function') { paintEdPicture(); }
    if ($('picture-view') !== view) { return; }
    var src = (takeById(takeId) || {}).art;
    var done = function () {
      if (note) { note.textContent = ''; }
      if (make && plain) { paintPictureViewButtons(takeId, make, plain); }
    };
    if (!src || !img || img.getAttribute('src') === src) { done(); return; }
    // Loaded first, so the old picture gives way to the whole new one rather than to a half-drawn image.
    var next = new Image();
    next.onload = function () { if ($('picture-view') === view) { img.src = src; done(); } };
    next.onerror = done;
    next.src = src;
  })();
}

async function pictureViewAction(takeId, kind) {
  var make = kind === 'make' || kind === 'make-own';
  var style = null;
  if (kind === 'make-own') {
    style = await askPictureStyle(takeId);
    if (!style) { return; }
  }
  var view = $('picture-view');
  Array.prototype.forEach.call(view ? view.querySelectorAll('[data-pic]') : [], function (b) { b.disabled = true; });
  try {
    if (make) { await makePictureRequest(takeId, style); } else { await api('/api/takes/' + takeId + '/art', { method: 'DELETE' }); }
  } catch (err) {
    statusLine(err.message, 'bad');
    if (view) { paintPictureViewButtons(takeId, view.querySelector('[data-pic="make"]'), view.querySelector('[data-pic="plain"]')); }
    return;                        // the picture stays up, so the action can be tried again
  }
  if (make) {
    pollState();
    watchPictureView(takeId, null);   // the picture stays up until the new one replaces it
    return;
  }
  await loadTakes();
  if (typeof paintEdPicture === 'function') { paintEdPicture(); }
  closePicture();
}
function pictureKey(event) {
  if (event.key !== 'Escape' || !$('picture-view') || $('picstyle-modal')) { return; }
  event.preventDefault();
  event.stopImmediatePropagation();
  closePicture();
}
function closePicture() {
  var view = $('picture-view');
  if (view) { clearTimeout(view._artPoll); }
  if (view) { if (view.remove) { view.remove(); } else if (view.parentNode) { view.parentNode.removeChild(view); } }
  window.removeEventListener('keydown', pictureKey, true);
}

function closePictureMenu() {
  var menu = $('ed-picture-menu');
  if (menu) { if (menu.remove) { menu.remove(); } else if (menu.parentNode) { menu.parentNode.removeChild(menu); } }
  clearTimeout(State.artPoll);
}

async function togglePictureMenu() {
  if ($('ed-picture-menu')) { closePictureMenu(); return; }
  var take = editorTake();
  if (!take || !take.id) { return; }
  var menu = document.createElement('div');
  menu.id = 'ed-picture-menu';
  menu.className = 'ed-picture-menu';
  menu.setAttribute('role', 'menu');
  document.body.appendChild(menu);
  var at = $('ed-btn-picture').getBoundingClientRect();
  menu.style.top = Math.round(at.bottom + 6) + 'px';
  menu.style.right = Math.round(window.innerWidth - at.right) + 'px';
  await paintPictureMenu(take.id);
}

async function paintPictureMenu(takeId) {
  var menu = $('ed-picture-menu');
  if (!menu) { return; }
  var art;
  try { art = await api('/api/takes/' + takeId + '/art'); } catch (err) { art = { state: 'failed', error: err.message }; }
  menu = $('ed-picture-menu');
  if (!menu) { return; }
  var making = Boolean(ART_STATES[art.state]);
  var take = takeById(takeId) || {};
  var shown = take.art && !art.has ? t('Showing the picture of the take it is inside.') : '';
  var note = making ? ART_STATES[art.state]
    : art.state === 'failed' ? t('The last try failed: {value}', { value: tr(art.error) || t('no reason given') })
    : art.plain ? t('This take has the default background.') : (art.has ? '' : (shown || t('No picture yet.')));
  menu.innerHTML = ((take.art ? '<img class="ed-picture-thumb" src="' + esc(artThumb(take.art)) + '" alt="' + t('The take\'s picture') + '" title="' + t('Show the whole picture') + '" role="button" tabindex="0">' : '') +
    (note ? '<p class="ed-picture-note' + (art.state === 'failed' ? ' bad' : '') + '">' + esc(note) + '</p>' : '')) +
    '<button type="button" role="menuitem" data-pic="make"' + (making || !State.canDraw ? ' disabled' : '') + '>' + t('Make a new picture') + '</button>' +
    '<button type="button" role="menuitem" data-pic="make-own"' + (making || !State.canDraw ? ' disabled' : '') + '>' + t('Make a new picture with a new prompt') + '</button>' +
    '<button type="button" role="menuitem" data-pic="plain"' + (making || art.plain ? ' disabled' : '') + '>' + t('Use the default background') + '</button>';
  var thumb = menu.querySelector('.ed-picture-thumb');
  if (thumb) {
    var whole = function () { var src = take.art; closePictureMenu(); showPicture(src, takeId); };
    thumb.addEventListener('click', whole);
    thumb.addEventListener('keydown', function (event) { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); whole(); } });
  }
  menu.querySelectorAll('[data-pic]').forEach(function (button) {
    button.addEventListener('click', async function () {
      var kind = this.dataset.pic;
      var make = kind === 'make' || kind === 'make-own';
      var style = null;
      if (kind === 'make-own') {
        style = await askPictureStyle(takeId);
        if (!style) { return; }
      }
      menu.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
      try {
        if (make) { await makePictureRequest(takeId, style); } else { await api('/api/takes/' + takeId + '/art', { method: 'DELETE' }); }
      } catch (err) {
        statusLine(err.message, 'bad');
      }
      if (!make) { await loadTakes(); paintEdPicture(); }
      paintPictureMenu(takeId);
    });
  });
  clearTimeout(State.artPoll);
  if (making) {
    State.artPoll = setTimeout(async function () {
      var now = await api('/api/takes/' + takeId + '/art').catch(function () { return {}; });
      if (!ART_STATES[now.state]) { await loadTakes(); paintEdPicture(); }
      paintPictureMenu(takeId);
    }, 2000);
  }
}

/* Before the rack opens for a take while something else is sounding.  The rack does not take up a take
   under another that is playing, and what is heard should be what its controls change: so where another
   take was playing, this one plays in its place.  A recording being auditioned is only stopped, and with
   nothing playing nothing starts. */
function hearForRack(take) {
  var audio = $('audio');
  if (!audio || audio.paused || audio.ended || State.playing === take.id) { return; }
  if (State.playing && take.has_audio) { playTake(take.id); }
  if (State.playing !== take.id) {
    audio.pause();
    State.playing = null;
    paintTakes();
    paintTransport();
  }
}

function toggleEdMastering() {
  var take = editorTake();
  var rack = window.Rack;
  if (!take || !take.has_audio || !rack) { return; }
  if (rack.isOpen && Editor.rackUp && String(rack.currentTakeId) === String(take.id)) {
    rack.toggle(false);
    return;
  }
  hearForRack(take);
  if ($('ed-btn-mastering')) { $('ed-btn-mastering').blur(); }   // or space and Enter would press it again
  Editor.rackUp = true;
  rack.openForTake(take);
  paintEdMastering();
}

function paintEdTransport() {
  paintEdMastering();
  var take = editorTake();
  if (!editorOpen() || !take || !take.has_audio) { paintPlayingSection(-1); return; }
  var audio = $('audio');
  var isLoaded = Boolean(State.loadedId === take.id && audio && (audio.currentSrc || audio.src));
  paintPlayingSection(isLoaded ? (audio.currentTime || 0) : -1);
}

/* The section the take is at, lit in the list above the player. The list's times are those of the score,
   which the render follows closely, so this is the section a listener would name; it is not drawn once the
   sections have been rearranged, since the audio is still the original order. */
function paintPlayingSection(seconds) {
  var body = $('structure-body');
  if (!body) { return; }
  var rows = body.querySelectorAll('.struct-row[data-i]');
  if (!rows.length) { return; }
  var at = -1;
  var original = !State.sectionsOriginal || State.sectionsOriginal === $('abc').value;
  if (seconds >= 0 && original) {
    var text = $('abc').value;
    if (!State.sectionSpans || State.sectionSpans.text !== text) { State.sectionSpans = { text: text, spans: scoreSectionSpans(text) }; }
    var spans = State.sectionSpans.spans;
    var lead = sectionLead(text);
    for (var i = 0; i < spans.length; i++) {
      var from = sectionStart(spans[i], i, lead);
      var to = i + 1 < spans.length ? sectionStart(spans[i + 1], i + 1, lead) : Infinity;
      if (seconds >= from && seconds < to) { at = i; break; }
    }
  }
  Array.prototype.forEach.call(rows, function (row) {
    row.classList.toggle('now', Number(row.dataset.i) === at);
  });
}

function updateMediaSession(take) {
  if (!('mediaSession' in navigator) || typeof MediaMetadata === 'undefined') { return; }
  try {
    var artworkList = [];
    if (take && take.art) {
      artworkList.push({ src: take.art, sizes: '512x512', type: 'image/png' });
    }
    navigator.mediaSession.metadata = new MediaMetadata({
      title: take ? take.title : '',
      artist: take && take.style ? take.style.split(',')[0] : '',
      album: 'Yeufonic',
      artwork: artworkList
    });
  } catch (err) { /* older browsers */ }
}
window.updateMediaSession = updateMediaSession;

/* ------------------------------------------------------------- waveform ---
   Drawn from the decoded audio. Click or drag anywhere to seek, and the played
   part fills in as the song runs. */
var audioCtx = null;
var wave = { peaks: null, ratio: 0, raf: null, seeking: false };

/* A part of the take played round and round: A, its start, and B, its end, set by pressing the A–B button at
   each.  Playing on into B goes back to A; a seek past B plays on from there, as a seek anywhere does.  `last` is
   where the audio was when last looked at, so the crossing is seen however the time moved. */
var ABLOOP = { a: null, b: null, last: 0 };

function abLoopCheck() {
  if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
    var clk = window.Jam.syncClock();
    var sCur = clk.currentTime || 0;
    if (ABLOOP.a !== null && ABLOOP.b !== null && ABLOOP.last < ABLOOP.b && sCur >= ABLOOP.b && clk.playing) {
      window.Jam.syncSeek(ABLOOP.a);
      sCur = ABLOOP.a;
    }
    ABLOOP.last = sCur;
    return;
  }
  var audio = $('audio');
  var cur = audio.currentTime || 0;
  if (ABLOOP.a !== null && ABLOOP.b !== null && ABLOOP.last < ABLOOP.b && cur >= ABLOOP.b && !audio.paused) {
    audio.currentTime = ABLOOP.a;
    cur = ABLOOP.a;
  }
  ABLOOP.last = cur;
}

function abLoopClear() {
  ABLOOP.a = null;
  ABLOOP.b = null;
  paintAbLoop();
}

function abLoopPress() {
  var syncActive = Boolean(window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive());
  var clk = syncActive ? window.Jam.syncClock() : null;
  var audio = $('audio');
  var dur = syncActive ? (clk && clk.duration) : audio.duration;
  if (!dur || !isFinite(dur)) { return; }
  var at = syncActive ? ((clk && clk.currentTime) || 0) : (audio.currentTime || 0);
  if (ABLOOP.a === null) {
    ABLOOP.a = at;
  } else if (ABLOOP.b === null) {
    if (Math.abs(at - ABLOOP.a) < 0.5) { statusLine(t('Play on a little, then press A–B again at the end of the part.'), 'bad'); return; }
    var start = Math.min(at, ABLOOP.a);
    ABLOOP.b = Math.min(Math.max(at, ABLOOP.a), dur - 0.05);
    ABLOOP.a = start;
    ABLOOP.last = at;
    // Set at the end, it plays the part from its start, as a loop pedal does.
    if (at >= ABLOOP.b - 0.05) {
      if (syncActive) { window.Jam.syncSeek(ABLOOP.a); } else { audio.currentTime = ABLOOP.a; }
      ABLOOP.last = ABLOOP.a;
    }
  } else {
    ABLOOP.a = null;
    ABLOOP.b = null;
  }
  paintAbLoop();
}

function paintAbLoop() {
  var button = $('btn-abloop');
  if (button) {
    var looping = ABLOOP.b !== null;
    button.classList.toggle('on', looping);
    button.classList.toggle('half', ABLOOP.a !== null && !looping);
    button.textContent = looping ? 'A–B' : (ABLOOP.a !== null ? 'A–' : 'A–B');
    button.title = looping ? t('Looping {from} to {to}: press to stop', { from: secs(ABLOOP.a), to: secs(ABLOOP.b) })
      : ABLOOP.a !== null ? t('Press again at the end of the part')
      : t('Loop a part: press at its start, then at its end');
    button.setAttribute('aria-pressed', looping ? 'true' : 'false');
  }
  if (typeof drawWave === 'function') { drawWave(); }
}
// One column per device pixel at draw time, sampled from a fixed 1024 column
// analysis, so a window resize does not re-decode the audio.
var WAVE_COLS = 1024;
var WAVE_HEIGHT = 56;

function waveCanvas() {
  var canvas = $('wave');
  var dpr = window.devicePixelRatio || 1;
  var width = Math.max(120, canvas.clientWidth || 600);
  var targetW = Math.round(width * dpr);
  var targetH = Math.round(WAVE_HEIGHT * dpr);
  if (canvas.width !== targetW || canvas.height !== targetH) {
    canvas.width = targetW;
    canvas.height = targetH;
  }
  return canvas;
}

function drawWave() {
  var canvas = waveCanvas();
  var ctx = canvas.getContext('2d');
  var w = canvas.width;
  var h = canvas.height;
  var dpr = window.devicePixelRatio || 1;
  ctx.clearRect(0, 0, w, h);
  if (!wave.peaks) { return; }

  // A mirrored envelope from the peak values, with an inner body from the RMS.
  // The outline shows transients, the body shows loudness, which is what makes a
  // thin or squashed mix visible before you listen to it.
  var cache = wave._cachedPaths;
  var outline, body;
  if (cache && cache.peaks === wave.peaks && cache.w === w && cache.h === h && cache.dpr === dpr) {
    outline = cache.outline;
    body = cache.body;
  } else {
    var columns = Math.max(1, Math.floor(w / dpr));
    var mid = h / 2;
    var amp = h * 0.46;
    outline = new Path2D();
    body = new Path2D();
    var i;
    var x;
    var p;
    var r;
    for (i = 0; i < columns; i++) {
      p = column(wave.peaks, i, columns) * amp;
      r = column(wave.rmss, i, columns) * amp;
      x = i * dpr;
      if (i === 0) {
        outline.moveTo(x, mid - p);
        body.moveTo(x, mid - r);
      } else {
        outline.lineTo(x, mid - p);
        body.lineTo(x, mid - r);
      }
    }
    for (i = columns - 1; i >= 0; i--) {
      p = column(wave.peaks, i, columns) * amp;
      r = column(wave.rmss, i, columns) * amp;
      x = i * dpr;
      outline.lineTo(x, mid + p);
      body.lineTo(x, mid + r);
    }
    outline.closePath();
    body.closePath();
    wave._cachedPaths = { outline: outline, body: body, peaks: wave.peaks, w: w, h: h, dpr: dpr };
  }

  // The played part wears the take's own colour: blue for a song from a prompt,
  // pink for a cover. Stems and anything else keep the neutral violet.
  var curTheme = (document.documentElement && document.documentElement.dataset.theme) || 'dark';
  if (!wave._cachedColors || wave._cachedColors.theme !== curTheme || wave._cachedColors.kind !== wave.kind) {
    wave._cachedColors = {
      theme: curTheme,
      kind: wave.kind,
      tone: waveTone(),
      ink: themeColour('--ink') || '255 255 255',
      text: themeColour('--text') || '#f4f4f7'
    };
  }
  var tone = wave._cachedColors.tone;
  var ink = wave._cachedColors.ink;
  function paint(played) {
    ctx.fillStyle = played ? tone.outline : 'rgb(' + ink + ' / 0.10)';
    ctx.fill(outline);
    ctx.fillStyle = played ? tone.body : 'rgb(' + ink + ' / 0.24)';
    ctx.fill(body);
  }

  paint(false);
  var head = Math.round(wave.ratio * w);
  ctx.save();
  ctx.beginPath();
  ctx.rect(0, 0, head, h);
  ctx.clip();
  paint(true);
  ctx.restore();

  // The A–B part: shaded between its ends, or a line at A while B is still to come.
  var loopDur = (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive())
    ? ((window.Jam.syncClock() || {}).duration || 0)
    : (($('audio') && $('audio').duration) || 0);
  if (ABLOOP.a !== null && loopDur && isFinite(loopDur)) {
    var ax = Math.round(Math.min(1, ABLOOP.a / loopDur) * w);
    var bx = ABLOOP.b !== null ? Math.round(Math.min(1, ABLOOP.b / loopDur) * w) : ax;
    ctx.fillStyle = 'rgb(' + ink + ' / 0.10)';
    if (bx > ax) { ctx.fillRect(ax, 0, bx - ax, h); }
    ctx.fillStyle = 'rgb(' + ink + ' / 0.55)';
    ctx.fillRect(ax, 0, Math.max(1, dpr), h);
    if (bx > ax) { ctx.fillRect(Math.max(0, bx - Math.max(1, dpr)), 0, Math.max(1, dpr), h); }
  }

  // The theme's text colour, so the playhead shows on a pink waveform as well as a
  // blue one, in any theme.
  ctx.fillStyle = wave._cachedColors.text;
  ctx.fillRect(Math.max(0, Math.min(w - 2, head - 1)), 0, Math.max(2, 2 * dpr), h);
}

function waveTone() {
  var prefix = wave.kind === 'song' ? '--wave-song'
             : wave.kind === 'instrumental' ? '--wave-inst'
             : wave.kind === 'cover' ? '--wave-cover'
             : '--wave-default';
  var body = themeColour(prefix + '-body');
  var outline = themeColour(prefix + '-outline');
  if (body && outline) { return { body: body, outline: outline }; }
  if (wave.kind === 'song') { return { body: 'rgba(56, 175, 235, 0.70)', outline: 'rgba(56, 175, 235, 0.28)' }; }
  if (wave.kind === 'instrumental') { return { body: 'rgba(52, 200, 140, 0.70)', outline: 'rgba(52, 200, 140, 0.28)' }; }
  if (wave.kind === 'cover') { return { body: 'rgba(220, 100, 155, 0.70)', outline: 'rgba(220, 100, 155, 0.28)' }; }
  return { body: 'rgba(167, 139, 250, 0.70)', outline: 'rgba(167, 139, 250, 0.28)' };
}

function normalise(values) {
  var max = 0;
  for (var i = 0; i < values.length; i++) { if (values[i] > max) { max = values[i]; } }
  if (!max) { return values; }
  return values.map(function (v) { return v / max; });
}

/* The server computes the waveform once and caches it.  Decoding the file here is
   the fallback, for a server that cannot. */
var _waveCache = {};
var _waveCacheKeys = [];
function _cacheWavePeaks(key, peaks, rms) {
  if (!key || !peaks || !peaks.length) { return; }
  if (!_waveCache[key]) {
    _waveCacheKeys.push(key);
    if (_waveCacheKeys.length > 24) {
      delete _waveCache[_waveCacheKeys.shift()];
    }
  }
  _waveCache[key] = { peaks: peaks, rms: rms };
}

async function loadWave(url, peaksUrl, opts) {
  var keepLoop = Boolean(opts && opts.keepLoop);
  var keepRatio = Boolean(opts && opts.keepRatio);
  if (!keepLoop && ABLOOP.a !== null) { abLoopClear(); }   // a part belongs to the take it was set on
  var cacheKey = peaksUrl || url;
  wave.token = (wave.token || 0) + 1;
  var token = wave.token;
  if (cacheKey && _waveCache[cacheKey]) {
    wave.peaks = _waveCache[cacheKey].peaks;
    wave.rmss = _waveCache[cacheKey].rms;
    if (keepRatio) { syncWaveRatio(); } else { wave.ratio = 0; }
    drawWave();
    return;
  }
  wave.peaks = null;
  wave.rmss = null;
  if (keepRatio) { syncWaveRatio(); } else { wave.ratio = 0; }
  drawWave();
  if (peaksUrl) {
    try {
      var cached = await api(peaksUrl);
      if (token !== wave.token) { return; }   // another take started meanwhile
      if (cached && cached.peaks && cached.peaks.length) {
        _cacheWavePeaks(cacheKey, cached.peaks, cached.rms);
        wave.peaks = cached.peaks;
        wave.rmss = cached.rms;
        if (keepRatio) { syncWaveRatio(); }
        drawWave();
        return;
      }
    } catch (err) { /* decode it here instead */ }
  }
  try {
    var response = await fetch(url);
    var buffer = await response.arrayBuffer();
    if (!audioCtx) { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); }
    if (audioCtx.state === 'suspended') { audioCtx.resume(); }
    var decoded = await audioCtx.decodeAudioData(buffer.slice(0));
    var data = decoded.getChannelData(0);
    var per = Math.max(1, Math.floor(data.length / WAVE_COLS));
    var peaks = [];
    var rmss = [];
    for (var i = 0; i < WAVE_COLS; i++) {
      var start = i * per;
      var peak = 0;
      var sum = 0;
      var count = 0;
      for (var j = 0; j < per; j += 16) {
        var value = data[start + j] || 0;
        var magnitude = value < 0 ? -value : value;
        if (magnitude > peak) { peak = magnitude; }
        sum += value * value;
        count += 1;
      }
      peaks.push(peak);
      rmss.push(count ? Math.sqrt(sum / count) : 0);
    }
    if (token !== wave.token) { return; }
    var normPeaks = normalise(peaks);
    var normRms = normalise(rmss);
    _cacheWavePeaks(cacheKey, normPeaks, normRms);
    wave.peaks = normPeaks;
    wave.rmss = normRms;
    if (keepRatio) { syncWaveRatio(); }
    drawWave();
  } catch (err) { /* the waveform is optional. The player still works. */ }
}

function column(values, index, columns) {
  if (!values) { return 0; }
  return values[Math.min(values.length - 1, Math.floor(index * values.length / columns))];
}

function syncWaveRatio() {
  if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
    var clk = window.Jam.syncClock();
    if (clk.duration && isFinite(clk.duration)) {
      wave.ratio = Math.max(0, Math.min(1, (clk.currentTime || 0) / clk.duration));
    }
    return;
  }
  var audio = $('audio');
  if (audio.duration && isFinite(audio.duration)) {
    wave.ratio = Math.max(0, Math.min(1, audio.currentTime / audio.duration));
  }
}

/* ------------------------------------------------------------ end fade
   A fade over the last seconds of a take whose recording stops abruptly: one click on the player's fade button turns
   it on, at the length set in Settings, and its pop-up changes the length or turns it off.  Nothing is written to the
   take's audio: the player brings the volume down as the end comes, and a saved file (FLAC, WAV, MP3, video, DAW) is
   written with the same fade.  Kept per take (end_fade). */
var END_FADE = { gain: 1, saving: null };

function endFadeOf(take) {
  var seconds = take ? Number(take.end_fade) : 0;
  return seconds > 0 ? seconds : 0;
}

function endFadeDefault() {
  var seconds = Number(setting('playback.end_fade', 5));
  return seconds > 0 ? seconds : 5;
}

/* The player's volume, times how far into the fade the take is.  Left alone while Jam's sync owns the volume. */
function applyEndFade() {
  var audio = $('audio');
  if (!audio || !$('volume')) { return; }
  if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) { return; }
  var take = State.loadedId ? currentTake() : null;
  var seconds = take && take.id === State.loadedId ? endFadeOf(take) : 0;
  var gain = 1;
  if (seconds && isFinite(audio.duration) && audio.duration > 0) {
    var left = audio.duration - audio.currentTime;
    if (left < seconds) { gain = Math.max(0, Math.min(1, left / seconds)); }
  }
  var want = (Number($('volume').value) / 100) * gain;
  END_FADE.gain = gain;
  if (Math.abs(audio.volume - want) > 0.002) { audio.volume = want; }
}

function paintEndFade() {
  var button = $('btn-endfade');
  if (!button) { return; }
  var take = currentTake();
  var on = Boolean(take && endFadeOf(take));
  button.disabled = !take || !take.has_audio;
  button.classList.toggle('on', on);
  button.setAttribute('aria-pressed', on ? 'true' : 'false');
  button.title = on ? t('Fades out over the last {seconds} s', { seconds: endFadeOf(take) }) : t('Fade out the end');
  var pop = $('endfade-pop');
  if (pop && !pop.classList.contains('hidden')) { paintEndFadePop(take); }
}

function paintEndFadePop(take) {
  var seconds = endFadeOf(take);
  $('endfade-on').checked = Boolean(seconds);
  var shown = seconds || Number($('endfade-length').value) || endFadeDefault();
  $('endfade-length').value = shown;
  $('endfade-value').textContent = t('{seconds} s', { seconds: shown });
  $('endfade-length').disabled = !seconds;
}

async function saveEndFade(take, seconds) {
  var value = seconds ? Math.round(seconds * 10) / 10 : null;
  take.end_fade = value;
  (State.takes || []).forEach(function (item) { if (item.id === take.id) { item.end_fade = value; } });
  if (State.loadedTake && State.loadedTake.id === take.id) { State.loadedTake.end_fade = value; }
  applyEndFade();
  paintEndFade();
  try {
    await api('/api/takes/' + encodeURIComponent(take.id) + '/end-fade', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ seconds: value })
    });
  } catch (err) {
    statusLine(t('Could not save the fade: {message}', { message: err.message }), 'bad');
  }
}

function closeEndFadePop() {
  var pop = $('endfade-pop');
  if (pop) { pop.classList.add('hidden'); }
}

function wireEndFade() {
  var button = $('btn-endfade');
  if (!button || $('endfade-pop')) { return; }
  var pop = document.createElement('div');
  pop.id = 'endfade-pop';
  pop.className = 'endfade-pop hidden';
  pop.setAttribute('role', 'dialog');
  pop.setAttribute('aria-label', t('Fade out the end'));
  pop.innerHTML =
    '<label class="endfade-row"><span>' + esc(t('Length')) + '</span>' +
      '<input type="range" id="endfade-length" min="1" max="30" step="0.5">' +
      '<span id="endfade-value" class="muted"></span></label>' +
    '<label class="check endfade-row"><input type="checkbox" id="endfade-on"> ' + esc(t('Fade out')) + '</label>' +
    '<p class="hint">' + esc(t('Heard as it plays, and written into a file only when the take is saved.')) + '</p>';
  document.body.appendChild(pop);
  button.addEventListener('click', function (event) {
    event.stopPropagation();
    var take = currentTake();
    if (!take || !take.has_audio) { return; }
    if (!pop.classList.contains('hidden')) { closeEndFadePop(); return; }
    // One click turns it on at the length in Settings; the pop-up is there to change it, or turn it off.
    if (!endFadeOf(take)) { saveEndFade(take, endFadeDefault()); }
    var box = button.getBoundingClientRect();
    pop.classList.remove('hidden');
    pop.style.right = Math.max(8, window.innerWidth - box.right) + 'px';
    pop.style.bottom = (window.innerHeight - box.top + 8) + 'px';
    paintEndFadePop(take);
  });
  pop.addEventListener('click', function (event) { event.stopPropagation(); });
  $('endfade-length').addEventListener('input', function () {
    $('endfade-value').textContent = t('{seconds} s', { seconds: Number($('endfade-length').value) });
  });
  $('endfade-length').addEventListener('change', function () {
    var take = currentTake();
    if (take && $('endfade-on').checked) { saveEndFade(take, Number($('endfade-length').value)); }
  });
  $('endfade-on').addEventListener('change', function () {
    var take = currentTake();
    if (!take) { return; }
    saveEndFade(take, $('endfade-on').checked ? Number($('endfade-length').value) || endFadeDefault() : null);
  });
  // Anywhere else closes it: on pointerdown, since some of the page stops its clicks from reaching the document.
  document.addEventListener('pointerdown', function (event) {
    if (!pop.contains(event.target) && !button.contains(event.target)) { closeEndFadePop(); }
  });
  document.addEventListener('keydown', function (event) { if (event.key === 'Escape') { closeEndFadePop(); } });
}

function waveLoop() {
  abLoopCheck();
  applyEndFade();
  syncWaveRatio();
  // Not under the full-screen visualizer, which covers it (it redraws the waveform on closing).
  if (!document.body.classList.contains('visualizer-open')) {
    drawWave();
    updateTimes();
  }
  if (!$('audio').paused && !$('audio').ended) {
    wave.raf = requestAnimationFrame(waveLoop);
  } else {
    wave.raf = null;
  }
}

function startWaveLoop() {
  if (wave.raf === null) { wave.raf = requestAnimationFrame(waveLoop); }
}

function stopWaveLoop() {
  if (wave.raf !== null) { cancelAnimationFrame(wave.raf); wave.raf = null; }
  syncWaveRatio();
  drawWave();
  updateTimes();
}

function seekFromPointer(event) {
  var canvas = $('wave');
  var rect = canvas.getBoundingClientRect();
  if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
    var clk = window.Jam.syncClock();
    if (!rect.width || !clk.duration || !isFinite(clk.duration)) { return; }
    var sRatio = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
    var sAt = sRatio * clk.duration;
    ABLOOP.last = sAt;
    window.Jam.syncSeek(sAt);
    wave.ratio = sRatio;
    drawWave();
    updateTimes();
    return;
  }
  var audio = $('audio');
  if (!rect.width || !audio.duration || !isFinite(audio.duration)) { return; }
  var ratio = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
  audio.currentTime = ratio * audio.duration;
  wave.ratio = ratio;
  drawWave();
  updateTimes();
}

function syncPlayerHeight() {
  var bar = document.querySelector('.player');
  if (!bar) { return; }
  var h = Math.round(bar.getBoundingClientRect().height);
  if (h > 0) {
    document.documentElement.style.setProperty('--player-h', h + 'px');
  }
}
window.syncPlayerHeight = syncPlayerHeight;

function wireTransport() {
  syncPlayerHeight();
  var playerBar = document.querySelector('.player');
  if (playerBar && typeof ResizeObserver === 'function') {
    new ResizeObserver(syncPlayerHeight).observe(playerBar);
  }
  window.addEventListener('resize', syncPlayerHeight);
  var audio = $('audio');
  var lastPauseAt = 0;
  $('btn-play').addEventListener('click', function () {
    if (window.Rack && typeof window.Rack.resume === 'function') {
      window.Rack.resume();
    }
    if (window.PianoRoll && window.PianoRoll.isPlaying) {
      window.PianoRoll.stop();
      State.audition = null;
      paintAudition();
      paintTransport();
      return;
    }

    if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
      window.Jam.togglePlay();
      return;
    }
    var now = Date.now();
    var activeId = typeof selectedTakeId === 'function' ? selectedTakeId() : null;
    var activeTake = (activeId && typeof takeById === 'function' ? takeById(activeId) : null) ||
                     (activeId && State.formTake && State.formTake.id === activeId ? State.formTake : null);

    // 1. Audio is currently sounding (a take, a source audition, a stem): the transport button
    //    pauses it.  It used to switch to the take left in focus on the takes page instead, so
    //    pausing a song started from a playlist started that take.  The button says pause while
    //    something plays, so it pauses; to move to another take, play it from its own card, or
    //    press this twice — the first press pauses, the second plays the take in focus.
    if (!audio.paused && !audio.ended) {
      lastPauseAt = now;
      audio.pause();
      if (State.playing) { State.playing = null; paintTakes(); }
      paintTransport();
      return;
    }

    // Prevent accidental rapid double-clicks immediately restarting playback right after pause
    if (now - lastPauseAt < 300) {
      return;
    }

    // 2. Audio is not playing.  The transport's own song comes back: whatever the lower player
    //    shows as active is what play restarts, from where it stopped — after a pause, or after
    //    it has finished — and never the take the library happens to hold in focus.  A song from
    //    a playlist is one of these, and need not be in the library's list at all.  playTake finds
    //    the take wherever it came from and resumes it without reloading the media.  Only an
    //    empty transport falls through to the take in focus, or the first take with sound.
    var held = State.loadedTake;
    if (held && held.id && held.has_audio !== false) {
      playTake(held.id);
      return;
    }

    if (window.Jam && window.Jam.isOpen() && typeof window.Jam.togglePlay === 'function') {
      window.Jam.togglePlay();
      return;
    }

    if (!activeTake && typeof editorOpen === 'function' && editorOpen()) {
      var edT = editorTake();
      if (edT && edT.has_audio) { activeTake = edT; }
    }

    // 3. Nothing paused to come back to: start or resume the selected take if one is highlighted
    if (activeTake) {
      if (activeTake.has_audio) {
        if (State.loadedId === activeTake.id && audio.src && !audio.ended && audio.currentTime > 0) {
          audio.play().catch(function () {});
          State.playing = activeTake.id;
          paintTakes();
          paintTransport();
          return;
        }
        playTake(activeTake.id);
        return;
      }
      if (activeTake.source_id && typeof sourceById === 'function') {
        var src = sourceById(activeTake.source_id);
        if (src) {
          if ($('source-select')) { $('source-select').value = src.id; }
          playRecording();
          return;
        }
      }
      statusLine(t('This take has not been rendered yet.'), 'hint');
      return;
    }

    var id = currentTakeId();
    if (id) { togglePlay(id); return; }
    if (audio.src && !audio.ended) { audio.play().catch(function () {}); return; }
    var list = playableTakes();
    if (list.length) { playTake(list[0].id); }
  });
  $('btn-prev').addEventListener('click', function () { stepTake(-1); });
  $('btn-next').addEventListener('click', function () { stepTake(1); });
  $('btn-back').addEventListener('click', function () { nudge(-10); });
  $('btn-fwd').addEventListener('click', function () { nudge(10); });
  $('btn-repeat').addEventListener('click', function () {
    audio.loop = !audio.loop;
    paintTransport();
  });
  $('btn-speed').addEventListener('click', function () {
    speedIndex = (speedIndex + 1) % SPEEDS.length;
    audio.playbackRate = SPEEDS[speedIndex];
    if (window.Jam && typeof window.Jam.onRateChange === 'function') { window.Jam.onRateChange(SPEEDS[speedIndex]); }
    $('btn-speed').textContent = SPEED_LABELS[speedIndex];
    $('btn-speed').classList.toggle('on', SPEEDS[speedIndex] !== 1);
  });
  $('btn-star').addEventListener('click', async function () {
    var take = currentTake();
    if (!take) { return; }
    try {
      await api('/api/takes/' + take.id + '/favourite?value=' + (take.favourite ? 'false' : 'true'), { method: 'POST' });
      take.favourite = take.favourite ? 0 : 1;
      paintTransport();
      loadTakes();
    } catch (err) { /* leave the star as it was */ }
  });
  if ($('btn-fx-rack')) {
    $('btn-fx-rack').addEventListener('click', function () {
      if (window.Rack) { window.Rack.toggle(); }
    });
  }
  if ($('ed-btn-mastering')) { $('ed-btn-mastering').addEventListener('click', toggleEdMastering); }
  if ($('ed-btn-picture')) {
    $('ed-btn-picture').addEventListener('click', function (event) { event.stopPropagation(); this.blur(); togglePictureMenu(); });
    document.addEventListener('click', function (event) {
      if ($('ed-picture-menu') && !event.target.closest('#ed-picture-menu')) { closePictureMenu(); }
    });
  }
  $('btn-mute').addEventListener('click', function () {
    audio.muted = !audio.muted;
    if (window.Jam && typeof window.Jam.onVolumeChange === 'function') { window.Jam.onVolumeChange(); }
    paintTransport();
  });
  $('volume').addEventListener('input', function () {
    audio.volume = Number($('volume').value) / 100;
    END_FADE.gain = 1;
    applyEndFade();
    audio.muted = false;
    if (window.Jam && typeof window.Jam.onVolumeChange === 'function') { window.Jam.onVolumeChange(); }
    try { localStorage.setItem('yue2.volume', $('volume').value); } catch (err) { /* private mode */ }
    paintTransport();
  });
  var saved = null;
  try { saved = localStorage.getItem('yue2.volume'); } catch (err) { saved = null; }
  if (saved !== null) {
    $('volume').value = saved;
    audio.volume = Number(saved) / 100;
  }

  if ('mediaSession' in navigator) {
    var handlers = {
      play: function () {
        if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
          if (!window.Jam.isSyncPlaying()) { window.Jam.togglePlay(); }
          return;
        }
        var id = currentTakeId(); if (id && audio.paused) { togglePlay(id); }
      },
      pause: function () {
        if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) {
          if (window.Jam.isSyncPlaying()) { window.Jam.togglePlay(); }
          return;
        }
        var id = currentTakeId(); if (id && !audio.paused) { togglePlay(id); }
      },
      previoustrack: function () { stepTake(-1); },
      nexttrack: function () { stepTake(1); },
      seekbackward: function () { nudge(-10); },
      seekforward: function () { nudge(10); }
    };
    Object.keys(handlers).forEach(function (name) {
      try { navigator.mediaSession.setActionHandler(name, handlers[name]); } catch (err) { /* unsupported action */ }
    });
  }

  ['play', 'playing', 'pause', 'ended', 'loadedmetadata', 'durationchange', 'seeking', 'error'].forEach(function (name) {
    audio.addEventListener(name, function () {
      if (name === 'playing' && State.auditionLoading) {
        State.auditionLoading = false;
        var sel = $('score-sf2-select');
        var sfLabel = (sel && sel.selectedOptions && sel.selectedOptions[0]) ? sel.selectedOptions[0].textContent : 'SoundFont';
        $('np-meta').textContent = t('MIDI Recording (SoundFont: {sfLabel})', { sfLabel: sfLabel });
        statusLine(t('Playing MIDI audio ({sfLabel})', { sfLabel: sfLabel }), 'ok');
      }
      if (name === 'error' || name === 'ended' || name === 'pause') {
        State.auditionLoading = false;
      }
      updateTimes(); paintTransport(); paintAudition();
    });
  });
  audio.addEventListener('timeupdate', function () { abLoopCheck(); updateTimes(); applyEndFade(); });
  audio.addEventListener('seeked', applyEndFade);
  audio.addEventListener('loadedmetadata', applyEndFade);
  wireEndFade();
  audio.addEventListener('seeked', function () { ABLOOP.last = audio.currentTime || 0; });
  if ($('btn-abloop')) { $('btn-abloop').addEventListener('click', abLoopPress); }
  paintAbLoop();
  paintTransport();
}

function wireWave() {
  var canvas = $('wave');
  canvas.addEventListener('pointerdown', function (event) {
    wave.seeking = true;
    try { canvas.setPointerCapture(event.pointerId); } catch (err) { /* older browsers */ }
    seekFromPointer(event);
  });
  canvas.addEventListener('pointermove', function (event) {
    if (wave.seeking) { seekFromPointer(event); }
  });
  canvas.addEventListener('pointerup', function () { wave.seeking = false; });
  canvas.addEventListener('pointercancel', function () { wave.seeking = false; });
  window.addEventListener('resize', function () { drawWave(); });
  var audio = $('audio');
  audio.addEventListener('play', startWaveLoop);
  audio.addEventListener('playing', startWaveLoop);
  ['playing', 'seeked', 'ratechange'].forEach(function (name) { audio.addEventListener(name, keepBeat); });
  audio.addEventListener('pause', stopWaveLoop);
  audio.addEventListener('ended', function () {
    if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) { return; }
    stopWaveLoop(); wave.ratio = 1; drawWave();
    // A song played from a playlist goes on to the next in it, decided from the song that ended and before
    // anything else is loaded: the library's chosen take used to be put in the player first, so the playlist
    // never found its place and that take was what came next.
    var endedId = State.loadedId;
    // While Jam is open, loop the active Jam pass seamlessly through the main bottom player.
    if (window.Jam && window.Jam.isOpen() && typeof window.Jam.shouldLoop === 'function' && window.Jam.shouldLoop(endedId)) {
      audio.currentTime = 0;
      audio.play().catch(function () {});
      return;
    }
    if (State.activeView === 'playlists' && State.playlistQueue && State.playlistQueue.length) {
      var q = State.playlistQueue;
      for (var qi = 0; qi + 1 < q.length; qi++) {
        if (q[qi].id === endedId) {
          playTake(q[qi + 1].id);
          if (typeof paintPlaylistActiveRow === 'function') { paintPlaylistActiveRow(); }
          return;
        }
      }
    }
    State.playing = null; State.audition = null;
    var activeId = typeof selectedTakeId === 'function' ? selectedTakeId() : null;
    var activeTake = (activeId && typeof takeById === 'function' ? takeById(activeId) : null) ||
                     (activeId && State.formTake && State.formTake.id === activeId ? State.formTake : null);
    if (activeTake && typeof activateTakeRecording === 'function') {
      activateTakeRecording(activeTake);
    } else {
      paintTakes();
      paintBulk(); paintTransport(); paintAudition();
    }
    if (typeof paintPlaylistActiveRow === 'function') { paintPlaylistActiveRow(); }
  });
  audio.addEventListener('pause', function () {
    if (window.Jam && typeof window.Jam.isSyncActive === 'function' && window.Jam.isSyncActive()) { return; }
    // Ignore the pause that fires while a new track is being loaded.
    if (Date.now() - (State.playRequestedAt || 0) < 800) { return; }
    if (State.playing) {
      State.playing = null;
      paintTakes();
      paintTransport();
      if (typeof paintPlaylistActiveRow === 'function') { paintPlaylistActiveRow(); }
    }
    // A recording being auditioned stays loaded while paused, so the bar and the
    // space bar resume it rather than starting a take. Only the sound stops.
    paintAudition();
  });
  ['play', 'playing', 'pause', 'ended'].forEach(function (name) { audio.addEventListener(name, paintStructureNotice); });
  audio.addEventListener('seeking', function () { syncWaveRatio(); drawWave(); });
  audio.addEventListener('timeupdate', function () { syncWaveRatio(); drawWave(); });
}

/* ------------------------------------------------------------------- form */
async function uploadFile(file) {
  if (!file) { return; }
  statusLine(t('Uploading {name}…', { name: file.name }), 'wait');
  var form = new FormData();
  form.append('file', file);
  try {
    var source = await api('/api/sources', { method: 'POST', body: form });
    await loadSources();
    $('source-select').value = source.id;
    setSelection({ formTakeId: Selection.formTakeId });
    paintSource();
    var msg = source.duplicate
      ? t('That recording is already in the library.')
      : (source.transcribe_state === 'done'
         ? t('Uploaded MIDI file. Score is ready.')
         : t('Uploaded. Transcribe it to get a score.'));
    statusLine(msg, 'good');
  } catch (err) {
    statusLine(t('Upload failed: {message}', { message: err.message }), 'bad');
  }
}

async function doTranscribe() {
  var source = currentSource();
  if (!source) { statusLine(t('Choose a recording first.'), 'bad'); return; }
  try {
    await api('/api/sources/' + source.id + '/transcribe', { method: 'POST' });
    source.transcribe_state = 'queued';
    paintSource();
  } catch (err) {
    statusLine(t('Could not start: {message}', { message: err.message }), 'bad');
  }
}

function coverProblem() {
  var source = currentSource();
  if (!source && recordingLessCover()) { return ''; }      // it renders its own score (doRender)
  if (!source) { return t('Choose a recording first.'); }
  // A cover follows the recording's own melody, so it needs a score: the one
  // transcribed from it, or one in the box. With neither, rendering used to go
  // ahead and the model wrote its own melody, which is not a cover and sounded
  // like a different song.
  if (!source.has_score && !$('abc').value.trim()) {
    return t('This recording has not been transcribed, so there is no melody to cover. Press Transcribe first. For a melody YuE2 writes itself, use Song from a prompt.');
  }
  return '';
}

function coverBody(seed) {
  var source = currentSource();
  return withAdvancedSettings(withStyleLora({
    source_id: source.id,
    title: $('title').value.trim() || guessTitle($('lyrics').value) || source.title,
    style: $('style').value,
    lyrics: $('lyrics').value,
    abc: $('abc').value,
    mode: $('mode').value,
    seed: seed,
    interpretation: $('interpretation').value,
    max_duration: capInBox(),
    space_id: targetSpaceId(),
    voice_id: VOICES.pick || null,
    voice_mix: voiceMixWanted(),
    realaudio: $('realaudio').checked, normalise: normaliseWanted()
  }));
}

/* A cover the planner wrote around the recording's tune (Expand to full song), not yet rendered:
   its plan is in the box, so Create cover renders that take rather than making another beside it.
   With new words the plan no longer fits them, so a new cover is made from the box as usual. */
function humCoverInEditor() {
  var owner = scoreOwner(), source = currentSource();
  if (!owner || owner.kind !== 'cover' || !owner.hook_section || owner.has_audio || !source || owner.source_id !== source.id) { return null; }
  return wordsChanged() ? null : owner;
}

async function doRender() {
  var status = $('render-status');
  var problem = coverProblem();
  if (problem) { status.textContent = problem; status.className = 'status bad'; return; }
  if (humCoverInEditor()) { await renderInPlace(); return; }
  if (!currentSource() && recordingLessCover()) { await renderInPlace(); return; }
  var body = coverBody(pickSeed());
  clearHearError();
  status.textContent = t('Queued…');
  status.className = 'status';
  try {
    await api('/api/takes', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    titleBack();
    status.textContent = '';
    loadTakes();
    closeEditor();
  } catch (err) {
    status.textContent = t('Could not queue: {message}', { message: err.message });
    status.className = 'status bad';
  }
}

/* The score itself decides the length: bars, meter and tempo. Measured against six
   finished renders, this lands within about 5 per cent, unless the cap cuts the song short. */
/* As score.estimate on the server: a bar lasts its meter in quarter notes (6/8 is
   three, not six), Z4 is four bars of rest, and a voice can change meter part way. */
function planLength(abc) {
  if (!abc) { return null; }
  var tempo = /^Q:1\/4=(\d+)/m.exec(abc);
  var bpm = tempo ? parseInt(tempo[1], 10) : 120;
  var meterOf = function (found) { return [parseInt(found[1], 10), parseInt(found[2], 10) || 4]; };
  var headerMeter = [4, 4];
  var meters = {}, quarters = {}, bars = {};
  var voice = null;
  abc.split('\n').forEach(function (raw) {
    var line = raw.trim();
    if (line.indexOf('V:') === 0) { voice = line.slice(2).trim().split(/\s+/)[0] || null; return; }
    var meter = /^M:\s*(\d+)\/(\d+)/.exec(line);
    if (meter) {
      if (voice) { meters[voice] = meterOf(meter); } else { headerMeter = meterOf(meter); }
      return;
    }
    if (!line || line.charAt(0) === '%' || /^[A-Za-z]:/.test(line) || !voice) { return; }
    line.split('|').forEach(function (bar) {
      if (/^[\s:\[\]]*$/.test(bar)) { return; }
      var inline = /\[M:\s*(\d+)\/(\d+)/.exec(bar);
      if (inline) { meters[voice] = meterOf(inline); }
      var m = meters[voice] || headerMeter;
      var rest = /^\s*Z(\d*)\s*$/.exec(bar);
      var count = rest ? (parseInt(rest[1], 10) || 1) : 1;
      bars[voice] = (bars[voice] || 0) + count;
      quarters[voice] = (quarters[voice] || 0) + count * m[0] * 4 / m[1];
    });
  });
  var longest = null;
  Object.keys(quarters).forEach(function (name) { if (longest === null || quarters[name] > quarters[longest]) { longest = name; } });
  if (longest === null || !bpm) { return null; }
  return { bars: bars[longest], bpm: bpm, seconds: quarters[longest] * 60 / bpm };
}

/* The chart is a toggle. The button says what the next click will do. */
function setChart(text) {
  var hasChart = Boolean(text);
  $('chart').textContent = hasChart ? text : '';
  $('chord-chart').textContent = hasChart ? t('Hide chart') : t('Chord chart');
}

function showPlanLength(abc) {
  var node = $('plan-length');
  if (!node) { return; }
  var info = planLength(abc);
  if (!info) { node.textContent = ''; return; }
  var cap = capInBox();
  var text = t('Score is {bars} bars at {bpm} BPM, so about {time}', { bars: info.bars, bpm: info.bpm, time: secs(info.seconds) });
  if (info.seconds > cap) {
    text += t('. Your cap of {time} will cut it short.', { time: secs(cap) });
  } else {
    text += t('. Cap {time}, so it will fit.', { time: secs(cap) });
  }
  node.textContent = text;
}

function chordChart(abc) {
  var section = 'song';
  var voice = null;
  var chart = {};
  var order = [];
  abc.split('\n').forEach(function (raw) {
    var line = raw.trim();
    if (line.charAt(0) === '%') { section = line.replace(/^%\s*/, '') || 'section'; return; }
    if (line.indexOf('V:') === 0) { voice = line.slice(2).trim().split(/\s+/)[0]; return; }
    if (!line || voice !== 'Vocal' || /^[XTM LQK]:/.test(line)) { return; }
    var last = null;
    line.split('|').forEach(function (bar) {
      if (!bar.trim()) { return; }
      // Any symbol that starts with a note: Cmaj7, Bm7b5, and slash chords such as C7/Bb.
      var found = bar.match(/"([A-G][#b]?[^"\s]*)"/g);
      // One bar can carry more than one chord, for example "F#"z8"E"z8. Keep every symbol.
      var list = found ? found.map(function (chord) { return chord.replace(/"/g, ''); })
                       : (last === null ? [] : [last]);
      list.forEach(function (chord) {
        if (!chart[section]) { chart[section] = []; order.push(section); }
        chart[section].push(chord);
        last = chord;
      });
    });
  });
  if (!order.length) {
    return State.mode !== 'cover'
      ? t('No chord symbols in this score. The plan may have come out broken: write a new plan, or choose a calmer Plan variety.')
      : t('No chord symbols in this score. Use full mode when you transcribe to get chords.');
  }
  var total = 0;
  var lines = order.map(function (name) {
    var bars = chart[name];
    total += bars.length;
    var folded = [];
    for (var i = 0; i < bars.length; i++) {
      var count = 1;
      while (i + 1 < bars.length && bars[i + 1] === bars[i]) { count += 1; i += 1; }
      folded.push(count > 1 ? bars[i] + ' x' + count : bars[i]);
    }
    var padded = (name + '            ').slice(0, 12);
    return padded + '| ' + folded.join('  ');
  });
  var distinct = {};
  order.forEach(function (name) { chart[name].forEach(function (chord) { distinct[chord] = 1; }); });
  lines.push('');
  lines.push(t('{total} bars, {keysCount} different chords. {value}', { total: total, keysCount: Object.keys(distinct).length, value: State.mode !== 'cover'
    ? t('A short loop that repeats all song is the model being lazy. Raise Harmony, or edit the symbols.')
    : t('These are the recording’s chords. Edit the symbols, or render in melody mode to let YuE2 choose its own.') }));
  return lines.join('\n');
}

/* ---- an instrumental that plans a vocal line ---------------------------- */
/* The instrumental LoRA writes the vocal part as rests. When it writes a melody
   there instead, the render often sings — not always, which is why this asks
   rather than refuses. */
function openSungWarning(take) {
  State.sungTakeId = take.id;
  $('sung-title').textContent = t('This plan may sing');
  // The same sentence is a status line on the card and the opening line here,
  // so it starts a sentence properly in the window.
  var why = tr(take.error) || t('The plan has a melody in the vocal part.');
  $('sung-text').textContent = why.charAt(0).toUpperCase() + why.slice(1) + '.';
  $('sung-advice').textContent = t('It may be fine. A new plan is quick, and uses a new seed.');
  $('sung-render').textContent = t('Render anyway');
  $('sung-variety').value = take.variety || 'normal';
  $('sung-modal').classList.remove('hidden');
}

function closeSungWarning() {
  State.sungTakeId = null;
  $('sung-modal').classList.add('hidden');
}

async function renderAnyway() {
  var id = State.sungTakeId;
  closeSungWarning();
  if (!id) { return; }
  selectTake(takeById(id));
  await api('/api/takes/' + id + '/render', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ realaudio: $('realaudio').checked, normalise: normaliseWanted() })
  });
  loadTakes();
}

async function replanInstead() {
  var id = State.sungTakeId;
  var variety = $('sung-variety').value;
  closeSungWarning();
  if (!id) { return; }
  selectTake(takeById(id));
  await api('/api/takes/' + id + '/replan', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ variety: variety })
  });
  awaitNewPlan(id);
  statusLine(t('Writing a new plan, with a new seed…'));
  loadTakes();
}

/* ------------------------------------------------------------------ Logs viewer */
var LogsState = {
  open: false,
  level: 'ALL',
  source: 'ALL',
  search: '',
  timer: null
};

function openLogsModal() {
  LogsState.open = true;
  var panel = $('logs-panel');
  if (panel) {
    panel.style.left = '';
    panel.style.right = '';
    panel.style.top = '';
    panel.style.bottom = '';
    panel.style.width = '';
    panel.classList.remove('hidden');
  }
  if ($('open-logs')) { $('open-logs').classList.add('active'); }
  var consoleEl = $('logs-console');
  if (consoleEl && !consoleEl.children.length) { consoleEl.innerHTML = '<div class="logs-empty">' + t('Loading logs…') + '</div>'; }
  fetchLogs();
  if (LogsState.timer) { clearInterval(LogsState.timer); }
  // Live off pauses the panel, so the lines stay put while they are read. A filter or a
  // search still fetches once; ticking Live again catches up at once.
  LogsState.timer = setInterval(function () {
    if ($('logs-tail') && !$('logs-tail').checked) { return; }
    fetchLogs();
  }, 1500);
}

/* The pop-out window beats every two seconds while it is open.  A stale beat means
   it was closed without saying so. */
function logsPoppedOut() {
  try {
    var beat = parseInt(localStorage.getItem('yue2.logs-popout') || '0', 10);
    return Date.now() - beat < 5000;
  } catch (err) { return false; }
}

/* The Logs button and menu item: with the pop-out open, bring it forward. Opening it
   by name finds the window that is already there, without reloading it. */
function showLogs() {
  if (logsPoppedOut()) {
    var popout = window.open('', 'yue2_logs');
    if (popout) {
      // A window of that name that is not the pop-out (a blank one, if it had gone)
      // is sent to it.
      try {
        if (!popout.location.pathname || popout.location.pathname.indexOf('/logs') !== 0) { popout.location = '/logs'; }
      } catch (err) { /* another origin: leave it */ }
      popout.focus();
      return;
    }
  }
  openLogsModal();
}

function closeLogsModal() {
  LogsState.open = false;
  var panel = $('logs-panel');
  if (panel) { panel.classList.add('hidden'); }
  if ($('open-logs')) { $('open-logs').classList.remove('active'); }
  if (LogsState.timer) {
    clearInterval(LogsState.timer);
    LogsState.timer = null;
  }
}

/* The style box is a textarea so its corner can be dragged to show more of a long
   style. At one row it behaves as the text input it replaced: one line that scrolls
   sideways. Taller, it wraps. A style still goes to the model as one line of tags, so
   Enter adds no line and pasted line breaks become spaces. The height is kept per browser. */
var STYLE_HEIGHT_KEY = 'yue2.styleHeight';
function wireStyleBox() {
  var box = $('style');
  if (!box || box.tagName !== 'TEXTAREA') { return; }   // an index.html from before the change
  function fit() {
    var line = parseFloat(window.getComputedStyle(box).lineHeight) || 20;
    // Hidden (another mode's form) it measures 0 and is left as it is.
    if (box.clientHeight) { box.wrap = box.clientHeight < line * 1.8 + 20 ? 'off' : 'soft'; }
  }
  function keep() {
    fit();
    if (!box.offsetHeight) { return; }
    try { localStorage.setItem(STYLE_HEIGHT_KEY, String(box.offsetHeight)); } catch (err) { /* not kept */ }
  }
  try {
    var kept = parseInt(localStorage.getItem(STYLE_HEIGHT_KEY), 10);
    if (kept > 0) { box.style.height = kept + 'px'; }
  } catch (err) { /* storage unavailable: one row */ }
  fit();
  box.addEventListener('keydown', function (event) {
    if (event.key === 'Enter') { event.preventDefault(); }
  });
  box.addEventListener('input', function () {
    if (box.value.indexOf('\n') === -1) { return; }
    var at = box.selectionStart;
    var before = box.value.length;
    box.value = box.value.replace(/[ \t]*[\r\n]+[ \t]*/g, ' ');
    box.selectionStart = box.selectionEnd = Math.max(0, at - (before - box.value.length));
  });
  // A drag of the corner ends with the button let go over the box.
  box.addEventListener('mouseup', keep);
  if (window.ResizeObserver) {
    var timer = null;
    new ResizeObserver(function () { clearTimeout(timer); timer = setTimeout(keep, 300); }).observe(box);
  }
}

async function fetchLogs() {
  if (!LogsState.open) { return; }
  try {
    var url = '/api/logs?limit=300';
    if (LogsState.level && LogsState.level !== 'ALL') {
      url += '&level=' + encodeURIComponent(LogsState.level);
    }
    if (LogsState.source && LogsState.source !== 'ALL') {
      url += '&source=' + encodeURIComponent(LogsState.source);
    }
    if (LogsState.search) {
      url += '&search=' + encodeURIComponent(LogsState.search);
    }
    var res = await fetch(url);
    if (!res.ok) { return; }
    var data = await res.json();
    renderLogs(data.logs || []);
  } catch (err) { /* quiet on fetch error */ }
}

function renderLogs(logs) {
  var consoleEl = $('logs-console');
  if (!consoleEl) { return; }
  if (!logs || !logs.length) {
    consoleEl.innerHTML = '<div class="logs-empty">' + t('No logs matching filter.') + '</div>';
    return;
  }
  var html = logs.map(function (entry) {
    var lvl = esc(entry.level || 'INFO');
    var badgeClass = lvl === 'WARNING' ? 'WARN' : lvl;
    var src = esc((entry.source || 'app').toLowerCase());
    return '<div class="log-row">' +
      '<span class="log-time">' + esc(entry.timestamp || '') + '</span> ' +
      '<span class="log-source ' + src + '">' + src + '</span> ' +
      '<span class="log-badge ' + badgeClass + '">' + badgeClass + '</span> ' +
      '<span class="log-logger">[' + esc(entry.logger || '') + ']</span> ' +
      '<span class="log-msg ' + badgeClass + '">' + esc(entry.message || '') + '</span>' +
      '</div>';
  }).join('');
  consoleEl.innerHTML = html;
  if ($('logs-tail') && $('logs-tail').checked) {
    consoleEl.scrollTop = consoleEl.scrollHeight;
  }
}

function wireLogs() {
  var openBtn = $('open-logs');
  if (openBtn) { openBtn.addEventListener('click', showLogs); }
  // The guide opens in its own tab, so this page stays, and so would the menu.
  var guideLink = $('menu-guide');
  if (guideLink) { guideLink.addEventListener('click', closeBrandMenu); }
  var closeBtn = $('logs-close');
  if (closeBtn) { closeBtn.addEventListener('click', closeLogsModal); }
  // The log panel floats above every window, so Escape closes it first and nothing under it: caught on the
  // way down, before the rack's and the page's own Escape listeners hear it.
  window.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape' || !LogsState.open) { return; }
    event.preventDefault();
    event.stopPropagation();
    closeLogsModal();
  }, true);
  var clearBtn = $('logs-clear');
  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      var consoleEl = $('logs-console');
      if (consoleEl) { consoleEl.innerHTML = '<div class="logs-empty">' + t('Cleared.') + '</div>'; }
    });
  }
  var popoutBtn = $('logs-popout');
  if (popoutBtn) {
    popoutBtn.addEventListener('click', function () {
      window.open('/logs', 'yue2_logs', 'width=1050,height=750,menubar=no,toolbar=no');
      closeLogsModal();
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll('.logs-filter-btn'), function (btn) {
    btn.addEventListener('click', function () {
      Array.prototype.forEach.call(document.querySelectorAll('.logs-filter-btn'), function (b) {
        b.classList.remove('active');
      });
      btn.classList.add('active');
      LogsState.level = btn.dataset.level || 'ALL';
      fetchLogs();
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll('.logs-source-btn'), function (btn) {
    btn.addEventListener('click', function () {
      Array.prototype.forEach.call(document.querySelectorAll('.logs-source-btn'), function (b) {
        b.classList.remove('active');
      });
      btn.classList.add('active');
      LogsState.source = btn.dataset.source || 'ALL';
      fetchLogs();
    });
  });
  if ($('logs-tail')) {
    $('logs-tail').addEventListener('change', function () { if ($('logs-tail').checked) { fetchLogs(); } });
  }
  var searchInput = $('logs-search');
  if (searchInput) {
    var searchTimer = null;
    searchInput.addEventListener('input', function () {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(function () {
        LogsState.search = (searchInput.value || '').trim();
        fetchLogs();
      }, 250);
    });
  }
  // Dragging support for moving the logs window anywhere on screen
  var head = $('logs-panel') ? $('logs-panel').querySelector('.logs-head') : null;
  var box = $('logs-panel');
  if (head && box) {
    var isDragging = false, startX = 0, startY = 0, startLeft = 0, startTop = 0;
    head.addEventListener('mousedown', function (e) {
      if (e.target.closest('button, input, a, select, label')) { return; }
      isDragging = true;
      var rect = box.getBoundingClientRect();
      startX = e.clientX;
      startY = e.clientY;
      startLeft = rect.left;
      startTop = rect.top;
      box.style.position = 'fixed';
      box.style.width = rect.width + 'px';
      box.style.left = startLeft + 'px';
      box.style.top = startTop + 'px';
      box.style.right = 'auto';
      box.style.bottom = 'auto';
      box.style.margin = '0';
      document.body.style.userSelect = 'none';
    });
    document.addEventListener('mousemove', function (e) {
      if (!isDragging) { return; }
      var dx = e.clientX - startX;
      var dy = e.clientY - startY;
      var maxLeft = window.innerWidth - 100;
      var maxTop = window.innerHeight - 80;
      box.style.left = Math.max(10, Math.min(maxLeft, startLeft + dx)) + 'px';
      box.style.top = Math.max(10, Math.min(maxTop, startTop + dy)) + 'px';
    });
    document.addEventListener('mouseup', function () {
      if (isDragging) {
        isDragging = false;
        document.body.style.userSelect = '';
      }
    });
  }
}

/* ------------------------------------------------------------------ wiring */
function wire() {
  wireLogs();
  if ($('engine-pill')) {
    $('engine-pill').addEventListener('click', function () {
      if (State.training && State.training.identity_id) {
        openIdentities();
        showIdentity(State.training.identity_id);
      }
    });
  }
  paintPresets();
  if ($('lora-presets')) {
    $('lora-presets').addEventListener('click', function (event) {
      var button = event.target.closest('[data-lora-style]');
      if (!button || !button.dataset.loraStyle) { return; }
      applyLoraStyle(button.dataset.loraStyle, button.dataset.trigger);
    });
  }
  $('presets').addEventListener('click', function (event) {
    var button = event.target.closest('[data-preset]');
    if (button) {
      var item = loraChosen();
      if (item && item.trigger) {
        $('style').value = item.trigger + ', ' + button.dataset.preset;
        State.loraTrigger = item.trigger;
      } else {
        $('style').value = button.dataset.preset;
        State.loraTrigger = null;
      }
      $('style').dataset.touched = '1';
      paintVocals();
      paintStyleLoraNote();
      saveForm();
    }
  });
  if ($('style-picker-btn')) {
    $('style-picker-btn').addEventListener('click', toggleStylePicker);
  }
  if ($('style-save')) { $('style-save').addEventListener('click', saveCurrentStyle); }
  if ($('style-picker-menu')) {
    $('style-picker-menu').addEventListener('click', function (event) {
      var bin = event.target.closest('[data-style-del]');
      if (bin) { deleteSavedStyle(bin.dataset.styleDel); return; }
      if (event.target.closest('[data-style-group]')) {
        try { localStorage.setItem(SAVED_STYLES_OPEN_KEY, savedStylesOpen() ? '0' : '1'); } catch (err) { /* private mode */ }
        // After this click has been heard everywhere: redrawn now, the heading would be out of the page
        // by the time the page asks whether the click was inside the menu, and the menu would shut.
        setTimeout(paintStylePickerMenu, 0);
        return;
      }
      var kept = event.target.closest('[data-style-saved]');
      if (kept) { applySavedStyle(kept.dataset.styleSaved); return; }
      var item = event.target.closest('[data-style-name]');
      if (item) {
        applyCannedStyle(item.dataset.styleName);
      }
    });
    $('style-picker-menu').addEventListener('input', function (event) {
      if (event.target.id === 'style-picker-search') {
        paintStylePickerMenu(event.target.value);
      }
    });
    $('style-picker-menu').addEventListener('keydown', function (event) {
      if (event.key === 'Enter') {
        var first = $('style-picker-menu').querySelector('.style-picker-item');
        if (first && first.dataset.styleSaved) {
          event.preventDefault();
          applySavedStyle(first.dataset.styleSaved);
        } else if (first && first.dataset.styleName) {
          event.preventDefault();
          applyCannedStyle(first.dataset.styleName);
        }
      }
    });
  }
  $('vocal-sex').addEventListener('click', function (event) {
    var button = event.target.closest('[data-sex]');
    if (button) { setVocalSex(button.dataset.sex); }
  });
  $('vocal-tone').addEventListener('click', function (event) {
    var button = event.target.closest('[data-tone]');
    if (button) { toggleVocalTone(button.dataset.tone); }
  });
  $('style').addEventListener('input', paintVocals);
  $('harmony').addEventListener('input', paintHarmony);
  // Harmony and Plan variety decide whether an open instrumental's main button renders its plan or writes a new one.
  $('harmony').addEventListener('input', function () { if (State.mode === 'inst') { paintInstSource(); } });
  if ($('variety')) { $('variety').addEventListener('change', function () { if (State.mode === 'inst') { paintInstSource(); } }); }

  $('browse').addEventListener('click', function () { $('file').click(); });
  $('file').addEventListener('change', function (event) { uploadFile(event.target.files[0]); });
  if ($('record-melody-btn')) {
    $('record-melody-btn').addEventListener('click', function (e) {
      e.preventDefault();
      if (window.Recorder) { window.Recorder.openModal(); }
    });
  }
  if ($('source-record-btn')) {
    $('source-record-btn').addEventListener('click', function (e) {
      e.preventDefault();
      if (window.Recorder) { window.Recorder.openModal(); }
    });
  }
  var drop = $('drop');
  drop.addEventListener('dragover', function (event) { event.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', function () { drop.classList.remove('over'); });
  drop.addEventListener('drop', function (event) {
    event.preventDefault();
    drop.classList.remove('over');
    if (event.dataTransfer.files.length) { uploadFile(event.dataTransfer.files[0]); }
  });

  $('source-select').addEventListener('change', function () {
    State.tempoQuiet = null;
    // A cover whose recording is not here: the recording chosen becomes its own (#60), and the take stays open.
    var orphan = recordingLessCover();
    if (orphan && $('source-select').value) { linkRecording(orphan, $('source-select').value); return; }
    var boxTake = scoreTakeId() ? takeById(scoreTakeId()) : null;
    var recordingScore = Selection.boxKind === 'source' || Boolean(boxTake && boxTake.source_id);
    // Choosing a recording the box's take did not come from lets go of that take:
    // its words and its score are not this recording's, and covering one with the
    // other's score is how a render came out as a different song.
    if (scoreTakeId() && !boxShowsSource($('source-select').value)) { setSelection({}); }
    // An instrumental set to no recording: a recording's score in the box goes too.
    if (State.mode === 'inst' && !$('source-select').value && recordingScore) { clearRecordingScore(); }
    paintSource();
  });
  $('transcribe').addEventListener('click', doTranscribe);
  $('create-cover').addEventListener('click', doRender);
  wireEditor();
  wirePlaylists();
  $('create-song').addEventListener('click', doPlan);
  $('render-take').addEventListener('click', doRenderTake);
  if ($('make-instrumental')) { $('make-instrumental').addEventListener('click', doMakeInstrumental); }
  $('lyrics').addEventListener('input', setScoreActions);
  if ($('keep-tune')) {
    $('keep-tune').addEventListener('change', function () {
      setScoreActions();
      if (typeof editorOpen === 'function' && editorOpen()) { paintEditor(); }
    });
  }
  if ($('sing-new-words')) { $('sing-new-words').addEventListener('click', doSingNewWords); }
  $('sung-cancel').addEventListener('click', closeSungWarning);
  $('sung-render').addEventListener('click', renderAnyway);
  $('sung-replan').addEventListener('click', replanInstead);
  $('sung-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('sung-modal'))) { closeSungWarning(); }
  });
  $('reroll').addEventListener('click', doReroll);
  document.querySelector('.modes').addEventListener('click', function (event) {
    var button = event.target.closest('[data-mode]');
    if (!button) { return; }
    var heldTake = scoreTakeId() || selectedTakeId();
    setMode(button.dataset.mode);
    // A switch that let go of the open take starts a new one, and a new take starts from the defaults.
    if (heldTake && !(scoreTakeId() || selectedTakeId())) { writeAdvancedSettings(ADVANCED_DEFAULTS); }
    saveForm();
  });

  $('save-score').addEventListener('click', function () { saveScore(false); });
  if ($('score-save')) {
    $('score-save').addEventListener('click', function () { saveScore(false); });
  }

  $('do-replace').addEventListener('click', function () {
    var find = $('find-chord').value.trim();
    var replace = $('replace-chord').value.trim();
    if (!find) { statusLine(t('Type the chord to find first.'), 'bad'); return; }
    var text = $('abc').value;
    var quoted = '"' + find + '"';
    var count = text.split(quoted).length - 1;
    if (!count) { statusLine(t('This score has no chord "{find}".', { find: find }), 'bad'); return; }
    $('abc').value = text.split(quoted).join('"' + replace + '"');
    setChart(chordChart($('abc').value));
    syncEditor();
    statusLine(t('Replaced {count} with "{replace}". Now save the score, then render.', { count: count, replace: replace }), 'good');
  });

  // Wired with care: the page is read apart from this script, and an older page has neither.
  if ($('fit-voices')) { $('fit-voices').addEventListener('click', fitVoices); }
  if ($('lyrics')) { $('lyrics').addEventListener('input', paintVoiceCues); }

  $('chord-chart').addEventListener('click', function () {
    if ($('chart').textContent) { setChart(''); return; }
    setChart(chordChart($('abc').value));
    showPlanLength($('abc').value);
  });

  $('dice').addEventListener('click', function () {
    $('seed').value = Math.floor(Math.random() * 4294967295);
    $('seed-fixed').checked = true;
  });

  $('width-toggle').addEventListener('click', function () {
    applyWidth(State.width === 'wide' ? 'fit' : 'wide');
  });
  // One chip folds every take down, or opens them all again: those on the page now, and any that come after.
  $('fold-toggle').addEventListener('click', function () {
    var on = !foldedView();
    saveFolded(on);
    UNFOLDED = {};
    Array.prototype.forEach.call(document.querySelectorAll('#takes .take'), function (card) {
      openOneCard(card, card.dataset.id, false);
      foldCard(card, on);
    });
    paintFoldAll();
  });
  document.querySelector('.view-tools').addEventListener('click', function (event) {
    var button = event.target.closest('[data-layout]');
    if (button) { applyLayout(button.dataset.layout); }
  });

  document.querySelector('.filters').addEventListener('click', function (event) {
    var kindChip = event.target.closest('[data-takekind]');
    if (kindChip) {
      var now = (State.kinds || []).slice();
      var at = now.indexOf(kindChip.dataset.takekind);
      if (at >= 0) { now.splice(at, 1); } else { now.push(kindChip.dataset.takekind); }
      applyKinds(now);
      State.takesRaw = '';
      clearPicked();
      loadTakes();
      return;
    }
    var button = event.target.closest('[data-filter]');
    if (!button) { return; }
    // Starred is one switch: on shows the starred takes only, off shows them all.
    applyFilter(State.filter === button.dataset.filter ? 'all' : button.dataset.filter);
    State.takesRaw = '';
    clearPicked();
    loadTakes();
  });
  if ($('select-all')) {
    $('select-all').addEventListener('click', toggleSelectAll);
  }
  wireSearch();
  $('takes-more').addEventListener('click', function () {
    State.takeLimit += 300;
    loadTakes();
  });

  $('takes').addEventListener('change', function (event) {
    var box = event.target.closest('input[data-act="pick"]');
    if (!box) { return; }
    var id = box.dataset.id;
    if (box.checked) { State.picked[id] = true; } else { delete State.picked[id]; }
    // Mark the card itself rather than repainting the list, so the box keeps focus
    // and the page does not jump.
    var card = box.closest('.take');
    if (card) { card.classList.toggle('picked', box.checked); }
    paintBulk();
  });
  if ($('bulk-restore')) { $('bulk-restore').addEventListener('click', function () { bulkRestore(); }); }
  $('bulk-delete').addEventListener('click', function () { bulkDelete(); });
  $('pick-done').addEventListener('click', function () { clearPicked(); markPickedCards(); });

  var lastTitleClick = { time: 0, id: null };
  var lastCardClick = { time: 0, id: null };
  $('takes').addEventListener('click', function (event) {
    var coverEl = event.target.closest('.cover.has-art, [data-act="cover-pic"], [data-act="cover-make"]');
    if (coverEl && (coverEl.dataset.art || State.canDraw)) {
      event.preventDefault();
      event.stopPropagation();
      var art = coverEl.dataset.art || '';   // none yet: the popup offers to make one
      var title = coverEl.dataset.title;
      showCoverPopup(coverEl, art, title, true);
      return;
    }

    var titleEl = event.target.closest('.take-title');
    if (titleEl && !titleEl.querySelector('input')) {
      var id = titleEl.dataset.id || (titleEl.closest('.take') && titleEl.closest('.take').dataset.id);
      var now = Date.now();
      if (id && (event.detail >= 2 || (lastTitleClick.id === id && now - lastTitleClick.time < 500))) {
        event.preventDefault();
        event.stopPropagation();
        lastTitleClick = { time: 0, id: null };
        startRenameTake(titleEl, id);
        return;
      }
      lastTitleClick = { time: now, id: id };
    }

    // Clicking anywhere on the card, except on a control inside it, makes that
    // take the one the left column describes.
    if (event.target.closest('button, a, input, select, textarea, label, .take-title-input')) { return; }
    var card = event.target.closest('.take');
    if (!card || !card.dataset.id) { return; }
    var take = takeById(card.dataset.id);
    if (!take) { return; }
    selectTake(take);

    // Double-click on card body away from controls opens take editor
    var nowClick = Date.now();
    if (event.detail >= 2 || (lastCardClick.id === card.dataset.id && nowClick - lastCardClick.time < 450)) {
      lastCardClick = { time: 0, id: null };
      if (window.getSelection) { window.getSelection().removeAllRanges(); }
      openEditor(take.status === 'planned' ? 'score' : 'song');
      return;
    }
    lastCardClick = { time: nowClick, id: card.dataset.id };
  });

  $('takes').addEventListener('dblclick', function (event) {
    var titleEl = event.target.closest('.take-title');
    if (!titleEl) {
      // Anywhere else on a card, away from its controls, opens it in the editor, on the
      // page its sheet's main button would: the plan to review, or the song.
      if (event.target.closest('button, a, input, select, textarea, label, .take-title-input')) { return; }
      var card = event.target.closest('.take');
      var take = card && takeById(card.dataset.id);
      if (!take || typeof openEditor !== 'function' || !$('editor-modal')) { return; }
      if (window.getSelection) { window.getSelection().removeAllRanges(); }   // the word the double-click picked
      selectTake(take);
      openEditor(take.status === 'planned' ? 'score' : 'song');
      return;
    }
    var id = titleEl.dataset.id || (titleEl.closest('.take') && titleEl.closest('.take').dataset.id);
    if (id) {
      event.preventDefault();
      event.stopPropagation();
      startRenameTake(titleEl, id);
    }
  });

  $('takes').addEventListener('click', function (event) {
    var button = event.target.closest('button[data-act]');
    if (!button) { return; }
    takeAction(button).catch(function (err) {
      statusLine(t('Could not {textContent}: {message}', { textContent: button.textContent.trim().toLowerCase(), message: err.message }), 'bad');
      loadTakes();
    });
  });

  $('takes').addEventListener('mouseover', function (event) {
    var coverEl = event.target.closest('.cover.has-art, [data-act="cover-pic"], [data-act="cover-make"]');
    if (!coverEl) { return; }
    if (event.relatedTarget && coverEl.contains(event.relatedTarget)) { return; }
    // A square with no picture offers to make one, where this PC can make pictures.
    if (!coverEl.dataset.art && !State.canDraw) { return; }
    showCoverPopup(coverEl, coverEl.dataset.art || '', coverEl.dataset.title, false);
  });

  $('takes').addEventListener('mouseout', function (event) {
    var coverEl = event.target.closest('.cover.has-art, [data-act="cover-pic"], [data-act="cover-make"]');
    if (!coverEl) { return; }
    if (event.relatedTarget && coverEl.contains(event.relatedTarget)) { return; }
    scheduleCoverPopupClose();
  });

  $('takes').addEventListener('keydown', function (event) {
    if (event.key === 'Enter' || event.key === ' ') {
      var coverEl = event.target.closest('.cover.has-art, [data-act="cover-pic"], [data-act="cover-make"]');
      if (coverEl && (coverEl.dataset.art || State.canDraw)) {
        event.preventDefault();
        event.stopPropagation();
        var art = coverEl.dataset.art || '';   // none yet: the popup offers to make one
        var title = coverEl.dataset.title;
        showCoverPopup(coverEl, art, title, true);
      }
    }
  });
  // A take's action from the editor's row or a key: the card's own, by name.
  runTakeAction = function (act, id, label) {
    return takeAction({ dataset: { act: act, id: id } }).catch(function (err) {
      statusLine(t('Could not {toLowerCase}: {message}', { toLowerCase: (label || act).toLowerCase(), message: err.message }), 'bad');
      loadTakes();
    });
  };
  document.addEventListener('click', function (event) {
    var button = event.target.closest('#ed-take-tools button[data-act]');
    if (!button || button.disabled) { return; }
    button.blur();   // or space and Enter would press it again
    var id = button.dataset.id;
    if (button.dataset.act === 'inside') {
      // Its takes are shown in the list, under the take, so the window makes way for them.
      closeEditor();
      if (!(State.inside && State.inside.id === id)) { runTakeAction('inside', id, t('open the takes inside')); }
      return;
    }
    runTakeAction(button.dataset.act, id, button.getAttribute('aria-label'));
  });
  $('source-delete').addEventListener('click', deleteSource);
  if ($('source-picker-btn')) {
    $('source-picker-btn').addEventListener('click', function (event) {
      event.stopPropagation();
      toggleSourcePicker();
    });
  }
  if ($('source-picker-menu')) {
    $('source-picker-menu').addEventListener('input', function (event) {
      if (event.target.id !== 'source-filter') { return; }
      State.sourceFilter = event.target.value;
      paintSourcePickerMenu();
    });
    // Enter takes the first thing listed; Escape closes the menu.
    $('source-picker-menu').addEventListener('keydown', function (event) {
      if (event.target.id !== 'source-filter') { return; }
      if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); closeSourcePicker(); return; }
      if (event.key !== 'Enter') { return; }
      event.preventDefault();
      var first = $('source-picker-menu').querySelector('.source-picker-list .source-picker-item[data-id]:not([data-id=""]), .source-picker-list .source-picker-item[data-corpus-song]');
      if (first) { first.click(); }
    });
    $('source-picker-menu').addEventListener('click', function (event) {
      // Folding and filtering redraw the menu, which detaches what was clicked; left
      // to bubble, the outside-click check would no longer find it and close the menu.
      if (event.target.closest('#source-filter')) { event.stopPropagation(); return; }
      var fold = event.target.closest('[data-cgroup]');
      if (fold) {
        event.stopPropagation();
        var open = sourceCorporaOpen();
        var at = open.indexOf(fold.dataset.cgroup);
        if (at >= 0) { open.splice(at, 1); } else { open.push(fold.dataset.cgroup); }
        saveSourceCorporaOpen(open);
        paintSourcePickerMenu();
        return;
      }
      var fromCorpus = event.target.closest('[data-corpus-song]');
      if (fromCorpus) {
        event.stopPropagation();
        useCorpusSong(fromCorpus.dataset.corpusSong);
        return;
      }
      var delBtn = event.target.closest('[data-del]');
      if (delBtn) {
        event.stopPropagation();
        deleteSourceById(delBtn.dataset.del);
        return;
      }
      var item = event.target.closest('[data-id]');
      if (item) {
        var id = item.dataset.id;
        $('source-select').value = id;
        closeSourcePicker();
        $('source-select').dispatchEvent(new Event('change'));
        fillCorpusSongStyle(null, true);
        takeRecordingWords(id);
      }
    });
  }
  document.addEventListener('click', function (event) {
    if (!event.target.closest('#source-picker')) {
      closeSourcePicker();
    }
    if (!event.target.closest('#lora-picker')) { closeLoraPicker(); }
    if (!event.target.closest('#style-picker')) { closeStylePicker(); }
    if (!event.target.closest('#persona-picker')) { closePersonaPicker(); }
    if (!event.target.closest('#cover-popup, .cover.has-art, [data-act="cover-pic"], [data-act="cover-make"]')) {
      closeCoverPopup(true);
    }
  });
  window.addEventListener('scroll', function () {
    var pop = $('cover-popup');
    if (!pop || pop.classList.contains('hidden')) { return; }
    if (!_coverPopupPinned) {
      closeCoverPopup(false);
    } else if (_coverPopupAnchor && _coverPopupAnchor.isConnected) {
      positionCoverPopup(pop, _coverPopupAnchor);
    } else {
      closeCoverPopup(true);
    }
  }, true);
  window.addEventListener('resize', function () {
    var pop = $('cover-popup');
    if (!pop || pop.classList.contains('hidden')) { return; }
    if (_coverPopupAnchor && _coverPopupAnchor.isConnected) {
      positionCoverPopup(pop, _coverPopupAnchor);
    } else {
      closeCoverPopup(true);
    }
  });
  $('lora-picker-btn').addEventListener('click', function (event) {
    event.stopPropagation();
    if ($('lora-picker-menu').classList.contains('hidden')) { openLoraPicker(); } else { closeLoraPicker(); }
  });
  $('lora-picker-menu').addEventListener('input', function (event) {
    if (event.target.id !== 'lora-filter') { return; }
    State.loraFilter = event.target.value;
    paintLoraPicker();
  });
  $('lora-picker-menu').addEventListener('keydown', function (event) {
    if (event.target.id !== 'lora-filter') { return; }
    if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); closeLoraPicker(); return; }
    if (event.key !== 'Enter') { return; }
    event.preventDefault();
    var first = $('lora-picker-menu').querySelector('.lora-picker-list .lora-item[data-value]:not([data-value=""])');
    if (first) { first.click(); }
  });
  $('lora-picker-menu').addEventListener('click', function (event) {
    // Folding redraws the menu, which detaches the heading clicked; left to bubble, the
    // outside-click check above would no longer find it inside and close the menu.
    event.stopPropagation();
    if (event.target.closest('#lora-filter')) { return; }
    if (event.target.closest('#lora-fold-all')) {
      foldAllLoraGroups();
      paintLoraPicker();
      return;
    }
    var group = event.target.closest('.lora-group, .lora-steps-toggle');
    if (group) {
      toggleLoraGroup(group.dataset.group || 'steps:' + group.dataset.steps);
      paintLoraPicker();
      return;
    }
    var entry = event.target.closest('.lora-item');
    if (entry) {
      closeLoraPicker();
      $('style-lora').value = entry.dataset.value;
      $('style-lora').dispatchEvent(new Event('change', { bubbles: true }));
    }
  });
  $('start-fresh').addEventListener('click', startFresh);
  wireCorporaBadge(corporaBadge());
  pollCorpora();
  var openBtn = $('identities-open') || $('personas-open');
  if (openBtn) { openBtn.addEventListener('click', openIdentities); }
  var closeBtn = $('identities-close') || $('personas-close');
  if (closeBtn) { closeBtn.addEventListener('click', closeIdentities); }
  var backBtn = $('identities-back') || $('personas-back');
  if (backBtn) { backBtn.addEventListener('click', showIdentityList); }
  var bodyEl = $('identities-body') || $('personas-body');
  if (bodyEl) {
    bodyEl.addEventListener('click', function (event) {
      identityClick(event).catch(function (err) { statusLine(err.message, 'bad'); });
    });
    bodyEl.addEventListener('change', function (event) {
      identityChange(event).catch(function (err) { statusLine(err.message, 'bad'); });
    });
    bodyEl.addEventListener('input', function (event) {
      if (event.target.dataset.lyrics) { event.target.dataset.edited = '1'; }
    });
  }
  wireStructure();
  wireSongPlan();
  $('interpretation').addEventListener('change', paintInterpretation);
  $('lyrics-write').addEventListener('click', openWrite);
  $('audition').addEventListener('click', function () { playRecording(); });
  $('source-lyrics').addEventListener('click', function () {
    hearLyrics().catch(function (err) { statusLine(t('Could not start: {message}', { message: err.message }), 'bad'); });
  });
  if ($('source-expand-song')) { $('source-expand-song').addEventListener('click', openExpandModal); }
  if ($('expand-close')) { $('expand-close').addEventListener('click', closeExpandModal); }
  if ($('expand-cancel')) { $('expand-cancel').addEventListener('click', closeExpandModal); }
  if ($('expand-go')) { $('expand-go').addEventListener('click', doExpandToSong); }
  if ($('expand-modal')) { $('expand-modal').addEventListener('click', function (event) { if (backdropClick(event, $('expand-modal'))) { closeExpandModal(); } }); }
  $('lyrics-hear-stop').addEventListener('click', function () {
    var source = currentSource();
    if (!source) { return; }
    api('/api/sources/' + source.id + '/lyrics', { method: 'DELETE' })
      .then(stopHearPoll)
      .catch(function () { stopHearPoll(); });
  });
  $('write-close').addEventListener('click', closeWrite);
  $('write-go').addEventListener('click', doWrite);
  if ($('write-feel')) {
    $('write-feel').addEventListener('change', function () {
      try { localStorage.setItem(FEEL_KEY, $('write-feel').value); } catch (err) { /* private mode */ }
      paintWriteFeel();
    });
  }
  $('write-stop').addEventListener('click', stopWrite);
  if ($('lyrics-write-stop-btn')) { $('lyrics-write-stop-btn').addEventListener('click', stopWrite); }
  $('write-modal').addEventListener('click', function (event) { if (backdropClick(event, $('write-modal'))) { closeWrite(); } });
  $('lora-steps').addEventListener('click', openLoraSteps);
  $('steps-close').addEventListener('click', closeLoraSteps);
  $('steps-go').addEventListener('click', runLoraSteps);
  $('steps-list').addEventListener('change', paintStepsEstimate);
  $('steps-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('steps-modal'))) { closeLoraSteps(); }
  });
  // Guarded: the page is read once when the app starts and the script on every load,
  // so a new script can meet an old page until the app restarts.  Missing parts of the
  // page must not stop the rest of it being wired.
  if ($('train-modal')) {
    $('train-close').addEventListener('click', closeTrain);
    $('train-go').addEventListener('click', runTrain);
    $('train-modal').addEventListener('click', function (event) {
      if (backdropClick(event, $('train-modal'))) { closeTrain(); }
    });
  }
  $('variations-close').addEventListener('click', closeVariations);
  $('variations-go').addEventListener('click', doVariations);
  $('variations-list').addEventListener('change', paintVariationsEstimate);
  $('variations-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('variations-modal'))) { closeVariations(); }
  });
  if ($('source-tracks')) {
    $('source-tracks').addEventListener('click', openTracksModal);
  }
  if ($('tracks-close')) {
    $('tracks-close').addEventListener('click', closeTracksModal);
  }
  if ($('tracks-modal')) {
    $('tracks-modal').addEventListener('click', function (event) {
      if (backdropClick(event, $('tracks-modal'))) { closeTracksModal(); }
    });
  }
  wireCompare();
  if ($('tries-modal')) {
    $('tries-close').addEventListener('click', closeTries);
    $('tries-go').addEventListener('click', doTries);
    $('tries-modal').addEventListener('input', paintTries);
    $('tries-modal').addEventListener('change', paintTries);
    $('tries-modal').addEventListener('click', function (event) {
      if (backdropClick(event, $('tries-modal'))) { closeTries(); }
    });
  }
  $('space').addEventListener('change', function () { showSpace($('space').value); });
  wireSpaceMenu();
  $('space-new').addEventListener('click', newSpace);
  $('space-rename').addEventListener('click', renameSpace);
  $('space-delete').addEventListener('click', deleteSpace);
  if ($('trash-empty')) { $('trash-empty').addEventListener('click', emptyTrash); }
  $('move-close').addEventListener('click', closeMoveModal);
  $('move-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('move-modal'))) { closeMoveModal(); }
  });
  $('move-list').addEventListener('click', function (event) {
    var button = event.target.closest('button[data-space]');
    if (!button) { return; }
    moveTake(button.dataset.space).catch(function (err) { $('move-status').textContent = err.message; $('move-status').className = 'status bad'; });
  });
  async function createAndMove() {
    var name = $('move-name').value.trim();
    if (!name) { $('move-name').focus(); return; }
    try {
      var space = await api('/api/spaces', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name })
      });
      State.spaces.push(space);
      await moveTake(space.id);
    } catch (err) {
      $('move-status').textContent = err.message;
      $('move-status').className = 'status bad';
    }
  }
  $('move-create').addEventListener('click', createAndMove);
  $('move-name').addEventListener('keydown', function (event) { if (event.key === 'Enter') { createAndMove(); } });
  $('draft-restore').addEventListener('click', restoreDraft);
  $('draft-dismiss').addEventListener('click', dismissDraft);

  async function takeAction(button) {
    var id = button.dataset.id;
    var act = button.dataset.act;
    if (act === 'cancel') {
      await api('/api/takes/' + id + '/cancel', { method: 'POST' });
      loadTakes();
    }
    if (act === 'play') {
      selectTake(takeById(id));
      togglePlay(id);
    }
    if (act === 'star') {
      var take = State.takes.filter(function (t) { return t.id === id; })[0];
      await api('/api/takes/' + id + '/favourite?value=' + (take && take.favourite ? 'false' : 'true'), { method: 'POST' });
      loadTakes();
      if (State.activeView === 'playlists' && State.activePlaylistId === 'liked') {
        loadActivePlaylist();
      }
    }
    if (act === 'playlist') {
      openPlaylistPicker(id);
    }
    if (act === 'restore') {
      var restored = await api('/api/takes/' + id + '/restore', { method: 'POST' });
      delete State.picked[id];
      loadSpaces();
      loadTakes();
      statusLine(t('Restored to {name}.', { name: restored.name }), 'good');
    }
    if (act === 'del') {
      var doomed = takeById(id), holding = doomed ? heldBy(doomed) : 0;
      var inTrash = doomed && doomed.space_id === 'trash';
      if (await confirmModal({
        title: inTrash ? t('Delete permanently') : t('Move to Trash'),
        message: inTrash
          ? (holding
            ? tn(holding, 'Delete this take and its audio permanently, along with the {n} take inside it?\n\nTakes made from it with Variations, Try more or Checkpoints are kept inside it and go with it. This cannot be undone.', 'Delete this take and its audio permanently, along with the {n} takes inside it?\n\nTakes made from it with Variations, Try more or Checkpoints are kept inside it and go with it. This cannot be undone.')
            : t('Delete this take and its audio permanently? Its files will be removed from disk. This cannot be undone.'))
          : (holding
            ? tn(holding, 'Move this take and the {n} take inside it to Trash?\n\nYou can restore them from the Trash space or delete them permanently later.', 'Move this take and the {n} takes inside it to Trash?\n\nYou can restore them from the Trash space or delete them permanently later.')
            : t('Move this take to Trash? You can restore it from the Trash space or delete it permanently later.')),
        confirmText: inTrash
          ? (holding ? t('Delete all {value}', { value: holding + 1 }) : t('Delete permanently'))
          : (holding ? t('Move all {value} to Trash', { value: holding + 1 }) : t('Move to Trash')),
        danger: true
      })) {
        releaseAudioIf([id]);
        await api('/api/takes/' + id, { method: 'DELETE' });
        delete State.picked[id];
        loadSpaces();
        loadTakes();
        if (!inTrash) { statusLine(t('Moved to Trash.'), 'good'); }
      }
    }
    if (act === 'inside') {
      // A take that holds nothing has no button; this is for one whose last take went while the page was open.
      var holder = takeById(id);
      if (!(State.inside && State.inside.id === id) && !(holder && heldBy(holder))) { return; }
      await toggleInside(id);
      return;
    }
    if (act === 'promote') {
      var leaving = takeById(id);
      await api('/api/takes/' + id + '/promote', { method: 'POST' });
      delete State.picked[id];
      statusLine(t('{value} is a take of its own now, in this space’s list.', { value: leaving ? '\u201c' + leaving.title + '\u201d' : t('The take') }), 'good');
      State.takesRaw = '';
      // What it could not do inside another it can do now: the editor's Checkpoints button says so.
      loadTakes().then(function () { if (State.formTake && State.formTake.id === id) { State.formTake.parent_id = null; } paintStepsButton(); });
      return;
    }
    if (act === 'open') {
      var opened = takeById(id);
      if (!opened) { return; }
      selectTake(opened);
      statusLine(t('Showing the score for {title}.', { title: opened.title }), 'good');
      if ($('editor-modal')) { openEditor('score'); } else { $('score-box').scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    }
    if (act === 'save') {
      var saveTake = takeById(id);
      if (saveTake) {
        selectTake(saveTake);
        openSaveModal(saveTake);
      }
    }
    if (act === 'stems-open' || act === 'unfold') {
      openOneCard(button.closest('.take'), id, !UNFOLDED[id]);
      return;
    }
    if (act === 'stems') {
      var stemTake = takeById(id);
      if (stemTake) {
        selectTake(stemTake);
        openStemsModal({ kind: 'take', id: stemTake.id, title: stemTake.title });
      }
    }
    if (act === 'stem-play') {
      playStem(button.dataset.set, button.dataset.file);
    }
    if (act === 'stem-del') {
      await api('/api/stem-sets/' + button.dataset.set, { method: 'DELETE' });
      loadTakes();
    }
    if (act === 'dismiss-note') {
      var noted = takeById(id);
      if (noted) { noted.note_dismissed = 1; paintTakes(); }
      try {
        await api('/api/takes/' + id + '/note/dismiss', { method: 'POST' });
      } catch (err) {
        statusLine(t('Could not dismiss the note: {message}', { message: err.message }), 'bad');
      }
      loadTakes();
      return;
    }
    if (act === 'dismiss-weak') {
      var heard = takeById(id);
      if (heard) { heard.weak_dismissed = 1; paintTakes(); }
      try {
        await api('/api/takes/' + id + '/weak/dismiss', { method: 'POST' });
      } catch (err) {
        statusLine(t('Could not dismiss the note: {message}', { message: err.message }), 'bad');
      }
      loadTakes();
      return;
    }
    if (act === 'normalise' || act === 'unnormalise') {
      var undo = act === 'unnormalise';
      if (State.normalising[id]) { return; }
      State.normalising[id] = true;
      // The player streams the take a piece at a time and keeps it open, and Windows
      // will not replace a file that is open.  Let go of it first.
      if (State.loadedId === id) {
        var player = $('audio');
        player.pause();
        player.removeAttribute('src');
        player.load();
        State.loadedId = null;
      }
      paintTakes();
      statusLine(undo ? t('Undoing the normalise…') : t('Normalising…'));
      try {
        await api('/api/takes/' + id + '/normalise' + (undo ? '?undo=true' : ''), { method: 'POST' });
        // The same take loaded in the player would carry on with the old file.
        if (State.loadedId === id) { State.loadedId = null; }
        statusLine(undo ? t('Back to the level it was rendered at.') : t('Normalised.'), 'good');
      } catch (err) {
        statusLine((undo ? t('Could not undo the normalise:') + ' ' : t('Could not normalise the take:') + ' ') + err.message, 'bad');
      }
      delete State.normalising[id];
      await loadTakes();
      paintTakes();   // an unchanged list is not redrawn, and the card must drop Normalising
      return;
    }
    if (act === 'render') {
      var planned = takeById(id);
      // An instrumental whose plan holds a vocal line: say so before the render
      // is paid for, and let the choice be made with the facts in hand.
      if (planned && planned.kind === 'instrumental' && planned.status === 'planned' && planned.error) {
        openSungWarning(planned);
        return;
      }
      selectTake(takeById(id));
      var payload = {
        interpretation: $('interpretation').value,
        realaudio: $('realaudio').checked, normalise: normaliseWanted(),
        style_lora: $('style-lora') ? $('style-lora').value : '',
        style_lora_model: $('style-lora-model') && !$('style-lora-model').disabled ? parseFloat($('style-lora-model').value) : 0,
        style_lora_clip: $('style-lora-clip') && !$('style-lora-clip').disabled ? parseFloat($('style-lora-clip').value) : 0
      };
      if ($('seed-fixed').checked && !isNaN(parseInt($('seed').value, 10))) {
        payload.seed = parseInt($('seed').value, 10);
      }
      await api('/api/takes/' + id + '/render', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      loadTakes();
    }
    if (act === 'clear') {
      try {
        var cleared = await api('/api/takes/' + id + '/clear', { method: 'POST' });
        statusLine(t('Cleared. The take is back to {value}', { value: cleared.status === 'done' ? t('its audio.') : t('its score.') }), 'good');
      } catch (err) {
        statusLine(err.message, 'bad');
      }
      loadTakes();
    }
    if (act === 'jam') {
      var jamTake = takeById(id);
      if (jamTake && window.Jam) { window.Jam.openFromTake(jamTake); }
      return;
    }
    if (act === 'details' || act === 'mastering') {
      if (act === 'mastering') {
        var targetTake = takeById(id);
        if (targetTake && window.Rack) {
          hearForRack(targetTake);
          selectTake(targetTake);
          window.Rack.openForTake(targetTake);
          return;
        }
      }
      openDetails(takeById(id));
      return;
    }
    if (act === 'replan') {
      selectTake(takeById(id));
      await api('/api/takes/' + id + '/replan', { method: 'POST' });
      awaitNewPlan(id);
      statusLine(t('Writing a new plan for the same words…'));
      loadTakes();
    }
    if (act === 'revoice') {
      var voiced = takeById(id);
      // One click on a small button would otherwise start a whole render: asked first, as a delete is.
      if (!(await confirmModal({
        title: t('Sing again'),
        message: t('Render {value} again with a new seed?\n\nThe score is the same; the backing and phrasing come out new. It is made as a new take, and this one is kept.', { value: voiced && voiced.title ? '\u201c' + voiced.title + '\u201d' : t('this take') }),
        confirmText: t('Sing again')
      }))) { return; }
      await api('/api/takes/' + id + '/revoice', { method: 'POST' });
      statusLine(t('Singing {value} again with a new seed…', { value: voiced ? voiced.title : t('this take') }), 'good');
      loadTakes();
    }
    if (act === 'variations') {
      var source = takeById(id);
      if (source) { openVariations(source); }
    }
    if (act === 'tries') {
      var origin = takeById(id);
      if (origin) { openTries(origin); }
    }
    if (act === 'note') {
      var noted = takeById(id);
      if (noted) { openNoteModal(noted); }
    }
    if (act === 'move') {
      var moving = takeById(id);
      if (moving) { openMoveModal(moving); }
    }
    if (act === 'rename') {
      var targetTake = takeById(id);
      if (!targetTake) { return; }
      var newTitle = await confirmModal({
        title: t('Rename take'),
        message: t('Rename take:'),
        input: true,
        defaultValue: targetTake.title,
        confirmText: t('Rename')
      });
      if (newTitle && newTitle.trim() && newTitle.trim() !== targetTake.title) {
        try {
          var updated = await api('/api/takes/' + id + '/rename', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title: newTitle.trim() })
          });
          targetTake.title = updated.title;
          if (selectedTakeId() === id) { $('title').value = updated.title; }
          paintTakes();
        } catch (err) {
          statusLine(t('Could not rename take: {message}', { message: err.message }), 'bad');
        }
      }
    }
    if (act === 'again') {
      var previous = takeById(id);
      if (!previous) { return; }
      selectTake(previous);
      if (previous.seed != null) {
        $('seed').value = previous.seed;
      }
      $('seed-fixed').checked = true;
      var adv = $('seed') ? $('seed').closest('details') : null;
      if (adv) { adv.open = true; }
      $('seed').dispatchEvent(new Event('input', { bubbles: true }));
      $('seed').dispatchEvent(new Event('change', { bubbles: true }));
      $('seed-fixed').dispatchEvent(new Event('change', { bubbles: true }));
      saveForm();
      statusLine(t('Loaded settings and seed {seed} (fixed) from {value}.', { seed: previous.seed, value: previous.title || t('take') }), 'good');
      if ($('editor-modal')) {
        openEditor('sound');
      } else {
        var createButton = $({ song: 'create-song', instrumental: 'create-inst' }[previous.kind] || 'create-cover');
        if (createButton) { createButton.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
      }
    }
  }

  // The player's title, while it is a take's: go to the take (or back to its Jam page for a Jam pass).
  $('np-title').addEventListener('click', function () {
    var id = $('np-title').dataset.take;
    if (!id) { return; }
    if (State.loadedTake && State.loadedTake.id === id && State.loadedTake.space_id === '__jam__' &&
        window.Jam && typeof window.Jam.openPass === 'function') {
      window.Jam.openPass(id, State.loadedTake._jamSeedId || null);
      return;
    }
    openTakeInLibrary(id);
  });

  // A take's job, in the card's title or in Up next: go to the take, in whichever space it is in.
  $('job-card').addEventListener('click', function (event) {
    var link = event.target.closest('[data-take]');
    if (link && link.dataset.take) { closeJobPanel(); openTakeInLibrary(link.dataset.take); }
  });
  wireJobPill();

  $('job-queue').addEventListener('click', function (event) {
    var button = event.target.closest('.q-cancel');
    if (!button) { return; }
    button.disabled = true;
    api('/api/queue/' + encodeURIComponent(button.dataset.kind) + '/' + encodeURIComponent(button.dataset.id) + '/cancel', { method: 'POST' })
      .then(function () { loadTakes(); pollState(); })
      .catch(function (err) {
        button.disabled = false;
        statusLine(t('Could not cancel the job: {message}', { message: err.message }), 'bad');
      });
  });

  $('job-stop').addEventListener('click', function () {
    api('/api/jobs/current/cancel', { method: 'POST' }).then(function () { loadTakes(); pollState(); }).catch(function (err) {
      statusLine(t('Could not stop the job: {message}', { message: err.message }), 'bad');
    });
  });

  wireWave();
  wireTransport();
  if (window.Rack) { window.Rack.init(); }
  paintVocals();
  loadVocalIdentities();

  wireStyleBox();
  FORM_FIELDS.forEach(function (id) {
    $(id).addEventListener('input', function () {
      if (id === 'style') { $('style').dataset.touched = '1'; }
      saveForm();
    });
    $(id).addEventListener('change', saveForm);
  });
  $('mode').addEventListener('change', function () { paintNoScore(); setScoreActions(); });
  $('auto-render').addEventListener('change', saveForm);
  $('seed-fixed').addEventListener('change', saveForm);
  $('realaudio').addEventListener('change', saveForm);
  if ($('normalise')) { $('normalise').addEventListener('change', saveForm); }
  $('style-lora-field').addEventListener('click', function (event) {
    if (event.target.closest('#lora-reload')) { reloadLoras(); }
    if (event.target.closest('#lora-use-saved')) {
      wakeStyleLoraStrengths();
      paintStyleLoraStrengths();
      saveForm();
    }
  });
  $('style-lora').addEventListener('change', function () {
    var item = loraChosen();
    applyLoraTrigger(item && item.trigger);
    fillCorpusSongStyle();
    wakeStyleLoraStrengths();
    paintStyleLoraStrengths();
    saveForm();
  });
  ['style-lora-model', 'style-lora-clip'].forEach(function (id) {
    $(id).addEventListener('input', function () {
      paintStrengthValue(id, !$(id).disabled, true);
      saveForm();
      paintStyleLoraNote();
    });
    // The number beside the slider, so an exact strength can be typed rather than
    // hunted for with the mouse.
    var box = $(id + '-value');
    if (box) {
      box.addEventListener('change', function () { setStrength(id, box.value); });
      box.addEventListener('keydown', function (event) {
        if (event.key === 'Enter') { setStrength(id, box.value); box.blur(); }
      });
    }
  });
  $('lyrics').addEventListener('input', function () {
    State.formEdited = true;
    refreshTitleHint();
  });
  $('title').addEventListener('input', function () {
    State.formEdited = true;
    scheduleTitleAutoSave();
  });
  $('title').addEventListener('blur', function () {
    saveTitleIfDirty();
  });
  $('title').addEventListener('keydown', function (event) {
    if (event.key === 'Enter') {
      event.preventDefault();
      saveTitleIfDirty();
      $('title').blur();
    }
  });
  $('style').addEventListener('input', function () { State.formEdited = true; });
  $('abc').addEventListener('input', function () {
    if (State.mode === 'inst') { paintInstSource(); }
    if (State.mode === 'cover') { paintStructure(); }
    saveWorkingScore();
    pushScoreHistory($('abc').value);
    paintScoreDirty();
  });

  $('brand').addEventListener('click', function (event) {
    event.stopPropagation();
    toggleBrandMenu();
  });
  var menuIdentities = $('menu-identities');
  if (menuIdentities) {
    menuIdentities.addEventListener('click', function (event) {
      event.stopPropagation();
      openIdentities();
    });
  }
  wireAbout();
  wireHotkeys();
  wireDetails();
  var menuSettings = $('menu-settings');
  if (menuSettings) {
    menuSettings.addEventListener('click', function (event) {
      event.stopPropagation();
      openSettings();
    });
  }
  document.addEventListener('click', function (event) {
    if (!event.target.closest('.brand-wrap')) {
      closeBrandMenu();
    }
  });
  $('settings-close').addEventListener('click', closeSettings);
  wireStorage();
  $('settings-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('settings-modal'))) { closeSettings(); }
  });
  $('settings-list').addEventListener('change', function (event) {
    if (event.target && event.target.id === 'select-llm-model') {
      var val = event.target.value;
      if (val) {
        var inp = $('input-llm-model');
        if (inp) {
          inp.value = val;
          saveSetting(inp);
        }
      }
      return;
    }
    if (event.target.dataset && event.target.dataset.key) { saveSetting(event.target); }
  });
  $('settings-list').addEventListener('click', async function (event) {
    if (event.target && event.target.id === 'btn-resume-external-llm') {
      event.preventDefault();
      handleLLMSessionAction('resume_external');
      return;
    }
    if (window.CustomThemes && window.CustomThemes.handleSettingsClick(event)) {
      event.preventDefault();
      return;
    }
    if (event.target && event.target.id === 'btn-test-llm') {
      event.preventDefault();
      testLLMConnection();
      return;
    }
    if (event.target && event.target.id === 'btn-fetch-models') {
      event.preventDefault();
      fetchLLMModels(false);
      return;
    }
    if (event.target && event.target.dataset && event.target.dataset.remove) {
      event.preventDefault();
      if (!await confirmModal({
        title: t('Remove API key'),
        message: t('Remove the saved key?'),
        confirmText: t('Remove'),
        danger: true
      })) { return; }
      var removeKey = event.target.dataset.remove;
      api('/api/settings', {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ key: removeKey, value: '' })
      }).then(function (data) {
        adoptSettings(data.settings);
        paintSettings();
        paintSettingRequirements();
      }).catch(function (err) {
        var mark = $('settings-list').querySelector('[data-saved="' + removeKey + '"]');
        if (mark) { mark.textContent = err.message; mark.style.color = 'var(--bad)'; }
      });
      return;
    }
    if (event.target && event.target.classList.contains('btn-toggle-mask')) {
      event.preventDefault();
      var wrap = event.target.closest('.api-key-control');
      if (wrap) {
        var inp = wrap.querySelector('input');
        if (inp) {
          var isMasked = inp.classList.toggle('setting-masked-input');
          event.target.textContent = isMasked ? t('Show') : t('Hide');
        }
      }
      return;
    }
  });
  $('settings-list').addEventListener('input', function (event) { fitSettingBox(event.target); });
  // A group opened, or the window shown: its boxes are measured now they can be seen.
  $('settings-list').addEventListener('toggle', function (event) { fitSettingBoxes(event.target); }, true);
  $('settings-list').addEventListener('blur', function (event) {
    if (event.target.dataset && event.target.dataset.key && event.target.tagName === 'INPUT') { saveSetting(event.target); }
  }, true);
  $('lora-install').addEventListener('click', function () { $('lora-install-file').click(); });
  $('lora-delete').addEventListener('click', deleteLora);
  $('lora-strengths').addEventListener('click', saveLoraStrengths);
  $('lora-install-file').addEventListener('change', installSharedLora);
  var btnTestLLM = $('btn-test-llm');
  if (btnTestLLM) { btnTestLLM.addEventListener('click', testLLMConnection); }
  $('save-close').addEventListener('click', closeSaveModal);
  $('save-run').addEventListener('click', runSave);
  $('save-format').addEventListener('click', function (event) {
    var b = event.target.closest('button[data-format]');
    if (b) { pickSaveFormat(b.classList.contains('active') ? null : b.dataset.format); }
  });
  if ($('save-recipe')) {
    $('save-recipe').addEventListener('click', function () {
      pickSaveRecipe(!$('save-recipe').classList.contains('active'));
    });
  }
  wireTakeImport();
  $('save-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('save-modal'))) { closeSaveModal(); }
  });
  $('stems-close').addEventListener('click', closeStemsModal);
  $('stems-run').addEventListener('click', runStems);
  $('stems-model').addEventListener('change', paintStemChoices);
  $('stems-modal').addEventListener('click', function (event) {
    if (backdropClick(event, $('stems-modal'))) { closeStemsModal(); }
  });
  $('lyrics-expand').addEventListener('click', openLyricsEditor);
  $('score-expand').addEventListener('click', function (event) {
    event.preventDefault();   // the Expand sits inside a summary, which toggles the box
    openScoreEditor();
  });
  var scoreRoll = $('score-roll');
  if (scoreRoll) {
    scoreRoll.addEventListener('click', function (event) {
      event.preventDefault();
      openScoreEditor('roll');
    });
  }
  if (window.PianoRoll) {
    window.PianoRoll.onUpdate(function (newAbc) {
      scoreStack.at = 0;
      pushScoreHistory(newAbc);
      $('score-big').value = newAbc;
      $('abc').value = newAbc;
      $('abc').dispatchEvent(new Event('input'));
      paintScoreTempo();
      paintScoreDirty();
      updateScoreCount();
      paintScoreHistory();
      scheduleScoreAutoSave();
    });
  }
  try {
    var savedView = localStorage.getItem(SCORE_VIEW_KEY);
    if (savedView) { State.scoreView = savedView; }
  } catch (err) { /* private mode */ }
  $('score-close').addEventListener('click', closeScoreEditor);
  var sf2Btn = $('score-render-sf2');
  if (sf2Btn) { sf2Btn.addEventListener('click', renderScoreSf2); }
  if ($('audio')) {
    ['play', 'pause', 'ended', 'emptied'].forEach(function (name) { $('audio').addEventListener(name, paintRollStudio); });
  }
  $('score-big').addEventListener('input', syncScoreFromBig);
  $('do-replace-big').addEventListener('click', function () {
    var find = $('find-chord-big').value.trim();
    var replace = $('replace-chord-big').value.trim();
    if (!find) { return; }
    var text = $('score-big').value;
    if (text.indexOf('"' + find + '"') === -1) { return; }
    scoreStack.at = 0;   // a replace is always its own step
    $('score-big').value = text.split('"' + find + '"').join('"' + replace + '"');
    syncScoreFromBig();
  });
  $('score-views').addEventListener('click', function (event) {
    var chip = event.target.closest('[data-view]');
    if (chip) { setScoreView(chip.dataset.view); }
  });
  paintScoreDirty();
  $('score-tempo').addEventListener('change', function () {
    var box = $('score-big');
    scoreStack.at = 0;                     // a tempo change is its own undo step
    setScoreTempo(parseInt($('score-tempo').value, 10));
    paintScoreTempo();
    if (box.value) { showPlanLength(box.value); }
  });
  $('score-undo').addEventListener('click', undoScore);
  $('score-redo').addEventListener('click', redoScore);
  var rollUndo = $('roll-undo-btn');
  var rollRedo = $('roll-redo-btn');
  if (rollUndo) { rollUndo.addEventListener('click', undoScore); }
  if (rollRedo) { rollRedo.addEventListener('click', redoScore); }
  var scoreMaxBtn = $('score-maximize');
  if (scoreMaxBtn) { scoreMaxBtn.addEventListener('click', toggleScoreMaximized); }
  var rollMaxBtn = $('roll-maximize');
  if (rollMaxBtn) { rollMaxBtn.addEventListener('click', toggleScoreMaximized); }
  loadScoreMaximized();
  paintScoreHistory();
  // The Lyrics and Score editors are for working in, so a click beside them does not
  // close them: only Done does (or Esc).
  $('lyrics-close').addEventListener('click', closeLyricsEditor);
  if ($('lyrics-modal-write')) {
    $('lyrics-modal-write').addEventListener('click', function () {
      if (!_lyricsTarget) { openWrite(); } else if (_lyricsTarget.write) { openWrite(_lyricsTarget.write); }
    });
  }
  if ($('lyrics-reset')) {
    $('lyrics-reset').addEventListener('click', function () {
      if (!_lyricsTarget || typeof _lyricsTarget.seedValue !== 'string') { return; }
      $('lyrics-big').value = _lyricsTarget.seedValue;
      syncLyricsFromBig();
      $('lyrics-big').focus();
    });
  }
  $('lyrics-big').addEventListener('input', syncLyricsFromBig);
  document.querySelector('.modal-tools').addEventListener('click', function (event) {
    var button = event.target.closest('[data-tag]');
    if (button) { insertTag(button.dataset.tag); }
  });
  if ($('confirm-modal')) {
    $('confirm-ok').addEventListener('click', function () { closeConfirmModal(true); });
    $('confirm-cancel').addEventListener('click', function () { closeConfirmModal(false); });
    if ($('confirm-close')) {
      $('confirm-close').addEventListener('click', function () { closeConfirmModal(false); });
    }
    if ($('confirm-input')) {
      $('confirm-input').addEventListener('keydown', function (event) {
        if (event.key === 'Enter') {
          event.preventDefault();
          closeConfirmModal(true);
        }
      });
    }
    $('confirm-modal').addEventListener('click', function (event) {
      if (backdropClick(event, $('confirm-modal'))) { closeConfirmModal(false); }
    });
  }
  if ($('llm-alert-modal')) {
    if ($('llm-alert-local')) {
      $('llm-alert-local').addEventListener('click', function () { handleLLMSessionAction('local_session'); });
    }
    if ($('llm-alert-keep')) {
      $('llm-alert-keep').addEventListener('click', function () { handleLLMSessionAction('dismiss'); });
    }
    if ($('llm-alert-close')) {
      $('llm-alert-close').addEventListener('click', function () { handleLLMSessionAction('dismiss'); });
    }
    $('llm-alert-modal').addEventListener('click', function (event) {
      if (backdropClick(event, $('llm-alert-modal'))) { handleLLMSessionAction('dismiss'); }
    });
  }
  if ($('llm-session-pill')) {
    $('llm-session-pill').addEventListener('click', async function () {
      var resume = await confirmModal({
        title: t('Using Local LLMs for This Session'),
        message: t('Yeufonic switched to local LLMs for this session after an external LLM error. Your saved External LLM settings are unchanged.\n\nIf you have resolved the external LLM issue (for example, increased your spending cap), would you like to resume using the external LLM now?'),
        confirmText: t('Resume External LLM'),
        cancelText: t('Stay on Local')
      });
      if (resume) {
        handleLLMSessionAction('resume_external');
      }
    });
  }
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && $('llm-alert-modal') && !$('llm-alert-modal').classList.contains('hidden')) { handleLLMSessionAction('dismiss'); return; }
    if (event.key === 'Escape' && $('confirm-modal') && !$('confirm-modal').classList.contains('hidden')) { closeConfirmModal(false); return; }
    if (event.key === 'Tab' && $('confirm-modal') && !$('confirm-modal').classList.contains('hidden')) {
      var focusable = $('confirm-modal').querySelectorAll('button:not([disabled]), input:not([disabled]):not(.hidden)');
      if (focusable.length) {
        var first = focusable[0];
        var last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
          return;
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
          return;
        }
      }
    }
    if (event.key === 'Escape' && $('picstyle-modal')) {
      event.preventDefault();
      if (typeof $('picstyle-modal')._cancel === 'function') { $('picstyle-modal')._cancel(); } else { $('picstyle-modal').remove(); }
      return;
    }
    if (event.key === 'Escape' && $('vis-picture-menu') && window.Visualizer && typeof window.Visualizer.closePictureMenu === 'function') {
      event.preventDefault();
      window.Visualizer.closePictureMenu();
      return;
    }
    if (event.key === 'Escape' && window.Visualizer && window.Visualizer.isOpen) { window.Visualizer.toggle(false); return; }
    if (event.key === 'Escape' && $('playlist-picker-modal') && !$('playlist-picker-modal').classList.contains('hidden')) { closePlaylistPicker(); return; }
    if (event.key === 'Escape' && $('playlist-edit-modal') && !$('playlist-edit-modal').classList.contains('hidden')) { closePlaylistEditModal(); return; }
    if (event.key === 'Escape' && $('cover-popup') && !$('cover-popup').classList.contains('hidden')) { closeCoverPopup(true); return; }
    if (event.key === 'Escape' && $('source-picker-menu') && !$('source-picker-menu').classList.contains('hidden')) { closeSourcePicker(); return; }
    if (event.key === 'Escape' && $('lora-picker-menu') && !$('lora-picker-menu').classList.contains('hidden')) { closeLoraPicker(); return; }
    if (event.key === 'Escape' && $('style-picker-menu') && !$('style-picker-menu').classList.contains('hidden')) { closeStylePicker(); return; }
    if (event.key === 'Escape' && $('persona-picker-menu') && !$('persona-picker-menu').classList.contains('hidden')) { closePersonaPicker(); return; }
    if (event.key === 'Escape' && $('brand-menu') && !$('brand-menu').classList.contains('hidden')) { closeBrandMenu(); return; }
    if (event.key === 'Escape' && $('details-modal') && !$('details-modal').classList.contains('hidden')) { closeDetails(); return; }
    if (event.key === 'Escape' && $('about-modal') && !$('about-modal').classList.contains('hidden')) { closeAbout(); return; }
    if (event.key === 'Escape' && $('hotkeys-modal') && !$('hotkeys-modal').classList.contains('hidden')) { closeHotkeys(); return; }
    if (event.key === 'Escape' && !$('sung-modal').classList.contains('hidden')) { closeSungWarning(); return; }
    if (event.key === 'Escape' && !$('move-modal').classList.contains('hidden')) { closeMoveModal(); return; }
    var idModal = $('identities-modal') || $('personas-modal');
    if (event.key === 'Escape' && $('train-modal') && !$('train-modal').classList.contains('hidden')) { closeTrain(); return; }
    if (event.key === 'Escape' && idModal && !idModal.classList.contains('hidden')) { closeIdentities(); return; }
    if (event.key === 'Escape' && !$('write-modal').classList.contains('hidden')) { closeWrite(); return; }
    if (event.key === 'Escape' && !$('variations-modal').classList.contains('hidden')) { closeVariations(); return; }
    if (event.key === 'Escape' && $('tries-modal') && !$('tries-modal').classList.contains('hidden')) { closeTries(); return; }
    if (event.key === 'Escape' && !$('steps-modal').classList.contains('hidden')) { closeLoraSteps(); return; }
    if (event.key === 'Escape' && !$('lyrics-modal').classList.contains('hidden')) { closeLyricsEditor(); return; }
    if (event.key === 'Escape' && !$('stems-modal').classList.contains('hidden')) { closeStemsModal(); return; }
    if (event.key === 'Escape' && !$('save-modal').classList.contains('hidden')) { closeSaveModal(); return; }
    if (event.key === 'Escape' && $('storage-modal') && !$('storage-modal').classList.contains('hidden')) { closeStorage(); return; }
    if (event.key === 'Escape' && window.CustomThemes && window.CustomThemes.isOpen()) { window.CustomThemes.closeBuilder(); return; }
    if (event.key === 'Escape' && !$('settings-modal').classList.contains('hidden')) { closeSettings(); return; }
    if (event.key === 'Escape' && !$('score-modal').classList.contains('hidden')) {
      if (scoreView() === 'roll' && window.PianoRoll && window.PianoRoll.hasSelection && window.PianoRoll.hasSelection()) {
        event.preventDefault();
        window.PianoRoll.clearSelection();
        return;
      }
      closeScoreEditor();
      return;
    }
    if (event.key === 'Escape' && $('advanced-take-modal') && !$('advanced-take-modal').classList.contains('hidden')) { closeAdvancedModal(); return; }
    if (event.key === 'Escape' && window.Jam && window.Jam.isOpen()) {
      if (event.rackClosed) { return; }
      if (window.Rack && window.Rack.isOpen) { window.Rack.toggle(false); return; }
      window.Jam.close();
      return;
    }
    if (event.key === 'Escape' && typeof editorOpen === 'function' && editorOpen()) {
      // A rack standing over the window is what Escape closes, whichever of the two listeners hears it first.
      if (event.rackClosed) { return; }
      if (Editor.rackUp && window.Rack && window.Rack.isOpen) { window.Rack.toggle(false); return; }
      closeEditor();
      return;
    }
    if (event.key === 'Escape') {
      event.preventDefault();
      return;
    }

    if (window.Jam && window.Jam.isOpen() &&
        !(window.Visualizer && window.Visualizer.isOpen) &&
        document.querySelectorAll('.modal:not(.hidden)').length === 1) {
      if (window.Jam.handleKey(event)) { event.preventDefault(); return; }
    }
    if (compareOpen()) { if (compareKey(event)) { event.preventDefault(); } return; }

    // Undo and redo of the score, from either box or score editor modal.
    var focus = document.activeElement;
    var inScoreModal = $('score-modal') && !$('score-modal').classList.contains('hidden');
    var inScore = focus === $('abc') || focus === $('score-big') || inScoreModal;
    if (inScore && (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'z') {
      event.preventDefault();
      if (event.shiftKey) { redoScore(); } else { undoScore(); }
      return;
    }
    if (inScore && (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'y') {
      event.preventDefault();
      redoScore();
      return;
    }
    if (inScore && (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 's') {
      event.preventDefault();
      saveScore(false);
      return;
    }

    if (inScoreModal && scoreView() === 'roll') {
      var rollTag = (focus && focus.tagName) || '';
      if (rollTag !== 'INPUT' && rollTag !== 'TEXTAREA' && rollTag !== 'SELECT') {
        if (event.code === 'Space') {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.togglePlay(); }
          return;
        }
        if (event.key === 'ArrowLeft') {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.stepPrev(); }
          return;
        }
        if (event.key === 'ArrowRight') {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.stepNext(); }
          return;
        }
        if (event.key === 'Home') {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.rewindToStart(); }
          return;
        }
        if (event.key === 'Delete' || event.key === 'Backspace') {
          if (window.PianoRoll && (window.PianoRoll.hasSelection ? window.PianoRoll.hasSelection() : window.PianoRoll.selectedNoteId)) {
            event.preventDefault();
            window.PianoRoll.deleteSelectedNotes();
            return;
          }
        }
        if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'a') {
          event.preventDefault();
          if (window.PianoRoll) {
            if (event.shiftKey) {
              window.PianoRoll.selectRightOfPlayhead();
            } else {
              window.PianoRoll.selectAll();
            }
          }
          return;
        }
        if (event.altKey && event.key.toLowerCase() === 'a') {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.selectRightOfPlayhead(); }
          return;
        }
        if (event.key.toLowerCase() === 'l' && !event.ctrlKey && !event.metaKey && !event.altKey) {
          if (window.PianoRoll && (window.PianoRoll.hasSelection ? window.PianoRoll.hasSelection() : window.PianoRoll.selectedNoteId)) {
            event.preventDefault();
            window.PianoRoll.editSelectedNoteLyric();
            return;
          }
        }
        if (event.key.toLowerCase() === 'v' && !event.ctrlKey && !event.metaKey && !event.altKey) {
          event.preventDefault();
          if (window.PianoRoll && window.PianoRoll.toggleVoice) {
            window.PianoRoll.toggleVoice();
          }
          return;
        }
        if ((event.key.toLowerCase() === 'c' || event.key.toLowerCase() === 'm') && !event.ctrlKey && !event.metaKey && !event.altKey) {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.toggleMetronome(); }
          return;
        }
        if (event.key.toLowerCase() === 'h' && !event.ctrlKey && !event.metaKey && !event.altKey) {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.toggleChords(); }
          return;
        }
        if (event.key === '+' || event.key === '=' || event.code === 'NumpadAdd' || (event.code === 'Equal' && !event.altKey)) {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.zoomIn(); }
          return;
        }
        if (event.key === '-' || event.key === '_' || event.code === 'NumpadSubtract' || (event.code === 'Minus' && !event.altKey)) {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.zoomOut(); }
          return;
        }
        if (event.key.toLowerCase() === 'f' && event.shiftKey && !event.ctrlKey && !event.metaKey && !event.altKey) {
          event.preventDefault();
          if (window.PianoRoll && window.PianoRoll.toggleFollow) { window.PianoRoll.toggleFollow(); }
          return;
        }
        if (event.key === '0' && !event.shiftKey && !event.ctrlKey && !event.metaKey && !event.altKey) {
          event.preventDefault();
          if (window.PianoRoll) { window.PianoRoll.scrollToNotes(); }
          return;
        }
      }
    }

    // Playback shortcuts, but never while typing, and never through a window
    // that is open in front: space belongs to whatever the eye is on.
    var tag = (focus && focus.tagName) || '';
    var aimed = (event.target && event.target.tagName) || '';
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || /^(INPUT|TEXTAREA|SELECT)$/.test(aimed) ||
        (event.target && event.target.isContentEditable)) { return; }
    if ($('picstyle-modal')) { return; }
    if ((event.key === 'f' || event.key === 'F') &&
        !event.ctrlKey && !event.metaKey && !event.altKey && !event.repeat) {
      event.preventDefault();
      toggleFullscreen();
      return;
    }
    if ((event.key === '?' || (event.key === '/' && event.shiftKey) || (event.code === 'Slash' && event.shiftKey)) &&
        !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault();
      toggleHotkeys();
      return;
    }
    // L is the logs and Shift+L the visualizer's lyrics, whatever is showing: one key, one meaning.
    if ((event.key === 'l' || event.key === 'L') &&
        !event.ctrlKey && !event.metaKey && !event.altKey && !event.repeat) {
      event.preventDefault();
      if (event.shiftKey) {
        if (window.Visualizer && window.Visualizer.isOpen) { window.Visualizer.toggleLyrics(); }
        return;
      }
      if (LogsState.open) { closeLogsModal(); } else { showLogs(); }
      return;
    }
    // B, in a visualizer scene over the take's picture: the next thing to move behind it.
    if ((event.key === 'b' || event.key === 'B') && !event.ctrlKey && !event.metaKey && !event.altKey && !event.repeat &&
        window.Visualizer && window.Visualizer.isOpen && typeof window.Visualizer.cycleArtMotion === 'function' &&
        window.Visualizer.cycleArtMotion()) {
      event.preventDefault();
      return;
    }
    // V is the visualizer, playing or not; Shift+V is Variations, with the take keys below.
    if ((event.key === 'v' || event.key === 'V') && !event.shiftKey &&
        !event.ctrlKey && !event.metaKey && !event.altKey && !event.repeat) {
      event.preventDefault();
      if (window.Visualizer) { window.Visualizer.toggle(); }
      return;
    }
    // The editor window, alone (or with the mastering rack over it), shares the persistent bottom player's keys:
    // typing is already left alone above.  Any other window in front keeps them, and the letter keys are the main page's only.
    var rackOverEditor = Editor.rackUp && editorOpen() && document.querySelectorAll('.modal:not(.hidden)').length === 1;
    var inEditor = editorOpen() && document.querySelectorAll('.modal:not(.hidden)').length === 1;
    if (!inEditor && document.querySelector('.modal:not(.hidden)')) { return; }
    if (event.code === 'Space') {
      event.preventDefault();
      // The button last pressed is let go of: left with the focus, space would press it again as well,
      // which for the window's Mastering button shut the rack.
      if (tag === 'BUTTON') { focus.blur(); }
      $('btn-play').click();
    }
    // Shift and an arrow: the previous or next take, through the playlist in the Playlists view, else the list.
    else if (event.shiftKey && event.key === 'ArrowLeft' && !inEditor) { event.preventDefault(); stepTake(-1); }
    else if (event.shiftKey && event.key === 'ArrowRight' && !inEditor) { event.preventDefault(); stepTake(1); }
    else if (event.key === 'ArrowLeft') { nudge(-5); }
    else if (event.key === 'ArrowRight') { nudge(5); }
    else if (!inEditor && takeKey(event)) { event.preventDefault(); }
    else if (event.key === 'ArrowUp') { event.preventDefault(); $('volume').value = Math.min(100, Number($('volume').value) + 5); $('volume').dispatchEvent(new Event('input')); }
    else if (event.key === 'ArrowDown') { event.preventDefault(); $('volume').value = Math.max(0, Number($('volume').value) - 5); $('volume').dispatchEvent(new Event('input')); }
  });
}

wire();
loadLayout();
loadWidth();
loadSpaceChoice();
loadForm();
paintHarmony();
loadWorkingScore();
setScoreActions();
refreshTitleHint();
setMode(savedMode());
pollState();
loadSources();
loadSavedStyles();
loadSpaces().catch(function () { /* the takes poll retries */ });
loadTakes();

/* Polls never overlap, and stop while the tab is hidden. */
function every(ms, fn) {
  var running = false;
  setInterval(function () {
    if (running || document.hidden) { return; }
    running = true;
    Promise.resolve().then(fn).catch(function () { /* the next tick retries */ })
      .then(function () { running = false; });
  }, ms);
}
every(2000, pollState);
// Every 3 seconds while something is running, so progress on the cards moves;
// every 6 when idle.
every(3000, function () {
  var visWaitingArt = Boolean(window.Visualizer && window.Visualizer.currentTake && !window.Visualizer.currentTake.art);
  var working = State.busy || visWaitingArt || State.takes.some(function (take) {
    return take.status === 'queued' || take.status === 'running' || take.children_pending ||
      (take.stem_sets || []).some(function (set) { return set.status === 'queued' || set.status === 'running'; });
  });
  if (!working && Date.now() - State.takesAt < 6000) { return; }
  return loadTakes();
});
document.addEventListener('visibilitychange', function () {
  if (!document.hidden) { pollState(); loadTakes(); }
});

/* ============================================================ the take sheet
   The left panel shows the take the form describes, read-only: how it was made, in
   short. Making and changing takes happens in the editor window below. */

function sheetTake() {
  return takeById(selectedTakeId()) || takeById(awaitingPlanId()) || null;
}

function sheetAgo(when) {
  var gone = Date.now() / 1000 - when;
  if (gone < 3600) { return t('{Math} min ago', { Math: Math.max(1, Math.round(gone / 60)) }); }
  if (gone < 86400) { return t('{n} h ago', { n: Math.round(gone / 3600) }); }
  return t('{n} d ago', { n: Math.round(gone / 86400) });
}

/* The score's key facts and each section's chords, in the order they come. */
function sheetScore(abc) {
  var pick = function (key) { var m = abc.match(new RegExp('^' + key + ':\\s*(.*)$', 'm')); return m ? m[1].trim() : ''; };
  var tempo = (pick('Q').match(/=(\d+)/) || [])[1] || '';
  var sections = [], current = null, voice = null, bars = 0, meters = [];
  // Every time signature the score names, in order: its header's, then any it changes to on the way (an M: line,
  // or [M:...] inside a line), so a plan that left the one it was asked for shows it.
  (abc.match(/(?:^|\[)M:\s*[^\s\]]+/gm) || []).forEach(function (found) {
    var meter = found.replace(/^\[?M:\s*/, '');
    if (meters[meters.length - 1] !== meter) { meters.push(meter); }
  });
  abc.split('\n').forEach(function (raw) {
    var line = raw.trim();
    if (line.charAt(0) === '%') { current = { name: line.replace(/^%\s*/, '') || 'section', chords: [] }; sections.push(current); return; }
    if (line.indexOf('V:') === 0) { voice = line.slice(2).trim().split(/\s+/)[0]; return; }
    if (!line || voice !== 'Vocal' || /^[XTMLQK]:/.test(line)) { return; }
    if (!current) { current = { name: 'song', chords: [] }; sections.push(current); }
    line.split('|').forEach(function (bar) {
      if (!bar.trim()) { return; }
      bars += 1;
      (bar.match(/"([A-G][#b]?[^"\s]*)"/g) || []).forEach(function (chord) {
        chord = chord.replace(/"/g, '');
        if (current.chords[current.chords.length - 1] !== chord) { current.chords.push(chord); }
      });
    });
  });
  return { key: pick('K'), tempo: tempo, bars: bars, meters: meters,
           sections: sections.filter(function (s) { return s.chords.length; }) };
}

/* The panel's blocks fold to their heading; which are folded is kept in this browser. */
var SHEET_FOLDED_KEY = 'yeufonic.sheetFolded';
function sheetFolded() {
  try { return JSON.parse(localStorage.getItem(SHEET_FOLDED_KEY) || '[]') || []; } catch (err) { return []; }
}
function sheetBlk(key) {
  var folded = sheetFolded().indexOf(key) >= 0;
  return '<div class="sheet-blk' + (folded ? ' folded' : '') + '" data-fold="' + key + '"><h3 class="fold-head" role="button" tabindex="0" ' +
    'aria-expanded="' + (folded ? 'false' : 'true') + '" title="' + esc(folded ? t('Show this') : t('Fold this away')) + '">' +
    '<span class="fold-arrow" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" ' +
    'stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg></span>';
}
function toggleSheetBlk(blk) {
  var key = blk.dataset.fold, list = sheetFolded(), at = list.indexOf(key);
  if (at >= 0) { list.splice(at, 1); } else { list.push(key); }
  try { localStorage.setItem(SHEET_FOLDED_KEY, JSON.stringify(list)); } catch (err) { /* private mode */ }
  paintSheet();
}

function sheetHTML(take) {
  if (!take) {
    return '<p class="sub">' + t('Choose a take to see how it was made, or start something new above.') + '</p>';
  }
  var kind = take.kind || 'cover';
  var busy = take.status === 'queued' || take.status === 'running';
  var hasScore = Boolean(take.abc && take.abc.length > 50);
  var html = '<div class="kind kind-' + kind + '">' + (SHEET_KIND[kind] || kind) + '</div>' +
    '<h2>' + esc(take.title) + '</h2>' +
    '<div class="meta">' + [take.duration ? secs(take.duration) : '', take.created_at ? sheetAgo(take.created_at) : '']
      .filter(Boolean).join(' · ') + '</div>';
  if (busy) {
    html += '<div class="note">' + (take.status === 'running' ? t('Being made now.') : t('Waiting in the queue.')) + '</div>';
  } else if (take.status === 'failed') {
    html += '<div class="note bad">' + t('It did not finish{value}', { value: take.error ? ': ' + esc(tr(take.error)) : '.' }) + '</div>';
  }
  var main = busy ? t('Open') : (take.status === 'planned' || (hasScore && !take.has_audio) ? t('Review the plan and render') : t('Edit and render again'));
  var sheetAudio = $('audio');
  var isPlayingThis = Boolean(State.playing === take.id && sheetAudio && !sheetAudio.paused && !sheetAudio.ended);
  var playBtnSvg = isPlayingThis
    ? '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>'
    : '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.4v13.2L19 12z"/></svg>';
  var jamBtnSvg = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3"/></svg>';
  html += '<div class="acts"><button type="button" class="primary tone-' + kind + '" data-sheet="' +
    (take.status === 'planned' ? 'score' : 'edit') + '" title="' + esc(main) + '">' + main + '</button>' +
    (take.has_audio ? '<button type="button" class="sheet-act-btn sheet-play-btn' + (isPlayingThis ? ' is-playing' : '') + '" data-sheet="play">' + playBtnSvg +
      '<span class="sheet-play-label"><span class="sheet-play-text">' + (isPlayingThis ? t('Pause') : t('Play')) + '</span>' +
      '<span class="sheet-play-measure" aria-hidden="true">' + t('Play') + '</span>' +
      '<span class="sheet-play-measure" aria-hidden="true">' + t('Pause') + '</span></span></button>' : '') +
    (take.has_audio ? '<button type="button" class="sheet-act-btn sheet-jam-btn" data-sheet="jam" title="' + t('Open this take in Jam (J)') + '">' + jamBtnSvg + '<span>' + t('Jam') + '</span></button>' : '') +
    '</div>';

  if (kind === 'cover') {
    var source = take.source_id ? sourceById(take.source_id) : null;
    html += sheetBlk('recording') + t('Recording') + '</h3><div class="sheet-facts">' +
      (source ? esc(source.title || source.filename || 'a recording') : '<span class="muted">' + t('not in this library any more') + '</span>') + '</div></div>';
  }
  var tags = (take.style || '').split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  if (tags.length) {
    html += sheetBlk('style') + t('Style') + '</h3><div class="sheet-tags">' +
      tags.map(function (tag) { return '<span class="sheet-tag">' + esc(tag) + '</span>'; }).join('') + '</div></div>';
  }

  var sound = [];
  if (kind !== 'cover') {
    sound.push([t('Harmony'), HARMONY_WORDS[take.harmony || 0] || t('Familiar')]);
    sound.push([t('Plan variety'), take.variety || 'normal']);
  }
  sound.push([t('Interpretation'), (INTERPRETATIONS[take.interpretation] || INTERPRETATIONS.standard).name]);
  if (take.style_lora) {
    sound.push([t('Style LoRA'), esc(take.style_lora.replace(/\.safetensors$/, '')) + ' <span class="muted">' + t('(planner {planner}, sound {sound})', { planner: Number(take.style_lora_clip || 0).toFixed(2), sound: Number(take.style_lora_model || 0).toFixed(2) }) + '</span>']);
  }
  sound.push([t('Production polish'), take.realaudio ? 'on' : 'off']);
  if (take.normalised) {
    var level = take.normalised_to == null ? -14 : take.normalised_to;
    sound.push([t('Normalised'), (level < 0 ? '−' : '') + Math.abs(level) + ' LUFS']);
  }
  if (take.max_duration) { sound.push([t('Length cap'), secs(take.max_duration)]); }
  if (take.seed != null) { sound.push([t('Seed'), take.seed]); }
  html += sheetBlk('sound') + t('Sound') + '</h3><dl class="sheet-pairs">' +
    sound.map(function (pair) { return '<dt>' + pair[0] + '</dt><dd>' + pair[1] + '</dd>'; }).join('') + '</dl></div>';

  var lines = (take.lyrics || '').split('\n').map(function (l) { return l.trim(); }).filter(Boolean);
  var isTag = function (line) { return /^\[.*\]$/.test(line); };
  if (kind === 'instrumental') {
    var parts = lines.filter(isTag).map(function (l) { return l.slice(1, -1); });
    html += sheetBlk('structure') + t('Structure') + '</h3><div class="sheet-tags">' + (parts.length
      ? parts.map(function (p) { return '<span class="sheet-tag">' + esc(p) + '</span>'; }).join('')
      : '<span class="muted">' + t('YuE2 decides') + '</span>') + '</div></div>';
  } else if (lines.length) {
    var shown = [], sung = 0;
    for (var i = 0; i < lines.length && sung < 5; i++) {
      if (isTag(lines[i])) { shown.push('<div class="sec">' + esc(lines[i].slice(1, -1)) + '</div>'); }
      else { shown.push('<div>' + esc(lines[i]) + '</div>'); sung += 1; }
    }
    var rest = lines.filter(function (l) { return !isTag(l); }).length - sung;
    html += sheetBlk('words') + t('Words') + ' <button type="button" class="link" data-sheet="words">' + t('Open') + '</button></h3>' +
      '<div class="sheet-words">' + shown.join('') + (rest > 0 ? '<div class="more">' + t('and {rest} more lines', { rest: rest }) + '</div>' : '') + '</div></div>';
  }

  if (hasScore) {
    var facts = sheetScore(take.abc);
    html += sheetBlk('score') + t('Score') + ' <button type="button" class="link" data-sheet="score">' + t('Open') + '</button></h3>' +
      '<div class="sheet-facts">' + [facts.key && (t('Key {key}', { key: esc(facts.key) })), facts.tempo && (facts.tempo + ' BPM'),
        facts.bars && tn(facts.bars, '{n} bar', '{n} bars'),
        facts.meters.length && esc(facts.meters.join(' → '))].filter(Boolean).join(' · ') + '</div>' +
      '<div class="sheet-chart">' + facts.sections.slice(0, 10).map(function (s) {
        return '<span class="s">' + esc(s.name) + '</span><span class="c">' + esc(s.chords.slice(0, 8).join(' ')) +
          (s.chords.length > 8 ? ' …' : '') + '</span>';
      }).join('') + (facts.sections.length > 10 ? '<span class="s">…</span><span></span>' : '') + '</div></div>';
  } else {
    html += sheetBlk('score') + t('Score') + '</h3><div class="muted small">' + (busy && kind !== 'cover'
      ? t('The plan is being written.') : t('No score yet.')) + '</div></div>';
  }
  return html;
}

function paintSheet() {
  var host = $('take-sheet');
  if (!host) { return; }
  var take = sheetTake();
  // The new button of the take's own kind stays bright; the other two step back.
  var current = take ? ({ song: 'song', cover: 'cover', instrumental: 'inst' }[take.kind] || '') : '';
  var row = document.querySelector('.sheet-new');
  if (row) {
    row.classList.toggle('has-current', Boolean(current));
    Array.prototype.forEach.call(row.querySelectorAll('[data-new]'), function (button) {
      button.classList.toggle('current', button.dataset.new === current);
    });
  }
  // The take's picture, where it has one, as a banner across the top of the panel, fading into it.
  var panel = $('sheet-panel'), art = take && take.art ? take.art : '';
  if (panel) {
    panel.classList.toggle('with-art', Boolean(art));
    if (art) {
      if (panel.style.setProperty) { panel.style.setProperty('--take-art', 'url("' + artThumb(art).replace(/"/g, '') + '")'); }
    } else {
      if (panel.style.removeProperty) { panel.style.removeProperty('--take-art'); }
    }
  }
  var html = sheetHTML(take);
  if (host.dataset.html !== html) {
    host.innerHTML = html;
    host.dataset.html = html;
  }
}

/* ========================================================== the editor window
   Every control for making or changing a take, in one window: three columns with the
   score on a tab of its own, or steps, as Settings chooses. The controls are the ones
   the left panel used to hold, so everything they do works as it did. */

function editorOpen() { return Boolean($('editor-modal')) && !$('editor-modal').classList.contains('hidden'); }

// The editor can fill the browser window; the choice is kept for the next time it opens.
function editorMax() {
  try { return localStorage.getItem('yue2.editorMax') === '1'; } catch (e) { return false; }
}
function setEditorMax(on) {
  var modal = $('editor-modal'), button = $('editor-max');
  if (!modal || !button) { return; }
  modal.classList.toggle('editor-max', on);
  button.setAttribute('aria-pressed', on ? 'true' : 'false');
  button.title = on ? t('Back to the usual size') : t('Fill the window');
  button.setAttribute('aria-label', button.title);
  if (button.blur) { button.blur(); }
  try { localStorage.setItem('yue2.editorMax', on ? '1' : '0'); } catch (e) {}
  if (typeof window !== 'undefined' && window.dispatchEvent && typeof Event === 'function') {
    window.dispatchEvent(new Event('resize'));
  }
}

// The editor's three columns can be widened and narrowed by dragging the bars between them: each bar moves width from
// one column to its neighbour, none narrower than COL_MIN, and a double-click puts the usual widths back.  The widths
// are kept in this browser as shares of the whole, so they suit any window size.  Only while the columns stand side
// by side: in a narrow window they stack, and the bars are hidden.
var COL_MIN = 260;
var COL_KEY = 'yue2.editorColumns';

function editorColumnShares() {
  try {
    var shares = JSON.parse(localStorage.getItem(COL_KEY) || 'null');
    if (Array.isArray(shares) && shares.length === 3 && shares.every(function (n) { return typeof n === 'number' && n > 0; })) {
      return shares;
    }
  } catch (e) {}
  return null;
}

function applyEditorColumns(shares) {
  var page = document.querySelector('.ed-cols');
  if (!page) { return; }
  ['--ed-c1', '--ed-c2', '--ed-c3'].forEach(function (name, i) {
    if (shares) { page.style.setProperty(name, shares[i].toFixed(4) + 'fr'); } else { page.style.removeProperty(name); }
  });
  placeColumnHandles();
}

function editorColumnsSideBySide(cols) {
  return cols.length === 3 && cols[0].offsetParent !== null && Math.abs(cols[0].offsetTop - cols[1].offsetTop) < 2 &&
    Math.abs(cols[1].offsetTop - cols[2].offsetTop) < 2;
}

function placeColumnHandles() {
  var page = document.querySelector('.ed-cols');
  if (!page) { return; }
  var cols = page.querySelectorAll(':scope > .ed-col');
  var handles = page.querySelectorAll(':scope > .ed-col-handle');
  var side = editorColumnsSideBySide(cols);
  Array.prototype.forEach.call(handles, function (handle, i) {
    if (!side) { handle.style.display = 'none'; return; }
    handle.style.display = '';
    var left = cols[i].offsetLeft + cols[i].offsetWidth;
    handle.style.left = (left + (cols[i + 1].offsetLeft - left) / 2) + 'px';
  });
}

function setupEditorColumns() {
  var page = document.querySelector('.ed-cols');
  if (!page || page.querySelector(':scope > .ed-col-handle')) { return; }
  var cols = page.querySelectorAll(':scope > .ed-col');
  if (cols.length !== 3) { return; }
  [0, 1].forEach(function (i) {
    var handle = document.createElement('div');
    handle.className = 'ed-col-handle';
    handle.setAttribute('role', 'separator');
    handle.setAttribute('aria-orientation', 'vertical');
    handle.title = t('Drag to widen or narrow the columns. Double-click for the usual widths.');
    handle.addEventListener('pointerdown', function (event) {
      if (event.button !== 0 || !editorColumnsSideBySide(cols)) { return; }
      event.preventDefault();
      var widths = Array.prototype.map.call(cols, function (col) { return col.offsetWidth; });
      var startX = event.clientX;
      var pair = widths[i] + widths[i + 1];
      handle.classList.add('dragging');
      document.body.classList.add('ed-col-dragging');
      if (handle.setPointerCapture) { handle.setPointerCapture(event.pointerId); }
      function move(ev) {
        var left = Math.max(COL_MIN, Math.min(pair - COL_MIN, widths[i] + ev.clientX - startX));
        var now = widths.slice();
        now[i] = left;
        now[i + 1] = pair - left;
        var total = now[0] + now[1] + now[2];
        applyEditorColumns(now.map(function (w) { return w / total * 3; }));
      }
      function end() {
        handle.classList.remove('dragging');
        document.body.classList.remove('ed-col-dragging');
        handle.removeEventListener('pointermove', move);
        handle.removeEventListener('pointerup', end);
        handle.removeEventListener('pointercancel', end);
        var now = Array.prototype.map.call(cols, function (col) { return col.offsetWidth; });
        var total = now[0] + now[1] + now[2];
        try { localStorage.setItem(COL_KEY, JSON.stringify(now.map(function (w) { return w / total * 3; }))); } catch (e) {}
      }
      handle.addEventListener('pointermove', move);
      handle.addEventListener('pointerup', end);
      handle.addEventListener('pointercancel', end);
    });
    handle.addEventListener('dblclick', function () {
      try { localStorage.removeItem(COL_KEY); } catch (e) {}
      applyEditorColumns(null);
    });
    page.appendChild(handle);
  });
  applyEditorColumns(editorColumnShares());
  if (typeof ResizeObserver === 'function') { new ResizeObserver(placeColumnHandles).observe(page); }
  window.addEventListener('resize', placeColumnHandles);
}

function openEditor(where) {
  State.titleBefore = null;
  if (!$('editor-modal')) { return; }
  Editor.page = where === 'score' ? 'score' : 'song';
  $('editor-modal').classList.remove('hidden');
  document.body.classList.add('editor-open');
  document.body.style.overflow = 'hidden';
  if (typeof syncPlayerHeight === 'function') { syncPlayerHeight(); }
  paintEditor();
  setupEditorColumns();
  placeColumnHandles();
  if (where === 'words' && $('lyrics') && $('lyrics').offsetParent) { $('lyrics').focus(); }
}

function closeEditor() {
  if (!editorOpen()) { return; }
  saveTitleIfDirty();
  notationStop();
  if (typeof auditionStop === 'function') {
    if (AUD.playing) { auditionStop(); }
    AUD.keepOpen = false;            // the editor opens next time without the half-made voice's name box
    var keepForm = $('voice-keep-form');
    if (keepForm) { keepForm.classList.add('hidden'); }
    var keepName = $('voice-keep-name');
    if (keepName) { keepName.value = ''; }
  }
  if (window.PianoRoll) { window.PianoRoll.stop(); }
  if (scoreIsDirty() && (takeIdInEditor() || (State.mode === 'cover' && currentSource()))) {
    saveScore(true);
  }
  $('editor-modal').classList.add('hidden');
  document.body.classList.remove('editor-open');
  document.body.style.overflow = '';
  paintEdMastering();   // a rack opened from the window stays open, on the page
  paintSheet();
  // Opened from a pass in Jam: back to the Jam as it was, whether a take was made here or not.
  if (State.editorFromJam) {
    State.editorFromJam = false;
    // Left without making a take: the pass lets go of the page, so nothing on it acts on a hidden Jam pass.  Words
    // that were in the form before are on the draft bar, as after any card click.
    if (jamPassInEditor()) {
      setSelection({});
      State.formTake = null;
      paintSheet();
    }
    if (window.Jam && typeof window.Jam.resume === 'function') { window.Jam.resume(); }
  }
}

function paintEditor() {
  var ed = $('editor');
  if (!ed) { return; }
  setScoreActions();   // the main button's words follow the mode and the words
  var page = Editor.page;
  Array.prototype.forEach.call(ed.querySelectorAll('[data-edpage]'), function (el) {
    el.classList.toggle('hidden', el.dataset.edpage !== page);
  });
  Array.prototype.forEach.call(ed.querySelectorAll('#ed-tabs [data-edtab]'), function (b) {
    b.classList.toggle('on', b.dataset.edtab === Editor.page);
  });
  if ($('ed-words-head')) { $('ed-words-head').textContent = State.mode === 'inst' ? t('The structure') : t('The words'); }
  if ($('ed-bar')) { $('ed-bar').className = 'ed-bar ' + ({ song: 'song', inst: 'inst' }[State.mode] || 'cover'); }
  if (page === 'score') { $('score-box').open = true; }
  paintWriteJob(State.currentJob, []);
  paintEdTransport();
}

/* After the main button: a render is queued, so the window closes and the card shows
   its progress. A plan arrives on the Score page to read, unless it renders by itself. */
/* Writing a plan closes the editor, as every other start does: the take's card shows it being written,
   and a window left open looks as if nothing happened and invites a second click. */
function editorAfterPlan() {
  closeEditor();
}

async function newTake(kind) {
  setMode(kind);
  if (!await startFresh()) { return; }
  openEditor('song');
}

function wireEditor() {
  if (!$('editor-modal') || !$('sheet-panel')) { return; }   // a page from before the editor window
  $('sheet-panel').addEventListener('keydown', function (event) {
    var fold = event.target.closest && event.target.closest('.fold-head');
    if (fold && event.target === fold && (event.key === 'Enter' || event.key === ' ')) {
      event.preventDefault();
      event.stopPropagation();       // Space here folds; it does not play
      toggleSheetBlk(fold.closest('[data-fold]'));
    }
  });
  $('sheet-panel').addEventListener('click', function (event) {
    var button = event.target.closest('[data-new],[data-sheet]');
    var fold = !button && event.target.closest('.fold-head');
    if (fold) { toggleSheetBlk(fold.closest('[data-fold]')); return; }
    if (!button) { return; }
    if (button.dataset.new) { newTake(button.dataset.new); return; }
    var take = sheetTake();
    var act = button.dataset.sheet;
    if (act === 'play' && take) { togglePlay(take.id); setTimeout(paintSheet, 300); return; }
    if (act === 'jam' && take && window.Jam) { window.Jam.openFromTake(take); return; }
    openEditor(act === 'edit' ? 'song' : act);
  });
  $('editor-close').addEventListener('click', closeEditor);
  if ($('editor-max')) { $('editor-max').addEventListener('click', function () { setEditorMax(!editorMax()); }); setEditorMax(editorMax()); }
  if ($('editor-cancel')) { $('editor-cancel').addEventListener('click', closeEditor); }
  $('ed-tabs').addEventListener('click', function (event) {
    var button = event.target.closest('[data-edtab]');
    if (!button) { return; }
    Editor.page = button.dataset.edtab;
    paintEditor();
  });
  // The mode buttons change what the window shows: its colour and its headings.
  Array.prototype.forEach.call(document.querySelectorAll('.modes .mode'), function (button) {
    button.addEventListener('click', function () { setTimeout(paintEditor, 0); });
  });
  // The score box belongs open in its own page.
  $('score-box').addEventListener('toggle', function () {
    if (editorOpen() && !$('score-box').open) { $('score-box').open = true; }
  });
  wireSheetToggle();
  wireAdvancedSettings();
  paintSheet();
}


/* Fold the take panel away, or bring it back. Clicking takes still updates it, so
   it is current when it opens. Remembered in this browser, like the layout. */
function setSheetCollapsed(collapsed, animate) {
  var main = document.querySelector('main');
  var toggle = $('sheet-toggle');
  if (!main || !toggle) { return; }
  setSheetCollapsed.wanted = collapsed;   // what was asked for, which a fade may not have reached yet
  toggle.setAttribute('aria-expanded', collapsed ? 'false' : 'true');
  toggle.title = collapsed ? t('Show the take panel') : t('Hide the take panel');
  try { localStorage.setItem(SHEET_KEY, collapsed ? 'collapsed' : 'open'); } catch (err) { /* private mode */ }
  var still = !animate || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  clearTimeout(setSheetCollapsed.timer);
  if (still) {
    main.classList.remove('sheet-fading', 'sheet-settle');
    main.classList.toggle('sheet-collapsed', collapsed);
    return;
  }
  // The takes come back up from a dip once the columns have changed.
  var settle = function () {
    main.classList.add('sheet-settle');
    void main.offsetWidth;   // lay out once at the dip, so the rise animates
    // A timer rather than an animation frame, which a tab in the background would hold back.
    setSheetCollapsed.timer = setTimeout(function () {
      main.classList.remove('sheet-settle');
      if (!collapsed) { main.classList.remove('sheet-fading'); }   // and the panel slides in
    }, 30);
  };
  if (collapsed) {
    // Slide the panel out, then give its column away.
    main.classList.add('sheet-fading');
    setSheetCollapsed.timer = setTimeout(function () {
      // One step, with nothing animating across it: settle first, then the change.
      main.classList.add('sheet-settle');
      main.classList.add('sheet-collapsed');
      main.classList.remove('sheet-fading');
      settle();
    }, 220);
  } else {
    // The column comes back with the panel still out of view, then it slides in.
    main.classList.add('sheet-settle');
    main.classList.add('sheet-fading');
    main.classList.remove('sheet-collapsed');
    settle();
  }
}

function wireSheetToggle() {
  var toggle = $('sheet-toggle');
  if (!toggle) { return; }   // a page from before the fold
  var saved = null;
  try { saved = localStorage.getItem(SHEET_KEY); } catch (err) { saved = null; }
  setSheetCollapsed(saved === 'collapsed');
  toggle.addEventListener('click', function () {
    setSheetCollapsed(!setSheetCollapsed.wanted, true);
  });
}

/* ------------------------------------------------------------- playlists ---
   Playlists organise takes into custom sets and the system Liked playlist.
   Occupies the left and main columns when switched to the Playlists view. */

function switchView(viewName) {
  State.activeView = viewName === 'playlists' ? 'playlists' : 'library';
  var isPlaylists = State.activeView === 'playlists';
  var btnLib = $('view-btn-library');
  var btnPl = $('view-btn-playlists');
  if (btnLib) {
    btnLib.classList.toggle('active', !isPlaylists);
    btnLib.setAttribute('aria-selected', !isPlaylists ? 'true' : 'false');
  }
  if (btnPl) {
    btnPl.classList.toggle('active', isPlaylists);
    btnPl.setAttribute('aria-selected', isPlaylists ? 'true' : 'false');
  }

  var main = document.querySelector('main');
  if (main) {
    main.classList.toggle('view-playlists', isPlaylists);
  }

  var sheet = $('sheet-panel');
  if (sheet) { sheet.classList.toggle('hidden', isPlaylists); }
  var toggle = $('sheet-toggle');
  if (toggle) { toggle.classList.toggle('hidden', isPlaylists); }
  var lib = document.querySelector('.library');
  if (lib) { lib.classList.toggle('hidden', isPlaylists); }

  var side = $('playlist-sidebar');
  if (side) { side.classList.toggle('hidden', !isPlaylists); }
  var view = $('playlist-view');
  if (view) { view.classList.toggle('hidden', !isPlaylists); }

  if (isPlaylists) {
    loadPlaylists();
    if (!State.activePlaylistId) { State.activePlaylistId = 'liked'; }
    loadActivePlaylist();
  }
}

async function loadPlaylists() {
  try {
    var data = await api('/api/playlists');
    State.playlists = Array.isArray(data) ? data : [];
    paintPlaylists();
  } catch (err) {
    console.error('Failed to load playlists:', err);
  }
}

function formatDurationMinutes(seconds) {
  if (!seconds || seconds <= 0) { return '0 min'; }
  var total = Math.round(seconds);
  var m = Math.floor(total / 60);
  if (m < 60) {
    return m + ' min';
  }
  var h = Math.floor(m / 60);
  var remM = m % 60;
  return h + ' hr' + (remM > 0 ? ' ' + remM + ' min' : '');
}

function formatDateShort(ts) {
  if (!ts) { return ''; }
  var d = new Date(ts * 1000);
  var months = [t('Jan'), t('Feb'), t('Mar'), t('Apr'), t('May'), t('Jun'), t('Jul'), t('Aug'), t('Sep'), t('Oct'), t('Nov'), t('Dec')];
  return months[d.getMonth()] + ' ' + d.getDate();
}

function paintPlaylists() {
  var listEl = $('playlist-list');
  if (!listEl) { return; }
  var filter = (State.playlistFilter || '').toLowerCase();

  var liked = State.playlists.filter(function (p) { return p.id === 'liked'; })[0] || {
    id: 'liked', name: t('Liked'), description: t('Songs you have starred'), is_system: true, count: 0, total_duration: 0
  };
  var custom = State.playlists.filter(function (p) {
    return p.id !== 'liked' && (!filter || p.name.toLowerCase().indexOf(filter) >= 0);
  });

  var html = '';
  var likedActive = State.activePlaylistId === 'liked';
  html += '<button type="button" class="playlist-item' + (likedActive ? ' active' : '') + '" data-playlist-id="liked">' +
    '<div class="playlist-item-art liked-art">' +
      '<svg viewBox="0 0 24 24" fill="currentColor" width="22" height="22"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>' +
    '</div>' +
    '<div class="playlist-item-info">' +
      '<div class="playlist-item-name">' + esc(liked.name) + '</div>' +
      '<div class="playlist-item-meta">' + liked.count + ' ' + (liked.count === 1 ? 'song' : 'songs') + '</div>' +
    '</div>' +
  '</button>';

  html += '<hr class="playlist-divider">';

  custom.forEach(function (p) {
    var active = State.activePlaylistId === p.id;
    var artHtml = p.cover_art
      ? '<img class="playlist-item-art" src="' + esc(p.cover_art) + '" alt="">'
      : '<div class="playlist-item-art">' + icon('playlist') + '</div>';
    html += '<button type="button" class="playlist-item' + (active ? ' active' : '') + '" data-playlist-id="' + esc(p.id) + '">' +
      artHtml +
      '<div class="playlist-item-info">' +
        '<div class="playlist-item-name">' + esc(p.name) + '</div>' +
        '<div class="playlist-item-meta">' + p.count + ' ' + (p.count === 1 ? 'song' : 'songs') + ' \u00b7 ' + formatDurationMinutes(p.total_duration) + '</div>' +
      '</div>' +
    '</button>';
  });

  listEl.innerHTML = html;
}

function selectPlaylist(id) {
  State.activePlaylistId = id;
  paintPlaylists();
  loadActivePlaylist();
}

async function loadActivePlaylist() {
  if (!State.activePlaylistId) { return; }
  try {
    var url = '/api/playlists/' + State.activePlaylistId + '?sort=' + State.playlistSort +
      (State.playlistSearch ? '&q=' + encodeURIComponent(State.playlistSearch) : '');
    var data = await api(url);
    State.activePlaylist = data;
    paintActivePlaylist();
  } catch (err) {
    console.error('Failed to load active playlist:', err);
  }
}

function paintActivePlaylist() {
  var pl = State.activePlaylist;
  if (!pl) { return; }

  $('playlist-title').textContent = pl.name;
  $('playlist-badge').textContent = pl.is_system ? t('SYSTEM PLAYLIST') : 'PLAYLIST';
  $('playlist-desc').textContent = pl.description || (pl.is_system ? t('Songs you have starred') : '');
  $('playlist-track-count').textContent = pl.count + ' ' + (pl.count === 1 ? t('song') : t('songs'));
  $('playlist-duration').textContent = formatDurationMinutes(pl.total_duration);

  var coverImg = $('playlist-hero-cover');
  var fallback = $('playlist-hero-fallback');
  if (pl.id === 'liked') {
    coverImg.classList.add('hidden');
    fallback.classList.remove('hidden');
    fallback.style.background = 'linear-gradient(135deg, #7b5cff, #eab308)';
    fallback.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor" width="64" height="64" style="color: #fff;"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>';
  } else if (pl.cover_art) {
    coverImg.src = pl.cover_art;
    coverImg.classList.remove('hidden');
    fallback.classList.add('hidden');
  } else {
    coverImg.classList.add('hidden');
    fallback.classList.remove('hidden');
    fallback.style.background = '';
    fallback.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15V6"/><path d="M18.5 18a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z"/><path d="M12 12H3"/><path d="M16 6H3"/><path d="M12 18H3"/></svg>';
  }

  $('playlist-edit-hero-btn').classList.toggle('hidden', Boolean(pl.is_system));
  $('playlist-del-hero-btn').classList.toggle('hidden', Boolean(pl.is_system));

  var tbody = $('playlist-tracks-body');
  var emptyEl = $('playlist-empty');
  var tableEl = $('playlist-table');

  var items = pl.items || [];
  if (!items.length) {
    tableEl.classList.add('hidden');
    emptyEl.classList.remove('hidden');
    tbody.innerHTML = '';
    paintPlaylistSortIndicators();
    return;
  }

  tableEl.classList.remove('hidden');
  emptyEl.classList.add('hidden');

  var html = '';
  items.forEach(function (take, i) {
    var isPlaying = State.playing === take.id;
    var kindClass = take.kind ? ' type-' + take.kind : '';

    var artHtml = take.art
      ? '<img class="row-thumb-img" src="' + esc(artThumb(take.art)) + '" alt="">'
      : '<div class="row-thumb-fallback">' + icon('score') + '</div>';

    var playOverlay =
      '<button type="button" class="row-play-overlay' + (isPlaying ? ' is-playing' : '') + '" data-act="playlist-row-play" data-id="' + esc(take.id) + '" title="' + (isPlaying ? t('Pause') : t('Play')) + '" aria-label="' + (isPlaying ? t('Pause') : t('Play')) + '">' +
        '<span class="row-play-circle">' +
          icon(isPlaying ? 'pause' : 'play') +
        '</span>' +
      '</button>';

    html += '<tr class="playlist-track-row' + (isPlaying ? ' playing' : '') + '" data-id="' + esc(take.id) + '">' +
      '<td class="td-title">' +
        '<div class="playlist-thumb-wrap' + (take.art ? ' has-art' : ' no-art') + '" data-act="playlist-row-play" data-id="' + esc(take.id) + '" title="' + (isPlaying ? t('Pause') : t('Play')) + '">' +
          artHtml +
          playOverlay +
        '</div>' +
        '<div class="row-text">' +
          '<div class="row-title-line">' +
            '<span class="row-title" data-act="playlist-open-take" data-id="' + esc(take.id) + '" title="' + t('Click to open in Library') + '">' + esc(take.title) + '</span>' +
            '<span class="row-badge' + kindClass + '">' + esc(take.kind || 'song') + '</span>' +
          '</div>' +
          '<div class="row-style">' + esc(take.style || '') + '</div>' +
        '</div>' +
      '</td>' +
      '<td class="td-duration">' + secs(take.duration) + '</td>' +
      '<td class="td-added">' + formatDateShort(take.added_at) + '</td>' +
      '<td class="td-actions">' +
        '<button type="button" class="row-star-btn' + (take.favourite ? ' on' : '') + '" data-act="playlist-row-star" data-id="' + esc(take.id) + '" title="' + (take.favourite ? t('Starred') : t('Star')) + '">' +
          (take.favourite ? '\u2605' : '\u2606') +
        '</button>' +
        '<button type="button" class="row-add-btn" data-act="playlist-row-add-to" data-id="' + esc(take.id) + '" title="' + t('Add to another playlist') + '">' +
          icon('playlist') +
        '</button>' +
        '<button type="button" class="row-remove-btn" data-act="playlist-row-remove" data-id="' + esc(take.id) + '" title="' + t('Remove from playlist') + '">&times;</button>' +
      '</td>' +
    '</tr>';
  });

  tbody.innerHTML = html;
  paintPlaylistSortIndicators();
}

function playActivePlaylist() {
  if (!State.activePlaylist || !State.activePlaylist.items || !State.activePlaylist.items.length) { return; }
  var playable = State.activePlaylist.items.filter(function (t) { return t.has_audio; });
  if (!playable.length) { return; }
  State.playlistQueue = playable.slice();
  playTake(State.playlistQueue[0].id);
}

function shuffleArray(arr) {
  var copy = arr.slice();
  for (var i = copy.length - 1; i > 0; i--) {
    var j = Math.floor(Math.random() * (i + 1));
    var temp = copy[i];
    copy[i] = copy[j];
    copy[j] = temp;
  }
  return copy;
}

function shuffleActivePlaylist() {
  if (!State.activePlaylist || !State.activePlaylist.items || !State.activePlaylist.items.length) { return; }
  var playable = State.activePlaylist.items.filter(function (t) { return t.has_audio; });
  if (!playable.length) { return; }
  State.playlistQueue = shuffleArray(playable);
  playTake(State.playlistQueue[0].id);
}

async function handlePlaylistTrackClick(event) {
  var titleEl = event.target.closest('.row-title, [data-act="playlist-open-take"]');
  if (titleEl) {
    var row = titleEl.closest('.playlist-track-row');
    var takeId = titleEl.dataset.id || (row ? row.dataset.id : null);
    if (takeId) {
      openTakeInLibrary(takeId);
      return;
    }
  }

  var btn = event.target.closest('[data-act]');
  if (!btn) { return; }
  var act = btn.dataset.act;
  var id = btn.dataset.id;
  if (!id) { return; }

  if (act === 'playlist-open-take') {
    openTakeInLibrary(id);
    return;
  } else if (act === 'playlist-row-play') {
    if (State.activePlaylist && State.activePlaylist.items) {
      State.playlistQueue = State.activePlaylist.items.filter(function (t) { return t.has_audio; });
    }
    togglePlay(id);
    paintPlaylistActiveRow();
  } else if (act === 'playlist-row-star') {
    var item = State.activePlaylist ? State.activePlaylist.items.filter(function (t) { return t.id === id; })[0] : null;
    var want = item ? !item.favourite : true;
    await api('/api/takes/' + id + '/favourite?value=' + (want ? 'true' : 'false'), { method: 'POST' });
    if (item) { item.favourite = want ? 1 : 0; }
    loadTakes();
    if (State.activePlaylistId === 'liked') {
      loadActivePlaylist();
    } else {
      btn.classList.toggle('on', want);
      btn.textContent = want ? '\u2605' : '\u2606';
    }
  } else if (act === 'playlist-row-remove') {
    await api('/api/playlists/' + State.activePlaylistId + '/items/' + id, { method: 'DELETE' });
    loadActivePlaylist();
    loadPlaylists();
  } else if (act === 'playlist-row-add-to') {
    openPlaylistPicker(id);
  }
}

function paintPlaylistActiveRow() {
  if (State.activeView !== 'playlists') { return; }
  var rows = document.querySelectorAll('.playlist-track-row');
  for (var i = 0; i < rows.length; i++) {
    var row = rows[i];
    var isPlaying = row.dataset.id === State.playing;
    row.classList.toggle('playing', isPlaying);
    var overlay = row.querySelector('.row-play-overlay');
    if (overlay) {
      overlay.classList.toggle('is-playing', isPlaying);
      var circle = overlay.querySelector('.row-play-circle');
      if (circle) {
        circle.innerHTML = icon(isPlaying ? 'pause' : 'play');
      }
      overlay.title = isPlaying ? t('Pause') : t('Play');
      overlay.setAttribute('aria-label', isPlaying ? t('Pause') : t('Play'));
    }
    var wrap = row.querySelector('.playlist-thumb-wrap');
    if (wrap) {
      wrap.title = isPlaying ? t('Pause') : t('Play');
    }
  }
}

function paintPlaylistSortIndicators() {
  var cur = State.playlistSort || 'added_desc';
  var ths = document.querySelectorAll('.playlist-table th.sortable');
  for (var i = 0; i < ths.length; i++) {
    var th = ths[i];
    var key = th.dataset.sortKey;
    var isActive = cur.indexOf(key) === 0;
    th.classList.toggle('sorted', isActive);
    th.classList.toggle('asc', isActive && cur.endsWith('_asc'));
    th.classList.toggle('desc', isActive && cur.endsWith('_desc'));
    var iconEl = th.querySelector('.sort-icon');
    if (iconEl) {
      if (!isActive) {
        iconEl.innerHTML = '';
      } else if (cur.endsWith('_asc')) {
        iconEl.innerHTML = '&#9650;';
      } else {
        iconEl.innerHTML = '&#9660;';
      }
    }
  }
}

function toggleColumnSort(sortKey) {
  var cur = State.playlistSort || 'added_desc';
  if (sortKey === 'title') {
    State.playlistSort = (cur === 'title_asc') ? 'title_desc' : 'title_asc';
  } else if (sortKey === 'duration') {
    State.playlistSort = (cur === 'duration_desc') ? 'duration_asc' : 'duration_desc';
  } else if (sortKey === 'added') {
    State.playlistSort = (cur === 'added_desc') ? 'added_asc' : 'added_desc';
  }
  loadActivePlaylist();
}

/* The player's title, and the take it belongs to: a take's title goes to the take when clicked, a recording's, a
   stem's or a score's does not. */
function npTitle(text, takeId, tip) {
  var el = $('np-title');
  el.textContent = text;
  el.dataset.take = takeId || '';
  el.classList.toggle('np-take-link', Boolean(takeId));
  el.title = takeId ? (tip || t('Show this take')) : '';
}

/* Go to a take's card in the library, from a playlist, the job card or the player: its space, with nothing in the way.  A take
   inside another shows on that one's card while it is being made, and in its panel once it is finished.  A search or a
   filter that would hide the card is cleared, since the take was asked for by name. */
/* ------------------------------------------------------------ importing a take (#58) */
/* A take file (.yeufonic.json) someone saved becomes a new take in this space, holding its plan, ready to render:
   from the Import take button, or dropped on the library. */
/* Import take (#60): a recipe (.yeufonic.json), a zip from Save (the recipe, its audio, its recording under
   recording/), or a recipe chosen with its recording.  The server sorts them out; the note says how the take came. */
async function importTakeFile(files) {
  files = Array.prototype.slice.call(files || []).filter(Boolean);
  if (!files.length) { return; }
  var named = files.map(function (f) { return f.name; }).join(', ');
  if (!files.some(function (f) { return /\.(json|zip)$/i.test(f.name); })) {
    importNote(t('Choose a Yeufonic take file (.yeufonic.json) or a zip saved with one: {name}', { name: named }), 'bad');
    return;
  }
  var form = new FormData();
  files.forEach(function (f) { form.append('files', f, f.name); });
  form.append('space_id', targetSpaceId());
  importNote(t('Importing {name}…', { name: named }), '');
  var got;
  try {
    got = await api('/api/takes/import-file', { method: 'POST', body: form });
  } catch (err) {
    importNote(t('Could not import “{name}”: {message}', { name: named, message: err.message }), 'bad');
    return;
  }
  await loadSources();
  await loadTakes();
  if (typeof openTakeInLibrary === 'function') { openTakeInLibrary(got.id); }
  var notes = [got.rendition ? t('Imported “{title}” with its audio: it is ready to play.', { title: got.title })
    : t('Imported “{title}”: its plan is ready to render.', { title: got.title })];
  if (got.recording === 'linked') { notes.push(t('It is linked to its recording.')); }
  if (got.recording === 'missing') {
    notes.push(t('Its recording is not on this PC: it renders its own score. Import the recording, or choose it in the editor, to link it.'));
  }
  if (got.missing_loras && got.missing_loras.length) {
    notes.push(t('Not installed here: {value}. Install it, or choose another LoRA, before rendering.', { value: got.missing_loras.join(', ') }));
  }
  if (got.missing_voice) {
    notes.push(t('No recorded voice called {value} here: it renders without one until you choose a voice.', { value: got.missing_voice }));
  }
  importNote(notes.join(' '), (got.missing_loras && got.missing_loras.length) || got.missing_voice ? 'bad' : '');
}

/* What an import did, beside the Import take button: no window to answer, it stays until the next import. */
function importNote(text, kind) {
  var note = $('take-import-note');
  if (!note) { return; }
  note.textContent = text || '';
  note.className = 'import-note' + (kind ? ' ' + kind : '');
}

function wireTakeImport() {
  var button = $('take-import'), input = $('take-import-file'), list = $('takes');
  if (!button || !input || !list) { return; }
  button.addEventListener('click', function () { input.value = ''; input.click(); });
  input.addEventListener('change', function () { importTakeFile(input.files); });
  // A take file, a zip, or either with audio beside it: what is dragged can only be told by its type here.
  var isTakeFile = function (event) {
    var items = event.dataTransfer && event.dataTransfer.items;
    return Boolean(items && items.length && Array.prototype.some.call(items, function (item) {
      return item.kind === 'file' && (!item.type || /json|zip/.test(item.type));
    }));
  };
  list.addEventListener('dragover', function (event) {
    if (!isTakeFile(event)) { return; }
    event.preventDefault();
    list.classList.add('drop-take');
  });
  list.addEventListener('dragleave', function () { list.classList.remove('drop-take'); });
  list.addEventListener('drop', function (event) {
    list.classList.remove('drop-take');
    var files = event.dataTransfer && event.dataTransfer.files;
    if (!files || !Array.prototype.some.call(files, function (f) { return /\.(json|zip)$/i.test(f.name); })) { return; }
    event.preventDefault();
    importTakeFile(files);
  });
}

async function openTakeInLibrary(takeId) {
  var take = null;
  if (State.activePlaylist && State.activePlaylist.items) {
    take = State.activePlaylist.items.filter(function (t) { return t.id === takeId; })[0];
  }
  if (!take || (take.parent_id && !take.status)) {
    try {
      take = await api('/api/takes/' + takeId);
    } catch (err) {
      console.error('Failed to fetch take:', err);
    }
  }
  if (!take) { return; }
  if (take.space_id === '__jam__' && window.Jam && typeof window.Jam.openPass === 'function') {
    var opened = await window.Jam.openPass(take.id, take._jamSeedId || null);
    if (opened) { return; }
  }
  if (window.Jam && window.Jam.isOpen()) { window.Jam.close(); }
  if (typeof editorOpen === 'function' && editorOpen()) { closeEditor(); }
  var mother = null;
  if (take.parent_id) {
    try { mother = await api('/api/takes/' + take.parent_id); } catch (err) { mother = null; }
  }
  var inside = Boolean(mother && take.status === 'done');
  var listed = mother || take;            // the card in the space's list
  var target = inside ? take : listed;    // the card to go to

  switchView('library');

  var reload = false;
  if (State.search) {
    State.search = '';
    if ($('take-search')) { $('take-search').value = ''; }
    paintSearchCount();
    reload = true;
  }
  var hidden = function (t) {
    return (State.filter === 'favourite' && !t.favourite) || (State.kinds.length && State.kinds.indexOf(t.kind) < 0);
  };
  if (hidden(listed) || hidden(target)) {
    applyFilter('all');
    applyKinds([]);
    reload = true;
  }
  var spaceId = listed.space_id || 'default';
  if (spaceId !== State.spaceId) {
    State.spaceId = spaceId;
    try { localStorage.setItem(SPACE_KEY, spaceId); } catch (err) {}
    State.takes = [];
    State.listed = [];
    State.inside = null;
    State.takesTotal = 0;
    State.takeLimit = 300;
    clearPicked();
    paintSpaces();
    reload = true;
  }
  if (inside && !(State.inside && State.inside.id === mother.id)) {
    State.inside = { id: mother.id, takes: [], fresh: true };
    State.takes = (State.listed || []).slice();
    clearPicked();
    reload = true;
  }
  if (reload) {
    State.takesRaw = '';
    paintTakes();
    await loadTakes();
  }

  selectTake(take);

  setTimeout(function () {
    var card = document.querySelector('article[data-id="' + target.id + '"]');
    if (card) {
      card.scrollIntoView({ behavior: 'smooth', block: 'center' });
      card.classList.remove('pulse-focus');
      void card.offsetWidth;   // so a second click pulses again
      card.classList.add('pulse-focus');
      setTimeout(function () { card.classList.remove('pulse-focus'); }, 1600);
    }
  }, 120);
}

/* Add to playlist picker modal */
async function openPlaylistPicker(takeId) {
  State.playlistPickerTakeId = takeId;
  var take = takeById(takeId) || (State.formTake && State.formTake.id === takeId ? State.formTake : null);
  if (!take && State.activePlaylist && State.activePlaylist.items) {
    take = State.activePlaylist.items.filter(function (t) { return t.id === takeId; })[0];
  }
  var sub = $('playlist-picker-sub');
  if (sub) { sub.textContent = take ? take.title : ''; }
  var stat = $('playlist-picker-status');
  if (stat) { stat.textContent = ''; }
  var newName = $('playlist-picker-new-name');
  if (newName) { newName.value = ''; }
  var modal = $('playlist-picker-modal');
  if (modal) { modal.classList.remove('hidden'); }

  await refreshPlaylistPicker();
}

async function refreshPlaylistPicker() {
  var takeId = State.playlistPickerTakeId;
  if (!takeId) { return; }
  var listEl = $('playlist-picker-list');
  if (!listEl) { return; }
  listEl.innerHTML = '<p class="muted" style="padding: 12px; text-align: center;">' + t('Loading playlists…') + '</p>';

  try {
    var res = await Promise.all([
      api('/api/playlists'),
      api('/api/takes/' + takeId + '/playlists')
    ]);
    var pls = res[0] || [];
    var tpData = res[1] || {};
    var inPlaylists = tpData.playlists || [];

    var html = '';
    pls.forEach(function (pl) {
      var inThis = inPlaylists.indexOf(pl.id) >= 0;
      html += '<div class="playlist-picker-item' + (inThis ? ' in-playlist' : '') + '" data-playlist-id="' + esc(pl.id) + '">' +
        '<div class="playlist-picker-item-left">' +
          '<input type="checkbox" class="playlist-picker-checkbox" ' + (inThis ? 'checked' : '') + ' tabindex="-1">' +
          '<div>' +
            '<span class="playlist-picker-name">' + esc(pl.name) + '</span>' +
            (pl.is_system ? ' <span class="muted" style="font-size:11px;">' + t('(Starred)') + '</span>' : '') +
          '</div>' +
        '</div>' +
        '<span class="playlist-picker-count">' + pl.count + ' ' + (pl.count === 1 ? 'song' : 'songs') + '</span>' +
      '</div>';
    });
    listEl.innerHTML = html;
  } catch (err) {
    listEl.innerHTML = '<p class="status err">' + t('Failed to load playlists.') + '</p>';
  }
}

function closePlaylistPicker() {
  State.playlistPickerTakeId = null;
  var modal = $('playlist-picker-modal');
  if (modal) { modal.classList.add('hidden'); }
}

async function togglePlaylistMembership(playlistId) {
  var takeId = State.playlistPickerTakeId;
  if (!takeId) { return; }
  try {
    var tpData = await api('/api/takes/' + takeId + '/playlists');
    var inPlaylists = (tpData && tpData.playlists) || [];
    var inThis = inPlaylists.indexOf(playlistId) >= 0;

    if (inThis) {
      await api('/api/playlists/' + playlistId + '/items/' + takeId, { method: 'DELETE' });
    } else {
      await api('/api/playlists/' + playlistId + '/items', { method: 'POST', body: JSON.stringify({ take_id: takeId }) });
    }
    loadTakes();
    loadPlaylists();
    if (State.activeView === 'playlists' && State.activePlaylistId === playlistId) {
      loadActivePlaylist();
    }
    await refreshPlaylistPicker();
  } catch (err) {
    var stat = $('playlist-picker-status');
    if (stat) { stat.textContent = t('Error updating playlist.'); }
  }
}

async function createAndAddToPlaylist() {
  var newNameEl = $('playlist-picker-new-name');
  if (!newNameEl) { return; }
  var name = newNameEl.value.trim();
  var takeId = State.playlistPickerTakeId;
  if (!name || !takeId) { return; }
  try {
    var pl = await api('/api/playlists', { method: 'POST', body: JSON.stringify({ name: name }) });
    await api('/api/playlists/' + pl.id + '/items', { method: 'POST', body: JSON.stringify({ take_id: takeId }) });
    newNameEl.value = '';
    loadTakes();
    loadPlaylists();
    await refreshPlaylistPicker();
  } catch (err) {
    var stat = $('playlist-picker-status');
    if (stat) { stat.textContent = t('Could not create playlist.'); }
  }
}

/* Edit / Create playlist modal */
function openCreatePlaylistModal() {
  State.playlistEditingId = null;
  $('playlist-edit-heading').textContent = t('New Playlist');
  $('playlist-edit-name').value = '';
  $('playlist-edit-desc').value = '';
  $('playlist-edit-status').textContent = '';
  $('playlist-edit-modal').classList.remove('hidden');
  $('playlist-edit-name').focus();
}

function openEditPlaylistModal(pl) {
  State.playlistEditingId = pl.id;
  $('playlist-edit-heading').textContent = t('Edit Playlist');
  $('playlist-edit-name').value = pl.name;
  $('playlist-edit-desc').value = pl.description || '';
  $('playlist-edit-status').textContent = '';
  $('playlist-edit-modal').classList.remove('hidden');
  $('playlist-edit-name').focus();
}

function closePlaylistEditModal() {
  State.playlistEditingId = null;
  var modal = $('playlist-edit-modal');
  if (modal) { modal.classList.add('hidden'); }
}

async function savePlaylistEdit() {
  var name = $('playlist-edit-name').value.trim();
  var desc = $('playlist-edit-desc').value.trim();
  if (!name) {
    $('playlist-edit-status').textContent = t('Please enter a name.');
    return;
  }
  try {
    if (State.playlistEditingId) {
      var updated = await api('/api/playlists/' + State.playlistEditingId, {
        method: 'PATCH',
        body: JSON.stringify({ name: name, description: desc })
      });
      State.activePlaylist = Object.assign({}, State.activePlaylist, updated);
      closePlaylistEditModal();
      loadPlaylists();
      loadActivePlaylist();
    } else {
      var created = await api('/api/playlists', {
        method: 'POST',
        body: JSON.stringify({ name: name, description: desc })
      });
      closePlaylistEditModal();
      State.activePlaylistId = created.id;
      loadPlaylists();
      loadActivePlaylist();
    }
  } catch (err) {
    $('playlist-edit-status').textContent = t('Error saving playlist.');
  }
}

async function deleteActivePlaylist() {
  var pl = State.activePlaylist;
  if (!pl || pl.is_system) { return; }
  if (await confirmModal({
    title: t('Delete playlist'),
    message: t('Delete playlist “{name}”? The tracks inside it will remain in your library.', { name: pl.name }),
    confirmText: t('Delete'),
    danger: true
  })) {
    await api('/api/playlists/' + pl.id, { method: 'DELETE' });
    State.activePlaylistId = 'liked';
    loadPlaylists();
    loadActivePlaylist();
  }
}

function wirePlaylists() {
  switchView('library');
  var btnLib = $('view-btn-library');
  if (btnLib) { btnLib.addEventListener('click', function () { switchView('library'); }); }
  var btnPl = $('view-btn-playlists');
  if (btnPl) { btnPl.addEventListener('click', function () { switchView('playlists'); }); }

  var newBtn = $('playlist-new-btn');
  if (newBtn) { newBtn.addEventListener('click', openCreatePlaylistModal); }
  var filterIn = $('playlist-filter-input');
  if (filterIn) {
    filterIn.addEventListener('input', function (e) {
      State.playlistFilter = e.target.value.trim().toLowerCase();
      paintPlaylists();
    });
  }

  var listEl = $('playlist-list');
  if (listEl) {
    listEl.addEventListener('click', function (event) {
      var item = event.target.closest('[data-playlist-id]');
      if (!item) { return; }
      selectPlaylist(item.dataset.playlistId);
    });
  }

  var playHero = $('playlist-play-hero-btn');
  if (playHero) { playHero.addEventListener('click', playActivePlaylist); }
  var shuffleHero = $('playlist-shuffle-hero-btn');
  if (shuffleHero) { shuffleHero.addEventListener('click', shuffleActivePlaylist); }
  var editHero = $('playlist-edit-hero-btn');
  if (editHero) {
    editHero.addEventListener('click', function () {
      if (State.activePlaylist) { openEditPlaylistModal(State.activePlaylist); }
    });
  }
  var delHero = $('playlist-del-hero-btn');
  if (delHero) { delHero.addEventListener('click', deleteActivePlaylist); }

  var itemsFilter = $('playlist-items-filter');
  if (itemsFilter) {
    itemsFilter.addEventListener('input', function (e) {
      clearTimeout(wirePlaylists.searchTimer);
      wirePlaylists.searchTimer = setTimeout(function () {
        State.playlistSearch = e.target.value.trim();
        loadActivePlaylist();
      }, 250);
    });
  }

  var tableEl = $('playlist-table');
  if (tableEl) {
    var thead = tableEl.querySelector('thead');
    if (thead) {
      thead.addEventListener('click', function (e) {
        var th = e.target.closest('th.sortable');
        if (th && th.dataset.sortKey) {
          toggleColumnSort(th.dataset.sortKey);
        }
      });
      thead.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') {
          var th = e.target.closest('th.sortable');
          if (th && th.dataset.sortKey) {
            e.preventDefault();
            toggleColumnSort(th.dataset.sortKey);
          }
        }
      });
    }
  }

  var heroTitle = $('playlist-title');
  if (heroTitle) {
    heroTitle.style.cursor = 'pointer';
    heroTitle.title = t('Switch to Library view');
    heroTitle.addEventListener('click', function () { switchView('library'); });
  }

  var tracksBody = $('playlist-tracks-body');
  if (tracksBody) {
    tracksBody.addEventListener('click', handlePlaylistTrackClick);
    tracksBody.addEventListener('dblclick', function (event) {
      if (event.target.closest('button, [data-act="playlist-row-play"], .row-play-overlay, .row-star-btn, .row-add-btn, .row-remove-btn')) {
        return;
      }
      var row = event.target.closest('.playlist-track-row');
      if (row && row.dataset.id) {
        openTakeInLibrary(row.dataset.id);
      }
    });
  }

  // Picker modal
  var pickClose = $('playlist-picker-close');
  if (pickClose) { pickClose.addEventListener('click', closePlaylistPicker); }
  var pickModal = $('playlist-picker-modal');
  if (pickModal) {
    pickModal.addEventListener('click', function (event) {
      if (backdropClick(event, pickModal)) { closePlaylistPicker(); }
    });
    pickModal.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopPropagation();
        closePlaylistPicker();
      }
    });
  }
  var pickList = $('playlist-picker-list');
  if (pickList) {
    pickList.addEventListener('click', function (event) {
      var item = event.target.closest('[data-playlist-id]');
      if (!item) { return; }
      togglePlaylistMembership(item.dataset.playlistId);
    });
  }
  var pickCreate = $('playlist-picker-create');
  if (pickCreate) { pickCreate.addEventListener('click', createAndAddToPlaylist); }

  // Edit modal
  var editClose = $('playlist-edit-close');
  if (editClose) { editClose.addEventListener('click', closePlaylistEditModal); }
  var editCancel = $('playlist-edit-cancel');
  if (editCancel) { editCancel.addEventListener('click', closePlaylistEditModal); }
  var editModal = $('playlist-edit-modal');
  if (editModal) {
    editModal.addEventListener('click', function (event) {
      if (backdropClick(event, editModal)) { closePlaylistEditModal(); }
    });
    editModal.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopPropagation();
        closePlaylistEditModal();
      }
    });
  }
  var editForm = $('playlist-edit-form');
  if (editForm) {
    editForm.addEventListener('submit', function (e) {
      e.preventDefault();
      savePlaylistEdit();
    });
  }
}

/* ------------------------------------------------------------------ voices
   A recorded voice: an RVC model trained from someone's singing (a corpus's songs or one recording), on the voice
   service.  Managed on its own page, opened from the menu; the editor only picks one for a take, whose render is
   then sung again in it (VOICE-PERSONA.md). */
var VOICES = { list: [], service: null, view: 'list', id: null, poll: null, pick: null, takeId: null, takeMix: {} };

function personaNameOf(id) {
  var found = VOICES.list.filter(function (v) { return v.id === id; })[0];
  return found ? found.name : '';
}

function voiceStateText(v) {
  if (v.state === 'ready') { return t('ready'); }
  if (v.state === 'failed') { return t('failed'); }
  if (v.state === 'new') { return t('not trained yet'); }
  var pct = Math.round((Number(v.progress) || 0) * 100);
  return pct ? t('training… {value}%', { value: pct }) : t('waiting to train');
}

function voiceOrigin(v) {
  if (v.origin_identity) {
    var corpus = (IDENTITIES_LIST || []).filter(function (c) { return c.id === v.origin_identity; })[0];
    return t('from the corpus {value}', { value: corpus ? corpus.name : v.origin_identity });
  }
  if (v.recordings) { return tn(v.recordings, '{n} recording', '{n} recordings'); }
  return v.state === 'new' ? t('no recordings yet') : t('imported');
}

function voiceOriginText(v) {
  return voiceOrigin(v) + (v.vocals_only ? ' · ' + t('vocals only') : '');
}

async function loadVoices() {
  try {
    var answers = await Promise.all([api('/api/voices'), api('/api/voices/service')]);
    VOICES.list = answers[0];
    VOICES.service = answers[1];
  } catch (err) {
    VOICES.list = [];
    VOICES.service = null;
  }
  paintPersonaField();
  clearTimeout(VOICES.poll);
  // Asked again while a voice trains, and while the voice service is not answering yet: on Windows it starts with the
  // app and can take a minute to load its models, after the page has already asked (it was then never asked again,
  // and the editor went without the Recorded voice field until a reload).  Every 10 s, for up to five minutes.
  var waiting = !(VOICES.service && VOICES.service.ok) && !(VOICES.service && VOICES.service.configured === false) &&
    (VOICES.serviceTries || 0) < 30;
  if (VOICES.service && VOICES.service.ok) { VOICES.serviceTries = 0; }
  if (VOICES.list.some(function (v) { return v.state === 'training'; }) || waiting) {
    if (waiting) { VOICES.serviceTries = (VOICES.serviceTries || 0) + 1; }
    VOICES.poll = setTimeout(function () {
      loadVoices().then(function () { if (voicesOpen()) { repaintVoices(); } });
    }, 10000);
  }
}

function voicesOpen() { var m = $('voices-modal'); return Boolean(m && !m.classList.contains('hidden')); }

async function openVoices() {
  if (typeof closeBrandMenu === 'function') { closeBrandMenu(); }
  var modal = $('voices-modal');
  if (!modal) { return; }
  modal.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  if (!IDENTITIES_LIST || !IDENTITIES_LIST.length) {
    try { IDENTITIES_LIST = await api('/api/identities'); } catch (err) { /* no corpora */ }
  }
  await loadVoices();
  showVoiceList();
}

function closeVoices() {
  var modal = $('voices-modal');
  if (!modal) { return; }
  modal.classList.add('hidden');
  Array.prototype.forEach.call(modal.querySelectorAll('audio'), function (audio) { audio.pause(); });
  document.body.style.overflow = '';
}

/* The poll redraws only a list, or a voice whose state moved: an open player or a half-typed form stays. */
function repaintVoices() {
  if (VOICES.view === 'list') { showVoiceList(); return; }
  if (VOICES.view === 'voice') {
    var v = VOICES.list.filter(function (x) { return x.id === VOICES.id; })[0];
    var box = $('voice-state');
    if (!v) { showVoiceList(); return; }
    if (box && box.dataset.state !== v.state) { showVoice(v.id); return; }
    if (box) { box.textContent = voiceStateText(v); }
  }
}

function voicesHead(title, back) {
  $('voices-heading').textContent = title;
  $('voices-back').classList.toggle('hidden', !back);
}

function serviceNote() {
  var s = VOICES.service;
  if (s && s.ok) { return ''; }
  return '<p class="hint bad">' + esc(s && s.running
    ? t('The voice service is missing its models: run scripts/fetch-models.sh --voice.')
    : t('The voice service is not running. Start it with the compose profile "voice" (COMPOSE_PROFILES=voice).')) + '</p>';
}

function showVoiceList() {
  VOICES.view = 'list';
  VOICES.id = null;
  voicesHead(t('Voices'), false);
  var usable = VOICES.service && VOICES.service.ok;
  $('voices-body').innerHTML =
    '<p class="identity-intro">' + t('A voice is trained from someone singing: your own recordings, or the songs of a corpus. Pick it in the editor when making a take, and the take is sung in it.') + '</p>' +
    serviceNote() +
    '<div class="row grid-toolbar">' +
      '<button id="voice-new" class="ghost"' + (usable ? '' : ' disabled') + '>' + t('New voice') + '</button>' +
      '<button id="voice-import" class="ghost" title="' + t('Add a voice someone shared: the zip from their Download voice, or an RVC model (its .zip or .rar, or its .pth and .index chosen together)') + '">' + t('Import a voice…') + '</button>' +
      '<input id="voice-filter" class="grid-filter" type="search" placeholder="' + esc(t('Filter voices…')) + '" aria-label="' + esc(t('Filter voices')) + '">' +
    '</div>' +
    // Ready-made voices: a well-trained one from elsewhere can sound better than a few minutes of singing gives.
    '<p class="hint voice-sources">' + esc(t('Ready-made voices, RVC models trained by others, can be found on sites such as {site}: Import a voice… takes the .zip or .rar as downloaded.'))
      .replace('{site}', '<a href="https://voice-models.com/" target="_blank" rel="noopener">voice-models.com</a>') + '</p>' +
    (VOICES.list.length ? '' : '<p class="muted">' + t('No voices yet.') + '</p>') +
    '<div class="identity-cards">' + VOICES.list.map(function (v) {
      var originKind = v.origin_identity ? 'corpus' : (v.recordings || v.state === 'new' ? 'own' : 'imported');
      var badgeLabel = v.state === 'new' ? t('Untrained') : (v.state === 'failed' ? t('Failed') : (originKind === 'imported' ? t('Imported') : (originKind === 'corpus' ? t('Corpus') : t('Ready'))));
      var iconSvg = originKind === 'corpus'
        ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>'
        : (originKind === 'imported'
          ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>'
          : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>');
      return '<div class="identity-card voice-card ' + esc(v.state) + '" data-voice="' + esc(v.id) + '" data-origin="' + originKind + '" data-filter="' + esc(v.name.toLowerCase()) + '">' +
        '<span class="voice-icon" aria-hidden="true">' + iconSvg + '</span>' +
        '<div class="card-main">' +
          '<div class="card-head-row">' +
            '<strong>' + esc(v.name) + '</strong>' +
            '<span class="voice-badge">' + esc(badgeLabel) + '</span>' +
          '</div>' +
          '<span class="muted">' + esc(voiceStateText(v)) + ' · ' + esc(voiceOrigin(v)) + '</span>' +
        '</div>' +
      '</div>';
    }).join('') + '</div>';
  var vFilter = $('voice-filter');
  if (vFilter) {
    vFilter.addEventListener('input', function () {
      var q = vFilter.value.trim().toLowerCase();
      Array.prototype.forEach.call($('voices-body').querySelectorAll('.voice-card[data-voice]'), function (card) {
        var hay = card.getAttribute('data-filter') || '';
        card.classList.toggle('hidden', Boolean(q && hay.indexOf(q) < 0));
      });
    });
  }
}

function showVoiceNew() {
  VOICES.view = 'new';
  voicesHead(t('New voice'), true);
  var corpora = (IDENTITIES_LIST || []).map(function (c) {
    return '<option value="' + esc(c.id) + '">' + esc(c.name) + '</option>';
  }).join('');
  $('voices-body').innerHTML =
    '<div class="identity-form">' +
      '<div class="field"><label for="vn-name">' + t('Name') + '</label><input id="vn-name" type="text" maxlength="80"></div>' +
      '<div class="field"><label for="vn-from">' + t('Trained on') + '</label><select id="vn-from">' +
        '<option value="own">' + t('My own recordings: record, upload or pick from the library') + '</option>' +
        (corpora ? '<option value="corpus">' + t('The songs of a corpus') + '</option>' : '') + '</select></div>' +
      '<div class="field hidden" id="vn-corpus-wrap"><label for="vn-corpus">' + t('Corpus') + '</label>' +
        '<select id="vn-corpus">' + corpora + '</select>' +
        '<p class="sub">' + t('The singing is shared out across the songs (Settings, Voice Training). Unless they are vocals only, each is separated again with a cleaner separator first.') + '</p>' +
        '<label class="check"><input id="vn-vocals-only" type="checkbox"> ' + t('Vocals only: the songs have no instruments, so they are not separated first') + '</label></div>' +
      '<p class="sub" id="vn-own-note">' + t('The voice is made empty: add recordings on its page, then train it.') + '</p>' +
      '<div class="row"><button id="vn-train" class="chip action">' + t('Make the voice') + '</button>' +
        '<span id="vn-status" class="status"></span></div>' +
    '</div>';
  var from = $('vn-from');
  var name = $('vn-name');
  function suggest() {
    var corpus = from.value === 'corpus';
    $('vn-corpus-wrap').classList.toggle('hidden', !corpus);
    $('vn-own-note').classList.toggle('hidden', corpus);
    $('vn-train').textContent = corpus ? t('Train') : t('Make the voice');
    if (name.dataset.edited) { return; }
    var pick = $('vn-corpus');
    name.value = corpus && pick && pick.selectedOptions[0] ? pick.selectedOptions[0].textContent + ' voice' : t('My voice');
  }
  name.addEventListener('input', function () { name.dataset.edited = '1'; });
  from.addEventListener('change', suggest);
  if ($('vn-corpus')) { $('vn-corpus').addEventListener('change', suggest); }
  suggest();
}

async function trainNewVoice() {
  var status = $('vn-status');
  var form = new FormData();
  form.append('name', $('vn-name').value.trim());
  var corpus = $('vn-from').value === 'corpus';
  if (corpus) {
    form.append('identity_id', $('vn-corpus').value);
    form.append('vocals_only', $('vn-vocals-only').checked ? 'true' : 'false');
  }
  $('vn-train').disabled = true;
  try {
    var made = await api(corpus ? '/api/voices/from-identity' : '/api/voices/own', { method: 'POST', body: form });
    await loadVoices();
    showVoice(made.id);
    if (corpus) { toast(t('Training that voice: it can take an hour, and waits for the songs ahead of it.')); }
  } catch (err) {
    $('vn-train').disabled = false;
    status.textContent = err.message;
  }
}

function levelOptions(v) {
  return [-3, 0, 3, 6].map(function (db) {
    return '<option value="' + db + '"' + (Math.round(Number(v.level_db) || 0) === db ? ' selected' : '') + '>' +
      (db > 0 ? '+' : db < 0 ? '−' : '') + Math.abs(db) + ' dB</option>';
  }).join('');
}

function backingOptions(v) {
  return [-9, -6, -3, 0].map(function (db) {
    return '<option value="' + db + '"' + (Math.round(Number(v.backing_db) || 0) === db ? ' selected' : '') + '>' +
      (db < 0 ? '−' + Math.abs(db) : '0') + ' dB</option>';
  }).join('');
}

function likenessOptions(v) {
  return [0.25, 0.5, 0.75, 1].map(function (x) {
    return '<option value="' + x + '"' + (Math.abs((Number(v.likeness) || 0.75) - x) < 0.01 ? ' selected' : '') + '>' + Math.round(x * 100) + '%</option>';
  }).join('');
}

/* At 100% Likeness the voice keeps only the sounds it learned, so words it never heard can come out garbled. */
function likenessCaution(likeness) {
  return '<p class="hint likeness-caution' + (Number(likeness) >= 1 ? '' : ' hidden') + '">' +
    esc(t('At 100%, the voice can lose the words: it sounds more like the singer, but words it never heard them sing can come out garbled.')) + '</p>';
}

function roomOptions(v) {
  var have = v.room == null ? 0.14 : Number(v.room);
  return [[0, t('Dry')], [0.14, t('Subtle')], [0.28, t('More')]].map(function (o) {
    return '<option value="' + o[0] + '"' + (Math.abs(have - o[0]) < 0.01 ? ' selected' : '') + '>' + esc(o[1]) + '</option>';
  }).join('');
}

function stepOptions(have, steps) {
  return steps.map(function (o) {
    return '<option value="' + o[0] + '"' + (Math.abs(have - o[0]) < 0.01 ? ' selected' : '') + '>' + esc(o[1]) + '</option>';
  }).join('');
}

function protectOptions(v) {
  return stepOptions(v.protect == null ? 0.33 : Number(v.protect), [[0.15, t('Kept')], [0.33, t('Balanced')], [0.5, t('Converted')]]);
}

function dynamicsOptions(v) {
  return stepOptions(v.dynamics == null ? 0.25 : Number(v.dynamics), [[0.25, t('Follow the take')], [0.5, t('Even')], [1, t("The voice's own")]]);
}

function formantOptions(v) {
  return stepOptions(v.formant == null ? 1 : Number(v.formant),
    [[0.88, t('Deeper')], [0.94, t('A little deeper')], [1, t('As sung')], [1.06, t('A little brighter')], [1.12, t('Brighter')]]);
}

function wetOptions(v) {
  return stepOptions(v.wet == null ? 1 : Number(v.wet), [[1, '100%'], [0.75, '75%'], [0.5, '50%'], [0.25, '25%']]);
}

function tailGateOptions(v) {
  var have = String(v.tail_gate || 'standard').toLowerCase();
  return [['off', t('Off')], ['gentle', t('Gentle')], ['standard', t('Standard')], ['firm', t('Firm')], ['tight', t('Tight')]].map(function (o) {
    return '<option value="' + o[0] + '"' + (have === o[0] ? ' selected' : '') + '>' + esc(o[1]) + '</option>';
  }).join('');
}

function rmvpeThredOptions(v) {
  return stepOptions(v.rmvpe_thred == null ? 0.08 : Number(v.rmvpe_thred),
    [[0.03, t('Sensitive')], [0.08, t('Balanced')], [0.14, t('Strict')], [0.22, t('Very strict')]]);
}

function f0FloorOptions(v) {
  return stepOptions(v.f0_floor == null ? 75 : Number(v.f0_floor),
    [[50, '50 Hz'], [75, '75 Hz'], [95, '95 Hz'], [115, '115 Hz'], [140, '140 Hz']]);
}

function brightnessOptions(v) {
  var on = v.brightness == null ? true : Boolean(Number(v.brightness));
  return '<option value="1"' + (on ? ' selected' : '') + '>' + esc(t('Auto')) + '</option>' +
    '<option value="0"' + (on ? '' : ' selected') + '>' + esc(t('Off')) + '</option>';
}

/* A voice's settings as controls, the same on the Voices page and in the editor.  `id` gives each an id (the page);
   otherwise each carries data-mix with its field (the editor). */
function voiceTitle(field) {
  switch (field) {
    case 'level_db': return t("The converted vocal against the rendered one's level in the mix");
    case 'backing_db': return t('The backing under the converted vocal');
    case 'likeness': return t("How closely it keeps to the singer's own sounds: higher sounds more like them, and can sound more processed");
    case 'room': return t('A short room under the converted vocal, so it sits in the mix rather than on top of it');
    case 'brightness': return t("Auto lifts the converted vocal's upper range to match the rendered one's; Off leaves it as converted");
    case 'protect': return t("How far breaths and consonants keep the rendered vocal's sounds: kept, they stay clear but carry a trace of it; converted, they can tear");
    case 'dynamics': return t("Whose loudness the vocal follows from phrase to phrase: the take's, as rendered, or the voice's own swells");
    case 'formant': return t('The size of the voice, its pitch kept: deeper sounds larger, brighter smaller');
    case 'wet': return t('How much of the vocal the voice sings; the rest is the rendered vocal it was made from');
    case 'tail_gate': return t('Softly fades quiet reverb tails and bleed at phrase endings before and after voice conversion: raise to Firm or Tight to reduce end-of-line groans');
    case 'rmvpe_thred': return t('How confident the pitch tracker must be before singing a frame as a pitched note: stricter values treat uncertain tails as unvoiced');
    case 'f0_floor': return t("Lowest sung pitch: notes below this frequency are treated as unvoiced to prevent low sub-octave groans at phrase endings");
    default: return '';
  }
}

function voiceControls(v, ids) {
  var rows = [
    ['octave', t('Octave'), octaveOptions(v), 'voice-octave'],
    ['level_db', ids ? t('Vocal level') : t('Vocal'), levelOptions(v), 'voice-level'],
    ['backing_db', ids ? t('Instrument level') : t('Instruments'), backingOptions(v), 'voice-backing'],
    ['likeness', t('Likeness'), likenessOptions(v), 'voice-likeness'],
    ['room', t('Room'), roomOptions(v), 'voice-room'],
    ['brightness', t('Brightness'), brightnessOptions(v), 'voice-brightness'],
    ['protect', t('Breaths and consonants'), protectOptions(v), 'voice-protect'],
    ['dynamics', t('Dynamics'), dynamicsOptions(v), 'voice-dynamics'],
    ['formant', t('Formant'), formantOptions(v), 'voice-formant'],
    ['wet', t('Blend'), wetOptions(v), 'voice-wet'],
    ['tail_gate', t('Tail gate'), tailGateOptions(v), 'voice-tail-gate'],
    ['rmvpe_thred', t('Voicing'), rmvpeThredOptions(v), 'voice-rmvpe-thred'],
    ['f0_floor', t('Pitch floor'), f0FloorOptions(v), 'voice-f0-floor'],
  ];
  return rows.map(function (r) {
    var title = voiceTitle(r[0]) ? ' title="' + esc(voiceTitle(r[0])) + '"' : '';
    return '<label' + title + '>' + r[1] + ' <select ' + (ids ? 'id="' + r[3] + '"' : 'data-mix="' + r[0] + '"') + '>' + r[2] + '</select></label>';
  }).join('');
}

function octaveOptions(v) {
  return [-1, 0, 1].map(function (o) {
    return '<option value="' + o + '"' + ((v.octave || 0) === o ? ' selected' : '') + '>' + (o > 0 ? '+1' : o < 0 ? '−1' : '0') + '</option>';
  }).join('');
}

async function showVoice(id) {
  var v = VOICES.list.filter(function (x) { return x.id === id; })[0];
  if (!v) { showVoiceList(); return; }
  VOICES.view = 'voice';
  VOICES.id = id;
  voicesHead(v.name, true);
  var ready = v.state === 'ready';
  var usable = VOICES.service && VOICES.service.ok;
  var why = v.state === 'failed' && v.error && !/^made before voices/.test(v.error)
    ? '<p class="hint bad">' + esc(t('Training failed: {value}', { value: tr(v.error) })) + '</p>' : '';
  $('voices-body').innerHTML =
    '<p><span id="voice-state" data-state="' + esc(v.state) + '">' + esc(voiceStateText(v)) + '</span> · ' + esc(voiceOriginText(v)) + '</p>' +
    why + serviceNote() +
    (ready ?
      '<div class="row voice-settings">' + voiceControls(v, true) + '</div>' + likenessCaution(v.likeness) +
      (v.has_index === false ?
        '<p class="hint voice-no-index">' + t('This voice has no index, so Likeness has nothing to draw on.') +
        ' <button id="voice-add-index" class="ghost compact">' + t('Add its index…') + '</button></p>' : '')
      : '') +
    (v.origin_identity ? '' :
      '<h4>' + t('Recordings') + ' <span class="muted" id="voice-rec-total"></span></h4>' +
      '<div id="voice-recordings" class="muted">…</div>' +
      '<div class="row">' +
        '<button id="voice-rec-record" class="ghost">' + t('Record…') + '</button>' +
        '<button id="voice-rec-upload" class="ghost">' + t('Upload…') + '</button>' +
        '<button id="voice-rec-library" class="ghost">' + t('From the library…') + '</button>' +
      '</div><div id="voice-library-pick" class="hidden"></div>') +
    '<div id="voice-heard"></div>' +
    '<div class="row identity-actions">' +
      '<button id="voice-rename" class="ghost">' + t('Rename') + '</button>' +
      '<button id="voice-regen" class="' + (ready ? 'ghost' : 'chip action') + '"' + (usable && v.state !== 'training' ? '' : ' disabled') + '>' + (ready ? t('Train again') : t('Train')) + '</button>' +
      (ready ? '<button id="voice-export" class="ghost">' + t('Download voice') + '</button>' : '') +
      '<button id="voice-delete" class="ghost danger">' + t('Delete') + '</button>' +
    '</div>';
  paintVoiceHeard(id);
  if (!v.origin_identity) { paintVoiceRecordings(id); }
}

/* A voice's recordings: its own (recorded here or uploaded) and library recordings it points at.  Each says whether
   it is a voice alone, or a song the service separates first. */
async function paintVoiceRecordings(id) {
  var box = $('voice-recordings');
  var list;
  try { list = await api('/api/voices/' + id + '/recordings'); } catch (err) { list = []; }
  if (!box || VOICES.id !== id) { return; }
  VOICES.recordings = list;
  var seconds = list.reduce(function (sum, r) { return sum + (r.missing ? 0 : Number(r.seconds) || 0); }, 0);
  var wanted = Number(setting('voice.minutes', '10')) || 0;
  var total = $('voice-rec-total');
  if (total) {
    total.textContent = list.length ? (wanted ? t('{have} of {want} minutes', { have: (seconds / 60).toFixed(1), want: wanted })
      : t('{have} minutes', { have: (seconds / 60).toFixed(1) })) : '';
  }
  var from = { recorded: t('recorded here'), uploaded: t('uploaded') };
  box.classList.toggle('muted', !list.length);
  box.innerHTML = list.length ? list.map(function (r) {
    var where = r.kind === 'library' ? t('from the library') : from[r.kind] || '';
    var length = r.seconds ? Math.floor(r.seconds / 60) + ':' + String(Math.round(r.seconds % 60)).padStart(2, '0') : '';
    return '<div class="voice-rec-row' + (r.missing ? ' missing' : '') + '" data-rec="' + esc(r.id) + '">' +
      '<span class="voice-rec-title">' + esc(r.title || '') + '<span class="muted"> · ' + esc(where) +
        (length ? ' · ' + length : '') + (r.missing ? ' · ' + esc(t('missing: deleted from the library')) : '') + '</span></span>' +
      (r.url ? '<audio controls preload="none" src="' + esc(r.url) + '"></audio>' : '') +
      '<label class="check" title="' + esc(t('A voice alone is used as it is; a song is separated first')) + '"><input type="checkbox" data-rec-vocals' +
        (r.vocals_only ? ' checked' : '') + (r.kind === 'recorded' ? ' disabled' : '') + '> ' + t('vocals only') + '</label>' +
      '<button class="ghost compact" data-rec-remove title="' + esc(r.kind === 'library' ? t('Out of this voice; the recording stays in the library') : t('Delete this recording')) + '">×</button>' +
    '</div>';
  }).join('') : t('No recordings yet. Record yourself singing, upload recordings, or pick ones from the library. About ten minutes of singing across your range is plenty.');
}

async function uploadVoiceFiles(id, files, kind) {
  var form = new FormData();
  Array.prototype.forEach.call(files, function (file) { form.append('files', file, file.name || 'recording.wav'); });
  form.append('kind', kind);
  await api('/api/voices/' + id + '/recordings', { method: 'POST', body: form });
  await loadVoices();
  if (VOICES.id === id) { paintVoiceRecordings(id); repaintVoiceOrigin(id); }
}

function repaintVoiceOrigin(id) {
  var v = VOICES.list.filter(function (x) { return x.id === id; })[0];
  var state = $('voice-state');
  if (v && state && state.nextSibling) { state.nextSibling.textContent = ' · ' + voiceOriginText(v); }
}

async function showVoiceLibraryPick(id) {
  var box = $('voice-library-pick');
  if (!box) { return; }
  if (!box.classList.contains('hidden')) { box.classList.add('hidden'); return; }
  var sources = [];
  try { sources = await api('/api/sources'); } catch (err) { sources = []; }
  var have = (VOICES.recordings || []).map(function (r) { return r.source_id; });
  sources = sources.filter(function (src) { return have.indexOf(src.id) < 0 && !src.instrument; });
  // Ones sung with the recorder first: a voice alone, the best a voice can learn from.
  sources.sort(function (a, b) { return (b.origin === 'recording') - (a.origin === 'recording') || b.created_at - a.created_at; });
  box.innerHTML = sources.length ? '<div class="voice-library-list">' + sources.map(function (src) {
    return '<div class="voice-rec-row"><span class="voice-rec-title">' + esc(src.title || src.filename || '') +
      '<span class="muted"> · ' + esc(src.origin === 'recording' ? t('sung with the recorder') : t('a song')) + '</span></span>' +
      '<audio controls preload="none" src="/api/sources/' + encodeURIComponent(src.id) + '/audio"></audio>' +
      '<button class="ghost compact" data-lib-add="' + esc(src.id) + '">' + t('Add') + '</button></div>';
  }).join('') + '</div>' : '<p class="muted">' + t('No recordings in the library that this voice does not have.') + '</p>';
  box.classList.remove('hidden');
}

/* The built-in recorder, lent to a voice: its takes are added to the voice instead of becoming a cover's recording. */
function recordForVoice(id) {
  if (!window.Recorder) { toast(t('The recorder is not available.')); return; }
  window.Recorder.target = {
    label: t('Add to voice'),
    save: async function (blob, title) {
      await uploadVoiceFiles(id, [new File([blob], (title || 'Recorded') + '.wav', { type: 'audio/wav' })], 'recorded');
    }
  };
  window.Recorder.openModal();
}

async function paintVoiceHeard(id) {
  var box = $('voice-heard');
  var heard;
  try { heard = await api('/api/voices/' + id + '/heard'); } catch (err) { heard = {}; }
  if (!box || VOICES.id !== id) { return; }
  function list(part, label) {
    var names = heard[part] || [];
    if (!names.length) { return ''; }
    return '<details><summary>' + esc(label) + ' (' + names.length + ')</summary>' + names.map(function (name) {
      return '<div class="voice-heard-row"><span>' + esc(name) + '</span><audio controls preload="none" src="/api/voices/' +
        encodeURIComponent(id) + '/heard/' + part + '/' + encodeURIComponent(name) + '"></audio></div>';
    }).join('') + '</details>';
  }
  var html = list('vocals', t('Each song’s separated vocal')) + list('excerpts', t('The excerpts it trained on'));
  box.innerHTML = html ? '<h4>' + t('What it learned from') + '</h4>' + html : '';
}

async function voiceChange(field, value) {
  var body = {};
  body[field] = String(value);
  var changed = await api('/api/voices/' + VOICES.id, { method: 'PATCH', body: new URLSearchParams(body) });
  VOICES.list = VOICES.list.map(function (v) { return v.id === changed.id ? changed : v; });
  return changed;
}

async function voicesClick(event) {
  var target = event.target;
  var card = target.closest('[data-voice]');
  if (card) { showVoice(card.dataset.voice); return; }
  if (target.closest('#voice-new')) { showVoiceNew(); return; }
  if (target.closest('#voice-import')) { importVoiceFile(); return; }
  if (target.closest('#voice-add-index')) { addVoiceIndex(VOICES.id); return; }
  if (target.closest('#vn-train')) { await trainNewVoice(); return; }
  if (target.closest('#voice-rec-record')) { recordForVoice(VOICES.id); return; }
  if (target.closest('#voice-rec-upload')) {
    var picker = document.createElement('input');
    picker.type = 'file';
    picker.accept = 'audio/*';
    picker.multiple = true;
    var forVoice = VOICES.id;
    picker.addEventListener('change', function () {
      if (picker.files && picker.files.length) {
        uploadVoiceFiles(forVoice, picker.files, 'uploaded').catch(function (err) { toast(err.message); });
      }
    });
    picker.click();
    return;
  }
  if (target.closest('#voice-rec-library')) { await showVoiceLibraryPick(VOICES.id); return; }
  var libAdd = target.closest('[data-lib-add]');
  if (libAdd) {
    await api('/api/voices/' + VOICES.id + '/recordings/library', { method: 'POST', body: JSON.stringify({ source_id: libAdd.dataset.libAdd }) });
    libAdd.closest('.voice-rec-row').remove();
    await loadVoices();
    paintVoiceRecordings(VOICES.id);
    repaintVoiceOrigin(VOICES.id);
    return;
  }
  var recRow = target.closest('[data-rec]');
  if (recRow && target.closest('[data-rec-remove]')) {
    await api('/api/voices/' + VOICES.id + '/recordings/' + recRow.dataset.rec, { method: 'DELETE' });
    await loadVoices();
    paintVoiceRecordings(VOICES.id);
    repaintVoiceOrigin(VOICES.id);
    return;
  }
  var id = VOICES.id;
  var v = VOICES.list.filter(function (x) { return x.id === id; })[0];
  if (!v) { return; }
  if (target.closest('#voice-rename')) {
    var name = await confirmModal({ title: t('Rename'), message: t('What is this voice called?'), input: true,
                                    defaultValue: v.name, confirmText: t('OK') });
    if (name === null || !name.trim()) { return; }
    await voiceChange('name', name.trim());
    showVoice(id);
    return;
  }
  if (target.closest('#voice-regen')) {
    await api('/api/voices/' + id + '/regenerate', { method: 'POST' });
    await loadVoices();
    showVoice(id);
    toast(t('Training that voice: it can take an hour, and waits for the songs ahead of it.'));
    return;
  }
  if (target.closest('#voice-export')) { window.location.href = '/api/voices/' + id + '/export'; return; }
  if (target.closest('#voice-delete')) {
    var sure = await confirmModal({ title: t('Delete'), message: t('Delete the voice {value}? Takes already sung in it keep their audio.', { value: v.name }),
                                    confirmText: t('Delete'), danger: true });
    if (!sure) { return; }
    await api('/api/voices/' + id, { method: 'DELETE' });
    await loadVoices();
    showVoiceList();
  }
}

function importVoiceFile() {
  var input = document.createElement('input');
  input.type = 'file';
  input.accept = '.zip,.rar,.pth,.index';
  input.multiple = true;      // an RVC model's .pth and .index, chosen together
  input.addEventListener('change', async function () {
    var files = input.files ? Array.prototype.slice.call(input.files) : [];
    if (!files.length) { return; }
    var form = new FormData();
    files.forEach(function (file) { form.append('file', file, file.name); });
    try {
      var made = await api('/api/voices/import', { method: 'POST', body: form });
      await loadVoices();
      showVoice(made.id);
      toast(t('Imported the voice {value}.', { value: made.name }));
    } catch (err) {
      toast(err && err.message ? err.message : t('That file is not a voice model.'));
    }
  });
  input.click();
}


/* An index for a voice imported from its .pth alone: what Likeness draws on. */
function addVoiceIndex(id) {
  var input = document.createElement('input');
  input.type = 'file';
  input.accept = '.index';
  input.addEventListener('change', async function () {
    var file = input.files && input.files[0];
    if (!file) { return; }
    var form = new FormData();
    form.append('file', file, file.name);
    try {
      await api('/api/voices/' + encodeURIComponent(id) + '/index', { method: 'POST', body: form });
      await loadVoices();
      if (VOICES.view === 'voice' && VOICES.id === id) { showVoice(id); }
      toast(t('Added the index.'));
    } catch (err) {
      toast(err && err.message ? err.message : t('That .index is not a voice index.'));
    }
  });
  input.click();
}


/* The editor's Recorded voice: a pick for the take, and the take's own octave, levels and likeness, which start
   from the voice's defaults (set on the Voices page).  Ready voices only; hidden without the service. */
function pickedVoiceMix() {
  var v = VOICES.list.filter(function (x) { return x.id === VOICES.pick; })[0];
  if (!v) { return null; }
  return Object.assign(voiceDefaults(v), VOICES.takeMix || {});
}

function voiceDefaults(v) {
  return { octave: v.octave, level_db: v.level_db, backing_db: v.backing_db, likeness: v.likeness,
           room: v.room == null ? 0.14 : v.room, brightness: v.brightness == null ? 1 : v.brightness,
           protect: v.protect == null ? 0.33 : v.protect, dynamics: v.dynamics == null ? 0.25 : v.dynamics,
           formant: v.formant == null ? 1 : v.formant, wet: v.wet == null ? 1 : v.wet,
           tail_gate: v.tail_gate || 'standard', rmvpe_thred: v.rmvpe_thred == null ? 0.08 : v.rmvpe_thred,
           f0_floor: v.f0_floor == null ? 75 : v.f0_floor };
}

/* What a new take or a render sends: the editor's settings for the picked voice, or null with none picked. */
function voiceMixWanted() {
  return VOICES.pick ? pickedVoiceMix() : null;
}

/* One row in the editor: a button naming the take's voice (or None), which opens to the voice picker and the take's
   own settings for it.  The button is marked when the take's settings differ from the voice's defaults. */
function closePersonaPicker() {
  var menu = $('persona-picker-menu');
  var btn = $('persona-picker-btn');
  if (!menu || !btn) { return; }
  menu.classList.add('hidden');
  btn.setAttribute('aria-expanded', 'false');
}

function paintPersonaPickerMenu(byName) {
  var menu = $('persona-picker-menu');
  if (!menu) { return; }
  var list = byName || VOICES.list.filter(function (v) { return v.state === 'ready'; }).sort(function (a, b) {
    return String(a.name).localeCompare(String(b.name), undefined, { sensitivity: 'base', numeric: true });
  });
  var words = (State.personaFilter || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
  var searching = words.length > 0;
  var chosen = VOICES.pick || '';
  var rowsHtml = '';
  if (!searching) {
    rowsHtml += '<div class="picker-none-wrap">' +
      '<div class="source-picker-item is-none' + (!chosen ? ' selected' : '') + '" role="option" data-voice-pick="">' +
        '<span class="source-item-title">' + esc(t('None')) + '</span>' + (!chosen ? PICKER_CHECK_SVG : '') +
      '</div></div>';
  }
  var shown = 0;
  list.forEach(function (v) {
    var originKind = v.origin_identity ? 'corpus' : (v.recordings ? 'own' : 'imported');
    var badgeLabel = originKind === 'corpus' ? t('Corpus') : (originKind === 'imported' ? t('Imported') : t('Own'));
    var hay = (String(v.name || '') + ' ' + badgeLabel + ' ' + originKind).toLowerCase();
    if (searching && !words.every(function (w) { return hay.indexOf(w) >= 0; })) { return; }
    shown++;
    var isSel = v.id === chosen;
    rowsHtml += '<div class="source-picker-item' + (isSel ? ' selected' : '') + '" role="option" data-voice-pick="' + esc(v.id) + '">' +
      '<span class="source-item-title">' + esc(v.name) + '</span>' +
      '<span class="kind-pill kind-' + originKind + '">' + esc(badgeLabel) + '</span>' +
      (isSel ? PICKER_CHECK_SVG : '') +
    '</div>';
  });
  if (searching && !shown) {
    rowsHtml = '<div class="style-picker-empty muted">' + esc(t('No matching voices')) + '</div>';
  }
  var listEl = menu.querySelector('.voice-picker-list');
  if (!$('persona-filter') || !listEl) {
    menu.innerHTML =
      '<div class="picker-search-bar"><div class="picker-search-field">' + PICKER_SEARCH_SVG +
        '<input type="search" id="persona-filter" placeholder="' + esc(t('Search voices…')) + '" aria-label="' + esc(t('Search voices…')) + '" autocomplete="off" value="' + esc(State.personaFilter || '') + '" />' +
      '</div></div>' +
      '<div class="picker-scroll voice-picker-list" role="listbox">' + rowsHtml + '</div>';
  } else {
    listEl.innerHTML = rowsHtml;
  }
}

function openPersonaPicker() {
  var menu = $('persona-picker-menu');
  var btn = $('persona-picker-btn');
  if (!menu || !btn) { return; }
  closeSourcePicker();
  closeStylePicker();
  closeLoraPicker();
  State.personaFilter = '';
  if ($('persona-filter')) { $('persona-filter').value = ''; }
  paintPersonaPickerMenu();
  var box = btn.getBoundingClientRect();
  var panel = btn.closest('.panel');
  var bounds = panel ? panel.getBoundingClientRect() : { top: 0, bottom: window.innerHeight };
  var below = Math.min(bounds.bottom, window.innerHeight) - box.bottom;
  var above = box.top - Math.max(bounds.top, 0);
  var up = above > below && below < 260;
  menu.classList.toggle('up', up);
  menu.style.maxHeight = Math.max(180, Math.min(340, (up ? above : below) - 12)) + 'px';
  menu.classList.remove('hidden');
  btn.setAttribute('aria-expanded', 'true');
  var selected = menu.querySelector('.selected');
  if (selected) { selected.scrollIntoView({ block: 'nearest' }); }
  if ($('persona-filter')) { $('persona-filter').focus({ preventScroll: true }); }
}

function paintPersonaField() {
  var host = $('persona-field');
  if (!host) { return; }
  var ready = VOICES.list.filter(function (v) { return v.state === 'ready'; });
  // An instrumental has no vocal to sing in a voice.
  var usable = Boolean(VOICES.service && VOICES.service.ok && ready.length) && State.mode !== 'inst';
  host.classList.toggle('hidden', !usable);
  if (!usable) {
    if (typeof AUD !== 'undefined' && AUD.playing) { auditionStop(); }
    return;
  }
  if (VOICES.pick && !ready.some(function (v) { return v.id === VOICES.pick; })) { VOICES.pick = null; }
  // By name, as a reader looks for one, whatever order they were made in.
  var byName = ready.slice().sort(function (a, b) {
    return String(a.name).localeCompare(String(b.name), undefined, { sensitivity: 'base', numeric: true });
  });
  var options = ['<option value="">' + esc(t('None')) + '</option>'].concat(byName.map(function (v) {
    return '<option value="' + esc(v.id) + '">' + esc(v.name) + '</option>';
  }));
  var picked = ready.filter(function (v) { return v.id === VOICES.pick; })[0];
  var mix = pickedVoiceMix();
  var own = picked ? voiceDefaults(picked) : {};
  var changed = mix && Object.keys(own).some(function (k) {
    if (mix[k] == null) { return false; }
    return k === 'tail_gate' ? String(mix[k]) !== String(own[k]) : Number(mix[k]) !== Number(own[k]);
  });
  // The picker is the field itself; with a voice picked, a button beside it opens the take's settings for it.
  // The native select stays hidden as the source of truth, mirroring the Style LoRA picker.
  host.innerHTML = '<label for="persona-picker-btn">' + t('Recorded voice') + '</label>' +
    '<div class="voice-pick-row">' +
      '<select id="persona-select" class="hidden" title="' + esc(t('The recorded voice for this take')) + '">' + options.join('') + '</select>' +
      '<div class="source-picker voice-picker" id="persona-picker">' +
        '<button type="button" class="source-picker-btn" id="persona-picker-btn" aria-haspopup="listbox" aria-expanded="false" title="' + esc(t('The recorded voice for this take')) + '">' +
          '<span id="persona-picker-label" class="source-picker-label">' + esc(picked ? picked.name : t('None')) + '</span>' +
          PICKER_CHEV_SVG +
        '</button>' +
        '<div id="persona-picker-menu" class="source-picker-menu voice-picker-menu hidden" role="listbox"></div>' +
      '</div>' +
      (picked ? '<button type="button" id="persona-toggle" class="voice-toggle' + (changed ? ' changed' : '') + '" aria-expanded="' + (VOICES.open ? 'true' : 'false') + '"' +
        ' title="' + esc(t("This take's settings for the voice")) + '">' +
        '<span class="voice-toggle-name">' + esc(t('Settings')) + '</span>' +
        (changed ? '<span class="voice-toggle-note">' + esc(t('own settings')) + '</span>' : '') +
        '<span class="voice-toggle-caret" aria-hidden="true">▾</span></button>' : '') +
    '</div>' +
    (picked ? '<div id="persona-panel" class="voice-panel' + (VOICES.open ? '' : ' hidden') + '">' +
      '<div class="voice-mix">' + voiceControls(mix, false) + '</div>' + likenessCaution(mix.likeness) + auditionRow() +
    '</div>' : '');
  if ($('persona-toggle')) {
    $('persona-toggle').addEventListener('click', function () {
      VOICES.open = !VOICES.open;
      if (!VOICES.open && AUD.playing) { auditionStop(); }
      if (VOICES.open && !AUD.playing) { AUD.loops = null; }    // a loop of your own added since shows up
      paintPersonaField();
    });
  }
  var select = $('persona-select');
  select.value = VOICES.pick || '';
  select.addEventListener('change', function () {
    VOICES.pick = select.value || null;
    VOICES.takeMix = {};          // another voice starts from its own defaults
    AUD.wetKey = '';
    if (!VOICES.pick && AUD.playing) { auditionStop(); }
    paintPersonaField();
  });
  var pBtn = $('persona-picker-btn');
  var pMenu = $('persona-picker-menu');
  if (pBtn && pMenu) {
    pBtn.addEventListener('click', function (event) {
      event.stopPropagation();
      if (pMenu.classList.contains('hidden')) { openPersonaPicker(); } else { closePersonaPicker(); }
    });
    pMenu.addEventListener('input', function (event) {
      if (event.target.id !== 'persona-filter') { return; }
      State.personaFilter = event.target.value;
      paintPersonaPickerMenu(byName);
    });
    pMenu.addEventListener('keydown', function (event) {
      if (event.target.id !== 'persona-filter') { return; }
      if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); closePersonaPicker(); return; }
      if (event.key !== 'Enter') { return; }
      event.preventDefault();
      var first = pMenu.querySelector('.voice-picker-list [data-voice-pick]:not([data-voice-pick=""])');
      if (first) { first.click(); }
    });
    pMenu.addEventListener('click', function (event) {
      event.stopPropagation();
      if (event.target.closest('#persona-filter')) { return; }
      var item = event.target.closest('[data-voice-pick]');
      if (item) {
        closePersonaPicker();
        select.value = item.dataset.voicePick;
        select.dispatchEvent(new Event('change'));
      }
    });
  }
  wireAudition(host);
  Array.prototype.forEach.call(host.querySelectorAll('[data-mix]'), function (control) {
    control.addEventListener('change', function () {
      VOICES.takeMix = Object.assign({}, VOICES.takeMix || {});
      var k = control.dataset.mix;
      VOICES.takeMix[k] = k === 'tail_gate' ? String(control.value) : Number(control.value);
      paintPersonaField();
      var again = host.querySelector('[data-mix="' + control.dataset.mix + '"]');
      if (again) { again.focus(); }
    });
  });
}

/* Hear it: the picked voice singing a short loop with the editor's settings, played round and round while they
   change.  The voice service sings the loop (the wet half, in under a second once the voice is loaded); the page plays
   the loop itself as the dry half, so Blend moves at once.  Only the newest request is played: a change made while
   one is out is asked for when it comes back. */
var AUD = { ctx: null, playing: false, loop: 'male', loops: null, dry: {}, wetBuf: null, wetKey: '', wantKey: '',
            busy: false, again: false, start: 0, nodes: null, state: '', keepOpen: false };

function auditionRow() {
  var loops = AUD.loops || [];
  if (!loops.length) {
    if (!AUD.loops) { auditionLoops().then(function (got) { if (got.length) { paintPersonaField(); } }); }
    return '';
  }
  return '<div class="voice-audition row">' +
      '<button type="button" id="audition-play" class="ghost' + (AUD.playing ? ' on' : '') + '" title="' +
        esc(t('Hear the voice sing a short loop with these settings, while you change them')) + '">' +
        esc(AUD.playing ? t('Stop') : t('Hear it')) + '</button>' +
      '<select id="audition-loop" title="' + esc(t('The loop the voice sings. Your own go in the voice-loops folder of your library')) + '">' + loops.map(function (l) {
        var name = l.own ? l.name : (l.id === 'female' ? t('A woman singing') : t('A man singing'));   // your own by file name
        return '<option value="' + esc(l.id) + '"' + (l.id === AUD.loop ? ' selected' : '') + '>' + esc(name) + '</option>';
      }).join('') + '</select>' +
      '<span id="audition-state" class="muted">' + esc(AUD.state) + '</span>' +
      '<button type="button" id="voice-keep" class="ghost" title="' + esc(t('Keep these settings as a voice of their own, on the same model')) + '">' +
        esc(t('Save as a new voice…')) + '</button>' +
    '</div>' +
    '<div id="voice-keep-form" class="row' + (AUD.keepOpen ? '' : ' hidden') + '">' +
      '<input id="voice-keep-name" maxlength="80" placeholder="' + esc(t('Name of the new voice')) + '">' +
      '<button type="button" id="voice-keep-save" class="chip action">' + esc(t('Save')) + '</button>' +
    '</div>';
}

async function auditionLoops() {
  if (AUD.loops) { return AUD.loops; }
  try { AUD.loops = await api('/api/voices/loops'); } catch (err) { AUD.loops = []; }
  return AUD.loops;
}

function auditionSay(text) {
  AUD.state = text || '';
  var el = $('audition-state');
  if (el) { el.textContent = AUD.state; }
}

function wireAudition(host) {
  var play = host.querySelector('#audition-play');
  if (play) { play.addEventListener('click', function () { if (AUD.playing) { auditionStop(); } else { auditionStart(); } }); }
  var loop = host.querySelector('#audition-loop');
  if (loop) {
    loop.addEventListener('change', function () {
      AUD.loop = loop.value;
      AUD.wetKey = '';
      if (AUD.playing) { auditionStop(); auditionStart(); }
    });
  }
  var keep = host.querySelector('#voice-keep');
  if (keep) {
    keep.addEventListener('click', function () {
      AUD.keepOpen = !AUD.keepOpen;
      var form = $('voice-keep-form');
      if (form) { form.classList.toggle('hidden', !AUD.keepOpen); }
      var name = $('voice-keep-name');
      if (AUD.keepOpen && name) { name.focus(); }
    });
  }
  var save = host.querySelector('#voice-keep-save');
  if (save) { save.addEventListener('click', function () { keepAsVoice().catch(function (err) { toast(err.message); }); }); }
  if (AUD.playing) { auditionRefresh(); }
}

function auditionKey(mix) {
  return [VOICES.pick, AUD.loop, mix.octave, mix.likeness, mix.protect, mix.dynamics, mix.room, mix.brightness,
          mix.formant, mix.tail_gate, mix.rmvpe_thred, mix.f0_floor].join('|');
}

async function auditionDry(loop) {
  if (AUD.dry[loop]) { return AUD.dry[loop]; }
  var found = (AUD.loops || []).filter(function (l) { return l.id === loop; })[0];
  if (!found) { throw new Error(t('There is no such loop.')); }
  var data = await (await fetch(found.url)).arrayBuffer();
  AUD.dry[loop] = await AUD.ctx.decodeAudioData(data);
  return AUD.dry[loop];
}

async function auditionStart() {
  if (!VOICES.pick) { return; }
  var Context = window.AudioContext || window.webkitAudioContext;
  if (!AUD.ctx) { AUD.ctx = new Context(); }
  if (AUD.ctx.state === 'suspended') { await AUD.ctx.resume(); }
  AUD.playing = true;
  paintPersonaField();
  auditionRefresh();
}

function auditionStop() {
  AUD.playing = false;
  AUD.wantKey = '';
  if (AUD.nodes) {
    AUD.nodes.forEach(function (node) { try { node.stop(); } catch (err) { /* not started */ } });
    AUD.nodes = null;
  }
  auditionSay('');
  var play = $('audition-play');
  if (play) { play.textContent = t('Hear it'); play.classList.remove('on'); }
}

/* Blend at once, from the page: the voice's share of the vocal, the rest the loop as sung. */
function auditionGains(wet) {
  if (!AUD.gains) { return; }
  var share = wet == null ? 1 : Number(wet);
  AUD.gains.wet.gain.value = share;
  AUD.gains.dry.gain.value = 1 - share;
}

async function auditionRefresh() {
  if (!AUD.playing || !VOICES.pick) { return; }
  var mix = pickedVoiceMix();
  if (!mix) { auditionStop(); return; }
  auditionGains(mix.wet);
  var key = auditionKey(mix);
  if (key === AUD.wetKey) {
    // Started again with nothing changed since it was last heard: the voice's take is still here, so play it.
    if (!AUD.nodes && AUD.wetBuf && AUD.dry[AUD.loop]) { auditionPlay(AUD.dry[AUD.loop], AUD.wetBuf); auditionSay(''); }
    return;
  }
  if (key === AUD.wantKey) { return; }
  if (AUD.busy) { AUD.again = true; return; }
  AUD.busy = true;
  AUD.wantKey = key;
  auditionSay(AUD.wetBuf && AUD.nodes ? t('Changing…') : t('Loading the voice…'));
  try {
    var dry = await auditionDry(AUD.loop);
    var response = await fetch('/api/voices/' + encodeURIComponent(VOICES.pick) + '/audition', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ loop: AUD.loop, octave: mix.octave, likeness: mix.likeness, protect: mix.protect,
                             dynamics: mix.dynamics, room: mix.room, brightness: Number(mix.brightness), formant: mix.formant,
                             tail_gate: mix.tail_gate || 'standard', rmvpe_thred: Number(mix.rmvpe_thred == null ? 0.08 : mix.rmvpe_thred),
                             f0_floor: Number(mix.f0_floor == null ? 75 : mix.f0_floor) }) });
    if (!response.ok) {
      var detail = '';
      try { detail = (await response.json()).detail || ''; } catch (err) { /* not JSON */ }
      throw new Error(detail ? tr(String(detail)) : t('The voice could not be heard.'));
    }
    var wet = await AUD.ctx.decodeAudioData(await response.arrayBuffer());
    if (AUD.playing && key === AUD.wantKey) {
      AUD.wetBuf = wet;
      AUD.wetKey = key;
      auditionPlay(dry, wet);
      auditionSay('');
    }
  } catch (err) {
    AUD.wantKey = '';
    auditionSay(err.message);
  } finally {
    AUD.busy = false;
    if (AUD.again) { AUD.again = false; auditionRefresh(); }
  }
}

/* Both halves round and round, the same length, the new wet half taking over where the loop has got to. */
function auditionPlay(dry, wet) {
  var ctx = AUD.ctx;
  var length = Math.min(dry.duration, wet.duration);
  var at = AUD.nodes ? (ctx.currentTime - AUD.start) % length : 0;
  if (AUD.nodes) { AUD.nodes.forEach(function (node) { try { node.stop(); } catch (err) { /* ended */ } }); }
  if (!AUD.gains) {
    AUD.gains = { wet: ctx.createGain(), dry: ctx.createGain() };
    AUD.gains.wet.connect(ctx.destination);
    AUD.gains.dry.connect(ctx.destination);
  }
  var mix = pickedVoiceMix();
  auditionGains(mix ? mix.wet : 1);
  AUD.nodes = [[dry, AUD.gains.dry], [wet, AUD.gains.wet]].map(function (pair) {
    var source = ctx.createBufferSource();
    source.buffer = pair[0];
    source.loop = true;
    source.loopStart = 0;
    source.loopEnd = length;
    source.connect(pair[1]);
    source.start(ctx.currentTime + 0.02, at);
    return source;
  });
  AUD.start = ctx.currentTime + 0.02 - at;
}

/* What was heard, kept: a new voice on the same model with these settings as its own, picked for the take. */
async function keepAsVoice() {
  var mix = pickedVoiceMix();
  if (!mix) { return; }
  var name = ($('voice-keep-name') && $('voice-keep-name').value || '').trim();
  var made = await api('/api/voices/' + encodeURIComponent(VOICES.pick) + '/copy', {
    method: 'POST', body: JSON.stringify({ name: name, settings: mix }) });
  AUD.keepOpen = false;
  await loadVoices();
  VOICES.pick = made.id;
  VOICES.takeMix = {};
  AUD.wetKey = '';
  paintPersonaField();
  toast(t('Saved the voice {value}.', { value: made.name }));
}

/* The editor shows the voice of the take open in it, with the take's own settings, or none. */
function setPersonaFromTake(take) {
  if (take && take.id && take.id === VOICES.takeId) { return; }
  VOICES.takeId = take && take.id;
  VOICES.pick = (take && take.voice_id) || null;
  AUD.keepOpen = false;
  var mix = {};
  try { mix = take && take.voice_mix ? (typeof take.voice_mix === 'string' ? JSON.parse(take.voice_mix) : take.voice_mix) : {}; } catch (err) { mix = {}; }
  VOICES.takeMix = mix || {};
  paintPersonaField();
}

/* A new take starts with no recorded voice, like no style LoRA. */
function clearPersonaPick() {
  AUD.keepOpen = false;
  VOICES.pick = null;
  VOICES.takeId = null;
  VOICES.takeMix = {};
  paintPersonaField();
}

function installPersonaField() {
  var vocal = $('vocal-field');
  if (!vocal || $('persona-field')) { return; }
  var holder = document.createElement('div');
  holder.className = 'field hidden';
  holder.id = 'persona-field';
  vocal.parentNode.insertBefore(holder, vocal.nextSibling);
}

function wireVoices() {
  var menu = $('menu-voices');
  if (menu) { menu.addEventListener('click', function (event) { event.stopPropagation(); openVoices(); }); }
  var close = $('voices-close');
  if (close) { close.addEventListener('click', closeVoices); }
  var back = $('voices-back');
  if (back) { back.addEventListener('click', showVoiceList); }
  var body = $('voices-body');
  if (body) {
    body.addEventListener('play', function (event) {   // one recording heard at a time
      Array.prototype.forEach.call(body.querySelectorAll('audio'), function (a) { if (a !== event.target) { a.pause(); } });
    }, true);
    body.addEventListener('click', function (event) {
      voicesClick(event).catch(function (err) { toast(err.message); });
    });
    body.addEventListener('change', function (event) {
      var row = event.target.matches('[data-rec-vocals]') && event.target.closest('[data-rec]');
      if (row) {
        api('/api/voices/' + VOICES.id + '/recordings/' + row.dataset.rec, { method: 'PATCH',
          body: new URLSearchParams({ vocals_only: event.target.checked ? 'true' : 'false' }) }).catch(function (err) { toast(err.message); });
        return;
      }
      var field = { 'voice-octave': 'octave', 'voice-level': 'level_db', 'voice-likeness': 'likeness', 'voice-backing': 'backing_db',
                    'voice-room': 'room', 'voice-brightness': 'brightness', 'voice-protect': 'protect',
                    'voice-dynamics': 'dynamics', 'voice-formant': 'formant', 'voice-wet': 'wet',
                    'voice-tail-gate': 'tail_gate', 'voice-rmvpe-thred': 'rmvpe_thred', 'voice-f0-floor': 'f0_floor' }[event.target.id] || null;
      if (field === 'likeness') {
        var caution = body.querySelector('.likeness-caution');
        if (caution) { caution.classList.toggle('hidden', Number(event.target.value) < 1); }
      }
      if (field) { voiceChange(field, event.target.value).catch(function (err) { toast(err.message); }); }
    });
  }
  document.addEventListener('keydown', function (event) {
    var over = ['confirm-modal', 'recorder-modal'].some(function (m) { return $(m) && !$(m).classList.contains('hidden'); });
    if (event.key === 'Escape' && voicesOpen() && !over) {
      closeVoices();
    }
  });
  installPersonaField();
  loadVoices();   // the editor's picker, and the take details name a take's voice
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', wireVoices);
} else {
  wireVoices();
}
