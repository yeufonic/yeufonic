/* The Artwork studio's Animate tab (#86): the take's cover moving in time with the take.

   The engine draws the frames on the GPU (YeufonicAnimate) and the app adds the sound.  This tab holds the settings
   (saved for the take as they change), asks for a short Preview or a whole video, shows it on the stage, and lists the
   videos kept.  artwork.js owns the studio; it calls in here to paint the tab, its foot and the stage, and hands over
   what only it knows: the take, its picture and the cover's text, drawn as a picture of its own. */
(function () {
  'use strict';

  var t = (window._I18N && window._I18N.t) || function (s, vars) {
    return String(s).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] != null ? vars[k] : m; });
  };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var CAMERAS = [['drift', 'Drift'], ['push', 'Push in'], ['orbit', 'Orbit'], ['still', 'Still']];
  var STORIES = [['one', 'One shot'], ['shots', 'Shots'], ['pictures', 'Pictures']];
  var TRANSITIONS = [['fade', 'Fade'], ['cut', 'Cut'], ['flash', 'Flash'], ['zoom', 'Zoom']];
  var SHOT_BARS = [[0, 'At each section'], [2, 'Every 2 bars'], [4, 'Every 4 bars'], [8, 'Every 8 bars'], [16, 'Every 16 bars']];
  var ELEMENTS = [['dust', 'Dust'], ['snow', 'Snow'], ['rain', 'Rain'], ['embers', 'Embers'], ['fireflies', 'Fireflies'],
    ['bokeh', 'Bokeh'], ['leaks', 'Light leaks'], ['grain', 'Film grain'], ['vignette', 'Vignette']];
  var FORMATS = [['square', 'Square'], ['vertical', 'Vertical 9:16'], ['landscape', 'Landscape 16:9']];
  var BACKGROUNDS = [['blur', 'Blurred'], ['dark', 'Black'], ['colour', 'Colour']];
  var WINDS = [['right', '→'], ['left', '←'], ['up', '↑'], ['down', '↓'], ['swirl', 'Swirl']];
  var LTX_QUALITIES = [['draft', 'Draft (384p)'], ['standard', 'High quality (768p)']];
  var LTX_PACINGS = [['quick', 'Quick cuts'], ['balanced', 'Balanced'], ['long', 'Long takes']];
  var LTX_CUTAWAYS = [['none', 'None'], ['some', 'Some'], ['many', 'Many']];
  var LTX_TRANSITIONS = [['cut', 'Cut'], ['fade', 'Dissolve'], ['fadeblack', 'Fade black'],
    ['fadewhite', 'Flash'], ['smoothleft', 'Wipe'], ['hblur', 'Blur']];

  var A = {
    takeId: null,
    data: null,          // GET /animation
    settings: null,
    format: 'square',
    formatPicked: false,
    length: 'full',
    clipSeconds: 30,
    clipStart: '',       // '' finds the loudest part
    playing: null,       // the name of the video on the stage
    playingPart: null,   // { name, index, format, v } when auditioning an individual LTX shot
    playThrough: true,   // when playing a shot, continue automatically up to the last created shot
    autoPlayNext: false, // kick off playback immediately when advancing or clicking a shot
    rerollDraft: {},     // 'name:index' -> edited prompt text in the inline shot inspector
    shotsSig: '',        // prevents rebuilding the shot strip DOM on unchanged polls
    poll: null,
    saveTimer: null,
    loading: false,
    error: ''
  };

  function studio() { return window.ArtworkStudio && window.ArtworkStudio.animation; }

  function api(path, opts) {
    return fetch(path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (body) {
        if (!r.ok) { throw new Error((body && body.detail) || r.statusText); }
        return body;
      });
    });
  }

  function base() { return '/api/takes/' + encodeURIComponent(A.takeId) + '/animation'; }

  function load(takeId) {
    if (takeId !== A.takeId) {
      A.takeId = takeId;
      A.data = null;
      A.settings = null;
      A.formatPicked = false;
      A.playing = null;
      A.playingPart = null;
      A.rerollDraft = {};
      A.shotsSig = '';
      A.error = '';
    }
    A.loading = true;
    return api(base()).then(function (data) {
      if (A.takeId !== takeId) { return; }
      A.data = data;
      if (!A.settings) { A.settings = data.settings; }
      A.loading = false;
      // Sync target shape/length with a live render so returning to the tab immediately shows its progress & strip.
      if (jobLive()) {
        if (data.job.format) { A.format = data.job.format; }
        if (!data.job.preview && (data.job.length === 'full' || data.job.length === 'clip')) { A.length = data.job.length; }
      } else if (!A.formatPicked && data.renders && data.renders.length && data.renders[0].format) {
        A.format = data.renders[0].format;
      }
      A.shotsSig = '';
      // Show the newest finished video (or preview) on the stage automatically when opening Animate.
      if (A.playing && !hasRenderOrPreview(data, A.playing)) { A.playing = null; }
      if (!A.playing) {
        if (data.renders && data.renders.length) { A.playing = data.renders[0].name; }
        else if (data.preview) { A.playing = data.preview.name; }
      }
      schedulePoll();
      repaint();
    }).catch(function (err) {
      A.loading = false;
      A.error = err.message || String(err);
      repaint();
    });
  }

  function hasRenderOrPreview(data, name) {
    if (data.preview && data.preview.name === name) { return true; }
    return (data.renders || []).some(function (x) { return x.name === name; });
  }

  function jobLive() {
    var j = A.data && A.data.job;
    return Boolean(j && (j.state === 'queued' || j.state === 'running'));
  }

  function schedulePoll() {
    if (A.poll) { clearTimeout(A.poll); A.poll = null; }
    if (!jobLive() || !isShown()) { return; }
    A.poll = setTimeout(function () {
      var before = A.data && A.data.job;
      api(base()).then(function (data) {
        A.data = data;
        var j = data.job;
        var ended = before && j && j.id === before.id && j.state !== before.state && j.state !== 'running';
        if (ended && j.state === 'done' && j.result) {
          A.playing = j.result.name;   // what was just made goes on the stage
          A.playingPart = null;
          A.shotsSig = '';
        }
        schedulePoll();
        // Only the foot and live shot strip while it runs: painting the whole tab would take a slider out of hand.
        if (ended) { repaint(); } else { repaintFoot(); }
      }).catch(function () { schedulePoll(); });
    }, 1200);
  }

  function isShown() {
    var s = studio();
    return Boolean(s && s.isOpen() && s.tab() === 'animate');
  }

  function repaint() {
    var s = studio();
    if (s && isShown()) { s.repaint(); }
  }

  function repaintFoot() {
    var s = studio();
    if (s && isShown()) { s.repaintFoot(); }
  }

  function saveSoon() {
    if (A.saveTimer) { clearTimeout(A.saveTimer); }
    A.saveTimer = setTimeout(function () {
      A.saveTimer = null;
      api(base() + '/settings', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(A.settings) })
        .then(function (r) { if (A.data) { A.data.settings = r.settings; } })
        .catch(function () { /* the render sends the settings again */ });
    }, 500);
  }

  /* ------------------------------------------------------------ the tab */

  function seg(name, options, current) {
    return '<div class="art-seg-pill compact anim-seg" data-anim-seg="' + name + '">' + options.map(function (o) {
      return '<button type="button" class="art-seg-btn' + (String(o[0]) === String(current) ? ' active' : '') + '" data-v="' + esc(o[0]) + '">' + esc(t(o[1])) + '</button>';
    }).join('') + '</div>';
  }

  function slider(key, label, value, hint) {
    return '<div class="art-slider-row anim-slider" title="' + esc(hint || '') + '">' +
      '<label for="anim-' + key + '">' + esc(label) + '</label>' +
      '<input type="range" id="anim-' + key + '" data-anim-range="' + key + '" min="0" max="100" step="1" value="' + esc(value) + '">' +
      '<span class="art-val" id="anim-' + key + '-val">' + esc(value) + '</span>' +
    '</div>';
  }

  function renderTab(ctx) {
    // Asked again each time the tab is opened: the cover may have changed since (a new picture, or new text).
    if (ctx.takeId !== A.takeId || !A.entered || A.cover !== ctx.coverUrl || (!A.data && !A.loading)) {
      A.entered = true;
      A.cover = ctx.coverUrl;
      load(ctx.takeId);
    }
    if (!ctx.hasPicture) {
      return '<p class="art-hint anim-empty">' + esc(t('Animation moves the cover: make or upload a picture first.')) + '</p>';
    }
    if (!A.data) {
      return A.error ? '<p class="art-hint anim-error">' + esc(A.error) + '</p>' : '<p class="art-hint">' + esc(t('Loading…')) + '</p>';
    }
    var d = A.data, s = A.settings;
    var html = '';
    var ltx = s.engine === 'ltx';
    if (d.engine_kind !== 'comfyui') {
      html += '<div class="art-notice-inline anim-unavailable">' + esc(t('Animation requires the ComfyUI engine.')) + '</div>';
    } else if (!ltx && !d.available) {
      html += '<div class="art-notice-inline anim-unavailable">' + esc(t('The moving-picture animation node is not loaded in the ComfyUI engine.')) + '</div>';
    }
    var timing = d.timing;
    var timingLine = '';
    if (ltx && d.sync_source === 'sync') {
      timingLine = t('Timing: synced directly to the vocal waveform.');
    } else if (timing && timing.bpm) {
      timingLine = t('In time with the take: {bpm} bpm, {sections} sections from the score, and the beats in the audio.',
        { bpm: Math.round(timing.bpm), sections: (timing.sections || []).length || 1 });
    } else {
      timingLine = t('In time with the take: the tempo and beats come from the audio.');
    }
    html += '<p class="art-hint anim-timing">' + esc(timingLine) + '</p>';

    html += renderVideos();

    // How it is made: the cover moved by itself, or a video model's take on it
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Made by')) + '</div>' +
      seg('engine', [['picture', 'Moving picture'], ['ltx', 'Video model']], s.engine || 'picture');
    if (ltx) {
      if (!d.ltx) {
        var missing = d.ltx_missing || [];
        html += '<p class="art-hint anim-error">' + esc(missing.length
          ? t('LTX-2.5 is missing model files in the engine: {files}', { files: missing.join(', ') })
          : t('The video model (LTX-2.5) is not installed in the ComfyUI engine.')) + '</p>';
      }
      // What happens in it is set in the Storyboard window: here, the start of the text it writes
      var said = (s.ltx_prompt || '').split('\n').filter(function (l) { return l.trim(); });
      var angleCount = Array.isArray(s.ltx_singer_angles) ? s.ltx_singer_angles.length : 0;
      var kfCount = s.ltx_section_pics ? Object.keys(s.ltx_section_pics).length : 0;
      var extras = [];
      if (!d.is_instrumental && angleCount > 0) { extras.push(t('{n} singer angles', { n: angleCount + 1 })); }
      if (kfCount > 0) { extras.push(t('{n} section keyframes', { n: kfCount })); }
      html += '<p class="art-hint">' + esc(t('LTX-2.5 makes a video from the cover, hearing the take.')) + '</p>' +
        '<div class="anim-board-sum">' +
          '<div class="anim-board-said">' + (said.length
            ? said.slice(0, 3).map(function (l) { return '<span>' + esc(l) + '</span>'; }).join('') +
              (said.length > 3 ? '<span class="anim-board-more">' + esc(t('and {n} more lines', { n: said.length - 3 })) + '</span>' : '')
            : '<span class="anim-board-more">' + esc(t('Nothing set yet: the video follows the picture.')) + '</span>') +
            (extras.length ? '<span class="anim-board-extras">' + esc(extras.join(' · ')) + '</span>' : '') + '</div>' +
          '<button type="button" class="ghost anim-board-btn" data-anim-board>' + esc(t('Storyboard')) + '</button>' +
        '</div>';
      if (!d.is_instrumental && !s.ltx_singer) {
        html += '<p class="art-hint anim-singer-tip">' +
          esc(t('No singer portrait chosen: open Storyboard to pick or upload one so the singer keeps the same face across shots.')) + '</p>';
      }
      var curQ = (s.ltx_quality === 'fast' || s.ltx_quality === 'draft') ? 'draft' : 'standard';
      html += '<div class="art-field"><label>' + esc(t('Quality')) + '</label>' +
        seg('ltx_quality', LTX_QUALITIES, curQ) + '</div>';
      if (curQ === 'draft') {
        html += '<p class="art-hint">' + esc(t('Fast Stage-1 384p preview (~3–4× faster, lowest GPU load). Review shots, re-roll any you want to change, then click Upgrade to High Quality to sharpen the exact same video to 768p.')) + '</p>';
      }
      html += '<div class="art-field"><label>' + esc(t('Pacing')) + '</label>' +
        seg('ltx_pacing', LTX_PACINGS, s.ltx_pacing || 'balanced') + '</div>' +
        '<p class="art-hint">' + esc(d.beats_ready
          ? t('Cuts lock onto beat 1 of choruses, bridges and phrases.')
          : t('Beat-tracks the song on render so cuts lock onto beat 1 of sections and phrases.')) + '</p>';
      if (!d.is_instrumental) {
        var cutMode = s.ltx_cutaways || 'some';
        html += '<div class="art-field"><label>' + esc(t('Cutaways')) + '</label>' +
          seg('ltx_cutaways', LTX_CUTAWAYS, cutMode) + '</div>' +
          '<p class="art-hint">' + esc(cutMode === 'many'
            ? t('Story-forward rhythm mixing punchy singer shots with 1-2 line cutaway holds. Shuffle or direct cuts in Storyboard.')
            : cutMode === 'none'
              ? t('Keeps the camera on the singer throughout sung sections.')
              : t('Organic mix of 1-2 line singer runs and story cutaways, including occasional 2-line continuous scene holds.')) + '</p>';
      }
      html += '<div class="art-field"><label>' + esc(t('Between scenes')) + '</label>' +
        seg('ltx_transition', LTX_TRANSITIONS, s.ltx_transition || 'cut') + '</div>';
      if ((s.ltx_transition || 'cut') !== 'cut') {
        html += '<p class="art-hint">' + esc(t('Transitions overlap cleanly at scene cuts without drifting lip-sync.')) + '</p>';
      }
      if (!d.is_instrumental) {
        html += '<label class="art-toggle">' +
          '<span class="art-toggle-text"><strong>' + esc(t('Isolated vocal for lip-sync')) +
          (d.vocal_ready ? ' <span class="anim-pill-ok">' + esc(t('ready')) + '</span>' : '') + '</strong>' +
          '<small>' + esc(t('Feeds the separated lead vocal into LTX on singer shots so drums and instruments do not blur the lips. The full mix stays in the video.')) + '</small></span>' +
          '<input type="checkbox" data-anim-vocal' + (s.ltx_vocal_audio !== false ? ' checked' : '') + '>' +
          '<span class="art-toggle-track" aria-hidden="true"></span></label>';
      }
      if (d.storyline || d.flux2_ref) {
        html += '<label class="art-toggle">' +
          '<span class="art-toggle-text"><strong>' + esc(t('Auto-direct every shot')) + '</strong>' +
          '<small>' + esc(t('Gemma gives each repeated cutaway and multi-shot instrumental cut its own distinct visual beat and draws a fresh private still before LTX loads, so no scene repeats inside a section.')) + '</small></span>' +
          '<input type="checkbox" data-anim-autoshots' + (s.ltx_auto_shots !== false ? ' checked' : '') + '>' +
          '<span class="art-toggle-track" aria-hidden="true"></span></label>';
      }
      if (d.ltx_enhancer) {
        html += '<label class="art-toggle">' +
          '<span class="art-toggle-text"><strong>' + esc(t('Prompt enhancer')) + '</strong>' +
          '<small>' + esc(t('Leave off when Auto-direct every shot is on (Gemma already writes full shot prompts). Best for short manual cues with Auto-direct off; singer shots always keep their lip-sync prompt.')) + '</small></span>' +
          '<input type="checkbox" data-anim-enhance' + (s.ltx_enhance ? ' checked' : '') + '>' +
          '<span class="art-toggle-track" aria-hidden="true"></span></label>';
      }
      html += '<label class="art-toggle">' +
        '<span class="art-toggle-text"><strong>' + esc(t('Sung words')) + '</strong>' +
        '<small>' + esc(t('Each part is told the words sung in it, for the singer\'s lips to follow.')) + '</small></span>' +
        '<input type="checkbox" data-anim-words' + (s.ltx_words !== false ? ' checked' : '') + '>' +
        '<span class="art-toggle-track" aria-hidden="true"></span></label>';
    }
    html += '</div>';

    if (!ltx) {
    // Living picture
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Living picture')) + '</div>' +
      slider('life_sky', t('Sky flow'), s.life_sky, t('The far distance (sky, sea) flowing along the wind')) +
      '<div class="art-field"><label>' + esc(t('Wind')) + '</label>' + seg('wind', WINDS, s.wind) + '</div>' +
      slider('life_sway', t('Sway'), s.life_sway, t('The middle distance swaying, as in a breeze')) +
      slider('life_shadows', t('Shadows'), s.life_shadows, t('Soft cloud shadows crossing what is near')) +
      slider('life_beat', t('Surge'), s.life_beat, t('How much the movement quickens on each beat')) +
    '</div>';

    // Camera
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Camera')) + '</div>' +
      seg('camera', CAMERAS, s.camera) +
      slider('motion', t('Movement'), s.motion, t('How far the camera moves')) +
      slider('speed', t('Speed'), s.speed, t('How quickly it moves: slow cycles of many bars, or a few')) +
      slider('pulse', t('Beat'), s.pulse, t('The push and lift of light on each beat')) +
      slider('depth', t('Depth'), s.depth, t('How much nearer things move than far ones')) +
    '</div>';

    // Storyboard
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Storyboard')) + '</div>' +
      seg('story', STORIES, s.story) +
      '<p class="art-hint">' + esc(s.story === 'one' ? t('The whole cover with one slow move.')
        : s.story === 'shots' ? t('Shots framed from the cover (wide, close on what is nearest, the distance, either side), changing on the downbeat.')
        : t('A picture per shot, from the cover and the earlier covers you pick below, changing on the downbeat.')) + '</p>';
    if (s.story !== 'one') {
      html += '<div class="art-field"><label for="anim-shot-bars">' + esc(t('New shot')) + '</label>' +
        '<select id="anim-shot-bars">' + SHOT_BARS.map(function (o) {
          return '<option value="' + o[0] + '"' + (Number(s.shot_bars) === o[0] ? ' selected' : '') + '>' + esc(t(o[1])) + '</option>';
        }).join('') + '</select></div>' +
        '<div class="art-field"><label>' + esc(t('Between shots')) + '</label>' + seg('transition', TRANSITIONS, s.transition) + '</div>';
    }
    if (s.story === 'pictures') {
      var hist = d.history || [];
      if (!hist.length) {
        html += '<p class="art-hint">' + esc(t('This take has no earlier covers yet: generate a few on the Prompt tab and they appear here.')) + '</p>';
      } else {
        html += '<div class="anim-pics">' +
          '<div class="anim-pic first" title="' + esc(t('The cover')) + '"><img src="' + esc(ctx.coverUrl) + '" alt=""><span class="anim-pic-n">1</span></div>' +
          hist.map(function (h) {
            var at = (s.pictures || []).indexOf(h.id);
            return '<button type="button" class="anim-pic' + (at >= 0 ? ' on' : '') + '" data-anim-pic="' + esc(h.id) + '">' +
              '<img src="/api/takes/' + encodeURIComponent(A.takeId) + '/art/history/' + encodeURIComponent(h.id) + '.png?v=' + esc(h.v || '') + '" alt="" loading="lazy">' +
              (at >= 0 ? '<span class="anim-pic-n">' + (at + 2) + '</span>' : '') + '</button>';
          }).join('') + '</div>' +
          '<p class="art-hint">' + esc(t('Tick earlier covers to use them, in the order you tick them.')) + '</p>';
      }
    }
    html += '</div>';

    // Elements
    var on = {};
    (s.elements || []).forEach(function (e) { on[e.kind] = e.amount; });
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Elements')) + '</div>' +
      '<div class="anim-chips">' + ELEMENTS.map(function (e) {
        return '<button type="button" class="anim-chip' + (on[e[0]] != null ? ' on' : '') + '" data-anim-el="' + e[0] + '">' + esc(t(e[1])) + '</button>';
      }).join('') + '</div>' +
      (s.elements || []).map(function (e) {
        var label = (ELEMENTS.filter(function (x) { return x[0] === e.kind; })[0] || [0, e.kind])[1];
        return '<div class="art-slider-row anim-slider">' +
          '<label for="anim-el-' + e.kind + '">' + esc(t(label)) + '</label>' +
          '<input type="range" id="anim-el-' + e.kind + '" data-anim-el-amount="' + e.kind + '" min="0" max="100" step="1" value="' + esc(e.amount) + '">' +
          '<span class="art-val" id="anim-el-' + e.kind + '-val">' + esc(e.amount) + '</span></div>';
      }).join('') +
      ((s.elements || []).some(function (e) { return ['grain', 'vignette', 'rain'].indexOf(e.kind) < 0; })
        ? slider('react', t('On the beat'), s.react, t('How much the elements brighten on each beat')) : '') +
      '<p class="art-hint">' + esc(t('Particles sit at depths of their own, so something near the camera hides those behind it.')) + '</p>' +
    '</div>';

    }   // the moving picture's own settings

    // Video
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Video')) + '</div>' +
      seg('format', FORMATS, A.format);
    if (A.format !== 'square' && !ltx) {
      html += slider('scale', t('Size'), s.scale, t('0 fits the cover across the frame; 100 fills it, cropping the sides')) +
        slider('position', t('Position'), s.position, A.format === 'vertical' ? t('Where the cover sits, top to bottom') : t('Where the cover sits, left to right')) +
        '<div class="art-field"><label>' + esc(t('Background')) + '</label>' + seg('background', BACKGROUNDS, s.background) + '</div>';
    }
    html += '<div class="art-field"><label>' + esc(t('Length')) + '</label>' +
      seg('length', [['full', 'Whole song'], ['clip', 'Clip']], A.length) + '</div>';
    if (A.length === 'clip') {
      html += '<div class="anim-clip-row">' +
        seg('clip', (d.clip_seconds || [15, 30, 60]).map(function (n) { return [n, n + ' s']; }), A.clipSeconds) +
        '<label class="anim-clip-start">' + esc(t('from')) + ' <input type="number" id="anim-clip-start" min="0" step="1" placeholder="' + esc(t('loudest')) + '" value="' + esc(A.clipStart) + '"> s</label>' +
      '</div>';
    }
    html += '</div>';

    return html;
  }

  function clock(sec) {
    var n = Math.max(0, Math.round(Number(sec) || 0));
    return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
  }

  function when(sec) {
    try { return new Date(sec * 1000).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }); }
    catch (e) { return ''; }
  }

  function renderVideos() {
    var list = (A.data && A.data.renders) || [];
    if (!list.length) { return ''; }
    var names = { square: t('Square'), vertical: t('Vertical'), landscape: t('Landscape') };
    return '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Videos')) + '</div>' +
      list.map(function (r) {
        var what = (names[r.format] || r.format) + ' · ' + (r.length === 'clip' ? t('{n} s clip', { n: Math.round(r.seconds || 0) }) : t('whole song'));
        var psVid = A.data && A.data.parts && A.data.parts[r.name];
        var isDraftVid = r.quality === 'draft' || Boolean(psVid && psVid.can_upgrade);
        var stale = r.stale_picture ? t('the cover has changed since') : (r.stale_settings ? t('the settings have changed since') : '');
        return '<div class="anim-video' + (A.playing === r.name ? ' playing' : '') + '">' +
          '<button type="button" class="link anim-video-name" data-anim-play="' + esc(r.name) + '">' + esc(what) +
            (isDraftVid ? ' <span class="anim-shot-tag anim-shot-tag-draft">' + esc(t('Draft')) + '</span>' : '') + '</button>' +
          '<span class="anim-video-meta">' + esc(when(r.made)) + (stale ? ' · <em>' + esc(stale) + '</em>' : '') + '</span>' +
          '<span class="anim-video-acts">' +
            (psVid && psVid.can_upgrade && !jobLive() ? '<button type="button" class="primary small" data-anim-upgrade="' + esc(r.name) + '" title="' + esc(t('Sharpen this approved draft to 768p')) + '">' + esc(t('Upgrade HQ')) + '</button>' : '') +
            '<a class="ghost small" href="' + base() + '/' + encodeURIComponent(r.name) + '.mp4?download=1&v=' + r.v + '" download>' + esc(t('Download')) + '</a>' +
            '<button type="button" class="ghost small" data-anim-del="' + esc(r.name) + '" title="' + esc(t('Delete this video')) + '">&times;</button>' +
          '</span>' +
        '</div>';
      }).join('') +
      '<p class="art-hint">' + esc(t('A new video replaces the one of the same shape and length: download any you want to keep.')) + ' ' +
        esc(t('The newest whole-song video is the one the take’s Save → Video can use.')) + '</p>' +
    '</div>';
  }

  function wireTab(body) {
    body.querySelectorAll('[data-anim-seg]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var b = e.target.closest('button[data-v]');
        if (!b) { return; }
        var name = group.dataset.animSeg, v = b.dataset.v;
        if (name === 'format') { A.format = v; A.formatPicked = true; }
        else if (name === 'length') { A.length = v; }
        else if (name === 'clip') { A.clipSeconds = Number(v); }
        else {
          A.settings[name] = v;
          if (name === 'ltx_cutaways' || name === 'ltx_pacing') { A.settings.ltx_director_cuts = {}; }
          saveSoon();
          if (name === 'ltx_quality' || name === 'ltx_pacing') { refreshEstimate(); }
        }
        repaint();
      });
    });
    body.querySelectorAll('[data-anim-range]').forEach(function (input) {
      input.addEventListener('input', function () {
        A.settings[input.dataset.animRange] = Number(input.value);
        var val = document.getElementById('anim-' + input.dataset.animRange + '-val');
        if (val) { val.textContent = input.value; }
        saveSoon();
      });
    });
    var autoShotsBox = body.querySelector('[data-anim-autoshots]');
    if (autoShotsBox) { autoShotsBox.addEventListener('change', function () { A.settings.ltx_auto_shots = autoShotsBox.checked; saveSoon(); }); }
    var enhanceBox = body.querySelector('[data-anim-enhance]');
    if (enhanceBox) { enhanceBox.addEventListener('change', function () { A.settings.ltx_enhance = enhanceBox.checked; saveSoon(); refreshEstimate(); repaintFoot(); }); }
    var vocalBox = body.querySelector('[data-anim-vocal]');
    if (vocalBox) { vocalBox.addEventListener('change', function () { A.settings.ltx_vocal_audio = vocalBox.checked; saveSoon(); }); }
    var wordsBox = body.querySelector('[data-anim-words]');
    if (wordsBox) { wordsBox.addEventListener('change', function () { A.settings.ltx_words = wordsBox.checked; saveSoon(); }); }
    var boardBtn = body.querySelector('[data-anim-board]');
    if (boardBtn) { boardBtn.addEventListener('click', openBoard); }
    var bars = body.querySelector('#anim-shot-bars');
    if (bars) { bars.addEventListener('change', function () { A.settings.shot_bars = Number(bars.value); saveSoon(); }); }
    body.querySelectorAll('[data-anim-pic]').forEach(function (b) {
      b.addEventListener('click', function () {
        var id = b.dataset.animPic, list = (A.settings.pictures || []).slice(), at = list.indexOf(id);
        if (at >= 0) { list.splice(at, 1); } else if (list.length < 7) { list.push(id); }
        A.settings.pictures = list;
        saveSoon();
        repaint();
      });
    });
    body.querySelectorAll('[data-anim-el]').forEach(function (b) {
      b.addEventListener('click', function () {
        var kind = b.dataset.animEl, list = (A.settings.elements || []).slice();
        var at = list.map(function (e) { return e.kind; }).indexOf(kind);
        if (at >= 0) { list.splice(at, 1); } else { list.push({ kind: kind, amount: 50 }); }
        A.settings.elements = list;
        saveSoon();
        repaint();
      });
    });
    body.querySelectorAll('[data-anim-el-amount]').forEach(function (input) {
      input.addEventListener('input', function () {
        (A.settings.elements || []).forEach(function (e) { if (e.kind === input.dataset.animElAmount) { e.amount = Number(input.value); } });
        var val = document.getElementById('anim-el-' + input.dataset.animElAmount + '-val');
        if (val) { val.textContent = input.value; }
        saveSoon();
      });
    });
    var start = body.querySelector('#anim-clip-start');
    if (start) { start.addEventListener('input', function () { A.clipStart = start.value; }); }
    body.querySelectorAll('[data-anim-play]').forEach(function (b) {
      b.addEventListener('click', function () { A.playing = b.dataset.animPlay; A.playingPart = null; A.shotsSig = ''; repaint(); });
    });
    body.querySelectorAll('[data-anim-upgrade]').forEach(function (b) {
      b.addEventListener('click', function () { upgradeVideo(b.dataset.animUpgrade); });
    });
    body.querySelectorAll('[data-anim-del]').forEach(function (b) {
      b.addEventListener('click', function () {
        var name = b.dataset.animDel;
        api(base() + '/' + encodeURIComponent(name), { method: 'DELETE' }).then(function (r) {
          A.data.renders = r.renders;
          if (A.data.parts) { delete A.data.parts[name]; }
          if (A.playing === name) { A.playing = A.data.preview ? A.data.preview.name : null; }
          if (A.playingPart && A.playingPart.name === name) { A.playingPart = null; }
          A.shotsSig = '';
          repaint();
        }).catch(function (err) { A.error = err.message; repaint(); });
      });
    });
  }

  /* ------------------------------------------------------------ the foot: Preview, Make video, progress */

  var STAGES = { 'Sending it to the engine': 'Sending it to the engine', 'Waiting for the GPU': 'Waiting for the GPU',
    'Reading the beat and the depth': 'Reading the beat and the depth', 'Drawing the frames': 'Drawing the frames',
    'Separating the vocal for lip-sync': 'Separating the vocal for lip-sync',
    'Syncing lyrics to the vocal': 'Syncing lyrics to the vocal',
    'Finding the beats': 'Finding the beats',
    'Adding the sound': 'Adding the sound', 'Making the video': 'Making the video' };

  function refreshEstimate() {
    if (!A.takeId || !A.settings || A.settings.engine !== 'ltx') { return; }
    var tid = A.takeId;
    api(base() + '/plan', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ settings: A.settings }) })
      .then(function (r) {
        if (A.takeId !== tid || !A.data) { return; }
        if (r && r.estimate) { A.data.ltx_estimate = r.estimate; }
        if (r && typeof r.beat_locked === 'boolean') { A.data.beats_ready = r.beat_locked; }
        repaintFoot();
      }).catch(function () {});
  }

  function fmtDurationRange(lowSec, highSec) {
    if (highSec < 120) { return Math.max(1, Math.round(lowSec / 10) * 10) + '–' + Math.max(1, Math.round(highSec / 10) * 10) + ' s'; }
    var lo = Math.max(1, Math.round(lowSec / 60)), hi = Math.max(lo, Math.round(highSec / 60));
    return lo === hi ? ('~' + lo + ' min') : (lo + '–' + hi + ' min');
  }

  function currentTargetName() { return A.format + '-' + A.length; }

  function resumableForTarget() {
    var parts = A.data && A.data.parts;
    if (!parts) { return null; }
    var cur = parts[currentTargetName()];
    return cur && cur.resumable ? cur : null;
  }

  function upgradeableForTarget() {
    var parts = A.data && A.data.parts;
    if (!parts) { return null; }
    var cur = parts[currentTargetName()];
    return cur && cur.can_upgrade ? cur : null;
  }

  function paintFoot(foot, ctx) {
    var box = document.getElementById('art-anim-foot');
    if (!box) {
      box = document.createElement('div');
      box.id = 'art-anim-foot';
      box.className = 'art-anim-foot';
      foot.appendChild(box);
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-anim-act]');
        if (!b || b.disabled) { return; }
        if (b.dataset.animAct === 'preview') { start(true, false); }
        if (b.dataset.animAct === 'render') { start(false, false); }
        if (b.dataset.animAct === 'resume') { start(false, true); }
        if (b.dataset.animAct === 'upgrade') { upgradeVideo(b.dataset.name || currentTargetName()); }
        if (b.dataset.animAct === 'discard-parts') { discardParts(currentTargetName()); }
        if (b.dataset.animAct === 'stop') { stop(); }
      });
    }
    box.classList.remove('hidden');
    var d = A.data, j = d && d.job;
    var live = jobLive();
    var ltx = Boolean(A.settings && A.settings.engine === 'ltx');
    var engineReady = ltx ? Boolean(d && d.ltx) : Boolean(d && d.available);
    var can = Boolean(d && engineReady && ctx.hasPicture && !live);
    var status = '';
    if (live) {
      var pct = j.state === 'running' ? Math.round((j.progress || 0) * 100) : 0;
      status = '<div class="anim-progress"><div class="anim-progress-bar" style="width:' + pct + '%"></div></div>' +
        '<div class="art-foot-hint">' + esc(j.state === 'queued' ? t('Waiting for the GPU') : t(STAGES[j.stage] || j.stage || 'Working')) +
        (j.state === 'running' && pct ? ' · ' + pct + '%' : '') + ' · <button type="button" class="link" data-anim-act="stop">' + esc(t('Stop')) + '</button></div>';
    } else if (j && j.state === 'failed') {
      status = '<div class="art-foot-hint anim-error">' + esc(t('Could not animate it: {message}', { message: j.error || '' })) + '</div>';
    } else if (A.error) {
      status = '<div class="art-foot-hint anim-error">' + esc(A.error) + '</div>';
    } else if (ltx && can) {
      var isDraft = A.settings.ltx_quality === 'draft' || A.settings.ltx_quality === 'fast';
      if (A.length === 'full' && d.ltx_estimate && d.ltx_estimate.parts) {
        var est = d.ltx_estimate;
        status = '<div class="art-foot-hint anim-eta">' +
          esc(t('{n} shots · est. {time} · saved shot by shot', { n: est.parts, time: fmtDurationRange(est.seconds_low, est.seconds_high) })) + '</div>';
      } else if (A.length === 'clip') {
        var stepSec = A.settings.ltx_pacing === 'long' ? 11 : (A.settings.ltx_pacing === 'quick' ? 6 : 8.5);
        var cn = Math.max(1, Math.ceil((A.clipSeconds || 30) / stepSec));
        var loP = isDraft ? 16 : 48;
        var hiP = isDraft ? 24 : 64;
        status = '<div class="art-foot-hint anim-eta">' +
          esc(t('~{n} shots · est. {time}', { n: cn, time: fmtDurationRange(cn * loP, cn * hiP) })) + '</div>';
      }
    }
    var resumeBanner = '';
    var resumable = ltx && !live ? resumableForTarget() : null;
    var upgradeable = ltx && !live && !resumable ? upgradeableForTarget() : null;
    if (resumable) {
      var resumeLabel = resumable.done >= resumable.total ? t('Finish video') : t('Resume');
      resumeBanner = '<div class="anim-resume-bar">' +
        '<span>' + esc(t('{done} of {total} shots saved', { done: resumable.done, total: resumable.total })) + '</span>' +
        '<button type="button" class="primary small" data-anim-act="resume"' + (can ? '' : ' disabled') + '>' + esc(resumeLabel) + '</button>' +
        '<button type="button" class="ghost small" data-anim-act="discard-parts">' + esc(t('Discard')) + '</button>' +
      '</div>';
    } else if (upgradeable) {
      var upText = upgradeable.hq_done > 0
        ? t('{done} of {total} shots upgraded', { done: upgradeable.hq_done, total: upgradeable.total })
        : t('Draft ready ({total} shots)', { total: upgradeable.total });
      var upBtn = upgradeable.hq_done > 0 ? t('Resume High Quality') : t('Upgrade to High Quality');
      resumeBanner = '<div class="anim-resume-bar anim-upgrade-bar">' +
        '<span>' + esc(upText) + '</span>' +
        '<button type="button" class="primary small" data-anim-act="upgrade" data-name="' + esc(upgradeable.name) + '"' + (can ? '' : ' disabled') + '>' + esc(upBtn) + '</button>' +
      '</div>';
    }
    var what = A.length === 'clip' ? t('Make the {n} s clip', { n: A.clipSeconds }) : t('Make the video');
    box.innerHTML =
      resumeBanner +
      '<div class="anim-foot-row">' +
        '<button type="button" class="ghost" data-anim-act="preview"' + (can ? '' : ' disabled') + ' title="' + esc(t('A few seconds, small, to judge the settings')) + '">' + esc(t('Preview')) + '</button>' +
        '<button type="button" class="primary art-generate-btn" data-anim-act="render"' + (can ? '' : ' disabled') + '>' + esc(what) + '</button>' +
      '</div>' + status;
  }

  function hideFoot() {
    var box = document.getElementById('art-anim-foot');
    if (box) { box.classList.add('hidden'); }
  }

  function start(preview, resume, shotOverride) {
    var s = studio();
    if (!s || !A.settings) { return; }
    A.error = '';
    var text = s.textLayer();
    var startAt = shotOverride && shotOverride.start != null
      ? Math.max(0, Number(shotOverride.start) || 0)
      : (A.clipStart === '' ? null : Math.max(0, Number(A.clipStart) || 0));
    var body = { preview: Boolean(preview), resume: Boolean(resume), format: A.format, length: A.length,
      clip_seconds: A.clipSeconds, start: (preview || A.length === 'clip') ? startAt : null,
      shot_seconds: shotOverride && shotOverride.seconds ? Math.max(2.0, Math.min(30.0, Number(shotOverride.seconds))) : null,
      settings: A.settings, text_png: text.png, box: text.box };
    if (A.saveTimer) { clearTimeout(A.saveTimer); A.saveTimer = null; }
    api(base() + '/render', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) {
        A.data.job = r.job;
        A.shotsSig = '';
        schedulePoll();
        repaintFoot();
      })
      .catch(function (err) { A.error = err.message || String(err); repaint(); });
  }

  function discardParts(name) {
    api(base() + '/parts/' + encodeURIComponent(name), { method: 'DELETE' }).then(function (r) {
      if (A.data) { A.data.parts = r.parts || {}; }
      if (A.playingPart && A.playingPart.name === name) { A.playingPart = null; }
      A.shotsSig = '';
      repaint();
    }).catch(function (err) { A.error = err.message; repaint(); });
  }

  function rerollShot(name, index, promptText) {
    A.error = '';
    var body = { name: name, index: index };
    if (promptText != null && promptText.trim()) { body.prompt = promptText.trim(); }
    api(base() + '/reroll', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) {
        A.data.job = r.job;
        A.shotsSig = '';
        schedulePoll();
        repaintFoot();
      })
      .catch(function (err) { A.error = err.message || String(err); repaint(); });
  }

  function upgradeVideo(name) {
    A.error = '';
    api(base() + '/upgrade', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name }) })
      .then(function (r) {
        A.data.job = r.job;
        A.shotsSig = '';
        schedulePoll();
        repaint();
      })
      .catch(function (err) { A.error = err.message || String(err); repaint(); });
  }

  function stop() {
    api(base() + '/cancel', { method: 'POST' }).then(function (r) { A.data.job = r.job; A.shotsSig = ''; repaint(); })
      .catch(function (err) { A.error = err.message; repaint(); });
  }

  /* ------------------------------------------------------------ the stage: video + live LTX shots strip */

  function liveTargetName(j) {
    if (!j) { return ''; }
    if (j.target_name) { return j.target_name; }
    if (j.upgrade_name) { return j.upgrade_name; }
    if (j.reroll_name) { return j.reroll_name; }
    if (j.format) { return j.format + '-' + (j.preview ? 'preview' : (j.length || 'full')); }
    return '';
  }

  function activePartsState() {
    var d = A.data;
    if (!d || !d.parts) { return null; }
    var j = d.job;
    var liveTarget = jobLive() ? liveTargetName(j) : '';
    if (liveTarget && d.parts[liveTarget]) { return d.parts[liveTarget]; }
    if (A.playingPart && d.parts[A.playingPart.name]) { return d.parts[A.playingPart.name]; }
    if (A.playing && d.parts[A.playing]) { return d.parts[A.playing]; }
    var cur = currentTargetName();
    if (d.parts[cur]) { return d.parts[cur]; }
    if (A.settings && A.settings.engine === 'ltx') {
      var names = Object.keys(d.parts);
      if (names.length) {
        names.sort(function (a, b) { return (d.parts[b].updated || 0) - (d.parts[a].updated || 0); });
        return d.parts[names[0]];
      }
    }
    return null;
  }

  function paintShots(stage) {
    if (!stage) { return; }
    var dock = document.getElementById('art-anim-shots');
    if (!dock) {
      A.shotsSig = '';
      dock = document.createElement('div');
      dock.id = 'art-anim-shots';
      dock.className = 'art-anim-shots hidden';
      stage.appendChild(dock);
      dock.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-shot-act]');
        if (btn) {
          var act = btn.dataset.shotAct;
          if (act === 'back') {
            var fullName = btn.dataset.name || (activePartsState() && activePartsState().name);
            A.playingPart = null;
            if (fullName) { A.playing = fullName; }
            A.autoPlayNext = true;
            A.shotsSig = '';
            repaint();
          } else if (act === 'reroll') {
            var rn = btn.dataset.name, ri = Number(btn.dataset.index);
            var ta = dock.querySelector('.anim-shot-prompt');
            rerollShot(rn, ri, ta ? ta.value : null);
          } else if (act === 'reset-prompt') {
            var key = btn.dataset.name + ':' + btn.dataset.index;
            delete A.rerollDraft[key];
            A.shotsSig = '';
            paintShots(stage);
          } else if (act === 'close-insp') {
            A.playingPart = null;
            A.shotsSig = '';
            repaintFoot();
          } else if (act === 'toggle-through') {
            A.playThrough = !A.playThrough;
            A.shotsSig = '';
            repaintFoot();
          } else if (act === 'play-so-far') {
            var psAll = activePartsState();
            var firstDone = psAll && (psAll.parts || []).filter(function (x) { return x.done && x.has_clip; })[0];
            if (firstDone) {
              A.playThrough = true;
              A.playingPart = { name: psAll.name, index: firstDone.index, format: psAll.format || 'square', v: firstDone.v };
              A.autoPlayNext = true;
              A.shotsSig = '';
              repaintFoot();
            }
          } else if (act === 'resume') {
            start(false, true);
          } else if (act === 'upgrade') {
            upgradeVideo(btn.dataset.name || (activePartsState() && activePartsState().name));
          }
          return;
        }
        var card = e.target.closest('[data-shot-idx]');
        if (!card || card.dataset.done !== '1') { return; }
        var name = card.dataset.name, idx = Number(card.dataset.shotIdx);
        var ps = A.data && A.data.parts && A.data.parts[name];
        var p = ps && ps.parts && ps.parts[idx];
        if (!p || !p.has_clip) { return; }
        A.playingPart = { name: name, index: idx, format: ps.format || 'square', v: p.v };
        A.autoPlayNext = true;
        A.shotsSig = '';
        repaintFoot();
      });
      dock.addEventListener('input', function (e) {
        var ta = e.target.closest('.anim-shot-prompt');
        if (!ta) { return; }
        A.rerollDraft[ta.dataset.key] = ta.value;
      });
    }
    var ps = activePartsState();
    if (!ps || !ps.parts || !ps.parts.length) {
      dock.classList.add('hidden');
      A.shotsSig = '';
      return;
    }
    dock.classList.remove('hidden');
    var j = A.data && A.data.job;
    var live = jobLive();
    var activeIdx = (live && liveTargetName(j) === ps.name && j.active_part != null) ? j.active_part : -1;
    var selIdx = (A.playingPart && A.playingPart.name === ps.name) ? A.playingPart.index : -1;
    var sig = [ps.name, ps.done, ps.hq_done || 0, ps.total, ps.quality || '', ps.upgrading ? 1 : 0, ps.can_upgrade ? 1 : 0,
      ps.updated, activeIdx, selIdx, live ? 1 : 0, A.playing || '', A.playThrough ? 1 : 0].join('|');
    if (sig === A.shotsSig && dock.firstChild) { return; }
    A.shotsSig = sig;

    var camLabels = { singer: t('Singer'), story: t('Story'), away: t('Cutaway') };
    var fullRec = (A.data.renders || []).filter(function (r) { return r.name === ps.name; })[0] ||
      (A.data.preview && A.data.preview.name === ps.name ? A.data.preview : null);
    var hasFullVideo = Boolean(fullRec);
    var isUpgrading = Boolean(ps.upgrading || (live && j && j.upgrade_name === ps.name));
    var headPills = '';
    if (ps.vocal_isolated) { headPills += '<span class="anim-shot-tag">' + esc(t('Isolated vocal')) + '</span>'; }
    if (ps.sync_source === 'sync') { headPills += '<span class="anim-shot-tag">' + esc(t('Vocal sync')) + '</span>'; }
    if (ps.beat_locked) { headPills += '<span class="anim-shot-tag">' + esc(t('Beat-locked')) + '</span>'; }
    if (isUpgrading) {
      headPills += '<span class="anim-shot-tag anim-shot-tag-hq">' + esc(t('Upgrading {done}/{total}', { done: ps.hq_done || 0, total: ps.total })) + '</span>';
    } else if (ps.quality === 'draft') {
      headPills += '<span class="anim-shot-tag anim-shot-tag-draft">' + esc(t('Draft 384p')) + '</span>';
    } else {
      headPills += '<span class="anim-shot-tag">' + esc(t('768p')) + '</span>';
    }
    var headActs = '';
    if (!live && ps.can_upgrade) {
      var upLabel = (ps.hq_done || 0) > 0
        ? t('Resume High Quality ({done}/{total})', { done: ps.hq_done, total: ps.total })
        : t('Upgrade to High Quality');
      headActs += '<button type="button" class="primary small" data-shot-act="upgrade" data-name="' + esc(ps.name) + '"' +
        ' title="' + esc(t('Sharpen these exact approved shots to 768p without re-running Stage 1')) + '">' +
        esc(upLabel) + '</button>';
    }
    if (hasFullVideo) {
      var playingFull = selIdx < 0 && A.playing === ps.name;
      var fullBtnCls = (playingFull || (!live && ps.can_upgrade)) ? 'ghost' : 'primary';
      headActs += '<button type="button" class="' + fullBtnCls + ' small" data-shot-act="back" data-name="' + esc(ps.name) + '">' +
        esc(t('Play full video')) + '</button>';
      headActs += '<a class="ghost small" href="' + base() + '/' + encodeURIComponent(ps.name) + '.mp4?download=1&v=' + fullRec.v + '" download>' +
        esc(t('Download')) + '</a>';
    }
    if (ps.done > 1) {
      headActs += '<button type="button" class="anim-chip' + (A.playThrough ? ' on' : '') + '" data-shot-act="toggle-through"' +
        ' title="' + esc(t('Continue playing through each created shot up to the last one')) + '">' + esc(t('Play through')) + '</button>';
    }
    if (ps.done >= 1 && selIdx < 0 && !hasFullVideo) {
      headActs += '<button type="button" class="ghost small" data-shot-act="play-so-far">' +
        esc(ps.done < ps.total ? t('Play so far') : t('Play shots')) + '</button>';
    }
    if (!live && ps.resumable) {
      headActs += '<button type="button" class="primary small" data-shot-act="resume">' + esc(t('Resume')) + '</button>';
    }

    var showHqBadges = isUpgrading || (ps.can_upgrade && (ps.hq_done || 0) > 0);
    var cards = ps.parts.map(function (p) {
      var isSel = selIdx === p.index;
      var isAct = activeIdx === p.index;
      var cls = 'anim-shot-card' + (p.done ? ' done' : '') + (isSel ? ' selected' : '') + (isAct ? ' active' : '');
      var thumb = p.done && p.has_thumb
        ? '<img src="' + base() + '/parts/' + encodeURIComponent(ps.name) + '/' + p.index + '.jpg?v=' + p.v + '" alt="" loading="lazy">'
        : '<span class="anim-shot-ph">' + esc(isAct ? t('Rendering…') : ('#' + (p.index + 1))) + '</span>';
      var hqBadge = (showHqBadges && p.done && p.quality === 'standard')
        ? '<span class="anim-shot-hq">HQ</span>' : '';
      return '<button type="button" class="' + cls + '" data-name="' + esc(ps.name) + '" data-shot-idx="' + p.index + '" data-done="' + (p.done ? '1' : '0') + '"' +
        ' title="' + esc((p.sung || p.prompt || '').slice(0, 140)) + '">' +
        '<span class="anim-shot-thumb">' + thumb + '<span class="anim-shot-num">' + (p.index + 1) + '</span>' + hqBadge + '</span>' +
        '<span class="anim-shot-meta"><span class="anim-cam anim-cam-' + esc(p.camera) + '">' + esc(camLabels[p.camera] || p.camera) + '</span> ' +
        esc(clock(p.at)) + '</span>' +
      '</button>';
    }).join('');

    var insp = '';
    if (selIdx >= 0 && ps.parts[selIdx] && ps.parts[selIdx].done) {
      var sp = ps.parts[selIdx];
      var dkey = ps.name + ':' + sp.index;
      var draftVal = dkey in A.rerollDraft ? A.rerollDraft[dkey] : sp.prompt;
      insp = '<div class="anim-shot-insp">' +
        '<div class="anim-shot-insp-head">' +
          '<strong>' + esc(t('Shot {n}', { n: sp.index + 1 })) + ' · ' + esc(clock(sp.at)) + '–' + esc(clock(sp.until)) + ' · ' + esc(camLabels[sp.camera] || sp.camera) + '</strong>' +
          (sp.sung ? '<span class="anim-shot-sung">“' + esc(sp.sung) + '”</span>' : '') +
          '<span class="anim-shot-insp-acts">' +
            (!live && ps.complete ? '<button type="button" class="primary small" data-shot-act="reroll" data-name="' + esc(ps.name) + '" data-index="' + sp.index + '">' + esc(t('Re-roll this shot')) + '</button>' : '') +
            (dkey in A.rerollDraft ? '<button type="button" class="ghost small" data-shot-act="reset-prompt" data-name="' + esc(ps.name) + '" data-index="' + sp.index + '">' + esc(t('Reset')) + '</button>' : '') +
            '<button type="button" class="ghost small" data-shot-act="close-insp" title="' + esc(t('Close')) + '">&times;</button>' +
          '</span>' +
        '</div>' +
        '<textarea class="anim-shot-prompt" data-key="' + esc(dkey) + '" rows="2"' + (live || !ps.complete ? ' readonly' : '') + '>' + esc(draftVal) + '</textarea>' +
      '</div>';
    }

    var prevScroll = (dock.querySelector('.anim-shots-row') || {}).scrollLeft || 0;
    dock.innerHTML =
      '<div class="anim-shots-head">' +
        '<span class="anim-shots-title">' + esc(t('Shots ({done}/{total})', { done: ps.done, total: ps.total })) + '</span>' +
        headPills +
        '<span class="anim-shots-acts">' + headActs + '</span>' +
      '</div>' +
      '<div class="anim-shots-row">' + cards + '</div>' +
      insp;
    var rowEl = dock.querySelector('.anim-shots-row');
    if (rowEl && prevScroll) { rowEl.scrollLeft = prevScroll; }
    if (rowEl && selIdx >= 0) {
      var selCard = rowEl.querySelector('.anim-shot-card.selected');
      if (selCard && selCard.scrollIntoView) { selCard.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
    }
  }

  function paintStage(wrap) {
    if (!wrap) { return; }
    if (wrap.parentElement) { wrap.parentElement.classList.add('art-stage-animate'); }
    var frame = document.getElementById('art-anim-frame');
    if (!frame) {
      frame = document.createElement('div');
      frame.id = 'art-anim-frame';
      frame.className = 'art-anim-frame hidden';
      frame.innerHTML = '<div class="art-anim-label" id="art-anim-label"></div>' +
        '<div class="art-anim-media"><video id="art-anim-video" controls loop playsinline preload="metadata"></video></div>';
      wrap.appendChild(frame);
      // One sound at a time: the video starting pauses the take in the bottom player, and the player starting
      // pauses the video (oneSound, below).
      var vidEl = frame.querySelector('video');
      vidEl.addEventListener('play', function () {
        var main = document.getElementById('audio');
        if (main && !main.paused) { main.pause(); }
      });
      vidEl.addEventListener('ended', function () {
        if (!A.playingPart || !A.playThrough || !A.data || !A.data.parts) { return; }
        var psCur = A.data.parts[A.playingPart.name];
        if (!psCur || !psCur.parts) { return; }
        var next = null;
        for (var k = A.playingPart.index + 1; k < psCur.parts.length; k++) {
          var cand = psCur.parts[k];
          if (cand && cand.done && cand.has_clip) { next = cand; break; }
        }
        if (!next) { return; }
        A.playingPart = { name: psCur.name, index: next.index, format: psCur.format || 'square', v: next.v };
        A.autoPlayNext = true;
        A.shotsSig = '';
        repaintFoot();
      });
      oneSound();
    }
    paintShots(wrap.parentElement);

    var cover = document.getElementById('art-canvas-frame');
    var video = document.getElementById('art-anim-video');
    var src = null, fmt = 'square', label = '', isPart = false;

    if (A.playingPart && A.data && A.data.parts && A.data.parts[A.playingPart.name]) {
      var ps = A.data.parts[A.playingPart.name];
      var sp = ps.parts && ps.parts[A.playingPart.index];
      if (sp && sp.has_clip) {
        src = base() + '/parts/' + encodeURIComponent(ps.name) + '/' + sp.index + '.mp4?v=' + sp.v;
        fmt = ps.format || 'square';
        label = '';
        isPart = true;
      }
    }
    if (!src) {
      var name = A.playing;
      var info = null;
      if (name && A.data) {
        if (A.data.preview && A.data.preview.name === name) { info = { v: A.data.preview.v, format: A.data.preview.format, preview: true }; }
        (A.data.renders || []).forEach(function (r) { if (r.name === name) { info = { v: r.v, format: r.format }; } });
      }
      if (info) {
        src = base() + '/' + encodeURIComponent(name) + '.mp4?v=' + info.v;
        fmt = info.format;
        label = info.preview ? t('Preview') : '';
      }
    }
    if (!src) {
      frame.classList.add('hidden');
      if (cover) { cover.classList.remove('hidden'); }
      return;
    }
    video.loop = !(isPart && A.playThrough);
    if (video.dataset.src !== src) {
      video.dataset.src = src;
      video.src = src;
    }
    if (A.autoPlayNext) {
      A.autoPlayNext = false;
      video.play().catch(function () {});
    }
    frame.dataset.format = fmt;
    document.getElementById('art-anim-label').textContent = label;
    frame.classList.remove('hidden');
    if (cover) { cover.classList.add('hidden'); }
  }

  function oneSound() {
    var main = document.getElementById('audio');
    if (!main || main.dataset.animWatch) { return; }
    main.dataset.animWatch = '1';
    main.addEventListener('play', function () {
      var video = document.getElementById('art-anim-video');
      if (video && !video.paused) { video.pause(); }
    });
  }

  /* Space while a video is on the stage plays or pauses it, rather than the take in the bottom player.  True when
     it did. */
  function toggleVideo() {
    var frame = document.getElementById('art-anim-frame');
    var video = document.getElementById('art-anim-video');
    if (!frame || !video || frame.classList.contains('hidden') || !frame.offsetParent || !video.currentSrc) { return false; }
    if (video.paused) { video.play().catch(function () {}); } else { video.pause(); }
    return true;
  }

  function leaveStage() {
    A.entered = false;
    A.shotsSig = '';
    var frame = document.getElementById('art-anim-frame');
    var shots = document.getElementById('art-anim-shots');
    var cover = document.getElementById('art-canvas-frame');
    var stage = document.querySelector('#artwork-shell .art-stage');
    if (stage) { stage.classList.remove('art-stage-animate'); }
    if (frame) {
      frame.classList.add('hidden');
      var video = document.getElementById('art-anim-video');
      if (video && !video.paused) { video.pause(); }
    }
    if (shots) { shots.classList.add('hidden'); }
    if (cover) { cover.classList.remove('hidden'); }
    hideFoot();
    if (A.poll) { clearTimeout(A.poll); A.poll = null; }
  }

  /* The Storyboard window (storyboard.js, loaded the first time it is asked for): it changes A.settings and saves
     them through here, and the tab shows the start of what it wrote when it closes. */
  function openBoard() {
    function go() {
      window.Storyboard.open({
        takeId: A.takeId, data: A.data, settings: function () { return A.settings; },
        format: function () { return A.format || 'square'; },
        coverUrl: A.cover, save: saveSoon,
        closed: function () { refreshEstimate(); repaint(); },
        previewShot: function (at, seconds) { start(true, false, { start: at, seconds: seconds }); },
        api: api
      });
    }
    if (window.Storyboard) { go(); return; }
    var own = document.querySelector('script[src*="/static/animate.js"]');
    var tag = document.createElement('script');
    tag.src = '/static/storyboard.js' + (own && own.src.indexOf('?') >= 0 ? own.src.slice(own.src.indexOf('?')) : '');
    tag.onload = go;
    document.head.appendChild(tag);
  }

  /* What the Save window asks: whether the take has a whole-song animation for its video. */
  function hasVideo(takeId) {
    return api('/api/takes/' + encodeURIComponent(takeId) + '/animation').then(function (d) {
      return (d.renders || []).some(function (r) { return r.length === 'full'; });
    }).catch(function () { return false; });
  }

  window.ArtAnimate = {
    renderTab: renderTab,
    wireTab: wireTab,
    paintFoot: paintFoot,
    hideFoot: hideFoot,
    paintStage: paintStage,
    leave: leaveStage,
    hasVideo: hasVideo,
    toggleVideo: toggleVideo,
    reload: function () { if (A.takeId) { load(A.takeId); } }
  };
})();
