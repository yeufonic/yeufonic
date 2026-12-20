"""Rust WASM Mastering Rack DSP & Unified AudioWorklet Strip verification tests.

Exercises the compiled app/static/wasm/rack-dsp.wasm binary in Node.js across
all 6 DSP modules plus the unified StripDsp C-ABI, verifies the global
WEBAUDIO | WASM rack header switch & single-worklet routing (with 2-hop
pre/post-Space split when 3D Space is active), and verifies OfflineAudioContext
lookahead latency compensation.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app" / "static"
WASM_PATH = STATIC / "wasm" / "rack-dsp.wasm"
WORKLET_PATH = STATIC / "rack-worklet.js"
RACK_JS = STATIC / "rack.js"
STYLES_CSS = STATIC / "styles.css"


def run_node(script: str) -> dict:
    proc = subprocess.run(
        ["node", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout.strip())


def test_wasm_binary_exists_and_compact():
    assert WASM_PATH.exists(), f"Missing compiled WASM binary: {WASM_PATH}"
    size = WASM_PATH.stat().st_size
    assert 8_000 < size < 260_000, f"Unexpected WASM size: {size} bytes"
    assert WORKLET_PATH.exists(), f"Missing AudioWorklet: {WORKLET_PATH}"


def test_static_wasm_and_worklet_mime_types(client):
    wasm_res = client.get("/static/wasm/rack-dsp.wasm")
    assert wasm_res.status_code == 200
    assert "application/wasm" in wasm_res.headers.get("content-type", "")
    assert wasm_res.headers.get("cache-control") == "no-cache"

    wk_res = client.get("/static/rack-worklet.js")
    assert wk_res.status_code == 200
    ct = wk_res.headers.get("content-type", "")
    assert ("javascript" in ct), f"Unexpected worklet MIME type: {ct}"
    assert wk_res.headers.get("cache-control") == "no-cache"


def test_wasm_binary_dsp_brickwall_lufs_and_cpu():
    """Verify compiled dsp_* exports (670 4x true-peak brickwall limiter + LUFS/dBTP)."""
    script = f"""
const fs = require('fs');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
(async () => {{
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 48000;
  const handle = exp.dsp_create(sr);
  const latency = exp.dsp_latency_samples(handle) >>> 0;

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.dsp_in_l(handle), 512),
      inR: new Float32Array(buf, exp.dsp_in_r(handle), 512),
      outL: new Float32Array(buf, exp.dsp_out_l(handle), 512),
      outR: new Float32Array(buf, exp.dsp_out_r(handle), 512),
      meters: new Float32Array(buf, exp.dsp_meters(handle), 6),
    }};
  }}

  // 1a. Brickwall +3 dBTP inter-sample peak torture test (+6 dB drive -> -1.0 dBTP ceiling, warmth OFF)
  exp.dsp_set_limiter(handle, 1, 6.0, -1.0, 0.08, 0, 1);
  let maxTpL = -120, maxTpR = -120, maxGr = 0;
  const total1 = 4096;
  for (let start = 0; start < total1; start += 128) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const n = start + i;
      const s = Math.sin(0.5 * Math.PI * n + 0.25 * Math.PI) * Math.SQRT2;
      const clipped = Math.max(-1, Math.min(1, s));
      v.inL[i] = clipped;
      v.inR[i] = clipped;
    }}
    exp.dsp_process(handle, 128);
    const mv = views().meters;
    if (start >= 512) {{
      if (mv[0] > maxGr) maxGr = mv[0];
      if (mv[1] > maxTpL) maxTpL = mv[1];
      if (mv[2] > maxTpR) maxTpR = mv[2];
    }}
  }}

  // 1b. Same torture test with 4x band-limited Tube Warmth ON
  exp.dsp_reset(handle);
  exp.dsp_set_limiter(handle, 1, 6.0, -1.0, 0.08, 1, 1);
  let maxTpWarm = -120, maxGrWarm = 0;
  for (let start = 0; start < total1; start += 128) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const n = start + i;
      const s = Math.sin(0.5 * Math.PI * n + 0.25 * Math.PI) * Math.SQRT2;
      const clipped = Math.max(-1, Math.min(1, s));
      v.inL[i] = clipped;
      v.inR[i] = clipped;
    }}
    exp.dsp_process(handle, 128);
    const mv = views().meters;
    if (start >= 512) {{
      if (mv[0] > maxGrWarm) maxGrWarm = mv[0];
      const tp = Math.max(mv[1], mv[2]);
      if (tp > maxTpWarm) maxTpWarm = tp;
    }}
  }}

  // 2. Transparent passthrough below ceiling (-12 dBFS 1 kHz sine)
  exp.dsp_reset(handle);
  exp.dsp_set_limiter(handle, 1, 0.0, -0.1, 0.08, 0, 1);
  let eIn = 0, eOut = 0, transGr = 0;
  for (let start = 0; start < 2048; start += 128) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const s = 0.25 * Math.sin(2 * Math.PI * 1000 * (start + i) / sr);
      v.inL[i] = s;
      v.inR[i] = s;
      if (start >= 512) eIn += s * s;
    }}
    exp.dsp_process(handle, 128);
    const post = views();
    if (start >= 512) {{
      for (let i = 0; i < 128; i++) eOut += post.outL[i] * post.outL[i];
      if (post.meters[0] > transGr) transGr = post.meters[0];
    }}
  }}
  const transGainDb = 10 * Math.log10(eOut / eIn);

  // 3. ITU-R BS.1770-4 LUFS calibration (-14.0 LUFS 997 Hz stereo sine)
  exp.dsp_reset(handle);
  exp.dsp_set_limiter(handle, 1, 0.0, -0.1, 0.08, 0, 1);
  const amp14 = Math.pow(10, -14.0 / 20);
  const blocks4s = Math.ceil((sr * 4) / 128);
  for (let b = 0; b < blocks4s; b++) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const s = amp14 * Math.sin(2 * Math.PI * 997 * (b * 128 + i) / sr);
      v.inL[i] = s;
      v.inR[i] = s;
    }}
    exp.dsp_process(handle, 128);
  }}
  const mvLufs = views().meters;
  const lufsM = mvLufs[3];
  const lufsI = mvLufs[5];

  // Reset meters clears Integrated LUFS
  exp.dsp_reset_meters(handle);
  const lufsIAfterReset = views().meters[5];

  // 4. CPU performance: 5 seconds of 48 kHz stereo in 128-frame blocks
  const t0 = Date.now();
  const perfBlocks = Math.ceil((sr * 5) / 128);
  for (let b = 0; b < perfBlocks; b++) {{
    exp.dsp_process(handle, 128);
  }}
  const cpuMs = Date.now() - t0;

  exp.dsp_destroy(handle);
  console.log(JSON.stringify({{
    latency, maxTpL, maxTpR, maxGr, maxTpWarm, maxGrWarm, transGainDb, transGr, lufsM, lufsI, lufsIAfterReset, cpuMs
  }}));
}})();
"""
    got = run_node(script)
    assert got["latency"] == 96, f"Expected 96 samples (2 ms @ 48 kHz), got {got['latency']}"
    assert got["maxTpL"] <= -0.98, f"True-peak L exceeded -1.0 dBTP ceiling: {got['maxTpL']}"
    assert got["maxTpR"] <= -0.98, f"True-peak R exceeded -1.0 dBTP ceiling: {got['maxTpR']}"
    assert got["maxGr"] > 8.0, f"Expected > 8 dB GR without warmth, got {got['maxGr']}"
    assert got["maxTpWarm"] <= -0.98, f"True-peak (warmth ON) exceeded -1.0 dBTP ceiling: {got['maxTpWarm']}"
    assert got["maxGrWarm"] > 2.0, f"Expected > 2 dB GR with warmth, got {got['maxGrWarm']}"
    assert abs(got["transGainDb"]) < 0.05, f"Passband gain drift: {got['transGainDb']} dB"
    assert got["transGr"] < 0.02, f"Unexpected GR below ceiling: {got['transGr']}"
    assert abs(got["lufsM"] - (-14.0)) < 0.25, f"LUFS M off: {got['lufsM']}"
    assert abs(got["lufsI"] - (-14.0)) < 0.25, f"LUFS I off: {got['lufsI']}"
    assert got["lufsIAfterReset"] <= -119.0, f"LUFS I did not reset: {got['lufsIAfterReset']}"
    assert got["cpuMs"] < 2500, f"5s stereo WASM processing too slow: {got['cpuMs']} ms"


def test_wasm_eq_uncramped_1073_peq_dsp():
    """Verify compiled eq_* WASM exports (2x oversampled uncramped Cytomic SVF 1073 + 7-Band PEQ)."""
    script = f"""
const fs = require('fs');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
(async () => {{
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 44100;
  const h = exp.eq_create(sr);

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.eq_in_l(h), 512),
      inR: new Float32Array(buf, exp.eq_in_r(h), 512),
      outL: new Float32Array(buf, exp.eq_out_l(h), 512),
      outR: new Float32Array(buf, exp.eq_out_r(h), 512),
    }};
  }}

  function measureDb(freq) {{
    exp.eq_reset(h);
    let eIn = 0, eOut = 0;
    for (let start = 0; start < 4096; start += 128) {{
      const v = views();
      for (let i = 0; i < 128; i++) {{
        const s = 0.25 * Math.sin(2 * Math.PI * freq * (start + i) / sr);
        v.inL[i] = s; v.inR[i] = s;
        if (start >= 1024) eIn += s * s;
      }}
      exp.eq_process(h, 128);
      const out = views().outL;
      if (start >= 1024) {{
        for (let i = 0; i < 128; i++) eOut += out[i] * out[i];
      }}
    }}
    return 10 * Math.log10(Math.max(eOut / eIn, 1e-12));
  }}

  exp.eq_set_1073(h, 0, 20, 60, 0, 1600, 0, 0, 0, 0, 1);
  exp.eq_set_peq_enabled(h, 1, 1);
  exp.eq_set_peq_band(h, 0, 6, 14000, 1.0, 12.0, 1);
  const bell14k = measureDb(14000);
  const bell18k = measureDb(18000);

  exp.eq_set_peq_enabled(h, 0, 1);
  exp.eq_set_1073(h, 1, 160, 60, 0, 1600, 0, 6.0, 0, 0, 1);
  const hp40 = measureDb(40);
  const shelf16k = measureDb(16000);

  exp.eq_set_peq_enabled(h, 1, 1);
  exp.eq_set_peq_band(h, 1, 3, 80, 0.71, 3.0, 1);
  exp.eq_set_peq_band(h, 2, 6, 1200, 1.4, -2.5, 1);
  exp.eq_set_peq_band(h, 3, 4, 10000, 0.71, 4.0, 1);
  const t0 = Date.now();
  const blocks5s = Math.ceil((sr * 5) / 128);
  for (let b = 0; b < blocks5s; b++) exp.eq_process(h, 128);
  const eqCpuMs = Date.now() - t0;
  exp.eq_destroy(h);

  console.log(JSON.stringify({{ bell14k, bell18k, hp40, shelf16k, eqCpuMs }}));
}})();
"""
    got = run_node(script)
    assert abs(got["bell14k"] - 12.0) < 0.2, f"14 kHz bell off: {got['bell14k']}"
    assert got["bell18k"] > 7.5, f"18 kHz bell cramped: {got['bell18k']}"
    assert got["hp40"] < -20.0, f"1073 HPF 160 Hz weak at 40 Hz: {got['hp40']}"
    assert abs(got["shelf16k"] - 6.0) < 0.5, f"1073 12k shelf off: {got['shelf16k']}"
    assert got["eqCpuMs"] < 2500, f"5s stereo WASM EQ too slow: {got['eqCpuMs']} ms"


def test_wasm_comp_76ln_dsp():
    """Verify compiled comp_* WASM exports (zero-latency 76-LN FET compressor)."""
    script = f"""
const fs = require('fs');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
(async () => {{
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 48000;
  const h = exp.comp_create(sr);

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.comp_in_l(h), 512),
      inR: new Float32Array(buf, exp.comp_in_r(h), 512),
    }};
  }}

  exp.comp_set_params(h, 1, -18.0, 4.0, 0.0, 0.002, 0.2, 0.0, 1.0, 1);
  const amp = Math.pow(10, -6.0 / 20);
  for (let b = 0; b < 80; b++) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const s = amp * Math.sin(2 * Math.PI * 440 * (b * 128 + i) / sr);
      v.inL[i] = s; v.inR[i] = s;
    }}
    exp.comp_process(h, 128);
  }}
  const gr4to1 = exp.comp_gr_db(h);

  exp.comp_reset(h);
  exp.comp_set_params(h, 1, -24.0, 20.0, 0.0, 0.001, 0.1, 6.0, 1.0, 1);
  for (let b = 0; b < 40; b++) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const s = 0.5 * Math.sin(2 * Math.PI * 300 * (b * 128 + i) / sr);
      v.inL[i] = s; v.inR[i] = s;
    }}
    exp.comp_process(h, 128);
  }}
  const grAll = exp.comp_gr_db(h);

  const t0 = Date.now();
  const blocks10s = Math.ceil((sr * 10) / 128);
  for (let b = 0; b < blocks10s; b++) exp.comp_process(h, 128);
  const compCpu10sMs = Date.now() - t0;
  exp.comp_destroy(h);

  console.log(JSON.stringify({{ gr4to1, grAll, compCpu10sMs }}));
}})();
"""
    got = run_node(script)
    assert abs(got["gr4to1"] - 9.0) < 0.8, f"4:1 GR unexpected: {got['gr4to1']}"
    assert got["grAll"] > 12.0, f"All-Buttons-In GR too small: {got['grAll']}"
    assert got["compCpu10sMs"] < 2500, f"10s stereo WASM comp too slow: {got['compCpu10sMs']} ms"


def test_wasm_echo_501_dsp():
    """Verify compiled echo_* WASM exports (4-head tape echo, BBD chorus, 3-spring tank, tone)."""
    script = f"""
const fs = require('fs');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
(async () => {{
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 48000;
  const h = exp.echo_create(sr);

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.echo_in_l(h), 512),
      inR: new Float32Array(buf, exp.echo_in_r(h), 512),
      outL: new Float32Array(buf, exp.echo_out_l(h), 512),
    }};
  }}

  exp.echo_set_params(h, 1, 0, 0, 0, 1, 0.10, 0.20, 0.30, 0.90, 1.0, 0, 0, 0, 0.6, 0.8, 0.0, 0, 0, 1);
  const outL = new Float32Array(24000);
  for (let start = 0; start < 24000; start += 128) {{
    const v = views();
    v.inL.fill(0, 0, 128); v.inR.fill(0, 0, 128);
    if (start === 0) {{
      for (let i = 0; i < 48; i++) {{
        const s = 0.7 * Math.sin(2 * Math.PI * 1000 * i / sr);
        v.inL[i] = s; v.inR[i] = s;
      }}
    }}
    exp.echo_process(h, 128);
    const n = Math.min(128, 24000 - start);
    outL.set(views().outL.subarray(0, n), start);
  }}
  let pEcho1 = 0, pEcho2 = 0;
  for (let i = 4700; i < 5100; i++) pEcho1 = Math.max(pEcho1, Math.abs(outL[i]));
  for (let i = 9500; i < 9900; i++) pEcho2 = Math.max(pEcho2, Math.abs(outL[i]));

  exp.echo_set_params(h, 1, 1, 1, 0.6, 1, 0.12, 0.24, 0.36, 1.1, 0.62, 0.62, 0.62, 0.85, 0.55, 0.5, 0.45, 2.0, 3.0, 1);
  const v2 = views();
  for (let i = 0; i < 128; i++) {{ v2.inL[i] = 0.4 * Math.sin(i * 0.12); v2.inR[i] = v2.inL[i]; }}
  const t0 = Date.now();
  const blocks5s = Math.ceil((sr * 5) / 128);
  for (let b = 0; b < blocks5s; b++) exp.echo_process(h, 128);
  const echoCpu5sMs = Date.now() - t0;
  const levelDb = exp.echo_level_db(h);
  exp.echo_destroy(h);

  console.log(JSON.stringify({{ pEcho1, pEcho2, echoCpu5sMs, levelDb }}));
}})();
"""
    got = run_node(script)
    assert got["pEcho1"] > 0.2, f"First echo missing: {got['pEcho1']}"
    assert 0.08 < got["pEcho2"] < got["pEcho1"], f"Second echo decay off: {got['pEcho2']} vs {got['pEcho1']}"
    assert got["echoCpu5sMs"] < 2500, f"5s stereo 501 Echo too slow: {got['echoCpu5sMs']} ms"
    assert got["levelDb"] > -10.0, f"Echo input level telemetry off: {got['levelDb']}"


def test_wasm_imager_2420_dsp():
    """Verify compiled imager_* WASM exports (64-bit M/S width, 90 Hz mono anchor, 4x valve harmonics)."""
    script = f"""
const fs = require('fs');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
(async () => {{
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 48000;
  const h = exp.imager_create(sr);

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.imager_in_l(h), 512),
      inR: new Float32Array(buf, exp.imager_in_r(h), 512),
      outL: new Float32Array(buf, exp.imager_out_l(h), 512),
      outR: new Float32Array(buf, exp.imager_out_r(h), 512),
    }};
  }}

  function measureSideRatio(freq) {{
    exp.imager_reset(h);
    let eIn = 0, eOut = 0;
    for (let b = 0; b < 32; b++) {{
      const v = views();
      for (let i = 0; i < 128; i++) {{
        const s = 0.25 * Math.sin(2 * Math.PI * freq * (b * 128 + i) / sr);
        v.inL[i] = s; v.inR[i] = -s;
        if (b >= 12) eIn += s * s;
      }}
      exp.imager_process(h, 128);
      const post = views();
      if (b >= 12) {{
        for (let i = 0; i < 128; i++) {{
          const sd = 0.5 * (post.outL[i] - post.outR[i]);
          eOut += sd * sd;
        }}
      }}
    }}
    return Math.sqrt(eOut / eIn);
  }}

  exp.imager_set_params(h, 1, 9, 5, 9, 0, 0, 1, 1);
  const ratio4k = measureSideRatio(4000);
  const ratio50 = measureSideRatio(50);

  exp.imager_set_params(h, 1, 7, 6, 5, 1, 1, 6, 1);
  const v2 = views();
  for (let i = 0; i < 128; i++) {{ v2.inL[i] = 0.4 * Math.sin(i * 0.1); v2.inR[i] = 0.4 * Math.cos(i * 0.1); }}
  const t0 = Date.now();
  const blocks10s = Math.ceil((sr * 10) / 128);
  for (let b = 0; b < blocks10s; b++) exp.imager_process(h, 128);
  const imagerCpu10sMs = Date.now() - t0;
  exp.imager_destroy(h);

  console.log(JSON.stringify({{ ratio4k, ratio50, imagerCpu10sMs }}));
}})();
"""
    got = run_node(script)
    assert abs(got["ratio4k"] - 2.4) < 0.15, f"4 kHz width off: {got['ratio4k']}"
    assert got["ratio50"] < 0.25, f"50 Hz mono bass anchor failed: {got['ratio50']}"
    assert got["imagerCpu10sMs"] < 2500, f"10s stereo Imager too slow: {got['imagerCpu10sMs']} ms"


def test_wasm_reverb_480l_dsp():
    """Verify compiled reverb_* WASM exports (real-time algorithmic 480L tank, RMS parity, ducker)."""
    script = f"""
const fs = require('fs');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
(async () => {{
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 48000;
  const h = exp.reverb_create(sr);

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.reverb_in_l(h), 512),
      inR: new Float32Array(buf, exp.reverb_in_r(h), 512),
      outL: new Float32Array(buf, exp.reverb_out_l(h), 512),
      outR: new Float32Array(buf, exp.reverb_out_r(h), 512),
    }};
  }}

  exp.reverb_set_params(h, 1, 0, 2.4, 28, 42, 6500, 55, 0.5, 1.2, 650, 78, 35, 40, 20, 20000, 24, 0, 0, -24, 0, 100, 20, 0, 1, 1);
  let eL = 0, eR = 0, preMax = 0;
  for (let start = 0; start < sr * 3; start += 128) {{
    const v = views();
    v.inL.fill(0, 0, 128); v.inR.fill(0, 0, 128);
    if (start === 0) {{ v.inL[0] = 1.0; v.inR[0] = 1.0; }}
    exp.reverb_process(h, 128);
    const p = views();
    for (let i = 0; i < 128; i++) {{
      const n = start + i;
      if (n < 1100) preMax = Math.max(preMax, Math.abs(p.outL[i]), Math.abs(p.outR[i]));
      else {{ eL += p.outL[i] * p.outL[i]; eR += p.outR[i] * p.outR[i]; }}
    }}
  }}
  const hallRms = Math.sqrt(0.5 * (eL + eR));

  exp.reverb_reset(h);
  exp.reverb_set_params(h, 1, 5, 5.2, 48, 64, 4800, 80, 0.04, 1.35, 480, 88, 50, 60, 160, 8500, 24, 20, 25, -24, 75, 120, 150, 0, 0, 1);
  const v2 = views();
  for (let i = 0; i < 128; i++) {{ v2.inL[i] = 0.5 * Math.sin(i * 0.11); v2.inR[i] = 0.5 * Math.cos(i * 0.11); }}
  const t0 = Date.now();
  const blocks10s = Math.ceil((sr * 10) / 128);
  for (let b = 0; b < blocks10s; b++) exp.reverb_process(h, 128);
  const revCpu10sMs = Date.now() - t0;
  const duckDb = exp.reverb_duck_db(h);
  exp.reverb_destroy(h);

  console.log(JSON.stringify({{ hallRms, preMax, duckDb, revCpu10sMs }}));
}})();
"""
    got = run_node(script)
    assert got["preMax"] < 1e-4, f"Leaked before 28 ms pre-delay: {got['preMax']}"
    assert 0.62 <= got["hallRms"] <= 0.88, f"Large Hall RMS off 0.75 target: {got['hallRms']}"
    assert got["duckDb"] > 5.0, f"Ducker GR too small: {got['duckDb']}"
    assert got["revCpu10sMs"] < 2500, f"10s stereo 480L too slow: {got['revCpu10sMs']} ms"


def test_wasm_unified_strip_dsp_global_switch_and_routing():
    """Verify the unified StripDsp C-ABI, global rack-header WEBAUDIO | WASM switch
    (defaulting to WASM, with individual per-module pills removed), single-worklet
    routing, 2-hop pre/post-Space split, unified telemetry, and OfflineAudioContext
    lookahead padding & trimming."""
    rack_src = RACK_JS.read_text(encoding="utf-8")
    css_src = STYLES_CSS.read_text(encoding="utf-8")
    worklet_src = WORKLET_PATH.read_text(encoding="utf-8")

    # Global header switch & metering markup + styling (dark & light themes)
    assert 'id="rack-dsp-engine-switch"' in rack_src
    assert 'data-engine="webaudio"' in rack_src
    assert 'data-engine="wasm"' in rack_src
    assert 'id="limit-gr-fill"' in rack_src
    assert 'id="limit-tp-val"' in rack_src
    assert 'id="limit-lufs-m"' in rack_src
    assert 'id="limit-lufs-i"' in rack_src
    assert ".rack-dsp-switch" in css_src
    assert ':root[data-theme="light"] .rack-dsp-switch' in css_src
    assert ".limit-meter-box" in css_src
    assert ':root[data-theme="light"] .limit-meter-box' in css_src
    assert "yeufonic-rack-strip" in worklet_src
    assert "yeufonic-rack-dsp" in worklet_src

    # Individual per-module A/B pills must be removed
    for old_id in (
        'id="eq-engine-switch"',
        'id="peq-engine-switch"',
        'id="comp-engine-switch"',
        'id="echo-engine-switch"',
        'id="imager-engine-switch"',
        'id="reverb-engine-switch"',
        'id="limit-engine-switch"',
    ):
        assert old_id not in rack_src, f"Per-module engine switch should be removed: {old_id}"

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

(async () => {{
  // 1. Unified StripDsp C-ABI end-to-end test in WASM
  const {{ instance }} = await WebAssembly.instantiate(bytes, {{}});
  const exp = instance.exports;
  const sr = 48000;
  const h = exp.strip_create(sr);

  function views() {{
    const buf = exp.memory.buffer;
    return {{
      inL: new Float32Array(buf, exp.strip_in_l(h), 512),
      inR: new Float32Array(buf, exp.strip_in_r(h), 512),
      outL: new Float32Array(buf, exp.strip_out_l(h), 512),
      outR: new Float32Array(buf, exp.strip_out_r(h), 512),
      meters: new Float32Array(buf, exp.strip_meters(h), 9),
    }};
  }}

  exp.strip_set_limiter(h, 0, 0, 0, -0.1, 0.08, 0, 1);
  const latOff = exp.strip_latency_samples(h) >>> 0;

  exp.strip_set_1073(h, 1, 50, 60, 2.0, 1600, 0.0, 2.5, 0, 0.0, 1);
  exp.strip_set_peq_enabled(h, 1, 1);
  exp.strip_set_peq_band(h, 0, 6, 3000, 1.2, 2.0, 1);
  exp.strip_set_comp(h, 1, -18, 4, 6, 0.005, 0.15, 3.0, 1.0, 1);
  exp.strip_set_echo(h, 1, 1, 1, 0.4, 1, 0.12, 0.24, 0.36, 1.0, 0.8, 0, 0, 0, 0.45, 0.35, 0.25, 0, 0, 1);
  exp.strip_set_imager(h, 1, 5, 5, 4, 1, 1, 3, 1);
  exp.strip_set_reverb(h, 1, 0, 2.2, 24, 42, 6500, 55, 0.12, 1.2, 650, 78, 35, 40, 120, 12000, 24, 0, 0, -24, 50, 100, 120, 0, 0, 1);
  exp.strip_set_limiter(h, 1, 1, 5.0, -1.0, 0.08, 1, 1);
  const latOn = exp.strip_latency_samples(h) >>> 0;

  let maxTp = -120, maxCompGr = 0, maxEchoDb = -60, maxDuckDb = 0;
  const blocks5s = Math.ceil((sr * 5) / 128);
  const t0 = Date.now();
  for (let b = 0; b < blocks5s; b++) {{
    const v = views();
    for (let i = 0; i < 128; i++) {{
      const s = 0.65 * Math.sin(2 * Math.PI * 440 * (b * 128 + i) / sr);
      v.inL[i] = s;
      v.inR[i] = s * 0.9;
    }}
    exp.strip_process(h, 128);
    if (b >= 16 && b < 200) {{
      const m = views().meters;
      maxTp = Math.max(maxTp, m[1], m[2]);
      maxCompGr = Math.max(maxCompGr, m[6]);
      maxEchoDb = Math.max(maxEchoDb, m[7]);
      maxDuckDb = Math.max(maxDuckDb, m[8]);
    }}
  }}
  const stripCpu5sMs = Date.now() - t0;
  exp.strip_destroy(h);

  // 2. Live global WEBAUDIO | WASM routing + Space split + Offline trim in rack.js
  class FakeParam {{
    constructor(v) {{ this.value = v || 0; }}
    setTargetAtTime(v) {{ this.value = v; }}
    setValueAtTime(v) {{ this.value = v; }}
    linearRampToValueAtTime(v) {{ this.value = v; }}
  }}
  class FakeNode {{
    constructor(kind) {{
      this.kind = kind;
      this.to = new Set();
      this.gain = new FakeParam(1);
      this.frequency = new FakeParam(1000);
      this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0);
      this.knee = new FakeParam(0);
      this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01);
      this.release = new FakeParam(0.1);
      this.delayTime = new FakeParam(0);
      this.reduction = -3.5;
      this.oversample = 'none';
      this.curve = null;
      this.buffer = null;
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(dst) {{ this.to.add(dst); return dst; }}
    disconnect(dst) {{ if (dst) this.to.delete(dst); else this.to.clear(); }}
    start() {{}}
    stop() {{}}
    setPosition() {{}}
    getByteTimeDomainData() {{}}
    getFloatTimeDomainData() {{}}
  }}
  class FakeAudioWorkletNode extends FakeNode {{
    constructor(ctx, name, opts) {{
      super('AudioWorkletNode:' + name);
      this.workletName = name;
      this.workletOpts = opts;
    }}
  }}
  class FakeCtx {{
    constructor(ch, len, sr) {{
      this.sampleRate = sr || 48000;
      this.length = len || 0;
      this.numberOfChannels = ch || 2;
      this.currentTime = 0;
      this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{
        modules: [],
        addModule(url) {{ this.modules.push(url); return Promise.resolve(); }}
      }};
    }}
    createGain() {{ return new FakeNode('gain'); }}
    createBiquadFilter() {{ return new FakeNode('biquad'); }}
    createDynamicsCompressor() {{ return new FakeNode('comp'); }}
    createWaveShaper() {{ return new FakeNode('shaper'); }}
    createDelay() {{ return new FakeNode('delay'); }}
    createOscillator() {{ return new FakeNode('osc'); }}
    createConvolver() {{ return new FakeNode('convolver'); }}
    createPanner() {{ return new FakeNode('panner'); }}
    createAnalyser() {{ return new FakeNode('analyser'); }}
    createChannelSplitter() {{ return new FakeNode('splitter'); }}
    createChannelMerger() {{ return new FakeNode('merger'); }}
    createBufferSource() {{ return new FakeNode('bufsrc'); }}
    createBuffer(ch, len, sr) {{
      const data = Array.from({{ length: ch }}, () => new Float32Array(len));
      return {{ numberOfChannels: ch, length: len, sampleRate: sr, getChannelData: (i) => data[i] }};
    }}
    decodeAudioData() {{
      const buf = this.createBuffer(2, 1024, 48000);
      buf.getChannelData(0).fill(0.5);
      buf.getChannelData(1).fill(0.5);
      return Promise.resolve(buf);
    }}
    startRendering() {{
      const buf = this.createBuffer(this.numberOfChannels, this.length, this.sampleRate);
      for (let ch = 0; ch < this.numberOfChannels; ch++) {{
        const d = buf.getChannelData(ch);
        for (let i = 0; i < d.length; i++) d[i] = i;
      }}
      return Promise.resolve(buf);
    }}
  }}

  const offlineCreated = [];
  class FakeOfflineCtx extends FakeCtx {{
    constructor(ch, len, sr) {{
      super(ch, len, sr);
      offlineCreated.push({{ ch, len, sr }});
    }}
  }}
  const store = {{}};
  const sandbox = {{
    window: null,
    addEventListener: () => {{}},
    removeEventListener: () => {{}},
    document: {{
      querySelector: () => null,
      querySelectorAll: () => [],
      getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}},
      body: {{ appendChild() {{}} }}
    }},
    AudioContext: FakeCtx,
    OfflineAudioContext: FakeOfflineCtx,
    AudioWorkletNode: FakeAudioWorkletNode,
    WebAssembly,
    fetch: (url) => {{
      if (String(url).includes('rack-dsp.wasm')) {{
        return Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }});
      }}
      return Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(new ArrayBuffer(64)) }});
    }},
    console,
    setTimeout,
    clearTimeout,
    requestAnimationFrame: () => 0,
    cancelAnimationFrame: () => {{}},
    localStorage: {{
      getItem: (k) => (k in store ? store[k] : null),
      setItem: (k, v) => {{ store[k] = String(v); }}
    }},
  }};
  sandbox.window = sandbox;
  sandbox.window.isSecureContext = true;

  vm.runInNewContext(rackCode, sandbox);
  const Rack = sandbox.window.Rack;
  const defaultEngine = Rack.getDspEngine();

  const ctx = new FakeCtx(2, 0, 48000);
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.eq.enabled = true; s.eq.highGain = 3;
  s.comp.enabled = true; s.comp.mix = 0.5;
  s.echo = Object.assign(Rack.defaultEcho(), {{ enabled: true, echoOn: true, intensity: 0.5, echoVolume: 0.5, reverbVolume: 0.3 }});
  s.imager = Object.assign({{}}, s.imager, {{ enabled: true, bigness: 5 }});
  s.reverb = Object.assign(Rack.defaultReverb(), {{ enabled: true, mix: 0.08, duckAmount: 40 }});
  s.limit.enabled = true; s.limit.drive = 2; s.limit.ceiling = -0.3;

  // A. Space OFF + Global WASM -> 1 single worklet hop (inputGain -> stripWasmNode -> stripWasmWetGain -> limitSum)
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmStrip(s, false, false);
  g.chain.applySettings(s, true);
  g.chain.stripWasmNode.port.onmessage({{
    data: {{ type: 'meters', gr: 3.1, tpL: -0.35, tpR: -0.4, lufsM: -11.2, lufsS: -11.5, lufsI: -11.8, compGr: 6.8, echoDb: -2.4, revDuckDb: 5.5 }}
  }});

  const wasmStripIn = g.chain.inputGain.to.has(g.chain.stripWasmNode);
  const wasmStripToLimit = g.chain.stripWasmWetGain.to.has(g.chain.limitSum);
  const wasmStripToSpace = g.chain.stripWasmWetGain.to.has(g.chain.reverbSum);
  const webEqWiredOnWasm = g.chain.inputGain.to.has(g.chain.eqHP);
  const webCompWiredOnWasm = g.chain.compInSrc.to.has(g.chain.compressor);
  const webEchoFbOnWasm = g.chain.echoFeedbackGain.to.has(g.chain.echoTapeIn);
  const webRevBufOnWasm = Boolean(g.chain.reverbConvolver.buffer);
  const webLimWiredOnWasm = g.chain.limitInSrc.to.has(g.chain.limitDrive);
  const compGrMeter = g.chain.getGainReduction();
  const revDuckMeter = g.chain.getReverbDuckDb();
  const echoLvlMeter = g.chain.echoWasmLevelDb;
  const limGrMeter = g.chain.wasmMeters.gr;

  // B. Space ON + Global WASM -> 2 hops (strip -> reverbSum -> Space -> limitWasmNode -> limitSum)
  s.space = Object.assign({{}}, s.space, {{ enabled: true, width: 45, room: 0.3 }});
  await g.chain.ensureWasmLimiter(s.limit, false);
  g.chain.applySettings(s, true);
  const spaceStripToSpace = g.chain.stripWasmWetGain.to.has(g.chain.reverbSum);
  const spaceStripToLimit = g.chain.stripWasmWetGain.to.has(g.chain.limitSum);
  const spacePostLimWasm = g.chain.limitInSrc.to.has(g.chain.limitWasmNode);
  const spaceWebLim = g.chain.limitInSrc.to.has(g.chain.limitDrive);

  // C. Global switch -> WEBAUDIO disconnects stripWasmNode and engages native Web Audio nodes
  s.space.enabled = false;
  Rack.setDspEngine('webaudio');
  const persistedWeb = store['yeufonic.rack_dsp_engine'];
  g.chain.applySettings(s, true);
  const wasmStripOnWeb = g.chain.inputGain.to.has(g.chain.stripWasmNode);
  const webEqOnWeb = g.chain.inputGain.to.has(g.chain.eqHP);
  const webCompOnWeb = g.chain.compInSrc.to.has(g.chain.compressor);
  const webEchoFbOnWeb = g.chain.echoFeedbackGain.to.has(g.chain.echoTapeIn);
  const webImOnWeb = g.chain.imagerInSrc.to.has(g.chain.imagerSplitter);
  const webRevBufOnWeb = Boolean(g.chain.reverbConvolver.buffer);
  const webLimOnWeb = g.chain.limitInSrc.to.has(g.chain.limitDrive);
  const compGrWeb = g.chain.getGainReduction();

  // D. OfflineAudioContext export in WASM mode pads by 96 samples and trims back to 1024
  Rack.setDspEngine('wasm');
  offlineCreated.length = 0;
  const rendered = await Rack.renderMasterBuffer('t1', s, false);
  const firstSampleAfterTrim = rendered.getChannelData(0)[0];

  // E. Insecure context gracefully returns false
  const insecureCtx = new FakeCtx(2, 0, 48000);
  delete insecureCtx.audioWorklet;
  const insecureSupported = Rack.wasmDsp.supported(insecureCtx);

  console.log(JSON.stringify({{
    latOff, latOn, maxTp, maxCompGr, maxEchoDb, maxDuckDb, stripCpu5sMs,
    defaultEngine,
    wasmStripIn, wasmStripToLimit, wasmStripToSpace,
    webEqWiredOnWasm, webCompWiredOnWasm, webEchoFbOnWasm, webRevBufOnWasm, webLimWiredOnWasm,
    compGrMeter, revDuckMeter, echoLvlMeter, limGrMeter,
    spaceStripToSpace, spaceStripToLimit, spacePostLimWasm, spaceWebLim,
    persistedWeb, wasmStripOnWeb, webEqOnWeb, webCompOnWeb, webEchoFbOnWeb, webImOnWeb, webRevBufOnWeb, webLimOnWeb, compGrWeb,
    offlineLengths: offlineCreated.map(x => x.len),
    renderedLength: rendered.length,
    firstSampleAfterTrim,
    insecureSupported
  }}));
}})();
"""
    got = run_node(script)
    assert got["latOff"] == 0
    assert got["latOn"] == 96
    assert got["maxTp"] <= -0.95, f"Unified strip true peak exceeded -1.0 dBTP: {got['maxTp']}"
    assert got["maxCompGr"] > 1.0
    assert got["maxEchoDb"] > -20.0
    assert got["maxDuckDb"] > 2.0
    assert got["stripCpu5sMs"] < 2500, f"5s full 6-module unified strip too slow: {got['stripCpu5sMs']} ms"

    assert got["defaultEngine"] == "wasm"
    assert got["wasmStripIn"] is True
    assert got["wasmStripToLimit"] is True
    assert got["wasmStripToSpace"] is False
    assert got["webEqWiredOnWasm"] is False
    assert got["webCompWiredOnWasm"] is False
    assert got["webEchoFbOnWasm"] is False
    assert got["webRevBufOnWasm"] is False
    assert got["webLimWiredOnWasm"] is False
    assert abs(got["compGrMeter"] - 6.8) < 1e-4
    assert abs(got["revDuckMeter"] - 5.5) < 1e-4
    assert abs(got["echoLvlMeter"] - (-2.4)) < 1e-4
    assert abs(got["limGrMeter"] - 3.1) < 1e-4

    assert got["spaceStripToSpace"] is True
    assert got["spaceStripToLimit"] is False
    assert got["spacePostLimWasm"] is True
    assert got["spaceWebLim"] is False

    assert got["persistedWeb"] == "webaudio"
    assert got["wasmStripOnWeb"] is False
    assert got["webEqOnWeb"] is True
    assert got["webCompOnWeb"] is True
    assert got["webEchoFbOnWeb"] is True
    assert got["webImOnWeb"] is True
    assert got["webRevBufOnWeb"] is True
    assert got["webLimOnWeb"] is True
    assert abs(got["compGrWeb"] - 3.5) < 1e-4

    assert 1024 + 96 in got["offlineLengths"], f"Expected padded offline length 1120, got {got['offlineLengths']}"
    assert got["renderedLength"] == 1024
    assert got["firstSampleAfterTrim"] == 96
    assert got["insecureSupported"] is False


def test_wasm_and_webaudio_ds201_gate_denoiser():
    """Verify DS-201 Noise Suppressor & Gate in compiled rack-dsp.wasm (8-band broadband
    de-noiser + hysteresis/hold gate/expander + sidechain HPF/LPF), AudioWorklet processor
    plumbing, Web Audio fallback wiring, and Master + Vocal bus engagement."""
    script = f"""
const fs = require('fs');
const vm = require('vm');

(async () => {{
  const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
  const mod = await WebAssembly.compile(bytes);
  const inst = await WebAssembly.instantiate(mod, {{}});
  const exp = inst.exports;

  const sr = 48000;
  const h = exp.strip_create(sr);
  const inLPtr = exp.strip_in_l(h);
  const inRPtr = exp.strip_in_r(h);
  const outLPtr = exp.strip_out_l(h);
  const outRPtr = exp.strip_out_r(h);
  const metersPtr = exp.strip_meters(h);

  // Zero-latency guarantee with gate/denoiser enabled and limiter off
  exp.strip_set_gate(h, 1, 1, 0.85, -42.0, 1, 0, 0, -40.0, -24.0, 3.0, 4.0, 0.002, 0.045, 0.18, 80.0, 12000.0, 0, 1);
  const gateLatency = exp.strip_latency_samples(h) >>> 0;

  let inL = new Float32Array(exp.memory.buffer, inLPtr, 256);
  let inR = new Float32Array(exp.memory.buffer, inRPtr, 256);
  let outL = new Float32Array(exp.memory.buffer, outLPtr, 256);
  let meters = new Float32Array(exp.memory.buffer, metersPtr, 12);

  // 1. Broadband hiss suppression test (-50 dBFS pseudo-random hiss)
  let seed = 0x13572468;
  let hissInSq = 0, hissOutSq = 0, hissCount = 0, maxDnGr = 0;
  for (let b = 0; b < 40; b++) {{
    for (let i = 0; i < 256; i++) {{
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      const r = ((seed >>> 8) / 8388608.0 - 1.0) * 0.005;
      inL[i] = r; inR[i] = -r;
    }}
    exp.strip_process(h, 256);
    inL = new Float32Array(exp.memory.buffer, inLPtr, 256);
    inR = new Float32Array(exp.memory.buffer, inRPtr, 256);
    outL = new Float32Array(exp.memory.buffer, outLPtr, 256);
    meters = new Float32Array(exp.memory.buffer, metersPtr, 12);
    if (b >= 20) {{
      for (let i = 0; i < 256; i++) {{
        hissInSq += inL[i] * inL[i];
        hissOutSq += outL[i] * outL[i];
        hissCount++;
      }}
      if (meters[10] > maxDnGr) maxDnGr = meters[10];
    }}
  }}
  const hissRedDb = -10 * Math.log10(hissOutSq / hissInSq);

  // 2. Hysteresis Gate mode test (closes on -40 dBFS bleed, opens cleanly on -10 dBFS vocal)
  exp.strip_reset(h);
  exp.strip_set_gate(h, 1, 0, 0.0, -48.0, 1, 1, 1, -24.0, -32.0, 4.0, 4.0, 0.001, 0.030, 0.020, 150.0, 10000.0, 0, 1);
  for (let b = 0; b < 35; b++) {{
    for (let i = 0; i < 256; i++) {{
      const s = 0.012 * Math.sin(2 * Math.PI * 440 * (b * 256 + i) / sr);
      inL[i] = s; inR[i] = s;
    }}
    exp.strip_process(h, 256);
  }}
  const closedState = meters[11];
  const closedGr = meters[9];

  for (let b = 0; b < 10; b++) {{
    for (let i = 0; i < 256; i++) {{
      const s = 0.35 * Math.sin(2 * Math.PI * 440 * (b * 256 + i) / sr);
      inL[i] = s; inR[i] = s;
    }}
    exp.strip_process(h, 256);
  }}
  const openState = meters[11];
  const openGr = meters[9];
  exp.strip_destroy(h);

  // 3. Verify rack.js WASM + WEBAUDIO graph routing, Vocal bus preset, and soundOf compatibility
  const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');
  class FakeParam {{
    constructor(v) {{ this.value = v; }}
    setTargetAtTime(v) {{ this.value = v; }}
    setValueAtTime(v) {{ this.value = v; }}
    linearRampToValueAtTime(v) {{ this.value = v; }}
  }}
  class FakeNode {{
    constructor(kind) {{
      this.kind = kind; this.to = new Set();
      this.gain = new FakeParam(1); this.frequency = new FakeParam(1000); this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0); this.knee = new FakeParam(0); this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01); this.release = new FakeParam(0.1); this.delayTime = new FakeParam(0);
      this.curve = null; this.buffer = null; this.fftSize = 256;
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(dst) {{ this.to.add(dst); return dst; }}
    disconnect(dst) {{ if (dst) this.to.delete(dst); else this.to.clear(); }}
    start() {{}} stop() {{}} setPosition() {{}}
    getByteTimeDomainData() {{}}
    getFloatTimeDomainData(arr) {{ if (arr) arr.fill(-0.5); }}
  }}
  class FakeAudioWorkletNode extends FakeNode {{
    constructor(ctx, name, opts) {{ super('worklet:' + name); this.workletOpts = opts; }}
  }}
  class FakeCtx {{
    constructor() {{
      this.sampleRate = 48000; this.currentTime = 0; this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{ addModule: () => Promise.resolve() }};
    }}
    createGain() {{ return new FakeNode('gain'); }}
    createBiquadFilter() {{ return new FakeNode('biquad'); }}
    createDynamicsCompressor() {{ return new FakeNode('comp'); }}
    createWaveShaper() {{ return new FakeNode('shaper'); }}
    createDelay() {{ return new FakeNode('delay'); }}
    createOscillator() {{ return new FakeNode('osc'); }}
    createConvolver() {{ return new FakeNode('convolver'); }}
    createPanner() {{ return new FakeNode('panner'); }}
    createAnalyser() {{ return new FakeNode('analyser'); }}
    createChannelSplitter() {{ return new FakeNode('splitter'); }}
    createChannelMerger() {{ return new FakeNode('merger'); }}
    createBufferSource() {{ return new FakeNode('bufsrc'); }}
    createBuffer(ch, len, sr) {{
      const d = Array.from({{ length: ch }}, () => new Float32Array(len));
      return {{ numberOfChannels: ch, length: len, sampleRate: sr, getChannelData: (i) => d[i] }};
    }}
  }}
  const store = {{}};
  const sandbox = {{
    window: null, addEventListener: () => {{}}, removeEventListener: () => {{}},
    document: {{
      querySelector: () => null, querySelectorAll: () => [], getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}}, body: {{ appendChild() {{}} }}
    }},
    AudioContext: FakeCtx, OfflineAudioContext: FakeCtx, AudioWorkletNode: FakeAudioWorkletNode, WebAssembly,
    fetch: () => Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }}),
    console, setTimeout, clearTimeout, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {{}},
    localStorage: {{ getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => {{ store[k] = String(v); }} }}
  }};
  sandbox.window = sandbox;
  sandbox.window.isSecureContext = true;
  vm.runInNewContext(rackCode, sandbox);
  const Rack = sandbox.window.Rack;

  const ctx = new FakeCtx();
  const s = JSON.parse(JSON.stringify(Rack.settings));
  const flatSoundBefore = Rack.soundOf(s);
  const legacyNoGateSound = Rack.soundOf((() => {{ const c = JSON.parse(JSON.stringify(s)); delete c.gate; return c; }})());

  // Engage Gate on Master in WEBAUDIO mode -> routes inputGain -> gateIn -> ... -> gateOut -> eqHP
  Rack.setDspEngine('webaudio');
  s.gate = Object.assign(Rack.defaultGate(), {{ enabled: true, denoiseOn: true, denoiseAmount: 0.5, gateOn: true, mode: 'gate', threshold: -36, range: -30 }});
  const engagedMaster = Rack.masterChainEngaged(s);
  const g = Rack.buildGraph(ctx, s);
  const webGateWired = g.chain.inputGain.to.has(g.chain.gateIn) && g.chain.gateOut.to.has(g.chain.eqHP);
  const webDirectUnwired = !g.chain.inputGain.to.has(g.chain.eqHP);
  const webMeters = g.chain.getGateMeters(s.gate);

  // Turn gate off in WEBAUDIO mode -> restores direct inputGain -> eqHP
  s.gate.enabled = false;
  g.chain.applySettings(s, true);
  const webDirectRestored = g.chain.inputGain.to.has(g.chain.eqHP) && !g.chain.inputGain.to.has(g.chain.gateIn);

  // Switch to WASM mode with gate ON -> routes inputGain -> stripWasmNode and posts gate payload
  Rack.setDspEngine('wasm');
  s.gate.enabled = true;
  await g.chain.ensureWasmStrip(s, false, false);
  g.chain.applySettings(s, true);
  const wasmGateWired = g.chain.inputGain.to.has(g.chain.stripWasmNode) && !g.chain.inputGain.to.has(g.chain.gateIn);
  const lastMsg = g.chain.stripWasmNode.port.messages[g.chain.stripWasmNode.port.messages.length - 1];
  g.chain.stripWasmNode.port.onmessage({{
    data: {{ type: 'meters', gr: 0, tpL: -6, tpR: -6, lufsM: -14, lufsS: -14, lufsI: -14, compGr: 0, echoDb: -60, revDuckDb: 0, gateGr: 18.5, denoiseGr: 7.2, gateState: 0 }}
  }});
  const wasmMeters = g.chain.getGateMeters(s.gate);

  // Vocal bus engagement via vocal_clean preset
  const sVox = JSON.parse(JSON.stringify(Rack.settings));
  sVox.vocal = JSON.parse(JSON.stringify(Rack.vocalPresets.vocal_clean));
  const vocalCleanEngaged = Rack.vocalEngaged(sVox);

  console.log(JSON.stringify({{
    gateLatency, hissRedDb, maxDnGr, closedState, closedGr, openState, openGr,
    flatMatchesLegacy: flatSoundBefore === legacyNoGateSound,
    engagedMaster, webGateWired, webDirectUnwired, webGateGr: webMeters.gateGr,
    webDirectRestored, wasmGateWired, postedGateMode: lastMsg && lastMsg.gate && lastMsg.gate.mode,
    wasmGateGr: wasmMeters.gateGr, wasmDenoiseGr: wasmMeters.denoiseGr, wasmGateState: wasmMeters.state,
    vocalCleanEngaged
  }}));
}})();
"""
    got = run_node(script)
    assert got["gateLatency"] == 0
    assert got["hissRedDb"] > 10.0, f"Expected >10 dB WASM hiss suppression, got {got['hissRedDb']}"
    assert got["maxDnGr"] > 8.0
    assert got["closedState"] == 0
    assert abs(got["closedGr"] - 32.0) < 1.5
    assert got["openState"] == 2
    assert got["openGr"] < 0.2
    assert got["flatMatchesLegacy"] is True
    assert got["engagedMaster"] is True
    assert got["webGateWired"] is True
    assert got["webDirectUnwired"] is True
    assert got["webGateGr"] > 5.0
    assert got["webDirectRestored"] is True
    assert got["wasmGateWired"] is True
    assert got["postedGateMode"] == "gate"
    assert abs(got["wasmGateGr"] - 18.5) < 1e-4
    assert abs(got["wasmDenoiseGr"] - 7.2) < 1e-4
    assert got["wasmGateState"] == 0
    assert got["vocalCleanEngaged"] is True

