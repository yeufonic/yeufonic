/* The Storyboard window (#86), opened from the Animate tab when the video model makes the video: a few choices about
   the singer and the story, a card for each section of the song, and the text they write (ltx_prompt), which the
   video is made from.  The choices are kept in the settings (ltx_board) and write the text afresh as they change;
   once the text is edited by hand (ltx_hand) they step aside until asked back.  Each section's bar shows the shots
   the video would be made in, and what the video model is told for each, from the app (POST .../animation/plan). */
(function () {
  'use strict';
  var t = (window._I18N && window._I18N.t) || function (s, vars) {
    return String(s).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] != null ? vars[k] : m; });
  };
  var tr = (window._I18N && window._I18N.tr) || function (s) { return s; };
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var PERFS = [['still', 'Still'], ['sway', 'Sway'], ['move', 'Move'], ['dance', 'Dance']];
  var EXPRS = [['neutral', 'Neutral'], ['heartfelt', 'Heartfelt'], ['tender', 'Tender'], ['wistful', 'Wistful'],
    ['joyful', 'Joyful'], ['playful', 'Playful'], ['fierce', 'Fierce'], ['brooding', 'Brooding']];
  var FRAMES = [['close', 'Close'], ['waist', 'Waist up'], ['mixed', 'Mixed']];
  var MOODS = [['dreamy', 'Dreamy'], ['euphoric', 'Euphoric'], ['peaceful', 'Peaceful'], ['romantic', 'Romantic'],
    ['melancholy', 'Melancholy'], ['mysterious', 'Mysterious'], ['tense', 'Tense'], ['epic', 'Epic']];
  var LIGHTS = [['', 'As pictured'], ['golden', 'Golden hour'], ['day', 'Daylight'], ['dawn', 'Dawn'], ['dusk', 'Dusk'],
    ['night', 'Night'], ['neon', 'Neon']];
  var WEATHER = [['clear', 'Clear'], ['breeze', 'Breeze'], ['mist', 'Mist'], ['rain', 'Rain'], ['snow', 'Snow'], ['storm', 'Storm']];
  var WHO = [['place', 'The place only'], ['singer', 'The singer too'], ['people', 'Other people']];
  var WHO_INST = [['place', 'The place only'], ['people', 'Background figures']];
  var CUTS = [['none', 'None'], ['some', 'Some'], ['many', 'Many']];
  var PACINGS = [['quick', 'Quick cuts'], ['balanced', 'Balanced'], ['long', 'Long takes']];
  var TRANS = [['cut', 'Cut'], ['fade', 'Dissolve'], ['fadeblack', 'Fade black'], ['fadewhite', 'Flash'], ['smoothleft', 'Wipe'], ['hblur', 'Blur']];
  var SHOT_CAMS = [['auto', 'Auto'], ['singer', 'Singer'], ['story', 'Story'], ['away', 'Cutaway']];
  var CAMS = [['auto', 'Auto'], ['in', 'Push in'], ['out', 'Pull back'], ['pan', 'Pan'], ['orbit', 'Orbit'],
    ['crane', 'Crane up'], ['drone', 'Drone'], ['hand', 'Handheld'], ['still', 'Still']];
  var PRESETS = [
    { id: 'perf', name: 'Performance', perf: 'move', expr: 'heartfelt', frame: 'waist', who: 'singer', cut: 'some', pacing: 'balanced', trans: 'cut' },
    { id: 'story', name: 'Story + Cutaways', perf: 'sway', expr: 'heartfelt', frame: 'waist', who: 'singer', cut: 'many', pacing: 'balanced', trans: 'fade' },
    { id: 'scenic', name: 'Scenic Visualizer', perf: 'still', expr: 'tender', frame: 'waist', who: 'place', cut: 'many', pacing: 'long', trans: 'fade' },
    { id: 'intimate', name: 'Intimate Acoustic', perf: 'still', expr: 'tender', frame: 'mixed', who: 'singer', cut: 'some', pacing: 'long', trans: 'fadeblack' }
  ];
  var INST_PRESETS = [
    { id: 'journey', name: 'Scenic Journey', who: 'place', pacing: 'balanced', trans: 'fade' },
    { id: 'dynamic', name: 'Dynamic Cuts', who: 'people', pacing: 'quick', trans: 'cut' },
    { id: 'slow', name: 'Slow & Atmospheric', who: 'place', pacing: 'long', trans: 'fadeblack' }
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
            picScope: 'take', kfScope: 'take', pruning: false };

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

  function fmtEta(est, scenes) {
    if (!est || !est.parts) { return ''; }
    var lo = Math.max(1, Math.round(est.seconds_low / 60)), hi = Math.max(lo, Math.round(est.seconds_high / 60));
    var dur = est.seconds_high < 120
      ? (Math.round(est.seconds_low / 10) * 10 + '–' + Math.round(est.seconds_high / 10) * 10 + ' s')
      : (lo === hi ? ('~' + lo + ' min') : (lo + '–' + hi + ' min'));
    if (scenes && scenes < est.parts) {
      return t('{scenes} scenes ({n} clips) · est. {time}', { scenes: scenes, n: est.parts, time: dur });
    }
    return t('{n} shots · est. {time}', { n: est.parts, time: dur });
  }

  function settings() { return B.ctx.settings(); }
  function base() { return '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/animation'; }
  function activeFormat() { return (B.ctx && typeof B.ctx.format === 'function' && B.ctx.format()) || 'square'; }
  function isInstrumental() {
    var d = B.ctx && B.ctx.data;
    if (d && d.is_instrumental) { return true; }
    var secs = sections();
    return secs.length > 0 && !secs.some(function (c) { return c.sung; });
  }
  function isOpen() { var m = document.getElementById('storyboard-modal'); return Boolean(m && !m.classList.contains('hidden')); }
  function list(a) { return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; }
  function label(opts, v) { var o = opts.filter(function (x) { return x[0] === v; })[0]; return o ? o[1] : v; }
  function clock(sec) {
    var n = Math.max(0, Math.round(Number(sec) || 0));
    return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
  }
  function fuller(cue) { return /chorus|bridge|hook|drop/i.test(cue); }

  /* ------------------------------------------------------------ the choices and the text */

  function freshBoard() {
    return { perf: 'move', expr: 'heartfelt', frame: 'mixed', who: 'place', looks: '', place: '', mood: [], light: '',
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
      bits.push('The mood is ' + list(b.mood.map(function (m) { return label(MOODS, m).toLowerCase(); })) + '.');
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

  function textOf(b) {
    var out = [];
    var isInst = isInstrumental();
    var scene = sceneLine(b);
    if (scene) { out.push(scene); }
    if (!isInst && (b.looks || '').trim()) { out.push('Singer: ' + b.looks.trim().replace(/\.$/, '') + '.'); }
    if (!isInst) { out.push('Performance: ' + b.perf + ', ' + b.expr + ', ' + FRAME_TEXT[b.frame] + '.'); }
    out.push('Story shots: ' + WHO_TEXT[b.who] + '.');
    sections().forEach(function (c) {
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

  function setSectionPicture(cue, ref) {
    var s = settings(), b = B.board;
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
          var first = !B.plan;
          B.plan = plan;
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
      var edited = Boolean(p.custom_prompt || (p.custom_camera && p.custom_camera !== 'auto') || typeof p.custom_hold === 'boolean');
      var cont = Boolean(!p.new && pos > 0);
      var nextCont = Boolean(pos + 1 < parts.length && !parts[pos + 1].p.new);
      var what = { singer: t('The singer'), away: t('A cutaway'), story: t('A story shot') }[p.camera] || '';
      var tip = clock(p.at) + '–' + clock(p.until) + ' · ' + what + (cont ? ' · ' + t('continues scene') : '') + (edited ? ' (' + t('edited') + ')' : '');
      return '<button type="button" class="sb-shot ' + esc(p.camera) + (sel ? ' sel' : '') + (edited ? ' edited' : '') +
        (cont ? ' cont' : '') + (nextCont ? ' has-cont' : '') + '" data-shot="' + x.i + '" style="flex: ' +
        ((p.until - p.at) / len).toFixed(4) + '" title="' + esc(tip) + '"></button>';
    }).join('');
  }

  function shotHtml(c) {
    var x = partsIn(c).filter(function (y) { return y.i === B.selected; })[0];
    if (!x) { return ''; }
    var p = x.p, s = settings(), ov = (s.ltx_overrides && s.ltx_overrides[String(x.i)]) || {};
    var curCam = ov.camera || 'auto';
    var hasOv = Boolean((curCam && curCam !== 'auto') || (ov.prompt && ov.prompt.trim()) || typeof ov.hold === 'boolean');
    var what = { singer: t('The singer'), away: t('A cutaway'), story: t('A story shot') }[p.camera] || '';
    var extrasTag = '';
    if (p.camera === 'singer' && (s.ltx_singer_angles || []).length > 0) {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Angle {n}', { n: (p.singer_angle_idx || 0) + 1 })) + '</span>';
    } else if (p.camera !== 'singer' && p.picture && p.picture !== 'cover' && p.picture !== 'none') {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Keyframe')) + '</span>';
    }
    if (!p.new) {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t('Continues scene')) + '</span>';
    }
    if (p.director_cut && (!ov.camera || ov.camera === 'auto')) {
      extrasTag += ' <span class="anim-shot-tag">' + esc(t("Director's cut")) + '</span>';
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
          return '<button type="button" class="anim-chip' + (curCam === o[0] ? ' on' : '') + '" data-v="' + o[0] + '">' + esc(t(o[1])) + '</button>';
        }).join('') +
      '</div>' +
      (canToggleHold
        ? '<label class="sb-new sb-shot-hold"><input type="checkbox" data-sb-shot-hold="' + x.i + '"' + (!p.new ? ' checked' : '') + '> ' +
          esc(t('Hold previous scene (no cut)')) + '</label>'
        : '') +
      '</div>' +
      '<textarea class="sb-shot-edit" rows="2" maxlength="1200" data-sb-shot-prompt="' + x.i + '">' + esc(p.prompt) + '</textarea>' +
    '</div>';
  }

  function paintBars() {
    var meta = document.getElementById('sb-plan-meta');
    if (meta && B.plan) {
      meta.innerHTML = esc(fmtEta(B.plan.estimate, B.plan.scenes)) +
        (B.plan.beat_locked ? ' <span class="anim-shot-tag">' + esc(t('Beat-locked')) + '</span>' : '');
    }
    sections().forEach(function (c, i) {
      var bar = document.querySelector('#storyboard-modal [data-bar="' + i + '"]');
      if (bar) { bar.innerHTML = barHtml(c); }
      var told = document.querySelector('#storyboard-modal [data-told="' + i + '"]');
      if (told) { told.innerHTML = shotHtml(c); wireShotPanel(told); }
    });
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
        var idx = String(group.dataset.sbShotCam), s = settings();
        s.ltx_overrides = s.ltx_overrides || {};
        var cur = s.ltx_overrides[idx] || { camera: 'auto', prompt: '' };
        cur.camera = btn.dataset.v;
        if (cur.camera === 'auto' && !cur.prompt && typeof cur.hold !== 'boolean') { delete s.ltx_overrides[idx]; } else { s.ltx_overrides[idx] = cur; }
        B.ctx.save();
        askPlan();
      });
    });
    container.querySelectorAll('[data-sb-shot-hold]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        var idx = String(cb.dataset.sbShotHold), s = settings();
        s.ltx_overrides = s.ltx_overrides || {};
        var cur = s.ltx_overrides[idx] || { camera: 'auto', prompt: '' };
        cur.hold = Boolean(cb.checked);
        s.ltx_overrides[idx] = cur;
        B.ctx.save();
        askPlan();
      });
    });
    container.querySelectorAll('[data-sb-shot-prompt]').forEach(function (ta) {
      ta.addEventListener('input', function () {
        var idx = String(ta.dataset.sbShotPrompt), s = settings();
        s.ltx_overrides = s.ltx_overrides || {};
        var cur = s.ltx_overrides[idx] || { camera: 'auto', prompt: '' };
        cur.prompt = ta.value.trim();
        if (cur.camera === 'auto' && !cur.prompt && typeof cur.hold !== 'boolean') { delete s.ltx_overrides[idx]; } else { s.ltx_overrides[idx] = cur; }
        B.ctx.save();
      });
    });
    container.querySelectorAll('[data-sb-shot-reset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var s = settings();
        if (s.ltx_overrides) { delete s.ltx_overrides[String(btn.dataset.sbShotReset)]; }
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
      return '<button type="button" class="anim-chip' + (on ? ' on' : '') + '" data-v="' + esc(o[0]) + '">' + esc(t(o[1])) + '</button>';
    }).join('') + '</div>';
  }

  function pick(name, html) {
    return '<div class="sb-pick"><label>' + esc(t(name)) + '</label>' + html + '</div>';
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
    var keepSpecs = [s.ltx_singer || ''].concat(angles);
    var picScope = isInst ? (B.picScope === 'all' ? 'all' : 'take') : (B.picScope || 'take');
    var items = galleryItems(keepSpecs, { scope: picScope, mode: isInst ? 'world' : 'singer' });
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
      var isPrimary = (s.ltx_singer || '') === it.spec;
      var angIdx = angles.indexOf(it.spec);
      var badge = '';
      if (isPrimary) {
        badge = '<span class="sb-angle-badge primary" title="' + esc(t('Primary singer portrait (Angle 1)')) + '">1</span>';
      } else if (angIdx >= 0) {
        badge = '<button type="button" class="sb-angle-badge companion" data-sb-angle-toggle="' + esc(it.spec) +
          '" title="' + esc(t('Companion angle {n} (click to remove)', { n: angIdx + 2 })) + '">' + (angIdx + 2) + '</button>';
      } else if (angles.length < 4) {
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
      '<input type="file" id="sb-pic-file" accept="image/*" class="hidden">';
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
      : (b.looks
        ? ('Head-and-shoulders studio portrait of ' + b.looks + ', shoulders and upper torso visible, plain unbranded attire with no text or logos, soft cinematic lighting, realistic film photography, looking at camera')
        : 'Head-and-shoulders studio portrait of a vocalist, shoulders and upper torso visible, plain unbranded attire with no text or logos, soft cinematic lighting, realistic film photography, looking at camera');
    var drawBox = B.drawOpen ? ('<div class="sb-draw-box">' +
      '<textarea rows="2" class="sb-line" id="sb-draw-prompt" maxlength="1000">' + esc(B.drawPrompt || defaultDrawPrompt) + '</textarea>' +
      '<button type="button" class="primary small" id="sb-draw-go"' + (B.drawing ? ' disabled' : '') + '>' +
        esc(B.drawing ? t('Drawing…') : (isInst ? t('Draw image') : t('Draw portrait'))) + '</button>' +
    '</div>') : '';
    var things = '<div class="anim-chips sb-things">' + (b.things || []).map(function (x, i) {
      return '<button type="button" class="anim-chip on" data-sb-thing="' + i + '" title="' + esc(t('Remove')) + '">' + esc(x) +
        '<span class="sb-x" aria-hidden="true">×</span></button>';
    }).join('') + '<input type="text" class="sb-thing-new" id="sb-thing-new" maxlength="40" placeholder="' + esc(t('Add…')) + '"></div>';

    var activePresets = isInst ? INST_PRESETS : PRESETS;
    var presetBar = '<div class="sb-presets"><label>' + esc(t('Quick presets')) + '</label><div class="anim-chips">' +
      activePresets.map(function (pr) {
        return '<button type="button" class="anim-chip" data-sb-preset="' + esc(pr.id) + '">' + esc(t(pr.name)) + '</button>';
      }).join('') + '</div><span class="sb-plan-meta" id="sb-plan-meta">' + esc(fmtEta(B.plan.estimate, B.plan.scenes)) +
      (B.plan.beat_locked ? ' <span class="anim-shot-tag">' + esc(t('Beat-locked')) + '</span>' : '') + '</span></div>';

    var pruneLink = unusedN > 0
      ? '<button type="button" class="link sb-prune-link" id="sb-prune-unused"' + (B.pruning ? ' disabled' : '') +
          ' title="' + esc(t('Delete auto-generated keyframes and angles that are no longer used by any take')) + '">' +
          esc(B.pruning ? t('Cleaning…') : t('Clean up {n} unused', { n: unusedN })) + '</button>'
      : '';
    var leftCard = isInst
      ? ('<div class="art-group"><div class="art-group-head sb-head-row"><span>' + esc(t('The world')) + '</span>' + scopePills + '</div>' + pics + drawBox +
          (pruneLink ? '<div class="sb-angles-bar">' + pruneLink + '</div>' : '') +
          '<p class="art-hint">' + esc(t('Instrumental track: every section builds a visual chapter anchored to the cover\'s surroundings, palette and lighting (★). Upload or draw extra stills here, or use Draw keyframes below to create distinct world-consistent scenes per section.')) + '</p>' +
        '</div>')
      : ('<div class="art-group"><div class="art-group-head sb-head-row"><span>' + esc(t('The singer')) + '</span>' + scopePills + '</div>' + pics + drawBox +
          (canRefDraw || angles.length > 0 || pruneLink ? '<div class="sb-angles-bar">' +
            (canRefDraw ? '<button type="button" class="ghost small" id="sb-gen-angles"' + (B.anglesBusy || B.kfBusy || B.drawing ? ' disabled' : '') +
              ' title="' + esc(t('Draw matching Medium-close, 3/4 side, and Wide camera setups of this exact singer')) + '">' +
              esc(B.anglesBusy ? t('Generating 3 angles…') : t('Generate 3 angles')) + '</button>' : '') +
            (angles.length > 0 ? '<span class="sb-angle-count">' + esc(t('{n} angles active', { n: angles.length + 1 })) + '</span>' +
              '<button type="button" class="link" id="sb-clear-angles">' + esc(t('Clear extra angles')) + '</button>' : '') +
            pruneLink +
          '</div>' : '') +
          '<p class="art-hint">' + esc(t('Click a photo for the main portrait (1). Use + on up to 4 more photos or click Generate 3 angles so verses, choruses and bridges cut between consistent camera setups of the same singer.')) + '</p>' +
          '<div class="art-field"><label>' + esc(t('Looks')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-looks" maxlength="300" value="' + esc(b.looks) + '" placeholder="' +
            esc(t('Leave blank to follow the portrait, or describe who sings')) + '"></div>' +
          ((B.portraitChanged || ((s.ltx_singer || '') && b.looksFor !== (s.ltx_singer || ''))) && (b.looks || '').trim()
            ? '<p class="art-hint anim-singer-tip">' +
                esc(t('Looks may be from an older portrait: clear it (or click Fill in with Gemma) so it does not fight this singer image.')) +
                ' <button type="button" class="link" id="sb-clear-looks">' + esc(t('Clear Looks')) + '</button></p>'
            : '') +
          pick('Performance', chips('perf', PERFS, b.perf)) +
          pick('Expression', chips('expr', EXPRS, b.expr)) +
          pick('Framing', chips('frame', FRAMES, b.frame)) +
        '</div>');

    var secs = sections();
    var assignedKfCount = secs.filter(function (c) { return Boolean(sectionPictureOf(c.cue)); }).length;
    var missingKfCount = Math.max(0, secs.length - assignedKfCount);
    var kfBtnLabel = B.kfBusy ? t('Drawing keyframes…')
      : (missingKfCount > 0 && assignedKfCount > 0 ? t('Draw missing keyframes ({n})', { n: missingKfCount })
        : (assignedKfCount === secs.length && secs.length > 0 ? t('Redraw keyframes') : t('Draw keyframes')));

    var awayLegend = b.who === 'place'
      ? t('Cutaway: the place, no one in it')
      : b.who === 'people'
        ? t('Cutaway: B-roll in the same world (background figures)')
        : t('Cutaway: B-roll in the same world (details / singer from behind)');

    var html = '<div class="sb-helpers' + (hand ? ' sb-dim' : '') + '">' + presetBar +
      '<div class="sb-cols">' +
        leftCard +
        '<div class="art-group"><div class="art-group-head">' + esc(t('The story')) + '</div>' +
          '<div class="art-field"><label>' + esc(t('World & film look')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-place" maxlength="600" value="' + esc(b.place) + '" placeholder="' +
            esc(t('Shared setting, lighting and film look across all scenes (Gemma fills this in)')) + '"></div>' +
          pick('Mood', chips('mood', MOODS, b.mood, true)) +
          pick('Light', chips('light', LIGHTS, b.light)) +
          pick('Weather', chips('weather', WEATHER, b.weather, true)) +
          pick('Things in it', things) +
          pick('Story shots', chips('who', isInst ? WHO_INST : WHO, isInst && b.who === 'singer' ? 'place' : b.who)) +
          (isInst ? '' : pick('Cutaways', chips('cut', CUTS, s.ltx_cutaways || 'some'))) +
          pick('Pacing', chips('pacing', PACINGS, s.ltx_pacing || 'balanced')) +
          pick('Transitions', chips('trans', TRANS, s.ltx_transition || 'cut')) +
        '</div>' +
      '</div>' +
      '<div class="art-group"><div class="art-group-head">' + esc(t('Storyboard')) + '</div>';
    var showCutTools = !isInst && (s.ltx_cutaways || 'some') !== 'none';
    var anyBusy = B.busy || B.kfBusy || B.anglesBusy || B.cutsBusy;
    if (d.storyline || canRefDraw || showCutTools) {
      html += '<div class="anim-story-row">' +
        (d.storyline ? '<button type="button" class="ghost small" id="sb-fill"' + (anyBusy ? ' disabled' : '') + '>' +
          esc(B.busy ? t('Writing…') : t('Fill in with Gemma')) + '</button>' : '') +
        (showCutTools && d.storyline ? '<button type="button" class="ghost small" id="sb-direct-cuts"' + (anyBusy ? ' disabled' : '') +
          ' title="' + esc(t('Let Gemma pick Singer, Cutaway and continuous 2-line Hold cuts from the lyrics')) + '">' +
          esc(B.cutsBusy ? t('Directing cuts…') : t('Direct cuts')) + '</button>' : '') +
        (showCutTools ? '<button type="button" class="ghost small" id="sb-shuffle-cuts"' + (anyBusy ? ' disabled' : '') +
          ' title="' + esc(t('Roll a fresh organic mix of 1-line and 2-line singer/cutaway runs on the timeline')) + '">' +
          esc(t('Shuffle cuts')) + '</button>' : '') +
        (canRefDraw ? '<button type="button" class="ghost small" id="sb-draw-kfs"' + (anyBusy || B.kfCueBusy ? ' disabled' : '') +
          ' title="' + esc(t('Draw world-consistent keyframe stills for each section anchored to the cover\'s surroundings and palette')) + '">' +
          esc(kfBtnLabel) + '</button>' : '') +
        (assignedKfCount > 0 && !B.kfBusy ? '<button type="button" class="link" id="sb-clear-kfs">' + esc(t('Clear keyframes')) + '</button>' : '') +
        (B.undo && !B.busy && !B.cutsBusy ? '<button type="button" class="link" id="sb-undo">' + esc(t('Undo')) + '</button>' : '') +
        '<span class="art-hint">' + esc(d.storyline === 'gemma'
          ? (isInst
              ? t('Gemma plans each chapter\'s visual arc from the cover and mood. Draw keyframes to anchor each section in the same world.')
              : t('Gemma writes lyric-matched scenes and picks organic 1-2 line holds. Shuffle cuts to re-roll the edit rhythm any time.'))
          : t('The external LLM writes each section\'s line from your choices and lyrics. Draw keyframes to anchor each section in the same world.')) + '</span></div>' +
        (B.infoMsg ? '<p class="art-hint sb-info-msg">' + esc(B.infoMsg) + '</p>' : '') +
        (B.error ? '<p class="art-hint anim-error">' + esc(B.error) + '</p>' : '');
    }
    html += '<div class="sb-legend">' +
        (isInst ? '' : '<span><i class="singer"></i>' + esc(t('Singer')) + '</span><span><i class="away"></i>' + esc(awayLegend) + '</span>') +
        '<span><i class="story"></i>' + esc(t('Story')) + '</span>' +
        '<span class="sb-legend-hint">' + esc(t('Click any shot bar to hear, edit, flip camera, or preview that shot.')) + '</span></div>' +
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
              ? t('What the cutaways show (the place, no one in it). Gemma matches imagery from the lyrics, or describe it yourself.')
              : t('What the B-roll cutaways show in the same world (details, wide views, silhouettes). Gemma matches imagery from the lyrics, or describe it yourself.'))
          : t('What happens in this chapter within the same world. Gemma fills this in, or describe it yourself.');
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
              '<span class="sb-kf-picker-label">' + esc(t('Pick keyframe for {sec}', { sec: c.cue })) + '</span>' +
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
                  ' title="' + esc(kfPic ? t('Section keyframe (click to change)') : t('Using cover automatically (click to pick or draw a keyframe)')) + '">' +
                  (kfPic ? ('<img src="' + esc(kfPic.thumb) + '" alt="" loading="lazy">') : ('<span>' + esc(t('Auto')) + '<small>' + esc(t('cover')) + '</small></span>')) +
                '</button>' +
                (kfPic ? '<button type="button" class="sb-kf-clear-badge" data-sb-kf-clear="' + i + '" title="' + esc(t('Reset to cover')) + '">&times;</button>' : '') +
              '</div>' +
              '<div class="sb-kf-acts">' +
                (canRefDraw ? '<button type="button" class="ghost small sb-kf-btn" data-sb-kf-draw="' + i + '"' +
                  (drawingThis || B.kfBusy || B.anglesBusy ? ' disabled' : '') + ' title="' + esc(t('Draw a narrative keyframe for this section')) + '">' +
                  esc(drawingThis ? '…' : t('Draw')) + '</button>' : '') +
                '<button type="button" class="ghost small sb-kf-btn' + (pickerOpen ? ' on' : '') + '" data-sb-kf-pick="' + i + '">' +
                  esc(pickerOpen ? t('Done') : t('Pick')) + '</button>' +
              '</div>' +
            '</div>' +
            '<div class="sb-card-fields">' +
              '<div class="anim-chips sb-cams" data-sb-cam="' + i + '">' + CAMS.map(function (o) {
                return '<button type="button" class="anim-chip' + ((sec.camera || 'auto') === o[0] ? ' on' : '') + '" data-v="' + o[0] + '">' + esc(t(o[1])) + '</button>';
              }).join('') + '</div>' +
              '<textarea class="sb-card-text" rows="2" maxlength="600" data-sb-text="' + i + '" placeholder="' + esc(ph) + '">' + esc(sec.text) + '</textarea>' +
              '<div class="sb-card-foot">' +
                '<label class="sb-new"><input type="checkbox" data-sb-new="' + i + '"' + (sec.new ? ' checked' : '') + '> ' + esc(t('New scene')) + '</label>' +
                (kfPic ? '<span class="sb-kf-active-note">' + esc(t('Anchored to section keyframe')) + '</span>' : '') +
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

  function wire(body) {
    var s = settings(), b = B.board, isInst = isInstrumental();
    var activePresets = isInst ? INST_PRESETS : PRESETS;
    body.querySelectorAll('[data-sb-preset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var pr = activePresets.filter(function (x) { return x.id === btn.dataset.sbPreset; })[0];
        if (!pr) { return; }
        if (pr.perf) { b.perf = pr.perf; }
        if (pr.expr) { b.expr = pr.expr; }
        if (pr.frame) { b.frame = pr.frame; }
        if (pr.who) { b.who = pr.who; }
        if (pr.cut) { s.ltx_cutaways = pr.cut; s.ltx_director_cuts = {}; }
        if (s.ltx_pacing !== pr.pacing) { s.ltx_director_cuts = {}; }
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
        else if (key === 'pacing') { s.ltx_pacing = v; s.ltx_director_cuts = {}; }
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
        var next = btn.dataset.sbSinger || '';
        var hadLooks = Boolean(next !== (s.ltx_singer || '') && (b.looks || '').trim());
        s.ltx_singer = next;
        if (hadLooks) {
          b.looks = '';
          b.looksFor = next;
          B.portraitChanged = false;
          B.infoMsg = t('Cleared Looks to match the new singer portrait. Leave blank to follow the portrait, or click Fill in with Gemma.');
        }
        if (Array.isArray(s.ltx_singer_angles)) {
          s.ltx_singer_angles = s.ltx_singer_angles.filter(function (a) { return a !== next; });
        }
        changed(hadLooks);
        paint();
      });
      btn.addEventListener('mouseenter', function () { showPicZoom(btn); });
      btn.addEventListener('mouseleave', hidePicZoom);
      btn.addEventListener('focus', function () { showPicZoom(btn); });
      btn.addEventListener('blur', hidePicZoom);
    });
    body.querySelectorAll('[data-sb-world-pic], .sb-kf-thumb.has-pic, .sb-kf-opt').forEach(function (btn) {
      btn.addEventListener('mouseenter', function () { showPicZoom(btn); });
      btn.addEventListener('mouseleave', hidePicZoom);
      btn.addEventListener('focus', function () { showPicZoom(btn); });
      btn.addEventListener('blur', hidePicZoom);
    });
    body.querySelectorAll('[data-sb-angle-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        hidePicZoom();
        var ref = btn.dataset.sbAngleToggle || '';
        var listA = Array.isArray(s.ltx_singer_angles) ? s.ltx_singer_angles.slice() : [];
        var idx = listA.indexOf(ref);
        if (idx >= 0) { listA.splice(idx, 1); }
        else if (listA.length < 4 && ref !== (s.ltx_singer || '')) { listA.push(ref); }
        s.ltx_singer_angles = listA;
        changed(false);
        paint();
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
        B.ctx.api('/api/art/uploads/' + encodeURIComponent(pid), { method: 'DELETE' }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          if (s.ltx_singer === ref) { s.ltx_singer = ''; }
          if (Array.isArray(s.ltx_singer_angles)) {
            s.ltx_singer_angles = s.ltx_singer_angles.filter(function (a) { return a !== ref; });
          }
          if (s.ltx_section_pics) {
            Object.keys(s.ltx_section_pics).forEach(function (cue) {
              if (s.ltx_section_pics[cue] === ref) { setSectionPicture(cue, ''); }
            });
          }
          changed(false);
          paint();
        }).catch(function (err) {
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
        if (!prText || B.drawing) { return; }
        B.drawing = true;
        B.error = '';
        paint();
        B.ctx.api('/api/art/uploads/generate', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt: prText, take_id: B.ctx.takeId || '', kind: isInst ? 'upload' : 'portrait' })
        }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          var clearedLooks = false;
          if (!isInst) {
            var nextRef = 'u:' + r.id;
            if ((b.looks || '').trim()) {
              b.looks = '';
              b.looksFor = nextRef;
              clearedLooks = true;
              B.infoMsg = t('Cleared Looks to match the new singer portrait.');
            }
            s.ltx_singer = nextRef;
            B.portraitChanged = false;
          }
          B.drawOpen = false;
          changed(clearedLooks);
        }).catch(function (err) {
          B.error = tr(err.message || t('Could not draw the picture.'));
        }).then(function () { B.drawing = false; paint(); });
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
        var f = picFile.files && picFile.files[0];
        picFile.value = '';
        if (!f) { return; }
        var fd = new FormData();
        fd.append('image', f, f.name || 'singer.png');
        fd.append('take_id', B.ctx.takeId || '');
        fd.append('kind', isInst ? 'upload' : 'portrait');
        B.uploading = true;
        paint();
        B.ctx.api('/api/art/uploads', { method: 'POST', body: fd }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          var clearedLooks = false;
          if (!isInst) {
            var nextRef = 'u:' + r.id;
            if ((b.looks || '').trim()) {
              b.looks = '';
              b.looksFor = nextRef;
              clearedLooks = true;
              B.infoMsg = t('Cleared Looks to match the new singer portrait.');
            }
            s.ltx_singer = nextRef;
            B.portraitChanged = false;
          }
          changed(clearedLooks);
        }).catch(function (err) {
          window.toast && window.toast(err.message || t('Could not upload the picture.'), 'bad');
        }).then(function () { B.uploading = false; paint(); });
      });
    }
    [['sb-looks', 'looks'], ['sb-place', 'place']].forEach(function (pair) {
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
        B.board = u.board;
        s.ltx_hand = u.hand;
        s.ltx_prompt = u.text;
        s.ltx_board = B.board;
        if ('director_cuts' in u) { s.ltx_director_cuts = u.director_cuts; }
        if ('rhythm_seed' in u) { s.ltx_rhythm_seed = u.rhythm_seed; }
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

  function shuffleCuts() {
    var s = settings();
    B.undo = {
      board: JSON.parse(JSON.stringify(B.board)), hand: Boolean(s.ltx_hand), text: s.ltx_prompt || '',
      director_cuts: JSON.parse(JSON.stringify(s.ltx_director_cuts || {})),
      rhythm_seed: Number(s.ltx_rhythm_seed || 0)
    };
    var next = Math.floor(Math.random() * 1000000000) + 1;
    if (next === Number(s.ltx_rhythm_seed || 0)) { next += 1; }
    s.ltx_rhythm_seed = next;
    s.ltx_director_cuts = {};
    B.error = '';
    B.infoMsg = t('Shuffled edit rhythm. Click any shot bar to inspect or tweak.');
    B.ctx.save();
    askPlan();
    paint();
  }

  function directCuts() {
    if (B.cutsBusy || B.busy || B.kfBusy || B.anglesBusy) { return; }
    var s = settings();
    B.undo = {
      board: JSON.parse(JSON.stringify(B.board)), hand: Boolean(s.ltx_hand), text: s.ltx_prompt || '',
      director_cuts: JSON.parse(JSON.stringify(s.ltx_director_cuts || {})),
      rhythm_seed: Number(s.ltx_rhythm_seed || 0)
    };
    B.cutsBusy = true;
    B.error = '';
    B.infoMsg = '';
    paint();
    B.ctx.api(base() + '/direct-cuts', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ settings: s })
    }).then(function (r) {
      s.ltx_director_cuts = r.director_cuts || {};
      B.infoMsg = r.holds > 0
        ? t("{writer} directed {n} sung cuts ({h} continuous 2-line holds).", { writer: r.writer || 'Gemma', n: r.count || 0, h: r.holds })
        : t("{writer} directed {n} sung cuts from the lyrics.", { writer: r.writer || 'Gemma', n: r.count || 0 });
      B.ctx.save();
      askPlan();
    }).catch(function (err) {
      B.error = tr(err.message || String(err));
      B.undo = null;
    }).then(function () {
      B.cutsBusy = false;
      paint();
    });
  }

  // Gemma (or the external LLM) writes each section's line from the choices; the place and the singer too where
  // they are empty.  What was there can be had back (Undo).
  function fillIn() {
    var s = settings();
    B.undo = {
      board: JSON.parse(JSON.stringify(B.board)), hand: Boolean(s.ltx_hand), text: s.ltx_prompt || '',
      director_cuts: JSON.parse(JSON.stringify(s.ltx_director_cuts || {})),
      rhythm_seed: Number(s.ltx_rhythm_seed || 0)
    };
    B.busy = true;
    B.error = '';
    paint();
    var sendBoard = JSON.parse(JSON.stringify(B.board));
    if (!B.placeEdited || /^line\s+\d+\s*:/i.test((sendBoard.place || '').trim())) {
      sendBoard.place = '';
    }
    B.ctx.api(base() + '/storyline', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: textOf(B.board), singer: isInstrumental() ? '' : (s.ltx_singer || ''), board: sendBoard, settings: s }) })
      .then(function (r) {
        var f = r.fill || {};
        if (f.place && (!B.board.place.trim() || /^line\s+\d+\s*:/i.test(B.board.place.trim()) || !B.placeEdited)) {
          B.board.place = f.place.replace(/^line\s+\d+\s*:\s*/i, '');
        }
        var curSinger = s.ltx_singer || '';
        var staleLooks = Boolean(curSinger && (!B.board.looksFor || B.board.looksFor !== curSinger));
        if (!isInstrumental() && (!B.board.looks.trim() || B.portraitChanged || staleLooks) && f.singer) {
          B.board.looks = f.singer;
          B.board.looksFor = curSinger;
        }
        B.portraitChanged = false;
        Object.keys(f.sections || {}).forEach(function (cue) {
          var sec = B.board.sections[cue] || (B.board.sections[cue] = { text: '', camera: 'auto', new: false });
          sec.text = f.sections[cue];
        });
        if (r.director_cuts && Object.keys(r.director_cuts).length) {
          s.ltx_director_cuts = r.director_cuts;
          var holds = Object.keys(r.director_cuts).filter(function (k) { return r.director_cuts[k].hold; }).length;
          B.infoMsg = holds > 0
            ? t("Storyline and Director's Cut ready ({h} continuous 2-line holds).", { h: holds })
            : t("Storyline and Director's Cut ready.");
        } else {
          B.infoMsg = '';
        }
        s.ltx_hand = false;
        changed();
      })
      .catch(function (err) { B.error = tr(err.message || String(err)); B.undo = null; })
      .then(function () { B.busy = false; paint(); });
  }

  function generateSingerAngles() {
    if (B.anglesBusy || B.kfBusy || B.drawing) { return; }
    var s = settings(), b = B.board || {};
    B.anglesBusy = true;
    B.error = '';
    B.infoMsg = '';
    paint();
    B.ctx.api(base() + '/singer-angles', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        singer: s.ltx_singer || '',
        place: b.place || '',
        looks: b.looks || '',
        format: activeFormat()
      })
    }).then(function (r) {
      if (r.items) { B.ctx.data.uploads = r.items; }
      s.ltx_singer_angles = (r.angles || []).slice(0, 4);
      B.infoMsg = t('Generated {n} matching camera angles with {painter}.', {
        n: s.ltx_singer_angles.length, painter: r.painter || 'FLUX.2 Klein'
      });
      changed(false);
    }).catch(function (err) {
      B.error = tr(err.message || t('Could not generate singer angles.'));
    }).then(function () {
      B.anglesBusy = false;
      paint();
    });
  }

  function drawKeyframesFor(secList, single) {
    if (!secList || !secList.length || B.kfBusy || B.kfCueBusy || B.anglesBusy) { return; }
    var s = settings(), b = B.board || {};
    var isInst = isInstrumental();
    if (single) { B.kfCueBusy = secList[0].cue; } else { B.kfBusy = true; }
    B.error = '';
    B.infoMsg = '';
    paint();
    var payloadSections = secList.map(function (c) {
      var sec = (b.sections && b.sections[c.cue]) || {};
      return { cue: c.cue, text: sec.text || '', words: c.words || '' };
    });
    B.ctx.api(base() + '/keyframes', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        sections: payloadSections,
        place: b.place || '',
        looks: isInst ? '' : (b.looks || ''),
        singer: isInst ? '' : (s.ltx_singer || ''),
        who: isInst && b.who === 'singer' ? 'place' : (b.who || 'place'),
        format: activeFormat()
      })
    }).then(function (r) {
      if (r.items) { B.ctx.data.uploads = r.items; }
      var pics = r.section_pics || {};
      var count = 0;
      Object.keys(pics).forEach(function (cue) {
        if (pics[cue]) {
          setSectionPicture(cue, pics[cue]);
          count += 1;
        }
      });
      if (count > 0) {
        B.infoMsg = count === 1
          ? t('Drew a world-consistent keyframe for {sec} with {painter}.', { sec: secList[0].cue, painter: r.painter || 'FLUX.2 Klein' })
          : t('Drew {n} world-consistent section keyframes with {painter}.', { n: count, painter: r.painter || 'FLUX.2 Klein' });
      }
      changed(false);
    }).catch(function (err) {
      B.error = tr(err.message || t('Could not draw section keyframes.'));
    }).then(function () {
      B.kfBusy = false;
      B.kfCueBusy = null;
      paint();
    });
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
        '<span class="art-hint sb-head-hint">' + esc(t('Choose a little, or a lot: the video is made from the text at the bottom, which your choices write.')) + '</span>' +
        '<button type="button" class="ghost art-close-btn" id="sb-close" title="' + esc(t('Close (Esc)')) + '">' + esc(t('Close')) + '</button></div>' +
      '<div class="sb-body"></div></div>';
    document.body.appendChild(modal);
    // What the GPU is doing, as the page's top bar shows it (the window covers that bar).
    var pill = typeof window.windowJobPill === 'function' ? window.windowJobPill('sb-job') : null;
    if (pill) { modal.querySelector('.modal-head').insertBefore(pill, modal.querySelector('.sb-head-hint')); }
    var engine = typeof window.windowEnginePill === 'function' ? window.windowEnginePill('sb-engine') : null;
    if (engine) { modal.querySelector('.modal-head').insertBefore(engine, modal.querySelector('#sb-close')); }
    modal.addEventListener('mousedown', function (e) { if (e.target === modal) { close(); } });
    modal.querySelector('#sb-close').addEventListener('click', close);
    modal.querySelector('.sb-body').addEventListener('scroll', hidePicZoom, { passive: true });
    return modal;
  }

  function open(ctx) {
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
    B.undo = null;
    var s = settings();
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

  // Esc: a text box lets go of the focus first, so typing then Esc doesn't close the window.
  function escape(event) {
    var modal = document.getElementById('storyboard-modal');
    var el = document.activeElement;
    if (modal && el && modal.contains(el) && (el.tagName === 'TEXTAREA' || (el.tagName === 'INPUT' && el.type === 'text'))) {
      if (event) { event.preventDefault(); }
      el.blur();
      return;
    }
    close();
  }

  window.Storyboard = { open: open, close: close, isOpen: isOpen, escape: escape };
})();
