"""The native Linux installer: checksum parity, .run self-extractor CLI, pre-flight checks, and launcher lifecycle."""
import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LINUX = ROOT / "linux"
SETUP = LINUX / "setup.sh"
SETUP_PS1 = ROOT / "windows" / "setup.ps1"

needs_linux = pytest.mark.skipif(sys.platform == "win32", reason="bash scripts")


def load_launcher(monkeypatch, home: Path):
    monkeypatch.setenv("YEUFONIC_HOME", str(home / "install"))
    monkeypatch.setenv("YEUFONIC_LOGS", str(home / "logs"))
    spec = importlib.util.spec_from_file_location("linux_launcher", LINUX / "launcher.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------- checksum parity

def _linux_models() -> dict:
    text = SETUP.read_text(encoding="utf-8")
    block = re.search(r"model_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    out = {}
    copies = "https://huggingface.co/pshields/yue2-mothersuperior-copies/resolve/main"
    for line in block.splitlines():
        folder, name, size, sha, url, _lyrics, *copy = line.split("|")
        out[name] = {
            "dir": folder,
            "size": int(size),
            "sha": sha,
            "url": url.replace("$HF", "https://huggingface.co"),
            "copy": copy[0].replace("$COPIES", copies) if copy else None,
        }
    return out


def _windows_models() -> dict:
    text = SETUP_PS1.read_text(encoding="utf-8")
    core = text.split("$ModelFiles = @(", 1)[1].split("\n)\n", 1)[0]
    pics = text.split("$PictureFiles = @(", 1)[1].split("\n)\n", 1)[0]
    soundfonts = text.split("$SoundFontFiles = @(", 1)[1].split("\n)\n", 1)[0]
    out = {}
    for block in (core, pics, soundfonts):
        for entry in re.findall(r"@\{(.*?Size = \d+) \}", block, re.S):
            name = re.search(r"File = '([^']+)'", entry).group(1)
            url = re.search(r"Url = [\"']([^\"']+)[\"']", entry).group(1).replace("$HF", "https://huggingface.co")
            copy = re.search(r"Copy = \"([^\"]+)\"", entry)
            out[name] = {
                "size": int(re.search(r"Size = (\d+)", entry).group(1)),
                "sha": re.search(r"Sha = '([0-9a-f]{64})'", entry).group(1),
                "url": url,
                "copy": copy.group(1).replace("$Copies", "https://huggingface.co/pshields/yue2-mothersuperior-copies/resolve/main").replace(
                    "$AssetCopies", "https://huggingface.co/pshields/yeufonic-assets/resolve/main"
                ) if copy else None,
            }
    return out


def test_linux_fetches_the_same_core_models_and_checksums_as_windows():
    linux, windows = _linux_models(), _windows_models()
    assert linux, "no models found in linux/setup.sh"
    for name, entry in linux.items():
        assert name in windows, f"{name} is in linux/setup.sh but not windows/setup.ps1"
        for key in ("size", "sha", "url", "copy"):
            assert entry[key] == windows[name][key], f"{name}: {key} differs from windows/setup.ps1"


def test_linux_fetches_the_same_nvidia_picture_models_and_soundfonts_as_windows():
    text = SETUP.read_text(encoding="utf-8")
    windows = _windows_models()
    pic_block = re.search(r"picture_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    for line in pic_block.splitlines():
        _dir, name, size, sha, url = line.split("|")
        assert windows[name] == {
            "size": int(size),
            "sha": sha,
            "url": url.replace("$HF", "https://huggingface.co"),
            "copy": None,
        }
    sf_block = re.search(r"soundfont_list\(\) \{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
    asset_copies = "https://huggingface.co/pshields/yeufonic-assets/resolve/main"
    for line in sf_block.splitlines():
        name, size, sha, url, *copy = line.split("|")
        assert windows[name] == {
            "size": int(size),
            "sha": sha,
            "url": url,
            "copy": copy[0].replace("$ASSET_COPIES", asset_copies) if copy else None,
        }


def test_linux_pins_the_same_engine_trainer_and_rvc_commits():
    linux = SETUP.read_text(encoding="utf-8")
    ps1 = SETUP_PS1.read_text(encoding="utf-8")
    engine_df = (ROOT / "engine" / "Dockerfile").read_text(encoding="utf-8")
    voice_df = (ROOT / "voice" / "Dockerfile").read_text(encoding="utf-8")
    comfy = re.search(r"^COMFY_COMMIT=([0-9a-f]{40})$", linux, re.M).group(1)
    trainer = re.search(r"^TRAINER_COMMIT=([0-9a-f]{40})$", linux, re.M).group(1)
    rvc = re.search(r"^RVC_COMMIT=([0-9a-f]{40})$", linux, re.M).group(1)
    assert f"ComfyCommit       = '{comfy}'" in ps1
    assert f"Yue2TrainerCommit = '{trainer}'" in ps1
    assert f"RvcCommit         = '{rvc}'" in ps1
    assert f"ARG COMFYUI_REF={comfy}" in engine_df
    assert f"ARG YUE2_TRAINER_REF={trainer}" in engine_df
    assert f"ARG RVC_COMMIT={rvc}" in voice_df


def test_linux_fetches_the_same_applio_voice_files_as_windows():
    text = SETUP.read_text(encoding="utf-8")
    ps1 = SETUP_PS1.read_text(encoding="utf-8")
    hosts = {"$APPLIO_HF": "https://huggingface.co/IAHispano/Applio/resolve/main/Resources",
             "$PYMSS_HF": "https://huggingface.co/baicai1145/pymss/resolve/main/vocal/vocal_extraction",
             "$VOICE_COPIES": "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main"}

    def expand(url: str) -> str:
        for k, v in hosts.items():
            url = url.replace(k, v)
        return url

    for sh_fn, ps_var in (("voice_list", "VoiceFiles"), ("voice_refinegan_list", "VoiceRefineGANFiles")):
        block = re.search(rf"{sh_fn}\(\) \{{\n  cat <<LIST\n(.*?)\nLIST", text, re.S).group(1)
        lin = {}
        for line in block.splitlines():
            folder, name, size, sha, url, copy = line.split("|")
            lin[f"{folder}/{name}"] = (int(size), sha, expand(url), expand(copy) if copy else None)
        win_block = ps1.split(f"${ps_var} = @(", 1)[1].split("\n)\n", 1)[0]
        win = {}
        for entry in re.findall(r"@\{(.*?Size = \d+) \}", win_block, re.S):
            folder = re.search(r"Dir = '([^']*)'", entry).group(1).replace("\\", "/")
            name = re.search(r"File = '([^']+)'", entry).group(1)
            copy_m = re.search(r'Copy = "([^"]+)"', entry)
            win[f"{folder}/{name}"] = (
                int(re.search(r"Size = (\d+)", entry).group(1)),
                re.search(r"Sha = '([0-9a-f]{64})'", entry).group(1),
                re.search(r'Url = "([^"]+)"', entry).group(1).replace("$ApplioHF", hosts["$APPLIO_HF"]).replace(
                    "$PymssHF", hosts["$PYMSS_HF"]),
                copy_m.group(1).replace("$VoiceCopies", hosts["$VOICE_COPIES"]) if copy_m else None,
            )
        assert lin == win


# --------------------------------------------------------------- .run packaging

@needs_linux
def test_build_run_supports_help_version_extract_only_and_checksum(tmp_path):
    out = tmp_path / "dist"
    res = subprocess.run(
        ["bash", str(LINUX / "build.sh")],
        env={**os.environ, "OUT": str(out), "VERSION": "0.0.99"},
        capture_output=True,
        text=True,
        check=True,
    )
    run_file = out / "yeufonic-0.0.99-linux-x86_64.run"
    assert run_file.is_file() and os.access(run_file, os.X_OK)
    assert (out / "yeufonic-0.0.99-linux-x86_64.run.sha256").is_file()

    ver = subprocess.run([str(run_file), "--version"], capture_output=True, text=True, check=True)
    assert "0.0.99" in ver.stdout

    hlp = subprocess.run([str(run_file), "--help"], capture_output=True, text=True, check=True)
    for flag in ("--install-dir", "--extract-only", "--no-desktop", "--force-downloads", "--check-only", "--skip-models"):
        assert flag in hlp.stdout

    extracted = tmp_path / "unpacked"
    ext = subprocess.run([str(run_file), "--extract-only", str(extracted)], capture_output=True, text=True, check=True)
    assert (extracted / "install.sh").is_file()
    assert (extracted / "setup.sh").is_file()
    assert (extracted / "launcher.py").is_file()
    assert (extracted / "studio" / "VERSION").read_text(encoding="utf-8").strip() == "0.0.99"
    assert not (extracted / "studio" / "app" / ".branch").exists()

    # A corrupted payload must be rejected before extraction.
    bad = tmp_path / "corrupt.run"
    data = bytearray(run_file.read_bytes())
    data[-1] ^= 0xFF
    bad.write_bytes(bytes(data))
    bad.chmod(0o755)
    fail = subprocess.run([str(bad), "--extract-only", str(tmp_path / "nope")], capture_output=True, text=True)
    assert fail.returncode != 0
    assert "checksum mismatch" in fail.stderr.lower()


@pytest.mark.parametrize("script", ["linux/build.sh", "linux/install.sh", "macos/build.sh", "windows/build.sh"])
def test_no_install_carries_the_builders_branch(script):
    """A marker left in the folder it was built from named that branch in About, on everybody's install."""
    copies = [ln for ln in (LINUX.parent / script).read_text(encoding="utf-8").splitlines() if "-cf - app |" in ln]
    assert len(copies) == 1 and "--exclude='.branch'" in copies[0] and "--exclude='BRANCH'" in copies[0]


# --------------------------------------------------------------- setup.sh checks

def _fake_linux(tmp_path: Path, arch="x86_64", glibc="2.39", gpu="RTX 4070, 16384, 580.10, 8.9",
                has_libcuda=True, has_smi=True) -> dict:
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    tools = {
        "uname": f'[ "$1" = -m ] && echo {arch} || echo Linux',
        "ldd": f'echo "ldd (GNU libc) {glibc}"',
        "curl": "exit 0",
        "ldconfig": (
            'echo "libcuda.so.1 => /usr/lib/libcuda.so.1"\n'
            'echo "libgomp.so.1 => /usr/lib/libgomp.so.1"\n'
            'echo "libGL.so.1 => /usr/lib/libGL.so.1"\n'
            'echo "libglib-2.0.so.0 => /usr/lib/libglib-2.0.so.0"'
        ) if has_libcuda else 'echo "libgomp.so.1 => /usr/lib/libgomp.so.1"',
        "df": 'echo "Filesystem 1024-blocks Used Available Capacity Mounted"\necho "/dev/sda1 200000000 50000000 150000000 25% /"',
    }
    if has_smi:
        tools["nvidia-smi"] = f'echo "{gpu}"'
    for name, body in tools.items():
        p = bin_dir / name
        p.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        p.chmod(0o755)
    return {**os.environ, "PATH": f"{bin_dir}:/usr/bin:/bin"}


@needs_linux
def test_check_only_passes_on_suitable_linux_and_warns_on_cu128_driver(tmp_path):
    env = _fake_linux(tmp_path, gpu="RTX 4070, 16384, 550.54, 8.9")
    res = subprocess.run(
        ["bash", str(SETUP), "--install-dir", str(tmp_path / "inst"), "--check-only"],
        env=env,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert "cu128" in res.stdout
    assert "This machine is suitable." in res.stdout


@needs_linux
def test_check_only_rejects_old_glibc_or_old_gpu(tmp_path):
    env_glibc = _fake_linux(tmp_path / "a", glibc="2.17")
    r1 = subprocess.run(
        ["bash", str(SETUP), "--install-dir", str(tmp_path / "inst1"), "--check-only"],
        env=env_glibc,
        capture_output=True,
        text=True,
    )
    assert r1.returncode != 0
    assert "glibc 2.17" in r1.stdout

    env_gpu = _fake_linux(tmp_path / "b", gpu="GTX 1080, 8192, 580.10, 6.1")
    r2 = subprocess.run(
        ["bash", str(SETUP), "--install-dir", str(tmp_path / "inst2"), "--check-only"],
        env=env_gpu,
        capture_output=True,
        text=True,
    )
    assert r2.returncode != 0
    assert "compute 6.1" in r2.stdout


@needs_linux
def test_a_6_gb_card_runs_comfyui_only_with_the_low_vram_preset(tmp_path):
    def check(name, *extra):
        env = _fake_linux(tmp_path / name, gpu="RTX 3050, 6144, 580.10, 8.6")
        return subprocess.run(["bash", str(SETUP), "--install-dir", str(tmp_path / name / "inst"), "--check-only",
                               "--engine", "comfyui", *extra], env=env, capture_output=True, text=True)
    plain = check("plain")
    assert plain.returncode != 0 and "6 GB with --low-vram" in plain.stdout
    low = check("low", "--low-vram")
    assert low.returncode == 0, low.stdout + low.stderr
    assert "below the 8 GB ComfyUI is made for" in low.stdout


def _settings_block(tmp_path, ini_text, script):
    """setup.sh's settings.ini helpers and presets, run on a settings.ini of our own."""
    text = SETUP.read_text(encoding="utf-8")
    pick = lambda start: text[text.index(start):text.index("\n}\n", text.index(start)) + 3]
    ini = tmp_path / "settings.ini"
    ini.write_text(ini_text, encoding="utf-8")
    low = text[text.index('  if [ "$LOW_VRAM" -ne 0 ]; then'):]
    low = low[:low.index("\n  fi\n") + 6]
    body = "\n".join(["set -euo pipefail", f"INI={ini}", pick("ini_value() {"), pick("ini_set() {"),
                      pick("strip_switches() {"), pick("cpp_args_for() {"), "low_vram() {", low, "}", script])
    res = subprocess.run(["bash", "-c", body], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    return res.stdout, ini.read_text(encoding="utf-8")


@needs_linux
def test_the_presets_change_only_their_own_switches(tmp_path):
    out, _ = _settings_block(tmp_path, "[yue2]\ncpp_engine_args = --no-fa --max-seq 8192 --vae-core=256\n",
                             'echo "[$(cpp_args_for q8)] [$(cpp_args_for q6)] [$(cpp_args_for q5)]"')
    assert out.strip() == "[--no-fa] [--no-fa --max-seq 12288] [--no-fa --max-seq 8192 --vae-core 256]"
    # The ComfyUI preset adds --lowvram (and no --reserve-vram), and taken out again restores what it changed.
    _, on = _settings_block(tmp_path, "[yue2]\nengine_args = --default-device 1\nunload_when_idle = auto\n",
                            "LOW_VRAM=1 low_vram")
    assert "engine_args = --default-device 1 --lowvram" in on and "reserve" not in on
    assert "unload_when_idle = 1" in on and "stems_on_gpu = 0" in on and "low_vram = 1" in on
    _, off = _settings_block(tmp_path, on, "LOW_VRAM=-1 low_vram")
    assert "engine_args = --default-device 1\n" in off and "unload_when_idle = auto" in off
    assert "stems_on_gpu = 1" in off and "low_vram = 0" in off
    # An install from the earlier preset, which wrote --reserve-vram 1.0 and did not record itself, is cleaned too.
    _, old = _settings_block(tmp_path, "[yue2]\nengine_args = --lowvram --reserve-vram 1.0\nunload_when_idle = 1\n",
                             "LOW_VRAM=-1 low_vram")
    assert "engine_args = \n" in old or "engine_args =\n" in old
    assert "unload_when_idle = auto" in old
    # Neither asked for: nothing is touched.
    _, same = _settings_block(tmp_path, on, "LOW_VRAM=0 low_vram")
    assert same == on


# --------------------------------------------------------------- launcher

def test_launcher_sets_cuda12_libs_no_proxy_and_linux_install_kind(tmp_path, monkeypatch):
    mod = load_launcher(monkeypatch, tmp_path)
    cfg = mod.settings()
    e_env = mod.engine_env(cfg)
    a_env = mod.app_env(cfg)
    assert e_env["CUDA12_LIBS"] == str(mod.CUDA12_LIBS)
    assert a_env["YEUFONIC_INSTALL"] == "linux"
    assert "127.0.0.1" in a_env["NO_PROXY"] and "localhost" in a_env["no_proxy"]
    assert str(mod.TOOLS) in a_env["PATH"].split(os.pathsep)


def test_launcher_reads_settings_ini_ports_and_model(tmp_path, monkeypatch):
    mod = load_launcher(monkeypatch, tmp_path)
    mod.HOME_DIR.mkdir(parents=True, exist_ok=True)
    (mod.HOME_DIR / "settings.ini").write_text(
        "[yue2]\napp_port = 8095\nengine_port = 8195\nmodel = int8\nopen_browser = no\n",
        encoding="utf-8",
    )
    cfg = mod.settings()
    assert cfg["app_port"] == "8095"
    assert cfg["engine_port"] == "8195"
    assert cfg["model"] == "int8"
    assert mod.app_env(cfg)["YUE2_CHECKPOINT"] == "int8"


@needs_linux
def test_get_verified_skips_present_files_and_honors_force_downloads(tmp_path):
    """Existing models/LoRAs are skipped by default (with one-time checksum if .sha256ok is absent),
    and re-downloaded when FORCE_DOWNLOADS=1."""
    import hashlib

    src = tmp_path / "server_file.bin"
    payload = b"hello yeufonic model bytes" * 100
    src.write_bytes(payload)
    sha = hashlib.sha256(payload).hexdigest()
    size = len(payload)

    # Extract only the helper definitions from setup.sh (up to the system check section).
    setup_text = SETUP.read_text(encoding="utf-8")
    helpers = setup_text.split("# ------------------------------------------------------------------- helpers", 1)[1]
    helpers = helpers.split("# -------------------------------------------------------------- system check", 1)[0]

    harness = tmp_path / "harness.sh"
    harness.write_text(
        f"#!/bin/bash\nset -euo pipefail\n"
        f"IS_TTY=0\nCHECK_ONLY=1\nLOGS={tmp_path}\nSTATE={tmp_path}\nDOWNLOADS={tmp_path}\n"
        f"FORCE_DOWNLOADS=${{FORCE_DOWNLOADS:-0}}\nexec 3>&1 4>&2\n"
        f"{helpers}\n"
        f'get_verified "$@"\n',
        encoding="utf-8",
    )
    harness.chmod(0o755)
    fakebin = tmp_path / "fakebin"
    fakebin.mkdir()
    fake_curl = fakebin / "curl"
    fake_curl.write_text(
        "#!/bin/sh\n"
        "out=''\n"
        "url=''\n"
        "while [ $# -gt 0 ]; do\n"
        "  case \"$1\" in\n"
        "    -o) out=\"$2\"; shift 2 ;;\n"
        "    -C|--retry) shift 2 ;;\n"
        "    -*) shift ;;\n"
        "    *) url=\"$1\"; shift ;;\n"
        "  esac\n"
        "done\n"
        "cp \"${url#file://}\" \"$out\"\n",
        encoding="utf-8",
    )
    fake_curl.chmod(0o755)
    base_env = {**os.environ, "PATH": f"{fakebin}:{os.environ.get('PATH', '/usr/bin:/bin')}"}

    dest = tmp_path / "dest.bin"
    url = f"file://{src}"

    # 1. Fresh download works and writes .sha256ok
    r1 = subprocess.run([str(harness), url, str(dest), str(size), sha, "", "[1/1]"], env=base_env, capture_output=True, text=True, check=True)
    assert "Downloading dest.bin" in r1.stdout
    assert dest.read_bytes() == payload
    assert (tmp_path / "dest.bin.sha256ok").is_file()

    # 2. Second run skips immediately without downloading
    r2 = subprocess.run([str(harness), url, str(dest), str(size), sha, "", "[1/1]"], env=base_env, capture_output=True, text=True, check=True)
    assert "already present, skipping" in r2.stdout
    assert "Downloading" not in r2.stdout

    # 3. Existing file without .sha256ok (e.g. copied from Docker) verifies once and skips downloading
    (tmp_path / "dest.bin.sha256ok").unlink()
    r3 = subprocess.run([str(harness), url, str(dest), str(size), sha, "", "[1/1]"], env=base_env, capture_output=True, text=True, check=True)
    assert "already present, verifying checksum" in r3.stdout
    assert "Downloading" not in r3.stdout
    assert (tmp_path / "dest.bin.sha256ok").is_file()

    # 4. KeepIfPresent=1 (style LoRAs) skips even a modified user file when FORCE_DOWNLOADS=0
    dest.write_bytes(b"custom user lora")
    (tmp_path / "dest.bin.sha256ok").unlink()
    r4 = subprocess.run([str(harness), url, str(dest), str(size), sha, "", "[1/1]", "1"], env=base_env, capture_output=True, text=True, check=True)
    assert "already present, skipping" in r4.stdout
    assert dest.read_bytes() == b"custom user lora"

    # 5. FORCE_DOWNLOADS=1 re-downloads even when present
    r5 = subprocess.run(
        [str(harness), url, str(dest), str(size), sha, "", "[1/1]", "1"],
        env={**base_env, "FORCE_DOWNLOADS": "1"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Downloading dest.bin" in r5.stdout
    assert dest.read_bytes() == payload


@needs_linux
def test_interactive_prompts_display_prompt_on_tty_and_record_answers(tmp_path):
    """ask_yes_no must write its prompt visibly to the TTY and set the variable to yes/no (not swallow it in $())."""
    import pty
    import select

    setup_text = SETUP.read_text(encoding="utf-8")
    m = re.search(r"ask_yes_no\(\) \{.*?\n\}", setup_text, re.S)
    assert m, "ask_yes_no not found in linux/setup.sh"

    script = tmp_path / "ask.sh"
    script.write_text(
        f"#!/bin/bash\nset -euo pipefail\nCHECK_ONLY=1\nLOGS={tmp_path}\n"
        f"log_line() {{ :; }}\n"
        f"say() {{ printf '%s\\n' \"$*\"; }}\n"
        f"{m.group(0)}\n"
        f"PICTURES=''; LORAS=''\n"
        f"say 'Take pictures drawn on this PC (optional)'\n"
        f"ask_yes_no PICTURES 'Set up local take pictures?'\n"
        f"say 'Style LoRAs (optional)'\n"
        f"ask_yes_no LORAS 'Fetch the style LoRAs?'\n"
        f"echo \"GOT_PICTURES=$PICTURES GOT_LORAS=$LORAS\"\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    master, slave = pty.openpty()
    proc = subprocess.Popen([str(script)], stdin=slave, stdout=slave, stderr=slave, close_fds=True)
    os.close(slave)
    out = bytearray()
    answers = [b"y\n", b"n\n"]
    sent = 0
    deadline = time.time() + 5
    while time.time() < deadline:
        r, _, _ = select.select([master], [], [], 0.1)
        if r:
            try:
                chunk = os.read(master, 4096)
                if not chunk:
                    break
                out.extend(chunk)
                text = out.decode("utf-8", errors="replace")
                if sent == 0 and "Set up local take pictures? [y/N] " in text:
                    os.write(master, answers[0])
                    sent = 1
                elif sent == 1 and "Fetch the style LoRAs? [y/N] " in text:
                    os.write(master, answers[1])
                    sent = 2
            except OSError:
                break
        elif proc.poll() is not None:
            break
    os.close(master)
    rc = proc.wait(timeout=5)
    text = out.decode("utf-8", errors="replace")
    assert rc == 0, text
    assert "Set up local take pictures? [y/N] " in text
    assert "Fetch the style LoRAs? [y/N] " in text
    assert "GOT_PICTURES=yes GOT_LORAS=no" in text


@needs_linux
def test_port_taken_detects_listening_and_free_ports_instantly(tmp_path):
    """port_taken reads /proc/net/tcp{,6} directly — instant, no hang, and does not touch FD 3."""
    import socket

    setup_text = SETUP.read_text(encoding="utf-8")
    m = re.search(r"port_taken\(\) \{.*?\n\}", setup_text, re.S)
    assert m, "port_taken not found in linux/setup.sh"

    script = tmp_path / "pt.sh"
    script.write_text(f"#!/bin/bash\nset -euo pipefail\n{m.group(0)}\nport_taken \"$1\"\n", encoding="utf-8")
    script.chmod(0o755)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        busy_port = srv.getsockname()[1]
        r_busy = subprocess.run([str(script), str(busy_port)], timeout=2)
        assert r_busy.returncode == 0
    r_free = subprocess.run([str(script), str(busy_port)], timeout=2)
    assert r_free.returncode != 0


def test_phase1_build_scripts_match_pinned_versions_and_workflows():
    fs_linux = (LINUX / "build-fluidsynth.sh").read_text(encoding="utf-8")
    fs_macos = (ROOT / "macos" / "build-fluidsynth.sh").read_text(encoding="utf-8")
    for var in ("FLUIDSYNTH_VERSION", "FLUIDSYNTH_SHA", "SNDFILE_VERSION", "SNDFILE_SHA"):
        m_l = re.search(rf"^{var}=(\S+)$", fs_linux, re.M)
        m_m = re.search(rf"^{var}=(\S+)$", fs_macos, re.M)
        assert m_l and m_m and m_l.group(1) == m_m.group(1), f"{var} differs between Linux and macOS FluidSynth builds"

    cpp_linux = (LINUX / "build-cpp.sh").read_text(encoding="utf-8")
    assert "engine-cpp/Dockerfile" in cpp_linux
    assert "engine-pictures/Dockerfile" in cpp_linux
    assert "CMAKE_INSTALL_RPATH=$ORIGIN" in cpp_linux
    assert "check_glibc_floor" in cpp_linux
    assert (ROOT / ".github" / "workflows" / "fluidsynth-linux.yml").is_file()
    assert (ROOT / ".github" / "workflows" / "engine-cpp-linux.yml").is_file()

    # Both Phase 1 pre-releases must be pinned in linux/setup.sh with URL, 64-hex SHA-256, and byte size.
    setup = SETUP.read_text(encoding="utf-8")
    for prefix in ("FLUIDSYNTH", "CPP"):
        url_m = re.search(rf'^{prefix}_URL="\$\{{YEUFONIC_{prefix}_URL:-(https://github\.com/yeufonic/yeufonic/releases/download/[^"]+\.tar\.gz)\}}"$', setup, re.M)
        sha_m = re.search(rf'^{prefix}_SHA="\$\{{YEUFONIC_{prefix}_SHA:-([0-9a-f]{{64}})\}}"$', setup, re.M)
        size_m = re.search(rf'^{prefix}_SIZE="\$\{{YEUFONIC_{prefix}_SIZE:-([0-9]+)\}}"$', setup, re.M)
        assert url_m, f"{prefix}_URL is not pinned in linux/setup.sh"
        assert sha_m, f"{prefix}_SHA is not pinned in linux/setup.sh"
        assert size_m and int(size_m.group(1)) > 0, f"{prefix}_SIZE is not pinned in linux/setup.sh"


def test_launcher_cpp_env_prepends_bundled_cuda_dir_and_preserves_existing_ld_library_path(tmp_path, monkeypatch):
    monkeypatch.setenv("LD_LIBRARY_PATH", "/usr/lib/wsl/lib")
    mod = load_launcher(monkeypatch, tmp_path)
    env = mod._cpp_env()
    parts = env["LD_LIBRARY_PATH"].split(os.pathsep)
    assert parts[0] == str(mod.CPP / "yue2cpp")
    assert "/usr/lib/wsl/lib" in parts
    assert "127.0.0.1" in env["NO_PROXY"] and "localhost" in env["no_proxy"]


@needs_linux
def test_reconfigure_allows_switching_engine_interactively_with_saved_defaults(tmp_path):
    """Running setup.sh --reconfigure on a TTY re-asks engine & model with current settings pre-selected."""
    import pty
    import select

    inst = tmp_path / "inst"
    state = inst / "state"
    state.mkdir(parents=True)
    (state / "engine").write_text("comfyui\n", encoding="utf-8")
    (state / "model").write_text("bf16\n", encoding="utf-8")
    (state / "lyrics").write_text("yes\n", encoding="utf-8")
    (state / "pictures").write_text("no\n", encoding="utf-8")
    (state / "loras").write_text("yes\n", encoding="utf-8")
    (state / "voices").write_text("no\n", encoding="utf-8")

    env = _fake_linux(tmp_path)
    # Provide a fake CPP_URL so yue2cpp is selectable during pre-flight; stop right after prompts via bad network?
    # Better: pass --skip-models and fake curl failing on network so it stops cleanly right after saving state/ choices.
    (tmp_path / "fakebin" / "curl").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    env["YEUFONIC_CPP_URL"] = "https://example.invalid/yue2cpp-linux-test.tar.gz"

    master, slave = pty.openpty()
    proc = subprocess.Popen(
        ["bash", str(SETUP), "--install-dir", str(inst), "--reconfigure", "--skip-models"],
        env=env,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
    )
    os.close(slave)
    out = bytearray()
    prompts = [
        ("Choose engine (1 or 2) [1]: ", b"2\n"),          # switch comfyui -> yue2cpp
        ("Choose yue2.cpp model (1-4) [1]: ", b"4\n"),     # pick bf16
        ("Include local Gemma 4? [Y/n] ", b"\n"),          # keep yes
        ("Set up local take pictures? [y/N] ", b"\n"),     # keep saved 'no' (shown as [y/N]!)
        ("Fetch the style LoRAs? [Y/n] ", b"\n"),          # keep saved 'yes' (shown as [Y/n]!)
        ("Set up recorded voices? [y/N] ", b"\n"),         # keep saved 'no'
    ]
    step = 0
    deadline = time.time() + 10
    while time.time() < deadline:
        r, _, _ = select.select([master], [], [], 0.1)
        if r:
            try:
                chunk = os.read(master, 4096)
                if not chunk:
                    break
                out.extend(chunk)
                text = out.decode("utf-8", errors="replace")
                while step < len(prompts) and prompts[step][0] in text:
                    os.write(master, prompts[step][1])
                    step += 1
            except OSError:
                break
        elif proc.poll() is not None:
            break
    os.close(master)
    proc.wait(timeout=5)
    text = out.decode("utf-8", errors="replace")
    assert step == len(prompts), f"stopped at prompt {step}:\n{text}"
    assert "Engine: yue2cpp" in text
    assert "yue2.cpp model: bf16" in text
    assert "Local lyric drafts (Gemma): yes" in text
    assert "Take pictures: no" in text
    assert "Style LoRAs: yes" in text
    assert "Recorded voices: no" in text
    # Because the run stopped before completing setup, previously saved state/ must remain untouched.
    assert (state / "engine").read_text(encoding="utf-8").strip() == "comfyui"


@needs_linux
def test_picture_model_selection_rejects_fibo2_on_yue2cpp_and_interactive_menu_selects_fibo2(tmp_path):
    """FIBO 2.0 is rejected on yue2.cpp, offered on ComfyUI (1=4b, 2=fibo2), and not locked in if aborted."""
    import pty
    import select

    env = _fake_linux(tmp_path)
    inst = tmp_path / "inst"
    r_bad = subprocess.run(
        ["bash", str(SETUP), "--install-dir", str(inst), "--engine", "yue2cpp", "--picture-model", "fibo2", "--check-only"],
        env=env,
        capture_output=True,
        text=True,
    )
    assert r_bad.returncode != 0
    assert "ComfyUI" in r_bad.stdout

    # Interactive ComfyUI menu offers 4B (1) or FIBO 2.0 (2); aborting before completion must not lock in state/.
    (tmp_path / "fakebin" / "curl").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    master, slave = pty.openpty()
    proc = subprocess.Popen(
        ["bash", str(SETUP), "--install-dir", str(inst), "--reconfigure"],
        env=env,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
    )
    os.close(slave)
    out = bytearray()
    prompts = [
        ("Choose engine (1 or 2) [1]: ", b"1\n"),
        ("Choose YuE2 model (1 or 2) [1]: ", b"1\n"),
        ("Set up music videos? [y/N] ", b"n\n"),
        ("Include local Gemma 4? [Y/n] ", b"y\n"),
        ("Set up local take pictures? [Y/n] ", b"y\n"),
        ("Choose picture model (1 or 2) [1]: ", b"2\n"),
        ("Fetch the style LoRAs? [Y/n] ", b"n\n"),
        ("Set up recorded voices? [Y/n] ", b"n\n"),
    ]
    step = 0
    deadline = time.time() + 10
    while time.time() < deadline:
        r, _, _ = select.select([master], [], [], 0.1)
        if r:
            try:
                chunk = os.read(master, 4096)
                if not chunk:
                    break
                out.extend(chunk)
                text = out.decode("utf-8", errors="replace")
                while step < len(prompts) and prompts[step][0] in text:
                    os.write(master, prompts[step][1])
                    step += 1
            except OSError:
                break
        elif proc.poll() is not None:
            break
    os.close(master)
    proc.wait(timeout=5)
    text = out.decode("utf-8", errors="replace")
    assert step == len(prompts), f"stopped at prompt {step}:\n{text}"
    assert "Take-picture model: fibo2" in text
    assert not (inst / "state" / "picture-model").exists()


@needs_linux
def test_picture_model_selection_supports_flux3_on_yue2cpp_and_matches_windows_checksums(tmp_path):
    """FLUX 3 klein GGUFs are rejected on ComfyUI, offered on yue2.cpp (1=4b, 2=flux3), and match setup.ps1 checksums."""
    import pty
    import select

    # Checksum parity between linux/setup.sh and windows/setup.ps1
    linux_text = SETUP.read_text(encoding="utf-8")
    ps1_text = SETUP_PS1.read_text(encoding="utf-8")
    flux3_block = re.search(r"picture_flux3_cpp_models\(\) \{\n(.*?)\n\}", linux_text, re.S).group(1)
    for line in flux3_block.splitlines():
        line = line.strip()
        if not line.startswith('echo "'):
            continue
        _dir, name, size, sha, _url = line[len('echo "'):-1].split("|")
        assert f"File = '{name}'" in ps1_text
        assert f"Sha = '{sha}'" in ps1_text
        assert f"Size = {size}" in ps1_text

    env = _fake_linux(tmp_path)
    inst = tmp_path / "inst"
    r_bad = subprocess.run(
        ["bash", str(SETUP), "--install-dir", str(inst), "--engine", "comfyui", "--picture-model", "flux3", "--check-only"],
        env=env,
        capture_output=True,
        text=True,
    )
    assert r_bad.returncode != 0
    assert "yue2.cpp" in r_bad.stdout

    # Interactive yue2.cpp menu offers 4B (1) or FLUX 3 klein (2); aborting before completion must not lock in state/.
    (tmp_path / "fakebin" / "curl").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    master, slave = pty.openpty()
    proc = subprocess.Popen(
        ["bash", str(SETUP), "--install-dir", str(inst), "--reconfigure"],
        env=env,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
    )
    os.close(slave)
    out = bytearray()
    prompts = [
        ("Choose engine (1 or 2) [1]: ", b"2\n"),
        ("Choose yue2.cpp model (1-4) [1]: ", b"1\n"),
        ("Include local Gemma 4? [Y/n] ", b"y\n"),
        ("Set up local take pictures? [Y/n] ", b"y\n"),
        ("Choose picture model (1 or 2) [1]: ", b"2\n"),
        ("Fetch the style LoRAs? [Y/n] ", b"n\n"),
        ("Set up recorded voices? [Y/n] ", b"n\n"),
    ]
    step = 0
    deadline = time.time() + 10
    while time.time() < deadline:
        r, _, _ = select.select([master], [], [], 0.1)
        if r:
            try:
                chunk = os.read(master, 4096)
                if not chunk:
                    break
                out.extend(chunk)
                text = out.decode("utf-8", errors="replace")
                while step < len(prompts) and prompts[step][0] in text:
                    os.write(master, prompts[step][1])
                    step += 1
            except OSError:
                break
        elif proc.poll() is not None:
            break
    os.close(master)
    proc.wait(timeout=5)
    text = out.decode("utf-8", errors="replace")
    assert step == len(prompts), f"stopped at prompt {step}:\n{text}"
    assert "Take-picture model: flux3" in text
    assert not (inst / "state" / "picture-model").exists()


@needs_linux
def test_install_and_setup_detect_existing_custom_install_dir_without_flag(tmp_path):
    """When installed into a custom folder (e.g. ~/yeufonic-native), running install.sh or setup.sh
    without --install-dir must follow the existing ~/.local/bin/yeufonic symlink (or setup.sh's own
    install directory) instead of silently creating a second install at ~/.local/share/yeufonic."""
    env = _fake_linux(tmp_path)
    home = tmp_path / "home"
    custom = home / "yeufonic-native"
    (custom / "bin").mkdir(parents=True)
    (custom / "studio").mkdir(parents=True)
    (custom / "bin" / "yeufonic").write_text("#!/bin/bash\n", encoding="utf-8")
    (custom / "bin" / "yeufonic").chmod(0o755)
    (home / ".local" / "bin").mkdir(parents=True)
    (home / ".local" / "bin" / "yeufonic").symlink_to(custom / "bin" / "yeufonic")
    env["HOME"] = str(home)
    env.pop("YEUFONIC_HOME", None)

    # 1. install.sh --check-only without --install-dir follows ~/.local/bin/yeufonic -> ~/yeufonic-native
    r1 = subprocess.run(
        ["bash", str(LINUX / "install.sh"), "--check-only"],
        env=env,
        capture_output=True,
        text=True,
    )
    assert str(custom) in r1.stdout, r1.stdout
    assert ".local/share/yeufonic" not in r1.stdout

    # 2. Running <custom>/setup.sh directly without --install-dir targets <custom> even without a symlink
    (home / ".local" / "bin" / "yeufonic").unlink()
    local_setup = custom / "setup.sh"
    local_setup.write_text(SETUP.read_text(encoding="utf-8"), encoding="utf-8")
    local_setup.chmod(0o755)
    r2 = subprocess.run(
        ["bash", str(local_setup), "--check-only"],
        env=env,
        capture_output=True,
        text=True,
    )
    assert str(custom) in r2.stdout, r2.stdout
    assert ".local/share/yeufonic" not in r2.stdout


@needs_linux
def test_yeufonic_start_detached_status_and_stop_lifecycle(tmp_path):
    """`yeufonic start -d` detaches, tracks PIDs, answers `status`, and `yeufonic stop` shuts down all children."""
    import shutil
    import socket

    # Find two free localhost ports.
    socks = []
    ports = []
    for _ in range(2):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 0))
        ports.append(s.getsockname()[1])
        socks.append(s)
    for s in socks:
        s.close()
    app_port, engine_port = ports

    home = tmp_path / "inst"
    (home / "bin").mkdir(parents=True)
    (home / "venv" / "bin").mkdir(parents=True)
    (home / "engine" / "venv" / "bin").mkdir(parents=True)
    (home / "engine" / "ComfyUI").mkdir(parents=True)
    (home / "studio").mkdir(parents=True)

    # Copy real launcher.py and bin/yeufonic into the isolated install dir.
    shutil.copy2(LINUX / "launcher.py", home / "launcher.py")
    shutil.copy2(LINUX / "yeufonic", home / "bin" / "yeufonic")
    (home / "bin" / "yeufonic").chmod(0o755)
    (home / "settings.ini").write_text(
        f"[yue2]\napp_port = {app_port}\nengine_port = {engine_port}\nopen_browser = no\n",
        encoding="utf-8",
    )

    # Fake ComfyUI main.py that answers /system_stats on engine_port and stays alive until SIGTERM.
    (home / "engine" / "ComfyUI" / "main.py").write_text(
        "import http.server, signal, sys\n"
        "port = int(sys.argv[sys.argv.index('--port') + 1])\n"
        "class H(http.server.BaseHTTPRequestHandler):\n"
        "    def do_GET(self):\n"
        "        self.send_response(200); self.end_headers(); self.wfile.write(b'{}')\n"
        "    def log_message(self, *a): pass\n"
        "srv = http.server.HTTPServer(('127.0.0.1', port), H)\n"
        "signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))\n"
        "srv.serve_forever()\n",
        encoding="utf-8",
    )

    # Fake app python wrapper: invokes real sys.executable for launcher.py, or runs a tiny /api/health server for uvicorn.
    fake_app_py = home / "venv" / "bin" / "python"
    fake_app_py.write_text(
        f"#!/bin/sh\n"
        f'if [ "$1" = "-m" ] && [ "$2" = "uvicorn" ]; then\n'
        f'  exec "{sys.executable}" -c "\n'
        f"import http.server, signal, sys\n"
        f"class H(http.server.BaseHTTPRequestHandler):\n"
        f"    def do_GET(self):\n"
        f"        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')\n"
        f"    def log_message(self, *a): pass\n"
        f"srv = http.server.HTTPServer(('127.0.0.1', {app_port}), H)\n"
        f"signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))\n"
        f'srv.serve_forever()" "$@"\n'
        f"fi\n"
        f'exec "{sys.executable}" "$@"\n',
        encoding="utf-8",
    )
    fake_app_py.chmod(0o755)
    os.symlink(sys.executable, home / "engine" / "venv" / "bin" / "python")

    cli = str(home / "bin" / "yeufonic")
    env = {**os.environ, "YEUFONIC_HOME": str(home), "YEUFONIC_LOGS": str(home / "logs")}
    try:
        r_start = subprocess.run([cli, "start", "-d", "--no-browser"], env=env, capture_output=True, text=True, timeout=15)
        assert r_start.returncode == 0, r_start.stdout + r_start.stderr
        assert "started in the background" in r_start.stdout
        assert "stop" in r_start.stdout

        # Wait up to 5s for both stub servers to answer /api/health and /system_stats.
        deadline = time.time() + 5
        st = None
        while time.time() < deadline:
            st = subprocess.run([cli, "status"], env=env, capture_output=True, text=True, timeout=5)
            if st.returncode == 0 and "(ready)" in st.stdout:
                break
            time.sleep(0.2)
        assert st is not None and st.returncode == 0, st.stdout + st.stderr
        assert "Yeufonic: running" in st.stdout
        assert "app:" in st.stdout and "ready" in st.stdout
        assert "engine:" in st.stdout and "ready" in st.stdout

        # Starting again while running must report already running and not spawn a second copy.
        r_dup = subprocess.run([cli, "start", "-d"], env=env, capture_output=True, text=True, timeout=10)
        assert r_dup.returncode == 0
        assert "already running" in r_dup.stdout

        # Record child PIDs before stopping to verify every single one terminates.
        running = json.loads((home / "state" / "running.json").read_text(encoding="utf-8"))
        pids = [int(p) for p in running.values()]
        assert len(pids) >= 3  # launcher + engine + app

        r_stop = subprocess.run([cli, "stop"], env=env, capture_output=True, text=True, timeout=20)
        assert r_stop.returncode == 0, r_stop.stdout + r_stop.stderr
        assert "Yeufonic is stopped." in r_stop.stdout
        assert not (home / "state" / "running.json").exists()

        # Every managed process must be gone (or a dead 'Z' zombie awaiting PID 1 in a container).
        for pid in pids:
            try:
                stat_text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
                state = stat_text.rsplit(")", 1)[1].split()[0]
                assert state == "Z", f"process {pid} is still alive (state={state})"
            except FileNotFoundError:
                pass
        for port in (app_port, engine_port):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                assert s.connect_ex(("127.0.0.1", port)) != 0, f"port {port} still listening after stop"

        # Status after stop reports stopped (exit code 3), and second stop reports not running.
        st_after = subprocess.run([cli, "status"], env=env, capture_output=True, text=True, timeout=5)
        assert st_after.returncode == 3
        assert "Yeufonic: stopped" in st_after.stdout
        r_stop2 = subprocess.run([cli, "stop"], env=env, capture_output=True, text=True, timeout=10)
        assert r_stop2.returncode == 0
        assert "not running" in r_stop2.stdout
    finally:
        # Ensure nothing leaks if an assertion fails mid-test.
        subprocess.run([cli, "stop"], env=env, capture_output=True, text=True, timeout=15)









def test_venvs_are_built_on_the_installs_own_python_and_a_broken_one_is_replaced():
    """A venv built on a Python found on the PATH (a conda one) broke when that Python was removed, and the next
    setup stopped to ask whether to replace it."""
    for script in (SETUP, SETUP.parent.parent / "macos" / "setup.sh"):
        text = script.read_text(encoding="utf-8")
        assert "export UV_PYTHON_PREFERENCE=only-managed" in text
        assert '"$UV" venv --python' not in text and text.count('"$UV" venv --clear --python') == 3


@needs_linux
def test_music_videos_bring_the_models_they_work_with_and_need_comfyui(tmp_path):
    """--videos turns on Gemma and FLUX.2 klein with it the first time, unless one is left out, and is refused on yue2.cpp."""
    env = _fake_linux(tmp_path)
    inst = tmp_path / "inst"
    state = inst / "state"
    state.mkdir(parents=True)
    for name, value in (("engine", "comfyui"), ("lyrics", "no"), ("pictures", "no")):
        (state / name).write_text(value + "\n", encoding="utf-8")

    def run(*args):
        res = subprocess.run(["bash", str(SETUP), "--install-dir", str(inst), "--check-only", *args],
                             env=env, capture_output=True, text=True)
        need = re.search(r"needed: about (\d+) GB", res.stdout)
        return res, res.stdout, int(need.group(1)) if need else 0

    _, plain, without = run()
    assert "Music videos: no" in plain and "Take pictures: no" in plain
    _, chosen, with_videos = run("--videos")
    assert "Music videos: yes" in chosen
    assert "Local lyric drafts (Gemma): yes" in chosen and "Take pictures: yes" in chosen
    assert 55 <= with_videos - without <= 57                 # 39.7 GB, Gemma's 8.1 and klein's 8.3
    _, external, _ = run("--videos", "--no-lyrics", "--no-pictures")
    assert "Music videos: yes" in external
    assert "Local lyric drafts (Gemma): no" in external and "Take pictures: no" in external

    # Chosen before: what was left out since stays out.
    (state / "videos").write_text("yes\n", encoding="utf-8")
    _, kept, _ = run()
    assert "Music videos: yes" in kept and "Take pictures: no" in kept

    refused, said, _ = run("--engine", "yue2cpp", "--videos")
    assert refused.returncode != 0 and "Music videos only run on the ComfyUI engine" in said
    _, switched, _ = run("--engine", "yue2cpp")
    assert "Music videos: no" in switched and "Music videos only run" not in switched
    assert (state / "videos").read_text(encoding="utf-8").strip() == "yes"


@needs_linux
def test_klein_comes_with_music_videos_when_pictures_use_another_model():
    """Another model may draw the take pictures, but klein draws a video's singer and scenes."""
    text = SETUP.read_text(encoding="utf-8")
    functions = "\n".join(re.search(rf"^{name}\(\) \{{\n.*?^\}}", text, re.S | re.M).group(0)
                          for name in ("picture_list", "video_list", "video_models"))

    def files(pictures, model):
        script = f"HF=h; VIDEO_COPIES=v; PICTURES={pictures}; PICTURE_MODEL={model}\n{functions}\nvideo_models\n"
        out = subprocess.run(["bash", "-euo", "pipefail", "-c", script], capture_output=True, text=True, check=True).stdout
        return [line.split("|")[1] for line in out.splitlines()]

    assert len(files("yes", "4b")) == len(files("no", "fibo2")) == 5
    assert files("yes", "fibo2")[5:] == ["flux-2-klein-4b-fp8.safetensors", "qwen_3_4b_fp4_flux2.safetensors"]
