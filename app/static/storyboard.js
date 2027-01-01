/* The Storyboard window (#86), opened from the Video tab when the video model makes the video: a few choices about
   the singer and the story, a card for each section of the song, and the text they write (ltx_prompt), which the
   video is made from.  The choices are kept in the settings (ltx_board) and write the text afresh as they change;
   once the text is edited by hand (ltx_hand) they step aside until asked back.  Each section's bar shows the shots
   the video would be made in, and what the video model is told for each, from the app (POST .../animation/plan). */
(function () {
  'use strict';
  var t = (window.I18N && window.I18N.t) || function (s, vars) {
    return String(s).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] != null ? vars[k] : m; });
  };
  var tr = (window.I18N && window.I18N.tr) || function (s) { return s; };
  var tn = (window.I18N && window.I18N.tn) || function (n, one, many) { return (n === 1 ? one : many).replace('{n}', n); };
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var PERFS = [['still', t('Still')], ['sway', t('Sway')], ['move', t('Move around')], ['dance', t('Dance')]];
  var EXPRS = [['neutral', t('Neutral')], ['heartfelt', t('Heartfelt')], ['tender', t('Tender')], ['wistful', t('Wistful')],
    ['joyful', t('Joyful')], ['playful', t('Playful')], ['fierce', t('Fierce')], ['brooding', t('Brooding')]];
  var FRAMES = [['close', t('Close-up')], ['waist', t('Waist up')], ['mixed', t('Mixed')]];
  var MOODS = [['dreamy', t('Dreamy')], ['euphoric', t('Euphoric')], ['peaceful', t('Peaceful')], ['romantic', t('Romantic')],
    ['melancholy', t('Melancholy')], ['mysterious', t('Mysterious')], ['tense', t('Tense')], ['epic', t('Epic')]];
  var LIGHTS = [['', t('As pictured')], ['golden', t('Golden hour')], ['day', t('Daylight')], ['dawn', t('Dawn')], ['dusk', t('Dusk')],
    ['night', t('Night')], ['neon', t('Neon')]];
  var WEATHER = [['clear', t('Clear sky')], ['breeze', t('Breeze')], ['mist', t('Mist')], ['rain', t('Rain')], ['snow', t('Snow')], ['storm', t('Storm')]];
  var WHO = [['place', t('The place only')], ['singer', t('The singer too')], ['people', t('Other people')]];
  var WHO_INST = [['place', t('The place only')], ['people', t('Background figures')]];
  var CUTS = [['none', t('None')], ['some', t('Some')], ['many', t('Many')], ['all', t('Only scenes')]];
  var PACINGS = [['quick', t('Quick cuts')], ['balanced', t('Balanced')], ['long', t('Long takes')]];
  var TRANS = [['cut', t('Cut')], ['mixed', t('Mixed')], ['fade', t('Dissolve')], ['fadeblack', t('Fade black')], ['fadewhite', t('Flash')], ['smoothleft', t('Wipe')], ['hblur', t('Blur')]];
  var SHOT_CAMS = [['auto', t('Auto')], ['singer', t('Singer')], ['away', t('Scene')]];
  var CAMS = [['auto', t('Auto')], ['in', t('Push in')], ['out', t('Pull back')], ['pan', t('Pan across')], ['orbit', t('Orbit')],
    ['crane', t('Crane up')], ['drone', t('Drone')], ['hand', t('Handheld')], ['still', t('Still')]];
  var PRESETS = [
    { id: 'perf', name: t('Performance'), perf: 'move', expr: 'heartfelt', frame: 'waist', who: 'singer', cut: 'some', pacing: 'balanced', trans: 'cut' },
    { id: 'story', name: t('Story'), perf: 'sway', expr: 'heartfelt', frame: 'waist', who: 'singer', cut: 'many', pacing: 'balanced', trans: 'fade' },
    { id: 'scenic', name: t('Scenic Visualizer'), perf: 'still', expr: 'tender', frame: 'waist', who: 'place', cut: 'many', pacing: 'long', trans: 'fade' },
    { id: 'intimate', name: t('Intimate Acoustic'), perf: 'still', expr: 'tender', frame: 'mixed', who: 'singer', cut: 'some', pacing: 'long', trans: 'fadeblack' }
  ];
  var INST_PRESETS = [
    { id: 'journey', name: t('Scenic Journey'), who: 'place', pacing: 'balanced', trans: 'fade' },
    { id: 'dynamic', name: t('Dynamic Cuts'), who: 'people', pacing: 'quick', trans: 'cut' },
    { id: 'slow', name: t('Slow & Atmospheric'), who: 'place', pacing: 'long', trans: 'fadeblack' }
  ];

  // What the choices write, in the words the video model reads (and the app's plan reads back: Performance, Story shots)
  var LIGHT_TEXT = { golden: 'in warm golden-hour light', day: 'in clear daylight', dawn: 'in the soft light of dawn',
    dusk: 'at dusk', night: 'at night, under moonlight', neon: 'lit by neon' };
  var WEATHER_TEXT = { clear: 'a clear sky', breeze: 'a gentle breeze', mist: 'drifting mist', rain: 'rain falling',
    snow: 'snow falling', storm: 'storm clouds gathering' };
  var CAM_TEXT = { in: 'The camera pushes in slowly.', out: 'The camera pulls back to reveal the scene.',
    pan: 'The camera pans steadily across.', orbit: 'The camera circles slowly around.', crane: 'The camera cranes upwards.',
    drone: 'A drone shot sweeps over the scene.', hand: 'The camera moves handheld, close and alive.', still: 'The camera holds still.' };
  var FRAME_TEXT = { close: 'close framing', waist: 'waist-up framing', mixed: 'mixed framing' };
  var WHO_TEXT = { place: 'the place only, no people', singer: 'the singer too', people: 'other people' };

  var B = { ctx: null, board: null, plan: null, planTimer: null, planAsked: 0, selected: null, busy: false, error: '',
            undo: null, drawOpen: false, drawing: false, drawPrompt: '', portraitChanged: false, playingAt: null, stopAt: null,
            anglesBusy: false, kfBusy: false, kfCueBusy: null, kfPickerCue: null, infoMsg: '', cutsBusy: false,
            job: null,
            picScope: 'take', kfScope: 'take', pruning: false, two: false, second: false };

  function sbAudio() {
    var el = document.getElementById('sb-audio');
    if (!el) {
      el = document.createElement('audio');
      el.id = 'sb-audio';
      el.preload = 'none';
      el.addEventListener('timeupdate', function () {
        if (B.stopAt != null && el.currentTime >= B.stopAt) {
          el.pause();
          B.playingAt = null;
          B.stopAt = null;
          paintPlayButtons();
        }
      });
      el.addEventListener('ended', function () { B.playingAt = null; B.stopAt = null; paintPlayButtons(); });
      document.body.appendChild(el);
    }
    return el;
  }

  function stopSbAudio() {
    var el = document.getElementById('sb-audio');
    if (el && !el.paused) { el.pause(); }
    B.playingAt = null;
    B.stopAt = null;
    paintPlayButtons();
  }

  function playSbAt(sec, stopAt, key) {
    var el = sbAudio();
    if (B.playingAt === key && !el.paused) { stopSbAudio(); return; }
    var main = document.getElementById('audio');
    if (main && !main.paused) { main.pause(); }
    var url = '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/audio';
    B.playingAt = key;
    B.stopAt = stopAt != null ? stopAt : null;
    var seekAndGo = function () {
      try { el.currentTime = Math.max(0, Number(sec) || 0); } catch (e) {}
      el.play().catch(function () {});
      paintPlayButtons();
    };
    if (el.dataset.src !== url) {
      el.dataset.src = url;
      el.src = url;
      el.addEventListener('loadedmetadata', seekAndGo, { once: true });
      el.load();
    } else {
      seekAndGo();
    }
  }

  function paintPlayButtons() {
    document.querySelectorAll('#storyboard-modal [data-sb-play-key]').forEach(function (btn) {
      var on = B.playingAt === btn.dataset.sbPlayKey;
      btn.classList.toggle('playing', on);
      btn.textContent = on ? '❚❚' : '▶';
    });
  }

  function fmtEta(est) {
    if (!est || !est.parts) { return ''; }
    if (est.seconds_low == null) { return tn(est.parts, '{n} shot', '{n} shots'); }
    var lo = Math.max(1, Math.round(est.seconds_low / 60)), hi = Math.max(lo, Math.round(est.seconds_high / 60));
    var dur = est.seconds_high < 120
      ? (Math.round(est.seconds_low / 10) * 10 + '–' + Math.round(est.seconds_high / 10) * 10 + ' s')
      : (lo === hi ? ('~' + lo + ' min') : (lo + '–' + hi + ' min'));
    return t('{n} shots, about {time}', { n: est.parts, time: dur });
  }

  /* ------------------------------------------------------------ the jobs asked for here */

  /* Start one of the Storyboard's jobs and hand its result to `done`, with the settings and choices of the take it was
     asked for: another take's Storyboard may be open by the time it is ready.  `busy` is the flag that says so on the
     page; `done` and `told` answer whether the text is to be written afresh. */
  function run(path, body, busy, value, done, failMessage, told) {
    var ctx = B.ctx, board = B.board, secs = sections(), inst = isInstrumental(), seen = '';
    B[busy] = value || true;
    B.error = '';
    B.infoMsg = '';
    B.job = null;
    paint();
    function here() { return Boolean(B.ctx && B.ctx.takeId === ctx.takeId); }
    function put(change, result) {
      var mine = here(), c = mine ? B.ctx : ctx, b = (mine && B.board) || board, s = c.settings(), said = B.infoMsg;
      var rewrite = change(result, s, b);
      s.ltx_board = b;
      if (rewrite && !s.ltx_hand) { s.ltx_prompt = textOf(b, secs, inst); }
      if (!mine) { B.infoMsg = said; }
      c.save();
    }
    function pictures() {
      return ctx.api('/api/art/uploads').then(function (r) { if (here()) { B.ctx.data.uploads = r.items || []; } })
        .catch(function () { /* they show at the next opening */ });
    }
    return ctx.task(path, body, function (job) {
      var so = told && job.state === 'running' && job.so_far ? JSON.stringify(job.so_far) : '';
      if (so && so !== seen) {
        seen = so;
        put(told, job.so_far);
        pictures().then(function () { if (here() && isOpen()) { paint(); } });
      }
      if (here()) { B.job = job; paintJob(); }
    }).then(function (result) {
      put(done, result);
      return pictures();
    }).catch(function (err) {
      if (!here()) { return; }
      if (err.stopped) { B.infoMsg = t('Stopped.'); } else { B.error = tr(err.message || failMessage); }
    }).then(function () {
      if (!here()) { return; }
      B[busy] = busy === 'kfCueBusy' ? null : false;
      B.job = null;
      if (isOpen()) { var box = document.getElementById('sb-text'); if (box) { box.value = settings().ltx_prompt || ''; } askPlan(); }
      paint();
    });
  }

  function jobSays() {
    var j = B.job, pct = j.state === 'running' ? Math.round((j.progress || 0) * 100) : 0;
    return { width: pct + '%', text: j.state === 'queued' ? t('Waiting for the GPU') : tr(j.stage || '') || t('Working') };
  }

  function jobHtml() {
    if (!B.job) { return ''; }
    var says = jobSays();
    return '<div class="anim-progress"><div class="anim-progress-bar" style="width:' + says.width + '"></div></div>' +
      '<span class="art-hint">' + esc(says.text) + '</span>' +
      '<button type="button" class="link" data-sb-stop>' + esc(t('Stop')) + '</button>';
  }

  // Only what changes, so Stop is not taken from under the pointer
  function paintJob() {
    var el = document.getElementById('sb-job-line'), bar = el && el.querySelector('.anim-progress-bar');
    if (!el) { return; }
    if (!B.job || !bar) { el.innerHTML = jobHtml(); return; }
    var says = jobSays();
    bar.style.width = says.width;
    el.querySelector('.art-hint').textContent = says.text;
  }

  function anyBusy() { return Boolean(B.busy || B.kfBusy || B.kfCueBusy || B.anglesBusy || B.cutsBusy || B.drawing); }

  function settings() { return B.ctx.settings(); }
  function base() { return '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/animation'; }
  function activeFormat() { return (B.ctx && typeof B.ctx.format === 'function' && B.ctx.format()) || 'square'; }
  function isInstrumental() {
    var d = B.ctx && B.ctx.data;
    if (d && d.is_instrumental) { return true; }
    if (d && d.has_words) { return false; }      // sung, though where is not known yet (no score, and not heard)
    var secs = sections();
    return secs.length > 0 && !secs.some(function (c) { return c.sung; });
  }
  function isOpen() { var m = document.getElementById('storyboard-modal'); return Boolean(m && !m.classList.contains('hidden')); }
  function list(a) { return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; }
  function clock(sec) {
    var n = Math.max(0, Math.round(Number(sec) || 0));
    return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
  }
  function fuller(cue) { return /chorus|bridge|hook|drop/i.test(cue); }

  /* ------------------------------------------------------------ the choices and the text */

  function freshBoard() {
    return { perf: 'move', expr: 'heartfelt', frame: 'mixed', who: 'place', looks: '', place: '', people: '', mood: [], light: '',
             weather: [], things: [], sections: {} };
  }

  // A take with words but no storyboard yet (written by hand or by the earlier storyline): its text read into the
  // choices, so nothing is lost.  The first line is the place; "Singer:", "Performance:", "Story shots:"; the cues.
  function boardFromText(text, cues) {
    var b = freshBoard(), placeSet = false;
    b.lost = false;      // a line the choices cannot hold (a cue at a time, a second paragraph): the text stays as it is
    var names = cues.map(function (c) { return c.cue; });
    (text || '').split('\n').forEach(function (line) {
      var l = line.trim(), m;
      if (!l) { return; }
      if (/^\d{1,2}:\d{2}/.test(l)) { b.lost = true; return; }
      if ((m = /^singer\s*:\s*(.+)$/i.exec(l))) { b.looks = m[1].trim().replace(/\.$/, ''); return; }
      if ((m = /^people\s*:\s*(.+)$/i.exec(l))) { b.people = m[1].trim().replace(/\.$/, ''); return; }
      if ((m = /^performance\s*:\s*(.+)$/i.exec(l))) {
        var w = m[1].toLowerCase().match(/[a-z]+/g) || [];
        PERFS.forEach(function (o) { if (w.indexOf(o[0]) >= 0) { b.perf = o[0]; } });
        EXPRS.forEach(function (o) { if (w.indexOf(o[0]) >= 0) { b.expr = o[0]; } });
        FRAMES.forEach(function (o) { if (w.indexOf(o[0]) >= 0) { b.frame = o[0]; } });
        return;
      }
      if ((m = /^story shots\s*:\s*(.+)$/i.exec(l))) {
        var said = m[1].toLowerCase();
        b.who = said.indexOf('singer') >= 0 ? 'singer' : said.indexOf('people') >= 0 && said.indexOf('no people') < 0 ? 'people' : 'place';
        return;
      }
      m = /^([a-z][a-z0-9 \-]{0,30}?)\s*(new)?\s*:\s*(?:(new)\s*[:\-–]\s*)?(.+)$/i.exec(l);
      if (m && names.indexOf(m[1].trim().toLowerCase()) >= 0) {
        b.sections[m[1].trim().toLowerCase()] = { text: m[4].trim(), camera: 'auto', new: Boolean(m[2] || m[3]) };
        return;
      }
      if (!placeSet) { b.place = l.replace(/^line\s+\d+\s*:\s*/i, ''); placeSet = true; } else { b.lost = true; }
    });
    return b;
  }

  function sceneLine(b) {
    var bits = [];
    var place = (b.place || '').trim().replace(/[.\s]+$/, '');
    var light = LIGHT_TEXT[b.light];
    if (light && place) {
      // Strip conflicting time-of-day phrases from place when the user picks an explicit Light chip.
      place = place.replace(/\b(in\s+warm\s+golden[- ]hour\s+light|at\s+golden\s+hour|golden\s+hour|at\s+sunset|at\s+sunrise|at\s+dawn|at\s+dusk|at\s+night|under\s+moonlight|in\s+(?:clear\s+)?daylight|lit\s+by\s+neon)\b/gi, '')
        .replace(/\s{2,}/g, ' ').replace(/,\s*,/g, ',').replace(/^[\s,]+|[\s,]+$/g, '');
    }
    var weather = (b.weather || []).map(function (w) { return WEATHER_TEXT[w]; }).filter(Boolean);
    var first = place;
    if (light) { first = first ? first + ', ' + light : light.charAt(0).toUpperCase() + light.slice(1); }
    if (weather.length) { first = first ? first + ', with ' + list(weather) : 'With ' + list(weather); }
    if (first) { bits.push(first + '.'); }
    if ((b.mood || []).length) {
      bits.push('The mood is ' + list(b.mood) + '.');
    }
    if ((b.things || []).length) { bits.push('In the scene: ' + list(b.things) + '.'); }
    return bits.join(' ');
  }

  function sectionLine(sec) {
    if (!sec) { return ''; }
    var said = (sec.text || '').trim().replace(/[.\s]+$/, '');
    var cam = sec.camera && sec.camera !== 'auto' ? CAM_TEXT[sec.camera] : '';
    if (cam && said) {
      // Drop a trailing generic camera sentence from Gemma text so picking a Camera chip does not double up moves.
      said = said.replace(/\.\s*(The camera|A (?:slow )?(?:drone|crane|dolly|tracking|handheld|panning|orbiting) shot)[^.]*$/i, '').trim();
    }
    return [said ? said + '.' : '', cam].filter(Boolean).join(' ');
  }

  function textOf(b, secs, inst) {
    var out = [];
    var isInst = inst === undefined ? isInstrumental() : inst;
    var scene = sceneLine(b);
    if (scene) { out.push(scene); }
    if (!isInst && (b.looks || '').trim()) { out.push('Singer: ' + b.looks.trim().replace(/\.$/, '') + '.'); }
    if (!isInst) { out.push('Performance: ' + b.perf + ', ' + b.expr + ', ' + FRAME_TEXT[b.frame] + '.'); }
    if ((b.people || '').trim()) { out.push('People: ' + b.people.trim().replace(/\.$/, '') + '.'); }
    out.push('Story shots: ' + WHO_TEXT[b.who] + '.');
    (secs || sections()).forEach(function (c) {
      var sec = b.sections[c.cue], line = sectionLine(sec);
      if (line) { out.push(c.cue + (sec.new ? ' new' : '') + ': ' + line); }
    });
    return out.join('\n');
  }

  function sections() { return (B.plan && B.plan.sections) || []; }

  function syncSectionPics() {
    var s = settings(), b = B.board;
    if (!b) { return; }
    s.ltx_section_pics = s.ltx_section_pics || {};
    b.sections = b.sections || {};
    Object.keys(s.ltx_section_pics).forEach(function (cue) {
      var ref = s.ltx_section_pics[cue];
      if (!ref) { return; }
      if (!b.sections[cue]) { b.sections[cue] = { text: '', camera: 'auto', new: false, picture: ref }; }
      else if (!b.sections[cue].picture) { b.sections[cue].picture = ref; }
    });
    Object.keys(b.sections).forEach(function (cue) {
      var ref = b.sections[cue] && b.sections[cue].picture;
      if (ref && !s.ltx_section_pics[cue]) { s.ltx_section_pics[cue] = ref; }
    });
  }

  function setSectionPicture(cue, ref, s, b) {
    s = s || settings();
    b = b || B.board;
    if (!b) { return; }
    b.sections = b.sections || {};
    if (!b.sections[cue]) { b.sections[cue] = { text: '', camera: 'auto', new: false }; }
    s.ltx_section_pics = s.ltx_section_pics || {};
    if (ref) {
      b.sections[cue].picture = ref;
      s.ltx_section_pics[cue] = ref;
    } else {
      delete b.sections[cue].picture;
      delete s.ltx_section_pics[cue];
    }
  }

  function sectionPictureOf(cue) {
    var s = settings(), b = B.board;
    var fromSet = (s.ltx_section_pics && s.ltx_section_pics[cue]) || '';
    var fromBoard = (b && b.sections && b.sections[cue] && b.sections[cue].picture) || '';
    return fromSet || fromBoard || '';
  }

  function resolvePic(spec) {
    if (!spec || spec === 'cover') {
      return { spec: '', thumb: B.ctx.coverUrl, full: B.ctx.coverUrl, label: t('The cover') };
    }
    var d = B.ctx.data || {};
    if (spec.indexOf('u:') === 0) {
      var uid = spec.slice(2);
      var hit = (d.uploads || []).filter(function (u) { return u.id === uid; })[0];
      if (!hit) { return null; }
      return { spec: spec, thumb: hit.thumb, full: hit.url || hit.thumb, label: hit.name || t('Uploaded picture') };
    }
    var hist = (d.history || []).filter(function (h) { return h.id === spec; })[0];
    if (!hist) { return null; }
    var hUrl = '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/art/history/' + encodeURIComponent(hist.id) + '.png?v=' + esc(hist.v || '');
    return { spec: hist.id, thumb: hUrl, full: hUrl, label: t('Earlier cover') };
  }

  function unusedVideoCount() {
    var d = B.ctx && B.ctx.data;
    return ((d && d.uploads) || []).filter(function (u) {
      return !u.in_use && (u.kind === 'keyframe' || u.kind === 'angle');
    }).length;
  }

  function galleryItems(keepSpecs, opts) {
    opts = opts || {};
    var scope = opts.scope || 'take';
    var mode = opts.mode || 'singer';
    var takeId = (B.ctx && B.ctx.takeId) || '';
    var d = B.ctx.data || {};
    var keep = {};
    (keepSpecs || []).forEach(function (k) { if (k) { keep[k] = true; } });
    var pooled = {};
    (d.uploads || []).forEach(function (u) { pooled[u.id] = true; });
    var items = [{ spec: '', poolId: '', thumb: B.ctx.coverUrl, full: B.ctx.coverUrl, label: t('The cover'),
                   isCover: true, take_id: takeId, take_title: '', kind: 'cover', in_use: true }];
    (d.history || []).forEach(function (h) {
      if ((h.digest && pooled[h.digest]) && !keep[h.id]) { return; }
      var hUrl = '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/art/history/' + encodeURIComponent(h.id) + '.png?v=' + esc(h.v || '');
      items.push({ spec: h.id, poolId: '', thumb: hUrl, full: hUrl, label: t('Earlier cover'),
                   isCover: false, take_id: takeId, take_title: '', kind: 'history', in_use: false });
    });
    (d.uploads || []).forEach(function (u) {
      var ref = 'u:' + u.id;
      if (u.id === d.cover_digest && !keep[ref]) { return; }
      var k = u.kind || 'upload';
      var mine = Boolean(u.take_id && u.take_id === takeId);
      var allow = Boolean(keep[ref]);
      if (!allow) {
        if (mode === 'singer') {
          if (scope === 'take') {
            allow = mine && k !== 'keyframe';
          } else if (scope === 'portraits') {
            allow = (k === 'upload' || k === 'portrait');
          } else {
            allow = true;
          }
        } else {
          if (scope === 'take') {
            allow = mine;
          } else {
            allow = true;
          }
        }
      }
      if (!allow) { return; }
      var lbl = u.name || t('Uploaded picture');
      if (!mine && u.take_title) { lbl = lbl + ' (' + u.take_title + ')'; }
      items.push({
        spec: ref, poolId: u.id, thumb: u.thumb, full: u.url || u.thumb, label: lbl,
        isCover: false, take_id: u.take_id || '', take_title: u.take_title || '',
        kind: k, in_use: Boolean(u.in_use), kept: Boolean(keep[ref])
      });
    });
    return items;
  }

  function groupByTake(items) {
    var takeId = (B.ctx && B.ctx.takeId) || '';
    var order = [], byKey = {};
    items.forEach(function (it) {
      var key = (it.isCover || it.kind === 'history' || it.take_id === takeId || it.kept)
        ? '__cur__' : (it.take_id || '__shared__');
      if (!byKey[key]) {
        var lbl = key === '__cur__' ? t('This take') : (key === '__shared__' ? t('Shared') : (it.take_title || t('Other take')));
        byKey[key] = { key: key, label: lbl, items: [] };
        order.push(key);
      }
      byKey[key].items.push(it);
    });
    order.sort(function (a, b) {
      if (a === '__cur__') { return -1; }
      if (b === '__cur__') { return 1; }
      if (a === '__shared__') { return 1; }
      if (b === '__shared__') { return -1; }
      return 0;
    });
    return order.map(function (k) { return byKey[k]; });
  }

  // A choice changed: kept, the text written afresh (unless it was edited by hand), saved, the shots asked again.
  function changed(rewrite) {
    var s = settings();
    s.ltx_board = B.board;
    if (rewrite !== false && !s.ltx_hand) {
      s.ltx_prompt = textOf(B.board);
      var box = document.getElementById('sb-text');
      if (box) { box.value = s.ltx_prompt; }
    }
    B.ctx.save();
    askPlan();
  }

  /* ------------------------------------------------------------ the shots */

  function askPlan() {
    if (B.planTimer) { clearTimeout(B.planTimer); }
    B.planTimer = setTimeout(function () {
      B.planTimer = null;
      var n = ++B.planAsked;
      B.ctx.api(base() + '/plan', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ settings: settings() }) })
        .then(function (plan) {
          if (n !== B.planAsked || !isOpen()) { return; }
          var first = !B.plan, was = B.plan && B.selected != null && B.plan.parts[B.selected];
          B.plan = plan;
          if (was) {      // the same moment of the song, whatever number it has now
            var mid = (was.at + was.until) / 2, at = -1;
            plan.parts.forEach(function (p, i) { if (mid >= p.at && mid < p.until) { at = i; } });
            B.selected = at >= 0 ? at : null;
          }
          if (first) { firstPlan(); } else { paintBars(); }
        })
        .catch(function (err) { B.error = tr(err.message || String(err)); paint(); });
    }, B.plan ? 350 : 0);
  }

  // The sections are known once the first plan is in: a take with words and no storyboard has them read in now.
  function firstPlan() {
    var s = settings();
    if (!B.board) {
      B.board = s.ltx_prompt ? boardFromText(s.ltx_prompt, sections()) : freshBoard();
      if (!s.ltx_prompt && !isInstrumental()) { B.board.who = 'singer'; }
      if (B.board.lost) { s.ltx_hand = true; }
      delete B.board.lost;
      s.ltx_board = B.board;
      syncSectionPics();
      // the text read in is the storyboard's own from here: written afresh, unless it was the person's by hand
      if (!s.ltx_hand) { s.ltx_prompt = textOf(B.board); B.ctx.save(); askPlan(); }
    } else {
      syncSectionPics();
    }
    paint();
  }

  function partsIn(c) {
    return ((B.plan && B.plan.parts) || []).map(function (p, i) { return { p: p, i: i }; }).filter(function (x) {
      var mid = (x.p.at + x.p.until) / 2;
      return mid >= c.start - 0.01 && mid < c.end + 0.01;
    });
  }

  function barHtml(c) {
    var parts = partsIn(c), len = Math.max(0.1, c.end - c.start);
    return parts.map(function (x, pos) {
      var p = x.p, sel = B.selected === x.i;
      var edited = Boolean(p.custom_prompt || (p.custom_camera && p.custom_camera !== 'auto') || typeof p.custom_hold === 'boolean' || p.custom_mood);
      var cont = Boolean(!p.new && pos > 0);
      var nextCont = Boolean(pos + 1 < parts.length && !parts[pos + 1].p.new);
      var what = { singer: t('The singer'), away: t('A scene'), story: t('A scene') }[p.camera] || '';
      var tip = clock(p.at) + '–' + clock(p.until) + ' · ' + what + (cont ? ' · ' + t('carries on from the last shot') : '') + (edited ? ' (' + t('edited') + ')' : '');
      return '<button type="button" class="sb-shot ' + esc(p.camera) + (sel ? ' sel' : '') + (edited ? ' edited' : '') +
        (cont ? ' cont' : '') + (nextCont ? ' has-cont' : '') + '" data-shot="' + x.i + '" style="flex: ' +
        ((p.until - p.at) / len).toFixed(4) + '" title="' + esc(tip) + '"></button>';
    }).join('');
  }

  // A change to a shot is kept under the shot's place in the song, so it stays with those words when the cuts move
  function editKey(p, i) { return p.edit || String(i); }

  function changeShot(i, change) {
    var s = settings(), p = B.plan && B.plan.parts[i];
    if (!p) { return; }
    var key = editKey(p, i), cur = Object.assign({ camera: 'auto', prompt: '' }, (s.ltx_overrides || {})[key]);
    s.ltx_overrides = s.ltx_overrides || {};
    change(cur);
    if ((cur.camera || 'auto') === 'auto' && !cur.prompt && typeof cur.hold !== 'boolean' && typeof cur.mood !== 'string') { delete s.ltx_overrides[key]; }
    else {
      if (p.edit) { cur.at = p.at; cur.until = p.until; cur.sung = p.sung || ''; }
      s.ltx_overrides[key] = cur;
    }
    B.ctx.save();
  }

  function shotHtml(c) {
    var x = partsIn(c).filter(function (y) { return y.i === B.selected; })[0];
    if (!x) { return ''; }
    var p = x.p, s = settings(), key = editKey(p, x.i), ov = (s.ltx_overrides && s.ltx_overrides[key]) || {};
    var curCam = ov.camera || 'auto';
    var hasOv = Boolean((curCam && curCam !== 'auto') || (ov.prompt && ov.prompt.trim()) || typeof ov.hold === 'boolean' || typeof ov.mood === 'string');
    var what = { singer: t('The singer'), away: t('A scene'), story: t('A scene') }[p.camera] || '';
    var extrasTag = '';
    if (p.camera === 'singer' && (s.ltx_singer_angles || []).length > 0) {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Angle {n}', { n: (p.singer_angle_idx || 0) + 1 })) + '</span>';
    } else if (p.camera !== 'singer' && p.picture && p.picture !== 'cover' && p.picture !== 'none') {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Scene picture')) + '</span>';
    }
    if (!p.new) {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Carries on')) + '</span>';
    }
    if (p.director_cut && (!ov.camera || ov.camera === 'auto')) {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Chosen for you')) + '</span>';
    }
    var allParts = (B.plan && B.plan.parts) || [];
    var prevPart = x.i > 0 ? allParts[x.i - 1] : null;
    var canToggleHold = Boolean(prevPart && (prevPart.camera === p.camera || (p.camera !== 'singer' && prevPart.camera !== 'singer')));
    var playKey = 'shot:' + x.i;
    return '<div class="sb-told" data-shot-panel="' + x.i + '">' +
      '<div class="sb-told-head">' +
        '<button type="button" class="ghost small sb-play-btn' + (B.playingAt === playKey ? ' playing' : '') + '" data-sb-play-key="' + playKey + '" data-at="' + p.at.toFixed(3) + '" data-end="' + p.until.toFixed(3) + '" title="' + esc(t('Hear this shot')) + '">' + (B.playingAt === playKey ? '❚❚' : '▶') + '</button>' +
        '<span>' + esc(t('Shot {n}', { n: x.i + 1 }) + ' · ' + clock(p.at) + '–' + clock(p.until) + ' · ' + what) + extrasTag + '</span>' +
        (p.sung ? '<em class="sb-told-sung">“' + esc(p.sung) + '”</em>' : '') +
        '<span class="sb-told-acts">' +
          (hasOv ? '<button type="button" class="link" data-sb-shot-reset="' + x.i + '">' + esc(t('Reset shot')) + '</button>' : '') +
          (B.ctx && B.ctx.previewShot && B.ctx.data && B.ctx.data.ltx ? '<button type="button" class="primary small" data-sb-shot-preview="' + x.i + '" data-at="' + p.at.toFixed(3) + '" data-dur="' + (p.until - p.at).toFixed(2) + '">' + esc(t('Preview this shot')) + '</button>' : '') +
        '</span>' +
      '</div>' +
      '<div class="sb-shot-cam-row"><label>' + esc(t('Camera')) + '</label><div class="anim-chips" data-sb-shot-cam="' + x.i + '">' +
        SHOT_CAMS.map(function (o) {
          return '<button type="button" class="anim-chip' + (curCam === o[0] || (o[0] === 'away' && curCam === 'story') ? ' on' : '') + '" data-v="' + o[0] + '">' + esc(o[1]) + '</button>';
        }).join('') +
      '</div>' +
      (p.camera === 'singer' && B.ctx.data.shot_mood && window.SingerDetails
        ? window.SingerDetails.mood(typeof ov.mood === 'string' ? ov.mood : p.mood, 'data-sb-shot-mood="' + x.i + '"') : '') +
      (canToggleHold
        ? '<label class="sb-new sb-shot-hold"><input type="checkbox" data-sb-shot-hold="' + x.i + '"' + (!p.new ? ' checked' : '') + '> ' +
          esc(t('Carry on from the last shot')) + '</label>'
        : '') +
      '</div>' +
      '<textarea class="sb-shot-edit" rows="2" maxlength="1200" data-sb-shot-prompt="' + x.i + '">' + esc(ov.prompt || p.prompt) + '</textarea>' +
    '</div>';
  }

  function paintBars() {
    var meta = document.getElementById('sb-plan-meta');
    if (meta && B.plan) {
      meta.textContent = fmtEta(B.plan.estimate);
    }
    paintLost();
    sections().forEach(function (c, i) {
      var bar = document.querySelector('#storyboard-modal [data-bar="' + i + '"]');
      if (bar) { bar.innerHTML = barHtml(c); }
      var told = document.querySelector('#storyboard-modal [data-told="' + i + '"]');
      if (told) { told.innerHTML = shotHtml(c); wireShotPanel(told); }
    });
  }

  // Changes to single shots that no shot takes any more: said, and taken out only when asked
  function lostHtml() {
    var lost = (B.plan && B.plan.lost_edits) || [];
    if (!lost.length) { return ''; }
    return '<p class="art-hint anim-singer-tip">' + esc(t('Changes made to single shots at {times} no longer match a shot, so the video leaves them out.', {
      times: lost.map(function (e) { return e.at == null ? '?' : clock(e.at); }).join(', ') })) +
      ' <button type="button" class="link" data-sb-lost>' + esc(t('Remove them')) + '</button></p>';
  }

  function paintLost() {
    var el = document.getElementById('sb-lost');
    if (el) { el.innerHTML = lostHtml(); }
  }

  function wireShotPanel(container) {
    if (!container) { return; }
    container.querySelectorAll('[data-sb-play-key]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        playSbAt(Number(btn.dataset.at), Number(btn.dataset.end), btn.dataset.sbPlayKey);
      });
    });
    container.querySelectorAll('[data-sb-shot-cam]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var btn = e.target.closest('button[data-v]');
        if (!btn) { return; }
        changeShot(Number(group.dataset.sbShotCam), function (cur) { cur.camera = btn.dataset.v; });
        askPlan();
      });
    });
    container.querySelectorAll('[data-sb-shot-mood]').forEach(function (sel) {
      sel.addEventListener('change', function () {
        changeShot(Number(sel.dataset.sbShotMood), function (cur) { cur.mood = sel.value; });
        askPlan();
      });
    });
    container.querySelectorAll('[data-sb-shot-hold]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        changeShot(Number(cb.dataset.sbShotHold), function (cur) { cur.hold = Boolean(cb.checked); });
        askPlan();
      });
    });
    container.querySelectorAll('[data-sb-shot-prompt]').forEach(function (ta) {
      ta.addEventListener('input', function () {
        changeShot(Number(ta.dataset.sbShotPrompt), function (cur) { cur.prompt = ta.value.trim(); });
      });
    });
    container.querySelectorAll('[data-sb-shot-reset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var i = Number(btn.dataset.sbShotReset), s = settings(), p = B.plan.parts[i];
        if (s.ltx_overrides && p) { delete s.ltx_overrides[editKey(p, i)]; }
        B.ctx.save();
        askPlan();
      });
    });
    container.querySelectorAll('[data-sb-shot-preview]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var at = Number(btn.dataset.at), dur = Number(btn.dataset.dur);
        stopSbAudio();
        close();
        if (B.ctx && B.ctx.previewShot) { B.ctx.previewShot(at, dur); }
      });
    });
  }

  /* ------------------------------------------------------------ painting */

  function chips(key, opts, current, many) {
    return '<div class="anim-chips" data-sb-chips="' + key + '"' + (many ? ' data-many="1"' : '') + '>' + opts.map(function (o) {
      var on = many ? (current || []).indexOf(o[0]) >= 0 : current === o[0];
      return '<button type="button" class="anim-chip' + (on ? ' on' : '') + '" data-v="' + esc(o[0]) + '">' + esc(o[1]) + '</button>';
    }).join('') + '</div>';
  }

  function pick(name, html) {
    return '<div class="sb-pick"><label>' + esc(name) + '</label>' + html + '</div>';
  }

  function paint() {
    var modal = document.getElementById('storyboard-modal');
    if (!modal) { return; }
    var body = modal.querySelector('.sb-body');
    var s = settings(), d = B.ctx.data;
    if (!B.plan || !B.board) {
      body.innerHTML = B.error ? '<p class="art-hint anim-error">' + esc(B.error) + '</p>' : '<p class="art-hint">' + esc(t('Loading…')) + '</p>';
      return;
    }
    var b = B.board, hand = Boolean(s.ltx_hand);
    var isInst = isInstrumental();
    var canRefDraw = Boolean(d.flux2_ref || d.can_draw_portrait);
    var angles = Array.isArray(s.ltx_singer_angles) ? s.ltx_singer_angles : [];
    var duet = hasTwo(), second = duet && B.second;
    var keepSpecs = [s.ltx_singer || ''].concat(angles, s.ltx_singer_2 || '');
    var picScope = isInst ? (B.picScope === 'all' ? 'all' : 'take') : (B.picScope || 'take');
    var items = galleryItems(keepSpecs, { scope: picScope, mode: isInst ? 'world' : 'singer' });
    if (second) { items = items.filter(function (it) { return it.spec && it.spec !== s.ltx_singer; }); }
    var unusedN = unusedVideoCount();
    function picTileHtml(it) {
      var delBtn = it.poolId
        ? '<button type="button" class="sb-pic-del" data-sb-pic-del="' + esc(it.poolId) + '" title="' + esc(t('Delete this image')) + '">&times;</button>'
        : '';
      if (isInst) {
        return '<div class="sb-pic-wrap">' +
          '<button type="button" class="anim-pic' + (it.isCover ? ' on' : '') + '" data-sb-world-pic="' + esc(it.spec) +
            '" data-sb-full="' + esc(it.full) + '" data-sb-label="' + esc(it.label) + '" title="' + esc(it.label) + '">' +
            '<img src="' + esc(it.thumb) + '" alt="" loading="lazy"></button>' +
          (it.isCover ? '<span class="sb-angle-badge primary" title="' + esc(t('World visual anchor')) + '">★</span>' : '') +
          delBtn +
        '</div>';
      }
      if (second) {
        var isSecond = s.ltx_singer_2 === it.spec;
        return '<div class="sb-pic-wrap"><button type="button" class="anim-pic' + (isSecond ? ' on' : '') + '" data-sb-second="' + esc(it.spec) +
          '" data-sb-full="' + esc(it.full) + '" data-sb-label="' + esc(it.label) + '" title="' + esc(it.label) + '" aria-pressed="' + isSecond + '">' +
          '<img src="' + esc(it.thumb) + '" alt="" loading="lazy"></button>' + delBtn + '</div>';
      }
      var isPrimary = (s.ltx_singer || '') === it.spec;
      var angIdx = angles.indexOf(it.spec);
      var badge = '';
      if (isPrimary) {
        badge = '<span class="sb-angle-badge primary" title="' + esc(t('Primary singer portrait (Angle 1)')) + '">1</span>';
      } else if (angIdx >= 0) {
        badge = '<button type="button" class="sb-angle-badge companion" data-sb-angle-toggle="' + esc(it.spec) +
          '" title="' + esc(t('Companion angle {n} (click to remove)', { n: angIdx + 2 })) + '">' + (angIdx + 2) + '</button>';
      } else if (angles.length < maxPhotos()) {
        badge = '<button type="button" class="sb-angle-badge add" data-sb-angle-toggle="' + esc(it.spec) +
          '" title="' + esc(t('Add as companion camera angle')) + '">+</button>';
      }
      return '<div class="sb-pic-wrap">' +
        '<button type="button" class="anim-pic' + (isPrimary ? ' on' : angIdx >= 0 ? ' sb-pic-angle' : '') + '" data-sb-singer="' + esc(it.spec) +
          '" data-sb-full="' + esc(it.full) + '" data-sb-label="' + esc(it.label) + '" title="' + esc(it.label) + '">' +
          '<img src="' + esc(it.thumb) + '" alt="" loading="lazy"></button>' + badge + delBtn +
      '</div>';
    }
    var actionTiles = '<button type="button" class="anim-pic sb-pic-add" id="sb-pic-add" title="' + esc(isInst ? t('Upload a scene reference image') : t('Upload a picture of the singer')) + '">' +
        (B.uploading ? '…' : '+') + '</button>' +
      (d.can_draw_portrait ? '<button type="button" class="anim-pic sb-pic-gen' + (B.drawOpen ? ' on' : '') + '" id="sb-pic-gen" title="' +
        esc(isInst ? t('Draw an extra scene still into your uploads pool') : t('Draw a singer portrait with AI without changing the album cover')) + '">' +
        esc(B.drawing ? '…' : t('Draw')) + '</button>' : '') +
      '<input type="file" id="sb-pic-file" accept="image/*"' + (isInst || second ? '' : ' multiple') + ' class="hidden">';
    var pics = '';
    if (picScope === 'take') {
      pics = '<div class="anim-pics">' + items.map(picTileHtml).join('') + actionTiles + '</div>';
    } else {
      var groups = groupByTake(items);
      pics = '<div class="sb-pic-groups">' + groups.map(function (g, gi) {
        return '<div class="sb-pic-group">' +
          '<div class="sb-pic-group-label">' + esc(g.label) + '</div>' +
          '<div class="anim-pics">' + g.items.map(picTileHtml).join('') + (gi === 0 ? actionTiles : '') + '</div>' +
        '</div>';
      }).join('') + (groups.length ? '' : '<div class="anim-pics">' + actionTiles + '</div>') + '</div>';
    }
    var allUps = d.uploads || [];
    var nPortraitsAll = allUps.filter(function (u) { var k = u.kind || 'upload'; return k === 'upload' || k === 'portrait'; }).length;
    var scopePills = isInst
      ? ('<div class="sb-scope-pills" data-sb-pic-scope>' +
          '<button type="button" class="sb-scope-pill' + (picScope === 'take' ? ' on' : '') + '" data-v="take">' + esc(t('This take')) + '</button>' +
          '<button type="button" class="sb-scope-pill' + (picScope === 'all' ? ' on' : '') + '" data-v="all">' + esc(t('All takes ({n})', { n: allUps.length })) + '</button>' +
        '</div>')
      : ('<div class="sb-scope-pills" data-sb-pic-scope>' +
          '<button type="button" class="sb-scope-pill' + (picScope === 'take' ? ' on' : '') + '" data-v="take">' + esc(t('This take')) + '</button>' +
          '<button type="button" class="sb-scope-pill' + (picScope === 'portraits' ? ' on' : '') + '" data-v="portraits">' + esc(t('All portraits ({n})', { n: nPortraitsAll })) + '</button>' +
          '<button type="button" class="sb-scope-pill' + (picScope === 'all' ? ' on' : '') + '" data-v="all">' + esc(t('All ({n})', { n: allUps.length })) + '</button>' +
        '</div>');
    var defaultDrawPrompt = isInst
      ? (b.place ? (b.place + ', cinematic 35mm film still, atmospheric lighting, rich textures, no people')
        : 'Cinematic 35mm film still of an atmospheric landscape, dramatic natural lighting, rich textures, no people')
      : (b.looks && !second
        ? ('Head-and-shoulders studio portrait of ' + b.looks + ', shoulders and upper torso visible, plain unbranded attire with no text or logos, soft cinematic lighting, realistic film photography, looking at camera')
        : 'Head-and-shoulders studio portrait of a ' + (duet ? voiceOf(second ? 1 : 0) + ' ' : '') + 'vocalist, shoulders and upper torso visible, plain unbranded attire with no text or logos, soft cinematic lighting, realistic film photography, looking at camera');
    var drawBox = B.drawOpen ? ('<div class="sb-draw-box">' +
      '<textarea rows="' + ((B.drawPrompt || '').length > 300 ? 8 : 2) + '" class="sb-line" id="sb-draw-prompt" maxlength="1500">' + esc(B.drawPrompt || defaultDrawPrompt) + '</textarea>' +
      '<button type="button" class="primary small" id="sb-draw-go"' + (B.drawing ? ' disabled' : '') + '>' +
        esc(B.drawing ? t('Drawing…') : (isInst ? t('Draw image') : t('Draw portrait'))) + '</button>' +
      (d.enricher && !isInst ? '<button type="button" class="ghost small" id="sb-draw-enrich"' + (anyBusy() ? ' disabled' : '') +
        ' title="' + esc(t('{name} writes this out as a full description, to change as you like before drawing', { name: d.enricher.name })) + '">' + esc(t('Enrich with LLM')) + '</button>' : '') +
    '</div>') : '';
    var things = '<div class="anim-chips sb-things">' + (b.things || []).map(function (x, i) {
      return '<button type="button" class="anim-chip on" data-sb-thing="' + i + '" title="' + esc(t('Remove')) + '">' + esc(x) +
        '<span class="sb-x" aria-hidden="true">×</span></button>';
    }).join('') + '<input type="text" class="sb-thing-new" id="sb-thing-new" maxlength="40" placeholder="' + esc(t('Add…')) + '"></div>';

    var activePresets = isInst ? INST_PRESETS : PRESETS;
    var presetBar = '<div class="sb-presets"><label>' + esc(t('Quick presets')) + '</label><div class="anim-chips">' +
      activePresets.map(function (pr) {
        return '<button type="button" class="anim-chip" data-sb-preset="' + esc(pr.id) + '">' + esc(pr.name) + '</button>';
      }).join('') + '</div><span class="sb-plan-meta" id="sb-plan-meta">' + esc(fmtEta(B.plan.estimate)) + '</span></div>';

    var pruneLink = unusedN > 0
      ? '<button type="button" class="link sb-prune-link" id="sb-prune-unused"' + (B.pruning ? ' disabled' : '') +
          ' title="' + esc(t('Delete drawn scenes and angles no take uses')) + '">' +
          esc(B.pruning ? t('Cleaning…') : t('Clean up {n} unused', { n: unusedN })) + '</button>'
      : '';
    var act = function (id, label) { return '<button type="button" class="ghost small" id="' + id + '">' + esc(label) + '</button>'; };
    var tab = function (n) {
      var on = second === Boolean(n);
      return '<button type="button" class="sb-scope-pill' + (on ? ' on' : '') + '" data-sb-tab="' + n + '" aria-pressed="' + on + '">' +
        esc(voiceOf(n) === 'male' ? t('Male lines') : t('Female lines')) + '</button>';
    };
    var whoBar = duet ? '<div class="sb-who-bar">' + tab(0) + tab(1) + '</div>' : '';
    var details = function (spec) {      // what they are like, as in Guided (animate.js)
      return !window.SingerDetails ? '' : window.SingerDetails.html({ s: s, spec: spec, uploads: allUps, open: B.detailsOpen, look: d.ltx_enhancer, looking: Boolean(B.looking) });
    };
    var addSinger = !duet && d.add_singer && !isInst ? act('sb-two-singers', t('Add a second singer')) : '';
    var leftCard = isInst
      ? ('<div class="art-group"><div class="art-group-head sb-head-row"><span>' + esc(t('The world')) + '</span>' + scopePills + '</div>' + pics + drawBox +
          (pruneLink ? '<div class="sb-angles-bar">' + pruneLink + '</div>' : '') +
          '<p class="art-hint">' + esc(t('The scenes keep to the world of the cover (★). Add or draw more pictures here to use for a section below.')) + '</p>' +
        '</div>')
      : ('<div class="art-group"><div class="art-group-head sb-head-row"><span>' + esc(t('The singer')) + '</span>' + scopePills + '</div>' + whoBar + pics + drawBox +
          (second ? '<div class="sb-angles-bar">' + (s.ltx_singer_2 && d.add_singer !== undefined ? act('sb-swap', t('Swap voices')) : '') +
            (!marked() || s.ltx_singer_2 ? act('sb-one-singer', t('Remove')) : '') + '</div>' +
            '<p class="art-hint">' + esc(t('Click a photo for the second singer, shown on the lines they sing.')) +
            (marked() ? '' : ' ' + esc(t('Each line goes to the voice heard in it.'))) + '</p>' + (s.ltx_singer_2 ? details(s.ltx_singer_2) : '') :
          (canRefDraw || angles.length > 0 || pruneLink || addSinger ? '<div class="sb-angles-bar">' + addSinger +
            (canRefDraw ? '<button type="button" class="ghost small" id="sb-gen-angles"' + (anyBusy() ? ' disabled' : '') +
              ' title="' + esc(t('The same singer closer, from the side and from further away')) + '">' +
              esc(B.anglesBusy ? t('Drawing…') : t('Draw 3 more angles')) + '</button>' : '') +
            (angles.length > 0 ? '<span class="sb-angle-count">' + esc(t('{n} angles active', { n: angles.length + 1 })) + '</span>' +
              '<button type="button" class="link" id="sb-clear-angles">' + esc(t('Clear extra angles')) + '</button>' : '') +
            pruneLink +
          '</div>' : '') +
          '<p class="art-hint">' + esc(t('Click a photo for the singer (1). More angles of the same person, added with + or drawn, give the video more than one camera.')) + '</p>' +
          '<div class="art-field"><label>' + esc(t('Looks')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-looks" maxlength="300" value="' + esc(b.looks) + '" placeholder="' +
            esc(t('Leave blank to follow the portrait, or describe who sings')) + '"></div>' +
          ((B.portraitChanged || ((s.ltx_singer || '') && b.looksFor !== (s.ltx_singer || ''))) && (b.looks || '').trim()
            ? '<p class="art-hint anim-singer-tip">' +
                esc(t('This may describe another singer picture.')) +
                ' <button type="button" class="link" id="sb-clear-looks">' + esc(t('Clear Looks')) + '</button></p>'
            : '') + (s.ltx_singer || !d.cover_empty ? details(s.ltx_singer) : '')) +
          pick(t('Performance'), chips('perf', PERFS, b.perf)) +
          pick(t('Expression'), chips('expr', EXPRS, b.expr)) +
          pick(t('Framing'), chips('frame', FRAMES, b.frame)) +
        '</div>');

    var secs = sections();
    var assignedKfCount = secs.filter(function (c) { return Boolean(sectionPictureOf(c.cue)); }).length;
    var missingKfCount = Math.max(0, secs.length - assignedKfCount);
    var kfBtnLabel = B.kfBusy ? t('Drawing…')
      : (missingKfCount > 0 && assignedKfCount > 0 ? t('Draw the missing pictures ({n})', { n: missingKfCount })
        : (assignedKfCount === secs.length && secs.length > 0 ? t('Draw the scenes again') : t('Draw the scenes')));

    var html = '<div class="sb-helpers' + (hand ? ' sb-dim' : '') + '">' + presetBar +
      '<div class="sb-cols">' +
        leftCard +
        '<div class="art-group"><div class="art-group-head">' + esc(t('The story')) + '</div>' +
          '<div class="art-field"><label>' + esc(t('Where it is set and how it looks')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-place" maxlength="600" value="' + esc(b.place) + '" placeholder="' +
            esc(t('A seaside town at the end of summer, shot on film')) + '"></div>' +
          (s.ltx_treatment ? '<div class="art-field"><label>' + esc(t('The people in it')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-people" maxlength="400" value="' + esc(b.people || '') + '"></div>' : '') +
          pick(t('Mood'), chips('mood', MOODS, b.mood, true)) +
          pick(t('Lighting'), chips('light', LIGHTS, b.light)) +
          pick(t('Weather'), chips('weather', WEATHER, b.weather, true)) +
          pick(t('Things in it'), things) +
          pick(t('In the scenes'), chips('who', isInst ? WHO_INST : WHO, isInst && b.who === 'singer' ? 'place' : b.who)) +
          (isInst ? '' : pick(t('Scenes without the singer'), chips('cut', CUTS, s.ltx_cutaways || 'some'))) +
          pick(t('Pacing'), chips('pacing', PACINGS, s.ltx_pacing || 'balanced')) +
          pick(t('Transitions'), chips('trans', TRANS, s.ltx_transition || 'cut')) +
        '</div>' +
      '</div>' +
      '<div class="art-group"><div class="art-group-head">' + esc(t('Storyboard')) + '</div>';
    var showCuts = ['some', 'many'].indexOf(s.ltx_cutaways || 'some') >= 0;
    var busyNow = anyBusy();
    var showCutTools = !isInst && showCuts;
    html += '<div id="sb-lost">' + lostHtml() + '</div>';
    if (d.storyline || canRefDraw || showCutTools) {
      html += '<div class="anim-story-row">' +
        (d.storyline ? '<button type="button" class="ghost small" id="sb-fill"' + (busyNow ? ' disabled' : '') + '>' +
          esc(B.busy ? t('Writing…') : t('Write the story for me')) + '</button>' : '') +
        (showCutTools && d.storyline ? '<button type="button" class="ghost small" id="sb-direct-cuts"' + (busyNow ? ' disabled' : '') +
          ' title="' + esc(t('Choose the singer or a scene for each line, from the words')) + '">' +
          esc(B.cutsBusy ? t('Choosing…') : t('Choose the cuts for me')) + '</button>' : '') +
        (showCutTools ? '<button type="button" class="ghost small" id="sb-shuffle-cuts"' + (busyNow ? ' disabled' : '') +
          ' title="' + esc(t('Another mix of singer and scenes')) + '">' +
          esc(t('Shuffle cuts')) + '</button>' : '') +
        (canRefDraw ? '<button type="button" class="ghost small" id="sb-draw-kfs"' + (busyNow ? ' disabled' : '') +
          ' title="' + esc(t('Draw a picture for each section, for its scenes to open on')) + '">' +
          esc(kfBtnLabel) + '</button>' : '') +
        (assignedKfCount > 0 && !B.kfBusy ? '<button type="button" class="link" id="sb-clear-kfs">' + esc(t('Clear scene pictures')) + '</button>' : '') +
        (B.undo && !B.busy && !B.cutsBusy ? '<button type="button" class="link" id="sb-undo">' + esc(t('Undo')) + '</button>' : '') +
        '</div>' + (d.storyline ? '' : '<p class="art-hint">' + esc(t('Writing the story needs the Lyric drafts model or an external LLM.')) + '</p>') +
        '<div class="sb-job-line" id="sb-job-line" role="status">' + jobHtml() + '</div>' +
        (B.infoMsg ? '<p class="art-hint sb-info-msg">' + esc(B.infoMsg) + '</p>' : '') +
        (B.error ? '<p class="art-hint anim-error">' + esc(B.error) + '</p>' : '');
    }
    html += '<div class="sb-legend">' +
        (isInst ? '' : '<span><i class="singer"></i>' + esc(t('Singer')) + '</span><span><i class="away"></i>' + esc(t('Scene, while they sing')) + '</span>') +
        '<span><i class="story"></i>' + esc(t('Scene')) + '</span>' +
        '<span class="sb-legend-hint">' + esc(t('Click any shot to hear, change or preview it.')) + '</span></div>' +
      '<div class="sb-cards">' + secs.map(function (c, i) {
        var sec = b.sections[c.cue] || { text: '', camera: 'auto', new: false };
        var kind = c.sung ? (fuller(c.cue) ? t('sung · fuller') : t('sung · calm')) : t('instrumental');
        var secPlayKey = 'sec:' + i;
        var kfSpec = sectionPictureOf(c.cue);
        var kfPic = kfSpec ? resolvePic(kfSpec) : null;
        var pickerOpen = B.kfPickerCue === c.cue;
        var drawingThis = B.kfCueBusy === c.cue;
        var ph = c.sung
          ? (b.who === 'place'
              ? t('What the scenes show here: the place, with no one in it')
              : t('What the scenes show here'))
          : t('What happens here');
        var pickerHtml = '';
        if (pickerOpen) {
          var kfScope = B.kfScope || 'take';
          var pickList = galleryItems([kfSpec], { scope: kfScope, mode: 'keyframe' });
          function kfOptHtml(it) {
            var sel = (it.spec || '') === (kfSpec || '');
            return '<button type="button" class="anim-pic sb-kf-opt' + (sel ? ' on' : '') + '" data-sb-kf-set="' + i + '" data-ref="' + esc(it.spec) +
              '" data-sb-full="' + esc(it.full) + '" data-sb-label="' + esc(it.isCover ? t('Auto (cover)') : it.label) +
              '" title="' + esc(it.isCover ? t('Auto (cover)') : it.label) + '"><img src="' + esc(it.thumb) + '" alt="" loading="lazy"></button>';
          }
          var kfBody = kfScope === 'take'
            ? '<div class="sb-kf-picker-grid">' + pickList.map(kfOptHtml).join('') + '</div>'
            : '<div class="sb-pic-groups">' + groupByTake(pickList).map(function (g) {
                return '<div class="sb-pic-group"><div class="sb-pic-group-label">' + esc(g.label) + '</div>' +
                  '<div class="sb-kf-picker-grid">' + g.items.map(kfOptHtml).join('') + '</div></div>';
              }).join('') + '</div>';
          pickerHtml = '<div class="sb-kf-picker" data-sb-kf-picker="' + i + '">' +
            '<div class="sb-kf-picker-head">' +
              '<span class="sb-kf-picker-label">' + esc(t('A picture for {sec}', { sec: c.cue })) + '</span>' +
              '<div class="sb-scope-pills" data-sb-kf-scope>' +
                '<button type="button" class="sb-scope-pill' + (kfScope === 'take' ? ' on' : '') + '" data-v="take">' + esc(t('This take')) + '</button>' +
                '<button type="button" class="sb-scope-pill' + (kfScope === 'all' ? ' on' : '') + '" data-v="all">' + esc(t('All takes')) + '</button>' +
                '<button type="button" class="sb-scope-pill" data-sb-kf-upload="' + i + '" title="' + esc(t('Upload a picture for this section without changing the singer')) + '">' + esc(t('+ Upload')) + '</button>' +
              '</div>' +
            '</div>' + kfBody + '<input type="file" class="hidden" accept="image/*" data-sb-kf-file="' + i + '"></div>';
        }
        return '<div class="sb-card" data-card="' + i + '">' +
          '<div class="sb-card-head">' +
            '<button type="button" class="ghost small sb-play-btn' + (B.playingAt === secPlayKey ? ' playing' : '') + '" data-sb-play-key="' + secPlayKey + '" data-at="' + c.start.toFixed(3) + '" data-end="' + c.end.toFixed(3) + '" title="' + esc(t('Hear this section')) + '">' + (B.playingAt === secPlayKey ? '❚❚' : '▶') + '</button>' +
            '<strong>' + esc(c.cue.charAt(0).toUpperCase() + c.cue.slice(1)) + '</strong>' +
            '<span class="sb-when">' + esc(clock(c.start) + '–' + clock(c.end)) + '</span><span class="sb-kind">' + esc(kind) + '</span></div>' +
          (c.words ? '<div class="sb-lyric-snip" title="' + esc(c.words) + '">“' + esc(c.words) + '”</div>' : '') +
          '<div class="sb-bar" data-bar="' + i + '">' + barHtml(c) + '</div>' +
          '<div class="sb-told-wrap" data-told="' + i + '">' + shotHtml(c) + '</div>' +
          '<div class="sb-card-main">' +
            '<div class="sb-sec-kf">' +
              '<div class="sb-kf-thumb-wrap">' +
                '<button type="button" class="sb-kf-thumb' + (kfPic ? ' has-pic' : '') + '" data-sb-kf-pick="' + i + '"' +
                  (kfPic ? (' data-sb-full="' + esc(kfPic.full) + '" data-sb-label="' + esc(c.cue + ' · ' + kfPic.label) + '"') : '') +
                  ' title="' + esc(kfPic ? t('This section\'s picture (click to change)') : t('No picture of its own (click to pick one)')) + '">' +
                  (kfPic ? ('<img src="' + esc(kfPic.thumb) + '" alt="" loading="lazy">') : ('<span>' + esc(t('Auto')) + '<small>' + esc(t('cover')) + '</small></span>')) +
                '</button>' +
                (kfPic ? '<button type="button" class="sb-kf-clear-badge" data-sb-kf-clear="' + i + '" title="' + esc(t('Reset to cover')) + '">&times;</button>' : '') +
              '</div>' +
              '<div class="sb-kf-acts">' +
                (canRefDraw ? '<button type="button" class="ghost small sb-kf-btn" data-sb-kf-draw="' + i + '"' +
                  (busyNow ? ' disabled' : '') + ' title="' + esc(t('Draw a picture for this section')) + '">' +
                  esc(drawingThis ? '…' : t('Draw')) + '</button>' : '') +
                '<button type="button" class="ghost small sb-kf-btn' + (pickerOpen ? ' on' : '') + '" data-sb-kf-pick="' + i + '">' +
                  esc(pickerOpen ? t('Done') : t('Pick')) + '</button>' +
              '</div>' +
            '</div>' +
            '<div class="sb-card-fields">' +
              '<div class="anim-chips sb-cams" data-sb-cam="' + i + '">' + CAMS.map(function (o) {
                return '<button type="button" class="anim-chip' + ((sec.camera || 'auto') === o[0] ? ' on' : '') + '" data-v="' + o[0] + '">' + esc(o[1]) + '</button>';
              }).join('') + '</div>' +
              '<textarea class="sb-card-text" rows="2" maxlength="600" data-sb-text="' + i + '" placeholder="' + esc(ph) + '">' + esc(sec.text) + '</textarea>' +
              '<div class="sb-card-foot">' +
                '<label class="sb-new"><input type="checkbox" data-sb-new="' + i + '"' + (sec.new ? ' checked' : '') + '> ' + esc(t('New scene')) + '</label>' +
              '</div>' +
            '</div>' +
          '</div>' +
          pickerHtml +
        '</div>';
      }).join('') + '</div></div></div>';

    html += '<div class="art-group sb-astext"><details' + (hand ? ' open' : '') + '><summary>' + esc(t('Edit as text')) + '</summary>' +
      '<p class="art-hint">' + esc(t('All of the above as the text the video is made from. Change it here for full control: the choices then step aside.')) + '</p>' +
      (hand ? '<p class="art-hint sb-hand">' + esc(t('Edited by hand: the choices no longer change it.')) +
        ' <button type="button" class="link" id="sb-back">' + esc(t('Back to the choices')) + '</button></p>' : '') +
      '<textarea id="sb-text" class="anim-ltx-prompt" rows="14">' + esc(s.ltx_prompt || '') + '</textarea>' +
      '<p class="art-hint anim-cues-hint">' + esc(t('Cues, a line each: "0:45 they begin to dance" from a time in the song, or "chorus: the camera rises" at each chorus ("chorus 2:" for one). Add "new" for a new scene ("1:30 new: a wide shot of the city"), and "new picture 2" to start it from an earlier cover.')) + '</p>' +
      '</details></div>';
    body.innerHTML = html;
    wire(body);
  }

  /* ------------------------------------------------------------ wiring */

  // The singer's pictures besides the main one; with the ones drawn from them there can be three more
  function maxPhotos() { return (B.ctx.data && B.ctx.data.max_photos) || 4; }

  // Another picture of the singer beside the main one, or one of them taken out.  Those that were not drawn from it are
  // kept by themselves too, so that a story's own angles can be drawn from them (animation.own_photos)
  function toggleAngle(ref, s, on) {
    var up = ((B.ctx.data && B.ctx.data.uploads) || []).filter(function (u) { return 'u:' + u.id === ref; })[0];
    (up && up.kind === 'angle' ? ['ltx_singer_angles'] : ['ltx_singer_angles', 'ltx_singer_photos']).forEach(function (key) {
      var list = (Array.isArray(s[key]) ? s[key] : []).filter(function (a) { return a !== ref; });
      if (on && list.length < maxPhotos() && ref !== (s.ltx_singer || '')) { list.push(ref); }
      s[key] = list;
    });
  }

  // Whether the first picture added beside the singer's is of them too, as in Guided (animate.js, whoIsIt)
  function whoIsIt(ref, s) {
    var up = ((B.ctx.data && B.ctx.data.uploads) || []).filter(function (u) { return 'u:' + u.id === ref; })[0];
    if ((up && up.kind === 'angle') || (s.ltx_singer_photos || []).length || s.ltx_singer_2 || !(marked() || B.ctx.data.add_singer) ||
        typeof window.confirmModal !== 'function') { return Promise.resolve('same'); }
    return window.confirmModal({ title: t('Who is this?'), message: t('Another picture of the same singer, or a second singer?'), either: true,
      confirmText: t('Second singer'), cancelText: t('Same singer') }).then(function (second) {
      return settings() !== s || second === null ? null : second ? 'second' : 'same';
    });
  }

  // Two singers: where the lyrics mark lines for each, or a second one was added to a song that does not say (animate.js)
  function marked() { return Boolean((B.ctx.data.voices || [])[1]); }
  function hasTwo() {
    return !isInstrumental() && (marked() || Boolean(B.ctx.data.add_singer && (settings().ltx_singer_2 || B.two)));
  }
  function voiceOf(n) {
    var lead = settings().ltx_voice || (B.ctx.data.voices || [])[0] || 'male';
    return n ? (lead === 'male' ? 'female' : 'male') : lead;
  }

  // The second singer's picture, or none.  With no look the two are drawn into one place, so not in the main one's own
  // pictures; those are back when there is one singer again.
  function setSecond(ref, s) {
    s.ltx_singer_2 = ref;
    if (!ref) { s.ltx_voice = ''; } else { toggleAngle(ref, s, false); }      // not one of the main one's any more
    if (!s.ltx_treatment) { s.ltx_singer_angles = ref ? [] : (s.ltx_singer_photos || []).slice(); }
    return false;
  }

  // A new picture of the singer: what was written about the last one's looks would only argue with it
  function newSinger(ref, s, b) {
    var had = Boolean((b.looks || '').trim()) && ref !== (s.ltx_singer || '');
    ['ltx_singer_angles', 'ltx_singer_photos'].forEach(function (key) {
      var list = Array.isArray(s[key]) ? s[key].slice() : [], at = list.indexOf(ref);
      // one of the singer's pictures made the main one: the one that was takes its place
      if (at >= 0) { if (s.ltx_singer) { list[at] = s.ltx_singer; } else { list.splice(at, 1); } }
      s[key] = list;
    });
    if (ref && ref === s.ltx_singer_2) { s.ltx_singer_2 = s.ltx_singer || ''; }      // the two change places
    s.ltx_singer = ref;
    B.portraitChanged = false;
    if (had) {
      b.looks = '';
      b.looksFor = ref;
      B.infoMsg = t('Looks was cleared: it described the singer before.');
    }
    return had;
  }

  function wire(body) {
    var s = settings(), b = B.board, isInst = isInstrumental();
    var activePresets = isInst ? INST_PRESETS : PRESETS;
    if (window.SingerDetails) { window.SingerDetails.wire(body, {
      set: function (spec, d) { window.SingerDetails.set(s, spec, d); changed(false); },
      opened: function (spec, open) { B.detailsOpen = open; },
      look: function (spec) {
        if (B.looking) { return; }
        B.looking = true;
        B.error = '';
        paint();
        window.SingerDetails.look(spec).then(function (seen) {
          if (settings() !== s) { return; }
          window.SingerDetails.set(s, spec, Object.assign({}, seen, window.SingerDetails.of(s, spec, B.ctx.data.uploads)));
          changed(false);
        }).catch(function (err) { B.error = tr(err.message); }).then(function () { B.looking = false; if (isOpen()) { paint(); } });
      }
    }); }
    body.querySelectorAll('[data-sb-preset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var pr = activePresets.filter(function (x) { return x.id === btn.dataset.sbPreset; })[0];
        if (!pr) { return; }
        remember();
        if (pr.perf) { b.perf = pr.perf; }
        if (pr.expr) { b.expr = pr.expr; }
        if (pr.frame) { b.frame = pr.frame; }
        if (pr.who) { b.who = pr.who; }
        if (pr.cut && pr.cut !== s.ltx_cutaways) { s.ltx_cutaways = pr.cut; s.ltx_director_cuts = {}; }
        s.ltx_pacing = pr.pacing; s.ltx_transition = pr.trans;
        s.ltx_hand = false;
        changed();
        paint();
      });
    });
    body.querySelectorAll('[data-sb-chips]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var btn = e.target.closest('button[data-v]');
        if (!btn) { return; }
        var key = group.dataset.sbChips, v = btn.dataset.v;
        if (key === 'cut') { s.ltx_cutaways = v; s.ltx_director_cuts = {}; }
        else if (key === 'pacing') { s.ltx_pacing = v; }
        else if (key === 'trans') { s.ltx_transition = v; }
        else if (group.dataset.many) {
          var at = b[key].indexOf(v);
          if (at >= 0) { b[key].splice(at, 1); } else { b[key].push(v); }
        } else { b[key] = v; }
        var curVal = key === 'cut' ? s.ltx_cutaways : key === 'pacing' ? s.ltx_pacing : key === 'trans' ? s.ltx_transition : b[key];
        group.querySelectorAll('button[data-v]').forEach(function (x) {
          x.classList.toggle('on', group.dataset.many ? b[key].indexOf(x.dataset.v) >= 0 : x.dataset.v === curVal);
        });
        changed(key !== 'pacing' && key !== 'trans');
        if (key === 'who' || key === 'cut') { paint(); }
      });
    });
    body.querySelectorAll('[data-sb-singer]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        hidePicZoom();
        changed(newSinger(btn.dataset.sbSinger || '', s, b));
        paint();
      });
      btn.addEventListener('mouseenter', function () { showPicZoom(btn); });
      btn.addEventListener('mouseleave', hidePicZoom);
      btn.addEventListener('focus', function () { showPicZoom(btn); });
      btn.addEventListener('blur', hidePicZoom);
    });
    body.querySelectorAll('[data-sb-second]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        hidePicZoom();
        changed(setSecond(s.ltx_singer_2 === btn.dataset.sbSecond ? '' : btn.dataset.sbSecond, s));
        B.two = true;
        paint();
      });
    });
    var toTab = function (n) { B.second = Boolean(n); B.drawPrompt = ''; paint(); };
    body.querySelectorAll('[data-sb-tab]').forEach(function (btn) {
      btn.addEventListener('click', function () { toTab(Number(btn.dataset.sbTab)); });
    });
    [['sb-two-singers', function () { B.two = true; toTab(1); }],
     ['sb-one-singer', function () { B.two = false; changed(setSecond('', s)); toTab(0); }],
     ['sb-swap', function () { s.ltx_voice = voiceOf(1); changed(false); paint(); }]].forEach(function (one) {
      var el = document.getElementById(one[0]);
      if (el) { el.addEventListener('click', one[1]); }
    });
    body.querySelectorAll('[data-sb-second], [data-sb-world-pic], .sb-kf-thumb.has-pic, .sb-kf-opt').forEach(function (btn) {
      btn.addEventListener('mouseenter', function () { showPicZoom(btn); });
      btn.addEventListener('mouseleave', hidePicZoom);
      btn.addEventListener('focus', function () { showPicZoom(btn); });
      btn.addEventListener('blur', hidePicZoom);
    });
    body.querySelectorAll('[data-sb-angle-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        hidePicZoom();
        var ref = btn.dataset.sbAngleToggle || '', on = (s.ltx_singer_angles || []).indexOf(ref) < 0;
        (on ? whoIsIt(ref, s) : Promise.resolve('same')).then(function (who) {
          if (!who) { return; }
          if (who === 'second') { B.two = true; changed(setSecond(ref, s)); toTab(1); return; }
          toggleAngle(ref, s, on);
          changed(false);
          paint();
        });
      });
    });
    body.querySelectorAll('[data-sb-pic-scope]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var btn = e.target.closest('button[data-v]');
        if (!btn) { return; }
        B.picScope = btn.dataset.v || 'take';
        paint();
      });
    });
    body.querySelectorAll('[data-sb-kf-scope]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var btn = e.target.closest('button[data-v]');
        if (!btn) { return; }
        B.kfScope = btn.dataset.v || 'take';
        paint();
      });
    });
    body.querySelectorAll('[data-sb-pic-del]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        hidePicZoom();
        var pid = btn.dataset.sbPicDel;
        if (!pid) { return; }
        var ref = 'u:' + pid;
        var up = (B.ctx.data.uploads || []).filter(function (u) { return u.id === pid; })[0] || {};
        var others = (up.used_by || []).filter(function (id) { return id !== B.ctx.takeId; }).length;
        var asked = typeof window.confirmModal === 'function' ? window.confirmModal({
          title: t('Delete this picture?'), confirmText: t('Delete'), danger: true,
          message: others ? tn(others, 'Another take uses it too: its next video would go without it.', '{n} other takes use it too: their next videos would go without it.')
            : t('It is deleted for good.')
        }) : Promise.resolve(true);
        asked.then(function (yes) {
          if (!yes) { throw null; }
          return B.ctx.api('/api/art/uploads/' + encodeURIComponent(pid) + '?force=true', { method: 'DELETE' });
        }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          if (s.ltx_singer === ref) { s.ltx_singer = ''; }
          if (s.ltx_singer_2 === ref) { s.ltx_singer_2 = ''; }
          toggleAngle(ref, s, false);
          if (s.ltx_section_pics) {
            Object.keys(s.ltx_section_pics).forEach(function (cue) {
              if (s.ltx_section_pics[cue] === ref) { setSectionPicture(cue, ''); }
            });
          }
          changed(false);
          paint();
        }).catch(function (err) {
          if (!err) { return; }      // kept
          B.error = tr(err.message || t('Could not delete the image.'));
          paint();
        });
      });
    });
    var pruneBtn = document.getElementById('sb-prune-unused');
    if (pruneBtn) {
      pruneBtn.addEventListener('click', function () {
        if (B.pruning) { return; }
        B.pruning = true;
        B.error = '';
        paint();
        B.ctx.api('/api/art/uploads/prune', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({})
        }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          var n = Number(r && r.removed) || 0;
          B.infoMsg = n > 0
            ? t('Removed {n} unused video stills.', { n: n })
            : t('No unused video stills to remove.');
        }).catch(function (err) {
          B.error = tr(err.message || t('Could not clean up unused stills.'));
        }).then(function () { B.pruning = false; paint(); });
      });
    }
    var genAnglesBtn = document.getElementById('sb-gen-angles');
    if (genAnglesBtn) {
      genAnglesBtn.addEventListener('click', generateSingerAngles);
    }
    var clearAnglesBtn = document.getElementById('sb-clear-angles');
    if (clearAnglesBtn) {
      clearAnglesBtn.addEventListener('click', function () {
        s.ltx_singer_angles = [];
        s.ltx_singer_photos = [];
        B.infoMsg = '';
        changed(false);
        paint();
      });
    }
    var drawKfsBtn = document.getElementById('sb-draw-kfs');
    if (drawKfsBtn) {
      drawKfsBtn.addEventListener('click', function () {
        var secs = sections();
        var missing = secs.filter(function (c) { return !sectionPictureOf(c.cue); });
        drawKeyframesFor(missing.length > 0 ? missing : secs, false);
      });
    }
    var clearKfsBtn = document.getElementById('sb-clear-kfs');
    if (clearKfsBtn) {
      clearKfsBtn.addEventListener('click', function () {
        sections().forEach(function (c) { setSectionPicture(c.cue, ''); });
        B.kfPickerCue = null;
        B.infoMsg = '';
        changed(false);
        paint();
      });
    }
    body.querySelectorAll('[data-sb-kf-draw]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var c = sections()[Number(btn.dataset.sbKfDraw)];
        if (c) { drawKeyframesFor([c], true); }
      });
    });
    body.querySelectorAll('[data-sb-kf-pick]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        hidePicZoom();
        var c = sections()[Number(btn.dataset.sbKfPick)];
        if (!c) { return; }
        B.kfPickerCue = B.kfPickerCue === c.cue ? null : c.cue;
        paint();
      });
    });
    body.querySelectorAll('[data-sb-kf-clear]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        hidePicZoom();
        var c = sections()[Number(btn.dataset.sbKfClear)];
        if (!c) { return; }
        setSectionPicture(c.cue, '');
        changed(false);
        paint();
      });
    });
    body.querySelectorAll('[data-sb-kf-upload]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        var idx = btn.dataset.sbKfUpload;
        var inp = body.querySelector('[data-sb-kf-file="' + idx + '"]');
        if (inp) { inp.click(); }
      });
    });
    body.querySelectorAll('[data-sb-kf-file]').forEach(function (inp) {
      inp.addEventListener('change', function () {
        var f = inp.files && inp.files[0];
        inp.value = '';
        var c = sections()[Number(inp.dataset.sbKfFile)];
        if (!f || !c) { return; }
        var fd = new FormData();
        fd.append('image', f, f.name || (c.cue + '.png'));
        fd.append('take_id', B.ctx.takeId || '');
        fd.append('kind', 'upload');
        B.ctx.api('/api/art/uploads', { method: 'POST', body: fd }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          setSectionPicture(c.cue, 'u:' + r.id);
          B.kfPickerCue = null;
          changed(false);
          paint();
        }).catch(function (err) {
          B.error = tr(err.message || t('Could not upload the picture.'));
          paint();
        });
      });
    });
    body.querySelectorAll('[data-sb-kf-set]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        hidePicZoom();
        var c = sections()[Number(btn.dataset.sbKfSet)];
        if (!c) { return; }
        setSectionPicture(c.cue, btn.dataset.ref || '');
        B.kfPickerCue = null;
        changed(false);
        paint();
      });
    });
    var clearLooks = document.getElementById('sb-clear-looks');
    if (clearLooks) {
      clearLooks.addEventListener('click', function () {
        b.looks = '';
        B.portraitChanged = false;
        changed();
        paint();
      });
    }
    var genBtn = document.getElementById('sb-pic-gen');
    if (genBtn) {
      genBtn.addEventListener('click', function () {
        B.drawOpen = !B.drawOpen;
        paint();
      });
    }
    var drawPromptEl = document.getElementById('sb-draw-prompt');
    if (drawPromptEl) {
      drawPromptEl.addEventListener('input', function () { B.drawPrompt = drawPromptEl.value; });
    }
    var drawGo = document.getElementById('sb-draw-go');
    if (drawGo) {
      drawGo.addEventListener('click', function () {
        var prText = ((drawPromptEl && drawPromptEl.value) || B.drawPrompt || '').trim();
        if (!prText || anyBusy()) { return; }
        var second = hasTwo() && B.second;
        run('/api/art/uploads/generate', { prompt: prText, take_id: B.ctx.takeId || '', kind: isInst ? 'upload' : 'portrait' }, 'drawing', true,
          function (r, s, b) {
            B.drawOpen = false;
            return isInst ? false : second ? setSecond('u:' + r.id, s) : newSinger('u:' + r.id, s, b);
          }, t('Could not draw the picture.'));
      });
    }
    var drawEnrich = document.getElementById('sb-draw-enrich');
    if (drawEnrich) {
      drawEnrich.addEventListener('click', function () {
        var words = ((drawPromptEl && drawPromptEl.value) || '').trim();
        if (words.length < 2 || anyBusy()) { return; }
        run('/api/art/uploads/enrich', { prompt: words, take_id: B.ctx.takeId || '' }, 'drawing', true,
          function (r) {
            B.drawPrompt = r.prompt;
            if (r.instead) { B.infoMsg = t('The external LLM could not be used, so Gemma wrote this.'); }
            return false;
          }, t('The description could not be written.'));
      });
    }
    body.querySelectorAll('.sb-card-head [data-sb-play-key]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        playSbAt(Number(btn.dataset.at), Number(btn.dataset.end), btn.dataset.sbPlayKey);
      });
    });
    body.querySelectorAll('[data-told]').forEach(function (el) { wireShotPanel(el); });
    var addPic = document.getElementById('sb-pic-add'), picFile = document.getElementById('sb-pic-file');
    if (addPic && picFile) {
      addPic.addEventListener('click', function () { if (!B.uploading) { picFile.click(); } });
      picFile.addEventListener('change', function () {
        var files = Array.prototype.slice.call(picFile.files || []);
        picFile.value = '';
        if (!files.length) { return; }
        var ctx = B.ctx, second = hasTwo() && B.second;
        B.uploading = true;
        B.error = '';
        paint();
        files.reduce(function (before, f) {
          return before.then(function () {
            var fd = new FormData();
            fd.append('image', f, f.name || 'singer.png');
            fd.append('take_id', ctx.takeId || '');
            fd.append('kind', isInst ? 'upload' : 'portrait');
            return ctx.api('/api/art/uploads', { method: 'POST', body: fd });
          }).then(function (r) {
            if (B.ctx.takeId !== ctx.takeId) { return; }
            B.ctx.data.uploads = r.items || [];
            if (isInst) { return; }
            if (second) { changed(setSecond('u:' + r.id, settings())); return; }
            // those added one after another are of the one singer: the first of them stays the main picture
            var ref = 'u:' + r.id, s = settings(), more = B.added && B.added.takeId === ctx.takeId && B.added.refs.indexOf(s.ltx_singer) >= 0;
            if (more) { toggleAngle(ref, s, true); changed(false); } else {
              s.ltx_singer_angles = [];
              s.ltx_singer_photos = [];
              changed(newSinger(ref, s, B.board));
              B.added = { takeId: ctx.takeId, refs: [] };
            }
            B.added.refs.push(ref);
          });
        }, Promise.resolve()).catch(function (err) {
          B.error = tr(err.message || t('Could not upload the picture.'));
        }).then(function () { B.uploading = false; paint(); });
      });
    }
    [['sb-looks', 'looks'], ['sb-place', 'place'], ['sb-people', 'people']].forEach(function (pair) {
      var el = document.getElementById(pair[0]);
      if (el) { el.addEventListener('input', function () { b[pair[1]] = el.value; if (pair[1] === 'looks') { B.portraitChanged = false; b.looksFor = s.ltx_singer || ''; } if (pair[1] === 'place') { B.placeEdited = Boolean(el.value.trim()); } changed(); }); }
    });
    body.querySelectorAll('[data-sb-thing]').forEach(function (btn) {
      btn.addEventListener('click', function () { b.things.splice(Number(btn.dataset.sbThing), 1); changed(); paint(); });
    });
    var add = document.getElementById('sb-thing-new');
    if (add) {
      add.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter') { return; }
        e.preventDefault();
        var v = add.value.trim();
        if (v && b.things.length < 8 && b.things.indexOf(v) < 0) { b.things.push(v); changed(); paint(); }
        var again = document.getElementById('sb-thing-new');
        if (again) { again.focus(); }
      });
    }
    function sec(i) {
      var cue = sections()[i].cue;
      if (!b.sections[cue]) { b.sections[cue] = { text: '', camera: 'auto', new: false }; }
      return b.sections[cue];
    }
    body.querySelectorAll('[data-sb-cam]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var btn = e.target.closest('button[data-v]');
        if (!btn) { return; }
        sec(Number(group.dataset.sbCam)).camera = btn.dataset.v;
        group.querySelectorAll('button[data-v]').forEach(function (x) { x.classList.toggle('on', x === btn); });
        changed();
      });
    });
    body.querySelectorAll('[data-sb-text]').forEach(function (box) {
      box.addEventListener('input', function () { sec(Number(box.dataset.sbText)).text = box.value; changed(); });
    });
    body.querySelectorAll('[data-sb-new]').forEach(function (box) {
      box.addEventListener('change', function () { sec(Number(box.dataset.sbNew)).new = box.checked; changed(); });
    });
    body.querySelectorAll('.sb-bar').forEach(function (bar) {
      bar.addEventListener('click', function (e) {
        var shot = e.target.closest('[data-shot]');
        if (!shot) { return; }
        var i = Number(shot.dataset.shot);
        B.selected = B.selected === i ? null : i;
        paintBars();
      });
    });
    var jobLine = document.getElementById('sb-job-line');
    if (jobLine) {
      jobLine.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-sb-stop]');
        if (!btn || !B.job) { return; }
        btn.disabled = true;
        B.ctx.stopTask(B.job.id).catch(function () { /* it had finished */ });
      });
    }
    var lostLine = document.getElementById('sb-lost');
    if (lostLine) {
      lostLine.addEventListener('click', function (e) {
        if (!e.target.closest('[data-sb-lost]')) { return; }
        ((B.plan && B.plan.lost_edits) || []).forEach(function (x) { delete (s.ltx_overrides || {})[x.key]; });
        B.ctx.save();
        askPlan();
      });
    }
    var fill = document.getElementById('sb-fill');
    if (fill) { fill.addEventListener('click', fillIn); }
    var dirCutsBtn = document.getElementById('sb-direct-cuts');
    if (dirCutsBtn) { dirCutsBtn.addEventListener('click', directCuts); }
    var shufCutsBtn = document.getElementById('sb-shuffle-cuts');
    if (shufCutsBtn) { shufCutsBtn.addEventListener('click', shuffleCuts); }
    var undo = document.getElementById('sb-undo');
    if (undo) {
      undo.addEventListener('click', function () {
        var u = B.undo;
        B.undo = null;
        if (!u || u.takeId !== B.ctx.takeId) { return; }
        B.board = u.board;
        Object.keys(u.was).forEach(function (k) { if (u.was[k] === undefined) { delete s[k]; } else { s[k] = u.was[k]; } });
        s.ltx_board = B.board;
        B.infoMsg = '';
        B.ctx.save();
        askPlan();
        paint();
      });
    }
    var text = document.getElementById('sb-text');
    if (text) {
      text.addEventListener('input', function () {
        s.ltx_prompt = text.value;
        if (!s.ltx_hand) {
          s.ltx_hand = true;
          var helpers = body.querySelector('.sb-helpers');
          if (helpers) { helpers.classList.add('sb-dim'); }
          var details = text.closest('details');
          if (details && !details.querySelector('.sb-hand')) {
            var note = document.createElement('p');
            note.className = 'art-hint sb-hand';
            note.innerHTML = esc(t('Edited by hand: the choices no longer change it.')) + ' <button type="button" class="link" id="sb-back">' +
              esc(t('Back to the choices')) + '</button>';
            details.insertBefore(note, text);
            note.querySelector('button').addEventListener('click', backToChoices);
          }
        }
        B.ctx.save();
        askPlan();
      });
    }
    var back = document.getElementById('sb-back');
    if (back) { back.addEventListener('click', backToChoices); }
  }

  function backToChoices() {
    var s = settings();
    s.ltx_hand = false;
    s.ltx_prompt = textOf(B.board);
    B.ctx.save();
    askPlan();
    paint();
  }

  // What Undo goes back to
  var KEPT = ['ltx_director_cuts', 'ltx_rhythm_seed', 'ltx_cutaways', 'ltx_pacing', 'ltx_transition', 'ltx_prompt', 'ltx_hand'];

  function remember() {
    var s = settings(), was = {};
    KEPT.forEach(function (k) { was[k] = s[k] === undefined ? undefined : JSON.parse(JSON.stringify(s[k])); });
    B.undo = { takeId: B.ctx.takeId, board: JSON.parse(JSON.stringify(B.board)), was: was };
  }

  function shuffleCuts() {
    var s = settings();
    remember();
    var next = Math.floor(Math.random() * 1000000000) + 1;
    if (next === Number(s.ltx_rhythm_seed || 0)) { next += 1; }
    s.ltx_rhythm_seed = next;
    s.ltx_director_cuts = {};
    B.error = '';
    B.infoMsg = t('New cuts. Click any shot to change it.');
    B.ctx.save();
    askPlan();
    paint();
  }

  function directCuts() {
    if (anyBusy()) { return; }
    remember();
    run(base() + '/direct-cuts', { settings: settings() }, 'cutsBusy', true, function (r, s) {
      s.ltx_director_cuts = r.director_cuts || {};
      B.infoMsg = tn(r.count || 0, '{n} sung line given its shot. Click any shot to change it.', '{n} sung lines given their shots. Click any shot to change it.');
      return false;
    }, t('The cuts could not be chosen.'));
  }

  // The LLM writes each section's line from the choices; the place and the singer too where they are empty.  What was
  // there can be had back (Undo).
  function fillIn() {
    if (anyBusy()) { return; }
    var s = settings(), placeEdited = B.placeEdited, portraitChanged = B.portraitChanged, inst = isInstrumental();
    remember();
    var sendBoard = JSON.parse(JSON.stringify(B.board));
    if (!placeEdited || /^line\s+\d+\s*:/i.test((sendBoard.place || '').trim())) { sendBoard.place = ''; }
    run(base() + '/storyline', { text: textOf(B.board), singer: inst ? '' : (s.ltx_singer || ''), board: sendBoard, settings: s }, 'busy', true,
      function (r, s, b) {
        var f = r.fill || {}, singer = s.ltx_singer || '';
        if (f.place && (!b.place.trim() || /^line\s+\d+\s*:/i.test(b.place.trim()) || !placeEdited)) {
          b.place = f.place.replace(/^line\s+\d+\s*:\s*/i, '');
        }
        var staleLooks = Boolean(singer && (!b.looksFor || b.looksFor !== singer));
        if (!inst && (!b.looks.trim() || portraitChanged || staleLooks) && f.singer) {
          b.looks = f.singer;
          b.looksFor = singer;
        }
        B.portraitChanged = false;
        b.people = f.people || '';
        Object.keys(f.sections || {}).forEach(function (cue) {
          var sec = b.sections[cue] || (b.sections[cue] = { text: '', camera: 'auto', new: false });
          sec.text = f.sections[cue];
        });
        if (r.director_cuts && Object.keys(r.director_cuts).length) { s.ltx_director_cuts = r.director_cuts; }
        if (typeof r.on_stage === 'string') { s.ltx_on_stage = r.on_stage; }
        if (typeof r.film === 'string') { s.ltx_film = r.film; }
        s.ltx_told_two = Boolean(s.ltx_singer_2);
        B.infoMsg = t('The story is written. Change any of it below.');
        s.ltx_hand = false;
        return true;
      }, t('The story could not be written.'));
  }

  function generateSingerAngles() {
    if (anyBusy()) { return; }
    var s = settings(), b = B.board || {}, singer = s.ltx_singer || '';
    run(base() + '/singer-angles', { singer: singer, place: b.place || '', looks: b.looks || '', format: activeFormat() }, 'anglesBusy', true,
      function (r, s) {
        if ((s.ltx_singer || '') !== singer) {
          B.infoMsg = t('The angles are of the singer picked before: they are with your pictures.');
          return false;
        }
        s.ltx_singer_angles = (r.angles || []).slice(0, maxPhotos() + 3);
        s.ltx_angles_for = r.angles_for || '';
        B.infoMsg = t('Drew {n} more angles of the singer.', { n: s.ltx_singer_angles.length - s.ltx_singer_angles.filter(function (a) { return (s.ltx_singer_photos || []).indexOf(a) >= 0; }).length });
        return false;
      }, t('Could not generate singer angles.'));
  }

  function drawKeyframesFor(secList, single) {
    if (!secList || !secList.length || anyBusy()) { return; }
    var s = settings(), b = B.board || {}, isInst = isInstrumental();
    function pin(r, s, b) {
      Object.keys(r.section_pics || {}).forEach(function (cue) { setSectionPicture(cue, r.section_pics[cue], s, b); });
      return false;
    }
    run(base() + '/keyframes', {
      sections: secList.map(function (c) {
        var sec = (b.sections && b.sections[c.cue]) || {};
        return { cue: c.cue, text: sec.text || '', words: c.words || '' };
      }),
      place: b.place || '', looks: isInst ? '' : (b.looks || ''), singer: isInst ? '' : (s.ltx_singer || ''),
      who: isInst && b.who === 'singer' ? 'place' : (b.who || 'place'), format: activeFormat()
    }, single ? 'kfCueBusy' : 'kfBusy', single ? secList[0].cue : true, function (r, s, b) {
      pin(r, s, b);
      var n = Object.keys(r.section_pics || {}).length;
      B.infoMsg = tn(n, 'Drew {n} scene picture.', 'Drew {n} scene pictures.');
      return false;
    }, t('Could not draw the scene pictures.'), pin);
  }

  /* ------------------------------------------------------------ hover zoom */

  function ensurePicZoom() {
    var z = document.getElementById('sb-pic-zoom');
    if (z) { return z; }
    z = document.createElement('div');
    z.id = 'sb-pic-zoom';
    z.className = 'sb-pic-zoom';
    z.setAttribute('aria-hidden', 'true');
    z.innerHTML = '<div class="sb-pic-zoom-frame"><img alt=""></div><div class="sb-pic-zoom-cap"></div>';
    document.body.appendChild(z);
    return z;
  }

  function showPicZoom(btn) {
    if (!btn) { return; }
    var thumbImg = btn.querySelector('img');
    var full = btn.dataset.sbFull || (thumbImg && thumbImg.src) || '';
    if (!full) { return; }
    var z = ensurePicZoom();
    var frame = z.querySelector('.sb-pic-zoom-frame');
    var img = z.querySelector('img');
    var cap = z.querySelector('.sb-pic-zoom-cap');
    var thumbSrc = (thumbImg && thumbImg.currentSrc) || (thumbImg && thumbImg.src) || full;
    frame.style.backgroundImage = 'url("' + thumbSrc.replace(/"/g, '%22') + '")';
    if (img.getAttribute('src') !== full) { img.src = full; }
    var label = btn.dataset.sbLabel || '';
    cap.textContent = label;
    cap.classList.toggle('hidden', !label);

    var r = btn.getBoundingClientRect();
    var boxW = 268;
    var boxH = label ? 296 : 268;
    var pad = 12;
    var vw = window.innerWidth || 1280;
    var vh = window.innerHeight || 800;

    // Prefer placing right beside the thumbnail so the thumbnail itself stays clickable and unobstructed
    var left = r.right + pad;
    if (left + boxW > vw - pad) {
      left = r.left - boxW - pad;
    }
    if (left < pad) {
      left = Math.max(pad, Math.min(vw - boxW - pad, r.left + r.width / 2 - boxW / 2));
    }
    var top = r.top + r.height / 2 - boxH / 2;
    top = Math.max(pad, Math.min(vh - boxH - pad, top));

    z.style.left = Math.round(left) + 'px';
    z.style.top = Math.round(top) + 'px';
    z.classList.add('is-open');
  }

  function hidePicZoom() {
    var z = document.getElementById('sb-pic-zoom');
    if (z) { z.classList.remove('is-open'); }
  }

  /* ------------------------------------------------------------ the window */

  function shell() {
    var modal = document.getElementById('storyboard-modal');
    if (modal) { return modal; }
    modal = document.createElement('div');
    modal.id = 'storyboard-modal';
    modal.className = 'modal storyboard-modal hidden';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.setAttribute('aria-label', t('Storyboard'));
    modal.innerHTML = '<div class="modal-box storyboard-shell">' +
      '<div class="modal-head"><strong>' + esc(t('Storyboard')) + '</strong>' +
        '<span class="art-hint sb-head-hint">' + esc(t('Choose as little or as much as you like.')) + '</span>' +
        '<button type="button" class="ghost" id="sb-cancel" title="' + esc(t('Leave the storyboard as it was')) + '">' + esc(t('Cancel')) + '</button>' +
        '<button type="button" class="primary" id="sb-use">' + esc(t('Use this')) + '</button></div>' +
      '<div class="sb-body"></div></div>';
    document.body.appendChild(modal);
    // What the GPU is doing, as the page's top bar shows it (the window covers that bar).
    var pill = typeof window.windowJobPill === 'function' ? window.windowJobPill('sb-job') : null;
    if (pill) { modal.querySelector('.modal-head').insertBefore(pill, modal.querySelector('.sb-head-hint')); }
    var engine = typeof window.windowEnginePill === 'function' ? window.windowEnginePill('sb-engine') : null;
    if (engine) { modal.querySelector('.modal-head').insertBefore(engine, modal.querySelector('#sb-cancel')); }
    modal.addEventListener('mousedown', function (e) { if (e.target === modal) { leave(); } });
    modal.querySelector('#sb-cancel').addEventListener('click', leave);
    modal.querySelector('#sb-use').addEventListener('click', close);
    // What there was before the first thing done here: opening it can fill in a first storyboard by itself
    ['pointerdown', 'keydown'].forEach(function (what) {
      modal.addEventListener(what, function () {
        if (B.touched == null && B.ctx && B.plan) { B.touched = JSON.stringify(settings()); }
      }, true);
    });
    modal.querySelector('.sb-body').addEventListener('scroll', hidePicZoom, { passive: true });
    return modal;
  }

  function open(ctx) {
    if (!B.ctx || B.ctx.takeId !== ctx.takeId) {      // another take's jobs go on, but are not this one's
      B.busy = B.drawing = B.anglesBusy = B.kfBusy = B.cutsBusy = false;
      B.kfCueBusy = B.job = null;
      B.drawOpen = false;
      B.drawPrompt = '';
    }
    B.ctx = ctx;
    B.plan = null;
    B.selected = null;
    B.portraitChanged = false;
    B.placeEdited = false;
    B.error = '';
    B.infoMsg = '';
    B.kfPickerCue = null;
    B.picScope = 'take';
    B.kfScope = 'take';
    B.two = B.second = false;
    B.undo = null;
    var s = settings();
    B.before = JSON.stringify(s);
    B.touched = null;
    B.board = s.ltx_board && Object.keys(s.ltx_board).length ? JSON.parse(JSON.stringify(s.ltx_board)) : null;
    if (B.board) {
      var fresh = freshBoard();
      Object.keys(fresh).forEach(function (k) { if (B.board[k] == null) { B.board[k] = fresh[k]; } });
      syncSectionPics();
    }
    shell().classList.remove('hidden');
    if (window.WindowManager) {
      window.WindowManager.minimize('storyboard-modal', false);
      window.WindowManager.bringToFront('storyboard-modal');
    }
    paint();
    askPlan();
  }

  function close() {
    hidePicZoom();
    stopSbAudio();
    var modal = document.getElementById('storyboard-modal');
    if (modal) { modal.classList.add('hidden'); }
    if (B.planTimer) { clearTimeout(B.planTimer); B.planTimer = null; }
    if (B.ctx && B.ctx.closed) { B.ctx.closed(); }
  }

  // Cancel, Esc and the window's x: everything goes back to how it was, asked first where something was changed
  function leave() {
    var changed = B.touched != null && B.touched !== JSON.stringify(settings());
    var ctx = B.ctx, before = B.before;
    (!changed || typeof window.confirmModal !== 'function' ? Promise.resolve(true) : window.confirmModal({
      title: t('Discard your changes?'), message: t('The storyboard goes back to how it was when you opened it.'),
      confirmText: t('Discard'), cancelText: t('Keep editing'), danger: true
    })).then(function (yes) {
      if (!yes || B.ctx !== ctx || !isOpen()) { return; }
      if (B.job && ctx.stopTask) { ctx.stopTask(B.job.id).catch(function () { /* it had finished */ }); }
      ctx.restore(JSON.parse(before));
      close();
    });
  }

  // Esc: a text box lets go of the focus first, so typing then Esc doesn't close the window.
  function escape(event) {
    var modal = document.getElementById('storyboard-modal');
    var el = document.activeElement;
    if (modal && el && modal.contains(el) && (el.tagName === 'TEXTAREA' || (el.tagName === 'INPUT' && el.type === 'text'))) {
      if (event) { event.preventDefault(); }
      el.blur();
      return;
    }
    leave();
  }

  window.Storyboard = { open: open, close: close, isOpen: isOpen, escape: escape };
})();
