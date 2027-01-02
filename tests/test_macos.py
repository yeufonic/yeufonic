"""The Mac install: what can be tried without a Mac.

setup.sh's system check runs here with stand-ins for the commands it asks (uname, sw_vers,
sysctl, curl), the app's own program (written by build.sh) runs with stand-ins for `open` and
`osascript`, and the launcher starts and stops real programs in place of the engine and the
app.  What only a Mac can show (Metal, the menu bar, the disk image, Gatekeeper) is in
macos/README.md's test plan.
"""
import importlib.util
import json
import os
import plistlib
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

from app import config, update

ROOT = Path(__file__).resolve().parent.parent
MACOS = ROOT / "macos"
SETUP = MACOS / "setup.sh"
SETUP_PS1 = ROOT / "windows" / "setup.ps1"

needs_bash = pytest.mark.skipif(sys.platform == "win32", reason="bash scripts")


def load_launcher(monkeypatch, home: Path):
    monkeypatch.setenv("YEUFONIC_HOME", str(home / "support"))
    monkeypatch.setenv("YEUFONIC_LOGS", str(home / "logs"))
    spec = importlib.util.spec_from_file_location("mac_launcher", MACOS / "launcher.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------- one list of models

def mac_models() -> dict:
    text = SETUP.read_text(encoding="utf-8")
    block = re.search(r"model_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    out = {}
    for line in block.splitlines():
        folder, name, size, sha, url, _lyrics, *copy = line.split("|")
        copies = "https://huggingface.co/pshields/yue2-mothersuperior-copies/resolve/main"
        out[name] = {"dir": folder, "size": int(size), "sha": sha, "url": url.replace("$HF", "https://huggingface.co"),
                     "copy": copy[0].replace("$COPIES", copies) if copy else None}
    return out


def windows_models() -> dict:
    text = SETUP_PS1.read_text(encoding="utf-8")
    core = text.split("$ModelFiles = @(", 1)[1].split("\n)\n", 1)[0]
    soundfonts = text.split("$SoundFontFiles = @(", 1)[1].split("\n)\n", 1)[0]
    out = {}
    for block in (core, soundfonts):
        for entry in re.findall(r"@\{(.*?Size = \d+) \}", block, re.S):
            name = re.search(r"File = '([^']+)'", entry).group(1)
            url = re.search(r"Url = [\"']([^\"']+)[\"']", entry).group(1).replace("$HF", "https://huggingface.co")
            copy = re.search(r"Copy = \"([^\"]+)\"", entry)
            out[name] = {"size": int(re.search(r"Size = (\d+)", entry).group(1)),
                         "sha": re.search(r"Sha = '([0-9a-f]{64})'", entry).group(1), "url": url,
                         "copy": copy.group(1).replace("$Copies", "https://huggingface.co/pshields/yue2-mothersuperior-copies/resolve/main").replace(
                             "$AssetCopies", "https://huggingface.co/pshields/yeufonic-assets/resolve/main"
                         ) if copy else None}
    return out


def test_the_mac_fetches_the_windows_models_with_the_same_checksums():
    mac, windows = mac_models(), windows_models()
    assert mac, "no models found in setup.sh"
    for name, entry in mac.items():
        assert name in windows, f"{name} is fetched on a Mac but not on Windows"
        for key in ("size", "sha", "url", "copy"):
            assert entry[key] == windows[name][key], f"{name}: {key} differs from windows/setup.ps1"
    # Every Windows model is on a Mac too, but for the soundfonts (a list of their own).
    left_out = set(windows) - set(mac) - {"github_Jnsgm2.sf2", "Arachno_SoundFont_Version_1.0.sf2"}
    assert not left_out, f"windows/setup.ps1 fetches {left_out}, setup.sh does not"


def test_the_mac_fetches_the_windows_soundfonts():
    text = SETUP.read_text(encoding="utf-8")
    block = re.search(r"soundfont_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    windows = windows_models()
    asset_copies = "https://huggingface.co/pshields/yeufonic-assets/resolve/main"
    for line in block.splitlines():
        name, size, sha, url, *copy = line.split("|")
        assert windows[name] == {
            "size": int(size),
            "sha": sha,
            "url": url,
            "copy": copy[0].replace("$ASSET_COPIES", asset_copies) if copy else None,
        }


def test_the_engine_is_pinned_where_docker_and_windows_pin_it():
    mac = SETUP.read_text(encoding="utf-8")
    ps1 = SETUP_PS1.read_text(encoding="utf-8")
    dockerfile = (ROOT / "engine" / "Dockerfile").read_text(encoding="utf-8")
    comfy = re.search(r"^COMFY_COMMIT=([0-9a-f]{40})$", mac, re.M).group(1)
    trainer = re.search(r"^TRAINER_COMMIT=([0-9a-f]{40})$", mac, re.M).group(1)
    assert f"ComfyCommit       = '{comfy}'" in ps1
    assert f"Yue2TrainerCommit = '{trainer}'" in ps1
    assert comfy.startswith(re.search(r"^ARG COMFYUI_REF=(\w{8,40})$", dockerfile, re.M).group(1))
    assert f"ARG YUE2_TRAINER_REF={trainer}" in dockerfile


# ------------------------------------------------------------- setup.sh's checks

def fake_mac(tmp_path: Path, arch="arm64", version="15.1", memory_gb=32, free_gb=200) -> dict:
    """A PATH on which uname, sw_vers, sysctl and df describe a Mac, and the network answers."""
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir(exist_ok=True)
    free_kb = free_gb * 1048576
    tools = {
        "uname": f'[ "$1" = -m ] && echo {arch} || echo Darwin',
        "sw_vers": f"echo {version}",
        "sysctl": f"echo {memory_gb * 1073741824}",
        "df": f"echo 'Filesystem 1024-blocks Used Available'\necho 'disk {free_kb} 0 {free_kb}'",
        "curl": "exit 0",
        "nc": "exit 1",
    }
    for name, body in tools.items():
        path = bin_dir / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", HOME=str(tmp_path),
               YEUFONIC_LOGS=str(tmp_path / "logs"))
    return env


def check(tmp_path, *extra, **mac):
    return subprocess.run(["bash", str(SETUP), "--check-only", "--install-dir", str(tmp_path / "install"), *extra],
                          env=fake_mac(tmp_path, **mac), capture_output=True, text=True, timeout=60)


@needs_bash
def test_setup_scripts_parse():
    for script in ("setup.sh", "build.sh", "build-fluidsynth.sh", "build-cpp.sh"):
        res = subprocess.run(["bash", "-n", str(MACOS / script)], capture_output=True, text=True)
        assert res.returncode == 0, res.stderr


@needs_bash
def test_setup_passes_a_suitable_mac(tmp_path):
    res = check(tmp_path)
    assert res.returncode == 0, res.stdout + res.stderr
    assert "This Mac is suitable." in res.stdout
    assert "Setup stopped" not in res.stdout


@needs_bash
@pytest.mark.parametrize("mac, says", [
    ({"arch": "x86_64"}, "needs a Mac with Apple silicon"),
    ({"version": "13.6"}, "macOS 14 (Sonoma) or later"),
    ({"memory_gb": 8}, "16 GB is the least"),
])
def test_setup_refuses_a_mac_that_cannot_run_it(tmp_path, mac, says):
    res = subprocess.run(["bash", str(SETUP), "--install-dir", str(tmp_path / "install")],
                         env=fake_mac(tmp_path, **mac), capture_output=True, text=True, timeout=60)
    assert res.returncode == 1
    assert says in res.stdout
    assert "Setup stopped: this Mac does not meet the requirements" in res.stdout
    # It stopped at the check: nothing was fetched or set up.
    assert not (tmp_path / "install" / "tools" / "bin" / "uv").exists()


@needs_bash
def test_a_build_machine_with_little_memory_may_still_test_the_setup(tmp_path):
    res = check(tmp_path, memory_gb=7)
    assert res.returncode == 0, res.stdout
    assert "too little to make songs" in res.stdout


# ------------------------------------------------------------------- take pictures

def picture_models() -> dict:
    text = SETUP.read_text(encoding="utf-8")
    block = re.search(r"picture_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    out = {}
    for line in block.splitlines():
        folder, name, size, sha, url = line.split("|")
        out[name] = {"dir": folder, "size": int(size), "sha": sha, "url": url.replace("$HF", "https://huggingface.co")}
    return out


def test_a_mac_draws_with_the_full_precision_pair_and_the_windows_vae():
    mac = picture_models()
    full = [pair for pair in config.PICTURE_PAIRS if pair != config.PICTURE_PAIRS[0]]
    assert full, "config.PICTURE_PAIRS has no pair a Mac can use"
    model, encoder = full[0]
    assert set(mac) == {model, encoder, config.PICTURE_VAE}
    assert mac[model]["dir"] == "diffusion_models" and mac[encoder]["dir"] == "text_encoders"
    # The VAE is the very file Windows fetches.
    windows = SETUP_PS1.read_text(encoding="utf-8").split("$PictureFiles = @(", 1)[1].split("\n)\n", 1)[0]
    vae = re.search(r"File = 'flux2-vae\.safetensors'.*?Url = \"([^\"]+)\".*?Sha = '([0-9a-f]{64})'; Size = (\d+)",
                    windows, re.S)
    assert mac[config.PICTURE_VAE] == {"dir": "vae", "url": vae.group(1).replace("$HF", "https://huggingface.co"),
                                       "sha": vae.group(2), "size": int(vae.group(3))}
    # Neither of the files a Mac's GPU cannot run is fetched.
    assert not set(config.PICTURE_PAIRS[0]) & set(mac)


def needed_gb(res) -> int:
    return int(re.search(r"needed: about (\d+) GB", res.stdout).group(1))


@needs_bash
def test_pictures_are_left_out_unless_chosen_and_a_check_keeps_no_choice(tmp_path):
    plain = check(tmp_path)
    assert "Take pictures on this Mac: no" in plain.stdout
    chosen = check(tmp_path, "--pictures")
    assert "Take pictures on this Mac: yes" in chosen.stdout
    assert needed_gb(chosen) - needed_gb(plain) == 16


@needs_bash
def test_fibo2_on_mac_uses_full_precision_bf16_and_is_comfyui_only(tmp_path):
    """FIBO 2.0 on macOS uses Apple Silicon BF16 weights + turbo LoRA + shared VAE and rejects yue2.cpp."""
    text = SETUP.read_text(encoding="utf-8")
    block = re.search(r"fibo_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    files = {line.split("|")[1]: (line.split("|")[0], int(line.split("|")[2]), line.split("|")[3])
             for line in block.splitlines()}
    assert set(files) == {
        "fibo2_dev_bf16.safetensors",
        "fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors",
        "qwen3vl_4b_bf16.safetensors",
        config.PICTURE_VAE,
    }
    plain = check(tmp_path)
    assert "FIBO 2.0 on this Mac: no" in plain.stdout
    chosen = check(tmp_path, "--fibo")
    assert chosen.returncode == 0, chosen.stdout + chosen.stderr
    assert "FIBO 2.0 on this Mac: yes" in chosen.stdout
    assert needed_gb(chosen) - needed_gb(plain) == 28
    # Choosing both --pictures and --fibo does not double-count the shared VAE.
    both = check(tmp_path, "--pictures", "--fibo")
    assert both.returncode == 0, both.stdout + both.stderr
    assert needed_gb(both) - needed_gb(chosen) == 16
    # yue2.cpp cannot run FIBO 2.0.
    bad = check(tmp_path, "--engine", "yue2cpp", "--fibo")
    assert bad.returncode != 0
    assert "ComfyUI" in bad.stdout
    # Not asked without a terminal, and a check alone keeps nothing, so a run in a window still asks.
    assert not (tmp_path / "install" / "state" / "pictures").exists()


@needs_bash
def test_a_choice_made_before_is_kept(tmp_path):
    state = tmp_path / "install" / "state"
    state.mkdir(parents=True)
    (state / "pictures").write_text("yes\n")
    res = check(tmp_path)
    assert "Take pictures on this Mac: yes" in res.stdout
    assert "Draw take pictures" not in res.stdout
    assert needed_gb(res) - needed_gb(check(tmp_path, "--no-pictures")) == 16


@needs_bash
@pytest.mark.parametrize("answer, memory_gb, chosen", [("y", 32, "yes"), ("", 32, "no"), ("y", 16, "yes")])
def test_the_first_run_in_a_window_asks_and_remembers(tmp_path, answer, memory_gb, chosen):
    import pty
    env = fake_mac(tmp_path, memory_gb=memory_gb)
    # Too little room, so setup stops at the space check just after asking, before it fetches anything.
    df = tmp_path / "fakebin" / "df"
    df.write_text("#!/bin/sh\necho 'Filesystem 1024-blocks Used Available'\necho 'disk 1 1 1000'\n")
    df.chmod(0o755)
    leader, follower = pty.openpty()
    proc = subprocess.Popen(["bash", str(SETUP), "--install-dir", str(tmp_path / "install")], env=env,
                            stdin=follower, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    os.close(follower)
    os.write(leader, (answer + "\n").encode() * 9)     # pictures, FIBO 2.0, style LoRAs, recorded voices, RefineGAN (when voices=y), Starter Pack, Click track, Lyric sync, RoFormer stems
    out, _ = proc.communicate(timeout=60)
    os.close(leader)
    assert "Draw take pictures on this Mac? [y/N]" in out
    assert "Fetch FIBO 2.0 for take pictures? [y/N]" in out
    assert "Fetch the style LoRAs? [y/N]" in out
    assert "Set up recorded voices? [y/N]" in out
    if answer == "y":
        assert "Include RefineGAN 32k voice trainer models? [Y/n]" in out
    assert "Install the Starter Pack demo songs? [Y/n]" in out
    assert "Include Beat This! for the click track? [Y/n]" in out
    assert "Include MMS-FA for lyric sync? [Y/n]" in out
    assert "Include RoFormer stem models? [y/N]" in out
    for option in ("fibo", "loras", "voices", "voice-refinegan", "roformer"):
        expected = ("yes" if answer == "y" else "no") if option != "voice-refinegan" else ("yes" if answer == "y" else "")
        if expected:
            assert (tmp_path / "install" / "state" / option).read_text().strip() == expected
    # Fresh install defaults Starter Pack, Click track, and Lyric sync to yes (both 'y' and empty Enter select yes).
    assert (tmp_path / "install" / "state" / "demos").read_text().strip() == "yes"
    assert (tmp_path / "install" / "state" / "click-track").read_text().strip() == "yes"
    assert (tmp_path / "install" / "state" / "lyric-sync").read_text().strip() == "yes"
    assert ("not recommended" in out) == (memory_gb < 24)
    assert f"Take pictures on this Mac: {chosen}" in out
    assert (tmp_path / "install" / "state" / "pictures").read_text().strip() == chosen
    assert "Not enough free space" in out


# ------------------------------------------------------------------- style LoRAs

def test_the_style_loras_are_the_ones_docker_and_windows_fetch():
    """The same 41 LoRAs and descriptions, with the same checksums, as fetch-models.sh --loras (which the Windows
    installer's list is held to)."""
    text = SETUP.read_text(encoding="utf-8")
    block = re.search(r"style_lora_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    mac = {name: sha for name, _size, sha in (line.split("|") for line in block.splitlines())}
    docker = (ROOT / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    listed = re.search(r"done <<'LIST'\n(.*?)\nLIST", docker, re.S).group(1)
    assert mac == dict(line.split() for line in listed.splitlines() if line.strip())
    assert len([n for n in mac if n.endswith(".safetensors")]) == 41


@needs_bash
def test_style_loras_are_left_out_unless_chosen(tmp_path):
    plain = check(tmp_path)
    assert "Style LoRAs: no" in plain.stdout
    chosen = check(tmp_path, "--loras")
    assert "Style LoRAs: yes" in chosen.stdout
    assert needed_gb(chosen) - needed_gb(plain) in (3, 4)
    assert not (tmp_path / "install" / "state" / "loras").exists()


# ------------------------------------------------------------- the yue2.cpp engine

def test_yue2cpp_takes_the_files_windows_fetches_from_the_same_places():
    text = SETUP.read_text(encoding="utf-8")
    hf = "https://huggingface.co"
    gguf = re.search(r"^GGUF=\$HF(\S+)$", text, re.M).group(1)
    copies = re.search(r"^GGUF_COPIES=\$HF(\S+)$", text, re.M).group(1)

    def expand(url: str) -> str:
        return url.replace("$GGUF_COPIES", hf + copies).replace("$GGUF", hf + gguf).replace("$HF", hf)

    block = re.search(r"cpp_model_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    mac = {}
    for line in block.splitlines():
        folder, name, size, sha, url, _lyrics, copy = line.split("|")
        mac[name] = (folder, int(size), sha, expand(url), expand(copy))
    encoder = re.search(r'cpp_picture_encoder\(\) \{\n  echo "([^"]+)"', text).group(1).split("|")
    ps1 = SETUP_PS1.read_text(encoding="utf-8")
    win_gguf = re.search(r'^\$Gguf = "\$HF([^"]+)"', ps1, re.M).group(1)
    win_copies = re.search(r'^\$GgufCopies = "\$HF([^"]+)"', ps1, re.M).group(1)
    listed = ps1.split("$CppModelFiles = @(", 1)[1].split("\n)\n", 1)[0]
    windows = {}
    for entry in re.findall(r"@\{(.*?Size = \d+) \}", listed, re.S):
        name = re.search(r"File = '([^']+)'", entry).group(1)
        url = re.search(r'Url = "([^"]+)"', entry).group(1)
        copy = re.search(r'Copy = "([^"]+)"', entry).group(1)
        windows[name] = (re.search(r"Dir = '([^']+)'", entry).group(1), int(re.search(r"Size = (\d+)", entry).group(1)),
                         re.search(r"Sha = '([0-9a-f]{64})'", entry).group(1),
                         url.replace("$Gguf", hf + win_gguf), copy.replace("$GgufCopies", hf + win_copies))
    assert mac == windows
    picture = ps1.split("$CppPictureEncoder = @{", 1)[1].split("}", 1)[0]
    assert encoder[1] == re.search(r"File = '([^']+)'", picture).group(1)
    assert int(encoder[2]) == int(re.search(r"Size = (\d+)", picture).group(1))
    assert encoder[3] == re.search(r"Sha = '([0-9a-f]{64})'", picture).group(1)
    assert encoder[4].replace("$HF", hf) == re.search(r'Url = "([^"]+)"', picture).group(1).replace("$HF", hf)


def test_ollama_gemma_and_the_picture_server_are_the_versions_windows_runs():
    text = SETUP.read_text(encoding="utf-8")
    ps1 = SETUP_PS1.read_text(encoding="utf-8")
    ollama = re.search(r"^OLLAMA_URL=\S+/download/(v[\d.]+)/ollama-darwin\.tgz$", text, re.M).group(1)
    assert f"/ollama/releases/download/{ollama}/" in ps1
    gemma = re.search(r"^GEMMA_MODEL=(\S+)", text, re.M).group(1)
    assert f"$GemmaModel = '{gemma}'" in ps1
    sdcpp = re.search(r"^SDCPP_TAG=(\S+)$", (MACOS / "build-cpp.sh").read_text(encoding="utf-8"), re.M).group(1)
    assert f"/stable-diffusion.cpp/releases/download/{sdcpp}/" in ps1


def test_the_mac_builds_pinned_are_the_ones_the_workflows_publish_for_these_sources():
    """A change to yue2.cpp's commit, our patches or a build script names a new pre-release: the pin must follow it."""
    import hashlib
    text = SETUP.read_text(encoding="utf-8")
    ref = re.search(r"^ARG YUE2CPP_REF=(\w+)$", (ROOT / "engine-cpp" / "Dockerfile").read_text(encoding="utf-8"), re.M).group(1)
    sources = b"".join(path.read_bytes() for path in sorted((ROOT / "engine-cpp" / "patches").glob("*.patch")))
    digest = hashlib.sha256(sources + (MACOS / "build-cpp.sh").read_bytes()).hexdigest()[:8]
    package = re.search(r"^  PACKAGE: (\d+)$", (ROOT / ".github/workflows/engine-cpp-macos.yml").read_text(), re.M).group(1)
    tag = f"yue2cpp-macos-{ref[:7]}-{digest}-p{package}"
    assert re.search(rf"^CPP_URL=https://github.com/yeufonic/yeufonic/releases/download/{tag}/{tag}\.tar\.gz$", text, re.M)
    assert re.search(r"^CPP_SHA=[0-9a-f]{64}$", text, re.M) and re.search(r"^CPP_SIZE=\d+$", text, re.M)
    build = (MACOS / "build-fluidsynth.sh").read_text(encoding="utf-8")
    fs = re.search(r"^FLUIDSYNTH_VERSION=(\S+)$", build, re.M).group(1)
    sf = re.search(r"^SNDFILE_VERSION=(\S+)$", build, re.M).group(1)
    package = re.search(r"^  PACKAGE: (\d+)$", (ROOT / ".github/workflows/fluidsynth-macos.yml").read_text(), re.M).group(1)
    tag = f"fluidsynth-macos-{fs}-sndfile-{sf}-p{package}"
    assert re.search(rf"^FLUIDSYNTH_URL=https://github.com/yeufonic/yeufonic/releases/download/{tag}/{tag}\.tar\.gz$", text, re.M)
    assert re.search(r"^FLUIDSYNTH_SHA=[0-9a-f]{64}$", text, re.M) and re.search(r"^FLUIDSYNTH_SIZE=\d+$", text, re.M)


@needs_bash
def test_yue2cpp_starts_on_q8_and_its_full_model_can_be_chosen(tmp_path):
    q8 = check(tmp_path, "--engine", "yue2cpp")
    assert "yue2.cpp model: q8" in q8.stdout
    full = check(tmp_path, "--engine", "yue2cpp", "--cpp-model", "bf16")
    assert "yue2.cpp model: bf16" in full.stdout
    assert needed_gb(full) - needed_gb(q8) in (3, 4)             # 7.2 GB in place of 3.8 GB
    small = check(tmp_path, "--engine", "yue2cpp", "--cpp-model", "q5")
    assert "yue2.cpp model: q5" in small.stdout
    bad = check(tmp_path, "--engine", "yue2cpp", "--cpp-model", "q4")
    assert bad.returncode != 0 and "--cpp-model is q5, q6, q8 or bf16" in bad.stdout


@needs_bash
def test_an_engine_that_is_not_one_is_refused(tmp_path):
    bad = check(tmp_path, "--engine", "llama")
    assert bad.returncode != 0 and "--engine is comfyui or yue2cpp" in bad.stdout
    assert "Engine: yue2cpp" in check(tmp_path, "--engine", "yue2cpp").stdout


@needs_bash
def test_yue2cpp_needs_its_own_files_not_comfyuis(tmp_path):
    env = fake_mac(tmp_path)
    env["YEUFONIC_CPP_URL"] = "file:///nowhere/yue2cpp-macos-test.tar.gz"
    run = lambda *extra: subprocess.run(["bash", str(SETUP), "--check-only", "--install-dir", str(tmp_path / "install"),
                                         *extra], env=env, capture_output=True, text=True, timeout=60)
    cpp, comfy = run("--engine", "yue2cpp"), run()
    assert cpp.returncode == 0, cpp.stdout
    assert "Engine: yue2cpp" in cpp.stdout and "Engine: comfyui" in comfy.stdout
    # 5.3 GB of GGUF files and 6.2 GB of Gemma against ComfyUI's 18 GB of models.
    assert needed_gb(cpp) < needed_gb(comfy)
    assert needed_gb(run("--engine", "yue2cpp", "--no-lyrics")) == needed_gb(cpp) - 6
    assert not (tmp_path / "install" / "state" / "engine").exists()      # a check keeps no choice


def test_the_launcher_starts_yue2cpp_and_what_is_set_up_beside_it(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    cfg = dict(launcher.settings(), engine="yue2cpp")
    assert launcher.is_cpp(cfg) and not launcher.is_cpp(launcher.settings())
    command = launcher.cpp_command(cfg)
    gguf = launcher.MODELS / "yue2cpp"
    assert command[0] == str(launcher.CPP / "yue2cpp" / "yue-server")
    assert command[command.index("--model") + 1] == str(gguf / "YuE2-3B-Q8_0.gguf")
    assert command[command.index("--adapters") + 1] == str(launcher.MODELS / "loras")
    assert "--transcriber" not in command
    assert launcher.companions(cfg) == []
    (gguf).mkdir(parents=True)
    (gguf / "SheetSage2-Q8_0.gguf").write_text("")
    for path in (launcher.CPP / "ollama" / "ollama", launcher.CPP / "yue2cpp" / "sd-server",
                 launcher.MODELS / "ollama" / "manifests" / "x"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
    assert "--transcriber" in launcher.cpp_command(cfg)
    assert "--listeners" not in launcher.cpp_command(cfg), "not asked for where their models are not there"
    (gguf / "listeners").mkdir()
    command = launcher.cpp_command(cfg)
    assert command[command.index("--listeners") + 1] == str(gguf / "listeners")
    beside = {name: (command, env, told) for name, command, env, _cwd, told in launcher.companions(cfg)}
    assert set(beside) == {"gemma", "pictures"}
    assert beside["gemma"][1]["OLLAMA_HOST"] == "127.0.0.1:11435"
    assert beside["gemma"][1]["OLLAMA_MODELS"] == str(launcher.MODELS / "ollama")
    assert beside["gemma"][2] == {"GEMMA_URL": "http://127.0.0.1:11435", "GEMMA_MODEL": "gemma4:e4b-it-qat"}
    assert beside["pictures"][0][beside["pictures"][0].index("--model-dir") + 1] == str(launcher.MODELS)
    assert beside["pictures"][2] == {"PICTURES_URL": "http://127.0.0.1:8187"}
    run = launcher.Launcher(cfg)
    assert run.engine_probe.endswith("/health")
    (launcher.CPP / "yue2cpp" / "yue-server").unlink(missing_ok=True)
    launcher.APP_PYTHON.parent.mkdir(parents=True, exist_ok=True)
    launcher.APP_PYTHON.write_text("")
    assert "yue2.cpp engine is not set up" in run.problem()


def test_with_yue2cpp_the_app_is_told_of_the_engine_gemma_and_pictures(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    server = tmp_path / "server.py"
    server.write_text(SERVER)
    app_port, engine_port, gemma_port, pictures_port = free_port(), free_port(), free_port(), free_port()
    monkeypatch.setattr(launcher, "STUDIO", tmp_path)
    monkeypatch.setattr(launcher, "CPP", tmp_path / "cpp")
    (tmp_path / "cpp" / "yue2cpp").mkdir(parents=True)
    monkeypatch.setattr(launcher, "cpp_command", lambda cfg: [sys.executable, str(server), str(engine_port), "/health"])
    monkeypatch.setattr(launcher, "companions", lambda cfg: [
        ("gemma", [sys.executable, str(server), str(gemma_port), "/api/tags"], dict(os.environ), tmp_path,
         {"GEMMA_URL": f"http://127.0.0.1:{gemma_port}", "GEMMA_MODEL": "gemma-test"}),
        ("pictures", [sys.executable, str(server), str(pictures_port), "/"], dict(os.environ), tmp_path,
         {"PICTURES_URL": f"http://127.0.0.1:{pictures_port}"})])
    told = {}

    def app_command(cfg):
        return [sys.executable, str(server), str(app_port), "/api/health"]

    real_popen = launcher.subprocess.Popen

    def popen(args, **kw):
        if args == app_command(None):
            told.update(kw["env"])
        return real_popen(args, **kw)

    monkeypatch.setattr(launcher, "app_command", app_command)
    monkeypatch.setattr(launcher.subprocess, "Popen", popen)
    cfg = dict(launcher.settings(), engine="yue2cpp", app_port=str(app_port), engine_port=str(engine_port))
    run = launcher.Launcher(cfg)
    run.start()
    try:
        assert set(json.loads(launcher.RUNNING.read_text())) == {"launcher", "engine", "gemma", "pictures", "app"}
        assert told["ENGINE_KIND"] == "yue2cpp"
        assert told["GEMMA_URL"] == f"http://127.0.0.1:{gemma_port}" and told["GEMMA_MODEL"] == "gemma-test"
        assert told["PICTURES_URL"] == f"http://127.0.0.1:{pictures_port}"
        deadline = time.time() + 20
        while time.time() < deadline and not run.engine_ready:
            run.poll()
            time.sleep(0.2)
        assert run.engine_ready                       # answered at /health, as yue2.cpp's server does
        run.restart_engine()                          # the engine alone: Gemma and the pictures stay up
        assert run.programs["gemma"][0].poll() is None and run.programs["pictures"][0].poll() is None
    finally:
        run.stop()
    assert all(p.poll() is not None for p, _ in run.programs.values())


# --------------------------------------------------------------- recorded voices

def test_the_voice_service_gets_the_files_windows_fetches_from_the_same_places():
    """The same models, sizes and checksums as setup.ps1 -Voices and -VoiceRefineGAN."""
    text = SETUP.read_text(encoding="utf-8")
    hosts = {"$APPLIO_HF": "https://huggingface.co/IAHispano/Applio/resolve/main/Resources",
             "$PYMSS_HF": "https://huggingface.co/baicai1145/pymss/resolve/main/vocal/vocal_extraction",
             "$VOICE_COPIES": "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main"}

    def expand(url: str) -> str:
        for name, value in hosts.items():
            url = url.replace(name, value)
        return url

    def mac_rows(fn: str) -> dict:
        block = re.search(rf"{fn}\(\) \{{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
        out = {}
        for line in block.splitlines():
            folder, name, size, sha, url, copy = line.split("|")
            rel = name if folder == "." else f"{folder}/{name}"
            out[rel] = {"dir": "" if folder == "." else folder, "size": int(size), "sha": sha,
                        "url": expand(url), "copy": expand(copy) if copy else None}
        return out

    ps1 = SETUP_PS1.read_text(encoding="utf-8")

    def win_rows(var: str) -> dict:
        listed = ps1.split(f"${var} = @(", 1)[1].split("\n)\n", 1)[0]
        out = {}
        for entry in re.findall(r"@\{(.*?Size = \d+) \}", listed, re.S):
            folder = re.search(r"Dir = '([^']*)'", entry).group(1).replace("\\", "/")
            name = re.search(r"File = '([^']+)'", entry).group(1)
            rel = f"{folder}/{name}" if folder else name
            copy_m = re.search(r'Copy = "([^"]+)"', entry)
            out[rel] = {
                "dir": folder,
                "size": int(re.search(r"Size = (\d+)", entry).group(1)),
                "sha": re.search(r"Sha = '([0-9a-f]{64})'", entry).group(1),
                "url": re.search(r'Url = "([^"]+)"', entry).group(1).replace("$ApplioHF", hosts["$APPLIO_HF"]).replace(
                    "$PymssHF", hosts["$PYMSS_HF"]),
                "copy": copy_m.group(1).replace("$VoiceCopies", hosts["$VOICE_COPIES"]) if copy_m else None}
        return out

    assert mac_rows("voice_list") == win_rows("VoiceFiles")
    assert mac_rows("voice_refinegan_list") == win_rows("VoiceRefineGANFiles")


def test_rvc_and_its_torch_are_pinned_where_docker_and_windows_pin_them():
    text = SETUP.read_text(encoding="utf-8")
    commit = re.search(r"^RVC_COMMIT=(\w{40})$", text, re.M).group(1)
    ps1 = SETUP_PS1.read_text(encoding="utf-8")
    assert f"RvcCommit         = '{commit}'" in ps1
    assert f"ARG RVC_COMMIT={commit}" in (ROOT / "voice" / "Dockerfile").read_text(encoding="utf-8")
    torch = re.search(r"VoiceTorch +\= '([\d.]+)'", ps1).group(1)
    assert f'VOICE_TORCH="torch=={torch} torchaudio=={torch}"' in text
    assert re.search(r"VoicePython +\= '([\d.]+)'", ps1).group(1) == re.search(r"^VOICE_PYTHON=([\d.]+)$", text, re.M).group(1)


@needs_bash
def test_recorded_voices_are_left_out_unless_chosen(tmp_path):
    plain = check(tmp_path)
    assert "Recorded voices: no" in plain.stdout
    chosen = check(tmp_path, "--voices")
    assert "Recorded voices: yes" in chosen.stdout
    assert needed_gb(chosen) - needed_gb(plain) in (2, 3, 4)
    assert not (tmp_path / "install" / "state" / "voices").exists()


def test_the_launcher_starts_the_voice_service_where_it_is_set_up(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    cfg = launcher.settings()
    assert not launcher.voices_installed()
    for path in (launcher.VOICE_PYTHON, launcher.VOICE / "rvc" / "core.py"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
    studio = tmp_path / "studio"
    (studio / "voice").mkdir(parents=True)
    (studio / "voice" / "server.py").write_text("")
    monkeypatch.setattr(launcher, "VOICE_SERVER", studio / "voice" / "server.py")
    assert launcher.voices_installed()
    env = launcher.voice_env(cfg)
    assert env["VOICE_DEVICE"] == "mps"
    assert env["VOICE_PORT"] == "8190" and env["VOICE_HOST"] == "127.0.0.1"
    assert env["RVC_DIR"] == str(launcher.VOICE / "rvc")
    assert env["VOICES_DIR"] == str(Path(cfg["data_dir"]) / "voices")
    assert env["VOICE_MODELS_DIR"] == str(launcher.VOICE / "models" / "assets")
    assert env["APPLIO_LOGS_DIR"] == str(launcher.VOICE / "models" / "logs")
    assert env["APPLIO_CODE_ROOT"] == str(launcher.VOICE / "rvc")
    assert env["PATH"].startswith(str(launcher.TOOLS))       # ffmpeg, for the separator and the mix
    assert launcher.voice_command(cfg) == [str(launcher.VOICE_PYTHON), str(studio / "voice" / "server.py")]


def test_the_voice_service_runs_beside_the_app_and_stops_with_it(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    server = tmp_path / "server.py"
    server.write_text(SERVER)
    app_port, engine_port, voice_port = free_port(), free_port(), free_port()
    monkeypatch.setattr(launcher, "COMFY", tmp_path)
    monkeypatch.setattr(launcher, "STUDIO", tmp_path)
    monkeypatch.setattr(launcher, "VOICE", tmp_path / "voice")
    (tmp_path / "voice" / "rvc").mkdir(parents=True)
    monkeypatch.setattr(launcher, "voices_installed", lambda: True)
    monkeypatch.setattr(launcher, "engine_command", lambda cfg: [sys.executable, str(server), str(engine_port), "/system_stats"])
    monkeypatch.setattr(launcher, "voice_command", lambda cfg: [sys.executable, str(server), str(voice_port), "/health"])
    told = {}

    def app_command(cfg):
        return [sys.executable, str(server), str(app_port), "/api/health"]

    real_popen = launcher.subprocess.Popen

    def popen(args, **kw):
        if args == app_command(None):
            told.update(voice_url=kw["env"].get("VOICE_URL"))
        return real_popen(args, **kw)

    monkeypatch.setattr(launcher, "app_command", app_command)
    monkeypatch.setattr(launcher.subprocess, "Popen", popen)
    cfg = dict(launcher.settings(), app_port=str(app_port), engine_port=str(engine_port), voice_port=str(voice_port))
    run = launcher.Launcher(cfg)
    run.start()
    try:
        assert set(json.loads(launcher.RUNNING.read_text())) == {"launcher", "engine", "voice", "app"}
        assert told["voice_url"] == f"http://127.0.0.1:{voice_port}"
        voice = run.programs["voice"][0]
        voice.terminate()
        voice.wait(10)
        seen = [run.poll() for _ in range(3)]
        assert "app stopped" not in seen                  # the app carries on, without recorded voices
        assert run.voice_stopped
        assert (tmp_path / "logs" / "launcher.log").read_text().count("The voice service stopped") == 1
    finally:
        run.stop()
    assert all(p.poll() is not None for p, _ in run.programs.values())


@needs_bash
def test_setup_keeps_a_log(tmp_path):
    check(tmp_path)
    assert "This Mac is suitable." in (tmp_path / "logs" / "setup.log").read_text()


# ----------------------------------------------------------------- the built app

@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("dist")
    res = subprocess.run(["bash", str(MACOS / "build.sh")], env=dict(os.environ, OUT=str(out), VERSION="0.0.98"),
                         capture_output=True, text=True, timeout=300)
    assert res.returncode == 0, res.stdout + res.stderr
    return out / "Yeufonic.app"


@needs_bash
def test_the_app_carries_what_setup_and_the_launcher_need(built):
    contents = built / "Contents"
    info = plistlib.loads((contents / "Info.plist").read_bytes())
    assert info["CFBundleShortVersionString"] == "0.0.98"
    assert info["CFBundleExecutable"] == "Yeufonic"
    assert info["LSUIElement"] is True
    assert info["LSMinimumSystemVersion"] == "14.0"
    res = contents / "Resources"
    for need in ("setup.sh", "launcher.py", "yeufonic.icns", "studio/VERSION", "studio/BUILD",
                 "studio/requirements.txt", "studio/app/main.py", "studio/engine-nodes/yue2_harmony/__init__.py",
                 "studio/voice/server.py", "studio/voice/requirements.txt"):
        assert (res / need).exists(), need
    assert (res / "studio" / "VERSION").read_text().strip() == "0.0.98"
    assert not list(res.rglob("__pycache__"))
    assert (res / "start.sh").stat().st_mode & stat.S_IXUSR
    assert (MACOS / "Yeufonic.swift").exists()
    if shutil.which("swiftc"):
        assert (contents / "MacOS" / "Yeufonic").stat().st_mode & stat.S_IXUSR


def run_stub(built, tmp_path, app_path=None):
    """What the app's own program runs, start.sh, with `open` and `osascript` recorded."""
    calls = tmp_path / "calls"
    bin_dir = tmp_path / "stubbin"
    bin_dir.mkdir(exist_ok=True)
    for name in ("open", "osascript"):
        (bin_dir / name).write_text(f'#!/bin/sh\necho "{name} $*" >> "{calls}"\n')
        (bin_dir / name).chmod(0o755)
    app = built
    if app_path:
        app_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["cp", "-R", str(built), str(app_path)], check=True)
        app = app_path
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", HOME=str(tmp_path),
               YEUFONIC_HOME=str(tmp_path / "support"))
    res = subprocess.run(["bash", str(app / "Contents" / "Resources" / "start.sh")], env=env, capture_output=True,
                         text=True, timeout=30)
    return res, (calls.read_text() if calls.exists() else "")


@needs_bash
def test_first_open_sets_up_in_terminal_and_comes_back(built, tmp_path):
    res, calls = run_stub(built, tmp_path)
    assert res.returncode == 0, res.stderr
    command = tmp_path / "support" / "Set up Yeufonic.command"
    assert f"open -a Terminal {command}" in calls
    text = command.read_text()
    assert str(built / "Contents" / "Resources" / "setup.sh").replace(" ", "\\ ") in text
    assert f"--then-open {built}" in text
    assert os.access(command, os.X_OK)


@needs_bash
def test_opened_from_the_disk_image_it_asks_to_be_moved_first(built, tmp_path):
    # /Volumes cannot be made here; App Translocation's path is the same case.
    res, calls = run_stub(built, tmp_path, tmp_path / "AppTranslocation" / "x" / "d" / "Yeufonic.app")
    assert "osascript" in calls and "Applications folder first" in calls
    assert "Terminal" not in calls


@needs_bash
def test_once_set_up_it_runs_the_launcher_and_sets_up_again_after_an_update(built, tmp_path):
    support = tmp_path / "support"
    python = support / "venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text(f'#!/bin/sh\necho "launcher $*" >> "{tmp_path / "calls"}"\n')
    python.chmod(0o755)
    studio = built / "Contents" / "Resources" / "studio"
    (support / "state").mkdir()
    (support / "state" / "set-up-for").write_text((studio / "VERSION").read_text() + (studio / "BUILD").read_text())
    _, calls = run_stub(built, tmp_path)
    assert f"launcher {built / 'Contents' / 'Resources' / 'launcher.py'} --child" in calls
    assert "Terminal" not in calls
    # A newer app dragged over this one is not the one set up: setup runs again.
    (support / "state" / "set-up-for").write_text("0.0.97\n")
    (tmp_path / "calls").unlink()
    _, calls = run_stub(built, tmp_path)
    assert "open -a Terminal" in calls and "launcher" not in calls


# ------------------------------------------------------------------- the launcher

def test_the_app_is_told_what_the_windows_launcher_tells_it(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    env = launcher.app_env(launcher.settings())
    windows = (ROOT / "windows" / "launcher.py").read_text(encoding="utf-8")
    told = set(re.findall(r'^\s+"([A-Z_]+)": ', windows.split("env.update({", 1)[1].split("})", 1)[0], re.M))
    assert told - {"HF_HUB_DISABLE_SYMLINKS_WARNING"} <= set(env), told - set(env)
    support = tmp_path / "support"
    assert env["MODELS_DIR"] == str(support / "engine" / "ComfyUI" / "models")
    assert env["DATA_DIR"] == str(support / "data")
    assert env["PATH"].split(os.pathsep)[:2] == [str(support / "venv" / "bin"), str(support / "tools" / "bin")]
    assert env["TRAINING_ENABLED"] == "1"               # both halves train on Metal, as on Windows
    assert env["PYTHONPYCACHEPREFIX"].startswith(str(support))


def test_settings_ini_moves_ports_and_data_and_turns_training_off(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    (tmp_path / "support").mkdir()
    (tmp_path / "support" / "settings.ini").write_text(
        "[yue2]\napp_port = 8099\nengine_port = 8199\ndata_dir = ~/Music/Yeufonic\ntraining = no\nengine_args = --cpu --lowvram\n")
    cfg = launcher.settings()
    assert cfg["data_dir"] == str(Path.home() / "Music" / "Yeufonic")
    assert launcher.app_env(cfg)["TRAINING_ENABLED"] == "0"
    assert launcher.app_env(cfg)["ENGINE_URL"] == "http://127.0.0.1:8199"
    assert launcher.app_env(cfg)["UNLOAD_WHEN_IDLE"] == "auto"
    command = launcher.engine_command(cfg)
    assert command[-2:] == ["--cpu", "--lowvram"]
    # What Metal needs: the text encoders on the GPU, and attention that does not hold a
    # whole song's matrix at once.  Given before engine_args, so those can add to them.
    assert command.index("--use-pytorch-cross-attention") < command.index("--cpu")
    assert "--gpu-only" in command
    assert "8099" in launcher.app_command(cfg)


# socketserver's TCPServer, not http.server's HTTPServer: that one looks up 127.0.0.1's name
# between binding and listening, and on GitHub's Mac runners the lookup outlasts the test.
SERVER = """
import http.server, socketserver, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ok = self.path == sys.argv[2]
        self.send_response(200 if ok else 404); self.end_headers(); self.wfile.write(b"{}")
    def log_message(self, *a): pass
socketserver.TCPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
"""


def free_port() -> int:
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def why_not_answering(port: int, path: str) -> dict:
    """What a failure to answer looked like from here, for a run on a machine we cannot reach."""
    import socket
    import urllib.request
    out = {"proxies": urllib.request.getproxies()}
    with socket.socket() as s:
        s.settimeout(2)
        out["connect"] = s.connect_ex(("127.0.0.1", port))
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=3) as reply:
            out["urlopen"] = reply.status
    except Exception as exc:  # noqa: BLE001 - reported, not handled
        out["urlopen"] = repr(exc)
    return out


def test_the_launcher_starts_both_and_stops_both(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    server = tmp_path / "server.py"
    server.write_text(SERVER)
    app_port, engine_port = free_port(), free_port()
    monkeypatch.setattr(launcher, "COMFY", tmp_path)
    monkeypatch.setattr(launcher, "STUDIO", tmp_path)
    monkeypatch.setattr(launcher, "engine_command", lambda cfg: [sys.executable, str(server), str(engine_port), "/system_stats"])
    monkeypatch.setattr(launcher, "app_command", lambda cfg: [sys.executable, str(server), str(app_port), "/api/health"])
    cfg = dict(launcher.settings(), app_port=str(app_port), engine_port=str(engine_port))
    run = launcher.Launcher(cfg)
    run.start()
    try:
        recorded = json.loads(launcher.RUNNING.read_text())
        assert set(recorded) == {"launcher", "engine", "app"}
        deadline = time.time() + 20
        seen = []
        # Both, not only the app: the two stand-ins start together, and the app's can answer on a look where the
        # engine's is not up yet, which left engine_ready unset when the loop stopped at "app ready" (seen in CI).
        while time.time() < deadline and not ("app ready" in seen and run.engine_ready):
            seen.append(run.poll())
            time.sleep(0.2)
        logs = {name: log.read_text() if log.exists() else "(no log)" for name, (_, log) in run.programs.items()}
        assert "app ready" in seen, (sorted(set(seen)), logs, why_not_answering(app_port, "/api/health"))
        assert run.engine_ready, logs
        assert run.busy() == ""          # /api/state does not answer here: nothing to lose
    finally:
        run.stop()
    assert all(p.poll() is not None for p, _ in run.programs.values())
    assert not launcher.RUNNING.exists()
    assert "Stopped." in (tmp_path / "logs" / "launcher.log").read_text()


def test_a_stopped_engine_is_said_once_and_can_be_restarted(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    server = tmp_path / "server.py"
    server.write_text(SERVER)
    app_port = free_port()
    monkeypatch.setattr(launcher, "COMFY", tmp_path)
    monkeypatch.setattr(launcher, "STUDIO", tmp_path)
    monkeypatch.setattr(launcher, "engine_command", lambda cfg: [sys.executable, "-c", "raise SystemExit(3)"])
    monkeypatch.setattr(launcher, "app_command", lambda cfg: [sys.executable, str(server), str(app_port), "/api/health"])
    run = launcher.Launcher(dict(launcher.settings(), app_port=str(app_port), engine_port=str(free_port())))
    run.start()
    try:
        deadline = time.time() + 20
        seen = []
        while time.time() < deadline and "engine stopped" not in seen:
            seen.append(run.poll())
            time.sleep(0.2)
        assert seen.count("engine stopped") == 1
        assert run.poll() in ("", "app ready")   # said once, not every half second
        run.restart_engine()
        assert run.programs["engine"][0].pid != 0 and not run.engine_stopped
    finally:
        run.stop()


CHILD = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("mac_launcher", sys.argv[1])
launcher = importlib.util.module_from_spec(spec); spec.loader.exec_module(launcher)
server, here, app_port, engine_port = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
launcher.COMFY = launcher.STUDIO = launcher.Path(here)
launcher.engine_command = lambda cfg: [sys.executable, server, engine_port, "/system_stats"]
launcher.app_command = lambda cfg: [sys.executable, server, app_port, "/api/health"]
cfg = dict(launcher.settings(), app_port=app_port, engine_port=engine_port, open_browser="no")
sys.exit(launcher.run_child(launcher.Launcher(cfg)))
"""


@pytest.mark.skipif(sys.platform == "win32", reason="signals as a Mac has them")
def test_under_the_apps_program_it_reports_restarts_the_engine_and_stops(tmp_path):
    # What Yeufonic.swift relies on: "@@url" on standard output, SIGUSR1 restarts the engine,
    # SIGTERM stops the app and the engine and ends with 0.
    (tmp_path / "server.py").write_text(SERVER)
    (tmp_path / "child.py").write_text(CHILD)
    app_port, engine_port = free_port(), free_port()
    env = dict(os.environ, YEUFONIC_HOME=str(tmp_path / "support"), YEUFONIC_LOGS=str(tmp_path / "logs"))
    child = subprocess.Popen([sys.executable, str(tmp_path / "child.py"), str(MACOS / "launcher.py"),
                              str(tmp_path / "server.py"), str(tmp_path), str(app_port), str(engine_port)],
                             stdout=subprocess.PIPE, text=True, env=env)
    try:
        # Its own log lines are said too; the app's program reads only the "@@" ones.
        told = [child.stdout.readline().strip() for _ in range(3)]
        assert f"@@url http://127.0.0.1:{app_port}" in told, told
        log = tmp_path / "logs" / "launcher.log"
        deadline = time.time() + 20
        while time.time() < deadline and "The engine answered" not in (log.read_text() if log.exists() else ""):
            time.sleep(0.2)
        child.send_signal(signal.SIGUSR1)
        deadline = time.time() + 20
        while time.time() < deadline and "Restarting the engine." not in log.read_text():
            time.sleep(0.2)
        assert "Restarting the engine." in log.read_text()
        child.send_signal(signal.SIGTERM)
        assert child.wait(30) == 0
        assert log.read_text().rstrip().endswith("Stopped.")
    finally:
        if child.poll() is None:
            child.kill()


@pytest.mark.skipif(not shutil.which("ps"), reason="needs ps, as a Mac has")
def test_programs_left_by_a_killed_launcher_are_stopped_first(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    marker = tmp_path / "ComfyUI"
    monkeypatch.setattr(launcher, "COMFY", marker)
    (marker).mkdir()
    (marker / "main.py").write_text("import time\ntime.sleep(60)\n")
    leftover = subprocess.Popen([sys.executable, str(marker / "main.py")])
    stranger = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        launcher.RUNNING.parent.mkdir(parents=True)
        launcher.RUNNING.write_text(json.dumps({"engine": leftover.pid, "app": stranger.pid}))
        launcher.end_leftovers()
        assert leftover.wait(5) == -signal.SIGTERM
        assert stranger.poll() is None, "a process the launcher did not start was stopped"
        assert not launcher.RUNNING.exists()
    finally:
        for p in (leftover, stranger):
            p.kill()
            p.wait()


@pytest.mark.skipif(not shutil.which("ps"), reason="needs ps, as a Mac has")
def test_an_app_left_by_a_killed_launcher_is_not_taken_for_a_running_copy(monkeypatch, tmp_path):
    # Its app still answers on the port; only a live launcher makes it "already running".
    launcher = load_launcher(monkeypatch, tmp_path)
    launcher.RUNNING.parent.mkdir(parents=True)
    assert not launcher.launcher_running()                  # no record: nothing to go by
    (tmp_path / "launcher.py").write_text("import time\ntime.sleep(60)\n")
    alive = subprocess.Popen([sys.executable, str(tmp_path / "launcher.py")])
    gone = subprocess.Popen([sys.executable, "-c", "pass"])
    gone.wait()
    try:
        launcher.RUNNING.write_text(json.dumps({"launcher": alive.pid, "engine": 1, "app": 1}))
        assert launcher.launcher_running()
        launcher.RUNNING.write_text(json.dumps({"launcher": gone.pid, "engine": 1, "app": 1}))
        assert not launcher.launcher_running()
        launcher.RUNNING.write_text(json.dumps({"engine": 1, "app": 1}))   # written by an older launcher
        assert not launcher.launcher_running()
    finally:
        alive.kill()
        alive.wait()


def test_the_launcher_says_what_is_missing(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    run = launcher.Launcher(dict(launcher.settings(), app_port=str(free_port()), engine_port=str(free_port())))
    assert "engine is not set up" in run.problem()


# ---------------------------------------------------------------- the update notice

MANIFEST = {
    "latest": "0.0.12",
    "notes": "https://example.invalid/releases/v0.0.12",
    "installer": {"url": "https://example.invalid/Yeufonic-Setup-0.0.12.exe", "sha256": "abc"},
    "docker": "git pull && docker compose up -d --build",
}


@pytest.fixture
def on_a_mac(monkeypatch):
    monkeypatch.setattr(config, "VERSION", "0.0.10")
    monkeypatch.setattr(update, "STATE", dict(update._initial(), install="macos"))


def test_a_mac_is_never_sent_the_windows_installer(on_a_mac):
    answer = update._from_manifest(MANIFEST)
    assert answer["installer"] is None
    assert answer["notes"] == MANIFEST["notes"]


def test_a_mac_is_sent_the_disk_image_the_manifest_names(on_a_mac):
    answer = update._from_manifest(dict(MANIFEST, macos={"url": "https://example.invalid/Yeufonic-0.0.12.dmg",
                                                         "sha256": "def"}))
    assert answer["installer"].endswith(".dmg") and answer["sha256"] == "def"
    assert "Applications" in update.advice()
    assert update.state()["line"] is None


def test_a_mac_finds_the_disk_image_among_the_release_assets(on_a_mac):
    assets = [{"name": "Yeufonic-Setup-0.0.12.exe", "browser_download_url": "https://example.invalid/a.exe"},
              {"name": "Yeufonic-0.0.12.dmg", "browser_download_url": "https://example.invalid/a.dmg", "digest": "sha256:1"}]
    assert update._installer_from(assets) == ("https://example.invalid/a.dmg", "sha256:1")
    update.STATE["install"] = "windows"
    assert update._installer_from(assets)[0] == "https://example.invalid/a.exe"


def test_settings_ini_says_when_the_engine_frees_the_gpu(monkeypatch, tmp_path):
    launcher = load_launcher(monkeypatch, tmp_path)
    (tmp_path / "support").mkdir()
    (tmp_path / "support" / "settings.ini").write_text("[yue2]\nunload_when_idle = 0\n")
    assert launcher.app_env(launcher.settings())["UNLOAD_WHEN_IDLE"] == "0"
