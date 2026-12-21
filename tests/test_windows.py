"""Desktop Window Manager (windows.js): dragging, 8-way perimeter resizing, edge snapping,
minimize dock, z-index focus stacking, Escape routing, and persistent geometry across all app panels."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app" / "static"


def test_every_html_modal_and_utility_panel_is_accounted_for():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    wm_js = (STATIC / "windows.js").read_text(encoding="utf-8")
    css = (STATIC / "styles.css").read_text(encoding="utf-8")

    assert '/static/windows.js?v={{VERSION}}' in html
    assert html.index('/static/artwork.js') < html.index('/static/windows.js')

    modal_ids = re.findall(r'<div\s+id="([^"]+)"\s+class="(?:[^"]*\s)?modal(?:\s[^"]*)?"', html)
    assert len(modal_ids) >= 30
    for mid in modal_ids:
        if mid == "visualizer-modal":
            assert "'visualizer-modal': true" in wm_js
        else:
            assert f"'{mid}':" in wm_js, f"{mid} missing from WindowManager SPECS"

    for dynamic_id in ("logs-panel", "rack-panel", "note-modal", "picstyle-modal"):
        assert f"'{dynamic_id}':" in wm_js

    for selector in (
        ".modal.wm-tier-floating",
        ".modal.wm-tier-studio-scrim",
        ".modal.wm-tier-modal",
        ".wm-window.wm-placed",
        ".wm-window.wm-maximized",
        ".wm-legacy-ctrl",
        ".wm-ctrl-btn.wm-btn-min",
        ".wm-ctrl-btn.wm-btn-max",
        ".wm-ctrl-btn.wm-btn-close",
        ".wm-dock",
        ".wm-snap-preview",
        ".modal-box.editor.wm-narrow .ed-cols",
    ):
        assert selector in css


def test_window_manager_drag_resize_snap_minimize_stack_and_persist():
    script = r"""
const fs = require('fs');
const vm = require('vm');

const code = fs.readFileSync('app/static/windows.js', 'utf8');

class ClassList {
  constructor(el, initial = []) {
    this._el = el;
    this._set = new Set(initial.filter(Boolean));
  }
  add(...names) {
    let changed = false;
    for (const n of names) { if (n && !this._set.has(n)) { this._set.add(n); changed = true; } }
    if (changed) this._el._notifyAttr('class');
  }
  remove(...names) {
    let changed = false;
    for (const n of names) { if (this._set.delete(n)) changed = true; }
    if (changed) this._el._notifyAttr('class');
  }
  toggle(name, force) {
    const want = force === undefined ? !this._set.has(name) : Boolean(force);
    if (want) this.add(name); else this.remove(name);
    return want;
  }
  contains(name) { return this._set.has(name); }
  toString() { return Array.from(this._set).join(' '); }
}

const byId = new Map();
const allModals = [];

class El {
  constructor(tag, id = '', classes = []) {
    this.tagName = tag.toUpperCase();
    this.nodeType = 1;
    this._id = '';
    this.id = id;
    this.dataset = {};
    this.style = {};
    this.attributes = {};
    this.children = [];
    this.parentNode = null;
    this.isConnected = true;
    this._listeners = {};
    this._observers = [];
    this._rect = { left: 200, top: 100, width: 600, height: 420 };
    this.offsetWidth = 600;
    this.clientWidth = 600;
    this.textContent = '';
    this._innerHTML = '';
    this.classList = new ClassList(this, classes);
  }
  set id(v) { this._id = String(v || ''); if (this._id) byId.set(this._id, this); }
  get id() { return this._id; }
  set className(v) { this.classList = new ClassList(this, String(v || '').split(/\s+/)); }
  get className() { return this.classList.toString(); }
  set innerHTML(v) {
    this._innerHTML = String(v);
    this.children = [];
    // Parse simple button elements inside wm-win-btns or wm-dock so click/querySelector works
    const re = /<button\b([^>]*)>(.*?)<\/button>/g;
    let m;
    while ((m = re.exec(this._innerHTML))) {
      const attrs = m[1];
      const b = new El('button');
      const actM = attrs.match(/data-wm-act="([^"]+)"/);
      if (actM) b.dataset.wmAct = actM[1];
      const dockIdM = attrs.match(/data-wm-dock-id="([^"]+)"/);
      if (dockIdM) b.dataset.wmDockId = dockIdM[1];
      const dockCloseM = attrs.match(/data-wm-dock-close="([^"]+)"/);
      if (dockCloseM) b.dataset.wmDockClose = dockCloseM[1];
      const clsM = attrs.match(/class="([^"]+)"/);
      if (clsM) b.className = clsM[1];
      b.disabled = /\bdisabled\b/.test(attrs);
      b.parentNode = this;
      this.children.push(b);
    }
  }
  get innerHTML() { return this._innerHTML; }
  appendChild(child) {
    child.parentNode = this;
    child.isConnected = true;
    this.children.push(child);
    return child;
  }
  insertBefore(child, ref) {
    child.parentNode = this;
    child.isConnected = true;
    const idx = this.children.indexOf(ref);
    if (idx >= 0) this.children.splice(idx, 0, child);
    else this.children.push(child);
    return child;
  }
  setAttribute(k, v) { this.attributes[k] = String(v); }
  getAttribute(k) { return this.attributes[k] || null; }
  contains(node) {
    let cur = node;
    while (cur) { if (cur === this) return true; cur = cur.parentNode; }
    return false;
  }
  matches(sel) {
    return sel.split(',').some(part => {
      const s = part.trim();
      if (!s) return false;
      if (s.startsWith('#')) return this.id === s.slice(1);
      if (s.startsWith('.')) {
        const classes = s.slice(1).split('.');
        return classes.every(c => this.classList.contains(c));
      }
      if (s === '[data-wm-act]') return Boolean(this.dataset.wmAct);
      if (s === '[data-wm-dock-id]') return Boolean(this.dataset.wmDockId);
      if (s === '[data-wm-dock-close]') return Boolean(this.dataset.wmDockClose);
      if (s === '[id$="-close"]') return Boolean(this.id && this.id.endsWith('-close'));
      return this.tagName.toLowerCase() === s.toLowerCase();
    });
  }
  closest(sel) {
    let cur = this;
    while (cur && cur.matches) { if (cur.matches(sel)) return cur; cur = cur.parentNode; }
    return null;
  }
  querySelector(sel) {
    for (const ch of this.children) {
      if (ch.matches && ch.matches(sel)) return ch;
      const found = ch.querySelector && ch.querySelector(sel);
      if (found) return found;
    }
    return null;
  }
  querySelectorAll(sel) {
    const out = [];
    const walk = (node) => {
      for (const ch of node.children || []) {
        if (ch.matches && ch.matches(sel)) out.push(ch);
        walk(ch);
      }
    };
    walk(this);
    return out;
  }
  getBoundingClientRect() {
    const l = this.style.left ? parseFloat(this.style.left) : this._rect.left;
    const t = this.style.top ? parseFloat(this.style.top) : this._rect.top;
    const w = this.style.width ? parseFloat(this.style.width) : this._rect.width;
    const h = this.style.height ? parseFloat(this.style.height) : this._rect.height;
    this.offsetWidth = w;
    this.clientWidth = w;
    return { left: l, top: t, width: w, height: h, right: l + w, bottom: t + h };
  }
  addEventListener(type, fn, capture) {
    const key = type + (capture ? ':cap' : ':bub');
    (this._listeners[key] = this._listeners[key] || []).push(fn);
  }
  dispatchEvent(ev) {
    ev.target = ev.target || this;
    const path = [];
    let cur = ev.target;
    while (cur) { path.push(cur); cur = cur.parentNode; }
    for (let i = path.length - 1; i >= 0; i--) {
      const list = (path[i]._listeners && path[i]._listeners[ev.type + ':cap']) || [];
      for (const fn of list) {
        fn.call(path[i], ev);
        if (ev._immediateStopped) return !ev.defaultPrevented;
      }
      if (ev._stopped) return !ev.defaultPrevented;
    }
    for (let i = 0; i < path.length; i++) {
      const list = (path[i]._listeners && path[i]._listeners[ev.type + ':bub']) || [];
      for (const fn of list) {
        fn.call(path[i], ev);
        if (ev._immediateStopped) return !ev.defaultPrevented;
      }
      if (ev._stopped) return !ev.defaultPrevented;
    }
    return !ev.defaultPrevented;
  }
  click() {
    const ev = makeEvent('click', { target: this });
    this.dispatchEvent(ev);
  }
  setPointerCapture() {}
  releasePointerCapture() {}
  _notifyAttr(name) {
    for (const obs of this._observers) {
      obs._cb([{ type: 'attributes', attributeName: name, target: this }]);
    }
  }
}

function makeEvent(type, props = {}) {
  return Object.assign({
    type,
    button: 0,
    pointerId: 1,
    defaultPrevented: false,
    _stopped: false,
    _immediateStopped: false,
    preventDefault() { this.defaultPrevented = true; },
    stopPropagation() { this._stopped = true; },
    stopImmediatePropagation() { this._stopped = true; this._immediateStopped = true; },
  }, props);
}

class FakeMutationObserver {
  constructor(cb) { this._cb = cb; }
  observe(target) { if (target && target._observers) target._observers.push(this); }
  disconnect() {}
}

const storage = new Map();
const rootEl = new El('html');
const bodyEl = new El('body');
rootEl.appendChild(bodyEl);

const player = new El('div', '', ['player']);
player._rect = { left: 0, top: 823, width: 1440, height: 77 };
bodyEl.appendChild(player);

function buildModal(id, titleText, extraBoxClasses = [], autoCloseFn) {
  const modal = new El('div', id, ['modal', 'hidden']);
  modal.setAttribute('aria-label', titleText);
  const box = new El('div', '', ['modal-box', ...extraBoxClasses]);
  const head = new El('div', '', ['modal-head']);
  const strong = new El('strong');
  strong.textContent = titleText;
  const closeBtn = new El('button', id.replace('-modal', '') + '-close', ['ghost']);
  closeBtn.addEventListener('click', () => { modal.classList.add('hidden'); if (autoCloseFn) autoCloseFn(); });
  head.appendChild(strong);
  head.appendChild(closeBtn);
  box.appendChild(head);
  modal.appendChild(box);
  bodyEl.appendChild(modal);
  allModals.push(modal);
  return { modal, box, head, strong, closeBtn };
}

let closedIds = [];
const details = buildModal('details-modal', 'Take Details', ['narrow', 'details'], () => closedIds.push('details-modal'));
const detailsCopyBtn = new El('button', 'details-copy', ['ghost']);
details.head.insertBefore(detailsCopyBtn, details.closeBtn);
const lyrics = buildModal('lyrics-modal', 'Lyrics Editor', [], () => closedIds.push('lyrics-modal'));
lyrics.box._rect = { left: 260, top: 80, width: 920, height: 700 };

// Studio with nativeMaxId (editor-modal) + Tier-3 blocking modal (confirm-modal) + Mastering Rack (rack-panel)
const editorModal = new El('div', 'editor-modal', ['modal', 'hidden']);
const editorBox = new El('div', 'editor', ['modal-box', 'editor']);
const editorHead = new El('div', '', ['ed-head']);
const editorTitle = new El('h1', 'headline');
editorTitle.textContent = 'Write a song';
const editorCloseBtn = new El('button', 'editor-close', ['ghost']);
const editorMaxBtn = new El('button', 'editor-max', ['ed-tool', 'ed-max-btn']);
editorMaxBtn.addEventListener('click', () => {
  editorModal.classList.toggle('editor-max', !editorModal.classList.contains('editor-max'));
});
editorHead.appendChild(editorTitle);
editorHead.appendChild(editorCloseBtn);
editorHead.appendChild(editorMaxBtn);
editorBox.appendChild(editorHead);
editorModal.appendChild(editorBox);
bodyEl.appendChild(editorModal);
allModals.push(editorModal);

const confirmModal = buildModal('confirm-modal', 'Confirm', ['narrow', 'confirm-box'], () => closedIds.push('confirm-modal'));

const rackPanel = new El('div', 'rack-panel', ['rack-panel']);
const rackHead = new El('div', '', ['rack-header']);
const rackTools = new El('div', '', ['rack-header-tools']);
const rackDockBtn = new El('button', 'rack-dock-btn', ['rack-head-btn']);
const rackFitBtn = new El('button', 'rack-fit-btn', ['rack-head-btn']);
let rackFits = true;
rackFitBtn.addEventListener('click', () => { rackFits = !rackFits; });
const rackCloseBtn = new El('button', 'rack-close-btn', ['rack-head-btn', 'close-btn']);
rackTools.appendChild(rackDockBtn);
rackTools.appendChild(rackFitBtn);
rackTools.appendChild(rackCloseBtn);
rackHead.appendChild(rackTools);
rackPanel.appendChild(rackHead);
bodyEl.appendChild(rackPanel);

const doc = {
  readyState: 'complete',
  documentElement: rootEl,
  body: bodyEl,
  parentNode: null,
  _listeners: {},
  getElementById(id) { return byId.get(id) || null; },
  querySelector(sel) {
    if (sel === '.player') return player;
    return bodyEl.querySelector(sel);
  },
  querySelectorAll(sel) {
    if (sel === '.modal') return allModals;
    return bodyEl.querySelectorAll(sel);
  },
  createElement(tag) { return new El(tag); },
  createDocumentFragment() { return new El('frag'); },
  addEventListener: El.prototype.addEventListener,
  dispatchEvent: El.prototype.dispatchEvent,
};
rootEl.parentNode = doc;

const win = {
  innerWidth: 1440,
  innerHeight: 900,
  document: doc,
  parentNode: null,
  _listeners: {},
  MutationObserver: FakeMutationObserver,
  CustomEvent: function (t) { return makeEvent(t); },
  Event: function (t) { return makeEvent(t); },
  localStorage: {
    getItem(k) { return storage.has(k) ? storage.get(k) : null; },
    setItem(k, v) { storage.set(k, String(v)); },
  },
  requestAnimationFrame(fn) { fn(); return 1; },
  setTimeout(fn) { fn(); return 1; },
  clearTimeout() {},
  closeDetails() { details.modal.classList.add('hidden'); closedIds.push('details-modal'); },
  closeLyricsEditor() { lyrics.modal.classList.add('hidden'); closedIds.push('lyrics-modal'); },
  closeEditor() { editorModal.classList.add('hidden'); closedIds.push('editor-modal'); },
  closeConfirmModal() { confirmModal.modal.classList.add('hidden'); closedIds.push('confirm-modal'); },
  Rack: {
    isOpen: false,
    fitsWindow() { return rackFits; },
    toggle(on) {
      const next = typeof on === 'boolean' ? on : !rackPanel.classList.contains('is-open');
      this.isOpen = next;
      rackPanel.classList.toggle('is-open', next);
      if (!next) closedIds.push('rack-panel');
    },
  },
  Refine: {
    isOpen: false,
    close() { this.isOpen = false; refineModalRef.classList.add('hidden'); closedIds.push('refine-modal'); },
  },
  addEventListener: El.prototype.addEventListener,
  dispatchEvent: El.prototype.dispatchEvent,
};
doc.parentNode = win;

let refineModalRef = null;
vm.runInNewContext(code, { window: win, document: doc, localStorage: win.localStorage, MutationObserver: FakeMutationObserver, requestAnimationFrame: win.requestAnimationFrame, setTimeout: win.setTimeout, clearTimeout: win.clearTimeout, CustomEvent: win.CustomEvent, Event: win.Event });

const WM = win.WindowManager;
if (!WM) throw new Error('WindowManager not exported');

// 1. Open Details and Lyrics -> cascading, z-index focus stacking, & multi-window switcher bar
details.modal.classList.remove('hidden');
const dockEarly = doc.getElementById('wm-dock');
if (dockEarly && !dockEarly.classList.contains('hidden')) {
  throw new Error('Dock should stay hidden when only 1 unminimized window is open');
}
lyrics.modal.classList.remove('hidden');
if (WM.topmost() !== 'lyrics-modal') throw new Error('Expected lyrics-modal on top, got ' + WM.topmost());
if (parseInt(lyrics.modal.style.zIndex, 10) <= parseInt(details.modal.style.zIndex, 10)) {
  throw new Error('Expected lyrics zIndex > details zIndex');
}
const dockMulti = doc.getElementById('wm-dock');
if (!dockMulti || dockMulti.classList.contains('hidden')) {
  throw new Error('Expected multi-window switcher bar visible when 2 floating windows are open');
}
// Clicking Details pill in the multi-window switcher bar brings Details to front
const detailsPill = dockMulti.querySelectorAll('[data-wm-dock-id]').find(b => b.dataset.wmDockId === 'details-modal');
if (!detailsPill) throw new Error('Expected details-modal pill in multi-window dock');
detailsPill.click();
if (WM.topmost() !== 'details-modal') throw new Error('Dock pill click did not switch focus to details-modal');

// Clicking Lyrics window interior (even if child stops propagation) brings Lyrics to front, then clicking Details brings Details to front
lyrics.box.dispatchEvent(makeEvent('pointerdown', { clientX: 300, clientY: 160, target: lyrics.box }));
doc.dispatchEvent(makeEvent('pointerup', { clientX: 300, clientY: 160 }));
if (WM.topmost() !== 'lyrics-modal') throw new Error('Click did not focus lyrics-modal');
details.box.dispatchEvent(makeEvent('pointerdown', { clientX: 250, clientY: 160, target: details.box }));
doc.dispatchEvent(makeEvent('pointerup', { clientX: 250, clientY: 160 }));
if (WM.topmost() !== 'details-modal') throw new Error('Click did not focus details-modal');
if (!details.box.classList.contains('wm-focused') || lyrics.box.classList.contains('wm-focused')) {
  throw new Error('wm-focused class mismatch');
}

// 2. Titlebar drag on Details (autoHeight stays unlocked, position updates & persists)
details.head.dispatchEvent(makeEvent('pointerdown', { clientX: 300, clientY: 115, target: details.strong }));
doc.dispatchEvent(makeEvent('pointermove', { clientX: 420, clientY: 175 }));
doc.dispatchEvent(makeEvent('pointerup', { clientX: 420, clientY: 175 }));
const dState = WM.state('details-modal');
if (!dState.placed || dState.rect.left !== 320 || dState.rect.top !== 160) {
  throw new Error('Unexpected dragged rect: ' + JSON.stringify(dState.rect));
}
if (dState.heightLocked) throw new Error('Horizontal/move drag on autoHeight modal should keep height unlocked');

// 3. Perimeter SE corner resize on Lyrics -> updates width & height + responsive wm-narrow class
const lr = lyrics.box.getBoundingClientRect();
const hit = WM.hitTest(lr.right + 2, lr.bottom + 2, doc.body);
if (!hit || hit.rec.id !== 'lyrics-modal' || hit.dir !== 'se') {
  throw new Error('Expected SE resize hit on lyrics-modal, got ' + JSON.stringify(hit && hit.dir));
}
win.dispatchEvent(makeEvent('pointerdown', { clientX: lr.right + 2, clientY: lr.bottom + 2, target: doc.body }));
doc.dispatchEvent(makeEvent('pointermove', { clientX: lr.right - 220, clientY: lr.bottom + 60 }));
doc.dispatchEvent(makeEvent('pointerup', { clientX: lr.right - 220, clientY: lr.bottom + 60 }));
const lState = WM.state('lyrics-modal');
if (lState.rect.left !== 286 || lState.rect.top !== 106 || lState.rect.width !== 698 || lState.rect.height !== 717) {
  throw new Error('Unexpected resized lyrics rect: ' + JSON.stringify(lState.rect));
}
if (!lyrics.box.classList.contains('wm-narrow')) {
  throw new Error('Expected wm-narrow class at width 698');
}

// 4. Aero Left-Edge Snap & Maximize/Restore
WM.snap('lyrics-modal', 'left');
if (lState.rect.left !== 0 || lState.rect.width !== 720 || lState.rect.height !== 823) {
  throw new Error('Left snap did not tile 50% above player: ' + JSON.stringify(lState.rect));
}
WM.maximize('lyrics-modal', true);
if (!lyrics.box.classList.contains('wm-maximized')) throw new Error('Expected wm-maximized');
WM.maximize('lyrics-modal', false);
if (lyrics.box.classList.contains('wm-maximized')) throw new Error('Expected restore from maximize');

// 5. Minimize Lyrics to Dock -> Details becomes topmost -> Escape closes Details, NOT minimized Lyrics!
WM.minimize('lyrics-modal', true);
const dock = doc.getElementById('wm-dock');
if (!dock || dock.classList.contains('hidden')) throw new Error('Expected #wm-dock visible');
if (WM.topmost() !== 'details-modal') throw new Error('Expected details-modal topmost after minimizing lyrics');

closedIds = [];
win.dispatchEvent(makeEvent('keydown', { key: 'Escape', target: doc.body }));
if (closedIds.join(',') !== 'details-modal') {
  throw new Error('Escape should close topmost details-modal, closed: ' + closedIds.join(','));
}
if (!WM.state('lyrics-modal').minimized || !lyrics.modal.classList.contains('wm-minimized')) {
  throw new Error('Minimized lyrics-modal should stay minimized after Escape');
}

// Pressing Escape again with ONLY minimized windows open must NOT close minimized lyrics-modal
win.dispatchEvent(makeEvent('keydown', { key: 'Escape', target: doc.body }));
if (!WM.state('lyrics-modal').minimized) {
  throw new Error('Second Escape closed minimized lyrics-modal');
}

// Re-calling classList.remove('hidden') on minimized lyrics-modal auto-restores it from the dock!
lyrics.modal.classList.remove('hidden');
if (WM.state('lyrics-modal').minimized || !dock.classList.contains('hidden')) {
  throw new Error('Re-opening minimized window did not restore it from dock');
}

// 6. Unified circular window controls (Minimise / Maximise / Close) & hiding legacy controls
if (!details.closeBtn.classList.contains('wm-legacy-ctrl')) {
  throw new Error('Expected legacy #details-close to have wm-legacy-ctrl');
}
if (detailsCopyBtn.classList.contains('wm-legacy-ctrl')) {
  throw new Error('Expected #details-copy action button NOT to be hidden');
}
if (!editorCloseBtn.classList.contains('wm-legacy-ctrl') || !editorMaxBtn.classList.contains('wm-legacy-ctrl')) {
  throw new Error('Expected legacy #editor-close and #editor-max to have wm-legacy-ctrl');
}
const edBtns = editorHead.querySelector('.wm-win-btns');
if (!edBtns || !edBtns.querySelector('.wm-btn-min') || !edBtns.querySelector('.wm-btn-max') || !edBtns.querySelector('.wm-btn-close')) {
  throw new Error('Expected unified min/max/close circular buttons in editor-modal');
}
editorModal.classList.remove('hidden');
edBtns.querySelector('.wm-btn-max').click();
if (!editorBox.classList.contains('wm-maximized') || !editorModal.classList.contains('editor-max') ||
    edBtns.querySelector('.wm-btn-max').getAttribute('aria-pressed') !== 'true') {
  throw new Error('Clicking green circular maximize button on editor did not maximize & sync editor-max');
}
edBtns.querySelector('.wm-btn-max').click();
if (editorBox.classList.contains('wm-maximized') || editorModal.classList.contains('editor-max')) {
  throw new Error('Clicking green circular maximize button again did not restore editor');
}
edBtns.querySelector('.wm-btn-close').click();
if (!editorModal.classList.contains('hidden')) {
  throw new Error('Clicking red circular close button did not close editor-modal');
}

// Tier-3 blocking modal disables min/max circles while keeping red close circle active
const cBtns = confirmModal.head.querySelector('.wm-win-btns');
if (!cBtns || !cBtns.querySelector('.wm-btn-min').disabled || !cBtns.querySelector('.wm-btn-max').disabled || cBtns.querySelector('.wm-btn-close').disabled) {
  throw new Error('Expected disabled min/max and enabled close on confirm-modal');
}
confirmModal.modal.classList.remove('hidden');
cBtns.querySelector('.wm-btn-close').click();
if (!confirmModal.modal.classList.contains('hidden')) {
  throw new Error('Clicking red close circle did not close confirm-modal');
}

// Rack panel hides legacy #rack-close-btn, preserves #rack-dock-btn & #rack-fit-btn, and wires min/max/close circles
if (!rackCloseBtn.classList.contains('wm-legacy-ctrl')) {
  throw new Error('Expected #rack-close-btn to have wm-legacy-ctrl');
}
if (rackDockBtn.classList.contains('wm-legacy-ctrl') || rackFitBtn.classList.contains('wm-legacy-ctrl')) {
  throw new Error('Expected #rack-dock-btn and #rack-fit-btn to stay visible');
}
const rBtns = rackTools.querySelector('.wm-win-btns');
if (!rBtns) throw new Error('Expected .wm-win-btns inside .rack-header-tools');
rackPanel.classList.add('is-open');
rBtns.querySelector('.wm-btn-max').click();
if (rackFits !== false || rBtns.querySelector('.wm-btn-max').getAttribute('aria-pressed') !== 'true') {
  throw new Error('Clicking rack green maximize circle did not toggle full size');
}
rBtns.querySelector('.wm-btn-close').click();
if (rackPanel.classList.contains('is-open')) {
  throw new Error('Clicking rack red close circle did not close rack');
}

// Refine + Mastering Rack simultaneous multi-window switching (refine-modal is tier: 'floating', no blocking scrim)
const refineModal = new El('div', 'refine-modal', ['modal', 'refine-modal', 'hidden']);
refineModalRef = refineModal;
const refineBox = new El('div', 'refine-shell', ['modal-box', 'refine-shell']);
const refineHead = new El('header', '', ['refine-head']);
refineBox.appendChild(refineHead);
refineModal.appendChild(refineBox);
bodyEl.appendChild(refineModal);
WM.register(refineModal);
if (!refineModal.classList.contains('wm-tier-floating')) {
  throw new Error('Expected refine-modal to be wm-tier-floating so it never blocks clicks on rack-panel');
}
refineModal.classList.remove('hidden');
win.Refine.isOpen = true;
win.Rack.toggle(true);
if (WM.topmost() !== 'rack-panel') throw new Error('Expected rack-panel on top after opening');
// Clicking inside refineBox switches active window to refine-modal while rack-panel remains open
refineBox.dispatchEvent(makeEvent('pointerdown', { clientX: 350, clientY: 200, target: refineHead }));
doc.dispatchEvent(makeEvent('pointerup', { clientX: 350, clientY: 200 }));
if (WM.topmost() !== 'refine-modal' || !rackPanel.classList.contains('is-open')) {
  throw new Error('Expected refine-modal focused while rack-panel stays open');
}
// Pressing M while Refine is on top brings Mastering Rack to the front (without closing it)
win.dispatchEvent(makeEvent('keydown', { key: 'm', target: doc.body }));
if (WM.topmost() !== 'rack-panel' || !win.Rack.isOpen || !win.Refine.isOpen) {
  throw new Error('Expected M to bring rack-panel to front while refine-modal stays open');
}
// Pressing M a second time while Mastering Rack IS on top closes Mastering Rack (even with Refine open behind it!)
win.dispatchEvent(makeEvent('keydown', { key: 'm', target: doc.body }));
if (win.Rack.isOpen || rackPanel.classList.contains('is-open')) {
  throw new Error('Expected second M when rack-panel is topmost to close rack-panel');
}
if (WM.topmost() !== 'refine-modal' || !win.Refine.isOpen) {
  throw new Error('Expected refine-modal to become topmost after closing rack-panel');
}
// Pressing R while Refine is on top closes Refine
win.dispatchEvent(makeEvent('keydown', { key: 'r', target: doc.body }));
if (win.Refine.isOpen || !refineModal.classList.contains('hidden')) {
  throw new Error('Expected R when refine-modal is topmost to close refine-modal');
}

// 7. Persistence in localStorage
const saved = JSON.parse(storage.get('yeufonic.wm.v1') || '{}');
if (!saved['details-modal'] || saved['details-modal'].left !== 320) {
  throw new Error('Saved geometry missing from localStorage: ' + JSON.stringify(saved));
}
console.log('ALL_WM_TESTS_OK');
"""
    res = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, check=False)
    assert res.returncode == 0, f"WindowManager Node test failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
    assert "ALL_WM_TESTS_OK" in res.stdout
