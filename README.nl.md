<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Complete songs met een bewerkbare partituur, gemaakt met YuE2 op je eigen GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-nl.svg" alt="songs uit een prompt · covers van je opnames · instrumentals · stijl-LoRA's: train je eigen of importeer · stemmen: train je eigen of importeer · stems en mastering"><br>
  <img src="docs/readme/chip-engines-nl.svg" alt="twee engines: ComfyUI of yue2.cpp"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-nl.svg" alt="voorbeelden op yeufonic.com"></a><br>
  <a href="app/static/guides/nl-NL.md#jam"><img src="docs/readme/chip-jam-nl.svg" alt="jam: probeer andere stijlen of zang op je take en wissel er meteen tussen"></a><a href="app/static/guides/nl-NL.md#vocal-harmony"><img src="docs/readme/chip-harmony-nl.svg" alt="harmonieën: tot 6 gelaagde harmonieën op elke take met zang"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#snel-starten-met-docker"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=versie&labelColor=17121f&color=7b5cff" alt="versie"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=downloads&labelColor=17121f&color=b04dff" alt="downloads"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=sterren&labelColor=17121f&color=d94dc4" alt="sterren"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=laatste%20commit&labelColor=17121f&color=ff4d94" alt="laatste commit"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licentie-persoonlijk%2C%20niet--commercieel-fb923c?style=flat-square&labelColor=17121f" alt="licentie: persoonlijk, niet-commercieel"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <b>Nederlands</b> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a></p>

---

> Deze pagina is automatisch vertaald en korter dan de [Engelse README](README.md), die elk detail bevat. De volledige handleiding staat in het Nederlands in de app (Help) en hier: **[handleiding in het Nederlands](app/static/guides/nl-NL.md)**.

Een webinterface voor [YuE2](https://github.com/multimodal-art-projection/YuE), het open muziekmodel. Schrijf een song vanuit een prompt, of maak een cover van je eigen opname. Train een lokale LoRA op een verzameling muziek. Bewerk in beide gevallen de partituur en haal daarna de stems uit het resultaat.

## Wat het doet

- **Song uit een prompt:** schrijf een partituurplan vanuit een stijl en songtekst, bewerk het en render het.
- **Kies je engine:** ComfyUI met de YuE2-nodes, of yue2.cpp (GGUF) voor kleinere GPU's.
- **Een opname coveren:** transcribeer je song, verander melodie en akkoorden, render een nieuwe versie. Of een eigen take coveren, met partituur en tekst.
- **Instrumentals:** bouw de structuur sectie voor sectie op, of speel de partituur van een opname.
- **Een melodie opnemen:** zing, neurie of speel hem, en maak van een paar maten een hele song.
- **MIDI-import** voor covers en instrumentals, met pianorol en SF2-klanken.
- **Stijl-LoRA's:** gebruik gepubliceerde, of train met de ComfyUI-engine je eigen uit een map met songs.
- **Opgenomen stemmen:** train een stem op je eigen zang en laat elke take ermee zingen.
- **Jam:** probeer andere takes van een nummer dat je al hebt, zonder de muziek te stoppen: verander klank, sfeer, tempo of zanger en maak korte rondes die de melodie en akkoorden houden. Zie **[Jam](app/static/guides/nl-NL.md#jam)**.
- **Vocale harmonie:** harmoniestemmen op de delen die je kiest, gezongen door de eigen stem van de take, tot de woorden die elke stem zingt. Zie **[Vocale harmonie](app/static/guides/nl-NL.md#vocal-harmony)**.
- **Teksten en duetten:** schrijf een tekst vanuit één zin of haal hem uit een opname; regels voor een man, een vrouw of beiden.
- **Vintage masteringrack en 3D Space:** EQ, compressor en limiter in realtime; ruimtelijk geluid op koptelefoon en 5.1.
- **Stems en DAW:** splits een take in sporen, of bewaar hem als zip met audio, stems, MIDI en partituur.
- **Een bibliotheek:** spaces, sterren, notities en takebestanden die een take met zijn opname delen.
- **Afbeeldingen bij songs** met lokale modellen of je eigen externe LLM, en een **MCP-server** voor AI-agents.
- **Een takepaneel en een editor:** het linkerpaneel toont hoe de gekozen take gemaakt is, en een groot venster, in drie kolommen of in stappen, is waar takes gemaakt en veranderd worden.
- **Vijftien talen:** de app en de handleiding, automatisch vertaald.
- **Voorbeeld-LoRA's en -songs**, gemaakt met Yeufonic: **[voorbeelden](https://yeufonic.com/examples/)**.

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

[![Vocale harmonie op gekozen woorden](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Alles draait op één computer, in twee delen: de app en de engine. Geen cloud en geen accounts; een externe LLM voor teksten is optioneel.

## Vereisten

- Een NVIDIA-GPU met 12 GB VRAM of meer wordt aanbevolen, met 16 GB RAM. Een kaart met 8 GB is het proberen waard; voor kleinere kaarten is er het INT8-model of de engine yue2.cpp.
- Lokaal een LoRA trainen vraagt in de praktijk 16 GB VRAM en 32 GB RAM (8 GB VRAM met het INT8-model).
- Ongeveer 30 GB vrije schijfruimte, meer naarmate de bibliotheek groeit.
- Een Mac met Apple silicon kan alles, ook LoRA's trainen, maar veel trager dan een NVIDIA-kaart: zie **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Native Linux:** Installeer Yeufonic zonder Docker. Zie **[Native Linux](app/static/guides/nl-NL.md#native-linux)**.
- **Docker (Linux en Windows WSL2):** Installeer en draai Yeufonic met Docker. Zie **[Snel starten met Docker](#snel-starten-met-docker)** en de [Engelse README](README.md#quick-start).

## Op Windows, zonder Docker

Een klein installatieprogramma zet Yeufonic native op, zonder Docker, zonder WSL en zonder beheerdersrechten. Download het bij de **[nieuwste versie](https://github.com/yeufonic/yeufonic/releases/latest)** en start het: het controleert je pc voordat het ongeveer 27 GB downloadt, vooral de modellen. Een nieuwer installatieprogramma werkt een bestaande installatie bij. Windows 10 22H2 of Windows 11 (64-bit), NVIDIA-kaart uit de RTX 30-serie of nieuwer.

## Snel starten met Docker

Op Linux, of Windows met WSL2, met Docker en de NVIDIA Container Toolkit:

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # ongeveer 19 GB, maakt ook de mappen aan
docker compose up -d --build
```

Open daarna <http://localhost:8090>. De opties (het kleinere model, yue2.cpp, beeldmodellen waaronder FIBO 2.0, stijl-LoRA's) staan in de [Engelse README](README.md#quick-start).

## Op Linux, zonder Docker

Op een Linux-pc met een NVIDIA-GPU draait Yeufonic ook native zonder Docker (met ComfyUI of yue2.cpp): zie **[linux/README.md](linux/README.md)**.

## Meer

- **[De volledige handleiding in het Nederlands](app/static/guides/nl-NL.md)**, ook in de app onder Help.
- **[Voorbeeldsongs en LoRA's](https://yeufonic.com/examples/)**, gemaakt met Yeufonic.
- Fouten en wensen: [GitHub Issues](https://github.com/yeufonic/yeufonic/issues) (liefst in het Engels).

## Licentie

Yeufonic valt onder een licentie voor persoonlijk, niet-commercieel gebruik: zie [LICENSE](LICENSE). Modellen, LoRA's en andere onderdelen hebben hun eigen licenties; de [Engelse README](README.md#credits) noemt ze.
