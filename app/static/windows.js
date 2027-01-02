/* Synology DSM-inspired Desktop Window Manager for Yeufonic.
   Turns every modal, studio workspace, and utility panel into a consistent desktop-style window:
   - Smooth Pointer-Events titlebar dragging (mouse, trackpad, pen, touch)
   - 8-direction perimeter halo edge & corner resizing (never scrolls away or blocks scrollbars)
   - Aero edge-snap previews (top edge maximize, left/right 50% split-screen tiling)
   - Double-click titlebar to maximize/restore; drag maximized window to proportionally restore
   - Minimize to floating Window Dock bar above the transport player
   - Active window focus & z-index bring-to-front stacking across multiple open windows
   - Topmost-focused Escape key routing (ignoring minimized windows)
   - Persistent per-window geometry in localStorage with automatic viewport clamping */
(function (window, document) {
  'use strict';

  var STORAGE_KEY = 'yeufonic.wm.v1';
  var BASE_Z = 60;
  var MODAL_BASE_Z = 1000;
  var CASCADE_STEP = 26;

  var t = (window.I18N && window.I18N.t) || window.t || function (s) { return s; };

  /* Per-window specifications across all 37 app panels/modals.
     Tiers:
     - 'floating': modeless desktop window (unblurred pass-through workspace behind, multi-window focus & dock)
     - 'studio-scrim': exclusive audio/mic studio (light unblurred scrim while visible, unblocked when minimized)
     - 'modal': blocking prompt / quick picker (high z-index scrim, draggable header, no dock/maximize clutter) */
  var SPECS = {
    'editor-modal': {
      tier: 'floating', headSel: '.ed-head', minW: 540, minH: 400, autoHeight: false,
      nativeMaxId: 'editor-max', nativeMaxCls: 'editor-max',
      titleFn: function () {
        var h = document.getElementById('headline');
        return (h && h.textContent.trim()) || t('Editor');
      },
      closeFn: function () { if (typeof window.closeEditor === 'function') { window.closeEditor(); } }
    },
    'score-modal': {
      tier: 'floating', headSel: '.modal-head', minW: 540, minH: 380, autoHeight: false,
      nativeMaxId: 'score-maximize', nativeMaxCls: 'maximized', nativeMaxOnBox: true,
      escapeFn: function (ev) {
        if (typeof window.scoreView === 'function' && window.scoreView() === 'roll' &&
            window.PianoRoll && window.PianoRoll.hasSelection && window.PianoRoll.hasSelection()) {
          if (ev) { ev.preventDefault(); }
          window.PianoRoll.clearSelection();
          return;
        }
        if (typeof window.closeScoreEditor === 'function') { window.closeScoreEditor(); }
      },
      closeFn: function () { if (typeof window.closeScoreEditor === 'function') { window.closeScoreEditor(); } }
    },
    'jam-modal': {
      tier: 'floating', headSel: '.jam-topbar', minW: 580, minH: 400, autoHeight: false,
      nativeMaxId: 'jam-max', nativeMaxCls: 'jam-max', dynamicShell: true,
      titleFn: function (rec) {
        var t1 = rec.box.querySelector('.jam-title');
        var t2 = rec.box.querySelector('.jam-seed-name');
        var base = (t1 && t1.textContent.trim()) || t('Jam');
        var sub = (t2 && t2.textContent.trim()) || '';
        return sub ? (base + ': ' + sub) : base;
      },
      closeFn: function () { if (window.Jam && typeof window.Jam.close === 'function') { window.Jam.close(); } }
    },
    'artwork-modal': {
      tier: 'floating', headSel: '.art-topbar', minW: 560, minH: 400, autoHeight: false,
      nativeMaxId: 'art-btn-max', nativeMaxCls: 'artwork-max', dynamicShell: true,
      titleFn: function (rec) {
        var t1 = rec.box.querySelector('.art-heading');
        var t2 = rec.box.querySelector('.art-take-name');
        var base = (t1 && t1.textContent.trim()) || t('Artwork');
        var sub = (t2 && t2.textContent.trim()) || '';
        return (sub && sub !== base) ? (base + ': ' + sub) : base;
      },
      escapeFn: function (ev) {
        if (window.ArtworkStudio) {
          if (typeof window.ArtworkStudio.escape === 'function') { window.ArtworkStudio.escape(ev); }
          else if (typeof window.ArtworkStudio.close === 'function') { window.ArtworkStudio.close(); }
        }
      },
      closeFn: function () {
        var btn = document.getElementById('art-btn-close');
        if (btn) { btn.click(); }
        else if (window.ArtworkStudio && typeof window.ArtworkStudio.close === 'function') { window.ArtworkStudio.close(); }
      }
    },
    'storyboard-modal': {
      tier: 'floating', headSel: '.modal-head', minW: 580, minH: 420, autoHeight: false, dynamicShell: true,
      titleFn: function () { return t('Storyboard'); },
      closeFn: function () {
        var btn = document.getElementById('sb-cancel');
        if (btn) { btn.click(); }
      }
    },
    'refine-modal': {
      tier: 'floating', headSel: '.refine-head', minW: 580, minH: 400, autoHeight: false, dynamicShell: true,
      titleFn: function (rec) {
        var t1 = rec.box.querySelector('.refine-mark');
        var t2 = rec.box.querySelector('.refine-take');
        var base = (t1 && t1.textContent.trim()) || t('Refine');
        var sub = (t2 && t2.textContent.trim()) || '';
        return sub ? (base + ': ' + sub) : base;
      },
      closeFn: function () {
        var btn = document.getElementById('refine-close');
        if (btn) { btn.click(); }
        else if (window.Refine && typeof window.Refine.close === 'function') { window.Refine.close(); }
      }
    },
    'recorder-modal': {
      tier: 'floating', headSel: '.modal-head', minW: 520, minH: 400, autoHeight: true,
      closeFn: function () {
        if (window.Recorder && typeof window.Recorder.closeModal === 'function') { window.Recorder.closeModal(); }
      }
    },
    'theme-modal': {
      tier: 'floating', headSel: '.tm-head, .modal-head', minW: 520, minH: 380, autoHeight: false, dynamicShell: true,
      closeFn: function () {
        if (window.CustomThemes && typeof window.CustomThemes.closeBuilder === 'function') { window.CustomThemes.closeBuilder(); }
      }
    },
    'logs-panel': {
      tier: 'floating', directPanel: true, headSel: '.logs-head', minW: 440, minH: 220, autoHeight: false,
      closeFn: function () {
        var btn = document.getElementById('logs-close');
        if (btn) { btn.click(); }
        else if (typeof window.closeLogsModal === 'function') { window.closeLogsModal(); }
      }
    },
    'rack-panel': {
      tier: 'floating', directPanel: true, headSel: '.rack-header', resizable: false,
      titleFn: function () {
        var n = document.getElementById('rack-take-name');
        var sub = (n && n.textContent.trim()) || '';
        return sub ? (t('Mastering Rack') + ': ' + sub) : t('Mastering Rack');
      },
      closeFn: function () {
        if (window.Rack && typeof window.Rack.toggle === 'function') { window.Rack.toggle(false); }
      }
    },
    'storage-modal': { tier: 'floating', headSel: '.modal-head', minW: 480, minH: 320, autoHeight: true,
      closeFn: function () { if (typeof window.closeStorage === 'function') { window.closeStorage(); } } },
    'settings-modal': { tier: 'floating', headSel: '.modal-head', minW: 420, minH: 300, autoHeight: true,
      closeFn: function () { if (typeof window.closeSettings === 'function') { window.closeSettings(); } } },
    'details-modal': { tier: 'floating', headSel: '.modal-head', minW: 380, minH: 240, autoHeight: true,
      closeFn: function () { if (typeof window.closeDetails === 'function') { window.closeDetails(); } } },
    'about-modal': { tier: 'floating', headSel: '.modal-head', minW: 360, minH: 220, autoHeight: true,
      closeFn: function () { if (typeof window.closeAbout === 'function') { window.closeAbout(); } } },
    'hotkeys-modal': { tier: 'floating', headSel: '.modal-head', minW: 400, minH: 280, autoHeight: true,
      closeFn: function () { if (typeof window.closeHotkeys === 'function') { window.closeHotkeys(); } } },
    'advanced-take-modal': { tier: 'floating', headSel: '.modal-head', minW: 440, minH: 300, autoHeight: true,
      closeFn: function () { if (typeof window.closeAdvancedModal === 'function') { window.closeAdvancedModal(); } } },
    'identities-modal': { tier: 'floating', headSel: '.modal-head', minW: 520, minH: 360, autoHeight: true,
      closeFn: function () { if (typeof window.closeIdentities === 'function') { window.closeIdentities(); } } },
    'voices-modal': { tier: 'floating', headSel: '.modal-head', minW: 520, minH: 360, autoHeight: true,
      closeFn: function () {
        var btn = document.getElementById('voices-close');
        if (btn) { btn.click(); }
      } },
    'train-modal': { tier: 'floating', headSel: '.modal-head', minW: 440, minH: 280, autoHeight: true,
      closeFn: function () { if (typeof window.closeTrain === 'function') { window.closeTrain(); } } },
    'expand-modal': { tier: 'floating', headSel: '.modal-head', minW: 420, minH: 280, autoHeight: true,
      closeFn: function () {
        if (typeof window.closeExpandModal === 'function') { window.closeExpandModal(); }
        else {
          var btn = document.getElementById('expand-cancel');
          if (btn) { btn.click(); }
        }
      } },
    'write-modal': { tier: 'floating', headSel: '.modal-head', minW: 420, minH: 280, autoHeight: true,
      closeFn: function () { if (typeof window.closeWrite === 'function') { window.closeWrite(); } } },
    'steps-modal': { tier: 'floating', headSel: '.modal-head', minW: 440, minH: 260, autoHeight: true,
      closeFn: function () { if (typeof window.closeLoraSteps === 'function') { window.closeLoraSteps(); } } },
    'variations-modal': { tier: 'floating', headSel: '.modal-head', minW: 440, minH: 280, autoHeight: true,
      closeFn: function () { if (typeof window.closeVariations === 'function') { window.closeVariations(); } } },
    'tracks-modal': { tier: 'floating', headSel: '.modal-head', minW: 420, minH: 260, autoHeight: true,
      closeFn: function () {
        var btn = document.getElementById('tracks-close');
        if (btn) { btn.click(); }
      } },
    'compare-modal': { tier: 'floating', headSel: '.modal-head', minW: 460, minH: 280, autoHeight: true,
      closeFn: function () { if (typeof window.closeCompare === 'function') { window.closeCompare(); } } },
    'tries-modal': { tier: 'floating', headSel: '.modal-head', minW: 380, minH: 240, autoHeight: true,
      closeFn: function () { if (typeof window.closeTries === 'function') { window.closeTries(); } } },
    'stems-modal': { tier: 'floating', headSel: '.modal-head', minW: 380, minH: 240, autoHeight: true,
      closeFn: function () { if (typeof window.closeStemsModal === 'function') { window.closeStemsModal(); } } },
    'save-modal': { tier: 'floating', headSel: '.modal-head', minW: 400, minH: 240, autoHeight: true,
      closeFn: function () { if (typeof window.closeSaveModal === 'function') { window.closeSaveModal(); } } },
    'lyrics-modal': { tier: 'floating', headSel: '.modal-head', minW: 440, minH: 320, autoHeight: false,
      closeFn: function () { if (typeof window.closeLyricsEditor === 'function') { window.closeLyricsEditor(); } } },
    'note-modal': { tier: 'floating', headSel: '.modal-head', minW: 360, minH: 240, autoHeight: true,
      closeFn: function () {
        var btn = document.getElementById('note-cancel');
        if (btn) { btn.click(); }
      } },
    'move-modal': { tier: 'modal', headSel: '.modal-head', minW: 340, minH: 200, autoHeight: true, resizable: true,
      closeFn: function () { if (typeof window.closeMoveModal === 'function') { window.closeMoveModal(); } } },
    'playlist-picker-modal': { tier: 'modal', headSel: '.modal-head', minW: 340, minH: 200, autoHeight: true, resizable: true,
      closeFn: function () { if (typeof window.closePlaylistPicker === 'function') { window.closePlaylistPicker(); } } },
    'playlist-edit-modal': { tier: 'modal', headSel: '.modal-head', minW: 360, minH: 220, autoHeight: true, resizable: true,
      closeFn: function () { if (typeof window.closePlaylistEditModal === 'function') { window.closePlaylistEditModal(); } } },
    'picstyle-modal': { tier: 'modal', headSel: '.modal-head', minW: 380, minH: 260, autoHeight: true, resizable: true,
      closeFn: function (rec) {
        if (rec.host && typeof rec.host._cancel === 'function') { rec.host._cancel(); }
        else {
          var btn = document.getElementById('picstyle-cancel');
          if (btn) { btn.click(); } else if (rec.host) { rec.host.remove(); }
        }
      } },
    'confirm-modal': { tier: 'modal', headSel: '.modal-head', minW: 320, minH: 150, autoHeight: true, resizable: false,
      closeFn: function () { if (typeof window.closeConfirmModal === 'function') { window.closeConfirmModal(null); } } },
    'sung-modal': { tier: 'modal', headSel: '.modal-head', minW: 340, minH: 160, autoHeight: true, resizable: false,
      closeFn: function () { if (typeof window.closeSungWarning === 'function') { window.closeSungWarning(); } } },
    'update-modal': { tier: 'modal', headSel: '.modal-head', minW: 360, minH: 180, autoHeight: true, resizable: false,
      closeFn: function () {
        if (typeof window.closeUpdateModal === 'function') { window.closeUpdateModal(); }
        else {
          var btn = document.getElementById('update-modal-close');
          if (btn) { btn.click(); }
        }
      } },
    'llm-alert-modal': { tier: 'modal', headSel: '.modal-head', minW: 360, minH: 180, autoHeight: true, resizable: false,
      closeFn: function () { if (typeof window.handleLLMSessionAction === 'function') { window.handleLLMSessionAction('dismiss'); } } }
  };

  var SKIP_IDS = { 'visualizer-modal': true };
  var INTERACTIVE_SEL = 'button, input, select, textarea, a, label, [role="button"], [role="tab"], [contenteditable="true"], .ed-tabs, .modes, .ed-take-tools, .jam-scope, .logs-filters, .logs-source-filters, .wm-win-btns';

  var registry = Object.create(null);   // id -> record
  var focusOrder = [];                  // ids ordered back-to-front
  var openOrder = [];                   // stable window-open order for taskbar tabs
  var savedPrefs = loadStorage();
  var saveTimer = 0;
  var resizeRaf = 0;
  var dockEl = null;
  var snapPreviewEl = null;
  var activeGesture = null;
  var syncingMax = false;

  function loadStorage() {
    try {
      var raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
      return (raw && typeof raw === 'object') ? raw : {};
    } catch (e) {
      return {};
    }
  }

  function scheduleSave() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(function () {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(savedPrefs)); } catch (e) {}
    }, 180);
  }

  function playerHeight() {
    var p = document.querySelector('.player');
    if (!p || p.classList.contains('hidden')) { return 0; }
    var r = p.getBoundingClientRect();
    return (r.height > 0 && r.top < window.innerHeight) ? Math.round(r.height) : 0;
  }

  function desktopBounds() {
    var vw = Math.max(320, window.innerWidth || document.documentElement.clientWidth || 1280);
    var vh = Math.max(240, window.innerHeight || document.documentElement.clientHeight || 800);
    var ph = playerHeight();
    return { vw: vw, vh: vh, ph: ph, workH: Math.max(200, vh - ph) };
  }

  function notifyContentResize() {
    if (resizeRaf) { return; }
    resizeRaf = requestAnimationFrame(function () {
      resizeRaf = 0;
      try { window.dispatchEvent(new CustomEvent('wm:resize')); } catch (e) {}
      try { window.dispatchEvent(new Event('resize')); } catch (e) {}
    });
  }

  function setHoverCursor(dir) {
    var root = document.documentElement;
    if (dir) {
      if (root.dataset.wmCursor !== dir) { root.dataset.wmCursor = dir; }
    } else if (root.dataset.wmCursor) {
      delete root.dataset.wmCursor;
    }
  }

  function defaultSpecFor(host, box) {
    var isNarrow = box && box.classList.contains('narrow');
    return {
      tier: 'floating',
      headSel: '.modal-head, header',
      minW: isNarrow ? 360 : 480,
      minH: isNarrow ? 220 : 320,
      autoHeight: Boolean(isNarrow),
      resizable: true
    };
  }

  function isHostOpen(rec) {
    if (!rec || !rec.host || !rec.host.isConnected) { return false; }
    if (rec.minimized) { return true; }
    if (rec.id === 'rack-panel') { return rec.host.classList.contains('is-open'); }
    return !rec.host.classList.contains('hidden');
  }

  function isVisibleWindow(rec) {
    return isHostOpen(rec) && !rec.minimized;
  }

  function getWindowTitle(rec) {
    if (rec.spec.titleFn) {
      var custom = rec.spec.titleFn(rec);
      if (custom) { return custom; }
    }
    var head = getHeader(rec);
    if (head) {
      var titleEl = head.querySelector('h1, h2, h3, strong');
      if (titleEl && titleEl.textContent.trim()) { return titleEl.textContent.trim(); }
    }
    var labelledBy = rec.host.getAttribute('aria-labelledby');
    if (labelledBy) {
      var lbl = document.getElementById(labelledBy);
      if (lbl && lbl.textContent.trim()) { return lbl.textContent.trim(); }
    }
    return rec.host.getAttribute('aria-label') || rec.id.replace(/-modal$|-panel$/, '');
  }

  function getHeader(rec) {
    if (!rec || !rec.box) { return null; }
    return rec.box.querySelector(rec.spec.headSel || '.modal-head');
  }

  function closeWindow(rec, fromEscape, ev) {
    if (!rec) { return; }
    if (rec.minimized) { setMinimized(rec, false); }
    if (fromEscape && typeof rec.spec.escapeFn === 'function') {
      rec.spec.escapeFn(ev);
      return;
    }
    if (typeof rec.spec.closeFn === 'function') {
      rec.spec.closeFn(rec);
      if (!isHostOpen(rec)) { return; }
    }
    var head = getHeader(rec);
    var closeBtn = (head && head.querySelector('[id$="-close"], [id$="-close-btn"], .modal-close, .refine-close, .rec-close-btn, [data-jam-act="close"], [data-tm-act="close"]')) ||
      rec.box.querySelector('[id$="-close"], [id$="-cancel"]');
    if (closeBtn) { closeBtn.click(); }
  }

  /* ------------------------------------------------------------ Focus & Z-Index Stack */

  function syncScrollLock() {
    var needsLock = false;
    Object.keys(registry).forEach(function (id) {
      var rec = registry[id];
      if (!isVisibleWindow(rec)) { return; }
      if (rec.spec.tier === 'modal' || rec.spec.tier === 'studio-scrim') {
        needsLock = true;
      }
    });
    document.body.classList.toggle('wm-lock-scroll', needsLock);
  }

  function restackWindows() {
    var floatingZ = BASE_Z;
    var modalZ = MODAL_BASE_Z;
    var topVisibleId = null;

    focusOrder = focusOrder.filter(function (id) { return Boolean(registry[id]); });
    focusOrder.forEach(function (id) {
      var rec = registry[id];
      if (!isHostOpen(rec)) {
        if (rec && rec.id === 'rack-panel') { rec.host.style.zIndex = ''; }
        return;
      }
      if (rec.spec.tier === 'modal') {
        modalZ += 2;
        if (rec.id !== 'picstyle-modal' || !(window.Visualizer && window.Visualizer.isOpen)) {
          rec.host.style.zIndex = String(modalZ);
        }
      } else {
        floatingZ += 1;
        if (floatingZ > 88) { floatingZ = 88; }
        if (rec.id === 'rack-panel' && document.body.classList.contains('visualizer-open')) {
          rec.host.style.zIndex = '';
        } else {
          rec.host.style.zIndex = String(floatingZ);
        }
      }
      if (!rec.minimized) {
        topVisibleId = id;
      }
    });

    Object.keys(registry).forEach(function (id) {
      var rec = registry[id];
      var focused = (id === topVisibleId) && isVisibleWindow(rec);
      rec.box.classList.toggle('wm-focused', focused);
      rec.host.classList.toggle('wm-host-focused', focused);
    });
    syncScrollLock();
    paintDock();
  }

  function bringToFront(id) {
    var rec = registry[id];
    if (!rec) { return; }
    var idx = focusOrder.indexOf(id);
    if (idx >= 0) { focusOrder.splice(idx, 1); }
    focusOrder.push(id);
    restackWindows();
  }

  function topmostVisibleWindow() {
    for (var i = focusOrder.length - 1; i >= 0; i--) {
      var rec = registry[focusOrder[i]];
      if (rec && isVisibleWindow(rec)) { return rec; }
    }
    return null;
  }

  /* ------------------------------------------------------------ Geometry & Clamping */

  function updateResponsiveClasses(rec, w) {
    if (!rec || !rec.box || rec.id === 'rack-panel') { return; }
    var width = w || rec.box.offsetWidth || 0;
    if (!width) { return; }
    rec.box.classList.toggle('wm-narrow', width < 960);
    rec.box.classList.toggle('wm-compact', width < 680);
  }

  function clampRect(rec, rect) {
    var b = desktopBounds();
    var isSnapped = rec.snap === 'left' || rec.snap === 'right';
    var pad = isSnapped ? 0 : 8;
    var minW = Math.min(rec.spec.minW || 360, b.vw - 16);
    var minH = Math.min(rec.spec.minH || 200, b.workH - 16);
    var w = Math.max(minW, Math.min(b.vw - pad, Math.round(rect.width || minW)));
    var h = rect.height != null ? Math.max(minH, Math.min(b.workH - pad, Math.round(rect.height))) : null;
    var minLeft = Math.min(0, 140 - w);
    var maxLeft = Math.max(0, b.vw - 120);
    var left = Math.max(minLeft, Math.min(maxLeft, Math.round(rect.left)));
    var maxTop = Math.max(0, b.workH - 46);
    var top = Math.max(0, Math.min(maxTop, Math.round(rect.top)));
    return { left: left, top: top, width: w, height: h };
  }

  function applyFloatingRect(rec, rect, lockHeight, persist) {
    var c = clampRect(rec, rect);
    rec.rect = c;
    rec.heightLocked = Boolean(lockHeight && c.height != null);
    rec.placed = true;
    rec.box.classList.add('wm-placed');
    rec.box.classList.toggle('wm-height-locked', rec.heightLocked);
    rec.box.style.left = c.left + 'px';
    rec.box.style.top = c.top + 'px';
    rec.box.style.width = c.width + 'px';
    if (rec.heightLocked && c.height != null) {
      rec.box.style.height = c.height + 'px';
    } else if (rec.spec.autoHeight) {
      rec.box.style.height = '';
    } else if (c.height != null) {
      rec.box.classList.add('wm-height-locked');
      rec.heightLocked = true;
      rec.box.style.height = c.height + 'px';
    }
    if (rec.spec.directPanel) {
      rec.box.style.right = 'auto';
      rec.box.style.bottom = 'auto';
    }
    updateResponsiveClasses(rec, c.width);
    updateControlStates(rec);
    if (persist !== false && rec.spec.tier !== 'modal') {
      savedPrefs[rec.id] = {
        left: c.left,
        top: c.top,
        width: c.width,
        height: rec.heightLocked ? c.height : null,
        heightLocked: rec.heightLocked,
        maximized: Boolean(rec.maximized),
        snap: rec.snap || null
      };
      scheduleSave();
    }
  }

  function clearPlacement(rec, clearSaved) {
    rec.placed = false;
    rec.heightLocked = false;
    rec.snap = null;
    rec.preSnapRect = null;
    rec.preMaxRect = null;
    rec.rect = null;
    if (rec.maximized) {
      setMaximized(rec, false, false);
    }
    rec.box.classList.remove('wm-placed', 'wm-height-locked', 'wm-snapped');
    rec.box.style.left = '';
    rec.box.style.top = '';
    rec.box.style.width = '';
    rec.box.style.height = '';
    if (rec.spec.directPanel) {
      rec.box.style.right = '';
      rec.box.style.bottom = '';
    }
    if (clearSaved) {
      delete savedPrefs[rec.id];
      scheduleSave();
    }
    requestAnimationFrame(function () {
      updateResponsiveClasses(rec);
      updateControlStates(rec);
      notifyContentResize();
    });
  }

  /* ------------------------------------------------------------ Maximize & Edge Snap */

  function isNativeMaximized(rec) {
    if (!rec.spec.nativeMaxCls) { return false; }
    return rec.host.classList.contains(rec.spec.nativeMaxCls) || rec.box.classList.contains(rec.spec.nativeMaxCls);
  }

  function syncNativeMaximizeUI(rec, on) {
    if (!rec.spec.nativeMaxCls) { return; }
    var btn = rec.spec.nativeMaxId ? document.getElementById(rec.spec.nativeMaxId) : null;
    if (btn && isNativeMaximized(rec) !== on) {
      btn.click();
    }
    rec.host.classList.toggle(rec.spec.nativeMaxCls, on);
    if (rec.spec.nativeMaxOnBox) { rec.box.classList.toggle(rec.spec.nativeMaxCls, on); }
    if (btn && rec.id !== 'score-modal') {
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      var tip = on ? t('Back to the usual size') : t('Fill the window');
      btn.title = tip;
      btn.setAttribute('aria-label', tip);
    } else if (rec.id === 'score-modal' && typeof window.paintScoreMaximized === 'function') {
      window.paintScoreMaximized();
    }
  }

  function setMaximized(rec, on, persist) {
    if (!rec || rec.spec.resizable === false || rec.spec.tier === 'modal' || rec.id === 'rack-panel') { return; }
    on = Boolean(on);
    if (on && !rec.maximized && !rec.snap) {
      if (rec.placed && rec.rect) {
        rec.preMaxRect = {
          left: rec.rect.left, top: rec.rect.top, width: rec.rect.width,
          height: rec.heightLocked ? rec.rect.height : null,
          wasPlaced: true, wasHeightLocked: rec.heightLocked
        };
      } else if (isVisibleWindow(rec) && !isNativeMaximized(rec)) {
        var cur = rec.box.getBoundingClientRect();
        if (cur.width > 0 && cur.height > 0) {
          rec.preMaxRect = {
            left: cur.left, top: cur.top, width: cur.width,
            height: !rec.spec.autoHeight ? cur.height : null,
            wasPlaced: false, wasHeightLocked: false
          };
        }
      }
    }
    var prevSync = syncingMax;
    syncingMax = true;
    try {
      rec.maximized = on;
      if (on) { rec.snap = null; rec.box.classList.remove('wm-snapped'); }
      rec.host.classList.toggle('wm-host-maximized', on);
      rec.box.classList.toggle('wm-maximized', on);
      syncNativeMaximizeUI(rec, on);
    } finally {
      syncingMax = prevSync;
    }

    if (!on && rec.preMaxRect) {
      var pm = rec.preMaxRect;
      rec.preMaxRect = null;
      if (pm.wasPlaced) {
        applyFloatingRect(rec, pm, pm.wasHeightLocked, false);
      } else {
        rec.box.classList.remove('wm-placed', 'wm-height-locked');
        rec.box.style.left = '';
        rec.box.style.top = '';
        rec.box.style.width = '';
        rec.box.style.height = '';
        rec.placed = false;
        rec.heightLocked = false;
      }
    }

    updateControlStates(rec);
    requestAnimationFrame(function () {
      updateResponsiveClasses(rec);
      notifyContentResize();
    });

    if (persist !== false && rec.spec.tier !== 'modal') {
      var curPref = savedPrefs[rec.id] || {};
      curPref.maximized = on;
      if (on) { curPref.snap = null; }
      savedPrefs[rec.id] = curPref;
      scheduleSave();
    }
  }

  function applySnap(rec, side) {
    if (!rec || rec.spec.resizable === false || rec.spec.tier === 'modal' || rec.id === 'rack-panel') { return; }
    if (side === 'top') {
      setMaximized(rec, true, true);
      return;
    }
    if (!rec.snap && !rec.maximized) {
      if (rec.placed && rec.rect) {
        rec.preSnapRect = {
          left: rec.rect.left, top: rec.rect.top, width: rec.rect.width,
          height: rec.heightLocked ? rec.rect.height : null,
          wasPlaced: true, wasHeightLocked: rec.heightLocked
        };
      } else {
        var cur = rec.box.getBoundingClientRect();
        if (cur.width > 0 && cur.height > 0) {
          rec.preSnapRect = {
            left: cur.left, top: cur.top, width: cur.width,
            height: !rec.spec.autoHeight ? cur.height : null,
            wasPlaced: false, wasHeightLocked: false
          };
        }
      }
    }
    if (rec.maximized) {
      var prevSnapSync = syncingMax;
      syncingMax = true;
      try {
        rec.maximized = false;
        rec.host.classList.remove('wm-host-maximized');
        rec.box.classList.remove('wm-maximized');
        syncNativeMaximizeUI(rec, false);
      } finally {
        syncingMax = prevSnapSync;
      }
    }
    var b = desktopBounds();
    var halfW = Math.floor(b.vw / 2);
    var target = side === 'left'
      ? { left: 0, top: 0, width: halfW, height: b.workH }
      : { left: b.vw - halfW, top: 0, width: halfW, height: b.workH };
    rec.snap = side;
    rec.box.classList.add('wm-snapped');
    applyFloatingRect(rec, target, true, true);
    notifyContentResize();
  }

  /* ------------------------------------------------------------ Minimize & Multi-Window Switcher Bar */

  function ensureDock() {
    if (dockEl && dockEl.isConnected) { return dockEl; }
    dockEl = document.getElementById('wm-dock');
    if (!dockEl) {
      dockEl = document.createElement('div');
      dockEl.id = 'wm-dock';
      dockEl.className = 'wm-dock hidden';
      dockEl.setAttribute('role', 'toolbar');
      dockEl.setAttribute('aria-label', t('Minimise'));
      document.body.appendChild(dockEl);
      dockEl.addEventListener('click', function (e) {
        var closeBtn = e.target.closest('[data-wm-dock-close]');
        if (closeBtn) {
          e.stopPropagation();
          var targetRec = registry[closeBtn.dataset.wmDockClose];
          if (targetRec) { closeWindow(targetRec, false); }
          return;
        }
        var pill = e.target.closest('[data-wm-dock-id]');
        if (pill) {
          var rec = registry[pill.dataset.wmDockId];
          if (!rec) { return; }
          var top = topmostVisibleWindow();
          if (rec.minimized) {
            setMinimized(rec, false);
            bringToFront(rec.id);
          } else if (top && top.id === rec.id) {
            setMinimized(rec, true);
          } else {
            bringToFront(rec.id);
          }
        }
      });
    }
    return dockEl;
  }

  function setMinimized(rec, on) {
    if (!rec || rec.spec.tier === 'modal') { return; }
    var want = Boolean(on);
    if (rec.minimized === want) { return; }
    rec._wmMinimizing = true;
    try {
      rec.minimized = want;
      rec.host.classList.toggle('wm-minimized', want);
      rec.box.classList.toggle('wm-box-minimized', want);
      if (rec.id !== 'rack-panel') {
        rec.host.classList.toggle('hidden', want);
      }
    } finally {
      rec._wmMinimizing = false;
    }
    setHoverCursor(null);
    if (!rec.minimized) {
      rec.wasOpen = true;
      bringToFront(rec.id);
      notifyContentResize();
    } else {
      restackWindows();
    }
  }

  function escHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function paintDock() {
    var dock = ensureDock();
    openOrder = openOrder.filter(function (id) {
      var r = registry[id];
      return Boolean(r && isHostOpen(r) && r.spec.tier !== 'modal');
    });
    focusOrder.forEach(function (id) {
      var r = registry[id];
      if (r && isHostOpen(r) && r.spec.tier !== 'modal' && openOrder.indexOf(id) < 0) {
        openOrder.push(id);
      }
    });
    var items = openOrder.map(function (id) { return registry[id]; });
    var anyMinimized = items.some(function (rec) { return rec.minimized; });
    // Show the Synology-style window bar whenever 2+ windows are open or any window is minimized
    if (!anyMinimized && items.length < 2) {
      dock.classList.add('hidden');
      dock.innerHTML = '';
      return;
    }
    var top = topmostVisibleWindow();
    var topId = top ? top.id : null;
    dock.classList.remove('hidden');
    dock.innerHTML = items.map(function (rec) {
      var label = getWindowTitle(rec);
      var isFocused = !rec.minimized && rec.id === topId;
      var cls = 'wm-dock-item' + (isFocused ? ' is-focused' : '') + (rec.minimized ? ' is-minimized' : '');
      var tip = isFocused ? (t('Minimise') + ': ' + label) : (t('Restore') + ': ' + label);
      return '<div class="' + cls + '">' +
        '<button type="button" class="wm-dock-restore" data-wm-dock-id="' + escHtml(rec.id) + '" aria-pressed="' + (isFocused ? 'true' : 'false') + '" title="' + escHtml(tip) + '">' +
          '<span class="wm-dock-dot" aria-hidden="true"></span>' +
          '<span class="wm-dock-title">' + escHtml(label) + '</span>' +
        '</button>' +
        '<button type="button" class="wm-dock-close" data-wm-dock-close="' + escHtml(rec.id) + '" title="' + escHtml(t('Close')) + '" aria-label="' + escHtml(t('Close')) + '">&times;</button>' +
      '</div>';
    }).join('');
  }

  /* ------------------------------------------------------------ Snap Preview Overlay */

  function ensureSnapPreview() {
    if (snapPreviewEl && snapPreviewEl.isConnected) { return snapPreviewEl; }
    snapPreviewEl = document.createElement('div');
    snapPreviewEl.id = 'wm-snap-preview';
    snapPreviewEl.className = 'wm-snap-preview hidden';
    document.body.appendChild(snapPreviewEl);
    return snapPreviewEl;
  }

  function showSnapPreview(side) {
    var el = ensureSnapPreview();
    if (!side) {
      el.classList.add('hidden');
      el.dataset.side = '';
      return;
    }
    var b = desktopBounds();
    var pad = 6;
    if (side === 'top') {
      el.style.left = pad + 'px';
      el.style.top = pad + 'px';
      el.style.width = (b.vw - pad * 2) + 'px';
      el.style.height = (b.workH - pad * 2) + 'px';
    } else if (side === 'left') {
      el.style.left = pad + 'px';
      el.style.top = pad + 'px';
      el.style.width = (Math.floor(b.vw / 2) - pad * 1.5) + 'px';
      el.style.height = (b.workH - pad * 2) + 'px';
    } else if (side === 'right') {
      el.style.left = (Math.floor(b.vw / 2) + pad * 0.5) + 'px';
      el.style.top = pad + 'px';
      el.style.width = (Math.ceil(b.vw / 2) - pad * 1.5) + 'px';
      el.style.height = (b.workH - pad * 2) + 'px';
    }
    el.dataset.side = side;
    el.classList.remove('hidden');
  }

  /* ------------------------------------------------------------ Window Controls */

  var LEGACY_HEADER_CTRL_SEL = [
    '#editor-close', '#editor-max',
    '#score-maximize',
    '#art-btn-close', '#art-btn-max',
    '[data-jam-act="close"]', '#jam-max',
    '#refine-close',
    '[data-tm-act="close"]',
    '#rec-close-btn',
    '#logs-close',
    '#rack-close-btn',
    '#storage-close', '#settings-close', '#details-close', '#about-close', '#hotkeys-close',
    '#sung-cancel', '#adv-close-btn', '#move-close', '#playlist-picker-close',
    '#identities-close', '#voices-close', '#write-close', '#tracks-close', '#compare-close',
    '#llm-alert-close', '#update-modal-close',
    '.modal-close'
  ].join(', ');

  function isRackMaximized() {
    return Boolean(window.Rack && typeof window.Rack.fitsWindow === 'function' && !window.Rack.fitsWindow());
  }

  function updateControlStates(rec) {
    if (!rec || !rec.box) { return; }
    var cluster = rec.box.querySelector('.wm-win-btns');
    if (!cluster) { return; }
    var resetBtn = cluster.querySelector('.wm-btn-reset');
    if (resetBtn) {
      var hasCustom = Boolean(rec.placed || rec.snap || rec.maximized);
      resetBtn.classList.toggle('hidden', !hasCustom);
    }
    var maxBtn = cluster.querySelector('.wm-btn-max');
    if (maxBtn && !maxBtn.disabled) {
      if (rec.id === 'rack-panel') {
        var rackFull = isRackMaximized();
        maxBtn.setAttribute('aria-pressed', rackFull ? 'true' : 'false');
        var rackTip = rackFull ? t('Fit the whole rack in the window') : t('Show the rack at full size, and scroll it');
        maxBtn.title = rackTip;
        maxBtn.setAttribute('aria-label', rackTip);
      } else {
        var isMax = Boolean(rec.maximized);
        maxBtn.setAttribute('aria-pressed', isMax ? 'true' : 'false');
        var tip = isMax ? t('Back to the usual size') : t('Fill the window');
        maxBtn.title = tip;
        maxBtn.setAttribute('aria-label', tip);
      }
    }
  }

  function getControlsMount(rec, head) {
    if (rec.id === 'rack-panel') {
      return head.querySelector('.rack-header-tools') || head;
    }
    if (rec.id === 'logs-panel') {
      return head.querySelector('.logs-header-right') || head;
    }
    if (rec.id === 'jam-modal') {
      return head.querySelector('.jam-head-actions') || head;
    }
    if (rec.id === 'artwork-modal') {
      return head.querySelector('#art-top-actions, .art-top-actions') || head;
    }
    return head;
  }

  function hideLegacyHeaderControls(rec, head) {
    var scope = (rec.id === 'recorder-modal' || rec.id === 'score-modal') ? rec.box : head;
    var nodes = head.querySelectorAll(LEGACY_HEADER_CTRL_SEL);
    for (var i = 0; i < nodes.length; i++) {
      if (!nodes[i].classList.contains('wm-legacy-ctrl')) {
        nodes[i].classList.add('wm-legacy-ctrl');
      }
    }
    if (scope !== head) {
      var extra = scope.querySelectorAll('#rec-close-btn, #roll-maximize');
      for (var j = 0; j < extra.length; j++) {
        if (!extra[j].classList.contains('wm-legacy-ctrl')) {
          extra[j].classList.add('wm-legacy-ctrl');
        }
      }
    }
  }

  function buildControlsHtml(canReset, canMin, canMax, isRack) {
    var html = '';
    if (canReset) {
      html += '<button type="button" class="wm-ctrl-btn wm-btn-reset hidden" data-wm-act="reset" title="' + escHtml(t('Reset window')) + '" aria-label="' + escHtml(t('Reset window')) + '">' +
        '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg></button>';
    }
    var minDis = canMin ? '' : ' disabled aria-disabled="true" tabindex="-1"';
    var minTitle = canMin ? (' title="' + escHtml(t('Minimise')) + '" aria-label="' + escHtml(t('Minimise')) + '"') : ' aria-hidden="true"';
    html += '<button type="button" class="wm-ctrl-btn wm-btn-min" data-wm-act="minimize"' + minDis + minTitle + '>' +
      '<svg width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" aria-hidden="true"><line x1="4" y1="8" x2="12" y2="8"/></svg></button>';

    var maxDis = canMax ? '' : ' disabled aria-disabled="true" tabindex="-1"';
    var maxTipText = isRack ? t('Show the rack at full size, and scroll it') : t('Fill the window');
    var maxTitle = canMax ? (' aria-pressed="false" title="' + escHtml(maxTipText) + '" aria-label="' + escHtml(maxTipText) + '"') : ' aria-hidden="true"';
    html += '<button type="button" class="wm-ctrl-btn wm-btn-max" data-wm-act="maximize"' + maxDis + maxTitle + '>' +
      '<svg class="max-on" width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="miter" aria-hidden="true"><rect x="4.25" y="4.25" width="7.5" height="7.5"/></svg>' +
      '<svg class="max-off" width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="miter" aria-hidden="true"><rect x="3.5" y="5.5" width="6.5" height="6.5"/><path d="M6 5.5V3.5h6.5V10h-2"/></svg></button>';

    html += '<button type="button" class="wm-ctrl-btn wm-btn-close" data-wm-act="close" title="' + escHtml(t('Close (Esc)')) + '" aria-label="' + escHtml(t('Close')) + '">' +
      '<svg width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4.75 4.75l6.5 6.5M11.25 4.75l-6.5 6.5"/></svg></button>';
    return html;
  }

  function ensureHeaderControls(rec) {
    if (!rec || !rec.box) { return; }
    var head = getHeader(rec);
    if (!head) { return; }
    var isRack = rec.id === 'rack-panel';
    if (!isRack) {
      head.classList.add('wm-drag-header');
    }

    hideLegacyHeaderControls(rec, head);

    var canMin = rec.spec.tier !== 'modal';
    var canMax = isRack ? true : (rec.spec.tier !== 'modal' && rec.spec.resizable !== false);
    var canReset = !isRack && rec.spec.tier !== 'modal';

    var mount = getControlsMount(rec, head);
    var cluster = head.querySelector('.wm-win-btns');
    if (!cluster) {
      cluster = document.createElement('span');
      cluster.className = 'wm-win-btns';
      cluster.innerHTML = buildControlsHtml(canReset, canMin, canMax, isRack);
      mount.appendChild(cluster);

      if (isRack) {
        var fitBtn = document.getElementById('rack-fit-btn');
        if (fitBtn && !fitBtn._wmSynced) {
          fitBtn._wmSynced = true;
          fitBtn.addEventListener('click', function () { updateControlStates(rec); });
        }
      }
    }
    updateControlStates(rec);
  }

  /* ------------------------------------------------------------ Perimeter Halo Resize Hit-Testing */

  function hitTestWindowEdge(rec, x, y, target) {
    if (!rec || rec.spec.resizable === false || rec.maximized || rec.id === 'rack-panel') { return null; }
    var r = rec.box.getBoundingClientRect();
    if (!r.width || !r.height) { return null; }
    var OUT = 6;
    if (x < r.left - OUT || x > r.right + OUT || y < r.top - OUT || y > r.bottom + OUT) { return null; }

    var IN = 5;
    var CORNER = 14;
    // Leave inner vertical scrollbar thumb clickable on scrolling boxes while keeping the outer halo active
    var scrollbarW = Math.max(0, rec.box.offsetWidth - rec.box.clientWidth);
    var inE = scrollbarW > 4 ? 2 : IN;

    // Never hijack clicks inside interactive controls (buttons, inputs) near the inner top-right corner
    var strictlyInside = x >= r.left + 2 && x <= r.right - 2 && y >= r.top + 2 && y <= r.bottom - 2;
    if (strictlyInside && target && target.closest && target.closest(INTERACTIVE_SEL)) {
      return null;
    }

    var nearN = y >= r.top - OUT && y <= r.top + IN;
    var nearS = y >= r.bottom - IN && y <= r.bottom + OUT;
    var nearW = x >= r.left - OUT && x <= r.left + IN;
    var nearE = x >= r.right - inE && x <= r.right + OUT;

    var cN = y >= r.top - OUT && y <= r.top + CORNER;
    var cS = y >= r.bottom - CORNER && y <= r.bottom + OUT;
    var cW = x >= r.left - OUT && x <= r.left + CORNER;
    var cE = x >= r.right - CORNER && x <= r.right + OUT;

    // Bottom-right / bottom-left visual grip gets a comfortable 14x14 inner corner target
    var gripSE = x >= r.right - 13 && x <= r.right + OUT && y >= r.bottom - 13 && y <= r.bottom + OUT;
    var gripSW = x >= r.left - OUT && x <= r.left + 13 && y >= r.bottom - 13 && y <= r.bottom + OUT;

    if ((nearN && cW) || (nearW && cN)) { return 'nw'; }
    if ((nearN && cE) || (nearE && cN)) { return 'ne'; }
    if (gripSE || (nearS && cE) || (nearE && cS)) { return 'se'; }
    if (gripSW || (nearS && cW) || (nearW && cS)) { return 'sw'; }
    if (nearN) { return 'n'; }
    if (nearS) { return 's'; }
    if (nearW) { return 'w'; }
    if (nearE) { return 'e'; }
    return null;
  }

  function findResizeHit(x, y, target) {
    // Walk front-to-back so a foreground window occludes edges of windows behind it
    for (var i = focusOrder.length - 1; i >= 0; i--) {
      var rec = registry[focusOrder[i]];
      if (!rec || !isVisibleWindow(rec)) { continue; }
      var dir = hitTestWindowEdge(rec, x, y, target);
      if (dir) { return { rec: rec, dir: dir }; }
      var r = rec.box.getBoundingClientRect();
      if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) {
        return null; // occluded by this window's interior
      }
      if (rec.spec.tier === 'modal') {
        return null; // modal scrim blocks resizing windows behind it
      }
    }
    return null;
  }

  /* ------------------------------------------------------------ Pointer Drag & Resize */

  function startDrag(rec, e, head) {
    if (e.button !== 0) { return; }
    bringToFront(rec.id);
    var startX = e.clientX;
    var startY = e.clientY;
    var boxRect = rec.box.getBoundingClientRect();
    activeGesture = {
      kind: 'drag',
      rec: rec,
      pointerId: e.pointerId,
      captureEl: head,
      startX: startX,
      startY: startY,
      moved: false,
      origLeft: boxRect.left,
      origTop: boxRect.top,
      origWidth: boxRect.width,
      origHeight: boxRect.height,
      grabRatioX: boxRect.width > 0 ? Math.max(0.1, Math.min(0.9, (startX - boxRect.left) / boxRect.width)) : 0.5,
      snapCandidate: null
    };
  }

  function startResize(rec, e, captureEl, dir) {
    if (e.button !== 0 || rec.maximized) { return; }
    e.preventDefault();
    e.stopPropagation();
    bringToFront(rec.id);
    setHoverCursor(dir);
    var boxRect = rec.box.getBoundingClientRect();
    rec.snap = null;
    rec.box.classList.remove('wm-snapped');
    try { captureEl.setPointerCapture(e.pointerId); } catch (err) {}
    rec.box.classList.add('wm-interacting');
    document.body.classList.add('wm-dragging');
    activeGesture = {
      kind: 'resize',
      rec: rec,
      dir: dir,
      pointerId: e.pointerId,
      captureEl: captureEl,
      startX: e.clientX,
      startY: e.clientY,
      origLeft: boxRect.left,
      origTop: boxRect.top,
      origWidth: boxRect.width,
      origHeight: boxRect.height,
      origHeightLocked: rec.heightLocked
    };
  }

  window.addEventListener('pointerdown', function (e) {
    if (e.button !== 0 || activeGesture) { return; }
    var hit = findResizeHit(e.clientX, e.clientY, e.target);
    if (hit) {
      startResize(hit.rec, e, document.documentElement, hit.dir);
    }
  }, true);

  function onPointerMove(e) {
    if (!activeGesture) {
      if (e.pointerType === 'touch') { return; }
      var hoverHit = findResizeHit(e.clientX, e.clientY, e.target);
      setHoverCursor(hoverHit ? hoverHit.dir : null);
      return;
    }
    if (e.pointerId !== activeGesture.pointerId) { return; }
    var g = activeGesture;
    var rec = g.rec;
    var dx = e.clientX - g.startX;
    var dy = e.clientY - g.startY;

    if (g.kind === 'drag') {
      if (!g.moved) {
        if (Math.abs(dx) < 4 && Math.abs(dy) < 4) { return; }
        g.moved = true;
        setHoverCursor(null);
        try { g.captureEl.setPointerCapture(e.pointerId); } catch (err) {}
        rec.box.classList.add('wm-interacting');
        document.body.classList.add('wm-dragging');

        // Dragging a maximized or snapped window restores its pre-snap floating dimensions under the cursor
        if (rec.maximized || rec.snap) {
          var restore = rec.preMaxRect || rec.preSnapRect;
          var b = desktopBounds();
          var rw = (restore && restore.width) ? restore.width : Math.min(Math.round(b.vw * 0.72), 1120);
          var rh = (restore && restore.height) ? restore.height : (rec.spec.autoHeight ? null : Math.min(Math.round(b.workH * 0.8), 760));
          var wasHLock = restore ? Boolean(restore.wasHeightLocked) : !rec.spec.autoHeight;
          var prevDragSync = syncingMax;
          syncingMax = true;
          try {
            rec.maximized = false;
            rec.snap = null;
            rec.preMaxRect = null;
            rec.preSnapRect = null;
            rec.host.classList.remove('wm-host-maximized');
            rec.box.classList.remove('wm-maximized', 'wm-snapped');
            syncNativeMaximizeUI(rec, false);
          } finally {
            syncingMax = prevDragSync;
          }
          g.origWidth = rw;
          g.origHeight = rh;
          g.origLeft = e.clientX - g.grabRatioX * rw;
          g.origTop = Math.max(0, e.clientY - 18);
          g.startX = e.clientX;
          g.startY = e.clientY;
          dx = 0;
          dy = 0;
          applyFloatingRect(rec, { left: g.origLeft, top: g.origTop, width: rw, height: rh }, wasHLock, false);
          notifyContentResize();
        }
      }

      var nextLeft = g.origLeft + dx;
      var nextTop = g.origTop + dy;
      applyFloatingRect(
        rec,
        {
          left: nextLeft,
          top: nextTop,
          width: g.origWidth,
          height: rec.heightLocked ? (rec.rect ? rec.rect.height : g.origHeight) : (rec.spec.autoHeight ? null : g.origHeight)
        },
        rec.heightLocked || !rec.spec.autoHeight,
        false
      );

      // Aero edge-snap detection for resizable non-modal windows
      if (rec.spec.tier !== 'modal' && rec.spec.resizable !== false) {
        var bounds = desktopBounds();
        var cand = null;
        if (e.clientY <= 8) { cand = 'top'; }
        else if (e.clientX <= 10) { cand = 'left'; }
        else if (e.clientX >= bounds.vw - 10) { cand = 'right'; }
        if (cand !== g.snapCandidate) {
          g.snapCandidate = cand;
          showSnapPreview(cand);
        }
      }
      return;
    }

    if (g.kind === 'resize') {
      var b2 = desktopBounds();
      var minW = Math.min(rec.spec.minW || 360, b2.vw - 16);
      var minH = Math.min(rec.spec.minH || 200, b2.workH - 16);
      var left = g.origLeft;
      var top = g.origTop;
      var width = g.origWidth;
      var height = g.origHeight;
      var dir = g.dir;
      var touchesV = dir.indexOf('n') >= 0 || dir.indexOf('s') >= 0;

      if (dir.indexOf('e') >= 0) {
        width = Math.min(b2.vw - left, Math.max(minW, g.origWidth + dx));
      }
      if (dir.indexOf('w') >= 0) {
        var maxWestShift = g.origWidth - minW;
        var shiftW = Math.max(-g.origLeft, Math.min(maxWestShift, dx));
        left = g.origLeft + shiftW;
        width = g.origWidth - shiftW;
      }
      if (dir.indexOf('s') >= 0) {
        height = Math.min(b2.workH - top, Math.max(minH, g.origHeight + dy));
      }
      if (dir.indexOf('n') >= 0) {
        var maxNorthShift = g.origHeight - minH;
        var shiftN = Math.max(-g.origTop, Math.min(maxNorthShift, dy));
        top = g.origTop + shiftN;
        height = g.origHeight - shiftN;
      }

      var lockH = touchesV || g.origHeightLocked || !rec.spec.autoHeight;
      applyFloatingRect(rec, { left: left, top: top, width: width, height: lockH ? height : null }, lockH, false);
      notifyContentResize();
    }
  }

  function onPointerEnd(e) {
    if (!activeGesture || e.pointerId !== activeGesture.pointerId) { return; }
    var g = activeGesture;
    activeGesture = null;
    var rec = g.rec;
    rec.box.classList.remove('wm-interacting');
    document.body.classList.remove('wm-dragging');
    setHoverCursor(null);
    showSnapPreview(null);
    if (g.captureEl) {
      try { g.captureEl.releasePointerCapture(e.pointerId); } catch (err) {}
    }
    if (g.kind === 'drag' && g.moved) {
      if (g.snapCandidate) {
        applySnap(rec, g.snapCandidate);
      } else if (rec.rect) {
        applyFloatingRect(rec, rec.rect, rec.heightLocked, true);
      }
    } else if (g.kind === 'resize' && rec.rect) {
      applyFloatingRect(rec, rec.rect, rec.heightLocked, true);
      notifyContentResize();
    }
  }

  document.addEventListener('pointermove', onPointerMove);
  document.addEventListener('pointerup', onPointerEnd);
  document.addEventListener('pointercancel', onPointerEnd);

  /* ------------------------------------------------------------ Open / Lifecycle Hooks */

  function restoreOrCascadeOnOpen(rec) {
    if (rec.id === 'rack-panel') { return; }
    var pref = savedPrefs[rec.id];
    if (isNativeMaximized(rec) || (pref && pref.maximized && rec.spec.tier !== 'modal' && rec.spec.resizable !== false)) {
      setMaximized(rec, true, false);
      return;
    }
    if (pref && pref.snap && (pref.snap === 'left' || pref.snap === 'right')) {
      applySnap(rec, pref.snap);
      return;
    }
    if (pref && typeof pref.left === 'number' && typeof pref.top === 'number' && typeof pref.width === 'number') {
      applyFloatingRect(
        rec,
        { left: pref.left, top: pref.top, width: pref.width, height: pref.height },
        Boolean(pref.heightLocked),
        false
      );
      return;
    }

    // Where it was before, brought back into view: the browser's window may have been made smaller while it was shut.
    if (rec.placed && rec.rect) { applyFloatingRect(rec, rec.rect, rec.heightLocked, false); return; }

    // Fresh unplaced Tier-1 window: if another unmaximized Tier-1 window sits open, cascade gently
    if (rec.spec.tier === 'floating' && !rec.placed && !rec.spec.directPanel) {
      var openPeers = Object.keys(registry).filter(function (id) {
        var other = registry[id];
        return id !== rec.id && other && isVisibleWindow(other) && other.spec.tier === 'floating' && !other.maximized;
      });
      if (openPeers.length > 0) {
        var boxRect = rec.box.getBoundingClientRect();
        if (boxRect.width > 0 && boxRect.height > 0) {
          var offset = Math.min(4, openPeers.length) * CASCADE_STEP;
          applyFloatingRect(
            rec,
            {
              left: boxRect.left + offset,
              top: boxRect.top + offset,
              width: boxRect.width,
              height: rec.spec.autoHeight ? null : boxRect.height
            },
            !rec.spec.autoHeight,
            false
          );
        }
      }
    }
    updateResponsiveClasses(rec);
    updateControlStates(rec);
  }

  function onHostVisibilityChanged(rec) {
    if (rec._wmMinimizing) { return; }
    if (rec.minimized && rec.id !== 'rack-panel' && !rec.host.classList.contains('hidden')) {
      // External code re-opened a minimized modal via classList.remove('hidden')
      rec.minimized = false;
      rec.host.classList.remove('wm-minimized');
      rec.box.classList.remove('wm-box-minimized');
      rec.wasOpen = true;
      bringToFront(rec.id);
      notifyContentResize();
      return;
    }
    var open = isHostOpen(rec);
    if (open && !rec.wasOpen) {
      rec.wasOpen = true;
      if (rec.spec.tier !== 'modal' && openOrder.indexOf(rec.id) < 0) {
        openOrder.push(rec.id);
      }
      if (rec.minimized) {
        rec.minimized = false;
        rec.host.classList.remove('wm-minimized');
        rec.box.classList.remove('wm-box-minimized');
      }
      ensureHeaderControls(rec);
      bringToFront(rec.id);
      requestAnimationFrame(function () {
        if (!isHostOpen(rec)) { return; }
        restoreOrCascadeOnOpen(rec);
      });
    } else if (!open && rec.wasOpen) {
      rec.wasOpen = false;
      var oIdx = openOrder.indexOf(rec.id);
      if (oIdx >= 0) { openOrder.splice(oIdx, 1); }
      setHoverCursor(null);
      if (rec.minimized) {
        rec.minimized = false;
        rec.host.classList.remove('wm-minimized');
        rec.box.classList.remove('wm-box-minimized');
      }
      restackWindows();
    } else if (open && rec.spec.nativeMaxCls && !syncingMax) {
      var nativeMax = isNativeMaximized(rec);
      if (nativeMax !== Boolean(rec.maximized)) {
        setMaximized(rec, nativeMax, true);
      }
    }
  }

  function hookReopenDetection(rec) {
    var cl = rec.host.classList;
    if (!cl || cl._wmHooked) { return; }
    var origRemove = cl.remove;
    var origAdd = cl.add;
    var origToggle = cl.toggle;
    cl.remove = function () {
      var hadHidden = cl.contains('hidden');
      var res = origRemove.apply(cl, arguments);
      for (var i = 0; i < arguments.length; i++) {
        if (arguments[i] === 'hidden' && isHostOpen(rec)) {
          if (rec.minimized) { setMinimized(rec, false); }
          else if (!hadHidden) { bringToFront(rec.id); }
        }
      }
      return res;
    };
    cl.add = function () {
      var wasOpenRack = rec.id === 'rack-panel' && cl.contains('is-open');
      var res = origAdd.apply(cl, arguments);
      if (!rec._wmMinimizing) {
        for (var i = 0; i < arguments.length; i++) {
          if (rec.id !== 'rack-panel' && arguments[i] === 'hidden' && rec.minimized) {
            // External code explicitly closed a minimized modal
            rec.minimized = false;
            origRemove.call(cl, 'wm-minimized');
            rec.box.classList.remove('wm-box-minimized');
            rec.wasOpen = false;
            restackWindows();
          } else if (rec.id === 'rack-panel' && arguments[i] === 'is-open' && wasOpenRack) {
            if (rec.minimized) { setMinimized(rec, false); }
            else { bringToFront(rec.id); }
          }
        }
      }
      return res;
    };
    if (typeof origToggle === 'function') {
      cl.toggle = function (token, force) {
        var hadRackOpen = rec.id === 'rack-panel' && token === 'is-open' && cl.contains('is-open');
        var hadHidden = rec.id !== 'rack-panel' && token === 'hidden' && cl.contains('hidden');
        var res = origToggle.apply(cl, arguments);
        if (!rec._wmMinimizing) {
          if (rec.id === 'rack-panel' && token === 'is-open' && res && hadRackOpen) {
            if (rec.minimized) { setMinimized(rec, false); }
            else { bringToFront(rec.id); }
          } else if (rec.id !== 'rack-panel' && token === 'hidden') {
            if (!res && isHostOpen(rec)) {
              if (rec.minimized) { setMinimized(rec, false); }
              else if (!hadHidden) { bringToFront(rec.id); }
            } else if (res && rec.minimized) {
              rec.minimized = false;
              origRemove.call(cl, 'wm-minimized');
              rec.box.classList.remove('wm-box-minimized');
              rec.wasOpen = false;
              restackWindows();
            }
          }
        }
        return res;
      };
    }
    cl._wmHooked = true;
  }

  function registerWindow(host) {
    if (!host || !host.id || SKIP_IDS[host.id] || registry[host.id]) { return; }
    var spec = SPECS[host.id];
    var isRack = host.id === 'rack-panel';
    var isDirect = Boolean(spec && spec.directPanel) || isRack;
    var box = isDirect ? host : host.querySelector('.modal-box');
    if (!box) { return; }
    if (!spec) { spec = defaultSpecFor(host, box); }

    var rec = {
      id: host.id,
      host: host,
      box: box,
      spec: spec,
      placed: false,
      heightLocked: false,
      maximized: false,
      minimized: false,
      snap: null,
      rect: null,
      preMaxRect: null,
      preSnapRect: null,
      wasOpen: false
    };
    registry[host.id] = rec;

    if (!isRack) {
      box.classList.add('wm-window');
      if (spec.resizable !== false) { box.classList.add('wm-resizable'); }
      host.classList.add('wm-managed', 'wm-tier-' + spec.tier);
    }
    hookReopenDetection(rec);
    ensureHeaderControls(rec);

    // Capture-phase pointerdown guarantees clicking ANY knob, fader, canvas, or button brings this window to front
    box.addEventListener('pointerdown', function (e) {
      if (!isVisibleWindow(rec)) { return; }
      bringToFront(rec.id);

      if (isRack) { return; }
      var head = getHeader(rec);
      if (head && head.contains(e.target) && !e.target.closest(INTERACTIVE_SEL)) {
        startDrag(rec, e, head);
      }
    }, true);

    // Header control clicks & double-click titlebar to maximize/restore
    box.addEventListener('click', function (e) {
      var actBtn = e.target.closest('[data-wm-act]');
      if (!actBtn || !box.contains(actBtn) || actBtn.disabled) { return; }
      e.preventDefault();
      e.stopPropagation();
      var act = actBtn.dataset.wmAct;
      if (act === 'minimize') { setMinimized(rec, true); }
      else if (act === 'maximize') {
        if (isRack) {
          var fitBtn = document.getElementById('rack-fit-btn');
          if (fitBtn) { fitBtn.click(); }
          updateControlStates(rec);
        } else {
          setMaximized(rec, !rec.maximized, true);
        }
      }
      else if (act === 'reset') { clearPlacement(rec, true); }
      else if (act === 'close') { closeWindow(rec, false); }
    });

    if (!isRack) {
      box.addEventListener('dblclick', function (e) {
        if (spec.tier === 'modal' || spec.resizable === false) { return; }
        var head = getHeader(rec);
        if (!head || !head.contains(e.target) || e.target.closest(INTERACTIVE_SEL)) { return; }
        e.preventDefault();
        if (e.shiftKey) {
          clearPlacement(rec, true);
        } else {
          setMaximized(rec, !rec.maximized, true);
        }
      });
    }

    // Observe host class changes (.hidden, .is-open, .editor-max, .maximized, etc.)
    var hostObs = new MutationObserver(function () { onHostVisibilityChanged(rec); });
    hostObs.observe(host, { attributes: true, attributeFilter: ['class'] });

    // For dynamic innerHTML shells (Jam, Artwork, Refine, Theme), re-inject header controls on re-render
    if (spec.dynamicShell) {
      var shellObs = new MutationObserver(function () {
        ensureHeaderControls(rec);
      });
      shellObs.observe(box, { childList: true, subtree: true });
    }

    // Observe box dimensions so inner layouts adapt when narrowed
    if (typeof window.ResizeObserver === 'function' && !isRack) {
      var ro = new ResizeObserver(function (entries) {
        if (!isVisibleWindow(rec)) { return; }
        var cr = entries[0] && entries[0].contentRect;
        if (cr && cr.width > 0) { updateResponsiveClasses(rec, cr.width); }
      });
      ro.observe(box);
    }

    if (isHostOpen(rec)) {
      onHostVisibilityChanged(rec);
    }
  }

  /* ------------------------------------------------------------ Topmost Escape Key Routing */

  function hasOpenFloatingPopover() {
    var ids = ['job-panel', 'brand-menu', 'source-picker-menu', 'lora-picker-menu', 'style-picker-menu',
      'persona-picker-menu', 'cover-popup', 'vis-picture-menu', 'space-menu', 'info-tip-pop', 'roll-match-menu',
      'take-search-recent'];
    for (var i = 0; i < ids.length; i++) {
      var el = document.getElementById(ids[i]);
      if (!el || el.classList.contains('hidden')) { continue; }
      if (ids[i] === 'job-panel' && !el.classList.contains('floating')) { continue; }
      return true;
    }
    if (document.querySelector('.ed-picture-menu, .picture-view, .endfade-pop:not(.hidden), #rack-preset-menu:not(.hidden)')) {
      return true;
    }
    return false;
  }

  function isTextInputTarget(tgt) {
    if (!tgt) { return false; }
    if (tgt.isContentEditable) { return true; }
    var tag = tgt.tagName || '';
    if (tag === 'TEXTAREA' || tag === 'SELECT') { return true; }
    if (tag === 'INPUT') {
      var tp = String(tgt.type || 'text').toLowerCase();
      return tp !== 'range' && tp !== 'checkbox' && tp !== 'radio' && tp !== 'button' && tp !== 'file';
    }
    return false;
  }

  window.addEventListener('keydown', function (ev) {
    // The piano roll's keyboard, while it is on, has the letters first.
    if (window.PianoRoll && window.PianoRoll.pressKey && !isTextInputTarget(ev.target) && window.PianoRoll.pressKey(ev)) {
      ev.preventDefault();
      ev.stopImmediatePropagation();
      return;
    }
    if (!ev.shiftKey && !ev.ctrlKey && !ev.metaKey && !ev.altKey && !ev.repeat && !isTextInputTarget(ev.target)) {
      var k = (ev.key || '').toLowerCase();
      var curTop = topmostVisibleWindow();
      var modalBlocking = Boolean(curTop && curTop.spec.tier === 'modal');
      var visOpen = Boolean(window.Visualizer && window.Visualizer.isOpen);

      // L: bring System Logs to front when open behind another window or minimized
      if (k === 'l') {
        var lRec = registry['logs-panel'];
        if (lRec && isHostOpen(lRec) && (lRec.minimized || curTop !== lRec)) {
          ev.preventDefault();
          ev.stopImmediatePropagation();
          setMinimized(lRec, false);
          bringToFront('logs-panel');
          return;
        }
      }

      if (!modalBlocking && !hasOpenFloatingPopover() && !visOpen) {
        // M: focus Mastering Rack when buried/minimized, close it when already on top, or open it from a studio
        var inPianoRoll = Boolean(curTop && curTop.id === 'score-modal' &&
          typeof window.scoreView === 'function' && window.scoreView() === 'roll');
        if (k === 'm' && !inPianoRoll && window.Rack) {
          var mRec = registry['rack-panel'];
          var refineTake = (window.Refine && window.Refine.isOpen && window.Refine.currentTakeId &&
            typeof window.takeById === 'function') ? window.takeById(window.Refine.currentTakeId) : null;
          if (window.Rack.isOpen && mRec && isHostOpen(mRec)) {
            ev.preventDefault();
            ev.stopImmediatePropagation();
            if (refineTake && String(window.Rack.currentTakeId) !== String(refineTake.id)) {
              window.Rack.openForTake(refineTake);
              return;
            }
            if (mRec.minimized || curTop !== mRec) {
              setMinimized(mRec, false);
              bringToFront('rack-panel');
            } else {
              window.Rack.toggle(false);
            }
            return;
          }
          if (!window.Rack.isOpen && curTop && curTop.id !== 'refine-modal' && curTop.id !== 'jam-modal') {
            if (curTop.id === 'editor-modal' && typeof window.toggleEdMastering === 'function') {
              ev.preventDefault();
              ev.stopImmediatePropagation();
              window.toggleEdMastering();
              return;
            }
            var mTake = typeof window.hotkeyTake === 'function' ? window.hotkeyTake() : null;
            if (mTake && mTake.has_audio) {
              ev.preventDefault();
              ev.stopImmediatePropagation();
              if (typeof window.hearForRack === 'function') { window.hearForRack(mTake); }
              window.Rack.openForTake(mTake);
              return;
            }
          }
        }

        // R: focus Refine when buried/minimized, close it when on top, or open it while Mastering Rack is up
        if (k === 'r' && window.Refine) {
          var rRec = registry['refine-modal'];
          if (window.Refine.isOpen && rRec) {
            ev.preventDefault();
            ev.stopImmediatePropagation();
            if (rRec.minimized || curTop !== rRec) {
              setMinimized(rRec, false);
              bringToFront('refine-modal');
            } else {
              window.Refine.close();
            }
            return;
          }
          if (!window.Refine.isOpen && curTop && curTop.id === 'rack-panel') {
            var rTake = (window.Rack && window.Rack.currentTake) ||
              (typeof window.hotkeyTake === 'function' ? window.hotkeyTake() : null);
            if (rTake && rTake.has_audio) {
              ev.preventDefault();
              ev.stopImmediatePropagation();
              window.Refine.openFromTake(rTake);
              return;
            }
          }
        }

        // J: focus Jam when buried/minimized, or close it when already on top
        if (k === 'j' && window.Jam && window.Jam.isOpen()) {
          var jRec = registry['jam-modal'];
          if (jRec) {
            ev.preventDefault();
            ev.stopImmediatePropagation();
            if (jRec.minimized || curTop !== jRec) {
              setMinimized(jRec, false);
              bringToFront('jam-modal');
            } else {
              window.Jam.close();
            }
            return;
          }
        }

        // A: focus Artwork Studio when buried/minimized, or close it when already on top
        if (k === 'a' && window.ArtworkStudio && window.ArtworkStudio.isOpen()) {
          var aRec = registry['artwork-modal'];
          if (aRec) {
            ev.preventDefault();
            ev.stopImmediatePropagation();
            if (aRec.minimized || curTop !== aRec) {
              setMinimized(aRec, false);
              bringToFront('artwork-modal');
            } else {
              window.ArtworkStudio.close();
            }
            return;
          }
        }
      }
    }
    if (ev.key !== 'Escape' || ev.defaultPrevented) { return; }
    if (hasOpenFloatingPopover()) { return; }
    if (window.Visualizer && window.Visualizer.isOpen && !document.getElementById('picstyle-modal')) { return; }

    var tgt = ev.target;
    if (tgt && tgt.closest && tgt.closest('.take input, #take-search')) {
      if (tgt.id !== 'take-search' || tgt.value) { return; }
    }
    if (tgt && tgt.closest && tgt.closest('.roll-type')) { return; }      // typing in the piano roll: the box's own

    var top = topmostVisibleWindow();
    if (!top) {
      var anyMinimized = Object.keys(registry).some(function (id) {
        var r = registry[id];
        return r && isHostOpen(r) && r.minimized;
      });
      if (anyMinimized) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
      }
      return;
    }

    // Let blocking Tier-3 confirm/alert modals use their own focus-trap / Escape handlers when on top
    if (top.id === 'confirm-modal' || top.id === 'llm-alert-modal' || top.id === 'picstyle-modal') { return; }

    if (top.id === 'rack-panel') {
      if (window.Rack && window.Rack.isOpen) {
        if (typeof window.Rack.presetMenuOpen === 'function' && window.Rack.presetMenuOpen()) { return; }
        ev.preventDefault();
        ev.stopImmediatePropagation();
        window.Rack.toggle(false);
      }
      return;
    }

    ev.preventDefault();
    ev.stopImmediatePropagation();
    closeWindow(top, true, ev);
  }, true);

  /* ------------------------------------------------------------ Viewport Resize Clamping */

  window.addEventListener('resize', function () {
    if (activeGesture) { return; }
    Object.keys(registry).forEach(function (id) {
      var rec = registry[id];
      if (!rec || !isVisibleWindow(rec) || rec.id === 'rack-panel') { return; }
      if (rec.snap === 'left' || rec.snap === 'right') {
        var b = desktopBounds();
        var hw = Math.floor(b.vw / 2);
        applyFloatingRect(rec, {
          left: rec.snap === 'left' ? 0 : b.vw - hw,
          top: 0, width: hw, height: b.workH
        }, true, false);
      } else if (rec.placed && rec.rect && !rec.maximized) {
        applyFloatingRect(rec, rec.rect, rec.heightLocked, false);
      }
    });
  });

  /* ------------------------------------------------------------ Boot & Dynamic Discovery */

  function scanAll() {
    Array.prototype.forEach.call(document.querySelectorAll('.modal'), registerWindow);
    var logs = document.getElementById('logs-panel');
    if (logs) { registerWindow(logs); }
    var rack = document.getElementById('rack-panel');
    if (rack) { registerWindow(rack); }
  }

  function boot() {
    scanAll();
    var bodyObs = new MutationObserver(function (mutations) {
      for (var i = 0; i < mutations.length; i++) {
        var added = mutations[i].addedNodes;
        if (!added) { continue; }
        for (var j = 0; j < added.length; j++) {
          var node = added[j];
          if (!node || node.nodeType !== 1) { continue; }
          if (node.classList && (node.classList.contains('modal') || node.id === 'logs-panel' || node.id === 'rack-panel')) {
            registerWindow(node);
          } else if (node.querySelectorAll) {
            Array.prototype.forEach.call(node.querySelectorAll('.modal, #logs-panel, #rack-panel'), registerWindow);
          }
        }
      }
    });
    bodyObs.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  window.WindowManager = {
    register: registerWindow,
    bringToFront: bringToFront,
    minimize: function (id, on) { if (registry[id]) { setMinimized(registry[id], on !== false); } },
    maximize: function (id, on) { if (registry[id]) { setMaximized(registry[id], on !== false, true); } },
    reset: function (id) { if (registry[id]) { clearPlacement(registry[id], true); } },
    snap: function (id, side) { if (registry[id]) { applySnap(registry[id], side); } },
    hitTest: findResizeHit,
    topmost: function () { var t = topmostVisibleWindow(); return t ? t.id : null; },
    state: function (id) { return registry[id] || null; }
  };
})(window, document);
