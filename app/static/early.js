/* Takes heard while they are still being made (Settings, Play while rendering).

   The server sends the opening of a song while the engine is still writing the rest, and goes on into the finished
   take when it is ready, as one recording (app/early.py).  So the player is given one address and plays it to the end.
   A recording that is still growing cannot say how long it is, or be moved about in by the browser.  So the bar is
   drawn over the length the score says, as far as the song has got, and a move inside that asks the server for the
   same recording from there on.  The player's clock then starts again from nothing: `currentTime` below puts back
   where in the song it began, so the rest of the page reads and sets the song's own time as it does for any take.
   Once the take is finished, a move changes the player over to the take itself. */
(function () {
  'use strict';

  var ASK_EVERY = 400;
  var SPARE = 2;             // seconds kept between a move and the end of what there is, or it would stop where it lands
  var SETTLES = 120;         // ms a drag along the bar has to rest for before the player follows it
  var timer = null;
  var asking = false;
  var begun = null;          // the render that has been started already: it is not started twice
  var wanted = null;         // the take playTake is to play as it is made, whatever it held before
  var finished = {};         // takes whose stream is loaded and which are done, as the server has them
  var checking = false;
  var going = null;          // where to go in the finished take once the player has it
  var made = null;           // {id, seconds, length}: how much there is of the take being made, and how long it is to be
  var drawn = null;          // what the bar was last drawn for
  var moving = null;         // {id, at, play, timer}: where in an unfinished take the player is on its way to

  function player() { return document.getElementById('audio'); }

  /* The growing recording in the player: whose it is, and where in the song it began. */
  function source() {
    var audio = player();
    var at = /\/api\/takes\/([^/?]+)\/early(?:\?from=([\d.]+))?$/.exec((audio && audio.getAttribute('src')) || '');
    return at ? { id: decodeURIComponent(at[1]), from: Number(at[2]) || 0 } : null;
  }

  function current() { var now = source(); return now ? now.id : null; }

  function growing() { var id = current(); return Boolean(id && !finished[id]); }

  /* The player's clock as the song's. */
  function keepTime(audio) {
    var own = audio && window.HTMLMediaElement && Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'currentTime');
    if (!own) { return; }
    Object.defineProperty(audio, 'currentTime', {
      configurable: true,
      get: function () {
        var now = source();
        if (!now) { return own.get.call(audio); }
        return moving && moving.id === now.id ? moving.at : own.get.call(audio) + now.from;
      },
      set: function (at) { if (source()) { move(at); } else { own.set.call(audio, at); } }
    });
  }

  /* To another moment of the song, as far as it has been made. */
  function move(at) {
    var id = current(), audio = player();
    var play = moving && moving.id === id ? moving.play : !audio.paused && !audio.ended;
    if (finished[id]) { stay(); change(at, play); return; }
    if (!made || made.id !== id) { return; }
    at = Math.max(0, Math.min(Number(at) || 0, made.seconds - SPARE));
    stay();
    moving = { id: id, at: at, play: play, timer: setTimeout(land, SETTLES) };
  }

  function stay() { if (moving) { clearTimeout(moving.timer); moving = null; } }

  function land() {
    var to = moving, audio = player();
    if (!to || current() !== to.id) { stay(); return; }
    if (finished[to.id]) { stay(); change(to.at, to.play); return; }
    var here = function () { audio.removeEventListener('loadedmetadata', here); if (moving === to) { moving = null; } };
    audio.addEventListener('loadedmetadata', here);
    State.playRequestedAt = Date.now();      // as in change()
    audio.src = '/api/takes/' + encodeURIComponent(to.id) + '/early?from=' + to.at.toFixed(2);
    if (to.play) { audio.play().catch(function () {}); }
  }

  /* More of the take being made: the bar shows it. */
  async function grown(now) {
    made = now;
    var key = now.id + ' ' + now.seconds;
    if (current() !== now.id || finished[now.id] || drawn === key) { return; }
    drawn = key;
    try {
      var shape = await api('/api/takes/' + encodeURIComponent(now.id) + '/early/peaks');
      if (current() !== now.id || finished[now.id]) { return; }
      wave.peaks = shape.peaks;
      wave.rmss = shape.rms;
      syncWaveRatio();
      drawWave();
      updateTimes();
    } catch (err) { /* drawn with the next of it, or once it is finished */ }
  }

  function audioUrl(take) {
    return '/api/takes/' + encodeURIComponent(take.id) + '/audio' + (take.normalised ? '?level=normalised' : '');
  }

  /* The address of a take that can only be heard as it is made, or null for one played from its file. */
  function url(take) {
    var live = take && take.live && take.live.early;
    if (!take || !(wanted === take.id || (live && !take.has_audio))) { return null; }
    wanted = null;
    drawn = null;
    stay();
    return '/api/takes/' + encodeURIComponent(take.id) + '/early';
  }

  /* The player given the finished take in place of the growing one, at the same moment of it. */
  function change(at, play) {
    var take = finished[current()];
    var audio = player();
    if (!take) { return false; }
    State.playRequestedAt = Date.now();      // the pause that a new address fires is not the person's
    going = { id: take.id, at: at };
    audio.src = audioUrl(take);
    audio.addEventListener('loadedmetadata', function () {
      var to = going && going.id === State.loadedId ? going.at : null;
      going = null;
      if (to !== null) { audio.currentTime = Math.max(0, Math.min(to, (audio.duration || to) - 0.05)); }
      updateTimes();
    }, { once: true });
    if (play) { audio.play().catch(function () {}); }
    return true;
  }

  function sounding() {
    var audio = player();
    return Boolean((audio && !audio.paused && !audio.ended) ||
      (window.Jam && window.Jam.isSyncPlaying && window.Jam.isSyncPlaying()) ||
      (window.PianoRoll && window.PianoRoll.isPlaying) || (window.Refine && window.Refine.isPlaying));
  }

  function play(take) {
    wanted = take.id;
    delete finished[take.id];                // heard before, and being made again
    State.loadedId = null;                   // an earlier render of it may be what the player holds
    playTake(take.id, take);
  }

  async function ask() {
    if (asking) { return; }
    asking = true;
    try {
      var now = await api('/api/early');
      if (!now.id || now.seconds === null) { begun = null; return; }
      if (window.Jam && window.Jam.earlySeconds) { window.Jam.earlySeconds(now.id, now.seconds); }
      grown(now);
      if (begun === now.id) { return; }
      begun = now.id;
      if (window.Jam && window.Jam.heardEarly && window.Jam.heardEarly(now.id)) { return; }
      if (sounding()) { loadTakes(); return; }     // its card has a Play button meanwhile
      play(takeById(now.id) || await api('/api/takes/' + encodeURIComponent(now.id)));
      loadTakes();
    } catch (err) { /* the next one will do */ } finally { asking = false; }
  }

  /* With each look at the server's state: whether to listen out for a render's sound, and whether the take being
     heard is finished. */
  function watch(job) {
    var rendering = job && job.kind === 'render' ? job.id : null;
    var on = setting('playback.early', 'on') === 'on' && Boolean(rendering);
    if (on && !timer) { timer = setInterval(ask, ASK_EVERY); ask(); }
    if (!on && timer) { clearInterval(timer); timer = null; begun = null; }
    var id = current();
    if (id && id !== rendering && !finished[id] && !checking) { settle(id); }
  }

  async function settle(id) {
    checking = true;
    try {
      var take = await api('/api/takes/' + encodeURIComponent(id));
      if (current() !== id || take.status === 'queued' || take.status === 'running') { return; }
      var audio = player();
      if (take.status !== 'done' || !take.has_audio) {      // stopped, or it failed: nothing more is coming
        stay();
        audio.pause();
        audio.removeAttribute('src');
        audio.load();
        if (State.playing === id) { State.playing = null; }
        State.loadedId = null;
        paintTakes();
        paintTransport();
        return;
      }
      take = finished[id] = Object.assign({}, State.loadedId === id ? State.loadedTake : null, take);    // a Jam pass keeps its label
      if (State.loadedId === id) {
        State.loadedTake = take;
        $('np-meta').textContent = (take._jamLabel ? take._jamLabel + ' \u00B7 ' : '') + secs(take.duration || 0);
        loadWave(audioUrl(take), audioUrl(take).replace('/audio', '/peaks'), { keepRatio: true, keepLoop: true });
        if (window.Visualizer && window.Visualizer.setTake) { window.Visualizer.setTake(take); }
      }
      // At rest, or cut off: a move can ask for more of a recording the server had just let go.
      if (audio.paused || audio.loop || audio.error) {
        var at = audio.currentTime, play = moving ? moving.play : !audio.paused;
        stay();
        change(at, play);
      }
      updateTimes();
      paintTransport();
    } catch (err) { /* asked again with the next look */ } finally { checking = false; }
  }

  window.Early = {
    url: url,
    play: play,
    watch: watch,
    current: current,
    growing: growing,
    move: move,
    /* A move while the player is still taking the finished take up: it goes there instead.  False when it is not. */
    goTo: function (at) {
      if (!going || going.id !== State.loadedId) { return false; }
      going.at = at;
      return true;
    },
    /* Whether a take is being heard and is not finished: nothing can be asked about its sound yet. */
    making: function (id) {
      return Boolean((current() === id && !finished[id]) || (window.Jam && window.Jam.isPartial && window.Jam.isPartial(id)));
    },
    /* How long the take in the player is, when the player cannot tell: what its score says until it is finished. */
    length: function () {
      var id = current(), take = finished[id];
      if (take) { return take.duration || NaN; }
      return id && made && made.id === id ? made.length || NaN : NaN;
    }
  };

  keepTime(player());
})();
