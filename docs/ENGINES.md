# Choosing an engine

Yeufonic makes its songs with YuE2, and runs YuE2 on one of two engines. You choose one when you set
Yeufonic up, only that one runs, and you can switch later. Your library, your settings and your LoRAs
are the same whichever runs.

- **ComfyUI** does everything Yeufonic can do, LoRA training included. It works best with a graphics
  card with 12 GB of video memory or more.
- **yue2.cpp** is a smaller native engine, for graphics cards with less memory. It makes songs, covers
  and instrumentals, and with its two optional add-ons it drafts lyrics and draws take pictures on your
  PC too. It does not train LoRAs.

## What each one does

| | ComfyUI | yue2.cpp |
|---|---|---|
| Songs, covers and instrumentals | Yes | Yes |
| Score plans, and editing them before the render | Yes | Yes |
| Transcribing a recording into a score | Yes | Yes |
| Style LoRAs, the instrumental LoRA, production polish | Yes | Yes |
| Harmony, **Follow this structure exactly**, **Expand to full song** | Yes | Yes |
| A song with no score, **Follow the style** in Advanced | Yes | Yes |
| Corpora and LoRA training | Yes | No: use LoRAs trained elsewhere, or on a ComfyUI install |
| Lyrics drafted on your PC (Gemma) | Yes | With the Gemma add-on |
| Take pictures described and drawn on your PC (Gemma, FLUX.2 klein 4B or 9B) | Yes | With the Gemma and pictures add-ons |
| Take pictures by FLUX 3 klein (added by hand) | Yes | With the pictures add-on, GGUF model and Qwen3-VL 4B as GGUF |
| Take pictures by FIBO 2.0 (install option, non-commercial) | Yes | No |
| [Music videos](../app/static/guide.md#music-videos) (LTX-2.5, an option of the installer) | Yes, with an NVIDIA card | No |
| An external LLM for lyrics, styles and pictures | Yes | Yes |
| Stems, and hearing the words of a recording | On the graphics card | On the processor |
| Models to download | About 19 GB, 27 GB with pictures | About 5.4 GB; 6.1 GB more for Gemma, 6.9 GB for pictures |
| The YuE2 model | Full quality (BF16), or low memory (INT8) | Near full quality (Q8); full precision or smaller sizes can be chosen |
| Video memory between jobs | Keeps its models loaded until the app unloads them | Lets go of everything after each job |

Both run the same YuE2 model and read the same scores, styles and lyrics. They differ in how they
compress and sample it, so the same score and seed make a different take on each, not the same one.
Some songs come out better on one, some on the other.

A control that needs the other engine is greyed out and says so, **About** says which engine is
running, and each take's card says which engine rendered it.

## Which one to choose

- **A graphics card with 12 GB or more**, or you want to train LoRAs: **ComfyUI**.
- **A card with less memory**, or you would rather keep the graphics card free between songs:
  **yue2.cpp**. Add Gemma and pictures if you want lyrics and pictures made on your PC; without them an
  external LLM, set up in Settings, can do both.
- **Not sure?** Start with the one that suits your card and try the other later: switching keeps
  everything you have made.

## With Docker (Linux, or Windows with WSL2)

The engine is chosen by `scripts/fetch-models.sh`, which fetches its models and writes the choice to
`.env`, where every `docker compose` command reads it.

### Setting up

On a new install, ComfyUI is the default:

```sh
sh scripts/fetch-models.sh                # ComfyUI, with Gemma
sh scripts/fetch-models.sh --pictures     # ... and FLUX.2 klein for take pictures
# sh scripts/fetch-models.sh --fibo       # ... or FIBO 2.0 (non-commercial, CC BY-NC 4.0)
docker compose up -d --build
```

Without `--cpp` or `--comfyui` the script keeps the engine the install already has, so on an install running
yue2.cpp these stay on yue2.cpp: to change engine, see [Switching](#switching).

For yue2.cpp, add `--cpp`, and either add-on or both:

```sh
sh scripts/fetch-models.sh --cpp                      # yue2.cpp alone
sh scripts/fetch-models.sh --cpp --gemma --pictures   # with Gemma and take pictures
docker compose up -d --build
```

With `--cpp` the script writes `COMPOSE_FILE=compose.yml:compose.cpp.yml` to `.env`, ending in
`:compose.override.yml` if you have one (once the files are named there, Docker no longer reads the override by
itself: add it to the line if you make one later), and with an add-on
`COMPOSE_PROFILES=gemma,pictures` (the ones you chose). It fetches Gemma with Docker, so Docker must be
running.

yue2.cpp's server and the picture server are ready-made images, which `docker compose up` downloads from
GitHub's container registry (`ghcr.io/yeufonic`) the first time, a few GB that the two share most of.
They are built by this repository's own workflow, `.github/workflows/engine-images.yml`, from the
`engine-cpp/` and `engine-pictures/` folders, for every NVIDIA generation from the RTX 20 on, and each carries a
build attestation saying so, which you can check with GitHub's CLI:

```sh
gh attestation verify oci://ghcr.io/yeufonic/yeufonic-engine-cpp:<tag> --owner yeufonic
```

(the tag is the one `compose.cpp.yml` names). To build them on your PC instead, set `YUE2CPP_BUILD=1` for the
script: `YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`. It adds `compose.cpp-build.yml`, and the build is
compiled for your card alone; it still takes a while.

### Switching

One command each way, then start Yeufonic again. **From ComfyUI to yue2.cpp:**

```sh
sh scripts/fetch-models.sh --cpp --gemma --pictures   # or without the add-ons you do not want
docker compose up -d --build
```

**From yue2.cpp to ComfyUI:**

```sh
sh scripts/fetch-models.sh --comfyui      # add --pictures for take pictures
docker compose up -d --build
```

The script fetches the models the engine needs, changes `.env`, and stops and removes the engine you are
leaving, so it lets go of the graphics card before the other starts. Without `--cpp` or `--comfyui` it keeps
the engine you have, so adding `--loras` later, say, changes nothing else.

The first start of an engine takes a while (ComfyUI's image is built, yue2.cpp's downloaded); switching back to
one you have used before does not.
Each engine's models stay in `models/` when you switch away, so switching back downloads nothing. To
free the space, remove them: `models/yue2cpp/`, `models/ollama/` and `models/text_encoders/Qwen3-*.gguf`
are yue2.cpp's, Gemma's and its picture encoder's; `models/checkpoints/` and
`models/text_encoders/gemma4_*` are ComfyUI's. The engine you left also keeps its Docker images
(`docker image rm yeufonic-engine` removes ComfyUI's; `docker images ghcr.io/yeufonic/*` lists yue2.cpp's).

### Settings

| In `.env` | What it does |
|---|---|
| `YUE2CPP_MODEL` | Which size of YuE2 yue2.cpp uses: `YuE2-3B-Q8_0.gguf` (the default), `YuE2-3B-BF16.gguf` (full precision, 7.2 GB), `YuE2-3B-Q6_K.gguf` or `YuE2-3B-Q5_K_M.gguf` (smaller). `fetch-models.sh --cpp-model q8\|q6\|q5\|bf16` sets it, with the two below, and fetches that one |
| `YUE2CPP_MAX_SEQ` | yue2.cpp's context, in tokens: 24576 unless set, 12288 for Q6 and 8192 for Q5. The song's score, words and style share it with the music, so a smaller one holds a shorter song |
| `YUE2CPP_VAE_CORE` | The audio decoder's tile, in frames: 512 unless set, 256 for Q5 |
| `YUE2CPP_CUDA_ARCH` | Only when they are built here: which generation of NVIDIA card yue2.cpp and the picture server are built for. `YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp` sets it to this PC's card (`89` for an RTX 40, `86` for an RTX 30), which builds far faster than for every card. A newer card still runs that build, after a slower first start; take the line out (or set it) and build again to have it at full speed |
| `GEMMA_MODEL` | The Gemma model, `gemma4:e4b-it-qat` unless set |

FLUX.2 klein 9B and FLUX 3 klein are never downloaded for you (their weights are under Black Forest Labs'
licences): the guide's [take pictures section](../app/static/guide.md#two-ways-to-draw-flux2-klein-on-this-pc-or-an-external-llm)
gives step-by-step instructions for every platform, including which GGUF files yue2.cpp needs for each.

## On Windows, with the installer

The installer's Setup page asks which engine to install, beside the model size and the optional
parts. Lyric drafts and take pictures are offered for either engine. The model size follows the engine, and
each engine keeps its own choice:

- **ComfyUI:** **Full quality** (BF16), **Low memory** (INT8), or **Low-VRAM mode**: INT8 with ComfyUI's
  `--lowvram`, the models unloaded when idle and stems separated on the CPU, for 6-8 GB cards.
- **yue2.cpp:** **Full quality** (BF16, 7.2 GB, 12 GB cards and up), **Standard** (Q8, 3.8 GB, ticked to begin
  with), **Compact** (Q6, 2.9 GB, 6 GB cards) or **Low-VRAM** (Q5, 2.6 GB, 4-6 GB cards).

Compact and Low-VRAM run yue2.cpp with a smaller context (12288 and 8192 tokens, and Low-VRAM with smaller VAE
tiles). The song's score, words and style share that context with the music: Compact holds most songs of four to
five minutes, Low-VRAM two to three. A song too long for its size says so when it is planned, how much will fit,
and the render stops there. Standard and Full quality hold far more.

**Runs on 4 GB cards.** With the yue2.cpp engine and its Low-VRAM size (Q5), Yeufonic makes songs, covers and instrumentals on a 4 GB RTX 30-series card or newer: songs of up to about two to three minutes, no LoRA training, and lyric drafts and pictures from an external LLM. We tested it on a larger card held to under 3 GB free; expect a 4 GB card itself to be slower.

A size already downloaded is kept, so changing back costs nothing; a file of your own named as `yue2cpp_model`
in settings.ini stays unless a size is chosen. Each preset changes only its own switches in settings.ini
(`--max-seq` and `--vae-core` in `cpp_engine_args`, `--lowvram` in `engine_args`), and choosing another size takes
them back out.

On a Mac, `setup.sh --engine yue2cpp` takes Q8 too, and `--cpp-model q6`, `q5` or `bf16` another size.

To switch, quit Yeufonic (right-click its icon by the clock and choose **Quit**), run the installer
again and choose the other engine. Your library, settings and LoRAs are kept.

## On Linux, without Docker

Download `yeufonic-<version>-linux-x86_64.run` from the [latest release](https://github.com/yeufonic/yeufonic/releases/latest)
and run it (or run `yeufonic setup` in an existing install). It asks which engine to use: ComfyUI or yue2.cpp,
along with model size and optional parts (style LoRAs, Gemma, FLUX.2 klein 4B or FIBO 2.0). To switch engines
later, stop Yeufonic and run `yeufonic setup` (or `yeufonic setup --engine yue2cpp` / `--engine comfyui`).
Your library, settings and LoRAs are kept. See [linux/README.md](../linux/README.md) for the full list of
flags and commands.
