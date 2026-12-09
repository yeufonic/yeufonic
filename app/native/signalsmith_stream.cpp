// Streaming wrapper around Signalsmith Stretch (MIT) for smooth per-frame
// pitch-contour shifting with optional formant preservation and exact latency
// compensation.
//
// Built as a small shared library (libsignalsmith_stream.so) loaded via ctypes
// by app/vocalharmony.py.

#include "third_party/signalsmith-stretch/signalsmith-stretch.h"

#include <algorithm>
#include <cmath>
#include <vector>

#ifdef _WIN32
#define SIGNALSMITH_EXPORT __declspec(dllexport)
#else
#define SIGNALSMITH_EXPORT __attribute__((visibility("default")))
#endif

extern "C" {

// Shift a mono float32 signal `input[n_samples]` using a per-frame semitone
// curve `semis_per_frame[n_frames]` (one value every `hop_samples` samples).
//
// Parameters:
//   input            - mono float32 samples, length n_samples
//   n_samples        - number of input/output samples
//   sample_rate      - sample rate in Hz
//   semis_per_frame  - semitone shift per frame (length n_frames), smoothly varied per block
//   f0_per_frame     - optional lead f0 in Hz per frame (length n_frames, or nullptr); 0 = auto
//   n_frames         - number of control frames
//   hop_samples      - control frame hop in samples (e.g. round(0.01 * sample_rate))
//   formant_factor   - formant multiplier (1.0 = preserve/neutral, >1 brighter, <1 darker)
//   compensate_pitch - non-zero to enable Signalsmith's pitch-compensated formant preservation
//   tonality_hz      - optional tonality limit in Hz (0 = disabled)
//   seed             - deterministic RNG seed for reproducible output
//   output           - mono float32 output buffer, length n_samples
//
// Returns 0 on success, non-zero on invalid arguments.
SIGNALSMITH_EXPORT int signalsmith_shift_curve(
    const float* input,
    int n_samples,
    int sample_rate,
    const float* semis_per_frame,
    const float* f0_per_frame,
    int n_frames,
    int hop_samples,
    float formant_factor,
    int compensate_pitch,
    float tonality_hz,
    long seed,
    float* output
) {
    if (!input || !output || !semis_per_frame || n_samples <= 0 || sample_rate <= 0 || n_frames <= 0 || hop_samples <= 0) {
        return 1;
    }

    signalsmith::stretch::SignalsmithStretch<float> stretch(seed);
    // 100 ms window, 20 ms synthesis interval: crisp vocal harmonics with responsive
    // pitch-glide tracking (presetDefault uses 120 ms / 30 ms).
    const int block_len = std::max(256, static_cast<int>(std::round(sample_rate * 0.10)));
    const int interval_len = std::max(64, static_cast<int>(std::round(sample_rate * 0.02)));
    stretch.configure(1, block_len, interval_len, false);

    const float tonality_limit = (tonality_hz > 0.0f) ? (tonality_hz / static_cast<float>(sample_rate)) : 0.0f;
    const bool use_formant = (compensate_pitch != 0) || (std::fabs(formant_factor - 1.0f) > 1e-4f);
    if (use_formant) {
        stretch.setFormantFactor(formant_factor > 0.0f ? formant_factor : 1.0f, compensate_pitch != 0);
    }

    const int in_lat = stretch.inputLatency();
    const int out_lat = stretch.outputLatency();
    const int total_lat = in_lat + out_lat;
    const int total_feed = n_samples + total_lat;

    // Step in control-frame hops (capped to <= interval_len) so parameter changes
    // track the smoothed pitch curve cleanly without extra overhead.
    const int step = std::max(32, std::min(hop_samples, interval_len));
    std::vector<float> in_buf(step, 0.0f);
    std::vector<float> out_buf(step, 0.0f);

    float* in_ptrs[1] = {in_buf.data()};
    float* out_ptrs[1] = {out_buf.data()};

    int fed = 0;
    while (fed < total_feed) {
        const int chunk = std::min(step, total_feed - fed);
        for (int i = 0; i < chunk; ++i) {
            const int src = fed + i;
            in_buf[i] = (src < n_samples) ? input[src] : 0.0f;
        }

        // The STFT centre currently being shifted is `in_lat` samples behind the
        // input write head.
        const int center = std::max(0, std::min(n_samples - 1, fed - in_lat + chunk / 2));
        const int frame = std::max(0, std::min(n_frames - 1, center / hop_samples));

        stretch.setTransposeSemitones(semis_per_frame[frame], tonality_limit);
        if (use_formant && f0_per_frame) {
            const float f0 = f0_per_frame[frame];
            stretch.setFormantBase(f0 > 0.0f ? (f0 / static_cast<float>(sample_rate)) : 0.0f);
        }

        stretch.process(in_ptrs, chunk, out_ptrs, chunk);

        // Copy samples that fall inside [total_lat, total_lat + n_samples) into output.
        const int out_start = fed;
        const int out_end = fed + chunk;
        const int copy_lo = std::max(out_start, total_lat);
        const int copy_hi = std::min(out_end, total_lat + n_samples);
        for (int s = copy_lo; s < copy_hi; ++s) {
            output[s - total_lat] = out_buf[s - out_start];
        }

        fed += chunk;
    }

    return 0;
}

}  // extern "C"
