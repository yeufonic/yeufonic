# Yeufonic — de handleiding

Deze handleiding gaat over het **gebruik** van de app. De installatie, en alles wat je nodig hebt voordat hij werkt, staat in de
[README](https://github.com/yeufonic/yeufonic#readme).

De app maakt nummers met YuE2, een model dat in twee stappen werkt: eerst schrijft het een **partituurplan** —
de melodie, de akkoorden en de secties, als tekst — en daarna **rendert** het dat plan naar audio.
Bijna alles hieronder volgt uit die tweedeling. Een plan kost seconden en kun je lezen, bewerken en
weggooien; een render kost minuten. Daarom laat de app je eerst het plan zien.

---

## Je eerste nummer {#your-first-song}

1. Klik op **+ Nummer** bovenaan het linkerpaneel. Het editorvenster gaat open.
2. **Schrijf een stijl.** Een zin, geen lijst met tags: *“warm indie rock, expressive female lead, jangly
   guitars, 96 BPM”*. Dit bepaalt het meest hoe het resultaat klinkt.
3. **Voeg een songtekst toe**, of klik op **Songtekst schrijven** en laat Gemma er een opzetten op basis van een beschrijving.
4. Klik op **Partituurplan schrijven**. Het venster sluit en de take verschijnt in het linkerpaneel. Met
   **Renderen zodra het plan klaar is** aangevinkt naast de knop, zoals het begint, gaat het plan
   meteen door naar de render.

Om het plan te lezen voordat er iets gerenderd wordt, vink je eerst **Renderen zodra het plan klaar is** uit. De
take stopt dan bij zijn plan: open hem, en op zijn pagina **Partituur** gooit **Een nieuw plan schrijven** opnieuw voor een melodie die je
niet bevalt, voor de prijs van een paar seconden, en **Deze partituur renderen** rendert hem. Een take die nog geen audio heeft
wordt aangevuld; een take die al audio heeft wordt gerenderd als een nieuwe take ernaast, dus een render
overschrijft nooit een take die je wilt houden. **Een nieuw plan schrijven** werkt net zo: bij een take met audio komt het nieuwe plan in een nieuwe take ernaast (met *new plan* in de titel), en de take die je hebt gehoord houdt zijn partituur en audio.

De take verschijnt in de bibliotheek rechts en speelt in de balk onderaan.

### Het takepaneel en de editor {#the-take-panel-and-the-editor}

Het **linkerpaneel** toont de laatste take waarop je klikte, alleen om te lezen: de stijl, de klankinstellingen, de
eerste regels van de tekst, en de partituur als toonsoort, tempo, lengte en de akkoorden van elke sectie.
**+ Nummer**, **+ Cover** en **+ Instrumentaal** bovenaan beginnen iets nieuws; die van het soort
take is gemarkeerd. Het pijltje naast het paneel klapt het in, zodat de takes de breedte krijgen,
en weer uit. Losse toetsen werken op de take die het paneel toont (M voor het masteringrack, E voor
de editor en meer): zie [Sneltoetsen](#hot-keys). Klik op de kop van een blok (Stijl, Klank, Tekst, Partituur) om het tot die kop in te klappen; het paneel onthoudt dat in deze browser.

Een take maken en veranderen gebeurt in het **editorvenster**. De hoofdknop in het paneel zegt wat
past: *Bewerken*, of *Het plan nakijken en renderen* als er een plan klaarstaat. **Video** ernaast opent de [muziekvideo](#music-videos) van de take, zodra het videomodel is geïnstalleerd. De knoppen
**Partituur** en **Nog eens** op een kaart openen het ook, net als dubbelklikken op een kaart. Het heeft drie
kolommen (het nummer, de tekst en de klank), alles in beeld, met de partituur op een eigen tabblad.

Het venster sluiten, met **Sluiten**, het kruisje of Escape, bewaart wat je hebt geschreven.

De knop na **Sluiten**, rechtsboven, laat het venster het hele browservenster vullen, en
een tweede klik zet het terug op de gewone grootte. Het venster opent zoals je het de vorige keer achterliet. Schermvullend
neemt de tekstkolom de hele hoogte: het tekstvak (als het al woorden heeft) en de structuur groeien mee in
de ruimte, en de speler blijft onderaan de kolom.

De bovenste rij van het venster heeft, groter, de knopjes van de takekaart: Opnieuw zingen, Variaties,
Meer proberen, Binnenin, Eruit halen, Normaliseren en Verplaatsen, elk waar de kaart het zou tonen. Normaliseren is blauw
zolang de take genormaliseerd is, en een klik zet hem dan terug op het niveau waarop hij werd gerenderd; Binnenin
licht op zolang de take andere takes bevat, en sluit het venster om ze onder de take te tonen.

### Een opgenomen stem {#a-recorded-voice}

Een take kan gezongen worden met een stem die getraind is op opnames van iemand die zingt: jijzelf, of de zanger of zangeres van een corpus. De take wordt zoals altijd gerenderd; daarna wordt de zang gescheiden, opnieuw gezongen met de stem en terug over de rest gemixt. Stemmen maak en beheer je op de pagina **Stemmen**, vanuit het menu. Daarvoor is de optionele stemdienst nodig (in de README „Recorded voices”); zonder die dienst zijn de stemvelden verborgen.

#### Een stem maken {#making-a-voice}

**Nieuwe stem** maakt een stem van je eigen opnames, of een die getraind wordt op de nummers van een corpus. Een stem van opnames begint leeg, en de pagina verzamelt ze:

- **Opnemen…** opent de recorder. Elke take die je houdt, gaat naar de stem zoals hij gezongen is, nooit met autotune bijgewerkt.
- **Uploaden…** neemt audiobestanden.
- **Uit de bibliotheek…** voegt opnames toe die je al hebt, zoals zang die je voor een cover hebt opgenomen. Elke opname heeft een speler om eerst te luisteren, en wordt gekoppeld, niet gekopieerd.

Bij elke opname staat of het een stem alleen is (**alleen zang**, aangevinkt voor wat je hier hebt opgenomen) of een nummer, dat eerst gescheiden wordt. De pagina telt de zang: ongeveer tien minuten over je hele bereik is ruim genoeg, en een korte opname geeft al een herkenbare stem. Druk dan op **Trainen**.

Het trainen wacht op zijn beurt op de GPU en toont de voortgang in de taakindicator en het logboek. **Opnieuw trainen** traint opnieuw op de opnames zoals ze nu zijn, of op de nummers van het corpus. **Waarvan hij leerde** bewaart de gescheiden zang van elk nummer en de getrainde fragmenten, om te beluisteren. Instellingen → *Stemtraining* bepaalt van hoeveel zang een stem leert, hoeveel rondes en welke trainerarchitectuur wordt gebruikt (**RefineGAN 32k + Spin-v2** als standaard, aangevinkt in de installatieprogramma's en met een vraag vooraf voordat er wordt gedownload als dit is overgeslagen, of **HiFi-GAN 48k + ContentVec** onder de Applio-engine).

#### Instellingen van een stem {#settings-for-a-voice}

Dit zijn de standaardwaarden van de stem, ingesteld op zijn pagina. Een take kan eigen instellingen hebben (hieronder).

| Instelling | Wat ze doet |
|---|---|
| **Octaaf** | Zet de stem een heel octaaf hoger of lager, voor iemand wiens bereik ver van dat van de take ligt. |
| **Zangniveau**, **Instrumentniveau** | De balans van de remix. |
| **Gelijkenis** | Hoe dicht de stem bij de eigen klanken van de zanger blijft. Hoger lijkt meer, en kan bewerkter klinken. Op 100% kan de stem de woorden verliezen: woorden die hij de zanger nooit hoorde zingen, kunnen verminkt klinken, en de editor zegt dat. |
| **Formant** | De grootte van de stem, met dezelfde toonhoogte: *Dieper* klinkt groter, *Helderder* kleiner. |
| **Mengverhouding** | Hoeveel van de zang de stem zingt; de rest is de gerenderde zang waaruit hij ontstond. |
| **Ruimte** | Een korte ruimte onder de omgezette zang (*Droog*, *Subtiel* of *Meer*), zodat hij in de mix zit. |
| **Helderheid** | *Auto* tilt het hoge deel op naar dat van de gerenderde zang; *Uit* laat het zoals omgezet. |
| **Adem en medeklinkers** | Hoeveel ze de eigen klanken van de gerenderde zang houden: *Behouden* blijft helder maar draagt er een spoor van, *Omgezet* kan scheuren. |
| **Dynamiek** | Wiens volume de zang van frase tot frase volgt: dat van de take, zoals gerenderd, of de eigen aanzwellingen van de stem. |
| **Staartgate** | Laat zachte galmstaarten en zwak overspraakgeluid aan het eind van gezongen regels zacht wegsterven, zowel vóór als na de omzetting (*Uit*, *Zacht*, *Standaard*, *Stevig* of *Strak*). Zet hem hoger richting *Stevig* of *Strak* als je laag gekreun aan het eind van frasen hoort; verlaag richting *Zacht* of *Uit* als zachte, ademende einden afgekapt klinken. |
| **Stemdrempel** | Hoe zeker de toonhoogtedetectie moet zijn voordat een frame als gezongen noot wordt gezongen (*Gevoelig*, *Gebalanceerd*, *Strikt* of *Zeer strikt*). Striktere standen behandelen onzekere ademgeluiden en wegstervende staarten als stemloos, zodat het stemmodel ze niet langer als laag gekreun zingt. |
| **Toonhoogtegrens** | Laagste gezongen toonhoogte (*50 Hz* tot *140 Hz*, standaard *75 Hz*). Alles onder deze frequentie wordt als stemloos behandeld in plaats van gezongen; verhogen tot bij de laagste echte noot van de zanger voorkomt laag gekraak en gekreun een octaaf lager aan het eind van frasen. |

#### Een stem in een take gebruiken {#using-a-voice-in-a-take}

Kies in de editor de stem onder **Opgenomen stem**. **Instellingen** ernaast opent alle dertien instellingen hierboven voor alleen deze take; de take houdt ze, en de knop meldt *eigen instellingen* als ze afwijken van die van de stem. Hetzelfde inklapbare paneel **Steminstellingen** is beschikbaar in **Jam** onder **Zang → Klank:** wanneer een opgenomen stem is gekozen (en **Heel nummer** legt alle dertien instellingen vast op de opgeslagen take).

#### Een stem beluisteren voordat je hem gebruikt {#hearing-a-voice-before-you-use-it}

**Beluisteren**, in die instellingen, laat de stem een korte loop zingen, *Een zingende man* of *Een zingende vrouw*, steeds opnieuw terwijl je de instellingen verandert, zodat je elke wijziging hoort terwijl je hem maakt. **Opslaan als nieuwe stem…** bewaart wat je hoort als een eigen stem, op hetzelfde model.

**Je eigen loops.** De twee loops komen met de app; je kunt er zelf bij zetten:

1. Zoek of neem 15 tot 30 seconden op van één stem die alleen zingt: droog, zonder begeleiding, galm of harmonieën.
2. Sla hem op als FLAC, WAV, MP3, M4A, OGG of Opus, met de naam die je in de lijst wilt zien.
3. Zet hem in de map *voice-loops* van de bibliotheek: `data/voice-loops` met Docker; op Windows in de map `data` van de installatie, tenzij `data_dir` in `settings.ini` een andere bibliotheekmap noemt.
4. Open **Instellingen** opnieuw: hij staat erbij onder zijn bestandsnaam.

#### Stemmen delen en importeren {#sharing-and-importing-voices}

- **Stem downloaden** slaat een getrainde stem op als zip om aan iemand te geven.
- **Stem importeren…** voegt er een toe: die zip, of een RVC-model van elders (het `.zip`- of `.rar`-archief, of de `.pth` en `.index` samen gekozen). Een stem die zonder index is geïmporteerd, krijgt die later met **Index toevoegen…**: Gelijkenis steunt erop.
- **Kant-en-klare stemmen**, RVC-modellen die anderen hebben getraind, zijn te vinden op sites zoals [voice-models.com](https://voice-models.com/): **Stem importeren…** neemt het `.zip`- of `.rar`-archief zoals het is gedownload.
- Het recept van een take noemt zijn stem en de instellingen van de take ervoor, en bij het importeren wordt de stem met die naam op deze installatie gebruikt, als die er is.

#### Een schone stem krijgen {#getting-a-clean-voice}

Het resultaat is omgezette zang over een gescheiden begeleiding, dus minder naadloos dan zang die het model zelf zong.

- Een stem leert de galm en de productie van de opname mee met de zanger, dus schone, droge zang met een heldere leadzang geeft een schonere stem dan een corpus van gemixte nummers.
- Eén nummer of een korte opname geeft een herkenbare stem, maar een die woorden kan vervagen die hij nooit gezongen heeft gehoord.
- Een stem die op veel meer zang en met veel meer rondes is getraind, zoals kant-en-klare stemmen vaak zijn, houdt de woorden ook bij een hoge Gelijkenis.
- Als je aan het eind van gezongen regels een laag, kreunend artefact hoort (doordat de toonhoogtedetectie zich vastbijt in zachte galmstaarten of overspraak terwijl een frase wegsterft), zet dan **Staartgate** op *Stevig* of *Strak* en **Stemdrempel** op *Strikt* of *Zeer strikt* (laat **Toonhoogtegrens** op *75 Hz* staan of verhoog die tot vlak bij de laagste echte noot van de zanger).

### Geavanceerde instellingen {#advanced-settings}

De knop **Geavanceerd** in de kop van de editor opent instellingen alleen voor deze take. De meeste nummers
hebben ze nooit nodig. Ze worden met de take bewaard, dus *Bewerken* vindt ze zoals je ze achterliet.
De knop licht op als een instelling afwijkt van de standaard, en **Standaardwaarden herstellen** zet ze
allemaal terug.

Elk getal wordt gebruikt zoals je het invult. Een getal buiten het gebruikelijke bereik van een instelling (het bereik dat de rij noemt) kleurt het vak oranje en wordt toch gebruikt, voor wie wil experimenteren; een getal dat de engine niet kan nemen, zoals een top_p boven 1, wordt bij het verlaten van het vak op de dichtstbijzijnde waarde gezet die hij neemt, en het vak meldt dat.

**Waarden ver van de standaard kunnen een take laten mislukken.** Deze instellingen veranderen wat het model gevraagd wordt, en sommige combinaties (een hoge plannertemperatuur met een levendigere Variatie van het plan, bijvoorbeeld) maken het plan onleesbaar of laten het renderen mislukken. Mislukt een take na een wijziging hier, druk dan op **Standaardwaarden herstellen**, of breng de waarden dichter bij hun standaard, en probeer het opnieuw; het logboek noemt de waarden waarmee een mislukt plan of render liep.

Sommige werken op het plan, andere op de render en het uiteindelijke bestand:

- **Diffusiestappen** (16–64, standaard 32): hoeveel stappen de audiodecoder zet. Meer stappen duren
  langer om te renderen.
- **De stijl volgen/CFG** (0–100, standaard 1.0): hoe strak de muziek de stijl en de tekst volgt, de sturing
  van de fase die de partituur in klank omzet (CFG). Boven 1.0 komt hij er dichter bij; eronder dwaalt hij af. Het
  verschil is subtiel bij kleine waarden, en een render duurt iets langer. Elke waarde die de engine aanneemt kan worden ingevoerd:
  een heel hoge sturing klinkt eerder ruw dan trouwer. Zichtbaar als de engine het heeft: yue2.cpp, of de ComfyUI-engine
  in de nieuwste versie (bouw een oude Docker-engine opnieuw om het te krijgen).
- **Vermijden:** woorden om van weg te sturen, zoals “drums” of “rap vocals”. Ze worden aan de stijl
  toegevoegd als “avoid: …”. Het is een hint voor de planner, geen garantie: de renderer heeft geen negatieve prompt.
- **Toonsoort vastzetten:** het plan wordt naar deze toonsoort verplaatst nadat de planner het heeft geschreven. De planner negeert
  een toonsoort die in de stijl wordt genoemd, dus dit gebeurt op de partituur zelf: elke noot en elk akkoord schuift
  hetzelfde interval op en de voortekening wordt herschreven. Een mineurplan blijft mineur, en alleen
  de grondtoon verschuift. Een plan dat de app niet zeker kan lezen, zoals een in een modus of met een toonsoortwissel
  halverwege, blijft in de toonsoort van de planner en het log zegt dat.
  De planner kan niet om een toongeslacht gevraagd worden, dus de vergrendeling noemt alleen de toon; voor een nummer in mineur maak je er een paar en hou je een mineurversie (**Meer proberen** maakt er meerdere tegelijk).
- **Tempo vastzetten** (BPM): het plan wordt op dit tempo vastgezet, dat elk tempo in de stijl of in de
  eigen partituur van de planner vervangt, en de render volgt het.
- **Maatsoort** (Auto, 4/4, 2/4, 3/4 of 6/8): de partituur wordt in deze maatsoort geschreven en de render volgt haar: 3/4 voor een wals, 6/8 voor een wiegend ritme. Auto laat het aan de planner, die meestal in vieren schrijft. Niet voor een cover, die de maatsoort van zijn opname houdt.
- **Tokenlimiet van de partituur** (standaard 8192): het meeste dat de planner mag schrijven. Een lagere grens voorkomt dat het plan van een kort nummer
  uitdijt.
- **Limiet voor aangehouden akkoord** (maten, standaard 8): het maximale aantal maten dat de planner op één grondtoon blijft voordat
  hij moet wisselen.
- **Bonus voor toonsoortvreemde harmonie** (0–10, standaard 0): hoe sterk de planner naar geleende akkoorden
  en grondtonen buiten de hoofdtoonsoort wordt geduwd. Deze twee werken op de keuzes van de planner, dus ze tonen zich als
  een verschil in de akkoorden van het plan, meer dan als een duidelijk hoorbaar verschil. Vergelijk in het venster
  Partituur.
- **Stemmen volgen de aanwijzingen** (een vinkje onder het tekstvak, dat verschijnt als de tekst een stemaanwijzing heeft zoals
  `[male voice]`; aan voor een nieuwe take): de melodie van elke aangewezen regel schuift per octaaf naar waar de stem zingt die
  de aanwijzing noemt. Zie [De tekst](#the-words).
- **Deze structuur precies volgen** (een vinkje onder het tekstvak, niet in Geavanceerd; nummers; standaard uit): het plan schrijft precies de secties die de tekst noemt, in
  volgorde, en geen andere. Uit geeft de planner het nummer zelf vorm en voegt vaak een intro, outro of
  interlude toe, of laat een sectie weg. Een plan kan nog steeds eindigen voordat de lijst op is.
- **Delen beginnen anders** (Harmonie volgen, Altijd, Nooit): of een sectie mag beginnen met dezelfde
  akkoorden als de vorige. *Harmonie volgen* zet het aan vanaf Kleurrijk en laat het daaronder uit; *Altijd* en
  *Nooit* beslissen voor deze take op elk niveau, om twee plannen met en zonder te vergelijken.
- **Doelluidheid:** het niveau waarop een take wordt genormaliseerd. Geldt alleen als normaliseren aan staat.
- **Eindfade** (seconden, standaard 3): de lengte van de fade als een take bij de lengtegrens wordt
  afgekapt.
- **Sampling** (ingeklapt onderaan het venster): de eigen samplingwaarden van de planner en de muziekfase, temperature, top_p, top_k en repetition_penalty, voor wie ze als getal wil. Een leeg vak volgt de Variatie van het plan (de planner) of de Interpretatie (de muziekfase) en toont die waarde grijs; een ingevulde waarde vervangt alleen die, en de kaart zet dan *(eigen)* naast het Plan of de Interpretatie. De waarden worden bewaard met de take en zijn receptbestand. Waarden ver van de presets kunnen de planner een partituur laten schrijven die niet te renderen is.

### Wat je in het vak Stijl zet {#what-to-put-in-the-style-box}

YuE2 leest dit als de beschrijving van een opname, dus beschrijf een opname. Taal, genre, stem,
instrumenten, sfeer, tempo en productie, ongeveer in die volgorde, alles in één zin. Losse lijsten met tags
werken slechter, en sectiemarkeringen zoals `[Verse]` horen in de tekst, niet hier.

De chips **Zang** eronder schrijven voor je in de stijl: vrouwelijk, mannelijk of duet, en een karakter
zoals ademend of rauw. Ze zijn een typsnelkoppeling, en je kunt het resultaat met de hand aanpassen.

**Klanken**, onder het vak, biedt instrumenten, speelwijzen, genres, productie en ritme. Klik op iets om het aan de stijl toe te voegen, of nog eens om het eruit te halen, en geef met de vier balkjes aan hoe sterk je het wilt, van Subtiel tot Leidend. De instrumenten staan in groepen zoals Synths, Strijkers en Koper: klik op een groep om die te openen. Wat je in het vak typt, verschijnt daar ook. Hoe je de stijl van een opname krijgt, staat bij [De stijl eruit halen](#extracting-the-style).

### De tekst opzetten {#drafting-the-lyrics}

**De structuur.** Boven het tekstvak heeft een nummer, zolang het geen woorden bevat, een **structuur** om op te bouwen, zoals een instrumentaal nummer: een lijst delen die je kunt herschikken, weghalen en aanvullen (intro, couplet, pre-chorus, refrein, brug, tussenspel, outro).

- **Beginnen met…** vult hem met een gangbare vorm, en de tooltip van elke vorm zegt waarvoor hij geschikt is.
- Een **tussenspel** is een instrumentale passage: de schrijver zet zijn tag op een eigen regel, en de planner speelt hem met de instrumentstem.
- **Delen in het tekstvak zetten** zet de tags erin als lege delen om met de hand onder te schrijven.
- Zodra het vak woorden heeft, is de songtekst wat er gezongen wordt en stapt de structuur opzij.

**Songtekst schrijven**, naast het tekstvak, vraagt waar het nummer over gaat en schrijft woorden voor de delen die je hebt opgebouwd.

- **Regels in een couplet of refrein** bepaalt hoe lang elk is: meer regels in een deel maken een langer nummer, omdat de planner ongeveer zoveel muziek schrijft als er woorden zijn.
- De stijl erboven bepaalt de sfeer.
- Gemma schrijft het concept op dezelfde engine, en het komt in het vak met een titel als je er geen had gegeven; een [externe LLM](#external-llm) kan het in plaats daarvan schrijven, in te stellen bij Instellingen.
- Het venster sluit zodra het concept begint, en de voortgang staat naast het tekstvak.

De knoppen van de teksteditor voegen elk van deze delen ook toe, plus stemaanwijzingen (+ Man, + Vrouw, + Beide).

**Hoe de regels klinken** bepaalt het ritme en rijm waar de schrijver naar streeft, van *Natuurlijk* (standaard) tot *Kort en krachtig* of *Lang en vloeiend*: [De woorden](#the-words) zet elke keuze op een rij.

Het is een eerste versie. De regels lopen en rijmen, maar een model grijpt naar bekende beelden, en niets controleert of een regel al van iemand anders is. Lees het en maak het van jezelf voordat je plant.

---

## Een nummer schrijven vanuit een prompt: alle opties {#writing-a-song-from-a-prompt-every-option}

**+ Nummer** heeft inmiddels veel opties. Geen ervan is verplicht: een stijl en wat tekst zijn genoeg, zoals in
[Je eerste nummer](#your-first-song). Dit hoofdstuk loopt ze allemaal langs in de volgorde waarin de editor ze toont,
in zijn drie kolommen (het nummer, de tekst en de klank), en daarna wat je na het plan doet. Het eindigt met een
tabel van veelvoorkomende wensen, zoals een langer nummer of een refrein dat anders klinkt dan het couplet.

De kolommen kunnen breder of smaller: sleep de balk tussen twee kolommen (hij verschijnt als de muis boven de tussenruimte is) en dubbelklik erop voor de gewone breedtes. De breedtes worden in deze browser bewaard. In een smal venster staan de kolommen in plaats daarvan onder elkaar.

### Het nummer {#the-song}

- **Titel.** Optioneel. Leeg gelaten wordt de eerste regel van de tekst gebruikt.
- **Stijl.** De lijst **Een stijl kiezen…** heeft 200 vertrekpunten, van afrobeats tot zydeco, op alfabet.
  Een keuze vult het vak Stijl met een volledige beschrijving, die je daarna kunt bewerken. De chips eronder zijn tien
  snelle starts voor een nummer: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B en dance pop. Zie [Wat je in het vak Stijl zet](#what-to-put-in-the-style-box).
- **Stijl schrijven.** Typ een kort idee in het vak Stijl en druk op **Stijl schrijven** naast **Een stijl kiezen…** om
  het uit te werken tot een rijke, gedetailleerde YuE2-stijlprompt met subgenre en tijdperk, specifieke instrumenten en
  speeltechnieken, ritme- en basgroove, tempo, harmonische kleur, productiekarakter, sfeer en zangstijl (of
  leadinstrumenten in de modus Instrumentaal). Hiervoor wordt de LLM gebruikt die je bij Instellingen koos: je externe
  LLM draait meteen zonder te wachten achter een render, terwijl lokale Gemma in de wachtrij op de GPU staat en na
  afloop weer uit het geheugen wordt gehaald. Het triggerwoord van een actieve stijl-LoRA blijft vooraan staan.
- **Een eigen stijl bewaren.** **Opslaan**, naast de lijst, bewaart wat er in het vak Stijl staat onder een naam die je
  kiest. Het eerste item van de lijst, **Opgeslagen stijlen**, opent de stijlen die je bewaarde; het prullenbakje ernaast verwijdert er een, en de
  zoekfunctie van de lijst vindt ze samen met de 200. Bewaren onder een naam die al bestaat vervangt die stijl. Het triggerwoord van een
  stijl-LoRA wordt niet bewaard, en wordt opnieuw ingevuld voor de LoRA die gekozen is als je de stijl gebruikt.
- **Een tempo in de stijl is maar een hint.** De planner kiest meestal zijn eigen. Om het tempo vast te zetten, gebruik **Tempo vastzetten** in
  Geavanceerd.
- **Zang.** De chips schrijven een stem (vrouwelijk, mannelijk, duet en een karakter) voor je in de stijl.
- **Stijl-LoRA.** Onderaan de klankkolom. Zie [Stijl-LoRA's](#style-loras).

### De tekst {#the-words}

**De structuur.** Boven het tekstvak staat, zolang het geen woorden heeft, een lijst met secties: de volgorde die
het nummer zal volgen. Elke rij kan in een andere sectie veranderen, omhoog of omlaag (of gesleept) worden, of verwijderd, en de
chips onder de lijst voegen een sectie toe. De secties zijn intro, couplet, pre-refrein, refrein, bridge, interlude en outro.
Een **interlude** is een instrumentale passage: hij heeft geen woorden, en de planner speelt hem met de instrumentale stem.
(`solo` is geen sectie die de planner kent; de interlude is de manier om er een te vragen.)

**Beginnen met…** vult de lijst met een gangbare vorm. Beweeg de muis over een keuze om te zien waar die bij past:

| Vorm | Secties | Past bij |
|---|---|---|
| Couplet, refrein, bridge | couplet, refrein, couplet, refrein, bridge, refrein | het klassieke nummer: pop, rock, country |
| Kort | couplet, refrein, couplet, refrein | folk, punk, vroege rock-'n-roll |
| Intro en outro | intro, couplet, refrein, couplet, refrein, outro | ballades, softrock, singer-songwriters |
| Verhaal | couplet, couplet, refrein, couplet, refrein, outro | verhalende nummers, folk, country |
| Pop met pre-refrein | couplet, pre-refrein, refrein, couplet, pre-refrein, refrein, bridge, refrein | moderne pop, dance-pop, poprock |
| Hook eerst | refrein, couplet, refrein, couplet, refrein, bridge, refrein | pop uit het streamingtijdperk, indiepop |
| Kort en simpel | couplet, refrein, couplet, refrein, refrein | punk, garagerock, rockabilly |
| Hiphop | intro, couplet, refrein, couplet, refrein, couplet, outro | rap, hiphop, trap, R&B |
| Dubbele bridge | couplet, refrein, couplet, refrein, bridge, bridge, refrein, refrein | powerballads, progressieve en symfonische rock |
| Interlude | couplet, refrein, interlude, couplet, refrein, bridge, refrein | rock, poprock, indie |
| Alle delen | intro, couplet, pre-refrein, refrein, interlude, couplet, pre-refrein, refrein, outro | pop, dance-pop |

**Hoeveel secties.** De planner schrijft meestal 8 tot 10 secties, wat de tekst ook vraagt, dus een lijst van meer
dan 10 wordt samengeperst en de woorden van de secties die hij laat vallen worden niet gezongen. De bouwer waarschuwt als de lijst
zo lang is. Een nummer wordt niet langer door meer secties; elke sectie wordt gewoon korter. Zie
[Het nummer langer maken](#making-the-song-longer).

**Delen in het tekstvak zetten** plaatst de secties als lege tags, klaar om er met de hand onder te schrijven. Zodra het vak
woorden heeft, wordt de tekst gezongen, en gaat de bouwer opzij.

**Songtekst schrijven.** Beschrijf waar het nummer over gaat en een model schrijft woorden voor de secties die je hebt opgebouwd. Het vraagt
drie dingen:

- **Regels in een couplet of refrein** (4, 6 of 8; standaard 6). Meer regels in een sectie geven een langer nummer,
  omdat de planner ongeveer zoveel muziek schrijft als er woorden zijn. Een intro, bridge of outro blijft op 2 tot 4 regels,
  en een interlude heeft er geen.
- **Hoe de regels klinken.** De lijst toont de lettergrepen waar elke regel op mikt. De oude schrijver maakte bijna altijd dezelfde
  rijmende regels van acht lettergrepen, en dit verandert dat:

| Keuze | Mikt op | Wat je krijgt |
|---|---|---|
| Natuurlijk (standaard) | 3-13 lettergrepen | Een mix van korte en lange regels, wat rijm, geen vaste maat |
| Regelmatig rijm | 6-10 lettergrepen | Gelijke regels die per twee rijmen: de traditionele vorm, en wat de schrijver vroeger deed |
| Gesproken ritme | 5-14 lettergrepen | Spreektalig en ritmisch, als spreken of rap, met binnenrijm |
| Los rijm | 4-13 lettergrepen | Sommige regels rijmen, sommige half, sommige niet, met wisselende lengtes |
| Kort en krachtig | 3-6 lettergrepen | Korte regels en herhaalde zinnen |
| Lang en vloeiend | 10-14 lettergrepen | Lange regels die stromen als een gedachte |

  De laatste keuze wordt onthouden. Het zijn doelen, geen garanties: een taalmodel volgt ze nauw aan de
  uitersten (kort en krachtig, lang en vloeiend) en losser in de tussengebieden.
- **De opdracht** zelf, in je eigen woorden, en de stijl hierboven, die de sfeer zet. De opdracht wordt met de take bewaard,
  dus een take openen en op **Songtekst schrijven** klikken toont waar het over moest gaan, klaar om te veranderen en opnieuw te schrijven.

Het concept komt in het tekstvak, en het venster sluit zodra het begint. Het is een eerste concept: lees het en maak het
je eigen.

**Deze structuur precies volgen** (het vinkje onder het tekstvak, standaard uit). De planner neemt de sectietags
van de tekst als leidraad, en schrijft uit zichzelf een eigen vorm: hij voegt vaak een intro en outro toe,
ruilt een bridge voor een interlude en een couplet, of perst een lange lijst samen. Met dit aan schrijft het plan precies de
secties die de tekst noemt, in die volgorde, en geen andere. Het kan geen intro of outro toevoegen die jij
niet hebt gezet. De planner beslist nog steeds hoe de muziek gaat en wanneer elke sectie begint. Geldt alleen voor nummers.

**Wie zingt welke regel: stemaanwijzingen.** Een losse regel tussen vierkante haken die een stem noemt, zegt wie de
volgende regels zingt, tot de volgende aanwijzing of de volgende sectie:

```
[Verse 1]
[male voice]
The ferry leaves at half past nine
I watch the harbour lights go by
[female voice]
I wait beside the ticket line

[Chorus]
[both voices]
Carry me over, carry me home
```

Schrijf een aanwijzing als `[male voice]`, `[female voice]` of `[both voices]`, elk op een eigen regel tussen vierkante haken.

- De uitgevouwen teksteditor heeft de knoppen **+ Man**, **+ Vrouw** en **+ Beide** in de kop om ze bij de cursor in te voegen.
- Dit zijn de vormen waarmee de functie is uitgeprobeerd, plus `vocal` voor `voice` (`[female vocal]`) en `[male and female voices]` voor beide.
- Je kunt na een komma eigen woorden toevoegen, zoals in `[female voice, soft and close]`; ze veranderen niet wie er zingt.
- Een deel zonder aanwijzing wordt aan de planner overgelaten.
- Andere schrijfwijzen worden ook gelezen, zodat elders geschreven teksten niet worden genegeerd: `[man]`, `[woman]`, `[duet]`, een aanwijzing in de tag van een deel zoals `[Verse 2 - female vocal]`, en een aanwijzing tussen ronde haken, `(female voice)`. Vierkante haken zijn de veiligere gewoonte: woorden tussen ronde haken zijn meestal achtergrondzang, en worden misschien gezongen.

**Een aanwijzing alleen beslist de stem niet.** Wie er zingt, hangt vooral af van hoe hoog de melodie geschreven is: dezelfde regel een octaaf hoger wordt door een vrouw gezongen, en de planner schrijft een couplet graag in twee octaven en wisselt ongeveer elke vier regels, wie er ook is aangewezen.

- **Stemmen volgen de aanwijzingen** (een vinkje onder het tekstvak, zichtbaar zodra de tekst een aanwijzing heeft; aan voor een nieuwe take) houdt de aanwijzingen aan: als het plan wordt geschreven, wordt elk aangewezen stuk melodie met hele octaven verplaatst naar waar die stem zingt, laag voor een man en hoog voor een vrouw. Verder verandert er niets aan het plan.
- Het gebeurt opnieuw voor elke render, dus het volgt een wijziging in de woorden of in de partituur.
- Op de pagina Partituur doet **Stemmen naar aanwijzingen** hetzelfde één keer met de partituur in het vak, voor een take die zonder het vinkje is gemaakt; sla de partituur op en render hem.

Drie dingen om te weten:

- **Wie een regel zingt is nog deels toeval.** Met de melodie op zijn plek gaan de meeste regels naar de aangewezen
  stem, maar een render kan er toch een aan de andere stem geven. Render opnieuw met een andere seed, of gebruik
  **Meer proberen**.
- **Beide** legt de regel waar een vrouw zingt en laat de tweede stem aan de render, die er vaak een
  in een refrein zet. Het vraagt om een duet meer dan dat het er een maakt: hoeveel je van de tweede stem hoort verschilt per
  render. Er is nog geen manier om twee zangers op één regel te schrijven zonder dat de tekst eronder lijdt.
- Een take gemaakt voordat dit vinkje bestond houdt zijn partituur zoals die is; vink het aan, of gebruik **Stemmen naar aanwijzingen**, om hem bij te werken.

**Met de hand schrijven.** De knop Uitvouwen opent een editor op volle grootte met knoppen voor intro, couplet, pre-refrein,
refrein, bridge, interlude, outro en instrumentaal. Een sectie is een regel zoals `[Verse]` gevolgd door zijn regels; een
tag zonder regels eronder, zoals `[Interlude]`, is een instrumentale passage.

### De klank {#the-sound}

- **Harmonie** (de schuif): hoe gedurfd de akkoorden zijn. Een nieuw nummer begint op **Gevarieerd**, met de interpretatie
  op **Breed** (en **Standaard** voor covers): in onze eigen tests gaf die combinatie de muzikaal interessantste uitvoeringen, dus het is een goed vertrekpunt. Verschuif
  een van beide naar smaak. Bestaande takes houden waarmee ze gemaakt zijn. Uit zichzelf schrijft de planner graag een lus van
  vier akkoorden en gebruikt die in elke sectie, en elk niveau trekt hem daar wat verder vandaan. De niveaus bouwen
  op elkaar voort:

  | Niveau | Wat het met de akkoorden doet | Kies het als |
  |---|---|---|
  | Vertrouwd | Niets: de akkoorden van YuE2, vaak één lus voor het hele nummer | Je de eerste ingeving van de planner mooi vindt, of de eenvoudigste begeleiding wilt |
  | Gevarieerd | Ontmoedigt het precies herhalen van akkoorden die het net gebruikte, dus kleurt ze anders (een F, dan een Fmaj7) maar blijft in de toonsoort | De lus te gelijk klinkt en je wilt dat het nummer conventioneel blijft |
  | Kleurrijk | Hetzelfde, sterker: couplet en refrein gaan uit elkaar, met rijkere akkoorden. Een sectie mag ook niet met dezelfde akkoorden beginnen als de vorige, dus een refrein begint niet meer als zijn couplet | Je wilt dat het refrein een opstuwing is, geen herhaling. Een goede eerste stap |
  | Avontuurlijk | Ontmoedigt kort geleden gebruikte *grondtonen*, niet alleen schrijfwijzen, dus de harmonie moet reizen, en leent akkoorden van buiten de toonsoort | Je wilt beweging en verrassing, en let op een akkoord dat vreemd klinkt |
  | Daarbuiten | Gedurfd, met een trek naar akkoorden buiten de toonsoort | Experimenten. Reken erop dat je wat plannen weggooit |

  Vanaf Kleurrijk komen de akkoordkeuzes per sectie meer verschillend uit: meer verschillende akkoorden in een
  nummer, meer patronen van vier maten die niet herhalen, en minder refreinen die het begin van het couplet kopiëren. Het plan blijft
  een gewoon nummer, dus het loont om een of twee niveaus hoger te proberen voordat je naar een wildere Variatie van het plan grijpt.
  In **Geavanceerd** kan **Delen beginnen anders** op *Altijd* of *Nooit* worden gezet om een plan met en zonder
  de refreinregel te testen; de standaard, *Harmonie volgen*, staat aan vanaf Kleurrijk. Een stijl als trap of ambient is vaak
  van nature op lussen gebouwd, dus verwacht daar een kleinere verandering dan in pop of rock. Zie [Harmonie](#harmony) voor de metingen.
- **Variatie van het plan.** Hoe vrij de planner al het andere schrijft. Zie [Variatie van het plan](#plan-variety).
- **Interpretatie.** Hoe de noten worden gespeeld bij het renderen. Zie [Interpretatie](#interpretation).
- **Lengtegrens.** Het laatste moment waarop het nummer mag eindigen. Zie [Lengte](#length).
- **Modus.** *Volledig* houdt de akkoorden van het plan; *melodie* laat de begeleiding vrij. *Geen partituur*, voor nummers, schrijft
  helemaal geen plan: zie [Een nummer zonder partituur](#a-song-with-no-score).
- **Seed**, en **deze seed houden**. Zie [De seed, en een take reproduceren](#seed-and-reproducing-a-take).
- **Productieafwerking** en **Volume normaliseren.** Zie [Productieafwerking](#production-polish).
- **Renderen zodra het plan klaar is**, naast de knop onderaan het venster, maakt het plan en de render
  zonder tussendoor te stoppen. Het staat in het begin aangevinkt, en de editor onthoudt je keuze. Vink het uit om eerst het
  plan te lezen.
- **Geavanceerd** (de knop in de kop): diffusiestappen, De stijl volgen/CFG, Vermijden, Toonsoort vastzetten, Tempo vastzetten, de langste partituur,
  akkoordduur, bonus voor harmonie van buiten, Secties die anders openen, doelluidheid en de eindfade. Zie
  [Geavanceerde instellingen](#advanced-settings).
- **Mastering** (de knop links ervan, of druk op **M**, als de take geluid heeft) opent het masteringrack boven de editor voor de take die erin staat. De knop is groen zolang het rack verandert hoe de take klinkt. Wissel in de balk onder de kop tussen de bussen **Master** en **Zang** om de hele mix vorm te geven of de geïsoleerde zang apart te bewerken met live bediening voor **Zangniveau** (-12 tot +12 dB), **Achtergrond** (-12 tot +6 dB) en een uitsluitend live **Solo**-knop (takes met een opgenomen stem, inclusief takes met vocale harmonie, bewaren hun zang- en begeleidingshelft van vóór de mix automatisch; andere gezongen takes gebruiken gescheiden stems of bieden **Stems maken** aan). De modules van het rack, op volgorde:

  1. **DS-201 Ruisonderdrukker & Gate** (hieronder)
  2. Een EQ in 1073-stijl
  3. Een parametrische equalizer
  4. Een compressor
  5. **501 Chorus Echo** (hieronder)
  6. Een stereo-imager (Master-bus)
  7. **480L Mastering Reverb** (hieronder)
  8. **3D-ruimte** (Master-bus, hieronder)
  9. Een limiter

  Elke module klapt in tot zijn balk met de pijl links ervan, en de take onthoudt welke ingeklapt zijn. Draaiknoppen en faders stel je in door verticaal te klikken en slepen (**Shift** voor fijnafstemming, dubbelklik om te resetten), zodat scrollen met twee vingers op het trackpad het rack altijd soepel laat scrollen.

  **DSP-engine (`WEBAUDIO | WASM`).** De schakelaar in de kop van het rack staat standaard op **WASM**, dat de volledige masteringstrip (DS-201 Ruisonderdrukker & Gate, 2x-overbemonsterde 64-bits 1073- en 7-bands EQ, zero-latency 76-LN FET-compressor, 501 Chorus Echo, Vintage Stereo Imager, algoritmische 480L-reverb en 4x-overbemonsterde 670 true-peak brickwall-limiter met ITU-R BS.1770-4 LUFS- en true-peak-meting) in één enkele Rust WebAssembly AudioWorklet-doorgang draait. Schakel op elk moment terug naar **WEBAUDIO** om te vergelijken; via onversleutelde externe HTTP (waar browsers AudioWorklet uitschakelen) valt het rack automatisch terug op Web Audio.

- **DS-201 Ruisonderdrukker & Gate**, als eerste in de keten op zowel de Master- als de Zang-bus (in zowel WASM als Web Audio), combineert twee onafhankelijke trappen voor ruisbeheersing met 6 fabriekspresets:
  - **DE-NOISER:** een muziekveilige adaptieve breedband-ruisonderdrukker voor aanhoudende ruis, brom en ruimtelucht, met de focusmodi **BROAD** (volledig spectrum), **HISS** (hoogfrequente band-, microfoon- en luchtruis) en **HUM+HISS** (50/60 Hz netbrom, gerommel en hoge ruis met behoud van de zangkern), **SUPPRESS**-diepte (`0-100%`), **FLOOR**-gevoeligheidsgrens (`-75` tot `-20 dB`) en een live LED-meter voor de dB-reductie.
  - **KEY FILTER:** vormt het sidechain-triggersignaal met **LO CUT** (`20 Hz` tot `2 kHz`, om kick- en basoverspraak weg te filteren) en **HI CUT** (`500 Hz` tot `20 kHz`, om hi-hat- en bekkenoverspraak weg te filteren), plus uitsluitend live **KEY LISTEN** om het gefilterde triggersignaal solo te beluisteren tijdens het afstellen van de filters (wordt nooit mee-geëxporteerd).
  - **DYNAMICS:** schakelt tussen een soepele soft-knee neerwaartse **EXPANDER** en een **GATE** met dubbele drempelwaarde en hysterese, met **THRESH**, **RATIO / HYST**, **RANGE** (`-80` tot `0 dB` verzwakkingsvloer), **ATTACK**, **HOLD**, **RELEASE**, verkeerslichtlampjes voor **CLOSED / HOLD / OPEN** en een live verzwakkingsmeter.

  **De parametrische equalizer.** Elk van zijn zeven banden is een punt in de grafiek:

  - Sleep een punt opzij voor de frequentie, en omhoog of omlaag voor de versterking.
  - Draai het scrollwiel erboven voor de breedte; dubbelklik om hem terug te zetten.
  - De strook onder de grafiek stelt het soort van de gekozen band in (lage afsnijding, lage shelf, bel, notch, hoge shelf, hoge afsnijding) en zet hem aan of uit.
  - **Vlak** zet elke band terug op 0 dB, en de knop in de hoek van de grafiek verandert hoeveel decibel hij toont.

  **Toetsen.** Met het rack open speelt en pauzeert de spatiebalk de take, sluit **M** het rack en verplaatsen de pijltjestoetsen je erin en stellen ze het volume in, zoals op de hoofdpagina. Escape sluit het rack, en nog eens de editor.

- **501 Chorus Echo**, tussen de compressor en imager/reverb op zowel de Master- als de Zang-bus, modelleert een klassieke tape-echo, stereo BBD-chorus en 3-verenreverb:
  - **CHORUS**-drukknop + **INTENSITY**-knop: vloeiende tweefasige stereochorus.
  - **ECHO**- en **S on S**-drukknoppen: 4-kops tapedelay (**MODE** 1 tot 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) plus de extra lange Sound-on-Sound-kop (`0,55 s` tot `1,8 s`), met tapeverzadiging, hoogfrequent-demping in de feedback, subtiele wow en flutter, **REPEAT / SINGLE** (feedback tegenover eenmalige slapback), **DIRECT ON/OFF** kill-dry en optionele **SYNC** gekoppeld aan de gedetecteerde BPM van de take (`1/16` tot `1/2`).
  - **REVERB** (**VOLUME** van `OFF` tot `100%`): 3-verenreverb, plus wet-only **TONE** (**BASS** en **TREBLE**, ±10 dB), LED-ingangsniveaubalk en 8 fabriekspresets.

- **480L Mastering Reverb**, tussen de imager en 3D-ruimte, voegt vintage studioruimte toe op maat van mastering: 6 basisalgoritmes (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* en *Room*), 32 klassieke 480L v3.0 bank- en masteringpresets met <strong>&lt;</strong> / <strong>&gt;</strong> knoppen, schakelbare 12/24 dB/oct pre-reverb HPF en LPF, Mid/Side-ingangs- en uitgangsmatrices, een door het droge signaal aangestuurde **Dynamische Wet-Ducker** met een 8-LED-meter voor versterkingsreductie, stereobreedte (0–150%) en een 24 dB/oct **Mono-Maker**, lineair-fase Dry/Wet-mix met **Mastering-schaal** (fijn bereik van 0–10%), **Delta (Solo Wet)** en een schakelaar tussen de klassieke 6-fader **LARC**-interface en de alles-in-één **Mastering-weergave**.

- **3D-ruimte**, een module van het rack tussen de reverb en de limiter, plaatst de take om je heen voor een koptelefoon, op een van twee manieren:

  | Vanuit | Wat je instelt |
  |---|---|
  | **Mix** | Twee virtuele luidsprekers voor (**Breedte**) en twee achter (**Achter**), met **Surround** voor hoeveel van de breedte en sfeer van de mix uit die achter komt; sleep de luidsprekers ook over de cirkel. **Hoogte** tilt ze allemaal op en **Ruimte** voegt een korte ruimte toe. |
  | **Stems** | Elke stem van de take wordt apart geplaatst: kies er een onder de cirkel, sleep hem dan rond de cirkel om hem te plaatsen, en het scrollwiel spreidt hem. **Stems maken** opent het venster Stems als de take er geen heeft. |

  **Voor**, **Breed** en **Rondom** stellen alles in één keer in. Wat je hoort is voor een koptelefoon en nooit deel van het eigen bestand van de take. Om het te bewaren:

  - **Downloaden**, onder Koptelefoon, slaat het op als WAV.
  - **FLAC** en **AC-3**, onder 5.1-luidsprekers, slaan de take op voor surroundluidsprekers (vanuit stems gaat elk naar de luidsprekers aan weerszijden van zijn plek).
  - Het venster Opslaan van de take biedt dezelfde downloads zolang zijn Ruimte aan staat.

### Het nummer langer maken {#making-the-song-longer}

De lengte van een nummer wordt bepaald door zijn plan, en de render volgt de lengte van het plan. Dit is wat hem verschuift:

| Om te krijgen… | Doe dit |
|---|---|
| Een langer nummer | Geef elke sectie meer regels (**Regels in een couplet of refrein**: 6 of 8) |
| Een trager, langer nummer | Zet een **Tempo vastzetten** in Geavanceerd. Hetzelfde plan duurt langer bij minder BPM |
| Een langer nummer door secties toe te voegen | Werkt niet: een plan heeft zo'n 8 tot 10 secties, dus meer worden alleen korter of samengeperst |
| Meer dan het plan toelaat | Schrijf een nieuw plan; lengtes variëren sterk tussen runs met dezelfde tekst |
| Een nummer dat eindigt aan het eind van zijn tekst | Verhoog de lengtegrens alleen als hij wordt afgekapt; de grens is een plafond, geen doel |

### Na het plan {#after-the-plan}

- **Deze partituur renderen** maakt een nieuwe take zodra de geopende take al audio heeft, dus een render overschrijft nooit een
  take die je wilt vergelijken. Een take die nog geen audio heeft wordt aangevuld.
- **Deze melodie houden** (nadat je de tekst van een take hebt veranderd): zingt de partituur van de take met de nieuwe tekst, als nieuwe take. De
  melodie kan geen secties of noten bijkrijgen, dus als je tekst meer secties heeft dan de melodie, of veel meer of veel minder
  lettergrepen dan hij noten heeft (lange regels op een melodie gemaakt voor korte, of korte op een gemaakt voor lange), vinkt
  het vakje zichzelf uit en wordt er een nieuw plan geschreven, met een regel die zegt waarom. Zie [Zelfde melodie, nieuwe tekst](#same-tune-new-words).
- **De bibliotheek filteren.** De knoppen **Nummer**, **Cover** en **Instrumentaal** naast de filters tonen alleen die
  soorten in de geopende ruimte; kies er meer dan één, of geen voor alle soorten.

---

## Het plan lezen en verbeteren {#reading-and-fixing-the-plan}

Het plan is geschreven in **ABC-notatie**: muziek als platte tekst, letters in plaats van stippen op een notenbalk.
Chris Walshaw bedacht het begin jaren negentig om folkmelodieën per e-mail te versturen, en het bleef.

Je hoeft het niet te kunnen lezen. De app toont hetzelfde plan als **akkoordenschema** en als echte **notatie
op notenbalken** onder de editor, en **Pianoroll** opent het geheel op volle grootte. Maar de tekst is wat YuE2
schreef en waaruit het rendert, dus het loont om je erin te kunnen redden.

### Een plan lezen {#reading-a-plan}

Een plan begint met een kop, één letter en een dubbele punt per regel:

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Regel | Betekent |
|---|---|
| `X:1` | het nummer van de melodie. Elk ABC-bestand begint met een |
| `M:4/4` | de maatsoort — vier tellen per maat |
| `L:1/32` | de eenheidslengte: een losse letter duurt een tweeëndertigste noot |
| `Q:1/4=120` | het tempo — een kwartnoot op 120 tellen per minuut |
| `V:` | declareert een stem. YuE2 schrijft er twee, een zanglijn en een instrumentale lijn |
| `K:D#m` | de toonsoort, dis mineur. `K:` staat altijd aan het eind van de kop |

Daarna de muziek zelf:

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **Noten zijn letters.** `d16` is een D die 16 eenheden duurt. Kleine letters klinken een octaaf hoger dan hoofdletters,
  en `'` of `,` verschuiven ze verder.
- **`-` bindt** een noot aan de volgende, zodat ze als één klinken.
- **`z` is een rust**, met een lengte zoals een noot. Een hoofdletter `Z` is een rust van een hele maat.
- **Akkoorden staan tussen dubbele aanhalingstekens**, zoals `"D#m"`, en staan voor de noot waarop ze beginnen. Dit
  is wat **zoeken en vervangen** bewerkt.
- **`|` is een maatstreep**, en **`%` begint een opmerking** — zo worden secties gemarkeerd:
  `% intro`, `% verse`, `% chorus`.

Dat fragment zegt dus: dis mineur, vier vierde, 120 tellen per minuut, en tijdens de intro zwijgt de
stem terwijl ze het akkoord draagt, terwijl het instrument een gebonden D en A speelt, daarna G en A.

Twee praktische gevolgen. **De akkoorden bewerken is veilig**, ook als de noten ondoorgrondelijk lijken — het zijn alleen
de stukken tussen aanhalingstekens, en al het andere kan blijven zoals het is. En **als je het plan bewerkt, gebruikt de render
wat je bewerkte**, dus er een verbeteren is vaak sneller dan opnieuw gooien tot er een goede uitkomt.

### Ernaar luisteren {#hearing-it}

Het tabblad **Notatie** heeft een speler boven de notenbalken. Klik op **Afspelen** om het plan te horen zoals het in het
vak staat, bewerkingen en al, om een melodie waar je aan twijfelt op het gehoor te beoordelen voordat je er een render aan
besteedt. De noten die hij speelt lichten mee op, en zijn tempoknop verandert alleen de voorbeeldweergave,
niet de partituur. Afspelen stopt wat de spelerbalk speelde, omdat twee dingen tegelijk niemand
helpen, en het venster sluiten — of naar Akkoorden of Tekst gaan — stopt het ook, zodat niets blijft
spelen zonder een knop binnen handbereik.

**Instrumenten** speelt elke partij met een instrument dat de stijl noemt, in plaats van de hele tijd een piano:

- Een stijl die *electric guitar, drums* zegt, klinkt met een gitaar, zijn akkoorden gespeeld door een tweede, en een bas eronder. Een gezongen lijn wordt door een stem vervangen, de melodie van een instrumentaal nummer niet.
- Een stijl die drums noemt, krijgt ook een drumpartij, geschreven op de eigen maatsoort van de partituur — een backbeat voor rock, four-on-the-floor voor dance, een ride voor jazz, iets spaarzamers voor een ballade — en die speelt van begin tot eind, omdat de partituur geen delen heeft om te zwijgen.
- De regel naast de speler zegt wat er gekozen is, en het vinkje weghalen gaat terug naar de piano die je anders zou horen.

Dit is een lezing van de stijl, niet van de render: YuE2 bepaalt de echte uitvoering en voegt partijen toe die de partituur nooit had, dus zie het als het plan gespeeld in de juiste kleuren en niet als hoe de take zal klinken.

**MIDI downloaden** slaat de partituur op voor een DAW:

- Elke partij is een eigen track, op een eigen kanaal, met het instrument dat de voorvertoning gebruikte op dat kanaal: de zanglijn, de instrumentlijn en, tenzij je **Akkoorden** uitvinkt, de akkoordsymbolen als akkoordpartij met de bas ernaast (de enige plek waar de harmonie als noten is geschreven), en drums op kanaal 10 als de stijl erom vraagt.
- De instrumenten zijn General MIDI-programmanummers, dus je DAW speelt ze met zijn eigen klanken, en het tempo en de maatsoort staan in het bestand.
- Een plan dat halverwege van maatsoort wisselt, wordt geschreven in de maatsoort waarmee het begint — alleen die wordt vastgelegd — terwijl de noten hun eigen lengtes houden.

Klikken op een noot in de notenbalken zet de cursor op de ABC die hem schreef.

**Buiten het bereik.** Een partituur met een noot boven of onder wat deze instrumenten kunnen spelen, wordt met hele octaven verschoven gespeeld tot hij past, en de regel naast de speler zegt hoeveel; de notenbalken, het MIDI-bestand en de partituur zelf blijven ongewijzigd. De instrumenten zijn niet allemaal even groot — een bas gaat veel lager dan een piano —, daarom staat de regel er als een partituur verschoven wordt. Een partituur zonder noten heeft niets te spelen en zegt dat.

**De klanken.** De speler heeft zijn notensamples nodig, die geen deel van de app zijn: elk instrument is ongeveer 7 MB, wordt de eerste keer dat een voorvertoning het gebruikt van zijn bron gehaald en in de bibliotheek bewaard, zodat het daarna offline werkt. **Afspelen** haalt wat de huidige partituur nodig heeft en begint dan, en **Klanken ophalen** haalt hetzelfde zonder af te spelen, voor wie het liever vooraf klaar heeft.

### De pianorol {#the-piano-roll}

Klik boven in de editor op **Pianoroll** om de melodie op een raster van toonhoogte en tijd te zien en te vormen, in plaats van ABC-letters te bewerken. **Klaar** sluit hem.

De partituur wordt in lagen getoond: **Zang** (de gezongen melodie, hemelsblauw), **Instr.** (het instrument, amber), **Harmonie** (groen) en **Akkoorden** (vaag, achter de melodie). Met **Laag**, linksboven, kies je waaraan je werkt. Bij **Alle** kun je alles selecteren en bewerken, en komt een nieuwe noot in de laag van de noot waarop je het laatst klikte. Bij elke andere laag kun je alleen die laag selecteren, komen nieuwe noten daarin en is de rest vervaagd. Het oog naast een laag verbergt hem en de luidspreker dempt hem. Een laag kiezen verandert geen enkele noot: **Verplaatsen naar…** zet de geselecteerde noten in een andere.

De **Vocal**-baan is één gezongen lijn: een render zingt de melodie ervan, dus noten die daar gestapeld staan (een harmonie boven de melodie) worden niet gezongen, en de rol meldt dat naast toonsoort en tempo. Een gestapelde noot krijgt geen eigen woord en de woorden erna blijven op hun plaats. Wil je harmonieën, vraag er dan om in de stijl (bijvoorbeeld "vocal harmonies" of "backing vocals").

De **Harmony**-baan (groen) bevat harmonie die je zelf schrijft, alleen op de woorden die je kiest: tot drie noten gestapeld op de melodie. Ze blijft in de partituur, maar gaat nooit naar YuE2: zodra de take gerenderd is, zingt de eigen stem van de take haar, een kopie van de leadstem, gestemd op elke geschreven noot (zie [Vocale harmonie](#vocal-harmony)). Een geschreven noot klinkt alleen terwijl de leadstem zingt, op haar ritme en woorden. **Naar Harmonie verplaatsen**, naast de waarschuwing over gestapelde noten, houdt de melodie in de Vocal-baan en verplaatst de noten die erop gestapeld zijn naar de Harmony-baan.

#### Noten bewerken {#editing-notes}

- **Een noot toevoegen:** Klik op een lege plek in het raster. De noot klinkt meteen en is zo lang als de laatste die je langer of korter maakte, of anders één stap van **Raster**.
- **Noten selecteren:** Klik op een noot, of houd <kbd>Shift</kbd> of <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> ingedrukt en klik er meer aan. Sleep een kader over lege ruimte om een passage te selecteren. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> op macOS) of **Alles selecteren** selecteert alles in de laag waaraan je werkt, of de hele partituur bij **Alle**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> of **Vanaf cursor ▶** selecteert vanaf de afspeelkop tot het eind.
- **Noten verplaatsen:** Sleep een geselecteerde noot opzij om te veranderen wanneer hij klinkt, of omhoog en omlaag voor de toonhoogte. Alles wat geselecteerd is gaat mee, ook de woorden. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> verplaatst de geselecteerde noten een halve toon, <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> op macOS) een octaaf.
- **Lengte wijzigen:** Sleep de rechterrand van een noot. Zijn er meer geselecteerd, dan worden ze allemaal evenveel langer of korter. **Raster** (1/32, 1/16, 1/8 of 1/4 noot) is de stap waarmee noten verschuiven en rekken.
- **Noten verwijderen:** Klik met rechts op een noot, of dubbelklik erop. Selecteer er meer en druk op <kbd>Delete</kbd> of <kbd>Backspace</kbd> om ze samen te verwijderen. Verwijder je bij **Alle** het eind van een nummer, dan gaan de akkoorden en sectienamen boven de leeg geworden maten ook weg.
- **Kopiëren, knippen, plakken en herhalen:** Selecteer noten, ze worden dan wit, en druk op <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) of **Kopiëren**. <kbd>Ctrl</kbd>+<kbd>X</kbd> knipt ze. <kbd>Ctrl</kbd>+<kbd>V</kbd> of **Plakken** zet ze neer vanaf de maat waarin de afspeelkop staat, over wat daar stond, en <kbd>Ctrl</kbd>+<kbd>D</kbd> herhaalt ze er direct achter. Hun woorden gaan mee, en bij **Alle** ook hun akkoorden. Een hele sectie houdt haar naam waar je haar plakt. Plak je haar aan het eind van het nummer, dan komen haar woorden ook aan het eind van de songtekst.
- **Ongedaan maken en opnieuw:** elke bewerking, verplaatsing, lengteverandering, toevoeging en verwijdering van een noot komt in de geschiedenis. Druk op <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) om ongedaan te maken, en <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> of <kbd>Ctrl</kbd>+<kbd>Y</kbd> om opnieuw te doen.
- **Toetsen beluisteren:** klik op een toets van het pianoklavier links om de toonhoogte te horen.
- **Maximaliseren:** klik op **Maximaliseren** in de bovenbalk om de pianorol over de volle breedte van het browservenster uit te rekken.

#### Tijdlijn, secties en akkoorden {#timeline-sections-and-chords}

Bovenaan staan de maatnummers met de secties, en daaronder de akkoorden. Klik of sleep in een van beide rijen om de afspeelkop te verplaatsen.
- **Een sectie een naam geven:** Klik met rechts of dubbel in de rij met maatnummers, typ de naam (`intro`, `verse`, `chorus` enzovoort) en druk op <kbd>Enter</kbd>.
- **Een akkoord toevoegen of wijzigen:** Klik met rechts of dubbel in de rij met akkoorden en typ de naam, bijvoorbeeld `Am7` of `G/B`. <kbd>Enter</kbd> bewaart het, <kbd>Tab</kbd> gaat naar het volgende akkoord en <kbd>Escape</kbd> laat het zoals het was.
- **Een akkoord verplaatsen:** Kies **Akkoorden** als laag. Elk akkoord wordt dan als geheel geselecteerd, gesleept, gekopieerd en verwijderd.
- **Lege maten harmoniseren (Gaten vullen):** klik op **Gaten vullen** in de werkbalk om lege maten in de instrumentale begeleiding te vullen met noten gemaakt uit de akkoordprogressie.
- **Lege maten weghalen (Gaten dichten):** klik op **Gaten dichten** om lege, stille maten in beide stemmen weg te halen, waarbij de noten en akkoorden erna naar links schuiven om ongewenste gaten in het arrangement te dichten.

#### Een melodie inspelen {#playing-a-tune-in}

- **Een piano op het computertoetsenbord:** Druk op **Toetsenbord**. De middelste rij letters speelt de witte toetsen, de rij erboven de zwarte, en <kbd>Z</kbd> en <kbd>X</kbd> gaan een octaaf omlaag en omhoog. De letters staan op de piano links. Druk nog eens op **Toetsenbord** om de sneltoetsen terug te krijgen.
- **Een MIDI-keyboard:** Sluit het aan, druk op **MIDI** en sta het toe als de browser erom vraagt. Het speelt en neemt dan op zoals de letters, met zijn sustainpedaal, en wordt de volgende keer vanzelf teruggevonden. De knop is er in Chrome, Edge en Firefox, op de pc waarop Yeufonic draait.
- **Opnemen:** Druk op de opnameknop naast **Afspelen**. Na een maat klikken wordt vanaf de afspeelkop geschreven wat je speelt, op de dichtstbijzijnde stap van **Raster**. De knop noemt de laag waar het in komt: **● Zang opnemen** voor de gezongen melodie, **● Instr. opnemen** voor een instrument. Het vervangt wat die laag daar had, en één keer ongedaan maken haalt het weer weg.
- **Wat de take ervan maakt:** De zang houdt zich aan een melodie in **Zang**. Wat in **Instr.** staat is een leidraad: YuE2 kiest het instrument en speelt het op zijn eigen manier, en een eenvoudige lijn komt duidelijker door dan veel noten tegelijk. **Harmonie** wordt door de stem van de take zelf gezongen, dus je hoort het alleen terwijl er gezongen wordt.

#### Met je eigen melodie beginnen {#starting-from-your-own-tune}

Open de pianorol in een nieuw nummer of instrumentaal stuk dat nog geen partituur heeft, en teken of speel een melodie. Druk op **Klaar** en dan op **Deze partituur renderen**: de take houdt je melodie, en een nummer zingt je woorden erop. Laat in een nummer een of twee maten vrij vóór de zang, want YuE2 neuriet de eerste woorden vaak of slaat ze over als de zang op de eerste tel begint.

#### YuE2 de rest laten schrijven {#letting-yue2-write-the-rest}

**Verder schrijven** houdt alles vóór de maat waarin de afspeelkop staat, noot voor noot, en laat YuE2 de rest van de partituur schrijven, tot het eind van je songtekst of van de structuur van een instrumentaal stuk. Klik bovenaan om de maat te kiezen. Druk nog eens voor een andere versie, of maak het ongedaan. Je hoort het resultaat zodra je de partituur rendert.

- **Een melodie afmaken die je begon:** schrijf eerst de hele songtekst, met de sectielabels, zodat YuE2 weet wat er nog komt.
- **Een af nummer langer maken:** zet de nieuwe secties in de songtekst, verwijder het instrumentale slot als dat er is, en druk op **Verder schrijven**.
- **Luister naar het nieuwe deel:** de woorden komen er niet altijd duidelijk uit. Probeer dan een andere versie.

#### Tekst en karaoke {#lyrics-and-karaoke-tracking}

Onderaan de pianorol zet een eigen tekstspoor elke lettergreep op de zangmelodie:
- **Gecombineerde knop Tekst koppelen:** De gesplitste knop **Tekst koppelen** kiest automatisch de beste bron voor de huidige partituur: **Op opname afstemmen** voor een cover waarvan de woorden van de opname zijn herkend, **Op take afstemmen** voor een gerenderde prompt-take, of **Op melodie afstemmen** als er geen audiotiming is. Klik op het pijltje **▾** naast de knop om op elk moment handmatig **Op opname afstemmen**, **Op take afstemmen** of **Op melodie afstemmen** te kiezen.
- **Wisselen en herstellen:** Na het toepassen licht de knop op en toont **Op opname afgestemd**, **Op take afgestemd** of **Op melodie afgestemd**. Nogmaals klikken (of **Origineel herstellen** kiezen in het menu **▾**) zet de tekst terug zoals die ervoor stond.
- **Op opname afstemmen:** Zet elk woord op de noot waarop de opname het zingt via de herkende woordtijden en het beatraster (inclusief maatsoortwisselingen, lege intromaten en lange tussenspelen). Gemiste woorden komen netjes tussen omliggende ankers, en niet-gezongen woorden worden weggelaten zonder de rest te verschuiven.
- **Op take afstemmen:** Zet elk woord op de noot waarop de gerenderde take het werkelijk zingt, met de beats van de take en ankers per gedeelte over lange tussenspelen. De eerste keer wordt de zang gescheiden en beluisterd, wat een paar minuten kan duren; daarna gaat het snel. Improvisaties of overgeslagen stukken blijven leeg in plaats van gevuld te worden met losse willekeurige woorden. Vereist een take met audio in een taal die Whisper verstaat.
- **Op melodie afstemmen:** Frasebewuste melodische uitlijning zonder audiotiming, waarbij rusten worden gerespecteerd en meerlettergrepige woorden netjes over zangnoten worden verdeeld.
- **Achtergrondzang en echo's tussen haakjes:** Zinnen tussen haakjes die op getranscribeerde zangnoten worden gezongen verschijnen tussen haakjes op de piano roll zodat je ze kunt bekijken en bewerken; gesproken regels boven rusten worden weggelaten.
- **Lettergrepen bewerken:** Klik op een woord in de strook (of selecteer een gezongen noot en druk op <kbd>L</kbd>) en typ. <kbd>Tab</kbd> gaat naar de volgende noot. Meer woorden, of lettergrepen met streepjes (`Hel- lo world`), vullen ook de noten erna.
- **Markering bij aanwijzen:** de muis over een tekstlabel bewegen markeert de bijbehorende noot in het raster, en over een zangnoot bewegen markeert het label eronder.
- **Karaokebal:** tijdens het afspelen stuitert een geanimeerde bal over elke noot terwijl die gezongen wordt, en lichten de actieve lettergreep en de rasternoot in realtime op.
- **Woorden zoals ze gezongen worden:** Terwijl je **Met de take** afspeelt, toont de strook elk woord wanneer het in de take te horen is, met het woord dat gezongen wordt verlicht. De eerste keer wordt de take daarvoor beluisterd, zoals bij **Op take afstemmen**. Stop, en de woorden van de noten zelf staan er weer.

#### Afspelen en harmonische begeleiding {#playback-and-harmony-accompaniment}

Druk op <kbd>Space</kbd> of klik op **▶ Afspelen** om vanaf de cursor af te spelen. De afspeellijn veegt over het raster en werkt maat, tel en verstreken tijd bij.

- **Hoorbare klik (metronoom):** afspelen heeft standaard een hoorbare klik, met een geaccentueerde woodblocktik op de eerste tel van elke maat en zachtere klikken op de andere. Druk op <kbd>C</kbd> of <kbd>M</kbd> (of klik op **Klik** in de transportbalk) om de metronoom op elk moment aan of uit te zetten.
- **Harmonische akkoordbegeleiding:** afspelen synthetiseert warme, polyfone akkoordpads rechtstreeks uit de akkoordprogressie van de partituur. Ook als de zang- of instrumentale sporen zwijgen, blijft de harmonische ruimte muzikaal en warm in plaats van in dode stilte te vallen. Druk op <kbd>H</kbd> (of klik op **Akkoorden** in de transportbalk) om de akkoordbegeleiding aan of uit te zetten.
- **Per maat navigeren:** druk op <kbd>Pijl links</kbd> en <kbd>Pijl rechts</kbd> om maat voor maat terug en vooruit te gaan, of <kbd>Home</kbd> om meteen naar het begin te gaan.
- **Afspelen met:** de keuzelijst naast **Chords** speelt vanaf de cursor audio mee met de pianorol. **Met de take** speelt de take zelf; **Met de opname** speelt de opname waar een cover of instrumental van gemaakt is, en volgt de eigen tellen van die opname zodat een gespeeld tempo in de maat blijft. Handig bij een nummer dat je niet kent.
- **L/R splitsen:** Naast de keuzelijst **Afspelen met**, schakelt gesplitste stereoweergave in bij **Met de take** of **Met de opname**. MIDI-noten, kliktrack en akkoorden van de piano roll gaan naar links en de audio van de take of opname naar rechts, zodat je op het gehoor direct kunt controleren of noten en tekst gelijk lopen. Kan live tijdens het afspelen worden omgeschakeld.
- **Roll-klank:** het menu bovenaan kiest het instrument waarmee de pianorol speelt. De eerste keer worden de klanken opgehaald (minder dan 10 MB) en bewaard.

#### Sneltoetsen {#keyboard-shortcuts}

| Toets | Actie |
|---|---|
| <kbd>Space</kbd> | Afspelen / pauzeren |
| <kbd>Pijl links</kbd> | Eén maat terug |
| <kbd>Pijl rechts</kbd> | Eén maat vooruit |
| <kbd>Home</kbd> | Terug naar het begin (maat 1) |
| <kbd>C</kbd> of <kbd>M</kbd> | Hoorbare klik (metronoom) aan / uit |
| <kbd>H</kbd> | Akkoordbegeleiding aan / uit |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Geselecteerde noten verwijderen |
| Rechtsklik | De noot onder de muisaanwijzer verwijderen |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | De geselecteerde noten een halve toon omhoog of omlaag verplaatsen |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | De geselecteerde noten een octaaf omhoog of omlaag verplaatsen |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | De geselecteerde noten kopiëren, knippen of plakken |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | De geselecteerde noten er direct achter herhalen |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Laatste bewerking ongedaan maken |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Opnieuw |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Alles in de laag selecteren |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Alles in de laag vanaf de afspeelkop selecteren |
| <kbd>+</kbd> of <kbd>=</kbd> | Horizontaal inzoomen |
| <kbd>-</kbd> of <kbd>_</kbd> | Horizontaal uitzoomen |
| <kbd>0</kbd> | Naar de noten scrollen (passend maken) |
| <kbd>L</kbd> | De tekst van de geselecteerde zangnoot bewerken |
| <kbd>Escape</kbd> | Selectie wissen, of het partituurvenster sluiten |

### Harmonie {#harmony}

Uit zichzelf schrijft YuE2 graag een lus van vier akkoorden en blijft daar. De schuif **Harmonie** trekt het weg
van akkoorden die het net gebruikte, zonder de structuur van het nummer te breken.

| Niveau | Wat je krijgt |
|---|---|
| Vertrouwd | De akkoorden van YuE2. Vaak één lus voor het hele nummer |
| Gevarieerd | Vermijdt het herhalen van dezelfde akkoorden. Blijft in de toonsoort |
| Kleurrijk | Couplet en refrein krijgen verschillende progressies, met rijkere akkoorden. Een sectie mag niet beginnen zoals de vorige |
| Avontuurlijk | Houdt de harmonie in beweging en leent akkoorden van buiten de toonsoort |
| Daarbuiten | Gedurfd, en gaat verder buiten de toonsoort |

**Een nieuw plan schrijven** gebruikt de huidige stand van de schuif, dus je kunt opnieuw gooien met dezelfde tekst en gedurfdere
akkoorden en vergelijken.

Dit is gemeten in plaats van aangenomen — één tekst, twee stijlen, elk drie seeds:

| | Vertrouwd | Gevarieerd | Kleurrijk | Avontuurlijk | Daarbuiten |
|---|---|---|---|---|---|
| Verschillende akkoorden in een nummer | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Maten met een akkoord buiten de toonsoort | 0% | 0% | 0% | 13% | 24% |
| Patronen van vier maten die niet herhalen | 29% | 38% | 50% | 63% | 64% |

Elk plan, op elk niveau, hield geldige secties en akkoorden. In plaats daarvan om gedurfde harmonie vragen in de
stijltekst — “jazz harmony”, “borrowed chords” — had geen meetbaar effect.

### Variatie van het plan {#plan-variety}

In *Geavanceerd* bepaalt **Variatie van het plan** hoe vrij de planner schrijft. Waar Harmonie op de
akkoorden werkt, werkt dit op alles: melodie, structuur en lengte.

- **Rustig:** het stabielst. Weinig akkoorden, en een melodie die niet afdwaalt.
- **Normaal:** de standaard.
- **Levendig:** wat meer akkoorden en wendingen.
- **Gedurfd:** rijkere harmonie, zo'n drie keer de normale akkoordenschat, terwijl de melodie
  herkenbaar van hetzelfde soort blijft.
- **Eigenzinnig:** rusteloos. De akkoorden blijven veranderen, en de melodie springt van register van de ene
  sectie naar de volgende. Voor vreemde, grillige nummers.
- **Wild:** het rusteloost van allemaal, en kan halverwege van toonsoort veranderen.

### Een nummer zonder partituur {#a-song-with-no-score}

**Geen partituur**, de derde keuze van **Modus**, zingt de tekst zonder enig plan: YuE2 schrijft de melodie en
de akkoorden terwijl het zingt, zoals de oorspronkelijke YuE deed, en het nummer wordt meteen gerenderd met **Zingen zonder partituur**.
Het klinkt vaak heel anders dan een gepland nummer.

Wat een plan stuurt heeft hier niets om op te werken, dus **Harmonie**, **Variatie van het plan**, **Deze melodie houden** en **Deze structuur precies volgen**
worden gedimd zolang dit gekozen is, en er is geen partituur om te lezen of te bewerken. YuE2 bepaalt
de lengte, tot aan de grens. Toonsoort vastzetten en Tempo vastzetten bereiken het alleen als woorden in de stijl. Opnieuw zingen,
Variaties, Meer proberen en de nieuwe tekst werken allemaal, elk opnieuw gezongen zonder partituur. **Een nieuw plan schrijven** geeft de take een
partituur, en Modus gaat terug naar *volledig*. Het is alleen voor nummers vanuit een prompt: een cover is de partituur van zijn opname, en een
instrumentaal heeft er een nodig om de stem buiten te houden. Beide engines kunnen het.

---

## Renderen {#rendering}

### Interpretatie {#interpretation}

De partituur bepaalt de noten. De **interpretatie** bepaalt hoe ze gespeeld worden.

| Interpretatie | Wat je hoort |
|---|---|
| Standaard | De gewone lezing van YuE2 |
| Strak | strakker en gepolijster |
| Los | rauwer en spontaner |
| Rustig | vrij om een figuur te herhalen en in een groove te blijven |
| Onrustig | houdt de partijen in beweging, vermijdt herhaling |
| Breed | zoekt minder voor de hand liggende klanken |

### Variaties {#variations}

De fonkelknop op een kaart rendert **dezelfde partituur en dezelfde seed** in de andere
interpretaties. Omdat alleen de interpretatie verandert, is wat je ertussen hoort de
interpretatie — geen nieuwe worp van de dobbelstenen. Elk is een eigen take, getiteld
*Night drive · Loose* en bewaard in de take waaruit hij kwam (zie **Takes in een take**,
onder De bibliotheek). Het venster heeft een eigen lengtegrens, die begint bij die van de editor en alleen geldt
voor deze takes. Heeft de take onder Geavanceerd → Sampling eigen waarden voor de muziekfase, dan houdt een vinkje ze op elke variatie, boven die van elke interpretatie; zonder vinkje klinkt elke variatie met alleen haar interpretatie.

### Meer proberen {#try-more}

De dobbelsteenknop op een kaart rendert **dezelfde partituur en tekst opnieuw als meerdere nieuwe takes**, om
naast elkaar te beluisteren. Variaties verandert alleen de interpretatie en houdt de seed; dit verandert de
worp:

- **Nieuwe seeds:** een nieuwe seed voor elke take, al het andere gelijk.
- **Planner-sterktes:** voor een take met een stijl-LoRA die een plannerhelft heeft, dezelfde seed met
  andere Planner-sterktes (die van hemzelf wordt overgeslagen). De planner verandert de uitvoering zelf, niet alleen
  de stem, dus dit werkt als een andere seed.

De nieuwe takes heten *Night drive · try 1* of *Night drive · planner 0.60* en worden bewaard in
de take waaruit ze kwamen, waarvan het paneel opengaat om ze te tonen zodra ze klaar zijn. Om ze tegen elkaar
te horen, klik op **Alles selecteren** terwijl het paneel open is en dan op **Vergelijken**. Het venster heeft een eigen
lengtegrens, die begint bij die van de take.

### De seed, en een take reproduceren {#seed-and-reproducing-a-take}

Elke take legt zijn seed vast en elke instelling die hem vorm gaf. De kaart noemt ze, op een kaart klikken
toont ze in het takepaneel, en hem in de editor openen laadt alles opnieuw. **Nog eens** opent de
editor met precies dat, seed inbegrepen, om een take te reproduceren die je beviel, en één instelling tegelijk te veranderen bij een die je bijna
beviel.

In de menu's van de editor toont de muis over een interpretatie bewegen wat die doet.

Vink **deze seed houden** aan om dezelfde seed tussen renders te houden; uitgevinkt trekt elke render een
nieuwe. Heb je het vinkje eenmaal gezet of weggehaald, dan blijft dat zo voor elke take die je opent of begint.

Een render gebruikt wat de editor toont: de stijl, de stijl-LoRA en zijn sterktes, de lengtegrens, de modus,
de interpretatie en de seed, ook als je de eigen partituur van een take opnieuw rendert.

### Zelfde melodie, nieuwe tekst {#same-tune-new-words}

De planner leest de hele tekst voordat hij een noot schrijft, dus dezelfde seed geeft alleen hetzelfde plan
met dezelfde tekst. Verander één regel en het volgende plan is een nieuwe melodie: een andere melodie, vaak een andere
toonsoort en een ander tempo, en de stem verandert mee.

Om een melodie te houden die je goed vindt:

1. Open de take en verander zijn tekst. **Deze melodie houden** verschijnt onder de tekst, aangevinkt, en de hoofdknop wordt **Zingen met nieuwe woorden**.
2. Verander eerst al het andere dat je wilt: de stijl, de LoRA en zijn sterktes, de lengtegrens, de interpretatie. Laat de seed aangevinkt om de stem zo dichtbij mogelijk te houden.
3. Druk op **Zingen met nieuwe woorden**. De partituur van de take wordt gezongen met de nieuwe woorden, als nieuwe take naast het origineel, dat blijft zoals het is.

Vink **Deze melodie houden** uit om in plaats daarvan een nieuw plan, en een nieuwe melodie, voor de woorden te schrijven.

Nieuwe woorden die het aantal lettergrepen van de oude regels aanhouden, passen het best op de melodie. Als ze niet passen, vinkt **Deze melodie houden** zichzelf uit met een regel die zegt waarom, en wordt een nieuw plan voor de woorden geschreven. Vink het opnieuw aan om de melodie toch te zingen. De woorden passen niet als er zijn:

- **Meer delen, of veel meer lettergrepen dan de melodie noten heeft:** lange regels op een melodie voor korte komen herhaald of weggelaten uit.
- **Veel minder lettergrepen:** korte regels op een melodie voor lange laten noten over, die de zanger met eigen woorden vult.

### Vocale harmonie {#vocal-harmony}

YuE2 zingt één lijn. **Vocale harmonie**, op de Partituurpagina van de editor bij een klaar nummer of cover, voegt
harmoniestemmen toe aan de delen die je kiest, gezongen door de eigen stem van de take:

1. Kies stemmen voor een deel: **Terts erboven**, **Terts eronder**, **Sext eronder**, **Kwint erboven**,
   **Octaaf eronder** of **Verdubbeling** (dezelfde lijn nog eens gezongen, als verdubbelde zang: de leadzang zelf, iets later en een beetje zwevend in tijd en toonhoogte zoals een bandkopie, zodat je hem als tweede stem hoort in plaats van dat hij met de lead versmelt). Tot drie per deel (of zoveel als **Harmoniestemmen per sectie** in Instellingen toestaat, van één tot zes); een terts erboven en
   een sext eronder in de refreinen is een goed begin.
2. Elke gekozen stem krijgt een **Niveau** ten opzichte van de hoofdstem en een **Panorama**, haar plek van links naar
   rechts. Ze gelden in elk deel waarin de stem zingt; dubbelklik op een schuif om hem terug te zetten. Laat je er een
   los terwijl een voorbeeld speelt, dan gaat het verder met de nieuwe mix.
3. **Leadzang**, boven de stemmen, is de eigen zang van de take in de nieuwe take. Zijn **Niveau** zet hem zachter
   (tot −6 dB) of harder (tot +3 dB), zijn harmonieën mee, voor een take waarvan de zang te ver vooraan staat; zijn
   **Panorama** zet hem uit het midden.
4. Een deel met **Verdubbeling** heeft een **Spreiding**: hoe ver de lead en de verdubbeling daar uit elkaar staan. Bij
   0 % staat de verdubbeling bij de lead; hoger gaat de lead naar links en de verdubbeling naar rechts, tot helemaal
   links en helemaal rechts bij 100 %, zoals op veel platen uit de jaren zestig. Ze spreiden vanaf waar het
   **Panorama** van de lead hem zet; de verdubbeling heeft dus geen eigen Panorama.
5. Bij een take met audio speelt **Beluisteren** een sectie met zijn harmonie zoals de nieuwe take die krijgt (de
   eerste keer wacht tot de zang is gescheiden), of zonder harmonie als er geen stemmen gekozen zijn zodat je met het
   origineel kunt vergelijken (stemmen aan- of uitzetten tijdens het beluisteren schakelt live op dezelfde positie).
   **Take maken met nieuwe harmonieën** maakt de nieuwe take, een eigen take in dezelfde ruimte, en deze blijft zoals
   hij is. **Deze partituur renderen**, **Zingen met nieuwe woorden** en **Een nieuw plan schrijven** nemen de gekozen
   sectieharmonieën ook mee naar de nieuwe take (woordselecties worden gereset voor de nieuwe timing; gebruik **Alles
   wissen** om ze uit te laten). Net als bij **Deze partituur renderen** sluit de editor en is de nieuwe take in de
   bibliotheek gekozen terwijl hij wordt gemaakt; bewerk hem om zijn harmonieën weer te veranderen. Een sectie met
   harmonie is gemarkeerd; zijn **Wissen** haalt de harmonie eraf, en **Alles wissen** haalt hem van elke sectie.

**De woorden kiezen.** Bij een take met audio kan een stem maar een deel van de woorden van een deel zingen:

1. Druk op de knop **Woorden** van een sectie (vóór het kiezen van stemmen om vooraf te bepalen welke woorden
   toegepaste harmonieën gaan zingen, of na het kiezen van stemmen om elke stem apart aan te passen). De eerste keer
   wordt naar de take geluisterd (nadat de zang is gescheiden) om te vinden waar elk woord wordt gezongen, en het vak
   laat dat zien zolang het wacht.
2. De woorden van het deel verschijnen in hun regels, met een rij voor elk van zijn stemmen in de kleur van die stem.
   Een opgelicht woord zingt de stem.
3. Druk op een woord om het voor die stem aan of uit te zetten, of sleep langs een rij om hetzelfde te doen met elk
   woord dat je passeert. **Alle** en **Geen** zetten de hele rij.
4. **Beluisteren** speelt het deel met de gekozen woorden, en **Take maken met nieuwe harmonieën** maakt de take
   ermee.

Tot je een rij verandert, zingt zijn stem het hele deel, en een rij zonder opgelicht woord laat de stem daar zwijgen.
Zo kan de ene stem een heel refrein dragen terwijl een andere alleen op de regeleinden meedoet. De woorden volgen de
zang en niet de partituur, en staan altijd zoals je songtekst ze schrijft; verander je de tekst, dan worden ze opnieuw
gekoppeld. Een deel waarin niets wordt gezongen toont *Hier wordt niet gezongen* in plaats van de stemmen, en een deel
zonder woorden heeft geen knop **Woorden**.

**Een take die nog gerenderd moet worden** krijgt zijn harmonie bij het renderen, in dezelfde take: een nieuw nummer
of een nieuwe cover, of een take met een geschreven plan. Kies de stemmen voordat je op de hoofdknop drukt. Met een
partituur in de editor (die van een cover, of een geschreven plan) kies je per sectie van de partituur; met een plan
dat nog geschreven moet worden, per sectie van de tekst, uit de koppen ervan ([verse], [chorus] enzovoort), en een
harmonie op *Chorus 2* komt op het tweede refrein dat het plan schrijft. Heeft het plan die sectie niet, of kon de
harmonie niet worden toegevoegd, dan zegt de kaart van de take dat. Zonder partituur ligt de harmonie op het hele
nummer.

**Noten geschreven in de pianorol.** Een sectie waarvan de [Harmony-baan](#the-piano-roll) noten heeft, toont *Noten geschreven in de pianorol* in plaats van de stemmen: daar worden de geschreven noten in hun plaats gezongen, op het niveau en de panning van **Geschreven noten**. Bij een take met audio schrijf je ze in de pianorol, beluister je een sectie met **Auditie**, en **Take maken met nieuwe harmonieën** maakt de nieuwe take, die ze in haar partituur houdt; heeft de partituur ook andere wijzigingen, dan worden ze gezongen zodra die gerenderd is. Een take die nog gerenderd moet worden, zingt ze bij het renderen, zonder stemmen te kiezen.

**Wie hem zingt.** Bij een take met een opgenomen stem laat **Zing de harmonie met YuE2's eigen stem** YuE2 de harmonie
zingen, uit zijn render van vóór de opgenomen stem, voor een andere zanger achter de leadzang. Verder is er aan de stem
van de harmonie niets te kiezen: die volgt uit de toonhoogte.

De harmonie begint bij de zang van de take: bij een take gezongen door een opgenomen stem de zang van die stem, zoals
die in de mix zit; bij elke andere de zang gescheiden van het nummer. Een kopie wordt noot voor noot naar de harmonie
gestemd, met de intervallen in de toonsoort van het nummer. Alleen de gezongen frasen van de gekozen delen krijgen een
harmonie, iets los van de hoofdstem zodat het klinkt als een tweede zanger met dezelfde stem. Een harmonie volgt het
ritme en de woorden van de hoofdstem: ze kan geen andere lijn zingen. Bij een take die ruim voor het einde van zijn
partituur stopte, kunnen de latere delen uit de pas lopen met de audio. Een harmonietake opent met de keuzes waarmee
hij is gemaakt, en een nieuwe harmonie daarvan begint weer bij de take zonder harmonie. Waar de gezongen lijn niet te
volgen is (een gestapelde partij, of een ruwe take), wordt de harmonie daar weggelaten in plaats van naar een
verkeerde noot gestemd, en de kaart van de take zegt waar. Met een opgenomen stem is een harmonie maar zo zuiver als
de zang van die stem: een stem getraind op heldere opnamen geeft een zuivere harmonie, en elke ruwheid erin komt in de
harmonie terecht, waar een lager niveau het meeste verbergt.

**Harmoniestems.** Bij een take met een hier gemaakte harmonie heeft het venster **Stems eruit halen** **harmonieën**,
aangevinkt: elke harmoniestem wordt een eigen stem (*harmony-third-above* enzovoort, en *harmony-lane-1* voor een lijn
van de Harmony-baan), zo lang als het nummer en stil waar hij niet zingt, met zijn niveau en panning, droog: zonder
galm, voor je eigen effecten. De zangstem is dan alleen de leadzang, gescheiden uit de take vóór zijn harmonie, zodat
de stems samen de take vormen, klaar voor een DAW: in de zip en in de DAW-download.

### Productieafwerking {#production-polish}

**Productieafwerking** past de Realaudio-decoder-LoRA van Mothersuperior toe. YuE2 zoals het is klinkt vaak dof
in het middengebied; dit scheidt instrumenten en stemmen schoner. Standaard aan.

### Lengte {#length}

De lengtegrens is een hard plafond, geen doel. YuE2 beslist wanneer een nummer eindigt, en meestal eindigt het
vanzelf; de grens stopt het nummer dat dat niet doet. Hij begint op 360 seconden, of wat **Maximale lengte voor een nieuwe take**
in Instellingen zegt. Daarna maakt hij plaats voor de muziek, zodat een lang nummer niet wordt afgekapt:

- Een **nummer of instrumentaal vanuit een prompt** krijgt een hogere grens als zijn plan wordt geschreven, als het plan
  langer is: tot de lengte van het plan met zo'n tien seconden speling. Hij wordt nooit verlaagd.
- Met een **opname** gekozen, voor een cover of een instrumentaal, volgt de grens de partituur van de opname,
  op dezelfde manier naar boven afgerond.
- Een **partituur die je zelf schrijft, plakt of bewerkt** wordt bij het renderen op dezelfde manier gemeten, en de grens gaat omhoog zodat hij past.

Een grens die je zelf intypt, blijft zoals je hem instelde, en de pagina Partituur zegt dan wanneer een plan langer is.

Als een nummer niet eindigt zoals het zou moeten:

- **Een plan dat veel langer is dan zijn grens** (meer dan een derde erboven, en langer dan acht minuten) wordt helemaal niet als nummer genomen en opnieuw geschreven.
- **Een render die voorbij zijn partituur doorspeelt** tot de grens, wordt over zijn laatste seconden uitgefaded in plaats van afgekapt, en zijn kaart zegt dat hij tot de grens liep.
- **Een render die eindigt voordat het laatste deel van zijn partituur begint** (nog zeldzamer) wordt nog een keer gerenderd met een nieuwe seed voordat hij klaar heet. Stopt ook die te vroeg, dan zegt de kaart dat hij voor het laatste deel stopte: druk opnieuw op **Renderen** voor een nieuwe poging.

---

## Een cover van een opname maken {#covering-a-recording}

1. Sleep een audiobestand erin, tot 2 GB. Het wordt één keer opgeslagen en gehasht, dus hetzelfde bestand wordt nooit
   twee keer opgeslagen. Een videobestand (MP4, MOV, MKV, WebM en dergelijke) kan ook: alleen het geluid wordt bewaard, als FLAC.
2. Klik op **Transcriberen**. SheetSage2 schrijft de melodie en de akkoorden in het partituurvak. Dit wordt
   per opname gecachet, dus een volgende cover van hetzelfde nummer slaat het over.
3. Verbeter wat het verkeerd hoorde.
4. Voeg een tekst toe, kies een stijl, klik op **Cover maken**.

Om een opname te coveren die je al hebt, open je de lijst met opnames en typ je een deel van de naam: de zoekfunctie vindt opnames en corpusnummers allebei, en Enter kiest de eerste.

**Tempo**, onder de opname, bepaalt hoe snel de cover speelt. Het begint met het tempo van de opname zelf, en een tempo dat je
typt geldt alleen voor de volgende cover: **Terug naar … BPM** zet dat van de opname terug. Duurt de partituur veel langer of korter dan de
opname, dan is het tempo waarschijnlijk verkeerd gelezen, en **… BPM gebruiken** verbetert het voorgoed.

Een cover volgt de melodie en de akkoorden van het origineel terwijl de stijl al het andere bepaalt, en dat
maakt het een cover en geen kopie.

### Een eigen melodie opnemen {#recording-a-tune-of-your-own}

> [!NOTE]
> Hoe goed een melodie wordt herkend hangt af van de opname, en een plan dat eromheen is gebouwd kan nog steeds missen of
> afdwalen: schrijf een nieuw plan, of neem de melodie opnieuw op.

In de modus **Cover** opent **Melodie opnemen** de recorder. Kies wat je opneemt bij **Ingang**:

- **Stem:** zing of neurie in een microfoon. **Autotune** kan de opname op een toonsoort en toonladder trekken; de
  knop van een opname wisselt tussen de gestemde versie en het origineel zodat je hoort wat het deed.
- **Instrument:** speel de melodie op een instrument, bijvoorbeeld een gitaar aangesloten op een audio-interface.
  Speel hem **noot voor noot**: de lijn die je speelt wordt de melodie die gezongen wordt, en aangeslagen
  akkoorden geven geen melodie om te zingen. Kies de interface bij **Apparaat**, en bij **Kanaal** de kant
  waarop je instrument is aangesloten (ingang 1 van een interface is meestal **Links**). Zet **Ingangsversterking** hoger
  voor een zacht instrument, en houd de meter uit CLIP. Autotune wordt niet aangeboden: een instrument is al
  gestemd. Yeufonic onthoudt deze keuzes in deze browser.

De metronoom, het aftellen en meeluisteren via de koptelefoon werken voor beide hetzelfde. **Als cover gebruiken** bewaart de
opname als opname, gemarkeerd **MIC** of **INST** in de lijst. Transcribeer hem zoals elke opname; een
opgenomen melodie wordt alleen als melodie getranscribeerd, omdat akkoorden die uit een losse melodie geraden zijn in
elk refrein van een nummer ermee zouden blijven hangen (een opname die eerder is getranscribeerd houdt zijn akkoorden tot hij
opnieuw wordt getranscribeerd). Tien tot dertig seconden melodie is ruim genoeg.
**Songtekst eruit halen** wordt niet aangeboden voor een instrumentopname, omdat er geen woorden te horen zijn: gebruik
**Songtekst schrijven**.

**Hoor je jezelf met vertraging?** De browser voegt een kleine vertraging toe tussen wat je zingt of speelt en wat
je in de koptelefoon hoort. Als je audio-interface direct monitoren (zonder latentie) heeft, gebruik dat
en zet de **Monitor** van de recorder uit, zodat je jezelf rechtstreeks via de interface hoort, en maar
één keer. Gebruik een bedrade koptelefoon: Bluetooth voegt zijn eigen vertraging toe.

#### Uitbreiden tot een volledig nummer {#expand-to-full-song}

Een opgenomen melodie is meestal maar een paar maten lang. **Uitwerken tot volledig nummer** laat YuE2 een heel nummer plannen
met jouw melodie erin: het plan staat in de toonsoort, maatsoort en het tempo van je melodie, elk refrein (of elk couplet,
als je dat kiest) bevat je melodie, en de rest van het nummer wordt eromheen geschreven. Daarna wordt het gerenderd
als cover van je opname.

- **Melodie nemen uit:** een korte opname wordt in haar geheel gebruikt. Uit een langere wordt het eigen refrein (of couplet) de
  melodie, als de partituur haar secties aangeeft. Je kunt een andere sectie kiezen, of de hele opname.
- **Gezongen door:** een man of een vrouw. Je melodie schuift per heel octaaf naar waar die stem zingt,
  omdat het octaaf waarin de melodie is geschreven bepaalt wie hem zingt. Als de stijl geen zanger noemt,
  wordt de stem eraan toegevoegd.
- **Akkoorden:** een melodie alleen komt vaak zonder akkoorden terug van de transcriber. Yeufonic geeft hem dan
  akkoorden uit zijn eigen noten, zodat de planner een harmonie heeft om te volgen. Akkoorden die je in
  de partituur van de opname schrijft blijven behouden.
- **Je melodie** is altijd de partituur van de opname, ook als de editor een take toont die ervan is
  gemaakt.
- **Structuur van het nummer:** gebruikt als het tekstvak leeg is. Met woorden in het vak zijn hun secties
  de structuur, en ze hebben een **[Chorus]** (of een **[Verse]**) nodig om je melodie in te zetten.
  Het venster zegt hoe lang het nummer ongeveer zou duren.
- **Woorden:** een geneurie kan zonder tekst worden gepland. Een melodie gespeeld op een instrument heeft een tekst nodig om
  gezongen te worden, dus schrijf die eerst: **Songtekst schrijven** zet hem voor je op.
  Staat in het tekstvak alleen de tekst van je melodie, dan kies je de structuur nog zelf, en **De rest schrijven** maakt een opzet
  voor de andere secties, om te lezen en te wijzigen.
- **Stijl en instellingen:** de stijl begint als die van de editor, en een stijl die je hier kiest geldt alleen voor dit nummer.
  Al het andere is zoals de Cover-pagina is ingesteld, zoals een Stijl-LoRA, een opgenomen stem of Geavanceerd+.

### MIDI-bestanden en covers {#midi-files-and-covers}

> [!NOTE]
> MIDI-bestanden zijn bedoeld om verschillende, vaak grillige takes van originele melodieën te maken.

Naast opgenomen audiobestanden kun je standaard MIDI-bestanden (`.mid`, `.midi`) rechtstreeks in de modus **Cover** slepen of uploaden.

Als je een MIDI-bestand uploadt:
- **Automatische partituurtranscriptie:** Yeufonic analyseert sporen en kanalen om de hoofdzangmelodie, de begeleiding en de akkoordprogressie te vinden, transcribeert ze naar ABC-notatie en laadt ze rechtstreeks in de pianorol. Synthleads of gesequencete zangmelodieën in lagere registers worden automatisch naar een natuurlijk zingbaar octaaf getransponeerd.
- **Ingebedde tekst:** tekst- of lyricsgebeurtenissen die in de MIDI-sequentie zijn ingebed worden eruit gehaald en op de lettergrepen van de melodie gezet.
- **Waar de maten vallen:** een MIDI-bestand heeft geen eigen maatstrepen, en sommige beginnen met het eerste woord op de tel *voor* de eerste tel. Yeufonic leest de drums en de bas om de echte maatstreep te vinden en zet, als het bestand met zo'n opmaat begint, de eerste woorden in een eigen korte maat zodat de akkoorden en maatmarkeringen vallen waar die van het nummer vallen. Een bestand zonder duidelijk patroon van drums en bas blijft zoals het is.
- **Geplakte tekst:** woorden die je plakt worden in één keer over de hele melodie verdeeld, één lettergreep per noot, en overgebleven noten blijven op de vorige lettergreep. Regels eindigen waar de melodie rust en beginnen waar een frase begint, dus een sectie die langer of korter is dan de koppen van de tekst verschuift de rest niet meer. Als de woorden langer zijn dan de melodie kan dragen, vallen de laatste regels weg.
- **Volledig beluisteren met SoundFonts:** de speler synthetiseert het MIDI-arrangement naar hifi-audio met **FluidSynth** en General MIDI-SoundFonts (`.sf2`). De uitvoer wordt op piek genormaliseerd zodat zachte meersporige MIDI-opnames aanwezig en helder klinken zonder vervorming.
- **SoundFonts kiezen:** in **Instellingen** kun je je favoriete actieve `.sf2`-SoundFontbank kiezen (zoals *Arachno SoundFont 1.0* of *JNS-GM 2.0*). Extra `.sf2`-bestanden in `data/models/soundfonts/sf2/` worden automatisch gevonden.
- **Bijwerken in de pianorol:** open de **Pianoroll** om noten na te kijken of aan te passen, te kiezen welk spoor de hoofdzangmelodie is, gaten in de begeleiding te harmoniseren met **Gaten vullen**, of een net geplakte tekst uit te lijnen met **Tekst koppelen**.

### Een cover maken van een nummer uit een corpus {#covering-a-song-from-a-corpus}

De analyse van een corpus heeft al gedaan wat een cover nodig heeft: de partituur, de woorden die in het nummer gehoord zijn, en
de afgescheiden stem. Dus onder je opnames biedt de lijst **Uit je corpora**, ingeklapt per
corpus, met de toonsoort en het tempo van elk nummer, en een filter voor een groot corpus. Kies een nummer en het wordt meteen een
van je opnames, met zijn partituur en tekst, en er wordt niets opnieuw uitgevoerd. De woorden worden
onder de secties van de partituur gezet, zoals **Songtekst eruit halen** ze zet, tenzij je ze in het corpus hebt nagekeken,
dan komen ze zoals je ze achterliet. Ze gaan in het tekstvak en vervangen woorden die van
een andere opname kwamen; woorden die je daar zelf typte of bewerkte worden alleen vervangen als je dat zegt. Het vak Stijl krijgt de
stijl waarmee het nummer in het corpus is aangeleerd, dezelfde als zijn chip onder een LoRA die erop getraind is.

Het bestand wordt gelinkt in plaats van gekopieerd als de schijf dat toelaat, dus het neemt geen extra ruimte in, en het blijft
als het corpus wordt verwijderd. Sommige nummers zijn gemarkeerd *score: melody only* of *score: first 4 min*: hun
volledige transcriptie mislukte tijdens de analyse, wat voor training genoeg is. Klik op **Transcriberen** voor de
volledige partituur met akkoorden.

**Met een LoRA.** Hier zijn de nummers van een corpus het nuttigst: een nummer en een LoRA uit hetzelfde
werk, of uit verschillend werk.
1. Open in de modus **Cover** de lijst met opnames en kies het nummer onder **Uit je corpora**. Zijn
   partituur legt de melodie en de akkoorden vast, en zijn tekst staat in het vak.
2. Kies een **Stijl-LoRA**. De LoRA van het corpus zelf laat zijn zanger het eigen nummer coveren, zo dicht mogelijk bij het
   origineel. De LoRA van een ander corpus covert het in die andere stijl en stem.
3. Stel de sterktes in zoals voor elke cover: de opname legt de melodie al vast, dus houd **Klank**
   rond **0.50**, en zet hem hoger voor meer van de stem en klank van de LoRA.
4. Het vak Stijl bevat al de eigen stijl van het nummer, en een LoRA kiezen zet zijn triggerwoord
   ervoor. Dat houdt het genre en de sfeer van het nummer; een andere chip, of de tags van het filter, sturen het
   ergens anders heen. Tempo en toonsoort komen uit de partituur, wat de stijl ook zegt.
5. Klik op **Cover maken**. **Variaties** rendert hem daarna in de andere interpretaties, en
   **Opnieuw zingen** geeft een andere stem op dezelfde partituur, zoals bij elke take.

### Een eigen take coveren {#covering-one-of-your-own-takes}

Ook een take kun je coveren: in het venster **Opslaan** maakt **Gebruiken als opname** er een opname van, zoals hij klinkt, met partituur en tekst, en er hoeft niets opnieuw te draaien. Hij staat onder **Uit takes** in de opnamekiezer, voor een cover of een instrumental, meteen klaar. Zing hem in een andere stijl, met een LoRA, een opgenomen stem of nieuwe tekst op dezelfde melodie. Take en opname delen één bestand, dus geen extra ruimte, en het ene verwijderen laat het andere staan. Een take zonder partituur heeft er geen om mee te brengen: druk eerst op **Transcriberen**.

Het omgekeerde werkt ook: klik op **Toevoegen aan bibliotheek** in de balk Bronopname om elke geüploade opname als een **Origineel**-take aan de bibliotheek toe te voegen (te filteren met de soortchip **Origineel**), of klik op **Origineel masteren** in het takepaneel van een Cover-take of in de kopbalk van het Masteringrack om de originele opname van die cover direct in het Masteringrack te openen. FLAC-opnamen worden zonder extra schijfruimte via een hardlink gekoppeld (andere formaten worden verliesvrij naar FLAC geconverteerd), het verwijderen van de Origineel-take laat de bronopname intact en de **Zang**-bus van het Masteringrack hergebruikt automatisch eventuele stems die al op de bronopname zijn gescheiden. Origineel-takes nemen getranscribeerde partituren en songteksten mee, zodat ze werken in het Masteringrack, Verfijnen, Stems, Jam, Afspeellijsten, de Artworkstudio en Opslaan-exports.

### Karaokebegeleiding (experimenteel) {#karaoke-backing-tracks-experimental}

Je kunt op twee manieren een karaokebegeleiding maken:

- **In de modus Cover:** schakel de knop **Karaokebegeleiding** in om zonder hoofdzang te renderen met de instrumentale adapter, terwijl de volledige tekst en zangnoten behouden blijven in de pianorol en visualizer. Kies met **Karaoke-melodiegids** hoe sterk de oorspronkelijke zanglijn de begeleiding stuurt:
  - **Bas & refrein-lift:** door de bas verankerde begeleiding met extra energie in het refrein en zonder herhalende hoofdmelodie-aanslagen.
  - **Stabiele bas:** stabiele basbegeleiding zonder hoofdmelodie-aanslagen.
  - **Alleen akkoorden:** akkoordgedreven begeleiding zonder zangmelodiegids.
  - **Stabiel:** gelijkmatige, ontspannen begeleiding door het hele nummer.
  - **Natuurlijk (melodie):** verplaatst de volledige zangmelodie naar een instrument (bestaande instrumentale riffs blijven onaangeroerd).
- **Uit geëxtraheerde stems:** scheid een voltooid nummer of een voltooide cover (zie [Stems](#stems)) en klik daarna op **Maak karaoke-opname** in de voltooide stem-rij. Dit promoveert de `instruments`-stem tot een zelfstandige karaoketake en neemt de songtekst, ABC-partituur, hoesafbeelding, luidheidsnormalisatie, beat-map, gecachete tekstsynchronisatie en sample-nauwkeurig uitgelijnde gidszang van de oorspronkelijke take over.
- **Filteren:** karaoketakes staan onder de filterknop **Karaoke** in de bibliotheek (apart van gewone **Nummer**- en **Cover**-takes), in de huidige ruimte en over alle ruimtes.
- **Golfvorm-tekstsynchronisatie (`Sync to audio`):** klik op **Synchroniseren met audio** in de werkbalk van de Karaoke-visualizer, op de balk **Songtekst** van de pagina **Bewerken** of vanuit het venster **Opslaan als Karaokevideo** om je tekst via forced alignment rechtstreeks op de zanggolfvorm uit te lijnen (met Meta's meertalige **MMS-FA**-model en **uroman**, met ondersteuning voor meer dan 1.130 talen op GPU of CPU). Voor generatieve karaokecovers waarvan het intro of de bridge in lengte verschilt van de bronopname houdt harmonische chroma-uitlijning per maat zowel de gesynchroniseerde tekst als de **Gidszang** strak op de muziek vergrendeld. Terwijl het synchroniseren loopt, toont de voortgangspil in de kopbalk **Songtekst synchroniseren** met live voortgang en een knop **Stop**; als het model van 1,2 GB tijdens de installatie is overgeslagen, vraagt Yeufonic eerst om bevestiging voordat het wordt gedownload.
- **Meezingweergave en gidszang:** open de schermvullende visualizer (`V`) en kies de scène **Karaoke** om gesynchroniseerde tekst bij de begeleiding te bekijken. Wanneer er een oorspronkelijke zanglijn beschikbaar is (uit een gepromoveerde stem-set of de bronopname van een cover, inclusief covers die via **Gebruiken als opname** zijn gemaakt), verschijnt er rechtsboven een schakelaar **Gidszang** om die zachtjes als houvast mee te laten spelen; beweeg de muisaanwijzer over de knop om een verticale mengpaneel-fader te openen (standaard 33%, dubbelklik om te resetten).
- **Opslaan als Karaokevideo (MP4):** open op elke karaoketake **Opslaan** en kies **Karaokevideo** om een MP4 te exporteren met ingebrande gesynchroniseerde tekst (met op de golfvorm uitgelijnde timing zodra gesynchroniseerd, en een directe knop **Synchroniseren met audio** als dat nog niet is gebeurd), optionele titel en afteltimer aan het einde, resolutie van 1080p of 720p en een achtergrond naar keuze (**Achtergrondanimatie**, **Hoesafbeelding van opname**, een willekeurige **Visualisator**-scène of **Geen** voor effen zwart). Wanneer het Masteringrack van de take actief is, gebruikt de geëxporteerde video het gemasterde geluid.

### De tekst eruit halen {#extracting-the-lyrics}

**Songtekst eruit halen**, naast *Transcriberen*, schrijft op wat de opname zingt: het scheidt de zang, luistert ernaar en zet de regels onder de delen van de partituur. Het gebeurt op verzoek in plaats van bij elke transcriptie, omdat het een paar minuten duurt waar het transcriberen van een partituur seconden kost.

- **Waar het draait.** De zang wordt gescheiden, en de woorden gehoord, op de GPU als de engine Demucs en Whisper heeft, en anders op de CPU (Instellingen, **De GPU gebruiken voor stems en teksten**). De balk zegt in welke van de twee fases het is. Whisper op de GPU en op de CPU schrijft niet altijd dezelfde woorden voor dezelfde zang, omdat geen van beide exact is: moeilijke zang, zoals achtergrondzangers over een leadstem, kan een vijfde van de woorden verschillen.
- **Opnieuw doen.** De gescheiden zang wordt bewaard, dus dezelfde opname opnieuw eruit halen gaat meteen naar het luisteren, wat het grootste deel van het wachten scheelt.
- **De woorden blijven bij de opname.** Druk opnieuw op **Songtekst eruit halen** en ze gaan meteen terug in het vak, en je wordt gevraagd of ze opnieuw eruit gehaald moeten worden, wat de moeite waard is na het veranderen van de methode in Instellingen. Een andere opname kiezen neemt diens woorden op dezelfde manier over, en een opname zonder woorden wist die van de vorige. Woorden die je typte of bewerkte, blijven staan, tenzij je instemt met vervangen.
- **Een opname die van een take is gemaakt** heeft haar exacte tekst al, dus **Songtekst eruit halen** zet die in het vak. Daarna
  wordt gevraagd of er toch naar de opname geluisterd moet worden, wat dingen verkeerd kan verstaan: druk op **De exacte tekst houden** om bij de
  exacte tekst te blijven.
- **Online studiosteksten (LRCLIB) en stijlvoorstel.** Wanneer **Studiosteksten opzoeken (LRCLIB)** in Instellingen is ingeschakeld, zoekt Yeufonic in de online LRCLIB-database op artiest, titel en duur, controleert de woorden met Whisper en voegt gezongen refreinen toe die LRCLIB heeft overgeslagen als zowel Whisper als de zangpartituur ze bevestigen. Geef het opnamebestand voor de beste zoekresultaten de naam `Artiest - Titel van het nummer` (bijvoorbeeld `The Harbour Band - Glass Orchard.flac`) of vul de artiest- en titeltags in. Wanneer een nummer op LRCLIB wordt gevonden en een stijlschrijver beschikbaar is (lokale Gemma of externe LLM), vraagt Yeufonic of je automatisch **Stijl schrijven** wilt gebruiken met de gevonden artiest en titel om het stijlvak in te vullen.

Verwacht een goed concept in plaats van een transcriptie. Gemeten tegen de echte woorden van twee nummers zat Whisper bij het ene op **1,5% van de woorden fout** en bij het andere op **25%**, waar lead- en achtergrondzang elkaar in het laatste refrein overlappen. Het luistert naar de hele zang: vroeger sloeg het over wat zijn stemdetector voor stilte hield, en dat was bij gezongen zang het grootste deel van het nummer. Lees het concept en verbeter wat het verkeerd hoorde, vooral waar stemmen elkaar overlappen.

**Een externe LLM laten luisteren.** Als een [externe LLM](#external-llm) je aanbieder is, hebben de Instellingen een keuze onder *Songtekst uit een opname*. Zet die op **Externe LLM** en de gescheiden zang wordt naar het model gestuurd om de woorden te horen, terwijl Whisper nog steeds bepaalt wanneer elke regel gezongen wordt.

- Er is een model nodig dat audio accepteert, zoals Gemini. Op dezelfde twee nummers haalde Gemini **1,5% en 23%**, dus de twee liggen dicht bij elkaar; probeer beide op een nummer waar Whisper moeite mee heeft.
- Als het antwoord van het model op een songtekst lijkt, worden zijn woorden gebruikt, ook waar ze flink van die van Whisper afwijken: zang die diep in een mix zit, is waar Whisper het meest worstelt, en het model niet.
- Als het model de audio weigert, zich inhoudt (regels inkort, of je naar een songtekstsite verwijst, zoals een model kan doen bij een nummer dat het herkent) of bijna niets terugstuurt, krijg je in plaats daarvan de versie van Whisper.
- De melding aan het eind zegt wie de woorden hoorde.
- De zang verlaat hiervoor je machine; Whisper houdt hem hier.

**Bij een corpusnummer worden beide versies bewaard.** Als ze allebei bestaan, toont het controlepaneel van het nummer **Woorden van** met elke versie en het aantal woorden, standaard die van het externe model in gebruik. Kies de andere en de woorden ervan gaan in het vak. De eerste keer dat een versie gekozen wordt, worden de woorden opgesteld, wat de delen met het externe model markeert; daarna houdt elke versie haar eigen woorden, bewerkingen en vinkje **gecontroleerd**, dus wisselen gaat meteen en roept het model niet aan. In de eigen regels van Whisper wordt elk woord dat het meer dan acht keer achter elkaar herhaalde, zoals een aangehouden „la” dat het honderden keren schreef, ingekort tot acht.

**Gesproken regels staan tussen haakjes.** Whisper schrijft spraak net zo makkelijk op als zang, dus een gesproken intro of gepraat in een videoclip kan in de tekst van een cover belanden. Een gehoorde regel zonder gezongen noot in de buurt in de getranscribeerde partituur wordt tussen haakjes gezet, en woorden tussen haakjes worden niet aan noten gekoppeld. Controleer ze: verwijder een gesproken regel, of haal de haakjes weg bij een regel die gezongen werd.

### De stijl eruit halen {#extracting-the-style}

**Stijl eruit halen**, naast **Songtekst eruit halen**, luistert naar de opname en zet haar stijl in het stijlvak: het soort muziek, wie er zingt, de instrumenten, de sfeer en het tempo. Het werkt voor een cover en voor een instrumentaal stuk uit een opname.

- Het luisteren gebeurt op je eigen pc. De eerste keer wordt een klein model opgehaald (25 MB).
- Wat niet zeker is, wordt weggelaten, en het kan zich vergissen. Lees het dus en verander wat je wilt. **Stijl schrijven** kan er een vollere beschrijving van maken.
- Er wordt eerst gevraagd voordat een stijl die je zelf typte wordt vervangen.
- Wil je de stijl voor een nieuw nummer gebruiken, druk dan op **Nummer** boven in de editor: hij blijft in het vak staan.

---

## Instrumentaal {#instrumentals}

De derde modus schrijft een stuk zonder stem. In plaats van een tekst neemt hij een **structuur**:

| Structuur | Wat YuE2 krijgt | Wie beslist |
|---|---|---|
| YuE2 laten beslissen | `[instrumental]` | YuE2 kiest de secties en hun lengte |
| Delen | `[intro] [verse] [chorus] …` | jij kiest de secties, YuE2 hun lengte |
| Getimede delen | `[intro 0:00-0:15] …` | jij kiest beide |

Voeg secties toe met de chips **+**, herschik ze met de pijltjes, en geef elke sectie een lengte in de getimede modus.
**Naar YuE2 gestuurd:** toont precies wat het model krijgt. Het plan schrijft de secties die je opgeeft, in die volgorde en geen andere; hoe lang elke sectie wordt, bepaalt YuE2, dus de tijden zijn een richtlijn, en een heel lange structuur kan eerder eindigen, waar de planner het meeste bereikt wat hij in één plan kan schrijven. De lengtegrens is de vaste limiet.

Zodra een instrumental een plan heeft, toont de structuur de secties van de partituur, om te verplaatsen, te kopiëren of weg te halen. **Nieuwe structuur schrijven** onder de lijst geeft je de bewerkbare structuur terug, beginnend bij de secties van de take: pas hem aan, en **Partituurplan schrijven** schrijft een nieuw plan in een nieuwe take; de geopende blijft zoals hij was.

### Een instrumentaal uit een opname {#an-instrumental-from-a-recording}

**Vanuit een opname (optioneel)** bovenaan de editor neemt een van je opnames, zoals een cover. Zijn
transcriptie is de partituur, dus er is geen plan te schrijven, en de render speelt zijn melodie en
akkoorden met de instrumentale LoRA.

De delen komen ook uit de partituur: één per deel van de partituur, met de namen die de LoRA kent (een *tussenspel* wordt een brug). Een render koppelt elk deel van de structuur aan een van de partituur, daarom stapt de bouwer voor ze opzij.

**Het nummer herschikken.** Elke wijziging herschrijft de partituur (het venster Partituur toont het):

- Sleep een deel naar een nieuwe plek, of verplaats het met de pijlen.
- Voeg een **kopie** van een deel toe na zichzelf.
- Haal een deel weg met de **✕**.
- **Reset**, naast de kop Structuur, maakt het herschikken ongedaan: het verschijnt zodra een sectie is verplaatst, gekopieerd of verwijderd, en zet de secties terug zoals de editor ze opende. Een herschikking wordt niet over de opname opgeslagen; ze gaat in de cover of instrumental die ervan gemaakt wordt.
- Bij een cover gaat de tekst van een sectie mee als die verplaatst, gekopieerd of verwijderd wordt. Een sectie zonder gezongen noten, zoals een intro, heeft geen tekst.

**Meevolgen.** Terwijl de take in de editor speelt, licht het deel op waar hij is, en dubbelklikken op een deel springt erheen. De tijden komen uit de maten en het tempo van de partituur, die de render nauw volgt in het eerste deel van een take en bij een take die volledig rendert. Een render die ruim voor zijn partituur eindigt, heeft minder muziek gespeeld dan de partituur bevat, dus de lijst kan uit de pas raken met de audio naarmate het nummer vordert; een regel onder de lijst zegt dat, en hoeveel.

**De woorden en de lengte.** Een cover toont dezelfde lijst onder zijn woorden, en zijn woorden worden op volgorde aan de delen gekoppeld, dus pas ze aan: de lijst zegt wat ze nodig hebben nadat je delen toevoegt, weghaalt of herschikt. De lijst toont ook het totaal tegenover de lengtegrens, en biedt aan de grens te verhogen als een langer nummer afgekapt zou worden. Druk op **Instrumentaal maken** om te renderen.

Een instrumentaal geschreven vanuit een structuur heeft ook een partituur, en na het plannen worden zijn secties op dezelfde manier getoond. De
structuurbouwer is de opdracht voor een plan dat nog niet geschreven is, dus hij wijkt voor de lijst. Herschik de secties en klik op
**Deze partituur renderen**: de sectietags van de render volgen de bewerkte partituur. Een take die al audio heeft wordt gerenderd als een
nieuwe take ernaast, wat je ook verandert, dus het origineel houdt het zijne. **Een nieuw plan schrijven** (onder de partituur) vraagt nog steeds
om een andere melodie uit de structuur waarmee de take werd geschreven.

**Een gezongen nummer werkt ook.** Zijn partituur heeft de gezongen melodie in de zangpartij, die
gezongen zou uitkomen, dus de melodie wordt aan een instrument gegeven: waar geen instrument speelt, gaan de gezongen noten
naar een instrument, en houdt de zangpartij alleen zijn akkoorden. De editor zegt dat onder de opname. Voor een nummer
is dit vaak de betere keuze: zonder de stem verliest de transcriber vaak het
verschil tussen couplet en refrein, en hoort het hele nummer als één akkoordlus. De LoRA
arrangeert het als instrumentaal, dus verwacht eigen partijen, zoals extra gitaar.

Kies **Geen opname: schrijf een partituurplan** in de lijst om weer een plan te schrijven.

### Als een instrumentaal zingt {#when-an-instrumental-sings}

Af en toe smokkelt het model een stem in een instrumentaal. Het is een fout van het model, geen instelling
die je verkeerd zette. Als het plan vóór het renderen noten in de zangstem zet, biedt een dialoog een nieuw
plan, een nieuwe seed, of toch renderen. Een klare take wordt niet gecontroleerd: luister ernaar.

### Een instrumentaal uit de partituur van een nummer {#an-instrumental-from-a-song-s-score}

**Een instrumentaal maken**, onder de partituur van een nummer of een cover op de pagina Partituur van de editor (naast **Deze partituur renderen**
bij een nummer), maakt van dezelfde
partituur een instrumentaal, in een nieuwe take: het origineel blijft zoals het was. De gezongen melodie gaat
naar een instrument, alleen de sectietags van de partituur worden naar het model gestuurd in plaats van de tekst, de
instrumentale LoRA wordt gebruikt, en de stijl verliest de tags die een stem beschrijven (“soft male vocal”).
Zo krijg je “deze melodie, zonder stem”. De Vocal-partij van de partituur van een nummer met de hand leegmaken is niet
genoeg: de render van een nummer zingt nog steeds de woorden die hij krijgt.

---

## Jam {#jam}

Jam is om andere takes van een nummer dat je al hebt uit te proberen, zonder de muziek te stoppen: verander de
klank, de sfeer, het tempo of de zanger, maak een korte ronde, luister en maak de volgende.

![Jam: de seed en drie rondes in Roll History, de tweede de basis waarop de volgende verder bouwt](../guide-images/nl-NL/jam.webp)

**Openen.** Druk op **Jam** in het takepaneel, of op **J** als er een take gekozen is of speelt. Die take is de
**Seed**: hij staat bovenaan in de **Roll-geschiedenis** en begint te spelen. Open je Jam opnieuw op dezelfde take,
dan ga je verder waar je was. **Nieuwe Jam** gaat terug naar de klank van de Seed en verwijdert de rondes.

**De bediening.**

- **Klank & onderdelen** zijn de woorden die de klank beschrijven: genres, instrumenten, productie en ritme. Klik op
  een chip om hem toe te voegen of weg te halen, of typ er zelf een in het zoekveld. Sleep de vier balkjes van een
  onderdeel om te bepalen hoeveel het telt, van subtiel tot leidend. **Een stijl kiezen…** neemt de onderdelen over uit een stijl die je in de editor bewaarde of uit een ingebouwde. De keuze voor **Stijl-LoRA** is die
  van de editor, met de sterktes voor klank en partituur, en een LoRA die uit een corpus is getraind toont de
  nummers die hij leerde: klik er een aan voor de klank van dat nummer. Geen van beide verandert het tempo: een ronde houdt dat van de Seed. De instrumenten staan in groepen zoals Synths, Strijkers en Koper: klik op een groep om die te openen.
- **Sfeer** is het vlak van Donker tot Helder en van Kalm tot Energiek. Hoe verder de stip van het midden, hoe meer
  woorden voor sfeer, dynamiek en voordracht in de stijl komen, hoe meer er vermeden wordt en hoe strakker het model
  zich eraan houdt.
- **Tempo**, in slagen per minuut, van 40 tot 240. Een Jam begint op het tempo van de Seed.
- **Zang**: Instrumentaal, Vrouw, Man of een van je opgenomen stemmen, met tot drie klankwoorden plus een keuzelijst **Aangepast** voor het zangtimbre (48 timbres, standaard **Geen** en onthouden, vooraan in de samengestelde stijl geplaatst), en direct ernaast een knop **Songtekst**. De eigen stem van de Seed zingt in het octaaf van de Seed. Bij de andere stem schuift de gezongen melodie hele octaven op als ze buiten het bereik van die stem ligt (akkoorden, begeleiding en woorden blijven op hun plaats, en `[male]`/`[female]`-aanwijzingen in de songtekst blijven leidend). Klikken op **Songtekst** opent de volledige songteksteditor als pop-up (met sectietags, woordentelling en **Terug naar Seed**), zodat je woorden voor de volgende roll handmatig kunt bijwerken zonder Jam te verlaten of de Seed in je bibliotheek te wijzigen. Kleine regel- of woordwijzigingen binnen de bestaande cadans behouden de melodie bij **Roll**, terwijl grote herschrijvingen bij een vergrendelde **Roll** verminkte zang kunnen geven en mogelijk **Plan & Roll** vereisen (wat een ruimere melodievariant van de Seed schrijft; of begin in plaats daarvan een nieuwe take in de hoofdeditor). Elke ronde bewaart zijn eigen songtekst: klikken op of afspelen van een kaart in de Roll-geschiedenis herstelt de tekst van die ronde, en **Heel nummer** gebruikt de tekst van de ronde die je promoveert. Je kunt ook op **Songtekst** klikken bij een instrumentale Seed om tekst te typen, een stem te kiezen en een gezongen ronde te rollen. Wanneer een opgenomen stem is gekozen, opent **Steminstellingen** direct onder *Klank:* alle dertien steminstellingen (waaronder **Staartgate**, **Stemdrempel** en **Toonhoogtegrens**) voor de Jam, met **Standaardwaarden herstellen** op dezelfde kopregel.
- **Gevoel** (inklapbaar) verfijnt wat het vlak open laat. **Toonsoort** verplaatst melodie en akkoorden naar een andere toonsoort; **Beginnen bij** laat een korte ronde bij een sectie zoals het refrein beginnen in plaats van bij het begin; **Speelwijze** en **Stijlgreep** vervangen de keuze van het vlak voor hoe los er gespeeld wordt en hoe strak de stijl gevolgd wordt; **Afwerking** staat standaard op *Verfijnd (32 stappen)* (met *Schets (24 stappen)* als optie voor snellere schetsen); **Akkoorden** bepaalt hoe avontuurlijk de akkoorden van een nieuw plan zijn, voor Plan & Roll. **Zelfde seed** (standaard aan) maakt de volgende ronde met de seed van zijn basis, zodat hij alleen verschilt in wat je veranderde. **Standaardwaarden herstellen** zet de hele kaart terug. Je kunt ook de verticale scheidingslijnen tussen de drie panelen van Jam verslepen om ze breder of smaller te maken (dubbelklik om te resetten).

Onder de bediening toont **Verstuurde stijl** de stijl die een roll verstuurt, en wat hij vermijdt.

**Rollen.** **Roll** maakt de volgende ronde. Die houdt de melodie en akkoorden van de ronde waarop hij voortbouwt en
rendert ze met jouw instellingen: hetzelfde nummer met een andere klank. Een ronde is een kort fragment; hoe lang staat
bij **Lengte van een Jam-ronde** in de instellingen, onder Audio, takes & stems. De ronde die speelt herhaalt zich
terwijl de volgende wordt gemaakt, en de nieuwe faadt in zodra hij klaar is. Het getal op **Roll** zegt hoeveel je
hebt veranderd. Er wordt de melodie gespeeld die je in de Seed hoort: een wijziging in de partituur van de Seed die je niet hebt gerenderd, telt niet mee.

**Plan & Roll** schrijft eerst een nieuw plan vanuit de tekst van de Seed: nieuwe akkoorden, een nieuwe groove, een
nieuwe structuur. Gebruik het als er meer moet veranderen dan de klank, zoals een ander genre of een ander gevoel. Het
duurt langer dan **Roll** en kan het nummer flink veranderen. De volgende **Roll** houdt de melodie en akkoorden weer.

**Voortbouwen op een ronde.** Klik op een kaart in de Roll-geschiedenis, of speel hem af, om er de **Basis** van te maken; een nieuwe ronde wordt de basis zodra hij infaadt. De
instellingen ervan gaan terug in de bediening, en de volgende roll bouwt erop voort. De kaart toont **Basis**, en de
speler en de onderkant van het venster zeggen op welke ronde je voortbouwt. Elke nieuwe ronde noemt de ronde waar hij
uit komt en toont wat er veranderde. **Spatie** speelt de basis af of pauzeert hem. De ster op een ronde markeert hem als favoriet, zodat hij tussen veel rondes makkelijk te vinden is; het is een merkteken van de Jam zelf, niet de ster van de bibliotheek. **Sync** in de kop van de **Roll-geschiedenis** decodeert de Seed en alle voltooide passes in het geheugen, zodat klikken op **Afspelen** op een kaart — of **Vorige / Volgende** in de speler (**Shift+Links / Shift+Rechts**) — direct op exact hetzelfde afspeelpunt overschakelt, net als bij **Vergelijken**. Je kunt **Sync** ook combineren met de **A–B**-lus van de speler om één sectie (zoals een couplet of refrein) tussen passes te vergelijken.

**Eén bewaren.** Rondes blijven buiten je ruimtes. **Heel nummer** op een ronde rendert het hele nummer met de
instellingen van die ronde, als nieuwe take in de ruimte van waaruit de Jam werd geopend; eerst wordt het gevraagd, met de naam van de nieuwe take klaar om te wijzigen. De
schakelaar **snelle loop** / **Heel nummer** bovenaan laat **Roll** hele nummers renderen in plaats van rondes.
**Verwijderen** haalt een
ronde definitief weg. Rondes blijven tot je ze verwijdert, ook als de Jam dicht is: Instellingen → Opslag toont ze als
**Jam-rondes** en kan ze allemaal wissen.

**Van ronde naar heel nummer.** **Heel nummer** begint zoals de ronde en gaat vandaar verder, dus het begin is wat je hebt gehoord. Het geluid wordt nog steeds gevormd met het hele nummer in beeld, dus de mix kan iets verschuiven, en alles na de ronde is nieuw: een effect of instrument dat je daar beviel, loopt misschien niet door. Een ronde die **Beginnen bij** gebruikte is anders: het hele nummer daarvan begint bovenaan de partituur en wordt opnieuw gespeeld. Met langere rondes (zoals 60s of 90s) hoor je meer van het nummer voordat je kiest.

**Afspelen en standaardinstellingen.** Jam deelt de vaste speler onderaan het scherm — het openen of sluiten van Jam onderbreekt het afspelen nooit. **Zelfde seed** staat standaard aan. Klikken op de pulserende titellink linksonder brengt je altijd direct naar de spelende take of terug naar de Jam-pagina waar de spelende pass is gemaakt.

**Nieuwe seeds, Sync en nieuwe woorden.** De dobbelsteen naast **Roll** rolt één keer met een nieuwe seed en houdt alle instellingen: de ronde toont **Nieuwe seed**, en de tooltip van elke kaart noemt haar seed. **Sync** staat standaard aan zodra er twee sporen zijn om tussen te wisselen; zet je het uit, dan blijft het uit. **Songtekst schrijven** in het **Songtekst**-venster maakt een heel nieuwe tekst, zoals in de editor. **Roll** legt nieuwe woorden op de melodie die het houdt, en ze passen misschien niet: klinken ze verminkt, rol ze dan met **Plan & Roll**, dat er een melodie voor schrijft. Het venster zegt het erbij.

**Een ronde in de editor.** **Editor** op een ronde opent de editor erop, met alle instellingen zoals de ronde werd gemaakt, de partituur behouden en de lengtelimiet uit Instellingen, om te veranderen wat je wilt voordat je er een take van maakt. De hoofdknop is **Deze partituur renderen**, die melodie en akkoorden van de ronde houdt zoals **Heel nummer** doet; **Een nieuw plan schrijven** op de partituurpagina schrijft een ander nummer. Wat je daar maakt is een nieuwe take in de ruimte van de Jam; de ronde blijft zoals hij is in de Rolgeschiedenis, en het sluiten van de editor, met of zonder take, brengt je terug naar de Jam zoals je hem verliet. In de Jam van een cover hebben de rondes geen **Editor**: het zijn nummers op de melodie, geen covers.

**Toetsen:** **Spatie** speelt of pauzeert, **Links / Rechts** springt 5 seconden, **Shift+Links / Shift+Rechts** stapt door passes in de rolgeschiedenis, **Omhoog / Omlaag** regelt het volume, **M** opent of sluit het masteringrack, **F** schakelt volledig scherm in of uit, **V** opent of sluit de visualizer, **L** opent de logboeken, **?** toont de sneltoetsen en **Esc** sluit eerst een voorliggende overlay en daarna Jam. Als **Sync** aan staat, springt **0** direct naar de Seed en **1–9** naar Pass #1–#9. De knop **Lyrics** op de rij **Vocals** opent de songteksteditor voor de volgende pass (kleine aanpassingen binnen hetzelfde metrum behouden de melodie met **Roll**; volledige herschrijvingen kunnen onverstaanbare zang geven bij een vergrendelde **Roll** en vereisen vaak **Plan & Roll**, wat een vrijere melodievariant van de Seed oplevert). Met meer dan negen rondes springen **Shift+0** tot **Shift+9** naar Ronde #10 tot #19.

---

## Stemmen {#voices}

De chips **Zang** bepalen het geslacht en het karakter van de zanger door in de stijl te schrijven, voor het hele nummer.

Voor een duet, of de ene zanger voor de coupletten en een andere voor het refrein, zet je stemaanwijzingen in de tekst en vink je
**Stemmen volgen de aanwijzingen** aan: zie [De tekst](#the-words) onder “Een nummer schrijven vanuit een prompt”. Het werkt ook voor de tekst
van een cover.

## Corpora en een LoRA trainen {#corpora-and-training-a-lora}

Een **corpus** is een map met nummers, voorbereid als trainingsset voor een stijl-LoRA: meestal één
artiest, één genre of een paar vergelijkbare artiesten.
Open **Corpora** vanuit het menu. Het staat standaard aan; `TRAINING_ENABLED=0` voor de app, of een
engine gebouwd met `WITH_TRAINER=0`, haalt het weg.

**Zonder training.** Met de yue2.cpp-engine, of met training uitgeschakeld, toont **Corpora** in plaats daarvan de geïnstalleerde stijl-LoRA's: importeer een gedeelde, bekijk de geleerde stijlen van elke LoRA (**Gebruiken in een nieuw nummer**, **Opslaan als stijl**), download er een om te delen, of verwijder hem.

**LoRA's op de pagina.** Elke geïnstalleerde stijl-LoRA staat erop, in twee secties: die van jou (hier getraind, of binnengehaald met **LoRA importeren**) en die van anderen (geïnstalleerd met het Starter Pack, of met de hand in de LoRA-map gezet). Met training staan de jouwe naast de corpora, en een hier getrainde opent via zijn corpus. De pagina van een LoRA toont zijn geleerde stijlen, met **LoRA downloaden** en **LoRA verwijderen**.

**Wat trainen nodig heeft.** Het is het zwaarste wat de app doet:

- **Het model in volle kwaliteit (BF16)**, het aanbevolen model, heeft minstens ongeveer 12,5 GB GPU-geheugen nodig (bij een knip van 3½ minuut; een langere knip vraagt meer), het meeste terwijl het de nummers voorbereidt. Een kaart van 16 GB is dus het praktische minimum, met 32 GB systeemgeheugen: ComfyUI zet de volledige YuE2-gewichten en de datasetcaches in het hoofdgeheugen (op WSL2 zet je `memory=32GB` in `.wslconfig`).
- **Het zuinige model (INT8)** laat een kaart van 8 GB trainen.
- **Een kaart die niet kan trainen,** kan nog steeds elders getrainde LoRA's gebruiken (**Een LoRA installeren**).
- Het venster Trainen waarschuwt als er minder GPU- of systeemgeheugen vrij is, dus sluit eerst al het andere dat de GPU gebruikt.

**De stappen:**

1. **Nieuw corpus.** Geef het een naam en een **triggerwoord**, zeg of de stem mannelijk of vrouwelijk is (**geen** voor nummers zonder zang: zie hieronder), beschrijf de klank die alle nummers delen en open de map met de nummers. Bevestig dat je erop mag trainen en druk dan op **De map scannen**. De map wordt alleen gelezen.

   **Een corpus zonder zang.** Kies **geen** bij **Stem** als de nummers instrumentaal zijn, zoals dance en elektronische muziek:

   - De app scheidt geen zang en luistert niet naar woorden, dus niets verzint woorden over synths.
   - De tekst van elk nummer zijn de deeltags uit zijn partituur (of `[instrumental]` als die er geen heeft), het bijschrift laat het zangdeel weg, en er is geen tekstcontrole: het vak **Delen** kan bewerkt worden, en een bewerking blijft.
   - De klank van elk nummer wordt beschreven door het lokale model als dat is geïnstalleerd, omdat het externe alleen een titel zou hebben.
   - Een LoRA die zo is getraind, kan noten in de Vocal-partij van een plan schrijven, waardoor een render gaat zingen of neuriën; de waarschuwing „kan zingen” van een plan laat het zien.
   - De Stem van een al geanalyseerd corpus veranderen, past de teksten daarop aan.
2. **De nummers kiezen.** Vink de nummers uit die je wilt weglaten.
   - Als een nummer wordt voorbereid, bewaart de app een eigen kopie van de volledige opname in de interne corpusopslag, zodat een corpus heel blijft, ook als de bronmap later wordt geleegd of verplaatst.
   - Een opname van meer dan 25 minuten wordt weggelaten, omdat het waarschijnlijk een heel album of concert in één bestand is. Ligt er een `.cue`-bestand naast, dan knipt **Splitsen in tracks** hem in zijn nummers, die zijn plaats in het corpus innemen. De tracks gaan in de eigen map van de app; die van jou wordt niet veranderd.
   - Nummers die langer zijn dan de GPU-grens van de trainer, zoals tracks van 15 minuten, worden bij het exporteren veilig geknipt en uitgefaded op een muzikale deelgrens.
3. **Analyseren.** De zang van elk nummer wordt gescheiden, toonsoort, tempo en delen worden bepaald, en de tekst wordt opgesteld, getagd per deel.
   - Met een externe LLM ingesteld in Instellingen worden de delen gemarkeerd aan de hand van de gehoorde woorden: refreinen doordat hun woorden terugkomen, nieuwe delen aan de pauzes. Alleen de regels en hun tijden worden verstuurd, en de woorden en hun volgorde worden nooit veranderd. Zonder, of als het antwoord niet elke regel bevat, komen de tags uit de muziekanalyse.
   - **Opnieuw opstellen**, naast Opslaan in de controle van een nummer, markeert de delen opnieuw op dezelfde manier zonder het nummer opnieuw te beluisteren, voor een eerder opgesteld nummer, en vervangt wat er in het vak staat.
   - Een regel onder de knoppen zegt wat er loopt, en een lopende analyse staat in de taakkaart en wachtrij van het hoofdscherm. **Stop** beëindigt hem. Afgemaakte stappen blijven bewaard, dus **Analyseren** gaat verder waar het stopte.
   - **Opnieuw analyseren.** Zijn alle nummers geanalyseerd, dan toont de knop **Geanalyseerd ✓**. Klikken vraagt of je de stijlsuggesties van alle nummers opnieuw wilt analyseren met de nieuwste prompts en LLM-instellingen (handig na het hernoemen van een corpus of het wisselen van aanbieder). Shift-klikken op **Geanalyseerd ✓** biedt een volledige heranalyse vanaf nul (opnieuw stemscheiding, toonsoort, tempo, transcriptie en stijlen). Losse nummers kunnen ook opnieuw gestyled worden met **Opnieuw analyseren** in hun controle.
4. **Controleren.** Open een nummer om de tekst te controleren en **gecontroleerd** aan te vinken, en om de klank te beschrijven waar die van de rest afwijkt. Het stijlbijschrift laat zien wat de trainer zal lezen.
   - **De stijlsuggestie** is de stijl die de analyse in het nummer hoorde: genre, tijdperk, instrumenten en sfeer. Daaronder opent **Gebruiken in een nieuw nummer** + Nummer met die stijl in het stijlvak, en **Opslaan als stijl** bewaart hem in de stijllijst (onder Opgeslagen stijlen) met een naam die je geeft, voor elk nummer of elke cover. Een corpus van één nummer is zo een manier om de stijl te krijgen van een nummer dat je mooi vindt.
5. **Trainingsset exporteren.** Schrijft de audio, tekst en het bijschrift van elk nummer. Een regel onder de knoppen laat zien hoe ver het is.
   - De trainer neemt maar zoveel van een nummer, wat de app berekent uit het vrije geheugen van je videokaart (ongeveer 5½ minuut op een kaart van 16 GB; het logvenster zegt wat er gekozen is).
   - Een langer nummer wordt aan het eind van zijn laatste deel daarbinnen geknipt, uitgefaded, en houdt alleen de woorden die nog gezongen worden. Zijn rij zegt „eerste 3:12 getraind”.
   - Raakt het trainen door zijn geheugen heen, zet dan de omgevingsinstelling `TRAIN_MAX_MINUTES` op een lager getal, zoals 3.5: zie de README.
6. **Een LoRA trainen.** Dit duurt lang, en de GPU is niet beschikbaar voor de app tot het klaar is.
   - De voortgang staat onder de knoppen en op het hoofdscherm, waar je het kunt stoppen, en de badge van het corpus bovenaan de pagina pulseert tijdens het trainen.
   - Opnieuw trainen bewaart de LoRA van de laatste run onder een gedateerde naam, in **Eerdere runs**, of verwijdert hem, zoals je kiest.

### Een run die vroeg eindigt {#a-run-that-ends-early}

Een run kan eindigen voor zijn laatste stap: **Stop**, een crash, of de GPU die zonder geheugen raakt. De regel onder de knoppen zegt dan wanneer en waarom, en na welke stap. Het meeste werk is meestal nog aanwezig: onderweg slaat de trainer elke 50 stappen een checkpoint op, en houdt een kopie van de beste tot dan toe op basis van zijn planner-loss.

- **Afronden met wat er is opgeslagen** doet uit die bestanden wat een afgemaakte run doet: de beste kopie, of anders het laatste checkpoint, wordt de LoRA onder de naam van het corpus, met zijn triggerwoord, en de checkpoints klappen eronder in de lijst met stijl-LoRA's. Het duurt seconden en kost geen GPU-tijd.
- De laatste stappen van een run veranderen de LoRA het minst, dus een die zo is afgerond, ligt meestal dicht bij een volledige run; **Checkpoints** rendert een nummer één keer op elke stap als je op het gehoor wilt vergelijken.
- Om in plaats daarvan de hele run opnieuw te trainen, druk je op **Een LoRA trainen**.

### Alles uitvoeren {#run-all}

**Alles uitvoeren**, naast de drie, doet Analyseren, Exporteren en Trainen na elkaar, voor een corpus waar je liever niet op wacht: een groot corpus kost uren om te analyseren. Het vraagt eerst wat er met een eerdere LoRA moet gebeuren, en gaat dan door met de pagina gesloten.

- Het analyseert alleen wat dat nog nodig heeft. Een nummer waarvan de analyse mislukt, wordt uit de trainingsset gelaten en onder de knoppen genoemd, en teksten die niemand heeft gecontroleerd, worden gebruikt zoals opgesteld.
- Het wacht op alles wat de engine al gebruikt, voordat het traint.
- **Stop** beëindigt het waar het is, en houdt wat klaar is; gestopt tijdens het exporteren, maakt het eerst de trainingsset af.
- Een herstart van de app beëindigt het, en **Alles uitvoeren** nog eens gaat verder.

### Als het GPU-geheugen op is {#running-out-of-gpu-memory}

Een taak die zonder GPU-geheugen raakt zegt dat, met wat je kunt proberen: sluit andere programma's die de GPU gebruiken,
verlaag de lengtegrens, of laat voor het trainen de langste nummers weg. Als de engine crasht en
herstart, gaat de taak die liep verloren, en dat wordt ook gezegd.

### De getrainde LoRA {#the-trained-lora}

Als het trainen klaar is, verschijnt de LoRA in de lijst **Stijl-LoRA** met zijn triggerwoord.

- **Zijn nummers.** Kies je hem, dan staat er onder het stijlvak een chip voor elk nummer waarvan hij leerde, en een klik op een chip zet de stijl van dat nummer in het vak. Boven een dozijn nummers beperken een filtervak en een rij van de tags die in het corpus terugkomen (zijn genres, sferen en instrumenten) de keuze; klik twee tags aan om nummers met allebei te vinden. De lijst toont zijn eerste dozijn tot **Alles tonen**.
- **Startsterktes:** zie **Planner en Klank in balans** hieronder.
- **Hem delen:** druk op **LoRA downloaden** op de pagina van het corpus, of **Downloaden** onder de kiezer; zie **Een LoRA delen** hieronder.
- **Een LoRA van iemand anders:** druk op **LoRA importeren** naast **Nieuw corpus** en kies zijn zip.
- **Een LoRA die elders op de geëxporteerde set is getraind:** druk op **Een LoRA installeren** en kies het bestand. Hij wordt aan de lijst met stijl-LoRA's toegevoegd met het triggerwoord van dit corpus.

**Een corpus verwijderen** haalt de kopieën van zijn nummers weg die de app maakte, de afgescheiden stemmen, de teksten en
de partituren. De map die je opgaf, en elke LoRA die ervan is gemaakt, blijven onaangeroerd.

---

## Auteursrecht en toestemming {#copyright-and-consent}

Waarop je traint, en wat je met het resultaat doet, is jouw verantwoordelijkheid onder de wet van waar je
woont. De app vraagt je het te verklaren en controleert het niet: een corpus aanmaken vraagt je te bevestigen
dat je het recht hebt op die opnames te trainen.

Twee dingen om te weten:

- De gewichten van YuE2 vallen onder **CC BY-NC 4.0** — niet-commercieel gebruik, wat je er ook op traint.
- Privé op een corpus trainen en de LoRA of wat hij maakt publiceren zijn verschillende handelingen. Het tweede
  is wat meestal toestemming vraagt: van wie de rechten op de opnames heeft, en voor
  een herkenbare stem, van de zanger.

LoRA's die je niet zelf trainde hebben hun eigen licenties: lees ze op de pagina waar elke LoRA vandaan komt
(zie **Waar je stijl-LoRA's vindt** onder Stijl-LoRA's).

## Stijl-LoRA's {#style-loras}

Een LoRA is een klein bestand dat het model naar een klank laat overhellen. Zet er een in `models/loras/` en klik op
**Opnieuw inlezen** onder de kiezer, of gebruik **Installeren**, en hij verschijnt in de lijst **Stijl-LoRA**.

Een stijl-LoRA kan twee helften hebben, en de kiezer laat zien welke een bestand heeft:

- **Planner** vormt wat er gespeeld wordt — het partituurplan (vorm, harmonie, frasering), en daarna de muziek
  die de render uit die partituur schrijft. Het werkt in beide stappen.
- **Klank** vormt de audio — klankkleur en productie.

Een sterkte die het bestand niet kan gebruiken wordt gedimd, en een bestand dat deze engine helemaal niet kan laden wordt
als zodanig gemarkeerd in plaats van stil te falen in een render.

### Waar je stijl-LoRA's vindt {#where-to-find-style-loras}

Het snelst is bij de installatie: vink **Stijl-LoRA's** aan op de componentenpagina van het installatieprogramma (of, met Docker, voer
`sh scripts/fetch-models.sh --loras` uit; op Linux kies je stijl-LoRA's in `yeufonic setup` of voer je `yeufonic setup --loras` uit). Dat downloadt 41 stijl-LoRA's van hun makers, 4,2 GB in totaal, elk met een
beschrijving die het triggerwoord en de voorgestelde sterktes geeft: de sets hieronder, twee van atomtanstudio (dream pop
en oldschool hiphop), en zestien conceptschuiven van ntc-ai, die alleen de partituur vormen (Klank doet niets,
en ze hebben geen triggerwoord nodig). Ze zijn, ongewijzigd, verzameld in
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), waarvan de README elke maker vermeldt
en naar de bronpagina linkt. Een LoRA die al met dezelfde naam in je map staat blijft zoals hij is.

Er zijn er meer op Hugging Face. Dit zijn de sets die daar verzameld zijn, elk op de pagina van de maker:

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), één LoRA met alleen de Klank-helft
- [Arabische instrumentale muziek](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) en [Arabische maqamrock](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), waarvan de Planner- en Klank-helften, voor `audio.cpp` als twee bestanden uitgebracht, elk tot één bestand zijn samengevoegd

Om er een toe te voegen, download je zijn `.safetensors`-bestand van het tabblad **Files** van de repository, zet je het in `models/loras/`
en klik je op **Opnieuw inlezen**, of klik je op **Installeren** en kies je het bestand. De pagina van de repository geeft het
triggerwoord en de voorgestelde sterktes van elke LoRA: schrijf ze in een `.txt` naast het bestand (zie **Beschrijvingen** hieronder) en
de kiezer toont ze, en zet het triggerwoord voor je aan het begin van de Stijl. Een LoRA van elders
kan zijn opgeslagen in een formaat dat deze engine niet kan laden: de kiezer markeert hem als zodanig, en hij kan geen kwaad.

LoRA’s die voor `audio.cpp` zijn uitgebracht, komen als twee `.safetensors`-bestanden, de helften voor de Planner (`-ar`) en de Sound (`-nar`): kies ze samen bij **Installeren** (of na elkaar, of een zip met beide) en ze worden omgezet en samengevoegd tot één LoRA. **Corpora → LoRA via URL importeren** neemt een link naar een Hugging Face-repository, of een direct adres van een `.safetensors` of `.zip`, en downloadt, zet om en voegt ze voor je samen.

Elke LoRA heeft de licentie van zijn maker, die deze sets opgeven als CC BY-NC 4.0: persoonlijk, niet-
commercieel gebruik, net als de gewichten van YuE2 zelf. Lees de licentie op de pagina van een LoRA voordat je hem gebruikt, of deelt wat
hij maakt.

### Planner en Klank in balans {#balancing-planner-and-sound}

- **Samenhangende corpora:** een LoRA getraind op één album of een eenduidige akoestische klank (bijv. folkrock uit de jaren zestig) kan hogere sterktes aan, meestal rond **Planner ~0.85 / Klank ~0.80**.
- **Gevarieerde corpora:** als het trainingscorpus meerdere genres, productiestijlen of tijdperken beslaat (bijv. akoestische folk, rock en synthpop), kunnen hoge Klank-gewichten akoestische botsingen geven. Tot ongeveer **Planner 0.70 / Klank 0.70** blijft de audio schoon terwijl de melodische frasering en het stemkarakter van de artiest behouden blijven.
- **Covers:** je opname legt de melodie vast, dus de LoRA heeft minder te vormen en de Klank-helft wordt harder aangezet. Houd Klank rond **0.50**.
- **Variatie van het plan:** met een LoRA getraind uit een corpus geven **Rustig** of **Normaal** het herkenbaarste resultaat. **Rustig** kan gaan rondzingen met een stijl-LoRA en een korte stijl, en het plan loopt dan
  minuten door met lange herhaalde intro's, of zonder iets gezongen. Beschrijf de stijl uitgebreider (genre, instrumenten en gevoel), of gebruik **Normaal**. Zo'n plan, of een dat veel langer is dan een nummer, wordt één keer opnieuw geschreven
  met een nieuwe seed, en de take mislukt met een tip als de tweede net zo uitvalt.
- **Een goede take vinden:** het karakter van de LoRA hangt evenveel af van de worp als van de sterktes.
  Tussen ongeveer 0.3 en 0.6 verandert **Klank** de stem weinig, dus hem hoger zetten hoeft niet.
  **Planner** verandert de uitvoering zelf, niet alleen de stem, dus een waarde die bij het ene nummer past
  kan bij een ander de zwakste zijn. Behandel hem als de seed: probeer er een paar (bijvoorbeeld 0.6, 0.8 en 1.0) en een paar
  seeds met **Opnieuw zingen**, en houd de take die je bevalt.
- **Sterktes bewaren:** als je het juiste paar voor een LoRA hebt gevonden, klik op **Sterktes bewaren** onder de
  kiezer. Die LoRA kiezen begint dan op die sterktes, en ze reizen met hem mee als je hem deelt.

### Triggerwoorden {#trigger-words}

De meeste stijl-LoRA's worden getraind op beschrijvingen die **beginnen** met een triggerwoord, en doen weinig
zonder. De app regelt het: een LoRA kiezen zet zijn trigger aan het begin van de Stijl,
naar een andere wisselen vervangt hem, Geen kiezen haalt hem weg, en een render zet hem terug als hij
was gewist. Je ziet het woord in het vak Stijl verschijnen — je kunt het bewerken of verplaatsen.

### Beschrijvingen {#descriptions}

De lijst is gegroepeerd per set. Klik op een kop om hem open of dicht te klappen; de kiezer onthoudt welke
je open liet, en de groep met je huidige keuze gaat er altijd mee open.

Beweeg de muis over een item om te lezen wat het is, in de woorden van de maker, en zijn voorgestelde sterktes. Die
beschrijvingen komen uit een tekstbestand naast de LoRA:

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

De eerste regel geeft de naam, een regel `Trigger:` wordt het triggerwoord, en de rest is de
beschrijving. Een eigen LoRA krijgt er een als je er een `.txt` naast schrijft. `families.txt` in dezelfde
map geeft de groepen hun koppen, één `prefix = label` per regel.

### LoRA's getraind uit een corpus {#loras-trained-from-a-corpus}

Een LoRA getraind uit een van je corpora is een gewone stijl-LoRA: hij verschijnt in deze lijst met de
andere, met zijn triggerwoord ernaast, en dezelfde twee sterktes gelden.

### De checkpoints uitproberen {#trying-the-checkpoints}

Een trainingsrun slaat elke 50 stappen een checkpoint op: elk is de LoRA zoals hij op dat punt in de training stond. Ze klinken ongeveer even goed, maar elk weegt anders wat hij leerde, dus elk heeft zijn eigen smaak en houdt toch de stijl en de kenmerkende klank waarop de LoRA is getraind.

**Waar ze staan.** Ze staan onder hun LoRA in de kiezer: **▸ 9 stappen** naast de naam van de LoRA opent ze (Instellingen kan ze in plaats daarvan verwijderen, om ruimte te sparen). Een checkpoint waarvan de LoRA is verwijderd, blijft onder **Trainingscheckpoints**.

**Er een paar opruimen.** Druk op **Bewerken** bij het corpus: **Trainingscheckpoints** daar toont die van elke run, van deze en van eerdere, met hun grootte. Vink aan wat weg mag en druk op **Verwijderen**. De afgemaakte LoRA staat er niet bij; die heeft een eigen **LoRA verwijderen**.

**Ze naast elkaar horen:**

1. Kies de LoRA en zet de editor klaar zoals voor één take.
2. Druk op **Checkpoints**, naast **LoRA verwijderen** (grijs bij een LoRA zonder checkpoints).
3. Vink de stappen aan die je wilt, stel als je wilt een lengtegrens voor deze takes in, en druk op **Renderen**.

De eigen actie van de editor draait één keer op elk checkpoint, allemaal met één seed, en elke take heet naar zijn stap: *Night drive · step 250*, *Night drive · full*. Ze worden bewaard in de take die open staat in de editor of, bij een nieuw nummer, in de laatste ervan (zie **Takes in een take**, onder De bibliotheek). De editor sluit, dus je bent terug in de bibliotheek waar de takes gemaakt worden. Een nummer of een instrumentaal nummer schrijft zijn plan en gaat meteen door naar renderen.

Bij een nummer of instrumentaal schrijft de LoRA ook de melodie, naast het vormen van de klank, dus dezelfde
seed geeft niet hetzelfde nummer: elk checkpoint schrijft zijn eigen melodie en structuur. De seed
kiest uit wat het model waarschijnlijk acht, en elk checkpoint denkt vanaf de eerste noot een beetje
anders, dus de plannen lopen binnen een paar maten uiteen. Wat overblijft is de klank. Om alleen de
klank te vergelijken, laad je een plan met **Partituur** en klik je op **Deze partituur renderen** met elk checkpoint om de beurt.

Nieuwe bestanden verschijnen als de engine `models/loras/` opnieuw heeft bekeken, wat hij doet als de
opties opnieuw worden geladen.

### Een LoRA delen {#sharing-a-lora}

Kies een LoRA en klik op **Downloaden** onder de kiezer: je krijgt een zip met de LoRA en zijn notitie.
Voor een LoRA getraind uit een corpus bevat de notitie zijn aangeleerde stijlen, dus de chips gaan mee.

Om er een toe te voegen die je is gestuurd, klik op **Installeren** en kies zijn zip, of een los
`.safetensors`-bestand. Hij gaat naar `models/loras` onder de kop **Geïnstalleerd**, met zijn naam, triggerwoord en
chips. **LoRA verwijderen** haalt de gekozen LoRA weg, met zijn notitie en zijn groepsregel; **Opnieuw inlezen** leest de map opnieuw
nadat je met de hand een bestand hebt toegevoegd.

---

## Stems {#stems}

Klik op **Stems** bij een take. Kies een model, vink de partijen aan die je wilt (zang, drums, bas, overig,
en gitaar en piano bij sommige modellen) en start. Terwijl het scheiden loopt, toont de voortgangspil in de kopbalk
**Scheiden** met het actuele percentage, de verstreken tijd en een knop **Stop**.

**Stem-scheidingsengine (Instellingen → Audio, takes & stems):** kies tussen **Demucs (klassiek)** (de
standaard multi-stem-scheider) en **RoFormer**, dat **BS-RoFormer** gebruikt voor schonere scheidingen van zang en instrumenten
en **Mel-Band RoFormer Karaoke** om achtergrondzang in de instrumentale track te houden terwijl alleen de hoofdzang wordt
verwijderd (plus hybride 4-stem- en 6-stem-presets die BS-RoFormer combineren met Demucs). De RoFormer-gewichten zijn een optionele add-on in het installatieprogramma (waarbij het BS-RoFormer-checkpoint van Opgenomen stemmen wordt hergebruikt als dat is geïnstalleerd); als ze nog niet op schijf staan, vraagt Yeufonic eerst om bevestiging met vermelding van de downloadgrootte voordat ze worden opgehaald.

Het scheiden gebeurt op de **GPU** als de engine het gekozen model ondersteunt, als taak in de wachtrij van de engine: het wacht op een
lopende render, gaat dan snel, en een render die erachter in de wachtrij staat wacht op zijn beurt. Een engine gebouwd van voor
dit, een LoRA die traint (die de GPU bezet), **De GPU gebruiken voor stems en songteksten** op Nee in Instellingen, of `STEMS_ON_GPU=0` houdt het op de **CPU**, die langzamer is
en een render nooit ophoudt. *Verfijnd* draait vier modellen achter elkaar voor een betere scheiding en duurt ongeveer vier keer
zo lang.

Voor een begeleidingstrack kies je **Zang en instrumenten** (of **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** onder RoFormer). Het splitst het nummer in tweeën: de zang, en
de **instrumenten**, al het andere als één stem. Vink **zang** uit om alleen de instrumenten te houden.

Stems gaan naar `data/stems/<title>-<id>/`, spelen af vanaf de chips op de kaart (waarbij de tekst van de bovenliggende take gesynchroniseerd blijft in de Karaoke-visualizer tijdens het beluisteren van stems), en worden los of als
zip gedownload. Klik op elke voltooide stem-set met een `instruments`-stem op **Maak karaoke-opname** om deze rechtstreeks te promoveren tot een zelfstandige karaoketake met behoud van tekst, partituur, hoesafbeelding, beat-timing en gidszang. Ze blijven tot je ze verwijdert.

---

## Verfijnen {#refine}

Een neurale render kan artefacten in zijn geluid achterlaten: korte piepjes en tjilpjes, een dunne fluittoon over het
hele nummer, een glazige glinstering in het hoog, een waas van ruis. **Verfijnen** haalt ze uit een take. Open het met
de knop **R** op de kaart van de take, de **R** naast **J** in de speler, of de toets **R**. Als die take al speelt in
de hoofdspeler, neemt Verfijnen het afspelen naadloos over op de huidige positie, en het sluiten van Verfijnen tijdens
het afspelen (**R**, **Esc** of de sluitknop) geeft het afspelen naadloos terug aan het hoofdtransport.

- **Op gehoor:** zet de problemen aan die je hoort en stel in hoe sterk elke correctie werkt. Boven 100% gaat een
  correctie verder dan bedoeld, zodat je hoort wat ze pakt. **Heel nummer** heeft vier voorinstellingen, Zacht, Gebalanceerd, Stevig en Extreem, die de schuiven bij Op gehoor zetten om daar verder af te stemmen.
- **Gerichte cuts:** om een hinderlijke toon of resonantie in een bepaald stuk en frequentiegebied weg te halen zonder
  de rest van de mix aan te raken, zet je de gereedschapspil boven het spectrogram van **Lus** op **Doelgebied** (of houd
  op elk moment **Shift** ingedrukt terwijl je sleept) en trek je er een rechthoek overheen. Per take kun je tot 16
  doelkaders plaatsen. Sleep een willekeurige rand van een kader op het spectrogram om het frequentie- of tijdbereik aan
  te passen, sleep de rechthoek zelf om hem tijdens het live luisteren te verplaatsen, of stel de exacte **Lo / Hi Hz**,
  **Diepte** (0 tot -36 dB), **Alle** (toepassen op het hele nummer in plaats van alleen het getekende tijdbereik) en
  aan/uit-schakelaars fijn af in de lijst **Gerichte cuts** in de zijbalk.
- **Origineel, Verfijnd en Verwijderd** (toetsen 1, 2 en 3) spelen gelijk op, dus wisselen gaat meteen. Verwijderd is
  alleen wat eruit is gehaald: zijn de stem of de drums daarin duidelijk, dan zijn de correcties te sterk. Verfijnen
  volgt de genormaliseerde afspeelluidheid van de take 1:1 (met een transparante piekbegrenzer op -1 dBFS), zodat openen
  of sluiten van Verfijnen geen volumesprong geeft. **Zelfde luidheid** speelt Origineel en Verfijnd even luid, en
  **Verwijderd versterken** speelt Verwijderd 12 dB luider. Bij een take met mastering speelt **Met mastering** Origineel
  en Verfijnd door de actieve Rust WASM- of Web Audio-masteringketen en werkt live bij wanneer je regelaars verstelt in
  een geopend Masteringrack-venster van dezelfde take.
- **Transport en sneltoetsen:** de knoppen naast Afspelen en de sneltoetsen komen overeen met de hoofdspeler: **Spatie**
  speelt af of pauzeert, **Home** gaat terug naar het begin van de actieve lus, het geselecteerde doelkader of de take,
  **End** springt naar het einde, **Pijl links / rechts** springen 10 seconden terug of vooruit (**Shift + Pijl** in
  stappen van 2 seconden), en **Pijl omhoog / omlaag** regelen het volume. Klikken op een willekeurige plek op de balk
  **Eruit gehaald** springt direct naar dat punt in het nummer.
- **Het spectrogram** toont de versie die je hoort, met de strook **Eruit gehaald** eronder die markeert waar het meest
  is weggehaald. Kanaal, frequentieschaal, bereik, ondergrens en kleuren zijn in te stellen. Sleep in de modus **Lus**
  over het spectrogram om een stuk te herhalen: de lus volgt de instellingen live terwijl je ze wijzigt, en het beeld
  zoomt erop in. **Heel nummer** wist de lus.
- Verfijnen werkt op de take zoals hij gerenderd is, vóór mastering en normaliseren. De take bewaart zijn schuif- en
  doelinstellingen, en zijn **R** licht op zolang hij ze heeft.
- **Bewaren als nieuwe take** rendert de volledige take op de server met exact dezelfde correcties en gerichte cuts, zet
  hem naast het origineel en sluit Verfijnen. Het origineel blijft zoals het is.

Live voorbeluisteren en het opnieuw tekenen van het spectrogram draaien in WebAssembly op de CPU in de browser (met
terugval op de server via onversleutelde externe HTTP); er wordt niets extra gedownload, en Verfijnen heeft geen GPU
nodig.

---

## Muziekvideo's {#music-videos}

Yeufonic kan een muziekvideo bij een take maken. Een zanger brengt het nummer, met lippen die de woorden volgen,
scènes vertellen er een verhaal omheen, en er wordt op de maat gesneden. Jij kiest wie er zingt en hoe het eruit moet
zien, de app doet de rest. Voorbeelden staan op [yeufonic.com/videos](https://yeufonic.com/videos/).

Een video bestaat uit veel korte shots, die een voor een worden gemaakt en daarna in elkaar worden gezet. Dat duurt
veel langer dan het nummer zelf, dus begin ermee als je de computer een tijdje niet nodig hebt. Alles draait op je
eigen pc.

### Wat je nodig hebt voor muziekvideo's {#what-you-need-for-music-videos}

- **Een NVIDIA-videokaart.** Getest op een kaart met 16 GB videogeheugen, in een pc met 64 GB RAM. Het videomodel is
  groter dan het geheugen van de kaart, dus een deel wacht in het RAM van de pc. Kleinere kaarten kunnen het ook, maar
  veel langzamer: een gebruiker heeft video's van hele nummers gemaakt op een RTX 4060 met 8 GB, in een pc met 32 GB
  RAM.
- **De ComfyUI-engine**, op Windows, Linux of Docker. Muziekvideo's werken niet op een Mac of met yue2.cpp.
- **Ongeveer 60 GB vrije schijfruimte:** 40 GB voor het videomodel, de rest voor de video's.
- **Iets om mee te schrijven en te tekenen.** Het verhaal wordt geschreven door het model voor tekstvoorstellen
  (Gemma) of een externe LLM, en de zanger en scènes worden getekend door FLUX.2 klein of een extern beeldmodel: zie
  [Een afbeelding voor elke take](#a-picture-for-each-take). Zonder deze kun je nog steeds een video maken, maar dan
  volgt die de afbeelding van de take en heeft hij geen eigen verhaal.

### Het videomodel toevoegen {#adding-the-video-model}

Het videomodel is LTX-2.5 van Lightricks, een download van 40 GB. Het installatieprogramma voegt het voor je toe, maar
laat het weg als je het niet kiest. Heb je Yeufonic al, kies het dan bij de volgende update, of voer het
installatieprogramma opnieuw uit:

- **Windows:** vink **Music videos (LTX-2.5)** aan op de componentenpagina van het installatieprogramma.
- **Linux:** voer `yeufonic setup` uit en antwoord ja bij **Music videos**, of voer `yeufonic setup --videos` uit.
- **Docker:** voer `sh scripts/fetch-models.sh --videos` uit en herstart daarna Yeufonic.

Dit voegt ook Gemma en FLUX.2 klein toe als je die nog niet hebt, zodat de app het verhaal kan schrijven en de scènes
kan tekenen. Wat je al hebt, blijft zoals het is. LTX-2.5 heeft een eigen licentie, de
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), die je
accepteert door het toe te voegen.

In het takepaneel staat nu een knop **Video**. Ontbreekt er een bestand, dan noemt het tabblad **Video** van de
Artworkstudio het: voer het installatieprogramma opnieuw uit en het downloadt wat er ontbreekt.

### Je eerste video {#your-first-video}

Kies een take en druk op **Video** in het takepaneel. De take heeft eerst een afbeelding nodig, want daar begint de
video mee. Laat **Begeleid** aan: dat leidt je door vijf stappen, en er wordt niets gemaakt tot je op de knop onderaan
drukt.

1. **Zanger.** Zeg wie er zingt: een foto, iemand die de app voor je tekent, de persoon op de cover, of niemand. Een
   instrumentaal nummer slaat deze stap over.
2. **Look.** Kies een look en een vorm: liggend voor een tv of YouTube, staand voor een telefoon, of vierkant. Druk
   dan op **Verhaal schrijven**.
3. **Verhaal.** Lees het en verander wat je wilt. **Een ander schrijven** geeft je een ander verhaal. Ben je tevreden,
   druk dan op **Scènes tekenen**.
4. **Scènes.** Er is nu een afbeelding voor elk shot. Dit is het beste moment om dingen aan te passen, want een
   afbeelding is snel opnieuw getekend en een shot niet. Klik er een aan om het bijbehorende stuk van het nummer te
   horen, te veranderen wat erin gebeurt of hem opnieuw te tekenen. Druk dan op **Video maken**.
5. **Video.** De shots worden een voor een gemaakt, en je kunt elk shot bekijken zodra het klaar is. Na het laatste
   worden ze in elkaar gezet en speelt de video.

Je kunt het venster sluiten en de app blijven gebruiken: de melding in de bovenbalk toont hoe ver de video is. Nummers
die je intussen start, wachten tot hij klaar is. **Stop** bewaart de shots die al gemaakt zijn, en **Doorgaan** maakt
later de rest.

Om een stap terug te gaan, klik je bovenaan op de naam ervan. Teruggaan verandert niets tot je op de knop van die stap
drukt.

### De zanger kiezen {#choosing-the-singer}

- **Een foto** werkt het best als hij scherp en goed belicht is, met één persoon die in de camera kijkt. Voeg er een
  toe met **+**, of kies er een die je al eerder gebruikte. **Alle portretten** toont die van je andere takes.
- **Meer foto's van dezelfde persoon** helpen de zanger er van elke kant goed uit te laten zien. Voeg er tot tien toe:
  met één gekozen klik je bij elke volgende op de kleine **+**. Zorg dat er een bij is die het gezicht duidelijk van
  voren toont. Vanaf de taille werkt het best.
  De eerste keer dat je op de kleine **+** drukt, wordt gevraagd: **Wie is dit?** Kies dan **Dezelfde zanger**.
- **Iemand tekenen** maakt een zanger van een paar woorden, zoals *een vrouw van in de dertig, kort donker haar,
  spijkerjasje*. **Uitschrijven met LLM** schrijft die woorden eerst uit tot een volledige beschrijving, wat meestal
  een betere afbeelding geeft.
- **Een afbeelding uit een andere app** is een goede keuze voor een bepaald personage of een getekende stijl. Maak hem
  in een beeldprogramma naar keuze en voeg hem met **+** toe als foto.
- **Twee zangers:** als regels in de tekst zijn gemarkeerd met `[male vocal]` en `[female vocal]`, vraagt de stap wie
  welke zingt. Regels met `[both vocals]` tonen de twee samen.
  Schrijf bij een scène *de zanger*, *de zangeres* of *beide zangers* om te kiezen wie erin is.
  Ook een tekst zonder markeringen kan twee zangers hebben: druk op **Tweede zanger toevoegen** en elke regel gaat naar
  de man of de vrouw, wie er maar te horen is. Zijn de twee verwisseld, druk dan op **Stemmen omwisselen**.
  Je kunt ook op de kleine **+** van een portret drukken en **Tweede zanger** kiezen. Was het verhaal al geschreven, druk dan in de
  stap **Verhaal** op **Een ander schrijven** om ze er allebei in te hebben.
- **Details** onder de afbeelding van de zanger zorgt dat die er in elke scène hetzelfde uitziet. Kies haar,
  gezichtsbeharing, bril en kleding, of beschrijf ze zelf met **Aangepast…**, en voeg toe wat er verder opvalt, zoals
  een litteken. Wat op **Zoals op de afbeelding** blijft staan, volgt de foto. Met **Invullen vanaf de afbeelding**
  bekijkt Gemma de afbeelding en vult in wat je niet hebt ingesteld.
- De **Stemming van de zanger** staat ook bij **Details**: blij, droevig, boos, neutraal, enthousiast of ontspannen. Zo
  kijkt de zanger tijdens het zingen. Eén shot kan een eigen stemming hebben: zie [Een shot
  veranderen](#changing-a-shot).
- **Je zangers worden één keer getekend** voor elke plek en look. Teken je de scènes opnieuw, of ga je terug naar een eerdere
  look, dan worden dezelfde foto's gebruikt.

### Een look kiezen {#choosing-a-look}

De look bepaalt de plek, het licht en hoeveel verhaal er is. Het verhaal zelf wordt elke keer voor jouw nummer
geschreven, dus dezelfde look geeft voor elk nummer een andere video.

| Looks | Wat je krijgt |
|---|---|
| **Zoals de cover** | De wereld van de afbeelding van de take |
| **Performance**, **Live** | Vooral de zanger. Live is een concert, op een dozijn verschillende manieren gefilmd, met snellere wisselingen waar de muziek losbarst |
| **Verhaal**, **Roadtrip**, **Mysterie** | Een korte film met je zanger erin |
| **Liefdesverhaal**, **Liefdesverdriet**, **Huisfeest**, **Familiefilmpjes**, **Kleine wereld** | Een korte film met eigen personages. Je zanger is alleen in de zingende shots te zien. Met twee zangers gaat **Liefdesverhaal** over hen |
| **Animatie**, **Anime**, **Prentenboek** | Getekend of geschilderd, met je zanger in het verhaal |
| **Dromerig**, **Neonstad**, **Open land** | Eerder een plek en een sfeer dan een verhaal |
| **Jaren 60** tot **Jaren 2000** | De stijl van een decennium, van psychedelica tot hiphop |

### Een shot veranderen {#changing-a-shot}

Af en toe mislukt een shot: een vreemde hand, een gezicht dat niet helemaal klopt. Je hoeft dan niet de hele video
opnieuw te maken.

1. Klik het shot aan in de rij onder de video.
2. Kies wat je wilt: **Dit shot opnieuw maken**, de woorden veranderen en op **Deze woorden gebruiken** drukken, er een
   scène of een shot van de zanger van maken, **Andere zanger kiezen**, of een andere **Stemming van de zanger** kiezen.
3. Doe hetzelfde voor andere shots en druk dan op **Wijzigingen maken**.
4. Bevalt het, druk dan op **In elkaar zetten** om de definitieve video te maken.

Sommige shots gaan verder op het vorige, dus als je er een verandert, verandert het volgende mee; de app zegt wanneer.
**Terug naar de vorige** maakt een wijziging ongedaan die je niet bevalt.

### Een video bekijken en opslaan {#watching-and-saving-a-video}

- **Downloaden** slaat de video op als MP4, klaar om te delen. Heb je het nummer gemasterd, dan heeft de video het
  gemasterde geluid. **Opslaan** op de kaart van de take kan er ook een maken: kies **Video** en vink **met de
  muziekvideo** aan.
- Een take met een video heeft een videoknop op zijn kaart.
- **Afspeellijsten → Video's** toont elke take die er een heeft en speelt ze na elkaar af.
- In de **Visualisatie** (V) speelt de scène **Video** hem schermvullend.
- **Een take kan meer video's hebben.** Een nieuwe maken laat de bestaande staan. De lijst **Video's** op het tabblad
  Video toont elke video met zijn grootte: klik erop om hem af te spelen, of druk op **Dit gebruiken** om hem op de kaart, in
  de Visualisatie en bij **Opslaan** te gebruiken.
- **Om ruimte vrij te maken** verwijder je een video met **×**, of druk je op **Verwijderen** naast de shots. De video speelt
  ook zonder, maar de shots zijn dan niet meer een voor een te veranderen.
- **Een video die nooit is voltooid** staat ook in de lijst, en **Terughalen** haalt hem terug zodat je verder kunt. De
  laatste drie van elke vorm blijven bewaard.

### Volledige controle {#full-control}

**Volledige controle** toont alle instellingen tegelijk, voor als je precies weet wat je wilt. Voor een goede video
heb je het niet nodig, en je kunt altijd tussen de twee wisselen. **Begeleid** laat zien wat je daar hebt veranderd en
kan het terugzetten.

- **Kwaliteit:** *Snelle schets* is klein, om de shots te beoordelen voordat je de video in hoge kwaliteit afmaakt.
  *Hoge kwaliteit* is wat **Begeleid** gebruikt. *Beste kwaliteit* heeft meer detail, vooral in gezichten, duurt
  langer en heeft een kaart met 16 GB nodig.
- **Tempo:** hoe vaak het beeld wisselt.
- **Scènes zonder de zanger:** hoeveel van het nummer het verhaal toont en hoeveel de zanger.
- **Tussen scènes:** een gewone snede, een overvloeier, een fade en andere, of gemengd.
- **Filmkorrel:** een lichte korrel, zoals bij film. Het bestand wordt een paar keer zo groot.
- **Lengte:** het hele nummer of een fragment ervan. **Voorbeeld** maakt een paar seconden om de instellingen mee te
  beoordelen.
- **Storyboard:** een venster om de video deel voor deel te plannen: de plek, de sfeer, het licht en wat er in elk deel
  van het nummer gebeurt. Klik op een shot van de zanger om het een eigen **Stemming van de zanger** te geven.

### Een video delen {#sharing-a-video}

Zeg erbij dat de video met AI is gemaakt als je hem deelt. Veel sites vragen daarom, en de licentie van het videomodel
ook. Vraag het eerst als je een foto van een echt persoon wilt gebruiken: het is hun gezicht. Zie [Auteursrecht en
toestemming](#copyright-and-consent).

### Als een video misgaat {#if-a-video-goes-wrong}

- **Het geheugen raakte vol of het stopte halverwege.** De voltooide shots blijven bewaard. Sluit andere programma's
  die de videokaart gebruiken, open het tabblad **Video** weer en druk op **Doorgaan**. Blijft het gebeuren, gebruik
  dan *Hoge kwaliteit* in plaats van *Beste kwaliteit*.
- **De lippen kloppen niet met de woorden.** Controleer of de tekst de woorden bevat die echt worden gezongen, en maak
  het shot dan opnieuw. Het shot volgt de tekst zoals die er staat.
- **Een shot ziet er vervormd uit.** Maak het opnieuw. Komt het er weer zo uit, gebruik dan eenvoudigere woorden
  waarin één ding gebeurt.
- **De scènes passen niet bij het nummer.** Ga terug naar **Verhaal** en verander daar de woorden, of druk op **Een
  ander schrijven**.
- **Er verschijnt iemand die niet je zanger is.** Dat gebeurt minder als een van de foto's het gezicht duidelijk van
  voren toont. Maak het shot opnieuw, of zet er met **Andere zanger kiezen** de juiste persoon in.
  Noem bij een scène de zanger in de woorden om je zanger erin te hebben. Je kunt in je eigen taal schrijven.
- **De zanger ziet er per scène anders uit,** de ene keer met baard en de andere keer zonder. Open **Details** onder de
  afbeelding, kies hoe de zanger eruit moet zien en teken de scènes opnieuw.
- **De video's nemen veel ruimte in.** Elke voltooide video blijft tot je hem verwijdert. [Opslag](#storage) toont de
  video's van al je takes en kan er veel tegelijk verwijderen, of alleen hun shots.

---

## Stoppen, verwijderen en opnieuw beginnen {#stopping-deleting-and-starting-again}

Waar de engine mee bezig is staat in de bovenbalk, naast de naam: een pil met de taak, de tijd, een lijn
langs de onderkant die laat zien hoe ver hij is, en hoeveel taken erachter wachten. Verder verandert er niets op de pagina als een
taak begint of eindigt. Klik erop voor de takenkaart: de fase, **stop**, en **Hierna**, de wachtende taken, elk met
**annuleren**.

Een take in de wachtrij of in uitvoering toont **Annuleren** op zijn kaart, en **stop** op de takenkaart stopt waar
de engine mee bezig is. De titel van een take op de takenkaart, in zijn lijst **Hierna**, of in de speler
onderaan de pagina brengt je naar de take: naar zijn ruimte, waarbij elke zoekopdracht of filter die hem verbergt wordt gewist. Een take verwijderen stopt zijn taak en haalt zijn stems weg. **Verwijderen** naast een
opname haalt het bestand en zijn stems weg; covers die ervan gemaakt zijn houden hun audio en partituur, maar kunnen niet
opnieuw worden gerenderd.

**+ Nummer**, **+ Cover** en **+ Instrumentaal** in het takepaneel, of **Nieuw nummer** naast de
titel van de editor, beginnen opnieuw vanaf de getoonde take. Ze wissen de titel, tekst en partituur,
en beginnen bij de standaarden: een lege stijl (met het triggerwoord van een gekozen LoRA), de gewone
lengtegrens, Harmonie Gevarieerd, gewone planvariatie, interpretatie Breed (Standaard voor covers), productieafwerking aan,
normaliseren uit, en een nieuwe, niet vastgezette seed. Een gekozen LoRA en een gekozen opname blijven gekozen.
De getoonde take laat de editor los, zodat Renderen er niet per ongeluk op kan werken.

Woorden die je had getypt maar niet gebruikte worden niet weggegooid: een balk biedt aan ze terug te zetten.

## De bibliotheek {#the-library}

### Ruimtes {#spaces}

Takes wonen in **ruimtes**: een ruimte per nummer, per album, of voor schetsen. De naam van de ruimte boven de takes is de getoonde, en alles wat je maakt, komt daar terecht.

- **Er een kiezen:** klik op de naam voor de lijst van ruimtes. Typ om er een op naam te vinden, of kies hem met de pijltjestoetsen en Enter. De vijf die je het laatst gebruikte, komen eerst, dan elke ruimte, elk met hoeveel takes erin zitten.
- **Nieuwe ruimte**, **Deze ruimte hernoemen**, **Take importeren** en **Deze ruimte verwijderen** staan onderaan de lijst. Wanneer je een take of een ruimte verwijdert, gaan de takes naar **Trash** onderaan de ruimtelijst, waar je ze kunt terugzetten of weer verplaatsen. Een take uit **Trash** verwijderen, op **Prullenbak legen** klikken of Trash opruimen via **Instellingen → Opslag** verwijdert de bestanden definitief van schijf.
- **Een take verplaatsen:** de mapknop op een kaart verplaatst die take naar een andere ruimte, met alle takes erin.
- **Starter Pack:** een optionele samengestelde bibliotheek met direct afspeelbare en bewerkbare takes, geïnstalleerd in een ruimte **Starter Pack** met hun artwork, masteringinstellingen, coveropname, stem en stijl-LoRA's (reeds aanwezige LoRA's of stemmen worden overgeslagen en bestaande takes nooit overschreven). Standaard ingeschakeld bij schone installaties op Windows, native Linux en macOS en standaard overgeslagen bij updates voor bestaande gebruikers; op elk moment toe te voegen met `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (native Linux), `setup.sh --demos` (macOS) of door **Starter Pack (demo songs)** aan te vinken in het Windows-installatieprogramma. Met `--reinstall` na `--demos`, of door het opnieuw aan te vinken in het Windows-installatieprogramma, komen verwijderde demotakes (of de hele ruimte) terug; takes die nog in een ruimte staan, bewerkt of niet, blijven zoals ze zijn.
- Opnames worden door alle ruimtes gedeeld, dus één opname kan in meerdere ruimtes gecoverd worden.

### Takes in een take {#takes-inside-a-take}

**Variaties**, **Meer proberen** en **Checkpoints** maken elk meerdere takes van één nummer. Ze worden bewaard
**in** de take waaruit ze kwamen, zodat de ruimte je nummers toont en niet elke render van elk nummer.
Op Checkpoints wordt in de editor geklikt: met een take daar open gaan zijn takes in die take; voor
een nieuw nummer, dat nog geen take heeft, bevat de take van het laatst aangevinkte checkpoint (de afgeronde LoRA, als
die erbij zit) de andere.

- **De knop Binnenin** verschijnt tussen de knopjes bovenaan een kaart als zijn take
  takes bevat, klaar of nog bezig, en is **oranje verlicht**. Beweeg de muis erover om te lezen hoeveel er
  klaar zijn en hoeveel nog komen. De kaart zelf is duidelijk lichter dan de andere (in het
  lichte thema een warme tint), zodat een take met takes erin opvalt in een lijst. (De knop van het masteringrack ernaast licht op
  dezelfde manier groen op als de take gemasterd is.)
- **Klik erop** en er gaat een paneel open onder de kaart met de takes die hij bevat, elk op een eigen kaart. Een
  take verschijnt daar als hij klaar is; zolang hij gemaakt wordt, wordt alleen de take getoond waar hij bij hoort.
  Klik nog eens op de knop, of op **Sluiten**, om het te sluiten.
- **Een take in een take is een take als elke andere.** Speel hem af, geef hem een ster, bewaar hem, splits hem in
  stems, hernoem hem, en dubbelklik om zijn nummer en partituur te openen.
- **Eén niveau.** Een take in een take bevat er geen, dus zijn kaart heeft geen Variaties of Meer
  proberen, en **Checkpoints** in de editor is gedimd zolang hij daar de geopende take is. **Eruit halen** (het pijltje dat uit een doos komt) maakt er een eigen take van in de lijst van de ruimte, en dan kan het wel.
- **De gereedschappen van de lijst volgen het paneel.** Zolang er een open is, werken **Alles selecteren**, **Met ster**, de
  soortknoppen, **Vergelijken**, **Verwijderen** en vorige en volgende van de speler op de takes van het
  paneel. De take waarvan het paneel open is blijft op de pagina, wat de filters ook zeggen.
- **Wat binnen speelt, zie je buiten.** Als je het paneel sluit terwijl een van zijn takes speelt,
  gloeit de afspeelknop van de bevattende take goud, zodat je ziet waar het
  geluid vandaan komt. Groen betekent nog steeds dat die take zelf speelt.
- **Zoeken vindt ze** zoals elke andere take, waar ze ook zitten. Tijdens een zoekopdracht wordt wat
  gevonden wordt als eenvoudige kaarten getoond, en een take die in een andere take zit zegt in welke.
- **Een take verwijderen verwijdert de takes die hij bevat.** De waarschuwing zegt hoeveel. Haal eerst de takes eruit die je wilt
  houden.

Takes die gemaakt zijn voordat dit bestond blijven waar ze zijn, naast elkaar in de lijst.

### Kaarten {#cards}

Elke kaart noemt de instellingen die de take vormden — Harmonie, Interpretatie, de opgenomen stem, Planvariatie, de LoRA en zijn sterktes, de seed, de engine die hem renderde en zijn leeftijd —, zodat een kaart leest als het recept dat hem maakte. Een titel blijft altijd op één regel en eindigt met … als hij lang is; beweeg over de titel, instellingen of stijl van een kaart om alles te lezen.

**Takes met dezelfde naam zijn genummerd.** Covers heten naar hun opname, dus bij de tweede take van een naam staat **#2**,
bij de derde **#3**, enzovoort. Een take houdt zijn nummer als een andere wordt verwijderd.

**Notitie**, de pen tussen de kleine knoppen van een kaart en in de bovenste rij van de editor, bewaart een paar eigen woorden bij de take: waar hij voor is, welk deel blijft, wat eruit moet. De pen licht op zolang de take een notitie heeft, en met de muis erboven zie je de notitie. **Takes zoeken** vindt takes ook op hun notitie, en het receptbestand van de take (Opslaan → Take) neemt de notitie mee. Een take die ervan gemaakt wordt, begint zonder.

**Opslaan** vraagt in welk formaat de take gedownload moet worden. Het begint met wat je de vorige keer opsloeg, en zonder keuze de eerste keer.

- **FLAC, WAV of MP3:** de audio. Een FLAC of MP3 draagt ook het tempo en de toonsoort uit de partituur van de take, die DAW's en dj-programma's lezen. Een FLAC of MP3 draagt ook de afbeelding van de hoes en de artiestregel (uit het tabblad Tekst van de artworkstudio); een WAV de artiest.
- **Voor een DAW:** één zip met de take als 24-bit WAV, de stems als die er zijn, de partituur als MIDI en ABC, een akkoordenschema met tempo en toonsoort, en het recept. Met het masteringrack aan is de WAV gemasterd.
- **Video**, voor een take met een afbeelding: een MP4 van het nummer met de afbeelding die zijn kaart toont (H.264-video, AAC-audio op 192 kbps). Berichtenapps zoals WhatsApp sturen en spelen het als video, waar een audiobestand als document gaat.
- **Kliktrack meesturen:** een vinkje onder de formaten dat een beat-getrackte MP3-kliktrack toevoegt die de echte timing van de take vanaf 0:00 volgt (met geaccentueerde eerste tellen). Met FLAC, WAV, MP3 of Video gekozen worden beide in één zip gebundeld; bij **Voor een DAW** komt de kliktrack direct in de DAW-zip terecht; zonder gekozen formaat wordt de klik-MP3 los opgeslagen (of samen met **Take** gezipt). Gebruikt Beat This! op de CPU en slaat gedetecteerde beats naast de audio in de cache op.
- **Take**, ernaast: het recept van de take, om te bewaren, te delen of te importeren. Zie [Takebestanden: opslaan en importeren](#take-files-saving-and-importing).
- Met het masteringrack aan heeft elk formaat de gemasterde klank.

**Takes zoeken** vindt de takes met elk woord dat je typt ergens in de titel, stijl, tekst of LoRA-naam, hoofdletterongevoelig. Het zoekt in de getoonde ruimte; **Alle ruimtes**, ernaast zodra je typt, zoekt in elke ruimte, en een kaart uit een andere ruimte zegt uit welke. × of Escape maakt het leeg. Het vak begint elke keer dat de pagina opent leeg, en biedt je laatste zoekopdrachten aan die iets vonden: klik er een aan, of kies hem met de pijltjestoetsen en Enter.

**Kiezen wat je ziet, en hoe:**

| Knop | Wat hij doet |
|---|---|
| **Nummer**, **Cover**, **Instrumentaal** | Tonen takes van die soorten: zet er een of meer aan, of geen voor alle soorten. |
| **Met ster** | Toont alleen takes met een ster; klik nog eens om ze allemaal te tonen. |
| De indelingspictogrammen | Bredere **ruime** kaarten met meer van de prompt, of smallere **compacte**; de **volle breedte** van het venster of een gecentreerde kolom; elke take **ingeklapt** tot zijn kopregel. De gebruikte lichten groen op; beweeg over een pictogram om te lezen wat een klik doet. |

Zolang de takes ingeklapt zijn, opent de knop rechtsboven op een kaart alleen die kaart, en een klik ergens buiten de kaart klapt hem weer in. Een ingeklapte kaart met stems toont een **Stems**-label, dat hem op dezelfde manier opent.

**Takes selecteren.** Vink takes aan en de rij biedt wat je ermee kunt doen, in plaats van de soorten en de indeling: hoeveel er gekozen zijn, **Vergelijken**, **Verwijderen** en **Klaar**, dat ze uitvinkt. **Alles selecteren**, aan het eind van de rij, vinkt elke getoonde take aan.

### Takebestanden: opslaan en importeren {#take-files-saving-and-importing}

Een takebestand is het recept van een take: alles waaruit hij gemaakt is behalve de audio, in een klein bestand (`<title>.yeufonic.json`), om te bewaren, te delen met een andere Yeufonic-gebruiker of opnieuw te importeren. Een take uit een opname kan die opname meenemen, en elke take zijn audio, zodat hij compleet aankomt.

**Opslaan.** In **Opslaan**:

- **Take**, ernaast: het recept van de take, een klein bestand (`<title>.yeufonic.json`) met zijn tekst, stijl en partituur, zijn seeds en instellingen, zijn LoRA's op naam en de instellingen van het masteringrack, maar niet zijn audio. Met ook een formaat gekozen komen beide in één zip; druk nog eens op het gekozen formaat om alleen het recept op te slaan. Het bestand bevat niets van je installatie (geen paden, id's of sleutels), dus het kan bewaard of gedeeld worden met een andere Yeufonic-gebruiker.
- **met de opname**, een vinkje onder Take voor een take uit een opname (een cover, of een instrumental uit een opname): de opname zoals hij geüpload is gaat mee, onder `recording/` in de zip, zodat de take in zijn geheel geïmporteerd kan worden.
- **Gebruiken als opname**, onder Opslaan: de take wordt zoals hij klinkt een opname met partituur en tekst, te vinden onder **Uit takes** als je een opname kiest voor een cover of een instrumental. Er wordt niets gedownload en het kost geen extra ruimte: take en opname delen één bestand, en het ene verwijderen laat het andere staan.

**Importeren.** **Take importeren**, in de lijst van ruimtes, maakt van zo'n bestand een nieuwe take in de getoonde ruimte; het bestand op de bibliotheek slepen doet hetzelfde. De take bevat het plan, klaar om te renderen, dus hij kan eerst gecontroleerd of veranderd worden.

| De import bevat | De take komt binnen als |
|---|---|
| Alleen het takebestand | de take met zijn plan, klaar om te renderen; een cover blijft een cover, rendert zijn eigen partituur en wordt gekoppeld aan zijn opname zodra die in de bibliotheek staat |
| Het takebestand en de opname | de hele cover, gekoppeld aan zijn opname |
| Het takebestand en de audio | de take al klaar, klaar om af te spelen |
| Alle drie | de hele cover, klaar |

- Beide engines kunnen hem renderen: dezelfde partituur en seed op dezelfde engine geven een zeer vergelijkbare take, op de andere engine een andere.
- Een LoRA die hij noemt en die hier niet geïnstalleerd is, wordt bij het importeren genoemd, zodat je hem kunt installeren of een andere kiezen voor het renderen.
- Een take komt binnen als het soort waarin hij is bewaard, met al zijn instellingen. Importeer een zip die met de audio, de opname of beide is bewaard, of kies het takebestand samen met de opname: de opname komt in de bibliotheek (of dezelfde die er al staat wordt gebruikt) en de take wordt eraan gekoppeld; met de audio komt de take klaar binnen, klaar om af te spelen. Een cover die zonder opname wordt geïmporteerd rendert zijn eigen partituur, en wordt aan de opname gekoppeld zodra die wordt geïmporteerd of in de editor voor hem wordt gekozen.
- **Zijn vocale harmonie** komt ook mee, per sectie van de tekst (het tweede refrein bijvoorbeeld), met het niveau en de plek van elke stem. Zonder audio geïmporteerd, wordt de harmonie toegevoegd als de take wordt gerenderd. Met audio geïmporteerd, zit de harmonie in die audio, dus een nieuwe harmonie rendert de take opnieuw in plaats van eroverheen te gaan.

### Een afbeelding voor elke take {#a-picture-for-each-take}

Elke nieuwe take krijgt een afbeelding van het nummer.

- **Waar hij te zien is:** vaag achter de kaart van de take, bovenaan het takepaneel als je hem kiest, en achter de editor als de take daar open staat.
- **Wanneer hij gemaakt wordt:** getekend op deze pc wacht hij tot er geen nummer gemaakt wordt, dus hij houdt nooit een plan of render op, en verschijnt kort nadat het nummer klaar is. Getekend door een externe LLM wordt hij gemaakt terwijl de take rendert.
- **Hoe hij gemaakt wordt,** in twee stappen: de titel, stijl en eerste woorden van de take worden een **beschrijving** van een afbeelding, dan **tekent** een beeldmodel hem op wit, en het wit wordt eruit gehaald, zodat de afbeelding een transparante achtergrond heeft.
- **Een take die in een andere is gemaakt** (Meer proberen, Variaties, Checkpoints) toont de afbeelding van de take waarin hij zit, in plaats van een eigen.
- Een beeldmodel tekent geen echte band of persoon, dus de beschrijving laat namen weg; en de eigen belettering van de afbeelding blijft zacht, zodat die niet botst met die van de kaart.

#### Twee manieren van tekenen: FLUX.2 klein op deze pc, of een externe LLM {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

Afbeeldingen hebben iets nodig dat kan tekenen. Er zijn er twee, en je kunt er een, beide of geen hebben.

| | FLUX.2 klein, op deze pc | Het afbeeldingsmodel van je externe LLM |
|---|---|---|
| Wat het is | een klein afbeeldingsmodel dat in de engine draait, naast YuE2 | het eigen afbeeldingsmodel van de provider, zoals dat van Gemini |
| Wat het kost | niets; zo'n 8 GB schijfruimte | elke afbeelding is een verzoek aan de provider, dat kan worden gefactureerd |
| Wat de pc verlaat | niets: de beschrijving wordt geschreven door Gemma op deze pc, of gemaakt uit de take zelf | de titel, stijl en eerste woorden van de take, en de beschrijving |
| Wanneer het draait | op de GPU als er geen nummer wordt gemaakt: na je nummer, nooit ervoor in de weg | naast renders, terwijl die lopen |
| Wat je instelt | een installatieoptie | de externe LLM in Instellingen, met een provider die een afbeeldingsmodel biedt |

**Om op deze pc te tekenen, installeer je FLUX.2 klein.**

- **Windows:** vink **FLUX.2 [klein]** aan op de componentenpagina van het installatieprogramma. Het staat niet aangevinkt
  tenzij je het kiest. Een geïnstalleerde app krijgt dezelfde pagina bij het bijwerken, of voer het installatieprogramma opnieuw uit
  vanaf de releasepagina: het vinkje wordt daarna onthouden, en een update downloadt het nooit twee keer. Het zijn
  drie bestanden, zo'n 8 GB in totaal.
- **Mac:** antwoord ja wanneer het installatievenster het vraagt, of sluit Yeufonic af en voer `setup.sh --pictures` uit.
- **Linux:** kies **FLUX.2 klein 4B** tijdens de installatie (of voer `yeufonic setup --picture-model 4b` uit).
- **Docker:** voer `sh scripts/fetch-models.sh --pictures` uit, dat de drie bestanden in `models/` zet
  (`diffusion_models`, `text_encoders` en `vae`) en elk controleert, en herstart dan de app met
  `docker compose restart app` zodat hij ze vindt.

**Optionele afbeeldingsmodellen handmatig installeren (FLUX.2 klein 9B en FLUX 3 klein).** Yeufonic downloadt afgeschermde of niet-commerciële FLUX-modellen nooit automatisch; download hun bestanden eenmalig en plaats ze in je modellenmap. Installeer eerst **FLUX.2 klein 4B** (hierboven): beide modellen delen de VAE (`flux2-vae.safetensors`), en met `yue2.cpp` richt die stap ook de afbeeldingsserver in.

Waar de modellenmap staat (zowel **ComfyUI** als **yue2.cpp** gebruiken op elk platform exact dezelfde map):

| Platform | Modellenmap | Yeufonic opnieuw starten na het kopiëren |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (of `<installatiemap>\engine\ComfyUI\models\`) | Klik met rechts op het Yeufonic-pictogram in het systeemvak → **Afsluiten**, en start Yeufonic opnieuw |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (of `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Voer `yeufonic stop` en daarna `yeufonic start` uit (of sluit af en open opnieuw via het applicatiemenu) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Sluit Yeufonic (`⌘Q`) en open het opnieuw |
| **Docker** | `models/` in je Yeufonic-map | Voer `docker compose restart app` uit |

Zet in die modellenmap afbeeldingsmodellen in `diffusion_models/` en tekstencoders in `text_encoders/` (maak de submap aan als die nog ontbreekt). Laat elke bestandsnaam **precies zoals gedownload** staan: Yeufonic herkent modellen alleen aan deze exacte namen.

**FLUX.2 klein 9B, als je de grafische kaart ervoor hebt.** klein bestaat ook in een grotere variant met meer detail en betere handen en gezichten, bedoeld voor kaarten met meer videogeheugen. De bestanden zijn afgeschermd op Hugging Face onder de **niet-commerciële licentie** van Black Forest Labs.

- **Schijfruimte:** ongeveer 18 GB voor het gebruikelijke ComfyUI-paar (FP8-model + FP8-encoder; 16 GB met de FP4-encoder), of ongeveer 14,4 GB met yue2.cpp (FP8-model + Q4_K_M GGUF-encoder), naast de 4B-bestanden. Heeft de 4B-VAE (`vae/flux2-vae.safetensors`) nodig, dus installeer eerst 4B.
- **Videogeheugen:** werkt op een 16 GB-kaart, maar neemt tijdens het tekenen bijna alles in beslag. Afbeeldingen wachten tot er geen nummer wordt gemaakt; met minder geheugen werkt het trager en is 4B de betere keuze.
- **Engine:** zowel ComfyUI als yue2.cpp (elk met een eigen tekstencoder hieronder).

1. **Download het model naar `diffusion_models/`:** log in op Hugging Face, accepteer de licentie op [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) en download `flux-2-klein-9b-fp8.safetensors` (9,4 GB, voor NVIDIA op ComfyUI of yue2.cpp). Gebruik op een Mac `flux-2-klein-9b.safetensors` op volledige precisie van [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B).
2. **Download de tekstencoder naar `text_encoders/`:**
   - **Met ComfyUI:** download van [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (geen account nodig) `qwen_3_8b_fp8mixed.safetensors` (8,7 GB, gebruikelijk voor NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 GB, kleiner) of `qwen_3_8b.safetensors` (16,4 GB, volledige precisie voor Mac).
   - **Met yue2.cpp (Windows, Linux of Docker):** de afbeeldingsserver kan de FP8/FP4-encoders van ComfyUI niet lezen; download in plaats daarvan `Qwen3-8B-Q4_K_M.gguf` (5,0 GB, aanbevolen) of `Qwen3-8B-Q8_0.gguf` (8,7 GB) van [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF).
3. **Start Yeufonic opnieuw en kies het model:** herstart Yeufonic volgens de tabel hierboven en kies bij **Instellingen → Take-afbeeldingen: model** voor *FLUX.2 klein 9B*. De notitie in de editor vermeldt *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, voor belettering en een kaart van 12 GB of groter.** FLUX 3 Image Klein van Black Forest Labs tekent op basis van een volledige scènebeschrijving (zoals Gemma of het externe LLM die schrijft) en zet tekst strak neer — ideaal voor **Nummertitel op de afbeelding**. De gewichten vallen onder de **FLUX Kommunity License** (niet-commercieel gebruik, en commercieel gebruik van de gemaakte afbeeldingen onder de omzetgrens van de licentie; lees de voorwaarden vooraf).

- **Schijfruimte:** ongeveer 11 GB voor het ComfyUI int8-paar, of ongeveer 8,7 GB voor het yue2.cpp Q8_0 GGUF-paar (minder met kleinere quants), naast de 4B-bestanden. Heeft de 4B-VAE (`vae/flux2-vae.safetensors`) nodig, dus installeer eerst 4B.
- **Videogeheugen:** ongeveer 11 GB op ComfyUI, of ongeveer 7–10 GB op yue2.cpp afhankelijk van het GGUF-formaat. Het gebruikt 16 stappen (tegenover 4 bij FLUX.2 klein), dus elke afbeelding duurt wat langer.
- **Engine:** zowel ComfyUI als yue2.cpp. ComfyUI leest de safetensors-bestanden hieronder; yue2.cpp leest GGUF-bestanden.

1. **Met ComfyUI (Windows, Linux, Mac of Docker):**
   - Log in op Hugging Face en accepteer de licentie op [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Model in `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5,8 GB, gebruikelijk voor NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 GB, voor RTX 50-kaarten) of `flux3-image-klein-bf16.safetensors` (11,1 GB, volledige precisie voor Mac).
   - **Tekstencoder in `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB, voor NVIDIA) of `qwen3vl_4b_bf16.safetensors` (8,9 GB, voor Mac).
2. **Met yue2.cpp (Windows, Linux of Docker):** de afbeeldingsserver kan het int8-modelbestand van ComfyUI niet lezen; download daarom de vrij toegankelijke GGUF-bestanden. Je kunt ze ook automatisch binnenhalen met de helper van Yeufonic (**Docker:** `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`; **Windows:** `setup.ps1 -InstallDir <installatiemap> -Engine yue2cpp -Flux3`):
   - **Model in `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6,2 GB, aanbevolen) van [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` en `Q4_0` werken ook voor kleinere kaarten).
   - **Tekstencoder in `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 GB, aanbevolen) van [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 GB, of `Qwen3-VL-4B-Instruct-*.gguf` van [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF) werken ook). Heb je al `qwen3vl_4b_int8_convrot.safetensors` van ComfyUI (van FLUX 3 of FIBO 2.0), dan werkt die ook, al gebruikt de Q4 GGUF minder geheugen.
3. **Start Yeufonic opnieuw en kies het model:** herstart Yeufonic volgens de tabel hierboven en kies bij **Instellingen → Take-afbeeldingen: model** voor *FLUX 3 klein*. De notitie in de editor vermeldt *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, voor de uitstraling van een foto en een kaart van 16 GB.** Bria's FIBO 2.0 tekent het dichtst bij een echte
foto van de hoezen waarop de afbeeldingen zijn gebaseerd: scherpere details, een natuurlijke scherptediepte, de kleuren
van film en meer van wat de beschrijving vraagt. Het is een optionele installatiekeuze (standaard niet aangevinkt).
**De licentie is CC BY-NC 4.0: alleen niet-commercieel gebruik.** De licentie van FLUX 3 laat iemand onder de
omzetgrens wat het tekent commercieel gebruiken; bij FIBO heeft elk commercieel gebruik, ook een hoes voor een nummer
dat je verkoopt, een overeenkomst met Bria nodig. Lees de licentie voordat je het gebruikt.

- **Installeren:**
  - **Windows:** vink **FIBO 2.0 (take pictures)** aan op de onderdelenseite van het installatieprogramma (of voer `setup.ps1 -Fibo` uit).
  - **Linux:** kies **FIBO 2.0** wanneer `yeufonic setup` erom vraagt (of voer `yeufonic setup --picture-model fibo2` uit).
  - **Mac:** antwoord ja wanneer de installatie om FIBO 2.0 vraagt, of voer `setup.sh --fibo` uit (volledige precisie BF16, ~28 GB, vereist 32 GB+ geheugen).
  - **Docker:** voer `sh scripts/fetch-models.sh --fibo` uit en daarna `docker compose restart app`.
- **Schijf:** ongeveer 15,6 GB op NVIDIA (model, turbo-toevoeging, Qwen3-VL-tekstencoder en FLUX.2-VAE — ongeveer 10,4 GB als de encoder van FLUX 3 en de VAE van de 4B al zijn geïnstalleerd). Ongeveer 28 GB in volledige precisie op een Mac.
- **Videogeheugen:** ongeveer 12,5 GB tijdens het tekenen, dus een kaart van 16 GB. Een kleinere kaart lagert een deel
  uit, wat veel trager is.
- **Tijd:** met de turbo-toevoeging ongeveer even lang als FLUX 3. Zonder tekent FIBO met zijn eigen instellingen,
  ongeveer acht keer zo lang.
- **De hoes:** getekend door FIBO heeft de rand om de foto geen dunne donkere lijn; FIBO tekende die als dikke balken
  en een kader om de titel.
- **Engine:** alleen de ComfyUI-engine.

1. **Het model,** van [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), zonder aanmelden, in de map
   `diffusion_models`: `fibo2_dev_int8_convrot.safetensors` (8,4 GB, de gebruikelijke keuze op een NVIDIA-kaart) of
   `fibo2_dev_bf16.safetensors` (16,5 GB, volle precisie, voor een Mac).
2. **De turbo-toevoeging,** van dezelfde pagina, in de map `loras`:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). Het is geen stijl-LoRA en wordt niet als zodanig aangeboden.
3. **De tekstencoder,** als FLUX 3 niet geïnstalleerd is: `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB) of
   `qwen3vl_4b_bf16.safetensors` (8,9 GB, voor een Mac), van dezelfde pagina, in de map `text_encoders`.
4. **Laat de app ze zien, en kies het:** start Yeufonic opnieuw (met Docker `docker compose restart app`) en zet dan
   **Take-afbeeldingen: model** in de Instellingen op *FIBO 2.0*. De notitie bij de afbeelding in de editor zegt
   *drawn by FIBO 2.0 on this PC*.

**Om met een externe LLM te tekenen,** open je Instellingen en zet je **LLM voor het schrijven van songteksten & stijltags** op de
[externe LLM](#external-llm), met zijn **API-URL**, **API-sleutel** en **model**, zoals voor teksten. De provider moet een
afbeeldingsmodel hebben: Gemini heeft er een (`gemini-3.1-flash-image` wordt gebruikt tenzij je een ander noemt), en aan een OpenAI-compatibele provider
wordt `gpt-image-1` gevraagd. De app vraagt de provider op de achtergrond om zijn lijst met modellen,
bij het opstarten, als deze instellingen veranderen en om de paar uur, en tekent daar alleen als de lijst
het afbeeldingsmodel heeft.

Zonder een van beide zegt **Take-afbeeldingen** in Instellingen **Geen afbeeldingen: de standaardachtergrond**, met een regel over hoe je ze
krijgt, en de keuze om ze te maken is niet te kiezen.
Stel een van beide in en ze gaan aan: vanaf dan worden er afbeeldingen gemaakt voor de takes die je maakt.

#### De afbeeldingen beheren in Instellingen {#managing-pictures-in-settings}

| Instelling | Doet |
|---|---|
| **Take-afbeeldingen** | *Maak er een voor elke nieuwe take* (de standaard als iets kan tekenen), of *Alleen op verzoek*, waarbij een take de standaardachtergrond houdt tot je er een maakt via zijn vierkantje of de knop Afbeelding in de editor. De instellingen hieronder vormen een afbeelding die op een van beide manieren is gemaakt. Staat op *Geen afbeeldingen* zolang niets hier kan tekenen. |
| **Take-afbeeldingen: getekend door** | *Deze pc als klein geïnstalleerd is, anders de externe LLM* (standaard), *Deze pc (het model hieronder)* of *Het afbeeldingsmodel van de externe LLM*. Welke klein op deze pc tekent (FLUX.2 klein 4B of 9B, of FLUX 3 klein) kies je bij **model**. FIBO 2.0 wordt daar ook gekozen. |
| **Take-afbeeldingen: model** | *FLUX.2 klein 4B* (standaard), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, of *9B waar zijn bestanden geïnstalleerd zijn, anders 4B*. Alleen voor afbeeldingen getekend op deze pc. De 9B en FLUX 3 worden nooit voor je geïnstalleerd; *FIBO 2.0* is een optionele installatiekeuze (alleen voor niet-commercieel gebruik): zie [FLUX.2 klein 9B en FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) hierboven. Als de gevraagde er niet is, tekent een andere, en Instellingen zegt welke. |
| **Take-afbeeldingen: beschreven door** | wie de afbeeldingsprompt schrijft, uit de titel van de take, de kunststijl hieronder, zijn stijl en zijn tekst (tot 50 regels). *Lokale Gemma als die geïnstalleerd is, anders de take zelf* (standaard), wie er ook tekent. *Lokale Gemma*: geschreven op deze pc; heeft de optie Tekstconcepten nodig. *Uit de take zelf*: geen LLM; een beschrijving gemaakt uit de titel, stijl en eerste woorden van de take, de snelste, en er wordt niets verstuurd. Of de *externe LLM*, één verzoek per afbeelding; als die niet beschikbaar is, of je voor de sessie naar lokale LLM's overschakelt, schrijft Gemma ze in plaats daarvan als die geïnstalleerd is. |
| **Take-afbeeldingen: kunststijl** | hoe de afbeelding eruit moet zien, gegeven aan de LLM die de afbeeldingsprompt schrijft (gedimd als de take zichzelf beschrijft). Standaard een abstract, surrealistisch ontwerp in de stijl van hoezen uit de jaren zeventig en tachtig, zonder tekst of mensen. Wanneer je een eigen kunststijl invult, worden de ingebouwde Hipgnosis-instructies en vinyl-ringslijtage weggelaten zodat jouw stijl het hele beeld bepaalt. Leeggemaakt gaat het terug naar de standaard. |
| **Take-afbeeldingen: je eigen prompt** | woorden voor de afbeeldingsprompt van elke afbeelding, zoals *salt marsh, overcast*, tot 512 tekens. Leeg (standaard): geen. |
| **Take-afbeeldingen: hoe je eigen prompt wordt gebruikt** | hoe **je eigen prompt** wordt gebruikt: *Gecombineerd* (standaard, vóór de LLM-prompt geplaatst) of *Direct tekenen* (letterlijk rechtstreeks naar het afbeeldingsmodel gestuurd, zonder LLM, kunststijl en slijtage). |
| **Take-afbeeldingen: songtitel op de afbeelding** | *Nee* (standaard) of *Ja*: de titel van het nummer wordt vet op de hoes gezet, in hoofd- of kleine letters, zoals je hem typte, ook als het de naam van een artiest is (de afbeelding zelf wordt nog steeds zonder beschreven). Meestal wordt de afbeelding omlijst door een dunne donkere lijn binnen een gebroken witte rand, zoals op veel hoezen uit de jaren zeventig, met de titel gecentreerd in een bredere band boven of onder. Ongeveer één op de vijf heeft geen rand: de titel staat op de afbeelding, in een hoek of gecentreerd boven of onder, in een gedempte kleur uit de afbeelding, en de LLM wordt gevraagd dat deel van de afbeelding er vrij voor te houden. Dit wordt allemaal per afbeelding willekeurig gekozen. FLUX.2 klein kan hem met een tikfout schrijven. Alleen als een LLM de afbeeldingsprompt schrijft. |
| **Take-afbeeldingen: beeldmodel** | welk van de modellen van de provider tekent. Alleen voor afbeeldingen getekend door de externe LLM (kies die bij **Getekend door**; anders gedimd), en leeg voor het gewone model van de provider, wat bijna altijd is wat je wilt. |

Dus met FLUX.2 klein geïnstalleerd en de instellingen zoals ze komen, worden afbeeldingen helemaal op deze pc gemaakt, ook
als de externe LLM je teksten schrijft: Gemma schrijft elke afbeeldingsprompt waar de Tekstconcepten geïnstalleerd zijn, en
zonder wordt de beschrijving uit de take zelf gemaakt, zonder LLM, wat geen tijd kost. Kies *Het afbeeldingsmodel van de
externe LLM* om de provider ze te laten tekenen, of zet **beschreven door** op *Uit de take zelf* voor de
snelste afbeeldingen, of op *Externe LLM* (één verzoek per afbeelding).

#### De afbeelding van een take in de editor {#a-take-s-picture-in-the-editor}

Het pictogram **Afbeelding** in de bovenste rij van het editorvenster, naast de andere knoppen van de take, toont de afbeelding met twee keuzes:

- **Een nieuwe afbeelding maken** maakt hem opnieuw op de achtergrond.
  - **Een nieuwe afbeelding maken met een nieuwe prompt**, hier ernaast, onder de hele afbeelding, in het afbeeldingsmenu van de visualizer en op een kaart zonder afbeelding, staat standaard op **Deze prompt direct tekenen** (letterlijk rechtstreeks naar het afbeeldingsmodel gestuurd, zonder LLM, kunststijl en instellingenprompt), met een schakelaar naar **Gebruiken als kunststijl** (vervangt *Take-afbeeldingen: kunststijl* uit Instellingen voor alleen deze afbeelding, terwijl Instellingen ongewijzigd blijven).
- **De standaardachtergrond gebruiken** haalt hem voorgoed weg: voor die take wordt geen afbeelding meer gemaakt, tenzij je erom vraagt. De afbeelding die hij had, blijft bij de eerdere hoezen van de take, zodat je hem terug kunt halen.

Klik daar op de afbeelding om hem helemaal te zien, zo groot als het venster toestaat; een klik ergens of Escape legt hem weg en laat de editor zoals hij was. De hele afbeelding heeft dezelfde twee keuzes eronder: kies daar **Een nieuwe afbeelding maken** en de afbeelding blijft staan terwijl de nieuwe gemaakt wordt, met wat er gebeurt tussen de knoppen, en wisselt dan naar de nieuwe als die klaar is.

Op de kaart van een take toont het vierkantje linksboven de afbeelding als je erop wijst. Een take zonder afbeelding biedt daar in plaats daarvan **Een nieuwe afbeelding maken** aan, waar deze pc afbeeldingen kan maken.

#### De artworkstudio {#the-artwork-studio}

De artworkstudio vormt de afbeelding van één take: waaruit de afbeelding getekend wordt, tekst erover, wie hem tekent, en de eerdere afbeeldingen van de take. Open hem met **A** op een gekozen take, met **Artworkstudio (A)** in het Afbeelding-menu van de editor, of met **Verfijnen (A)** onder de afbeelding van een kaart. **A**, Escape, × of een klik ernaast sluit hem. Heb je tekst op de hoes gezet en niet bewaard, dan vraagt hij het eerst. Escape in een tekstvak verlaat alleen het vak.

De afbeelding vult het midden van het venster. Klik erop om hem helemaal te zien; zolang er onbewaarde tekst op staat, toont het volledige beeld hem zoals de studio hem toont. Het label naast de naam van de take zegt hoe het met de hoes staat: **Klaar** zoals gemaakt of geüpload, **Bewerkt** met bewaarde tekst erop, **Geërfd** van de take waar hij in zit, **Standaard** voor de standaardachtergrond, **Leeg** als er nog geen is. Bovenaan maakt **Uploaden** een afbeeldingsbestand de hoes, bewaart **Downloaden** de hoes zoals je hem ziet als PNG, en haalt **Standaardachtergrond** de afbeelding van de take.

Het tabblad **Prompt** zegt waaruit de afbeelding getekend wordt, op een van twee manieren:

- **Begeleid** bouwt de prompt voor je:
  - **Standaard Hipgnosis-stijl** tekent in de platenhoesstijl van de app, of in je eigen als Instellingen er een heeft (het tabblad toont welke). Zet hem uit om **Je eigen kunststijl** te typen, of laat dat leeg en de afbeelding volgt alleen het nummer.
  - **Laat de titel het beeld inspireren**, **Stijl van het nummer meenemen** en **Songtekst meenemen** kiezen waaruit de beschrijving gemaakt wordt.
  - **Extra visuele aanwijzingen** voegt eigen details toe: een palet, een camerahoek, voorwerpen.
  - **Prompt opstellen om te bekijken en te bewerken** schrijft de prompt zonder te tekenen en zet hem in Direct, om hem te veranderen voordat je tekent.
- **Direct** stuurt je prompt naar het beeldmodel zoals je hem schreef. **Opstellen uit take** schrijft er een om mee te beginnen, **Laatste laden** haalt de prompt van de huidige afbeelding terug, en **Wissen** maakt het vak leeg. Elk ervan kan ongedaan worden gemaakt.

Onder beide vraagt **Belettering door het beeldmodel** het model een titel in de afbeelding te tekenen, waar je kiest, met de woorden die je geeft. Het model tekent de letters, dus ze kunnen verkeerd gespeld uitvallen: gebruik voor exacte woorden het tabblad Tekst. **Hoesslijtage** geeft de afbeelding de look van een versleten platenhoes. Begeleid heeft ook **Auto**, versleten als het nummer klinkt als een oude plaat; Direct heeft alleen Uit en Aan, omdat je prompt gebruikt wordt zoals geschreven.

Het tabblad **Tekst** legt tekst over de afbeelding zonder hem opnieuw te tekenen. De tabbladen houden de **Titel** en de regel **Artiest**, en **+** voegt meer regels toe; geef elk een lettertype, grootte, spatiëring, kleur, schaduw, omlijning en achtergrond. **Snelle opmaken** zetten beide regels voor je neer (Klassiek, Hoesband, Minimaal; Wissen haalt de tekst weg), elk kan ongedaan worden gemaakt, en een opmaak waar je naar terugkeert is zoals je hem achterliet. Een lege regel Titel of Artiest biedt de titel van de take of de laatst getypte artiest aan; klik erin om hem te gebruiken en pas hem daar aan. Sleep de tekst over de afbeelding, of kies een van negen ankerpunten. **Hoesrand** lijst de afbeelding in met een gebroken witte jaren-70-hoes of een donkere galerijlijst. Boven de afbeelding wisselen **Met tekst** en **Schoon beeld** tussen de twee. Elke wijziging komt meteen op de hoes; het schone beeld en de opmaak blijven bewaard, zodat de tekst weer veranderd of met **Terug naar het schone beeld** weggehaald kan worden. Op een take zonder afbeelding blijft de tekst bewaard als opmaak en komt die op de afbeelding zodra er een gemaakt of geüpload wordt. Onder **Schoon beeld** slaat **Downloaden** de afbeelding zonder tekst op. **Gebruiken voor andere takes…** zet deze tekst op de aangevinkte andere takes in de ruimte, elk met een eigen titel. Takes die niet zijn aangevinkt verliezen hun tekst, na een vraag; **Alle** en **Geen** vinken alles aan of uit.

Een nieuwe afbeelding krijgt de tekst die je in de studio had; wis hem in het tabblad Tekst als de afbeelding zonder tekst moet blijven.

Het tabblad **Model** kiest wie de prompt schrijft en wie tekent, voor deze afbeelding: **Promptschrijver (LLM)**, **Beeldgenerator**, het lokale tekenmodel of het externe beeldmodel, en een **Seed**. Een seed die je typt, geldt voor elke afbeelding tot je hem wist: dezelfde prompt geeft dan dezelfde afbeelding, waar de regel onder **Artwork maken** je aan herinnert. **Laatste** zet de seed van de huidige afbeelding terug. **Effen witte rand bijsnijden** haalt gelijkmatige witte marges van een uitsnede. **Maak dit de standaard voor elke take** bewaart de promptschrijver, beeldgenerator en modellen in Instellingen.

**Artwork maken** tekent met dit alles een nieuwe afbeelding. Kan niets tekenen, dan zegt de regel eronder waarom.

**Eerdere hoezen** onderaan bevat de eerdere afbeeldingen van de take, de nieuwste eerst. Wijs er een aan om hem groter te zien, en klik erop om hem weer de hoes te maken: de hoes die hij vervangt, komt bij de andere, met bewaarde tekst nog bewerkbaar. De × verwijdert er een, met een paar seconden om het ongedaan te maken. Er worden er tot twaalf bewaard; daarboven gaat de oudste weg. Een nieuwe afbeelding, een upload, een teruggezette hoes en **Standaardachtergrond** houden allemaal hier de hoes die ze vervangen.

### Takes vergelijken {#comparing-takes}

Vink twee tot zes takes aan en druk op **Vergelijken** (dat verschijnt naast Alles selecteren zodra er twee aangevinkt zijn, en wacht op takes die nog renderen). De takes stapelen in één venster op een gedeelde positie:

- Druk op **1** tot **6**, of klik er een aan, om te wisselen: hij gaat verder vanaf hetzelfde moment in het nummer, spelend of gepauzeerd.
- De **spatiebalk** speelt en pauzeert, en de pijlen verspringen 5 seconden.
- De ster markeert de take die je het liefst hebt.
- **Luidheid gelijktrekken** zet de luidere takes zachter, tot het niveau van de zachtste, omdat een luidere take vaak beter lijkt te klinken.
- **Namen verbergen** schudt de takes en noemt ze Take A, B, C voor een blinde luistertest.
- Elke take wordt helemaal geladen voordat **Afspelen** klaar is, dus een wissel is direct, zonder gat.

### De speler {#the-player}

De spelersbalk blijft onderaan het scherm zichtbaar in de bibliotheek, afspeellijsten, de editor en Jam — het openen of sluiten van de editor of Jam stopt het afspelen nooit. Klik of sleep in de golfvorm om te zoeken. Vorige en volgende lopen door de kaarten in de getoonde volgorde (of door de passes in de rolgeschiedenis wanneer Jam open is).

**Afspelen tijdens het renderen.** Een nieuw nummer, of een Jam-ronde, begint te spelen terwijl de rest nog wordt gemaakt, zodat je kunt stoppen wat je niet bevalt zonder erop te wachten. Speelt er al iets anders, dan gaat dat door, en wacht het nieuwe nummer met **Afspelen** op zijn kaart. Je kunt springen in het deel dat er al is, en de lengte is een schatting (~) tot het klaar is. Je zet het uit in **Instellingen**, onder **Audio, takes & stems**. Een opgenomen stem en vocale harmonie komen er pas aan het eind bij, dus die hoor je zodra het nummer klaar is.

**Spring naar wat speelt.** Klikken op de titellink linksonder brengt je altijd direct naar de spelende take in zijn ruimte (en sluit de editor of Jam als die open staan) — of opent opnieuw de Jam-pagina waar een spelende Jam-pass is gemaakt. Tijdens het afspelen pulseert de link zachtjes om te laten zien dat je erop kunt klikken.

**Een stuk herhalen.** Druk op **A–B** aan het begin van een stuk, zoals een refrein, en nog eens aan het eind: het stuk wordt gearceerd in de golfvorm en speelt rond en rond. Druk nog één keer op **A–B** om het los te laten. Een andere take begint zonder ingesteld stuk.

**C, J en A.** Zodra een take gekozen is, staan **C**, **J** en **A** linksonder naast **?**, **M** en **V**: **C** zet een live beat-getrackte woodblock-klik over het afspelen aan of uit (volgt de echte beattiming van de audio op de CPU, met **Volume van kliktrack** van 20% tot 200% bij Instellingen onder Audio, takes & stems), **J** opent de take in Jam en **A** in zijn artworkstudio, zoals de toetsen. **C** licht op zolang de klik aan staat, **J** als de take Jam-passes heeft, **A** als hij een afbeelding heeft.

**Hoe de klik klinkt.** Elke klik klinkt hetzelfde. **Accenten in de kliktrack**, in dezelfde groep Instellingen, geeft de eerste tel van elke maat een hogere klik; de maten worden gevonden zonder de maatsoort te kennen, dus ze kunnen op de verkeerde plek vallen. **Klikken per tel** op twee voegt halverwege elk paar tellen een klik toe, voor een langzaam nummer of een beat die op halve snelheid is gevonden. Beide gelden ook voor een opgeslagen kliktrack.

**Het einde uitfaden.** Stopt een take abrupt, druk dan op de fadeknop helemaal rechts in de speler: de take fadet uit over zijn laatste seconden, zo lang als ingesteld bij Instellingen → Audio, takes en stems (**Lengte van de eindfade**). Er opent een klein venster om de lengte te wijzigen, of vink **Uitfaden** uit om hem uit te zetten. Elke take houdt zijn eigen. Er wordt niets in de audio van de take geschreven: je hoort de fade tijdens het afspelen, en een bestand opgeslagen als FLAC, WAV, MP3, video of voor een DAW heeft hem.

| Toets | Doet |
|---|---|
| Spatie | afspelen of pauzeren |
| Links, Rechts | vijf seconden terug of vooruit |
| Shift+Links, Shift+Rechts | de vorige of volgende take; in de weergave Afspeellijsten, het vorige of volgende nummer van de lijst |
| Omhoog, Omlaag | volume |

Mediatoetsen van het systeem werken ook. De eigen toetsen van de take staan bij [Sneltoetsen](#hot-keys).

### De audiovisualizer en de gesynchroniseerde tekst {#the-audio-visualizer-and-synced-lyrics}

Klik op **Visualizer** in de transportbalk (of **V**) om het visualizerpodium schermvullend te openen.

Het podium toont realtime audiovisualisaties die met het afspelen zijn gesynchroniseerd:

- **Visualizermodi:** kies uit twaalf visualizers in de bovenbalk:
  - *Yeufonic:* het logo zelf, ademend — de tegel gloeit met de bas en zwelt aan met de beat, elke arm van de stemvork is een meter met zijn helft van het spectrum, en de groene stip licht op met de beat.
  - *Golflint:* twee zwevende harmonische linten die op het geluid reageren.
  - *Noorderlicht:* golvende gordijnen van etherisch poollicht die op midden en hoog reageren.
  - *Kosmische nevel:* een sterrenveld en een nevel van interstellaire deeltjes die draait en meepulseert op de maat.
  - *Caleidoscoop:* radiale geometrische symmetrieën die met het tempo pulseren.
  - *Neonraster:* een retrofuturistisch synthwave-draadmodelvlak in perspectief dat golft met de baslijnen.
  - *Vloeibare vervorming:* een vloeibaar oppervlak dat door harmonische golven wordt vervormd.
  - *Deeltjeszwerm:* zwaartekrachtige deeltjeswolken die uiteenspatten op slagwerkaccenten.
  - *Hifi-spectrumbalken:* een spectrumanalyzer met meerdere banden en zwevende, vallende pieken.
  - *Hoes:* de afbeelding van de take, groot, met de titel eronder, op een vervaagde kopie van zichzelf die met de muziek meebeweegt. Een take zonder afbeelding toont de Yeufonic-scène tot er een is gemaakt.
  - *Video:* de [muziekvideo](#music-videos) van de take, als die er een heeft. Een balk eronder laat zien hoe ver hij is; klik erop om erheen te springen.
  - *Geen:* alleen de afbeelding van de take, stilstaand, op een donkere ondergrond, of het Yeufonic-teken als die er geen heeft. Er beweegt niets: voor een computer die de andere scènes niet bijhoudt.
- **Achter de scènes:** de scènes Hoes, Yeufonic, Mandala, Raster, Vloeibaar en Balken spelen over de afbeelding van de take, die zachtjes met de muziek meebeweegt, als de take er een heeft. Erbovenop kan ook iets bewegen, in de kleuren van de afbeelding: *Ademen* (alleen de afbeelding), *Lichtstralen* die vanuit het midden draaien, *Rimpelingen* die met de beat worden uitgezonden, *Kleurdrift*, *Diepte* (meer kopieën van de afbeelding die tegen elkaar in draaien) of een *Spectrale halo*. Elke scène begint met zijn eigen (kleurdrift achter Hoes, de halo achter Mandala, stralen achter Raster, rimpelingen achter Vloeibaar, alleen de afbeelding achter Yeufonic en Balken); druk op **B** om ze door te lopen, en de scène onthoudt je keuze.
- **De golfvorm:** onder de scènes Yeufonic en Hoes laat de golfvorm van de take zien hoeveel van het nummer al gespeeld is; klik erop om erheen te springen.
- **Hoes en vinyldynamiek:** toont de hoes van de take in Hipgnosis-stijl in een interactieve 3D-hoes die kantelt en draait met de aanwijzer. Een realistische vinylplaat draait op 33⅓ toeren en schuift uit de hoes op basslagen, met een holografische glans en schokgolfringen die op het ritme reageren. Wissel van modus met de knop **Hoes**: *Hoes*, *Aura* (vervaagde achtergrond) of *Uit*.
- **Een nieuwe afbeelding:** klikken op de afbeeldingsknop rechtsboven opent in elke scène een menu met dezelfde drie keuzes als in de volledige weergave (**Een nieuwe afbeelding maken**, **Een nieuwe afbeelding maken met een nieuwe prompt** en **De standaardachtergrond gebruiken**). Het toont live status tijdens het genereren, pulseert tot de nieuwe afbeelding het overneemt, werkt op volledig scherm en wist de hoes direct bij het terugzetten op de standaardachtergrond.
- **Tekst op het scherm:** druk op **Shift+L** of klik op **Tekst** om het losse, scrollbare tekstpaneel te tonen of te verbergen. Sleep het aan de balk bovenaan uit de weg; het blijft waar je het neerzet, en dubbelklikken op de balk zet het terug.
- **Lint van de minispeler:** zolang de volledige visualizer dicht is, speelt een reactieve minivisualizer met dubbele golf in de onderste transportbalk. Zet hem aan of uit in **Instellingen → Weergave**.
- **Masteringrack in de visualizer:** druk op elk moment op **M** in de visualizer om het masteringrack over het podium te openen of te sluiten; **Escape** sluit eerst het rack voordat de visualizer wordt gesloten.
- **Karaoke-visualizer en gesynchroniseerd tekstpaneel:** kies **Karaoke** in de bovenste balk voor een 3-regelig meezingpodium met vloeiende fade-in en fade-out van de actieve regel, een voortgangsbalk en een 4-punts aftelling. Werkt zowel op karaokebegeleiding als op gewone gezongen nummers en covers. Klik op **Synchroniseren met audio** in de balk rechtsboven (of op de balk **Songtekst** van de pagina **Bewerken**) om tekst in meer dan 1.130 talen direct op de zanggolfvorm uit te lijnen (waarbij eerst toestemming wordt gevraagd voordat het 1,2 GB grote MMS-FA-model wordt gedownload als het nog niet is geïnstalleerd); als een take tekst en een partituur heeft maar nog geen gesynchroniseerde tijden, lijnt een directe knop **Tekst koppelen** ze op de achtergrond uit. Wanneer er een gidszang beschikbaar is (van een uit stems gepromoveerde karaoketake, bij het beluisteren van een `instruments`-stem of van de bronzang van een karaokecover), verschijnt er rechtsboven een schakelaar **Gidszang** met een mengpaneel-balansfader bij aanwijzen (standaard 33%, dubbelklik om te resetten) om de oorspronkelijke zang als meezinghouvast bij te mengen. In de andere scènes licht het zwevende **Tekst**-paneel de gezongen regel eveneens automatisch op en scrolt mee.

### Afspeellijsten en favorieten {#playlists-liked-songs}

Klik op **Afspeellijsten** in de bovenbalk om naar de weergave Afspeellijsten te gaan.

- **Opmaak in twee kolommen:** de linkerkolom toont je afspeellijsten naast de vastgezette systeemlijsten **Leuk gevonden** en, zodra muziekvideo’s zijn ingesteld, **Video's**, met het totale aantal nummers. De hoofdkolom toont de kop van de actieve lijst (hoes in hoge resolutie, titel, beschrijving, totaal aantal nummers en duur) en de tabel met tracks.
- **Favorieten automatisch bijhouden:** elke take met een ster in de bibliotheek, in welke ruimte ook, verschijnt automatisch in de favorietenlijst. De ster weghalen haalt hem eruit.
- **Video's:** elke take met een [muziekvideo](#music-videos) staat in de afspeellijst **Video's**, die de video’s zelf afspeelt. Sleep aan de rand van het beeld om het groter of kleiner te maken, en druk op **V** om op hetzelfde moment verder te kijken in de visualizer.
- **Toevoegen aan een afspeellijst:** druk op **P** of klik op het pictogram **Afspeellijst** op een kaart om de lijstkiezer te openen, lidmaatschap van lijsten aan of uit te vinken, of een nieuwe te maken. **Escape** sluit de kiezer.
- **Interactief sorteren en zoeken:** klik op een kolomkop (**Titel**, **Duur** of **Toegevoegd**) om te sorteren met een richtingsaanduiding en de volgorde met één klik om te keren, en filter tracks met het zoekvak naast **Willekeurig**.
- **Naar de ruimte in de bibliotheek:** klik op de titel van een nummer in de tracktabel om meteen naar de weergave Bibliotheek te gaan, de ruimte te openen waar die take woont en zijn kaart te markeren.
- **Sneltoetsen in afspeellijsten:** de eigen sneltoetsen van takes worden in de weergave Afspeellijsten genegeerd om onbedoelde wijzigingen te voorkomen, behalve **M** (masteringrack), dat werkt op de spelende of geladen track, naast de gewone transportknoppen (**Spatie**, pijltjes, **?** en **L**).
- **Doorlopend en willekeurig afspelen:** klik op **Afspelen** in de kop van de lijst om vanaf track 1 te luisteren, of op **Willekeurig** voor een willekeurige volgorde. Het afspelen gaat automatisch door naar de volgende track van de lijst als elk nummer afloopt.

### Desktopvensters {#desktop-windows}

Elke editor, studio en hulpprogramma-dialoog (Editor, Partituureditor, Jam, Artworkstudio, Verfijnen, Recorder, Masteringrack, Custom Theme Builder, Systeemlogs, Instellingen, Opslag en meer) gedraagt zich als een zwevend desktopvenster boven de vaste spelerbalk:

- **Verplaatsen en formaat wijzigen:** sleep elk venster aan de gemarkeerde bovenste titelbalk, of wijzig het formaat vanaf een van de acht randen en hoeken. Werkruimtes met meerdere kolommen herschikken zich automatisch wanneer ze smaller worden gemaakt.
- **Vastklikken en maximaliseren:** sleep een venster naar de linker- of rechterrand van het scherm om het op halve breedte vast te klikken, sleep het naar de bovenrand (of dubbelklik op de titelbalk) om het boven de speler te maximaliseren, en sleep een gemaximaliseerd of vastgeklikt venster weg om het vorige formaat te herstellen.
- **Uniforme vensterknoppen:** elk venster heeft drie ronde knoppen in de rechterbovenhoek: **Minimaliseren** (amberkleurige `-`), **Maximaliseren / Herstellen** (groene `□`) en **Sluiten** (rode `×`). Zodra een venster is verplaatst of van formaat veranderd, verschijnt ernaast een klein **Reset**-pictogram om de standaardpositie te herstellen; posities en formaten worden automatisch onthouden in de browseropslag.
- **Schakelen tussen meerdere vensters:** meerdere vensters (zoals **Verfijnen** en het **Masteringrack**, of de **Editor** en **Partituureditor**) kunnen tegelijk open blijven staan. Overal in een venster klikken haalt het naar voren, en direct boven de speler verschijnt een links uitgelijnde vensterbalk zodra twee of meer vensters open zijn of er een venster geminimaliseerd is (klik op een tab op de achtergrond of een geminimaliseerde tab om die naar voren te halen, of klik op de actieve tab om hem te minimaliseren). Drukken op **M**, **R**, **J**, **A** of **L** (of klikken op de bijbehorende knop in de spelerbalk) haalt een al geopend achtergrondvenster eerst naar voren en sluit het pas bij een tweede druk wanneer het op de voorgrond staat.

### Sneltoetsen {#hot-keys}

Op de hoofdpagina werken losse toetsen op de **gekozen take**: die in het linkerpaneel. Klik op zijn kaart om
hem te kiezen. Elke toets doet wat zijn knop doet, dus een toets die zou verwijderen vraagt eerst, en een take
die niet kan wat een toets vraagt (Variaties bij een take zonder partituur, bijvoorbeeld) laat een regel achter in de
statusbalk die zegt waarom.

| Toets | Doet |
|---|---|
| Spatie | afspelen of pauzeren |
| Links, Rechts | vijf seconden terug of vooruit |
| Shift+Links, Shift+Rechts | de vorige of volgende take; in de weergave Afspeellijsten, het vorige of volgende nummer van de lijst |
| Omhoog, Omlaag | volume |
| M | het masteringrack van de take openen (werkt in de bibliotheek, afspeellijsten, de editor, Jam en de visualizer); nog eens om het te sluiten |
| E | de take in de editor openen |
| J | de take in Jam openen |
| R | de take in Verfijnen openen (haalt Verfijnen naar voren als het achter een ander venster openstaat, of sluit het wanneer het op de voorgrond staat) |
| A | de artworkstudio van de take openen; nogmaals om te sluiten |
| I | de details van de take: alles waarmee hij gemaakt is, in woorden, met **Kopiëren** |
| N | de take normaliseren, of dat ongedaan maken als hij genormaliseerd is |
| V | de visualizer openen of sluiten |
| Shift+V | Variaties |
| T | Meer proberen |
| S | de take een ster geven of die weghalen |
| P | de take aan een afspeellijst toevoegen |
| D | de take verwijderen, na een vraag, zoals zijn prullenbak |
| L | de logs; nogmaals om ze te sluiten |
| Shift+L | de tekst in de visualizer |
| B | in de visualizer, wat er achter een scène beweegt over de afbeelding van de take |
| F | schermvullend |
| ? | de sneltoetsen tonen of verbergen; nog eens om te sluiten |
| Escape | het voorste venster sluiten: het masteringrack (ook boven de visualizer of de editor), de visualizer, de logs, daarna de editor of een ander venster |

Lettertoetsen doen niets terwijl je in een vak typt, terwijl er een venster voor open is, of met Ctrl,
Alt of de Windows- of Command-toets ingedrukt, zodat de eigen sneltoetsen van de browser (Ctrl+L, Ctrl+S en de rest)
blijven werken. De tooltip van een knop noemt zijn toets, zoals bij **Variaties (Shift+V)**. Druk op elk moment op **?** om de lijst met sneltoetsen te zien.

Zowel de editor als Jam delen de vaste onderste speler: **Spatie**, de pijltjestoetsen, **M** (Masteringrack, werkt ook in de visualizer), **F** (volledig scherm), **V** (visualizer), **L** (logboeken) en **?** (sneltoetsen) werken daar (ook met het masteringrack open), terwijl andere take-specifieke lettertoetsen alleen op de hoofdpagina werken en typen in een invoervak ongemoeid blijft. In Jam stappen **Shift+Links / Shift+Rechts** door passes in de rolgeschiedenis. Met **Sync** aan springen **0** en **1-9** naar de Seed en Ronde #1-#9, **Shift+0-9** naar Ronde #10-#19. De pianorol heeft zijn eigen toetsen: zie [De pianorol](#the-piano-roll).

---

## Instellingen {#settings}

Klik op **Yeufonic** linksboven. Instellingen worden op de server bewaard, dus ze volgen je naar elke
browser en overleven een herbouw: het audioformaat voor stems en voor het bewaren van een take, het
scheidingsmodel, waar stems worden geschreven, of trainingscheckpoints worden bewaard, en hoe wordt
gecontroleerd dat instrumentale nummers niet zingen.

### Opslag {#storage}

**Instellingen → Opslag** laat zien waar de schijfruimte van Yeufonic heen gaat en laat je een deel terugwinnen. Een corpus
trainen laat veel bestanden achter die niet meer nodig zijn: kopieën gemaakt voor de engine terwijl de nummers werden geanalyseerd,
de trainingsset (elk nummer herschreven als verliesvrije FLAC, groter dan het origineel), en de checkpoints
die onderweg zijn bewaard. Het venster toont elk met zijn grootte, **wat het is** en **wat het kost om
het weg te halen**, en haalt alleen weg wat je aanvinkt, na een laatste bevestiging. **Die aanvinken die niets kosten** vinkt
de kopieën aan die gewoon opnieuw worden gemaakt als ze nodig zijn.

Nummers die vanaf nu worden geanalyseerd bewaren hun afgescheiden stem als FLAC, dezelfde audio in ongeveer de helft van de ruimte. Het
venster kan **de WAV-stemmen die je al hebt omzetten**: elk wordt omgezet, gecontroleerd op een decodering naar precies dezelfde
audio, en pas dan wordt de WAV weggehaald. Het draait op de achtergrond en kan worden gestopt.

Trainingscheckpoints verdienen een tweede blik voordat ze weggaan: elk is een item in de lijst met stijl-LoRA's dat je
kunt kiezen voor nieuwe takes, dus de checkpoints van een corpus weghalen haalt die items voorgoed uit de lijst. Zijn
afgeronde LoRA blijft en blijft werken. De trainingsset van een corpus is anders: die weghalen laat de LoRA en zijn
checkpoints in de lijst staan, en alleen dat corpus opnieuw trainen heeft hem nodig.

**Muziekvideo's** toont elke video van elke take, de grootste eerst, met de grootte van de video en van de shots. Vink aan wat je wilt, of druk op **Die niet in gebruik zijn aanvinken**, en dan op **De video's verwijderen**, of op **Hun shots verwijderen** om de video’s zelf te houden. Een video speelt ook zonder zijn shots, maar die zijn dan niet meer een voor een te veranderen. Een voltooide video verdwijnt alleen als je hem verwijdert. De lijst erboven biedt de shots van alle voltooide video’s in één keer aan, wat onvoltooide hebben achtergelaten, en afbeeldingen die voor scènes zijn getekend en die geen take meer gebruikt.

Je takes, nummers, afgeronde LoRA's en modellen verschijnen nooit om weg te halen. De bewaarde zang- en begeleidingshelften van vóór de mix van takes met een opgenomen stem (gebruikt door de Zang-bus van het masteringrack) kunnen hier worden teruggewonnen zonder gevolgen voor je opgeslagen takes of exports met vocale harmonie. Alles wat bij een corpus hoort dat
wordt getraind, geëxporteerd of geanalyseerd wordt gedimd getoond en kan niet worden aangeraakt tot het klaar is.

Daaronder kiest **Automatisch opruimen** wat Yeufonic voor je weghaalt: de werkkopieën van elk nummer
als zijn analyse klaar is (standaard aan), de trainingsset als een LoRA is getraind (standaard uit; het corpus
heeft dan nog een **Exporteren** nodig voordat het opnieuw kan trainen), en de trainingscheckpoints (standaard bewaard).

De images en de buildcache van Docker staan buiten Yeufonic en worden hier niet behandeld; `docker system df` toont ze.

### Het YuE2-model {#the-yue2-model}

YuE2 komt in twee maten, en een installatie heeft er een: **volle kwaliteit**, die we aanraden, of **weinig
geheugen**, een kleinere kopie voor grafische kaarten met weinig videogeheugen. **Over**, in hetzelfde menu,
zegt welke je hebt. Je kiest hem bij het installeren van Yeufonic, niet hier:

- **Op Windows** voer je het installatieprogramma opnieuw uit. Zijn componentenpagina biedt beide maten en vinkt
  de al gedownloade aan. Wisselen downloadt de andere de eerste keer en houdt beide, dus teruggaan
  downloadt niets.
- **Met Docker** downloadt `sh scripts/fetch-models.sh` volle kwaliteit en
  `sh scripts/fetch-models.sh --int8` de versie voor weinig geheugen. Met beide bestanden in `models/checkpoints` gebruikt de
  app volle kwaliteit, tenzij `YUE2_CHECKPOINT=int8` in `.env` staat.
- **Op Linux (native, zonder Docker)** voer je `yeufonic setup` opnieuw uit (of `yeufonic setup --int8` / `--bf16`, of `--cpp-model bf16` met yue2.cpp).

Probeer de versie voor weinig geheugen als renders erg traag zijn of de engine zonder GPU-geheugen raakt. Een LoRA trainen werkt
met beide modelmaten. De instelling **Training met het model voor weinig geheugen (int8)** kiest welke: uit traint met
het model van volle kwaliteit; aan gebruikt het model waarmee de app rendert. Hij staat aan als alleen het model voor weinig
geheugen geïnstalleerd is. De README op GitHub heeft een sectie, *Choosing a model size*, met wat je van elk kunt verwachten.

Yeufonic kan ook de engine **yue2.cpp** gebruiken in plaats van ComfyUI, voor grafische kaarten met minder geheugen,
gekozen bij het instellen: op de componentenpagina van het Windows-installatieprogramma, of met Docker via
`sh scripts/fetch-models.sh --cpp`. **Over** zegt welke engine draait, en de kaart van een take welke engine hem renderde. Hij maakt nummers, covers en
instrumentale nummers en transcribeert opnames, met je stijl-LoRA's; Gemma kan teksten opzetten en afbeeldingen beschrijven
ernaast (met Docker, `--gemma`), en FLUX.2 klein ze tekenen (`--pictures`). Trainen heeft de ComfyUI-
engine nodig: met yue2.cpp worden corpora en trainen niet aangeboden. De pagina
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) op GitHub heeft de
volledige lijst, en hoe je wisselt.

**Zoeken naar een nieuwe versie** is het enige hier dat uit zichzelf internet gebruikt: elke
vier uur vraagt de app aan yeufonic.com of er een nieuwere versie uit is, en zegt het met een pil naast het
versienummer rechtsboven. Die pil geeft je het installatieprogramma, of, voor een Docker-kopie, de twee opdrachten
die hem bijwerken. Het is één verzoek en verder verlaat niets de computer; **Niet controleren** zet het
uit. **Zoeken naar updates** in het menu vraagt het meteen, of dit nu aan staat of niet, en antwoordt in
het menu: welke versie je hebt, en of het de nieuwste is.

Als er een nieuwere is, biedt het menu **x.y.z ophalen**, dat het installatieprogramma downloadt op een Windows-installatie of de twee opdrachten op het klembord zet voor een Docker-kopie.

**Thema** bepaalt hoe de app eruitziet. Het verandert meteen, en elke browser onthoudt het, zodat de pagina erin opent.

| Thema | Uiterlijk |
|---|---|
| **Studio** | De standaard. Een warm donker met amber. |
| **Donker** | Het eigen donkere uiterlijk van de app. |
| **Licht** | Lichte panelen; de panelen van het masteringrack zijn geborsteld zilver, terwijl de knoppen, meterruitjes en displays de donkere look van de hardware houden. |
| **Zoals de computer** | Volgt licht of donker van je systeem, en wisselt mee. |
| **Hoog contrast** | Zwart en wit, met sterke omtrekken. |

Het logvenster blijft in elk thema donker, zoals een terminal, en het masteringrack volgt ook het thema.

**Interfacestijl** bepaalt het uiterlijk van de editor en de pagina's Corpora en Stemmen, bij elk thema:

- **Studio Leisteen** (de standaard) geeft elk van de drie kolommen van de editor een eigen kleur en toont Corpora en Stemmen als kaarten met een filterveld: elk corpus met een balk van hoeveel van zijn nummers zijn opgenomen, elke stem gemarkeerd met waar hij vandaan komt (hier opgenomen, uit een corpus of geïmporteerd) en of hij al getraind is.
- **Klassiek** houdt het eerdere uiterlijk van de app.

**Achtergrondkleur**, onder Thema, kleurt de pagina achter de takes met een kleur die je kiest: vink **Tint** aan, en
beweeg dan **Kleurtoon** rond het kleurenwiel en **Sterkte** van een lichte waas naar een volle kleur. De pagina verandert terwijl
je sleept, en de keuze wordt bewaard als je loslaat. Takekaarten, panelen en vensters houden hun eigen
kleuren, en het thema met hoog contrast blijft zwart.

**Aangepaste thema's**, onder Thema, opent de **Custom Theme Builder**: begin vanuit een willekeurig ingebouwd thema, pas afzonderlijke kleuren voor oppervlakken, accenten, tekst, randen en de afspeelknop aan (inclusief tinten, schakeringen en kleurverlopen per kleur) en bekijk je wijzigingen live in de weergaven **Hoofdpagina**, **Editor** en **Jam**, 1:1 overeenkomend met de modi Studio Leisteen en Achtergrond. Opgeslagen aangepaste thema's verschijnen in de themakiezer en kunnen naar JSON worden geëxporteerd of op een andere installatie worden geïmporteerd.

### Externe LLM {#external-llm}

Yeufonic kan tekstconcepten schrijven, opnames transcriberen, de secties van nummers markeren en de stijlen van corpora analyseren met een externe LLM in plaats van het lokale Gemma-model.

Een externe LLM gebruiken heeft twee duidelijke voordelen:
- **Bespaart GPU-geheugen:** voorkomt dat het Gemma 4-model in het VRAM van de GPU wordt geladen (wat zo'n 8 GB videogeheugen bespaart), zodat je grafische kaart helemaal vrij is voor het plannen en audiorenderen van YuE2.
- **Rijkere concepten en analyses:** grote cloudmodellen zetten vaak genuanceerdere teksten op en geven gedetailleerde stijltags voor je corpora.

**Aanbevolen provider:** we raden aan een externe LLM-provider te kiezen waarvan de API geen facturering heeft, als je die beschikbaar hebt — **Google Gemini** is een goed voorbeeld. De Gemini-API (via Google AI Studio) biedt een royale gratis laag zonder facturering, ondersteunt de standaard OpenAI-compatibele endpoints (`https://generativelanguage.googleapis.com/v1beta/openai/`) en neemt audio rechtstreeks aan voor het transcriberen van opnames.

Als je een API gebruikt die per verbruik of per token betaald wordt (zoals de betaalde lagen van OpenAI of Anthropic), kan het analyseren van een heel corpus met tientallen nummers of het maken van beschrijvingen voor veel takes snel API-tegoed opmaken of bestedingslimieten raken. Als een externe API een quota- of ratelimietfout geeft (HTTP 429), toont Yeufonic een waarschuwing en laat je voor de rest van de sessie naar lokale modellen overschakelen, zodat andere taken zonder onderbreking doorgaan. Een provider zonder facturering voorkomt onverwachte kosten.

**Instellen:**
1. Open **Yeufonic → Instellingen → Externe LLM & songteksten**.
2. Zet **LLM voor het schrijven van songteksten & stijltags** op **Externe LLM (OpenAI-compatibele API)**.
3. Vul de **API-URL**, **API-sleutel** en het **model** van je provider in (bijvoorbeeld het model `gemini-2.5-flash` of `gemini-1.5-flash` met de OpenAI-compatibele basis-URL van Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Klik op **LLM-verbinding testen** om je gegevens te controleren.
5. Als het gekozen model audio-invoer aanneemt (zoals Gemini), kun je ook **Songtekst uit een opname** op **Externe LLM** zetten zodat het naar afgescheiden stemmen luistert.

---

## Yeufonic gebruiken vanuit een AI-agent (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

Yeufonic kan als **MCP-server** werken. Daarmee kan een AI-agent op dezelfde computer, zoals Claude Code of Cursor, het voor je gebruiken:
een nummer, cover of instrumentaal vragen, erop wachten, het afspelen, het anders proberen, het een afbeelding geven, het in een afspeellijst zetten en
de bibliotheek opruimen, allemaal in je eigen woorden (“maak een EDM-instrumentaal van een minuut in de ruimte EDM en speel het af”). De agent doet wat de pagina doet, via dezelfde wegen, dus een take die hij begint is een
gewone take in je bibliotheek.

### Instellen {#setting-it-up}

1. **Zet het aan.** Open Instellingen en zet **MCP-server** op **Aan**. Het staat standaard uit, omdat een verzoek GPU-werk kan starten.
2. **Verbind je agent** met het adres van de app met `/mcp` erachter: het adres waarop je Yeufonic opent, bijvoorbeeld
   `http://localhost:8090/mcp`. In Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Andere clients nemen hetzelfde adres als HTTP-server. Clients die een configuratiebestand lezen willen meestal iets als
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. Er is geen inlog of sleutel nodig.
3. **Vraag.** Start je agent vanuit elke map en beschrijf wat je wilt.

**Welk adres?** Het is het adres waarop je Yeufonic opent, met `/mcp` erachter.
- **Docker:** `http://localhost:8090/mcp`.
- **De Windows-installatie:** de poort van de app staat in `settings.ini` (`app_port`, 8090 tenzij je hem veranderde, bijvoorbeeld om naast
  een Docker-kopie te draaien). Met `app_port = 8091` is het `http://localhost:8091/mcp`.
- **Agent in WSL, app op Windows:** dit verbindt niet. De Windows-app luistert alleen op het eigen loopbackadres van Windows, dat WSL niet
  kan bereiken (Docker binnen WSL is prima, omdat dat ook in WSL zit). Draai de agent vanuit Windows (PowerShell of de Windows-versie van
  je agent), of zet het gespiegelde netwerk van WSL aan (`networkingMode=mirrored` onder `[wsl2]` in `.wslconfig`, daarna `wsl --shutdown`),
  waardoor `localhost` aan beide kanten hetzelfde is.

Als je agent zegt dat de server **authenticatie nodig heeft**, komt dat bijna altijd doordat de instelling nog uit staat: zet hem aan, en
verbind de agent daarna opnieuw (in Claude Code, `/mcp`). Verbind ook opnieuw na het herstarten van Yeufonic, want een herstart verbreekt de verbinding.

### Wat je kunt vragen {#what-you-can-ask-for}

| Vraag | Wat er gebeurt |
|---|---|
| “Toon mijn laatste takes”, “toon de takes in de ruimte EDM” | Toont takes, nieuwste eerst, met een kort id, wanneer elk is gemaakt, de lengte en de stijl |
| “Maak een instrumentaal van een minuut in synthwave-stijl” | Plant en rendert een instrumentaal. Een lengte, een ruimte en een [stijl-LoRA](#style-loras) kunnen worden genoemd |
| “Maak een folknummer met deze tekst” | Hetzelfde voor een nummer, vanuit de tekst die je geeft |
| “…met avontuurlijke harmonie, strakke interpretatie, in Fis, op 100 BPM” | Elke instelling van een nieuwe take met de namen die de pagina gebruikt: [Harmonie](#harmony), [Variatie van het plan](#plan-variety), de [interpretatie](#interpretation), toonsoort en tempo vastzetten, en voor een nummer **Deze structuur precies volgen** en **Stemmen volgen de aanwijzingen**. Als niets gezegd wordt, begint een nieuwe take waar die van de pagina begint: Gevarieerd en Breed (Standaard voor covers) |
| “Schrijf een tekst over een nachttrein, in spreektoon” | De eigen **Songtekst schrijven** van de app, met zijn nummervormen, regels per sectie en tonen. De agent kan de tekst ook zelf schrijven |
| “Maak een cover van *de opname* in jazzstijl” | Maakt een cover van een opname die al in je bibliotheek staat. Heeft een partituur nodig (transcribeer hem eerst in de app). Zonder eigen tekst gebruikt hij de woorden die in de opname gehoord zijn |
| “Welke stemmen heb ik?”, “zing het met mijn stem Night Singer, iets dieper” | Somt je opgenomen stemmen op en maakt een nummer of cover gezongen met een ervan, of rendert een take opnieuw met een ervan, met eigen instellingen voor die take (formant, mengverhouding, gelijkenis en de rest), zoals de **instellingen** van de stem in de editor |
| “Zet een terts erboven op de refreinen”, “…en een verdubbeling op het laatste” | **Vocale harmonie**: op een afgemaakte take een nieuwe take met de stemmen, het origineel blijft zoals het is; gevraagd bij een nieuw nummer of cover, of bij het renderen, toegevoegd als de take rendert. Secties heten zoals de tekst ze noemt (“chorus 2”), of per soort voor alle van die soort |
| “Speel het af” | Opent de take in je browser, waar hij speelt |
| “Geef die een ster”, “noem hem Sunrise”, “verplaats hem naar de ruimte Folk” | Geeft een ster, hernoemt of verplaatst een take |
| “Render hem opnieuw met een nieuwe seed”, “stop daarmee” | Rendert een take opnieuw, of annuleert een lopende |
| “Geef me er nog een paar zoals die” | Rendert de take opnieuw met nieuwe seeds, als meerdere nieuwe takes om naast elkaar te beluisteren |
| “Zing hem opnieuw”, “probeer hem in elke interpretatie” | **Opnieuw zingen** (een nieuwe stem voor dezelfde partituur) of **Variaties** (dezelfde partituur en seed, op elke manier gespeeld). Variaties worden in de take bewaard, zoals Meer proberen |
| “Jam erop: een synthwave-klank, iets sneller”, “maak van die ronde een heel nummer” | **Jam**: een korte ronde van de take met een nieuwe klank, melodie en akkoorden behouden, bewaard in de eigen ruimte van Jam en vermeld bij de andere rondes; met “een nieuw arrangement” eerst een nieuw plan; en een ronde die bevalt als heel nummer met zijn seed als take in de ruimte. Zo gemaakte rondes staan niet in de Roll-geschiedenis van het Jam-venster |
| “Zing die melodie met deze tekst” | **Nieuwe tekst**: dezelfde melodie, toonsoort en tempo met een andere tekst, als nieuwe take |
| “Maak er een instrumentaal van” | Dezelfde partituur met de melodie op een instrument en zonder zang, als nieuwe take |
| “Schrijf er een nieuw plan voor, levendiger” | Een nieuw plan voor een take die nog geen audio heeft (gepland zonder render, of waarvan het plan mislukte). Een take met audio wordt niet aangeraakt: vraag in plaats daarvan een nieuwe take |
| “Haal de losse eruit” | **Eruit halen**: een take die in een andere bewaard is wordt een eigen take |
| “Geef hem een afbeelding” | Maakt een nieuwe afbeelding voor de take, zoals de knop **Afbeelding** van de editor, en geeft een link die hem opent. Een afbeelding getekend op deze computer wacht tot er geen nummer wordt gemaakt |
| “Zet de beste drie in een afspeellijst met de naam Road trip” | Maakt afspeellijsten, toont wat erin staat, en voegt takes toe of haalt ze weg. Een take in **Leuk gevonden** zetten geeft hem een ster |
| “Zoek een synthwave-stijl voor me”, “bewaar die stijl als Night drive” | Zoekt in je bewaarde en de ingebouwde stijlen, en bewaart een stijl onder een naam voor het stijlmenu |
| “Maak een ruimte met de naam Drafts” | Maakt een nieuwe ruimte om takes in te bewaren |
| “Transcribeer *de opname*” | Transcribeert een opname naar een partituur, zodat er een cover van kan worden gemaakt. Laat een opname die al een partituur heeft met rust tenzij erom gevraagd wordt |
| “Splits die in zang en instrumenten” | Splitst een klare take in partijen (vier, zes, of alleen zang en instrumenten) en geeft je een link naar elk bestand en een naar de hele set als zip |
| “Bewaar het recept van die take”, “…en de take erbij als MP3-zip” | Geeft het recept van de take (wat hem maakte, niet zijn audio) om te tonen, te wijzigen of als bestand te bewaren, met links om het alleen of met de audio als één zip te downloaden |
| “Importeer *Night Ferry.yeufonic.json* in Drafts en render het” | Een nieuwe take uit een takebestand, met het plan, gerenderd wanneer je het vraagt. Hij zegt welke LoRA's in het bestand niet geïnstalleerd zijn, en wanneer een cover als nummer binnenkwam |
| “Importeer het opnieuw in een dreampopstijl, zelfde partituur en seed” | Wijzigt het recept voor het importeren, zodat alleen anders is wat je noemt |
| “Welke engine maakte die take?”, “welke engine draait er?” | Zegt welke engine een take renderde, en welke Yeufonic nu gebruikt (ComfyUI of yue2.cpp) |
| “Is Yeufonic bezig?” | Zegt of de engine klaar is, wat er loopt en met welke voortgang, wat er wacht, en of er een LoRA wordt getraind |
| “Verwijder die take” | Toont wat er weg zou gaan en vraagt het je eerst; zie hieronder |

Een take maken duurt minuten. De agent begint hem en wacht, met voortgangsberichten, dus je kunt ondertussen om het volgende vragen.

### Hoe het kan gaan: een voorbeeld {#how-it-can-work-an-example}

Eén gesprek, van een idee tot een afspeellijst. Jij praat; de agent kiest de gereedschappen (de middelste kolom staat er alleen om te laten zien wat
er gebeurt) en vertelt je wat er terugkwam.

| Jij zegt | De agent | Wat je krijgt |
|---|---|---|
| “Schrijf een tekst over de laatste nacht van een vuurtorenwachter, folkstijl, verhaalvorm. Maak er dan een nummer van in een nieuwe ruimte met de naam Coast.” | `write_lyrics`, `create_space`, `make_song`, dan `wait_for_take` tot hij klaar is | De tekst, getiteld *The Last Light*, die je te zien krijgt; een ruimte met de naam Coast; een nummer daar gepland en gerenderd, met voortgang onderweg |
| “Speel het af.” | `get_take`, opent dan zijn `listen_url` | Het speelt in je browser |
| “Mooie melodie. Probeer hem losser en rustelozer, en geef me er een zonder zang.” | `make_variations` met los en rusteloos, `instrumental_from_take` | Twee takes in het nummer, en een instrumentaal ernaast |
| “Laat zien wat we hebben.” | `list_takes` in Coast, en met `inside` voor het nummer | Een lijst met een kort id voor elk, zodat je “3f9a” kunt zeggen in plaats van een titel |
| “Haal 3f9a eruit, geef hem een ster en een afbeelding.” | `take_out`, `star_take`, `make_picture` | De losse als eigen take, met een ster (dus ook in favorieten), met een link naar zijn afbeelding |
| “Zet die en de instrumentaal in een afspeellijst met de naam Coast demos.” | `create_playlist`, `add_to_playlist` | Een afspeellijst met de twee |
| “Bewaar de stijl als Coastal folk.” | `save_style` | **Coastal folk** in het stijlmenu van de app, klaar voor de volgende keer |
| “Nu een duet: deze tekst, met aanwijzingen [male voice] en [female voice], elke sectie zoals geschreven.” | `make_song` met `follow_structure` (een nieuw plan, omdat de secties veranderen) | Een nieuw nummer dat precies je secties plant, op volgorde, met elke aangewezen regel verplaatst naar waar die stem zingt |

Alles wat hij deed staat in de bibliotheek alsof je het op de pagina had gedaan: open elke take in de editor, master hem, of ga daar verder.
Als een stap niet kan, krijgt de agent de reden van de app zelf (“this take is an instrumental already”, “nothing here can draw a
picture”) en geeft die door, dus je hoort hetzelfde antwoord als de pagina zou geven.

### Alles wat hij kan {#everything-it-can-do}

Je hebt deze namen niet nodig: je vraagt in je eigen woorden en de agent kiest. Ze staan hier zodat je kunt zien wat er bestaat, en je
agent kunt zeggen welke je wilt.

| Gereedschap | Wat het doet |
|---|---|
| `list_takes` | Toont takes, nieuwste eerst, eventueel alleen die bij een paar woorden passen, in een genoemde ruimte, of met een ster. Toont een kort id |
| `get_take` | Eén take volledig: hoe hij is gemaakt, zijn status, eventuele fouten en, als hij audio heeft, een link die hem afspeelt. Kan de partituur bevatten |
| `wait_for_take` | Wacht (tot ongeveer een minuut per keer) op een take die gemaakt wordt, en zegt of hij klaar is |
| `make_instrumental` | Plant en rendert een instrumentaal vanuit een stijl, met een lengte, ruimte en stijl-LoRA als je ze noemt, en secties als je ze geeft |
| `make_song` | Hetzelfde voor een nummer, vanuit een tekst |
| `make_cover` | Een cover van een opname in de bibliotheek, met zijn partituur en, tenzij je andere geeft, zijn woorden |
| `try_more` | Meerdere extra takes van een bestaande, met nieuwe seeds |
| `sing_again` | Dezelfde partituur opnieuw gezongen met een nieuwe seed: een nieuwe stem, als nieuwe take |
| `make_variations` | Dezelfde partituur en seed in elke genoemde interpretatie (of alle), bewaard in de take |
| `jam_roll` | Een korte Jam-ronde van een take met een nieuwe klank, melodie en akkoorden behouden (of eerst met een nieuw plan), in de eigen ruimte van Jam; of, vanuit een ronde, het hele nummer met de seed van die ronde als take in de ruimte |
| `list_jam_passes` | De rondes uit Jam, nieuwste eerst, met de ruimte waar elke Jam vandaan kwam |
| `new_words` | Dezelfde partituur gezongen met een andere tekst, als nieuwe take |
| `instrumental_from_take` | Dezelfde partituur als instrumentaal, als nieuwe take |
| `replan_take` | Een nieuw plan voor een take zonder audio, eventueel met andere Harmonie, Variatie van het plan, toonsoort of tempo |
| `take_out` | Maakt van een take die in een andere bewaard is een eigen take |
| `write_lyrics` | Een tekst vanuit een opdracht, met een nummervorm en toon, geschreven zoals Songtekst schrijven op de pagina het doet |
| `render_take` | Rendert een geplande take, of rendert een klare opnieuw (met een nieuwe seed als gevraagd) |
| `cancel_take` | Stopt een take in de wachtrij of in uitvoering |
| `make_stems`, `get_stems` | Splitst een take in partijen, en toont dan de partijen met een link naar elk en naar de hele set als zip |
| `list_recordings`, `transcribe_recording` | Toont de opnames in de bibliotheek en of elk een partituur heeft; transcribeert er een die er geen heeft |
| `list_style_loras` | De geïnstalleerde stijl-LoRA's, met hun triggerwoorden en de sterktes die ermee bewaard zijn |
| `list_voices` | Je opgenomen stemmen, of elke klaar is, en de standaardinstellingen ervan. `make_song`, `make_cover` en `render_take` nemen er een bij naam, met eigen instellingen voor die take; `get_take` zegt welke stem een take zong |
| `add_vocal_harmony` | Harmoniestemmen op de genoemde secties van een afgemaakte take, als nieuwe take. `make_song`, `make_cover` en `render_take` nemen `vocal_harmony` om ze bij het renderen toe te voegen; `get_take` noemt de secties van een take en de harmonie die hij heeft |
| `list_spaces`, `move_take`, `create_space` | De ruimtes en wat erin zit; verplaatst een take naar een andere; maakt een nieuwe ruimte |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | Afspeellijsten en de takes in een lijst; maakt er een; zet takes erin of haalt ze eruit |
| `make_picture` | Een nieuwe afbeelding voor een take, met een link die hem opent. `get_take` geeft ook de link naar de afbeelding van een take |
| `list_styles`, `save_style` | Je bewaarde en de ingebouwde stijlen, doorzocht op woorden; bewaart een stijl onder een naam |
| `star_take`, `rename_take` | Geeft een take een ster of haalt die weg; verandert zijn titel |
| `delete_take` | Verwijdert een take voorgoed, nadat hij hem je heeft getoond en je akkoord heeft gekregen |
| `save_take_recipe` | Het recept van een take, met links om het alleen of met de audio als één zip te downloaden, in het gevraagde formaat |
| `import_take` | Een nieuwe take uit een recept, in een ruimte als die genoemd is, klaar om te renderen; zegt welke LoRA's niet geïnstalleerd zijn en wanneer een cover als nummer binnenkwam |
| `status` | Of de engine klaar is, wat er loopt en wat er wacht, en of er een LoRA wordt getraind; noemt de engine die draait (ComfyUI of yue2.cpp) |

### Ideeën om het te gebruiken {#ideas-for-using-it}

- **Een reeks ideeën, en dan kiezen.** “Maak vijf EDM-instrumentals van een minuut in verschillende stijlen, in de ruimte EDM.” Hij start ze na
  elkaar en meldt het als elk klaar is. Jij luistert, en zegt dan “geef de tweede en vierde een ster en verwijder de rest”.
- **Doorwerken op één idee.** “Maak een instrumentaal in een dromerige synthstijl en speel het af”, dan “nu hetzelfde met meer drums”, en
  “geef me er nog vier zoals de tweede”. De agent houdt bij welke take welke is, dus je kunt erover praten op positie of
  op wat je erover zei.
- **Covers zonder klikken.** “Transcribeer *de demo*, en maak er dan drie covers van: folk, synthwave en jazz.” Hij transcribeert
  eerst de opname als die geen partituur heeft, en maakt dan de covers in de ruimte die je noemt.
- **Werken met een LoRA.** “Toon mijn stijl-LoRA's, en maak dan een instrumentaal met de jazz-LoRA.” Het triggerwoord en de bewaarde sterktes worden
  voor je geregeld, wat met de hand makkelijk misgaat.
- **Tekst van de agent, of van de app.** De agent kan de tekst zelf schrijven: “Schrijf een tekst over een nachttrein en maak er
  een folknummer van.” Yeufonic ziet alleen de klare tekst. Of vraag die van de app: “gebruik de tekstschrijver van Yeufonic, hiphopvorm,
  spreektoon”, die hem schrijft zoals **Songtekst schrijven** op de pagina doet en hem teruggeeft voor een nummer.
- **Zelfde melodie, andere tekst.** “Zing die nog eens met deze tekst voor het tweede couplet”: `new_words` houdt de melodie, toonsoort en tempo,
  waar een nieuw nummer vanuit de tekst een nieuwe melodie zou schrijven.
- **Instellingen vergelijken.** “Maak hetzelfde nummer twee keer, een keer met Vertrouwde en een keer met Avontuurlijke harmonie, met dezelfde seed”, dan
  “geef de betere nu elke interpretatie”. Instellingen worden bij naam gevraagd, dus je kunt een kleine test in één zin opzetten.
- **Afspeellijsten vanuit het luisteren.** “Zet alle takes met een ster van deze week in een afspeellijst met de naam Week 43”, of “haal de instrumentals uit
  Road trip”. Favorieten zijn de takes met een ster, dus de ster en de favorieten zijn altijd dezelfde lijst.
- **Stems voor een hele reeks.** “Splits mijn vijf nieuwste takes in zang en instrumenten en geef me de links.” Ze staan in de wachtrij achter
  elkaar, en achter elke render die de GPU draait.
- **De bibliotheek opruimen.** “Zoek de takes met dezelfde titel, zeg welke de nieuwste is, en verwijder de oudere”, of “verplaats alles
  wat ik vandaag maakte naar een ruimte met de naam Drafts”. Hij werkt op id en vraagt voor hij verwijdert.
- **Even checken voor een lange klus.** “Is Yeufonic bezig?” voordat je een lange render of reeks in de wachtrij zet, zodat je niet achter een training terechtkomt.
- **Deel van een grotere taak.** Omdat het een gereedschap is dat de agent kan aanroepen, kan het deel zijn van iets groters: een track voor een video maken en
  de notitie erbij schrijven, of een reeks zo groot als een afspeellijst opbouwen en de takes uit een lijst benoemen.

De agent kan een take niet horen, dus hij kan niet beoordelen hoe hij klinkt: jij luistert, en hij doet het zware werk. Het is ook geen
manier om de engine over te slaan: de GPU doet nog steeds één taak tegelijk, dus een grote reeks is een lange wachtrij.
- **Een take delen.** “Bewaar mijn take met ster met zijn recept als FLAC-zip” geeft een bestand dat een ander kan horen en opnieuw maken: die vraagt
  zijn agent om “dit takebestand te importeren en te renderen”. Of “importeer het opnieuw met de jazz-LoRA, zelfde partituur en seed”, om
  hetzelfde plan anders te horen.

### Goed om te weten {#things-to-know}

- **Takes kunnen dezelfde titel hebben,** dus de agent werkt met het **id** van een take en toont een kort id (de kolom `short_id`) als hij takes toont.
  Je kunt een take noemen met het begin van zijn id, vier tekens of meer, zolang maar één take zo begint. Als het er twee zijn, zegt hij dat
  en vraagt hij om meer.
- **Verwijderen vraagt twee keer.** De agent toont je eerst wat hij zou verwijderen, inclusief elke andere take met dezelfde titel, en verwijdert pas
  als je ja zegt. Een take met een ster heeft nodig dat je het uitdrukkelijk zegt. Een verwijderde take, met zijn audio, kan niet worden teruggehaald.
- **Ruimtes en stijl-LoRA's worden bij naam genoemd,** niet genummerd: “in de ruimte EDM”, “met de jazz-LoRA”. Een naam die nergens bij past krijgt de lijst
  van wat er is, en er wordt niets aangemaakt. Het triggerwoord van een LoRA wordt voor je aan de stijl toegevoegd, omdat een LoRA zonder weinig doet.
- **Een nieuwe take begint waar die van de pagina begint:** Harmonie op Gevarieerd en de interpretatie Breed voor nummers en instrumentals (Standaard voor covers), tenzij je andere noemt. Op een engine
  zonder de harmonienode begint hij op Vertrouwd, omdat Harmonie daar niet hoger kan.
- **Afbeeldingen en teksten wachten op hun beurt.** Een afbeelding die op deze computer wordt getekend of beschreven wacht tot er geen nummer wordt gemaakt, en teksten
  die op deze computer worden geschreven staan in de wachtrij met de rest van het GPU-werk, dus de agent kan zeggen “wordt nog gemaakt” en later nog eens kijken.
- **Een instrumentaal wordt altijd gepland met een getimede structuur,** berekend uit de lengte die je vraagt (zo'n tweeënhalve minuut
  als je niets zegt). Zonder tijden schrijft de planner plannen die te lang zijn om te gebruiken. Noem je eigen secties en ze worden zo gebruikt.
- **Alleen op deze computer.** Dezelfde controles op hostnaam en herkomst als op de pagina gelden, en er is geen inlog, dus zet de instelling
  uit als je hem niet gebruikt, en stel de poort niet bloot aan een netwerk dat je niet vertrouwt.

## Systeemlogs {#system-logs}

De app schrijft een samengevoegd, realtime log van elke belangrijke handeling — partituurplanning, renderen, audiotranscriptie, stems scheiden en LoRA-training — met de voorvoegsels `INFO`, `WARN` en `ERROR`.

- **Console in de browser:** klik op de knop **Logs** in de bovenbalk (of druk op **L**) om een zwevende console te openen, die je kunt verslepen en van grootte veranderen. Hij blijft open zonder de pagina te blokkeren, zodat je takes in de wachtrij kunt zetten en het genereren live kunt volgen.
- **Apart venster:** klik op **↗ Losmaken** in de kop van de console (of ga direct naar `/logs`) om een eigen logvenster te openen.
- **In de terminal:** logs roteren automatisch in `data/logs/yeufonic.log` op de host, waar je ze live kunt volgen:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## De eigen pagina van de engine {#the-engine-s-own-page}

De engine is ComfyUI (tenzij deze installatie yue2.cpp gebruikt, waarvan de pagina een eenvoudige testomgeving is), en zijn eigen interface is bereikbaar: <http://localhost:8189> met Docker, of
<http://localhost:8188> met de Windows-installatie (de `engine_port` in `settings.ini`). Hij antwoordt alleen
op deze machine, zonder inlog.

- **Het is dezelfde engine en GPU als de app.** Een taak die daar wordt gedraaid verschijnt in de wachtrij van de app als
  afkomstig van buiten, en de eigen taken van de app wachten erop.
- **Zijn geschiedenis toont elke graph die de app stuurde**: het plan, de render en de transcripties, met
  elke instelling zoals de engine hem ontving. Het is een goede plek om precies te zien waaruit een
  take is gemaakt.

---

<a id="native-linux"></a>

## Native Linux {#native-linux}

Op een Linux-pc met een NVIDIA-videokaart (`x86_64`, glibc 2.28 of nieuwer) installeer en draai je Yeufonic zonder
Docker en zonder `sudo`. Alles staat in één map, `~/.local/share/yeufonic`, met het commando `yeufonic` in
`~/.local/bin`.

**Installeren:** download `yeufonic-<version>-linux-x86_64.run` van de [nieuwste release](https://github.com/yeufonic/yeufonic/releases/latest) en voer het uit.
Het controleert de pc en vraagt dan welke engine, modelgrootte en extra's je wilt:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Bijwerken:** download de nieuwere `.run` en voer die op dezelfde manier uit. Je bibliotheek, instellingen,
  modellen en keuzes blijven, en alleen wat veranderd is wordt gedownload.
- **Engine, modelgrootte of extra's wijzigen:** stop Yeufonic en voer `yeufonic setup` uit. Het stelt dezelfde
  vragen, met je huidige keuzes als antwoorden.
- **Starten en stoppen:** `yeufonic` start het (Ctrl+C stopt het); open dan <http://localhost:8090>.
- **Verwijderen:** `yeufonic uninstall`, dat aanbiedt je bibliotheek en modellen te bewaren.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) somt alle opties op: zo maken `yeufonic setup --engine yue2cpp`, `--cpp-model q6` of
`--low-vram` (voor een kleinere videokaart) een wijziging zonder de vragen, en draait `yeufonic start -d` het op de
achtergrond.

---

## Als er iets misgaat {#when-something-is-wrong}

**De kop zegt dat de engine ontbreekt.** De app werkt zonder en zegt dat. Renders wachten.
Controleer of de enginecontainer draait.

**Een nummer houdt niet op.** Meestal te veel plannersterkte. Zet de Planner van de LoRA terug naar 0.5. De
lengtegrens stopt het toch wel.

**Een LoRA lijkt niets te doen.** Controleer of het triggerwoord in de Stijl staat, en of de sterkte die
je hoger zette er een is die het bestand echt heeft — de kiezer dimt de andere.

**Een take zegt *Zwakke render*.** Hij kwam van begin tot eind veel zachter uit dan normaal. Sommige takes
als deze zijn alleen zacht; andere klinken dun of vervormd. Klik op de melding om hem te normaliseren, wat
hem naar de gewone luidheid brengt en zijn luidsprekerknop blauw laat oplichten. Als hij nog steeds slecht klinkt, probeer een andere
seed, en houd de Klank van die LoRA op 0.5 of lager. Het gebeurt vooral bij covers via een stijl-LoRA
die hier getraind is.

**Volume normaliseren.** Vink het aan in de editor en elke take die gemaakt wordt terwijl het aan staat wordt bij het afronden naar de
gewone luidheid gebracht, en zijn luidsprekerknop licht blauw op. Een take die zonder is gemaakt kan later worden genormaliseerd
met de luidsprekerknop bovenaan zijn kaart. Het bestand zoals gerenderd wordt ernaast bewaard, en
op de verlichte knop klikken gaat ernaar terug. Hoe luid hij wordt stel je in Instellingen in, bij *Normaliseren naar*.
Uitgevinkt houdt een take het niveau waarop hij werd gerenderd.

**Een instrumentaal zong.** Zie *Als een instrumentaal zingt* hierboven. Het is een fout van het model; een nieuwe seed
lost het meestal op.

**Een take rendert niet opnieuw.** Misschien is zijn opname verwijderd. Covers houden hun audio en
partituur, maar kunnen niet opnieuw worden gerenderd vanuit een opname die er niet meer is.

**Er speelt niets, maar de golfvorm beweegt.** Controleer de volumeregelaar en of er geen stem geselecteerd is —
de speler volgt wat het laatst werd aangeklikt.
