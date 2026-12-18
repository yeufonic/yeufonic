"""Phase 1 Rust WASM 670 Limiter + LUFS/dBTP verification tests.

Exercises the actual compiled app/static/wasm/rack-dsp.wasm binary in Node.js,
verifies AudioWorklet & A/B switching in rack.js, and verifies OfflineAudioContext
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
    assert 8_000 < size < 250_000, f"Unexpected WASM size: {size} bytes"
    assert WORKLET_PATH.exists(), f"Missing AudioWorklet: {WORKLET_PATH}"


def test_wasm_binary_dsp_brickwall_lufs_and_cpu():
    """Run the compiled rack-dsp.wasm directly in Node and verify:
    1. +3 dBTP inter-sample peak driven +6 dB stays strictly <= -1.0 dBTP ceiling.
    2. -12 dBFS sine passes transparently with ~0 dB gain error and ~0 dB GR.
    3. -14 LUFS 997 Hz stereo calibration tone reads -14.0 +/- 0.25 LUFS (M & I).
    4. Processing 5 seconds of 48 kHz stereo audio in 128-frame blocks is fast (< 500 ms).
    """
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
    assert got["cpuMs"] < 500, f"5s stereo WASM processing too slow: {got['cpuMs']} ms"


def test_rack_js_ab_switch_ui_and_fallback():
    rack_src = RACK_JS.read_text(encoding="utf-8")
    css_src = STYLES_CSS.read_text(encoding="utf-8")

    # A/B toggle & metering markup + styling (dark & light themes)
    assert 'id="limit-engine-switch"' in rack_src
    assert 'data-engine="webaudio"' in rack_src
    assert 'data-engine="wasm"' in rack_src
    assert 'id="limit-gr-fill"' in rack_src
    assert 'id="limit-tp-val"' in rack_src
    assert 'id="limit-lufs-m"' in rack_src
    assert 'id="limit-lufs-i"' in rack_src
    assert ".limit-engine-switch" in css_src
    assert ".limit-meter-box" in css_src
    assert ':root[data-theme="light"] .limit-engine-switch' in css_src
    assert ':root[data-theme="light"] .limit-meter-box' in css_src

    # Verify live A/B routing + OfflineAudioContext latency trim in Node with mock AudioWorkletNode
    script = f"""
const fs = require('fs');
const vm = require('vm');
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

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
    this.reduction = 0;
    this.oversample = 'none';
    this.curve = null;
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
    // Put a marker at sample 96 (after 2 ms lookahead) so trimLeadingSamples brings it to index 0
    for (let ch = 0; ch < this.numberOfChannels; ch++) {{
      const d = buf.getChannelData(ch);
      for (let i = 0; i < d.length; i++) d[i] = i;
    }}
    return Promise.resolve(buf);
  }}
}}

const wasmBytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const offlineCreated = [];
class FakeOfflineCtx extends FakeCtx {{
  constructor(ch, len, sr) {{
    super(ch, len, sr);
    offlineCreated.push({{ ch, len, sr }});
  }}
}}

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
      return Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(wasmBytes.buffer.slice(wasmBytes.byteOffset, wasmBytes.byteOffset + wasmBytes.byteLength)) }});
    }}
    return Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(new ArrayBuffer(64)) }});
  }},
  console,
  setTimeout,
  clearTimeout,
  requestAnimationFrame: () => 0,
  cancelAnimationFrame: () => {{}},
  localStorage: {{ getItem: () => null, setItem: () => {{}} }},
}};
sandbox.window = sandbox;
sandbox.window.isSecureContext = true;

vm.runInNewContext(rackCode, sandbox);
const Rack = sandbox.window.Rack;

(async () => {{
  // 1. Live A/B switching between WASM and WebAudio on buildGraph
  const ctx = new FakeCtx(2, 0, 48000);
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.limit.enabled = true;
  s.limit.drive = 2;
  s.limit.ceiling = -0.3;
  s.limit.engine = 'wasm';
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmLimiter(s.limit, false);
  g.chain.applySettings(s, true);
  const wasmWiredWhenWasm = g.chain.limitInSrc.to.has(g.chain.limitWasmNode);
  const webAudioWiredWhenWasm = g.chain.limitInSrc.to.has(g.chain.limitDrive);

  // Flip to WebAudio
  s.limit.engine = 'webaudio';
  g.chain.applySettings(s, true);
  const wasmWiredWhenWeb = g.chain.limitInSrc.to.has(g.chain.limitWasmNode);
  const webAudioWiredWhenWeb = g.chain.limitInSrc.to.has(g.chain.limitDrive);

  // 2. OfflineAudioContext export pads by 96 samples and trims back to 1024
  s.limit.engine = 'wasm';
  offlineCreated.length = 0;
  const rendered = await Rack.renderMasterBuffer('t1', s, false);
  const firstSampleAfterTrim = rendered.getChannelData(0)[0];

  // 3. Insecure context (no audioWorklet) gracefully returns false
  const insecureCtx = new FakeCtx(2, 0, 48000);
  delete insecureCtx.audioWorklet;
  const insecureSupported = Rack.wasmDsp.supported(insecureCtx);

  console.log(JSON.stringify({{
    wasmWiredWhenWasm,
    webAudioWiredWhenWasm,
    wasmWiredWhenWeb,
    webAudioWiredWhenWeb,
    offlineLengths: offlineCreated.map(x => x.len),
    renderedLength: rendered.length,
    firstSampleAfterTrim,
    insecureSupported
  }}));
}})();
"""
    got = run_node(script)
    assert got["wasmWiredWhenWasm"] is True
    assert got["webAudioWiredWhenWasm"] is False
    assert got["wasmWiredWhenWeb"] is False
    assert got["webAudioWiredWhenWeb"] is True
    assert 1024 + 96 in got["offlineLengths"], f"Expected padded offline length 1120, got {got['offlineLengths']}"
    assert got["renderedLength"] == 1024, f"Trimmed output should match input length 1024, got {got['renderedLength']}"
    assert got["firstSampleAfterTrim"] == 96, f"Leading 96 latency samples should be trimmed, got {got['firstSampleAfterTrim']}"
    assert got["insecureSupported"] is False


def test_wasm_eq_uncramped_1073_peq_and_ab_switch():
    """Phase 2: verify compiled eq_* WASM exports (2x oversampled uncramped Cytomic SVF
    1073 + 7-Band PEQ) and live WEBAUDIO | WASM A/B routing in rack.js."""
    rack_src = RACK_JS.read_text(encoding="utf-8")
    assert 'id="eq-engine-switch"' in rack_src
    assert 'id="peq-engine-switch"' in rack_src
    assert "yeufonic-rack-eq" in WORKLET_PATH.read_text(encoding="utf-8")

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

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

  // 1. Uncramped 14 kHz +12 dB PEQ bell at 44.1 kHz
  exp.eq_set_1073(h, 0, 20, 60, 0, 1600, 0, 0, 0, 0, 1);
  exp.eq_set_peq_enabled(h, 1, 1);
  exp.eq_set_peq_band(h, 0, 6, 14000, 1.0, 12.0, 1);
  const bell14k = measureDb(14000);
  const bell18k = measureDb(18000);

  // 2. 1073 HPF 160 Hz + High 12k shelf +6 dB
  exp.eq_set_peq_enabled(h, 0, 1);
  exp.eq_set_1073(h, 1, 160, 60, 0, 1600, 0, 6.0, 0, 0, 1);
  const hp40 = measureDb(40);
  const shelf16k = measureDb(16000);

  // 3. CPU speed: 5s stereo with 1073 + 4 active PEQ bands
  exp.eq_set_peq_enabled(h, 1, 1);
  exp.eq_set_peq_band(h, 1, 3, 80, 0.71, 3.0, 1);
  exp.eq_set_peq_band(h, 2, 6, 1200, 1.4, -2.5, 1);
  exp.eq_set_peq_band(h, 3, 4, 10000, 0.71, 4.0, 1);
  const t0 = Date.now();
  const blocks5s = Math.ceil((sr * 5) / 128);
  for (let b = 0; b < blocks5s; b++) exp.eq_process(h, 128);
  const eqCpuMs = Date.now() - t0;
  exp.eq_destroy(h);

  // 4. Live A/B EQ routing in rack.js (eqWasmNode vs eqHP/eqWebGain)
  class FakeParam {{ constructor(v) {{ this.value = v || 0; }} setTargetAtTime(v) {{ this.value = v; }} }}
  class FakeNode {{
    constructor(k) {{
      this.kind = k; this.to = new Set();
      this.gain = new FakeParam(1); this.frequency = new FakeParam(1000); this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0); this.knee = new FakeParam(0); this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01); this.release = new FakeParam(0.1); this.delayTime = new FakeParam(0);
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(d) {{ this.to.add(d); return d; }}
    disconnect(d) {{ if (d) this.to.delete(d); else this.to.clear(); }}
    start() {{}} stop() {{}} setPosition() {{}}
  }}
  class FakeAWN extends FakeNode {{ constructor(c, name, opts) {{ super('AWN:' + name); this.name = name; this.opts = opts; }} }}
  class FakeCtx {{
    constructor() {{
      this.sampleRate = 48000; this.currentTime = 0; this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{ addModule: () => Promise.resolve() }};
    }}
    createGain() {{ return new FakeNode('g'); }}
    createBiquadFilter() {{ return new FakeNode('bq'); }}
    createDynamicsCompressor() {{ return new FakeNode('c'); }}
    createWaveShaper() {{ return new FakeNode('ws'); }}
    createDelay() {{ return new FakeNode('d'); }}
    createOscillator() {{ return new FakeNode('o'); }}
    createConvolver() {{ return new FakeNode('cv'); }}
    createPanner() {{ return new FakeNode('p'); }}
    createAnalyser() {{ return new FakeNode('a'); }}
    createChannelSplitter() {{ return new FakeNode('sp'); }}
    createChannelMerger() {{ return new FakeNode('mg'); }}
  }}
  const sb = {{
    window: null, addEventListener: () => {{}}, removeEventListener: () => {{}},
    document: {{ querySelector: () => null, querySelectorAll: () => [], getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}}, body: {{ appendChild() {{}} }} }},
    AudioContext: FakeCtx, AudioWorkletNode: FakeAWN, WebAssembly,
    fetch: () => Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }}),
    console, setTimeout, clearTimeout, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {{}},
    localStorage: {{ getItem: () => null, setItem: () => {{}} }}
  }};
  sb.window = sb; sb.window.isSecureContext = true;
  vm.runInNewContext(rackCode, sb);
  const Rack = sb.window.Rack;
  const ctx = new FakeCtx();
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.eq.enabled = true; s.eq.highGain = 4; s.eq.engine = 'wasm';
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmEq(s, false);
  g.chain.applySettings(s, true);
  const eqWasmWiredOnWasm = g.chain.inputGain.to.has(g.chain.eqWasmNode);
  const eqWebWiredOnWasm = g.chain.inputGain.to.has(g.chain.eqHP);
  s.eq.engine = 'webaudio';
  g.chain.applySettings(s, true);
  const eqWasmWiredOnWeb = g.chain.inputGain.to.has(g.chain.eqWasmNode);
  const eqWebWiredOnWeb = g.chain.inputGain.to.has(g.chain.eqHP);

  console.log(JSON.stringify({{
    bell14k, bell18k, hp40, shelf16k, eqCpuMs,
    eqWasmWiredOnWasm, eqWebWiredOnWasm, eqWasmWiredOnWeb, eqWebWiredOnWeb
  }}));
}})();
"""
    got = run_node(script)
    assert abs(got["bell14k"] - 12.0) < 0.2, f"14 kHz bell off: {got['bell14k']}"
    assert got["bell18k"] > 7.5, f"18 kHz bell cramped: {got['bell18k']}"
    assert got["hp40"] < -20.0, f"1073 HPF 160 Hz weak at 40 Hz: {got['hp40']}"
    assert abs(got["shelf16k"] - 6.0) < 0.5, f"1073 12k shelf off: {got['shelf16k']}"
    assert got["eqCpuMs"] < 500, f"5s stereo WASM EQ too slow: {got['eqCpuMs']} ms"
    assert got["eqWasmWiredOnWasm"] is True
    assert got["eqWebWiredOnWasm"] is False
    assert got["eqWasmWiredOnWeb"] is False
    assert got["eqWebWiredOnWeb"] is True


def test_wasm_comp_76ln_dsp_and_ab_switch():
    """Phase 3: verify compiled comp_* WASM exports (zero-latency 76-LN FET compressor,
    soft knee, All-Buttons-In, GR VU telemetry, and live WEBAUDIO | WASM A/B routing)."""
    rack_src = RACK_JS.read_text(encoding="utf-8")
    assert 'id="comp-engine-switch"' in rack_src
    assert "yeufonic-rack-comp" in WORKLET_PATH.read_text(encoding="utf-8")

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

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
      outL: new Float32Array(buf, exp.comp_out_l(h), 512),
      outR: new Float32Array(buf, exp.comp_out_r(h), 512),
    }};
  }}

  // 1. Static 4:1 compression accuracy (-6 dBFS sine, thresh -18 dB, hard knee -> ~9 dB GR)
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

  // 2. All-Buttons-In (20:1, knee 0)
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

  // 3. CPU speed: 10s stereo
  const t0 = Date.now();
  const blocks10s = Math.ceil((sr * 10) / 128);
  for (let b = 0; b < blocks10s; b++) exp.comp_process(h, 128);
  const compCpu10sMs = Date.now() - t0;
  exp.comp_destroy(h);

  // 4. Live A/B routing + getGainReduction() in rack.js
  class FakeParam {{ constructor(v) {{ this.value = v || 0; }} setTargetAtTime(v) {{ this.value = v; }} }}
  class FakeNode {{
    constructor(k) {{
      this.kind = k; this.to = new Set(); this.reduction = -3.5;
      this.gain = new FakeParam(1); this.frequency = new FakeParam(1000); this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0); this.knee = new FakeParam(0); this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01); this.release = new FakeParam(0.1); this.delayTime = new FakeParam(0);
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(d) {{ this.to.add(d); return d; }}
    disconnect(d) {{ if (d) this.to.delete(d); else this.to.clear(); }}
    start() {{}} stop() {{}} setPosition() {{}}
  }}
  class FakeAWN extends FakeNode {{ constructor(c, name, opts) {{ super('AWN:' + name); this.name = name; this.opts = opts; }} }}
  class FakeCtx {{
    constructor() {{
      this.sampleRate = 48000; this.currentTime = 0; this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{ addModule: () => Promise.resolve() }};
    }}
    createGain() {{ return new FakeNode('g'); }}
    createBiquadFilter() {{ return new FakeNode('bq'); }}
    createDynamicsCompressor() {{ return new FakeNode('c'); }}
    createWaveShaper() {{ return new FakeNode('ws'); }}
    createDelay() {{ return new FakeNode('d'); }}
    createOscillator() {{ return new FakeNode('o'); }}
    createConvolver() {{ return new FakeNode('cv'); }}
    createPanner() {{ return new FakeNode('p'); }}
    createAnalyser() {{ return new FakeNode('a'); }}
    createChannelSplitter() {{ return new FakeNode('sp'); }}
    createChannelMerger() {{ return new FakeNode('mg'); }}
  }}
  const sb = {{
    window: null, addEventListener: () => {{}}, removeEventListener: () => {{}},
    document: {{ querySelector: () => null, querySelectorAll: () => [], getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}}, body: {{ appendChild() {{}} }} }},
    AudioContext: FakeCtx, AudioWorkletNode: FakeAWN, WebAssembly,
    fetch: () => Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }}),
    console, setTimeout, clearTimeout, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {{}},
    localStorage: {{ getItem: () => null, setItem: () => {{}} }}
  }};
  sb.window = sb; sb.window.isSecureContext = true;
  vm.runInNewContext(rackCode, sb);
  const Rack = sb.window.Rack;
  const ctx = new FakeCtx();
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.comp.enabled = true; s.comp.mix = 0.5; s.comp.engine = 'wasm';
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmComp(s.comp, false);
  g.chain.applySettings(s, true);
  g.chain.compWasmNode.port.onmessage({{ data: {{ type: 'gr', gr: 7.2 }} }});
  const compWasmWired = g.chain.compInSrc.to.has(g.chain.compWasmNode);
  const compWebWiredWhenWasm = g.chain.compInSrc.to.has(g.chain.compressor);
  const dryGainWhenWasm = g.chain.compDryGain.gain.value;
  const grVuWhenWasm = g.chain.getGainReduction();

  s.comp.engine = 'webaudio';
  g.chain.applySettings(s, true);
  const compWasmWiredWhenWeb = g.chain.compInSrc.to.has(g.chain.compWasmNode);
  const compWebWiredWhenWeb = g.chain.compInSrc.to.has(g.chain.compressor);
  const dryGainWhenWeb = g.chain.compDryGain.gain.value;
  const grVuWhenWeb = g.chain.getGainReduction();

  console.log(JSON.stringify({{
    gr4to1, grAll, compCpu10sMs,
    compWasmWired, compWebWiredWhenWasm, dryGainWhenWasm, grVuWhenWasm,
    compWasmWiredWhenWeb, compWebWiredWhenWeb, dryGainWhenWeb, grVuWhenWeb
  }}));
}})();
"""
    got = run_node(script)
    assert abs(got["gr4to1"] - 9.0) < 0.8, f"4:1 GR unexpected: {got['gr4to1']}"
    assert got["grAll"] > 12.0, f"All-Buttons-In GR too small: {got['grAll']}"
    assert got["compCpu10sMs"] < 500, f"10s stereo WASM comp too slow: {got['compCpu10sMs']} ms"
    assert got["compWasmWired"] is True
    assert got["compWebWiredWhenWasm"] is False
    assert got["dryGainWhenWasm"] == 0.0
    assert abs(got["grVuWhenWasm"] - 7.2) < 1e-4
    assert got["compWasmWiredWhenWeb"] is False
    assert got["compWebWiredWhenWeb"] is True
    assert abs(got["dryGainWhenWeb"] - 0.5) < 1e-4
    assert abs(got["grVuWhenWeb"] - 3.5) < 1e-4


def test_wasm_echo_501_dsp_and_ab_switch():
    """Phase 4: verify compiled echo_* WASM exports (4-head tape echo, BBD chorus,
    3-spring tank, Baxandall tone, CPU speed) and live WEBAUDIO | WASM A/B routing."""
    rack_src = RACK_JS.read_text(encoding="utf-8")
    assert 'id="echo-engine-switch"' in rack_src
    assert "yeufonic-rack-echo" in WORKLET_PATH.read_text(encoding="utf-8")

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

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
      outR: new Float32Array(buf, exp.echo_out_r(h), 512),
    }};
  }}

  // 1. Tape echo 100 ms + repeat decay (kill-dry)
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

  // 2. All sub-units active (BBD Chorus + 4-Head Tape + S on S + 3-Spring Tank + Tone) CPU benchmark (5s stereo)
  exp.echo_set_params(h, 1, 1, 1, 0.6, 1, 0.12, 0.24, 0.36, 1.1, 0.62, 0.62, 0.62, 0.85, 0.55, 0.5, 0.45, 2.0, 3.0, 1);
  const v2 = views();
  for (let i = 0; i < 128; i++) {{ v2.inL[i] = 0.4 * Math.sin(i * 0.12); v2.inR[i] = v2.inL[i]; }}
  const t0 = Date.now();
  const blocks5s = Math.ceil((sr * 5) / 128);
  for (let b = 0; b < blocks5s; b++) exp.echo_process(h, 128);
  const echoCpu5sMs = Date.now() - t0;
  const levelDb = exp.echo_level_db(h);
  exp.echo_destroy(h);

  // 3. Live A/B routing in rack.js: WASM disconnects Web Audio echo feedback cycle & spring convolver
  class FakeParam {{ constructor(v) {{ this.value = v || 0; }} setTargetAtTime(v) {{ this.value = v; }} }}
  class FakeNode {{
    constructor(k) {{
      this.kind = k; this.to = new Set();
      this.gain = new FakeParam(1); this.frequency = new FakeParam(1000); this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0); this.knee = new FakeParam(0); this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01); this.release = new FakeParam(0.1); this.delayTime = new FakeParam(0);
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(d) {{ this.to.add(d); return d; }}
    disconnect(d) {{ if (d) this.to.delete(d); else this.to.clear(); }}
    start() {{}} stop() {{}} setPosition() {{}}
  }}
  class FakeAWN extends FakeNode {{ constructor(c, name, opts) {{ super('AWN:' + name); this.name = name; this.opts = opts; }} }}
  class FakeCtx {{
    constructor() {{
      this.sampleRate = 48000; this.currentTime = 0; this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{ addModule: () => Promise.resolve() }};
    }}
    createGain() {{ return new FakeNode('g'); }}
    createBiquadFilter() {{ return new FakeNode('bq'); }}
    createDynamicsCompressor() {{ return new FakeNode('c'); }}
    createWaveShaper() {{ return new FakeNode('ws'); }}
    createDelay() {{ return new FakeNode('d'); }}
    createOscillator() {{ return new FakeNode('o'); }}
    createConvolver() {{ return new FakeNode('cv'); }}
    createPanner() {{ return new FakeNode('p'); }}
    createAnalyser() {{ return new FakeNode('a'); }}
    createChannelSplitter() {{ return new FakeNode('sp'); }}
    createChannelMerger() {{ return new FakeNode('mg'); }}
    createBuffer(ch, len, sr) {{
      const d = Array.from({{ length: ch }}, () => new Float32Array(len));
      return {{ numberOfChannels: ch, length: len, sampleRate: sr, getChannelData: (i) => d[i] }};
    }}
  }}
  const sb = {{
    window: null, addEventListener: () => {{}}, removeEventListener: () => {{}},
    document: {{ querySelector: () => null, querySelectorAll: () => [], getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}}, body: {{ appendChild() {{}} }} }},
    AudioContext: FakeCtx, AudioWorkletNode: FakeAWN, WebAssembly,
    fetch: () => Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }}),
    console, setTimeout, clearTimeout, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {{}},
    localStorage: {{ getItem: () => null, setItem: () => {{}} }}
  }};
  sb.window = sb; sb.window.isSecureContext = true;
  vm.runInNewContext(rackCode, sb);
  const Rack = sb.window.Rack;
  const ctx = new FakeCtx();
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.echo = Object.assign(Rack.defaultEcho(), {{
    enabled: true, chorusOn: true, echoOn: true, repeatMode: 'repeat', intensity: 0.6,
    echoVolume: 0.5, reverbVolume: 0.4, engine: 'wasm'
  }});
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmEcho(s.echo, false);
  g.chain.applySettings(s, true);
  const wasmWired = g.chain.echoInSrc.to.has(g.chain.echoWasmNode);
  const webFbWhenWasm = g.chain.echoFeedbackGain.to.has(g.chain.echoTapeIn);
  const webSpringWhenWasm = g.chain.echoSpringReady;

  s.echo.engine = 'webaudio';
  g.chain.applySettings(s, true);
  const wasmWiredWhenWeb = g.chain.echoInSrc.to.has(g.chain.echoWasmNode);
  const webFbWhenWeb = g.chain.echoFeedbackGain.to.has(g.chain.echoTapeIn);
  const webSpringWhenWeb = g.chain.echoSpringReady;

  console.log(JSON.stringify({{
    pEcho1, pEcho2, echoCpu5sMs, levelDb,
    wasmWired, webFbWhenWasm, webSpringWhenWasm,
    wasmWiredWhenWeb, webFbWhenWeb, webSpringWhenWeb
  }}));
}})();
"""
    got = run_node(script)
    assert got["pEcho1"] > 0.2, f"First echo missing: {got['pEcho1']}"
    assert 0.08 < got["pEcho2"] < got["pEcho1"], f"Second echo decay off: {got['pEcho2']} vs {got['pEcho1']}"
    assert got["echoCpu5sMs"] < 500, f"5s stereo 501 Echo too slow: {got['echoCpu5sMs']} ms"
    assert got["levelDb"] > -10.0, f"Echo input level telemetry off: {got['levelDb']}"
    assert got["wasmWired"] is True
    assert got["webFbWhenWasm"] is False
    assert got["webSpringWhenWasm"] is False
    assert got["wasmWiredWhenWeb"] is False
    assert got["webFbWhenWeb"] is True
    assert got["webSpringWhenWeb"] is True


def test_wasm_imager_2420_dsp_and_ab_switch():
    """Phase 5: verify compiled imager_* WASM exports (64-bit M/S width, 90 Hz mono anchor,
    4x valve harmonics, CPU speed) and live WEBAUDIO | WASM A/B routing in rack.js."""
    rack_src = RACK_JS.read_text(encoding="utf-8")
    assert 'id="imager-engine-switch"' in rack_src
    assert "yeufonic-rack-imager" in WORKLET_PATH.read_text(encoding="utf-8")

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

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

  // 1. Width 2.4x at 4 kHz, mono bass anchor at 50 Hz
  exp.imager_set_params(h, 1, 9, 5, 9, 0, 0, 1, 1);
  const ratio4k = measureSideRatio(4000);
  const ratio50 = measureSideRatio(50);

  // 2. CPU speed: 10s stereo with Bass Punch + 4x Tube Harmonics ON
  exp.imager_set_params(h, 1, 7, 6, 5, 1, 1, 6, 1);
  const v2 = views();
  for (let i = 0; i < 128; i++) {{ v2.inL[i] = 0.4 * Math.sin(i * 0.1); v2.inR[i] = 0.4 * Math.cos(i * 0.1); }}
  const t0 = Date.now();
  const blocks10s = Math.ceil((sr * 10) / 128);
  for (let b = 0; b < blocks10s; b++) exp.imager_process(h, 128);
  const imagerCpu10sMs = Date.now() - t0;
  exp.imager_destroy(h);

  // 3. Live A/B routing in rack.js
  class FakeParam {{ constructor(v) {{ this.value = v || 0; }} setTargetAtTime(v) {{ this.value = v; }} }}
  class FakeNode {{
    constructor(k) {{
      this.kind = k; this.to = new Set();
      this.gain = new FakeParam(1); this.frequency = new FakeParam(1000); this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0); this.knee = new FakeParam(0); this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01); this.release = new FakeParam(0.1); this.delayTime = new FakeParam(0);
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(d) {{ this.to.add(d); return d; }}
    disconnect(d) {{ if (d) this.to.delete(d); else this.to.clear(); }}
    start() {{}} stop() {{}} setPosition() {{}}
  }}
  class FakeAWN extends FakeNode {{ constructor(c, name, opts) {{ super('AWN:' + name); this.name = name; this.opts = opts; }} }}
  class FakeCtx {{
    constructor() {{
      this.sampleRate = 48000; this.currentTime = 0; this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{ addModule: () => Promise.resolve() }};
    }}
    createGain() {{ return new FakeNode('g'); }}
    createBiquadFilter() {{ return new FakeNode('bq'); }}
    createDynamicsCompressor() {{ return new FakeNode('c'); }}
    createWaveShaper() {{ return new FakeNode('ws'); }}
    createDelay() {{ return new FakeNode('d'); }}
    createOscillator() {{ return new FakeNode('o'); }}
    createConvolver() {{ return new FakeNode('cv'); }}
    createPanner() {{ return new FakeNode('p'); }}
    createAnalyser() {{ return new FakeNode('a'); }}
    createChannelSplitter() {{ return new FakeNode('sp'); }}
    createChannelMerger() {{ return new FakeNode('mg'); }}
  }}
  const sb = {{
    window: null, addEventListener: () => {{}}, removeEventListener: () => {{}},
    document: {{ querySelector: () => null, querySelectorAll: () => [], getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}}, body: {{ appendChild() {{}} }} }},
    AudioContext: FakeCtx, AudioWorkletNode: FakeAWN, WebAssembly,
    fetch: () => Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }}),
    console, setTimeout, clearTimeout, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {{}},
    localStorage: {{ getItem: () => null, setItem: () => {{}} }}
  }};
  sb.window = sb; sb.window.isSecureContext = true;
  vm.runInNewContext(rackCode, sb);
  const Rack = sb.window.Rack;
  const ctx = new FakeCtx();
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.imager = Object.assign({{}}, s.imager, {{ enabled: true, bigness: 5, harmonics: true, tubeHarmonics: 4, engine: 'wasm' }});
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmImager(s.imager, false);
  g.chain.applySettings(s, true);
  const imWasmWired = g.chain.imagerInSrc.to.has(g.chain.imagerWasmNode);
  const imWebWiredWhenWasm = g.chain.imagerInSrc.to.has(g.chain.imagerSplitter);

  s.imager.engine = 'webaudio';
  g.chain.applySettings(s, true);
  const imWasmWiredWhenWeb = g.chain.imagerInSrc.to.has(g.chain.imagerWasmNode);
  const imWebWiredWhenWeb = g.chain.imagerInSrc.to.has(g.chain.imagerSplitter);

  console.log(JSON.stringify({{
    ratio4k, ratio50, imagerCpu10sMs,
    imWasmWired, imWebWiredWhenWasm, imWasmWiredWhenWeb, imWebWiredWhenWeb
  }}));
}})();
"""
    got = run_node(script)
    assert abs(got["ratio4k"] - 2.4) < 0.15, f"4 kHz width off: {got['ratio4k']}"
    assert got["ratio50"] < 0.25, f"50 Hz mono bass anchor failed: {got['ratio50']}"
    assert got["imagerCpu10sMs"] < 500, f"10s stereo Imager too slow: {got['imagerCpu10sMs']} ms"
    assert got["imWasmWired"] is True
    assert got["imWebWiredWhenWasm"] is False
    assert got["imWasmWiredWhenWeb"] is False
    assert got["imWebWiredWhenWeb"] is True


def test_wasm_reverb_480l_dsp_and_ab_switch():
    """Phase 6: verify compiled reverb_* WASM exports (real-time algorithmic 480L tank,
    RMS parity, Dynamic Wet Ducker telemetry, CPU speed) and live WEBAUDIO | WASM A/B routing."""
    rack_src = RACK_JS.read_text(encoding="utf-8")
    assert 'id="reverb-engine-switch"' in rack_src
    assert "yeufonic-rack-reverb" in WORKLET_PATH.read_text(encoding="utf-8")

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(WASM_PATH))});
const rackCode = fs.readFileSync({json.dumps(str(RACK_JS))}, 'utf8');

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

  // 1. Large Hall Delta wet RMS parity against 0.72 * (2.4/1.8)^0.14 = 0.75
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

  // 2. Dynamic Wet Ducker + CPU benchmark (10s stereo Cathedral RT 5.2s with all filters + ducker)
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

  // 3. Live A/B routing in rack.js (WASM skips ConvolverNode buffer allocation & feeds getReverbDuckDb)
  class FakeParam {{ constructor(v) {{ this.value = v || 0; }} setTargetAtTime(v) {{ this.value = v; }} }}
  class FakeNode {{
    constructor(k) {{
      this.kind = k; this.to = new Set(); this.buffer = null;
      this.gain = new FakeParam(1); this.frequency = new FakeParam(1000); this.Q = new FakeParam(1);
      this.threshold = new FakeParam(0); this.knee = new FakeParam(0); this.ratio = new FakeParam(1);
      this.attack = new FakeParam(0.01); this.release = new FakeParam(0.1); this.delayTime = new FakeParam(0);
      this.port = {{ messages: [], postMessage(m) {{ this.messages.push(m); }} }};
    }}
    connect(d) {{ this.to.add(d); return d; }}
    disconnect(d) {{ if (d) this.to.delete(d); else this.to.clear(); }}
    start() {{}} stop() {{}} setPosition() {{}}
  }}
  class FakeAWN extends FakeNode {{ constructor(c, name, opts) {{ super('AWN:' + name); this.name = name; this.opts = opts; }} }}
  class FakeCtx {{
    constructor() {{
      this.sampleRate = 48000; this.currentTime = 0; this.state = 'running';
      this.destination = new FakeNode('dest');
      this.audioWorklet = {{ addModule: () => Promise.resolve() }};
    }}
    createGain() {{ return new FakeNode('g'); }}
    createBiquadFilter() {{ return new FakeNode('bq'); }}
    createDynamicsCompressor() {{ return new FakeNode('c'); }}
    createWaveShaper() {{ return new FakeNode('ws'); }}
    createDelay() {{ return new FakeNode('d'); }}
    createOscillator() {{ return new FakeNode('o'); }}
    createConvolver() {{ return new FakeNode('cv'); }}
    createPanner() {{ return new FakeNode('p'); }}
    createAnalyser() {{ return new FakeNode('a'); }}
    createChannelSplitter() {{ return new FakeNode('sp'); }}
    createChannelMerger() {{ return new FakeNode('mg'); }}
    createBuffer(ch, len, sr) {{
      const d = Array.from({{ length: ch }}, () => new Float32Array(len));
      return {{ numberOfChannels: ch, length: len, sampleRate: sr, getChannelData: (i) => d[i] }};
    }}
  }}
  const sb = {{
    window: null, addEventListener: () => {{}}, removeEventListener: () => {{}},
    document: {{ querySelector: () => null, querySelectorAll: () => [], getElementById: () => null,
      createElement: () => ({{ style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }}, appendChild() {{}} }}),
      addEventListener: () => {{}}, body: {{ appendChild() {{}} }} }},
    AudioContext: FakeCtx, AudioWorkletNode: FakeAWN, WebAssembly,
    fetch: () => Promise.resolve({{ ok: true, arrayBuffer: () => Promise.resolve(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)) }}),
    console, setTimeout, clearTimeout, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {{}},
    localStorage: {{ getItem: () => null, setItem: () => {{}} }}
  }};
  sb.window = sb; sb.window.isSecureContext = true;
  vm.runInNewContext(rackCode, sb);
  const Rack = sb.window.Rack;
  const ctx = new FakeCtx();
  const s = JSON.parse(JSON.stringify(Rack.settings));
  s.reverb = Object.assign(Rack.defaultReverb(), {{ enabled: true, mix: 0.05, duckAmount: 40, engine: 'wasm' }});
  const g = Rack.buildGraph(ctx, s);
  await g.chain.ensureWasmReverb(s.reverb, false);
  g.chain.applySettings(s, true);
  g.chain.reverbWasmNode.port.onmessage({{ data: {{ type: 'duck', db: 6.4 }} }});
  const rvWasmWired = g.chain.reverbInSrc.to.has(g.chain.reverbWasmNode);
  const rvWebWiredWhenWasm = g.chain.reverbInSrc.to.has(g.chain.reverbSendGain);
  const rvConvBufWhenWasm = Boolean(g.chain.reverbConvolver.buffer);
  const duckReadoutWasm = g.chain.getReverbDuckDb();

  s.reverb.engine = 'webaudio';
  g.chain.applySettings(s, true);
  const rvWasmWiredWhenWeb = g.chain.reverbInSrc.to.has(g.chain.reverbWasmNode);
  const rvWebWiredWhenWeb = g.chain.reverbInSrc.to.has(g.chain.reverbSendGain);
  const rvConvBufWhenWeb = Boolean(g.chain.reverbConvolver.buffer);

  console.log(JSON.stringify({{
    hallRms, preMax, duckDb, revCpu10sMs,
    rvWasmWired, rvWebWiredWhenWasm, rvConvBufWhenWasm, duckReadoutWasm,
    rvWasmWiredWhenWeb, rvWebWiredWhenWeb, rvConvBufWhenWeb
  }}));
}})();
"""
    got = run_node(script)
    assert got["preMax"] < 1e-4, f"Leaked before 28 ms pre-delay: {got['preMax']}"
    assert 0.62 <= got["hallRms"] <= 0.88, f"Large Hall RMS off 0.75 target: {got['hallRms']}"
    assert got["duckDb"] > 5.0, f"Ducker GR too small: {got['duckDb']}"
    assert got["revCpu10sMs"] < 500, f"10s stereo 480L too slow: {got['revCpu10sMs']} ms"
    assert got["rvWasmWired"] is True
    assert got["rvWebWiredWhenWasm"] is False
    assert got["rvConvBufWhenWasm"] is False
    assert abs(got["duckReadoutWasm"] - 6.4) < 1e-4
    assert got["rvWasmWiredWhenWeb"] is False
    assert got["rvWebWiredWhenWeb"] is True
    assert got["rvConvBufWhenWeb"] is True
