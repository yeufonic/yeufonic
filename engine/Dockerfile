# YuE2 engine: ComfyUI with the native YuE2 and SheetSage2 nodes, on CUDA.
#
# Pinned to the ComfyUI commit this project was built and tested against.
# The model files are NOT baked in.  They are bind mounted at /app/models so the
# image stays around 10 GB instead of 25 GB, and so a rebuild never re-downloads
# 13 GB of weights.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive \
    TZ=Europe/London

RUN apt-get update && apt-get install -y --no-install-recommends \
        git ca-certificates curl ffmpeg libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# The master commit we validated end to end: native YuE2 since 36da3ff7 (2026-09-15); this one (2026-11-02) adds
# FLUX 3 Image Klein and a faster YuE2 sampler.
ARG COMFYUI_REF=bb878b9ee35274e67931634ba9e8c338f8c06035

WORKDIR /app
RUN git clone --quiet https://github.com/comfyanonymous/ComfyUI.git /app \
    && git checkout --quiet ${COMFYUI_REF}

# CUDA build of torch first, then ComfyUI's own pinned requirements, so pip does
# not pull a CPU-only torch over the top.
# torch, torchvision and torchaudio must move together.  Pinning only torch let
# pip pull torchaudio 2.11 against torch 2.9, and torchaudio then failed to load
# its own extension at import time.
# TORCH_CUDA picks the CUDA build: cu130, with which ComfyUI uses its fast kernels for quantised models
# (Gemma, the INT8 YuE2) and which needs a driver supporting CUDA 13, or cu128 for an older driver.
ARG TORCH_CUDA=cu130
RUN pip install "torch==2.9.*" "torchvision==0.24.*" "torchaudio==2.9.*" \
        --index-url https://download.pytorch.org/whl/${TORCH_CUDA} \
    && pip install -r requirements.txt

# LoRA training, so a corpus built in the app can be trained from it.
# Dual-branch training using ComfyUI-YuE2-Trainer (planner LoRA and acoustic LoRA).
# Standalone: applies to ComfyUI's own YuE2 weights; no other checkpoint is downloaded.
# Pinned to the commit this was tested against, fetched from our copy of the trainer's history
# (the original repository is no longer on GitHub).
#
# librosa, scipy, soundfile and mutagen are required for dataset encoding and training.
#
# Built in by default.  --build-arg WITH_TRAINER=0 leaves it out, and the app then
# hides Corpora and training.
ARG WITH_TRAINER=1
ARG YUE2_TRAINER_REF=32b1d423e9252434ca8345cefcf0b698693b672c
RUN if [ "${WITH_TRAINER}" = "1" ]; then \
        git clone --quiet https://github.com/yeufonic/ComfyUI-YuE2-Trainer.git \
            /app/custom_nodes/ComfyUI-YuE2-Trainer \
        && git -C /app/custom_nodes/ComfyUI-YuE2-Trainer checkout --quiet ${YUE2_TRAINER_REF} \
        && rm -rf /app/custom_nodes/ComfyUI-YuE2-Trainer/.git \
        && sed -i 's/safetensors\.torch\.save_file(lora_sd, str(path), metadata=meta)/&; import os; os.chmod(str(path), 0o644)/' \
            /app/custom_nodes/ComfyUI-YuE2-Trainer/yue2_trainer/lora.py \
        && pip install "soundfile>=0.12" "librosa>=0.10" "scipy" "mutagen" "einops"; \
    else \
        echo "trainer left out (WITH_TRAINER=0)"; \
    fi

# Stem separation on the GPU: the engine's CUDA PyTorch runs Demucs, so a vocal is separated in
# the queue beside plans and renders instead of on the app's CPU.  Adds demucs, julius, lameenc
# and sphn and leaves torch alone.  The node is simply absent from an engine built without it.
RUN pip install "demucs==4.1.0"

# Whisper on the GPU, for the words of a separated vocal: faster-whisper with CTranslate2, which uses the cuBLAS and
# cuDNN that the CUDA torch above carries.  faster-whisper goes in without its dependencies, because they would hold
# av to a version of their choosing, and the engine has the one ComfyUI wants; the audio reaches it as an array, so
# it never opens a file.  The node is simply absent from an engine built without it.
RUN pip install --no-deps "faster-whisper==1.2.1" && pip install "ctranslate2>=4.5,<5" tokenizers
# A CUDA 13 torch carries no CUDA 12 libraries, and CTranslate2 wants them: they go in a folder of their own, since
# cuDNN for CUDA 12 would be written over the one torch uses, and Whisper then runs in a process that loads them from
# there (hear.py).
RUN case "${TORCH_CUDA}" in cu12*) ;; *) \
        pip install --target /opt/cuda12 "nvidia-cublas-cu12==12.8.4.1" "nvidia-cudnn-cu12==9.10.2.21" ;; \
    esac

# Universal romanizer for GPU CTC forced lyric alignment (Yue2Align) across CJK and non-Latin scripts.
RUN pip install "uroman==1.3.1.1"

# Yeufonic's own node: the Harmony control for score plans.  Copied after the
# slow installs, so a change to it rebuilds in seconds.
COPY custom_nodes/yue2_harmony /app/custom_nodes/yue2_harmony

# Checks the driver can run this PyTorch before starting the command (start.py says why).
COPY start.py /opt/yeufonic/start.py
ENTRYPOINT ["python", "/opt/yeufonic/start.py"]

EXPOSE 8188

# Localhost only in dev.  The app container will reach it by service name.
CMD ["python", "main.py", "--listen", "0.0.0.0", "--port", "8188"]
