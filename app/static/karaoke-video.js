/* Offline Karaoke MP4 exporter.
   Renders frames using Visualizer.renderKaraokeExportFrame at 30 fps with real
   per-frame FFT audio reactivity, encodes via hardware-accelerated WebCodecs
   H.264 Annex-B (with automatic MJPEG fallback), and sends the video stream to
   POST /api/takes/{id}/karaoke-video for fast ffmpeg audio muxing. */
(function (window, document) {
  'use strict';

  var EXPORT_FPS = 30;
  var FFT_SIZE = 2048;

  function tr(key, vars) {
    if (window && typeof window.t === 'function') { return window.t(key, vars); }
    var out = String(key || '');
    if (vars) {
      Object.keys(vars).forEach(function (k) {
        out = out.replace(new RegExp('\\{' + k + '\\}', 'g'), String(vars[k]));
      });
    }
    return out;
  }

  /* In-place radix-2 Cooley-Tukey FFT (power-of-two length N). */
  function fftInPlace(re, im) {
    var n = re.length;
    var i, j, bit, len, half, ang, wRe, wIm, uRe, uIm, vRe, vIm, curRe, curIm, nxtRe;
    for (i = 1, j = 0; i < n; i++) {
      bit = n >> 1;
      for (; j & bit; bit >>= 1) { j ^= bit; }
      j ^= bit;
      if (i < j) {
        uRe = re[i]; re[i] = re[j]; re[j] = uRe;
        uIm = im[i]; im[i] = im[j]; im[j] = uIm;
      }
    }
    for (len = 2; len <= n; len <<= 1) {
      half = len >> 1;
      ang = -2 * Math.PI / len;
      wRe = Math.cos(ang);
      wIm = Math.sin(ang);
      for (i = 0; i < n; i += len) {
        curRe = 1.0;
        curIm = 0.0;
        for (j = 0; j < half; j++) {
          uRe = re[i + j];
          uIm = im[i + j];
          vRe = re[i + j + half] * curRe - im[i + j + half] * curIm;
          vIm = re[i + j + half] * curIm + im[i + j + half] * curRe;
          re[i + j] = uRe + vRe;
          im[i + j] = uIm + vIm;
          re[i + j + half] = uRe - vRe;
          im[i + j + half] = uIm - vIm;
          nxtRe = curRe * wRe - curIm * wIm;
          curIm = curRe * wIm + curIm * wRe;
          curRe = nxtRe;
        }
      }
    }
  }

  /* Build a reusable per-frame analyser over decoded mono PCM so every visualiser
     and backdrop reacts smoothly to the real audio at export time. */
  function createAudioAnalyser(audioBuffer) {
    var ch0 = audioBuffer.getChannelData(0);
    var ch1 = audioBuffer.numberOfChannels > 1 ? audioBuffer.getChannelData(1) : null;
    var len = ch0.length;
    var sr = audioBuffer.sampleRate;
    var mono = new Float32Array(len);
    var i;
    if (ch1) {
      for (i = 0; i < len; i++) { mono[i] = 0.5 * (ch0[i] + ch1[i]); }
    } else {
      mono.set(ch0);
    }

    var hann = new Float32Array(FFT_SIZE);
    for (i = 0; i < FFT_SIZE; i++) {
      hann[i] = 0.5 * (1 - Math.cos((2 * Math.PI * i) / (FFT_SIZE - 1)));
    }
    var re = new Float32Array(FFT_SIZE);
    var im = new Float32Array(FFT_SIZE);
    var bins = FFT_SIZE >> 1;
    var smoothFreq = new Float32Array(bins);
    var dataFreq = new Uint8Array(bins);
    var dataTime = new Uint8Array(FFT_SIZE);
    var bassHistory = new Float32Array(20);
    var histIdx = 0;
    var beatImpulse = 0;
    var lastBeatFrame = -10;
    var smoothing = 0.68;
    var minDb = -88;
    var maxDb = -16;
    var invDbSpan = 1 / (maxDb - minDb);

    return {
      duration: audioBuffer.duration,
      sampleAt: function (frameIdx, curTime) {
        var center = Math.floor(curTime * sr);
        var start = center - (FFT_SIZE >> 1);
        var k, sIdx, v;
        for (k = 0; k < FFT_SIZE; k++) {
          sIdx = start + k;
          v = (sIdx >= 0 && sIdx < len) ? mono[sIdx] : 0;
          re[k] = v * hann[k];
          im[k] = 0;
          dataTime[k] = Math.max(0, Math.min(255, Math.round((v * 0.5 + 0.5) * 255)));
        }
        fftInPlace(re, im);

        var norm = 1 / (FFT_SIZE * 0.5);
        for (k = 0; k < bins; k++) {
          var mag = Math.sqrt(re[k] * re[k] + im[k] * im[k]) * norm;
          var db = 20 * Math.log10(Math.max(1e-7, mag));
          var scaled = Math.max(0, Math.min(1, (db - minDb) * invDbSpan));
          var prev = smoothFreq[k];
          var val = prev * smoothing + scaled * (1 - smoothing);
          smoothFreq[k] = val;
          dataFreq[k] = Math.round(val * 255);
        }

        // Band energies matching Visualizer's audio reactivity
        var bassSum = 0, midSum = 0, trebleSum = 0;
        for (k = 1; k < 12; k++) { bassSum += dataFreq[k]; }
        for (k = 12; k < 85; k++) { midSum += dataFreq[k]; }
        for (k = 85; k < 260; k++) { trebleSum += dataFreq[k]; }
        var bass = bassSum / (11 * 255);
        var mid = midSum / (73 * 255);
        var treble = trebleSum / (175 * 255);

        var histAvg = 0;
        for (k = 0; k < bassHistory.length; k++) { histAvg += bassHistory[k]; }
        histAvg /= bassHistory.length;
        bassHistory[histIdx] = bass;
        histIdx = (histIdx + 1) % bassHistory.length;

        var beatDetected = false;
        if (bass > Math.max(0.28, histAvg * 1.28) && (frameIdx - lastBeatFrame) >= 8) {
          beatDetected = true;
          beatImpulse = 1.0;
          lastBeatFrame = frameIdx;
        } else {
          beatImpulse *= 0.84;
        }

        return {
          curTime: curTime,
          duration: audioBuffer.duration,
          dataFreq: dataFreq,
          dataTime: dataTime,
          bass: bass,
          mid: mid,
          treble: treble,
          beatDetected: beatDetected,
          beatImpulse: beatImpulse
        };
      }
    };
  }

  /* Load take artwork and build the same blurred + palette structure Visualizer uses. */
  function loadExportArt(artUrl) {
    if (!artUrl) { return Promise.resolve(null); }
    return new Promise(function (resolve) {
      var img = new Image();
      img.crossOrigin = 'anonymous';
      img.onload = function () {
        var scene = { url: artUrl, img: img, ready: false, blur: null, blurBase: null, blurHue: null, glow: '123, 92, 255', hue: 260, opaque: true, palette: null };
        try {
          var blur = document.createElement('canvas');
          blur.width = 1024; blur.height = 1024;
          var bctx = blur.getContext('2d');
          bctx.filter = 'blur(5px) saturate(0.9)';
          bctx.drawImage(img, -16, -16, 1056, 1056);
          scene.blurBase = blur;
          scene.blur = document.createElement('canvas');
          scene.blur.width = 1024; scene.blur.height = 1024;

          var probe = document.createElement('canvas');
          probe.width = 8; probe.height = 8;
          var pctx = probe.getContext('2d');
          pctx.drawImage(img, 0, 0, 8, 8);
          var pal = [];
          for (var py = 0; py < 8; py += 2) {
            for (var px = 0; px < 8; px += 2) {
              var c = pctx.getImageData(px, py, 1, 1).data;
              var up = 255 / Math.max(90, c[0], c[1], c[2]);
              pal.push([Math.min(255, Math.round(c[0] * up)), Math.min(255, Math.round(c[1] * up)), Math.min(255, Math.round(c[2] * up))]);
            }
          }
          scene.palette = pal;
          scene.ready = true;
        } catch (err) {
          scene.ready = false;
        }
        resolve(scene.ready ? scene : null);
      };
      img.onerror = function () { resolve(null); };
      img.src = artUrl;
    });
  }

  /* Probe WebCodecs H.264 Annex-B encoder support at (width, height, fps). */
  async function probeH264Config(width, height, fps) {
    if (typeof window.VideoEncoder !== 'function' || typeof window.VideoFrame !== 'function') {
      return null;
    }
    var candidates = [
      'avc1.640028', // High 4.0 (up to 1080p30)
      'avc1.4d0028', // Main 4.0
      'avc1.420028', // Baseline 4.0
      'avc1.42E01F'  // Baseline 3.1 (720p30)
    ];
    var bitrate = width >= 1920 ? 5500000 : 3200000;
    for (var i = 0; i < candidates.length; i++) {
      var cfg = {
        codec: candidates[i],
        width: width,
        height: height,
        bitrate: bitrate,
        framerate: fps,
        avc: { format: 'annexb' }
      };
      try {
        var sup = await window.VideoEncoder.isConfigSupported(cfg);
        if (sup && sup.supported) { return cfg; }
      } catch (err) { /* try next */ }
    }
    return null;
  }

  function canvasToJpegBytes(canvas, quality) {
    return new Promise(function (resolve, reject) {
      canvas.toBlob(function (blob) {
        if (!blob) { reject(new Error('Could not encode JPEG frame')); return; }
        blob.arrayBuffer().then(function (buf) { resolve(new Uint8Array(buf)); }, reject);
      }, 'image/jpeg', quality);
    });
  }

  function snapshotVisualizer(vis) {
    return {
      currentTake: vis.currentTake,
      mode: vis.mode,
      lyricsLines: vis.lyricsLines,
      hasTimings: vis.hasTimings,
      hasLrcTimings: vis.hasLrcTimings,
      hasDirectSync: vis.hasDirectSync,
      parsedAbcModel: vis.parsedAbcModel,
      dataFreq: vis.dataFreq,
      dataTime: vis.dataTime,
      bassEnergy: vis.bassEnergy,
      midEnergy: vis.midEnergy,
      trebleEnergy: vis.trebleEnergy,
      beatDetected: vis.beatDetected,
      beatImpulse: vis.beatImpulse,
      motionState: vis.motionState,
      artLevel: vis.artLevel,
      artLevelAt: vis.artLevelAt,
      lastTime: vis.lastTime,
      _exporting: vis._exporting,
      _exportTime: vis._exportTime,
      _exportMotion: vis._exportMotion
    };
  }

  function restoreVisualizer(vis, snap) {
    Object.keys(snap).forEach(function (k) { vis[k] = snap[k]; });
  }

  var KaraokeVideo = {
    busy: false,

    exportTake: async function (take, opts) {
      if (!take || !take.id) { throw new Error('No take selected'); }
      if (!window.Visualizer || typeof window.Visualizer.renderKaraokeExportFrame !== 'function') {
        throw new Error('Visualizer is not ready');
      }
      if (this.busy) {
        throw new Error('A karaoke video export is already in progress');
      }
      this.busy = true;

      var resolution = (opts && opts.resolution) || '1080p';
      var width = resolution === '720p' ? 1280 : 1920;
      var height = resolution === '720p' ? 720 : 1080;
      var fps = EXPORT_FPS;
      var bgType = (opts && opts.bgType) || 'backdrop';
      var backdrop = (opts && opts.backdrop) || 'dust';
      var visualizer = (opts && opts.visualizer) || 'wave';
      var showTitle = opts && opts.showTitle !== undefined ? Boolean(opts.showTitle) : true;
      var showTimer = opts && opts.showTimer !== undefined ? Boolean(opts.showTimer) : true;

      var work = typeof window.pageWork === 'function'
        ? window.pageWork(tr('Karaoke video: {title}', { title: take.title || tr('take') }), tr('Preparing audio and lyrics'), 0.02, take.id)
        : null;

      var vis = window.Visualizer;
      var savedVis = snapshotVisualizer(vis);
      var audioCtx = null;

      try {
        // 1. Check if the Mastering Rack is active for this take; if so, render the mastered WAV
        // so both the visualiser FFT and the final MP4 carry the mastered sound.
        var masteredWav = null;
        if (window.Rack && typeof window.Rack.renderMasterWav === 'function') {
          if (typeof window.Rack.flushSave === 'function') {
            try { await window.Rack.flushSave(); } catch (e) {}
          }
          var isMastered = false;
          try {
            if (typeof window.Rack.hasActiveMasteringAsync === 'function') {
              isMastered = await window.Rack.hasActiveMasteringAsync(take.id);
            } else if (typeof window.Rack.hasActiveMastering === 'function') {
              isMastered = Boolean(window.Rack.hasActiveMastering(take.id));
            }
          } catch (e) { isMastered = false; }
          if (isMastered) {
            if (work) { work.update(tr('Mastering audio in this page'), 0.03); }
            masteredWav = await window.Rack.renderMasterWav(take.id);
          }
        }

        // Fetch full take details (GET /api/takes omits abc), beats, artwork, and raw audio in parallel
        var detailsPromise = take.abc
          ? Promise.resolve(null)
          : fetch('/api/takes/' + encodeURIComponent(take.id))
              .then(function (r) { return r.ok ? r.json() : null; })
              .catch(function () { return null; });
        var audioBufPromise = masteredWav
          ? masteredWav.arrayBuffer()
          : fetch('/api/takes/' + encodeURIComponent(take.id) + '/audio').then(function (r) {
              if (!r.ok) { throw new Error('Could not load take audio (HTTP ' + r.status + ')'); }
              return r.arrayBuffer();
            });
        var beatsPromise = fetch('/api/takes/' + encodeURIComponent(take.id) + '/beats')
          .then(function (r) { return r.ok ? r.json() : null; })
          .catch(function () { return null; });
        var syncPromise = fetch('/api/takes/' + encodeURIComponent(take.id) + '/sync-lyrics')
          .then(function (r) { return r.ok ? r.json() : null; })
          .catch(function () { return null; });
        var artPromise = (bgType === 'artwork' || bgType === 'backdrop') && take.art
          ? loadExportArt(take.art)
          : Promise.resolve(null);

        var results = await Promise.all([audioBufPromise, beatsPromise, artPromise, detailsPromise, syncPromise]);
        var audioBufRaw = results[0];
        var beatsData = results[1];
        var artScene = results[2];
        var fullTake = results[3];
        var syncData = results[4];
        var exportTake = fullTake
          ? Object.assign({}, take, {
              abc: fullTake.abc || take.abc || '',
              lyrics: fullTake.lyrics || take.lyrics || '',
              duration: fullTake.duration || take.duration
            })
          : take;

        if (work) { work.update(tr('Analysing audio'), 0.06); }
        var AudioCtx = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AudioCtx();
        var decoded = await audioCtx.decodeAudioData(audioBufRaw);
        var analyser = createAudioAnalyser(decoded);

        // 2. Seed Visualizer with this take's lyrics, direct waveform sync, and beats (without touching live playback)
        if (syncData && syncData.has && Array.isArray(syncData.lines) && syncData.lines.length && vis.syncCache) {
          vis.syncCache[take.id] = syncData;
        }
        if (beatsData && Array.isArray(beatsData.beats) && beatsData.beats.length && vis.beatsCache) {
          vis.beatsCache[take.id] = beatsData;
        }
        vis.currentTake = exportTake;
        vis.motionState = null;
        vis.artLevel = 0;
        vis.artLevelAt = 0;
        vis.parseLyrics();

        // 3. Prepare offscreen canvas and probe WebCodecs H.264 encoder
        var canvas = document.createElement('canvas');
        canvas.width = width;
        canvas.height = height;
        var ctx = canvas.getContext('2d', { alpha: false });
        var totalFrames = Math.max(1, Math.ceil(analyser.duration * fps));
        var frameOpts = {
          bgType: bgType,
          backdrop: backdrop,
          visualizer: visualizer,
          artScene: artScene,
          showTitle: showTitle,
          showTimer: showTimer
        };

        var h264Cfg = await probeH264Config(width, height, fps);
        var codec = h264Cfg ? 'h264' : 'mjpeg';
        var chunks = [];
        var encoderError = null;

        if (h264Cfg) {
          var encoder = new window.VideoEncoder({
            output: function (chunk) {
              var buf = new Uint8Array(chunk.byteLength);
              chunk.copyTo(buf);
              chunks.push(buf);
            },
            error: function (err) {
              encoderError = err;
            }
          });
          encoder.configure(h264Cfg);

          for (var f = 0; f < totalFrames; f++) {
            if (encoderError) { throw encoderError; }
            var curTime = f / fps;
            var frameState = analyser.sampleAt(f, curTime);
            vis.renderKaraokeExportFrame(ctx, width, height, frameState, frameOpts);

            var vf = new window.VideoFrame(canvas, {
              timestamp: Math.round((f * 1000000) / fps),
              duration: Math.round(1000000 / fps)
            });
            encoder.encode(vf, { keyFrame: (f % (fps * 2)) === 0 });
            vf.close();

            // Keep encoder queue bounded and UI responsive
            if (encoder.encodeQueueSize > 16) {
              await new Promise(function (r) { setTimeout(r, 8); });
            } else if ((f % 15) === 0) {
              await new Promise(function (r) { setTimeout(r, 0); });
            }
            if (work && (f % 15) === 0) {
              var pct = 0.08 + 0.78 * (f / totalFrames);
              work.update(tr('Rendering karaoke video ({fps} fps)', { fps: fps }), pct);
            }
          }
          if (work) { work.update(tr('Finalising video stream'), 0.88); }
          await encoder.flush();
          encoder.close();
          if (encoderError) { throw encoderError; }
        } else {
          // MJPEG fallback for browsers without WebCodecs H.264
          for (var mf = 0; mf < totalFrames; mf++) {
            var mTime = mf / fps;
            var mState = analyser.sampleAt(mf, mTime);
            vis.renderKaraokeExportFrame(ctx, width, height, mState, frameOpts);
            var jpg = await canvasToJpegBytes(canvas, 0.88);
            chunks.push(jpg);
            if (work && (mf % 10) === 0) {
              work.update(tr('Rendering karaoke frames'), 0.08 + 0.76 * (mf / totalFrames));
            }
          }
        }

        // 4. Upload video stream (plus mastered WAV when active) for fast ffmpeg audio muxing -> MP4 download
        if (work) { work.update(tr('Muxing audio into MP4'), 0.92); }
        var streamBlob = new Blob(chunks, { type: 'application/octet-stream' });
        chunks = null;
        var uploadBody;
        if (masteredWav) {
          uploadBody = new FormData();
          uploadBody.append('video_file', streamBlob, 'video.' + codec);
          uploadBody.append('audio_file', masteredWav, 'master.wav');
          masteredWav = null;
        } else {
          uploadBody = streamBlob;
        }
        var muxResp = await fetch(
          '/api/takes/' + encodeURIComponent(take.id) + '/karaoke-video?fps=' + fps + '&codec=' + codec,
          { method: 'POST', body: uploadBody }
        );
        if (!muxResp.ok) {
          var detail = '';
          try { var j = await muxResp.json(); detail = j.detail || ''; } catch (e) {}
          throw new Error(detail || ('Server mux failed (HTTP ' + muxResp.status + ')'));
        }
        var mp4Blob = await muxResp.blob();
        if (work) { work.finish(tr('Karaoke video saved'), tr('Done'), 3500); work = null; }

        var url = URL.createObjectURL(mp4Blob);
        var safeTitle = String(take.title || 'karaoke').replace(/[^\w \-_]+/g, '').trim() || 'karaoke';
        var a = document.createElement('a');
        a.href = url;
        a.download = safeTitle + ' - karaoke.mp4';
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
      } catch (err) {
        if (work) { work.done(); work = null; }
        throw err;
      } finally {
        restoreVisualizer(vis, savedVis);
        if (audioCtx) {
          try { audioCtx.close(); } catch (e) {}
        }
        this.busy = false;
      }
    }
  };

  window.KaraokeVideo = KaraokeVideo;
})(typeof window !== 'undefined' ? window : null, typeof document !== 'undefined' ? document : null);
