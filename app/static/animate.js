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

  var A = {
    takeId: null,
    data: null,          // GET /animation
    settings: null,
    format: 'square',
    length: 'full',
    clipSeconds: 30,
    clipStart: '',       // '' finds the loudest part
    playing: null,       // the name of the video on the stage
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
      A.playing = null;
      A.error = '';
    }
    A.loading = true;
    return api(base()).then(function (data) {
      if (A.takeId !== takeId) { return; }
      A.data = data;
      if (!A.settings) { A.settings = data.settings; }
      A.loading = false;
      // A video made from an earlier cover is listed (marked) but not put on the stage: the stage shows the cover.
      if (A.playing && stalePlaying(data)) { A.playing = null; }
      if (!A.playing && data.preview && !data.preview.stale_picture) { A.playing = data.preview.name; }
      schedulePoll();
      repaint();
    }).catch(function (err) {
      A.loading = false;
      A.error = err.message || String(err);
      repaint();
    });
  }

  function stalePlaying(data) {
    if (data.preview && data.preview.name === A.playing) { return Boolean(data.preview.stale_picture); }
    var r = (data.renders || []).filter(function (x) { return x.name === A.playing; })[0];
    return !r || Boolean(r.stale_picture);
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
        }
        schedulePoll();
        // Only the foot while it runs: painting the whole tab would take a slider out of the hand moving it.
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
    if (!d.available) {
      html += '<div class="art-notice-inline anim-unavailable">' + esc(d.engine_kind === 'comfyui'
        ? t('The engine cannot animate yet: rebuild it (docker compose build engine) and start it again.')
        : t('Animation needs the ComfyUI engine.')) + '</div>';
    }
    var timing = d.timing;
    html += '<p class="art-hint anim-timing">' + esc(timing && timing.bpm
      ? t('In time with the take: {bpm} bpm, {sections} sections from the score, and the beats in the audio.', { bpm: Math.round(timing.bpm), sections: (timing.sections || []).length || 1 })
      : t('In time with the take: the tempo and beats come from the audio.')) + '</p>';

    // How it is made: the cover moved by itself, or a video model's take on it
    var ltx = s.engine === 'ltx';
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Made by')) + '</div>' +
      seg('engine', [['picture', 'Moving picture'], ['ltx', 'Video model']], s.engine || 'picture');
    if (ltx) {
      if (!d.ltx) {
        html += '<p class="art-hint anim-error">' + esc(t('The video model (LTX-2.5) is not installed in the engine.')) + '</p>';
      }
      html += '<p class="art-hint">' + esc(t('LTX-2.5 makes a video from the cover, hearing the take. Say what happens in it.')) + '</p>' +
        '<textarea id="anim-ltx-prompt" class="anim-ltx-prompt" rows="8">' + esc(s.ltx_prompt || d.ltx_prompt_default || '') + '</textarea>' +
        '<p class="art-hint">' + esc(t('It starts from the picture\'s own description: change it to say how things move. Each run is new: make it again for another take on it.')) + '</p>' +
        '<p class="art-hint anim-cues-hint">' + esc(t('Cues, a line each: "0:45 they begin to dance" from a time in the song, or "chorus: the camera rises" at each chorus ("chorus 2:" for one). The buttons below add one at a section. Add "new" for a new scene ("1:30 new: a wide shot of the city"), and "new picture 2" to start it from an earlier cover.')) +
        '' +
        (s.ltx_prompt ? ' <button type="button" class="link" data-anim-ltx-reset>' + esc(t('Back to the description')) + '</button>' : '') + '</p>';
      if (d.ltx_enhancer) {
        html += '<label class="art-toggle">' +
          '<span class="art-toggle-text"><strong>' + esc(t('Prompt enhancer')) + '</strong>' +
          '<small>' + esc(t('Gemma rewrites each part in the style LTX was trained on, looking at its first frame. It takes longer.')) + '</small></span>' +
          '<input type="checkbox" data-anim-enhance' + (s.ltx_enhance ? ' checked' : '') + '>' +
          '<span class="art-toggle-track" aria-hidden="true"></span></label>';
      }
      html += '<label class="art-toggle">' +
        '<span class="art-toggle-text"><strong>' + esc(t('Sung words')) + '</strong>' +
        '<small>' + esc(t('Each part is told the words sung in it, for the singer\'s lips to follow.')) + '</small></span>' +
        '<input type="checkbox" data-anim-words' + (s.ltx_words !== false ? ' checked' : '') + '>' +
        '<span class="art-toggle-track" aria-hidden="true"></span></label>';
      html += '<label class="art-toggle">' +
        '<span class="art-toggle-text"><strong>' + esc(t('Cut away')) + '</strong>' +
        '<small>' + esc(t('Every other sung line cuts to a story shot instead of the singer.')) + '</small></span>' +
        '<input type="checkbox" data-anim-cutaways' + (s.ltx_cutaways !== false ? ' checked' : '') + '>' +
        '<span class="art-toggle-track" aria-hidden="true"></span></label>';
      var singerHist = d.history || [];
      html += '<div class="art-field"><label>' + esc(t('Singer picture')) + '</label>' +
        '<div class="anim-pics">' +
          '<button type="button" class="anim-pic' + (!s.ltx_singer ? ' on' : '') + '" data-anim-singer="" title="' + esc(t('The cover')) + '">' +
            '<img src="' + esc(ctx.coverUrl) + '" alt=""></button>' +
          singerHist.map(function (h) {
            return '<button type="button" class="anim-pic' + (s.ltx_singer === h.id ? ' on' : '') + '" data-anim-singer="' + esc(h.id) + '">' +
              '<img src="/api/takes/' + encodeURIComponent(A.takeId) + '/art/history/' + encodeURIComponent(h.id) + '.png?v=' + esc(h.v || '') + '" alt="" loading="lazy"></button>';
          }).join('') +
        '</div>' +
        '<p class="art-hint">' + esc(t('Each section\'s singing starts from this picture. A head-and-shoulders portrait made in the Artwork studio works best.')) + '</p></div>';
      var cueSecs = ltxSections(d);
      if (cueSecs.length && d.storyline) {
        html += '<div class="anim-story-row">' +
          '<button type="button" class="ghost small" data-anim-storyline' + (A.storyBusy ? ' disabled' : '') + '>' +
            esc(A.storyBusy ? t('Writing…') : t('Write a storyline')) + '</button>' +
          (A.storyPrev != null && !A.storyBusy ? ' <button type="button" class="link" data-anim-story-undo>' + esc(t('Undo')) + '</button>' : '') +
          '<span class="art-hint">' + esc(d.storyline === 'gemma' ? t('Gemma writes what happens in each section, from the description and the words.') : t('The external LLM writes what happens in each section, from the description and the words.')) + '</span>' +
        '</div>' +
        (A.storyError ? '<p class="art-hint anim-error">' + esc(A.storyError) + '</p>' : '');
      }
      if (cueSecs.length) {
        html += '<div class="art-field"><label>' + esc(t('Add a cue at')) + '</label>' +
          '<div class="anim-chips">' + cueSecs.map(function (c) {
            return '<button type="button" class="anim-chip" data-anim-cue="' + esc(c.cue) + '" title="' + esc(clock(c.start)) + '">' +
              esc(c.label) + ' <span class="anim-cue-at">' + esc(clock(c.start)) + '</span></button>';
          }).join('') + '</div></div>';
      }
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

    html += renderVideos();
    return html;
  }

  // The score's sections as cues: each one's name, numbered where a name comes more than once ("chorus 2").
  function ltxSections(d) {
    var secs = (d && d.timing && d.timing.sections) || [];
    var count = {}, seen = {};
    secs.forEach(function (x) { count[x.name] = (count[x.name] || 0) + 1; });
    return secs.filter(function (x) { return x.name && x.name !== 'silence'; }).map(function (x) {
      seen[x.name] = (seen[x.name] || 0) + 1;
      var cue = count[x.name] > 1 ? x.name + ' ' + seen[x.name] : x.name;
      return { cue: cue, start: x.start, label: cue.charAt(0).toUpperCase() + cue.slice(1) };
    });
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
        var stale = r.stale_picture ? t('the cover has changed since') : (r.stale_settings ? t('the settings have changed since') : '');
        return '<div class="anim-video' + (A.playing === r.name ? ' playing' : '') + '">' +
          '<button type="button" class="link anim-video-name" data-anim-play="' + esc(r.name) + '">' + esc(what) + '</button>' +
          '<span class="anim-video-meta">' + esc(when(r.made)) + (stale ? ' · <em>' + esc(stale) + '</em>' : '') + '</span>' +
          '<span class="anim-video-acts">' +
            '<a class="ghost small" href="' + base() + '/' + encodeURIComponent(r.name) + '.mp4?download=1&v=' + r.v + '" download>' + esc(t('Download')) + '</a>' +
            '<button type="button" class="ghost small" data-anim-del="' + esc(r.name) + '" title="' + esc(t('Delete this video')) + '">&times;</button>' +
          '</span>' +
        '</div>';
      }).join('') +
      '<p class="art-hint">' + esc(t('The newest whole-song video is the one the take’s Save → Video can use.')) + '</p>' +
    '</div>';
  }

  function wireTab(body) {
    body.querySelectorAll('[data-anim-seg]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var b = e.target.closest('button[data-v]');
        if (!b) { return; }
        var name = group.dataset.animSeg, v = b.dataset.v;
        if (name === 'format') { A.format = v; }
        else if (name === 'length') { A.length = v; }
        else if (name === 'clip') { A.clipSeconds = Number(v); }
        else { A.settings[name] = v; saveSoon(); }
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
    var ltxPrompt = body.querySelector('#anim-ltx-prompt');
    if (ltxPrompt) { ltxPrompt.addEventListener('input', function () { A.settings.ltx_prompt = ltxPrompt.value; saveSoon(); }); }
    var enhanceBox = body.querySelector('[data-anim-enhance]');
    if (enhanceBox) { enhanceBox.addEventListener('change', function () { A.settings.ltx_enhance = enhanceBox.checked; saveSoon(); }); }
    var cutBox = body.querySelector('[data-anim-cutaways]');
    if (cutBox) { cutBox.addEventListener('change', function () { A.settings.ltx_cutaways = cutBox.checked; saveSoon(); }); }
    body.querySelectorAll('[data-anim-singer]').forEach(function (b) {
      b.addEventListener('click', function () {
        A.settings.ltx_singer = b.dataset.animSinger || '';
        body.querySelectorAll('[data-anim-singer]').forEach(function (x) { x.classList.toggle('on', x === b); });
        saveSoon();
      });
    });
    var wordsBox = body.querySelector('[data-anim-words]');
    if (wordsBox) { wordsBox.addEventListener('change', function () { A.settings.ltx_words = wordsBox.checked; saveSoon(); }); }
    body.querySelectorAll('[data-anim-cue]').forEach(function (b) {
      b.addEventListener('click', function () {
        var box = body.querySelector('#anim-ltx-prompt');
        if (!box) { return; }
        var text = box.value.replace(/\s+$/, '');
        box.value = text + (text ? '\n' : '') + b.getAttribute('data-anim-cue') + ': ';
        A.settings.ltx_prompt = box.value;
        saveSoon();
        box.focus();
        box.selectionStart = box.selectionEnd = box.value.length;
        box.scrollTop = box.scrollHeight;
      });
    });
    var story = body.querySelector('[data-anim-storyline]');
    if (story) {
      story.addEventListener('click', function () {
        var box = body.querySelector('#anim-ltx-prompt');
        var current = box ? box.value : (A.settings.ltx_prompt || '');
        A.storyBusy = true;
        A.storyError = '';
        repaint();
        api(base() + '/storyline', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text: current, singer: A.settings.ltx_singer || '' }) })
          .then(function (r) {
            A.storyPrev = current;
            A.settings.ltx_prompt = r.text;
            saveSoon();
          })
          .catch(function (err) { A.storyError = tr(err.message || String(err)); })
          .then(function () { A.storyBusy = false; repaint(); });
      });
    }
    var storyUndo = body.querySelector('[data-anim-story-undo]');
    if (storyUndo) {
      storyUndo.addEventListener('click', function () {
        A.settings.ltx_prompt = A.storyPrev || '';
        A.storyPrev = null;
        saveSoon();
        repaint();
      });
    }
    var ltxReset = body.querySelector('[data-anim-ltx-reset]');
    if (ltxReset) { ltxReset.addEventListener('click', function () { A.settings.ltx_prompt = ''; saveSoon(); repaint(); }); }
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
      b.addEventListener('click', function () { A.playing = b.dataset.animPlay; repaint(); });
    });
    body.querySelectorAll('[data-anim-del]').forEach(function (b) {
      b.addEventListener('click', function () {
        var name = b.dataset.animDel;
        api(base() + '/' + encodeURIComponent(name), { method: 'DELETE' }).then(function (r) {
          A.data.renders = r.renders;
          if (A.playing === name) { A.playing = A.data.preview ? A.data.preview.name : null; }
          repaint();
        }).catch(function (err) { A.error = err.message; repaint(); });
      });
    });
  }

  /* ------------------------------------------------------------ the foot: Preview, Make video, progress */

  var STAGES = { 'Sending it to the engine': 'Sending it to the engine', 'Waiting for the GPU': 'Waiting for the GPU',
    'Reading the beat and the depth': 'Reading the beat and the depth', 'Drawing the frames': 'Drawing the frames',
    'Adding the sound': 'Adding the sound', 'Making the video': 'Making the video' };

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
        if (b.dataset.animAct === 'preview') { start(true); }
        if (b.dataset.animAct === 'render') { start(false); }
        if (b.dataset.animAct === 'stop') { stop(); }
      });
    }
    box.classList.remove('hidden');
    var d = A.data, j = d && d.job;
    var live = jobLive();
    var can = Boolean(d && d.available && ctx.hasPicture && !live && (!A.settings || A.settings.engine !== 'ltx' || d.ltx));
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
    }
    var what = A.length === 'clip' ? t('Make the {n} s clip', { n: A.clipSeconds }) : t('Make the video');
    box.innerHTML =
      '<div class="anim-foot-row">' +
        '<button type="button" class="ghost" data-anim-act="preview"' + (can ? '' : ' disabled') + ' title="' + esc(t('A few seconds, small, to judge the settings')) + '">' + esc(t('Preview')) + '</button>' +
        '<button type="button" class="primary art-generate-btn" data-anim-act="render"' + (can ? '' : ' disabled') + '>' + esc(what) + '</button>' +
      '</div>' + status;
  }

  function hideFoot() {
    var box = document.getElementById('art-anim-foot');
    if (box) { box.classList.add('hidden'); }
  }

  function start(preview) {
    var s = studio();
    if (!s || !A.settings) { return; }
    A.error = '';
    var text = s.textLayer();
    var startAt = A.clipStart === '' ? null : Math.max(0, Number(A.clipStart) || 0);
    var body = { preview: preview, format: A.format, length: A.length, clip_seconds: A.clipSeconds,
      start: (preview || A.length === 'clip') ? startAt : null, settings: A.settings, text_png: text.png, box: text.box };
    if (A.saveTimer) { clearTimeout(A.saveTimer); A.saveTimer = null; }
    api(base() + '/render', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) {
        A.data.job = r.job;
        schedulePoll();
        repaintFoot();
      })
      .catch(function (err) { A.error = err.message || String(err); repaint(); });
  }

  function stop() {
    api(base() + '/cancel', { method: 'POST' }).then(function (r) { A.data.job = r.job; repaint(); })
      .catch(function (err) { A.error = err.message; repaint(); });
  }

  /* ------------------------------------------------------------ the stage: the video playing */

  function paintStage(wrap) {
    if (!wrap) { return; }
    var frame = document.getElementById('art-anim-frame');
    if (!frame) {
      frame = document.createElement('div');
      frame.id = 'art-anim-frame';
      frame.className = 'art-anim-frame hidden';
      frame.innerHTML = '<video id="art-anim-video" controls loop playsinline preload="metadata"></video>' +
        '<div class="art-anim-label" id="art-anim-label"></div>';
      wrap.appendChild(frame);
    }
    var cover = document.getElementById('art-canvas-frame');
    var video = document.getElementById('art-anim-video');
    var name = A.playing;
    var info = null;
    if (name && A.data) {
      if (A.data.preview && A.data.preview.name === name) { info = { v: A.data.preview.v, format: A.data.preview.format, preview: true }; }
      (A.data.renders || []).forEach(function (r) { if (r.name === name) { info = { v: r.v, format: r.format }; } });
    }
    if (!info) {
      frame.classList.add('hidden');
      if (cover) { cover.classList.remove('hidden'); }
      return;
    }
    var src = base() + '/' + encodeURIComponent(name) + '.mp4?v=' + info.v;
    if (video.dataset.src !== src) {
      video.dataset.src = src;
      video.src = src;
    }
    frame.dataset.format = info.format;
    document.getElementById('art-anim-label').textContent = info.preview ? t('Preview') : '';
    frame.classList.remove('hidden');
    if (cover) { cover.classList.add('hidden'); }
  }

  function leaveStage() {
    A.entered = false;
    var frame = document.getElementById('art-anim-frame');
    var cover = document.getElementById('art-canvas-frame');
    if (frame) {
      frame.classList.add('hidden');
      var video = document.getElementById('art-anim-video');
      if (video && !video.paused) { video.pause(); }
    }
    if (cover) { cover.classList.remove('hidden'); }
    hideFoot();
    if (A.poll) { clearTimeout(A.poll); A.poll = null; }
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
    reload: function () { if (A.takeId) { load(A.takeId); } }
  };
})();
