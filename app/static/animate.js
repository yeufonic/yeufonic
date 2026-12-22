/* The Artwork studio's Animate tab (#86): a music video of the take, or its cover moving in time with it.

   The music video (the video model) has a short way: who is in it, a look and a shape, then a look over the scenes
   before any of it is made.  Everything else sits behind More control, with the Storyboard window (storyboard.js).
   The moving cover is drawn from the picture itself (YeufonicAnimate).  Either way the engine draws the frames on the
   GPU and the app adds the sound; the shots, the videos kept and the earlier ones are shown on the stage and listed
   here.  artwork.js owns the studio; it calls in here to paint the tab, its foot and the stage, and hands over what
   only it knows: the take, its picture and the cover's text, drawn as a picture of its own. */
(function () {
  'use strict';

  var t = (window._I18N && window._I18N.t) || function (s, vars) {
    return String(s).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] != null ? vars[k] : m; });
  };

  var tr = (window._I18N && window._I18N.tr) || function (s) { return s; };
  var tn = (window._I18N && window._I18N.tn) || function (n, one, many) { return t(n === 1 ? one : many, { n: n }); };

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
  var LTX_QUALITIES = [['draft', 'Quick draft'], ['standard', 'High quality']];
  var LTX_PACINGS = [['quick', 'Quick cuts'], ['balanced', 'Balanced'], ['long', 'Long takes']];
  var LTX_CUTAWAYS = [['none', 'None'], ['some', 'Some'], ['many', 'Many'], ['all', 'Only scenes']];
  var LTX_TRANSITIONS = [['cut', 'Cut'], ['fade', 'Dissolve'], ['fadeblack', 'Fade black'],
    ['fadewhite', 'Flash'], ['smoothleft', 'Wipe'], ['hblur', 'Blur']];
  // The short way's looks (animation.LOOKS has what each one sets)
  var LOOKS = [['cover', 'Like the cover', 'The world of the picture'], ['performance', 'Performance', 'Mostly the singer'],
    ['story', 'Story', 'Scenes between the lines'], ['dreamy', 'Dreamy', 'Slow, soft and golden'],
    ['neon', 'Neon city', 'Night, rain, quick cuts'], ['country', 'Open country', 'Wide skies, warm light']];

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
    playingVersion: null,   // { name, id, v, format } while an earlier video is on the stage
    scenes: null,        // the name of the planned video whose scenes are being looked over
    more: false,         // More control is open
    quick: null,         // the short way's answers: { who, singer, describe, look }
    want: '',            // the take the studio is being opened for a music video of
    uploading: false,
    shotDraft: {},       // 'name:index' -> what was typed for a shot
    shotsSig: '',        // prevents rebuilding the shot strip DOM on unchanged polls
    poll: null,
    saveTimer: null,
    unsaved: null,       // { takeId, settings } not yet sent
    loading: false,
    error: ''
  };

  try { A.more = localStorage.getItem('yeufonic-video-more') === '1'; } catch (e) { /* closed each time */ }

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

  function ask(o) {
    return typeof window.confirmModal === 'function' ? window.confirmModal(o) : Promise.resolve(window.confirm(o.message));
  }

  function post(path, body) {
    return api(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
  }

  // An app from before the short way (this script can be newer than the app until it is restarted)
  function current() { return Boolean(A.data && A.data.looks); }
  function isLtx() { return Boolean(A.settings && A.settings.engine === 'ltx'); }
  function quickMode() { return isLtx() && current() && !A.more; }

  function load(takeId) {
    flushSave();
    if (takeId !== A.takeId) {
      A.takeId = takeId;
      A.data = null;
      A.settings = null;
      A.format = 'square';
      A.formatPicked = false;
      A.playing = null;
      A.playingPart = null;
      A.playingVersion = null;
      A.scenes = null;
      A.quick = null;
      A.shotDraft = {};
     
      A.shotsSig = '';
      A.error = '';
    }
    A.loading = true;
    return api(base()).then(function (data) {
      if (A.takeId !== takeId) { return; }
      A.data = data;
      if (!A.settings) { A.settings = data.settings; }
      if (A.want === takeId) { A.settings.engine = 'ltx'; }
      A.want = '';
      A.loading = false;
      // Sync target shape/length with a live render so returning to the tab immediately shows its progress & strip.
      if (jobLive() && !data.job.task) {
        if (data.job.format) { A.format = data.job.format; }
        if (!data.job.preview && (data.job.length === 'full' || data.job.length === 'clip')) { A.length = data.job.length; }
      } else if (!A.formatPicked && data.renders && data.renders.length && data.renders[0].format) {
        A.format = data.renders[0].format;
      } else if (!A.formatPicked && isLtx()) {
        A.format = 'landscape';
      }
      A.shotsSig = '';
      // A video planned and not yet made shows its scenes, unless something newer is there to watch
      if (!A.scenes && !A.playing) {
        var newest = data.renders && data.renders.length ? data.renders[0].made : 0;
        Object.keys(data.parts || {}).forEach(function (n) {
          if (data.parts[n].prepared && data.parts[n].updated > newest) { A.scenes = n; A.format = data.parts[n].format || A.format; }
        });
      }
      if (A.scenes && !(data.parts[A.scenes] && data.parts[A.scenes].prepared)) { A.scenes = null; }
      // Show the newest finished video (or preview) on the stage automatically when opening Animate.
      if (A.playing && !hasRenderOrPreview(data, A.playing)) { A.playing = null; }
      if (!A.playing) {
        if (data.renders && data.renders.length) { A.playing = data.renders[0].name; }
        else if (data.preview) { A.playing = data.preview.name; }
      }
      schedulePoll();
      repaint();
    }).catch(function (err) {
      if (A.takeId !== takeId) { return; }
      A.loading = false;
      A.error = tr(err.message || String(err));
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
    var takeId = A.takeId;
    A.poll = setTimeout(function () {
      var before = A.data && A.data.job;
      api(base() + (current() ? '/progress' : '')).then(function (data) {
        if (A.takeId !== takeId || !A.data) { return; }
        var j = data.job;
        A.data.job = j;
        Object.keys(data.parts || {}).forEach(function (n) {
          if (data.parts[n]) { A.data.parts = A.data.parts || {}; A.data.parts[n] = data.parts[n]; }
        });
        // Another job of this take's that waited its turn is followed like the first
        if (!before || (j && j.id === before.id && (j.state === 'queued' || j.state === 'running'))) {
          schedulePoll();
          repaintFoot();       // painting the whole tab would take a slider out of hand
          return;
        }
        jobEnded(before, j);
      }).catch(function () { if (A.takeId === takeId) { schedulePoll(); } });
    }, 1200);
  }

  function jobEnded(before, j) {
    if (j && j.state === 'done' && !j.task) {
      var name = (j.result && j.result.name) || j.target_name || '';
      var ps = A.data.parts && A.data.parts[name];
      A.playingPart = null;
      A.playingVersion = null;
      if (ps && ps.prepared) {
        A.scenes = name;
        if (j.edit) { A.playingPart = { name: name, index: j.edit.index }; }
      } else if (name) {
        A.scenes = null;
        A.playing = name;   // what was just made goes on the stage
        if (j.edit) { A.playingPart = { name: name, index: j.edit.index }; }
      }
      if (j.edit) { delete A.shotDraft[name + ':' + j.edit.index]; }
    }
    if (before && before.prepare) { A.unsaved = null; A.settings = null; A.quick = null; }     // the short way fills in the Storyboard
    load(A.takeId);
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
    A.unsaved = { takeId: A.takeId, settings: A.settings };
    A.saveTimer = setTimeout(flushSave, 500);
  }

  function flushSave() {
    if (A.saveTimer) { clearTimeout(A.saveTimer); A.saveTimer = null; }
    var u = A.unsaved;
    A.unsaved = null;
    return u && u.settings ? saveNow(u.takeId, u.settings) : Promise.resolve();
  }

  function saveNow(takeId, settings) {
    return api('/api/takes/' + encodeURIComponent(takeId) + '/animation/settings',
      { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(settings) })
      .then(function (r) { if (A.data && A.takeId === takeId) { A.data.settings = r.settings; } })
      .catch(function (err) {
        if (A.takeId === takeId && isShown()) { A.error = t('Could not save the settings: {message}', { message: tr(err.message) }); repaintFoot(); }
      });
  }

  /* One of the Storyboard's jobs (a picture, the angles, the scenes, the cuts, the story): asked for, then followed
     to its result.  `told` hears of each change on the way.  An app from before these were jobs answers at once. */
  function runTask(path, body, told) {
    return post(path, body).then(function (r) {
      if (!r.job) { return r; }
      return new Promise(function (done, failed) {
        var misses = 0;
        (function look(job) {
          if (told) { told(job); }
          if (job.state === 'done') { done(job.result || {}); return; }
          if (job.state === 'cancelled') { var stopped = new Error(t('Stopped')); stopped.stopped = true; failed(stopped); return; }
          if (job.state === 'failed') { failed(new Error(job.error || t('It could not be made.'))); return; }
          setTimeout(function next() {
            api('/api/animation/jobs/' + encodeURIComponent(job.id)).then(function (x) { misses = 0; look(x.job); })
              .catch(function (err) {
                misses += 1;
                if (misses > 20) { failed(err); } else { setTimeout(next, 1500); }
              });
          }, 900);
        })(r.job);
      });
    });
  }

  function stopTask(id) { return post('/api/animation/jobs/' + encodeURIComponent(id) + '/cancel'); }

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
    if (ltx && !d.looks) {
      html += '<div class="art-notice-inline">' + esc(t('Yeufonic was updated: restart it to finish, then open this again.')) + '</div>';
    }
    html += seg('engine', [['ltx', 'Music video'], ['picture', 'Moving cover']], s.engine || 'picture');
    if (ltx && !d.ltx) {
      var missing = d.ltx_missing || [];
      html += '<p class="art-hint anim-error">' + esc(missing.length
        ? t('LTX-2.5 is missing model files in the engine: {files}', { files: missing.join(', ') })
        : t('The video model (LTX-2.5) is not installed in the ComfyUI engine.')) + '</p>';
    }
    if (ltx && d.looks && jobLive() && d.job.prepare) {
      // What it is writing is what the controls would change
      return html + '<p class="art-hint">' + esc(t('The story is being written and the scenes drawn. Then you can look them over before the video is made.')) + '</p>' + renderVideos();
    }
    if (ltx && d.looks) {
      if (!A.more) { html += renderQuick(ctx); }
      html += '<button type="button" class="link anim-more" data-anim-more aria-expanded="' + A.more + '">' +
        esc(A.more ? t('Back to the short way') : t('More control')) + '</button>';
      if (!A.more) { return html + renderVideos(); }
    }
    html += renderTiming(d, ltx) + renderVideos();
    if (ltx) { html += renderVideoControls(d, s); }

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

  function renderTiming(d, ltx) {
    var timing = d.timing, line;
    if (ltx && d.sync_source === 'sync') {
      line = t('Timing: synced directly to the vocal waveform.');
    } else if (timing && timing.bpm) {
      line = t('In time with the take: {bpm} bpm, {sections} sections from the score, and the beats in the audio.',
        { bpm: Math.round(timing.bpm), sections: (timing.sections || []).length || 1 });
    } else {
      line = t('In time with the take: the tempo and beats come from the audio.');
    }
    return '<p class="art-hint anim-timing">' + esc(line) + '</p>';
  }

  /* The short way: three questions. */
  function quickNow() {
    var s = A.settings, d = A.data;
    if (!A.quick) {
      var has = Boolean(s.ltx_singer);
      A.quick = { who: d.is_instrumental || s.ltx_cutaways === 'all' ? 'nobody' : (has ? 'picture' : 'cover'),
        singer: s.ltx_singer || '', describe: '', look: (s.ltx_prompt || '').trim() ? 'keep' : 'cover' };
    }
    return A.quick;
  }

  function pictureUrl(spec) {
    if (!spec) { return ''; }
    if (spec.indexOf('u:') === 0) {
      var up = ((A.data && A.data.uploads) || []).filter(function (u) { return 'u:' + u.id === spec; })[0];
      return up ? up.thumb : '';
    }
    return '/api/takes/' + encodeURIComponent(A.takeId) + '/art/history/' + encodeURIComponent(spec) + '.png';
  }

  function portraits(chosen) {
    var all = ((A.data && A.data.uploads) || []).filter(function (u) { return u.kind === 'portrait' || u.kind === 'upload' || !u.kind; });
    var mine = all.filter(function (u) { return u.take_id === A.takeId; });
    var rest = all.filter(function (u) { return u.take_id !== A.takeId; });
    var list = mine.concat(rest).map(function (u) { return 'u:' + u.id; });
    if (chosen && pictureUrl(chosen)) { list = [chosen].concat(list.filter(function (x) { return x !== chosen; })); }
    return list.slice(0, 11);
  }

  function renderQuick(ctx) {
    var d = A.data, q = quickNow();
    var html = '';
    if (!d.is_instrumental) {
      var who = [['picture', 'A photo']];
      if (d.can_draw_portrait) { who.push(['draw', 'Draw someone']); }
      who.push(['cover', 'As on the cover'], ['nobody', 'No one']);
      html += '<div class="art-group"><div class="art-group-head">' + esc(t('Who is singing?')) + '</div>' + seg('quick_who', who, q.who);
      if (q.who === 'picture') {
        html += '<div class="anim-pics">' +
          '<button type="button" class="anim-pic sb-pic-add" data-quick-add title="' + esc(t('Add a photo')) + '" aria-label="' + esc(t('Add a photo')) + '">' + (A.uploading ? '…' : '+') + '</button>' +
          portraits(q.singer).map(function (spec) {
            return '<button type="button" class="anim-pic' + (q.singer === spec ? ' on' : '') + '" data-quick-singer="' + esc(spec) + '" aria-pressed="' + (q.singer === spec) + '">' +
              '<img src="' + esc(pictureUrl(spec)) + '" alt="" loading="lazy"></button>';
          }).join('') + '</div>' +
          '<input type="file" class="hidden" accept="image/*" data-quick-file>' +
          (q.singer ? '' : '<p class="art-hint">' + esc(t('Add or pick a clear photo of a face.')) + '</p>');
      } else if (q.who === 'draw') {
        html += '<textarea class="art-textarea" rows="2" maxlength="1500" data-quick-describe placeholder="' +
          esc(t('A woman in her thirties, short dark hair, denim jacket')) + '">' + esc(q.describe) + '</textarea>';
      } else if (q.who === 'nobody') {
        html += '<p class="art-hint">' + esc(t('Only places and scenes, all the way through.')) + '</p>';
      }
      html += '</div>';
    }
    var looks = LOOKS.filter(function (l) { return d.looks.indexOf(l[0]) >= 0; });
    html += '<div class="art-group"><div class="art-group-head">' + esc(t('What should it look like?')) + '</div><div class="anim-looks">' +
      looks.map(function (l) {
        return '<button type="button" class="anim-look' + (q.look === l[0] ? ' on' : '') + '" data-quick-look="' + l[0] + '" aria-pressed="' + (q.look === l[0]) + '">' +
          '<span class="anim-look-art look-' + l[0] + '"' + (l[0] === 'cover' ? ' style="background-image:url(&quot;' + esc(ctx.coverUrl) + '&quot;)"' : '') + '></span>' +
          '<strong>' + esc(t(l[1])) + '</strong><small>' + esc(t(l[2])) + '</small></button>';
      }).join('') + '</div>' +
      ((A.settings.ltx_prompt || '').trim()
        ? '<button type="button" class="anim-look wide' + (q.look === 'keep' ? ' on' : '') + '" data-quick-look="keep" aria-pressed="' + (q.look === 'keep') + '">' +
          '<strong>' + esc(t('Keep my storyboard')) + '</strong><small>' + esc((A.settings.ltx_prompt || '').trim().split('\n')[0].slice(0, 90)) + '</small></button>'
        : '') + '</div>' +
      '<div class="art-group"><div class="art-group-head">' + esc(t('What shape?')) + '</div>' +
        seg('format', [['landscape', 'Landscape'], ['vertical', 'Vertical'], ['square', 'Square']], A.format) + '</div>';
    return html;
  }

  /* Everything the video model can be told, behind More control. */
  function toggle(attr, title, small, on, extra) {
    return '<label class="art-toggle"><span class="art-toggle-text"><strong>' + esc(title) + (extra || '') + '</strong>' +
      '<small>' + esc(small) + '</small></span><input type="checkbox" ' + attr + (on ? ' checked' : '') + '>' +
      '<span class="art-toggle-track" aria-hidden="true"></span></label>';
  }

  function renderVideoControls(d, s) {
    var said = (s.ltx_prompt || '').split('\n').filter(function (l) { return l.trim(); });
    var angleCount = Array.isArray(s.ltx_singer_angles) ? s.ltx_singer_angles.length : 0;
    var kfCount = s.ltx_section_pics ? Object.keys(s.ltx_section_pics).length : 0;
    var extras = [];
    if (!d.is_instrumental && angleCount > 0) { extras.push(t('{n} singer angles', { n: angleCount + 1 })); }
    if (kfCount > 0) { extras.push(t('{n} scene pictures', { n: kfCount })); }
    var html = '<div class="art-group">' +
      '<div class="anim-board-sum">' +
        '<div class="anim-board-said">' + (said.length
          ? said.slice(0, 3).map(function (l) { return '<span>' + esc(l) + '</span>'; }).join('') +
            (said.length > 3 ? '<span class="anim-board-more">' + esc(t('and {n} more lines', { n: said.length - 3 })) + '</span>' : '')
          : '<span class="anim-board-more">' + esc(t('Nothing set yet: the video follows the picture.')) + '</span>') +
          (extras.length ? '<span class="anim-board-extras">' + esc(extras.join(' · ')) + '</span>' : '') + '</div>' +
        '<button type="button" class="ghost anim-board-btn" data-anim-board>' + esc(t('Storyboard')) + '</button>' +
      '</div>';
    var curQ = (s.ltx_quality === 'fast' || s.ltx_quality === 'draft') ? 'draft' : 'standard';
    html += '<div class="art-field"><label>' + esc(t('Quality')) + '</label>' + seg('ltx_quality', LTX_QUALITIES, curQ) + '</div>';
    if (curQ === 'draft') {
      html += '<p class="art-hint">' + esc(t('Small and quick, to judge the shots. Change any, then finish the same video in high quality.')) + '</p>';
    }
    html += '<div class="art-field"><label>' + esc(t('Pacing')) + '</label>' + seg('ltx_pacing', LTX_PACINGS, s.ltx_pacing || 'balanced') + '</div>';
    if (!d.is_instrumental) {
      html += '<div class="art-field"><label>' + esc(t('Scenes without the singer')) + '</label>' +
        seg('ltx_cutaways', LTX_CUTAWAYS, s.ltx_cutaways || 'some') + '</div>';
    }
    html += '<div class="art-field"><label for="anim-ltx-transition">' + esc(t('Between scenes')) + '</label>' +
      '<select id="anim-ltx-transition">' + LTX_TRANSITIONS.map(function (o) {
        return '<option value="' + o[0] + '"' + ((s.ltx_transition || 'cut') === o[0] ? ' selected' : '') + '>' + esc(t(o[1])) + '</option>';
      }).join('') + '</select></div>';
    html += '<details class="anim-advanced"' + (A.advanced ? ' open' : '') + '><summary>' + esc(t('Advanced')) + '</summary>';
    if (!d.is_instrumental) {
      html += toggle('data-anim-vocal', t('Isolated vocal for lip-sync'),
        t('The singer\'s lips follow the vocal on its own, without the instruments. The video keeps the full mix.'), s.ltx_vocal_audio !== false,
        d.vocal_ready ? ' <span class="anim-pill-ok">' + esc(t('ready')) + '</span>' : '') +
        toggle('data-anim-words', t('Sung words'), t('Each shot is told the words sung in it, for the singer\'s lips to follow.'), s.ltx_words !== false);
    }
    if (d.storyline || d.flux2_ref) {
      html += toggle('data-anim-autoshots', t('A different scene in every shot'),
        t('Writes and draws each scene afresh, so none repeats inside a section.'), s.ltx_auto_shots !== false);
    }
    if (d.ltx_enhancer) {
      html += toggle('data-anim-enhance', t('Prompt enhancer'),
        t('Rewrites short descriptions for the video model. Best with the one above off.'), s.ltx_enhance);
    }
    return html + '</details></div>';
  }

  function clock(sec) {
    var n = Math.max(0, Math.round(Number(sec) || 0));
    return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
  }

  function when(sec) {
    try { return new Date(sec * 1000).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }); }
    catch (e) { return ''; }
  }

  var SHAPES = { square: 'Square', vertical: 'Vertical', landscape: 'Landscape' };

  function videoTitle(format, length, seconds) {
    return t(SHAPES[format] || format || '') + ' · ' + (length === 'clip' ? t('{n} s clip', { n: Math.round(seconds || 0) }) : t('whole song'));
  }

  function draftTag() { return ' <span class="anim-shot-tag anim-shot-tag-draft">' + esc(t('Draft')) + '</span>'; }

  function renderVideos() {
    var list = (A.data && A.data.renders) || [], old = (A.data && A.data.versions) || {};
    var names = list.map(function (r) { return r.name; });
    Object.keys(old).forEach(function (n) { if (names.indexOf(n) < 0 && old[n].length) { names.push(n); } });
    if (!names.length) { return ''; }
    var live = jobLive();
    return '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Videos')) + '</div>' +
      names.map(function (name) {
        var r = list.filter(function (x) { return x.name === name; })[0], html = '';
        if (r) {
          var ps = A.data.parts && A.data.parts[name];
          var isDraft = r.quality === 'draft' || Boolean(ps && ps.can_upgrade);
          var stale = r.stale_picture ? t('the cover has changed since') : (r.stale_settings ? t('the settings have changed since') : '');
          // A new one has been planned in its place: until that is made, this one can still be gone back to
          var its = (old[name] || []).filter(function (v) { return v.current; })[0];
          html = '<div class="anim-video' + (A.playing === name && !A.playingVersion ? ' playing' : '') + '">' +
            '<button type="button" class="link anim-video-name" data-anim-play="' + esc(name) + '">' + esc(videoTitle(r.format, r.length, r.seconds)) + (isDraft ? draftTag() : '') + '</button>' +
            '<span class="anim-video-meta">' + esc(when(r.made)) + (stale ? ' · <em>' + esc(stale) + '</em>' : '') + '</span>' +
            '<span class="anim-video-acts">' +
              (its ? '<button type="button" class="ghost small" data-ver-back data-name="' + esc(name) + '" data-id="' + esc(its.id) + '"' + (live ? ' disabled' : '') +
                ' title="' + esc(t('Go back to this video, in place of the new one')) + '">' + esc(t('Bring back')) + '</button>' : '') +
              '<a class="ghost small" href="' + base() + '/' + encodeURIComponent(name) + '.mp4?download=1&v=' + r.v + '" download>' + esc(t('Download')) + '</a>' +
              '<button type="button" class="ghost small" data-anim-del="' + esc(name) + '"' + (live ? ' disabled' : '') + ' title="' + esc(t('Delete this video')) + '" aria-label="' + esc(t('Delete this video')) + '">&times;</button>' +
            '</span></div>';
        }
        (old[name] || []).forEach(function (v) {
          if (r && v.current) { return; }      // the row above
          var at = name.split('-'), on = A.playingVersion && A.playingVersion.name === name && A.playingVersion.id === v.id;
          var what = t('Earlier') + ' · ' + (r ? when(v.made) : videoTitle(at[0], at[1], 0));
          var ids = ' data-name="' + esc(name) + '" data-id="' + esc(v.id) + '"';
          html += '<div class="anim-video old' + (on ? ' playing' : '') + '">' +
            (v.has_video ? '<button type="button" class="link anim-video-name" data-ver-play' + ids + '>' + esc(what) + '</button>'
              : '<span class="anim-video-name">' + esc(what) + '</span>') +
            '<span class="anim-video-meta">' + esc(v.done < v.shots ? t('{done} of {total} shots made', { done: v.done, total: v.shots }) : tn(v.shots, '{n} shot', '{n} shots')) +
              (v.quality === 'draft' ? ' · ' + esc(t('Draft')) : '') + '</span>' +
            '<span class="anim-video-acts">' +
              '<button type="button" class="ghost small" data-ver-back' + ids + (live ? ' disabled' : '') + ' title="' + esc(t('Swap it with the video there now')) + '">' + esc(t('Bring back')) + '</button>' +
              '<button type="button" class="ghost small" data-ver-del' + ids + (live ? ' disabled' : '') + ' title="' + esc(t('Delete this video')) + '" aria-label="' + esc(t('Delete this video')) + '">&times;</button>' +
            '</span></div>';
        });
        return html;
      }).join('') + '</div>';
  }

  function wireTab(body) {
    body.querySelectorAll('[data-anim-seg]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var b = e.target.closest('button[data-v]');
        if (!b) { return; }
        var name = group.dataset.animSeg, v = b.dataset.v;
        if (name === 'format') { A.format = v; A.formatPicked = true; }
        else if (name === 'quick_who') { quickNow().who = v; }
        else if (name === 'length') { A.length = v; }
        else if (name === 'clip') { A.clipSeconds = Number(v); }
        else {
          A.settings[name] = v;
          if (name === 'ltx_cutaways') { A.settings.ltx_director_cuts = {}; }   // how many was asked for again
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
    var transition = body.querySelector('#anim-ltx-transition');
    if (transition) { transition.addEventListener('change', function () { A.settings.ltx_transition = transition.value; saveSoon(); }); }
    var advanced = body.querySelector('.anim-advanced');
    if (advanced) { advanced.addEventListener('toggle', function () { A.advanced = advanced.open; }); }
    var more = body.querySelector('[data-anim-more]');
    if (more) {
      more.addEventListener('click', function () {
        A.more = !A.more;
        try { localStorage.setItem('yeufonic-video-more', A.more ? '1' : '0'); } catch (e) { /* asked again next time */ }
        A.quick = null;
        A.shotsSig = '';
        repaint();
      });
    }
    wireQuick(body);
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
      b.addEventListener('click', function () { show(b.dataset.animPlay); });
    });
    body.querySelectorAll('[data-anim-del]').forEach(function (b) {
      b.addEventListener('click', function () { deleteVideo(b.dataset.animDel); });
    });
    body.querySelectorAll('[data-ver-play]').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = version(b.dataset.name, b.dataset.id);
        show(null);
        A.playingVersion = { name: b.dataset.name, id: b.dataset.id, v: v ? v.v : 0, format: b.dataset.name.split('-')[0] };
        repaint();
      });
    });
    body.querySelectorAll('[data-ver-back]').forEach(function (b) {
      b.addEventListener('click', function () {
        post(base() + '/versions/' + encodeURIComponent(b.dataset.name) + '/' + encodeURIComponent(b.dataset.id) + '/restore')
          .then(function () { show(b.dataset.name); load(A.takeId); }).catch(failed);
      });
    });
    body.querySelectorAll('[data-ver-del]').forEach(function (b) {
      b.addEventListener('click', function () {
        ask({ title: t('Delete this video?'), message: t('The earlier video and its shots are deleted for good.'), confirmText: t('Delete'), danger: true }).then(function (yes) {
          if (!yes) { return; }
          api(base() + '/versions/' + encodeURIComponent(b.dataset.name) + '/' + encodeURIComponent(b.dataset.id), { method: 'DELETE' })
            .then(function (r) { A.data.versions = r.versions; A.playingVersion = null; repaint(); }).catch(failed);
        });
      });
    });
  }

  function failed(err) { A.error = tr(err.message || String(err)); repaint(); }

  function version(name, id) {
    return ((A.data.versions || {})[name] || []).filter(function (v) { return v.id === id; })[0];
  }

  // Put a video on the stage
  function show(name) {
    A.playing = name;
    A.playingPart = null;
    A.playingVersion = null;
    A.scenes = null;
   
    A.shotsSig = '';
    repaint();
  }

  function deleteVideo(name) {
    ask({ title: t('Delete this video?'), message: t('The video and its shots are deleted for good. Earlier ones stay.'), confirmText: t('Delete'), danger: true }).then(function (yes) {
      if (!yes) { return; }
      api(base() + '/' + encodeURIComponent(name), { method: 'DELETE' }).then(function () {
        if (A.playing === name) { A.playing = null; }
        A.playingPart = null;
        load(A.takeId);
      }).catch(failed);
    });
  }

  function wireQuick(body) {
    body.querySelectorAll('[data-quick-look]').forEach(function (b) {
      b.addEventListener('click', function () { quickNow().look = b.dataset.quickLook; repaint(); });
    });
    body.querySelectorAll('[data-quick-singer]').forEach(function (b) {
      b.addEventListener('click', function () { quickNow().singer = b.dataset.quickSinger; repaint(); });
    });
    var describe = body.querySelector('[data-quick-describe]');
    if (describe) { describe.addEventListener('input', function () { quickNow().describe = describe.value; repaintFoot(); }); }
    var add = body.querySelector('[data-quick-add]'), file = body.querySelector('[data-quick-file]');
    if (!add || !file) { return; }
    add.addEventListener('click', function () { if (!A.uploading) { file.click(); } });
    file.addEventListener('change', function () {
      var f = file.files && file.files[0], takeId = A.takeId, q = quickNow();
      if (!f) { return; }
      var form = new FormData();
      form.append('image', f, f.name || 'singer.png');
      form.append('take_id', takeId);
      form.append('kind', 'portrait');
      A.uploading = true;
      repaint();
      api('/api/art/uploads', { method: 'POST', body: form }).then(function (r) {
        if (A.takeId === takeId && A.data) { A.data.uploads = r.items || []; }
        q.singer = 'u:' + r.id;
      }).catch(function (err) { A.error = tr(err.message); }).then(function () { A.uploading = false; repaint(); });
    });
  }

  /* ------------------------------------------------------------ the foot: Preview, Make video, progress */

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

  function about(est) {
    return est && est.seconds_low != null ? fmtDurationRange(est.seconds_low, est.seconds_high) : '';
  }

  // The video whose shots are on the stage, for the foot to say what comes next for it
  function filmShown() {
    var ps = isLtx() ? activePartsState() : null;
    return ps && ps.length !== 'preview' ? ps : null;
  }

  function banner(text, buttons) {
    return '<div class="anim-resume-bar"><span>' + esc(text) + '</span>' + buttons + '</div>';
  }

  function nextStep(can) {
    var ps = filmShown();
    if (!ps || A.playingVersion) { return ''; }
    var off = can ? '' : ' disabled', time;
    if (ps.prepared) {
      time = about(ps.left);
      return banner(time ? t('{n} shots, about {time}', { n: ps.total, time: time }) : tn(ps.total, '{n} shot', '{n} shots'),
        '<button type="button" class="primary small" data-anim-act="resume"' + off + '>' + esc(t('Looks good')) + '</button>');
    }
    if (ps.resumable) {
      return banner(t('{done} of {total} shots made', { done: ps.done, total: ps.total }),
        '<button type="button" class="primary small" data-anim-act="resume"' + off + '>' + esc(ps.done >= ps.total ? t('Finish video') : t('Carry on')) + '</button>' +
        '<button type="button" class="ghost small" data-anim-act="discard-parts" data-name="' + esc(ps.name) + '">' + esc(t('Discard')) + '</button>');
    }
    if (ps.can_upgrade) {
      time = about(ps.upgrade_left);
      return banner(ps.hq_done > 0 ? t('{done} of {total} shots finished', { done: ps.hq_done, total: ps.total })
          : (time ? t('Happy with it? About {time} more', { time: time }) : t('Happy with it?')),
        '<button type="button" class="primary small" data-anim-act="upgrade" data-name="' + esc(ps.name) + '"' + off + '>' + esc(t('Finish in high quality')) + '</button>');
    }
    return '';
  }

  function quickReady() {
    var q = quickNow();
    return A.data.is_instrumental || (q.who === 'picture' ? Boolean(q.singer) : q.who === 'draw' ? q.describe.trim().length > 1 : true);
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
        var act = b.dataset.animAct;
        if (act === 'preview') { start(true); }
        if (act === 'render') { start(false); }
        if (act === 'quick') { startQuick(); }
        if (act === 'resume') { resume(filmShown()); }
        if (act === 'upgrade') { upgradeVideo(b.dataset.name); }
        if (act === 'discard-parts') { discardParts(b.dataset.name); }
        if (act === 'stop') { stop(); }
      });
    }
    box.classList.remove('hidden');
    var d = A.data, j = d && d.job;
    var live = jobLive(), ltx = isLtx();
    var can = Boolean(d && (ltx ? d.ltx : d.available) && ctx.hasPicture && !live && !A.sending);
    var status = '';
    if (live) {
      var pct = j.state === 'running' ? Math.round((j.progress || 0) * 100) : 0;
      var doing = (j.state === 'queued' ? t('Waiting for the GPU') : tr(j.stage || '') || t('Working')) + (pct ? ' · ' + pct + '%' : '');
      status = '<div class="anim-progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pct + '"><div class="anim-progress-bar" style="width:' + pct + '%"></div></div>' +
        '<div class="art-foot-hint"><span class="anim-doing">' + esc(doing) + '</span> · <button type="button" class="link" data-anim-act="stop">' + esc(t('Stop')) + '</button></div>';
    } else if (A.error) {
      status = '<div class="art-foot-hint anim-error" role="alert">' + esc(A.error) + '</div>';
    } else if (j && j.state === 'failed') {
      status = '<div class="art-foot-hint anim-error" role="alert">' + esc(t('Could not make it: {message}', { message: tr(j.error || '') })) + '</div>';
    } else if (j && j.state === 'cancelled' && ltx && !j.task) {
      status = '<div class="art-foot-hint">' + esc(t('Stopped. The shots already made are kept.')) + '</div>';
    } else if (ltx && can && A.more && A.length === 'full' && d.ltx_estimate && d.ltx_estimate.parts) {
      var time = about(d.ltx_estimate);
      status = '<div class="art-foot-hint anim-eta">' + esc(time ? t('{n} shots, about {time}', { n: d.ltx_estimate.parts, time: time })
        : tn(d.ltx_estimate.parts, '{n} shot', '{n} shots')) + '</div>';
    }
    var next = ltx && !live ? nextStep(can) : '';
    var buttons;
    if (d && quickMode()) {
      buttons = live ? '' : '<div class="anim-foot-row one"><button type="button" class="' + (next ? 'ghost' : 'primary art-generate-btn') + '" data-anim-act="quick"' +
        (can && quickReady() ? '' : ' disabled') + '>' + esc(next || (d.renders || []).length ? t('Make a new video') : t('Make my video')) + '</button></div>';
    } else {
      var what = A.length === 'clip' ? t('Make the {n} s clip', { n: A.clipSeconds }) : t('Make the video');
      buttons = '<div class="anim-foot-row">' +
        '<button type="button" class="ghost" data-anim-act="preview"' + (can ? '' : ' disabled') + ' title="' + esc(t('A few seconds, small, to judge the settings')) + '">' + esc(t('Preview')) + '</button>' +
        '<button type="button" class="' + (next ? 'ghost' : 'primary art-generate-btn') + '" data-anim-act="render"' + (can ? '' : ' disabled') + '>' + esc(what) + '</button>' +
      '</div>';
    }
    // While it runs only the bar and the words change, so Stop is not taken from under the pointer
    var frame = next + buttons + (live ? 'live' : status), bar = box.querySelector('.anim-progress');
    if (box.dataset.frame !== frame || (live && !bar)) {
      box.dataset.frame = frame;
      box.innerHTML = next + buttons + status;
    } else if (live) {
      bar.setAttribute('aria-valuenow', pct);
      bar.firstChild.style.width = pct + '%';
      box.querySelector('.anim-doing').textContent = doing;
    }
  }

  function hideFoot() {
    var box = document.getElementById('art-anim-foot');
    if (box) { box.classList.add('hidden'); }
  }

  // Ask for a video job, and follow it
  function send(path, body) {
    if (A.sending) { return; }
    var takeId = A.takeId;
    A.sending = true;
    A.error = '';
    var to = base() + path;
    return flushSave().then(function () { return post(to, body); }).then(function (r) {
      A.sending = false;
      if (A.takeId !== takeId || !A.data) { return; }
      A.data.job = r.job;
      A.shotsSig = '';
      schedulePoll();
      repaint();
    }).catch(function (err) {
      A.sending = false;
      if (A.takeId === takeId) { failed(err); }
    });
  }

  function start(preview, shot) {
    var s = studio();
    if (!s || !A.settings) { return; }
    var text = s.textLayer();
    var startAt = shot ? Math.max(0, Number(shot.start) || 0) : (A.clipStart === '' ? null : Math.max(0, Number(A.clipStart) || 0));
    A.scenes = null;
    A.unsaved = null;       // sent with it
    send('/render', { preview: Boolean(preview), format: A.format, length: A.length, clip_seconds: A.clipSeconds,
      start: (preview || A.length === 'clip') ? startAt : null,
      shot_seconds: shot && shot.seconds ? Math.max(2, Math.min(30, Number(shot.seconds))) : null,
      settings: A.settings, text_png: text.png, box: text.box });
  }

  // Go on with a video as it was planned: it keeps the settings and pictures it began with
  function resume(ps) {
    var s = studio();
    if (!s || !ps) { return; }
    var text = s.textLayer(), clip = ps.length === 'clip';
    A.playingPart = null;
    send('/render', { preview: ps.length === 'preview', resume: true, format: ps.format, length: clip ? 'clip' : 'full',
      clip_seconds: clip ? Math.max(5, Math.round(ps.seconds)) : 30, start: clip ? ps.start : null, text_png: text.png, box: text.box });
  }

  function startQuick() {
    var q = quickNow();
    A.playingPart = null;
    send('/quick', { who: A.data.is_instrumental ? 'nobody' : q.who, singer: q.who === 'picture' ? q.singer : '',
      describe: q.who === 'draw' ? q.describe : '', look: q.look, format: A.format });
  }

  function discardParts(name) {
    ask({ title: t('Discard these shots?'), message: t('The shots made so far for this video are deleted.'), confirmText: t('Discard'), danger: true }).then(function (yes) {
      if (!yes) { return; }
      api(base() + '/parts/' + encodeURIComponent(name), { method: 'DELETE' }).then(function () {
        A.playingPart = null;
        A.scenes = null;
        load(A.takeId);
      }).catch(failed);
    });
  }

  function changeShot(name, index, change) {
   
    send('/shot', Object.assign({ name: name, index: index }, change));
  }

  function upgradeVideo(name) { A.playingPart = null; send('/upgrade', { name: name }); }

  function stop() {
    post(base() + '/cancel').then(function (r) { A.data.job = r.job; load(A.takeId); }).catch(failed);
  }

  /* ------------------------------------------------------------ the stage: video + live LTX shots strip */

  function liveTargetName(j) {
    if (!j || j.task) { return ''; }
    if (j.target_name) { return j.target_name; }
    if (j.upgrade_name) { return j.upgrade_name; }
    if (j.edit) { return j.edit.name; }
    if (j.format) { return j.format + '-' + (j.preview ? 'preview' : (j.length || 'full')); }
    return '';
  }

  function activePartsState() {
    var d = A.data;
    if (!d || !d.parts || A.playingVersion) { return null; }
    var liveTarget = jobLive() ? liveTargetName(d.job) : '';
    if (liveTarget && d.parts[liveTarget]) { return d.parts[liveTarget]; }
    if (A.scenes && d.parts[A.scenes]) { return d.parts[A.scenes]; }
    if (A.playingPart && d.parts[A.playingPart.name]) { return d.parts[A.playingPart.name]; }
    if (A.playing) { return d.parts[A.playing] || null; }
    if (isLtx()) {
      var names = Object.keys(d.parts);
      names.sort(function (a, b) { return (d.parts[b].updated || 0) - (d.parts[a].updated || 0); });
      return names.length ? d.parts[names[0]] : null;
    }
    return null;
  }

  function shotAct(btn, dock, stage) {
    var act = btn.dataset.shotAct, ps = activePartsState();
    var name = btn.dataset.name || (ps && ps.name), index = Number(btn.dataset.index);
    var again = function () { A.shotsSig = ''; repaintFoot(); };
    if (act === 'back') { show(name); A.autoPlayNext = true; again(); }
    else if (act === 'again') {
      var typed = typedFor(name, ps.parts[index]);
      changeShot(name, index, Object.assign(typed ? { prompt: typed } : {}, ps.prepared ? { still_only: true } : {}));
    }
    else if (act === 'singer' || act === 'scene') { changeShot(name, index, { camera: act, still_only: Boolean(ps.prepared) }); }
    else if (act === 'restore') { changeShot(name, index, { restore: Number(btn.dataset.n) }); }
    else if (act === 'close-insp') { A.playingPart = null; again(); }
    else if (act === 'toggle-through') { A.playThrough = !A.playThrough; again(); }
    else if (act === 'play-so-far') {
      var first = ps && ps.parts.filter(function (x) { return x.done && x.has_clip; })[0];
      if (first) {
        A.playThrough = true;
        A.playingPart = { name: ps.name, index: first.index };
        A.autoPlayNext = true;
        again();
      }
    }
  }

  // The words a shot is made from, as they are shown to be changed: what happens in it where that is known by itself,
  // or all of it (always, under More control)
  function wordsOf(sp) { return (!A.more && current() && sp.text) || sp.prompt || ''; }

  // What was typed for a shot, if it says something else than the shot does now
  function typedFor(name, sp) {
    var typed = String(A.shotDraft[name + ':' + sp.index] || '').trim();
    return typed && typed !== wordsOf(sp).trim() ? typed : '';
  }

  function shotPanel(ps, sp, live) {
    var key = ps.name + ':' + sp.index, nobody = A.settings && A.settings.ltx_cutaways === 'all';
    var ids = ' data-name="' + esc(ps.name) + '" data-index="' + sp.index + '"';
    var can = !live && current(), acts = '', go = '';
    function act(name, text, cls, more) {
      return '<button type="button" class="' + (cls || 'ghost') + ' small" data-shot-act="' + name + '"' + ids + (more || '') + '>' + esc(text) + '</button>';
    }
    if (can) {
      if (sp.camera === 'singer') { acts += act('scene', t('Change to a scene')); }
      else if (sp.sung && !nobody) { acts += act('singer', t('Change to the singer')); }
      var last = !ps.prepared && (sp.attempts || []).slice(-1)[0];
      if (last) { acts += act('restore', t('Go back to the last one'), 'ghost', ' data-n="' + last.n + '"'); }
      // Before the video is made, a shot with no picture of its own has only its words to change
      var wordsOnly = ps.prepared && (sp.camera === 'singer' || !sp.new);
      go = act('again', !ps.prepared ? t('Make this shot again') : wordsOnly ? t('Use these words') : t('Draw this again'), 'primary',
        wordsOnly ? ' data-needs-words' + (typedFor(ps.name, sp) ? '' : ' disabled') : '');
    }
    var carried = sp.linked || [];
    return '<div class="anim-shot-insp">' +
      '<div class="anim-shot-insp-head">' +
        '<strong>' + esc(t('Shot {n}', { n: sp.index + 1 })) + ' · ' + esc(clock(sp.at)) + '–' + esc(clock(sp.until)) + '</strong>' +
        (sp.sung ? '<span class="anim-shot-sung">“' + esc(sp.sung) + '”</span>' : '') +
        '<span class="anim-shot-insp-acts">' + acts +
          '<button type="button" class="ghost small" data-shot-act="close-insp" title="' + esc(t('Close')) + '" aria-label="' + esc(t('Close')) + '">&times;</button>' +
        '</span>' +
      '</div>' +
      '<div class="anim-shot-words"><textarea class="anim-shot-prompt" data-key="' + esc(key) + '" rows="3" maxlength="2000"' + (can ? '' : ' readonly') +
        ' aria-label="' + esc(t('What happens in this shot')) + '" placeholder="' + esc(t('What happens in this shot')) + '">' +
        esc(key in A.shotDraft ? A.shotDraft[key] : wordsOf(sp)) + '</textarea>' + go + '</div>' +
      (live ? '<p class="art-hint">' + esc(t('You can change this shot when the video is done, or if you stop it.')) + '</p>' : '') +
      (carried.length && can ? '<p class="art-hint">' + esc(tn(carried.length, 'The next shot carries on from this one, so it changes too.', 'The next {n} shots carry on from this one, so they change too.')) + '</p>' : '') +
    '</div>';
  }

  function shotCard(ps, p, activeIdx, selIdx, hqBadges) {
    var isAct = activeIdx === p.index;
    var pick = p.done || ps.prepared;
    var src = p.done && p.has_thumb ? '/' + p.index + '.jpg?v=' + p.v : (p.still ? '/' + p.index + '/picture?v=' + ps.updated : '');
    var kinds = { singer: t('Singer'), story: t('Scene'), away: t('Scene') };
    return '<button type="button" class="anim-shot-card' + (pick ? ' done' : '') + (selIdx === p.index ? ' selected' : '') + (isAct ? ' active' : '') + '"' +
      ' data-name="' + esc(ps.name) + '" data-shot-idx="' + p.index + '"' + (pick ? '' : ' aria-disabled="true"') +
      ' title="' + esc((p.sung || p.text || '').slice(0, 140)) + '">' +
      '<span class="anim-shot-thumb' + (src && !p.done && !ps.prepared ? ' waiting' : '') + '">' +
        (src ? '<img src="' + base() + '/parts/' + encodeURIComponent(ps.name) + esc(src) + '" alt="" loading="lazy">'
          : '<span class="anim-shot-ph">' + esc(!p.new ? t('Carries on') : '#' + (p.index + 1)) + '</span>') +
        (isAct ? '<span class="anim-shot-now">' + esc(t('Making…')) + '</span>' : '') +
        '<span class="anim-shot-num">' + (p.index + 1) + '</span>' +
        (hqBadges && p.done && p.quality === 'standard' ? '<span class="anim-shot-hq">HQ</span>' : '') + '</span>' +
      '<span class="anim-shot-meta"><span class="anim-cam anim-cam-' + esc(p.camera) + '">' + esc(kinds[p.camera] || p.camera) + '</span> ' +
      esc(clock(p.at)) + '</span>' +
      (ps.prepared && (p.sung || p.text) ? '<span class="anim-shot-says">' + esc(p.sung ? '“' + p.sung + '”' : p.text) + '</span>' : '') +
    '</button>';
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
        if (btn) { shotAct(btn, dock, stage); return; }
        var card = e.target.closest('[data-shot-idx]');
        var ps = card && A.data && A.data.parts && A.data.parts[card.dataset.name];
        var p = ps && ps.parts && ps.parts[Number(card.dataset.shotIdx)];
        if (!p || !(p.has_clip || ps.prepared)) { return; }
        A.playingPart = { name: ps.name, index: p.index };
       
        A.autoPlayNext = p.has_clip;
        A.shotsSig = '';
        repaintFoot();
      });
      dock.addEventListener('input', function (e) {
        var ta = e.target.closest('.anim-shot-prompt');
        if (!ta) { return; }
        A.shotDraft[ta.dataset.key] = ta.value;
        var needs = dock.querySelector('[data-needs-words]'), ps = activePartsState();
        if (needs && ps) { needs.disabled = !typedFor(ps.name, ps.parts[Number(needs.dataset.index)]); }
      });
    }
    var ps = activePartsState();
    var j = A.data && A.data.job, live = jobLive();
    // Nothing of it made yet: its scenes fill the stage
    var board = Boolean(ps && ps.prepared);
    stage.classList.toggle('art-stage-scenes', board);
    dock.classList.toggle('scenes', board);
    dock.dataset.format = (ps && ps.format) || 'square';
    if (!ps || !ps.parts || !ps.parts.length) {
      dock.classList.add('hidden');
      A.shotsSig = '';
      return;
    }
    dock.classList.remove('hidden');
    var activeIdx = (live && liveTargetName(j) === ps.name && j.active_part != null) ? j.active_part : -1;
    var selIdx = (A.playingPart && A.playingPart.name === ps.name) ? A.playingPart.index : -1;
    var sig = [ps.name, ps.done, ps.hq_done || 0, ps.total, ps.quality || '', ps.upgrading ? 1 : 0, ps.can_upgrade ? 1 : 0, board ? 1 : 0,
      ps.updated, activeIdx, selIdx, live ? 1 : 0, A.playing || '', A.playThrough ? 1 : 0, A.more ? 1 : 0].join('|');
    if (sig === A.shotsSig && dock.firstChild) { return; }
    A.shotsSig = sig;

    var fullRec = (A.data.renders || []).filter(function (r) { return r.name === ps.name; })[0] ||
      (A.data.preview && A.data.preview.name === ps.name ? A.data.preview : null);
    var isUpgrading = Boolean(ps.upgrading || (live && j && j.upgrade_name === ps.name));
    var pills = '';
    if (board) { pills = '<span class="art-hint">' + esc(t('Each shot opens on its picture. Click one to change it.')) + '</span>'; }
    else if (isUpgrading) { pills = '<span class="anim-shot-tag anim-shot-tag-hq">' + esc(t('High quality {done}/{total}', { done: ps.hq_done || 0, total: ps.total })) + '</span>'; }
    else if (ps.quality === 'draft') { pills = '<span class="anim-shot-tag anim-shot-tag-draft">' + esc(t('Draft')) + '</span>'; }
    if (!board && !live && ps.done && selIdx < 0 && current()) { pills += '<span class="art-hint">' + esc(t('Click a shot to change it.')) + '</span>'; }
    var acts = '';
    if (ps.done > 1) {
      acts += '<button type="button" class="anim-chip' + (A.playThrough ? ' on' : '') + '" data-shot-act="toggle-through" aria-pressed="' + A.playThrough + '"' +
        ' title="' + esc(t('Continue playing through each created shot up to the last one')) + '">' + esc(t('Play through')) + '</button>';
    }
    if (fullRec) {
      acts += '<button type="button" class="ghost small" data-shot-act="back" data-name="' + esc(ps.name) + '">' + esc(t('Play full video')) + '</button>' +
        '<a class="ghost small" href="' + base() + '/' + encodeURIComponent(ps.name) + '.mp4?download=1&v=' + fullRec.v + '" download>' + esc(t('Download')) + '</a>';
    } else if (ps.done >= 1 && selIdx < 0) {
      acts += '<button type="button" class="ghost small" data-shot-act="play-so-far">' + esc(ps.done < ps.total ? t('Play so far') : t('Play shots')) + '</button>';
    }
    var hqBadges = isUpgrading || (ps.can_upgrade && (ps.hq_done || 0) > 0);
    var cards = ps.parts.map(function (p) { return shotCard(ps, p, activeIdx, selIdx, hqBadges); }).join('');
    var sel = selIdx >= 0 ? ps.parts[selIdx] : null;
    var insp = sel && (sel.done || board) ? shotPanel(ps, sel, live) : '';
    var notes = (ps.complete ? [] : ps.notices || []).map(function (n) { return '<p class="art-hint anim-notice">' + esc(tr(n)) + '</p>'; }).join('');

    var before = dock.querySelector('.anim-shots-row') || {}, left = before.scrollLeft || 0, top = before.scrollTop || 0;
    dock.innerHTML =
      '<div class="anim-shots-head">' +
        '<span class="anim-shots-title">' + esc(board ? t('The scenes') : t('Shots ({done}/{total})', { done: ps.done, total: ps.total })) + '</span>' +
        pills + '<span class="anim-shots-acts">' + acts + '</span>' +
      '</div>' + notes + '<div class="anim-shots-row">' + cards + '</div>' + insp;
    var rowEl = dock.querySelector('.anim-shots-row');
    rowEl.scrollLeft = left;
    rowEl.scrollTop = top;
    var at = rowEl.querySelector('.anim-shot-card.selected') || rowEl.querySelector('.anim-shot-card.active');
    if (at && at.scrollIntoView) { at.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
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
        A.playingPart = { name: psCur.name, index: next.index };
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
    if (!src && A.playingVersion) {
      var pv = A.playingVersion;
      src = base() + '/versions/' + encodeURIComponent(pv.name) + '/' + encodeURIComponent(pv.id) + '.mp4?v=' + pv.v;
      fmt = pv.format;
      label = t('Earlier video');
    }
    if (!src && !A.scenes) {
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
      if (!video.paused) { video.pause(); }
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
    flushSave();
    A.entered = false;
    A.shotsSig = '';
    var frame = document.getElementById('art-anim-frame');
    var shots = document.getElementById('art-anim-shots');
    var cover = document.getElementById('art-canvas-frame');
    var stage = document.querySelector('#artwork-shell .art-stage');
    if (stage) { stage.classList.remove('art-stage-animate', 'art-stage-scenes'); }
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
    var takeId = A.takeId, mine = A.settings;
    // The take the window was opened for, whatever the studio shows by the time something it asked for is ready
    function settings() {
      if (A.takeId === takeId && A.settings) { mine = A.settings; }
      return mine;
    }
    function go() {
      window.Storyboard.open({
        takeId: takeId, data: A.data, settings: settings,
        format: function () { return A.format || 'square'; },
        coverUrl: A.cover,
        save: function () {
          settings();
          if (A.takeId === takeId) { saveSoon(); } else { saveNow(takeId, mine); }
        },
        closed: function () { flushSave(); A.quick = null; refreshEstimate(); repaint(); },
        previewShot: function (at, seconds) { if (A.takeId === takeId) { start(true, { start: at, seconds: seconds }); } },
        api: api, task: runTask, stopTask: stopTask
      });
    }
    if (window.Storyboard) { go(); return; }
    var own = document.querySelector('script[src*="/static/animate.js"]');
    var tag = document.createElement('script');
    tag.src = '/static/storyboard.js' + (own && own.src.indexOf('?') >= 0 ? own.src.slice(own.src.indexOf('?')) : '');
    tag.onload = go;
    tag.onerror = function () { tag.remove(); failed(new Error(t('The Storyboard could not be opened.'))); };
    document.head.appendChild(tag);
  }

  /* What the Save window asks: whether the take has a whole-song video. */
  function hasVideo(takeId) {
    return api('/api/takes/' + encodeURIComponent(takeId)).then(function (take) { return Boolean(take.video); })
      .catch(function () { return false; });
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
    // The studio is about to open for a music video, rather than for whichever kind was made last
    wantVideo: function (takeId) {
      if (A.takeId === takeId && A.settings) { A.settings.engine = 'ltx'; repaint(); } else { A.want = takeId; }
    },
    reload: function () { if (A.takeId) { load(A.takeId); } }
  };
})();
