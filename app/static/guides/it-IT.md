# Yeufonic — la guida

Questa guida riguarda l'**uso** dell'app. L'installazione, e tutto ciò che serve prima che funzioni, è nel
[README](https://github.com/yeufonic/yeufonic#readme).

L'app crea canzoni con YuE2, un modello che lavora in due passi: prima scrive un **piano della partitura** —
la melodia, gli accordi e le sezioni, come testo — e poi **renderizza** quel piano in audio.
Quasi tutto ciò che segue deriva da questa divisione. Un piano costa secondi e si può leggere, modificare e
scartare; un render costa minuti. Per questo l'app ti fa vedere prima il piano.

---

## La tua prima canzone {#your-first-song}

1. Premi **+ Canzone** in cima al pannello di sinistra. Si apre la finestra dell'editor.
2. **Scrivi uno stile.** Una frase, non un elenco di tag: *“warm indie rock, expressive female lead, jangly
   guitars, 96 BPM”*. È ciò che conta di più per il risultato.
3. **Aggiungi un testo**, oppure premi **Scrivi testo** e lascia che Gemma lo abbozzi da una descrizione.
4. Premi **Scrivi il piano della partitura**. La finestra si chiude e il take compare nel pannello di sinistra. Con
   **Renderizza appena il piano è pronto** spuntato accanto al pulsante, come all'inizio, il piano
   passa direttamente al render.

Per leggere il piano prima che venga renderizzato qualcosa, togli prima la spunta a **Renderizza appena il piano è pronto**. Il
take si ferma allora al suo piano: aprilo, e nella sua pagina **Partitura**, **Scrivi un nuovo piano** ritira i dadi per una melodia che non
ti piace al prezzo di qualche secondo, e **Renderizza questa partitura** la renderizza. Un take che non ha ancora audio
viene completato; uno che ha già audio viene renderizzato come nuovo take accanto, così un render non
sovrascrive mai uno che vuoi tenere. **Scrivi un nuovo piano** funziona allo stesso modo: su un take con audio, il nuovo piano viene scritto in un nuovo take accanto (con *new plan* nel titolo), e il take che hai ascoltato conserva partitura e audio.

Il take compare nella libreria a destra e suona nella barra in basso.

### Il pannello del take e l'editor {#the-take-panel-and-the-editor}

Il **pannello di sinistra** mostra l'ultimo take su cui hai cliccato, in sola lettura: il suo stile, le impostazioni del suono, le
prime righe del testo, e la partitura come tonalità, tempo, durata e gli accordi di ogni sezione.
**+ Canzone**, **+ Cover** e **+ Strumentale** in alto avviano qualcosa di nuovo; quello del tipo
del take è evidenziato. La freccia accanto al pannello lo richiude, così i take hanno la larghezza,
e lo riapre. Singoli tasti agiscono sul take mostrato dal pannello (M per il rack di mastering, E per
l'editor e altri): vedi [Scorciatoie da tastiera](#hot-keys). Fai clic sul titolo di un blocco (Stile, Suono, Testo, Partitura) per comprimerlo fino al titolo; il pannello lo ricorda in questo browser.

Creare e cambiare un take avviene nella **finestra dell'editor**. Il suo pulsante principale nel pannello dice cosa
fa al caso: *Modifica*, oppure *Rivedi il piano e renderizza* quando c'è un piano in attesa. **Video**, accanto, apre il [video musicale](#music-videos) del take, una volta installato il modello video. Anche i pulsanti
**Partitura** e **Ancora** di una scheda la aprono, come un doppio clic su una scheda. Ha tre
colonne (la canzone, il testo e il suono), tutte in vista, con la partitura in una scheda propria.

Chiudere la finestra, con **Chiudi**, la crocetta o Esc, conserva ciò che hai scritto.

Il pulsante dopo **Chiudi**, in alto a destra, fa occupare alla finestra tutta la finestra del browser, e
un secondo clic la riporta alla dimensione abituale. La finestra si apre come l'hai lasciata l'ultima volta. A tutta finestra,
la colonna del testo prende tutta l'altezza: il riquadro del testo (quando ha già parole) e la struttura crescono nello
spazio, e il lettore resta in fondo alla colonna.

La riga in alto della finestra ha, più grandi, i pulsantini della scheda del take: Canta di nuovo, Variazioni,
Prova ancora, Dentro, Estrai, Normalizza e Sposta, ciascuno dove lo mostrerebbe la scheda. Normalizza è blu
finché il take è normalizzato, e un clic lo riporta allora al livello con cui è stato renderizzato; Dentro
si accende finché il take ne contiene altri, e chiude la finestra per mostrarli sotto il take.

### Una voce registrata {#a-recorded-voice}

Un take può essere cantato con una voce addestrata su registrazioni di qualcuno che canta: la tua, o quella di chi canta in un corpus. Il take viene generato come sempre; poi la sua voce viene separata, ricantata con la voce e rimixata sul resto. Le voci si creano e si gestiscono nella pagina **Voci**, dal menu. Serve il servizio voce opzionale (nel README, «Recorded voices»); senza, i campi della voce sono nascosti.

#### Creare una voce {#making-a-voice}

**Nuova voce** crea una voce dalle tue registrazioni, oppure una addestrata sulle canzoni di un corpus. Una voce di registrazioni parte vuota, e la sua pagina le raccoglie:

- **Registra…** apre il registratore. Ogni take che tieni va alla voce così com'è stato cantato, mai corretto con l'autotune.
- **Carica…** accetta file audio.
- **Dalla libreria…** aggiunge registrazioni che hai già, come una voce registrata per una cover. Ognuna ha un lettore per ascoltarla prima, ed è collegata, non copiata.

Ogni registrazione dice se è una voce da sola (**solo voce**, spuntato per ciò che hai registrato qui) o una canzone, che viene separata prima. La pagina conta il canto: una decina di minuti su tutta la tua estensione bastano e avanzano, e già una registrazione breve dà una voce riconoscibile. Poi premi **Addestra**.

L'addestramento aspetta il suo turno sulla GPU e mostra il progresso nell'indicatore dei lavori e nel registro. **Addestra di nuovo** riaddestra sulle registrazioni come sono ora, o sulle canzoni del corpus. **Da che cosa ha imparato** conserva la voce separata di ogni canzone e gli estratti addestrati, da ascoltare. Impostazioni → *Addestramento delle voci* stabilisce da quanto canto impara una voce, con quante passate e con quale architettura di addestramento (**RefineGAN 32k + Spin-v2** in modo predefinito, selezionato nei programmi di installazione e con richiesta di conferma prima dello scaricamento se saltato, oppure **HiFi-GAN 48k + ContentVec** sotto il motore Applio).

#### Impostazioni di una voce {#settings-for-a-voice}

Sono i valori predefiniti della voce, fissati nella sua pagina. Un take può avere i propri (sotto).

| Impostazione | Che cosa fa |
|---|---|
| **Ottava** | Sposta la voce di un'ottava intera in su o in giù, per chi canta in un'estensione lontana da quella del take. |
| **Livello della voce**, **Livello degli strumenti** | L'equilibrio del remix. |
| **Somiglianza** | Quanto la voce resta vicina ai suoni propri di chi canta. Più alta somiglia di più, e può suonare più lavorata. Al 100% la voce può perdere le parole: quelle che non ha mai sentito cantare possono uscire confuse, e l'editor lo dice. |
| **Formante** | La dimensione della voce, con la stessa intonazione: *Più profonda* suona più grande, *Più brillante* più piccola. |
| **Miscela** | Quanta parte del canto è la voce registrata; il resto è il canto generato da cui è nata. |
| **Ambiente** | Un breve ambiente sotto la voce convertita (*Asciutta*, *Discreta* o *Di più*), perché si amalgami nel mix. |
| **Brillantezza** | *Auto* alza la sua parte acuta fino a quella del canto generato; *Spento* la lascia com'è dopo la conversione. |
| **Respiri e consonanti** | Quanto conservano i suoni propri del canto generato: *Conservati* restano nitidi ma ne portano una traccia, *Convertiti* possono strapparsi. |
| **Dinamica** | Di chi la voce segue il volume da una frase all'altra: del take, come generato, o dei crescendo propri della voce. |
| **Gate coda** | Attenua dolcemente le code di riverbero tenui e il rientro a basso livello alla fine delle frasi cantate, sia prima che dopo la conversione (*Spento*, *Delicata*, *Standard*, *Salda* o *Serrata*). Alzalo verso *Salda* o *Serrata* se senti mugugni gravi a fine frase; abbassalo verso *Delicata* o *Spento* se i finali morbidi e soffiati sembrano troncati. |
| **Soglia voce** | Quanto deve essere sicuro il rilevatore d'intonazione prima di cantare un fotogramma come nota intonata (*Sensibile*, *Bilanciato*, *Rigida* o *Molto rigoroso*). Impostazioni più rigide trattano i respiri incerti e le code che sfumano come non sonori, così il modello vocale smette di cantarli come mugugni gravi. |
| **Soglia grave** | Intonazione cantata più bassa (*50 Hz* a *140 Hz*, predefinito *75 Hz*). Tutto ciò che sta sotto questa frequenza viene trattato come non sonoro invece di essere cantato; alzarla vicino alla nota reale più grave del cantante evita gracchi sub-ottava e mugugni a fine frase. |

#### Usare una voce in un take {#using-a-voice-in-a-take}

Nell'editor, scegli la voce in **Voce registrata**. **Impostazioni**, accanto, apre tutte e tredici le impostazioni qui sopra solo per questo take; il take le conserva, e il pulsante indica *impostazioni proprie* quando differiscono da quelle della voce. Lo stesso pannello richiudibile **Impostazioni della voce** è disponibile in **Jam** sotto **Voce → Timbro:** quando si sceglie una voce registrata (e **Brano completo** salva tutte e tredici le impostazioni nel take salvato).

#### Ascoltare una voce prima di usarla {#hearing-a-voice-before-you-use-it}

**Ascolta**, in quelle impostazioni, fa cantare alla voce un breve loop, *Un uomo che canta* o *Una donna che canta*, a ripetizione mentre cambi le impostazioni, così senti ogni cambio mentre lo fai. **Salva come nuova voce…** tiene ciò che senti come una voce a sé, sullo stesso modello.

**I tuoi loop.** I due loop arrivano con l'app; puoi aggiungere i tuoi:

1. Trova o registra da 15 a 30 secondi di una sola voce che canta da sola: asciutta, senza accompagnamento, riverbero né armonie.
2. Salvalo come FLAC, WAV, MP3, M4A, OGG o Opus, col nome che vuoi vedere nella lista.
3. Mettilo nella cartella *voice-loops* della libreria: `data/voice-loops` con Docker; su Windows, nella cartella `data` dell'installazione, a meno che `data_dir` in `settings.ini` non indichi un'altra cartella della libreria.
4. Riapri **Impostazioni**: compare col suo nome di file.

#### Condividere e importare voci {#sharing-and-importing-voices}

- **Scarica voce** salva una voce addestrata come zip da dare a qualcuno.
- **Importa una voce…** ne aggiunge una: quello zip, o un modello RVC da altrove (il suo archivio `.zip` o `.rar`, oppure il suo `.pth` e `.index` scelti insieme). Una voce importata senza il suo indice può riceverlo dopo con **Aggiungi il suo indice…**: Somiglianza si basa su di esso.
- **Voci già pronte**, modelli RVC addestrati da altri, si trovano su siti come [voice-models.com](https://voice-models.com/): **Importa una voce…** accetta l'archivio `.zip` o `.rar` così come è stato scaricato.
- La ricetta di un take nomina la sua voce e le impostazioni del take per essa, e importarla riprende la voce con quel nome in questa installazione, se c'è.

#### Ottenere una voce pulita {#getting-a-clean-voice}

Il risultato è una voce convertita sopra un accompagnamento separato, quindi è meno naturale di una voce che il modello ha cantato da sé.

- Una voce impara il riverbero e la produzione della registrazione insieme a chi canta, quindi un canto pulito e asciutto con una voce principale chiara dà una voce più pulita di un corpus di canzoni mixate.
- Una sola canzone o una registrazione breve dà una voce riconoscibile, ma che può confondere le parole che non ha mai sentito cantare.
- Una voce addestrata su molto più canto, con molte più passate, come spesso sono le voci già pronte, mantiene le parole anche con una Somiglianza alta.
- Se senti un artefatto grave simile a un mugugno alla fine delle frasi cantate (causato dal rilevatore d'intonazione che si aggancia a code di riverbero tenui o rientri mentre la frase sfuma), prova a impostare **Gate coda** su *Salda* o *Serrata* e **Soglia voce** su *Rigida* o *Molto rigoroso* (mantenendo **Soglia grave** a *75 Hz* o alzandola vicino alla nota reale più grave del cantante).

### Impostazioni avanzate {#advanced-settings}

Il pulsante **Avanzate** nell'intestazione dell'editor apre impostazioni solo per questo take. La maggior parte delle canzoni
non ne ha mai bisogno. Si salvano con il take, così *Modifica* le ritrova come le hai lasciate.
Il pulsante si accende quando un'impostazione differisce dal suo valore predefinito, e **Ripristina predefiniti** le riporta
tutte indietro.

Ogni numero viene usato così come lo scrivi. Uno fuori dall’intervallo abituale di un’impostazione (quello indicato nella sua riga) colora la casella di ambra e viene usato comunque, per chi vuole sperimentare; uno che il motore non può accettare, come un top_p sopra 1, viene impostato al valore più vicino che accetta quando lasci la casella, e la casella lo dice.

**Valori lontani da quelli predefiniti possono far fallire una take.** Queste impostazioni cambiano ciò che si chiede al modello, e alcune combinazioni (una temperatura del planner alta con una Varietà del piano più vivace, per esempio) danno un piano illeggibile o un rendering che fallisce. Se una take fallisce dopo una modifica qui, premi **Ripristina predefiniti**, o riavvicina i valori a quelli predefiniti, e riprova; il registro indica i valori con cui è girato un piano o un rendering fallito.

Alcune agiscono sul piano, altre sul render e sul file finale:

- **Passi di diffusione** (16–64, predefinito 32): quanti passi compie il decodificatore audio. Più passi richiedono
  più tempo di render.
- **Segui lo stile/CFG** (0–100, predefinito 1.0): con quanta fermezza la musica segue lo stile e il testo, la guida
  della fase che trasforma la partitura in suono (CFG). Sopra 1.0 si avvicina a loro; sotto, se ne allontana. La
  differenza è sottile con valori piccoli, e un render richiede un po' di più. Si può inserire qualsiasi valore accettato dal motore:
  una guida molto alta tende a suonare aspra più che fedele. Compare quando il motore lo ha: yue2.cpp, o il motore ComfyUI
  nella versione più recente (ricostruisci un vecchio motore Docker per averlo).
- **Evita:** parole da cui allontanarsi, come “drums” o “rap vocals”. Si aggiungono allo stile
  come “avoid: …”. È un suggerimento per il pianificatore, non una garanzia: il renderer non ha un prompt negativo.
- **Blocca tonalità:** il piano viene spostato in questa tonalità dopo che il pianificatore l'ha scritto. Il pianificatore ignora
  una tonalità nominata nello stile, quindi questo si fa sulla partitura stessa: ogni nota e ogni accordo si sposta dello
  stesso intervallo e l'armatura viene riscritta. Un piano minore resta minore, e si sposta solo
  la tonica. Un piano che l'app non riesce a leggere con certezza, come uno in un modo o con un cambio di tonalità
  a metà, resta nella tonalità del pianificatore e il log lo dice.
  Al pianificatore non si può chiedere un modo, quindi il blocco nomina solo la nota; per una canzone in minore, fanne alcune e tieni quella in minore (**Prova ancora** ne fa diverse insieme).
- **Blocca tempo** (BPM): il piano viene fissato a questo tempo, che sostituisce qualsiasi tempo dello stile o della
  partitura stessa del pianificatore, e il render lo segue.
- **Tempo in chiave** (Auto, 4/4, 2/4, 3/4 o 6/8): la partitura è scritta in questo tempo e il rendering la segue: 3/4 per un valzer, 6/8 per un andamento cullante. Auto lo lascia al pianificatore, che scrive per lo più in quattro. Non per una cover, che tiene quello della sua registrazione.
- **Limite di token della partitura** (predefinito 8192): il massimo che il pianificatore può scrivere. Un limite più basso impedisce al piano di una canzone breve
  di allungarsi.
- **Limite di accordo tenuto** (battute, predefinito 8): il massimo di battute che il pianificatore resta su una stessa fondamentale prima
  di dover cambiare.
- **Bonus di armonia fuori tonalità** (0–10, predefinito 0): con quanta forza il pianificatore viene spinto verso accordi
  presi in prestito e fondamentali fuori dalla tonalità principale. Questi due agiscono sulle scelte del pianificatore, quindi si vedono come
  una differenza negli accordi del piano più che come una differenza netta all'ascolto. Confronta nella finestra
  Partitura.
- **Le voci seguono le indicazioni** (una casella sotto il riquadro del testo, che compare quando il testo ha un'indicazione di voce come
  `[male voice]`; attiva per un take nuovo): la melodia di ogni riga indicata si sposta di ottave fin dove canta la voce che
  la sua indicazione nomina. Vedi [Il testo](#the-words).
- **Segui esattamente questa struttura** (una casella sotto il riquadro del testo, non in Avanzate; canzoni; disattivata per impostazione predefinita): il piano scrive esattamente le sezioni che il testo nomina, in
  ordine, e nessun'altra. Disattivata, il pianificatore dà forma alla canzone da sé e spesso aggiunge un'intro, un outro o un
  interludio, o tralascia una sezione. Un piano può comunque finire prima dell'elenco.
- **Le sezioni iniziano diversamente** (Segui l'armonia, Sempre, Mai): se una sezione può iniziare con gli stessi
  accordi della precedente. *Segui l'armonia* lo attiva da Colorata in su e lo lascia spento sotto; *Sempre* e
  *Mai* decidono per questo take a qualsiasi livello, per confrontare due piani con e senza.
- **Volume di destinazione:** il livello a cui un take viene normalizzato. Vale solo quando la normalizzazione è attiva.
- **Dissolvenza finale** (secondi, predefinito 3): la durata della dissolvenza quando un take viene tagliato al limite di
  durata.
- **Campionamento** (chiuso in fondo alla finestra): i valori di campionamento del planner e della fase musicale, temperature, top_p, top_k e repetition_penalty, per chi li vuole in numeri. Ogni casella lasciata vuota segue la Varietà del piano (il planner) o l’Interpretazione (la fase musicale) e ne mostra il valore in grigio; un valore scritto sostituisce solo quello, e la scheda mostra allora *(personalizzato)* accanto a Piano o Interpretazione. I valori sono salvati con la take e il suo file di ricetta. Valori lontani dai preset possono far scrivere al planner una partitura che non si riesce a renderizzare.

### Cosa mettere nel riquadro Stile {#what-to-put-in-the-style-box}

YuE2 lo legge come la descrizione di una registrazione, quindi descrivi una registrazione. Lingua, genere, voce,
strumenti, atmosfera, tempo e produzione, più o meno in quest'ordine, tutto in una frase. Gli elenchi di tag sciolti
funzionano peggio, e i marcatori di sezione come `[Verse]` vanno nel testo, non qui.

I chip **Voce** qui sotto scrivono nello stile per te: femminile, maschile o duetto, e un carattere
come soffiata o graffiante. Sono una scorciatoia di scrittura, e puoi modificare il risultato a mano.

**Suoni**, sotto la casella, offre strumenti, modi di suonare, generi, produzione e ritmo. Fai clic su uno per aggiungerlo allo stile, di nuovo per toglierlo, e usa le sue quattro barre per dire quanto lo vuoi, da Discreta a Protagonista. Gli strumenti sono in gruppi come Synth, Archi e Ottoni: fai clic su un gruppo per aprirlo. Anche ciò che scrivi nella casella compare lì. Per ricavare lo stile da una registrazione, vedi [Estrarre lo stile](#extracting-the-style).

### Abbozzare il testo {#drafting-the-lyrics}

**La struttura.** Sopra il riquadro del testo, finché non contiene parole, una canzone ha una **struttura** da costruire, come uno strumentale: un elenco di sezioni che puoi riordinare, togliere e aggiungere (intro, strofa, pre-ritornello, ritornello, ponte, interludio, outro).

- **Parti da…** la riempie con una forma comune, e il suggerimento di ogni forma dice a cosa si adatta.
- Un **interludio** è un passaggio strumentale: chi scrive mette il suo tag su una riga a sé, e il pianificatore lo suona con la voce strumentale.
- **Metti le sezioni nel riquadro del testo** inserisce i tag come sezioni vuote sotto cui scrivere a mano.
- Appena il riquadro ha parole, il testo è ciò che viene cantato e la struttura si fa da parte.

**Scrivi testo**, accanto al riquadro del testo, chiede di cosa parla la canzone e scrive parole per le sezioni che hai costruito.

- **Versi per strofa o ritornello** stabilisce quanto è lunga ciascuna: più versi in una sezione fanno una canzone più lunga, perché il pianificatore scrive all'incirca tanta musica quante sono le parole.
- Lo stile sopra dà l'atmosfera.
- Gemma scrive la bozza sullo stesso motore, e arriva nel riquadro con un titolo se non ne avevi dato uno; un [LLM esterno](#external-llm) può scriverla invece, configurato nelle Impostazioni.
- La finestra si chiude appena la bozza parte, e il progresso compare accanto al riquadro del testo.

I pulsanti dell'editor del testo aggiungono anche queste sezioni, oltre alle indicazioni di voce (+ Uomo, + Donna, + Entrambi).

**Come suonano i versi** stabilisce il ritmo e la rima a cui mira chi scrive, da *Naturale* (predefinito) a *Breve e incisivo* o *Lungo e scorrevole*: [Le parole](#the-words) elenca ogni scelta.

È una prima bozza. I versi hanno metrica e rima, ma un modello ricorre a immagini familiari, e niente controlla se un verso è già di qualcun altro. Leggila e falla tua prima di pianificare.

---

## Scrivere una canzone da un prompt: tutte le opzioni {#writing-a-song-from-a-prompt-every-option}

**+ Canzone** ha ormai molte opzioni. Nessuna è obbligatoria: uno stile e un po' di testo bastano, come in
[La tua prima canzone](#your-first-song). Questo capitolo le passa tutte nell'ordine in cui le mostra l'editor,
nelle sue tre colonne (la canzone, il testo e il suono), e poi cosa fare dopo il piano. Finisce con una
tabella dei desideri comuni, come una canzone più lunga o un ritornello che suoni diverso dalla strofa.

Le colonne si possono allargare o restringere: trascina la barra tra due di esse (compare quando il mouse è sullo spazio tra le due) e fai doppio clic su di essa per tornare alle larghezze consuete. Le larghezze restano salvate in questo browser. In una finestra stretta le colonne si dispongono una sopra l’altra.

### La canzone {#the-song}

- **Titolo.** Facoltativo. Se resta vuoto, si usa la prima riga del testo.
- **Stile.** L'elenco **Scegli uno stile…** ha 200 punti di partenza, dall'afrobeats allo zydeco, in ordine alfabetico.
  Sceglierne uno riempie il riquadro Stile con una descrizione completa, che puoi poi modificare. I chip qui sotto sono dieci
  avvii rapidi per una canzone: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B e dance pop. Vedi [Cosa mettere nel riquadro Stile](#what-to-put-in-the-style-box).
- **Scrivi stile.** Scrivi una breve idea nel riquadro Stile e premi **Scrivi stile** accanto a **Scegli uno stile…**
  per espanderla in un prompt di stile YuE2 ricco e dettagliato che copre sottogenere ed epoca, strumenti specifici e
  tecniche esecutive, groove ritmico e di basso, tempo, colore armonico, carattere di produzione, atmosfera e
  interpretazione vocale (o strumenti solisti in modalità Strumentale). Usa l'LLM scelto in Impostazioni: il tuo LLM
  esterno parte subito senza aspettare dietro un render, mentre Gemma locale si mette in coda sulla GPU e si scarica al
  termine. La parola chiave di una LoRA di stile attiva viene mantenuta all'inizio.
- **Salvare uno stile tuo.** **Salva**, accanto all'elenco, salva ciò che c'è nel riquadro Stile con un nome che
  scegli tu. La prima voce dell'elenco, **Stili salvati**, apre quelli che hai salvato; il cestino accanto a uno lo elimina, e la
  ricerca dell'elenco li trova insieme ai 200. Salvare con un nome già usato sostituisce quello stile. La parola chiave di una
  LoRA di stile non viene salvata, e viene rimessa per la LoRA scelta quando usi lo stile.
- **Un tempo nello stile è solo un suggerimento.** Il pianificatore di solito sceglie il suo. Per fissare il tempo, usa **Blocca tempo** in
  Avanzate.
- **Voce.** I chip scrivono una voce (femminile, maschile, duetto e un carattere) nello stile per te.
- **LoRA di stile.** In fondo alla colonna del suono. Vedi [LoRA di stile](#style-loras).

### Il testo {#the-words}

**La struttura.** Sopra il riquadro del testo, finché non ha parole, c'è un elenco di sezioni: l'ordine che
la canzone seguirà. Ogni riga si può cambiare in un'altra sezione, spostare su o giù (o trascinare), o togliere, e i
chip sotto l'elenco aggiungono una sezione. Le sezioni sono intro, strofa, pre-ritornello, ritornello, ponte, interludio e outro.
Un **interludio** è un passaggio strumentale: non ha parole, e il pianificatore lo suona con la voce strumentale.
(`solo` non è una sezione che il pianificatore conosca; l'interludio è il modo di chiederne uno.)

**Parti da…** riempie l'elenco con una forma comune. Passa il mouse su un'opzione per vedere a cosa si adatta:

| Forma | Sezioni | Adatta a |
|---|---|---|
| Strofa, ritornello, ponte | strofa, ritornello, strofa, ritornello, ponte, ritornello | la canzone classica: pop, rock, country |
| Breve | strofa, ritornello, strofa, ritornello | folk, punk, primo rock and roll |
| Intro e outro | intro, strofa, ritornello, strofa, ritornello, outro | ballate, soft rock, cantautori |
| Storia | strofa, strofa, ritornello, strofa, ritornello, outro | canzoni narrative, folk, country |
| Pop con pre-ritornello | strofa, pre-ritornello, ritornello, strofa, pre-ritornello, ritornello, ponte, ritornello | pop moderno, dance-pop, pop rock |
| Prima il gancio | ritornello, strofa, ritornello, strofa, ritornello, ponte, ritornello | pop dell'era dello streaming, indie pop |
| Breve e semplice | strofa, ritornello, strofa, ritornello, ritornello | punk, garage rock, rockabilly |
| Hip-hop | intro, strofa, ritornello, strofa, ritornello, strofa, outro | rap, hip-hop, trap, R&B |
| Doppio ponte | strofa, ritornello, strofa, ritornello, ponte, ponte, ritornello, ritornello | power ballad, rock progressivo e sinfonico |
| Interludio | strofa, ritornello, interludio, strofa, ritornello, ponte, ritornello | rock, pop rock, indie |
| Tutte le parti | intro, strofa, pre-ritornello, ritornello, interludio, strofa, pre-ritornello, ritornello, outro | pop, dance-pop |

**Quante sezioni.** Il pianificatore di solito scrive da 8 a 10 sezioni qualunque cosa chieda il testo, quindi un elenco di più
di 10 viene condensato e le parole delle sezioni che scarta non vengono cantate. Il costruttore lo segnala quando l'elenco è
così lungo. Una canzone non si allunga aggiungendo sezioni; ognuna diventa solo più breve. Vedi
[Allungare la canzone](#making-the-song-longer).

**Metti le sezioni nel riquadro del testo** inserisce le sezioni come tag vuoti, pronti per scriverci sotto a mano. Appena il riquadro ha
parole, viene cantato il testo, e il costruttore si fa da parte.

**Scrivi testo.** Descrivi di cosa parla la canzone e un modello scrive parole per le sezioni che hai costruito. Chiede
tre cose:

- **Versi per strofa o ritornello** (4, 6 o 8; 6 per impostazione predefinita). Più righe in una sezione danno una canzone più lunga,
  perché il pianificatore scrive più o meno tanta musica quante sono le parole. Un'intro, un ponte o un outro restano su 2–4 righe,
  e un interludio non ne ha.
- **Come suonano i versi.** L'elenco mostra le sillabe che ogni riga cerca. Il vecchio autore produceva quasi sempre le stesse
  righe rimate di otto sillabe, e questo lo cambia:

| Opzione | Cerca | Cosa ottieni |
|---|---|---|
| Naturale (predefinito) | 3-13 sillabe | Un misto di righe brevi e lunghe, qualche rima, nessuna pulsazione fissa |
| Rima regolare | 6-10 sillabe | Righe uguali che rimano a coppie: la forma tradizionale, e ciò che faceva prima l'autore |
| Ritmo parlato | 5-14 sillabe | Colloquiale e ritmico, come il parlato o il rap, con rime interne |
| Rima libera | 4-13 sillabe | Alcune rime, alcune assonanze, alcune nessuna, e righe di lunghezza diversa |
| Breve e incisivo | 3-6 sillabe | Righe brevi e frasi ripetute |
| Lungo e fluido | 10-14 sillabe | Righe lunghe che scorrono come un pensiero |

  L'ultima scelta viene ricordata. Sono obiettivi, non garanzie: un modello linguistico li segue da vicino agli
  estremi (breve e incisivo, lungo e fluido) e più liberamente nelle sfumature.
- **La richiesta** stessa, con parole tue, e lo stile qui sopra, che dà l'atmosfera. La richiesta si salva con il take,
  così aprire un take e premere **Scrivi testo** mostra di cosa si chiedeva che parlasse, pronta da cambiare e riscrivere.

La bozza arriva nel riquadro del testo, e la finestra si chiude appena inizia. È una prima bozza: leggila e falla
tua.

**Segui esattamente questa struttura** (la casella sotto il riquadro del testo, disattivata per impostazione predefinita). Il pianificatore prende i tag
di sezione del testo come orientamento, e da sé scrive una forma propria: spesso aggiunge un'intro e un outro,
scambia un ponte con un interludio e una strofa, o condensa un elenco lungo. Con questa attiva, il piano scrive esattamente le
sezioni che il testo nomina, in quell'ordine, e nessun'altra. Non può aggiungere un'intro o un outro che tu non
abbia messo. Il pianificatore decide comunque com'è la musica e quando inizia ogni sezione. Vale solo per le canzoni.

**Chi canta ogni riga: indicazioni di voce.** Una riga da sola tra parentesi quadre che nomina una voce dice chi canta le
righe seguenti, fino alla prossima indicazione o alla prossima sezione:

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

Scrivi un'indicazione come `[male voice]`, `[female voice]` o `[both voices]`, ciascuna su una riga a sé tra parentesi quadre.

- L'editor del testo ingrandito ha i pulsanti **+ Uomo**, **+ Donna** e **+ Entrambi** nell'intestazione per inserirle al cursore.
- Sono le forme con cui la funzione è stata provata, insieme a `vocal` per `voice` (`[female vocal]`) e `[male and female voices]` per entrambi.
- Puoi aggiungere parole tue dopo una virgola, come in `[female voice, soft and close]`; non cambiano chi canta.
- Una sezione senza indicazione è lasciata al pianificatore.
- Vengono lette anche altre grafie, perché testi scritti altrove non siano ignorati: `[man]`, `[woman]`, `[duet]`, un'indicazione nel tag di una sezione come `[Verse 2 - female vocal]`, e un'indicazione tra parentesi tonde, `(female voice)`. Le quadre sono l'abitudine più sicura: le parole tra parentesi tonde di solito sono cori, e potrebbero essere cantate.

**Un'indicazione da sola non decide la voce.** Chi canta dipende soprattutto da quanto è alta la melodia scritta: lo stesso verso un'ottava sopra lo canta una donna, e al pianificatore piace scrivere una strofa su due ottave, cambiando ogni quattro versi o giù di lì, chiunque sia indicato.

- **Le voci seguono le indicazioni** (una casella sotto il riquadro del testo, visibile appena il testo ha un'indicazione; attiva per un nuovo take) mantiene le indicazioni: quando il piano viene scritto, ogni tratto indicato della melodia è spostato di ottave intere dove canta quella voce, in basso per un uomo e in alto per una donna. Nient'altro cambia nel piano.
- Si ripete prima di ogni generazione, quindi segue un cambio nelle parole o nella partitura.
- Nella pagina Partitura, **Voci secondo le indicazioni** fa lo stesso una volta sulla partitura nel riquadro, per un take fatto senza la casella; salva la partitura e generala.

Tre cose da sapere:

- **Chi canta una riga è ancora in parte fortuna.** Con la melodia al suo posto, la maggior parte delle righe va alla voce
  indicata, ma un render può comunque darne una all'altra voce. Renderizza di nuovo con un altro seed, o usa
  **Prova ancora**.
- **Entrambe** mette la riga dove canta una donna e lascia la seconda voce al render, che spesso ne aggiunge una
  in un ritornello. Chiede un duetto più che crearlo: quanto senti della seconda voce cambia da un
  render all'altro. Non c'è ancora modo di scrivere due cantanti su una riga senza che il testo ne soffra.
- Un take fatto prima che esistesse questa casella mantiene la partitura com'è; spuntala, o usa **Voci secondo le indicazioni**, per sistemarla.

**Scrivere a mano.** Il pulsante Espandi apre un editor a tutta grandezza con pulsanti per intro, strofa, pre-ritornello,
ritornello, ponte, interludio, outro e strumentale. Una sezione è una riga come `[Verse]` seguita dalle sue righe; un
tag senza righe sotto, come `[Interlude]`, è un passaggio strumentale.

### Il suono {#the-sound}

- **Armonia** (il cursore): quanto sono audaci gli accordi. Una canzone nuova parte da **Varia**, con l'interpretazione
  su **Ampia** (e **Standard** per le cover): nei nostri test questa coppia ha dato le versioni musicalmente più interessanti, quindi è un buon punto di partenza. Sposta
  l'uno o l'altra come preferisci. I take esistenti mantengono ciò con cui sono stati fatti. Da solo, il pianificatore tende a scrivere un loop di
  quattro accordi e usarlo in ogni sezione, e ogni livello lo allontana un po' di più da questo. I livelli si sommano
  l'uno all'altro:

  | Livello | Cosa fa agli accordi | Sceglilo quando |
  |---|---|---|
  | Familiare | Niente: gli accordi di YuE2, spesso un solo loop per tutta la canzone | Ti piace la prima idea del pianificatore, o vuoi l'accompagnamento più semplice |
  | Varia | Scoraggia la ripetizione esatta degli accordi appena usati, quindi li ricolora (un F, poi un Fmaj7) ma resta nella tonalità | Il loop suona troppo uguale e vuoi che la canzone resti convenzionale |
  | Colorata | Lo stesso, più forte: strofa e ritornello si separano, con accordi più ricchi. Una sezione inoltre non può iniziare con gli stessi accordi della precedente, così un ritornello non inizia più come la sua strofa | Vuoi che il ritornello sia uno slancio, non una ripetizione. Un buon primo passo |
  | Avventurosa | Scoraggia le *fondamentali* usate di recente, non solo le grafie, quindi l'armonia deve viaggiare, e prende in prestito accordi fuori dalla tonalità | Vuoi movimento e sorpresa, e starai attento a un accordo che suona strano |
  | Fuori tonalità | Audace, con un'attrazione per accordi fuori dalla tonalità | Esperimenti. Mettiti in conto di scartare qualche piano |

  Da Colorata in su, le scelte degli accordi escono più diverse da una sezione all'altra: più accordi diversi in una
  canzone, più schemi di quattro battute che non si ripetono, e meno ritornelli che copiano l'inizio della strofa. Il piano resta
  una canzone normale, quindi vale la pena provare uno o due livelli più su prima di ricorrere a una Varietà del piano più sfrenata.
  In **Avanzate**, **Le sezioni iniziano diversamente** si può mettere su *Sempre* o *Mai* per provare un piano con e senza
  la regola del ritornello; il predefinito, *Segui l'armonia*, è attivo da Colorata in su. Uno stile come la trap o l'ambient è spesso
  basato sui loop per natura, quindi aspettati un cambiamento minore che nel pop o nel rock. Vedi [Armonia](#harmony) per le misure.
- **Varietà del piano.** Con quanta libertà il pianificatore scrive tutto il resto. Vedi [Varietà del piano](#plan-variety).
- **Interpretazione.** Come vengono suonate le note nel render. Vedi [Interpretazione](#interpretation).
- **Durata massima.** Il momento più tardi in cui la canzone può finire. Vedi [Durata](#length).
- **Modalità.** *Completo* mantiene gli accordi del piano; *melodia* lascia libero l'accompagnamento. *Senza partitura*, per le canzoni, non scrive
  alcun piano: vedi [Una canzone senza partitura](#a-song-with-no-score).
- **Seed**, e **mantieni questo seed**. Vedi [Il seed, e riprodurre un take](#seed-and-reproducing-a-take).
- **Rifinitura di produzione** e **Normalizza il volume.** Vedi [Rifinitura della produzione](#production-polish).
- **Renderizza appena il piano è pronto**, accanto al pulsante in fondo alla finestra, fa il piano e il render
  senza fermarsi in mezzo. All'inizio è spuntato, e l'editor ricorda la tua scelta. Togli la spunta per leggere prima il
  piano.
- **Avanzate** (il pulsante dell'intestazione): passi di diffusione, Segui lo stile/CFG, Evita, Blocca tonalità, Blocca tempo, la partitura più lunga,
  limite di permanenza su un accordo, bonus di armonia esterna, Sezioni che iniziano diversamente, loudness obiettivo e la dissolvenza finale. Vedi
  [Impostazioni avanzate](#advanced-settings).
- **Mastering** (il pulsante alla sua sinistra, oppure premi **M**, quando il take ha suono) apre il rack di mastering sopra l'editor per il take che contiene. Il pulsante è verde finché il rack cambia il suono del take. Passa tra i bus **Master** e **Voce** nella barra sotto l'intestazione per modellare l'intero mix o elaborare separatamente la voce isolata con i controlli live **Livello della voce** (da -12 a +12 dB), **Sfondo** (da -12 a +6 dB) e **Solo** solo in ascolto (i take con voce registrata, inclusi i take con armonia vocale, conservano automaticamente le loro metà voce e base prima del mix; gli altri take cantati usano stem separati oppure offrono **Crea gli stem**). I moduli del rack, in ordine:

  1. **Soppressore di rumore e gate DS-201** (sotto)
  2. Un EQ in stile 1073
  3. Un equalizzatore parametrico
  4. Un compressore
  5. **501 Chorus Echo** (sotto)
  6. Un allargatore stereo (bus Master)
  7. **Riverbero di mastering 480L** (sotto)
  8. **Spazio 3D** (bus Master, sotto)
  9. Un limitatore

  Ogni modulo si ripiega sulla sua barra con la freccia a sinistra, e il take ricorda quali sono ripiegati. Manopole e fader si regolano facendo clic e trascinando in verticale (**Maiusc** per il controllo fine, doppio clic per ripristinare), così lo scorrimento a due dita sul trackpad scorre sempre il rack in modo pulito.

  **Motore DSP (`WEBAUDIO | WASM`).** Il selettore nell'intestazione del rack è impostato per impostazione predefinita su **WASM**, che esegue l'intera catena di mastering (soppressore di rumore e gate DS-201, EQ 1073 e parametrico a 7 bande a 64 bit con oversampling 2x, compressore FET 76-LN a latenza zero, 501 Chorus Echo, Vintage Stereo Imager, riverbero algoritmico 480L e limiter brickwall true-peak 670 con oversampling 4x e misurazione LUFS e true-peak ITU-R BS.1770-4) in un singolo passaggio AudioWorklet Rust WebAssembly. Puoi tornare a **WEBAUDIO** in qualsiasi momento per confrontare; su HTTP remoto in chiaro (dove i browser disattivano AudioWorklet), il rack ripiega automaticamente su Web Audio.

- **Soppressore di rumore e gate DS-201**, primo nella catena sia sul bus Master sia sul bus Voce (sia in WASM sia in Web Audio), combina due stadi indipendenti di controllo del rumore con 6 preset di fabbrica:
  - **DE-NOISER:** un riduttore di rumore adattivo a banda larga rispettoso della musica per fruscio continuo, ronzio e aria ambientale, con modalità di intervento **BROAD** (spettro completo), **HISS** (fruscio ad alta frequenza di nastro, microfono e aria) e **HUM+HISS** (ronzio di rete a 50/60 Hz, rombo e fruscio in alto proteggendo il nucleo vocale), profondità **SUPPRESS** (`0-100%`), soglia di sensibilità **FLOOR** (da `-75` a `-20 dB`) e un misuratore LED live della riduzione in dB.
  - **KEY FILTER:** modella il segnale di trigger sidechain con **LO CUT** (da `20 Hz` a `2 kHz`, per escludere il rientro di cassa e basso) e **HI CUT** (da `500 Hz` a `20 kHz`, per escludere il rientro di hi-hat e piatti), più **KEY LISTEN** solo in ascolto live per isolare il segnale filtrato mentre regoli i tagli (mai impresso nelle esportazioni).
  - **DYNAMICS:** passa da un **EXPANDER** discendente fluido a ginocchio morbido a un **GATE** con isteresi a doppia soglia, con **THRESH**, **RATIO / HYST**, **RANGE** (limite di attenuazione da `-80` a `0 dB`), **ATTACK**, **HOLD**, **RELEASE**, spie a semaforo **CLOSED / HOLD / OPEN** e un misuratore live di attenuazione.

  **L'equalizzatore parametrico.** Ognuna delle sue sette bande è un punto sul grafico:

  - Trascina un punto in orizzontale per la frequenza, e in su o in giù per il guadagno.
  - Gira la rotella sopra di esso per la larghezza; un doppio clic lo rimette a posto.
  - La striscia sotto il grafico imposta il tipo della banda scelta (taglio bassi, shelf bassi, campana, notch, shelf alti, taglio alti) e la accende o spegne.
  - **Piatto** riporta ogni banda a 0 dB, e il pulsante nell'angolo del grafico cambia quanti decibel mostra.

  **Tasti.** Con il rack aperto, la barra spaziatrice riproduce e mette in pausa il take, **M** chiude il rack e le frecce ci si muovono e regolano il volume, come nella pagina principale. Esc chiude il rack, e di nuovo chiude l'editor.

- **501 Chorus Echo**, tra il compressore e l'allargatore/il riverbero su entrambi i bus Master e Voce, modella una classica unità di eco a nastro, chorus stereo BBD e riverbero a 3 molle:
  - Pulsante **CHORUS** + manopola **INTENSITY**: chorus stereo fluido a doppia fase.
  - Pulsanti **ECHO** e **S on S**: delay a nastro a 4 testine (**MODE** da 1 a 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) più la testina Sound-on-Sound extra-lunga (da `0,55 s` a `1,8 s`), con saturazione del nastro, attenuazione delle alte frequenze nel feedback, lieve wow e flutter, **REPEAT / SINGLE** (feedback contro slapback singolo), **DIRECT ON/OFF** kill-dry e **SYNC** opzionale agganciato al BPM rilevato del take (da `1/16` a `1/2`).
  - **REVERB** (**VOLUME** da `OFF` a `100%`): riverbero a vasca a 3 molle, più **TONE** solo sul segnale wet (**BASS** e **TREBLE**, ±10 dB), barra LED del livello in ingresso e 8 preset di fabbrica.

- **Riverbero di mastering 480L**, tra l'allargatore e Spazio 3D, aggiunge uno spazio da studio vintage pensato per il mastering: 6 algoritmi base (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* e *Room*), 32 preset classici del banco 480L v3.0 e da mastering con pulsanti <strong>&lt;</strong> / <strong>&gt;</strong>, filtri HPF e LPF pre-riverbero con pendenza commutabile a 12/24 dB/ott, matrici di ingresso e uscita Mid/Side, un **Ducker dinamico wet** pilotato dal segnale dry con misuratore di riduzione del guadagno a 8 LED, ampiezza stereo (0–150%) e un **Mono-Maker** a 24 dB/ott, mix Dry/Wet a fase lineare con **Scala Mastering** (corsa fine 0–10%), **Delta (Solo Wet)** e passaggio tra la vista classica **LARC** a 6 fader e la **Vista Mastering** tutto-in-uno.

- **Spazio 3D**, un modulo del rack tra il riverbero e il limitatore, colloca il take intorno a te per le cuffie, in uno di due modi:

  | Da | Che cosa regoli |
  |---|---|
  | **Mix** | Due altoparlanti virtuali davanti (**Larghezza**) e due dietro (**Posteriore**), con **Surround** che stabilisce quanto della larghezza e dell'ambienza del mix suona da quelli dietro; trascina anche gli altoparlanti sul cerchio. **Altezza** li alza tutti e **Ambiente** aggiunge un breve ambiente. |
  | **Stem** | Ogni stem del take è collocato da solo: scegline uno sotto il cerchio, poi trascina intorno al cerchio per collocarlo, e la rotella lo allarga. **Crea gli stem** apre la finestra Stem quando il take non ne ha. |

  **Davanti**, **Ampia** e **Intorno** regolano tutto in una volta. Ciò che senti è per le cuffie e non fa mai parte del file del take. Per tenerlo:

  - **Scarica**, sotto Cuffie, lo salva come WAV.
  - **FLAC** e **AC-3**, sotto Altoparlanti 5.1, salvano il take per altoparlanti surround (dagli stem, ciascuno va agli altoparlanti ai due lati di dove è collocato).
  - La finestra Salva del take offre gli stessi download finché il suo Spazio è attivo.

### Allungare la canzone {#making-the-song-longer}

La durata di una canzone la stabilisce il suo piano, e il render segue la durata del piano. Ecco cosa la sposta:

| Per ottenere… | Fai così |
|---|---|
| Una canzone più lunga | Dai più righe a ogni sezione (**Versi per strofa o ritornello**: 6 o 8) |
| Una canzone più lenta e più lunga | Imposta un **Blocca tempo** in Avanzate. Lo stesso piano a meno BPM dura di più |
| Una canzone più lunga aggiungendo sezioni | Non funziona: un piano ha circa 8–10 sezioni, quindi di più si accorciano o vengono condensate |
| Più di quanto il piano consenta | Scrivi un piano nuovo; le durate variano molto tra esecuzioni con lo stesso testo |
| Una canzone che finisca alla fine del suo testo | Alza il limite di durata solo se viene tagliata; il limite è un tetto, non un obiettivo |

### Dopo il piano {#after-the-plan}

- **Renderizza questa partitura** crea un take nuovo ogni volta che il take aperto ha già audio, così un render non sovrascrive mai uno
  che vuoi confrontare. Un take che non ha ancora audio viene completato.
- **Mantieni questa melodia** (dopo aver cambiato il testo di un take): canta la partitura del take con il nuovo testo, come take nuovo. La
  melodia non può guadagnare sezioni né note, quindi se il tuo testo ha più sezioni della melodia, o molte più o molte meno
  sillabe di quante note abbia (righe lunghe su una melodia fatta per righe brevi, o brevi su una fatta per righe lunghe), la
  casella si deseleziona da sola e viene scritto un piano nuovo, con una riga che dice perché. Vedi [Stessa melodia, nuovo testo](#same-tune-new-words).
- **Filtrare la libreria.** I pulsanti **Canzone**, **Cover** e **Strumentale** accanto ai filtri mostrano solo quei
  tipi nello spazio aperto; scegline più d'uno, o nessuno per tutti i tipi.

---

## Leggere e correggere il piano {#reading-and-fixing-the-plan}

Il piano è scritto in **notazione ABC**: musica come testo semplice, lettere al posto dei puntini su un pentagramma.
Chris Walshaw la ideò all'inizio degli anni Novanta per spedire melodie folk via e-mail, ed è rimasta.

Non devi saperla leggere. L'app mostra lo stesso piano come **sigle degli accordi** e come vera **notazione
su pentagramma** sotto l'editor, e **Piano roll** apre il tutto a piena grandezza. Ma il testo è ciò che YuE2
ha scritto e da cui renderizza, quindi vale la pena sapercisi muovere.

### Leggere un piano {#reading-a-plan}

Un piano inizia con un'intestazione, una lettera e due punti per riga:

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Riga | Significa |
|---|---|
| `X:1` | il numero della melodia. Ogni file ABC ne inizia con uno |
| `M:4/4` | il metro — quattro movimenti per battuta |
| `L:1/32` | la durata unitaria: una lettera da sola dura una biscroma |
| `Q:1/4=120` | il tempo — una semiminima a 120 battiti al minuto |
| `V:` | dichiara una voce. YuE2 ne scrive due, una linea vocale e una strumentale |
| `K:D#m` | la tonalità, re diesis minore. `K:` va sempre alla fine dell'intestazione |

Poi la musica vera e propria:

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **Le note sono lettere.** `d16` è un re che dura 16 unità. Le minuscole suonano un'ottava sopra le maiuscole,
  e `'` o `,` le spostano ancora.
- **`-` lega** una nota alla successiva, così suonano come una sola.
- **`z` è una pausa**, con una durata come una nota. Una `Z` maiuscola è una pausa di battuta intera.
- **Gli accordi stanno tra virgolette doppie**, come `"D#m"`, e vanno davanti alla nota su cui iniziano. È questo
  che modifica **trova e sostituisci**.
- **`|` è una stanghetta**, e **`%` apre un commento** — così si segnano le sezioni:
  `% intro`, `% verse`, `% chorus`.

Quindi quel frammento dice: re diesis minore, quattro quarti, 120 battiti al minuto, e durante l'intro la
voce tace portando l'accordo, mentre lo strumento suona un re e un la legati, poi sol e la.

Due conseguenze pratiche. **Modificare gli accordi è sicuro** anche se le note sembrano oscure — sono solo
le parti tra virgolette, e tutto il resto può restare com'è. E **se modifichi il piano, il render
usa ciò che hai modificato**, quindi correggerne uno è spesso più veloce che ritirare finché ne esce uno buono.

### Ascoltarlo {#hearing-it}

La scheda **Notazione** ha un lettore sopra i pentagrammi. Premi **Riproduci** per sentire il piano così come è nel
riquadro, modifiche comprese, per giudicare a orecchio una melodia di cui dubiti prima di spenderci un
render. Le note che suona si evidenziano man mano, e il suo controllo del tempo cambia solo l'anteprima,
non la partitura. Avviarlo ferma ciò che stava suonando la barra del lettore, perché due cose insieme non
servono a nessuno, e chiudere la finestra — o passare a Accordi o Testo — lo ferma pure, così nulla resta
a suonare senza un comando a portata di mano.

**Strumenti** suona ogni voce con uno strumento che lo stile nomina, invece di un pianoforte dall'inizio alla fine:

- Uno stile che dice *electric guitar, drums* si sente con una chitarra, i suoi accordi suonati da un'altra, e un basso sotto. Una linea cantata è resa da una voce, e la melodia di uno strumentale no.
- Uno stile che nomina la batteria riceve anche una parte di batteria, scritta sul metro della partitura — un backbeat per il rock, il quattro quarti dritto per la dance, un ride per il jazz, qualcosa di più rado per una ballata — e suona dall'inizio alla fine, dato che la partitura non ha sezioni in cui tacere.
- La riga accanto al lettore dice cosa ha scelto, e togliere la spunta torna al pianoforte che sentiresti altrimenti.

È una lettura dello stile, non della generazione: YuE2 decide l'esecuzione vera e aggiunge parti che la partitura non ha mai avuto, quindi prendilo come il piano suonato con i colori giusti più che come il suono del take.

**Scarica MIDI** salva la partitura per una DAW:

- Ogni parte è una traccia a sé, sul suo canale, con lo strumento usato dall'anteprima impostato su quel canale: la linea vocale, la linea strumentale e, a meno che tu non tolga la spunta a **Accordi**, le sigle degli accordi come parte di accordi con il suo basso accanto (l'unico posto dove l'armonia è scritta in note), e la batteria sul canale 10 quando lo stile la chiede.
- Gli strumenti sono numeri di programma General MIDI, quindi la tua DAW li suona con i suoi suoni, e il tempo e il metro sono nel file.
- Un piano che cambia metro a metà è scritto nel metro con cui inizia — solo quello viene registrato — mentre le note mantengono le loro durate.

Cliccare una nota sul pentagramma porta il cursore sull'ABC che l'ha scritta.

**Fuori estensione.** Una partitura con una nota sopra o sotto ciò che questi strumenti possono suonare è suonata spostata di ottave intere finché ci sta, e la riga accanto al lettore dice di quanto; il pentagramma, il file MIDI e la partitura stessa non cambiano. Gli strumenti non hanno tutti la stessa estensione — un basso scende molto più giù di un pianoforte —, per questo c'è la riga quando una partitura viene spostata. Una partitura senza note non ha niente da suonare e lo dice.

**I suoni.** Il lettore ha bisogno dei suoi campioni di note, che non fanno parte dell'app: ogni strumento è di circa 7 MB, scaricato dalla sua fonte la prima volta che un'anteprima lo usa e tenuto nella libreria, così dopo funziona offline. **Riproduci** scarica ciò che serve alla partitura attuale e poi parte, e **Scarica i suoni** scarica lo stesso senza riprodurre, per chi preferisce averlo pronto prima.

### Il piano roll {#the-piano-roll}

Fai clic su **Piano roll**, in cima all'editor, per vedere e modellare la melodia su una griglia di altezze e tempo invece di modificare lettere ABC. **Fatto** lo chiude.

La partitura è mostrata a livelli: **Voce** (la melodia cantata, azzurro), **Strum.** (lo strumento, ambra), **Armonia** (verde) e **Accordi** (tenui, dietro la melodia). **Livello**, in alto a sinistra, sceglie su cosa lavori. In **Tutti** puoi selezionare e modificare tutto, e una nuova nota va nel livello dell'ultima nota su cui hai fatto clic. In un altro si può selezionare solo quel livello, le nuove note vanno lì e il resto è sbiadito. L'occhio accanto a un livello lo nasconde, l'altoparlante lo silenzia. Scegliere un livello non cambia nessuna nota: **Sposta in…** mette le note selezionate in un altro.

La corsia **Vocal** è una sola linea cantata: un render ne canta la melodia, quindi le note sovrapposte (un’armonia scritta sopra la melodia) non vengono cantate, e il piano roll lo segnala accanto a tonalità e tempo. Una nota sovrapposta non riceve una parola propria e le parole successive restano al loro posto. Per le armonie, chiedile nello stile (ad esempio «vocal harmonies» o «backing vocals»).

La corsia **Harmony** (verde) contiene l’armonia che scrivi tu, solo sulle parole che scegli: fino a tre note impilate sulla melodia. Resta nella partitura ma non viene mai inviata a YuE2: quando la take è renderizzata, la canta la voce stessa della take, una copia della voce principale riaccordata su ogni nota scritta (vedi [Armonia vocale](#vocal-harmony)). Una nota scritta suona solo mentre canta la voce principale, con il suo ritmo e le sue parole. **Sposta in Armonia**, accanto all’avviso sulle note impilate, lascia la melodia nella corsia Vocal e sposta le note impilate su di essa nella corsia Harmony.

#### Modificare le note {#editing-notes}

- **Aggiungere una nota:** Fai clic su un punto vuoto della griglia. La nota suona subito e dura quanto l'ultima che hai allungato o accorciato, altrimenti un passo della **Griglia**.
- **Selezionare note:** Fai clic su una nota, oppure tieni premuto <kbd>Shift</kbd> o <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> e fai clic su più note. Trascina un riquadro su uno spazio vuoto per selezionare un passaggio. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> su macOS) o **Seleziona tutto** seleziona tutto nel livello su cui lavori, o l'intera partitura in **Tutti**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> o **Dal cursore ▶** seleziona dalla testina alla fine.
- **Spostare note:** Trascina di lato una nota selezionata per cambiare quando suona, o su e giù per cambiarne l'altezza. Tutto ciò che è selezionato si muove con lei, parole comprese. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> sposta le note selezionate di un semitono, <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> su macOS) di un'ottava.
- **Cambiare la durata:** Trascina il bordo destro di una nota. Se ne hai selezionate più di una, si allungano o si accorciano tutte della stessa misura. La **Griglia** (nota da 1/32, 1/16, 1/8 o 1/4) è il passo con cui le note si spostano e si allungano.
- **Eliminare note:** Fai clic destro o doppio clic su una nota. Per eliminarne più di una, selezionale e premi <kbd>Delete</kbd> o <kbd>Backspace</kbd>. Se in **Tutti** elimini la fine di un brano, spariscono anche gli accordi e i nomi delle sezioni sopra le battute rimaste vuote.
- **Copiare, tagliare, incollare e ripetere:** Seleziona delle note, che diventano bianche, e premi <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) o **Copia**. <kbd>Ctrl</kbd>+<kbd>X</kbd> le taglia. <kbd>Ctrl</kbd>+<kbd>V</kbd> o **Incolla** le mette dalla battuta in cui si trova la testina, sopra ciò che c'era, e <kbd>Ctrl</kbd>+<kbd>D</kbd> le ripete subito dopo. Le loro parole le seguono, e in **Tutti** anche i loro accordi. Una sezione intera mantiene il suo nome dove la incolli. Se la incolli alla fine del brano, le sue parole vengono aggiunte anche alla fine del testo.
- **Annulla e ripeti:** ogni modifica, spostamento, ridimensionamento, aggiunta ed eliminazione di una nota finisce nella cronologia. Premi <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) per annullare, e <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> o <kbd>Ctrl</kbd>+<kbd>Y</kbd> per ripetere.
- **Ascoltare i tasti:** clicca un tasto della tastiera di pianoforte a sinistra per sentirne l'altezza.
- **Massimizzare:** clicca **Massimizza** nella barra in alto per allargare il piano roll a tutta la larghezza della finestra del browser.

#### Linea del tempo, sezioni e accordi {#timeline-sections-and-chords}

In alto ci sono i numeri di battuta con le sezioni, e sotto gli accordi. Fai clic o trascina in una delle due righe per spostare la testina.
- **Dare un nome a una sezione:** Fai clic destro o doppio clic nella riga dei numeri di battuta, scrivi il nome (`intro`, `verse`, `chorus` e così via) e premi <kbd>Enter</kbd>.
- **Aggiungere o cambiare un accordo:** Fai clic destro o doppio clic nella riga degli accordi e scrivi il nome, per esempio `Am7` o `G/B`. <kbd>Enter</kbd> lo conferma, <kbd>Tab</kbd> passa all'accordo successivo ed <kbd>Escape</kbd> lascia tutto com'era.
- **Spostare un accordo:** Scegli **Accordi** come livello. Ogni accordo si seleziona, trascina, copia ed elimina intero.
- **Armonizzare le battute vuote (Riempi i vuoti):** clicca **Riempi i vuoti** nella barra degli strumenti per riempire le battute vuote dell'accompagnamento strumentale con note generate dalla progressione di accordi.
- **Togliere le battute vuote (Compatta i vuoti):** clicca **Compatta i vuoti** per togliere le battute vuote e silenziose in entrambe le voci, spostando a sinistra le note e gli accordi successivi per eliminare buchi indesiderati nell'arrangiamento.

#### Suonare una melodia {#playing-a-tune-in}

- **Un pianoforte sulla tastiera del computer:** Premi **Tastiera**. La fila centrale di lettere suona i tasti bianchi, quella sopra i neri, e <kbd>Z</kbd> e <kbd>X</kbd> scendono e salgono di un'ottava. Le lettere compaiono sul pianoforte a sinistra. Premi di nuovo **Tastiera** per riavere le scorciatoie.
- **Una tastiera MIDI:** Collegala, premi **MIDI** e consentila se il browser lo chiede. Suona e registra come le lettere, con il suo pedale sustain, e la volta dopo viene ritrovata da sola. Il pulsante c'è in Chrome, Edge e Firefox, sul PC su cui gira Yeufonic.
- **Registrare:** Premi il pulsante di registrazione accanto a **Riproduci**. Dopo una battuta di clic, ciò che suoni viene scritto dalla testina in poi, al passo più vicino della **Griglia**. Il pulsante dice in quale livello va: **● Registra Voce** per la melodia cantata, **● Registra Strum.** per uno strumento. Prende il posto di ciò che quel livello aveva lì, e un solo Annulla lo toglie.
- **Che cosa ne fa la take:** Il canto segue la melodia in **Voce**. Quello che c'è in **Strum.** è una guida: YuE2 sceglie lo strumento e lo suona a modo suo, e una linea semplice si sente più chiaramente di tante note insieme. **Armonia** è cantata dalla voce della take stessa, quindi si sente solo mentre si canta.

#### Partire da una melodia tua {#starting-from-your-own-tune}

Apri il piano roll in una nuova canzone o in un nuovo strumentale ancora senza partitura, e disegna o registra una melodia. Premi **Fatto**, poi **Renderizza questa partitura**: la take mantiene la tua melodia, e una canzone ci canta sopra le tue parole. In una canzone lascia una o due battute prima del canto, perché YuE2 spesso canticchia o salta le prime parole quando si canta dal primo tempo.

#### Far scrivere il resto a YuE2 {#letting-yue2-write-the-rest}

**Continua** mantiene tutto ciò che precede la battuta in cui si trova la testina, nota per nota, e fa scrivere a YuE2 il resto della partitura, fino alla fine del tuo testo o della struttura di uno strumentale. Fai clic in alto per scegliere la battuta. Premilo di nuovo per un'altra versione, o annulla per tornare indietro. Senti il risultato quando renderizzi la partitura.

- **Per finire una melodia iniziata:** scrivi prima tutto il testo, con i tag delle sezioni, così YuE2 sa che cosa deve ancora venire.
- **Per allungare una canzone finita:** aggiungi le nuove sezioni al testo, elimina il finale strumentale se c'è, e premi **Continua**.
- **Ascolta la parte nuova:** le parole non escono sempre chiare. In quel caso prova un'altra versione.

#### Testo e karaoke {#lyrics-and-karaoke-tracking}

Nella parte bassa del piano roll, una traccia del testo dedicata allinea ogni sillaba alla melodia vocale:
- **Controllo unificato Abbina testo:** Il pulsante diviso **Abbina testo** sceglie automaticamente la sorgente migliore per la partitura corrente: **Allinea alla registrazione** per una cover con parole rilevate dalla registrazione, **Allinea alla take** per una take renderizzata da prompt, oppure **Allinea alla melodia** senza riferimenti audio. Fai clic sulla freccia **▾** accanto al pulsante per scegliere manualmente **Allinea alla registrazione**, **Allinea alla take** o **Allinea alla melodia** in qualsiasi momento.
- **Attiva/ripristina:** Una volta applicato, il pulsante si evidenzia e mostra **Allineato alla registrazione**, **Allineato alla take** o **Allineato alla melodia**. Un altro clic (oppure **Ripristina originale** dal menu **▾**) riporta il testo a com’era prima.
- **Allinea alla registrazione:** Posiziona ogni parola sulla nota in cui viene cantata nella registrazione usando i tempi rilevati e la griglia dei battiti (inclusi cambi di tempo a metà brano, intro vuote e lunghi interludi). Le parole perse si collocano tra gli ancoraggi vicini e quelle non cantate vengono omesse senza spostare il resto.
- **Allinea alla take:** Posiziona ogni parola sulla nota effettivamente cantata nella take renderizzata, usando i battiti della take e ancoraggi a tratti dopo i lunghi interludi. La prima volta separa e ascolta la voce, operazione che può richiedere alcuni minuti; poi è rapido. Le parti improvvisate o saltate restano vuote invece di spargere parole casuali. Richiede una take con audio in una lingua compresa da Whisper.
- **Allinea alla melodia:** Allineamento melodico per frasi che distribuisce il testo senza tempi audio, rispettando pause e silenzi e dividendo correttamente le parole multisillabiche.
- **Cori ed echi tra parentesi:** Le frasi tra parentesi cantate su note vocali trascritte compaiono tra parentesi nel piano roll per poterle vedere e modificare; le righe parlate sopra le pause vengono omesse.
- **Modificare le sillabe:** Fai clic su una parola della striscia (o seleziona una nota cantata e premi <kbd>L</kbd>) e scrivi. <kbd>Tab</kbd> passa alla nota successiva. Più parole, o sillabe con trattini (`Hel- lo world`), riempiono anche le note seguenti.
- **Evidenziazione al passaggio del mouse:** passare il mouse su un'etichetta del testo evidenzia la nota corrispondente nella griglia, e passarlo su una nota vocale evidenzia la sua etichetta sotto.
- **Pallina del karaoke:** durante la riproduzione, una pallina animata salta su ogni nota mentre viene cantata, e la sillaba attiva e la nota della griglia si illuminano in tempo reale.
- **Le parole come sono cantate:** Mentre riproduci **Con la take**, la striscia mostra ogni parola quando si sente nella take, con quella cantata illuminata. La prima volta la take viene ascoltata, come per **Allinea alla take**. Quando fermi, tornano le parole delle note.

#### Riproduzione e accompagnamento armonico {#playback-and-harmony-accompaniment}

Premi <kbd>Space</kbd> o clicca **▶ Riproduci** per iniziare a riprodurre dal cursore. La linea di riproduzione scorre sulla griglia, aggiornando battuta, movimento e contatore del tempo trascorso.

- **Clic udibile (metronomo):** la riproduzione include per impostazione predefinita un clic udibile, con un colpo di woodblock accentato sul primo movimento di ogni battuta e clic più morbidi sugli altri. Premi <kbd>C</kbd> o <kbd>M</kbd> (o clicca **Clic** nella barra di trasporto) per attivare o disattivare il metronomo in qualsiasi momento.
- **Accompagnamento armonico degli accordi:** la riproduzione sintetizza caldi pad di accordi polifonici direttamente dalla progressione di accordi della partitura. Anche quando le tracce vocale o strumentale tacciono, lo spazio armonico resta musicale e caldo invece di cadere in un silenzio morto. Premi <kbd>H</kbd> (o clicca **Accordi** nella barra di trasporto) per attivare o disattivare l'accompagnamento degli accordi.
- **Spostarsi per battute:** premi <kbd>Freccia sinistra</kbd> e <kbd>Freccia destra</kbd> per tornare indietro e andare avanti di una battuta, o <kbd>Home</kbd> per tornare direttamente all'inizio.
- **Riproduci con:** il menu accanto a **Chords** riproduce l’audio insieme al piano roll dal cursore. **Con la take** riproduce la take stessa; **Con la registrazione** riproduce la registrazione da cui è nata una cover o uno strumentale, seguendo i suoi battiti così che un tempo suonato resti a tempo. Utile per una canzone che non conosci.
- **Separa L/R:** Accanto al menu **Riproduci con**, attiva lo stereo separato durante la riproduzione **Con la take** o **Con la registrazione**. Note MIDI, clic e accordi del piano roll vanno sul canale sinistro e l’audio della take o della registrazione sul canale destro, rendendo immediato verificare la sincronizzazione a orecchio. Può essere attivato o disattivato dal vivo durante la riproduzione.
- **Suono del roll:** il menu in alto sceglie lo strumento con cui suona il piano roll. La prima volta i suoi suoni vengono scaricati (meno di 10 MB) e conservati.

#### Scorciatoie da tastiera {#keyboard-shortcuts}

| Tasto | Azione |
|---|---|
| <kbd>Space</kbd> | Riproduci / pausa |
| <kbd>Freccia sinistra</kbd> | Indietro di una battuta |
| <kbd>Freccia destra</kbd> | Avanti di una battuta |
| <kbd>Home</kbd> | Torna all'inizio (battuta 1) |
| <kbd>C</kbd> o <kbd>M</kbd> | Attiva / disattiva il clic udibile (metronomo) |
| <kbd>H</kbd> | Attiva / disattiva l'accompagnamento degli accordi |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Elimina le note selezionate |
| Clic destro | Elimina la nota sotto il puntatore |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Sposta le note selezionate di un semitono su o giù |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Sposta le note selezionate di un'ottava su o giù |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Copia, taglia o incolla le note selezionate |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Ripete le note selezionate subito dopo |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Annulla l'ultima modifica |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Ripeti |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Seleziona tutto nel livello |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Seleziona tutto nel livello dalla testina in poi |
| <kbd>+</kbd> o <kbd>=</kbd> | Aumenta la scala orizzontale |
| <kbd>-</kbd> o <kbd>_</kbd> | Riduci la scala orizzontale |
| <kbd>0</kbd> | Scorri fino alle note (adatta la vista) |
| <kbd>L</kbd> | Modifica il testo della nota vocale selezionata |
| <kbd>Escape</kbd> | Annulla la selezione, o chiudi la finestra della partitura |

### Armonia {#harmony}

Da solo, YuE2 tende a scrivere un loop di quattro accordi e restarci. Il cursore **Armonia** lo allontana
dagli accordi appena usati, senza rompere la struttura della canzone.

| Livello | Cosa ottieni |
|---|---|
| Familiare | Gli accordi di YuE2. Spesso un solo loop per tutta la canzone |
| Varia | Evita di ripetere gli stessi accordi. Resta nella tonalità |
| Colorata | Strofa e ritornello ricevono progressioni diverse, con accordi più ricchi. Una sezione non può iniziare come la precedente |
| Avventurosa | Tiene l'armonia in movimento e prende in prestito accordi fuori dalla tonalità |
| Fuori tonalità | Audace, e si allontana di più dalla tonalità |

**Scrivi un nuovo piano** usa la posizione attuale del cursore, così puoi ritirare con lo stesso testo e accordi più
audaci e confrontare.

Questo è stato misurato, non supposto — un solo testo, due stili, tre seed ciascuno:

| | Familiare | Varia | Colorata | Avventurosa | Fuori tonalità |
|---|---|---|---|---|---|
| Accordi diversi in una canzone | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Battute con un accordo fuori tonalità | 0% | 0% | 0% | 13% | 24% |
| Schemi di quattro battute che non si ripetono | 29% | 38% | 50% | 63% | 64% |

Ogni piano, a ogni livello, ha mantenuto sezioni e accordi validi. Chiedere un'armonia audace nel
testo dello stile invece — “jazz harmony”, “borrowed chords” — non ha avuto alcun effetto misurabile.

### Varietà del piano {#plan-variety}

In *Avanzate*, **Varietà del piano** stabilisce con quanta libertà scrive il pianificatore. Dove l'Armonia agisce sugli
accordi, questa agisce su tutto: melodia, struttura e durata.

- **Tranquilla:** la più stabile. Pochi accordi, e una melodia che non si allontana.
- **Normale:** il valore predefinito.
- **Vivace:** qualche accordo e qualche svolta in più.
- **Audace:** un'armonia più ricca, circa tre volte il vocabolario di accordi normale, mentre la melodia resta
  riconoscibilmente dello stesso tipo.
- **Bizzarra:** irrequieta. Gli accordi cambiano di continuo, e la melodia salta tra registri da una
  sezione all'altra. Per canzoni strane e stravaganti.
- **Sfrenata:** la più irrequieta di tutte, e può cambiare tonalità a metà.

### Una canzone senza partitura {#a-song-with-no-score}

**Senza partitura**, la terza scelta di **Modalità**, canta il testo senza alcun piano: YuE2 scrive la melodia e
gli accordi mentre canta, come faceva lo YuE originale, e la canzone viene renderizzata subito con **Canta senza partitura**.
Spesso suona piuttosto diversa da una canzone pianificata.

Ciò che orienta un piano qui non ha su cosa agire, quindi **Armonia**, **Varietà del piano**, **Mantieni questa melodia** e **Segui esattamente questa struttura**
si attenuano mentre è scelta, e non c'è partitura da leggere o modificare. YuE2 decide
la durata, fino al limite. Blocca tonalità e Blocca tempo gli arrivano solo come parole nello stile. Canta di nuovo,
Variazioni, Prova ancora e il nuovo testo funzionano tutti, ognuno cantato di nuovo senza partitura. **Scrivi un nuovo piano** dà al take una
partitura, e Modalità torna su *completo*. È solo per canzoni da un prompt: una cover è la partitura della sua registrazione, e uno
strumentale ne ha bisogno per tenere fuori la voce. Entrambi i motori possono farlo.

---

## Renderizzare {#rendering}

### Interpretazione {#interpretation}

La partitura stabilisce le note. L'**interpretazione** stabilisce come vengono suonate.

| Interpretazione | Cosa senti |
|---|---|
| Standard | La lettura abituale di YuE2 |
| Serrata | più controllata e rifinita |
| Sciolta | più grezza e spontanea |
| Posata | libera di ripetere una figura e restare su un groove |
| Irrequieta | tiene le parti in movimento, evita di ripetersi |
| Ampia | cerca suoni meno ovvi |

### Variazioni {#variations}

Il pulsante a scintilla di una scheda renderizza **la stessa partitura e lo stesso seed** nelle altre
interpretazioni. Poiché cambia solo l'interpretazione, ciò che senti tra loro è
l'interpretazione — non un altro tiro di dadi. Ognuna è un take a sé, intitolato
*Night drive · Loose* e salvato dentro il take da cui è nato (vedi **Take dentro un take**,
in La libreria). La finestra ha un proprio limite di durata, che parte da quello dell'editor e vale solo
per questi take. Se la take ha valori della fase musicale impostati in Avanzate → Campionamento, una spunta li mantiene su ogni variazione, al posto di quelli di ciascuna interpretazione; senza spunta, ognuna si sente con la sola interpretazione.

### Prova ancora {#try-more}

Il pulsante del dado di una scheda renderizza **la stessa partitura e lo stesso testo di nuovo come diversi take nuovi**, da
ascoltare insieme. Variazioni cambia solo l'interpretazione e mantiene il seed; questo cambia il
tiro:

- **Nuovi seed:** un seed nuovo per ciascuno, tutto il resto uguale.
- **Intensità del Pianificatore:** per un take con una LoRA di stile che ha una metà pianificatore, lo stesso seed con
  altre intensità del Pianificatore (la sua è esclusa). Il pianificatore cambia l'esecuzione stessa, non solo
  la voce, quindi funziona come un altro seed.

I take nuovi sono intitolati *Night drive · try 1* o *Night drive · planner 0.60* e salvati dentro
il take da cui sono nati, il cui pannello si apre per mostrarli man mano che finiscono. Per sentirli l'uno contro
l'altro, premi **Seleziona tutto** mentre il pannello è aperto e poi **Confronta**. La finestra ha un proprio
limite di durata, che parte da quello del take.

### Il seed, e riprodurre un take {#seed-and-reproducing-a-take}

Ogni take registra il suo seed e ogni impostazione che gli ha dato forma. La scheda li nomina, cliccare una scheda
li mostra nel pannello del take, e aprirla nell'editor ricarica tutto. **Ancora** apre
l'editor esattamente con questo, seed compreso, per riprodurre un take che ti è piaciuto, e cambiare un'impostazione alla volta su uno che ti è quasi
piaciuto.

Nei menu dell'editor, passare il mouse su un'interpretazione mostra cosa fa.

Spunta **mantieni questo seed** per mantenere lo stesso seed tra un render e l'altro; senza spunta, ogni render ne estrae uno
nuovo. Una volta messa o tolta la spunta, resta così per ogni take che apri o inizi.

Un render usa ciò che mostra l'editor: lo stile, la LoRA di stile e le sue intensità, il limite di durata, la modalità,
l'interpretazione e il seed, anche quando si renderizza di nuovo la partitura stessa di un take.

### Stessa melodia, nuovo testo {#same-tune-new-words}

Il pianificatore legge tutto il testo prima di scrivere una nota, quindi lo stesso seed dà lo stesso piano solo
con lo stesso testo. Cambia una riga e il piano successivo è una melodia nuova: un'altra melodia, spesso un'altra
tonalità e un altro tempo, e la voce cambia con loro.

Per tenere una melodia che ti piace:

1. Apri il take e cambia il testo. **Mantieni questa melodia** compare sotto il testo, spuntato, e il pulsante principale diventa **Canta con il nuovo testo**.
2. Cambia prima tutto il resto che vuoi: lo stile, il LoRA e le sue intensità, il limite di durata, l'interpretazione. Lascia spuntato il seme per tenere la voce il più vicina possibile.
3. Premi **Canta con il nuovo testo**. La partitura del take viene cantata con il nuovo testo, come nuovo take accanto all'originale, che resta com'è.

Togli la spunta a **Mantieni questa melodia** per scrivere invece un nuovo piano, e una nuova melodia, per il testo.

Un testo nuovo che mantiene il numero di sillabe dei versi vecchi si adatta meglio alla melodia. Quando non si adatta, **Mantieni questa melodia** si toglie da sé con una riga che dice perché, e viene scritto un nuovo piano per il testo. Rimettila per cantare comunque la melodia. Il testo non si adatta quando ci sono:

- **Più sezioni, o molte più sillabe di quante note abbia la melodia:** versi lunghi su una melodia fatta per versi brevi escono ripetuti o tagliati.
- **Molte meno sillabe:** versi brevi su una melodia fatta per versi lunghi lasciano note in avanzo, che chi canta riempie con parole sue.

### Armonia vocale {#vocal-harmony}

YuE2 canta una sola linea. **Armonia vocale**, nella pagina Partitura dell’editor di un brano o di una cover finiti,
aggiunge voci d’armonia alle sezioni che scegli, cantate dalla voce stessa della take:

1. Scegli le voci per una sezione: **Terza sopra**, **Terza sotto**, **Sesta sotto**, **Quinta sopra**,
   **Ottava sotto** o **Raddoppio** (la stessa linea cantata di nuovo, come una voce raddoppiata: la voce principale stessa, un po’ in ritardo, che oscilla nel tempo e nell’intonazione come una copia su nastro, così da sentirsi come una seconda voce invece di fondersi con la principale). Fino a tre per sezione (o quante ne consente **Voci di armonia per sezione** nelle Impostazioni, da una a sei); una terza sopra e una
   sesta sotto nei ritornelli sono un buon inizio.
2. Ogni voce scelta ha un **Livello** rispetto alla voce principale e un **Panorama**, il suo posto da sinistra a
   destra. Valgono in ogni sezione in cui la voce canta; un doppio clic riporta un cursore al suo valore. Se ne
   rilasci uno mentre un ascolto suona, prosegue con il nuovo mix.
3. **Voce principale**, sopra le voci, è la voce stessa della take nella nuova take. Il suo **Livello** la abbassa
   (fino a −6 dB) o la alza (fino a +3 dB), con le sue armonie, per una take la cui voce è troppo in avanti; il suo
   **Panorama** la sposta dal centro.
4. Una sezione con **Raddoppio** ha un’**Apertura**: quanto sono distanti lì la voce principale e il raddoppio. A 0 %
   il raddoppio sta con la voce principale; salendo, la principale va a sinistra e il raddoppio a destra, fino a tutto
   a sinistra e tutto a destra al 100 %, come in molti dischi degli anni Sessanta. Si aprono da dove il **Panorama**
   della voce principale la mette, quindi il raddoppio non ha un Panorama suo.
5. Su una take con audio, **Ascolta** riproduce una sezione con la sua armonia come l'avrà la nuova take (la prima
   volta attende che la voce sia separata), oppure senza armonia quando non è scelta nessuna voce così puoi confrontare
   con l'originale (attivare o disattivare le voci durante l'ascolto commuta dal vivo alla stessa posizione). **Crea
   take con le nuove armonie** crea la nuova take, una take a sé nello stesso spazio, e questa resta com'è. **Renderizza
   questa partitura**, **Canta con il nuovo testo** e **Scrivi un nuovo piano** portano con sé nella nuova take anche le
   armonie di sezione scelte (le selezioni parola per parola vengono azzerate per il nuovo ritmo; usa **Togli tutto**
   per lasciarle spente). Come con **Renderizza questa partitura**, l'editor si chiude e la nuova take è scelta nella
   libreria mentre viene creata; modificala per cambiarne di nuovo le armonie. Una sezione con armonia è evidenziata; il
   suo **Svuota** le toglie l'armonia, e **Togli tutto** la toglie da tutte le sezioni.

**Scegliere le parole.** In una take con il suo audio, una voce può cantare solo alcune parole di una sezione:

1. Premi il pulsante **Testo** di una sezione (prima di scegliere le voci, per preselezionare quali parole canteranno
   eventuali armonie applicate, oppure dopo aver scelto le voci per regolare ciascuna voce separatamente). La prima
   volta la take viene ascoltata (dopo aver separato la voce) per trovare dove viene cantata ogni parola, e il riquadro
   lo indica mentre attende.
2. Il testo della sezione appare nelle sue righe, con una fila per ognuna delle sue voci, nel colore di quella voce.
   Una parola accesa è una che la voce canta.
3. Premi una parola per attivarla o disattivarla per quella voce, o trascina lungo una fila per fare lo stesso con
   ogni parola su cui passi. **Tutti** e **Nessuno** impostano l'intera fila.
4. **Ascolta** riproduce la sezione con le parole scelte, e **Crea take con le nuove armonie** crea la take con esse.

Finché non cambi una fila, la sua voce canta tutta la sezione, e una fila senza parole accese lascia la voce in
silenzio lì. Così una voce può portare un intero ritornello mentre un'altra entra solo a fine riga. Le parole seguono
il canto e non la partitura, e sono sempre scritte come nel tuo testo; se cambi il testo, vengono abbinate di nuovo.
Una sezione dove non si canta nulla mostra *Qui non si canta* al posto delle voci, e una senza testo non ha il
pulsante **Testo**.

**Una take ancora da renderizzare** riceve la sua armonia durante il render, nella stessa take: una nuova canzone o
cover, o una take con il piano scritto. Scegli le voci prima di premere il pulsante principale. Con una partitura
nell'editor (quella di una cover, o un piano scritto) scegli per sezione della partitura; con il piano ancora da
scrivere, per sezione del testo, dai suoi titoli ([verse], [chorus] e così via), e un'armonia su *Chorus 2* va sul
secondo ritornello che il piano scrive. Se il piano non ha quella sezione, o l'armonia non è stata aggiunta, lo dice
la scheda della take. Senza partitura, l'armonia è su tutta la canzone.

**Note scritte nel piano roll.** Una sezione la cui [corsia Harmony](#the-piano-roll) ha note mostra *Note scritte nel piano roll* al posto delle voci: lì le note scritte vengono cantate al loro posto, con livello e pan di **Note scritte**. Su una take con il suo audio, scrivile nel piano roll, ascolta una sezione con **Audizione**, e **Crea take con le nuove armonie** crea la nuova take, che le conserva nella sua partitura; se la partitura ha anche altre modifiche, vengono cantate quando viene renderizzata. Una take ancora da renderizzare le canta al render, senza voci da scegliere.

**Chi la canta.** Su una take cantata con una voce registrata, spuntare **Canta l'armonia con la voce di YuE2** fa
cantare l'armonia a YuE2, dal suo render prima della voce registrata, per un altro cantante dietro la voce principale.
Non c'è altro da scegliere sulla voce dell'armonia: dipende dalla sua altezza.

L’armonia parte dalla voce della take: in una take cantata con una voce registrata, il canto di quella voce, così
com’è nel mix; in ogni altra, la voce separata dalla canzone. Una copia viene riaccordata nota per nota sull’armonia,
con gli intervalli nella tonalità del brano. Solo le frasi cantate delle sezioni scelte ricevono un’armonia, un po’
staccata dalla voce principale perché suoni come un secondo cantante con la stessa voce. Un’armonia segue il ritmo e
le parole della voce principale: non può cantare un’altra linea. In una take finita molto prima della sua partitura,
le ultime sezioni possono non combaciare con l’audio. Una take con armonia si apre con le scelte con cui è stata
fatta, e un’altra armonia fatta da essa riparte dalla take senza armonia. Dove la linea cantata non si può seguire
(una parte a più voci, o una take ruvida), l’armonia viene omessa invece di essere riaccordata su una nota sbagliata,
e la scheda della take dice dove. Con una voce registrata, un’armonia è pulita solo quanto il canto di quella voce:
una voce addestrata su registrazioni chiare dà un’armonia pulita, e ogni ruvidità passa nell’armonia, dove un livello
più basso ne nasconde quasi tutta.

**Stem d’armonia.** Su una take con un’armonia fatta qui, la finestra **Estrai stem** ha **armonie**, spuntata: ogni
voce d’armonia diventa uno stem a sé (*harmony-third-above* e così via, e *harmony-lane-1* per una linea della corsia
Harmony), lungo quanto il brano e muto dove non canta, con il suo livello e panorama, asciutto: senza riverbero, per i
tuoi effetti. Lo stem della voce è allora la sola voce principale, separata dalla take prima della sua armonia, così
gli stem insieme formano la take, pronti per una DAW: nello zip e nel download per DAW.

### Rifinitura della produzione {#production-polish}

**Rifinitura di produzione** applica la LoRA del decodificatore Realaudio di Mothersuperior. YuE2 così com'è suona spesso inscatolato
nei medi; questa separa più nettamente strumenti e voci. Attiva per impostazione predefinita.

### Durata {#length}

Il limite di durata è un tetto rigido, non un obiettivo. YuE2 decide quando finisce una canzone, e di solito finisce
da sola; il limite ferma quella che non lo fa. Parte da 360 secondi, o da ciò che dice **Durata massima di un nuovo take**
in Impostazioni. Poi fa spazio alla musica, così una canzone lunga non viene tagliata:

- A una **canzone o strumentale da un prompt** il limite viene alzato quando si scrive il piano, se il piano
  è più lungo: alla durata del piano con circa dieci secondi di margine. Non viene mai abbassato.
- Con una **registrazione** scelta, per una cover o uno strumentale, il limite segue la partitura della registrazione,
  arrotondato per eccesso allo stesso modo.
- Uno **spartito che scrivi, incolli o modifichi tu** viene misurato allo stesso modo quando viene renderizzato, e il limite sale per contenerlo.

Un limite che scrivi tu resta come lo hai impostato, e la pagina Partitura dice allora quando un piano è più lungo.

Quando una canzone non finisce come dovrebbe:

- **Un piano molto più lungo del suo limite** (più di un terzo oltre, e oltre otto minuti) non viene preso come canzone e viene riscritto.
- **Una generazione che continua oltre la sua partitura** fino al limite viene sfumata negli ultimi secondi invece di essere tagliata, e la sua scheda dice che è arrivata al limite.
- **Una generazione che finisce prima che inizi l'ultima sezione della sua partitura** (ancora più rara) viene generata ancora una volta con un nuovo seme prima di dirla finita. Se anche quella si ferma presto, la scheda dice che si è fermata prima dell'ultima sezione: premi di nuovo **Renderizza** per un altro tentativo.

---

## Fare una cover di una registrazione {#covering-a-recording}

1. Trascina un file audio, fino a 2 GB. Viene salvato una volta e ne viene calcolato l'hash, così lo stesso file non viene mai
   salvato due volte. Va bene anche un file video (MP4, MOV, MKV, WebM e simili): se ne conserva solo il suono, come FLAC.
2. Premi **Trascrivi**. SheetSage2 scrive la melodia e gli accordi nel riquadro della partitura. Questo viene
   messo in cache per registrazione, così fare un'altra cover della stessa canzone lo salta.
3. Correggi ciò che ha sentito male.
4. Aggiungi un testo, scegli uno stile, premi **Crea cover**.

Per fare la cover di una registrazione che hai già, apri l'elenco delle registrazioni e scrivi parte del suo nome: la ricerca trova registrazioni e canzoni dei corpus allo stesso modo, e Invio sceglie la prima.

**Tempo**, sotto la registrazione, è la velocità della cover. Parte dal tempo della registrazione, e quello che scrivi vale solo
per la prossima cover: **Torna a … BPM** torna a quello della registrazione. Se la partitura dura molto più o molto meno della
registrazione, il tempo è stato probabilmente letto male, e **Usa … BPM** lo corregge in modo definitivo.

Una cover segue la melodia e gli accordi dell'originale mentre lo stile decide tutto il resto, ed è
ciò che la rende una cover e non una copia.

### Registrare una melodia tua {#recording-a-tune-of-your-own}

> [!NOTE]
> Quanto bene viene rilevata una melodia dipende dalla registrazione, e un piano costruito attorno a essa può comunque sbagliare o
> divagare: scrivi un piano nuovo, o registra di nuovo la melodia.

In modalità **Cover**, **Registra melodia** apre il registratore. Scegli cosa stai registrando in **Ingresso**:

- **Voce:** canta o canticchia in un microfono. **Autotune** può agganciare la registrazione a una tonalità e una scala; il
  pulsante di una registrazione alterna tra la versione intonata e l'originale così senti cosa ha fatto.
- **Strumento:** suona la melodia su uno strumento, per esempio una chitarra collegata a un'interfaccia audio.
  Suonala **nota per nota**: la linea che suoni diventa la melodia che viene cantata, e gli accordi
  strimpellati non danno una melodia da cantare. Scegli l'interfaccia in **Dispositivo**, e in **Canale** il lato
  a cui è collegato il tuo strumento (l'ingresso 1 di un'interfaccia è di solito **Sinistro**). Alza **Guadagno d'ingresso**
  per uno strumento debole, tenendo il misuratore fuori dal CLIP. L'autotune non è offerto: uno strumento è già
  intonato. Yeufonic ricorda queste scelte in questo browser.

Il metronomo, il conto alla rovescia e l'ascolto in cuffia funzionano allo stesso modo per entrambi. **Usa per la cover** salva la
registrazione come registrazione, marcata **MIC** o **INST** nell'elenco. Trascrivila come qualsiasi registrazione; una
melodia registrata viene trascritta solo come melodia, perché accordi indovinati da una melodia isolata resterebbero in
ogni ritornello di una canzone fatta con essa (una registrazione trascritta prima di questo mantiene i suoi accordi finché non
viene trascritta di nuovo). Da dieci a trenta secondi di melodia sono più che sufficienti.
**Estrai il testo** non è offerto per una registrazione di strumento, perché non ci sono parole da sentire: usa
**Scrivi testo**.

**Ti senti in ritardo?** Il browser aggiunge un piccolo ritardo tra ciò che canti o suoni e ciò che
senti in cuffia. Se la tua interfaccia audio ha il monitoraggio diretto (a latenza zero), usalo
e spegni il **Monitor** del registratore, così ti senti direttamente dall'interfaccia, e una volta
sola. Usa cuffie con il filo: il Bluetooth aggiunge un ritardo suo.

#### Espandere a canzone completa {#expand-to-full-song}

Una melodia registrata dura di solito solo qualche battuta. **Sviluppa in canzone completa** fa pianificare a YuE2 un'intera canzone
con la tua melodia dentro: il piano è nella tonalità, nel metro e nel tempo della tua melodia, ogni ritornello (o ogni strofa,
se lo scegli) contiene la tua melodia, e il resto della canzone viene scritto attorno. Poi viene renderizzata
come cover della tua registrazione.

- **Prendi la melodia da:** una registrazione breve si usa per intero. In una più lunga la melodia è il suo ritornello (o la sua
  strofa), se la partitura ne segna le sezioni. Puoi scegliere un'altra sezione, o tutta la registrazione.
- **Cantata da:** un uomo o una donna. La tua melodia si sposta di ottave intere fin dove canta quella voce,
  perché l'ottava in cui è scritta la melodia decide chi la canta. Se lo stile non nomina alcun cantante,
  la voce gli viene aggiunta.
- **Accordi:** una melodia da sola torna spesso dal trascrittore senza accordi. Yeufonic le dà allora
  accordi a partire dalle sue stesse note, così il pianificatore ha un'armonia da seguire. Gli accordi che scrivi nella
  partitura della registrazione vengono mantenuti.
- **La tua melodia** è sempre la partitura della registrazione, anche se l'editor mostra un take fatto a partire
  da essa.
- **Struttura della canzone:** usata quando il riquadro del testo è vuoto. Con parole nel riquadro, le loro sezioni sono
  la struttura, e serve un **[Chorus]** (o un **[Verse]**) in cui mettere la tua melodia.
  La finestra dice all'incirca quanto durerebbe la canzone.
- **Testo:** un canticchiare si può pianificare senza testo. Una melodia suonata su uno strumento ha bisogno di un testo per
  essere cantata, quindi scrivilo prima: **Scrivi testo** lo abbozza per te.
  Se nel riquadro ci sono solo le parole della tua melodia, scegli comunque la struttura, e **Scrivi il resto** prepara una bozza per le
  altre sezioni, da leggere e cambiare.
- **Stile e impostazioni:** lo stile è all'inizio quello dell'editor, e uno scelto qui vale solo per questa canzone. Tutto il
  resto è come impostato nella pagina Cover, ad esempio una LoRA di stile, una voce registrata o Avanzate+.

### File MIDI e cover {#midi-files-and-covers}

> [!NOTE]
> I file MIDI servono a generare take diversi, spesso stravaganti, di melodie originali.

Oltre ai file audio registrati, puoi trascinare o caricare file MIDI standard (`.mid`, `.midi`) direttamente in modalità **Cover**.

Quando si carica un file MIDI:
- **Trascrizione automatica della partitura:** Yeufonic analizza tracce e canali per individuare la melodia vocale principale, l'accompagnamento e la progressione di accordi, li trascrive in notazione ABC e li carica direttamente nel piano roll. Lead di sintetizzatore o melodie vocali sequenziate in registri più gravi vengono trasposti automaticamente in un'ottava naturale da cantare.
- **Testo incorporato:** gli eventi di testo o di lyrics incorporati nella sequenza MIDI vengono estratti e allineati alle sillabe della melodia.
- **Dove cadono le battute:** un file MIDI non ha stanghette proprie, e alcuni iniziano con la prima parola sul movimento *prima* del battere. Yeufonic legge batteria e basso per trovare la vera stanghetta e, quando il file inizia con quell'anacrusi, mette le prime parole in una battuta breve a sé così gli accordi e i segni di battuta cadono dove cadono quelli della canzone. Un file senza uno schema chiaro di batteria e basso viene lasciato com'è.
- **Testo incollato:** le parole che incolli vengono adattate a tutta la melodia in una volta, una sillaba per nota, e le note in più restano sulla sillaba precedente. Le righe finiscono dove la melodia tace e iniziano dove inizia una frase, così una sezione più lunga o più breve dei titoli del testo non sposta più il resto. Se le parole sono più lunghe di quanto la melodia possa portare, le ultime righe vengono lasciate fuori.
- **Ascolto completo con SoundFont:** il lettore sintetizza l'arrangiamento MIDI in audio ad alta fedeltà con **FluidSynth** e SoundFont General MIDI (`.sf2`). L'uscita viene normalizzata sul picco così registrazioni MIDI multitraccia deboli suonano presenti e chiare senza distorsione.
- **Scegliere i SoundFont:** in **Impostazioni** puoi scegliere il tuo banco SoundFont `.sf2` attivo preferito (come *Arachno SoundFont 1.0* o *JNS-GM 2.0*). Altri file `.sf2` messi in `data/models/soundfonts/sf2/` vengono rilevati automaticamente.
- **Ritocchi nel piano roll:** apri il **Piano roll** per rivedere o modificare le note, scegliere quale traccia fa da melodia vocale principale, armonizzare i buchi dell'accompagnamento con **Riempi i vuoti**, o allineare un testo appena incollato con **Abbina testo**.

### Fare una cover di una canzone di un corpus {#covering-a-song-from-a-corpus}

L'analisi di un corpus ha già fatto ciò che serve a una cover: la partitura, le parole sentite nella canzone e
la voce separata. Così, sotto le tue registrazioni, l'elenco offre **Dai tuoi corpus**, raggruppato per
corpus, con la tonalità e il tempo di ogni canzone, e un filtro per uno grande. Scegli una canzone e diventa subito una
delle tue registrazioni, con la sua partitura e il suo testo, e nulla viene eseguito di nuovo. Le parole vengono messe
sotto le sezioni della partitura, come le mette **Estrai il testo**, a meno che tu non le abbia riviste nel corpus,
nel qual caso arrivano come le hai lasciate. Vanno nel riquadro del testo, sostituendo parole venute da
un'altra registrazione; le parole che hai scritto o modificato lì vengono sostituite solo se lo dici. Il riquadro Stile prende lo
stile con cui la canzone è stata imparata nel corpus, lo stesso del suo chip sotto una LoRA addestrata con esso.

Il file viene collegato invece che copiato quando il disco lo consente, quindi non occupa altro spazio, e resta
se il corpus viene eliminato. Alcune canzoni sono marcate *score: melody only* o *score: first 4 min*: la loro
trascrizione completa è fallita durante l'analisi, il che basta per l'addestramento. Premi **Trascrivi** per la
partitura completa con i suoi accordi.

**Con una LoRA.** È qui che le canzoni di un corpus servono di più: una canzone e una LoRA fatte dallo stesso
repertorio, o da repertori diversi.
1. In modalità **Cover**, apri l'elenco delle registrazioni e scegli la canzone sotto **Dai tuoi corpus**. La sua
   partitura fissa la melodia e gli accordi, e il suo testo è nel riquadro.
2. Scegli una **LoRA di stile**. La LoRA del corpus stesso fa reinterpretare al suo cantante la propria canzone, il più vicino possibile
   all'originale. La LoRA di un altro corpus la reinterpreta in quell'altro stile e con quell'altra voce.
3. Regola le intensità come per qualsiasi cover: la registrazione fissa già la melodia, quindi tieni **Suono**
   vicino a **0.50**, e alzalo per avere più voce e suono della LoRA.
4. Il riquadro Stile contiene già lo stile della canzone, e scegliere una LoRA mette davanti la sua parola
   chiave. Questo mantiene il genere e l'atmosfera della canzone; un altro chip, o i tag del filtro, la portano
   altrove. Tempo e tonalità vengono dalla partitura, qualunque cosa dica lo stile.
5. Premi **Crea cover**. **Variazioni** la renderizza poi nelle altre interpretazioni, e
   **Canta di nuovo** dà un'altra voce sulla stessa partitura, come per qualsiasi take.

### Fare la cover di un tuo take {#covering-one-of-your-own-takes}

Anche un take può avere la sua cover: nella finestra **Salva**, **Usa come registrazione** lo rende una registrazione, così come suona, con partitura e testo, senza rifare nulla. Compare in **Dai take** nel selettore delle registrazioni, per una cover o uno strumentale, subito pronta. Cantalo in un altro stile, con un LoRA, una voce registrata o un testo nuovo sulla stessa melodia. Take e registrazione condividono un file, quindi niente spazio in più, ed eliminarne uno lascia l’altro. Un take cantato senza partitura non ne ha da portare: premi prima **Trascrivi**.

Funziona anche il contrario: fai clic su **Aggiungi alla libreria** nella barra Registrazione di partenza per aggiungere qualsiasi registrazione caricata alla libreria come take **Originale** (filtrabile con il chip di tipo **Originale**), oppure fai clic su **Masterizza originale** nel pannello di un take Cover o nell’intestazione del Rack di mastering per aprire la registrazione originale di quella cover direttamente nel Rack di mastering. Le registrazioni FLAC vengono collegate tramite hardlink senza occupare spazio su disco aggiuntivo (gli altri formati vengono convertiti senza perdita in FLAC), l’eliminazione del take Originale lascia intatta la registrazione di partenza e il bus **Voce** del Rack di mastering riutilizza automaticamente eventuali stem già separati sulla registrazione di partenza. I take Originale mantengono partiture trascritte e testi, così funzionano in Rack di mastering, Rifinisci, Stem, Jam, Playlist, Studio artwork ed esportazioni di Salva.

### Basi karaoke (sperimentale) {#karaoke-backing-tracks-experimental}

Puoi creare una base karaoke in due modi:

- **In modalità Cover:** attiva il pulsante **Base karaoke** per renderizzare un accompagnamento senza voce solista con l’adattatore strumentale, mantenendo intatti testo e note vocali nel piano roll e nel visualizzatore. Scegli quanto la linea vocale originale guida l’accompagnamento con **Guida melodica karaoke**:
  - **Spinta su basso e ritornello:** accompagnamento ancorato sul basso con maggiore spinta nei ritornelli e senza colpi ripetitivi della melodia principale.
  - **Basso costante:** accompagnamento di basso costante senza colpi della melodia principale.
  - **Solo accordi:** accompagnamento guidato dagli accordi senza guida della melodia vocale.
  - **Costante:** accompagnamento uniforme e disteso per tutto il brano.
  - **Naturale (melodia):** sposta l’intera melodia vocale su uno strumento (i riff strumentali esistenti restano invariati).
- **Da stem estratti:** separa qualsiasi brano o cover completati (vedi [Stem](#stems)), poi fai clic su **Crea traccia karaoke** nella riga degli stem completata. Questo promuove lo stem `instruments` in un take karaoke autonomo, trasferendo testo, partitura ABC, copertina, normalizzazione del volume, mappa dei battiti, sincronizzazione del testo nella cache e voce guida allineata al campione dal take originale.
- **Filtro:** i take karaoke compaiono sotto il filtro **Karaoke** nella libreria (separati dai normali take **Canzone** e **Cover**), nello spazio corrente e in tutti gli spazi.
- **Sincronizzazione del testo sulla forma d’onda (`Sync to audio`):** fai clic su **Sincronizza con l’audio** nella barra degli strumenti del visualizzatore Karaoke, nella barra **Testo** della pagina **Modifica** oppure nella finestra **Salva come Video karaoke** per allineare forzatamente il testo direttamente alla forma d’onda vocale (usando il modello multilingue **MMS-FA** di Meta con **uroman**, che supporta oltre 1.130 lingue su GPU o CPU). Per le cover karaoke generative la cui intro o il cui bridge hanno una durata diversa rispetto alla registrazione sorgente, l’allineamento cromatico armonico a livello di battuta mantiene sia il testo sincronizzato sia la **Voce guida** ancorati alla musica. Durante la sincronizzazione, la pillola di avanzamento nell’intestazione mostra **Sincronizzazione testo** con l’avanzamento in tempo reale e un pulsante **Ferma**; se il modello da 1,2 GB è stato saltato durante l’installazione, Yeufonic chiede conferma prima di scaricarlo.
- **Visualizzazione sincronizzata e voce guida:** apri il visualizzatore a schermo intero (`V`) e scegli la scena **Karaoke** per seguire il testo sincronizzato sulla base. Quando esiste una voce originale (da un set di stem promosso o dalla registrazione sorgente di una cover, incluse le cover create tramite **Usa come registrazione**), nella barra in alto a destra compare il pulsante **Voce guida** per riprodurla a basso volume come riferimento; passa il puntatore sul pulsante per aprire un fader verticale in stile mixer (33% predefinito, doppio clic per reimpostare).
- **Salva come Video karaoke (MP4):** su qualsiasi take karaoke, apri **Salva** e scegli **Video karaoke** per esportare un MP4 con testo sincronizzato impresso nel video (utilizzando i tempi allineati alla forma d’onda quando è sincronizzato, con un suggerimento in un clic **Sincronizza con l’audio** se non lo è ancora), titolo del brano e conto alla rovescia finale opzionali, risoluzione 1080p o 720p e sfondo a scelta (**Animazione di sfondo**, **Copertina della traccia**, qualsiasi scena del **Visualizzatore** oppure **Nessuno** per nero puro). Quando il Rack di mastering del take è attivo, il video esportato usa l’audio masterizzato.

### Estrarre il testo {#extracting-the-lyrics}

**Estrai il testo**, accanto a *Trascrivi*, scrive ciò che canta la registrazione: separa la voce, la ascolta e mette i versi sotto le sezioni della partitura. Si fa su richiesta invece che a ogni trascrizione, perché richiede un paio di minuti dove trascrivere una partitura richiede secondi.

- **Dove gira.** La voce viene separata, e le sue parole ascoltate, sulla GPU quando il motore ha Demucs e Whisper, e sulla CPU altrimenti (Impostazioni, **Usa la GPU per stem e testi**). La barra dice in quale delle due fasi è. Whisper sulla GPU e sulla CPU non scrive sempre le stesse parole per la stessa voce, perché nessuno dei due è esatto: una voce difficile, come dei cori sopra una voce principale, può differire di un quinto delle parole.
- **Rifarlo.** La voce separata viene conservata, quindi estrarre di nuovo la stessa registrazione passa subito all'ascolto, risparmiando gran parte dell'attesa.
- **Il testo resta con la registrazione.** Premi di nuovo **Estrai il testo** e torna subito nel riquadro, e ti viene chiesto se estrarlo di nuovo, cosa che conviene dopo aver cambiato il metodo nelle Impostazioni. Scegliere un'altra registrazione prende il suo testo allo stesso modo, e una registrazione senza testo cancella quello della precedente. Le parole che hai scritto o modificato restano, a meno che tu non accetti di sostituirle.
- **Una registrazione fatta da un take** ha già le sue parole esatte, quindi **Estrai il testo** le mette nel riquadro. Poi ti
  chiede se ascoltare invece la registrazione, che può essere capita male: premi **Tieni le parole esatte** per restare con quelle.
- **Testi da studio online (LRCLIB) e richiesta di scrittura stile.** Quando **Ricerca dei testi da studio (LRCLIB)** è attiva nelle Impostazioni, Yeufonic interroga il database online LRCLIB per artista, titolo e durata, verifica le parole con Whisper e inserisce gli eventuali ritornelli cantati omessi da LRCLIB se confermati sia da Whisper sia dalla partitura vocale. Per ottenere i risultati migliori, nomina il file della registrazione come `Artista - Titolo del brano` (ad esempio `The Harbour Band - Glass Orchard.flac`) oppure compila i tag di artista e titolo. Quando il brano viene trovato su LRCLIB ed è disponibile un generatore di stile (Gemma locale o LLM esterno), Yeufonic chiede se avviare automaticamente **Scrivi stile** con artista e titolo trovati per compilare il campo Stile.

Aspettati una buona bozza più che una trascrizione. Confrontato con il testo vero di due canzoni, Whisper ha sbagliato l'**1,5% delle parole** in una e il **25%** nell'altra, dove voce principale e cori si sovrappongono nell'ultimo ritornello. Ascolta tutta la voce: prima saltava ciò che il suo rilevatore di voce prendeva per silenzio, che nel canto era gran parte della canzone. Leggi la bozza e correggi ciò che ha sentito male, soprattutto dove le voci si sovrappongono.

**Far ascoltare un LLM esterno.** Se un [LLM esterno](#external-llm) è il tuo fornitore, le Impostazioni hanno una scelta in *Testo da una registrazione*. Impostala su **LLM esterno** e la voce separata viene inviata al modello perché ne senta le parole, mentre Whisper continua a stabilire quando ogni verso è cantato.

- Serve un modello che accetti l'audio, come Gemini. Sulle stesse due canzoni Gemini ha ottenuto **1,5% e 23%**, quindi i due sono vicini; prova entrambi su una canzone che mette in difficoltà Whisper.
- Quando la risposta del modello sembra un testo, si usano le sue parole, anche dove differiscono parecchio da quelle di Whisper: una voce sepolta in un mix è dove Whisper fatica di più, e il modello no.
- Se il modello rifiuta l'audio, si trattiene (tagliando versi, o rimandandoti a un sito di testi, come può fare un modello con una canzone che riconosce) o non restituisce quasi niente, ottieni invece la versione di Whisper.
- Il messaggio alla fine dice chi ha sentito le parole.
- Per questo la voce lascia la tua macchina; Whisper la tiene qui.

**Per una canzone di un corpus si conservano entrambe le versioni.** Quando esistono tutte e due, il pannello di revisione della canzone mostra **Parole da** con ogni versione e il suo numero di parole, quella del modello esterno in uso per impostazione predefinita. Scegli l'altra e le sue parole vanno nel riquadro. La prima volta che si sceglie una versione, il suo testo viene abbozzato, cosa che ne segna le sezioni con il modello esterno; dopo, ogni versione tiene le proprie parole, modifiche e casella **controllato**, quindi passare dall'una all'altra è immediato e non chiama il modello. Nei versi di Whisper, ogni parola ripetuta più di otto volte di fila, come un «la» tenuto che ha scritto centinaia di volte, è ridotta a otto.

**Le righe parlate sono tra parentesi.** Whisper trascrive il parlato come il cantato, quindi un’introduzione parlata o i dialoghi di un videoclip possono finire nel testo di una cover. Una riga ascoltata senza note cantate vicine nella partitura trascritta viene messa tra parentesi, e le parole tra parentesi non vengono assegnate alle note. Controllale: elimina una riga parlata, o togli le parentesi da una che era cantata.

### Estrarre lo stile {#extracting-the-style}

**Estrai lo stile**, accanto a **Estrai il testo**, ascolta la registrazione e scrive il suo stile nella casella Stile: il tipo di musica, chi canta, gli strumenti, l'atmosfera e il tempo. Funziona per una cover e per uno strumentale ricavato da una registrazione.

- L'ascolto avviene sul tuo PC. La prima volta viene scaricato un piccolo modello (25 MB).
- Ciò di cui non è sicuro viene tralasciato, e può sbagliare: rileggilo e cambia quello che vuoi. **Scrivi stile** può trasformarlo in una descrizione più completa.
- Chiede prima di sostituire uno stile scritto da te.
- Per usare lo stile in una nuova canzone, premi **Canzone** in cima all'editor: resta nella casella.

---

## Strumentali {#instrumentals}

La terza modalità scrive un brano senza voce. Invece di un testo, prende una **struttura**:

| Struttura | Cosa riceve YuE2 | Chi decide |
|---|---|---|
| Lascia decidere a YuE2 | `[instrumental]` | YuE2 sceglie le sezioni e la loro durata |
| Sezioni | `[intro] [verse] [chorus] …` | tu scegli le sezioni, YuE2 la loro durata |
| Sezioni a tempo | `[intro 0:00-0:15] …` | tu scegli entrambe |

Aggiungi sezioni con i chip **+**, riordinale con le frecce, e dai a ciascuna una durata in modalità con tempi.
**Inviato a YuE2:** mostra esattamente cosa riceve il modello. Il piano scrive le sezioni che indichi, in quell’ordine e nessun’altra; quanto dura ciascuna lo decide YuE2, quindi i tempi sono una guida, e una struttura molto lunga può finire prima, dove il pianificatore arriva al massimo che può scrivere in un piano. Il limite di durata è il tetto fisso.

Quando un brano strumentale ha già un piano, la struttura elenca le sezioni del suo spartito, da spostare, copiare o togliere. **Scrivi una nuova struttura**, sotto l’elenco, ti ridà la struttura modificabile, a partire dalle sezioni della take: cambiala e **Scrivi il piano della partitura** scrive un nuovo piano in una nuova take; quella aperta resta com’era.

### Uno strumentale da una registrazione {#an-instrumental-from-a-recording}

**Da una registrazione (facoltativo)** in cima all'editor prende una delle tue registrazioni, come una cover. La sua
trascrizione è la partitura, quindi non c'è un piano da scrivere, e il render suona la sua melodia e i suoi
accordi con la LoRA strumentale.

Anche le sezioni vengono dalla partitura: una per ogni sezione della partitura, con i nomi che il LoRA conosce (un *interludio* diventa un ponte). Una generazione abbina ogni sezione della struttura a una della partitura, per questo il costruttore si fa da parte davanti a loro.

**Riordinare la canzone.** Ogni modifica riscrive la partitura (la finestra Partitura lo mostra):

- Trascina una sezione in un altro punto, o spostala con le frecce.
- Aggiungi una **copia** di una sezione dopo di essa.
- Togli una sezione con la **✕**.
- **Azzera**, accanto al titolo Struttura, annulla il riordino: compare appena una sezione è stata spostata, copiata o tolta, e rimette le sezioni come l’editor le ha aperte. Un riordino non viene salvato sulla registrazione; va nella cover o nello strumentale che se ne ricava.
- In una cover, il testo di una sezione la segue quando viene spostata, copiata o tolta. Una sezione senza note cantate, come un’intro, non ne ha.

**Seguire l'ascolto.** Mentre il take suona nell'editor, la sezione in cui si trova è illuminata, e un doppio clic su una sezione ci salta. I tempi vengono dalle battute e dal tempo della partitura, che la generazione segue da vicino nella prima parte di un take e in uno generato per intero. Una generazione che finisce ben prima della sua partitura ha suonato meno musica di quanta ne contenga la partitura, quindi l'elenco può andare fuori fase con l'audio man mano che la canzone avanza; una riga sotto l'elenco lo dice, e di quanto.

**Il testo e la durata.** Una cover mostra lo stesso elenco sotto il suo testo, e il suo testo è abbinato alle sezioni in ordine, quindi cambialo di conseguenza: l'elenco dice di cosa ha bisogno dopo che aggiungi, togli o riordini sezioni. L'elenco mostra anche il totale rispetto al limite di durata, e offre di alzare il limite quando una canzone più lunga verrebbe tagliata. Premi **Crea strumentale** per generare.

Anche uno strumentale scritto da una struttura ha una partitura, e una volta pianificato le sue sezioni vengono elencate allo stesso modo. Il
costruttore di struttura è la richiesta di un piano non ancora scritto, quindi cede il posto all'elenco. Riordina le sezioni e premi
**Renderizza questa partitura**: i tag di sezione del render seguono la partitura modificata. Un take che ha già audio viene renderizzato come
take nuovo accanto, qualunque cosa cambi, così l'originale mantiene il suo. **Scrivi un nuovo piano** (sotto la partitura) continua a chiedere
una melodia diversa dalla struttura con cui il take è stato scritto.

**Funziona anche una canzone cantata.** La sua partitura ha la melodia cantata nella parte vocale, che uscirebbe
cantata, quindi la melodia viene data a uno strumento: dove nessuno strumento suona, le note cantate
passano a uno, e la parte vocale resta solo con i suoi accordi. L'editor lo segnala sotto la registrazione. Per una canzone
è spesso la scelta migliore: senza la voce, il trascrittore tende a perdere la
differenza tra strofa e ritornello, e sente tutta la canzone come un solo loop di accordi. La LoRA
la arrangia come strumentale, quindi aspettati parti sue, come chitarra in più.

Scegli **Nessuna registrazione: scrivi un piano della partitura** nell'elenco per tornare a scrivere un piano.

### Quando uno strumentale canta {#when-an-instrumental-sings}

Ogni tanto il modello infila una voce in uno strumentale. È un difetto del modello, non un'impostazione
che hai sbagliato. Prima del render, se il piano mette note nella voce vocale, una finestra di dialogo offre un piano
nuovo, un seed nuovo, o di renderizzare comunque. Un take finito non viene controllato: ascoltalo.

### Uno strumentale dalla partitura di una canzone {#an-instrumental-from-a-song-s-score}

**Fai uno strumentale**, sotto la partitura di una canzone o di una cover nella pagina Partitura dell'editor (accanto a **Renderizza questa partitura**
in una canzone), fa della
stessa partitura uno strumentale, in un take nuovo: l'originale resta com'era. La melodia cantata passa
a uno strumento, al modello vengono inviati solo i tag di sezione della partitura invece del testo, viene
usata la LoRA strumentale, e lo stile perde i tag che descrivono una voce (“soft male vocal”).
È il modo per ottenere “questa melodia, senza voce”. Svuotare a mano la parte Vocal della partitura di una canzone non
basta: il render di una canzone continua a cantare le parole che riceve.

---

## Jam {#jam}

Jam serve a provare altre take di un brano che hai già, senza fermare la musica: cambia il suono, l’atmosfera, il
tempo o la voce, crea una passata breve, ascolta e creane un’altra.

![Jam: il seme e tre passate in Roll History, la seconda la base su cui si costruisce la successiva](../guide-images/it-IT/jam.webp)

**Aprirlo.** Premi **Jam** nel pannello della take, oppure **J** con una take scelta o in riproduzione. Quella take è
il **Seed**: sta in cima alla **cronologia dei Roll** e inizia a suonare. Riaprendo Jam sulla stessa take riprendi da
dove eri rimasto. **Nuova Jam** torna al suono del Seed ed elimina le passate.

**I controlli.**

- **Suono ed elementi** sono le parole che descrivono il suono: generi, strumenti, produzione e ritmo. Fai clic su un
  chip per aggiungerlo o toglierlo, oppure scrivine uno tuo nel campo di ricerca. Trascina le quattro barre di un
  elemento per dire quanto conta, da discreta a protagonista. **Scegli uno stile…** prende gli elementi da uno stile
  salvato nell’editor o da uno integrato. La scelta della **LoRA di stile** è quella dell’editor, con le intensità per
  suono e partitura, e una LoRA addestrata su un corpus mostra i brani che ha imparato: fai clic su uno per prenderne il suono. Nessuno dei due cambia il tempo: una passata mantiene quello del Seed. Gli strumenti sono in gruppi come Synth, Archi e Ottoni: fai clic su uno per aprirlo.
- **Atmosfera** è il riquadro da Scuro a Luminoso e da Calmo a Energico. Più il punto si allontana dal centro, più
  aggiunge allo stile parole di atmosfera, dinamica e interpretazione, più aggiunge cose da evitare e più il modello
  vi si attiene.
- **Tempo**, in battiti al minuto, da 40 a 240. Una Jam parte dal tempo del Seed.
- **Voce**: Strumentale, Femminile, Maschile o una delle tue voci registrate, con fino a tre parole di timbro più un menu a discesa **Personalizzato** per il timbro vocale (48 timbri, impostato per default su **Nessuno** e memorizzato, inserito all’inizio dello stile inviato), e un pulsante **Testo** proprio accanto. La voce del Seed canta nell'ottava del Seed. Con l'altra voce, la melodia cantata si sposta di ottave intere se esce dall'estensione di quella voce (accordi, accompagnamento e parole restano al loro posto, e le indicazioni `[male]`/`[female]` nel testo restano prioritarie). Facendo clic su **Testo** si apre il popup completo dell’editor testi (con tag di sezione, conteggio delle parole e **Ripristina al Seed**) per ritoccare manualmente le parole per il Roll successivo senza lasciare Jam né modificare il Seed nella libreria. Piccole modifiche a versi o parole che rispettano la cadenza esistente mantengono la melodia con **Roll**, mentre riscritture complete possono produrre voci confuse su un **Roll** bloccato e richiedere **Plan & Roll** (che scrive una variante melodica più ampia del Seed; oppure avvia un nuovo take nell’editor principale). Ogni passata conserva il proprio testo: fare clic su una scheda o riprodurla nella cronologia dei Roll ripristina il testo di quella passata, e **Brano completo** usa il testo della passata che promuovi. Puoi anche fare clic su **Testo** su un Seed strumentale per digitare le parole, scegliere una voce e fare un Roll cantato. Quando si sceglie una voce registrata, **Impostazioni della voce**, subito sotto *Timbro:*, apre tutte e tredici le impostazioni vocali (inclusi **Gate coda**, **Soglia voce** e **Soglia grave**) per la Jam, con **Ripristina predefiniti** sulla stessa riga d’intestazione.
- **Feeling** (richiudibile) rifinisce ciò che il riquadro lascia libero. **Tonalità** sposta melodia e accordi in un’altra tonalità; **Inizia da** fa suonare una passata breve da una sezione, come il ritornello, invece che dall’inizio; **Esecuzione** e **Aderenza allo stile** sostituiscono la scelta del riquadro su quanto liberamente si suona e quanto si segue lo stile; **Rifinitura** è impostata per default su *Rifinito (32 passi)* (con *Bozza (24 passi)* opzionale per schizzi più rapidi); **Accordi** decide quanto sono audaci gli accordi di un nuovo piano, per Plan & Roll. **Stesso seed** (attivo per impostazione predefinita) fa la prossima passata con il seed della sua base, così cambia solo ciò che hai modificato. **Ripristina predefiniti** riporta indietro tutta la scheda. Puoi anche trascinare i divisori verticali tra i tre pannelli di Jam per allargarli o stringerli (doppio clic per ripristinare).

Sotto i controlli, **Stile inviato** mostra lo stile che un Roll invierà e ciò che evita.

**Fare Roll.** **Roll** crea la passata successiva. Mantiene melodia e accordi della passata da cui parte e li
renderizza con le tue impostazioni: lo stesso brano con un altro suono. Una passata è un breve estratto; la durata è in
**Durata di una passata Jam** nelle Impostazioni, sotto Audio, take e stem. La passata in riproduzione va in loop mentre
si crea la successiva, e la nuova entra in dissolvenza quando è pronta. Il numero su **Roll** dice quante cose hai
cambiato. Suona la melodia che senti nel Seed: una modifica alla sua partitura che non hai renderizzato resta fuori.

**Plan & Roll** scrive prima un nuovo piano dalle parole del Seed: nuovi accordi, un nuovo groove, una nuova struttura.
Usalo quando il cambiamento va oltre il suono, come un altro genere o un altro feeling. Richiede più tempo di **Roll** e
può cambiare molto il brano. Il **Roll** successivo torna a mantenere melodia e accordi.

**Partire da una passata.** Fai clic su una scheda nella cronologia dei Roll, o riproducila, per renderla la **Base**; una nuova passata diventa la base quando entra in dissolvenza. Le sue
impostazioni tornano nei controlli e il prossimo Roll parte da lei. La scheda mostra **Base**, e il lettore e il fondo
della finestra dicono da quale passata stai partendo. Ogni nuova passata indica quella da cui viene e mostra cosa è
cambiato. **Spazio** riproduce o mette in pausa la base. La stella su una passata la segna come preferita, per trovarla facilmente tra tante; è un segno della Jam, non la stella della libreria. **Sincronizza** nell’intestazione della **Cronologia dei Roll** decodifica in memoria il seed e ogni passaggio completato, così premere **Riproduci** su qualsiasi scheda — oppure usare **Precedente / Successivo** nel lettore (**Maiusc+Sinistra / Maiusc+Destra**) — passa istantaneamente allo stesso punto della riproduzione, proprio come in **Confronta**. Puoi anche abbinare **Sincronizza** al loop **A–B** del lettore per confrontare una singola sezione (come strofa o ritornello) tra i passaggi.

**Tenerne una.** Le passate restano fuori dai tuoi spazi. **Brano completo** su una passata renderizza l’intero brano
con le impostazioni di quella passata, come nuova take nello spazio da cui è stata aperta la Jam; prima chiede conferma, con il nome della nuova take pronto da cambiare. L’interruttore **Loop rapido** / **Brano completo** in alto fa renderizzare a **Roll** brani interi invece di
passate. **Elimina** rimuove una passata
per sempre. Le passate restano finché non le elimini, anche a Jam chiusa: Impostazioni → Spazio su disco le elenca come
**Passate Jam** e può svuotarle tutte.

**Dalla passata al brano completo.** **Brano completo** inizia come la passata e prosegue da lì, quindi l’inizio è quello che hai sentito. Il suono viene comunque modellato tenendo conto dell’intero brano, perciò il mix può cambiare un po’, e tutto ciò che viene dopo la passata è nuovo: un effetto o uno strumento che ti piaceva potrebbe non continuare. Una passata che usava **Inizia da** è diversa: il suo brano completo parte dall’inizio della partitura e viene suonato da capo. Passate più lunghe (come 60s o 90s) ti fanno sentire una parte maggiore del brano prima di scegliere.

**Riproduzione e impostazioni predefinite.** Jam condivide il lettore persistente in fondo allo schermo: aprire o chiudere Jam non interrompe mai la riproduzione. **Stesso seed** è attivo per impostazione predefinita. Cliccare sul titolo pulsante in basso a sinistra ti porta sempre direttamente al take in riproduzione oppure riapre la pagina Jam in cui è stato creato il pass in riproduzione.

**Nuovi seed, Sync e parole nuove.** Il dado accanto a **Roll** fa un Roll con un nuovo seed, mantenendo tutte le impostazioni: la passata mostra **Nuovo seed**, e il suggerimento di ogni scheda indica il suo seed. **Sync** è attivo per impostazione predefinita appena ci sono due tracce tra cui passare; se lo disattivi, resta disattivato. **Scrivi testo** nella finestra **Testo** scrive un testo tutto nuovo, come nell’editor. **Roll** adatta le parole nuove alla melodia che mantiene, e possono non starci: se escono storpiate, usale con **Plan & Roll**, che scrive una melodia per loro. La finestra lo ricorda.

**Una passata nell’editor.** **Editor** su una passata apre l’editor su di essa, con tutte le impostazioni della passata, la sua partitura e il limite di durata delle Impostazioni, per cambiare ciò che vuoi prima di farne una take. Il pulsante principale è **Renderizza questa partitura**, che mantiene melodia e accordi della passata come **Brano completo**; **Scrivi un nuovo piano** nella pagina Partitura scrive un altro brano. Ciò che fai lì è una nuova take nello spazio della Jam; la passata resta com’è nella cronologia, e chiudere l’editor, con o senza take, riporta alla Jam come l’hai lasciata. Nella Jam di una cover le passate non hanno **Editor**: sono brani sulla sua melodia, non cover.

**Tasti:** **Spazio** riproduce o mette in pausa, **Sinistra / Destra** salta di 5 secondi, **Shift+Sinistra / Shift+Destra** scorre i pass nella cronologia, **Su / Giù** regola il volume, **M** apre o chiude il rack di mastering, **F** attiva/disattiva lo schermo intero, **V** apre o chiude il visualizzatore, **L** apre i log, **?** mostra i tasti rapidi ed **Esc** chiude prima eventuali finestre in primo piano e poi Jam. Con **Sync** attivo, **0** salta direttamente al Seed e **1–9** al pass #1–#9. Il pulsante **Lyrics** nella riga **Vocals** apre l’editor del testo per il prossimo pass (piccole modifiche in linea con la metrica mantengono la melodia con **Roll**; riscritture complete possono produrre voci confuse su un **Roll** bloccato e richiedere **Plan & Roll**, che crea una variante melodica più ampia del Seed). Con più di nove passate, **Maiusc+0**–**Maiusc+9** vanno alle passate #10–#19.

---

## Voci {#voices}

I chip **Voce** fissano il sesso e il carattere del cantante scrivendo nello stile, per tutta la canzone.

Per un duetto, o un cantante per le strofe e un altro per il ritornello, metti indicazioni di voce nel testo e spunta
**Le voci seguono le indicazioni**: vedi [Il testo](#the-words) in “Scrivere una canzone da un prompt”. Funziona anche per il testo
di una cover.

## Corpus e addestrare una LoRA {#corpora-and-training-a-lora}

Un **corpus** è una cartella di canzoni, preparata come set di addestramento per una LoRA di stile: di solito un
artista, un genere o qualche artista simile.
Apri **Corpus** dal menu. È attivo per impostazione predefinita; `TRAINING_ENABLED=0` per l'app, o un
motore costruito con `WITH_TRAINER=0`, lo toglie.

**Senza addestramento.** Con il motore yue2.cpp, o con l’addestramento disattivato, **Corpus** elenca invece i LoRA di stile installati: importane uno condiviso, sfoglia gli stili che ognuno ha imparato (**Usa in un nuovo brano**, **Salva come stile**), scaricane uno da condividere o eliminalo.

**I LoRA nella pagina.** Ogni LoRA di stile installato è elencato, in due sezioni: i tuoi (addestrati qui, o aggiunti con **Importa LoRA**) e quelli di terzi (installati con lo Starter Pack, o messi a mano nella cartella dei LoRA). Con l’addestramento, i tuoi stanno accanto ai corpus, e uno addestrato qui si apre dal suo corpus. La pagina di un LoRA elenca i suoi stili imparati, con **Scarica LoRA** ed **Elimina LoRA**.

**Che cosa richiede l'addestramento.** È la cosa più impegnativa che fa l'app:

- **Il modello a qualità piena (BF16)**, quello consigliato, richiede almeno circa 12,5 GB di memoria GPU (con un taglio di 3½ minuti; un taglio più lungo ne richiede di più), per lo più mentre prepara le canzoni. Quindi una scheda da 16 GB è il minimo pratico, con 32 GB di RAM: ComfyUI carica i pesi completi di YuE2 e le cache del set di dati nella memoria di sistema (su WSL2, imposta `memory=32GB` in `.wslconfig`).
- **Il modello a bassa memoria (INT8)** permette di addestrare con una scheda da 8 GB.
- **Una scheda che non può addestrare** può comunque usare LoRA addestrati altrove (**Installa un LoRA**).
- La finestra Addestra avvisa quando c'è meno memoria GPU o di sistema disponibile, quindi chiudi prima tutto il resto che usa la GPU.

**I passi:**

1. **Nuovo corpus.** Dagli un nome e una **parola di attivazione**, di' se la voce è maschile o femminile (**nessuna** per canzoni senza voce: vedi sotto), descrivi il suono comune a tutte le canzoni e apri la cartella che le contiene. Conferma di avere il diritto di addestrare su di esse, poi premi **Esamina la cartella**. La cartella viene solo letta.

   **Un corpus senza voce.** Scegli **nessuna** per **Voce** quando le canzoni sono strumentali, come la musica dance ed elettronica:

   - L'app non separa nessuna voce e non ascolta parole, così niente inventa parole sopra i synth.
   - Il testo di ogni canzone sono i tag di sezione trovati nella sua partitura (o `[instrumental]` quando non ne ha), la didascalia omette la parte sulla voce, e non c'è revisione del testo: il riquadro **Sezioni** si può modificare, e una modifica viene conservata.
   - Il suono di ogni canzone è descritto dal modello locale quando è installato, perché quello esterno avrebbe solo un titolo.
   - Un LoRA addestrato così può scrivere note nella parte Vocal di un piano, il che fa cantare o canticchiare una generazione; l'avviso «potrebbe cantare» di un piano lo mostra.
   - Cambiare la Voce di un corpus già analizzato ne cambia il testo di conseguenza.
2. **Scegliere le canzoni.** Togli la spunta a quelle da lasciare fuori.
   - Quando una canzone viene preparata, l'app tiene una propria copia della registrazione completa nell'archivio interno dei corpus, così un corpus resta intatto anche se la sua cartella di origine viene poi svuotata o spostata.
   - Una registrazione di oltre 25 minuti viene lasciata fuori, perché molto probabilmente è un intero album o concerto in un file. Se accanto c'è un foglio `.cue`, **Dividi in tracce** la taglia nelle sue canzoni, che prendono il suo posto nel corpus. Le tracce vanno nella cartella dell'app; la tua non cambia.
   - Le canzoni più lunghe del limite GPU dell'addestratore, come tracce di 15 minuti, vengono tagliate e sfumate in sicurezza a un confine di sezione musicale all'esportazione.
3. **Analizzare.** La voce di ogni canzone viene separata, ne vengono trovati tonalità, tempo e sezioni, e il suo testo viene abbozzato, con i tag per sezione.
   - Con un LLM esterno impostato nelle Impostazioni, le sezioni sono segnate dalle parole sentite: i ritornelli perché le loro parole ritornano, le nuove sezioni dalle pause. Si inviano solo i versi e i loro tempi, e le parole e il loro ordine non vengono mai cambiati. Senza, o se la sua risposta non contiene ogni verso, i tag vengono dall'analisi musicale.
   - **Riabbozza**, accanto a Salva nella revisione di una canzone, segna di nuovo le sezioni allo stesso modo senza riascoltare la canzone, per una canzone abbozzata prima, e sostituisce ciò che c'è nel riquadro.
   - Una riga sotto i pulsanti dice cosa sta girando, e l'analisi in corso compare nella scheda dei lavori e nella coda della schermata principale. **Ferma** la termina. I passi finiti vengono conservati, quindi **Analizza** riprende da dove si era fermato.
   - **Rianalizzare.** Quando tutte le canzoni sono analizzate, il pulsante mostra **Analizzato ✓**. Un clic chiede se vuoi rianalizzare i suggerimenti di stile di tutte le canzoni con i prompt e le impostazioni LLM più recenti (comodo dopo aver rinominato un corpus o cambiato fornitore). Maiusc-clic su **Analizzato ✓** offre una rianalisi completa da zero (di nuovo separazione degli stem, tonalità, tempo, trascrizione e stili). Le singole canzoni si possono anche ristilizzare con **Rianalizza** nella loro revisione.
4. **Rivedere.** Apri una canzone per controllarne il testo e spuntare **controllato**, e per descriverne il suono dove differisce dal resto. La didascalia di stile mostra ciò che leggerà l'addestratore.
   - **Il suggerimento di stile** è lo stile che l’analisi ha sentito nella canzone: genere, epoca, strumenti e atmosfera. Sotto, **Usa in una nuova canzone** apre + Canzone con quello stile nel campo Stile, e **Salva come stile** lo tiene nell’elenco degli stili (tra gli Stili salvati) con il nome che gli dai, per qualsiasi canzone o cover. Così un corpus di una sola canzone è un modo per ottenere lo stile di un brano che ti piace.
5. **Esporta il set di addestramento.** Scrive l'audio, il testo e la didascalia di ogni canzone. Una riga sotto i pulsanti mostra a che punto è.
   - L'addestratore prende solo una parte di ogni canzone, che l'app calcola dalla memoria libera della tua scheda grafica (circa 5½ minuti su una scheda da 16 GB; la finestra dei registri dice cosa ha scelto).
   - Una canzone più lunga viene tagliata alla fine della sua ultima sezione entro quel limite, sfumata, e tiene solo le parole ancora cantate. La sua riga dice «primi 3:12 addestrati».
   - Se l'addestramento esaurisce la memoria, imposta la variabile d'ambiente `TRAIN_MAX_MINUTES` su un numero più basso, come 3.5: vedi il README.
6. **Addestra un LoRA.** Richiede molto tempo, e la GPU non è disponibile per l'app finché non finisce.
   - Il progresso compare sotto i pulsanti e nella schermata principale, dove puoi fermarlo, e il badge del corpus in cima alla pagina pulsa mentre addestra.
   - Riaddestrare tiene il LoRA dell'ultima esecuzione sotto un nome datato, in **Esecuzioni precedenti**, o lo elimina, come scegli.

### Un'esecuzione che finisce prima del tempo {#a-run-that-ends-early}

Un'esecuzione può finire prima del suo ultimo passo: **Ferma**, un crash o la GPU senza memoria. La riga sotto i pulsanti dice allora quando e perché, e dopo quale passo. Gran parte del lavoro di solito c'è ancora: strada facendo l'addestratore salva un checkpoint ogni 50 passi, e tiene una copia del migliore finora secondo la perdita del pianificatore.

- **Termina con ciò che ha salvato** fa ciò che fa un'esecuzione completa, a partire da quei file: la copia migliore, o altrimenti l'ultimo checkpoint, diventa il LoRA col nome del corpus, con la sua parola di attivazione, e i checkpoint si ripiegano sotto di esso nell'elenco dei LoRA di stile. Richiede secondi e nessun tempo di GPU.
- Gli ultimi passi di un'esecuzione sono quelli che cambiano meno il LoRA, quindi uno terminato così di solito è vicino a un'esecuzione completa; **Checkpoint** genera una canzone una volta su ogni passo se vuoi confrontare a orecchio.
- Per riaddestrare invece tutta l'esecuzione, premi **Addestra un LoRA**.

### Esegui tutto {#run-all}

**Esegui tutto**, accanto ai tre, fa Analizza, Esporta e Addestra uno dopo l'altro, per un corpus che preferisci non aspettare: uno grande richiede ore di analisi. Chiede prima cosa fare di un LoRA precedente, poi va avanti a pagina chiusa.

- Analizza solo ciò che ne ha ancora bisogno. Una canzone la cui analisi fallisce viene lasciata fuori dal set di addestramento e nominata sotto i pulsanti, e i testi che nessuno ha controllato si usano così come abbozzati.
- Aspetta qualunque cosa stia già usando il motore prima di addestrare.
- **Ferma** lo termina dove si trova, tenendo ciò che è finito; fermato durante l'esportazione, finisce prima il set di addestramento.
- Un riavvio dell'app lo termina, e **Esegui tutto** di nuovo riprende.

### Quando la memoria della GPU finisce {#running-out-of-gpu-memory}

Un lavoro che esaurisce la memoria della GPU lo dice, con cosa provare: chiudi altri programmi che usano la GPU,
abbassa il limite di durata, o, per l'addestramento, lascia fuori le canzoni più lunghe. Se il motore si blocca e
si riavvia, il lavoro che stava eseguendo va perso, e anche questo viene detto.

### La LoRA addestrata {#the-trained-lora}

Quando l'addestramento finisce, il LoRA compare nell'elenco **LoRA di stile** con la sua parola di attivazione.

- **Le sue canzoni.** Sceglierlo mostra un chip per ogni canzone da cui ha imparato, sotto il riquadro Stile, e cliccarne uno mette lo stile di quella canzone nel riquadro. Oltre una dozzina di canzoni, un riquadro di filtro e una riga dei tag ricorrenti nel corpus (generi, atmosfere e strumenti) le restringono; clicca due tag per trovare le canzoni che li hanno entrambi. L'elenco mostra la prima dozzina fino a **Mostra tutto**.
- **Intensità di partenza:** vedi **Bilanciare Pianificatore e Suono** sotto.
- **Condividerlo:** premi **Scarica LoRA** nella pagina del corpus, o **Scarica** sotto il selettore; vedi **Condividere un LoRA** sotto.
- **Un LoRA di qualcun altro:** premi **Importa LoRA** accanto a **Nuovo corpus** e scegli il suo zip.
- **Un LoRA addestrato altrove dal set esportato:** premi **Installa un LoRA** e scegli il file. Viene aggiunto all'elenco dei LoRA di stile con la parola di attivazione di questo corpus.

**Eliminare un corpus** toglie le copie delle sue canzoni fatte dall'app, le voci separate, i testi e
le partiture. La cartella che gli hai indicato, e qualsiasi LoRA fatta con esso, non vengono toccate.

---

## Diritto d'autore e consenso {#copyright-and-consent}

Con cosa addestri, e cosa fai del risultato, è una tua responsabilità secondo la legge del luogo in cui
vivi. L'app ti chiede di dichiararlo e non lo verifica: creare un corpus richiede che confermi
di avere il diritto di addestrare su quelle registrazioni.

Due cose da sapere:

- I pesi di YuE2 sono sotto **CC BY-NC 4.0** — uso non commerciale, qualunque cosa tu addestri a partire da essi.
- Addestrare in privato su un corpus e pubblicare la LoRA o ciò che produce sono atti diversi. Il secondo
  è quello che di solito richiede un permesso: da chi detiene i diritti sulle registrazioni, e per
  una voce riconoscibile, dal cantante.

Le LoRA che non hai addestrato tu hanno le proprie licenze: leggile sulla pagina da cui proviene ciascuna
(vedi **Dove trovare LoRA di stile** in LoRA di stile).

## LoRA di stile {#style-loras}

Una LoRA è un piccolo file che inclina il modello verso un suono. Mettine una in `models/loras/` e premi
**Ricarica** sotto il selettore, o usa **Installa**, e compare nell'elenco **LoRA di stile**.

Una LoRA di stile può avere due metà, e il selettore mostra quali ha un file:

- **Pianificatore** dà forma a ciò che viene suonato — il piano della partitura (forma, armonia, fraseggio), e poi la musica
  che il render scrive da quella partitura. Agisce in entrambi i passi.
- **Suono** dà forma all'audio — timbro e produzione.

Un'intensità che il file non può usare appare attenuata, e un file che questo motore non riesce affatto a caricare viene segnalato
come tale invece di fallire in silenzio dentro un render.

### Dove trovare LoRA di stile {#where-to-find-style-loras}

Il modo più rapido è all'installazione: spunta **LoRA di stile** nella pagina dei componenti dell'installer (o, con Docker, esegui
`sh scripts/fetch-models.sh --loras`; su Linux, scegli le LoRA di stile in `yeufonic setup` o esegui `yeufonic setup --loras`). Questo scarica 41 LoRA di stile dai loro autori, 4,2 GB in tutto, ciascuna con una
descrizione che dà la sua parola chiave e le intensità suggerite: i set qui sotto, due di atomtanstudio (dream pop
e hip-hop old school), e sedici slider concettuali di ntc-ai, che danno forma solo alla partitura (Suono non fa nulla,
e non serve una parola chiave). Sono raccolte, senza modifiche, in
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), il cui README dà credito a ogni autore
e rimanda alla pagina d'origine. Una LoRA già presente nella tua cartella con lo stesso nome viene lasciata com'è.

Su Hugging Face ce ne sono altre. Questi sono i set raccolti lì, ciascuno sulla pagina del suo autore:

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), una singola LoRA con la sola metà Suono
- [Strumentale arabo](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) e [rock dei maqam arabi](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), le cui metà Planner e Suono, pubblicate come due file per `audio.cpp`, sono unite in un solo file ciascuna

Per aggiungerne una, scarica il suo file `.safetensors` dalla scheda **Files** del repository, mettilo in `models/loras/`
e premi **Ricarica**, oppure premi **Installa** e scegli il file. La pagina del repository dà la
parola chiave e le intensità suggerite di ogni LoRA: scrivile in un `.txt` accanto al file (vedi **Descrizioni** più avanti) e
il selettore le mostra, e mette la parola chiave all'inizio dello Stile per te. Una LoRA presa altrove
può essere salvata in un formato che questo motore non sa caricare: il selettore la segnala come tale, e non fa alcun danno.

I LoRA pubblicati per `audio.cpp` arrivano come due file `.safetensors`, le metà Planner (`-ar`) e Sound (`-nar`): scegli entrambi insieme in **Installa** (o uno dopo l’altro, o uno zip con tutti e due) e vengono convertiti e uniti in un solo LoRA. **Corpus → Importa LoRA da URL** accetta il link di un repository Hugging Face, o un indirizzo diretto a un `.safetensors` o `.zip`, e li scarica, converte e unisce per te.

Ogni LoRA porta la licenza del suo autore, che questi set indicano come CC BY-NC 4.0: uso personale e non
commerciale, come i pesi stessi di YuE2. Leggi la licenza sulla pagina di una LoRA prima di usarla, o di condividere ciò che
produce.

### Bilanciare Pianificatore e Suono {#balancing-planner-and-sound}

- **Corpus coesi:** una LoRA addestrata su un solo album o su un suono acustico unitario (per esempio il folk rock degli anni Sessanta) regge intensità più alte, di solito intorno a **Pianificatore ~0.85 / Suono ~0.80**.
- **Corpus eterogenei:** se il corpus di addestramento abbraccia più generi, stili di produzione o epoche (per esempio folk acustico, rock e synth-pop), pesi alti del Suono possono causare scontri acustici. Fino a circa **Pianificatore 0.70 / Suono 0.70** l'audio resta pulito conservando il fraseggio melodico e il carattere vocale dell'artista.
- **Cover:** la tua registrazione fissa la melodia, quindi la LoRA ha meno da modellare e la metà Suono viene spinta di più. Tieni Suono vicino a **0.50**.
- **Varietà del piano:** con una LoRA addestrata da un corpus, **Tranquilla** o **Normale** danno il risultato più riconoscibile. **Tranquilla** può andare in loop con una LoRA di stile e uno stile breve, e il piano dura allora
  minuti con lunghe intro ripetute, o senza nulla di cantato. Descrivi lo stile più nel dettaglio (genere, strumenti e sensazione), o usa **Normale**. Un piano così, o uno molto più lungo di una canzone, viene riscritto una volta
  con un seed nuovo, e il take fallisce con un consiglio se anche il secondo esce uguale.
- **Trovare un buon take:** il carattere della LoRA dipende dal tiro tanto quanto dalle intensità.
  Tra circa 0.3 e 0.6, **Suono** cambia poco la voce, quindi non serve alzarlo.
  **Pianificatore** cambia l'esecuzione stessa, non solo la voce, quindi un valore che va bene per una canzone
  può essere il più debole per un'altra. Trattalo come il seed: provane alcuni (per esempio 0.6, 0.8 e 1.0) e alcuni
  seed con **Canta di nuovo**, e tieni il take che ti piace.
- **Salva intensità:** quando trovi la coppia giusta per una LoRA, premi **Salva intensità** sotto il
  selettore. Scegliere quella LoRA partirà allora da esse, e viaggiano con lei quando la condividi.

### Parole chiave {#trigger-words}

La maggior parte delle LoRA di stile viene addestrata su descrizioni che **iniziano** con una parola chiave, e fa ben poco
senza di essa. L'app se ne occupa: scegliere una LoRA mette la sua parola chiave all'inizio dello Stile,
passare a un'altra la sostituisce, scegliere Nessuna la toglie, e un render la rimette se è stata
cancellata. Vedrai la parola comparire nel riquadro Stile — puoi modificarla o spostarla.

### Descrizioni {#descriptions}

L'elenco è raggruppato per set. Clicca un titolo per aprirlo o richiuderlo; il selettore ricorda quali
hai lasciato aperti, e il gruppo con la tua scelta attuale si apre sempre con esso.

Passa il mouse su una voce per leggere cos'è, con le parole del suo autore, e le sue intensità suggerite. Quelle
descrizioni vengono da un file di testo accanto alla LoRA:

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

La prima riga le dà il nome, una riga `Trigger:` diventa la parola chiave, e il resto è la
descrizione. Una LoRA tua ne ha una se scrivi un `.txt` accanto. `families.txt` nella stessa
cartella dà ai gruppi i loro titoli, un `prefix = label` per riga.

### LoRA addestrate da un corpus {#loras-trained-from-a-corpus}

Una LoRA addestrata da uno dei tuoi corpus è una normale LoRA di stile: compare in questo elenco con le
altre, con la sua parola chiave accanto, e valgono le stesse due intensità.

### Provare i checkpoint {#trying-the-checkpoints}

Un'esecuzione di addestramento salva un checkpoint ogni 50 passi: ognuno è il LoRA com'era in quel punto dell'addestramento. Suonano più o meno ugualmente bene, ma ognuno pesa in modo diverso ciò che ha imparato, quindi ognuno ha il proprio gusto pur mantenendo lo stile e il suono caratteristico su cui il LoRA è stato addestrato.

**Dove sono.** Stanno sotto il loro LoRA nel selettore: **▸ 9 passi** accanto al nome del LoRA li apre (le Impostazioni possono invece eliminarli, per risparmiare spazio). Un checkpoint il cui LoRA è stato eliminato resta sotto **Checkpoint di addestramento**.

**Toglierne alcuni.** Premi **Modifica** sul corpus: **Checkpoint di addestramento** lì elenca quelli di ogni esecuzione, di questa e delle precedenti, con le loro dimensioni. Spunta quelli da togliere e premi **Elimina**. Il LoRA finito non è elencato; ha il suo **Elimina LoRA**.

**Ascoltarli uno accanto all'altro:**

1. Scegli il LoRA e prepara l'editor come faresti per un solo take.
2. Premi **Checkpoint**, accanto a **Elimina LoRA** (in grigio per un LoRA senza checkpoint).
3. Spunta i passi che vuoi, imposta se vuoi un limite di durata per questi take, e premi **Renderizza**.

L'azione dell'editor viene eseguita una volta su ogni checkpoint, tutte con un seme, e ogni take prende il nome del suo passo: *Night drive · step 250*, *Night drive · full*. Vengono tenuti dentro il take aperto nell'editor o, per una canzone nuova, dentro l'ultimo di essi (vedi **Take dentro un take**, in La libreria). L'editor si chiude, così torni alla libreria dove i take si stanno facendo. Una canzone o uno strumentale scrive il suo piano e passa subito alla generazione.

In una canzone o uno strumentale, la LoRA scrive la melodia oltre a dare forma al suono, quindi lo stesso
seed non dà la stessa canzone: ogni checkpoint scrive la propria melodia e struttura. Il seed
sceglie tra ciò che il modello ritiene probabile, e ogni checkpoint pensa un po' diversamente fin dalla
prima nota, quindi i piani si separano in poche battute. Ciò che resta è il suono. Per confrontare solo il
suono, carica un piano con **Partitura** e premi **Renderizza questa partitura** con ogni checkpoint a turno.

I file nuovi compaiono quando il motore ha riguardato `models/loras/`, cosa che fa quando le opzioni
vengono ricaricate.

### Condividere una LoRA {#sharing-a-lora}

Scegli una LoRA e premi **Scarica** sotto il selettore: ottieni uno zip con la LoRA e la sua nota.
Per una LoRA addestrata da un corpus, la nota porta i suoi stili appresi, così i chip vanno con lei.

Per aggiungerne una che ti hanno mandato, premi **Installa** e scegli il suo zip, o un file `.safetensors`
sciolto. Va in `models/loras` sotto il titolo **Installate**, con il suo nome, la parola chiave e i suoi
chip. **Elimina LoRA** toglie la LoRA scelta, la sua nota e la sua riga di gruppo; **Ricarica** rilegge la cartella
dopo che hai aggiunto un file a mano.

---

## Stem {#stems}

Premi **Stem** su qualsiasi take. Scegli un modello, spunta le parti che vuoi (voce, batteria, basso, altro,
e chitarra e pianoforte in alcuni modelli) ed esegui. Mentre la separazione è in corso, la pillola di avanzamento nell’intestazione mostra
**Separazione** con percentuale in tempo reale, tempo trascorso e pulsante **Ferma**.

**Motore di separazione stem (Impostazioni → Audio, take e stem):** scegli tra **Demucs (classico)** (il
separatore multi-stem predefinito) e **RoFormer**, che usa **BS-RoFormer** per separazioni più pulite tra voce e strumenti
e **Mel-Band RoFormer Karaoke** per mantenere i cori nella traccia strumentale rimuovendo solo la voce principale
(oltre ai preset ibridi a 4 e 6 stem che combinano BS-RoFormer con Demucs). I pesi RoFormer sono un componente aggiuntivo opzionale del programma di installazione (riutilizzando il checkpoint BS-RoFormer di Voci registrate, se installato); se non sono ancora presenti su disco, Yeufonic chiede conferma indicando la dimensione del download prima di scaricarli.

La separazione avviene sulla **GPU** quando il motore supporta il modello selezionato, come un lavoro nella coda del motore: aspetta un
render in corso, poi va veloce, e un render in coda dietro di essa aspetta a sua volta. Un motore costruito prima di
questo, una LoRA in addestramento (che occupa la GPU), **Usa la GPU per stem e testi** su No in Impostazioni, o `STEMS_ON_GPU=0` la lascia sulla **CPU**, che è più lenta
e non ritarda mai un render. *Raffinato* esegue quattro modelli di fila per una separazione migliore e richiede circa quattro volte
il tempo.

Per una base, scegli **Voce e strumenti** (oppure **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** con RoFormer). Divide la canzone in due: la voce, e
gli **strumenti**, tutto il resto come un solo stem. Togli la spunta a **voce** per tenere solo gli strumenti.

Gli stem vanno in `data/stems/<title>-<id>/`, si ascoltano dai chip della scheda (mantenendo il testo del take principale sincronizzato nel visualizzatore Karaoke durante l’ascolto degli stem), e si scaricano uno per uno o in uno
zip. Su qualsiasi set di stem completato con uno stem `instruments`, fai clic su **Crea traccia karaoke** per promuoverlo direttamente in un take karaoke autonomo con testo, partitura, copertina, sincronizzazione dei battiti e voce guida intatti. Restano finché non li elimini.

---

## Rifinisci {#refine}

Un render neurale può lasciare artefatti nel suono: brevi squittii e cinguettii, un fischio sottile su tutta la canzone,
un luccichio vetroso negli acuti, un velo di fruscio. **Rifinisci** li toglie da un take. Aprilo con il pulsante **R**
sulla scheda del take, la **R** accanto alla **J** nel lettore, o il tasto **R**. Se quel take è già in riproduzione nel
lettore principale, Rifinisci prende in carico la riproduzione senza interruzioni dalla posizione corrente, e chiudere
Rifinisci durante la riproduzione (**R**, **Esc** o il pulsante di chiusura) restituisce la riproduzione senza
interruzioni al trasporto principale.

- **A orecchio:** attiva i problemi che senti e regola quanto agisce ogni correzione. Oltre il 100% una correzione va
  più in là del previsto, così senti cosa prende. **Brano completo** ha quattro preset, Delicata, Bilanciato, Salda ed Estrema,
  che impostano i cursori di A orecchio da rifinire poi.
- **Tagli mirati:** per rimuovere un tono fastidioso o una risonanza in un tratto e una banda di frequenze specifici
  senza toccare il resto del mix, sposta la pillola dello strumento sopra lo spettrogramma da **Loop** ad **Area** (oppure
  tieni premuto **Maiusc** e trascina in qualsiasi momento) e disegna un rettangolo sopra. Si possono inserire fino a 16
  riquadri mirati per take. Trascina qualsiasi bordo di un riquadro sullo spettrogramma per ridimensionarne i limiti di
  frequenza o di tempo, trascina il rettangolo stesso per riposizionarlo mentre ascolti dal vivo, oppure regola con
  precisione **Lo / Hi Hz**, **Profondità** (da 0 a -36 dB), **Tutti** (applica all’intero brano anziché solo
  all’intervallo di tempo tracciato) e gli interruttori on/off nell’elenco **Tagli mirati** nella barra laterale.
- **Originale, Rifinito e Rimosso** (tasti 1, 2 e 3) suonano in sincronia, quindi passare dall’uno all’altro è
  immediato. Rimosso è solo ciò che è stato tolto: se voce o batteria vi si sentono chiaramente, le correzioni sono
  troppo forti. Rifinisci eguaglia 1:1 il volume di riproduzione normalizzato del take (con una protezione di picco
  trasparente a -1 dBFS) così aprire o chiudere Rifinisci non provoca salti di volume. **Stessa intensità** riproduce
  Originale e Rifinito allo stesso livello, e **Alza Rimosso** riproduce Rimosso 12 dB più forte. Su un take con
  mastering, **Con il mastering** riproduce Originale e Rifinito attraverso la catena di mastering attiva Rust WASM o
  Web Audio e si aggiorna dal vivo quando regoli i controlli in una finestra del Rack di mastering aperta sullo stesso
  take.
- **Trasporto e scorciatoie:** i pulsanti accanto a Riproduci e le scorciatoie da tastiera corrispondono al lettore
  principale: **Spazio** riproduce o mette in pausa, **Inizio** torna all’inizio del loop attivo, del riquadro selezionato
  o del take, **Fine** salta alla fine, le frecce **Sinistra / Destra** saltano indietro o avanti di 10 secondi
  (**Maiusc + Freccia** a passi di 2 secondi) e le frecce **Su / Giù** regolano il volume. Cliccando in qualsiasi punto
  della barra **Tolto** si salta direttamente a quel punto del brano.
- **Lo spettrogramma** mostra la versione che stai ascoltando, con la striscia **Tolto** sotto che segna dove è stato
  tolto di più. Canale, scala delle frequenze, intervallo, soglia e colori si possono cambiare. In modalità **Loop**,
  trascina sullo spettrogramma per mettere in loop un tratto: il loop segue le impostazioni dal vivo mentre le cambi, e
  l’immagine si ingrandisce su di esso. **Brano completo** rimuove il loop.
- Rifinisci lavora sul take così come è stato renderizzato, prima del mastering e della normalizzazione. Il take conserva
  le impostazioni dei cursori e dei tagli mirati, e la sua **R** è accesa finché ne ha.
- **Tieni come nuovo take** renderizza l’intero take sul server con esattamente le stesse correzioni e gli stessi tagli
  mirati, lo aggiunge accanto all’originale e chiude Rifinisci. L’originale resta com’è.

L’ascolto dal vivo e il ridisegno dello spettrogramma girano in WebAssembly nel browser sulla CPU (con ripiego sul server
su HTTP remoto in chiaro); non viene scaricato nulla di extra, e Rifinisci non richiede una GPU.

---

## Video musicali {#music-videos}

Yeufonic può fare un video musicale per un take. Un cantante lo interpreta, con labbra che seguono le parole, le scene
raccontano una storia intorno, e i tagli cadono sul battito. Tu scegli chi canta e che aspetto deve avere, l'app fa il
resto. Ci sono esempi su [yeufonic.com/videos](https://yeufonic.com/videos/).

Un video è fatto di tante inquadrature brevi, una dopo l'altra, che poi vengono montate. Ci vuole molto più tempo che
per la canzone, quindi avvialo quando per un po' non ti serve il computer. Tutto gira sul tuo PC.

### Cosa serve per i video musicali {#what-you-need-for-music-videos}

- **Una scheda grafica NVIDIA.** Provato su una scheda con 16 GB di memoria video, in un PC con 64 GB di RAM. Il
  modello video è più grande della memoria della scheda, quindi una parte aspetta nella RAM del PC. Anche le schede
  più piccole ce la fanno, ma molto più lentamente: un utente ha creato video di canzoni intere su una RTX 4060 con 8
  GB, in un PC con 32 GB di RAM.
- **Il motore ComfyUI**, su Windows, Linux o Docker. I video musicali non funzionano su un Mac né con yue2.cpp.
- **Circa 60 GB di spazio libero su disco:** 40 GB per il modello video, il resto per i video.
- **Qualcosa con cui scrivere e disegnare.** La storia la scrive il modello delle bozze di testo (Gemma) o un LLM
  esterno, e il cantante e le scene li disegna FLUX.2 klein o un modello di immagini esterno: vedi [Un'immagine per
  ogni take](#a-picture-for-each-take). Senza questi puoi comunque fare un video, ma segue l'immagine del take e non
  ha una storia sua.

### Aggiungere il modello video {#adding-the-video-model}

Il modello video è LTX-2.5 di Lightricks, un download di 40 GB. L'installer lo aggiunge per te, ma lo lascia fuori se
non lo scegli. Se hai già Yeufonic, sceglilo al prossimo aggiornamento oppure esegui di nuovo l'installer:

- **Windows:** spunta **Music videos (LTX-2.5)** nella pagina dei componenti dell'installer.
- **Linux:** esegui `yeufonic setup` e rispondi sì a **Music videos**, oppure esegui `yeufonic setup --videos`.
- **Docker:** esegui `sh scripts/fetch-models.sh --videos`, poi riavvia Yeufonic.

Questo aggiunge anche Gemma e FLUX.2 klein se non li hai, così l'app può scrivere la storia e disegnare le scene.
Quello che hai già resta com'è. LTX-2.5 ha una sua licenza, la
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), che accetti
aggiungendolo.

Nel pannello del take compare ora il pulsante **Video**. Se manca un file, la scheda **Video** dello Studio artwork ne
dice il nome: esegui di nuovo l'installer e scaricherà quello che manca.

### Il tuo primo video {#your-first-video}

Scegli un take e premi **Video** nel pannello del take. Il take ha prima bisogno di un'immagine, perché il video parte
da lì. Lascia attivo **Guidato**: ti porta attraverso cinque passi, e non viene fatto nulla finché non premi il
pulsante in basso.

1. **Cantante.** Di' chi canta: una foto, qualcuno che l'app disegna per te, la persona in copertina, o nessuno. Uno
   strumentale salta questo passo.
2. **Look.** Scegli un look e un formato: orizzontale per TV o YouTube, verticale per il telefono, o quadrato. Poi
   premi **Scrivi la storia**.
3. **Storia.** Leggila e cambia le parole che vuoi. **Scrivine un'altra** te ne dà un'altra. Quando ti piace, premi
   **Disegna le scene**.
4. **Scene.** Ora c'è un'immagine per ogni inquadratura. È il momento migliore per correggere, perché un'immagine si
   ridisegna in fretta e un'inquadratura no. Fai clic su una per sentire il suo pezzo di canzone, cambiare cosa
   succede o ridisegnarla. Poi premi **Fai il video**.
5. **Video.** Le inquadrature vengono fatte una alla volta, e puoi guardare ognuna appena è pronta. Dopo l'ultima
   vengono montate e il video parte.

Puoi chiudere la finestra e continuare a usare l'app: l'indicatore nella barra in alto mostra a che punto è il video.
Le canzoni che avvii nel frattempo aspettano che finisca. **Ferma** conserva le inquadrature già fatte, e **Continua**
fa il resto più tardi.

Per tornare indietro di un passo, fai clic sul suo nome in alto. Tornare indietro non cambia nulla finché non premi il
pulsante di quel passo.

### Scegliere il cantante {#choosing-the-singer}

- **Una foto** funziona meglio se è nitida e ben illuminata, con una sola persona rivolta verso l'obiettivo.
  Aggiungine una con **+**, o scegline una che hai già usato. **Tutti i ritratti** mostra quelle degli altri tuoi take.
- **Più foto della stessa persona** aiutano il cantante a sembrare sé stesso da ogni lato. Aggiungine fino a dieci: con
  una scelta, premi il piccolo **+** su ognuna delle altre. Includine una che mostri bene il volto di fronte. Dalla vita
  in su è l'ideale.
  La prima volta che premi il piccolo **+** ti viene chiesto **Chi è?** Scegli **Stesso cantante**.
- **Disegna qualcuno** crea un cantante da poche parole, come *una donna sui trent'anni, capelli corti e scuri, giacca
  di jeans*. **Arricchisci con LLM** ne fa prima una descrizione completa, che di solito dà un'immagine migliore.
- **Un'immagine da un'altra app** è una buona scelta per un personaggio preciso o uno stile disegnato. Falla con lo
  strumento che preferisci, poi aggiungila con **+** come foto.
- **Due cantanti:** quando il testo segna le righe con `[male vocal]` e `[female vocal]`, il passo chiede chi canta
  quali. Le righe segnate `[both vocals]` li mostrano insieme.
  In una scena, scrivi *il cantante*, *la cantante* o *entrambi i cantanti* per scegliere chi c'è.
  Anche un testo che non segna nessuno può avere due cantanti: premi **Aggiungi un secondo cantante** e ogni verso va
  all'uomo o alla donna, secondo chi si sente. Se i due sono invertiti, premi **Scambia le voci**.
  Puoi anche premere il piccolo **+** su un ritratto e scegliere **Secondo cantante**. Se la storia era già scritta, premi **Scrivine un'altra**
  nel passo **Storia** per averli entrambi.
- **Dettagli,** sotto l'immagine del cantante, lo mantiene uguale da una scena all'altra. Scegli capelli, barba,
  occhiali e vestiti, oppure descrivili tu con **Personalizzato…**, e aggiungi altro, per esempio una cicatrice. Ciò che
  resta su **Come nell'immagine** segue la foto. Con **Compila dall'immagine** Gemma guarda l'immagine e compila ciò che
  non hai impostato.
- Anche **Umore del cantante** è in **Dettagli**: felice, triste, arrabbiato, neutro, entusiasta o rilassato. È l'aria
  che ha mentre canta. Una singola inquadratura può avere un umore suo: vedi [Cambiare
  un'inquadratura](#changing-a-shot).
- **I tuoi cantanti vengono disegnati una sola volta** per ogni luogo e look. Se ridisegni le scene, o torni a un look
  precedente, si usano le stesse immagini.

### Scegliere un look {#choosing-a-look}

Il look decide il luogo, la luce e quanta storia c'è. La storia vera e propria viene scritta ogni volta per la tua
canzone, quindi lo stesso look dà un video diverso per ogni canzone.

| Look | Cosa ottieni |
|---|---|
| **Come la copertina** | Il mondo dell'immagine del take |
| **Esecuzione**, **Live** | Soprattutto il cantante. Live è un concerto, ripreso in una dozzina di modi diversi, con tagli più veloci dove la musica cresce |
| **Storia**, **Viaggio in auto**, **Mistero** | Un cortometraggio con il tuo cantante |
| **Storia d'amore**, **Cuore spezzato**, **Festa in casa**, **Filmini di famiglia**, **Mondo in miniatura** | Un cortometraggio con i suoi personaggi. Il tuo cantante è solo nelle inquadrature cantate. Con due cantanti, **Storia d'amore** parla di loro |
| **Animazione**, **Anime**, **Libro illustrato** | Disegnato o dipinto, con il tuo cantante nella storia |
| **Sognante**, **Città al neon**, **Campagna aperta** | Un luogo e un'atmosfera più che una storia |
| Da **Anni '60** a **Anni 2000** | Lo stile di un decennio, dalla psichedelia all'hip-hop |

### Cambiare un'inquadratura {#changing-a-shot}

Ogni tanto un'inquadratura viene male: una mano strana, un viso non proprio giusto. Non serve rifare tutto il video.

1. Fai clic sull'inquadratura nella fila sotto il video.
2. Scegli cosa fare: **Rifai questa inquadratura**, cambiare le parole e premere **Usa queste parole**, trasformarla in
   una scena o in un'inquadratura del cantante, **Cambia il cantante**, oppure scegliere un altro **Umore del
   cantante**.
3. Fai lo stesso con le altre, poi premi **Fai le modifiche**.
4. Quando ti piace quello che vedi, premi **Monta il video** per fare il video finito.

Alcune inquadrature continuano quella prima, quindi cambiarne una cambia anche la successiva; l'app te lo dice.
**Torna alla precedente** annulla una modifica che non ti piace.

### Guardare e salvare un video {#watching-and-saving-a-video}

- **Scarica** salva il video come MP4, pronto da condividere. Se hai masterizzato la canzone, il video ha il suono
  masterizzato. Anche **Salva** sulla scheda del take può farne uno: scegli **Video** e spunta **con il video
  musicale**.
- Un take con un video ha un pulsante video sulla sua scheda.
- **Playlist → Video** elenca tutti i take che ne hanno uno e li riproduce uno dopo l'altro.
- Nel **Visualizzatore** (V), la scena **Video** lo riproduce a schermo intero.
- **Un take può avere più video.** Farne un altro conserva quelli che hai. L'elenco **Video** nella scheda Video mostra
  ognuno con la sua dimensione: fai clic per riprodurlo, o premi **Usa questo** perché lo usino la scheda del take, il
  Visualizzatore e **Salva**.
- **Per liberare spazio,** elimina un video con **×**, o premi **Rimuovi** accanto alle sue inquadrature. Il video si
  riproduce anche senza, ma le sue inquadrature non si possono più cambiare una per una.
- **Un video mai finito** è anch'esso nell'elenco, e **Riprendi** lo riporta così puoi continuare. Restano gli ultimi
  tre di ogni formato.

### Controllo completo {#full-control}

**Controllo completo** mostra tutte le impostazioni insieme, per quando sai cosa vuoi. Non serve per fare un buon
video, e puoi passare dall'uno all'altro in qualsiasi momento. **Guidato** elenca cosa hai cambiato lì e può
rimetterlo a posto.

- **Qualità:** *Bozza veloce* è piccola, per giudicare le inquadrature prima di finire il video in alta qualità. *Alta
  qualità* è quella usata dal percorso guidato. *Qualità massima* ha più dettaglio, soprattutto nei visi, richiede più
  tempo e una scheda da 16 GB.
- **Ritmo dei tagli:** ogni quanto cambia l'immagine.
- **Scene senza il cantante:** quanta parte della canzone mostra la storia e quanta il cantante.
- **Tra le scene:** un taglio semplice, una dissolvenza incrociata, una dissolvenza e altri, o un misto.
- **Grana da pellicola:** una grana leggera, come la pellicola. Il file è diverse volte più grande.
- **Durata:** la canzone intera o uno spezzone. **Anteprima** fa qualche secondo per giudicare le impostazioni.
- **Storyboard:** una finestra per pianificare il video parte per parte: il luogo, l'atmosfera, la luce e cosa succede
  in ogni sezione della canzone. Fai clic su un'inquadratura del cantante per darle un **Umore del cantante** tutto suo.

### Condividere un video {#sharing-a-video}

Quando lo condividi, di' che il video è stato fatto con l'IA. Molti siti lo chiedono, e anche la licenza del modello
video. Chiedi prima di usare la foto di una persona reale: è il suo viso. Vedi [Copyright e
consenso](#copyright-and-consent).

### Se un video va storto {#if-a-video-goes-wrong}

- **È finita la memoria o si è fermato a metà.** Le inquadrature finite restano. Chiudi gli altri programmi che usano
  la scheda grafica, riapri la scheda **Video** e premi **Continua**. Se continua a succedere, usa *Alta qualità* e
  non *Qualità massima*.
- **Le labbra non seguono le parole.** Controlla che il testo sia quello che si canta davvero, poi rifai
  quell'inquadratura. L'inquadratura segue il testo così com'è scritto.
- **Un'inquadratura sembra deformata.** Rifalla. Se esce uguale, usa parole più semplici, con una sola cosa che
  succede.
- **Le scene non vanno con la canzone.** Torna a **Storia** e cambia lì le parole, o premi **Scrivine un'altra**.
- **Compare qualcuno che non è il tuo cantante.** Succede meno se una delle foto mostra bene il volto di fronte. Rifai
  l'inquadratura, o mettici la persona giusta con **Cambia il cantante**.
  In una scena, nomina il cantante nelle sue parole per farci comparire il tuo. Puoi scrivere nella tua lingua.
- **Il cantante cambia da una scena all'altra,** con la barba in una e senza nella successiva. Apri **Dettagli** sotto
  la sua immagine, scegli come deve apparire e ridisegna le scene.
- **I video occupano molto spazio.** Ogni video finito resta finché non lo elimini. [Spazio su disco](#storage) elenca i
  video di tutti i tuoi take e può toglierne molti insieme, o solo le loro inquadrature.

---

## Fermare, eliminare e ricominciare {#stopping-deleting-and-starting-again}

Su cosa sta lavorando il motore si vede nella barra in alto, accanto al nome: una pillola con il lavoro, il suo tempo, una riga
alla base che mostra a che punto è, e quanti lavori aspettano dietro. Nient'altro nella pagina cambia quando un
lavoro inizia o finisce. Cliccala per la scheda del lavoro: la fase, **ferma**, e **Prossimi**, i lavori in attesa, ciascuno con
**annulla**.

Un take in coda o in corso mostra **Annulla** sulla sua scheda, e **ferma** sulla scheda del lavoro ferma ciò su cui
il motore sta lavorando. Il titolo di un take sulla scheda del lavoro, nel suo elenco **Prossimi**, o nel lettore in
fondo alla pagina ti porta al take: al suo spazio, togliendo qualsiasi ricerca o filtro che lo nasconda. Eliminare un take ferma il suo lavoro e toglie i suoi stem. **Elimina** accanto a una
registrazione toglie il file e i suoi stem; le cover fatte da essa mantengono il loro audio e la partitura, ma non possono essere
renderizzate di nuovo.

**+ Canzone**, **+ Cover** e **+ Strumentale** nel pannello del take, o **Nuova canzone** accanto al
titolo dell'editor, ricominciano a partire dal take mostrato. Cancellano il titolo, il testo e la partitura,
e ripartono dai valori predefiniti: uno stile vuoto (con la parola chiave di una LoRA scelta), il limite di durata
abituale, Armonia Varia, varietà del piano normale, interpretazione Ampia (Standard per le cover), rifinitura della produzione attiva,
normalizzazione disattivata, e un seed nuovo non bloccato. Una LoRA scelta e una registrazione scelta restano scelte.
Il take mostrato lascia l'editor, così Renderizza non può agire su di esso per errore.

Le parole che avevi scritto ma non usato non vengono buttate: una barra propone di ripristinarle.

## La libreria {#the-library}

### Spazi {#spaces}

I take vivono negli **spazi**: uno spazio per canzone, per album o per bozze. Il nome dello spazio sopra i take è quello mostrato, e tutto ciò che fai finisce lì.

- **Sceglierne uno:** clicca il nome per l'elenco degli spazi. Scrivi per trovarne uno per nome, o sceglilo con le frecce e Invio. I cinque usati per ultimi vengono prima, poi tutti gli spazi, ognuno con quanti take contiene.
- **Nuovo spazio**, **Rinomina questo spazio**, **Importa take** ed **Elimina questo spazio** sono in fondo all'elenco. Eliminare un take o uno spazio sposta i take in **Trash**, in fondo all'elenco degli spazi, da dove puoi ripristinarli o spostarli altrove. Eliminare un take da **Trash**, premere **Svuota Cestino** o liberare Trash in **Impostazioni → Spazio su disco** rimuove definitivamente i suoi file dal disco.
- **Spostare un take:** il pulsante cartella su una scheda sposta quel take in un altro spazio, con i take che contiene.
- **Starter Pack:** una libreria opzionale e curata di take pronti da ascoltare e modificare, installati in uno spazio **Starter Pack** con le loro copertine, impostazioni di mastering, registrazione di cover, voce e LoRA di stile (saltando eventuali LoRA o voci già presenti e senza mai sovrascrivere i take esistenti). Attivato per impostazione predefinita sulle nuove installazioni Windows, Linux nativo e macOS e saltato per impostazione predefinita negli aggiornamenti per gli utenti esistenti; puoi aggiungerlo in qualsiasi momento con `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (Linux nativo), `setup.sh --demos` (macOS), oppure spuntando **Starter Pack (demo songs)** nell'installer di Windows. Aggiungendo `--reinstall` dopo `--demos`, o spuntandolo di nuovo nell'installer di Windows, tornano i take dimostrativi che hai eliminato (o l'intero spazio); quelli ancora in uno spazio, modificati o no, restano come sono.
- Le registrazioni sono condivise da tutti gli spazi, così una registrazione può essere coverizzata in più spazi.

### Take dentro un take {#takes-inside-a-take}

**Variazioni**, **Prova ancora** e **Checkpoint** fanno ciascuno diversi take di una canzone. Vengono salvati
**dentro** il take da cui sono nati, così lo spazio elenca le tue canzoni e non ogni render di ciascuna.
Checkpoints si preme nell'editor: con un take aperto lì, i suoi take vanno dentro quel take; per
una canzone nuova, che non ha ancora un take, il take dell'ultimo checkpoint spuntato (la LoRA finita, quando
è tra questi) contiene gli altri.

- **Il pulsante Dentro** compare tra i pulsantini in cima a una scheda quando il suo take contiene
  take, finiti o ancora in lavorazione, ed è **acceso in arancione**. Passaci sopra il mouse per leggere quanti sono
  pronti e quanti mancano. La scheda stessa è nettamente più chiara delle altre (nel
  tema chiaro, una tinta calda), così un take con take dentro spicca in un elenco. (Il pulsante del rack di mastering accanto si accende in verde allo
  stesso modo quando il take è masterizzato.)
- **Cliccalo** e si apre un pannello sotto la scheda con i take che contiene, ciascuno sulla propria scheda. Un
  take compare lì quando è finito; mentre viene fatto, si vede solo il take a cui appartiene.
  Clicca di nuovo il pulsante, o **Chiudi**, per chiuderlo.
- **Un take dentro un altro è un take come gli altri.** Ascoltalo, mettigli la stella, salvalo, separalo in
  stem, rinominalo, e fai doppio clic per aprirne la canzone e la partitura.
- **Un solo livello.** Un take dentro un altro non ne contiene, quindi la sua scheda non ha Variazioni né Prova
  ancora, e **Checkpoint** nell'editor è attenuato finché è il take aperto lì. **Tira fuori** (la freccia che esce da una scatola) lo rende un take a sé nell'elenco dello spazio, e allora può.
- **Gli strumenti dell'elenco seguono il pannello.** Mentre ce n'è uno aperto, **Seleziona tutto**, **Preferiti**, i pulsanti
  dei tipi, **Confronta**, **Elimina** e precedente e successivo del lettore agiscono sui take del
  pannello. Il take il cui pannello è aperto resta sulla pagina qualunque cosa dicano i filtri.
- **Ciò che suona dentro si vede fuori.** Se chiudi il pannello mentre suona uno dei suoi take,
  il pulsante Riproduci del take che lo contiene brilla d'oro, così vedi da dove viene il
  suono. Il verde indica ancora che è proprio quel take a suonare.
- **La ricerca li trova** come qualsiasi altro take, ovunque si trovino. Durante una ricerca, ciò che
  trova viene mostrato come schede semplici, e un take che è dentro un altro dice in quale.
- **Eliminare un take elimina i take che contiene.** L'avviso dice quanti. Estrai prima quelli che vuoi
  tenere.

I take fatti prima che esistesse questo restano dove sono, uno accanto all'altro nell'elenco.

### Schede {#cards}

Ogni scheda nomina le impostazioni che hanno dato forma al take — Armonia, Interpretazione, la voce registrata, Varietà del piano, il LoRA e le sue intensità, il seme, il motore che l'ha generato e la sua età —, così una scheda si legge come la ricetta che l'ha fatto. Un titolo resta sempre su una riga, finendo con … quando è lungo; passa il puntatore su titolo, impostazioni o stile di una scheda per leggere tutto.

**I take con lo stesso nome sono numerati.** Le cover prendono il nome della loro registrazione, quindi accanto al secondo take
di un nome c'è **#2**, accanto al terzo **#3**, e così via. Un take tiene il suo numero quando un altro viene eliminato.

**Nota**, la matita tra i piccoli pulsanti di una scheda e nella riga in alto dell’editor, conserva qualche parola tua sulla take: a cosa serve, la parte da tenere, cosa tagliare. La matita è accesa finché la take ha una nota, e passandoci sopra la nota appare. **Cerca take** trova le take anche dalle loro note, e il file della ricetta della take (Salva → Take) porta con sé la nota. Una take fatta a partire da questa inizia senza.

**Salva** chiede in che formato scaricare il take. Parte da ciò che hai salvato l'ultima volta, e senza scelta la prima volta.

- **FLAC, WAV o MP3:** l'audio. Un FLAC o un MP3 porta anche il tempo e la tonalità della partitura del take, che le DAW e i programmi per DJ leggono. Un FLAC o un MP3 porta anche l'immagine della copertina e la sua riga dell'artista (dalla scheda Testo dello studio artwork); un WAV, l'artista.
- **Per una DAW:** uno zip con il take in WAV a 24 bit, i suoi stem se ci sono, la partitura in MIDI e ABC, una griglia di accordi con tempo e tonalità, e la ricetta. Con il rack di mastering attivo, il WAV è masterizzato.
- **Video**, per un take con immagine: un MP4 della canzone che mostra l'immagine della sua scheda (video H.264, audio AAC a 192 kbps). Le app di messaggistica come WhatsApp lo inviano e riproducono come video, dove un file audio va come documento.
- **Includi traccia click:** una spunta sotto i formati che aggiunge una traccia click MP3 rilevata sui battiti, seguendo il tempo reale del take da 0:00 (con i battiti forti accentati). Con FLAC, WAV, MP3 o Video selezionato li raccoglie entrambi in un unico zip; con **Per una DAW** inserisce la traccia click direttamente nello zip DAW; senza alcun formato scelto salva l'MP3 del click da solo (oppure nello zip con **Take**). Usa Beat This! sulla CPU e salva nella cache i battiti rilevati accanto all'audio.
- **Take**, accanto: la ricetta della take, da conservare, condividere o importare. Vedi [File take: salvare e importare](#take-files-saving-and-importing).
- Con il rack di mastering attivo, ogni formato ha il suono masterizzato.

**Cerca take** trova i take con ogni parola che scrivi da qualche parte nel titolo, nello stile, nel testo o nel nome del LoRA, senza distinguere maiuscole. Cerca nello spazio mostrato; **Tutti gli spazi**, accanto appena scrivi, cerca in tutti, e una scheda di un altro spazio dice quale. × o Esc lo svuotano. Il riquadro è vuoto a ogni apertura della pagina, e offre le tue ultime ricerche che hanno trovato qualcosa: cliccane una, o sceglila con le frecce e Invio.

**Scegliere cosa mostrare, e come:**

| Controllo | Che cosa fa |
|---|---|
| **Canzone**, **Cover**, **Strumentale** | Mostrano i take di quei tipi: accendine uno o più, o nessuno per tutti. |
| **Preferiti** | Mostra solo i take con la stella; clicca di nuovo per mostrarli tutti. |
| Le icone di disposizione | Schede **comode** più larghe con più del prompt, o **compatte** più strette; **tutta la larghezza** della finestra o una colonna centrata; ogni take **ripiegato** sulla sua riga di intestazione. Quelle in uso sono accese in verde; passa il puntatore su un'icona per leggere cosa fa un clic. |

Mentre i take sono ripiegati, il pulsante in alto a destra di una scheda apre solo quella scheda, e un clic in qualunque punto fuori la ripiega. Una scheda ripiegata con degli stem mostra un bollino **Stem**, che la apre allo stesso modo.

**Selezionare i take.** Spunta dei take e la riga offre ciò che si può fare con essi, al posto dei tipi e della disposizione: quanti ne hai scelti, **Confronta**, **Elimina** e **Fatto**, che li deseleziona. **Seleziona tutto**, in fondo alla riga, spunta ogni take mostrato.

### File take: salvare e importare {#take-files-saving-and-importing}

Un file take è la ricetta di una take: tutto ciò che l’ha creata tranne il suo audio, in un piccolo file (`<title>.yeufonic.json`), da conservare, condividere con un altro utente di Yeufonic o importare di nuovo. Una take nata da una registrazione può portare con sé quella registrazione, e ogni take il suo audio, così arriva intera.

**Salvare.** In **Salva**:

- **Take**, accanto: la ricetta del take, un piccolo file (`<title>.yeufonic.json`) con il suo testo, stile e partitura, i suoi semi e impostazioni, i suoi LoRA per nome e le impostazioni del rack di mastering, ma non il suo audio. Con un formato scelto anche, entrambi arrivano in uno zip; premi di nuovo il formato scelto per salvare solo la ricetta. Il file non contiene niente della tua installazione (né percorsi, né id, né chiavi), quindi si può conservare, o condividere con un altro utente di Yeufonic.
- **con la sua registrazione**, una spunta sotto Take per una take nata da una registrazione (una cover, o uno strumentale da una registrazione): anche la registrazione, così come è stata caricata, entra nello zip, in `recording/`, per importare la take intera.
- **Usa come registrazione**, sotto Salva: il take, così come suona, diventa una registrazione con partitura e testo, elencata in **Dai take** quando scegli una registrazione per una cover o uno strumentale. Non si scarica nulla e non occupa spazio in più: take e registrazione condividono un file, ed eliminarne uno lascia l’altro.

**Importare.** **Importa take**, nell'elenco degli spazi, crea un nuovo take nello spazio mostrato da un file così; trascinare il file sulla libreria fa lo stesso. Il take contiene il piano, pronto da generare, quindi si può controllare o cambiare prima.

| L’importazione contiene | La take arriva come |
|---|---|
| Solo il file take | la take con il suo piano, pronta da renderizzare; una cover resta una cover, esegue la propria partitura ed è collegata alla registrazione appena questa è nella libreria |
| Il file take e la registrazione | la cover intera, collegata alla registrazione |
| Il file take e il suo audio | la take già fatta, pronta da ascoltare |
| Tutti e tre | la cover intera, fatta |

- Entrambi i motori possono generarlo: la stessa partitura e lo stesso seme sullo stesso motore danno un take molto simile, sull'altro motore uno diverso.
- Un LoRA che nomina e che qui non è installato viene segnalato all'importazione, così puoi installarlo o sceglierne un altro prima di generare.
- Una take arriva del tipo con cui è stata salvata, con tutte le impostazioni. Importa uno zip salvato con il suo audio, la sua registrazione o entrambi, oppure scegli il file della take insieme alla sua registrazione: la registrazione entra nella libreria (o si usa la stessa già presente) e la take viene collegata; con il suo audio, la take arriva finita, pronta da ascoltare. Una cover importata senza registrazione esegue la propria partitura, e viene collegata alla registrazione appena questa viene importata o scelta per lei nell’editor.
- **La sua armonia vocale** viene anche lei, per sezione del testo (il secondo ritornello, per esempio), con livello e posizione di ogni voce. Importata senza il suo audio, l'armonia viene aggiunta quando la take viene renderizzata. Importata con l'audio, l'armonia è in quell'audio, quindi una nuova armonia renderizza di nuovo la take invece di sovrapporsi.

### Un'immagine per ogni take {#a-picture-for-each-take}

Ogni nuovo take riceve un'immagine della canzone.

- **Dove si vede:** tenue dietro la scheda del take, in cima al pannello del take quando lo scegli, e dietro l'editor quando il take vi è aperto.
- **Quando viene fatta:** disegnata su questo PC, aspetta che non si stia facendo nessuna canzone, così non rallenta mai un piano né una generazione, e compare poco dopo la fine della canzone. Disegnata da un LLM esterno, viene fatta mentre il take si genera.
- **Come viene fatta,** in due passi: titolo, stile e prime parole del take diventano una **descrizione** di un'immagine, poi un modello di immagini la **disegna** su bianco, e il bianco viene tolto, lasciando l'immagine su sfondo trasparente.
- **Un take fatto dentro un altro** (Prova altri, Variazioni, Checkpoint) mostra l'immagine del take in cui si trova invece di averne una propria.
- Un modello di immagini non disegna una band o una persona reali, quindi la descrizione omette i nomi; e le scritte proprie dell'immagine restano morbide, per non fare a gara con quelle della scheda.

#### Due modi di disegnare: FLUX.2 klein su questo PC, o un LLM esterno {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

Le immagini hanno bisogno di qualcosa che sappia disegnare. Ce ne sono due, e puoi averne uno, entrambi o nessuno.

| | FLUX.2 klein, su questo PC | Il modello di immagini del tuo LLM esterno |
|---|---|---|
| Cos'è | un piccolo modello di immagini che gira nel motore, accanto a YuE2 | il modello di immagini del fornitore stesso, come quello di Gemini |
| Quanto costa | nulla; circa 8 GB di disco | ogni immagine è una richiesta al fornitore, che può essere a pagamento |
| Cosa lascia il PC | nulla: la descrizione la scrive Gemma su questo PC, o viene fatta dal take stesso | il titolo, lo stile e le prime parole del take, e la descrizione |
| Quando gira | sulla GPU quando non si sta facendo alcuna canzone: dopo la tua canzone, mai sulla sua strada | accanto ai render, mentre girano |
| Cosa imposti | un'opzione di installazione | l'LLM esterno in Impostazioni, con un fornitore che offra un modello di immagini |

**Per disegnare su questo PC, installa FLUX.2 klein.**

- **Windows:** spunta **FLUX.2 [klein]** nella pagina dei componenti dell'installer. Non è spuntato
  a meno che tu non lo scelga. Un'app installata riceve la stessa pagina all'aggiornamento, oppure esegui di nuovo l'installer
  dalla pagina della release: la casella viene ricordata dopo, e un aggiornamento non lo scarica mai due volte. Sono
  tre file, circa 8 GB in tutto.
- **Mac:** rispondi sì quando lo chiede la finestra di configurazione, oppure chiudi Yeufonic ed esegui `setup.sh --pictures`.
- **Linux:** scegli **FLUX.2 klein 4B** durante la configurazione (oppure esegui `yeufonic setup --picture-model 4b`).
- **Docker:** esegui `sh scripts/fetch-models.sh --pictures`, che mette i tre file in `models/`
  (`diffusion_models`, `text_encoders` e `vae`) e verifica ciascuno, poi riavvia l'app con
  `docker compose restart app` perché li trovi.

**Installare manualmente i modelli di immagine opzionali (FLUX.2 klein 9B e FLUX 3 klein).** Yeufonic non scarica mai automaticamente i modelli FLUX con accesso vincolato o licenza non commerciale; scarica i loro file una volta e mettili nella cartella dei modelli. Installa prima **FLUX.2 klein 4B** (sopra): entrambi i modelli condividono il suo VAE (`flux2-vae.safetensors`) e, con `yue2.cpp`, quel passaggio installa anche il server delle immagini.

Dove si trova la cartella dei modelli (sia **ComfyUI** sia **yue2.cpp** leggono esattamente la stessa cartella su ogni piattaforma):

| Piattaforma | Cartella dei modelli | Come riavviare Yeufonic dopo la copia |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (o `<cartella di installazione>\engine\ComfyUI\models\`) | Clic destro sull’icona di Yeufonic nell’area di notifica → **Esci**, poi riapri Yeufonic |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (o `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Esegui `yeufonic stop` e poi `yeufonic start` (oppure chiudi e riapri dal menu delle applicazioni) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Chiudi Yeufonic (`⌘Q`) e riaprilo |
| **Docker** | `models/` nella cartella di Yeufonic | Esegui `docker compose restart app` |

Dentro quella cartella, metti i modelli di immagine in `diffusion_models/` e gli encoder di testo in `text_encoders/` (crea la sottocartella se manca). Mantieni ogni nome file **esattamente come scaricato**: Yeufonic riconosce ciascun modello solo da quei nomi esatti.

**FLUX.2 klein 9B, se hai la scheda grafica adatta.** klein ha una versione più grande, più dettagliata (soprattutto su mani e volti), pensata per schede con più memoria video. I suoi file richiedono accettazione su Hugging Face sotto la **licenza non commerciale** di Black Forest Labs.

- **Disco:** circa 18 GB per la coppia ComfyUI abituale (modello FP8 + encoder FP8; 16 GB con FP4), o circa 14,4 GB con yue2.cpp (modello FP8 + encoder GGUF Q4_K_M), oltre ai file del 4B. Richiede il VAE del 4B (`vae/flux2-vae.safetensors`), quindi installa prima il 4B.
- **Memoria video:** funziona su una scheda da 16 GB, occupandola quasi tutta durante il disegno. Le immagini attendono la fine del brano; con meno memoria è più lento e il 4B è la scelta migliore.
- **Motore:** sia ComfyUI sia yue2.cpp (ciascuno usa il proprio encoder di testo qui sotto).

1. **Scarica il modello in `diffusion_models/`:** accedi a Hugging Face, accetta la licenza su [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) e scarica `flux-2-klein-9b-fp8.safetensors` (9,4 GB, per NVIDIA su ComfyUI o yue2.cpp). Su Mac, scarica `flux-2-klein-9b.safetensors` a piena precisione da [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B).
2. **Scarica l’encoder di testo in `text_encoders/`:**
   - **Con ComfyUI:** da [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (senza accesso), scarica `qwen_3_8b_fp8mixed.safetensors` (8,7 GB, scelta abituale NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 GB, più compatto) o `qwen_3_8b.safetensors` (16,4 GB, piena precisione per Mac).
   - **Con yue2.cpp (Windows, Linux o Docker):** il server delle immagini non può leggere gli encoder FP8/FP4 di ComfyUI; scarica invece `Qwen3-8B-Q4_K_M.gguf` (5,0 GB, consigliato) o `Qwen3-8B-Q8_0.gguf` (8,7 GB) da [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF).
3. **Riavvia Yeufonic e selezionalo:** riavvia Yeufonic come indicato nella tabella sopra, poi apri **Impostazioni → Immagini dei take: modello** e scegli *FLUX.2 klein 9B*. La nota nell’editor riporterà *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, per il lettering e schede da 12 GB o più.** FLUX 3 Image Klein di Black Forest Labs disegna partendo da una descrizione completa della scena (come quelle scritte da Gemma o dall’LLM esterno) e rende bene il testo, ideale per **Titolo del brano sull’immagine**. I suoi pesi sono distribuiti con la **FLUX Kommunity License** (uso non commerciale e uso commerciale delle immagini generate sotto la soglia di ricavi prevista dalla licenza; leggila prima dell’uso).

- **Disco:** circa 11 GB per la coppia int8 di ComfyUI, o circa 8,7 GB per la coppia GGUF Q8_0 di yue2.cpp (meno con quantizzazioni minori), oltre ai file del 4B. Richiede il VAE del 4B (`vae/flux2-vae.safetensors`), quindi installa prima il 4B.
- **Memoria video:** circa 11 GB con ComfyUI, o circa 7–10 GB con yue2.cpp a seconda della dimensione GGUF. Usa 16 passi (contro i 4 di FLUX.2 klein), quindi ogni immagine richiede un po’ più tempo.
- **Motore:** sia ComfyUI sia yue2.cpp. ComfyUI usa i file safetensors qui sotto; yue2.cpp usa file GGUF.

1. **Con ComfyUI (Windows, Linux, Mac o Docker):**
   - Accedi a Hugging Face e accetta la licenza su [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Modello in `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5,8 GB, scelta abituale NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 GB, per RTX serie 50) o `flux3-image-klein-bf16.safetensors` (11,1 GB, piena precisione per Mac).
   - **Encoder di testo in `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB, per NVIDIA) o `qwen3vl_4b_bf16.safetensors` (8,9 GB, per Mac).
2. **Con yue2.cpp (Windows, Linux o Docker):** il server delle immagini non può leggere il modello int8 di ComfyUI; scarica invece i file GGUF ad accesso libero. Puoi anche scaricarli automaticamente con il comando dedicato (**Docker:** `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`; **Windows:** `setup.ps1 -InstallDir <cartella di installazione> -Engine yue2cpp -Flux3`):
   - **Modello in `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6,2 GB, consigliato) da [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (funzionano anche `flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` e `Q4_0` per schede più piccole).
   - **Encoder di testo in `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 GB, consigliato) da [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (funzionano anche `Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 GB, oppure `Qwen3-VL-4B-Instruct-*.gguf` da [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF)). Se hai già `qwen3vl_4b_int8_convrot.safetensors` di ComfyUI (da FLUX 3 o FIBO 2.0), il server può usare anche quello, ma il GGUF Q4 usa meno memoria.
3. **Riavvia Yeufonic e selezionalo:** riavvia Yeufonic come indicato nella tabella sopra, poi apri **Impostazioni → Immagini dei take: modello** e scegli *FLUX 3 klein*. La nota nell’editor riporterà *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, per l’aspetto di una fotografia e una scheda da 16 GB.** FIBO 2.0 di Bria disegna il più vicino a una vera
fotografia delle copertine a cui si ispirano le immagini: dettagli più nitidi, una profondità di campo naturale, i colori
della pellicola e più di ciò che chiede la descrizione. È una scelta di installazione facoltativa (non selezionata per
impostazione predefinita). **La sua licenza è CC BY-NC 4.0: solo uso non commerciale.** La licenza di FLUX 3 permette a
chi sta sotto il suo limite di fatturato di usare commercialmente ciò che disegna; con FIBO, qualsiasi uso commerciale,
compresa la copertina di una canzone che vendi, richiede un accordo con Bria. Leggi la licenza prima di usarlo.

- **Per installarlo:**
  - **Windows:** spunta **FIBO 2.0 (take pictures)** nella pagina dei componenti del programma di installazione (oppure esegui `setup.ps1 -Fibo`).
  - **Linux:** scegli **FIBO 2.0** quando richiesto da `yeufonic setup` (oppure esegui `yeufonic setup --picture-model fibo2`).
  - **Mac:** rispondi sì quando la configurazione chiede di FIBO 2.0, oppure esegui `setup.sh --fibo` (precisione piena BF16, ~28 GB, richiede 32 GB+ di memoria).
  - **Docker:** esegui `sh scripts/fetch-models.sh --fibo`, poi `docker compose restart app`.
- **Disco:** circa 15,6 GB su NVIDIA (modello, componente turbo, encoder di testo Qwen3-VL e VAE di FLUX.2 — circa 10,4 GB se l’encoder di FLUX 3 e il VAE del 4B sono già installati). Circa 28 GB a precisione piena su Mac.
- **Memoria video:** circa 12,5 GB mentre disegna, quindi una scheda da 16 GB. Una scheda più piccola ne sposta una parte
  altrove, il che è molto più lento.
- **Tempo:** con il componente turbo, più o meno quanto FLUX 3. Senza, FIBO disegna con le sue impostazioni, circa otto
  volte tanto.
- **La copertina:** disegnata da FIBO, la cornice attorno alla fotografia non ha la sottile linea scura, che FIBO
  disegnava come barre spesse e un riquadro attorno al titolo.
- **Motore:** solo il motore ComfyUI.

1. **Il modello,** da [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), senza accesso, nella cartella
   `diffusion_models`: `fibo2_dev_int8_convrot.safetensors` (8,4 GB, la scelta abituale su una scheda NVIDIA) o
   `fibo2_dev_bf16.safetensors` (16,5 GB, piena precisione, per un Mac).
2. **Il suo componente turbo,** dalla stessa pagina, nella cartella `loras`:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). Non è un LoRA di stile e non viene proposto come tale.
3. **Il suo encoder di testo,** se FLUX 3 non è installato: `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB) o
   `qwen3vl_4b_bf16.safetensors` (8,9 GB, per un Mac), dalla stessa pagina, nella cartella `text_encoders`.
4. **Lascia che l’app li veda, e sceglilo:** riavvia Yeufonic (con Docker, `docker compose restart app`), poi imposta
   **Immagini dei take: modello** nelle Impostazioni su *FIBO 2.0*. La nota dell’immagine nell’editor dice *drawn by
   FIBO 2.0 on this PC*.

**Per disegnare con un LLM esterno,** apri Impostazioni e imposta **LLM per scrivere testi e tag di stile** sull'[LLM esterno](#external-llm),
con il suo **URL dell'API**, la sua **chiave API** e il suo **modello**, come per i testi. Il fornitore deve avere un modello
di immagini: Gemini ce l'ha (si usa `gemini-3.1-flash-image` a meno che tu non ne nomini un altro), e a un fornitore compatibile con OpenAI
si chiede `gpt-image-1`. L'app chiede al fornitore il suo elenco di modelli, in background,
all'avvio, quando queste impostazioni cambiano e ogni poche ore, e disegna lì solo quando l'elenco
ha il modello di immagini.

Senza nessuno dei due, **Immagini dei take** in Impostazioni dice **Nessuna immagine: lo sfondo predefinito**, con una riga su come
averle, e la scelta di farle non è selezionabile.
Imposta l'uno o l'altro e si attivano: da lì in poi vengono fatte immagini per i take che crei.

#### Gestire le immagini in Impostazioni {#managing-pictures-in-settings}

| Impostazione | Cosa fa |
|---|---|
| **Immagini dei take** | *Fanne una per ogni take nuovo* (predefinito quando qualcosa può disegnare), o *Solo su richiesta*, dove un take mantiene lo sfondo predefinito finché non ne fai una dal suo quadrato o dal pulsante Immagine dell'editor. Le impostazioni qui sotto danno forma a un'immagine fatta in entrambi i modi. È *Nessuna immagine* finché nulla qui può disegnare. |
| **Immagini dei take: disegnate da** | *Questo PC se klein è installato, altrimenti l'LLM esterno* (predefinito), *Questo PC (il modello qui sotto)* o *Il modello di immagini dell'LLM esterno*. Quale klein disegna su questo PC (FLUX.2 klein 4B o 9B, o FLUX 3 klein) si sceglie in **modello**. Anche FIBO 2.0 si sceglie lì. |
| **Immagini dei take: modello** | *FLUX.2 klein 4B* (predefinito), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, o *9B dove i suoi file sono installati, altrimenti 4B*. Solo per immagini disegnate su questo PC. Il 9B e FLUX 3 non vengono mai installati per te; *FIBO 2.0* è un’opzione di installazione (solo per uso non commerciale): vedi [FLUX.2 klein 9B e FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) più sopra. Se quello chiesto non c'è, ne disegna un altro, e Impostazioni dice quale. |
| **Immagini dei take: descritte da** | chi scrive il prompt di immagine, dal titolo del take, dallo stile artistico qui sotto, dal suo stile e dal suo testo (fino a 50 righe). *Gemma locale se installato, altrimenti il take stesso* (predefinito), chiunque disegni. *Gemma locale*: scritto su questo PC; richiede l'opzione Bozze dei testi. *Dal take stesso*: nessun LLM; una descrizione fatta con il titolo, lo stile e le prime parole del take, la più rapida, e non viene inviato nulla. Oppure l'*LLM esterno*, una richiesta per immagine; quando non è disponibile, o passi agli LLM locali per la sessione, Gemma le scrive al suo posto se è installato. |
| **Immagini dei take: stile artistico** | come deve apparire l'immagine, dato all'LLM che scrive il prompt di immagine (attenuato quando il take si descrive da sé). Per impostazione predefinita un design astratto e surreale nello stile delle copertine degli anni Settanta e Ottanta, senza testo né persone. Quando inserisci uno stile artistico personalizzato, le istruzioni integrate in stile Hipgnosis e sull'usura del vinile vengono escluse così che il tuo stile guidi l'intera immagine. Svuotato, torna al valore predefinito. |
| **Immagini dei take: il tuo prompt** | parole per il prompt di ogni immagine, come *salt marsh, overcast*, fino a 512 caratteri. Vuoto (predefinito): nessuna. |
| **Immagini dei take: come usare il tuo prompt** | come viene usato **il tuo prompt**: *Prefisso* (predefinito, premesso al prompt dell'LLM) o *Sostituisci* (inviato direttamente al modello di immagini così com'è scritto, saltando LLM, stile artistico e usura). |
| **Immagini dei take: titolo della canzone sull'immagine** | *No* (predefinito) o *Sì*: il titolo della canzone viene scritto in grassetto sulla copertina, in maiuscole o minuscole, come l'hai scritto, anche quando è il nome di un artista (l'immagine stessa viene comunque descritta senza di esso). Quasi sempre l'immagine è incorniciata da una sottile linea scura dentro un bordo bianco spezzato, come in molte copertine degli anni Settanta, con il titolo centrato in una fascia più larga in alto o in basso. Circa una su cinque non ha bordo: il titolo sta sull'immagine, in un angolo o centrato in alto o in basso, in un colore smorzato preso dall'immagine, e all'LLM si chiede di lasciargli libera quella parte dell'immagine. Tutto ciò viene scelto a caso per ogni immagine. FLUX.2 klein può scriverlo con qualche refuso. Solo quando un LLM scrive il prompt di immagine. |
| **Immagini dei take: modello di immagini** | quale dei modelli del fornitore disegna. Solo per immagini disegnate dall'LLM esterno (sceglilo in **Disegnato da**; altrimenti attenuato), e vuoto per quello abituale del fornitore, che è quasi sempre quello che vuoi. |

Quindi con FLUX.2 klein installato e le impostazioni come vengono, le immagini si fanno interamente su questo PC, anche
quando l'LLM esterno scrive i tuoi testi: Gemma scrive ogni prompt di immagine dove sono installate le Bozze dei testi, e
senza di esso la descrizione viene fatta dal take stesso, senza LLM, il che non richiede tempo. Scegli *Il modello di immagini
dell'LLM esterno* perché le disegni il fornitore, o imposta **descritto da** su *Dal take stesso* per le
immagini più rapide, o su *LLM esterno* (una richiesta per immagine).

#### L'immagine di un take nell'editor {#a-take-s-picture-in-the-editor}

L'icona **Immagine** nella riga in alto della finestra dell'editor, accanto agli altri pulsanti del take, mostra l'immagine con due scelte:

- **Fai una nuova immagine** la rifà in background.
  - **Fai una nuova immagine con un nuovo prompt**, qui accanto, sotto l’immagine intera, nel menu immagine del visualizzatore e su una scheda senza immagine, usa per default **Disegna direttamente questo prompt** (inviato così com’è al modello di immagini, saltando LLM, stile artistico e prompt delle Impostazioni), con un interruttore per **Usa come stile artistico** al suo posto (usato invece di *Immagini dei take: stile artistico* delle Impostazioni solo per questa immagine, lasciando invariate le Impostazioni).
- **Usa lo sfondo predefinito** la toglie per sempre: per quel take non si fa più nessuna immagine, a meno che tu non la chieda. L'immagine che aveva resta tra le copertine precedenti del take, così si può riprendere.

Clicca l'immagine lì per vederla intera, grande quanto la finestra permette; un clic ovunque o Esc la mette via e lascia l'editor com'era. L'immagine intera ha sotto le stesse due scelte: scegli lì **Fai una nuova immagine** e l'immagine resta visibile mentre si fa la nuova, con ciò che sta accadendo tra i pulsanti, poi passa alla nuova quando è pronta.

Sulla scheda di un take, il quadrato in alto a sinistra mostra l'immagine quando ci passi sopra. Un take senza immagine offre lì invece **Fai una nuova immagine**, dove questo PC può fare immagini.

#### Lo studio artwork {#the-artwork-studio}

Lo studio artwork dà forma all'immagine di un take: da cosa viene disegnata, il testo sopra, chi la disegna e le immagini precedenti del take. Aprilo con **A** su un take scelto, con **Studio artwork (A)** nel menu Immagine dell'editor o con **Rifinisci (A)** sotto l'immagine di una scheda. **A**, Esc, × o un clic fuori lo chiude. Se hai messo del testo sulla copertina senza salvarlo, prima chiede. Esc in una casella di testo esce solo dalla casella.

L'immagine riempie il centro della finestra. Cliccala per vederla intera; finché il testo sopra non è salvato, la vista completa la mostra come la mostra lo studio. Il badge accanto al nome del take dice a che punto è la copertina: **Pronto** com'è stata creata o caricata, **Modificata** con testo salvato, **Ereditata** dal take che la contiene, **Predefinito** per lo sfondo predefinito, **Vuota** se non ce n'è ancora una. In alto, **Carica** fa di un file immagine la copertina, **Scarica** salva la copertina come la vedi in PNG, e **Sfondo predefinito** toglie l'immagine al take.

La scheda **Prompt** dice da cosa viene disegnata l'immagine, in due modi:

- **Guidato** costruisce il prompt per te:
  - **Stile Hipgnosis predefinito** disegna nello stile da copertina di disco dell'app, o nel tuo se le Impostazioni ne hanno uno (la scheda mostra quale). Disattivalo per scrivere **Il tuo stile artistico**, oppure lascialo vuoto e l'immagine segue solo la canzone.
  - **Lascia che il titolo ispiri l'immagine**, **Includi lo stile della canzone** e **Includi il testo** scelgono da cosa si fa la descrizione.
  - **Indicazioni visive aggiuntive** aggiunge dettagli tuoi: una palette, un angolo di ripresa, degli oggetti.
  - **Abbozza il prompt da controllare e modificare** scrive il prompt senza disegnarlo e lo passa a Diretto, da cambiare prima di disegnare.
- **Diretto** invia il tuo prompt al modello di immagini così com'è. **Abbozza dal take** ne scrive uno da cui partire, **Carica l'ultimo** riporta il prompt dell'immagine attuale, e **Svuota** svuota la casella. Ognuno si può annullare.

Sotto entrambi, **Scritto dal modello di immagini** chiede al modello di disegnare un titolo nell'immagine, dove e con le parole che scegli. Il modello disegna le lettere, quindi possono uscire sbagliate: per parole esatte usa la scheda Testo. **Usura della copertina** dà all'immagine l'aspetto di una copertina di disco consumata. Guidato ha anche **Auto**, consumata quando la canzone suona come un vecchio disco; Diretto ha solo Spento e Acceso, perché il tuo prompt è usato così com'è.

La scheda **Testo** mette del testo sull'immagine senza ridisegnarla. Le sue schede hanno il **Titolo** e la riga **Artista**, e **+** aggiunge altre righe; dai a ognuna carattere, dimensione, spaziatura, colore, ombra, contorno e sfondo. I **Layout rapidi** sistemano le due righe per te (Classico, Fascia di copertina, Minimale; Svuota toglie il testo), ognuno si può annullare, e un layout a cui torni è come l'avevi lasciato. Una riga Titolo o Artista vuota propone il titolo della take o l'ultimo artista che hai scritto; fai clic dentro per usarlo e modificalo da lì. Trascina il testo sull'immagine, o scegli uno dei nove punti di ancoraggio. **Bordo di copertina** incornicia l'immagine in una copertina bianco sporco anni '70 o in una cornice da galleria scura. Sopra l'immagine, **Con testo** e **Immagine pulita** passano dall'una all'altra. Ogni modifica passa sulla copertina appena la fai; l'immagine pulita e il layout restano, così il testo si può cambiare di nuovo o togliere con **Torna all'immagine senza testo**. Su un take senza immagine il testo resta come layout e va sull'immagine quando ne viene creata o caricata una. Con **Immagine pulita**, **Scarica** salva l'immagine senza testo. **Usa su altri take…** mette questo testo sugli altri take dello spazio che spunti, ognuno con il proprio titolo. Ai take senza spunta viene tolto il testo, dopo una conferma; **Tutti** e **Nessuno** spuntano o tolgono la spunta a tutti.

Una nuova immagine riceve il testo che avevi nello studio; cancellalo nella scheda Testo per tenere l'immagine senza testo.

La scheda **Modello** sceglie chi scrive il prompt e chi disegna, per questa immagine: **Autore del prompt (LLM)**, **Generatore di immagini**, il modello di disegno locale o quello di immagini esterno, e un **Seed**. Un seed che scrivi vale per ogni immagine finché non lo cancelli: lo stesso prompt dà allora la stessa immagine, come ricorda la riga sotto **Genera l'artwork**. **Ultimo** rimette il seed dell'immagine attuale. **Taglia il bordo bianco uniforme** toglie i margini bianchi uniformi da un ritaglio. **Rendili predefiniti per ogni take** salva nelle Impostazioni l'autore del prompt, il generatore di immagini e i modelli.

**Genera l'artwork** disegna una nuova immagine con tutto questo. Quando niente può disegnare, la riga sotto dice perché.

**Copertine precedenti**, in basso, tiene le immagini precedenti del take, la più recente per prima. Puntane una per vederla più grande, e cliccala per farla tornare copertina: quella che sostituisce si unisce alle altre, con il testo salvato ancora modificabile. La × ne toglie una, con qualche secondo per annullare. Se ne tengono fino a dodici; oltre, la più vecchia se ne va. Una nuova immagine, un caricamento, una copertina ripristinata e **Sfondo predefinito** tengono tutti qui la copertina che sostituiscono.

### Confrontare i take {#comparing-takes}

Spunta da due a sei take e premi **Confronta** (compare accanto a Seleziona tutto appena due sono spuntati, e aspetta i take ancora in generazione). I take si impilano in una finestra su una posizione condivisa:

- Premi da **1** a **6**, o clicca uno, per cambiare: riprende dallo stesso momento della canzone, in riproduzione o in pausa.
- La **barra spaziatrice** riproduce e mette in pausa, e le frecce si spostano di 5 secondi.
- La stella segna quello che preferisci.
- **Uniforma il volume** abbassa i take più forti al livello del più basso, perché un take più forte tende a sembrare migliore.
- **Nascondi i nomi** mescola i take e li chiama Take A, B, C per un ascolto alla cieca.
- Ogni take viene caricato per intero prima che **Riproduci** sia pronto, così il cambio è istantaneo, senza vuoti.

### Il lettore {#the-player}

La barra del lettore rimane visibile in fondo allo schermo in libreria, playlist, editor e Jam: aprire o chiudere l'editor o Jam non interrompe mai la riproduzione. Clicca o trascina sulla forma d'onda per spostarti. Precedente e successivo scorrono le schede nell'ordine mostrato (oppure i pass della cronologia quando Jam è aperto).

**Riproduci durante il render.** Un nuovo brano, o una passata Jam, inizia a suonare mentre il resto è ancora in lavorazione, così puoi fermare quello che non ti piace senza aspettare la fine. Se sta suonando altro, continua, e il nuovo brano aspetta con **Riproduci** sulla sua scheda. Puoi spostarti nella parte già pronta, e la durata è una stima (~) finché non è finito. Si disattiva nelle **Impostazioni**, in **Audio, take e stem**. Una voce registrata e l'armonia vocale si aggiungono alla fine, quindi le senti quando la canzone è finita.

**Vai a ciò che sta suonando.** Cliccare sul titolo in basso a sinistra ti porta sempre direttamente al take in riproduzione nel suo spazio (chiudendo l'editor o Jam se aperti), oppure riapre la pagina Jam in cui è stato creato il pass in riproduzione. Mentre l'audio è in riproduzione, il collegamento pulsa leggermente per indicare che è cliccabile.

**Ripetere una parte.** Premi **A–B** all'inizio di una parte, per esempio un ritornello, e di nuovo alla fine: la parte viene ombreggiata sulla forma d'onda e suona a ciclo. Premi **A–B** ancora una volta per lasciarla. Un altro take parte senza nessuna parte impostata.

**C, J e A.** Scelto un take, **C**, **J** e **A** compaiono in basso a sinistra accanto a **?**, **M** e **V**: **C** attiva o disattiva un click woodblock dal vivo rilevato sui battiti sopra la riproduzione (seguendo il tempo reale dei battiti dell'audio sulla CPU, con **Volume della traccia click** dal 20% al 200% in Impostazioni sotto Audio, take e stem), **J** apre il take in Jam e **A** nel suo studio artwork, come i tasti. **C** è acceso mentre il click è attivo, **J** si accende quando il take ha passate Jam, **A** quando ha un'immagine.

**Come suona il click.** Ogni click suona uguale. **Accenti della traccia click**, nello stesso gruppo delle Impostazioni, dà al primo battito di ogni battuta un click più acuto; le battute vengono trovate senza conoscere il tempo in chiave, quindi possono cadere nel punto sbagliato. **Click per battito** su due aggiunge un click a metà tra ogni coppia di battiti, per una canzone lenta o un ritmo rilevato a metà velocità. Entrambi valgono anche per una traccia click salvata.

**Dissolvenza finale.** Quando un take si interrompe di colpo, premi il pulsante di dissolvenza all’estrema destra del lettore: il take sfuma sugli ultimi secondi, per la durata impostata in Impostazioni → Audio, take e stem (**Durata della dissolvenza finale**). Si apre una piccola finestra per cambiare la durata, oppure togli la spunta a **Dissolvenza** per disattivarla. Ogni take tiene la sua. Nell’audio del take non si scrive nulla: senti la dissolvenza in riproduzione, e un file salvato come FLAC, WAV, MP3, video o per una DAW la contiene.

| Tasto | Cosa fa |
|---|---|
| Spazio | riproduci o pausa |
| Sinistra, Destra | indietro o avanti di cinque secondi |
| Maiusc+Sinistra, Maiusc+Destra | il take precedente o successivo; nella vista Playlist, la canzone precedente o successiva della playlist |
| Su, Giù | volume |

Funzionano anche i tasti multimediali del sistema. I tasti propri del take sono in [Scorciatoie da tastiera](#hot-keys).

### Il visualizzatore audio e il testo sincronizzato {#the-audio-visualizer-and-synced-lyrics}

Premi **Visualizzatore** nella barra di trasporto (o **V**) per aprire il palco del visualizzatore a schermo intero.

Il palco mostra visualizzazioni audio in tempo reale sincronizzate con la riproduzione:

- **Modalità del visualizzatore:** scegli tra dodici visualizzatori nella barra in alto:
  - *Yeufonic:* il logo stesso, che respira — la piastrella brilla con i bassi e si espande con il battito, ogni braccio del diapason è un misuratore con la sua metà dello spettro, e il punto verde si accende con il battito.
  - *Nastro d'onda:* due nastri armonici fluttuanti che reagiscono al suono.
  - *Aurora boreale:* tende ondeggianti di aurora eterea che reagiscono a medi e acuti.
  - *Nebulosa cosmica:* un campo stellare e una nebulosa di particelle interstellari che ruota e pulsa a ritmo.
  - *Caleidoscopio:* simmetrie geometriche radiali che pulsano con il tempo.
  - *Griglia al neon:* un piano wireframe synthwave retrofuturista in prospettiva che ondeggia con le linee di basso.
  - *Distorsione liquida:* una superficie fluida deformata da onde armoniche.
  - *Sciame di particelle:* ammassi di particelle gravitazionali che si disperdono sui colpi di percussione.
  - *Barre di spettro hi-fi:* un analizzatore di spettro multibanda con picchi fluttuanti che ricadono.
  - *Copertina:* l'immagine del take, grande, con il suo titolo sotto, su una copia sfocata di sé che si muove con la musica. Un take senza immagine mostra la scena Yeufonic finché non ne viene fatta una.
  - *Video:* il [video musicale](#music-videos) del take, quando ne ha uno. Una barra sotto mostra a che punto è; cliccala per saltare lì.
  - *Nessuno:* solo l'immagine del take, ferma, su uno sfondo scuro, o il simbolo di Yeufonic se non ne ha. Non si muove nulla: per un computer che fatica con le altre scene.
- **Dietro le scene:** le scene Copertina, Yeufonic, Mandala, Griglia, Liquido e Barre suonano sopra l'immagine del take, che si muove dolcemente con la musica, quando il take ne ha una. Sopra può muoversi anche qualcosa, nei colori dell'immagine: *Respiro* (solo l'immagine), *Raggi di luce* che ruotano dal centro, *Increspature* lanciate dal battito, *Colore alla deriva*, *Profondità* (altre copie dell'immagine che ruotano l'una contro l'altra) o un *Alone spettrale*. Ogni scena parte dal suo (colore alla deriva dietro Copertina, l'alone dietro Mandala, i raggi dietro Griglia, le increspature dietro Liquido, solo l'immagine dietro Yeufonic e Barre); premi **B** per scorrerli, e la scena ricorda la tua scelta.
- **La forma d'onda:** sotto le scene Yeufonic e Copertina, la forma d'onda del take mostra quanto della canzone ha suonato; cliccala per saltare lì.
- **Copertina e dinamica del vinile:** mostra la copertina del take in stile Hipgnosis in una busta 3D interattiva che si inclina e ruota con il puntatore. Un disco in vinile realistico gira a 33⅓ giri e scivola fuori dalla busta sui colpi di basso, con un bagliore olografico e anelli d'onda d'urto che reagiscono al ritmo. Cambia modalità con il pulsante **Copertina**: *Busta*, *Aura* (sfondo sfocato) o *Spento*.
- **Un'immagine nuova:** cliccare il pulsante immagine in alto a destra, in ogni scena, apre un menu con le stesse tre scelte della vista intera (**Fai una nuova immagine**, **Fai una nuova immagine con un nuovo prompt** e **Usa lo sfondo predefinito**). Mostra lo stato in tempo reale durante la generazione, pulsa finché la nuova immagine subentra, funziona a schermo intero e rimuove subito la copertina quando si ripristina lo sfondo predefinito.
- **Testo sullo schermo:** premi **Shift+L** o clicca **Testo** per mostrare o nascondere il pannello del testo indipendente e scorrevole. Trascinalo per la barra in alto per spostarlo; resta dove lo metti, e un doppio clic sulla barra lo rimette a posto.
- **Nastro del mini-lettore:** mentre il visualizzatore completo è chiuso, un mini-visualizzatore reattivo a doppia onda suona dentro la barra di trasporto in basso. Si attiva o disattiva in **Impostazioni → Aspetto**.
- **Rack di mastering nel visualizzatore:** premi **M** in qualsiasi momento nel visualizzatore per aprire o chiudere il rack di mastering sopra la scena; premere **Escape** chiude il rack prima di chiudere il visualizzatore.
- **Visualizzatore Karaoke e pannello testi sincronizzato:** scegli **Karaoke** nella barra superiore per un palco a 3 righe con dissolvenza morbida in entrata e uscita della riga attiva, barra di avanzamento e conto alla rovescia a 4 punti. Funziona sia sulle basi karaoke sia su brani e cover con voce. Fai clic su **Sincronizza con l’audio** nella barra in alto a destra (oppure nella barra **Testo** della pagina **Modifica**) per allineare forzatamente il testo direttamente alla forma d’onda vocale in oltre 1.130 lingue (chiedendo prima conferma per scaricare il modello MMS-FA da 1,2 GB se non è ancora installato); se un take ha testo e partitura ma non ancora i tempi sincronizzati, un pulsante **Abbina testo** direttamente sul palco li allinea in background. Quando è presente una voce guida (da un take karaoke promosso dagli stem, dall’ascolto di uno stem `instruments` o dalla voce sorgente di una cover karaoke), nella barra in alto a destra compare il pulsante **Voce guida** con un fader di bilanciamento in stile mixer al passaggio del mouse (33% predefinito, doppio clic per reimpostare) per dosare la voce originale come riferimento per cantare. Nelle altre scene, anche il pannello flottante **Testo** evidenzia e segue automaticamente il canto.

### Playlist e preferiti {#playlists-liked-songs}

Clicca **Playlist** nella barra in alto per passare alla vista Playlist.

- **Disposizione a due colonne:** la colonna di sinistra elenca le tue playlist insieme alle playlist di sistema fissate, **Mi piace** e, una volta configurati i video musicali, **Video**, con il numero totale di canzoni. La colonna principale mostra l'intestazione della playlist attiva (copertina ad alta risoluzione, titolo, descrizione, totale delle canzoni e durata) e la tabella delle tracce.
- **Sincronizzazione automatica dei preferiti:** qualsiasi take con la stella nella libreria, in qualsiasi spazio, compare automaticamente nella playlist dei preferiti. Togliere la stella lo toglie da essa.
- **Video:** ogni take con un [video musicale](#music-videos) è nella playlist **Video**, che riproduce i video stessi. Trascina il bordo dell'immagine per ingrandirla o ridurla, e premi **V** per continuare nel visualizzatore dallo stesso punto.
- **Aggiungere a una playlist:** premi **P** o clicca l'icona **Playlist** su qualsiasi scheda per aprire il selettore delle playlist, spuntare o togliere l'appartenenza alle playlist, o crearne una nuova. **Esc** chiude il selettore.
- **Ordinamento e ricerca interattivi:** clicca un'intestazione di colonna (**Titolo**, **Durata** o **Aggiunto**) per ordinare con indicatore di direzione e invertire l'ordine con un clic, e filtra le tracce con il riquadro di ricerca accanto a **Casuale**.
- **Andare allo spazio nella libreria:** clicca il titolo di una canzone nella tabella delle tracce per passare subito alla vista Libreria, aprire lo spazio dove vive quel take e evidenziarne la scheda.
- **Scorciatoie nelle playlist:** le scorciatoie proprie dei take vengono ignorate nella vista Playlist per evitare modifiche involontarie, tranne **M** (rack di mastering), che agisce sulla traccia in riproduzione o caricata, oltre ai normali controlli di trasporto (**Spazio**, frecce, **?** e **L**).
- **Riproduzione continua e casuale:** clicca **Riproduci** nell'intestazione della playlist per ascoltare dalla traccia 1, o **Casuale** per un ordine casuale. La riproduzione passa automaticamente alla traccia successiva della playlist quando finisce ogni canzone.

### Finestre desktop {#desktop-windows}

Ogni editor, studio e finestra di utilità (Editor, Editor della partitura, Jam, Studio artwork, Rifinisci, Registratore, Rack di mastering, Creatore di temi personalizzati, Log di sistema, Impostazioni, Spazio su disco e altro) si comporta come una finestra desktop mobile sopra la barra del lettore sempre visibile:

- **Sposta e ridimensiona:** trascina qualsiasi finestra dalla barra del titolo superiore evidenziata, oppure ridimensionala da uno qualsiasi degli otto bordi e angoli. Le aree di lavoro a più colonne si ridispongono automaticamente quando vengono strette.
- **Aggancia e massimizza:** trascina una finestra sul bordo sinistro o destro dello schermo per agganciarla a metà larghezza, trascinala sul bordo superiore (o fai doppio clic sulla barra del titolo) per massimizzarla sopra il lettore, e trascina via una finestra massimizzata o agganciata per ripristinarne le dimensioni precedenti.
- **Controlli finestra uniformi:** ogni finestra ha tre pulsanti circolari nell'angolo in alto a destra: **Riduci a icona** (`-` ambra), **Massimizza / Ripristina** (`□` verde) e **Chiudi** (`×` rosso). Quando una finestra viene spostata o ridimensionata, accanto ad essi compare una piccola icona **Reimposta** per ripristinare la posizione predefinita; posizioni e dimensioni vengono ricordate automaticamente nella memoria del browser.
- **Passaggio tra più finestre:** più finestre (come **Rifinisci** e il **Rack di mastering**, oppure **Editor** ed **Editor della partitura**) possono restare aperte insieme. Fare clic in qualsiasi punto di una finestra la porta in primo piano, e una barra di selezione delle finestre allineata a sinistra appare subito sopra il lettore quando sono aperte due o più finestre o quando una finestra è ridotta a icona (fai clic su una scheda in secondo piano o ridotta a icona per portarla avanti, o fai clic sulla scheda attiva per ridurla a icona). Premere **M**, **R**, **J**, **A** o **L** (o fare clic sul relativo pulsante nella barra del lettore) porta prima in primo piano una finestra già aperta in secondo piano e la chiude se premuto di nuovo mentre è davanti.

### Scorciatoie da tastiera {#hot-keys}

Nella pagina principale, i singoli tasti agiscono sul **take scelto**: quello del pannello di sinistra. Clicca la sua scheda per
sceglierlo. Ogni tasto fa ciò che fa il suo pulsante, quindi un tasto che eliminerebbe chiede prima, e un take
che non può fare ciò che un tasto chiede (Variazioni su un take senza partitura, per esempio) lascia una riga nella barra
di stato che dice perché.

| Tasto | Cosa fa |
|---|---|
| Spazio | riproduci o pausa |
| Sinistra, Destra | indietro o avanti di cinque secondi |
| Maiusc+Sinistra, Maiusc+Destra | il take precedente o successivo; nella vista Playlist, la canzone precedente o successiva della playlist |
| Su, Giù | volume |
| M | apri il rack di mastering del take (funziona nella libreria, nelle playlist, nell'editor, in Jam e nel visualizzatore); di nuovo per chiuderlo |
| E | apri il take nell'editor |
| J | apri il take in Jam |
| R | apri il take in Rifinisci (porta Rifinisci in primo piano se aperto dietro un'altra finestra, o lo chiude quando è davanti) |
| A | apri lo studio artwork del take; di nuovo per chiuderlo |
| I | i dettagli del take: tutto ciò con cui è stato fatto, a parole, con **Copia** |
| N | normalizza il take, o annulla se è normalizzato |
| V | apri o chiudi il visualizzatore |
| Shift+V | Variazioni |
| T | Prova ancora |
| S | metti o togli la stella al take |
| P | aggiungi il take a una playlist |
| D | elimina il take, dopo aver chiesto, come il suo cestino |
| L | i log; di nuovo per chiuderli |
| Shift+L | il testo nel visualizzatore |
| B | nel visualizzatore, ciò che si muove dietro una scena sopra l'immagine del take |
| F | schermo intero |
| ? | mostra o nascondi le scorciatoie; di nuovo per chiudere |
| Escape | chiudi la finestra in primo piano: il rack di mastering (anche sopra il visualizzatore o l'editor), il visualizzatore, i log, poi l'editor o qualsiasi altra finestra |

I tasti con lettere non fanno nulla mentre scrivi in un riquadro, mentre c'è una finestra aperta davanti, o con Ctrl,
Alt o il tasto Windows o Comando premuto, così le scorciatoie del browser (Ctrl+L, Ctrl+S e le altre)
continuano a funzionare. Il suggerimento di un pulsante nomina il suo tasto, come in **Variazioni (Shift+V)**. Premi **?** in qualsiasi momento per vedere l'elenco delle scorciatoie.

Sia l'editor sia Jam condividono il lettore inferiore persistente: **Spazio**, le frecce, **M** (Rack di mastering, che funziona anche nel visualizzatore), **F** (schermo intero), **V** (visualizzatore), **L** (log) e **?** (tasti rapidi) funzionano anche lì (perfino con il rack di mastering aperto), mentre gli altri tasti con lettere dei singoli take restano solo nella pagina principale e la scrittura nei campi non viene mai disturbata. In Jam, **Shift+Sinistra / Shift+Destra** scorre i pass nella cronologia. Con **Sync** attivo, **0** e **1-9** vanno al Seed e alle passate #1-#9, **Maiusc+0-9** alle passate #10-#19. Il piano roll ha i suoi tasti: vedi [Il piano roll](#the-piano-roll).

---

## Impostazioni {#settings}

Premi **Yeufonic** in alto a sinistra. Le impostazioni vengono salvate sul server, così ti seguono in qualsiasi
browser e sopravvivono a una ricostruzione: il formato audio di uscita per gli stem e per salvare un take, il
modello di separazione, dove vengono scritti gli stem, se si conservano i checkpoint di addestramento, e come si
verifica che gli strumentali non cantino.

### Archiviazione {#storage}

**Impostazioni → Spazio su disco** mostra dove va lo spazio su disco di Yeufonic e ti permette di recuperarne una parte. Addestrare un
corpus lascia molti file che non servono più: copie fatte per il motore mentre le canzoni venivano analizzate,
il set di addestramento (ogni canzone riscritta come FLAC senza perdita, più grande dell'originale), e i checkpoint
salvati lungo la strada. La finestra elenca ciascuno con la sua dimensione, **cos'è** e **cosa costa
toglierlo**, e toglie solo ciò che spunti, dopo un'ultima conferma. **Spunta quelle che non costano nulla** spunta
le copie che vengono semplicemente rifatte quando servono.

Le canzoni analizzate d'ora in poi conservano la voce separata come FLAC, lo stesso audio in circa metà dello spazio. La
finestra può **convertire le voci WAV che hai già**: ognuna viene convertita, verificata per decodificarsi esattamente nello stesso
audio, e solo allora il WAV viene tolto. Gira in background e si può fermare.

I checkpoint di addestramento meritano una seconda occhiata prima di andarsene: ognuno è una voce dell'elenco delle LoRA di stile che
puoi scegliere per take nuovi, quindi togliere i checkpoint di un corpus toglie quelle voci dall'elenco per sempre. La sua
LoRA finita resta e continua a funzionare. Il set di addestramento di un corpus è diverso: toglierlo lascia la LoRA e i suoi
checkpoint nell'elenco, e ne ha bisogno solo un nuovo addestramento di quel corpus.

**Video musicali** elenca ogni video di ogni take, dal più grande, con la dimensione del video e delle sue inquadrature. Spunta quelli che vuoi, o premi **Spunta quelli non in uso**, poi **Rimuovi i video**, oppure **Rimuovi le loro inquadrature** per tenere i video. Un video si riproduce anche senza le sue inquadrature, ma non si possono più cambiare una per una. Un video finito viene tolto solo se lo togli tu. L'elenco sopra propone le inquadrature di tutti i video finiti insieme, ciò che hanno lasciato quelli non finiti e le immagini disegnate per scene che nessun take usa più.

I tuoi take, le canzoni, le LoRA finite e i modelli non compaiono mai tra le cose da togliere. Le metà voce e base prima del mix conservate per i take con voce registrata (usate dal bus Voce del rack di mastering) possono essere recuperate qui senza influire sui tuoi take salvati o sulle esportazioni con armonia vocale. Tutto ciò che appartiene a un corpus che viene
addestrato, esportato o analizzato appare attenuato e non si può toccare finché non ha finito.

Sotto, **Riordina automaticamente** sceglie cosa Yeufonic toglie per te: le copie di lavoro di ogni canzone
quando la sua analisi finisce (attivo per impostazione predefinita), il set di addestramento quando una LoRA è stata addestrata (disattivo per impostazione predefinita; il corpus
ha poi bisogno di un altro **Esporta** prima di poter riaddestrare), e i checkpoint di addestramento (conservati per impostazione predefinita).

Le immagini e la cache di build di Docker stanno fuori da Yeufonic e non sono coperte qui; `docker system df` le mostra.

### Il modello YuE2 {#the-yue2-model}

YuE2 esiste in due taglie, e un'installazione ne ha una: **piena qualità**, che consigliamo, o **bassa
memoria**, una copia più piccola per schede grafiche con poca memoria video. **Informazioni**, nello stesso menu,
dice quale hai. Si sceglie quando installi Yeufonic, non qui:

- **Su Windows**, esegui di nuovo l'installer. La sua pagina dei componenti offre le due taglie e spunta quelle
  già scaricate. Cambiare scarica l'altro la prima volta e li tiene entrambi, quindi tornare indietro
  non scarica nulla.
- **Con Docker**, `sh scripts/fetch-models.sh` scarica la piena qualità e
  `sh scripts/fetch-models.sh --int8` quello a bassa memoria. Con entrambi i file in `models/checkpoints`,
  l'app usa la piena qualità a meno che `YUE2_CHECKPOINT=int8` non sia in `.env`.
- **Su Linux (nativo, senza Docker)**, esegui di nuovo `yeufonic setup` (oppure `yeufonic setup --int8` / `--bf16`, o `--cpp-model bf16` con yue2.cpp).

Prova quello a bassa memoria se i render sono molto lenti o il motore esaurisce la memoria GPU. Addestrare una LoRA funziona
con entrambe le taglie del modello. L'impostazione **Addestramento con il modello a bassa memoria (int8)** sceglie quale: disattivata, l'addestramento usa
il modello a piena qualità; attivata, usa il modello con cui l'app renderizza. Parte attivata quando è installato solo il modello a bassa
memoria. Il README su GitHub ha una sezione, *Choosing a model size*, con cosa aspettarsi da ciascuno.

Yeufonic può anche usare il motore **yue2.cpp** al posto di ComfyUI, per schede grafiche con meno memoria,
scelto all'installazione: nella pagina dei componenti dell'installer di Windows, o con Docker tramite
`sh scripts/fetch-models.sh --cpp`. **Informazioni** dice quale motore è in esecuzione, e la scheda di un take quale motore l'ha renderizzato. Fa canzoni, cover e
strumentali e trascrive registrazioni, con le tue LoRA di stile; Gemma può abbozzare testi e descrivere immagini
accanto a esso (con Docker, `--gemma`), e FLUX.2 klein disegnarle (`--pictures`). L'addestramento richiede il motore
ComfyUI: con yue2.cpp corpus e addestramento non sono offerti. La pagina
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) su GitHub ha
l'elenco completo, e come cambiare.

**Cerca una nuova versione** è l'unica cosa qui che usa internet di sua iniziativa: ogni
quattro ore l'app chiede a yeufonic.com se è uscita una versione successiva, e lo segnala con una pillola accanto alla
versione in alto a destra. Quella pillola ti dà l'installer, o, per una copia Docker, i due comandi
che la aggiornano. È una richiesta e nient'altro lascia il computer; **Non controllare** la
disattiva. **Cerca aggiornamenti** nel menu chiede subito, che questo sia attivo o no, e risponde nel
menu: quale versione hai, e se è l'ultima.

Quando ce n'è una più recente, il menu offre **Ottieni x.y.z**, che scarica l'installer su un'installazione Windows o mette i due comandi negli appunti per una copia Docker.

**Tema** stabilisce l'aspetto dell'app. Cambia subito, e ogni browser lo ricorda così la pagina si apre con esso.

| Tema | Aspetto |
|---|---|
| **Studio** | La scelta predefinita. Uno scuro caldo con ambra. |
| **Scuro** | L'aspetto scuro proprio dell'app. |
| **Chiaro** | Pannelli chiari; i pannelli del rack di mastering sono argento spazzolato, mentre manopole, finestre dei misuratori e display mantengono l'aspetto scuro dell'hardware. |
| **Come il computer** | Segue il chiaro o lo scuro del tuo sistema, e cambia con esso. |
| **Alto contrasto** | Bianco e nero, con contorni marcati. |

La finestra dei registri resta scura in ogni tema, come un terminale, e anche il rack di mastering segue il tema.

**Stile dell'interfaccia** stabilisce l'aspetto dell'editor e delle pagine Corpus e Voci, con qualsiasi tema:

- **Studio Ardesia** (la scelta predefinita) dà a ciascuna delle tre colonne dell'editor un colore proprio e mostra Corpus e Voci come schede con un campo di filtro: ogni corpus con una barra di quante sue canzoni sono incluse, ogni voce contrassegnata con la sua origine (registrata qui, da un corpus o importata) e se è già addestrata.
- **Classico** mantiene l'aspetto precedente dell'app.

**Colore dello sfondo**, sotto Tema, colora la pagina dietro i take con un colore a tua scelta: spunta **Tinta**, poi
sposta **Tonalità di colore** lungo la ruota dei colori e **Intensità** da un velo leggero a un colore pieno. La pagina cambia mentre
trascini, e la scelta viene salvata quando rilasci. Le schede dei take, i pannelli e le finestre mantengono i propri
colori, e il tema ad alto contrasto resta nero.

**Temi personalizzati**, sotto Tema, apre il **Creatore di temi personalizzati**: parti da qualsiasi tema integrato, regola
singolarmente i colori di superfici, accenti, testo, bordi e pulsante di riproduzione (comprese tinte, sfumature e gradienti
di superficie per ciascun colore) e visualizza l'anteprima dal vivo nelle viste **Principale**, **Editor** e **Jam**,
rispecchiando 1:1 le modalità Ardesia e Sfondo. I temi personalizzati salvati compaiono nel selettore Tema e possono essere
esportati in JSON o importati su un'altra installazione.

### LLM esterno {#external-llm}

Yeufonic può scrivere bozze di testi, trascrivere registrazioni, marcare le sezioni delle canzoni e analizzare gli stili dei corpus con un LLM esterno invece del modello Gemma locale.

Usare un LLM esterno ha due vantaggi chiari:
- **Risparmia memoria GPU:** evita di caricare il modello Gemma 4 nella VRAM della GPU (risparmiando circa 8 GB di memoria video), lasciando la tua scheda grafica completamente libera per la pianificazione e il render audio di YuE2.
- **Bozze e analisi più ricche:** i grandi modelli nel cloud spesso abbozzano testi più sfumati e producono tag di stile dettagliati per i tuoi corpus.

**Fornitore consigliato:** consigliamo di scegliere un fornitore di LLM esterno la cui API non preveda fatturazione, se ne hai uno a disposizione — **Google Gemini** è un buon esempio. L'API di Gemini (tramite Google AI Studio) offre un generoso livello gratuito senza fatturazione, supporta gli endpoint standard compatibili con OpenAI (`https://generativelanguage.googleapis.com/v1beta/openai/`) e accetta direttamente l'audio per trascrivere le registrazioni.

Se usi un'API a consumo o a pagamento per token (come i livelli a pagamento di OpenAI o Anthropic), analizzare un intero corpus con decine di canzoni o generare descrizioni per molti take può consumare in fretta crediti API o far scattare limiti di spesa. Se un'API esterna restituisce un errore di quota o di limite di frequenza (HTTP 429), Yeufonic mostra un avviso e ti permette di passare ai modelli locali per il resto della sessione, così gli altri lavori proseguono senza interruzioni. Un fornitore senza fatturazione evita costi imprevisti.

**Configurarlo:**
1. Apri **Yeufonic → Impostazioni → LLM esterno e testi**.
2. Imposta **LLM per scrivere testi e tag di stile** su **LLM esterno (API compatibile con OpenAI)**.
3. Inserisci l'**URL dell'API**, la **chiave API** e il **modello** del tuo fornitore (per esempio, il modello `gemini-2.5-flash` o `gemini-1.5-flash` con l'URL di base compatibile con OpenAI di Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Clicca **Prova la connessione all'LLM** per verificare le tue credenziali.
5. Se il modello scelto accetta l'audio in ingresso (come Gemini), puoi anche impostare **Testo da una registrazione** su **LLM esterno** perché ascolti le voci separate.

---

## Usare Yeufonic da un agente di IA (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

Yeufonic può fare da **server MCP**. Questo permette a un agente di IA sullo stesso computer, come Claude Code o Cursor, di usarlo per te:
chiedere una canzone, una cover o uno strumentale, aspettarlo, riprodurlo, provarlo in un altro modo, dargli un'immagine, metterlo in una playlist e
riordinare la libreria, tutto con parole tue (“fai uno strumentale EDM di un minuto nello spazio EDM e riproducilo”). L'agente fa ciò che fa la pagina, per le stesse vie, quindi un take che avvia è un
normale take della tua libreria.

### Configurarlo {#setting-it-up}

1. **Attivalo.** Apri Impostazioni e imposta **Server MCP** su **Acceso**. È disattivato per impostazione predefinita, perché una richiesta può avviare lavoro sulla GPU.
2. **Collega il tuo agente** all'indirizzo dell'app con `/mcp` in fondo: l'indirizzo in cui apri Yeufonic, per esempio
   `http://localhost:8090/mcp`. In Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Altri client prendono lo stesso indirizzo come server HTTP. Quelli che leggono un file di configurazione vogliono di solito qualcosa come
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. Non servono accesso né chiave.
3. **Chiedi.** Avvia il tuo agente da qualsiasi cartella e descrivi ciò che vuoi.

**Quale indirizzo?** È l'indirizzo in cui apri Yeufonic, con `/mcp` in fondo.
- **Docker:** `http://localhost:8090/mcp`.
- **L'installazione Windows:** la porta dell'app è in `settings.ini` (`app_port`, 8090 a meno che tu non l'abbia cambiata, per esempio per girare accanto a
  una copia Docker). Con `app_port = 8091` è `http://localhost:8091/mcp`.
- **Agente in WSL, app su Windows:** così non si collega. L'app Windows ascolta solo sull'indirizzo di loopback di Windows, che WSL non può
  raggiungere (Docker dentro WSL va bene, perché è anch'esso in WSL). Esegui l'agente da Windows (PowerShell o la versione Windows del
  tuo agente), o attiva la rete in mirroring di WSL (`networkingMode=mirrored` sotto `[wsl2]` in `.wslconfig`, poi `wsl --shutdown`),
  che rende `localhost` uguale da entrambe le parti.

Se il tuo agente dice che il server **richiede l'autenticazione**, quasi sempre è perché l'impostazione è ancora disattivata: attivala, poi
ricollega l'agente (in Claude Code, `/mcp`). Ricollegalo anche dopo aver riavviato Yeufonic, perché un riavvio interrompe la connessione.

### Cosa puoi chiedere {#what-you-can-ask-for}

| Chiedi | Cosa succede |
|---|---|
| “Elenca i miei ultimi take”, “mostra i take nello spazio EDM” | Elenca i take, i più recenti prima, con un id breve, quando è stato fatto ciascuno, la durata e lo stile |
| “Fai uno strumentale di un minuto in stile synthwave” | Pianifica e renderizza uno strumentale. Si possono nominare una durata, uno spazio e una [LoRA di stile](#style-loras) |
| “Fai una canzone in stile folk con questo testo” | Lo stesso per una canzone, dal testo che dai |
| “…con armonia avventurosa, interpretazione controllata, in fa diesis, a 100 BPM” | Qualsiasi impostazione di un take nuovo con i nomi usati dalla pagina: [Armonia](#harmony), [Varietà del piano](#plan-variety), l'[interpretazione](#interpretation), blocco di tonalità e tempo, e per una canzone **Segui esattamente questa struttura** e **Le voci seguono le indicazioni**. Se non si dice nulla, un take nuovo parte da dove parte quello della pagina: Varia e Ampia (Standard per le cover) |
| “Scrivi un testo su un treno notturno, in tono parlato” | Il **Scrivi testo** dell'app stessa, con le sue forme di canzone, righe per sezione e toni. L'agente può anche scrivere il testo da sé |
| “Fai una cover di *la registrazione* in stile jazz” | Fa una cover da una registrazione già nella tua libreria. Serve una partitura (trascrivila prima nell'app). Senza un testo tuo, usa le parole sentite nella registrazione |
| “Quali voci ho?”, “cantala con la mia voce Night Singer, un po’ più profonda” | Elenca le tue voci registrate e fa una canzone o una cover cantata con una di esse, o rigenera un take con una, con impostazioni proprie per quel take (formante, miscela, somiglianza e il resto), come le **impostazioni** della voce nell’editor |
| «Aggiungi una terza sopra nei ritornelli», «…e un raddoppio nell'ultimo» | **Armonia vocale**: su una take finita, una nuova take con le voci, e l'originale resta com'è; chiesta con una nuova canzone o cover, o al rendering, viene aggiunta quando la take viene renderizzata. Le sezioni si nominano come le nomina il testo («chorus 2»), o per tipo per tutte quelle di quel tipo |
| “Riproducilo” | Apre il take nel tuo browser, dove suona |
| “Metti la stella a quello”, “chiamalo Sunrise”, “spostalo nello spazio Folk” | Mette la stella, rinomina o sposta un take |
| “Renderizzalo di nuovo con un seed nuovo”, “ferma quello” | Renderizza di nuovo un take, o ne annulla uno in corso |
| “Dammene qualcun altro così” | Renderizza di nuovo il take con seed nuovi, come diversi take nuovi da ascoltare insieme |
| “Cantalo di nuovo”, “provalo in ogni interpretazione” | **Canta di nuovo** (una voce nuova per la stessa partitura) o **Variazioni** (la stessa partitura e lo stesso seed, suonati in ogni modo). Le variazioni vengono salvate dentro il take, come Prova ancora |
| “Fai una Jam: un suono synthwave, un po’ più veloce”, “fai di quella passata un brano completo” | **Jam**: una passata breve della take con un suono nuovo, melodia e accordi mantenuti, tenuta nello spazio di Jam ed elencata con le altre passate; con “un nuovo arrangiamento”, prima un nuovo piano; e una passata che piace resa brano completo con il suo seed, come take nello spazio. Le passate fatte così non compaiono nella cronologia dei Roll della finestra Jam |
| “Canta quella melodia con questo testo” | **Nuovo testo**: la stessa melodia, tonalità e tempo con un altro testo, come take nuovo |
| “Fanne uno strumentale” | La stessa partitura con la melodia su uno strumento e senza canto, come take nuovo |
| “Scrivigli un piano nuovo, più vivace” | Un piano nuovo per un take che non ha ancora audio (pianificato senza render, o il cui piano è fallito). Un take con audio non viene toccato: chiedi invece un take nuovo |
| “Tira fuori quello libero” | **Tira fuori**: un take salvato dentro un altro diventa un take a sé |
| “Dagli un'immagine” | Fa un'immagine nuova per il take, come il pulsante **Immagine** dell'editor, e dà un link che la apre. Un'immagine disegnata su questo computer aspetta che non si stia facendo alcuna canzone |
| “Metti i tre migliori in una playlist chiamata Road trip” | Crea playlist, mostra cosa contengono, e aggiunge o toglie take. Mettere un take in **Mi piace** gli mette la stella |
| “Trovami uno stile synthwave”, “salva quello stile come Night drive” | Cerca tra i tuoi stili salvati e quelli integrati, e salva uno stile con un nome per il menu degli stili |
| “Crea uno spazio chiamato Drafts” | Crea uno spazio nuovo in cui tenere take |
| “Trascrivi *la registrazione*” | Trascrive una registrazione in partitura, così se ne può fare una cover. Lascia stare una registrazione che ha già una partitura a meno che non venga chiesto |
| “Separa quello in voce e strumenti” | Separa un take finito nelle sue parti (quattro, sei, o solo voce e strumenti) e ti dà un link a ogni file e uno all'intero set in uno zip |
| “Salva la ricetta di quel take”, “…e il take insieme, come zip MP3” | Dà la ricetta del take (ciò che l’ha fatto, non il suo audio) da mostrare, modificare o tenere come file, con link per scaricarla da sola o con l’audio in un unico zip |
| “Importa *Night Ferry.yeufonic.json* in Drafts e fanne il render” | Un nuovo take da un file di take, con il piano, renderizzato quando lo chiedi. Dice quali LoRA nominati nel file non sono installati, e quando una cover è arrivata come canzone |
| “Importalo di nuovo in stile dream pop, stessa partitura e seed” | Modifica la ricetta prima di importarla, così cambia solo ciò che nomini |
| “Quale motore ha fatto quel take?”, “quale motore è in uso?” | Dice quale motore ha renderizzato un take, e quale usa ora Yeufonic (ComfyUI o yue2.cpp) |
| “Yeufonic è occupato?” | Dice se il motore è pronto, cosa sta girando e con quale avanzamento, cosa aspetta, e se si sta addestrando una LoRA |
| “Elimina quel take” | Mostra cosa se ne andrebbe e ti chiede prima; vedi sotto |

Fare un take richiede minuti. L'agente lo avvia e aspetta, riportando l'avanzamento, così intanto puoi chiedere la cosa successiva.

### Come può andare: un esempio {#how-it-can-work-an-example}

Una conversazione, da un'idea a una playlist. Tu parli; l'agente sceglie gli strumenti (la colonna centrale è lì solo per mostrare cosa
succede) e ti dice cosa è tornato.

| Tu dici | L'agente | Cosa ottieni |
|---|---|---|
| “Scrivi un testo sull'ultima notte di un guardiano del faro, stile folk, forma narrativa. Poi fanne una canzone in un nuovo spazio chiamato Coast.” | `write_lyrics`, `create_space`, `make_song`, poi `wait_for_take` finché non è finito | Il testo, intitolato *The Last Light*, che ti viene mostrato; uno spazio chiamato Coast; una canzone pianificata e renderizzata lì, con l'avanzamento strada facendo |
| “Riproducila.” | `get_take`, poi apre il suo `listen_url` | Suona nel tuo browser |
| “Bella melodia. Provala più libera e irrequieta, e dammene una senza canto.” | `make_variations` con libera e irrequieta, `instrumental_from_take` | Due take dentro la canzone, e uno strumentale accanto |
| “Fammi vedere cosa abbiamo.” | `list_takes` in Coast, e con `inside` per la canzone | Un elenco con un id breve per ciascuno, così puoi dire “3f9a” invece di un titolo |
| “Tira fuori 3f9a, mettigli la stella e dagli un'immagine.” | `take_out`, `star_take`, `make_picture` | Quello libero come take a sé, con la stella (quindi anche nei preferiti), con un link alla sua immagine |
| “Metti quello e lo strumentale in una playlist chiamata Coast demos.” | `create_playlist`, `add_to_playlist` | Una playlist con i due |
| “Salva lo stile come Coastal folk.” | `save_style` | **Coastal folk** nel menu degli stili dell'app, pronto per la prossima volta |
| “Ora un duetto: questo testo, con indicazioni [male voice] e [female voice], ogni sezione come è scritta.” | `make_song` con `follow_structure` (un piano nuovo, perché le sezioni cambiano) | Una canzone nuova che pianifica esattamente le tue sezioni, in ordine, con ogni riga indicata spostata dove canta quella voce |

Tutto ciò che ha fatto è nella libreria come se l'avessi fatto sulla pagina: apri qualsiasi take nell'editor, masterizzalo, o prosegui da lì.
Quando un passo non si può fare, l'agente riceve il motivo dall'app stessa (“this take is an instrumental already”, “nothing here can draw a
picture”) e lo riferisce, così senti la stessa risposta che darebbe la pagina.

### Tutto ciò che può fare {#everything-it-can-do}

Non ti servono questi nomi: chiedi con parole tue e l'agente sceglie. Sono qui perché tu veda cosa esiste, e possa
dire al tuo agente quale vuoi.

| Strumento | Cosa fa |
|---|---|
| `list_takes` | Elenca i take, i più recenti prima, facoltativamente solo quelli che corrispondono ad alcune parole, in uno spazio nominato, o con la stella. Mostra un id breve |
| `get_take` | Un take completo: come è stato fatto, il suo stato, eventuali errori e, quando ha audio, un link che lo riproduce. Può includere la partitura |
| `wait_for_take` | Aspetta (fino a circa un minuto alla volta) un take in lavorazione, e dice se è finito |
| `make_instrumental` | Pianifica e renderizza uno strumentale da uno stile, con una durata, uno spazio e una LoRA di stile se li nomini, e sezioni se le dai |
| `make_song` | Lo stesso per una canzone, da un testo |
| `make_cover` | Una cover da una registrazione della libreria, con la sua partitura e, a meno che tu non ne dia altre, le sue parole |
| `try_more` | Diversi take in più da uno esistente, con seed nuovi |
| `sing_again` | La stessa partitura cantata di nuovo con un seed nuovo: una voce nuova, come take nuovo |
| `make_variations` | La stessa partitura e lo stesso seed in ogni interpretazione nominata (o in tutte), salvati dentro il take |
| `jam_roll` | Una passata Jam breve di una take con un suono nuovo, melodia e accordi mantenuti (o prima con un nuovo piano), nello spazio di Jam; oppure, da una passata, il brano completo con il seed di quella passata come take nello spazio |
| `list_jam_passes` | Le passate di Jam, dalla più recente, con lo spazio da cui viene ogni Jam |
| `new_words` | La stessa partitura cantata con un altro testo, come take nuovo |
| `instrumental_from_take` | La stessa partitura come strumentale, come take nuovo |
| `replan_take` | Un piano nuovo per un take senza audio, facoltativamente con un'altra Armonia, Varietà del piano, tonalità o tempo |
| `take_out` | Trasforma un take salvato dentro un altro in un take a sé |
| `write_lyrics` | Un testo da una richiesta, con una forma e un tono di canzone, scritto come lo fa Scrivi il testo sulla pagina |
| `render_take` | Renderizza un take pianificato, o renderizza di nuovo uno finito (con un seed nuovo se richiesto) |
| `cancel_take` | Ferma un take in coda o in corso |
| `make_stems`, `get_stems` | Separa un take in parti, poi elenca le parti con un link a ciascuna e all'intero set in uno zip |
| `list_recordings`, `transcribe_recording` | Mostra le registrazioni della libreria e se ciascuna ha una partitura; trascrive quella che non ce l'ha |
| `list_style_loras` | Le LoRA di stile installate, con le loro parole chiave e le intensità salvate con esse |
| `list_voices` | Le tue voci registrate, se ognuna è pronta e le sue impostazioni predefinite. `make_song`, `make_cover` e `render_take` ne prendono una per nome, con impostazioni proprie per quel take; `get_take` dice quale voce ha cantato un take |
| `add_vocal_harmony` | Voci d'armonia sulle sezioni nominate di una take finita, come nuova take. `make_song`, `make_cover` e `render_take` accettano `vocal_harmony` per aggiungerle al rendering; `get_take` elenca le sezioni di una take e la sua armonia |
| `list_spaces`, `move_take`, `create_space` | Gli spazi e cosa contiene ciascuno; sposta un take in un altro; crea uno spazio nuovo |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | Le playlist e i take di una; ne crea una; mette o toglie take |
| `make_picture` | Un'immagine nuova per un take, con un link che la apre. Anche `get_take` dà il link all'immagine di un take |
| `list_styles`, `save_style` | I tuoi stili salvati e quelli integrati, cercati per parole; salva uno stile con un nome |
| `star_take`, `rename_take` | Mette o toglie la stella a un take; ne cambia il titolo |
| `delete_take` | Elimina un take per sempre, dopo avertelo mostrato e ricevuto il tuo via libera |
| `save_take_recipe` | La ricetta di un take, con link per scaricarla da sola o con l’audio in un unico zip, nel formato chiesto |
| `import_take` | Un nuovo take da una ricetta, in uno spazio se nominato, pronto per il render; dice quali LoRA non sono installati e quando una cover è arrivata come canzone |
| `status` | Se il motore è pronto, cosa gira e cosa aspetta, e se si sta addestrando una LoRA; nomina il motore in uso (ComfyUI o yue2.cpp) |

### Idee d'uso {#ideas-for-using-it}

- **Un lotto di idee, poi scegliere.** “Fai cinque strumentali EDM di un minuto in stili diversi, nello spazio EDM.” Li avvia uno dopo
  l'altro e ti avvisa man mano che ciascuno finisce. Ascolti, poi dici “metti la stella al secondo e al quarto ed elimina il resto”.
- **Iterare su un'idea.** “Fai uno strumentale in uno stile di synth sognante e riproducilo”, poi “ora lo stesso con più batteria”, e
  “dammene altri quattro come il secondo”. L'agente tiene traccia di quale take è quale, così puoi parlarne per posizione o
  per ciò che ne hai detto.
- **Cover senza cliccare in giro.** “Trascrivi *il demo*, poi fanne tre cover: folk, synthwave e jazz.” Trascrive
  prima la registrazione se non ha una partitura, poi fa le cover nello spazio che nomini.
- **Lavorare con una LoRA.** “Elenca le mie LoRA di stile, poi fai uno strumentale con quella jazz.” La parola chiave e le intensità salvate
  sono gestite per te, cosa facile da sbagliare a mano.
- **Testo dell'agente, o dell'app.** L'agente può scrivere il testo da sé: “Scrivi un testo su un treno notturno e fanne una canzone
  in stile folk.” Yeufonic vede solo il testo finito. Oppure chiedi quello dell'app: “usa l'autore di testi di Yeufonic, forma hip-hop,
  tono parlato”, che lo scrive come fa **Scrivi testo** sulla pagina e lo restituisce per una canzone.
- **Stessa melodia, altro testo.** “Cantalo di nuovo con questo testo per la seconda strofa”: `new_words` mantiene la melodia, la tonalità e il tempo,
  dove una canzone nuova dal testo scriverebbe una melodia nuova.
- **Confrontare impostazioni.** “Fai la stessa canzone due volte, una con armonia Familiare e una con Avventurosa, con lo stesso seed”, poi
  “ora dai alla migliore ogni interpretazione”. Le impostazioni si chiedono per nome, così puoi impostare un piccolo test in una frase.
- **Playlist dall'ascolto.** “Metti tutti i take con la stella di questa settimana in una playlist chiamata Week 43”, o “togli gli strumentali da
  Road trip”. I preferiti sono i take con la stella, quindi la stella e i preferiti sono sempre lo stesso elenco.
- **Stem per un intero lotto.** “Separa i miei cinque take più recenti in voce e strumenti e dammi i link.” Vanno in coda uno dietro
  l'altro, e dietro qualsiasi render che la GPU stia eseguendo.
- **Ordine nella libreria.** “Trova i take con lo stesso titolo, dimmi qual è il più recente, ed elimina quelli più vecchi”, o “sposta tutto
  ciò che ho fatto oggi in uno spazio chiamato Drafts”. Lavora per id e chiede prima di eliminare.
- **Controllare prima di un lavoro lungo.** “Yeufonic è occupato?” prima di mettere in coda un render lungo o un lotto, per non restare dietro un addestramento.
- **Parte di un compito più grande.** Poiché è uno strumento che l'agente può chiamare, può far parte di qualcosa di più grande: fare una traccia per un video e
  scrivere la nota che la accompagna, o costruire un lotto grande quanto una playlist e nominare i take da un elenco.

L'agente non può sentire un take, quindi non può giudicare come suona: tu ascolti, e lui fa il lavoro pesante. Non è nemmeno una
scorciatoia per aggirare il motore: la GPU fa comunque un lavoro alla volta, quindi un lotto grande è una coda lunga.
- **Condividere un take.** “Salva il mio take con la stella con la sua ricetta come zip FLAC” dà un file che un altro può ascoltare e rifare:
  chiede al suo agente di “importare questo file di take e farne il render”. Oppure “importalo di nuovo con il LoRA jazz, stessa partitura
  e seed”, per sentire lo stesso piano in un altro modo.

### Da sapere {#things-to-know}

- **I take possono avere lo stesso titolo,** quindi l'agente lavora con l'**id** di un take e ne mostra uno breve (la colonna `short_id`) quando elenca i take.
  Puoi nominare un take con l'inizio del suo id, quattro caratteri o più, purché un solo take inizi così. Se sono due, te lo dice
  e chiede di più.
- **Eliminare chiede due volte.** L'agente ti mostra prima cosa eliminerebbe, compreso ogni altro take con lo stesso titolo, ed elimina solo
  quando dici di sì. Un take con la stella richiede che tu lo dica esplicitamente. Un take eliminato, con il suo audio, non si può recuperare.
- **Spazi e LoRA di stile si nominano,** non si numerano: “nello spazio EDM”, “con la LoRA jazz”. Un nome che non corrisponde a nulla riceve l'elenco
  di ciò che c'è, e non viene creato nulla. La parola chiave di una LoRA viene aggiunta allo stile per te, perché una LoRA fa ben poco senza.
- **Un take nuovo parte da dove parte quello della pagina:** Armonia su Varia e interpretazione Ampia per canzoni e strumentali (Standard per le cover), a meno che tu non ne nomini altre. Su un motore
  senza il nodo dell'armonia parte da Familiare, perché lì l'Armonia non può salire oltre.
- **Immagini e testi aspettano il loro turno.** Un'immagine disegnata o descritta su questo computer aspetta che non si stia facendo alcuna canzone, e i testi
  scritti su questo computer si mettono in coda con il resto del lavoro GPU, così l'agente può dire “è ancora in lavorazione” e ricontrollare più tardi.
- **Uno strumentale viene sempre pianificato con una struttura con tempi,** calcolata dalla durata che chiedi (circa due minuti e mezzo
  se non dici nulla). Senza tempi, il pianificatore scrive piani troppo lunghi per essere usati. Nomina le tue sezioni e vengono usate così come sono.
- **Solo su questo computer.** Valgono gli stessi controlli di nome host e di origine della pagina, e non c'è accesso, quindi disattiva l'impostazione
  quando non la usi, e non esporre la porta a una rete di cui non ti fidi.

## Log di sistema {#system-logs}

L'app scrive un log consolidato in tempo reale di ogni azione importante — pianificazione della partitura, render, trascrizione audio, separazione degli stem e addestramento delle LoRA — con i prefissi `INFO`, `WARN` ed `ERROR`.

- **Console nel browser:** clicca il pulsante **Log** nella barra in alto (o premi **L**) per aprire una console flottante, che si può trascinare e ridimensionare. Resta aperta senza bloccare la pagina, così puoi mettere in coda take e seguire la generazione in tempo reale.
- **Finestra separata:** clicca **↗ Stacca** nell'intestazione della console (o vai direttamente a `/logs`) per aprire una finestra dedicata ai log.
- **Nel terminale:** i log ruotano automaticamente in `data/logs/yeufonic.log` sull'host, dove puoi seguirli in diretta:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## La pagina del motore {#the-engine-s-own-page}

Il motore è ComfyUI (a meno che questa installazione non usi yue2.cpp, la cui pagina è un semplice banco di prova), e la sua interfaccia è raggiungibile: <http://localhost:8189> con Docker, o
<http://localhost:8188> con l'installazione Windows (l'`engine_port` in `settings.ini`). Risponde solo
su questa macchina, senza accesso.

- **È lo stesso motore e la stessa GPU dell'app.** Un lavoro eseguito lì compare nella coda dell'app come proveniente
  dall'esterno, e i lavori dell'app lo aspettano.
- **La sua cronologia mostra ogni grafo che l'app ha inviato**: il piano, il render e le trascrizioni, con
  ogni impostazione così come l'ha ricevuta il motore. È un buon posto per vedere esattamente da cosa è stato fatto un
  take.

---

<a id="native-linux"></a>

## Linux nativo {#native-linux}

Su un PC Linux con una scheda grafica NVIDIA (`x86_64`, glibc 2.28 o successiva), Yeufonic si installa e funziona
senza Docker né `sudo`. Tutto sta in una cartella, `~/.local/share/yeufonic`, con il comando `yeufonic` in
`~/.local/bin`.

**Installare:** scarica `yeufonic-<version>-linux-x86_64.run` dall'[ultima versione](https://github.com/yeufonic/yeufonic/releases/latest) ed eseguilo.
Controlla il PC, poi chiede quale motore, quale dimensione del modello e quali componenti aggiuntivi vuoi:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Aggiornare:** scarica il `.run` più recente ed eseguilo allo stesso modo. Libreria, impostazioni, modelli e
  scelte restano, e si scarica solo ciò che è cambiato.
- **Cambiare motore, dimensione del modello o componenti aggiuntivi:** chiudi Yeufonic ed esegui `yeufonic setup`.
  Fa le stesse domande, con le tue scelte attuali come risposte.
- **Avviare e fermare:** `yeufonic` lo avvia (Ctrl+C lo ferma); poi apri <http://localhost:8090>.
- **Rimuovere:** `yeufonic uninstall`, che propone di tenere libreria e modelli.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) elenca tutte le opzioni: per esempio `yeufonic setup --engine yue2cpp`, `--cpp-model q6` o
`--low-vram` (per una scheda grafica più piccola) fanno una modifica senza le domande, e `yeufonic start -d` lo
avvia in background.

---

## Quando qualcosa non va {#when-something-is-wrong}

**L'intestazione dice che il motore manca.** L'app funziona senza e lo dice. I render aspettano.
Controlla che il container del motore sia in esecuzione.

**Una canzone non finisce.** Di solito troppa intensità del pianificatore. Abbassa il Pianificatore della LoRA a 0.5. Il
limite di durata la fermerà comunque.

**Una LoRA sembra non fare nulla.** Controlla che la parola chiave sia nello Stile, e che l'intensità che
hai alzato sia una che il file ha davvero — il selettore attenua l'altra.

**Un take dice *Render debole*.** È uscito molto più basso del normale dall'inizio alla fine. Alcuni take
così sono solo bassi; altri suonano sottili o distorti. Clicca l'avviso per normalizzarlo, il che
lo porta al volume abituale e accende di blu il suo pulsante dell’altoparlante. Se suona ancora male, prova un altro
seed, e tieni il Suono di quella LoRA a 0.5 o meno. Succede soprattutto con le cover attraverso una LoRA di stile
addestrata qui.

**Normalizza il volume.** Spuntalo nell'editor e ogni take fatto mentre è spuntato viene portato al
volume abituale quando finisce, e il suo pulsante dell’altoparlante si accende di blu. Un take fatto senza si può normalizzare
dopo con il pulsante dell'altoparlante in cima alla sua scheda. Il file così come è stato renderizzato viene conservato accanto, e
cliccare il pulsante acceso torna a esso. Quanto forte diventa si imposta in Impostazioni, in *Normalizza a*.
Senza spunta, un take mantiene il livello con cui è stato renderizzato.

**Uno strumentale ha cantato.** Vedi *Quando uno strumentale canta* più sopra. È un difetto del modello; un seed nuovo
di solito lo risolve.

**Un take non si renderizza di nuovo.** Forse la sua registrazione è stata eliminata. Le cover mantengono il loro audio e la
partitura, ma non si possono renderizzare di nuovo da una registrazione che non esiste più.

**Non suona nulla, ma la forma d'onda si muove.** Controlla il controllo del volume e che non sia selezionato uno stem —
il lettore segue l'ultima cosa cliccata.
