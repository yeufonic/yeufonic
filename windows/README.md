# The Windows installer

A small installer (about 4 MB) for people who would rather not use Docker. It runs natively
on Windows: no Docker, no WSL and no administrator prompt.

## What it does

The installer (`installer.nsi`) unpacks our files and hands over to its own window, `installer-ui.ps1` (WPF, run
by Windows PowerShell), in four steps:

1. **Welcome** names the graphics card, recommends an engine and model size for its memory, and shows the terms of
   each part (`terms.txt`). Over an existing install it says it is updating, and keeps the choices made before
   (from `HKCU\Software\Yeufonic` and `settings.ini`).
2. **Setup** asks which engine to install, **ComfyUI** (everything, LoRA training included) or **yue2.cpp**
   (smaller, for graphics cards with less memory; see `docs/ENGINES.md`), which model size (ComfyUI's BF16, INT8 or
   low-VRAM mode; yue2.cpp's BF16, Q8, Q6 or Q5), the add-ons (Gemma for lyric drafts, FLUX.2 klein or FIBO 2.0 for
   pictures, LTX-2.5 for music videos, style LoRAs, recorded voices, the Starter Pack) and the folder, by default
   `%LOCALAPPDATA%\Programs\Yeufonic`. Each part says whether it is installed and what it would download. The
   choices go to `setup.ps1` as switches (`-Engine`, `-CppModel`, `-Int8`, `-LowVram` or `-NoLowVram`, `-NoLyrics`
   and so on), and the engine into `settings.ini` as `engine =`, which the launcher and a Repair read.
3. **Install** runs `setup.ps1` inside the window, with its progress and its log; **Cancel** stops the whole setup.
   - It checks the PC: Windows 10 22H2 or 11, an NVIDIA card of compute capability 8.0 or
     higher (RTX 30-series or newer, for bf16), video memory, driver, RAM, disk space, ports and
     network.
   - It then fetches the rest from each publisher, pinned, checking each file's sha256 where
     the publisher gives one:
     - ComfyUI's own Windows portable build, for its Python and CUDA torch. It takes the CUDA
       13.0 build with driver 580 or later, and the CUDA 12.6 build otherwise.
     - The ComfyUI commit `engine/Dockerfile` pins, in place of the portable's newer one.
     - ComfyUI-YuE2-Trainer.
     - uv, which installs a Python for the app and its packages (CPU torch and demucs, as in
       the app image).
     - ffmpeg and 7-Zip's `7zr.exe`.
     - The models from Hugging Face.
     - With yue2.cpp instead of ComfyUI and its add-ons: our Windows build of yue2.cpp's server (with the patches in
       `engine-cpp/patches`, built by `.github/workflows/engine-cpp-windows.yml` and published as a pre-release),
       its GGUF models, Ollama with Gemma for lyric drafts, and stable-diffusion.cpp's server with a GGUF text
       encoder for take pictures. They go in `engine-cpp\`, beside ComfyUI's `engine\`, and share its models
       folder, so switching engines keeps the LoRAs.
   - Downloads resume. A second run keeps whatever is already in place, which is also what
     **Repair** in the Start menu does.
4. **Done** offers to start Yeufonic. The installer has added shortcuts to the Start menu and the desktop, and an uninstaller. The uninstaller
   offers to keep the library and the models; a reinstall puts the models back.

**The launcher.** The shortcuts start `Yeufonic.exe`, a small NSIS program
(`yeufonic-exe.nsi`, built by `build.sh`) that runs `launcher.py` with `pythonw` and waits.
Task Manager therefore lists *Yeufonic*, with the engine and the app beneath it.
- **Start:** the engine and the app start together. The page opens as soon as the app answers,
  in a window of its own: the app mode of the default browser when it has one (Chrome, Edge,
  Brave, Vivaldi), and otherwise Edge's, which comes with Windows (Firefox has none). Each
  browser gets a profile of its own in `browsers\`, with no sign-in, sync or extensions. The engine takes longer; the page says it is starting, and a job asked for
  meanwhile waits for it.
- **The icon by the clock:** drawn with the Windows API through `ctypes`, so there is nothing
  to install. Click it to open the window; right-click for *Open*, *Open the logs folder* and
  *Quit*. Quit always asks, and says so when a job or training would stop.
- **Closing the window** leaves Yeufonic running by the clock. The first time, a note says so.
- **The taskbar:** the launcher gives the window Yeufonic's own app ID and relaunch command,
  so it has a taskbar group of its own, and pinning it pins `Yeufonic.exe` with our icon
  rather than Edge.
- **Stopping:** the engine, the app and the window's browser run in a Windows job tied to the
  launcher, so they stop when it does, however it ends.
- **Problems** (a port in use, the engine failing) are shown in a message box, which offers
  to open the logs folder. *Yeufonic (with console)* runs `launcher.py --console`, which also
  reports to a console window.
- **Logs:** `logs\engine.log`, `logs\app.log`, how long each took to start in
  `logs\launcher.log`, and the install's own log in `logs\install.log`.

Ports, the library folder and the window can be changed in `settings.ini`:

```ini
[yue2]
app_port = 8090
engine_port = 8188
data_dir = D:\YuE2 library
; app: a window of its own (the default); browser: a tab in the default browser
window = app
; when the engine frees the graphics card's memory: auto (after a picture), 1 whenever its work runs out, 0 never
unload_when_idle = auto
```

## Building

```bash
sh windows/build.sh
```

The installer lands in `windows/dist/`.
- **On Linux or in CI**, it uses `makensis` (`apt install nsis`).
- **From WSL**, it uses the Windows NSIS zip, unpacked, with nothing installed. Set `NSIS_DIR`
  to its folder; the default is `C:\Users\Public\yue2-build\nsis-3.12`.

## Testing without the 18 GB of models

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -InstallDir C:\somewhere -SkipModels
powershell -ExecutionPolicy Bypass -File setup.ps1 -InstallDir C:\somewhere -CheckOnly
```

## The model size

The Setup page offers two sizes of the YuE2 model, full quality (BF16) and low memory (INT8), as
a choice of one. The choice is passed to `setup.ps1` as `-Int8` for the small one and remembered in the
registry for the next update. Only the chosen file is downloaded, but one already on disk is kept, so
changing back costs no download; `setup.ps1` writes the choice to `settings.ini` (`model = bf16` or
`int8`), and the launcher hands it to the app as `YUE2_CHECKPOINT`. An install from before that line
existed has one size on disk, which the app finds by itself (BF16 first). With yue2.cpp chosen the
sizes are greyed out: they are ComfyUI's, and stay as they were for when ComfyUI is chosen again.

## Trying an update before it is released

A test build of the installer (`TEST_BUILD=1`, which installs as "Yeufonic (test)" in a folder of
its own) can be given `TEST_MANIFEST=<url>`. The installer then writes `update_manifest` into the
install's `settings.ini`, the launcher hands it to the app as `YEUFONIC_UPDATE_MANIFEST`, and the
app asks that address only: not the site's manifest and not GitHub. Build an older and a newer
test installer (`VERSION=0.0.98` and `VERSION=0.0.99`, versions that will never be real), serve a
manifest naming the newer one, install the older one and run the update with the app open. A
release build never sets it. The steps are in [CONTRIBUTING.md](../CONTRIBUTING.md).

## Not done yet

- **Signing.** Until the installer is signed, Windows shows *Windows protected your PC*; choose
  *More info*, then *Run anyway*. SignPath Foundation signs open-source projects for free (see
  IDEAS.md).
- **Tested on one PC only** so far. It has not been tried on a clean machine, on the CUDA 12.6
  build, or with a card below 16 GB.
- **An app already on ports 8090 and 8188** (the Docker version, say) has to be stopped first.
  The installer and the launcher both check for this.
