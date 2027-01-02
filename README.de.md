<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Ganze Songs mit bearbeitbarer Partitur, erzeugt mit YuE2 auf deiner eigenen GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-de.svg" alt="Songs aus einem Prompt · Covers deiner Aufnahmen · Instrumentals · Style-LoRAs: selbst trainieren oder importieren · Stimmen: selbst trainieren oder importieren · Stems und Mastering" width="100%"><br>
  <img src="docs/readme/chip-engines-de.svg" alt="zwei Engines: ComfyUI oder yue2.cpp" width="50%"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-de.svg" alt="Beispiele auf yeufonic.com" width="50%"></a><br>
  <a href="app/static/guides/de-DE.md#jam-jam"><img src="docs/readme/chip-jam-de.svg" alt="Jam: Stile oder Stimmen am Take ausprobieren und sofort zwischen ihnen wechseln" width="50%"></a><a href="app/static/guides/de-DE.md#gesangsharmonie-vocal-harmony"><img src="docs/readme/chip-harmony-de.svg" alt="Harmonien: bis zu 6 geschichtete Harmonien für jeden Take mit Gesang" width="50%"></a><br>
  <a href="app/static/guides/de-DE.md#karaoke-begleitspuren-experimentell-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-de.svg" alt="Karaoke: Hauptgesang entfernen und mitsingen, mit dem Text auf dem Bildschirm" width="50%"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-de.svg" alt="Musikvideos: ein Sänger trägt deinen Take vor, in Szenen, die eine Geschichte erzählen" width="50%"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=Version&labelColor=17121f&color=7b5cff" alt="Version"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=Downloads&labelColor=17121f&color=b04dff" alt="Downloads"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=Sterne&labelColor=17121f&color=d94dc4" alt="Sterne"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=letzter%20Commit&labelColor=17121f&color=ff4d94" alt="letzter Commit"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/Lizenz-privat%2C%20nicht%20kommerziell-fb923c?style=flat-square&labelColor=17121f" alt="Lizenz: privat, nicht kommerziell"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Deutsch</b> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="Die vierminütige Tour durch Yeufonic auf YouTube ansehen" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">Die vierminütige Tour durch alle Funktionen auf YouTube ansehen (1440p)</a> — die gesamte Musik im Video wurde lokal in Yeufonic erzeugt.</sub>
</p>

<p align="center">⭐ <b>Gefällt dir Yeufonic?</b> <a href="https://github.com/yeufonic/yeufonic">Gib ihm einen Stern auf GitHub</a>: So finden es auch andere.</p>

---

> Diese Seite ist eine maschinelle Übersetzung des [englischen README](README.md). Die Anleitung gibt es auf Deutsch in der App (Menü → Anleitung) und hier: **[Anleitung auf Deutsch](app/static/guides/de-DE.md)**. Die Bildschirmfotos zeigen die App auf Englisch.

Eine Weboberfläche für [YuE2](https://github.com/multimodal-art-projection/YuE), das offene
Musikmodell. Schreibe einen Song aus einem Prompt oder cover deine eigene Aufnahme. Trainiere eine lokale LoRA auf
einer Sammlung von Musik. Bearbeite in beiden Fällen die Partitur und zieh danach die Stems aus dem Ergebnis.

- **Song aus einem Prompt:** einen Partiturplan aus Stil und Songtext schreiben, bearbeiten und rendern.
- **Wähle deine Engine:** ComfyUI mit den YuE2-Nodes oder yue2.cpp (GGUF) für kleinere GPUs.
- **Eine Aufnahme covern:** deinen Song transkribieren, Melodie und Akkorde ändern und eine neue Version rendern. Oder einen deiner eigenen Takes covern, mit seiner Partitur und seinem Text.
- **Instrumentals:** die Struktur Abschnitt für Abschnitt aufbauen oder die Partitur einer Aufnahme spielen.
- **Eine Melodie aufnehmen:** singen, summen oder auf einem Instrument spielen und ein paar Takte zu einem ganzen Song erweitern.
- **MIDI-Import für Covers und Instrumentals:** MIDI-Bearbeitung mit Pianoroll und SF2.
- **Pianorolle:** Zeichne eine Melodie oder spiele sie auf einem MIDI-Keyboard oder der Computertastatur ein, bearbeite Melodie, Instrument und Akkorde als Ebenen, und lass YuE2 den Rest des Songs schreiben.
- **Ein Stil aus einer Aufnahme:** **Stil extrahieren** hört Genre, Instrumente, Stimmung und Tempo eines Songs heraus und schreibt den Stil für dich.
- **Style-LoRAs:** veröffentlichte nutzen oder, mit der ComfyUI-Engine, eigene aus einem Ordner voller Songs trainieren.
- **Aufgenommene Stimmen:** eine Stimme aus deinem eigenen Gesang oder dem Sänger eines Korpus trainieren und jeden Take darin singen lassen (Docker und Windows); siehe [Aufgenommene Stimmen](#recorded-voices).
- **Jam:** gib deinen Takes eine neue Wendung, ohne die Musik anzuhalten: Klang, Stimmung, Tempo oder Stimme ändern, kurze Durchgänge erzeugen, die Melodie und Akkorde des Songs behalten, und den behalten, der dir gefällt; siehe [Jam](#jam).
- **Abspielen beim Rendern:** Ein neuer Song wird schon abgespielt, während der Rest noch entsteht, sodass du abbrechen kannst, was dir nicht gefällt, ohne darauf zu warten.
- **Verfeinern:** entferne die Artefakte, die ein neuronaler Render hinterlassen kann (Quietschen, Pfeifen, gläsernes Schimmern, Rauschen), aus jedem Take, und vergleiche Original, verfeinerten Take und das Entfernte, mit einem Spektrogramm und Schleifen, die den Einstellungen folgen, während du sie änderst; siehe [Verfeinern](app/static/guides/de-DE.md#verfeinern-refine).
- **Karaoke (experimentell):** Erstelle Cover-Begleitspuren ohne Hauptgesang oder wandle jeden abgetrennten `instruments`-Stem in einen Karaoke-Take um, filtere sie getrennt in der Bibliothek, richte Liedtexte mit **Mit Audio synchronisieren** (MMS-FA + uroman) über mehr als 1.130 Sprachen direkt an der Gesangswellenform aus, singe mit dem **Karaoke**-Visualizer (einschließlich eines optionalen **Hilfsgesang**-Cues mit Mischpult-Balance-Fader beim Überfahren) und exportiere synchronisierte **Karaoke-MP4-Videos** mit eigenen Hintergründen, Titeln und Countdown-Timern; siehe [Karaoke-Begleitspuren](app/static/guides/de-DE.md#karaoke-begleitspuren-experimentell-karaoke-backing-tracks-experimental).
- **Songtexte:** aus einem Satz entwerfen oder aus einer Aufnahme heraushören.
- **Duette:** einen Mann, eine Frau oder beide für beliebige Zeilen des Textes vorsehen; die Melodie wird dort gesetzt, wo diese Stimme singt.
- **Musikvideos:** mach zu jedem Take ein Video: ein Sänger, dessen Lippen den Wörtern folgen, Szenen, die eine Geschichte erzählen, und Schnitte im Takt der Musik, alles auf deinem eigenen PC (NVIDIA-Karte, ComfyUI-Engine); siehe [Musikvideos](#music-videos).
- **Sprachen:** die App und ihre Anleitung in fünfzehn Sprachen, maschinell übersetzt: Englisch (USA und UK), vereinfachtes und traditionelles Chinesisch, Japanisch, Koreanisch, Deutsch, Niederländisch, Französisch, Italienisch, Russisch, Spanisch (Spanien und Lateinamerika) und Portugiesisch (Brasilien und Portugal).
- **Vintage-Mastering-Rack:** ein skeuomorpher Kanalzug mit **Master**- und **Gesang**-Bus (Live-Lautstärkebalance zwischen Gesang und Begleitung sowie Solo, automatische Wiederverwendung aufbewahrter Hälften aufgenommener Stimmen oder getrennter Stems), einem EQ im Stil des 1073, einem parametrischen Siebenband-Equalizer über einem Live-Spektrum, einem 76-LN-Kompressor, **501 Chorus Echo** (Mehrkopf-Bandecho mit Sound-on-Sound und BPM-Sync, BBD-Stereo-Chorus und 3-Feder-Halltank), einem Stereo-Imager, **480L Mastering-Reverb** und einem 670-Limiter mit Röhrenwärme.
- **3D-Raum:** ein Modul des Mastering-Racks, das einen Take auf Kopfhörern um dich herum platziert, aus dem Mix oder Stem für Stem, und ihn für Kopfhörer oder als 5.1 (FLAC oder AC-3) für Surround-Lautsprecher speichert.
- **Ein MCP-Server (standardmäßig aus):** lass einen KI-Agenten wie Claude Code in deinen eigenen Worten Songs, Covers und Instrumentals machen, sie in deinen aufgenommenen Stimmen singen, Gesangsharmonien hinzufügen, sie auf andere Weise versuchen, auf ihnen jammen, ihnen Bilder geben, sie in Playlists sammeln und die Bibliothek aufräumen. Siehe [Yeufonic von einem KI-Agenten aus nutzen](app/static/guides/de-DE.md#yeufonic-von-einem-ki-agenten-aus-nutzen-mcp-using-yeufonic-from-an-ai-agent-mcp).
- **Stems:** jeden Take in Gesang, Schlagzeug, Bass und mehr aufteilen, oder in Gesang und eine Begleitspur, wahlweise mit dem klassischen Demucs oder optionalem **RoFormer** (BS-RoFormer und Mel-Band RoFormer Karaoke, um Begleitgesang zu erhalten), und einen `instruments`-Stem direkt in einen Karaoke-Take umwandeln.
- **Für eine DAW:** einen Take als ein ZIP mit Audio, Stems, MIDI, Partitur und Akkordtabelle speichern.
- **Eine Bibliothek:** Bereiche, Sterne und die Einstellungen jedes Takes, damit er sich wieder erzeugen lässt.
- **Ein Take-Panel und ein Editor:** das linke Panel zeigt, wie der gewählte Take entstand, und ein großes
  Fenster, in drei Spalten oder als Schritte, ist der Ort, an dem Takes entstehen und sich ändern.
- **Song-Artwork:** Song- und Albumbilder mit lokalen Modellen (Flux.2, Gemma) erzeugen oder, für bessere Qualität, eine eigene externe LLM-API einbinden.
- **Windows ohne Docker:** ein Installationsprogramm, das alles nativ einrichtet, für alle, die
  Docker lieber nicht nutzen.
- **macOS:** ein Disk-Image für Macs mit Apple Silicon, das alles nativ einrichtet und auf der
  GPU des Mac über Metal läuft, mit beiden Engines, LoRA-Training, Style-LoRAs und aufgenommenen Stimmen. Es ist deutlich
  langsamer als eine NVIDIA-Karte: siehe
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Nativ unter Linux:** Yeufonic ohne Docker installieren. Siehe **[Nativ unter Linux](app/static/guides/de-DE.md#native-linux)**.
- **Docker (Linux und Windows WSL2):** Yeufonic in Docker installieren und ausführen. Siehe **[Schnellstart](#quick-start)**.
- **[Installieren, aktualisieren, ändern](#install-update-change):** der eine Schritt für jedes davon, auf jeder Plattform.
- **Mit Yeufonic erzeugte Beispiel-LoRAs und -Songs:**  **[Beispiele](https://yeufonic.com/examples/)**

Alles läuft auf einem Rechner, in zwei Teilen: der App und der Engine. Mit Docker sind es zwei
Container; das Windows-Installationsprogramm führt dieselben beiden nativ aus. Keine Cloud und keine Konten; ein
externes LLM für Songtexte ist optional.

    Browser  ->  App  (dieses Projekt)                http://localhost:8090
                   |
                   v
                 Engine  (ComfyUI + die YuE2-Nodes, oder yue2.cpp)  besitzt die GPU

<a id="install-update-change"></a>
## Installieren, aktualisieren, ändern

| | Installieren | Aktualisieren | Engine, Modellgröße oder Zusätze ändern |
|---|---|---|---|
| **Windows** | `Yeufonic-Setup-<version>.exe` aus der [neuesten Version](https://github.com/yeufonic/yeufonic/releases/latest) ausführen ([mehr](#on-windows-without-docker)) | Das neuere Installationsprogramm ausführen. Die App bietet es an, wenn es eines gibt | Das Installationsprogramm erneut ausführen und anders wählen |
| **Nativ unter Linux** | `yeufonic-<version>-linux-x86_64.run` aus der [neuesten Version](https://github.com/yeufonic/yeufonic/releases/latest) ausführen ([mehr](app/static/guides/de-DE.md#native-linux)) | Die neuere `.run` ausführen | `yeufonic setup` |
| **Mac** | `Yeufonic.app` aus dem Disk-Image in Programme ziehen ([mehr](https://yeufonic.com/macos/)) | Die neuere App darüberziehen | Yeufonic beenden, dann `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` mit dem, was sich ändern soll, etwa `--engine yue2cpp` |
| **Docker** | `git clone`, `sh scripts/fetch-models.sh`, `docker compose up -d --build` ([mehr](#quick-start)) | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` mit dem, was sich ändern soll, etwa `--cpp` oder `--low-vram`, dann `docker compose up -d --build` |

Ein Update behält deine Bibliothek, Einstellungen, LoRAs, Modelle und Entscheidungen und lädt nur herunter, was sich geändert hat.

Wenn dir die App gefällt, gib ihr bitte einen ⭐️, und wenn du mir einen Kaffee ausgeben möchtest, nutze bitte [Buy Me a Coffee](https://buymeacoffee.com/dynamohum).

<a id="what-it-looks-like"></a>
## So sieht es aus

Eine Aufnahme covern: das Editor-Fenster auf seiner Seite Partitur, mit der transkribierten Partitur und ihrer
Akkordtabelle:

[![Eine Aufnahme covern](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

Die Bibliothek in voller Fensterbreite mit großzügigen Karten und links das Take-Panel, das zeigt, wie der gewählte
Take entstand. Die Karten sind breiter und haben Platz für mehr vom Titel und vom Prompt; fahre mit der Maus über Titel, Einstellungen oder
Prompt einer Karte, um alles zu lesen. Mit kompakten Karten fängst du an, und der Pfeil neben dem Panel
klappt es weg:

[![Großzügiges Layout](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

Dasselbe im Design **Hell**, einem von fünf unter Einstellungen → Design:

[![Helles Design](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

Einen Song aus einem Prompt schreiben, in den drei Spalten des Editors:

[![Einen Song schreiben](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

Ein Instrumental schreiben, mit der Struktur Abschnitt für Abschnitt aufgebaut:

[![Instrumental](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

Einen Take mastern:

[![Einen Take mastern](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

Gesangsharmonie auf den Wörtern, die du wählst: eine Terz darüber auf dem größten Teil eines Refrains, eine Terz darunter nur an den Enden seiner
Zeilen:

[![Gesangsharmonie auf gewählten Wörtern](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Playlists und Lieblingssongs ordnen: Lieblings-Takes in eigenen Sammlungen zusammenfassen, Takes mit Stern durchsehen, Spalten durch Klick auf ihre Überschrift sortieren und direkt zum Bereich eines Titels in der Bibliothek springen:

[![Playlists](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

Um zu hören, was es macht, gibt es Beispielsongs unter **[examples](examples/)**, gemacht mit Style-LoRAs,
die in der App trainiert wurden. Sie spielen auf dieser Seite, und die MP3s lassen sich herunterladen.

<a id="what-it-does"></a>
## Was es kann

- **Eine Aufnahme covern.** Einen Song hochladen, einmal transkribieren, Melodie und Akkorde bearbeiten, rendern.
  Oder einen Song aus einem deiner Korpora wählen: seine Analyse hat Partitur und Text schon.
  Oder einen deiner eigenen Takes (Speichern → **Als Aufnahme verwenden**), mit Partitur und Text, ohne zusätzlichen Speicherplatz.
  Eine Videodatei geht auch: ihr Ton wird als Aufnahme behalten.
  Die Transkription wird pro Aufnahme zwischengespeichert, sodass ein erneutes Rendern direkt zur Musik springt.
- **Hören, was die Aufnahme singt.** Ein Cover braucht einen Songtext. **Songtext extrahieren** trennt den Gesang ab,
  hört ihn an und legt die Zeilen unter die Abschnitte der Partitur. Das geschieht auf Wunsch, nicht
  jedes Mal. Der Gesang wird auf der GPU abgetrennt und seine Wörter gehört, wenn die Engine Demucs und Whisper hat, sonst auf der CPU.
  Richte Yeufonic für noch höhere Genauigkeit mit einem externen LLM ein.
- **Song aus einem Prompt.** Einen Partiturplan aus Stil und Songtext schreiben, lesen, reparieren, rendern.
  Ein neuer Plan kostet Sekunden, also ist eine schlechte Melodie billig zu verwerfen.
- **Jam.** Andere Takes eines fertigen Songs ausprobieren, ohne die Musik anzuhalten: Klang, Stimmung, Tempo oder
  Stimme ändern, kurze Durchgänge erzeugen, die Melodie und Akkorde behalten, und den behalten, der dir gefällt. Siehe [Jam](#jam).
- **Gleiche Melodie, neuer Text.** Ändere den Text eines Takes, der dir gefällt, lass **Diese Melodie behalten** angehakt,
  und seine Partitur wird damit als neuer Take mit demselben Seed gesungen. Ein neuer Plan wäre eine neue Melodie.
- **Oder ganz ohne Partitur.** Der Modus *Keine Partitur* singt den Text ohne Plan: YuE2 schreibt Melodie und Akkorde, während
  es singt, wie das ursprüngliche YuE, für einen Song, der sich anders bewegt als ein geplanter.
- **Gesangsharmonie.** YuE2 singt eine Linie. Wähle Harmoniestimmen für die Teile, die du willst (etwa eine Terz darüber in den
  Refrains und eine Sexte darunter), stelle Pegel und Position von links nach rechts jeder Stimme ein, hör dir einen Teil an, bevor
  du ihn behältst, und wähle auf einem fertigen Take genau die Wörter, die jede Stimme singt. *Doppelung* ist die
  Hauptstimme gedoppelt, wie es eine Bandkopie täte, und ein Teil kann die beiden auseinanderspreizen, Hauptstimme
  links und Doppelung rechts; die Hauptstimme selbst lässt sich leiser oder lauter stellen und nach links oder rechts
  rücken. Ein neuer Song oder ein Cover bekommt sie beim
  Rendern; ein fertiger Take bekommt damit einen neuen Take. Gesungen werden sie
  von der eigenen Stimme des Takes oder, bei einem Take in einer aufgenommenen Stimme, von der von YuE2. Oder schreibe die Harmonie Note für Note in
  der Harmonie-Spur der Pianoroll, nur auf den Wörtern, die du willst. Jede Harmoniestimme kann ein eigener Stem sein, für eine
  DAW. Siehe *Gesangsharmonie* in der Anleitung.
- **Wähle, wie abenteuerlich die Akkorde sind.** YuE2 neigt dazu, für einen ganzen Song eine Schleife aus vier Akkorden zu
  schreiben. Der Harmonie-Regler, von Vertraut bis Ausgefallen, schiebt den Planer zu Akkorden, die er nicht
  gerade benutzt hat, ohne die Struktur des Songs zu brechen.
- **Instrumentals.** Ein dritter Modus: Stil und Struktur rein, ein Song ohne Gesang raus. Baue die
  Struktur Abschnitt für Abschnitt auf, gib jedem Abschnitt eine Dauer oder lass YuE2 entscheiden. Wird zusammen mit
  der LoRA ar_lora_inst_v3abc_comfyui.safetensors von Mothersuperior verwendet. Oder wähle eine Aufnahme, und ihre
  Partitur wird gespielt, samt Abschnitten, wobei eine gesungene Melodie von einem Instrument gespielt wird.
- **Songtexte und Stile mit einem LLM entwerfen.** Sag, worum es im Song geht, und wähle eine Struktur für **Songtext schreiben**,
  oder tippe eine kurze Idee ins Feld Stil und drücke **Stil schreiben**, um sie zu einem reichhaltigen, detaillierten musikalischen
  Stil-Prompt auszubauen (Subgenre, Instrumente, Rhythmus, Tempo, Produktion, Stimmung und Gesang). Beide nutzen Gemma 4 lokal oder das
  in den Einstellungen eingerichtete externe LLM.
- **Wähle die Interpretation.** Sechs Arten, dieselbe Partitur zu rendern, von Eng bis Weit, und
  **Variationen** rendert einen Take in den anderen, damit du sie nach Gehör vergleichen kannst.
- **Wähle die Stimme.** Chips setzen weiblich, männlich oder Duett und einen Stimmcharakter. YuE2 hat keinen Gesangs-
  parameter, also schreiben die Chips in den Stiltext, und der Take behält die Wahl.
- **Einen Take feinabstimmen.** Ein Panel **Erweitert** im Editor legt pro Take die Tonart und das Tempo fest, in die
  der Plan verschoben wird, die Diffusionsschritte des Renderns, die Akkordgewohnheiten des Planers sowie Lautheit und
  Ausblendung der fertigen Datei. **Auf Standard zurücksetzen** stellt sie zurück.
- **Eine LoRA aus deinen eigenen Songs trainieren.** Bereite einen Korpus aus einem Ordner voller Songs vor, von einem Künstler,
  aus einem Genre oder von ein paar ähnlichen Künstlern, und trainiere daraus eine Style-LoRA. Am besten wirkt sie in einem
  Song aus einem Prompt, wo die LoRA die Melodie schreibt. Siehe unten „Eine LoRA trainieren“.
- **Einen Take in einer aufgenommenen Stimme singen.** Trainiere eine Stimme aus Aufnahmen von jemandem, der singt — deinen, in den
  eingebauten Rekorder gesungen, oder dem Sänger eines Korpus —, und ein Take, der sie nutzt, wird wie üblich gerendert, dann wird sein Gesang
  abgetrennt und in dieser Stimme über dem Rest neu gesungen. Optional: das läuft in einem eigenen Container (siehe unten
  „Aufgenommene Stimmen“).
- **Jeden Schritt des Trainings einer LoRA hören.** Ein Trainingslauf behält alle 50 Schritte einen Checkpoint.
  **Checkpoints** rendert denselben Song einmal auf jedem davon, mit einem Seed, als Takes, die nach
  ihrem Schritt benannt sind. Jeder hat seinen eigenen Geschmack in Melodie und Struktur und behält dabei den Stil und Klang,
  auf den die LoRA trainiert wurde.
- **Auf eine Style-LoRA stützen.** Lege trainierte Dateien anderer Leute in `models/loras/` und wähle eine
  aus einer Liste, mit getrennten Stärken für Partitur und Klang. Siehe unten „Style-LoRAs“.
- **Die Partitur auf drei Arten lesen.** Vergrößern öffnet einen Editor in voller Größe, mit Suchen und Ersetzen für Akkorde
  daneben, und darunter drei Ansichten: eine Akkordtabelle, echte Notenschrift und den Songtext mit den Akkorden jedes
  Abschnitts. Akkordsymbole stehen in doppelten Anführungszeichen. Korrigiere einen überall mit Suchen und
  Ersetzen oder bearbeite jeden einzelnen Akkord von Hand in der Partitur.
- **Einen Plan anhören und exportieren.** Der Reiter **Notation** des Partiturfensters spielt den Plan so, wie du ihn
  bearbeitet hast, mit hervorgehobener aktueller Note und jeder Linie auf einem Instrument, das der Stil
  nennt — eine Gitarre, ein Klavier, Streicher, ein Synth —, und Schlagzeug, wenn der Stil danach verlangt. **MIDI
  herunterladen** speichert die Partitur für eine DAW, eine Spur für jeden Part: die Gesangs- und Instrumentallinien, die
  Akkorde mit ihrem Bass und Schlagzeug, wenn der Stil danach verlangt, jeweils mit ihrem General-MIDI-Instrument.
- **Eine eigene Melodie aufnehmen.** Singe oder summe in ein Mikrofon (mit optionalem Autotune) oder spiele eine
  Melodie auf einem Instrument wie einer Gitarre in ein Audio-Interface, mit Metronom, Einzähler und
  Kopfhörer-Monitoring (für die geringste Verzögerung nutze stattdessen das latenzfreie Monitoring deines
  Audio-Interfaces). **Zum ganzen Song erweitern** lässt YuE2 einen ganzen Song um diese paar Takte schreiben,
  deine Melodie in jedem Refrain, gesungen von der Stimme, die du wählst, mit Text, den du schreibst oder entwerfen lässt.
- **MIDI-Import und Vorhören.** Ziehe eine Standard-MIDI-Datei (`.mid`, `.midi`) in den Modus Cover,
  um unterschiedliche, oft ausgefallene Takes ursprünglicher Melodien zu erzeugen. Die App zerlegt die Spuren in
  Gesangsmelodie, Begleitung und Akkorde, liest eingebettete Songtexte aus und bietet hochwertiges Vorhören
  über FluidSynth und mitgelieferte General-MIDI-SoundFonts (`.sf2`).
- **Stems.** Gesang, Schlagzeug, Bass, Sonstiges und optional Gitarre und Klavier extrahieren, auf der GPU in der
  Warteschlange der Engine, wenn sie Demucs hat, sonst auf der CPU. Oder nur in Gesang und
  Instrumente aufteilen, für eine Begleitspur.
  Einzeln oder als ZIP herunterladen.
- **Bereiche.** Takes nach Projekt getrennt halten: ein Bereich pro Song, pro Album oder für Skizzen. Bereiche anlegen,
  umbenennen und löschen und einen Take von einem in einen anderen verschieben.
- **Sampling-Werte als Zahl.** Planvielfalt und die Interpretation stellen das Sampling des Modells für dich ein; Erweitert+ →
  Sampling lässt Temperature, top_p, top_k und repetition_penalty für jede Stufe von Hand setzen, einen Wert nach dem anderen.
- **Notizen zu Takes.** Halte ein paar eigene Worte zu jedem Take fest: wofür er ist, welcher Teil bleibt, was raus soll. Die
  Suche findet Takes über ihre Notizen, und die Rezeptdatei eines Takes trägt seine Notiz.
- **Das Rezept eines Takes als Datei.** Speichere Text, Partitur, Seeds und Einstellungen eines Takes als kleine Datei, allein oder neben
  dem Audio und, bei einem Cover, seiner Aufnahme, und importiere sie als denselben Take auf jeder der beiden Engines: um ein Rezept aufzuheben oder
  es mit anderen Yeufonic-Nutzern zu teilen. Ein mit seiner Aufnahme gespeichertes Cover kommt vollständig an, mit dieser Aufnahme verknüpft,
  und die Gesangsharmonie eines Takes kommt mit.
- **Einen Take als Video speichern.** Ein Take mit Bild lässt sich als MP4 speichern, das das Bild für die Länge
  des Songs zeigt und das Messenger wie WhatsApp als Video senden und abspielen statt als Datei.
- **Einen Take für eine DAW speichern.** Ein ZIP mit dem Take als 24-Bit-WAV, seinen Stems, der Partitur als MIDI und ABC, einer
  Akkordtabelle mit Tempo und Tonart und dem Rezept, um in einer DAW weiterzumachen.
- **Beat-getrackte Klick-Spur (C).** Schalte **C** neben dem Player um (oder drücke **C**), um einen Live-Woodblock-Klick zu hören,
  der dem tatsächlichen Timing des Takes folgt (betonte Einsen), oder hake **Klick-Spur beifügen** unter **Speichern** an, um deinem
  Download eine ab 0:00 ausgerichtete MP3 beizulegen (zusammen mit FLAC, WAV, MP3 oder Video gezippt, direkt in das ZIP von **Für eine DAW**
  gepackt oder allein gespeichert, wenn kein Format gewählt ist). Läuft
  auf der CPU mit Beat This! (MIT), löst Tempo-Mehrdeutigkeiten (2× / ½×) anhand des `Q:`-Headers der Partitur auf, sofern vorhanden,
  und speichert erkannte Beats neben dem Audio zwischen. Stelle ihren Pegel (20 %–200 %) unter **Einstellungen → Audio, Takes & Stems** ein.
- **Mehr versuchen und Vergleichen.** Einen Take noch einmal mit einer Reihe neuer Seeds rendern oder mit anderen Planer-Stärken
  der LoRA, dann die angehakten vom selben Punkt im Song gegeneinander abspielen, mit
  angeglichener Lautheit und optionalem Blindhören.
- **Takes in dem Take, aus dem sie kamen.** Die Takes, die Variationen, Mehr versuchen und Checkpoints
  machen, werden in dem Take aufbewahrt, aus dem sie entstanden, sodass ein Bereich Songs auflistet statt jedes
  Renderns von jedem. Eine Schaltfläche, die auf der Karte erscheint, sobald der Take welche enthält, öffnet sie in einem
  Panel darunter, wo jeder ein Take wie jeder andere ist und herausgenommen werden kann, um für sich zu stehen.
- **Ein Bild für jeden Take.** Jeder neue Take bekommt ein Bild des Songs, hinter der Karte des Takes gezeigt,
  oben im Take-Panel und hinter dem Editor (auf diesem PC gezeichnet, wartet es, bis der Song fertig ist, hält ihn also nie
  auf): eine Beschreibung entsteht aus Titel, Stil und den ersten Worten, ohne LLM, dann
  zeichnet FLUX.2 klein, FLUX 3 klein oder FIBO 2.0 sie auf diesem PC in wenigen Sekunden (Installationsoptionen oder Hilfsbefehle; FLUX.2 klein 9B und
  ComfyUI FLUX 3 klein lassen sich mit Schritt-für-Schritt-Anleitungen in der Anleitung von Hand hinzufügen), oder das Bildmodell des externen LLM tut es, und sein Hintergrund wird entfernt. Die Schaltfläche **Bild** des Editors macht ein neues oder kehrt
  zum schlichten Hintergrund zurück. Ohne eine der beiden Arten zu zeichnen gibt es keine Bilder.
- **Das Artwork-Studio (A).** Gestalte das Bild eines Takes: ein geführter Prompt (der Standardstil oder dein eigener, Titel,
  Stil und Worte als Vorlage, ein vom Modell geschriebener Titel, Abnutzung der Hülle) oder dein eigener Prompt, so gesendet, wie er ist; Text
  über dem Bild (ein Titel, eine Künstlerzeile und mehr), mit Schriften, Farben, einem Hüllenrand und Platzieren per Ziehen,
  auch nach dem Speichern bearbeitbar und auf den anderen Takes eines Bereichs verwendbar; der Prompt-Schreiber, der Bildgenerator und
  der Seed für dieses Bild; Hochladen oder Herunterladen des Covers, mit oder ohne Text. Frühere Bilder bleiben unter
  **Frühere Cover**, bis zu zwölf, zum Ansehen und Zurückholen, samt Text. Ein aus dem Take gespeichertes FLAC oder MP3
  trägt das Cover und den Künstler.
- **Eine Bibliothek.** Jeder Take behält Partitur, Stil, Songtext, Seed und Einstellungen, sodass er sich
  reproduzieren, überarbeiten, mit Stern versehen oder löschen lässt. Suche nach Titel, Stil, Songtext oder LoRA, in einem Bereich oder
  in allen. Hake mehrere Karten an, und eine Schaltfläche entfernt sie alle. Einzelne Tasten wirken auf den gewählten Take:
  Mastering, Bearbeiten, Details, Normalisieren, Variationen, Mehr versuchen, Stern und Löschen.
- **Ein Player, der in jeder Ansicht bleibt.** Eine echte Wellenform, auf die du zum Springen klickst, voriger und nächster durch
  die Bibliothek (oder die Durchgänge im Roll-Verlauf in Jam), Sprünge um zehn Sekunden, Wiederholen, A–B-Schleife, Geschwindigkeit und Lautstärke und eine Ausblendung für einen Take, der abrupt endet (beim Abspielen zu hören, in eine gespeicherte Datei geschrieben), mit Tastenkürzeln. Der Player unten bleibt sichtbar und ununterbrochen, wenn du Jam oder den Editor öffnest oder schließt, und ein Klick auf den spielenden Titel unten links (der pulsiert, während Audio läuft) springt immer direkt zum gerade spielenden Take — oder öffnet seine Jam-Seite wieder, wenn ein Jam-Durchgang spielt. Die Schaltflächen **C**, **J** und **A** daneben schalten die beat-getrackte Klick-Spur um oder öffnen den gewählten Take in Jam oder im Artwork-Studio und leuchten, wenn sie aktiv ist oder der Take Jam-Durchgänge oder ein Bild hat.
- **Playlists und Lieblingssongs.** Takes in eigenen Playlists gruppieren und deine Songs mit Stern in einer
  eigenen Ansicht durchsehen. Nach Titel, Dauer oder Datum des Hinzufügens sortieren, auf einen Songtitel klicken, um direkt zu seinem
  Bereich in der Bibliothek zu springen, und Titel direkt mit Steuerelementen über dem Bild abspielen.
- **Audio-Visualizer und Songtextanzeige.** Ein ausklappbarer Visualizer zeigt Frequenzbalken in Echtzeit,
  ein Wellenform-Oszilloskop oder kreisförmige Frequenzanzeigen neben einer scrollbaren Songtextansicht,
  mit einstellbaren Farbthemen — oder das Yeufonic-Zeichen selbst, das mit der Musik atmet. **Keins**
  zeigt nur das Bild des Takes, still, für einen Computer, dem die bewegten Szenen zu viel sind.
- **Benachrichtigt, wenn eine neuere Version da ist.** Alle vier Stunden fragt die App ihre eigene Website, ob es eine neuere Version
  gibt — eine Anfrage, sonst verlässt nichts den Computer. Gibt es eine, bieten eine dezente Pille neben der
  Version und **Nach Updates suchen** im Menü das Installationsprogramm (Windows) oder die zwei Befehle an,
  die eine Docker-Kopie aktualisieren. Beides lässt sich in den Einstellungen abschalten.

<a id="jam"></a>
## Jam

Jam ist dafür da, andere Takes eines Songs auszuprobieren, den du schon hast, ohne die Musik anzuhalten. Öffne es von einem Take aus (**Jam** im
Take-Panel oder **J**), und dieser Take ist der **Seed**. Jam teilt sich den Player unten — Jam zu öffnen oder zu schließen unterbricht die Wiedergabe nie, und ein Klick auf den pulsierenden Titel eines spielenden Durchgangs unten links bringt dich von überall in der App direkt zurück zu seiner Jam-Seite. Ändere den Klang (Genres, Instrumente, Produktion und Rhythmus,
jeweils mit eigener Stärke, oder einen gespeicherten Stil oder eine LoRA), die Stimmung auf einem Feld von Dunkel bis Hell und Ruhig bis Energiegeladen, das
Tempo, die Stimme (mit einer Schaltfläche **Songtext** in der Zeile Gesang für Wortänderungen pro Durchgang oder **Songtext schreiben** für neuen Text), und drücke **Roll** oder den Würfel daneben für einen neuen Seed mit allen Einstellungen. Ein kurzer Durchgang behält Melodie und Akkorde des Songs und spielt sie mit dem neuen
Klang, wobei er umschaltet, während der letzte in der Schleife läuft. **Plan & Roll** schreibt stattdessen ein neues Arrangement, für eine Änderung, die größer ist als
der Klang. **Sync** im **Roll-Verlauf** (standardmäßig an, sobald es zwei Spuren gibt) schaltet sofort zwischen dem Seed und jedem Durchgang an genau derselben Stelle der Wiedergabe um (mit der Schaltfläche **Abspielen** jeder Karte, den Schaltflächen **Zurück / Weiter** des Players, **Umschalt+Links / Umschalt+Rechts** oder **0** für den Seed, **1–9** für **Durchgang #1–#9** und **Umschalt+0–9** für **Durchgang #10–#19** — und kombiniere es mit der **A–B**-Schleife des Players, um einen einzelnen Abschnitt zu vergleichen). Klicke auf einen Durchgang, um den nächsten darauf aufzubauen, öffne einen im Editor, um ihn zu einem eigenen Take auszuarbeiten, und rendere den, der dir gefällt, als ganzen Song in deinem Bereich:

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

Die [Anleitung](app/static/guides/de-DE.md#jam-jam) hat die Einzelheiten.

<a id="music-videos"></a>
## Musikvideos

Mach aus einem Take ein Musikvideo. Sag, wer singt, wähle einen Look, und die App schreibt eine Geschichte zum Song,
zeichnet ihre Szenen und filmt sie Shot für Shot, wobei die Lippen des Sängers den Wörtern folgen. Du kannst die
Geschichte lesen, jede Szene ansehen, bevor etwas gefilmt wird, und jeden einzelnen Shot neu machen, ohne den Rest zu
wiederholen. Beispiele gibt es auf **[yeufonic.com/videos](https://yeufonic.com/videos/)** und auf [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M).

Nötig sind die ComfyUI-Engine und eine NVIDIA-Grafikkarte, unter Windows, Linux oder Docker, und etwa 60 GB freier
Speicherplatz. Getestet wurde es auf einer RTX 4070 Ti SUPER mit 16 GB Grafikspeicher in einem PC mit 64 GB RAM. Das
Videomodell ist größer als der Speicher dieser Karte, deshalb hält ComfyUI einen Teil davon im RAM des PCs. Kleinere
Karten schaffen es auch, aber deutlich langsamer: Ein Nutzer hat Videos zu ganzen Songs auf einer RTX 4060 mit 8 GB in
einem PC mit 32 GB RAM gemacht. Als grober Anhaltspunkt: Ein Video zu einem 3-Minuten-Song dauert auf der 16-GB-Karte
etwa 30 bis 40 Minuten, die 8-GB-Karte brauchte etwa 30 Minuten pro Songminute.

Das Videomodell, LTX-2.5 von Lightricks, ist ein optionaler Download von 40 GB, den der Installer hinzufügt: Hake
unter Windows **Music videos (LTX-2.5)** an, wähle es unter Linux in `yeufonic setup` oder führe mit Docker
`sh scripts/fetch-models.sh --videos` aus. Die Anleitung führt Schritt für Schritt dadurch und durch ein erstes
Video: [Musikvideos](app/static/guides/de-DE.md#musikvideos-music-videos).

<a id="style-loras"></a>
## Style-LoRAs

Eine LoRA ist eine kleine Datei, die YuE2 zu einem Klang hin lenkt: einem Genre, einer Tradition, einem Produktionsstil.
Lege eine in `models/loras/` und drücke **Neu einlesen**, oder nutze **Installieren**, und sie erscheint in der Liste **Style-LoRA**
in den Klangeinstellungen des Editors, in allen drei Modi. **Herunterladen** gibt eine an jemand
anderen weiter. Hier ist sie im Editor, gewählt, mit ihren Stärken und ihrem Triggerwort im Stil:

[![Style-LoRA](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

Meist sind das Dateien, die andere Leute veröffentlicht haben, etwa auf Hugging Face, und
die Aufgabe der App ist es, sie nutzbar zu machen, ohne zu wissen, wie sie aufgebaut sind:

- **Zwei Stärken, weil eine LoRA zwei Hälften hat.** *Planer* formt, was gespielt wird: den Partitur-
  plan — Form, Harmonie, Phrasierung — und dann die Musik, die ein Rendern daraus schreibt. *Klang* formt das Audio. Bei einer Datei, die
  nur eine Hälfte enthält, ist die andere Stärke ausgegraut, und eine Datei, die diese Engine nicht laden kann, wird
  in der Liste als solche benannt, statt still in einem Rendern zu scheitern.
- **Das Triggerwort wird für dich erledigt.** Die meisten dieser Dateien bewirken sehr wenig, wenn der Stiltext
  nicht mit dem Wort beginnt, auf das sie trainiert wurden. Eine LoRA zu wählen setzt ihren Trigger an den Anfang des
  Stils, ein Wechsel tauscht ihn aus, und Keine nimmt ihn weg.
- **Jede sagt, was sie ist.** Die Liste ist nach Herausgeber gruppiert, und jeder Eintrag trägt die eigene
  Beschreibung seines Autors und die empfohlenen Stärken, in der Option und in einem Tooltip. Eine eigene LoRA
  bekommt dasselbe durch eine `.txt` daneben: in der ersten Zeile der Name, eine Zeile `Trigger:`, dann die
  Beschreibung.

Die [Anleitung](app/static/guides/de-DE.md#stil-loras-style-loras) hat die Einzelheiten, darunter Links zu LoRAs Dritter,
die du in Yeufonic importieren kannst.

<a id="recorded-voices"></a>
## Aufgenommene Stimmen

Eine aufgenommene Stimme ist die Stimme eines Sängers, trainiert aus Aufnahmen, in denen er singt: deinen oder denen des Sängers eines Korpus. Öffne
**Stimmen** im Menü, um eine zu machen, und wähle sie dann im Feld **Aufgenommene Stimme** des Editors, in allen drei Modi. Ein
Take, der sie nutzt, wird wie üblich gerendert; dann wird sein Gesang von der Begleitung getrennt, in der Stimme neu gesungen und
wieder eingemischt. Hier ist eine Stimme aus den eigenen Aufnahmen von jemandem, trainiert, mit ihren Einstellungen und dem, woraus sie gelernt hat:

[![Aufgenommene Stimmen](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

Das ist optional. Mit Docker läuft es in einem eigenen Container neben der Engine:

```sh
sh scripts/fetch-models.sh --voice      # etwa 1,1 GB nach models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **Deine eigene Stimme oder der Sänger eines Korpus.** **Neue Stimme** macht entweder eine Stimme aus Aufnahmen oder eine, die auf den
  Songs eines Korpus trainiert wird. Eine Stimme aus Aufnahmen sammelt sie auf ihrer Seite: **Aufnehmen…** öffnet den eingebauten Rekorder und fügt
  jeden Take hinzu, während er gesungen wird, nie mit Autotune; **Hochladen…** nimmt Audiodateien; **Aus der Bibliothek…** fügt Aufnahmen hinzu,
  die du schon hast, etwa einen Gesang, den du für ein Cover aufgenommen hast, ohne sie zu kopieren. Etwa zehn Minuten Gesang
  über deinen Umfang hinweg sind reichlich, und die Seite zählt mit.
- **Abgetrennt wird nur, was abgetrennt werden muss.** Jede Aufnahme sagt, ob sie eine Stimme allein oder ein Song mit
  Begleitung ist. Eine Stimme allein, etwa eine in den Rekorder gesungene, wird so verwendet, wie sie ist, was schneller geht und eine
  sauberere Stimme gibt; ein Song wird zuerst mit BS-Roformer getrennt.
- **Einstellungen, die zur Stimme gehören, und zum Take.** **Oktave** verschiebt die Stimme nach oben oder unten für einen Sänger, dessen
  Umfang weit von dem des Takes entfernt ist, **Gesangspegel** und **Instrumentenpegel** stellen die Balance des Remix ein, und
  **Ähnlichkeit**, wie nah sie an den eigenen Lauten des Sängers bleibt (höher klingt mehr nach ihm und kann bearbeiteter
  klingen; bei 100 % können Wörter, die der Sänger nie singend zu hören war, verwaschen herauskommen, und eine Zeile darunter sagt das).
  **Ausklang-Gate** blendet leise Hallfahnen und Übersprechen an Phrasenenden sanft aus, **Erkennung** legt fest, wie sicher sich der Tonhöhen-
  tracker sein muss, bevor er einen Frame als Note mit Tonhöhe singt, und **Tonhöhen-Untergrenze** markiert Frequenzen unter dem
  tiefsten Ton des Sängers als stimmlos — **Ausklang-Gate** (*Fest* / *Eng*) und **Erkennung** (*Streng* / *Sehr streng*) zu erhöhen entfernt
  tiefe, stöhnende Artefakte am Ende gesungener Zeilen. Sie sind die Standardwerte der Stimme auf ihrer Seite; Editor und
  **Jam** zeigen alle dreizehn Einstellungen unter der gewählten Stimme, um sie für einen Take zu ändern, und eine Take-Datei trägt sie.
- **Hör sie, bevor der Take entsteht.** **Formant** macht die Stimme größer und tiefer oder kleiner und heller, bei gleicher
  Tonhöhe, und **Mischung** mischt sie mit dem gerenderten Gesang, aus dem sie entstand. Im Editor öffnet **Einstellungen** neben der
  gewählten Stimme all das, und **Anhören** spielt die Stimme, wie sie eine kurze Schleife singt, die eines Mannes oder einer Frau, gemacht
  mit Yeufonic, immer wieder, während sich die Einstellungen ändern. **Als neue Stimme speichern…** behält, was du hörst, als eigene
  Stimme, die sich das Modell teilt. Docker-Installationen bauen den Stimmdienst dafür neu (`docker compose up -d --build`).
  Eigene Schleifen kommen zu den beiden dazu: eine kurze Aufnahme einer Stimme, die allein und trocken singt, 15 bis 30 Sekunden, in den
  Ordner `voice-loops` der Bibliothek gelegt (hier `data/voice-loops`; in der Windows-Installation in ihrem Ordner `data`, sofern
  `data_dir` keinen anderen nennt), wird mit ihrem Dateinamen aufgeführt (FLAC, WAV, MP3, M4A, OGG oder Opus).
- **Das Training wartet auf der GPU, bis es an der Reihe ist**, wie das einer LoRA, und zeigt seinen Fortschritt in der Job-Pille. Einstellungen →
  *Stimmtraining* legt fest, aus wie viel Gesang eine Stimme lernt, in wie vielen Durchgängen und mit welcher Trainer-Architektur (**RefineGAN**
  standardmäßig, mit Rückfrage vor dem Herunterladen der Gewichte, falls bei der Installation übersprungen, oder **HiFi-GAN**); die Batchgröße richtet sich nach dem
  Speicher der GPU. **Stimme herunterladen** speichert eine trainierte Stimme, um sie jemandem zu geben, und **Stimme importieren…** fügt eine hinzu, oder ein RVC-/Applio-
  Modell von anderswo (sein ZIP oder seine `.pth` und `.index` zusammen gewählt). Eine ohne ihren Index importierte Stimme
  kann ihn später mit **Index hinzufügen…** bekommen, da Ähnlichkeit darauf zurückgreift.
- **Fertige Stimmen.** Beispielhafte KI-Stimmen, RVC-Modelle anderer Leute, gibt es auf Websites wie
  [voice-models.com](https://voice-models.com/). **Stimme importieren…** nimmt das ZIP so, wie es heruntergeladen wird.

Das Ergebnis ist ein umgewandelter Gesang über einer abgetrennten Begleitung, klingt also nicht so nahtlos wie ein Gesang, den YuE2
selbst gesungen hat; saubere, trockene Aufnahmen geben die sauberste Stimme. In der Windows-Installation ist es eine Komponente des Installationsprogramms,
**Aufgenommene Stimmen**, statt eines Containers, und auf einem Mac eine Option des Setups (`setup.sh --voices`), wo eine
Stimme auf der GPU des Mac trainiert und singt.

<a id="training-a-lora"></a>
## Eine LoRA trainieren

Öffne **Korpora** im Menü. Die App bereitet einen **Korpus** vor: einen Ordner voller Songs. Typischerweise wäre das
ein Künstler oder ein Genre, das du zum Training deiner LoRA verwenden willst. Bei jedem Titel wird der Gesang
abgetrennt, Tonart, Tempo und Abschnitte werden gefunden und der Songtext wird entworfen. Dann exportierst du ihn als
Trainingsset und trainierst daraus eine Style-LoRA. **Alles ausführen** macht die drei nacheinander, für
einen großen Korpus, auf den du lieber nicht warten willst. Das Training belegt die GPU, bis es fertig ist, und die
LoRA erscheint in der Liste Style-LoRA, mit einem Stil-Chip für jeden Song, aus dem sie gelernt hat. Das Training
speichert außerdem alle 50 Schritte einen Checkpoint, in der Liste unter seiner LoRA eingeklappt, und das Formular **Bearbeiten**
eines Korpus listet sie Lauf für Lauf mit ihren Größen auf, um die zu löschen, die du nicht brauchst. Jeder gibt seine eigene
Lesart des Stils. Mit gewählter LoRA macht **Checkpoints** neben **LoRA löschen** das, was das
Panel machen würde, einmal auf jedem davon, mit einem Seed, damit du sie nach Gehör vergleichen kannst. Um
Platz zu sparen, kann **Trainings-Checkpoints** in den Einstellungen sie löschen, wenn das Training endet. Um eine LoRA zu teilen, drücke **Herunterladen** unter der Auswahl: das ZIP trägt
ihre Chips, und die andere Person fügt sie mit **Installieren** hinzu.

Deine Korpora, ein Korpus pro Künstler oder Genre:

[![Korpora](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

Ein Korpus, analysiert, exportiert und trainiert, mit Tonart und Tempo jedes Songs:

[![Ein Korpus](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

Am meisten bewirkt sie in einem Song aus einem Prompt, wo die LoRA die Melodie schreibt. Meist funktioniert sie am besten mit Planer und Klang bis
etwa 0,70, aber experimentiere, um den besten Punkt zu finden, und speichere sie als Standard für die LoRA. In einem Cover bestimmt deine Aufnahme die Melodie, also
kannst du Klang näher an 0,50 halten. Die [Anleitung](app/static/guides/de-DE.md#korpora-und-eine-lora-trainieren-corpora-and-training-a-lora) führt
durch alles.

Jeder analysierte Song in deinen Korpora ist bereit zum Covern: wähle ihn aus der Liste der Aufnahmen, wähle eine
LoRA und rendere, ohne auf Transkription oder Songtext-Extraktion zu warten. Der Stil wird mit
dem gefüllt, mit dem der Song gelernt wurde. Siehe
[Einen Song aus einem Korpus covern](app/static/guides/de-DE.md#einen-song-aus-einem-korpus-covern-covering-a-song-from-a-corpus).

Das Training mit dem empfohlenen Modell in voller Qualität (BF16) braucht etwa 12,5 GB GPU-Speicher, das meiste
davon, während es die Songs vorbereitet (das speichersparende INT8-Modell trainiert mit etwa 6 GB), und das Fenster Trainieren
warnt, wenn weniger frei ist.

Wie viele Schritte ein Lauf trainiert und wie viel er lernen kann, lässt sich ändern: siehe
[Umgebungsvariablen](#training).

Es ist standardmäßig an. `TRAINING_ENABLED: "0"` in der App nimmt es heraus, und `WITH_TRAINER=0` lässt
den Trainer aus dem Engine-Image weg.

<a id="on-windows-without-docker"></a>
## Unter Windows, ohne Docker

Ein kleines Installationsprogramm richtet Yeufonic nativ unter Windows ein.
Es braucht kein Docker, kein WSL und keine Administratorrechte. Ein neueres Installationsprogramm aktualisiert eine bestehende
Installation automatisch, und es erneut auszuführen ist auch der Weg, die Modellgröße zu ändern (unten).

**Du brauchst:**

- Windows 10 22H2 oder Windows 11, 64 Bit.
- Eine NVIDIA-Grafikkarte, RTX 30 oder neuer, mit aktuellem Treiber. 12 GB Grafikspeicher werden
  empfohlen, und 8 GB reichen, um Songs zu machen. Mit 6 GB oder weniger wähle ein kleineres Modell: den Low-VRAM-Modus von ComfyUI
  oder die Größe Kompakt oder Low-VRAM von yue2.cpp, die auf einer 4-GB-Karte läuft (siehe
  [Eine Modellgröße wählen](#choosing-a-model-size)). Eine LoRA zu trainieren kann
  mehr VRAM brauchen: etwa 12,5 GB frei, während es die Songs vorbereitet, also sind 16 GB das praktische Minimum
  mit dem empfohlenen BF16-Modell. Eine 8-GB-Karte lässt sich zum Training nutzen, wenn bei der Installation das INT8-Modell
  gewählt wird. AMD- und Intel-Grafik werden nicht unterstützt.
- 16 GB Arbeitsspeicher und etwa 30 GB freier Speicherplatz, mehr mit wachsender Bibliothek.
- Eine Internetverbindung für etwa 27 GB Downloads (23 GB mit dem kleineren speichersparenden Modell, siehe
  [Eine Modellgröße wählen](#choosing-a-model-size)), das meiste davon die Modelle. Die Partitur-Vorschau
  lädt ihre eigenen Notensamples, während sie gespielt werden, etwa 7 MB pro Instrument.

Das Installationsprogramm prüft all das, bevor es etwas herunterlädt.

**Installieren:**

| | |
|---|---|
| [![Willkommen: die Grafikkarte und die Bedingungen](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Einrichtung: die Engine, die Modellgröße und die Zusätze](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Installation: Fortschritt und das Protokoll des Setups](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![Fertig](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **Lade** `Yeufonic-Setup-<version>.exe` aus der
   [neuesten Version](https://github.com/yeufonic/yeufonic/releases/latest) herunter.
2. **Starte es.** Das Installationsprogramm ist noch nicht signiert, daher sagt Windows vielleicht *Der Computer wurde durch Windows geschützt*.
   Wähle *Weitere Informationen*, dann *Trotzdem ausführen*.
3. **Wähle deine Optionen.** Das Installationsprogramm öffnet auf **Welcome**, das deine Grafikkarte nennt und eine
   Engine und Modellgröße dafür empfiehlt. Dann:
   - Akzeptiere die Bedingungen und drücke **Next** für **Setup**.
   - Wähle die **Engine**: *ComfyUI* (der Standard) kann alles, LoRA-Training eingeschlossen; *yue2.cpp*
     ist kleiner, für Grafikkarten mit weniger Speicher, und trainiert keine LoRAs (seine Korpora listen die installierten
     LoRAs auf, zum Importieren, Durchsehen und Löschen).
     [Eine Engine wählen](#choosing-an-engine) sagt, wie man sich entscheidet. Um später zu wechseln, führe das Installationsprogramm
     erneut aus und wähle die andere: deine Bibliothek, Einstellungen und LoRAs bleiben erhalten.
   - Wähle die **YuE2-Modellgröße**: *Full quality* (der Standard und unsere Empfehlung) oder *Low
     memory*, ein kleineres Modell für Grafikkarten mit wenig Grafikspeicher. Um es dir später anders zu überlegen,
     führe das Installationsprogramm erneut aus und wähle auf dieser Seite das andere; es lädt das neue herunter und behält das
     alte, sodass ein Zurückwechseln nichts herunterlädt. ComfyUI hat außerdem den *Low-VRAM mode* für Karten mit 6 bis 8 GB.
     Mit yue2.cpp ist dieselbe Wahl die der eigenen Größen von yue2.cpp: *Standard* (Q8), anfangs angehakt,
     *Full quality* (BF16, 7,2 GB, etwa doppelt so viel Grafikspeicher) und zwei für kleinere Karten, *Compact* (Q6)
     und *Low-VRAM* (Q5), die kürzere Songs fassen. [Eine Modellgröße wählen](#choosing-a-model-size) sagt, wie man sich entscheidet.
   - Wähle, ob **Lyric drafts (Gemma 4)** dabei sein soll. Lass es weg, wenn du ein
     externes LLM einrichten wirst; das spart einen Download von 8 GB (6 GB mit yue2.cpp).
   - Wähle, ob **FLUX.2 [klein]** dabei sein soll, anfangs nicht angehakt. Es zeichnet ein
     Bild jedes Takes auf diesem PC, etwa 8 GB zum Herunterladen. Lass es weg, wenn dein externes LLM
     sie zeichnen kann (Gemini kann es) oder wenn du keine Bilder willst.
   - Wähle, ob **FIBO 2.0 (take pictures)** dabei sein soll, anfangs nicht angehakt: fotografische
     Take-Bilder mit seinem Turbo-Zusatz (nur ComfyUI, 16-GB-Karte empfohlen, CC BY-NC 4.0,
     nur nicht kommerzielle Nutzung, etwa 15,6 GB zum Herunterladen).
   - Wähle, ob **Style LoRAs** dabei sein sollen, anfangs nicht angehakt: 41 Style-LoRAs ihrer
     Autoren (Chanson, Canzone, bulgarische Stimmen, Qawwali, Militant Reggae, J-Pop, Dream Pop, Old-School-
     Hip-Hop, arabische Instrumentalmusik, arabischer Maqam-Rock und 16 Konzeptregler), jede mit ihrem Triggerwort und empfohlenen Stärken, 4,2 GB zum
     Herunterladen. Sie stehen unter CC BY-NC 4.0; [ihr Repository](https://huggingface.co/pshields/yue2-style-loras)
     nennt jeden Autor.
   - Wähle, ob **Music videos (LTX-2.5)** dabei sein soll, anfangs nicht angehakt: das Modell, das
     [Musikvideos](#music-videos) dreht (nur ComfyUI, LTX-2.x Community License, etwa 40 GB zum
     Herunterladen). Hakst du es an, werden auch Gemma und FLUX.2 klein angehakt, die die Geschichte
     schreiben und die Szenen zeichnen.
   - Wähle, ob **Recorded voices** dabei sein soll, anfangs angehakt: die Stimme eines Sängers aus
     Aufnahmen trainieren, deinen eigenen oder den Songs eines Korpus, und einen Take darin singen lassen (siehe [Aufgenommene Stimmen](#recorded-voices)).
     Etwa 4 GB zum Herunterladen; hake es ab, wenn du es nicht nutzen wirst.
   - Behalte oder ändere den Ordner. Der Standard ist `%LOCALAPPDATA%\Programs\Yeufonic`. Jeder Teil sagt, ob er
     schon installiert ist, und der Fuß der Seite, was heruntergeladen wird.
4. **Warte auf das Setup.** **Install Now** führt das Setup im Fenster des Installationsprogramms aus, mit seinem Fortschritt und,
   unter **Show install log**, allem, was es tut: es prüft den PC, lädt dann jeden Teil von seinem eigenen
   Herausgeber herunter und prüft ihn gegen seine veröffentlichte Prüfsumme. Bricht ein Download ab, führe das Installationsprogramm erneut aus:
   es macht dort weiter, wo es aufgehört hat. **Cancel** stoppt alles.
5. **Starte Yeufonic** von der Seite **Done** (hake *Launch Yeufonic when I click Finish* an), aus dem Startmenü oder vom Desktop. Es öffnet sich innerhalb weniger
   Sekunden in einem eigenen Fenster, während die Engine fertig startet. Sein Symbol sitzt neben der Uhr: klicke darauf, um
   das Fenster zu öffnen, und klicke mit der rechten Maustaste, um es zu beenden. Das Fenster zu schließen lässt Yeufonic dort weiterlaufen, sodass
   ein Rendern oder Training weitergeht. *Yeufonic (with console)* im Startmenü startet es mit einem
   Fenster, das unterwegs berichtet, für den Fall, dass etwas untersucht werden muss.

**Ports und Ordner:** eine `settings.ini` im Installationsordner ändert sie. Lege sie mit einem
Abschnitt `[yue2]` und nur den Zeilen an, die du brauchst, und starte Yeufonic dann erneut:

```ini
[yue2]
app_port = 8090
engine_port = 8188
data_dir = D:\YuE2 library
import_roots = D:\Music
open_browser = yes
window = app
engine_args = --disable-dynamic-vram
unload_when_idle = auto
```

`engine_args` fügt dem Befehl, der die Engine (ComfyUI) startet, Schalter hinzu, für den Fall, dass sie sich auf einem bestimmten PC falsch verhält;
ihr eigenes `--help` listet sie. Lass es weg, solange du es nicht brauchst. `cpp_engine_args` tut dasselbe für yue2.cpp, dessen
Schalter andere sind: eine von ComfyUI gewechselte Installation behält ihre `engine_args` für den Rückweg, und yue2.cpp
sieht sie nicht.

`unload_when_idle` sagt, wann die Engine gebeten wird, den Speicher der Grafikkarte freizugeben. `auto` (der Standard)
gibt ihn nach dem Bild eines Takes frei, damit FLUX.2 klein nicht unter deinen Songs und anderen Programmen geladen bleibt;
`1` gibt ihn außerdem frei, sobald die Arbeit der Engine ausgeht, um den Preis, das Songmodell für den
nächsten Take erneut zu laden; `0` gibt ihn nie frei.

`data_dir` ist der Ort der Bibliothek (standardmäßig `data` im Installationsordner). `import_roots`
sind die Ordner, aus denen ein Korpus gebaut werden darf, durch Kommas getrennt (standardmäßig dein Benutzerordner).
Das Fenster ist der App-Modus deines Standardbrowsers, wenn er einen hat (Chrome, Edge, Brave oder Vivaldi),
und sonst der von Microsoft Edge, das mit Windows kommt. So oder so nutzt es ein eigenes Profil,
sodass nichts von deinem Surfen hineinkommt. `window = browser` öffnet Yeufonic stattdessen als normalen Tab in
deinem Standardbrowser.
Andere Einstellungen sind Umgebungsvariablen: siehe [Umgebungsvariablen](#environment-variables).

**Aktualisieren:** führe das neuere Installationsprogramm aus. Die App sagt dir, wenn es eines gibt: die Pille neben der Version lädt
es für dich herunter. Deine Bibliothek, Einstellungen und Modelle bleiben erhalten, und nur, was sich geändert hat, wird heruntergeladen.

**Engine, Modellgröße oder Zusätze ändern:** führe das Installationsprogramm erneut aus (das, das du hast, oder ein neueres) und wähle
auf seiner Seite Setup anders.

**Deinstallieren:** nutze *Einstellungen → Apps*. Es fragt zwei Dinge:
- **Bibliothek behalten?** Deine Songs, Takes, Korpora und LoRAs. Ja, wenn du nichts anderes sagst.
- **Auch die heruntergeladenen Modelle behalten?** Es zeigt ihre Größe. Nein, wenn du nichts anderes sagst, damit der
  Platz frei wird.

Alles Behaltene bleibt im Installationsordner, und eine erneute Installation findet es dort, sodass behaltene Modelle
nicht noch einmal heruntergeladen werden. Diesen Ordner zu löschen entfernt es.

**Wenn etwas schiefgeht:**
- **Protokolle:** der Ordner `logs` im Installationsordner enthält `install.log`, `engine.log` und
  `app.log` und mit yue2.cpp `gemma.log` und `pictures.log` für seine Zusätze.
- **Reparieren:** *Repair Yeufonic* im Startmenü führt das Setup erneut aus.
- **Docker gleichzeitig:** eine Docker-Kopie von Yeufonic nutzt dieselben Ports und dieselbe GPU,
  also stoppe die eine, bevor du die andere startest.

<a id="requirements"></a>
## Voraussetzungen

- Unter Windows oder Linux wird eine NVIDIA-GPU mit 12 GB VRAM oder mehr empfohlen, mit 16 GB Arbeitsspeicher. Eine 8-GB-Karte
  ist einen Versuch wert: ComfyUI verschiebt, was nicht passt, in den Arbeitsspeicher, also funktioniert es trotzdem, auch wenn
  kleinere Karten meist langsamere Chips sind und Renderings länger dauern. Eine LoRA lokal zu trainieren braucht
  mehr: mit BF16 etwa 12,5 GB freien VRAM, während es die Songs vorbereitet, also sind 16 GB GPU-
  VRAM und 32 GB Arbeitsspeicher das praktische Minimum (die Engine legt die 11,5 GB YuE2-Gewichte
  und Datensatz-Caches im Hauptspeicher ab; unter WSL2 setze `memory=32GB` in `.wslconfig`). Eine 8-GB-Karte
  lässt sich zum Training von LoRAs nutzen, wenn du das INT8-Modell verwendest. Unabhängig davon kannst du immer
  LoRAs nutzen, die anderswo trainiert wurden. Diese Zahlen gelten für ComfyUI: für eine Karte mit weniger Speicher
  ist die Engine yue2.cpp die richtige Wahl (siehe [Eine Engine wählen](#choosing-an-engine)); ihre Größe Low-VRAM
  läuft auf einer 4-GB-Karte, mit kürzeren Songs (siehe [Eine Modellgröße wählen](#choosing-a-model-size)).
- Docker mit dem NVIDIA Container Toolkit, damit Container die GPU sehen.
- Ein NVIDIA-Treiber, der CUDA 13.0 unterstützt: die oberste Zeile von `nvidia-smi` sagt `CUDA Version: 13.0` oder höher.
  Mit einem älteren Treiber setze `TORCH_CUDA=cu128` in `.env`, bevor du die Engine baust. Alles funktioniert damit,
  aber das speichersparende Modell ist deutlich langsamer (siehe [Eine Modellgröße wählen](#choosing-a-model-size)). Das gilt für
  ComfyUI: die fertigen Images von yue2.cpp brauchen CUDA 13.0.
- Etwa 30 GB Speicherplatz mit ComfyUI (weniger mit yue2.cpp), mehr mit wachsender Bibliothek.
- Linux oder Windows mit WSL2 oder Docker Desktop. WSL2 ist das, worauf es gebaut wurde; Windows mit
  Docker Desktop braucht ein paar Einstellungen, unten. Alternativ braucht unter Windows [das Installationsprogramm](#on-windows-without-docker) nichts davon.
- Bildschirmauflösung mindestens 1920x1080, wobei Yeufonic mit höher auflösenden Bildschirmen am besten funktioniert.
- Die macOS-Version wurde auf einem Mac mini mit M4 und 24 GB Arbeitsspeicher getestet und auf einem mit M4 Pro und 48 GB, der etwa doppelt so schnell rendert.

<a id="choosing-a-model-size"></a>
## Eine Modellgröße wählen

YuE2 gibt es für ComfyUI in zwei Größen (yue2.cpp hat eigene, beschrieben in
[docs/ENGINES.md](docs/ENGINES.md)). Eine Installation hat eine davon: **volle Qualität** (BF16, 7,8 GB), die
wir empfehlen, oder **speichersparend** (INT8, 4,0 GB), eine kleinere Kopie für Grafikkarten mit wenig Grafik-
speicher. Das Windows-Installationsprogramm fragt auf seiner Seite Setup danach; mit Docker holt `sh scripts/fetch-models.sh`
die volle Qualität und `sh scripts/fetch-models.sh --int8` die speichersparende; die App nutzt die, die
in `models/checkpoints` liegt, mehr Auswahl gibt es dort nicht. Liegen beide Dateien dort, nutzt sie die volle Qualität,
und `YUE2_CHECKPOINT=int8` in `.env` wählt die andere, sodass eine Docker-Installation beide behalten und wechseln kann (neu starten
mit `docker compose up -d`). Unter Windows führe zum späteren Ändern das Installationsprogramm erneut aus und wähle anders
(die, die du verlässt, bleibt erhalten, sodass ein Zurückwechseln nichts herunterlädt). Die Einstellungsseite schaltet es nicht um, und **Über** sagt, welche in Gebrauch ist.

| | Volle Qualität (BF16) | Speichersparend (INT8) |
|---|---|---|
| Download | 7,8 GB | 4,0 GB |
| Grafikspeicher, den ein Rendern zusätzlich braucht | etwa 8 GB | etwa 5 GB |
| LoRA-Training | ja (empfohlen) | ja (mit dem INT8-Modell) |
| Klang | das Modell wie veröffentlicht | eine komprimierte Kopie; bei unserem Hören klang sie gut, mit und ohne den Produktions-Politur-Decoder |

**Was zu erwarten ist.** Wir haben einen kurzen Song auf einem PC gemessen: eine RTX 4070 Ti SUPER (16 GB) an einer PCIe-3.0-x16-
Anbindung mit 64 GB Arbeitsspeicher, mit der Engine der Windows-Installation (CUDA 13.0). Um zu sehen, was kleinere Karten
tun würden, wurde der Rest des Kartenspeichers zurückgehalten, sodass nur die unten genannte Menge frei war. Das sind einzelne
Läufe, also lies sie als Vergleich zwischen den beiden Spalten, nicht als Zahlen für deinen PC.

| Grafikspeicher frei für die Engine | Volle Qualität: Plan schreiben, dann rendern | Speichersparend: Plan schreiben, dann rendern |
|---|---|---|
| reichlich (etwa 13 GB) | 10 s, dann 32 s | 10 s, dann 27 s |
| etwa 6 GB, eine 8-GB-Karte mit laufendem Windows | 10 s, dann 32 s | 10 s, dann 28 s |
| etwa 5 GB, eine 6-GB-Karte | 182 s, dann 305 s | 10 s, dann 29 s |

- **Eine Karte mit 8 GB oder mehr** lief hier mit dem Modell in voller Qualität auf voller Geschwindigkeit. Die Engine verschiebt, was
  nicht passt, in den Arbeitsspeicher, und ein PC mit reichlich Arbeitsspeicher macht das günstig. Ein PC mit weniger oder
  langsamerem Arbeitsspeicher wird vielleicht früher langsamer.
- **Bei etwa 5 bis 6 GB frei** wurde das Modell in voller Qualität zehnmal langsamer oder mehr, das speichersparende Modell
  nicht. Dafür ist es da.
- **Die Geschwindigkeit hängt von der Software rund um das Modell ab.** Das speichersparende Modell braucht ein für
  CUDA 13.0 gebautes PyTorch, das sowohl die Windows-Installation als auch die Docker-Engine nutzen. Auf einer für CUDA 12.8 gebauten Engine
  (`TORCH_CUDA=cu128`, für einen älteren Treiber) renderte es in einem früheren Test auf derselben Karte etwa viermal langsamer als volle Qualität,
  und **Über** sagt das.
- **Die LoRAs** (die Instrumental-LoRA, der Produktions-Politur-Decoder und Style-LoRAs) werden auf
  jedes der beiden Modelle angewendet. Eine Style-LoRA und der Politur-Decoder liefen fehlerfrei auf dem speichersparenden Modell;
  wie sie klingen, haben wir nicht verglichen.

Unser Rat: nutze volle Qualität, wenn deine Karte den Platz hat, und versuch das speichersparende Modell, wenn Renderings langsam sind oder
der Speicher ausgeht.

**Kleinere Karten.** Für eine Karte mit 6 bis 8 GB hat ComfyUI einen **Low-VRAM-Modus**: das speichersparende Modell mit dem Schalter
`--lowvram` von ComfyUI, die Modelle entladen, sobald die Warteschlange leer ist, und Stems auf der CPU getrennt. Wähle ihn auf
der Seite Setup des Windows-Installationsprogramms, mit `--low-vram` unter Linux oder mit `sh scripts/fetch-models.sh --low-vram`
für Docker (`--no-low-vram` nimmt ihn wieder heraus). Darunter nutze yue2.cpp, dessen Größen **Kompakt** (Q6) und **Low-VRAM** (Q5)
für Karten mit 6 GB und 4 GB gemacht sind: sie fassen kürzere Songs, und ein Plan, der zu lang für sie ist, sagt, wie viel davon
passt. [docs/ENGINES.md](docs/ENGINES.md) hat die Einzelheiten.

**Läuft auf 4-GB-Karten.** Mit der Engine yue2.cpp und ihrer Größe Low-VRAM (Q5) macht Yeufonic Songs, Covers und Instrumentals auf einer 4-GB-Karte ab RTX 30: Songs von bis zu etwa zwei bis drei Minuten, kein LoRA-Training und Songtextentwürfe und Bilder von einem externen LLM. Wir haben es auf einer größeren Karte getestet, die auf unter 3 GB frei gehalten wurde; rechne damit, dass eine echte 4-GB-Karte langsamer ist.

**Im Vergleich zu einem Mac.** Dieselben Prüfungen (ein Song in voller Länge, ein Instrumental und ein Cover einer dreiminütigen Aufnahme, mit
denselben Eingaben und demselben Seed) auf diesem PC und auf einem Mac mini mit M4 Pro (20-Kern-GPU, 48 GB), jeweils mit beiden Engines, als
Vielfaches der Echtzeit: über 1 entsteht die Musik schneller, als sie spielt. Wieder einzelne Läufe, also lies sie als Vergleich.

| | RTX 4070 Ti SUPER, ComfyUI | RTX 4070 Ti SUPER, yue2.cpp | M4 Pro, ComfyUI | M4 Pro, yue2.cpp |
|---|---|---|---|---|
| Ein Song | 1,35x | 2,4x | 0,51x | 0,46x |
| Ein Instrumental | 0,86x | 1,0x | 0,43x | 0,53x |
| Ein Cover | 1,9x | 2,9x | 0,47x | 0,44x |

Ein einfacher M4 mit 24 GB machte den Song mit etwa 0,2x. [yeufonic.com/macos](https://yeufonic.com/macos/) hat den Rest.

<a id="choosing-an-engine"></a>
## Eine Engine wählen

YuE2 läuft auf einer von zwei Engines, gewählt bei der Einrichtung. **ComfyUI** ist der Standard und kann alles auf
dieser Seite. **yue2.cpp**, eine kleinere native Engine, ist für Grafikkarten mit weniger Speicher: sie macht Songs,
Covers und Instrumentals und entwirft mit ihren Zusätzen Songtexte und zeichnet Take-Bilder auf deinem PC, aber sie
trainiert keine LoRAs. [docs/ENGINES.md](docs/ENGINES.md) hat eine Tabelle, was jede
kann, wie man wählt und wie man wechselt: auf der Seite Setup des Windows-Installationsprogramms oder mit Docker
(`sh scripts/fetch-models.sh --cpp`).

<a id="quick-start"></a>
## Schnellstart

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # etwa 19 GB, legt auch die Ordner unten an
# sh scripts/fetch-models.sh --int8   # stattdessen das kleinere speichersparende Modell: siehe Eine Modellgröße wählen
# sh scripts/fetch-models.sh --cpp    # stattdessen die Engine yue2.cpp (5,4 GB): siehe Eine Engine wählen
# sh scripts/fetch-models.sh --low-vram   # eine Karte mit 6 bis 8 GB: siehe Eine Modellgröße wählen (mit --cpp das Q5 von yue2.cpp)
# sh scripts/fetch-models.sh --pictures   # zusätzlich FLUX.2 klein (8,3 GB), um Take-Bilder hier zu zeichnen
# sh scripts/fetch-models.sh --fibo       # zusätzlich FIBO 2.0 (15,6 GB, nur ComfyUI, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --loras      # zusätzlich 41 Style-LoRAs ihrer Autoren (4,2 GB, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --videos     # zusätzlich das Musikvideo-Modell LTX-2.5 (40 GB, nur ComfyUI)
# sh scripts/fetch-models.sh --demos      # zusätzlich die Demo-Bibliothek Starter Pack (1,7 GB: Takes, Artwork, Mastering, Stimme & LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # das Starter Pack erneut: holt gelöschte oder im Papierkorb liegende Demo-Takes zurück
docker compose up -d --build
```

Dann <http://localhost:8090> öffnen.

Mit ComfyUI liegt die eigene ComfyUI-Seite der Engine unter <http://localhost:8189> (unter Windows <http://localhost:8188>),
nur auf diesem Rechner und ohne Anmeldung. Es ist dieselbe Engine und GPU, die die App nutzt: ein dort gestarteter Job
erscheint in der Warteschlange der App als von außen kommend und hält die eigenen der App auf, und ihr Verlauf zeigt
jeden Graphen, den die App geschickt hat. Die Anleitung sagt mehr. Mit yue2.cpp ist dieselbe Adresse die eigene Testseite von yue2.cpp.

<a id="build-options"></a>
### Build-Optionen

Diese brauchen einen Neubau statt einer Einstellung.

| Build-Argument | Standard | Was es tut |
|---|---|---|
| `WITH_TRAINER` | `1` | im Dienst **engine**. Baut den LoRA-Trainer ein; `0` lässt ihn weg, und Korpora wird ausgeblendet. Siehe oben „Eine LoRA trainieren“ |
| `YUE2_TRAINER_REF` | festgelegter Commit | welcher Commit von ComfyUI-YuE2-Trainer genutzt wird, falls er enthalten ist |
| `COMFYUI_REF` | festgelegter Commit | aus welchem Commit von ComfyUI die Engine gebaut wird. Siehe CONTRIBUTING, wie weit es abgewichen ist |
| `TORCH_CUDA` | `cu130` | im Dienst **engine**: der CUDA-Build von PyTorch. `cu130` braucht einen Treiber, der CUDA 13.0 unterstützt; `cu128` läuft auf älteren Treibern, mit deutlich langsamerem speichersparendem Modell und Gemma. Wird aus `.env` gelesen (`TORCH_CUDA=cu128`), sodass ein Update es nie ändert |
| `CUDA_ARCHITECTURES` | jede neuere Karte | nur wenn die zwei Server von yue2.cpp hier gebaut statt fertig heruntergeladen werden (`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`): für welche NVIDIA-GPU-Generationen gebaut wird. Das Skript setzt `YUE2CPP_CUDA_ARCH` in `.env` auf die Karte dieses PCs (`89` für eine RTX 40), was viel schneller baut als für jede Karte |
| `YUE2CPP_REF` | festgelegter Commit | im hier gebauten Image **engine-cpp**: welcher Commit von yue2.cpp gebaut wird, mit den Patches in `engine-cpp/patches` |

Sie werden unter `build: args:` in `compose.yml` gesetzt oder auf der Kommandozeile übergeben:

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

Das Abrufskript legt auch `data/` und `engine-state/output/` an. Lass es das tun, statt sie
Docker zu überlassen: ein Ordner, den Docker für ein Mount anlegt, gehört root, und die App kann ihre
Bibliothek dann nicht hineinschreiben. Unter Linux schreibt es außerdem deine Benutzer- und Gruppen-IDs nach `.env`, als `APP_UID` und
`APP_GID`, und die App läuft unter ihnen, sodass, was sie schreibt, dir gehört. Ohne sie läuft sie als
1000:1000. Um sie von Hand zu setzen, trage dein `id -u` und `id -g` in `.env` ein:

```sh
APP_UID=1000
APP_GID=1000
```

Die App wird auf Port 8090 veröffentlicht. Um einen anderen zu nutzen, setze `APP_PORT` in derselben `.env`, etwa
`APP_PORT=8095`; die Adresse, die die Engine beim Start ausgibt, folgt ihm.

Eine Installation aus der Zeit vor diesen Einstellungen schrieb ihre Dateien als 1000:1000. Nachdem du sie gesetzt hast, gib diese
Dateien deinem Benutzer und deiner Gruppe und führe dann `docker compose up -d` aus:

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

Die Modelle sind YuE2 (Pläne und Renderings), SheetSage2 (Transkription), Gemma 4 E4B (Songtextentwürfe),
die YuE2-Instrumental-LoRA sowie die Realaudio-Decoder-LoRA und der Tokenizer-Kopf; mit `--pictures`
zusätzlich FLUX.2 klein 4B mit seinem Text-Encoder und VAE; mit `--fibo` FIBO 2.0 mit seinem Turbo-Zusatz,
Text-Encoder und VAE (nur ComfyUI, CC BY-NC 4.0); mit `--loras` die Style-LoRAs. Später geholt, sieht die Engine sie sofort:
kein Neustart.

Nur localhost wird veröffentlicht, und **es gibt keine Anmeldung**: jeder, der den Port erreicht, kann die
App nutzen. Um sie von anderen Rechnern aus zu erreichen, stelle etwas davor, das authentifiziert, und füge den
Namen oder die Adresse, die du nutzt, zu `ALLOWED_HOSTS` in compose.yml hinzu, sonst lehnt die App die Anfrage ab. Siehe
unten „Andere Arten, es zu betreiben“.

<a id="windows-with-docker-desktop"></a>
### Windows mit Docker Desktop

Docker Desktop führt die Container im selben WSL2-Linux-System aus wie WSL selbst, also läuft die App
genauso. Die Einrichtung drumherum braucht Sorgfalt:

1. **Nutze die WSL-2-Engine.** In Docker Desktop muss *Settings → General → Use the WSL 2 based engine*
   an sein. Die ältere Hyper-V-Engine erreicht die GPU nicht.
2. **Schalte die WSL-Integration ein** für deine Distribution, unter *Settings → Resources → WSL
   Integration*, und öffne dann ein neues Terminal. Ohne sie sieht `docker` in einem WSL-Terminal den
   Daemon von Desktop nicht. Ist Docker auch in WSL installiert, sagt `docker info --format
   '{{.OperatingSystem}}'`, mit welchem du sprichst: Docker Desktop nennt sich selbst, der
   andere nennt die Distribution.
3. **Installiere einen aktuellen NVIDIA-Treiber** für Windows. Er enthält die WSL-Unterstützung; in
   Linux wird nichts installiert. Prüfe mit `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi`,
   was die Karte ausgeben sollte, mit `CUDA Version: 13.0` oder höher oben (siehe sonst Voraussetzungen).
4. **Gib WSL genug Speicher.** Er ist auf einen Teil des Arbeitsspeichers des PCs begrenzt: ein Rendern braucht etwa
   14 GB, und **LoRA-Training braucht 32 GB** (damit die Engine die 11,5 GB YuE2-Gewichte
   und Trainings-Caches im Hauptspeicher ablegen kann, ohne dass der Linux-Kernel den Container per OOM beendet). Lege
   `%UserProfile%\.wslconfig` an mit:

   ```ini
   [wsl2]
   memory=32GB
   ```

   Setze ihn auf mindestens 14 GB zum Rendern oder 32 GB für LoRA-Training (bis zu deinem Arbeitsspeicher minus 2 GB),
   führe dann `wsl --shutdown` aus und starte Docker Desktop erneut.
5. **Klone in WSL, nicht auf C:.** Öffne ein WSL-Terminal (Ubuntu aus dem Store ist das übliche)
   und führe den Schnellstart dort aus. Ein Klon auf `C:\` funktioniert, aber die 19 GB Modelle und die Bibliothek
   gehen dann über eine langsame Brücke nach Linux, und die Sperren von SQLite sind darüber weniger verlässlich.
6. **Führe das Abrufskript in diesem WSL-Terminal aus** oder in Git Bash. PowerShell und die Eingabeaufforderung
   können `sh` nicht ausführen.

Das Repository erzwingt Unix-Zeilenenden, sodass ein Klon unter Windows seine Skripte lauffähig hält. Meldet
`sh scripts/fetch-models.sh` trotzdem `$'\r': command not found`, wurde der Klon mit einer
Einstellung gemacht, die das überschreibt: klone erneut aus dem WSL-Terminal.

<a id="updating"></a>
## Aktualisieren

```sh
git pull
docker compose up -d --build
```

Unter Docker Desktop (Windows) führe es in deinem WSL-Terminal aus, im Yeufonic-Ordner. Prüfe zuerst, dass
`docker info --format '{{.OperatingSystem}}'` *Docker Desktop* sagt. Nennt es deine Linux-Distribution,
spricht `docker` mit einer anderen Engine, und das Update würde dort neu bauen.

Die Datenbank migriert sich beim ersten Start selbst. Lies die Versionshinweise auf alles, was von
Hand zu tun ist, etwa eine neue Einstellung in `compose.yml`.

Um Engine, Modellgröße oder Zusätze zu ändern, führe `sh scripts/fetch-models.sh` mit dem aus, was sich ändern soll (sein `--help` listet
die Optionen), dann `docker compose up -d --build`. Windows, nativ unter Linux und der Mac: siehe
[Installieren, aktualisieren, ändern](#install-update-change).

<a id="moving-from-yue2-studio"></a>
## Umzug von YuE2 Studio

Yeufonic ist das umbenannte YuE2 Studio, also kommen deine Bibliothek, Einstellungen, LoRAs und Modelle so mit,
wie sie sind.

**Unter Windows** führe das Yeufonic-Installationsprogramm aus. Es findet YuE2 Studio und aktualisiert es dort, wo es ist,
in seinem eigenen Ordner, und ersetzt seine Verknüpfungen und seinen Eintrag in der Apps-Liste durch solche von Yeufonic. Nichts wird
erneut heruntergeladen außer dem, was sich geändert hat.

**Mit Docker** klone Yeufonic neben deinen YuE2-Studio-Ordner und zieh deine Sachen um:

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

Das Skript verschiebt `data/`, `models/`, `engine-state/` und deine `compose.override.yml`. Es verwendet
das Engine-Image wieder, statt es neu zu bauen. Sobald Yeufonic mit deiner Bibliothek gestartet ist,
kann der Ordner von YuE2 Studio gelöscht werden.

<a id="using-it"></a>
## Benutzung

Die **[Anleitung](app/static/guides/de-DE.md)** behandelt alles, was die App kann, geordnet danach, was du
tun willst: einen Song schreiben, eine Aufnahme covern, Instrumentals, Stimmen, Style-
LoRAs, Stems, die Bibliothek und was zu tun ist, wenn etwas nicht stimmt.

Sie steckt auch in der App selbst, im Menü oben links, oder unter
<http://localhost:8090/guide> — wo sie am nützlichsten ist, da Triggerwörter und LoRA-
Stärken Dinge sind, die du brauchst, während du im Editor arbeitest.

Wie es gebaut ist — die zwei Container, wie die App ComfyUI steuert, was YuE2 darin tut, die
LLMs und die API, mit Diagrammen — steht in **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** (auf Englisch).

<a id="settings"></a>
## Einstellungen

Drücke oben links auf **Yeufonic**. Die Einstellungen werden auf dem Server gespeichert, folgen dir also in
jeden Browser und überstehen einen Neubau.

| Einstellung | Was sie tut |
|---|---|
| Ausgabe-Audioformat | FLAC (der Standard), WAV oder MP3 mit 320 kbit/s. Das Format, mit dem Stems anfangen; sie können zu dem Zeitpunkt ein anderes wählen. **Speichern** eines Takes beginnt mit dem, was es zuletzt gespeichert hat |
| Sprache | Die Sprache der Wörter der App: die Sprache des Browsers (der Standard, die nächste der fünfzehn) oder eine von English (US), English (UK), 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Nederlands, Français, Italiano, Русский, Español (España), Español (Latinoamérica), Português (Brasil) oder Português (Portugal). Die Übersetzungen sind maschinell. Deine Titel, Stile und Songtexte bleiben, wie du sie geschrieben hast. Die Anleitung folgt der Sprache, wo sie übersetzt wurde, ebenfalls maschinell. Die Seite lädt neu, um sie zu ändern |
| Design | Studio (warm und dunkel, der Standard), Dunkel, Hell, Wie der Computer (dunkel oder hell, wie das System) oder Hoher Kontrast |
| UI-Stil | Studio Slate (der Standard): die drei Spalten des Editors jeweils in eigener Farbe, und Korpora und Stimmen als Karten mit einem Filterfeld, einem Balken der enthaltenen Songs jedes Korpus und jeder Stimme mit Kennzeichnung ihrer Herkunft. Klassisch behält das frühere Aussehen. Beides passt zu jedem Design |
| Normalisieren auf | Wie laut ein normalisierter Take gemacht wird: −16, −14 (der Standard) oder −11 LUFS |
| MCP-Server | Standardmäßig aus. Schalte ihn ein, damit ein KI-Agent auf diesem Computer Yeufonic nutzen kann: siehe [Yeufonic von einem KI-Agenten aus nutzen](app/static/guides/de-DE.md#yeufonic-von-einem-ki-agenten-aus-nutzen-mcp-using-yeufonic-from-an-ai-agent-mcp) |
| Modell zur Stem-Trennung | Mit welchem Modell ein Lauf beginnt |
| Die GPU für Stems und Songtexte nutzen | Standardmäßig an. Einen Gesang abzutrennen und seine Wörter zu hören läuft auf der GPU der Engine, wenn sie Demucs und Whisper hat, in ihrer Warteschlange neben Renderings; aus, oder während eine LoRA trainiert, erledigt die CPU es. Mit yue2.cpp erledigt es immer die CPU |
| Speicherordner für Stems | Wohin Stems geschrieben werden. Er muss im Datenordner liegen |
| Take-Bilder | Standardmäßig an, wo etwas sie zeichnen kann: FLUX.2 klein, bei der Installation gewählt, oder ein externes LLM, dessen Anbieter ein Bildmodell anbietet. **Gezeichnet von** wählt zwischen beiden (zuerst dieser PC, da es nichts kostet), **Beschrieben von**, was den Bild-Prompt schreibt, aus Titel, Stil und Worten des Takes, einem **Kunststil** und, wenn du willst, **Deinem eigenen Prompt** als Leitlinie (standardmäßig Gemma auf diesem PC, wo es installiert ist, sonst der Take selbst ohne LLM; oder das externe LLM), und **Bildmodell**, welches der Modelle des Anbieters zeichnet, wenn es zeichnet. **Nur auf Wunsch** macht von sich aus keins, und für jeden Take lässt sich trotzdem eins machen; **Keine Bilder**, wo nichts zeichnen kann, mit dem Hinweis, wie man welche bekommt |
| Externes LLM & Songtexte | Wähle zwischen lokalem Gemma auf der GPU oder einer externen OpenAI-kompatiblen API für Songtextentwürfe, Korpusanalyse und Audiotranskription. Vermeidet VRAM-Belastung der GPU. Eine API ohne hinterlegte Abrechnung (etwa die kostenlose Stufe von Google Gemini) wird empfohlen, wenn verfügbar, um Nutzungskosten zu vermeiden |
| Speicher | Öffnet das Fenster Speicher (unten). Es enthält auch drei Einstellungen: **Trainings-Checkpoints**, standardmäßig behalten oder gelöscht, wenn das Training endet; **Arbeitskopien von Korpus-Songs**, standardmäßig entfernt, wenn die Analyse eines Songs endet; und **Trainingssets**, standardmäßig behalten oder entfernt, wenn das Training endet |

Ein Einstellungsblatt wird aus einer Spezifikation auf dem Server erzeugt, also ist eine neue Einstellung nur eine
Änderung auf der Serverseite.

<a id="storage"></a>
### Speicher

Ein Korpus braucht viel Platz, und manches davon wird nicht wieder gebraucht. **Einstellungen → Speicher** zeigt, wo
der Platz ist (Takes, Korpora, Aufnahmen, Stems, Stimmen, LoRAs, die Modelle, die Ordner der Engine), und für jeden Korpus,
was er enthält. Darüber listet es auf, was **zurückgegeben** werden kann: Dateien, die Yeufonic unterwegs gemacht hat und wieder
machen kann. Jeder Eintrag sagt, was er ist und was seine Entfernung kostet, und nichts wird entfernt, bis du es anhakst und
bestätigst. Was es auflisten kann:

- **Arbeitskopien, die beim Analysieren von Songs entstanden.** Kopien zum Lesen für die Engine (der Song ohne seine Tags,
  eine aufgefüllte Kopie für den Transkribierer, ein kurzer Ausschnitt für seinen Stil). Sie zu entfernen kostet nichts;
  sie werden neu gemacht, wenn der Song erneut analysiert wird.
- **Bereits an die Engine hochgeladene Kopien** und die Kopien fertiger Trainingssets bei der Engine. Ebenfalls
  nichts, was du bemerken würdest.
- **Das Trainingsset eines Korpus.** Seine Songs, erneut als verlustfreies FLAC geschrieben, größer als die Originale.
  Die daraus trainierte LoRA ist nicht betroffen und bleibt in der Liste Style-LoRA; nur ein erneutes Training dieses Korpus
  braucht das Set, also drückst du zuerst **Exportieren**, um es neu zu schreiben, was ein paar Minuten dauert.
- **Die Trainings-Checkpoints eines Korpus.** Die Stufen, die ein Trainingslauf unterwegs gespeichert hat. Jede ist ein Eintrag in der
  Liste Style-LoRA, den du für neue Takes wählen kannst. Entfernt, verschwinden diese Einträge aus der Liste und können nicht mehr
  gewählt werden; die fertige LoRA bleibt und funktioniert weiter.
- **Als WAV gespeicherte abgetrennte Gesänge.** Jetzt analysierte Songs behalten ihren abgetrennten Gesang als FLAC, das dasselbe
  Audio in etwa der Hälfte des Platzes ist. Eine Schaltfläche **In FLAC umwandeln** tut dasselbe für die WAVs, die du schon hast: sie
  wandelt jede um, prüft, dass das FLAC zu genau demselben Audio dekodiert, und entfernt erst dann das WAV
  (eines, das die Prüfung nicht besteht, bleibt, wie es war). Sie läuft im Hintergrund und lässt sich stoppen.
- **Arbeitsdateien von Musikvideos.** Jeder Shot wird neben seinem fertigen Video aufbewahrt, damit er einzeln neu
  gemacht werden kann. Die Videos selbst haben darunter eine eigene Liste, **Musikvideos**: jedes Video jedes Takes mit
  seiner Größe, um viele auf einmal oder nur ihre Shots zu entfernen. Ein fertiges Video wird nur entfernt, wenn du es
  entfernst.
- **Woraus eine Stimme gelernt hat.** Der abgetrennte Gesang jedes Songs und die Ausschnitte, auf denen eine aufgenommene Stimme trainiert hat, behalten,
  um sie auf ihrer Seite anzuhören. Die Stimme braucht sie nicht; ihre eigenen Aufnahmen werden nicht angerührt.

Deine Takes, deine Songs, deine Aufnahmen, die fertigen LoRAs und die Modelle werden nie zum Entfernen aufgelistet. Ein Korpus, der gerade trainiert, exportiert oder analysiert wird, wird gezeigt, kann aber
nicht angerührt werden, bis er fertig ist. Das Fenster lässt dich außerdem wählen, was **automatisch** aufgeräumt wird: Arbeits-
kopien werden entfernt, sobald die Analyse jedes Songs endet (standardmäßig an, da nichts sie wieder liest), und du kannst
das Trainingsset entfernen lassen, wenn das Training endet, die Checkpoints löschen lassen, wenn das Training endet, und das, woraus eine Stimme
gelernt hat, entfernen lassen, wenn sie trainiert ist (alles standardmäßig aus). Eine Stimme, die eine Aufnahme der Bibliothek nutzt, verweist darauf,
statt eine Kopie zu behalten.

Docker hält seine eigenen Images und seinen Build-Cache außerhalb des Projekts, also deckt das Fenster Speicher sie nicht ab;
`docker system df` zeigt, was sie belegen.

<a id="things-worth-knowing-about-yue2"></a>
## Wissenswertes über YuE2

- **Beide Nodes müssen im Modus `full` sein, um eine Akkordfolge zu behalten.** Der Modus `melody` von SheetSage2
  entfernt Akkordsymbole, und YuE2 erfindet dann seine eigene Harmonie. `melody` ist nur besser, wenn du
  willst, dass die Begleitung einem neuen Stil frei folgt.
- **Tags in eckigen Klammern im Songtextfeld lenken das Modell und werden nicht gesungen.** `[Genre: ...]` und
  `[Chorus: bigger]` gehen in die Konditionierung. Gemessen: `[Genre: Indie Folk, Chamber
  Pop]` hinzuzufügen verschob einen Plan von e-Moll nach Es und änderte die Akkorde, während die Melodie keine
  Noten für die Silben des Tags bekam.
- **Ein Wort zu ändern ändert die Melodie.** Der Planer liest den ganzen Songtext, bevor er eine Note schreibt,
  also ergibt ein Seed denselben Plan nur bei denselben Worten. Um eine Melodie zu behalten, singe ihre Partitur mit dem
  neuen Text, statt einen neuen Plan zu schreiben.
- **Die Dauer ist eine Obergrenze, kein Ziel.** `max_duration` schneidet ab; es dehnt nie. Die echte
  Länge kommt aus der Partitur: Takte x Schläge pro Takt x 60 / Tempo sagte das fertige Rendern
  über sechs Takes auf etwa 5 Prozent genau voraus. Die App zeigt diese Schätzung unter der Partitur.
- **Ein Partiturschreiber wiederholt gern vier Takte für einen ganzen Song.** Nutze *Harmonie* für die Akkorde
  und *Planvielfalt* für Melodie und Struktur, oder korrigiere die Harmonie von Hand.
- **Planvielfalt ist vor allem die Wiederholungsstrafe.** Sie drückt gegen jedes kürzlich benutzte Token,
  Akkorde und Melodienoten gleichermaßen. Die Temperature spielt zwischen 0,55 und 1,0 kaum eine Rolle. Gemessen an
  Plänen allein (8 pro Stufe, zwei erfundene Songs):
  - **Von ruhig bis kühn:** der Akkordwortschatz wächst etwa auf das Dreifache, während die Melodie innerhalb von zwei
    Oktaven bleibt.
  - **Bei einer Strafe von 1,08** umspannt die Melodie bis zu fünf Oktaven und springt zwischen Abschnitten die
    Lage, deshalb bleiben *verschroben* und *wild* darunter.
  - **Eine Bremse hält die freieren Stufen singbar** (mit ComfyUI): der Planer schreibt seltener einen Taktwechsel mitten im
    Song, eine Gesangslinie von mehr als zwei Oktaven oder in sehr tiefer Lage und doppelte Vorzeichen.
  - **Zu viel bricht die Partitur:** die Stimmköpfe sind auch Tokens. Ein älteres *wild* (Temperature
    1,25, Strafe 1,18) brach 6 von 6 Testplänen.

  Ein Plan, der unlesbar herauskommt (kein Gesangspart, eine Zeile über mehrere Oktaven, eine
  Taktart, die sich ständig ändert, ein Song, in dem nichts gesungen wird, oder ein Plan, der minutenlang weiterläuft), wird noch einmal mit einem neuen Seed geschrieben. Scheitert auch das, wird er als
  fehlgeschlagen markiert, mit einem Grund, statt gespeichert und gerendert zu werden.
- **Die Modelle haben ihre eigenen Lizenzen**, getrennt von diesem Code. Siehe unten „Lizenz“.

<a id="layout"></a>
## Aufbau

```
compose.yml            Engine + App, die Einrichtung auf einem Rechner
compose.cpp.yml        yue2.cpp statt ComfyUI, mit Gemma und Bildern daneben
compose.cpp-build.yml  die Server von yue2.cpp hier gebaut statt heruntergeladen
compose.override.yml.example
                       deine eigenen Einstellungen und Musik-Mounts: kopiere sie nach
                       compose.override.yml, das von git ignoriert wird
engine/Dockerfile      ComfyUI, festgelegt auf den Commit, gegen den dies gebaut wurde, und das
                       Build-Argument WITH_TRAINER, an, das den Trainer einbaut
engine/custom_nodes/   yue2_harmony, der Node hinter dem Harmonie-Regler
engine-cpp/            der Server von yue2.cpp, festgelegt, mit unseren Patches
engine-pictures/       der Server von stable-diffusion.cpp, für Take-Bilder neben yue2.cpp
Dockerfile             die App: FastAPI, eine statische Seite, demucs
app/                   die Anwendung
  main.py              die HTTP-API
  jobs.py              die Job-Spuren für GPU und Stems: einreichen, warten, abbrechen, abholen
  lyrics.py            der Songtext-Prompt und das Aufräumen dessen, was das Modell schreibt
  engine.py            der ComfyUI-Client, Fortschrittsweitergabe, Vorlagenprüfung
  engine_cpp.py        der Client für yue2.cpp: liest dieselben Graphen, antwortet wie ComfyUI
  db.py                SQLite: Verbindung pro Thread, nummerierte Migrationen, Einstellungen
  library.py           der Datenordner: Namen, take.json, Dauern, Wellenform-Spitzen
  stems.py             demucs
  config.py            aus der Umgebung gelesene Einstellungen
  templates/           Graphen im API-Format: transcribe, song_plan, render
  static/              die Seite. Kein Build-Schritt
tests/                 pytest: die API, die Job-Spuren gegen eine Fake-Engine, Migrationen
browser-tests/         die Seite in Chromium gegen eine Ersatz-Engine (Playwright)
scripts/fetch-models.sh
scripts/check-upstream.sh   wie weit sich ComfyUI, der Trainer und die Modell-Repositories bewegt haben
                            und ob jede Download-Adresse noch wie festgelegt antwortet
models/                in die Engine eingebunden (von git ignoriert)
data/                  deine Bibliothek: Quellen, Takes, Stems, SQLite (von git ignoriert)
engine-state/          die Ordner input, output und user von ComfyUI (von git ignoriert)
tools/ui-harness.mjs   steuert die echte app.js gegen eine laufende Instanz, mit einem Stub-DOM
tools/git-hooks/       der Pre-Push-Hook, der PDFs auf oberster Ebene von GitHub fernhält
requirements-dev.txt   die Pakete der App plus pytest
eslint.config.mjs      Lint-Regeln für app.js
```

<a id="where-files-live"></a>
## Wo Dateien liegen

Der Datenordner benennt Dinge nach dem, was sie enthalten, sodass er sich ohne die Datenbank lesen lässt.

```
data/
  yue2.sqlite                                    alles, was die App weiß
  sources/f72ac22518a9ea05-modern-girl.wav       dein Upload, zuerst der Hash, dann sein Name
  sources/f72ac22518a9ea05-modern-girl.vocals.flac  sein Gesang, behalten, sobald der Songtext extrahiert ist
  takes/modern-girl-take1-329e420d5990/
    modern-girl-take1.flac                       das gerenderte Audio
    modern-girl-take1.peaks.json                 die Wellenform, die der Player zeichnet, zwischengespeichert
    take.json                                    Titel, Stil, Songtext, Seed, Partitur, Datum
  stems/hippie-doodling2-3f35c4d3c286/
    vocals.wav  drums.wav  bass.wav  other.wav
  models/torch/                                  Gewichte von demucs, bei erster Nutzung heruntergeladen
  tmp/                                           laufende Arbeit, bei jedem Start geleert
```

Ein Ordnername endet mit der ID des Takes, was zwei Takes gleichen Namens auseinanderhält.
`take.json` enthält den Seed und das Datum, das die Karte zeigt, sodass ein aus der Bibliothek kopierter Ordner
noch sagt, woher er kam.

<a id="backups"></a>
## Sicherungen

Alles, was zählt, liegt unter `data/`: die hochgeladenen Quellen, die gerenderten Takes, die Stems
und die Datenbank. Kopiere diesen Ordner, und du hast die Bibliothek. Partituren und Einstellungen leben in der
Datenbank, also lässt sich ein Take daraus reproduzieren.

`data/tmp/` und `data/models/` können weggelassen werden: das eine wird beim Start geleert, das andere wird erneut
heruntergeladen. Ebenso die Dateien `*.peaks.json`, die neu gebaut werden, wenn ein Take gespielt wird, und die
`*.vocals.flac` neben Aufnahmen, die beim nächsten Extrahieren des Songtexts erneut abgetrennt werden. Kopiere die Datenbank,
während die App gestoppt ist, oder mit `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`, damit die Kopie
konsistent ist.

<a id="other-ways-to-run-it"></a>
## Andere Arten, es zu betreiben

Die App und die Engine sind getrennte Dienste, die über HTTP und WebSocket sprechen, also müssen sie nicht
auf demselben Rechner sitzen. `ENGINE_URL` ist die einzige Einstellung, die zählt (mit `ENGINE_KIND=yue2cpp`
für yue2.cpp).

- **Ein Rechner** (diese Datei): am einfachsten, und das, was der Schnellstart macht.
- **App auf einem NAS, Engine auf dem GPU-Rechner**: hält die Bibliothek und die Oberfläche immer an, auch wenn der
  Render-Rechner schläft. Nutze `compose.split.yml` für die App. Veröffentliche auf dem GPU-Rechner den
  Port der Engine im LAN statt auf 127.0.0.1 und setze `ENGINE_URL` darauf. Setze
  `ALLOWED_HOSTS` auf die Namen, unter denen du das NAS erreichst.
- **Docker Desktop unter Windows**: funktioniert, mit den Einstellungen aus *Windows mit Docker Desktop*
  oben. Es veröffentlicht Ports auf dem Windows-Host, sodass andere Geräte die Oberfläche erreichen können, sobald
  `ALLOWED_HOSTS` sie nennt.
- **Nativ unter Linux, ohne Container**: das Installationsprogramm `.run` (siehe [Installieren, aktualisieren, ändern](#install-update-change)).
  Oder von Hand aus einem Checkout:
  installiere ComfyUI mit den YuE2-Nodes oder baue den Server von yue2.cpp mit den Patches in
  `engine-cpp/patches` und setze `ENGINE_KIND=yue2cpp`, und richte `ENGINE_URL` darauf. Installiere
  `requirements.txt`, ffmpeg und demucs und führe dann die App aus dem Repository mit
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090` aus. Ohne diese beiden
  Variablen sucht die App nach `/data` und zeigt ihre Version als unbekannt.

Was auch immer du wählst, die App prüft die Engine alle zwei Sekunden und startet ohne sie. Ein
fehlender Node oder ein fehlendes Modell erscheint in der Kopfzeile, statt ein Rendern scheitern zu lassen.

<a id="environment-variables"></a>
## Umgebungsvariablen

Einstellungen, die nicht im Einstellungsbereich der App stehen. Mit Docker füge sie unter `environment:` des Dienstes **app**
in `compose.override.yml` hinzu, das Updates nie überschreiben, und starte neu.
Am einfachsten beginnt man mit dem Beispiel, das jede Einstellung unten auskommentiert enthält, mit einer Zeile zu
jeder, und Beispiele zum Einbinden deiner Musik:

```sh
cp compose.override.yml.example compose.override.yml
```

Dann kommentiere ein, was du brauchst. Eine einzelne Einstellung sieht so aus:

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

Werte werden einmal gelesen, beim Start.

**Unter Windows, ohne Docker,** sind es gewöhnliche Windows-Umgebungsvariablen:

1. Beende Yeufonic: klicke mit der rechten Maustaste auf sein Symbol neben der Uhr und wähle **Quit**. Das Fenster zu schließen lässt es weiterlaufen.
2. Öffne Start, tippe *Umgebungsvariablen* und wähle **Umgebungsvariablen für dieses Konto bearbeiten**.
3. Drücke unter *Benutzervariablen* auf **Neu**. Gib den Namen ein, etwa `TRAIN_MIN_STEPS`, und den
   Wert, etwa `600`, dann zweimal **OK**.
4. Starte Yeufonic erneut aus dem Startmenü oder vom Desktop.

Oder in PowerShell `setx TRAIN_MIN_STEPS 600`, dann Yeufonic starten. Um zum Standard zurückzukehren,
lösche die Variable. Die Windows-Installation setzt den Bibliotheksordner, die Ordner, aus denen ein Korpus
gebaut werden darf, und die Ports selbst: ändere diese stattdessen in ihrer `settings.ini` (siehe
[Unter Windows, ohne Docker](#on-windows-without-docker)). `ENGINE_URL`, `ENGINE_OUTPUT_DIR` und
`TRAINING_ENABLED` sind dort fest.

<a id="the-app"></a>
### Die App

| Variable | Standard | Was sie tut |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | Ordner, aus denen ein Korpus gebaut werden darf, durch Kommas getrennt, als Pfade im Container. Jeder braucht ein schreibgeschütztes Volume-Mount; `compose.override.yml.example` hat Beispiele. `./data/corpus` wird immer angeboten |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | Hostnamen, unter denen die Seite erreicht werden darf. Füge einen LAN-Namen oder eine Adresse hinzu, wenn du den Port veröffentlichst; `*` schaltet die Prüfung ab |
| `ENGINE_URL` | `http://127.0.0.1:8188` | wo die Engine antwortet. Ändere es, wenn die Engine auf einem anderen Rechner läuft |
| `ENGINE_KIND` | `comfyui` | welche Engine das ist: `comfyui` oder `yue2cpp` für den Server von yue2.cpp (`compose.cpp.yml` setzt es). Siehe „Eine Engine wählen“ |
| `PICTURES_URL` | nicht gesetzt | mit yue2.cpp, wo der Server von stable-diffusion.cpp antwortet (`compose.cpp.yml` setzt es). Nicht gesetzt, werden Bilder nicht auf diesem PC gezeichnet |
| `GEMMA_URL`, `GEMMA_MODEL` | nicht gesetzt, `gemma4:e4b-it-qat` | mit yue2.cpp, wo Ollama mit Gemma antwortet und welches Modell (`compose.cpp.yml` setzt die Adresse). Nicht gesetzt, sind die Funktionen von Gemma aus |
| `ENGINE_OUTPUT_DIR` | nicht gesetzt | der Ausgabeordner der Engine, in die App eingebunden. Renderings werden daraus entfernt, sobald die App ihre Kopie hat |
| `MAX_UPLOAD_MB` | `2048` | die größte Aufnahme, die du hochladen kannst, in Megabyte. Die Engine hat ihre eigene Obergrenze, `ENGINE_MAX_UPLOAD_MB` im Dienst engine, auf denselben Wert gesetzt: erhöhe beide zusammen |
| `STEMS_ON_GPU` | `1` | `0` hält Stems, Gesangstrennung und das Heraushören von Songtexten auf der CPU, egal was die Einstellungen sagen |
| `STEMS_THREADS` | die Hälfte der CPUs | Torch-Threads für die Trennung auf der CPU |
| `STEMS_JOBS` | 4 oder ein Viertel der CPUs | gleichzeitig angewandte Segmente von demucs. Eines braucht etwa 1,8 GB und 2,5-fache Echtzeit, vier brauchen 3,7 GB und 3,6-fache. Die 2-GB-Grenze des geteilten Aufbaus braucht hier 1, oder die Grenze erhöht |
| `WEAK_RENDER_DB` | `-24` | der durchschnittliche Pegel in dB, unter dem ein Take als *Schwaches Rendern* markiert wird |
| `DEFAULT_CAP` | `360` | die Längenbegrenzung in Sekunden (10 bis 900), mit der ein neuer Take beginnt, bis **Längenbegrenzung für einen neuen Take** in den Einstellungen geändert wird. Die Begrenzung eines geplanten Takes steigt trotzdem, um einen längeren Plan zu fassen |
| `PEAK_GUARD` | `1` | mit einer Engine, die den Spitzenschutz hat, wird ein Rendern, dessen Spitzen übersteuern würden, um sie herum leiser gemacht, bevor es gespeichert wird. `0` lässt das weg |
| `PEAK_CEILING_DB` | `-0.5` | das Höchste, was eine Spitze mit eingeschaltetem Schutz erreichen darf, in dB unter Vollaussteuerung |
| `YUE2_CHECKPOINT` | nicht gesetzt | welches YuE2-Modell die App von der Engine verlangt: `bf16`, `int8` oder ein Dateiname. Nicht gesetzt, nutzt sie das Modell in voller Qualität, wenn es installiert ist, sonst das speichersparende. Trage es in `.env` (`YUE2_CHECKPOINT=int8`) oder in `compose.override.yml` ein. Siehe „Eine Modellgröße wählen“ |
| `UNLOAD_WHEN_IDLE` | `auto` | ob die Engine gebeten wird, ihre Modelle zu entladen, sobald keine GPU-Arbeit mehr wartet. `auto` tut es nach dem Bild eines Takes auf jeder GPU (außer wenn als Nächstes ein weiteres Bild kommt), damit FLUX.2 klein nicht im Grafikspeicher unter den Songs, den Stems der App und anderen Programmen sitzt; und auf einem Mac, wo die GPU den Speicher des Computers teilt, sobald die Arbeit der GPU ausgeht. `1` immer, wenn sie ausgeht, `0` nie, nicht einmal nach einem Bild. Der nächste Job lädt seine Modelle erneut. Trage es in `.env` ein (`UNLOAD_WHEN_IDLE=1`) |
| `VOICE_URL` | `http://voice:8190` in `compose.yml` | wo der Stimmdienst antwortet, für aufgenommene Stimmen. Er läuft nur mit `COMPOSE_PROFILES=voice` in `.env`; solange er nicht antwortet, blendet die App aufgenommene Stimmen aus. Siehe „Aufgenommene Stimmen“ |
| `VOICE_WARM` | `1` (die eigene Einstellung des Stimmdienstes) | der Stimmdienst trennt und singt den Gesang eines Takes in seinem eigenen Prozess, der zwischen Takes geladen bleibt. `0` führt jeden als eigenes Skript aus, wie vor 0.0.73: langsamer, und nichts vom Stimmdienst bleibt zwischen Takes im Speicher |
| `VOICE_KEEP_PARTS` | `1` | behält die zwei Hälften eines Takes mit Stimme so, wie sie gemischt wurden, den in der Stimme gesungenen Gesang und die Begleitung darunter, in einem Ordner `voice` neben dem Audio des Takes (`vocal.flac`, `backing.flac`; 24 Bit, zusammen ergeben sie den fertigen Take), damit der Gesang-Bus des Mastering-Racks den Gesang live formen und die Pegel ausbalancieren kann. Mit `0` werden sie nach dem Mischen verworfen; bestehende Ordner lassen sich unter Einstellungen → Speicher freigeben |
| `TRAINING_ENABLED` | `1` | Korpora und LoRA-Training; `0` nimmt sie aus der App. Das Training braucht außerdem `WITH_TRAINER` in der Engine. Siehe „Eine LoRA trainieren“ |
| `DATA_DIR` | `/data` | die Bibliothek. Nur nötig, wenn ohne die Container betrieben |

<a id="training"></a>
### Training

Wie lange ein Lauf trainiert und wie viel er lernen kann. Ein **Schritt** trainiert auf zwei Songs; ein **Durchgang** hat
jeden Song im Korpus einmal gesehen. Längere Läufe passen sich dem Korpus enger an und kopieren ihn ab einem Punkt
statt seines Stils. Die Checkpoints werden behalten, sodass ein Lauf, der zu weit ging, mit **Checkpoints**
zurück bis zu einem früheren Schritt angehört werden kann.

| Variable | Standard | Was sie tut |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | die wenigsten Schritte, die ein Lauf bekommt. Kleine Korpora brauchen die Untergrenze: zehn Durchgänge über 14 Songs sind nur 150 Schritte |
| `TRAIN_PASSES` | `10` | Durchgänge über jeden Song. Ein Korpus, der groß genug für mehr Schritte als die Untergrenze ist, bekommt diese: 60 Songs ergeben 600 |
| `TRAIN_STEPS` | nicht gesetzt | eine feste Schrittzahl für jeden Lauf, anstelle der beiden oben |
| `TRAIN_CHECKPOINT_EVERY` | `50` | Schritte zwischen den Checkpoints, die ein Lauf speichert |
| `TRAIN_MAX_MINUTES` | `auto` | wie viel jedes Songs trainiert wird, von seinem Anfang an, in Minuten. `auto` ermittelt es aus dem freien Speicher der Grafikkarte, wenn ein Korpus exportiert wird und wenn das Training beginnt, und geht nie unter 3,5, über 6 oder über den längsten Song hinaus: etwa 5,5 auf einer 16-GB-Karte. Einen Song fürs Training vorzubereiten hält ihn ganz auf der GPU, wenn dabei also der Speicher ausgeht, setze eine niedrigere Zahl (etwa `3.5`). Das Fenster Protokolle zeigt, was gewählt wurde |
| `TRAIN_MAX_TOKENS` | `auto` | der Kontext des Planers: er lernt jeden Song ganz, als eine Sequenz, und lässt jeden Song weg, der zu lang dafür ist. `auto` bemisst ihn am längsten Song nach dem Schnitt (mindestens 8192, höchstens 16384); eine Zahl legt ihn fest. Er kostet an sich wenig: Zeit und Speicher folgen der echten Länge der Songs |
| `TRAIN_RANK_PLANNER` | `64` | wie viel die Planer-Hälfte, die Melodie und Struktur formt, fassen kann. Höher kann mehr erfassen und macht eine größere Datei, die leichter überangepasst wird |
| `TRAIN_RANK_DECODER` | `32` | dasselbe für die Klang-Hälfte |
| `TRAIN_DECODER_STEPS` | `1000` | Schritte für die Klang-Hälfte, unabhängig von der Größe des Korpus |

<a id="troubleshooting"></a>
## Fehlerbehebung

| Symptom | Ursache | Lösung |
|---|---|---|
| Die Kopfzeile sagt *Engine offline* | der Engine-Container läuft nicht | `docker compose up -d engine`, dann `docker compose logs engine` lesen (mit yue2.cpp heißt der Dienst `engine-cpp`) |
| Die Kopfzeile sagt *Engine can't start: driver too old* | der NVIDIA-Treiber unterstützt CUDA 13.0 nicht, wofür die Engine gebaut ist | den Treiber aktualisieren oder `TORCH_CUDA=cu128` in `.env` setzen und `docker compose up -d --build` ausführen |
| Die Kopfzeile nennt einen fehlenden Node | ComfyUI wurde aktualisiert und ein Node umbenannt (nur ComfyUI) | `app/templates/*.json` mit `/object_info` abgleichen |
| torchaudio kann seine Erweiterung nicht laden | torch, torchvision und torchaudio sind auseinandergelaufen | sie sind in beiden Dockerfiles gemeinsam festgelegt; lass es so |
| `docker compose build` hängt ohne Ausgabe | das buildx-Plugin fehlt | `docker-buildx` für dein Docker installieren |
| Die Engine läuft, sieht aber keine GPU | der Container hat keinen GPU-Zugriff | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` sollte die Karte ausgeben |
| Ein Job scheitert mit *the GPU ran out of memory* | ein anderes Programm nutzt die GPU, die Karte ist klein oder der Song ist lang | andere GPU-Arbeit schließen, die Längenbegrenzung senken oder beim Training die längsten Songs weglassen; siehe Voraussetzungen |
| Ein Job scheitert mit *the engine stopped during this job* | die Engine ist abgestürzt und neu gestartet | `docker compose logs engine` sagt, warum |
| **Partiturplan schreiben** ist im Modus Instrumental ausgegraut | die LoRA ist nicht in `models/loras` | `sh scripts/fetch-models.sh`, dann `docker compose restart engine` (yue2.cpp sieht sie ohne Neustart) |
| **Songtext schreiben** ist ausgegraut | Gemma ist nicht in `models/text_encoders`; mit yue2.cpp ist sein Gemma-Zusatz nicht eingerichtet | `sh scripts/fetch-models.sh`, dann `docker compose restart engine`; mit yue2.cpp `sh scripts/fetch-models.sh --cpp --gemma`, dann `docker compose up -d` |
| **Korpora** listet nur LoRAs, ohne Neuer Korpus oder Training | `TRAINING_ENABLED` ist `0`, oder die Engine wurde mit `WITH_TRAINER=0` gebaut, oder die Engine ist yue2.cpp, die nicht trainiert: Korpora listet dann die installierten Style-LoRAs zum Importieren, Durchsehen, Herunterladen oder Löschen | beide wieder auf `1` setzen, die Engine neu bauen, wenn es das Zweite war; siehe oben „Eine LoRA trainieren“. Zum Trainieren zu ComfyUI wechseln |
| Die Kopfzeile sagt, der Checkpoint fehlt | weder `yue2_3b_bf16.safetensors` noch `yue2_3b_int8_convrot.safetensors` liegt in `models/checkpoints` (ComfyUI; yue2.cpp ohne sein Modell startet nicht, und sein Protokoll sagt das) | `sh scripts/fetch-models.sh` (mit yue2.cpp `--cpp`), dann `docker compose restart engine` |
| **Diese Partitur rendern** und **Einen neuen Plan schreiben** sind ausgegraut | keine Partitur eines Takes ist im Editor | in der Bibliothek bei einem Take auf **Partitur** drücken oder einen Plan schreiben |
| Die App startet neu, und ihr Protokoll sagt, sie kann die Datenbank nicht öffnen | `data/` gehört root, weil Docker es angelegt hat | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`, mit deinen IDs als `APP_UID` und `APP_GID` in `.env` |
| Die Seite sagt *This host name is not allowed* | du hast sie unter einem Namen erreicht, der nicht in `ALLOWED_HOSTS` steht | diesen Namen oder diese Adresse zu `ALLOWED_HOSTS` in compose.yml hinzufügen |
| Der Harmonie-Regler ist ausgegraut | das Engine-Image ist älter als die App und hat keinen Node `yue2_harmony` (mit yue2.cpp keinen Harmonie-Patch) | `docker compose up -d --build` |
| Das Installationsprogramm stoppt mit *Cannot reach https://pypi.org* | die Paketseite von Python ist aus deinem Netz gesperrt oder sehr langsam | **Retry** drücken; scheitert es weiter, vor dem Start des Installationsprogramms die Umgebungsvariable `PIP_INDEX_URL` auf einen Spiegel von PyPI setzen (unter Windows über *Systemumgebungsvariablen bearbeiten*), und die nativen Installationsprogramme holen Python-Pakete von dort |
| Chinesische, japanische oder koreanische Wörter erscheinen als leere Kästchen | der Browser hat keine Schrift dafür: häufig auf einem Linux-Desktop | die Noto-CJK-Schriften installieren (`fonts-noto-cjk` unter Debian und Ubuntu, `google-noto-sans-cjk-fonts` unter Fedora), dann die Seite neu laden |

<a id="contributing"></a>
## Mitwirken

Du arbeitest am Code, statt ihn nur zu nutzen? [CONTRIBUTING.md](CONTRIBUTING.md) (auf Englisch) beschreibt den
Ablauf mit Branches und Testinstanz, die auszuführenden Prüfungen, die Festlegung der Engine und wie eine Version
erstellt wird.

<a id="credits"></a>
## Danksagungen

- YuE2 von HKUST M-A-P. Gewichte CC BY-NC 4.0.
- SheetSage2 und MERT2 vom selben Team, für die Transkription.
- [YuE2-Instrumental-LoRA](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras), die Realaudio-
  LoRA und der Tokenizer-Kopf sowie das Paket mit Trainings-Regularisierern, von Mothersuperior. CC BY-NC 4.0. Die Installationsprogramme holen
  sie aus einer unveränderten Kopie, [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies),
  mit den Repositories des Autors als Ausweichlösung.
- [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) von Google, für Songtextentwürfe (mit yue2.cpp aus
  [der Bibliothek von Ollama](https://ollama.com/library/gemma4)). Apache 2.0.
- [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) von Black Forest Labs, mit
  Qwen3 4B als Text-Encoder, für Take-Bilder, wenn gewählt. Apache 2.0.
- [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) von Lightricks, für Musikvideos, wenn du es hinzufügst. LTX-2.x
  Community License.
- Die bei der Installation angebotenen Style-LoRAs, von becausereasons, storagejuju, atomtanstudio und ntc-ai, unverändert gesammelt
  in [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), dessen README jeden einzeln nennt.
  CC BY-NC 4.0.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) als Engine. GPL-3.0.
- [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) von ServeurpersoCom als die andere Engine, mit unseren Patches.
  MIT. Seine [YuE2-GGUF-Modelle](https://huggingface.co/Serveurperso/YuE2-GGUF) von Serveurperso, CC BY-NC 4.0, zuerst
  aus einer unveränderten Kopie geholt, [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies).
- [Ollama](https://github.com/ollama/ollama), um Gemma neben yue2.cpp auszuführen. MIT.
- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) von leejet, um Take-Bilder neben
  yue2.cpp zu zeichnen, mit [Qwen3 4B als GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) von Unsloth als Text-Encoder.
  MIT; der Encoder Apache 2.0.
- [Demucs](https://github.com/facebookresearch/demucs) von Meta für Stems. MIT.
- [Applio](https://github.com/IAHispano/Applio) (sowie die RVC-Architektur, die Inhalts-Encoder Spin-v2/ContentVec/HuBERT, der Tonhöhentracker RMVPE und die vortrainierten Gewichte HiFi-GAN/RefineGAN) für Training und Umwandlung aufgenommener Stimmen, unverändert gespiegelt unter [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models). MIT.
- [pymss](https://github.com/KitsuneX07/pymss) von KitsuneX07, mit RVC gebündelt, sowie das BS-Roformer-Gesangsmodell
  von viperx und das Mel-Band-RoFormer-Karaoke-Modell von aufr33/viperx für Gesangstrennung und Karaoke-Stems. MIT.
- [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms) von Meta AI (CC BY-NC 4.0) kombiniert mit
  [uroman](https://github.com/isi-nlp/uroman) von Ulf Hermjakob / USC ISI (Apache 2.0) für die mehrsprachige
  Liedtextausrichtung an der Wellenform.
- [Discogs-EffNet](https://essentia.upf.edu/models.html) und seine Klassifikatoren von der Music Technology Group der Universitat Pompeu Fabra, um den Stil
  einer Aufnahme herauszuhören. CC BY-NC-SA 4.0.
- [abcjs](https://github.com/paulrosen/abcjs) von Paul Rosen und Gregory Dyke, für die Notenschrift.
  MIT, in `app/static/` eingebunden, damit es offline funktioniert.

<a id="license--copyright"></a>
## Lizenz und Urheberrecht

Copyright (c) 2026 Paul Shields. Alle Rechte vorbehalten.

Der Code in diesem Repository ist für die kostenlose private, nicht kommerzielle Nutzung lizenziert, unter der [Yeufonic Software License Agreement](LICENSE.md). Für kommerzielle Lizenzen wende dich an yeufonic@paulshields.com.

Die von dieser Software ausgeführten KI-Modelle sind nicht Teil dieses Repositorys; sie werden direkt von ihren jeweiligen Urhebern heruntergeladen und unterliegen ihren eigenen Lizenzen und Nutzungsbedingungen (zusammengefasst in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Du bist dafür verantwortlich, die Bedingungen der Modelle zu prüfen und sicherzustellen, dass ihre Nutzung und jede Verbreitung oder Monetarisierung erzeugten Audios diesen Lizenzen entspricht.
