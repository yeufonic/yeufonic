# Changelog

Versions are git tags on `main`. The number lives in `VERSION`, which is copied into the
app image and shown in the header, so a running container can be identified at a glance.

**`VERSION` moves for a change worth a number: a capability, or a change to how the app works.
A fix, a layout change or a colour does not move it; only a release gets a tag.** The number in the
header says which build is running, so it is worth keeping meaningful rather than counting deploys.
A tag, an entry here and a push are for a milestone worth naming, and are cut only when asked for —
not for every update.

To deploy a change:

1. Merge to `main` and redeploy. Bump `VERSION` only when the change is one of the above: a
   deploy that does not move it may leave a browser holding the old scripts, so hard-refresh to
   check one.

To cut a release:

0. **If the installer or the updater changed, try the update before tagging.** A test build of the
   installer can be pointed at a manifest of its own, so an update runs end to end with no tag and no
   GitHub release: see "Trying an update before it is released" in [CONTRIBUTING.md](CONTRIBUTING.md).
1. Add an entry here, newest first.
2. `git tag -a vX.Y.Z -m "..."`
3. `git push origin main --tags`   (homer only, unless GitHub is wanted)
4. For a public release: `git push github main --tags` and
   `gh release create vX.Y.Z --title vX.Y.Z --notes "..."`
5. **Announce it.** In the website repository, `python3 scripts/updates.py 0.0.13 <the
   installer>` writes `public/updates.json` — the version, the release's page, and the installer's
   URL, SHA-256 and size, computed from the file rather than copied by hand. Commit and push:
   Cloudflare deploys in about a minute. Every app asks it every four hours, so within that they
   show a newer version in the header, with the installer or the two commands to update. The script
   refuses an older version than the one on file or an installer whose name disagrees, and
   `--verify` downloads the published asset to check it is the one that was hashed.

Release notes live in two places and neither is a file in this repository: this changelog holds the
history, and each GitHub release holds its published notes. `RELEASE-NOTES-*.md` is ignored so it
cannot creep back in.

## Unreleased

- **The message after importing a take goes away by itself.** It stayed beside the space's name and pushed the page about.

## 0.1.4 (2027-01-02)

- **The piano roll works in layers.** Choose **All, Vocal, Ins, Harmony** or **Chords**: in one layer only its notes are selected, and the rest is faded. A layer can be hidden or muted, and **Move to…** puts notes in another one. [The Piano Roll](app/static/guide.md#the-piano-roll)
- **Chords are notes you can work with.** They are drawn behind the tune, and a phrase you copy takes its chords along. In the Chords layer each one is moved, copied or deleted whole.
- **Play a tune into the piano roll,** on a MIDI keyboard or the computer's own. **Record** writes down what you play, after a bar of clicks, for the singer, an instrument or the harmony. [Playing a tune in](app/static/guide.md#playing-a-tune-in)
- **Have YuE2 write the rest of a score.** **Continue** keeps everything before the playhead and writes on from there, to finish a tune you started or to make a finished song longer. [Letting YuE2 write the rest](app/static/guide.md#letting-yue2-write-the-rest)
- **A tune of your own is rendered as it is.** Draw or record one in an empty piano roll, press **Done**, then **Render this score**. Before, the only large button wrote a new plan over it.
- **Quicker editing in the piano roll.** Each click draws a note, as long as the last one you stretched; every second click used to do nothing. Right-click deletes a note, Shift+Up/Down moves the selection a semitone and Ctrl+Up/Down an octave, and several notes can be lengthened at once.
- **Chords, sections and words are typed where they stand.** Right-click or double-click along the top of the piano roll and type. A click or a drag there now moves the playhead, where it used to open a box.
- **A section you paste keeps its name.** Pasted at the end of the song, its words are added to the lyrics too, so that it is sung.
- **Words in time with the singing.** While a take plays along with the piano roll, its words are shown as they are sung. **Match Lyrics** also places them better, in songs whose lines start before the bar, and where the score had been lined up with the take a bar out.
- **The piano roll has one button, at the top of the editor,** on every page, and **Done** is back to close it. Its sounds are fetched the first time you use them: a new install played plain tones.
- **The piano roll's transport stands out, and its buttons stay where they are,** whatever you open it from.
- **The editor's header buttons are easier to see,** in every theme.
- **Notes stay as you wrote them.** A sharp or flat could change a note of the same letter in another octave when the score was saved. The sus2 and CM7 chords now sound right, and Undo no longer scrolls the view away.
- **Short notes in the Harmony layer are all sung.** Some were left out where the tune moved from one note to the next.
- **Taking a part out leaves nothing behind.** **Compact Gaps** could leave a section's name on the bar after it, and that bar was then sung twice. Deleting the end of a song now takes its chords and section names with it.
- **Extract style.** For a cover, or an instrumental from a recording, it listens and fills the Style box: the kind of music, who sings, the instruments, the mood and the tempo. It runs on your own PC, with a small model (25 MB) fetched the first time. [Extracting the style](app/static/guide.md#extracting-the-style)
- **Sounds, under the Style box,** offers the instruments, genres and textures that Jam has, each as strong as you like. Both now have ways of playing as well, such as arpeggios and palm-muted riffs, more electronic instruments, and the instruments in groups that open and shut.
- **Jam: a pass is sung in the Seed's octave.** It often came out an octave lower.
- **Jam: a roll plays the tune you hear in the Seed.** If you had edited the Seed's score without rendering it, a roll used the edit, and its words could fall in quite different places.
- **Jam knows how strong a sound already is.** A Seed whose style says "prominent harp" opens with Harp at Prominent, not a part of that name.
- **Move about in a song while it is still being made.** Click or drag anywhere in the part that is there. Its length is shown as an estimate until it is finished.
- **A length cap you type is kept** for covers, and for takes rendered again, Variations and Try more. It rose to fit the score.
- **Keep this seed stays as you set it.** Opening a take ticked it and a new one unticked it, whatever you had chosen.
- **The Instrumental page no longer shows the cover's recording,** with buttons that did nothing.
- **A score with words under its notes no longer shows too many bars** on the take panel.
- **Safari:** Render in Try more and Variations works on the first press after typing in the box beside it.
- **Say once what your singer looks like.** **Details,** under the singer's picture in Guided and in the Storyboard, sets their hair, facial hair, glasses, clothes and anything else, and the scenes and shots of the video keep to it. Choose from the lists or write your own, or press **Fill in from the picture** to have Gemma do it. Before, a man could have a beard in one scene and none in the next. [Choosing the singer](app/static/guide.md#choosing-the-singer)
- **Choose the singer's mood:** happy, sad, angry, neutral, excited or chilled, for the whole video or for a single shot. Two singers can each have their own, also when they sing together. A finished video's shot can be given another mood without making the rest again. [Changing a shot](app/static/guide.md#changing-a-shot)
- **Singers are no longer given glasses or a hat they do not have.** It happened in looks that dress the singer, such as the decades.
- **Linux:** About no longer says that an install comes from a branch.

## 0.1.3 (2026-12-31)

- **Music videos: a take can have as many as you like.** Making another of the same shape no longer replaces the one you have. The Video tab lists them all, to play, download or delete, and **Use this** chooses which one the card, the Visualizer and **Save** use. You can also remove only a video's shots to free space. Before, the oldest was dropped after three, and a video whose shots had been cleared in Storage was replaced for good.
- **Storage lists your music videos.** Every video of every take is there with its size, to remove many at once, whole or only their shots. A finished video is only removed when you remove it.
- **Up to ten photos of the singer.** Add several photos of the same person and the video uses all of them, so the singer looks right from more sides. With a photo that faces the camera, fewer pictures of the singer have to be drawn first.
- **Choosing the singer shows this take's pictures first.** Guided mixed in recent ones from other takes. **All portraits** now shows those, under the name of their take, as in the Storyboard.
- **Fewer strangers in place of the singer.** Shots could show somebody else when a photo did not show the face clearly, in the dark scenes of a concert, or in a reflection.
- **A scene that mentions the singer shows your singer.** Words such as "the singer" or "the female singer" gave a different person each time with most looks. The scene is now drawn from your singer's own picture, also when you change its words after the video is made.
- **With two singers, a scene can have either or both.** When the lyrics mark who sings what and you choose a picture for each, "the female singer", "the male singer" or "both singers" in a scene's words shows the right one. The stories and scenes written for you now use them both, where a look puts the singer in its story.
- **With two singers, lines the lyrics do not mark go to whoever is heard singing them.** They all went to the main singer, so a last chorus with no `[female voice]` above it could show the man singing with her voice.
- **Two singers in a song whose lyrics do not say who sings what.** Press **Add a second singer** and choose a picture for each. Every line goes to the man or the woman, whoever is heard singing it, and **Swap voices** turns the two round.
- **The Storyboard can choose the second singer.** Before, only Guided could.
- **Choosing a look says who is in its scenes.** Some looks have your singer in the story, some have characters of their own, and some show places, with the singer only in the singing shots. With two singers, **Love story** is now about them.
- **A photo of the singer no longer gives a painted video.** A look filmed like real life could come out as watercolour or pencil drawings all through, when the photo was taken for a drawing, the singer had tattoos or a cartoon T-shirt, or a scene had a comic book in it. A singer who is drawn still gets a video in that style, and so does a place you describe as drawn.
- **Describe a video in your own language.** The story and the words for a shot are turned into English before the video is made, as the picture and video models, and the app's own checks on who is in a scene, work from English. The box keeps what you typed. This needs Gemma (the Lyric drafts model) or an external LLM. The story and scenes written for a song in another language are now always in English too.
- **Another picture asks whose it is.** Pressing **+** on a second portrait asks whether it is the same singer or a second one. Before, a second person was taken for the first and the two were blended, in a story about other people.
- **A story written for one singer says so.** Add a second singer afterwards, and the Story step offers to write another with both of them in it.
- **Singers already drawn are used again.** Drawing the scenes again, or going back to an earlier look, no longer draws the singers again when nothing about them has changed.
- **A scene's picture can always be drawn again.** A scene whose words you had changed lost its picture instead, and stayed blank. A drawing that fails or is stopped now leaves the picture you had.
- **The Singer step no longer gets stuck when nobody is on the cover.** It opened on an empty **Draw someone** box, and Next stayed off until a singer was drawn, even after a second one was added. Leave it empty and a singer is now made up for you. A robot on the cover, or anyone holding an instrument, also counts as its singer.
- **Scenes are no longer told of a beard.** People without one, women among them, were sometimes drawn with one.
- **The Live look is filmed in twelve different ways,** so that one concert video does not follow the same pattern as the next.
- **Guided no longer stops at an empty Story step** after a look at the Storyboard in **Full control**.
- **A sung take without a score is no longer filmed as an instrumental.** Its scenes showed only places.
- **The tempo of a cover is on the Cover page.** Type how fast the cover should play, for that cover only, and go back to the recording's own tempo with one click.
- **The advice about a wrong tempo was the wrong way round.** For a score twice as long as its recording it said to halve the tempo, not double it. It is right now, and a button puts it right for you.
- **Expand to full song works with longer recordings.** It takes the recording's own chorus or verse as the tune, or the part you choose. Before, the whole recording went into every chorus, and a few words were stretched over minutes of song. It also says about how long the song would last.
- **Expand to full song can write the rest of the words.** When the lyrics box has only your tune's words, **Write the rest** drafts the other sections to go with them. Before, the song was only as long as those few words.
- **Expand to full song uses the Cover page's settings,** such as a Style LoRA, a recorded voice and Advanced+, which it left out before. Its style box has the menu of saved and built-in styles.
- **Copy, cut, paste and repeat notes in the piano roll,** with Ctrl+C, Ctrl+X, Ctrl+V and Ctrl+D or the buttons. Selected notes are also much easier to see.
- **Takes with the same name are numbered.** The second shows #2, the third #3, on its card, in its panel, in Compare and in playlists, so that several covers of one recording can be told apart.
- **Extract lyrics keeps a take's exact words.** A recording made from a take was listened to again, and the words misheard took the place of the right ones. It now gives the take's own words, and asks before listening.
- **Transcribing a recording again shows the new score.** The old one stayed in the box, and covers were made from it.
- **A video's clips play again after a song heard while it was made.** They stood on their first frame while the song started from the beginning. The A-B loop had the same fault.
- **A cover slowed with Tempo lock is no longer cut short.**

## 0.1.2 (2026-12-30)

- **Play while rendering.** A new song, or a Jam pass, starts to play while the rest of it is still being made, so you can stop one you do not like without waiting for it. The render takes a little longer. It is on to begin with; turn it off in **Settings**, under **Audio, Takes & Stems**. With Docker, update with `docker compose up -d --build`, which rebuilds the engine.
- **A Full Song from a Jam pass begins as the pass did.** With the ComfyUI engine it had the pass's score, style and seed but was played differently from the first seconds, so a sound you liked could be gone. It now carries on from the pass. It works for passes you already have too.
- **Messages show over Jam and the other windows.** They were hidden behind the window, so a roll that failed seemed to do nothing.
- **Sync to audio leaves out lines that were never sung.** When a song ran out of tune before its words, the karaoke lyrics still showed the lines that were missed, squeezed in over whatever was being sung, and the lines beside them moved out of place. For a song already synced, click **Audio synced** to sync it again.
- **Music videos no longer sing the notes written for the band.** Lyrics with notes in brackets, such as "(tape hiss, soft chords)" or "(Whisper: Stay)", had them mouthed by the singer and drawn into the scenes. Only the words that are sung are used now.
- **The Artwork window always shows the Video tab.** It was hidden for a take with no picture; it now says to make or upload one first.

## 0.1.1 (2026-12-28)

- **Lively, Bold, Quirky and Wild plans now more musical.** They could change time signature between sections or send the vocal across several octaves, and were then turned away as unreadable, more often the further Harmony was set. With the ComfyUI engine, the planner is now held back from both, and from very low vocal notes. A plan that has finished but goes on in empty bars is ended there, where one could run to an hour and be turned away. Quirky and Wild are a little milder than they were. With Docker, rebuild the engine to get this: `docker compose up -d --build`.
- **Changing Harmony or Plan variety on an open song now leads to a new plan.** They only affect how a score is written, but **Render this score** stayed the main button and sang the same tune again. **Write new score plan** now takes its place while they differ from the take's own, and clicking the take's card again no longer puts them back.
- **Sync to audio** no longer stays missing from the karaoke visualizer and the editor for a take that was on show while it was being made.
- **A song plan that sings almost none of its words is written again.** The planner could write nearly the whole song for the instruments, with a line or two sung, and it was rendered as it stood. Such a plan is now written once more, and if the second is no better the take says so instead of rendering.
- **Follow this structure exactly** takes a solo on a line of its own, such as `[guitar solo]`, as an interlude. It was left out of the plan before.

## 0.1.0 (2026-12-26)

- **Music videos.** Make a video for any take: a singer whose lips follow the words, scenes that tell a story written for the song, and cuts on the beat. Press **Video** on the take panel (or the **Video** tab of the Artwork studio). **Guided** goes a step at a time: who is singing, the look, the story, a picture of every scene to look over, then the video. **Full control** shows every setting at once, with quality, pacing, how much of the song shows the singer, transitions, film grain, and a **Storyboard** for planning it section by section. Needs the ComfyUI engine and an NVIDIA card (tested with 16 GB of video memory); the video model, LTX-2.5, is an optional 40 GB download: tick **Music videos (LTX-2.5)** in the Windows installer, choose it in `yeufonic setup` on Linux, or run `sh scripts/fetch-models.sh --videos` with Docker. The guide has a new section, [Music videos](app/static/guide.md#music-videos), from setting it up to a first video. Examples: [yeufonic.com/videos](https://yeufonic.com/videos/).
  - **The singer** can be a photo, someone the app draws from a few words (**Enrich with LLM** writes them out in full first), the person on the cover, or no one. Where the lyrics mark a man's and a woman's lines, each can have a singer of their own, and lines marked for both show the two together.
  - **Twenty-two looks:** the world of the cover, a performance, a concert that follows the music, short films (a love story, a house party, a road trip, a mystery and more), drawn and handmade ones, and a style for each decade from the 1960s to the 2000s. The story is new for every song, so the same look does not make the same video twice.
  - **Change any shot by itself:** click it to make it again, change its words, turn it into a scene or a shot of the singer, or give it another singer. Pick several, make them in one go, then put the video together once. Stopping keeps the shots already made, and earlier versions can be brought back.
  - **Watching and saving:** the video has the song's mastering in it, on the page and in its **Download**, and **Save** can use it in place of the still picture. It is also a scene in the Visualizer.
- **Playlists: a Videos playlist, and system playlists that stay as they are.** **Videos** lists every take that has a music video and plays the videos one after another; **V** carries on in the Visualizer from the same moment. **Liked** and **Videos** can no longer be renamed or deleted. The search box is beside **Shuffle**, and the list uses the full height of the page.
- **Visualizer:** scenes without a waveform have a bar that shows where the song is, to click or drag, and the mouse pointer goes away with the controls.
- **Take panel:** *Edit and render again* is now **Edit**, which leaves room for **Video** beside it. A card shows a video button only when the take has one.
- **Take pictures: described by the external LLM** works on its own, whatever writes the lyrics, and Settings says which model draws the pictures of a music video.
- **Storage** lists what music videos leave behind (the files of single shots, earlier versions, and pictures no take uses), and says what removing each costs.
- **Mastering Rack: the 501 Chorus Echo's repeats die away again.** With several heads on, the repeats could build up without end at an ordinary **Intensity**. Now they only go on by themselves in the last third of the dial.
- **Buttons look like buttons:** small actions that were underlined text are now drawn as buttons across the app; only links to web pages are underlined.
- **Windows: links open in front.** A link to a web page, such as those in About, brings your browser forward instead of opening behind Yeufonic.
- **Docker: rebuild the engine for this version** with `docker compose up -d --build`, as it has new parts for music videos.

## 0.0.96 (2026-12-21)

- **Desktop window manager across all panels and studios.** Replaced static full-screen modals with a unified floating desktop window manager covering all 37 editors, studios, and utility panels. Drag any window by its highlighted titlebar, resize smoothly from any of the 8 edges or corners (with responsive column reflow when narrowed), snap to the left or right half of the screen or the top edge to maximise, and double-click a titlebar to maximise or restore. Unified subdued circular **Minimise** (amber), **Maximise / Restore** (green), and **Close** (red) controls sit in the top-right corner of every window (replacing the previous mixed header buttons), with per-window positions and sizes saved in browser storage and a quick reset button whenever customised. Multiple windows (such as **Refine** and the **Mastering Rack**) can remain open together: clicking anywhere inside a window brings it to the front, a left-aligned window switcher dock appears above the transport bar whenever two or more windows are open or any window is minimised, and pressing **M**, **R**, **J**, **A**, or **L** (or clicking the transport chiclets) focuses an open background window first and closes it when already in front.
- **Mastering Rack: DS-201 Noise Suppressor & Gate module (Master and Vocal buses).** Added a new **DS-201 NOISE SUPPRESSOR & GATE** module at the front of the signal chain on both Master and Vocal buses, running in both the Rust WebAssembly AudioWorklet engine and the Web Audio fallback (with full offline WAV/FLAC export parity). Combines a music-safe adaptive broadband **De-Noiser** (**BROAD**, **HISS**, and **HUM+HISS** spectral focus modes with **Suppress** depth, **Floor** ceiling, and real-time dB reduction LEDs) with a **Dynamics** section supporting both smooth soft-knee **Downward Expander** and dual-threshold hysteresis **Noise Gate** modes (**Thresh**, **Ratio / Hyst**, **Range**, **Attack**, **Hold**, **Release**, **CLOSED / HOLD / OPEN** status lamps, and attenuation meter), a **Key Filter** sidechain (**Lo Cut** 20 Hz to 2 kHz, **Hi Cut** 500 Hz to 20 kHz, and live-only **Key Listen** solo), and 6 factory presets. Also trimmed the Mastering Rack header rack ears to one screw per side for extra title clearance.
- **Refine: seamless exit playback handoff, 1:1 loudness and WASM mastering parity, and live Rack sync.** Exiting Refine while a take is playing (via **R**, **Esc**, or the close button) now hands playback seamlessly back to the main transport at the current position instead of stopping. Refine matches normalised take loudness 1:1 (with a transparent -1 dBFS peak guard), applies player volume and mute after the mastering chain, runs **Through the mastering** through the active Rust WASM strip or Web Audio graph to eliminate volume shifts, and automatically refreshes its **Through the mastering** toggle and audio chain live whenever you tweak modules in an open Mastering Rack window on the same take.
- **Cover editor and CI test reliability.** Kept the Cover mode Source recording action buttons compact on two clean rows, and added CI timing headroom to the WASM Refine and Mastering Rack tests under parallel pytest execution.

## 0.0.95 (2026-12-20)

- **Original takes: master, refine, stem-separate, and jam on uploaded recordings.** Click **Add to library** in the Source recording bar to bring any uploaded audio recording into the library as an **Original** take (with its own **Original** filter chip and teal accent), or click **Master original** from any Cover take's Take Sheet or right inside the Mastering Rack header to open the cover's source recording directly in the Mastering Rack. FLAC recordings are hardlinked with zero extra disk space (other audio formats are converted losslessly to FLAC), deleting the Original take leaves the source recording untouched, and the Mastering Rack's **Vocal** channel strip automatically reuses any stems already separated on the source recording. Original takes carry over transcribed scores and lyrics so they work across the Mastering Rack, Refine, Stems, Jam, Playlists, Artwork Studio, and Save exports while blocking in-place AI re-rendering.
- **Jam: automatic vocal octave fitting for Female and Male voices.** Selecting **Female** or **Male** in Jam now automatically shifts a locked score's `V: Vocal` line uniformly by whole octaves into the chosen singer's register (while preserving chords, accidentals, accompaniment, and lyric alignment, and leaving explicit `[male]`/`[female]` lyric cues in charge) so Jam passes reliably sing in the chosen voice even when jamming on a male recording or switching genders on a locked score. Also improved Jam defaults for Original takes (auto-detecting the seed's vocal register from its score, using a fresh random seed instead of `0`, and enabling production polish by default).
- **UI polish: trackpad swipe-back guard, floating window job/engine pills, and resizable Artwork sidebar.** Guarded against accidental browser back/forward navigation on horizontal two-finger trackpad swipes, mirrored the live **Job** and **Engine** status pills across full-screen windows (Artwork Studio, Visualizer, Voices, Corpora, and Refine) with clickable job-panel access, unified Artwork Studio's window header buttons, and added a draggable resize handle for the Artwork Studio left sidebar.

## 0.0.94 (2026-12-18)

- **Rust WebAssembly (WASM) Mastering Rack engine.** Rebuilt the entire mastering rack signal chain in Rust WebAssembly inside a single unified `AudioWorklet` strip (`WEBAUDIO | WASM` toggle in the rack header, defaulting to **WASM** with automatic Web Audio fallback over plain remote HTTP): 2x-oversampled 64-bit 1073 and 7-band parametric EQ, zero-latency 76-LN FET compressor, 501 Chorus Echo (4-head tape echo with Sound-on-Sound and BPM Sync, BBD stereo chorus, and 3-spring tank reverb), Vintage Stereo Imager, algorithmic 480L Mastering Reverb, and 4x-oversampled 670 true-peak brickwall limiter with ITU-R BS.1770-4 LUFS and true-peak metering.
- **Real-time Rust WASM Refine engine with seamless playback handoff.** Live Refine auditioning now runs in a streaming Rust WASM `AudioWorklet` (sample-aligned **Original**, **Refined**, and **Removed** outputs with instant slider response) paired with a Web Worker cached-STFT analyzer for near-instant spectrogram redraws and view switches (falling back to the server automatically when AudioWorklet is unavailable). Opening Refine (`R` or button) while the same take is playing hands playback over seamlessly at the current position.
- **Refine: interactive spectrogram Targeted cuts.** Added a **Loop | Target** tool pill above the spectrogram (or **Shift + drag** anytime) to draw up to 16 spectral target boxes directly over unwanted frequencies or resonances in specific time and frequency ranges. Drag any edge to resize bounds, drag the rectangle itself to reposition it live while auditioning, or dial exact **Lo / Hi Hz**, **Depth** (`0` to `-36 dB`), **All** (whole song vs drawn range), and on/off toggles in the **Targeted cuts** sidebar list, with identical raised-cosine cuts applied on **Keep as a new take**.
- **Refine: transport buttons and keyboard shortcuts.** Added **Return to start** (`Home`, jumping to the start of the active loop, selected target box, or take), **Back / Forward 10 seconds** (`Left` / `Right` arrows, or `Shift + Arrow` for 2-second steps), `End`, `Up` / `Down` volume keys, and click-to-seek on the **Taken out** bar.
- **AudioWorklet microphone recorder and Windows MIME fix.** Migrated melody recording capture from legacy `ScriptProcessorNode` to a zero-copy `AudioWorklet` processor (with automatic fallback over plain remote HTTP), and registered explicit `.js`/`.mjs` and `.wasm` MIME types so AudioWorklet and WebAssembly modules load reliably on Windows regardless of local registry settings.

## 0.0.93 (2026-12-18)

- **Lighter Mastering Rack DSP routing.** Bypassed rack modules (501 Chorus Echo, 480L Mastering Reverb, 3D Space, Compressor, Imager, and Limiter) and inactive wet chains now disconnect from the Web Audio graph and release idle convolver buffers, and unmastered takes avoid initializing an `AudioContext` until needed.
- **Activity-based voice training timeout and clean cancellation.** Replaced the fixed 6-hour recorded-voice training timeout with a 60-minute stall timeout driven by live stage, progress, and log activity so long runs keep their progress pill active, and ensured stopping or timing out cleanly terminates the entire trainer subprocess tree.

## 0.0.92 (2026-12-17)

- **Mastering Rack: separate Vocal Bus with live Vocal / Backing balance.** Added a **Master | Vocal** bus switcher with horizontal console faders to the Vintage Mastering Rack so you can process the vocal through its own channel strip (1073 EQ, Parametric EQ, 76-LN Compressor, 501 Chorus Echo, 480L Reverb, and 670 Limiter) and adjust **Vocal level** (-12 to +12 dB), **Backing** (-12 to +6 dB), and live-only **Solo** (never baked into exports) in real time, with 6 vocal factory presets, user vocal presets, and full offline WAV/FLAC export parity. Recorded-voice takes now keep their pre-mix `voice/vocal.flac` and `voice/backing.flac` halves by default (`VOICE_KEEP_PARTS=1`, reclaimable under **Settings -> Storage** without affecting harmony exports); older takes and regular sung takes fall back to finished stem sets (with RoFormer's exact `mix - vocal` residual preserving mix quality) or offer one-click stem separation.
- **Mastering Rack: 501 Chorus Echo module (Master and Vocal buses).** Added a new **501 CHORUS ECHO** vintage rack unit modeled on the classic tape-echo/chorus/spring-reverb hardware for both Master and Vocal buses (in both dark and light themes): dual-phase BBD stereo **Chorus**, 4-head **Tape Echo** (Modes 1 to 6 matching `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, and `PB1+PB2+PB3`) plus **S on S** (Sound-on-Sound long tape head, 0.55 s to 1.8 s), 4x-oversampled tape saturation and high-frequency damping in the feedback path, subtle capstan wow and flutter, **REPEAT / SINGLE** switch, **DIRECT ON / OFF** kill-dry switch, optional **BPM Sync** (`1/16` to `1/2`, auto-detecting the take's tempo), deterministic 3-spring tank **Reverb** (`0%` to `100%`), wet **Bass** and **Treble** tone controls, horizontal red input level LED bar, and 8 factory presets.
- **Mastering Rack usability: trackpad scroll safety, transport clearance, and `M` shortcut everywhere.** Removed wheel-to-turn capture on rotary knobs and faders so two-finger trackpad scrolling over the rack always scrolls the rack bay (keeping wheel adjustment on the PEQ graph band width and 3D Space stem spread behind a 350 ms scroll cooldown). Fixed the rack height and clamping in both docked and floating Fit and Full size modes so the rack never extends over the bottom transport waveform bar. Pressing **M** now opens and closes the Mastering Rack from the **Editor**, **Jam** (smoothly handing off Jam Sync when active), and **Visualizer** (with **Escape** closing the rack before the Visualizer), and the Vocal Rack **Make stems** button hides and disables while stems are actively separating.
- **Recorded voices upgraded to Applio with RefineGAN 32k + Spin-v2.** Replaced the legacy RVC voice conversion and training backend with **Applio** (with cleaner conversion clarity) and added **RefineGAN 32k + Spin-v2** as the default trainer alongside **Standard (HiFi-GAN 48k + ContentVec)** under **Settings -> Voice training** (ticked by default in the installers, with upfront download confirmations if skipped at install time). Mirrored Applio (`yeufonic/Applio`), voice/trainer weights (`pshields/yeufonic-voice-models`), and SoundFonts/Whisper (`pshields/yeufonic-assets`) as primary sources with upstream fallbacks. Also fixed silent-chunk `NaN` preprocessing errors, recorded-voice chunk timing/sync, a collapsing voice picker dropdown, and aligner edge cases.
- **Karaoke backing modes and prominent toggle button.** Replaced the beat-anchor karaoke backing guides with four cleaner bass/chord interpretations (**Bass & chorus lift**, **Steady bass**, **Chords only**, **Steady**) alongside **Natural (melody)** so karaoke renders avoid repetitive per-bar lead notes, and upgraded the editor's **Karaoke backing track** checkbox to a prominent 3D theme button.
- **Jam Vocals: Custom vocal timbre picker.** Added a **Custom** vocal timbre dropdown (48 timbres, defaulting to **None** and remembered across sessions) beside the tone chips in Jam Vocals, compiling chosen vocal timbre cues near the start of the generated style prompt for stronger adherence.

## 0.0.91 (2026-12-15)

- **Waveform-accurate lyric sync (MMS-FA + uroman, 1,130+ languages).** Added CTC forced alignment directly against each take's vocal waveform using Meta's multilingual **MMS-FA** model (GPU via the engine's `Yue2Align` node when available, with CPU fallback) paired with **uroman** for Chinese, Japanese Kanji, Korean, Cyrillic, Arabic, Hindi, Thai, and other scripts. Uses crossfaded 30-second windows, entropy neutralization, and voice-activity-aware CTC blank penalties to keep words tight across sung lines without bridging silent breaks or hallucinating phantom outro reprises. Cached in `<audio>.sync.json`, automatically carried over when promoting a stem to a karaoke take or using a take as a recording, and also used by **Save as Karaoke video (MP4)** and Piano Roll **Match Lyrics**.
- **Sync to audio across the UI with header progress pill.** Added **Sync to audio** / **Audio synced** controls in the Karaoke visualiser toolbar, on the Edit page Lyrics bar, and as an upfront prompt in the **Save as Karaoke video** dialog whenever a take is not yet audio-synced. Running alignments appear in the top header progress pill (**Syncing lyrics**) with live percentage, elapsed time, take link, and **Stop** cancellation.
- **Harmonic chroma alignment for Piano Roll and karaoke covers.** Added bar-level 12-bin harmonic chroma Viterbi alignment so the Piano Roll's score playhead stays locked even when a render adds or drops bars during a bridge or instrumental hold, and added beat-level audio-to-audio alignment (chroma + normalized 6-band dynamics, sub-bar beat phase, mid-song beat slips, and 2x beat parity) for generative karaoke covers so both **Sync to audio** and the **Guide vocal** cue stay locked even when a cover adds or drops bars, opens on a pickup beat, or shifts tempo relative to its source recording.
- **Upfront installer add-ons and download confirmations for large models.** Added **Lyric sync (MMS-FA, 1.2 GB)** (default ticked) and **RoFormer stems (1.5 GB)** (optional, unticked by default; automatically reuses BS-RoFormer from Recorded Voices when selected) across the Windows installer and macOS, Linux, and Docker setup scripts (`--lyric-sync` / `--no-lyric-sync`, `--roformer` / `--no-roformer`). If a user skips either model at install time, clicking **Sync to audio** or extracting with **RoFormer** prompts with an upfront confirmation dialog showing the exact download size instead of downloading silently in the background.
- **Optional RoFormer stem separation engine (GPU and CPU).** Added a **Stem separation engine** toggle under **Settings → Audio, Takes & Stems** to switch between classic **Demucs** (default) and **RoFormer** (**BS-RoFormer** for cleaner vocals/instruments, **Mel-Band RoFormer Karaoke** to remove only the lead vocal while keeping backing vocals in the accompaniment, plus hybrid 4-stem and 6-stem presets combining BS-RoFormer with Demucs). Built in pure PyTorch with zero extra Python dependencies, runs on the GPU through the engine's `Yue2Separate` node when available (with CPU fallback), and reuses the BS-RoFormer checkpoint from the Recorded Voices add-on if already installed.
- **Promote an instruments stem to a karaoke take.** Finished stem sets with an `instruments` stem now include a **Make karaoke take** button that promotes the backing track directly into a standalone karaoke take while preserving the original take's lyrics, ABC score, artwork, loudness normalisation, beat map (`.beats.json`), cached lyric sync (`.sync.json`), and sample-aligned guide vocal. Auditioning a stem also keeps the parent take's lyrics synced in the Karaoke visualiser.
- **Header progress pill for stem extraction.** Stem separation now surfaces in the top header progress pill as **Separating** with live percentage, elapsed time, progress bar, `(GPU)` / `(CPU)` indicator, and a working **Stop** button.
- **Save as Karaoke video (MP4).** Karaoke takes now offer a **Karaoke video** export in the **Save** dialog, rendering an MP4 with burned-in synced lyrics, optional song title and end countdown timer (turning amber in the final 15 seconds) with bottom progress bar, 1080p or 720p resolution, and configurable backgrounds (**Backdrop animation** defaulting to **Dust (floating specks)**, **Take artwork**, any of the 9 audio-reactive **Visualiser** scenes, or **None** for pure black). Uses WebCodecs hardware H.264 encoding (with MJPEG fallback) and routes audio through the **Mastering Rack** when enabled.
- **Karaoke visualiser: Guide vocal cue with hover fader and in-place Match lyrics.** When playing a karaoke take that has an original vocal (stem-promoted karaoke takes, `instruments` stem auditions, or karaoke covers from vocal recordings including **Use as a recording**, separating the source vocal on demand when needed), a **Guide vocal: Off / On** toggle appears in the top-right bar to play it quietly as a cue (sample-exact for stems, beat-aligned with pitch preservation for covers). Hovering over the button opens a vertical mixing-desk fader (defaults to 33%, double-click to reset, persisted in browser storage) to dial in the balance live. Also added an in-place **Match lyrics** button when a take has no synced timings yet, and a helpful placeholder hint in an empty **Style** box reminding users they can type a brief style or artist + song and click **Write style**.

## 0.0.90 (2026-12-15)

- **Karaoke mode (experimental): backing tracks, library filter, Karaoke visualiser, and synced lyrics panel.** Covers now include an experimental **Karaoke backing track** option that renders without a lead vocal using the instrumental adapter while keeping the full lyrics and vocal notes intact in the piano roll, with five melody-guide choices (**Downbeat + chorus lift**, **1st beat of each bar**, **Alternating beats (1 & 3)**, **Natural (full guide melody)**, and **Natural (octave down)**). A new **Karaoke** kind filter separates karaoke tracks from regular covers in the active space and across all spaces. The full-screen visualiser adds a **Karaoke** scene with a 3-line rolling display, smooth whole-line fade-in/fade-out highlighting, a paced line progress bar, and 4-dot vocal entry countdowns locked to the take's score and detected beats. The **Karaoke** visualiser also works on normal rendered songs and covers with vocals (for sing-along or lyric display), and the floating **Lyrics: On** side panel in the other visualiser modes now highlights and follows the singing automatically.
- **Refine DSP and performance improvements.** Smooth tapered frequency edges and fast-attack / gentle-release envelopes on **Sharp S sounds** and **Harsh upper mids** to avoid cutoff ringing, per-frame local prominence checks on **Steady whistles** to prevent false cuts on loud choruses, moderated stereo capping on **Hiss and haze**, and a peak guard on output so spectral attenuation does not clip near-0 dBFS renders. Vectorized STFT/ISTFT and filter smoothing with parallel block processing and parallel lossless FLAC caching make whole-song and loop passes much faster; dragging sliders in a loop now aborts stale requests, audio starts before the zoomed spectrogram redraws, spectrogram cache size is bounded, switching between **By ear** and **Whole song** no longer triggers a redundant re-refine, and whole-song A/B sync is tighter.
- **Piano roll lyric sync and unified Match Lyrics control.** Tightened cover and take word alignment across the server aligner and piano roll: fixed early lyric highlights across rests and multi-syllable onset windows, solved opening and piecewise beat anchors across empty intro bars and long interludes, added mid-song time-signature change support in both alignment and piano roll bar layout, placed sung parenthesized echoes on transcribed notes while keeping spoken lines over rests dropped, and stopped skipped or improvised stretches from being shredded into random isolated words. The piano roll's matching buttons are now a single **Match Lyrics** split control that picks the right source automatically (**Match to Recording** for covers, **Match to Take** for rendered prompt songs, **Match to Melody** otherwise), lets you switch source via the dropdown, highlights when active (**Matched to ...**), and reverts to the previous lyric timing on a second click or via **Restore original**.
- **Piano roll Split L/R play-along stereo toggle.** A **Split L/R** button beside the **Play with** dropdown routes the piano roll's synth/MIDI into the left stereo channel and the play-along take or recording audio into the right channel (toggleable live during playback) to make checking timing alignment by ear easier.
- **Studio lyrics lookup (LRCLIB): omitted sung refrains, Interlude preservation, and Write style prompt.** When LRCLIB studio lyrics omit a sung call-and-response hook or refrain that both Whisper and the vocal score confirm, those lines are spliced into the extracted lyrics automatically. Instrumental interludes and long solo stretches stay tagged as empty `[Interlude]` sections instead of pulling later lyrics over the break. When a cover matches on LRCLIB, Yeufonic offers a prompt (**Song found on LRCLIB. Write the style?**) to expand the matched artist and track name into the Style box via **Write style**.
- **Cleaner action modals.** Removed duplicate header **Cancel** buttons from confirm and action dialogs and moved **Cancel** consistently into the lower-left action row beside the primary button.
- **A cover's words go on the notes the recording sings them on.** Getting a recording's lyrics now keeps when each word is heard, and a cover take places its words by those times and the recording's beats, rather than by the melody alone, which could put a line a bar or more out. A word the hearing missed goes between the words around it, and words the recording does not sing at all (a spoken part cut from it) are left off rather than pushing every later word out of place. Where the words cannot be matched to the score's timing, they are fitted to the melody as before.
- **Studio lyrics found for more recordings.** The LRCLIB lookup reads the artist and title from the name the recording came in with, without a video's id or notes such as "(Official HD Video)", and takes a song's words, timed by the hearing, from a version of another length.
- **The same recording added under another name** is still kept once, and the page now says which name it is in the library under and offers to rename it to the new one, so a better 'Artist - Title' name can be given for the studio lyrics lookup.
- **Settings:** while the LLM provider is not External LLM, the greyed-out **Lyrics from a recording** shows Whisper, which is what is used, and says so; the choice on file is kept and shows again with External LLM as the provider.

## 0.0.89 (2026-12-13)

- **Refine: clean render artefacts out of a take.** A page of its own, opened with **R** (a button on every card, and
  one beside Jam in the player), that takes out the short squeaks, steady whistles, glassy shimmer, hiss, sharp S
  sounds and harsh upper mids a neural render can leave. Each fix has its own strength (By ear), or four presets, from
  Gentle to Extreme, set them all (Whole song). Original, Refined and Removed play in step and switch instantly, at the same loudness if
  asked, and Removed can be lifted to hear what was taken. A spectrogram of what is playing (channel, frequency scale,
  range, floor and colours to choose) marks where the most was taken out; drag across it to loop a stretch, which is
  refined again as the settings change and drawn zoomed in. The whole song follows the settings a moment after they
  stop changing. On a take with mastering, Original and Refined can be heard through its rack. A take keeps its Refine
  settings, and its R is lit while it has them; **Keep as a new take** adds the refined sound beside it. It works on
  the take as rendered, on the CPU, with nothing to download.
- **A normalised take shows it on its speaker button.** The button is lit blue on the card and in the editor while the
  take is normalised, and a click puts it back to the level it was rendered at. The *Normalised* label is gone from
  the status line, so a card no longer takes an extra line for it.
- **A cover from a MIDI file follows the sections of its lyrics.** A MIDI file's sections are guessed from where the
  singing rests, so a song sung almost without a break came in as a few long sections. The render pairs each section
  of the lyrics with a section of the score in order, so with fewer sections it sang one section's words to another
  section's tune. When the lyrics have headings and their sections do not match the score's, the score is now cut
  where each section of the words starts, every part at the same bar, and each piece takes the heading's name. The
  notes, the words under them and the length stay as they were. The same applies to a cover of a hummed recording.
- **The piano roll in step with a take that opens on a pickup.** A score from a MIDI file names the chord of its first
  bar even when only a pickup is sung there. Playing the roll with the take, and Match to Take, counted from that
  chord, so the words ran a few beats behind the singing. They now count from the pickup.
- **Mac: renders failed at the very end, in the audio decode,** since the quicker tiled decode: it worked out a
  value in double precision on the GPU, which Apple's MPS cannot do. It is worked out on the CPU now, with the same
  result.

## 0.0.88 (2026-12-12)

- **Play the take or the recording along with the piano roll.** A **Play with** choice beside **Chords** plays audio
  with the roll from the cursor: **With the take** plays the take itself, and **With the recording** plays the
  recording a cover or instrumental was made from. Both follow the audio's own beats, so the roll stays in step with a
  played tempo, and with a render that skips the empty bar a score opens with or drifts from the score's tempo. The
  roll's notes, chords and click are timed against the audio, and seeking moves both. A song from a prompt is not
  offered a recording.
- **Match to Take.** A new button in the piano roll puts each lyric word on the note the take actually sings it on,
  by when Whisper hears it in the take's separated vocal. Notes sung to something the lyrics do not have, such as an
  ad-lib, are left without a word, so the words after it no longer slide early, and a word Whisper missed still gets a
  note. The first time it separates and hears the vocal (shared with vocal harmony's words). The work pill, shown in
  the score window too, follows the work and then says how it went.
- **Words under the right notes after a transcription.** A transcription could open with a bar of rest the recording
  does not have, when the first beat it heard was taken for the last beat of a bar, so the score, the piano roll's
  words and a DAW's MIDI sat a bar behind the singing. That bar is now taken off when a recording is transcribed
  (transcribe again to fix an existing one).
- **Words with a silent e before an s are one syllable.** Words such as "times" were split into two syllables, which
  pushed every later word one note to the right, on the server and in the piano roll.
- **Lyrics whose sections overrun the score's.** When the lyrics and the score have the same number of sections but a
  section has more words than notes (a heard line filed under the next section), the words are fitted to the whole
  melody, so the section before no longer ends with notes and no words.
- **Spoken lines in a cover's lyrics are put in brackets.** A heard line with no sung note in the transcribed score
  near it, such as a spoken introduction or talk in a music video, is bracketed in the lyrics, and bracketed words are
  not matched to notes. The line stays for you to delete, or to unbracket if it was sung.
- **Two Arabic style LoRAs at install.** The **Style LoRAs** option now also fetches Arabic instrumental and Arabic
  maqam rock, by akbargherbal (CC BY-NC 4.0), converted from their split `audio.cpp` files into one each: 41 LoRAs,
  4.2 GB in all. An install that already has the option ticked gets the two new ones on its next update; a LoRA
  already in the folder under the same name is left as it is.
- **Split audio.cpp LoRAs and importing a LoRA from a URL.** LoRAs published for `audio.cpp` as separate Planner and
  Sound files are converted and merged into one when both are installed together, and **Corpora → Import LoRA from
  URL** downloads, converts and merges them from a Hugging Face repository or a direct file address.
- **Vocal harmony words.** A run of words Whisper missed can no longer be squeezed into a single clipped word, and a
  section label is no longer written twice.
- **A failed instrumental plan** no longer suggests singing again on another take's score.
- **The piano roll's own Maximize button is gone.** It did the same as the one at the top of the score window.
- **Click track: a plain click by default, accents as a choice, and two clicks per beat.** The bar's first beat is
  found from the audio without knowing the time signature, so it could be accented in the wrong place: every click now
  sounds the same unless **Click track accents** is turned on in Settings, under Audio, Takes & Stems. **Clicks per
  beat** set to two adds a click halfway between each pair of beats, for a slow song or a beat found at half speed.
  Both apply to the **C** button and to a saved click track.
- **Arabic.** The app, its guide and the README in Modern Standard Arabic, with the page laid out right to left and
  the player, waveforms, piano roll and score kept left to right.

## 0.0.87 (2026-12-11)

- **Vocal harmony section labels when multiple lyric sections share one window.** Keeps the score's section labels
  intact when a render sings faster than the score clock so more than one lyric section lands inside a single score
  window, while still syncing shifted section labels when matched lyric sections map 1-to-1 onto distinct sections.
- **Translated READMEs updated.** Synced all 11 translated README files with the click track (**C** / **Include click
  track**), updated player bar (**C**, **J** and **A**), and **Write style** descriptions.

## 0.0.86 (2026-12-11)

- **Beat-tracked click track (C) and click track export.** Toggle **C** beside the main player (or press **C**) to
  hear a live woodblock click synced to the take's actual audio timing with accented downbeats, or tick **Include click
  track** in **Save** to bundle a 0:00-aligned MP3 with your download (zipped alongside FLAC, WAV, MP3, or Video, added
  directly into the **For a DAW** zip, or saved on its own when no format is selected). Uses Beat This! (MIT) on the CPU with dynamic
  programming postprocessing so timing stays locked without double-clicks or drift, resolves 2× / ½× metrical octave
  ambiguity against the take's ABC score `Q:` tempo when present, caches beats beside the audio (`<take>.beats.json`),
  scales with playback speed, and adds a **Click track volume** setting (20% to 200%) under **Settings → Audio, Takes &
  Stems**. The 78 MB model checkpoint is offered as an optional component in the Windows, Linux, macOS, and Docker
  installers/updaters (ticked by default and skipped automatically when already installed, using a Hugging Face mirror
  first with upstream fallback), and also downloads on demand if omitted at install time.
- **Tighter vocal harmony word tracking, section labels, and audition boundaries.** Vocal harmony word alignment now
  trims Whisper decay-tail start bleed before snapping section boundaries, falls back to detected vocal phrase starts
  after wordless bridges or hummed sections so the next section's opening lines do not creep in, syncs displayed section
  names to the matched lyric `[Section]` headings when a cover or transcribed score's `%` markers are shifted or
  mislabelled, includes repeated chorus lines in the **Words** panel, and clamps section audition windows against
  adjacent sung phrases so neighbouring sections do not bleed into auditions.
- **Vocal harmony dry audition and pre-pick Words.** Sung sections now show **Words** and **Audition** even before a
  harmony voice is selected, so you can audition the original section dry (including toggling harmonies on/off live for
  A/B comparison) and choose which words any applied harmonies will sing before picking voices. **Clear** remains on
  sections with selected harmonies.
- **Starter Pack vocal harmony demo, instant Words/Audition, and reliable updates.** Starter Pack packaging and import
  now carry `vocal_harmony` settings along with the dry lead stem, separated vocal, and word timings so vocal harmony
  demo takes open with **Words** and **Audition** ready immediately without re-rendering or waiting on vocal separation.
  Starter Pack bundle filenames now include the pack id to prevent stale CDN cache mismatches on update, and the
  installers/updaters keep **Starter Pack** (like **Click track**) ticked by default and skip downloading when already
  up to date.
- **Jam Roll History hotkey hint.** Added an italic single-line shortcut reminder at the bottom of Roll History
  (`Hotkeys: 0 for Seed, 1-9 for passes 1-9, Shift+0-9 for passes 10-19.`), shown whenever Sync is turned on.
- **Translated guides updated.** Synced all 14 translated guides in `app/static/guides/` with the latest features from
  0.0.85 and 0.0.86.

## 0.0.85 (2026-12-10)

- **Write style.** A **Write style** button beside **Choose a style…** and **Save** under the Style box (enabled once
  you type a seed) expands whatever is in the style box into a detailed musical style prompt, covering subgenre and
  era, specific instruments and playing techniques, rhythm and bass groove, tempo, harmonic colour, production
  aesthetics, mood, and vocal delivery (or instrumental phrasing in Instrumental mode). Uses the LLM chosen in Settings
  (external LLM immediately without waiting behind GPU jobs, or local Gemma via the GPU queue with automatic fallback),
  while preserving any selected style LoRA trigger word.
- **Carry vocal harmonies over when editing a take.** Editing an existing take that has vocal harmonies and clicking
  **Render this score**, **Sing with new words**, **Write a new plan**, or **Write score plan** now carries the chosen
  section harmonies (voices, mix levels, pan, Double spread, Lead level/pan, and YuE2 voice toggle) over to the new
  take (word-level picks are reset for the new rendition's timing; **Clear all** leaves them off). The note below the
  Vocal harmony panel now adapts to explain how harmonies apply on a brand new take versus an existing rendered take.
- **Cleaner section starts for vocal harmonies and Double.** Harmony rendering, audition, and harmony stem export now
  snap section boundaries to where each lyric section is actually sung when Whisper word times are available, and
  Double with Spread pulls its stereo glide ahead of any early-starting phrase so doubling engages at full width from
  the first syllable instead of arriving mid-line.
- **One audio playing at a time.** Closing the editor now stops any playing or in-progress vocal harmony audition, and
  starting playback on the main transport, an audition, notation preview, piano roll, or inline recording pauses every
  other active audio source.
- **Vocal harmony audition logging and cancellation.** Audition requests are logged with section, voices, and timing,
  and stale in-flight audition fetches are aborted cleanly when settings change or playback stops.
- **Cover default interpretation.** New covers now default to the **Standard** interpretation, while new songs and
  instrumentals continue to default to **Wide**.
- **Piano roll ABC formatting and lyric alignment (#93).** The piano roll now emits native interleaved 4-bar ABC
  without rewriting the score on silent auto-match, and both the piano roll and lyric aligner skip empty lyric sections
  and stray bleed notes.

## 0.0.84 (2026-12-09)

- **Cleaner low harmonies.** Downward harmony voices (Third below, Sixth below, Octave below, and lower written notes)
  no longer pick up distortion from unclamped formant warping or lose their low fundamental to the 180 Hz high-pass
  filter. Signalsmith Stretch now shifts cleanly with a 7 kHz tonality limit so air and consonants stay crisp, wide
  intervals (Fifth above, Sixth below, Octave below) use clamped cepstral tone shaping, downward voices keep their body
  down to 80 Hz, and whole-phrase masking keeps unvoiced consonants clear instead of gating them out.
- **Balanced stereo doubling with Spread.** The Double voice now shares the lead's constant-power level reference,
  starts at −3 dB instead of −9 dB, lifts smoothly with Spread so full spread matches the lead left and right (with room
  up to 0 dB on the slider to counter the Haas pull), keeps unvoiced consonants in both channels, and restores full
  low-end body as it spreads away from the lead.
- **Words after an instrumental break stay in their own section.** When Whisper misses the opening line of a section
  after a solo or interlude, the placement fallback no longer stretches that line back onto the decaying tail of the
  previous section, and no single word bridges a silence gap.
- **Harmony box polish.** Toggling a voice chip during an active Audition now updates the playing audition (or stops it
  when the last voice on that section is removed); Clear, Clear all, and unticking a voice drop saved word selections
  and spread for that voice/section; Double with Spread now follows chosen Words instead of panning the lead for the
  whole section; and unvoiced shift frames stay at 0 on octave-shifted voices.

## 0.0.83 (2026-12-09)

- **More natural harmony voices.** A harmony voice now glides from one interval to the next as a singer would,
  rather than stepping between them, and holds its interval through vibrato and short ornaments in the lead, so it
  no longer has the hard-tuned sound of a pitch corrector. Each voice wanders a few cents on its own, and a voice's
  tone is kept as it is moved. The shifter is built into every install: Docker, Windows, Mac and Linux.
- **A double that sounds like double tracking.** The Double voice is no longer a retuned copy: it is the lead itself,
  a little late, the delay drifting as a tape copy's did, so it is heard as a second voice rather than blending into
  the lead. A section with a double has a **Spread**, from both in the middle to the lead hard left and the double
  hard right, the lead as loud as it was in the middle.
- **The lead vocal's level in a harmony take.** The harmony box has a **Lead vocal** slider, −6 to +3 dB, which turns
  the take's own vocal down or up in the new take, its harmonies with it, so a take with a loud vocal can sit back,
  and a **Pan** that moves it from the middle, a double spread either side of it.
- **Create take with new harmonies goes back to the library,** as Render this score does, with the new take chosen
  while it is made, so it is plain that a take is on its way. Edit it to change its harmonies again.
- **A harmony take no longer hears its words again.** It keeps the words and pitch already found in the vocal it
  shares with the take it came from, so opening its harmony box starts no job on the GPU.
- **A mirror for Python packages.** Where pypi.org is blocked or slow, the Windows, Mac and Linux installers fetch
  Python packages from a mirror of it set in `PIP_INDEX_URL` (or uv's `UV_DEFAULT_INDEX`), and check that address
  in place of pypi.org. The check of each site the installer needs is tried twice before it stops.
- **The translated READMEs, whole.** Each of the eleven is now the full English one, section for section,
  with links into the guide in its own language, rather than a short summary.
- **The guide's Vocal harmony section** describes the double, Spread and the Lead vocal row in every language, and no
  longer shows a picture of an older harmony box. The README has a new screenshot of it.

## 0.0.82 (2026-12-08)

- **Harmony on the words you choose.** On a take with its audio, **Words** on a section with a harmony voice opens its
  lyrics with a row for each voice: press or drag along words to choose which ones that voice sings, so one voice can
  carry a whole chorus while another joins only on the ends of its lines. The words are placed by listening to the
  take's vocal, so they follow the singing rather than the score, and are written as the lyrics have them. A section
  where nothing is sung offers no voices. [Vocal harmony in the guide](app/static/guide.md#vocal-harmony)
- **Clearer harmony voices.** A third, and every voice below the lead, is now the retuned lead as it is, brighter and
  with clearer words.
- **The harmony box is wider,** with a section's voices side by side when choosing words, and a section's
  buttons kept together on its line in every language.

## 0.0.81 (2026-12-08)

- **Cleaner vocal harmony.** The harmony voices are retuned with Signalsmith Stretch, a cleaner pitch shifter than
  the one before, most of all where a voice is heard on its own, as a harmony stem. Where the sung pitch is lost for a
  moment (a consonant, a breath), a harmony now keeps its interval rather than dropping to the lead's own note.
  A voice taken up or down keeps the lead's tone, rather than sounding small and bright (or big and dark) the
  higher (or lower) it goes.
  The harmonies are dry now, like the lead, with their low end cleared and their top a little softer, so they sit
  behind the lead; any space is the mastering rack's, or the DAW's.
- **Quicker harmony auditions.** An audition heard again with another level, pan or voice beside it reuses the
  voices it has already retuned, so it comes back at once, and letting go of a Level or Pan slider while an
  audition plays carries it on with the new mix from where it had got to.
- **Harmony stems.** On a take with vocal harmony, **harmonies** in the Extract stems window adds each harmony voice as
  a stem of its own, dry (each line of the piano roll's Harmony lane too), and the vocal stem is then the lead alone, so the
  stems together make the take. They play on the take's card, and come in the zip and the DAW download like any
  other stem. [Vocal harmony in the guide](app/static/guide.md#vocal-harmony)
- **Fix: on Windows, the app's window could stay blank on a PC that also runs Yeufonic in Docker under WSL.** WSL
  can keep hold of the app's port on IPv6 localhost after the Docker copy stops, and the window waited on it; the
  window now opens the app's own address when that happens.

## 0.0.80 (2026-12-07)

- **Vocal harmony.** Add harmony voices to the sections you choose, sung by the take's own voice: a third or a fifth above, a third or a sixth below, an octave below, or the line doubled, each with its own level and pan. **Audition** a section first; **Create take with new harmonies** makes a new take and leaves the original as it is. A new song or cover can get its harmony as it renders, a take in a recorded voice can have YuE2's own voice sing it, and take files and AI agents (MCP) carry and add harmony too. [Vocal harmony in the guide](app/static/guide.md#vocal-harmony)
- **A Harmony lane in the piano roll.** Write harmony notes yourself, on just the words you want, up to three stacked on the tune, and the take's own voice sings them. **Move to Harmony** moves notes stacked on the tune into the lane. [The piano roll in the guide](app/static/guide.md#the-piano-roll)
- **The Score page has more room.** The chord chart starts hidden and shows when asked for, the score box can be widened or narrowed by its corner and keeps that width, and **Hide** puts the score's text away. **Expand**, which opened the same window as Piano roll, is gone.
- **A take kept inside another always shows that take's picture.** Its picture tools (Make a new picture, the Artwork studio, the default background) are no longer offered there, since a picture made for it did not stay on show; the picture is changed from the take it is inside. A take taken out again has its own picture as before.
- **Fix: takes holding other takes keep their shading** under the Slate style and in custom themes.
- **Render keeps the words a score already sings.** A score whose words match the lyrics (the same words in the same order) keeps them where they are, as arranged in the piano roll, instead of having the lyrics fitted to it again; notes added to the Vocal lane no longer move every word from the first verse on. A score with no words, or words that have since changed in the lyrics, is fitted as before. The same goes for a Jam pass that keeps the score.
- **Notes stacked in the piano roll's Vocal lane no longer garble the score.** A note written over the tune (a harmony) takes no word of its own, so the words after it stay where they were, and a note still sounding when the next begins is cut there rather than laid after it, so no bar runs past its length and the song keeps its timing. The roll says when the Vocal lane has stacked notes: a render sings one line from it, so they are not sung as a harmony.
- **A cover made into a song no longer replaces the cover.** With a cover open in the editor and **Song** chosen, **Render this score** (or **Sing with new words**) makes a new song from a prompt beside the cover, with the cover's score and the words and style as edited; before, it rendered over the cover's own audio.
- **The Starter Pack installs again after its space is deleted.** Deleting the space moves its takes to Trash, and installing the pack again then found them there and added none, leaving an empty space. A demo take found in Trash is now replaced by the pack's own copy; one in any other space is still left as it is.
- **`--demos --reinstall`** fetches the Starter Pack again when it is already installed, to bring back demo takes deleted or in Trash: `sh scripts/fetch-models.sh --demos --reinstall` on Docker, `yeufonic setup --demos --reinstall` on Linux, `setup.sh --demos --reinstall` on macOS, and on Windows by ticking the Starter Pack again in the installer once it is installed. Takes still in a space, edited or not, are left as they are.
- **Write a new plan no longer empties a take you can play.** On a take that has audio, the new plan is written into a new take beside it, so the take keeps its score, and a plan that fails, fails on the new take. A take with no audio yet is still planned again in place.

## 0.0.79 (2026-12-03)

- **The Artwork studio.** Press **A** on a take, or choose **Artwork studio (A)** in the editor's Picture menu or **Fine-tune (A)** under a card's picture, to shape its picture in one window. The **Prompt** tab builds the prompt from the default style or one of your own, the title, style and words, and visual directions of your own, or sends a prompt of your own as written, with a draft from the take to start from; under both, a title the model letters into the picture and the look of a worn sleeve. The **Text** tab lays text over the picture: a title and an artist line in tabs of their own, and more lines if wanted (quick layouts that set both lines and are found as they were left on going back to one, fonts, colours, shadows, outlines, backings, a sleeve border, dragged into place or set at an anchor point), saved onto the cover as it changes, with the clean picture and the layout kept, so the text can be changed or taken off later. The **Model** tab chooses the prompt writer, the image generator and a seed for this picture, and can make them the defaults for every take. **Upload** and **Download** take a cover in or out. **Previous covers** keeps the take's last twelve pictures, larger when pointed at, and brings one back with a click, any text on it still editable. Text that could not be saved (while a new picture is being made) is never lost without asking, and removing a previous cover, clearing a prompt or text, and replacing text with a layout can each be undone.
- **Text on a take with no picture waits for one.** Text laid out in the Artwork studio on a blank cover or the default background is kept as the take's layout, not made into a cover of text alone, and goes onto the picture when one is made or uploaded. Previous covers only ever hold pictures.
- **Use the cover's text on other takes.** **Use on other takes…** in the Text tab puts the cover's text (artist, lettering, places, border) on the other takes of the space that are ticked, each with its own title, and takes it off those left unticked, after asking; **All** and **None** tick or clear the list.
- **Download without the text.** Under **Clean base**, the studio's **Download** saves the picture without its text.
- **Saved files carry the cover.** A FLAC or MP3 saved from a take has its picture as the front cover and the Artwork studio's artist line as the artist; a WAV has the artist.
- **J and A by the player.** Once a take is chosen, **J** opens it in Jam and **A** in the Artwork studio, beside **?**, **M** and **V**. J lights up when the take has Jam passes, A when it has a picture.
- **The default background keeps the picture it replaces.** It goes among the take's previous covers, where it can be brought back, and the ones already there stay.

## 0.0.78 (2026-12-02)

- **Fix: some antivirus programs blocked the 0.0.77 Windows installer.** Kaspersky took the new setup window for a PowerShell trojan, and Windows then said it could not access the file. The window now starts setup without the patterns that set it off, and Kaspersky passes it.

## 0.0.77 (2026-12-01)

- **Smaller graphics cards, down to 4 GB.** With the yue2.cpp engine and its Low-VRAM size (Q5), Yeufonic makes songs, covers and instrumentals on a 4 GB RTX 30-series card or newer: songs of up to about two to three minutes, no LoRA training, and lyric drafts and pictures from an external LLM. We tested it on a larger card held to under 3 GB free; expect a 4 GB card itself to be slower. yue2.cpp has two more sizes of YuE2: Compact (Q6, 2.9 GB) for 6 GB cards and Low-VRAM (Q5, 2.6 GB) for 4 GB cards, on every installer and with `fetch-models.sh --cpp-model`. They run with a smaller context, which the song's score, words and style share with the music, so they hold shorter songs: a plan too long for them says how much will fit, and a take that stopped there says so, rather than being rendered again. ComfyUI has a low-VRAM mode for 6 to 8 GB cards (the low-memory model with `--lowvram`, the models unloaded when idle and stems separated on the CPU), which the installers now accept on a 6 GB card, and which can be taken back out (`--no-low-vram`). Each preset changes only its own switches in settings.ini or `.env`, and the Windows installer no longer refuses a card under 8 GB for yue2.cpp.
- **A new Windows installer.** The installer is a window of its own, in four steps (welcome, setup, install, done): it names the graphics card and recommends an engine and model size for it, shows each part as installed or not with what it would download, and runs the whole setup inside the window, its progress and log included, with no terminal window. Cancelling stops all of the setup, and a download that comes out the wrong size says by how much.
- **Fade out the end.** A fade button at the right of the player fades a take out over its last seconds, for one that stops abruptly: one click turns it on at the length set in Settings → Audio, Takes & Stems (**End fade length**), and its pop-up changes the length or turns it off. Each take keeps its own. Nothing is written to the take's audio: the player plays the fade, and a file saved as FLAC, WAV, MP3, video or for a DAW has it.
- **A song opened with its score offers Render this score first.** Edit and render again on a song that has been rendered now puts Render this score at the foot of the editor as the main button, with Write new score plan beside it (a new tune, in a new take), so a take can be heard again with a new voice, a new LoRA or other settings, keeping its tune and its seed; it makes a new take and the original stays as it is. Before, only the Score page offered it. The same layout shows for a song planned but not yet rendered. A new song keeps Write score plan as the main button.
- **Another voice for the same tune.** A score's melody is sung where it is written, so a song planned for a female voice stayed female when rendered again with a male one, whatever the style, LoRA or seed. When the editor's style asks for the other voice than the take's, a tick box beside Render this score moves the sung melody first: an octave by default, which leaves the backing as it is, or a smaller step chosen from its list, which moves the song's key with it.
- **A LoRA's learned styles leave out their song's key.** The key in a learned style's caption is for training; the planner does not follow a key in the style, so it no longer goes into the Style box. The key lock chooses one. The tempo stays, since the planner mostly follows it.
- **Rename from a pencil.** A pencil after a take's name, shown while the pointer is over it, renames the take in one click; double-clicking the name still does.
- **Jam: a pass in the other voice.** Choosing a male or female voice other than the Seed's takes the Seed's own voice words out of the style, puts the chosen voice near the front, and holds the render slightly closer to the style, so the new voice comes through.
- **Fix: a recording's quick transcription could stay "Queued for transcription"** until something else reloaded the list, when it started and finished between two of the page's checks.
- **Fix: Show in folder, in the update window, seemed to do nothing.** The Downloads window opened behind Yeufonic's, a new one at every click; it now comes to the front.
- **Fix: Linux and Mac setup could stop to ask whether to replace a Python environment.** An environment built on a Python found elsewhere on the computer broke when that Python was removed. Setup now uses only the Python it installs itself, and replaces a broken environment without asking.

## 0.0.76 (2026-11-29)

- **Fix: a cover's words did not follow its rearranged sections when some blocks were only a heading.** Words holding a heading with no lines, such as [Intro] or [Bridge] over an instrumental passage, stayed where they were when a section moved, and the note asked for them to be moved by hand. Headings now pair with the wordless sections, or go with the words after them.

## 0.0.75 (2026-11-29)

**A take as a recording.**

- **A take as a recording.** **Use as a recording**, in a take's Save dialog, makes the take, as it plays, a recording with its score and words, ready to cover or play as an instrumental with nothing run again. It is listed under **From takes** in the recording picker. The take and the recording share one file, so it takes no extra space, and deleting either leaves the other.
- **Rearranging a cover's sections.** A section's words move, copy and go with it; a section with no sung notes has none. A **Reset** button beside the Structure heading undoes the rearranging, for covers and instrumentals from a recording, and a rearrangement is no longer saved over the recording: it goes into the cover or instrumental made from it.
- **Fix: a rearranged cover sang the wrong words.** Making a cover renamed the score's sections after its words, so sections moved without their words were named, and sung, as other sections, and the names drifted further with each cover. A score now keeps its own section names (a MIDI import or a hummed recording still takes them from its words), and a section with only a stray sung note or two is given no words.
- **LoRAs on the Corpora page.** Every style LoRA installed is listed there now, in two sections: yours (trained here, or brought in with Import LoRA) and third-party ones (the Starter Pack, or put in the folder by hand). With training, yours sit beside the corpora.
- **Corpora without training.** With the yue2.cpp engine, or with training switched off, **Corpora** is in the menu and lists the style LoRAs installed: import one, look through the styles each learned (**Use in a new song** opens a song with the LoRA and the style, **Save as a style** keeps it), download one to share, or delete it. Making and training corpora still need ComfyUI with its trainer.

## 0.0.74 (2026-11-28)

- **Jam: a pass opened in the editor renders its own score.** The editor's main button wrote a new plan, which made a different song from the pass; it is now **Render this score**, keeping the pass's melody and chords as **Full Song** does. **Write a new plan** on the Score page still writes a different one.

## 0.0.73 (2026-11-28)

**Faster all round.**

- **The library page** loads a small fraction of the data it did, and an open tab polls far less: small copies of take pictures behind the cards, cards out of sight drawn only as they come near, and status checks that no longer resend what has not changed.
- **Playback** in the library is smooth, and the page does next to nothing while idle.
- **The take list** answers several times faster.
- **Renders on ComfyUI** finish sooner: the final audio decode takes a moment instead of many seconds, with exactly the same audio (Docker: `docker compose build engine`).
- **Recorded voices** sing each take several seconds sooner: the voice service stays ready between takes (Docker: `docker compose build voice`; `VOICE_WARM=0` keeps the old way).
- **Normalising** a take is about three times faster.
- **Start-up** is quicker and the app uses less memory; database writes no longer wait on the disk.

**Jam**

- A die beside **Roll** rolls with a new seed, every setting kept.
- **Sync** is on by default once there are two tracks; **Shift+0–9** switch to Pass #10–#19.
- **Write lyrics** in Jam's **Lyrics** popup, with a note that new words may need **Plan & Roll**.
- **Editor** on a pass opens it in the editor to tweak into a take of its own; Esc comes back to Jam.
- Jam's top bar shows what the engine is doing outside the Jam.
- Leaving or reopening Jam while a pass plays hands the song over without a glitch, and the Seed's card (and its **J**) pulses while one of its passes plays.

## 0.0.72 (2026-11-27)

- **Per-pass lyrics editing in Jam.** Added a **Lyrics** button in Jam's **Vocals** row that opens the full lyrics editor popup (**Lyrics for next roll**, with section-tag chips, word count, and **Reset to Seed**) without cluttering the Jam console or modifying the Seed in the library. Small word or line tweaks that fit the existing meter keep the melody on **Roll**, while wholesale lyric rewrites can produce garbled vocals on a locked **Roll** and may need **Plan & Roll** (which writes a wider melodic variant of the Seed — or start a new take in the main editor). Edited lyrics are stored per pass: switching Base between the Seed and any pass restores that pass's words, Roll History displays a **Lyrics edited** chip, and **Full Song** carries the promoted pass's lyrics. Instrumental Seeds can also have lyrics added manually in Jam, enabling the vocal modes and automatically planning a vocal melody. Also added **Write lyrics** inside the main editor's expanded lyrics popup, reset Jam pass numbering to `#1` once all scratch passes are deleted, cleared stale deleted voice IDs from older sessions, and deduplicated repeated Vibe style tags. See [Guide → Jam](app/static/guide.md#jam).
- **Jam Sync number shortcuts (`0` and `1–9`).** While **Sync** is enabled in Jam's Roll History, press **0** to jump instantaneously to the Seed or **1–9** to jump straight to the matching **Pass #1–#9** at the same playback position (and make it the Base), using the same Web Audio gain-ramping switch as **Compare**. Documented in **Hot keys (`?`)** and [Guide → Jam](app/static/guide.md#jam).
- **Atomic waveform peak cache writes.** `ensure_peaks()` now writes `.peaks.json` via a temp file and atomic `os.replace()` and recomputes if a cache file is truncated or unreadable, preventing intermittent HTTP 500 errors on concurrent `/peaks` requests.

## 0.0.71 (2026-11-27)

- **Jam Roll History Sync instant-switch playback.** Enable **Sync** on the **Roll History** header in Jam to decode the Seed and finished passes into memory (using the same Web Audio gain-ramping engine as **Compare**) so pressing **Play** on any card, clicking **Previous / Next** in the bottom transport bar, or stepping with **Shift+Left / Shift+Right** switches instantaneously at the exact same point in playback. Integrates cleanly with waveform seek, playback speed, volume/mute, and **A–B** loop (so you can loop a single verse or chorus while flipping between passes), caches waveform peaks for instant swaps, and hands playback smoothly to and from the main player when toggled or when Jam closes. See [Guide → Jam](app/static/guide.md#jam) (*Building on a pass*).
- **FLUX 3 Image Klein with the `yue2.cpp` engine and GGUF helpers.** Take pictures can now be drawn by FLUX 3 Image Klein beside `yue2.cpp` in `stable-diffusion.cpp`'s pinned picture server (`flux3-klein` recipe, 16 steps, CFG 1, euler), using the ungated `flux3-image-klein-Q8_0.gguf` (or smaller quants) and `Qwen3VL-4B-Instruct-Q4_K_M.gguf` alongside the shared FLUX.2 VAE. Added one-command download helpers with verified SHA-256 checksums across Docker (`sh scripts/fetch-models.sh --cpp --flux3`), native Linux (`yeufonic setup --engine yue2cpp --picture-model flux3` and the interactive `yue2.cpp` picture-model menu), and Windows (`setup.ps1 -InstallDir <folder> -Engine yue2cpp -Flux3`), plus step-by-step per-platform manual model install instructions across the user guide, all 14 translated guides, and `docs/ENGINES.md`. Choose it under **Settings → Take pictures: model**; see [Guide → A picture for each take → Two ways to draw](app/static/guide.md#two-ways-to-draw-flux2-klein-on-this-pc-or-an-external-llm) and [Choosing an engine](docs/ENGINES.md).
- **Starter Pack Hugging Face fallback mirror.** Added a full Hugging Face mirror (`https://huggingface.co/pshields/yeufonic-starter-pack/resolve/main`) as an automatic sticky fallback across Docker, Windows, Linux, and macOS whenever `media.yeufonic.com` (Cloudflare R2) is unreachable or resets connections mid-transfer. See [Guide → The library → Spaces](app/static/guide.md#spaces) for Starter Pack setup options.
- **Native Linux installer custom-directory detection.** Running the Linux `.run` installer, `install.sh`, or `setup.sh` without `--install-dir` now follows an existing `~/.local/bin/yeufonic` symlink (or the install folder `setup.sh` resides in) instead of creating a second copy in `~/.local/share/yeufonic`, and strips trailing slashes from install paths. See [Guide → Native Linux](app/static/guide.md#native-linux) and [linux/README.md](linux/README.md).

## 0.0.70 (2026-11-26)

- **Custom theme JSON export and import.** Export any custom theme to a portable `.yeufonic-theme.json` file (colours, gradients and base theme, with no install-specific IDs) or import one directly from **Settings → Theme** (**Import JSON** / **Export JSON**) or inside the **Custom Theme Builder** (where importing loads the file into the live preview before saving). Name collisions and reserved built-in names are resolved automatically on import, and new `GET /api/themes/{id}/export` and `POST /api/themes/import` endpoints are available for automation.
- **Readable user guide on Light and custom themes.** Fixed hardcoded light-grey body text (`#d9d9e3`) in `/guide` so paragraphs, lists, headings and blockquotes follow the active theme's text tokens across Light, Studio, Dark, High contrast and saved custom themes, and update live if the theme is switched in Settings while the guide is open.

## 0.0.69 (2026-11-26)

- **Starter Pack demo library across Docker and native installers.** An optional Starter Pack download installs curated, ready-to-play and editable demo takes into a **Starter Pack** space with their artwork, mastering settings, cover recording, voice and style LoRAs (skipping any LoRA or voice already installed, and never overwriting existing takes). Available via `sh scripts/fetch-models.sh --demos` on Docker, `--demos` / `--no-demos` on native Linux and macOS, and a **Starter Pack (demo songs)** component in the Windows installer — enabled by default for fresh installs and unticked by default for existing Yeufonic users.
- **480L Mastering Reverb module and classic presets in the Mastering Rack.** A new mastering-ready reverb inspired by the Lexicon 480L, featuring 6 base algorithms, switchable 12/24 dB/oct pre-reverb HPF and LPF, Mid/Side input and output matrices, a dry-sidechained Dynamic Wet Ducker with an 8-LED gain-reduction meter, stereo width (0–150%) and 24 dB/oct Mono-Maker, linear-phase Dry/Wet mix with **Mastering Scale** (0–10% fine control), **Delta (Solo Wet)**, classic 6-fader LARC view vs All-in-One Mastering View, and 32 classic 480L v3.0 bank and mastering presets with `<` / `>` steppers.
- **Custom Theme Builder (#82).** Design, save, edit and delete custom themes directly from Settings with per-colour tints, shades and surface gradients, live Main, Editor and Jam previews matching Slate and Backdrop modes 1:1, and properly scoped play-button gradients.
- **Custom picture prompts and direct prompt mode (#81).** Changing **Take pictures: art style** in Settings no longer appends the built-in Hipgnosis everyday-object brief or ring-wear text. **Make a new picture with a new prompt** now defaults to **Draw this prompt directly** (sent straight to the image model, skipping the LLM, art style and Settings prompt), with a toggle to **Use as art style**, and Settings adds a **Prompt mode** (`prefix` vs `replace`) for **Take pictures: own prompt**.
- **Visualizer picture options menu.** Clicking the picture button inside the visualizer now opens the same three options as full view (**Make a new picture**, **Make a new picture with a new prompt**, and **Use the default background**), with live generation status, fullscreen compatibility, and immediate artwork clearing when returning to the default background.
- **Per-voice RVC cleanup controls and `.rar` voice import.** Added vocal tail cleanup and RMVPE pitch-plunge gating with per-voice **Tail gate**, **Voicing**, and **Pitch floor** controls in the Editor, Jam, and Voices panels (saved in take recipes and Full Song snapshots, and documented in the guide and README). Voice import now supports `.rar` (WinRAR RAR4/RAR5) archives alongside `.zip`, `.pth` and `.index` files.
- **Jam defaults and layout improvements.** Jam passes now default to **Polished (32 steps)** (with **Draft (24 steps)** optional), Jam console columns can be resized by dragging like the Editor, recorded **Voice settings** (with **Reset to defaults** in its header row) and **Feel** collapse cleanly, and Jam Full Song takes snapshot all 13 effective voice settings.
- **Smaller UI fixes.** Kept the take-sheet **Edit and render again**, **Play / Pause** and **Jam** buttons fixed-width on one line so toggling playback no longer shifts the left panel vertically; added horizontal clearance to the library pane so rightmost cards do not clip.

## 0.0.68 (2026-11-24)

- **Unified bottom player across Jam and the editor.** The main bottom player bar now stays visible and interactive beneath both Jam and the editor, removing Jam's separate top player bar and the editor's mini-player so their columns reclaim the vertical space. Opening or closing Jam or the editor never interrupts playback, and Jam passes play through the main player with its waveform, Mastering Rack, Visualizer, A–B loop, speed and volume (looping seamlessly while Jam is open, with Previous/Next and **Shift+Left / Shift+Right** stepping through Roll History passes).
- **Click the pulsing title link to jump to what is playing.** While audio is playing, the title link at the bottom left pulses gently to show it is clickable; clicking it always takes you straight to the currently playing take in its space (closing Jam or the editor if open) — or re-opens the Jam page where it was created when a Jam pass is playing.
- **Jam defaults and shortcuts.** **Same seed** is now ticked by default on the Jam page, **F** toggles fullscreen from Jam (alongside **Space**, arrows, **Shift+Left/Right**, **V**, **L**, **?** and **Esc**), and the **Hot keys (?)** window and all 15 user guides have been updated for the unified player and Jam shortcuts.

## 0.0.67 (2026-11-23)

- **Jam starts at the Seed's tempo.** With no tempo lock, a Jam took 100 BPM rather than the tempo in the take's
  score, and the Tempo control stopped at 165; it now reads the score (or the style) and runs from 40 to 240, as the
  editor's tempo box does.

## 0.0.66 (2026-11-23)

- **Jam: a Feel card for sculpting the sound.** Beside the Vibe pad: **Key** (move the melody and chords), **Start at**
  (a short pass plays from a section, such as the chorus), **Performance** and **Style grip** (in place of the pad's
  choice), **Polish** (more steps over a pass), **Chords** for Plan & Roll, and a recorded voice's likeness, formant and
  blend. **Same seed** makes the next pass with its base's seed, so it differs only by what was changed. **Reset to
  defaults** puts the card back.
- **Jam: the pass played is the base**, as is a new pass when it fades in; the pass length is chosen in the top bar
  for each Jam (starting at the one in Settings); a take with Jam passes shows a lit **J** on its card that opens its
  Jam.
- **Jam: a star on each pass** marks the ones you like, to find them among many. It belongs to the Jam, not the
  library's star.
- **Jam: name a full song as you render it.** The confirmation shows the new take's name, selected, ready to change.
- **Jam keeps the Seed's tempo** when a style is chosen or a LoRA's song is clicked: they set the sound, and only the
  Tempo control moves it.
- **Jam no longer opens the editor.** A pass's **Editor** button and the **E** key are gone. The editor's changes
  never reached the Jam (a tempo set there applied only to the editor's own next render), and **E** opened the pass
  playing rather than the base. To work on a pass in the editor, make it a **Full Song** and open that take.
- **Jam guide: short passes as sketches.** The guide now explains that a short pass is a sketch of the direction rather
  than an audio clip extended by **Full Song**, why instrumentation and mix can shift at full length, and why `yue2.cpp`
  stays noticeably closer to the pass than ComfyUI.
- **Jam from an AI agent.** Two new MCP tools: `jam_roll` rolls a short pass of a take with a new sound (its
  melody and chords kept, or with a new plan), or makes a pass whole as a Full Song with that pass's seed;
  `list_jam_passes` lists the passes. A pass's short id works in any tool. Passes made this way do not appear in the Jam
  window's Roll History.
- **A Yeufonic preset in the mastering rack.** A factory preset made by ear: the highs lifted well up, the low mids
  lifted on the parametric equaliser, the imager wide with its bass, no compressor, and the limiter catching the peaks.
- **Mastering rack indicator fix.** Switching to a take with no mastering settings of its own no longer briefly lights
  its **M** badge with the previous take's settings.
- **Advanced take settings show what is set.** As the Sampling boxes already did, a box at its default is empty and
  shows the default muted, and a value you set is bold. Emptying a box puts it back to its default.

## 0.0.65 (2026-11-22)

- **Jam (#79).** A studio console for giving your takes another spin without stopping the music. Open it from a take
  (**Jam** on the take panel, or **J**), then:
  - change the sound, the mood, the tempo or the singer, and **Roll** a short pass that keeps the song's melody and
    chords;
  - use **Plan & Roll** for a new arrangement;
  - click any pass to build the next roll on it;
  - make the one you like a **Full Song** in your space.

  The [guide](app/static/guide.md#jam) explains it all.
- **Pickers redesigned.** The editor's dropdown pickers have a search box, folding groups and badges.
- **Upstream YuE2 LoRAs are converted on import.** A standalone LoRA in the YuE2 authors' own format used to be
  read as "not a YuE2 LoRA" and hidden from the Style LoRA list. Import now fuses it, without loss, into a file both
  engines load, says so while it works, and refuses a file that is not a YuE2 LoRA, or has the wrong shapes, before
  anything is written to `models/loras`.
- **3D Space measured its tone too early.** Chromium loads its spatial audio data in the background the first time,
  and a busy computer could measure before it had, leaving one speaker out and the tone colour skewed for the
  session. It now waits for the data and measures one thing at a time.
- **Smaller fixes.** Inputs share one recessed look in every theme; the Corpora and Voices filters no longer hide
  cards in the Studio Slate theme; the Trash row stays below the space list when the list scrolls.

## 0.0.64 (2026-11-20)

- **Native Linux installer without Docker (#77).** Linux users with an NVIDIA GPU (`x86_64`, glibc 2.28+) can now
  download a single self-extracting installer (`yeufonic-<version>-linux-x86_64.run`) from the release page and run
  Yeufonic natively without Docker or `sudo`, with a choice of the ComfyUI or `yue2.cpp` engine, interactive setup
  and engine switching (`yeufonic setup`), detached background running (`yeufonic start -d`, `stop`, `status`,
  `logs`), and portable Linux binaries for FluidSynth and `yue2.cpp`. See `linux/README.md`.
- **Trash space for deleted takes and spaces (#78).** Deleting a take (or deleting a space that holds takes) now
  moves its takes into a built-in **Trash** space at the bottom of the space list rather than deleting them
  immediately or dumping a deleted space's takes into Default. Takes in Trash stay out of playlists and search,
  show Play, Restore and Delete permanently, and can be restored individually or in bulk (using checkboxes or
  **Select all**). Deleting a take from Trash, pressing **Empty Trash**, or reclaiming **Takes in Trash** in
  **Settings → Storage** removes its audio, stems and artwork from disk permanently.
- **Opt-in FIBO 2.0 take-picture model across all installers.** Bria's FIBO 2.0 with its turbo add-on (ComfyUI
  engine only, CC BY-NC 4.0 non-commercial use only) can now be chosen during setup instead of downloaded by hand:
  tick **FIBO 2.0 (take pictures)** in the Windows installer (`setup.ps1 -Fibo`), choose **FIBO 2.0** in
  `yeufonic setup` on Linux (`--picture-model fibo2`), answer yes or run `setup.sh --fibo` on macOS (full-precision
  BF16), or run `sh scripts/fetch-models.sh --fibo` with Docker.
- **Hot keys button in the transport bar.** Added a **?** button beside **M** and **V** at the bottom left to open
  and close the Hot keys reference with a click as well as the `?` key.
- **Storage lists the training checkpoints of every corpus's LoRA.** It looked for them under the corpus's name, so a
  LoRA named otherwise (trained before the corpus was renamed, or under its trigger word) had its checkpoints missed,
  both in Storage and in the corpus's own checkpoint list. They are now found under the name the LoRA has.
- **Storage lists checkpoints whose corpus is gone, and greys out "Tick the ones that cost nothing" when none are free.**
  A LoRA's training checkpoints stayed in the LoRA folder after its corpus was deleted, and nothing offered to remove
  them. Storage now lists them by LoRA (keeping the finished LoRA), and disables the free-items button when nothing
  listed is cost-free to remove.
- **The Windows app no longer fails to start now and then with "The app did not start within 3 minutes" (#76).** When a
  connection to the app was dropped before it was accepted (the launcher's own check, while the app was still
  starting), Python's Windows event loop logged "Accept failed on a socket" and stopped listening, so the app ran on
  with nothing able to reach it. A dropped connection is now logged as a warning and the app keeps listening. The
  launcher's checks also no longer go through a system proxy.
- **Changing Harmony or Plan variety on a planned instrumental writes a new plan.** Both steer only the planner, so
  with an instrumental open, changing them and pressing Render this score played the same plan again and gave a take
  that sounded almost the same. The main button now becomes Write a new plan when either differs from what the take's
  plan was written with: a new plan from the same structure, in a new take, the open one left as it was.

## 0.0.63 (2026-11-18)

- **Write a new structure for an instrumental that already has a plan.** An instrumental open in the editor lists the
  sections of its score, which can be moved, copied or removed but not rewritten. **Write a new structure** under the
  list turns it into the editable structure a new instrumental has, starting from the take's own sections and
  lengths: add, remove, rename and reorder them, then **Write score plan** writes a new plan into a new take, leaving
  the take that was open as it was. **Back to this take's sections** returns to the list.
- **A new instrumental starts with no recording.** After an instrumental from a recording had been open, a new
  instrumental kept that recording and showed its sections instead of the structure to fill in.

- **Instrumental chosen with a song open makes an instrumental of it.** With a song or a cover open in the editor,
  choosing Instrumental showed its score's sections and offered Render this score, which rendered the song again. The
  button is now Make an instrumental: a new take that plays the song's score with no vocal, the song left as it was,
  as the score panel's Make an instrumental does.

## 0.0.62 (2026-11-17)

- **An instrumental keeps to the sections you give it.** With Sections or Timed sections, the planner took the list as a
  suggestion and wrote its own shape, often a fraction of a long structure (6 sections of 23, three minutes of ten). It
  now writes the sections listed, in that order and no others, as a song does with Follow this structure exactly. The
  planner still decides each section's length, so timed sections set the order and the names more than the seconds,
  and a very long structure can still end early where the planner reaches the most it can write in one plan.
- **A new instrumental starts from the usual sections.** It kept the last instrumental's list, so after a long one every
  new instrumental started with dozens of sections. It now starts from intro, verse, chorus, verse, chorus, bridge,
  chorus, outro, and keeps only the way the structure is given (Let YuE2 decide, Sections or Timed sections).

- **A score written by hand is no longer cut off at six minutes.** The length cap rises to fit a song's plan, and a
  cover's to fit its recording's score, but a score typed, pasted or edited longer kept the cap the take started with,
  and the render faded out there (six minutes unless Settings say otherwise). It now rises to fit any score when the
  take is rendered, unless you typed the cap yourself.
- **An emptied Length cap box no longer means a cap of six minutes.** Clearing the box was read as a cap of 360 seconds
  typed by hand, whatever Settings said, so a long plan was turned away against it. An empty box is now no cap of
  anyone's: the take gets the one in Settings, which rises to fit a longer plan, and the box shows it again.
- **Lyrics too long for the length cap say so.** Lyrics of many sections, with Follow this structure exactly on, can
  ask for a plan of a quarter of an hour, which is turned away when it runs far past the cap; the message called the
  plan unreadable and suggested Harmony Familiar. It now says how long the plan came out and which cap it was over,
  and to use fewer sections or raise the cap. A plan that runs on past short lyrics keeps the old advice.
- **A corpus song's style suggestion can be used straight away.** Under the suggestion in a song's review, **Use in a
  new song** opens + Song with that style in the Style box, and **Save as a style** keeps it in the style list under a
  name you give it. Before, it had to be copied out by hand.
- **The editor's columns can be widened and narrowed.** Drag the bar between two columns to give one more room and its
  neighbour less, down to a width each keeps its controls readable at; double-click the bar for the usual widths. The
  widths are kept in the browser. A wider first column also widens its style list, so more of each style shows.

## 0.0.61 (2026-11-17)

- **Mac: LoRA training works.** Both halves of a style LoRA now train on a Mac's GPU, so the Train window is on there
  as everywhere else. ComfyUI loads the model straight onto a GPU that shares the computer's memory and leaves it
  there, and its weights stayed inference tensors that training cannot use; the trainer now copies them first, on a Mac
  only, so training on an NVIDIA card is as it was.
- **Mac: the yue2.cpp engine.** `setup.sh --engine yue2cpp` sets the Mac up with yue2.cpp in place of ComfyUI, as the
  Windows installer can: yue2.cpp's server and stable-diffusion.cpp's, built by us for Macs on macOS 14 and later,
  with Ollama for Gemma beside them. Lyric drafts take seconds there instead of minutes, and pictures much less
  memory; songs render at about the same speed, and LoRAs are not trained.
- **Mac: recorded voices.** The setup window asks once whether to set up recorded voices, as the Windows installer
  offers them (`setup.sh --voices` later), and the app then starts the voice service beside the engine. A voice
  trains and sings on the Mac's GPU: RVC, at the commit the other installs use, gets a small patch of ours that lets
  it, and the separator runs there too, with Metal's missing operations on the CPU.
- **Mac: hearing the words of a song is several times faster.** Whisper now runs on a Mac's GPU (Apple silicon),
  with the same lines and timings as on the CPU, which it falls back to if the GPU fails.
- **Mac: the setup offers the style LoRAs.** The setup window asks once whether to fetch the 39 style LoRAs by their
  authors that the Windows installer and Docker can fetch, with their descriptions, and remembers the answer
  (`setup.sh --loras` later). A LoRA file already in the folder is left as it is.
- **Mac: MIDI files can be heard without Homebrew.** FluidSynth publishes no macOS build, so the setup now fetches one
  of ours, built unchanged from FluidSynth's source as a single program, where before a Mac needed Homebrew's.
- **Mac: take pictures no longer hold up the engine for minutes.** With the ComfyUI engine on a Mac, Gemma runs on the
  CPU, so a picture's description took minutes and every job behind it, stems and lyric hearing among them, waited.
  There the default describer is now the take itself; Gemma still describes when it is chosen.
- **The full-quality model for yue2.cpp can be chosen when installing.** With yue2.cpp, the installer's model size
  choice is now that engine's own: Low memory (Q8), ticked to begin with as before, or Full quality (BF16, 7.2 GB),
  which needs about twice the video memory. Each engine keeps its own choice, a size already downloaded is kept, and
  a file of your own named in settings.ini stays unless Full quality is chosen. On a Mac, `setup.sh --cpp-model bf16`.
- **yue2.cpp: LoRAs work with the full-quality (BF16) model.** With the BF16 file chosen (`YUE2CPP_MODEL`), any
  LoRA that changes the sound, the instrumental and Realaudio ones among them, stopped the render with "llm2vae.bias is
  not staged by this model". yue2.cpp turns that file's small tensors into full precision as it loads them, and the
  LoRA merge then could not find them; a patch of ours lets it.
- **yue2.cpp: a picture no longer fails after one that stepped aside for a song.** A take picture that gave way to
  song work could go on drawing on the picture server, which then refused the next picture's model with "model_busy",
  and that picture failed. Pictures beside the yue2.cpp engine are now drawn one at a time, and a picture waits for the
  server to finish one it was asked to cancel.
- **Windows: the taskbar shows Yeufonic's icon again.** A test build of the installer gave its window the same
  taskbar identity as the real install's, and once it was removed Windows kept showing a generic icon for both. The
  window now has an identity of its own (and a test build another), so the button shows the Yeufonic logo.

## 0.0.60 (2026-11-15)

- **Take files that carry a take whole** (#60). Save → Take has a **with its recording** tick for a take made from a recording: the
  recording as uploaded goes in the zip under `recording/`, beside the recipe and any audio format chosen. **Import
  take** (and dropping on the library) takes such a zip, or a take file chosen with its recording. A take arrives as
  the kind it was saved as, every setting kept, so an imported cover renders as the original did: its recording joins
  the library (or the same one already there is used) and the cover is linked to it, and with its audio it arrives
  done. A cover imported without its recording renders its own score, and is linked to it once that recording is
  imported or chosen for it in the editor. This replaces importing a cover as a song with its recording's settings
  left behind.
- **The editor's header button is Advanced+,** so it is not taken for the Advanced section in the editor's column.
- **Saving a take shows its progress in the top bar's job pill,** as a render does: "Saving “Night drive” · Making
  the MP3 · 42%", or the stage for a mastered file (mastering in the page, then making the file) and for a DAW zip.
  The file is made in the background and fetched once it is done, instead of a download that said nothing until it
  arrived. While the engine is busy, the save is named under its job.
- **Advanced uses every number as typed, unless the engine cannot take it.** A value outside a setting's usual range
  turns its box amber and is still used, for experimenting. One the engine would refuse (past its own limits, or a
  fraction where it takes whole numbers) is set to the nearest value it takes once the box is left, and the box says
  so; the server refuses such a value from anywhere else. Before, the Sampling and Follow the style/CFG boxes pulled
  any value outside their usual range back without a word, and the other settings quietly sent their default.
- **Make a new picture with a new prompt.** Beside Make a new picture in the editor's Picture menu, under the whole
  picture and on a card with no picture: it asks for the art style of that one picture, starting from the one in
  Settings, and uses it in that picture's place only. Settings stay as they are, and the log names the style used.
- **Sampling values by number** (#72). Advanced has a folded **Sampling** section at its foot with the planner's and
  the music stage's temperature, top_p, top_k and repetition_penalty. A blank box follows Plan variety or the
  Interpretation and shows its value; a value typed replaces that one alone. The values are saved with the take and its
  recipe file, Sing again and Try more keep them, and the card says *(custom)* beside the Plan or Interpretation they
  change. Variations has a tick to keep the music stage's values on every variation; left off, each is heard as its
  interpretation alone. Values away from the presets can make a plan come out unreadable or a render fail (a high planner
  temperature with a livelier Plan variety, for one): Reset to defaults puts them back, and the log names the values a
  failed plan or render ran with.
- **Follow the style is labelled Follow the style/CFG,** the name it goes by elsewhere.
- **A take made from another no longer copies its note** (Sing again and Try more copied it).
- **The editor's foot offers Render this score** for a song whose plan is ready and not yet rendered, such as an
  imported take, beside Write score plan; the score's own row loses its copy meanwhile.
- **Hovering a take's lit pen shows its note** in a card like the picture's, and a click on it edits the note.
- **Notes on takes** (#71). The pen among a card's small buttons, and in the editor's top row, opens a box for a
  note of your own on the take: what it is for, the part to keep, what to cut. The pen is lit while the take has a
  note, and its tip shows it. Search takes finds takes by their notes, and a take's recipe file carries its note; a
  recipe from before notes imports as it did.
- **A new title in the editor stays with the new take.** The title box renames the take open in the editor as it is
  typed in; when the editor is then left by making a new take (Write score plan, Create cover), the take it was
  made from gets its own name back. Leaving any other way (Escape, Close) keeps the rename.
- **Search the recordings** when choosing one for a cover: a box at the top of the list finds recordings, uploads and
  corpus songs by every word typed, and Enter picks the first. It replaces the corpus songs' own filter.
- **The take panel's blocks fold.** Click Style, Sound, Words or Score to fold it to its heading; the panel keeps it
  folded in this browser.
- **The take panel's score line names the time signature,** and any the plan changes to on the way (3/4 → 4/4).
- **Key lock names the note.** It offered major and minor keys, but the planner cannot be asked for a mode: a style
  naming one, or a score made to open with a minor key line, still came back in the plan's own mode. So the lock
  moves the plan to the note chosen and keeps its mode, as it always did, and now says so; a key lock set before to
  a minor key keeps working.
- **Choose the time signature.** Advanced → **Time signature** writes the plan in 4/4, 2/4, 3/4 or 6/8, and the
  render follows it; Auto leaves it to the planner, which mostly writes in four. For songs and
  instrumentals from a prompt, and through MCP (`time`). A style that names the metre is not enough on its own, so
  the plan is made to open with the time signature and kept from changing it (with the engine rebuilt). A plan that
  still leaves it, or whose bars are not that long, is written once more; a second miss is kept, and its score says
  the time signature its bars actually make.
- **Save a take for a DAW.** A new choice in Save makes one zip: the take as a 24-bit WAV (mastered, when the rack
  is on), its newest stems, the score as MIDI and as ABC, a chord chart with the tempo, key, time and each section's
  chords, and the recipe.
- **Compare switches with no gap.** Every take is loaded in full and plays at once from the same instant, and a
  switch only changes which one is heard, so it lands on the same moment of the song. Before, each take was its own
  player, paused and started on every switch, which left an audible seam.
- **Loop a part with A–B** on the player: pressed at the start of a part, such as a chorus, and again at its end, it
  plays that part round and round, shaded on the waveform, until pressed once more. Another take starts with no part
  set.
- **A first visit starts on Song**, which needs only words and a style, rather than Cover, which needs a recording
  first; an empty library points to **+ Song**, **+ Cover** and **+ Instrumental**. A page that was left on another
  kind still opens on it.
- **Each letter key means one thing.** **V** opens and closes the visualizer whether or not anything is playing, and
  **Shift+V** is Variations; **L** is the logs and **Shift+L** the visualizer's lyrics. They used to change with what
  was playing or showing.
- **A new look, the default on new installs: the Studio theme with the Studio Slate style.** Settings → **UI style**
  is new: Studio Slate gives each of the editor's three columns a colour of its own, and shows Corpora and Voices as
  cards with a filter box, each corpus with a bar of how many of its songs are included and each voice marked with
  where it came from and whether it is trained. **Classic** keeps the earlier look, and either goes with any theme.
  Studio (warm and dark) is now the default theme. An updated install takes the Studio Slate style and keeps its
  theme (Dark, or whatever was chosen) until another is picked in Settings.
- **Hear it plays again after a stop.** Stopped and started with no setting changed, it stayed silent, because
  it took the voice it had already sung as playing; it now plays it again at once.
- **A mastered save keeps 24 bits.** The rack renders in floating point, but it handed the server a 16-bit file, so a
  mastered FLAC or WAV lost its quietest detail; it now hands over 24-bit, and a mastered WAV is saved at 24 bits.
- **Lyrics from a recording are heard in the language sung.** Whisper was told every song was in English, so words
  in another language came out wrong or turned into English; it now finds the language itself, from more than the
  opening seconds. On Docker the engine needs a rebuild for this (`docker compose up --build`).
- **A saved FLAC or MP3 carries its tempo and key** from the take's score (BPM and INITIALKEY, TBPM and TKEY), where
  DAWs and DJ programs read them.
- **The DPX meter's top LEDs light.** Full scale read as +16, so +18 and +24 never lit; full scale is now +24.
- The unused code for baking mastering into a take, which nothing in the page could reach, is gone.

## 0.0.59 (2026-11-12)

- **A phrase moved to its voice's octave keeps the key's sharps and flats.** Fitting a phrase to its voice cue wrote
  every note without a sign of its own back as a natural, so in any key with sharps or flats those notes were sung a
  semitone off the chords. Takes fitted before keep their notes until fitted again. (The first outside contribution,
  #69.)
- **The guide is easier to scan.** Its densest parts are now steps, lists and tables: recorded voices (with a heading
  for each part, and steps for adding your own Hear it loops), the lyric drafter and voice cues, the mastering rack and
  3D Space, the score preview, lyrics from a recording, corpora and training, checkpoints, spaces, cards, pictures,
  comparing takes and themes. In every language.

## 0.0.58 (2026-11-11)

- **Hear a recorded voice before making a take with it.** In the editor, the voice's **Settings** gain **Hear it**: the
  voice sings a short loop, a man's or a woman's, made with Yeufonic, round and round while its settings change, each
  change heard as soon as the voice service has sung it again. The voice service keeps the voice loaded while you
  listen, and lets it go before any other GPU work. Needs the voice service from this version (Docker: `--build`).
- **Your own loops to hear a voice on:** a short recording of one voice singing alone, put in the library's
  `voice-loops` folder, is listed beside the two that come with the app, by its file name.
- **Formant and Blend,** two more settings for a voice and for a take: Formant makes the voice larger and deeper or
  smaller and brighter with its pitch kept; Blend mixes it with the rendered vocal it was made from.
- **Save as a new voice…** keeps what was heard as a voice of its own, with these settings as its defaults, sharing the
  model files rather than copying them.
- **Recorded voices through MCP.** `list_voices` lists them with their default settings; `make_song`, `make_cover`
  and `render_take` take a voice by name, with settings of its own for that take (formant, blend, likeness and the
  rest, by the editor's words), and `render_take` can drop one; `get_take` and `list_takes` say which voice sang a take.
- **The Recorded voice picker is the field itself,** with a Settings button beside it once a voice is picked; it no
  longer shows the voice twice, and lists the voices by name.
- **A take card names the recorded voice that sang it,** after its Interpretation.
- **An instrumental has no Recorded voice field,** and is never sung in a voice.
- **A quick peek at a folded card:** while the cards are folded, a button top right opens one card alone, and a click
  anywhere outside folds it again. A folded card with stems shows a Stems pill, which opens it the same way, and its
  pills and small buttons keep to one line.

## 0.0.57 (2026-11-10)

- **A caution at 100% Likeness.** At its highest a recorded voice keeps only the sounds it learned, so words the singer
  was never heard singing can come out garbled; a line under the voice's settings says so, on the Voices page and in
  the editor, and the guide explains it. The value is still yours to choose.
- **An RVC model's loose files import together.** Import a voice… takes a `.pth` and its `.index` chosen at once, as
  well as a zip; a voice imported from a `.pth` alone says it has no index, and **Add its index…** gives it one, so
  Likeness has something to draw on.
- **Where to find ready-made voices.** The Voices page, the README and the guide point to sites such as
  voice-models.com, whose RVC models import as downloaded.
- **Voice training goes up to 800 passes** (Settings → Voice Training), as well as 25 to 200, for a voice that
  wants longer training.
- **The guide's advice on what a voice learns from** now says what a single song or a short recording gives, and
  what more singing and more passes add.
- **A transcribed score no longer ends in bars of silence.** A recording is transcribed with a few seconds of
  silence after its end, so that a song still ringing as it stops is not refused; the rest bars that silence became
  are now taken off the end of the score, for covers and corpus songs alike. Scores already made keep them until
  they are transcribed again.
- **The log names the voice settings a take is sung at** when its render starts (it showed the voice's defaults).

## 0.0.56 (2026-11-09)

- **3D Space, a new module of the mastering rack** (between the imager and the limiter), places the take around you
  on headphones. From the mix: two virtual speakers in front (**Width**) and two behind (**Rear**), **Surround**
  setting how much of the mix's width and ambience plays from those behind, **Height** and **Room**. From stems: each
  of the take's stems placed on its own on a circle seen from above (choose a stem, then drag round the circle; the
  wheel spreads it), with **Make stems** opening the Stems window when there are none. **Front**, **Wide** and
  **Around** set it all at once. The speakers are the browser's own HRTF set, with its colour measured and undone, so
  the take keeps its brightness and its loudness. What it makes is for headphones and never goes into the take's own
  file: **Download** saves it as a WAV, and **FLAC** and **AC-3** save the take in 5.1 for surround speakers (placed
  stems go to the speakers either side of them; from the mix, the front pair, the rear pair as much as Surround, and
  the bass to the LFE). The take's Save window offers the same downloads while its Space is in, and work rendered in
  the page now shows in the job pill.
- **The rack's modules fold** to their bars with an arrow at the left, and each take keeps which are folded (all open
  for a take with none kept).
- **The Surround preset replaces Boost**: lifted mids and highs, a slow gentle compressor, and 3D Space in, wide and
  high.
- **More say over a recorded voice's sound:** besides octave, levels and likeness, a voice now has **Room** (the short
  room under the converted vocal: dry, subtle or more), **Brightness** (whether its upper range is lifted to match the
  rendered vocal), **Breaths and consonants** (how far they keep the rendered vocal's own sounds, so they do not tear)
  and **Dynamics** (whose loudness the vocal follows: the take's, or the voice's own). Each is a default on the voice's
  page and can be changed for one take. In the editor, the recorded voice and its settings now sit behind one
  **Recorded voice** button, marked when the take has its own settings. Needs the voice service from this version.
- **The Recorded voice field no longer goes missing on Windows.** The voice service starts with the app and can
  take a minute to load; a page that opened first asked once, found it not answering, and hid the field until it was
  reloaded. It now asks again until the service answers.
- **The visualizer asks less of the computer.** The page under it is no longer drawn while it is open, its canvas is
  drawn at no more than a 1080p screen's worth of pixels and stretched to fit (the take's picture stays at the
  screen's full sharpness), at most about 60 frames a second; Aura's glow is blurred once rather than on every frame,
  the sleeve's shadows no longer change size on every frame, and its toolbar and lyrics panel are solid rather than
  frosted. It keeps up on high-density and 120 Hz screens.
- **A still visualizer scene, None:** the take's picture alone on a dark ground, or the Yeufonic mark where it has
  none, with nothing moving, for a computer the other scenes are too much for. It is kept as your choice like the
  others.
- **The None scene's picture** is shown at the size it opens at from the take's card.
- **A developer's switch to keep a voiced take's halves:** with `VOICE_KEEP_PARTS=1`, the vocal sung in the voice and
  the backing under it are kept as they were mixed, beside the take's audio. Off by default.

## 0.0.55 (2026-11-08)

- **Recorded voices.** A take can be sung in a voice trained from recordings of someone singing: your own, or a
  corpus's singer. The take is rendered as usual; its vocal is then separated (BS-Roformer), sung again in the voice
  (RVC) and mixed back over the rest, before its level is read. Choose a voice in the editor's **Recorded voice**
  field, in all three modes. Optional: on Docker it runs in a container of its own (`COMPOSE_PROFILES=voice`, models
  from `scripts/fetch-models.sh --voice`); on Windows it is a component of the installer, **Recorded voices**, about
  4 GB to download. Without it the field is hidden.

- **A Voices page**, from the menu, makes and manages voices. **New voice** makes a voice of your own recordings, or
  one trained on a corpus's songs. A voice of recordings gathers them on its page: **Record…** with the built-in
  recorder (each take kept as sung, never autotuned), **Upload…** for audio files, and **From the library…** for
  recordings you already have, such as a cover's vocal, pointed at rather than copied, with a player on each. The page
  counts the singing against the minutes a voice trains on. Each recording is either a voice alone, used as it is, or
  a song, separated first. **Train** and **Train again**, **Rename**, **Download voice**, **Import a voice…** (that
  zip, or an RVC model from elsewhere) and **Delete**, and **What it learned from**: each song's separated vocal and
  the excerpts trained on, to listen to.

- **A voice's settings, and a take's.** **Octave** moves a voice up or down for a singer whose range is far from the
  take's; **Vocal level** and **Instrument level** set the balance of the remix; **Likeness** how closely it keeps to
  the singer's own sounds. They are the voice's defaults on its page; the editor shows them under the voice, to change
  for one take, and the take keeps them, as does its take file. The converted vocal is matched to the rendered one's
  presence and loudness and given a little room before the remix.

- **Voice training** waits its turn on the GPU and shows its progress in the job pill and the log, and can be
  stopped. Settings → **Voice Training** sets the minutes of singing a voice learns from, shared across a corpus's
  songs, and how many passes it trains for; the batch follows the card's memory. Settings → **Storage** lists the
  space voices take, can give back what a voice learned from, and can remove it when training ends.

### UI enhancements

- The editor shows what the engine is doing: the job pill sits in its header, and opens the queue there.
- The take card's **Details** (i) button is back, beside the mastering button.
- A take's details name its recorded voice and the settings it was sung at.

## 0.0.54 (2026-11-05)

- **The app in fifteen languages.** Settings → **Language** chooses the language of the app's words: English (US),
  English (UK), Simplified and Traditional Chinese, Japanese, Korean, German, Dutch, French, Italian, Russian, Spanish
  (Spain and Latin America) and Portuguese (Brazil and Portugal). It starts as the browser's language, or the nearest of these, and
  US English where none fits. Every button, label, tip, message and setting is translated, and so are the messages
  from the server that the page shows. Your titles, styles and lyrics stay as you wrote them, as do the style and
  voice chips (they are words the model reads) and the labels on the mastering rack's faceplates. The translations
  are machine-made, and so is the guide, which comes in every one of them with its buttons named as the
  translated page names them. US English is the default.

- **A song can be sung with no score.** **Mode** has a third choice for songs, **No score**: no plan is written, and
  YuE2 writes the tune and the chords as it sings, as the original YuE did. The song is rendered at once with **Sing
  with no score**. Harmony, Plan variety, Keep this tune and Follow this structure exactly are greyed out while it is
  chosen. Sing again, Variations, Try more, new words and take recipes keep it; Write a new plan gives the take a
  score again. Both engines.

- **Follow the style, in Advanced.** How firmly the music follows the style and the words (the music stage's
  guidance, CFG), 1.0 by default, YuE2's own, and anything from 0 to 100. The difference is subtle at small values,
  and a render takes a little longer. Shown when the engine has it: yue2.cpp, and the ComfyUI engine at its newer version (rebuild an older Docker engine).

- **An AI agent can save and import take recipes.** Through the MCP server, `save_take_recipe` gives a take's recipe,
  to show, change or keep as a file, with links to download it alone or with the audio as one zip; `import_take`
  makes a new take from a recipe (as an object or the file's text), in a named space, ready to render, and says which
  LoRAs named in it are not installed and when a cover came in as a song. So an agent can change a recipe, another
  style or LoRA with the same score and seed, before importing it. `status` names the engine running (ComfyUI or
  yue2.cpp). The guide's examples cover all of it.

- **FIBO 2.0 can draw take pictures.** Bria's FIBO 2.0 is a fourth choice under **Take pictures: model**: it
  draws closest to a photograph of the sleeves the pictures are after, with natural depth of field and the
  colour of film, and follows the description closely. With its turbo add-on it draws in a few steps, about as quickly
  as FLUX 3; without it, at its own far slower settings. It is put in by hand, needs a 16 GB card and is for
  non-commercial use only (CC BY-NC 4.0): the guide sets out the licence beside FLUX 3's and says which files to get.
  ComfyUI engine only.

- **FLUX 3 klein can draw take pictures.** Black Forest Labs' FLUX 3 Image Klein is a third choice under **Take
  pictures: model**, beside the FLUX.2 4B and 9B. It draws from a full description of the scene, as Gemma and
  the external LLM now write, and letters titles well. Like the 9B it is never downloaded for you: its files are gated
  on Hugging Face under the FLUX Kommunity License, and the guide says which to get and where they go. ComfyUI engine
  only for now.

- **A take's picture starts from a simpler request.** Gemma, or the external LLM, is asked to create an image prompt
  for an album cover from the song's title, an album art style, the song's style and its words (up to 50 lines), as
  a staged photograph of real objects with one unexpected twist that stands for the song, and the prompt it writes is
  drawn as it is. About three in ten still show a sleeve with a little wear. Three new settings under Take pictures:
  - **Art style:** the look asked for, an abstract, surrealist album-cover look by default.
  - **Your own prompt:** words of your own, such as "salt marsh, overcast", at the start of every image prompt.
  - **Song title on the picture:** off by default. On, the title is lettered in bold, in capitals or small letters.
    Mostly it sits in a band of an off-white border at the top or the bottom, with a thin dark line framing the
    picture. About one in five has no border and the title over the picture, at a corner or
    centred. The title is lettered as you wrote it, even when it is an artist's name; the picture itself is still
    described without it.

- **A take can be saved as a video.** **Save** offers **Video** for a take with a picture: an MP4 of the song
  showing its picture throughout, which messaging apps send and play as a video rather than as a file.

- **A video can be the recording for a cover or an instrumental.** Drop or choose an MP4, MOV, MKV, WebM or
  similar file, and its sound is kept as the recording, as a FLAC; the picture is left behind. A video with no
  sound is refused and says so.

- **The row above the takes is one row.** The space on show is its heading: click it for a list of spaces that finds
  one as you type, with the ones used lately first and each space's number of takes, and New space, Rename, Import
  take and Delete at its foot. The kinds, Starred (one switch where All and Starred were two), and the layout as
  icons lit while in use share the row with the search. Ticked takes swap the kinds and the layout for what can be
  done with them, and **Done** unticks them. The takes start higher on the page.

- **The job is a pill in the top bar.** What the engine is doing, its time, how far it has got and how many jobs
  wait show in one line beside the name, and the job card, with stop and Up next, opens under it. A job starting or
  ending no longer moves the takes down the page and back.

- **A picture can be made for a take with Take pictures set not to make them.** The setting's second choice is now
  **Only when asked**: no picture is made for a new take, but a take's square and the editor's Picture button still
  offer to make one, as does the visualizer's picture button, and the picture settings stay on show to shape it.
  Before, all of them were hidden.

- **A new picture made from the whole picture appears in its place.** The whole picture stays up while the new
  one is made, saying how far along it is, and turns to the new one once it is drawn. Escape or a click away still
  puts it away.

- **More moves behind the visualizer's scenes.** Over the take's picture, the scenes that show it now have something
  moving in its colours: drifting colour behind Artwork, a spectrum halo behind Mandala, light rays behind Grid and
  ripples on the beat behind Liquid, with Yeufonic and Bars keeping the picture alone. **B** steps through the six for
  the scene on show (Breath, Light rays, Ripples, Drifting colour, Depth, Spectrum halo), and the scene keeps the choice.

- **The engine's ComfyUI is newer.** It brings:
  - faster YuE2 sampling when planning and rendering;
  - keys and chords in transcribed scores spelled for the key (Bb rather than A#);
  - a fix to how Gemma picks its words;
  - FLUX.2 klein's fp8 files drawing at their full speed again, and a faster VAE for it;
  - newer memory handling.

  The Harmony node's steering works with the new sampler. With Docker, rebuild the engine
  (`docker compose up -d --build`); an update of the Windows or Mac install fetches it.

- **Choosing a take that uses a LoRA is quick again.** With many LoRAs installed, a click on such a take took a
  noticeable moment before the take panel and the player followed it: matching the style against the menu's ready-made
  styles looked up the chosen LoRA once for each of them. It is looked up once.

- **Keep this tune also clears for words far shorter than the tune.** Short lines on a tune written for long ones
  leave notes with nothing to sing, and the singer fills them with words of its own. Below about three syllables to
  four notes, **Keep this tune** is unticked with a line saying why, so a new plan is written to fit the words; tick
  it again to sing the tune anyway.

- **A cover imported as a song plans like a song.** It used to bring the cover's tempo lock, set to the
  recording's tempo, and the Harmony, voice cues and length cap the cover never used. The lock rewrites the tempo the
  planner is told, and with a style LoRA trained at another tempo a new plan from the imported take kept coming out
  with no singing. Those are now left behind; the take's own score, and its render, are unchanged.

- **A plan that fails twice names the take that already has a score for its words.** When another finished take
  holds the same words with a score, such as an imported cover, the message names it: **Sing again** on it keeps
  that score.

- **A long structure in the editor no longer covers the lyrics' switches.** With the editor filling the window and a
  cover's long list of sections, the Structure heading was drawn over **Voices follow the cues**, which could not then be
  clicked. The lyrics keep their room and the list scrolls.

## 0.0.53 (2026-11-01)

- **A second engine, yue2.cpp, for graphics cards with less memory.** A native engine in place of ComfyUI, with a
  download of about 5.4 GB, that holds nothing in video memory between jobs. It writes plans, renders songs, covers and
  instrumentals and transcribes recordings, with the same style LoRAs, each half at its own strength; the Harmony
  control, following a structure exactly and expanding a tune to a full song work on it as on ComfyUI. Gemma can run
  beside it, in Ollama, for lyric drafts and picture descriptions on this PC, and FLUX.2 klein, in stable-diffusion.cpp,
  for take pictures. The Windows installer asks which engine to install, with lyric drafts and take pictures offered
  for either; on Docker, `sh scripts/fetch-models.sh --cpp` sets it up, with `--gemma` and `--pictures` for the two
  add-ons, and `--comfyui` switches back, each followed by `docker compose up -d --build`. yue2.cpp's server and the
  picture server come as ready-made images from GitHub's container registry, built by this repository's workflow
  with a build attestation; `YUE2CPP_BUILD=1` builds them on your PC instead. Training needs ComfyUI: with yue2.cpp
  the app leaves it out, and stems and lyric hearing run on the CPU.
  **About** names the engine, and a take's card which engine rendered it. [docs/ENGINES.md](docs/ENGINES.md) compares the two and says how to choose and switch.
  On Windows, `engine_args` in `settings.ini` stays ComfyUI's; yue2.cpp's own switches go in `cpp_engine_args`.
- **Save a take's recipe, and import one.** **Save** has a **Take** toggle beside FLAC, WAV and MP3: it saves the
  take's recipe as a small file (its words, style and score, seeds, settings, LoRAs by name and mastering, not its
  audio), alone or in one zip with the audio. **Import take**, beside the spaces, or dropping the file on the library,
  makes a new take from it holding the plan, ready to render on either engine. A LoRA it names that is not installed
  is named; a cover comes in as a song with its score and words. Nothing of the install that saved it is in the file.
  The Save window starts with what was saved last time, and with nothing chosen the first time.
- **Changing the model size on Windows keeps the other one.** The installer used to remove the size you left;
  it now keeps it, so switching back downloads nothing, and marks each size already downloaded. With
  yue2.cpp chosen the sizes are greyed out, as they are ComfyUI's. The components page's descriptions can be
  read in full: the box is wider, and off the list it describes the highlighted item.
- **Take pictures are described by Gemma by default, where it is installed.** Its descriptions are more inventive
  than the take's own; without Gemma the take's own is used, as before. A choice made in Settings is kept, and
  *From the take itself* is still there for the quickest pictures.
- **An engine line that only mentions an error is no longer marked as one in the log.** The engine's own level is
  used where it gives one, so a start-up report of an optional part it skipped no longer shows as ERROR.
- **A new Docker install can hear a recording's words and train LoRAs.** Two folders the app writes in were made
  by Docker, as root, on a new install, so the app could not use them: `data/models/whisper`, which `compose.yml`
  mounted on its own (hearing the words failed with "Permission denied"), and `engine-state/input`, which
  `fetch-models.sh` never made (a training set could not be staged). `data/` is now mounted whole and the script makes
  both; where either is already root's, the script says how to make it yours.
- **Every push is tested: the suite, the page in a browser, and a new install.** A new workflow runs the test suite,
  browser tests that go through the main things people do in the page (a song, a cover, an instrumental, playing,
  starring, renaming and deleting a take, lyric drafts, stems, pictures, playlists, spaces, the score and settings)
  against a stand-in engine, and a new Docker install made from nothing for each engine, writing in every folder the
  app is given. [CONTRIBUTING.md](CONTRIBUTING.md) says how to run them.
- **Getting a recording's words carries on through the app restarting.** The page used to give up at the first
  request that failed, saying "Lost touch with the job: Failed to fetch" while the job went on; it now waits up to a
  minute for the app to answer again. A failure shown there goes when you choose another recording or make the cover.
- **When the engine or another program stops on Windows, `logs\launcher.log` says how.** It records the exit code
  and the last lines of that program's own log, which the next start would otherwise write over.
- **The log says how a picture or a lyric draft was made, and how long it took.** Its "is ready" line names who
  described and who drew a picture (and any fallback), or who wrote the words, with the time taken.
- **The job card and the player take you to the take.** Click the title of the job running, a take in **Up next**, or
  the title of the take playing in the player, and the library goes to that take in whichever space it is in, clearing a
  search or filter that would hide it; a take being made inside another opens on that take's card. A picture's job is
  named as one, not as an engine job.
- **An Artwork visualizer.** The take's picture, large, with its title under it, over a soft copy of itself that
  moves with the music; the Yeufonic, Mandala, Grid, Liquid and Bars scenes play over the same backdrop. A picture button at the
  visualizer's top right, in every scene, makes a new picture for the take playing. The waveform under the Yeufonic
  scene is fainter, the lyrics panel can be dragged out of the way, and a scene chosen in the visualizer no longer
  switches back to the saved one a moment later.
- **Pictures drawn on this PC are more the song's own, and seldom have people in them.** Gemma, describing a picture
  for FLUX.2 [klein], builds the scene from the song itself, its subject, objects and place from the title and words,
  so the same few settings (a swimming pool, an empty hall) no longer turn up across unrelated songs. It leaves people
  out and lets objects, the place and the light carry the picture; a person appears only where the idea needs one,
  small and far off. It reads twice as much of the words as before, and klein is asked for the Hipgnosis style by
  name, with no branding. Pictures already made are not changed.
- **Previous and next take from the visualizer, and Shift+Left / Shift+Right.** The visualizer has previous and next
  buttons, and Shift with an arrow key steps to the previous or next take anywhere the player's keys work; in the
  Playlists view both go through the playlist. The keys shown along the visualizer's foot can be clicked too.
- **A playlist plays on to its next song.** When a song played from a playlist ended, the take chosen in the library
  was put in the player instead, and the playlist stopped.
- **The Bars visualizer spans the screen** at any width, and its highest bars move with the music.
- **A take with no picture offers to make one from its card.** Pointing at the square at the top left of a card with no
  picture shows **Make a new picture**, as the enlarged picture does, where this PC can make pictures.

## 0.0.52 (2026-10-30)

- **Yeufonic for Mac, experimental.** A disk image for Macs with Apple silicon (M1 or later, macOS 14 or later) that sets
  it all up natively, with no Docker: the first time it is opened, a Terminal window installs Python, the engine and the
  models, and asks once whether to draw take pictures on the Mac. The engine runs on the Mac's GPU through Metal; a Mac is
  much slower than an NVIDIA card, and LoRA training does not work on it yet. Its icon sits in the menu bar. The disk
  image is built on GitHub's own Mac runners, which keep a signed record of the build to check it against. The update
  notice tells a Mac to drag in the new app, and the CPU meter reads a Mac's own figures. See yeufonic.com/macos.
- **Take pictures drawn on this PC are better, and less alike.** FLUX.2 [klein] is run as it was made to be run again,
  so pictures are no longer burnt (hard contrast, oversaturated colour). Gemma's scene leads what klein is asked for,
  and a cover keeps its visual pun on the song's title, where the title's words were cut out of it before. Gemma is asked
  for a setting and light that suit the song rather than a bleak landscape each time, with concrete detail, and for any
  people to stand far off, where klein draws them well (it draws hands badly up close). Without an LLM, a picture's scene
  is made from the song's words and title, so it is no longer the same wide landscape every time. Signs and quoted words
  are still kept out, so klein does not letter the sleeve. An external image model's prompt is unchanged.
- **FLUX.2 klein 9B, for graphics cards with more video memory.** A larger klein that draws more detail and better hands.
  Yeufonic never downloads it (it is gated on Hugging Face and under a non-commercial licence), but put its model and text
  encoder in the models folder and it draws your pictures. **Take pictures: FLUX.2 klein model** in Settings chooses
  between it and the 4B, which draws until the 9B is chosen. The guide says where to get the files and where they go. A picture's note says which drew it.
- **The graphics card's memory is freed after a take's picture**, on every PC. klein stayed loaded after drawing, holding
  most of a 16 GB card with the 9B, out of reach of the app's stems and of other programs; the next picture loads it again.
  The log also says why a picture was not described or drawn by the external LLM when that was chosen.
- **A new take renders as soon as its plan is ready, unless you say otherwise.** *Render as soon as the plan is ready* is
  ticked to begin with, and sits beside **Write score plan**, where it is seen, rather than at the other end of the
  window. Without it a new take stopped at its plan, which looked as if nothing had been made. A browser that has saved
  a choice keeps it.
- **An engine too busy to answer is no longer called offline.** Loading several gigabytes of models can keep the engine from
  answering the app's status check for a while; that read as "offline" in the log and on the page, and could make a later
  failure say the engine had stopped. A slow answer now leaves it online for up to 90 seconds; a refused connection is still
  offline at once.
- **Running out of GPU memory on a Mac is said plainly**, with what to try, instead of the engine's whole raw report.
- **`UNLOAD_WHEN_IDLE`:** when the engine is asked to unload its models. `auto` (the default) unloads after a take's
  picture on any GPU, unless another picture is next, and, where the GPU shares the computer's memory as on a Mac, whenever
  no more GPU work is waiting; `1` whenever no more work is waiting, `0` never. Docker reads it from `.env`; the Windows and
  Mac apps read `unload_when_idle` from `settings.ini`.
- **Pictures from FLUX.2 [klein]'s full-precision files.** The app draws with whichever of its two sets of files is installed:
  the FP8 model and FP4 encoder that Windows and Docker install, or the full-precision pair, which a GPU without FP8 and
  FP4 (a Mac's) can run.

## 0.0.51 (2026-10-27)

- **More for the MCP server.** An agent can now name a new take's settings as the page shows them (Harmony, Plan variety, the
  interpretation, the key and tempo locks, and for a song Follow this structure exactly and Voices follow the cues), and a take it
  makes starts where the page's does, at Varied and Wide. It can also sing a take again, make its variations, sing its score with new
  words, make an instrumental of it, write a new plan for a take with no audio yet, and take a take out of the one it is kept in; make
  a take's picture and open it; make playlists and put takes in them or take them out; look through the saved and built-in styles and
  save one; make a space; and have the app write lyrics in its own song shapes and feels. The guide's MCP chapter has an example
  conversation from an idea to a playlist.
- **The Docker engine is built for CUDA 13.0, as the Windows install's is.** The low-memory (INT8) model now renders at full
  speed on Docker, where it was several times slower than full quality; a LoRA trained on it trains faster and with less video
  memory; and Gemma's lyric drafts and picture descriptions run faster too. It needs an NVIDIA driver that supports CUDA 13.0;
  with an older one the engine waits rather than starting, and the header says the driver is too old. `TORCH_CUDA=cu128` in
  `.env` keeps the previous build. **About** shows the engine's PyTorch and CUDA. The same seed gives a different take on the
  new build. **A Docker install has to rebuild the engine to get it:** check that `nvidia-smi` says `CUDA Version: 13.0` or
  higher, then `git pull && docker compose up -d --build` (with a foreground compose, Ctrl+C and `docker compose up --build`).
  A plain `docker compose up` can keep running the old engine. The first build downloads a new PyTorch, so it takes a while.
- **Low-memory model training does what it says with both models installed.** With full quality and the low-memory model both
  installed and the low-memory one chosen, a LoRA trained on the low-memory model even with **Low-memory (int8) model training**
  off. Off now trains on full quality, and on trains on the model in use. The Train window's memory note follows the model it will
  train on.

## 0.0.50 (2026-10-26)

- **Take pictures are described by Gemma when the external LLM is unavailable** (if Gemma is installed), instead of from the take's title and style alone, which gave much the same landscape each time.
- **Comfy layout: a take card's details are readable again.** A folded card's short line was drawn over them.

## 0.0.49 (2026-10-25)

- A **Yeufonic** visualizer style.
- **The player's play and pause button stays with the song it is playing.** Pausing a song played from a
  playlist and pressing play again resumed the take left in focus in the library instead; now it carries on
  with the song the player shows, from where it stopped. Another take is played from its own card.
- **Pictures drawn on this PC by FLUX.2 [klein] have no lettering.** It wrote garbled words on the sleeve,
  often the song's title; the picture is now described without the title and drawn with a negative prompt
  against text. A picture from an external image model still carries the title, as before. As always,
  configuring Yeufonic to use an external LLM will generate much better results.
- Enlarging a take's picture offers the picture menu's two actions under it: make a new picture, or put the
  default background back.
- **New words that do not fit the tune write a new plan.** Words with far more syllables than the tune has notes
  are crammed onto them and come out garbled, so **Keep this tune** is unticked from about 1.3 syllables a note
  (it was 1.8), and a note held over a bar is counted once, not as two. It can be ticked again for a style that
  packs words in.
- Settings' **Resume External LLM** notice goes away once the external LLM is resumed. It stayed on screen whatever
  the state, so Resume looked as if it did nothing.
- A new cover or instrumental no longer shows the last recording's tempo warning, and a switch of the
  editor's mode tabs that lets go of the open take starts the Advanced settings from their defaults.
- **Files every install needs are fetched from our own copy first.** The instrumental and
  production polish LoRAs, the tokenizer head and the training regularizer pack are fetched from an unchanged copy
  first, with their author's repository as the fallback; either must match the same checksum, on Windows and Docker.
- Two model repositories that were renamed upstream (the Whisper model, and FLUX.2 klein's text encoder and VAE)
  are fetched under their new names, rather than through a redirect from the old ones.
- MERT, which `scripts/tokenize_identity.py` downloads, is loaded at a pinned revision rather than the latest.
- `scripts/check-upstream.sh` also asks every address the installers download from whether it still answers with
  the size and checksum pinned, and says when a repository has been renamed.

### UI enhancements

- A **Collapse** chip beside Comfy and Fit folds every take card down to its title line and buttons, so more
  takes fit on screen; **Expand** opens them again. It is a view, kept on this browser: the takes inside a take,
  new takes and other spaces' takes come folded too, and a folded take's **Inside** button still opens the takes
  inside it.
- Settings opens with every section folded, and each section has a colour of its own, so the five are easier to
  tell apart.

## 0.0.48 (2026-10-22)

- **A fresh install could not fetch the LoRA trainer.** Its repository is no longer on GitHub, so the
  Windows installer stopped at the engine step and an engine image could not be built. Both now fetch
  the same pinned commit from a copy kept under the project's own account.
- **Record a tune (Experimental).** Cover mode has a recorder: sing or hum into a microphone, or play
  a melody on an instrument such as a guitar into an audio interface (choose the device, the input's
  side and its gain). A metronome with time signatures and a count-in, headphone monitoring, a level
  meter and a live pitch readout; for a voice, optional autotune to a key and scale with an A/B
  switch. A take is kept as a recording, marked MIC or INST, and transcribed as melody only, so no
  guessed chords are held in a song made from it; its tune is put in the vocal line even where the
  transcriber heard it as an instrument.
- **Expand to full song (Experimental).** A recorded tune becomes the hook of a whole song: YuE2 plans
  the song in the tune's key, metre and tempo with the tune in every chorus (or verse) and writes the
  rest around it, then renders it as a cover of the recording. Choose who sings it: the tune is moved
  by octaves to that voice's register. A tune transcribed with no chords is given chords from its own
  notes, so the plan has a harmony to follow. With lyrics in the box their sections are the
  structure; a tune played on an instrument needs words first (Write lyrics). Docker needs
  `docker compose build engine` for it.
- **Write lyrics in a cover** of a recorded tune or a MIDI file.
- **F toggles fullscreen** on every page: the main page, the guide and the logs.
- Saving a take mastered earlier could download it without its mastering when the rack had not yet
  read the take's settings; Save now waits for them.
- The visualizer's artwork moves more smoothly and wanders further.
- A cover whose score opens with a bar of rest kept its first section unnamed when its words had
  more sections than the score, and could leave those words unsung.

## 0.0.47 (2026-10-20)

- **Playlists and Liked Songs.** Organise takes into custom playlists and access all your starred favourites in a dedicated two-column view:
  - **Dedicated Playlists view:** Switch seamlessly between the generation Library and Playlists via the topbar segmented control. The playlist sidebar occupies the left column (matching the sheet panel dimensions), and the playlist tracks table occupies the main view with complete view isolation from library panels.
  - **Suno-style track list:** Features high-resolution cover artwork, playlist title, description, aggregate song count, and total duration. Each track row displays a prominent 56px album art thumbnail with a superimposed circular play/pause button on hover, title, badge, style tags, duration, added date, favourite star button, and quick actions.
  - **Automatic Liked songs synchronisation:** Starring any take across any space immediately adds it to the system "Liked" playlist, and unstarring removes it.
  - **Quick Add to Playlist:** Press **P** or click the Playlist button on any take card to toggle membership across existing playlists or create and populate a new playlist on the fly. Pressing Escape closes the picker pane.
  - **Interactive column sorting & in-playlist search:** Click table column headers (**Title**, **Duration**, or **Added**) to sort with directional indicators and reverse the order on a second click, with instant text filtering across titles, styles, and lyrics.
  - **Instant space navigation:** Clicking any song title in the playlist table immediately flips to the Library view, switches to the space where that take lives, selects the take in the left Sheet panel, and scrolls its card into view with a focus pulse.
  - **Contextual hotkey handling:** Take-specific hotkeys are ignored in the Playlists view to prevent unintentional library edits, while **M** continues to open and close the vintage mastering rack for the currently playing or loaded track alongside full transport keyboard controls.
  - **Continuous playback & shuffle:** Start listening from the beginning or click **Shuffle** to randomise the playback order. The transport player bar automatically steps through the playlist tracks.
- **Real-time audio visualizer & lyrics display.** A dedicated hardware-accelerated audio visualizer stage is integrated directly into playback, offering full-screen immersion, interactive Hipgnosis-style album cover dynamics, lyrics display, and an ambient player bar backdrop:
  - **Full-screen visualizer stage & modes:** Toggle the visualizer with **V** or the transport button whenever audio is playing. Features eight real-time visualizer rendering modes:
    - *Waveform Ribbon:* Dual floating harmonic wave ribbons reacting smoothly to audio amplitude and frequency contours.
    - *Aurora Borealis:* Undulating, ethereal northern lights shifting with musical tone and mid/high frequencies.
    - *Cosmic Nebula:* Deep space starfield with glowing galaxy dust particles that pulse and drift with bass energy.
    - *Kaleidoscope:* Radial geometric symmetries pulsing and folding in time with musical tempo.
    - *Neon Grid:* Retro-futuristic synthwave perspective wireframe terrain undulating to low frequencies.
    - *Liquid Warp:* Fluid reactive displacement surface warping and flowing with harmonic layers.
    - *Particle Swarm:* Gravitational particle clusters that scatter on transient percussive hits and coalesce into orbital nodes.
    - *Hi-Fi Spectrum Bars:* Classic multi-band equalizer spectrum analyzer with physical floating peak decay caps.
  - **Hipgnosis-style album artwork & vinyl dynamics:**
    - Large album cover sleeve presentation with interactive 3D pointer-tracking orbit and subtle tilt.
    - Realistic vinyl record complete with light-sheen reflections, concentric groove rings, and accurate 33⅓ RPM rotation that slides dynamically out from the sleeve on bass hits.
    - Holographic glare overlay and expanding beat-synchronized shockwave pulse rings.
    - Three selectable artwork modes (**Sleeve**, **Aura** blurred ambient backdrop, or **Off**).
  - **Lyrics display:**
    - High-legibility typography sheet view scrollable independently of the visual stage.
    - Toggle with **L** or the **Lyrics** toolbar button.
  - **Ambient mini player ribbon:**
    - Real-time reactive dual-wave audio visualizer ribbon integrated across the bottom transport player bar behind playback controls.
    - Configurable under **Settings → Appearance → Mini player visualizer backdrop**.
  - **Visualizer controls & hot keys:**
    - **V** or **Escape**: Close the visualizer.
    - **F**: Toggle fullscreen.
    - **L**: Toggle lyrics sheet view.
    - **Space**: Play / pause.
    - **Left / Right arrow**: Seek backward / forward 5 seconds.
- **Parallel artwork generation for external image providers.**
  - When using external providers (such as Google Gemini via `gemini-3.1-flash-image`) with take or external descriptions, artwork generation requires zero local GPU compute. Image generation now starts in parallel as soon as the audio render is submitted, reducing total take waiting time by 15–30 seconds.
  - Local GPU models (FLUX.2 klein drawing, Gemma descriptions) remain strictly sequential, waiting until the GPU has finished all audio work to prevent CUDA memory exhaustion.
  - Resilient fallback: if an external image provider encounters an API quota or network error, it automatically yields and queues into local FLUX.2 drawing once the audio render completes.
- **Dynamic artwork polling & live updates.**
  - The visualizer, player bar cover, and OS system media session metadata dynamically poll for artwork while playing, immediately revealing the album sleeve, spinning vinyl, and lockscreen artwork as soon as background generation completes without requiring playback to be paused or restarted.
- **Auto-saving song titles in editor.**
  - Editing a take's title in the score editor now auto-saves automatically with a 1.2s debounce and immediate flush on Enter, blur, or closing the editor.
  - A gentle pulsing indicator displays "Saving…" followed by "Saved".
- **Prompt refinement for album covers.**
  - Album cover prompts ensure the literal name "Hipgnosis" and unrequested decades or years are not injected into prompts unless explicitly requested in the song's style description.

## 0.0.46 (2026-10-19)

- **ComfyUI-YuE2-Trainer migration: faster LoRA training, lower memory overhead and configurable pipelines.** The corpus trainer replaces the legacy FS_Audio Suite with ComfyUI-YuE2-Trainer, delivering substantial performance improvements and eight configurable settings under **Settings → YuE2 LoRA Training**:
  - **Training performance & VRAM efficiency:** Audio is processed in fixed 30-second crops with chunked 60-second encoding using native PyTorch scaled dot-product attention, eliminating the quadratic VRAM growth and severe training slowdowns that afflicted longer songs in the legacy trainer.
  - **Drastically lower host RAM consumption:** Default *Compact* acoustic conditioning mode keeps system memory usage under 8 GB (compared to 64 GB+ RAM previously needed for corpora over 30 songs) while accelerating batch preparation and step execution with identical acoustic fidelity.
  - **Single-branch & layer acceleration:** Training a single branch (*Voice & sound only* for vocal timbre/instruments, or *Songwriting & structure only* for composition and melody) cuts total training time roughly in half. Choosing *Attention only* target layers reduces step latency, halves file size (~88 MB vs ~177 MB), and resists overfitting on small corpora.
  - **Faster prior-preservation startup:** Prior regularization mixes base-model reference scores into training to preserve natural musical structures, phrasing and endings. Prompt sampling (10%, 25%, 50%, 75% or 100%) and persistent disk caching cut pre-generation startup time from hours to minutes on large corpora.
  - **Semantic audio tokens:** Optionally trains on SheetSage continuous acoustic tokens alongside ABC notation to capture micro-timing, vocal inflection and performance nuances beyond standard sheet notation.
  - **Final weights & overfitting guard:** Choose between keeping the snapshot with the lowest validation loss (using Exponential Moving Average weights) to guard against late-step overfitting on small corpora, or saving the final step without holdout.
  - **Song length limits:** Configurable per-song audio limits for training exports (*Auto*, 4, 6, or 8 minutes, or *Full song*). Long songs are safely trained without memory exhaustion.
  - **Low-memory (int8) training:** Optionally allows training on the quantized int8 checkpoint in under 6 GB VRAM when the full 40 GB bf16 model is not installed.
  - **Dual-branch merging & cleanup:** When training both branches, the planner and acoustic adapters are automatically merged into a single `.safetensors` LoRA, and temporary `.resume` state and raw single-branch weights are purged automatically.
- **Corpora: 25-minute song duration limit & full re-analysis.**
  - **Extended duration limit:** The maximum song length for corpus audio is raised from 10 minutes to 25 minutes (1,500 seconds), supporting long studio and progressive rock tracks. Stale duration warnings on existing songs under 25 minutes are cleared automatically on startup.
  - **Style re-analysis:** Clicking **Analysed ✓** on a completed corpus prompts to re-analyse style tags across all songs with current prompt templates and LLMs (useful after renaming a corpus or switching providers). Shift-clicking runs a complete re-analysis from scratch.
  - **Stored audio preservation:** Analysis and training re-use the preserved lossless copy stored in Yeufonic's identity storage, so moving or deleting the original import folder never breaks re-analysis or exports.
  - **Queue visibility & control:** Corpus analysis jobs now display in the main page active job card and queue list, with buttons to cancel upcoming jobs or stop the running step.
  - **Enriched style tagging:** Song titles, artist tags and lyrics snippets are now provided to local Gemma and external LLMs for structured subgenre, instrumentation and mood tagging.
- **Hipgnosis album cover artwork & non-blocking generation.**
  - Take pictures are drawn as 1:1 square album covers in the style of Hipgnosis, explicitly including the song title and style prompt with ~30% randomised probability of well-worn sleeve wear.
  - Picture creation waits until audio rendering is complete before queueing, ensuring external image requests never block or delay audio rendering.
  - Corpus trigger words and well-known artist names are automatically stripped from image prompts to prevent external model refusals.
  - Consolidated logging outputs a single full prompt log entry under `[yue2.jobs]`.
- **Album cover pop-up preview.** On the main page takes grid, hovering or clicking the cover initial square in the top-left of any take card with artwork opens a floating pop-up preview of the album cover. Clicking the preview opens the full-screen lightbox view.
- **Resilient external LLM error handling & session fallback.**
  - When an external LLM returns an HTTP 429 quota or spending limit error, Yeufonic presents an error alert dialog with the option to switch to local models for the remainder of the session or keep trying after increasing an API budget.
  - A topbar pill and Settings banner indicate when session-local mode is active, with a single click to resume using the external LLM at any time.
- **Proactive engine memory management.** The engine ComfyUI node unloads local Gemma from GPU memory (`/free`) immediately after lyrics generation and before initiating LoRA training, returning ~8 GB of VRAM to the pool for YuE2 audio generation.
- **Studio lyrics lookup (LRCLIB).** Automatic studio lyrics search on lrclib.net before transcription, matching title, artist and duration tags before falling back to Whisper.
- **External LLM guide & unbilled recommendations.** Added a dedicated External LLM section to the user guide under Settings, explaining GPU memory benefits and recommending unbilled API tiers (such as Google Gemini via Google AI Studio) to prevent unintended token charges during bulk corpus analysis.

### UI enhancements

- **Grouped settings.** Settings are now organised into distinct categories (General, Stems & Demucs, External LLM & Lyrics, Take Pictures, YuE2 LoRA Training, and Appearance).
- **Style LoRA suggestion cleanup.** Removed the redundant static strength recommendation line under the Style LoRA picker in the editor.
- **Log hot key.** Pressing **L** toggles the system log window from anywhere on the page.

## 0.0.45 (2026-10-16)

- **Hot keys help overlay.** Pressing **?** (or **Shift + /**) opens an overlay dialog displaying all application keyboard shortcuts grouped by section: main page playback and chosen take actions, the score editor and piano roll, and take comparison. The dialog closes on Escape, on clicking Close or the backdrop, or on pressing **?** again. Typing in text fields is left alone so question marks in lyrics, styles and titles are unaffected.
- **Resilient fallback on external LLM and image model limits.**
  - **Take picture drawing:** When set to *The external LLM's image model*, if an external draw request fails (HTTP 429 rate limits, quota/credit exhaustion, timeout), picture generation gracefully falls back to FLUX.2 [klein] on this PC if installed. If a song render is active on the GPU, drawing steps aside to the waiting queue so song renders are never interrupted.
  - **Take picture description:** When set to *External LLM*, if the description request fails, it seamlessly falls back to describing from the take itself (title, style tags and lyrics imagery) without failing the picture.
  - **Lyric drafts from prompts:** When *LLM for writing lyrics & style tags* is set to *External LLM*, if drafting fails or hits rate limits, Yeufonic falls back to drafting with local Gemma on the engine (if installed) and displays a clear warning in the status bar alerting you that external limits were hit.
  - **Lyrics from recordings & style tags:** If hearing lyrics with the external LLM fails, Yeufonic falls back to Whisper and flags the warning in the status bar. Corpus style tagging similarly falls back to local Gemma on the engine.
- **Performance, deduplication and code maintainability.**
  - **Database transactions & query performance:** wrapped startup initialization in atomic database transactions, optimized single-record lookups to `.fetchone()`, added thread-safe settings locking, and batched N+1 style resolution queries.
  - **Canonical music theory & lyrics:** centralized pitch, interval and ABC notation conversion in a shared `app/music.py` module, unified section tag synonyms in `app/lyrics.py`, and eliminated circular dependencies.
  - **Audio & storage speedups:** unified FLAC header parsing to read streaminfo directly across normalization, audio duration and tagging routines without spawning external `ffprobe` processes; cached LoRA metadata by file modification time.
  - **Engine & frontend rendering:** precalculated harmony bias penalties, cached NVML library handles to avoid reopening the shared library, recycled piano roll key DOM elements to eliminate layout rebuilds, paused mastering rack meter animations when closed, and throttled waveform playback updates.

### UI enhancements

- **The editor can fill the window.** A button in its top right corner, after Close, makes the editor fill the whole browser window, and a second click puts it back to its usual size. The editor opens the way you last left it. Filling the window, the words column takes its full height: the lyrics box (once there are words in it) and the structure grow into the room, and the player stays at the foot of the column.
- **The whole picture.** Clicking the picture in the editor's Picture menu shows the whole of it, as large as the window allows; a click anywhere or Escape puts it away and leaves the editor open.
- **Voice cues in the expanded lyrics editor.** Buttons for **+ Male**, **+ Female** and **+ Both** in the expanded lyrics window add `[male voice]`, `[female voice]` or `[both voices]` on the line where the cursor is, and **Done** moves to the bottom status line beside the word count so the buttons fit on one line.

## 0.0.44 (2026-10-14)

- **A picture for each take.** Each new take gets a picture of the song, made once no song is being made when it is drawn on this PC (so it never holds up a plan or a render) and while the take renders when an external LLM draws it, and shown faintly behind the take's card, across the top of the take panel when it is chosen, and behind the editor when the take is open there; a take made inside another shows that one's. It is described from the take's title, style and opening words with no LLM, drawn on white, and the app takes the white out: drawn on this PC a picture takes a few seconds and needs nothing but FLUX.2 [klein]. It is drawn on this PC by FLUX.2 klein 4B, a new install option (**FLUX.2 [klein]**, unticked, about 8 GB; `fetch-models.sh --pictures` for Docker), or by the external LLM's image model where the provider lists one; with neither, Settings says **No pictures**, the default background, and how to have them, until something that can draw is there. The editor's **Picture** button makes a new one or goes back to the default background, for good. Settings turn pictures off, choose who draws (this PC first), who describes (the take itself by default, or Local Gemma or the external LLM, slower) and which image model. The description leaves out real names, which an image model will not draw, and asks for soft lettering.
- **Hot keys.** On the main page single keys act on the chosen take, the one in the left panel: **M** opens the mastering rack (again to close it), **E** opens the take in the editor, **I** shows its details, **N** normalises it or undoes it, **V** opens Variations, **T** Try more, **S** stars or unstars it, **D** deletes it after asking, and **L** opens or closes the logs. They do what the buttons do, they say in the status bar why when a take cannot, and they keep out of the way while you type, while a window is open, or with Ctrl, Alt or the system key held. A button's tip names its key, and the guide has a Hot keys section.
- **Style LoRAs at install.** A new, unticked install option, **Style LoRAs** (`fetch-models.sh --loras` for Docker), fetches 39 style LoRAs by their authors, 3.8 GB, each with a description giving its trigger word and suggested strengths: chanson, canzone, Bulgarian voices, qawwali, militant reggae, J-pop, dream pop, old school hip-hop and sixteen concept sliders. They are CC BY-NC 4.0, gathered unchanged in one Hugging Face repository whose README credits every author, and each is checked against its checksum. A LoRA already in the folder under the same name is left as it is.
- **Mastering rack: a Boost preset.** A sixth factory preset, made by ear: a strong lift of the lows and highs, a touch of the parametric equalizer, the compressor catching only what passes full scale, and no limiter. Unlike the others it comes out a good deal louder than the take it is given, and its loudest peaks clip, which is part of its sound.

### UI enhancements

- **The take that is playing pulses on its beat.** Its edge widens and flashes the Play button's green on every other beat of its score's tempo (following the speed control, and back in step after a seek), with a slow breath for a take with no tempo, and the card sits a little larger than the takes at rest, so the take you are hearing is found at a glance. Reduced motion holds it still.
- **The editor has the take's own buttons.** Sing again, Variations, Try more, Inside, Take out, Normalise and Move sit in the window's top row, larger than on the card, lit as on the card and with tips that follow. The Picture button is an icon among them.
- **The take panel shows the take's picture,** as a banner across its top, behind the buttons and the title, fading out before the details. The title and details over it are bolder, the style chips sit on a soft backing, and the section headings (Style, Sound, Words, Score) on a strip of their own, so they read over any picture.
- **Clearer, larger lettering.** The text on every take card, and the small text in the editor, is a point larger, with a little more weight and a fine edge that keeps it sharp over a picture. A take's picture behind its card is less saturated, so it no longer competes with the card.
- **Mastering rack: delete a preset from its bin.** The preset box is a menu with a bin beside each of your own presets; deleting one leaves the rack sounding as it does. The old Delete button only showed while a preset was unchanged, and put the rack back to flat.
- **The mastering rack follows the theme.** In the light theme it was still black. Its panels are now brushed silver with dark lettering there, each unit keeping its own tint and coloured top edge; the knobs, the meter windows and the readouts keep the dark look of the hardware. The parametric equalizer's graph is drawn in light colours to match. The dark themes keep the rack as it was.
- **Equalizer band tips.** Each band of the parametric equalizer says what it is and how it is set when the pointer rests on it.
- **Backdrop colour.** A setting under Theme tints the page behind the takes with a hue you choose, at a strength from a faint wash to a rich colour, and the page changes as you drag. The take cards, the panels and the windows keep their own colours, and the high contrast theme stays black. Like every setting it is kept by the app, so every window onto it shows the same.
- **The editor's player has its keys.** Space and the arrows work the player for the take open in the editor, as they do the page's player; typing in a box is left alone.
- **The editor is always three columns.** The Editor layout setting, which offered the editor as steps one part at a time, is gone: the editor is three columns with everything in view, and the score on a tab of its own.
- **The layout buttons say what they do.** The buttons beside Starred read Comfy or Compact, and Fit or Wide, for the layout a click gives, rather than the one on show.
- **Escape closes the logs** before anything under them, and closes the popped-out log window.
- **Reload to update** now appears for a change to the page's look, as it did for a change to its scripts.

## 0.0.43 (2026-10-13)

- **Mastering rack: a parametric equalizer.** A new unit between the 1073 EQ and the compressor, with seven bands on a graph. Each band is a dot: drag it across for its frequency and up or down for its gain, turn the mouse wheel over it for its width, double-click it to reset it. A band can be a low cut, a low shelf, a bell, a notch, a high shelf or a high cut, and can be switched off; a cut waits, switched off, at each end. The graph shows each band's own curve in its colour, the curve of all of them together, and, while a take plays, the spectrum of what is heard behind them. **Flat**, beside the kinds, puts every band back to 0 dB and switches the cuts and notches off, leaving each band where it is. A button in the graph's corner sets how many decibels it shows (6, 12 or 18 either side), for fine moves or broad ones. The equalizer is part of the rack's settings: it is kept with the take, and a preset you save holds it. The factory presets leave it out and flat.
- **Mastering rack: all of it in the window.** With five units the rack is taller than most windows. It now takes all the height the window has and is drawn smaller, by as much as it needs for every unit to be seen at once, so there is nothing to scroll. Its lettering is set larger as the rack is drawn smaller, so labels and readouts stay close to their own size and stay readable. **Full size** in its header shows the rack at its own size instead, and scrolls; **Fit** goes back. In a very short window it stops shrinking at a little over half its size and scrolls the rest.
- **Mastering rack: three presets have a ratio the rack has a button for.** Vintage Tube Warmth, Vocal Air & Glue and Acoustic Clarity used compressor ratios between the rack's buttons, so none was lit when one of them was chosen. They are now 2:1, with threshold and output moved so that they come out as loud as before.
- **Mastering rack: a double-click on the compressor's OUTPUT goes to +6 dB.** That is where Reset leaves it; the double-click went to 0 dB, so the two disagreed.
- **Windows: Quit quits.** Choosing Quit from the icon by the clock asked "Quit Yeufonic?" every time. It now quits at once, and asks only when a render or a training run is going, which quitting would stop.
- **Sing again asks first.** One click on the card's Sing again button started a render at once. It now asks, saying what it will do, and does nothing if you cancel.

## 0.0.42 (2026-10-12)

- **Saved styles.** A **Save** button beside the style menu keeps the style in the Style box under a name you give it. The menu's first entry is **Saved styles**, which opens onto the ones you kept, each with a bin to delete it, and the menu's search finds them with the canned styles. Saving under a name already used replaces that style, after asking. A style is kept without a style LoRA's trigger word, which is put back for the LoRA in use when the style is chosen. They are kept by the app, so the Windows window and any browser see the same ones.
- **The mastering rack opens from the editor window.** A **Mastering** button in the window's header, to the left of Advanced, is there when the take has sound, and is green while the rack changes how the take sounds. The rack opens over the window; Escape closes the rack first, and the window after. With the rack open there, the keys are the page's: space plays and pauses the take, the left and right arrows move through it, up and down set the volume.
- **Mastering rack: the five presets are remade.** The old ones made a take much louder than it came in and pushed it past full scale inside the rack, where it was cut off flat: that was the distortion. Each preset now turns the input down before it adds anything, comes out at about the loudness it was given (Radio Ready a little more), and leaves the peaks under full scale. A take already saved with one of the old presets keeps those settings, and the preset box shows it as Custom.
- **Mastering rack: the limiter limits, and MIX blends.** A peak over full scale used to be cut off flat by the stage before the limiter, so the limiter never saw it and Drive was a hard clip. An over now reaches the limiter whole, the tube stages bend it without a corner, and the ceiling is the most the rack puts out. The compressor's MIX used to thin the sound, because the compressed signal comes out a few milliseconds late and was blended with a dry signal that was not; the dry signal now waits for it. A take mastered with Drive up, or with MIX below 100%, will sound cleaner than it did.
- **Mastering rack: the compressor's OUTPUT is all the gain it adds.** The browser's compressor raises what it puts out by an amount of its own, more the lower the threshold and the higher the ratio, so a compressor with OUTPUT at 0 still made a take louder. The rack now takes that amount off, and OUTPUT at 0 leaves the quiet parts as loud as they were. Settings already kept with a take, and presets of your own, are read with that amount added to their OUTPUT, so they sound as they did and the knob shows the whole of it. The flat preset's compressor waits at +6 dB for the same reason: switched in, it compresses without a drop in level. The knob now goes up to +30 dB.
- **Mastering rack: saving a preset under a name already used replaces it.** It used to add a second preset with the same name. The rack now asks, then writes the preset over; presets left sharing that name by earlier saves become one.
- **Mastering rack: opened for another take while one is playing, it plays that take.** The take that was playing used to stop and leave silence; now the take the rack is set for is heard in its place. With nothing playing, opening the rack starts nothing.
- **Mastering rack: Dock and Float mean what they say.** A docked rack stays at the foot of the window and is no longer moved by dragging its header; Float lets it be dragged, and puts it back where it last floated. The first Float is centred by the rack's real height, where it used to land almost where the docked rack was.
- **A take's title has the top of its card to itself.** The small buttons that sat beside the title (Sing again, Variations, Try more, Inside, Normalise, the mastering rack, Move) are now on the status line, to the right, so a narrow card shows its title and not its first letter. A status too long to share the line takes it, and the buttons go under.
- **The takes inside a take look like they belong to it.** The cards in an open panel have the lighter shade of the take that holds them, where they used to look like more of the list.

## 0.0.41 (2026-10-12)

- **Piano roll:** saving a score no longer drops a chord that changes at a tie or part-way through a rest, and no longer moves a note by a semitone where a plain note follows a sharp or flat in the same bar.
- **Takes inside a take:** when one is playing and its panel is shut, the Play button on the take that holds it glows gold.
- **Windows:** the picture down the side of the installer says Yeufonic, where it still carried the app's earlier name. The installer on the release page was replaced for this.

## 0.0.40 (2026-10-12)

- **Takes made from a take are kept inside it (#48).** Variations, Try more and Checkpoints each make several takes of one song, and they used to sit in the list beside the take they came from, told apart by the end of their titles. They are now kept inside that take, so a space lists songs rather than every render of each. A take that holds any, finished or still being made, has an **Inside** button on its card, lit orange, and its card is plainly lighter than the others (a warm tint in the light theme). It opens a panel under the card with the takes inside as cards of their own, each one a take like any other: play it, star it, save it, double-click it to open its song and score. A take shows there once it is finished. There is one level: a take inside another holds none of its own, and **Take out** on its card makes it a take of its own again. While a panel is open, Select all, Starred, the kind buttons, Compare, Delete and the player's previous and next work on the takes in it. A search finds takes wherever they are. **Deleting a take deletes the takes inside it**, after a warning that says how many, and moving a take to another space takes them along. Checkpoints, pressed with a take open in the editor, puts its takes inside that take; for a new song the take on the last checkpoint ticked holds the others, and it is not offered from a take that is itself inside another. Try more no longer ticks the takes it makes: with the panel open, Select all and Compare do that. Takes made before this stay as they are. An agent using the MCP server sees how many takes a take holds and can list them.
- **Checkpoints closes the editor.** Pressing Render in the Checkpoints window left the editor open over the library, which looked as if nothing had happened. It now closes, as it does when a plan is written, and the library shows the take being made.
- **Take cards stand out from the page.** A card had a faint outline on a page almost its own colour. In the dark and Studio themes it now has a clearer outline and a lit top edge; in the light theme a soft shadow lifts it; the high contrast theme, whose outline was already strong, is unchanged.
- **A mastered take's card says so.** The mastering rack's button on a card is lit green when the rack changes how that take sounds.
- **Lyrics in the piano roll follow the tune of a song from a prompt.** The roll shared the lyrics out section by section, and a plan's sections are seldom the lyrics' sections. A heading followed at once by a voice cue such as `[male voice]` counted as a section with no words, so the first sung phrase had none, and each block of the lyrics was squeezed into whichever section of the plan came next. Where the two do not count the same, every line is now fitted to the whole melody at once, as a cover's words already were, and a line that only says who sings is no longer a section. A score matched before this keeps the words it was given: **Match Lyrics** sets them again.
- **Words matched to a score counted in thirty-seconds are in order.** Matching a cover's or an import's words to its score read every length as a sixteenth. In a score that counts in thirty-seconds a bar then ran on into the next, the notes of neighbouring bars were taken out of order, and the words came out shuffled. Lengths are read in the score's own unit, fractions and whole bars of rest included.
- **Match Lyrics leaves the score's sections alone.** When the lyrics had more headings than the score had sung sections, the piano roll divided a long section at its pauses to share the words out, and wrote that division into the score as new `% verse` lines. The division is now only its own working.

## 0.0.39 (2026-10-11)

- **Voices follow the cues: a man, a woman or both, line by line.** A line in the lyrics such as `[male voice]`, `[female voice]` or `[both voices]` says who sings the lines under it, until the next cue or the next section. A cue alone did not decide the voice: the render takes the singer mostly from how high the melody is written, and the planner tends to write a verse in two octaves, changing every four lines or so whoever was cued, so a block of eight lines for one singer could come out shared between two. With **Voices follow the cues** ticked (under the lyrics box, shown once the lyrics have a cue; on for a new take), each cued stretch of the plan's melody is moved by whole octaves to where that voice sings, low for a man and high for a woman; for both, the line is put where a woman sings and the second voice is left to the render. The lyric lines are matched to the phrases of the melody over the whole song; phrases that sit together move together, so a tune is not broken in the middle; a plan that is already as cued is left exactly as it is. Nothing else in the plan changes. It is done when the plan is written and again before each render, so it follows a change to the words or the score, and it works for a cover's words too. The Score page has **Voices to cues**, which does the same once to the score in the box, for a take made before the tick existed or with it off. Who sings a line is still partly chance: with the melody in the right place most lines go to the voice cued, and another seed can put right one that did not. Details shows the setting. The guide's chapter on writing a song from a prompt explains the cues.
- **A long song is no longer cut short by its cap.** The length cap of a song or an instrumental from a prompt now rises to fit its plan when the plan is written: to the plan's length with about ten seconds to spare, rounded up to ten, as a recording's score has always set a cover's. It is only raised, never brought down, and never past the 900 seconds the engine allows. A cap you typed yourself stays as you set it, and what is made from that take keeps it. A plan more than a third longer than its cap, and over eight minutes, is still written again rather than taken for a song.
- **The cap a new take starts with is a setting.** Settings has **Length cap for a new take** (4, 6, 8, 10 or 15 minutes; 6 as before), and `DEFAULT_CAP` in the environment sets what it starts at. A take made through the API or by an agent without a cap gets it too.
- **The mastering rack's preset box says what the rack holds.** When the rack takes up another take's settings, as it does when the take playing changes, the box names the preset those settings are, a factory one or one of your own, where it used to go on showing the last preset chosen. It shows **Custom** once a control has been moved away from a preset.

## 0.0.38 (2026-10-10)

- **Vintage Stereo Imager & Spatial Processor.** Added a skeuomorphic stereo imaging module to the Vintage Mastering Rack, positioned immediately before the master limiter:
  - **Bigness width control:** Seamless stereo soundstage width management from mono fold-down (0), transparent stereo (1), up to expansive spatial stereophony (9).
  - **Bass punch filter:** Dedicated 85 Hz mono-summed low-end punch filter keeping sub frequencies centred and punchy without stereo smear.
  - **Analogue tube harmonics:** Tube saturation circuit introducing gentle musical warmth across the stereo bus.
  - **Range & Stage spatial network:** Band-focusing filter network and all-pass phase rotation to shape stereo spread and depth.
- **A saved take sounds as it plays.** Saving a take the mastering rack changes renders the file in the page, through the chain that plays it: the same nodes and the same settings code, on an offline context at the file's own sample rate. The server converts and tags that file and no longer processes the sound itself, so there is no second version of the chain to drift from the first. If the render fails, nothing is saved and the status line says so. The take itself is left untouched.
- **A rack nobody has touched does nothing.** The compressor, the stereo imager and the limiter start switched out, and the rack is in the path only when something in it changes the sound, so a take plays and saves exactly as it was made until a control is used. Turning a control of a module that is out switches it in. Settings kept by earlier builds, which had all three in at their starting values, are read as out where they were never adjusted, and a take that was only played or saved no longer has settings written to it.
- **A page left open across an update says so.** A page loads its scripts once, and after the app behind it is updated and restarted it goes on running the old ones. The header now shows **Reload to update** when the page's scripts are not the ones the app would serve, and a save that an older page asks the server to master is refused with that advice rather than handed over unmastered.
- **The limiter's Out is a true bypass,** like the other modules', and a render keeps the take's sample rate rather than the sound card's.
- **Windows: Save asks where to put the file.** The app's window is told to ask on every start, so an install whose window was first opened by an earlier version asks too, where it used to save straight to Downloads.
- **Mastered audio export cache prevention:** Enforced `Cache-Control: no-cache, no-store, must-revalidate` headers across audio download and export endpoints so browsers never serve stale or unmastered cached audio.
- **AudioContext autoplay reliability:** Global user gesture listeners unlock and auto-resume the Web Audio context immediately on playback and transport actions, ensuring audio begins without first having to open the mastering rack.

## 0.0.37 (2026-10-10)

- **Vintage Mastering Rack & Channel Strip.** A skeuomorphic studio mastering rack with ultra-low latency real-time Web Audio DSP and matching export rendering:
  - **1073 Equalizer:** Preamp drive gain (-15 to +20 dB), high-pass low cut (20 to 300 Hz), low shelf (35 to 220 Hz, ±16 dB), mid peaking bell (360 Hz to 7.2 kHz, ±18 dB), 12 kHz high shelf (analog 6.8 kHz corner slope, ±16 dB), phase invert, and output trim.
  - **Vintage Compressor:** Fast FET-style compressor with stepped ratios (2:1, 4:1, 8:1, 12:1, 20:1, and "All Buttons In" mode), threshold, attack (1 to 80 ms), release (50 to 1200 ms), makeup gain, parallel mix blend, and an analog gain reduction VU meter.
  - **670 Variable-Mu Master Limiter & Tube Warmth:** Clean input drive, tube warmth harmonic saturation curve, true peak ceiling control, and release timing.
  - **Chassis & Workflow:** Draggable floating or bottom-docked chassis, take header selector with quick-access M icon on each take card, factory and user preset manager, and master bypass A/B auditioning.
  - **Export Rendering:** All mastering rack settings are non-destructively saved per take and baked into exported FLAC, WAV, and MP3 renditions.
- **Piano Roll improvements:**
  - **Follow playback auto-scroll:** The piano roll view smoothly scrolls to follow the active bar as audio plays, keeping the playback position in view.
  - **Voice toggle:** Switch quickly between Vocal and Instrumental voice parts in the Piano Roll (with dedicated button and keyboard shortcut).
  - **Key signatures and accidentals:** Corrected note pitch resolution and accidental tracking in flat keys (such as F, B♭, and E♭), respecting measure barlines and key signatures.
  - **Score saving:** Score edits now auto-save on modal exit and editing, and the score modal has an explicit Save button.
- **Transport bar & take selection:**
  - Selecting or highlighting a take now links its recording to the transport bar, so pressing Spacebar immediately plays the selected take.
  - Selecting another take does not abruptly stop active playback; playback continues undisturbed until Spacebar or Play is clicked.
  - Double-clicking any take card immediately opens the Take Editor.
- **Modal and editor ergonomics:**
  - The song and score editor modals remain open when clicking outside on the backdrop, preventing accidental lost state.
  - Relocated the Take Editor Close button to the top-right header.

## 0.0.36 (2026-10-09)

- **CPU and GPU usage in the header.** Next to the version number, two subtle indicators show current GPU and CPU utilisation in percent, updating live with the app's state polling.
- **Refreshed UI.** Take cards, action buttons and waveforms have a refreshed look across all themes, and the README screenshots have been updated to match.
- **The end-of-render notes can be dismissed.** "Ran to the length cap" and "Stopped before the last section" have a × at their end, as the
  weak-render note has, for when the end sounds fine. A new take made from one starts with the note again.
- **The section list says when a take ended short of its score.** A render that is more than about 5 percent shorter than
  its score (and at least 6 s) now gets a line under the section list saying by how much, and that the list can be out of
  step with the audio, more so later in the song. The score's section times are right for the first part of every take and
  for takes that render in full; they drift after a render has compressed or skipped something.

## 0.0.35 (2026-10-08)

This release changes the engine image (the Harmony node), so a Docker install needs `docker compose build engine`
and a recreate as well as a pull.

- **Build a song's structure, then write the words.** Song from a prompt has a structure builder above the lyrics, as an
  instrumental does: add, remove and reorder sections, or start from one of eleven common shapes. It includes an
  **interlude**, an instrumental passage the planner plays on its own. Write lyrics follows the structure and asks how
  many lines a verse or chorus has (more lines make a longer song), **Put sections in the lyrics box** lays the
  sections out to write under by hand, and the lyrics editor has buttons for intro, pre-chorus, interlude and outro.
  The old Structure dropdown in the Write lyrics window is gone, replaced by the builder.
- **How the lines sound.** The lyric writer no longer defaults to eight-syllable rhymed couplets, which is what its old
  instruction ("6 to 10 syllables, with rhymes") produced almost every time. Write lyrics has a **How the lines
  sound** choice that shows the syllables each line aims for: Natural (the default, a mix of short and long lines
  with some rhymes), Regular rhyme (the old shape), Spoken rhythm, Loose rhyme, Short and punchy, and Long and
  flowing. The last pick is remembered.
- **Follow this structure exactly.** A tick under a song's lyrics box makes the plan write exactly the sections the
  lyrics name, in order, and no others (so no intro or outro of its own). It steers only the name the planner writes
  after a section comment and holds the plan's end back until the last section has begun; the planner still decides
  what the music is. An instrumental is not affected.
- **A chorus no longer opens the way the verse did.** From Colourful up, the Harmony step also takes logits from a
  chord that would repeat how the previous section opened (its first four chords, position for position). It chooses no
  chord and forbids none, and the chords inside a section can still loop. **Sections open differently** in the Advanced
  settings follows the Harmony step by default, or can be set to Always or Never for a take.
- **Details shows the structure.** A take's Details lists the structure it was asked for (the lyrics' sections, with
  their line counts) and the sections the plan wrote, with where each starts. The builder says when a list is longer
  than the planner usually writes (8 to 10 sections), and when edited words have more sections than a take's tune,
  or far more syllables than it has notes (long lines on a tune made for short ones come out repeated or dropped),
  **Keep this tune** is unticked, with a line saying why, so a new plan is written for them.
- **New songs start at Harmony Varied and interpretation Wide,** where they used to start at Familiar and Standard: our
  own testing found that pair gave the most musically interesting renditions. Both can be changed, existing takes keep
  their own, and the API's defaults are unchanged.
- **Write lyrics remembers the brief.** What a song was said to be about is kept with the take, and opening a take and
  pressing Write lyrics shows it again. A take made with new words keeps it, or takes the one you changed it to.
- **Render this score makes a new take.** A take that already has audio is rendered as a new take beside it, so a render
  never overwrites one that may be worth keeping: for songs and instrumentals, from the Score page and from a planned
  instrumental's main button, whatever was changed. The new take keeps the title of the one it came from. A take with
  no audio yet is filled in, and the card's own Render action is unchanged.
- **More styles to start from.** The Style dropdown has 200 styles. About 125 are new and cover mainstream genres (pop,
  rock, country, R&B, gospel, Latin, metal and more), with more rap, hip-hop, trap and EDM; some of the most niche
  of the old ones were dropped to make room. Songs and covers have five more one-click presets.
- **Filter takes by kind.** Song, Cover and Instrumental toggles beside the library's filters show only those kinds in
  whichever space is open. Pick more than one, or none for every kind; the choice is kept across a reload.
- **Write lyrics closes when the draft starts.** The window used to stay open and tell you to close it; the progress
  already shows beside the lyrics box.
- **The mode buttons keep one order.** Song, Cover and Instrumental are in the same order in the editor as on the
  library's buttons.
- **The guide has a chapter on writing a song from a prompt,** going through every option in the order the editor
  shows them, with what to change to make a song longer.

## 0.0.34 (2026-10-08)

- **A corpus without vocals.** The corpus **Voice** menu has a **none** entry for instrumental songs (#40): the
  vocal is not separated and Whisper does not run, a song's lyrics are the section tags from its score
  (`[instrumental]` without one), the caption leaves out the vocal clause, and the lyrics review and its tick
  do not apply. Style descriptions use the local model when it is installed, as the external one would have only a
  title. Changing a corpus's Voice to or from **none** updates the songs already analysed.
- **Render this score makes a new take.** A take that already has audio is rendered as a new take beside it, so a
  render never overwrites one that may be worth keeping: for songs and instrumentals, from the Score page and from a
  planned instrumental's main button, whatever was changed. The new take keeps the title of the one it came from.
  A take with no audio yet is filled in, and the card's own Render action is unchanged.
- **Play after switching spaces.** A take paused in one space can be resumed after switching to another; Play
  did nothing because the player had lost the take.

## 0.0.33 (2026-10-07)

### Changed
- **Make an instrumental is now available for covers as well as for songs from a prompt.** It was only on a song's Score page, and on a cover it showed or not depending on what the editor had held before. A cover's page now always
  shows it (a cover has no plan to render again or write anew, so it is the only button there), with a line saying what it does.

## 0.0.32 (2026-10-07)

### Added
- **A Details button on a take** lists what it was made with, in words (model, mode, seed, interpretation, production polish, whether the volume was normalised, style LoRA and strengths, length cap, the Advanced
  settings and the style), with a button to copy it as text.
- **Make an instrumental from a song's or cover's score.** A button beside **Render this score** makes the same score as an instrumental in a new take, leaving the original as it was: the sung melody is
  given to an instrument, only the score's section tags are sent in place of the words, and the style loses its vocal descriptions. Emptying a song's Vocal part by hand did not stop it singing,
  since the render sings the words it is given.

### Changed
- **Switching a corpus song's words between versions no longer drafts them again.** Each version keeps its own finished words, edits and checked tick: the first choice of a version drafts it (and calls the
  external model to mark its sections), and every switch after that puts its words back at once. Before, each switch drafted again and threw away what was in the box, even for a version drafted before.
- **Each interpretation shows what it does as a tooltip in the menu**, so it can be read before choosing it, not only for the one already chosen.
- **Stems, vocal separation and lyric hearing run on the GPU.** The engine has a Demucs node and a Whisper node, and the app separates a recording's vocal, a take's stems and each corpus
  song's vocal, and hears the words of a separated vocal, there, as jobs in the engine's queue beside plans and renders, instead of on the CPU. **Use the GPU for stems and lyrics** in Settings
  (on by default) turns it off; an engine without the nodes, a LoRA being trained, or `STEMS_ON_GPU=0` keeps the CPU, and a job the engine fails falls back to the CPU. The Docker engine image
  adds both, so an existing Docker install needs the engine rebuilt (`docker compose build engine`); `scripts/fetch-models.sh` now fetches the Whisper model for the engine (about 1.6 GB, into `models/whisper`), so run it again before the first lyric hearing; if it has not been, the first hearing
  fetches it and the song's line says so. The Windows installer adds Demucs and Whisper (with the CUDA 12 libraries Whisper needs, a little over a gigabyte more) and fetches the Whisper model for the engine.
  **Updating to this takes longer than usual**: a Docker install rebuilds the engine, and a Windows install downloads about 3 GB more (the libraries and the model).

### Fixed
- **The take card's Sing again, Variations and Try more icons have their tooltips back.** While no LoRA was training, the check that disables GPU buttons during training replaced
  each button's tooltip with an empty one. It now puts the button's own tooltip back when training ends, and leaves it alone otherwise.
- The guide no longer says a finished instrumental is checked for singing; that check was removed.

## 0.0.31 (2026-10-06)

### Changed
- **The guide says where to find style LoRAs.** It links published sets that load here, with their licence, and says how to add one; the README points to it.
- **The Corpora pages share LoRAs.** A trained corpus's page has **Download LoRA**, the zip the Style LoRA picker's **Download** gives, and the list of corpora has **Import LoRA** beside **New corpus**, which installs such a zip (or a `.safetensors` file) as the picker's **Install** does.
- **New cover starts with no recording.** It kept the last cover's recording selected, with its score, words and sections still showing. Choosing a recording fills them in again.
- **Writing a plan closes the editor.** It used to stay open on the Score page, which looked as if nothing had happened and invited a second click. The take's card shows the plan being written.
- **A planned instrumental lists its sections to rearrange, as one from a recording does.** The list used to appear only with a source recording, though
  an instrumental written from a structure has a score with sections once it is planned. Rearranging them and pressing **Render this score** renders
  with section tags that follow the edited score, as a new take beside the original when that has audio; an untouched plan keeps the structure it was written with, times included.
- **A take that ends before its score's last section is flagged, and retried once.** The card used to say "stopped early" only when a render fell under 60% of its score,
  which missed most renders that stopped partway through a long score. It now says "Stopped before the last section" whenever the render ends before the last section of
  its score begins (a cap set below the score still counts as the end). A score of a single section keeps the share rule.
- **The section list shows the length cap and warns when the score outgrows it.** Copying a section can make a song longer than its cap, and the render
  then stops before the end. The list now shows the total against the cap, says by how much the render would fall short, and offers to raise the cap. For a
  recording being covered, the cap follows the edited score as it did when the recording was chosen.
- **A cover's section list says what its words need.** The words are matched to the sections in order, so after you add, remove or rearrange sections it says
  whether the Words box needs more blocks, fewer, or a different order.

## 0.0.30 (2026-10-06)

### Added
- **An MCP server, off by default.** With **MCP server** switched on in Settings, an AI agent on the same computer (Claude Code, Cursor and
  others) can make songs, covers and instrumentals and read the library, at `/mcp`. A tool calls the app's own routes, so it has the page's
  checks and effects. It can list and read takes, wait for one to finish, play it (it opens a link in your browser), make a song, a cover from a
  recording in the library or an instrumental (with a length, in a named space, with a style LoRA by name), render again, cancel, star, rename, move
  and delete takes. Takes can share a title, so it works by id and shows a short one; deleting asks twice, and a starred take needs asking for
  again. An instrumental is always given a structure with times, since without times the planner writes plans too long to use. See the guide.
- **More for the MCP server:** try more takes from one, transcribe a recording, split a take into stems (with links to each file and a zip), and
  ask how busy it is.
- A link to a take's audio now plays in a browser instead of saving the file (saving is as before).

### Fixed
- **The Windows installer checked the default ports, not the ones the install uses.** Its check that the app's and the engine's ports
  are free now reads them from `settings.ini`, so an install moved off 8090 beside a Docker copy is checked on its own ports and not
  warned about Docker's. The guide's MCP chapter also says which address to use, and that an agent in WSL cannot reach the Windows app.
- **A failed instrumental plan no longer tells you to lower a style LoRA's strength when none was used.** Every take stores a strength,
  1.00 unless changed, whether or not a LoRA was chosen, and the advice read it as if one had been. It now appears only for a take with a LoRA.

## 0.0.29 (2026-10-06)

### Changed
- **Finished instrumentals are no longer checked for singing.** The check separated a few spans of the audio and
  flagged a take when anything loud enough landed in the vocal stem, which synths and effects could do, and plenty of
  instrumentals have a spoken line or a refrain in them anyway. Renders finish sooner without it, and the engine no
  longer loads the separator while an instrumental renders. The **Vocal check on instrumentals** setting is gone.
  The warning on a *plan* that has a melody in its vocal part ("This plan may sing") stays, as it reads the score.

### Added
- **Rearranging a song's sections.** For an instrumental made from a recording and for a cover, each section in the list can be
  dragged to a new place or moved with the arrows, copied or taken out, and the score is rewritten to match, so a verse, chorus, verse, verse can become verse,
  chorus, verse, chorus. The original sections can be restored until another score is loaded. A cover's words are matched to the
  sections in order, so they need to suit the new order. While the take plays in the editor, the section it is at is lit in
  the list, and double-clicking a section jumps the take to it. Once a take has played after its sections were rearranged, the status
  line says the structure has changed and what to press to render it, until they are put back. (First pass; issue #37.)

### Fixed
- **A cover keeps its score's section names when its lyrics have cue lines.** A bracketed line such as `[strings]` or `[full orchestra]`
  is not a section heading, but a section it stood over was relabelled "verse", so a transcription's intro, interlude and outro all
  read as verses once words were fitted. Such a section now keeps the name the score gave it. Takes made before this keep the names
  they were made with.
- **A recording brings its words back.** Choosing a recording fills the lyrics box with the words heard in it, and now, when none were
  heard, with the words last used for a cover of it. Starting a new cover does the same, where it used to leave the box empty because
  the recording stays chosen. Words already in the box are only replaced after asking.
- **A new take starts clean.** Starting a new song, cover or instrumental no longer leaves the last take's playback controls in the
  editor, and it clears the style LoRA (and with it the trigger word in the style) along with the title, style and score.
- **An instrumental's editor now has the playback controls** a song's and a cover's have.

## 0.0.28 (2026-10-06)

### Fixed
- **Training a LoRA on native Windows.** PyTorch's Windows builds have no FlashAttention, so the trainer's
  grouped-query attention fell back to a kernel whose memory grows with the square of a song's length: a long song
  filled the card, and training slowed to a crawl or stopped the engine. The installer now gives the trainer's two
  attention calls the key/value heads they need (the result is the same, and the fast kernel is used). It is applied
  on every run, so an install updated from an earlier version is repaired, and it stops setup if the trainer's code is
  not what it expects. Docker is unchanged: Linux already had the fast path.

## 0.0.27 (2026-10-06)

### Fixed
- **The MIDI file saved from the Score window now carries its instruments and drums properly.** The file came from abcjs's
  own writer, which put every instrument change on channel 1, left the bass without an instrument of its own, and wrote a score
  with drums as an invalid file: the drum pitches were wrong (a kick and snare came out as a tambourine and a cowbell) and one
  velocity was 128, which a strict MIDI reader rejects. It is now written from the same sequence that plays the preview: a track
  for each part (the vocal and instrument lines, the chords, the bass, the drums), each on its own channel with its instrument,
  the drums on channel 10 at General MIDI pitches, and the tempo and metre in the file. The notes, their timing and the tempo
  are unchanged. Fixes #36.

## 0.0.26 (2026-10-05)

### Fixed
- **The low-memory model was several times slower than full quality on Windows in 0.0.25.** That release put the engine on
  PyTorch with CUDA 12.8, and on that build the low-memory (INT8) model renders far slower; on CUDA 13, which the Windows
  engine ships and which the model was tested on, it is no slower than full quality. The installer no longer installs the
  CUDA 12.8 build, and an install that has it is put back on CUDA 13 when the installer is run over it (only PyTorch is
  downloaded again). Full-quality installs were not affected. Fixes #35.

## 0.0.25 (2026-10-04)

### Known limits
- **Training a LoRA on native Windows.** In our own testing this workflow performs poorly in a native Windows
  environment (it is slow, and on a 16 GB card the engine sometimes stopped). The README and the guide now say so and
  point to the Docker and WSL2 route for anyone who needs to train. Making songs is not affected.

### Fixed
- **The installer says how to quit Yeufonic.** Its prompt, the welcome pages, the update window and the README told people
  to close the window, but that leaves the app running by the clock, so the installer kept waiting. They now say to
  right-click the icon there and choose Quit.
- **A stopped engine showed dozens of error boxes on Windows.** The launcher raised its "engine stopped unexpectedly"
  box from a half-second timer, and the box let the timer fire again beneath it, stacking another every tick until
  the screen was covered. It now stops the timer and shows the box once.
- **Training on a fresh install.** The trainer reads the tokenizer head from its own `fs_audio` folder, and neither
  the Windows installer nor `fetch-models.sh` put it there (only in `audio_encoders`), so a new install refused to
  train with "tokenizer_head … not in ['(run FS_Audio Training Assets first)']". Both now place it in both folders,
  and an install updated afterwards is repaired.
- **The Windows engine used the same PyTorch as the Docker engine.** The installer put torch 2.9.1 on CUDA 12.8 into the
  engine, in place of the CUDA 13 build ComfyUI ships. It did not help training, and it slowed the low-memory model:
  reverted in 0.0.26.
- **Lyric extraction on a fresh install.** A newer release of the audio library PyAV (19) removed an option
  faster-whisper uses to read audio, so on an install set up after it came out, hearing a song's lyrics failed
  with "open() got an unexpected keyword argument 'metadata_errors'". PyAV is now held at the version the app
  was tested with, and an install updated afterwards is repaired.
- **The Windows installer no longer puts a `python3.13.exe` in your own `.local\bin` folder.** Setting up Python for
  the app also left a copy of its launcher there, outside the install folder, where the uninstaller never looked.

### Added
- **An About window,** in the menu: the version, the build it was made from and the model in use.
- **A clearer message when a plan can't be read and a style LoRA is set.** It now suggests writing a new plan or trying a
  different checkpoint, and nothing is changed for you.
- **A line in the Train window on native Windows,** saying training performs poorly there and that Docker with WSL2 is
  recommended. Training is not refused.
- **`engine_args` in the Windows `settings.ini`.** Extra switches for the command that starts the engine, for a PC where it
  misbehaves (for example `engine_args = --disable-dynamic-vram`).
- **A Storage window, in Settings.** It shows where the disk space is going, per area and per corpus, and
  lists what can be given back: the copies made for the engine while songs are analysed, the engine's
  copies of uploads and finished training sets, each corpus's training set (each song written again as
  lossless FLAC) and its training checkpoints. Every item says what it is and what removing it costs, and
  nothing goes until it is ticked and confirmed. A corpus that is training, being exported or analysed is
  refused. The window also holds the settings for tidying automatically: the working copies of a song are
  now removed when its analysis ends (they were never read again), the training set can be removed when
  training ends, and the existing choice about checkpoints moved here.
- **Separated vocals are saved as FLAC.** A corpus song's separated vocal was an uncompressed WAV; it is now
  FLAC, the same audio in about half the room. The Storage window has a **Convert to FLAC** button for the
  vocals already saved as WAV: it converts each, checks the FLAC decodes to exactly the same audio, then
  removes the WAV, in the background and stoppable.
- **A smaller YuE2 model for graphics cards with little memory.** The Windows installer offers
  two sizes on its components page, full quality (BF16, recommended) or low memory (INT8, 4.0 GB),
  and the Docker script takes `--int8`. An install has one: running the installer again changes it,
  and `YUE2_CHECKPOINT` forces one. The app uses whichever is installed, **About** says which.
  Training a LoRA needs the full-quality model, so it is not available on a low-memory install.
  The README has a section on choosing between them.
  Fixes #31.

## 0.0.24 (2026-10-03)

### Fixed
- **Updating from inside the app on Windows.** The installer was started inside the app's own
  process group, so closing Yeufonic, which it needs, ended the installer with it. It is now
  started outside it, and it checks first whether Yeufonic is running: if so it asks you to close
  it and waits (Retry, or Cancel to leave everything as it is), instead of carrying on or
  stopping it for you. A silent install is unchanged.

## 0.0.23 (2026-10-03)

### Added
- **Advanced take settings.** An *Advanced* button in the song editor opens a panel of per-take
  settings: diffusion steps, an *Avoid* hint, key lock, tempo lock, the planner's score length,
  the chord hold limit and outside-chord bonus, the loudness target and the fade-out. They are
  saved with the take, the button lights up when any differs from its default, and *Reset to
  defaults* puts them all back.
- **Key lock moves the plan.** The planner does not follow a key named in the style, so the
  finished plan is moved to the key asked for: every note and chord symbol shifts by the same
  interval and the key signature is rewritten. The plan keeps its mode (a minor plan stays minor,
  with only the tonic moving). A plan it cannot read with certainty (a modal key, or a key change
  part way) is left in the planner's own key, and the log says so.

### Changed
- **MIDI imports find the real bar line.** Some MIDI files start with the first word on the beat
  before the downbeat, which put every bar marker, chord change and phrase a beat out. The drums
  and bass now decide where the first bar line is, and a lead-in gets a short bar of its own. A
  file whose rhythm section does not say is left as it was. `bar_offset` on retrack overrides it.
- **Pasted lyrics are fitted to the whole melody.** The words were shared out section by section
  by count, so one misplaced line shifted every later one, and a text longer than the melody
  squeezed everything early. They are now placed a syllable to a note over the whole song, with
  line ends pulled towards the melody's rests, line starts towards phrase starts, and the notes
  left over held after the word they belong to. Lines that cannot fit are left out from the end.

- **Studio Audio in the piano roll is a mode.** Its button stays lit while it is on, and the
  roll's Play, Pause, Rewind and bar-step controls act on the studio audio, with the cursor
  following it. Only one thing plays at a time: the roll, the notation preview and the main
  player give way to each other, and Roll Sound is greyed out while the studio audio is on.
  Pressed again, the button returns to the ordinary preview. The duplicate button beside Match
  Lyrics is gone.

### Fixed
- **MIDI Tracks window in light themes.** The track rows kept a dark background with dark text.
- **Tempo lock now sets the plan's tempo.** A style that named two tempos, or a planner that wrote
  its own, could leave the plan at a different tempo from the one asked for. The tempo lock now
  replaces the tempo in the style and in the stored plan, and the plan that is shown is the one
  that renders.
- **Tempo and key locks apply to covers.** A cover from a MIDI file or a recording's score kept
  the source's tempo in the score you read, and ignored a key lock. Both now apply to the stored
  score as well as the render.
- **Reset to defaults reaches the server.** After a reset, a plan, render or new-words request
  now puts every setting back to its default instead of keeping the take's earlier values; a
  request that says nothing about a setting still keeps the take's.

### Notes
- *Avoid* is added to the style as a hint; the renderer runs without negative conditioning, so it
  is not a guarantee.

## 0.0.22 (2026-10-03)

### Removed

- **Removed "What is new" menu item.** Removed the menu item to keep the brand menu focused and prevent external browser windows from opening behind full-screen app windows.

## 0.0.21 (2026-10-03)

### Added

- **In-app update download with live progress.** The Windows update flow now streams the installer directly into the user's Downloads folder within the app, displaying real-time download progress, byte counters, and checksum verification. This completely avoids background browser windows opening behind maximized app windows or being intercepted by browser SmartScreen prompts.
- **Direct installer launch and folder reveal.** Once downloaded and verified, the update modal offers direct "Run installer" and "Show in folder" actions.

## 0.0.20 (2026-10-03)

### Added

- **Canned styles dropdown.** A searchable dropdown directly under the Style box with 100 curated styles alphabetized for quick selection, prepending active LoRA triggers automatically.
- **Editor transport for active takes.** The transport controls now display in the editor for playable takes so songs can be auditioned directly.

### Changed & Fixed

- **Cleaner status bar.** Unified status reporting in the bottom status bar and eliminated transient status boxes across views.
- **Empty style default on new take.** Creating a new song, cover, or instrumental starts with a clean, empty style box.

## 0.0.19 (2026-10-02)

### Fixed

- **Windows installer update reliability.** Fixed an issue where updating an existing installation from within the application window was terminated prematurely by Windows Job Object cleanup when closing the previous version. You will be instructed to close any open Yeufonic window prior to running the updater.

## 0.0.18 (2026-10-02)

### Added

- **MIDI import and audition (Experimental).** Drop Standard MIDI files (`.mid`, `.midi`) into Cover mode to generate different, often off-the-wall takes of original tunes. Auto-transcription separates lead vocal melody, accompaniment, and chord progressions into ABC notation and the interactive Piano Roll.
- **Embedded MIDI lyrics extraction & phrase alignment.** Lyrics and text events inside MIDI files are extracted and aligned to the vocal melody across breath pauses and rests.
- **Large piano roll to edit MIDI notes and see how your lyrics match the vocal melody.**
- **Automatic vocal octave normalization.** MIDI lead melody tracks sequenced in lower registers (such as synth leads or guitar tracks) are automatically transposed to a natural singing register.
- **High-fidelity SoundFont audition.** MIDI files can be auditioned in-browser using FluidSynth and General MIDI SoundFonts (`.sf2`). Audio rendering includes automatic peak volume detection and normalisation with true-peak limiting, ensuring multi-track MIDI recordings audition loudly and clearly without clipping.
- **Default SoundFonts installation.** Setup scripts on both Linux/Docker (`scripts/fetch-models.sh`) and Windows (`windows/setup.ps1`) automatically download `Arachno_SoundFont_Version_1.0.sf2` and `github_Jnsgm2.sf2` into `data/models/soundfonts/sf2/`. Active SoundFont can be selected in Settings.
- **FluidSynth on Windows.** The Windows setup and launcher now automatically download and configure official FluidSynth binaries in `tools/fluidsynth/bin`.
- **Themed confirmation and input dialogs.** Destructive actions (deleting takes, stems, recordings, corpora, LoRAs, spaces, or checkpoints, and discarding unsaved score changes) use an in-app modal styled to match the application theme, with focus initially on Cancel for safety, replacing browser popups. Creating and renaming spaces and takes use in-app text prompts with Enter submission, Escape dismissal, and focus trapping.

### Changed

- **Prompt token sanitization.** Section structure markers and prompts sent to YuE2 are cleaned of embedded `w:` lyric headers, ensuring the causal language model does not suffer token collisions or skip subsequent verses.
- **The external model's words win.** With an external LLM set to hear a recording's lyrics, a reply that looks like lyrics is now always used, even where it differs a good deal from what Whisper heard, which had been refused when it had fewer than 60% of Whisper's words or when under 30% of its words matched. Whisper can miss a vocal buried in a mix, and a held syllable it loops on inflated its word count. A reply that refuses, cuts lines short, writes a notice, or is almost nothing, or an error, still falls back to Whisper. When the words cannot be matched to Whisper's times, the lines are spread over the song instead. Obviously this only really works when the lyrics are on the public Internet and can be found via LLM searches.
- **Both versions of a corpus song's words are kept,** and its Review panel has a **Words from** switch to put either in use, the external model's by default. Songs analysed before this have Whisper's or the model's lines only; analyse again to get both.
- Whisper's lines no longer hold a word repeated more than eight times in a row: a vocalise it looped on ("la" written 237 times) is cut back.

### Fixed

- **Corpora badge status scoped to the active corpus.** The top bar badge previously accumulated failed tracks across all corpora in the library, causing it to remain red and report errors in its tooltip even after switching to a corpus whose tracks had all succeeded. The badge now reflects the failure count and working state of the shown corpus.
- A plan that looped could run for ten minutes or more, mostly rests, and the render then ran to the length cap with long repeated intros and sometimes no vocal. It happened with a style LoRA, a short style and Calm plan variety together. A written plan far longer than a song (over 8 minutes, or well past a longer cap), or a song whose vocal line has no notes at all, is now written once more with a new seed, like any unreadable plan, and the take fails with advice if the second comes out the same: describe the style in more detail, or use Normal plan variety with a LoRA.

## 0.0.13 (2026-09-30)

### Added

- **The app says when a newer version is out.** Every four hours it asks its own site for the current
  release — one request, to a file on yeufonic.com, with GitHub's release as a fallback, and nothing
  else leaves the computer. A newer version shows as a quiet pill beside the version in the top bar,
  and the menu offers **Get x.y.z** — the installer on a Windows install, the two commands on the
  clipboard for a Docker copy — beside **What is new**, which opens the release notes. **Check for
  updates** asks on demand and answers in place, which is also where you can see which version you
  are running. It can be switched off in Settings; the menu works either way.
- **Hear a score plan, and take it to a DAW.** The Score window's **Notation** tab plays the plan
  with abcjs, as the box has it: **Play**, the progress, restart and a tempo control sit above the
  staves, the note being played is picked out, and clicking a note puts the cursor on the ABC it
  came from. A plan is heard as it is edited, saved or not, none of it uses the engine, and closing
  the window or moving to another tab stops it. **Download MIDI** saves the score for a DAW, the
  chord symbols written out as a part of their own — the only place the harmony is written as notes
  — and a plan that changes its metre part way is written in the metre it starts in, while the notes
  keep their own lengths.
- **A corpus being prepared says so on its own card.** The badge in the top bar has said it since
  0.0.8; the Corpora screen says it on the corpus itself now — a dot pulsing beside its name and the
  word "preparing…" — kept current while the screen is open, so a corpus working through its songs
  is not one that merely looks unfinished.
- **Every voice plays the instrument the style names.** A score names none: YuE2 writes a melody, a
  second line and chord symbols. With **Instruments** ticked the preview reads the Style the take
  was made with and plays those lines with something that fits — a guitar, a piano, strings, a
  synth, whichever the words point at — stands in for a sung line with a voice, gives the chord
  symbols a part and a bass of their own, and adds drums when the style asks for them, written
  against the score's metre: a backbeat for rock, four to the floor for dance, a ride for jazz,
  something sparser for a ballad. The line beside the player says what it chose, and unticking it
  plays a piano throughout as before. It is a reading of the style, not of the render. Each
  instrument is fetched from its upstream publisher the first time it is used — about 7 MB each,
  kept in the library, offline afterwards — and a score that runs past what its instruments can
  play is shifted by whole octaves into range, with a line saying how far.

### Changed

- **The score preview's controls stay where they can be seen.** The editor's score box takes three
  quarters of the panel it sits in rather than a share of the window, so its heading, its hint and
  the buttons under it are in view on any screen. The chevron beside it has gone: the app holds the
  block open, so it invited a click that could do nothing. The tempo reads as one control instead
  of a dark box wedged against the "%", and the notation tab's caption — "Drawn from the ABC with
  abcjs. It follows your edits." — has gone, because the view showed what it described.
- **Play says when it is preparing.** A score is played from one buffer, prepared in advance, which
  takes a moment on a long one. The line beside the player says "Getting the preview ready…" until
  the first sound, rather than the control looking like it does not work.

### Fixed

- **Changing what a preview plays no longer stops it.** Unticking Instruments or Chords mid-song
  handed the score over again — that is how abcjs changes a tune, and handing it over stops
  playback — so the place in the song is taken before the hand-over and given back after it: still
  playing, still in the same place, and a preview that was paused keeps its place.
- **The line beside the player follows the score.** It was written once from an empty box and kept
  saying "This score has no notes in it yet." while a score played.

## 0.0.8 (2026-09-29)

### Added

- **Try more.** The dice button on a take card renders the same score and words again as several
  new takes: with new seeds, or, for a take with a style LoRA that has a planner half, the same seed
  at other Planner strengths. With a LoRA the result depends on the roll as much as on the
  strengths, and this makes a set to choose from in one go. The new takes are ticked with the
  original. Fixes #27.
- **Compare.** Tick two to six takes and press Compare to play them against each other on one
  shared position: switching keeps the place in the song. Levels can be matched, the names hidden
  for a blind listen, and the one you prefer starred. Fixes #28.

### Fixed

- **Some renders clipped.** A loud render could overshoot full scale by a few dB, and saving it as
  16-bit flattened every peak past it: about one take in six had flat tops, a few of them many.
  The engine now has a peak guard between the decode and the save: it turns the audio down around
  a peak that would clip, in floating point, for a few milliseconds either side, and leaves the
  rest alone, so a render's level changes by hundredths of a dB and no sample is flat-topped. The
  app uses it when the engine has it, so rebuild the engine (`docker compose build engine`) to get
  it; an older engine keeps saving renders as before. `PEAK_GUARD=0` turns it off. Fixes #4.

### Changed

- A take's title stays on one line, ending in an ellipsis when it is long, in the wide layout as
  in the compact one; the tooltip shows the whole title. In the wide layout the details and the
  prompt each keep two lines, and the status line keeps a place of its own, so the parts of a card
  sit at the same height on every card in a row.
- The Try more button has its own icon, a die drawn in three dimensions.
- The guide's advice on LoRA strengths says how to find a good take: the Sound strength changes the
  voice little between 0.3 and 0.6, and the Planner strength works like another seed.

## 0.0.7 (2026-09-29)

### Added

- **Search the takes.** A search box beside the library's filters finds takes with every word typed
  in the title, style, lyrics or LoRA name. It looks through the space on show, or every space with
  the All spaces chip, where a card from another space names it. The last few searches that found
  something are offered under the box. Fixes #26.

### Changed

- **Training takes as much of each song as the card allows.** The cut was a fixed 3½ minutes, so
  most songs in a corpus were cut short. `TRAIN_MAX_MINUTES` and `TRAIN_MAX_TOKENS` now default
  to `auto`: when a corpus is exported and when training starts, the app reads the graphics
  card's free memory and works out how much of each song the dataset builder can hold, and a
  context to fit (about 5½ minutes on a 16 GB card, never below 3½ nor above 6, nor past the
  longest song). The Logs window says what was chosen. Setting either to a number, such as
  `3.5`, overrides it, and a training run that runs out of memory now says so.
- **Training cuts a long song at a section end.** A song longer than the training limit was cut
  where the limit fell, mid-bar, with the whole song's words, so the planner learned that songs
  stop abruptly and were sung words they never reached. The export now cuts it at the end of the
  last section within the limit, fades it out, and keeps only the words of the sections that are
  still heard; with no section end near enough it cuts at the limit as before. The corpus window
  says how much of each long song is trained. Fixes #7.
- **Progress in the editor.** Transcribing a recording shows its progress under the recording's
  buttons, writing a score plan shows it on the Score page, and a take opened while it renders
  shows its render in the editor's bottom bar, as the job card behind the editor does. Each says
  when the job is queued behind another.

### Fixed

- The plan check let through plans that read as scores but couldn't be sung: a vocal line
  spanning more than three octaves, the metre changing more than four times, or a dozen chords
  with double sharps or flats. These are now caught, and, like any unreadable plan, written once
  more with a new seed before the take is marked failed. Fixes #5.
- A render that doesn't stop at the end of its score plays on to the length cap, and was cut off
  there mid-flow. A take stopped by its cap is now faded out over its last few seconds, and with a
  recording the cap allows about ten seconds past the score rather than thirty, so an overrun is
  short. Fixes #24.
- Now and then a render ended long before its score, and the take looked like a short song. A
  render that ends before 60% of its score is now tried once more with a new seed before it's
  called finished; if that ends early too, it's kept, and its card says it stopped early. Fixes #25.

## 0.0.6 (2026-09-28)

### Added

- **An instrumental from a recording.** Instrumental mode can take a recording, as a cover does,
  and render its transcription with the instrumental LoRA, with no plan to write. The structure is
  the score's own sections, so the whole score is played. A sung melody is given to an
  instrument wherever none plays, since a vocal part with notes makes the render sing, and an
  emptied one leaves gaps the model fills with humming. #21.
- **Ten more instrumental styles** under the Style box: acoustic pop, piano ballad, rock band,
  worship ballad, country, funk, blues, reggae, dance and orchestral, beside the first five.
- **Vocals and instruments.** Two more stem models, fast and fine tuned, split a take or a recording
  into the vocal and one **instruments** stem holding everything else, a backing track. Untick
  vocals to keep only the instruments. #20.
- **A corpus song's own style.** Picking a corpus song as the recording fills the Style box with
  the style it was learned with, as its chip has it, with the chosen LoRA's trigger word in front.
  Choosing a LoRA afterwards leaves a style typed by hand alone.

### Changed

- **The log window follows the theme,** the one in the app and the one popped out, where it
  stayed dark whatever the rest of the app wore, and in a light theme its buttons turned white on
  white.
- **The engine's own ComfyUI page is documented,** in the README and the guide: where it is, and
  that its jobs share the app's engine and GPU. Fixes #8.
- **The length cap follows a recording's score.** Choosing a recording, for a cover or an
  instrumental, sets the cap to its score's length with half a minute to spare, where 360 seconds
  would cut a longer song short. A cap typed by hand, or a take's own, is left alone.

### Fixed

- A training checkpoint, or a previous run's LoRA, showed none of its LoRA's learned styles. It now
  offers the same chips, and its **Download** carries them in the note. Fixes #17.
- A score in 6/8 was said to describe about twice the music its recording held, with a warning that
  its tempo was probably wrong when it was right. A score's length now counts each bar in quarter
  notes, a multi-bar rest as all its bars, and a change of meter part way. The same miscount could
  mark a corpus song *score: first N min* when the whole song was there. Fixes #18.
- Choosing a second recording left the first one's words in the Lyrics box, so a cover could be sung
  with another song's words. Words the app put in from a recording now follow the recording chosen,
  and go when it has none; words typed or edited in the box are replaced only after asking. Fixes #19.
- The vocal check on an instrumental listened to only three short spans, at a quarter, a half
  and three quarters, and missed a voice that came and went between them. It now hears a span from
  every fifteen seconds, so a voice lasting that long cannot fall between two. Fixes #22.
- Deleting a corpus could fail to mention its LoRA, found by a name search that missed a
  two-word name such as "First Second" in first_second_lora. It now uses the LoRA the corpus
  recorded, with its checkpoints and previous runs. Fixes #3.
- Renaming a normalised take moved its louder copy to a folder named after the new title and left
  the file as rendered in the old one, so Normalise could not be undone; the old folder stayed
  too. A rename now brings the file as rendered along and clears the old folder, and at start the
  app puts back any file as rendered an earlier rename left behind. Fixes #2.

## 0.0.5 (2026-09-28)

### Added

- **Themes.** Settings → Theme: Dark, as before; Light; Match the computer, following the
  system's light or dark; Studio, a warm dark with amber; and High contrast. It changes at once,
  and the browser remembers it so a page opens in it without a flash of the dark one. The log
  window stays dark in every theme.

### Fixed

- **+ Song** or **+ Instrumental** after a cover asked whether to discard score changes nobody had
  made. Fixes #16.
- **+ Song**, **+ Cover** and **+ Instrumental** kept the last take's style and settings. They now
  start from the defaults: an empty style (with a chosen LoRA's trigger word), a 360-second cap,
  Harmony Familiar, Plan variety normal, Interpretation Standard, Production polish on,
  Normalise off, and a new seed that is not held. A chosen LoRA stays chosen.

## 0.0.4 (2026-09-28)

### Added

- **Cover a song from a corpus.** The recording list offers every analysed corpus song, folded by
  corpus, with a filter. Picking one makes it a recording at once, with the score and words its
  analysis found, laid under the score's sections, and its separated vocal kept for Extract
  lyrics. The file is linked, not copied, where the disk allows. #14.
- **Filter a big LoRA's learned styles.** Past a dozen songs, a filter box and a row of the tags
  that recur across the corpus narrow the style chips, tags combining; the list shows its first
  dozen until Show all.
- **Finish a training run that ended early** from what it saved. The corpus window says when and
  why a run ended, and after which step; **Finish with what it saved** makes the trainer's best
  copy, or its last checkpoint, the LoRA, as a finished run does, with its checkpoints under it
  and no GPU time.
- **Run all** in the corpus window analyses, exports and trains one after the other, on the server,
  so a big corpus needs no one to wait for each step. It asks about an earlier LoRA first, analyses
  only what still needs it, leaves out and names any song whose analysis fails, and waits for
  anything already using the engine before it trains. #15.

### Fixed

- **Training no longer has a time limit.** A run was stopped at 2.5 hours, by a clock that did not
  look at progress, at step 1325 of 1400 while it was reporting a step every few seconds. The
  app told the engine to stop it. Training shows its progress and has Stop, and an engine that
  goes away, loses the job or dies is caught without a clock.
- The corpora badge could freeze on its last count, still pulsing, after one failed update during
  a restart. It now tries again.
- The New corpus window's folder picker had no way back from one of its starting folders to the
  list of them, and on Windows listed each subfolder by its whole path. It now has *all folders*
  there, and shows subfolders by name. Fixes #13.

## 0.0.3 (2026-09-27)

### Changed

- **A training run's checkpoints fold under their LoRA** in the Style LoRA list, behind a
  "▸ 9 steps" toggle beside its name, in step order, instead of sharing one Training checkpoints
  group with every other run's. A previous run's fold under its dated LoRA the same way. A
  checkpoint whose LoRA has been deleted stays in that group.

### Added

- **Same tune, new words.** The planner reads all the lyrics before it writes a note, so changed
  words get a new tune even with the same seed. When a take's words are changed in the editor,
  **Keep this tune** appears, ticked, and the main button sings the take's score with them instead:
  a new take with the same seed and whatever else the editor shows, leaving the original as it
  was. Untick it to write a new plan for the words. Before, rendering a take's score sang its saved
  words, whatever the editor held.
- **Delete a corpus's checkpoints from its Edit form.** **Training checkpoints** there lists each
  run's, this run's and any previous run's, with their sizes, to tick and delete in one go. Only
  step files: the finished LoRA keeps its own Delete LoRA, and a corpus that is training keeps its
  checkpoints until it finishes.

### Fixed

- Running out of GPU memory now says so. A job the engine failed that way said only the engine's
  CUDA error, and one lost when the engine crashed and restarted said "the engine lost the job".
  Both now say the GPU ran out of memory, with what to try, and a job lost to a restart for
  another reason says the engine stopped during it. The engine notes the error that kills its job
  thread for the app before it goes, and the app also keeps the error the engine sends for each
  job, so this does not rely on reading the engine's log, which is kept only as a fallback for an
  engine built before this. Rebuild the engine to get it. When the engine stays up without its
  job thread, still listing the dead job as running, the job fails at once instead of waiting out
  its time limit, the header says **Engine needs a restart**, and new jobs wait for the restart
  instead of queueing behind the dead one. The Train window warns before a run when less GPU
  memory is free than training needs. Fixes #12.
- The engine's start-up message, "To see the GUI go to", gave the engine's own address, and on
  Docker as 0.0.0.0, which a browser cannot open. It now gives the app's. On Docker the app's port
  can be moved with `APP_PORT` in `.env`, and the message follows it. Rebuild the engine to get
  it.
- On Docker, the app ran as user and group 1000 whatever the host's ids were, so on a host where
  yours differ its files belonged to a group, and perhaps a user, that does not exist there.
  `compose.yml` now reads `APP_UID` and `APP_GID` from `.env`, and `scripts/fetch-models.sh`
  writes yours there. An existing install can run the script again, or set them by hand; the
  README says how, and how to hand over the files written before. Fixes #11.
- Rendering a take's score again now uses the editor's style, style LoRA and strengths, length cap
  and mode. It kept the take's own, so choosing another LoRA and rendering changed nothing. With
  **keep this seed** unticked it now rolls a new seed, as the guide says, instead of reusing the
  take's.

## 0.0.2 (2026-09-27)

### Changed

- **The left panel is now a read-only sheet for the selected take,** and making and changing takes
  happens in an **editor window**: three columns with the score on a tab of its own, or steps, as
  **Settings → Editor layout** chooses. The panel's **+ Song**, **+ Cover** and **+ Instrumental**
  start something new; a card's Score and Again buttons, or a double-click on a card, open the
  editor. The panel folds away, from a chevron beside it, to give the takes the width.

### Fixed

- Opening a take in the editor now brings back its length cap, which kept whatever the last take
  had. The take panel shows the cap too.

## 0.0.1 (2026-09-27)

**Yeufonic 0.0.1: YuE2 Studio, renamed.** It carries on from YuE2 Studio 0.0.37, whose history and
changelog are in the archived repository, [dynamohum/YuE2gen-studio](https://github.com/dynamohum/YuE2gen-studio).
Everything YuE2 Studio did, Yeufonic does. The version numbers start again.

### Changed

- **The name.** The app, its Docker project, containers and images, the Windows installer and its
  install folder are now Yeufonic. "YuE2" still names the model the app runs.
- **On Windows, the page opens as soon as the app is up,** rather than after the engine. The engine
  starts alongside it, the header says *Engine starting…*, and anything asked for meanwhile waits.
  How long each took to start is kept in `logs\launcher.log`.
- **On Windows, Yeufonic runs like an app,** with no console window. It opens in a window of its
  own, in your default browser when that is Chrome, Edge, Brave or Vivaldi and otherwise in Edge,
  has an icon by the clock to reopen it or quit, and shows as *Yeufonic* in Task Manager.
  Closing the window leaves it running, and Quit asks first. *Yeufonic (with console)* in the
  Start menu keeps the old console for diagnosing.

### Added

- **Moving from YuE2 Studio:**
  - **Windows:** the installer finds a YuE2 Studio installation and updates it where it is, in
    its own folder. Your library, settings, LoRAs and models stay, so nothing is downloaded again.
  - **Docker:** a script moves them from an old clone into a new one.
- A saved take is tagged with its title, its lyrics and "Made with Yeufonic".
- Clicking a take's *Normalised* label undoes the normalise.
- **Normalise to** in Settings: how loud a normalised take is made, −16, −14 or −11 LUFS.

### Fixed

- Normalising a take whose peaks were already high could make its volume dip and swell. It now
  applies one gain to the whole take, and limits only the peaks that would clip.
