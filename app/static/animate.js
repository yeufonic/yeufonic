/* The Artwork studio's Video tab (#86): a music video of the take.

   Guided takes one step at a time: the singer, the look, the story, its scenes, the video.  Full control has every
   setting on one page, with the Storyboard window (storyboard.js).  The engine draws the frames
   on the GPU and the app adds the sound; the shots, the videos kept and the earlier ones are shown on the stage and
   listed here.  artwork.js owns the studio; it calls in here to paint the tab, its foot and the stage, and hands over
   what only it knows: the take and its picture. */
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

  var FORMATS = [['square', t('Square')], ['vertical', t('Vertical 9:16')], ['landscape', t('Landscape 16:9')]];
  var LTX_QUALITIES = [['draft', t('Quick draft')], ['standard', t('High quality')], ['large', t('Best quality')]];
  var LTX_PACINGS = [['quick', t('Quick cuts')], ['balanced', t('Balanced')], ['long', t('Long takes')]];
  var LTX_CUTAWAYS = [['none', t('None')], ['some', t('Some')], ['many', t('Many')], ['all', t('Only scenes')]];
  var LTX_TRANSITIONS = [['cut', t('Cut')], ['mixed', t('Mixed')], ['fade', t('Dissolve')], ['fadeblack', t('Fade black')],
    ['fadewhite', t('Flash')], ['smoothleft', t('Wipe')], ['hblur', t('Blur')]];
  // Guided's looks (animation.LOOKS has what each one sets)
  var LOOKS = [['cover', t('Like the cover'), t('The world of the picture')], ['performance', t('Performance'), t('Mostly the singer')],
    ['live', t('Live'), t('A concert that follows the music')],
    ['story', t('Story'), t('A short film with the singer in it')], ['animation', t('Animation'), t('A cartoon, singer and all')],
    ['anime', t('Anime'), t('Big skies, big feelings')], ['storybook', t('Storybook'), t('A painted tale')],
    ['tiny', t('Tiny world'), t('Little handmade models')], ['love', t('Love story'), t('Two people, from the start')],
    ['heartbreak', t('Heartbreak'), t('Quiet rooms, small things')], ['party', t('House party'), t('Friends, mischief, dancing')],
    ['roadtrip', t('Road trip'), t('An old car and odd stops')], ['home', t('Home movies'), t('Faded family film')],
    ['mystery', t('Mystery'), t('Black and white, with a twist')], ['dreamy', t('Dreamy'), t('Slow, soft and golden')],
    ['neon', t('Neon city'), t('Night, rain, quick cuts')], ['country', t('Open country'), t('Wide skies, warm light')],
    ['sixties', t('1960s'), t('Psychedelic colour')], ['seventies', t('1970s'), t('Disco, satin and mirror balls')],
    ['eighties', t('1980s'), t('Grunge, flannel and rain')], ['nineties', t('1990s'), t('Rave, lasers till sunrise')],
    ['noughties', t('2000s'), t('Hip-hop, big and shiny')]];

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
    take: null,          // the take itself, for the bottom player
    song: null,          // songVideo of the stage: its sound is the song's
    span: null,          // { start, seconds } of the song that what is on the stage shows
    held: false,         // the song in the bottom player was started from the stage
    flowing: false,      // one shot is running into the next
    through: null,       // { name, index }: the shot the joined video is at while it plays through from one
    autoPlayNext: false, // kick off playback immediately when advancing or clicking a shot
    playingVersion: null,   // { name, id, v, format } while an earlier video is on the stage
    scenes: null,        // the name of the planned video whose scenes are being looked over
    more: false,         // Full control, not Guided
    step: null,          // Guided: the step on screen (null works it out from what there is)
    quick: null,         // Guided's answers not yet used: { who, singer, describe, look }
    edited: false,       // something the scenes come from was changed since they were last asked about
    storyEdited: false,  // ...and it was the story: its text is written again when it is saved
    mine: false,         // the story on screen was changed by hand: asked about before another is written over it
    drawing: '',         // what the singer's picture being drawn says
    note: '',            // why there is no story
    uploading: false,
    shotDraft: {},       // 'name:index' -> what was typed for a shot
    changes: {},         // the shots picked to be changed, not yet made: 'name:index' -> { index, v, and what to do }
    shotsSig: '',        // prevents rebuilding the shot strip DOM on unchanged polls
    player: null,        // the controls of the video on the stage (videoplayer.js)
    poll: null,
    saveTimer: null,
    unsaved: null,       // { takeId, settings } not yet sent
    loading: false,
    error: ''
  };

  try { A.more = localStorage.getItem('yeufonic-video-more') === '1'; } catch (e) { /* Guided each time */ }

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

  // False with an app from before this script (it can be newer than the app until that is restarted)
  function current() { return Boolean(A.data && A.data.shot_singer); }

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
      A.picScope = 'take';
      A.step = null;
      A.answered = false;
      A.mine = false;
      A.note = A.drawing = '';
      A.shotDraft = {};
      A.changes = {};
      A.recast = '';
      A.shotsSig = '';
      A.error = '';
    }
    A.loading = true;
    return api(base()).then(function (data) {
      if (A.takeId !== takeId) { return; }
      A.data = data;
      A.edited = false;
      if (!A.settings) { A.settings = data.settings; }
      A.loading = false;
      // Sync target shape/length with a live render so returning to the tab immediately shows its progress & strip.
      if (jobLive() && !data.job.task) {
        if (data.job.format) { A.format = data.job.format; }
        if (!data.job.preview && (data.job.length === 'full' || data.job.length === 'clip')) { A.length = data.job.length; }
      } else if (!A.formatPicked && data.renders && data.renders.length && data.renders[0].format) {
        A.format = data.renders[0].format;
      } else if (!A.formatPicked) {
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
      // Show the newest finished video (or preview) on the stage automatically when opening the tab.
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
      api(base() + '/progress').then(function (data) {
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
    A.step = null;
    if (before && before.stop_at === 'story' && j && j.id === before.id) {
      A.note = ((j.result && j.result.notices) || [])[0] || '';
      if (j.state === 'done') { A.step = 'story'; }
    }
    if (j && j.state === 'done' && !j.task) {
      var name = (j.result && j.result.name) || j.target_name || '';
      var ps = A.data.parts && A.data.parts[name];
      A.playingPart = null;
      A.playingVersion = null;
      if (ps && ps.prepared) {
        A.scenes = name;
        if (j.edit) { A.playingPart = { name: name, index: j.edit.changes[0].index }; }
      } else if (name) {
        A.scenes = null;
        A.playing = name;   // what was just made goes on the stage
        if (j.edit) { A.playingPart = { name: name, index: j.edit.changes[0].index }; }
      }
      if (j.edit) { j.edit.changes.forEach(function (c) { delete A.shotDraft[name + ':' + c.index]; }); }
    }
    if (before && before.prepare) { A.unsaved = null; A.settings = null; A.quick = null; }     // it wrote the story into them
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
    A.unsaved = { takeId: A.takeId, settings: A.settings, story: A.storyEdited };
    A.saveTimer = setTimeout(flushSave, 500);
  }

  function flushSave() {
    if (A.saveTimer) { clearTimeout(A.saveTimer); A.saveTimer = null; }
    var u = A.unsaved;
    A.unsaved = null;
    A.storyEdited = false;
    return u && u.settings ? saveNow(u.takeId, u.settings, u.story) : Promise.resolve();
  }

  function saveNow(takeId, settings, story) {
    return api('/api/takes/' + encodeURIComponent(takeId) + '/animation/settings' + (story ? '?story=true' : ''),
      { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(settings) })
      .then(function (r) {
        if (story && settings && !settings.ltx_hand) { settings.ltx_prompt = r.settings.ltx_prompt; }
        if (!A.data || A.takeId !== takeId) { return; }
        A.data.settings = r.settings;
        var turned = false;
        Object.keys(r.stale || {}).forEach(function (n) {
          var ps = (A.data.parts || {})[n], was = ps && ps.behind;
          if (ps) { Object.assign(ps, r.stale[n]); turned = turned || ps.behind !== was; }
        });
        if (!A.unsaved) { A.edited = false; }
        if (turned) { repaint(); return; }
        paintSteps();
        repaintFoot();
      })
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
      return '<button type="button" class="art-seg-btn' + (String(o[0]) === String(current) ? ' active' : '') + '" data-v="' + esc(o[0]) + '">' + esc(o[1]) + '</button>';
    }).join('') + '</div>';
  }

  function renderTab(ctx) {
    // Asked again each time the tab is opened: the cover may have changed since (a new picture, or new text).
    if (ctx.takeId !== A.takeId || !A.entered || A.cover !== ctx.coverUrl || (!A.data && !A.loading)) {
      A.entered = true;
      A.cover = ctx.coverUrl;
      load(ctx.takeId);
    }
    if (!ctx.hasPicture) {
      return '<p class="art-hint anim-empty">' + esc(t('The video starts from the cover: make or upload a picture first.')) + '</p>';
    }
    if (!A.data) {
      return A.error ? '<p class="art-hint anim-error">' + esc(A.error) + '</p>' : '<p class="art-hint">' + esc(t('Loading…')) + '</p>';
    }
    var d = A.data, s = A.settings;
    var html = '';
    if (!current()) {
      return '<div class="art-notice-inline">' + esc(t('Yeufonic was updated: restart it to finish, then open this again.')) + '</div>';
    }
    if (d.engine_kind !== 'comfyui') {
      return '<div class="art-notice-inline anim-unavailable">' + esc(t('Music videos need the ComfyUI engine.')) + '</div>' + renderVideos();
    }
    if (!d.ltx) {
      var missing = d.ltx_missing || [];
      // every one of its five files missing: it was never installed
      return '<p class="art-hint anim-error">' + esc(missing.length && missing.length < 5
        ? t('The video model (LTX-2.5) is missing files. Run the installer again to download them: {files}', { files: missing.join(', ') })
        : t('The video model (LTX-2.5) is not installed. Run the installer again and choose Music videos.')) + '</p>' +
        '<p><a class="link" href="/guide#music-videos" target="yue2-guide">' + esc(t('How to set up music videos')) + '</a></p>' + renderVideos();
    }
    html += renderMode();
    if (guided()) { return html + renderGuided(ctx); }
    html += renderChanged();
    if (jobStep() && d.job.prepare) {
      // What it is writing is what the controls would change
      return html + hint(t('The story is being written or its scenes drawn.')) + renderVideos();
    }
    html += renderTiming(d) + renderVideos() + renderVideoControls(d, s);

    // Video
    html += '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Video')) + '</div>' +
      seg('format', FORMATS, A.format);
    html += '<div class="art-field"><label>' + esc(t('Length')) + '</label>' +
      seg('length', [['full', t('Whole song')], ['clip', t('Clip')]], A.length) + '</div>';
    if (A.length === 'clip') {
      html += '<div class="anim-clip-row">' +
        seg('clip', (d.clip_seconds || [15, 30, 60]).map(function (n) { return [n, n + ' s']; }), A.clipSeconds) +
        '<label class="anim-clip-start">' + esc(t('from')) + ' <input type="number" id="anim-clip-start" min="0" step="1" placeholder="' + esc(t('first chorus')) + '" value="' + esc(A.clipStart) + '"> s</label>' +
      '</div>';
    }
    html += '</div>';

    return html;
  }

  function renderTiming(d) {
    var timing = d.timing, line;
    if (d.sync_source === 'sync') {
      line = t('Timing: synced directly to the vocal waveform.');
    } else if (timing && timing.bpm) {
      line = t('In time with the take: {bpm} bpm, {sections} sections from the score, and the beats in the audio.',
        { bpm: Math.round(timing.bpm), sections: (timing.sections || []).length || 1 });
    } else {
      line = t('In time with the take: the tempo and beats come from the audio.');
    }
    return '<p class="art-hint anim-timing">' + esc(line) + '</p>';
  }

  // The lyrics mark lines for a man and lines for a woman: there can be two singers.  Where they do not, a second one can
  // be added, and each line goes to whoever is heard in it.
  function marked() { return Boolean((A.data.voices || [])[1]); }
  function duet() {
    return !A.data.is_instrumental && (marked() || Boolean(A.data.add_singer && (A.quick ? A.quick.two : A.settings.ltx_singer_2)));
  }

  // "male" or "female": whose lines the main singer has (0) and the second one (1)
  function voiceOf(n) {
    var v = A.data.voices || [];
    if (!duet()) { return v[n] || ''; }
    var lead = quickNow().voice || v[0] || 'male';
    return n ? (lead === 'male' ? 'female' : 'male') : lead;
  }

  // The other pictures of the singer picked by hand, and not the angles drawn from them
  function maxPhotos() { return (A.data && A.data.max_photos) || 4; }      // an app not started again yet keeps four
  function ownPhotos(s) {
    var kinds = {};
    ((A.data && A.data.uploads) || []).forEach(function (u) { kinds['u:' + u.id] = u.kind || 'upload'; });
    return ((s.ltx_singer_photos || []).length ? s.ltx_singer_photos
      : (s.ltx_singer_angles || []).filter(function (a) { return kinds[a] === 'upload' || kinds[a] === 'portrait'; })).slice(0, maxPhotos());
  }

  // Another picture of the same singer, or one of them taken out
  function togglePhoto(q, spec) {
    var at = q.photos.indexOf(spec);
    if (at >= 0) { q.photos.splice(at, 1); } else if (spec !== q.singer && q.photos.length < maxPhotos()) { q.photos.push(spec); }
  }

  // A picture beside the singer's own was taken for more of them, and somebody else's was blended into them.  So the first
  // is asked about: "same", "second", or null for neither.  After it they are more of the same singer.
  function whoIsIt(q) {
    if (q.photos.length || !A.data.add_singer || duet()) { return Promise.resolve('same'); }
    return ask({ title: t('Who is this?'), message: t('Another picture of the same singer, or a second singer?'), either: true,
      confirmText: t('Second singer'), cancelText: t('Same singer') }).then(function (second) {
      return A.quick !== q || second === null ? null : second ? 'second' : 'same';
    });
  }

  // The second singer's part of the step: with `spec`, them, who is then not one of the first one's pictures.  Of the two
  // lists only theirs is open, since a picture picked in the first one's by mistake left them with none.
  function addSecond(q, spec) {
    q.two = true;
    q.scope = 'take';
    q.second.who = 'picture';
    q.second.scope = secondScope();
    if (spec) { q.second.singer = spec; q.photos = q.photos.filter(function (p) { return p !== spec; }); }
    repaint();
    var part = document.querySelector('[data-singer-n="1"]');
    zoom.after = performance.now() + 400;      // a picture brought under the pointer was not pointed at
    if (part) { part.scrollIntoView({ block: 'start' }); }
  }

  // Every portrait where this take has none of its own to pick the second singer from
  function secondScope() {
    var lead = A.quick ? A.quick.singer : A.settings.ltx_singer;
    return ((A.data && A.data.uploads) || []).some(function (u) {
      return u.take_id === A.takeId && (u.kind === 'portrait' || u.kind === 'upload' || !u.kind) && 'u:' + u.id !== lead;
    }) ? 'take' : 'portraits';
  }

  function quickNow() {
    if (!A.quick) {
      var s = A.settings, who = savedWho(), fresh = !hasStory() && !A.answered;
      var someone = A.data.can_draw_portrait ? 'draw' : 'picture';
      A.quick = { who: fresh && who === 'cover' && A.data.cover_empty ? someone : who, singer: s.ltx_singer || '', photos: ownPhotos(s), describe: '',
        look: hasStory() ? (s.ltx_look || 'keep') : 'cover', two: Boolean(s.ltx_singer_2), voice: s.ltx_voice || '',
        second: { who: s.ltx_singer_2 ? 'picture' : fresh ? someone : 'same', singer: s.ltx_singer_2 || '', describe: '', scope: s.ltx_singer_2 ? 'take' : secondScope() } };
    }
    return A.quick;
  }

  // The singers asked about: the one of the song, or the one of each voice's lines
  function singers() { var q = quickNow(); return duet() && q.who !== 'nobody' ? [q, q.second] : [q]; }

  // The one a control on the page is about
  function singerOf(el) { return singers()[Number(el.closest('[data-singer-n]').dataset.singerN)] || quickNow(); }

  function pictureUrl(spec, full) {
    if (!spec || spec === 'both') { return ''; }
    // whoever is on the cover, if anybody is (an app not started again yet cannot go back to them)
    if (spec === 'cover') { return A.data.cover_empty || A.data.pairs === undefined ? '' : A.cover; }
    if (spec.indexOf('u:') === 0) {
      var up = ((A.data && A.data.uploads) || []).filter(function (u) { return 'u:' + u.id === spec; })[0];
      return up ? (full && up.url) || up.thumb : '';
    }
    return '/api/takes/' + encodeURIComponent(A.takeId) + '/art/history/' + encodeURIComponent(spec) + '.png';
  }

  // The singers' pictures to pick from: this take's own, or those of every take under its name, as in the Storyboard.
  // `lead` is the tiles before them, `tile` makes one from its spec, `scope` is which of the two it lists.
  function pictureList(chosen, lead, tile, cls, scope) {
    var all = ((A.data && A.data.uploads) || []).filter(function (u) { return u.kind === 'portrait' || u.kind === 'upload' || !u.kind; });
    var spec = function (u) { return 'u:' + u.id; };
    var mine = all.filter(function (u) { return u.take_id === A.takeId; }).map(spec);
    var rest = all.filter(function (u) { return u.take_id !== A.takeId; });
    var every = (scope || A.picScope) === 'portraits' && rest.length > 0, listed = every ? all.map(spec) : mine;
    // the ones chosen are always there
    var missing = [].concat(chosen).filter(function (c, i, them) { return c && them.indexOf(c) === i && listed.indexOf(c) < 0 && pictureUrl(c); });
    var row = function (specs, first) { return '<div class="anim-pics' + (cls ? ' ' + cls : '') + '">' + first + specs.map(tile).join('') + '</div>'; };
    var pill = function (v, label) {
      return '<button type="button" class="sb-scope-pill' + ((v === 'portraits') === every ? ' on' : '') + '" data-pic-scope="' + v + '" aria-pressed="' + ((v === 'portraits') === every) + '">' + esc(label) + '</button>';
    };
    var html = rest.length ? '<div class="sb-scope-pills anim-pic-scope">' + pill('take', t('This take')) + pill('portraits', t('All portraits ({n})', { n: all.length })) + '</div>' : '';
    if (!every) { return html + row(missing.concat(mine), lead); }
    var groups = [], byTake = {};
    rest.forEach(function (u) {
      var key = u.take_id || '';
      if (!byTake[key]) { groups.push(byTake[key] = { label: key ? u.take_title || t('Other take') : t('Shared'), specs: [] }); }
      byTake[key].specs.push(spec(u));
    });
    if (byTake['']) { groups.push(groups.splice(groups.indexOf(byTake['']), 1)[0]); }
    return html + '<div class="sb-pic-groups">' + [{ label: t('This take'), specs: missing.concat(mine) }].concat(groups).map(function (g, i) {
      return '<div class="sb-pic-group"><div class="sb-pic-group-label">' + esc(g.label) + '</div>' + row(g.specs, i ? '' : lead) + '</div>';
    }).join('') + '</div>';
  }

  /* What a singer is like, set once under their picture and told to every scene they are in (singer_details.py).  A list
     for each thing, with the person's own words as its last choice.  What is kept is the English the models are told. */
  var DETAILS = [
    ['hair', t('Hair'), [['a shaved head', t('Shaved head')], ['very short hair', t('Very short')], ['short hair', t('Short')], ['short curly hair', t('Short and curly')],
      ['shoulder-length hair', t('Shoulder-length')], ['long straight hair', t('Long and straight')], ['long wavy hair', t('Long and wavy')],
      ['long curly hair', t('Long and curly')], ['hair tied back in a ponytail', t('Ponytail')], ['braids', t('Braids')], ['dreadlocks', t('Dreadlocks')], ['an afro', t('Afro')]]],
    ['beard', t('Facial hair'), [['clean-shaven', t('Clean-shaven')], ['light stubble', t('Stubble')], ['a moustache', t('Moustache')], ['a goatee', t('Goatee')],
      ['a short beard', t('Short beard')], ['a full beard', t('Full beard')]]],
    ['glasses', t('Glasses'), [['no glasses', t('None')], ['glasses', t('Glasses')], ['sunglasses', t('Sunglasses')]]],
    ['clothes', t('Clothes'), [['a plain T-shirt and jeans', t('T-shirt and jeans')], ['a shirt', t('Shirt')], ['a denim jacket', t('Denim jacket')],
      ['a leather jacket', t('Leather jacket')], ['a hoodie', t('Hoodie')], ['a knitted jumper', t('Jumper')], ['a long coat', t('Long coat')],
      ['a dark suit', t('Suit')], ['a dress', t('Dress')]]],
    ['mood', t('Singer\'s mood'), [['happy', t('Happy')], ['sad', t('Sad')], ['angry', t('Angry')], ['neutral', t('Neutral')], ['excited', t('Excited')], ['chilled', t('Chilled')]], true]      // no words of one's own
  ];

  // How one shot of the singer is sung.  `mood`: as it is now, "each" for two singers who differ
  function moodSelect(mood, attrs) {
    return '<label class="shot-mood"><span>' + esc(t('Singer\'s mood')) + '</span><select ' + attrs + '>' +
      (mood === 'each' ? '<option value="each" selected disabled>' + esc(t('As set for each')) + '</option>' : '') +
      [['', t('As in the picture')]].concat(DETAILS.filter(function (x) { return x[0] === 'mood'; })[0][2]).map(function (c) {
        return '<option value="' + c[0] + '"' + (c[0] === (mood || '') ? ' selected' : '') + '>' + esc(c[1]) + '</option>';
      }).join('') + '</select></label>';
  }

  function detailsOf(s, spec, uploads) {
    var here = (s.ltx_details || {})[spec || 'cover'];
    return here || ((uploads || []).filter(function (u) { return 'u:' + u.id === spec; })[0] || {}).details || {};
  }

  function detailsSay(d) {
    return DETAILS.map(function (x) {
      return d[x[0]] ? (x[0] === 'glasses' && d.glasses === 'no glasses' ? t('No glasses') : (x[2].filter(function (o) { return o[0] === d[x[0]]; })[0] || [0, d[x[0]]])[1]) : '';
    }).concat(d.more || '').filter(Boolean).join(' · ');
  }

  // `o`: { s: the settings, spec, uploads, open: whether it is unfolded, look: Gemma can look at the picture, looking }
  function detailsHtml(o) {
    var d = detailsOf(o.s, o.spec, o.uploads);
    if (!A.data || !(A.data.defaults || {}).ltx_details) { return ''; }      // an app not started again yet
    return '<details class="anim-advanced singer-details" data-details="' + esc(o.spec || 'cover') + '"' + (o.open ? ' open' : '') + '><summary>' + esc(t('Details')) +
      ' <span class="singer-details-say">' + esc(detailsSay(d)) + '</span></summary>' +
      DETAILS.filter(function (x) { return x[0] !== 'mood' || A.data.shot_mood; }).map(function (x) {
        var v = d[x[0]] || '', own = Boolean(v) && !x[2].some(function (c) { return c[0] === v; });
        return '<div class="singer-detail"><label><span>' + esc(x[1]) + '</span><select data-detail="' + x[0] + '">' +
          [['', t('As in the picture')]].concat(x[2], x[3] ? [] : [['*', t('Custom…')]]).map(function (c) {
            return '<option value="' + esc(c[0]) + '"' + (c[0] === (own ? '*' : v) ? ' selected' : '') + '>' + esc(c[1]) + '</option>';
          }).join('') + '</select></label>' +
          (x[3] ? '' : '<input type="text" class="sb-line' + (own ? '' : ' hidden') + '" maxlength="120" data-detail-own="' + x[0] + '" aria-label="' + esc(x[1]) + '" value="' + (own ? esc(v) : '') + '">') + '</div>';
      }).join('') +
      '<div class="singer-detail"><label><span>' + esc(t('Anything else')) + '</span><input type="text" class="sb-line" maxlength="120" data-detail-own="more" placeholder="' +
        esc(t('A scar, tattoos, a hat')) + '" value="' + esc(d.more || '') + '"></label></div>' +
      (o.look ? '<div class="anim-story-row"><button type="button" class="ghost small" data-detail-look' + (o.looking ? ' disabled' : '') + ' title="' +
        esc(t('Gemma looks at the picture and fills in what is not set')) + '">' + esc(o.looking ? t('Looking…') : t('Fill in from the picture')) + '</button></div>' : '') + '</details>';
  }

  // `on`: { set(spec, details), look(spec), opened(spec, open) }
  function wireDetails(root, on) {
    root.querySelectorAll('[data-details]').forEach(function (box) {
      var spec = box.dataset.details;
      function read() {
        var d = {};
        box.querySelectorAll('[data-detail]').forEach(function (sel) { if (sel.value && sel.value !== '*') { d[sel.dataset.detail] = sel.value; } });
        box.querySelectorAll('[data-detail-own]').forEach(function (el) { if (!el.classList.contains('hidden') && el.value.trim()) { d[el.dataset.detailOwn] = el.value.trim(); } });
        box.querySelector('.singer-details-say').textContent = detailsSay(d);
        on.set(spec, d);
      }
      box.addEventListener('toggle', function () { on.opened(spec, box.open); });
      box.querySelectorAll('[data-detail]').forEach(function (sel) {
        sel.addEventListener('change', function () {
          var own = box.querySelector('[data-detail-own="' + sel.dataset.detail + '"]');
          if (own) { own.classList.toggle('hidden', sel.value !== '*'); }
          if (sel.value === '*') { own.focus(); }
          read();
        });
      });
      box.querySelectorAll('[data-detail-own]').forEach(function (el) { el.addEventListener('input', read); });
      var look = box.querySelector('[data-detail-look]');
      if (look) { look.addEventListener('click', function () { on.look(spec); }); }
    });
  }

  // Gemma's answers go only where nothing was set
  function lookAtSinger(spec) {
    return runTask(base() + '/singer-details', { singer: spec === 'cover' ? '' : spec }).then(function (r) { return r.details || {}; });
  }

  function setDetails(s, spec, d) { s.ltx_details = Object.assign({}, s.ltx_details); s.ltx_details[spec] = d; }

  function guidedDetails(spec) {
    return detailsHtml({ s: A.settings, spec: spec, uploads: A.data.uploads, open: A.detailsOpen === (spec || 'cover'), look: A.data.ltx_enhancer, looking: Boolean(A.looking) });
  }

  function keepDetails(spec, d) {
    var s = A.settings, looks = function (x) { return JSON.stringify(Object.assign({}, x, { mood: '' }), DETAILS.map(function (k) { return k[0]; }).concat('more')); };
    var same = looks(detailsOf(s, spec, A.data.uploads)) === looks(d);      // a mood is not in the pictures drawn of them
    setDetails(s, spec, d);
    if (!same && spec === (s.ltx_singer || 'cover') && !s.ltx_treatment && (s.ltx_singer_angles || []).length) {      // drawn of them as they were
      s.ltx_singer_angles = ownPhotos(s);
      s.ltx_angles_for = '';
    }
    edited(false);
  }

  function renderSinger() { return singers().map(renderOneSinger).join(''); }

  function renderOneSinger(q, n) {
    var d = A.data, two = duet(), voice = voiceOf(n), off = A.drawing || q.describe.trim().length < 2 ? ' disabled' : '';
    var who = [['picture', t('A photo')]];
    if (d.can_draw_portrait) { who.push(['draw', t('Draw someone')]); }
    if (n && marked()) { who.push(['same', t('The same singer')]); } else if (!n) { who.push(['cover', t('As on the cover')], ['nobody', t('No one')]); }
    var head = !two || q.who === 'nobody' ? t('Who is singing?') : voice === 'male' ? t('Who sings the male lines?') : t('Who sings the female lines?');
    var several = !two;       // of two singers, one picture each
    var html = '<div class="art-group" data-singer-n="' + n + '"><div class="art-group-head">' + esc(head) + '</div>' + seg(n ? 'quick_who2' : 'quick_who', who, q.who);
    if (q.who === 'picture') {
      var others = n ? [] : q.photos;      // of the main one of two, those there are can be taken out again
      html += pictureList([q.singer].concat(others),
        '<button type="button" class="anim-pic sb-pic-add" data-quick-add title="' + esc(t('Add a photo')) + '" aria-label="' + esc(t('Add a photo')) + '">' + (A.uploading ? '…' : '+') + '</button>',
        function (spec) {
          var at = others.indexOf(spec), on = q.singer === spec || at >= 0, badge = '';
          if (q.singer === spec && others.length) { badge = '<span class="sb-angle-badge primary">1</span>'; }
          else if (at >= 0) {
            badge = '<button type="button" class="sb-angle-badge companion" data-quick-photo="' + esc(spec) + '" title="' + esc(t('Companion angle {n} (click to remove)', { n: at + 2 })) + '">' + (at + 2) + '</button>';
          } else if (several && q.singer && q.singer !== spec && q.photos.length < maxPhotos()) {
            badge = '<button type="button" class="sb-angle-badge add" data-quick-photo="' + esc(spec) + '" title="' + esc(q.photos.length || !d.add_singer ? t('Another picture of the same singer') : t('Another picture of the same singer, or a second singer')) + '">+</button>';
          }
          if (n && spec === quickNow().singer && quickNow().who === 'picture') { return ''; }      // they have the other lines
          return '<div class="sb-pic-wrap"><button type="button" class="anim-pic' + (on ? ' on' : '') + '" data-quick-singer="' + esc(spec) + '" aria-pressed="' + on + '">' +
            '<img src="' + esc(pictureUrl(spec)) + '" alt="" loading="lazy"></button>' + badge + '</div>';
        }, '', q.scope || (two ? 'take' : '')) +
        '<input type="file" class="hidden" accept="image/*"' + (several ? ' multiple' : '') + ' data-quick-file>' +
        (!q.singer ? '<p class="art-hint">' + esc(several ? t('Add a clear photo of a face, or several of the same person. Best from the waist up, facing the camera.') : t('Add or pick a clear photo of a face.')) + '</p>'
          : others.length ? '<p class="art-hint">' + esc(q.photos.length < maxPhotos() ? t('{n} pictures of the singer.', { n: q.photos.length + 1 }) : t('{n} pictures at most.', { n: maxPhotos() + 1 })) + '</p>' : '');
    } else if (q.who === 'draw') {
      html += '<textarea class="art-textarea' + (q.describe.length > 160 ? ' tall' : '') + '" rows="2" maxlength="1500" data-quick-describe placeholder="' +
        esc(voice === 'male' ? t('A man in his thirties, short dark hair, denim jacket') : t('A woman in her thirties, short dark hair, denim jacket')) + '">' + esc(q.describe) + '</textarea>' +
        '<div class="anim-story-row"><button type="button" class="ghost small" data-quick-draw' + off + '>' + esc(t('Draw')) + '</button>' +
        (d.enricher ? '<button type="button" class="ghost small" data-quick-enrich' + off +
          ' title="' + esc(t('{name} writes this out as a full description, to change as you like before drawing', { name: d.enricher.name })) + '">' + esc(t('Enrich with LLM')) + '</button>' : '') +
        (q.described && !A.drawing ? '<button type="button" class="link" data-quick-unenrich>' + esc(t('Undo')) + '</button>' : '') +
        '<span class="art-hint" data-quick-drawing>' + esc(A.drawing && A.drawingFor === n ? A.drawing : q.instead ? t('The external LLM could not be used, so Gemma wrote this.') : '') + '</span></div>';
    } else if (q.who === 'nobody') {
      html += '<p class="art-hint">' + esc(t('No one sings: scenes all the way through.')) + '</p>';
    } else if (q.who === 'cover' && d.cover_empty) {
      html += '<p class="art-hint">' + esc(t('Nobody is on this cover, so the singer is made up.')) + '</p>';
    }
    if (q.who === 'picture' && q.singer) { html += guidedDetails(q.singer); }
    else if (q.who === 'cover' && !d.cover_empty) { html += guidedDetails(''); }
    if (n && !marked()) {
      html += '<p class="art-hint">' + esc(t('Each line goes to the voice heard in it.')) + '</p>';
    } else if (n) {
      var together = d.pairs && !((quickNow().who === 'cover' && d.cover_empty) || madeUp(quickNow()));       // drawn into one picture from one of each
      html += '<p class="art-hint">' + esc(together ? t('Your lyrics mark who sings what. Where both sing, they are seen together.') : t('Your lyrics mark who sings what. Where both sing, they take turns.')) + '</p>';
    }
    var act = function (attr, label) { return '<button type="button" class="ghost small" ' + attr + '>' + esc(label) + '</button>'; };
    var acts = !two ? (d.add_singer && q.who !== 'nobody' ? act('data-singer-two="1"', t('Add a second singer')) : '')
      : !n ? '' : (d.add_singer !== undefined && q.who !== 'same' ? act('data-singer-swap', t('Swap voices')) : '') + (marked() ? '' : act('data-singer-two="0"', t('Remove')));
    if (acts) { html += '<div class="anim-story-row anim-duet-row">' + acts + '</div>'; }
    return html + '</div>';
  }

  // Who is seen between the singing shots goes by the look, and not all of them have the singer in their scenes
  function lookCast(q) {
    var cast = (A.data.look_cast || {})[q.look === 'keep' ? A.settings.ltx_look : q.look], two = duet() && Boolean(A.settings.ltx_singer_2);
    if (!cast || q.who === 'nobody' || A.data.is_instrumental) { return ''; }
    var said = cast === 'places' ? t('The scenes are places. Singers are only in the singing shots.')
      : cast === 'others' || (cast === 'pair' && !two) ? t('The story has its own characters. Singers are only in the singing shots.')
      : two ? t('Both singers are in the story too.') : t('Your singer is in the story too.');
    return said;
  }

  function renderLook(ctx) {
    var d = A.data, q = quickNow(), html = '';
    var looks = LOOKS.filter(function (l) { return d.looks.indexOf(l[0]) >= 0; });
    html += '<div class="art-group"><div class="art-group-head">' + esc(t('What should it look like?')) + '</div><div class="anim-looks">' +
      looks.map(function (l) {
        return '<button type="button" class="anim-look' + (q.look === l[0] ? ' on' : '') + '" data-quick-look="' + l[0] + '" aria-pressed="' + (q.look === l[0]) + '">' +
          '<span class="anim-look-art look-' + l[0] + '"' + (l[0] === 'cover' ? ' style="background-image:url(&quot;' + esc(ctx.coverUrl) + '&quot;)"' : '') + '></span>' +
          '<strong>' + esc(l[1]) + '</strong><small>' + esc(l[2]) + '</small></button>';
      }).join('') + '</div>' +
      (hasStory() && !A.settings.ltx_look
        ? '<button type="button" class="anim-look wide' + (q.look === 'keep' ? ' on' : '') + '" data-quick-look="keep" aria-pressed="' + (q.look === 'keep') + '">' +
          '<strong>' + esc(t('Keep the story I have')) + '</strong><small>' + esc((A.settings.ltx_prompt || '').trim().split('\n')[0].slice(0, 90)) + '</small></button>'
        : '') + '</div>' +
      '<div class="art-group"><div class="art-group-head">' + esc(t('What shape?')) + '</div>' +
        seg('format', [['landscape', t('Landscape')], ['vertical', t('Vertical')], ['square', t('Square')]], A.format) + '</div>';
    return html;
  }

  /* ------------------------------------------------------------ Guided: one step at a time

     The step shown follows from what there is: a story, its scenes drawn, a video.  A step is open once the one before
     it has something to show, going back to one changes nothing by itself, and only its own button does.  What was
     set in Full control and still counts is named on every step (renderChanged). */

  var STEPS = [['singer', t('Singer')], ['look', t('Look')], ['story', t('Story')], ['scenes', t('Scenes')], ['video', t('Video')]];

  function guided() { return !A.more; }

  function steps() { return STEPS.filter(function (x) { return x[0] !== 'singer' || !A.data.is_instrumental; }); }

  // Whether there is a story to read.  Opening the Storyboard with none keeps its usual choices, and those alone (how the
  // singer performs, who the scenes show) are not one: the Story step had empty boxes and no button to write it
  function hasStory() {
    var s = A.settings, b = s.ltx_board || {};
    if (!(s.ltx_prompt || '').trim()) { return false; }
    return Boolean(s.ltx_hand || s.ltx_look || !Object.keys(b).length || (b.place || '').trim() || (b.people || '').trim() || b.light ||
      (b.mood || []).length || (b.weather || []).length || (b.things || []).length ||
      Object.keys(b.sections || {}).some(function (c) { return (b.sections[c].text || '').trim(); }));
  }

  // The whole-song video of the shape chosen: its shots, its file, and whether they are from before the latest changes
  function film() {
    var d = A.data, name = A.format + '-full', ps = (d.parts || {})[name] || null;
    var rec = (d.renders || []).filter(function (r) { return r.name === name; })[0] || null;
    return { name: name, ps: ps, rec: rec, ready: Boolean(ps && ps.prepared), begun: Boolean(ps && ps.done > 0),
      old: Boolean((ps || rec) && (A.edited || (ps ? ps.stale : rec.stale_settings))) };
  }

  function anyVideo() {
    var d = A.data;
    return Boolean(film().begun || (d.renders || []).length || d.preview || Object.keys(d.versions || {}).some(function (n) { return d.versions[n].length; }));
  }

  function canGo(step) {
    if (step === 'story') { return hasStory() || (A.step === 'story' && A.mine); }      // not away from one being emptied to write another
    if (step === 'scenes') { return film().ready; }
    return step === 'video' ? anyVideo() : true;
  }

  function firstStep() {
    var f = film();
    if (f.ps && f.ps.new_story && hasStory()) { return 'story'; }
    if (f.ready) { return 'scenes'; }
    return anyVideo() ? 'video' : hasStory() ? 'story' : steps()[0][0];
  }

  // The step a job is the work of; '' for the Storyboard's own jobs
  function jobStep() {
    var j = A.data && A.data.job;
    if (!jobLive() || j.task) { return ''; }
    if (j.prepare) { return j.stop_at === 'story' ? 'story' : 'scenes'; }
    var ps = j.edit && A.data.parts && A.data.parts[j.edit.name];
    return ps && ps.prepared ? 'scenes' : 'video';
  }

  function stepNow() {
    if (!A.data || !A.settings) { return ''; }
    var busy = jobStep();
    if (busy) { return busy; }
    if (!A.step || !canGo(A.step) || (A.step === 'singer' && A.data.is_instrumental)) { A.step = firstStep(); }
    return A.step;
  }

  function goTo(step) {
    if (stepNow() === 'singer') { useSinger(); }
    A.quick = null;          // a look picked and not used is not kept
    A.step = step;
    A.error = '';
    A.playingPart = null;
    A.playingVersion = null;
    A.shotsSig = '';
    repaint();
  }

  // What the stage has on it in Guided: the scenes, the video, or nothing but the cover
  function setStage() {
    if (!guided() || !A.data || !A.settings) { return true; }
    var step = stepNow(), f = film();
    if (step === 'scenes') { A.scenes = f.ready ? f.name : null; return true; }
    A.scenes = null;
    return step === 'video';
  }

  function savedWho() {
    var s = A.settings;
    return A.data.is_instrumental || s.ltx_cutaways === 'all' ? 'nobody' : (s.ltx_singer ? 'picture' : 'cover');
  }

  // The answer to "Who is singing?" is kept as soon as the step is left
  function useSinger() {
    var q = quickNow(), s = A.settings;
    if (A.data.is_instrumental || !singerReady()) { return; }
    A.answered = true;
    var singer = q.who === 'picture' ? q.singer : q.who === 'cover' ? '' : (s.ltx_singer || '');
    var voice = duet() ? q.voice : '';
    var second = q.who === 'nobody' ? s.ltx_singer_2 || '' : !duet() ? '' : q.second.who === 'picture' && q.second.singer !== singer ? q.second.singer : '';
    var nobody = q.who === 'nobody';
    var photos = (q.who === 'picture' ? q.photos : singer === (s.ltx_singer || '') ? ownPhotos(s) : [])
      .filter(function (p) { return p !== singer && p !== second; });
    var same = photos.join() === ownPhotos(s).join();
    if (singer === (s.ltx_singer || '') && same && second === (s.ltx_singer_2 || '') && voice === (s.ltx_voice || '') && nobody === (s.ltx_cutaways === 'all')) { return; }
    if (singer !== (s.ltx_singer || '')) {
      s.ltx_singer = singer;
      same = false;
      if (s.ltx_board && s.ltx_board.looks) { s.ltx_board.looks = ''; }      // it says what the last one looks like
    }
    if (!same) {
      s.ltx_singer_photos = photos;
      s.ltx_singer_angles = second && !s.ltx_treatment ? [] : photos.slice();      // two singers with no look are drawn into one place
      s.ltx_angles_for = '';
    }
    s.ltx_voice = voice;
    if (second !== (s.ltx_singer_2 || '')) {
      s.ltx_singer_2 = second;
      if (!s.ltx_treatment) { s.ltx_singer_angles = []; }      // drawn again with the other one, in the same place
    }
    if (nobody !== (s.ltx_cutaways === 'all')) {
      s.ltx_cutaways = nobody ? 'all' : usual('ltx_cutaways');
      s.ltx_director_cuts = {};
    }
    edited(true);
  }

  // The story, or what it goes by, was changed: the text the video follows is written again from it, by the app
  function edited(story) {
    A.edited = true;
    A.storyEdited = A.storyEdited || Boolean(story);
    saveSoon();
    paintSteps();
  }

  function renderMode() {
    return '<div class="anim-mode-bar"><div class="art-seg-pill compact anim-seg anim-mode" role="group" aria-label="' + esc(t('How to make it')) + '">' +
      [[false, t('Guided')], [true, t('Full control')]].map(function (o) {
        return '<button type="button" class="art-seg-btn' + (A.more === o[0] ? ' active' : '') + '" data-anim-mode="' + (o[0] ? 'full' : 'guided') + '" aria-pressed="' + (A.more === o[0]) + '">' + esc(o[1]) + '</button>';
      }).join('') + '</div></div>';
  }

  function renderSteps() {
    var now = stepNow(), busy = jobStep(), f = film();
    var done = { singer: hasStory(), look: hasStory(), story: Boolean(f.ready || f.begun || f.rec) && !f.old,
      scenes: (f.begun || Boolean(f.rec && !f.ready)) && !f.old, video: Boolean(f.rec && !f.ready && !(f.ps && (f.ps.resumable || f.ps.can_upgrade))) && !f.old };
    return steps().map(function (x, i) {
      var id = x[0], open = busy ? id === busy : canGo(id);
      var old = f.old && !busy && (id === 'scenes' ? f.ready || f.begun : id === 'video' && (f.begun || f.rec));
      var why = old ? t('From before your changes') : id === 'scenes' && f.begun ? t('Its scenes are shots now: change them under Video') : '';
      return '<li class="anim-step' + (id === now ? ' now' : '') + (done[id] ? ' done' : '') + (old ? ' old' : '') + '">' +
        '<button type="button" data-anim-step="' + id + '"' + (open ? '' : ' disabled') + (id === now ? ' aria-current="step"' : '') + (why ? ' title="' + esc(why) + '"' : '') + '>' +
          '<span class="anim-step-n" aria-hidden="true">' + (done[id] && id !== now ? '✓' : i + 1) + '</span>' + esc(x[1]) + '</button></li>';
    }).join('');
  }

  // By themselves, so a box being typed in is left alone
  function paintSteps() {
    var el = document.querySelector('.anim-steps');
    if (el && guided() && A.data && A.settings) { el.innerHTML = renderSteps(); }
  }

  // What a setting is when it is left alone: what the story's look sets, or the app's own
  function usual(key) {
    var look = (A.data.look_settings || {})[A.settings.ltx_look] || {};
    return look[key] != null ? look[key] : (A.data.defaults || {})[key];
  }

  function named(options, v) { var hit = options.filter(function (o) { return o[0] === v; })[0]; return hit ? hit[1] : String(v); }

  // Everything set in Full control or the Storyboard that is not as usual: [key, what to call it]
  function changedList() {
    var s = A.settings, out = [], inst = A.data.is_instrumental, shots = Object.keys(s.ltx_overrides || {}).length, pics = Object.keys(s.ltx_section_pics || {}).length;
    if (s.ltx_quality !== usual('ltx_quality') && !(s.ltx_quality === 'draft' && guided() && A.data.render_quality)) { out.push(['ltx_quality', t('Quality') + ': ' + named(LTX_QUALITIES, s.ltx_quality)]); }
    if (s.ltx_pacing !== usual('ltx_pacing')) { out.push(['ltx_pacing', t('Pacing') + ': ' + named(LTX_PACINGS, s.ltx_pacing)]); }
    if (!inst && s.ltx_cutaways !== 'all' && s.ltx_cutaways !== usual('ltx_cutaways')) { out.push(['ltx_cutaways', t('Scenes without the singer') + ': ' + named(LTX_CUTAWAYS, s.ltx_cutaways)]); }
    if (s.ltx_transition !== usual('ltx_transition')) { out.push(['ltx_transition', t('Between scenes') + ': ' + named(LTX_TRANSITIONS, s.ltx_transition)]); }
    if (!inst && s.ltx_vocal_audio === false) { out.push(['ltx_vocal_audio', t('Isolated vocal: off')]); }
    if (!inst && s.ltx_words === false) { out.push(['ltx_words', t('Sung words: off')]); }
    if (s.ltx_auto_shots === false) { out.push(['ltx_auto_shots', t('A different scene in every shot: off')]); }
    if (s.ltx_grain) { out.push(['ltx_grain', t('Film grain: on')]); }
    if (s.ltx_enhance) { out.push(['ltx_enhance', t('Prompt enhancer: on')]); }
    if (s.ltx_rhythm_seed) { out.push(['ltx_rhythm_seed', t('Shuffled cuts')]); }
    if (shots) { out.push(['ltx_overrides', tn(shots, '{n} shot set by hand', '{n} shots set by hand')]); }
    if (pics) { out.push(['ltx_section_pics', tn(pics, '{n} scene picture chosen', '{n} scene pictures chosen')]); }
    if (s.ltx_hand) { out.push(['ltx_hand', t('Story edited as text')]); }
    if (s.ltx_singer_2 && !guided() && duet()) { out.push(['ltx_singer_2', t('Two singers')]); }      // Guided asks for them itself
    return out;
  }

  function renderChanged() {
    var list = changedList();
    if (!list.length) { return guided() ? '' : '<p class="art-hint">' + esc(t('Every setting is as usual.')) + '</p>'; }
    return '<div class="anim-changed"><span>' + esc(guided() ? t('Set in Full control:') : t('Changed:')) + '</span>' +
      list.map(function (x) {
        return '<button type="button" class="anim-chip" data-anim-reset="' + x[0] + '" title="' + esc(t('Put it back as usual')) + '"' + (jobLive() ? ' disabled' : '') + '>' + esc(x[1]) + ' <span aria-hidden="true">&times;</span></button>';
      }).join('') +
      (list.length > 1 ? '<button type="button" class="link" data-anim-reset="all"' + (jobLive() ? ' disabled' : '') + '>' + esc(t('Reset all')) + '</button>' : '') + '</div>';
  }

  function resetChanged(key) {
    var keys = key === 'all' ? changedList().map(function (x) { return x[0]; }) : [key];
    var typed = keys.filter(function (k) { return k === 'ltx_overrides' || k === 'ltx_section_pics' || k === 'ltx_hand'; }).length;
    (typed ? ask({ title: t('Put it back as usual?'), message: t('What you wrote or chose there is lost. Videos already made are kept.'), confirmText: t('Reset'), danger: true }) : Promise.resolve(true))
      .then(function (yes) {
        if (!yes) { return; }
        var s = A.settings;
        keys.forEach(function (k) {
          s[k] = k === 'ltx_overrides' || k === 'ltx_section_pics' ? {} : k === 'ltx_pacing' || k === 'ltx_cutaways' || k === 'ltx_transition' ? usual(k) : (A.data.defaults || {})[k];
          if (k === 'ltx_cutaways') { s.ltx_director_cuts = {}; }
          if (k === 'ltx_section_pics') {
            Object.keys((s.ltx_board || {}).sections || {}).forEach(function (cue) { delete s.ltx_board.sections[cue].picture; });
          }
        });
        edited(keys.indexOf('ltx_hand') >= 0);
        refreshEstimate();
        repaint();
      });
  }

  function renderGuided(ctx) {
    var step = stepNow(), busy = jobStep(), html = '<ol class="anim-steps">' + renderSteps() + '</ol>' + renderChanged();
    if (step === 'singer') { return html + renderSinger(); }
    if (step === 'look') { return html + renderLook(ctx); }
    if (step === 'story') { return html + (busy ? hint(t('Writing the story. Then you can read it and change anything.')) : renderStory()); }
    if (step === 'scenes') { return html + renderScenes(busy); }
    return html + renderVideoStep(busy) + renderVideos();
  }

  function hint(text) { return '<p class="art-hint">' + esc(text) + '</p>'; }

  function renderScenes(busy) {
    var f = film(), ps = f.ps;
    if (busy && A.data.job.edit) { return hint(t('Changing the scene…')); }
    if (busy) { return hint(t('Drawing a picture for every scene. Then you can look them over before the video is made.')); }
    return '<div class="art-group"><div class="art-group-head">' + esc(tn(ps.total, '{n} scene', '{n} scenes')) + '</div>' +
      hint(t('Look them over. Click one to draw it again or change what happens in it.')) +
      (f.old ? '<p class="art-notice-inline">' + esc(t('These scenes are from before your changes.')) + '</p>' : '') + '</div>';
  }

  function renderVideoStep(busy) {
    var f = film(), ps = f.ps, says;
    if (busy) { return hint(A.data.job.preview ? '' : t('You can watch each shot as soon as it is made.')); }
    if (f.ready && f.rec) { says = t('This is the last video. New scenes are waiting under Scenes.'); }
    else if (ps && ps.done && ps.done < ps.total) { says = t('Not finished yet. The shots made so far can be watched and changed.'); }
    else if (unjoined(ps)) { says = t('Change as many shots as you like, then put the video together once.'); }
    else if (ps && ps.can_upgrade) { says = t('This is a draft. Click any shot to change it, then finish it in high quality.'); }
    else if (ps && ps.done) { says = t('Your video is ready. Click any shot to change it.'); }
    return (says ? hint(says) : '') + (f.old && !f.ready ? '<p class="art-notice-inline">' + esc(t('This video is from before your changes. Draw the scenes again to use them.')) + '</p>' : '');
  }

  function renderStory() {
    var s = A.settings, secs = (s.ltx_board && s.ltx_board.sections) || {};
    var html = (A.note ? '<p class="art-notice-inline">' + esc(tr(A.note)) + '</p>' : '');
    if (s.ltx_hand || !s.ltx_board || !Object.keys(s.ltx_board).length) {
      return html + '<div class="art-group"><textarea class="art-textarea" rows="16" maxlength="8000" data-story-text aria-label="' + esc(t('The story')) + '">' + esc(s.ltx_prompt || '') + '</textarea></div>';
    }
    var cues = (A.data.cues || []).slice();
    Object.keys(secs).forEach(function (c) { if (cues.indexOf(c) < 0) { cues.push(c); } });
    function box(label, attr, value, max) {
      return '<label class="anim-story"><span>' + esc(label) + '</span><textarea class="art-textarea" rows="' + Math.max(2, Math.min(5, Math.ceil(value.length / 48))) + '" maxlength="' + max + '" ' + attr + '>' + esc(value) + '</textarea></label>';
    }
    return html + '<div class="art-group">' + hint(t('Change anything you like. Each scene is drawn from this.')) +
      box(t('Where it is'), 'data-story-place', s.ltx_board.place || '', 600) +
      (s.ltx_treatment ? box(t('The people in it'), 'data-story-people', s.ltx_board.people || '', 400) : '') +
      cues.map(function (c) { return box(c, 'data-story-cue="' + esc(c) + '"', (secs[c] || {}).text || '', 600); }).join('') + '</div>';
  }

  function wireGuided(body) {
    body.querySelectorAll('[data-anim-mode]').forEach(function (b) {
      b.addEventListener('click', function () {
        var full = b.dataset.animMode === 'full';
        if (full === A.more) { return; }
        if (full) {
          A.left = A.data ? stepNow() : '';
          if (A.left === 'singer') { useSinger(); }
        } else {      // on from what there is now, or with no story yet, where it was left
          A.step = A.data && A.settings && firstStep() === steps()[0][0] && A.left === 'look' ? 'look' : null;
        }
        A.more = full;
        try { localStorage.setItem('yeufonic-video-more', full ? '1' : '0'); } catch (e) { /* asked again next time */ }
        A.quick = null;
        A.scenes = film().ready && full ? film().name : null;
        A.playingPart = null;
        A.shotsSig = '';
        repaint();
        // it can be pressed from far down the one: the other is read from its top
        [body, body.closest('.art-workspace')].forEach(function (el) { if (el) { el.scrollTop = 0; } });
      });
    });
    var bar = body.querySelector('.anim-steps');
    if (bar) {
      bar.addEventListener('click', function (e) {
        var b = e.target.closest('[data-anim-step]');
        if (b && !b.disabled && b.dataset.animStep !== stepNow()) { goTo(b.dataset.animStep); }
      });
    }
    body.querySelectorAll('[data-anim-reset]').forEach(function (b) {
      b.addEventListener('click', function () { resetChanged(b.dataset.animReset); });
    });
    var place = body.querySelector('[data-story-place]'), text = body.querySelector('[data-story-text]');
    if (place) { place.addEventListener('input', function () { A.settings.ltx_board.place = place.value; A.mine = true; edited(true); repaintFoot(); }); }
    var people = body.querySelector('[data-story-people]');
    if (people) { people.addEventListener('input', function () { A.settings.ltx_board.people = people.value; A.mine = true; edited(true); repaintFoot(); }); }
    if (text) { text.addEventListener('input', function () { A.settings.ltx_prompt = text.value; A.settings.ltx_hand = true; A.mine = true; edited(false); repaintFoot(); }); }
    body.querySelectorAll('[data-story-cue]').forEach(function (ta) {
      ta.addEventListener('input', function () {
        var b = A.settings.ltx_board, cue = ta.dataset.storyCue;
        if (!b.sections) { b.sections = {}; }
        b.sections[cue] = Object.assign({ camera: 'auto', 'new': false }, b.sections[cue], { text: ta.value });
        A.mine = true;
        edited(true);
        repaintFoot();
      });
    });
    body.querySelectorAll('[data-quick-draw]').forEach(function (b) { b.addEventListener('click', function () { drawSinger(singerOf(b)); }); });
    body.querySelectorAll('[data-quick-enrich]').forEach(function (b) { b.addEventListener('click', function () { enrichSinger(singerOf(b)); }); });
    body.querySelectorAll('[data-quick-unenrich]').forEach(function (b) {
      b.addEventListener('click', function () { var q = singerOf(b); q.describe = q.described; q.described = ''; q.instead = false; repaint(); });
    });
  }

  // A job on the words about a singer: what it is doing shows beside the buttons
  function singerTask(q, path, body, done) {
    var takeId = A.takeId, n = Math.max(0, singers().indexOf(q));
    A.drawingFor = n;
    A.drawing = t('Working');
    A.error = '';
    repaint();
    runTask(path, body, function (job) {
      var says = job.state === 'queued' ? t('Waiting for the GPU') : tr(job.stage || '') || t('Working');
      if (A.takeId !== takeId || says === A.drawing) { return; }
      A.drawing = says;
      var el = document.querySelector('[data-singer-n="' + n + '"] [data-quick-drawing]');
      if (el) { el.textContent = says; }
    }).then(done).catch(function (err) { if (A.takeId === takeId) { A.error = tr(err.message); } })
      .then(function () { if (A.takeId === takeId) { A.drawing = ''; repaint(); } });
  }

  function enrichSinger(q) {
    var words = q.describe.trim();
    if (A.drawing || words.length < 2) { return; }
    singerTask(q, '/api/art/uploads/enrich', { prompt: words, take_id: A.takeId }, function (r) {
      q.described = words;
      q.describe = r.prompt;
      q.instead = Boolean(r.instead);
    });
  }

  function drawSinger(q) {
    var takeId = A.takeId, words = q.describe.trim();
    if (A.drawing || words.length < 2) { return; }
    singerTask(q, '/api/art/uploads/generate', { prompt: words, take_id: takeId, kind: 'portrait' }, function (r) {
      return api('/api/art/uploads').then(function (got) {
        if (A.takeId !== takeId || !A.data) { return; }
        A.data.uploads = got.items || [];
        q.who = 'picture';
        q.photos = [];
        q.singer = 'u:' + r.id;       // the words stay, to change and draw again
      });
    });
  }

  // The step starts on Draw someone where nobody is on the cover.  Left empty, they are made up when the story is written,
  // as with As on the cover: the box above a second singer's was easily missed, and the step could not be left.
  function madeUp(q) { return q === A.quick && q.who === 'draw' && !q.singer && !q.describe.trim() && Boolean(A.data.cover_empty); }

  function unanswered(q) { return q.who === 'picture' ? !q.singer : q.who === 'draw' && !madeUp(q); }

  function singerReady() { return A.data.is_instrumental || !singers().some(unanswered); }

  // What the singer step still needs, beside its button while that is off, or who is made up
  function singerNeeds() {
    var who = singers(), at = who.map(unanswered).indexOf(true);
    if (A.data.is_instrumental) { return ''; }
    if (at < 0) { return who.some(madeUp) ? t('Nobody is on this cover, so the singer is made up.') : ''; }
    if (who.length > 1 && !(who[at].who === 'draw' && who[at].describe.trim())) { return voiceOf(at) === 'male' ? t('Pick a picture for the male lines.') : t('Pick a picture for the female lines.'); }
    return who[at].who === 'draw' ? t('Draw the singer first.') : t('Pick a picture of the singer.');
  }

  // The look the story there is was written for, while that is the one picked
  function sameLook() { var q = quickNow(); return hasStory() && (q.look === 'keep' || q.look === A.settings.ltx_look); }

  // The story there is was written for one singer, by a look whose story is about its singers when there are two
  function storyForOne() {
    var s = A.settings, cast = (A.data.look_cast || {})[s.ltx_look];
    return Boolean((cast === 'pair' || cast === 'singer') && s.ltx_singer_2 && duet() && savedWho() !== 'nobody' && hasStory() &&
      !s.ltx_told_two && !/\b(?:fe)?male singer\b/i.test(s.ltx_prompt));
  }

  // The step's buttons: { say, main: [act, text], side: [act, text] }
  function guidedButtons() {
    var step = stepNow(), f = film(), ps = f.ps, time;
    var kept = f.begun || f.rec ? t('The video you have is kept.') : '';
    if (step === 'singer') { return { main: ['go-look', t('Next: the look')], off: !singerReady(), say: singerNeeds() }; }
    if (step === 'look') {      // said beside the button: under the looks it was out of sight
      return sameLook() ? { main: ['go-story', t('Next: the story')], say: storyForOne() ? t('This story was written for one singer.') : lookCast(quickNow()) } :
        { main: ['write', t('Write the story')], say: [lookCast(quickNow()), hasStory() ? t('A new look writes a new story in place of this one.') + (kept ? ' ' + kept : '') : ''].filter(Boolean).join(' ') };
    }
    if (step === 'story') {
      var side = A.settings.ltx_look ? ['write', t('Write another')] : null;
      if (storyForOne()) {
        return { main: side, side: f.ready && !f.old ? ['go-scenes', t('Next: the scenes')] : ['draw', t('Draw the scenes')],
          say: t('This story was written for one singer. Write another to have both of them in it.') + (kept ? ' ' + kept : '') };
      }
      return f.ready && !f.old ? { main: ['go-scenes', t('Next: the scenes')], side: side } :
        { main: ['draw', t('Draw the scenes')], side: side, say: kept };
    }
    if (step === 'scenes') {
      time = about(leftOf(ps));
      var make = ['resume', ps.quality === 'draft' && !A.data.render_quality ? t('Make a draft') : t('Make the video')];
      var say = time ? t('{n} shots, about {time}', { n: ps.total, time: time }) : '';
      return f.old ? { main: ['draw', t('Draw them again')], side: ['resume', t('Use them anyway')], say: say } :
        { main: make, side: ['draw', t('Draw them again')], say: say };
    }
    if (unjoined(ps)) {
      return { main: ps.can_upgrade ? ['upgrade', t('Finish in high quality')] : ['resume', t('Put it together')],
        side: ps.can_upgrade ? ['resume', t('Put it together')] : ['go-start', t('Start another')], say: behindSays(ps) };
    }
    if (ps && ps.resumable && ps.done > 0) {
      return { main: ['resume', t('Carry on')], side: ['discard-parts', t('Discard')], say: t('{done} of {total} shots made', { done: ps.done, total: ps.total }) };
    }
    if (ps && ps.can_upgrade) {
      time = about(ps.upgrade_left);
      return { main: ['upgrade', t('Finish in high quality')], side: ['go-start', t('Start another')],
        say: ps.hq_done > 0 ? t('{done} of {total} shots finished', { done: ps.hq_done, total: ps.total }) : (time ? t('Happy with it? About {time} more', { time: time }) : '') };
    }
    if (f.old && !f.ready && hasStory()) { return { main: ['draw', t('Draw the scenes')], side: ['go-start', t('Start another')], say: kept }; }
    return f.ready ? { main: ['go-scenes', t('Go to the scenes')] } : { main: ['go-start', t('Start another')], say: kept };
  }

  function paintGuidedButtons(can) {
    var b = guidedButtons(), name = esc(film().name);
    function button(x, cls, off) {
      var moves = x[0].indexOf('go-') === 0;
      return '<button type="button" class="' + cls + '" data-anim-act="' + x[0] + '" data-name="' + name + '"' + ((moves ? !jobLive() : can) && !off ? '' : ' disabled') + '>' + esc(x[1]) + '</button>';
    }
    return (b.say ? '<div class="art-foot-hint">' + esc(b.say) + '</div>' : '') +
      '<div class="anim-foot-row' + (b.side ? '' : ' one') + '">' + (b.side ? button(b.side, 'ghost') : '') + button(b.main, 'primary art-generate-btn', b.off) + '</div>';
  }

  /* Everything the video model can be told: Full control. */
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
    var curQ = s.ltx_quality || 'standard';
    html += '<div class="art-field"><label>' + esc(t('Quality')) + '</label>' + seg('ltx_quality', d.best_quality ? LTX_QUALITIES : LTX_QUALITIES.slice(0, 2), curQ) + '</div>';
    if (curQ === 'draft') {
      html += '<p class="art-hint">' + esc(t('Small and quick, to judge the shots. Change any, then finish the same video in high quality.')) + '</p>';
    } else if (curQ === 'large') {
      html += '<p class="art-hint">' + esc(t('More detail, in faces above all. It takes longer.')) +
        (d.best_fits ? '' : ' ' + esc(t('It needs a graphics card with 16 GB, and this one may not have enough memory.'))) + '</p>';
    }
    if ('ltx_grain' in (d.defaults || {})) {
      html += toggle('data-anim-grain', t('Film grain'), t('A light grain over the whole video, like film.'), s.ltx_grain) +
        (s.ltx_grain ? '<p class="art-hint">' + esc(t('The file is several times larger, and the video takes longer to make.')) + '</p>' : '');
    }
    html += '<div class="art-field"><label>' + esc(t('Pacing')) + '</label>' + seg('ltx_pacing', LTX_PACINGS, s.ltx_pacing || 'balanced') + '</div>';
    if (!d.is_instrumental) {
      html += '<div class="art-field"><label>' + esc(t('Scenes without the singer')) + '</label>' +
        seg('ltx_cutaways', LTX_CUTAWAYS, s.ltx_cutaways || 'some') + '</div>';
    }
    html += '<div class="art-field"><label for="anim-ltx-transition">' + esc(t('Between scenes')) + '</label>' +
      '<select id="anim-ltx-transition">' + LTX_TRANSITIONS.map(function (o) {
        return '<option value="' + o[0] + '"' + ((s.ltx_transition || 'cut') === o[0] ? ' selected' : '') + '>' + esc(o[1]) + '</option>';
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

  var SHAPES = { square: t('Square'), vertical: t('Vertical'), landscape: t('Landscape') };

  function videoTitle(format, length, seconds) {
    return (SHAPES[format] || format || '') + ' · ' + (length === 'clip' ? t('{n} s clip', { n: Math.round(seconds || 0) }) : t('whole song'));
  }

  function draftTag() { return ' <span class="anim-shot-tag anim-shot-tag-draft">' + esc(t('Draft')) + '</span>'; }

  // Every video of the take, newest first (an app not started again yet has the ones in use and the earlier ones apart)
  function films() {
    var d = A.data || {}, old = d.versions || {};
    if (d.films) { return d.films; }
    var out = (d.renders || []).map(function (r) { return Object.assign({ id: '' }, r); });
    Object.keys(old).forEach(function (name) {
      old[name].forEach(function (v) {
        if (v.current && out.some(function (f) { return f.name === name && !f.id; })) { return; }
        out.push(Object.assign({ name: name, format: name.split('-')[0], length: name.split('-')[1], bytes: v.has_video ? 1 : 0 }, v));
      });
    });
    return out.sort(function (a, b) { return b.made - a.made; });
  }

  function size(bytes) { return window.sizeText ? window.sizeText(bytes) : ''; }

  function renderVideos() {
    var list = films(), live = jobLive();
    if (live) { list = list.filter(function (f) { return f.id !== 'new'; }); }      // the one being made says so itself
    if (!list.length) { return ''; }
    return '<div class="art-group">' +
      '<div class="art-group-head">' + esc(t('Videos')) + '</div><div class="anim-videos">' +
      list.map(function (f) {
        var r = f.id ? null : ((A.data.renders || []).filter(function (x) { return x.name === f.name; })[0] || null);
        var ps = r && A.data.parts && A.data.parts[f.name], pv = A.playingVersion;
        var on = f.id ? pv && pv.name === f.name && pv.id === f.id : A.playing === f.name && !pv;
        var several = list.some(function (x) { return x !== f && x.name === f.name && x.bytes; });
        var ids = ' data-name="' + esc(f.name) + '" data-id="' + esc(f.id) + '"', off = live ? ' disabled' : '';
        var stale = !r ? '' : r.stale_picture ? t('the cover has changed since') : (r.stale_settings ? t('the settings have changed since') : ps && ps.behind ? t('without your latest changes') : '');
        var name = esc(videoTitle(f.format, f.length, f.seconds)), says = [esc(when(f.made))];
        // the one set aside for new shots that were not made yet can still be gone back to
        var its = r ? ((A.data.versions || {})[f.name] || []).filter(function (v) { return v.current; })[0] : null;
        if (f.shots && f.done < f.shots) { says.push(esc(t('{done} of {total} shots made', { done: f.done, total: f.shots }))); }
        if (f.bytes > 1) { says.push(esc(size(f.bytes))); }
        if (stale) { says.push('<em>' + esc(stale) + '</em>'); }
        return '<div class="anim-video' + (on ? ' playing' : '') + '">' +
          '<div class="anim-video-title">' + (f.bytes ? '<button type="button" class="link anim-video-name"' + (f.id ? ' data-ver-play' + ids : ' data-anim-play="' + esc(f.name) + '"') + '>' + name + '</button>'
            : '<span class="anim-video-name">' + name + '</span>') +
            (r && several ? '<span class="anim-shot-tag" title="' + esc(t('The one the card, the Visualizer and Save use')) + '">' + esc(t('In use')) + '</span>' : '') +
            (f.quality === 'draft' || (ps && ps.can_upgrade) ? draftTag() : '') + '</div>' +
          '<span class="anim-video-meta">' + says.join(' · ') +
            (f.shot_bytes ? '<br>' + esc(t('Its shots: {size}', { size: size(f.shot_bytes) })) + (f.bytes ? ' · <button type="button" class="link" data-film-shots' + ids + off +
              ' title="' + esc(t('The video stays. Its shots can no longer be changed one by one')) + '">' + esc(t('Remove')) + '</button>' : '') : '') + '</span>' +
          '<span class="anim-video-acts">' +
            (its || (f.id && f.id !== 'new') ? '<button type="button" class="ghost small" data-ver-back data-name="' + esc(f.name) + '" data-id="' + esc(its ? its.id : f.id) + '"' + off +
              ' title="' + esc(its ? t('Go back to this video, in place of the new one') : t('Make it the one the card, the Visualizer and Save use. The other stays here')) + '">' +
              esc(its || !f.bytes ? t('Bring back') : t('Use this')) + '</button>' : '') +
            (f.bytes ? '<a class="ghost small"' + ' data-anim-download="' + esc(f.name + (f.id ? '/' + f.id : '')) + '"' + ' href="' + base() + (f.id ? '/versions' : '') + '/' + encodeURIComponent(f.name) +
              (f.id ? '/' + encodeURIComponent(f.id) : '') + '.mp4?download=1&v=' + f.v + '" download>' + esc(t('Download')) + '</a>' : '') +
            '<button type="button" class="ghost small" data-film-del' + ids + off + ' title="' + esc(t('Delete this video')) + '" aria-label="' + esc(t('Delete this video')) + '">&times;</button>' +
          '</span></div>';
      }).join('') + '</div></div>';
  }

  function wireTab(body) {
    body.querySelectorAll('[data-anim-seg]').forEach(function (group) {
      group.addEventListener('click', function (e) {
        var b = e.target.closest('button[data-v]');
        if (!b) { return; }
        var name = group.dataset.animSeg, v = b.dataset.v;
        if (name === 'format') { A.format = v; A.formatPicked = true; }
        else if (name === 'quick_who') { quickNow().who = v; }
        else if (name === 'quick_who2') { quickNow().second.who = v; }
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
    var autoShotsBox = body.querySelector('[data-anim-autoshots]');
    if (autoShotsBox) { autoShotsBox.addEventListener('change', function () { A.settings.ltx_auto_shots = autoShotsBox.checked; saveSoon(); repaint(); }); }
    var grainBox = body.querySelector('[data-anim-grain]');
    if (grainBox) { grainBox.addEventListener('change', function () { A.settings.ltx_grain = grainBox.checked; saveSoon(); repaint(); }); }
    var enhanceBox = body.querySelector('[data-anim-enhance]');
    if (enhanceBox) { enhanceBox.addEventListener('change', function () { A.settings.ltx_enhance = enhanceBox.checked; saveSoon(); refreshEstimate(); repaint(); }); }
    var vocalBox = body.querySelector('[data-anim-vocal]');
    if (vocalBox) { vocalBox.addEventListener('change', function () { A.settings.ltx_vocal_audio = vocalBox.checked; saveSoon(); repaint(); }); }
    var wordsBox = body.querySelector('[data-anim-words]');
    if (wordsBox) { wordsBox.addEventListener('change', function () { A.settings.ltx_words = wordsBox.checked; saveSoon(); repaint(); }); }
    var transition = body.querySelector('#anim-ltx-transition');
    if (transition) { transition.addEventListener('change', function () { A.settings.ltx_transition = transition.value; saveSoon(); repaint(); }); }
    var advanced = body.querySelector('.anim-advanced');
    if (advanced) { advanced.addEventListener('toggle', function () { A.advanced = advanced.open; }); }
    wireGuided(body);
    wireQuick(body);
    var boardBtn = body.querySelector('[data-anim-board]');
    if (boardBtn) { boardBtn.addEventListener('click', openBoard); }
    var start = body.querySelector('#anim-clip-start');
    if (start) { start.addEventListener('input', function () { A.clipStart = start.value; }); }
    body.querySelectorAll('[data-anim-play]').forEach(function (b) {
      b.addEventListener('click', function () { show(b.dataset.animPlay); });
    });
    body.querySelectorAll('[data-ver-play]').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = version(b.dataset.name, b.dataset.id);
        show(null);
        A.playingVersion = { name: b.dataset.name, id: b.dataset.id, v: v ? v.v : 0, format: b.dataset.name.split('-')[0],
          start: v ? v.start : 0, seconds: v ? v.seconds : 0 };
        repaint();
      });
    });
    body.querySelectorAll('[data-ver-back]').forEach(function (b) {
      b.addEventListener('click', function () {
        post(base() + '/versions/' + encodeURIComponent(b.dataset.name) + '/' + encodeURIComponent(b.dataset.id) + '/restore')
          .then(function () { show(b.dataset.name); load(A.takeId); if (window.loadTakes) { window.loadTakes(); } }).catch(failed);
      });
    });
    body.querySelectorAll('[data-film-del]').forEach(function (b) {
      b.addEventListener('click', function () { deleteVideo(b.dataset.name, b.dataset.id); });
    });
    body.querySelectorAll('[data-film-shots]').forEach(function (b) {
      b.addEventListener('click', function () { deleteVideo(b.dataset.name, b.dataset.id, true); });
    });
  }

  function failed(err) { A.error = tr(err.message || String(err)); repaint(); }

  function version(name, id) {
    return ((A.data.versions || {})[name] || []).filter(function (v) { return v.id === id; })[0];
  }

  // Put a video on the stage
  function show(name) {
    stopHearing(true);
    A.playing = name;
    A.playingPart = null;
    A.playingVersion = null;
    A.scenes = null;
    A.shotsSig = '';
    repaint();
  }

  // One video of the take (`id` as films() gives it), or only the shots it was made from
  function deleteVideo(name, id, shots) {
    var path = base() + (id === 'new' ? '/parts/' : id ? '/versions/' : '/') + encodeURIComponent(name) + (id && id !== 'new' ? '/' + encodeURIComponent(id) : '');
    ask(shots ? { title: t('Remove its shots?'), message: t('The video stays as it is. Its shots can no longer be changed one by one.'), confirmText: t('Remove'), danger: true }
      : { title: t('Delete this video?'), message: t('The video and its shots are deleted for good. The others stay.'), confirmText: t('Delete'), danger: true }).then(function (yes) {
      if (!yes) { return; }
      api(path + (shots ? '?shots=true' : ''), { method: 'DELETE' }).then(function () {
        if (!shots) {
          if (!id && A.playing === name) { A.playing = null; }
          A.playingVersion = null;
          A.playingPart = null;
        }
        load(A.takeId);
        if (window.loadTakes) { window.loadTakes(); }      // the card's video button goes with the last one
      }).catch(failed);
    });
  }

  function wireQuick(body) {
    wireDetails(body, {
      set: keepDetails,
      opened: function (spec, open) { if (open) { A.detailsOpen = spec; } else if (A.detailsOpen === spec) { A.detailsOpen = ''; } },
      look: function (spec) {
        var takeId = A.takeId;
        if (A.looking) { return; }
        A.looking = true;
        A.error = '';
        repaint();
        lookAtSinger(spec).then(function (seen) {
          if (A.takeId === takeId) { keepDetails(spec, Object.assign({}, seen, detailsOf(A.settings, spec, A.data.uploads))); }
        }).catch(function (err) { if (A.takeId === takeId) { A.error = tr(err.message); } })
          .then(function () { A.looking = false; if (A.takeId === takeId) { repaint(); } });
      }
    });
    body.querySelectorAll('[data-pic-scope]').forEach(function (b) {
      b.addEventListener('click', function () {
        hideZoom();
        if (b.closest('[data-singer-n]')) { singerOf(b).scope = b.dataset.picScope; }
        if (!duet()) { A.picScope = b.dataset.picScope; }
        repaint();
      });
    });
    body.querySelectorAll('[data-singer-two]').forEach(function (b) {
      b.addEventListener('click', function () {
        var q = quickNow();
        if (b.dataset.singerTwo === '1') { addSecond(q); return; }
        q.two = false;
        repaint();
      });
    });
    body.querySelectorAll('[data-singer-swap]').forEach(function (b) {
      b.addEventListener('click', function () { quickNow().voice = voiceOf(1); repaint(); });
    });
    body.querySelectorAll('[data-quick-look]').forEach(function (b) {
      b.addEventListener('click', function () { quickNow().look = b.dataset.quickLook; repaint(); });
    });
    body.querySelectorAll('[data-quick-singer]').forEach(function (b) {
      b.addEventListener('click', function () {
        var q = singerOf(b), spec = b.dataset.quickSinger, at = (q.photos || []).indexOf(spec);
        hideZoom();
        zoom.clicked = zoomKey(b);
        var main = quickNow();
        if (at >= 0) { q.photos[at] = q.singer; } else if (spec !== q.singer && q.photos) { q.photos = []; }     // the other one first, or another person
        if (q !== main) { main.photos = main.photos.filter(function (p) { return p !== spec; }); }
        else if (duet() && spec === q.second.singer) { q.second.singer = q.singer; }      // the two change places
        q.singer = spec;
        repaint();
      });
      b.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch' && !(performance.now() < zoom.after)) { overPicture(b); } });
      b.addEventListener('pointerleave', function () { overPicture(null); });
    });
    body.querySelectorAll('[data-quick-photo]').forEach(function (b) {
      b.addEventListener('click', function () {
        var q = singerOf(b), spec = b.dataset.quickPhoto;
        hideZoom();
        if (q.photos.indexOf(spec) >= 0) { togglePhoto(q, spec); repaint(); return; }
        whoIsIt(q).then(function (who) {
          if (who === 'second') { addSecond(q, spec); } else if (who) { togglePhoto(q, spec); repaint(); }
        });
      });
    });
    // painted without the picture that was under the pointer, or scrolled from under it: nothing says it was left
    if (zoom.over.indexOf('pic:') === 0 && !document.querySelector(SINGER_PIC)) { hideZoom(); }
    if (!zoom.scrolls) {
      zoom.scrolls = true;
      document.addEventListener('scroll', function () { if (zoom.over.indexOf('pic:') === 0) { hideZoom(); } }, true);
    }
    body.querySelectorAll('[data-quick-describe]').forEach(function (describe) {
      describe.addEventListener('input', function () {
        var who = singerOf(describe), was = madeUp(who);
        who.describe = describe.value;
        if (madeUp(who) !== was) { repaintFoot(); }
        describe.closest('[data-singer-n]').querySelectorAll('[data-quick-draw], [data-quick-enrich]').forEach(function (go) {
          go.disabled = Boolean(A.drawing) || describe.value.trim().length < 2;
        });
      });
    });
    body.querySelectorAll('[data-quick-file]').forEach(function (file) {
      var q = singerOf(file);
      file.closest('[data-singer-n]').querySelector('[data-quick-add]').addEventListener('click', function () { if (!A.uploading) { file.click(); } });
      file.addEventListener('change', function () {
        var all = Array.prototype.slice.call(file.files || []), several = file.multiple;
        // the first one added stays the main picture.  Picked together they are all of the singer; one added after it is asked about
        var more = function () { return several && q.singer && (q.added || []).indexOf(q.singer) >= 0; };
        (all.length === 1 && more() ? whoIsIt(q) : Promise.resolve('same')).then(function (who) {
          file.value = '';
          if (!who) { return; }
          addPhotos(several ? all : all.slice(0, 1), function (spec) {
            if (who === 'second') { addSecond(q, spec); return; }
            if (more()) {
              if (q.photos.indexOf(spec) < 0) { togglePhoto(q, spec); }
            } else { q.singer = spec; if (q.photos) { q.photos = []; } }
            q.added = (q.added || []).concat(spec);
          });
        });
      });
    });
  }

  // Photos of a singer, into the uploads, in the order they were picked
  function addPhotos(files, then) {
    var takeId = A.takeId, paint = function () { A.shotsSig = ''; repaint(); };
    if (!files.length || A.uploading) { return; }
    A.uploading = true;
    A.error = '';
    paint();
    files.reduce(function (before, f) {
      return before.then(function () {
        var form = new FormData();
        form.append('image', f, f.name || 'singer.png');
        form.append('take_id', takeId);
        form.append('kind', 'portrait');
        return api('/api/art/uploads', { method: 'POST', body: form });
      }).then(function (r) { if (A.takeId === takeId && A.data) { A.data.uploads = r.items || []; then('u:' + r.id); } });
    }, Promise.resolve()).catch(function (err) { A.error = tr(err.message); }).then(function () { A.uploading = false; paint(); });
  }

  /* ------------------------------------------------------------ the foot: Preview, Make video, progress */

  function refreshEstimate() {
    if (!A.takeId || !A.settings) { return; }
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

  // The quality waiting scenes are made in: the one chosen, but a draft is for Full control
  function madeAt() { return guided() && A.settings.ltx_quality === 'draft' ? 'standard' : A.settings.ltx_quality; }

  function leftOf(ps) { return (ps.left_at && ps.left_at[madeAt()]) || ps.left; }

  // The video whose shots are on the stage, for the foot to say what comes next for it
  function filmShown() {
    var ps = activePartsState();
    return ps && ps.length !== 'preview' ? ps : null;
  }

  function banner(text, buttons) {
    return '<div class="anim-resume-bar"><span>' + esc(text) + '</span>' + buttons + '</div>';
  }

  // Every shot is made, but the video is not made of them: some were changed since, or it was stopped before that
  function unjoined(ps) { return Boolean(ps && ps.resumable && ps.total && ps.done >= ps.total); }

  function behindSays(ps) { return ps.behind ? t('Your changes are not in the full video yet.') : t('All the shots are made.'); }

  function nextStep(can) {
    var ps = filmShown();
    if (!ps || A.playingVersion) { return ''; }
    var off = can ? '' : ' disabled', time;
    if (ps.prepared) {
      time = about(leftOf(ps));
      return banner(time ? t('{n} shots, about {time}', { n: ps.total, time: time }) : tn(ps.total, '{n} shot', '{n} shots'),
        '<button type="button" class="primary small" data-anim-act="resume"' + off + '>' + esc(t('Looks good')) + '</button>');
    }
    if (unjoined(ps)) {
      return banner(behindSays(ps),
        '<button type="button" class="primary small" data-anim-act="resume"' + off + '>' + esc(t('Put it together')) + '</button>' +
        (ps.can_upgrade ? '<button type="button" class="ghost small" data-anim-act="upgrade" data-name="' + esc(ps.name) + '"' + off + '>' + esc(t('Finish in high quality')) + '</button>' : ''));
    }
    if (ps.resumable) {
      return banner(t('{done} of {total} shots made', { done: ps.done, total: ps.total }),
        '<button type="button" class="primary small" data-anim-act="resume"' + off + '>' + esc(t('Carry on')) + '</button>' +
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
        if (act === 'write') { writeStory(stepNow() === 'story' ? A.settings.ltx_look : quickNow().look); }
        if (act === 'draw') { startQuick('scenes', 'keep'); }
        if (act.indexOf('go-') === 0) { goTo(act === 'go-start' ? steps()[0][0] : act.slice(3)); }
        if (act === 'resume') { resume(filmShown()); }
        if (act === 'upgrade') { upgradeVideo(b.dataset.name); }
        if (act === 'discard-parts') { discardParts(b.dataset.name); }
        if (act === 'stop') { stop(); }
      });
    }
    box.classList.remove('hidden');
    var d = A.data, j = d && d.job;
    var live = jobLive();
    var can = Boolean(d && d.ltx && current() && ctx.hasPicture && !live && !A.sending);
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
    } else if (j && j.state === 'cancelled' && !j.task) {
      status = '<div class="art-foot-hint">' + esc(j.prepare ? t('Stopped.') : t('Stopped. The shots already made are kept.')) + '</div>';
    } else if (can && A.more && A.length === 'full' && d.ltx_estimate && d.ltx_estimate.parts) {
      var time = about(d.ltx_estimate);
      status = '<div class="art-foot-hint anim-eta">' + esc(time ? t('{n} shots, about {time}', { n: d.ltx_estimate.parts, time: time })
        : tn(d.ltx_estimate.parts, '{n} shot', '{n} shots')) + '</div>';
    }
    var next = !live ? nextStep(can) : '';
    var buttons;
    if (d && A.settings && guided()) {
      next = '';
      buttons = live || !current() || !d.ltx || !ctx.hasPicture ? '' : paintGuidedButtons(can);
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
    var startAt = shot ? Math.max(0, Number(shot.start) || 0) : (A.clipStart === '' ? null : Math.max(0, Number(A.clipStart) || 0));
    A.scenes = null;
    A.unsaved = null;       // sent with it
    send('/render', { preview: Boolean(preview), format: A.format, length: A.length, clip_seconds: A.clipSeconds,
      start: (preview || A.length === 'clip') ? startAt : null,
      shot_seconds: shot && shot.seconds ? Math.max(2, Math.min(30, Number(shot.seconds))) : null,
      settings: A.settings });
  }

  // Go on with a video as it was planned: it keeps the settings and pictures it began with
  function resume(ps) {
    var s = studio();
    if (!s || !ps) { return; }
    var clip = ps.length === 'clip';
    A.playingPart = null;
    send('/render', { preview: ps.length === 'preview', resume: true, quality: guided() ? madeAt() : null, format: ps.format, length: clip ? 'clip' : 'full',
      clip_seconds: clip ? Math.max(5, Math.round(ps.seconds)) : 30, start: clip ? ps.start : null });
  }

  // Guided's jobs: write a story in this look, or draw the scenes of the one there is
  function startQuick(until, look) {
    var who = savedWho();
    A.playingPart = null;
    A.note = '';
    send('/quick', { who: who, singer: who === 'picture' ? A.settings.ltx_singer : '', singer_2: A.settings.ltx_singer_2 || '', voice: A.settings.ltx_voice || '', look: look, format: A.format, stop_at: until });
  }

  function writeStory(look) {
    (A.mine ? ask({ title: t('Write a new story?'), message: t('It takes the place of this one, with the changes you made to it.'), confirmText: t('Write it') }) : Promise.resolve(true))
      .then(function (yes) { if (yes) { A.mine = false; startQuick('story', look); } });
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

  // Before the video is made: a shot's words or picture, changed there and then
  function redrawShot(name, index, change) {
    send('/shot', Object.assign({ name: name, index: index, still_only: true }, change));
  }

  // The shots of a video picked to be changed, in order.  One made since it was picked is let go.
  function picked(ps) {
    return ps.parts.filter(function (p) {
      var key = ps.name + ':' + p.index, c = A.changes[key];
      if (c && p.has_clip && p.v !== c.v && !jobLive()) { delete A.changes[key]; c = null; }
      return c && p.has_clip;
    }).map(function (p) { return A.changes[ps.name + ':' + p.index]; });
  }

  // Every shot that changes: the picked ones, and those that change with them
  function changing(ps) {
    var all = {};
    picked(ps).forEach(function (c) {
      all[c.index] = true;
      if (!c.restore) { (ps.parts[c.index].linked || []).forEach(function (i) { all[i] = true; }); return; }
      var was = (ps.parts[c.index].attempts || []).filter(function (a) { return a.n === c.restore; })[0];
      ps.parts.forEach(function (p) {
        if (was && (p.attempts || []).some(function (a) { return a.batch === was.batch; })) { all[p.index] = true; }
      });
    });
    return all;
  }

  function makeChanges(ps) {
    var changes = picked(ps).map(function (c) {
      return { index: c.index, camera: c.camera || null, singer: c.singer || null, mood: c.mood === undefined ? null : c.mood, restore: c.restore || null,
        prompt: c.restore ? null : typedFor(ps.name, ps.parts[c.index]) || null };
    });
    A.recast = '';
    if (changes.length) { send('/shots', { name: ps.name, changes: changes }); }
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
    if (guided() && film().begun && (!A.playing || !d.parts[A.playing])) { return film().ps; }
    if (A.playing) { return d.parts[A.playing] || null; }
    var names = Object.keys(d.parts);
    names.sort(function (a, b) { return (d.parts[b].updated || 0) - (d.parts[a].updated || 0); });
    return names.length ? d.parts[names[0]] : null;
  }

  function shotAct(btn, dock, stage) {
    var act = btn.dataset.shotAct, ps = activePartsState();
    var name = btn.dataset.name || (ps && ps.name), index = Number(btn.dataset.index);
    var again = function () { A.shotsSig = ''; repaintFoot(); };
    var pick = function (how) { A.changes[name + ':' + index] = Object.assign({ index: index, v: ps.parts[index].v }, how); again(); };
    // before the video is made there is nothing to make again, so it is changed there and then
    var cast = function (spec) {
      if (!ps.prepared) {
        pick(keepMood(name, index, { singer: spec }));
        return;
      }
      if (spec === singerFor(name, ps.parts[index])) { return; }
      A.recast = '';
      redrawShot(name, index, { singer: spec });
    };
    if (act === 'back') { show(name); A.autoPlayNext = true; again(); }
    else if (act === 'hear') { hear(ps, ps.parts[index]); }
    else if (act === 'again') {
      var typed = typedFor(name, ps.parts[index]);
      if (ps.prepared) { redrawShot(name, index, typed ? { prompt: typed } : {}); } else { pick({}); }
    }
    else if (act === 'singer' || act === 'scene') {
      if (ps.prepared) { redrawShot(name, index, { camera: act }); } else { pick({ camera: act }); }
    }
    else if (act === 'recast') { A.recast = A.recast === name + ':' + index ? '' : name + ':' + index; again(); }
    // a picture picked or added is the change: nothing else has to be pressed for it to count
    else if (act === 'recast-pic') { cast(btn.dataset.spec); }
    else if (act === 'recast-add') {
      if (A.uploading) { return; }
      var file = document.createElement('input');
      file.type = 'file';
      file.accept = 'image/*';
      file.addEventListener('change', function () { addPhotos(Array.prototype.slice.call(file.files || [], 0, 1), cast); });
      file.click();
    }
    else if (act === 'recast-all') {
      var who = singerFor(name, ps.parts[index]);
      othersToRecast(ps, index).forEach(function (p) { A.changes[name + ':' + p.index] = keepMood(name, p.index, { index: p.index, v: p.v, singer: who }); });
      again();
    }
    else if (act === 'restore') { pick({ restore: Number(btn.dataset.n) }); }
    else if (act === 'unpick') { delete A.changes[name + ':' + index]; again(); }
    else if (act === 'unpick-all') { picked(ps).forEach(function (c) { delete A.changes[name + ':' + c.index]; }); again(); }
    else if (act === 'make-changes') { makeChanges(ps); }
    else if (act === 'close-insp') { A.playingPart = null; again(); }
    else if (act === 'toggle-through') {
      var going = stageVideo();
      A.playThrough = !A.playThrough;
      A.autoPlayNext = Boolean(going && !A.song.media.paused);
      again();
    }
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

  function keepMood(name, index, how) {
    var mood = (A.changes[name + ':' + index] || {}).mood;
    return mood === undefined ? how : Object.assign(how, { mood: mood });
  }

  // The mood picked for a shot is the change, as with a singer
  function shotMood(sel) {
    var ps = activePartsState(), name = sel.dataset.name, index = Number(sel.dataset.index), key = name + ':' + index, sp = ps && ps.parts[index];
    if (!sp) { return; }
    if (ps.prepared) { redrawShot(name, index, { mood: sel.value }); return; }
    var had = A.changes[key] || {}, c = { index: index, v: sp.v };
    if (had.singer) { c.singer = had.singer; }
    if (had.camera === 'singer') { c.camera = had.camera; }
    if (sel.value !== (sp.mood || '')) { c.mood = sel.value; }
    if (c.singer || c.camera || c.mood !== undefined) { A.changes[key] = c; } else { delete A.changes[key]; }
    A.shotsSig = '';
    repaintFoot();
  }

  // The words a shot is made from, as they are shown to be changed: what happens in it where that is known by itself,
  // or all of it (always, in Full control)
  function wordsOf(sp) { return (!A.more && sp.text) || sp.prompt || ''; }

  // What was typed for a shot, if it says something else than the shot does now
  function typedFor(name, sp) {
    var typed = String(A.shotDraft[name + ':' + sp.index] || '').trim();
    return typed && typed !== wordsOf(sp).trim() ? typed : '';
  }

  function shotPanel(ps, sp, live) {
    var key = ps.name + ':' + sp.index, nobody = A.settings && A.settings.ltx_cutaways === 'all';
    var ids = ' data-name="' + esc(ps.name) + '" data-index="' + sp.index + '"';
    var casting = Boolean(!live && sp.camera === 'singer' && A.recast === key);
    var can = !live, acts = '', go = '', mine = !ps.prepared && !live && A.changes[key];
    function act(name, text, cls, more) {
      return '<button type="button" class="' + (cls || 'ghost') + ' small" data-shot-act="' + name + '"' + ids + (more || '') + '>' + esc(text) + '</button>';
    }
    if (can) {
      if (sp.camera === 'singer') {
        if (A.data.shot_mood) { acts += moodSelect(mine && mine.mood !== undefined ? mine.mood : sp.mood, 'data-shot-mood' + ids); }
        acts += act('recast', t('Change the singer'), casting ? 'ghost on' : 'ghost', ' aria-expanded="' + casting + '"');
      }
      if (sp.camera === 'singer') { acts += act('scene', t('Change to a scene')); }
      else if (sp.sung && !nobody) { acts += act('singer', t('Change to the singer')); }
      var last = !ps.prepared && (sp.attempts || []).slice(-1)[0];
      if (last) { acts += act('restore', t('Go back to the last one'), 'ghost', ' data-n="' + last.n + '"'); }
      // Before the video is made, a shot with no picture of its own has only its words to change
      var wordsOnly = ps.prepared && (sp.camera === 'singer' || !sp.new);
      go = act('again', !ps.prepared ? t('Make this shot again') : wordsOnly ? t('Use these words') : t('Draw this again'), 'primary',
        wordsOnly ? ' data-needs-words' + (typedFor(ps.name, sp) ? '' : ' disabled') : '');
      if (mine) { go = act('unpick', t('Leave it as it is')); }
    }
    var carried = sp.linked || [];
    return '<div class="anim-shot-insp">' +
      '<div class="anim-shot-insp-head">' + (ps.prepared ? hearButton(ps, sp) : '') +
        '<strong>' + esc(t('Shot {n}', { n: sp.index + 1 })) + ' · ' + esc(clock(sp.at)) + '–' + esc(clock(sp.until)) + '</strong>' +
        (sp.sung ? '<span class="anim-shot-sung">“' + esc(sp.sung) + '”</span>' : '') +
        '<span class="anim-shot-insp-acts">' + acts +
          '<button type="button" class="ghost small" data-shot-act="close-insp" title="' + esc(t('Close')) + '" aria-label="' + esc(t('Close')) + '">&times;</button>' +
        '</span>' +
      '</div>' +
      '<div class="anim-shot-words"><textarea class="anim-shot-prompt" data-key="' + esc(key) + '" rows="3" maxlength="2000"' + (can ? '' : ' readonly') +
        ' aria-label="' + esc(t('What happens in this shot')) + '" placeholder="' + esc(t('What happens in this shot')) + '">' +
        esc(key in A.shotDraft ? A.shotDraft[key] : wordsOf(sp)) + '</textarea>' + go + '</div>' +
      (casting ? castPanel(ps, sp, act) : '') +
      (can && sp.camera !== 'singer' && !nobody && !A.data.is_instrumental && A.data.flux2_ref && !(typedFor(ps.name, sp) ? /\b(?:singer|vocalist)s?\b/i.test(A.shotDraft[key]) : sp.names_singer || /\b(?:singer|vocalist)s?\b/i.test(wordsOf(sp)))
        ? '<p class="art-hint">' + esc(A.data.storyline ? t('Mention the singer in the words to have your singer in this shot.') : t('Write "the singer" in the words to have your singer in this shot.')) + '</p>' : '') +
      (live ? '<p class="art-hint">' + esc(t('You can change this shot when the video is done, or if you stop it.')) + '</p>' : '') +
      (mine ? '<p class="art-hint">' + esc(mine.restore ? t('This shot goes back to the last one.') : mine.singer ? t('This shot will have the new singer.') : mine.camera === 'singer' ? t('This shot will be the singer.')
        : mine.camera ? t('This shot will be a scene.') : mine.mood !== undefined ? t('This shot will have the new mood.') : t('This shot will be made again.')) + '</p>' : '') +
      (carried.length && can && !(mine && mine.restore) ? '<p class="art-hint">' + esc(tn(carried.length, 'The next shot carries on from this one, so it changes too.', 'The next {n} shots carry on from this one, so they change too.')) + '</p>' : '') +
    '</div>';
  }

  // A scene's stretch of the song, heard by itself while the scenes are looked over.  It plays in the bottom player, so it
  // is heard as the song always is.
  function hearButton(ps, p) {
    var key = ps.name + ':' + p.index, on = Boolean(A.hearing && A.hearing.key === key);
    return '<button type="button" class="ghost small anim-hear' + (on ? ' playing' : '') + '" data-shot-act="hear" data-hear="' + esc(key) + '" data-name="' + esc(ps.name) + '" data-index="' + p.index + '"' +
      ' title="' + esc(t('Hear this shot')) + '" aria-label="' + esc(t('Hear this shot')) + '" aria-pressed="' + on + '">' + (on ? '❚❚' : '▶') + '</button>';
  }

  function paintHearing() {
    document.querySelectorAll('[data-hear]').forEach(function (b) {
      var on = Boolean(A.hearing && A.hearing.key === b.dataset.hear);
      b.classList.toggle('playing', on);
      b.setAttribute('aria-pressed', on);
      b.textContent = on ? '❚❚' : '▶';
    });
  }

  function hear(ps, p) {
    var key = ps.name + ':' + p.index, again = A.hearing && A.hearing.key === key, audio = document.getElementById('audio');
    stopHearing(true);
    if (again || !A.song) { return; }
    var h = A.hearing = { key: key, name: ps.name, takeId: A.takeId, pos: A.song.pos, begun: false };
    A.span = { start: p.at, seconds: p.until - p.at, part: true };
    startSong(0);
    h.timer = setInterval(function () {
      var at = audio.currentTime, long = isFinite(audio.duration) && audio.duration ? audio.duration - 0.1 : Infinity;
      if (!h.begun) { h.begun = !audio.paused && !audio.seeking && !A.song.want && Math.abs(at - p.at) < 0.5; return; }
      if (audio.paused || String(window.State.loadedId) !== String(h.takeId) || at < p.at - 0.5 || at > p.until + 0.5) { stopHearing(false); }      // the bottom player was used
      else if (at >= Math.min(p.until, long)) { stopHearing(true); }
      if (!A.hearing) { repaintFoot(); }
    }, 30);
    paintHearing();
  }

  // `quiet`: the song stops with it
  function stopHearing(quiet) {
    var h = A.hearing, audio = document.getElementById('audio');
    if (!h) { return; }
    clearInterval(h.timer);
    A.hearing = null;
    if (quiet && String(window.State.loadedId) === String(h.takeId) && !audio.paused) { audio.pause(); }
    A.held = false;
    A.span = null;
    A.song.want = null;
    A.song.pos = h.pos;
    paintHearing();
  }

  // Whose picture is picked for a shot, or was: 'cover' for whoever is on it, 'both' for the two together
  function singerFor(name, sp) { return (A.changes[name + ':' + sp.index] || {}).singer || sp.sings || sp.singer || ''; }

  // The singer's other shots that would change to this one's singer: with two of them, those with the same lines.  One
  // picked to go back, or to turn to a scene, is left to that.
  function othersToRecast(ps, index) {
    var who = singerFor(ps.name, ps.parts[index]);
    if (who !== 'both' && !pictureUrl(who)) { return []; }      // made up for a cover with nobody on it: there is no picture of them
    return ps.parts.filter(function (p) {
      var had = A.changes[ps.name + ':' + p.index] || {};
      return who && p.index !== index && p.camera === 'singer' && (p.by || '') === (ps.parts[index].by || '') && p.has_clip && !had.restore && !had.camera && singerFor(ps.name, p) !== who;
    });
  }

  // Someone else to sing: their picture, for this shot, and then for all of the singer's if that is wanted
  function castPanel(ps, sp, act) {
    var spec = singerFor(ps.name, sp), more = !A.uploading && othersToRecast(ps, sp.index).length;
    return pictureList([spec].concat(ps.parts.map(function (p) { return p.sings; })),
        '<button type="button" class="anim-pic sb-pic-add" data-shot-act="recast-add" data-name="' + esc(ps.name) + '" data-index="' + sp.index + '" title="' + esc(t('Add a photo')) + '" aria-label="' + esc(t('Add a photo')) + '">' + (A.uploading ? '…' : '+') + '</button>' +
        (ps.pair ? '<button type="button" class="anim-pic anim-pic-pair' + (spec === 'both' ? ' on' : '') + '" data-shot-act="recast-pic" data-name="' + esc(ps.name) + '" data-index="' + sp.index + '" data-spec="both"' +
          ' aria-pressed="' + (spec === 'both') + '" title="' + esc(t('Both singers together')) + '" aria-label="' + esc(t('Both singers together')) + '">' + pairOf(ps) + '</button>' : ''),
        function (s) {
          return '<button type="button" class="anim-pic' + (spec === s ? ' on' : '') + '" data-shot-act="recast-pic" data-name="' + esc(ps.name) + '" data-index="' + sp.index + '" data-spec="' + esc(s) + '" aria-pressed="' + (spec === s) + '">' +
            '<img src="' + esc(pictureUrl(s)) + '" alt="" loading="lazy"></button>';
        }, 'anim-recast') +
      (more ? '<div class="anim-story-row">' + act('recast-all', t('Use for all the singer\'s shots')) + '</div>' : '') +
      (spec && spec !== 'cover' ? '' : '<p class="art-hint">' + esc(t('Add or pick a clear photo of a face.')) + '</p>');
  }

  // The two singers' pictures side by side
  function pairOf(ps) {
    return ps.pair.map(function (s) { return pictureUrl(s); }).filter(Boolean).map(function (src) { return '<img src="' + esc(src) + '" alt="" loading="lazy">'; }).join('');
  }

  // Who sings a shot, small on its picture, in a video with more than one singer
  function whoSings(ps, p) {
    var change = A.changes[ps.name + ':' + p.index] || {}, spec = change.singer || p.sings;
    if (!spec || !ps.parts.some(function (x) { return x.sings && x.sings !== p.sings; })) { return ''; }
    if (spec === 'both') { return ps.pair ? '<span class="anim-shot-who">' + pairOf(ps) + '</span>' : ''; }
    var src = pictureUrl(spec);
    return src ? '<span class="anim-shot-who"><img src="' + esc(src) + '" alt="" loading="lazy"></span>' : '';
  }

  function shotCard(ps, p, activeIdx, selIdx, hqBadges, changes) {
    var isAct = activeIdx === p.index;
    var pick = p.done || ps.prepared;
    var src = p.done && p.has_thumb ? '/' + p.index + '.jpg?v=' + p.v : (p.still ? '/' + p.index + '/picture?v=' + ps.updated : '');
    var kinds = { singer: t('Singer'), story: t('Scene'), away: t('Scene') };
    var card = '<button type="button" class="anim-shot-card' + (pick ? ' done' : '') + (selIdx === p.index ? ' selected' : '') + (isAct ? ' active' : '') + '"' +
      ' data-name="' + esc(ps.name) + '" data-shot-idx="' + p.index + '"' + (pick ? '' : ' aria-disabled="true"') +
      ' title="' + esc((p.sung || p.text || '').slice(0, 140)) + '">' +
      '<span class="anim-shot-thumb' + (src && !p.done && !ps.prepared ? ' waiting' : '') + '">' +
        (src ? '<img src="' + base() + '/parts/' + encodeURIComponent(ps.name) + esc(src) + '" alt="" loading="lazy">'
          : '<span class="anim-shot-ph">' + esc(!p.new ? t('Carries on') : '#' + (p.index + 1)) + '</span>') +
        (isAct ? '<span class="anim-shot-now">' + esc(t('Making…')) + '</span>' : changes ? '<span class="anim-shot-now">' + esc(t('Will change')) + '</span>' : '') +
        '<span class="anim-shot-num">' + (p.index + 1) + '</span>' + whoSings(ps, p) +
        (hqBadges && p.done && p.quality === 'standard' ? '<span class="anim-shot-hq">HQ</span>' : '') + '</span>' +
      '<span class="anim-shot-meta"><span class="anim-cam anim-cam-' + esc(p.camera) + '">' + esc(kinds[p.camera] || p.camera) + '</span> ' +
      esc(clock(p.at)) + '</span>' +
      (ps.prepared && (p.sung || p.text) ? '<span class="anim-shot-says">' + esc(p.sung ? '“' + p.sung + '”' : p.text) + '</span>' : '') +
    '</button>';
    return ps.prepared ? '<div class="anim-shot-cell">' + card + hearButton(ps, p) + '</div>' : card;
  }

  /* A shot's picture or a singer's, larger, while the pointer is on it (as in the Storyboard).  Not over the one just
     clicked: a shot is playing right behind it. */
  var zoom = { timer: 0, over: '', clicked: '' };

  function hideZoom() {
    clearTimeout(zoom.timer);
    zoom.over = '';
    var el = document.getElementById('anim-shot-zoom');
    if (el) { el.classList.remove('is-open'); }
  }

  var SINGER_PIC = '[data-quick-singer], [data-shot-act="recast-pic"]:not([data-spec="both"])';

  function zoomKey(card) {
    if (!card) { return ''; }
    return card.matches(SINGER_PIC) ? 'pic:' + (card.dataset.quickSinger || card.dataset.spec) : card.dataset.name + ':' + card.dataset.shotIdx;
  }

  function overPicture(card) {
    var key = zoomKey(card);
    if (key !== zoom.clicked) { zoom.clicked = ''; }
    if (key && key === zoom.over) { return; }
    hideZoom();
    var img = card && card.querySelector('img:not(.anim-shot-who img)');
    if (!img || zoom.clicked) { return; }
    zoom.over = key;
    zoom.timer = setTimeout(function () {
      if (!card.isConnected) { zoom.over = ''; return; }
      var el = document.getElementById('anim-shot-zoom');
      if (!el) {
        el = document.createElement('div');
        el.id = 'anim-shot-zoom';
        el.className = 'sb-pic-zoom anim-shot-zoom';
        el.setAttribute('aria-hidden', 'true');
        document.body.appendChild(el);
      }
      var pic = card.matches(SINGER_PIC), big = new Image();
      el.dataset.format = pic ? 'square' : card.closest('.art-anim-shots').dataset.format;
      big.alt = '';
      big.style.background = 'center / cover url("' + img.src + '")';      // until the full one is here
      big.src = pic ? pictureUrl(key.slice(4), true) : img.src;
      el.replaceChildren(big);
      var r = card.getBoundingClientRect(), w = el.offsetWidth, h = el.offsetHeight, pad = 8;
      var top = r.top - h - pad;
      // the singer's pictures in Guided have clear space under them, and buttons over them
      if (card.dataset.quickSinger && r.bottom + pad + h <= window.innerHeight - pad) { top = r.bottom + pad; }
      if (top < pad) { top = Math.min(r.bottom + pad, window.innerHeight - h - pad); }
      el.style.left = Math.round(Math.max(pad, Math.min(window.innerWidth - w - pad, r.left + r.width / 2 - w / 2))) + 'px';
      el.style.top = Math.round(Math.max(pad, top)) + 'px';
      el.classList.add('is-open');
    }, 120);
  }

  function paintShots(stage) {
    if (!stage) { return; }
    var dock = document.getElementById('art-anim-shots');
    if (!dock) {
      A.shotsSig = '';
      dock = document.createElement('div');
      dock.id = 'art-anim-shots';
      dock.className = 'art-anim-shots hidden';
      stage.appendChild(splitBar(stage));
      stage.appendChild(dock);
      dock.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-shot-act]');
        if (btn && btn.matches(SINGER_PIC)) { hideZoom(); zoom.clicked = zoomKey(btn); }
        if (btn) { shotAct(btn, dock, stage); return; }
        var scope = e.target.closest('[data-pic-scope]');
        if (scope) { hideZoom(); A.picScope = scope.dataset.picScope; A.shotsSig = ''; repaint(); return; }
        var card = e.target.closest('[data-shot-idx]');
        if (card) { hideZoom(); zoom.clicked = zoomKey(card); }
        var ps = card && A.data && A.data.parts && A.data.parts[card.dataset.name];
        var p = ps && ps.parts && ps.parts[Number(card.dataset.shotIdx)];
        if (!p || !(p.has_clip || ps.prepared)) { return; }
        // the one on the stage already: stopped, or set going again
        if (p.has_clip && A.playingPart && A.playingPart.name === ps.name && A.playingPart.index === p.index && toggleVideo()) { return; }
        A.playingPart = { name: ps.name, index: p.index };
        A.autoPlayNext = p.has_clip;
        A.shotsSig = '';
        repaintFoot();
      });
      dock.addEventListener('change', function (e) {
        if (e.target.matches('[data-shot-mood]')) { shotMood(e.target); }
      });
      dock.addEventListener('pointerover', function (e) {
        if (e.pointerType !== 'touch') { overPicture(e.target.closest('[data-shot-idx], ' + SINGER_PIC)); }
      });
      dock.addEventListener('pointerleave', function () { overPicture(null); });
      dock.addEventListener('scroll', hideZoom, true);
      dock.addEventListener('input', function (e) {
        var ta = e.target.closest('.anim-shot-prompt');
        if (!ta) { return; }
        A.shotDraft[ta.dataset.key] = ta.value;
        var needs = dock.querySelector('[data-needs-words]'), ps = activePartsState();
        if (needs && ps) { needs.disabled = !typedFor(ps.name, ps.parts[Number(needs.dataset.index)]); }
      });
    }
    var ps = setStage() ? activePartsState() : null;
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
    var mine = board || live ? [] : picked(ps), changes = mine.length ? changing(ps) : {};
    var sig = [ps.name, JSON.stringify(mine), A.recast || '', ps.done, ps.hq_done || 0, ps.total, ps.quality || '', ps.upgrading ? 1 : 0, ps.can_upgrade ? 1 : 0, board ? 1 : 0,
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
    if (!board && !live && ps.done && selIdx < 0) { pills += '<span class="art-hint">' + esc(t('Click a shot to change it.')) + '</span>'; }
    var acts = '';
    if (ps.done > 1) {
      acts += '<button type="button" class="anim-chip' + (A.playThrough ? ' on' : '') + '" data-shot-act="toggle-through" aria-pressed="' + A.playThrough + '"' +
        ' title="' + esc(t('Continue playing through each created shot up to the last one')) + '">' + esc(t('Play through')) + '</button>';
    }
    if (fullRec) {
      acts += '<button type="button" class="ghost small" data-shot-act="back" data-name="' + esc(ps.name) + '">' + esc(t('Play full video')) + '</button>' +
        '<a class="ghost small" data-anim-download="' + esc(ps.name) + '" href="' + base() + '/' + encodeURIComponent(ps.name) + '.mp4?download=1&v=' + fullRec.v + '" download>' + esc(t('Download')) + '</a>';
    } else if (ps.done >= 1 && selIdx < 0) {
      acts += '<button type="button" class="ghost small" data-shot-act="play-so-far">' + esc(ps.done < ps.total ? t('Play so far') : t('Play shots')) + '</button>';
    }
    var hqBadges = isUpgrading || (ps.can_upgrade && (ps.hq_done || 0) > 0);
    var cards = ps.parts.map(function (p) { return shotCard(ps, p, activeIdx, selIdx, hqBadges, changes[p.index]); }).join('');
    var sel = selIdx >= 0 ? ps.parts[selIdx] : null;
    var insp = sel && (sel.done || board) ? shotPanel(ps, sel, live) : '';
    var bar = mine.length ? banner(mine.length === 1 ? t('1 shot to change. Pick more, or make it now.') : t('{n} shots to change', { n: mine.length }),
      '<button type="button" class="primary small" data-shot-act="make-changes" data-name="' + esc(ps.name) + '">' + esc(tn(mine.length, 'Make the change', 'Make the changes')) + '</button>' +
      '<button type="button" class="ghost small" data-shot-act="unpick-all" data-name="' + esc(ps.name) + '">' + esc(t('Clear')) + '</button>') : '';
    var notes = (ps.complete ? [] : ps.notices || []).map(function (n) { return '<p class="art-hint anim-notice">' + esc(tr(n)) + '</p>'; }).join('');

    var before = dock.querySelector('.anim-shots-row') || {}, left = before.scrollLeft || 0, top = before.scrollTop || 0;
    dock.innerHTML =
      '<div class="anim-shots-head">' +
        '<span class="anim-shots-title">' + esc(board ? t('The scenes') : t('Shots ({done}/{total})', { done: ps.done, total: ps.total })) + '</span>' +
        pills + '<span class="anim-shots-acts">' + acts + '</span>' +
      '</div>' + notes + '<div class="anim-shots-row">' + cards + '</div>' + insp + bar;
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
        '<div class="art-anim-media"><video id="art-anim-video" muted playsinline preload="auto"></video></div>';
      wrap.appendChild(frame);
      var vidEl = frame.querySelector('video');
      setSong(vidEl);
      ['timeupdate', 'seeked'].forEach(function (name) { vidEl.addEventListener(name, followThrough); });
      setPlayer(vidEl);
    }
    paintShots(wrap.parentElement);

    var cover = document.getElementById('art-canvas-frame');
    var video = document.getElementById('art-anim-video');
    var on = setStage(), strip = on ? activePartsState() : null;
    if (strip && strip.prepared) { on = false; }      // the scenes take the stage's room: no video is seen behind them
    var src = null, fmt = 'square', label = '', span = null, whole = on ? wholeOf(A.playingPart) : null;
    if (!whole) { A.through = null; }

    if (whole) {
      src = base() + '/' + encodeURIComponent(whole.name) + '.mp4?v=' + whole.v;
      fmt = whole.format;
      span = whole;
    }
    if (on && !src && A.playingPart && A.data && A.data.parts && A.data.parts[A.playingPart.name]) {
      var ps = A.data.parts[A.playingPart.name];
      var sp = ps.parts && ps.parts[A.playingPart.index];
      if (sp && sp.has_clip) {
        src = base() + '/parts/' + encodeURIComponent(ps.name) + '/' + sp.index + '.mp4?v=' + sp.v;
        fmt = ps.format || 'square';
        label = '';
        // a server from before gives only the planned time, a frame or two later
        span = { start: sp.sound_at != null ? sp.sound_at : sp.at, seconds: (sp.frames || 0) / 24, part: true };
      }
    }
    if (on && !src && A.playingVersion) {
      var pv = A.playingVersion;
      src = base() + '/versions/' + encodeURIComponent(pv.name) + '/' + encodeURIComponent(pv.id) + '.mp4?v=' + pv.v;
      fmt = pv.format;
      label = t('Earlier video');
      span = pv;
    }
    if (on && !src && !A.scenes) {
      var name = A.playing;
      var info = null;
      if (name && A.data) {
        if (A.data.preview && A.data.preview.name === name) { info = Object.assign({ preview: true }, A.data.preview); }
        (A.data.renders || []).forEach(function (r) { if (r.name === name) { info = r; } });
      }
      if (info) {
        src = base() + '/' + encodeURIComponent(name) + '.mp4?v=' + info.v;
        fmt = info.format;
        span = info;
        label = info.preview ? t('Preview') : ((A.data.parts || {})[name] || {}).behind ? t('Without your latest changes') : '';
      }
    }
    // A scene being heard plays to its end while its video is made; an older video of the take's comes back after it
    var heard = Boolean(A.hearing && strip && strip.name === A.hearing.name && A.hearing.takeId === A.takeId && !A.autoPlayNext);
    if (!src || heard) {
      if (!heard) { letGo(); }
      window.dropVideo(video);
      frame.classList.add('hidden');
      if (cover) { cover.classList.remove('hidden'); }
      return;
    }
    stopHearing(true);
    var flowing = A.flowing;      // from one shot into the next: the song goes on
    A.flowing = false;
    if (video.dataset.src !== src) {
      if (!flowing && !A.autoPlayNext) { A.song.pause(); }
      video.dataset.src = src;
      video.src = src;
      if (!flowing) { A.held = false; A.song.pos = 0; A.song.want = null; }
      A.through = null;
    } else if (!video.getAttribute('src')) { video.src = src; }      // back to the one that was left, where it was
    A.span = span;
    if (whole && !(A.through && A.through.name === whole.name && A.through.index === A.playingPart.index)) {
      A.through = { name: whole.name, index: A.playingPart.index };
      A.song.goto(whole.parts[A.playingPart.index].cut + 0.01);
    }
    if (A.autoPlayNext) {
      A.autoPlayNext = false;
      startSong(flowing ? undefined : A.song.pos);
    }
    frame.dataset.format = fmt;
    if (A.player) {
      if (!video.videoWidth) { A.player.ratio(fmt === 'landscape' ? 16 / 9 : fmt === 'vertical' ? 9 / 16 : 1); }
      A.player.refresh();
    }
    document.getElementById('art-anim-label').textContent = label;
    frame.classList.remove('hidden');
    if (cover) { cover.classList.add('hidden'); }
  }

  /* Playing through from a shot of a finished video is the video itself from there on: nothing to load between one shot
     and the next, and the cuts are the ones it was joined with.  Null where its shots are not joined (yet). */
  function wholeOf(at) {
    var ps = A.playThrough && at && A.data && A.data.parts && A.data.parts[at.name], p = ps && ps.complete && ps.parts[at.index];
    var made = p && p.cut != null && (A.data.renders || []).filter(function (r) { return r.name === at.name; })[0];
    return made ? { name: at.name, v: made.v, format: made.format, start: made.start, seconds: made.seconds, parts: ps.parts } : null;
  }

  // ...and the shot picked below goes along with it, unless the one picked is being changed: its panel stays put while
  // something in it is being pressed or typed, or has words that were not used yet
  function followThrough() {
    var video = stageVideo(), whole = A.through && wholeOf(A.playingPart);
    if (!whole || !video || video.readyState < 1 || video.seeking || document.querySelector('.anim-shot-insp :active, .anim-shot-prompt:focus') ||
        typedFor(whole.name, whole.parts[A.playingPart.index])) { return; }
    var on = 0;
    whole.parts.forEach(function (p) { if (p.cut <= video.currentTime + 0.02) { on = p.index; } });
    if (on === A.playingPart.index) { return; }
    A.playingPart = { name: whole.name, index: on };
    A.through = { name: whole.name, index: on };
    A.shotsSig = '';
    repaintFoot();
  }

  // The clip before or after the one on the stage (way 0: whether there is another at all)
  function stepClip(way, play) {
    var ps = A.playingPart && A.data && A.data.parts && A.data.parts[A.playingPart.name];
    var made = ((ps && ps.parts) || []).filter(function (p) { return p.done && p.has_clip; });
    if (!way) { return made.length > 1; }
    var at = made.map(function (p) { return p.index; }).indexOf(A.playingPart && A.playingPart.index), next = at < 0 ? null : made[at + way];
    if (!next) { return false; }
    A.playingPart = { name: ps.name, index: next.index };
    A.autoPlayNext = play;
    A.shotsSig = '';
    repaintFoot();
    return true;
  }

  /* The sound of what is on the stage is the song's, from the bottom player (app.js, songVideo): a stretch of it for a
     clip or a shot.  The bottom player may be playing the same song without the stage having asked for it, and is then
     left alone (`held`). */
  function songBegins() { return Number(A.span && A.span.start) || 0; }
  function songTake() {
    if (!A.takeId || !A.span) { return null; }
    var take = typeof window.takeById === 'function' ? window.takeById(A.takeId) : null;
    if (take) { A.take = take; }
    return A.take && String(A.take.id) === String(A.takeId) ? A.take : null;
  }
  function setSong(video) {
    A.song = window.songVideo(video, {
      take: songTake,
      begins: songBegins,
      ends: function () {
        var secs = Number(A.span && A.span.seconds), song = document.getElementById('audio').duration;
        // a little before the song's own end, or the bottom player would go on to something else
        return Math.min(secs ? songBegins() + secs : Infinity, isFinite(song) && song ? song - 0.1 : Infinity);
      },
      shown: function () { return Boolean(stageVideo()) && !(window.Visualizer && window.Visualizer.isOpen); },
      held: function () { return Boolean(A.held); },
      play: startSong,
      over: function () {
        if (A.playingPart && !A.through && A.playThrough) {
          A.flowing = true;
          if (!stepClip(1, true)) { A.flowing = false; A.song.pause(); }
          return;
        }
        // A shot goes round.  A whole video being played through stops at its end, as the last shot does
        if (A.through) { A.song.pause(); } else { A.song.goto(0); }
      }
    });
    document.getElementById('audio').addEventListener('play', function () {
      if (String(window.State.loadedId) !== String(A.takeId)) { A.held = false; }      // another song was started
    });
  }
  function startSong(at) {
    A.held = true;
    if (songTake()) { A.song.start(at); return; }
    var takeId = A.takeId;      // a take the library's list does not hold
    api('/api/takes/' + encodeURIComponent(takeId)).then(function (take) {
      if (A.takeId !== takeId) { return; }
      A.take = take;
      A.song.start(at);
    }).catch(function () { A.held = false; });
  }
  // The stage is left, or has nothing on it: its song stops with it
  function letGo() {
    stopHearing(true);
    if (A.song) { A.song.pause(); A.song.want = null; }
    A.held = false;
  }

  /* A video saved from here has the take's mastering in it, as one from Save has: the rack puts it in, in this page. */
  function download(event) {
    var link = event.target.closest('[data-anim-download]'), rack = window.Rack;
    if (!link || !rack || !rack.renderAndDownload || link.dataset.plain) { return; }
    event.preventDefault();
    var takeId = A.takeId, plain = function () {      // nothing to put in: the file as it is
      link.dataset.plain = '1';
      link.click();
      delete link.dataset.plain;
    };
    Promise.resolve(rack.flushSave()).then(function () { return rack.hasActiveMasteringAsync(takeId); }).then(function (mastered) {
      if (!mastered) { plain(); return null; }
      var take = songTake() || {}, work = window.pageWork(t('Saving “{title}”', { title: take.title || t('the take') }), t('Mastering in this page'), null, takeId);
      return rack.renderAndDownload(takeId, 'mp4', false, false, function (stage) {
        work.update(stage === 'encode' ? t('Making the {value}', { value: t('video file') }) : t('Mastering in this page'), null);
      }, false, true, link.dataset.animDownload).then(work.done, function (err) { work.done(); throw err; });
    }).catch(function (err) { failed(new Error(t('Could not master the file, so nothing was saved: {value}', { value: (err && err.message) || err }))); });
  }
  document.addEventListener('click', download);

  // Our own controls (videoplayer.js, loaded the first time there is a stage); the browser's if they cannot be had
  function setPlayer(video) {
    loadScript('videoplayer.js', function () {
      A.player = window.VideoPlayer.attach(video, {
        media: A.song.media,
        shots: function () {
          var ps = (!A.playingPart || A.through) && !A.playingVersion && A.data && A.data.parts && A.data.parts[A.through ? A.through.name : A.playing];
          return ps && ps.complete ? ps.parts.map(function (p) {
            // an app not started again yet has only the planned time, a frame or two before the cut
            return { index: p.index, at: p.cut != null ? p.cut : p.index ? p.at - ps.start + 0.1 : 0 };
          }) : [];
        },
        step: function (way) { return stepClip(way, !A.song.media.paused); },
        pick: function (index) {
          A.playingPart = { name: A.through ? A.through.name : A.playing, index: index };
          A.song.pause();      // or the shot to be changed would go by
          A.shotsSig = '';
          repaintFoot();
        }
      });
      repaintFoot();
    }, function () { /* a click on a shot or a video still plays it */ });
  }

  /* The bar between the video and its shots: dragged, it makes one larger and the other smaller.  Until it is, the
     shots take the room they need. */
  var SPLIT_KEY = 'yeufonic-video-split';
  function setSplit(stage, share) {
    stage.classList.toggle('art-stage-split', Boolean(share));
    if (share) { stage.style.setProperty('--anim-split', (share * 100).toFixed(2) + '%'); }
  }
  function splitBar(stage) {
    var bar = document.createElement('div');
    bar.id = 'art-anim-split';
    bar.className = 'art-anim-split';
    bar.setAttribute('role', 'separator');
    bar.setAttribute('aria-orientation', 'horizontal');
    bar.title = t('Drag to make the video larger or smaller. Double-click for the usual size.');
    try { setSplit(stage, Math.max(0, Math.min(0.85, Number(localStorage.getItem(SPLIT_KEY)) || 0))); } catch (e) { /* the usual size */ }
    bar.addEventListener('pointerdown', function (event) {
      if (event.button !== 0) { return; }
      event.preventDefault();
      var wrap = stage.querySelector('.art-canvas-wrap'), from = event.clientY, high = wrap.offsetHeight, share = 0;
      var pad = getComputedStyle(stage), room = stage.clientHeight - parseFloat(pad.paddingTop) - parseFloat(pad.paddingBottom);
      var video = document.getElementById('art-anim-video');
      // no further than where the video is as wide as there is room for
      var most = video && video.videoWidth ? wrap.clientWidth * video.videoHeight / video.videoWidth / room : 1;
      bar.classList.add('dragging');
      if (bar.setPointerCapture) { bar.setPointerCapture(event.pointerId); }
      function move(ev) {
        share = Math.max(0.2, Math.min(0.85, most, (high + ev.clientY - from) / room));
        setSplit(stage, share);
      }
      function end() {
        bar.classList.remove('dragging');
        bar.removeEventListener('pointermove', move);
        bar.removeEventListener('pointerup', end);
        bar.removeEventListener('pointercancel', end);
        if (share) { try { localStorage.setItem(SPLIT_KEY, share.toFixed(4)); } catch (e) { /* for this visit */ } }
      }
      bar.addEventListener('pointermove', move);
      bar.addEventListener('pointerup', end);
      bar.addEventListener('pointercancel', end);
    });
    bar.addEventListener('dblclick', function () {
      try { localStorage.removeItem(SPLIT_KEY); } catch (e) { /* nothing kept */ }
      setSplit(stage, 0);
    });
    return bar;
  }

  // The video on the stage, if there is one to be seen
  function stageVideo() {
    var frame = document.getElementById('art-anim-frame');
    var video = document.getElementById('art-anim-video');
    return frame && video && !frame.classList.contains('hidden') && frame.getClientRects().length && video.currentSrc ? video : null;
  }

  /* While a video is on the stage the player's keys are its own, rather than the bottom player's.  True when it took
     the key. */
  function videoKey(event) { return Boolean(A.player && stageVideo() && A.player.key(event)); }

  function toggleVideo() {
    if (!stageVideo()) { return false; }
    if (A.song.media.paused) { A.song.media.play(); } else { A.song.pause(); }
    return true;
  }

  function leaveStage() {
    flushSave();
    hideZoom();
    A.entered = false;
    A.shotsSig = '';
    var frame = document.getElementById('art-anim-frame');
    var shots = document.getElementById('art-anim-shots');
    var cover = document.getElementById('art-canvas-frame');
    var stage = document.querySelector('#artwork-shell .art-stage');
    if (stage) { stage.classList.remove('art-stage-animate', 'art-stage-scenes'); }
    if (frame) {
      letGo();
      window.dropVideo(frame.querySelector('video'));
      frame.classList.add('hidden');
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
        restore: function (was) {
          mine = was;
          if (A.takeId === takeId) { A.settings = was; saveSoon(); } else { saveNow(takeId, was); }
        },
        closed: function () { flushSave(); A.quick = null; refreshEstimate(); repaint(); },
        previewShot: function (at, seconds) { if (A.takeId === takeId) { start(true, { start: at, seconds: seconds }); } },
        api: api, task: runTask, stopTask: stopTask
      });
    }
    if (window.Storyboard) { go(); return; }
    loadScript('storyboard.js', go, function () { failed(new Error(t('The Storyboard could not be opened.'))); });
  }

  // One of this page's scripts that is not needed until now, of the same version as this one
  function loadScript(file, then, not) {
    var own = document.querySelector('script[src*="/static/animate.js"]');
    var tag = document.createElement('script');
    tag.src = '/static/' + file + (own && own.src.indexOf('?') >= 0 ? own.src.slice(own.src.indexOf('?')) : '');
    tag.onload = then;
    tag.onerror = function () { tag.remove(); not(); };
    document.head.appendChild(tag);
  }

  /* What the Save window asks: whether the take has a whole-song video. */
  function hasVideo(takeId) {
    return api('/api/takes/' + encodeURIComponent(takeId)).then(function (take) { return Boolean(take.video); })
      .catch(function () { return false; });
  }

  window.SingerDetails = { mood: moodSelect, html: detailsHtml, wire: wireDetails, of: detailsOf, set: setDetails, look: lookAtSinger };

  window.ArtAnimate = {
    renderTab: renderTab,
    wireTab: wireTab,
    paintFoot: paintFoot,
    hideFoot: hideFoot,
    paintStage: paintStage,
    leave: leaveStage,
    hasVideo: hasVideo,
    videoKey: videoKey,
    loadScript: loadScript,
    reload: function () { if (A.takeId) { load(A.takeId); } }
  };
})();
