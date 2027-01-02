<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Canzoni intere con una partitura modificabile, fatte con YuE2 sulla tua GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-it.svg" alt="canzoni da un prompt · cover delle tue registrazioni · strumentali · LoRA di stile: addestra le tue o importale · voci: addestra le tue o importale · stem e mastering" width="100%"><br>
  <img src="docs/readme/chip-engines-it.svg" alt="due motori: ComfyUI o yue2.cpp" width="50%"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-it.svg" alt="esempi su yeufonic.com" width="50%"></a><br>
  <a href="app/static/guides/it-IT.md#jam-jam"><img src="docs/readme/chip-jam-it.svg" alt="jam: prova altri stili o voci sul tuo take e passa dall’uno all’altro all’istante" width="50%"></a><a href="app/static/guides/it-IT.md#armonia-vocale-vocal-harmony"><img src="docs/readme/chip-harmony-it.svg" alt="armonie: fino a 6 armonie sovrapposte su qualsiasi take con voce" width="50%"></a><br>
  <a href="app/static/guides/it-IT.md#basi-karaoke-sperimentale-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-it.svg" alt="karaoke: togli la voce solista e canta con il testo sullo schermo" width="50%"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-it.svg" alt="video musicali: un cantante interpreta il tuo take in scene che raccontano una storia" width="50%"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=versione&labelColor=17121f&color=7b5cff" alt="versione"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=download&labelColor=17121f&color=b04dff" alt="download"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=stelle&labelColor=17121f&color=d94dc4" alt="stelle"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=ultimo%20commit&labelColor=17121f&color=ff4d94" alt="ultimo commit"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/licenza-personale%2C%20non%20commerciale-fb923c?style=flat-square&labelColor=17121f" alt="licenza: personale, non commerciale"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <b>Italiano</b> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="Guarda su YouTube il tour di 4 minuti di Yeufonic" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">Guarda su YouTube il tour di 4 minuti delle funzioni (1440p)</a> — tutta la musica del video è stata creata in locale con Yeufonic.</sub>
</p>

<p align="center">⭐ <b>Ti piace Yeufonic?</b> <a href="https://github.com/yeufonic/yeufonic">Metti una stella su GitHub</a>: aiuta altre persone a trovarlo.</p>

---

> Questa pagina è una traduzione automatica del [README in inglese](README.md). La guida è disponibile in italiano nell’app (Menu → Guida) e qui: **[guida in italiano](app/static/guides/it-IT.md)**. Gli screenshot mostrano l’app in inglese.

Un’interfaccia web per [YuE2](https://github.com/multimodal-art-projection/YuE), il modello musicale
aperto. Scrivi una canzone da un prompt o fai la cover di una tua registrazione. Crea una LoRA locale addestrata su
una raccolta di brani. In entrambi i casi modifica la partitura, poi estrai gli stem dal risultato.

- **Canzone da un prompt:** scrivi un piano della partitura da uno stile e un testo, modificalo e renderizzalo.
- **Scegli il motore:** ComfyUI con i nodi YuE2, oppure yue2.cpp (GGUF) per GPU più piccole.
- **Cover di una registrazione:** trascrivi la tua canzone, cambiane melodia e accordi, renderizza una nuova versione. Oppure fai la cover di un tuo take, con la sua partitura e il suo testo.
- **Strumentali:** costruisci la struttura sezione per sezione, o suona la partitura di una registrazione.
- **Registra una melodia:** cantala, canticchiala o suonala su uno strumento, e sviluppa poche battute in una canzone intera.
- **Importazione MIDI per cover e strumentali:** modifica MIDI con piano roll e sf2.
- **Piano roll:** disegna una melodia o suonala su una tastiera MIDI o su quella del computer, modifica melodia, strumento e accordi come livelli, e lascia che YuE2 scriva il resto della canzone.
- **Uno stile da una registrazione:** **Estrai lo stile** sente il genere, gli strumenti, l'atmosfera e il tempo di un brano e scrive lo stile per te.
- **LoRA di stile:** usa quelle pubblicate o, con il motore ComfyUI, addestra le tue da una cartella di canzoni.
- **Voci registrate:** addestra una voce dal tuo canto o dal cantante di un corpus, e fai cantare qualsiasi take con quella voce (Docker e Windows); vedi [Voci registrate](#recorded-voices).
- **Jam:** dai ai tuoi take un’altra piega senza fermare la musica: cambia suono, atmosfera, tempo o cantante, genera passate brevi che mantengono melodia e accordi della canzone, e tieni quella che ti piace; vedi [Jam](#jam).
- **Riproduci durante il render:** un nuovo brano inizia a suonare mentre il resto è ancora in lavorazione, così puoi fermare quello che non ti piace senza aspettare.
- **Rifinisci:** togli da qualsiasi take gli artefatti che un render neurale può lasciare (squittii, fischi, un luccichio vetroso, fruscio), e confronta l’originale, il take rifinito e ciò che è stato tolto, con uno spettrogramma e loop che seguono le impostazioni mentre le cambi; vedi [Rifinisci](app/static/guides/it-IT.md#rifinisci-refine).
- **Karaoke (sperimentale):** genera basi di accompagnamento per cover senza voce solista o promuovi qualsiasi stem `instruments` separato in un take karaoke, filtrale separatamente nella libreria, allinea forzatamente i testi direttamente alla forma d’onda vocale in oltre 1.130 lingue con **Sincronizza con l’audio** (MMS-FA + uroman), canta con il visualizzatore **Karaoke** (inclusa una traccia opzionale di **Voce guida** con fader di bilanciamento stile mixer al passaggio del mouse) ed esporta **video MP4 karaoke** sincronizzati con sfondi personalizzati, titoli e conti alla rovescia; vedi [Basi karaoke](app/static/guides/it-IT.md#basi-karaoke-sperimentale-karaoke-backing-tracks-experimental).
- **Testi:** scrivine una bozza a partire da una frase, o estraili da una registrazione.
- **Duetti:** assegna un uomo, una donna o entrambi a qualsiasi riga del testo, e la melodia viene scritta dove canta quella voce.
- **Video musicali:** fai un video per qualsiasi take: un cantante con le labbra che seguono le parole, scene che raccontano una storia e tagli a tempo con la musica, tutto sul tuo PC (scheda NVIDIA, motore ComfyUI); vedi [Video musicali](#music-videos).
- **Lingue:** l’app e la sua guida in quindici lingue, tradotte automaticamente: inglese (USA e Regno Unito), cinese semplificato e tradizionale, giapponese, coreano, tedesco, olandese, francese, italiano, russo, spagnolo (Spagna e America Latina) e portoghese (Brasile e Portogallo).
- **Rack di mastering vintage:** un channel strip scheuomorfo con bus **Master** e **Voce** (bilanciamento del volume dal vivo tra voce e base e funzione Solo, con riutilizzo automatico delle metà conservate delle voci registrate o degli stem separati), un EQ in stile 1073, un equalizzatore parametrico a sette bande sopra uno spettro in tempo reale, un compressore 76-LN, **501 Chorus Echo** (delay a nastro multitestina con Sound-on-Sound e BPM Sync, chorus stereo BBD e riverbero a molla con vasca a 3 molle), uno stereo imager, **Riverbero di mastering 480L** e un limiter 670 con calore valvolare.
- **Spazio 3D:** un modulo del rack di mastering che colloca un take intorno a te in cuffia, dal mix o stem per stem, e lo salva per le cuffie o in 5.1 (FLAC o AC-3) per gli altoparlanti surround.
- **Un server MCP (spento per impostazione predefinita):** lascia che un agente di IA come Claude Code crei canzoni, cover e strumentali, le faccia cantare nelle tue voci registrate, aggiunga armonie vocali, le provi in altri modi, ci faccia jam sopra, dia loro delle immagini, le raccolga in playlist e riordini la libreria, con parole tue. Vedi [Usare Yeufonic da un agente di IA](app/static/guides/it-IT.md#usare-yeufonic-da-un-agente-di-ia-mcp-using-yeufonic-from-an-ai-agent-mcp).
- **Stem:** separa qualsiasi take in voce, batteria, basso e altro, oppure in voce e una base strumentale, usando il classico Demucs o il **RoFormer** opzionale (BS-RoFormer e Mel-Band RoFormer Karaoke per conservare i cori), e promuovi uno stem `instruments` direttamente in un take karaoke.
- **Per una DAW:** salva un take come un unico zip con audio, stem, MIDI, partitura e griglia degli accordi.
- **Una libreria:** spazi, preferiti e le impostazioni di ogni take conservate, così lo si può rifare.
- **Un pannello del take e un editor:** il pannello a sinistra mostra come è nato il take selezionato, e una grande
  finestra, in tre colonne o a passi, è dove i take si creano e si modificano.
- **Immagini delle canzoni:** crea immagini per canzoni e album con modelli locali (Flux.2, Gemma) oppure, per una qualità migliore, collega la tua API di un LLM esterno.
- **Windows senza Docker:** un programma di installazione che configura tutto in modo nativo, per chi
  preferisce non usare Docker.
- **macOS:** un’immagine disco per Mac con Apple silicon che configura tutto in modo nativo e gira sulla
  GPU del Mac tramite Metal, con entrambi i motori, l’addestramento delle LoRA, le LoRA di stile e le voci registrate. È molto
  più lento di una scheda NVIDIA: vedi
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Linux nativo:** installa Yeufonic senza Docker. Vedi **[Linux nativo](app/static/guides/it-IT.md#native-linux)**.
- **Docker (Linux e Windows WSL2):** installa ed esegui Yeufonic in Docker. Vedi **[Avvio rapido](#quick-start)**.
- **[Installare, aggiornare, cambiare](#install-update-change):** il passo unico per ciascuna cosa, su ogni piattaforma.
- **LoRA e canzoni di esempio create con Yeufonic:**  **[esempi](https://yeufonic.com/examples/)**

Tutto gira su una sola macchina, in due parti: l’app e il motore. Con Docker sono due
container; il programma di installazione per Windows esegue le stesse due parti in modo nativo. Niente cloud e niente account; un
LLM esterno per i testi è facoltativo.

    browser  ->  app  (questo progetto)              http://localhost:8090
                   |
                   v
                 motore  (ComfyUI + i nodi YuE2, o yue2.cpp)  gestisce la GPU

<a id="install-update-change"></a>
## Installare, aggiornare, cambiare

| | Installare | Aggiornare | Cambiare il motore, la dimensione del modello o i componenti aggiuntivi |
|---|---|---|---|
| **Windows** | Esegui `Yeufonic-Setup-<version>.exe` dall’[ultima versione](https://github.com/yeufonic/yeufonic/releases/latest) ([altro](#on-windows-without-docker)) | Esegui il programma di installazione più recente. L’app te lo propone quando ce n’è uno | Esegui di nuovo il programma di installazione e scegli diversamente |
| **Linux nativo** | Esegui `yeufonic-<version>-linux-x86_64.run` dall’[ultima versione](https://github.com/yeufonic/yeufonic/releases/latest) ([altro](app/static/guides/it-IT.md#native-linux)) | Esegui il `.run` più recente | `yeufonic setup` |
| **Mac** | Trascina `Yeufonic.app` dall’immagine disco in Applicazioni ([altro](https://yeufonic.com/macos/)) | Trascina l’app più recente sopra quella vecchia | Chiudi Yeufonic, poi `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` con ciò che vuoi cambiare, ad esempio `--engine yue2cpp` |
| **Docker** | `git clone`, `sh scripts/fetch-models.sh`, `docker compose up -d --build` ([altro](#quick-start)) | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` con ciò che vuoi cambiare, ad esempio `--cpp` o `--low-vram`, poi `docker compose up -d --build` |

Un aggiornamento conserva la tua libreria, le impostazioni, le LoRA, i modelli e le tue scelte, e scarica solo ciò che è cambiato.

Se ti piace usare questa app, lasciale una ⭐️, e se vuoi offrirmi un caffè, usa [Buy Me a Coffee](https://buymeacoffee.com/dynamohum).

<a id="what-it-looks-like"></a>
## Com’è fatta

La cover di una registrazione: la finestra dell’editor sulla sua pagina Partitura, con la partitura trascritta e la sua griglia
degli accordi:

[![Cover di una registrazione](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

La libreria a tutta larghezza della finestra con schede ampie, e il pannello del take a sinistra che mostra come è nato il take
selezionato. Le schede sono più larghe, con spazio per una parte maggiore del titolo e del prompt; passa il mouse sul titolo, sulle impostazioni o
sul prompt di una scheda per leggerli per intero. Si parte con le schede compatte, e la freccia accanto al pannello
lo ripiega:

[![Layout ampio](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

Lo stesso con il tema **Chiaro**, uno dei cinque in Impostazioni → Tema:

[![Tema chiaro](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

Scrivere una canzone da un prompt, nelle tre colonne dell’editor:

[![Scrivere una canzone](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

Scrivere uno strumentale, con la struttura costruita sezione per sezione:

[![Strumentale](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

Il mastering di un take:

[![Mastering di un take](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

Armonia vocale sulle parole che scegli: una terza sopra su gran parte di un ritornello, una terza sotto solo alla fine delle sue
righe:

[![Armonia vocale sulle parole scelte](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Organizzare playlist e canzoni preferite: raccogli i take che ami in raccolte personalizzate, sfoglia i brani tra i preferiti, ordina le colonne facendo clic sulle intestazioni e salta direttamente allo spazio di qualsiasi brano nella libreria:

[![Playlist](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

Per sentire cosa produce, ci sono canzoni di esempio in **[examples](examples/)**, fatte con LoRA di stile
addestrate nell’app. Si ascoltano su quella pagina, e gli MP3 si possono scaricare.

<a id="what-it-does"></a>
## Cosa fa

- **Cover di una registrazione.** Carica una canzone, trascrivila una volta, modifica melodia e accordi, renderizza.
  Oppure scegli una canzone da uno dei tuoi corpus: la sua analisi ha già la partitura e il testo.
  Oppure uno dei tuoi take (Salva → **Usa come registrazione**), con la sua partitura e il suo testo, senza occupare spazio in più.
  Va bene anche un file video: il suo audio viene tenuto come registrazione.
  La trascrizione viene memorizzata per ogni registrazione, quindi un nuovo rendering passa direttamente alla musica.
- **Senti cosa canta la registrazione.** Una cover ha bisogno di un testo. **Estrai il testo** separa la voce,
  la ascolta e dispone le righe sotto le sezioni della partitura. Si fa su richiesta, non
  ogni volta. La voce viene separata, e le sue parole ascoltate, sulla GPU quando il motore ha Demucs e Whisper, altrimenti sulla CPU.
  Configura Yeufonic per usare un LLM esterno per una precisione ancora maggiore.
- **Canzone da un prompt.** Scrivi un piano della partitura da stile e testo, leggilo, correggilo, renderizzalo.
  Un nuovo piano costa pochi secondi, quindi scartare una brutta melodia costa poco.
- **Jam.** Prova altri take di una canzone finita senza fermare la musica: cambia suono, atmosfera, tempo o
  cantante, genera passate brevi che mantengono melodia e accordi, e tieni quella che ti piace. Vedi [Jam](#jam).
- **Stessa melodia, nuove parole.** Cambia le parole di un take che ti piace, lascia spuntato **Mantieni questa melodia**,
  e la sua partitura viene cantata con le nuove parole come nuovo take con lo stesso seed. Un nuovo piano sarebbe una nuova melodia.
- **O nessuna partitura.** In Modalità, *senza partitura* canta le parole senza piano: YuE2 scrive melodia e accordi mentre
  canta, come faceva il YuE originale, per una canzone che si muove diversamente da una pianificata.
- **Armonia vocale.** YuE2 canta una sola linea. Scegli le voci d’armonia per le sezioni che vuoi (una terza sopra nei
  ritornelli, per esempio, e una sesta sotto), imposta il livello di ogni voce e la sua posizione da sinistra a destra, ascolta una sezione prima
  di tenerla, e su un take finito scegli proprio le parole che canta ogni voce. *Raddoppio* è la voce principale registrata due volte, come
  farebbe una copia su nastro, e una sezione può allargare le due, la principale a sinistra e il raddoppio a destra; la principale stessa si può
  abbassare o alzare e spostare a sinistra o a destra. Una nuova canzone o cover le riceve mentre viene
  renderizzata; un take finito dà un nuovo take con le armonie. Sono
  cantate dalla voce del take stesso o, su un take con una voce registrata, da quella di YuE2. Oppure scrivi l’armonia nota per nota nella
  traccia Armonia del piano roll, solo sulle parole che vuoi. Ogni voce d’armonia può essere uno stem a sé, per una
  DAW. Vedi *Armonia vocale* nella guida.
- **Scegli quanto sono audaci gli accordi.** YuE2 tende a scrivere un unico giro di quattro accordi per tutta la
  canzone. Il cursore Armonia, da Familiare a Fuori tonalità, spinge il pianificatore verso accordi che non ha
  appena usato, senza rompere la struttura della canzone.
- **Strumentali.** Una terza modalità: entrano stile e struttura, esce una canzone senza voce. Costruisci la
  struttura sezione per sezione, dai una durata a ogni sezione, o lascia decidere a YuE2. Si usa insieme alla
  LoRA ar_lora_inst_v3abc_comfyui.safetensors di Mothersuperior. Oppure scegli una registrazione, e la sua
  partitura viene suonata, sezioni comprese, con qualsiasi melodia cantata suonata da uno strumento.
- **Scrivi bozze di testi e stili con un LLM.** Di’ di cosa parla la canzone e scegli una struttura per **Scrivi testo**,
  oppure scrivi una breve idea nel riquadro Stile e premi **Scrivi stile** per espanderla in un prompt di stile musicale ricco
  e dettagliato (sottogenere, strumenti, ritmo, tempo, produzione, atmosfera e voce). Entrambi usano Gemma 4 in locale o l’LLM
  esterno configurato nelle Impostazioni.
- **Scegli l’interpretazione.** Sei modi di renderizzare la stessa partitura, da Serrata ad Ampia, e
  **Variazioni** renderizza un take in tutte le altre, così puoi confrontarle a orecchio.
- **Scegli la voce.** I chip impostano femminile, maschile o duetto e un carattere vocale. YuE2 non ha un
  parametro per la voce, quindi i chip scrivono nel testo dello stile, e il take conserva la scelta.
- **Rifinisci un take.** Un pannello **Avanzate** nell’editor imposta, per ogni take, la tonalità e il tempo in cui viene
  spostato il piano, i passi di diffusione del rendering, le abitudini armoniche del pianificatore, e il volume e la
  dissolvenza del file finito. **Ripristina predefiniti** li rimette com’erano.
- **Addestra una LoRA dalle tue canzoni.** Prepara un corpus da una cartella di canzoni, di un solo artista,
  di un solo genere o di pochi artisti simili, e addestra da esso una LoRA di stile. Funziona meglio in una
  canzone da un prompt, dove è la LoRA a scrivere la melodia. Vedi più sotto «Addestrare una LoRA».
- **Fai cantare un take con una voce registrata.** Addestra una voce da registrazioni di qualcuno che canta — le tue, cantate nel
  registratore integrato, o il cantante di un corpus — e un take che la usa viene renderizzato come sempre, poi la sua voce viene
  separata e ricantata con quella voce sopra il resto. Facoltativo: gira in un container a sé (vedi più sotto «Voci
  registrate»).
- **Ascolta ogni fase dell’addestramento di una LoRA.** Un addestramento salva un checkpoint ogni 50 passi.
  **Checkpoint** renderizza la stessa canzone una volta su ciascuno di essi, con un solo seed, come take che prendono il nome
  dal loro passo. Ognuno ha il suo gusto per melodia e struttura, pur mantenendo lo stile e il suono
  su cui la LoRA è stata addestrata.
- **Appoggiati a una LoRA di stile.** Metti i file addestrati da altri in `models/loras/` e scegline uno
  da un elenco, con intensità separate per la partitura e per il suono. Vedi più sotto «LoRA di stile».
- **Leggi la partitura in tre modi.** Espandi apre un editor a grandezza piena, con la ricerca e sostituzione degli accordi
  accanto, e tre viste sotto: una griglia degli accordi, una vera notazione su pentagramma e il testo con gli accordi di ogni
  sezione. I simboli degli accordi stanno tra virgolette doppie. Correggine uno ovunque con trova e
  sostituisci, o modifica a mano qualsiasi singolo accordo nella partitura.
- **Ascolta un piano ed esportalo.** La scheda **Notazione** della finestra Partitura suona il piano come l’hai
  modificato, evidenziando la nota corrente e suonando ogni linea con uno strumento nominato dallo
  stile — una chitarra, un pianoforte, gli archi, un synth — e la batteria quando lo stile la richiede. **Scarica
  MIDI** salva la partitura per una DAW, una traccia per ogni parte: le linee della voce e degli strumenti, gli
  accordi con il loro basso, e la batteria quando lo stile la richiede, ognuna con il suo strumento General MIDI.
- **Registra una tua melodia.** Canta o canticchia in un microfono (con autotune facoltativo), oppure suona una
  melodia su uno strumento come una chitarra collegato a un’interfaccia audio, con metronomo, conteggio iniziale e
  ascolto in cuffia (per il minimo ritardo, usa invece il monitoraggio a latenza zero della tua
  interfaccia audio). **Sviluppa in canzone completa** fa scrivere a YuE2 un’intera canzone attorno a quelle poche battute,
  la tua melodia in ogni ritornello, cantata dalla voce che scegli, con parole che scrivi tu o di cui fai fare una bozza.
- **Importazione e ascolto MIDI.** Trascina un file Standard MIDI (`.mid`, `.midi`) nella modalità Cover
  per generare take diversi, spesso stravaganti, di melodie originali. L’app suddivide le tracce in
  melodia vocale, accompagnamento e accordi, estrae i testi incorporati e offre un ascolto in alta fedeltà
  tramite FluidSynth e i SoundFont General MIDI inclusi (`.sf2`).
- **Stem.** Estrai voce, batteria, basso, altro e, se vuoi, chitarra e pianoforte, sulla GPU nella
  coda del motore quando ha Demucs, altrimenti sulla CPU. Oppure separa solo la voce e gli
  strumenti, per una base strumentale.
  Scaricali uno per uno o in uno zip.
- **Spazi.** Tieni i take separati per progetto: uno spazio per canzone, per album o per gli abbozzi. Crea,
  rinomina ed elimina gli spazi, e sposta un take dall’uno all’altro.
- **Valori di campionamento in numeri.** Varietà del piano e l’Interpretazione impostano per te il campionamento del modello; Avanzate+ →
  Campionamento permette di impostare a mano temperature, top_p, top_k e repetition_penalty per l’una o l’altra fase, un valore alla volta.
- **Note sui take.** Annota qualche parola tua su qualsiasi take: a cosa serve, la parte da tenere, cosa tagliare. La
  ricerca trova i take dalle loro note, e il file della ricetta di un take porta con sé la sua nota.
- **La ricetta di un take come file.** Salva parole, partitura, seed e impostazioni di un take in un piccolo file, da solo o accanto
  all’audio e, per una cover, alla sua registrazione, e importalo come lo stesso take su uno qualsiasi dei due motori: per conservare una ricetta o
  per condividerla con un altro utente di Yeufonic. Una cover salvata con la sua registrazione arriva completa, collegata a quella registrazione,
  e l’armonia vocale di un take viene con lei.
- **Salva un take come video.** Un take con un’immagine si può salvare come MP4 che mostra l’immagine per tutta la durata
  della canzone, e che le app di messaggistica come WhatsApp inviano e riproducono come video anziché come file.
- **Salva un take per una DAW.** Un solo zip con il take in WAV a 24 bit, i suoi stem, la partitura in MIDI e ABC, una
  griglia degli accordi con tempo e tonalità, e la ricetta, per proseguire in una DAW.
- **Traccia click con rilevamento del beat (C).** Attiva o disattiva **C** accanto al lettore (o premi **C**) per ascoltare un click
  woodblock dal vivo che segue il tempo reale del take (con i battiti forti accentati), oppure spunta **Includi traccia click** in **Salva**
  per includere nel download un MP3 allineato a 0:00 (compresso in zip insieme a FLAC, WAV, MP3 o Video, inserito direttamente nello zip
  **Per una DAW**, o salvato da solo quando non è selezionato alcun formato). Gira
  sulla CPU con Beat This! (MIT), risolve l’ambiguità di tempo 2× / ½× usando l’intestazione `Q:` della partitura quando presente,
  e memorizza i battiti nella cache accanto all’audio. Regola il suo livello (20%–200%) in **Impostazioni → Audio, take e stem**.
- **Prova ancora e Confronta.** Renderizza di nuovo un take con una serie di nuovi seed, o con altre intensità del
  pianificatore della LoRA, poi riproduci quelli che spunti uno contro l’altro dallo stesso punto della canzone, con
  volume pareggiato e un ascolto alla cieca facoltativo.
- **Take conservati dentro il take da cui sono nati.** I take creati da Variazioni, Prova ancora e Checkpoint
  restano dentro il take da cui sono stati fatti, così uno spazio elenca canzoni anziché ogni
  rendering di ciascuna. Un pulsante che compare sulla scheda quando il take ne contiene li apre in un
  pannello sotto di essa, dove ognuno è un take come gli altri e può essere tirato fuori per stare da solo.
- **Un’immagine per ogni take.** Ogni nuovo take riceve un’immagine della canzone, mostrata dietro la scheda del take,
  in cima al pannello del take e dietro l’editor (disegnata su questo PC, aspetta che la canzone sia pronta, quindi non la
  rallenta mai): una descrizione viene ricavata da titolo, stile e parole iniziali, senza LLM, poi
  FLUX.2 klein, FLUX 3 klein o FIBO 2.0 la disegna su questo PC in pochi secondi (opzioni di installazione o comandi di supporto; FLUX.2 klein 9B e
  ComfyUI FLUX 3 klein si possono aggiungere a mano con le istruzioni passo passo nella guida) oppure lo fa il modello di immagini del LLM esterno, e il suo sfondo viene rimosso. Il pulsante **Immagine** dell’editor ne crea una nuova o torna
  allo sfondo semplice. Senza nessuno dei due modi per disegnare, non ci sono immagini.
- **Lo Studio artwork (A).** Dai forma all’immagine di un take: un prompt guidato (lo stile predefinito o il tuo, il titolo,
  lo stile e le parole da cui attingere, un titolo scritto dal modello, l’usura della copertina) oppure un tuo prompt inviato così com’è; testo
  sovrapposto all’immagine (un titolo, una riga per l’artista e altro), con caratteri, colori, un bordo da copertina e posizionamento a trascinamento,
  modificabile anche dopo il salvataggio e utilizzabile sugli altri take di uno spazio; chi scrive il prompt, il generatore di immagini e il
  seed per questa immagine; caricamento o download della copertina, con o senza testo. Le immagini precedenti restano in
  **Copertine precedenti**, fino a dodici, da guardare e ripristinare, testo compreso. Un FLAC o MP3 salvato dal take
  porta con sé la copertina e l’artista.
- **Una libreria.** Ogni take conserva partitura, stile, testo, seed e impostazioni, così può essere
  riprodotto, rielaborato, messo tra i preferiti o eliminato. Cerca per titolo, stile, testo o LoRA, in uno spazio o
  in tutti. Spunta più schede e un solo pulsante le elimina tutte. Singoli tasti agiscono sul take scelto:
  mastering, modifica, dettagli, normalizza, Variazioni, Prova ancora, preferito ed elimina.
- **Un lettore sempre presente in ogni vista.** Una vera forma d’onda su cui fare clic per spostarti, precedente e successivo nella
  libreria (o tra le passate della Cronologia dei Roll in Jam), salti di dieci secondi, ripetizione, loop A–B, velocità e volume, e una dissolvenza in chiusura per un take che finisce di colpo (udibile durante l’ascolto, scritta in un file salvato), con scorciatoie da tastiera. Il lettore in basso resta visibile e senza interruzioni quando apri o chiudi Jam o l’editor, e un clic sul titolo in riproduzione in basso a sinistra (che pulsa mentre l’audio suona) porta sempre direttamente al take in riproduzione — o riapre la sua pagina Jam quando sta suonando una passata di Jam. I pulsanti **C**, **J** e **A** accanto attivano o disattivano la traccia click con rilevamento del beat oppure aprono il take scelto in Jam o nello Studio artwork, e si illuminano quando il click è attivo o quando il take ha passate di Jam o un’immagine.
- **Playlist e canzoni preferite.** Raggruppa i take in playlist personalizzate e sfoglia le tue canzoni preferite in una
  vista dedicata. Ordina per titolo, durata o data di aggiunta, fai clic sul titolo di una canzone per saltare direttamente al suo
  spazio nella libreria, e riproduci i brani direttamente con i controlli che compaiono passando sull’immagine.
- **Visualizzatore audio e testo a schermo.** Un visualizzatore espandibile mostra barre di frequenza in tempo reale,
  un oscilloscopio della forma d’onda o visualizzazioni circolari delle frequenze accanto a una vista del testo scorrevole,
  con temi di colore configurabili — o il marchio stesso di Yeufonic, che respira con la musica. **Nessuno**
  mostra solo l’immagine del take, ferma, per un computer per cui le scene in movimento sono troppo pesanti.
- **Avvisato quando esce una versione più recente.** Ogni quattro ore l’app chiede al proprio sito se esiste una versione
  più recente — una sola richiesta, nient’altro lascia il computer. Quando c’è, una discreta pillola accanto alla
  versione e **Cerca aggiornamenti** nel menu propongono il programma di installazione (Windows) o i due comandi
  che aggiornano una copia Docker. Entrambi si possono disattivare nelle Impostazioni.

<a id="jam"></a>
## Jam

Jam serve a provare altri take di una canzone che hai già, senza fermare la musica. Aprilo da un take (**Jam** nel
pannello del take, o **J**), e quel take è il **Seed**. Jam condivide il lettore in basso — aprire o chiudere Jam non interrompe mai la riproduzione, e un clic sul titolo pulsante di una passata in riproduzione in basso a sinistra ti riporta direttamente alla sua pagina Jam da qualsiasi punto dell’app. Cambia il suono (generi, strumenti, produzione e ritmo,
ognuno con la sua intensità, oppure uno stile salvato o una LoRA), l’atmosfera su un riquadro da Scuro a Luminoso e da Calmo a Energico, il
tempo, il cantante (con un pulsante **Testo** nella riga Voce per ritoccare le parole di ogni passata, o **Scrivi testo** per parole nuove), e premi **Roll**, oppure il dado accanto per un nuovo seed con tutte le impostazioni mantenute. Una passata breve mantiene melodia e accordi della canzone e li suona con il nuovo
suono, subentrando mentre l’ultima va in loop. **Plan & Roll** scrive invece un nuovo arrangiamento, per un cambiamento più grande del
suono. **Sincronizza** nella **Cronologia dei Roll** (attivo per impostazione predefinita quando ci sono due tracce) passa all’istante tra il Seed e qualsiasi passata esattamente nello stesso punto della riproduzione (con il pulsante **Riproduci** di ogni scheda, i pulsanti **Precedente / Successivo** del lettore, **Maiusc+Sinistra / Maiusc+Destra**, oppure **0** per il Seed, **1–9** per **Passata #1–#9** e **Maiusc+0–9** per **Passata #10–#19** — e abbinalo al loop **A–B** del lettore per confrontare una singola sezione). Fai clic su una passata per costruirci sopra la successiva, aprine una nell’editor per rifinirla in un take a sé, e renderizza quella che ti piace come canzone completa nel tuo spazio:

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

La [guida](app/static/guides/it-IT.md#jam-jam) ha i dettagli.

<a id="music-videos"></a>
## Video musicali

Trasforma un take in un video musicale. Di’ chi canta, scegli un look, e l’app scrive una storia per la canzone, ne
disegna le scene e le filma un’inquadratura alla volta, con le labbra del cantante che seguono le parole. Puoi leggere
la storia, rivedere ogni scena prima che si filmi qualcosa e rifare una sola inquadratura senza ripetere il resto. Ci
sono esempi su **[yeufonic.com/videos](https://yeufonic.com/videos/)** e su [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M).

Servono il motore ComfyUI e una scheda grafica NVIDIA, su Windows, Linux o Docker, e circa 60 GB di spazio libero su
disco. È stato provato su una RTX 4070 Ti SUPER con 16 GB di memoria video, in un PC con 64 GB di RAM. Il modello
video è più grande della memoria di quella scheda, quindi ComfyUI ne tiene una parte nella RAM del PC. Anche le schede
più piccole ce la fanno, ma molto più lentamente: un utente ha creato video di canzoni intere su una RTX 4060 con 8
GB, in un PC con 32 GB di RAM. Come indicazione, il video di una canzone di 3 minuti richiede circa 30-40 minuti sulla
scheda da 16 GB, mentre quella da 8 GB ha impiegato circa 30 minuti per ogni minuto di canzone.

Il modello video, LTX-2.5 di Lightricks, è un download facoltativo di 40 GB che aggiunge l’installer: spunta
**Music videos (LTX-2.5)** su Windows, sceglilo in `yeufonic setup` su Linux, oppure esegui
`sh scripts/fetch-models.sh --videos` con Docker. La guida lo spiega passo per passo, insieme a un primo video:
[Video musicali](app/static/guides/it-IT.md#video-musicali-music-videos).

<a id="style-loras"></a>
## LoRA di stile

Una LoRA è un piccolo file che spinge YuE2 verso un suono: un genere, una tradizione, uno stile di produzione.
Mettine una in `models/loras/` e premi **Ricarica**, oppure usa **Installa**, e comparirà nell’elenco **LoRA
di stile** nelle impostazioni del suono dell’editor, in tutte e tre le modalità. **Scarica** la passa a qualcun
altro. Eccola nell’editor, scelta, con le sue intensità e la sua parola chiave nello stile:

[![LoRA di stile](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

Di solito sono file pubblicati da altri, per esempio su Hugging Face, e
il compito dell’app è renderli utilizzabili senza dover sapere come sono fatti:

- **Due intensità, perché una LoRA ha due metà.** *Pianificatore* dà forma a ciò che viene suonato: il piano della
  partitura — forma, armonia, fraseggio — e poi la musica che un rendering ne ricava. *Suono* dà forma all’audio. Un file che
  contiene una sola metà ha l’altra intensità disattivata, e un file che questo motore non può caricare viene
  indicato come tale nell’elenco invece di fallire in silenzio dentro un rendering.
- **La parola chiave è gestita per te.** La maggior parte di questi file fa ben poco se il testo dello stile
  non comincia con la parola su cui sono stati addestrati. Scegliere una LoRA mette la sua parola chiave all’inizio dello
  Stile, cambiarla la sostituisce, e Nessuno la toglie.
- **Ognuna dice cos’è.** L’elenco è raggruppato per autore della pubblicazione, e ogni voce riporta la descrizione
  del suo autore e le intensità consigliate, nell’opzione e in un suggerimento. Una LoRA tua
  ottiene lo stesso con un `.txt` accanto: nella prima riga il nome, una riga `Trigger:`, poi la
  descrizione.

La [guida](app/static/guides/it-IT.md#lora-di-stile-style-loras) ha i dettagli, compresi i link a LoRA di terze parti
che puoi importare in Yeufonic.

<a id="recorded-voices"></a>
## Voci registrate

Una voce registrata è la voce di un cantante, addestrata su registrazioni in cui canta: le tue, o quelle del cantante di un corpus. Apri
**Voci** dal menu per crearne una, poi sceglila nel campo **Voce registrata** dell’editor, in tutte e tre le modalità. Un
take che la usa viene renderizzato come sempre; poi la sua voce viene separata dalla base, ricantata con quella voce e
rimixata. Ecco una voce fatta con le registrazioni di qualcuno, addestrata, con le sue impostazioni e ciò da cui ha imparato:

[![Voci registrate](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

È facoltativa. Con Docker gira in un container a sé accanto al motore:

```sh
sh scripts/fetch-models.sh --voice      # circa 1,1 GB in models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **La tua voce, o il cantante di un corpus.** **Nuova voce** crea una voce da registrazioni oppure una addestrata sulle
  canzoni di un corpus. Una voce da registrazioni le raccoglie nella sua pagina: **Registra…** apre il registratore integrato e aggiunge
  ogni take mentre viene cantato, mai con autotune; **Carica…** accetta file audio; **Dalla libreria…** aggiunge registrazioni
  che hai già, come una voce registrata per una cover, senza copiarle. Una decina di minuti di canto
  su tutta la tua estensione bastano e avanzano, e la pagina tiene il conto.
- **Si separa solo ciò che va separato.** Ogni registrazione dice se è una voce sola o una canzone con una
  base. Una voce sola, come una cantata nel registratore, viene usata così com’è, il che è più veloce e dà una
  voce più pulita; una canzone viene prima separata con BS-Roformer.
- **Impostazioni che appartengono alla voce, e al take.** **Ottava** sposta la voce in alto o in basso per un cantante la cui
  estensione è lontana da quella del take, **Livello della voce** e **Livello degli strumenti** regolano l’equilibrio del remix, e
  **Somiglianza** quanto resta fedele ai suoni propri del cantante (più alta suona più simile a lui, e può suonare più
  elaborata; al 100% le parole che il cantante non è mai stato sentito cantare possono uscire confuse, e una riga sotto lo dice).
  **Gate coda** attenua dolcemente le code di riverbero deboli e i rientri a fine frase, **Soglia voce** stabilisce quanto deve essere sicuro
  il rilevatore di intonazione prima di cantare un frame come nota intonata, e **Soglia grave** segna le frequenze sotto la nota
  più grave del cantante come non intonate — alzare **Gate coda** (*Salda* / *Serrata*) e **Soglia voce** (*Rigida* / *Molto rigoroso*) elimina
  gli artefatti gravi simili a gemiti alla fine delle righe cantate. Sono i valori predefiniti della voce nella sua pagina; sia l’editor sia
  **Jam** mostrano tutte e tredici le impostazioni sotto la voce scelta per cambiarle per un take, e un file di take le porta con sé.
- **Ascoltala prima che il take sia fatto.** **Formante** rende la voce più grande e scura o più piccola e brillante, mantenendo
  l’intonazione, e **Miscela** la mescola con la voce renderizzata da cui è stata ricavata. Nell’editor, **Impostazioni** accanto alla
  voce scelta apre tutte queste opzioni, e **Ascolta** fa cantare alla voce un breve loop, di un uomo o di una donna, fatto
  con Yeufonic, a ripetizione mentre le impostazioni cambiano. **Salva come nuova voce…** conserva ciò che senti come una voce
  a sé, che condivide il modello. Le installazioni Docker ricostruiscono il servizio voce per questo (`docker compose up -d --build`).
  Loop tuoi si aggiungono ai due: una breve registrazione di una sola voce che canta da sola e asciutta, da 15 a 30 secondi, messa nella
  cartella `voice-loops` della libreria (qui `data/voice-loops`; nell’installazione Windows, dentro la sua cartella `data` a meno che
  `data_dir` non ne indichi un’altra), compare con il suo nome di file (FLAC, WAV, MP3, M4A, OGG o Opus).
- **L’addestramento aspetta il suo turno sulla GPU**, come quello di una LoRA, e mostra l’avanzamento nella pillola dei lavori. Impostazioni →
  *Addestramento delle voci* stabilisce da quanto canto impara una voce, per quante passate e l’architettura di addestramento (**RefineGAN**
  in modo predefinito, chiedendo conferma prima di scaricare i pesi se saltati in fase di installazione, oppure **HiFi-GAN**); il batch segue la
  memoria della GPU. **Scarica voce** salva una voce addestrata da dare a qualcuno, e **Importa una voce…** ne aggiunge una, o un modello
  RVC/Applio preso altrove (il suo zip, oppure i suoi `.pth` e `.index` scelti insieme). Una voce importata senza il suo indice
  può riceverlo più tardi con **Aggiungi il suo indice…**, dato che Somiglianza ne fa uso.
- **Voci già pronte.** Voci IA di esempio, modelli RVC creati da altri, si trovano su siti come
  [voice-models.com](https://voice-models.com/). **Importa una voce…** accetta lo zip così come viene scaricato.

Il risultato è una voce convertita sopra una base separata, quindi non suona fluido come una voce che YuE2 ha cantato
da sé; registrazioni pulite e asciutte danno la voce più pulita. Nell’installazione Windows è un componente del programma di installazione,
**Recorded voices**, anziché un container, e su un Mac un’opzione del setup (`setup.sh --voices`), dove una
voce si addestra e canta sulla GPU del Mac.

<a id="training-a-lora"></a>
## Addestrare una LoRA

Apri **Corpus** dal menu. L’app prepara un **corpus**: una cartella di canzoni. Di solito si tratta
di un artista o di un genere da usare per addestrare la tua LoRA. Per ogni brano la voce viene
separata, si trovano tonalità, tempo e sezioni e si scrive una bozza del testo. Poi lo esporti come
set di addestramento e ne addestri una LoRA di stile. **Esegui tutto** fa le tre cose una dopo l’altra, per
un corpus grande che preferisci non stare ad aspettare. L’addestramento occupa la GPU finché non finisce, e la
LoRA compare nell’elenco LoRA di stile, con un chip di stile per ogni canzone da cui ha imparato. L’addestramento
salva anche un checkpoint ogni 50 passi, raccolto sotto la sua LoRA nell’elenco, e il modulo **Modifica** di un corpus
li elenca addestramento per addestramento, con le loro dimensioni, per eliminare quelli che non ti servono. Ognuno dà la sua
lettura dello stile. Con la LoRA scelta, **Checkpoint** accanto a **Elimina LoRA** crea ciò che il
pannello creerebbe, una volta su ciascuno di essi, con un solo seed, così puoi confrontarli a orecchio. Per risparmiare
spazio, **Checkpoint di addestramento** nelle Impostazioni può eliminarli al termine dell’addestramento. Per condividere una LoRA, premi **Scarica** sotto il selettore: lo zip porta con sé
i suoi chip, e l’altra persona la aggiunge con **Installa**.

I tuoi corpus, un corpus per artista o genere:

[![Corpus](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

Un corpus, analizzato, esportato e addestrato, con tonalità e tempo di ogni canzone:

[![Un corpus](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

Dà il massimo in una canzone da un prompt, dove è la LoRA a scrivere la melodia. Di solito funziona meglio con Pianificatore e Suono fino a
circa 0,70, ma sperimenta per trovare il punto giusto e salvali come predefiniti per la LoRA. In una cover è la tua registrazione a dare la melodia, quindi
puoi tenere Suono più vicino a 0,50. La [guida](app/static/guides/it-IT.md#corpus-e-addestrare-una-lora-corpora-and-training-a-lora) ti accompagna
passo per passo.

Ogni canzone analizzata nei tuoi corpus è pronta per una cover: sceglila dall’elenco delle registrazioni, scegli una
LoRA e renderizza, senza aspettare trascrizione o estrazione del testo. Lo stile si compila con
quello con cui la canzone è stata appresa. Vedi
[Fare la cover di una canzone da un corpus](app/static/guides/it-IT.md#fare-una-cover-di-una-canzone-di-un-corpus-covering-a-song-from-a-corpus).

L’addestramento con il modello consigliato a piena qualità (BF16) richiede circa 12,5 GB di memoria della GPU, la maggior parte
mentre prepara le canzoni (il modello INT8 a basso consumo di memoria si addestra con circa 6 GB), e la finestra Addestra
avvisa quando ne è libera di meno.

Quanti passi dura un addestramento, e quanto può imparare, si può cambiare: vedi
[Variabili d’ambiente](#training).

È attivo per impostazione predefinita. `TRAINING_ENABLED: "0"` sull’app lo toglie, e `WITH_TRAINER=0` lascia
il trainer fuori dall’immagine del motore.

<a id="on-windows-without-docker"></a>
## Su Windows, senza Docker

Un piccolo programma di installazione configura Yeufonic in modo nativo su Windows.
Non servono Docker, WSL né diritti di amministratore. Eseguire un programma di installazione più recente aggiorna automaticamente
un’installazione esistente, ed eseguirlo di nuovo è anche il modo per cambiare la dimensione del modello (vedi sotto).

**Ti serve:**

- Windows 10 22H2 o Windows 11, 64 bit.
- Una scheda grafica NVIDIA, serie RTX 30 o più recente, con un driver aggiornato. Si consigliano 12 GB di memoria video,
  e 8 GB bastano per creare canzoni. Con 6 GB o meno, scegli un modello più piccolo: la modalità low-VRAM di ComfyUI,
  oppure la dimensione Compact o Low-VRAM di yue2.cpp, che gira su una scheda da 4 GB (vedi
  [Scegliere la dimensione del modello](#choosing-a-model-size)). Addestrare una LoRA può
  richiedere più VRAM: circa 12,5 GB liberi mentre prepara le canzoni, quindi 16 GB sono il minimo pratico
  con il modello BF16 consigliato. Una scheda da 8 GB si può usare per l’addestramento se in fase di installazione si sceglie
  il modello INT8. Le schede grafiche AMD e Intel non sono supportate.
- 16 GB di RAM e circa 30 GB di spazio libero su disco, di più man mano che la libreria cresce.
- Una connessione internet per circa 27 GB di download (23 GB con il modello più piccolo a basso consumo di memoria, vedi
  [Scegliere la dimensione del modello](#choosing-a-model-size)), per la maggior parte i modelli. L’anteprima della partitura
  scarica i propri campioni di note mentre vengono suonati, circa 7 MB per strumento.

Il programma di installazione controlla tutto questo prima di scaricare qualsiasi cosa.

**Installazione:**

| | |
|---|---|
| [![Welcome: la scheda grafica e le condizioni](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Setup: il motore, la dimensione del modello e i componenti aggiuntivi](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Install: l’avanzamento e il log del setup](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![Done](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **Scarica** `Yeufonic-Setup-<version>.exe` dall’
   [ultima versione](https://github.com/yeufonic/yeufonic/releases/latest).
2. **Eseguilo.** Il programma di installazione non è ancora firmato, quindi Windows potrebbe dire *Windows ha protetto il PC*.
   Scegli *Ulteriori informazioni*, poi *Esegui comunque*.
3. **Scegli le opzioni.** Il programma di installazione si apre su **Welcome**, che indica la tua scheda grafica e consiglia un
   motore e una dimensione del modello adatti. Poi:
   - Accetta le condizioni e premi **Next** per passare a **Setup**.
   - Scegli il **motore**: *ComfyUI* (il predefinito) fa tutto, compreso l’addestramento delle LoRA; *yue2.cpp*
     è più piccolo, per schede grafiche con meno memoria, e non addestra LoRA (la sua pagina Corpus elenca le LoRA
     installate, per importarle, consultarle ed eliminarle).
     [Scegliere un motore](#choosing-an-engine) spiega come decidere. Per cambiare in seguito, esegui di nuovo il programma di installazione
     e scegli l’altro: la libreria, le impostazioni e le LoRA vengono conservate.
   - Scegli la **dimensione del modello YuE2**: *Full quality* (il predefinito, e quello che consigliamo) oppure *Low
     memory*, un modello più piccolo per schede grafiche con poca memoria video. Per cambiare idea in seguito,
     esegui di nuovo il programma di installazione e scegli l’altro su questa pagina; scarica il nuovo e conserva il
     vecchio, quindi tornare indietro non scarica nulla. ComfyUI ha anche la *Low-VRAM mode*, per schede da 6 a 8 GB.
     Con yue2.cpp la stessa scelta riguarda le dimensioni proprie di yue2.cpp: *Standard* (Q8), spuntata all’inizio,
     *Full quality* (BF16, 7,2 GB, circa il doppio della memoria video), e due per schede più piccole, *Compact* (Q6)
     e *Low-VRAM* (Q5), che reggono canzoni più brevi. [Scegliere la dimensione del modello](#choosing-a-model-size) spiega come decidere.
   - Scegli se includere **Lyric drafts (Gemma 4)**. Lascialo fuori se configurerai un
     LLM esterno; risparmi un download di 8 GB (6 GB con yue2.cpp).
   - Scegli se includere **FLUX.2 [klein]**, non spuntato all’inizio. Disegna un’
     immagine di ogni take su questo PC, circa 8 GB da scaricare. Lascialo fuori se il tuo LLM esterno sa
     disegnarle (Gemini lo sa fare), o se non vuoi immagini.
   - Scegli se includere **FIBO 2.0 (take pictures)**, non spuntato all’inizio: immagini fotografiche
     dei take con il suo componente turbo (solo ComfyUI, scheda da 16 GB consigliata, CC BY-NC 4.0,
     solo uso non commerciale, circa 15,6 GB da scaricare).
   - Scegli se includere **Style LoRAs**, non spuntato all’inizio: 41 LoRA di stile dei loro
     autori (chanson, canzone, voci bulgare, qawwali, militant reggae, J-pop, dream pop, hip-hop
     old school, strumentale arabo, rock dei maqam arabi e 16 cursori di concetto), ognuna con la sua parola chiave e le intensità consigliate, 4,2 GB da
     scaricare. Sono CC BY-NC 4.0; [il loro repository](https://huggingface.co/pshields/yue2-style-loras)
     cita ogni autore.
   - Scegli se includere **Music videos (LTX-2.5)**, non spuntato all’inizio: il modello che gira i
     [video musicali](#music-videos) (solo ComfyUI, LTX-2.x Community License, circa 40 GB da
     scaricare). Spuntandolo si spuntano anche Gemma e FLUX.2 klein, che scrivono la storia e
     disegnano le scene.
   - Scegli se includere **Recorded voices**, spuntato all’inizio: addestra la voce di un cantante da
     registrazioni, le tue o le canzoni di un corpus, e fai cantare un take con quella voce (vedi [Voci registrate](#recorded-voices)).
     Circa 4 GB da scaricare; togli la spunta se non lo userai.
   - Mantieni o cambia la cartella. Quella predefinita è `%LOCALAPPDATA%\Programs\Yeufonic`. Ogni parte dice se è
     già installata, e il fondo della pagina cosa verrà scaricato.
4. **Attendi il setup.** **Install Now** esegue il setup nella finestra del programma di installazione, con il suo avanzamento e,
   sotto **Show install log**, tutto ciò che fa: controlla il PC, poi scarica ogni parte dal suo
   editore e la verifica con il checksum pubblicato. Se un download si interrompe, esegui di nuovo il programma di installazione:
   riprende da dove si era fermato. **Cancel** interrompe tutto.
5. **Avvia Yeufonic** dalla pagina **Done** (spunta *Launch Yeufonic when I click Finish*), dal menu Start o dal desktop. Si apre in una finestra sua entro
   pochi secondi, mentre il motore finisce di avviarsi. La sua icona sta accanto all’orologio: fai clic per aprire
   la finestra, e clic destro per uscire. Chiudere la finestra lascia Yeufonic in esecuzione lì, così
   un rendering o un addestramento continua. *Yeufonic (with console)* nel menu Start lo avvia con una
   finestra che riferisce cosa fa, per quando serve diagnosticare qualcosa.

**Porte e cartelle:** un `settings.ini` nella cartella di installazione le cambia. Crealo con una
sezione `[yue2]` e solo le righe che ti servono, poi avvia di nuovo Yeufonic:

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

`engine_args` aggiunge opzioni al comando che avvia il motore (ComfyUI), per quando si comporta male su un PC particolare;
il suo `--help` le elenca. Lascialo fuori se non ti serve. `cpp_engine_args` fa lo stesso per yue2.cpp, le cui
opzioni sono diverse: un’installazione passata da ComfyUI conserva i suoi `engine_args` per il ritorno, e yue2.cpp
non li vede.

`unload_when_idle` dice quando al motore viene chiesto di liberare la memoria della scheda grafica. `auto` (il predefinito)
la libera dopo l’immagine di un take, così FLUX.2 klein non resta caricato sotto le tue canzoni e gli altri programmi;
`1` la libera anche ogni volta che il lavoro del motore finisce, al costo di ricaricare il modello delle canzoni per il
take successivo; `0` non la libera mai.

`data_dir` è dove si trova la libreria (per impostazione predefinita, `data` nella cartella di installazione). `import_roots`
sono le cartelle da cui si può costruire un corpus, separate da virgole (per impostazione predefinita, la tua cartella utente).
La finestra è la modalità app del tuo browser predefinito quando ne ha una (Chrome, Edge, Brave o Vivaldi),
altrimenti quella di Microsoft Edge, incluso in Windows. In entrambi i casi usa un profilo tutto suo,
così nulla della tua navigazione ci entra. `window = browser` apre invece Yeufonic come una normale scheda nel
tuo browser predefinito.
Le altre impostazioni sono variabili d’ambiente: vedi [Variabili d’ambiente](#environment-variables).

**Aggiornare:** esegui il programma di installazione più recente. L’app ti avvisa quando ce n’è uno: la pillola accanto alla versione lo scarica
per te. La libreria, le impostazioni e i modelli vengono conservati, e si scarica solo ciò che è cambiato.

**Cambiare il motore, la dimensione del modello o i componenti aggiuntivi:** esegui di nuovo il programma di installazione (quello che hai, o uno più recente) e scegli
diversamente nella sua pagina Setup.

**Disinstallare:** usa *Impostazioni → App*. Chiede due cose:
- **Conservare la libreria?** Le tue canzoni, i take, i corpus e le LoRA. Sì, se non dici altrimenti.
- **Conservare anche i modelli scaricati?** Ne mostra la dimensione. No, se non dici altrimenti, così lo
  spazio viene liberato.

Ciò che viene conservato resta nella cartella di installazione, e una nuova installazione lo ritrova lì, quindi i modelli conservati
non vengono riscaricati. Eliminare quella cartella lo rimuove.

**Se qualcosa va storto:**
- **Log:** la cartella `logs` dentro la cartella di installazione contiene `install.log`, `engine.log` e
  `app.log`, e con yue2.cpp `gemma.log` e `pictures.log` per i suoi componenti aggiuntivi.
- **Riparare:** *Repair Yeufonic* nel menu Start esegue di nuovo il setup.
- **Docker contemporaneamente:** una copia Docker di Yeufonic usa le stesse porte e la stessa GPU,
  quindi ferma l’una prima di avviare l’altra.

<a id="requirements"></a>
## Requisiti

- Su Windows o Linux, si consiglia una GPU NVIDIA con 12 GB di VRAM o più, con 16 GB di RAM di sistema. Vale la pena provare una scheda da 8 GB:
  ComfyUI sposta ciò che non ci sta nella RAM di sistema, quindi funziona lo stesso, anche se
  le schede più piccole hanno di solito chip più lenti e i rendering richiedono più tempo. Addestrare una LoRA in locale richiede
  di più: con BF16 circa 12,5 GB di VRAM liberi mentre prepara le canzoni, quindi 16 GB di VRAM della GPU
  e 32 GB di RAM di sistema sono il minimo pratico (il motore appoggia gli 11,5 GB di pesi di YuE2
  e le cache del dataset nella memoria dell’host; su WSL2, imposta `memory=32GB` in `.wslconfig`). Una scheda da 8 GB
  si può usare per addestrare LoRA se usi il modello INT8. In ogni caso, puoi sempre usare
  LoRA addestrate altrove. Questi valori valgono per ComfyUI: per una scheda con meno memoria,
  il motore da scegliere è yue2.cpp (vedi [Scegliere un motore](#choosing-an-engine)); la sua dimensione Low-VRAM
  gira su una scheda da 4 GB, con canzoni più brevi (vedi [Scegliere la dimensione del modello](#choosing-a-model-size)).
- Docker con l’NVIDIA Container Toolkit, così i container vedono la GPU.
- Un driver NVIDIA che supporti CUDA 13.0: la prima riga di `nvidia-smi` dice `CUDA Version: 13.0` o superiore.
  Con un driver più vecchio, metti `TORCH_CUDA=cu128` in `.env` prima di compilare il motore. Tutto funziona lo stesso,
  ma il modello a basso consumo di memoria è molto più lento (vedi [Scegliere la dimensione del modello](#choosing-a-model-size)). Questo vale per
  ComfyUI: le immagini già pronte di yue2.cpp richiedono CUDA 13.0.
- Circa 30 GB di disco con ComfyUI (meno con yue2.cpp), di più man mano che la libreria cresce.
- Linux, oppure Windows con WSL2 o Docker Desktop. È stato sviluppato su WSL2; Windows con
  Docker Desktop richiede alcune impostazioni, più sotto. In alternativa, su Windows, [il programma di installazione](#on-windows-without-docker) non richiede nulla di tutto questo.
- Risoluzione dello schermo minima 1920x1080, anche se Yeufonic rende al meglio con schermi a risoluzione più alta.
- La versione per macOS è stata provata su un Mac mini con M4 e 24 GB di RAM, e su uno con M4 Pro e 48 GB, che renderizza circa il doppio più veloce.

<a id="choosing-a-model-size"></a>
## Scegliere la dimensione del modello

YuE2 esiste in due dimensioni per ComfyUI (yue2.cpp ha le sue, descritte in
[docs/ENGINES.md](docs/ENGINES.md)). Un’installazione ne ha una: **piena qualità** (BF16, 7,8 GB), quella che
consigliamo, oppure **basso consumo di memoria** (INT8, 4,0 GB), una copia più piccola per schede grafiche con poca memoria
video. Il programma di installazione per Windows lo chiede nella sua pagina Setup; con Docker, `sh scripts/fetch-models.sh`
scarica la piena qualità e `sh scripts/fetch-models.sh --int8` quello a basso consumo; l’app usa quello che
si trova in `models/checkpoints`, e la scelta è tutta qui. Con entrambi i file presenti usa la piena qualità,
e `YUE2_CHECKPOINT=int8` in `.env` sceglie l’altro, così un’installazione Docker può tenerli entrambi e passare dall’uno all’altro (riavvia
con `docker compose up -d`). Su Windows, per cambiare in seguito, esegui di nuovo il programma di installazione e scegli diversamente
(quello che lasci viene conservato, quindi tornare indietro non scarica nulla). La pagina delle Impostazioni non lo cambia, e **Informazioni** dice quale è in uso.

| | Piena qualità (BF16) | Basso consumo di memoria (INT8) |
|---|---|---|
| Download | 7,8 GB | 4,0 GB |
| Memoria video che un rendering aggiunge | circa 8 GB | circa 5 GB |
| Addestramento LoRA | sì (consigliato) | sì (con il modello INT8) |
| Suono | il modello come è stato pubblicato | una copia compressa; ai nostri ascolti suonava bene, con e senza il decoder di rifinitura della produzione |

**Cosa aspettarsi.** Abbiamo cronometrato una canzone breve su un PC: una RTX 4070 Ti SUPER (16 GB) su un collegamento PCIe 3.0 x16
con 64 GB di RAM, usando il motore dell’installazione Windows (CUDA 13.0). Per vedere cosa farebbero schede più piccole,
il resto della memoria della scheda è stato trattenuto in modo che fosse libera solo la quantità indicata sotto. Sono singole
esecuzioni, quindi leggile come un confronto tra le due colonne, non come valori per il tuo PC.

| Memoria video libera per il motore | Piena qualità: scrivere il piano, poi renderizzare | Basso consumo: scrivere il piano, poi renderizzare |
|---|---|---|
| abbondante (circa 13 GB) | 10 s, poi 32 s | 10 s, poi 27 s |
| circa 6 GB, una scheda da 8 GB con Windows in esecuzione | 10 s, poi 32 s | 10 s, poi 28 s |
| circa 5 GB, una scheda da 6 GB | 182 s, poi 305 s | 10 s, poi 29 s |

- **Una scheda da 8 GB o più** ha fatto girare qui il modello a piena qualità a piena velocità. Il motore sposta ciò che
  non ci sta nella RAM di sistema, e un PC con molta RAM lo fa a basso costo. Un PC con meno RAM, o
  RAM più lenta, potrebbe rallentare prima.
- **Con circa 5-6 GB liberi** il modello a piena qualità ha rallentato di dieci volte o più, e quello a basso consumo
  no. È a questo che serve.
- **La velocità dipende dal software attorno al modello.** Il modello a basso consumo richiede PyTorch compilato per
  CUDA 13.0, che usano sia l’installazione Windows sia il motore Docker. Su un motore compilato per CUDA 12.8
  (`TORCH_CUDA=cu128`, per un driver più vecchio) ha renderizzato circa quattro volte più lentamente della piena qualità in un
  test precedente sulla stessa scheda, e **Informazioni** lo segnala.
- **Le LoRA** (quella strumentale, il decoder di rifinitura della produzione e le LoRA di stile) si applicano sopra
  l’uno o l’altro modello. Una LoRA di stile e il decoder di rifinitura hanno funzionato senza errori sul modello a basso consumo;
  non abbiamo confrontato come suonano.

Il nostro consiglio: usa la piena qualità se la tua scheda ha spazio, e prova il basso consumo se i rendering sono lenti o
esauriscono la memoria.

**Schede più piccole.** Per una scheda da 6 a 8 GB, ComfyUI ha una **modalità low-VRAM**: il modello a basso consumo con l’opzione
`--lowvram` di ComfyUI, i modelli scaricati ogni volta che la coda è vuota, e gli stem separati sulla CPU. Sceglila nella
pagina Setup del programma di installazione per Windows, con `--low-vram` su Linux, o con `sh scripts/fetch-models.sh --low-vram`
per Docker (`--no-low-vram` la toglie di nuovo). Sotto questa soglia, usa yue2.cpp, le cui dimensioni **Compact** (Q6) e **Low-VRAM** (Q5)
sono fatte per schede da 6 GB e 4 GB: reggono canzoni più brevi, e un piano troppo lungo per loro dice quanta parte
ne starà. [docs/ENGINES.md](docs/ENGINES.md) ha i dettagli.

**Gira su schede da 4 GB.** Con il motore yue2.cpp e la sua dimensione Low-VRAM (Q5), Yeufonic crea canzoni, cover e strumentali su una scheda da 4 GB serie RTX 30 o più recente: canzoni fino a circa due-tre minuti, niente addestramento di LoRA, e bozze dei testi e immagini da un LLM esterno. L’abbiamo provato su una scheda più grande limitata a meno di 3 GB liberi; aspettati che una vera scheda da 4 GB sia più lenta.

**A confronto con un Mac.** Le stesse prove (una canzone intera, uno strumentale e una cover di una registrazione di 3 minuti, con gli
stessi input e lo stesso seed) su quel PC e su un Mac mini con M4 Pro (GPU a 20 core, 48 GB), ciascuno con entrambi i motori, in
multipli del tempo reale: sopra 1, la musica viene creata più velocemente di quanto duri. Anche qui singole esecuzioni, quindi leggile come un confronto.

| | RTX 4070 Ti SUPER, ComfyUI | RTX 4070 Ti SUPER, yue2.cpp | M4 Pro, ComfyUI | M4 Pro, yue2.cpp |
|---|---|---|---|---|
| Una canzone | 1,35x | 2,4x | 0,51x | 0,46x |
| Uno strumentale | 0,86x | 1,0x | 0,43x | 0,53x |
| Una cover | 1,9x | 2,9x | 0,47x | 0,44x |

Un M4 base con 24 GB ha creato la canzone a circa 0,2x. [yeufonic.com/macos](https://yeufonic.com/macos/) ha il resto.

<a id="choosing-an-engine"></a>
## Scegliere un motore

YuE2 gira su uno di due motori, scelto durante la configurazione. **ComfyUI** è il predefinito e fa tutto ciò che è descritto in
questa pagina. **yue2.cpp**, un motore nativo più piccolo, è per schede grafiche con meno memoria: crea canzoni,
cover e strumentali, e con i suoi componenti aggiuntivi scrive bozze dei testi e disegna le immagini dei take sul tuo PC, ma non
addestra LoRA. [docs/ENGINES.md](docs/ENGINES.md) ha una tabella di cosa fa ciascuno,
come scegliere e come passare dall’uno all’altro: nella pagina Setup del programma di installazione per Windows, o con Docker
(`sh scripts/fetch-models.sh --cpp`).

<a id="quick-start"></a>
## Avvio rapido

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # circa 19 GB, e crea le cartelle qui sotto
# sh scripts/fetch-models.sh --int8   # invece il modello più piccolo a basso consumo: vedi Scegliere la dimensione del modello
# sh scripts/fetch-models.sh --cpp    # invece il motore yue2.cpp (5,4 GB): vedi Scegliere un motore
# sh scripts/fetch-models.sh --low-vram   # una scheda da 6 a 8 GB: vedi Scegliere la dimensione del modello (con --cpp, il Q5 di yue2.cpp)
# sh scripts/fetch-models.sh --pictures   # anche FLUX.2 klein (8,3 GB), per disegnare qui le immagini dei take
# sh scripts/fetch-models.sh --fibo       # anche FIBO 2.0 (15,6 GB, solo ComfyUI, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --loras      # anche 41 LoRA di stile dei loro autori (4,2 GB, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --videos     # anche il modello per i video musicali, LTX-2.5 (40 GB, solo ComfyUI)
# sh scripts/fetch-models.sh --demos      # anche la libreria demo Starter Pack (1,7 GB: take, artwork, mastering, voce e LoRA)
# sh scripts/fetch-models.sh --demos --reinstall   # di nuovo lo Starter Pack: riporta i take demo eliminati o nel Cestino
docker compose up -d --build
```

Poi apri <http://localhost:8090>.

Con ComfyUI, la pagina ComfyUI del motore stesso è su <http://localhost:8189> (su Windows, <http://localhost:8188>),
solo su questa macchina e senza login. È lo stesso motore e la stessa GPU che usa l’app: un lavoro avviato lì
compare nella coda dell’app come proveniente dall’esterno e trattiene quelli dell’app, e la sua Cronologia mostra
ogni grafo che l’app ha inviato. La guida dice di più. Con yue2.cpp, lo stesso indirizzo è la pagina di prova di yue2.cpp.

<a id="build-options"></a>
### Opzioni di build

Queste richiedono una ricompilazione invece di un’impostazione.

| Argomento di build | Predefinito | Cosa fa |
|---|---|---|
| `WITH_TRAINER` | `1` | sul servizio **engine**. Include il trainer delle LoRA; `0` lo lascia fuori, e Corpus viene nascosto. Vedi sopra «Addestrare una LoRA» |
| `YUE2_TRAINER_REF` | commit fissato | quale commit di ComfyUI-YuE2-Trainer usare, se è incluso |
| `COMFYUI_REF` | commit fissato | da quale commit di ComfyUI viene compilato il motore. Vedi CONTRIBUTING per quanto si è discostato |
| `TORCH_CUDA` | `cu130` | sul servizio **engine**: la build CUDA di PyTorch. `cu130` richiede un driver che supporti CUDA 13.0; `cu128` gira su driver più vecchi, con il modello a basso consumo e Gemma molto più lenti. Letto da `.env` (`TORCH_CUDA=cu128`), così un aggiornamento non lo cambia mai |
| `CUDA_ARCHITECTURES` | ogni scheda recente | solo quando i due server di yue2.cpp vengono compilati qui invece di essere scaricati già pronti (`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`): per quali generazioni di GPU NVIDIA compilare. Lo script imposta `YUE2CPP_CUDA_ARCH` in `.env` sulla scheda di questo PC (`89` per una RTX 40), il che compila molto più in fretta che per tutte le schede |
| `YUE2CPP_REF` | commit fissato | sull’immagine **engine-cpp**, compilata qui: quale commit di yue2.cpp compilare, con le patch in `engine-cpp/patches` |

Si impostano sotto `build: args:` in `compose.yml`, oppure si passano dalla riga di comando:

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

Lo script di download crea anche `data/` e `engine-state/output/`. Lascia che lo faccia, invece di lasciarle
a Docker: una cartella che Docker crea per un mount appartiene a root, e l’app poi non può scrivere lì la sua
libreria. Su Linux scrive anche i tuoi id utente e gruppo in `.env`, come `APP_UID` e
`APP_GID`, e l’app gira con quelli, così ciò che scrive appartiene a te. Senza di essi gira come
1000:1000. Per impostarli a mano, metti il tuo `id -u` e `id -g` in `.env`:

```sh
APP_UID=1000
APP_GID=1000
```

L’app è pubblicata sulla porta 8090. Per usarne un’altra, imposta `APP_PORT` nello stesso `.env`, per esempio
`APP_PORT=8095`; l’indirizzo che il motore stampa all’avvio la segue.

Un’installazione precedente a queste impostazioni scriveva i suoi file come 1000:1000. Dopo averle impostate, assegna quei
file al tuo utente e al tuo gruppo, poi esegui `docker compose up -d`:

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

I modelli sono YuE2 (piani e rendering), SheetSage2 (trascrizione), Gemma 4 E4B (bozze dei testi),
la LoRA strumentale di YuE2, e la LoRA del decoder Realaudio con la sua testa del tokenizer; con `--pictures`,
anche FLUX.2 klein 4B con il suo text encoder e il VAE; con `--fibo`, FIBO 2.0 con il suo componente turbo,
text encoder e VAE (solo ComfyUI, CC BY-NC 4.0); con `--loras`, le LoRA di stile. Scaricati in seguito, il motore li vede subito:
nessun riavvio.

Viene pubblicato solo localhost, e **non c’è login**: chiunque raggiunga la porta può usare
l’app. Per raggiungerla da altre macchine, mettila dietro qualcosa che autentichi, e aggiungi il
nome o l’indirizzo che usi a `ALLOWED_HOSTS` in compose.yml, altrimenti l’app rifiuta la richiesta. Vedi
più sotto «Altri modi di eseguirla».

<a id="windows-with-docker-desktop"></a>
### Windows con Docker Desktop

Docker Desktop esegue i container nello stesso sistema Linux WSL2 di WSL stesso, quindi l’app gira
allo stesso modo. La configurazione attorno richiede attenzione:

1. **Usa il motore WSL 2.** In Docker Desktop, *Settings → General → Use the WSL 2 based engine*
   deve essere attivo. Il vecchio motore Hyper-V non raggiunge la GPU.
2. **Attiva l’integrazione WSL** per la tua distribuzione, in *Settings → Resources → WSL
   Integration*, poi apri un nuovo terminale. Senza di essa, `docker` in un terminale WSL non vede
   il daemon di Desktop. Se Docker è installato anche dentro WSL, `docker info --format
   '{{.OperatingSystem}}'` dice con quale stai parlando: Docker Desktop si nomina da sé,
   l’altro nomina la distribuzione.
3. **Installa un driver NVIDIA aggiornato** per Windows. Include il supporto WSL; dentro Linux
   non si installa nulla. Verifica con `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi`,
   che dovrebbe mostrare la scheda, con `CUDA Version: 13.0` o superiore in cima (altrimenti vedi Requisiti).
4. **Dai a WSL abbastanza memoria.** È limitata a una parte della RAM del PC: un rendering richiede circa
   14 GB, e **l’addestramento delle LoRA richiede 32 GB** (così il motore può appoggiare gli 11,5 GB di pesi di YuE2
   e le cache di addestramento nella RAM dell’host senza che il kernel Linux uccida il container per mancanza di memoria). Crea
   `%UserProfile%\.wslconfig` con:

   ```ini
   [wsl2]
   memory=32GB
   ```

   Impostala ad almeno 14 GB per il rendering o 32 GB per l’addestramento delle LoRA (fino alla tua RAM meno 2 GB),
   poi esegui `wsl --shutdown` e avvia di nuovo Docker Desktop.
5. **Clona dentro WSL, non su C:.** Apri un terminale WSL (Ubuntu dallo Store è quello abituale)
   ed esegui lì l’avvio rapido. Un clone su `C:\` funziona, ma i 19 GB di modelli e la libreria
   passano allora attraverso un ponte lento verso Linux, e i lock di SQLite sono meno affidabili attraverso di esso.
6. **Esegui lo script di download in quel terminale WSL**, o in Git Bash. PowerShell e il Prompt dei comandi
   non possono eseguire `sh`.

Il repository impone le terminazioni di riga Unix, così un clone su Windows mantiene i suoi script eseguibili. Se
`sh scripts/fetch-models.sh` segnala comunque `$'\r': command not found`, il clone è stato fatto con
un’impostazione che lo scavalca: clona di nuovo dal terminale WSL.

<a id="updating"></a>
## Aggiornare

```sh
git pull
docker compose up -d --build
```

Su Docker Desktop (Windows), eseguilo nel tuo terminale WSL, dentro la cartella di Yeufonic. Prima verifica che
`docker info --format '{{.OperatingSystem}}'` dica *Docker Desktop*. Se nomina la tua distribuzione Linux,
`docker` sta parlando con un altro motore, e l’aggiornamento ricompilerebbe lì.

Il database si migra da solo al primo avvio. Leggi le note di rilascio per eventuali cose da fare
a mano, come una nuova impostazione in `compose.yml`.

Per cambiare il motore, la dimensione del modello o i componenti aggiuntivi, esegui `sh scripts/fetch-models.sh` con ciò che vuoi cambiare (il suo `--help` elenca
le opzioni), poi `docker compose up -d --build`. Per Windows, Linux nativo e il Mac: vedi
[Installare, aggiornare, cambiare](#install-update-change).

<a id="moving-from-yue2-studio"></a>
## Passare da YuE2 Studio

Yeufonic è YuE2 Studio con un nuovo nome, quindi la tua libreria, le impostazioni, le LoRA e i modelli passano così come
sono.

**Su Windows,** esegui il programma di installazione di Yeufonic. Trova YuE2 Studio e lo aggiorna dove si trova,
nella sua cartella, e sostituisce i suoi collegamenti e la sua voce nell’elenco delle app con quelli di Yeufonic. Non viene
riscaricato nulla tranne ciò che è cambiato.

**Con Docker,** clona Yeufonic accanto alla cartella di YuE2 Studio e sposta le tue cose:

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

Lo script sposta `data/`, `models/`, `engine-state/` e il tuo `compose.override.yml`. Riusa
l’immagine del motore invece di ricompilarla. Una volta che Yeufonic si è avviato con la tua libreria,
la cartella di YuE2 Studio si può eliminare.

<a id="using-it"></a>
## Usarlo

La **[guida](app/static/guides/it-IT.md)** copre tutto ciò che fa l’app, organizzata secondo ciò che stai
cercando di fare: scrivere una canzone, fare la cover di una registrazione, strumentali, voci, LoRA
di stile, stem, la libreria e cosa fare quando qualcosa non va.

Si trova anche nell’app stessa, nel menu in alto a sinistra, oppure su
<http://localhost:8090/guide> — dove è più utile, dato che parole chiave e intensità delle
LoRA sono cose che ti servono mentre lavori nell’editor.

Come è costruita — i due container, come l’app pilota ComfyUI, cosa fa YuE2 al suo interno, gli
LLM e l’API, con diagrammi — è in **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** (in inglese).

<a id="settings"></a>
## Impostazioni

Premi **Yeufonic** in alto a sinistra. Le impostazioni sono salvate sul server, quindi ti seguono in
qualsiasi browser e sopravvivono a una ricompilazione.

| Impostazione | Cosa fa |
|---|---|
| Formato audio di uscita | FLAC (il predefinito), WAV o MP3 a 320 kbps. Il formato con cui partono gli stem; possono sceglierne un altro al momento. **Salva** di un take parte da ciò che ha salvato l’ultima volta |
| Lingua | La lingua delle parole dell’app: la lingua del browser (il predefinito, la più vicina delle quindici), oppure una tra English (US), English (UK), 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Nederlands, Français, Italiano, Русский, Español (España), Español (Latinoamérica), Português (Brasil) o Português (Portugal). Le traduzioni sono automatiche. I tuoi titoli, stili e testi restano come li hai scritti. La guida segue la lingua dove è stata tradotta, anch’essa automaticamente. La pagina si ricarica per cambiarla |
| Tema | Studio (caldo e scuro, il predefinito), Scuro, Chiaro, Come il computer (scuro o chiaro, come il sistema) o Alto contrasto |
| Stile dell’interfaccia | Studio Ardesia (il predefinito): le tre colonne dell’editor ognuna di un suo colore, e Corpus e Voci come schede con una casella di filtro, una barra delle canzoni incluse in ogni corpus, e ogni voce contrassegnata con la sua provenienza. Classico mantiene l’aspetto precedente. Entrambi vanno con qualsiasi tema |
| Normalizza a | Quanto forte viene reso un take normalizzato: −16, −14 (il predefinito) o −11 LUFS |
| Server MCP | Spento per impostazione predefinita. Attivalo per permettere a un agente di IA su questo computer di usare Yeufonic: vedi [Usare Yeufonic da un agente di IA](app/static/guides/it-IT.md#usare-yeufonic-da-un-agente-di-ia-mcp-using-yeufonic-from-an-ai-agent-mcp) |
| Modello di separazione degli stem | Il modello con cui parte un’esecuzione |
| Usa la GPU per stem e testi | Attivo per impostazione predefinita. Separare una voce e ascoltarne le parole avviene sulla GPU del motore quando ha Demucs e Whisper, nella sua coda accanto ai rendering; se disattivato, o mentre si addestra una LoRA, lo fa la CPU. Con yue2.cpp lo fa sempre la CPU |
| Cartella in cui salvare gli stem | Dove vengono scritti gli stem. Deve trovarsi dentro la cartella dei dati |
| Immagini dei take | Attivo per impostazione predefinita, dove qualcosa può disegnarle: FLUX.2 klein, scelto all’installazione, oppure un LLM esterno il cui fornitore elenca un modello di immagini. **Disegnate da** sceglie tra i due (prima questo PC, dato che non costa nulla), **Descritte da** cosa scrive il prompt dell’immagine, a partire da titolo, stile e parole del take, uno **Stile artistico** e, se vuoi, **Il tuo prompt** per guidarlo (Gemma su questo PC per impostazione predefinita dove è installato, altrimenti il take stesso senza LLM; oppure il LLM esterno), e **Modello di immagini** quale dei modelli del fornitore disegna, quando disegna. **Solo su richiesta** non ne crea nessuna da sé, e se ne può comunque creare una per qualsiasi take; **Nessuna immagine** dove nulla può disegnare, spiegando come averle |
| LLM esterno e testi | Scegli tra Gemma locale sulla GPU o un’API esterna compatibile con OpenAI per le bozze dei testi, l’analisi dei corpus e la trascrizione audio. Evita il carico sulla VRAM della GPU. Se disponibile, si consiglia un’API senza fatturazione attiva (come il piano gratuito di Google Gemini) per evitare costi di utilizzo |
| Spazio su disco | Apre la finestra Spazio su disco (sotto). Contiene anche tre impostazioni: **Checkpoint di addestramento**, conservati per impostazione predefinita o eliminati al termine dell’addestramento; **Copie di lavoro delle canzoni del corpus**, rimosse per impostazione predefinita al termine dell’analisi di una canzone; e **Set di addestramento**, conservati per impostazione predefinita o rimossi al termine dell’addestramento |

Un foglio delle impostazioni viene generato da una specifica sul server, quindi una nuova impostazione è solo una
modifica lato server.

<a id="storage"></a>
### Spazio su disco

Un corpus occupa molto spazio, e una parte non serve più. **Impostazioni → Spazio su disco** mostra dove si trova
lo spazio (take, corpus, registrazioni, stem, voci, LoRA, i modelli, le cartelle del motore) e, per ogni corpus,
cosa contiene. Sopra elenca ciò che si può **liberare**: file che Yeufonic ha creato strada facendo e può ricreare.
Ogni voce dice cos’è e quanto costa rimuoverla, e nulla viene rimosso finché non lo spunti e
confermi. Cosa può elencare:

- **Copie di lavoro fatte durante l’analisi delle canzoni.** Copie da far leggere al motore (la canzone senza i suoi tag,
  una copia con silenzio aggiunto per il trascrittore, un breve estratto per il suo stile). Rimuoverle non costa nulla;
  vengono ricreate se la canzone viene analizzata di nuovo.
- **Copie già caricate sul motore**, e le copie del motore dei set di addestramento finiti. Anche queste,
  niente che noteresti.
- **Il set di addestramento di un corpus.** Le sue canzoni riscritte in FLAC senza perdita, più grandi degli originali.
  La LoRA addestrata da esso non ne risente e resta nell’elenco LoRA di stile; solo un nuovo addestramento di quel corpus
  ha bisogno del set, quindi prima premi **Esporta** per riscriverlo, il che richiede qualche minuto.
- **I checkpoint di addestramento di un corpus.** Le tappe che un addestramento ha salvato strada facendo. Ognuno è una voce
  nell’elenco LoRA di stile che puoi scegliere per nuovi take. Rimossi, quelle voci spariscono dall’elenco e non si possono
  più scegliere; la LoRA finita resta e continua a funzionare.
- **Voci separate salvate in WAV.** Le canzoni analizzate ora conservano la voce separata in FLAC, che è lo stesso
  audio in circa metà dello spazio. Un pulsante **Converti in FLAC** fa lo stesso per i WAV che hai già: li
  converte uno per uno, verifica che il FLAC si decodifichi esattamente nello stesso audio, e solo allora rimuove il WAV
  (uno che non supera la verifica resta com’era). Gira in background e si può interrompere.
- **File di lavoro dei video musicali.** Ogni inquadratura è conservata accanto al suo video finito, così si può
  rifare da sola. I video hanno un elenco tutto loro più sotto, **Video musicali**: ogni video di ogni take, con la sua
  dimensione, per toglierne molti insieme o solo le loro inquadrature. Un video finito viene tolto solo se lo togli tu.
- **Ciò da cui una voce ha imparato.** La voce separata di ogni canzone e gli estratti su cui si è addestrata una voce registrata, conservati
  per ascoltarli nella sua pagina. La voce non ne ha bisogno; le sue registrazioni non vengono toccate.

I tuoi take, le tue canzoni, le tue registrazioni, le LoRA finite e i modelli non vengono mai elencati per la rimozione. Un corpus in addestramento, in esportazione o in analisi viene mostrato ma non si può
toccare finché non ha finito. La finestra ti permette anche di scegliere cosa viene riordinato **automaticamente**: le copie di
lavoro vengono rimosse al termine dell’analisi di ogni canzone (attivo per impostazione predefinita, dato che nulla le rilegge), e puoi
far rimuovere il set di addestramento al termine dell’addestramento, eliminare i checkpoint al termine dell’addestramento, e rimuovere ciò da cui una voce
ha imparato una volta addestrata (tutti disattivati per impostazione predefinita). Una voce che usa una registrazione della libreria vi fa riferimento
invece di tenerne una copia.

Docker tiene le sue immagini e la sua cache di build fuori dal progetto, quindi la finestra Spazio su disco non le copre;
`docker system df` mostra quanto occupano.

<a id="things-worth-knowing-about-yue2"></a>
## Cose utili da sapere su YuE2

- **Entrambi i nodi devono essere in modalità `full` per mantenere una progressione di accordi.** La modalità `melody` di SheetSage2
  toglie i simboli degli accordi, e YuE2 allora inventa la propria armonia. `melody` è meglio solo quando
  vuoi che l’accompagnamento segua liberamente un nuovo stile.
- **I tag tra parentesi quadre nel riquadro del testo guidano il modello e non vengono cantati.** `[Genre: ...]` e
  `[Chorus: bigger]` entrano nel condizionamento. Misurato: aggiungere `[Genre: Indie Folk, Chamber
  Pop]` ha spostato un piano da mi minore a mi bemolle e cambiato gli accordi, mentre la melodia non ha guadagnato
  note per le sillabe del tag.
- **Cambiare una parola cambia la melodia.** Il pianificatore legge tutto il testo prima di scrivere una nota,
  quindi un seed dà lo stesso piano solo con le stesse parole. Per mantenere una melodia, canta la sua partitura con le
  nuove parole invece di scrivere un nuovo piano.
- **La durata è un limite, non un obiettivo.** `max_duration` tronca; non allunga mai. La durata
  reale viene dalla partitura: battute x tempi per battuta x 60 / tempo ha previsto il rendering finito
  entro circa il 5 per cento su sei take. L’app mostra questa stima sotto la partitura.
- **Chi scrive la partitura ripete volentieri quattro battute per un’intera canzone.** Usa *Armonia* per gli accordi
  e *Varietà del piano* per melodia e struttura, oppure correggi l’armonia a mano.
- **Varietà del piano è soprattutto la penalità di ripetizione.** Spinge contro ogni token usato di recente,
  accordi e note della melodia allo stesso modo. La temperature conta poco tra 0,55 e 1,0. Misurato sui
  soli piani (8 per livello, due canzoni inventate):
  - **Da calma ad audace:** il vocabolario degli accordi cresce di circa tre volte mentre la melodia resta entro due
    ottave.
  - **Con una penalità di 1,08** la melodia arriva a coprire cinque ottave e salta di registro tra le sezioni,
    perciò *stravagante* e *selvaggia* restano al di sotto.
  - **Un freno mantiene cantabili i livelli più liberi** (con ComfyUI): il pianificatore scrive meno spesso un cambio di
    tempo a metà canzone, una voce di oltre due ottave o molto bassa, e doppie alterazioni.
  - **Troppa rompe la partitura:** anche le intestazioni delle voci sono token. Una vecchia *selvaggia* (temperature
    1,25, penalità 1,18) ha rotto 6 piani di prova su 6.

  Un piano che esce illeggibile (nessuna parte vocale, una riga che copre diverse ottave, un
  metro che continua a cambiare, una canzone in cui non si canta nulla, o un piano che va avanti per minuti) viene riscritto una volta con un nuovo seed. Se fallisce anche questo, viene segnato
  come fallito, con un motivo, invece di essere salvato e renderizzato.
- **I modelli hanno le proprie licenze**, separate da questo codice. Vedi più sotto «Licenza».

<a id="layout"></a>
## Struttura

```
compose.yml            motore + app, la configurazione su una sola macchina
compose.cpp.yml        yue2.cpp al posto di ComfyUI, con Gemma e le immagini accanto
compose.cpp-build.yml  i server di yue2.cpp compilati qui invece che scaricati
compose.override.yml.example
                       le tue impostazioni e i mount della tua musica: copialo in
                       compose.override.yml, ignorato da git
engine/Dockerfile      ComfyUI fissato al commit su cui è stato costruito tutto, e
                       l’argomento di build WITH_TRAINER, attivo, che include il trainer
engine/custom_nodes/   yue2_harmony, il nodo dietro il cursore Armonia
engine-cpp/            il server di yue2.cpp, fissato, con le nostre patch
engine-pictures/       il server di stable-diffusion.cpp, per le immagini dei take accanto a yue2.cpp
Dockerfile             l’app: FastAPI, una pagina statica, demucs
app/                   l’applicazione
  main.py              l’API HTTP
  jobs.py              le code dei lavori GPU e stem: invio, attesa, annullamento, raccolta
  lyrics.py            il prompt dei testi, e la pulizia di ciò che il modello scrive
  engine.py            il client ComfyUI, inoltro dell’avanzamento, convalida dei modelli
  engine_cpp.py        il client di yue2.cpp: legge gli stessi grafi, risponde come farebbe ComfyUI
  db.py                SQLite: connessione per thread, migrazioni numerate, impostazioni
  library.py           la cartella dei dati: nomi, take.json, durate, picchi della forma d’onda
  stems.py             demucs
  config.py            impostazioni lette dall’ambiente
  templates/           grafi in formato API: transcribe, song_plan, render
  static/              la pagina. Nessuna fase di build
tests/                 pytest: l’API, le code dei lavori contro un motore finto, le migrazioni
browser-tests/         la pagina in Chromium contro un motore sostitutivo (Playwright)
scripts/fetch-models.sh
scripts/check-upstream.sh   quanto si sono spostati ComfyUI, il trainer e i repository dei modelli,
                            e se ogni indirizzo di download risponde ancora come fissato
models/                montato nel motore (ignorato da git)
data/                  la tua libreria: sorgenti, take, stem, SQLite (ignorato da git)
engine-state/          le cartelle input, output e user di ComfyUI (ignorate da git)
tools/ui-harness.mjs   pilota il vero app.js contro un’istanza in esecuzione, con un DOM fittizio
tools/git-hooks/       l’hook pre-push che tiene fuori da GitHub i PDF di primo livello
requirements-dev.txt   i pacchetti dell’app più pytest
eslint.config.mjs      regole di lint per app.js
```

<a id="where-files-live"></a>
## Dove stanno i file

La cartella dei dati dà alle cose il nome di ciò che contengono, così si legge anche senza il database.

```
data/
  yue2.sqlite                                    tutto ciò che l’app sa
  sources/f72ac22518a9ea05-modern-girl.wav       il tuo caricamento, prima l’hash, poi il suo nome
  sources/f72ac22518a9ea05-modern-girl.vocals.flac  la sua voce, conservata una volta estratto il testo
  takes/modern-girl-take1-329e420d5990/
    modern-girl-take1.flac                       l’audio renderizzato
    modern-girl-take1.peaks.json                 la forma d’onda che disegna il lettore, in cache
    take.json                                    titolo, stile, testo, seed, partitura, data
  stems/hippie-doodling2-3f35c4d3c286/
    vocals.wav  drums.wav  bass.wav  other.wav
  models/torch/                                  pesi di demucs, scaricati al primo uso
  tmp/                                           lavoro in corso, svuotato a ogni avvio
```

Il nome di una cartella termina con l’id del take, il che tiene separati due take con lo stesso nome.
`take.json` contiene il seed e la data che mostra la scheda, così una cartella copiata fuori dalla libreria
dice ancora da dove viene.

<a id="backups"></a>
## Backup

Tutto ciò che conta è sotto `data/`: le sorgenti caricate, i take renderizzati, gli stem
e il database. Copia quella cartella e hai la libreria. Partiture e impostazioni stanno nel
database, quindi un take è riproducibile a partire da esso.

`data/tmp/` e `data/models/` si possono tralasciare: una viene svuotata all’avvio e l’altra si riscarica.
Lo stesso vale per i file `*.peaks.json`, che vengono ricostruiti quando si riproduce un take, e per i
`*.vocals.flac` accanto alle registrazioni, che vengono separati di nuovo alla prossima estrazione del testo. Copia il database
mentre l’app è ferma, oppure con `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`, così la copia
è coerente.

<a id="other-ways-to-run-it"></a>
## Altri modi di eseguirla

L’app e il motore sono servizi separati che comunicano via HTTP e WebSocket, quindi non devono
stare sulla stessa macchina. `ENGINE_URL` è l’unica impostazione che conta (con `ENGINE_KIND=yue2cpp`
per yue2.cpp).

- **Una sola macchina** (questo file): la soluzione più semplice, ed è quello che fa l’avvio rapido.
- **App su un NAS, motore sulla macchina con la GPU**: tiene la libreria e l’interfaccia sempre accese, anche quando la
  macchina di rendering dorme. Usa `compose.split.yml` per l’app. Sulla macchina con la GPU, pubblica la
  porta del motore sulla LAN invece che su 127.0.0.1, e imposta `ENGINE_URL` su di essa. Imposta
  `ALLOWED_HOSTS` sui nomi con cui raggiungi il NAS.
- **Docker Desktop su Windows**: funziona, con le impostazioni di *Windows con Docker Desktop*
  più sopra. Pubblica le porte sull’host Windows, così altri dispositivi possono raggiungere l’interfaccia una volta che
  `ALLOWED_HOSTS` li nomina.
- **Linux nativo, senza container**: il programma di installazione `.run` (vedi [Installare, aggiornare, cambiare](#install-update-change)).
  Oppure a mano da un checkout:
  installa ComfyUI con i nodi YuE2, oppure compila il server di yue2.cpp con le patch in
  `engine-cpp/patches` e imposta `ENGINE_KIND=yue2cpp`, e punta `ENGINE_URL` su di esso. Installa
  `requirements.txt`, ffmpeg e demucs, poi esegui l’app dal repository con
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090`. Senza queste due
  variabili l’app cerca `/data` e mostra la sua versione come sconosciuta.

Qualunque cosa scegli, l’app controlla il motore ogni due secondi, e si avvia anche senza. Un
nodo o un modello mancante compare nell’intestazione invece di far fallire un rendering.

<a id="environment-variables"></a>
## Variabili d’ambiente

Impostazioni che non sono nel pannello Impostazioni dell’app. Con Docker, aggiungile sotto `environment:` del servizio **app**
in `compose.override.yml`, che gli aggiornamenti non sovrascrivono mai, e riavvia.
Il modo più semplice di iniziare è l’esempio, che contiene ogni impostazione qui sotto commentata, con una riga su
ciascuna, ed esempi di come montare la tua musica:

```sh
cp compose.override.yml.example compose.override.yml
```

Poi togli il commento a ciò che ti serve. Un’impostazione da sola si presenta così:

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

I valori vengono letti una volta, all’avvio.

**Su Windows, senza Docker,** sono normali variabili d’ambiente di Windows:

1. Chiudi Yeufonic: clic destro sulla sua icona accanto all’orologio e scegli **Quit**. Chiudere la finestra lo lascia in esecuzione.
2. Apri Start, digita *variabili d’ambiente* e scegli **Modifica le variabili d’ambiente relative al tuo account**.
3. Sotto *Variabili utente*, premi **Nuova**. Inserisci il nome, per esempio `TRAIN_MIN_STEPS`, e il
   valore, per esempio `600`, poi **OK** due volte.
4. Avvia di nuovo Yeufonic dal menu Start o dal desktop.

Oppure in PowerShell, `setx TRAIN_MIN_STEPS 600`, poi avvia Yeufonic. Per tornare al predefinito,
elimina la variabile. L’installazione Windows imposta da sé la cartella della libreria, le cartelle da cui si può
costruire un corpus e le porte: cambiale invece nel suo `settings.ini` (vedi
[Su Windows, senza Docker](#on-windows-without-docker)). `ENGINE_URL`, `ENGINE_OUTPUT_DIR` e
`TRAINING_ENABLED` lì sono fissi.

<a id="the-app"></a>
### L’app

| Variabile | Predefinito | Cosa fa |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | le cartelle da cui si può costruire un corpus, separate da virgole, come percorsi dentro il container. Ognuna richiede un mount di volume in sola lettura; `compose.override.yml.example` ha degli esempi. `./data/corpus` è sempre offerta |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | i nomi host con cui si può raggiungere la pagina. Aggiungi un nome o un indirizzo della LAN quando pubblichi la porta; `*` disattiva il controllo |
| `ENGINE_URL` | `http://127.0.0.1:8188` | dove risponde il motore. Cambialo quando il motore gira su un’altra macchina |
| `ENGINE_KIND` | `comfyui` | quale motore è: `comfyui`, oppure `yue2cpp` per il server di yue2.cpp (`compose.cpp.yml` lo imposta). Vedi «Scegliere un motore» |
| `PICTURES_URL` | non impostato | con yue2.cpp, dove risponde il server di stable-diffusion.cpp (`compose.cpp.yml` lo imposta). Se non è impostato, le immagini non vengono disegnate su questo PC |
| `GEMMA_URL`, `GEMMA_MODEL` | non impostato, `gemma4:e4b-it-qat` | con yue2.cpp, dove risponde Ollama con Gemma, e quale modello (`compose.cpp.yml` imposta l’indirizzo). Se non è impostato, le funzioni di Gemma sono disattivate |
| `ENGINE_OUTPUT_DIR` | non impostato | la cartella di output del motore, montata nell’app. I rendering vengono rimossi da lì una volta che l’app ha la sua copia |
| `MAX_UPLOAD_MB` | `2048` | la registrazione più grande che puoi caricare, in megabyte. Il motore ha il suo limite, `ENGINE_MAX_UPLOAD_MB` sul servizio del motore, impostato allo stesso valore: alzali entrambi insieme |
| `STEMS_ON_GPU` | `1` | `0` tiene stem, separazione della voce e ascolto dei testi sulla CPU qualunque cosa dicano le Impostazioni |
| `STEMS_THREADS` | metà delle CPU | thread di torch per la separazione sulla CPU |
| `STEMS_JOBS` | 4, o un quarto delle CPU | segmenti di demucs elaborati insieme. Uno usa circa 1,8 GB e 2,5x il tempo reale, quattro usano 3,7 GB e 3,6x. Il limite di 2 GB della configurazione divisa richiede questo a 1, oppure il limite alzato |
| `WEAK_RENDER_DB` | `-24` | il livello medio, in dB, sotto il quale un take viene segnato come *Weak render* |
| `DEFAULT_CAP` | `360` | il limite di durata, in secondi (da 10 a 900), con cui parte un nuovo take finché non si cambia **Durata massima di un nuovo take** nelle Impostazioni. Il limite di un take pianificato sale comunque per adattarsi a un piano più lungo |
| `PEAK_GUARD` | `1` | con un motore che ha la protezione dei picchi, un rendering i cui picchi andrebbero in clipping viene abbassato attorno a essi prima di essere salvato. `0` la esclude |
| `PEAK_CEILING_DB` | `-0.5` | il valore massimo che un picco può raggiungere con la protezione attiva, in dB sotto il fondo scala |
| `YUE2_CHECKPOINT` | non impostato | quale modello YuE2 l’app chiede al motore: `bf16`, `int8`, o un nome di file. Se non è impostato, usa il modello a piena qualità se è installato, altrimenti quello a basso consumo. Mettilo in `.env` (`YUE2_CHECKPOINT=int8`) o in `compose.override.yml`. Vedi «Scegliere la dimensione del modello» |
| `UNLOAD_WHEN_IDLE` | `auto` | se al motore viene chiesto di scaricare i suoi modelli ogni volta che non c’è più lavoro GPU in attesa. `auto` lo fa dopo l’immagine di un take su qualsiasi GPU (a meno che non segua un’altra immagine), così FLUX.2 klein non resta nella memoria video sotto le canzoni, gli stem dell’app e gli altri programmi; e su un Mac, dove la GPU condivide la memoria del computer, ogni volta che il lavoro della GPU finisce. `1` ogni volta che finisce, `0` mai, nemmeno dopo un’immagine. Il lavoro successivo ricarica i suoi modelli. Mettilo in `.env` (`UNLOAD_WHEN_IDLE=1`) |
| `VOICE_URL` | `http://voice:8190` in `compose.yml` | dove risponde il servizio voce, per le voci registrate. Gira solo con `COMPOSE_PROFILES=voice` in `.env`; finché non risponde, l’app nasconde le voci registrate. Vedi «Voci registrate» |
| `VOICE_WARM` | `1` (l’impostazione del servizio voce stesso) | il servizio voce separa e canta la voce di un take in un suo processo, che resta caricato tra un take e l’altro. `0` esegue ciascuno come uno script a sé, come prima della 0.0.73: più lento, e nulla del servizio voce resta in memoria tra un take e l’altro |
| `VOICE_KEEP_PARTS` | `1` | conserva le due metà di un take con voce così come sono state mixate, la voce cantata con la voce scelta e la base sotto, in una cartella `voice` accanto all’audio del take (`vocal.flac`, `backing.flac`; a 24 bit, insieme formano il take finito) così che il bus Voce del rack di mastering possa modellare la voce e bilanciare i livelli dal vivo. Impostalo a `0` per scartarle dopo il mixaggio, oppure recupera spazio dalle cartelle esistenti in Impostazioni → Spazio su disco |
| `TRAINING_ENABLED` | `1` | corpus e addestramento delle LoRA; `0` li toglie dall’app. L’addestramento richiede anche `WITH_TRAINER` sul motore. Vedi «Addestrare una LoRA» |
| `DATA_DIR` | `/data` | la libreria. Serve solo quando si esegue senza i container |

<a id="training"></a>
### Addestramento

Quanto dura un addestramento e quanto può imparare. Un **passo** si addestra su due canzoni; una **passata** ha
visto ogni canzone del corpus una volta. Addestramenti più lunghi aderiscono di più al corpus, e oltre un certo punto
lo copiano invece di coglierne lo stile. I checkpoint vengono conservati, quindi un addestramento andato troppo oltre si può
riascoltare a un passo precedente con **Checkpoint**.

| Variabile | Predefinito | Cosa fa |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | il numero minimo di passi di un addestramento. I corpus piccoli hanno bisogno della soglia: dieci passate su 14 canzoni sono solo 150 passi |
| `TRAIN_PASSES` | `10` | passate su ogni canzone. Un corpus abbastanza grande da superare la soglia di passi ottiene queste: 60 canzoni danno 600 |
| `TRAIN_STEPS` | non impostato | un numero fisso di passi per ogni addestramento, al posto dei due sopra |
| `TRAIN_CHECKPOINT_EVERY` | `50` | passi tra i checkpoint che un addestramento salva |
| `TRAIN_MAX_MINUTES` | `auto` | quanta parte di ogni canzone viene usata per l’addestramento, dall’inizio, in minuti. `auto` lo calcola dalla memoria libera della scheda grafica quando un corpus viene esportato e quando inizia l’addestramento, e non scende mai sotto 3,5, non supera 6 né la canzone più lunga: circa 5,5 su una scheda da 16 GB. Preparare una canzone per l’addestramento la tiene intera sulla GPU, quindi se si esaurisce la memoria, imposta un numero più basso (`3.5`, per esempio). La finestra Log mostra cosa è stato scelto |
| `TRAIN_MAX_TOKENS` | `auto` | il contesto del Pianificatore: impara ogni canzone intera, come un’unica sequenza, e lascia fuori qualsiasi canzone troppo lunga. `auto` lo dimensiona sulla canzone più lunga dopo il taglio (almeno 8192, al massimo 16384); un numero lo fissa. Di per sé costa poco: tempo e memoria seguono la durata reale delle canzoni |
| `TRAIN_RANK_PLANNER` | `64` | quanto può contenere la metà Pianificatore, che dà forma a melodia e struttura. Più alto può catturare di più, e produce un file più grande che va più facilmente in overfitting |
| `TRAIN_RANK_DECODER` | `32` | lo stesso per la metà Suono |
| `TRAIN_DECODER_STEPS` | `1000` | passi per la metà Suono, qualunque sia la dimensione del corpus |

<a id="troubleshooting"></a>
## Risoluzione dei problemi

| Sintomo | Causa | Soluzione |
|---|---|---|
| L’intestazione dice *Motore offline* | il container del motore non è in esecuzione | `docker compose up -d engine`, poi leggi `docker compose logs engine` (con yue2.cpp il servizio è `engine-cpp`) |
| L’intestazione dice *Engine can't start: driver too old* | il driver NVIDIA non supporta CUDA 13.0, per cui è compilato il motore | aggiorna il driver, oppure metti `TORCH_CUDA=cu128` in `.env` ed esegui `docker compose up -d --build` |
| L’intestazione nomina un nodo mancante | ComfyUI è stato aggiornato e un nodo è stato rinominato (solo ComfyUI) | confronta `app/templates/*.json` con `/object_info` |
| torchaudio non riesce a caricare la sua estensione | torch, torchvision e torchaudio si sono disallineati | sono fissati insieme in entrambi i Dockerfile; lasciali così |
| `docker compose build` si blocca senza output | manca il plugin buildx | installa `docker-buildx` per il tuo Docker |
| Il motore gira ma non vede la GPU | il container non ha accesso alla GPU | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` dovrebbe mostrare la scheda |
| Un lavoro fallisce con *the GPU ran out of memory* | un altro programma usa la GPU, la scheda è piccola, o la canzone è lunga | chiudi gli altri lavori sulla GPU, abbassa il limite di durata, o per l’addestramento lascia fuori le canzoni più lunghe; vedi Requisiti |
| Un lavoro fallisce con *the engine stopped during this job* | il motore si è bloccato ed è ripartito | `docker compose logs engine` dice perché |
| **Scrivi il piano della partitura** è disattivato in Strumentale | la LoRA non è in `models/loras` | `sh scripts/fetch-models.sh`, poi `docker compose restart engine` (yue2.cpp la vede senza riavvio) |
| **Scrivi testo** è disattivato | Gemma non è in `models/text_encoders`; con yue2.cpp, il suo componente Gemma non è configurato | `sh scripts/fetch-models.sh`, poi `docker compose restart engine`; con yue2.cpp, `sh scripts/fetch-models.sh --cpp --gemma`, poi `docker compose up -d` |
| **Corpus** elenca solo LoRA, senza Nuovo corpus né addestramento | `TRAINING_ENABLED` è `0`, oppure il motore è stato compilato con `WITH_TRAINER=0`, oppure il motore è yue2.cpp, che non addestra: Corpus elenca allora le LoRA di stile installate, per importarle, consultarle, scaricarle o eliminarle | rimetti entrambi a `1`, ricompila il motore se era il secondo caso; vedi sopra «Addestrare una LoRA». Per addestrare, passa a ComfyUI |
| L’intestazione dice che manca il checkpoint | né `yue2_3b_bf16.safetensors` né `yue2_3b_int8_convrot.safetensors` è in `models/checkpoints` (ComfyUI; yue2.cpp senza il suo modello non si avvia, e il suo log lo dice) | `sh scripts/fetch-models.sh` (con yue2.cpp, `--cpp`), poi `docker compose restart engine` |
| **Renderizza questa partitura** e **Scrivi un nuovo piano** sono disattivati | nell’editor non c’è la partitura di nessun take | premi **Partitura** su un take nella libreria, o scrivi un piano |
| L’app si riavvia, e il suo log dice che non riesce ad aprire il database | `data/` appartiene a root, perché l’ha creata Docker | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`, con i tuoi id come `APP_UID` e `APP_GID` in `.env` |
| La pagina dice *This host name is not allowed* | l’hai raggiunta con un nome che non è in `ALLOWED_HOSTS` | aggiungi quel nome o indirizzo a `ALLOWED_HOSTS` in compose.yml |
| Il cursore Armonia è disattivato | l’immagine del motore è più vecchia dell’app e non ha il nodo `yue2_harmony` (con yue2.cpp, nessuna patch per l’armonia) | `docker compose up -d --build` |
| Il programma di installazione si ferma con *Cannot reach https://pypi.org* | il sito dei pacchetti Python è bloccato o molto lento dalla tua rete | premi **Retry**; se continua a fallire, imposta la variabile d’ambiente `PIP_INDEX_URL` su un mirror di PyPI prima di eseguire il programma di installazione (su Windows in *Modifica le variabili d’ambiente di sistema*), e i programmi di installazione nativi scaricheranno da lì i pacchetti Python |
| Le parole in cinese, giapponese o coreano appaiono come caselle vuote | il browser non ha un carattere per esse: frequente su un desktop Linux | installa i caratteri Noto CJK (`fonts-noto-cjk` su Debian e Ubuntu, `google-noto-sans-cjk-fonts` su Fedora), poi ricarica la pagina |

<a id="contributing"></a>
## Contribuire

Lavori sul codice, invece di limitarti a usarlo? [CONTRIBUTING.md](CONTRIBUTING.md) (in inglese) descrive il
flusso di lavoro con branch e istanza di prova, i controlli da eseguire, il fissaggio del motore e come si prepara
una versione.

<a id="credits"></a>
## Riconoscimenti

- YuE2 di HKUST M-A-P. Pesi CC BY-NC 4.0.
- SheetSage2 e MERT2 dello stesso team, per la trascrizione.
- [La LoRA strumentale di YuE2](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras), la LoRA realaudio
  con la testa del tokenizer, e il pacchetto di regolarizzatori per l’addestramento, di Mothersuperior. CC BY-NC 4.0. I programmi di installazione
  li scaricano da una copia invariata, [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies),
  con i repository dell’autore come alternativa.
- [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) di Google, per le bozze dei testi (con yue2.cpp, dalla
  [libreria di Ollama](https://ollama.com/library/gemma4)). Apache 2.0.
- [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) di Black Forest Labs, con
  Qwen3 4B come text encoder, per le immagini dei take, quando scelto. Apache 2.0.
- [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) di Lightricks, per i video musicali, quando lo aggiungi.
  LTX-2.x Community License.
- Le LoRA di stile offerte all’installazione, di becausereasons, storagejuju, atomtanstudio e ntc-ai, raccolte senza modifiche
  in [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), il cui README cita ciascuna.
  CC BY-NC 4.0.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) come motore. GPL-3.0.
- [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) di ServeurpersoCom come altro motore, con le nostre patch.
  MIT. I suoi [modelli YuE2 GGUF](https://huggingface.co/Serveurperso/YuE2-GGUF) di Serveurperso, CC BY-NC 4.0, scaricati
  prima da una copia invariata, [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies).
- [Ollama](https://github.com/ollama/ollama), per eseguire Gemma accanto a yue2.cpp. MIT.
- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) di leejet, per disegnare le immagini dei take accanto a
  yue2.cpp, con [Qwen3 4B in GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) di Unsloth come text encoder.
  MIT; l’encoder Apache 2.0.
- [Demucs](https://github.com/facebookresearch/demucs) di Meta per gli stem. MIT.
- [Applio](https://github.com/IAHispano/Applio) (insieme all’architettura RVC, agli encoder dei contenuti Spin-v2/ContentVec/HuBERT, al rilevatore di intonazione RMVPE e ai pesi preaddestrati HiFi-GAN/RefineGAN) per l’addestramento e la conversione delle voci registrate, ospitati in copia identica su [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models). MIT.
- [pymss](https://github.com/KitsuneX07/pymss) di KitsuneX07, incluso con RVC, insieme al modello vocale BS-Roformer
  di viperx e al modello Mel-Band RoFormer Karaoke di aufr33/viperx per la separazione vocale e gli stem karaoke. MIT.
- [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms) di Meta AI (CC BY-NC 4.0) abbinato a
  [uroman](https://github.com/isi-nlp/uroman) di Ulf Hermjakob / USC ISI (Apache 2.0) per l’allineamento multilingue
  dei testi sulla forma d’onda.
- [Discogs-EffNet](https://essentia.upf.edu/models.html) e i suoi classificatori, del Music Technology Group dell'Universitat Pompeu Fabra, per sentire lo stile
  di una registrazione. CC BY-NC-SA 4.0.
- [abcjs](https://github.com/paulrosen/abcjs) di Paul Rosen e Gregory Dyke, per la notazione su pentagramma.
  MIT, incluso in `app/static/` così funziona offline.

<a id="license--copyright"></a>
## Licenza e copyright

Copyright (c) 2026 Paul Shields. Tutti i diritti riservati.

Il codice di questo repository è concesso in licenza per uso personale, gratuito e non commerciale secondo lo [Yeufonic Software License Agreement](LICENSE.md). Per licenze commerciali, scrivi a yeufonic@paulshields.com.

I modelli di IA eseguiti da questo software non fanno parte di questo repository; vengono scaricati direttamente dai rispettivi autori e sono regolati dalle loro licenze e condizioni d’uso (riassunte in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Sei responsabile di leggere le condizioni dei modelli a monte e di assicurarti che il loro uso e qualsiasi distribuzione o monetizzazione dell’audio generato rispettino quelle licenze.
