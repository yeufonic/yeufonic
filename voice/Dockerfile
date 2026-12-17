# The voice service: trains a recorded voice (Applio RVC v2) and converts a take's vocal to it, with a BS-Roformer
# separator in front.  Its own image because Applio pins an older transformers, numpy and librosa than ComfyUI's.
# The models it needs live in models/voice on the host (scripts/fetch-models.sh --voice).
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git ffmpeg build-essential libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Applio (RVC v2), MIT.  Pinned: its CLI options and paths can change between commits.
ARG RVC_COMMIT=a8e5ad43c4c47f6251b696740bb4c1e64410a65d
# Our unchanged mirror first (a repository a build needs can vanish), Applio's own after: the same commit.
RUN GIT_TERMINAL_PROMPT=0 sh -c 'git clone https://github.com/yeufonic/Applio /opt/rvc || (rm -rf /opt/rvc && git clone https://github.com/IAHispano/Applio /opt/rvc)' \
    && git -C /opt/rvc checkout "$RVC_COMMIT" && rm -rf /opt/rvc/.git \
    && rm -rf /opt/rvc/rvc/models && ln -s /opt/voice-models /opt/rvc/rvc/models \
    && chmod -R a+rX /opt/rvc

ARG TORCH_CUDA=cu128
RUN pip install --no-cache-dir torch==2.7.1 torchaudio==2.7.1 --index-url "https://download.pytorch.org/whl/${TORCH_CUDA}"
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY server.py /opt/voice/server.py
# Applio's scripts import from /opt/rvc, and spawned training workers import bare modules from /opt/rvc/rvc/train.
ENV PYTHONPATH=/opt/rvc:/opt/rvc/rvc/train PYTHONSAFEPATH=1 RVC_CUDA_GRAPH=0 PYTHONUNBUFFERED=1 \
    VOICE_MODELS_DIR=/opt/voice-models APPLIO_LOGS_DIR=/opt/voice-logs \
    APPLIO_CODE_ROOT=/opt/rvc APPLIO_CONFIG_DIR=/tmp/applio-config
WORKDIR /opt/rvc
EXPOSE 8190
CMD ["python", "/opt/voice/server.py"]
