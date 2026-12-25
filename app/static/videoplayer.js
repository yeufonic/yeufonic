/* The player on the Video tab's stage (loaded by animate.js the first time the stage is shown).  The browser plays the
   video; the controls are ours, so that they look the same everywhere and the page's keys have only one listener:
   the browser's own answer space and the arrows as well, whenever they have the focus.

     VideoPlayer.attach(video, { shots, step, pick, prev, next, media }) -> { ratio(w / h), refresh(), key(event), paint() }

   shots() is where each shot of the video on the stage starts, [{ index, at }], or [] for a single clip; step(way)
   goes to the clip before or after a single one, and step(0) says whether there are others; pick(index) opens a shot to be changed.
   prev and next name the two buttons where they go between something else than shots (the Videos playlist).
   media is what the controls work, where the sound comes from somewhere else than the video: the parts of a media
   element used here, and its events.  Its volume is its own to keep. */
(function () {
  'use strict';
  var t = (window._I18N && window._I18N.t) || function (s, vars) {
    return String(s).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] != null ? vars[k] : m; });
  };
  var VOLUME_KEY = 'yeufonic-video-volume', IDLE_MS = 2200, SKIP = 5;

  function icon(d) { return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d + '"/></svg>'; }
  var ICONS = {
    play: icon('M8 5v14l11-7z'), pause: icon('M7 5h4v14H7zM13 5h4v14h-4z'),
    prev: icon('M6 6h2.4v12H6zM19 6v12l-9-6z'), next: icon('M15.6 6H18v12h-2.4zM5 6l9 6-9 6z'),
    loud: icon('M4 9v6h4l5 4V5L8 9zM15.5 8.5a5 5 0 0 1 0 7l1.2 1.2a6.7 6.7 0 0 0 0-9.4z'),
    mute: icon('M4 9v6h4l5 4V5L8 9zM21 9.4 19.6 8 17.5 10.1 15.4 8 14 9.4l2.1 2.1-2.1 2.1 1.4 1.4 2.1-2.1 2.1 2.1 1.4-1.4-2.1-2.1z'),
    full: icon('M5 5h6v2H7v4H5zM13 5h6v6h-2V7h-4zM5 13h2v4h4v2H5zM17 13h2v6h-6v-2h4z'),
    small: icon('M9 5h2v6H5V9h4zM13 5h2v4h4v2h-6zM5 13h6v6H9v-4H5zM13 13h6v2h-4v4h-2z')
  };

  function clock(sec) {
    var n = Math.max(0, Math.floor(Number(sec) || 0));
    return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
  }

  function button(act, name, pic) {
    return '<button type="button" class="vp-btn" data-vp="' + act + '" title="' + name + '" aria-label="' + name + '">' + (pic || '') + '</button>';
  }

  /* A bar that is dragged: `to(share, done)` hears where along it, from 0 to 1. */
  function slider(el, to) {
    var on = false;
    function share(event) {
      var r = el.getBoundingClientRect();
      return Math.max(0, Math.min(1, (event.clientX - r.left) / (r.width || 1)));
    }
    el.addEventListener('pointerdown', function (event) {
      if (event.button !== 0) { return; }
      on = true;
      if (el.setPointerCapture) { el.setPointerCapture(event.pointerId); }
      el.classList.add('dragging');
      to(share(event), false);
    });
    el.addEventListener('pointermove', function (event) { if (on) { to(share(event), false); } });
    function end(event) {
      if (!on) { return; }
      on = false;
      el.classList.remove('dragging');
      to(share(event), true);
    }
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
    return { held: function () { return on; } };
  }

  function attach(video, opts) {
    var media = opts.media || video;
    var box = document.createElement('div');
    box.className = 'vp paused';
    box.dir = 'ltr';
    video.controls = false;
    video.parentNode.insertBefore(box, video);
    box.appendChild(video);
    box.insertAdjacentHTML('beforeend', '<div class="vp-big">' + ICONS.play + '</div><div class="vp-bar">' +
      '<div class="vp-line" role="slider" aria-label="' + t('Position') + '" aria-valuemin="0"><div class="vp-track"><i class="vp-loaded"></i><i class="vp-done"></i><span class="vp-cuts"></span></div>' +
        '<i class="vp-knob"></i><span class="vp-tip"></span></div>' +
      '<div class="vp-row">' + button('prev', opts.prev || t('Previous shot'), ICONS.prev) + button('play', '') + button('next', opts.next || t('Next shot'), ICONS.next) +
        '<span class="vp-time"></span>' +
        '<button type="button" class="vp-shot" data-vp="shot" title="' + t('Change this shot') + '"></button>' +
        '<span class="vp-gap"></span>' + button('mute', '') +
        '<div class="vp-vol" role="slider" aria-label="' + t('Volume') + '" aria-valuemin="0" aria-valuemax="100"><div class="vp-track"><i class="vp-done"></i></div><i class="vp-knob"></i></div>' +
        button('full', '') + '</div></div>');
    var q = function (sel) { return box.querySelector(sel); };
    var line = q('.vp-line'), vol = q('.vp-vol'), tip = q('.vp-tip'), timeEl = q('.vp-time'), shotEl = q('.vp-shot');
    var idle = 0, frame = 0, cuts = [], cutsSig = '', want = null, touched = false, lastText = '';

    /* ---- what it shows */

    function length() { return isFinite(media.duration) && media.duration > 0 ? media.duration : 0; }
    function shotAt(sec) {
      var hit = null;
      cuts.forEach(function (c) { if (c.at <= sec + 0.02) { hit = c; } });
      return hit;
    }
    function paintTime() {
      var len = length(), now = want == null ? media.currentTime : want, part = len ? Math.min(1, now / len) : 0;
      q('.vp-line .vp-done').style.width = q('.vp-line .vp-knob').style.left = (part * 100).toFixed(3) + '%';
      var text = clock(now) + ' / ' + clock(len), on = shotAt(now), shot = on ? on.index : -1;
      if (text + shot === lastText) { return; }
      lastText = text + shot;
      timeEl.textContent = text;
      line.setAttribute('aria-valuemax', String(Math.round(len)));
      line.setAttribute('aria-valuenow', String(Math.round(now)));
      line.setAttribute('aria-valuetext', text);
      shotEl.hidden = !on;
      if (on) { shotEl.textContent = t('Shot {n}', { n: on.index + 1 }); }
    }
    function tick() {
      paintTime();
      frame = media.paused || media.ended ? 0 : requestAnimationFrame(tick);
    }
    function paintLoaded() {
      var len = length(), b = media.buffered, till = 0;
      for (var i = 0; i < b.length; i++) { if (b.start(i) <= media.currentTime + 0.1) { till = Math.max(till, b.end(i)); } }
      q('.vp-loaded').style.width = (len ? Math.min(100, till / len * 100) : 0) + '%';
    }
    function paintPlay() {
      var btn = q('[data-vp="play"]'), name = media.paused ? t('Play') : t('Pause');
      box.classList.toggle('paused', media.paused);
      if (btn.title !== name) { btn.innerHTML = media.paused ? ICONS.play : ICONS.pause; btn.title = name; btn.setAttribute('aria-label', name); }
      wake();
    }
    function paintVolume() {
      var quiet = media.muted || media.volume === 0, btn = q('[data-vp="mute"]'), name = quiet ? t('Sound on') : t('Mute');
      var level = quiet ? 0 : Math.round(media.volume * 100);
      vol.querySelector('.vp-done').style.width = vol.querySelector('.vp-knob').style.left = level + '%';
      vol.setAttribute('aria-valuenow', String(level));
      if (btn.title !== name) { btn.innerHTML = quiet ? ICONS.mute : ICONS.loud; btn.title = name; btn.setAttribute('aria-label', name); }
    }
    function paintCuts() {
      var len = length(), sig = len + '|' + cuts.map(function (c) { return c.at; }).join();
      if (sig === cutsSig) { return; }
      cutsSig = sig;
      q('.vp-cuts').innerHTML = !len ? '' : cuts.filter(function (c) { return c.at > 0.1 && c.at < len; }).map(function (c) {
        return '<b style="left:' + (c.at / len * 100).toFixed(3) + '%"></b>';
      }).join('');
      lastText = '';
      paintTime();
    }

    // The controls go once the pointer has been still for a while and the video is playing
    function wake() {
      clearTimeout(idle);
      box.classList.remove('idle');
      if (!media.paused) { idle = setTimeout(rest, IDLE_MS); }
    }
    function rest() {
      if (media.paused || seek.held() || loud.held() || box.querySelector('.vp-bar:hover')) { wake(); return; }
      box.classList.add('idle');
    }

    /* ---- what it does */

    function toggle() { if (media.paused) { media.play().catch(function () {}); } else { media.pause(); } }
    function go(sec) {
      var len = length();
      media.currentTime = Math.max(0, len ? Math.min(len - 0.05, sec) : sec);
      paintTime();
    }
    // One seek at a time while the line is dragged: the next goes to wherever it has got to
    function dragTo(sec) {
      want = sec;
      if (!media.seeking) { media.currentTime = sec; }
      paintTime();
    }
    var seek = slider(line, function (share, done) {
      var len = length();
      if (!len) { return; }
      dragTo(Math.min(len - 0.05, share * len));
      showTip(share);
      if (done) { media.currentTime = want; want = null; }
    });
    var loud = slider(vol, function (share, done) {
      setVolume(share);
      if (done) { keepVolume(); }
    });
    function setVolume(to) {
      media.volume = Math.max(0, Math.min(1, Math.round(to * 100) / 100));
      media.muted = false;
    }
    function keepVolume() { if (opts.media) { return; } try { localStorage.setItem(VOLUME_KEY, String(media.volume)); } catch (e) { /* for this visit */ } }

    function step(way) {
      if (!cuts.length) { opts.step(way); return; }
      var now = media.currentTime, on = shotAt(now), k = on ? cuts.indexOf(on) : -1;
      // back to the start of this shot first, unless it has only just begun
      var to = way > 0 ? cuts[k + 1] : on && now - on.at > 1.5 ? on : cuts[Math.max(0, k - 1)];
      if (to) { go(to.at + 0.01); }
    }

    function fullEl() { return document.fullscreenElement || document.webkitFullscreenElement; }
    function isFull() { return fullEl() === box; }
    function toggleFull() {
      if (isFull()) { (document.exitFullscreen || document.webkitExitFullscreen).call(document); return; }
      var ask = box.requestFullscreen || box.webkitRequestFullscreen, got;
      // an iPhone shows only a video full screen, in its own player
      if (!ask) { if (video.webkitEnterFullscreen) { video.webkitEnterFullscreen(); } return; }
      got = ask.call(box);
      if (got && got.catch) { got.catch(function () {}); }
    }
    function paintFull() {
      var btn = q('[data-vp="full"]'), name = isFull() ? t('Leave full screen') : t('Full screen');
      box.classList.toggle('full', isFull());
      btn.innerHTML = isFull() ? ICONS.small : ICONS.full;
      btn.title = name;
      btn.setAttribute('aria-label', name);
      wake();
    }

    function showTip(share) {
      var len = length(), on = shotAt(share * len);
      tip.textContent = (on ? t('Shot {n}', { n: on.index + 1 }) + ' · ' : '') + clock(share * len);
      var half = tip.offsetWidth / 2, wide = line.offsetWidth;
      tip.style.left = Math.max(half, Math.min(wide - half, share * wide)) + 'px';
    }

    /* ---- the pointer */

    // Nothing here takes the focus, and a text box that has it lets go: the keys are the video's from now on
    box.addEventListener('mousedown', function (event) {
      event.preventDefault();
      if (document.activeElement && document.activeElement !== document.body) { document.activeElement.blur(); }
    });
    box.addEventListener('pointermove', wake);
    box.addEventListener('pointerdown', function (event) {
      touched = event.pointerType === 'touch' && box.classList.contains('idle');
      wake();
    });
    box.addEventListener('pointerleave', function () { if (!media.paused && !isFull()) { clearTimeout(idle); idle = setTimeout(rest, 400); } });
    video.addEventListener('click', function () {
      if (touched) { touched = false; return; }      // a tap brings the controls back first
      toggle();
    });
    video.addEventListener('dblclick', toggleFull);
    line.addEventListener('pointermove', function (event) {
      var r = line.getBoundingClientRect();
      showTip(Math.max(0, Math.min(1, (event.clientX - r.left) / (r.width || 1))));
    });
    q('.vp-row').addEventListener('click', function (event) {
      var btn = event.target.closest('[data-vp]'), act = btn && btn.dataset.vp;
      if (!act) { return; }
      if (act === 'play') { toggle(); }
      else if (act === 'prev') { step(-1); }
      else if (act === 'next') { step(1); }
      else if (act === 'full') { toggleFull(); }
      else if (act === 'mute') {
        if (media.muted || media.volume === 0) { media.muted = false; if (media.volume === 0) { media.volume = 0.7; } } else { media.muted = true; }
      } else if (act === 'shot') {
        var on = shotAt(media.currentTime);
        if (isFull()) { toggleFull(); }
        if (on) { opts.pick(on.index); }
      }
    });

    /* ---- the video */

    ['play', 'playing'].forEach(function (name) {
      media.addEventListener(name, function () { paintPlay(); if (!frame) { frame = requestAnimationFrame(tick); } });
    });
    ['pause', 'ended'].forEach(function (name) { media.addEventListener(name, paintPlay); });
    ['timeupdate', 'seeked', 'emptied'].forEach(function (name) { media.addEventListener(name, paintTime); });
    media.addEventListener('seeked', function () { if (want != null && Math.abs(media.currentTime - want) > 0.05) { media.currentTime = want; } });
    media.addEventListener('progress', paintLoaded);
    media.addEventListener('timeupdate', paintLoaded);
    media.addEventListener('volumechange', paintVolume);
    video.addEventListener('loadedmetadata', function () {
      if (video.videoWidth && video.videoHeight) { ratio(video.videoWidth / video.videoHeight); }
      paintCuts();
      paintTime();      // the next video may be exactly as long as the last
      paintLoaded();
    });
    ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (name) { document.addEventListener(name, paintFull); });

    /* ---- the keys, handed over by the page */

    function key(event) {
      if (event.ctrlKey || event.metaKey || event.altKey) { return false; }
      var k = event.key, did = true;
      if (event.code === 'Space') { if (!event.repeat) { toggle(); } }
      else if (k === 'ArrowLeft' && !event.shiftKey) { go(media.currentTime - SKIP); }
      else if (k === 'ArrowRight' && !event.shiftKey) { go(media.currentTime + SKIP); }
      else if (k === 'ArrowUp' && !event.shiftKey) { setVolume(media.volume + 0.05); keepVolume(); }
      else if (k === 'ArrowDown' && !event.shiftKey) { setVolume(media.volume - 0.05); keepVolume(); }
      else if ((k === 'f' || k === 'F') && !event.shiftKey) { if (!event.repeat) { toggleFull(); } }
      else { did = false; }
      if (did) { event.preventDefault(); wake(); }
      return did || isFull();      // full screen, the page's other keys would open things no one can see
    }

    function ratio(r) { box.style.setProperty('--vp-ratio', String(Math.round(r * 1000) / 1000)); }

    try {
      var kept = opts.media ? NaN : parseFloat(localStorage.getItem(VOLUME_KEY));
      if (kept >= 0 && kept <= 1) { media.volume = kept; }
    } catch (e) { /* as loud as it is */ }
    paintPlay();
    paintVolume();
    paintFull();
    paintTime();
    return {
      ratio: ratio,
      key: key,
      paint: function () { paintPlay(); paintTime(); paintLoaded(); },
      refresh: function () {
        cuts = opts.shots() || [];
        paintCuts();
        q('[data-vp="prev"]').hidden = q('[data-vp="next"]').hidden = !cuts.length && !opts.step(0);
      }
    };
  }

  window.VideoPlayer = { attach: attach };
})();
