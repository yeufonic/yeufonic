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
  var CUTS = [['none', 'None'], ['some', 'Some'], ['many', 'Many']];
  var PACINGS = [['quick', 'Quick cuts'], ['balanced', 'Balanced'], ['long', 'Long takes']];
  var TRANS = [['cut', 'Cut'], ['fade', 'Dissolve'], ['fadeblack', 'Fade black'], ['fadewhite', 'Flash'], ['smoothleft', 'Wipe'], ['hblur', 'Blur']];
  var SHOT_CAMS = [['auto', 'Auto'], ['singer', 'Singer'], ['story', 'Story'], ['away', 'Cutaway']];
  var CAMS = [['auto', 'Auto'], ['in', 'Push in'], ['out', 'Pull back'], ['pan', 'Pan'], ['orbit', 'Orbit'],
    ['crane', 'Crane up'], ['drone', 'Drone'], ['hand', 'Handheld'], ['still', 'Still']];
  var PRESETS = [
    { id: 'perf', name: 'Performance', perf: 'move', expr: 'heartfelt', frame: 'waist', who: 'place', cut: 'some', pacing: 'balanced', trans: 'cut' },
    { id: 'story', name: 'Story + Cutaways', perf: 'sway', expr: 'heartfelt', frame: 'waist', who: 'place', cut: 'many', pacing: 'balanced', trans: 'fade' },
    { id: 'scenic', name: 'Scenic Visualizer', perf: 'still', expr: 'tender', frame: 'waist', who: 'place', cut: 'many', pacing: 'long', trans: 'fade' },
    { id: 'intimate', name: 'Intimate Acoustic', perf: 'still', expr: 'tender', frame: 'mixed', who: 'place', cut: 'some', pacing: 'long', trans: 'fadeblack' }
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
            undo: null, drawOpen: false, drawing: false, drawPrompt: '', portraitChanged: false, playingAt: null, stopAt: null };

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
    var lo = Math.max(1, Math.round(est.seconds_low / 60)), hi = Math.max(lo, Math.round(est.seconds_high / 60));
    var dur = est.seconds_high < 120
      ? (Math.round(est.seconds_low / 10) * 10 + '–' + Math.round(est.seconds_high / 10) * 10 + ' s')
      : (lo === hi ? ('~' + lo + ' min') : (lo + '–' + hi + ' min'));
    return t('{n} shots · est. {time}', { n: est.parts, time: dur });
  }

  function settings() { return B.ctx.settings(); }
  function base() { return '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/animation'; }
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
      if (!placeSet) { b.place = l; placeSet = true; } else { b.lost = true; }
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
    var scene = sceneLine(b);
    if (scene) { out.push(scene); }
    if ((b.looks || '').trim()) { out.push('Singer: ' + b.looks.trim().replace(/\.$/, '') + '.'); }
    out.push('Performance: ' + b.perf + ', ' + b.expr + ', ' + FRAME_TEXT[b.frame] + '.');
    out.push('Story shots: ' + WHO_TEXT[b.who] + '.');
    sections().forEach(function (c) {
      var sec = b.sections[c.cue], line = sectionLine(sec);
      if (line) { out.push(c.cue + (sec.new ? ' new' : '') + ': ' + line); }
    });
    return out.join('\n');
  }

  function sections() { return (B.plan && B.plan.sections) || []; }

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
      if (B.board.lost) { s.ltx_hand = true; }
      delete B.board.lost;
      s.ltx_board = B.board;
      // the text read in is the storyboard's own from here: written afresh, unless it was the person's by hand
      if (!s.ltx_hand) { s.ltx_prompt = textOf(B.board); B.ctx.save(); askPlan(); }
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
    return parts.map(function (x) {
      var p = x.p, sel = B.selected === x.i;
      var edited = Boolean(p.custom_prompt || (p.custom_camera && p.custom_camera !== 'auto'));
      var what = { singer: t('The singer'), away: t('A cutaway'), story: t('A story shot') }[p.camera] || '';
      return '<button type="button" class="sb-shot ' + esc(p.camera) + (sel ? ' sel' : '') + (edited ? ' edited' : '') + '" data-shot="' + x.i + '" style="flex: ' +
        ((p.until - p.at) / len).toFixed(4) + '" title="' + esc(clock(p.at) + '–' + clock(p.until) + ' · ' + what + (edited ? ' (edited)' : '')) + '"></button>';
    }).join('');
  }

  function shotHtml(c) {
    var x = partsIn(c).filter(function (y) { return y.i === B.selected; })[0];
    if (!x) { return ''; }
    var p = x.p, s = settings(), ov = (s.ltx_overrides && s.ltx_overrides[String(x.i)]) || {};
    var curCam = ov.camera || 'auto';
    var hasOv = Boolean((curCam && curCam !== 'auto') || (ov.prompt && ov.prompt.trim()));
    var what = { singer: t('The singer'), away: t('A cutaway'), story: t('A story shot') }[p.camera] || '';
    var playKey = 'shot:' + x.i;
    return '<div class="sb-told" data-shot-panel="' + x.i + '">' +
      '<div class="sb-told-head">' +
        '<button type="button" class="ghost small sb-play-btn' + (B.playingAt === playKey ? ' playing' : '') + '" data-sb-play-key="' + playKey + '" data-at="' + p.at.toFixed(3) + '" data-end="' + p.until.toFixed(3) + '" title="' + esc(t('Hear this shot')) + '">' + (B.playingAt === playKey ? '❚❚' : '▶') + '</button>' +
        '<span>' + esc(t('Shot {n}', { n: x.i + 1 }) + ' · ' + clock(p.at) + '–' + clock(p.until) + ' · ' + what) + '</span>' +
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
      '</div></div>' +
      '<textarea class="sb-shot-edit" rows="2" maxlength="1200" data-sb-shot-prompt="' + x.i + '">' + esc(p.prompt) + '</textarea>' +
    '</div>';
  }

  function paintBars() {
    var meta = document.getElementById('sb-plan-meta');
    if (meta && B.plan) {
      meta.innerHTML = esc(fmtEta(B.plan.estimate)) +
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
        if (cur.camera === 'auto' && !cur.prompt) { delete s.ltx_overrides[idx]; } else { s.ltx_overrides[idx] = cur; }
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
        if (cur.camera === 'auto' && !cur.prompt) { delete s.ltx_overrides[idx]; } else { s.ltx_overrides[idx] = cur; }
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
    // An uploaded picture is also the cover, or an earlier cover, where it was uploaded as one: shown once, the
    // upload kept and the earlier cover left out (whichever is picked stays in view).
    var pooled = {};
    (d.uploads || []).forEach(function (u) { pooled[u.id] = true; });
    var earlier = (d.history || []).filter(function (h) { return !(h.digest && pooled[h.digest]) || s.ltx_singer === h.id; });
    var uploads = (d.uploads || []).filter(function (u) { return u.id !== d.cover_digest || s.ltx_singer === 'u:' + u.id; });
    var pics = '<div class="anim-pics">' +
      '<button type="button" class="anim-pic' + (!s.ltx_singer ? ' on' : '') + '" data-sb-singer="" data-sb-full="' + esc(B.ctx.coverUrl) + '" data-sb-label="' + esc(t('The cover')) + '" title="' + esc(t('The cover')) + '">' +
        '<img src="' + esc(B.ctx.coverUrl) + '" alt=""></button>' +
      earlier.map(function (h) {
        var hUrl = '/api/takes/' + encodeURIComponent(B.ctx.takeId) + '/art/history/' + encodeURIComponent(h.id) + '.png?v=' + esc(h.v || '');
        return '<button type="button" class="anim-pic' + (s.ltx_singer === h.id ? ' on' : '') + '" data-sb-singer="' + esc(h.id) + '" data-sb-full="' + hUrl + '" data-sb-label="' + esc(t('Earlier cover')) + '">' +
          '<img src="' + hUrl + '" alt="" loading="lazy"></button>';
      }).join('') +
      uploads.map(function (u) {
        var uLabel = u.name || t('Uploaded picture');
        return '<button type="button" class="anim-pic' + (s.ltx_singer === 'u:' + u.id ? ' on' : '') + '" data-sb-singer="u:' + esc(u.id) +
          '" data-sb-full="' + esc(u.url || u.thumb) + '" data-sb-label="' + esc(uLabel) +
          '" title="' + esc(uLabel) + '"><img src="' + esc(u.thumb) + '" alt="" loading="lazy"></button>';
      }).join('') +
      '<button type="button" class="anim-pic sb-pic-add" id="sb-pic-add" title="' + esc(t('Upload a picture of the singer')) + '">' +
        (B.uploading ? '…' : '+') + '</button>' +
      (d.can_draw_portrait ? '<button type="button" class="anim-pic sb-pic-gen' + (B.drawOpen ? ' on' : '') + '" id="sb-pic-gen" title="' + esc(t('Draw a singer portrait with AI without changing the album cover')) + '">' +
        esc(B.drawing ? '…' : t('Draw')) + '</button>' : '') +
      '<input type="file" id="sb-pic-file" accept="image/*" class="hidden"></div>';
    var drawBox = B.drawOpen ? ('<div class="sb-draw-box">' +
      '<textarea rows="2" class="sb-line" id="sb-draw-prompt" maxlength="1000">' + esc(B.drawPrompt || (b.looks
        ? ('Head-and-shoulders studio portrait of ' + b.looks + ', shoulders and upper torso visible, soft cinematic lighting, realistic film photography, looking at camera')
        : 'Head-and-shoulders studio portrait of a singer, shoulders and upper torso visible, soft cinematic lighting, realistic film photography, looking at camera')) + '</textarea>' +
      '<button type="button" class="primary small" id="sb-draw-go"' + (B.drawing ? ' disabled' : '') + '>' + esc(B.drawing ? t('Drawing…') : t('Draw portrait')) + '</button>' +
    '</div>') : '';
    var things = '<div class="anim-chips sb-things">' + (b.things || []).map(function (x, i) {
      return '<button type="button" class="anim-chip on" data-sb-thing="' + i + '" title="' + esc(t('Remove')) + '">' + esc(x) +
        '<span class="sb-x" aria-hidden="true">×</span></button>';
    }).join('') + '<input type="text" class="sb-thing-new" id="sb-thing-new" maxlength="40" placeholder="' + esc(t('Add…')) + '"></div>';

    var presetBar = '<div class="sb-presets"><label>' + esc(t('Quick presets')) + '</label><div class="anim-chips">' +
      PRESETS.map(function (pr) {
        return '<button type="button" class="anim-chip" data-sb-preset="' + esc(pr.id) + '">' + esc(t(pr.name)) + '</button>';
      }).join('') + '</div><span class="sb-plan-meta" id="sb-plan-meta">' + esc(fmtEta(B.plan.estimate)) +
      (B.plan.beat_locked ? ' <span class="anim-shot-tag">' + esc(t('Beat-locked')) + '</span>' : '') + '</span></div>';

    var html = '<div class="sb-helpers' + (hand ? ' sb-dim' : '') + '">' + presetBar +
      '<div class="sb-cols">' +
        '<div class="art-group"><div class="art-group-head">' + esc(t('The singer')) + '</div>' + pics + drawBox +
          '<p class="art-hint">' + esc(t('Each singer shot anchors to this picture. A waist-up or mid-shot portrait works best (tight headshots leave less breathing room).')) + '</p>' +
          '<div class="art-field"><label>' + esc(t('Looks')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-looks" maxlength="300" value="' + esc(b.looks) + '" placeholder="' +
            esc(t('Leave blank to follow the portrait, or describe who sings')) + '"></div>' +
          (B.portraitChanged && (b.looks || '').trim()
            ? '<p class="art-hint anim-singer-tip">' +
                esc(t('Portrait changed: clear or update Looks so older clothing or appearance text does not fight the new photo.')) +
                ' <button type="button" class="link" id="sb-clear-looks">' + esc(t('Clear Looks')) + '</button></p>'
            : '') +
          pick('Performance', chips('perf', PERFS, b.perf)) +
          pick('Expression', chips('expr', EXPRS, b.expr)) +
          pick('Framing', chips('frame', FRAMES, b.frame)) +
        '</div>' +
        '<div class="art-group"><div class="art-group-head">' + esc(t('The story')) + '</div>' +
          '<div class="art-field"><label>' + esc(t('Place')) + '</label>' +
            '<input type="text" class="sb-line" id="sb-place" maxlength="600" value="' + esc(b.place) + '" placeholder="' +
            esc(t('From the picture: Gemma fills this in, or say where it happens')) + '"></div>' +
          pick('Mood', chips('mood', MOODS, b.mood, true)) +
          pick('Light', chips('light', LIGHTS, b.light)) +
          pick('Weather', chips('weather', WEATHER, b.weather, true)) +
          pick('Things in it', things) +
          pick('Story shots', chips('who', WHO, b.who)) +
          pick('Cutaways', chips('cut', CUTS, s.ltx_cutaways || 'some')) +
          pick('Pacing', chips('pacing', PACINGS, s.ltx_pacing || 'balanced')) +
          pick('Transitions', chips('trans', TRANS, s.ltx_transition || 'cut')) +
        '</div>' +
      '</div>' +
      '<div class="art-group"><div class="art-group-head">' + esc(t('Storyboard')) + '</div>';
    if (d.storyline) {
      html += '<div class="anim-story-row">' +
        '<button type="button" class="ghost small" id="sb-fill"' + (B.busy ? ' disabled' : '') + '>' +
          esc(B.busy ? t('Writing…') : t('Fill in with Gemma')) + '</button>' +
        (B.undo && !B.busy ? '<button type="button" class="link" id="sb-undo">' + esc(t('Undo')) + '</button>' : '') +
        '<span class="art-hint">' + esc(d.storyline === 'gemma'
          ? t('Gemma writes each section\'s line from your choices, the picture and the words. Change any of it.')
          : t('The external LLM writes each section\'s line from your choices and the words. Change any of it.')) + '</span></div>' +
        (B.error ? '<p class="art-hint anim-error">' + esc(B.error) + '</p>' : '');
    }
    html += '<div class="sb-legend"><span><i class="singer"></i>' + esc(t('Singer')) + '</span>' +
        '<span><i class="away"></i>' + esc(t('Cutaway: the place, no one in it')) + '</span>' +
        '<span><i class="story"></i>' + esc(t('Story')) + '</span>' +
        '<span class="sb-legend-hint">' + esc(t('Click any shot bar to hear, edit, flip camera, or preview that shot.')) + '</span></div>' +
      '<div class="sb-cards">' + sections().map(function (c, i) {
        var sec = b.sections[c.cue] || { text: '', camera: 'auto', new: false };
        var kind = c.sung ? (fuller(c.cue) ? t('sung · fuller') : t('sung · calm')) : t('instrumental');
        var secPlayKey = 'sec:' + i;
        return '<div class="sb-card" data-card="' + i + '">' +
          '<div class="sb-card-head">' +
            '<button type="button" class="ghost small sb-play-btn' + (B.playingAt === secPlayKey ? ' playing' : '') + '" data-sb-play-key="' + secPlayKey + '" data-at="' + c.start.toFixed(3) + '" data-end="' + c.end.toFixed(3) + '" title="' + esc(t('Hear this section')) + '">' + (B.playingAt === secPlayKey ? '❚❚' : '▶') + '</button>' +
            '<strong>' + esc(c.cue.charAt(0).toUpperCase() + c.cue.slice(1)) + '</strong>' +
            '<span class="sb-when">' + esc(clock(c.start) + '–' + clock(c.end)) + '</span><span class="sb-kind">' + esc(kind) + '</span></div>' +
          '<div class="sb-bar" data-bar="' + i + '">' + barHtml(c) + '</div>' +
          '<div class="sb-told-wrap" data-told="' + i + '">' + shotHtml(c) + '</div>' +
          '<div class="anim-chips sb-cams" data-sb-cam="' + i + '">' + CAMS.map(function (o) {
            return '<button type="button" class="anim-chip' + ((sec.camera || 'auto') === o[0] ? ' on' : '') + '" data-v="' + o[0] + '">' + esc(t(o[1])) + '</button>';
          }).join('') + '</div>' +
          '<textarea class="sb-card-text" rows="2" maxlength="600" data-sb-text="' + i + '" placeholder="' + esc(c.sung
            ? t('What the cutaways show: the place, no one in it. Gemma fills this in, or say it yourself.')
            : t('What happens here. Gemma fills this in, or say it yourself.')) + '">' + esc(sec.text) + '</textarea>' +
          '<label class="sb-new"><input type="checkbox" data-sb-new="' + i + '"' + (sec.new ? ' checked' : '') + '> ' + esc(t('New scene')) + '</label>' +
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
    var s = settings(), b = B.board;
    body.querySelectorAll('[data-sb-preset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var pr = PRESETS.filter(function (x) { return x.id === btn.dataset.sbPreset; })[0];
        if (!pr) { return; }
        b.perf = pr.perf; b.expr = pr.expr; b.frame = pr.frame; b.who = pr.who;
        s.ltx_cutaways = pr.cut; s.ltx_pacing = pr.pacing; s.ltx_transition = pr.trans;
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
        if (key === 'cut') { s.ltx_cutaways = v; }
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
      });
    });
    body.querySelectorAll('[data-sb-singer]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        hidePicZoom();
        var next = btn.dataset.sbSinger || '';
        if (next !== (s.ltx_singer || '') && (b.looks || '').trim()) { B.portraitChanged = true; }
        s.ltx_singer = next;
        changed(false);
        paint();
      });
      btn.addEventListener('mouseenter', function () { showPicZoom(btn); });
      btn.addEventListener('mouseleave', hidePicZoom);
      btn.addEventListener('focus', function () { showPicZoom(btn); });
      btn.addEventListener('blur', hidePicZoom);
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
          body: JSON.stringify({ prompt: prText })
        }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          if ((b.looks || '').trim()) { B.portraitChanged = true; }
          s.ltx_singer = 'u:' + r.id;
          B.drawOpen = false;
          changed(false);
        }).catch(function (err) {
          B.error = tr(err.message || t('Could not draw the portrait.'));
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
        B.uploading = true;
        paint();
        B.ctx.api('/api/art/uploads', { method: 'POST', body: fd }).then(function (r) {
          B.ctx.data.uploads = r.items || [];
          if ((b.looks || '').trim()) { B.portraitChanged = true; }
          s.ltx_singer = 'u:' + r.id;
          changed(false);
        }).catch(function (err) {
          window.toast && window.toast(err.message || t('Could not upload the picture.'), 'bad');
        }).then(function () { B.uploading = false; paint(); });
      });
    }
    [['sb-looks', 'looks'], ['sb-place', 'place']].forEach(function (pair) {
      var el = document.getElementById(pair[0]);
      if (el) { el.addEventListener('input', function () { b[pair[1]] = el.value; if (pair[1] === 'looks') { B.portraitChanged = false; } changed(); }); }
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
    var undo = document.getElementById('sb-undo');
    if (undo) {
      undo.addEventListener('click', function () {
        var u = B.undo;
        B.undo = null;
        B.board = u.board;
        s.ltx_hand = u.hand;
        s.ltx_prompt = u.text;
        s.ltx_board = B.board;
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

  // Gemma (or the external LLM) writes each section's line from the choices; the place and the singer too where
  // they are empty.  What was there can be had back (Undo).
  function fillIn() {
    var s = settings();
    B.undo = { board: JSON.parse(JSON.stringify(B.board)), hand: Boolean(s.ltx_hand), text: s.ltx_prompt || '' };
    B.busy = true;
    B.error = '';
    paint();
    B.ctx.api(base() + '/storyline', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: textOf(B.board), singer: s.ltx_singer || '', board: B.board }) })
      .then(function (r) {
        var f = r.fill || {};
        if (!B.board.place.trim() && f.place) { B.board.place = f.place; }
        if ((!B.board.looks.trim() || B.portraitChanged) && f.singer) { B.board.looks = f.singer; }
        B.portraitChanged = false;
        Object.keys(f.sections || {}).forEach(function (cue) {
          var sec = B.board.sections[cue] || (B.board.sections[cue] = { text: '', camera: 'auto', new: false });
          sec.text = f.sections[cue];
        });
        s.ltx_hand = false;
        changed();
      })
      .catch(function (err) { B.error = tr(err.message || String(err)); B.undo = null; })
      .then(function () { B.busy = false; paint(); });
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
    B.error = '';
    B.undo = null;
    var s = settings();
    B.board = s.ltx_board && Object.keys(s.ltx_board).length ? JSON.parse(JSON.stringify(s.ltx_board)) : null;
    if (B.board) {
      var fresh = freshBoard();
      Object.keys(fresh).forEach(function (k) { if (B.board[k] == null) { B.board[k] = fresh[k]; } });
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
