<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Complete songs met een bewerkbare partituur, gemaakt met YuE2 op je eigen GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-nl.svg" alt="songs uit een prompt · covers van je opnames · instrumentals · stijl-LoRA's: train je eigen of importeer · stemmen: train je eigen of importeer · stems en mastering" width="100%"><br>
  <img src="docs/readme/chip-engines-nl.svg" alt="twee engines: ComfyUI of yue2.cpp" width="50%"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-nl.svg" alt="voorbeelden op yeufonic.com" width="50%"></a><br>
  <a href="app/static/guides/nl-NL.md#jam-jam"><img src="docs/readme/chip-jam-nl.svg" alt="jam: probeer andere stijlen of zang op je take en wissel er meteen tussen" width="50%"></a><a href="app/static/guides/nl-NL.md#vocale-harmonie-vocal-harmony"><img src="docs/readme/chip-harmony-nl.svg" alt="harmonieën: tot 6 gelaagde harmonieën op elke take met zang" width="50%"></a><br>
  <a href="app/static/guides/nl-NL.md#karaokebegeleiding-experimenteel-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-nl.svg" alt="karaoke: haal de hoofdzang weg en zing mee met de tekst op het scherm" width="50%"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-nl.svg" alt="muziekvideo’s: een zanger brengt je take in scènes die een verhaal vertellen" width="50%"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=versie&labelColor=17121f&color=7b5cff" alt="versie"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=downloads&labelColor=17121f&color=b04dff" alt="downloads"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=sterren&labelColor=17121f&color=d94dc4" alt="sterren"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=laatste%20commit&labelColor=17121f&color=ff4d94" alt="laatste commit"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/licentie-persoonlijk%2C%20niet--commercieel-fb923c?style=flat-square&labelColor=17121f" alt="licentie: persoonlijk, niet-commercieel"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <b>Nederlands</b> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="Bekijk de rondleiding van vier minuten door Yeufonic op YouTube" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">Bekijk de rondleiding van vier minuten langs alle functies op YouTube (1440p)</a> — alle muziek in de video is lokaal in Yeufonic gemaakt.</sub>
</p>

<p align="center">⭐ <b>Bevalt Yeufonic?</b> <a href="https://github.com/yeufonic/yeufonic">Geef het een ster op GitHub</a>: zo vinden anderen het ook.</p>

---

> Deze pagina is een machinevertaling van de [Engelse README](README.md). De handleiding is in het Nederlands beschikbaar in de app (Menu → Handleiding) en hier: **[handleiding in het Nederlands](app/static/guides/nl-NL.md)**. De schermafbeeldingen tonen de app in het Engels.

Een webinterface voor [YuE2](https://github.com/multimodal-art-projection/YuE), het open
muziekmodel. Schrijf een nummer vanuit een prompt, of maak een cover van je eigen opname. Train een lokale LoRA op
een verzameling muziek. Bewerk in beide gevallen de partituur en haal daarna de stems uit het resultaat.

- **Nummer uit een prompt:** schrijf een partituurplan vanuit een stijl en songtekst, bewerk het en render het.
- **Kies je engine:** ComfyUI met de YuE2-nodes, of yue2.cpp (GGUF) voor kleinere GPU's.
- **Een opname coveren:** transcribeer je nummer, verander de melodie en akkoorden en render een nieuwe versie. Of cover een van je eigen takes, met de partituur en tekst.
- **Instrumentals:** bouw de structuur deel voor deel op, of speel de partituur van een opname.
- **Een melodie opnemen:** zing, neurie of speel er een op een instrument, en werk een paar maten uit tot een heel nummer.
- **MIDI-import voor covers en instrumentals:** MIDI bewerken met pianorol en SF2.
- **Pianorol:** teken een melodie of speel die op een MIDI-keyboard of het computertoetsenbord, bewerk melodie, instrument en akkoorden als lagen, en laat YuE2 de rest van het nummer schrijven.
- **Een stijl uit een opname:** **Stijl eruit halen** hoort het genre, de instrumenten, de sfeer en het tempo van een nummer en schrijft de stijl voor je.
- **Stijl-LoRA's:** gebruik gepubliceerde, of train met de ComfyUI-engine je eigen uit een map met nummers.
- **Opgenomen stemmen:** train een stem op je eigen zang of op de zanger van een corpus, en laat elke take daarin zingen (Docker en Windows); zie [Opgenomen stemmen](#recorded-voices).
- **Jam:** geef je takes een nieuwe draai zonder de muziek te stoppen: verander de klank, sfeer, het tempo of de zanger, genereer korte rondes die de melodie en akkoorden van het nummer behouden, en houd de ronde die je bevalt; zie [Jam](#jam).
- **Afspelen tijdens het renderen:** een nieuw nummer begint te spelen terwijl de rest nog wordt gemaakt, zodat je kunt stoppen wat je niet bevalt zonder te wachten.
- **Verfijnen:** haal de artefacten die een neurale render kan achterlaten (piepjes, fluittonen, een glazige glinstering, ruis) uit elke take, en vergelijk het origineel, de verfijnde take en wat eruit is gehaald, met een spectrogram en lussen die de instellingen volgen terwijl je ze wijzigt; zie [Verfijnen](app/static/guides/nl-NL.md#verfijnen-refine).
- **Karaoke (experimenteel):** maak cover-begeleidingstracks zonder hoofdzang of promoveer een gescheiden `instruments`-stem tot een karaoke-take, filter ze apart in de bibliotheek, lijn songteksten in meer dan 1.130 talen direct uit op de zang-golfvorm met **Synchroniseren met audio** (MMS-FA + uroman), zing mee met de **Karaoke**-visualizer (inclusief een optionele **Gidszang**-cue met een mengpaneel-balansfader bij aanwijzen) en exporteer gesynchroniseerde **Karaoke-MP4-video's** met aangepaste achtergronden, titels en afteltimers; zie [Karaokebegeleiding](app/static/guides/nl-NL.md#karaokebegeleiding-experimenteel-karaoke-backing-tracks-experimental).
- **Songteksten:** maak een opzet vanuit één zin, of haal ze uit een opname.
- **Duetten:** wijs een man, een vrouw of allebei toe aan willekeurige regels van de tekst; de melodie wordt gezet waar die stem zingt.
- **Muziekvideo’s:** maak een video bij elke take: een zanger met lippen die de woorden volgen, scènes die een verhaal vertellen en wisselingen op de maat van de muziek, allemaal op je eigen pc (NVIDIA-kaart, ComfyUI-engine); zie [Muziekvideo’s](#music-videos).
- **Talen:** de app en de handleiding in vijftien talen, machinaal vertaald: Engels (VS en VK), vereenvoudigd en traditioneel Chinees, Japans, Koreaans, Duits, Nederlands, Frans, Italiaans, Russisch, Spaans (Spanje en Latijns-Amerika) en Portugees (Brazilië en Portugal).
- **Vintage masteringrack:** een skeuomorfe channel strip met **Master**- en **Zang**-bussen (live volumebalans tussen zang en begeleiding en Solo, automatisch hergebruik van bewaarde helften van opgenomen stemmen of gescheiden stems), een EQ in 1073-stijl, een parametrische equalizer met zeven banden boven een live spectrum, 76-LN-compressor, **501 Chorus Echo** (meerkoppige tape-delay met Sound-on-Sound en BPM Sync, BBD-stereochorus en 3-veren-galmtank), stereo-imager, **480L Mastering Reverb** en 670-limiter met buizenwarmte.
- **3D-ruimte:** een module van het masteringrack die een take op een koptelefoon om je heen plaatst, vanuit de mix of stem voor stem, en hem opslaat voor koptelefoon of als 5.1 (FLAC of AC-3) voor surroundspeakers.
- **Een MCP-server (standaard uit):** laat een AI-agent zoals Claude Code in je eigen woorden nummers, covers en instrumentals maken, ze in je opgenomen stemmen laten zingen, vocale harmonie toevoegen, ze op andere manieren proberen, erop jammen, ze afbeeldingen geven, ze in afspeellijsten verzamelen en de bibliotheek opruimen. Zie [Yeufonic gebruiken vanuit een AI-agent](app/static/guides/nl-NL.md#yeufonic-gebruiken-vanuit-een-ai-agent-mcp-using-yeufonic-from-an-ai-agent-mcp).
- **Stems:** splits elke take in zang, drums, bas en meer, of in zang en een begeleidingstrack, met het klassieke Demucs of optioneel **RoFormer** (BS-RoFormer en Mel-Band RoFormer Karaoke om achtergrondzang te behouden), en promoveer een `instruments`-stem rechtstreeks tot een karaoke-take.
- **Voor een DAW:** sla een take op als één zip met de audio, stems, MIDI, partituur en het akkoordenschema.
- **Een bibliotheek:** ruimtes, sterren, en de instellingen van elke take bewaard, zodat hij opnieuw gemaakt kan worden.
- **Een takepaneel en een editor:** het linkerpaneel toont hoe de gekozen take is gemaakt, en een groot
  venster, in drie kolommen of als stappen, is waar takes worden gemaakt en veranderd.
- **Songartwork:** maak artwork voor nummers en albums met lokale modellen (Flux.2, Gemma), of koppel voor betere kwaliteit je eigen externe LLM-API.
- **Windows zonder Docker:** een installatieprogramma dat alles native installeert, voor wie
  liever geen Docker gebruikt.
- **macOS:** een schijfkopie voor Macs met Apple silicon die alles native installeert en draait op de
  GPU van de Mac via Metal, met beide engines, LoRA-training, stijl-LoRA's en opgenomen stemmen. Het is veel
  trager dan een NVIDIA-kaart: zie
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Native Linux:** installeer Yeufonic zonder Docker. Zie **[Native Linux](app/static/guides/nl-NL.md#native-linux)**.
- **Docker (Linux en Windows WSL2):** installeer en draai Yeufonic in Docker. Zie **[Snel aan de slag](#quick-start)**.
- **[Installeren, bijwerken, wijzigen](#install-update-change):** de ene stap voor elk daarvan, op elk platform.
- **Voorbeeld-LoRA's en nummers gemaakt met Yeufonic:**  **[voorbeelden](https://yeufonic.com/examples/)**

Alles draait op één machine, in twee delen: de app en de engine. Met Docker zijn het twee
containers; het Windows-installatieprogramma draait dezelfde twee native. Geen cloud en geen accounts; een
extern LLM voor songteksten is optioneel.

    browser  ->  app  (dit project)                  http://localhost:8090
                   |
                   v
                 engine  (ComfyUI + de YuE2-nodes, of yue2.cpp)  beheert de GPU

<a id="install-update-change"></a>
## Installeren, bijwerken, wijzigen

| | Installeren | Bijwerken | Engine, modelgrootte of add-ons wijzigen |
|---|---|---|---|
| **Windows** | Voer `Yeufonic-Setup-<version>.exe` uit de [nieuwste release](https://github.com/yeufonic/yeufonic/releases/latest) uit ([meer](#on-windows-without-docker)) | Voer het nieuwere installatieprogramma uit. De app biedt het aan als er een is | Voer het installatieprogramma opnieuw uit en kies anders |
| **Native Linux** | Voer `yeufonic-<version>-linux-x86_64.run` uit de [nieuwste release](https://github.com/yeufonic/yeufonic/releases/latest) uit ([meer](app/static/guides/nl-NL.md#native-linux)) | Voer de nieuwere `.run` uit | `yeufonic setup` |
| **Mac** | Sleep `Yeufonic.app` van de schijfkopie naar Programma's ([meer](https://yeufonic.com/macos/)) | Sleep de nieuwere app eroverheen | Sluit Yeufonic af, dan `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` met wat er moet veranderen, zoals `--engine yue2cpp` |
| **Docker** | `git clone`, `sh scripts/fetch-models.sh`, `docker compose up -d --build` ([meer](#quick-start)) | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` met wat er moet veranderen, zoals `--cpp` of `--low-vram`, dan `docker compose up -d --build` |

Een update behoudt je bibliotheek, instellingen, LoRA's, modellen en keuzes, en downloadt alleen wat er veranderd is.

Als je de app graag gebruikt, geef hem dan een ⭐️, en als je me een kop koffie wilt geven, gebruik dan [Buy Me a Coffee](https://buymeacoffee.com/dynamohum).

<a id="what-it-looks-like"></a>
## Zo ziet het eruit

Een opname coveren: het editorvenster op de pagina Partituur, met de getranscribeerde partituur en het
akkoordenschema:

[![Een opname coveren](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

De bibliotheek over de volle breedte van het venster met ruime kaarten, en links het takepaneel dat laat zien hoe de gekozen
take is gemaakt. De kaarten zijn breder, met ruimte voor meer van de titel en de prompt; beweeg de muis over de titel, instellingen of
prompt van een kaart om alles te lezen. Je begint met compacte kaarten, en de pijl naast het paneel
klapt het weg:

[![Ruime indeling](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

Hetzelfde in het thema **Licht**, een van de vijf onder Instellingen → Thema:

[![Licht thema](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

Een nummer schrijven vanuit een prompt, in de drie kolommen van de editor:

[![Een nummer schrijven](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

Een instrumental schrijven, met de structuur deel voor deel opgebouwd:

[![Instrumental](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

Een take masteren:

[![Een take masteren](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

Vocale harmonie op de woorden die jij kiest: een terts hoger op het grootste deel van een refrein, een terts lager alleen aan het eind van de
regels:

[![Vocale harmonie op gekozen woorden](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Afspeellijsten en favoriete nummers ordenen: verzamel je favoriete takes in eigen collecties, blader door de takes met een ster, sorteer kolommen door op de kop te klikken en spring direct naar de ruimte van een nummer in de bibliotheek:

[![Afspeellijsten](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

Om te horen wat het maakt, staan er voorbeeldnummers in **[examples](examples/)**, gemaakt met stijl-LoRA's
die in de app zijn getraind. Ze spelen af op die pagina, en de MP3's zijn te downloaden.

<a id="what-it-does"></a>
## Wat het doet

- **Een opname coveren.** Upload een nummer, transcribeer het één keer, bewerk de melodie en akkoorden, render.
  Of kies een nummer uit een van je corpora: de analyse heeft de partituur en de tekst al.
  Of een van je eigen takes (Opslaan → **Gebruiken als opname**), met de partituur en tekst, zonder extra opslagruimte.
  Een videobestand werkt ook: het geluid wordt als opname bewaard.
  De transcriptie wordt per opname bewaard, dus opnieuw renderen gaat meteen door naar de muziek.
- **Horen wat de opname zingt.** Een cover heeft een songtekst nodig. **Songtekst eruit halen** scheidt de zang af,
  luistert ernaar en legt de regels onder de delen van de partituur. Dat gebeurt op verzoek, niet
  elke keer. De zang wordt afgescheiden en de woorden worden gehoord op de GPU als de engine Demucs en Whisper heeft, anders op de CPU.
  Stel Yeufonic in om een extern LLM te gebruiken voor nog meer nauwkeurigheid.
- **Nummer uit een prompt.** Schrijf een partituurplan vanuit stijl en songtekst, lees het, repareer het, render het.
  Een nieuw plan kost seconden, dus een slechte melodie weggooien kost weinig.
- **Jam.** Probeer andere takes van een af nummer zonder de muziek te stoppen: verander de klank, sfeer, het tempo of de
  zanger, genereer korte rondes die de melodie en akkoorden behouden, en houd de ronde die je bevalt. Zie [Jam](#jam).
- **Dezelfde melodie, nieuwe woorden.** Verander de woorden van een take die je bevalt, laat **Deze melodie houden** aangevinkt,
  en de partituur wordt ermee gezongen als een nieuwe take met dezelfde seed. Een nieuw plan zou een nieuwe melodie zijn.
- **Of helemaal geen partituur.** De modus *Geen partituur* zingt de woorden zonder plan: YuE2 schrijft de melodie en de akkoorden terwijl
  het zingt, zoals de oorspronkelijke YuE deed, voor een nummer dat anders beweegt dan een gepland nummer.
- **Vocale harmonie.** YuE2 zingt één lijn. Kies harmoniestemmen voor de delen die je wilt (een terts hoger in de
  refreinen, bijvoorbeeld, en een sext lager), stel van elke stem het niveau in en waar hij van links naar rechts staat, en beluister een deel voordat
  je het houdt, en kies op een afgemaakte take precies de woorden die elke stem zingt. *Verdubbeling* is de leadzang dubbel opgenomen, zoals
  een tapekopie dat zou doen, en een deel kan de twee uit elkaar spreiden, leadzang links en verdubbeling rechts; de leadzang zelf kan
  zachter of harder worden gezet en naar links of rechts worden verschoven. Een nieuw nummer of een nieuwe cover krijgt ze bij het
  renderen; een afgemaakte take krijgt er een nieuwe take mee. Ze worden
  gezongen door de eigen stem van de take, of, bij een take in een opgenomen stem, door die van YuE2. Of schrijf de harmonie noot voor noot in
  de Harmonie-baan van de pianorol, op precies de woorden die je wilt. Elke harmoniestem kan een eigen stem zijn, voor een
  DAW. Zie *Vocale harmonie* in de handleiding.
- **Kies hoe avontuurlijk de akkoorden zijn.** YuE2 schrijft meestal één lus van vier akkoorden voor een heel
  nummer. De Harmonie-schuif, van Vertrouwd tot Daarbuiten, duwt de planner naar akkoorden die hij niet
  net heeft gebruikt, zonder de structuur van het nummer te breken.
- **Instrumentals.** Een derde modus: stijl en structuur erin, een nummer zonder zang eruit. Bouw de
  structuur deel voor deel op, geef elk deel een duur, of laat YuE2 beslissen. Wordt gebruikt in combinatie met
  de LoRA ar_lora_inst_v3abc_comfyui.safetensors van Mothersuperior. Of kies een opname, en de
  partituur wordt gespeeld, met alle delen, waarbij een gezongen melodie door een instrument wordt gespeeld.
- **Songteksten en stijlen opzetten met een LLM.** Zeg waar het nummer over gaat en kies een structuur voor **Songtekst schrijven**,
  of typ een kort idee in het vak Stijl en druk op **Stijl schrijven** om het uit te werken tot een rijke, gedetailleerde muzikale
  stijlprompt (subgenre, instrumenten, ritme, tempo, productie, sfeer en zang). Beide gebruiken Gemma 4 lokaal of het externe LLM
  dat je in Instellingen hebt ingesteld.
- **Kies de interpretatie.** Zes manieren om dezelfde partituur te renderen, van Strak tot Breed, en
  **Variaties** rendert één take in de andere, zodat je ze op het gehoor kunt vergelijken.
- **Kies de stem.** Chips stellen vrouw, man of duet in en een stemkarakter. YuE2 heeft geen zang-
  parameter, dus de chips schrijven in de stijltekst, en de take onthoudt de keuze.
- **Een take fijnafstemmen.** Een paneel **Geavanceerd** in de editor stelt per take de toonsoort en het tempo in waarnaar
  het plan wordt verplaatst, de diffusiestappen van de render, de akkoordgewoonten van de planner, en de luidheid en
  fade van het afgewerkte bestand. **Standaardwaarden herstellen** zet ze terug.
- **Een LoRA trainen op je eigen nummers.** Bereid een corpus voor uit een map met nummers, van één artiest,
  in één genre of van een paar vergelijkbare artiesten, en train er een stijl-LoRA op. Die werkt het best in een
  nummer uit een prompt, waar de LoRA de melodie schrijft. Zie hieronder "Een LoRA trainen".
- **Een take zingen in een opgenomen stem.** Train een stem op opnames van iemand die zingt — jijzelf, gezongen in de
  ingebouwde recorder, of de zanger van een corpus — en een take die hem gebruikt wordt zoals gewoonlijk gerenderd, waarna de zang
  wordt afgescheiden en in die stem opnieuw wordt gezongen over de rest. Optioneel: het draait in een eigen container (zie hieronder "Opgenomen
  stemmen").
- **Elke stap van de training van een LoRA horen.** Een trainingsrun bewaart elke 50 stappen een checkpoint.
  **Checkpoints** rendert hetzelfde nummer één keer op elk daarvan, met één seed, als takes die genoemd zijn naar
  hun stap. Elk heeft zijn eigen smaak in melodie en structuur, terwijl de stijl en klank waarop
  de LoRA is getraind behouden blijven.
- **Steunen op een stijl-LoRA.** Zet getrainde bestanden van anderen in `models/loras/` en kies er een
  uit een lijst, met aparte sterktes voor de partituur en de klank. Zie hieronder "Stijl-LoRA's".
- **De partituur op drie manieren lezen.** Uitvouwen opent een editor op volle grootte, met zoeken en vervangen voor akkoorden
  ernaast, en daaronder drie weergaven: een akkoordenschema, echte notenbalknotatie, en de songtekst met de akkoorden van elk
  deel. Akkoordsymbolen staan tussen dubbele aanhalingstekens. Verbeter er een overal met zoeken en
  vervangen, of bewerk elk afzonderlijk akkoord met de hand in de partituur.
- **Een plan beluisteren en exporteren.** Het tabblad **Notatie** van het partituurvenster speelt het plan zoals je het
  hebt bewerkt, met de huidige noot gemarkeerd en elke lijn gespeeld op een instrument dat de stijl
  noemt — een gitaar, een piano, strijkers, een synth — en drums als de stijl erom vraagt. **MIDI
  downloaden** slaat de partituur op voor een DAW, één track per partij: de zang- en instrumentlijnen, de
  akkoorden met hun bas, en drums als de stijl erom vraagt, elk met zijn General MIDI-instrument.
- **Een eigen melodie opnemen.** Zing of neurie in een microfoon (met optionele autotune), of speel een
  melodie op een instrument zoals een gitaar in een audio-interface, met een metronoom, aftellen en
  monitoring via de koptelefoon (gebruik voor de minste vertraging liever de eigen zero-latency monitoring van je
  audio-interface). **Uitwerken tot volledig nummer** laat YuE2 een heel nummer schrijven rond die paar maten,
  met jouw melodie in elk refrein, gezongen door de stem die je kiest, met woorden die je zelf schrijft of laat opzetten.
- **MIDI-import en beluisteren.** Sleep een Standard MIDI-bestand (`.mid`, `.midi`) naar de modus Cover
  om verschillende, vaak verrassende takes van originele melodieën te maken. De app deelt de tracks op in
  zangmelodie, begeleiding en akkoorden, haalt ingesloten songteksten eruit, en biedt beluisteren in hoge kwaliteit
  via FluidSynth en meegeleverde General MIDI-SoundFonts (`.sf2`).
- **Stems.** Haal zang, drums, bas, overige en optioneel gitaar en piano eruit, op de GPU in de
  wachtrij van de engine als die Demucs heeft, anders op de CPU. Of splits in alleen de zang en de
  instrumenten, voor een begeleidingstrack.
  Download ze los of als zip.
- **Ruimtes.** Houd takes gescheiden per project: een ruimte per nummer, per album of voor schetsen. Maak
  ruimtes aan, hernoem en verwijder ze, en verplaats een take van de ene naar de andere.
- **Samplingwaarden als getal.** Variatie van het plan en de Interpretatie stellen de sampling van het model voor je in; Geavanceerd+ →
  Sampling laat temperature, top_p, top_k en repetition_penalty met de hand instellen voor elk van beide stadia, één waarde tegelijk.
- **Notities bij takes.** Houd een paar eigen woorden bij elke take bij: waarvoor hij is, welk deel je houdt, wat eruit moet. De
  zoekfunctie vindt takes op hun notities, en het receptbestand van een take bevat zijn notitie.
- **Het recept van een take als bestand.** Sla de woorden, partituur, seeds en instellingen van een take op als een klein bestand, los of naast
  de audio en, bij een cover, de opname, en importeer het als dezelfde take op elk van beide engines: om een recept te bewaren, of
  om het te delen met een andere Yeufonic-gebruiker. Een cover die met zijn opname is opgeslagen komt compleet aan, gekoppeld aan die opname,
  en de vocale harmonie van een take komt mee.
- **Een take opslaan als video.** Een take met een afbeelding kan worden opgeslagen als MP4 die de afbeelding toont gedurende de lengte
  van het nummer, die berichtenapps zoals WhatsApp als video versturen en afspelen in plaats van als bestand.
- **Een take opslaan voor een DAW.** Eén zip met de take als 24-bit WAV, de stems, de partituur als MIDI en ABC, een
  akkoordenschema met tempo en toonsoort, en het recept, om verder te werken in een DAW.
- **Beat-getrackte kliktrack (C).** Zet **C** naast de speler aan of uit (of druk op **C**) om een live woodblock-klik te horen
  die de echte timing van de take volgt (eerste tellen geaccentueerd), of vink **Kliktrack meesturen** aan bij **Opslaan** om een
  vanaf 0:00 uitgelijnde MP3 met je download mee te sturen (samen met FLAC, WAV, MP3 of Video in één zip, direct toegevoegd aan de
  zip van **Voor een DAW**, of los opgeslagen als er geen formaat is gekozen). Draait
  op de CPU met Beat This! (MIT), lost 2× / ½× tempo-ambiguïteit op aan de hand van de `Q:`-kop van de partituur wanneer die aanwezig is,
  en bewaart de beats in de cache naast de audio. Pas het niveau aan (20%–200%) onder **Instellingen → Audio, takes & stems**.
- **Meer proberen, en Vergelijken.** Render een take opnieuw als een reeks nieuwe seeds, of met andere planner-
  sterktes van de LoRA, en speel dan de aangevinkte tegen elkaar af vanaf hetzelfde punt in het nummer, met
  gelijkgetrokken luidheid en optioneel blind luisteren.
- **Takes bewaard in de take waar ze uit voortkwamen.** De takes die Variaties, Meer proberen en Checkpoints
  maken, worden bewaard in de take waaruit ze zijn gemaakt, zodat een ruimte nummers toont in plaats van elke
  render van elk nummer. Een knop die op de kaart verschijnt zodra de take er een bevat, opent ze in een
  paneel eronder, waar elk een take is zoals alle andere en eruit gehaald kan worden om op zichzelf te staan.
- **Een afbeelding voor elke take.** Elke nieuwe take krijgt een afbeelding van het nummer, getoond achter de kaart van de take,
  boven in het takepaneel en achter de editor (op deze pc getekend wacht hij tot het nummer klaar is, dus hij houdt het nooit
  op): een beschrijving wordt gemaakt uit de titel, stijl en openingswoorden, zonder LLM, waarna
  FLUX.2 klein, FLUX 3 klein of FIBO 2.0 hem in een paar seconden op deze pc tekent (installatieopties of hulpcommando's; FLUX.2 klein 9B en
  ComfyUI FLUX 3 klein kunnen met de hand worden toegevoegd met stapsgewijze instructies in de handleiding), of het beeldmodel van het externe LLM dat doet, en de achtergrond wordt eruit gehaald. De knop **Afbeelding** van de editor maakt een nieuwe of gaat terug
  naar de gewone achtergrond. Zonder een van beide manieren om te tekenen zijn er geen afbeeldingen.
- **De Artworkstudio (A).** Geef vorm aan de afbeelding van een take: een begeleide prompt (de standaardstijl of je eigen, de titel,
  stijl en woorden om uit te putten, een titel die het model zelf belettert, slijtage van de hoes) of je eigen prompt, verstuurd zoals geschreven; tekst
  over de afbeelding (een titel, een artiestenregel en meer), met lettertypen, kleuren, een hoesrand en plaatsen door te slepen,
  bewerkbaar na het opslaan en bruikbaar op de andere takes van een ruimte; de promptschrijver, beeldgenerator en
  seed voor deze afbeelding; de hoes uploaden of downloaden, met of zonder tekst. Eerdere afbeeldingen blijven bewaard onder
  **Eerdere hoezen**, tot twaalf, om te bekijken en terug te halen, met tekst en al. Een FLAC of MP3 die vanuit de take is opgeslagen
  bevat de hoes en de artiest.
- **Een bibliotheek.** Elke take bewaart zijn partituur, stijl, songtekst, seed en instellingen, zodat hij
  gereproduceerd, herwerkt, van een ster voorzien of verwijderd kan worden. Zoek op titel, stijl, songtekst of LoRA, in één ruimte of
  in allemaal. Vink meerdere kaarten aan en één knop wist ze allemaal. Losse toetsen werken op de gekozen take:
  mastering, bewerken, details, normaliseren, Variaties, Meer proberen, ster en verwijderen.
- **Een speler die in elke weergave blijft.** Een echte golfvorm waarop je klikt om te springen, vorige en volgende door
  de bibliotheek (of de rondes in de Roll-geschiedenis in Jam), sprongen van tien seconden, herhalen, A–B-lus, snelheid en volume, en een fade-out voor een take die abrupt eindigt (te horen tijdens het afspelen, weggeschreven in een opgeslagen bestand), met sneltoetsen. De speler onderaan blijft zichtbaar en speelt ononderbroken door als je Jam of de editor opent of sluit, en klikken op de spelende titel linksonder (die pulseert terwijl er audio speelt) springt altijd direct naar de take die op dat moment speelt — of opent de Jam-pagina weer als er een Jam-ronde speelt. De knoppen **C**, **J** en **A** ernaast zetten de beat-getrackte kliktrack aan of uit of openen de gekozen take in Jam of de Artworkstudio, en lichten op wanneer de klik actief is of wanneer de take Jam-rondes of een afbeelding heeft.
- **Afspeellijsten en favoriete nummers.** Groepeer takes in eigen afspeellijsten en blader door je nummers met een ster in een
  eigen weergave. Sorteer op titel, duur of datum van toevoegen, klik op een titel om direct naar de
  ruimte ervan in de bibliotheek te springen, en speel nummers direct af met bedieningsknoppen die over de afbeelding verschijnen.
- **Audiovisualisatie en songtekstweergave.** Een uitklapbare visualisatie toont frequentiebalken in realtime,
  een golfvormscope of cirkelvormige frequentieweergaven naast een scrollbare songtekstweergave,
  met instelbare kleurthema's — of het Yeufonic-logo zelf, dat ademt met de muziek. **Geen**
  toont alleen de afbeelding van de take, stilstaand, voor een computer waarvoor de bewegende scènes te veel zijn.
- **Gemeld als er een nieuwere versie is.** Elke vier uur vraagt de app aan de eigen website of er een nieuwere release
  bestaat — één verzoek, verder verlaat niets de computer. Als er een is, bieden een rustig pilletje naast het
  versienummer en **Zoeken naar updates** in het menu het installatieprogramma aan (Windows) of de twee commando's
  die een Docker-kopie bijwerken. Beide kunnen in Instellingen worden uitgezet.

<a id="jam"></a>
## Jam

Jam is om andere takes uit te proberen van een nummer dat je al hebt, zonder de muziek te stoppen. Open het vanuit een take (**Jam** in
het takepaneel, of **J**), en die take is de **Seed**. Jam deelt de speler onderaan — Jam openen of sluiten onderbreekt het afspelen nooit, en klikken op de pulserende titel van een spelende ronde linksonder brengt je van overal in de app direct terug naar de Jam-pagina. Verander de klank (genres, instrumenten, productie en ritme,
elk met een eigen sterkte, of een opgeslagen stijl of een LoRA), de sfeer op een vlak van Donker tot Helder en Kalm tot Energiek, het
tempo, de zanger (met een knop **Songtekst** in de rij Zang voor woordaanpassingen per ronde, of **Songtekst schrijven** voor nieuwe woorden), en druk op **Roll**, of op de dobbelsteen ernaast voor een nieuwe seed met alle instellingen behouden. Een korte ronde behoudt de melodie en akkoorden van het nummer en speelt ze met de nieuwe
klank, en schakelt over terwijl de vorige in een lus speelt. **Plan & Roll** schrijft in plaats daarvan een nieuw arrangement, voor een verandering die groter is dan
de klank. **Sync** in de **Roll-geschiedenis** (standaard aan zodra er twee tracks zijn) schakelt onmiddellijk tussen de Seed en elke ronde op precies hetzelfde punt in het afspelen (met de knop **Afspelen** van elke kaart, de knoppen **Vorige / Volgende** van de speler, **Shift+Links / Shift+Rechts**, of **0** voor de Seed, **1–9** voor **Ronde #1–#9** en **Shift+0–9** voor **Ronde #10–#19** — en combineer het met de **A–B**-lus van de speler om één enkel deel te vergelijken). Klik op een ronde om de volgende erop te bouwen, open er een in de editor om hem bij te werken tot een eigen take, en render de ronde die je bevalt als een volledig nummer in je ruimte:

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

De [handleiding](app/static/guides/nl-NL.md#jam-jam) heeft de details.

<a id="music-videos"></a>
## Muziekvideo’s

Maak van een take een muziekvideo. Zeg wie er zingt, kies een look, en de app schrijft een verhaal bij het nummer,
tekent de scènes en filmt ze shot voor shot, met de lippen van de zanger die de woorden volgen. Je kunt het verhaal
lezen, elke scène bekijken voordat er iets wordt gefilmd, en één shot opnieuw maken zonder de rest over te doen.
Voorbeelden staan op **[yeufonic.com/videos](https://yeufonic.com/videos/)** en op [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M).

Je hebt de ComfyUI-engine en een NVIDIA-videokaart nodig, op Windows, Linux of Docker, en ongeveer 60 GB vrije
schijfruimte. Het is getest op een RTX 4070 Ti SUPER met 16 GB videogeheugen, in een pc met 64 GB RAM. Het videomodel
is groter dan het geheugen van die kaart, dus ComfyUI houdt een deel ervan in het RAM van de pc. Kleinere kaarten
kunnen het ook, maar veel langzamer: een gebruiker heeft video's van hele nummers gemaakt op een RTX 4060 met 8 GB, in
een pc met 32 GB RAM. Als ruwe richtlijn duurt een video voor een nummer van 3 minuten ongeveer 30 tot 40 minuten op
de kaart met 16 GB, terwijl die met 8 GB ongeveer 30 minuten per minuut muziek nodig had.

Het videomodel, LTX-2.5 van Lightricks, is een optionele download van 40 GB die het installatieprogramma toevoegt:
vink op Windows **Music videos (LTX-2.5)** aan, kies het op Linux in `yeufonic setup`, of voer met Docker
`sh scripts/fetch-models.sh --videos` uit. De handleiding legt dat en een eerste video stap voor stap uit:
[Muziekvideo’s](app/static/guides/nl-NL.md#muziekvideos-music-videos).

<a id="style-loras"></a>
## Stijl-LoRA's

Een LoRA is een klein bestand dat YuE2 naar een klank toe stuurt: een genre, een traditie, een productiestijl.
Zet er een in `models/loras/` en druk op **Opnieuw inlezen**, of gebruik **Installeren**, en hij verschijnt in de lijst **Stijl-LoRA**
in de klankinstellingen van de editor, in alle drie de modi. **Downloaden** geeft er een aan iemand
anders. Hier staat hij in de editor, gekozen, met zijn sterktes en zijn triggerwoord in de stijl:

[![Stijl-LoRA](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

Meestal zijn dit bestanden die anderen hebben gepubliceerd, bijvoorbeeld op Hugging Face, en
de taak van de app is ze bruikbaar te maken zonder dat je hoeft te weten hoe ze in elkaar zitten:

- **Twee sterktes, omdat een LoRA twee helften heeft.** *Planner* bepaalt wat er gespeeld wordt: het partituur-
  plan — vorm, harmonie, frasering — en daarna de muziek die een render ervan schrijft. *Klank* bepaalt de audio. Bij een bestand dat
  maar één helft bevat, is de andere sterkte grijs, en een bestand dat deze engine niet kan laden wordt
  als zodanig in de lijst genoemd, in plaats van stilletjes te mislukken in een render.
- **Het triggerwoord wordt voor je geregeld.** De meeste van deze bestanden doen heel weinig tenzij de stijltekst
  begint met het woord waarop ze getraind zijn. Een LoRA kiezen zet zijn trigger vooraan in de
  Stijl, wisselen vervangt hem, en Geen haalt hem weg.
- **Elk zegt wat het is.** De lijst is gegroepeerd per uitgever, en elk item heeft de eigen
  beschrijving van de auteur en voorgestelde sterktes, bij de optie en in een tooltip. Een eigen LoRA
  krijgt hetzelfde door er een `.txt` naast te zetten: op de eerste regel de naam, een regel `Trigger:`, en dan de
  beschrijving.

De [handleiding](app/static/guides/nl-NL.md#stijl-loras-style-loras) heeft de details, met links naar LoRA's van derden
die je in Yeufonic kunt importeren.

<a id="recorded-voices"></a>
## Opgenomen stemmen

Een opgenomen stem is de stem van een zanger, getraind op opnames waarin die zingt: jijzelf, of de zanger van een corpus. Open
**Stemmen** in het menu om er een te maken, en kies hem dan in het veld **Opgenomen stem** van de editor, in alle drie de modi. Een
take die hem gebruikt wordt zoals gewoonlijk gerenderd; daarna wordt de zang van de begeleiding gescheiden, opnieuw gezongen in de stem en
weer teruggemixt. Hier is een stem van iemands eigen opnames, getraind, met de instellingen en waar hij van leerde:

[![Opgenomen stemmen](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

Het is optioneel. Met Docker draait het in een eigen container naast de engine:

```sh
sh scripts/fetch-models.sh --voice      # about 1.1 GB into models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **Je eigen stem, of de zanger van een corpus.** **Nieuwe stem** maakt een stem van opnames of een die getraind wordt op de
  nummers van een corpus. Een stem van opnames verzamelt ze op zijn pagina: **Opnemen…** opent de ingebouwde recorder en voegt
  elke take toe terwijl hij gezongen wordt, nooit met autotune; **Uploaden…** neemt audiobestanden; **Uit de bibliotheek…** voegt opnames toe
  die je al hebt, zoals zang die je voor een cover hebt opgenomen, zonder ze te kopiëren. Ongeveer tien minuten zang
  over je hele bereik is ruim voldoende, en de pagina telt mee.
- **Alleen wat gescheiden moet worden, wordt gescheiden.** Elke opname zegt of het een stem alleen is of een nummer met
  begeleiding. Een stem alleen, zoals een die in de recorder is gezongen, wordt gebruikt zoals hij is, wat sneller gaat en een
  schonere stem geeft; een nummer wordt eerst gescheiden met BS-Roformer.
- **Instellingen die bij de stem horen, en bij de take.** **Octaaf** verplaatst de stem omhoog of omlaag voor een zanger wiens
  bereik ver van dat van de take ligt, **Zangniveau** en **Instrumentniveau** stellen de balans van de remix in, en
  **Gelijkenis** hoe dicht hij bij de eigen klanken van de zanger blijft (hoger klinkt meer als die zanger, en kan bewerkter
  klinken; bij 100% kunnen woorden die de zanger nooit heeft horen zingen verminkt uitkomen, en een regel eronder meldt dat).
  **Staartgate** laat zachte galmstaarten en overspraak aan het eind van frases zacht wegvallen, **Stemdrempel** bepaalt hoe zeker de toonhoogte-
  tracker moet zijn voordat hij een frame als noot met toonhoogte zingt, en **Toonhoogtegrens** markeert frequenties onder de
  laagste noot van de zanger als stemloos — **Staartgate** (*Stevig* / *Strak*) en **Stemdrempel** (*Strikt* / *Zeer strikt*) verhogen haalt
  lage, kreunende artefacten aan het eind van gezongen regels weg. Het zijn de standaardwaarden van de stem op zijn pagina; zowel de editor als
  **Jam** tonen alle dertien instellingen onder de gekozen stem om voor één take te wijzigen, en een takebestand bevat ze.
- **Beluister hem voordat de take gemaakt wordt.** **Formant** maakt de stem groter en dieper of kleiner en helderder, met
  dezelfde toonhoogte, en **Mengverhouding** mengt hem met de gerenderde zang waaruit hij is gemaakt. In de editor opent **Instellingen** naast de
  gekozen stem dit allemaal, en **Beluisteren** speelt de stem die een korte lus zingt, van een man of een vrouw, gemaakt
  met Yeufonic, steeds opnieuw terwijl de instellingen veranderen. **Opslaan als nieuwe stem…** bewaart wat je hoort als een eigen
  stem, die het model deelt. Docker-installaties bouwen de stemdienst hiervoor opnieuw (`docker compose up -d --build`).
  Eigen lussen komen bij die twee: een korte opname van één stem die alleen en droog zingt, 15 tot 30 seconden, in de map
  `voice-loops` van de bibliotheek gezet (hier `data/voice-loops`; in de Windows-installatie in de map `data` daarvan, tenzij
  `data_dir` een andere noemt), wordt op bestandsnaam getoond (FLAC, WAV, MP3, M4A, OGG of Opus).
- **De training wacht op zijn beurt op de GPU**, net als die van een LoRA, en toont de voortgang in het taakpilletje. Instellingen →
  *Stemtraining* bepaalt van hoeveel zang een stem leert, in hoeveel rondes en met welke trainerarchitectuur (**RefineGAN**
  als standaard, waarbij om bevestiging wordt gevraagd voordat de gewichten worden gedownload als die bij de installatie zijn overgeslagen, of **HiFi-GAN**); de batchgrootte volgt het geheugen
  van de GPU. **Stem downloaden** slaat een getrainde stem op om aan iemand te geven, en **Stem importeren…** voegt er een toe, of een RVC-/Applio-
  model van elders (de zip, of de `.pth` en `.index` samen gekozen). Een stem die zonder index is geïmporteerd
  kan die later krijgen met **Index toevoegen…**, want Gelijkenis maakt er gebruik van.
- **Kant-en-klare stemmen.** Voorbeelden van AI-stemmen, RVC-modellen van anderen, zijn te vinden op sites zoals
  [voice-models.com](https://voice-models.com/). **Stem importeren…** neemt de zip zoals hij gedownload wordt.

Het resultaat is omgezette zang over een afgescheiden begeleiding, dus het klinkt niet zo naadloos als zang die YuE2
zelf zong; schone, droge opnames geven de schoonste stem. In de Windows-installatie is het een onderdeel van het installatieprogramma,
**Recorded voices**, in plaats van een container, en op een Mac een optie van de setup (`setup.sh --voices`), waar een
stem traint en zingt op de GPU van de Mac.

<a id="training-a-lora"></a>
## Een LoRA trainen

Open **Corpora** in het menu. De app bereidt een **corpus** voor: een map met nummers. Meestal is dat
een artiest of genre dat je wilt gebruiken om je LoRA te trainen. Van elk nummer wordt de zang
afgescheiden, worden toonsoort, tempo en delen gevonden en wordt een opzet van de songtekst gemaakt. Daarna exporteer je het als
trainingsset en train je er een stijl-LoRA op. **Alles uitvoeren** doet de drie na elkaar, voor
een groot corpus waar je liever niet op wacht. De training bezet de GPU tot hij klaar is, en de
LoRA verschijnt in de lijst Stijl-LoRA, met een stijlchip voor elk nummer waarvan hij leerde. De training
slaat ook elke 50 stappen een checkpoint op, ingeklapt onder de LoRA in de lijst, en het formulier **Bewerken** van een corpus
toont ze run voor run, met hun grootte, om de checkpoints te verwijderen die je niet nodig hebt. Elk geeft een eigen
kijk op de stijl. Met de LoRA gekozen maakt **Checkpoints** naast **LoRA verwijderen** wat het
paneel zou maken één keer op elk daarvan, met één seed, zodat je ze op het gehoor kunt vergelijken. Om
ruimte te besparen kan **Trainingscheckpoints** in Instellingen ze verwijderen als de training klaar is. Om een LoRA te delen, druk je op **Downloaden** onder de keuzelijst: de zip bevat
de chips, en de ander voegt hem toe met **Installeren**.

Je corpora, één corpus per artiest of genre:

[![Corpora](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

Eén corpus, geanalyseerd, geëxporteerd en getraind, met de toonsoort en het tempo van elk nummer:

[![Een corpus](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

Hij doet het meest in een nummer uit een prompt, waar de LoRA de melodie schrijft. Meestal werkt hij het best met Planner en Klank tot
ongeveer 0,70, maar experimenteer om het beste punt te vinden en sla ze op als standaard voor de LoRA. In een cover bepaalt je opname de melodie, dus
kun je Klank dichter bij 0,50 houden. De [handleiding](app/static/guides/nl-NL.md#corpora-en-een-lora-trainen-corpora-and-training-a-lora) loopt
er stap voor stap doorheen.

Elk geanalyseerd nummer in je corpora is klaar om te coveren: kies het uit de lijst met opnames, kies een
LoRA en render, zonder te wachten op transcriptie of het eruit halen van de songtekst. De stijl wordt ingevuld met
die waarmee het nummer is geleerd. Zie
[Een nummer uit een corpus coveren](app/static/guides/nl-NL.md#een-cover-maken-van-een-nummer-uit-een-corpus-covering-a-song-from-a-corpus).

Trainen met het aanbevolen model in volle kwaliteit (BF16) heeft ongeveer 12,5 GB GPU-geheugen nodig, het meeste
daarvan terwijl de nummers worden voorbereid (het geheugenzuinige INT8-model traint met ongeveer 6 GB), en het venster Trainen
waarschuwt als er minder vrij is.

Hoeveel stappen een run traint, en hoeveel hij kan leren, kan worden aangepast: zie
[Omgevingsvariabelen](#training).

Het staat standaard aan. `TRAINING_ENABLED: "0"` op de app haalt het weg, en `WITH_TRAINER=0` laat
de trainer weg uit het engine-image.

<a id="on-windows-without-docker"></a>
## Op Windows, zonder Docker

Een klein installatieprogramma installeert Yeufonic native op Windows.
Het heeft geen Docker, geen WSL en geen beheerdersrechten nodig. Een nieuwer installatieprogramma werkt een bestaande
installatie automatisch bij, en het opnieuw uitvoeren is ook hoe je de modelgrootte wijzigt (hieronder).

**Je hebt nodig:**

- Windows 10 22H2 of Windows 11, 64-bit.
- Een NVIDIA-videokaart, RTX 30-serie of nieuwer, met een recent stuurprogramma. 12 GB videogeheugen wordt
  aanbevolen, en 8 GB werkt voor het maken van nummers. Kies met 6 GB of minder een kleiner model: de low-VRAM-modus van ComfyUI,
  of de grootte Compact of Low-VRAM van yue2.cpp, die op een kaart van 4 GB draait (zie
  [Een modelgrootte kiezen](#choosing-a-model-size)). Een LoRA trainen kan
  meer VRAM vragen: ongeveer 12,5 GB vrij terwijl de nummers worden voorbereid, dus 16 GB is het praktische minimum
  met het aanbevolen BF16-model. Een kaart van 8 GB kan worden gebruikt voor training als bij de installatie het INT8-model
  wordt gekozen. AMD- en Intel-graphics worden niet ondersteund.
- 16 GB RAM en ongeveer 30 GB vrije schijfruimte, meer naarmate je bibliotheek groeit.
- Een internetverbinding voor ongeveer 27 GB aan downloads (23 GB met het kleinere geheugenzuinige model, zie
  [Een modelgrootte kiezen](#choosing-a-model-size)), het meeste daarvan de modellen. Het partituurvoorbeeld
  haalt zijn eigen nootsamples op terwijl ze gespeeld worden, ongeveer 7 MB per instrument.

Het installatieprogramma controleert dit allemaal voordat het iets downloadt.

**Installeren:**

| | |
|---|---|
| [![Welkom: de videokaart en de voorwaarden](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Setup: de engine, de modelgrootte en de add-ons](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Installatie: voortgang en het logboek van de setup](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![Klaar](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **Download** `Yeufonic-Setup-<version>.exe` uit de
   [nieuwste release](https://github.com/yeufonic/yeufonic/releases/latest).
2. **Voer het uit.** Het installatieprogramma is nog niet ondertekend, dus Windows zegt misschien *Uw pc is beveiligd door Windows*.
   Kies *Meer informatie* en dan *Toch uitvoeren*.
3. **Kies je opties.** Het installatieprogramma opent op **Welcome**, dat je videokaart noemt en er een
   engine en modelgrootte voor aanbeveelt. Daarna:
   - Accepteer de voorwaarden en druk op **Next** voor **Setup**.
   - Kies de **engine**: *ComfyUI* (de standaard) doet alles, LoRA-training inbegrepen; *yue2.cpp*
     is kleiner, voor videokaarten met minder geheugen, en traint geen LoRA's (de Corpora daarvan tonen de geïnstalleerde
     LoRA's, om te importeren, door te bladeren en te verwijderen).
     [Een engine kiezen](#choosing-an-engine) legt uit hoe je beslist. Om later te wisselen, voer je het installatieprogramma
     opnieuw uit en kies je de andere: je bibliotheek, instellingen en LoRA's blijven bewaard.
   - Kies de **YuE2-modelgrootte**: *Full quality* (de standaard, en wat we aanbevelen) of *Low
     memory*, een kleiner model voor videokaarten met weinig videogeheugen. Om later van gedachten te veranderen,
     voer je het installatieprogramma opnieuw uit en kies je op deze pagina de andere; het downloadt de nieuwe en bewaart de
     oude, zodat terugwisselen niets downloadt. ComfyUI heeft ook *Low-VRAM mode*, voor kaarten van 6 tot 8 GB.
     Met yue2.cpp is dezelfde keuze die van de eigen groottes van yue2.cpp: *Standard* (Q8), standaard aangevinkt,
     *Full quality* (BF16, 7,2 GB, ongeveer twee keer zoveel videogeheugen), en twee voor kleinere kaarten, *Compact* (Q6)
     en *Low-VRAM* (Q5), die kortere nummers aankunnen. [Een modelgrootte kiezen](#choosing-a-model-size) legt uit hoe je beslist.
   - Kies of je **Lyric drafts (Gemma 4)** meeneemt. Laat het weg als je een
     extern LLM gaat instellen; dat scheelt een download van 8 GB (6 GB met yue2.cpp).
   - Kies of je **FLUX.2 [klein]** meeneemt, standaard niet aangevinkt. Het tekent een
     afbeelding van elke take op deze pc, ongeveer 8 GB om te downloaden. Laat het weg als je externe LLM ze kan
     tekenen (Gemini kan dat), of als je geen afbeeldingen wilt.
   - Kies of je **FIBO 2.0 (take pictures)** meeneemt, standaard niet aangevinkt: fotografische
     take-afbeeldingen met de turbo-add-on (alleen ComfyUI, kaart van 16 GB aanbevolen, CC BY-NC 4.0,
     alleen niet-commercieel gebruik, ongeveer 15,6 GB om te downloaden).
   - Kies of je **Style LoRAs** meeneemt, standaard niet aangevinkt: 41 stijl-LoRA's van hun
     makers (chanson, canzone, Bulgaarse stemmen, qawwali, militante reggae, J-pop, dreampop, oldschool
     hiphop, Arabische instrumentale muziek, Arabische maqamrock en 16 conceptschuiven), elk met zijn triggerwoord en voorgestelde sterktes, 4,2 GB om te
     downloaden. Ze vallen onder CC BY-NC 4.0; [hun repository](https://huggingface.co/pshields/yue2-style-loras)
     vermeldt elke maker.
   - Kies of je **Music videos (LTX-2.5)** meeneemt, standaard niet aangevinkt: het model dat
     [muziekvideo’s](#music-videos) filmt (alleen ComfyUI, LTX-2.x Community License, ongeveer 40 GB
     om te downloaden). Vink je het aan, dan worden ook Gemma en FLUX.2 klein aangevinkt, die het
     verhaal schrijven en de scènes tekenen.
   - Kies of je **Recorded voices** meeneemt, standaard aangevinkt: train de stem van een zanger op
     opnames, je eigen of de nummers van een corpus, en laat een take daarin zingen (zie [Opgenomen stemmen](#recorded-voices)).
     Ongeveer 4 GB om te downloaden; vink het uit als je het niet gaat gebruiken.
   - Houd of wijzig de map. De standaard is `%LOCALAPPDATA%\Programs\Yeufonic`. Bij elk onderdeel staat of het
     al geïnstalleerd is, en onderaan de pagina wat er gedownload wordt.
4. **Wacht op de setup.** **Install Now** voert de setup uit in het venster van het installatieprogramma, met de voortgang en,
   onder **Show install log**, alles wat het doet: het controleert de pc, downloadt daarna elk onderdeel bij de eigen
   uitgever en controleert het met de gepubliceerde checksum. Als een download afbreekt, voer het installatieprogramma dan opnieuw uit:
   het gaat verder waar het stopte. **Cancel** stopt alles.
5. **Start Yeufonic** vanaf de pagina **Done** (vink *Launch Yeufonic when I click Finish* aan), het Startmenu of het bureaublad. Het opent binnen
   een paar seconden in een eigen venster, terwijl de engine verder opstart. Het pictogram staat bij de klok: klik erop om
   het venster te openen, en klik er met rechts op om af te sluiten. Het venster sluiten laat Yeufonic daar doordraaien, zodat
   een render of training doorgaat. *Yeufonic (with console)* in het Startmenu start het met een
   venster dat onderweg verslag doet, voor als er iets onderzocht moet worden.

**Poorten en mappen:** een `settings.ini` in de installatiemap wijzigt ze. Maak hem aan met een
sectie `[yue2]` en alleen de regels die je nodig hebt, en start Yeufonic dan opnieuw:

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

`engine_args` voegt schakelaars toe aan het commando dat de engine (ComfyUI) start, voor als die zich op een bepaalde pc misdraagt;
de eigen `--help` ervan toont ze. Laat het weg tenzij je het nodig hebt. `cpp_engine_args` doet hetzelfde voor yue2.cpp, waarvan de
schakelaars anders zijn: een installatie die van ComfyUI is overgestapt houdt haar `engine_args` voor het terugwisselen, en yue2.cpp
ziet ze niet.

`unload_when_idle` bepaalt wanneer de engine wordt gevraagd het geheugen van de videokaart vrij te geven. `auto` (de standaard)
geeft het vrij na de afbeelding van een take, zodat FLUX.2 klein niet geladen blijft onder je nummers en andere programma's;
`1` geeft het ook vrij telkens als de engine geen werk meer heeft, ten koste van het opnieuw laden van het songmodel voor de
volgende take; `0` geeft het nooit vrij.

`data_dir` is waar de bibliotheek staat (standaard `data` in de installatiemap). `import_roots`
zijn de mappen waaruit een corpus gebouwd mag worden, gescheiden door komma's (standaard je gebruikersmap).
Het venster is de app-modus van je standaardbrowser als die er een heeft (Chrome, Edge, Brave of Vivaldi),
en anders die van Microsoft Edge, dat met Windows meekomt. Hoe dan ook gebruikt het een eigen profiel,
zodat niets van je surfgedrag erin terechtkomt. `window = browser` opent Yeufonic in plaats daarvan als gewoon tabblad in
je standaardbrowser.
Andere instellingen zijn omgevingsvariabelen: zie [Omgevingsvariabelen](#environment-variables).

**Bijwerken:** voer het nieuwere installatieprogramma uit. De app laat je weten wanneer er een is: het pilletje naast de versie downloadt
het voor je. Je bibliotheek, instellingen en modellen blijven bewaard, en alleen wat veranderd is wordt gedownload.

**De engine, modelgrootte of add-ons wijzigen:** voer het installatieprogramma opnieuw uit (het programma dat je hebt, of een nieuwer) en kies
anders op de pagina Setup.

**Verwijderen:** gebruik *Instellingen → Apps*. Het vraagt twee dingen:
- **Je bibliotheek bewaren?** Je nummers, takes, corpora en LoRA's. Ja, tenzij je anders kiest.
- **Ook de gedownloade modellen bewaren?** Het toont hun grootte. Nee, tenzij je anders kiest, zodat de
  ruimte vrijkomt.

Wat bewaard wordt blijft in de installatiemap, en een nieuwe installatie vindt het daar, zodat bewaarde modellen
niet opnieuw worden gedownload. Die map verwijderen haalt het weg.

**Als er iets misgaat:**
- **Logboeken:** de map `logs` in de installatiemap bevat `install.log`, `engine.log` en
  `app.log`, en met yue2.cpp `gemma.log` en `pictures.log` voor de add-ons.
- **Herstellen:** *Repair Yeufonic* in het Startmenu voert de setup opnieuw uit.
- **Tegelijk Docker:** een Docker-kopie van Yeufonic gebruikt dezelfde poorten en dezelfde GPU,
  dus stop de ene voordat je de andere start.

<a id="requirements"></a>
## Vereisten

- Op Windows of Linux wordt een NVIDIA-GPU met 12 GB VRAM of meer aanbevolen, met 16 GB systeem-RAM. Een kaart van 8 GB
  is het proberen waard: ComfyUI verplaatst wat niet past naar het systeem-RAM, dus het werkt nog steeds, al zijn
  kleinere kaarten meestal tragere chips en duren renders langer. Een LoRA lokaal trainen vraagt
  meer: met BF16 ongeveer 12,5 GB vrij VRAM terwijl de nummers worden voorbereid, dus 16 GB GPU-
  VRAM en 32 GB systeem-RAM is het praktische minimum (de engine zet de 11,5 GB YuE2-gewichten
  en datasetcaches klaar in het hoofdgeheugen; stel onder WSL2 `memory=32GB` in `.wslconfig` in). Een kaart van 8 GB
  kan worden gebruikt om LoRA's te trainen als je het INT8-model gebruikt. Hoe dan ook kun je altijd
  LoRA's gebruiken die elders zijn getraind. Deze cijfers gelden voor ComfyUI: voor een kaart met minder geheugen
  is de engine yue2.cpp de juiste keuze (zie [Een engine kiezen](#choosing-an-engine)); de grootte Low-VRAM daarvan
  draait op een kaart van 4 GB, met kortere nummers (zie [Een modelgrootte kiezen](#choosing-a-model-size)).
- Docker met de NVIDIA Container Toolkit, zodat containers de GPU kunnen zien.
- Een NVIDIA-stuurprogramma dat CUDA 13.0 ondersteunt: de bovenste regel van `nvidia-smi` zegt `CUDA Version: 13.0` of hoger.
  Zet met een ouder stuurprogramma `TORCH_CUDA=cu128` in `.env` voordat je de engine bouwt. Alles werkt daarmee,
  maar het geheugenzuinige model is veel trager (zie [Een modelgrootte kiezen](#choosing-a-model-size)). Dat geldt voor
  ComfyUI: de kant-en-klare images van yue2.cpp hebben CUDA 13.0 nodig.
- Ongeveer 30 GB schijfruimte met ComfyUI (minder met yue2.cpp), meer naarmate je bibliotheek groeit.
- Linux, of Windows met WSL2 of Docker Desktop. WSL2 is waarop dit gebouwd is; Windows met
  Docker Desktop heeft een paar instellingen nodig, hieronder. Op Windows heeft [het installatieprogramma](#on-windows-without-docker) dit allemaal niet nodig.
- Schermresolutie minimaal 1920x1080, al werkt Yeufonic het best met schermen met een hogere resolutie.
- De macOS-versie is getest op een Mac mini met een M4 en 24 GB RAM, en op een met een M4 Pro en 48 GB, die ongeveer twee keer zo snel rendert.

<a id="choosing-a-model-size"></a>
## Een modelgrootte kiezen

YuE2 is er voor ComfyUI in twee groottes (yue2.cpp heeft eigen groottes, beschreven in
[docs/ENGINES.md](docs/ENGINES.md)). Een installatie heeft er één van: **volle kwaliteit** (BF16, 7,8 GB), die
we aanbevelen, of **geheugenzuinig** (INT8, 4,0 GB), een kleinere kopie voor videokaarten met weinig video-
geheugen. Het Windows-installatieprogramma vraagt ernaar op de pagina Setup; met Docker haalt `sh scripts/fetch-models.sh`
volle kwaliteit op en `sh scripts/fetch-models.sh --int8` de geheugenzuinige; de app gebruikt welke er ook
in `models/checkpoints` staat, en meer kiezen is er niet. Staan beide bestanden er, dan gebruikt hij volle kwaliteit,
en `YUE2_CHECKPOINT=int8` in `.env` kiest de andere, zodat een Docker-installatie beide kan houden en wisselen (herstart
met `docker compose up -d`). Op Windows voer je om later te wisselen het installatieprogramma opnieuw uit en kies je anders
(de versie die je achterlaat blijft bewaard, zodat terugwisselen niets downloadt). De pagina Instellingen wisselt het niet, en **Over** zegt welke in gebruik is.

| | Volle kwaliteit (BF16) | Geheugenzuinig (INT8) |
|---|---|---|
| Download | 7,8 GB | 4,0 GB |
| Videogeheugen dat een render erbij vraagt | ongeveer 8 GB | ongeveer 5 GB |
| LoRA-training | ja (aanbevolen) | ja (met het INT8-model) |
| Klank | het model zoals uitgebracht | een gecomprimeerde kopie; bij ons luisteren klonk die goed, met en zonder de production polish-decoder |

**Wat je kunt verwachten.** We hebben één kort nummer getimed op één pc: een RTX 4070 Ti SUPER (16 GB) op een PCIe 3.0 x16-
verbinding met 64 GB RAM, met de engine van de Windows-installatie (CUDA 13.0). Om te zien wat kleinere kaarten zouden
doen, werd de rest van het kaartgeheugen vastgehouden zodat alleen de hoeveelheid hieronder vrij was. Dit zijn losse
runs, dus lees ze als vergelijking tussen de twee kolommen, niet als cijfers voor jouw pc.

| Videogeheugen vrij voor de engine | Volle kwaliteit: plan schrijven, dan renderen | Geheugenzuinig: plan schrijven, dan renderen |
|---|---|---|
| ruim (ongeveer 13 GB) | 10 s, dan 32 s | 10 s, dan 27 s |
| ongeveer 6 GB, een kaart van 8 GB met Windows actief | 10 s, dan 32 s | 10 s, dan 28 s |
| ongeveer 5 GB, een kaart van 6 GB | 182 s, dan 305 s | 10 s, dan 29 s |

- **Een kaart met 8 GB of meer** draaide het model in volle kwaliteit hier op volle snelheid. De engine verplaatst wat
  niet past naar het systeem-RAM, en een pc met ruim RAM doet dat goedkoop. Een pc met minder RAM, of
  trager RAM, kan eerder vertragen.
- **Rond 5 tot 6 GB vrij** werd het model in volle kwaliteit tien keer zo traag of meer, en het geheugenzuinige model
  niet. Daar is het voor.
- **De snelheid hangt af van de software rond het model.** Het geheugenzuinige model heeft PyTorch nodig dat gebouwd is voor
  CUDA 13.0, wat zowel de Windows-installatie als de Docker-engine gebruiken. Op een engine gebouwd voor CUDA 12.8
  (`TORCH_CUDA=cu128`, voor een ouder stuurprogramma) renderde het in een eerdere test op dezelfde kaart ongeveer vier keer trager dan volle kwaliteit,
  en **Over** meldt dat.
- **De LoRA's** (de instrumentale, de production polish-decoder en stijl-LoRA's) worden toegepast bovenop
  elk van beide modellen. Een stijl-LoRA en de polish-decoder draaiden zonder fouten op het geheugenzuinige model;
  hoe ze klinken hebben we niet vergeleken.

Ons advies: gebruik volle kwaliteit als je kaart de ruimte heeft, en probeer geheugenzuinig als renders traag zijn of
het geheugen opraakt.

**Kleinere kaarten.** Voor een kaart van 6 tot 8 GB heeft ComfyUI een **low-VRAM-modus**: het geheugenzuinige model met de schakelaar
`--lowvram` van ComfyUI, de modellen ontladen zodra de wachtrij leeg is, en stems gescheiden op de CPU. Kies hem op
de pagina Setup van het Windows-installatieprogramma, met `--low-vram` op Linux, of met `sh scripts/fetch-models.sh --low-vram`
voor Docker (`--no-low-vram` haalt hem weer weg). Daaronder gebruik je yue2.cpp, waarvan de groottes **Compact** (Q6) en **Low-VRAM** (Q5)
gemaakt zijn voor kaarten van 6 GB en 4 GB: ze kunnen kortere nummers aan, en een plan dat te lang voor ze is zegt hoeveel ervan
past. [docs/ENGINES.md](docs/ENGINES.md) heeft de details.

**Draait op kaarten van 4 GB.** Met de engine yue2.cpp en de grootte Low-VRAM (Q5) maakt Yeufonic nummers, covers en instrumentals op een kaart van 4 GB uit de RTX 30-serie of nieuwer: nummers tot ongeveer twee à drie minuten, geen LoRA-training, en songtekstopzetten en afbeeldingen van een extern LLM. We hebben het getest op een grotere kaart die op minder dan 3 GB vrij werd gehouden; reken erop dat een echte kaart van 4 GB trager is.

**Vergeleken met een Mac.** Dezelfde controles (een nummer van volle lengte, een instrumental en een cover van een opname van 3 minuten, met
dezelfde invoer en seed) op die pc en op een Mac mini met een M4 Pro (GPU met 20 kernen, 48 GB), elk met beide engines, als
veelvoud van realtime: boven 1 wordt de muziek sneller gemaakt dan ze speelt. Weer losse runs, dus lees ze als vergelijking.

| | RTX 4070 Ti SUPER, ComfyUI | RTX 4070 Ti SUPER, yue2.cpp | M4 Pro, ComfyUI | M4 Pro, yue2.cpp |
|---|---|---|---|---|
| Een nummer | 1,35x | 2,4x | 0,51x | 0,46x |
| Een instrumental | 0,86x | 1,0x | 0,43x | 0,53x |
| Een cover | 1,9x | 2,9x | 0,47x | 0,44x |

Een gewone M4 met 24 GB maakte het nummer met ongeveer 0,2x. [yeufonic.com/macos](https://yeufonic.com/macos/) heeft de rest.

<a id="choosing-an-engine"></a>
## Een engine kiezen

YuE2 draait op een van twee engines, gekozen bij het installeren. **ComfyUI** is de standaard en doet alles op
deze pagina. **yue2.cpp**, een kleinere native engine, is voor videokaarten met minder geheugen: hij maakt nummers,
covers en instrumentals, en schrijft met zijn add-ons songtekstopzetten en tekent take-afbeeldingen op je pc, maar hij
traint geen LoRA's. [docs/ENGINES.md](docs/ENGINES.md) heeft een tabel van wat elk
doet, hoe je kiest en hoe je wisselt: op de pagina Setup van het Windows-installatieprogramma, of met Docker
(`sh scripts/fetch-models.sh --cpp`).

<a id="quick-start"></a>
## Snel aan de slag

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # about 19 GB, and creates the folders below
# sh scripts/fetch-models.sh --int8   # the smaller low-memory model instead: see Choosing a model size
# sh scripts/fetch-models.sh --cpp    # the yue2.cpp engine instead (5.4 GB): see Choosing an engine
# sh scripts/fetch-models.sh --low-vram   # a 6 to 8 GB card: see Choosing a model size (with --cpp, yue2.cpp's Q5)
# sh scripts/fetch-models.sh --pictures   # also FLUX.2 klein (8.3 GB), to draw take pictures here
# sh scripts/fetch-models.sh --fibo       # also FIBO 2.0 (15.6 GB, ComfyUI only, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --loras      # also 41 style LoRAs by their authors (4.2 GB, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --videos     # ook het model voor muziekvideo's, LTX-2.5 (40 GB, alleen ComfyUI)
# sh scripts/fetch-models.sh --demos      # also the Starter Pack demo library (1.7 GB: takes, artwork, mastering, voice & LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # the Starter Pack again: brings back demo takes deleted or in Trash
docker compose up -d --build
```

Open daarna <http://localhost:8090>.

Met ComfyUI staat de eigen ComfyUI-pagina van de engine op <http://localhost:8189> (op Windows <http://localhost:8188>),
alleen op deze machine en zonder inloggen. Het is dezelfde engine en GPU die de app gebruikt: een taak die daar draait
verschijnt in de wachtrij van de app als afkomstig van buiten en houdt de eigen taken van de app op, en de geschiedenis toont
elke graaf die de app heeft gestuurd. De handleiding vertelt meer. Met yue2.cpp is hetzelfde adres de eigen testpagina van yue2.cpp.

<a id="build-options"></a>
### Build-opties

Deze vragen een nieuwe build in plaats van een instelling.

| Build-argument | Standaard | Wat het doet |
|---|---|---|
| `WITH_TRAINER` | `1` | op de dienst **engine**. Bouwt de LoRA-trainer in; `0` laat hem weg, en Corpora wordt verborgen. Zie hierboven "Een LoRA trainen" |
| `YUE2_TRAINER_REF` | vastgezette commit | welke commit van ComfyUI-YuE2-Trainer wordt gebruikt, als die is inbegrepen |
| `COMFYUI_REF` | vastgezette commit | van welke commit van ComfyUI de engine wordt gebouwd. Zie CONTRIBUTING voor hoe ver die is afgedreven |
| `TORCH_CUDA` | `cu130` | op de dienst **engine**: de CUDA-build van PyTorch. `cu130` vraagt een stuurprogramma dat CUDA 13.0 ondersteunt; `cu128` draait op oudere stuurprogramma's, met het geheugenzuinige model en Gemma veel trager. Wordt gelezen uit `.env` (`TORCH_CUDA=cu128`), zodat een update het nooit verandert |
| `CUDA_ARCHITECTURES` | elke recente kaart | alleen als de twee servers van yue2.cpp hier worden gebouwd in plaats van kant-en-klaar gedownload (`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`): voor welke NVIDIA-GPU-generaties wordt gebouwd. Het script zet `YUE2CPP_CUDA_ARCH` in `.env` op de kaart van deze pc (`89` voor een RTX 40), wat veel sneller bouwt dan voor elke kaart |
| `YUE2CPP_REF` | vastgezette commit | op het hier gebouwde image **engine-cpp**: welke commit van yue2.cpp wordt gebouwd, met de patches in `engine-cpp/patches` |

Ze worden ingesteld onder `build: args:` in `compose.yml`, of op de opdrachtregel meegegeven:

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

Het ophaalscript maakt ook `data/` en `engine-state/output/` aan. Laat het dat doen, in plaats van ze
aan Docker over te laten: een map die Docker voor een mount aanmaakt is van root, en de app kan zijn
bibliotheek daar dan niet in schrijven. Op Linux schrijft het ook je gebruikers- en groeps-id's naar `.env`, als `APP_UID` en
`APP_GID`, en de app draait onder die id's, zodat wat hij schrijft van jou is. Zonder die id's draait hij als
1000:1000. Om ze met de hand in te stellen, zet je je `id -u` en `id -g` in `.env`:

```sh
APP_UID=1000
APP_GID=1000
```

De app wordt gepubliceerd op poort 8090. Om een andere te gebruiken, stel je `APP_PORT` in in dezelfde `.env`, bijvoorbeeld
`APP_PORT=8095`; het adres dat de engine bij het opstarten toont volgt die.

Een installatie van vóór deze instellingen schreef haar bestanden als 1000:1000. Geef die bestanden na het instellen
aan je gebruiker en groep, en voer dan `docker compose up -d` uit:

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

De modellen zijn YuE2 (plannen en renders), SheetSage2 (transcriptie), Gemma 4 E4B (songtekstopzetten),
de instrumentale YuE2-LoRA, en de Realaudio-decoder-LoRA en tokenizer-head; met `--pictures`
ook FLUX.2 klein 4B met zijn tekstencoder en VAE; met `--fibo` FIBO 2.0 met zijn turbo-add-on,
tekstencoder en VAE (alleen ComfyUI, CC BY-NC 4.0); met `--loras` de stijl-LoRA's. Later opgehaald ziet de engine ze meteen:
geen herstart.

Alleen localhost wordt gepubliceerd, en **er is geen login**: iedereen die de poort kan bereiken kan de
app gebruiken. Om hem vanaf andere machines te bereiken, zet je er iets voor dat authenticeert, en voeg je de
naam of het adres dat je gebruikt toe aan `ALLOWED_HOSTS` in compose.yml, anders weigert de app het verzoek. Zie
hieronder "Andere manieren om het te draaien".

<a id="windows-with-docker-desktop"></a>
### Windows met Docker Desktop

Docker Desktop draait de containers in hetzelfde WSL2-Linuxsysteem als WSL zelf, dus de app draait
op dezelfde manier. De installatie eromheen vraagt aandacht:

1. **Gebruik de WSL 2-engine.** In Docker Desktop moet *Settings → General → Use the WSL 2 based engine*
   aan staan. De oudere Hyper-V-engine kan de GPU niet bereiken.
2. **Zet WSL-integratie aan** voor je distributie, in *Settings → Resources → WSL
   Integration*, en open dan een nieuwe terminal. Zonder dat kan `docker` in een WSL-terminal de
   daemon van Desktop niet zien. Als Docker ook in WSL is geïnstalleerd, zegt `docker info --format
   '{{.OperatingSystem}}'` met welke je praat: Docker Desktop noemt zichzelf, de
   andere noemt de distributie.
3. **Installeer een actueel NVIDIA-stuurprogramma** voor Windows. Het bevat WSL-ondersteuning; binnen
   Linux wordt niets geïnstalleerd. Controleer met `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi`,
   dat de kaart zou moeten tonen, met bovenaan `CUDA Version: 13.0` of hoger (zie anders Vereisten).
4. **Geef WSL genoeg geheugen.** Het is begrensd op een deel van het RAM van de pc: een render heeft ongeveer
   14 GB nodig, en **LoRA-training heeft 32 GB nodig** (zodat de engine de 11,5 GB YuE2-gewichten
   en trainingscaches in het hoofdgeheugen kan klaarzetten zonder dat de Linux-kernel de container met OOM afschiet). Maak
   `%UserProfile%\.wslconfig` aan met:

   ```ini
   [wsl2]
   memory=32GB
   ```

   Stel het in op minstens 14 GB voor renderen of 32 GB voor LoRA-training (tot je RAM min 2 GB),
   voer dan `wsl --shutdown` uit en start Docker Desktop opnieuw.
5. **Kloon binnen WSL, niet op C:.** Open een WSL-terminal (Ubuntu uit de Store is de gebruikelijke)
   en voer daar de snelstart uit. Een kloon op `C:\` werkt, maar de 19 GB aan modellen en de bibliotheek
   gaan dan over een trage brug naar Linux, en de vergrendeling van SQLite is daaroverheen minder betrouwbaar.
6. **Voer het ophaalscript uit in die WSL-terminal**, of in Git Bash. PowerShell en de opdrachtprompt
   kunnen `sh` niet uitvoeren.

De repository dwingt Unix-regeleinden af, zodat een kloon op Windows zijn scripts uitvoerbaar houdt. Als
`sh scripts/fetch-models.sh` toch `$'\r': command not found` meldt, is de kloon gemaakt met een
instelling die dat overschrijft: kloon opnieuw vanuit de WSL-terminal.

<a id="updating"></a>
## Bijwerken

```sh
git pull
docker compose up -d --build
```

Voer het op Docker Desktop (Windows) uit in je WSL-terminal, in de Yeufonic-map. Controleer eerst dat
`docker info --format '{{.OperatingSystem}}'` *Docker Desktop* zegt. Als het je Linux-distributie noemt,
praat `docker` met een andere engine, en de update zou daar opnieuw bouwen.

De database migreert zichzelf bij de eerste start. Lees de release notes voor alles wat je met de
hand moet doen, zoals een nieuwe instelling in `compose.yml`.

Om de engine, modelgrootte of add-ons te wijzigen, voer je `sh scripts/fetch-models.sh` uit met wat er moet veranderen (de `--help` toont
de opties), en dan `docker compose up -d --build`. Windows, native Linux en de Mac: zie
[Installeren, bijwerken, wijzigen](#install-update-change).

<a id="moving-from-yue2-studio"></a>
## Overstappen van YuE2 Studio

Yeufonic is het hernoemde YuE2 Studio, dus je bibliotheek, instellingen, LoRA's en modellen komen mee zoals
ze zijn.

**Op Windows** voer je het Yeufonic-installatieprogramma uit. Het vindt YuE2 Studio en werkt het bij waar het staat,
in de eigen map, en vervangt de snelkoppelingen en de vermelding in de lijst Apps door die van Yeufonic. Niets wordt
opnieuw gedownload behalve wat er veranderd is.

**Met Docker** kloon je Yeufonic naast je YuE2 Studio-map en verhuis je je spullen:

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

Het script verplaatst `data/`, `models/`, `engine-state/` en je `compose.override.yml`. Het hergebruikt
het engine-image in plaats van het opnieuw te bouwen. Zodra Yeufonic met je bibliotheek is gestart,
kan de map van YuE2 Studio worden verwijderd.

<a id="using-it"></a>
## Gebruik

De **[handleiding](app/static/guides/nl-NL.md)** behandelt alles wat de app doet, geordend naar wat je
probeert te doen: een nummer schrijven, een opname coveren, instrumentals, stemmen, stijl-
LoRA's, stems, de bibliotheek en wat te doen als er iets mis is.

Hij zit ook in de app zelf, onder het menu linksboven, of op
<http://localhost:8090/guide> — waar hij het nuttigst is, omdat triggerwoorden en LoRA-
sterktes dingen zijn die je nodig hebt terwijl je in de editor werkt.

Hoe het gebouwd is — de twee containers, hoe de app ComfyUI aanstuurt, wat YuE2 daarin doet, de
LLM's en de API, met diagrammen — staat in **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** (in het Engels).

<a id="settings"></a>
## Instellingen

Druk linksboven op **Yeufonic**. De instellingen worden op de server opgeslagen, dus ze volgen je naar
elke browser en overleven een nieuwe build.

| Instelling | Wat het doet |
|---|---|
| Uitvoerformaat audio | FLAC (de standaard), WAV, of MP3 op 320 kbps. Het formaat waarmee stems beginnen; die kunnen op dat moment een ander kiezen. **Opslaan** van een take begint met wat het de vorige keer opsloeg |
| Taal | De taal van de woorden van de app: de taal van de browser (de standaard, de dichtstbijzijnde van de vijftien), of een van English (US), English (UK), 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Nederlands, Français, Italiano, Русский, Español (España), Español (Latinoamérica), Português (Brasil) of Português (Portugal). De vertalingen zijn machinaal gemaakt. Je titels, stijlen en songteksten blijven zoals je ze schreef. De handleiding volgt de taal waar die vertaald is, ook machinaal. De pagina herlaadt om de taal te wijzigen |
| Thema | Studio (warm en donker, de standaard), Donker, Licht, Zoals de computer (donker of licht, zoals het systeem) of Hoog contrast |
| Interfacestijl | Studio Leisteen (de standaard): de drie kolommen van de editor elk in een eigen kleur, en Corpora en Stemmen als kaarten met een filtervak, een balk met de opgenomen nummers van elk corpus, en bij elke stem aangegeven waar hij vandaan kwam. Klassiek houdt het eerdere uiterlijk. Beide passen bij elk thema |
| Normaliseren naar | Hoe luid een genormaliseerde take wordt gemaakt: −16, −14 (de standaard) of −11 LUFS |
| MCP-server | Standaard uit. Zet hem aan om een AI-agent op deze computer Yeufonic te laten gebruiken: zie [Yeufonic gebruiken vanuit een AI-agent](app/static/guides/nl-NL.md#yeufonic-gebruiken-vanuit-een-ai-agent-mcp-using-yeufonic-from-an-ai-agent-mcp) |
| Model voor stemscheiding | Met welk model een run begint |
| De GPU gebruiken voor stems en songteksten | Standaard aan. Zang afscheiden en de woorden ervan horen draait op de GPU van de engine als die Demucs en Whisper heeft, in de wachtrij naast renders; uit, of terwijl een LoRA traint, doet de CPU het. Met yue2.cpp doet altijd de CPU het |
| Map voor stems | Waar stems worden weggeschreven. Hij moet in de datamap liggen |
| Take-afbeeldingen | Standaard aan, waar iets ze kan tekenen: FLUX.2 klein, gekozen bij de installatie, of een extern LLM waarvan de aanbieder een beeldmodel heeft. **Getekend door** kiest tussen de twee (eerst deze pc, want dat kost niets), **Beschreven door** wat de beeldprompt schrijft, uit de titel, stijl en woorden van de take, een **Kunststijl** en, als je wilt, **Je eigen prompt** als leidraad (standaard Gemma op deze pc waar die geïnstalleerd is, anders de take zelf zonder LLM; of het externe LLM), en **Beeldmodel** welk model van de aanbieder tekent, als die tekent. **Alleen op verzoek** maakt er uit zichzelf geen, en er kan er nog steeds een worden gemaakt voor elke take; **Geen afbeeldingen** waar niets kan tekenen, met uitleg hoe je ze krijgt |
| Externe LLM & songteksten | Kies tussen lokale Gemma op de GPU of een externe OpenAI-compatibele API voor songtekstopzetten, corpusanalyse en audiotranscriptie. Voorkomt belasting van het VRAM van de GPU. Een API zonder gekoppelde facturering (zoals de gratis laag van Google Gemini) wordt aanbevolen als die beschikbaar is, om gebruikskosten te voorkomen |
| Opslag | Opent het venster Opslag (hieronder). Het bevat ook drie instellingen: **Trainingscheckpoints**, standaard bewaard of verwijderd als de training eindigt; **Werkkopieën van corpusnummers**, standaard verwijderd als de analyse van een nummer eindigt; en **Trainingssets**, standaard bewaard of verwijderd als de training eindigt |

Een instellingenblad wordt gegenereerd uit een specificatie op de server, dus een nieuwe instelling is alleen een
wijziging aan de serverkant.

<a id="storage"></a>
### Opslag

Een corpus neemt veel ruimte in, en een deel daarvan is niet meer nodig. **Instellingen → Opslag** toont waar de
ruimte zit (takes, corpora, opnames, stems, stemmen, LoRA's, de modellen, de mappen van de engine) en, voor elk corpus,
wat het bevat. Daarboven toont het wat **teruggegeven** kan worden: bestanden die Yeufonic onderweg heeft gemaakt en opnieuw kan
maken. Elk item zegt wat het is en wat verwijderen kost, en niets wordt verwijderd tot je het aanvinkt en
bevestigt. Wat het kan tonen:

- **Werkkopieën gemaakt tijdens het analyseren van nummers.** Kopieën voor de engine om te lezen (het nummer zonder tags,
  een opgevulde kopie voor de transcriptie, een kort fragment voor de stijl). Ze verwijderen kost niets;
  ze worden opnieuw gemaakt als het nummer opnieuw wordt geanalyseerd.
- **Kopieën die al naar de engine zijn geüpload**, en de kopieën van de engine van afgeronde trainingssets. Ook
  niets wat je zou merken.
- **De trainingsset van een corpus.** De nummers opnieuw weggeschreven als lossless FLAC, groter dan de originelen.
  De LoRA die erop getraind is wordt niet geraakt en blijft in de lijst Stijl-LoRA; alleen dat corpus opnieuw trainen
  heeft de set nodig, dus dan druk je eerst op **Exporteren** om hem opnieuw te schrijven, wat een paar minuten duurt.
- **De trainingscheckpoints van een corpus.** De stadia die een trainingsrun onderweg heeft opgeslagen. Elk is een item in de
  lijst Stijl-LoRA dat je voor nieuwe takes kunt kiezen. Verwijderd verdwijnen die items uit de lijst en kunnen ze niet meer
  gekozen worden; de afgeronde LoRA blijft en blijft werken.
- **Afgescheiden zang opgeslagen als WAV.** Nummers die nu worden geanalyseerd bewaren hun afgescheiden zang als FLAC, wat dezelfde
  audio is in ongeveer de helft van de ruimte. Een knop **Omzetten naar FLAC** doet hetzelfde voor de WAV's die je al hebt: hij
  zet ze een voor een om, controleert dat de FLAC naar precies dezelfde audio decodeert, en verwijdert pas dan de WAV
  (een bestand dat de controle niet doorstaat blijft zoals het was). Het draait op de achtergrond en kan worden gestopt.
- **Werkbestanden van muziekvideo’s.** Elk shot wordt naast de voltooide video bewaard zodat het los opnieuw gemaakt
  kan worden. De video’s zelf hebben daaronder een eigen lijst, **Muziekvideo's**: elke video van elke take, met zijn
  grootte, om er veel tegelijk of alleen hun shots te verwijderen. Een voltooide video verdwijnt alleen als je hem
  verwijdert.
- **Waarvan een stem leerde.** De afgescheiden zang van elk nummer en de fragmenten waarop een opgenomen stem trainde, bewaard
  om op de pagina te beluisteren. De stem heeft ze niet nodig; de eigen opnames worden niet aangeraakt.

Je takes, je nummers, je opnames, de afgeronde LoRA's en de modellen worden nooit getoond om te verwijderen. Een corpus dat aan het trainen is, wordt geëxporteerd of wordt geanalyseerd, wordt getoond maar kan niet
worden aangeraakt tot het klaar is. In het venster kies je ook wat **automatisch** wordt opgeruimd: werk-
kopieën worden verwijderd zodra de analyse van elk nummer eindigt (standaard aan, want niets leest ze opnieuw), en je kunt
de trainingsset laten verwijderen als de training eindigt, de checkpoints laten verwijderen als de training eindigt, en waarvan een stem
leerde laten verwijderen als hij getraind is (allemaal standaard uit). Een stem die een opname uit de bibliotheek gebruikt, verwijst daarnaar
in plaats van een kopie te bewaren.

Docker houdt zijn eigen images en buildcache buiten het project, dus het venster Opslag dekt die niet;
`docker system df` toont hoeveel ruimte ze innemen.

<a id="things-worth-knowing-about-yue2"></a>
## Goed om te weten over YuE2

- **Beide nodes moeten in de modus `full` staan om een akkoordenschema te behouden.** De modus `melody` van SheetSage2
  haalt akkoordsymbolen weg, en YuE2 verzint dan zijn eigen harmonie. `melody` is alleen beter als je
  wilt dat de begeleiding vrij een nieuwe stijl volgt.
- **Tags tussen vierkante haken in het songtekstvak sturen het model en worden niet gezongen.** `[Genre: ...]` en
  `[Chorus: bigger]` gaan de conditionering in. Gemeten: `[Genre: Indie Folk, Chamber
  Pop]` toevoegen verschoof een plan van e-mineur naar Es en veranderde de akkoorden, terwijl de melodie geen
  noten kreeg voor de lettergrepen van de tag.
- **Eén woord veranderen verandert de melodie.** De planner leest de hele songtekst voordat hij een noot schrijft,
  dus een seed geeft alleen hetzelfde plan bij dezelfde woorden. Om een melodie te houden, zing je de partituur met de
  nieuwe woorden in plaats van een nieuw plan te schrijven.
- **Duur is een maximum, geen doel.** `max_duration` kapt af; het rekt nooit uit. De echte
  lengte komt uit de partituur: maten x tellen per maat x 60 / tempo voorspelde de afgewerkte render
  binnen ongeveer 5 procent over zes takes. De app toont die schatting onder de partituur.
- **Een partituurschrijver herhaalt met plezier vier maten voor een heel nummer.** Gebruik *Harmonie* voor de akkoorden
  en *Variatie van het plan* voor de melodie en structuur, of verbeter de harmonie met de hand.
- **Variatie van het plan is vooral de herhalingsstraf.** Die duwt tegen elk recent gebruikt token,
  akkoorden en melodienoten gelijk. Temperatuur maakt weinig uit tussen 0,55 en 1,0. Gemeten op
  alleen plannen (8 per stap, twee verzonnen nummers):
  - **Van kalm tot gedurfd:** de akkoordenwoordenschat groeit ongeveer drievoudig terwijl de melodie binnen twee
    octaven blijft.
  - **Bij een straf van 1,08** beslaat de melodie tot vijf octaven en springt ze van register tussen delen,
    daarom blijven *quirky* en *wild* daaronder.
  - **Een rem houdt de vrijere standen zingbaar** (met ComfyUI): de planner schrijft minder vaak een maatwisseling midden in
    het nummer, een zanglijn van meer dan twee octaven of heel laag, en dubbele kruisen en mollen.
  - **Te veel breekt de partituur:** de stemkoppen zijn ook tokens. Een oudere *wild* (temperatuur
    1,25, straf 1,18) brak 6 van de 6 testplannen.

  Een plan dat toch onleesbaar uitkomt (geen zangpartij, een regel die meerdere octaven beslaat, een
  maatsoort die steeds verandert, een nummer waarin niets gezongen wordt, of een plan dat minutenlang doorloopt) wordt nog één keer geschreven met een nieuwe seed. Als dat ook mislukt, wordt het als
  mislukt gemarkeerd, met een reden, in plaats van opgeslagen en gerenderd.
- **De modellen hebben hun eigen licenties**, los van deze code. Zie Licentie hieronder.

<a id="layout"></a>
## Indeling

```
compose.yml            engine + app, the one machine setup
compose.cpp.yml        yue2.cpp in place of ComfyUI, with Gemma and pictures beside it
compose.cpp-build.yml  yue2.cpp's servers built here rather than downloaded
compose.override.yml.example
                       your own settings and music mounts: copy it to
                       compose.override.yml, which is git-ignored
engine/Dockerfile      ComfyUI pinned to the commit this was built against, and the
                       WITH_TRAINER build arg, on, that builds the trainer in
engine/custom_nodes/   yue2_harmony, the node behind the Harmony slider
engine-cpp/            yue2.cpp's server, pinned, with our patches
engine-pictures/       stable-diffusion.cpp's server, for take pictures beside yue2.cpp
Dockerfile             the app: FastAPI, one static page, demucs
app/                   the application
  main.py              the HTTP API
  jobs.py              the GPU and stem job lanes: submit, wait, cancel, collect
  lyrics.py            the lyric prompt, and tidying what the model writes
  engine.py            the ComfyUI client, progress relay, template validation
  engine_cpp.py        the yue2.cpp client: reads the same graphs, answers as ComfyUI would
  db.py                SQLite: connection per thread, numbered migrations, settings
  library.py           the data folder: names, take.json, durations, waveform peaks
  stems.py             demucs
  config.py            settings read from the environment
  templates/           API-format graphs: transcribe, song_plan, render
  static/              the page. No build step
tests/                 pytest: the API, the job lanes against a fake engine, migrations
browser-tests/         the page in Chromium against a stand-in engine (Playwright)
scripts/fetch-models.sh
scripts/check-upstream.sh   how far ComfyUI, the trainer and the model repositories have moved,
                            and whether every download address still answers as pinned
models/                bind mounted into the engine (git ignored)
data/                  your library: sources, takes, stems, SQLite (git ignored)
engine-state/          ComfyUI's input, output and user folders (git ignored)
tools/ui-harness.mjs   drives the real app.js against a running instance, with a stub DOM
tools/git-hooks/       the pre-push hook that keeps top-level PDFs off GitHub
requirements-dev.txt   the app's packages plus pytest
eslint.config.mjs      lint rules for app.js
```

<a id="where-files-live"></a>
## Waar bestanden staan

De datamap noemt dingen naar wat ze bevatten, zodat hij te lezen is zonder de database.

```
data/
  yue2.sqlite                                    everything the app knows
  sources/f72ac22518a9ea05-modern-girl.wav       your upload, hash first, then its name
  sources/f72ac22518a9ea05-modern-girl.vocals.flac  its vocal, kept once lyrics are extracted
  takes/modern-girl-take1-329e420d5990/
    modern-girl-take1.flac                       the rendered audio
    modern-girl-take1.peaks.json                 the waveform the player draws, cached
    take.json                                    title, style, lyrics, seed, score, date
  stems/hippie-doodling2-3f35c4d3c286/
    vocals.wav  drums.wav  bass.wav  other.wav
  models/torch/                                  demucs weights, downloaded on first use
  tmp/                                           work in progress, emptied on every start
```

Een mapnaam eindigt op het id van de take, wat twee takes met dezelfde naam uit elkaar houdt.
`take.json` bevat de seed en de datum die de kaart toont, zodat een map die uit de bibliotheek is gekopieerd
nog steeds zegt waar hij vandaan kwam.

<a id="backups"></a>
## Back-ups

Alles wat ertoe doet staat onder `data/`: de geüploade bronnen, de gerenderde takes, de stems
en de database. Kopieer die map en je hebt de bibliotheek. Partituren en instellingen staan in de
database, dus een take is daaruit te reproduceren.

`data/tmp/` en `data/models/` kun je weglaten: de ene wordt bij het starten geleegd en de andere wordt opnieuw
gedownload. Dat geldt ook voor de `*.peaks.json`-bestanden, die opnieuw worden opgebouwd als een take wordt afgespeeld, en de
`*.vocals.flac` naast opnames, die opnieuw worden afgescheiden de volgende keer dat een songtekst eruit wordt gehaald. Kopieer de database
terwijl de app gestopt is, of met `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`, zodat de kopie
consistent is.

<a id="other-ways-to-run-it"></a>
## Andere manieren om het te draaien

De app en de engine zijn aparte diensten die via HTTP en WebSocket praten, dus ze hoeven
niet op dezelfde machine te staan. `ENGINE_URL` is de enige instelling die ertoe doet (met `ENGINE_KIND=yue2cpp`
voor yue2.cpp).

- **Eén machine** (dit bestand): het eenvoudigst, en wat de snelstart doet.
- **App op een NAS, engine op de GPU-machine**: houdt de bibliotheek en de interface altijd aan, ook als de
  rendermachine slaapt. Gebruik `compose.split.yml` voor de app. Publiceer op de GPU-machine de
  poort van de engine op het LAN in plaats van op 127.0.0.1, en stel `ENGINE_URL` daarop in. Stel
  `ALLOWED_HOSTS` in op de namen waarmee je de NAS bereikt.
- **Docker Desktop op Windows**: werkt, met de instellingen in *Windows met Docker Desktop*
  hierboven. Het publiceert poorten op de Windows-host, zodat andere apparaten de interface kunnen bereiken zodra
  `ALLOWED_HOSTS` ze noemt.
- **Native Linux, zonder containers**: het `.run`-installatieprogramma (zie [Installeren, bijwerken, wijzigen](#install-update-change)).
  Of draai het met de hand vanuit een checkout:
  installeer ComfyUI met de YuE2-nodes, of bouw de server van yue2.cpp met de patches in
  `engine-cpp/patches` en stel `ENGINE_KIND=yue2cpp` in, en laat `ENGINE_URL` ernaar wijzen. Installeer
  `requirements.txt`, ffmpeg en demucs, en draai dan de app vanuit de repository met
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090`. Zonder die twee
  variabelen zoekt de app naar `/data` en toont hij zijn versie als onbekend.

Wat je ook kiest, de app controleert de engine elke twee seconden, en start ook zonder. Een
ontbrekende node of een ontbrekend model wordt in de kop getoond in plaats van een render te laten mislukken.

<a id="environment-variables"></a>
## Omgevingsvariabelen

Instellingen die niet in het paneel Instellingen van de app staan. Voeg ze met Docker toe onder `environment:` van de dienst
**app** in `compose.override.yml`, dat updates nooit overschrijven, en herstart.
Het makkelijkst begin je met het voorbeeld, waarin elke instelling hieronder is uitgecommentarieerd, met een regel bij
elk, en voorbeelden van het mounten van je muziek:

```sh
cp compose.override.yml.example compose.override.yml
```

Haal dan het commentaar weg bij wat je nodig hebt. Een losse instelling ziet er zo uit:

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

Waarden worden één keer gelezen, bij het starten.

**Op Windows, zonder Docker,** zijn het gewone Windows-omgevingsvariabelen:

1. Sluit Yeufonic af: klik met rechts op het pictogram bij de klok en kies **Quit**. Het venster sluiten laat het doordraaien.
2. Open Start, typ *omgeving*, en kies **De omgevingsvariabelen voor uw account bewerken**.
3. Druk onder *Gebruikersvariabelen* op **Nieuw**. Vul de naam in, bijvoorbeeld `TRAIN_MIN_STEPS`, en de
   waarde, bijvoorbeeld `600`, en dan twee keer **OK**.
4. Start Yeufonic opnieuw vanuit het Startmenu of het bureaublad.

Of in PowerShell `setx TRAIN_MIN_STEPS 600`, en start dan Yeufonic. Om terug te gaan naar de standaard,
verwijder je de variabele. De Windows-installatie stelt de bibliotheekmap, de mappen waaruit een corpus
gebouwd mag worden en de poorten zelf in: wijzig die in plaats daarvan in de `settings.ini` (zie
[Op Windows, zonder Docker](#on-windows-without-docker)). `ENGINE_URL`, `ENGINE_OUTPUT_DIR` en
`TRAINING_ENABLED` liggen daar vast.

<a id="the-app"></a>
### De app

| Variabele | Standaard | Wat het doet |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | mappen waaruit een corpus gebouwd mag worden, gescheiden door komma's, als paden binnen de container. Elke map heeft een alleen-lezen volume-mount nodig; `compose.override.yml.example` heeft voorbeelden. `./data/corpus` wordt altijd aangeboden |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | hostnamen waarmee de pagina bereikt mag worden. Voeg een LAN-naam of -adres toe als je de poort publiceert; `*` zet de controle uit |
| `ENGINE_URL` | `http://127.0.0.1:8188` | waar de engine antwoordt. Wijzig dit als de engine op een andere machine draait |
| `ENGINE_KIND` | `comfyui` | welke engine dat is: `comfyui`, of `yue2cpp` voor de server van yue2.cpp (`compose.cpp.yml` stelt het in). Zie Een engine kiezen |
| `PICTURES_URL` | niet ingesteld | met yue2.cpp, waar de server van stable-diffusion.cpp antwoordt (`compose.cpp.yml` stelt het in). Niet ingesteld worden er op deze pc geen afbeeldingen getekend |
| `GEMMA_URL`, `GEMMA_MODEL` | niet ingesteld, `gemma4:e4b-it-qat` | met yue2.cpp, waar Ollama antwoordt met Gemma, en welk model (`compose.cpp.yml` stelt het adres in). Niet ingesteld staan de functies van Gemma uit |
| `ENGINE_OUTPUT_DIR` | niet ingesteld | de uitvoermap van de engine, in de app gemount. Renders worden eruit verwijderd zodra de app zijn kopie heeft |
| `MAX_UPLOAD_MB` | `2048` | de grootste opname die je kunt uploaden, in megabytes. De engine heeft een eigen plafond, `ENGINE_MAX_UPLOAD_MB` op de dienst engine, ingesteld op hetzelfde getal: verhoog ze samen |
| `STEMS_ON_GPU` | `1` | `0` houdt stems, zangscheiding en het horen van songteksten op de CPU, wat Instellingen ook zegt |
| `STEMS_THREADS` | de helft van de CPU's | torch-threads voor de scheiding op de CPU |
| `STEMS_JOBS` | 4, of een kwart van de CPU's | demucs-segmenten die tegelijk worden verwerkt. Eén gebruikt ongeveer 1,8 GB en 2,5x realtime, vier gebruiken 3,7 GB en 3,6x. De limiet van 2 GB van de gesplitste opzet vraagt hier 1, of een hogere limiet |
| `WEAK_RENDER_DB` | `-24` | het gemiddelde niveau, in dB, waaronder een take als *Zwakke render* wordt gemarkeerd |
| `DEFAULT_CAP` | `360` | de maximale lengte, in seconden (10 tot 900), waarmee een nieuwe take begint totdat **Maximale lengte voor een nieuwe take** in Instellingen wordt gewijzigd. Het maximum van een geplande take stijgt nog steeds mee met een langer plan |
| `PEAK_GUARD` | `1` | met een engine die de piekbewaking heeft, wordt een render waarvan de pieken zouden clippen rond die pieken zachter gezet voordat hij wordt opgeslagen. `0` laat dat weg |
| `PEAK_CEILING_DB` | `-0.5` | het hoogste dat een piek mag bereiken met de bewaking aan, in dB onder full scale |
| `YUE2_CHECKPOINT` | niet ingesteld | welk YuE2-model de app aan de engine vraagt: `bf16`, `int8`, of een bestandsnaam. Niet ingesteld gebruikt hij het model in volle kwaliteit als dat geïnstalleerd is, anders het geheugenzuinige. Zet het in `.env` (`YUE2_CHECKPOINT=int8`) of in `compose.override.yml`. Zie Een modelgrootte kiezen |
| `UNLOAD_WHEN_IDLE` | `auto` | of de engine wordt gevraagd zijn modellen te ontladen zodra er geen GPU-werk meer wacht. `auto` doet het na de afbeelding van een take op elke GPU (tenzij er nog een afbeelding volgt), zodat FLUX.2 klein niet in het videogeheugen blijft zitten onder de nummers, de stems van de app en andere programma's; en op een Mac, waar de GPU het geheugen van de computer deelt, telkens als het werk van de GPU op is. `1` telkens als het op is, `0` nooit, zelfs niet na een afbeelding. De volgende taak laadt zijn modellen opnieuw. Zet het in `.env` (`UNLOAD_WHEN_IDLE=1`) |
| `VOICE_URL` | `http://voice:8190` in `compose.yml` | waar de stemdienst antwoordt, voor opgenomen stemmen. Hij draait alleen met `COMPOSE_PROFILES=voice` in `.env`; zolang hij niet antwoordt, verbergt de app opgenomen stemmen. Zie Opgenomen stemmen |
| `VOICE_WARM` | `1` (de eigen instelling van de stemdienst) | de stemdienst scheidt en zingt de zang van een take in een eigen proces, dat tussen takes geladen blijft. `0` draait elke take als een eigen script, zoals vóór 0.0.73: trager, en niets van de stemdienst blijft tussen takes in het geheugen |
| `VOICE_KEEP_PARTS` | `1` | bewaart de twee helften van een take met stem zoals ze gemixt zijn, de zang gezongen in de stem en de begeleiding eronder, in een map `voice` naast de audio van de take (`vocal.flac`, `backing.flac`; 24-bit, samen vormen ze de afgewerkte take) zodat de Zang-bus van het masteringrack de zang live kan vormen en niveaus in balans kan brengen. Zet op `0` om ze na het mixen weg te gooien, of ruim bestaande mappen op via Instellingen → Opslag |
| `TRAINING_ENABLED` | `1` | corpora en LoRA-training; `0` haalt ze uit de app. Training vraagt ook `WITH_TRAINER` op de engine. Zie Een LoRA trainen |
| `DATA_DIR` | `/data` | de bibliotheek. Alleen nodig als je zonder de containers draait |

<a id="training"></a>
### Training

Hoe lang een run traint en hoeveel hij kan leren. Een **stap** traint op twee nummers; een **ronde** heeft
elk nummer in het corpus één keer gezien. Langere runs passen zich nauwer aan het corpus aan, en gaan voorbij een bepaald punt
het kopiëren in plaats van de stijl. De checkpoints worden bewaard, dus een run die te ver ging kan
met **Checkpoints** worden teruggeluisterd tot een eerdere stap.

| Variabele | Standaard | Wat het doet |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | het minste aantal stappen dat een run krijgt. Kleine corpora hebben die ondergrens nodig: tien rondes over 14 nummers is maar 150 stappen |
| `TRAIN_PASSES` | `10` | rondes over elk nummer. Een corpus dat groot genoeg is voor meer stappen dan de ondergrens krijgt deze: 60 nummers geeft 600 |
| `TRAIN_STEPS` | niet ingesteld | een vast aantal stappen voor elke run, in plaats van de twee hierboven |
| `TRAIN_CHECKPOINT_EVERY` | `50` | stappen tussen de checkpoints die een run opslaat |
| `TRAIN_MAX_MINUTES` | `auto` | hoeveel van elk nummer wordt getraind, vanaf het begin, in minuten. `auto` berekent het uit het vrije geheugen van de videokaart als een corpus wordt geëxporteerd en als de training start, en gaat nooit onder 3,5, boven 6, of voorbij het langste nummer: ongeveer 5,5 op een kaart van 16 GB. Een nummer voorbereiden voor training houdt het in zijn geheel op de GPU, dus als het geheugen daar opraakt, stel dan een lager getal in (bijvoorbeeld `3.5`). Het venster Logs toont wat er gekozen is |
| `TRAIN_MAX_TOKENS` | `auto` | de context van de Planner: hij leert elk nummer in zijn geheel, als één reeks, en laat elk nummer weg dat daar te lang voor is. `auto` stemt hem af op het langste nummer na het afkappen (minstens 8192, hoogstens 16384); een getal legt hem vast. Op zich kost het weinig: tijd en geheugen volgen de echte lengte van de nummers |
| `TRAIN_RANK_PLANNER` | `64` | hoeveel de Planner-helft, die de melodie en structuur vormt, kan bevatten. Hoger kan meer vastleggen, en maakt een groter bestand dat makkelijker overfit |
| `TRAIN_RANK_DECODER` | `32` | hetzelfde voor de Klank-helft |
| `TRAIN_DECODER_STEPS` | `1000` | stappen voor de Klank-helft, ongeacht de grootte van het corpus |

<a id="troubleshooting"></a>
## Problemen oplossen

| Symptoom | Oorzaak | Oplossing |
|---|---|---|
| De kop zegt *Engine offline* | de engine-container draait niet | `docker compose up -d engine`, en lees dan `docker compose logs engine` (met yue2.cpp is de dienst `engine-cpp`) |
| De kop zegt dat de engine niet kan starten omdat het stuurprogramma te oud is | het NVIDIA-stuurprogramma ondersteunt CUDA 13.0 niet, waarvoor de engine is gebouwd | werk het stuurprogramma bij, of zet `TORCH_CUDA=cu128` in `.env` en voer `docker compose up -d --build` uit |
| De kop noemt een ontbrekende node | ComfyUI is bijgewerkt en een node is hernoemd (alleen ComfyUI) | vergelijk `app/templates/*.json` met `/object_info` |
| torchaudio kan zijn extensie niet laden | torch, torchvision en torchaudio zijn uit elkaar gegroeid | ze zijn samen vastgezet in beide Dockerfiles; houd dat zo |
| `docker compose build` blijft hangen zonder uitvoer | de buildx-plugin ontbreekt | installeer `docker-buildx` voor je Docker |
| De engine draait maar ziet geen GPU | de container heeft geen toegang tot de GPU | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` zou de kaart moeten tonen |
| Een taak mislukt omdat de GPU geen geheugen meer had | een ander programma gebruikt de GPU, de kaart is klein, of het nummer is lang | sluit ander GPU-werk, verlaag de maximale lengte, of laat voor training de langste nummers weg; zie Vereisten |
| Een taak mislukt omdat de engine tijdens de taak stopte | de engine crashte en herstartte | `docker compose logs engine` zegt waarom |
| **Partituurplan schrijven** is grijs in Instrumentaal | de LoRA staat niet in `models/loras` | `sh scripts/fetch-models.sh`, dan `docker compose restart engine` (yue2.cpp ziet hem zonder herstart) |
| **Songtekst schrijven** is grijs | Gemma staat niet in `models/text_encoders`; met yue2.cpp is de Gemma-add-on niet ingesteld | `sh scripts/fetch-models.sh`, dan `docker compose restart engine`; met yue2.cpp `sh scripts/fetch-models.sh --cpp --gemma`, dan `docker compose up -d` |
| **Corpora** toont alleen LoRA's, zonder Nieuw corpus of training | `TRAINING_ENABLED` is `0`, of de engine is gebouwd met `WITH_TRAINER=0`, of de engine is yue2.cpp, die niet traint: Corpora toont dan de geïnstalleerde stijl-LoRA's, om te importeren, door te bladeren, te downloaden of te verwijderen | zet beide terug op `1`, bouw de engine opnieuw als het het tweede was; zie Een LoRA trainen hierboven. Stap over op ComfyUI om te trainen |
| De kop zegt dat het checkpoint ontbreekt | noch `yue2_3b_bf16.safetensors` noch `yue2_3b_int8_convrot.safetensors` staat in `models/checkpoints` (ComfyUI; yue2.cpp zonder zijn model start niet, en het logboek zegt dat) | `sh scripts/fetch-models.sh` (met yue2.cpp `--cpp`), dan `docker compose restart engine` |
| **Deze partituur renderen** en **Een nieuw plan schrijven** zijn grijs | er staat geen partituur van een take in de editor | druk op **Partituur** bij een take in de bibliotheek, of schrijf een plan |
| De app herstart, en het logboek zegt dat hij de database niet kan openen | `data/` is van root, omdat Docker die map aanmaakte | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`, met je id's als `APP_UID` en `APP_GID` in `.env` |
| De pagina zegt dat deze hostnaam niet is toegestaan | je bereikte hem via een naam die niet in `ALLOWED_HOSTS` staat | voeg die naam of dat adres toe aan `ALLOWED_HOSTS` in compose.yml |
| De Harmonie-schuif is grijs | het engine-image is ouder dan de app en heeft geen node `yue2_harmony` (met yue2.cpp geen harmoniepatch) | `docker compose up -d --build` |
| Het installatieprogramma stopt met *Cannot reach https://pypi.org* | de pakketsite van Python is geblokkeerd of erg traag vanaf je netwerk | druk op **Retry**; als het blijft mislukken, stel dan de omgevingsvariabele `PIP_INDEX_URL` in op een mirror van PyPI voordat je het installatieprogramma uitvoert (op Windows in *De omgevingsvariabelen van het systeem bewerken*), en de native installatieprogramma's halen Python-pakketten daarvandaan |
| Chinese, Japanse of Koreaanse woorden verschijnen als lege vakjes | de browser heeft er geen lettertype voor: gebruikelijk op een Linux-desktop | installeer de Noto CJK-lettertypen (`fonts-noto-cjk` op Debian en Ubuntu, `google-noto-sans-cjk-fonts` op Fedora), en herlaad de pagina |

<a id="contributing"></a>
## Bijdragen

Werk je aan de code, in plaats van hem te draaien? [CONTRIBUTING.md](CONTRIBUTING.md) heeft de
werkwijze met branches en testinstanties, de controles om uit te voeren, de vastgezette engineversie en hoe een release
wordt gemaakt.

<a id="credits"></a>
## Met dank aan

- YuE2 van HKUST M-A-P. Gewichten CC BY-NC 4.0.
- SheetSage2 en MERT2 van hetzelfde team, voor transcriptie.
- [YuE2 instrumental LoRA](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras), de realaudio-
  LoRA en tokenizer-head, en het training regularizer pack, van Mothersuperior. CC BY-NC 4.0. De installatieprogramma's halen
  ze op uit een ongewijzigde kopie, [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies),
  met de repository's van de auteur als terugvaloptie.
- [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) van Google, voor songtekstopzetten (met yue2.cpp uit
  [de bibliotheek van Ollama](https://ollama.com/library/gemma4)). Apache 2.0.
- [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) van Black Forest Labs, met
  Qwen3 4B als tekstencoder, voor take-afbeeldingen, als die gekozen zijn. Apache 2.0.
- [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) van Lightricks, voor muziekvideo’s, als je het toevoegt.
  LTX-2.x Community License.
- De stijl-LoRA's die bij de installatie worden aangeboden, van becausereasons, storagejuju, atomtanstudio en ntc-ai, ongewijzigd verzameld
  in [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), waarvan de README elke maker vermeldt.
  CC BY-NC 4.0.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) als engine. GPL-3.0.
- [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) van ServeurpersoCom als de andere engine, met onze patches.
  MIT. De [YuE2 GGUF-modellen](https://huggingface.co/Serveurperso/YuE2-GGUF) daarvan van Serveurperso, CC BY-NC 4.0, eerst opgehaald
  uit een ongewijzigde kopie, [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies).
- [Ollama](https://github.com/ollama/ollama), om Gemma naast yue2.cpp te draaien. MIT.
- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) van leejet, om take-afbeeldingen te tekenen naast
  yue2.cpp, met [Qwen3 4B als GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) van Unsloth als tekstencoder.
  MIT; de encoder Apache 2.0.
- [Demucs](https://github.com/facebookresearch/demucs) van Meta voor stems. MIT.
- [Applio](https://github.com/IAHispano/Applio) (en de RVC-architectuur, Spin-v2/ContentVec/HuBERT-content-encoders, RMVPE-pitchtracker en voorgetrainde HiFi-GAN/RefineGAN-gewichten) voor het trainen en omzetten van opgenomen stemmen, ongewijzigd gespiegeld op [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models). MIT.
- [pymss](https://github.com/KitsuneX07/pymss) van KitsuneX07, meegeleverd met RVC, en het BS-Roformer-zangmodel
  van viperx en het Mel-Band RoFormer Karaoke-model van aufr33/viperx voor zangscheiding en karaokestems. MIT.
- [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms) van Meta AI (CC BY-NC 4.0) gecombineerd met
  [uroman](https://github.com/isi-nlp/uroman) van Ulf Hermjakob / USC ISI (Apache 2.0) voor meertalige
  songtekstuitlijning op de golfvorm.
- [Discogs-EffNet](https://essentia.upf.edu/models.html) en de bijbehorende classificatiemodellen, van de Music Technology Group van de Universitat Pompeu Fabra,
  om de stijl van een opname te horen. CC BY-NC-SA 4.0.
- [abcjs](https://github.com/paulrosen/abcjs) van Paul Rosen en Gregory Dyke, voor notenbalknotatie.
  MIT, meegeleverd in `app/static/` zodat het offline werkt.

<a id="license--copyright"></a>
## Licentie en copyright

Copyright (c) 2026 Paul Shields. Alle rechten voorbehouden.

De code in deze repository is gelicentieerd voor gratis persoonlijk, niet-commercieel gebruik onder de [Yeufonic Software License Agreement](LICENSE.md). Neem voor commerciële licenties contact op via yeufonic@paulshields.com.

De AI-modellen die deze software draait maken geen deel uit van deze repository; ze worden rechtstreeks bij hun respectieve makers gedownload en vallen onder hun eigen licenties en gebruiksvoorwaarden (samengevat in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Je bent er zelf verantwoordelijk voor de voorwaarden van de upstream-modellen te lezen en ervoor te zorgen dat het gebruik ervan en elke verspreiding of verdienste met gegenereerde audio aan die licenties voldoet.
