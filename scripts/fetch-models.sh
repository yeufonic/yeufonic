#!/bin/sh
# Fetch the models into ./models, about 19 GB:
#
#   checkpoints/yue2_3b_bf16.safetensors                 YuE2, plans and renders       7.8 GB
#   audio_encoders/sheetsage2_bf16.safetensors           SheetSage2, transcription      1.4 GB
#   text_encoders/gemma4_e4b_it_int8_convrot.safetensors Gemma 4 E4B, lyric drafts      8.1 GB
#   loras/ar_lora_inst_v3abc_comfyui.safetensors         instrumental LoRA              0.2 GB
#   loras/nar_lora_joint_v9_comfyui.safetensors          Realaudio decoder LoRA         0.1 GB
#   audio_encoders/tokenizer_head_joint_v9.safetensors   Realaudio tokenizer head       0.2 GB
#   whisper/large-v3-turbo/                              Whisper, the engine hears lyrics 1.6 GB
#   data/models/soundfonts/sf2/github_Jnsgm2.sf2         Jnsgm2 SoundFont                33 MB
#   data/models/soundfonts/sf2/Arachno_SoundFont...sf2   Arachno SoundFont 1.0          149 MB
#   data/models/beat_this/final0.ckpt                    Beat This! click track (MIT)    78 MB
#   models/align/hub/checkpoints/model.pt                MMS-FA forced lyric aligner     1.2 GB
#   models/roformer/                                     with --roformer (BS + Karaoke)  1.5 GB
#
#   sh scripts/fetch-models.sh           the full-quality YuE2 model (recommended)
#   sh scripts/fetch-models.sh --int8    the low-memory YuE2 model instead, 4.0 GB, for GPUs
#                                        with little memory (checkpoints/yue2_3b_int8_convrot.safetensors)
#   sh scripts/fetch-models.sh --pictures   also FLUX.2 klein 4B, 8.3 GB, which draws each take's
#                                        picture on this PC (diffusion_models/, text_encoders/, vae/).
#                                        Without it a picture is drawn by the external LLM's image
#                                        model, if one is set up in Settings, or not at all.
#   sh scripts/fetch-models.sh --fibo    also FIBO 2.0 (CC BY-NC 4.0, non-commercial use only), 15.6 GB,
#                                        with its turbo LoRA, Qwen3-VL text encoder and FLUX.2 VAE
#                                        (ComfyUI engine only; needs a 16 GB card). Choose FIBO 2.0 under
#                                        Take pictures: model in Settings once restarted.
#   sh scripts/fetch-models.sh --videos  also LTX-2.5 by Lightricks, 39.7 GB, which films music videos on this PC
#                                        (ComfyUI engine and an NVIDIA card; LTX-2.x Community License). FLUX.2
#                                        klein 4B (8.3 GB), which draws a video's singer and scenes, comes with
#                                        it: --no-pictures leaves it out, for an external image model instead.
#   sh scripts/fetch-models.sh --cpp     the yue2.cpp engine's models instead, about 5.4 GB, for GPUs with less
#                                        memory (models/yue2cpp/): YuE2 at Q8 (near lossless), its VAE, SheetSage2
#                                        and its audio encoder, with the two LoRAs above.  It records
#                                        COMPOSE_FILE=compose.yml:compose.cpp.yml in .env (with compose.override.yml
#                                        when there is one), so docker compose runs that engine (see
#                                        compose.cpp.yml).  Training needs ComfyUI; Gemma and pictures drawn on this
#                                        PC are the two add-ons below.  YUE2CPP_MODEL picks
#                                        another size: YuE2-3B-BF16.gguf (7.2 GB), -Q6_K (2.9 GB), -Q5_K_M (2.6 GB).
#                                        Its programs are ready-made images, downloaded by docker compose up;
#                                        YUE2CPP_BUILD=1 builds them here instead (compose.cpp-build.yml).
#   sh scripts/fetch-models.sh --cpp --gemma   also Gemma 4 E4B for that engine, 6.1 GB, to draft lyrics and
#                                        describe pictures on this PC (models/ollama/, through Docker, and
#                                        COMPOSE_PROFILES=gemma in .env).  Without it an external LLM does both.
#   sh scripts/fetch-models.sh --cpp --pictures   FLUX.2 klein 4B for that engine, 6.9 GB: the model and VAE
#                                        --pictures fetches for ComfyUI, with Qwen 3 4B as GGUF (Q4_K_M), which
#                                        its picture server reads (COMPOSE_PROFILES=pictures in .env).
#   sh scripts/fetch-models.sh --cpp --flux3      FLUX 3 klein (GGUF Q8_0 + Qwen3-VL-4B Q4_K_M + FLUX.2 VAE,
#                                        about 9.0 GB, ungated; FLUX Kommunity License) for yue2.cpp's picture
#                                        server (COMPOSE_PROFILES=pictures in .env). Choose FLUX 3 klein under
#                                        Take pictures: model in Settings once restarted.
#   sh scripts/fetch-models.sh --cpp-model q5|q6|q8|bf16   pick yue2.cpp's YuE2 size: q5 (2.6 GB, 4 GB cards,
#                                        context 8192 & VAE tile 256), q6 (2.9 GB, 6 GB cards, context
#                                        12288), q8 (3.8 GB, default) or bf16 (7.2 GB). Implies --cpp.
#   sh scripts/fetch-models.sh --low-vram   preset for smaller GPUs: with --cpp (or on yue2.cpp) picks q5 + capped
#                                        context/VAE (4-6 GB); with ComfyUI picks --int8 and adds --lowvram to
#                                        COMFY_ARGS, with UNLOAD_WHEN_IDLE=1 and STEMS_ON_GPU=0 in .env (6-8 GB).
#   sh scripts/fetch-models.sh --no-low-vram   takes the ComfyUI preset back out of .env (other COMFY_ARGS kept).
#   sh scripts/fetch-models.sh --comfyui   back to the ComfyUI engine from yue2.cpp: its models (any still here are
#                                        kept), and yue2.cpp taken out of .env.
#   Switching either way stops and removes the engine left behind; docker compose up -d --build then starts
#   the other.  Without --cpp or --comfyui the engine stays as it is.  The models of the one left are kept.
#   sh scripts/fetch-models.sh --loras      also 41 style LoRAs by their authors (CC BY-NC 4.0), 4.2 GB, with a
#                                        description each, into models/loras/. One already there is kept as
#                                        it is. The README of pshields/yue2-style-loras credits them.
#   sh scripts/fetch-models.sh --voice      also what recorded voices need, 1.1 GB, into models/voice/: RVC's content
#                                        encoder, pitch tracker and 48 kHz base weights (MIT) and a BS-Roformer
#                                        separator. Then COMPOSE_PROFILES=voice in .env starts the voice service.
#   sh scripts/fetch-models.sh --demos      also the Starter Pack (curated demo takes in a "Starter Pack" space,
#                                        with their artwork, mastering settings, cover recording, voice, and LoRAs
#                                        when not already present), downloaded from media.yeufonic.com (override
#                                        with STARTER_PACK_URL). Imported immediately if Yeufonic is running, or
#                                        on next start.
#   sh scripts/fetch-models.sh --demos --reinstall   the Starter Pack again, to bring back demo takes deleted
#                                        or in Trash. Those still in a space, edited or not, are kept as they are.
#   sh scripts/fetch-models.sh --no-click-track  skip downloading the Beat This! click track model (78 MB, fetched
#                                        by default if not already present; --click-track enables it explicitly).
#   sh scripts/fetch-models.sh --no-lyric-sync   skip downloading the MMS-FA forced lyric alignment model (1.2 GB,
#                                        fetched by default if not already present; --lyric-sync enables it explicitly).
#   sh scripts/fetch-models.sh --roformer  also fetch BS-RoFormer and Mel-Band Karaoke stem models (1.5 GB, optional).
#
# One size or the other: with both in models/checkpoints the app uses the full-quality one.
# A file that is already there is kept, and an interrupted download resumes.
# It also creates data/ and engine-state/output/, which the app needs to own, and
# records your user and group ids in .env for compose.yml to run the app as.
set -eu

MODEL=bf16
ENGINE=
CPP_MODEL_CHOICE=
LOW_VRAM=no
GEMMA=no
PICTURES=no
FLUX3=no
FIBO=no
VIDEOS=no
LORAS=no
VOICE=no
VOICE_REFINEGAN=no
DEMOS=no
REINSTALL=no
CLICK_TRACK=yes
LYRIC_SYNC=yes
ROFORMER=no
while [ $# -gt 0 ]; do
  case "$1" in
    --int8) MODEL=int8 ;;
    --cpp) ENGINE=cpp ;;
    --cpp-model)
      [ $# -ge 2 ] || { echo "error: --cpp-model requires q5, q6, q8 or bf16" >&2; exit 1; }
      CPP_MODEL_CHOICE="$2"; ENGINE=cpp; shift ;;
    --cpp-model=*) CPP_MODEL_CHOICE="${1#*=}"; ENGINE=cpp ;;
    --low-vram|--lowvram) LOW_VRAM=yes ;;
    --no-low-vram) LOW_VRAM=off ;;
    --comfyui) ENGINE=comfyui ;;
    --gemma) GEMMA=yes ;;
    --pictures) PICTURES=yes ;;
    --no-pictures) PICTURES=off ;;
    --flux3|--flux3-klein) FLUX3=yes ;;
    --fibo|--fibo2) FIBO=yes ;;
    --videos) VIDEOS=yes ;;
    --no-videos) VIDEOS=no ;;
    --loras) LORAS=yes ;;
    --voice) VOICE=yes ;;
    --no-voice) VOICE=no ;;
    --voice-refinegan) VOICE_REFINEGAN=yes ;;
    --no-voice-refinegan) VOICE_REFINEGAN=no ;;
    --demos) DEMOS=yes ;;
    --reinstall) REINSTALL=yes ;;
    --click-track) CLICK_TRACK=yes ;;
    --no-click-track) CLICK_TRACK=no ;;
    --lyric-sync) LYRIC_SYNC=yes ;;
    --no-lyric-sync) LYRIC_SYNC=no ;;
    --roformer) ROFORMER=yes ;;
    --no-roformer) ROFORMER=no ;;
    -h|--help) sed -n '2,/^set -eu/p' "$0" | sed '$d'; exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 1 ;;
  esac
  shift
done

if [ "$REINSTALL" = yes ] && [ "$DEMOS" != yes ]; then
  echo "error: --reinstall goes with --demos (it installs the Starter Pack again)" >&2; exit 1
fi

ROOT=$(cd "$(dirname "$0")/.." && pwd)

# A setting in .env: read, set (added, or the line replaced) and removed.
env_get() { sed -n "s|^$1=||p" "$ROOT/.env" 2>/dev/null | head -1; }
env_set() {
  touch "$ROOT/.env"
  if [ -s "$ROOT/.env" ] && [ -n "$(tail -c 1 "$ROOT/.env")" ]; then echo >> "$ROOT/.env"; fi
  if grep -qs "^$1=" "$ROOT/.env"; then
    sed -i "s|^$1=.*|$1=$2|" "$ROOT/.env"
  else
    echo "$1=$2" >> "$ROOT/.env"
  fi
}
env_unset() { [ -f "$ROOT/.env" ] && sed -i "/^$1=/d" "$ROOT/.env" || true; }
# COMFY_ARGS less the low-VRAM preset's own switches: --lowvram, and "--reserve-vram 1.0", which an earlier preset
# wrote (it starved a long render on 16 GB).  Anything else there was put by the person.
comfy_args_kept() {
  env_get COMFY_ARGS | sed -e 's/\(^\|[[:space:]]\)--reserve-vram[[:space:]]\{1,\}1\.0\([[:space:]]\|$\)/\1\2/' \
    -e 's/\(^\|[[:space:]]\)--lowvram\([[:space:]]\|$\)/\1\2/g' -e 's/[[:space:]]\{1,\}/ /g' -e 's/^ //' -e 's/ $//'
}
# The engine this checkout runs now, from .env: the one kept unless --cpp or --comfyui asks for the other.
CURRENT=comfyui
if grep -qs '^COMPOSE_FILE=.*compose\.cpp\.yml' "$ROOT/.env"; then CURRENT=cpp; fi
ENGINE="${ENGINE:-$CURRENT}"
if [ "$ENGINE" != "$CURRENT" ]; then echo "switching the engine from $CURRENT to $ENGINE"; fi
if [ "$FIBO" = yes ] && [ "$ENGINE" = cpp ]; then
  echo "error: FIBO 2.0 only runs on the ComfyUI engine (use --pictures or --flux3 for yue2.cpp)" >&2
  exit 1
fi
if [ "$VIDEOS" = yes ] && [ "$ENGINE" = cpp ]; then
  echo "error: music videos only run on the ComfyUI engine (add --comfyui to switch back to it, or leave out --videos)" >&2
  exit 1
fi
# What draws a video's singer and scenes comes with it, unless --no-pictures.
if [ "$VIDEOS" = yes ] && [ "$PICTURES" = no ]; then PICTURES=yes; fi
if [ "$FLUX3" = yes ] && [ "$ENGINE" != cpp ]; then
  echo "error: --flux3 fetches the ungated GGUF files for yue2.cpp (pass --cpp --flux3); ComfyUI's FLUX 3 weights are gated on Hugging Face (see the guide)" >&2
  exit 1
fi
YUE2=https://huggingface.co/Comfy-Org/YuE2/resolve/main
GEMMA_HF=https://huggingface.co/Comfy-Org/gemma-4/resolve/main
INSTRUMENTAL=https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras/resolve/main
REAL_AUDIO=https://huggingface.co/Mothersuperior/yue2-mothersuperior-realaudio-tokenizer-v4/resolve/main
REGULARIZER=https://huggingface.co/Mothersuperior/YuE2-hum-to-song/resolve/main
WHISPER=https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo/resolve/main
# Unchanged copies of third-party assets and Mothersuperior files: tried first, upstream after.
COPIES=https://huggingface.co/pshields/yue2-mothersuperior-copies/resolve/main
ASSET_COPIES=https://huggingface.co/pshields/yeufonic-assets/resolve/main

mkdir -p "$ROOT/models/checkpoints" "$ROOT/models/audio_encoders" "$ROOT/models/text_encoders" "$ROOT/models/loras" "$ROOT/models/fs_audio"
# The engine writes under these when it fetches a model for itself, and as root: a folder it makes first is root's, and
# this script, run as you, cannot write in it.  Made here first, as you, they are yours; where they are already root's
# the failure is ignored, and the Whisper step below says what to do.
mkdir -p "$ROOT/models/whisper" "$ROOT/models/demucs" "$ROOT/models/align/hub/checkpoints" "$ROOT/models/roformer" 2>/dev/null || true
# The voice service's folders, made here even without --voice: that service runs as you, and a folder Docker made
# for its mount would be root's.
mkdir -p "$ROOT/models/voice/assets" "$ROOT/models/voice/logs" 2>/dev/null || true
# The folders compose.yml mounts into the app.  Created here, as you, because a
# folder Docker creates for a mount belongs to root, and the app cannot write to it.
mkdir -p "$ROOT/data" "$ROOT/data/models/soundfonts/sf2" "$ROOT/data/models/beat_this" "$ROOT/engine-state/output" "$ROOT/engine-state/input" \
  2>/dev/null || true
# Before 0.0.53 this script did not make engine-state/input, and compose.yml mounted data/models/whisper on its own,
# so on a new install Docker made both, as root: the app could not stage a training set in the one or fetch Whisper
# into the other.
for d in data data/models/whisper engine-state/input engine-state/output models/loras; do
  if [ -d "$ROOT/$d" ] && [ ! -w "$ROOT/$d" ]; then
    echo "note  $d is root's, so the app cannot write in it. To make it yours: sudo chown -R $(id -u):$(id -g) $d" >&2
  fi
done
# The app runs as APP_UID:APP_GID, 1000:1000 unless set, and what it writes belongs
# to those ids. Compose reads .env beside compose.yml, so record whoever is setting
# this up, once. Linux only: Docker Desktop maps ownership itself, and root is
# not someone the app should run as.
if [ "$(uname -s)" = Linux ] && [ "$(id -u)" != 0 ] && ! grep -qs '^APP_UID=' "$ROOT/.env"; then
  if [ -s "$ROOT/.env" ] && [ -n "$(tail -c 1 "$ROOT/.env")" ]; then echo >> "$ROOT/.env"; fi
  printf 'APP_UID=%s\nAPP_GID=%s\n' "$(id -u)" "$(id -g)" >> "$ROOT/.env"
  echo "wrote APP_UID=$(id -u) and APP_GID=$(id -g) to .env"
fi

# fetch URL DEST [FALLBACK_URL]: a FALLBACK is tried when URL cannot be had, starting the file afresh.
fetch() {
  url="$1"; dest="$2"; fallback="${3:-}"
  if [ -s "$dest" ]; then
    echo "have  $(basename "$dest")"
    return 0
  fi
  echo "fetch $(basename "$dest")"
  if [ -n "$fallback" ]; then
    if curl -L --fail --retry 3 -C - -o "$dest.part" "$url"; then
      mv "$dest.part" "$dest"
      return 0
    fi
    rm -f "$dest.part"
    echo "      not from $url; trying $fallback"
    url="$fallback"
  fi
  curl -L --fail --retry 5 --retry-all-errors -C - -o "$dest.part" "$url"
  mv "$dest.part" "$dest"
}

# fetch_checked URL DEST SHA256: a file already here is left alone; a new one that does not match is removed.
fetch_checked() {
  if [ -s "$2" ]; then echo "have  $(basename "$2")"; return 0; fi
  fetch "$1" "$2"
  echo "      checking $(basename "$2")"
  if [ "$(sha256sum "$2" | cut -d' ' -f1)" != "$3" ]; then
    rm -f "$2"
    echo "error: $(basename "$2") did not match its published checksum; removed, so the next run fetches it again" >&2
    exit 1
  fi
}

# Room for what is still to come of the video model, checked before anything is fetched.
if [ "$VIDEOS" = yes ]; then
  need=0
  while read -r size path; do
    [ -s "$ROOT/models/$path" ] || need=$((need + size / 1000000))
  done <<'FILES'
21504034224 diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors
15372969374 text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors
1472223346 vae/ltx-2.5-video-vae-bf16.safetensors
364866540 vae/ltx-2.5-audio-vae-bf16.safetensors
995778752 latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors
FILES
  free=$(($(df -Pk "$ROOT/models" | awk 'NR==2 {print $4}') * 1024 / 1000000))
  if [ "$free" -lt "$need" ]; then
    echo "error: the video model needs about $(((need + 999) / 1000)) GB more in models/, and $((free / 1000)) GB is free" >&2
    exit 1
  elif [ "$need" -gt 0 ] && [ "$free" -lt $((need + 20000)) ]; then
    echo "note  there is room for the video model, but little left for the videos: about 20 GB free afterwards is best" >&2
  fi
fi

if [ "$ENGINE" = cpp ]; then
  # Resolve --cpp-model / --low-vram into YUE2CPP_MODEL, YUE2CPP_MAX_SEQ and YUE2CPP_VAE_CORE.
  if [ "$LOW_VRAM" = yes ] && [ -z "$CPP_MODEL_CHOICE" ]; then
    CPP_MODEL_CHOICE=q5
  fi
  set_env() {
    key="$1"; val="$2"
    touch "$ROOT/.env"
    if [ -s "$ROOT/.env" ] && [ -n "$(tail -c 1 "$ROOT/.env")" ]; then echo >> "$ROOT/.env"; fi
    if grep -qs "^${key}=" "$ROOT/.env"; then
      sed -i "s|^${key}=.*|${key}=${val}|" "$ROOT/.env"
    else
      echo "${key}=${val}" >> "$ROOT/.env"
    fi
  }
  case "$CPP_MODEL_CHOICE" in
    '') ;;
    q5|q5_k_m)
      YUE2CPP_MODEL=YuE2-3B-Q5_K_M.gguf
      set_env YUE2CPP_MODEL "$YUE2CPP_MODEL"
      set_env YUE2CPP_MAX_SEQ 8192
      set_env YUE2CPP_VAE_CORE 256
      echo "low-VRAM yue2.cpp preset: Q5_K_M (2.6 GB), max-seq=8192, vae-core=256" ;;
    q6|q6_k)
      YUE2CPP_MODEL=YuE2-3B-Q6_K.gguf
      set_env YUE2CPP_MODEL "$YUE2CPP_MODEL"
      set_env YUE2CPP_MAX_SEQ 12288
      set_env YUE2CPP_VAE_CORE 512
      echo "compact yue2.cpp preset: Q6_K (2.9 GB), max-seq=12288" ;;
    q8|q8_0)
      YUE2CPP_MODEL=YuE2-3B-Q8_0.gguf
      set_env YUE2CPP_MODEL "$YUE2CPP_MODEL"
      set_env YUE2CPP_MAX_SEQ 24576
      set_env YUE2CPP_VAE_CORE 512 ;;
    bf16)
      YUE2CPP_MODEL=YuE2-3B-BF16.gguf
      set_env YUE2CPP_MODEL "$YUE2CPP_MODEL"
      set_env YUE2CPP_MAX_SEQ 24576
      set_env YUE2CPP_VAE_CORE 512 ;;
    *)
      echo "error: --cpp-model must be q5, q6, q8 or bf16 (got $CPP_MODEL_CHOICE)" >&2
      exit 1 ;;
  esac
  # The yue2.cpp engine: GGUF files, one folder of their own.  The transcriber finds its audio encoder beside it.
  # Unchanged copies of the author's files, tried first, with the author's own (at the revision tested) as the fallback.
  GGUF_COPIES=https://huggingface.co/pshields/yue2-gguf-copies/resolve/main
  GGUF=https://huggingface.co/Serveurperso/YuE2-GGUF/resolve/e630f2b8f6aedf8254c3186438633c1b5eeaf80a
  mkdir -p "$ROOT/models/yue2cpp"
  for f in "${YUE2CPP_MODEL:-YuE2-3B-Q8_0.gguf}" YuE2-Vae-F32.gguf SheetSage2-Q8_0.gguf MERT-v2-FullSong-Q8_0.gguf; do
    fetch "$GGUF_COPIES/$f" "$ROOT/models/yue2cpp/$f" "$GGUF/$f"
  done
  if ! grep -qs '^COMPOSE_FILE=' "$ROOT/.env"; then
    # Naming the files stops compose reading compose.override.yml by itself, so one that is there is named too.
    files=compose.yml:compose.cpp.yml
    if [ "${YUE2CPP_BUILD:-}" = 1 ]; then files="$files:compose.cpp-build.yml"; fi
    if [ -f "$ROOT/compose.override.yml" ]; then files="$files:compose.override.yml"; fi
    if [ -s "$ROOT/.env" ] && [ -n "$(tail -c 1 "$ROOT/.env")" ]; then echo >> "$ROOT/.env"; fi
    echo "COMPOSE_FILE=$files" >> "$ROOT/.env"
    echo "wrote COMPOSE_FILE=$files to .env: docker compose now runs the yue2.cpp engine"
  fi
  # Built here (YUE2CPP_BUILD=1), yue2.cpp and the picture server are compiled: for every recent NVIDIA card that
  # takes the better part of an hour; for this PC's card alone, a fraction of it.  The bare number ("89", not
  # "89-real") also keeps the portable form of the code, so a newer card still runs it after a slow first start;
  # rebuild for it (take the line out of .env, or set it) to have it at full speed.  The ready-made images, the
  # default, are built for every one already.
  if [ "${YUE2CPP_BUILD:-}" = 1 ] && ! grep -qs '^YUE2CPP_CUDA_ARCH=' "$ROOT/.env" && command -v nvidia-smi >/dev/null 2>&1; then
    cap=$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>/dev/null | head -1 | tr -d ' .\r')
    case "$cap" in
      [1-9][0-9]|[1-9][0-9][0-9])
        echo "YUE2CPP_CUDA_ARCH=$cap" >> "$ROOT/.env"
        echo "wrote YUE2CPP_CUDA_ARCH=$cap to .env: the engine is built for this PC's graphics card, which is much quicker" ;;
    esac
  fi
  if [ -n "${YUE2CPP_MODEL:-}" ] && ! grep -qs '^YUE2CPP_MODEL=' "$ROOT/.env"; then
    echo "YUE2CPP_MODEL=$YUE2CPP_MODEL" >> "$ROOT/.env"
  fi
  # The profiles of the services beside it, added to any already chosen.
  add_profile() {
    if grep -qs '^COMPOSE_PROFILES=' "$ROOT/.env"; then
      if ! grep -qs "^COMPOSE_PROFILES=.*\b$1\b" "$ROOT/.env"; then
        sed -i "s/^COMPOSE_PROFILES=\(.*\)/COMPOSE_PROFILES=\1,$1/" "$ROOT/.env"
        echo "added $1 to COMPOSE_PROFILES in .env"
      fi
    else
      echo "COMPOSE_PROFILES=$1" >> "$ROOT/.env"
      echo "wrote COMPOSE_PROFILES=$1 to .env"
    fi
  }
  # Gemma beside it, in Ollama: fetched by Ollama itself, in a container that is gone again afterwards.
  if [ "$GEMMA" = yes ]; then
    GEMMA_MODEL="${GEMMA_MODEL:-gemma4:e4b-it-qat}"
    OLLAMA_IMAGE="$(sed -n 's/^ *image: *\(ollama\/ollama:[^ ]*\).*/\1/p' "$ROOT/compose.cpp.yml" | head -1)"
    mkdir -p "$ROOT/models/ollama"
    echo "fetch Gemma ($GEMMA_MODEL) with $OLLAMA_IMAGE"
    docker rm -f yeufonic-gemma-fetch >/dev/null 2>&1 || true
    docker run -d --name yeufonic-gemma-fetch --label com.docker.compose.project=yeufonic-fetch \
      -v "$ROOT/models/ollama:/root/.ollama" "$OLLAMA_IMAGE" >/dev/null
    sleep 3
    if ! docker exec yeufonic-gemma-fetch ollama pull "$GEMMA_MODEL"; then
      docker rm -f yeufonic-gemma-fetch >/dev/null 2>&1 || true
      echo "error: Gemma could not be fetched; run this again to resume" >&2
      exit 1
    fi
    docker rm -f yeufonic-gemma-fetch >/dev/null 2>&1 || true
    add_profile gemma
    if [ "$GEMMA_MODEL" != gemma4:e4b-it-qat ] && ! grep -qs '^GEMMA_MODEL=' "$ROOT/.env"; then
      echo "GEMMA_MODEL=$GEMMA_MODEL" >> "$ROOT/.env"
    fi
  fi
elif [ "$MODEL" = int8 ] || [ "$LOW_VRAM" = yes ]; then
  fetch "$YUE2/checkpoints/yue2_3b_int8_convrot.safetensors" \
        "$ROOT/models/checkpoints/yue2_3b_int8_convrot.safetensors"
  if [ "$LOW_VRAM" = yes ]; then
    kept=$(comfy_args_kept)
    env_set YUE2_CHECKPOINT int8
    env_set COMFY_ARGS "${kept:+$kept }--lowvram"
    env_set UNLOAD_WHEN_IDLE 1
    env_set STEMS_ON_GPU 0
    echo "low-VRAM ComfyUI preset: INT8, COMFY_ARGS='${kept:+$kept }--lowvram', UNLOAD_WHEN_IDLE=1, STEMS_ON_GPU=0"
  elif [ -s "$ROOT/models/checkpoints/yue2_3b_bf16.safetensors" ]; then
    echo "note: yue2_3b_bf16.safetensors is also here, and the app uses it. To use the low-memory model,"
    echo "      remove that file (or set YUE2_CHECKPOINT=int8 for the app)."
  fi
else
  fetch "$YUE2/checkpoints/yue2_3b_bf16.safetensors" \
        "$ROOT/models/checkpoints/yue2_3b_bf16.safetensors"
fi
# The ComfyUI preset taken back out: only its own settings, as it left them.
if [ "$LOW_VRAM" = off ]; then
  kept=$(comfy_args_kept)
  if [ -n "$kept" ]; then env_set COMFY_ARGS "$kept"; else env_unset COMFY_ARGS; fi
  if [ "$(env_get UNLOAD_WHEN_IDLE)" = 1 ]; then env_unset UNLOAD_WHEN_IDLE; fi
  if [ "$(env_get STEMS_ON_GPU)" = 0 ]; then env_unset STEMS_ON_GPU; fi
  echo "low-VRAM ComfyUI preset taken out of .env${kept:+ (COMFY_ARGS kept: $kept)}"
fi

# ComfyUI's transcriber and Gemma: the yue2.cpp engine has its own transcriber and no Gemma.
if [ "$ENGINE" = comfyui ]; then
  fetch "$YUE2/audio_encoders/sheetsage2_bf16.safetensors" \
        "$ROOT/models/audio_encoders/sheetsage2_bf16.safetensors"

  fetch "$GEMMA_HF/text_encoders/gemma4_e4b_it_int8_convrot.safetensors" \
        "$ROOT/models/text_encoders/gemma4_e4b_it_int8_convrot.safetensors"
fi

fetch "$COPIES/ar_lora_inst_v3abc_comfyui.safetensors" \
      "$ROOT/models/loras/ar_lora_inst_v3abc_comfyui.safetensors" \
      "$INSTRUMENTAL/ar_lora_inst_v3abc_comfyui.safetensors"

fetch "$COPIES/nar_lora_joint_v9_comfyui.safetensors" \
      "$ROOT/models/loras/nar_lora_joint_v9_comfyui.safetensors" \
      "$REAL_AUDIO/nar_lora_joint_v9_comfyui.safetensors"

# The tokenizer head and the trainer's regularizer: ComfyUI's training only.
if [ "$ENGINE" = comfyui ]; then
  fetch "$COPIES/tokenizer_head_joint_v9.safetensors" \
        "$ROOT/models/audio_encoders/tokenizer_head_joint_v9.safetensors" \
        "$REAL_AUDIO/tokenizer_head_joint_v9.safetensors"

  fetch "$COPIES/minted_regularizer_pack_v2.pt" \
        "$ROOT/models/fs_audio/minted_regularizer_pack_v2.pt" \
        "$REGULARIZER/minted_regularizer_pack_v2.pt"
fi

# FLUX.2 klein 4B for take pictures drawn here, with its text encoder and VAE (all Apache 2.0): only when asked for.
if [ "$PICTURES" = yes ] && [ "$ENGINE" = cpp ]; then
  # The same model and VAE as ComfyUI's, and Qwen 3 4B as GGUF: the picture server cannot read ComfyUI's encoder.
  mkdir -p "$ROOT/models/diffusion_models" "$ROOT/models/vae" "$ROOT/models/text_encoders"
  KLEIN=https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files
  fetch "https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8/resolve/main/flux-2-klein-4b-fp8.safetensors" \
        "$ROOT/models/diffusion_models/flux-2-klein-4b-fp8.safetensors"
  fetch "$KLEIN/vae/flux2-vae.safetensors" "$ROOT/models/vae/flux2-vae.safetensors"
  fetch "https://huggingface.co/unsloth/Qwen3-4B-GGUF/resolve/22c9fc8a8c7700b76a1789366280a6a5a1ad1120/Qwen3-4B-Q4_K_M.gguf" \
        "$ROOT/models/text_encoders/Qwen3-4B-Q4_K_M.gguf"
  add_profile pictures
elif [ "$PICTURES" = yes ]; then
  mkdir -p "$ROOT/models/diffusion_models" "$ROOT/models/vae"
  KLEIN=https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files
  fetch "https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8/resolve/main/flux-2-klein-4b-fp8.safetensors" \
        "$ROOT/models/diffusion_models/flux-2-klein-4b-fp8.safetensors"
  fetch "$KLEIN/text_encoders/qwen_3_4b_fp4_flux2.safetensors" \
        "$ROOT/models/text_encoders/qwen_3_4b_fp4_flux2.safetensors"
  fetch "$KLEIN/vae/flux2-vae.safetensors" "$ROOT/models/vae/flux2-vae.safetensors"
fi

# FLUX 3 klein GGUFs for yue2.cpp's picture server (ungated; weights under FLUX Kommunity License): only when asked for.
if [ "$FLUX3" = yes ] && [ "$ENGINE" = cpp ]; then
  mkdir -p "$ROOT/models/diffusion_models" "$ROOT/models/text_encoders" "$ROOT/models/vae"
  KLEIN=https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files
  fetch "https://huggingface.co/leejet/flux-3-image-klein-GGUF/resolve/main/flux3-image-klein-Q8_0.gguf" \
        "$ROOT/models/diffusion_models/flux3-image-klein-Q8_0.gguf"
  fetch "https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF/resolve/main/Qwen3VL-4B-Instruct-Q4_K_M.gguf" \
        "$ROOT/models/text_encoders/Qwen3VL-4B-Instruct-Q4_K_M.gguf"
  fetch "$KLEIN/vae/flux2-vae.safetensors" "$ROOT/models/vae/flux2-vae.safetensors"
  add_profile pictures
  echo "note  FLUX 3 klein weights are under Black Forest Labs' FLUX Kommunity License."
  echo "      After starting Yeufonic, set Settings -> Take pictures: model to FLUX 3 klein."
fi

# FIBO 2.0 for take pictures drawn here (ComfyUI only, CC BY-NC 4.0 non-commercial use only): only when asked for.
if [ "$FIBO" = yes ]; then
  mkdir -p "$ROOT/models/diffusion_models" "$ROOT/models/loras" "$ROOT/models/text_encoders" "$ROOT/models/vae"
  FIBO_HF=https://huggingface.co/Comfy-Org/Fibo-2.0/resolve/main
  KLEIN=https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files
  fetch "$FIBO_HF/diffusion_models/fibo2_dev_int8_convrot.safetensors" \
        "$ROOT/models/diffusion_models/fibo2_dev_int8_convrot.safetensors"
  fetch "$FIBO_HF/loras/fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors" \
        "$ROOT/models/loras/fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors"
  fetch "$FIBO_HF/text_encoders/qwen3vl_4b_int8_convrot.safetensors" \
        "$ROOT/models/text_encoders/qwen3vl_4b_int8_convrot.safetensors"
  fetch "$KLEIN/vae/flux2-vae.safetensors" "$ROOT/models/vae/flux2-vae.safetensors"
fi

# Music videos (ComfyUI only): LTX-2.5 by Lightricks, under its LTX-2.x Community License: only when asked for.  Unchanged
# copies, beside the licence and its use policy: Lightricks' own repository asks for a Hugging Face sign-in.
if [ "$VIDEOS" = yes ]; then
  VIDEO_COPIES=https://huggingface.co/pshields/yeufonic-video-models/resolve/main
  mkdir -p "$ROOT/models/diffusion_models" "$ROOT/models/text_encoders" "$ROOT/models/vae" "$ROOT/models/latent_upscale_models"
  fetch_checked "$VIDEO_COPIES/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors" \
        "$ROOT/models/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors" \
        c4279eeff115cbeaca494bd2183e7d768c38fe85a184dc6afbb7159157c44334
  fetch_checked "$VIDEO_COPIES/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors" \
        "$ROOT/models/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors" \
        6ce688a0aa98a5fa36a9f1e6c3f42152a498cc2b53ee8c15674c64244f91487f
  fetch_checked "$VIDEO_COPIES/vae/ltx-2.5-video-vae-bf16.safetensors" \
        "$ROOT/models/vae/ltx-2.5-video-vae-bf16.safetensors" \
        847e14ca7f3355debca0cea4eaa24ac0fbcdf0061da054ac89ca638a869ddba3
  fetch_checked "$VIDEO_COPIES/vae/ltx-2.5-audio-vae-bf16.safetensors" \
        "$ROOT/models/vae/ltx-2.5-audio-vae-bf16.safetensors" \
        c52733d37f6a7fb7949c3dc0fb468c6cb2169e4d836983a73babb9f0d54837a5
  fetch_checked "$VIDEO_COPIES/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors" \
        "$ROOT/models/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors" \
        eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8
  echo "note  LTX-2.5 is under Lightricks' LTX-2.x Community License: https://huggingface.co/pshields/yeufonic-video-models"
fi

# Style LoRAs by their authors, gathered unchanged in one Hugging Face repository: only when asked for.  A file already
# here is left alone (it may be your own copy, or a description you have written over); a new one is checked against
# its SHA-256 and removed if it does not match.
if [ "$VOICE" = yes ]; then
  APPLIO_HF=https://huggingface.co/IAHispano/Applio/resolve/main/Resources
  PYMSS_HF=https://huggingface.co/baicai1145/pymss/resolve/main/vocal/vocal_extraction
  VC=https://huggingface.co/pshields/yeufonic-voice-models/resolve/main
  V="$ROOT/models/voice"
  mkdir -p "$V/assets/embedders/contentvec" "$V/assets/predictors" "$V/assets/pretraineds/hifi-gan" \
    "$V/assets/weights" "$V/assets/indices" "$V/assets/pymss/vocal/vocal_extraction" "$V/logs"
  migrate_legacy() {
    old="$1"; new="$2"
    if [ ! -s "$new" ] && [ -s "$old" ]; then
      ln "$old" "$new" 2>/dev/null || cp "$old" "$new"
      echo "have  $(basename "$new") (migrated from legacy RVC)"
    fi
  }
  migrate_legacy "$V/assets/rmvpe/rmvpe.pt" "$V/assets/predictors/rmvpe.pt"
  migrate_legacy "$V/assets/pretrained_v2/f0G48k.pth" "$V/assets/pretraineds/hifi-gan/f0G48k.pth"
  migrate_legacy "$V/assets/pretrained_v2/f0D48k.pth" "$V/assets/pretraineds/hifi-gan/f0D48k.pth"
  fetch "$VC/embedders/contentvec/config.json" "$V/assets/embedders/contentvec/config.json" "$APPLIO_HF/embedders/contentvec/config.json"
  fetch "$VC/embedders/contentvec/pytorch_model.bin" "$V/assets/embedders/contentvec/pytorch_model.bin" "$APPLIO_HF/embedders/contentvec/pytorch_model.bin"
  fetch "$VC/predictors/fcpe.pt" "$V/assets/predictors/fcpe.pt" "$APPLIO_HF/predictors/fcpe.pt"
  fetch "$VC/predictors/rmvpe.pt" "$V/assets/predictors/rmvpe.pt" "$APPLIO_HF/predictors/rmvpe.pt"
  fetch "$VC/pretrained_v2/f0G48k.pth" "$V/assets/pretraineds/hifi-gan/f0G48k.pth" "$APPLIO_HF/pretrained_v2/f0G48k.pth"
  fetch "$VC/pretrained_v2/f0D48k.pth" "$V/assets/pretraineds/hifi-gan/f0D48k.pth" "$APPLIO_HF/pretrained_v2/f0D48k.pth"
  fetch "$VC/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.ckpt" \
        "$V/assets/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.ckpt" \
        "$PYMSS_HF/model_bs_roformer_ep_317_sdr_12.9755.ckpt"
  fetch "$VC/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.yaml" \
        "$V/assets/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.yaml" \
        "$PYMSS_HF/model_bs_roformer_ep_317_sdr_12.9755.yaml"
fi

if [ "$VOICE_REFINEGAN" = yes ]; then
  APPLIO_HF=https://huggingface.co/IAHispano/Applio/resolve/main/Resources
  VC=https://huggingface.co/pshields/yeufonic-voice-models/resolve/main
  V="$ROOT/models/voice"
  mkdir -p "$V/assets/embedders/spin-v2" "$V/assets/pretraineds/refinegan"
  fetch "$VC/embedders/spin-v2/config.json" "$V/assets/embedders/spin-v2/config.json" "$APPLIO_HF/embedders/spin-v2/config.json"
  fetch "$VC/embedders/spin-v2/pytorch_model.bin" "$V/assets/embedders/spin-v2/pytorch_model.bin" "$APPLIO_HF/embedders/spin-v2/pytorch_model.bin"
  fetch "$VC/refinegan/f0G32k.pth" "$V/assets/pretraineds/refinegan/f0G32k.pth" "$APPLIO_HF/refinegan/f0G32k.pth"
  fetch "$VC/refinegan/f0D32k.pth" "$V/assets/pretraineds/refinegan/f0D32k.pth" "$APPLIO_HF/refinegan/f0D32k.pth"
fi

if [ "$LORAS" = yes ]; then
  mkdir -p "$ROOT/models/loras"
  STYLE_LORAS=https://huggingface.co/pshields/yue2-style-loras/resolve/main
  while read -r file sha; do
    [ -n "$file" ] || continue
    dest="$ROOT/models/loras/$file"
    if [ -s "$dest" ]; then echo "have  $file"; continue; fi
    fetch "$STYLE_LORAS/$file" "$dest"
    if [ "$(sha256sum "$dest" | cut -d' ' -f1)" != "$sha" ]; then
      rm -f "$dest"
      echo "error: $file did not match its published checksum; removed, so the next run fetches it again" >&2
      exit 1
    fi
  done <<'LIST'
blgr_kargyraa.safetensors 5f5e0274fa0233c7f97fc1408d67184d0dafa621508767d02c2c65f74b7e0642
blgr_kargyraa.txt ef6c73a5739e9100330f004b8563ee523df483a9f912f6f52e5e0666800587e0
blgr_rhodope.safetensors e6c216c5ee55683e1d75bd4f9fa6b92c67dc5960dc52706fa98f3eeab192656d
blgr_rhodope.txt 96bb6d99644b8a5fe30bf9380d054642ca0bfbadfa5c273e1fb0a7a061d13b55
blgr_steppe.safetensors adfd9dabaeb5f9cfd61f98e6dfe1a4f908e79e276fd40587c355d8634497f77d
blgr_steppe.txt 738d050a0a0abbefaa59c5ecbf93e253563a393111a0bf6f79b03399df813b7c
chnsn_cabaret.safetensors 0230ff0ba9f75fcf1586b36a8dcfe67f526703c193d9a63cf1c3f5de9c7f896e
chnsn_cabaret.txt 2da7dbc56629c46814228a26719dcf42155ca32ef9f4350c74272cb46f2d2ace
chnsn_grand_boulevard.safetensors 42527d1f61d26693905316f4392e93a2a404906309a37b884c124e38190ae101
chnsn_grand_boulevard.txt 874064b90d57d0f1c97f5cacc3e294fa4aa1081a5b848c0e978623cb27d9902d
chnsn_montmartre.safetensors bcbf1b5aebe2947b1677f87265f0d422adf868745bec12462e39ed9897c9dc65
chnsn_montmartre.txt c808d526e4423bfd984d284ffd66d2ada3894cfaadd1250c92dd4225e2ddf470
chnsn_rive_gauche.safetensors 8421a25b6650febf8e6b7418b1830dc27d79fab57605962f2c6890be98c42ef6
chnsn_rive_gauche.txt f6a6e6a20dda3bd7daee7e53cbd6dd37b438e40b85095dd7e001d13bcb92ec06
cnzn_coro.safetensors c0708785f63a7f6d582d172120aa64e8085a3f578ac5b722cb36a2c2b1e347ed
cnzn_coro.txt f8180110ba36e12488e521f5695f08edd05eceb1392150905f576e0901074849
cnzn_notte.safetensors 93b87d31bbce1dfb4e83be9d1f55e155b71f3572e640eda5351e7a34f0f32527
cnzn_notte.txt 46ef979461e8505fcf80f3f99fbef1659c29468e50554ff5439e2a435a270ad1
cnzn_sanremo.safetensors 8a0322971cfe484414d01f0765092f2454384a18cfa4167824832346451cade0
cnzn_sanremo.txt fc4c4bb3d82617a2dd3b66ff0f809360a5311144d4ed5caba020aa54c9e1fe25
cnzn_sussurro.safetensors 2ec3fc4eab4413623c600015ba3f5b7ce59f5604668344912cd2eb495b0bbd63
cnzn_sussurro.txt 3f9c829d54356dfcef44fcbb15b8f2ca89cf95c3faa215001d6e13f9f37060d9
cnzn_teatro.safetensors 6faef04d10c20a28b311815421e12676b3abfa5c650bfbd1fff1a0c01d48f31d
cnzn_teatro.txt 15a125c3e2a268e7fcbcd09e95e9cd58fa5747b0bd6be559770557b450b53944
dreampop_sv_dreampop.safetensors 617852d379c66b0407879421a353233d29cda8188cca82973a94c61b512ca03d
dreampop_sv_dreampop.txt 588c63e08b70640b78eb141cb4d6a3f99e42f54f50e49e6465cef4a4ef65a7fe
drksf_midnight.safetensors 924076bc78c0ef29d6705341e82c4d292bf557dcc9743045b4fca9bb77e7f580
drksf_midnight.txt d38ea4d03e69eb3c79d4415fee82b603118d4be86e6b0b24e15a891344c24f59
mltnt_chanter.safetensors 4aaaa42f7c61b4a3226880dd1e6f1a36bd585171d26a45358c3dba3c9d56b20c
mltnt_chanter.txt b7e1f6ede32b6578d5e2cd33fad975aeb85141d0a83e260c698224e6cd3ef1f5
mltnt_frontline.safetensors 9c8960158db6340156cc1b44fbec1ff58d0bfabfc96e933ee5a1d14b0bc26574
mltnt_frontline.txt cb33570cfc0005371ef1888546cc6dc020bde8be6a7960b0f9203d9c7c390903
mltnt_fusion.safetensors e9525b892ce625ac7491a13c21b39b7623ef132884996a87eb341370f459aa7b
mltnt_fusion.txt 4a4886eb5d4e554f5ac9e7f4e73843b8920bcefaead50f95ba46a6e7502df29c
mltnt_roots.safetensors e829f3af1534614bc28f85e821115d48888edf35aead317e9b5cdf179a79f5f3
mltnt_roots.txt 3304dd0f8c160eee5465be5c169780916bd7487824cd6b19c1defd0d0abe69d0
mltnt_soundclash.safetensors fa43a4ddb7af26fb0e7821c1ad3386fc90db84897efd00571e0c7f27cf790537
mltnt_soundclash.txt d5a988ebbe5ee8dceee6f758a178eeb04430cbf11984ff84ede647769d3c04d7
mltnt_steppers.safetensors 63094f0bbf8dd1e1fb2654a94aaba77e7360b0bef08d2254ef4a972ea8dce10e
mltnt_steppers.txt dade8fa79bf12ea685b02b9a3fb5b4a9243a34ba42bd9f622f01d789b77f57b9
qwwl_mehfil.safetensors 28132e4b545b3c57a831179553e509408fa11d6eed96811c50f0d2629ddceb2e
qwwl_mehfil.txt 5d09c0ec81338395b17b8788bd8c6cf597f0307f9b26d3ff8aa7ca0a7c831582
slider-acoustic-folk.safetensors b51c0f8a80d1001e19a2650e3184ed188c3aac97c1e2cd9cb3ec5ed03a6efef0
slider-acoustic-folk.txt 0b9a3f253d774133f0f021e07d1e484354b06993e7211376ae7ecc43fcc9ecec
slider-afrobeats.safetensors 7b0be8a08aa9bb63579d3daf6f23f08f36084282c1e143be7aa2184088a86982
slider-afrobeats.txt 921d7cea8aba2282a771fdfb20e0b5ed3e2284b2c4dc595201794fcd11951878
slider-country.safetensors c41c13e09e0daf764808be8cdbe6970b3bce359c11460584ccb09b4d502aee2a
slider-country.txt cbbe724e264dc8548dec51d1123dc91da7d82a37010518279bb2eeae56e8ef3e
slider-disco-funk.safetensors 89149145bc3f69518a7b9de63672083f994786c9af66822ef11d7b521f82cb27
slider-disco-funk.txt d3e3759eeb72ac67e8a30545bfe5bfde618352d16b240b78202d6a8a41d50ed7
slider-female.safetensors a760f6535b9be6412aec12e8ebd30c45c7886ecb01007dc900c944d57cce4a53
slider-female.txt 6b9c69609cc65d1ffdb14f0761283741f98124ae90daaad4ae5954c701032ab5
slider-hiphop.safetensors 544481919541a7f97fa581911a71fdeace03a55ddd15172a58a60ec60b963cad
slider-hiphop.txt cb5aba62431e1f480d6502ddea6678ae68e3b11f2878f820d8e89cc787c95144
slider-house.safetensors 6149fcde75b7f959c323ebd90f760dc7994183aef1a9345482fddf530c06737a
slider-house.txt 5bf43f69b59d8b8f7eb3da675bec0b2e5a0c6fc8456871e9e9037c42390b7306
slider-indie-rock.safetensors bf97b12ae89317343b1498f0bb066dbf01aa547381d60b6cf9b163db05f1b5d9
slider-indie-rock.txt 25fe649e8b414b09760b2fac5e6e7970f9f733ba838997af8cef3dba688a0a7a
slider-kpop.safetensors eca99b3b12bf94e1a605122a99c42bb3123c0d32bdb93758ee9967d20fc7458c
slider-kpop.txt 9e1a9e8057178c689ea4d869c883eddc62b041c28b96c346eaf380b42c23f9be
slider-lofi.safetensors 14474d0273924c7abe3b3b2caae794ae9052cff9a392985ff9540f0829067db4
slider-lofi.txt 4d37f0cc153b6f2486a36c44a093eca0729feaedcdd452baddab9d4f7b22349b
slider-male.safetensors 125a5e3adad5e1c541ad47bd377f1e7ff4edffc02f7552895dd6eb86dda7b5c1
slider-male.txt 0b65c5e885a29267fd1141b486edc07a47d9c039bdde813d33308c0cc7a10ae5
slider-metal.safetensors 8ae844629dcaf4fd55f13ed123f24ace69fa28951382e7652e169a6c9b7a4d5b
slider-metal.txt 93a52f3f387f20906d1a9dfc9352ad0c09a620aab60251247cd25f46688a7522
slider-pop-punk.safetensors bb8d8e4146f872c74ade1e6982946f84be1538a618a922ff9eb9674539ec34c3
slider-pop-punk.txt dafbe727ea18498a1334fa836a81ffebe47d79ec9c032ae2fe78e937cc1ed7f2
slider-pop.safetensors bc6642b68882fbc0f73df4a0e89a51c1ebe144bc1ded5b877b5dd157ffa48cd2
slider-pop.txt 66699ef7c06098f77d4514d72aed2e12ceae22735d91829ea1984c20442b7604
slider-reggaeton.safetensors 297623d8a2546749bfa7190acc5de7bfdb02135358156558cd7a8506f1a905ff
slider-reggaeton.txt 730d823a662eb143088ada83e838f49851cd4ea0a5282c7467045a784ad574f6
slider-rnb.safetensors faa89944f0d3c9a7e17f62374e29ee76d1d82f5283674060d11a811eaf9f632d
slider-rnb.txt 220d04247170392e2dfe9c2daaa13d5e648034da547ef49e72d36b47951f7b9c
sv_oldschoolhiphop.safetensors ca176909d55998d4f78426439885ff79cc96ba4daaaaea22a9936590d6e72694
sv_oldschoolhiphop.txt 93c332bb5c5cfb6b387cb32335a4e398381804597af888d47e7b620e7ea7086a
yue2_jpop_t4.safetensors 8cdbe15cf1968ff586d734a8ce4f8e7c823f8a8005fe1466c5aa9f442d257d57
yue2_jpop_t4.txt f799ce448332f646850d3dab41c182d5819c39c2840a8f3617464574fab2f173
arabic_instrumental.safetensors 3c239cba7ba2e7068bf289468863b7f76166bbe16c90593d7a8eb0dac34e5e82
arabic_instrumental.txt 34015ad32394f28659f43e7a4a754d0aa6617ca0b35b3cb2af2cdbe49449a18d
arabmaqamrock_v3.safetensors 48a6dc832f20f5d4b217d13023fdcb89a5f6af1d604f199365dd0f7c106e6572
arabmaqamrock_v3.txt facab3fc4b647dc689824e8956deae9e691a065799f3dce6f08ea3870378a183
LIST
fi

# Whisper for the engine, which hears the words of a separated vocal on the GPU.  The engine would fetch it the first
# time it is needed, and a lyric hearing would wait on 1.6 GB; here it is a plain folder the engine uses as it stands.
if [ "$ENGINE" = cpp ]; then
  : # the app hears lyrics on the CPU with this engine, and fetches its own copy the first time
elif mkdir -p "$ROOT/models/whisper/large-v3-turbo" 2>/dev/null && [ -w "$ROOT/models/whisper/large-v3-turbo" ]; then
  for f in config.json preprocessor_config.json tokenizer.json vocabulary.json model.bin; do
    fetch "$ASSET_COPIES/whisper/faster-whisper-large-v3-turbo/$f" "$ROOT/models/whisper/large-v3-turbo/$f" "$WHISPER/$f"
  done
else
  echo "skip  Whisper: models/whisper is not yours to write in. The engine made it, as root, when it fetched the model" >&2
  echo "      itself, so it has Whisper already. To fetch it here instead: sudo chown -R $(id -u):$(id -g) models/whisper" >&2
fi

SF2_DIR="$ROOT/data/models/soundfonts/sf2"
fetch "$ASSET_COPIES/soundfonts/github_Jnsgm2.sf2" \
      "$SF2_DIR/github_Jnsgm2.sf2" \
      "https://raw.githubusercontent.com/wrightflyer/SF2_SoundFonts/master/Jnsgm2.sf2"

fetch "$ASSET_COPIES/soundfonts/Arachno_SoundFont_Version_1.0.sf2" \
      "$SF2_DIR/Arachno_SoundFont_Version_1.0.sf2" \
      "https://archive.org/download/free-soundfonts-sf2-2019-04/Arachno_SoundFont_Version_1.0.sf2"

if [ "$CLICK_TRACK" = yes ]; then
  mkdir -p "$ROOT/data/models/beat_this" 2>/dev/null || true
  fetch "https://huggingface.co/pshields/yeufonic-beat-this/resolve/main/final0.ckpt" \
        "$ROOT/data/models/beat_this/final0.ckpt" \
        "https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt"
fi

if [ "$LYRIC_SYNC" = yes ]; then
  if [ -f "$ROOT/models/align/hub/checkpoints/model.pt" ] || [ -f "$ROOT/data/models/align/hub/checkpoints/model.pt" ]; then
    echo "ok    models/align/hub/checkpoints/model.pt"
  elif mkdir -p "$ROOT/models/align/hub/checkpoints" 2>/dev/null && [ -w "$ROOT/models/align/hub/checkpoints" ]; then
    fetch "https://dl.fbaipublicfiles.com/mms/torchaudio/ctc_alignment_mling_uroman/model.pt" \
          "$ROOT/models/align/hub/checkpoints/model.pt"
  else
    echo "skip  Lyric sync: models/align is not yours to write in. To fetch it here instead: sudo chown -R $(id -u):$(id -g) models/align" >&2
  fi
fi

if [ "$ROFORMER" = yes ]; then
  if mkdir -p "$ROOT/models/roformer" 2>/dev/null && [ -w "$ROOT/models/roformer" ]; then
    if [ -f "$ROOT/models/voice/assets/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.ckpt" ]; then
      echo "ok    BS-RoFormer (already in models/voice)"
    else
      fetch "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.ckpt" \
            "$ROOT/models/roformer/model_bs_roformer_ep_317_sdr_12.9755.ckpt" \
            "https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/model_bs_roformer_ep_317_sdr_12.9755.ckpt"
    fi
    fetch "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/roformer/mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt" \
          "$ROOT/models/roformer/mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt" \
          "https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt"
  else
    echo "skip  RoFormer stems: models/roformer is not yours to write in. To fetch here: sudo chown -R $(id -u):$(id -g) models/roformer" >&2
  fi
fi

if [ "$DEMOS" = yes ]; then
  STARTER_PACK_URL="${STARTER_PACK_URL:-https://media.yeufonic.com/starter-pack}"
  if [ "$REINSTALL" = yes ]; then
    python3 "$ROOT/scripts/_fetch_starter_pack.py" --root "$ROOT" --url "$STARTER_PACK_URL" --reinstall
  else
    python3 "$ROOT/scripts/_fetch_starter_pack.py" --root "$ROOT" --url "$STARTER_PACK_URL"
  fi
fi

# Back to ComfyUI: compose.cpp.yml and its add-ons' profiles come out of .env (a line left with nothing else to say
# goes), so docker compose runs ComfyUI again.
if [ "$ENGINE" = comfyui ] && [ "$CURRENT" = cpp ]; then
  sed -i -e '/^COMPOSE_FILE=/s/:compose\.cpp\(-build\)\{0,1\}\.yml//g' \
         -e '/^COMPOSE_FILE=compose\.yml\(:compose\.override\.yml\)\{0,1\}$/d' \
         -e '/^COMPOSE_PROFILES=/{s/\(=\|,\)\(gemma\|pictures\)\b/\1/g;s/,,*/,/g;s/=,/=/;s/,$//}' \
         -e '/^COMPOSE_PROFILES=$/d' "$ROOT/.env"
  echo "took yue2.cpp out of .env: docker compose now runs the ComfyUI engine"
fi
# The engine left behind is stopped and removed, so it lets go of the graphics card and its port before the next
# docker compose up starts the other.  Only this checkout's, and only once its models are here.
if [ "$ENGINE" != "$CURRENT" ] && command -v docker >/dev/null 2>&1; then
  if [ "$ENGINE" = cpp ]; then old="yeufonic-engine"; else old="yeufonic-engine-cpp yeufonic-gemma yeufonic-pictures"; fi
  for c in $old; do
    dir=$(docker inspect -f '{{index .Config.Labels "com.docker.compose.project.working_dir"}}' "$c" 2>/dev/null) || continue
    if [ "$dir" = "$ROOT" ]; then
      docker rm -f "$c" >/dev/null && echo "stopped and removed $c, the engine left behind"
    fi
  done
  echo "next: docker compose up -d --build"
fi

echo "done.  models/ now holds:"
if [ "$ENGINE" = cpp ]; then
  ls -la "$ROOT/models/yue2cpp" "$ROOT/models/loras" | grep -v '^total' | grep -v '^d'
else
  ls -la "$ROOT/models/checkpoints" "$ROOT/models/audio_encoders" "$ROOT/models/text_encoders" "$ROOT/models/loras" | grep -v '^total' | grep -v '^d'
fi
echo ""
echo "soundfonts/sf2/ now holds:"
ls -la "$SF2_DIR" | grep -v '^total' | grep -v '^d'
