# Yeufonic — das Handbuch

Hier geht es um die **Bedienung** der App. Die Installation und alles, was du brauchst, bevor sie läuft, steht in der
[README](https://github.com/yeufonic/yeufonic#readme).

Die App schreibt Songs mit YuE2, einem Modell, das in zwei Schritten arbeitet: Zuerst schreibt es einen **Partiturplan** —
Melodie, Akkorde und Abschnitte, als Text — und dann **rendert** es diesen Plan zu Audio.
Fast alles hier folgt aus dieser Aufteilung. Ein Plan kostet Sekunden und kann gelesen, bearbeitet und
verworfen werden; ein Rendering kostet Minuten. Deshalb lässt dich die App zuerst den Plan ansehen.

---

## Dein erster Song {#your-first-song}

1. Drücke **+ Song** oben im linken Bereich. Das Editorfenster öffnet sich.
2. **Gib einen Stil ein.** Einen Satz, keine Tag-Liste: *„warm indie rock, expressive female lead, jangly
   guitars, 96 BPM“*. Das ist der größte einzelne Einfluss auf das Ergebnis.
3. **Füge einen Songtext hinzu**, oder drücke **Songtext schreiben** und lass Gemma ihn aus einer Beschreibung entwerfen.
4. Drücke **Partiturplan schreiben**. Das Fenster schließt sich und der Take erscheint im linken Bereich. Ist
   **Rendern, sobald der Plan fertig ist** neben der Schaltfläche angehakt, wie zu Beginn, geht der Plan
   direkt weiter zum Rendering.

Um den Plan zu lesen, bevor etwas gerendert wird, entferne zuerst den Haken bei **Rendern, sobald der Plan fertig ist**. Der
Take hält dann bei seinem Plan an: Öffne ihn, und auf seiner Seite **Partitur** würfelt **Einen neuen Plan schreiben** eine Melodie, die dir
nicht gefällt, für ein paar Sekunden neu, und **Diese Partitur rendern** rendert sie. Ein Take ohne Audio wird
gefüllt; einer, der schon Audio hat, wird als neuer Take daneben gerendert, sodass ein Rendering nie etwas
überschreibt, das du vielleicht behalten willst. **Einen neuen Plan schreiben** arbeitet genauso: Bei einem Take mit Audio kommt der neue Plan in einen neuen Take daneben (mit *new plan* im Titel), und der Take, den du gehört hast, behält Partitur und Audio.

Der Take erscheint rechts in der Bibliothek und spielt in der Leiste unten.

### Der Take-Bereich und der Editor {#the-take-panel-and-the-editor}

Der **linke Bereich** zeigt den zuletzt angeklickten Take, nur zum Lesen: seinen Stil, seine Klangeinstellungen, die
ersten Zeilen seines Textes und seine Partitur als Tonart, Tempo, Länge und die Akkorde jedes Abschnitts.
**+ Song**, **+ Cover** und **+ Instrumental** oben beginnen etwas Neues; die Schaltfläche für die
Art des Takes ist hervorgehoben. Der Pfeil neben dem Bereich klappt ihn weg, damit die Takes die Breite haben,
und holt ihn zurück. Einzelne Tasten wirken auf den Take, den der Bereich zeigt (M für das Mastering-Rack, E für
den Editor und mehr): siehe [Tastenkürzel](#hot-keys). Ein Klick auf die Überschrift eines Blocks (Stil, Klang, Text, Partitur) klappt ihn bis auf die Überschrift ein; das Panel behält das in diesem Browser bei.

Einen Take erstellen und ändern geschieht im **Editorfenster**. Seine Hauptschaltfläche im Bereich sagt, was
passt: *Bearbeiten*, oder *Plan prüfen und rendern*, wenn ein Plan wartet. **Video** daneben öffnet das [Musikvideo](#music-videos) des Takes, sobald das Videomodell installiert ist. Die Schaltflächen
**Partitur** und **Nochmal** einer Karte öffnen ihn auch, ebenso ein Doppelklick auf eine Karte. Er hat drei
Spalten (der Song, der Text und der Klang), alles im Blick, mit der Partitur auf einem eigenen Reiter.

Das Fenster mit **Schließen**, dem Kreuz oder Escape zu schließen, behält, was du getippt hast.

Die Schaltfläche nach **Schließen**, oben rechts, lässt das Fenster das ganze Browserfenster füllen, und
ein zweiter Klick bringt es auf die übliche Größe zurück. Das Fenster öffnet sich so, wie du es zuletzt verlassen hast. Füllt es das Fenster,
nimmt die Textspalte ihre ganze Höhe ein: Das Textfeld (sobald Wörter darin stehen) und die Struktur wachsen in
den Platz, und der Player bleibt am Fuß der Spalte.

Die obere Zeile des Fensters hat die kleinen Schaltflächen des Takes von seiner Karte, größer: Erneut singen, Variationen,
Mehr ausprobieren, Inhalt, Herausnehmen, Normalisieren und Verschieben, jede dort, wo die Karte sie zeigen würde. Normalisieren ist blau,
solange der Take normalisiert ist, und ein Klick bringt ihn dann auf den Pegel zurück, mit dem er gerendert wurde; Inhalt
leuchtet, solange der Take andere enthält, und schließt das Fenster, um sie unter dem Take zu zeigen.

### Eine aufgenommene Stimme {#a-recorded-voice}

Ein Take kann mit einer Stimme gesungen werden, die aus Aufnahmen von jemandem trainiert wurde, der singt: deine eigene oder die Sängerin oder der Sänger eines Korpus. Der Take wird wie üblich gerendert; dann wird sein Gesang getrennt, mit der Stimme neu gesungen und wieder über den Rest gemischt. Stimmen werden auf der Seite **Stimmen** im Menü erstellt und verwaltet. Dafür braucht es den optionalen Stimmdienst (in der README „Recorded voices“); ohne ihn sind die Stimmfelder ausgeblendet.

#### Eine Stimme erstellen {#making-a-voice}

**Neue Stimme** erstellt eine Stimme aus deinen eigenen Aufnahmen oder eine, die auf den Songs eines Korpus trainiert wird. Eine Stimme aus Aufnahmen beginnt leer, und ihre Seite sammelt sie:

- **Aufnehmen…** öffnet den Rekorder. Jeder Take, den du behältst, geht so an die Stimme, wie er gesungen wurde, nie per Autotune korrigiert.
- **Hochladen…** nimmt Audiodateien.
- **Aus der Bibliothek…** fügt Aufnahmen hinzu, die du schon hast, etwa einen Gesang, den du für ein Cover aufgenommen hast. Jede hat einen Player, um sie vorher anzuhören, und wird verknüpft, nicht kopiert.

Jede Aufnahme sagt, ob sie eine Stimme allein ist (**nur Gesang**, angehakt für das, was du hier aufgenommen hast) oder ein Song, der zuerst getrennt wird. Die Seite zählt den Gesang: etwa zehn Minuten über deinen Tonumfang sind reichlich, und schon eine kurze Aufnahme ergibt eine erkennbare Stimme. Dann drücke **Trainieren**.

Das Training wartet, bis die GPU frei ist, und zeigt seinen Fortschritt in der Job-Anzeige und im Protokoll. **Erneut trainieren** trainiert mit den Aufnahmen, wie sie jetzt sind, oder mit den Songs des Korpus. **Woraus sie gelernt hat** bewahrt den getrennten Gesang jedes Songs und die trainierten Ausschnitte zum Anhören auf. Einstellungen → *Stimmentraining* legt fest, aus wie viel Gesang eine Stimme lernt, mit wie vielen Durchläufen und mit welcher Trainer-Architektur (**RefineGAN 32k + Spin-v2** standardmäßig, in den Installationsprogrammen angehakt und mit Rückfrage vor dem Herunterladen, falls übersprungen, oder **HiFi-GAN 48k + ContentVec** unter der Applio-Engine).

#### Einstellungen einer Stimme {#settings-for-a-voice}

Das sind die Voreinstellungen der Stimme, auf ihrer Seite festgelegt. Ein Take kann eigene haben (unten).

| Einstellung | Was sie tut |
|---|---|
| **Oktave** | Verschiebt die Stimme um eine ganze Oktave nach oben oder unten, für jemanden, dessen Tonumfang weit von dem des Takes entfernt ist. |
| **Gesangspegel**, **Instrumentenpegel** | Die Balance des Remixes. |
| **Ähnlichkeit** | Wie nah die Stimme an den eigenen Klängen der singenden Person bleibt. Höher klingt ähnlicher und kann bearbeiteter klingen. Bei 100 % kann die Stimme die Wörter verlieren: Wörter, die sie die Person nie singen hörte, können verstümmelt herauskommen, und der Editor sagt es. |
| **Formant** | Die Größe der Stimme bei gleicher Tonhöhe: *Tiefer* klingt größer, *Heller* kleiner. |
| **Mischung** | Wie viel des Gesangs die Stimme singt; der Rest ist der gerenderte Gesang, aus dem sie entstand. |
| **Raum** | Ein kurzer Raum unter dem umgewandelten Gesang (*Trocken*, *Dezent* oder *Mehr*), damit er im Mix sitzt. |
| **Brillanz** | *Auto* hebt seinen oberen Bereich an den des gerenderten Gesangs an; *Aus* lässt ihn wie umgewandelt. |
| **Atem und Konsonanten** | Wie weit sie die eigenen Klänge des gerenderten Gesangs behalten: *Bewahrt* bleibt klar, trägt aber eine Spur davon, *Umgewandelt* kann reißen. |
| **Dynamik** | Wessen Lautstärke der Gesang von Phrase zu Phrase folgt: der des Takes, wie gerendert, oder den eigenen Schwellungen der Stimme. |
| **Ausklang-Gate** | Blendet leise Hallfahnen und schwaches Übersprechen am Ende gesungener Zeilen sanft aus, sowohl vor als auch nach der Umwandlung (*Aus*, *Sanft*, *Standard*, *Fest* oder *Straff*). Stelle es höher Richtung *Fest* oder *Straff*, wenn du am Phrasenende ein tiefes Stöhnen hörst; senke es Richtung *Sanft* oder *Aus*, wenn leise, gehauchte Endungen abgeschnitten wirken. |
| **Erkennung** | Wie sicher sich die Tonhöhenerkennung sein muss, bevor sie ein Frame als gesungene Note singt (*Empfindlich*, *Ausgewogen*, *Streng* oder *Sehr streng*). Strengere Einstellungen behandeln unsichere Atemgeräusche und abklingende Hallfahnen als stimmlos, sodass das Stimmmodell sie nicht mehr als tiefes Stöhnen singt. |
| **Tonhöhen-Untergrenze** | Tiefste gesungene Tonhöhe (*50 Hz* bis *140 Hz*, Standard *75 Hz*). Alles unterhalb dieser Frequenz wird als stimmlos behandelt statt gesungen; das Anheben näher an die tiefste echte Note der singenden Person verhindert tiefe Suboktav-Krächzer und Stöhnen am Phrasenende. |

#### Eine Stimme in einem Take verwenden {#using-a-voice-in-a-take}

Wähle im Editor die Stimme unter **Aufgenommene Stimme**. **Einstellungen** daneben öffnet alle dreizehn Einstellungen oben nur für diesen Take; der Take behält sie, und die Schaltfläche zeigt *eigene Einstellungen*, wenn sie von denen der Stimme abweichen. Dasselbe einklappbare Feld **Stimm-Einstellungen** steht in **Jam** unter **Gesang → Klang:** bereit, sobald eine aufgenommene Stimme gewählt ist (und **Ganzer Song** übernimmt alle dreizehn Einstellungen in den gespeicherten Take).

#### Eine Stimme anhören, bevor du sie verwendest {#hearing-a-voice-before-you-use-it}

**Anhören**, in diesen Einstellungen, spielt die Stimme, die eine kurze Schleife singt, *Ein Mann singt* oder *Eine Frau singt*, immer wieder, während du die Einstellungen änderst, sodass du jede Änderung hörst, während du sie machst. **Als neue Stimme speichern…** behält, was du hörst, als eigene Stimme mit demselben Modell.

**Eigene Schleifen.** Die beiden Schleifen kommen mit der App; du kannst eigene hinzufügen:

1. Finde oder nimm 15 bis 30 Sekunden einer einzelnen Stimme auf, die allein singt: trocken, ohne Begleitung, Hall oder Harmonien.
2. Speichere sie als FLAC, WAV, MP3, M4A, OGG oder Opus, unter dem Namen, der angezeigt werden soll.
3. Lege sie in den Ordner *voice-loops* der Bibliothek: `data/voice-loops` mit Docker; unter Windows im Ordner `data` der Installation, sofern `data_dir` in `settings.ini` keinen anderen Bibliotheksordner nennt.
4. Öffne **Einstellungen** erneut: Sie erscheint mit ihrem Dateinamen.

#### Stimmen teilen und importieren {#sharing-and-importing-voices}

- **Stimme herunterladen** speichert eine trainierte Stimme als ZIP, um sie weiterzugeben.
- **Stimme importieren…** fügt eine hinzu: diese ZIP oder ein RVC-Modell von anderswo (sein `.zip`- oder `.rar`-Archiv oder seine `.pth` und `.index` zusammen ausgewählt). Eine ohne Index importierte Stimme bekommt ihn später mit **Index hinzufügen…**: Ähnlichkeit greift darauf zurück.
- **Fertige Stimmen**, von anderen trainierte RVC-Modelle, gibt es auf Seiten wie [voice-models.com](https://voice-models.com/): **Stimme importieren…** nimmt das `.zip`- oder `.rar`-Archiv so, wie es heruntergeladen wurde.
- Das Rezept eines Takes nennt seine Stimme und die Einstellungen des Takes dafür, und beim Import wird die Stimme dieses Namens auf dieser Installation verwendet, falls es sie gibt.

#### Eine saubere Stimme bekommen {#getting-a-clean-voice}

Das Ergebnis ist ein umgewandelter Gesang über einer getrennten Begleitung, daher ist es weniger nahtlos als ein Gesang, den das Modell selbst gesungen hat.

- Eine Stimme lernt den Hall und die Produktion der Aufnahme mit der singenden Person zusammen, daher ergibt sauberer, trockener Gesang mit klarem Leadgesang eine sauberere Stimme als ein Korpus gemischter Lieder.
- Ein einzelnes Lied oder eine kurze Aufnahme ergibt eine erkennbare Stimme, die aber Wörter verwischen kann, die sie nie gesungen gehört hat.
- Eine Stimme, die auf viel mehr Gesang und mit viel mehr Durchläufen trainiert wurde, wie es fertige Stimmen oft sind, behält die Wörter auch bei hoher Ähnlichkeit.
- Wenn du am Ende gesungener Zeilen ein tiefes, stöhnendes Artefakt hörst (weil die Tonhöhenerkennung auf schwache Hallfahnen oder Übersprechen einrastet, während eine Phrase ausklingt), setze **Ausklang-Gate** auf *Fest* oder *Straff* und **Erkennung** auf *Streng* oder *Sehr streng* (und belasse die **Tonhöhen-Untergrenze** bei *75 Hz* oder hebe sie nahe an die tiefste echte Note der singenden Person an).

### Erweiterte Einstellungen {#advanced-settings}

Die Schaltfläche **Erweitert** in der Kopfzeile des Editors öffnet Einstellungen nur für diesen Take. Die meisten Songs
brauchen sie nie. Sie werden mit dem Take gespeichert, sodass *Bearbeiten* sie so vorfindet, wie du sie verlassen hast.
Die Schaltfläche leuchtet, wenn eine Einstellung von ihrem Standard abweicht, und **Auf Standard zurücksetzen** setzt
alle zurück.

Jede Zahl wird so verwendet, wie du sie eingibst. Eine außerhalb des üblichen Bereichs einer Einstellung (der Bereich, den ihre Zeile nennt) färbt ihr Feld gelb und wird trotzdem verwendet, für alle, die experimentieren wollen; eine, die die Engine nicht nehmen kann, etwa ein top_p über 1, wird beim Verlassen des Feldes auf den nächsten Wert gesetzt, den sie nimmt, und das Feld sagt es.

**Werte abseits der Standardwerte können einen Take scheitern lassen.** Diese Einstellungen ändern, worum das Modell gebeten wird, und manche Kombinationen (etwa eine hohe Planer-Temperatur mit einer lebhafteren Planvielfalt) lassen den Plan unlesbar ausfallen oder das Rendern scheitern. Scheitert ein Take nach einer Änderung hier, drücke **Auf Standard zurücksetzen** oder bring die Werte näher an ihre Standardwerte und versuche es erneut; das Protokoll nennt die Werte, mit denen ein gescheiterter Plan oder Render lief.

Manche wirken auf den Plan, manche auf das Rendering und die fertige Datei:

- **Diffusionsschritte** (16–64, Standard 32): wie viele Schritte der Audio-Decoder macht. Mehr Schritte rendern
  länger.
- **Dem Stil folgen/CFG** (0–100, Standard 1.0): wie eng die Musik dem Stil und dem Text folgt, die Führung
  der Stufe, die die Partitur in Klang verwandelt (CFG). Über 1.0 neigt sie sich stärker zu ihnen hin; darunter weg davon. Der
  Unterschied ist bei kleinen Werten subtil, und ein Rendering dauert etwas länger. Jeder Wert, den die Engine annimmt, kann
  eingegeben werden: Sehr hohe Führung klingt eher harsch als näher. Es wird gezeigt, wenn die Engine es hat: yue2.cpp oder die ComfyUI-Engine
  in ihrer neueren Version (baue eine ältere Docker-Engine neu, um es zu bekommen).
- **Vermeiden:** Wörter, von denen weggesteuert werden soll, etwa „drums“ oder „rap vocals“. Sie werden dem Stil
  als „avoid: …“ hinzugefügt. Es ist ein Hinweis an den Planner, keine Garantie: Der Renderer hat keinen Negativ-Prompt.
- **Tonart festlegen:** Der Plan wird in diese Tonart verschoben, sobald der Planner ihn geschrieben hat. Der Planner ignoriert
  eine im Stil genannte Tonart, deshalb geschieht dies an der Partitur selbst: Jede Note und jeder Akkord verschiebt sich um
  dasselbe Intervall und die Vorzeichnung wird neu geschrieben. Ein Moll-Plan bleibt Moll, und nur der Grundton
  wandert. Ein Plan, den die App nicht sicher lesen kann, etwa einer in einer modalen Tonart oder mit einem Tonartwechsel
  mittendrin, bleibt in der Tonart des Planners, und das Log sagt es.
  Der Planer lässt sich nicht nach einem Tongeschlecht fragen, daher nennt die Sperre nur den Grundton; für einen Song in Moll mach ein paar und behalte einen in Moll (**Mehr versuchen** macht mehrere auf einmal).
- **Tempo festlegen** (BPM): Der Plan wird auf dieses Tempo gesetzt, das jedes Tempo im Stil oder in der
  eigenen Partitur des Planners ersetzt, und das Rendering folgt ihm.
- **Taktart** (Auto, 4/4, 2/4, 3/4 oder 6/8): Die Partitur wird in dieser Taktart geschrieben, und das Rendern folgt ihr: 3/4 für einen Walzer, 6/8 für einen wiegenden Rhythmus. Auto überlässt sie dem Planer, der meist im Vierertakt schreibt. Nicht für ein Cover, das die Taktart seiner Aufnahme behält.
- **Token-Grenze der Partitur** (Standard 8192): das Meiste, was der Planner schreiben darf. Eine niedrigere Grenze verhindert, dass der Plan eines kurzen
  Songs weiterläuft.
- **Grenze für gehaltene Akkorde** (Takte, Standard 8): die meisten Takte, die der Planner auf einem Akkordgrundton bleibt, bevor
  er wechseln muss.
- **Bonus für tonartfremde Harmonik** (0–10, Standard 0): wie stark der Planner zu geborgten
  Akkorden und Grundtönen außerhalb der Grundtonart gedrängt wird. Diese beiden wirken auf die Entscheidungen des Planners, also zeigen sie sich als
  Unterschied in den Akkorden des Plans statt als klarer hörbarer Unterschied. Vergleiche das Fenster
  Partitur.
- **Stimmen folgen den Hinweisen** (ein Haken unter dem Textfeld, gezeigt, sobald der Text eine Stimmanweisung wie
  `[male voice]` hat; für einen neuen Take an): Die Melodie jeder angewiesenen Zeile wird um Oktaven dorthin verschoben, wo die Stimme, die ihre
  Anweisung nennt, gesungen wird. Siehe [Der Text](#the-words).
- **Dieser Struktur genau folgen** (ein Haken unter dem Textfeld, nicht in Erweitert; Songs; standardmäßig aus): Der Plan schreibt genau die Abschnitte, die der Text nennt, in
  dieser Reihenfolge, und keine anderen. Ausgeschaltet formt der Planner den Song selbst und fügt oft ein Intro, ein Outro oder ein
  Zwischenspiel hinzu oder lässt einen Abschnitt weg. Ein Plan kann trotzdem enden, bevor die Liste es tut.
- **Teile beginnen unterschiedlich** (Harmonie folgen, Immer, Nie): ob ein Abschnitt mit denselben
  Akkorden beginnen darf wie der davor. *Harmonie folgen* schaltet es ab Farbenreich ein und darunter aus; *Immer* und
  *Nie* entscheiden für diesen Take auf jeder Stufe, sodass zwei Pläne mit und ohne verglichen werden können.
- **Ziellautheit:** der Pegel, auf den ein Take normalisiert wird. Er gilt nur, wenn Normalisieren an ist.
- **Ausblenden am Ende** (Sekunden, Standard 3): die Länge der Ausblendung, wenn ein Take an der Längengrenze
  abgeschnitten wird.
- **Sampling** (zugeklappt am Fuß des Fensters): die eigenen Sampling-Werte des Planers und der Musikstufe, temperature, top_p, top_k und repetition_penalty, für alle, die sie als Zahl wollen. Ein leeres Feld folgt der Planvielfalt (Planer) oder der Interpretation (Musikstufe) und zeigt deren Wert grau; ein eingetragener Wert ersetzt genau diesen, und die Karte zeigt dann *(eigene)* neben Plan oder Interpretation. Die Werte werden mit dem Take und seiner Rezeptdatei gespeichert. Werte weit weg von den Voreinstellungen können den Planer eine Partitur schreiben lassen, die sich nicht rendern lässt.

### Was ins Stilfeld gehört {#what-to-put-in-the-style-box}

YuE2 liest dies als Beschreibung einer Aufnahme, also beschreibe eine Aufnahme. Sprache, Genre, Stimme,
Instrumente, Stimmung, Tempo und Produktion, ungefähr in dieser Reihenfolge, alles in einem Satz. Reine Tag-Listen
funktionieren schlechter, und Abschnittsmarken wie `[Verse]` gehören in den Text, nicht hierher.

Die Chips **Gesang** darunter schreiben für dich in den Stil: weiblich, männlich oder Duett, und einen Charakter
wie hauchig oder rau. Sie sind eine Abkürzung zum Tippen, und du kannst das Ergebnis von Hand bearbeiten.

**Klänge** unter dem Feld bietet Instrumente, Spielweisen, Genres, Produktion und Rhythmus. Ein Klick fügt etwas zum Stil hinzu, ein weiterer nimmt es wieder heraus, und die vier Balken daran sagen, wie stark du es willst, von Dezent bis Führend. Die Instrumente stehen in Gruppen wie Synths, Streicher und Blech: Klicke auf eine Gruppe, um sie zu öffnen. Was du ins Feld tippst, erscheint dort ebenfalls. Wie du den Stil einer Aufnahme bekommst, steht unter [Den Stil extrahieren](#extracting-the-style).

### Den Songtext entwerfen {#drafting-the-lyrics}

**Die Struktur.** Über dem Songtextfeld hat ein Song, solange es keine Wörter enthält, eine **Struktur** zum Aufbauen, wie ein Instrumental: eine Liste von Teilen, die du umordnen, entfernen und ergänzen kannst (Intro, Strophe, Pre-Chorus, Refrain, Bridge, Zwischenspiel, Outro).

- **Beginnen mit…** füllt sie mit einer gängigen Form, und der Tooltip jeder Form sagt, wozu sie passt.
- Ein **Zwischenspiel** ist ein instrumentaler Abschnitt: Der Schreiber setzt seinen Tag in eine eigene Zeile, und der Planer spielt ihn mit der Instrumentenstimme.
- **Teile ins Songtextfeld setzen** fügt die Tags als leere Teile ein, um darunter von Hand zu schreiben.
- Sobald das Feld Wörter hat, ist der Songtext das, was gesungen wird, und die Struktur tritt zurück.

**Songtext schreiben**, neben dem Songtextfeld, fragt, worum es im Song geht, und schreibt Wörter für die Teile, die du aufgebaut hast.

- **Zeilen in einer Strophe oder einem Refrain** legt fest, wie lang jeder ist: Mehr Zeilen in einem Teil ergeben einen längeren Song, weil der Planer etwa so viel Musik schreibt, wie es Wörter gibt.
- Der Stil darüber bestimmt die Stimmung.
- Gemma schreibt den Entwurf auf derselben Engine, und er landet mit einem Titel im Feld, falls du keinen angegeben hattest; ein [externes LLM](#external-llm) kann ihn stattdessen schreiben, eingerichtet in den Einstellungen.
- Das Fenster schließt sich, sobald der Entwurf beginnt, und der Fortschritt erscheint neben dem Songtextfeld.

Die Schaltflächen des Songtext-Editors fügen jeden dieser Teile ebenfalls ein, dazu Stimmhinweise (+ Mann, + Frau, + Beide).

**Wie die Zeilen klingen** legt Rhythmus und Reim fest, die der Schreiber anstrebt, von *Natürlich* (der Standard) bis *Kurz und knackig* oder *Lang und fließend*: [Die Wörter](#the-words) listet jede Wahl auf.

Es ist ein erster Entwurf. Die Zeilen haben Metrum und Reim, aber ein Modell greift zu vertrauten Bildern, und nichts prüft, ob eine Zeile schon jemand anderem gehört. Lies ihn und mach ihn zu deinem, bevor du planst.

---

## Einen Song aus einem Prompt schreiben: alle Optionen {#writing-a-song-from-a-prompt-every-option}

**+ Song** hat inzwischen viele Wahlmöglichkeiten. Keine davon ist nötig: Ein Stil und etwas Text genügen, wie in
[Dein erster Song](#your-first-song). Dieses Kapitel geht alle in der Reihenfolge durch, in der der Editor sie zeigt,
seine drei Spalten (der Song, der Text und der Klang), und dann, was nach dem Plan zu tun ist. Es endet mit einer
Tabelle für die häufigen Wünsche, etwa einen längeren Song oder einen Refrain, der anders klingt als die Strophe.

Die Spalten lassen sich breiter oder schmaler machen: Zieh den Balken zwischen zwei Spalten (er erscheint, wenn die Maus über der Lücke ist), und ein Doppelklick darauf stellt die üblichen Breiten wieder her. Die Breiten bleiben in diesem Browser gespeichert. In einem schmalen Fenster stehen die Spalten stattdessen untereinander.

### Der Song {#the-song}

- **Titel.** Optional. Leer gelassen wird die erste Zeile des Textes verwendet.
- **Stil.** Die Liste **Einen Stil wählen…** enthält 200 Ausgangspunkte, von Afrobeats bis Zydeco, alphabetisch.
  Wählst du einen, füllt er das Stilfeld mit einer vollständigen Beschreibung, die du dann bearbeiten kannst. Die Chips darunter sind zehn schnelle
  Starts für einen Song: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B und dance pop. Siehe [Was ins Stilfeld gehört](#what-to-put-in-the-style-box).
- **Stil schreiben.** Tippe eine kurze Idee ins Stilfeld und drücke **Stil schreiben** neben **Einen Stil wählen…**, um
  sie zu einem reichen, detaillierten YuE2-Stil-Prompt auszubauen, der Subgenre und Ära, konkrete Instrumente und
  Spieltechniken, Rhythmus- und Bass-Groove, Tempo, Klangfarbe der Harmonie, Produktionscharakter, Stimmung und
  Gesangsvortrag (oder Lead-Instrumente im Modus Instrumental) umfasst. Dabei kommt das in den Einstellungen gewählte
  LLM zum Einsatz: Dein externes LLM läuft sofort los, ohne hinter einem Rendering zu warten, während lokales Gemma auf
  der GPU in der Warteschlange steht und danach wieder entladen wird. Das Triggerwort einer aktiven Stil-LoRA bleibt am
  Anfang erhalten.
- **Einen eigenen Stil speichern.** **Speichern** neben der Liste behält, was im Stilfeld steht, unter einem Namen, den du ihm
  gibst. Der erste Eintrag der Liste, **Gespeicherte Stile**, öffnet die gespeicherten; der Papierkorb daneben löscht einen, und die
  Suche der Liste findet sie zusammen mit den 200. Unter einem schon benutzten Namen zu speichern ersetzt diesen Stil. Das Triggerwort
  einer Stil-LoRA wird beim Speichern weggelassen und für die jeweils gewählte LoRA wieder eingesetzt, wenn du den Stil benutzt.
- **Ein Tempo im Stil ist nur ein Hinweis.** Der Planner wählt oft sein eigenes. Um das Tempo festzulegen, nutze **Tempo festlegen** in
  Erweitert.
- **Gesang.** Die Chips schreiben eine Stimme (weiblich, männlich, Duett und einen Charakter) für dich in den Stil.
- **Stil-LoRA.** Unter der Klangspalte. Siehe [Stil-LoRAs](#style-loras).

### Der Text {#the-words}

**Die Struktur.** Über dem Textfeld steht, solange es keine Wörter enthält, eine Liste von Abschnitten: die Reihenfolge, in der
der Song verlaufen wird. Jede Zeile kann in einen anderen Abschnitt geändert, nach oben oder unten verschoben (oder gezogen) oder entfernt werden, und die
Chips unter der Liste fügen einen Abschnitt hinzu. Die Abschnitte sind Intro, Strophe, Pre-Chorus, Refrain, Bridge, Zwischenspiel und Outro.
Ein **Zwischenspiel** ist eine instrumentale Passage: Es hat keine Wörter, und der Planner spielt es mit der Instrumentenstimme.
(`solo` ist kein Abschnitt, den der Planner kennt; Zwischenspiel ist der Weg, eines zu verlangen.)

**Beginnen mit…** füllt die Liste mit einer gängigen Form. Fahre über eine Option, um zu sehen, wozu sie passt:

| Form | Abschnitte | Passt zu |
|---|---|---|
| Strophe, Refrain, Bridge | Strophe, Refrain, Strophe, Refrain, Bridge, Refrain | der klassische Song: Pop, Rock, Country |
| Kurz | Strophe, Refrain, Strophe, Refrain | Folk, Punk, früher Rock 'n' Roll |
| Intro und Outro | Intro, Strophe, Refrain, Strophe, Refrain, Outro | Balladen, Soft Rock, Singer-Songwriter |
| Geschichte | Strophe, Strophe, Refrain, Strophe, Refrain, Outro | Erzähllieder, Folk, Country |
| Pop mit Pre-Chorus | Strophe, Pre-Chorus, Refrain, Strophe, Pre-Chorus, Refrain, Bridge, Refrain | moderner Pop, Dance-Pop, Pop-Rock |
| Hook zuerst | Refrain, Strophe, Refrain, Strophe, Refrain, Bridge, Refrain | Pop der Streaming-Ära, Indie-Pop |
| Kurz und einfach | Strophe, Refrain, Strophe, Refrain, Refrain | Punk, Garage Rock, Rockabilly |
| Hip-Hop | Intro, Strophe, Refrain, Strophe, Refrain, Strophe, Outro | Rap, Hip-Hop, Trap, R&B |
| Doppelte Bridge | Strophe, Refrain, Strophe, Refrain, Bridge, Bridge, Refrain, Refrain | Power-Balladen, Progressive und Symphonic Rock |
| Zwischenspiel | Strophe, Refrain, Zwischenspiel, Strophe, Refrain, Bridge, Refrain | Rock, Pop-Rock, Indie |
| Alle Teile | Intro, Strophe, Pre-Chorus, Refrain, Zwischenspiel, Strophe, Pre-Chorus, Refrain, Outro | Pop, Dance-Pop |

**Wie viele Abschnitte.** Der Planner schreibt meist 8 bis 10 Abschnitte, egal was der Text verlangt, also wird eine Liste, die länger
als 10 ist, verdichtet, und die Wörter der weggelassenen Abschnitte werden nicht gesungen. Der Baukasten sagt es, wenn die Liste
so lang ist. Ein Song wird durch mehr Abschnitte nicht länger; jeder wird nur kürzer. Siehe
[Den Song länger machen](#making-the-song-longer).

**Teile ins Songtextfeld setzen** setzt die Abschnitte als leere Tags ein, bereit, darunter von Hand zu schreiben. Sobald das Feld
Wörter hat, wird der Text gesungen, und der Baukasten tritt zurück.

**Songtext schreiben.** Beschreibe, worum es im Song geht, und ein Modell schreibt Wörter für die Abschnitte, die du gebaut hast. Es fragt nach
drei Dingen:

- **Zeilen in einer Strophe oder einem Refrain** (4, 6 oder 8; 6 ist der Standard). Mehr Zeilen in einem Abschnitt ergeben einen längeren Song,
  weil der Planner ungefähr so viel Musik schreibt, wie es Wörter gibt. Ein Intro, eine Bridge oder ein Outro bleibt bei 2 bis 4 Zeilen,
  und ein Zwischenspiel hat keine.
- **Wie die Zeilen klingen.** Die Liste zeigt die Silben, die jede Zeile anstrebt. Der alte Schreiber erzeugte fast jedes Mal dieselben
  achtsilbigen gereimten Zeilen, das hier ändert das:

| Wahl | Strebt an | Was du bekommst |
|---|---|---|
| Natürlich (der Standard) | 3-13 Silben | Eine Mischung aus kurzen und langen Zeilen, einige Reime, kein gleichmäßiger Takt |
| Regelmäßiger Reim | 6-10 Silben | Gleichmäßige Zeilen, die sich paarweise reimen: die traditionelle Form und das, was der Schreiber früher tat |
| Gesprochener Rhythmus | 5-14 Silben | Gesprächig und rhythmisch, wie Sprache oder Rap, mit Binnenreimen |
| Lockerer Reim | 4-13 Silben | Einige Reime, einige unreine Reime, einige keine, und Zeilen unterschiedlicher Länge |
| Kurz und prägnant | 3-6 Silben | Kurze Zeilen und wiederholte Phrasen |
| Lang und fließend | 10-14 Silben | Lange Zeilen, die wie ein Gedanke weiterlaufen |

  Die letzte Wahl wird gemerkt. Das sind Ziele, keine Garantien: Ein Sprachmodell folgt ihnen eng bei den
  Extremen (kurz und prägnant, lang und fließend) und lockerer bei den feinen.
- **Die Aufgabe** selbst, in deinen eigenen Worten, und der Stil darüber, der die Stimmung bestimmt. Die Aufgabe wird mit dem Take gespeichert,
  sodass das Öffnen eines Takes und Drücken von **Songtext schreiben** zeigt, worum es gehen sollte, bereit zum Ändern und erneuten Schreiben.

Der Entwurf landet im Textfeld, und das Fenster schließt sich, sobald er beginnt. Es ist ein erster Entwurf: Lies ihn und mach ihn zu
deinem.

**Dieser Struktur genau folgen** (der Haken unter dem Textfeld, standardmäßig aus). Der Planner behandelt die Abschnitts-
Tags im Text als Orientierung, und sich selbst überlassen schreibt er seine eigene Form: Er fügt oft ein Intro und ein Outro hinzu,
tauscht eine Bridge gegen ein Zwischenspiel und eine Strophe oder verdichtet eine lange Liste. Ist dies an, schreibt der Plan genau die
Abschnitte, die der Text nennt, in dieser Reihenfolge, und keine anderen. Er kann kein Intro oder Outro hinzufügen, das du nicht
aufgeführt hast. Der Planner entscheidet weiterhin, was die Musik ist und wann jeder Abschnitt beginnt. Es gilt nur für Songs.

**Wer singt welche Zeile: Stimmanweisungen.** Eine Zeile für sich in eckigen Klammern, die eine Stimme nennt, sagt, wer die
Zeilen darunter singt, bis zur nächsten Anweisung oder zum nächsten Abschnitt:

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

Schreibe einen Hinweis als `[male voice]`, `[female voice]` oder `[both voices]`, jeweils in einer eigenen Zeile in eckigen Klammern.

- Der erweiterte Songtext-Editor hat die Schaltflächen **+ Mann**, **+ Frau** und **+ Beide** in seiner Kopfzeile, um sie am Cursor einzufügen.
- Das sind die Formen, mit denen die Funktion erprobt wurde, dazu `vocal` für `voice` (`[female vocal]`) und `[male and female voices]` für beide.
- Du kannst nach einem Komma eigene Wörter anfügen, wie in `[female voice, soft and close]`; sie ändern nicht, wer singt.
- Ein Teil ohne Hinweis bleibt dem Planer überlassen.
- Andere Schreibweisen werden ebenfalls gelesen, damit anderswo geschriebene Songtexte nicht ignoriert werden: `[man]`, `[woman]`, `[duet]`, ein Hinweis im Tag eines Teils wie `[Verse 2 - female vocal]` und ein Hinweis in runden Klammern, `(female voice)`. Eckige Klammern sind die sicherere Gewohnheit: Wörter in runden Klammern sind meist Backgroundgesang und werden vielleicht gesungen.

**Ein Hinweis allein entscheidet nicht über die Stimme.** Wer singt, hängt vor allem davon ab, wie hoch die Melodie geschrieben ist: Dieselbe Zeile eine Oktave höher wird von einer Frau gesungen, und der Planer schreibt eine Strophe gern in zwei Oktaven und wechselt etwa alle vier Zeilen, egal, wer angegeben wurde.

- **Stimmen folgen den Hinweisen** (ein Haken unter dem Songtextfeld, sichtbar, sobald der Songtext einen Hinweis hat; bei einem neuen Take an) bewahrt die Hinweise: Beim Schreiben des Plans wird jeder angegebene Abschnitt der Melodie um ganze Oktaven dorthin verschoben, wo diese Stimme singt, tief für einen Mann und hoch für eine Frau. Sonst ändert sich nichts am Plan.
- Das geschieht vor jedem Rendern erneut, folgt also einer Änderung an den Wörtern oder an der Partitur.
- Auf der Seite Partitur macht **Stimmen nach Hinweisen** dasselbe einmal für die Partitur im Feld, für einen Take ohne den Haken; speichere die Partitur und rendere sie.

Drei Dinge, die man wissen sollte:

- **Wer eine Zeile singt, ist immer noch teils Zufall.** Mit der Melodie an der richtigen Stelle gehen die meisten Zeilen an die angewiesene
  Stimme, aber ein Rendering kann trotzdem eine an die andere Stimme geben. Rendere erneut mit einem anderen Seed, oder nutze
  **Mehr versuchen**.
- **Beide** setzt die Zeile dorthin, wo eine Frau singt, und überlässt die zweite Stimme dem Rendering, das oft eine
  im Refrain einbringt. Es bittet um ein Duett, statt eines zu machen: Wie viel von der zweiten Stimme du hörst, ändert sich von
  Rendering zu Rendering. Es gibt noch keinen Weg, zwei Sänger auf einer Zeile zu schreiben, ohne dass der Text leidet.
- Ein Take, der gemacht wurde, bevor es diesen Haken gab, behält seine Partitur, wie sie war; setze den Haken oder nutze **Stimmen nach Hinweisen**, um ihn anzupassen.

**Von Hand schreiben.** Die Schaltfläche Aufklappen öffnet einen Editor in voller Größe mit Schaltflächen für Intro, Strophe, Pre-Chorus,
Refrain, Bridge, Zwischenspiel, Outro und Instrumental. Ein Abschnitt ist eine Zeile wie `[Verse]`, gefolgt von seinen Zeilen; ein
Tag ohne Zeilen darunter, wie `[Interlude]`, ist eine instrumentale Passage.

### Der Klang {#the-sound}

- **Harmonie** (der Schieberegler): wie abenteuerlich die Akkorde sind. Ein neuer Song beginnt bei **Abwechslungsreich**, mit der Interpretation
  auf **Weit** (und **Standard** für Cover): In unseren eigenen Tests lieferte dieses Paar die musikalisch interessantesten Umsetzungen, daher ist es ein guter Ausgangspunkt. Verstelle
  beides nach Geschmack. Bestehende Takes behalten, womit sie gemacht wurden. Sich selbst überlassen schreibt der Planner gern eine Vier-Akkord-
  Schleife und nutzt sie für jeden Abschnitt, und jede Stufe schiebt ihn ein Stück weiter davon weg. Die Stufen bauen aufeinander
  auf:

  | Stufe | Was sie mit den Akkorden macht | Greif dazu, wenn |
  |---|---|---|
  | Vertraut | Nichts: die eigenen Akkorde von YuE2, oft eine Schleife für den ganzen Song | Dir die erste Idee des Planners gefällt oder du die schlichteste Begleitung willst |
  | Abwechslungsreich | Hält davon ab, genau die gerade benutzten Akkorde zu wiederholen, färbt sie also um (ein F, dann ein Fmaj7), bleibt aber in der Tonart | Die Schleife sich zu gleichförmig anfühlt und der Song konventionell bleiben soll |
  | Farbig | Dasselbe, stärker: Strophe und Refrain gehen getrennte Wege, mit reicheren Akkorden. Ein Abschnitt darf außerdem nicht mit denselben Akkorden beginnen wie der davor, also beginnt ein Refrain nicht mehr so wie seine Strophe | Der Refrain sich wie ein Aufschwung anfühlen soll, nicht wie eine Wiederholung. Ein guter erster Schritt nach oben |
  | Abenteuerlich | Hält von kürzlich benutzten *Grundtönen* ab, nicht nur Schreibweisen, sodass die Harmonie wandern muss, und sie borgt Akkorde von außerhalb der Tonart | Du Bewegung und Überraschung willst und auf einen Akkord achtest, der seltsam klingt |
  | Außerhalb | Abenteuerlich, mit einem Zug zu Akkorden außerhalb der Tonart | Experimente. Rechne damit, manche Pläne zu verwerfen |

  Ab Farbenreich fallen die Akkordwahlen von Abschnitt zu Abschnitt deutlicher verschieden aus: mehr verschiedene Akkorde in einem
  Song, mehr Vier-Takt-Muster, die keine Wiederholungen sind, und weniger Refrain, der den Anfang der Strophe kopiert. Der Plan ist
  immer noch ein normaler Song, also lohnt es sich, eine oder zwei Stufen höher zu probieren, bevor man zu einer wilderen Planvielfalt greift.
  Unter **Erweitert** kann **Teile beginnen unterschiedlich** auf *Immer* oder *Nie* gesetzt werden, um einen Plan mit und ohne
  die Refrain-Regel zu probieren; der Standard, *Harmonie folgen*, ist ab Farbenreich an. Ein Stil wie Trap oder Ambient ist oft
  von Natur aus schleifenbasiert, also erwarte dort eine kleinere Änderung als bei Pop oder Rock. Siehe [Harmonie](#harmony) für die Messungen.
- **Planvielfalt.** Wie frei der Planner alles andere schreibt. Siehe [Planvielfalt](#plan-variety).
- **Interpretation.** Wie die Noten beim Rendern gespielt werden. Siehe [Interpretation](#interpretation).
- **Längenbegrenzung.** Das späteste Ende des Songs. Siehe [Länge](#length).
- **Modus.** *Voll* behält die Akkorde des Plans; *Melodie* lässt die Begleitung frei. *Keine Partitur*, für Songs, schreibt
  überhaupt keinen Plan: siehe [Ein Song ohne Partitur](#a-song-with-no-score).
- **Seed** und **diesen Seed behalten**. Siehe [Seed, und einen Take reproduzieren](#seed-and-reproducing-a-take).
- **Produktionsschliff** und **Lautstärke normalisieren.** Siehe [Produktionsschliff](#production-polish).
- **Rendern, sobald der Plan fertig ist**, neben der Schaltfläche am Fuß des Fensters, führt Plan und Rendering
  ohne Halt dazwischen aus. Es ist zu Beginn angehakt, und der Editor merkt sich deine Wahl. Entferne den Haken, um den
  Plan zuerst zu lesen.
- **Erweitert** (die Schaltfläche in der Kopfzeile): Diffusionsschritte, Dem Stil folgen/CFG, Vermeiden, Tonart fixieren, Tempo fixieren, die längste Partitur,
  Akkord-Haltegrenze, Bonus für Harmonie außerhalb, Abschnitte beginnen unterschiedlich, Ziellautheit und die Ausblendung am Ende. Siehe
  [Erweiterte Einstellungen](#advanced-settings).
- **Mastering** (die Schaltfläche links davon, oder drücke **M**, wenn der Take Klang hat) öffnet das Mastering-Rack über dem Editor für den Take darin. Die Schaltfläche ist grün, solange das Rack verändert, wie der Take klingt. Wechsle in der Leiste unter der Kopfzeile zwischen den Bussen **Master** und **Gesang**, um den gesamten Mix zu formen oder den isolierten Gesang separat mit Live-Reglern für **Gesangspegel** (-12 bis +12 dB), **Hinterlegung** (-12 bis +6 dB) und einem reinen Live-**Solo**-Schalter zu bearbeiten (Takes mit aufgenommener Stimme, einschließlich Takes mit Gesangsharmonie, behalten ihre Gesangs- und Begleithälften vor dem Mix automatisch; andere gesungene Takes nutzen getrennte Stems oder bieten **Stems erstellen** an). Die Module des Racks, der Reihe nach:

  1. **DS-201 Rauschunterdrückung & Gate** (unten)
  2. Ein EQ im Stil des 1073
  3. Ein parametrischer Equalizer
  4. Ein Kompressor
  5. **501 Chorus Echo** (unten)
  6. Ein Stereo-Imager (Master-Bus)
  7. **480L Mastering-Reverb** (unten)
  8. **3D-Raum** (Master-Bus, unten)
  9. Ein Limiter

  Jedes Modul klappt mit dem Pfeil links auf seine Leiste zusammen, und der Take merkt sich, welche eingeklappt sind. Drehregler und Fader werden durch vertikales Klicken und Ziehen eingestellt (**Umschalt** für Feinsteuerung, Doppelklick zum Zurücksetzen), damit Zwei-Finger-Scrollen auf dem Trackpad immer sauber durch das Rack scrollt.

  **DSP-Engine (`WEBAUDIO | WASM`).** Der Schalter in der Kopfzeile des Racks steht standardmäßig auf **WASM**, das den kompletten Mastering-Kanalzug (DS-201 Rauschunterdrückung & Gate, 2x-überabgetasteter 64-Bit-1073- und 7-Band-EQ, latenzfreier 76-LN-FET-Kompressor, 501 Chorus Echo, Vintage Stereo-Imager, algorithmischer 480L-Hall sowie 4x-überabgetasteter 670-True-Peak-Brickwall-Limiter mit LUFS- und True-Peak-Messung nach ITU-R BS.1770-4) in einem einzigen Rust-WebAssembly-AudioWorklet-Durchgang ausführt. Du kannst jederzeit zum Vergleichen zurück auf **WEBAUDIO** schalten; über unverschlüsseltes Remote-HTTP (wo Browser AudioWorklet deaktivieren) fällt das Rack automatisch auf Web Audio zurück.

- **DS-201 Rauschunterdrückung & Gate**, an erster Stelle der Kette sowohl auf dem Master- als auch auf dem Gesangs-Bus (in WASM und Web Audio), kombiniert zwei unabhängige Stufen zur Rauschkontrolle mit 6 Werks-Presets:
  - **DE-NOISER:** ein musikschonender adaptiver Breitband-Entrauscher gegen dauerhaftes Rauschen, Brummen und Raumluft, mit den Fokusmodi **BROAD** (volles Spektrum), **HISS** (hochfrequentes Band-, Mikrofon- und Luftrauschen) und **HUM+HISS** (50/60-Hz-Netzbrummen, Rumpeln und Höhenrauschen bei gleichzeitigem Schutz des Gesangskerns), **SUPPRESS**-Tiefe (`0-100%`), **FLOOR**-Empfindlichkeitsobergrenze (`-75` bis `-20 dB`) und einer Live-LED-Anzeige für die dB-Reduktion.
  - **KEY FILTER:** formt das Sidechain-Triggersignal mit **LO CUT** (`20 Hz` bis `2 kHz`, um Kick-/Bass-Übersprechen auszublenden) und **HI CUT** (`500 Hz` bis `20 kHz`, um Hi-Hat-/Becken-Übersprechen auszublenden), plus reinem Live-**KEY LISTEN**, um das gefilterte Triggersignal beim Einstellen der Filter allein abzuhören (wird nie in Exporte eingerechnet).
  - **DYNAMICS:** schaltet zwischen einem weichen Soft-Knee-Abwärts-**EXPANDER** und einem Doppel-Schwellenwert-Hysterese-**GATE** um, mit **THRESH**, **RATIO / HYST**, **RANGE** (`-80` bis `0 dB` Absenkungsuntergrenze), **ATTACK**, **HOLD**, **RELEASE**, Ampel-Leuchten für **CLOSED / HOLD / OPEN** und einer Live-Absenkungsanzeige.

  **Der parametrische Equalizer.** Jedes seiner sieben Bänder ist ein Punkt im Diagramm:

  - Ziehe einen Punkt seitwärts für seine Frequenz und nach oben oder unten für seine Verstärkung.
  - Drehe das Mausrad darüber für seine Breite; ein Doppelklick setzt ihn zurück.
  - Die Leiste unter dem Diagramm legt die Art des gewählten Bands fest (Tiefensperre, Tiefenregal, Glocke, Kerbe, Höhenregal, Höhensperre) und schaltet es ein oder aus.
  - **Flach** setzt jedes Band auf 0 dB zurück, und die Schaltfläche in der Ecke des Diagramms ändert, wie viele Dezibel es zeigt.

  **Tasten.** Bei offenem Rack spielt die Leertaste den Take ab und pausiert ihn, **M** schließt das Rack, und die Pfeiltasten bewegen sich darin und stellen die Lautstärke ein, wie auf der Hauptseite. Escape schließt das Rack und ein zweites Mal den Editor.

- **501 Chorus Echo**, zwischen Kompressor und Imager/Reverb sowohl auf dem Master- als auch auf dem Gesangs-Bus, bildet ein klassisches Bandecho-, Stereo-BBD-Chorus- und 3-Federhall-Gerät nach:
  - **CHORUS**-Drucktaste + **INTENSITY**-Regler: weicher zweiphasiger Stereo-Chorus.
  - **ECHO**- und **S on S**-Drucktasten: 4-Kopf-Banddelay (**MODE** 1 bis 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) plus dem extra langen Sound-on-Sound-Kopf (`0,55 s` bis `1,8 s`), mit Bandsättigung, Hochtondämpfung im Feedback, sanftem Gleichlaufschwanken (Wow & Flutter), **REPEAT / SINGLE** (Feedback oder einmaliges Slapback), **DIRECT ON/OFF** (Kill-Dry) und optionalem **SYNC**, gekoppelt an das erkannte Tempo des Takes (`1/16` bis `1/2`).
  - **REVERB** (**VOLUME** von `OFF` bis `100%`): 3-Federhall-Tank sowie Wet-Only-**TONE** (**BASS** und **TREBLE**, ±10 dB), Eingangs-LED-Pegelanzeige und 8 Werks-Presets.

- **480L Mastering-Reverb**, zwischen Imager und 3D-Raum, ergänzt einen Vintage-Studioraum speziell fürs Mastering: 6 Basis-Algorithmen (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* und *Room*), 32 klassische 480L-v3.0-Bank- und Mastering-Presets mit <strong>&lt;</strong> / <strong>&gt;</strong>-Schalttasten, umschaltbare 12/24-dB/Okt.-Pre-Reverb-HPF und -LPF, Mid/Side-Eingangs- und -Ausgangsmatrizen, ein vom trockenen Signal gesteuerter **Dynamischer Wet-Ducker** mit 8-LED-Pegelabsenkungsanzeige, Stereobreite (0–150 %) und ein 24-dB/Okt.-**Mono-Maker**, linearphasiger Dry/Wet-Mix mit **Mastering-Skala** (feiner 0–10-%-Regelweg), **Delta (Nur Wet)** sowie ein Umschalter zwischen der klassischen 6-Fader-**LARC**-Ansicht und der All-in-One-**Mastering-Ansicht**.

- **3D-Raum**, ein Modul des Racks zwischen Hall und Limiter, platziert den Take für Kopfhörer um dich herum, auf eine von zwei Arten:

  | Aus | Was du einstellst |
  |---|---|
  | **Mix** | Zwei virtuelle Lautsprecher vorn (**Breite**) und zwei hinten (**Hinten**), wobei **Surround** festlegt, wie viel von Breite und Atmosphäre des Mixes von denen hinten kommt; ziehe die Lautsprecher auch auf dem Kreis. **Höhe** hebt sie alle an und **Raum** fügt einen kurzen Raum hinzu. |
  | **Stems** | Jeder Stem des Takes wird einzeln platziert: Wähle einen unter dem Kreis, ziehe dann um den Kreis, um ihn zu platzieren, und das Mausrad verbreitert ihn. **Stems erstellen** öffnet das Fenster Stems, wenn der Take keine hat. |

  **Vorn**, **Weit** und **Rundum** stellen alles auf einmal ein. Was du hörst, ist für Kopfhörer und nie Teil der eigenen Datei des Takes. Um es zu behalten:

  - **Herunterladen**, unter Kopfhörer, speichert es als WAV.
  - **FLAC** und **AC-3**, unter 5.1-Lautsprecher, speichern den Take für Surround-Lautsprecher (aus Stems geht jeder an die Lautsprecher beiderseits seiner Position).
  - Das Speichern-Fenster des Takes bietet dieselben Downloads, solange sein Raum aktiv ist.

### Den Song länger machen {#making-the-song-longer}

Die Länge eines Songs bestimmt sein Plan, und das Rendering folgt der Länge des Plans. Diese Dinge verändern sie:

| Um zu bekommen… | Tu dies |
|---|---|
| Einen längeren Song | Gib jedem Abschnitt mehr Zeilen (**Zeilen in einer Strophe oder einem Refrain**: 6 oder 8) |
| Einen langsameren, längeren Song | Setze **Tempo festlegen** in Erweitert. Derselbe Plan bei niedrigerem BPM läuft länger |
| Einen längeren Song durch mehr Abschnitte | Das funktioniert nicht: Ein Plan hat etwa 8 bis 10 Abschnitte, also werden mehr nur kürzer oder verdichtet |
| Mehr, als der Plan erlaubt | Schreibe einen neuen Plan; die Längen schwanken zwischen Durchläufen mit demselben Text stark |
| Einen Song, der am Ende seines Textes aufhört | Erhöhe die Längengrenze nur, wenn er abgeschnitten wird; die Grenze ist ein Limit, kein Ziel |

### Nach dem Plan {#after-the-plan}

- **Diese Partitur rendern** macht einen neuen Take, sobald der offene Take schon Audio hat, sodass ein Rendering nie einen überschreibt,
  den du vielleicht vergleichen willst. Ein Take ohne Audio wird gefüllt.
- **Diese Melodie behalten** (nachdem du den Text eines Takes geändert hast): singt die Partitur des Takes mit dem neuen Text, als neuen Take. Die
  Melodie kann keine Abschnitte oder Noten dazugewinnen, also wenn dein Text mehr Abschnitte hat als die Melodie, oder viel mehr oder viel weniger
  Silben als sie Noten hat (lange Zeilen auf einer Melodie für kurze oder kurze Zeilen auf einer für lange), entfernt sich der
  Haken selbst und ein neuer Plan wird geschrieben, mit einer Zeile, die sagt warum. Siehe [Dieselbe Melodie, neuer Text](#same-tune-new-words).
- **Die Bibliothek filtern.** Die Schalter **Song**, **Cover** und **Instrumental** neben den Filtern zeigen nur diese
  Arten im offenen Bereich; wähle mehrere oder keinen für alle Arten.

---

## Den Plan lesen und reparieren {#reading-and-fixing-the-plan}

Der Plan ist in **ABC-Notation** geschrieben: Musik als reiner Text, Buchstaben statt Punkten auf Notenlinien.
Chris Walshaw hat sie Anfang der 1990er erfunden, um Folk-Melodien per E-Mail zu verschicken, und sie hat sich gehalten.

Du musst sie nicht lesen können. Die App zeigt denselben Plan als **Akkordtabelle** und als echte **Noten**
unter dem Editor, und **Piano Roll** öffnet alles in voller Größe. Aber der Text ist das, was YuE2
geschrieben hat und woraus es rendert, also lohnt es sich, sich darin zurechtzufinden.

### Einen Plan lesen {#reading-a-plan}

Ein Plan beginnt mit einem Kopf, ein Buchstabe und ein Doppelpunkt pro Zeile:

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Zeile | Bedeutet |
|---|---|
| `X:1` | die Nummer der Melodie. Jede ABC-Datei beginnt mit einer |
| `M:4/4` | das Metrum — vier Schläge pro Takt |
| `L:1/32` | die Grundlänge: ein bloßer Buchstabe dauert eine Zweiunddreißigstelnote |
| `Q:1/4=120` | das Tempo — eine Viertelnote bei 120 Schlägen pro Minute |
| `V:` | deklariert eine Stimme. YuE2 schreibt zwei, eine Gesangs- und eine Instrumentallinie |
| `K:D#m` | die Tonart, dis-Moll. `K:` steht immer zuletzt im Kopf |

Dann die Musik selbst:

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **Noten sind Buchstaben.** `d16` ist ein D, das 16 Einheiten dauert. Kleinbuchstaben liegen eine Oktave über Großbuchstaben,
  und `'` oder `,` verschieben sie weiter.
- **`-` bindet** eine Note an die nächste, sodass sie wie eine klingen.
- **`z` ist eine Pause**, mit einer Länge wie eine Note. Ein großes `Z` pausiert einen ganzen Takt.
- **Akkorde stehen in doppelten Anführungszeichen**, wie `"D#m"`, und stehen vor der Note, auf der sie beginnen. Diese
  bearbeitet **Suchen und Ersetzen**.
- **`|` ist ein Taktstrich**, und **`%` beginnt einen Kommentar** — so werden die Abschnitte markiert:
  `% intro`, `% verse`, `% chorus`.

Dieses Fragment sagt also: dis-Moll, Viervierteltakt, 120 Schläge pro Minute, und durch das Intro pausiert der
Gesang und trägt dabei den Akkord, während das Instrument ein gebundenes D und A spielt, dann G und A.

Zwei praktische Folgen. **Akkorde zu bearbeiten ist sicher**, auch wenn die Noten undurchsichtig wirken — es sind nur
die Teile in Anführungszeichen, und alles andere kann bleiben, wie es ist. Und **wenn du den Plan bearbeitest, nutzt das Rendering,
was du bearbeitet hast**, also ist das Reparieren eines Plans meist schneller, als neu zu würfeln, bis ein guter erscheint.

### Ihn hören {#hearing-it}

Der Reiter **Notation** hat einen Player über den Notenzeilen. Drücke **Abspielen**, um den Plan so zu hören, wie das Feld
ihn hat, samt Änderungen, sodass eine Melodie, bei der du unsicher bist, nach Gehör beurteilt werden kann, bevor ein Rendering
für sie verbraucht wird. Die Noten, die er spielt, werden dabei hervorgehoben, und sein Temporegler ändert nur die Vorschau,
nicht die Partitur. Das Abspielen stoppt, was die Player-Leiste hatte, da zwei Dinge gleichzeitig niemandem
nützen, und das Schließen des Fensters — oder der Wechsel zu Akkorde oder Text — stoppt ihn auch, damit nichts
weiterspielt, ohne dass ein Regler erreichbar ist.

**Instrumente** spielt jede Stimme mit einem Instrument, das der Stil nennt, statt durchgehend Klavier:

- Ein Stil, der *electric guitar, drums* sagt, ist mit einer Gitarre zu hören, seine Akkorde von einer weiteren gespielt und ein Bass darunter. Eine gesungene Linie wird durch eine Stimme vertreten, die Melodie eines Instrumentals nicht.
- Ein Stil, der Schlagzeug nennt, bekommt auch eine Schlagzeugspur, gegen das eigene Metrum der Partitur geschrieben — ein Backbeat für Rock, Four-to-the-Floor für Dance, ein Ride für Jazz, etwas Sparsameres für eine Ballade — und sie spielt durchgehend, da die Partitur keine Teile hat, in denen sie aussetzen könnte.
- Die Zeile neben dem Player sagt, was gewählt wurde, und das Abwählen kehrt zum Klavier zurück, das du sonst hören würdest.

Das ist eine Lesart des Stils, nicht des Renderns: YuE2 bestimmt die eigentliche Darbietung und fügt Stimmen hinzu, die die Partitur nie hatte, also nimm es als den Plan in den richtigen Farben gespielt und nicht als das, wie der Take klingen wird.

**MIDI herunterladen** speichert die Partitur für eine DAW:

- Jede Stimme ist eine eigene Spur auf einem eigenen Kanal, mit dem Instrument, das die Vorschau verwendet hat, auf diesem Kanal: die Gesangslinie, die Instrumentallinie und, sofern du **Akkorde** nicht abwählst, die Akkordsymbole als Akkordstimme mit ihrem Bass daneben (die einzige Stelle, an der die Harmonie als Noten geschrieben ist), und Schlagzeug auf Kanal 10, wenn der Stil danach verlangt.
- Die Instrumente sind General-MIDI-Programmnummern, also spielt deine DAW sie mit ihren eigenen Klängen, und Tempo und Metrum stehen in der Datei.
- Ein Plan, der sein Metrum unterwegs wechselt, wird im Metrum geschrieben, in dem er beginnt — nur dieses wird festgehalten —, während die Noten ihre eigenen Längen behalten.

Ein Klick auf eine Note in den Notenzeilen setzt den Cursor auf das ABC, das sie geschrieben hat.

**Außerhalb des Umfangs.** Eine Partitur mit einer Note über oder unter dem, was diese Instrumente spielen können, wird um ganze Oktaven verschoben gespielt, bis sie passt, und die Zeile neben dem Player sagt, um wie viel; die Notenzeilen, die MIDI-Datei und die Partitur selbst bleiben unverändert. Die Instrumente sind nicht alle gleich groß — ein Bass endet weit unter einem Klavier —, deshalb steht die Zeile da, wenn eine Partitur verschoben wird. Eine Partitur ohne Noten hat nichts zu spielen und sagt das.

**Die Klänge.** Der Player braucht seine Notensamples, die nicht Teil der App sind: Jedes Instrument hat etwa 7 MB, wird beim ersten Abspielen einer Vorschau damit von seiner Quelle geholt und in der Bibliothek behalten, sodass es danach offline funktioniert. **Abspielen** holt, was die aktuelle Partitur braucht, und startet dann, und **Klänge laden** holt dasselbe ohne abzuspielen, für alle, die es lieber vorher bereit haben.

### Die Pianorolle {#the-piano-roll}

Klicke oben im Editor auf **Piano Roll**, um die Melodie auf einem Raster aus Tonhöhe und Zeit zu sehen und zu formen, statt ABC-Buchstaben zu bearbeiten. **Fertig** schließt sie.

Die Partitur wird in Ebenen gezeigt: **Gesang** (die gesungene Melodie, himmelblau), **Instr.** (das Instrument, bernsteinfarben), **Harmonie** (grün) und **Akkorde** (blass, hinter der Melodie). Mit **Ebene** oben links wählst du, woran du arbeitest. Bei **Alle** kannst du alles auswählen und bearbeiten, und eine neue Note kommt in die Ebene der zuletzt angeklickten Note. Bei jeder anderen lässt sich nur diese Ebene auswählen, neue Noten kommen in sie hinein, und der Rest ist abgeblendet. Das Auge neben einer Ebene blendet sie aus, der Lautsprecher schaltet sie stumm. Eine Ebene zu wählen ändert keine Note: **Verschieben nach…** bringt die ausgewählten Noten in eine andere.

Die **Vocal**-Spur ist eine gesungene Stimme: Ein Render singt ihre Melodie, gestapelte Noten (eine über die Melodie geschriebene Harmonie) werden also nicht gesungen, und die Rolle zeigt das neben Tonart und Tempo an. Eine gestapelte Note bekommt kein eigenes Wort, und die Wörter danach bleiben an ihrem Platz. Harmonien wünschst du dir im Stil (zum Beispiel „vocal harmonies“ oder „backing vocals“).

Die **Harmony**-Spur (grün) enthält Harmonie, die du selbst schreibst, nur auf den Wörtern, die du willst: bis zu drei Noten über der Melodie gestapelt. Sie bleibt in der Partitur, geht aber nie an YuE2: Sobald der Take gerendert ist, singt die eigene Stimme des Takes sie, eine Kopie der Leadstimme, auf jede geschriebene Note umgestimmt (siehe [Gesangsharmonie](#vocal-harmony)). Eine geschriebene Note klingt nur, während die Leadstimme singt, in deren Rhythmus und Worten. **Zur Harmonie verschieben** neben dem Hinweis auf gestapelte Noten lässt die Melodie in der Vocal-Spur und verschiebt die darauf gestapelten Noten in die Harmony-Spur.

#### Noten bearbeiten {#editing-notes}

- **Eine Note hinzufügen:** Klicke auf eine leere Stelle im Raster. Die Note erklingt sofort und ist so lang wie die letzte, die du länger oder kürzer gemacht hast, sonst einen Schritt von **Raster**.
- **Noten auswählen:** Klicke auf eine Note, oder halte <kbd>Shift</kbd> oder <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> und klicke mehrere an. Ziehe einen Rahmen über freie Rasterfläche, um eine Passage auszuwählen. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> auf macOS) oder **Alle auswählen** wählt alles in der Ebene aus, an der du arbeitest, bei **Alle** die ganze Partitur. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> oder **Ab Cursor ▶** wählt vom Abspielkopf bis zum Ende aus.
- **Noten verschieben:** Ziehe eine ausgewählte Note seitwärts, um ihren Zeitpunkt zu ändern, oder nach oben und unten für ihre Tonhöhe. Alles Ausgewählte wandert mit, auch der Text. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> verschiebt die ausgewählten Noten um einen Halbton, <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> auf macOS) um eine Oktave.
- **Länge ändern:** Ziehe den rechten Rand einer Note. Sind mehrere ausgewählt, werden alle um denselben Betrag länger oder kürzer. **Raster** (1/32, 1/16, 1/8 oder 1/4 Note) ist der Schritt, in dem Noten wandern und wachsen.
- **Noten löschen:** Klicke eine Note mit der rechten Maustaste an oder doppelklicke sie. Um mehrere zu löschen, wähle sie aus und drücke <kbd>Delete</kbd> oder <kbd>Backspace</kbd>. Löschst du bei **Alle** das Ende eines Songs, verschwinden auch die Akkorde und Abschnittsnamen über den leer gewordenen Takten.
- **Kopieren, ausschneiden, einfügen und wiederholen:** Wähle Noten aus, sie werden dann weiß, und drücke <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) oder **Kopieren**. <kbd>Ctrl</kbd>+<kbd>X</kbd> schneidet sie aus. <kbd>Ctrl</kbd>+<kbd>V</kbd> oder **Einfügen** setzt sie ab dem Takt ein, in dem der Abspielkopf steht, über das, was dort war, und <kbd>Ctrl</kbd>+<kbd>D</kbd> wiederholt sie direkt danach. Ihre Wörter gehen mit, bei **Alle** auch ihre Akkorde. Ein ganzer Abschnitt behält seinen Namen, wo du ihn einfügst. Fügst du ihn am Ende des Songs ein, kommen seine Wörter auch ans Ende des Songtexts.
- **Rückgängig und Wiederholen:** Jede Bearbeitung, Verschiebung, Längenänderung, Hinzufügung und Löschung einer Note wird im Verlauf festgehalten. Drücke <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) zum Rückgängigmachen und <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> oder <kbd>Ctrl</kbd>+<kbd>Y</kbd> zum Wiederholen.
- **Tasten anhören:** Klicke auf eine Taste der Klaviertastatur links, um ihre Tonhöhe zu hören.
- **Maximieren:** Klicke **Maximieren** in der oberen Werkzeugleiste, um die Pianorolle auf die volle Breite deines Browserfensters zu erweitern.

#### Zeitleiste, Abschnitte und Akkorde {#timeline-sections-and-chords}

Oben stehen die Taktnummern mit den Abschnitten und darunter die Akkorde. Klicke oder ziehe in einer der beiden Zeilen, um den Abspielkopf zu bewegen.
- **Einen Abschnitt benennen:** Klicke mit der rechten Maustaste oder doppelt in die Zeile der Taktnummern, tippe den Namen (`intro`, `verse`, `chorus` usw.) und drücke <kbd>Enter</kbd>.
- **Einen Akkord hinzufügen oder ändern:** Klicke mit der rechten Maustaste oder doppelt in die Akkordzeile und tippe seinen Namen, zum Beispiel `Am7` oder `G/B`. <kbd>Enter</kbd> übernimmt ihn, <kbd>Tab</kbd> geht zum nächsten Akkord und <kbd>Escape</kbd> lässt alles, wie es war.
- **Einen Akkord verschieben:** Wähle **Akkorde** als Ebene. Jeder Akkord wird dann als Ganzes ausgewählt, gezogen, kopiert und gelöscht.
- **Leere Takte harmonisieren (Lücken füllen):** Klicke **Lücken füllen** in der Werkzeugleiste, um leere Takte der instrumentalen Begleitspur mit Noten zu füllen, die aus der Akkordfolge erzeugt werden.
- **Leere Takte entfernen (Lücken schließen):** Klicke **Lücken schließen**, um stille leere Takte in beiden Stimmen zu entfernen und nachfolgende Noten und Akkorde nach links zu schieben, damit keine ungewollten Lücken im Arrangement bleiben.

#### Eine Melodie einspielen {#playing-a-tune-in}

- **Ein Klavier auf der Computertastatur:** Drücke **Tastatur**. Die mittlere Buchstabenreihe spielt die weißen Tasten, die Reihe darüber die schwarzen, und <kbd>Z</kbd> und <kbd>X</kbd> gehen eine Oktave tiefer und höher. Die Buchstaben stehen auf dem Klavier links. Drücke **Tastatur** noch einmal, um die Tastenkürzel zurückzubekommen.
- **Ein MIDI-Keyboard:** Schließe es an, drücke **MIDI** und erlaube es, falls der Browser fragt. Es spielt und nimmt dann auf wie die Buchstaben, auch mit Haltepedal, und wird beim nächsten Mal wiedergefunden. Die Taste gibt es in Chrome, Edge und Firefox, auf dem PC, auf dem Yeufonic läuft.
- **Aufnehmen:** Drücke die Aufnahmetaste neben **Abspielen**. Nach einem Takt Klicks wird ab dem Abspielkopf geschrieben, was du spielst, auf den nächsten Schritt von **Raster**. Die Taste nennt die Ebene, in die es geht: **● Gesang aufnehmen** für die gesungene Melodie, **● Instr. aufnehmen** für ein Instrument. Es ersetzt, was die Ebene dort hatte, und einmal Rückgängig nimmt es wieder weg.
- **Was der Take daraus macht:** Der Gesang hält sich an eine Melodie in **Gesang**. Was in **Instr.** steht, ist eine Vorlage: YuE2 wählt das Instrument und spielt es auf seine eigene Art, und eine einfache Linie kommt deutlicher durch als viele Noten auf einmal. **Harmonie** singt die eigene Stimme des Takes, sie ist also nur zu hören, während gesungen wird.

#### Mit der eigenen Melodie beginnen {#starting-from-your-own-tune}

Öffne die Pianorolle in einem neuen Song oder Instrumental, das noch keine Partitur hat, und zeichne oder spiele eine Melodie. Drücke **Fertig**, dann **Diese Partitur rendern**: Der Take behält deine Melodie, und ein Song singt deinen Text dazu. Lass in einem Song ein oder zwei Takte vor dem Gesang frei, denn YuE2 summt oder verschluckt oft die ersten Wörter, wenn der Gesang auf dem ersten Schlag beginnt.

#### YuE2 den Rest schreiben lassen {#letting-yue2-write-the-rest}

**Weiterschreiben** behält alles vor dem Takt, in dem der Abspielkopf steht, Note für Note, und lässt YuE2 den Rest der Partitur schreiben, bis zum Ende deines Songtexts oder der Struktur eines Instrumentals. Klicke oben, um den Takt zu wählen. Drücke noch einmal für eine andere Fassung oder nimm sie mit Rückgängig zurück. Das Ergebnis hörst du, sobald du die Partitur renderst.

- **Eine angefangene Melodie beenden:** Schreibe zuerst den ganzen Songtext mit seinen Abschnittsmarken, damit YuE2 weiß, was noch kommt.
- **Einen fertigen Song verlängern:** Füge die neuen Abschnitte zum Songtext hinzu, lösche einen instrumentalen Schluss, falls es einen gibt, und drücke **Weiterschreiben**.
- **Hör dir den neuen Teil an:** Seine Wörter kommen nicht immer deutlich heraus. Versuche dann eine andere Fassung.

#### Text und Karaoke-Verfolgung {#lyrics-and-karaoke-tracking}

Unten in der Pianorolle richtet eine eigene Textspur jede Silbe an der Gesangsmelodie aus:
- **Vereinheitlichtes Text-zuordnen-Steuerelement:** Die geteilte Schaltfläche **Text zuordnen** wählt automatisch die beste Quelle für die aktuelle Partitur: **An Aufnahme anpassen** für ein Cover mit erkannten Wortzeiten der Aufnahme, **An Take anpassen** für einen gerenderten Prompt-Take oder **An Melodie anpassen**, wenn kein Audio-Timing vorliegt. Über den Pfeil **▾** daneben lässt sich jederzeit manuell **An Aufnahme anpassen**, **An Take anpassen** oder **An Melodie anpassen** wählen.
- **Umschalten und wiederherstellen:** Nach dem Anwenden leuchtet die Schaltfläche auf und zeigt **An Aufnahme angepasst**, **An Take angepasst** oder **An Melodie angepasst**. Ein weiterer Klick (oder **Original wiederherstellen** im Menü **▾**) stellt den vorherigen Zustand der Liedtexte wieder her.
- **An Aufnahme anpassen:** Setzt jedes Wort anhand der erkannten Wortzeiten und des Beat-Rasters der Aufnahme (einschließlich Taktartwechseln mitten im Song, leerer Intro-Takte und langer Zwischenspiele) auf die gesungene Note. Überhörte Wörter werden sauber zwischen den umgebenden Ankern platziert, ungesungene Wörter ausgelassen statt nachfolgende Zeilen zu verschieben.
- **An Take anpassen:** Setzt jedes Wort anhand der Beats und abschnittsweisen Beat-Anker des gerenderten Takes auf die tatsächlich gesungene Note. Beim ersten Mal wird der Gesang getrennt und abgehört, was einige Minuten dauern kann; danach geht es schnell. Ad-libs oder übersprungene bzw. improvisierte Passagen bleiben leer statt mit verstreuten Einzelwörtern gefüllt zu werden. Erfordert einen Take mit Audio in einer Sprache, die Whisper versteht.
- **An Melodie anpassen:** Phrasenbewusste melodische Zuordnung ohne Audio-Timing, die Pausen respektiert und mehrsilbige Wörter sauber auf die Gesangsnoten verteilt.
- **Eingeklammerte Backing-Vocals und Echos:** Eingeklammerte Phrasen, die auf transkribierten Gesangsnoten gesungen werden, erscheinen in Klammern in der Piano Roll zum Ansehen und Bearbeiten; gesprochene Zeilen über Pausen werden ausgelassen.
- **Silben bearbeiten:** Klicke auf ein Wort im Textstreifen (oder wähle eine Gesangsnote und drücke <kbd>L</kbd>) und tippe. <kbd>Tab</kbd> geht zur nächsten Note. Mehrere Wörter oder Silben mit Bindestrichen (`Hel- lo world`) füllen auch die Noten danach.
- **Hervorhebung beim Überfahren:** Das Überfahren einer Textmarke hebt die zugehörige Note im Raster hervor, und das Überfahren einer Gesangsnote hebt ihre Textmarke darunter hervor.
- **Karaoke-Ball:** Beim Abspielen hüpft ein animierter Ball über jede Note, während sie gesungen wird, und die aktive Silbe und die Rasternote leuchten in Echtzeit auf.
- **Wörter, wie sie gesungen werden:** Während du **Mit dem Take** abspielst, zeigt der Streifen jedes Wort dann, wenn es im Take zu hören ist, und das gerade gesungene leuchtet. Beim ersten Mal wird der Take dafür angehört, wie bei **An Take anpassen**. Nach dem Stoppen stehen wieder die Wörter der Noten da.

#### Abspielen und Harmoniebegleitung {#playback-and-harmony-accompaniment}

Drücke <kbd>Space</kbd> oder klicke **▶ Abspielen**, um ab dem Abspielcursor abzuspielen. Die Abspiellinie wandert über das Raster und aktualisiert den aktuellen Takt, Schlag und die verstrichene Zeit.

- **Hörbarer Klick (Metronom):** Das Abspielen enthält standardmäßig einen hörbaren Klick, mit einem betonten Woodblock-Klick auf Schlag 1 jedes Takts und leiseren Klicks auf den inneren Schlägen. Drücke <kbd>C</kbd> oder <kbd>M</kbd> (oder klicke **Klick** in der Transportleiste), um das Metronom jederzeit ein- oder auszuschalten.
- **Harmonische Akkordbegleitung:** Das Abspielen erzeugt warme mehrstimmige Akkordflächen direkt aus der Akkordfolge der Partitur. Selbst wenn Gesangs- oder Instrumentalspur pausieren, bleibt der harmonische Raum musikalisch und warm, statt in tote Stille abzufallen. Drücke <kbd>H</kbd> (oder klicke **Akkorde** in der Transportleiste), um die Akkordbegleitung ein- oder auszuschalten.
- **Taktweise springen:** Drücke <kbd>Pfeil links</kbd> und <kbd>Pfeil rechts</kbd>, um Takt für Takt zurück und vor zu springen, oder <kbd>Home</kbd>, um direkt zum Anfang zu springen.
- **Abspielen mit:** die Auswahl neben **Chords** spielt ab dem Cursor Audio zusammen mit der Pianorolle. **Mit dem Take** spielt den Take selbst; **Mit der Aufnahme** spielt die Aufnahme, aus der ein Cover oder Instrumental entstand, und folgt deren eigenen Beats, damit ein gespieltes Tempo im Takt bleibt. Hilfreich bei einem Song, den du nicht kennst.
- **L/R trennen:** Direkt neben dem Auswahlfeld **Abspielen mit** schaltet diese Schaltfläche bei **Mit dem Take** oder **Mit der Aufnahme** auf getrennte Stereokanäle um. MIDI-Noten, Klick und Akkorde laufen links, der Take oder die Aufnahme rechts, sodass sich das Timing von Noten und Text leicht nach Gehör prüfen lässt. Lässt sich live während der Wiedergabe umschalten und bleibt im reinen Roll-Modus zentriert.
- **Roll-Klang:** Das Menü oben wählt das Instrument, mit dem die Pianorolle spielt. Beim ersten Mal werden seine Klänge geladen (unter 10 MB) und behalten.

#### Tastenkürzel {#keyboard-shortcuts}

| Taste | Aktion |
|---|---|
| <kbd>Space</kbd> | Abspielen / Pause |
| <kbd>Pfeil links</kbd> | Einen Takt zurück |
| <kbd>Pfeil rechts</kbd> | Einen Takt vor |
| <kbd>Home</kbd> | Abspielposition zum Anfang (Takt 1) |
| <kbd>C</kbd> oder <kbd>M</kbd> | Hörbaren Klick (Metronom) ein / aus |
| <kbd>H</kbd> | Akkordbegleitung ein / aus |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Ausgewählte Note(n) löschen |
| Rechtsklick | Die Note unter dem Mauszeiger löschen |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Ausgewählte Noten um einen Halbton nach oben oder unten verschieben |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Ausgewählte Noten um eine Oktave nach oben oder unten verschieben |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Ausgewählte Noten kopieren, ausschneiden oder einfügen |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Ausgewählte Noten direkt danach wiederholen |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Letzte Bearbeitung rückgängig |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Bearbeitung wiederholen |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Alles in der Ebene auswählen |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Alles in der Ebene ab dem Abspielkopf auswählen |
| <kbd>+</kbd> oder <kbd>=</kbd> | Zeitleiste horizontal vergrößern |
| <kbd>-</kbd> oder <kbd>_</kbd> | Zeitleiste horizontal verkleinern |
| <kbd>0</kbd> | Zu den Noten scrollen (Ansicht einpassen) |
| <kbd>L</kbd> | Text der ausgewählten Gesangsnote bearbeiten |
| <kbd>Escape</kbd> | Notenauswahl aufheben oder Partiturfenster schließen |

### Harmonie {#harmony}

Sich selbst überlassen schreibt YuE2 gern eine Vier-Akkord-Schleife und bleibt dabei. Der Schieberegler **Harmonie** drängt es
weg von Akkorden, die es gerade benutzt hat, ohne die Struktur des Songs zu zerbrechen.

| Stufe | Was du bekommst |
|---|---|
| Vertraut | Die eigenen Akkorde von YuE2. Oft eine Schleife für den ganzen Song |
| Abwechslungsreich | Vermeidet, dieselben Akkorde zu wiederholen. Bleibt in der Tonart |
| Farbig | Strophe und Refrain bekommen verschiedene Folgen, mit reicheren Akkorden. Ein Abschnitt darf nicht so beginnen wie der davor |
| Abenteuerlich | Hält die Harmonie in Bewegung und borgt Akkorde von außerhalb der Tonart |
| Außerhalb | Abenteuerlich, und reicht weiter aus der Tonart hinaus |

**Einen neuen Plan schreiben** nutzt die aktuelle Stellung des Reglers, sodass du denselben Text mit abenteuerlicheren
Akkorden neu würfeln und vergleichen kannst.

Das wurde gemessen statt geraten — ein Songtext, zwei Stile, je drei Seeds:

| | Vertraut | Abwechslungsreich | Farbig | Abenteuerlich | Außerhalb |
|---|---|---|---|---|---|
| Verschiedene Akkorde in einem Song | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Takte mit einem Akkord außerhalb der Tonart | 0% | 0% | 0% | 13% | 24% |
| Vier-Takt-Muster, die keine Wiederholungen sind | 29% | 38% | 50% | 63% | 64% |

Jeder Plan auf jeder Stufe behielt seine Abschnitte und gültige Akkorde. Abenteuerliche Harmonie stattdessen im
Stiltext zu verlangen — „jazz harmony“, „borrowed chords“ — hatte überhaupt keine messbare Wirkung.

### Planvielfalt {#plan-variety}

Unter *Erweitert* legt **Planvielfalt** fest, wie frei der Planner schreibt. Wo Harmonie auf die
Akkorde wirkt, wirkt dies auf alles: Melodie, Struktur und Länge.

- **Ruhig:** das Beständigste. Wenige Akkorde und eine Melodie, die nah bei sich bleibt.
- **Normal:** der Standard.
- **Lebhaft:** ein paar Akkorde und Wendungen mehr.
- **Kühn:** reichere Harmonie, etwa das Dreifache des normalen Akkordvokabulars, während die Melodie
  erkennbar dieselbe Art Melodie bleibt.
- **Schräg:** unruhig. Die Akkorde wechseln ständig, und die Melodie springt von einem
  Abschnitt zum nächsten zwischen Lagen. Für eigenwillige, ausgefallene Songs.
- **Wild:** das Unruhigste von allen, und es kann mittendrin die Tonart wechseln.

### Ein Song ohne Partitur {#a-song-with-no-score}

**Keine Partitur**, die dritte Wahl unter **Modus**, singt den Text ganz ohne Plan: YuE2 schreibt Melodie und
Akkorde beim Singen, wie das ursprüngliche YuE es tat, und der Song wird sofort mit **Ohne Partitur singen** gerendert.
Er klingt oft ganz anders als ein geplanter Song.

Was einen Plan steuert, hat nichts, worauf es wirken könnte, also sind **Harmonie**, **Planvielfalt**, **Diese Melodie behalten** und **Dieser Struktur genau folgen**
ausgegraut, solange es gewählt ist, und es gibt keine Partitur zum Lesen oder Bearbeiten. YuE2 entscheidet
die Länge, bis zur Längengrenze. Tonart fixieren und Tempo fixieren erreichen es nur als Wörter im Stil. Erneut singen,
Variationen, Mehr ausprobieren und neuer Text funktionieren alle, jeweils wieder ohne Partitur gesungen. **Einen neuen Plan schreiben** gibt dem Take eine
Partitur, und Modus geht zurück auf *voll*. Es ist nur für Songs aus einem Prompt: Ein Cover ist die Partitur seiner Aufnahme, und ein
Instrumental braucht eine, um seine Stimme draußen zu halten. Beide Engines können es.

---

## Rendern {#rendering}

### Interpretation {#interpretation}

Die Partitur legt die Noten fest. Die **Interpretation** bestimmt, wie sie gespielt werden.

| Interpretation | Was du hörst |
|---|---|
| Standard | Die übliche Lesart von YuE2 |
| Straff | kontrollierter und geschliffener |
| Locker | rauer und spontaner |
| Gelassen | darf eine Figur wiederholen und in einem Groove bleiben |
| Unruhig | hält die Stimmen in Bewegung, vermeidet Wiederholungen |
| Weit | greift zu weniger naheliegenden Klängen |

### Variationen {#variations}

Die Funkel-Schaltfläche auf einer Karte rendert **dieselbe Partitur und denselben Seed** in den anderen
Interpretationen. Weil sich nur die Interpretation ändert, ist das, was du zwischen ihnen hörst, die
Interpretation — kein anderer Wurf der Würfel. Jede ist ein eigener Take mit dem Titel
*Night drive · Loose* und wird in dem Take aufbewahrt, aus dem sie gemacht wurde (siehe **Takes in einem Take**
unter Die Bibliothek). Das Fenster hat seine eigene Längengrenze, die bei der des Editors beginnt und nur
für diese Takes gilt. Hat der Take unter Erweitert → Sampling eigene Werte für die Musikstufe, behält ein Häkchen sie auf jeder Variation, über den Werten der jeweiligen Interpretation; ohne Häkchen klingt jede nach ihrer Interpretation allein.

### Mehr ausprobieren {#try-more}

Die Würfel-Schaltfläche auf einer Karte rendert **dieselbe Partitur und denselben Text erneut als mehrere neue Takes**, um
sie zusammen anzuhören. Variationen ändert nur die Interpretation und behält den Seed; dies ändert den
Wurf:

- **Neue Seeds:** ein frischer Seed für jeden, alles andere bleibt.
- **Planer-Stärken:** für einen Take mit einer Stil-LoRA, die eine Planner-Hälfte hat, derselbe Seed bei
  anderen Planner-Stärken (seine eigene wird ausgelassen). Planner ändert die Darbietung selbst, nicht nur
  die Stimme, also wirkt es wie ein anderer Seed.

Die neuen Takes heißen *Night drive · try 1* oder *Night drive · planner 0.60* und werden in
dem Take aufbewahrt, aus dem sie gemacht wurden, dessen Bereich sich öffnet, um sie zu zeigen, sobald sie fertig sind. Um sie gegen-
einander zu hören, drücke **Alle auswählen**, solange der Bereich offen ist, und dann **Vergleichen**. Das Fenster hat seine
eigene Längengrenze, die bei der des Takes beginnt.

### Seed, und einen Take reproduzieren {#seed-and-reproducing-a-take}

Jeder Take hält seinen Seed und jede Einstellung fest, die ihn geformt hat. Die Karte nennt sie, ein Klick auf eine Karte
zeigt sie im Take-Bereich, und das Öffnen im Editor lädt alles zurück. **Nochmal** öffnet den
Editor mit genau dem, Seed eingeschlossen, sodass ein Take, der dir gefallen hat, reproduziert werden kann und einer, der dir fast
gefallen hat, eine Einstellung nach der anderen angepasst werden kann.

In den Menüs des Editors zeigt das Überfahren einer Interpretation, was sie tut.

Setze den Haken bei **diesen Seed behalten**, um denselben Seed über Renderings hinweg zu behalten; lässt du ihn weg, würfelt jedes Rendering einen
neuen. Hast du den Haken einmal gesetzt oder entfernt, bleibt es für jeden Take so, den du öffnest oder beginnst.

Ein Rendering nutzt, was der Editor zeigt: seinen Stil, die Stil-LoRA und ihre Stärken, Längengrenze, Modus,
Interpretation und Seed, selbst wenn die eigene Partitur eines Takes erneut gerendert wird.

### Dieselbe Melodie, neuer Text {#same-tune-new-words}

Der Planner liest den ganzen Text, bevor er eine Note schreibt, also ergibt derselbe Seed nur
für denselben Text denselben Plan. Ändere eine Zeile, und der nächste Plan ist eine neue Melodie: eine andere Melodie, oft eine andere
Tonart und ein anderes Tempo, und die Stimme wandert mit.

Um eine Melodie zu behalten, die dir gefällt:

1. Öffne den Take und ändere seinen Text. **Diese Melodie behalten** erscheint angehakt unter dem Songtext, und die Hauptschaltfläche wird zu **Mit neuem Text singen**.
2. Ändere vorher alles andere, was du möchtest: den Stil, das LoRA und seine Stärken, die Längengrenze, die Interpretation. Lass den Seed angehakt, damit die Stimme so nah wie möglich bleibt.
3. Drücke **Mit neuem Text singen**. Die Partitur des Takes wird mit dem neuen Text gesungen, als neuer Take neben dem Original, das bleibt, wie es ist.

Wähle **Diese Melodie behalten** ab, um stattdessen einen neuen Plan und eine neue Melodie für den Text zu schreiben.

Neuer Text, der die Silbenzahlen der alten Zeilen beibehält, passt am besten zur Melodie. Wenn er nicht passt, hebt sich **Diese Melodie behalten** mit einer Zeile auf, die den Grund nennt, und ein neuer Plan wird für den Text geschrieben. Hake es erneut an, um die Melodie trotzdem zu singen. Der Text passt nicht, wenn es Folgendes gibt:

- **Mehr Teile oder weit mehr Silben, als die Melodie Noten hat:** Lange Zeilen auf einer Melodie für kurze kommen wiederholt oder weggelassen heraus.
- **Weit weniger Silben:** Kurze Zeilen auf einer Melodie für lange lassen Noten übrig, die die singende Stimme mit eigenen Wörtern füllt.

### Gesangsharmonie {#vocal-harmony}

YuE2 singt eine Stimme. **Gesangsharmonie** auf der Partitur-Seite des Editors, bei einem fertigen Song oder Cover,
fügt den gewählten Teilen Harmoniestimmen hinzu, gesungen von der eigenen Stimme des Takes:

1. Wähle Stimmen für einen Teil: **Terz darüber**, **Terz darunter**, **Sexte darunter**, **Quinte darüber**,
   **Oktave darunter** oder **Doppelung** (dieselbe Zeile noch einmal gesungen, als gedoppelter Gesang: die Hauptstimme selbst, etwas später, in Zeit und Tonhöhe leicht schwankend wie eine Bandkopie, sodass sie als zweite Stimme zu hören ist, statt mit der Hauptstimme zu verschmelzen). Bis zu drei pro Teil (oder so viele, wie **Harmoniestimmen pro Teil** in den Einstellungen erlaubt, von einer bis sechs); eine Terz
   darüber und eine Sexte darunter in den Refrains sind ein guter Anfang.
2. Jede gewählte Stimme bekommt einen **Pegel** gegenüber der Hauptstimme und ein **Panorama**, ihren Platz von links
   nach rechts. Beides gilt in jedem Teil, in dem die Stimme singt; ein Doppelklick setzt einen Regler zurück. Lässt
   du einen Regler los, während ein Vorhören läuft, spielt es mit der neuen Mischung weiter.
3. **Leadgesang** über den Stimmen ist der eigene Gesang des Takes im neuen Take. Sein **Pegel** macht ihn leiser (bis
   −6 dB) oder lauter (bis +3 dB), seine Harmonien mit ihm, für einen Take, dessen Gesang zu weit vorn steht; sein
   **Panorama** rückt ihn aus der Mitte.
4. Ein Teil mit **Doppelung** hat eine **Spreizung**: wie weit Hauptstimme und Doppelung dort auseinander liegen. Bei 0 %
   sitzt die Doppelung bei der Hauptstimme; steigt sie, wandert die Hauptstimme nach links und die Doppelung nach
   rechts, bei 100 % ganz nach links und ganz nach rechts, wie auf vielen Platten der Sechzigerjahre. Sie spreizen sich
   von dort aus, wo das **Panorama** der Hauptstimme sie hinstellt; die Doppelung hat kein eigenes Panorama.
5. Bei einem Take mit Audio spielt **Probehören** einen Teil mit seiner Harmonie, wie ihn der neue Take haben wird
   (beim ersten Mal wird zuerst der Gesang getrennt), oder ohne Harmonie, wenn keine Stimmen gewählt sind, damit du mit
   dem Original vergleichen kannst (das Ein- oder Ausschalten von Stimmen während des Probehörens wechselt live an
   derselben Stelle). **Take mit neuen Harmonien erstellen** macht den neuen Take, einen eigenen Take im selben Bereich,
   und dieser bleibt, wie er ist. **Diese Partitur rendern**, **Mit neuem Text singen** und **Einen neuen Plan schreiben**
   übernehmen die gewählten Abschnittsharmonien ebenfalls in den neuen Take (Wort-Auswahlen werden für das neue Timing
   zurückgesetzt; nutze **Alle entfernen**, um sie wegzulassen). Wie bei **Diese Partitur rendern** schließt sich der
   Editor, und der neue Take ist in der Bibliothek ausgewählt, während er entsteht; bearbeite ihn, um seine Harmonien
   wieder zu ändern. Ein Teil mit Harmonie ist markiert; sein **Leeren** nimmt die Harmonie weg, und **Alle entfernen**
   nimmt sie von allen Teilen.

**Die Wörter wählen.** Bei einem Take mit Audio kann eine Stimme nur einen Teil der Wörter eines Abschnitts singen:

1. Drücke den **Text**-Knopf eines Teils (entweder vor dem Wählen der Stimmen, um vorab festzulegen, welche Wörter
   angewendete Harmonien singen sollen, oder nach dem Wählen der Stimmen, um jede Stimme einzeln anzupassen). Beim
   ersten Mal wird der Take angehört (nachdem sein Gesang getrennt ist), um zu finden, wo jedes Wort gesungen wird; der
   Kasten zeigt das an, solange er wartet.
2. Der Text des Teils erscheint in seinen Zeilen, mit einer Reihe für jede seiner Stimmen in deren Farbe. Ein
   leuchtendes Wort singt die Stimme.
3. Drücke ein Wort, um es für diese Stimme ein- oder auszuschalten, oder zieh über eine Reihe, um dasselbe mit jedem
   überstrichenen Wort zu tun. **Alle** und **Keins** setzen die ganze Reihe.
4. **Probehören** spielt den Teil mit den gewählten Wörtern, und **Take mit neuen Harmonien erstellen** macht den Take
   damit.

Solange du eine Reihe nicht änderst, singt ihre Stimme den ganzen Teil, und eine Reihe ohne leuchtendes Wort lässt die
Stimme dort schweigen. So kann eine Stimme einen ganzen Refrain tragen, während eine andere nur an den Zeilenenden
einsetzt. Die Wörter folgen dem Gesang statt der Partitur und stehen immer so da, wie dein Songtext sie schreibt;
änderst du den Text, werden sie neu zugeordnet. Ein Teil, in dem nichts gesungen wird, zeigt statt der Stimmen *Hier
wird nicht gesungen*, und einer ohne Text hat keinen **Text**-Knopf.

**Ein Take, der noch gerendert wird,** bekommt seine Harmonie beim Rendern, im selben Take: ein neuer Song oder ein
neues Cover, oder ein Take mit geschriebenem Plan. Wähle die Stimmen, bevor du den Hauptknopf drückst. Mit einer
Partitur im Editor (der eines Covers oder einem geschriebenen Plan) wählst du nach Teil der Partitur; ist der Plan
noch nicht geschrieben, nach Teil des Textes, aus seinen Überschriften ([verse], [chorus] usw.), und eine Harmonie auf
*Chorus 2* kommt auf den zweiten Refrain, den der Plan schreibt. Hat der Plan keinen solchen Teil, oder konnte die
Harmonie nicht hinzugefügt werden, sagt es die Karte des Takes. Ohne Partitur liegt die Harmonie auf dem ganzen Song.

**In der Pianorolle geschriebene Noten.** Ein Abschnitt, dessen [Harmony-Spur](#the-piano-roll) Noten hat, zeigt statt der Stimmen *Noten in der Pianorolle geschrieben*: Dort werden die geschriebenen Noten an ihrer Stelle gesungen, mit Pegel und Panorama von **Geschriebene Noten**. Bei einem Take mit Audio schreibst du sie in die Pianorolle, hörst einen Abschnitt mit **Probehören**, und **Take mit neuen Harmonien erstellen** macht den neuen Take, der sie in seiner Partitur behält; hat die Partitur noch andere Änderungen, werden sie gesungen, sobald sie gerendert ist. Ein Take, der noch gerendert wird, singt sie beim Rendern, ohne dass Stimmen zu wählen sind.

**Wer sie singt.** Bei einem Take mit aufgenommener Stimme lässt **Harmonie mit YuE2s eigener Stimme singen** YuE2 die
Harmonie singen, aus seiner Wiedergabe vor der aufgenommenen Stimme, für einen anderen Sänger hinter der Hauptstimme.
Sonst gibt es an der Stimme der Harmonie nichts zu wählen: Sie ergibt sich aus ihrer Tonhöhe.

Die Harmonie beginnt beim Gesang des Takes: bei einem Take mit aufgenommener Stimme der Gesang, den die Stimme
gesungen hat, so wie er im Mix liegt; bei jedem anderen der vom Song getrennte Gesang. Eine Kopie wird Note für Note
auf die Harmonie umgestimmt, mit den Intervallen in der Tonart des Songs. Nur die gesungenen Phrasen der gewählten
Teile bekommen eine Harmonie, etwas von der Hauptstimme abgesetzt, damit sie wie ein zweiter Sänger mit derselben
Stimme klingt. Eine Harmonie folgt Rhythmus und Text der Hauptstimme: Sie kann keine andere Linie singen. Bei einem
Take, der deutlich vor dem Ende seiner Partitur endete, können spätere Teile vom Audio abweichen. Ein Harmonie-Take
öffnet mit der Auswahl, mit der er gemacht wurde, und eine weitere Harmonie daraus beginnt wieder beim Take ohne
Harmonie. Wo sich die gesungene Linie nicht verfolgen lässt (ein geschichteter Part oder ein rauer Take), wird die
Harmonie dort weggelassen, statt auf einen falschen Ton umgestimmt zu werden, und die Karte des Takes sagt, wo. Mit
einer aufgenommenen Stimme ist eine Harmonie nur so sauber wie deren Gesang: Eine Stimme, die mit klaren Aufnahmen
trainiert wurde, ergibt eine saubere Harmonie, und jede Rauheit darin geht in die Harmonie über, wo ein niedrigerer
Pegel das meiste davon verdeckt.

**Harmonie-Stems.** Bei einem Take mit einer hier gemachten Harmonie hat das Fenster **Stems extrahieren**
**Harmonien**, angehakt: Jede Harmoniestimme wird ein eigener Stem (*harmony-third-above* und so weiter, und
*harmony-lane-1* für eine Linie der Harmony-Spur), so lang wie der Song und still, wo sie nicht singt, mit ihrem Pegel
und Panorama, trocken: ohne Hall, für eigene Effekte. Der Gesangs-Stem ist dann die Leadstimme allein, getrennt aus
dem Take vor seiner Harmonie, sodass die Stems zusammen den Take ergeben, bereit für eine DAW: im Zip und im
DAW-Download.

### Produktionsschliff {#production-polish}

**Produktionsschliff** wendet die Realaudio-Decoder-LoRA von Mothersuperior an. Standard-YuE2 klingt in den Mitten oft
dumpf; dies trennt Instrumente und Gesang sauberer. Standardmäßig an.

### Länge {#length}

Die Längengrenze ist ein festes Limit, kein Ziel. YuE2 entscheidet, wann ein Song endet, und endet meist von
selbst; die Grenze stoppt einen, der es nicht tut. Sie beginnt bei 360 Sekunden oder bei dem, was **Längenbegrenzung für einen neuen Take**
in den Einstellungen sagt. Dann macht sie Platz für die Musik, damit ein langer Song nicht abgeschnitten wird:

- Bei einem **Song oder Instrumental aus einem Prompt** wird die Grenze angehoben, wenn sein Plan geschrieben wird, falls der Plan
  länger ist: auf die Länge des Plans mit etwa zehn Sekunden Reserve. Sie wird nie gesenkt.
- Mit einer gewählten **Aufnahme**, für ein Cover oder ein Instrumental, folgt die Grenze der Partitur der Aufnahme,
  auf dieselbe Weise aufgerundet.
- Eine **Partitur, die du selbst schreibst, einfügst oder bearbeitest**, wird beim Rendern genauso gemessen, und die Grenze steigt, damit sie hineinpasst.

Eine Grenze, die du selbst eintippst, bleibt, wie du sie gesetzt hast, und die Seite Partitur sagt dann, wenn ein Plan länger ist.

Wenn ein Song nicht endet, wie er sollte:

- **Ein Plan, der viel länger als seine Grenze ist** (mehr als ein Drittel darüber und über acht Minuten), wird gar nicht als Song genommen und neu geschrieben.
- **Ein Rendering, das über seine Partitur hinaus** bis zur Grenze weiterspielt, wird über seine letzten Sekunden ausgeblendet statt abgeschnitten, und seine Karte sagt, dass es bis zur Grenze lief.
- **Ein Rendering, das endet, bevor der letzte Teil seiner Partitur beginnt** (noch seltener), wird mit einem neuen Seed noch einmal gerendert, bevor es als fertig gilt. Endet auch dieses zu früh, sagt die Karte, dass es vor dem letzten Teil endete: Drücke **Rendern** erneut für einen weiteren Versuch.

---

## Eine Aufnahme covern {#covering-a-recording}

1. Zieh eine Audiodatei hinein, bis 2 GB. Sie wird einmal gespeichert und gehasht, sodass dieselbe Datei nie
   doppelt gehalten wird. Eine Videodatei (MP4, MOV, MKV, WebM und ähnliche) geht auch: Nur ihr Ton wird behalten, als FLAC.
2. Drücke **Transkribieren**. SheetSage2 schreibt Melodie und Akkorde in das Partiturfeld. Das wird
   pro Aufnahme zwischengespeichert, sodass ein erneutes Covern desselben Songs es überspringt.
3. Korrigiere, was es falsch gehört hat.
4. Füge Text hinzu, wähle einen Stil, drücke **Cover erstellen**.

Um eine schon vorhandene Aufnahme zu covern, öffne die Aufnahmeliste und tippe einen Teil ihres Namens: Die Suche findet Aufnahmen und Korpus-Songs gleichermaßen, und Enter wählt die erste.

**Tempo**, unter der Aufnahme, bestimmt, wie schnell das Cover spielt. Es beginnt mit dem Tempo der Aufnahme, und ein
eingetipptes gilt nur für das nächste Cover: **Zurück zu … BPM** kehrt zu dem der Aufnahme zurück. Dauert die Partitur viel länger oder
kürzer als die Aufnahme, wurde das Tempo wohl falsch gelesen, und **… BPM verwenden** berichtigt es dauerhaft.

Ein Cover folgt Melodie und Akkorden des Originals, während der Stil alles andere entscheidet, und genau
das macht es zu einem Cover statt einer Kopie.

### Eine eigene Melodie aufnehmen {#recording-a-tune-of-your-own}

> [!NOTE]
> Wie gut eine Melodie erkannt wird, hängt von der Aufnahme ab, und ein Plan um sie herum kann trotzdem scheitern oder
> abschweifen: Schreibe einen neuen Plan oder nimm die Melodie erneut auf.

Im Modus **Cover** öffnet **Melodie aufnehmen** den Rekorder. Wähle unter **Eingang**, was du aufnimmst:

- **Stimme:** Singe oder summe in ein Mikrofon. **Autotune** kann den Take auf eine Tonart und Tonleiter ziehen; die
  Schaltfläche an einem Take wechselt zwischen gestimmter und roher Version, damit du hörst, was es getan hat.
- **Instrument:** Spiel die Melodie auf einem Instrument, zum Beispiel einer Gitarre über ein Audio-Interface.
  Spiele sie **Note für Note**: Die Linie, die du spielst, wird die gesungene Melodie, und angeschlagene
  Akkorde geben keine Melodie zum Singen. Wähle das Interface unter **Gerät** und unter **Kanal** die Seite,
  an der dein Instrument steckt (Eingang 1 eines Interfaces ist meist **Links**). Erhöhe **Eingangsverstärkung**
  für ein leises Instrument und halte die Anzeige aus CLIP heraus. Autotune wird nicht angeboten: Ein Instrument ist
  schon gestimmt. Yeufonic merkt sich diese Wahl in diesem Browser.

Metronom, Einzähler und Kopfhörer-Monitoring funktionieren für beide gleich. **Als Cover verwenden** behält den
Take als Aufnahme, in der Liste als **MIC** oder **INST** markiert. Transkribiere sie wie jede Aufnahme; eine
aufgenommene Melodie wird nur als Melodie transkribiert, da aus einer einzelnen Melodie geratene Akkorde in
jedem Refrain eines daraus gemachten Songs gehalten würden (eine Aufnahme, die vorher transkribiert wurde, behält ihre Akkorde, bis sie
erneut transkribiert wird). Zehn bis dreißig Sekunden Melodie sind reichlich.
**Songtext extrahieren** wird für einen Instrument-Take nicht angeboten, da er keine Wörter zum Hören hat: Nutze
**Songtext schreiben**.

**Hörst du dich verzögert?** Der Browser fügt eine kurze Verzögerung zwischen dem ein, was du singst oder spielst, und dem, was
du im Kopfhörer hörst. Hat dein Audio-Interface direktes (latenzfreies) Monitoring, nutze es
und schalte **Monitor** im Rekorder aus, sodass du dich direkt aus dem Interface hörst, und nur
einmal. Nutze kabelgebundene Kopfhörer: Bluetooth fügt eine eigene Verzögerung hinzu.

#### Zum ganzen Song erweitern {#expand-to-full-song}

Eine aufgenommene Melodie ist oft nur ein paar Takte lang. **Zum ganzen Song erweitern** lässt YuE2 einen ganzen Song
mit deiner Melodie darin planen: Der Plan steht in Tonart, Metrum und Tempo deiner Melodie, jeder Refrain (oder jede Strophe,
wenn du willst) enthält deine Melodie, und der Rest des Songs wird um sie herum geschrieben. Dann wird er
als Cover deiner Aufnahme gerendert.

- **Melodie nehmen aus:** Eine kurze Aufnahme wird ganz verwendet. Aus einer längeren wird ihr eigener Refrain (oder ihre
  Strophe) zur Melodie, wenn die Partitur ihre Teile markiert. Du kannst einen anderen Teil oder die ganze Aufnahme wählen.
- **Gesungen von:** ein Mann oder eine Frau. Deine Melodie wird um ganze Oktaven dorthin verschoben, wo diese Stimme singt,
  da die Oktave, in der die Melodie geschrieben ist, bestimmt, wer sie singt. Nennt der Stil keinen Sänger,
  wird die Stimme hinzugefügt.
- **Akkorde:** Eine Melodie allein kommt vom Transkribierer oft ohne Akkorde zurück. Yeufonic gibt ihr dann
  Akkorde aus ihren eigenen Noten, damit der Planner eine Harmonie hat, der er folgen kann. Akkorde, die du in
  die Partitur der Aufnahme schreibst, bleiben erhalten.
- **Deine Melodie** ist immer die Partitur der Aufnahme, auch wenn der Editor einen daraus gemachten Take
  zeigt.
- **Songstruktur:** wird benutzt, wenn das Textfeld leer ist. Mit Wörtern im Feld sind deren Abschnitte
  die Struktur, und sie brauchen einen **[Chorus]** (oder **[Verse]**), in dem deine Melodie stehen kann.
  Das Fenster sagt, wie lang der Song ungefähr würde.
- **Text:** Ein Summen kann ohne Wörter geplant werden. Eine auf einem Instrument gespielte Melodie braucht Wörter zum
  Singen, also schreibe sie zuerst: **Songtext schreiben** entwirft sie für dich.
  Steht im Textfeld nur der Text deiner Melodie, wählst du die Struktur trotzdem, und **Den Rest schreiben** entwirft Text für die
  anderen Teile, den du lesen und ändern kannst.
- **Stil und Einstellungen:** Am Anfang steht der Stil des Editors, und ein hier gewählter gilt nur für diesen Song. Alles
  andere ist wie auf der Cover-Seite eingestellt, etwa eine Stil-LoRA, eine aufgenommene Stimme oder Erweitert+.

### MIDI-Dateien und Cover {#midi-files-and-covers}

> [!NOTE]
> MIDI-Dateien sind dafür gedacht, unterschiedliche, oft ausgefallene Takes ursprünglicher Melodien zu erzeugen.

Neben aufgenommenen Audiodateien kannst du Standard-MIDI-Dateien (`.mid`, `.midi`) direkt in den Modus **Cover** ziehen oder hochladen.

Wenn eine MIDI-Datei hochgeladen wird:
- **Automatische Partiturtranskription:** Yeufonic analysiert Spuren und Kanäle, um die Hauptgesangsmelodie, die Begleitung und die harmonische Akkordfolge zu erkennen, transkribiert sie in ABC-Notation und lädt sie direkt in die Pianorolle. Synth-Leads oder Gesangsmelodien, die in tieferen Lagen programmiert sind, werden automatisch in eine natürliche Gesangsoktave transponiert.
- **Eingebetteter Text:** Text- oder Lyrics-Ereignisse in der MIDI-Sequenz werden ausgelesen und an den Silben der Melodie ausgerichtet.
- **Wo die Takte liegen:** Eine MIDI-Datei hat keine eigenen Taktstriche, und manche beginnen mit dem ersten Wort auf dem Schlag *vor* der Eins. Yeufonic liest Schlagzeug und Bass, um den echten Taktstrich zu finden, und setzt, wenn die Datei mit einem solchen Auftakt beginnt, die ersten Wörter in einen eigenen kurzen Takt, damit Akkorde und Taktmarken dort liegen, wo die des Songs liegen. Eine Datei ohne klares Muster aus Schlagzeug und Bass bleibt, wie sie ist.
- **Eingefügter Text:** Wörter, die du einfügst, werden auf einmal an die ganze Melodie angepasst, eine Silbe pro Note, wobei übrige Noten auf der Silbe davor gehalten werden. Zeilen enden, wo die Melodie pausiert, und beginnen, wo eine Phrase beginnt, sodass ein Abschnitt, der länger oder kürzer ist als die Überschriften im Text, den Rest nicht mehr aus dem Takt bringt. Sind die Wörter länger, als die Melodie tragen kann, werden die letzten Zeilen weggelassen.
- **Volles Probehören mit SoundFonts:** Der Player synthetisiert das MIDI-Arrangement mit **FluidSynth** und General-MIDI-SoundFonts (`.sf2`) zu hochwertigem Audio. Die Ausgabe wird auf Spitzenpegel normalisiert, damit leise mehrspurige MIDI-Aufnahmen mit voller Präsenz und Klarheit ohne Verzerrung klingen.
- **SoundFonts wählen:** In den **Einstellungen** kannst du deine bevorzugte aktive `.sf2`-SoundFont-Bank wählen (etwa *Arachno SoundFont 1.0* oder *JNS-GM 2.0*). Weitere `.sf2`-Dateien in `data/models/soundfonts/sf2/` werden automatisch erkannt.
- **Feinschliff in der Pianorolle:** Öffne die **Piano Roll**, um Noten zu prüfen oder zu ändern, zu wählen, welche Spur als Hauptgesangsmelodie dient, Lücken der Begleitung mit **Lücken füllen** zu harmonisieren oder neu eingefügten Text mit **Text zuordnen** auszurichten.

### Einen Song aus einem Korpus covern {#covering-a-song-from-a-corpus}

Die Analyse eines Korpus hat schon erledigt, was ein Cover braucht: die Partitur, die im Song gehörten Wörter und
seinen getrennten Gesang. Deshalb bietet die Liste unter deinen Aufnahmen **Aus deinen Korpora** an, nach
Korpus gefaltet, mit Tonart und Tempo jedes Songs und einem Filter für einen großen. Wähle einen Song, und er wird sofort eine
deiner Aufnahmen, mit seiner Partitur und seinem Text, und nichts läuft erneut. Die Wörter werden
unter die Abschnitte der Partitur gelegt, wie **Songtext extrahieren** sie legt, es sei denn, du hast sie im Korpus geprüft,
dann kommen sie so, wie du sie hinterlassen hast. Sie kommen ins Textfeld und ersetzen Wörter, die von
einer anderen Aufnahme stammten; Wörter, die du dort getippt oder bearbeitet hast, werden nur ersetzt, wenn du es sagst. Das Stilfeld übernimmt den
Stil, mit dem der Song im Korpus gelernt wurde, wie sein Chip unter einer daraus trainierten LoRA.

Die Datei wird verknüpft statt kopiert, wo die Festplatte es erlaubt, nimmt also keinen weiteren Platz ein, und sie bleibt,
wenn der Korpus gelöscht wird. Einige Songs sind mit *score: melody only* oder *score: first 4 min* markiert: Ihre
volle Transkription ist bei der Analyse fehlgeschlagen, was fürs Training reicht. Drücke **Transkribieren** für die
ganze Partitur mit ihren Akkorden.

**Mit einer LoRA.** Hier sind Korpus-Songs am nützlichsten: ein Song und eine LoRA aus demselben
Werk oder aus verschiedenen.
1. Öffne im Modus **Cover** die Aufnahmeliste und wähle den Song unter **Aus deinen Korpora**. Seine
   Partitur legt Melodie und Akkorde fest, und sein Text steht im Feld.
2. Wähle eine **Stil-LoRA**. Die eigene LoRA des Korpus lässt den Sänger seinen eigenen Song covern, am nächsten am
   Original. Die LoRA eines anderen Korpus covert ihn in jenem anderen Stil und mit jener Stimme.
3. Stelle die Stärken ein wie für jedes Cover: Die Aufnahme legt die Melodie schon fest, also halte **Klang**
   nahe **0.50** und erhöhe es für mehr von der Stimme und dem Klang der LoRA.
4. Das Stilfeld enthält schon den eigenen Stil des Songs, und eine LoRA zu wählen setzt ihr Triggerwort
   davor. Das behält Genre und Stimmung des Songs; ein anderer Chip oder die Tags des Filters führen ihn
   woandershin. Tempo und Tonart kommen aus der Partitur, egal was der Stil sagt.
5. Drücke **Cover erstellen**. **Variationen** rendert es dann in den anderen Interpretationen, und
   **Erneut singen** gibt eine andere Stimme über dieselbe Partitur, wie bei jedem Take.

### Einen eigenen Take covern {#covering-one-of-your-own-takes}

Auch ein Take lässt sich covern: Im Dialog **Speichern** macht **Als Aufnahme verwenden** ihn zu einer Aufnahme, so wie er klingt, mit Partitur und Text, und nichts muss neu laufen. Sie steht unter **Aus Takes** in der Aufnahmeauswahl, für ein Cover oder ein Instrumental, sofort bereit. Sing ihn in einem anderen Stil, mit einem LoRA, einer aufgenommenen Stimme oder neuem Text auf dieselbe Melodie. Take und Aufnahme teilen sich eine Datei, also kein zusätzlicher Platz, und das Löschen des einen lässt das andere bestehen. Ein Take ohne Partitur bringt keine mit: Drücke zuerst **Transkribieren**.

Umgekehrt funktioniert es genauso: Klicke in der Quellaufnahme-Leiste auf **Zur Bibliothek hinzufügen**, um jede hochgeladene Aufnahme als **Original**-Take in die Bibliothek aufzunehmen (filterbar über den Typ-Chip **Original**), oder klicke im Take-Bereich eines Cover-Takes oder in der Kopfzeile des Mastering-Racks auf **Original mastern**, um die Originalaufnahme dieses Covers direkt im Mastering-Rack zu öffnen. FLAC-Aufnahmen werden ohne zusätzlichen Speicherplatz per Hardlink eingebunden (andere Formate werden verlustfrei in FLAC umgewandelt), das Löschen des Original-Takes lässt die Quellaufnahme unangetastet, und der **Gesang**-Bus des Mastering-Racks verwendet bereits auf der Quellaufnahme getrennte Stems automatisch weiter. Original-Takes übernehmen transkribierte Partituren und Songtexte, sodass sie im Mastering-Rack, in Verfeinern, Stems, Jam, Playlists, im Artwork-Studio und bei Speichern-Exporten funktionieren.

### Karaoke-Begleitspuren (experimentell) {#karaoke-backing-tracks-experimental}

Du kannst eine Karaoke-Begleitspur auf zwei Arten erstellen:

- **Im Modus Cover:** Schalte die Schaltfläche **Karaoke-Begleitspur** ein, um mit dem Instrumental-Adapter eine Begleitung ohne Hauptgesang zu rendern, während Text und Gesangsnoten in der Pianorolle und im Visualizer vollständig erhalten bleiben. Mit **Karaoke-Melodieführung** wählst du, wie stark die ursprüngliche Gesangslinie die Begleitung führt:
  - **Bass- & Refrain-Anhebung:** bassverankerte Begleitung mit angehobener Refrain-Energie und ohne sich wiederholende Hauptmelodie-Schläge.
  - **Gleichmäßiger Bass:** gleichmäßige Bassbegleitung ohne Hauptmelodie-Schläge.
  - **Nur Akkorde:** akkordgetriebene Begleitung ohne Gesangsmelodieführung.
  - **Gleichmäßig:** durchgängig ruhige, entspannte Begleitung.
  - **Natürlich (Melodie):** überträgt die komplette Gesangsmelodie auf ein Instrument (vorhandene Instrumental-Riffs bleiben unberührt).
- **Aus extrahierten Stems:** Trenne einen fertigen Song oder ein fertiges Cover (siehe [Stems](#stems)) und klicke dann in der fertigen Stem-Zeile auf **Als Karaoke-Take**. Dadurch wird der `instruments`-Stem zu einem eigenständigen Karaoke-Take hochgestuft, wobei Liedtext, ABC-Partitur, Coverbild, Lautheitsnormalisierung, Beat-Map, zwischengespeicherte Textsynchronisation und samplegenau ausgerichteter Hilfsgesang des ursprünglichen Takes übernommen werden.
- **Filtern:** Karaoke-Takes erscheinen unter dem Filter **Karaoke** in der Bibliothek (getrennt von normalen **Song**- und **Cover**-Takes), im aktuellen Bereich und bereichsübergreifend.
- **Wellenform-Textsynchronisation (`Sync to audio`):** Klicke in der Symbolleiste des Karaoke-Visualizers, in der Songtext-Leiste der Seite **Bearbeiten** oder im Dialog **Als Karaoke-Video speichern** auf **Mit Audio synchronisieren**, um den Liedtext per Forced Alignment direkt an der Gesangswellenform auszurichten (mit Metas mehrsprachigem **MMS-FA**-Modell und **uroman** für über 1.130 Sprachen auf GPU oder CPU). Bei generativen Karaoke-Covern, deren Intro oder Bridge eine andere Länge als die Quellaufnahme hat, hält eine taktgenaue harmonische Chroma-Ausrichtung sowohl den synchronisierten Text als auch den **Hilfsgesang** exakt an der Musik verankert. Während die Synchronisation läuft, zeigt die Fortschrittsanzeige in der Kopfzeile **Text wird synchronisiert** mit Live-Fortschritt und einer **Stopp**-Schaltfläche; wurde das 1,2 GB große Modell bei der Installation übersprungen, fragt Yeufonic vor dem Herunterladen nach.
- **Mitsing-Ansicht und Hilfsgesang:** Öffne den Vollbild-Visualizer (`V`) und wähle die Szene **Karaoke**, um den synchronisierten Text zur Begleitung zu prüfen. Wenn ein Originalgesang vorhanden ist (aus einem hochgestuften Stem-Satz oder der Quellaufnahme eines Covers, einschließlich Covern, die über **Als Aufnahme verwenden** erstellt wurden), erscheint oben rechts ein Umschalter für den **Hilfsgesang**, der ihn leise als Einsatzhilfe mitspielt; fahre mit dem Mauszeiger über die Schaltfläche, um einen vertikalen Mischpult-Fader zu öffnen (Standard 33 %, Doppelklick zum Zurücksetzen).
- **Als Karaoke-Video (MP4) speichern:** Öffne bei jedem Karaoke-Take **Speichern** und wähle **Karaoke-Video**, um eine MP4-Datei mit fest eingebranntem synchronisiertem Text (mit wellenform-ausgerichteten Zeitmarken, sofern synchronisiert, und einem Ein-Klick-Hinweis **Mit Audio synchronisieren**, falls noch nicht synchronisiert), optionalem Songtitel und Countdown-Timer am Ende, 1080p- oder 720p-Auflösung sowie einem Hintergrund deiner Wahl (**Hintergrundanimation**, **Take-Coverbild**, beliebige **Visualizer**-Szene oder **Keins** für reines Schwarz) zu exportieren. Ist das Mastering-Rack des Takes aktiv, nutzt das exportierte Video den gemasterten Ton.

### Den Text extrahieren {#extracting-the-lyrics}

**Songtext extrahieren**, neben *Transkribieren*, schreibt auf, was die Aufnahme singt: Es trennt den Gesang, hört ihn an und legt die Zeilen unter die Teile der Partitur. Es wird auf Wunsch gemacht statt bei jeder Transkription, weil es ein paar Minuten dauert, wo das Transkribieren einer Partitur Sekunden braucht.

- **Wo es läuft.** Der Gesang wird getrennt und seine Wörter gehört, auf der GPU, wenn die Engine Demucs und Whisper hat, sonst auf der CPU (Einstellungen, **GPU für Stems und Songtexte verwenden**). Der Balken sagt, in welcher der beiden Phasen es ist. Whisper auf der GPU und auf der CPU schreibt für denselben Gesang nicht immer dieselben Wörter, da keins von beiden genau ist: Ein schwieriger Gesang, etwa Backgroundsänger über einer Leadstimme, kann sich um ein Fünftel seiner Wörter unterscheiden.
- **Noch einmal.** Der getrennte Gesang wird aufbewahrt, sodass das erneute Extrahieren derselben Aufnahme direkt zum Zuhören springt, was den Großteil der Wartezeit spart.
- **Die Wörter bleiben bei der Aufnahme.** Drücke **Songtext extrahieren** erneut, und sie gehen direkt zurück ins Feld, und du wirst gefragt, ob sie neu extrahiert werden sollen, was sich nach einer Änderung der Methode in den Einstellungen lohnt. Eine andere Aufnahme zu wählen übernimmt deren Wörter auf dieselbe Weise, und eine Aufnahme ohne Wörter leert die der letzten. Wörter, die du getippt oder bearbeitet hast, bleiben, es sei denn, du stimmst zu, sie zu ersetzen.
- **Eine aus einem Take gemachte Aufnahme** hat ihren genauen Text schon, daher setzt **Songtext extrahieren** diesen ins Feld.
  Danach wirst du gefragt, ob stattdessen die Aufnahme angehört werden soll, wobei manches falsch verstanden werden kann:
  Mit **Den genauen Text behalten** bleibst du beim genauen Text.
- **Online-Studio-Songtexte (LRCLIB) und Stil-Vorschlag.** Wenn **Studio-Songtexte nachschlagen (LRCLIB)** in den Einstellungen aktiviert ist, sucht Yeufonic in der Online-Datenbank LRCLIB nach Künstler, Titel und Dauer, prüft die Wörter gegen Whisper und fügt gesungene Refrains ein, die LRCLIB ausgelassen hat, sobald Whisper und Gesangspartitur sie bestätigen. Für die besten Suchergebnisse benennen Sie die Aufnahmedatei als `Künstler - Songtitel` (zum Beispiel `The Harbour Band - Glass Orchard.flac`) oder pflegen die Künstler- und Titel-Tags. Wird ein Song auf LRCLIB gefunden und ist ein Stil-Schreiber (lokales Gemma oder externes LLM) verfügbar, fragt Yeufonic nach, ob **Stil schreiben** automatisch mit dem gefundenen Künstler und Titel gestartet und das Stilfeld ausgefüllt werden soll.

Erwarte einen guten Entwurf statt einer Abschrift. Gemessen an den echten Wörtern zweier Songs lag Whisper bei **1,5 % der Wörter falsch** bei dem einen und bei **25 %** bei dem anderen, wo sich Lead- und Backgroundgesang im letzten Refrain überlagern. Es hört den ganzen Gesang: Früher übersprang es, was sein Stimmerkenner für Stille hielt, und das war bei gesungenem Gesang der größte Teil des Songs. Lies den Entwurf und korrigiere, was es falsch gehört hat, besonders wo sich Stimmen überlagern.

**Ein externes LLM zuhören lassen.** Wenn ein [externes LLM](#external-llm) dein Anbieter ist, haben die Einstellungen eine Wahl unter *Songtext aus einer Aufnahme*. Stelle sie auf **Externes LLM**, und der getrennte Gesang wird an das Modell geschickt, um die Wörter zu hören, während Whisper weiterhin bestimmt, wann jede Zeile gesungen wird.

- Es braucht ein Modell, das Audio annimmt, etwa Gemini. Bei denselben zwei Songs kam Gemini auf **1,5 % und 23 %**, die beiden liegen also nah beieinander; probiere beide bei einem Song, mit dem Whisper kämpft.
- Wenn die Antwort des Modells wie ein Songtext aussieht, werden seine Wörter verwendet, auch wo sie deutlich von denen von Whisper abweichen: Ein im Mix vergrabener Gesang ist dort, wo Whisper am meisten kämpft, und das Modell nicht.
- Wenn das Modell den Ton ablehnt, sich zurückhält (Zeilen kürzt oder auf eine Songtextseite verweist, wie ein Modell es bei einem Song tun kann, den es erkennt) oder fast nichts zurückschickt, bekommst du stattdessen die Version von Whisper.
- Die Meldung am Ende nennt, wer die Wörter gehört hat.
- Der Gesang verlässt dafür deinen Rechner; Whisper behält ihn hier.

**Bei einem Korpus-Song werden beide Versionen aufbewahrt.** Wenn beide vorhanden sind, zeigt das Prüffenster des Songs **Wörter aus** mit jeder Version und ihrer Wortzahl, standardmäßig die des externen Modells. Wähle die andere, und ihre Wörter kommen ins Feld. Beim ersten Mal, wenn eine Version gewählt wird, werden ihre Wörter entworfen, was ihre Teile mit dem externen Modell markiert; danach behält jede Version ihre eigenen Wörter, Änderungen und ihren Haken **geprüft**, sodass das Wechseln sofort geht und das Modell nicht aufruft. In den eigenen Zeilen von Whisper wird jedes Wort, das es mehr als achtmal hintereinander wiederholt hat, etwa ein gehaltenes „la“, das es hunderte Male schrieb, auf acht gekürzt.

**Gesprochene Zeilen stehen in Klammern.** Whisper schreibt Sprache genauso auf wie Gesang, daher kann ein gesprochenes Intro oder Gerede in einem Musikvideo im Text eines Covers landen. Eine gehörte Zeile, in deren Nähe die transkribierte Partitur keine gesungene Note hat, wird in Klammern gesetzt, und Wörter in Klammern werden keinen Noten zugeordnet. Prüfe sie: lösche eine gesprochene Zeile, oder nimm die Klammern von einer weg, die gesungen wurde.

### Den Stil extrahieren {#extracting-the-style}

**Stil extrahieren** neben **Songtext extrahieren** hört sich die Aufnahme an und schreibt ihren Stil ins Stilfeld: die Art der Musik, wer singt, die Instrumente, die Stimmung und das Tempo. Das geht für ein Cover und für ein Instrumental aus einer Aufnahme.

- Angehört wird auf deinem eigenen PC. Beim ersten Mal wird ein kleines Modell geladen (25 MB).
- Was nicht sicher ist, bleibt weg, und es kann sich irren. Lies den Stil also und ändere, was du möchtest. **Stil schreiben** kann daraus eine ausführlichere Beschreibung machen.
- Bevor ein Stil ersetzt wird, den du getippt hast, wirst du gefragt.
- Um den Stil für einen neuen Song zu verwenden, drücke oben im Editor **Song**: Er bleibt im Feld.

---

## Instrumentals {#instrumentals}

Der dritte Modus schreibt ein Stück ohne Gesang. Statt eines Textes nimmt er eine **Struktur**:

| Struktur | Was YuE2 bekommt | Wer entscheidet |
|---|---|---|
| YuE2 entscheiden lassen | `[instrumental]` | YuE2 wählt die Abschnitte und ihre Längen |
| Teile | `[intro] [verse] [chorus] …` | du wählst die Abschnitte, YuE2 ihre Länge |
| Zeitlich festgelegte Teile | `[intro 0:00-0:15] …` | du wählst beides |

Füge Abschnitte mit den **+**-Chips hinzu, sortiere sie mit den Pfeilen um und gib jedem eine Länge, wenn zeitlich festgelegt.
**An YuE2 gesendet:** zeigt genau, was das Modell bekommt. Der Plan schreibt die aufgeführten Abschnitte, in dieser Reihenfolge und keine anderen; wie lang jeder wird, entscheidet YuE2, die Zeiten sind also eine Orientierung, und eine sehr lange Struktur kann früher enden, wo der Planer das Meiste erreicht, was er in einem Plan schreiben kann. Die Längengrenze ist das feste Limit.

Sobald ein Instrumental einen Plan hat, listet die Struktur die Abschnitte seiner Partitur auf, zum Verschieben, Kopieren oder Entfernen. **Neue Struktur schreiben** unter der Liste gibt dir wieder die bearbeitbare Struktur, ausgehend von den Abschnitten des Takes: Ändere sie, und **Partiturplan schreiben** schreibt einen neuen Plan in einen neuen Take; der geöffnete bleibt, wie er war.

### Ein Instrumental aus einer Aufnahme {#an-instrumental-from-a-recording}

**Aus einer Aufnahme (optional)** oben im Editor nimmt eine deiner Aufnahmen, wie ein Cover. Ihre
Transkription ist die Partitur, also gibt es keinen Plan zu schreiben, und das Rendering spielt ihre Melodie und
Akkorde mit der Instrumental-LoRA.

Auch die Teile kommen aus der Partitur: einer pro Teil der Partitur, mit den Namen, die das LoRA kennt (ein *Zwischenspiel* wird zur Bridge). Ein Rendering ordnet jedem Teil der Struktur einen der Partitur zu, deshalb tritt der Baukasten hinter sie zurück.

**Den Song umstellen.** Jede Änderung schreibt die Partitur neu (das Fenster Partitur zeigt es):

- Ziehe einen Teil an eine neue Stelle oder verschiebe ihn mit den Pfeilen.
- Füge eine **Kopie** eines Teils hinter ihm ein.
- Nimm einen Teil mit dem **✕** heraus.
- **Zurücksetzen**, neben der Überschrift Struktur, macht das Umstellen rückgängig: Es erscheint, sobald ein Teil verschoben, kopiert oder entfernt wurde, und stellt die Teile so wieder her, wie der Editor sie geöffnet hat. Eine Umstellung wird nicht über die Aufnahme gespeichert; sie geht in das Cover oder Instrumental, das daraus entsteht.
- Bei einem Cover wandert der Text eines Teils mit ihm, wird mitkopiert und mit entfernt. Ein Teil ohne gesungene Noten, etwa ein Intro, hat keinen.

**Mitverfolgen.** Während der Take im Editor spielt, ist der Teil hervorgehoben, an dem er ist, und ein Doppelklick auf einen Teil springt dorthin. Die Zeiten kommen aus den Takten und dem Tempo der Partitur, denen das Rendering im ersten Teil eines Takes und bei einem vollständig gerenderten eng folgt. Ein Rendering, das deutlich vor seiner Partitur endet, hat weniger Musik gespielt, als die Partitur enthält, sodass die Liste im Lauf des Songs aus dem Takt mit dem Ton geraten kann; eine Zeile unter der Liste sagt das, und um wie viel.

**Der Text und die Länge.** Ein Cover zeigt dieselbe Liste unter seinem Text, und sein Text wird den Teilen der Reihe nach zugeordnet, also passe ihn an: Die Liste sagt, was er braucht, nachdem du Teile hinzugefügt, entfernt oder umgestellt hast. Die Liste zeigt auch die Gesamtlänge gegenüber der Längengrenze und bietet an, die Grenze anzuheben, wenn ein längerer Song abgeschnitten würde. Drücke **Instrumental erstellen**, um zu rendern.

Ein Instrumental, das du aus einer Struktur geschrieben hast, hat auch eine Partitur, und sobald es geplant ist, werden seine Abschnitte genauso aufgelistet. Der
Struktur-Baukasten ist die Vorgabe für einen noch nicht geschriebenen Plan, also weicht er der Liste. Stelle die Abschnitte um und drücke
**Diese Partitur rendern**: Die Abschnitts-Tags des Renderings folgen der bearbeiteten Partitur. Ein Take, der schon Audio hat, wird als
neuer Take daneben gerendert, egal was du geändert hast, sodass das Original sein eigenes behält. **Einen neuen Plan schreiben** (unter der Partitur) verlangt weiterhin
eine andere Melodie aus der Struktur, mit der der Take geschrieben wurde.

**Ein Song mit Gesang geht auch.** Seine Partitur hat die gesungene Melodie in der Gesangsstimme, die
gesungen herauskäme, also wird die Melodie einem Instrument gegeben: Wo kein Instrument spielt, wandern die gesungenen Noten
zu einem, und die Gesangsstimme behält nur ihre Akkorde. Der Editor sagt es unter der Aufnahme. Für einen Song
ist das meist die bessere Wahl: Ohne seine Stimme übersieht der Transkribierer oft den
Unterschied zwischen Strophe und Refrain und hört den ganzen Song als eine Akkordschleife. Die LoRA
arrangiert ihn als Instrumental, also rechne mit eigenen Stimmen, etwa zusätzlicher Gitarre.

Wähle **Keine Aufnahme: einen Partiturplan schreiben** in der Liste, um zum Schreiben eines Plans zurückzukehren.

### Wenn ein Instrumental singt {#when-an-instrumental-sings}

Gelegentlich setzt das Modell eine Stimme in ein Instrumental. Das ist ein Fehler des Modells, keine Einstellung,
die du falsch gemacht hast. Setzt der Plan vor dem Rendern Noten in die Gesangsstimme, bietet ein Dialog einen neuen
Plan, einen neuen Seed oder trotzdem zu rendern an. Ein fertiger Take wird nicht auf Gesang geprüft: Hör ihn dir an.

### Ein Instrumental aus der Partitur eines Songs {#an-instrumental-from-a-song-s-score}

**Ein Instrumental machen**, unter der Partitur eines Songs oder Covers auf der Partitur-Seite des Editors (neben **Diese Partitur rendern**
bei einem Song), macht dieselbe
Partitur als Instrumental, in einem neuen Take: Das Original bleibt, wie es war. Die gesungene Melodie wandert
zu einem Instrument, statt der Wörter werden nur die Abschnitts-Tags der Partitur an das Modell geschickt, die
Instrumental-LoRA wird benutzt, und der Stil verliert die Tags, die eine Stimme beschreiben („soft male vocal“).
So bekommt man „diese Melodie, ohne Gesang“. Die Gesangsstimme der Partitur eines Songs von Hand zu leeren
reicht nicht: Das Rendering eines Songs singt trotzdem die Wörter, die es bekommt.

---

## Jam {#jam}

Jam ist dafür da, andere Takes eines Songs auszuprobieren, den du schon hast, ohne die Musik anzuhalten: Klang,
Stimmung, Tempo oder Stimme ändern, einen kurzen Durchgang erzeugen, hören und gleich den nächsten.

![Jam: der Seed und drei Durchgänge in der Roll History, der zweite die Basis, auf der der nächste Roll aufbaut](../guide-images/de-DE/jam.webp)

**Öffnen.** Drücke **Jam** im Take-Bereich oder **J**, wenn ein Take gewählt ist oder spielt. Dieser Take ist der
**Seed**: Er steht oben im **Roll-Verlauf** und beginnt zu spielen. Öffnest du Jam wieder auf demselben Take, geht es
dort weiter, wo du aufgehört hast. **Neue Jam** kehrt zum Klang des Seeds zurück und löscht die Durchgänge.

**Die Regler.**

- **Klang & Elemente** sind die Wörter, die den Klang beschreiben: Genres, Instrumente, Produktion und Rhythmus.
  Klicke einen Chip an, um ihn hinzuzufügen oder zu entfernen, oder tippe dein eigenes ins Suchfeld. Zieh die vier
  Balken an einem Element, um festzulegen, wie stark es zählt, von Dezent bis Führend. **Einen Stil wählen…** nimmt die Elemente aus einem im Editor gespeicherten oder einem integrierten Stil. Die **Stil-LoRA**-Auswahl ist
  die des Editors, mit ihren Stärken für Klang und Partitur, und eine aus einem Korpus trainierte LoRA zeigt die
  Songs, die sie gelernt hat: Ein Klick übernimmt den Klang dieses Songs. Beides ändert das Tempo nicht: Ein Durchgang behält das des Seeds. Die Instrumente stehen in Gruppen wie Synths, Streicher und Blech: Klicke auf eine, um sie zu öffnen.
- **Stimmung** ist die Fläche von Dunkel bis Hell und von Ruhig bis Energisch. Je weiter der Punkt von der Mitte
  entfernt ist, desto mehr Wörter für Stimmung, Dynamik und Vortrag kommen in den Stil, desto mehr wird vermieden und
  desto fester hält sich das Modell daran.
- **Tempo** in Schlägen pro Minute, von 40 bis 240. Eine Jam beginnt beim Tempo des Seeds.
- **Gesang**: Instrumental, Weiblich, Männlich oder eine deiner aufgenommenen Stimmen, mit bis zu drei Klangwörtern sowie einem **Eigenes**-Auswahlmenü für das Stimmtimbre (48 Timbres, standardmäßig **Keins** und gemerkt, an den Anfang des gesendeten Stils gesetzt) und einer **Songtext**-Schaltfläche direkt daneben. Die Stimme des Seeds singt in der Oktave des Seeds. Bei der anderen Stimme wandert die gesungene Melodie um ganze Oktaven, wenn sie außerhalb ihres Umfangs liegt (Akkorde, Begleitung und Text bleiben an ihrem Platz, und Hinweise wie `[male]`/`[female]` im Songtext behalten Vorrang). Ein Klick auf **Songtext** öffnet den vollständigen Songtext-Editor als Popup (mit Abschnitts-Tags, Wortanzahl und **Auf Seed zurücksetzen**), sodass du Wörter für den nächsten Roll manuell anpassen kannst, ohne Jam zu verlassen oder den Seed in deiner Bibliothek zu verändern. Kleine Zeilen- oder Wortänderungen, die zum vorhandenen Rhythmus passen, behalten bei **Roll** die Melodie bei, während vollständige Umschreibungen bei einem gesperrten **Roll** zu verstümmeltem Gesang führen können und möglicherweise **Plan & Roll** erfordern (was eine freiere Melodievariante des Seeds schreibt; oder starte stattdessen einen neuen Take im Haupteditor). Jeder Durchgang behält seinen eigenen Songtext: Das Anklicken oder Abspielen einer Karte im Roll-Verlauf stellt den Text dieses Durchgangs wieder her, und **Ganzer Song** verwendet den Text des Durchgangs, den du übernimmst. Du kannst auch bei einem instrumentalen Seed auf **Songtext** klicken, um Wörter einzutippen, eine Stimme zu wählen und einen Gesangsdurchgang zu rollen. Wenn eine aufgenommene Stimme gewählt ist, öffnet **Stimm-Einstellungen** direkt unter *Klang:* alle dreizehn Stimm-Einstellungen (einschließlich **Ausklang-Gate**, **Erkennung** und **Tonhöhen-Untergrenze**) für die Jam, mit **Auf Standard zurücksetzen** in derselben Kopfzeile.
- **Gefühl** (einklappbar) verfeinert, was die Fläche offen lässt. **Tonart** verschiebt Melodie und Akkorde in eine andere Tonart; **Beginnen bei** lässt einen kurzen Durchgang bei einem Abschnitt wie dem Refrain statt am Anfang beginnen; **Spielweise** und **Stiltreue** ersetzen die Wahl der Fläche, wie locker gespielt wird und wie fest der Stil gilt; **Ausarbeitung** steht standardmäßig auf *Ausgefeilt (32 Schritte)* (mit *Entwurf (24 Schritte)* optional für schnellere Skizzen); **Akkorde** bestimmt, wie abenteuerlich die Akkorde eines neuen Plans sind, für Plan & Roll. **Gleicher Seed** (standardmäßig an) macht den nächsten Durchgang mit dem Seed seiner Basis, sodass er sich nur durch deine Änderungen unterscheidet. **Auf Standard zurücksetzen** stellt die ganze Karte zurück. Du kannst außerdem die senkrechten Trennlinien zwischen den drei Bereichen von Jam ziehen, um sie breiter oder schmaler zu machen (Doppelklick zum Zurücksetzen).

Unter den Reglern zeigt **Gesendeter Stil** den Stil, den ein Roll sendet, und was er vermeidet.

**Rollen.** **Roll** erzeugt den nächsten Durchgang. Er behält Melodie und Akkorde des Durchgangs, auf dem er aufbaut,
und rendert sie mit deinen Einstellungen: derselbe Song mit anderem Klang. Ein Durchgang ist ein kurzer Ausschnitt;
wie lang, steht unter **Länge eines Jam-Durchgangs** in den Einstellungen, unter Audio, Takes & Stems. Der laufende
Durchgang wiederholt sich, während der nächste entsteht, und der neue wird eingeblendet, sobald er fertig ist. Die Zahl
auf **Roll** zeigt, wie viel du geändert hast. Gespielt wird die Melodie, die du im Seed hörst: Eine Änderung an seiner Partitur, die du nicht gerendert hast, bleibt außen vor.

**Plan & Roll** schreibt zuerst einen neuen Plan aus dem Text des Seeds: neue Akkorde, neuer Groove, neue Struktur.
Nimm es, wenn sich mehr als der Klang ändern soll, etwa ein anderes Genre oder ein anderes Gefühl. Es dauert länger als
**Roll** und kann den Song stark verändern. Der nächste **Roll** behält Melodie und Akkorde wieder.

**Auf einem Durchgang aufbauen.** Klicke eine Karte im Roll-Verlauf an oder spiele sie ab, um sie zur **Basis** zu machen; ein neuer Durchgang wird zur Basis, sobald er eingeblendet wird. Ihre
Einstellungen kommen zurück in die Regler, und der nächste Roll baut auf ihr auf. Die Karte zeigt **Basis**, und der
Player und der Fuß des Fensters sagen, auf welchem Durchgang du aufbaust. Jeder neue Durchgang nennt den, aus dem er
kommt, und zeigt, was sich geändert hat. Die **Leertaste** spielt die Basis ab oder hält sie an. Der Stern an einem Durchgang markiert ihn als gelungen, damit er unter vielen leicht zu finden ist; er gilt nur in der Jam, nicht als Stern der Bibliothek. **Sync** in der Kopfzeile des **Roll-Verlaufs** dekodiert den Seed und alle fertigen Durchläufe vorab, sodass ein Klick auf **Abspielen** einer Karte — oder **Zurück / Weiter** in der Playerleiste (**Umschalt+Links / Umschalt+Rechts**) — sofort an genau derselben Wiedergabestelle umschaltet, genau wie bei **Vergleichen**. Du kannst **Sync** auch mit der **A–B**-Schleife des Players kombinieren, um einen einzelnen Abschnitt (wie Strophe oder Refrain) zwischen Durchläufen zu vergleichen.

**Einen behalten.** Durchgänge liegen außerhalb deiner Bereiche. **Ganzer Song** auf einem Durchgang rendert den
ganzen Song mit dessen Einstellungen als neuen Take in dem Bereich, aus dem die Jam geöffnet wurde; vorher wird nachgefragt, und der Name des neuen Takes lässt sich gleich ändern. Der Schalter **Kurzschleife** / **Ganzer Song** oben lässt **Roll** ganze Songs statt Durchgängen
rendern. **Löschen** entfernt einen Durchgang endgültig. Durchgänge bleiben, bis du sie löschst, auch wenn die Jam
geschlossen ist: Einstellungen → Speicher führt sie als **Jam-Durchgänge** und kann alle leeren.

**Vom Durchgang zum ganzen Song.** **Ganzer Song** beginnt wie der Durchgang und führt ihn weiter, der Anfang ist also der, den du gehört hast. Der Klang wird trotzdem mit Blick auf den ganzen Song geformt, daher kann sich der Mix ein wenig verschieben, und alles nach dem Durchgang ist neu: Ein Effekt oder ein Instrument, das dir dort gefiel, setzt sich vielleicht nicht fort. Anders ist es bei einem Durchgang mit **Beginnen bei**: Sein ganzer Song fängt am Anfang der Partitur an und wird neu gespielt. Längere Durchgänge (etwa 60s oder 90s) lassen dich mehr vom Song hören, bevor du dich entscheidest.

**Wiedergabe und Standardeinstellungen.** Jam nutzt den dauerhaften Player am unteren Bildschirmrand mit — das Öffnen oder Schließen von Jam unterbricht die Wiedergabe nie. **Gleicher Seed** ist standardmäßig aktiviert. Ein Klick auf den pulsierenden Titel-Link unten links bringt dich von überall direkt zum aktuell spielenden Take oder zurück zu der Jam-Seite, auf der der spielende Durchgang erstellt wurde.

**Neue Seeds, Sync und neue Wörter.** Der Würfel neben **Roll** rollt einmal mit einem neuen Seed und behält alle Einstellungen: Der Durchgang zeigt **Neuer Seed**, und der Tooltip jeder Karte nennt ihren Seed. **Sync** ist standardmäßig an, sobald es zwei Spuren zum Wechseln gibt; schaltest du es aus, bleibt es aus. **Songtext schreiben** im **Songtext**-Fenster entwirft einen ganz neuen Text, wie im Editor. **Roll** legt neue Wörter auf die Melodie, die es behält, und sie passen vielleicht nicht: Kommen sie verstümmelt heraus, rolle sie mit **Plan & Roll**, das eine Melodie für sie schreibt. Das Fenster weist darauf hin.

**Ein Durchgang im Editor.** **Editor** an einem Durchgang öffnet den Editor darauf, mit allen Einstellungen wie beim Durchgang, seiner Partitur und der Längenbegrenzung aus den Einstellungen, damit du vor dem Erstellen eines Takes ändern kannst, was du willst. Sein Hauptknopf ist **Diese Partitur rendern** und behält Melodie und Akkorde des Durchgangs wie **Ganzer Song**; **Einen neuen Plan schreiben** auf der Partitur-Seite schreibt einen anderen Song. Was du dort machst, ist ein neuer Take im Bereich der Jam; der Durchgang bleibt unverändert im Rollverlauf, und das Schließen des Editors, ob mit oder ohne Take, führt zurück zur Jam, wie du sie verlassen hast. In der Jam eines Covers haben die Durchgänge kein **Editor**: Sie sind Songs seiner Melodie, keine Cover.

**Tasten:** **Leertaste** spielt oder hält an, **Links / Rechts** springt 5 Sekunden, **Umschalt+Links / Umschalt+Rechts** wechselt zwischen Durchgängen im Roll-Verlauf, **Hoch / Runter** regelt die Lautstärke, **M** öffnet oder schließt das Mastering-Rack, **F** schaltet den Vollbildmodus um, **V** öffnet oder schließt den Visualizer, **L** öffnet die Protokolle, **?** zeigt die Tastenkürzel und **Esc** schließt zuerst offene Overlays und dann Jam. Ist **Sync** aktiviert, springen **0** direkt zum Seed und **1–9** direkt zu Durchgang #1–#9. Die Schaltfläche **Lyrics** in der Zeile **Vocals** öffnet den Texteditor für den nächsten Durchgang (kleine Anpassungen, die zum Metrum passen, behalten die Melodie bei **Roll**; komplette Textänderungen können bei einem gesperrten **Roll** zu unverständlichem Gesang führen und erfordern oft **Plan & Roll**, wodurch eine deutlich freiere Melodievariante des Seeds entsteht). Bei mehr als neun Durchgängen springen **Umschalt+0** bis **Umschalt+9** zu Durchgang #10 bis #19.

---

## Stimmen {#voices}

Die Chips **Gesang** legen Geschlecht und Charakter des Sängers fest, indem sie in den Stil schreiben, für den ganzen Song.

Für ein Duett, oder einen Sänger für die Strophen und einen anderen für den Refrain, setze Stimmanweisungen in den Text und hake
**Stimmen folgen den Hinweisen** an: siehe [Der Text](#the-words) unter „Einen Song aus einem Prompt schreiben“. Es funktioniert auch für den Text
eines Covers.

## Korpora und eine LoRA trainieren {#corpora-and-training-a-lora}

Ein **Korpus** ist ein Ordner mit Songs, vorbereitet als Trainingsset für eine Stil-LoRA: typischerweise ein
Künstler, ein Genre oder einige ähnliche Künstler.
Öffne **Korpora** im Menü. Es ist standardmäßig an; `TRAINING_ENABLED=0` für die App oder eine
Engine, die mit `WITH_TRAINER=0` gebaut wurde, nimmt es heraus.

**Ohne Training.** Mit der yue2.cpp-Engine oder bei ausgeschaltetem Training listet **Korpora** stattdessen die installierten Stil-LoRAs: Importiere ein geteiltes, sieh dir die gelernten Stile jedes LoRAs an (**In einem neuen Song verwenden**, **Als Stil speichern**), lade eines zum Teilen herunter oder lösche es.

**LoRAs auf der Seite.** Jedes installierte Stil-LoRA ist aufgeführt, in zwei Abschnitten: deine (hier trainiert oder mit **LoRA importieren** hinzugefügt) und die von anderen (mit dem Starter Pack installiert oder von Hand in den LoRA-Ordner gelegt). Mit Training stehen deine neben den Korpora, und ein hier trainiertes öffnet sich über sein Korpus. Die Seite eines LoRAs listet seine gelernten Stile, mit **LoRA herunterladen** und **LoRA löschen**.

**Was das Training braucht.** Es ist das Anspruchsvollste, was die App tut:

- **Das Modell in voller Qualität (BF16)**, das empfohlene, braucht mindestens etwa 12,5 GB GPU-Speicher (bei einem Schnitt von 3½ Minuten; ein längerer Schnitt braucht mehr), das meiste davon, während es die Songs vorbereitet. Eine 16-GB-Karte ist also das praktische Minimum, dazu 32 GB Arbeitsspeicher: ComfyUI legt die vollen YuE2-Gewichte und die Datensatz-Caches im Hauptspeicher ab (unter WSL2 setze `memory=32GB` in `.wslconfig`).
- **Das speichersparende Modell (INT8)** lässt eine 8-GB-Karte trainieren.
- **Eine Karte, die nicht trainieren kann,** kann trotzdem anderswo trainierte LoRAs verwenden (**Ein LoRA installieren**).
- Das Trainingsfenster warnt, wenn weniger GPU- oder Arbeitsspeicher frei ist, also schließe vorher alles andere, das die GPU benutzt.

**Die Schritte:**

1. **Neues Korpus.** Gib ihm einen Namen und ein **Triggerwort**, sag, ob die Stimme männlich oder weiblich ist (**keine** für Songs ohne Gesang: siehe unten), beschreibe den Klang, den alle Songs teilen, und öffne den Ordner mit den Songs. Bestätige, dass du darauf trainieren darfst, und drücke dann **Ordner einlesen**. Der Ordner wird nur gelesen.

   **Ein Korpus ohne Gesang.** Wähle **keine** für **Stimme**, wenn die Songs instrumental sind, etwa Dance und elektronische Musik:

   - Die App trennt keinen Gesang und hört nicht auf Wörter, sodass nichts Wörter über Synthesizer erfindet.
   - Der Songtext jedes Songs sind die Teil-Tags aus seiner Partitur (oder `[instrumental]`, wenn sie keine hat), die Beschreibung lässt den Gesangsteil weg, und es gibt keine Songtextprüfung: Das Feld **Teile** kann bearbeitet werden, und eine Änderung bleibt.
   - Der Klang jedes Songs wird vom lokalen Modell beschrieben, wenn es installiert ist, da das externe nur einen Titel hätte.
   - Ein so trainiertes LoRA kann Noten in die Gesangsstimme eines Plans schreiben, was ein Rendering singen oder summen lässt; die Warnung „kann singen“ eines Plans zeigt es.
   - Die Stimme eines schon analysierten Korpus zu ändern, ändert seinen Songtext passend.
2. **Die Songs auswählen.** Wähle alle ab, die du weglassen willst.
   - Wenn ein Song vorbereitet wird, bewahrt die App eine eigene Kopie der vollen Aufnahme in ihrem internen Korpusspeicher auf, sodass ein Korpus intakt bleibt, auch wenn sein Quellordner später geleert oder verschoben wird.
   - Eine Aufnahme über 25 Minuten wird weggelassen, da sie höchstwahrscheinlich ein ganzes Album oder Konzert in einer Datei ist. Liegt ein `.cue`-Blatt daneben, zerlegt **In Tracks teilen** sie in ihre Songs, die ihren Platz im Korpus einnehmen. Die Tracks kommen in den eigenen Ordner der App; deiner wird nicht verändert.
   - Songs, die länger sind als die GPU-Grenze des Trainers, etwa 15-minütige Tracks, werden beim Export sicher an einer musikalischen Teilgrenze geschnitten und ausgeblendet.
3. **Analysieren.** Der Gesang jedes Songs wird getrennt, Tonart, Tempo und Teile werden bestimmt, und sein Songtext wird entworfen, nach Teilen getaggt.
   - Mit einem externen LLM in den Einstellungen werden die Teile aus den gehörten Wörtern markiert: Refrains daran, dass ihre Wörter wiederkehren, neue Teile an den Pausen. Nur die Zeilen und ihre Zeiten werden gesendet, und die Wörter und ihre Reihenfolge werden nie verändert. Ohne eins, oder wenn seine Antwort nicht jede Zeile enthält, kommen die Tags aus der Musikanalyse.
   - **Neu entwerfen**, neben Speichern in der Prüfung eines Songs, markiert die Teile auf dieselbe Weise neu, ohne den Song erneut anzuhören, für einen früher entworfenen Song, und ersetzt, was im Feld steht.
   - Eine Zeile unter den Schaltflächen sagt, was läuft, und eine laufende Analyse erscheint in der Job-Karte und Warteschlange des Hauptbildschirms. **Stopp** beendet sie. Fertige Schritte bleiben erhalten, sodass **Analysieren** dort weitermacht, wo es aufgehört hat.
   - **Neu analysieren.** Sind alle Songs analysiert, zeigt die Schaltfläche **Analysiert ✓**. Ein Klick fragt, ob du die Stilvorschläge aller Songs mit den neuesten Prompts und LLM-Einstellungen neu analysieren willst (praktisch nach dem Umbenennen eines Korpus oder einem Anbieterwechsel). Umschalt-Klick auf **Analysiert ✓** bietet eine vollständige Neuanalyse von Grund auf (Stem-Trennung, Tonart, Tempo, Transkription und Stile erneut). Einzelne Songs können auch mit **Neu analysieren** in ihrer Prüfung neu gestylt werden.
4. **Prüfen.** Öffne einen Song, um seinen Songtext zu prüfen und **geprüft** anzuhaken, und um seinen Klang zu beschreiben, wo er sich vom Rest unterscheidet. Die Stilbeschreibung zeigt, was der Trainer lesen wird.
   - **Der Stilvorschlag** ist der Stil, den die Analyse im Song gehört hat: Genre, Ära, Instrumente und Stimmung. Darunter öffnet **In einem neuen Song verwenden** + Song mit diesem Stil im Stilfeld, und **Als Stil speichern** behält ihn in der Stilliste (unter den gespeicherten Stilen) unter einem Namen, den du vergibst, für jeden Song und jedes Cover. Ein Korpus aus einem einzigen Song ist so ein Weg, den Stil eines Stücks zu bekommen, das dir gefällt.
5. **Trainingsset exportieren.** Schreibt Audio, Songtext und Beschreibung für jeden Song. Eine Zeile unter den Schaltflächen zeigt, wie weit es ist.
   - Der Trainer nimmt nur so viel von einem Song, wie die App aus dem freien Speicher deiner Grafikkarte berechnet (etwa 5½ Minuten bei einer 16-GB-Karte; das Protokollfenster sagt, was gewählt wurde).
   - Ein längerer Song wird am Ende seines letzten Teils innerhalb davon geschnitten, ausgeblendet und behält nur die noch gesungenen Wörter. Seine Zeile sagt „erste 3:12 trainiert“.
   - Läuft dem Training der Speicher aus, setze die Umgebungseinstellung `TRAIN_MAX_MINUTES` auf eine kleinere Zahl, etwa 3.5: siehe die README.
6. **Ein LoRA trainieren.** Das dauert lange, und die GPU steht der App erst wieder zur Verfügung, wenn es fertig ist.
   - Der Fortschritt erscheint unter den Schaltflächen und auf dem Hauptbildschirm, wo du es stoppen kannst, und das Abzeichen des Korpus oben auf der Seite pulsiert, während es trainiert.
   - Erneutes Training behält das LoRA aus dem letzten Lauf unter einem datierten Namen in **Vorherige Läufe** oder löscht es, wie du wählst.

### Ein Lauf, der früh endet {#a-run-that-ends-early}

Ein Lauf kann vor seinem letzten Schritt enden: **Stopp**, ein Absturz oder die GPU, der der Speicher ausgeht. Die Zeile unter den Schaltflächen sagt dann, wann und warum, und nach welchem Schritt. Der Großteil der Arbeit ist meist noch da: Unterwegs speichert der Trainer alle 50 Schritte einen Checkpoint und behält eine Kopie des bisher besten nach seinem Planer-Verlust.

- **Mit dem Gespeicherten abschließen** macht aus diesen Dateien, was ein fertiger Lauf macht: Die beste Kopie, oder sonst der letzte Checkpoint, wird zum LoRA unter dem Namen des Korpus, mit seinem Triggerwort, und die Checkpoints klappen in der Liste der Stil-LoRAs darunter zusammen. Es dauert Sekunden und keine GPU-Zeit.
- Die letzten Schritte eines Laufs verändern das LoRA am wenigsten, daher ist eines, das so abgeschlossen wurde, meist nah an einem vollständigen Lauf; **Checkpoints** rendert einen Song einmal auf jedem Schritt, wenn du nach Gehör vergleichen willst.
- Um stattdessen den ganzen Lauf neu zu trainieren, drücke **Ein LoRA trainieren**.

### Alles ausführen {#run-all}

**Alles ausführen**, neben den dreien, führt Analysieren, Exportieren und Trainieren nacheinander aus, für ein Korpus, auf das du lieber nicht wartest: Ein großes braucht Stunden zum Analysieren. Es fragt zuerst, was mit einem früheren LoRA geschehen soll, und macht dann bei geschlossener Seite weiter.

- Es analysiert nur, was es noch braucht. Ein Song, dessen Analyse scheitert, wird aus dem Trainingsset gelassen und unter den Schaltflächen genannt, und ungeprüfte Songtexte werden wie entworfen verwendet.
- Es wartet auf alles, was die Engine schon benutzt, bevor es trainiert.
- **Stopp** beendet es, wo es ist, und behält, was fertig ist; beim Exportieren gestoppt, macht es das Trainingsset noch fertig.
- Ein Neustart der App beendet es, und **Alles ausführen** erneut macht weiter.

### Wenn der GPU-Speicher ausgeht {#running-out-of-gpu-memory}

Ein Auftrag, dem der GPU-Speicher ausgeht, sagt es, mit Vorschlägen: Schließe andere Programme, die die GPU benutzen,
senke die Längengrenze oder lass beim Training die längsten Songs weg. Stürzt die Engine ab und
startet neu, ist der Auftrag, den sie ausführte, verloren, und das sagt er auch.

### Die trainierte LoRA {#the-trained-lora}

Wenn das Training fertig ist, erscheint das LoRA mit seinem Triggerwort in der Liste **Stil-LoRA**.

- **Seine Songs.** Wählst du es, erscheint unter dem Stilfeld ein Chip für jeden Song, aus dem es gelernt hat, und ein Klick auf einen setzt den Stil dieses Songs ins Feld. Ab einem Dutzend Songs grenzen ein Filterfeld und eine Reihe der Tags, die im Korpus wiederkehren (seine Genres, Stimmungen und Instrumente), sie ein; klicke zwei Tags an, um Songs mit beiden zu finden. Die Liste zeigt ihr erstes Dutzend bis **Alle anzeigen**.
- **Startstärken:** siehe **Planer und Klang ausbalancieren** unten.
- **Teilen:** Drücke **LoRA herunterladen** auf der Seite des Korpus oder **Herunterladen** unter der Auswahl; siehe **Ein LoRA teilen** unten.
- **Ein LoRA von jemand anderem:** Drücke **LoRA importieren** neben **Neues Korpus** und wähle seine ZIP.
- **Ein anderswo aus dem exportierten Set trainiertes LoRA:** Drücke **Ein LoRA installieren** und wähle die Datei. Es wird mit dem Triggerwort dieses Korpus zur Liste der Stil-LoRAs hinzugefügt.

**Einen Korpus löschen** entfernt die Kopien der App von seinen Songs, die getrennten Gesänge, die Texte und
die Partituren. Der Ordner, auf den du ihn gerichtet hast, und jede daraus gemachte LoRA bleiben unberührt.

---

## Urheberrecht und Einwilligung {#copyright-and-consent}

Womit du trainierst und was du mit dem Ergebnis machst, liegt in deiner Verantwortung nach dem Recht deines
Wohnorts. Die App bittet dich, es zu erklären, und prüft es nicht: Einen Korpus anzulegen verlangt, dass du bestätigst,
das Recht zu haben, mit diesen Aufnahmen zu trainieren.

Zwei Tatsachen sind gut zu wissen:

- Die YuE2-Gewichte stehen unter **CC BY-NC 4.0** — nicht kommerzielle Nutzung, egal was du daraus trainierst.
- Privat mit einem Korpus zu trainieren und die LoRA oder ihre Ausgabe zu veröffentlichen sind verschiedene Handlungen. Die zweite
  ist die, die meist eine Erlaubnis braucht: von dem, der die Rechte an den Aufnahmen hält, und bei
  einer erkennbaren Stimme vom Sänger.

LoRAs, die du nicht selbst trainiert hast, haben ihre eigenen Lizenzen: Lies sie auf der Seite, von der jede stammt
(siehe **Wo man Stil-LoRAs findet** unter Stil-LoRAs).

## Stil-LoRAs {#style-loras}

Eine LoRA ist eine kleine Datei, die das Modell zu einem Klang hinneigen lässt. Leg eine in `models/loras/` und drücke
**Neu einlesen** unter der Auswahl, oder nutze **Installieren**, und sie erscheint in der Liste **Stil-LoRA**.

Eine Stil-LoRA kann zwei Hälften enthalten, und die Auswahl zeigt, welche eine Datei enthält:

- **Planer** formt, was gespielt wird — den Partiturplan (Form, Harmonie, Phrasierung) und dann die Musik,
  die das Rendering aus dieser Partitur schreibt. Er wirkt in beiden Schritten.
- **Klang** formt das Audio — Klangfarbe und Produktion.

Eine Stärke, die die Datei nicht nutzen kann, ist ausgegraut, und eine Datei, die diese Engine gar nicht laden kann, wird als
solche benannt, statt still in einem Rendering zu scheitern.

### Wo man Stil-LoRAs findet {#where-to-find-style-loras}

Am schnellsten bei der Installation: Hake **Stil-LoRAs** auf der Komponentenseite des Installers an (oder führe mit Docker
`sh scripts/fetch-models.sh --loras` aus; unter Linux wähle Stil-LoRAs in `yeufonic setup` oder führe `yeufonic setup --loras` aus). Das holt 41 Stil-LoRAs ihrer Autoren, 4,2 GB insgesamt, jede mit einer
Beschreibung, die ihr Triggerwort und empfohlene Stärken nennt: die Sets unten, zwei von atomtanstudio (Dream Pop
und Old-School-Hip-Hop) und sechzehn Konzept-Regler von ntc-ai, die nur die Partitur formen (Klang tut nichts,
und sie brauchen kein Triggerwort). Sie sind unverändert gesammelt in
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), dessen README jeden Autor nennt
und auf die Seite verlinkt, von der die LoRA stammt. Eine LoRA, die schon unter demselben Namen in deinem Ordner liegt, bleibt, wie sie ist.

Auf Hugging Face gibt es mehr. Dies sind die dort gesammelten Sets, jedes auf der eigenen Seite seines Autors:

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), eine einzelne LoRA nur mit einer Klang-Hälfte
- [Arabische Instrumentalmusik](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) und [arabischer Maqam-Rock](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora); ihre Planner- und Klang-Hälften, für `audio.cpp` als zwei Dateien veröffentlicht, sind zu je einer Datei zusammengeführt

Um eine hinzuzufügen, lade ihre `.safetensors`-Datei vom Reiter **Files** des Repositorys herunter, leg sie in `models/loras/`
und drücke **Neu einlesen**, oder drücke **Installieren** und wähle die Datei. Die Seite des Repositorys nennt das
Triggerwort und die empfohlenen Stärken jeder LoRA: Schreib sie in eine `.txt` neben die Datei (siehe **Beschreibungen** unten), und
die Auswahl zeigt sie und setzt das Triggerwort für dich an den Anfang des Stils. Eine LoRA von anderswo
ist womöglich in einem Format gespeichert, das diese Engine nicht laden kann: Die Auswahl benennt sie als solche, und sie richtet keinen Schaden an.

Für `audio.cpp` veröffentlichte LoRAs kommen als zwei `.safetensors`-Dateien, die Hälften für den Planner (`-ar`) und den Sound (`-nar`): wähle beide zusammen unter **Installieren** (oder nacheinander, oder ein Zip mit beiden), und sie werden in ein LoRA umgewandelt und zusammengeführt. **Korpora → LoRA über URL importieren** nimmt einen Hugging-Face-Repository-Link oder eine direkte `.safetensors`- oder `.zip`-Adresse und lädt, wandelt und führt sie für dich zusammen.

Jede LoRA trägt die Lizenz ihres Autors, die diese Sets als CC BY-NC 4.0 angeben: persönliche und nicht kommerzielle
Nutzung, wie die eigenen Gewichte von YuE2. Lies die Lizenz auf der Seite einer LoRA, bevor du sie benutzt oder teilst, was sie
erzeugt.

### Planner und Klang ausbalancieren {#balancing-planner-and-sound}

- **Einheitliche Korpora:** Eine LoRA, die auf einem einzigen Album oder einem einheitlichen akustischen Klang trainiert wurde (z. B. Folk-Rock der 1960er), verträgt höhere Stärken, typischerweise um **Planner ~0.85 / Klang ~0.80**.
- **Vielfältige Korpora:** Umfasst der Trainingskorpus mehrere Genres, Produktionsstile oder Epochen (z. B. akustischer Folk, Rock und Synth-Pop), können hohe Klang-Gewichte akustische Konflikte erzeugen. Bis etwa **Planner 0.70 / Klang 0.70** bleibt das Audio sauber, während die melodische Phrasierung und der Gesangscharakter des Künstlers erhalten bleiben.
- **Cover:** Deine Aufnahme legt die Melodie fest, also hat die LoRA weniger zu formen und die Klang-Hälfte wird stärker gefordert. Halte Klang nahe **0.50**.
- **Planvielfalt:** Mit einer aus einem Korpus trainierten LoRA ergibt **Ruhig** oder **Normal** das erkennbarste Ergebnis. **Ruhig** kann sich mit einer Stil-LoRA und einem kurzen Stil in Schleifen verfangen, und der Plan läuft dann
  minutenlang mit langen wiederholten Intros oder ohne Gesang. Beschreibe den Stil genauer (Genre, Instrumente und Gefühl) oder nutze **Normal**. Ein solcher Plan, oder einer, der viel länger ist als ein Song, wird noch einmal
  mit einem neuen Seed geschrieben, und der Take scheitert mit einem Rat, wenn der zweite genauso ausfällt.
- **Einen guten Take finden:** Der Charakter der LoRA hängt so sehr vom Wurf ab wie von den Stärken.
  Zwischen etwa 0.3 und 0.6 verändert **Klang** die Stimme wenig, also muss man es nicht hochdrehen.
  **Planer** verändert die Darbietung selbst, nicht nur die Stimme, also kann ein Wert, der zu einem Song passt,
  für einen anderen der schwächste sein. Behandle ihn wie den Seed: Probiere ein paar (etwa 0.6, 0.8 und 1.0) und ein
  paar Seeds mit **Erneut singen**, und behalte den Take, der dir gefällt.
- **Stärken speichern:** Wenn du das richtige Paar für eine LoRA gefunden hast, drücke **Stärken speichern** unter der
  Auswahl. Diese LoRA zu wählen beginnt dann bei ihnen, und sie reisen mit, wenn du sie teilst.

### Triggerwörter {#trigger-words}

Die meisten Stil-LoRAs sind auf Beschreibungen trainiert, die mit einem Triggerwort **beginnen**, und tun ohne es sehr wenig.
Die App kümmert sich darum: Eine LoRA zu wählen setzt ihren Trigger an den Anfang des Stils,
der Wechsel zu einer anderen tauscht ihn, Keine zu wählen entfernt ihn, und ein Rendering setzt ihn zurück, falls er
gelöscht wurde. Du wirst das Wort im Stilfeld erscheinen sehen — du kannst es bearbeiten oder verschieben.

### Beschreibungen {#descriptions}

Die Liste ist nach Sets gruppiert. Klicke eine Überschrift, um sie zu öffnen oder einzuklappen; die Auswahl merkt sich, welche du
offen gelassen hast, und die Gruppe mit deiner aktuellen Wahl öffnet sich immer mit.

Fahre über einen Eintrag, um zu lesen, was er ist, in den Worten seines Autors, mit dessen empfohlenen Stärken. Diese
Beschreibungen kommen aus einer Textdatei neben der LoRA:

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

Die erste Zeile benennt sie, eine Zeile `Trigger:` wird zum Triggerwort, und der Rest ist die
Beschreibung. Eine eigene LoRA bekommt eine, indem du eine `.txt` daneben schreibst. `families.txt` im selben
Ordner gibt den Gruppen ihre Überschriften, ein `prefix = label` pro Zeile.

### Aus einem Korpus trainierte LoRAs {#loras-trained-from-a-corpus}

Eine aus einem deiner Korpora trainierte LoRA ist eine gewöhnliche Stil-LoRA: Sie erscheint in dieser Liste mit den
übrigen, ihr Triggerwort daneben, und es gelten dieselben zwei Stärken.

### Die Checkpoints ausprobieren {#trying-the-checkpoints}

Ein Trainingslauf speichert alle 50 Schritte einen Checkpoint: Jeder ist das LoRA, wie es an diesem Punkt des Trainings stand. Sie klingen etwa gleich gut, aber jeder gewichtet anders, was er gelernt hat, also hat jeder seinen eigenen Geschmack und behält dabei den Stil und den charakteristischen Klang, auf den das LoRA trainiert wurde.

**Wo sie sind.** Sie liegen in der Auswahl unter ihrem LoRA: **▸ 9 Schritte** neben dem Namen des LoRA öffnet sie (die Einstellungen können sie stattdessen löschen, um Platz zu sparen). Ein Checkpoint, dessen LoRA gelöscht wurde, bleibt unter **Trainings-Checkpoints**.

**Einige entfernen.** Drücke **Bearbeiten** beim Korpus: **Trainings-Checkpoints** dort listet die jedes Laufs, dieses Laufs und früherer Läufe, mit ihrer Größe. Hake die an, die weg sollen, und drücke **Löschen**. Das fertige LoRA steht nicht in der Liste; es hat ein eigenes **LoRA löschen**.

**Sie nebeneinander hören:**

1. Wähle das LoRA und richte den Editor ein wie für einen einzelnen Take.
2. Drücke **Checkpoints**, neben **LoRA löschen** (ausgegraut bei einem LoRA ohne Checkpoints).
3. Hake die gewünschten Schritte an, setze bei Bedarf eine Längengrenze für diese Takes und drücke **Rendern**.

Die eigene Aktion des Editors läuft einmal auf jedem Checkpoint, alle mit einem Seed, und jeder Take ist nach seinem Schritt benannt: *Night drive · step 250*, *Night drive · full*. Sie werden im Take aufbewahrt, der im Editor offen ist, oder bei einem neuen Song im letzten von ihnen (siehe **Takes in einem Take** unter Die Bibliothek). Der Editor schließt sich, sodass du wieder in der Bibliothek bist, wo die Takes entstehen. Ein Song oder ein Instrumental schreibt seinen Plan und geht direkt weiter zum Rendern.

Bei einem Song oder Instrumental schreibt die LoRA die Melodie und formt den Klang, also ergibt derselbe
Seed nicht denselben Song: Jeder Checkpoint schreibt seine eigene Melodie und Struktur. Der Seed
wählt aus dem, was das Modell für wahrscheinlich hält, und jeder Checkpoint denkt ab der ersten Note ein wenig anders,
sodass die Pläne sich nach ein paar Takten trennen. Was bleibt, ist der Klang. Um nur den
Klang zu vergleichen, lade einen Plan mit **Partitur** und drücke **Diese Partitur rendern** nacheinander mit jedem Checkpoint.

Neue Dateien erscheinen, sobald die Engine `models/loras/` erneut angesehen hat, was sie tut, wenn die
Optionen neu geladen werden.

### Eine LoRA teilen {#sharing-a-lora}

Wähle eine LoRA und drücke **Herunterladen** unter der Auswahl: Du bekommst ein Zip mit der LoRA und ihrer Notiz.
Bei einer aus einem Korpus trainierten LoRA trägt die Notiz ihre gelernten Stile, also kommen die Chips mit.

Um eine hinzuzufügen, die dir jemand geschickt hat, drücke **Installieren** und wähle dessen Zip oder eine bloße `.safetensors`-
Datei. Sie kommt in `models/loras` unter der Überschrift **Installiert**, mit ihrem Namen, Triggerwort und
Chips. **LoRA löschen** entfernt die gewählte LoRA, ihre Notiz und ihre Gruppenzeile; **Neu einlesen** liest den Ordner
erneut, nachdem du von Hand eine Datei hinzugefügt hast.

---

## Stems {#stems}

Drücke **Stems** an einem Take. Wähle ein Modell, hake die gewünschten Teile an (Gesang, Schlagzeug, Bass, Sonstiges,
und bei manchen Modellen Gitarre und Klavier) und starte. Während die Trennung läuft, zeigt die Fortschrittsanzeige in der Kopfzeile
**Trenne Stems** mit Live-Prozentwert, vergangener Zeit und einer **Stopp**-Schaltfläche.

**Stem-Trennungs-Engine (Einstellungen → Audio, Takes & Stems):** Wähle zwischen **Demucs (klassisch)** (dem
standardmäßigen Multi-Stem-Separator) und **RoFormer**, das **BS-RoFormer** für sauberere Trennungen von Gesang und Instrumenten
sowie **Mel-Band RoFormer Karaoke** nutzt, um Begleitgesang in der Instrumentalspur zu belassen und nur den
Hauptgesang zu entfernen (plus hybride 4-Stem- und 6-Stem-Voreinstellungen, die BS-RoFormer mit Demucs kombinieren). Die RoFormer-Gewichte sind eine optionale Installer-Erweiterung (wobei der BS-RoFormer-Checkpoint aus „Aufgenommene Stimmen“ wiederverwendet wird, falls installiert); liegen sie noch nicht lokal vor, bittet Yeufonic vor dem Abruf unter Angabe der Download-Größe um Bestätigung.

Die Trennung läuft auf der **GPU**, wenn die Engine das gewählte Modell unterstützt, als Auftrag in der Warteschlange der Engine: Sie wartet auf ein
laufendes Rendering, geht dann schnell, und ein dahinter wartendes Rendering wartet seinerseits. Eine Engine, die vor
dieser Funktion gebaut wurde, eine trainierende LoRA (die die GPU hält), **Die GPU für Stems und Songtexte nutzen** in den Einstellungen auf Aus oder `STEMS_ON_GPU=0` lässt sie auf der **CPU**, was langsamer ist
und nie ein Rendering aufhält. *Feinabgestimmt* lässt vier Modelle nacheinander laufen für eine bessere Trennung und braucht etwa viermal
so lange.

Für eine Begleitspur wähle **Gesang und Instrumente** (oder **BS-RoFormer** bzw. **BS-RoFormer + Mel-Band Karaoke** unter RoFormer). Es teilt den Song in zwei: den Gesang und
**Instrumente**, alles andere als ein Stem. Entferne den Haken bei **Gesang**, um nur die Instrumente zu behalten.

Stems landen in `data/stems/<title>-<id>/`, spielen über die Chips auf der Karte (wobei der Liedtext des übergeordneten Takes beim Vorhören von Stems im Karaoke-Visualizer synchron bleibt) und lassen sich einzeln oder als
Zip herunterladen. Klicke bei jedem fertigen Stem-Satz mit einem `instruments`-Stem auf **Als Karaoke-Take**, um ihn direkt zu einem eigenständigen Karaoke-Take mit erhaltenem Text, Partitur, Coverbild, Beat-Timing und Hilfsgesang hochzustufen. Sie bleiben, bis du sie löschst.

---

## Verfeinern {#refine}

Ein neuronaler Render kann Artefakte in seinem Klang hinterlassen: kurzes Quietschen und Zirpen, ein dünnes Pfeifen über
dem ganzen Song, ein gläsernes Schimmern in den Höhen, einen Rauschschleier. **Verfeinern** entfernt sie aus einem Take.
Öffne es mit der Schaltfläche **R** auf der Karte des Takes, dem **R** neben **J** im Player oder der Taste **R**. Wenn
dieser Take bereits im Hauptplayer läuft, übernimmt Verfeinern die Wiedergabe nahtlos an der aktuellen Position, und
das Schließen von Verfeinern während der Wiedergabe (**R**, **Esc** oder die Schließen-Schaltfläche) übergibt die
Wiedergabe nahtlos an den Haupttransport zurück.

- **Nach Gehör:** Schalte die Probleme ein, die du hörst, und stelle ein, wie stark jede Korrektur wirkt. Über 100 % geht
  eine Korrektur weiter als vorgesehen, damit du hörst, was sie erfasst. **Ganzer Song** hat vier Voreinstellungen, Sanft, Ausgewogen, Fest und Extrem, die die Regler unter Nach Gehör setzen, zum Feinabstimmen.
- **Gezielte Absenkungen:** Um einen störenden Ton oder eine Resonanz in einem bestimmten Zeitabschnitt und Frequenzband
  zu entfernen, ohne den Rest des Mixes anzutasten, schalte die Werkzeug-Pille über dem Spektrogramm von **Schleife** auf
  **Zielbereich** um (oder halte jederzeit **Umschalt** gedrückt und ziehe) und ziehe ein Rechteck darüber auf. Pro Take
  lassen sich bis zu 16 Zielbereiche setzen. Ziehe eine beliebige Kante eines Rahmens im Spektrogramm, um Frequenz- oder
  Zeitgrenzen anzupassen, ziehe das Rechteck selbst, um es beim Live-Abhören zu verschieben, oder stelle exakte
  **Lo / Hi Hz**, **Tiefe** (0 bis -36 dB), **Alle** (auf den ganzen Song statt nur den aufgezogenen Zeitbereich anwenden)
  und Ein-/Aus-Schalter in der Liste **Gezielte Absenkungen** in der Seitenleiste fein ein.
- **Original, Verfeinert und Entfernt** (Tasten 1, 2 und 3) laufen synchron, sodass das Umschalten sofort geht. Entfernt
  ist nur das, was herausgenommen wurde: Sind Stimme oder Schlagzeug darin deutlich, sind die Korrekturen zu stark.
  Verfeinern gleicht die normalisierte Wiedergabelautheit des Takes 1:1 an (mit einem transparenten -1-dBFS-Spitzenschutz),
  sodass beim Öffnen oder Schließen von Verfeinern kein Lautstärkesprung entsteht. **Gleiche Lautheit** spielt Original
  und Verfeinert gleich laut, **Entfernt anheben** spielt Entfernt 12 dB lauter. Bei einem Take mit Mastering spielt
  **Mit Mastering** Original und Verfeinert über die aktive Rust-WASM- oder Web-Audio-Mastering-Kette ab und aktualisiert
  sich live, wenn du Regler in einem geöffneten Mastering-Rack-Fenster desselben Takes verstellst.
- **Transport und Tastenkürzel:** Die Schaltflächen neben Abspielen und die Tastenkürzel entsprechen dem Hauptplayer:
  **Leertaste** startet oder pausiert, **Pos1** springt an den Anfang der aktiven Schleife, des gewählten Zielbereichs
  oder des Takes, **Ende** springt ans Ende, **Pfeil links / rechts** springen 10 Sekunden zurück oder vor
  (**Umschalt + Pfeil** in 2-Sekunden-Schritten), und **Pfeil hoch / runter** regeln die Lautstärke. Ein Klick auf eine
  beliebige Stelle der Leiste **Entfernt** springt direkt zu dieser Stelle im Song.
- **Das Spektrogramm** zeigt die Fassung, die du hörst, mit dem Streifen **Entfernt** darunter, der markiert, wo am
  meisten entfernt wurde. Kanal, Frequenzskala, Bereich, Untergrenze und Farben lassen sich ändern. Ziehe im Modus
  **Schleife** über das Spektrogramm, um einen Abschnitt als Schleife zu spielen: Die Schleife folgt den Einstellungen
  live, während du sie änderst, und das Bild zoomt auf sie. **Ganzer Song** hebt die Schleife auf.
- Verfeinern arbeitet mit dem Take, wie er gerendert wurde, vor Mastering und Normalisieren. Der Take behält seine Regler-
  und Zielbereichs-Einstellungen, und sein **R** leuchtet, solange er welche hat.
- **Als neuen Take behalten** rendert den kompletten Take mit genau denselben Korrekturen und gezielten Absenkungen auf
  dem Server, legt ihn neben das Original und schließt Verfeinern. Das Original bleibt, wie es ist.

Live-Vorhören und Spektrogramm-Neuzeichnungen laufen im Browser über WebAssembly auf der CPU (bei unverschlüsseltem
Remote-HTTP mit Fallback auf den Server); es wird nichts zusätzlich heruntergeladen, und Verfeinern braucht keine GPU.

---

## Musikvideos {#music-videos}

Yeufonic kann ein Musikvideo zu einem Take machen. Ein Sänger trägt ihn vor, mit Lippen, die den Wörtern folgen,
Szenen erzählen eine Geschichte um ihn herum, und die Schnitte sitzen auf dem Schlag. Du wählst, wer singt und wie es
aussehen soll, den Rest macht die App. Beispiele gibt es auf [yeufonic.com/videos](https://yeufonic.com/videos/).

Ein Video entsteht aus vielen kurzen Shots, einem nach dem anderen, die danach zusammengefügt werden. Das dauert viel
länger als der Song selbst, also starte es, wenn du den Computer eine Weile nicht brauchst. Alles läuft auf deinem
eigenen PC.

### Was du für Musikvideos brauchst {#what-you-need-for-music-videos}

- **Eine NVIDIA-Grafikkarte.** Getestet mit einer Karte mit 16 GB Grafikspeicher in einem PC mit 64 GB RAM. Das
  Videomodell ist größer als der Speicher der Karte, daher wartet ein Teil davon im RAM des PCs. Kleinere Karten
  schaffen es auch, aber deutlich langsamer: Ein Nutzer hat Videos zu ganzen Songs auf einer RTX 4060 mit 8 GB in
  einem PC mit 32 GB RAM gemacht.
- **Die ComfyUI-Engine**, unter Windows, Linux oder Docker. Auf einem Mac oder mit yue2.cpp gehen Musikvideos nicht.
- **Etwa 60 GB freier Speicherplatz:** 40 GB für das Videomodell, der Rest für die Videos.
- **Etwas zum Schreiben und Zeichnen.** Die Geschichte schreibt das Modell für Textentwürfe (Gemma) oder eine externe
  LLM, Sänger und Szenen zeichnet FLUX.2 klein oder ein externes Bildmodell: siehe [Ein Bild für jeden
  Take](#a-picture-for-each-take). Ohne sie kannst du trotzdem ein Video machen, aber es folgt dem Bild des Takes und
  hat keine eigene Geschichte.

### Das Videomodell hinzufügen {#adding-the-video-model}

Das Videomodell ist LTX-2.5 von Lightricks, ein Download von 40 GB. Der Installer fügt es für dich hinzu, lässt es
aber weg, wenn du es nicht auswählst. Hast du Yeufonic schon, wähle es beim nächsten Update aus oder führe den
Installer noch einmal aus:

- **Windows:** Hake **Music videos (LTX-2.5)** auf der Komponentenseite des Installers an.
- **Linux:** Führe `yeufonic setup` aus und antworte bei **Music videos** mit Ja, oder führe `yeufonic setup --videos`
  aus.
- **Docker:** Führe `sh scripts/fetch-models.sh --videos` aus und starte Yeufonic dann neu.

Das fügt auch Gemma und FLUX.2 klein hinzu, falls du sie noch nicht hast, damit die App die Geschichte schreiben und
die Szenen zeichnen kann. Was du schon hast, bleibt, wie es ist. LTX-2.5 hat eine eigene Lizenz, die
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), die du mit dem
Hinzufügen akzeptierst.

Im Take-Panel erscheint nun die Schaltfläche **Video**. Fehlt eine Datei, nennt der Reiter **Video** im Artwork-Studio
sie: Führe den Installer noch einmal aus, und er lädt herunter, was fehlt.

### Dein erstes Video {#your-first-video}

Wähle einen Take und drücke **Video** im Take-Panel. Der Take braucht zuerst ein Bild, denn damit beginnt das Video.
Lass **Geführt** an: So gehst du durch fünf Schritte, und nichts wird gemacht, bevor du die Schaltfläche unten
drückst.

1. **Sänger.** Sag, wer singt: ein Foto, jemand, den die App für dich zeichnet, die Person auf dem Cover oder niemand.
   Ein Instrumental überspringt diesen Schritt.
2. **Look.** Wähle einen Look und eine Form: Querformat für Fernseher oder YouTube, Hochformat fürs Handy oder
   Quadrat. Drücke dann **Geschichte schreiben**.
3. **Geschichte.** Lies sie und ändere, was du möchtest. **Eine andere schreiben** gibt dir eine andere. Wenn du
   zufrieden bist, drücke **Szenen zeichnen**.
4. **Szenen.** Jetzt gibt es zu jedem Shot ein Bild. Das ist der beste Moment, um etwas zu ändern, denn ein Bild ist
   schnell neu gezeichnet, ein Shot nicht. Klicke eins an, um seinen Teil des Songs zu hören, zu ändern, was darin
   passiert, oder es neu zu zeichnen. Drücke dann **Video machen**.
5. **Video.** Die Shots entstehen einer nach dem anderen, und du kannst jeden ansehen, sobald er fertig ist. Nach dem
   letzten werden sie zusammengefügt, und das Video spielt.

Du kannst das Fenster schließen und die App weiter benutzen: Die Anzeige in der oberen Leiste zeigt, wie weit das
Video ist. Songs, die du inzwischen startest, warten, bis es fertig ist. **Stopp** behält die schon gemachten Shots,
und **Weitermachen** macht später den Rest.

Um einen Schritt zurückzugehen, klicke oben auf seinen Namen. Das Zurückgehen ändert nichts, bis du die Schaltfläche
dieses Schritts drückst.

### Den Sänger wählen {#choosing-the-singer}

- **Ein Foto** klappt am besten, wenn es scharf und gut beleuchtet ist und eine Person in die Kamera schaut. Füge eins
  mit **+** hinzu oder nimm eins, das du schon benutzt hast. **Alle Porträts** zeigt die deiner anderen Takes.
- **Mehrere Fotos derselben Person** helfen, dass der Sänger von jeder Seite richtig aussieht. Füge bis zu zehn hinzu:
  Wenn eins gewählt ist, klicke bei jedem weiteren auf das kleine **+**. Eins davon sollte das Gesicht deutlich von vorn
  zeigen. Am besten ab der Taille aufwärts.
  Beim ersten Klick auf das kleine **+** wirst du gefragt: **Wer ist das?** Wähle dann **Derselbe Sänger**.
- **Jemanden zeichnen** macht einen Sänger aus ein paar Wörtern, zum Beispiel *eine Frau in den Dreißigern, kurzes
  dunkles Haar, Jeansjacke*. **Mit LLM ausschmücken** schreibt daraus zuerst eine ausführliche Beschreibung, was meist
  ein besseres Bild ergibt.
- **Ein Bild aus einer anderen App** ist gut für eine bestimmte Figur oder einen gezeichneten Stil. Mach es in einem
  Bildprogramm deiner Wahl und füge es mit **+** als Foto hinzu.
- **Zwei Sänger:** Sind im Text Zeilen mit `[male vocal]` und `[female vocal]` markiert, fragt der Schritt, wer welche
  singt. Zeilen mit `[both vocals]` zeigen die beiden zusammen.
  In einer Szene bestimmst du mit *der Sänger*, *die Sängerin* oder *beide Sänger*, wer darin ist.
  Auch ein Text ohne solche Angaben kann zwei Sänger haben: Mit **Zweiten Sänger hinzufügen** geht jede Zeile an den Mann
  oder die Frau, je nachdem, wer zu hören ist. Sind die beiden vertauscht, drücke **Stimmen tauschen**.
  Du kannst auch auf das kleine **+** eines Porträts klicken und **Zweiter Sänger** wählen. Wurde die Geschichte vorher geschrieben,
  drücke im Schritt **Geschichte** auf **Eine andere schreiben**, damit beide darin vorkommen.
- **Details** unter dem Bild des Sängers sorgen dafür, dass er in jeder Szene gleich aussieht. Wähle Haare, Bart, Brille
  und Kleidung aus, oder beschreibe sie mit **Eigenes…** selbst, und ergänze, was sonst noch auffällt, etwa eine Narbe.
  Was auf **Wie im Bild** steht, richtet sich nach dem Foto. Mit **Aus dem Bild ausfüllen** sieht sich Gemma das Bild an
  und füllt aus, was du nicht eingestellt hast.
- Die **Stimmung des Sängers** findest du auch unter **Details**: glücklich, traurig, wütend, neutral, begeistert oder
  entspannt. So sieht er beim Singen aus. Ein einzelner Shot kann eine eigene Stimmung haben: siehe [Einen Shot
  ändern](#changing-a-shot).
- **Deine Sänger werden** für jeden Ort und Look **nur einmal gezeichnet.** Zeichnest du die Szenen neu oder gehst du zu einem
  früheren Look zurück, werden dieselben Bilder verwendet.

### Einen Look wählen {#choosing-a-look}

Der Look bestimmt den Ort, das Licht und wie viel Geschichte es gibt. Die Geschichte selbst wird jedes Mal für deinen
Song geschrieben, also ergibt derselbe Look für jeden Song ein anderes Video.

| Looks | Was du bekommst |
|---|---|
| **Wie das Cover** | Die Welt des Take-Bildes |
| **Performance**, **Live** | Vor allem den Sänger. Live ist ein Konzert, auf ein Dutzend verschiedene Arten gefilmt, mit schnelleren Schnitten, wo die Musik anzieht |
| **Geschichte**, **Roadtrip**, **Krimi** | Einen Kurzfilm mit deinem Sänger darin |
| **Liebesgeschichte**, **Liebeskummer**, **Hausparty**, **Privatfilm**, **Winzige Welt** | Einen Kurzfilm mit eigenen Figuren. Dein Sänger ist nur in den Gesangs-Shots. Bei zwei Sängern handelt **Liebesgeschichte** von ihnen |
| **Animation**, **Anime**, **Bilderbuch** | Gezeichnet oder gemalt, mit deinem Sänger in der Geschichte |
| **Verträumt**, **Neonstadt**, **Weites Land** | Eher einen Ort und eine Atmosphäre als eine Geschichte |
| **1960er** bis **2000er** | Den Stil eines Jahrzehnts, von Psychedelia bis Hip-Hop |

### Einen Shot ändern {#changing-a-shot}

Ab und zu misslingt ein Shot: eine seltsame Hand, ein Gesicht, das nicht ganz stimmt. Dafür musst du nicht das ganze
Video neu machen.

1. Klicke den Shot in der Reihe unter dem Video an.
2. Wähle, was geschehen soll: **Diesen Shot noch einmal machen**, seine Wörter ändern und **Diese Wörter verwenden**
   drücken, eine Szene oder einen Shot des Sängers daraus machen, **Sänger wechseln** oder eine andere **Stimmung des
   Sängers** wählen.
3. Mach dasselbe mit anderen Shots und drücke dann **Änderungen machen**.
4. Wenn dir das Ergebnis gefällt, drücke **Zusammenfügen**, um das fertige Video zu machen.

Manche Shots setzen den vorigen fort, deshalb ändert sich der nächste mit; die App sagt dir, wann. **Zum letzten
zurück** nimmt eine Änderung zurück, die dir nicht gefällt.

### Ein Video ansehen und speichern {#watching-and-saving-a-video}

- **Herunterladen** speichert das Video als MP4, bereit zum Teilen. Hast du den Song gemastert, hat das Video den
  gemasterten Klang. Auch **Speichern** auf der Karte des Takes kann eins machen: Wähle **Video** und hake **mit dem
  Musikvideo** an.
- Ein Take mit einem Video hat eine Video-Schaltfläche auf seiner Karte.
- **Playlists → Videos** zeigt jeden Take, der eins hat, und spielt sie nacheinander.
- Im **Visualizer** (V) spielt die Szene **Video** es im Vollbild.
- **Ein Take kann mehrere Videos haben.** Ein neues lässt die vorhandenen stehen. Die Liste **Videos** im Tab Video zeigt
  jedes mit seiner Größe: Klicke eins an, um es abzuspielen, oder drücke **Das verwenden**, damit Karte, Visualizer und
  **Speichern** es benutzen.
- **Um Platz zu schaffen,** lösche ein Video mit **×**, oder drücke **Entfernen** neben seinen Shots. Das Video spielt auch
  ohne sie, aber seine Shots lassen sich nicht mehr einzeln ändern.
- **Ein Video, das nie fertig wurde,** steht auch in der Liste, und **Zurückholen** holt es zurück, damit du weitermachen
  kannst. Die letzten drei jedes Formats bleiben erhalten.

### Volle Kontrolle {#full-control}

**Volle Kontrolle** zeigt alle Einstellungen auf einmal, für den Fall, dass du genau weißt, was du willst. Für ein
gutes Video brauchst du das nicht, und du kannst jederzeit zwischen beiden wechseln. **Geführt** listet auf, was du
dort geändert hast, und kann es zurücksetzen.

- **Qualität:** *Schneller Entwurf* ist klein, um die Shots zu beurteilen, bevor du das Video in hoher Qualität
  fertigstellst. *Hohe Qualität* benutzt auch der geführte Weg. *Beste Qualität* hat mehr Details, vor allem in
  Gesichtern, dauert länger und braucht eine Karte mit 16 GB.
- **Schnitttempo:** wie oft das Bild wechselt.
- **Szenen ohne den Sänger:** wie viel vom Song die Geschichte zeigt und wie viel den Sänger.
- **Zwischen den Szenen:** ein einfacher Schnitt, eine Überblendung, ein Ausblenden und andere, oder gemischt.
- **Filmkorn:** ein leichtes Korn wie bei Film. Die Datei wird um ein Mehrfaches größer.
- **Länge:** der ganze Song oder ein Ausschnitt. **Vorschau** macht ein paar Sekunden, an denen du die Einstellungen
  beurteilen kannst.
- **Storyboard:** ein Fenster, um das Video Teil für Teil zu planen: den Ort, die Stimmung, das Licht und was in jedem
  Abschnitt des Songs passiert. Klicke auf einen Shot des Sängers, um ihm eine eigene **Stimmung des Sängers** zu geben.

### Ein Video teilen {#sharing-a-video}

Sag dazu, dass das Video mit KI gemacht wurde, wenn du es teilst. Viele Seiten verlangen das, und die Lizenz des
Videomodells auch. Frag, bevor du das Foto einer echten Person benutzt: Es ist ihr Gesicht. Siehe [Urheberrecht und
Einwilligung](#copyright-and-consent).

### Wenn ein Video misslingt {#if-a-video-goes-wrong}

- **Der Speicher ging aus oder es blieb mittendrin stehen.** Die fertigen Shots bleiben erhalten. Schließe andere
  Programme, die die Grafikkarte nutzen, öffne den Reiter **Video** wieder und drücke **Weitermachen**. Passiert es
  immer wieder, nimm *Hohe Qualität* statt *Beste Qualität*.
- **Die Lippen passen nicht zu den Wörtern.** Prüfe, ob der Text die Wörter enthält, die wirklich gesungen werden, und
  mach den Shot dann noch einmal. Der Shot folgt dem Text, wie er dasteht.
- **Ein Shot sieht verzerrt aus.** Mach ihn noch einmal. Kommt er wieder so heraus, nimm einfachere Wörter, in denen
  nur eine Sache passiert.
- **Die Szenen passen nicht zum Song.** Geh zurück zu **Geschichte** und ändere dort die Wörter, oder drücke **Eine
  andere schreiben**.
- **Jemand anderes als dein Sänger ist zu sehen.** Das passiert seltener, wenn eins der Fotos das Gesicht deutlich von
  vorn zeigt. Mach den Shot neu, oder gib ihm mit **Sänger wechseln** die richtige Person.
  In einer Szene erwähnst du den Sänger in ihren Wörtern, damit dein Sänger darin ist. Du kannst in deiner Sprache schreiben.
- **Der Sänger sieht von Szene zu Szene anders aus,** mal mit Bart, mal ohne. Öffne **Details** unter seinem Bild,
  wähle, wie er aussehen soll, und zeichne die Szenen neu.
- **Die Videos brauchen viel Platz.** Jedes fertige Video bleibt, bis du es löschst. [Speicher](#storage) listet die
  Videos aller Takes auf und kann viele auf einmal entfernen, oder nur ihre Shots.

---

## Stoppen, Löschen und neu anfangen {#stopping-deleting-and-starting-again}

Woran die Engine arbeitet, zeigt sich in der oberen Leiste neben dem Namen: eine Pille mit dem Auftrag, seiner Zeit, einer Linie
an ihrem Fuß dafür, wie weit er ist, und wie viele Aufträge danach warten. Sie ändert sonst nichts auf der Seite, wenn ein
Auftrag beginnt oder endet. Klicke darauf für die Auftragskarte: die Stufe, **stopp** und **Als Nächstes**, die wartenden Aufträge, jeder mit
**abbrechen**.

Ein wartender oder laufender Take zeigt **Abbrechen** auf seiner Karte, und **stopp** auf der Auftragskarte stoppt, woran
die Engine gerade arbeitet. Der Titel eines Takes auf der Auftragskarte, in ihrer Liste **Als Nächstes** oder im Player am
Fuß der Seite führt dich zum Take: in seinen Bereich, wobei eine Suche oder ein Filter, der ihn verbirgt, aufgehoben wird. Einen Take zu löschen stoppt seinen Auftrag und entfernt seine Stems. **Löschen** neben einer
Aufnahme entfernt die Datei und ihre Stems; daraus gemachte Cover behalten ihr Audio und ihre Partitur, können aber nicht
erneut gerendert werden.

**+ Song**, **+ Cover** und **+ Instrumental** im Take-Bereich, oder **Neuer Song** neben der
Überschrift des Editors, beginnen neu ausgehend vom gezeigten Take. Sie leeren Titel, Text und Partitur
und beginnen mit den Standards: ein leerer Stil (mit dem Triggerwort einer gewählten LoRA), die übliche Längen-
grenze, Harmonie Abwechslungsreich, Planvielfalt normal, Interpretation Weit (Standard für Cover), Produktionsschliff an,
Normalisieren aus und ein neuer Seed, der nicht festgehalten wird. Eine gewählte LoRA und eine gewählte Aufnahme bleiben gewählt.
Der gezeigte Take löst sich vom Editor, sodass Rendern nicht versehentlich auf ihn wirken kann.

Wörter, die du getippt, aber nicht benutzt hast, werden nicht weggeworfen: Eine Leiste bietet an, sie wiederherzustellen.

## Die Bibliothek {#the-library}

### Bereiche {#spaces}

Takes leben in **Bereichen**: ein Bereich pro Song, pro Album oder für Skizzen. Der Name des Bereichs über den Takes ist der angezeigte, und alles, was du erstellst, landet dort.

- **Einen wählen:** Klicke auf den Namen für die Liste der Bereiche. Tippe, um einen nach Namen zu finden, oder wähle ihn mit den Pfeiltasten und Enter. Die fünf zuletzt benutzten kommen zuerst, dann alle Bereiche, jeder mit der Zahl seiner Takes.
- **Neuer Bereich**, **Diesen Bereich umbenennen**, **Take importieren** und **Diesen Bereich löschen** stehen am Fuß der Liste. Beim Löschen eines Takes oder eines Bereichs wandern die Takes in **Trash** am Ende der Bereichsliste, wo du sie wiederherstellen oder wieder herausverschieben kannst. Erst das Löschen aus **Trash**, **Papierkorb leeren** oder das Bereinigen unter **Einstellungen → Speicher** entfernt die Dateien endgültig von der Festplatte.
- **Einen Take verschieben:** Die Ordner-Schaltfläche auf einer Karte verschiebt diesen Take in einen anderen Bereich, mit allen Takes darin.
- **Starter Pack:** Eine optionale kuratierte Bibliothek spielfertiger und bearbeitbarer Takes, die in einem Bereich **Starter Pack** samt Artwork, Mastering-Einstellungen, Cover-Aufnahme, Stimme und Stil-LoRAs installiert wird (bereits vorhandene LoRAs oder Stimmen werden übersprungen und bestehende Takes nie überschrieben). Bei Neuinstallationen unter Windows, nativem Linux und macOS standardmäßig aktiviert und bei Updates für bestehende Nutzer standardmäßig übersprungen; jederzeit nachträglich installierbar mit `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (natives Linux), `setup.sh --demos` (macOS) oder durch Anhaken von **Starter Pack (demo songs)** im Windows-Installer. Mit `--reinstall` nach `--demos` oder durch erneutes Anhaken im Windows-Installer kommen gelöschte Demo-Takes (oder der ganze Bereich) zurück; Takes, die noch in einem Bereich liegen, bleiben, bearbeitet oder nicht, wie sie sind.
- Aufnahmen werden von allen Bereichen geteilt, sodass eine Aufnahme in mehreren gecovert werden kann.

### Takes in einem Take {#takes-inside-a-take}

**Variationen**, **Mehr versuchen** und **Checkpoints** machen jeweils mehrere Takes eines Songs. Sie werden
**in** dem Take aufbewahrt, aus dem sie gemacht wurden, sodass der Bereich deine Songs auflistet und nicht jedes Rendering davon.
Checkpoints wird im Editor gedrückt: Mit einem dort offenen Take kommen seine Takes in diesen Take; bei
einem neuen Song, der noch keinen Take hat, enthält der Take des zuletzt angehakten Checkpoints (die fertige LoRA, wenn
sie dabei ist) die anderen.

- **Die Schaltfläche Inhalt** erscheint unter den kleinen Schaltflächen oben auf einer Karte, sobald ihr Take
  Takes enthält, fertige oder noch entstehende, und sie **leuchtet orange**. Fahre darüber, um zu lesen, wie viele
  fertig sind und wie viele noch kommen. Die Karte selbst ist deutlich heller als die anderen (im
  hellen Design ein warmer Ton), sodass ein Take mit Takes darin in einer Liste auffällt. (Die Schaltfläche des Mastering-Racks daneben leuchtet auf
  dieselbe Weise grün, wenn der Take gemastert ist.)
- **Klicke darauf**, und unter der Karte öffnet sich ein Bereich mit den Takes darin, jeder eine eigene Karte. Ein
  Take erscheint dort, wenn er fertig ist; solange er entsteht, erscheint nur der Take, zu dem er gehört.
  Klicke die Schaltfläche erneut oder **Schließen**, um ihn zu schließen.
- **Ein Take in einem anderen ist ein Take wie jeder andere.** Spiel ihn ab, gib ihm einen Stern, speichere ihn, teile ihn in
  Stems, benenne ihn um und doppelklicke ihn, um seinen Song und seine Partitur zu öffnen.
- **Eine Ebene.** Ein Take in einem anderen enthält selbst keine, also hat seine Karte keine Variationen oder Mehr
  ausprobieren, und **Checkpoints** im Editor ist ausgegraut, solange er dort der offene Take ist. **Herausnehmen** (der Pfeil, der eine Box verlässt) macht ihn zu einem eigenen Take in der Liste des Bereichs, und dann geht es.
- **Die Werkzeuge der Liste folgen dem Bereich.** Solange einer offen ist, wirken **Alle auswählen**, **Markiert**, die Art-
  Schalter, **Vergleichen**, **Löschen** und Zurück und Weiter des Players auf die Takes im
  Bereich. Der Take, dessen Bereich offen ist, bleibt auf der Seite, egal was die Filter sagen.
- **Was drinnen spielt, wird draußen gezeigt.** Schließt du den Bereich, während ein Take darin
  spielt, leuchtet die Abspiel-Schaltfläche des Takes, der ihn enthält, golden, sodass du siehst, woher der Klang
  kommt. Grün heißt weiterhin, dass dieser Take selbst spielt.
- **Die Suche findet sie** wie jeden anderen Take, wo immer sie sind. Solange eine Suche läuft, wird das Gefundene
  als einfache Karten gezeigt, und ein Take in einem anderen sagt, in welchem.
- **Einen Take zu löschen löscht die Takes darin.** Die Warnung sagt, wie viele. Nimm vorher heraus, was du
  behalten willst.

Takes, die vor dieser Funktion gemacht wurden, bleiben, wo sie sind, nebeneinander in der Liste.

### Karten {#cards}

Jede Karte nennt die Einstellungen, die den Take geformt haben — Harmonie, Interpretation, die aufgenommene Stimme, Planvielfalt, das LoRA und seine Stärken, den Seed, die Engine, die ihn gerendert hat, und sein Alter —, sodass eine Karte sich wie das Rezept liest, aus dem er entstand. Ein Titel bleibt immer auf einer Zeile und endet mit …, wenn er lang ist; fahre über Titel, Einstellungen oder Stil einer Karte, um alles zu lesen.

**Takes mit demselben Namen sind nummeriert.** Cover heißen wie ihre Aufnahme, daher steht neben dem zweiten Take eines
Namens **#2**, neben dem dritten **#3** und so weiter. Ein Take behält seine Nummer, wenn ein anderer gelöscht wird.

**Notiz**, der Stift unter den kleinen Knöpfen einer Karte und in der oberen Reihe des Editors, hält ein paar eigene Worte zum Take fest: wofür er ist, welcher Teil bleibt, was rausfliegt. Der Stift leuchtet, solange der Take eine Notiz hat, und mit der Maus darüber erscheint sie. **Takes durchsuchen** findet Takes auch über ihre Notizen, und die Rezeptdatei des Takes (Speichern → Take) enthält seine Notiz. Ein daraus gemachter Take beginnt ohne.

**Speichern** fragt, in welchem Format der Take heruntergeladen werden soll. Es beginnt mit dem, was du zuletzt gespeichert hast, und beim ersten Mal ohne Auswahl.

- **FLAC, WAV oder MP3:** der Ton. Ein FLAC oder MP3 trägt außerdem Tempo und Tonart aus der Partitur des Takes, die DAWs und DJ-Programme lesen. Ein FLAC oder MP3 trägt auch das Bild des Covers und seine Künstlerzeile (aus dem Tab Text des Artwork-Studios), ein WAV den Künstler.
- **Für eine DAW:** ein Zip mit dem Take als 24-Bit-WAV, seinen Stems, falls vorhanden, der Partitur als MIDI und ABC, einem Akkordblatt mit Tempo und Tonart und dem Rezept. Mit eingeschaltetem Mastering-Rack ist das WAV gemastert.
- **Video**, für einen Take mit Bild: ein MP4 des Songs, das das Bild seiner Karte zeigt (H.264-Video, AAC-Ton mit 192 kbps). Messenger wie WhatsApp senden und spielen es als Video, wo eine Audiodatei als Dokument geht.
- **Klick-Spur beifügen:** ein Häkchen unter den Formaten, das eine beat-getrackte MP3-Klick-Spur hinzufügt, die dem tatsächlichen Timing des Takes ab 0:00 folgt (mit betonten Einsen). Zusammen mit FLAC, WAV, MP3 oder Video wird beides in ein Zip gepackt; bei **Für eine DAW** landet die Klick-Spur direkt im DAW-Zip; ohne gewähltes Format wird die Klick-MP3 allein gespeichert (oder zusammen mit **Take** gezippt). Nutzt Beat This! auf der CPU und speichert erkannte Beats neben dem Audio zwischen.
- **Take**, daneben: das Rezept des Takes, zum Aufbewahren, Teilen oder Importieren. Siehe [Take-Dateien: speichern und importieren](#take-files-saving-and-importing).
- Mit eingeschaltetem Mastering-Rack hat jedes Format den gemasterten Klang.

**Takes durchsuchen** findet die Takes mit jedem eingetippten Wort irgendwo in Titel, Stil, Songtext oder LoRA-Namen, unabhängig von Groß- und Kleinschreibung. Es sucht im angezeigten Bereich; **Alle Bereiche**, daneben, sobald du tippst, sucht in jedem Bereich, und eine Karte aus einem anderen Bereich sagt, aus welchem. × oder Escape leert es. Das Feld beginnt bei jedem Öffnen der Seite leer und bietet deine letzten Suchen an, die etwas gefunden haben: Klicke eine an oder wähle sie mit den Pfeiltasten und Enter.

**Wählen, was gezeigt wird, und wie:**

| Schalter | Was er tut |
|---|---|
| **Song**, **Cover**, **Instrumental** | Zeigen Takes dieser Arten: Schalte eine oder mehrere ein, oder keine für alle Arten. |
| **Markiert** | Zeigt nur markierte Takes; ein erneuter Klick zeigt wieder alle. |
| Die Layout-Symbole | Breitere **komfortable** Karten mit mehr vom Prompt oder schmalere **kompakte**; die **ganze Breite** des Fensters oder eine zentrierte Spalte; jeder Take **eingeklappt** auf seine Kopfzeile. Die verwendeten leuchten grün; fahre über ein Symbol, um zu lesen, was ein Klick tut. |

Solange die Takes eingeklappt sind, öffnet die Schaltfläche oben rechts auf einer Karte nur diese Karte, und ein Klick irgendwo außerhalb klappt sie wieder ein. Eine eingeklappte Karte mit Stems zeigt eine **Stems**-Plakette, die sie auf dieselbe Weise öffnet.

**Takes auswählen.** Hake Takes an, und die Leiste bietet an, was man mit ihnen tun kann, anstelle der Arten und des Layouts: wie viele gewählt sind, **Vergleichen**, **Löschen** und **Fertig**, das sie abwählt. **Alle auswählen**, am Ende der Leiste, hakt jeden angezeigten Take an.

### Take-Dateien: speichern und importieren {#take-files-saving-and-importing}

Eine Take-Datei ist das Rezept eines Takes: alles, woraus er entstand, außer seinem Ton, in einer kleinen Datei (`<title>.yeufonic.json`), zum Aufbewahren, zum Teilen mit anderen Yeufonic-Nutzern oder zum erneuten Importieren. Ein Take aus einer Aufnahme kann diese Aufnahme mitnehmen und jeder Take seinen Ton, damit er vollständig ankommt.

**Speichern.** In **Speichern**:

- **Take**, daneben: das Rezept des Takes, eine kleine Datei (`<title>.yeufonic.json`) mit seinem Text, Stil und seiner Partitur, seinen Seeds und Einstellungen, seinen LoRAs nach Namen und den Einstellungen des Mastering-Racks, aber nicht seinem Ton. Mit einem gewählten Format kommen beide in einer ZIP; drücke das gewählte Format erneut, um nur das Rezept zu speichern. Die Datei enthält nichts von deiner Installation (keine Pfade, IDs oder Schlüssel), kann also aufbewahrt oder mit anderen Yeufonic-Nutzern geteilt werden.
- **mit der Aufnahme**, ein Häkchen unter Take für einen Take aus einer Aufnahme (ein Cover oder ein Instrumental aus einer Aufnahme): Die Aufnahme, so wie sie hochgeladen wurde, kommt mit, unter `recording/` in der ZIP-Datei, damit der Take vollständig importiert werden kann.
- **Als Aufnahme verwenden**, unter Speichern: Der Take wird so, wie er klingt, zu einer Aufnahme mit Partitur und Text, aufgeführt unter **Aus Takes**, wenn du eine Aufnahme für ein Cover oder ein Instrumental wählst. Nichts wird heruntergeladen, und es braucht keinen zusätzlichen Platz: Take und Aufnahme teilen sich eine Datei, und das Löschen des einen lässt das andere bestehen.

**Importieren.** **Take importieren**, in der Liste der Bereiche, macht aus einer solchen Datei einen neuen Take im angezeigten Bereich; die Datei auf die Bibliothek zu ziehen, macht dasselbe. Der Take enthält den Plan, bereit zum Rendern, kann also vorher geprüft oder geändert werden.

| Der Import enthält | Der Take kommt an als |
|---|---|
| Nur die Take-Datei | der Take mit seinem Plan, bereit zum Rendern; ein Cover bleibt ein Cover, rendert seine eigene Partitur und wird mit seiner Aufnahme verknüpft, sobald sie in der Bibliothek ist |
| Take-Datei und Aufnahme | das ganze Cover, mit seiner Aufnahme verknüpft |
| Take-Datei und Ton | der fertige Take, bereit zum Abspielen |
| Alles drei | das ganze Cover, fertig |

- Jede Engine kann ihn rendern: Dieselbe Partitur und derselbe Seed auf derselben Engine ergeben einen sehr ähnlichen Take, auf der anderen Engine einen anderen.
- Ein genanntes LoRA, das hier nicht installiert ist, wird beim Import genannt, sodass du es installieren oder vor dem Rendern ein anderes wählen kannst.
- Ein Take kommt als die Art an, als die er gespeichert wurde, mit allen Einstellungen. Importiere eine ZIP-Datei mit Audio, Aufnahme oder beidem, oder wähle die Take-Datei zusammen mit ihrer Aufnahme: Die Aufnahme kommt in die Bibliothek (oder dieselbe, die schon dort ist, wird verwendet) und der Take wird mit ihr verknüpft; mit seinem Audio kommt der Take fertig an, bereit zum Abspielen. Ein Cover ohne Aufnahme rendert seine eigene Partitur und wird mit seiner Aufnahme verknüpft, sobald sie importiert oder im Editor für ihn gewählt wird.
- **Seine Gesangsharmonie** kommt mit, nach Abschnitt des Textes (etwa der zweite Refrain), mit Pegel und Platz jeder Stimme. Ohne sein Audio importiert, wird die Harmonie beim Rendern hinzugefügt. Mit Audio importiert, steckt die Harmonie in diesem Audio, daher rendert eine neue Harmonie den Take neu, statt sich darüberzulegen.

### Ein Bild für jeden Take {#a-picture-for-each-take}

Jeder neue Take bekommt ein Bild des Songs.

- **Wo es erscheint:** blass hinter der Karte des Takes, oben im Take-Bereich, wenn du ihn wählst, und hinter dem Editor, wenn der Take dort offen ist.
- **Wann es entsteht:** Auf diesem PC gezeichnet, wartet es, bis kein Song entsteht, hält also nie einen Plan oder ein Rendering auf und erscheint kurz nachdem der Song fertig ist. Von einem externen LLM gezeichnet, entsteht es, während der Take rendert.
- **Wie es entsteht,** in zwei Schritten: Titel, Stil und erste Wörter des Takes werden zu einer **Beschreibung** eines Bildes, dann **zeichnet** ein Bildmodell es auf Weiß, und das Weiß wird entfernt, sodass das Bild einen transparenten Hintergrund hat.
- **Ein Take, der in einem anderen entstand** (Mehr probieren, Variationen, Checkpoints), zeigt das Bild des Takes, in dem er liegt, statt ein eigenes zu haben.
- Ein Bildmodell zeichnet keine echte Band oder Person, daher lässt die Beschreibung Namen weg; und die eigene Schrift des Bildes bleibt weich, damit sie nicht mit der der Karte kämpft.

#### Zwei Wege zu zeichnen: FLUX.2 klein auf diesem PC oder eine externe LLM {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

Bilder brauchen etwas, das zeichnen kann. Es gibt zwei, und du kannst eines, beide oder keines haben.

| | FLUX.2 klein, auf diesem PC | Das Bildmodell deiner externen LLM |
|---|---|---|
| Was es ist | ein kleines Bildmodell, das auf der Engine läuft, neben YuE2 | das eigene Bildmodell des Anbieters, etwa das von Gemini |
| Was es kostet | nichts; etwa 8 GB Festplatte | jedes Bild ist eine Anfrage an den Anbieter, die kostenpflichtig sein kann |
| Was den PC verlässt | nichts: Die Beschreibung schreibt Gemma auf diesem PC, oder sie entsteht aus dem Take selbst | Titel, Stil und erste Worte des Takes und die Beschreibung |
| Wann es läuft | auf der GPU, sobald kein Song entsteht: nach deinem Song, nie ihm im Weg | neben den Renderings, während sie laufen |
| Was du einrichtest | eine Installationsoption | die externe LLM in den Einstellungen, mit einem Anbieter, der ein Bildmodell anbietet |

**Um auf diesem PC zu zeichnen, installiere FLUX.2 klein.**

- **Windows:** Hake **FLUX.2 [klein]** auf der Komponentenseite des Installers an. Es ist nicht angehakt,
  wenn du es nicht wählst. Eine installierte App bekommt dieselbe Seite bei einem Update, oder führe den Installer erneut
  von der Release-Seite aus: Der Haken wird danach gemerkt, und ein Update lädt es nie zweimal herunter. Es
  sind drei Dateien, etwa 8 GB insgesamt.
- **Mac:** Antworte mit Ja, wenn das Einrichtungsfenster fragt, oder beende Yeufonic und führe `setup.sh --pictures` aus.
- **Linux:** Wähle während der Einrichtung **FLUX.2 klein 4B** (oder führe `yeufonic setup --picture-model 4b` aus).
- **Docker:** Führe `sh scripts/fetch-models.sh --pictures` aus, das die drei Dateien in `models/`
  (`diffusion_models`, `text_encoders` und `vae`) legt und jede prüft, und starte dann die App mit
  `docker compose restart app` neu, damit sie sie findet.

**Optionale Bildmodelle manuell installieren (FLUX.2 klein 9B und FLUX 3 klein).** Yeufonic lädt zugangsbeschränkte oder nicht-kommerzielle FLUX-Modelle nie automatisch herunter; lade ihre Dateien einmal herunter und lege sie in deinem Modellordner ab. Installiere zuerst **FLUX.2 klein 4B** (oben) – beide Modelle teilen sich dessen VAE (`flux2-vae.safetensors`), und unter `yue2.cpp` richtet dieser Schritt zugleich den Bildserver ein.

Wo der Modellordner liegt (sowohl **ComfyUI** als auch **yue2.cpp** verwenden auf jeder Plattform denselben Ordner):

| Plattform | Modellordner | So startest du Yeufonic nach dem Kopieren neu |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (oder `<Installationsordner>\engine\ComfyUI\models\`) | Rechtsklick auf das Yeufonic-Symbol im Infobereich → **Beenden**, dann Yeufonic neu starten |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (oder `$YEUFONIC_HOME/engine/ComfyUI/models/`) | `yeufonic stop` und danach `yeufonic start` ausführen (oder beenden und über das Anwendungsmenü neu öffnen) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Yeufonic beenden (`⌘Q`) und erneut öffnen |
| **Docker** | `models/` im Yeufonic-Ordner | `docker compose restart app` ausführen |

Lege in diesem Modellordner Bildmodelle in `diffusion_models/` und Textencoder in `text_encoders/` ab (erstelle den Unterordner, falls er noch fehlt). Belasse jeden Dateinamen **genau wie heruntergeladen** – Yeufonic erkennt jedes Modell nur anhand dieser exakten Namen.

**FLUX.2 klein 9B, wenn du die Grafikkarte dafür hast.** klein gibt es in einer größeren Variante mit mehr Details sowie besseren Händen und Gesichtern, gedacht für Grafikkarten mit mehr Videospeicher. Seine Dateien sind auf Hugging Face unter der **nicht-kommerziellen Lizenz** von Black Forest Labs zugangsbeschränkt.

- **Speicherplatz:** etwa 18 GB für das übliche ComfyUI-Paar (FP8-Modell + FP8-Encoder; 16 GB mit dem FP4-Encoder) oder etwa 14,4 GB mit yue2.cpp (FP8-Modell + Q4_K_M-GGUF-Encoder), zusätzlich zu den 4B-Dateien. Benötigt die 4B-VAE (`vae/flux2-vae.safetensors`), installiere also zuerst 4B.
- **Videospeicher:** läuft auf einer 16-GB-Karte, belegt beim Zeichnen aber fast den gesamten Speicher. Bilder warten, bis kein Song erstellt wird; andere GPU-Programme können währenddessen knapp werden. Mit weniger Speicher läuft es langsamer – dort ist 4B die bessere Wahl.
- **Engine:** sowohl ComfyUI als auch yue2.cpp (jeweils mit dem passenden Textencoder unten).

1. **Modell in `diffusion_models/` herunterladen:** Melde dich bei Hugging Face an, akzeptiere die Lizenz auf [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) und lade `flux-2-klein-9b-fp8.safetensors` (9,4 GB, für NVIDIA unter ComfyUI oder yue2.cpp) herunter. Auf dem Mac nimm stattdessen `flux-2-klein-9b.safetensors` in voller Genauigkeit von [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B) (etwa doppelt so groß).
2. **Textencoder in `text_encoders/` herunterladen:**
   - **Mit ComfyUI:** Lade von [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (ohne Anmeldung) `qwen_3_8b_fp8mixed.safetensors` (8,7 GB, üblich für NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 GB, kleiner) oder `qwen_3_8b.safetensors` (16,4 GB, volle Genauigkeit für Mac) herunter.
   - **Mit yue2.cpp (Windows, Linux oder Docker):** Der Bildserver kann ComfyUIs FP8/FP4-Encoder nicht lesen; lade stattdessen `Qwen3-8B-Q4_K_M.gguf` (5,0 GB, empfohlen) oder `Qwen3-8B-Q8_0.gguf` (8,7 GB) von [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF) herunter.
3. **Yeufonic neu starten und auswählen:** Starte Yeufonic gemäß der Tabelle oben neu und wähle unter **Einstellungen → Take-Bilder: Modell** *FLUX.2 klein 9B*. Bis dahin zeichnet 4B weiter, und die Einstellungen zeigen an, falls noch eine Datei fehlt. Die Notiz im Editor nennt *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, für Beschriftungen und eine Karte ab 12 GB.** Black Forest Labs' FLUX 3 Image Klein zeichnet nach einer ausführlichen Szenenbeschreibung (wie sie Gemma oder das externe LLM erstellt) und setzt Schrift sauber – ideal für **Songtitel auf dem Bild**. Die Gewichte stehen unter der **FLUX Kommunity License** (nicht-kommerzielle Nutzung sowie kommerzielle Nutzung der erzeugten Bilder bis zur Umsatzgrenze der Lizenz; lies sie vor der Nutzung).

- **Speicherplatz:** etwa 11 GB für das ComfyUI-int8-Paar oder etwa 8,7 GB für das yue2.cpp-Q8_0-GGUF-Paar (weniger mit kleineren Quants), zusätzlich zu den 4B-Dateien. Benötigt die 4B-VAE (`vae/flux2-vae.safetensors`), installiere also zuerst 4B.
- **Videospeicher:** etwa 11 GB unter ComfyUI oder etwa 7–10 GB unter yue2.cpp je nach GGUF-Größe. Es nutzt 16 Schritte (statt 4 bei FLUX.2 klein), daher dauert jedes Bild etwas länger.
- **Engine:** sowohl ComfyUI als auch yue2.cpp. ComfyUI liest die safetensors-Dateien unten; yue2.cpp liest stattdessen GGUF-Dateien.

1. **Mit ComfyUI (Windows, Linux, Mac oder Docker):**
   - Melde dich bei Hugging Face an und akzeptiere die Lizenz auf [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Modell in `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5,8 GB, üblich für NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 GB, für RTX-50-Karten) oder `flux3-image-klein-bf16.safetensors` (11,1 GB, volle Genauigkeit für Mac).
   - **Textencoder in `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB, für NVIDIA) oder `qwen3vl_4b_bf16.safetensors` (8,9 GB, für Mac).
2. **Mit yue2.cpp (Windows, Linux oder Docker):** Der Bildserver kann ComfyUIs int8-Modelldatei nicht lesen; lade stattdessen die frei zugänglichen GGUF-Dateien herunter. Alternativ lädt Yeufonics Helfer sie automatisch herunter (**Docker:** `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`; **Windows:** `setup.ps1 -InstallDir <Installationsordner> -Engine yue2cpp -Flux3`):
   - **Modell in `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6,2 GB, empfohlen) von [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` und `Q4_0` funktionieren ebenfalls für kleinere Karten).
   - **Textencoder in `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 GB, empfohlen) von [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 GB, oder `Qwen3-VL-4B-Instruct-*.gguf` von [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF) funktionieren ebenfalls). Falls du bereits ComfyUIs `qwen3vl_4b_int8_convrot.safetensors` besitzt (von FLUX 3 oder FIBO 2.0), kann der Bildserver auch diese nutzen; die Q4-GGUF braucht jedoch weniger Speicher.
3. **Yeufonic neu starten und auswählen:** Starte Yeufonic gemäß der Tabelle oben neu und wähle unter **Einstellungen → Take-Bilder: Modell** *FLUX 3 klein*. Die Bildnotiz im Editor zeigt *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, für den Look einer Fotografie und eine 16-GB-Karte.** Brias FIBO 2.0 zeichnet am nächsten an einer echten
Fotografie der Plattenhüllen, nach denen die Bilder gestaltet sind: schärfere Details, eine natürliche Schärfentiefe,
die Farben eines Films und mehr von dem, was die Beschreibung verlangt. Es ist eine optionale Installationsauswahl
(standardmäßig nicht angehakt). **Seine Lizenz ist CC BY-NC 4.0: nur nichtkommerzielle Nutzung.** Die Lizenz von
FLUX 3 erlaubt jemandem unter ihrer Umsatzgrenze, das Gezeichnete kommerziell zu nutzen; bei FIBO braucht jede
kommerzielle Nutzung, auch ein Cover für einen Song, den du verkaufst, eine Vereinbarung mit Bria. Lies die Lizenz,
bevor du es nutzt.

- **So installierst du es:**
  - **Windows:** Hake **FIBO 2.0 (take pictures)** auf der Komponentenseite des Installers an (oder führe `setup.ps1 -Fibo` aus).
  - **Linux:** Wähle **FIBO 2.0**, wenn `yeufonic setup` fragt (oder führe `yeufonic setup --picture-model fibo2` aus).
  - **Mac:** Antworte mit Ja, wenn die Einrichtung nach FIBO 2.0 fragt, oder führe `setup.sh --fibo` aus (volle Genauigkeit BF16, ~28 GB, erfordert 32 GB+ Arbeitsspeicher).
  - **Docker:** Führe `sh scripts/fetch-models.sh --fibo` aus, dann `docker compose restart app`.
- **Festplatte:** etwa 15,6 GB auf NVIDIA (Modell, Turbo-Zusatz, Qwen3-VL-Textencoder und FLUX.2-VAE — etwa 10,4 GB, wenn der Encoder von FLUX 3 und das VAE des 4B bereits installiert sind). Etwa 28 GB in voller Genauigkeit auf einem Mac.
- **Videospeicher:** etwa 12,5 GB beim Zeichnen, also eine 16-GB-Karte. Eine kleinere Karte lagert einen Teil aus, was
  viel langsamer ist.
- **Zeit:** mit dem Turbo-Zusatz etwa so lange wie FLUX 3. Ohne ihn zeichnet FIBO mit seinen eigenen Einstellungen,
  etwa achtmal so lange.
- **Die Hülle:** von FIBO gezeichnet hat der Rand um die Fotografie keine dünne dunkle Linie; FIBO zeichnete sie als
  dicke Balken und einen Kasten um den Titel.
- **Engine:** nur die ComfyUI-Engine.

1. **Das Modell,** von [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), ohne Anmeldung, in den Ordner
   `diffusion_models`: `fibo2_dev_int8_convrot.safetensors` (8,4 GB, die übliche Wahl bei einer NVIDIA-Karte) oder
   `fibo2_dev_bf16.safetensors` (16,5 GB, volle Genauigkeit, für einen Mac).
2. **Sein Turbo-Zusatz,** von derselben Seite, in den Ordner `loras`:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). Er ist kein Stil-LoRA und wird nicht als solches angeboten.
3. **Sein Textencoder,** falls FLUX 3 nicht installiert ist: `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB) oder
   `qwen3vl_4b_bf16.safetensors` (8,9 GB, für einen Mac), von derselben Seite, in den Ordner `text_encoders`.
4. **Lass die App sie sehen, und wähle es:** Starte Yeufonic neu (mit Docker `docker compose restart app`) und setze dann
   **Take-Bilder: Modell** in den Einstellungen auf *FIBO 2.0*. Die Notiz zum Bild im Editor sagt *drawn by FIBO 2.0
   on this PC*.

**Um mit einer externen LLM zu zeichnen,** öffne die Einstellungen und setze **LLM für Songtexte & Stil-Tags** auf die
[externe LLM](#external-llm), mit ihrer **API-URL**, ihrem **API-Schlüssel** und ihrem **Modell**, wie für Songtexte. Der Anbieter muss ein Bild-
modell haben: Gemini hat eines (`gemini-3.1-flash-image` wird benutzt, wenn du kein anderes nennst), und ein OpenAI-kompatibler
Anbieter wird nach `gpt-image-1` gefragt. Die App fragt den Anbieter im Hintergrund nach seiner Modellliste,
wenn die App startet, wenn sich diese Einstellungen ändern und alle paar Stunden, und zeichnet dort erst, wenn die Liste
das Bildmodell enthält.

Mit keinem von beiden sagt **Take-Bilder** in den Einstellungen **Keine Bilder: der Standardhintergrund**, mit einer Zeile, wie man sie
bekommt, und die Wahl, welche zu machen, kann nicht getroffen werden.
Richte eines ein, und sie gehen an: Bilder werden dann für die Takes gemacht, die du ab da machst.

#### Bilder in den Einstellungen verwalten {#managing-pictures-in-settings}

| Einstellung | Bewirkt |
|---|---|
| **Take-Bilder** | *Für jeden neuen Take eins machen* (der Standard, wo etwas zeichnen kann) oder *Nur auf Anfrage*, wo ein Take den Standardhintergrund behält, bis du eins über sein Quadrat oder die Schaltfläche Bild im Editor machst. Die Einstellungen darunter formen ein Bild in beiden Fällen. Es heißt *Keine Bilder*, solange hier nichts zeichnen kann. |
| **Take-Bilder: gezeichnet von** | *Dieser PC, wenn klein installiert ist, sonst die externe LLM* (der Standard), *Dieser PC (das Modell unten)* oder *Das Bildmodell der externen LLM*. Welches klein auf diesem PC zeichnet (FLUX.2 klein 4B oder 9B oder FLUX 3 klein), wird unter **Modell** gewählt. FIBO 2.0 wird ebenfalls dort gewählt. |
| **Take-Bilder: Modell** | *FLUX.2 klein 4B* (der Standard), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0* oder *9B, wo seine Dateien installiert sind, sonst 4B*. Nur für auf diesem PC gezeichnete Bilder. Der 9B und FLUX 3 werden nie für dich installiert; *FIBO 2.0* ist eine optionale Installationsauswahl (nur für nichtkommerzielle Nutzung): siehe [FLUX.2 klein 9B und FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) oben. Wird eines verlangt, ist aber nicht da, zeichnet ein anderes, und die Einstellungen sagen, welches. |
| **Take-Bilder: beschrieben von** | wer den Bild-Prompt schreibt, aus dem Titel des Takes, dem Kunststil unten, seinem Stil und seinem Text (bis zu 50 Zeilen). *Lokales Gemma, wenn installiert, sonst der Take selbst* (der Standard), egal wer zeichnet. *Lokales Gemma*: auf diesem PC geschrieben; braucht die Option Songtext-Entwürfe. *Aus dem Take selbst*: keine LLM; eine Beschreibung aus Titel, Stil und ersten Worten des Takes, am schnellsten, und nichts wird dafür verschickt. Oder die *Externe LLM*, eine Anfrage pro Bild; ist sie nicht erreichbar oder wechselst du für die Sitzung zu lokalen LLMs, schreibt Gemma sie stattdessen, wenn es installiert ist. |
| **Take-Bilder: Kunststil** | wie das Bild aussehen soll, an die LLM gegeben, die den Bild-Prompt schreibt (ausgegraut, wenn der Take sich selbst beschreibt). Standardmäßig ein abstraktes, surrealistisches Design im Stil von Albumcovern der 1970er und 1980er, ohne Text oder Menschen. Gibst du einen eigenen Kunststil ein, werden das eingebaute Hipgnosis-Briefing und die Vinyl-Ringabrieb-Anweisungen weggelassen, sodass dein Stil das gesamte Bild bestimmt. Geleert geht es zum Standard zurück. |
| **Take-Bilder: dein eigener Prompt** | Wörter für den Bild-Prompt jedes Bildes, etwa *salt marsh, overcast*, bis zu 512 Zeichen. Leer (der Standard): keine. |
| **Take-Bilder: Verwendung des eigenen Prompts** | wie **dein eigener Prompt** verwendet wird: *Kombiniert* (der Standard, dem LLM-Prompt vorangestellt) oder *Direkt zeichnen* (unverändert direkt an das Bildmodell gesendet, ohne LLM, Kunststil und Abnutzungsspuren). |
| **Take-Bilder: Songtitel auf dem Bild** | *Aus* (der Standard) oder *An*: Der Titel des Songs wird fett auf das Cover geschrieben, in Groß- oder Kleinbuchstaben, wie du ihn geschrieben hast, selbst wenn er der Name eines Künstlers ist (das Bild selbst wird trotzdem ohne ihn beschrieben). Meist wird das Bild von einer dünnen dunklen Linie in einem gebrochen weißen Rand gerahmt, wie auf vielen Hüllen der 1970er, mit dem Titel zentriert in einem tieferen Band oben oder unten. Etwa eines von fünf hat keinen Rand: Der Titel steht über dem Bild, in einer Ecke oder zentriert oben oder unten, in einer gedämpften Farbe aus dem Bild, und die LLM wird gebeten, diesen Teil des Bildes dafür frei zu halten. All das wird für jedes Bild zufällig gewählt. FLUX.2 klein schreibt ihn womöglich nicht ganz richtig. Nur, wenn eine LLM den Bild-Prompt schreibt. |
| **Take-Bilder: Bildmodell** | welches Modell des Anbieters zeichnet. Nur für von der externen LLM gezeichnete Bilder (wähle es unter **Gezeichnet von**; sonst ausgegraut), und leer für das übliche des Anbieters, was fast immer das ist, was du willst. |

Mit installiertem FLUX.2 klein und den Einstellungen, wie sie kommen, entstehen Bilder also vollständig auf diesem PC, selbst
wenn die externe LLM deine Songtexte schreibt: Gemma schreibt jeden Bild-Prompt, wo Songtext-Entwürfe installiert sind, und
ohne es entsteht die Beschreibung aus dem Take selbst, ohne LLM, was keine Zeit kostet. Wähle *Das Bildmodell der externen
LLM*, damit stattdessen der Anbieter sie zeichnet, oder setze **beschrieben von** auf *Aus dem Take selbst* für die
schnellsten Bilder oder auf *Externe LLM* (eine Anfrage pro Bild).

#### Das Bild eines Takes im Editor {#a-take-s-picture-in-the-editor}

Das Symbol **Bild** in der oberen Zeile des Editorfensters, neben den anderen Schaltflächen des Takes, zeigt das Bild mit zwei Möglichkeiten:

- **Ein neues Bild machen** macht es im Hintergrund neu.
  - **Ein neues Bild mit neuem Prompt machen**, hier daneben, unter dem ganzen Bild, im Bildmenü des Visualizers und auf einer Karte ohne Bild, steht standardmäßig auf **Diesen Prompt direkt zeichnen** (unverändert direkt an das Bildmodell gesendet, ohne LLM, Kunststil und Einstellungs-Prompt) und bietet einen Umschalter zu **Als Kunststil verwenden** (gilt nur für dieses Bild anstelle von *Take-Bilder: Kunststil* in den Einstellungen, die unverändert bleiben).
- **Den Standardhintergrund verwenden** nimmt es endgültig weg: Für diesen Take wird kein Bild mehr gemacht, außer du bittest darum. Das Bild, das er hatte, bleibt bei den früheren Covern des Takes, sodass es sich zurückholen lässt.

Klicke dort auf das Bild, um es ganz zu sehen, so groß, wie das Fenster erlaubt; ein Klick irgendwo oder Escape legt es weg und lässt den Editor, wie er war. Das ganze Bild hat dieselben zwei Möglichkeiten darunter: Wähle dort **Ein neues Bild machen**, und das Bild bleibt stehen, während das neue entsteht, mit dem, was gerade passiert, zwischen den Schaltflächen, und wechselt dann zum neuen, wenn es fertig ist.

Auf der Karte eines Takes zeigt das Quadrat oben links das Bild, wenn du darauf zeigst. Ein Take ohne Bild bietet dort stattdessen **Ein neues Bild machen** an, wo dieser PC Bilder machen kann.

#### Das Artwork-Studio {#the-artwork-studio}

Das Artwork-Studio gestaltet das Bild eines Takes: woraus das Bild gezeichnet wird, Text darüber, wer es zeichnet, und die früheren Bilder des Takes. Öffne es mit **A** bei einem gewählten Take, mit **Artwork-Studio (A)** im Bildmenü des Editors oder mit **Feinabstimmen (A)** unter dem Bild einer Karte. **A**, Escape, × oder ein Klick daneben schließt es. Hast du Text aufs Cover gesetzt und nicht gespeichert, fragt es vorher. Escape in einem Textfeld verlässt nur das Feld.

Das Bild füllt die Mitte des Fensters. Klicke darauf, um es ganz zu sehen; solange Text darauf ungespeichert ist, zeigt die Vollansicht es so, wie das Studio es zeigt. Das Abzeichen neben dem Namen des Takes sagt, wie es um das Cover steht: **Bereit** so, wie es erstellt oder hochgeladen wurde, **Bearbeitet** mit gespeichertem Text, **Geerbt** vom Take, in dem es liegt, **Standard** für den Standardhintergrund, **Leer**, wenn es noch keins gibt. Oben macht **Hochladen** eine Bilddatei zum Cover, **Herunterladen** speichert das Cover so, wie du es siehst, als PNG, und **Standardhintergrund** nimmt das Bild vom Take.

Der Tab **Prompt** sagt, woraus das Bild gezeichnet wird, auf eine von zwei Arten:

- **Geführt** baut den Prompt für dich:
  - **Standard-Hipgnosis-Stil** zeichnet im Plattenhüllen-Stil der App oder in deinem eigenen, falls die Einstellungen einen haben (der Tab zeigt, welcher). Schalte ihn aus, um **Dein Kunststil** einzutippen, oder lass das leer, dann folgt das Bild nur dem Song.
  - **Den Titel das Bild inspirieren lassen**, **Song-Stil einbeziehen** und **Songtext einbeziehen** wählen, woraus die Beschreibung gemacht wird.
  - **Weitere visuelle Vorgaben** fügt eigene Details hinzu: eine Farbpalette, einen Kamerawinkel, Gegenstände.
  - **Prompt zum Prüfen und Bearbeiten entwerfen** schreibt den Prompt, ohne zu zeichnen, und verschiebt ihn nach Direkt, um ihn vor dem Zeichnen zu ändern.
- **Direkt** schickt deinen Prompt so ans Bildmodell, wie er dasteht. **Aus dem Take entwerfen** schreibt einen zum Anfangen, **Letzten laden** holt den Prompt des aktuellen Bildes zurück, und **Leeren** leert das Feld. Alles lässt sich rückgängig machen.

Unter beiden bittet **Vom Bildmodell beschriftet** das Modell, einen Titel ins Bild zu zeichnen, an der Stelle und mit den Wörtern, die du wählst. Das Modell zeichnet die Buchstaben, sie können also falsch geschrieben herauskommen: Für genaue Wörter nimm den Tab Text. **Hüllenverschleiß** gibt dem Bild den Look einer abgenutzten Plattenhülle. Geführt hat dazu **Auto**, abgenutzt, wenn der Song wie eine alte Platte klingt; Direkt hat nur Aus und Ein, da dein Prompt so verwendet wird, wie er dasteht.

Der Tab **Text** legt Text über das Bild, ohne es neu zu zeichnen. Seine Tabs halten den **Titel** und die Zeile **Künstler**, und **+** fügt weitere Zeilen hinzu; gib jeder Schrift, Größe, Abstand, Farbe, Schatten, Kontur und Hinterlegung. **Schnelle Layouts** setzen beide Zeilen für dich (Klassisch, Hüllenband, Minimal; Leeren nimmt den Text weg), jedes lässt sich rückgängig machen, und ein Layout, zu dem du zurückkehrst, ist so, wie du es verlassen hast. Eine leere Zeile Titel oder Künstler bietet den Titel des Takes oder den zuletzt getippten Künstler an; klicke hinein, um ihn zu übernehmen, und bearbeite ihn von dort. Ziehe den Text auf dem Bild oder wähle einen von neun Ankerpunkten. **Hüllenrand** rahmt das Bild in eine cremeweiße 70er-Hülle oder einen dunklen Galerierahmen. Über dem Bild wechseln **Mit Text** und **Sauberes Bild** zwischen beiden. Jede Änderung kommt sofort aufs Cover; das saubere Bild und das Layout werden behalten, sodass sich der Text wieder ändern oder mit **Zum sauberen Bild zurück** entfernen lässt. Auf einem Take ohne Bild bleibt der Text als Layout und kommt auf das Bild, sobald eines erstellt oder hochgeladen wird. Unter **Sauberes Bild** speichert **Herunterladen** das Bild ohne Text. **Für andere Takes verwenden…** setzt diesen Text auf die angehakten anderen Takes des Bereichs, jeden mit seinem eigenen Titel. Nicht angehakte Takes verlieren ihren Text, nach Rückfrage; **Alle** und **Keins** haken alle an oder ab.

Ein neues Bild bekommt den Text, den du im Studio hattest; entferne ihn im Tab Text, wenn das Bild ohne Text bleiben soll.

Der Tab **Modell** wählt, wer den Prompt schreibt und wer zeichnet, für dieses Bild: **Prompt-Schreiber (LLM)**, **Bildgenerator**, das lokale Zeichenmodell oder das externe Bildmodell, und einen **Seed**. Ein eingetippter Seed gilt für jedes Bild, bis du ihn leerst: Derselbe Prompt ergibt dann dasselbe Bild, woran die Zeile unter **Artwork erstellen** erinnert. **Letzter** setzt den Seed des aktuellen Bildes wieder ein. **Einfarbigen weißen Rand abschneiden** nimmt gleichmäßige weiße Ränder von einem Freisteller. **Zum Standard für jeden Take machen** speichert Prompt-Schreiber, Bildgenerator und Modelle in den Einstellungen.

**Artwork erstellen** zeichnet mit all dem ein neues Bild. Kann nichts zeichnen, sagt die Zeile darunter, warum.

**Frühere Cover** am unteren Rand hält die früheren Bilder des Takes, das neueste zuerst. Zeige auf eins, um es größer zu sehen, und klicke darauf, um es wieder zum Cover zu machen: Das ersetzte Cover kommt zu den anderen, gespeicherter Text bleibt bearbeitbar. Das × entfernt eins, mit ein paar Sekunden zum Rückgängigmachen. Bis zu zwölf werden behalten; darüber hinaus fällt das älteste weg. Ein neues Bild, ein Upload, ein wiederhergestelltes Cover und **Standardhintergrund** behalten alle das Cover, das sie ersetzen, hier.

### Takes vergleichen {#comparing-takes}

Hake zwei bis sechs Takes an und drücke **Vergleichen** (es erscheint neben Alle auswählen, sobald zwei angehakt sind, und wartet auf Takes, die noch rendern). Die Takes stapeln sich in einem Fenster an einer gemeinsamen Position:

- Drücke **1** bis **6** oder klicke einen an, um zu wechseln: Er macht an derselben Stelle im Song weiter, spielend oder pausiert.
- **Leertaste** spielt und pausiert, und die Pfeile springen 5 Sekunden.
- Der Stern markiert den, der dir lieber ist.
- **Lautheit angleichen** dreht die lauteren Takes auf den leisesten herunter, da ein lauterer Take meist besser klingt.
- **Namen verbergen** mischt die Takes und nennt sie Take A, B, C für einen Blindtest.
- Jeder Take wird vollständig geladen, bevor **Abspielen** bereit ist, sodass ein Wechsel sofort und ohne Lücke geschieht.

### Der Player {#the-player}

Die Player-Leiste bleibt in der Bibliothek, in Playlists, im Editor und in Jam unten am Bildschirm sichtbar — das Öffnen oder Schließen von Editor oder Jam unterbricht die Wiedergabe nie. Klicke oder ziehe auf der Wellenform, um zu springen. Zurück und Weiter gehen die Karten in der angezeigten Reihenfolge durch (in Jam die Durchgänge im Roll-Verlauf).

**Abspielen beim Rendern.** Ein neuer Song oder ein Jam-Durchgang wird schon abgespielt, während der Rest noch entsteht: Was dir nicht gefällt, kannst du abbrechen, ohne darauf zu warten. Läuft gerade etwas anderes, spielt es weiter, und der neue Song wartet mit **Abspielen** auf seiner Karte. Im schon vorhandenen Teil kannst du springen, und seine Länge ist geschätzt (~), bis er fertig ist. Ausschalten lässt es sich in den **Einstellungen** unter **Audio, Takes & Stems**. Eine aufgenommene Stimme und die Gesangsharmonie kommen erst am Ende dazu, du hörst sie also, wenn der Song fertig ist.

**Zum aktuellen Titel springen.** Ein Klick auf den Titel-Link unten links bringt dich immer direkt zum aktuell spielenden Take in seinem Space (und schließt Editor oder Jam, falls offen) — oder öffnet wieder die Jam-Seite, auf der der spielende Jam-Durchgang erstellt wurde. Während Audio läuft, pulsiert der Link sanft, um zu zeigen, dass er anklickbar ist.

**Einen Teil wiederholen.** Drücke **A–B** am Anfang eines Teils, etwa eines Refrains, und noch einmal an seinem Ende: Der Teil wird in der Wellenform hinterlegt und läuft in Schleife. Ein weiteres **A–B** gibt ihn wieder frei. Ein anderer Take beginnt ohne gesetzten Teil.

**C, J und A.** Sobald ein Take gewählt ist, erscheinen **C**, **J** und **A** unten links neben **?**, **M** und **V**: **C** schaltet einen live beat-getrackten Woodblock-Klick über der Wiedergabe ein oder aus (folgt dem tatsächlichen Beat-Timing des Audios auf der CPU, mit **Lautstärke der Klick-Spur** von 20 % bis 200 % in den Einstellungen unter Audio, Takes & Stems), **J** öffnet den Take in Jam, **A** in seinem Artwork-Studio, wie die Tasten. **C** leuchtet, solange der Klick aktiv ist, **J**, wenn der Take Jam-Durchgänge hat, **A**, wenn er ein Bild hat.

**Wie der Klick klingt.** Jeder Klick klingt gleich. **Betonung im Klick-Track** in derselben Einstellungsgruppe gibt dem ersten Schlag jedes Takts einen höheren Klick; die Takte werden ohne Kenntnis der Taktart gefunden und können daher an der falschen Stelle liegen. **Klicks pro Schlag** auf zwei fügt in der Mitte zwischen zwei Schlägen einen Klick hinzu, für einen langsamen Song oder einen in halber Geschwindigkeit erkannten Beat. Beides gilt auch für einen gespeicherten Klick-Track.

**Das Ende ausblenden.** Endet ein Take abrupt, drück den Ausblenden-Knopf ganz rechts im Player: Der Take wird über seine letzten Sekunden ausgeblendet, so lang wie unter Einstellungen → Audio, Takes & Stems (**Länge der Ausblendung am Ende**) eingestellt. Ein kleines Fenster öffnet sich, um die Länge zu ändern, oder entferne das Häkchen bei **Ausblenden**, um es abzuschalten. Jeder Take behält seine eigene. Nichts wird ins Audio des Takes geschrieben: Du hörst die Ausblendung beim Abspielen, und eine als FLAC, WAV, MP3, Video oder für eine DAW gespeicherte Datei hat sie.

| Taste | Bewirkt |
|---|---|
| Leertaste | abspielen oder pausieren |
| Links, Rechts | fünf Sekunden zurück oder vor |
| Shift+Links, Shift+Rechts | der vorige oder nächste Take; in der Ansicht Playlists der vorige oder nächste Song der Playlist |
| Hoch, Runter | Lautstärke |

Die Medientasten des Systems funktionieren auch. Die eigenen Tasten des Takes stehen unter [Tastenkürzel](#hot-keys).

### Der Audio-Visualizer und synchronisierter Text {#the-audio-visualizer-and-synced-lyrics}

Drücke **Visualizer** in der Transportleiste (oder **V**), um die Vollbild-Bühne des Visualizers zu öffnen.

Die Bühne zeigt Audio-Visualisierungen in Echtzeit, synchron zum Abspielen:

- **Visualizer-Modi:** Wähle in der oberen Leiste aus zwölf verschiedenen Visualizern:
  - *Yeufonic:* Das Logo selbst, atmend — die Kachel glüht mit dem Bass und weitet sich auf dem Schlag, jeder Gabelarm ist eine Anzeige mit seiner eigenen Hälfte des Spektrums, und der grüne Punkt flammt auf dem Schlag auf.
  - *Wellenband:* Schwebende harmonische Doppelbänder als reaktive Wellen.
  - *Polarlicht:* Wogende Vorhänge ätherischen Nordlichts, die auf mittlere und hohe Frequenzen reagieren.
  - *Kosmischer Nebel:* Sternenfeld und wirbelnder interstellarer Partikelnebel, im Takt pulsierend.
  - *Kaleidoskop:* Radiale geometrische Symmetrien, die mit dem musikalischen Tempo pulsieren.
  - *Neon-Gitter:* Retro-futuristische Synthwave-Drahtgitterfläche in Perspektive, die zu Basslinien wogt.
  - *Flüssige Verzerrung:* Fließende harmonische Wellenverschiebung einer Oberfläche.
  - *Partikelschwarm:* Gravitative Partikelhaufen, die bei Schlagzeugtreffern zerstreuen.
  - *Hi-Fi-Spektrumbalken:* Mehrband-Spektrumanalysator mit physikalisch schwebenden, abklingenden Spitzenkappen.
  - *Artwork:* Das Bild des Takes, groß, mit seinem Titel darunter, über einer weichen Kopie seiner selbst, die sich mit der Musik bewegt. Ein Take ohne Bild zeigt die Yeufonic-Szene, bis eins gemacht ist.
  - *Video:* Das [Musikvideo](#music-videos) des Takes, wo es eins gibt. Eine Leiste darunter zeigt, wie weit es gespielt hat; klicke darauf, um dorthin zu springen.
  - *Keins:* Nur das Bild des Takes, unbewegt, auf dunklem Grund, oder das Yeufonic-Zeichen, wenn er keins hat. Nichts bewegt sich: für einen Computer, dem die anderen Szenen zu viel sind.
- **Hinter den Szenen:** Die Szenen Artwork, Yeufonic, Mandala, Gitter, Flüssig und Balken spielen über dem Bild des Takes, sanft mit der Musik bewegt, wo der Take eines hat. Darüber kann sich auch etwas bewegen, in den eigenen Farben des Bildes: *Atem* (das Bild allein), *Lichtstrahlen*, die sich aus der Mitte drehen, *Wellen*, die auf dem Schlag ausgesandt werden, *Treibende Farbe*, *Tiefe* (weitere Kopien des Bildes, die sich gegeneinander drehen) oder ein *Spektrum-Halo*. Jede Szene beginnt mit ihrem eigenen (treibende Farbe hinter Artwork, der Halo hinter Mandala, Strahlen hinter Gitter, Wellen hinter Flüssig, das Bild allein hinter Yeufonic und Balken); drücke **B**, um sie durchzugehen, und die Szene merkt sich deine Wahl.
- **Die Wellenform:** Unter den Szenen Yeufonic und Artwork zeigt die Wellenform des Takes, wie weit der Song gespielt hat; klicke darauf, um dorthin zu springen.
- **Albumcover und Vinyl-Dynamik:** Zeigt das Albumcover des Takes im Stil von Hipgnosis in einer interaktiven 3D-Hülle, die sich mit der Zeigerbewegung neigt und kreist. Eine realistische Vinylplatte dreht sich mit 33⅓ U/min und gleitet bei Basstreffern aus der Hülle, begleitet von holografischem Schimmer und schlagreaktiven Schockwellenringen. Wechsle die Modi mit der Schaltfläche **Artwork**: *Hülle*, *Aura* (verschwommener Hintergrund) oder *Aus*.
- **Ein neues Bild:** Ein Klick auf die Bild-Schaltfläche oben rechts öffnet in jeder Szene ein Menü mit denselben drei Möglichkeiten wie in der Vollansicht (**Ein neues Bild machen**, **Ein neues Bild mit neuem Prompt machen** und **Den Standardhintergrund verwenden**). Es zeigt während der Erzeugung den Live-Status an, pulsiert, bis das neue Bild übernimmt, funktioniert im Vollbild und entfernt das Artwork beim Zurücksetzen auf den Standardhintergrund sofort.
- **Textanzeige:** Drücke **Shift+L** oder klicke **Text**, um das eigenständige, scrollbare Textfeld ein- und auszublenden. Zieh es an der Leiste oben aus dem Weg; es bleibt, wo du es hinlegst, und ein Doppelklick auf die Leiste legt es zurück.
- **Mini-Player-Band:** Während der volle Visualizer geschlossen ist, spielt ein reaktives Mini-Doppelwellen-Band in der unteren Transportleiste. Es lässt sich in **Einstellungen → Darstellung** umschalten.
- **Mastering-Rack im Visualizer:** Drücke jederzeit **M** im Visualizer, um das Mastering-Rack über der Bühne zu öffnen oder zu schließen; **Escape** schließt zuerst das Rack, bevor der Visualizer geschlossen wird.
- **Karaoke-Visualizer und synchronisiertes Textfenster:** Wähle **Karaoke** in der oberen Leiste für eine 3-zeilige Mitsing-Bühne mit sanftem Ein- und Ausblenden der aktiven Zeile, einer Fortschrittslinie und einem 4-Punkte-Vorzähler. Funktioniert sowohl bei Karaoke-Begleitspuren als auch bei normal gesungenen Songs und Covers. Klicke oben rechts (oder in der Songtext-Leiste der Seite **Bearbeiten**) auf **Mit Audio synchronisieren**, um den Text in über 1.130 Sprachen per Forced Alignment direkt an der Gesangswellenform auszurichten (falls das 1,2 GB große MMS-FA-Modell noch nicht installiert ist, fragt Yeufonic vorher nach); hat ein Take Text und eine Partitur, aber noch keine synchronisierten Zeitmarken, richtet eine direkte Schaltfläche **Text zuordnen** sie im Hintergrund aus. Ist ein Hilfsgesang vorhanden (aus einem per Stem hochgestuften Karaoke-Take, beim Vorhören eines `instruments`-Stems oder aus der Quellstimme eines Karaoke-Covers), erscheint oben rechts ein Umschalter für den **Hilfsgesang** mit einem beim Überfahren öffnenden Mischpult-Balance-Fader (Standard 33 %, Doppelklick zum Zurücksetzen), um den Originalgesang als Mitsing-Hilfe beizumischen. In allen anderen Szenen hebt das verschiebbare **Text**-Fenster die gesungene Zeile ebenfalls automatisch hervor und scrollt mit.

### Playlists und Lieblingssongs {#playlists-liked-songs}

Klicke **Playlists** in der oberen Leiste, um zur Ansicht Playlists zu wechseln.

- **Zweispaltiges Layout:** Die linke Spalte listet deine Playlists neben den angehefteten System-Playlists **Gefällt mir** und, sobald Musikvideos eingerichtet sind, **Videos**, mit der Gesamtzahl der Songs. Die Hauptspalte zeigt den Kopf der aktiven Playlist (hochaufgelöstes Artwork, Titel, Beschreibung, Gesamtzahl der Songs und Dauer) und die Trackliste.
- **Automatische Synchronisierung der Favoriten:** Jeder Take, der in der Bibliothek in einem beliebigen Bereich einen Stern bekommt, erscheint automatisch in der Playlist Favoriten. Den Stern zu entfernen nimmt ihn aus der Playlist Favoriten.
- **Videos:** Jeder Take mit einem [Musikvideo](#music-videos) ist in der Playlist **Videos**, die die Videos selbst abspielt. Ziehe am Rand des Bildes, um es größer oder kleiner zu machen, und drücke **V**, um im Visualizer an derselben Stelle weiterzuschauen.
- **Zur Playlist hinzufügen:** Drücke **P** oder klicke das Symbol **Playlist** auf einer Take-Karte, um die Playlist-Auswahl zu öffnen, die Zugehörigkeit zu Playlists umzuschalten oder eine neue Playlist anzulegen. **Escape** schließt die Auswahl.
- **Interaktives Sortieren und Suchen:** Klicke einen Spaltenkopf (**Titel**, **Dauer** oder **Hinzugefügt**), um mit Richtungsanzeige zu sortieren und die Reihenfolge per Klick umzukehren, und filtere Tracks mit dem Suchfeld neben **Zufallswiedergabe**.
- **Zum Bereich in der Bibliothek springen:** Klicke den Titel eines Songs in der Trackliste der Playlist, um sofort zur Bibliotheksansicht zu wechseln, den Bereich zu öffnen, in dem dieser Take lebt, und seine Karte hervorzuheben.
- **Tastenkürzel in Playlists:** Take-spezifische Tasten werden in der Ansicht Playlists ignoriert, um ungewollte Änderungen zu vermeiden, außer **M** (Mastering-Rack), das auf den gerade spielenden oder geladenen Track wirkt, neben den üblichen Transporttasten (**Leertaste**, Pfeile, **?** und **L**).
- **Durchgehendes Abspielen und Zufall:** Klicke **Abspielen** im Kopf der Playlist, um ab Track 1 zu hören, oder **Zufallswiedergabe** für zufällige Reihenfolge. Das Abspielen geht automatisch zum nächsten Track der Playlist weiter, wenn ein Song endet.

### Desktop-Fenster {#desktop-windows}

Jeder Editor, jedes Studio und jedes Werkzeugfenster (Editor, Partitureditor, Jam, Artwork-Studio, Verfeinern, Rekorder, Mastering-Rack, Custom Theme Builder, Systemprotokolle, Einstellungen, Speicher und mehr) verhält sich wie ein frei schwebendes Desktop-Fenster über der dauerhaften Player-Leiste:

- **Verschieben und Größe ändern:** Ziehe ein beliebiges Fenster an seiner hervorgehobenen oberen Titelleiste oder ändere seine Größe an einer der acht Kanten und Ecken. Mehrspaltige Arbeitsbereiche ordnen sich automatisch neu an, wenn sie schmaler gezogen werden.
- **Andocken und maximieren:** Ziehe ein Fenster an den linken oder rechten Bildschirmrand, um es auf halbe Breite anzudocken, ziehe es an den oberen Rand (oder doppelklicke auf seine Titelleiste), um es über dem Player zu maximieren, und ziehe ein maximiertes oder angedocktes Fenster weg, um seine vorherige Größe wiederherzustellen.
- **Einheitliche Fenstersteuerungen:** Jedes Fenster hat drei runde Schaltflächen in der oberen rechten Ecke: **Minimieren** (bernsteinfarbenes `-`), **Maximieren / Wiederherstellen** (grünes `□`) und **Schließen** (rotes `×`). Sobald ein Fenster verschoben oder in der Größe geändert wurde, erscheint daneben ein kleines **Zurücksetzen**-Symbol, um die Standardposition wiederherzustellen; Positionen und Größen werden automatisch im Browser-Speicher gemerkt.
- **Wechsel zwischen mehreren Fenstern:** Mehrere Fenster (etwa **Verfeinern** und das **Mastering-Rack** oder **Editor** und **Partitureditor**) können gleichzeitig geöffnet bleiben. Ein Klick an eine beliebige Stelle in einem Fenster holt es nach vorn, und direkt über dem Player erscheint eine linksbündige Fensterleiste, sobald zwei oder mehr Fenster geöffnet sind oder ein Fenster minimiert ist (klicke auf einen Hintergrund- oder minimierten Tab, um ihn nach vorn zu holen, oder klicke auf den aktiven Tab, um ihn zu minimieren). Ein Druck auf **M**, **R**, **J**, **A** oder **L** (oder ein Klick auf die passende Schaltfläche in der Player-Leiste) holt ein bereits im Hintergrund geöffnetes Fenster zuerst nach vorn und schließt es erst beim erneuten Drücken im Vordergrund.

### Tastenkürzel {#hot-keys}

Auf der Hauptseite wirken einzelne Tasten auf den **gewählten Take**: den im linken Bereich. Klicke seine Karte, um
ihn zu wählen. Jede Taste tut, was ihre Schaltfläche tut, also fragt eine Taste, die löschen würde, zuerst, und ein Take,
der nicht tun kann, was eine Taste verlangt (etwa Variationen bei einem Take ohne Partitur), hinterlässt eine Zeile in der Status-
leiste, die sagt, warum.

| Taste | Bewirkt |
|---|---|
| Leertaste | abspielen oder pausieren |
| Links, Rechts | fünf Sekunden zurück oder vor |
| Shift+Links, Shift+Rechts | der vorige oder nächste Take; in der Ansicht Playlists der vorige oder nächste Song der Playlist |
| Hoch, Runter | Lautstärke |
| M | das Mastering-Rack für den Take öffnen (funktioniert in der Bibliothek, in Playlists, im Editor, in Jam und im Visualizer); erneut, um es zu schließen |
| E | den Take im Editor öffnen |
| J | den Take in Jam öffnen |
| R | den Take in Verfeinern öffnen (holt Verfeinern nach vorn, wenn es hinter einem anderen Fenster geöffnet ist, oder schließt es im Vordergrund) |
| A | das Artwork-Studio des Takes öffnen; nochmals zum Schließen |
| I | die Details des Takes: alles, womit er gemacht wurde, in Worten, mit **Kopieren** |
| N | den Take normalisieren oder es rückgängig machen, wenn er normalisiert ist |
| V | den Visualizer öffnen oder schließen |
| Shift+V | Variationen |
| T | Mehr ausprobieren |
| S | dem Take einen Stern geben oder ihn entfernen |
| P | den Take zu einer Playlist hinzufügen |
| D | den Take löschen, nach Rückfrage, wie sein Papierkorb |
| L | die Logs; erneut zum Schließen |
| Shift+L | den Text im Visualizer ein- und ausblenden |
| B | im Visualizer, was sich hinter einer Szene über dem Bild des Takes bewegt |
| F | Vollbild umschalten |
| ? | die Tastenkürzel zeigen oder verbergen; erneut, um zu schließen |
| Escape | das vordere Fenster schließen: das Mastering-Rack (auch über dem Visualizer oder Editor), den Visualizer, die Logs, dann den Editor oder jedes andere Fenster |

Die Buchstabentasten tun nichts, während du in einem Feld tippst, während ein Fenster vorne offen ist, oder wenn Ctrl,
Alt oder die Windows- oder Befehlstaste gedrückt ist, sodass die eigenen Kürzel des Browsers (Ctrl+L, Ctrl+S und die übrigen)
weiter funktionieren. Der Tipp einer Schaltfläche nennt ihre Taste, wie in **Variationen (Shift+V)**. Drücke jederzeit **?**, um die Liste der Tastenkürzel anzuzeigen.

Editor und Jam teilen sich den dauerhaften unteren Player: **Leertaste**, Pfeiltasten, **M** (Mastering-Rack, funktioniert auch im Visualizer), **F** (Vollbild), **V** (Visualizer), **L** (Protokolle) und **?** (Tastenkürzel) funktionieren dort (auch bei geöffnetem Mastering-Rack), während andere take-spezifische Buchstabentasten der Hauptseite vorbehalten bleiben und Eingabefelder unberührt bleiben. In Jam wechseln **Umschalt+Links / Umschalt+Rechts** zwischen den Durchgängen im Roll-Verlauf. Mit **Sync** an springen **0** und **1-9** zum Seed und zu Durchgang #1-#9, **Umschalt+0-9** zu Durchgang #10-#19. Die Pianorolle hat eigene Tasten: siehe [Die Pianorolle](#the-piano-roll).

---

## Einstellungen {#settings}

Drücke **Yeufonic** oben links. Einstellungen liegen auf dem Server, sie folgen dir also in jeden
Browser und überstehen einen Neubau: das Ausgabe-Audioformat für Stems und das Speichern eines Takes, das
Trennungsmodell, wo Stems geschrieben werden, ob Trainings-Checkpoints behalten werden und wie
Instrumentals auf Gesang geprüft werden.

### Speicher {#storage}

**Einstellungen → Speicher** zeigt, wohin der Festplattenplatz von Yeufonic geht, und lässt dich etwas zurückgeben. Das Training eines
Korpus hinterlässt viele Dateien, die nicht wieder gebraucht werden: Kopien für die Engine, die beim Analysieren der Songs entstanden,
das Trainingsset (jeder Song erneut als verlustfreies FLAC geschrieben, größer als das Original) und die Checkpoints,
die unterwegs gespeichert wurden. Das Fenster listet jedes davon mit seiner Größe, **was es ist** und **was das Entfernen
kostet**, und entfernt nur, was du anhakst, nach einer letzten Bestätigung. **Die anhaken, die nichts kosten** hakt
die Kopien an, die bei Bedarf einfach neu gemacht werden.

Ab jetzt analysierte Songs behalten ihren getrennten Gesang als FLAC, dasselbe Audio in etwa halbem Platz. Das
Fenster kann **die vorhandenen WAV-Gesänge umwandeln**: Jeder wird umgewandelt, darauf geprüft, dass er zu genau demselben
Audio dekodiert, und erst dann wird die WAV entfernt. Es läuft im Hintergrund und kann gestoppt werden.

Trainings-Checkpoints verdienen einen zweiten Blick, bevor sie gehen: Jeder ist ein Eintrag in der Liste der Stil-LoRAs, den du
für neue Takes wählen kannst, also nimmt das Entfernen der Checkpoints eines Korpus diese Einträge endgültig aus der Liste. Seine
fertige LoRA bleibt und funktioniert weiter. Das Trainingsset eines Korpus ist anders: Es zu entfernen lässt die LoRA und ihre
Checkpoints in der Liste, und nur ein erneutes Training dieses Korpus braucht es.

**Musikvideos** listet jedes Video jedes Takes auf, die größten zuerst, mit der Größe des Videos und seiner Shots. Hake die gewünschten an, oder drücke **Die nicht benutzten anhaken**, dann **Die Videos entfernen**, oder **Ihre Shots entfernen**, um die Videos selbst zu behalten. Ein Video spielt auch ohne seine Shots, aber sie lassen sich nicht mehr einzeln ändern. Ein fertiges Video wird nur entfernt, wenn du es entfernst. Die Liste darüber bietet die Shots aller fertigen Videos auf einmal an, Reste von nicht fertigen und Bilder, die für Szenen gezeichnet wurden und die kein Take mehr benutzt.

Deine Takes, Songs, fertigen LoRAs und Modelle werden nie zum Entfernen aufgeführt. Die aufbewahrten Gesangs- und Begleithälften vor dem Mix von Takes mit aufgenommener Stimme (die der Gesangs-Bus des Mastering-Racks nutzt) können hier freigegeben werden, ohne dass deine gespeicherten Takes oder Exporte mit Gesangsharmonie beeinträchtigt werden. Alles, was zu einem Korpus gehört, der
trainiert, exportiert oder analysiert wird, wird ausgegraut gezeigt und kann nicht angefasst werden, bis es fertig ist.

Darunter wählt **Automatisch aufräumen**, was Yeufonic für dich entfernt: die Arbeitskopien jedes Songs,
sobald seine Analyse endet (standardmäßig an), das Trainingsset, sobald eine LoRA trainiert hat (standardmäßig aus; der Korpus
braucht dann wieder **Exportieren**, bevor er erneut trainieren kann), und die Trainings-Checkpoints (standardmäßig behalten).

Die eigenen Images und der Build-Cache von Docker liegen außerhalb von Yeufonic und sind hier nicht erfasst; `docker system df` zeigt sie.

### Das YuE2-Modell {#the-yue2-model}

YuE2 gibt es in zwei Größen, und eine Installation hat eine: **volle Qualität**, die wir empfehlen, oder **wenig
Speicher**, eine kleinere Kopie für Grafikkarten mit wenig Videospeicher. **Über** im selben Menü
sagt, welche du hast. Sie wird bei der Installation von Yeufonic gewählt, nicht hier:

- **Unter Windows** führe den Installer erneut aus. Seine Komponentenseite bietet beide Größen an und markiert die
  schon heruntergeladenen. Ein Wechsel lädt beim ersten Mal die andere herunter und behält beide, sodass das Zurückwechseln
  nichts herunterlädt.
- **Mit Docker** holt `sh scripts/fetch-models.sh` die volle Qualität und
  `sh scripts/fetch-models.sh --int8` die mit wenig Speicher. Mit beiden Dateien in `models/checkpoints` nutzt die
  App die volle Qualität, außer `YUE2_CHECKPOINT=int8` ist in `.env` gesetzt.
- **Unter Linux (nativ, ohne Docker)** führe `yeufonic setup` erneut aus (oder `yeufonic setup --int8` / `--bf16`, bzw. `--cpp-model bf16` mit yue2.cpp).

Probiere wenig Speicher, wenn Renderings sehr langsam sind oder der Engine der GPU-Speicher ausgeht. Das Training einer LoRA funktioniert
mit beiden Modellgrößen. Die Einstellung **Training mit dem Low-Memory-Modell (int8)** wählt, welche: aus, nutzt das Training
das Modell in voller Qualität; an, nutzt es das Modell, mit dem die App rendert. Sie ist an, wenn nur das Modell mit wenig Speicher
installiert ist. Die README auf GitHub hat einen Abschnitt, *Choosing a model size*, mit dem, was von jedem zu erwarten ist.

Yeufonic kann statt ComfyUI auch die **yue2.cpp**-Engine nutzen, für Grafikkarten mit weniger Speicher,
gewählt bei der Einrichtung: auf der Komponentenseite des Windows-Installers oder mit Docker über
`sh scripts/fetch-models.sh --cpp`. **Über** sagt, welche Engine läuft, und die Karte eines Takes, welche Engine ihn gerendert hat. Sie macht Songs, Cover und
Instrumentals und transkribiert Aufnahmen, mit deinen Stil-LoRAs; Gemma kann daneben Songtexte entwerfen und Bilder beschreiben
(mit Docker `--gemma`), und FLUX.2 klein sie zeichnen (`--pictures`). Training braucht die ComfyUI-
Engine: Mit yue2.cpp werden Korpora und Training nicht angeboten. Die Seite
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) auf GitHub hat die
ganze Liste und wie man wechselt.

**Nach einer neuen Version suchen** ist das Einzige hier, das von sich aus das Internet nutzt: Alle
vier Stunden fragt die App yeufonic.com, ob eine neuere Version erschienen ist, und sagt es mit einer Pille neben der
Version oben rechts. Diese Pille reicht dir den Installer, oder, für eine Docker-Kopie, die zwei Befehle,
die sie aktualisieren. Es ist eine Anfrage, und sonst verlässt nichts den Computer; **Nicht suchen** schaltet es
ab. **Nach Updates suchen** im Menü fragt sofort, ob dies an oder aus ist, und antwortet im
Menü: welche Version du hast und ob es die neueste ist.

Gibt es eine neuere, bietet das Menü **x.y.z holen** an, was bei einer Windows-Installation den Installer herunterlädt oder bei einer Docker-Kopie die zwei Befehle in die Zwischenablage legt.

**Design** legt fest, wie die App aussieht. Es ändert sich sofort, und jeder Browser merkt es sich, sodass die Seite darin öffnet.

| Design | Aussehen |
|---|---|
| **Studio** | Die Voreinstellung. Ein warmes Dunkel mit Bernstein. |
| **Dunkel** | Das eigene dunkle Aussehen der App. |
| **Hell** | Helle Flächen; die Flächen des Mastering-Racks sind gebürstetes Silber, während seine Regler, Messfenster und Anzeigen den dunklen Look der Hardware behalten. |
| **Wie der Computer** | Folgt Hell oder Dunkel deines Systems und wechselt mit. |
| **Hoher Kontrast** | Schwarz und Weiß, mit kräftigen Umrissen. |

Das Protokollfenster bleibt in jedem Design dunkel, wie ein Terminal, und das Mastering-Rack folgt ebenfalls dem Design.

**Oberflächenstil** legt das Aussehen des Editors und der Seiten Korpora und Stimmen fest, mit jedem Design:

- **Studio Slate** (die Voreinstellung) gibt jeder der drei Spalten des Editors eine eigene Farbe und zeigt Korpora und Stimmen als Karten mit einem Filterfeld: jedes Korpus mit einem Balken, wie viele seiner Songs einbezogen sind, jede Stimme damit gekennzeichnet, woher sie stammt (hier aufgenommen, aus einem Korpus oder importiert) und ob sie schon trainiert ist.
- **Klassisch** behält das frühere Aussehen der App.

**Hintergrundfarbe**, unter Design, tönt die Seite hinter den Takes mit einer Farbe deiner Wahl: Hake **Tönung** an, dann
bewege **Farbton** um den Farbkreis und **Stärke** von einem zarten Hauch bis zu einer satten Farbe. Die Seite ändert sich, während du
ziehst, und die Wahl wird behalten, wenn du loslässt. Die Take-Karten, die Bereiche und die Fenster behalten ihre eigenen
Farben, und das Design mit hohem Kontrast bleibt schwarz.

**Benutzerdefinierte Designs**, unter Design, öffnet den **Custom Theme Builder**: Starte von einem beliebigen eingebauten Design, passe einzelne Farben für Flächen, Akzente, Text, Rahmen und die Abspielen-Schaltfläche an (einschließlich Tönungen, Nuancen und Flächenverläufe pro Farbe) und sieh dir deine Änderungen live in den Ansichten **Hauptseite**, **Editor** und **Jam** an, exakt 1:1 passend zu den Modi Studio Slate und Hintergrund. Gespeicherte benutzerdefinierte Designs erscheinen in der Design-Auswahl und können als JSON exportiert oder auf einer anderen Installation importiert werden.

### Externe LLM {#external-llm}

Yeufonic kann Songtext-Entwürfe schreiben, Aufnahmen transkribieren, Songabschnitte markieren und Korpus-Stile mit einer externen LLM statt des lokalen Gemma-Modells analysieren.

Eine externe LLM zu nutzen hat zwei klare Vorteile:
- **Spart GPU-Speicher:** Das Gemma-4-Modell muss nicht in den GPU-VRAM geladen werden (spart etwa 8 GB Videospeicher), sodass deine Grafikkarte ganz für das Planen und Rendern mit YuE2 frei bleibt.
- **Reichere Entwürfe und Analysen:** Größere Cloud-Modelle entwerfen oft nuanciertere Songtexte und erzeugen detaillierte Stil-Tags für deine Korpora.

**Empfohlener Anbieter:** Wir empfehlen, einen externen LLM-Anbieter zu wählen, bei dem für die API keine Abrechnung anfällt, wenn dir das möglich ist — **Google Gemini** ist ein gutes Beispiel. Die API von Gemini (über Google AI Studio) bietet eine großzügige kostenlose Stufe ohne Abrechnung, unterstützt die üblichen OpenAI-kompatiblen Endpunkte (`https://generativelanguage.googleapis.com/v1beta/openai/`) und nimmt Audio direkt für die Transkription von Aufnahmen an.

Nutzt du eine gemessene oder pro Token abgerechnete API (etwa bezahlte Stufen von OpenAI oder Anthropic), kann das Analysieren eines ganzen Korpus mit Dutzenden Songs oder das Erzeugen von Beschreibungen für viele Takes schnell API-Guthaben verbrauchen oder Ausgabenlimits auslösen. Gibt eine externe API einen Kontingent- oder Ratenlimit-Fehler zurück (HTTP 429), zeigt Yeufonic eine Warnung und lässt dich für den Rest der Sitzung zu lokalen Modellen wechseln, sodass andere Aufträge ungestört weiterlaufen. Ein Anbieter ohne Abrechnung vermeidet unerwartete Kosten.

**Einrichtung:**
1. Öffne **Yeufonic → Einstellungen → Externes LLM & Songtext**.
2. Setze **LLM für Songtexte & Stil-Tags** auf **Externes LLM (OpenAI-kompatible API)**.
3. Gib die **API-URL**, den **API-Schlüssel** und das **Modell** deines Anbieters ein (zum Beispiel das Modell `gemini-2.5-flash` oder `gemini-1.5-flash` mit der OpenAI-kompatiblen Basis-URL von Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Klicke **LLM-Verbindung testen**, um deine Zugangsdaten zu prüfen.
5. Unterstützt dein gewähltes Modell Audio-Eingabe (wie Gemini), kannst du auch **Songtext aus einer Aufnahme** auf **Externes LLM** setzen, damit es den getrennten Gesang anhört.

---

## Yeufonic von einem KI-Agenten aus nutzen (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

Yeufonic kann als **MCP-Server** arbeiten. Damit kann ein KI-Agent auf demselben Computer, etwa Claude Code oder Cursor, es für dich bedienen:
um einen Song, ein Cover oder ein Instrumental bitten, darauf warten, es abspielen, es anders probieren, ihm ein Bild geben, es in eine Playlist legen und
die Bibliothek aufräumen, alles in deinen eigenen Worten („mach ein einminütiges EDM-Instrumental im Bereich EDM und spiel es ab“). Der Agent tut, was die Seite tut, über dieselben Wege, also ist ein Take, den er startet, ein
gewöhnlicher Take in deiner Bibliothek.

### Einrichtung {#setting-it-up}

1. **Schalte es ein.** Öffne die Einstellungen und setze **MCP-Server** auf **Ein**. Es ist standardmäßig aus, weil eine Anfrage Arbeit auf der GPU starten kann.
2. **Verbinde deinen Agenten** mit der Adresse der App mit `/mcp` am Ende: der Adresse, unter der du Yeufonic öffnest, zum Beispiel
   `http://localhost:8090/mcp`. In Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Andere Clients nehmen dieselbe Adresse als HTTP-Server. Solche, die eine Einstellungsdatei lesen, wollen meist etwas wie
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. Es braucht keine Anmeldung und keinen Schlüssel.
3. **Frag.** Starte deinen Agenten aus einem beliebigen Ordner und beschreibe, was du willst.

**Welche Adresse?** Es ist die Adresse, unter der du Yeufonic öffnest, mit `/mcp` am Ende.
- **Docker:** `http://localhost:8090/mcp`.
- **Die Windows-Installation:** Der Port der App steht in `settings.ini` (`app_port`, 8090, sofern du ihn nicht geändert hast, etwa um neben
  einer Docker-Kopie zu laufen). Mit `app_port = 8091` ist es `http://localhost:8091/mcp`.
- **Agent in WSL, App unter Windows:** Das verbindet nicht. Die Windows-App lauscht nur auf der eigenen Loopback-Adresse von Windows, die WSL nicht
  erreichen kann (Docker in WSL ist in Ordnung, da es auch in WSL läuft). Starte den Agenten unter Windows (PowerShell oder die Windows-Version
  deines Agenten), oder schalte das gespiegelte Netzwerk von WSL ein (`networkingMode=mirrored` unter `[wsl2]` in `.wslconfig`, dann `wsl --shutdown`),
  was `localhost` auf beiden Seiten gleich macht.

Sagt dein Agent, dass der Server **eine Authentifizierung braucht**, liegt es fast immer daran, dass die Einstellung noch aus ist: Schalte sie ein und
verbinde den Agenten neu (in Claude Code `/mcp`). Verbinde auch nach einem Neustart von Yeufonic neu, weil ein Neustart die Verbindung beendet.

### Worum du bitten kannst {#what-you-can-ask-for}

| Bitte um | Was passiert |
|---|---|
| „Liste meine neuesten Takes“, „zeig die Takes im Bereich EDM“ | Listet Takes, neueste zuerst, mit einer kurzen ID, wann jeder gemacht wurde, seiner Länge und seinem Stil |
| „Mach ein einminütiges Instrumental im Synthwave-Stil“ | Plant und rendert ein Instrumental. Eine Länge, ein Bereich und eine [Stil-LoRA](#style-loras) können genannt werden |
| „Mach einen Song im Folk-Stil mit diesem Text“ | Dasselbe für einen Song, aus dem Text, den du gibst |
| „…mit abenteuerlicher Harmonie, enger Interpretation, in Fis, mit 100 BPM“ | Jede Einstellung eines neuen Takes unter den Namen, die die Seite benutzt: [Harmonie](#harmony), [Planvielfalt](#plan-variety), die [Interpretation](#interpretation), die Fixierung von Tonart und Tempo und für einen Song **Dieser Struktur genau folgen** und **Stimmen folgen den Hinweisen**. Ungesagt beginnt ein neuer Take dort, wo der der Seite beginnt: Abwechslungsreich und Weit (Standard für Cover) |
| „Schreib einen Text über einen Nachtzug, gesprochen“ | Das eigene **Songtext schreiben** der App, mit seinen Songformen, Zeilen pro Abschnitt und Klangarten. Der Agent kann Texte auch selbst schreiben |
| „Mach ein Cover von *der Aufnahme* im Jazz-Stil“ | Macht ein Cover aus einer Aufnahme, die schon in deiner Bibliothek ist. Es braucht eine Partitur (transkribiere sie zuerst in der App). Ohne eigenen Text nutzt es die in der Aufnahme gehörten Wörter |
| „Welche Stimmen habe ich?“, „sing es mit meiner Stimme Night Singer, etwas tiefer“ | Listet deine aufgenommenen Stimmen auf und macht einen Song oder ein Cover, gesungen in einer davon, oder rendert einen Take neu in einer, mit eigenen Einstellungen für diesen Take (Formant, Mischung, Ähnlichkeit und der Rest), wie die **Einstellungen** der Stimme im Editor |
| „Leg eine Terz darüber auf die Refrains“, „…und eine Dopplung auf den letzten“ | **Gesangsharmonie**: bei einem fertigen Take ein neuer Take mit den Stimmen, der ursprüngliche bleibt, wie er ist; zusammen mit einem neuen Song oder Cover oder beim Rendern verlangt, beim Rendern hinzugefügt. Abschnitte werden so genannt, wie der Text sie nennt („chorus 2“), oder nach Art für alle davon |
| „Spiel es ab“ | Öffnet den Take in deinem Browser, wo er spielt |
| „Gib dem einen Stern“, „nenn es Sunrise“, „verschieb es in den Bereich Folk“ | Gibt einem Take einen Stern, benennt ihn um oder verschiebt ihn |
| „Render es neu mit einem neuen Seed“, „stopp das“ | Rendert einen Take erneut oder bricht einen laufenden ab |
| „Gib mir noch ein paar wie diesen“ | Rendert den Take erneut mit neuen Seeds, als mehrere neue Takes zum gemeinsamen Anhören |
| „Sing es noch mal“, „probier es in jeder Interpretation“ | **Erneut singen** (eine neue Stimme für dieselbe Partitur) oder **Variationen** (dieselbe Partitur und derselbe Seed, auf jede Weise gespielt). Variationen werden im Take aufbewahrt, wie Mehr ausprobieren |
| „Jamme damit: ein Synthwave-Klang, etwas schneller“, „mach aus diesem Durchgang einen ganzen Song“ | **Jam**: ein kurzer Durchgang des Takes mit neuem Klang, Melodie und Akkorde behalten, im eigenen Bereich von Jam abgelegt und mit den anderen Durchgängen aufgelistet; mit „einem neuen Arrangement“ zuerst ein neuer Plan; und ein Durchgang, der gefällt, als ganzer Song mit seinem Seed als Take im Bereich. So erstellte Durchgänge erscheinen nicht im Roll-Verlauf des Jam-Fensters |
| „Sing diese Melodie stattdessen mit diesem Text“ | **Neuer Text**: dieselbe Melodie, Tonart und dasselbe Tempo mit anderem Text, als neuer Take |
| „Mach ein Instrumental daraus“ | Dieselbe Partitur mit der Melodie auf einem Instrument und ohne Gesang, als neuer Take |
| „Schreib einen neuen Plan dafür, lebhafter“ | Ein neuer Plan für einen Take, der noch kein Audio hat (einer, der ohne Rendern geplant wurde, oder dessen Plan scheiterte). Ein Take mit Audio bleibt unberührt: Bitte stattdessen um einen neuen Take |
| „Behalte den lockeren für sich“ | **Herausnehmen**: Ein Take, der in einem anderen aufbewahrt wird, wird ein eigener Take |
| „Gib ihm ein Bild“ | Macht ein neues Bild für den Take, wie die Schaltfläche **Bild** des Editors, und gibt einen Link, der es öffnet. Ein auf diesem Computer gezeichnetes Bild wartet, bis kein Song entsteht |
| „Leg die besten drei in eine Playlist namens Road trip“ | Macht Playlists, listet, was darin ist, und fügt Takes hinzu oder entfernt sie. Einen Take in **Gefällt mir** zu legen gibt ihm einen Stern |
| „Finde mir einen Synthwave-Stil“, „speichere den Stil als Night drive“ | Durchsucht deine gespeicherten Stile und die eingebauten und speichert einen Stil unter einem Namen für das Stilmenü |
| „Mach einen Bereich namens Drafts“ | Macht einen neuen Bereich für Takes |
| „Transkribiere *die Aufnahme*“ | Transkribiert eine Aufnahme in eine Partitur, damit ein Cover daraus gemacht werden kann. Eine Aufnahme, die schon eine Partitur hat, lässt es in Ruhe, sofern nicht gefragt |
| „Teil das in Gesang und Instrumente“ | Trennt einen fertigen Take in seine Teile (vier, sechs oder nur Gesang und Instrumente) und gibt dir einen Link zu jeder Datei und einen zum ganzen Set als Zip |
| „Speichere das Rezept dieses Takes“, „…und den Take dazu als MP3-Zip“ | Gibt das Rezept des Takes (was ihn gemacht hat, nicht sein Audio) zum Zeigen, Ändern oder Aufbewahren als Datei, mit Links, um es allein oder mit dem Audio als ein Zip herunterzuladen |
| „Importiere *Night Ferry.yeufonic.json* in Drafts und rendere es“ | Ein neuer Take aus einer Take-Datei, mit dem Plan, gerendert, wenn du es sagst. Er sagt, welche in der Datei genannten LoRAs nicht installiert sind und wann ein Cover als Song kam |
| „Importiere es noch einmal im Dream-Pop-Stil, gleiche Partitur und Seed“ | Ändert das Rezept vor dem Import, sodass nur das anders ist, was du nennst |
| „Welche Engine hat diesen Take gemacht?“, „welche Engine läuft?“ | Sagt, welche Engine einen Take gerendert hat und welche Yeufonic gerade nutzt (ComfyUI oder yue2.cpp) |
| „Ist Yeufonic beschäftigt?“ | Sagt, ob die Engine bereit ist, was läuft und mit welchem Fortschritt, was wartet und ob eine LoRA trainiert |
| „Lösch diesen Take“ | Zeigt, was gehen würde, und fragt dich zuerst; siehe unten |

Einen Take zu machen dauert Minuten. Der Agent startet ihn und wartet, mit Fortschrittsmeldungen, sodass du inzwischen um das Nächste bitten kannst.

### Wie es laufen kann: ein Beispiel {#how-it-can-work-an-example}

Ein Gespräch, von einer Idee bis zu einer Playlist. Du sprichst; der Agent wählt die Werkzeuge (die mittlere Spalte zeigt nur, was
passiert) und sagt dir, was zurückkam.

| Du sagst | Der Agent | Was du bekommst |
|---|---|---|
| „Schreib einen Text über die letzte Nacht eines Leuchtturmwärters, Folk-Stil, als Geschichte. Dann mach einen Song daraus in einem neuen Bereich namens Coast.“ | `write_lyrics`, `create_space`, `make_song`, dann `wait_for_take`, bis er fertig ist | Der Text mit dem Titel *The Last Light*, dir gezeigt; ein Bereich namens Coast; ein dort geplanter und gerenderter Song, mit Fortschritt unterwegs |
| „Spiel ihn ab.“ | `get_take`, dann öffnet er seine `listen_url` | Er spielt in deinem Browser |
| „Gute Melodie. Probier ihn lockerer und unruhiger, und gib mir einen ohne Gesang.“ | `make_variations` mit locker und unruhig, `instrumental_from_take` | Zwei Takes im Song und ein Instrumental daneben |
| „Zeig mir, was wir haben.“ | `list_takes` in Coast und mit `inside` für den Song | Eine Liste mit einer kurzen ID für jeden, sodass du „3f9a“ statt eines Titels sagen kannst |
| „Behalte 3f9a für sich, gib ihm einen Stern und ein Bild.“ | `take_out`, `star_take`, `make_picture` | Der lockere als eigener Take, mit Stern (also auch in Favoriten), mit einem Link zu seinem Bild |
| „Leg den und das Instrumental in eine Playlist namens Coast demos.“ | `create_playlist`, `add_to_playlist` | Eine Playlist mit den beiden |
| „Speichere den Stil als Coastal folk.“ | `save_style` | **Coastal folk** im Stilmenü der App, bereit für das nächste Mal |
| „Jetzt ein Duett: dieser Text, mit [male voice]- und [female voice]-Anweisungen, jeder Abschnitt wie geschrieben.“ | `make_song` mit `follow_structure` (ein neuer Plan, weil sich die Abschnitte ändern) | Ein neuer Song, der genau deine Abschnitte plant, in Reihenfolge, mit jeder angewiesenen Zeile dorthin verschoben, wo diese Stimme singt |

Alles, was er gemacht hat, ist in der Bibliothek, als hättest du es auf der Seite gemacht: Öffne jeden Take im Editor, mastere ihn oder mach dort weiter.
Kann ein Schritt nicht ausgeführt werden, bekommt der Agent den eigenen Grund der App („dieser Take ist schon ein Instrumental“, „hier kann nichts ein
Bild zeichnen“) und gibt ihn weiter, sodass du dieselbe Antwort hörst, die die Seite geben würde.

### Alles, was er kann {#everything-it-can-do}

Du brauchst diese Namen nicht: Du fragst in deinen eigenen Worten, und der Agent wählt. Sie stehen hier, damit du siehst, was es gibt, und damit du
deinem Agenten sagen kannst, welches du meinst.

| Werkzeug | Was es tut |
|---|---|
| `list_takes` | Listet Takes, neueste zuerst, wahlweise nur die zu Wörtern passenden, in einem genannten Bereich oder mit Stern. Zeigt eine kurze ID |
| `get_take` | Ein Take vollständig: wie er gemacht wurde, sein Status, ein Fehler und, sobald er Audio hat, ein Link, der ihn abspielt. Kann die Partitur enthalten |
| `wait_for_take` | Wartet (bis etwa eine Minute am Stück) auf einen Take, der entsteht, und sagt, ob er fertig ist |
| `make_instrumental` | Plant und rendert ein Instrumental aus einem Stil, mit einer Länge, einem Bereich und einer Stil-LoRA, wenn du sie nennst, und Abschnitten, wenn du sie gibst |
| `make_song` | Dasselbe für einen Song, aus einem Text |
| `make_cover` | Ein Cover aus einer Aufnahme in der Bibliothek, mit ihrer Partitur und, sofern du keine anderen gibst, ihrem Text |
| `try_more` | Mehrere weitere Takes aus einem vorhandenen, mit neuen Seeds |
| `sing_again` | Dieselbe Partitur erneut gesungen mit einem neuen Seed: eine neue Stimme, als neuer Take |
| `make_variations` | Dieselbe Partitur und derselbe Seed in jeder genannten Interpretation (oder allen), im Take aufbewahrt |
| `jam_roll` | Ein kurzer Jam-Durchgang eines Takes mit neuem Klang, Melodie und Akkorde behalten (oder zuerst mit neuem Plan), im eigenen Bereich von Jam; oder, aus einem Durchgang, der ganze Song mit dessen Seed als Take im Bereich |
| `list_jam_passes` | Die Durchgänge aus Jam, neueste zuerst, mit dem Bereich, aus dem jede Jam kam |
| `new_words` | Dieselbe Partitur mit anderem Text gesungen, als neuer Take |
| `instrumental_from_take` | Dieselbe Partitur als Instrumental, als neuer Take |
| `replan_take` | Ein neuer Plan für einen Take ohne Audio, wahlweise mit anderer Harmonie, Planvielfalt, Tonart oder anderem Tempo |
| `take_out` | Macht einen in einem anderen aufbewahrten Take zu einem eigenen |
| `write_lyrics` | Ein Text aus einer Vorgabe, in einer Songform und Klangart, geschrieben wie das Songtext schreiben der Seite |
| `render_take` | Rendert einen geplanten Take oder rendert einen fertigen erneut (mit neuem Seed, wenn gewünscht) |
| `cancel_take` | Stoppt einen wartenden oder laufenden Take |
| `make_stems`, `get_stems` | Teilt einen Take in Teile und listet dann die Teile mit einem Link zu jedem und zum ganzen Set als Zip |
| `list_recordings`, `transcribe_recording` | Zeigt die Aufnahmen in der Bibliothek und ob jede eine Partitur hat; transkribiert eine ohne |
| `list_style_loras` | Die installierten Stil-LoRAs, mit ihren Triggerwörtern und den mit ihnen gespeicherten Stärken |
| `list_voices` | Deine aufgenommenen Stimmen, ob jede bereit ist, und ihre Voreinstellungen. `make_song`, `make_cover` und `render_take` nehmen eine beim Namen, mit eigenen Einstellungen für diesen Take; `get_take` sagt, welche Stimme einen Take gesungen hat |
| `add_vocal_harmony` | Harmoniestimmen auf den genannten Abschnitten eines fertigen Takes, als neuer Take. `make_song`, `make_cover` und `render_take` nehmen `vocal_harmony`, um sie beim Rendern hinzuzufügen; `get_take` nennt die Abschnitte eines Takes und seine Harmonie |
| `list_spaces`, `move_take`, `create_space` | Die Bereiche und was jeder enthält; verschiebt einen Take in einen anderen; macht einen neuen Bereich |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | Die Playlists und die Takes in einer; macht eine; legt Takes hinein oder nimmt sie heraus |
| `make_picture` | Ein neues Bild für einen Take, mit einem Link, der es öffnet. `get_take` gibt auch den Link zum Bild eines Takes |
| `list_styles`, `save_style` | Deine gespeicherten Stile und die eingebauten, nach Wörtern durchsucht; behält einen Stil unter einem Namen |
| `star_take`, `rename_take` | Gibt einem Take einen Stern oder nimmt ihn weg; ändert seinen Titel |
| `delete_take` | Löscht einen Take endgültig, nachdem er ihn dir gezeigt hat und du zugestimmt hast |
| `save_take_recipe` | Das Rezept eines Takes, mit Links, um es allein oder mit dem Audio als ein Zip im gewünschten Format herunterzuladen |
| `import_take` | Ein neuer Take aus einem Rezept, in einem Bereich, falls genannt, bereit zum Rendern; sagt, welche LoRAs nicht installiert sind und wann ein Cover als Song kam |
| `status` | Ob die Engine bereit ist, was läuft und wartet und ob eine LoRA trainiert; nennt die laufende Engine (ComfyUI oder yue2.cpp) |

### Ideen zur Nutzung {#ideas-for-using-it}

- **Ein Stapel Ideen, dann auswählen.** „Mach fünf einminütige EDM-Instrumentals in verschiedenen Stilen im Bereich EDM.“ Er startet sie nacheinander
  und sagt dir, wenn jeder fertig ist. Du hörst sie an und sagst dann „gib dem zweiten und vierten einen Stern und lösch den Rest.“
- **An einer Idee feilen.** „Mach ein Instrumental in einem verträumten Synth-Stil und spiel es ab“, dann „jetzt dasselbe mit mehr Schlagzeug“ und
  „gib mir vier weitere wie das zweite.“ Der Agent behält im Blick, welcher Take welcher ist, sodass du über sie nach Position oder
  nach dem, was du über sie gesagt hast, sprechen kannst.
- **Cover, ohne sich durchzuklicken.** „Transkribiere *das Demo* und mach drei Cover daraus: Folk, Synthwave und Jazz.“ Er transkribiert
  die Aufnahme zuerst, wenn sie keine Partitur hat, und macht dann die Cover in dem Bereich, den du nennst.
- **Mit einer LoRA arbeiten.** „Liste meine Stil-LoRAs und mach dann ein Instrumental mit der Jazz-LoRA.“ Das Triggerwort und die gespeicherten Stärken werden
  für dich erledigt, was von Hand leicht schiefgeht.
- **Text vom Agenten oder von der App.** Der Agent kann den Text selbst schreiben: „Schreib einen Text über einen Nachtzug und mach einen Song
  daraus im Folk-Stil.“ Yeufonic sieht nur den fertigen Text. Oder frag nach dem der App: „nutze den Songtext-Schreiber von Yeufonic, Hip-Hop-Form,
  gesprochen“, der ihn schreibt wie **Songtext schreiben** auf der Seite und ihn für einen Song zurückgibt.
- **Dieselbe Melodie, anderer Text.** „Sing den noch einmal mit diesem Text für die zweite Strophe“: `new_words` behält Melodie, Tonart und Tempo,
  wo ein neuer Song aus dem Text eine neue Melodie schreiben würde.
- **Einstellungen vergleichen.** „Mach denselben Song zweimal, einmal mit Vertraut und einmal mit Abenteuerlich als Harmonie, mit demselben Seed“, dann
  „gib dem besseren jetzt jede Interpretation.“ Einstellungen werden bei ihrem Namen genannt, sodass du einen kleinen Test in einem Satz entwerfen kannst.
- **Playlists aus dem Hören.** „Leg jeden Take mit Stern von dieser Woche in eine Playlist namens Week 43“ oder „nimm die Instrumentals aus
  Road trip.“ Favoriten sind die Takes mit Stern, also bleiben Stern und Favoriten dieselbe Liste.
- **Stems für ein ganzes Set.** „Teil meine fünf neuesten Takes in Gesang und Instrumente und gib mir die Links.“ Sie reihen sich hinter-
  einander ein und hinter jedes Rendering, das die GPU gerade ausführt.
- **Ordnung in der Bibliothek.** „Finde die Takes mit demselben Titel, zeig mir, welcher der neueste ist, und lösch die älteren“ oder „verschieb alles,
  was ich heute gemacht habe, in einen Bereich namens Drafts.“ Er arbeitet mit IDs und fragt vor dem Löschen.
- **Vor einem langen Auftrag prüfen.** „Ist Yeufonic beschäftigt?“, bevor du ein langes Rendering oder einen Stapel einreihst, damit du nicht hinter einem Trainingslauf wartest.
- **Teil einer größeren Aufgabe.** Weil es ein Werkzeug ist, das der Agent aufrufen kann, kann es in etwas Größerem stecken: einen Track für ein Video machen und
  die Notiz dazu schreiben, oder einen Stapel in Playlist-Größe bauen und die Takes passend zu einer Liste benennen.

Der Agent kann einen Take nicht hören, also kann er nicht beurteilen, wie er klingt: Du hörst zu, und er erledigt die Laufarbeit. Er ist auch keine
Abkürzung an der Engine vorbei: Die GPU macht weiterhin einen Auftrag nach dem anderen, also ist ein großer Stapel eine lange Warteschlange.
- **Einen Take teilen.** „Speichere meinen markierten Take mit seinem Rezept als FLAC-Zip“ gibt eine Datei, die jemand anderes hören und nachbauen
  kann: Er bittet seinen Agenten, „diese Take-Datei zu importieren und zu rendern“. Oder „importiere es noch einmal mit der Jazz-LoRA, gleiche
  Partitur und Seed“, um denselben Plan anders zu hören.

### Gut zu wissen {#things-to-know}

- **Takes können einen Titel teilen,** also arbeitet der Agent mit der **ID** eines Takes und zeigt eine kurze (die Spalte `short_id`), wenn er Takes listet.
  Du kannst einen Take mit dem Anfang seiner ID benennen, vier Zeichen oder mehr, solange nur ein Take so beginnt. Tun es zwei, sagt er es dir
  und bittet um mehr.
- **Löschen fragt zweimal.** Der Agent zeigt dir zuerst, was er löschen würde, einschließlich jedes anderen Takes mit demselben Titel, und löscht
  erst, nachdem du Ja gesagt hast. Ein Take mit Stern verlangt, dass du es ausdrücklich sagst. Ein gelöschter Take samt Audio kann nicht zurückgeholt werden.
- **Bereiche und Stil-LoRAs werden benannt,** nicht nummeriert: „im Bereich EDM“, „mit der Jazz-LoRA“. Ein Name, der zu nichts passt, bekommt die Liste dessen,
  was es gibt, und nichts wird angelegt. Das Triggerwort einer LoRA wird für dich zum Stil hinzugefügt, da eine LoRA ohne es sehr wenig tut.
- **Ein neuer Take beginnt dort, wo der der Seite beginnt:** Harmonie auf Abwechslungsreich und die Interpretation Weit für Songs und Instrumentals (Standard für Cover), sofern du keine anderen nennst. Auf einer Engine
  ohne den Harmonie-Knoten beginnt er bei Vertraut, da Harmonie dort nicht höher gehen kann.
- **Bilder und Texte warten, bis sie dran sind.** Ein auf diesem Computer gezeichnetes oder beschriebenes Bild wartet, bis kein Song entsteht, und Texte,
  die auf diesem Computer geschrieben werden, reihen sich mit der übrigen GPU-Arbeit ein, also meldet der Agent vielleicht „entsteht noch“ und schaut später wieder.
- **Ein Instrumental wird immer mit einer Struktur mit Zeiten geplant,** errechnet aus der Länge, die du verlangst (etwa zweieinhalb
  Minuten, wenn du nichts sagst). Ohne Zeiten schreibt der Planner Pläne, die zu lang sind. Nenne eigene Abschnitte, und sie werden wie angegeben benutzt.
- **Nur auf diesem Computer.** Es gelten dieselben Prüfungen von Hostnamen und seitenübergreifenden Anfragen wie für die Seite, und es gibt keine Anmeldung, also schalte die Einstellung
  aus, wenn du sie nicht nutzt, und öffne den Port nicht für ein Netzwerk, dem du nicht vertraust.

## Systemprotokolle {#system-logs}

Die App schreibt ein zusammengefasstes Echtzeit-Log jeder größeren Aktion — Partiturplanung, Rendern, Audiotranskription, Stem-Trennung und LoRA-Training —, markiert mit den Präfixen `INFO`, `WARN` und `ERROR`.

- **Konsole im Browser:** Klicke die Schaltfläche **Protokolle** in der oberen Leiste (oder drücke **L**), um eine schwebende, verschiebbare und größenveränderbare Konsole zu öffnen. Sie bleibt offen, ohne die Seite zu blockieren, sodass du Takes einreihen und die Erzeugung in Echtzeit verfolgen kannst.
- **Eigenes Fenster:** Klicke **↗ Herauslösen** im Kopf der Konsole (oder gehe direkt zu `/logs`), um ein eigenes Log-Fenster zu öffnen.
- **Im Terminal verfolgen:** Logs rotieren automatisch nach `data/logs/yeufonic.log` auf dem Host, wo du sie live verfolgen kannst:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## Die eigene Seite der Engine {#the-engine-s-own-page}

Die Engine ist ComfyUI (außer diese Installation läuft mit yue2.cpp, deren Seite dort ein schlichter Prüfstand ist), und ihre eigene Oberfläche ist erreichbar: <http://localhost:8189> mit Docker oder
<http://localhost:8188> mit der Windows-Installation (der `engine_port` in `settings.ini`). Sie antwortet
nur auf diesem Rechner, ohne Anmeldung.

- **Es ist dieselbe Engine und GPU wie die der App.** Ein dort ausgeführter Auftrag erscheint in der Warteschlange der App als von
  außen kommend, und die eigenen Aufträge der App warten auf ihn.
- **Ihr Verlauf zeigt jeden Graphen, den die App geschickt hat**: den Plan, das Rendering und die Transkriptionen, mit
  jeder Einstellung so, wie die Engine sie bekommen hat. Ein nützlicher Ort, um genau zu sehen, woraus ein Take gemacht
  wurde.

---

<a id="native-linux"></a>

## Nativ unter Linux {#native-linux}

Auf einem Linux-PC mit NVIDIA-Grafikkarte (`x86_64`, glibc 2.28 oder neuer) lässt sich Yeufonic ohne Docker
und ohne `sudo` installieren und ausführen. Alles liegt in einem Ordner, `~/.local/share/yeufonic`, mit dem Befehl
`yeufonic` in `~/.local/bin`.

**Installieren:** Lade `yeufonic-<version>-linux-x86_64.run` aus der [neuesten Version](https://github.com/yeufonic/yeufonic/releases/latest) herunter und
starte es. Es prüft den PC und fragt dann, welche Engine, Modellgröße und Zusätze du möchtest:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Aktualisieren:** Lade die neuere `.run`-Datei herunter und starte sie genauso. Bibliothek, Einstellungen,
  Modelle und deine Auswahl bleiben erhalten, und nur Geändertes wird heruntergeladen.
- **Engine, Modellgröße oder Zusätze ändern:** Beende Yeufonic und führe `yeufonic setup` aus. Es stellt dieselben
  Fragen, mit deiner aktuellen Auswahl als Antworten.
- **Starten und Beenden:** `yeufonic` startet es (Strg+C beendet es); öffne dann <http://localhost:8090>.
- **Entfernen:** `yeufonic uninstall`, das anbietet, Bibliothek und Modelle zu behalten.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) listet alle Optionen: zum Beispiel ändern `yeufonic setup --engine yue2cpp`,
`--cpp-model q6` oder `--low-vram` (für eine kleinere Grafikkarte) etwas ohne Fragen, und `yeufonic start -d` lässt
es im Hintergrund laufen.

---

## Wenn etwas nicht stimmt {#when-something-is-wrong}

**Der Kopf sagt, dass die Engine fehlt.** Die App läuft ohne sie und sagt es. Renderings warten.
Prüfe, ob der Engine-Container läuft.

**Ein Song endet nicht.** Meist zu viel Planner-Stärke. Senke den Planner der LoRA auf 0.5. Die
Längengrenze stoppt ihn ohnehin.

**Eine LoRA scheint nichts zu tun.** Prüfe, ob das Triggerwort im Stil steht und ob die Stärke, die du
erhöht hast, eine ist, die die Datei tatsächlich enthält — die Auswahl graut die andere aus.

**Ein Take sagt *Schwaches Rendering*.** Er kam durchgehend viel leiser heraus als üblich. Manche Takes
dieser Art sind nur leise; andere klingen dünn oder verzerrt. Klicke die Warnung, um ihn zu normalisieren, was
ihn auf die übliche Lautheit bringt und lässt seine Lautsprecher-Schaltfläche blau leuchten. Klingt er immer noch falsch, probiere einen anderen
Seed und halte den Klang dieser LoRA bei 0.5 oder darunter. Es passiert am häufigsten bei Covern über eine hier trainierte
Stil-LoRA.

**Lautstärke normalisieren.** Hake es im Editor an, und jeder Take, der gemacht wird, während es angehakt ist, wird bei Fertigstellung auf die
übliche Lautheit gebracht und seine Lautsprecher-Schaltfläche leuchtet blau. Ein ohne es gemachter Take kann später
mit der Lautsprecher-Schaltfläche oben auf seiner Karte normalisiert werden. Die Datei, wie sie gerendert wurde, bleibt daneben erhalten, und
ein Klick auf die leuchtende Schaltfläche kehrt zu ihr zurück. Wie laut er gemacht wird, legen die Einstellungen unter *Normalisieren auf* fest.
Ohne Haken behält ein Take den Pegel, mit dem er gerendert wurde.

**Ein Instrumental hat gesungen.** Siehe *Wenn ein Instrumental singt* oben. Es ist ein Fehler des Modells; ein neuer Seed
behebt es meist.

**Ein Take rendert nicht erneut.** Seine Aufnahme wurde vielleicht gelöscht. Cover behalten ihr Audio und ihre
Partitur, können aber nicht aus einer Aufnahme neu gerendert werden, die weg ist.

**Nichts spielt, aber die Wellenform bewegt sich.** Prüfe den Lautstärkeregler und ob nicht ein Stem gewählt ist —
der Player folgt dem, was zuletzt angeklickt wurde.
