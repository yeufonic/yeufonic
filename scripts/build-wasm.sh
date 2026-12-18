#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DSP_DIR="$ROOT_DIR/dsp"
OUT_DIR="$ROOT_DIR/app/static/wasm"
OUT_WASM="$OUT_DIR/rack-dsp.wasm"
IMAGE_NAME="yeufonic-wasm-builder"

mkdir -p "$OUT_DIR"

if command -v cargo >/dev/null 2>&1 && rustup target list --installed 2>/dev/null | grep -q '^wasm32-unknown-unknown$'; then
    echo "[build-wasm] Using local Rust toolchain..."
    (cd "$DSP_DIR" && cargo test --release && cargo build --target wasm32-unknown-unknown --release)
else
    echo "[build-wasm] Building with Docker image $IMAGE_NAME..."
    if ! docker image inspect "$IMAGE_NAME" >/dev/null 2>&1; then
        TMP_DOCKER_CFG="$(mktemp -d)"
        trap 'rm -rf "$TMP_DOCKER_CFG"' EXIT
        printf '{}' > "$TMP_DOCKER_CFG/config.json"
        DOCKER_CONFIG="$TMP_DOCKER_CFG" docker build -t "$IMAGE_NAME" "$DSP_DIR"
    fi
    docker run --rm \
        -u "$(id -u):$(id -g)" \
        -e HOME=/tmp \
        -e CARGO_HOME=/tmp/cargo \
        -v "$ROOT_DIR:/work" \
        -w /work/dsp \
        "$IMAGE_NAME" \
        bash -c "cargo test --release && cargo build --target wasm32-unknown-unknown --release"
fi

SRC_WASM="$DSP_DIR/target/wasm32-unknown-unknown/release/rack_dsp.wasm"
cp "$SRC_WASM" "$OUT_WASM"

SIZE_BYTES=$(wc -c < "$OUT_WASM" | tr -d ' ')
SHA256=$(sha256sum "$OUT_WASM" | awk '{print $1}')
echo "[build-wasm] Built $OUT_WASM ($SIZE_BYTES bytes, sha256: $SHA256)"
