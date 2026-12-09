FROM python:3.13-slim AS stretch-builder

RUN apt-get update && apt-get install -y --no-install-recommends g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY app/native ./native
RUN g++ -O3 -std=c++14 -fPIC -shared native/signalsmith_stream.cpp -o /build/libsignalsmith_stream.so

FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TZ=Europe/London

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Stems.  CPU build of torch on purpose: the GPU belongs to YuE2, and demucs runs
# at about 1.3x realtime on four CPU threads, so a four minute song takes roughly
# three minutes with no VRAM contention at all.
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg fluidsynth \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir "torch==2.9.1" "torchaudio==2.9.1" \
         --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir demucs==4.1.0

# bsdtar (libarchive 3.7+) unpacks RAR4/RAR5 voice archives alongside built-in zipfile.
RUN apt-get update && apt-get install -y --no-install-recommends libarchive-tools \
    && rm -rf /var/lib/apt/lists/*

# Streaming Signalsmith Stretch wrapper (MIT), kept outside /app/app so the dev bind mount does not hide it.
COPY --from=stretch-builder /build/libsignalsmith_stream.so /usr/local/lib/libsignalsmith_stream.so

# VERSION changes on every release, so it must come AFTER the slow installs.
# With it above them, a version bump invalidated both pip layers and cost three
# minutes of re-downloading torch and demucs for a one character change.
COPY VERSION ./VERSION
# Which build this is, for the About window: BUILD=$(git rev-parse --short HEAD) docker compose build app
ARG BUILD=""
RUN echo "$BUILD" > /app/BUILD
COPY app ./app

# The image runs as a non-root user, so the code must be world readable.  Files
# written by some editors land as mode 0600, which breaks that at import time.
RUN chmod -R a+rX /app

EXPOSE 8090

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8090/api/health', timeout=4).read()"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8090", "--no-access-log"]
