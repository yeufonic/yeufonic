/* ============================================================================
   Artwork Studio — fine-tune prompt control, provider selection, interactive
   text overlay, upload, and history for a take's cover art (hotkey: A).
   ============================================================================ */
(function () {
  'use strict';

  var _I18N = window.I18N || { t: function (k) { return k; }, tr: function (k) { return k; } };
  var t = _I18N.t;
  var tn = _I18N.tn || function (n, one, other) { return (n === 1 ? one : other).replace('{n}', n); };
  var tr = _I18N.tr;

  function escHtml(s) {
    if (typeof window.esc === 'function') { return window.esc(s); }
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function readSetting(key, fallback) {
    if (typeof window.setting === 'function') { return window.setting(key, fallback); }
    var s = window.State && window.State.settings ? window.State.settings : {};
    var v = s[key];
    return (v === undefined || v === null || v === '') ? fallback : v;
  }

  function findTake(id) {
    if (!id) { return null; }
    if (typeof window.takeById === 'function') {
      var found = window.takeById(id);
      if (found) { return found; }
    }
    var takes = (window.State && window.State.takes) || [];
    for (var i = 0; i < takes.length; i++) {
      if (takes[i].id === id) { return takes[i]; }
    }
    return null;
  }

  function cleanSongTitle(raw) {
    var base = String(raw || '').split(' \u00b7 ')[0].trim();
    if (!base || base.toLowerCase() === 'untitled') { return ''; }
    return base;
  }

  var MAX_KEY = 'yeufonic.artMax';
  var ART_STATES = {
    queued: t('Waiting its turn…'),
    writing: t('Writing prompt…'),
    drawing: t('Drawing…'),
    cutting: t('Finishing…')
  };

  var FONT_OPTIONS = [
    { id: 'serif', label: t('Classic Serif'), family: 'Georgia, "Times New Roman", serif', italic: false },
    { id: 'sans', label: t('Modern Sans'), family: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif', italic: false },
    { id: 'geometric', label: t('Geometric'), family: '"Trebuchet MS", "Segoe UI", sans-serif', italic: false },
    { id: 'poster', label: t('Poster Condensed'), family: 'Impact, "Arial Narrow", "Helvetica Neue", sans-serif', italic: false },
    { id: 'editorial', label: t('Editorial Serif'), family: '"Palatino Linotype", "Book Antiqua", Palatino, serif', italic: false },
    { id: 'mono', label: t('Typewriter Mono'), family: 'ui-monospace, "Cascadia Code", "Courier New", monospace', italic: false },
    { id: 'italicserif', label: t('Italic Serif'), family: 'Georgia, "Times New Roman", serif', italic: true }
  ];

  var SWATCHES = ['#e8c56b', '#f5f0e6', '#ffffff', '#18181c', '#e14c5a', '#93c5fd'];

  var ANCHOR_POINTS = [
    { id: 'tl', x: 0.08, y: 0.13, align: 'left', label: t('Top left') },
    { id: 'tc', x: 0.50, y: 0.13, align: 'center', label: t('Top centre') },
    { id: 'tr', x: 0.92, y: 0.13, align: 'right', label: t('Top right') },
    { id: 'ml', x: 0.08, y: 0.50, align: 'left', label: t('Middle left') },
    { id: 'mc', x: 0.50, y: 0.50, align: 'center', label: t('Centre') },
    { id: 'mr', x: 0.92, y: 0.50, align: 'right', label: t('Middle right') },
    { id: 'bl', x: 0.08, y: 0.87, align: 'left', label: t('Bottom left') },
    { id: 'bc', x: 0.50, y: 0.87, align: 'center', label: t('Bottom centre') },
    { id: 'br', x: 0.92, y: 0.87, align: 'right', label: t('Bottom right') }
  ];

  var _layerSeq = 1;
  function nextLayerId() {
    _layerSeq += 1;
    return 'layer-' + Date.now().toString(36) + '-' + _layerSeq;
  }

  function makeLayer(overrides) {
    return Object.assign({
      id: nextLayerId(),
      name: t('Text'),
      text: '',
      visible: true,
      x: 0.50,
      y: 0.14,
      align: 'center',
      font: 'serif',
      size: 74,
      bold: false,
      italic: false,
      uppercase: true,
      letterSpacing: 3,
      color: '#e8c56b',
      opacity: 100,
      shadow: 'soft',
      outline: 'none',
      outlineColor: '#0c0c10',
      backing: 'none'
    }, overrides || {});
  }

  /* The cover's text is a Title line and an Artist line, always there as the Text tab's first two tabs (empty text
     draws nothing), and any further lines (role 'extra').  An overlay saved before the roles existed takes them by
     order: its first layer is the title, its second the artist. */
  var LAYOUT_KINDS = ['classic', 'sleeve', 'minimal'];

  function textOf(layer) { return String((layer && layer.text) || ''); }

  function roleLayer(ov, role) {
    for (var i = 0; i < ov.layers.length; i++) {
      if (ov.layers[i].role === role) { return ov.layers[i]; }
    }
    return null;
  }

  /* The artist line for a title: its lettering, smaller, just below it (above it on the lower half of the cover);
     where a layout puts it, kind says. */
  function artistFor(title, kind) {
    var size = kind === 'sleeve' ? 24 : Math.max(18, Math.round((Number(title.size) || 74) * 0.5));
    var gap = ((Number(title.size) || 74) * 0.6 + size * 0.6) / 1024 + 0.01;
    var y = kind === 'sleeve' ? 0.962 : (title.y < 0.5 ? title.y + gap : title.y - gap);
    return makeLayer({
      role: 'artist',
      name: t('Artist'),
      text: '',
      x: title.x, y: Number(Math.max(0.03, Math.min(0.97, y)).toFixed(4)), align: title.align,
      font: title.font, size: size, bold: title.bold, italic: title.italic, uppercase: title.uppercase,
      letterSpacing: title.letterSpacing, color: title.color, opacity: title.opacity, shadow: title.shadow,
      outline: title.outline, outlineColor: title.outlineColor, backing: 'none'
    });
  }

  function ensureRoles(ov) {
    var layers = ov.layers;
    var title = roleLayer(ov, 'title');
    if (!title) {
      title = layers.filter(function (l) { return !l.role; })[0] || null;
      if (title) { title.role = 'title'; } else { title = makeLayer({ role: 'title', text: '' }); }
    }
    var artist = roleLayer(ov, 'artist');
    if (!artist) {
      artist = layers.filter(function (l) { return !l.role; })[0] || null;
      if (artist) { artist.role = 'artist'; } else { artist = artistFor(title, ov.layout); }
    }
    title.name = t('Title');
    artist.name = t('Artist');
    var extras = layers.filter(function (l) { return l !== title && l !== artist; });
    extras.forEach(function (l) { l.role = 'extra'; });
    ov.layers = [title, artist].concat(extras);
    return ov;
  }

  function emptyOverlay() {
    return ensureRoles({ border: 'none', layers: [], layout: null, layouts: {} });
  }

  function cloneLayers(list) {
    return (Array.isArray(list) ? list : []).map(function (l) {
      return Object.assign({}, makeLayer(), l, { id: l.id || nextLayerId() });
    });
  }

  function cleanBorder(b) { return b === 'offwhite' || b === 'dark' ? b : 'none'; }

  function cloneOverlay(ov) {
    if (!ov || typeof ov !== 'object') { return emptyOverlay(); }
    // How each quick layout was last left (its border and its title and artist lines), so going back to one finds
    // it as it was, not as the layout starts.
    var layouts = {};
    if (ov.layouts && typeof ov.layouts === 'object') {
      LAYOUT_KINDS.forEach(function (k) {
        var v = ov.layouts[k];
        if (v && typeof v === 'object') { layouts[k] = { border: cleanBorder(v.border), layers: cloneLayers(v.layers) }; }
      });
    }
    return ensureRoles({
      border: cleanBorder(ov.border),
      layers: cloneLayers(ov.layers),
      layout: LAYOUT_KINDS.indexOf(ov.layout) >= 0 ? ov.layout : null,
      layouts: layouts
    });
  }

  function hasAnyText(ov) {
    return ov.layers.some(function (l) { return textOf(l).trim().length > 0; });
  }

  /* What an empty Title or Artist line is offered: the take's title, or the artist last typed on any cover. */
  function suggestedText(layer) {
    if (layer.role === 'title') { return cleanSongTitle(S.take && S.take.title) || ''; }
    if (layer.role === 'artist') { return readLastArtist(); }
    return '';
  }

  var LAST_ARTIST_KEY = 'yeufonic.art.lastArtist';
  function readLastArtist() {
    try { return localStorage.getItem(LAST_ARTIST_KEY) || ''; } catch (err) { return ''; }
  }
  function writeLastArtist(val) {
    try { if (val) { localStorage.setItem(LAST_ARTIST_KEY, val); } } catch (err) { /* ignore */ }
  }

  var S = {
    open: false,
    maximized: false,
    takeId: null,
    take: null,
    art: null,
    tab: 'prompt',
    uploadsFilter: 'take',
    promptMode: 'guided',
    guided: {
      useDefaultStyle: true,
      includeTitle: true,
      includeSongStyle: true,
      includeLyrics: true,
      artStyle: '',
      direction: '',
      titleOnCover: 'off',
      titleText: '',
      sleeveWear: 'auto'
    },
    direct: {
      prompt: '',
      titleOnCover: 'off',
      titleText: '',
      sleeveWear: 'off',
      cutOut: true
    },
    model: {
      describer: 'auto',
      llmModel: '',
      llmModels: [],
      llmModelsStatus: '',
      drawer: 'auto',
      kleinModel: '4b',
      imageModel: '',
      seed: '',
      cutOut: true
    },
    overlay: null,
    activeLayerId: null,
    previewBaseOnly: false,
    overlayDirty: false,
    showPromptUsed: false,
    drafting: false,
    savingOverlay: false,
    overlaySaveFailed: false,
    uploading: false,
    restoringHistory: false,
    imgNonce: 0,
    pollTimer: null,
    baseImage: null,
    baseImageUrl: '',
    baseImageLoaded: false,
    baseImageWaiting: false,
    layerBoxes: [],
    drag: null,
    notice: null,
    pendingHistDel: null,
    histSig: '',
    closing: false
  };

  S.overlay = emptyOverlay();

  function readMaximizedPref() {
    try { return localStorage.getItem(MAX_KEY) === '1'; } catch (err) { return false; }
  }

  function writeMaximizedPref(val) {
    try { localStorage.setItem(MAX_KEY, val ? '1' : '0'); } catch (err) { /* ignore */ }
  }

  /* A message at the top of the sidebar.  Errors stay until something replaces them; anything else fades
     after a few seconds unless opts.sticky (work still under way).  opts.action adds a button, e.g. Undo. */
  var noticeTimer = 0;
  function setNotice(text, kind, opts) {
    opts = opts || {};
    clearTimeout(noticeTimer);
    S.notice = text ? { text: text, kind: kind || 'info', action: opts.action || null } : null;
    paintNotice();
    if (S.notice && S.notice.kind !== 'bad' && !opts.sticky) {
      var shown = S.notice;
      noticeTimer = setTimeout(function () {
        if (S.notice === shown) { setNotice(null); }
      }, shown.action ? 9000 : 4500);
    }
  }

  function paintNotice() {
    var el = document.getElementById('art-studio-notice');
    if (!el) { return; }
    if (!S.notice || !S.notice.text) {
      el.textContent = '';
      el.className = 'art-notice hidden';
      return;
    }
    el.className = 'art-notice ' + (S.notice.kind || 'info');
    el.innerHTML = '<span class="art-notice-text">' + escHtml(S.notice.text) + '</span>' +
      (S.notice.action ? '<button type="button" class="art-notice-act">' + escHtml(S.notice.action.label) + '</button>' : '');
    var act = el.querySelector('.art-notice-act');
    if (act) {
      var action = S.notice.action;
      act.addEventListener('click', function () {
        setNotice(null);
        action.run();
      });
    }
  }

  /* Say what just happened, with an Undo button that runs undoFn. */
  function offerUndo(text, undoFn) {
    setNotice(text, 'good', { action: { label: t('Undo'), run: undoFn } });
  }

  function snapshotOverlay() {
    return {
      overlay: JSON.parse(JSON.stringify(S.overlay)),
      activeLayerId: S.activeLayerId
    };
  }

  function restoreOverlaySnapshot(snap) {
    S.overlay = snap.overlay;
    S.activeLayerId = snap.activeLayerId;
    S.previewBaseOnly = false;
    markOverlayDirty();
    renderCanvas();
    paintTopActions();
    paintSidebar();
    paintFooterActions();
    paintStageChrome();
  }

  /* Text on the cover that would be lost: edited and not saved, and either showing or replacing saved text. */
  function overlayUnsaved() {
    return Boolean(S.overlayDirty && (hasActiveOverlay() || (S.art && S.art.overlay)));
  }

  /* Ask before an action throws away unsaved text; resolves true to go ahead. */
  async function okToDropOverlay(confirmText) {
    if (!overlayUnsaved()) { return true; }
    var msg = t('The text you put on this cover has not been saved. It will be lost.');
    if (typeof window.confirmModal !== 'function') { return window.confirm(msg); }
    return Boolean(await window.confirmModal({
      title: t('Unsaved text on the cover'),
      message: msg,
      confirmText: confirmText || t('Discard text'),
      cancelText: t('Keep editing'),
      danger: true
    }));
  }

  /* ------------------------------------------------------------ the text, saved onto the cover as it changes */
  var OVERLAY_SAVE_DELAY = 800;
  var overlaySaveTimer = 0;
  var overlayEditSeq = 0;
  var overlaySaving = null;

  /* Every change to the text or the border comes here: the cover follows the editor a moment later. */
  function markOverlayDirty() {
    S.overlayDirty = true;
    S.overlaySaveFailed = false;
    overlayEditSeq += 1;
    scheduleOverlaySave();
    syncApplyButton();
  }

  /* Use on other takes is always there when the space has other takes, and usable once this cover has text: typing
     does not repaint the panel (the box keeps its focus), so the button follows the text here. */
  function syncApplyButton() {
    var b = document.getElementById('art-btn-apply-open');
    if (!b) { return; }
    var has = hasAnyText(S.overlay);
    b.disabled = !has;
    b.title = has ? '' : t('Put text on this cover first');
  }

  function cancelOverlaySave() {
    if (overlaySaveTimer) {
      clearTimeout(overlaySaveTimer);
      overlaySaveTimer = 0;
    }
  }

  function scheduleOverlaySave(delay) {
    cancelOverlaySave();
    if (!S.overlayDirty) { return; }
    overlaySaveTimer = setTimeout(function () {
      overlaySaveTimer = 0;
      saveOverlayNow();
    }, delay == null ? OVERLAY_SAVE_DELAY : delay);
  }

  /* Not while a picture is being made (the poll saves when it lands), mid-drag (the drop saves), or while the
     picture under the text is still loading (its load saves). */
  function overlaySaveBlocked() {
    return !S.open || !S.takeId || isBusyState(S.art && S.art.state) || Boolean(S.drag) || S.baseImageWaiting;
  }

  /* Text laid out before the take had a picture, and a picture there now without it (made or uploaded since, the
     studio perhaps closed): the studio puts the text on when it opens. */
  function layoutWaiting(art) {
    return Boolean(art && art.has && !art.has_base && art.overlay &&
      (art.overlay.layers || []).some(function (l) { return l && l.visible !== false && String(l.text || '').trim(); }));
  }

  /* The cover as saved: repaint what shows it, but not a text box being typed in. */
  function takeSavedArt(art) {
    var prevV = S.art ? S.art.v : null;
    var hadBase = Boolean(S.art && S.art.has_base);
    S.art = art || null;
    if (!art || art.v !== prevV || Boolean(art.has_base) !== hadBase) { loadBaseImageForTake(); }
    paintHeaderStatus();
    paintTopActions();
    paintStageChrome();
    paintHistory();
    if (art && isBusyState(art.state) && S.open && !S.pollTimer) { schedulePolling(); }
    if (art && Boolean(art.has_base) !== hadBase && S.tab === 'text') {
      // The Revert button comes and goes with the saved text.
      var body = document.getElementById('art-sidebar-body');
      var el = document.activeElement;
      if (!(body && el && body.contains(el) && /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName))) { paintSidebar(); }
    }
  }

  function saveOverlayNow() {
    if (overlaySaving) { return overlaySaving; }
    if (!S.overlayDirty || overlaySaveBlocked()) { return Promise.resolve(); }
    var tid = S.takeId;
    var seq = overlayEditSeq;
    var url = '/api/takes/' + encodeURIComponent(tid);
    var saved = S.art || {};
    var req;
    if (!hasAnyText(S.overlay) && S.overlay.border === 'none') {
      // No text left: the cover goes back to its clean picture rather than a copy of it.
      if (!(saved.has_base || saved.overlay)) {
        S.overlayDirty = false;
        return Promise.resolve();
      }
      req = window.api(url + '/art/overlay', { method: 'DELETE' });
    } else if (!saved.has && !(S.baseImage && S.baseImageLoaded)) {
      // No picture under the text (blank, or the default background): the layout is kept for the take, and goes
      // onto the picture when one comes.  A cover of text alone would be a see-through square, and would go among
      // the previous covers as if it were a picture.
      req = window.api(url + '/art/layout', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ overlay: S.overlay })
      });
    } else {
      // Both taken now, as the editor shows them; the request goes after.
      // A take with no picture of its own (blank, or showing the cover of the take it is inside) sends the picture
      // under the text too, kept as the clean image: otherwise the next save would letter over its own text.
      var layout = JSON.stringify(S.overlay);
      var parts = [exportComposedBlob(), saved.has ? Promise.resolve(null) : exportComposedBlob(true)];
      req = Promise.all(parts).then(function (blobs) {
        var fd = new FormData();
        fd.append('image', blobs[0], 'artwork.png');
        if (blobs[1]) { fd.append('base', blobs[1], 'base.png'); }
        fd.append('overlay', layout);
        return window.api(url + '/art/compose', { method: 'POST', body: fd });
      });
    }
    S.savingOverlay = true;
    paintFooterActions();
    overlaySaving = req.then(function (art) {
      if (S.takeId !== tid) { return refreshTakesAndSync(); }
      if (overlayEditSeq === seq) { S.overlayDirty = false; }
      if (S.overlaySaveFailed && S.notice && S.notice.kind === 'bad') { setNotice(null); }
      S.overlaySaveFailed = false;
      takeSavedArt(art);
      return refreshTakesAndSync();
    }).catch(function (err) {
      if (S.takeId === tid) {
        S.overlaySaveFailed = true;
        setNotice(err.message || t('Could not save text overlay.'), 'bad');
      }
    }).then(function () {
      overlaySaving = null;
      S.savingOverlay = false;
      paintSidebarTabs();
      paintFooterActions();
      if (S.takeId === tid && S.overlayDirty && !S.overlaySaveFailed) { scheduleOverlaySave(); }
    });
    return overlaySaving;
  }

  /* Before anything that replaces the cover or leaves it: put the text on it now. */
  async function flushOverlaySave() {
    cancelOverlaySave();
    if (overlaySaving) {
      await overlaySaving;
      cancelOverlaySave();
    }
    if (S.overlayDirty && !overlaySaveBlocked()) { await saveOverlayNow(); }
  }

  function isBusyState(state) {
    return Boolean(state && ART_STATES[state]);
  }

  function activeLayer() {
    if (!S.overlay.layers.length) { return null; }
    for (var i = 0; i < S.overlay.layers.length; i++) {
      if (S.overlay.layers[i].id === S.activeLayerId) { return S.overlay.layers[i]; }
    }
    return S.overlay.layers[0];
  }

  function hasActiveOverlay() {
    return S.overlay.border !== 'none' || S.overlay.layers.some(function (l) {
      return l.visible !== false && String(l.text || '').trim().length > 0;
    });
  }

  function noGeneratorReason() {
    var choice = S.model.drawer || 'auto';
    if (choice === 'local') { return t('The drawing model for this PC is not installed.'); }
    if (choice === 'external') { return t('The external image model is not set up in Settings.'); }
    return t('No image generator is set up yet.');
  }

  function canDrawNow() {
    var caps = (S.art && S.art.capabilities) || {};
    var drawerChoice = S.model.drawer || 'auto';
    if (drawerChoice === 'local') {
      return Boolean(caps.local_ready || (window.State && window.State.klein && (window.State.klein.installed || []).length));
    }
    if (drawerChoice === 'external') {
      return Boolean(caps.external_configured);
    }
    return Boolean(
      caps.local_ready ||
      caps.external_image_ready ||
      (window.State && (window.State.canDraw || window.State.picturesPossible))
    );
  }

  function initDefaultsFromTake(take) {
    var title = cleanSongTitle(take && take.title);
    S.tab = 'prompt';
    S.promptMode = 'guided';
    S.guided = {
      useDefaultStyle: true,
      includeTitle: true,
      includeSongStyle: true,
      includeLyrics: Boolean((take && take.lyrics || '').trim()),
      artStyle: '',
      direction: '',
      titleOnCover: readSetting('art.title', 'off') === 'on' ? 'auto' : 'off',
      titleText: title,
      sleeveWear: 'auto'
    };
    S.direct = {
      prompt: '',
      titleOnCover: 'off',
      titleText: title,
      sleeveWear: 'off',
      cutOut: true
    };
    S.model = {
      describer: readSetting('art.words', 'auto'),
      llmModel: readSetting('llm.model', ''),
      llmModels: (window.State && Array.isArray(window.State.llmModels)) ? window.State.llmModels.slice() : [],
      llmModelsStatus: '',
      drawer: readSetting('art.drawer', 'auto'),
      kleinModel: readSetting('art.klein', '4b'),
      imageModel: readSetting('art.model', ''),
      seed: '',
      cutOut: true
    };
    S.overlay = emptyOverlay();
    S.activeLayerId = null;
    S.previewBaseOnly = false;
    S.overlayDirty = false;
    S.overlaySaveFailed = false;
    cancelOverlaySave();
    S.applyOpen = false;
    S.applying = false;
    S.applySel = {};
    S.showPromptUsed = false;
    S.drafting = false;
    S.savingOverlay = false;
    S.uploading = false;
    S.restoringHistory = false;
    S.notice = null;
  }

  function hydrateOptions(opts) {
    if (!opts || typeof opts !== 'object') { return; }
    if (opts.mode === 'direct' || opts.mode === 'guided') {
      S.promptMode = opts.mode;
    }
    if (opts.mode === 'direct') {
      if (typeof opts.prompt === 'string') { S.direct.prompt = opts.prompt; }
      if (opts.title_on_cover) { S.direct.titleOnCover = opts.title_on_cover; }
      if (typeof opts.title_text === 'string') { S.direct.titleText = opts.title_text; }
      if (opts.sleeve_wear) { S.direct.sleeveWear = opts.sleeve_wear; }
      if (typeof opts.cut_out === 'boolean') { S.direct.cutOut = opts.cut_out; S.model.cutOut = opts.cut_out; }
    } else {
      if (typeof opts.use_default_style === 'boolean') { S.guided.useDefaultStyle = opts.use_default_style; }
      if (typeof opts.include_title === 'boolean') { S.guided.includeTitle = opts.include_title; }
      if (typeof opts.include_song_style === 'boolean') { S.guided.includeSongStyle = opts.include_song_style; }
      if (typeof opts.include_lyrics === 'boolean') { S.guided.includeLyrics = opts.include_lyrics; }
      if (typeof opts.style === 'string') { S.guided.artStyle = opts.style; }
      // Older choices could pair the default toggle with a typed style; the typed style is what was meant.
      if (S.guided.artStyle.trim() && S.guided.artStyle.trim() !== defaultStyleText()) { S.guided.useDefaultStyle = false; }
      if (S.guided.useDefaultStyle) { S.guided.artStyle = ''; }
      if (typeof opts.prompt === 'string') { S.guided.direction = opts.prompt; }
      if (opts.title_on_cover) { S.guided.titleOnCover = opts.title_on_cover; }
      if (typeof opts.title_text === 'string') { S.guided.titleText = opts.title_text; }
      if (opts.sleeve_wear) { S.guided.sleeveWear = opts.sleeve_wear; }
      if (typeof opts.cut_out === 'boolean') { S.model.cutOut = opts.cut_out; }
    }
    if (opts.describer) { S.model.describer = opts.describer; }
    if (typeof opts.llm_model === 'string') { S.model.llmModel = opts.llm_model; }
    if (opts.drawer) { S.model.drawer = opts.drawer; }
    if (opts.klein_model) { S.model.kleinModel = opts.klein_model; }
    if (typeof opts.image_model === 'string') { S.model.imageModel = opts.image_model; }
  }

  /* The style a picture gets when the default is on: Settings' art style, else the built-in one. */
  function defaultStyleText() {
    var caps = (S.art && S.art.capabilities) || {};
    return String(caps.settings_art_style || readSetting('art.style', '') || caps.default_art_style || '').trim();
  }

  function defaultStyleIsBuiltIn() {
    var caps = (S.art && S.art.capabilities) || {};
    return !caps.default_art_style || defaultStyleText() === String(caps.default_art_style).trim();
  }

  function extractPromptBody(wordsText) {
    var raw = String(wordsText || '').trim();
    if (!raw) { return ''; }
    return raw.replace(/\n\n\(Described by [\s\S]*?\)\s*$/, '').trim();
  }

  function extractAttribution(wordsText) {
    var raw = String(wordsText || '').trim();
    var m = raw.match(/\((Described by [^)]+)\)\s*$/);
    if (m) { return m[1]; }
    if (raw === 'Uploaded image.') { return t('Uploaded image'); }
    return '';
  }

  function loadBaseImageForTake() {
    var take = S.take;
    var art = S.art;
    var url = '';
    if (art && art.has) {
      url = '/api/takes/' + encodeURIComponent(S.takeId) + '/art.png?base=1&v=' +
        encodeURIComponent((art.v || 0) + '_' + (art.has_base ? 1 : 0) + '_' + (S.imgNonce || 0));
    } else if (take && take.art && !(art && art.plain)) {
      // Another take's cover, shown here (this one is inside it).  Never with the default background, which shows
      // none: the library's take.art may still be the picture just taken away.
      url = take.art;
    }
    if (!url) {
      S.baseImage = null;
      S.baseImageUrl = '';
      S.baseImageLoaded = false;
      S.baseImageWaiting = false;
      renderCanvas();
      paintTopActions();
      paintFooterActions();
      return;
    }
    if (S.baseImageUrl === url && S.baseImageLoaded) {
      renderCanvas();
      paintTopActions();
      paintFooterActions();
      return;
    }
    // The picture already shown stays until the new one has loaded, so the canvas doesn't blink on each save;
    // the text is not saved onto it meanwhile (baseImageWaiting).
    S.baseImageUrl = url;
    S.baseImageWaiting = true;
    var img = new Image();
    img.onload = function () {
      if (S.baseImageUrl !== url) { return; }
      S.baseImage = img;
      S.baseImageLoaded = true;
      S.baseImageWaiting = false;
      renderCanvas();
      paintTopActions();
      paintFooterActions();
      if (S.overlayDirty) { scheduleOverlaySave(); }
    };
    img.onerror = function () {
      if (S.baseImageUrl !== url) { return; }
      S.baseImage = null;
      S.baseImageLoaded = false;
      S.baseImageWaiting = false;
      renderCanvas();
      paintTopActions();
      paintFooterActions();
      if (S.overlayDirty) { scheduleOverlaySave(); }
    };
    img.src = url;
  }

  function applyArtInfo(art, opts) {
    opts = opts || {};
    var prevV = S.art ? S.art.v : null;
    var prevHas = S.art ? S.art.has : false;
    var prevHasBase = S.art ? S.art.has_base : false;
    S.art = art || null;

    if (art && art.capabilities) {
      if (!S.model.llmModel && art.capabilities.active_llm_model) {
        S.model.llmModel = art.capabilities.active_llm_model;
      }
    }

    if (opts.initial && art) {
      var savedOpts = art.options || (art.meta && art.meta.options) || null;
      if (savedOpts) {
        hydrateOptions(savedOpts);
      } else if (art.prompt) {
        S.promptMode = 'direct';
        S.direct.prompt = art.prompt;
      } else if (art.style && art.style.trim() !== defaultStyleText()) {
        // A style typed for this take's last picture (not just the Settings one): show it as its own.
        S.guided.artStyle = art.style;
        S.guided.useDefaultStyle = false;
      }
      S.overlay = cloneOverlay(art.overlay);
      S.activeLayerId = S.overlay.layers.length ? S.overlay.layers[0].id : null;
      S.overlayDirty = false;
    } else if (opts.syncOverlay && art) {
      S.overlay = cloneOverlay(art.overlay);
      S.activeLayerId = S.overlay.layers.length ? S.overlay.layers[0].id : null;
      S.overlayDirty = false;
    }

    if (opts.initial || !art || art.v !== prevV || art.has !== prevHas || art.has_base !== prevHasBase) {
      loadBaseImageForTake();
    }
    // A picture being made, however it was asked for, is watched until it lands.
    if (art && isBusyState(art.state) && S.open && !S.pollTimer) { schedulePolling(); }
    if (S.pendingTab) {
      if (S.pendingTab === 'animate' && S.art && S.art.has && window.ArtAnimate) { S.tab = 'animate'; }
      else if (S.pendingTab === 'animate') { setNotice(t('Make or add a picture first: the video starts from it.'), 'info'); }
      else if (S.pendingTab === 'prompt' || S.pendingTab === 'text' || S.pendingTab === 'model') { S.tab = S.pendingTab; }
      S.pendingTab = null;
    }
    paintHeaderStatus();
    paintTopActions();
    paintSidebar();
    paintFooterActions();
    paintStageChrome();
    paintHistory();
  }

  /* ------------------------------------------------------------ payload builders */
  function buildGeneratePayload(forceGuided) {
    var mode = forceGuided ? 'guided' : S.promptMode;
    var payload = {
      mode: mode,
      describer: S.model.describer || 'auto',
      drawer: S.model.drawer || 'auto',
      klein_model: S.model.kleinModel || '4b',
      cut_out: Boolean(S.model.cutOut)
    };
    if (S.model.describer === 'external' && S.model.llmModel.trim()) {
      payload.llm_model = S.model.llmModel.trim();
    }
    if (S.model.imageModel.trim()) {
      payload.image_model = S.model.imageModel.trim();
    }
    var rawSeed = String(S.model.seed || '').trim();
    if (rawSeed !== '' && /^\d+$/.test(rawSeed)) {
      payload.seed = Math.min(2147483647, Math.max(0, parseInt(rawSeed, 10)));
    }
    if (mode === 'direct') {
      payload.direct = true;
      payload.prompt = S.direct.prompt || '';
      payload.title_on_cover = S.direct.titleOnCover || 'off';
      payload.title_text = S.direct.titleText || '';
      payload.sleeve_wear = S.direct.sleeveWear || 'off';
    } else {
      payload.use_default_style = Boolean(S.guided.useDefaultStyle);
      payload.include_title = Boolean(S.guided.includeTitle);
      payload.include_song_style = Boolean(S.guided.includeSongStyle);
      payload.include_lyrics = Boolean(S.guided.includeLyrics);
      var styleVal = (S.guided.artStyle || '').trim();
      if (!S.guided.useDefaultStyle && styleVal) {
        payload.style = styleVal;
      }
      if ((S.guided.direction || '').trim()) {
        payload.prompt = S.guided.direction.trim();
      }
      payload.title_on_cover = S.guided.titleOnCover || 'off';
      payload.title_text = S.guided.titleText || '';
      payload.sleeve_wear = S.guided.sleeveWear || 'auto';
    }
    return payload;
  }

  /* What the full view's Make a new picture sends while the studio is open on its take: the studio's own settings
     (title in the picture, sleeve wear, prompt writer, image generator, seed…), not Settings' defaults.  choice is
     what Make a new picture with a new prompt asked for ({ style, direct }), drawn with the rest of the studio's
     settings.  null when the studio is not open on that take. */
  function payloadForTake(takeId, choice) {
    if (!S.open || S.takeId !== takeId) { return null; }
    var own = choice && typeof choice === 'object' ? choice : (choice ? { style: choice, direct: false } : null);
    var useDirect = own ? Boolean(own.direct) : (S.promptMode === 'direct' && (S.direct.prompt || '').trim());
    var payload = buildGeneratePayload(!useDirect);
    if (own && own.direct) {
      payload.mode = 'direct';
      payload.direct = true;
      payload.prompt = own.style;
      payload.style = own.style;
    } else if (own) {
      payload.use_default_style = false;
      payload.style = own.style;
    }
    return payload;
  }

  /* ------------------------------------------------------------ polling & API actions */
  function stopPolling() {
    if (S.pollTimer) {
      clearTimeout(S.pollTimer);
      S.pollTimer = null;
    }
  }

  function schedulePolling() {
    stopPolling();
    if (!S.open || !S.takeId) { return; }
    S.pollTimer = setTimeout(async function () {
      if (!S.open || !S.takeId) { return; }
      var tid = S.takeId;
      try {
        var latest = await window.api('/api/takes/' + encodeURIComponent(tid) + '/art');
        if (!S.open || S.takeId !== tid) { return; }
        var wasBusy = isBusyState(S.art && S.art.state);
        var prevV = S.art ? S.art.v : null;
        applyArtInfo(latest, { syncOverlay: false });
        if (isBusyState(latest.state)) {
          schedulePolling();
        } else if (wasBusy) {
          if (latest.state === 'failed') {
            setNotice(tr(latest.error) || t('Artwork generation failed.'), 'bad');
          } else {
            // The new picture is saved without text: the editor's text goes onto it, as with any change to the
            // text, so the cover is always what the studio shows.
            if (latest.v !== prevV && hasActiveOverlay()) { markOverlayDirty(); }
            setNotice(t('New artwork is ready.'), 'good');
          }
          if (S.overlayDirty) { scheduleOverlaySave(); }
          await refreshTakesAndSync();
        }
      } catch (err) {
        if (S.open && S.takeId === tid) { schedulePolling(); }
      }
    }, 1500);
  }

  async function refreshTakesAndSync() {
    if (typeof window.loadTakes === 'function') {
      try { await window.loadTakes(); } catch (err) { /* poll retries */ }
    }
    var updated = findTake(S.takeId);
    if (updated) {
      var artChanged = !S.take || S.take.art !== updated.art;
      S.take = updated;
      // The cover this one shows from the take it is inside may have changed with it.
      if (artChanged && S.open && !(S.art && S.art.has)) { loadBaseImageForTake(); }
    }
    if (typeof window.paintEdPicture === 'function') { window.paintEdPicture(); }
    if (typeof window.pollState === 'function') { window.pollState(); }
  }

  async function handleGenerate() {
    if (!S.takeId || isBusyState(S.art && S.art.state)) { return; }
    if (S.promptMode === 'direct' && !(S.direct.prompt || '').trim()) {
      setNotice(t('Enter a prompt first, or draft one from the take.'), 'bad');
      var directBox = document.getElementById('art-direct-prompt');
      if (directBox) { directBox.focus(); }
      return;
    }
    if (!canDrawNow()) {
      setNotice(t('No image generator is ready with the selected provider.'), 'bad');
      return;
    }
    setNotice(null);
    var payload = buildGeneratePayload();
    try {
      var art = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      S.previewBaseOnly = false;
      applyArtInfo(art, { syncOverlay: false });
      schedulePolling();
      if (typeof window.pollState === 'function') { window.pollState(); }
    } catch (err) {
      setNotice(err.message || t('Could not start artwork generation.'), 'bad');
    }
  }

  function snapshotPrompt() {
    return { mode: S.promptMode, direct: Object.assign({}, S.direct) };
  }

  function restorePromptSnapshot(snap) {
    S.promptMode = snap.mode;
    S.direct = snap.direct;
    paintSidebar();
    paintFooterActions();
  }

  async function handleDraftPrompt() {
    if (!S.takeId || S.drafting) { return; }
    S.drafting = true;
    setNotice(t('Drafting prompt…'), 'info', { sticky: true });
    paintSidebar();
    try {
      var payload = buildGeneratePayload(true);
      var before = snapshotPrompt();
      var res = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art/draft-prompt', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      S.direct.prompt = (res && res.prompt) || '';
      // The draft already has the lettered title and the sleeve wear written into it: asking again would
      // add them twice.
      S.direct.titleOnCover = 'off';
      S.direct.sleeveWear = 'off';
      S.promptMode = 'direct';
      offerUndo(t('Drafted by {writer}. Any title or sleeve wear is written into the prompt. Edit freely, then generate.', { writer: (res && res.writer) || t('prompt writer') }),
        function () { restorePromptSnapshot(before); });
    } catch (err) {
      setNotice(err.message || t('Could not draft prompt.'), 'bad');
    } finally {
      S.drafting = false;
      paintSidebar();
      paintFooterActions();
    }
  }

  async function handleRevertOverlay() {
    if (!S.takeId || isBusyState(S.art && S.art.state)) { return; }
    cancelOverlaySave();
    if (overlaySaving) {
      await overlaySaving;
      cancelOverlaySave();
    }
    setNotice(null);
    try {
      var art = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art/overlay', {
        method: 'DELETE'
      });
      S.overlay = emptyOverlay();
      S.activeLayerId = null;
      S.overlayDirty = false;
      S.overlaySaveFailed = false;
      S.previewBaseOnly = false;
      applyArtInfo(art, { syncOverlay: true });
      await refreshTakesAndSync();
      setNotice(t('Reverted to clean image.'), 'good');
    } catch (err) {
      setNotice(err.message || t('Could not revert overlay.'), 'bad');
    }
  }

  async function handleUploadFile(file) {
    if (!file || !S.takeId || S.uploading || isBusyState(S.art && S.art.state)) { return; }
    await flushOverlaySave();
    if (!(await okToDropOverlay(t('Discard text and upload')))) { return; }
    cancelOverlaySave();
    S.uploading = true;
    paintTopActions();
    setNotice(t('Uploading image…'), 'info', { sticky: true });
    try {
      var fd = new FormData();
      fd.append('image', file, file.name || 'cover.png');
      var art = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art/upload', {
        method: 'POST',
        body: fd
      });
      S.overlay = emptyOverlay();
      S.activeLayerId = null;
      S.overlayDirty = false;
      S.previewBaseOnly = false;
      applyArtInfo(art, { syncOverlay: true });
      await refreshTakesAndSync();
      setNotice(t('Uploaded cover image.'), 'good');
    } catch (err) {
      setNotice(err.message || t('Could not upload image.'), 'bad');
    } finally {
      S.uploading = false;
      paintTopActions();
    }
  }

  async function handleDefaultBackground() {
    if (!S.takeId || isBusyState(S.art && S.art.state)) { return; }
    await flushOverlaySave();
    if (typeof window.confirmModal === 'function') {
      var ok = await window.confirmModal({
        title: t('Use the default background'),
        message: (overlayUnsaved() ? t('The text you put on this cover has not been saved and will be lost.') + ' ' : '') +
          (S.art && S.art.has
            ? t('The current cover moves to Previous covers, so you can bring it back.')
            : t('This take will show the default background.')),
        confirmText: t('Use default background')
      });
      if (!ok) { return; }
    }
    try {
      cancelOverlaySave();
      var art = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art', { method: 'DELETE' });
      S.overlay = emptyOverlay();
      S.activeLayerId = null;
      S.overlayDirty = false;
      S.baseImage = null;
      S.baseImageUrl = '';
      S.baseImageLoaded = false;
      applyArtInfo(art, { syncOverlay: true });
      await refreshTakesAndSync();
      setNotice(t('Using default background.'), 'good');
    } catch (err) {
      setNotice(err.message || t('Could not reset artwork.'), 'bad');
    }
  }

  async function handleRestoreHistory(itemId) {
    if (!S.takeId || !itemId || S.restoringHistory) { return; }
    if (isBusyState(S.art && S.art.state)) {
      setNotice(t('Wait until the new picture is made, then pick a previous cover.'), 'info');
      return;
    }
    await flushOverlaySave();
    if (!(await okToDropOverlay(t('Discard text and restore')))) { return; }
    cancelOverlaySave();
    S.restoringHistory = true;
    paintHistory();
    try {
      var art = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art/history/' + encodeURIComponent(itemId) + '/restore', {
        method: 'POST'
      });
      S.imgNonce += 1;
      S.baseImageUrl = '';
      S.overlayDirty = false;
      S.previewBaseOnly = false;
      applyArtInfo(art, { syncOverlay: true });
      await refreshTakesAndSync();
      setNotice(t('Restored cover from history.'), 'good');
    } catch (err) {
      setNotice(err.message || t('Could not restore artwork.'), 'bad');
    } finally {
      S.restoringHistory = false;
      paintHistory();
    }
  }

  /* Removing a previous cover hides it at once and offers Undo; the file goes when the Undo has gone
     (or sooner: another removal, closing the studio, leaving the page). */
  function handleDeleteHistory(itemId) {
    if (!S.takeId || !itemId) { return; }
    commitHistoryDelete();
    var pending = { takeId: S.takeId, id: itemId, timer: 0 };
    pending.timer = setTimeout(commitHistoryDelete, 9000);
    S.pendingHistDel = pending;
    paintHistory();
    offerUndo(t('Removed a previous cover.'), function () {
      if (S.pendingHistDel !== pending) { return; }
      clearTimeout(pending.timer);
      S.pendingHistDel = null;
      paintHistory();
    });
  }

  /* An uploaded picture (from any take) as this take's cover, the current one kept in Previous covers. */
  async function handleUseUpload(id) {
    if (!S.takeId || !id || S.restoringHistory) { return; }
    if (isBusyState(S.art && S.art.state)) {
      setNotice(t('Wait until the new picture is made, then pick a previous cover.'), 'info');
      return;
    }
    await flushOverlaySave();
    if (!(await okToDropOverlay(t('Discard text and use this picture')))) { return; }
    cancelOverlaySave();
    S.restoringHistory = true;
    paintHistory();
    try {
      var art = await window.api('/api/takes/' + encodeURIComponent(S.takeId) + '/art/uploads/' + encodeURIComponent(id), { method: 'POST' });
      S.imgNonce += 1;
      S.baseImageUrl = '';
      S.overlay = emptyOverlay();
      S.activeLayerId = null;
      S.overlayDirty = false;
      S.previewBaseOnly = false;
      applyArtInfo(art, { syncOverlay: true });
      await refreshTakesAndSync();
      setNotice(t('Uploaded cover image.'), 'good');
    } catch (err) {
      setNotice(err.message || t('Could not upload image.'), 'bad');
    } finally {
      S.restoringHistory = false;
      paintHistory();
    }
  }

  /* Removing an upload takes it from every take's list (a cover already made from it stays), with an Undo. */
  async function handleDeleteUpload(id) {
    if (!id) { return; }
    var up = ((S.art && S.art.uploads) || []).filter(function (u) { return u.id === id; })[0] || {};
    var others = (up.used_by || []).filter(function (x) { return x !== S.takeId; }).length;
    if (others && typeof window.confirmModal === 'function') {
      var ok = await window.confirmModal({
        title: t('Delete this picture?'), confirmText: t('Delete'), danger: true,
        message: tn(others, 'Another take uses it too: its next video would go without it.', '{n} other takes use it too: their next videos would go without it.')
      });
      if (!ok) { return; }
    }
    commitUploadDelete();
    var pending = { id: id, timer: 0 };
    pending.timer = setTimeout(commitUploadDelete, 9000);
    S.pendingUpDel = pending;
    paintHistory();
    offerUndo(t('Removed an uploaded picture.'), function () {
      if (S.pendingUpDel !== pending) { return; }
      clearTimeout(pending.timer);
      S.pendingUpDel = null;
      paintHistory();
    });
  }

  function handlePruneUploads() {
    window.api('/api/art/uploads/prune', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    }).then(function (r) {
      if (S.art) { S.art.uploads = r.items || []; }
      S.histSig = '';
      if (S.open) { paintHistory(); }
      var n = Number(r && r.removed) || 0;
      if (window.toast) {
        window.toast(n > 0 ? t('Removed {n} unused video stills.', { n: n }) : t('No unused video stills to remove.'), 'good');
      }
    }).catch(function (err) {
      if (S.open) { setNotice(err.message || t('Could not clean up unused stills.'), 'bad'); }
    });
  }

  function commitUploadDelete() {
    var p = S.pendingUpDel;
    if (!p) { return; }
    clearTimeout(p.timer);
    S.pendingUpDel = null;
    window.api('/api/art/uploads/' + encodeURIComponent(p.id) + '?force=true', { method: 'DELETE' }).then(function (r) {
      if (S.art) { S.art.uploads = r.items || []; }
      if (S.open) { paintHistory(); }
    }).catch(function (err) {
      if (S.open) { setNotice(err.message || t('Could not remove history item.'), 'bad'); paintHistory(); }
    });
  }

  function historyDeleteUrl(p) {
    return '/api/takes/' + encodeURIComponent(p.takeId) + '/art/history/' + encodeURIComponent(p.id);
  }

  function commitHistoryDelete() {
    var p = S.pendingHistDel;
    if (!p) { return; }
    clearTimeout(p.timer);
    S.pendingHistDel = null;
    window.api(historyDeleteUrl(p), { method: 'DELETE' }).then(function (art) {
      if (S.open && S.takeId === p.takeId) { applyArtInfo(art, { syncOverlay: false }); }
    }).catch(function (err) {
      if (S.open && S.takeId === p.takeId) {
        setNotice(err.message || t('Could not remove history item.'), 'bad');
        paintHistory();
      }
    });
  }

  async function handleFetchModels() {
    S.model.llmModelsStatus = t('Fetching models…');
    paintSidebar();
    try {
      var res = await window.api('/api/settings/llm-models', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });
      S.model.llmModels = (res && res.models) || [];
      if (window.State) { window.State.llmModels = S.model.llmModels; }
      S.model.llmModelsStatus = t('Loaded {n} models', { n: S.model.llmModels.length });
    } catch (err) {
      S.model.llmModelsStatus = err.message || t('Could not fetch models');
    }
    paintSidebar();
  }

  async function handleSaveProvidersToSettings() {
    var pairs = [
      ['art.words', S.model.describer || 'auto'],
      ['art.drawer', S.model.drawer || 'auto'],
      ['art.klein', S.model.kleinModel || '4b'],
      ['art.model', S.model.imageModel.trim()]
    ];
    if (S.model.describer === 'external' && S.model.llmModel.trim()) {
      pairs.push(['llm.model', S.model.llmModel.trim()]);
    }
    setNotice(t('Saving provider settings…'), 'info', { sticky: true });
    try {
      var lastData = null;
      for (var i = 0; i < pairs.length; i++) {
        lastData = await window.api('/api/settings', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ key: pairs[i][0], value: pairs[i][1] })
        });
      }
      if (lastData && lastData.settings && window.State) {
        if (typeof window.applySettings === 'function') { window.applySettings(lastData); }
      }
      if (typeof window.pollState === 'function') { window.pollState(); }
      setNotice(t('These are now the defaults for every take.'), 'good');
    } catch (err) {
      setNotice(err.message || t('Could not save settings.'), 'bad');
    }
  }

  async function handleDownloadPng() {
    var titleSlug = (cleanSongTitle(S.take && S.take.title) || 'artwork').replace(/[^\w\-]+/g, '_').replace(/^_+|_+$/g, '').toLowerCase() || 'artwork';
    try {
      // As the picture shows above: with its text, or the clean picture when Clean base is chosen.
      var clean = Boolean(S.previewBaseOnly && hasActiveOverlay());
      var blob = await exportComposedBlob(clean);
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = titleSlug + (clean ? '-clean' : '') + '.png';
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    } catch (err) {
      setNotice(err.message || t('Nothing to download yet.'), 'bad');
    }
  }

  /* ------------------------------------------------------------ canvas engine */
  function fontSpecFor(layer, px) {
    var opt = FONT_OPTIONS[0];
    for (var i = 0; i < FONT_OPTIONS.length; i++) {
      if (FONT_OPTIONS[i].id === layer.font) { opt = FONT_OPTIONS[i]; break; }
    }
    var italic = Boolean(layer.italic || opt.italic);
    var weight = layer.bold ? '700' : '400';
    return (italic ? 'italic ' : '') + weight + ' ' + Math.max(8, Math.round(px)) + 'px ' + opt.family;
  }

  function measureLineWidth(ctx, text, spacingPx) {
    if (!text) { return 0; }
    if (!spacingPx) { return ctx.measureText(text).width; }
    var chars = Array.from(text);
    var total = 0;
    for (var i = 0; i < chars.length; i++) {
      total += ctx.measureText(chars[i]).width;
      if (i < chars.length - 1) { total += spacingPx; }
    }
    return total;
  }

  function drawSpacedLine(ctx, text, xStart, yMid, spacingPx, strokeWidth) {
    if (!text) { return; }
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    if (!spacingPx) {
      if (strokeWidth > 0) { ctx.strokeText(text, xStart, yMid); }
      ctx.fillText(text, xStart, yMid);
      return;
    }
    var chars = Array.from(text);
    var x = xStart;
    for (var i = 0; i < chars.length; i++) {
      var ch = chars[i];
      if (strokeWidth > 0) { ctx.strokeText(ch, x, yMid); }
      ctx.fillText(ch, x, yMid);
      x += ctx.measureText(ch).width + spacingPx;
    }
  }

  function hexToRgba(hex, alpha) {
    var clean = String(hex || '#ffffff').replace('#', '');
    if (clean.length === 3) {
      clean = clean[0] + clean[0] + clean[1] + clean[1] + clean[2] + clean[2];
    }
    var n = parseInt(clean, 16);
    if (isNaN(n)) { return 'rgba(255,255,255,' + alpha + ')'; }
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + alpha + ')';
  }

  function drawRoundedRect(ctx, x, y, w, h, r) {
    var radius = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + w - radius, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
    ctx.lineTo(x + w, y + h - radius);
    ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
    ctx.lineTo(x + radius, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
  }

  function drawComposition(ctx, size, baseImg, baseLoaded, overlay, opts) {
    opts = opts || {};
    var showOverlay = opts.showOverlay !== false;
    var scale = size / 1024;
    ctx.clearRect(0, 0, size, size);

    var border = (showOverlay && overlay && overlay.border) ? overlay.border : 'none';
    if (border === 'offwhite') {
      ctx.fillStyle = '#f3eee3';
      ctx.fillRect(0, 0, size, size);
    } else if (border === 'dark') {
      ctx.fillStyle = '#111216';
      ctx.fillRect(0, 0, size, size);
    }

    var padX = border !== 'none' ? Math.round(size * 0.068) : 0;
    var padTop = border !== 'none' ? Math.round(size * 0.068) : 0;
    var padBottom = border === 'offwhite' ? Math.round(size * 0.145) : (border === 'dark' ? Math.round(size * 0.068) : 0);
    var boxW = size - padX * 2;
    var boxH = size - padTop - padBottom;
    var boxSize = Math.min(boxW, boxH);
    var imgX = Math.round((size - boxSize) / 2);
    var imgY = padTop;

    if (baseImg && baseLoaded) {
      var iw = baseImg.naturalWidth || baseImg.width || boxSize;
      var ih = baseImg.naturalHeight || baseImg.height || boxSize;
      var ratio = Math.min(boxSize / iw, boxSize / ih);
      var dw = iw * ratio;
      var dh = ih * ratio;
      var dx = imgX + (boxSize - dw) / 2;
      var dy = imgY + (boxSize - dh) / 2;
      ctx.drawImage(baseImg, dx, dy, dw, dh);
    } else if (border !== 'none') {
      ctx.fillStyle = border === 'offwhite' ? '#1c1d24' : '#181a22';
      ctx.fillRect(imgX, imgY, boxSize, boxSize);
    }

    if (border !== 'none') {
      ctx.save();
      ctx.strokeStyle = border === 'offwhite' ? 'rgba(28, 25, 20, 0.45)' : 'rgba(255, 255, 255, 0.16)';
      ctx.lineWidth = Math.max(1, Math.round(2 * scale));
      ctx.strokeRect(imgX + 0.5, imgY + 0.5, boxSize - 1, boxSize - 1);
      ctx.restore();
    }

    var boxes = [];
    if (showOverlay && overlay && Array.isArray(overlay.layers)) {
      overlay.layers.forEach(function (layer) {
        if (!layer || layer.visible === false) { return; }
        var rawText = String(layer.text || '');
        if (!rawText.trim()) { return; }
        var display = layer.uppercase ? rawText.toUpperCase() : rawText;
        var lines = display.split(/\r?\n/);
        var fontSize = Math.max(12, (Number(layer.size) || 64) * scale);
        var spacing = (Number(layer.letterSpacing) || 0) * scale;
        var lineH = fontSize * 1.18;
        ctx.save();
        ctx.font = fontSpecFor(layer, fontSize);
        var widths = lines.map(function (ln) { return measureLineWidth(ctx, ln, spacing); });
        var maxW = Math.max.apply(null, widths.concat([20 * scale]));
        var totalH = lines.length * lineH;

        var cx = Math.max(0.02, Math.min(0.98, Number(layer.x != null ? layer.x : 0.5))) * size;
        var cy = Math.max(0.02, Math.min(0.98, Number(layer.y != null ? layer.y : 0.5))) * size;
        var align = layer.align || 'center';

        var rectX;
        if (align === 'left') { rectX = cx; }
        else if (align === 'right') { rectX = cx - maxW; }
        else { rectX = cx - maxW / 2; }
        var rectY = cy - totalH / 2;

        // Clamp hit/draw box cleanly inside frame if user aligned to edge
        var padBoxX = Math.max(14 * scale, fontSize * 0.38);
        var padBoxY = Math.max(10 * scale, fontSize * 0.24);

        // Optional backing behind text
        var alpha = Math.max(0.05, Math.min(1, (Number(layer.opacity != null ? layer.opacity : 100)) / 100));
        if (layer.backing === 'gradient') {
          ctx.save();
          ctx.globalAlpha = alpha;
          var topHalf = cy < size * 0.5;
          var gTop = topHalf ? 0 : Math.max(0, rectY - padBoxY * 2.5);
          var gBot = topHalf ? Math.min(size, rectY + totalH + padBoxY * 2.5) : size;
          var grad = ctx.createLinearGradient(0, gTop, 0, gBot);
          if (topHalf) {
            grad.addColorStop(0, 'rgba(6, 7, 11, 0.72)');
            grad.addColorStop(1, 'rgba(6, 7, 11, 0)');
          } else {
            grad.addColorStop(0, 'rgba(6, 7, 11, 0)');
            grad.addColorStop(1, 'rgba(6, 7, 11, 0.75)');
          }
          ctx.fillStyle = grad;
          ctx.fillRect(0, gTop, size, gBot - gTop);
          ctx.restore();
        } else if (layer.backing === 'bar') {
          ctx.save();
          ctx.fillStyle = 'rgba(8, 9, 13, ' + (0.68 * alpha) + ')';
          ctx.fillRect(0, rectY - padBoxY, size, totalH + padBoxY * 2);
          ctx.restore();
        } else if (layer.backing === 'pill') {
          ctx.save();
          ctx.fillStyle = 'rgba(8, 9, 13, ' + (0.72 * alpha) + ')';
          drawRoundedRect(ctx, rectX - padBoxX, rectY - padBoxY, maxW + padBoxX * 2, totalH + padBoxY * 2, Math.round(14 * scale));
          ctx.fill();
          ctx.restore();
        }

        // Shadow & outline setup
        ctx.globalAlpha = alpha;
        if (layer.shadow === 'soft') {
          ctx.shadowColor = 'rgba(0, 0, 0, 0.65)';
          ctx.shadowBlur = Math.max(2, 14 * scale);
          ctx.shadowOffsetX = 0;
          ctx.shadowOffsetY = Math.max(1, 4 * scale);
        } else if (layer.shadow === 'strong') {
          ctx.shadowColor = 'rgba(0, 0, 0, 0.92)';
          ctx.shadowBlur = Math.max(3, 22 * scale);
          ctx.shadowOffsetX = Math.max(1, 2 * scale);
          ctx.shadowOffsetY = Math.max(2, 6 * scale);
        } else {
          ctx.shadowColor = 'transparent';
          ctx.shadowBlur = 0;
          ctx.shadowOffsetX = 0;
          ctx.shadowOffsetY = 0;
        }

        var strokeW = layer.outline === 'thin' ? Math.max(1, fontSize * 0.045) : (layer.outline === 'bold' ? Math.max(2, fontSize * 0.095) : 0);
        if (strokeW > 0) {
          ctx.strokeStyle = layer.outlineColor || '#0c0c10';
          ctx.lineWidth = strokeW;
          ctx.lineJoin = 'round';
        }
        ctx.fillStyle = layer.color || '#ffffff';

        for (var li = 0; li < lines.length; li++) {
          var lw = widths[li];
          var lx;
          if (align === 'left') { lx = cx; }
          else if (align === 'right') { lx = cx - lw; }
          else { lx = cx - lw / 2; }
          var ly = rectY + li * lineH + lineH / 2;
          drawSpacedLine(ctx, lines[li], lx, ly, spacing, strokeW);
        }
        ctx.restore();

        boxes.push({
          id: layer.id,
          x1: (rectX - 10 * scale) / size,
          y1: (rectY - 8 * scale) / size,
          x2: (rectX + maxW + 10 * scale) / size,
          y2: (rectY + totalH + 8 * scale) / size
        });
      });
    }

    // Editor snap & selection guides (preview only)
    if (opts.guides) {
      if (S.drag && S.drag.snapX) {
        ctx.save();
        ctx.strokeStyle = 'rgba(123, 92, 255, 0.78)';
        ctx.lineWidth = 1;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(size * 0.5, 0);
        ctx.lineTo(size * 0.5, size);
        ctx.stroke();
        ctx.restore();
      }
      if (S.drag && S.drag.snapY) {
        ctx.save();
        ctx.strokeStyle = 'rgba(123, 92, 255, 0.78)';
        ctx.lineWidth = 1;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(0, size * 0.5);
        ctx.lineTo(size, size * 0.5);
        ctx.stroke();
        ctx.restore();
      }
      if (S.tab === 'text' && S.activeLayerId) {
        for (var bi = 0; bi < boxes.length; bi++) {
          if (boxes[bi].id === S.activeLayerId) {
            var b = boxes[bi];
            ctx.save();
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.45)';
            ctx.lineWidth = 1;
            ctx.setLineDash([4, 3]);
            ctx.strokeRect(b.x1 * size, b.y1 * size, (b.x2 - b.x1) * size, (b.y2 - b.y1) * size);
            ctx.restore();
            break;
          }
        }
      }
    }
    return boxes;
  }

  function renderCanvas() {
    var canvas = document.getElementById('art-canvas');
    var blank = document.getElementById('art-blank-state');
    if (!canvas) { return; }

    var hasContent = Boolean((S.baseImage && S.baseImageLoaded) || hasActiveOverlay());
    canvas.classList.toggle('hidden', !hasContent);
    if (blank) { blank.classList.toggle('hidden', hasContent); }
    if (!hasContent) {
      S.layerBoxes = [];
      return;
    }

    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var rect = canvas.getBoundingClientRect();
    var cssSize = Math.max(320, Math.round(rect.width || 520));
    var pxSize = Math.round(cssSize * dpr);
    if (canvas.width !== pxSize || canvas.height !== pxSize) {
      canvas.width = pxSize;
      canvas.height = pxSize;
    }
    var ctx = canvas.getContext('2d');
    if (!ctx) { return; }
    S.layerBoxes = drawComposition(ctx, pxSize, S.baseImage, S.baseImageLoaded, S.overlay, {
      showOverlay: !S.previewBaseOnly,
      guides: !S.previewBaseOnly
    });
  }

  /* The cover as the editor shows it, or with clean set, the picture under the text alone. */
  function exportComposedBlob(clean) {
    return new Promise(function (resolve, reject) {
      var hasContent = Boolean((S.baseImage && S.baseImageLoaded) || hasActiveOverlay());
      if (!hasContent) {
        reject(new Error(t('Generate or upload an image first.')));
        return;
      }
      var exportSize = 1024;
      if (S.baseImage && S.baseImageLoaded && S.baseImage.naturalWidth) {
        exportSize = Math.max(1024, Math.min(2048, S.baseImage.naturalWidth));
      }
      var off = document.createElement('canvas');
      off.width = exportSize;
      off.height = exportSize;
      var ctx = off.getContext('2d');
      drawComposition(ctx, exportSize, S.baseImage, S.baseImageLoaded, S.overlay, {
        showOverlay: !clean,
        guides: false
      });
      if (off.toBlob) {
        off.toBlob(function (blob) {
          if (blob) { resolve(blob); } else { reject(new Error(t('Could not encode PNG.'))); }
        }, 'image/png');
      } else {
        reject(new Error(t('Canvas PNG export is unavailable.')));
      }
    });
  }

  /* ------------------------------------------------------------ text presets */
  /* A quick layout as it starts: its border, and its title and artist lines. */
  function freshLayout(kind) {
    var title;
    var border = 'none';
    if (kind === 'classic') {
      title = makeLayer({
        role: 'title', x: 0.50, y: 0.14, align: 'center',
        font: 'serif', size: 84, bold: false, italic: false, uppercase: true,
        letterSpacing: 4, color: '#e8c56b', opacity: 100, shadow: 'strong', outline: 'none', backing: 'none'
      });
    } else if (kind === 'sleeve') {
      border = 'offwhite';
      title = makeLayer({
        role: 'title', x: 0.50, y: 0.915, align: 'center',
        font: 'sans', size: 46, bold: true, italic: false, uppercase: true,
        letterSpacing: 3, color: '#18181c', opacity: 100, shadow: 'none', outline: 'none', backing: 'none'
      });
    } else {
      title = makeLayer({
        role: 'title', x: 0.08, y: 0.87, align: 'left',
        font: 'sans', size: 52, bold: true, italic: false, uppercase: false,
        letterSpacing: 1, color: '#ffffff', opacity: 95, shadow: 'soft', outline: 'none', backing: 'gradient'
      });
    }
    var artist = artistFor(title, kind);
    if (kind === 'minimal') { artist.bold = false; }
    return { border: border, layers: [title, artist] };
  }

  function applyTextPreset(kind) {
    var before = snapshotOverlay();
    var cur = S.overlay;
    var hadText = hasAnyText(cur) || cur.border !== 'none';
    var undoable = function (text) {
      if (hadText) { offerUndo(text, function () { restoreOverlaySnapshot(before); }); }
    };
    var activeRole = (activeLayer() || {}).role || 'title';
    // The layout being left is remembered as it is now, so coming back to it finds it so.
    var layouts = Object.assign({}, cur.layouts || {});
    if (cur.layout && cur.layout !== kind) {
      layouts[cur.layout] = {
        border: cur.border,
        layers: JSON.parse(JSON.stringify(cur.layers.filter(function (l) { return l.role !== 'extra'; })))
      };
    }
    if (kind === 'clear') {
      S.overlay = emptyOverlay();
      S.overlay.layouts = layouts;
    } else {
      var curTitle = roleLayer(cur, 'title');
      var curArtist = roleLayer(cur, 'artist');
      var titleText = textOf(curTitle).trim() ? textOf(curTitle) : (cleanSongTitle(S.take && S.take.title) || t('Untitled'));
      var artistText = textOf(curArtist).trim() ? textOf(curArtist) : readLastArtist();
      var base = (layouts[kind] && cur.layout !== kind)
        ? { border: layouts[kind].border, layers: cloneLayers(layouts[kind].layers) }
        : freshLayout(kind);
      var next = ensureRoles({
        border: base.border,
        layers: base.layers.concat(cur.layers.filter(function (l) { return l.role === 'extra'; })),
        layout: kind,
        layouts: layouts
      });
      // The words go with you from one layout to another; only the look and the place change.
      roleLayer(next, 'title').text = titleText;
      roleLayer(next, 'artist').text = artistText;
      S.overlay = next;
    }
    var keep = roleLayer(S.overlay, activeRole) || S.overlay.layers[0];
    S.activeLayerId = keep.id;
    markOverlayDirty();
    S.previewBaseOnly = false;
    renderCanvas();
    paintTopActions();
    paintSidebar();
    paintFooterActions();
    paintStageChrome();
    undoable(kind === 'clear' ? t('Cleared the text.') : t('Replaced the text with a new layout.'));
  }

  /* ------------------------------------------------------------ DOM rendering */
  function buildShell() {
    var shell = document.getElementById('artwork-shell');
    if (!shell) { return; }
    var take = S.take || {};
    var kindClass = { song: 'tone-song', instrumental: 'tone-inst', recording: 'tone-recording' }[take.kind] || 'tone-cover';
    var titleText = take.title ? cleanSongTitle(take.title) || take.title : t('Artwork');
    shell.innerHTML =
      '<div class="art-topbar">' +
        '<div class="art-brand">' +
          '<span class="art-bar ' + kindClass + '"></span>' +
          '<h2 class="art-heading">' + escHtml(t('Artwork')) + '</h2>' +
          '<span class="art-take-name" title="' + escHtml(titleText) + '">' + escHtml(titleText) + '</span>' +
          '<span id="art-status-pill" class="art-status-pill"></span>' +
        '</div>' +
        '<div class="art-top-actions" id="art-top-actions">' +
          '<input type="file" id="art-upload-input" accept="image/*" class="hidden">' +
          '<button type="button" id="art-btn-upload" class="ghost small" title="' + escHtml(t('Upload a custom image file')) + '">' + escHtml(t('Upload')) + '</button>' +
          '<button type="button" id="art-btn-download" class="ghost small" title="' + escHtml(t('Download cover PNG')) + '">' + escHtml(t('Download')) + '</button>' +
          '<button type="button" id="art-btn-default" class="ghost small" title="' + escHtml(t('Use the default background')) + '">' + escHtml(t('Default background')) + '</button>' +
          '<button type="button" id="art-btn-close" class="ghost art-close-btn" title="' + escHtml(t('Close (Esc or A)')) + '">' + escHtml(t('Close')) + '</button>' +
          '<button type="button" id="art-btn-max" class="ed-tool ed-max-btn" aria-pressed="' + (S.maximized ? 'true' : 'false') + '" title="' + escHtml(S.maximized ? t('Back to the usual size') : t('Fill the window')) + '" aria-label="' + escHtml(S.maximized ? t('Back to the usual size') : t('Fill the window')) + '">' +
            '<svg class="max-on" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>' +
            '<svg class="max-off" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>' +
          '</button>' +
        '</div>' +
      '</div>' +
      '<div class="art-workspace">' +
        '<aside class="art-sidebar">' +
          '<div class="art-tabs" role="tablist" aria-label="' + escHtml(t('Artwork controls')) + '">' +
            '<button type="button" role="tab" class="art-tab" data-art-tab="prompt">' + escHtml(t('Prompt')) + '</button>' +
            '<button type="button" role="tab" class="art-tab" data-art-tab="text">' + escHtml(t('Text')) + '<span class="art-tab-dot hidden" id="art-text-dot"></span></button>' +
            '<button type="button" role="tab" class="art-tab" data-art-tab="model">' + escHtml(t('Model')) + '</button>' +
            '<button type="button" role="tab" class="art-tab hidden" data-art-tab="animate" id="art-tab-animate">' + escHtml(t('Animate')) + '</button>' +
          '</div>' +
          '<div id="art-studio-notice" class="art-notice hidden" aria-live="polite"></div>' +
          '<div class="art-sidebar-body" id="art-sidebar-body"></div>' +
          '<div class="art-sidebar-foot" id="art-sidebar-foot"></div>' +
        '</aside>' +
        '<main class="art-stage">' +
          '<div class="art-stage-top" id="art-stage-top"></div>' +
          '<div class="art-canvas-wrap">' +
            '<div class="art-canvas-frame" id="art-canvas-frame">' +
              '<canvas id="art-canvas"></canvas>' +
              '<div class="art-blank-state" id="art-blank-state">' +
                '<svg viewBox="0 0 24 24" width="44" height="44" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">' +
                  '<rect x="3" y="3" width="18" height="18" rx="3"/>' +
                  '<circle cx="8.5" cy="8.5" r="1.5"/>' +
                  '<path d="M21 15l-5-5L5 21"/>' +
                '</svg>' +
                '<strong>' + escHtml(t('No artwork yet')) + '</strong>' +
                '<span>' + escHtml(t('Shape the prompt on the left, add text, or upload an image.')) + '</span>' +
              '</div>' +
            '</div>' +
          '</div>' +
          '<div class="art-meta-bar" id="art-meta-bar"></div>' +
          '<div class="art-history-strip hidden" id="art-history-strip"></div>' +
        '</main>' +
      '</div>';

    // What the GPU is doing, as the page's top bar shows it (the studio covers that bar): one pill, put back each
    // time the studio is built.
    if (!S.jobPill && typeof window.windowJobPill === 'function') { S.jobPill = window.windowJobPill('art-job'); }
    var brand = shell.querySelector('.art-brand');
    if (S.jobPill && brand) { brand.appendChild(S.jobPill); }
    // And the engine's state, on the right as in the top bar.
    if (!S.enginePill && typeof window.windowEnginePill === 'function') { S.enginePill = window.windowEnginePill('art-engine'); }
    var actions = shell.querySelector('.art-top-actions');
    if (S.enginePill && actions) { actions.insertBefore(S.enginePill, actions.firstChild); }
    wireShellEvents(shell);
    setupSidebarWidth(shell);
    paintHeaderStatus();
    paintTopActions();
    paintSidebar();
    paintFooterActions();
    paintStageChrome();
    paintHistory();
    renderCanvas();
  }

  function paintHeaderStatus() {
    var pill = document.getElementById('art-status-pill');
    if (!pill) { return; }
    var art = S.art || {};
    var state = art.state || 'none';
    if (isBusyState(state)) {
      pill.textContent = '';
      pill.className = 'art-status-pill hidden';
      pill.title = '';
    } else if (state === 'failed') {
      pill.textContent = t('Failed');
      pill.className = 'art-status-pill bad';
      pill.title = tr(art.error || '');
    } else if (art.has) {
      pill.textContent = art.has_base ? t('Edited') : t('Ready');
      pill.className = 'art-status-pill ready';
      pill.title = art.has_base
        ? t('The cover has text saved on it. The Text tab can change it, or revert to the clean picture.')
        : t('The cover as it was made or uploaded.');
    } else if (S.take && S.take.art) {
      pill.textContent = t('Inherited');
      pill.className = 'art-status-pill';
      pill.title = t('Showing the cover of the take this one is inside.');
    } else if (art.plain) {
      pill.textContent = t('Default');
      pill.className = 'art-status-pill';
      pill.title = t('This take shows the default background.');
    } else {
      pill.textContent = t('Blank');
      pill.className = 'art-status-pill';
      pill.title = t('No cover yet.');
    }
  }

  function paintTopActions() {
    var art = S.art || {};
    var busy = isBusyState(art.state);
    var up = document.getElementById('art-btn-upload');
    var dl = document.getElementById('art-btn-download');
    var def = document.getElementById('art-btn-default');
    if (up) {
      up.disabled = busy || S.uploading;
      up.title = busy ? t('Wait until the new picture is made') : t('Upload a custom image file');
    }
    if (dl) {
      dl.disabled = !((S.baseImage && S.baseImageLoaded) || hasActiveOverlay());
      dl.title = S.previewBaseOnly && hasActiveOverlay() ? t('Download the picture without its text') : t('Download cover PNG');
    }
    if (def) { def.disabled = busy || Boolean(art.plain && !art.has); }
  }

  function paintSidebarTabs() {
    var shell = document.getElementById('artwork-shell');
    if (!shell) { return; }
    shell.querySelectorAll('[data-art-tab]').forEach(function (btn) {
      var on = btn.dataset.artTab === S.tab;
      btn.classList.toggle('active', on);
      btn.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    var dot = document.getElementById('art-text-dot');
    if (dot) {
      dot.classList.toggle('hidden', !hasActiveOverlay() && !S.overlayDirty);
    }
    // Animate only for a take with a picture of its own, and only once animate.js is on the page.
    var anim = document.getElementById('art-tab-animate');
    if (anim) { anim.classList.toggle('hidden', !(window.ArtAnimate && S.art && S.art.has)); }
  }

  function renderPromptTab() {
    var take = S.take || {};
    var takeTitle = cleanSongTitle(take.title);
    var takeStyle = (take.style || '').trim();
    var hasLyrics = Boolean((take.lyrics || '').trim());
    var titleOptions = [
      { v: 'off', l: t('Off') },
      { v: 'auto', l: t('Auto (sleeve or corner)') },
      { v: 'top band', l: t('Top sleeve band') },
      { v: 'bottom band', l: t('Bottom sleeve band') },
      { v: 'top left', l: t('Top left') },
      { v: 'top centre', l: t('Top centre') },
      { v: 'top right', l: t('Top right') },
      { v: 'bottom left', l: t('Bottom left') },
      { v: 'bottom centre', l: t('Bottom centre') },
      { v: 'bottom right', l: t('Bottom right') }
    ];
    var optHtml = function (selected) {
      return titleOptions.map(function (o) {
        return '<option value="' + escHtml(o.v) + '"' + (o.v === selected ? ' selected' : '') + '>' + escHtml(o.l) + '</option>';
      }).join('');
    };

    // The title the image model letters into the picture (as opposed to text laid on top in the Text tab).
    var letteringHtml = function (prefix, opts) {
      return '<div class="art-group">' +
        '<div class="art-group-head">' + escHtml(t('Lettered by the image model')) + '</div>' +
        '<div class="art-field">' +
          '<label for="art-' + prefix + '-title-pos">' + escHtml(t('Title in the picture')) + '</label>' +
          '<select id="art-' + prefix + '-title-pos">' + optHtml(opts.titleOnCover) + '</select>' +
        '</div>' +
        (opts.titleOnCover !== 'off'
          ? '<div class="art-field"><label for="art-' + prefix + '-title-text">' + escHtml(t('Words to letter')) + '</label>' +
            '<input type="text" id="art-' + prefix + '-title-text" maxlength="200" value="' + escHtml(opts.titleText) + '" placeholder="' + escHtml(takeTitle || t('Title to letter')) + '"></div>'
          : '') +
        '<p class="art-hint">' + escHtml(t('The model draws the letters, so the spelling can come out wrong.')) + ' ' +
          '<button type="button" class="link" data-goto-tab="text">' + escHtml(t('Add exact text in the Text tab')) + '</button></p>' +
      '</div>';
    };

    var modeHtml =
      '<div class="art-seg-pill" role="radiogroup" aria-label="' + escHtml(t('Prompt mode')) + '">' +
        '<button type="button" class="art-seg-btn' + (S.promptMode === 'guided' ? ' active' : '') + '" data-art-mode="guided">' + escHtml(t('Guided')) + '</button>' +
        '<button type="button" class="art-seg-btn' + (S.promptMode === 'direct' ? ' active' : '') + '" data-art-mode="direct">' + escHtml(t('Direct')) + '</button>' +
      '</div>';

    if (S.promptMode === 'direct') {
      return modeHtml +
        '<div class="art-field-head">' +
          '<label for="art-direct-prompt">' + escHtml(t('Image prompt')) + '</label>' +
          '<div class="art-field-links">' +
            '<button type="button" class="link" id="art-btn-draft-direct"' + (S.drafting ? ' disabled' : '') + '>' + escHtml(S.drafting ? t('Drafting…') : t('Draft from take')) + '</button>' +
            (S.art && S.art.words ? '<button type="button" class="link" id="art-btn-load-last">' + escHtml(t('Load last')) + '</button>' : '') +
            '<button type="button" class="link" id="art-btn-clear-direct">' + escHtml(t('Clear')) + '</button>' +
          '</div>' +
        '</div>' +
        '<textarea id="art-direct-prompt" class="art-textarea tall" maxlength="4000" spellcheck="true" placeholder="' + escHtml(t('Sent straight to the image model as written — total control, nothing hidden added…')) + '">' + escHtml(S.direct.prompt) + '</textarea>' +
        '<p class="art-hint">' + escHtml(t('Direct mode sends this exact prompt without the default Hipgnosis framing or Settings prefix.')) + '</p>' +
        letteringHtml('direct', S.direct) +
        '<div class="art-field">' +
          '<label>' + escHtml(t('Sleeve wear')) + '</label>' +
          '<div class="art-seg-pill compact">' +
            '<button type="button" class="art-seg-btn' + (S.direct.sleeveWear !== 'on' ? ' active' : '') + '" data-direct-wear="off">' + escHtml(t('Off')) + '</button>' +
            '<button type="button" class="art-seg-btn' + (S.direct.sleeveWear === 'on' ? ' active' : '') + '" data-direct-wear="on">' + escHtml(t('On')) + '</button>' +
          '</div>' +
          '<span class="art-hint">' + escHtml(t('Your prompt is used as written, so there is no Auto here: On adds the worn-sleeve look.')) + '</span>' +
        '</div>';
    }

    var toggle = function (key, label, sub, checked, disabled) {
      return '<label class="art-toggle' + (disabled ? ' disabled' : '') + '">' +
        '<span class="art-toggle-text">' +
          '<strong>' + escHtml(label) + '</strong>' +
          (sub ? '<small>' + escHtml(sub) + '</small>' : '') +
        '</span>' +
        '<input type="checkbox" data-guided-toggle="' + key + '"' + (checked ? ' checked' : '') + (disabled ? ' disabled' : '') + '>' +
        '<span class="art-toggle-track" aria-hidden="true"></span>' +
      '</label>';
    };

    var stylePreview = takeStyle ? (takeStyle.length > 48 ? takeStyle.slice(0, 48) + '…' : takeStyle) : t('None on this take');

    var builtIn = defaultStyleIsBuiltIn();
    var styleField = S.guided.useDefaultStyle
      ? '<div class="art-field">' +
          '<label>' + escHtml(t('Art style')) + '</label>' +
          '<div class="art-style-preview">' + escHtml(defaultStyleText() || t('The default art style')) + '</div>' +
          '<span class="art-hint">' + escHtml(builtIn
            ? t('Turn off the default style above to write your own.')
            : t('Your art style from Settings. Turn off the default style above to write a different one.')) + '</span>' +
        '</div>'
      : '<div class="art-field">' +
          '<label for="art-guided-style">' + escHtml(t('Your art style')) + '</label>' +
          '<textarea id="art-guided-style" class="art-textarea" rows="3" maxlength="4000" spellcheck="true" placeholder="' + escHtml(t('Optional: e.g. minimalist brutalist poster, 35mm film. Left empty, the picture follows the song alone.')) + '">' + escHtml(S.guided.artStyle) + '</textarea>' +
        '</div>';

    return modeHtml +
      '<div class="art-toggle-list">' +
        toggle('useDefaultStyle', builtIn ? t('Default Hipgnosis style') : t('Default art style'), t('Turn off for full freedom without surrealist record-sleeve framing'), S.guided.useDefaultStyle, false) +
        toggle('includeTitle', t('Let the title inspire the picture'), takeTitle || t('Untitled'), S.guided.includeTitle, false) +
        toggle('includeSongStyle', t('Include song style'), stylePreview, S.guided.includeSongStyle, !takeStyle) +
        toggle('includeLyrics', t('Include lyrics'), hasLyrics ? t('Up to 50 lines used for imagery') : t('No lyrics on this take'), S.guided.includeLyrics && hasLyrics, !hasLyrics) +
      '</div>' +
      styleField +
      '<div class="art-field">' +
        '<label for="art-guided-direction">' + escHtml(t('Additional visual direction')) + '</label>' +
        '<textarea id="art-guided-direction" class="art-textarea" rows="2" maxlength="2000" spellcheck="true" placeholder="' + escHtml(t('Optional scene details, palette, camera angle, objects…')) + '">' + escHtml(S.guided.direction) + '</textarea>' +
      '</div>' +
      letteringHtml('guided', S.guided) +
      '<div class="art-field">' +
        '<label>' + escHtml(t('Sleeve wear')) + '</label>' +
        '<div class="art-seg-pill compact">' +
          '<button type="button" class="art-seg-btn' + (S.guided.sleeveWear === 'auto' ? ' active' : '') + '" data-guided-wear="auto" title="' + escHtml(t('Worn when the song sounds like an old record')) + '">' + escHtml(t('Auto')) + '</button>' +
          '<button type="button" class="art-seg-btn' + (S.guided.sleeveWear === 'off' ? ' active' : '') + '" data-guided-wear="off">' + escHtml(t('Off')) + '</button>' +
          '<button type="button" class="art-seg-btn' + (S.guided.sleeveWear === 'on' ? ' active' : '') + '" data-guided-wear="on">' + escHtml(t('On')) + '</button>' +
        '</div>' +
      '</div>' +
      '<div class="art-inline-actions">' +
        '<button type="button" class="ghost small" id="art-btn-draft-guided"' + (S.drafting ? ' disabled' : '') + '>' + escHtml(S.drafting ? t('Drafting prompt…') : t('Draft prompt to inspect & edit')) + '</button>' +
      '</div>';
  }

  function renderTextTab() {
    var layer = activeLayer();
    var takeTitle = cleanSongTitle(S.take && S.take.title);
    var presetsHtml =
      '<div class="art-field">' +
        '<label>' + escHtml(t('Quick layouts')) + '</label>' +
        '<div class="art-preset-row">' +
          '<button type="button" class="chip" data-text-preset="classic">' + escHtml(t('Classic')) + '</button>' +
          '<button type="button" class="chip" data-text-preset="sleeve">' + escHtml(t('Sleeve Band')) + '</button>' +
          '<button type="button" class="chip" data-text-preset="minimal">' + escHtml(t('Minimal')) + '</button>' +
          '<button type="button" class="chip" data-text-preset="clear">' + escHtml(t('Clear')) + '</button>' +
        '</div>' +
      '</div>';

    // One tab per line of text: Title and Artist always, then any added with +.
    var tabLabel = function (l, idx) {
      if (l.role === 'title') { return t('Title'); }
      if (l.role === 'artist') { return t('Artist'); }
      return t('Text {n}', { n: idx + 1 });
    };
    var layersHtml =
      '<div class="art-field">' +
        '<div class="art-text-tabs" role="tablist" aria-label="' + escHtml(t('Text on the cover')) + '">' +
          S.overlay.layers.map(function (l, idx) {
            var isCur = layer && l.id === layer.id;
            var empty = !textOf(l).trim();
            return '<div class="art-text-tab' + (isCur ? ' active' : '') + (l.visible === false ? ' hidden-layer' : '') + (empty ? ' is-empty' : '') + '" data-layer-select="' + escHtml(l.id) + '">' +
              '<button type="button" role="tab" aria-selected="' + (isCur ? 'true' : 'false') + '" class="art-text-tab-name" data-layer-select="' + escHtml(l.id) + '">' + escHtml(tabLabel(l, idx)) + '</button>' +
              '<button type="button" class="art-layer-icon" data-layer-eye="' + escHtml(l.id) + '" title="' + escHtml(l.visible === false ? t('Show layer') : t('Hide layer')) + '">' + (l.visible === false ? '&#9675;' : '&#9679;') + '</button>' +
              (l.role === 'extra' ? '<button type="button" class="art-layer-icon" data-layer-del="' + escHtml(l.id) + '" title="' + escHtml(t('Delete layer')) + '">&times;</button>' : '') +
            '</div>';
          }).join('') +
          '<button type="button" class="art-text-tab-add" id="art-btn-add-layer" title="' + escHtml(t('Add another line of text')) + '" aria-label="' + escHtml(t('Add another line of text')) + '">+</button>' +
        '</div>' +
      '</div>';

    var editorHtml = '';
    if (layer) {
      var fontOpts = FONT_OPTIONS.map(function (f) {
        return '<option value="' + escHtml(f.id) + '"' + (layer.font === f.id ? ' selected' : '') + '>' + escHtml(f.label) + '</option>';
      }).join('');
      var swatches = SWATCHES.map(function (hex) {
        var active = (layer.color || '').toLowerCase() === hex.toLowerCase();
        return '<button type="button" class="art-swatch' + (active ? ' active' : '') + '" data-swatch="' + hex + '" style="background:' + hex + '" title="' + hex + '"></button>';
      }).join('');
      var gridBtns = ANCHOR_POINTS.map(function (pt) {
        var near = Math.abs((layer.x || 0) - pt.x) < 0.04 && Math.abs((layer.y || 0) - pt.y) < 0.04;
        return '<button type="button" class="art-anchor-btn' + (near ? ' active' : '') + '" data-anchor="' + pt.id + '" title="' + escHtml(pt.label) + '"></button>';
      }).join('');

      editorHtml =
        '<div class="art-field">' +
          '<div class="art-field-head">' +
            '<label for="art-layer-text">' + escHtml(t('Text')) + '</label>' +
          '</div>' +
          '<textarea id="art-layer-text" class="art-textarea" rows="2" maxlength="300" placeholder="' + escHtml(suggestedText(layer) || (layer.role === 'title' ? t('Title') : layer.role === 'artist' ? t('Artist name') : t('Title, artist, or caption…'))) + '">' + escHtml(layer.text) + '</textarea>' +
        '</div>' +
        '<div class="art-row-2">' +
          '<div class="art-field">' +
            '<label for="art-layer-font">' + escHtml(t('Font')) + '</label>' +
            '<select id="art-layer-font">' + fontOpts + '</select>' +
          '</div>' +
          '<div class="art-field">' +
            '<label>' + escHtml(t('Style & Align')) + '</label>' +
            '<div class="art-chip-bar">' +
              '<button type="button" class="art-mini-chip' + (layer.bold ? ' active' : '') + '" data-layer-flag="bold" title="' + escHtml(t('Bold')) + '">B</button>' +
              '<button type="button" class="art-mini-chip' + (layer.italic ? ' active' : '') + '" data-layer-flag="italic" title="' + escHtml(t('Italic')) + '"><i>I</i></button>' +
              '<button type="button" class="art-mini-chip' + (layer.uppercase ? ' active' : '') + '" data-layer-flag="uppercase" title="' + escHtml(t('All caps')) + '">AA</button>' +
              '<span class="art-chip-sep"></span>' +
              '<button type="button" class="art-mini-chip' + (layer.align === 'left' ? ' active' : '') + '" data-layer-align="left" title="' + escHtml(t('Align left')) + '">L</button>' +
              '<button type="button" class="art-mini-chip' + (layer.align === 'center' ? ' active' : '') + '" data-layer-align="center" title="' + escHtml(t('Align centre')) + '">C</button>' +
              '<button type="button" class="art-mini-chip' + (layer.align === 'right' ? ' active' : '') + '" data-layer-align="right" title="' + escHtml(t('Align right')) + '">R</button>' +
            '</div>' +
          '</div>' +
        '</div>' +
        '<div class="art-slider-row">' +
          '<label for="art-layer-size">' + escHtml(t('Size')) + '</label>' +
          '<input type="range" id="art-layer-size" min="18" max="160" step="1" value="' + escHtml(layer.size) + '">' +
          '<span class="art-val" id="art-layer-size-val">' + escHtml(layer.size) + '</span>' +
        '</div>' +
        '<div class="art-slider-row">' +
          '<label for="art-layer-spacing">' + escHtml(t('Spacing')) + '</label>' +
          '<input type="range" id="art-layer-spacing" min="-2" max="24" step="1" value="' + escHtml(layer.letterSpacing) + '">' +
          '<span class="art-val" id="art-layer-spacing-val">' + escHtml(layer.letterSpacing) + '</span>' +
        '</div>' +
        '<div class="art-field">' +
          '<label>' + escHtml(t('Colour & Opacity')) + '</label>' +
          '<div class="art-color-row">' +
            swatches +
            '<input type="color" id="art-layer-color" value="' + escHtml(layer.color || '#ffffff') + '" title="' + escHtml(t('Custom colour')) + '">' +
            '<input type="range" id="art-layer-opacity" min="10" max="100" step="1" value="' + escHtml(layer.opacity != null ? layer.opacity : 100) + '" title="' + escHtml(t('Opacity')) + '">' +
            '<span class="art-val" id="art-layer-opacity-val">' + escHtml(layer.opacity != null ? layer.opacity : 100) + '%</span>' +
          '</div>' +
        '</div>' +
        '<div class="art-row-3">' +
          '<div class="art-field">' +
            '<label for="art-layer-shadow">' + escHtml(t('Shadow')) + '</label>' +
            '<select id="art-layer-shadow">' +
              '<option value="none"' + (layer.shadow === 'none' ? ' selected' : '') + '>' + escHtml(t('None')) + '</option>' +
              '<option value="soft"' + (layer.shadow === 'soft' ? ' selected' : '') + '>' + escHtml(t('Soft')) + '</option>' +
              '<option value="strong"' + (layer.shadow === 'strong' ? ' selected' : '') + '>' + escHtml(t('Strong')) + '</option>' +
            '</select>' +
          '</div>' +
          '<div class="art-field">' +
            '<label for="art-layer-outline">' + escHtml(t('Outline')) + '</label>' +
            '<div class="art-outline-ctl">' +
              '<select id="art-layer-outline">' +
                '<option value="none"' + (layer.outline === 'none' ? ' selected' : '') + '>' + escHtml(t('None')) + '</option>' +
                '<option value="thin"' + (layer.outline === 'thin' ? ' selected' : '') + '>' + escHtml(t('Thin')) + '</option>' +
                '<option value="bold"' + (layer.outline === 'bold' ? ' selected' : '') + '>' + escHtml(t('Bold')) + '</option>' +
              '</select>' +
              '<input type="color" id="art-layer-outline-color" value="' + escHtml(layer.outlineColor || '#0c0c10') + '"' + (layer.outline === 'none' ? ' disabled' : '') + ' title="' + escHtml(t('Outline colour')) + '">' +
            '</div>' +
          '</div>' +
          '<div class="art-field">' +
            '<label for="art-layer-backing">' + escHtml(t('Backing')) + '</label>' +
            '<select id="art-layer-backing">' +
              '<option value="none"' + (layer.backing === 'none' ? ' selected' : '') + '>' + escHtml(t('None')) + '</option>' +
              '<option value="gradient"' + (layer.backing === 'gradient' ? ' selected' : '') + '>' + escHtml(t('Gradient')) + '</option>' +
              '<option value="bar"' + (layer.backing === 'bar' ? ' selected' : '') + '>' + escHtml(t('Bar')) + '</option>' +
              '<option value="pill"' + (layer.backing === 'pill' ? ' selected' : '') + '>' + escHtml(t('Pill')) + '</option>' +
            '</select>' +
          '</div>' +
        '</div>' +
        '<div class="art-pos-row">' +
          '<div class="art-anchor-grid" role="group" aria-label="' + escHtml(t('Text position')) + '">' + gridBtns + '</div>' +
          '<div class="art-pos-hint">' +
            '<strong>' + escHtml(t('Position')) + '</strong>' +
            '<span>' + escHtml(t('Drag text directly on the artwork, or pick an anchor point.')) + '</span>' +
          '</div>' +
        '</div>';
    }

    var borderHtml =
      '<div class="art-field">' +
        '<label for="art-overlay-border">' + escHtml(t('Sleeve border')) + '</label>' +
        '<select id="art-overlay-border">' +
          '<option value="none"' + (S.overlay.border === 'none' ? ' selected' : '') + '>' + escHtml(t('None (full bleed)')) + '</option>' +
          '<option value="offwhite"' + (S.overlay.border === 'offwhite' ? ' selected' : '') + '>' + escHtml(t('Off-white 1970s sleeve')) + '</option>' +
          '<option value="dark"' + (S.overlay.border === 'dark' ? ' selected' : '') + '>' + escHtml(t('Dark gallery frame')) + '</option>' +
        '</select>' +
      '</div>';

    var others = otherTakes();
    var actions = [];
    if (S.art && S.art.has_base) {
      actions.push('<button type="button" class="ghost small" id="art-btn-revert-overlay">' + escHtml(t('Revert to clean image')) + '</button>');
    }
    if (others.length && !S.applyOpen) {
      var hasText = hasAnyText(S.overlay);
      actions.push('<button type="button" class="ghost small" id="art-btn-apply-open"' +
        (hasText ? '' : ' disabled title="' + escHtml(t('Put text on this cover first')) + '"') + '>' + escHtml(t('Use on other takes…')) + '</button>');
    }
    var revertHtml = actions.length ? '<div class="art-inline-actions">' + actions.join('') + '</div>' : '';

    return presetsHtml + layersHtml + editorHtml + borderHtml + revertHtml + (S.applyOpen ? renderApplyPanel(others) : '');
  }

  /* ------------------------------------------------------------ the text on other takes' covers */
  /* The other takes in this take's space: an album's worth of covers that can share this one's lettering. */
  function otherTakes() {
    var all = (window.State && Array.isArray(window.State.takes)) ? window.State.takes : [];
    var space = S.take && S.take.space_id;
    return all.filter(function (tk) {
      // A take kept inside another has that take's cover, so it is not offered on its own.
      return tk && tk.id !== S.takeId && !tk.parent_id && tk.space_id === space && tk.space_id !== '__jam__' && tk.space_id !== 'trash';
    });
  }

  function renderApplyPanel(others) {
    var sel = S.applySel || {};
    var rows = others.map(function (tk) {
      var name = cleanSongTitle(tk.title) || tk.title || t('Untitled');
      return '<label class="art-apply-row"><input type="checkbox" data-apply-take="' + escHtml(tk.id) + '"' +
        (sel[tk.id] !== false ? ' checked' : '') + (S.applying ? ' disabled' : '') + '><span>' + escHtml(name) + '</span></label>';
    }).join('');
    return '<div class="art-field art-apply-panel">' +
      '<div class="art-apply-head"><label>' + escHtml(t('Put this text on')) + '</label>' +
        '<span class="art-apply-all">' +
          '<button type="button" class="link" data-apply-all="1"' + (S.applying ? ' disabled' : '') + '>' + escHtml(t('All')) + '</button>' +
          '<button type="button" class="link" data-apply-all="0"' + (S.applying ? ' disabled' : '') + '>' + escHtml(t('None')) + '</button>' +
        '</span></div>' +
      '<p class="art-hint">' + escHtml(t('Each keeps its own title; the artist, lettering, places and border are this cover’s. Text already on them is replaced, and taken off those left unticked.')) + '</p>' +
      '<div class="art-apply-list">' + rows + '</div>' +
      '<div class="art-inline-actions">' +
        '<button type="button" class="primary small" id="art-btn-apply-go"' + (S.applying ? ' disabled' : '') + '>' + escHtml(S.applying ? t('Working…') : t('Apply')) + '</button>' +
        '<button type="button" class="ghost small" id="art-btn-apply-cancel"' + (S.applying ? ' disabled' : '') + '>' + escHtml(t('Cancel')) + '</button>' +
      '</div>' +
    '</div>';
  }

  function loadImage(url) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () { resolve(img); };
      img.onerror = function () { reject(new Error(t('Could not load the picture.'))); };
      img.src = url;
    });
  }

  function canvasBlob(img, overlay, clean) {
    return new Promise(function (resolve, reject) {
      var size = Math.max(1024, Math.min(2048, (img && img.naturalWidth) || 1024));
      var off = document.createElement('canvas');
      off.width = size;
      off.height = size;
      drawComposition(off.getContext('2d'), size, img, Boolean(img), overlay, { showOverlay: !clean, guides: false });
      off.toBlob(function (blob) {
        if (blob) { resolve(blob); } else { reject(new Error(t('Could not encode PNG.'))); }
      }, 'image/png');
    });
  }

  /* This cover's text on one other take: its own title in the title line.  A take with a picture gets the text drawn
     onto it, as the studio would; one with none keeps the layout until a picture comes. */
  async function applyTextTo(tk) {
    var overlay = JSON.parse(JSON.stringify(S.overlay));
    overlay.layers.forEach(function (l) {
      if (l.role === 'title') { l.text = cleanSongTitle(tk.title) || tk.title || ''; }
    });
    Object.keys(overlay.layouts || {}).forEach(function (k) {
      (overlay.layouts[k].layers || []).forEach(function (l) {
        if (l.role === 'title') { l.text = cleanSongTitle(tk.title) || tk.title || ''; }
      });
    });
    var url = '/api/takes/' + encodeURIComponent(tk.id);
    var art = await window.api(url + '/art');
    if (isBusyState(art.state)) { return false; }
    var picture = art.has
      ? url + '/art.png?base=1&v=' + encodeURIComponent((art.v || 0) + '_' + (art.has_base ? 1 : 0))
      : (!art.plain && tk.art ? tk.art : '');
    if (!picture) {
      await window.api(url + '/art/layout', {
        method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ overlay: overlay })
      });
      return true;
    }
    var img = await loadImage(picture);
    var fd = new FormData();
    fd.append('image', await canvasBlob(img, overlay, false), 'artwork.png');
    if (!art.has) { fd.append('base', await canvasBlob(img, overlay, true), 'base.png'); }
    fd.append('overlay', JSON.stringify(overlay));
    await window.api(url + '/art/compose', { method: 'POST', body: fd });
    return true;
  }

  /* An unticked take's own text, taken off: the clean picture back, or a waiting layout dropped.  False when it
     has none (or its picture is being made). */
  async function removeTextFrom(tk) {
    var url = '/api/takes/' + encodeURIComponent(tk.id);
    var art = await window.api(url + '/art');
    if (!art.overlay || isBusyState(art.state)) { return false; }
    await window.api(url + '/art/overlay', { method: 'DELETE' });
    return true;
  }

  async function handleApplyToOthers() {
    if (S.applying) { return; }
    var sel = S.applySel || {};
    var others = otherTakes();
    var chosen = others.filter(function (tk) { return sel[tk.id] !== false; });
    var left = others.filter(function (tk) { return sel[tk.id] === false; });
    S.applying = true;
    paintSidebar();
    // Which of those left unticked have text to take off, asked before anything changes.
    var bare = [];
    for (var k = 0; k < left.length; k++) {
      try {
        var a = await window.api('/api/takes/' + encodeURIComponent(left[k].id) + '/art');
        if (a.overlay) { bare.push(left[k]); }
      } catch (err) { /* left as it is */ }
    }
    if (bare.length) {
      var ask = window.confirmModal || function (o) { return Promise.resolve(window.confirm(o.message)); };
      var ok = await ask({
        title: t('Take the text off?'),
        message: tn(bare.length, 'The text on {n} unticked take will be taken off.', 'The text on {n} unticked takes will be taken off.'),
        confirmText: t('Take it off'),
        danger: true
      });
      if (!ok) {
        S.applying = false;
        paintSidebar();
        return;
      }
    }
    var done = 0, removed = 0;
    for (var i = 0; i < chosen.length; i++) {
      setNotice(t('Putting the text on {n} of {total}…', { n: i + 1, total: chosen.length }), 'info', { sticky: true });
      try {
        if (await applyTextTo(chosen[i])) { done += 1; }
      } catch (err) { /* counted as not done; the rest go on */ }
    }
    for (var j = 0; j < bare.length; j++) {
      try {
        if (await removeTextFrom(bare[j])) { removed += 1; }
      } catch (err) { /* counted as not done */ }
    }
    S.applying = false;
    S.applyOpen = false;
    paintSidebar();
    var parts = [];
    if (chosen.length) { parts.push(t('Text put on {n} of {total} covers.', { n: done, total: chosen.length })); }
    if (bare.length) { parts.push(tn(removed, 'Text taken off {n} cover.', 'Text taken off {n} covers.')); }
    var allWent = done === chosen.length && removed === bare.length;
    setNotice(parts.length ? parts.join(' ') : t('Nothing to change.'), allWent ? 'good' : 'bad');
    await refreshTakesAndSync();
  }

  function renderModelTab() {
    var caps = (S.art && S.art.capabilities) || {};
    var installedKlein = (window.State && window.State.klein && window.State.klein.installed) || [];
    var hasLocalArt = Boolean(caps.local_ready || installedKlein.length);
    var hasGemma = Boolean(caps.gemma_ready);
    var hasExtCfg = Boolean(caps.external_configured);

    var describerOpts = [
      { v: 'auto', l: t('Auto (Settings default)') },
      { v: 'local', l: hasGemma ? t('Local Gemma (this PC)') : t('Local Gemma (not installed)') },
      { v: 'take', l: t('From the take itself (no LLM, quickest)') },
      { v: 'external', l: hasExtCfg ? t('External LLM (OpenAI-compatible API)') : t('External LLM (not configured in Settings)') }
    ];
    var drawerOpts = [
      { v: 'auto', l: t('Auto (Settings default)') },
      { v: 'local', l: hasLocalArt ? t('This PC (local model below)') : t('This PC (not installed)') },
      { v: 'external', l: hasExtCfg ? t('External LLM image model') : t('External LLM image model (not configured)') }
    ];
    var kleinOpts = [
      { v: '4b', l: t('FLUX.2 klein 4B') },
      { v: '9b', l: t('FLUX.2 klein 9B') },
      { v: 'flux3', l: t('FLUX 3 klein') },
      { v: 'fibo2', l: t('FIBO 2.0') },
      { v: 'auto', l: t('Auto (9B if installed, else 4B)') }
    ];

    var selHtml = function (id, val, opts, formatter) {
      return '<select id="' + id + '">' + opts.map(function (o) {
        var label = formatter ? formatter(o) : o.l;
        return '<option value="' + escHtml(o.v) + '"' + (o.v === val ? ' selected' : '') + '>' + escHtml(label) + '</option>';
      }).join('') + '</select>';
    };

    var llmModelsHtml = '';
    if (S.model.describer === 'external') {
      var list = S.model.llmModels || [];
      var modelSelect = list.length
        ? '<select id="art-model-llm-select"><option value="">-- ' + escHtml(t('Select from {n} models', { n: list.length })) + ' --</option>' +
          list.map(function (m) {
            return '<option value="' + escHtml(m.id) + '"' + (m.id === S.model.llmModel ? ' selected' : '') + '>' + escHtml(m.label || m.name || m.id) + '</option>';
          }).join('') + '</select>'
        : '';
      llmModelsHtml =
        '<div class="art-subbox">' +
          '<div class="art-field">' +
            '<div class="art-field-head"><label for="art-model-llm-name">' + escHtml(t('External LLM model')) + '</label>' +
              '<button type="button" class="link" id="art-btn-open-settings">' + escHtml(t('Settings…')) + '</button>' +
            '</div>' +
            '<div class="art-input-row">' +
              '<input type="text" id="art-model-llm-name" value="' + escHtml(S.model.llmModel) + '" placeholder="' + escHtml(caps.active_llm_model || 'gpt-4o-mini') + '">' +
              '<button type="button" class="ghost small" id="art-btn-fetch-models">' + escHtml(t('Fetch')) + '</button>' +
            '</div>' +
            modelSelect +
            (S.model.llmModelsStatus ? '<span class="art-hint">' + escHtml(S.model.llmModelsStatus) + '</span>' : '') +
            (caps.active_api_url ? '<span class="art-hint">' + escHtml(caps.active_api_url) + '</span>' : '') +
          '</div>' +
        '</div>';
    }

    var localModelBox = (S.model.drawer === 'local' || S.model.drawer === 'auto')
      ? '<div class="art-field"><label for="art-model-klein">' + escHtml(t('Local drawing model')) + '</label>' +
        selHtml('art-model-klein', S.model.kleinModel, kleinOpts, function (o) {
          if (o.v !== 'auto' && installedKlein.length && installedKlein.indexOf(o.v) < 0) {
            return o.l + ' (' + t('not installed') + ')';
          }
          return o.l;
        }) + '</div>'
      : '';

    var extImageBox = (S.model.drawer === 'external' || S.model.drawer === 'auto')
      ? '<div class="art-field"><label for="art-model-external-image">' + escHtml(t('External image model')) + '</label>' +
        '<input type="text" id="art-model-external-image" value="' + escHtml(S.model.imageModel) + '" placeholder="' + escHtml(caps.default_image_model || 'gemini-3.1-flash-image') + '"></div>'
      : '';

    var lastSeed = S.art && S.art.meta && S.art.meta.seed != null ? S.art.meta.seed : null;

    return '' +
      '<div class="art-field">' +
        '<div class="art-field-head"><label for="art-model-describer">' + escHtml(t('Prompt writer (LLM)')) + '</label>' +
          (S.model.describer !== 'external' ? '<button type="button" class="link" id="art-btn-open-settings">' + escHtml(t('Settings…')) + '</button>' : '') +
        '</div>' +
        selHtml('art-model-describer', S.model.describer, describerOpts) +
      '</div>' +
      llmModelsHtml +
      '<div class="art-field">' +
        '<label for="art-model-drawer">' + escHtml(t('Image generator')) + '</label>' +
        selHtml('art-model-drawer', S.model.drawer, drawerOpts) +
      '</div>' +
      localModelBox +
      extImageBox +
      '<div class="art-field">' +
        '<div class="art-field-head"><label for="art-model-seed">' + escHtml(t('Seed')) + '</label>' +
          '<div class="art-field-links">' +
            (lastSeed != null ? '<button type="button" class="link" id="art-btn-last-seed">' + escHtml(t('Last ({seed})', { seed: lastSeed })) + '</button>' : '') +
            '<button type="button" class="link" id="art-btn-rand-seed">' + escHtml(t('Random')) + '</button>' +
          '</div>' +
        '</div>' +
        '<input type="number" id="art-model-seed" min="0" max="2147483647" step="1" value="' + escHtml(S.model.seed) + '" placeholder="' + escHtml(t('Blank = random')) + '">' +
      '</div>' +
      '<label class="art-toggle">' +
        '<span class="art-toggle-text">' +
          '<strong>' + escHtml(t('Trim solid white border')) + '</strong>' +
          '<small>' + escHtml(t('Removes uniform white margins round cutouts; keeps full-bleed covers')) + '</small>' +
        '</span>' +
        '<input type="checkbox" id="art-model-cutout"' + (S.model.cutOut ? ' checked' : '') + '>' +
        '<span class="art-toggle-track" aria-hidden="true"></span>' +
      '</label>' +
      '<div class="art-inline-actions">' +
        '<button type="button" class="ghost small" id="art-btn-save-settings" title="' + escHtml(t('Saves the prompt writer, image generator and models above to Settings, for every take')) + '">' + escHtml(t('Make these the default for every take')) + '</button>' +
      '</div>';
  }

  function paintSidebar() {
    paintSidebarTabs();
    var body = document.getElementById('art-sidebar-body');
    if (!body) { return; }
    if (S.tab === 'animate' && !(window.ArtAnimate && S.art && S.art.has)) { S.tab = 'prompt'; paintSidebarTabs(); }
    if (S.tab === 'animate') {
      body.innerHTML = window.ArtAnimate.renderTab(animationContext());
      window.ArtAnimate.wireTab(body);
      window.ArtAnimate.paintStage(document.querySelector('#artwork-shell .art-canvas-wrap'));
      return;
    }
    if (window.ArtAnimate) { window.ArtAnimate.leave(); }
    if (S.tab === 'prompt') { body.innerHTML = renderPromptTab(); }
    else if (S.tab === 'text') { body.innerHTML = renderTextTab(); }
    else { body.innerHTML = renderModelTab(); }
    wireSidebarEvents(body);
  }

  /* What the Animate tab (animate.js) needs from the studio. */
  function animationContext() {
    return { takeId: S.takeId, hasPicture: Boolean(S.art && S.art.has),
      coverUrl: '/api/takes/' + encodeURIComponent(S.takeId) + '/art.png?v=' + ((S.art && S.art.v) || '') };
  }

  /* The cover's text, and its border when it has one, as a picture of its own (transparent where the picture shows),
     drawn as the canvas draws it; and the box the picture sits in, as shares of the cover.  The animation lays it over
     the moving picture unmoved. */
  function animationTextLayer() {
    var size = 1024;
    var border = (S.overlay && S.overlay.border) || 'none';
    var padX = border !== 'none' ? Math.round(size * 0.068) : 0;
    var padTop = padX;
    var padBottom = border === 'offwhite' ? Math.round(size * 0.145) : (border === 'dark' ? Math.round(size * 0.068) : 0);
    var boxSize = Math.min(size - padX * 2, size - padTop - padBottom);
    var box = [Math.round((size - boxSize) / 2) / size, padTop / size, boxSize / size, boxSize / size];
    if (!hasActiveOverlay()) { return { png: null, box: box }; }
    var c = document.createElement('canvas');
    c.width = c.height = size;
    var ctx = c.getContext('2d');
    if (border !== 'none') {
      drawComposition(ctx, size, null, false, { border: border, layers: [] }, {});
      ctx.clearRect(box[0] * size, box[1] * size, boxSize, boxSize);
    }
    var words = document.createElement('canvas');
    words.width = words.height = size;
    drawComposition(words.getContext('2d'), size, null, false, { border: 'none', layers: S.overlay.layers || [] }, {});
    ctx.drawImage(words, 0, 0);
    return { png: c.toDataURL('image/png'), box: box };
  }

  function paintFooterActions() {
    var foot = document.getElementById('art-sidebar-foot');
    if (!foot) { return; }
    // The Animate tab has its own buttons (Preview, Make the video) in place of Generate.
    var animating = S.tab === 'animate' && window.ArtAnimate;
    foot.classList.toggle('art-foot-animate', Boolean(animating));
    if (animating) {
      window.ArtAnimate.paintFoot(foot, animationContext());
      return;
    }
    if (window.ArtAnimate) { window.ArtAnimate.hideFoot(); }
    var busy = isBusyState(S.art && S.art.state);
    var saveOv = document.getElementById('art-btn-save-overlay');
    var gen = document.getElementById('art-btn-generate');
    var hint = document.getElementById('art-foot-hint');
    if (!saveOv || !gen || !hint) {
      foot.innerHTML =
        '<button type="button" class="ghost art-save-overlay-btn hidden" id="art-btn-save-overlay"></button>' +
        '<button type="button" class="primary art-generate-btn" id="art-btn-generate"></button>' +
        '<div class="art-foot-hint hidden" id="art-foot-hint"></div>';
      saveOv = document.getElementById('art-btn-save-overlay');
      gen = document.getElementById('art-btn-generate');
      hint = document.getElementById('art-foot-hint');
      // Text saves itself; this button is there only when a save failed, to try again.
      if (saveOv) { saveOv.addEventListener('click', function () { saveOverlayNow(); }); }
      if (gen) { gen.addEventListener('click', handleGenerate); }
      if (hint) {
        hint.addEventListener('click', function (e) {
          var b = e.target.closest('[data-foot-act]');
          if (!b) { return; }
          if (b.dataset.footAct === 'settings' && typeof window.openSettings === 'function') { window.openSettings(); }
          if (b.dataset.footAct === 'model') { S.tab = 'model'; paintSidebar(); paintFooterActions(); }
          if (b.dataset.footAct === 'unseed') {
            S.model.seed = '';
            var inp = document.getElementById('art-model-seed');
            if (inp) { inp.value = ''; }
            paintFooterActions();
          }
        });
      }
    }
    if (hint) {
      var why = (!busy && !canDrawNow()) ? noGeneratorReason() : '';
      var seed = String(S.model.seed || '').trim();
      var hintHtml = '';
      if (why) {
        hintHtml = '<span>' + escHtml(why) + '</span> ' +
          '<button type="button" class="link" data-foot-act="model">' + escHtml(t('Model tab')) + '</button> · ' +
          '<button type="button" class="link" data-foot-act="settings">' + escHtml(t('Settings…')) + '</button>';
      } else if (/^\d+$/.test(seed) && !busy) {
        hintHtml = '<span>' + escHtml(t('Fixed seed {seed}: the same prompt gives the same picture.', { seed: seed })) + '</span> ' +
          '<button type="button" class="link" data-foot-act="unseed">' + escHtml(t('Use a random seed')) + '</button>';
      }
      hint.innerHTML = hintHtml;
      hint.classList.toggle('hidden', !hintHtml);
      if (gen) { gen.title = why; }
    }
    if (saveOv) {
      saveOv.classList.toggle('hidden', !S.overlaySaveFailed);
      saveOv.classList.toggle('dirty', Boolean(S.overlayDirty));
      saveOv.disabled = busy || S.savingOverlay;
      saveOv.textContent = S.savingOverlay ? t('Saving overlay…') : t('Save text overlay');
    }
    if (gen) {
      gen.classList.toggle('is-busy', busy);
      gen.disabled = busy || !canDrawNow();
      gen.textContent = busy
        ? (ART_STATES[S.art.state] || t('Making artwork…'))
        : (S.art && S.art.has ? t('Generate new artwork') : t('Generate artwork'));
    }
  }

  function paintStageChrome() {
    var top = document.getElementById('art-stage-top');
    if (top) {
      var overlayActive = hasActiveOverlay();
      top.classList.toggle('hidden', !overlayActive);
      if (overlayActive) {
        top.innerHTML =
          '<div class="art-seg-pill compact">' +
            '<button type="button" class="art-seg-btn' + (!S.previewBaseOnly ? ' active' : '') + '" data-preview-base="0">' + escHtml(t('With text')) + '</button>' +
            '<button type="button" class="art-seg-btn' + (S.previewBaseOnly ? ' active' : '') + '" data-preview-base="1">' + escHtml(t('Clean base')) + '</button>' +
          '</div>';
        top.querySelectorAll('[data-preview-base]').forEach(function (b) {
          b.addEventListener('click', function () {
            S.previewBaseOnly = this.dataset.previewBase === '1';
            paintStageChrome();
            paintTopActions();
            renderCanvas();
          });
        });
      } else {
        top.innerHTML = '';
      }
    }

    var metaBar = document.getElementById('art-meta-bar');
    if (!metaBar) { return; }
    var art = S.art || {};
    var attr = extractAttribution(art.words);
    var promptBody = (art.meta && art.meta.prompt_used) || extractPromptBody(art.words);
    var inherited = Boolean(!art.has && S.take && S.take.art);
    var infoText = inherited
      ? t('Showing the cover of the take this one is inside.')
      : (attr || (art.has ? '' : t('Blank canvas — generate, upload, or compose text.')));
    var seedNote = (art.meta && art.meta.seed != null) ? (' · ' + t('Seed {seed}', { seed: art.meta.seed })) : '';

    metaBar.innerHTML =
      '<div class="art-meta-row">' +
        '<span class="art-meta-summary">' + escHtml(infoText + seedNote) + '</span>' +
        '<div class="art-meta-links">' +
          (promptBody ? '<button type="button" class="link" id="art-btn-toggle-prompt">' + escHtml(S.showPromptUsed ? t('Hide prompt') : t('View prompt')) + '</button>' : '') +
        '</div>' +
      '</div>' +
      (S.showPromptUsed && promptBody
        ? '<div class="art-prompt-drawer">' +
            '<pre>' + escHtml(promptBody) + '</pre>' +
            '<div class="art-prompt-drawer-acts"><button type="button" class="chip" id="art-btn-use-in-direct">' + escHtml(t('Use in Direct prompt')) + '</button></div>' +
          '</div>'
        : '');

    var tog = document.getElementById('art-btn-toggle-prompt');
    if (tog) {
      tog.addEventListener('click', function () {
        S.showPromptUsed = !S.showPromptUsed;
        paintStageChrome();
      });
    }
    var useDir = document.getElementById('art-btn-use-in-direct');
    if (useDir) {
      useDir.addEventListener('click', function () {
        S.direct.prompt = promptBody;
        S.promptMode = 'direct';
        S.tab = 'prompt';
        paintSidebar();
        paintFooterActions();
        setNotice(t('Copied prompt into Direct mode.'), 'info');
      });
    }
  }

  /* The cover as the full view shows it, or '' when there is none to show. */
  function fullViewSrc() {
    var art = S.art || {};
    return (S.take && S.take.art) || (art.has ? ('/api/takes/' + encodeURIComponent(S.takeId) + '/art.png?v=' + (art.v || 0)) : '');
  }
  var fullViewUrl = '';
  async function openFullView() {
    if (typeof window.showPicture !== 'function') { return; }
    if (overlayUnsaved()) {
      // Show what the editor shows, unsaved text and all, rather than the saved cover.
      try {
        var blob = await exportComposedBlob();
        if (fullViewUrl) { URL.revokeObjectURL(fullViewUrl); }
        fullViewUrl = URL.createObjectURL(blob);
        window.showPicture(fullViewUrl, S.takeId);
        return;
      } catch (err) { /* fall back to the saved cover */ }
    }
    var src = fullViewSrc();
    if (src) { window.showPicture(src, S.takeId); }
  }

  /* A large preview of a previous cover, shown while the pointer rests on its
     thumbnail. It lives on <body> with position: fixed, so the strip's scrolling
     list can't clip it, and ignores the pointer so the thumbnail and its × stay clickable. */
  var histPeekTimer = 0;
  function histPeekEl() {
    var el = document.getElementById('art-hist-peek');
    if (!el) {
      el = document.createElement('div');
      el.id = 'art-hist-peek';
      el.className = 'art-hist-peek';
      el.setAttribute('aria-hidden', 'true');
      el.innerHTML = '<img alt="">';
      document.body.appendChild(el);
      // If the thumbnail goes away under the pointer (studio closed, strip
      // repainted) no mouseleave arrives, so any other pointer move hides it.
      document.addEventListener('pointerover', function (e) {
        if (!(e.target && e.target.closest && e.target.closest('.art-hist-item'))) { hideHistPeek(); }
      }, true);
      window.addEventListener('scroll', hideHistPeek, true);
      window.addEventListener('blur', hideHistPeek);
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { hideHistPeek(); } });
    }
    return el;
  }
  function hideHistPeek() {
    clearTimeout(histPeekTimer);
    var el = document.getElementById('art-hist-peek');
    if (el) { el.classList.remove('show'); }
  }
  function showHistPeek(item) {
    var img = item && item.querySelector('img');
    if (!img || !img.getAttribute('src')) { return; }
    clearTimeout(histPeekTimer);
    histPeekTimer = setTimeout(function () {
      if (!item.isConnected) { return; }
      var el = histPeekEl();
      var big = el.querySelector('img'), src = item.dataset.peek || img.getAttribute('src');    // an upload: the whole picture
      if (big.getAttribute('src') !== src) { big.setAttribute('src', src); }
      var r = item.getBoundingClientRect();
      var vw = window.innerWidth, vh = window.innerHeight, gap = 10, pad = 8;
      var size = Math.max(120, Math.min(360, vw - pad * 2, Math.max(r.top, vh - r.bottom) - gap - pad));
      el.style.width = size + 'px';
      el.style.height = size + 'px';
      var left = Math.min(Math.max(pad, r.left + r.width / 2 - size / 2), vw - size - pad);
      var above = r.top - gap - size >= pad;
      var top = above ? (r.top - gap - size) : Math.min(r.bottom + gap, vh - size - pad);
      el.style.left = Math.round(left) + 'px';
      el.style.top = Math.round(top) + 'px';
      el.style.transformOrigin = (r.left + r.width / 2 - left) + 'px ' + (above ? '100%' : '0%');
      el.classList.add('show');
    }, 120);
  }

  function paintHistory() {
    var strip = document.getElementById('art-history-strip');
    if (!strip) { return; }
    var pendingId = S.pendingHistDel && S.pendingHistDel.takeId === S.takeId ? S.pendingHistDel.id : '';
    var items = ((S.art && Array.isArray(S.art.history)) ? S.art.history : []).filter(function (it) {
      return it.id !== pendingId;
    });
    var pendingUp = S.pendingUpDel ? S.pendingUpDel.id : '';
    var uploads = ((S.art && Array.isArray(S.art.uploads)) ? S.art.uploads : []).filter(function (it) {
      return it.id !== pendingUp;
    });
    var userUploads = uploads.filter(function (it) { return it.kind !== 'keyframe' && it.kind !== 'angle'; });
    var videoStills = uploads.filter(function (it) { return it.kind === 'keyframe' || it.kind === 'angle'; });
    var unusedVideo = videoStills.filter(function (it) { return !it.in_use; }).length;
    var thisTakeUploads = userUploads.filter(function (it) { return it.take_id && it.take_id === S.takeId; });
    var filter = S.uploadsFilter || 'take';
    if (filter === 'video' && !videoStills.length) { filter = 'take'; S.uploadsFilter = 'take'; }
    var busy = isBusyState(S.art && S.art.state) || S.restoringHistory;
    // Polling repaints every second or so while a picture is made: only rebuild when something changed,
    // so a hovered thumbnail keeps its preview.
    var sig = JSON.stringify([S.takeId, busy, filter, unusedVideo, items.map(function (it) { return it.url; }), uploads.map(function (it) { return it.url + ':' + (it.take_id || '') + ':' + (it.kind || ''); })]);
    if (sig === S.histSig && strip.childElementCount) { return; }
    S.histSig = sig;
    hideHistPeek();
    if (!items.length && !uploads.length) {
      strip.innerHTML = '';
      strip.classList.add('hidden');
      return;
    }
    var max = (S.art && S.art.history_max) || 12;
    var itemTitle = busy ? t('Wait until the new picture is made') : t('Restore this cover');
    function upCardHtml(it) {
      return '<div class="art-hist-item" data-up-use="' + escHtml(it.id) + '" data-peek="' + escHtml(it.url) + '" role="button" tabindex="0" aria-disabled="' + (busy ? 'true' : 'false') + '" title="' + escHtml(busy ? t('Wait until the new picture is made') : (it.name ? it.name + ': ' : '') + t('Use as this cover')) + '">' +
        '<img src="' + escHtml(it.thumb) + '" alt="' + escHtml(t('Uploaded picture')) + '" loading="lazy">' +
        '<div class="art-hist-actions">' +
          '<button type="button" class="art-hist-del" data-up-del="' + escHtml(it.id) + '" title="' + escHtml(t('Remove from uploads')) + '">&times;</button>' +
        '</div>' +
      '</div>';
    }
    function groupedUploadsHtml(list) {
      var order = [], byKey = {};
      list.forEach(function (it) {
        var key = it.take_id === S.takeId ? '__cur__' : (it.take_id || '__shared__');
        if (!byKey[key]) {
          var lbl = key === '__cur__' ? t('This take') : (key === '__shared__' ? t('Shared') : (it.take_title || t('Other take')));
          byKey[key] = { key: key, label: lbl, items: [] };
          order.push(key);
        }
        byKey[key].items.push(it);
      });
      // Put This take first, then other takes, then Shared
      order.sort(function (a, b) {
        if (a === '__cur__') { return -1; }
        if (b === '__cur__') { return 1; }
        if (a === '__shared__') { return 1; }
        if (b === '__shared__') { return -1; }
        return 0;
      });
      if (order.length <= 1) {
        return '<div class="art-history-list' + (busy ? ' is-busy' : '') + '">' + list.map(upCardHtml).join('') + '</div>';
      }
      return '<div class="art-history-list art-up-grouped' + (busy ? ' is-busy' : '') + '">' +
        order.map(function (k) {
          var g = byKey[k];
          return '<div class="art-up-group">' +
            '<span class="art-up-group-label" title="' + escHtml(g.label) + '">' + escHtml(g.label) + '</span>' +
            '<div class="art-up-group-row">' + g.items.map(upCardHtml).join('') + '</div>' +
          '</div>';
        }).join('') +
      '</div>';
    }
    var visibleUploads = filter === 'take' ? thisTakeUploads : (filter === 'video' ? videoStills : userUploads);
    var uploadsBodyHtml = !uploads.length ? '' : (
      '<div class="art-history-head art-up-head">' +
        '<span>' + escHtml(t('Uploads')) + '</span>' +
        '<div class="art-up-tabs">' +
          '<button type="button" class="art-up-tab' + (filter === 'take' ? ' on' : '') + '" data-up-filter="take">' +
            escHtml(t('This take ({n})', { n: thisTakeUploads.length })) + '</button>' +
          '<button type="button" class="art-up-tab' + (filter === 'all' ? ' on' : '') + '" data-up-filter="all">' +
            escHtml(t('All takes ({n})', { n: userUploads.length })) + '</button>' +
          (videoStills.length ? '<button type="button" class="art-up-tab' + (filter === 'video' ? ' on' : '') + '" data-up-filter="video">' +
            escHtml(t('Video stills ({n})', { n: videoStills.length })) + '</button>' : '') +
        '</div>' +
        (unusedVideo > 0 ? '<button type="button" class="link art-up-prune" id="art-up-prune" title="' +
          escHtml(t('Delete auto-generated keyframes and angles that are no longer used by any take')) + '">' +
          escHtml(t('Clean up unused ({n})', { n: unusedVideo })) + '</button>' : '') +
      '</div>' +
      (visibleUploads.length
        ? (filter === 'take'
            ? '<div class="art-history-list' + (busy ? ' is-busy' : '') + '">' + visibleUploads.map(upCardHtml).join('') + '</div>'
            : groupedUploadsHtml(visibleUploads))
        : '<div class="art-up-empty">' + escHtml(filter === 'take'
            ? t('No uploads for this take yet. Switch to All takes to reuse from another take.')
            : t('No images in this view.')) + '</div>')
    );
    strip.classList.remove('hidden');
    strip.innerHTML = (!items.length ? '' :
      '<div class="art-history-head" title="' + escHtml(t('Up to {max} previous covers are kept. When there are more, the oldest goes.', { max: max })) + '">' +
        '<span>' + escHtml(t('Previous covers ({n})', { n: items.length })) + '</span>' +
        (items.length >= max ? '<span class="art-history-full">' + escHtml(t('Full: the next new cover pushes out the oldest')) + '</span>' : '') +
      '</div>' +
      '<div class="art-history-list' + (busy ? ' is-busy' : '') + '">' +
        items.map(function (it) {
          return '<div class="art-hist-item" data-hist-restore="' + escHtml(it.id) + '" role="button" tabindex="0" aria-disabled="' + (busy ? 'true' : 'false') + '" title="' + escHtml(itemTitle) + '">' +
            '<img src="' + escHtml(it.url) + '" alt="' + escHtml(t('Previous cover')) + '" loading="lazy">' +
            '<div class="art-hist-actions">' +
              '<button type="button" class="art-hist-del" data-hist-del="' + escHtml(it.id) + '" title="' + escHtml(t('Remove from history')) + '">&times;</button>' +
            '</div>' +
          '</div>';
        }).join('') +
      '</div>') + uploadsBodyHtml;

    strip.querySelectorAll('[data-up-filter]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.uploadsFilter = this.dataset.upFilter || 'take';
        S.histSig = '';
        paintHistory();
      });
    });
    var pruneBtn = strip.querySelector('#art-up-prune');
    if (pruneBtn) {
      pruneBtn.addEventListener('click', handlePruneUploads);
    }
    strip.querySelectorAll('[data-up-use]').forEach(function (b) {
      b.addEventListener('click', function () { handleUseUpload(this.dataset.upUse); });
      b.addEventListener('keydown', function (e) {
        if (e.target !== b || (e.key !== 'Enter' && e.key !== ' ')) { return; }
        e.preventDefault();
        handleUseUpload(b.dataset.upUse);
      });
    });
    strip.querySelectorAll('[data-up-del]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        handleDeleteUpload(this.dataset.upDel);
      });
    });
    strip.querySelectorAll('[data-hist-restore]').forEach(function (b) {
      b.addEventListener('click', function () { handleRestoreHistory(this.dataset.histRestore); });
      b.addEventListener('keydown', function (e) {
        if (e.target !== b || (e.key !== 'Enter' && e.key !== ' ')) { return; }
        e.preventDefault();
        handleRestoreHistory(b.dataset.histRestore);
      });
    });
    strip.querySelectorAll('[data-hist-del]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        handleDeleteHistory(this.dataset.histDel);
      });
    });
    strip.querySelectorAll('.art-hist-item').forEach(function (item) {
      item.addEventListener('mouseenter', function () { showHistPeek(item); });
      item.addEventListener('mouseleave', hideHistPeek);
      item.addEventListener('focusin', function () { showHistPeek(item); });
      item.addEventListener('focusout', hideHistPeek);
      item.addEventListener('click', hideHistPeek);
    });
    var list = strip.querySelector('.art-history-list');
    if (list) { list.addEventListener('scroll', hideHistPeek, { passive: true }); }
  }

  /* ------------------------------------------------------------ event wiring */
  // The left column's width: a bar on its right edge drags it wider (for the longer descriptions of the Animate tab),
  // kept between visits; a double-click puts it back.  Off where the columns stack (narrow windows).
  var ART_SIDE_KEY = 'yeufonic.artSidebarWidth';
  var ART_SIDE_MIN = 320;
  function applySidebarWidth(ws, px) {
    if (px) { ws.style.setProperty('--art-side', Math.round(px) + 'px'); } else { ws.style.removeProperty('--art-side'); }
    try { window.dispatchEvent(new Event('resize')); } catch (e) {}
  }
  function setupSidebarWidth(shell) {
    var ws = shell.querySelector('.art-workspace');
    var side = ws && ws.querySelector('.art-sidebar');
    if (!side || side.querySelector('.art-side-handle')) { return; }
    var most = function () { return Math.max(ART_SIDE_MIN, ws.clientWidth - 360); };
    try {
      var saved = Number(localStorage.getItem(ART_SIDE_KEY));
      if (saved >= ART_SIDE_MIN) { ws.style.setProperty('--art-side', Math.round(saved) + 'px'); }
    } catch (e) {}
    var handle = document.createElement('div');
    handle.className = 'art-side-handle';
    handle.setAttribute('role', 'separator');
    handle.setAttribute('aria-orientation', 'vertical');
    handle.title = t('Drag to widen or narrow the columns. Double-click for the usual widths.');
    handle.addEventListener('pointerdown', function (event) {
      if (event.button !== 0) { return; }
      event.preventDefault();
      event.stopPropagation();
      var startX = event.clientX, startW = side.offsetWidth;
      handle.classList.add('dragging');
      document.body.classList.add('ed-col-dragging');
      if (handle.setPointerCapture) { handle.setPointerCapture(event.pointerId); }
      function move(ev) { applySidebarWidth(ws, Math.max(ART_SIDE_MIN, Math.min(most(), startW + ev.clientX - startX))); }
      function end() {
        handle.classList.remove('dragging');
        document.body.classList.remove('ed-col-dragging');
        handle.removeEventListener('pointermove', move);
        handle.removeEventListener('pointerup', end);
        handle.removeEventListener('pointercancel', end);
        try { localStorage.setItem(ART_SIDE_KEY, String(side.offsetWidth)); } catch (e) {}
      }
      handle.addEventListener('pointermove', move);
      handle.addEventListener('pointerup', end);
      handle.addEventListener('pointercancel', end);
    });
    handle.addEventListener('dblclick', function () {
      try { localStorage.removeItem(ART_SIDE_KEY); } catch (e) {}
      applySidebarWidth(ws, null);
    });
    side.appendChild(handle);
  }

  function wireShellEvents(shell) {
    shell.querySelectorAll('[data-art-tab]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        S.tab = this.dataset.artTab;
        paintSidebar();
        paintFooterActions();
        renderCanvas();
      });
    });

    var closeBtn = document.getElementById('art-btn-close');
    if (closeBtn) { closeBtn.addEventListener('click', requestClose); }

    var maxBtn = document.getElementById('art-btn-max');
    if (maxBtn) {
      maxBtn.addEventListener('click', function () {
        S.maximized = !S.maximized;
        writeMaximizedPref(S.maximized);
        var modal = document.getElementById('artwork-modal');
        if (modal) { modal.classList.toggle('artwork-max', S.maximized); }
        maxBtn.setAttribute('aria-pressed', S.maximized ? 'true' : 'false');
        maxBtn.title = maxBtn.ariaLabel = S.maximized ? t('Back to the usual size') : t('Fill the window');
        setTimeout(renderCanvas, 30);
      });
    }

    var uploadBtn = document.getElementById('art-btn-upload');
    var uploadInput = document.getElementById('art-upload-input');
    if (uploadBtn && uploadInput) {
      uploadBtn.addEventListener('click', function () { uploadInput.click(); });
      uploadInput.addEventListener('change', function () {
        var f = this.files && this.files[0];
        this.value = '';
        if (f) { handleUploadFile(f); }
      });
    }

    var dlBtn = document.getElementById('art-btn-download');
    if (dlBtn) { dlBtn.addEventListener('click', handleDownloadPng); }

    var defBtn = document.getElementById('art-btn-default');
    if (defBtn) { defBtn.addEventListener('click', handleDefaultBackground); }

    wireCanvasInteraction();
  }

  function wireSidebarEvents(body) {
    // Prompt tab events
    body.querySelectorAll('[data-art-mode]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.promptMode = this.dataset.artMode === 'direct' ? 'direct' : 'guided';
        paintSidebar();
        paintFooterActions();
      });
    });

    body.querySelectorAll('[data-guided-toggle]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        var k = this.dataset.guidedToggle;
        S.guided[k] = Boolean(this.checked);
        if (k === 'useDefaultStyle') { paintSidebar(); }
      });
    });

    var gStyle = document.getElementById('art-guided-style');
    if (gStyle) { gStyle.addEventListener('input', function () { S.guided.artStyle = this.value; }); }
    var gDir = document.getElementById('art-guided-direction');
    if (gDir) { gDir.addEventListener('input', function () { S.guided.direction = this.value; }); }
    var gTitlePos = document.getElementById('art-guided-title-pos');
    if (gTitlePos) {
      gTitlePos.addEventListener('change', function () {
        S.guided.titleOnCover = this.value;
        paintSidebar();
      });
    }
    var gTitleText = document.getElementById('art-guided-title-text');
    if (gTitleText) { gTitleText.addEventListener('input', function () { S.guided.titleText = this.value; }); }
    body.querySelectorAll('[data-guided-wear]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.guided.sleeveWear = this.dataset.guidedWear;
        paintSidebar();
      });
    });

    var dPrompt = document.getElementById('art-direct-prompt');
    if (dPrompt) { dPrompt.addEventListener('input', function () { S.direct.prompt = this.value; }); }
    var dTitlePos = document.getElementById('art-direct-title-pos');
    if (dTitlePos) {
      dTitlePos.addEventListener('change', function () {
        S.direct.titleOnCover = this.value;
        paintSidebar();
      });
    }
    var dTitleText = document.getElementById('art-direct-title-text');
    if (dTitleText) { dTitleText.addEventListener('input', function () { S.direct.titleText = this.value; }); }
    body.querySelectorAll('[data-direct-wear]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.direct.sleeveWear = this.dataset.directWear;
        paintSidebar();
      });
    });

    body.querySelectorAll('[data-goto-tab]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.tab = this.dataset.gotoTab;
        paintSidebar();
        paintFooterActions();
        renderCanvas();
      });
    });

    var draftG = document.getElementById('art-btn-draft-guided');
    if (draftG) { draftG.addEventListener('click', handleDraftPrompt); }
    var draftD = document.getElementById('art-btn-draft-direct');
    if (draftD) { draftD.addEventListener('click', handleDraftPrompt); }
    var loadLast = document.getElementById('art-btn-load-last');
    if (loadLast) {
      loadLast.addEventListener('click', function () {
        var before = snapshotPrompt();
        S.direct.prompt = (S.art && S.art.meta && S.art.meta.prompt_used) || extractPromptBody(S.art && S.art.words);
        paintSidebar();
        if (before.direct.prompt.trim() && before.direct.prompt !== S.direct.prompt) {
          offerUndo(t('Loaded the last prompt.'), function () { restorePromptSnapshot(before); });
        }
      });
    }
    var clearDirect = document.getElementById('art-btn-clear-direct');
    if (clearDirect) {
      clearDirect.addEventListener('click', function () {
        var before = snapshotPrompt();
        S.direct.prompt = '';
        paintSidebar();
        if (before.direct.prompt.trim()) {
          offerUndo(t('Cleared the prompt.'), function () { restorePromptSnapshot(before); });
        }
        var box = document.getElementById('art-direct-prompt');
        if (box) { box.focus(); }
      });
    }

    // Text tab events
    body.querySelectorAll('[data-text-preset]').forEach(function (b) {
      b.addEventListener('click', function () { applyTextPreset(this.dataset.textPreset); });
    });
    var addLayer = document.getElementById('art-btn-add-layer');
    if (addLayer) {
      addLayer.addEventListener('click', function () {
        // A further line, lettered like the title, in the middle of the cover until it is moved.
        var title = roleLayer(S.overlay, 'title');
        var created = makeLayer({
          role: 'extra', text: '', x: 0.5, y: 0.5, align: 'center',
          font: title.font, color: title.color, shadow: title.shadow, size: 38
        });
        S.overlay.layers.push(created);
        S.activeLayerId = created.id;
        S.previewBaseOnly = false;
        paintSidebar();
        var box = document.getElementById('art-layer-text');
        if (box) { box.focus(); }
      });
    }
    body.querySelectorAll('[data-layer-select]').forEach(function (el) {
      el.addEventListener('click', function (e) {
        if (e.target.closest('[data-layer-eye]') || e.target.closest('[data-layer-del]')) { return; }
        S.activeLayerId = this.dataset.layerSelect;
        paintSidebar();
        renderCanvas();
      });
    });
    body.querySelectorAll('[data-layer-eye]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        var lid = this.dataset.layerEye;
        S.overlay.layers.forEach(function (l) { if (l.id === lid) { l.visible = (l.visible === false); } });
        markOverlayDirty();
        paintSidebar();
        paintFooterActions();
        paintStageChrome();
        renderCanvas();
      });
    });
    body.querySelectorAll('[data-layer-del]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        var lid = this.dataset.layerDel;
        var before = snapshotOverlay();
        // Only an added line goes: the Title and Artist tabs stay, and are emptied instead.
        S.overlay.layers = S.overlay.layers.filter(function (l) { return l.id !== lid || l.role !== 'extra'; });
        offerUndo(t('Deleted a text layer.'), function () { restoreOverlaySnapshot(before); });
        if (S.activeLayerId === lid) {
          S.activeLayerId = S.overlay.layers[0] ? S.overlay.layers[0].id : null;
        }
        markOverlayDirty();
        paintSidebar();
        paintFooterActions();
        paintStageChrome();
        renderCanvas();
      });
    });

    var layer = activeLayer();
    var markOverlayEdit = function (redrawPanel) {
      markOverlayDirty();
      S.previewBaseOnly = false;
      paintSidebarTabs();
      paintTopActions();
      paintFooterActions();
      paintStageChrome();
      renderCanvas();
      if (redrawPanel) { paintSidebar(); }
    };

    if (layer) {
      var lt = document.getElementById('art-layer-text');
      if (lt) {
        lt.addEventListener('input', function () {
          layer.text = this.value;
          if (layer.role === 'artist') { writeLastArtist(this.value.trim()); }
          markOverlayEdit(false);
          // An empty line's tab is dimmed; the box keeps the focus.
          var tab = body.querySelector('.art-text-tab.active');
          if (tab) { tab.classList.toggle('is-empty', !this.value.trim()); }
        });
      }
      // An empty Title or Artist box offers what goes there: the take's title, the artist last typed.  Clicking
      // into it puts that in, selected, so typing replaces it and anything else edits it.
      if (lt && !textOf(layer).trim() && suggestedText(layer)) {
        lt.addEventListener('focus', function onFirstFocus() {
          lt.removeEventListener('focus', onFirstFocus);
          if (textOf(layer).trim()) { return; }
          layer.text = suggestedText(layer);
          lt.value = layer.text;
          lt.select();
          markOverlayEdit(false);
          var tab = body.querySelector('.art-text-tab.active');
          if (tab) { tab.classList.remove('is-empty'); }
        });
      }
      var lf = document.getElementById('art-layer-font');
      if (lf) { lf.addEventListener('change', function () { layer.font = this.value; markOverlayEdit(false); }); }
      body.querySelectorAll('[data-layer-flag]').forEach(function (b) {
        b.addEventListener('click', function () {
          var k = this.dataset.layerFlag;
          layer[k] = !layer[k];
          markOverlayEdit(true);
        });
      });
      body.querySelectorAll('[data-layer-align]').forEach(function (b) {
        b.addEventListener('click', function () {
          layer.align = this.dataset.layerAlign;
          markOverlayEdit(true);
        });
      });
      var ls = document.getElementById('art-layer-size');
      if (ls) {
        ls.addEventListener('input', function () {
          layer.size = Number(this.value);
          var out = document.getElementById('art-layer-size-val');
          if (out) { out.textContent = this.value; }
          markOverlayEdit(false);
        });
      }
      var lsp = document.getElementById('art-layer-spacing');
      if (lsp) {
        lsp.addEventListener('input', function () {
          layer.letterSpacing = Number(this.value);
          var out = document.getElementById('art-layer-spacing-val');
          if (out) { out.textContent = this.value; }
          markOverlayEdit(false);
        });
      }
      body.querySelectorAll('[data-swatch]').forEach(function (b) {
        b.addEventListener('click', function () {
          layer.color = this.dataset.swatch;
          markOverlayEdit(true);
        });
      });
      var lc = document.getElementById('art-layer-color');
      if (lc) { lc.addEventListener('input', function () { layer.color = this.value; markOverlayEdit(false); }); }
      var lo = document.getElementById('art-layer-opacity');
      if (lo) {
        lo.addEventListener('input', function () {
          layer.opacity = Number(this.value);
          var out = document.getElementById('art-layer-opacity-val');
          if (out) { out.textContent = this.value + '%'; }
          markOverlayEdit(false);
        });
      }
      var lsh = document.getElementById('art-layer-shadow');
      if (lsh) { lsh.addEventListener('change', function () { layer.shadow = this.value; markOverlayEdit(false); }); }
      var lout = document.getElementById('art-layer-outline');
      if (lout) { lout.addEventListener('change', function () { layer.outline = this.value; markOverlayEdit(true); }); }
      var loutc = document.getElementById('art-layer-outline-color');
      if (loutc) { loutc.addEventListener('input', function () { layer.outlineColor = this.value; markOverlayEdit(false); }); }
      var lbk = document.getElementById('art-layer-backing');
      if (lbk) { lbk.addEventListener('change', function () { layer.backing = this.value; markOverlayEdit(false); }); }
      body.querySelectorAll('[data-anchor]').forEach(function (b) {
        b.addEventListener('click', function () {
          var id = this.dataset.anchor;
          for (var i = 0; i < ANCHOR_POINTS.length; i++) {
            if (ANCHOR_POINTS[i].id === id) {
              layer.x = ANCHOR_POINTS[i].x;
              layer.y = ANCHOR_POINTS[i].y;
              layer.align = ANCHOR_POINTS[i].align;
              break;
            }
          }
          markOverlayEdit(true);
        });
      });
    }

    var borderSel = document.getElementById('art-overlay-border');
    if (borderSel) {
      borderSel.addEventListener('change', function () {
        S.overlay.border = this.value;
        markOverlayEdit(false);
      });
    }
    var applyOpen = document.getElementById('art-btn-apply-open');
    if (applyOpen) {
      applyOpen.addEventListener('click', function () {
        S.applyOpen = true;
        S.applySel = {};
        paintSidebar();
        var panel = document.querySelector('.art-apply-panel');
        if (panel && panel.scrollIntoView) { panel.scrollIntoView({ block: 'nearest' }); }
      });
    }
    body.querySelectorAll('[data-apply-all]').forEach(function (b) {
      b.addEventListener('click', function () {
        var on = this.dataset.applyAll === '1';
        S.applySel = {};
        body.querySelectorAll('[data-apply-take]').forEach(function (cb) {
          cb.checked = on;
          S.applySel[cb.dataset.applyTake] = on;
        });
      });
    });
    body.querySelectorAll('[data-apply-take]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        S.applySel = S.applySel || {};
        S.applySel[this.dataset.applyTake] = this.checked;
      });
    });
    var applyGo = document.getElementById('art-btn-apply-go');
    if (applyGo) { applyGo.addEventListener('click', handleApplyToOthers); }
    var applyCancel = document.getElementById('art-btn-apply-cancel');
    if (applyCancel) { applyCancel.addEventListener('click', function () { S.applyOpen = false; paintSidebar(); }); }
    var revOv = document.getElementById('art-btn-revert-overlay');
    if (revOv) { revOv.addEventListener('click', handleRevertOverlay); }

    // Model tab events
    var mDesc = document.getElementById('art-model-describer');
    if (mDesc) {
      mDesc.addEventListener('change', function () {
        S.model.describer = this.value;
        paintSidebar();
      });
    }
    var mLlm = document.getElementById('art-model-llm-name');
    if (mLlm) { mLlm.addEventListener('input', function () { S.model.llmModel = this.value; }); }
    var mLlmSel = document.getElementById('art-model-llm-select');
    if (mLlmSel) {
      mLlmSel.addEventListener('change', function () {
        if (this.value) {
          S.model.llmModel = this.value;
          var inp = document.getElementById('art-model-llm-name');
          if (inp) { inp.value = this.value; }
        }
      });
    }
    var mFetch = document.getElementById('art-btn-fetch-models');
    if (mFetch) { mFetch.addEventListener('click', handleFetchModels); }
    var mOpenSet = document.getElementById('art-btn-open-settings');
    if (mOpenSet) {
      mOpenSet.addEventListener('click', function () {
        if (typeof window.openSettings === 'function') { window.openSettings(); }
      });
    }
    var mDraw = document.getElementById('art-model-drawer');
    if (mDraw) {
      mDraw.addEventListener('change', function () {
        S.model.drawer = this.value;
        paintSidebar();
        paintFooterActions();
      });
    }
    var mKlein = document.getElementById('art-model-klein');
    if (mKlein) { mKlein.addEventListener('change', function () { S.model.kleinModel = this.value; }); }
    var mImg = document.getElementById('art-model-external-image');
    if (mImg) { mImg.addEventListener('input', function () { S.model.imageModel = this.value; }); }
    var mSeed = document.getElementById('art-model-seed');
    if (mSeed) { mSeed.addEventListener('input', function () { S.model.seed = this.value; paintFooterActions(); }); }
    var mLastSeed = document.getElementById('art-btn-last-seed');
    if (mLastSeed) {
      mLastSeed.addEventListener('click', function () {
        if (S.art && S.art.meta && S.art.meta.seed != null) {
          S.model.seed = String(S.art.meta.seed);
          var inp = document.getElementById('art-model-seed');
          if (inp) { inp.value = S.model.seed; }
          paintFooterActions();
        }
      });
    }
    var mRandSeed = document.getElementById('art-btn-rand-seed');
    if (mRandSeed) {
      mRandSeed.addEventListener('click', function () {
        S.model.seed = String(Math.floor(Math.random() * 2147483647));
        var inp = document.getElementById('art-model-seed');
        if (inp) { inp.value = S.model.seed; }
        paintFooterActions();
      });
    }
    var mCut = document.getElementById('art-model-cutout');
    if (mCut) { mCut.addEventListener('change', function () { S.model.cutOut = Boolean(this.checked); }); }
    var mSave = document.getElementById('art-btn-save-settings');
    if (mSave) { mSave.addEventListener('click', handleSaveProvidersToSettings); }
  }

  function wireCanvasInteraction() {
    var canvas = document.getElementById('art-canvas');
    if (!canvas) { return; }

    var normCoords = function (e) {
      var rect = canvas.getBoundingClientRect();
      return {
        x: (e.clientX - rect.left) / (rect.width || 1),
        y: (e.clientY - rect.top) / (rect.height || 1)
      };
    };

    // A plain click on the picture opens the full view; a press on a text layer
    // (to drag it) or a press that moves does not.
    var press = null;
    canvas.addEventListener('pointerdown', function (e) {
      press = { x: e.clientX, y: e.clientY, onLayer: false };
      if (S.previewBaseOnly || !S.layerBoxes.length) { return; }
      var pt = normCoords(e);
      var hitId = null;
      for (var i = S.layerBoxes.length - 1; i >= 0; i--) {
        var b = S.layerBoxes[i];
        if (pt.x >= b.x1 && pt.x <= b.x2 && pt.y >= b.y1 && pt.y <= b.y2) {
          hitId = b.id;
          break;
        }
      }
      if (!hitId) { return; }
      press.onLayer = true;
      e.preventDefault();
      S.activeLayerId = hitId;
      if (S.tab !== 'text') {
        S.tab = 'text';
        paintSidebar();
        paintFooterActions();
      } else {
        paintSidebar();
      }
      var layer = activeLayer();
      if (!layer) { return; }
      S.drag = {
        layerId: hitId,
        offsetX: pt.x - (layer.x != null ? layer.x : 0.5),
        offsetY: pt.y - (layer.y != null ? layer.y : 0.5),
        snapX: false,
        snapY: false
      };
      if (canvas.setPointerCapture) {
        try { canvas.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ }
      }
      renderCanvas();
    });

    canvas.addEventListener('click', function (e) {
      var p = press;
      press = null;
      if (!p || p.onLayer || Math.abs(e.clientX - p.x) > 4 || Math.abs(e.clientY - p.y) > 4) { return; }
      openFullView();
    });

    canvas.addEventListener('pointermove', function (e) {
      if (!S.drag) {
        var over = false;
        if (!S.previewBaseOnly && S.layerBoxes.length) {
          var hpt = normCoords(e);
          over = S.layerBoxes.some(function (b) {
            return hpt.x >= b.x1 && hpt.x <= b.x2 && hpt.y >= b.y1 && hpt.y <= b.y2;
          });
        }
        canvas.style.cursor = over ? 'grab' : (fullViewSrc() ? 'zoom-in' : 'default');
        return;
      }
      var layer = activeLayer();
      if (!layer || layer.id !== S.drag.layerId) { return; }
      var pt = normCoords(e);
      var nx = Math.max(0.03, Math.min(0.97, pt.x - S.drag.offsetX));
      var ny = Math.max(0.03, Math.min(0.97, pt.y - S.drag.offsetY));
      S.drag.snapX = Math.abs(nx - 0.5) < 0.015;
      S.drag.snapY = Math.abs(ny - 0.5) < 0.015;
      if (S.drag.snapX) { nx = 0.5; }
      if (S.drag.snapY) { ny = 0.5; }
      layer.x = Number(nx.toFixed(4));
      layer.y = Number(ny.toFixed(4));
      markOverlayDirty();
      canvas.style.cursor = 'grabbing';
      paintSidebarTabs();
      paintFooterActions();
      renderCanvas();
    });

    var endDrag = function (e) {
      if (!S.drag) { return; }
      if (canvas.releasePointerCapture && e && e.pointerId != null) {
        try { canvas.releasePointerCapture(e.pointerId); } catch (err) { /* ignore */ }
      }
      S.drag = null;
      canvas.style.cursor = 'grab';
      renderCanvas();
      if (S.overlayDirty) { scheduleOverlaySave(); }
    };
    canvas.addEventListener('pointerup', endDrag);
    canvas.addEventListener('pointercancel', endDrag);
  }

  function ensureArtworkModal() {
    var modal = document.getElementById('artwork-modal');
    if (modal) { return modal; }
    modal = document.createElement('div');
    modal.id = 'artwork-modal';
    modal.className = 'modal artwork-modal hidden';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.setAttribute('aria-label', t('Artwork'));
    var shell = document.createElement('div');
    shell.className = 'modal-box artwork-shell';
    shell.id = 'artwork-shell';
    modal.appendChild(shell);
    modal.addEventListener('click', function (e) {
      if (e.target === modal) { requestClose(); }
    });
    document.body.appendChild(modal);
    return modal;
  }

  /* ------------------------------------------------------------ public lifecycle */
  async function openForTake(takeOrId, initialTab) {
    var take = typeof takeOrId === 'string' ? findTake(takeOrId) : takeOrId;
    if (!take || !take.id) {
      if (typeof window.statusLine === 'function') {
        window.statusLine(t('Choose a take first: click its card.'), 'bad');
      }
      return;
    }
    // A take kept inside another has that take's picture, always: there is nothing of its own to change.
    if ((findTake(take.id) || take).parent_id) {
      if (typeof window.statusLine === 'function') {
        window.statusLine(t('This take shows the picture of the take it is inside: change it there.'), 'bad');
      }
      return;
    }
    // Already open on this take: switch directly to the requested tab (e.g. clicking the live video pill),
    // or keep unsaved text intact rather than starting the studio over.
    if (S.open && S.takeId === take.id) {
      if (initialTab === 'animate' && S.art && S.art.has && window.ArtAnimate) {
        if (S.tab !== 'animate') {
          S.tab = 'animate';
          paintSidebar();
          paintFooterActions();
          renderCanvas();
        }
        return;
      }
      if (overlayUnsaved()) { return; }
    }
    if (S.open && S.takeId !== take.id) {
      await flushOverlaySave();
      if (!(await okToDropOverlay(t('Discard text and switch')))) { return; }
      stopStageVideo();
      commitHistoryDelete();
    }
    var modal = ensureArtworkModal();

    stopPolling();
    S.takeId = take.id;
    S.histSig = '';
    S.take = findTake(take.id) || take;
    S.art = null;
    S.baseImage = null;
    S.baseImageUrl = '';
    S.baseImageLoaded = false;
    S.maximized = readMaximizedPref();
    initDefaultsFromTake(S.take);
    S.pendingTab = initialTab || null;

    S.open = true;
    modal.classList.remove('hidden');
    modal.classList.toggle('artwork-max', S.maximized);
    document.body.classList.add('artwork-open');
    document.body.style.overflow = 'hidden';

    buildShell();
    if (typeof window.requestAnimationFrame === 'function') {
      window.requestAnimationFrame(renderCanvas);
    }

    var tid = S.takeId;
    try {
      var art = await window.api('/api/takes/' + encodeURIComponent(tid) + '/art');
      if (!S.open || S.takeId !== tid) { return; }
      applyArtInfo(art, { initial: true });
      if (isBusyState(art.state)) { schedulePolling(); }
      else if (layoutWaiting(art)) { markOverlayDirty(); }
    } catch (err) {
      if (S.open && S.takeId === tid) {
        setNotice(err.message || t('Could not load artwork details.'), 'bad');
      }
    }
  }

  /* The picture may have changed behind the studio (the full view's Make a new picture or Use the default
     background, which is the app's and not the studio's): read it again.  A picture still being made is watched by
     the poll, which handles its landing; one already made is taken up here the same way. */
  async function refresh() {
    if (!S.open || !S.takeId) { return; }
    var tid = S.takeId;
    var latest;
    try {
      latest = await window.api('/api/takes/' + encodeURIComponent(tid) + '/art');
    } catch (err) { return; }
    if (!S.open || S.takeId !== tid) { return; }
    var prev = S.art || {};
    if (isBusyState(latest.state)) {
      applyArtInfo(latest, { syncOverlay: false });
      return;
    }
    if (latest.v === prev.v && latest.has === prev.has && latest.plain === prev.plain &&
        (latest.history || []).length === (prev.history || []).length) {
      applyArtInfo(latest, { syncOverlay: false });
      return;
    }
    cancelOverlaySave();
    if (!latest.has) {
      // The default background: no cover, so no text on it either.
      applyArtInfo(latest, { syncOverlay: true });
    } else {
      applyArtInfo(latest, { syncOverlay: false });
      if (latest.state === 'failed') {
        setNotice(tr(latest.error) || t('Artwork generation failed.'), 'bad');
      } else {
        // A new picture is saved without text: the editor's text goes onto it, as when the studio made it.
        if (hasActiveOverlay() && !latest.has_base) { markOverlayDirty(); }
        setNotice(t('New artwork is ready.'), 'good');
      }
    }
    await refreshTakesAndSync();
  }

  /* Close, saving any text still waiting first, and asking only when it could not be saved (a picture is being
     made, or the save failed).  Every way out (×, Esc, A, the backdrop) comes here. */
  async function requestClose() {
    if (!S.open || S.closing) { return; }
    S.closing = true;
    try {
      await flushOverlaySave();
      if (overlayUnsaved()) {
        if (!(await okToDropOverlay(t('Discard and close')))) { return; }
        S.overlayDirty = false;
      }
    } finally {
      S.closing = false;
    }
    close();
  }

  /* Esc: a text box or list in the studio lets go of the focus first, so typing then Esc doesn't close it. */
  function handleEscape(event) {
    var shell = document.getElementById('artwork-shell');
    var el = document.activeElement;
    if (shell && el && shell.contains(el) &&
        (el.tagName === 'TEXTAREA' || el.tagName === 'SELECT' ||
         (el.tagName === 'INPUT' && !/^(checkbox|radio|button|range|color|file)$/i.test(el.type)))) {
      if (event) { event.preventDefault(); }
      el.blur();
      return;
    }
    requestClose();
  }

  /* The Animate stage's video plays its own sound, which the bottom player cannot stop: it stops with the studio. */
  function stopStageVideo() {
    var video = document.getElementById('art-anim-video');
    if (video && !video.paused) { video.pause(); }
    // A video left full screen in a hidden studio stays in the top layer, and its invisible backdrop takes every
    // click on the page beneath.  (F11's full screen is the browser's own, not an element's: it stays.)
    if (document.fullscreenElement && document.exitFullscreen) {
      document.exitFullscreen().catch(function () {});
    }
  }

  function close() {
    var modal = document.getElementById('artwork-modal');
    if (window.ArtAnimate) { window.ArtAnimate.leave(); }
    stopStageVideo();
    commitHistoryDelete();
    commitUploadDelete();
    hideHistPeek();
    stopPolling();
    // Closed some other way than requestClose: text still waiting is saved on the way out.
    cancelOverlaySave();
    if (S.overlayDirty) { saveOverlayNow(); }
    S.open = false;
    S.drag = null;
    if (modal) { modal.classList.add('hidden'); }
    document.body.classList.remove('artwork-open');
    if (!(typeof window.editorOpen === 'function' && window.editorOpen()) &&
        !(window.Jam && window.Jam.isOpen && window.Jam.isOpen())) {
      document.body.style.overflow = '';
    }
  }

  function toggleForTake(takeOrId) {
    var tid = typeof takeOrId === 'string' ? takeOrId : (takeOrId && takeOrId.id);
    if (S.open && (!tid || S.takeId === tid)) {
      if (window.WindowManager) {
        var st = window.WindowManager.state('artwork-modal');
        if ((st && st.minimized) || window.WindowManager.topmost() !== 'artwork-modal') {
          window.WindowManager.minimize('artwork-modal', false);
          window.WindowManager.bringToFront('artwork-modal');
          return;
        }
      }
      requestClose();
      return;
    }
    openForTake(takeOrId);
  }

  function isOpen() {
    return Boolean(S.open);
  }

  if (typeof window !== 'undefined') {
    window.addEventListener('resize', function () {
      if (S.open) { renderCanvas(); }
    });
    var modalEl = document.getElementById('artwork-modal');
    if (modalEl) {
      modalEl.addEventListener('click', function (e) {
        if (e.target === modalEl) { requestClose(); }
      });
    }
    // A removal still waiting out its Undo is carried out when the page goes.
    window.addEventListener('pagehide', function () {
      var u = S.pendingUpDel;
      if (u) {
        S.pendingUpDel = null;
        try { fetch('/api/art/uploads/' + encodeURIComponent(u.id) + '?force=true', { method: 'DELETE', keepalive: true }); } catch (err) { /* ignore */ }
      }
      var p = S.pendingHistDel;
      if (!p) { return; }
      S.pendingHistDel = null;
      try { fetch(historyDeleteUrl(p), { method: 'DELETE', keepalive: true }); } catch (err) { /* ignore */ }
    });
    window.ArtworkStudio = {
      openForTake: openForTake,
      toggleForTake: toggleForTake,
      close: requestClose,
      forceClose: close,
      escape: handleEscape,
      refresh: refresh,
      payloadForTake: payloadForTake,
      isOpen: isOpen,
      animation: {
        isOpen: isOpen,
        tab: function () { return S.tab; },
        takeId: function () { return S.takeId; },
        repaint: function () { paintSidebar(); paintFooterActions(); },
        repaintFoot: function () {
          paintFooterActions();
          if (S.tab === 'animate' && window.ArtAnimate) {
            window.ArtAnimate.paintStage(document.querySelector('#artwork-shell .art-canvas-wrap'));
          }
        },
        textLayer: animationTextLayer
      }
    };
  }
})();
