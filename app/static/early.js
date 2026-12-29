/* Takes heard while they are still being made (Settings, Play while rendering).

   The server sends the opening of a song while the engine is still writing the rest, and goes on into the finished
   take when it is ready, as one recording (app/early.py).  So the player is given one address and plays it to the end.
   What a recording that is still growing cannot do is say how long it is, or be moved about in: until the take is
   finished the bar shows no length, and after that moving about in it changes the player over to the take itself. */
(function () {
  'use strict';

  var ASK_EVERY = 400;
  var timer = null;
  var asking = false;
  var begun = null;          // the render that has been started already: it is not started twice
  var wanted = null;         // the take playTake is to play as it is made, whatever it held before
  var finished = {};         // takes whose stream is loaded and which are done, as the server has them
  var checking = false;
  var going = null;          // where to go in the finished take once the player has it

  function player() { return document.getElementById('audio'); }

  /* The take whose growing recording is in the player, or null. */
  function current() {
    var audio = player();
    var at = /\/api\/takes\/([^/?]+)\/early$/.exec((audio && audio.getAttribute('src')) || '');
    return at ? decodeURIComponent(at[1]) : null;
  }

  function audioUrl(take) {
    return '/api/takes/' + encodeURIComponent(take.id) + '/audio' + (take.normalised ? '?level=normalised' : '');
  }

  /* The address of a take that can only be heard as it is made, or null for one played from its file. */
  function url(take) {
    var live = take && take.live && take.live.early;
    if (!take || !(wanted === take.id || (live && !take.has_audio))) { return null; }
    wanted = null;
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
    var on = setting('playback.early', 'off') === 'on' && Boolean(rendering);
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
      if (audio.paused || audio.loop) { change(audio.currentTime, !audio.paused); }
      updateTimes();
      paintTransport();
    } catch (err) { /* asked again with the next look */ } finally { checking = false; }
  }

  window.Early = {
    url: url,
    play: play,
    watch: watch,
    current: current,
    change: change,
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
    /* How long the take in the player is, when the player cannot tell: NaN until it is finished. */
    length: function () { var take = finished[current()]; return take ? take.duration || NaN : NaN; }
  };
})();

/* The length of what is in the player, and moving about in it, for a take that may still be growing. */
function songLength() {
  var audio = $('audio');
  if (audio.duration && isFinite(audio.duration)) { return audio.duration; }
  return window.Early ? window.Early.length() : NaN;
}

function songSeek(at) {
  var audio = $('audio');
  if (window.Early && window.Early.goTo(at)) { return; }
  if (window.Early && window.Early.current()) { window.Early.change(at, !audio.paused && !audio.ended); return; }
  audio.currentTime = at;
}
