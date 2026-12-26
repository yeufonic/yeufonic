"""Things in the Windows installer script that went wrong once and are cheap to keep from coming back."""
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parent.parent / "windows" / "installer.nsi").read_text(encoding="utf-8")


def test_the_model_size_choice_does_not_use_the_radio_button_macros():
    """NSIS's StartRadioButtons takes a variable holding the previously chosen section and unticks that
    section first. With it unset it unticked the core section on the first click anywhere on the
    components page, so nothing was installed and setup failed. The two sizes are handled in
    .onSelChange by hand, touching only those two sections."""
    assert "StartRadioButtons" not in SCRIPT
    assert "Function .onSelChange" in SCRIPT
    assert "Var ModelRadio" in SCRIPT


def test_the_component_choice_is_set_up_before_the_page_is_shown():
    start = SCRIPT.index("Function .onInit")
    init = SCRIPT[start:SCRIPT.index("\nFunctionEnd", start)]
    assert init.rstrip().endswith("Call ModelSizeForEngine")
    assert 'StrCpy $ShownEngine ""' in init        # so that call ticks the engine's own size and sets $ModelRadio
    start = SCRIPT.index("Function ModelSizeForEngine")
    assert "StrCpy $ModelRadio $0" in SCRIPT[start:SCRIPT.index("\nFunctionEnd", start)]


def test_both_installers_pin_the_trainer_commit():
    """Both Docker and Windows install ComfyUI-YuE2-Trainer pinned to the same tested commit."""
    root = Path(__file__).resolve().parent.parent
    windows = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    docker = (root / "engine" / "Dockerfile").read_text(encoding="utf-8")
    assert "Yue2TrainerCommit = '32b1d423e9252434ca8345cefcf0b698693b672c'" in windows
    assert "ARG YUE2_TRAINER_REF=32b1d423e9252434ca8345cefcf0b698693b672c" in docker


def test_the_launcher_shows_a_dead_engine_once_not_on_every_tick():
    """fail() shows a message box from inside the half-second timer; the box runs its own message loop, so the
    timer fired again beneath it and stacked another box each time (126 in one failure)."""
    launcher = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    body = launcher[launcher.index("    def stop_with("):launcher.index("    # ---------- the loop")]
    assert "self.quitting = True" in body and "KillTimer" in body
    assert body.index("self.quitting = True") < body.index("fail(text, log)")
    assert "if self.quitting:\n            return" in launcher[launcher.index("    def tick("):]


def test_extra_engine_switches_can_be_set_in_settings_ini():
    launcher = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    assert '"engine_args": ""' in launcher and 'shlex.split(self.cfg.get("engine_args", ""))' in launcher


def test_comfyui_switches_are_not_given_to_yue2cpp():
    """An install switched from ComfyUI keeps its engine_args; yue2.cpp stops at a switch it does not know."""
    launcher = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    cpp = launcher.split("def start_cpp", 1)[1].split("\n    def ", 1)[0]
    assert 'cfg.get("engine_args"' not in cpp and 'shlex.split(self.cfg.get("cpp_engine_args", ""))' in cpp


def test_the_windows_engine_keeps_the_portable_torch_and_undoes_the_0_0_25_pin():
    """0.0.25 put torch 2.9.1 on CUDA 12.8 into the Windows engine, where the low-memory model renders several
    times slower than on the CUDA 13 build the portable ships. The installer must not install CUDA 12.8 torch,
    and must put an install that has the pair back on the portable's own (a step of its own, so an update does it)."""
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    block = setup[setup.index("if ($variant -eq 'cu130') {\n    $torchHave"):setup.index("$nodes = Join-Path")]
    assert "whl/cu128" not in setup
    assert "'2.9.1+cu128'" in block
    assert "'torch==2.13.0', 'torchvision==0.28.0', 'torchaudio==2.11.0'" in block
    assert "https://download.pytorch.org/whl/cu130" in block
    assert "torch-2.9.1-cu128-*.done" in block


def test_the_windows_engine_gets_the_yue2_trainer():
    """Windows installs ComfyUI-YuE2-Trainer with soundfile, librosa, scipy, mutagen and einops."""
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    assert "yeufonic/ComfyUI-YuE2-Trainer" in setup and "speedyrulz/" not in setup
    assert "ComfyUI-YuE2-Trainer" in setup
    assert "soundfile>=0.12" in setup and "librosa>=0.10" in setup and "mutagen" in setup


def test_the_installers_port_check_uses_the_ports_in_settings_ini():
    """An install moved off 8090 (beside a Docker copy, which holds it) was still checked on 8090, and its own port never was."""
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    block = setup[setup.index("$ports = @(8090, 8188)"):setup.index("foreach ($site in")]
    assert "app_port" in block and "engine_port" in block and "settings.ini" in block
    assert "foreach ($port in $ports)" in block and "foreach ($port in @(8090, 8188))" not in setup


def test_the_windows_engine_gets_demucs_so_stems_can_run_on_the_gpu():
    """Installed with the engine's own Python, before our node is copied in, and its weights kept with the engine's models."""
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    block = setup.split("IsDone 'engine-demucs')")[1].split("Done 'engine-demucs'")[0]
    assert "$py @('-s', '-m', 'pip', 'install'" in block and "demucs==4.1.0" in block
    assert setup.index("Done 'engine-demucs'") < setup.index("# Our own node, carried by the installer.") + len("# Our own node, carried by the installer.")
    assert "Join-Path $Models 'demucs'" in setup and "HF_HUB_CACHE" in setup


def test_the_windows_engine_gets_whisper_with_the_cuda_12_libraries_ctranslate2_wants():
    """PyTorch there carries CUDA 13, CTranslate2 wants 12: the cuBLAS and cuDNN packages come with it, and faster-whisper
    goes in without its dependencies so PyAV is left alone."""
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    block = setup.split("IsDone 'engine-whisper')")[1].split("Done 'engine-whisper'")[0]
    assert "'--no-deps', 'faster-whisper==1.2.1'" in block and block.count("--no-warn-conflicts") >= 2   # pip's red note about onnxruntime is not a failure
    assert "nvidia-cublas-cu12" in block and "nvidia-cudnn-cu12" in block and "ctranslate2>=4.5,<5" in block
    # the model comes down with the installer's own download, so it shows progress, resumes and is checked
    block = setup.split("IsDone 'engine-whisper-model')")[1].split("Done 'engine-whisper-model'")[0]
    assert "Get-Verified" in block and "whisper\\large-v3-turbo" in block and "model.bin" in block
    assert "e76620f83d5f5b69efd3d87e3dc180c1bd21df9fbebacfd4335e5e1efcc018da" in block and "download_model" not in block


def test_quit_from_the_tray_quits_at_once_and_asks_only_when_it_would_stop_work():
    """Quit is chosen from a menu, on purpose, so it is not asked about; a render or a training run that quitting
    would stop is the one thing it still asks for."""
    launcher = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    body = launcher[launcher.index("    def ask_to_quit(self)"):launcher.index("    def stop_with(")]
    assert "if warning and message(" in body                 # no question unless there is something to lose
    assert body.count("message(") == 1 and "MB_DEFBUTTON2" in body
    assert body.index("warning = self.busy()") < body.index("self.quitting = True")
    assert 'f"Quit {APP}?" + ' not in body


def test_take_pictures_are_chosen_at_install():
    """FLUX.2 klein, about 8 GB, comes only when ticked (unticked to begin with) and is remembered for updates;
    setup.ps1 fetches its three files, each against its published checksum, only with -Pictures."""
    ROOT = Path(__file__).resolve().parent.parent
    nsi = (ROOT / "windows" / "installer.nsi").read_text(encoding="utf-8")
    setup = (ROOT / "windows" / "setup.ps1").read_text(encoding="utf-8")
    fetch = (ROOT / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    assert 'Section /o "FLUX.2 [klein]" SecPictures' in nsi
    assert 'StrCpy $1 "$1 -Pictures"' in nsi and '"Pictures" 1' in nsi and 'ReadRegDWORD $2 HKCU "Software\\$R9" "Pictures"' in nsi
    assert "[switch]$Pictures," in setup and "if ($Pictures) { $ModelFiles = @($ModelFiles) + $PictureFiles }" in setup
    assert "'Pictures', 'Loras', 'Voices', 'Demos', 'Reinstall', 'CheckOnly'" in setup       # carried across the 64-bit restart
    for name, sha in (("flux-2-klein-4b-fp8.safetensors", "97ed34fe0567e436200f2faee3939b88f2b5d99f8af2a4dc16532c4245c0ccb6"),
                      ("qwen_3_4b_fp4_flux2.safetensors", "3eab03a77adb0ee5304a4e677d5c10ac22f9049c1d7c894adca4f8bb39206ca8"),
                      ("flux2-vae.safetensors", "868fe7b343cc8f3a19dbcfcafbc3d5f888802be3f89bd81b65b3621a066ce8f3")):
        assert name in setup and sha in setup and name in fetch
    assert "--pictures) PICTURES=yes ;;" in fetch


def test_style_loras_are_chosen_at_install_and_never_replace_a_users_file():
    """The style LoRAs (by their authors, CC BY-NC 4.0, gathered in one Hugging Face repository) come only when ticked
    and are remembered for updates; Windows and Docker fetch the same files against the same checksums, a description
    with each, and a file already in the folder is left as it is, never checked or replaced."""
    import re
    ROOT = Path(__file__).resolve().parent.parent
    nsi = (ROOT / "windows" / "installer.nsi").read_text(encoding="utf-8")
    setup = (ROOT / "windows" / "setup.ps1").read_text(encoding="utf-8")
    fetch = (ROOT / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    assert 'Section /o "Style LoRAs" SecLoras' in nsi
    assert 'StrCpy $1 "$1 -Loras"' in nsi and '"Loras" 1' in nsi and 'ReadRegDWORD $2 HKCU "Software\\$R9" "Loras"' in nsi
    assert "Download size: 4.2 GB." in nsi and "CC BY-NC 4.0" in nsi
    assert "[switch]$Loras," in setup and "if ($Loras) { $ModelFiles = @($ModelFiles) + $LoraFiles }" in setup
    assert "if ($spec.KeepIfPresent -and (Test-Path $dest)) { return }" in setup
    assert '$StyleLoras = "$HF/pshields/yue2-style-loras/resolve/main"' in setup
    windows = dict(re.findall(r"File = '([^']+)'; KeepIfPresent = \$true\n\s+Url = \"\$StyleLoras/\1\"\n\s+Sha = '([0-9a-f]{64})'", setup))
    listed = fetch.split("<<'LIST'\n", 1)[1].split("\nLIST\n", 1)[0]
    docker = dict(line.split() for line in listed.splitlines() if line.strip())
    assert windows == docker and len(windows) == 82
    loras = [name for name in windows if name.endswith(".safetensors")]
    assert len(loras) == 41 and all(name[:-len(".safetensors")] + ".txt" in windows for name in loras)
    assert not any(name.startswith(("samjac", "earthdrone")) for name in windows)   # no licence: never passed on
    assert '--loras) LORAS=yes ;;' in fetch and 'if [ -s "$dest" ]; then echo "have  $file"; continue; fi' in fetch



MOTHERSUPERIOR = {
    "ar_lora_inst_v3abc_comfyui.safetensors": "de6a11d5701df103a191c87dc73115266e2420f3834739319dec5c24d2119f31",
    "nar_lora_joint_v9_comfyui.safetensors": "cd2bf0d3ce4bf68697daa016671da7d70e34e2f5545617ab9094c96b14a581db",
    "tokenizer_head_joint_v9.safetensors": "06440f25605c6c12c4e517ef033d7b70b8d9e961b3b06aa3848b1f8028fd7eb8",
    "minted_regularizer_pack_v2.pt": "587631eec5946f9f87d4b422abcda7e35dee43299efb7b7d2fcba4cd8752c475",
}


def test_files_from_a_single_authors_account_are_fetched_from_our_copy_first():
    """The trainer's repository vanished and every fresh install stopped. The files by Mothersuperior (one person's
    account, every install needs them) are fetched from an unchanged copy first and from the author's repository if the
    copy cannot be had, on Windows and Docker alike, and either must match the same checksum."""
    import re
    ROOT = Path(__file__).resolve().parent.parent
    setup = (ROOT / "windows" / "setup.ps1").read_text(encoding="utf-8")
    fetch = (ROOT / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    assert '$Copies = "$HF/pshields/yue2-mothersuperior-copies/resolve/main"' in setup
    assert "COPIES=https://huggingface.co/pshields/yue2-mothersuperior-copies/resolve/main" in fetch
    for name, sha in MOTHERSUPERIOR.items():
        block = re.search(r"@\{[^{}]*File = '" + re.escape(name) + r"'[^{}]*\}", setup).group(0)
        assert f'Copy = "$Copies/{name}"' in block and "Url = \"$HF/Mothersuperior/" in block and sha in block
        assert re.search(r'fetch "\$COPIES/' + re.escape(name) + r'" \\\n[^\n]+\\\n\s+"\$\w+/' + re.escape(name) + '"', fetch)
    helper = setup[setup.index("function Get-Verified("):setup.index("function Expand-Zip(")]
    assert "@(@($spec.Copy, $spec.Url) | Where-Object { $_ })" in helper   # the copy first, then the publisher
    assert "$LASTEXITCODE -eq 22" in helper                                # a refusal moves on at once
    assert helper.index("if (-not $got)") < helper.index("Move-Item -Force $part $dest")


def test_mert_is_loaded_at_a_pinned_revision():
    """MERT comes with trust_remote_code, so its Python runs in the app: loaded from main, a change on Hugging Face would
    change the tokens and run code nobody had read."""
    import re
    text = (Path(__file__).resolve().parent.parent / "app" / "tokenizer.py").read_text(encoding="utf-8")
    assert re.search(r'^MERT_REVISION = "[0-9a-f]{40}"$', text, re.M)
    calls = re.findall(r"from_pretrained\(([^)]*)\)", text)
    mert = [c for c in calls if "MERT" in c]
    assert len(mert) == 2 and all("revision=MERT_REVISION" in c for c in mert)
    assert text.count('"m-a-p/MERT-v2-FullSong"') == 1   # only in MERT_REPO: nothing loads it another way


def test_the_sources_check_reads_every_kind_of_address():
    """scripts/check-upstream.sh asks every download address whether it still answers; this checks it finds them all
    without the network: files with a checksum, our copies, the Whisper files, pinned commits and the score samples."""
    import importlib.util
    ROOT = Path(__file__).resolve().parent.parent
    spec = importlib.util.spec_from_file_location("sources_report", ROOT / "scripts" / "_sources_report.py")
    report = importlib.util.module_from_spec(spec)
    import sys
    sys.modules["sources_report"] = report   # its dataclass looks itself up there
    spec.loader.exec_module(report)
    found = {s.url: s for s in report.sources()}
    assert all("$" not in url for url in found)
    copies = [u for u in found if "/pshields/yue2-mothersuperior-copies/" in u]
    assert sorted(u.rsplit("/", 1)[1] for u in copies) == sorted(MOTHERSUPERIOR)
    assert all(found[u].sha == MOTHERSUPERIOR[u.rsplit("/", 1)[1]] for u in copies)
    assert any(u.endswith("/faster-whisper-large-v3-turbo/resolve/main/model.bin") for u in found)
    assert "https://github.com/yeufonic/ComfyUI-YuE2-Trainer/commit/32b1d423e9252434ca8345cefcf0b698693b672c" in found
    assert any(u.startswith("https://github.com/Comfy-Org/ComfyUI/commit/") for u in found)       # setup.ps1
    assert any(u.startswith("https://github.com/comfyanonymous/ComfyUI/commit/") for u in found)  # the Dockerfile
    assert sum("/pshields/yue2-style-loras/" in u for u in found) == 82
    assert any(u.endswith("acoustic_grand_piano-mp3/A4.mp3") for u in found)
    assert all(found[u].sha for u in found if u.endswith(".safetensors"))


def test_settings_ini_says_when_the_engine_frees_the_graphics_card():
    # unload_when_idle in settings.ini reaches the app as UNLOAD_WHEN_IDLE; auto (after a picture) unless it says.
    launcher = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    assert '"unload_when_idle": "auto"' in launcher.split("def settings()", 1)[1].split("return values", 1)[0]
    told = launcher.split("env.update({", 1)[1].split("})", 1)[0]
    assert '"UNLOAD_WHEN_IDLE": self.cfg.get("unload_when_idle", "auto")' in told


def test_the_engine_choice_is_two_radio_buttons_handled_by_hand():
    """The engine sections are radio buttons like the model sizes, kept in .onSelChange by hand, and the choice reaches
    setup.ps1 and the registry, so an update offers it again."""
    assert "Var EngineRadio" in SCRIPT and 'Section "ComfyUI" SecComfy' in SCRIPT and 'Section /o "yue2.cpp" SecCpp' in SCRIPT
    change = SCRIPT[SCRIPT.index("Function .onSelChange"):]
    assert "StrCpy $EngineRadio ${SecCpp}" in change and "!insertmacro SelectSection $EngineRadio" in change
    setup = SCRIPT[SCRIPT.index('Section "-Setup"'):]
    assert '-Engine yue2cpp' in setup and '"Engine" "yue2cpp"' in setup
    init = SCRIPT[SCRIPT.index("Function .onInit"):]
    assert 'ReadRegStr $2 HKCU "Software\\$R9" "Engine"' in init and "StrCpy $EngineRadio" in init


def test_the_uninstaller_and_the_installer_stop_and_remove_the_yue2cpp_programs():
    for exe in ("yue-server.exe", "ollama.exe", "sd-server.exe"):
        assert SCRIPT.count(exe) >= 2, exe
    assert 'RMDir /r "$INSTDIR\\engine-cpp"' in SCRIPT


def test_setup_keeps_the_engine_it_was_given_and_remembers_it():
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    assert "[string]$Engine = ''" in setup
    assert "if ($Engine) { $again += @('-Engine', $Engine) }" in setup      # the 64-bit restart passes it on
    assert "Set-IniValue $settingsIni 'engine' $EngineKind" in setup
    # Repair runs with no arguments: the engine settings.ini names is kept.
    assert "engine\\s*=\\s*(\\w+)" in setup
    # Without a byte order mark, which the launcher's configparser would read as part of the section name.
    assert "[System.IO.File]::WriteAllLines" in setup and "-Encoding UTF8" not in setup[setup.index("function Set-IniValue"):setup.index("# ------------------------------------------------------------------------ pins")]


def test_setup_pins_the_yue2cpp_programs_and_models():
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    block = setup[setup.index("$CppPrograms = @{"):setup.index("$CppPictureEncoder")]
    for name in ("YuE2-3B-Q8_0.gguf", "YuE2-Vae-F32.gguf", "SheetSage2-Q8_0.gguf", "MERT-v2-FullSong-Q8_0.gguf",
                 "ollama-windows-amd64.zip", "bin-win-cuda12-x64.zip", "cudart-sd-bin-win-cu12-x64.zip"):
        assert name in block, name
    import re
    for sha in re.findall(r"Sha = '([0-9a-f]*)'", block):
        assert sha == "" or len(sha) == 64


def test_the_launcher_starts_yue2cpp_and_tells_the_app():
    launcher = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    cpp = launcher[launcher.index("    def start_cpp("):launcher.index("    def start(self")]
    assert 'yue-server.exe' in cpp and 'env["ENGINE_KIND"] = "yue2cpp"' in cpp
    assert 'OLLAMA_KEEP_ALIVE="0"' in cpp and '"GEMMA_URL"' in cpp and '"PICTURES_URL"' in cpp
    assert '("health" if self.cpp else "system_stats")' in launcher
    assert '"engine": "comfyui"' in launcher


def test_changing_the_model_size_keeps_the_other_and_says_which_is_used():
    """Switching sizes used to delete the one left, so switching back downloaded it again.  Both are kept now,
    and the choice reaches the app through settings.ini and the launcher, as both may be on disk."""
    root = Path(__file__).resolve().parent.parent
    setup = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    launcher = (root / "windows" / "launcher.py").read_text(encoding="utf-8")
    assert "$unchosen" not in setup
    assert "Set-IniValue $settingsIni 'model' $(if ($Int8) { 'int8' } else { 'bf16' })" in setup
    assert '"YUE2_CHECKPOINT": self.cfg.get("model", "")' in launcher
    assert 'SectionSetText ${SecFull} "Full quality (installed)"' in SCRIPT
    assert 'SectionSetText ${SecSmall} "Low memory (installed)"' in SCRIPT


def test_each_engine_has_its_own_model_size_and_yue2cpp_starts_on_q8():
    """yue2.cpp's sizes are its own (BF16 or Q8), shown in place of ComfyUI's while it is chosen; each engine's choice is
    kept while the other is shown, and yue2.cpp's is Q8 unless the full one was chosen.  Never read-only: read-only on
    the group itself once re-applied its selection to both sizes, ticking both."""
    start = SCRIPT.index("Function ModelSizeForEngine")
    body = SCRIPT[start:SCRIPT.index("\nFunctionEnd", start)]
    assert "SF_RO" not in body and "SecModelGroup" not in body
    assert "SectionSetSize ${SecFull} $CppFullSize" in body and "SectionSetText ${SecSmall} $CppSmallName" in body
    assert "StrCpy $0 $CppModel" in body and "StrCpy $0 $ComfyModel" in body
    change = SCRIPT[SCRIPT.index("Function .onSelChange"):SCRIPT.index("Function .onInit")]
    assert "StrCpy $CppModel $ModelRadio" in change and "StrCpy $ComfyModel $ModelRadio" in change
    init = SCRIPT[SCRIPT.index("Function .onInit"):]
    assert "StrCpy $CppModel ${SecSmall}" in init
    assert 'ReadRegDWORD $1 HKCU "Software\\$R9" "CppFullModel"' in init
    assert "yue2cpp\\YuE2-3B-BF16.gguf" in init and "yue2cpp\\YuE2-3B-Q8_0.gguf" in init


def test_yue2cpps_size_reaches_setup_and_comfyuis_is_remembered_as_it_was():
    setup_section = SCRIPT[SCRIPT.index('Section "-Setup"'):]
    cpp = setup_section[:setup_section.index('StrCpy $1 "$1 -Engine comfyui"')]
    assert '"$1 -CppModel bf16"' in cpp and '"$1 -CppModel q8"' in cpp and "-Int8" not in cpp
    assert "${If} $ComfyModel == ${SecSmall}" in cpp


def test_setup_fetches_yue2cpps_chosen_size_and_names_it_in_settings_ini():
    import re
    root = Path(__file__).resolve().parent.parent
    setup = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    assert "[string]$CppModel = ''" in setup and "$again += @('-CppModel', $CppModel)" in setup
    chosen = setup[setup.index("if ($CppSize -in @('bf16', 'q6', 'q5')) {"):]
    mac = (root / "macos" / "setup.sh").read_text(encoding="utf-8")
    linux = (root / "linux" / "setup.sh").read_text(encoding="utf-8")
    # Each size the same file, checksum and size on every installer.
    for name, size in (("bf16", "BF16"), ("q6", "Q6_K"), ("q5", "Q5_K_M")):
        block = chosen[re.search(rf"'{name}'\s+\{{ @\{{", chosen).start():]
        sha = re.search(r"Sha = '([0-9a-f]{64})'; Size = (\d+)", block)
        assert f"|YuE2-3B-{size}.gguf|{sha.group(2)}|{sha.group(1)}|" in mac
        assert f"|YuE2-3B-{size}.gguf|{sha.group(2)}|{sha.group(1)}|" in linux
    assert "Set-IniValue $settingsIni 'yue2cpp_model'" in setup
    # Repair keeps the size settings.ini names, and a file of the user's own named there is left alone.
    assert "yue2cpp_model\\s*=\\s*(\\S+)" in setup and "$CppOwnFile" in setup


def test_a_program_that_stops_leaves_its_exit_code_and_last_lines_in_launcher_log(tmp_path, monkeypatch):
    """The next start writes the program's own log afresh, so launcher.log keeps how it ended."""
    import sys
    src = Path(__file__).resolve().parent.parent / "windows" / "launcher.py"
    text = src.read_text(encoding="utf-8")
    ns: dict = {"Path": Path}
    for name in ("exit_code", "tail", "say", "record", "fail"):
        start = text.index(f"def {name}(")
        exec(text[start:text.index("\n\n\n", start)], ns)
    logs = tmp_path / "logs"; logs.mkdir()
    shown = []
    ns.update(LOGS=logs, CONSOLE=False, Path=Path, time=__import__("time"), os=__import__("os"), sys=sys,
              message=lambda text, flags: shown.append(text) or 0, MB_YESNO=0, MB_ICONERROR=0, MB_OK=0, IDYES=6)
    engine = logs / "engine.log"
    engine.write_text("yue2.cpp 1234567\n\nUsage: yue-server.exe --model <gguf> --vae <gguf> [options]\n", encoding="utf-8")
    assert ns["exit_code"](1) == "exit code 1" and ns["exit_code"](3221225477) == "exit code 0xC0000005"
    try:
        ns["fail"]("The engine stopped unexpectedly (exit code 1).", engine)
    except SystemExit:
        pass
    kept = (logs / "launcher.log").read_text(encoding="utf-8")
    assert "The engine stopped unexpectedly (exit code 1)." in kept and f"The last lines of {engine}:" in kept
    assert "    Usage: yue-server.exe --model <gguf> --vae <gguf> [options]" in kept
    assert str(engine) in shown[0]


def test_comfyui_is_given_one_card_so_it_does_not_warn_about_forcing_it(monkeypatch):
    """ComfyUI on Windows sets CUDA_VISIBLE_DEVICES=0 itself when nothing else chose a card, and logs a WARNING saying
    so at every start; the launcher chooses the same card, leaving a choice made in engine_args or the environment."""
    import os, shlex
    text = (Path(__file__).resolve().parent.parent / "windows" / "launcher.py").read_text(encoding="utf-8")
    start = text.index("    def comfy_env(")
    body = "\n".join(line[4:] for line in text[start:text.index("\n\n", start)].splitlines())
    ns = {"os": os, "shlex": shlex, "HERE": Path("install")}
    exec(body, ns)
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    me = type("L", (), {"app_port": 8091, "cfg": {}})()
    assert ns["comfy_env"](me)["CUDA_VISIBLE_DEVICES"] == "0"
    for args in ("--cuda-device all", "--cuda-device=1", "--default-device 1"):
        me.cfg = {"engine_args": f"--disable-nvml-pressure {args}"}
        assert "CUDA_VISIBLE_DEVICES" not in ns["comfy_env"](me)
    me.cfg = {}
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "1")
    assert ns["comfy_env"](me)["CUDA_VISIBLE_DEVICES"] == "1"
    # and the install's own ffmpeg, before any other: the engine saves a music video's shots with it
    monkeypatch.setenv("PATH", "elsewhere")
    assert ns["comfy_env"](me)["PATH"].split(os.pathsep) == [str(Path("install") / "tools" / "ffmpeg" / "bin"), "elsewhere"]


def test_a_new_comfyui_gets_demucs_and_whisper_back():
    """A new ComfyUI on Windows unpacks the portable build again, a new Python with it, so demucs and Whisper's packages are
    put back when they are missing, whatever the marks say; with the marks alone an update dropped them silently."""
    setup = (Path(__file__).resolve().parent.parent / "windows" / "setup.ps1").read_text(encoding="utf-8")
    assert "$sitePackages = Join-Path $Engine 'python_embeded\\Lib\\site-packages'" in setup
    assert "if (-not (IsDone 'engine-demucs') -or -not (Test-Path (Join-Path $sitePackages 'demucs')))" in setup
    assert "@('faster_whisper', 'ctranslate2', 'nvidia\\cublas', 'nvidia\\cudnn')" in setup
    assert "if (-not (IsDone 'engine-whisper') -or ($whisperThere -contains $false))" in setup
    # the engine itself is replaced whole when ComfyUI moves: that is why the check is needed
    assert "if (Test-Path $Engine) { Remove-Item -Recurse -Force $Engine }" in setup


def test_fibo2_is_an_opt_in_option_across_windows_docker_and_linux_with_matching_checksums():
    """FIBO 2.0 (ungated CC BY-NC 4.0, ComfyUI only) is opt-in across Windows, Docker, and Linux with identical SHA-256s."""
    ROOT = Path(__file__).resolve().parent.parent
    nsi = (ROOT / "windows" / "installer.nsi").read_text(encoding="utf-8")
    ps1 = (ROOT / "windows" / "setup.ps1").read_text(encoding="utf-8")
    fetch = (ROOT / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    linux = (ROOT / "linux" / "setup.sh").read_text(encoding="utf-8")

    assert 'Section /o "FIBO 2.0 (take pictures)" SecFibo' in nsi
    assert 'StrCpy $1 "$1 -Fibo"' in nsi and '"Fibo" 1' in nsi and 'ReadRegDWORD $2 HKCU "Software\\$R9" "Fibo"' in nsi
    assert "CC BY-NC 4.0" in nsi[nsi.index("DESC_Fibo"):nsi.index("DESC_Loras")]
    assert "[switch]$Fibo," in ps1 and "'Fibo', 'Pictures'" in ps1
    assert "--fibo|--fibo2) FIBO=yes ;;" in fetch

    for name, sha in (
        ("fibo2_dev_int8_convrot.safetensors", "063dd397395809fd22234c6bd32932cfcb22619f4d2282bdbf1dc58c406fe325"),
        ("fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors", "ce149058ba122b15b4323513ba1935cd0d5de4e1b897b2ddcc4d85b196d72ac0"),
        ("qwen3vl_4b_int8_convrot.safetensors", "32de113cbf8282b02cbff0794b637b9d6676da09314a1db5a30bcea9bf4ee01c"),
    ):
        assert name in ps1 and sha in ps1
        assert name in linux and sha in linux
        assert name in fetch


def test_setup_ps1_has_no_c_style_quote_escapes_and_parses_when_pwsh_present():
    """PowerShell uses backtick (`") not backslash (\\") to escape quotes inside double-quoted strings; a stray \\"
    aborts setup.ps1 with a parse error before Start-Transcript even opens install.log."""
    import shutil
    import subprocess

    ps1_path = Path(__file__).resolve().parent.parent / "windows" / "setup.ps1"
    ps1 = ps1_path.read_text(encoding="utf-8")
    assert '\\"' not in ps1, "setup.ps1 must not use C-style \\\" quote escapes; use single quotes or a here-string"

    pwsh = shutil.which("pwsh")
    if pwsh:
        cmd = (
            "$e=$null; [void][System.Management.Automation.Language.Parser]::ParseFile("
            f"'{ps1_path}', [ref]$null, [ref]$e); "
            "if ($e.Count) { $e | ForEach-Object { Write-Error \"$($_.Extent.StartLineNumber): $($_.Message)\" }; exit 1 }"
        )
        res = subprocess.run([pwsh, "-NoProfile", "-NonInteractive", "-Command", cmd], capture_output=True, text=True)
        assert res.returncode == 0, res.stderr or res.stdout




def test_the_windows_low_vram_preset_adds_only_its_own_switch_and_can_be_taken_out():
    root = Path(__file__).resolve().parent.parent
    setup = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    ui = (root / "windows" / "installer-ui.ps1").read_text(encoding="utf-8")
    assert "[switch]$NoLowVram" in setup and "'NoLowVram'" in setup
    assert "Set-IniValue $settingsIni 'engine_args' '--lowvram --reserve-vram 1.0'" not in setup
    assert "Remove-Switches $kept @() @('--lowvram')" in setup
    assert "Remove-Switches (Get-IniValue $settingsIni 'cpp_engine_args') @('--max-seq', '--vae-core') @()" in setup
    # The wizard says which way every time, so choosing another ComfyUI size takes the preset back out.
    assert ui.count("$argsList.Add('-NoLowVram')") == 2 and "reserve-vram" not in ui
    # A smaller card is refused by ComfyUI's need, not yue2.cpp's, and the preset lowers ComfyUI's to 6 GB.
    assert "if ($Cpp) { }" in setup and "$LowVram -and $vramGB -ge 5.5" in setup


def test_click_track_model_is_bundled_across_installers_and_defaults_to_ticked():
    """Beat This! (MIT, 78 MB) and Starter Pack follow the same ticked-by-default / skip-when-installed
    behaviour as the other optional add-ons across every installer/updater, using the Hugging Face mirror
    first with CPJKU fallback and identical SHA-256 across every platform."""
    root = Path(__file__).resolve().parent.parent
    sha = "8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331"
    hf_path = "pshields/yeufonic-beat-this/resolve/main/final0.ckpt"
    upstream = "https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt"

    ps1 = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    ui = (root / "windows" / "installer-ui.ps1").read_text(encoding="utf-8")
    nsi = (root / "windows" / "installer.nsi").read_text(encoding="utf-8")
    fetch = (root / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    linux = (root / "linux" / "setup.sh").read_text(encoding="utf-8")
    macos = (root / "macos" / "setup.sh").read_text(encoding="utf-8")

    # Windows setup.ps1
    assert "[switch]$ClickTrack" in ps1 and "'ClickTrack'" in ps1
    assert sha in ps1 and "81058141" in ps1 and hf_path in ps1 and upstream in ps1
    assert "models\\beat_this" in ps1

    # Windows WPF UI: ticked by default (and stays ticked when installed, skipping download)
    assert 'x:Name="ChkClickTrack"' in ui
    assert "data\\models\\beat_this\\final0.ckpt" in ui
    assert "$ChkClickTrack.IsChecked = ($initInst.ClickTrack -or ([int](Get-RegValue $PrevReg 'ClickTrack' 1) -ne 0))" in ui
    assert "$ChkDemos.IsChecked      = ($initInst.Demos -or ([int](Get-RegValue $PrevReg 'Demos' 1) -ne 0))" in ui
    assert "$argsList.Add('-ClickTrack')" in ui

    # Windows NSIS: ticked by default, stays ticked + size 0 when installed
    assert 'Section "Click track (Beat This!)" SecClickTrack' in nsi
    assert 'StrCpy $1 "$1 -ClickTrack"' in nsi
    assert 'data\\models\\beat_this\\final0.ckpt' in nsi
    assert "!insertmacro SelectSection ${SecClickTrack}" in nsi
    assert "!insertmacro SelectSection ${SecDemos}" in nsi

    # Docker fetch-models.sh
    assert "CLICK_TRACK=yes" in fetch and "--no-click-track) CLICK_TRACK=no ;;" in fetch
    assert hf_path in fetch and upstream in fetch and "data/models/beat_this/final0.ckpt" in fetch

    # Linux & macOS installers
    for text in (linux, macos):
        assert "--click-track) CLICK_TRACK=yes" in text and "--no-click-track) CLICK_TRACK=no" in text
        assert "$DATA/models/beat_this/final0.ckpt" in text
        assert sha in text and "81058141" in text and hf_path in text and upstream in text


def test_lyric_sync_model_is_bundled_across_installers_and_defaults_to_ticked():
    """MMS-FA forced lyric aligner (1.2 GB) is a selectable, ticked-by-default add-on across every
    installer/updater with identical SHA-256 and shared models/align location."""
    root = Path(__file__).resolve().parent.parent
    sha = "20ef12963ab4924bef49ac4fc7f58ad5da2ee43b2c11bc8c853c9b90ecdbc680"
    url = "https://dl.fbaipublicfiles.com/mms/torchaudio/ctc_alignment_mling_uroman/model.pt"
    size = "1262047414"

    ps1 = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    ui = (root / "windows" / "installer-ui.ps1").read_text(encoding="utf-8")
    nsi = (root / "windows" / "installer.nsi").read_text(encoding="utf-8")
    fetch = (root / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    linux = (root / "linux" / "setup.sh").read_text(encoding="utf-8")
    macos = (root / "macos" / "setup.sh").read_text(encoding="utf-8")

    # Windows setup.ps1
    assert "[switch]$LyricSync" in ps1 and "'LyricSync'" in ps1
    assert sha in ps1 and size in ps1 and url in ps1
    assert "align\\hub\\checkpoints" in ps1

    # Windows WPF UI: ticked by default, skips download when already present
    assert 'x:Name="ChkLyricSync"' in ui
    assert "engine\\ComfyUI\\models\\align\\hub\\checkpoints\\model.pt" in ui
    assert "$ChkLyricSync.IsChecked  = ($initInst.LyricSync -or ([int](Get-RegValue $PrevReg 'LyricSync' 1) -ne 0))" in ui
    assert "$argsList.Add('-LyricSync')" in ui

    # Windows NSIS: ticked by default, size 0 when installed
    assert 'Section "Lyric sync (MMS-FA)" SecLyricSync' in nsi
    assert 'StrCpy $1 "$1 -LyricSync"' in nsi
    assert 'engine\\ComfyUI\\models\\align\\hub\\checkpoints\\model.pt' in nsi
    assert "!insertmacro SelectSection ${SecLyricSync}" in nsi

    # Docker fetch-models.sh
    assert "LYRIC_SYNC=yes" in fetch and "--no-lyric-sync) LYRIC_SYNC=no ;;" in fetch
    assert url in fetch and "models/align/hub/checkpoints/model.pt" in fetch

    # Linux & macOS installers
    for text in (linux, macos):
        assert "--lyric-sync) LYRIC_SYNC=yes" in text and "--no-lyric-sync) LYRIC_SYNC=no" in text
        assert "$MODELS/align/hub/checkpoints/model.pt" in text
        assert sha in text and size in text and url in text


def test_roformer_stems_are_optional_across_installers_and_unticked_by_default():
    """BS-RoFormer + Mel-Band Karaoke (1.5 GB) are optional and unticked by default across all
    installers so Demucs remains the default stem engine without forcing extra downloads."""
    root = Path(__file__).resolve().parent.parent
    bs_sha = "5b84f37e8d444c8cb30c79d77f613a41c05868ff9c9ac6c7049c00aefae115aa"
    mel_sha = "1de20d459332fe8869aeb01327a31df0032262706e1365114e852dc271779813"

    ps1 = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    ui = (root / "windows" / "installer-ui.ps1").read_text(encoding="utf-8")
    nsi = (root / "windows" / "installer.nsi").read_text(encoding="utf-8")
    fetch = (root / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    linux = (root / "linux" / "setup.sh").read_text(encoding="utf-8")
    macos = (root / "macos" / "setup.sh").read_text(encoding="utf-8")

    # Windows setup.ps1
    assert "[switch]$Roformer" in ps1 and "'Roformer'" in ps1
    assert bs_sha in ps1 and mel_sha in ps1 and "639331213" in ps1 and "913096801" in ps1

    # Windows WPF UI: unticked by default on fresh install
    assert 'x:Name="ChkRoformer"' in ui
    assert "$ChkRoformer.IsChecked   = $false" in ui
    assert "$argsList.Add('-Roformer')" in ui

    # Windows NSIS: Section /o (unticked by default)
    assert 'Section /o "RoFormer stems (clean + karaoke)" SecRoformer' in nsi
    assert 'StrCpy $1 "$1 -Roformer"' in nsi

    # Docker fetch-models.sh: off by default
    assert "ROFORMER=no" in fetch and "--roformer) ROFORMER=yes ;;" in fetch
    assert "mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt" in fetch

    # Linux & macOS installers
    for text in (linux, macos):
        assert "--roformer) ROFORMER=yes" in text and "--no-roformer) ROFORMER=no" in text
        assert bs_sha in text and mel_sha in text


def test_voice_refinegan_is_optional_across_installers_and_ticked_by_default():
    """Spin-v2 + RefineGAN 32k (674 MB) are optional and ticked by default across installers."""
    root = Path(__file__).resolve().parent.parent
    expected = (
        ("embedders/spin-v2", "config.json", "embedders/spin-v2/config.json", "1492",
         "8d3fbf68edffae2afafaa9083002fdb53a8ccc5fe1c0b6af5f0db1bd9f7fad61"),
        ("embedders/spin-v2", "pytorch_model.bin", "embedders/spin-v2/pytorch_model.bin", "378356791",
         "9a9ac0be326057b17607a988be497793817f8274e987cf691a1b61192510f823"),
        ("pretraineds/refinegan", "f0G32k.pth", "refinegan/f0G32k.pth", "140604497",
         "daad0a22ade3a1f206a65432ffe1705d090631b856d46781a8703e4ce0203484"),
        ("pretraineds/refinegan", "f0D32k.pth", "refinegan/f0D32k.pth", "188166756",
         "3156102c0578a5c4a426a00e454abff274f287f4146c9db757546d36544296f7"),
    )

    ps1 = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    ui = (root / "windows" / "installer-ui.ps1").read_text(encoding="utf-8")
    nsi = (root / "windows" / "installer.nsi").read_text(encoding="utf-8")
    fetch = (root / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    linux = (root / "linux" / "setup.sh").read_text(encoding="utf-8")
    macos = (root / "macos" / "setup.sh").read_text(encoding="utf-8")

    assert "[switch]$VoiceRefineGAN" in ps1 and "'VoiceRefineGAN'" in ps1
    assert 'x:Name="ChkVoiceRefineGAN"' in ui
    assert "$ChkVoiceRefineGAN.IsChecked = $true" in ui
    assert "$argsList.Add('-VoiceRefineGAN')" in ui
    assert 'Section "RefineGAN 32k voice trainer (optional)" SecVoiceRefineGAN' in nsi
    assert 'StrCpy $1 "$1 -VoiceRefineGAN"' in nsi
    assert "VOICE_REFINEGAN=no" in fetch and "--voice-refinegan) VOICE_REFINEGAN=yes ;;" in fetch

    for text in (linux, macos):
        assert "--voice-refinegan) VOICE_REFINEGAN=yes" in text
        assert "--no-voice-refinegan) VOICE_REFINEGAN=no" in text

    for local_dir, name, remote_rel, size, sha in expected:
        assert sha in ps1 and size in ps1 and remote_rel in ps1
        assert f"{local_dir}/{name}" in fetch and remote_rel in fetch
        for text in (linux, macos):
            assert f"assets/{local_dir}|{name}|{size}|{sha}|" in text and remote_rel in text



VIDEO_FILES = {
    "diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors":
        (21504034224, "c4279eeff115cbeaca494bd2183e7d768c38fe85a184dc6afbb7159157c44334"),
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors":
        (15372969374, "6ce688a0aa98a5fa36a9f1e6c3f42152a498cc2b53ee8c15674c64244f91487f"),
    "vae/ltx-2.5-video-vae-bf16.safetensors":
        (1472223346, "847e14ca7f3355debca0cea4eaa24ac0fbcdf0061da054ac89ca638a869ddba3"),
    "vae/ltx-2.5-audio-vae-bf16.safetensors":
        (364866540, "c52733d37f6a7fb7949c3dc0fb468c6cb2169e4d836983a73babb9f0d54837a5"),
    "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors":
        (995778752, "eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8"),
}


def test_music_videos_are_an_opt_in_option_with_the_same_files_everywhere():
    """LTX-2.5 (LTX-2.x Community License, ComfyUI only) is opt-in on Windows, Linux and Docker, from one place, and they
    are the files the app asks the engine for."""
    root = Path(__file__).resolve().parent.parent
    nsi = (root / "windows" / "installer.nsi").read_text(encoding="utf-8")
    ui = (root / "windows" / "installer-ui.ps1").read_text(encoding="utf-8")
    ps1 = (root / "windows" / "setup.ps1").read_text(encoding="utf-8")
    fetch = (root / "scripts" / "fetch-models.sh").read_text(encoding="utf-8")
    linux = (root / "linux" / "setup.sh").read_text(encoding="utf-8")
    app = (root / "app" / "animation.py").read_text(encoding="utf-8")

    for path, (size, sha) in VIDEO_FILES.items():
        folder, name = path.split("/")
        assert f'"{name}"' in app
        entry = ps1[ps1.index(f"File = '{name}'"):][:400]
        assert f"$VideoCopies/{path}" in entry and f"Sha = '{sha}'; Size = {size} " in entry
        assert f"Dir = '{folder}'; File = '{name}'" in ps1
        assert f"{folder}|{name}|{size}|{sha}|$VIDEO_COPIES/{path}" in linux
        assert f'"$VIDEO_COPIES/{path}"' in fetch and sha in fetch and f"{size} {path}" in fetch
        assert "'" + path.replace("/", "\\") + "'" in ui
    for text in (ps1, linux, fetch):
        assert "pshields/yeufonic-video-models/resolve/main" in text

    # Opt-in, remembered, ComfyUI only, and carried across the 64-bit restart.
    assert 'Section /o "Music videos (LTX-2.5)" SecVideos' in nsi and f"AddSize {sum(s for s, _ in VIDEO_FILES.values()) // 1024}" in nsi
    assert 'StrCpy $1 "$1 -Videos"' in nsi and 'ReadRegDWORD $2 HKCU "Software\\$R9" "Videos"' in nsi
    assert "[switch]$Videos," in ps1 and "'Videos'," in ps1 and "$FilmsVideos = $Videos -and -not $Cpp" in ps1
    assert "$ChkVideos.IsEnabled = $false" in ui and "$argsList.Add('-Videos')" in ui and "    $ChkVideos.IsChecked     = $false\n" in ui
    # What writes the story and draws the scenes is ticked with it.
    assert "$ChkVideos.Add_Checked({ $ChkLyrics.IsChecked = $true; $ChkPictures.IsChecked = $true })" in ui
    # The terms accepted on the first page name the licence and where it is in full.
    terms = " ".join((root / "windows" / "terms.txt").read_text(encoding="utf-8").split())
    assert "LTX-2.x Community License" in terms and "huggingface.co/pshields/yeufonic-video-models" in terms


def test_docker_video_models_are_checked_for_room_and_refused_on_yue2cpp(tmp_path):
    import os
    import shutil
    import subprocess

    root = Path(__file__).resolve().parent.parent
    (tmp_path / "scripts").mkdir()
    shutil.copy(root / "scripts" / "fetch-models.sh", tmp_path / "scripts")
    fake = tmp_path / "bin"
    fake.mkdir()

    def tool(name, body):
        (fake / name).write_text("#!/bin/sh\n" + body, encoding="utf-8")
        (fake / name).chmod(0o755)

    asked = tmp_path / "asked"
    tool("curl", f'for a; do case "$a" in https:*) echo "$a" >> "{asked}";; esac; done\n'
                 'while [ $# -gt 0 ]; do [ "$1" = -o ] && out="$2"; shift; done; echo x > "$out"\n')
    env = {**os.environ, "PATH": f"{fake}:{os.environ['PATH']}"}

    def run(*args, free_gb=500):
        tool("df", f'echo header; echo "disk 1 1 {free_gb * 1000 * 1000 * 1000 // 1024} 1% /"\n')
        return subprocess.run(["sh", str(tmp_path / "scripts" / "fetch-models.sh"), *args], env=env, capture_output=True, text=True)

    refused = run("--cpp", "--videos")
    assert refused.returncode == 1 and "ComfyUI" in refused.stderr and not asked.exists()
    full = run("--videos", free_gb=30)
    assert full.returncode == 1 and "about 40 GB more" in full.stderr and not asked.exists()

    # A file that is not what was published is taken away again, and the next run fetches it.
    wrong = run("--videos", "--no-click-track", "--no-lyric-sync")
    first = next(iter(VIDEO_FILES))
    assert wrong.returncode == 1 and "did not match its published checksum" in wrong.stderr
    assert not (tmp_path / "models" / first).exists()
    assert "flux-2-klein-4b-fp8.safetensors" in asked.read_text() and "yeufonic-video-models" in asked.read_text()

    # Files already here are left alone, and klein is left out when asked.
    for path in VIDEO_FILES:
        (tmp_path / "models" / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "models" / path).write_text("mine")
    shutil.rmtree(tmp_path / "models" / "diffusion_models")
    (tmp_path / "models" / first).parent.mkdir()
    (tmp_path / "models" / first).write_text("mine")
    asked.unlink()
    kept = run("--videos", "--no-pictures", "--no-click-track", "--no-lyric-sync", free_gb=1)
    assert kept.returncode == 0, kept.stderr
    assert "klein" not in (asked.read_text() if asked.exists() else "") and "ltx" not in (asked.read_text() if asked.exists() else "")
    assert all((tmp_path / "models" / path).read_text() == "mine" for path in VIDEO_FILES)
