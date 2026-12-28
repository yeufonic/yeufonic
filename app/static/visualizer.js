/* ==============================================================
   Yeufonic Audio Visualizer & Synced Lyrics Engine
   High-performance WebGL / Canvas2D real-time visualizer,
   ambient mini player backdrop, Hipgnosis album cover integration,
   and synchronised lyrics display.
   ============================================================== */

(function (window, document) {
  'use strict';

  function $(id) { return document && document.getElementById ? document.getElementById(id) : null; }
  function clamp(v, min, max) { return Math.max(min, Math.min(max, v)); }
  function trText(key, vars) {
    if (window && typeof window.t === 'function') { return window.t(key, vars); }
    var out = String(key || '');
    if (vars) {
      Object.keys(vars).forEach(function (k) {
        out = out.replace(new RegExp('\\{' + k + '\\}', 'g'), String(vars[k]));
      });
    }
    return out;
  }

  // The scenes that draw the song's waveform, which is clicked to move through it: the rest have the bar at the foot.
  var WAVE_STRIP = { yeufonic: true, artwork: true, karaoke: true };
  // The scenes drawn over the take's breathing picture, where it has one (the Yeufonic and Artwork scenes draw it
  // themselves).
  var OVER_ART = { kaleidoscope: true, grid: true, liquid: true, bars: true };
  // What can move behind a scene over the take's picture, in front of its breathing backdrop: B steps through them,
  // and each scene starts on its own (chosen by the user, 2026-11-01).
  var ART_MOTIONS = ['breath', 'rays', 'ripples', 'dust', 'depth', 'halo'];
  var ART_MOTION_DEFAULT = { artwork: 'dust', yeufonic: 'breath', karaoke: 'breath', kaleidoscope: 'halo', grid: 'rays', liquid: 'ripples', bars: 'breath' };

  // How many pixels a canvas is drawn at, for each pixel of the page.  The scenes repaint every pixel every frame, so
  // the cost follows the pixel count: a Retina screen (density 2) has four times a PC monitor's pixels for the same
  // page.  So the canvas is drawn at no more than 1.25 and no more than a 1080p screen's worth of pixels, and the
  // browser stretches it to the screen; never below one pixel per pixel of the page.  Nearly everything drawn is
  // blurred or glowing, so the loss is slight.
  var PIXEL_BUDGET = 1920 * 1080;
  var MAX_SCALE = 1.25;
  function backingScale(w, h) {
    var dpr = window.devicePixelRatio || 1;
    var fit = Math.sqrt(PIXEL_BUDGET / Math.max(1, w * h));
    return Math.min(dpr, MAX_SCALE, Math.max(1, fit));
  }

  // At most about 60 paints a second.  A 120 Hz screen asks for twice that, which doubles the work for no visible
  // gain and runs motion tuned per frame at twice its pace.  A frame is skipped while painting it would come sooner
  // after the last one than 1/60 s less half the screen's own frame: 120 Hz and 240 Hz screens paint 60 a second,
  // 144 Hz about 70, 60 Hz and 75 Hz every frame.
  var PAINT_INTERVAL = 1000 / 60;
  function paintDue(clock, now) {
    var tick = clock.prev ? now - clock.prev : 0;
    clock.prev = now;
    if (clock.last && now - clock.last + tick / 2 < PAINT_INTERVAL) { return false; }
    clock.last = now;
    return true;
  }

  var Visualizer = {
    isOpen: false,
    currentTake: null,
    mode: 'yeufonic', // 'yeufonic' is the fresh install's default; 'wave', 'aurora', 'cosmic', ...
    lastNonVideoMode: 'yeufonic',
    videoCache: {},
    videoLastSyncAt: 0,
    artMode: 'sleeve', // 'sleeve', 'aura', 'off'
    showLyrics: true,
    miniEnabled: true,
    fpsCap: 60,
    artPollTimer: null,
    lastArtCheckTime: 0,

    // Audio Analysis State
    audioCtx: null,
    analyser: null,
    dataFreq: null,
    dataTime: null,
    bassEnergy: 0,
    midEnergy: 0,
    trebleEnergy: 0,
    beatDetected: false,
    lastBeatTime: 0,
    beatThreshold: 0.15,

    // Rendering animation frame IDs
    fullAnimId: null,
    miniAnimId: null,
    lastFrameTime: 0,

    // Synced lyrics data
    lyricsLines: [],
    activeLineIdx: -1,
    lyricsRenderedForTake: null,
    hasTimings: false,
    hasLrcTimings: false,
    hasDirectSync: false,
    parsedAbcModel: null,
    beatsCache: {},
    beatsInFlight: {},
    syncCache: {},
    syncInFlight: {},
    syncPollTimer: null,
    syncUserStarted: null,
    abcFetched: {},
    abcInFlight: {},
    guideVocalOn: false,
    guideVocalLevel: 0.33,
    guideVocalOverrideUrl: null,
    guideAudio: null,
    guideAudioSrc: null,
    guideWired: false,
    guideLastSeekAt: 0,
    guideLastRateAt: 0,
    guideFaderDragging: false,
    guideSyncCache: {},
    guideSyncInFlight: {},
    guidePreparing: null,
    guidePrepPct: 0,
    guidePrepTimer: null,

    // Artwork animation & dynamic motion state
    artX: 0,
    artY: 0,
    lastDriftX: 0,
    lastDriftY: 0,
    lastDynamicsTime: 0,
    smoothBankX: 0,
    smoothBankY: 0,
    smoothSlideX: 65,
    vinylAngle: 0,
    vinylDegPerSec: 200,
    beatTarget: 0,
    beatImpulse: 0,
    ring1Scale: 1,
    ring1Opacity: 0,
    ring2Scale: 1,
    ring2Opacity: 0,

    // Additional visualizer mode states
    gridOffset: 0,
    liquidCanvas: null,
    swarmParticles: null,
    barLevels: null,
    barPeaks: null,
    barPeakTimes: null,

    // Stars for cosmic mode
    stars: null,

    /* ------------------------------------------------------------- Initialisation */
    init: function () {
      this.loadSettings();
      this.wireElements();
      this.initCosmicStars();
      this.initSwarmParticles();
      this.initBars();
      this.resizeMini();
      this.startMini();
    },

    loadSettings: function () {
      try {
        var savedMode = localStorage.getItem('yue2.vis.mode');
        if (savedMode) {
          this.mode = savedMode;
          if (savedMode !== 'video') { this.lastNonVideoMode = savedMode; }
        }
        var savedFallback = localStorage.getItem('yue2.vis.lastNonVideoMode');
        if (savedFallback && savedFallback !== 'video') { this.lastNonVideoMode = savedFallback; }
        var savedArt = localStorage.getItem('yue2.vis.artMode');
        if (savedArt) { this.artMode = savedArt; }
        var savedLyrics = localStorage.getItem('yue2.vis.lyrics');
        if (savedLyrics !== null) { this.showLyrics = savedLyrics === '1'; }
        var savedMini = localStorage.getItem('yue2.vis.mini');
        if (savedMini !== null) { this.miniEnabled = savedMini === '1'; }
        var savedGuideLevel = parseFloat(localStorage.getItem('yue2.vis.guideLevel'));
        if (isFinite(savedGuideLevel) && savedGuideLevel >= 0 && savedGuideLevel <= 1) {
          this.guideVocalLevel = Math.round(savedGuideLevel * 100) / 100;
        }
      } catch (e) { /* ignore storage errors */ }
    },

    saveSettings: function (which) {
      try {
        localStorage.setItem('yue2.vis.mode', this.mode);
        if (this.lastNonVideoMode && this.lastNonVideoMode !== 'video') {
          localStorage.setItem('yue2.vis.lastNonVideoMode', this.lastNonVideoMode);
        }
        localStorage.setItem('yue2.vis.artMode', this.artMode);
        localStorage.setItem('yue2.vis.lyrics', this.showLyrics ? '1' : '0');
        localStorage.setItem('yue2.vis.mini', this.miniEnabled ? '1' : '0');
      } catch (e) { /* ignore */ }
      if (this.miniEnabled) { this.startMini(); }

      // The page takes up a setting only when the server's value changes (adoptVisualizerSettings), so a choice made
      // here holds while its save is on the way, or if the save is refused.

      // Persist to backend settings
      if (typeof window.api === 'function') {
        if (!which || which === 'mode') {
          window.api('/api/settings', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ key: 'appearance.visualizer_mode', value: this.mode })
          }).catch(function () {});
        }
        if (!which || which === 'art') {
          window.api('/api/settings', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ key: 'appearance.visualizer_art', value: this.artMode })
          }).catch(function () {});
        }
        if (!which || which === 'mini') {
          window.api('/api/settings', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ key: 'appearance.mini_visualizer', value: this.miniEnabled ? 'on' : 'off' })
          }).catch(function () {});
        }
      }
    },

    /* ------------------------------------------------------------- Audio Hook */
    ensureAudioNode: function () {
      var audio = $('audio');
      if (!audio) { return false; }

      // Prefer sharing Rack's AudioContext and Analyser
      if (window.RackEngine && !window.RackEngine.ctx && typeof window.RackEngine.init === 'function') {
        try { window.RackEngine.init(); } catch (e) {}
      }
      if (window.RackEngine && window.RackEngine.ctx) {
        this.audioCtx = window.RackEngine.ctx;
        if (window.RackEngine.analyser) {
          this.analyser = window.RackEngine.analyser;
        }
      }

      if (!this.audioCtx) {
        var AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) { return false; }
        this.audioCtx = new AudioCtx();
      }

      if (this.audioCtx && this.audioCtx.state === 'suspended') {
        this.audioCtx.resume().catch(function () {});
      }

      if (!this.analyser) {
        this.analyser = this.audioCtx.createAnalyser();
        this.analyser.fftSize = 512;
        this.analyser.smoothingTimeConstant = 0.8;
        if (window.RackEngine && window.RackEngine.sourceNode) {
          try { window.RackEngine.sourceNode.connect(this.analyser); } catch (e) {}
        }
      }

      if (!this.dataFreq || this.dataFreq.length !== this.analyser.frequencyBinCount) {
        this.dataFreq = new Uint8Array(this.analyser.frequencyBinCount);
        this.dataTime = new Uint8Array(this.analyser.fftSize);
      }
      return true;
    },

    updateAudioMetrics: function () {
      if (!this.analyser || !this.dataFreq) { return; }
      this.analyser.getByteFrequencyData(this.dataFreq);
      this.analyser.getByteTimeDomainData(this.dataTime);

      var bins = this.dataFreq.length;
      if (!bins) { return; }

      // Bass: 20Hz - 160Hz (~first 8% of bins)
      var bassCount = Math.max(2, Math.floor(bins * 0.08));
      var bassSum = 0;
      for (var b = 0; b < bassCount; b++) { bassSum += this.dataFreq[b]; }
      var rawBass = bassSum / (bassCount * 255);

      // Mid: 300Hz - 2500Hz (~8% to ~35% of bins)
      var midStart = bassCount;
      var midEnd = Math.floor(bins * 0.35);
      var midSum = 0;
      for (var m = midStart; m < midEnd; m++) { midSum += this.dataFreq[m]; }
      var rawMid = midSum / ((midEnd - midStart || 1) * 255);

      // Treble: 3000Hz+ (~35% to ~85% of bins)
      var trebStart = midEnd;
      var trebEnd = Math.floor(bins * 0.85);
      var trebSum = 0;
      for (var t = trebStart; t < trebEnd; t++) { trebSum += this.dataFreq[t]; }
      var rawTreb = trebSum / ((trebEnd - trebStart || 1) * 255);

      // Smooth with envelope followers
      this.bassEnergy = this.bassEnergy * 0.7 + rawBass * 0.3;
      this.midEnergy = this.midEnergy * 0.75 + rawMid * 0.25;
      this.trebleEnergy = this.trebleEnergy * 0.8 + rawTreb * 0.2;

      // Transient beat detection
      var now = performance.now();
      if (rawBass > this.bassEnergy * 1.35 && rawBass > 0.35 && now - this.lastBeatTime > 220) {
        this.beatDetected = true;
        this.lastBeatTime = now;
      } else {
        this.beatDetected = false;
      }
    },

    /* ------------------------------------------------------------- DOM & UI Wiring */
    wireElements: function () {
      var self = this;
      var btnVis = $('btn-visualizer');
      if (btnVis) {
        btnVis.addEventListener('click', function () {
          self.toggle();
        });
      }

      var modal = $('visualizer-modal');
      if (modal) {
        var closeBtn = $('vis-btn-close');
        if (closeBtn) {
          closeBtn.addEventListener('click', function () { self.toggle(false); });
        }

        var fsBtn = $('vis-btn-fullscreen');
        if (fsBtn) {
          fsBtn.addEventListener('click', function () { self.toggleFullscreen(); });
        }

        var artBtn = $('vis-btn-art');
        if (artBtn) {
          artBtn.addEventListener('click', function () { self.cycleArtMode(); });
        }

        var lyricsBtn = $('vis-btn-lyrics');
        if (lyricsBtn) {
          lyricsBtn.addEventListener('click', function () { self.toggleLyrics(); });
        }

        // Previous and next take, as the player's own buttons: through the playlist in the Playlists view.
        ['vis-btn-prev', 'vis-btn-next'].forEach(function (id) {
          var btn = $(id);
          if (!btn) { return; }
          btn.addEventListener('click', function (e) {
            e.stopPropagation();
            var player = $(id === 'vis-btn-prev' ? 'btn-prev' : 'btn-next');
            if (player) { player.click(); }
          });
        });

        // The key labels in the hint line act as their keys when clicked: each sends its own key press, so a click
        // does what pressing it does.  V and Esc close.
        var hint = document.querySelector('.vis-bottom-hint');
        if (hint) {
          hint.addEventListener('click', function (e) {
            var key = e.target.closest('kbd[data-key], kbd[data-close]');
            if (!key) { return; }
            e.stopPropagation();
            if (key.dataset.close) { self.toggle(false); return; }
            document.dispatchEvent(new KeyboardEvent('keydown', {
              key: key.dataset.key, code: key.dataset.code || key.dataset.key,
              shiftKey: Boolean(key.dataset.shift), bubbles: true, cancelable: true
            }));
          });
        }

        var pictureBtn = $('vis-btn-picture');
        if (pictureBtn) {
          pictureBtn.addEventListener('click', function (e) {
            e.stopPropagation();
            self.togglePictureMenu();
          });
        }

        modal.addEventListener('click', function (e) {
          if ($('vis-picture-menu') &&
              !e.target.closest('#vis-picture-menu') &&
              !e.target.closest('#vis-btn-picture') &&
              !e.target.closest('#picstyle-modal')) {
            self.closePictureMenu();
          }
        });

        var lyricsClose = $('vis-lyrics-close');
        if (lyricsClose) {
          lyricsClose.addEventListener('click', function (e) {
            e.stopPropagation();
            self.toggleLyrics(false);
          });
        }
        this.wireLyricsDrag();

        // Mode switch buttons
        var modeBtns = modal.querySelectorAll('.vis-mode-btn');
        Array.prototype.forEach.call(modeBtns, function (btn) {
          btn.addEventListener('click', function () {
            self.setMode(btn.dataset.mode);
          });
        });

        this.wireNav(modal);

        // Hide controls on mouse idle
        var idleTimer = null, lastAt = '';
        modal.addEventListener('mousemove', function (e) {
          // a browser can send one with the pointer where it was, as when the pointer itself is hidden
          if (lastAt === e.screenX + ',' + e.screenY) { return; }
          lastAt = e.screenX + ',' + e.screenY;
          modal.classList.remove('idle');
          clearTimeout(idleTimer);
          idleTimer = setTimeout(function () {
            var guideWrap = $('vis-guide-wrap');
            var guideBusy = Boolean(self.guideFaderDragging || (guideWrap && guideWrap.matches && guideWrap.matches(':hover')));
            if (self.isOpen && !$('vis-picture-menu') && !$('picstyle-modal') && !guideBusy && !modal.querySelector('.vis-nav:hover, .vis-nav .dragging')) { modal.classList.add('idle'); }
          }, 3200);
        });

        // Click outside controls toggles play
        var canvas = $('visualizer-canvas');
        if (canvas) {
          canvas.addEventListener('click', function (e) {
            if ($('vis-picture-menu')) { self.closePictureMenu(); return; }
            if (e.target === canvas) {
              var eff = self.effectiveMode();
              if (WAVE_STRIP[eff] && self.seekWaveStrip(e)) { return; }
              var playBtn = $('btn-play');
              if (playBtn) { playBtn.click(); }
            }
          });
        }
        var visVideo = $('vis-video');
        if (visVideo) {
          visVideo.addEventListener('click', function (e) {
            if ($('vis-picture-menu')) { self.closePictureMenu(); return; }
            if (e.target === visVideo) {
              var playBtn = $('btn-play');
              if (playBtn) { playBtn.click(); }
            }
          });
          visVideo.addEventListener('loadedmetadata', function () {
            if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
          });
        }
      }

      window.addEventListener('resize', function () {
        if (self.isOpen) { self.resizeFull(); self.positionPictureMenu(); }
        self.resizeMini();
      });

      document.addEventListener('fullscreenchange', function () {
        if (self.isOpen) { self.resizeFull(); self.positionPictureMenu(); }
      });

      // Hook audio play/pause events
      var audio = $('audio');
      if (audio) {
        audio.addEventListener('play', function () {
          self.ensureAudioNode();
          self.startMini();
          if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
        });
        audio.addEventListener('pause', function () {
          self.renderMiniFrame(performance.now());
          if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
        });
        audio.addEventListener('ended', function () {
          self.renderMiniFrame(performance.now());
          if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
        });
        audio.addEventListener('seeking', function () {
          if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
        });
        audio.addEventListener('seeked', function () {
          if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
        });
        audio.addEventListener('ratechange', function () {
          if (self.isOpen && self.effectiveMode() === 'video') { self.syncVideo(true); }
        });
        audio.addEventListener('timeupdate', function () {
          if (self.isOpen && self.hasTimings) { self.updateLyrics(audio.currentTime); }
        });
      }
    },

    /* ------------------------------------------------------------- Modal Toggle */
    /* From the Videos playlist (app.js, VideoList) it opens on the video being watched, which goes on without a break:
       VideoList has the picture ready first and then opens this itself. */
    guestVideo: false,      // the Video scene for this visit, whatever scene is the chosen one
    toggle: function (forceOpen) {
      var next = forceOpen !== undefined ? Boolean(forceOpen) : !this.isOpen;
      if (next === this.isOpen) { return; }
      if (next && window.VideoList && window.VideoList.give && window.VideoList.give()) { return; }
      this.isOpen = next;
      if (!next) { this.guestVideo = false; }

      var modal = $('visualizer-modal');
      var btnVis = $('btn-visualizer');
      if (btnVis) { btnVis.classList.toggle('active', this.isOpen); }

      if (modal) {
        modal.classList.toggle('hidden', !this.isOpen);
        modal.setAttribute('aria-hidden', String(!this.isOpen));
      }

      document.body.classList.toggle('visualizer-open', this.isOpen);

      if (this.isOpen) {
        this.ensureAudioNode();
        this.resizeFull();
        this.updateTakeInfo();
        this.ensureTakeVideo(this.currentTake, true);
        this.updateButtonsState();
        this.updateKaraokeMatchButton();
        this.ensureDirectSync(this.currentTake);
        this.updateSyncAudioButton();
        this.syncGuideVocal();
        this.syncVideo(true);
        this.startFull();
      } else {
        this.stopVideo();
        this.stopGuideVocal();
        this.stopSyncPolling();
        this.closePictureMenu();
        var picStyle = $('picstyle-modal');
        if (picStyle && modal && modal.contains(picStyle)) {
          if (typeof picStyle._cancel === 'function') { picStyle._cancel(); } else { picStyle.remove(); }
        }
        this.stopFull();
        // The player's waveform is not drawn while this covers it (app.js waveLoop): bring it up to date.
        if (typeof window.drawWave === 'function') { window.drawWave(); }
        if (window.VideoList && window.VideoList.takeBack) { window.VideoList.takeBack(); }
      }
    },

    toggleFullscreen: function () {
      if (typeof window.toggleFullscreen === 'function') {
        window.toggleFullscreen();
        return;
      }
      var modal = $('visualizer-modal') || document.documentElement;
      if (!modal) { return; }
      if (!document.fullscreenElement) {
        if (modal.requestFullscreen) { modal.requestFullscreen().catch(function () {}); }
      } else {
        if (document.exitFullscreen) { document.exitFullscreen().catch(function () {}); }
      }
    },

    /* Where the song is, along the foot of the screen, and a way to go anywhere in it, in the scenes without a
       waveform of their own.  It goes away with the other controls, but the keys that move or stop the song bring it
       back by itself. */
    wireNav: function (modal) {
      var hint = modal.querySelector('.vis-bottom-hint'), audio = $('audio');
      if (!hint || !audio || $('vis-nav')) { return; }
      var nav = document.createElement('div');
      nav.id = 'vis-nav';
      nav.className = 'vis-nav';
      nav.dir = 'ltr';
      nav.innerHTML = '<button type="button" class="vp-btn"></button><span class="vis-nav-now"></span>' +
        '<div class="vp-line" role="slider" aria-valuemin="0"><div class="vp-track"><i class="vp-done"></i></div><i class="vp-knob"></i><span class="vp-tip"></span></div>' +
        '<span class="vis-nav-all"></span>';
      hint.parentNode.insertBefore(nav, hint);
      var line = nav.querySelector('.vp-line'), tip = nav.querySelector('.vp-tip'), self = this, held = false;
      line.setAttribute('aria-label', t('Position'));
      function share(e) {
        var r = line.getBoundingClientRect(), at = Math.max(0, Math.min(1, (e.clientX - r.left) / (r.width || 1)));
        tip.textContent = self.navClock(at * (isFinite(audio.duration) ? audio.duration : 0));
        tip.style.left = (at * 100) + '%';
        return at;
      }
      function go(at, done) {
        if (!isFinite(audio.duration) || !audio.duration) { return; }
        self.navWant = Math.min(audio.duration - 0.05, at * audio.duration);
        // one move at a time while it is dragged: the next goes to wherever it has got to
        if (done || !audio.seeking) { audio.currentTime = self.navWant; }
        if (done) { self.navWant = null; }
        self.paintNav();
      }
      line.addEventListener('pointerdown', function (e) {
        if (e.button !== 0) { return; }
        held = true;
        if (line.setPointerCapture) { line.setPointerCapture(e.pointerId); }
        line.classList.add('dragging');
        go(share(e), false);
      });
      line.addEventListener('pointermove', function (e) { var at = share(e); if (held) { go(at, false); } });
      ['pointerup', 'pointercancel'].forEach(function (name) {
        line.addEventListener(name, function (e) {
          if (!held) { return; }
          held = false;
          line.classList.remove('dragging');
          go(share(e), true);
        });
      });
      nav.addEventListener('mousedown', function (e) { e.preventDefault(); });       // the keys stay the page's
      nav.querySelector('button').addEventListener('click', function () {
        var play = $('btn-play');
        if (play) { play.click(); }
      });
      var gone = 0;
      document.addEventListener('keydown', function (e) {
        if (!self.isOpen || WAVE_STRIP[self.effectiveMode()] || !(e.code === 'Space' || e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { return; }
        modal.classList.add('vis-nav-shown');
        clearTimeout(gone);
        gone = setTimeout(function () { modal.classList.remove('vis-nav-shown'); }, 2500);
      }, true);
    },

    navWant: null,
    navClock: function (sec) {
      var n = Math.max(0, Math.floor(Number(sec) || 0));
      return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
    },

    paintNav: function () {
      var nav = $('vis-nav'), audio = $('audio');
      if (!nav || !audio) { return; }
      var len = isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 0;
      var now = this.navWant == null ? audio.currentTime || 0 : this.navWant;
      var at = (len ? Math.min(100, now / len * 100) : 0).toFixed(2) + '%', stopped = audio.paused || audio.ended;
      nav.classList.toggle('hidden', !len);       // nothing is loaded to play
      var sig = [at, len, stopped].join();
      if (nav.dataset.sig === sig) { return; }
      nav.dataset.sig = sig;
      nav.querySelector('.vp-done').style.width = nav.querySelector('.vp-knob').style.left = at;
      nav.querySelector('.vis-nav-now').textContent = this.navClock(now);
      nav.querySelector('.vis-nav-all').textContent = this.navClock(len);
      var line = nav.querySelector('.vp-line'), btn = nav.querySelector('button'), name = stopped ? t('Play') : t('Pause');
      line.setAttribute('aria-valuemax', String(Math.round(len)));
      line.setAttribute('aria-valuenow', String(Math.round(now)));
      line.setAttribute('aria-valuetext', this.navClock(now) + ' / ' + this.navClock(len));
      // stopped, it stays: that is when one looks where one is
      $('visualizer-modal').classList.toggle('vis-nav-held', stopped);
      if (btn.title !== name) {
        btn.title = name;
        btn.setAttribute('aria-label', name);
        btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + (stopped ? 'M8 5v14l11-7z' : 'M7 5h4v14H7zM13 5h4v14h-4z') + '"/></svg>';
      }
    },

    /* The lyrics panel can be moved: by the grip at its top, or by its edge.  Where it was put is kept on this browser
       as an offset from its own place, held on screen; a double-click on the grip puts it back. */
    lyricsAt: null,
    wireLyricsDrag: function () {
      var wrap = $('vis-lyrics-wrap');
      if (!wrap || wrap.dataset.drag) { return; }
      wrap.dataset.drag = '1';
      var grip = document.createElement('div');
      grip.className = 'vis-lyrics-grip';
      grip.title = t('Drag to move — double-click to put it back');
      wrap.insertBefore(grip, wrap.firstChild);
      var self = this;
      try { this.lyricsAt = JSON.parse(localStorage.getItem('yue2.vis.lyricsAt') || 'null'); } catch (e) { this.lyricsAt = null; }
      var drag = null;
      wrap.addEventListener('pointerdown', function (e) {
        if (e.button !== 0 || (e.target !== grip && e.target !== wrap)) { return; }
        var at = self.lyricsAt || { x: 0, y: 0 };
        drag = { id: e.pointerId, sx: e.clientX, sy: e.clientY, x: at.x, y: at.y };
        try { wrap.setPointerCapture(e.pointerId); } catch (err) { /* moves still arrive while the pointer is over it */ }
        wrap.classList.add('dragging');
        e.preventDefault();
        e.stopPropagation();
      });
      wrap.addEventListener('pointermove', function (e) {
        if (!drag || e.pointerId !== drag.id) { return; }
        self.placeLyrics({ x: drag.x + e.clientX - drag.sx, y: drag.y + e.clientY - drag.sy });
      });
      var end = function (e) {
        if (!drag || e.pointerId !== drag.id) { return; }
        drag = null;
        wrap.classList.remove('dragging');
        try { localStorage.setItem('yue2.vis.lyricsAt', JSON.stringify(self.lyricsAt)); } catch (err) { /* private mode */ }
      };
      wrap.addEventListener('pointerup', end);
      wrap.addEventListener('pointercancel', end);
      wrap.addEventListener('click', function (e) { if (e.target === grip || e.target === wrap) { e.stopPropagation(); } });
      grip.addEventListener('dblclick', function (e) {
        e.stopPropagation();
        self.lyricsAt = null;
        wrap.style.transform = '';
        try { localStorage.removeItem('yue2.vis.lyricsAt'); } catch (err) { /* private mode */ }
      });
      window.addEventListener('resize', function () { if (self.lyricsAt) { self.placeLyrics(self.lyricsAt); } });
    },

    // Moves the panel by an offset, clamped inside the viewport so lyrics never clip off the screen edge
    // (including when moving from a wider monitor to a narrower one).
    placeLyrics: function (at) {
      var wrap = $('vis-lyrics-wrap');
      if (!wrap || wrap.classList.contains('hidden')) { this.lyricsAt = at; return; }
      wrap.style.transform = '';
      var home = wrap.getBoundingClientRect();
      var margin = 16;
      var minX = margin - home.left;
      var maxX = window.innerWidth - margin - home.right;
      var x = minX <= maxX ? clamp(at.x, minX, maxX) : 0;
      var minY = Math.max(margin, 64) - home.top;
      var maxY = window.innerHeight - margin - home.bottom;
      var y = minY <= maxY ? clamp(at.y, minY, maxY) : clamp(at.y, -home.top, window.innerHeight - 60 - home.top);
      this.lyricsAt = { x: Math.round(x), y: Math.round(y) };
      wrap.style.transform = 'translate(' + this.lyricsAt.x + 'px, ' + this.lyricsAt.y + 'px)';
    },

    /* The picture button, top right in every scene: opens the same picture options as full view
       (Make a new picture, Make a new picture with a new prompt, Use the default background).
       While one is being made it pulses and waits; the new picture takes over when it is ready. */
    pictureTimer: null,
    canDrawPicture: function () {
      return Boolean(window.State && (window.State.canDraw !== undefined ? window.State.canDraw : window.State.pictures));
    },
    paintPictureButton: function (art) {
      var btn = $('vis-btn-picture');
      if (!btn) { return; }
      var take = this.currentTake;
      // Wherever a picture can be drawn or a picture is already shown (so default background can still be restored).
      var drawable = this.canDrawPicture();
      var can = Boolean(take && take.id && (drawable || take.art));
      btn.style.display = can ? '' : 'none';
      if (!can) { this.closePictureMenu(); return; }
      var states = window.ART_STATES || {};
      var making = Boolean(art && states[art.state]);
      btn.disabled = false;
      btn.classList.toggle('making', making);
      btn.classList.toggle('active', Boolean($('vis-picture-menu')));
      btn.setAttribute('aria-expanded', $('vis-picture-menu') ? 'true' : 'false');
      btn.title = making ? states[art.state] : (art && art.state === 'failed' ? t('The last try failed: {value} — make a new picture', { value: tr(art.error) || t('no reason given') }) : t('Make a new picture'));
    },

    closePictureMenu: function () {
      var menu = $('vis-picture-menu');
      if (menu) { if (menu.remove) { menu.remove(); } else if (menu.parentNode) { menu.parentNode.removeChild(menu); } }
      var btn = $('vis-btn-picture');
      if (btn) {
        btn.classList.remove('active');
        btn.setAttribute('aria-expanded', 'false');
      }
    },

    positionPictureMenu: function () {
      var menu = $('vis-picture-menu');
      var btn = $('vis-btn-picture');
      if (!menu || !btn) { return; }
      var at = btn.getBoundingClientRect();
      var right = Math.max(12, Math.round(window.innerWidth - at.right));
      menu.style.top = Math.round(at.bottom + 8) + 'px';
      menu.style.right = right + 'px';
    },

    togglePictureMenu: function () {
      if ($('vis-picture-menu')) { this.closePictureMenu(); return; }
      var take = this.currentTake;
      var modal = $('visualizer-modal');
      var btn = $('vis-btn-picture');
      if (!take || !take.id || !modal || !btn) { return; }
      modal.classList.remove('idle');
      var menu = document.createElement('div');
      menu.id = 'vis-picture-menu';
      menu.className = 'vis-picture-menu';
      menu.setAttribute('role', 'menu');
      menu.dataset.takeId = take.id;
      menu.addEventListener('click', function (e) { e.stopPropagation(); });
      modal.appendChild(menu);
      btn.classList.add('active');
      btn.setAttribute('aria-expanded', 'true');
      this.positionPictureMenu();
      this.renderPictureMenu(take.id, this.lastArtInfo && this.lastArtInfo.takeId === take.id ? this.lastArtInfo.art : null);
      this.watchPicture();
    },

    renderPictureMenu: function (takeId, art) {
      var menu = $('vis-picture-menu');
      if (!menu || menu.dataset.takeId !== takeId) { return; }
      var take = this.currentTake && this.currentTake.id === takeId ? this.currentTake : {};
      var states = window.ART_STATES || {};
      var making = Boolean(art && states[art.state]);
      var drawable = this.canDrawPicture();
      var note = '';
      var bad = false;
      if (making) {
        note = states[art.state];
      } else if (art && art.state === 'failed') {
        note = t('The last try failed: {value}', { value: tr(art.error) || t('no reason given') });
        bad = true;
      } else if (art && art.plain) {
        note = t('This take has the default background.');
      } else if (art && !art.has && !take.art) {
        note = t('No picture yet.');
      }

      menu.innerHTML = '';
      if (note) {
        var p = document.createElement('p');
        p.className = 'vis-picture-note' + (bad ? ' bad' : '');
        p.setAttribute('aria-live', 'polite');
        p.textContent = note;
        menu.appendChild(p);
      }

      var self = this;
      var items = [
        { kind: 'make', label: t('Make a new picture'), disabled: making || !drawable },
        { kind: 'make-own', label: t('Make a new picture with a new prompt'), disabled: making || !drawable },
        { kind: 'plain', label: t('Use the default background'), disabled: making || Boolean(art && art.plain) }
      ];
      items.forEach(function (item) {
        var b = document.createElement('button');
        b.type = 'button';
        b.setAttribute('role', 'menuitem');
        b.dataset.pic = item.kind;
        b.textContent = item.label;
        b.disabled = item.disabled;
        b.addEventListener('click', function () { self.pictureMenuAction(takeId, item.kind); });
        menu.appendChild(b);
      });
    },

    pictureMenuAction: function (takeId, kind) {
      var self = this;
      var make = kind === 'make' || kind === 'make-own';
      var run = function (choice) {
        var menu = $('vis-picture-menu');
        if (menu) {
          Array.prototype.forEach.call(menu.querySelectorAll('button'), function (b) { b.disabled = true; });
        }
        var btn = $('vis-btn-picture');
        if (make && btn) { btn.classList.add('making'); }
        var req;
        if (make) {
          req = typeof window.makePictureRequest === 'function'
            ? window.makePictureRequest(takeId, choice)
            : window.api('/api/takes/' + encodeURIComponent(takeId) + '/art', { method: 'POST' });
        } else {
          req = window.api('/api/takes/' + encodeURIComponent(takeId) + '/art', { method: 'DELETE' });
        }
        req.then(function () {
          self.closePictureMenu();
          if (make) {
            if (typeof window.pollState === 'function') { window.pollState(); }
            self.pictureWaiting = true;
            self.watchPicture();
            return;
          }
          self.pictureWaiting = false;
          self.clearArtwork(takeId);
          var done = function () {
            if (typeof window.paintEdPicture === 'function') { window.paintEdPicture(); }
            self.watchPicture();
          };
          if (typeof window.loadTakes === 'function') {
            Promise.resolve(window.loadTakes()).then(done, done);
          } else {
            done();
          }
        }).catch(function (err) {
          if (btn) { btn.classList.remove('making'); }
          if (typeof window.statusLine === 'function') { window.statusLine(err.message, 'bad'); }
          self.watchPicture();
        });
      };

      if (kind === 'make-own') {
        if (typeof window.askPictureStyle !== 'function') { return; }
        this.closePictureMenu();
        window.askPictureStyle(takeId).then(function (choice) {
          if (!choice) { return; }
          run(choice);
        });
        return;
      }
      run(null);
    },

    // Asks the server how the take's picture stands, and keeps asking while one is being made.
    watchPicture: function () {
      clearTimeout(this.pictureTimer);
      var take = this.currentTake;
      if (!take || !take.id || !window.api || !this.isOpen) { this.paintPictureButton(null); return; }
      var self = this, id = take.id;
      window.api('/api/takes/' + encodeURIComponent(id) + '/art').then(function (art) {
        if (!self.currentTake || self.currentTake.id !== id) { return; }
        self.lastArtInfo = { takeId: id, art: art };
        self.paintPictureButton(art);
        self.renderPictureMenu(id, art);
        var states = window.ART_STATES || {};
        if (states[art.state]) {
          self.pictureWaiting = true;
          self.pictureTimer = setTimeout(function () { self.watchPicture(); }, 2000);
        } else if (self.pictureWaiting) {
          // Ready: its address carries the picture's new version, as the take lists give it.  (A single take from
          // the server carries no address, so asking for it found nothing, and only a take the library list held
          // ever showed its new picture: not a playlist's.)
          self.pictureWaiting = false;
          if (art.has && art.v) {
            var url = '/api/takes/' + encodeURIComponent(id) + '/art.png?v=' + art.v;
            self.applyArtwork(url);
            self.carryPicture(id, url);
          }
          if (typeof window.loadTakes === 'function') { window.loadTakes(); }
        }
      }).catch(function () { self.paintPictureButton(null); });
    },

    // A new picture into the playlist's own copies of the take, so its row and the queue show it too.
    carryPicture: function (id, url) {
      var S = window.State;
      if (!S) { return; }
      var lists = [S.playlistQueue || [], (S.activePlaylist && S.activePlaylist.items) || []];
      lists.forEach(function (list) { list.forEach(function (t) { if (t.id === id) { t.art = url; } }); });
      if (S.activeView === 'playlists' && typeof window.paintActivePlaylist === 'function') { window.paintActivePlaylist(); }
    },

    makePicture: function () {
      var take = this.currentTake;
      if (!take || !take.id || !window.api) { return; }
      this.pictureMenuAction(take.id, 'make');
    },

    activeVideoUrl: function () {
      var take = this.currentTake;
      if (!take || !take.id) { return null; }
      if (Object.prototype.hasOwnProperty.call(this.videoCache, take.id)) {
        return this.videoCache[take.id] || null;
      }
      return take.video || null;
    },

    effectiveMode: function () {
      if (this.guestVideo && this.activeVideoUrl()) { return 'video'; }
      if (this.mode === 'video') {
        return this.activeVideoUrl() ? 'video' : (this.lastNonVideoMode || 'yeufonic');
      }
      return this.mode;
    },

    ensureTakeVideo: function (take, force) {
      if (!take || !take.id) { return; }
      var id = take.id;
      if (!force && Object.prototype.hasOwnProperty.call(this.videoCache, id)) { return; }
      var self = this;
      fetch('/api/takes/' + encodeURIComponent(id)).then(function (r) {
        return r.ok ? r.json() : null;
      }).then(function (d) {
        if (!d) { return; }
        var url = d.video || null;
        var prev = self.videoCache[id];
        self.videoCache[id] = url;
        if (self.currentTake && self.currentTake.id === id) {
          self.currentTake.video = url;
          if (self.isOpen && prev !== url) {
            self.updateButtonsState();
            self.updateArtworkDisplay();
            self.updateLyricsDisplay();
            self.syncVideo(true);
          }
        }
      }).catch(function () {});
    },

    stopVideo: function () {
      var v = $('vis-video');
      if (!v) { return; }
      v.classList.add('hidden');
      if (window.VideoList && window.VideoList.giving) { return; }      // being made ready to open on
      window.dropVideo(v);
      delete v.dataset.src;
    },

    syncVideo: function (forceSeek) {
      var v = $('vis-video');
      if (!v) { return; }
      var url = this.activeVideoUrl();
      if (!this.isOpen || this.effectiveMode() !== 'video' || !url) {
        this.stopVideo();
        return;
      }
      v.muted = true;
      v.classList.remove('hidden');
      if (this.frontLayer && this.frontLayer.style.display !== 'none') {
        this.frontLayer.style.display = 'none';
      }
      if (v.dataset.src !== url) {
        v.dataset.src = url;
        v.src = url;
        v.load();
      }
      var audio = $('audio');
      if (!audio) { return; }
      var rate = audio.playbackRate || 1;
      if (Math.abs((v.playbackRate || 1) - rate) > 0.01) {
        try { v.playbackRate = rate; } catch (e) {}
      }
      var target = Math.max(0, Number(audio.currentTime) || 0);
      var dur = isFinite(v.duration) && v.duration > 0 ? v.duration : 0;
      var clamped = dur ? Math.min(target, Math.max(0, dur - 0.04)) : target;
      var now = performance.now();
      var drift = Math.abs((v.currentTime || 0) - clamped);
      if (v.readyState >= 1) {
        if (audio.paused || audio.ended) {
          if (!v.paused) { try { v.pause(); } catch (e) {} }
          if (drift > 0.08 && (forceSeek || now - this.videoLastSyncAt > 180)) {
            this.videoLastSyncAt = now;
            try { v.currentTime = clamped; } catch (e) {}
          }
        } else {
          if ((forceSeek && drift > 0.08) || (drift > 0.25 && now - this.videoLastSyncAt > 450)) {
            this.videoLastSyncAt = now;
            try { v.currentTime = clamped; } catch (e) {}
          }
          if (v.paused && !v.seeking && (!dur || clamped < dur - 0.08)) {
            v.play().catch(function () {});
          }
        }
      }
    },

    setMode: function (mode) {
      if (!mode || (this.mode === mode && !this.guestVideo)) { return; }
      if (mode === 'video' && !this.activeVideoUrl()) { return; }
      this.guestVideo = false;
      this.mode = mode;
      if (mode !== 'video') { this.lastNonVideoMode = mode; }
      this.nonePainted = null;   // another scene has drawn over None's still picture
      this.saveSettings('mode');
      this.updateButtonsState();
      this.updateArtworkDisplay();   // the Artwork, Karaoke and Video scenes draw the stage themselves, so the sleeve steps aside
      this.updateLyricsDisplay();    // Karaoke draws its own full-stage lyrics, so the side sheet steps aside
      this.updateKaraokeMatchButton();
      if (this.effectiveMode() !== 'karaoke') { this.stopGuideVocal(); } else { this.syncGuideVocal(); }
      if (this.effectiveMode() === 'karaoke' && this.currentTake && this.currentTake.id) {
        this.ensureDirectSync(this.currentTake);
        if (!this.hasTimings) {
          this.ensureTakeDetails(this.currentTake, true);
        }
      }
      this.syncVideo(true);
      this.updateSyncAudioButton();
    },

    cycleArtMode: function () {
      var modes = ['sleeve', 'aura', 'off'];
      var idx = modes.indexOf(this.artMode);
      this.artMode = modes[(idx + 1) % modes.length];
      this.saveSettings('art');
      this.updateButtonsState();
      this.updateArtworkDisplay();
    },

    toggleLyrics: function (force) {
      var next = (force !== undefined) ? Boolean(force) : !this.showLyrics;
      if (this.showLyrics === next) { return; }
      this.showLyrics = next;
      this.saveSettings('lyrics');
      this.updateButtonsState();
      this.updateLyricsDisplay();
    },

    updateButtonsState: function () {
      var modal = $('visualizer-modal');
      if (!modal) { return; }
      var hasVid = Boolean(this.activeVideoUrl());
      var eff = this.effectiveMode();
      modal.classList.toggle('vis-nav-on', !WAVE_STRIP[eff]);
      var vidBtn = $('vis-mode-video');
      if (vidBtn) { vidBtn.classList.toggle('hidden', !hasVid); }
      var modeBtns = modal.querySelectorAll('.vis-mode-btn');
      Array.prototype.forEach.call(modeBtns, function (btn) {
        btn.classList.toggle('active', btn.dataset.mode === eff);
      });

      var artBtn = $('vis-btn-art');
      if (artBtn) {
        artBtn.textContent = t('Artwork: {value}', { value: this.artMode === 'sleeve' ? t('Sleeve') : (this.artMode === 'aura' ? t('Aura') : t('Off')) });
        artBtn.classList.toggle('active', this.artMode !== 'off');
        artBtn.style.display = (eff === 'artwork' || eff === 'karaoke' || eff === 'video') ? 'none' : '';
      }

      var lyricsBtn = $('vis-btn-lyrics');
      if (lyricsBtn) {
        lyricsBtn.textContent = t('Lyrics: {value}', { value: this.showLyrics ? t('On') : t('Off') });
        lyricsBtn.classList.toggle('active', this.showLyrics);
        lyricsBtn.style.display = eff === 'karaoke' ? 'none' : '';
      }

      this.updateGuideVocalButton();
      this.updateSyncAudioButton();
    },

    /* ------------------------------------------------------------- Karaoke Guide Vocal (33% prompt) */
    activeGuideVocalUrl: function () {
      if (this.guideVocalOverrideUrl) { return this.guideVocalOverrideUrl; }
      var take = this.currentTake;
      if (take && take.id && take.has_guide_vocal) {
        return '/api/takes/' + encodeURIComponent(take.id) + '/guide-vocal';
      }
      return null;
    },

    setGuideVocalUrl: function (url) {
      var next = url || null;
      if (this.guideVocalOverrideUrl === next) { return; }
      this.guideVocalOverrideUrl = next;
      if (!this.activeGuideVocalUrl()) {
        this.guideVocalOn = false;
        this.stopGuideVocal();
      } else if (this.guideVocalOn) {
        this.syncGuideVocal(true);
      }
      this.updateGuideVocalButton();
    },

    setGuideVocalLevel: function (level, persist, autoEnable) {
      var clamped = Math.max(0, Math.min(1, isFinite(level) ? level : 0.33));
      clamped = Math.round(clamped * 100) / 100;
      this.guideVocalLevel = clamped;
      if (persist) {
        try { localStorage.setItem('yue2.vis.guideLevel', String(clamped)); } catch (e) {}
      }
      if (autoEnable && clamped > 0 && !this.guideVocalOn && this.activeGuideVocalUrl()) {
        if (!this.guideVocalOverrideUrl && this.currentTake && this.currentTake.guide_vocal_ready === false) {
          if (this.guidePreparing !== this.currentTake.id) {
            this.prepareGuideVocal(this.currentTake.id);
          }
        } else {
          this.guideVocalOn = true;
          this.syncGuideVocal(true);
        }
      } else if (this.guideVocalOn && this.guideAudio) {
        var main = $('audio');
        var mainVol = (main && isFinite(main.volume)) ? main.volume : 1;
        this.guideAudio.volume = Math.max(0, Math.min(1, mainVol * clamped));
      }
      this.updateGuideVocalButton();
    },

    ensureGuideVocalButton: function () {
      var btn = $('vis-btn-guide-vocal');
      if (btn) { return btn; }
      var lyricsBtn = $('vis-btn-lyrics');
      if (!lyricsBtn || !lyricsBtn.parentNode || !document) { return null; }

      var wrap = document.createElement('div');
      wrap.id = 'vis-guide-wrap';
      wrap.className = 'vis-guide-wrap';

      btn = document.createElement('button');
      btn.type = 'button';
      btn.id = 'vis-btn-guide-vocal';
      btn.className = 'vis-tool-btn';
      btn.title = t('Play the original vocal as a sing-along cue (hover to adjust level)');
      var self = this;
      btn.addEventListener('click', function () { self.toggleGuideVocal(); });
      wrap.appendChild(btn);

      // Mixing-desk vertical fader popover shown on hover.
      var pop = document.createElement('div');
      pop.id = 'vis-guide-fader-pop';
      pop.className = 'vis-guide-fader-pop';
      pop.setAttribute('role', 'group');
      pop.setAttribute('aria-label', t('Guide vocal level'));

      var desk = document.createElement('div');
      desk.className = 'vis-guide-desk';

      var readout = document.createElement('div');
      readout.id = 'vis-guide-level-val';
      readout.className = 'vis-guide-level-val';
      desk.appendChild(readout);

      var fader = document.createElement('div');
      fader.id = 'vis-guide-fader';
      fader.className = 'vis-guide-fader';
      fader.setAttribute('role', 'slider');
      fader.setAttribute('tabindex', '0');
      fader.setAttribute('aria-label', t('Guide vocal balance'));
      fader.setAttribute('aria-valuemin', '0');
      fader.setAttribute('aria-valuemax', '100');
      fader.title = t('Drag to set guide vocal level (double-click to reset to 33%)');

      var rail = document.createElement('div');
      rail.className = 'vis-guide-rail';

      var ticks = document.createElement('div');
      ticks.className = 'vis-guide-ticks';
      [0, 25, 33, 50, 75, 100].forEach(function (pct) {
        var tick = document.createElement('span');
        tick.className = 'vis-guide-tick' + (pct === 33 ? ' is-default' : (pct % 50 === 0 ? ' is-major' : ''));
        tick.style.bottom = pct + '%';
        ticks.appendChild(tick);
      });
      rail.appendChild(ticks);

      var slot = document.createElement('div');
      slot.className = 'vis-guide-slot';
      var fill = document.createElement('div');
      fill.id = 'vis-guide-fill';
      fill.className = 'vis-guide-fill';
      slot.appendChild(fill);
      rail.appendChild(slot);

      var cap = document.createElement('div');
      cap.id = 'vis-guide-cap';
      cap.className = 'vis-guide-cap';
      rail.appendChild(cap);

      fader.appendChild(rail);

      var levelFromEvent = function (e) {
        var rect = fader.getBoundingClientRect();
        var pad = 10;
        var span = Math.max(1, rect.height - pad * 2);
        var y = e.clientY - rect.top - pad;
        return 1 - Math.max(0, Math.min(1, y / span));
      };
      fader.addEventListener('pointerdown', function (e) {
        if (e.button !== 0) { return; }
        e.preventDefault();
        e.stopPropagation();
        self.guideFaderDragging = true;
        wrap.classList.add('dragging');
        try { fader.setPointerCapture(e.pointerId); } catch (err) {}
        self.setGuideVocalLevel(levelFromEvent(e), false, true);
      });
      fader.addEventListener('pointermove', function (e) {
        if (!self.guideFaderDragging) { return; }
        e.preventDefault();
        self.setGuideVocalLevel(levelFromEvent(e), false, true);
      });
      var finishDrag = function (e) {
        if (!self.guideFaderDragging) { return; }
        self.guideFaderDragging = false;
        wrap.classList.remove('dragging');
        try { fader.releasePointerCapture(e.pointerId); } catch (err) {}
        self.setGuideVocalLevel(self.guideVocalLevel, true, false);
      };
      fader.addEventListener('pointerup', finishDrag);
      fader.addEventListener('pointercancel', finishDrag);
      fader.addEventListener('dblclick', function (e) {
        e.preventDefault();
        e.stopPropagation();
        self.setGuideVocalLevel(0.33, true, false);
      });
      fader.addEventListener('wheel', function (e) {
        e.preventDefault();
        e.stopPropagation();
        var step = e.deltaY < 0 ? 0.05 : -0.05;
        self.setGuideVocalLevel(self.guideVocalLevel + step, true, step > 0);
      }, { passive: false });
      fader.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowUp' || e.key === 'ArrowRight') {
          e.preventDefault();
          self.setGuideVocalLevel(self.guideVocalLevel + 0.05, true, true);
        } else if (e.key === 'ArrowDown' || e.key === 'ArrowLeft') {
          e.preventDefault();
          self.setGuideVocalLevel(self.guideVocalLevel - 0.05, true, false);
        } else if (e.key === 'Home') {
          e.preventDefault();
          self.setGuideVocalLevel(0, true, false);
        } else if (e.key === 'End') {
          e.preventDefault();
          self.setGuideVocalLevel(1, true, true);
        }
      });

      desk.appendChild(fader);

      var foot = document.createElement('div');
      foot.className = 'vis-guide-fader-label';
      foot.textContent = t('Guide');
      desk.appendChild(foot);

      pop.appendChild(desk);
      wrap.appendChild(pop);

      lyricsBtn.parentNode.insertBefore(wrap, lyricsBtn);
      return btn;
    },

    updateGuideVocalButton: function () {
      var url = this.activeGuideVocalUrl();
      var show = Boolean(this.effectiveMode() === 'karaoke' && url);
      var btn = $('vis-btn-guide-vocal') || (show ? this.ensureGuideVocalButton() : null);
      if (!btn) { return; }
      var wrap = $('vis-guide-wrap');
      var takeId = this.currentTake && this.currentTake.id;
      var preparing = Boolean(show && takeId && this.guidePreparing === takeId);
      var active = Boolean(show && (this.guideVocalOn || preparing));
      if (wrap) {
        wrap.style.display = show ? '' : 'none';
        wrap.classList.toggle('guide-on', Boolean(this.guideVocalOn && show));
      } else {
        btn.style.display = show ? '' : 'none';
      }
      if (preparing) {
        btn.textContent = t('Guide vocal: Preparing… {pct}%', { pct: this.guidePrepPct });
      } else {
        btn.textContent = t('Guide vocal: {value}', { value: this.guideVocalOn ? t('On') : t('Off') });
      }
      btn.classList.toggle('active', active);
      btn.classList.toggle('syncing', preparing);
      var pct = Math.round(Math.max(0, Math.min(1, this.guideVocalLevel)) * 100);
      var readout = $('vis-guide-level-val');
      if (readout) { readout.textContent = pct + '%'; }
      var fill = $('vis-guide-fill');
      if (fill) { fill.style.height = pct + '%'; }
      var cap = $('vis-guide-cap');
      if (cap) { cap.style.bottom = 'calc(' + pct + '% - 8px)'; }
      var fader = $('vis-guide-fader');
      if (fader) { fader.setAttribute('aria-valuenow', String(pct)); }
    },

    stopGuidePrepPolling: function () {
      if (this.guidePrepTimer) {
        clearTimeout(this.guidePrepTimer);
        this.guidePrepTimer = null;
      }
    },

    prepareGuideVocal: function (takeId) {
      if (!takeId || typeof fetch !== 'function') { return; }
      var self = this;
      this.guidePreparing = takeId;
      this.guidePrepPct = Math.max(5, this.guidePrepPct || 5);
      this.updateGuideVocalButton();
      this.stopGuidePrepPolling();

      var handleState = function (data) {
        if (!self.currentTake || self.currentTake.id !== takeId) {
          if (self.guidePreparing === takeId) {
            self.guidePreparing = null;
            self.guidePrepPct = 0;
          }
          self.stopGuidePrepPolling();
          return;
        }
        if (data && data.ready) {
          self.stopGuidePrepPolling();
          self.guidePreparing = null;
          self.guidePrepPct = 100;
          self.currentTake.guide_vocal_ready = true;
          delete self.guideSyncCache[takeId];
          self.guideVocalOn = true;
          self.updateGuideVocalButton();
          self.syncGuideVocal(true);
          return;
        }
        if (data && data.running) {
          self.guidePreparing = takeId;
          self.guidePrepPct = Math.max(5, Math.min(99, Math.round((Number(data.progress) || 0.05) * 100)));
          self.updateGuideVocalButton();
          self.guidePrepTimer = setTimeout(function () {
            self.guidePrepTimer = null;
            if (!self.currentTake || self.currentTake.id !== takeId) { return; }
            fetch('/api/takes/' + encodeURIComponent(takeId) + '/guide-vocal/prepare')
              .then(function (r) { return r.ok ? r.json() : null; })
              .then(function (next) {
                if (next) {
                  handleState(next);
                } else {
                  handleState({ running: false, error: (typeof t === 'function' ? t('Could not prepare guide vocal') : 'Could not prepare guide vocal') });
                }
              })
              .catch(function () {
                handleState({ running: false, error: (typeof t === 'function' ? t('Could not prepare guide vocal') : 'Could not prepare guide vocal') });
              });
          }, 1200);
          return;
        }
        self.stopGuidePrepPolling();
        self.guidePreparing = null;
        self.guidePrepPct = 0;
        self.updateGuideVocalButton();
        var msg = (data && data.error) || (typeof t === 'function' ? t('Could not prepare guide vocal') : 'Could not prepare guide vocal');
        if (window && typeof window.statusLine === 'function') {
          window.statusLine(String(msg), 'bad');
        }
      };

      fetch('/api/takes/' + encodeURIComponent(takeId) + '/guide-vocal/prepare', { method: 'POST' })
        .then(function (res) {
          return res.json().catch(function () { return {}; }).then(function (body) { return { ok: res.ok, body: body }; });
        })
        .then(function (out) {
          if (!out.ok) {
            handleState({ running: false, error: (out.body && out.body.detail) || (typeof t === 'function' ? t('Could not prepare guide vocal') : 'Could not prepare guide vocal') });
            return;
          }
          handleState(out.body || {});
        })
        .catch(function () {
          handleState({ running: false, error: (typeof t === 'function' ? t('Could not prepare guide vocal') : 'Could not prepare guide vocal') });
        });
    },

    toggleGuideVocal: function () {
      if (!this.activeGuideVocalUrl()) { return; }
      var take = this.currentTake;
      if (take && take.id && this.guidePreparing === take.id) { return; }
      if (!this.guideVocalOn && !this.guideVocalOverrideUrl && take && take.id && take.guide_vocal_ready === false) {
        this.prepareGuideVocal(take.id);
        return;
      }
      this.guideVocalOn = !this.guideVocalOn;
      if (this.guideVocalOn) {
        this.syncGuideVocal(true);
      } else {
        this.stopGuideVocal();
      }
      this.updateGuideVocalButton();
    },

    wireGuideVocalEvents: function () {
      if (this.guideWired) { return; }
      var audio = $('audio');
      if (!audio) { return; }
      this.guideWired = true;
      var self = this;
      var onHardSync = function () { self.syncGuideVocal(true); };
      var onSoftSync = function () { self.syncGuideVocal(false); };
      audio.addEventListener('play', onHardSync);
      audio.addEventListener('pause', function () { self.stopGuideVocal(); });
      audio.addEventListener('seeking', function () { self.stopGuideVocal(); });
      audio.addEventListener('seeked', onHardSync);
      audio.addEventListener('ratechange', onSoftSync);
      audio.addEventListener('volumechange', onSoftSync);
      audio.addEventListener('ended', function () { self.stopGuideVocal(); });
    },

    stopGuideVocal: function () {
      if (this.guideAudio) {
        try { this.guideAudio.pause(); } catch (e) {}
      }
    },

    ensureGuideVocalSync: function (takeId) {
      if (!takeId || this.guideVocalOverrideUrl || typeof fetch !== 'function') { return; }
      if (Object.prototype.hasOwnProperty.call(this.guideSyncCache, takeId) || this.guideSyncInFlight[takeId]) { return; }
      this.guideSyncInFlight[takeId] = true;
      var self = this;
      fetch('/api/takes/' + encodeURIComponent(takeId) + '/guide-vocal/sync')
        .then(function (res) { return res.ok ? res.json() : { mode: 'exact' }; })
        .then(function (data) {
          self.guideSyncCache[takeId] = data || { mode: 'exact' };
          delete self.guideSyncInFlight[takeId];
          if (self.guideVocalOn && self.currentTake && self.currentTake.id === takeId) {
            self.syncGuideVocal(true);
          }
        })
        .catch(function () {
          self.guideSyncCache[takeId] = { mode: 'exact' };
          delete self.guideSyncInFlight[takeId];
        });
    },

    mapGuideVocalTime: function (takeTime) {
      var take = this.currentTake;
      var sync = (!this.guideVocalOverrideUrl && take && take.id) ? this.guideSyncCache[take.id] : null;
      if (!sync || sync.mode !== 'beats' || !Array.isArray(sync.pairs) || sync.pairs.length < 2) {
        return { time: takeTime, rate: 1, beatMapped: false };
      }
      var pairs = sync.pairs;
      if (takeTime <= pairs[0][0]) {
        return { time: pairs[0][1] + (takeTime - pairs[0][0]), rate: 1, beatMapped: true };
      }
      var last = pairs[pairs.length - 1];
      if (takeTime >= last[0]) {
        return { time: last[1] + (takeTime - last[0]), rate: 1, beatMapped: true };
      }
      // Binary search for the bar segment containing takeTime.
      var lo = 0, hi = pairs.length - 2;
      while (lo <= hi) {
        var mid = (lo + hi) >> 1;
        if (takeTime < pairs[mid][0]) { hi = mid - 1; }
        else if (takeTime > pairs[mid + 1][0]) { lo = mid + 1; }
        else { lo = mid; break; }
      }
      var a = pairs[lo], b = pairs[lo + 1];
      var dt = b[0] - a[0];
      var ds = b[1] - a[1];
      if (dt <= 0.001) { return { time: a[1], rate: 1, beatMapped: true }; }
      var rawRate = ds / dt;
      var rate = Math.max(0.85, Math.min(1.18, isFinite(rawRate) && rawRate > 0 ? rawRate : 1));
      var frac = (takeTime - a[0]) / dt;
      return { time: a[1] + frac * ds, rate: rate, beatMapped: true };
    },

    syncGuideVocal: function (forceSeek) {
      var url = this.activeGuideVocalUrl();
      if (!this.guideVocalOn || !this.isOpen || this.mode !== 'karaoke' || !url) {
        this.stopGuideVocal();
        return;
      }
      var main = $('audio');
      if (!main) { return; }
      if (!this.guideVocalOverrideUrl && this.currentTake && this.currentTake.id) {
        this.ensureGuideVocalSync(this.currentTake.id);
      }
      this.wireGuideVocalEvents();
      if (!this.guideAudio) {
        this.guideAudio = new Audio();
        this.guideAudio.preload = 'auto';
        try {
          this.guideAudio.preservesPitch = true;
          this.guideAudio.mozPreservesPitch = true;
          this.guideAudio.webkitPreservesPitch = true;
        } catch (e) {}
        var selfRef = this;
        this.guideAudio.addEventListener('loadedmetadata', function () {
          if (selfRef.guideVocalOn) { selfRef.syncGuideVocal(true); }
        });
      }
      var g = this.guideAudio;
      if (this.guideAudioSrc !== url) {
        this.guideAudioSrc = url;
        g.src = url;
        forceSeek = true;
      }
      var mainVol = isFinite(main.volume) ? main.volume : 1;
      g.muted = Boolean(main.muted);
      g.volume = Math.max(0, Math.min(1, mainVol * this.guideVocalLevel));
      var rawNow = isFinite(main.currentTime) ? main.currentTime : 0;
      var mapped = this.mapGuideVocalTime(rawNow);
      var mainRate = (isFinite(main.playbackRate) && main.playbackRate > 0) ? main.playbackRate : 1;
      var baseRate = Math.max(0.5, Math.min(2.0, mainRate * mapped.rate));
      var target = mapped.time;
      var outOfBounds = target < 0 || (isFinite(g.duration) && g.duration > 0 && target >= g.duration - 0.05);
      if (outOfBounds) {
        if (!g.paused) { g.pause(); }
        return;
      }
      var nowMs = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      var err = target - (g.currentTime || 0);
      if (forceSeek) {
        if (g.readyState >= 1 && (!g.seeking || Math.abs(err) > 0.25)) {
          try {
            g.currentTime = target;
            this.guideLastSeekAt = nowMs;
          } catch (e) {}
        }
        if (Math.abs((g.playbackRate || 1) - baseRate) > 0.005) {
          g.playbackRate = baseRate;
          this.guideLastRateAt = nowMs;
        }
      } else if (!g.seeking && g.readyState >= 1) {
        if (Math.abs(err) > 0.35 && (nowMs - this.guideLastSeekAt) > 1500) {
          try {
            g.currentTime = target;
            this.guideLastSeekAt = nowMs;
          } catch (e) {}
        } else if ((nowMs - this.guideLastRateAt) > 180) {
          var nudge = Math.abs(err) > 0.025 ? Math.max(-0.06, Math.min(0.06, err * 0.35)) : 0;
          var desiredRate = Math.max(0.5, Math.min(2.0, baseRate * (1 + nudge)));
          if (Math.abs((g.playbackRate || 1) - desiredRate) > 0.008) {
            g.playbackRate = desiredRate;
            this.guideLastRateAt = nowMs;
          }
        }
      }
      if (main.paused || main.ended || main.seeking) {
        if (!g.paused) { g.pause(); }
      } else if (g.paused && !g.seeking) {
        g.play().catch(function () {});
      }
    },

    /* ------------------------------------------------------------- Take Metadata & Synced Lyrics */
    setTake: function (take) {
      var prevId = this.currentTake && this.currentTake.id;
      var prevLyrics = this.currentTake ? this.currentTake.lyrics : undefined;
      var isSame = this.currentTake && take && this.currentTake.id === take.id &&
                   this.currentTake.lyrics === take.lyrics &&
                   this.currentTake.abc === take.abc &&
                   this.currentTake.duration === take.duration &&
                   this.currentTake.art === take.art &&
                   this.currentTake.video === take.video &&
                   Boolean(this.currentTake.has_guide_vocal) === Boolean(take.has_guide_vocal) &&
                   Boolean(this.currentTake.guide_vocal_ready) === Boolean(take.guide_vocal_ready);
      this.currentTake = take || null;
      if (isSame) { return; }
      if (prevId && this.currentTake && prevId === this.currentTake.id && prevLyrics !== this.currentTake.lyrics) {
        delete this.syncCache[prevId];
      }
      if (prevId !== (this.currentTake && this.currentTake.id)) {
        this.closePictureMenu();
        this.guideVocalOn = false;
        this.guidePreparing = null;
        this.guidePrepPct = 0;
        this.stopGuideVocal();
        this.stopGuidePrepPolling();
        this.stopSyncPolling();
      }

      if (this.currentTake && this.currentTake.id && !this.currentTake.art) {
        this.startArtPolling();
      } else {
        this.stopArtPolling();
      }

      this.lyricsRenderedForTake = null;
      this.parseLyrics();
      if (this.currentTake && this.currentTake.id) {
        this.ensureDirectSync(this.currentTake);
        if (!this.currentTake.abc || !this.hasTimings) {
          this.ensureTakeDetails(this.currentTake, !this.currentTake.abc);
        } else if (!this.hasLrcTimings && this.parsedAbcModel) {
          this.ensureTakeBeats(this.currentTake);
        }
      }
      if (this.isOpen) {
        this.ensureTakeVideo(this.currentTake, prevId !== (this.currentTake && this.currentTake.id));
        this.updateTakeInfo();
        this.updateButtonsState();
        this.updateKaraokeMatchButton();
        this.updateGuideVocalButton();
        this.updateSyncAudioButton();
        this.syncVideo(true);
      }
    },

    onScoreSaved: function (takeId, abcVal) {
      if (!takeId) { return; }
      delete this.abcFetched[takeId];
      if (!this.currentTake || this.currentTake.id !== takeId) { return; }
      this.currentTake.abc = abcVal || '';
      if (this.currentTake.abc) { this.abcFetched[takeId] = true; }
      this.lyricsRenderedForTake = null;
      this.parseLyrics();
      if (!this.hasLrcTimings && this.parsedAbcModel) {
        this.ensureTakeBeats(this.currentTake);
      }
      if (this.isOpen) {
        this.updateLyricsDisplay();
        this.updateKaraokeMatchButton();
      }
    },

    ensureKaraokeMatchButton: function () {
      var btn = $('vis-karaoke-match-btn');
      if (btn) { return btn; }
      var modal = $('visualizer-modal');
      if (!modal || !document) { return null; }
      btn = document.createElement('button');
      btn.type = 'button';
      btn.id = 'vis-karaoke-match-btn';
      btn.className = 'vis-karaoke-match-btn hidden';
      btn.textContent = trText('Match lyrics');
      var self = this;
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        self.matchCurrentTakeLyrics();
      });
      modal.appendChild(btn);
      return btn;
    },

    updateKaraokeMatchButton: function () {
      var btn = $('vis-karaoke-match-btn') || (this.isOpen && this.effectiveMode() === 'karaoke' ? this.ensureKaraokeMatchButton() : null);
      if (!btn) { return; }
      var take = this.currentTake;
      var canMatch = Boolean(
        this.isOpen &&
        this.effectiveMode() === 'karaoke' &&
        !this.hasTimings &&
        take && take.id &&
        take.lyrics && String(take.lyrics).trim() &&
        take.abc && String(take.abc).trim() &&
        window && window.PianoRoll && typeof window.PianoRoll.matchAbcHeadless === 'function'
      );
      btn.classList.toggle('hidden', !canMatch);
      if (canMatch && !this.matchingLyrics) {
        btn.disabled = false;
        btn.textContent = trText('Match lyrics');
      }
    },

    matchCurrentTakeLyrics: async function () {
      var take = this.currentTake;
      if (!take || !take.id || !take.abc || !take.lyrics || this.matchingLyrics) { return; }
      if (!window || !window.PianoRoll || typeof window.PianoRoll.matchAbcHeadless !== 'function') { return; }
      var btn = this.ensureKaraokeMatchButton();
      this.matchingLyrics = true;
      if (btn) {
        btn.disabled = true;
        btn.textContent = trText('Matching lyrics…');
      }
      try {
        var heard = null;
        if (take.source_id && typeof fetch === 'function') {
          try {
            var hRes = await fetch('/api/sources/' + encodeURIComponent(take.source_id) + '/heard-words');
            if (hRes.ok) { heard = await hRes.json(); }
          } catch (e) { /* fall back to melody */ }
        }
        var updatedAbc = window.PianoRoll.matchAbcHeadless(take.abc, take.lyrics, heard);
        if (!updatedAbc) {
          if (btn) {
            btn.disabled = false;
            btn.textContent = trText('No vocal notes in score');
          }
          return;
        }
        if (typeof window.api === 'function') {
          await window.api('/api/takes/' + encodeURIComponent(take.id) + '/score', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ abc: updatedAbc })
          });
        }
        this.onScoreSaved(take.id, updatedAbc);
        if (typeof window.loadTakes === 'function') { window.loadTakes(); }
        if (window.toast) { window.toast(trText('Lyrics matched to score')); }
      } catch (err) {
        if (btn) {
          btn.disabled = false;
          btn.textContent = trText('Match lyrics');
        }
        if (window.statusLine) {
          window.statusLine((err && err.message) || trText('Could not match lyrics'), 'bad');
        }
      } finally {
        this.matchingLyrics = false;
        this.updateKaraokeMatchButton();
      }
    },

    ensureTakeDetails: function (take, force) {
      if (!take || !take.id || typeof fetch !== 'function') { return; }
      var takeId = take.id;
      if (this.abcInFlight[takeId]) { return; }
      if (!force && this.abcFetched[takeId]) { return; }
      this.abcInFlight[takeId] = true;
      var self = this;
      fetch('/api/takes/' + encodeURIComponent(takeId))
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (full) {
          delete self.abcInFlight[takeId];
          if (!full) { return; }
          // Only cache once a real ABC score exists; a song still planning returns empty abc.
          if (full.abc) { self.abcFetched[takeId] = true; }
          if (!self.currentTake || self.currentTake.id !== takeId) { return; }
          var changed = false;
          if (full.abc && full.abc !== self.currentTake.abc) { self.currentTake.abc = full.abc; changed = true; }
          if (full.lyrics && full.lyrics !== self.currentTake.lyrics) { self.currentTake.lyrics = full.lyrics; changed = true; }
          if (full.duration && !self.currentTake.duration) { self.currentTake.duration = full.duration; changed = true; }
          if (typeof full.has_guide_vocal === 'boolean') {
            self.currentTake.has_guide_vocal = full.has_guide_vocal;
          }
          if (typeof full.guide_vocal_ready === 'boolean') {
            self.currentTake.guide_vocal_ready = full.guide_vocal_ready;
          }
          if (changed || (!self.hasTimings && self.currentTake.abc)) {
            self.lyricsRenderedForTake = null;
            self.parseLyrics();
            if (!self.hasLrcTimings && self.parsedAbcModel) {
              self.ensureTakeBeats(self.currentTake);
            }
            if (self.isOpen) {
              self.updateLyricsDisplay();
              self.updateKaraokeMatchButton();
              self.updateGuideVocalButton();
            }
          } else if (self.isOpen) {
            self.updateKaraokeMatchButton();
            self.updateGuideVocalButton();
          }
        })
        .catch(function () {
          delete self.abcInFlight[takeId];
        });
    },

    getCachedBeats: function (takeId) {
      if (!takeId) { return null; }
      if (Object.prototype.hasOwnProperty.call(this.beatsCache, takeId)) {
        return this.beatsCache[takeId];
      }
      if (window && window.ROLL_ALONG_BEATS && window.ROLL_ALONG_BEATS['take:' + takeId]) {
        return window.ROLL_ALONG_BEATS['take:' + takeId];
      }
      return undefined;
    },

    ensureTakeBeats: function (take) {
      if (!take || !take.id || typeof fetch !== 'function') { return; }
      var takeId = take.id;
      var cached = this.getCachedBeats(takeId);
      if (cached !== undefined) {
        if (cached) { this.remapAbcLyrics(cached); }
        return;
      }
      if (this.beatsInFlight[takeId]) { return; }
      this.beatsInFlight[takeId] = true;
      var self = this;
      fetch('/api/takes/' + encodeURIComponent(takeId) + '/beats')
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (data) {
          var found = data && data.beats && data.beats.length > 1
            ? {
                beats: data.beats,
                downbeats: data.downbeats || [],
                anchor: typeof data.anchor === 'number' ? data.anchor : undefined,
                anchors: Array.isArray(data.anchors) && data.anchors.length ? data.anchors : undefined
              }
            : null;
          self.beatsCache[takeId] = found;
          if (found && self.currentTake && self.currentTake.id === takeId && self.parsedAbcModel && !self.hasLrcTimings) {
            self.remapAbcLyrics(found);
          }
        })
        .catch(function () {
          self.beatsCache[takeId] = null;
        })
        .finally(function () {
          delete self.beatsInFlight[takeId];
        });
    },

    remapAbcLyrics: function (timing) {
      if (this.hasDirectSync) { return; }
      if (!this.parsedAbcModel || !this.lyricsLines || !this.lyricsLines.length) { return; }
      var map = buildScoreTimeMap(this.parsedAbcModel, timing, true);
      if (!map) { return; }
      applyTimeMapToLines(this.lyricsLines, map);
      this.activeLineIdx = -1;
      var audio = $('audio');
      if (this.isOpen && audio && isFinite(audio.currentTime)) {
        this.updateLyrics(audio.currentTime);
      }
    },

    /* ------------------------------------------------------------- Direct Waveform Lyric Sync (MMS_FA) */
    applyDirectSync: function (syncLines) {
      if (!Array.isArray(syncLines) || !syncLines.length) { return false; }
      var outLines = [];
      var lineIdx = 0;
      var lastSec = '';
      var lastSecEntry = null;

      for (var i = 0; i < syncLines.length; i++) {
        var row = syncLines[i];
        if (!row) { continue; }
        var start = Number(row.start);
        if (!isFinite(start)) { continue; }
        var end = Number(row.end);
        if (!isFinite(end) || end < start + 0.25) { end = start + 0.35; }
        var sec = row.section ? String(row.section).trim() : '';
        var text = String(row.text || '').trim();
        if (!text) { continue; }

        if (sec && sec !== lastSec) {
          lastSecEntry = {
            id: lineIdx++,
            text: sec,
            isSection: true,
            isCue: false,
            section: sec,
            startTime: start,
            endTime: end
          };
          outLines.push(lastSecEntry);
          lastSec = sec;
        } else if (lastSecEntry && sec === lastSec) {
          lastSecEntry.endTime = Math.max(lastSecEntry.endTime, end);
        }

        outLines.push({
          id: lineIdx++,
          text: text,
          isSection: false,
          isCue: /^\(.*\)$/.test(text),
          section: sec,
          startTime: start,
          endTime: end,
          words: Array.isArray(row.words) ? row.words : []
        });
      }

      // Compute activeUntil for side lyrics panel highlighting
      var singIdx = [];
      for (var j = 0; j < outLines.length; j++) {
        if (!outLines[j].isSection) { singIdx.push(j); }
      }
      if (!singIdx.length) { return false; }
      for (var s = 0; s < singIdx.length; s++) {
        var cur = outLines[singIdx[s]];
        var nxt = s + 1 < singIdx.length ? outLines[singIdx[s + 1]] : null;
        if (nxt) {
          cur.activeUntil = Math.max(cur.endTime + 0.12, Math.min(cur.endTime + 1.5, nxt.startTime - 0.05));
        } else {
          cur.activeUntil = cur.endTime + 1.8;
        }
      }

      this.lyricsLines = outLines;
      this.activeLineIdx = -1;
      this.hasTimings = true;
      this.hasDirectSync = true;
      this.hasLrcTimings = true;
      this.parsedAbcModel = null;
      this.lyricsRenderedForTake = null;
      return true;
    },

    stopSyncPolling: function () {
      if (this.syncPollTimer) {
        clearTimeout(this.syncPollTimer);
        this.syncPollTimer = null;
      }
    },

    scheduleSyncPoll: function (takeId) {
      this.stopSyncPolling();
      var self = this;
      this.syncPollTimer = setTimeout(function () {
        self.syncPollTimer = null;
        if (!self.currentTake || self.currentTake.id !== takeId) { return; }
        self.ensureDirectSync(self.currentTake, true);
      }, 1200);
    },

    ensureDirectSync: function (take, forceFetch) {
      if (!take || !take.id || typeof fetch !== 'function') { return; }
      var takeId = take.id;
      if (!forceFetch && Object.prototype.hasOwnProperty.call(this.syncCache, takeId)) {
        var cached = this.syncCache[takeId];
        if (cached && cached.running) {
          this.scheduleSyncPoll(takeId);
        }
        // A take asked about before it had audio could not be synced then: ask again rather than keep that answer.
        if (cached && (cached.running || cached.has || cached.can_sync)) { return; }
      }
      if (this.syncInFlight[takeId]) { return; }
      this.syncInFlight[takeId] = true;
      var self = this;
      fetch('/api/takes/' + encodeURIComponent(takeId) + '/sync-lyrics')
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (data) {
          delete self.syncInFlight[takeId];
          if (!data) { return; }
          self.syncCache[takeId] = data;
          if (window && typeof window.onTakeSyncUpdated === 'function') {
            window.onTakeSyncUpdated(takeId, data);
          }
          if (!self.currentTake || self.currentTake.id !== takeId) { return; }
          if (typeof data.has_guide_vocal === 'boolean') {
            self.currentTake.has_guide_vocal = data.has_guide_vocal;
          }
          if (typeof data.guide_vocal_ready === 'boolean') {
            self.currentTake.guide_vocal_ready = data.guide_vocal_ready;
            if (self.isOpen) { self.updateGuideVocalButton(); }
          }

          if (data.has && Array.isArray(data.lines) && data.lines.length) {
            self.stopSyncPolling();
            self.applyDirectSync(data.lines);
            if (self.syncUserStarted === takeId) {
              self.syncUserStarted = null;
              delete self.guideSyncCache[takeId];
              if (self.guideVocalOn) { self.syncGuideVocal(true); }
              if (window && typeof window.toast === 'function') {
                window.toast(trText('Lyrics synced to audio'));
              }
              if (window && typeof window.pollState === 'function') { window.pollState(); }
            }
            if (self.isOpen) {
              self.updateLyricsDisplay();
              self.updateKaraokeMatchButton();
              self.updateSyncAudioButton();
              var audio = $('audio');
              if (audio && isFinite(audio.currentTime)) {
                self.updateLyrics(audio.currentTime);
              }
            }
          } else if (data.running) {
            self.updateSyncAudioButton();
            self.scheduleSyncPoll(takeId);
          } else {
            self.stopSyncPolling();
            if (data.error && self.syncUserStarted === takeId) {
              self.syncUserStarted = null;
              if (window && typeof window.statusLine === 'function') {
                window.statusLine(String(data.error), 'bad');
              }
            }
            self.updateSyncAudioButton();
          }
        })
        .catch(function () {
          delete self.syncInFlight[takeId];
        });
    },

    ensureSyncAudioButton: function () {
      var btn = $('vis-btn-sync-audio');
      if (btn) { return btn; }
      var anchor = $('vis-guide-wrap') || $('vis-btn-lyrics');
      if (!anchor || !anchor.parentNode || !document) { return null; }
      btn = document.createElement('button');
      btn.type = 'button';
      btn.id = 'vis-btn-sync-audio';
      btn.className = 'vis-tool-btn';
      var self = this;
      btn.addEventListener('click', function () { self.onSyncAudioClick(); });
      anchor.parentNode.insertBefore(btn, anchor);
      return btn;
    },

    updateSyncAudioButton: function () {
      var take = this.currentTake;
      var info = (take && take.id) ? this.syncCache[take.id] : null;
      var show = Boolean(this.effectiveMode() === 'karaoke' && take && take.id && info && (info.can_sync || info.has || info.running));
      var btn = $('vis-btn-sync-audio') || (show ? this.ensureSyncAudioButton() : null);
      if (!btn) { return; }
      btn.style.display = show ? '' : 'none';
      if (!show) { return; }

      if (info.running) {
        var pct = Math.max(0, Math.min(99, Math.round((Number(info.progress) || 0) * 100)));
        btn.textContent = trText('Syncing… {pct}%', { pct: pct });
        btn.classList.add('active');
        btn.title = trText('Click to cancel lyric sync');
      } else if (info.has) {
        btn.textContent = trText('Audio synced');
        btn.classList.add('active');
        btn.title = trText('Lyrics are aligned directly to the vocal waveform (click to re-sync)');
      } else {
        btn.textContent = trText('Sync to audio');
        btn.classList.remove('active');
        btn.title = trText('Align lyrics directly to the vocal waveform for accurate karaoke timing');
      }
    },

    onSyncAudioClick: function (downloadOk) {
      var take = this.currentTake;
      if (!take || !take.id || typeof fetch !== 'function') { return; }
      var takeId = take.id;
      var info = this.syncCache[takeId] || {};
      var self = this;

      if (info.running) {
        fetch('/api/takes/' + encodeURIComponent(takeId) + '/sync-lyrics/cancel', { method: 'POST' })
          .then(function () {
            self.syncUserStarted = null;
            self.stopSyncPolling();
            self.ensureDirectSync(take, true);
            if (window && typeof window.pollState === 'function') { window.pollState(); }
          })
          .catch(function () {});
        return;
      }

      var askDownload = function (sizeLabel) {
        if (window && typeof window.confirmLyricSyncDownload === 'function') {
          return window.confirmLyricSyncDownload(sizeLabel);
        }
        var sz = sizeLabel || '1.2 GB';
        return Promise.resolve(window.confirm('Download lyric sync model (' + sz + ')?'));
      };

      if (!downloadOk && info.model_ready === false) {
        askDownload(info.model_size).then(function (ok) {
          if (ok) { self.onSyncAudioClick(true); }
        });
        return;
      }

      var force = info.has ? 1 : 0;
      var qs = [];
      if (force) { qs.push('force=1'); }
      if (downloadOk) { qs.push('download_ok=1'); }
      this.syncUserStarted = takeId;
      this.syncCache[takeId] = Object.assign({}, info, {
        running: true,
        progress: 0.02,
        stage: downloadOk ? 'Downloading lyric sync model' : 'Starting alignment',
      });
      this.updateSyncAudioButton();

      fetch('/api/takes/' + encodeURIComponent(takeId) + '/sync-lyrics' + (qs.length ? '?' + qs.join('&') : ''), { method: 'POST' })
        .then(function (res) {
          return res.json().then(function (body) { return { ok: res.ok, status: res.status, body: body }; });
        })
        .then(function (out) {
          if (out.status === 409 && out.body && out.body.needs_download && !downloadOk) {
            self.syncUserStarted = null;
            self.syncCache[takeId] = Object.assign({}, info, {
              running: false,
              model_ready: false,
              model_size: out.body.size_label || '1.2 GB',
            });
            self.updateSyncAudioButton();
            askDownload(out.body.size_label).then(function (ok) {
              if (ok) { self.onSyncAudioClick(true); }
            });
            return;
          }
          if (!out.ok) {
            var msg = (out.body && out.body.detail) || trText('Could not sync lyrics to audio');
            self.syncUserStarted = null;
            self.syncCache[takeId] = Object.assign({}, info, { running: false });
            self.updateSyncAudioButton();
            if (window && typeof window.statusLine === 'function') {
              window.statusLine(msg, 'bad');
            }
            return;
          }
          var data = out.body || {};
          self.syncCache[takeId] = Object.assign({ can_sync: true }, data);
          if (window && typeof window.onTakeSyncUpdated === 'function') {
            window.onTakeSyncUpdated(takeId, self.syncCache[takeId]);
          }
          if (!self.currentTake || self.currentTake.id !== takeId) { return; }
          if (typeof data.has_guide_vocal === 'boolean') {
            self.currentTake.has_guide_vocal = data.has_guide_vocal;
          }
          if (typeof data.guide_vocal_ready === 'boolean') {
            self.currentTake.guide_vocal_ready = data.guide_vocal_ready;
            if (self.isOpen) { self.updateGuideVocalButton(); }
          }
          if (data.has && Array.isArray(data.lines) && data.lines.length) {
            self.syncUserStarted = null;
            self.applyDirectSync(data.lines);
            self.updateLyricsDisplay();
            self.updateKaraokeMatchButton();
            self.updateSyncAudioButton();
            if (window && typeof window.toast === 'function') {
              window.toast(trText('Lyrics synced to audio'));
            }
          } else if (data.running) {
            self.updateSyncAudioButton();
            self.scheduleSyncPoll(takeId);
            if (window && typeof window.pollState === 'function') { window.pollState(); }
          }
        })
        .catch(function (err) {
          self.syncUserStarted = null;
          self.syncCache[takeId] = Object.assign({}, info, { running: false });
          self.updateSyncAudioButton();
          if (window && typeof window.statusLine === 'function') {
            window.statusLine((err && err.message) || trText('Could not sync lyrics to audio'), 'bad');
          }
        });
    },

    startArtPolling: function () {
      this.stopArtPolling();
      if (!this.currentTake || !this.currentTake.id || this.currentTake.art) { return; }
      var self = this;
      var takeId = this.currentTake.id;

      var check = function () {
        if (!self.currentTake || self.currentTake.id !== takeId) {
          self.stopArtPolling();
          return;
        }
        if (self.currentTake.art) {
          self.stopArtPolling();
          return;
        }

        // 1. Check if main app state already discovered artwork for this take
        if (typeof window.takeById === 'function') {
          var local = window.takeById(takeId);
          if (local && local.art) {
            self.applyArtwork(local.art);
            return;
          }
        }

        // 2. Poll server for take artwork status
        fetch('/api/takes/' + encodeURIComponent(takeId) + '/art')
          .then(function (res) { return res.ok ? res.json() : null; })
          .then(function (data) {
            if (!data || !self.currentTake || self.currentTake.id !== takeId) { return; }
            if (data.has) {
              var v = data.v || Date.now();
              var artUrl = '/api/takes/' + encodeURIComponent(takeId) + '/art.png?v=' + v;
              self.applyArtwork(artUrl);
            } else if (data.plain || data.state === 'failed') {
              self.stopArtPolling();
            }
          })
          .catch(function () {});
      };

      this.artPollTimer = setInterval(check, 2500);
      setTimeout(check, 1000);
    },

    stopArtPolling: function () {
      if (this.artPollTimer) {
        clearInterval(this.artPollTimer);
        this.artPollTimer = null;
      }
    },

    applyArtwork: function (artUrl) {
      if (!this.currentTake || !artUrl) { return; }
      this.currentTake.art = artUrl;
      this.stopArtPolling();

      if (typeof window.takeById === 'function') {
        var local = window.takeById(this.currentTake.id);
        if (local) { local.art = artUrl; }
      }

      this.updateArtworkDisplay();

      if (typeof window.paintNpCover === 'function') {
        window.paintNpCover(this.currentTake);
      }
      if (typeof window.updateMediaSession === 'function') {
        window.updateMediaSession(this.currentTake);
      }
      if (typeof window.paintTakes === 'function') {
        window.paintTakes();
      }
    },

    clearArtwork: function (takeId) {
      if (!this.currentTake) { return; }
      if (takeId && this.currentTake.id !== takeId) { return; }
      var id = this.currentTake.id;
      this.currentTake.art = null;
      this.artScene = null;
      this.nonePainted = null;
      this.stopArtPolling();
      if (this.frontLayer) {
        this.frontLayer.style.display = 'none';
        this.frontLayer.drawnImg = null;
      }

      if (typeof window.takeById === 'function') {
        var local = window.takeById(id);
        if (local) { local.art = null; }
      }
      this.carryPicture(id, null);
      this.updateArtworkDisplay();

      if (typeof window.paintNpCover === 'function') {
        window.paintNpCover(this.currentTake);
      }
      if (typeof window.updateMediaSession === 'function') {
        window.updateMediaSession(this.currentTake);
      }
      if (typeof window.paintTakes === 'function') {
        window.paintTakes();
      }
    },

    updateTakeInfo: function () {
      var take = this.currentTake;
      var titleEl = $('vis-title');
      var metaEl = $('vis-meta');
      if (titleEl) {
        titleEl.textContent = take ? (take.title || t('Untitled Take')) : t('Nothing playing');
      }
      if (metaEl) {
        metaEl.textContent = take && take.style ? take.style : '';
      }
      if (take && take.id && !take.art && !this.artPollTimer) {
        this.startArtPolling();
      }
      this.watchPicture();
      this.updateArtworkDisplay();
      this.updateLyricsDisplay();
    },

    updateArtworkDisplay: function () {
      var wrap = $('vis-art-wrap');
      var img = $('vis-cover-img');
      var record = $('vis-vinyl-record');
      var aura = $('vis-art-aura');
      if (!wrap) { return; }

      var take = this.currentTake;
      var artUrl = take && take.art ? take.art : null;

      var eff = this.effectiveMode();
      if (!artUrl || this.artMode === 'off' || eff === 'artwork' || eff === 'none' || eff === 'karaoke' || eff === 'video') {
        wrap.classList.add('hidden');
        if (aura) {
          aura.classList.add('hidden');
          if (!artUrl) { aura.dataset.src = ''; aura.style.backgroundImage = ''; }
        }
        if (!artUrl && img) { img.removeAttribute('src'); }
        return;
      }

      wrap.classList.remove('hidden');
      wrap.classList.toggle('mode-sleeve', this.artMode === 'sleeve');
      wrap.classList.toggle('mode-aura', this.artMode === 'aura');

      if (img && img.getAttribute('src') !== artUrl) {
        img.src = artUrl;
      }
      if (aura) {
        aura.classList.toggle('hidden', this.artMode !== 'aura');
        if (aura.dataset.src !== artUrl) {
          aura.dataset.src = artUrl;
          aura.style.filter = '';
          aura.style.backgroundImage = 'url("' + artUrl.replace(/"/g, '') + '")';
          this.blurAura(aura, artUrl);
        }
      }
    },

    /* Aura's glow is the picture blurred over the whole screen.  Blurred by the page (CSS) it is blurred again on
       every frame it changes, at the screen's full density; so it is blurred once here, small (a blur needs no detail),
       and each frame moves only its size and opacity, which cost nothing.  Where a canvas cannot filter, the CSS blur
       stays. */
    blurAura: function (aura, artUrl) {
      var probe = document.createElement('canvas').getContext('2d');
      if (!probe || typeof probe.filter !== 'string') { return; }
      var img = new Image();
      img.onload = function () {
        if (aura.dataset.src !== artUrl) { return; }   // another picture since
        try {
          var size = 256;
          var c = document.createElement('canvas');
          c.width = c.height = size;
          var g = c.getContext('2d');
          // Close to the CSS it replaces: blur(75px) on a picture stretched to about ten times this size,
          // saturated and dimmed; drawn a little larger than the canvas so the blur does not fade at the edges.
          g.filter = 'blur(11px) saturate(1.7) brightness(0.75)';
          g.drawImage(img, -size * 0.1, -size * 0.1, size * 1.2, size * 1.2);
          aura.style.backgroundImage = 'url("' + c.toDataURL('image/jpeg', 0.92) + '")';
          aura.style.filter = 'none';
        } catch (err) { /* a picture the canvas may not read keeps the CSS blur */ }
      };
      img.src = artUrl;
    },

    parseLyrics: function () {
      this.lyricsLines = [];
      this.activeLineIdx = -1;
      this.hasTimings = false;
      this.hasLrcTimings = false;
      this.hasDirectSync = false;
      this.parsedAbcModel = null;
      var take = this.currentTake;
      var cachedSync = (take && take.id && this.syncCache) ? this.syncCache[take.id] : null;
      if (cachedSync && cachedSync.has && Array.isArray(cachedSync.lines) && cachedSync.lines.length) {
        if (this.applyDirectSync(cachedSync.lines)) { return; }
      }
      if (!take || (!take.lyrics && !take.abc)) { return; }

      var raw = take.lyrics ? String(take.lyrics).split(/\r?\n/) : [];
      var lrcRegex = /^\[(\d{1,2}):(\d{2}(?:\.\d+)?)\](.*)$/;
      var outLines = [];
      var lineIdx = 0;
      var foundTimed = false;

      // Check if explicit LRC timestamps exist
      for (var i = 0; i < raw.length; i++) {
        var trimmed = raw[i].trim();
        if (trimmed && lrcRegex.test(trimmed)) {
          foundTimed = true;
          break;
        }
      }

      if (foundTimed) {
        // Explicitly timed lyrics (LRC)
        var currentSec = '';
        for (var j = 0; j < raw.length; j++) {
          var line = raw[j].trim();
          if (!line || line.charAt(0) === '%') { continue; }
          var match = line.match(lrcRegex);
          if (match) {
            var timeSec = parseInt(match[1], 10) * 60 + parseFloat(match[2]);
            var text = match[3].trim();
            var secMatch = text.match(/^\[(.*)\]$/);
            var isSec = Boolean(secMatch);
            if (isSec) { currentSec = secMatch[1].trim(); }
            if (!text) { continue; }
            outLines.push({
              id: lineIdx++,
              text: isSec ? secMatch[1].trim() : text,
              isSection: isSec,
              isCue: !isSec && /^\(.*\)$/.test(text),
              section: isSec ? secMatch[1].trim() : currentSec,
              startTime: timeSec,
              endTime: timeSec + 4.0
            });
          }
        }
        for (var k = 0; k < outLines.length; k++) {
          if (outLines[k + 1]) {
            outLines[k].endTime = Math.max(outLines[k].startTime + 0.35, outLines[k + 1].startTime);
          }
        }
        this.hasTimings = outLines.length > 0;
        this.hasLrcTimings = this.hasTimings;
        this.lyricsLines = outLines;
        return;
      }

      // Derive timed lines from the take's ABC score (w: syllables aligned to V: Vocal notes)
      if (take.abc) {
        var cachedBeats = this.getCachedBeats(take.id);
        var built = buildTimedLyricsFromAbc(take.abc, take.lyrics || '', cachedBeats || null);
        if (built && built.lines && built.lines.length) {
          this.parsedAbcModel = built.model;
          this.lyricsLines = built.lines;
          this.hasTimings = true;
          return;
        }
      }

      // Clean untimed lyric sheet mode: readable presentation, no false highlighting
      for (var n = 0; n < raw.length; n++) {
        var plain = raw[n].trim();
        if (!plain || plain.charAt(0) === '%') { continue; }
        var sMatch = plain.match(/^\[(.*)\]$/);
        if (sMatch) {
          outLines.push({
            id: lineIdx++,
            text: sMatch[1].trim(),
            isSection: true,
            isCue: false
          });
        } else {
          var isCue = /^\(.*\)$/.test(plain);
          outLines.push({
            id: lineIdx++,
            text: plain,
            isSection: false,
            isCue: isCue
          });
        }
      }
      this.hasTimings = false;
      this.lyricsLines = outLines;
    },

    updateLyricsDisplay: function () {
      var wrap = $('vis-lyrics-wrap');
      var list = $('vis-lyrics-list');
      if (!wrap || !list) { return; }

      if (this.effectiveMode() === 'karaoke' || !this.showLyrics || !this.lyricsLines.length) {
        wrap.classList.add('hidden');
        return;
      }

      wrap.classList.remove('hidden');
      wrap.classList.toggle('vis-lyrics-timed', Boolean(this.hasTimings));
      if (this.lyricsAt) { this.placeLyrics(this.lyricsAt); }

      var curTakeId = this.currentTake ? this.currentTake.id : null;
      if (this.lyricsRenderedForTake === curTakeId && list.childNodes.length > 0) {
        return;
      }
      this.lyricsRenderedForTake = curTakeId;

      var html = '';
      for (var i = 0; i < this.lyricsLines.length; i++) {
        var line = this.lyricsLines[i];
        var cls = line.isSection ? 'vis-lyric-sec' : (line.isCue ? 'vis-lyric-cue' : 'vis-lyric-line');
        html += '<div class="' + cls + '" id="vis-line-' + line.id + '" data-idx="' + i + '">' +
                  escapeHtml(line.text) +
                '</div>';
      }
      list.innerHTML = html;
      list.scrollTop = 0;
    },

    updateLyrics: function (currentTime) {
      if (!this.showLyrics || !this.hasTimings || !this.lyricsLines || !this.lyricsLines.length) {
        return;
      }
      var active = -1;
      var activeSecIdx = -1;

      for (var i = 0; i < this.lyricsLines.length; i++) {
        var l = this.lyricsLines[i];
        if (l.isSection) {
          if (currentTime >= l.startTime && currentTime <= l.endTime) {
            activeSecIdx = i;
          }
          continue;
        }
        var activeEnd = l.activeUntil || (l.endTime + 0.5);
        if (currentTime >= l.startTime && currentTime < activeEnd) {
          active = i;
          break;
        }
      }

      if (active === -1 && this.activeLineIdx >= 0) {
        var prevL = this.lyricsLines[this.activeLineIdx];
        if (prevL && !prevL.isSection) {
          var holdEnd = prevL.activeUntil || (prevL.endTime + 2.5);
          if (currentTime >= prevL.startTime && currentTime < holdEnd) {
            active = this.activeLineIdx;
          }
        }
      }

      if (active === this.activeLineIdx) { return; }
      this.activeLineIdx = active;

      var list = $('vis-lyrics-list');
      if (!list) { return; }

      var all = list.querySelectorAll('.vis-lyric-line, .vis-lyric-sec, .vis-lyric-cue');
      var activeItem = (active >= 0) ? this.lyricsLines[active] : null;

      var self = this;
      Array.prototype.forEach.call(all, function (el, idx) {
        var item = self.lyricsLines[idx];
        if (!item) { return; }
        if (item.isSection) {
          var isCurSec = (activeSecIdx === idx) ||
            (activeItem && item.id < activeItem.id && (!self.lyricsLines[idx + 1] || self.lyricsLines[idx + 1].id <= activeItem.id));
          el.classList.toggle('current', Boolean(isCurSec));
        } else {
          var isAct = (idx === active);
          var isPast = active >= 0 ? (idx < active) : (item.endTime < currentTime);
          el.classList.toggle('active', isAct);
          el.classList.toggle('past', isPast);
        }
      });

      var activeEl = $('vis-line-' + (activeItem ? activeItem.id : -1));
      if (activeEl) {
        var targetY = activeEl.offsetTop - (list.clientHeight / 2) + (activeEl.clientHeight / 2);
        list.scrollTo({ top: Math.max(0, targetY), behavior: 'smooth' });
      }
    },

    /* ------------------------------------------------------------- Full Visualizer Render */
    resizeFull: function () {
      var canvas = $('visualizer-canvas');
      if (!canvas) { return; }
      var w = window.innerWidth;
      var h = window.innerHeight;
      var scale = backingScale(w, h);
      this.fullScale = scale;
      this.nonePainted = null;   // setting the size clears the canvas
      canvas.width = Math.round(w * scale);
      canvas.height = Math.round(h * scale);
    },

    startFull: function () {
      if (this.fullAnimId) { cancelAnimationFrame(this.fullAnimId); }
      var self = this;
      var clock = {};
      function loop(now) {
        if (!self.isOpen) { return; }
        if (paintDue(clock, now)) { self.renderFullFrame(now); }
        self.fullAnimId = requestAnimationFrame(loop);
      }
      this.fullAnimId = requestAnimationFrame(loop);
    },

    stopFull: function () {
      if (this.fullAnimId) {
        cancelAnimationFrame(this.fullAnimId);
        this.fullAnimId = null;
      }
      this.lastDynamicsTime = 0;
      this.lastDriftX = undefined;
      this.lastDriftY = undefined;
    },

    renderFullFrame: function (now) {
      this.updateAudioMetrics();

      if (this.currentTake && !this.currentTake.art && (!this.lastArtCheckTime || now - this.lastArtCheckTime > 3000)) {
        this.lastArtCheckTime = now;
        if (typeof window.takeById === 'function') {
          var updated = window.takeById(this.currentTake.id);
          if (updated && updated.art) {
            this.applyArtwork(updated.art);
          }
        }
      }

      var audio = $('audio');
      if (this.showLyrics && this.hasTimings && audio && !audio.paused && this.lyricsLines.length) {
        this.updateLyrics(audio.currentTime);
      }

      var effMode = this.effectiveMode();
      if (!WAVE_STRIP[effMode]) { this.paintNav(); }
      if (effMode === 'video') {
        this.syncVideo(false);
        return;
      }
      this.stopVideo();

      var canvas = $('visualizer-canvas');
      if (!canvas) { return; }
      var ctx = canvas.getContext('2d');
      if (!ctx) { return; }

      // The canvas's own scale (resizeFull), not the screen's density.
      var dpr = this.fullScale || 1;
      var w = canvas.width / dpr;
      var h = canvas.height / dpr;

      ctx.save();
      ctx.scale(dpr, dpr);

      // Mandala, Grid, Liquid and Bars lie over the take's breathing picture where it has one: drawn on a layer of their
      // own, so their trails fade to clear rather than to dark, and Liquid's feedback carries only its own shapes.
      var overArt = OVER_ART[effMode] ? this.loadArtScene(this.currentTake) : null;
      var target = ctx;
      if (overArt) {
        var backOver = this.drawArtBackdrop(ctx, w, h, now, overArt, this.currentTake);
        this.drawArtMotion(ctx, w, h, now, overArt, this.screenMiddle(w, h), backOver.swell, backOver.shift);
        target = this.sceneLayer(canvas, dpr);
        this.overArt = true;
      } else if (this.fxLayer) {
        this.fxLayer = null;   // a scene starting again over its own ground begins without the old trails
      }
      this.frontShown = false;
      this.renderScene(target, w, h, now);
      if (this.frontLayer && !this.frontShown && this.frontLayer.style.display !== 'none') {
        this.frontLayer.style.display = 'none';
      }
      if (overArt) {
        this.overArt = false;
        ctx.drawImage(target.canvas, 0, 0, w, h);
        this.drawArtMotionLabel(ctx, w, now);
      }

      ctx.restore();

      // Dynamic reactive transform, 3D tilt, and wandering on Vinyl Sleeve (None and Karaoke show neither)
      if (effMode !== 'none' && effMode !== 'karaoke') { this.applyArtworkDynamics(now); }
    },

    /* The layer a scene draws on over the picture: the canvas's own size, cleared when the scene or the size
       changes so no trails carry over. */
    sceneLayer: function (canvas, dpr) {
      var layer = this.fxLayer;
      if (!layer || layer.mode !== this.mode || layer.canvas.width !== canvas.width || layer.canvas.height !== canvas.height) {
        var c = document.createElement('canvas');
        c.width = canvas.width; c.height = canvas.height;
        layer = this.fxLayer = { canvas: c, mode: this.mode };
      }
      var lc = layer.canvas.getContext('2d');
      lc.setTransform(dpr, 0, 0, dpr, 0, 0);
      return lc;
    },

    /* What a scene lays over its last frame to leave a trail: its dark wash, or over the picture, the same fade
       towards clear. */
    fadeGround: function (ctx, w, h, colour, alpha) {
      ctx.save();
      if (this.overArt) {
        ctx.globalCompositeOperation = 'destination-out';
        ctx.fillStyle = 'rgba(0, 0, 0, ' + alpha + ')';
      } else {
        ctx.fillStyle = colour;
      }
      ctx.fillRect(0, 0, w, h);
      ctx.restore();
    },

    renderScene: function (ctx, w, h, now) {
      switch (this.effectiveMode()) {
        case 'yeufonic':
          this.renderYeufonic(ctx, w, h, now);
          break;
        case 'artwork':
          this.renderArtwork(ctx, w, h, now);
          break;
        case 'none':
          this.renderNone(ctx, w, h);
          break;
        case 'aurora':
          this.renderAurora(ctx, w, h, now);
          break;
        case 'cosmic':
          this.renderCosmic(ctx, w, h, now);
          break;
        case 'kaleidoscope':
          this.renderKaleidoscope(ctx, w, h, now);
          break;
        case 'grid':
          this.renderGrid(ctx, w, h, now);
          break;
        case 'liquid':
          this.renderLiquid(ctx, w, h, now);
          break;
        case 'swarm':
          this.renderSwarm(ctx, w, h, now);
          break;
        case 'bars':
          this.renderBars(ctx, w, h, now);
          break;
        case 'karaoke':
          this.renderKaraoke(ctx, w, h, now);
          break;
        case 'wave':
        default:
          this.renderWave(ctx, w, h, now);
          break;
      }
    },

    applyArtworkDynamics: function (now) {
      var wrap = $('vis-art-wrap');
      var sleeve = $('vis-art-sleeve');
      var record = $('vis-vinyl-record');
      var glare = $('vis-art-glare');
      var ring1 = $('vis-art-ring-1');
      var ring2 = $('vis-art-ring-2');
      var aura = $('vis-art-aura');

      if (!wrap || !sleeve) { return; }

      var audio = $('audio');
      var isPlaying = audio && !audio.paused && !audio.ended;
      var currTime = (now !== undefined && now !== null) ? now : performance.now();
      var t = currTime * 0.001;

      // Delta-time normalization: bounds dt between 1ms and 64ms (~15fps min) to prevent physics jumps
      var dt = this.lastDynamicsTime ? Math.min(0.064, Math.max(0.001, (currTime - this.lastDynamicsTime) * 0.001)) : (1 / 60);
      this.lastDynamicsTime = currTime;

      // Smooth transient beat impulse with fast attack and natural musical decay
      if (this.beatDetected) {
        this.beatTarget = 1.0;
        // Trigger expanding shockwave rings (alternating between ring 1 and 2)
        if (this.ring1Opacity < 0.2) {
          this.ring1Scale = 1.0;
          this.ring1Opacity = 0.85;
        } else {
          this.ring2Scale = 1.0;
          this.ring2Opacity = 0.75;
        }
      } else {
        this.beatTarget = (this.beatTarget || 0) * Math.exp(-8.0 * dt);
      }

      var impulseRate = ((this.beatTarget || 0) > (this.beatImpulse || 0)) ? 32.0 : 7.5;
      var impulseLerp = 1.0 - Math.exp(-impulseRate * dt);
      this.beatImpulse = (this.beatImpulse || 0) + ((this.beatTarget || 0) - (this.beatImpulse || 0)) * impulseLerp;

      // Handle Aura mode breathing dynamics
      if (this.artMode === 'aura' && aura) {
        var auraScale = 1.04 + this.bassEnergy * 0.08 + this.beatImpulse * 0.04;
        var auraSat = 1.6 + this.bassEnergy * 0.8;
        var auraBright = 0.5 + this.bassEnergy * 0.25;
        aura.style.transform = 'scale(' + auraScale.toFixed(3) + ')';
        if (aura.style.filter === 'none') {
          // Blurred once (blurAura) at its brightest: the brightness moves as opacity over the dark ground instead.
          aura.style.opacity = (0.65 * auraBright / 0.75).toFixed(3);
        } else {
          aura.style.filter = 'blur(75px) saturate(' + auraSat.toFixed(2) + ') brightness(' + auraBright.toFixed(2) + ')';
        }
        return;
      }

      if (this.artMode !== 'sleeve') { return; }

      // Canvas wandering / orbital drift calculations:
      // When lyrics are visible: smoothly float on the left side of the stage.
      // When lyrics are closed: orbit widely around the canvas perimeter, keeping the centre
      // clear so central visualizer graphics (mandala, waves, cosmic, swarm) remain unobstructed!
      var isLyricsVisible = this.showLyrics && this.lyricsLines && this.lyricsLines.length > 0;
      var stage = $('vis-stage') || document.querySelector('.vis-stage');
      var stageW = stage ? stage.clientWidth : window.innerWidth;
      var stageH = stage ? stage.clientHeight : window.innerHeight;

      var targetX = 0;
      var targetY = 0;

      if (isLyricsVisible) {
        // Floating drift on the left half of the stage
        var rangeX = Math.min(80, Math.max(25, stageW * 0.07));
        var rangeY = Math.min(60, Math.max(20, stageH * 0.08));
        targetX = Math.sin(t * 0.35) * rangeX + Math.cos(t * 0.78) * (rangeX * 0.35);
        targetY = Math.cos(t * 0.30) * rangeY + Math.sin(t * 0.65) * (rangeY * 0.30);
      } else {
        // Wide orbital wander around the canvas perimeter
        var maxTravelX = Math.max(160, (stageW * 0.5) - 330);
        var maxTravelY = Math.max(110, (stageH * 0.5) - 250);

        // Orbital angle around the canvas with subtle harmonic pacing
        var orbAngle = t * 0.21 + Math.sin(t * 0.09) * 0.22;
        // Radial breathing: maintains a healthy minimum distance from the centre (58% to 98% of max travel)
        var radMod = 0.78 + 0.20 * Math.cos(t * 0.14);

        targetX = Math.cos(orbAngle) * (maxTravelX * radMod) + Math.sin(t * 0.43) * (maxTravelX * 0.10);
        targetY = Math.sin(orbAngle) * (maxTravelY * radMod) + Math.cos(t * 0.37) * (maxTravelY * 0.12);
      }

      // Smooth exponential lerp towards target position (frame-rate independent)
      var posLerp = 1.0 - Math.exp(-2.6 * dt);
      if (this.artX === undefined || isNaN(this.artX)) {
        this.artX = targetX;
        this.artY = targetY;
      } else {
        this.artX += (targetX - this.artX) * posLerp;
        this.artY += (targetY - this.artY) * posLerp;
      }

      // Compute travel velocity normalized per second (px/sec)
      var instantVx = (this.artX - (this.lastDriftX !== undefined ? this.lastDriftX : this.artX)) / Math.max(0.001, dt);
      var instantVy = (this.artY - (this.lastDriftY !== undefined ? this.lastDriftY : this.artY)) / Math.max(0.001, dt);
      this.lastDriftX = this.artX;
      this.lastDriftY = this.artY;

      // Target banking angles derived from normalized velocity
      var targetBankY = Math.max(-11, Math.min(11, instantVx * 0.045));
      var targetBankX = Math.max(-8.5, Math.min(8.5, -instantVy * 0.040));

      // Low-pass exponential filter on banking angles to eliminate micro-jitter
      var bankLerp = 1.0 - Math.exp(-4.2 * dt);
      this.smoothBankX = (this.smoothBankX !== undefined ? this.smoothBankX : targetBankX) + (targetBankX - (this.smoothBankX !== undefined ? this.smoothBankX : targetBankX)) * bankLerp;
      this.smoothBankY = (this.smoothBankY !== undefined ? this.smoothBankY : targetBankY) + (targetBankY - (this.smoothBankY !== undefined ? this.smoothBankY : targetBankY)) * bankLerp;

      var swayZ = Math.sin(t * 0.6) * 3.0;

      // Audio-reactive forward kick tilt and dynamic scale with smoothed impulse
      var kickTiltX = (this.bassEnergy * 7.5) + (this.beatImpulse * 4.2);
      var kickScale = 1.0 + (this.bassEnergy * 0.05) + (this.beatImpulse * 0.035);

      var rotX = this.smoothBankX + kickTiltX;
      var rotY = this.smoothBankY + Math.sin(t * 0.35) * 3.5;
      var rotZ = swayZ;

      // Move wrap in 2D space across the canvas
      wrap.style.transform = 'translate3d(' + this.artX.toFixed(2) + 'px, ' + this.artY.toFixed(2) + 'px, 0)';

      // 3D perspective tilt, rotation, and spring-scale on sleeve
      sleeve.style.transform = 'perspective(900px) rotateX(' + rotX.toFixed(2) + 'deg) rotateY(' + rotY.toFixed(2) + 'deg) rotateZ(' + rotZ.toFixed(2) + 'deg) scale(' + kickScale.toFixed(3) + ')';

      // The deeper shadow and the coloured glow with the bass: the opacity of each, drawn once (styles.css,
      // .vis-art-sleeve::before and ::after).
      var bassNow = Math.min(1, this.bassEnergy || 0);
      sleeve.style.setProperty('--sleeve-depth', bassNow.toFixed(2));
      sleeve.style.setProperty('--sleeve-glow', ((0.2 + bassNow * 0.55) / 0.75).toFixed(2));

      // Holographic glare tracking 3D tilt
      if (glare) {
        var glareX = (rotY * 4.0).toFixed(1);
        var glareY = (-rotX * 3.6).toFixed(1);
        glare.style.transform = 'translate(' + glareX + '%, ' + glareY + '%) rotate(' + (45 + rotZ * 1.5).toFixed(1) + 'deg)';
        var glareOpacity = 0.18 + this.bassEnergy * 0.35 + this.beatImpulse * 0.20;
        glare.style.opacity = glareOpacity.toFixed(2);
      }

      // Vinyl record spin and slide
      if (record) {
        var targetRpmSpeed = isPlaying ? 200.0 : 0.0; // 33 1/3 RPM = 200 deg/sec
        var spinLerp = 1.0 - Math.exp(-3.0 * dt);
        this.vinylDegPerSec = (this.vinylDegPerSec !== undefined ? this.vinylDegPerSec : 200.0) + (targetRpmSpeed - (this.vinylDegPerSec !== undefined ? this.vinylDegPerSec : 200.0)) * spinLerp;
        this.vinylAngle = ((this.vinylAngle || 0) + this.vinylDegPerSec * dt) % 360;

        // Smooth physical slide out on bass and beats
        var targetSlideX = 65 + (this.bassEnergy * 20) + (this.beatImpulse * 10);
        var slideLerp = 1.0 - Math.exp(-8.0 * dt);
        this.smoothSlideX = (this.smoothSlideX !== undefined ? this.smoothSlideX : targetSlideX) + (targetSlideX - (this.smoothSlideX !== undefined ? this.smoothSlideX : targetSlideX)) * slideLerp;
        record.style.transform = 'translateX(' + this.smoothSlideX.toFixed(1) + 'px) rotate(' + this.vinylAngle.toFixed(1) + 'deg)';
      }

      // Update shockwave pulse rings
      if (this.ring1Opacity > 0.01 && ring1) {
        this.ring1Scale += 1.5 * dt;
        this.ring1Opacity *= Math.exp(-5.0 * dt);
        ring1.style.transform = 'scale(' + this.ring1Scale.toFixed(3) + ')';
        ring1.style.opacity = this.ring1Opacity.toFixed(3);
      } else if (ring1 && ring1.style.opacity !== '0') {
        ring1.style.opacity = '0';
      }

      if (this.ring2Opacity > 0.01 && ring2) {
        this.ring2Scale += 1.35 * dt;
        this.ring2Opacity *= Math.exp(-4.5 * dt);
        ring2.style.transform = 'scale(' + this.ring2Scale.toFixed(3) + ')';
        ring2.style.opacity = this.ring2Opacity.toFixed(3);
      } else if (ring2 && ring2.style.opacity !== '0') {
        ring2.style.opacity = '0';
      }
    },

    /* The brand scene: the mark itself, breathing.

       The tile's glow follows the bass and expands on the beat, each fork arm is a meter with
       its own half of the spectrum (left the lows, right the mids and highs, so the arms move
       independently), and the green dot — the one accent the logo has — flares on the beat.
       The fork stays white and the arms only widen, so it reads as the logo rather than as a
       redrawing of it. */
    spectrumLevel: function (from, to) {
      var data = this.dataFreq;
      if (!data || !data.length) { return 0; }
      var start = Math.floor(from * data.length);
      var end = Math.max(start + 1, Math.floor(to * data.length));
      end = Math.min(end, data.length);
      var sum = 0;
      for (var i = start; i < end; i++) { sum += data[i]; }
      return sum / ((end - start) * 255);
    },

    /* The picture in front, in the Artwork and None scenes, on a canvas of its own at the screen's full density: the
       scene behind it is drawn at less (backingScale), and the picture should be as sharp as the screen allows.  It is
       drawn again only when the picture or its place changes; its breathing is the layer's opacity, which costs
       nothing.  draw(g, x, y) draws it with its top left at x, y in the layer's own CSS pixels. */
    frontPicture: function (img, x, y, pw, ph, margin, opacity, draw) {
      var modal = $('visualizer-modal');
      if (!modal) { return; }
      var layer = this.frontLayer;
      if (!layer) {
        layer = this.frontLayer = document.createElement('canvas');
        layer.className = 'vis-art-front';
        layer.setAttribute('aria-hidden', 'true');
        var main = $('visualizer-canvas');
        modal.insertBefore(layer, main ? main.nextSibling : modal.firstChild);
      }
      var dpr = Math.min(window.devicePixelRatio || 1, 3);
      var left = Math.floor(x - margin), top = Math.floor(y - margin);
      var cw = Math.ceil(x + pw + margin) - left, ch = Math.ceil(y + ph + margin) - top;
      var key = [left, top, cw, ch, dpr, (x - left).toFixed(2), (y - top).toFixed(2)].join(' ');
      if (layer.drawnImg !== img || layer.drawnKey !== key) {
        layer.drawnImg = img;
        layer.drawnKey = key;
        layer.style.left = left + 'px';
        layer.style.top = top + 'px';
        layer.style.width = cw + 'px';
        layer.style.height = ch + 'px';
        layer.width = Math.round(cw * dpr);
        layer.height = Math.round(ch * dpr);
        var g = layer.getContext('2d');
        g.setTransform(dpr, 0, 0, dpr, 0, 0);
        g.imageSmoothingEnabled = true;
        g.imageSmoothingQuality = 'high';
        draw(g, x - left, y - top);
      }
      var shown = opacity.toFixed(3);
      if (layer.style.opacity !== shown) { layer.style.opacity = shown; }
      if (layer.style.display) { layer.style.display = ''; }
      this.frontShown = true;
    },

    /* None: the take's picture alone, still, on the dark ground, or the Yeufonic mark where it has no picture (yet).
       Nothing moves, so it is drawn only when the picture, the size or the scene changes: for a computer the other
       scenes are too much for. */
    renderNone: function (ctx, w, h) {
      var art = this.loadArtScene(this.currentTake);
      if (!art && !this.markImg) {
        var self = this;
        this.markImg = new Image();
        this.markImg.onload = function () { self.nonePainted = null; };
        this.markImg.src = '/static/icon.svg';
      }
      var mark = !art && this.markImg && this.markImg.complete && this.markImg.naturalWidth ? this.markImg : null;
      var img = art ? art.img : mark;
      if (img) {
        var iw = img.naturalWidth || 1, ih = img.naturalHeight || 1, scale;
        if (art) {
          // The size the take card's picture opens at when clicked (styles.css, .picture-view): as large as the
          // window allows less its margins, never larger than the picture itself, with the same rounded corners.
          scale = Math.min((w - 56) / iw, (h - 130) / ih, 1);
        } else {
          scale = Math.min(w * 0.8, h * 0.62) * 0.55 / Math.max(iw, ih);   // the mark: a sign, not a picture
        }
        var dw = iw * scale, dh = ih * scale;
        var corner = art ? 12 : 0;
        this.frontPicture(img, (w - dw) / 2, (h - dh) / 2, dw, dh, 0, 1, function (g, x, y) {
          if (corner) {
            g.beginPath();
            if (g.roundRect) { g.roundRect(x, y, dw, dh, corner); } else { g.rect(x, y, dw, dh); }
            g.clip();
          }
          g.drawImage(img, x, y, dw, dh);
        });
      }
      var key = w + 'x' + h;
      if (this.nonePainted === key) { return; }
      this.nonePainted = key;
      ctx.fillStyle = '#050509';
      ctx.fillRect(0, 0, w, h);
    },

    renderYeufonic: function (ctx, w, h, now) {
      // Behind the mark, the take's picture breathing as in the Artwork scene, where it has one; else the dark ground,
      // a little of each frame left behind.
      var art = this.loadArtScene(this.currentTake);
      if (art) {
        var back = this.drawArtBackdrop(ctx, w, h, now, art, this.currentTake);
        this.drawArtMotion(ctx, w, h, now, art, this.screenMiddle(w, h), back.swell, back.shift);
        this.drawArtMotionLabel(ctx, w, now);
      } else {
        ctx.fillStyle = 'rgba(11, 11, 16, 0.32)';
        ctx.fillRect(0, 0, w, h);
      }

      var bass = this.bassEnergy || 0;
      var mid = this.midEnergy || 0;

      // A beat is a flare of the dot and a ripple leaving the tile.
      if (this.beatDetected) {
        this.yfDot = 1;
        if (!this.yfRipples) { this.yfRipples = []; }
        this.yfRipples.push(now);
        if (this.yfRipples.length > 6) { this.yfRipples.shift(); }
      }
      this.yfDot = (this.yfDot || 0) * 0.90;
      var dot = this.yfDot;
      this.yfRipples = (this.yfRipples || []).filter(function (born) { return now - born < 1200; });

      // Two hues turning slowly: the fork keeps near white and only takes a tint, the dot keeps a
      // fixed distance from it so the accent stays distinct from the body.
      var hueFork = (now * 0.008) % 360;          // a full turn every 45 seconds
      var hueDot = (hueFork + 145) % 360;

      var size = Math.min(w, h) * 0.34;
      var cx = w * 0.5;
      var cy = h * 0.46;
      var unit = size / 64;
      var breathe = 1 + bass * 0.09 + dot * 0.04;

      // The halo behind the tile, in the two brand colours.
      var haloR = size * (1.0 + bass * 0.6);
      var halo = ctx.createRadialGradient(cx, cy, size * 0.08, cx, cy, haloR);
      halo.addColorStop(0, 'rgba(123, 92, 255, ' + (0.15 + bass * 0.32).toFixed(3) + ')');
      halo.addColorStop(0.55, 'rgba(255, 77, 148, ' + (0.07 + mid * 0.18).toFixed(3) + ')');
      halo.addColorStop(1, 'rgba(255, 77, 148, 0)');
      ctx.fillStyle = halo;
      ctx.fillRect(0, 0, w, h);

      // Ripples on the beat, in the dot's green.
      var ripples = this.yfRipples;
      for (var r = 0; r < ripples.length; r++) {
        var age = (now - ripples[r]) / 1200;
        ctx.strokeStyle = 'hsla(' + hueDot.toFixed(0) + ', 85%, 62%, ' + ((1 - age) * 0.22).toFixed(3) + ')';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.arc(cx, cy, size * (0.60 + age * 0.9), 0, Math.PI * 2);
        ctx.stroke();
      }

      ctx.save();
      ctx.translate(cx, cy);
      ctx.scale(unit * breathe, unit * breathe);
      ctx.translate(-32, -32);

      // The tile, built once: a rounded square of 15 in the mark's own 64 units.
      if (!this.yfTile) {
        var tile = new Path2D(), rad = 15;
        tile.moveTo(rad, 0); tile.lineTo(64 - rad, 0); tile.quadraticCurveTo(64, 0, 64, rad);
        tile.lineTo(64, 64 - rad); tile.quadraticCurveTo(64, 64, 64 - rad, 64);
        tile.lineTo(rad, 64); tile.quadraticCurveTo(0, 64, 0, 64 - rad);
        tile.lineTo(0, rad); tile.quadraticCurveTo(0, 0, rad, 0);
        tile.closePath();
        this.yfTile = tile;
      }

      var grad = ctx.createLinearGradient(0, 0, 64, 64);
      grad.addColorStop(0, '#7b5cff');
      grad.addColorStop(1, '#ff4d94');
      ctx.shadowColor = 'rgba(123, 92, 255, ' + (0.30 + bass * 0.45).toFixed(3) + ')';
      ctx.shadowBlur = size * (0.10 + bass * 0.28);
      ctx.fillStyle = grad;
      ctx.fill(this.yfTile);
      ctx.shadowBlur = 0;

      ctx.lineCap = 'round';
      ctx.strokeStyle = 'hsl(' + hueFork.toFixed(0) + ', 62%, 88%)';
      var glowFork = 'hsla(' + hueFork.toFixed(0) + ', 60%, 96%, ';

      // The stem, at the mark's own weight (7.5 of 64 units, as the logo has it).
      ctx.lineWidth = 7.5;
      ctx.shadowColor = glowFork + '0.35)';
      ctx.shadowBlur = size * 0.05;
      ctx.beginPath();
      ctx.moveTo(32, 54);
      ctx.lineTo(32, 36);
      ctx.stroke();
      ctx.shadowBlur = 0;

      // The arms: sampled along their own curves, each step as wide as its part of the spectrum.
      var arms = [
        { p: [[32, 36], [32, 26], [20, 23], [15, 12]], from: 0.00, to: 0.30 },
        { p: [[32, 36], [32, 26], [44, 23], [49, 12]], from: 0.30, to: 0.85 },
      ];
      var steps = 14;
      var self = this;
      // The level for each step, smoothed over its neighbours: measured per step alone the arm
      // looked lumpy, and widening much past the logo's own weight made the fork knot at the join.
      function armWidths(arm) {
        var raw = [];
        for (var i = 0; i < steps; i++) {
          var t0 = i / steps, t1 = (i + 1) / steps;
          raw.push(self.spectrumLevel(arm.from + (arm.to - arm.from) * t0,
                                      arm.from + (arm.to - arm.from) * t1 + 0.02));
        }
        var smooth = [];
        for (var j = 0; j < steps; j++) {
          var a = raw[Math.max(0, j - 1)], b = raw[j], c = raw[Math.min(steps - 1, j + 1)];
          smooth.push((a + 2 * b + c) / 4);
        }
        return smooth.map(function (lvl) { return { lvl: lvl, width: 7.5 * (1 + lvl * 0.22) }; });
      }
      function point(p, t) {
        var u = 1 - t;
        return [
          u * u * u * p[0][0] + 3 * u * u * t * p[1][0] + 3 * u * t * t * p[2][0] + t * t * t * p[3][0],
          u * u * u * p[0][1] + 3 * u * u * t * p[1][1] + 3 * u * t * t * p[2][1] + t * t * t * p[3][1],
        ];
      }
      for (var a = 0; a < arms.length; a++) {
        var arm = arms[a];
        var widths = armWidths(arm);
        for (var i = 0; i < steps; i++) {
          var level = widths[i].lvl;
          var q0 = point(arm.p, i / steps), q1 = point(arm.p, (i + 1) / steps);
          ctx.lineWidth = widths[i].width;
          // The glow carries the spectrum now, not the thickness.
          ctx.shadowColor = glowFork + (0.22 + level * 0.55).toFixed(3) + ')';
          ctx.shadowBlur = size * (0.025 + level * 0.075);
          ctx.beginPath();
          ctx.moveTo(q0[0], q0[1]);
          ctx.lineTo(q1[0], q1[1]);
          ctx.stroke();
        }
      }
      ctx.shadowBlur = 0;

      // The dot: the accent, pulsing with the music rather than only on detected beats — the bass
      // envelope sets its size continuously and a beat adds a flare on top — and turning with the
      // fork's hue, a fixed distance from it.
      var pulse = Math.min(1, bass * 0.9 + dot * 0.8);
      var dotR = 4.6 * (1 + bass * 0.45 + dot * 0.7);
      var dotHueText = hueDot.toFixed(0);
      var bloomR = 15 + pulse * 16;
      var bloom = ctx.createRadialGradient(49, 12, 2, 49, 12, bloomR);
      bloom.addColorStop(0, 'hsla(' + dotHueText + ', 90%, 60%, ' + (0.16 + pulse * 0.40).toFixed(3) + ')');
      bloom.addColorStop(1, 'hsla(' + dotHueText + ', 90%, 60%, 0)');
      ctx.fillStyle = bloom;
      ctx.beginPath();
      ctx.arc(49, 12, bloomR, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = 'hsl(' + dotHueText + ', 88%, 55%)';
      ctx.shadowColor = 'hsla(' + dotHueText + ', 90%, 62%, ' + (0.40 + pulse * 0.5).toFixed(3) + ')';
      ctx.shadowBlur = size * (0.03 + pulse * 0.12);
      ctx.beginPath();
      ctx.arc(49, 12, dotR, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;

      ctx.restore();

      // Where the song is up to, from the same peaks the main page draws.
      this.loadWaveStrip(this.currentTake);
      this.drawWaveStrip(ctx, w, h, now);
    },

    /* The take's picture made ready for a scene: the picture, a softly blurred copy for the backdrop, its colour and
       hue, and whether it is whole or cut out.  Null until it has loaded, or when the take has none. */
    loadArtScene: function (take) {
      var url = take && take.art;
      var art = this.artScene;
      if (url && (!art || art.url !== url)) {
        art = this.artScene = { url: url, img: new Image(), ready: false, blur: null, glow: '123, 92, 255', hue: 260 };
        var self = this, scene = art;
        art.img.onload = function () {
          if (self.artScene !== scene) { return; }
          // Soft enough to sit back, sharp enough to be the picture: blurred lightly at 1024 pixels, about the size
          // it is shown, so the stretch over the screen adds little more.
          var blur = document.createElement('canvas');
          blur.width = 1024; blur.height = 1024;
          var bctx = blur.getContext('2d');
          bctx.filter = 'blur(5px) saturate(0.9)';
          bctx.drawImage(scene.img, -16, -16, 1056, 1056);
          scene.blurBase = blur;
          scene.blur = document.createElement('canvas');
          scene.blur.width = 1024; scene.blur.height = 1024;
          scene.blurHue = null;
          try {
            var one = document.createElement('canvas');
            one.width = 1; one.height = 1;
            var octx = one.getContext('2d');
            octx.drawImage(scene.img, 0, 0, 1, 1);
            var px = octx.getImageData(0, 0, 1, 1).data;
            var lift = 255 / Math.max(60, px[0], px[1], px[2]);   // a dark picture still has a glow to show
            var rgb = [px[0], px[1], px[2]].map(function (v) { return Math.min(255, Math.round(v * lift)); });
            scene.glow = rgb.join(', ');
            // Its hue, where the tint starts its slow turn.
            var r = rgb[0] / 255, g = rgb[1] / 255, bl = rgb[2] / 255;
            var mx = Math.max(r, g, bl), mn = Math.min(r, g, bl), d = mx - mn;
            if (d > 0.02) {
              var hh = mx === r ? ((g - bl) / d) % 6 : (mx === g ? (bl - r) / d + 2 : (r - g) / d + 4);
              scene.hue = (hh * 60 + 360) % 360;
            }
            // A picture whose background was taken out (some older ones) is drawn as it is, its shadow following
            // its outline; a whole picture gets rounded corners.
            var probe = document.createElement('canvas');
            probe.width = 8; probe.height = 8;
            var pctx = probe.getContext('2d');
            pctx.drawImage(scene.img, 0, 0, 8, 8);
            var corners = [[0, 0], [7, 0], [0, 7], [7, 7]].map(function (c) { return pctx.getImageData(c[0], c[1], 1, 1).data[3]; });
            scene.opaque = Math.min.apply(null, corners) > 240;
            // A handful of the picture's own colours, brightened, for what moves behind it.
            var pal = [];
            for (var py = 0; py < 8; py += 2) {
              for (var px2 = 0; px2 < 8; px2 += 2) {
                var c = pctx.getImageData(px2, py, 1, 1).data;
                var up = 255 / Math.max(90, c[0], c[1], c[2]);
                pal.push([Math.min(255, Math.round(c[0] * up)), Math.min(255, Math.round(c[1] * up)), Math.min(255, Math.round(c[2] * up))]);
              }
            }
            scene.palette = pal;
          } catch (err) { /* a picture that cannot be read keeps the brand colours */ }
          scene.ready = true;
        };
        art.img.src = url;
      }
      return url && art && art.ready ? art : null;
    },

    /* The breathing backdrop made of the take's picture, shared by the Artwork and Yeufonic scenes.  Says how far into
       its breath it is (swell, 0 to 1) and how far its colours have turned (shift, in degrees). */
    drawArtBackdrop: function (ctx, w, h, now, art, take) {
      var t = now / 1000;

      // The breath: once every two bars, fullest on the downbeat that starts them and easing out between, from where
      // the song is; how deep, from the music's loudness taken slowly, so a quiet passage breathes shallow and a loud
      // one deep.
      var bar = 2 * this.barSeconds(take);
      var audio = $('audio');
      var at = this._exportTime != null ? this._exportTime : (audio && isFinite(audio.currentTime) ? audio.currentTime : t);
      var breath = 0.5 + 0.5 * Math.cos(2 * Math.PI * ((at % bar) / bar));
      var loud = Math.min(1, (this.bassEnergy || 0) * 0.7 + (this.midEnergy || 0) * 0.6);
      // Taken slowly: about 1.5 a second, the 0.025 a frame it was tuned at on a 60 Hz screen, whatever the screen.
      var since = this.artLevelAt ? Math.min(0.25, Math.max(0, (now - this.artLevelAt) / 1000)) : 1 / 60;
      this.artLevelAt = now;
      this.artLevel = (this.artLevel || 0) + (loud - (this.artLevel || 0)) * (1 - Math.exp(-1.52 * since));
      var swell = breath * (0.30 + this.artLevel * 0.70);

      // The backdrop's colours sway well either side of the picture's own, over about two minutes; recoloured only
      // when the shift has moved a degree.
      var shift = Math.round(Math.sin(t * 0.05) * 60 + Math.sin(t * 0.017) * 25);
      if (art.blurHue !== shift) {
        var hctx = art.blur.getContext('2d');
        hctx.clearRect(0, 0, 1024, 1024);
        hctx.filter = 'hue-rotate(' + shift + 'deg)';
        hctx.drawImage(art.blurBase, 0, 0);
        hctx.filter = 'none';
        art.blurHue = shift;
      }

      // The backdrop: the picture over the whole screen, drifting and zooming slowly, a touch larger on each breath.
      ctx.fillStyle = '#07070b';
      ctx.fillRect(0, 0, w, h);
      var span = Math.max(w, h) * 1.16 * (1 + Math.sin(t * 0.029) * 0.035 + swell * 0.015);
      var driftX = Math.sin(t * 0.043) * w * 0.03, driftY = Math.cos(t * 0.031) * h * 0.03;
      ctx.save();
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = 'medium';   // blurred already: 'high' costs more over the whole screen for nothing
      ctx.drawImage(art.blur, w / 2 - span / 2 + driftX, h / 2 - span / 2 + driftY, span, span);
      ctx.restore();
      // Dimmed, so what is in front stands out; each breath lifts it.
      ctx.fillStyle = 'rgba(5, 5, 8, ' + Math.max(0.45, 0.68 - swell * 0.11).toFixed(3) + ')';
      ctx.fillRect(0, 0, w, h);
      return { swell: swell, shift: shift };
    },

    /* The take's picture, front and centre at full resolution and still, over the same picture filling the screen:
       softly blurred and dimmed, drifting and zooming slowly, its colours swaying, and breathing once every two bars,
       in step with the song, by as much as the music is loud.  The waveform under it seeks.  A take with no picture (yet) gets the
       Yeufonic scene, and the picture takes over once it arrives. */
    renderArtwork: function (ctx, w, h, now) {
      var take = this.currentTake;
      var art = this.loadArtScene(take);
      if (!art) {
        this.renderYeufonic(ctx, w, h, now);
        return;
      }
      var back = this.drawArtBackdrop(ctx, w, h, now, art, take);
      var swell = back.swell, shift = back.shift;

      // The layout, from the foot up: the waveform, the title just above it, and the picture as large as the rest
      // allows, down to the title.
      var img = art.img;
      var aspect = img.naturalWidth / Math.max(1, img.naturalHeight);
      var bandH = Math.max(14, Math.min(26, h * 0.032));
      var stripTop = h - 2 * bandH - 62;
      var titleSize = Math.max(13, Math.min(h * 0.026, 28));
      var titleGap = titleSize * 0.7;
      var top = Math.max(78, h * 0.09);                        // clear of the toolbar
      var room = stripTop - 18 - titleSize - titleGap - top;
      var pw = Math.min(w * 0.82, room * aspect), ph = pw / aspect;
      var cx = w * 0.5;
      var x = cx - pw / 2, y = top + (room - ph) / 2;
      var cy = y + ph / 2;
      var framed = art.opaque !== false;   // a whole picture, rather than one whose background was taken out

      // What moves behind the picture, on top of the breathing backdrop: one of ART_MOTIONS, B for the next.
      this.drawArtMotion(ctx, w, h, now, art, { cx: cx, cy: cy, side: Math.min(pw, ph), pw: pw, ph: ph }, swell, shift);

      // The light from behind the picture, breathing with it, in the picture's colour turned as far as the backdrop.
      var glowR = Math.max(w, h) * (0.40 + swell * 0.12);
      var glowGrad = ctx.createRadialGradient(cx, cy, 0, cx, cy, glowR);
      var glowHue = ((art.hue + shift) % 360 + 360) % 360;
      glowGrad.addColorStop(0, 'hsla(' + glowHue.toFixed(0) + ', 70%, 58%, ' + (0.04 + swell * 0.09).toFixed(3) + ')');
      glowGrad.addColorStop(1, 'hsla(' + glowHue.toFixed(0) + ', 70%, 58%, 0)');
      ctx.fillStyle = glowGrad;
      ctx.fillRect(0, 0, w, h);
      var vignette = ctx.createRadialGradient(cx, cy, Math.min(w, h) * 0.35, cx, cy, Math.max(w, h) * 0.75);
      vignette.addColorStop(0, 'rgba(0, 0, 0, 0)');
      vignette.addColorStop(1, 'rgba(0, 0, 0, 0.65)');
      ctx.fillStyle = vignette;
      ctx.fillRect(0, 0, w, h);

      // The picture itself: still, its own shape kept.
      // The picture breathes with the backdrop: see-through on each breath, so the backdrop shows through it, and
      // whole again between.
      var seeThrough = 1 - swell * 0.4;
      var side = Math.min(pw, ph);
      ctx.save();
      ctx.imageSmoothingQuality = 'high';
      if (framed) {
        // A sleeve lying just above the backdrop: a soft shadow falling a little below it and a tight one at its
        // edge.  Both fall only outside it: a shape drawn far off the canvas casts them back into place, clipped to
        // everything but the picture, so nothing dark lies under a picture the backdrop shows through.
        var outer = new Path2D();
        outer.rect(x, y, pw, ph);
        var away = w + h + side;
        var outside = new Path2D();
        outside.rect(0, 0, w, h);
        outside.addPath(outer);
        // Shadow offsets and blur ignore the canvas's scaling (the screen's pixel ratio), the move does not.
        var scaleX = ctx.getTransform ? ctx.getTransform().a : 1;
        var shadows = [[0.62, 0.085, 0.028], [0.50, 0.012, 0.004]];   // strength, blur, drop: as parts of its side
        ctx.save();
        ctx.clip(outside, 'evenodd');
        ctx.translate(-away, 0);
        ctx.fillStyle = '#000';
        for (var sh = 0; sh < shadows.length; sh++) {
          ctx.shadowColor = 'rgba(0, 0, 0, ' + shadows[sh][0] + ')';
          ctx.shadowBlur = side * shadows[sh][1] * scaleX;
          ctx.shadowOffsetX = away * scaleX;
          ctx.shadowOffsetY = side * shadows[sh][2] * scaleX;
          ctx.fill(outer);
        }
        ctx.restore();

        // The picture, on its layer (frontPicture), with its surface: the edges shaded a touch inwards, light caught
        // along the top and left, a dark line along the bottom and right.
        this.frontPicture(img, x, y, pw, ph, 0, seeThrough, function (g, x0, y0) {
          g.drawImage(img, x0, y0, pw, ph);
          var shade = side * 0.035;
          var edges = [
            [x0, y0, x0 + shade, y0, x0, y0, shade, ph], [x0 + pw, y0, x0 + pw - shade, y0, x0 + pw - shade, y0, shade, ph],
            [x0, y0, x0, y0 + shade, x0, y0, pw, shade], [x0, y0 + ph, x0, y0 + ph - shade, x0, y0 + ph - shade, pw, shade],
          ];
          for (var e = 0; e < edges.length; e++) {
            var eg = g.createLinearGradient(edges[e][0], edges[e][1], edges[e][2], edges[e][3]);
            eg.addColorStop(0, 'rgba(0, 0, 0, 0.16)');
            eg.addColorStop(1, 'rgba(0, 0, 0, 0)');
            g.fillStyle = eg;
            g.fillRect(edges[e][4], edges[e][5], edges[e][6], edges[e][7]);
          }
          var line = Math.max(1, side * 0.0015);
          g.fillStyle = 'rgba(255, 255, 255, 0.16)';
          g.fillRect(x0, y0, pw, line);
          g.fillRect(x0, y0, line, ph);
          g.fillStyle = 'rgba(0, 0, 0, 0.30)';
          g.fillRect(x0, y0 + ph - line, pw, line);
          g.fillRect(x0 + pw - line, y0, line, ph);
        });
      } else {
        // A picture whose background was taken out: its shadow follows its outline, on the layer with it.
        var margin = side * 0.2;
        this.frontPicture(img, x, y, pw, ph, margin, seeThrough, function (g, x0, y0) {
          var k = g.getTransform ? g.getTransform().a : 1;   // shadows ignore the layer's scaling
          g.shadowColor = 'rgba(0, 0, 0, 0.55)';
          g.shadowBlur = side * 0.08 * k;
          g.shadowOffsetY = side * 0.02 * k;
          g.drawImage(img, x0, y0, pw, ph);
        });
      }
      ctx.restore();

      this.drawSleeveTitle(ctx, take.title, cx, y + ph + titleGap + titleSize / 2, titleSize, w);
      this.drawArtMotionLabel(ctx, w, now);

      this.loadWaveStrip(take);
      this.drawWaveStrip(ctx, w, h, now);
    },

    /* ---------------------------------------------------------------- what moves behind the picture
       The backdrop alone ("Breath"), or one of these over it, in the take's picture's own colours.  B steps through
       them in a scene over the picture, and the choice is kept for that scene in this browser. */
    artMotionName: function () {
      var names = { breath: t('Breath'), rays: t('Light rays'), ripples: t('Ripples'), dust: t('Drifting colour'), depth: t('Depth'), halo: t('Spectrum halo') };
      return names[this.artMotion()] || t('Breath');
    },

    /* What moves behind the scene: the one chosen with B for this scene in this browser, else the scene's own. */
    artMotion: function () {
      this.motions = this.motions || {};
      if (!this.motions[this.mode]) {
        var kept = null;
        try { kept = localStorage.getItem('yeufonic.backdrop.' + this.mode); } catch (err) { /* private mode */ }
        this.motions[this.mode] = ART_MOTIONS.indexOf(kept) >= 0 ? kept : (ART_MOTION_DEFAULT[this.mode] || 'breath');
      }
      return this.motions[this.mode];
    },

    /* B steps through them, in a scene over the take's picture; the others have backgrounds of their own. */
    cycleArtMotion: function () {
      if (!ART_MOTION_DEFAULT[this.mode]) { return false; }
      var next = ART_MOTIONS[(ART_MOTIONS.indexOf(this.artMotion()) + 1) % ART_MOTIONS.length];
      this.motions[this.mode] = next;
      try { localStorage.setItem('yeufonic.backdrop.' + this.mode, next); } catch (err) { /* private mode */ }
      this.motionLabelUntil = performance.now() + 2500;
      this.motionState = null;
      return true;
    },

    drawArtMotionLabel: function (ctx, w, now) {
      if (!this.motionLabelUntil || now > this.motionLabelUntil) { return; }
      var fade = Math.min(1, (this.motionLabelUntil - now) / 600);
      ctx.save();
      ctx.font = '600 14px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillStyle = 'rgba(230, 228, 222, ' + (0.85 * fade).toFixed(2) + ')';
      ctx.fillText(t('Behind the scene: {artMotionName}   (B for the next)', { artMotionName: this.artMotionName() }), w / 2, 84);
      ctx.restore();
    },

    /* Where a scene with no picture in front has its middle, as a cover would be for what moves behind it. */
    screenMiddle: function (w, h) {
      var side = Math.min(w, h) * 0.42;
      return { cx: w / 2, cy: h / 2, side: side, pw: side, ph: side };
    },

    drawArtMotion: function (ctx, w, h, now, art, cover, swell, shift) {
      var kind = this._exportMotion || this.artMotion();
      if (kind === 'breath' || kind === 'none') { return; }
      var t = now / 1000;
      var bass = this.bassEnergy || 0, mid = this.midEnergy || 0, treble = this.trebleEnergy || 0;
      var hue = ((art.hue + shift) % 360 + 360) % 360;
      var pal = art.palette && art.palette.length ? art.palette : [[123, 92, 255]];
      var st = this.motionState;
      if (!st || st.kind !== kind) { st = this.motionState = { kind: kind, born: now, items: [], last: now, spin: 0 }; }
      var dt = Math.min(0.1, (now - st.last) / 1000);
      st.last = now;
      var reach = Math.hypot(w, h) * 0.75;
      ctx.save();

      if (kind === 'rays') {
        // Soft beams of the picture's colours turning slowly from behind it, brighter with the bass.
        st.spin += dt * (0.05 + mid * 0.12);
        ctx.globalCompositeOperation = 'lighter';
        var beams = 12;
        for (var b = 0; b < beams; b++) {
          var a = st.spin + b * (2 * Math.PI / beams) + Math.sin(t * 0.3 + b) * 0.05;
          var width = 0.07 + 0.04 * Math.sin(t * 0.5 + b * 1.7);
          var c = pal[b % pal.length];
          var alpha = (0.035 + bass * 0.10 + swell * 0.03);
          var g = ctx.createRadialGradient(cover.cx, cover.cy, cover.side * 0.3, cover.cx, cover.cy, reach);
          g.addColorStop(0, 'rgba(' + c.join(',') + ',' + alpha.toFixed(3) + ')');
          g.addColorStop(1, 'rgba(' + c.join(',') + ',0)');
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.moveTo(cover.cx, cover.cy);
          ctx.arc(cover.cx, cover.cy, reach, a - width, a + width);
          ctx.closePath();
          ctx.fill();
        }
      } else if (kind === 'ripples') {
        // A ring sent out from the picture on each beat, in one of its colours, widening and fading.
        if (this.beatDetected || now - (st.lastRing || 0) > this.barSeconds(this.currentTake) * 1000) {
          st.items.push({ born: now, c: pal[st.items.length % pal.length], strength: 0.4 + bass * 0.6 });
          st.lastRing = now;
        }
        var life = 3600;
        st.items = st.items.filter(function (r) { return now - r.born < life; });
        ctx.globalCompositeOperation = 'lighter';
        for (var i = 0; i < st.items.length; i++) {
          var r = st.items[i], age = (now - r.born) / life;
          var radius = cover.side * 0.55 + age * reach;
          ctx.strokeStyle = 'rgba(' + r.c.join(',') + ',' + ((1 - age) * 0.35 * r.strength).toFixed(3) + ')';
          ctx.lineWidth = Math.max(1.5, cover.side * 0.012 * (1 - age * 0.7));
          ctx.beginPath();
          ctx.arc(cover.cx, cover.cy, radius, 0, 2 * Math.PI);
          ctx.stroke();
        }
      } else if (kind === 'dust') {
        // Motes of the picture's colours drifting out from behind it, quicker with the music, twinkling with the treble.
        while (st.items.length < 140) {
          var ang = Math.random() * 2 * Math.PI;
          st.items.push({ a: ang, d: cover.side * (0.35 + Math.random() * 0.4) + (st.items.length ? 0 : 0),
                          v: 12 + Math.random() * 30, s: 0.8 + Math.random() * 2.2, c: pal[Math.floor(Math.random() * pal.length)],
                          tw: Math.random() * 6.28, spin: (Math.random() - 0.5) * 0.15 });
        }
        ctx.globalCompositeOperation = 'lighter';
        var push = 1 + mid * 3 + bass * 2;
        for (var k = 0; k < st.items.length; k++) {
          var m = st.items[k];
          m.d += m.v * push * dt;
          m.a += m.spin * dt;
          if (m.d > reach) { m.d = cover.side * (0.35 + Math.random() * 0.2); m.a = Math.random() * 2 * Math.PI; }
          var mx = cover.cx + Math.cos(m.a) * m.d, my = cover.cy + Math.sin(m.a) * m.d;
          var tw = 0.45 + 0.55 * Math.abs(Math.sin(t * 2 + m.tw)) * (0.5 + treble);
          var fadeIn = Math.min(1, (m.d - cover.side * 0.35) / (cover.side * 0.3));
          ctx.fillStyle = 'rgba(' + m.c.join(',') + ',' + (0.55 * tw * Math.max(0, fadeIn)).toFixed(3) + ')';
          ctx.beginPath();
          ctx.arc(mx, my, m.s * (1 + bass * 0.8), 0, 2 * Math.PI);
          ctx.fill();
        }
      } else if (kind === 'depth') {
        // Two more copies of the blurred picture at other sizes, turning slowly against each other: the backdrop
        // gains depth and keeps moving.
        if (!art || !art.blur) {
          ctx.globalCompositeOperation = 'lighter';
          for (var dl = 0; dl < 2; dl++) {
            var dcx = cover.cx + Math.sin(t * (0.28 + dl * 0.14) + dl * 2.1) * w * 0.18;
            var dcy = cover.cy + Math.cos(t * (0.22 + dl * 0.11) + dl * 1.3) * h * 0.16;
            var dr = Math.max(w, h) * (0.36 + dl * 0.14 + swell * 0.06);
            var dc = pal[dl % pal.length];
            var dg = ctx.createRadialGradient(dcx, dcy, 0, dcx, dcy, dr);
            dg.addColorStop(0, 'rgba(' + dc.join(',') + ',' + (0.16 + bass * 0.12).toFixed(3) + ')');
            dg.addColorStop(1, 'rgba(' + dc.join(',') + ',0)');
            ctx.fillStyle = dg;
            ctx.fillRect(0, 0, w, h);
          }
          ctx.restore();
          return;
        }
        var layers = [[1.7, 0.010, 0.22], [1.1, -0.016, 0.16]];
        ctx.globalCompositeOperation = 'screen';
        for (var l = 0; l < layers.length; l++) {
          var span = Math.max(w, h) * layers[l][0] * (1 + swell * 0.03);
          ctx.save();
          ctx.globalAlpha = layers[l][2] + bass * 0.08;
          ctx.translate(cover.cx + Math.sin(t * 0.07 + l) * w * 0.04, cover.cy + Math.cos(t * 0.05 + l) * h * 0.04);
          ctx.rotate(t * layers[l][1] * (1 + mid));
          ctx.drawImage(art.blur, -span / 2, -span / 2, span, span);
          ctx.restore();
        }
        ctx.globalCompositeOperation = 'source-over';
        ctx.fillStyle = 'rgba(5, 5, 8, 0.25)';
        ctx.fillRect(0, 0, w, h);
      } else if (kind === 'halo') {
        // The spectrum as a ring of bars around the picture, in its colours, turning slowly.
        var data = this.dataFreq;
        if (data && data.length) {
          var bars = 96, ring = Math.hypot(cover.pw, cover.ph) * 0.52;
          st.spin += dt * 0.04;
          st.levels = st.levels || new Float32Array(bars);
          ctx.globalCompositeOperation = 'lighter';
          ctx.lineCap = 'round';
          for (var q = 0; q < bars; q++) {
            var bin = Math.floor(Math.pow(q / bars, 1.6) * data.length * 0.7);
            var level = data[bin] / 255;
            st.levels[q] += (level - st.levels[q]) * 0.25;
            var len = cover.side * (0.015 + st.levels[q] * 0.14);
            var ang2 = st.spin + q * 2 * Math.PI / bars;
            var cc = pal[q % pal.length];
            ctx.strokeStyle = 'rgba(' + cc.join(',') + ',' + (0.18 + st.levels[q] * 0.4).toFixed(3) + ')';
            ctx.lineWidth = Math.max(2, ring * 2 * Math.PI / bars * 0.35);
            ctx.beginPath();
            ctx.moveTo(cover.cx + Math.cos(ang2) * ring, cover.cy + Math.sin(ang2) * ring);
            ctx.lineTo(cover.cx + Math.cos(ang2) * (ring + len), cover.cy + Math.sin(ang2) * (ring + len));
            ctx.stroke();
          }
        }
      }
      ctx.restore();
    },

    /* How long a bar of the take lasts, from its score's tempo and metre, or the tempo its style names in 4/4;
       a short bar is taken twice, so the breath stays slow.  Two and a half seconds when nothing says. */
    barSeconds: function (take) {
      if (!take) { return 2.5; }
      if (this.barFor && this.barFor.id === take.id && this.barFor.abc === take.abc) { return this.barFor.seconds; }
      var abc = take.abc || '';
      var perMinute = 0, quarters = 4;
      var q = /^Q:\s*(?:(\d+)\/(\d+)\s*=\s*)?(\d+)/m.exec(abc);
      if (q) { perMinute = parseInt(q[3], 10) * (q[1] ? 4 * parseInt(q[1], 10) / parseInt(q[2], 10) : 1); }
      else {
        var named = /(\d{2,3})\s*bpm\b/i.exec(take.style || '');
        if (named) { perMinute = parseInt(named[1], 10); }
      }
      var m = /^M:\s*(\d+)\/(\d+)/m.exec(abc);
      if (m) { quarters = 4 * parseInt(m[1], 10) / parseInt(m[2], 10); }
      else if (/^M:\s*C\|/m.test(abc)) { quarters = 4; }
      var seconds = perMinute >= 30 && perMinute <= 400 ? quarters * 60 / perMinute : 2.5;
      while (seconds < 1.6) { seconds *= 2; }
      this.barFor = { id: take.id, abc: take.abc, seconds: seconds };
      return seconds;
    },

    /* The take's title under its picture, in capitals, tall and condensed, in a quiet grey-white, as an old sleeve's
       lettering is, at a semi-bold weight rather than a black one; brought down to fit a long title, and cut short
       only past that.  The faces are the ones a computer is likely to have (Bahnschrift on Windows, Avenir Next
       Condensed on a Mac); the first it has is used. */
    drawSleeveTitle: function (ctx, title, cx, middle, size, w) {
      var text = String(title || '').trim().toUpperCase();
      if (!text) { return; }
      var faces = "Bahnschrift, 'Avenir Next Condensed', 'Roboto Condensed', 'Arial Narrow', 'Liberation Sans Narrow', 'DejaVu Sans Condensed', sans-serif";
      var widest = Math.min(w * 0.8, 1200);
      ctx.save();
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = 'rgba(214, 210, 202, 0.5)';   // a quiet grey-white, half see-through: a caption, not a headline
      var font = function (px) {
        ctx.font = '600 condensed ' + Math.round(px) + 'px ' + faces;
        if ('fontStretch' in ctx) { ctx.fontStretch = 'condensed'; }
        if ('letterSpacing' in ctx) { ctx.letterSpacing = Math.max(1, Math.round(px * 0.06)) + 'px'; }
      };
      font(size);
      var width = ctx.measureText(text).width;
      if (width > widest) {
        size = Math.max(12, size * widest / width);
        font(size);
        width = ctx.measureText(text).width;
      }
      while (width > widest && text.length > 4) {
        text = text.slice(0, -2).replace(/\s+$/, '') + '\u2026';
        width = ctx.measureText(text).width;
      }
      ctx.fillText(text, cx, middle);
      ctx.restore();
    },

    /* The waveform under the mark: the take's own peaks, the played part filled in, and a
       playhead — the one thing a full-screen scene otherwise never says.  The peaks come from
       the same endpoint the main page's waveform uses, fetched once per take. */
    loadWaveStrip: function (take) {
      var id = take && take.id;
      if (!id) { return; }
      if (!this.waveStrip) {
        this.waveStrip = { id: null, peaks: null, rmss: null, pending: false, path: null };
      }
      var strip = this.waveStrip;
      if (strip.id === id || strip.pending) { return; }
      if (!window.api) { return; }
      strip.pending = true;
      var self = this;
      window.api('/api/takes/' + encodeURIComponent(id) + '/peaks')
        .then(function (data) {
          if (data && data.peaks && data.peaks.length) {
            strip.id = id;
            strip.peaks = data.peaks;
            strip.rmss = (data.rms && data.rms.length) ? data.rms : data.peaks;
            strip.path = null;
          }
        })
        .catch(function () { /* no waveform is fine: the strip simply does not appear */ })
        .then(function () { if (self.waveStrip === strip) { strip.pending = false; } });
    },

    drawWaveStrip: function (ctx, w, h, now) {
      if (this._exporting) { return; }
      var take = this.currentTake;
      var strip = this.waveStrip;
      if (!take || !strip || strip.id !== take.id || !strip.peaks) { return; }
      var audio = $('audio');
      if (!audio) { return; }

      var margin = Math.max(24, Math.min(90, w * 0.07));
      var x0 = margin;
      var x1 = w - margin;
      var bandH = Math.max(14, Math.min(26, h * 0.032));
      var midY = h - bandH - 62;              // clear of the hint line at the bottom
      if (x1 - x0 < 80) { return; }

      var key = [Math.round(x0), Math.round(x1), Math.round(midY), Math.round(bandH), strip.peaks.length].join(':');
      if (!strip.path || strip.path.key !== key) {
        // A column every two CSS pixels: transients as the outline, loudness as the body, as the
        // main page draws it.
        var cols = Math.max(40, Math.floor((x1 - x0) / 2));
        var outline = new Path2D();
        var body = new Path2D();
        for (var i = 0; i < cols; i++) {
          var x = x0 + (i / (cols - 1)) * (x1 - x0);
          var idx = Math.min(strip.peaks.length - 1, Math.floor((i / cols) * strip.peaks.length));
          var p = Math.max(0.02, Math.min(1, strip.peaks[idx] || 0));
          var r = Math.max(0.01, Math.min(1, strip.rmss[idx] || 0));
          outline.rect(x, midY - p * bandH, 1.2, p * bandH * 2);
          body.rect(x, midY - r * bandH, 1.2, r * bandH * 2);
        }
        strip.path = { key: key, outline: outline, body: body, x0: x0, x1: x1, midY: midY, bandH: bandH };
      }
      var P = strip.path;

      var dur = (isFinite(audio.duration) && audio.duration > 0) ? audio.duration : (take.seconds || take.duration || 0);
      var frac = dur ? Math.max(0, Math.min(1, audio.currentTime / dur)) : 0;
      var hueDot = (now * 0.008 + 145) % 360;

      // Seen but not leaning on the scene above it.
      ctx.save();
      ctx.globalAlpha = 0.35;
      ctx.fillStyle = 'rgba(255, 255, 255, 0.20)';
      ctx.fill(P.outline);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.11)';
      ctx.fill(P.body);

      if (frac > 0) {
        ctx.save();
        ctx.beginPath();
        ctx.rect(P.x0 - 2, P.midY - P.bandH - 4, (P.x1 - P.x0) * frac + 2, P.bandH * 2 + 8);
        ctx.clip();
        ctx.fillStyle = 'hsla(' + hueDot.toFixed(0) + ', 82%, 58%, 0.92)';
        ctx.fill(P.outline);
        ctx.fillStyle = 'hsla(' + hueDot.toFixed(0) + ', 82%, 74%, 0.55)';
        ctx.fill(P.body);
        ctx.restore();
      }

      var px = P.x0 + (P.x1 - P.x0) * frac;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.85)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(px, P.midY - P.bandH - 3);
      ctx.lineTo(px, P.midY + P.bandH + 3);
      ctx.stroke();
      ctx.restore();
    },

    // A click on the strip seeks there; anything else falls through to the play toggle.
    seekWaveStrip: function (e) {
      var strip = this.waveStrip;
      var take = this.currentTake;
      if (!this.isOpen || !strip || !strip.path || !take || strip.id !== take.id) { return false; }
      var canvas = $('visualizer-canvas');
      var audio = $('audio');
      if (!canvas || !audio) { return false; }
      var P = strip.path;
      var rect = canvas.getBoundingClientRect();
      var x = e.clientX - rect.left;
      var y = e.clientY - rect.top;
      if (y < P.midY - P.bandH - 12 || y > P.midY + P.bandH + 12) { return false; }
      if (x < P.x0 - 12 || x > P.x1 + 12) { return false; }
      var dur = (isFinite(audio.duration) && audio.duration > 0) ? audio.duration : 0;
      if (!dur) { return false; }
      audio.currentTime = Math.max(0, Math.min(dur, ((x - P.x0) / (P.x1 - P.x0)) * dur));
      return true;
    },

    /* Mode 1: Multi-Harmonic Wave Ribbon */
    renderWave: function (ctx, w, h, now) {
      // Background with trail decay
      ctx.fillStyle = 'rgba(7, 7, 13, 0.28)';
      ctx.fillRect(0, 0, w, h);

      var time = now * 0.0015;
      var cy = h * 0.5;
      var points = 160;
      var step = w / points;

      var bassMod = 1.0 + this.bassEnergy * 2.2;
      var midMod = 1.0 + this.midEnergy * 1.8;

      var waves = [
        { amp: 65 * bassMod, freq: 0.012, speed: 2.2, color: 'rgba(168, 85, 247, 0.75)', blur: 22 },
        { amp: 45 * midMod, freq: 0.018, speed: -1.7, color: 'rgba(56, 189, 248, 0.65)', blur: 16 },
        { amp: 30 * (1.0 + this.trebleEnergy * 3.0), freq: 0.026, speed: 3.1, color: 'rgba(236, 72, 153, 0.55)', blur: 12 },
        { amp: 20, freq: 0.04, speed: -2.8, color: 'rgba(52, 211, 153, 0.45)', blur: 8 }
      ];

      for (var wi = 0; wi < waves.length; wi++) {
        var wave = waves[wi];
        ctx.beginPath();
        ctx.shadowBlur = wave.blur;
        ctx.shadowColor = wave.color;
        ctx.strokeStyle = wave.color;
        ctx.lineWidth = 3.5;

        for (var i = 0; i <= points; i++) {
          var x = i * step;
          var audioDelta = 0;
          if (this.dataTime && this.dataTime.length) {
            var sampleIdx = Math.floor((i / points) * this.dataTime.length);
            audioDelta = ((this.dataTime[sampleIdx] - 128) / 128) * (wave.amp * 0.8);
          }
          var y = cy + Math.sin(x * wave.freq + time * wave.speed) * wave.amp +
                       Math.cos(x * wave.freq * 0.5 - time * 0.8) * (wave.amp * 0.4) +
                       audioDelta;
          if (i === 0) { ctx.moveTo(x, y); } else { ctx.lineTo(x, y); }
        }
        ctx.stroke();
      }
      ctx.shadowBlur = 0;
    },

    /* Mode 2: Chromatic Aurora Frequency Spectrum */
    renderAurora: function (ctx, w, h, now) {
      ctx.fillStyle = 'rgba(5, 5, 10, 0.35)';
      ctx.fillRect(0, 0, w, h);

      if (!this.dataFreq || !this.dataFreq.length) { return; }
      var bars = 64;
      var barWidth = (w / bars) * 0.75;
      var gap = (w / bars) * 0.25;

      var maxH = h * 0.65;
      var baseH = h * 0.88;

      for (var i = 0; i < bars; i++) {
        var dataIdx = Math.floor(Math.pow(i / bars, 1.4) * (this.dataFreq.length * 0.75));
        var val = (this.dataFreq[dataIdx] || 0) / 255;
        var barH = val * maxH + 4;
        var x = i * (barWidth + gap) + gap * 0.5;
        var y = baseH - barH;

        var hue = 180 + (i / bars) * 140; // Cyan -> Violet -> Pink
        var grad = ctx.createLinearGradient(x, y, x, baseH);
        grad.addColorStop(0, 'hsla(' + hue + ', 95%, 68%, 0.95)');
        grad.addColorStop(0.6, 'hsla(' + (hue + 20) + ', 85%, 55%, 0.7)');
        grad.addColorStop(1, 'hsla(' + hue + ', 80%, 40%, 0.15)');

        ctx.fillStyle = grad;
        ctx.shadowColor = 'hsla(' + hue + ', 90%, 65%, 0.8)';
        ctx.shadowBlur = 12 * val;
        ctx.fillRect(x, y, barWidth, barH);

        // Mirrored bottom reflection
        ctx.fillStyle = 'hsla(' + hue + ', 90%, 55%, ' + (val * 0.25).toFixed(2) + ')';
        ctx.fillRect(x, baseH + 2, barWidth, barH * 0.3);
      }
      ctx.shadowBlur = 0;
    },

    /* Mode 3: Cosmic Hyperspace */
    initCosmicStars: function () {
      this.stars = [];
      for (var i = 0; i < 280; i++) {
        this.stars.push({
          x: (Math.random() - 0.5) * 2000,
          y: (Math.random() - 0.5) * 2000,
          z: Math.random() * 1000 + 1,
          size: Math.random() * 2 + 1,
          color: i % 3 === 0 ? '#38bdf8' : (i % 3 === 1 ? '#c084fc' : '#f472b6')
        });
      }
    },

    renderCosmic: function (ctx, w, h, now) {
      ctx.fillStyle = 'rgba(4, 4, 8, 0.4)';
      ctx.fillRect(0, 0, w, h);

      if (!this.stars) { this.initCosmicStars(); }
      var cx = w * 0.5;
      var cy = h * 0.5;
      var speed = 4 + this.bassEnergy * 24;

      for (var i = 0; i < this.stars.length; i++) {
        var s = this.stars[i];
        s.z -= speed;
        if (s.z <= 1) {
          s.z = 1000;
          s.x = (Math.random() - 0.5) * 2000;
          s.y = (Math.random() - 0.5) * 2000;
        }

        var k = 250 / s.z;
        var px = s.x * k + cx;
        var py = s.y * k + cy;

        if (px >= 0 && px <= w && py >= 0 && py <= h) {
          var radius = Math.max(0.6, (1 - s.z / 1000) * s.size * 2.2);
          ctx.beginPath();
          ctx.arc(px, py, radius, 0, Math.PI * 2);
          ctx.fillStyle = s.color;
          ctx.shadowColor = s.color;
          ctx.shadowBlur = radius * 4;
          ctx.fill();
        }
      }
      ctx.shadowBlur = 0;
    },

    /* Mode 4: Geometric Kaleidoscope Mandala */
    renderKaleidoscope: function (ctx, w, h, now) {
      this.fadeGround(ctx, w, h, 'rgba(5, 5, 10, 0.25)', 0.25);

      var cx = w * 0.5;
      var cy = h * 0.5;
      var petals = 8;
      var rot = now * 0.0006;
      var bassR = 60 + this.bassEnergy * 140;

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rot);

      for (var p = 0; p < petals; p++) {
        ctx.save();
        ctx.rotate((p * Math.PI * 2) / petals);

        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.bezierCurveTo(bassR * 0.5, -bassR * 0.6, bassR * 1.2, -bassR * 0.2, bassR * 1.5, 0);
        ctx.bezierCurveTo(bassR * 1.2, bassR * 0.2, bassR * 0.5, bassR * 0.6, 0, 0);

        var hue = (p * 45 + now * 0.04) % 360;
        ctx.fillStyle = 'hsla(' + hue + ', 85%, 60%, 0.45)';
        ctx.shadowColor = 'hsla(' + hue + ', 95%, 65%, 0.8)';
        ctx.shadowBlur = 18;
        ctx.fill();

        ctx.strokeStyle = 'hsla(' + (hue + 30) + ', 95%, 80%, 0.8)';
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.restore();
      }
      ctx.restore();
      ctx.shadowBlur = 0;
    },

    /* Mode 5: Neon Synthwave Grid (Outrun) */
    renderGrid: function (ctx, w, h, now) {
      if (this.overArt) {
        ctx.clearRect(0, 0, w, h);   // the picture is the sky
      } else {
        var bgGrad = ctx.createLinearGradient(0, 0, 0, h);
        bgGrad.addColorStop(0, '#04020a');
        bgGrad.addColorStop(0.5, '#0c041c');
        bgGrad.addColorStop(1, '#05020d');
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, w, h);
      }

      var cx = w * 0.5;
      var hy = h * 0.52; // Horizon line

      // Distant twinkling stars
      ctx.fillStyle = 'rgba(255, 255, 255, 0.45)';
      for (var s = 0; s < 40; s++) {
        var sx = (Math.sin(s * 91.7 + 12) * 0.5 + 0.5) * w;
        var sy = (Math.cos(s * 43.1 + 5) * 0.5 + 0.5) * (hy * 0.88);
        var sAlpha = 0.2 + Math.sin(now * 0.002 + s) * 0.25;
        ctx.globalAlpha = Math.max(0.05, sAlpha);
        ctx.fillRect(sx, sy, 1.5, 1.5);
      }
      ctx.globalAlpha = 1.0;

      // 80s Synthwave Sunset Sun
      var sunR = Math.min(w, h) * 0.16 * (1.0 + this.bassEnergy * 0.12);
      var sunY = hy - sunR * 0.35;
      var sunGrad = ctx.createLinearGradient(cx, sunY - sunR, cx, sunY + sunR);
      sunGrad.addColorStop(0, '#fef08a');
      sunGrad.addColorStop(0.5, '#f43f5e');
      sunGrad.addColorStop(1, '#a855f7');

      ctx.save();
      ctx.beginPath();
      ctx.arc(cx, sunY, sunR, 0, Math.PI * 2);
      ctx.fillStyle = sunGrad;
      ctx.shadowColor = '#f43f5e';
      ctx.shadowBlur = 35 + this.bassEnergy * 30;
      ctx.fill();

      // Horizontal slats slicing through lower half of sun: cut out of it over the picture, so it shows through
      var slats = 7;
      ctx.fillStyle = '#0c041c';
      if (this.overArt) { ctx.globalCompositeOperation = 'destination-out'; }
      ctx.shadowBlur = 0;
      for (var si = 0; si < slats; si++) {
        var slatY = sunY + (si / slats) * sunR;
        var slatH = (si + 1) * 1.8;
        ctx.fillRect(cx - sunR - 10, slatY, (sunR + 10) * 2, slatH);
      }
      ctx.restore();

      // Horizon glow bar
      var horizGrad = ctx.createLinearGradient(0, hy - 15, 0, hy + 25);
      horizGrad.addColorStop(0, 'rgba(244, 63, 94, 0)');
      horizGrad.addColorStop(0.4, 'rgba(6, 182, 212, 0.55)');
      horizGrad.addColorStop(1, 'rgba(6, 182, 212, 0)');
      ctx.fillStyle = horizGrad;
      ctx.fillRect(0, hy - 15, w, 40);

      // 3D Perspective Wireframe Grid
      var lines = 22;
      this.gridOffset = ((this.gridOffset || 0) + 0.006 + this.bassEnergy * 0.012) % 1;

      ctx.lineWidth = 1.8;
      ctx.shadowBlur = 10;
      ctx.shadowColor = '#06b6d4';

      // Horizontal perspective lines moving forward
      for (var li = 0; li < lines; li++) {
        var z = (li + this.gridOffset) / lines;
        var gy = hy + Math.pow(z, 2.8) * (h - hy);
        var alpha = Math.min(1.0, z * 1.4);

        ctx.strokeStyle = 'rgba(6, 182, 212, ' + alpha.toFixed(3) + ')';
        ctx.beginPath();

        // Terrain mountain ripples on left and right edges
        var segments = 40;
        var segW = w / segments;
        for (var seg = 0; seg <= segments; seg++) {
          var px = seg * segW;
          var edgeFactor = Math.abs(px - cx) / cx;
          var elev = 0;
          if (edgeFactor > 0.3) {
            var waveX = Math.sin(px * 0.02 + now * 0.003);
            elev = Math.pow(edgeFactor - 0.3, 1.6) * (35 + this.bassEnergy * 85) * z * waveX;
          }
          var py = gy - elev;
          if (seg === 0) { ctx.moveTo(px, py); } else { ctx.lineTo(px, py); }
        }
        ctx.stroke();
      }

      // Vertical converging perspective lines
      var vCols = 24;
      ctx.strokeStyle = 'rgba(217, 70, 239, 0.45)';
      ctx.shadowColor = '#d946ef';
      for (var vi = -vCols; vi <= vCols; vi++) {
        var bottomX = cx + vi * (w / (vCols * 0.65));
        ctx.beginPath();
        ctx.moveTo(cx, hy);
        ctx.lineTo(bottomX, h);
        ctx.stroke();
      }
      ctx.shadowBlur = 0;
    },

    /* Mode 6: Liquid Warp (Milkdrop / Psychedelic Tunnel) */
    renderLiquid: function (ctx, w, h, now) {
      if (!this.liquidCanvas) {
        this.liquidCanvas = document.createElement('canvas');
      }
      if (this.liquidCanvas.width !== w || this.liquidCanvas.height !== h) {
        this.liquidCanvas.width = w;
        this.liquidCanvas.height = h;
      }
      var lctx = this.liquidCanvas.getContext('2d');

      var cx = w * 0.5;
      var cy = h * 0.5;

      // Recursive feedback warp
      var zoom = 1.018 + this.bassEnergy * 0.038;
      var rot = (this.midEnergy - 0.15) * 0.012;

      // Over the picture the layer starts each frame clear and the last frame comes back at the strength the dark
      // wash would leave it: drawn over itself, the copies piled up until the layer was solid colour.
      if (this.overArt) { ctx.clearRect(0, 0, w, h); }
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rot);
      ctx.scale(zoom, zoom);
      if (this.overArt) { ctx.globalAlpha = 0.86; }
      ctx.drawImage(this.liquidCanvas, -cx, -cy, w, h);
      ctx.restore();

      // Trail decay
      if (!this.overArt) { this.fadeGround(ctx, w, h, 'rgba(5, 5, 12, 0.14)', 0.14); }

      // Central fluid ripples and audio curves
      var points = 48;
      var baseR = 70 + this.bassEnergy * 110;
      var hue = (now * 0.06 + this.trebleEnergy * 90) % 360;

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(now * 0.001);

      for (var layer = 0; layer < 3; layer++) {
        var lRadius = baseR * (0.6 + layer * 0.45);
        var lHue = (hue + layer * 55) % 360;

        ctx.beginPath();
        ctx.lineWidth = 3.5 + layer * 1.5;
        ctx.strokeStyle = 'hsla(' + lHue + ', 95%, 65%, 0.75)';
        ctx.shadowColor = 'hsla(' + lHue + ', 100%, 65%, 0.85)';
        ctx.shadowBlur = 20 + this.bassEnergy * 25;

        for (var p = 0; p <= points; p++) {
          var angle = (p / points) * Math.PI * 2;
          var waveMod = Math.sin(angle * (4 + layer * 2) + now * 0.004) * (15 + this.midEnergy * 30);
          var audioMod = 0;
          if (this.dataTime && this.dataTime.length) {
            var sIdx = Math.floor((p / points) * (this.dataTime.length - 1));
            audioMod = ((this.dataTime[sIdx] - 128) / 128) * (20 + this.bassEnergy * 40);
          }
          var r = lRadius + waveMod + audioMod;
          var x = Math.cos(angle) * r;
          var y = Math.sin(angle) * r;
          if (p === 0) { ctx.moveTo(x, y); } else { ctx.lineTo(x, y); }
        }
        ctx.closePath();
        ctx.stroke();
      }
      ctx.restore();
      ctx.shadowBlur = 0;

      // Copy to feedback buffer
      lctx.clearRect(0, 0, w, h);
      lctx.drawImage(ctx.canvas, 0, 0, w, h);
    },

    /* Mode 7: Particle Swarm (Cosmic Nebula) */
    initSwarmParticles: function () {
      this.swarmParticles = [];
      var count = 380;
      var colors = [
        'rgba(56, 189, 248, 0.85)',
        'rgba(168, 85, 247, 0.85)',
        'rgba(236, 72, 153, 0.85)',
        'rgba(250, 204, 21, 0.85)',
        'rgba(52, 211, 153, 0.85)'
      ];

      for (var i = 0; i < count; i++) {
        var angle = Math.random() * Math.PI * 2;
        var dist = 30 + Math.pow(Math.random(), 1.5) * 450;
        this.swarmParticles.push({
          angle: angle,
          dist: dist,
          baseDist: dist,
          speed: (0.004 + Math.random() * 0.012) * (Math.random() < 0.5 ? 1 : -1),
          radialSpeed: 0,
          size: 1.2 + Math.random() * 2.8,
          color: colors[Math.floor(Math.random() * colors.length)],
          seed: Math.random() * 100
        });
      }
    },

    renderSwarm: function (ctx, w, h, now) {
      if (!this.swarmParticles) {
        this.initSwarmParticles();
      }

      ctx.fillStyle = 'rgba(6, 6, 14, 0.28)';
      ctx.fillRect(0, 0, w, h);

      var cx = w * 0.5;
      var cy = h * 0.5;
      var bass = this.bassEnergy || 0;

      var positions = [];

      for (var i = 0; i < this.swarmParticles.length; i++) {
        var p = this.swarmParticles[i];

        p.angle += p.speed * (1.0 + this.midEnergy * 1.5);

        // Transient outward explosion on beats
        if (this.beatDetected) {
          p.radialSpeed = 12 + Math.random() * 25;
        }
        p.dist += p.radialSpeed;
        p.radialSpeed *= 0.88;

        // Spring return towards base orbit
        p.dist += (p.baseDist - p.dist) * 0.04;

        var breath = Math.sin(now * 0.003 + p.seed) * (15 + bass * 35);
        var r = Math.max(10, p.dist + breath);

        var px = cx + Math.cos(p.angle) * r;
        var py = cy + Math.sin(p.angle) * r;

        positions.push({ x: px, y: py, color: p.color, size: p.size });

        ctx.beginPath();
        var pSize = p.size * (1.0 + bass * 0.8);
        ctx.arc(px, py, pSize, 0, Math.PI * 2);
        ctx.fillStyle = p.color;
        ctx.shadowColor = p.color;
        ctx.shadowBlur = pSize * 3;
        ctx.fill();
      }

      // Constellation connection lines
      if (this.midEnergy > 0.25) {
        ctx.lineWidth = 0.8;
        var maxLines = 60;
        var drawn = 0;
        for (var a = 0; a < positions.length && drawn < maxLines; a += 3) {
          for (var b = a + 1; b < positions.length && drawn < maxLines; b += 5) {
            var dx = positions[a].x - positions[b].x;
            var dy = positions[a].y - positions[b].y;
            var d2 = dx * dx + dy * dy;
            if (d2 < 2500) {
              var alpha = (1 - Math.sqrt(d2) / 50) * (this.midEnergy * 0.7);
              ctx.strokeStyle = 'rgba(255, 255, 255, ' + alpha.toFixed(3) + ')';
              ctx.beginPath();
              ctx.moveTo(positions[a].x, positions[a].y);
              ctx.lineTo(positions[b].x, positions[b].y);
              ctx.stroke();
              drawn++;
            }
          }
        }
      }
      ctx.shadowBlur = 0;
    },

    /* Mode 8: Hi-Fi Studio Bars (Vintage Spectrum) */
    initBars: function (count) {
      count = count || 54;
      this.barLevels = new Float32Array(count);
      this.barPeaks = new Float32Array(count);
      this.barPeakTimes = new Float32Array(count);
    },

    renderBars: function (ctx, w, h, now) {
      if (!this.barLevels) {
        this.initBars();
      }

      this.fadeGround(ctx, w, h, 'rgba(5, 5, 10, 0.32)', 0.32);

      if (!this.dataFreq || !this.dataFreq.length) { return; }

      // Across the screen, whatever its width: more bars on a wider one rather than fatter bars.
      var totalW = w * 0.92;
      var wanted = Math.max(48, Math.min(128, Math.round(totalW / 22)));
      if (this.barLevels.length !== wanted) { this.initBars(wanted); }
      var barCount = this.barLevels.length;
      var startX = (w - totalW) * 0.5;
      // Up to 16 kHz: above it a song has next to nothing, and the bars there never moved.
      var nyquist = ((this.audioCtx && this.audioCtx.sampleRate) || 48000) / 2;
      var topBin = Math.max(8, Math.floor((this.dataFreq.length - 1) * Math.min(1, 16000 / nyquist)));
      var barW = (totalW / barCount) * 0.72;
      var gap = (totalW / barCount) * 0.28;

      var baseY = h * 0.84;
      var maxH = h * 0.55;

      // Floor glass line
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.12)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(startX - 20, baseY + 2);
      ctx.lineTo(startX + totalW + 20, baseY + 2);
      ctx.stroke();

      for (var i = 0; i < barCount; i++) {
        var binIdx = Math.min(topBin, Math.floor(Math.pow(i / barCount, 1.4) * topBin));
        var targetLevel = (this.dataFreq[binIdx] / 255);

        if (targetLevel > this.barLevels[i]) {
          this.barLevels[i] = this.barLevels[i] * 0.3 + targetLevel * 0.7;
        } else {
          this.barLevels[i] = this.barLevels[i] * 0.85;
        }

        var barH = Math.max(4, this.barLevels[i] * maxH);

        // Peak hold
        if (this.barLevels[i] >= this.barPeaks[i]) {
          this.barPeaks[i] = this.barLevels[i];
          this.barPeakTimes[i] = now;
        } else if (now - this.barPeakTimes[i] > 320) {
          this.barPeaks[i] = Math.max(0, this.barPeaks[i] - 0.016);
        }

        var bx = startX + i * (barW + gap);

        // Segmented LED blocks
        var segH = 4.5;
        var segGap = 2;
        var totalSegments = Math.floor(barH / (segH + segGap));

        for (var s = 0; s < totalSegments; s++) {
          var sy = baseY - (s + 1) * (segH + segGap);
          var ratio = s / (maxH / (segH + segGap));

          var color = '#10b981'; // Green
          if (ratio > 0.78) {
            color = '#ef4444'; // Red
          } else if (ratio > 0.52) {
            color = '#f59e0b'; // Amber
          }

          ctx.fillStyle = color;
          ctx.fillRect(bx, sy, barW, segH);
        }

        // Floating peak indicator
        var peakY = baseY - (this.barPeaks[i] * maxH) - 4;
        if (peakY < baseY) {
          ctx.fillStyle = '#ffffff';
          ctx.shadowColor = '#38bdf8';
          ctx.shadowBlur = 8;
          ctx.fillRect(bx, peakY, barW, 2.5);
          ctx.shadowBlur = 0;
        }

        // Mirrored glass floor reflection
        var reflH = barH * 0.28;
        var reflGrad = ctx.createLinearGradient(bx, baseY + 2, bx, baseY + 2 + reflH);
        reflGrad.addColorStop(0, 'rgba(16, 185, 129, 0.25)');
        reflGrad.addColorStop(1, 'rgba(16, 185, 129, 0)');
        ctx.fillStyle = reflGrad;
        ctx.fillRect(bx, baseY + 3, barW, reflH);
      }
    },

    /* Mode 9: Karaoke Stage (3-line rolling lyrics with whole-line highlight) */
    renderKaraoke: function (ctx, w, h, now) {
      var take = this.currentTake;
      var art = this.loadArtScene(take);
      var bass = this.bassEnergy || 0;

      // Backdrop: dimmed breathing artwork when available, else a deep stage gradient
      if (art) {
        var back = this.drawArtBackdrop(ctx, w, h, now, art, take);
        this.drawArtMotion(ctx, w, h, now, art, this.screenMiddle(w, h), back.swell, back.shift);
        // Extra contrast scrim so lyrics stay sharp over bright artwork
        ctx.fillStyle = 'rgba(6, 7, 14, 0.50)';
        ctx.fillRect(0, 0, w, h);
        this.drawArtMotionLabel(ctx, w, now);
      } else {
        this.drawKaraokeStageBackdrop(ctx, w, h, now, bass, take, this._exportMotion || 'breath', null);
      }

      var audio = $('audio');
      var curTime = this._exportTime != null ? this._exportTime : (audio && isFinite(audio.currentTime) ? audio.currentTime : 0);
      if (!this._exporting && this.guideVocalOn) { this.syncGuideVocal(false); }
      this.renderKaraokeOverlay(ctx, w, h, now, curTime, take, false);
    },

    drawKaraokeStageBackdrop: function (ctx, w, h, now, bass, take, motionKind, art) {
      if (motionKind === 'none') {
        ctx.fillStyle = '#000000';
        ctx.fillRect(0, 0, w, h);
        return;
      }
      var bg = ctx.createLinearGradient(0, 0, 0, h);
      bg.addColorStop(0, '#070914');
      bg.addColorStop(0.5, '#111026');
      bg.addColorStop(1, '#060710');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      var ambient = ctx.createRadialGradient(w * 0.5, h * 0.46, 0, w * 0.5, h * 0.46, Math.max(w, h) * 0.55);
      ambient.addColorStop(0, 'rgba(123, 92, 255, ' + (0.10 + bass * 0.12).toFixed(3) + ')');
      ambient.addColorStop(0.55, 'rgba(236, 72, 153, ' + (0.04 + bass * 0.06).toFixed(3) + ')');
      ambient.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = ambient;
      ctx.fillRect(0, 0, w, h);

      if (motionKind && motionKind !== 'breath' && motionKind !== 'none') {
        var synthArt = art || {
          hue: 265,
          blur: null,
          palette: [[167, 139, 250], [236, 72, 153], [56, 189, 248], [253, 224, 71]]
        };
        var t = now / 1000;
        var bar = 2 * this.barSeconds(take);
        var at = this._exportTime != null ? this._exportTime : t;
        var swell = (0.5 + 0.5 * Math.cos(2 * Math.PI * ((at % bar) / bar))) * (0.35 + bass * 0.65);
        var shift = Math.round(Math.sin(t * 0.05) * 45);
        var prevMotion = this._exportMotion;
        this._exportMotion = motionKind;
        this.drawArtMotion(ctx, w, h, now, synthArt, this.screenMiddle(w, h), swell, shift);
        this._exportMotion = prevMotion;
      }
    },

    renderKaraokeOverlay: function (ctx, w, h, now, curTime, take, forExport) {
      // Soft radial vignette for high-contrast stage focus
      var vig = ctx.createRadialGradient(w * 0.5, h * 0.48, Math.min(w, h) * 0.22, w * 0.5, h * 0.48, Math.max(w, h) * 0.78);
      vig.addColorStop(0, 'rgba(0, 0, 0, 0)');
      vig.addColorStop(1, 'rgba(0, 0, 0, 0.55)');
      ctx.fillStyle = vig;
      ctx.fillRect(0, 0, w, h);

      var bandH = Math.max(14, Math.min(26, h * 0.032));
      var stripTop = forExport ? (h - Math.max(76, h * 0.115)) : (h - 2 * bandH - 62);
      var topY = forExport ? Math.max(52, h * 0.075) : Math.max(86, h * 0.11);
      var stageH = Math.max(180, stripTop - topY - 16);
      var cx = w * 0.5;
      var stageMidY = topY + stageH * 0.52;

      // Empty / untimed state
      if (!this.hasTimings || !this.lyricsLines || !this.lyricsLines.length) {
        ctx.save();
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        var hasPlain = this.lyricsLines && this.lyricsLines.length > 0;
        var hasScore = Boolean(take && take.abc && String(take.abc).trim());
        var syncInfo = (take && take.id && this.syncCache) ? this.syncCache[take.id] : null;
        var isSyncing = Boolean(syncInfo && syncInfo.running);
        var msg = isSyncing
          ? trText('Syncing lyrics to audio… {pct}%', { pct: Math.max(0, Math.min(99, Math.round((Number(syncInfo.progress) || 0) * 100))) })
          : (hasPlain ? trText('No synced lyric timings for this take') : trText('No lyrics for this take'));
        var sub = isSyncing
          ? (syncInfo.stage ? trText(syncInfo.stage) : '')
          : ((hasPlain && !hasScore)
              ? (syncInfo && syncInfo.can_sync
                  ? trText('Click Sync to audio to align lyrics to the vocal')
                  : trText('This take has no score to sync lyrics to'))
              : '');
        var showMatchBtn = Boolean(!forExport && !isSyncing && hasPlain && hasScore);
        ctx.font = '600 ' + Math.round(clamp(w * 0.024, 18, 30)) + 'px system-ui, -apple-system, sans-serif';
        ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
        ctx.fillText(msg, cx, stageMidY - (sub || showMatchBtn ? 24 : 0));
        if (sub) {
          ctx.font = '500 ' + Math.round(clamp(w * 0.015, 13, 18)) + 'px system-ui, -apple-system, sans-serif';
          ctx.fillStyle = 'rgba(148, 163, 184, 0.85)';
          ctx.fillText(sub, cx, stageMidY + 18);
        }
        ctx.restore();
        if (!forExport) {
          this.updateKaraokeMatchButton();
          this.loadWaveStrip(take);
          this.drawWaveStrip(ctx, w, h, now);
        }
        return;
      }

      var state = computeKaraokeState(this.lyricsLines, curTime);
      var slotGap = clamp(stageH * 0.255, 80, 152);
      var baseSize = clamp(Math.min(w * 0.036, h * 0.056, slotGap * 0.42), 20, 50);
      var maxTextW = Math.min(w * 0.82, 1120);
      var slotYs = [stageMidY - slotGap, stageMidY, stageMidY + slotGap];

      // Section / phase pill near top of stage
      var badgeText = '';
      if (state.phase === 'intro') {
        badgeText = state.section || trText('Intro');
      } else if (state.phase === 'instrumental') {
        badgeText = state.section || trText('Instrumental');
      } else if (state.phase === 'outro') {
        badgeText = trText('Outro');
      } else if (state.section) {
        badgeText = state.section;
      }

      if (badgeText) {
        ctx.save();
        var pillFont = Math.round(clamp(baseSize * 0.34, 12, 16));
        ctx.font = '700 ' + pillFont + 'px system-ui, -apple-system, sans-serif';
        var label = String(badgeText).toUpperCase();
        var padX = 16;
        var pillW = ctx.measureText(label).width + padX * 2;
        var pillH = pillFont + 14;
        var pillY = topY + 14;
        drawRoundedRect(ctx, cx - pillW / 2, pillY, pillW, pillH, pillH / 2);
        ctx.fillStyle = state.phase === 'instrumental' ? 'rgba(123, 92, 255, 0.22)' : 'rgba(255, 255, 255, 0.09)';
        ctx.fill();
        ctx.strokeStyle = state.phase === 'instrumental' ? 'rgba(167, 139, 250, 0.45)' : 'rgba(255, 255, 255, 0.16)';
        ctx.lineWidth = 1;
        ctx.stroke();
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(241, 245, 249, 0.88)';
        ctx.fillText(label, cx, pillY + pillH / 2 + 0.5);
        ctx.restore();
      }

      // Instrumental break progress bar (when waiting > 5s for vocals to return)
      if (state.phase === 'instrumental' && typeof state.breakProgress === 'number') {
        ctx.save();
        var bBarW = Math.min(w * 0.32, 320);
        var bBarH = 4;
        var bBarY = topY + 56;
        drawRoundedRect(ctx, cx - bBarW / 2, bBarY, bBarW, bBarH, 2);
        ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
        ctx.fill();
        var fillW = Math.max(4, bBarW * clamp(state.breakProgress, 0, 1));
        drawRoundedRect(ctx, cx - bBarW / 2, bBarY, fillW, bBarH, 2);
        ctx.fillStyle = 'rgba(253, 224, 71, 0.78)';
        ctx.fill();
        ctx.restore();
      }

      // Outro title display once lyrics have faded
      if (state.phase === 'outro' && state.fade <= 0.02) {
        ctx.save();
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.font = '700 ' + Math.round(baseSize * 0.95) + 'px system-ui, -apple-system, sans-serif';
        ctx.fillStyle = 'rgba(248, 250, 252, 0.82)';
        ctx.fillText((take && take.title) || '', cx, stageMidY);
        ctx.restore();
        this.loadWaveStrip(take);
        this.drawWaveStrip(ctx, w, h, now);
        return;
      }

      // Lead-in countdown dots (4..3..2..1 in the final 4 seconds before vocal entry)
      if (state.countdown !== null && state.countdown > 0 && state.countdown <= 4.0) {
        ctx.save();
        var dots = 4;
        var remaining = Math.ceil(state.countdown);
        var frac = state.countdown - Math.floor(state.countdown);
        var dotSpacing = clamp(baseSize * 0.78, 22, 34);
        var dotBaseR = clamp(baseSize * 0.16, 4.5, 7.5);
        var leadY = slotYs[state.leadSlot || 0] - slotGap * 0.56;
        var startDotX = cx - ((dots - 1) * dotSpacing) / 2;
        for (var d = 0; d < dots; d++) {
          var lit = d < remaining;
          var isPulseDot = d === remaining - 1;
          var r = dotBaseR * (isPulseDot ? (1 + (1 - frac) * 0.35) : 1);
          ctx.beginPath();
          ctx.arc(startDotX + d * dotSpacing, leadY, r, 0, Math.PI * 2);
          if (lit) {
            ctx.fillStyle = '#fde047';
            ctx.shadowColor = 'rgba(253, 224, 71, 0.75)';
            ctx.shadowBlur = isPulseDot ? 16 : 8;
          } else {
            ctx.fillStyle = 'rgba(255, 255, 255, 0.18)';
            ctx.shadowBlur = 0;
          }
          ctx.fill();
        }
        ctx.restore();
      }

      // Draw the 3 fixed lyric slots
      var globalAlpha = typeof state.fade === 'number' ? clamp(state.fade, 0, 1) : 1;
      for (var s = 0; s < 3; s++) {
        var slot = state.slots[s];
        if (!slot || !slot.line || !slot.line.text) { continue; }
        var isAct = slot.state === 'active';
        var isNext = slot.state === 'next';
        var isPast = slot.state === 'past';
        var isCue = Boolean(slot.line.isCue);
        var glow = typeof slot.glow === 'number' ? clamp(slot.glow, 0, 1) : (isAct ? 1 : 0);
        var slotAlpha = typeof slot.alpha === 'number' ? clamp(slot.alpha, 0, 1) : 1;
        var effAlpha = globalAlpha * slotAlpha;
        if (effAlpha <= 0.01) { continue; }

        // Keep base layout font consistent across transitions and use sub-pixel canvas scaling so text never pops
        var fontSize = Math.round(baseSize * (isCue ? 0.88 : 1.0));
        var weight = (isAct || glow > 0.35) ? '800' : (isNext ? '600' : '500');
        var italic = isCue ? 'italic ' : '';
        var scaleFactor = isAct
          ? (0.96 + 0.12 * glow)
          : (isPast ? (0.94 + 0.14 * glow) : (isNext ? (0.96 + 0.12 * glow) : 0.88));
        var sy = slotYs[s];

        ctx.save();
        ctx.globalAlpha = effAlpha;
        ctx.translate(cx, sy);
        ctx.scale(scaleFactor, scaleFactor);
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        // Fit text within maxTextW (shrinking gently or wrapping cleanly to at most 2 sub-lines)
        var fitted = fitKaraokeText(ctx, slot.line.text, maxTextW / Math.max(1, scaleFactor), fontSize, weight, italic);
        var drawLines = fitted.lines;
        var drawSize = fitted.fontSize;
        var lineLeading = drawSize * 1.24;
        var totalTextH = drawLines.length * lineLeading;

        // Active line backdrop card + golden left accent bar (fades in smoothly as active arrives, dissolves as it cools)
        var cardGlow = isAct
          ? glow
          : (isPast ? clamp((glow - 0.12) / 0.88, 0, 1) : (isNext ? glow * 0.85 : 0));
        if (cardGlow > 0.01) {
          var cardPadX = clamp(drawSize * 0.85, 22, 40);
          var cardPadY = clamp(drawSize * 0.42, 14, 24);
          var cardW = Math.min((w * 0.90) / scaleFactor, Math.max(fitted.maxLineW + cardPadX * 2, Math.min(w * 0.44, 420)));
          var cardH = totalTextH + cardPadY * 2 + 8;
          var cardX = -cardW / 2;
          var cardY = -cardH / 2;

          ctx.save();
          ctx.globalAlpha = effAlpha * cardGlow;
          drawRoundedRect(ctx, cardX, cardY, cardW, cardH, 16);
          ctx.fillStyle = 'rgba(253, 224, 71, 0.10)';
          ctx.fill();
          ctx.strokeStyle = 'rgba(253, 224, 71, 0.30)';
          ctx.lineWidth = 1.5;
          ctx.stroke();

          // Left glowing accent strip
          drawRoundedRect(ctx, cardX + 6, cardY + 10, 4, cardH - 20, 2);
          ctx.fillStyle = '#fde047';
          ctx.shadowColor = 'rgba(253, 224, 71, 0.65)';
          ctx.shadowBlur = 10;
          ctx.fill();
          ctx.shadowBlur = 0;

          // Subtle whole-line progress bar along bottom edge of active card
          var prog = clamp(slot.progress || 0, 0, 1);
          var pBarW = cardW - 44;
          var pBarX = -pBarW / 2;
          var pBarY = cardY + cardH - 8;
          drawRoundedRect(ctx, pBarX, pBarY, pBarW, 3.5, 2);
          ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
          ctx.fill();
          if (prog > 0.005) {
            var pGrad = ctx.createLinearGradient(pBarX, 0, pBarX + pBarW, 0);
            pGrad.addColorStop(0, '#fde047');
            pGrad.addColorStop(1, '#fb923c');
            drawRoundedRect(ctx, pBarX, pBarY, Math.max(4, pBarW * prog), 3.5, 2);
            ctx.fillStyle = pGrad;
            ctx.fill();
          }
          ctx.restore();
        }

        // Small "UP NEXT" tag when the upcoming line has wrapped back up to the top slot
        if (isNext && s === 0 && state.slots[2] && (state.slots[2].state === 'active' || state.slots[2].state === 'past')) {
          var nextFont = Math.max(10, Math.round(baseSize * 0.28));
          ctx.font = '700 ' + nextFont + 'px system-ui, -apple-system, sans-serif';
          ctx.fillStyle = 'rgba(253, 224, 71, 0.78)';
          ctx.fillText(trText('UP NEXT'), 0, -totalTextH / 2 - nextFont * 1.15);
        }

        // Draw the text line(s)
        ctx.font = italic + weight + ' ' + drawSize + 'px system-ui, -apple-system, sans-serif';
        if (isAct || (isNext && glow > 0.01)) {
          // Smoothly warm up from crisp white (248, 250, 252, nextAlpha) into luminous gold (253, 224, 71, 1.0)
          var baseWhiteAlpha = state.phase === 'intro' || state.phase === 'instrumental' ? 0.78 : 0.92;
          var rWarm = Math.round(248 + (253 - 248) * glow);
          var gWarm = Math.round(250 + (224 - 250) * glow);
          var bWarm = Math.round(252 + (71 - 252) * glow);
          var aWarm = baseWhiteAlpha + (1.0 - baseWhiteAlpha) * glow;
          ctx.fillStyle = 'rgba(' + rWarm + ', ' + gWarm + ', ' + bWarm + ', ' + aWarm.toFixed(3) + ')';
          ctx.shadowColor = glow > 0.20
            ? 'rgba(250, 204, 21, ' + (0.45 * glow).toFixed(3) + ')'
            : 'rgba(0, 0, 0, 0.85)';
          ctx.shadowBlur = 10 + 8 * glow;
        } else if (isPast && glow > 0.01) {
          // Smoothly cool down from luminous gold (253, 224, 71, 1.0) to muted slate (148, 163, 184, 0.25)
          var rCol = Math.round(148 + (253 - 148) * glow);
          var gCol = Math.round(163 + (224 - 163) * glow);
          var bCol = Math.round(184 + (71 - 184) * glow);
          var aCol = 0.25 + 0.75 * glow;
          ctx.fillStyle = 'rgba(' + rCol + ', ' + gCol + ', ' + bCol + ', ' + aCol.toFixed(3) + ')';
          ctx.shadowColor = glow > 0.25
            ? 'rgba(250, 204, 21, ' + (0.45 * glow).toFixed(3) + ')'
            : 'rgba(0, 0, 0, 0.6)';
          ctx.shadowBlur = 6 + 12 * glow;
        } else if (isNext) {
          var nextAlpha = state.phase === 'intro' || state.phase === 'instrumental' ? 0.78 : 0.92;
          ctx.fillStyle = 'rgba(248, 250, 252, ' + nextAlpha + ')';
          ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
          ctx.shadowBlur = 10;
        } else if (isPast) {
          ctx.fillStyle = 'rgba(148, 163, 184, 0.25)';
          ctx.shadowColor = 'rgba(0, 0, 0, 0.6)';
          ctx.shadowBlur = 6;
        } else {
          var upAlpha = state.phase === 'intro' || state.phase === 'instrumental' ? 0.48 : 0.62;
          ctx.fillStyle = 'rgba(226, 232, 240, ' + upAlpha + ')';
          ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
          ctx.shadowBlur = 8;
        }

        var firstLineY = -((drawLines.length - 1) * lineLeading) / 2 - (cardGlow > 0.01 ? 2 * cardGlow : 0);
        for (var li = 0; li < drawLines.length; li++) {
          var ly = firstLineY + li * lineLeading;
          // Crisp dark outline behind bright text for legibility over any artwork
          var strokeStrength = isAct ? 1 : (isNext ? 0.9 : glow);
          if (strokeStrength > 0.1) {
            ctx.save();
            ctx.shadowBlur = 0;
            ctx.lineWidth = Math.max(2.5, drawSize * 0.08);
            ctx.lineJoin = 'round';
            ctx.strokeStyle = 'rgba(4, 6, 12, ' + (0.72 * strokeStrength).toFixed(3) + ')';
            ctx.strokeText(drawLines[li], 0, ly);
            ctx.restore();
          }
          ctx.fillText(drawLines[li], 0, ly);
        }
        ctx.restore();
      }

      // Bottom seekable waveform strip (live visualizer only)
      if (!forExport) {
        this.loadWaveStrip(take);
        this.drawWaveStrip(ctx, w, h, now);
      }
    },

    /* Offline Karaoke video frame renderer (used by karaoke-video.js).
       Draws the chosen background (backdrop / artwork / visualizer), the exact
       Karaoke 3-line lyrics stage, and the burned-in bottom title & countdown bar. */
    renderKaraokeExportFrame: function (ctx, w, h, frame, opts) {
      var curTime = frame.curTime || 0;
      var duration = Math.max(0.1, frame.duration || 0.1);
      var now = curTime * 1000;
      var take = this.currentTake;
      this._exporting = true;
      this._exportTime = curTime;
      this.dataFreq = frame.dataFreq;
      this.dataTime = frame.dataTime;
      this.bassEnergy = frame.bass || 0;
      this.midEnergy = frame.mid || 0;
      this.trebleEnergy = frame.treble || 0;
      this.beatDetected = Boolean(frame.beatDetected);
      this.beatImpulse = frame.beatImpulse || 0;
      this.lastTime = now;

      var bgType = (opts && opts.bgType) || 'backdrop';
      var backdrop = (opts && opts.backdrop) || 'dust';
      var visMode = (opts && opts.visualizer) || 'wave';
      var art = opts && opts.artScene ? opts.artScene : null;

      ctx.clearRect(0, 0, w, h);

      if (bgType === 'none') {
        ctx.fillStyle = '#000000';
        ctx.fillRect(0, 0, w, h);
      } else if (bgType === 'artwork' && art && art.ready) {
        var back = this.drawArtBackdrop(ctx, w, h, now, art, take);
        this._exportMotion = backdrop;
        this.drawArtMotion(ctx, w, h, now, art, this.screenMiddle(w, h), back.swell, back.shift);
        this._exportMotion = null;
        ctx.fillStyle = 'rgba(6, 7, 14, 0.50)';
        ctx.fillRect(0, 0, w, h);
      } else if (bgType === 'visualizer') {
        var prevMode = this.mode;
        this.mode = visMode;
        this._exportMotion = backdrop;
        switch (visMode) {
          case 'yeufonic': this.renderYeufonic(ctx, w, h, now); break;
          case 'aurora': this.renderAurora(ctx, w, h, now); break;
          case 'cosmic': this.renderCosmic(ctx, w, h, now); break;
          case 'kaleidoscope': this.renderKaleidoscope(ctx, w, h, now); break;
          case 'grid': this.renderGrid(ctx, w, h, now); break;
          case 'liquid': this.renderLiquid(ctx, w, h, now); break;
          case 'swarm': this.renderSwarm(ctx, w, h, now); break;
          case 'bars': this.renderBars(ctx, w, h, now); break;
          case 'wave':
          default: this.renderWave(ctx, w, h, now); break;
        }
        this._exportMotion = null;
        this.mode = prevMode;
        ctx.fillStyle = 'rgba(6, 7, 14, 0.44)';
        ctx.fillRect(0, 0, w, h);
      } else {
        this.drawKaraokeStageBackdrop(ctx, w, h, now, this.bassEnergy, take, backdrop, art && art.ready ? art : null);
      }

      this.renderKaraokeOverlay(ctx, w, h, now, curTime, take, true);
      this.drawKaraokeExportFooter(ctx, w, h, curTime, duration, take, opts || {});

      this._exporting = false;
      this._exportTime = null;
    },

    drawKaraokeExportFooter: function (ctx, w, h, curTime, duration, take, opts) {
      var showTitle = opts.showTitle !== false;
      var showTimer = opts.showTimer !== false;
      var frac = clamp(curTime / Math.max(0.1, duration), 0, 1);

      // Subtle dark footer gradient so burned-in text stays crisp over any scene
      if (showTitle || showTimer) {
        var fGrad = ctx.createLinearGradient(0, h - Math.max(88, h * 0.13), 0, h);
        fGrad.addColorStop(0, 'rgba(4, 6, 12, 0)');
        fGrad.addColorStop(1, 'rgba(4, 6, 12, 0.72)');
        ctx.fillStyle = fGrad;
        ctx.fillRect(0, h - Math.max(88, h * 0.13), w, Math.max(88, h * 0.13));
      }

      // Slim song progress bar along the bottom edge
      var barH = Math.max(4, Math.round(h * 0.0055));
      ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
      ctx.fillRect(0, h - barH, w, barH);
      if (frac > 0.001) {
        var bGrad = ctx.createLinearGradient(0, 0, w, 0);
        bGrad.addColorStop(0, '#a855f7');
        bGrad.addColorStop(0.65, '#ec4899');
        bGrad.addColorStop(1, '#fde047');
        ctx.fillStyle = bGrad;
        ctx.fillRect(0, h - barH, Math.max(2, w * frac), barH);
      }

      if (!showTitle && !showTimer) { return; }

      var padX = Math.round(clamp(w * 0.036, 28, 64));
      var textY = h - barH - Math.round(clamp(h * 0.036, 24, 42));
      var titleSize = Math.round(clamp(h * 0.028, 18, 32));
      var timerSize = Math.round(clamp(h * 0.027, 18, 30));

      ctx.save();
      ctx.textBaseline = 'middle';
      ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
      ctx.shadowBlur = 10;

      if (showTitle) {
        var title = (take && take.title) || '';
        if (title) {
          ctx.font = '600 ' + titleSize + 'px system-ui, -apple-system, sans-serif';
          ctx.fillStyle = 'rgba(241, 245, 249, 0.88)';
          ctx.textAlign = showTimer ? 'left' : 'center';
          var maxW = showTimer ? (w - padX * 2 - timerSize * 5.5) : (w - padX * 2);
          var drawn = title;
          while (drawn.length > 4 && ctx.measureText(drawn).width > maxW) {
            drawn = drawn.slice(0, -2) + '\u2026';
          }
          ctx.fillText(drawn, showTimer ? padX : w * 0.5, textY);
        }
      }

      if (showTimer) {
        var rem = Math.max(0, Math.ceil(duration - curTime));
        var mins = Math.floor(rem / 60);
        var secsRem = rem % 60;
        var label = '-' + mins + ':' + (secsRem < 10 ? '0' : '') + secsRem;
        var nearEnd = rem <= 15 && rem > 0;
        ctx.font = '700 ' + timerSize + 'px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
        ctx.textAlign = 'right';
        ctx.fillStyle = nearEnd ? '#fde047' : 'rgba(226, 232, 240, 0.86)';
        if (nearEnd) {
          ctx.shadowColor = 'rgba(253, 224, 71, 0.55)';
          ctx.shadowBlur = 14;
        }
        ctx.fillText(label, w - padX, textY);
      }
      ctx.restore();
    },

    /* ------------------------------------------------------------- Mini Player Backdrop */
    resizeMini: function () {
      var canvas = $('mini-vis');
      if (!canvas) { return; }
      var rect = canvas.getBoundingClientRect();
      var w = Math.max(200, Math.round(rect.width || canvas.clientWidth || window.innerWidth || 1200));
      var h = Math.max(30, Math.round(rect.height || canvas.clientHeight || 64));
      var dpr = backingScale(w, h);
      var targetW = Math.round(w * dpr);
      var targetH = Math.round(h * dpr);
      if (canvas.width !== targetW || canvas.height !== targetH) {
        canvas.width = targetW;
        canvas.height = targetH;
      }
    },

    startMini: function () {
      if (this.miniAnimId) { return; }
      this.resizeMini();
      var self = this;
      var clock = {};
      function loop(now) {
        // Not while the full-screen visualizer covers the player.
        if (!self.isOpen && paintDue(clock, now)) { self.renderMiniFrame(now); }
        // Only while something plays and it is on: left running, it cleared its canvas sixty times a second with
        // nothing playing, and the whole page was composited again every frame.  Play starts it again.
        var audio = $('audio');
        if (!self.miniEnabled || !audio || audio.paused || audio.ended) {
          self.renderMiniFrame(now);      // cleared, once
          self.miniAnimId = null;
          return;
        }
        self.miniAnimId = requestAnimationFrame(loop);
      }
      this.miniAnimId = requestAnimationFrame(loop);
    },

    stopMini: function () {
      if (this.miniAnimId) {
        cancelAnimationFrame(this.miniAnimId);
        this.miniAnimId = null;
      }
      var canvas = $('mini-vis');
      if (canvas) {
        var ctx = canvas.getContext('2d');
        if (ctx) {
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
      }
    },

    renderMiniFrame: function (now) {
      var canvas = $('mini-vis');
      if (!canvas || !this.miniEnabled) {
        if (canvas) {
          var c = canvas.getContext('2d');
          if (c) {
            c.setTransform(1, 0, 0, 1, 0, 0);
            c.clearRect(0, 0, canvas.width, canvas.height);
          }
        }
        return;
      }

      var rect = canvas.getBoundingClientRect();
      var w = Math.max(200, Math.round(rect.width || canvas.clientWidth || window.innerWidth || 1200));
      var h = Math.max(30, Math.round(rect.height || canvas.clientHeight || 64));
      var dpr = backingScale(w, h);
      var targetW = Math.round(w * dpr);
      var targetH = Math.round(h * dpr);
      if (canvas.width !== targetW || canvas.height !== targetH) {
        canvas.width = targetW;
        canvas.height = targetH;
      }

      var ctx = canvas.getContext('2d');
      if (!ctx) { return; }

      // Clear the physical canvas buffer completely in untransformed device pixels
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      var audio = $('audio');
      var isPlaying = audio && !audio.paused && !audio.ended;
      if (!isPlaying) {
        return;
      }

      if (!this.analyser) {
        this.ensureAudioNode();
      }
      this.updateAudioMetrics();

      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      // Render smooth ambient audio-reactive wave across the full width of the player
      var points = Math.max(120, Math.floor(w / 8));
      var step = w / points;
      var cy = h * 0.5;
      var time = now * 0.002;
      var timeData = this.dataTime;
      var timeLen = timeData ? timeData.length : 0;
      var bass = this.bassEnergy || 0;

      // Primary flowing ribbon across full player width
      ctx.beginPath();
      for (var i = 0; i <= points; i++) {
        var x = i * step;
        var audioSample = 0;
        if (timeLen > 0) {
          var sIdx = Math.floor((i / points) * timeLen);
          audioSample = ((timeData[sIdx] - 128) / 128) * (h * 0.28);
        }
        var waveY = Math.sin(x * 0.015 + time) * (h * 0.14 * (1.0 + bass * 1.3)) + audioSample;
        var y = cy + waveY;
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }

      var grad = ctx.createLinearGradient(0, 0, w, 0);
      grad.addColorStop(0, 'rgba(56, 189, 248, 0.40)');
      grad.addColorStop(0.5, 'rgba(168, 85, 247, 0.55)');
      grad.addColorStop(1, 'rgba(236, 72, 153, 0.40)');

      ctx.strokeStyle = grad;
      ctx.lineWidth = 2.0;
      ctx.shadowColor = 'rgba(168, 85, 247, 0.5)';
      ctx.shadowBlur = 8;
      ctx.stroke();

      // Secondary subtle harmonic counter-wave for rich depth
      ctx.beginPath();
      for (var j = 0; j <= points; j++) {
        var x2 = j * step;
        var audioSample2 = 0;
        if (timeLen > 0) {
          var sIdx2 = Math.floor(((points - j) / points) * timeLen);
          audioSample2 = ((timeData[sIdx2] - 128) / 128) * (h * 0.18);
        }
        var waveY2 = Math.sin(x2 * 0.022 - time * 0.8) * (h * 0.10 * (1.0 + bass)) + audioSample2;
        var y2 = cy + waveY2;
        if (j === 0) {
          ctx.moveTo(x2, y2);
        } else {
          ctx.lineTo(x2, y2);
        }
      }

      var grad2 = ctx.createLinearGradient(0, 0, w, 0);
      grad2.addColorStop(0, 'rgba(168, 85, 247, 0.20)');
      grad2.addColorStop(0.5, 'rgba(56, 189, 248, 0.35)');
      grad2.addColorStop(1, 'rgba(168, 85, 247, 0.20)');

      ctx.strokeStyle = grad2;
      ctx.lineWidth = 1.2;
      ctx.shadowColor = 'rgba(56, 189, 248, 0.4)';
      ctx.shadowBlur = 6;
      ctx.stroke();

      ctx.shadowBlur = 0;
    }
  };

  /* ------------------------------------------------------------- Karaoke Lyric Timing & Paging Helpers */
  function normalizeLyricWord(str) {
    return String(str || '')
      .toLowerCase()
      .replace(/[^a-z0-9\u00C0-\u024F\u0400-\u04FF\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]+/g, '');
  }

  function editDistLe1(a, b) {
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > 1) { return false; }
    var i = 0, j = 0, diffs = 0;
    while (i < la && j < lb) {
      if (a.charAt(i) === b.charAt(j)) {
        i++; j++;
      } else {
        diffs++;
        if (diffs > 1) { return false; }
        if (la > lb) { i++; }
        else if (lb > la) { j++; }
        else { i++; j++; }
      }
    }
    return diffs + (la - i) + (lb - j) <= 1;
  }

  function wordMatchScore(a, b) {
    if (!a || !b) { return -2; }
    if (a === b) { return 5; }
    if (a.length >= 3 && b.length >= 3 && (a.indexOf(b) === 0 || b.indexOf(a) === 0)) { return 3; }
    if (a.length >= 4 && b.length >= 4 && editDistLe1(a, b)) { return 2; }
    return -3;
  }

  function extractAbcWords(model) {
    if (!model || !model.notes || !model.notes.length) {
      return { words: [], vocalNotes: [] };
    }
    var rawVocal = model.notes.filter(function (n) { return n.voice === 'Vocal'; });
    rawVocal.sort(function (a, b) {
      if (a.startTick !== b.startTick) { return a.startTick - b.startTick; }
      return (b.durationTicks || 0) - (a.durationTicks || 0);
    });
    // Collapse simultaneous chord notes at the same startTick into one vocal event
    var vocalNotes = [];
    for (var i = 0; i < rawVocal.length; i++) {
      var rn = rawVocal[i];
      var last = vocalNotes.length ? vocalNotes[vocalNotes.length - 1] : null;
      if (last && last.startTick === rn.startTick) {
        if (!last.lyric && rn.lyric) { last.lyric = rn.lyric; }
        if ((rn.durationTicks || 0) > last.durationTicks) { last.durationTicks = rn.durationTicks; }
      } else {
        vocalNotes.push({
          startTick: rn.startTick,
          durationTicks: rn.durationTicks || 1,
          lyric: rn.lyric || ''
        });
      }
    }

    var words = [];
    var pendingHyphen = false;
    for (var vi = 0; vi < vocalNotes.length; vi++) {
      var note = vocalNotes[vi];
      var tok = String(note.lyric || '').trim();
      if (!tok) { continue; }
      var joinsNext = /-$/.test(tok);
      var clean = tok.replace(/^-+|-+$/g, '');
      if (!clean) {
        if (joinsNext) { pendingHyphen = true; }
        continue;
      }
      var endTick = note.startTick + note.durationTicks;
      if (pendingHyphen && words.length) {
        var prev = words[words.length - 1];
        prev.text += clean;
        prev.norm = normalizeLyricWord(prev.text);
        prev.endTick = Math.max(prev.endTick, endTick);
        prev.lastNoteIdx = vi;
      } else {
        words.push({
          text: clean,
          norm: normalizeLyricWord(clean),
          startTick: note.startTick,
          endTick: endTick,
          firstNoteIdx: vi,
          lastNoteIdx: vi
        });
      }
      pendingHyphen = joinsNext;
    }
    return { words: words, vocalNotes: vocalNotes };
  }

  function extendLineEndTick(lastNoteIdx, endTick, vocalNotes, maxTick, maxGapTicks) {
    var curEnd = endTick;
    for (var idx = lastNoteIdx + 1; idx < vocalNotes.length; idx++) {
      var vn = vocalNotes[idx];
      if (vn.lyric && String(vn.lyric).trim()) { break; }
      if (maxTick !== null && vn.startTick >= maxTick) { break; }
      if (vn.startTick - curEnd > maxGapTicks) { break; }
      var nextEnd = vn.startTick + vn.durationTicks;
      if (maxTick !== null && nextEnd > maxTick) { nextEnd = maxTick; }
      if (nextEnd > curEnd) { curEnd = nextEnd; }
    }
    return curEnd;
  }

  function buildScoreTimeMap(model, timing, skipLead, opts) {
    if (!model) { return null; }
    var builder = (opts && opts.buildTimeMap) ||
      (window && window.PianoRoll && typeof window.PianoRoll.buildTimeMap === 'function' ? window.PianoRoll.buildTimeMap : null) ||
      (window && typeof window.buildTimeMap === 'function' ? window.buildTimeMap : null);
    if (builder) {
      return builder(model, timing, skipLead !== false);
    }
    // Minimal tempo-based fallback when PianoRoll is unavailable
    var ticksPerBeat = Math.max(1, Math.round((model.unitLength || 16) / 4));
    var secondsPerTick = (60 / (model.bpm || 120)) / ticksPerBeat;
    var ticksPerBar = model.ticksPerBar || 16;
    var firstTick = Infinity;
    for (var i = 0; i < (model.notes || []).length; i++) {
      firstTick = Math.min(firstTick, model.notes[i].startTick);
    }
    if (!isFinite(firstTick)) { firstTick = 0; }
    var lead = skipLead !== false ? Math.floor(firstTick / ticksPerBar) * ticksPerBar : 0;
    return {
      toAudio: function (tick) { return (tick - lead) * secondsPerTick; },
      toTick: function (sec) { return sec / secondsPerTick + lead; }
    };
  }

  function applyTimeMapToLines(lines, map) {
    if (!lines || !lines.length || !map) { return; }
    var singIndices = [];
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i];
      if (typeof l.startTick === 'number') {
        l.startTime = Math.max(0, map.toAudio(l.startTick));
        var rawEnd = typeof l.endTick === 'number' ? map.toAudio(l.endTick) : (l.startTime + 2.0);
        l.endTime = Math.max(l.startTime + 0.35, rawEnd);
        if (!l.isSection) { singIndices.push(i); }
      }
    }
    // Prevent adjacent singable lines from overlapping
    for (var s = 0; s < singIndices.length - 1; s++) {
      var cur = lines[singIndices[s]];
      var nxt = lines[singIndices[s + 1]];
      if (cur.endTime > nxt.startTime) {
        cur.endTime = Math.max(cur.startTime + 0.2, nxt.startTime);
      }
    }
    // Keep section header timings anchored to their first sung line
    for (var k = 0; k < lines.length; k++) {
      if (lines[k].isSection) {
        var nextSing = null;
        for (var j = k + 1; j < lines.length; j++) {
          if (!lines[j].isSection && typeof lines[j].startTime === 'number') {
            nextSing = lines[j];
            break;
          }
        }
        if (nextSing) {
          lines[k].startTime = Math.max(0, nextSing.startTime - 0.5);
          lines[k].endTime = nextSing.endTime;
        }
      }
    }
  }

  function formatSectionLabel(raw) {
    var s = String(raw || '').replace(/^%+/, '').trim();
    if (!s) { return ''; }
    return s.charAt(0).toUpperCase() + s.slice(1);
  }

  function groupAbcWordsIntoLines(words, vocalNotes, model) {
    var ticksPerBar = (model && model.ticksPerBar) || 16;
    var restBreakTicks = Math.max(2, Math.round(ticksPerBar * 0.5));
    var secTicks = {};
    var secList = (model && model.sections) || [];
    for (var si = 0; si < secList.length; si++) {
      var bIdx = secList[si].barIndex || 0;
      secTicks[bIdx * ticksPerBar] = formatSectionLabel(secList[si].text);
    }

    var out = [];
    var lineId = 0;
    var curWords = [];
    var curSection = '';

    function flush() {
      if (!curWords.length) { return; }
      var first = curWords[0];
      var last = curWords[curWords.length - 1];
      out.push({
        id: lineId++,
        text: curWords.map(function (w) { return w.text; }).join(' '),
        isSection: false,
        isCue: /^\(.*\)$/.test(curWords.map(function (w) { return w.text; }).join(' ')),
        section: curSection,
        startTick: first.startTick,
        endTick: last.endTick,
        _lastNoteIdx: last.lastNoteIdx
      });
      curWords = [];
    }

    for (var i = 0; i < words.length; i++) {
      var w = words[i];
      // Check if a section marker sits between previous word and this word
      var prevEnd = curWords.length ? curWords[curWords.length - 1].endTick : -1;
      for (var sj = 0; sj < secList.length; sj++) {
        var st = (secList[sj].barIndex || 0) * ticksPerBar;
        if (st > prevEnd && st <= w.startTick) {
          flush();
          var lbl = formatSectionLabel(secList[sj].text);
          if (lbl) {
            curSection = lbl;
            out.push({ id: lineId++, text: lbl, isSection: true, isCue: false, section: lbl, startTick: st, endTick: st + ticksPerBar });
          }
        }
      }
      if (curWords.length) {
        var prev = curWords[curWords.length - 1];
        var gap = w.startTick - prev.endTick;
        var spanBars = (w.startTick - curWords[0].startTick) / ticksPerBar;
        if (gap >= restBreakTicks || curWords.length >= 10 || (curWords.length >= 7 && spanBars >= 2)) {
          flush();
        }
      }
      curWords.push(w);
    }
    flush();

    var singOnly = out.filter(function (l) { return !l.isSection; });
    for (var k = 0; k < singOnly.length; k++) {
      var nxtStart = k + 1 < singOnly.length ? singOnly[k + 1].startTick : null;
      singOnly[k].endTick = extendLineEndTick(singOnly[k]._lastNoteIdx, singOnly[k].endTick, vocalNotes, nxtStart, ticksPerBar);
      delete singOnly[k]._lastNoteIdx;
    }
    return out;
  }

  function alignLyricsLinesToAbcWords(lyricsText, words, vocalNotes, model) {
    var raw = String(lyricsText || '').split(/\r?\n/);
    var entries = [];
    var curSec = '';
    for (var i = 0; i < raw.length; i++) {
      var plain = raw[i].trim();
      if (!plain || plain.charAt(0) === '%') { continue; }
      var sm = plain.match(/^\[(.*)\]$/);
      if (sm) {
        curSec = sm[1].trim();
        entries.push({ isSection: true, text: curSec, section: curSec });
      } else {
        var parts = plain.split(/\s+/).map(normalizeLyricWord).filter(Boolean);
        entries.push({
          isSection: false,
          isCue: /^\(.*\)$/.test(plain),
          text: plain,
          section: curSec,
          tokens: parts
        });
      }
    }

    var flat = [];
    var lyricLineCount = 0;
    for (var e = 0; e < entries.length; e++) {
      if (entries[e].isSection) { continue; }
      lyricLineCount++;
      for (var tIdx = 0; tIdx < entries[e].tokens.length; tIdx++) {
        flat.push({ entryIdx: e, norm: entries[e].tokens[tIdx] });
      }
    }
    if (!flat.length || !words.length) { return null; }

    var K = flat.length;
    var M = words.length;
    var cols = M + 1;
    // Needleman-Wunsch monotonic alignment in flat typed arrays (fast even for 1000-word songs)
    var dp = new Int32Array((K + 1) * cols);
    var dir = new Uint8Array((K + 1) * cols); // 1 = diag, 2 = up (skip lyric), 3 = left (skip abc)
    var GAP = -1;
    for (var r = 1; r <= K; r++) { dp[r * cols] = r * GAP; dir[r * cols] = 2; }
    for (var c = 1; c <= M; c++) { dp[c] = c * GAP; dir[c] = 3; }

    for (var ri = 1; ri <= K; ri++) {
      var a = flat[ri - 1].norm;
      var rowOff = ri * cols;
      var prevOff = (ri - 1) * cols;
      for (var ci = 1; ci <= M; ci++) {
        var diag = dp[prevOff + ci - 1] + wordMatchScore(a, words[ci - 1].norm);
        var up = dp[prevOff + ci] + GAP;
        var left = dp[rowOff + ci - 1] + GAP;
        if (diag >= up && diag >= left) {
          dp[rowOff + ci] = diag;
          dir[rowOff + ci] = 1;
        } else if (up >= left) {
          dp[rowOff + ci] = up;
          dir[rowOff + ci] = 2;
        } else {
          dp[rowOff + ci] = left;
          dir[rowOff + ci] = 3;
        }
      }
    }

    // Traceback
    var perEntry = {};
    var ti = K, wi = M;
    while (ti > 0 || wi > 0) {
      var d = dir[ti * cols + wi];
      if (d === 1 && ti > 0 && wi > 0) {
        if (wordMatchScore(flat[ti - 1].norm, words[wi - 1].norm) > 0) {
          var eIdx = flat[ti - 1].entryIdx;
          if (!perEntry[eIdx]) { perEntry[eIdx] = []; }
          perEntry[eIdx].push(wi - 1);
        }
        ti--; wi--;
      } else if (d === 2 && ti > 0) {
        ti--;
      } else if (wi > 0) {
        wi--;
      } else {
        break;
      }
    }

    var ticksPerBar = (model && model.ticksPerBar) || 16;
    var spans = {};
    var matchedLines = 0;

    for (var ei = 0; ei < entries.length; ei++) {
      if (entries[ei].isSection) { continue; }
      var hits = perEntry[ei];
      if (!hits || !hits.length) { continue; }
      hits.sort(function (x, y) { return x - y; });
      var tokCount = entries[ei].tokens.length;
      if (tokCount >= 4 && hits.length < 2) { continue; }
      // Trim isolated edge outliers separated by > 6 bars from the next matched token in the same line
      while (hits.length >= 3 && (words[hits[1]].startTick - words[hits[0]].startTick) > ticksPerBar * 6) {
        hits.shift();
      }
      while (hits.length >= 3 && (words[hits[hits.length - 1]].startTick - words[hits[hits.length - 2]].startTick) > ticksPerBar * 6) {
        hits.pop();
      }
      spans[ei] = { firstW: hits[0], lastW: hits[hits.length - 1] };
      matchedLines++;
    }

    if (lyricLineCount > 0 && (matchedLines / lyricLineCount) < 0.45) {
      return null;
    }

    // Recover any unmatched lyric line that sits strictly between two matched lines with leftover ABC words
    var singEntryIndices = [];
    for (var se = 0; se < entries.length; se++) {
      if (!entries[se].isSection) { singEntryIndices.push(se); }
    }
    for (var si = 0; si < singEntryIndices.length; si++) {
      var curE = singEntryIndices[si];
      if (spans[curE]) { continue; }
      var prevW = -1;
      for (var pb = si - 1; pb >= 0; pb--) {
        if (spans[singEntryIndices[pb]]) { prevW = spans[singEntryIndices[pb]].lastW; break; }
      }
      var nextW = M;
      var runEnd = si;
      while (runEnd + 1 < singEntryIndices.length && !spans[singEntryIndices[runEnd + 1]]) {
        runEnd++;
      }
      if (runEnd + 1 < singEntryIndices.length && spans[singEntryIndices[runEnd + 1]]) {
        nextW = spans[singEntryIndices[runEnd + 1]].firstW;
      }
      var availStart = prevW + 1;
      var availEnd = nextW - 1;
      var runLen = runEnd - si + 1;
      if (availEnd >= availStart) {
        var availCount = availEnd - availStart + 1;
        for (var rk = 0; rk < runLen; rk++) {
          var subA = availStart + Math.floor((rk * availCount) / runLen);
          var subB = availStart + Math.max(subA - availStart, Math.floor(((rk + 1) * availCount) / runLen) - 1);
          if (subA <= availEnd) {
            spans[singEntryIndices[si + rk]] = { firstW: subA, lastW: Math.min(availEnd, subB) };
          }
        }
      }
      si = runEnd;
    }

    // Build ordered output with section markers and melisma-extended line endTicks
    var out = [];
    var idSeq = 0;
    var pendingSection = null;
    for (var oi = 0; oi < entries.length; oi++) {
      var ent = entries[oi];
      if (ent.isSection) {
        pendingSection = ent.text;
        continue;
      }
      var sp = spans[oi];
      if (!sp) { continue; }
      if (pendingSection) {
        out.push({
          id: idSeq++,
          text: pendingSection,
          isSection: true,
          isCue: false,
          section: pendingSection,
          startTick: words[sp.firstW].startTick,
          endTick: words[sp.lastW].endTick
        });
        pendingSection = null;
      }
      out.push({
        id: idSeq++,
        text: ent.text,
        isSection: false,
        isCue: ent.isCue,
        section: ent.section,
        startTick: words[sp.firstW].startTick,
        endTick: words[sp.lastW].endTick,
        _lastNoteIdx: words[sp.lastW].lastNoteIdx
      });
    }

    var singOut = out.filter(function (l) { return !l.isSection; });
    for (var sIdx = 0; sIdx < singOut.length; sIdx++) {
      var nextStartTick = sIdx + 1 < singOut.length ? singOut[sIdx + 1].startTick : null;
      singOut[sIdx].endTick = extendLineEndTick(
        singOut[sIdx]._lastNoteIdx, singOut[sIdx].endTick, vocalNotes, nextStartTick, ticksPerBar
      );
      delete singOut[sIdx]._lastNoteIdx;
    }
    return out;
  }

  function buildTimedLyricsFromAbc(abcText, lyricsText, timing, opts) {
    if (!abcText) { return null; }
    var parser = (opts && opts.parseAbc) || (window && typeof window.parseAbc === 'function' ? window.parseAbc : null);
    if (!parser) { return null; }
    var model = parser(abcText);
    var extracted = extractAbcWords(model);
    if (!extracted.words.length) { return null; }

    var lines = null;
    if (lyricsText && String(lyricsText).trim()) {
      lines = alignLyricsLinesToAbcWords(lyricsText, extracted.words, extracted.vocalNotes, model);
    }
    if (!lines || !lines.length) {
      lines = groupAbcWordsIntoLines(extracted.words, extracted.vocalNotes, model);
    }
    if (!lines || !lines.length) { return null; }

    var map = buildScoreTimeMap(model, timing, true, opts);
    applyTimeMapToLines(lines, map);
    return { model: model, lines: lines };
  }

  var KARAOKE_BREAK_GAP = 6.0;
  var KARAOKE_ACTIVE_LINGER = 0.75;      // extra hold past endTime for held final syllables
  var KARAOKE_BLOCK_LINGER = 0.90;       // hold at end of a verse/chorus before fading into a break or outro
  var KARAOKE_ANTICIPATE_SEC = 0.18;     // gentle warm-up just before a line starts so beat 1 never feels late
  var KARAOKE_FADE_IN_SEC = 0.30;        // smooth finish of the active highlight bloom after startTime
  var KARAOKE_SWAP_IN_SEC = 0.65;        // gentle fade-in when a new upcoming line enters a replaced slot
  var KARAOKE_FADE_SEC = 1.25;           // smooth active-to-past cool-down duration
  var KARAOKE_BREAK_FADE_OUT = 1.50;     // dissolve duration at end of a vocal block before an instrumental break
  var KARAOKE_BREAK_FADE_IN = 0.75;      // smooth fade-in of next block's preview lines during a break
  var KARAOKE_OUTRO_FADE = 2.20;         // smooth fade-out at the end of the song
  var KARAOKE_COUNTDOWN_SEC = 4.0;

  function computeKaraokeState(lines, currentTime) {
    var sing = [];
    for (var i = 0; i < (lines || []).length; i++) {
      var l = lines[i];
      if (!l.isSection && typeof l.startTime === 'number' && isFinite(l.startTime)) {
        sing.push(l);
      }
    }
    if (!sing.length) {
      return { empty: true, phase: 'empty', slots: [null, null, null], countdown: null, leadSlot: 0, section: '', fade: 1 };
    }

    var t = Math.max(0, isFinite(currentTime) ? currentTime : 0);

    // Split into contiguous vocal blocks whenever an instrumental gap exceeds KARAOKE_BREAK_GAP
    var blocks = [];
    var bStart = 0;
    for (var k = 1; k < sing.length; k++) {
      if (sing[k].startTime - sing[k - 1].endTime > KARAOKE_BREAK_GAP) {
        blocks.push({ start: bStart, end: k - 1 });
        bStart = k;
      }
    }
    blocks.push({ start: bStart, end: sing.length - 1 });

    function activeBloomGlow(line) {
      var rampStart = line.startTime - KARAOKE_ANTICIPATE_SEC;
      var dur = Math.max(0.2, line.endTime - line.startTime);
      var post = Math.min(KARAOKE_FADE_IN_SEC, dur * 0.45);
      var total = KARAOKE_ANTICIPATE_SEC + post;
      if (t <= rampStart) { return 0; }
      if (t >= line.startTime + post) { return 1; }
      var u = clamp((t - rampStart) / Math.max(0.05, total), 0, 1);
      return 1 - Math.pow(1 - u, 1.8);
    }

    function previewSlots(blk, alpha) {
      var a = alpha === undefined ? 1 : clamp(alpha, 0, 1);
      return [
        blk.start <= blk.end ? { line: sing[blk.start], state: 'next', progress: 0, glow: activeBloomGlow(sing[blk.start]), alpha: a } : null,
        blk.start + 1 <= blk.end ? { line: sing[blk.start + 1], state: 'upcoming', progress: 0, glow: 0, alpha: a } : null,
        blk.start + 2 <= blk.end ? { line: sing[blk.start + 2], state: 'upcoming', progress: 0, glow: 0, alpha: a } : null
      ];
    }

    function lineActiveEnd(idx, blk) {
      var l = sing[idx];
      if (idx < blk.end) {
        var nxtStart = sing[idx + 1].startTime;
        return Math.min(Math.max(l.endTime, nxtStart - 0.05), l.endTime + KARAOKE_ACTIVE_LINGER);
      }
      return l.endTime + KARAOKE_BLOCK_LINGER;
    }

    function pastGlow(idx, blk) {
      var endAt = lineActiveEnd(idx, blk);
      var elapsed = Math.max(0, t - endAt);
      if (elapsed >= KARAOKE_FADE_SEC) { return 0; }
      return Math.pow(1 - elapsed / KARAOKE_FADE_SEC, 1.5);
    }

    // 1. Before the very first vocal block (Intro / lead-in)
    var firstBlk = blocks[0];
    var firstStart = sing[firstBlk.start].startTime;
    if (t < firstStart) {
      var untilFirst = firstStart - t;
      return {
        empty: false,
        phase: untilFirst > 5.0 ? 'intro' : 'leadin',
        slots: previewSlots(firstBlk, 1),
        countdown: untilFirst <= KARAOKE_COUNTDOWN_SEC ? untilFirst : null,
        leadSlot: 0,
        section: sing[firstBlk.start].section || '',
        fade: 1
      };
    }

    // 2. Check each block and any instrumental gap following it
    for (var bi = 0; bi < blocks.length; bi++) {
      var blk = blocks[bi];
      var blkStart = sing[blk.start].startTime;
      var blkEnd = sing[blk.end].endTime;
      var nextBlk = bi + 1 < blocks.length ? blocks[bi + 1] : null;
      var nextStart = nextBlk ? sing[nextBlk.start].startTime : Infinity;
      var breakLen = nextBlk ? Math.max(0, nextStart - blkEnd) : Infinity;
      var blockLinger = nextBlk ? Math.min(KARAOKE_BLOCK_LINGER, Math.max(0.25, breakLen * 0.14)) : KARAOKE_BLOCK_LINGER;
      var breakFadeOut = nextBlk ? Math.min(KARAOKE_BREAK_FADE_OUT, Math.max(0.5, breakLen - blockLinger - KARAOKE_COUNTDOWN_SEC)) : 0;
      var blockFinishAt = blkEnd + blockLinger + breakFadeOut;

      // Active inside this block (including linger tail and smooth dissolve before an instrumental break)
      if (t >= blkStart && t < Math.min(nextStart, blockFinishAt)) {
        var activeK = blk.start;
        for (var idx = blk.start; idx <= blk.end; idx++) {
          if (t >= sing[idx].startTime) {
            activeK = idx;
          } else {
            break;
          }
        }
        var curEndAt = activeK < blk.end ? lineActiveEnd(activeK, blk) : (blkEnd + blockLinger);
        var inGap = t >= curEndAt;
        var j = activeK - blk.start;
        var slots = [null, null, null];
        var blockFade = 1;

        if (!inGap) {
          var curL = sing[activeK];
          // Pace the progress bar across the full active window up to fade-out so it reaches the end as the line fades
          var dur = Math.max(0.2, curEndAt - curL.startTime);
          var enterAlpha = j >= 2 ? clamp((t - curL.startTime) / KARAOKE_SWAP_IN_SEC, 0, 1) : 1;
          slots[j % 3] = { line: curL, state: 'active', progress: clamp((t - curL.startTime) / dur, 0, 1), glow: activeBloomGlow(curL), alpha: 1 };
          if (activeK + 1 <= blk.end) {
            var nxtL = sing[activeK + 1];
            slots[(j + 1) % 3] = { line: nxtL, state: 'next', progress: 0, glow: activeBloomGlow(nxtL), alpha: enterAlpha };
          }
          if (j === 0) {
            if (activeK + 2 <= blk.end) {
              slots[2] = { line: sing[activeK + 2], state: 'upcoming', progress: 0, glow: 0, alpha: 1 };
            }
          } else {
            slots[(j + 2) % 3] = { line: sing[activeK - 1], state: 'past', progress: 1, glow: pastGlow(activeK - 1, blk), alpha: 1 };
          }
        } else if (activeK === blk.end && nextBlk) {
          // End of block dissolving smoothly into an instrumental break
          var fadeElapsed = Math.max(0, t - curEndAt);
          var remain = breakFadeOut > 0 ? clamp(1 - fadeElapsed / breakFadeOut, 0, 1) : 0;
          blockFade = Math.pow(remain, 1.35);
          slots[j % 3] = { line: sing[activeK], state: 'past', progress: 1, glow: Math.pow(remain, 1.2), alpha: 1 };
          if (j >= 1) {
            slots[(j + 2) % 3] = { line: sing[activeK - 1], state: 'past', progress: 1, glow: 0, alpha: 1 };
          }
        } else {
          // Short pause right after activeK finished (within the same block): cool down smoothly
          var curGlow = pastGlow(activeK, blk);
          var swapAlpha = clamp((t - curEndAt) / KARAOKE_SWAP_IN_SEC, 0, 1);
          slots[j % 3] = { line: sing[activeK], state: 'past', progress: 1, glow: curGlow, alpha: 1 };
          if (activeK + 1 <= blk.end) {
            var upcomingNext = sing[activeK + 1];
            slots[(j + 1) % 3] = { line: upcomingNext, state: 'next', progress: 0, glow: activeBloomGlow(upcomingNext), alpha: 1 };
          }
          if (activeK + 2 <= blk.end) {
            slots[(j + 2) % 3] = { line: sing[activeK + 2], state: 'upcoming', progress: 0, glow: 0, alpha: j >= 1 ? swapAlpha : 1 };
          } else if (j >= 1) {
            slots[(j + 2) % 3] = { line: sing[activeK - 1], state: 'past', progress: 1, glow: pastGlow(activeK - 1, blk), alpha: 1 };
          }
        }
        return {
          empty: false,
          phase: 'singing',
          activeIndex: activeK,
          slots: slots,
          countdown: null,
          leadSlot: (j + 1) % 3,
          section: sing[activeK].section || '',
          fade: blockFade
        };
      }

      // Instrumental break between this block and the next block
      if (nextBlk && t >= blockFinishAt && t < nextStart) {
        var untilNext = nextStart - t;
        var breakDur = Math.max(1, nextStart - blkEnd);
        var previewIn = clamp((t - blockFinishAt) / KARAOKE_BREAK_FADE_IN, 0, 1);
        return {
          empty: false,
          phase: untilNext > 5.0 ? 'instrumental' : 'leadin',
          slots: previewSlots(nextBlk, previewIn),
          countdown: untilNext <= KARAOKE_COUNTDOWN_SEC ? untilNext : null,
          leadSlot: 0,
          breakProgress: clamp((t - blkEnd) / breakDur, 0, 1),
          section: sing[nextBlk.start].section || '',
          fade: 1
        };
      }
    }

    // 3. Outro after final vocal block: smooth warm dissolve instead of abrupt cut
    var lastBlk = blocks[blocks.length - 1];
    var lastEnd = sing[lastBlk.end].endTime;
    var sinceEnd = Math.max(0, t - (lastEnd + KARAOKE_BLOCK_LINGER));
    var remainOutro = clamp(1 - sinceEnd / KARAOKE_OUTRO_FADE, 0, 1);
    var fade = Math.pow(remainOutro, 1.35);
    var lastJ = lastBlk.end - lastBlk.start;
    var outroSlots = [null, null, null];
    outroSlots[lastJ % 3] = { line: sing[lastBlk.end], state: 'past', progress: 1, glow: Math.pow(remainOutro, 1.15), alpha: 1 };
    if (lastJ >= 1) {
      outroSlots[(lastJ + 2) % 3] = { line: sing[lastBlk.end - 1], state: 'past', progress: 1, glow: 0, alpha: 1 };
    }
    return {
      empty: false,
      phase: 'outro',
      slots: outroSlots,
      countdown: null,
      leadSlot: 0,
      section: '',
      fade: fade
    };
  }

  function drawRoundedRect(ctx, x, y, w, h, r) {
    var rad = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    if (ctx.roundRect) {
      ctx.roundRect(x, y, w, h, rad);
    } else {
      ctx.moveTo(x + rad, y);
      ctx.lineTo(x + w - rad, y);
      ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
      ctx.lineTo(x + w, y + h - rad);
      ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
      ctx.lineTo(x + rad, y + h);
      ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
      ctx.lineTo(x, y + rad);
      ctx.quadraticCurveTo(x, y, x + rad, y);
      ctx.closePath();
    }
  }

  function fitKaraokeText(ctx, text, maxW, fontSize, weight, italic) {
    var size = fontSize;
    ctx.font = italic + weight + ' ' + size + 'px system-ui, -apple-system, sans-serif';
    var w0 = ctx.measureText(text).width;
    if (w0 <= maxW) {
      return { lines: [text], fontSize: size, maxLineW: w0 };
    }
    // Try modest scale down first for single-line crispness
    var shrunk = Math.max(18, Math.floor(size * 0.82));
    ctx.font = italic + weight + ' ' + shrunk + 'px system-ui, -apple-system, sans-serif';
    var w1 = ctx.measureText(text).width;
    if (w1 <= maxW) {
      return { lines: [text], fontSize: shrunk, maxLineW: w1 };
    }
    // Balance across 2 clean lines
    var words = text.split(/\s+/);
    if (words.length >= 2) {
      var bestSplit = Math.ceil(words.length / 2);
      var bestMax = Infinity;
      for (var i = 1; i < words.length; i++) {
        var a = words.slice(0, i).join(' ');
        var b = words.slice(i).join(' ');
        var m = Math.max(ctx.measureText(a).width, ctx.measureText(b).width);
        if (m < bestMax) { bestMax = m; bestSplit = i; }
      }
      var l1 = words.slice(0, bestSplit).join(' ');
      var l2 = words.slice(bestSplit).join(' ');
      if (bestMax > maxW) {
        shrunk = Math.max(15, Math.floor(shrunk * (maxW / bestMax)));
        ctx.font = italic + weight + ' ' + shrunk + 'px system-ui, -apple-system, sans-serif';
        bestMax = Math.max(ctx.measureText(l1).width, ctx.measureText(l2).width);
      }
      return { lines: [l1, l2], fontSize: shrunk, maxLineW: bestMax };
    }
    var fitSingle = Math.max(15, Math.floor(size * (maxW / Math.max(1, w0))));
    ctx.font = italic + weight + ' ' + fitSingle + 'px system-ui, -apple-system, sans-serif';
    return { lines: [text], fontSize: fitSingle, maxLineW: ctx.measureText(text).width };
  }

  Visualizer.extractAbcWords = extractAbcWords;
  Visualizer.buildTimedLyricsFromAbc = buildTimedLyricsFromAbc;
  Visualizer.computeKaraokeState = computeKaraokeState;

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  if (window) { window.Visualizer = Visualizer; }
  if (typeof module !== 'undefined' && module.exports) { module.exports = Visualizer; }

  // Auto-init on DOMContentLoaded or immediate (browser only)
  if (document && document.readyState) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', function () { Visualizer.init(); });
    } else {
      Visualizer.init();
    }
  }

})(typeof window !== 'undefined' ? window : null, typeof document !== 'undefined' ? document : null);
