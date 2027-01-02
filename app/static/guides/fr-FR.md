# Yeufonic — le guide

Ce guide porte sur l’**utilisation** de l’application. L’installation, et tout ce qu’il vous faut avant qu’elle tourne, se trouve dans le
[README](https://github.com/yeufonic/yeufonic#readme).

L’application écrit des chansons avec YuE2, un modèle qui travaille en deux temps : il écrit d’abord un **plan de partition** —
la mélodie, les accords et les sections, sous forme de texte — puis il **effectue le rendu** de ce plan en audio.
Presque tout ce qui suit découle de cette séparation. Un plan coûte quelques secondes et peut être lu, modifié et
jeté ; un rendu coûte des minutes. L’application vous laisse donc d’abord regarder le plan.

---

## Votre première chanson {#your-first-song}

1. Appuyez sur **+ Chanson** en haut du panneau de gauche. La fenêtre de l’éditeur s’ouvre.
2. **Saisissez un style.** Une phrase, pas une liste de tags : *« warm indie rock, expressive female lead, jangly
   guitars, 96 BPM »*. C’est l’influence la plus forte sur le résultat.
3. **Ajoutez des paroles**, ou appuyez sur **Écrire les paroles** et laissez Gemma les rédiger à partir d’une description.
4. Appuyez sur **Écrire le plan de partition**. La fenêtre se ferme et la prise apparaît dans le panneau de gauche. Si
   **Lancer le rendu dès que le plan est prêt** est coché à côté du bouton, comme au départ, le plan
   passe directement au rendu.

Pour lire le plan avant tout rendu, décochez d’abord **Lancer le rendu dès que le plan est prêt**. La
prise s’arrête alors à son plan : ouvrez-la, et sur sa page **Partition**, **Écrire un nouveau plan** retire une mélodie qui ne vous
plaît pas pour le prix de quelques secondes, et **Rendre cette partition** en fait le rendu. Une prise encore sans audio est
complétée ; une prise qui a déjà de l’audio est rendue en une nouvelle prise à côté, si bien qu’un rendu n’écrase jamais
une prise que vous voudriez garder. **Écrire un nouveau plan** fait de même : sur une prise qui a de l’audio, le nouveau plan est écrit dans une nouvelle prise à côté (avec *new plan* dans le titre), et la prise que vous avez écoutée garde sa partition et son audio.

La prise apparaît dans la bibliothèque à droite et se lit dans la barre du bas.

### Le panneau de prise et l’éditeur {#the-take-panel-and-the-editor}

Le **panneau de gauche** montre la dernière prise cliquée, en lecture seule : son style, ses réglages de son, les
premières lignes de ses paroles, et sa partition sous forme de tonalité, de tempo, de durée et des accords de chaque section.
**+ Chanson**, **+ Reprise** et **+ Instrumental** en haut commencent quelque chose de nouveau ; celui du
type de la prise est mis en valeur. Le chevron à côté du panneau le replie, pour que les prises aient la largeur,
et le fait revenir. Des touches seules agissent sur la prise que montre le panneau (M pour le rack de mastering, E pour
l’éditeur, etc.) : voir [Raccourcis clavier](#hot-keys). Cliquez sur le titre d'un bloc (Style, Son, Paroles, Partition) pour le replier jusqu'à son titre ; le panneau s'en souvient dans ce navigateur.

Créer et modifier une prise se fait dans la **fenêtre de l’éditeur**. Son bouton principal dans le panneau dit ce qui
convient : *Modifier*, ou *Revoir le plan et lancer le rendu* quand un plan attend. **Vidéo**, à côté, ouvre le [clip vidéo](#music-videos) de la prise, une fois le modèle vidéo installé. Les boutons
**Partition** et **Encore** d’une carte l’ouvrent aussi, tout comme un double-clic sur une carte. Elle a trois
colonnes (la chanson, les paroles et le son), tout est visible, avec la partition dans un onglet à part.

Fermer la fenêtre, avec **Fermer**, la croix ou Échap, conserve ce que vous avez saisi.

Le bouton après **Fermer**, en haut à droite, fait occuper à la fenêtre toute la fenêtre du navigateur, et
un second clic la ramène à sa taille habituelle. La fenêtre s’ouvre comme vous l’avez laissée. En plein écran,
la colonne des paroles prend toute sa hauteur : la zone des paroles (dès qu’elle contient des mots) et la structure s’agrandissent dans
l’espace, et le lecteur reste au pied de la colonne.

La rangée du haut de la fenêtre reprend en plus grand les petits boutons de la carte de la prise : Chanter à nouveau, Variations,
Essayer encore, Contenu, Sortir, Normaliser et Déplacer, chacun là où la carte le montrerait. Normaliser est bleu
tant que la prise est normalisée, et un clic la ramène alors au niveau de son rendu ; Contenu
s’allume tant que la prise en contient d’autres, et ferme la fenêtre pour les montrer sous la prise.

### Une voix enregistrée {#a-recorded-voice}

Une prise peut être chantée par une voix entraînée sur des enregistrements de quelqu'un qui chante : vous, ou la voix chantée d'un corpus. La prise est rendue comme d'habitude ; puis son chant est séparé, rechanté avec la voix et remixé sur le reste. Les voix se créent et se gèrent sur la page **Voix**, depuis le menu. Il faut le service de voix optionnel (« Recorded voices » dans le README) ; sans lui, les champs de voix sont masqués.

#### Créer une voix {#making-a-voice}

**Nouvelle voix** crée une voix à partir de vos propres enregistrements, ou une voix entraînée sur les chansons d'un corpus. Une voix d'enregistrements commence vide, et sa page les rassemble :

- **Enregistrer…** ouvre l'enregistreur. Chaque prise que vous gardez va à la voix telle qu'elle a été chantée, jamais corrigée par autotune.
- **Importer…** accepte des fichiers audio.
- **Depuis la bibliothèque…** ajoute des enregistrements que vous avez déjà, comme un chant enregistré pour une reprise. Chacun a un lecteur pour l'écouter d'abord, et est lié, pas copié.

Chaque enregistrement indique s'il s'agit d'une voix seule (**voix seule**, cochée pour ce que vous avez enregistré ici) ou d'une chanson, qui est séparée d'abord. La page compte le chant : une dizaine de minutes sur toute votre tessiture suffisent largement, et un court enregistrement donne déjà une voix reconnaissable. Puis appuyez sur **Entraîner**.

L'entraînement attend son tour sur le GPU et montre sa progression dans le badge des tâches et dans le journal. **Réentraîner** entraîne à nouveau sur les enregistrements tels qu'ils sont, ou sur les chansons du corpus. **Ce dont elle a appris** garde le chant séparé de chaque chanson et les extraits entraînés, à écouter. Paramètres → *Entraînement des voix* fixe combien de chant une voix apprend, en combien de passes et avec quelle architecture d'entraînement (**RefineGAN 32k + Spin-v2** par défaut, coché dans les installateurs et demandant confirmation avant le téléchargement s'il a été ignoré, ou **HiFi-GAN 48k + ContentVec** sous le moteur Applio).

#### Réglages d'une voix {#settings-for-a-voice}

Ce sont les réglages par défaut de la voix, fixés sur sa page. Une prise peut avoir les siens (plus bas).

| Réglage | Ce qu'il fait |
|---|---|
| **Octave** | Monte ou descend la voix d'une octave entière, pour une voix dont la tessiture est loin de celle de la prise. |
| **Niveau du chant**, **Niveau des instruments** | L'équilibre du remix. |
| **Ressemblance** | À quel point la voix s'en tient aux sons propres de la personne qui chante. Plus haut ressemble davantage, et peut sonner plus traité. À 100 % la voix peut perdre les paroles : les mots qu'elle ne l'a jamais entendue chanter peuvent sortir confus, et l'éditeur le signale. |
| **Formant** | La taille de la voix, hauteur conservée : *Plus grave* sonne plus grand, *Plus clair* plus petit. |
| **Mélange** | La part du chant que chante la voix ; le reste est le chant rendu dont elle est issue. |
| **Pièce** | Une courte pièce sous le chant converti (*Sec*, *Discrète* ou *Plus*), pour qu'il se fonde dans le mix. |
| **Brillance** | *Auto* relève son haut du spectre pour égaler celui du chant rendu ; *Désactivé* le laisse tel que converti. |
| **Souffles et consonnes** | À quel point ils gardent les sons propres du chant rendu : *Gardées* restent nettes mais en portent une trace, *Converties* peuvent se déchirer. |
| **Dynamique** | De qui le chant suit le volume d'une phrase à l'autre : de la prise, telle que rendue, ou des propres élans de la voix. |
| **Porte de fin** | Atténue en douceur les queues de réverbération faibles et les légères repisses en fin de ligne chantée, avant comme après conversion (*Désactivé*, *Douce*, *Standard*, *Ferme* ou *Serrée*). Montez vers *Ferme* ou *Serrée* si vous entendez des grognements graves en fin de phrase ; baissez vers *Douce* ou *Désactivé* si les fins douces et soufflées semblent coupées. |
| **Seuil voisé** | Niveau de certitude exigé du détecteur de hauteur avant de chanter une trame comme note juste (*Sensible*, *Équilibré*, *Stricte* ou *Très strict*). Des réglages plus stricts traitent les souffles incertains et les queues qui s'éteignent comme non voisés afin que le modèle de voix cesse de les chanter en grognements graves. |
| **Plancher tonal** | Hauteur chantée minimale (*50 Hz* à *140 Hz*, par défaut *75 Hz*). Tout ce qui se situe sous cette fréquence est traité comme non voisé au lieu d'être chanté ; le relever près de la note réelle la plus grave du chanteur évite les croassements et grognements à la sous-octave en fin de phrase. |

#### Utiliser une voix dans une prise {#using-a-voice-in-a-take}

Dans l'éditeur, choisissez la voix sous **Voix enregistrée**. **Paramètres**, à côté, ouvre les treize réglages ci-dessus pour cette prise seulement ; la prise les garde, et le bouton indique *réglages propres* quand ils diffèrent de ceux de la voix. Le même panneau repliable **Réglages de la voix** est disponible dans **Jam** sous **Chant → Timbre :** lorsqu'une voix enregistrée est choisie (et **Chanson entière** enregistre les treize réglages sur la prise sauvegardée).

#### Écouter une voix avant de l'utiliser {#hearing-a-voice-before-you-use-it}

**Écouter**, dans ces réglages, fait chanter à la voix une courte boucle, *Un homme qui chante* ou *Une femme qui chante*, en boucle pendant que vous changez les réglages, pour entendre chaque changement à mesure. **Enregistrer comme nouvelle voix…** garde ce que vous entendez comme une voix à part entière, sur le même modèle.

**Vos propres boucles.** Les deux boucles viennent avec l'app ; vous pouvez ajouter les vôtres :

1. Trouvez ou enregistrez 15 à 30 secondes d'une seule voix chantant seule : sèche, sans accompagnement, réverbération ni harmonies.
2. Enregistrez-la en FLAC, WAV, MP3, M4A, OGG ou Opus, sous le nom que vous voulez voir dans la liste.
3. Placez-la dans le dossier *voice-loops* de la bibliothèque : `data/voice-loops` avec Docker ; sous Windows, dans le dossier `data` de l'installation, sauf si `data_dir` dans `settings.ini` désigne un autre dossier de bibliothèque.
4. Rouvrez **Paramètres** : elle apparaît sous son nom de fichier.

#### Partager et importer des voix {#sharing-and-importing-voices}

- **Télécharger la voix** enregistre une voix entraînée en zip à donner à quelqu'un.
- **Importer une voix…** en ajoute une : ce zip, ou un modèle RVC venu d'ailleurs (son archive `.zip` ou `.rar`, ou son `.pth` et son `.index` choisis ensemble). Une voix importée sans son index peut le recevoir plus tard avec **Ajouter son index…** : Ressemblance s'appuie dessus.
- **Des voix toutes prêtes**, des modèles RVC entraînés par d'autres, se trouvent sur des sites comme [voice-models.com](https://voice-models.com/) : **Importer une voix…** prend l'archive `.zip` ou `.rar` telle qu'elle a été téléchargée.
- La recette d'une prise nomme sa voix et les réglages de la prise pour elle, et l'importer reprend la voix de ce nom sur cette installation, s'il y en a une.

#### Obtenir une voix propre {#getting-a-clean-voice}

Le résultat est un chant converti posé sur un accompagnement séparé, donc moins naturel qu'un chant que le modèle a chanté lui-même.

- Une voix apprend la réverbération et la production de l'enregistrement en même temps que la personne qui chante : un chant propre et sec, au chant principal net, donne donc une voix plus propre qu'un corpus de chansons mixées.
- Une seule chanson ou un court enregistrement donne une voix reconnaissable, mais qui peut brouiller les mots qu'elle n'a jamais entendu chanter.
- Une voix entraînée sur beaucoup plus de chant, avec beaucoup plus de passes, comme le sont souvent les voix toutes prêtes, garde les mots même avec une Ressemblance élevée.
- Si vous entendez un artefact grave proche d'un grognement en fin de ligne chantée (causé par le détecteur de hauteur qui s'accroche aux faibles queues de réverbération ou à la repisse en fin de phrase), essayez de régler **Porte de fin** sur *Ferme* ou *Serrée* et **Seuil voisé** sur *Stricte* ou *Très strict* (en gardant **Plancher tonal** à *75 Hz* ou en le relevant près de la note réelle la plus grave du chanteur).

### Réglages avancés {#advanced-settings}

Le bouton **Avancé** dans l’en-tête de l’éditeur ouvre des réglages pour cette seule prise. La plupart des chansons
n’en ont jamais besoin. Ils sont enregistrés avec la prise, si bien que *Modifier* les retrouve comme vous les avez laissés.
Le bouton s’allume quand un réglage diffère de sa valeur par défaut, et **Rétablir les valeurs par défaut** les remet
tous.

Chaque nombre est utilisé tel que vous le saisissez. Un nombre hors de la plage habituelle d’un réglage (celle que nomme sa ligne) colore sa case en ambre et est utilisé quand même, pour qui veut expérimenter ; un nombre que le moteur ne peut pas accepter, comme un top_p au-dessus de 1, est réglé sur la valeur la plus proche qu’il accepte quand vous quittez la case, et la case le signale.

**Des valeurs éloignées des valeurs par défaut peuvent faire échouer une prise.** Ces réglages changent ce que l’on demande au modèle, et certaines combinaisons (une température du planificateur élevée avec une Variété du plan plus vive, par exemple) donnent un plan illisible ou un rendu qui échoue. Si une prise échoue après un changement ici, appuyez sur **Rétablir les valeurs par défaut**, ou rapprochez les valeurs de leurs valeurs par défaut, et réessayez ; le journal indique les valeurs avec lesquelles un plan ou un rendu raté a tourné.

Certains agissent sur le plan, d’autres sur le rendu et le fichier final :

- **Étapes de diffusion** (16–64, par défaut 32) : combien d’étapes fait le décodeur audio. Plus d’étapes allongent
  le rendu.
- **Suivre le style/CFG** (0–100, par défaut 1.0) : à quel point la musique suit le style et les paroles, le guidage
  de l’étape qui transforme la partition en son (CFG). Au-dessus de 1.0, elle s’en rapproche ; en dessous, elle s’en éloigne. La
  différence est subtile aux petites valeurs, et un rendu prend un peu plus de temps. Toute valeur acceptée par le moteur peut être
  saisie : un guidage très élevé sonne plutôt dur que plus fidèle. Il s’affiche quand le moteur le propose : yue2.cpp, ou le moteur ComfyUI
  dans sa version récente (reconstruisez un ancien moteur Docker pour l’obtenir).
- **Éviter :** des mots à éviter, comme « drums » ou « rap vocals ». Ils sont ajoutés au style
  sous la forme « avoid: … ». C’est une indication pour le planificateur, pas une garantie : le moteur de rendu n’a pas de prompt négatif.
- **Tonalité imposée :** le plan est transposé dans cette tonalité une fois que le planificateur l’a écrit. Le planificateur ignore
  une tonalité indiquée dans le style, donc cela se fait sur la partition elle-même : chaque note et chaque accord se décale du
  même intervalle et l’armure est réécrite. Un plan mineur reste mineur, et seule la tonique
  change. Un plan que l’application ne peut pas lire avec certitude, par exemple dans un mode ou avec un changement de tonalité
  en cours de route, reste dans la tonalité du planificateur, et le journal le signale.
  On ne peut pas demander un mode au planificateur, donc le verrou ne nomme que la note ; pour une chanson en mineur, faites-en quelques-unes et gardez-en une en mineur (**Essayer encore** en fait plusieurs à la fois).
- **Tempo imposé** (BPM) : le plan prend ce tempo, qui remplace tout tempo du style ou de la
  partition du planificateur, et le rendu le suit.
- **Mesure** (Auto, 4/4, 2/4, 3/4 ou 6/8) : la partition est écrite dans cette mesure, et le rendu la suit : 3/4 pour une valse, 6/8 pour un balancement. Auto la laisse au planificateur, qui écrit surtout à quatre temps. Pas pour une reprise, qui garde celle de son enregistrement.
- **Limite de tokens de la partition** (par défaut 8192) : le maximum que le planificateur peut écrire. Une limite plus basse empêche le plan d’une chanson courte
  de s’éterniser.
- **Limite de tenue d'accord** (mesures, par défaut 8) : le nombre maximal de mesures que le planificateur reste sur une même fondamentale avant
  de devoir changer.
- **Bonus d'harmonie hors tonalité** (0–10, par défaut 0) : à quel point le planificateur est poussé vers des accords
  d’emprunt et des fondamentales hors de la tonalité. Ces deux réglages agissent sur les choix du planificateur, ils se voient donc comme
  une différence dans les accords du plan plutôt qu’à l’oreille. Comparez dans la fenêtre
  Partition.
- **Les voix suivent les repères** (une case sous la zone des paroles, affichée dès que les paroles ont une indication de voix comme
  `[male voice]` ; cochée pour une nouvelle prise) : la mélodie de chaque ligne indiquée est déplacée par octaves là où se chante la voix que
  nomme son indication. Voir [Les paroles](#the-words).
- **Suivre exactement cette structure** (une case sous la zone des paroles, pas dans Avancé ; chansons ; décochée par défaut) : le plan écrit exactement les sections que nomment les paroles, dans
  l’ordre, et aucune autre. Décochée, le planificateur façonne lui-même la chanson et ajoute souvent une intro, une outro ou un
  interlude, ou omet une section. Un plan peut tout de même finir avant la liste.
- **Les sections commencent différemment** (Suivre l’harmonie, Toujours, Jamais) : si une section peut commencer sur les mêmes
  accords que la précédente. *Suivre l’harmonie* l’active à partir de Coloré et le laisse désactivé en dessous ; *Toujours* et
  *Jamais* décident pour cette prise à n’importe quel niveau, pour comparer deux plans avec et sans.
- **Volume cible :** le niveau auquel une prise est normalisée. Il ne s’applique que si la normalisation est activée.
- **Durée du fondu de fin** (secondes, par défaut 3) : la longueur du fondu quand une prise est coupée à la limite de
  durée.
- **Échantillonnage** (replié au pied de la fenêtre) : les valeurs d’échantillonnage du planificateur et de l’étape musicale, temperature, top_p, top_k et repetition_penalty, pour qui les veut en chiffres. Chaque case laissée vide suit la Variété du plan (le planificateur) ou l’Interprétation (l’étape musicale) et affiche sa valeur en gris ; une valeur saisie remplace celle-là seule, et la carte indique alors *(personnalisé)* à côté du Plan ou de l’Interprétation. Les valeurs sont enregistrées avec la prise et son fichier de recette. Des valeurs éloignées des préréglages peuvent faire écrire au planificateur une partition impossible à rendre.

### Que mettre dans la zone Style {#what-to-put-in-the-style-box}

YuE2 lit ceci comme la description d’un enregistrement : décrivez donc un enregistrement. Langue, genre, voix,
instruments, ambiance, tempo et production, à peu près dans cet ordre, le tout en une phrase. Les simples listes de tags
fonctionnent moins bien, et les marqueurs de section comme `[Verse]` vont dans les paroles, pas ici.

Les puces **Chant** en dessous écrivent dans le style pour vous : femme, homme ou duo, et un caractère
comme soufflé ou rauque. C’est un raccourci de saisie, et vous pouvez modifier le résultat à la main.

**Sons**, sous la case, propose des instruments, des façons de jouer, des genres, de la production et du rythme. Cliquez sur l'un d'eux pour l'ajouter au style, de nouveau pour le retirer, et réglez ses quatre barres pour dire à quel point vous le voulez, de Discrète à Principale. Les instruments sont rangés par groupes, comme Synthés, Cordes et Cuivres : cliquez sur un groupe pour l'ouvrir. Ce que vous tapez dans la case s'y affiche aussi. Pour tirer un style d'un enregistrement, voir [Extraire le style](#extracting-the-style).

### Rédiger les paroles {#drafting-the-lyrics}

**La structure.** Au-dessus de la zone des paroles, tant qu'elle ne contient aucun mot, une chanson a une **structure** à construire, comme un instrumental : une liste de sections que vous pouvez réordonner, retirer et compléter (intro, couplet, pré-refrain, refrain, pont, interlude, outro).

- **Partir de…** la remplit avec une forme courante, et l'infobulle de chaque forme dit à quoi elle convient.
- Un **interlude** est un passage instrumental : le rédacteur met sa balise sur une ligne à part, et le planificateur le joue avec la voix instrumentale.
- **Mettre les sections dans la zone des paroles** y dépose les balises comme sections vides, sous lesquelles écrire à la main.
- Dès que la zone contient des mots, les paroles sont ce qui est chanté et la structure s'efface.

**Écrire les paroles**, à côté de la zone des paroles, demande de quoi parle la chanson et écrit des mots pour les sections que vous avez construites.

- **Lignes par couplet ou refrain** fixe la longueur de chacun : plus de lignes dans une section font une chanson plus longue, car le planificateur écrit à peu près autant de musique qu'il y a de mots.
- Le style au-dessus donne l'ambiance.
- Gemma écrit le brouillon sur le même moteur, et il arrive dans la zone avec un titre si vous n'en aviez pas donné ; un [LLM externe](#external-llm) peut l'écrire à la place, configuré dans les Paramètres.
- La fenêtre se ferme dès que le brouillon commence, et la progression s'affiche à côté de la zone des paroles.

Les boutons de l'éditeur de paroles ajoutent aussi n'importe laquelle de ces sections, ainsi que des repères de voix (+ Homme, + Femme, + Les deux).

**Comment sonnent les lignes** fixe le rythme et la rime que vise le rédacteur, de *Naturel* (par défaut) à *Court et percutant* ou *Long et fluide* : [Les paroles](#the-words) les détaille.

C'est un premier jet. Les lignes ont métrique et rime, mais un modèle se tourne vers des images familières, et rien ne vérifie si une ligne appartient déjà à quelqu'un d'autre. Relisez-le et faites-le vôtre avant de planifier.

---

## Écrire une chanson à partir d’un prompt : toutes les options {#writing-a-song-from-a-prompt-every-option}

**+ Chanson** offre désormais beaucoup de choix. Aucun n’est obligatoire : un style et quelques paroles suffisent, comme dans
[Votre première chanson](#your-first-song). Ce chapitre les passe tous en revue dans l’ordre où l’éditeur les montre,
ses trois colonnes (la chanson, les paroles et le son), puis ce qu’il faut faire après le plan. Il se termine par un
tableau des souhaits courants, comme une chanson plus longue ou un refrain qui sonne autrement que le couplet.

Les colonnes peuvent être élargies ou rétrécies : faites glisser la barre entre deux d’entre elles (elle apparaît quand la souris passe sur l’espace qui les sépare), et double-cliquez dessus pour retrouver les largeurs habituelles. Les largeurs sont gardées dans ce navigateur. Dans une fenêtre étroite, les colonnes se placent les unes au-dessus des autres.

### La chanson {#the-song}

- **Titre.** Facultatif. S’il est vide, la première ligne des paroles est utilisée.
- **Style.** La liste **Choisir un style…** contient 200 points de départ, de l’afrobeats au zydeco, par ordre alphabétique.
  En choisir un remplit la zone Style d’une description complète, que vous pouvez ensuite modifier. Les puces en dessous sont dix départs
  rapides pour une chanson : warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B et dance pop. Voir [Que mettre dans la zone Style](#what-to-put-in-the-style-box).
- **Écrire le style.** Saisissez une brève idée dans la zone Style et appuyez sur **Écrire le style** à côté de **Choisir un style…** pour la
  développer en un prompt de style YuE2 riche et détaillé couvrant le sous-genre et l’époque, les instruments précis et leurs techniques de jeu,
  le groove rythmique et de basse, le tempo, la couleur harmonique, le caractère de production, l’ambiance et le phrasé vocal (ou les instruments
  solistes en mode Instrumental). Cela utilise le LLM choisi dans Paramètres : votre LLM externe s’exécute aussitôt sans attendre derrière un
  rendu, tandis que Gemma en local fait la queue sur le GPU et se décharge une fois terminé. Le mot déclencheur d’un LoRA de style actif est
  conservé au début.
- **Enregistrer votre propre style.** **Enregistrer**, à côté de la liste, garde le contenu de la zone Style sous un nom que vous lui
  donnez. La première entrée de la liste, **Styles enregistrés**, ouvre ceux que vous avez gardés ; la corbeille à côté en supprime un, et la
  recherche de la liste les trouve avec les 200. Enregistrer sous un nom déjà utilisé remplace ce style. Le mot déclencheur d’une
  LoRA de style n’est pas conservé, et il est remis pour le LoRA choisi quand vous utilisez le style.
- **Un tempo dans le style n’est qu’une indication.** Le planificateur choisit souvent le sien. Pour fixer le tempo, utilisez **Tempo imposé** dans
  Avancé.
- **Chant.** Les puces écrivent une voix (femme, homme, duo et un caractère) dans le style pour vous.
- **LoRA de style.** Sous la colonne du son. Voir [LoRA de style](#style-loras).

### Les paroles {#the-words}

**La structure.** Au-dessus de la zone des paroles, tant qu’elle ne contient pas de mots, il y a une liste de sections : l’ordre que
suivra la chanson. Chaque ligne peut être changée en une autre section, montée ou descendue (ou glissée), ou supprimée, et les
puces sous la liste ajoutent une section. Les sections sont intro, couplet, pré-refrain, refrain, pont, interlude et outro.
Un **interlude** est un passage instrumental : il n’a pas de paroles, et le planificateur le joue avec la voix instrumentale.
(`solo` n’est pas une section que connaît le planificateur ; l’interlude est la façon d’en demander un.)

**Partir de…** remplit la liste avec une forme courante. Survolez une option pour voir à quoi elle convient :

| Forme | Sections | Convient à |
|---|---|---|
| Couplet, refrain, pont | couplet, refrain, couplet, refrain, pont, refrain | la chanson classique : pop, rock, country |
| Courte | couplet, refrain, couplet, refrain | folk, punk, rock and roll des débuts |
| Intro et outro | intro, couplet, refrain, couplet, refrain, outro | ballades, soft rock, auteurs-compositeurs |
| Récit | couplet, couplet, refrain, couplet, refrain, outro | chansons narratives, folk, country |
| Pop avec pré-refrain | couplet, pré-refrain, refrain, couplet, pré-refrain, refrain, pont, refrain | pop moderne, dance-pop, pop rock |
| Accroche d’abord | refrain, couplet, refrain, couplet, refrain, pont, refrain | pop de l’ère du streaming, indie pop |
| Court et simple | couplet, refrain, couplet, refrain, refrain | punk, garage rock, rockabilly |
| Hip-hop | intro, couplet, refrain, couplet, refrain, couplet, outro | rap, hip-hop, trap, R&B |
| Double pont | couplet, refrain, couplet, refrain, pont, pont, refrain, refrain | ballades puissantes, rock progressif et symphonique |
| Interlude | couplet, refrain, interlude, couplet, refrain, pont, refrain | rock, pop rock, indie |
| Toutes les parties | intro, couplet, pré-refrain, refrain, interlude, couplet, pré-refrain, refrain, outro | pop, dance-pop |

**Combien de sections.** Le planificateur écrit en général 8 à 10 sections, quoi que demandent les paroles, donc une liste de plus
de 10 est condensée et les paroles des sections abandonnées ne sont pas chantées. Le constructeur le signale quand la liste est
aussi longue. Une chanson ne s’allonge pas en ajoutant des sections ; chacune devient seulement plus courte. Voir
[Allonger la chanson](#making-the-song-longer).

**Mettre les sections dans la zone des paroles** insère les sections comme tags vides, prêtes à recevoir vos lignes. Dès que la zone contient
des mots, ce sont les paroles qui sont chantées, et le constructeur s’efface.

**Écrire les paroles.** Décrivez de quoi parle la chanson et un modèle écrit des paroles pour les sections que vous avez construites. Il demande
trois choses :

- **Lignes par couplet ou refrain** (4, 6 ou 8 ; 6 par défaut). Plus de lignes dans une section donnent une chanson plus longue,
  car le planificateur écrit à peu près autant de musique qu’il y a de mots. Une intro, un pont ou une outro restent à 2 à 4 lignes,
  et un interlude n’en a aucune.
- **Comment sonnent les lignes.** La liste montre les syllabes que vise chaque ligne. L’ancien auteur produisait presque toujours les mêmes
  lignes rimées de huit syllabes, ce qui change ici :

| Choix | Vise | Ce que vous obtenez |
|---|---|---|
| Naturel (par défaut) | 3-13 syllabes | Un mélange de lignes courtes et longues, quelques rimes, pas de pulsation régulière |
| Rimes régulières | 6-10 syllabes | Des lignes égales rimant deux à deux : la forme traditionnelle, et ce que faisait l’auteur auparavant |
| Rythme parlé | 5-14 syllabes | Conversationnel et rythmé, comme la parole ou le rap, avec des rimes internes |
| Rimes libres | 4-13 syllabes | Quelques rimes, quelques assonances, parfois rien, et des lignes de longueurs différentes |
| Court et percutant | 3-6 syllabes | Des lignes courtes et des phrases répétées |
| Long et fluide | 10-14 syllabes | De longues lignes qui s’enchaînent comme une pensée |

  Le dernier choix est mémorisé. Ce sont des objectifs, pas des garanties : un modèle de langage les suit de près pour les
  extrêmes (court et percutant, long et fluide) et plus librement pour les nuances.
- **La consigne** elle-même, avec vos propres mots, et le style au-dessus, qui donne l’ambiance. La consigne est gardée avec la prise,
  si bien qu’ouvrir une prise et appuyer sur **Écrire les paroles** montre ce qui avait été demandé, prêt à être modifié et réécrit.

Le brouillon arrive dans la zone des paroles, et la fenêtre se ferme dès qu’il commence. C’est un premier jet : lisez-le et faites-le
vôtre.

**Suivre exactement cette structure** (la case sous la zone des paroles, décochée par défaut). Le planificateur prend les tags de section
des paroles comme une indication, et livré à lui-même il écrit sa propre forme : il ajoute souvent une intro et une outro,
remplace un pont par un interlude et un couplet, ou condense une longue liste. Avec ceci coché, le plan écrit exactement les
sections que nomment les paroles, dans cet ordre, et aucune autre. Il ne peut pas ajouter d’intro ou d’outro que vous n’avez pas
listée. Le planificateur décide toujours de la musique et du moment où commence chaque section. Cela ne vaut que pour les chansons.

**Qui chante chaque ligne : les indications de voix.** Une ligne seule entre crochets qui nomme une voix indique qui chante les
lignes suivantes, jusqu’à la prochaine indication ou la prochaine section :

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

Écrivez un repère sous la forme `[male voice]`, `[female voice]` ou `[both voices]`, chacun sur une ligne à part entre crochets.

- L'éditeur de paroles agrandi a les boutons **+ Homme**, **+ Femme** et **+ Les deux** dans son en-tête pour les insérer au curseur.
- Ce sont les formes avec lesquelles la fonction a été essayée, ainsi que `vocal` pour `voice` (`[female vocal]`) et `[male and female voices]` pour les deux.
- Vous pouvez ajouter vos propres mots après une virgule, comme dans `[female voice, soft and close]` ; ils ne changent pas qui chante.
- Une section sans repère est laissée au planificateur.
- D'autres graphies sont lues aussi, pour que des paroles écrites ailleurs ne soient pas ignorées : `[man]`, `[woman]`, `[duet]`, un repère dans la balise d'une section comme `[Verse 2 - female vocal]`, et un repère entre parenthèses, `(female voice)`. Les crochets sont l'habitude la plus sûre : les mots entre parenthèses sont d'ordinaire des chœurs, et peuvent être chantés.

**Un repère seul ne décide pas de la voix.** Qui chante dépend surtout de la hauteur à laquelle la mélodie est écrite : la même ligne une octave plus haut est chantée par une femme, et le planificateur aime écrire un couplet sur deux octaves, en changeant toutes les quatre lignes environ, quel que soit le repère.

- **Les voix suivent les repères** (une case sous la zone des paroles, affichée dès que les paroles ont un repère ; cochée pour une nouvelle prise) tient les repères : quand le plan est écrit, chaque passage repéré de la mélodie est déplacé d'octaves entières là où chante cette voix, grave pour un homme et aigu pour une femme. Rien d'autre ne change dans le plan.
- C'est refait avant chaque rendu, donc cela suit un changement des paroles ou de la partition.
- Sur la page Partition, **Voix selon les repères** fait la même chose une fois sur la partition de la zone, pour une prise faite sans la case ; enregistrez la partition et faites-en le rendu.

Trois choses à savoir :

- **Qui chante une ligne reste en partie le hasard.** Avec la mélodie au bon endroit, la plupart des lignes vont à la voix
  indiquée, mais un rendu peut tout de même en donner une à l’autre voix. Refaites le rendu avec une autre seed, ou utilisez
  **Essayer encore**.
- **Les deux** place la ligne là où chante une femme et laisse la seconde voix au rendu, qui en fait souvent entrer une
  dans un refrain. Cela demande un duo plutôt que de le créer : la part de la seconde voix varie d’un
  rendu à l’autre. Il n’existe pas encore de moyen d’écrire deux chanteurs sur une ligne sans que les paroles en souffrent.
- Une prise faite avant l’existence de cette case garde sa partition telle quelle ; cochez-la, ou utilisez **Voix selon les repères**, pour l’ajuster.

**Écrire à la main.** Le bouton Agrandir ouvre un éditeur pleine taille avec des boutons pour intro, couplet, pré-refrain,
refrain, pont, interlude, outro et instrumental. Une section est une ligne comme `[Verse]` suivie de ses lignes ; un
tag sans ligne en dessous, comme `[Interlude]`, est un passage instrumental.

### Le son {#the-sound}

- **Harmonie** (le curseur) : à quel point les accords sont audacieux. Une nouvelle chanson démarre sur **Variée**, avec l’interprétation
  sur **Large** (et **Standard** pour les reprises) : lors de nos propres essais, cette paire a donné les versions les plus intéressantes musicalement, c’est donc un bon point de départ. Réglez
  l’un ou l’autre à votre goût. Les prises existantes gardent ce avec quoi elles ont été faites. Livré à lui-même, le planificateur tend à écrire une boucle
  de quatre accords et à l’utiliser pour chaque section, et chaque cran l’en éloigne un peu plus. Les crans s’ajoutent les uns
  aux autres :

  | Cran | Ce qu’il fait aux accords | À choisir quand |
  |---|---|---|
  | Familière | Rien : les accords de YuE2, souvent une seule boucle pour toute la chanson | Vous aimez la première idée du planificateur, ou voulez l’accompagnement le plus simple |
  | Variée | Décourage la répétition exacte des accords qu’il vient d’utiliser, il les recolore donc (un F, puis un Fmaj7) mais reste dans la tonalité | La boucle paraît trop uniforme et la chanson doit rester conventionnelle |
  | Colorée | Pareil, en plus fort : couplet et refrain se séparent, avec des accords plus riches. Une section ne peut pas non plus commencer sur les mêmes accords que la précédente, donc un refrain ne démarre plus comme son couplet | Vous voulez que le refrain soit un élan, pas une répétition. Un bon premier cran |
  | Aventureuse | Décourage les *fondamentales* récemment utilisées, pas seulement les graphies, l’harmonie doit donc voyager, et il emprunte des accords hors de la tonalité | Vous voulez du mouvement et de la surprise, et repérerez un accord qui sonne bizarre |
  | Hors cadre | Audacieux, avec une attirance pour les accords hors tonalité | Les expériences. Attendez-vous à rejeter certains plans |

  À partir de Coloré, les choix d’accords diffèrent davantage d’une section à l’autre : plus d’accords différents dans une
  chanson, plus de motifs de quatre mesures qui ne se répètent pas, et moins de refrains qui copient le début du couplet. Le plan reste
  une chanson normale, il vaut donc la peine d’essayer un ou deux crans de plus avant d’aller chercher une Variété du plan plus sauvage.
  Dans **Avancé**, **Les sections commencent différemment** peut être réglé sur *Toujours* ou *Jamais* pour essayer un plan avec et sans
  la règle du refrain ; la valeur par défaut, *Suivre l’harmonie*, est active à partir de Coloré. Un style comme la trap ou l’ambient est souvent
  fondé sur des boucles par nature, attendez-vous donc à un changement moindre qu’en pop ou en rock. Voir [Harmonie](#harmony) pour les mesures.
- **Variété du plan.** La liberté avec laquelle le planificateur écrit tout le reste. Voir [Variété du plan](#plan-variety).
- **Interprétation.** Comment les notes sont jouées au rendu. Voir [Interprétation](#interpretation).
- **Durée maximale.** Le plus tard que la chanson puisse s’arrêter. Voir [Durée](#length).
- **Mode.** *Complet* garde les accords du plan ; *mélodie* laisse l’accompagnement libre. *Sans partition*, pour les chansons, n’écrit
  aucun plan : voir [Une chanson sans partition](#a-song-with-no-score).
- **Seed**, et **garder cette seed**. Voir [La seed, et reproduire une prise](#seed-and-reproducing-a-take).
- **Finition de production** et **Normaliser le volume.** Voir [Finition de production](#production-polish).
- **Lancer le rendu dès que le plan est prêt**, à côté du bouton au pied de la fenêtre, enchaîne le plan et le rendu
  sans s’arrêter entre les deux. C’est coché au départ, et l’éditeur retient votre choix. Décochez pour lire le
  plan d’abord.
- **Avancé** (le bouton de l’en-tête) : étapes de diffusion, Suivre le style/CFG, Éviter, Verrouillage de tonalité, Verrouillage du tempo, la partition la plus longue,
  limite de maintien d’accord, bonus d’harmonie hors tonalité, Sections qui commencent différemment, loudness cible et fondu de fin. Voir
  [Réglages avancés](#advanced-settings).
- **Mastering** (le bouton à sa gauche, ou appuyez sur **M**, quand la prise a du son) ouvre le rack de mastering au-dessus de l'éditeur pour la prise qu'il contient. Le bouton est vert tant que le rack change le son de la prise. Basculez entre les bus **Master** et **Chant** dans la barre sous l'en-tête pour sculpter tout le mix ou traiter la voix isolée séparément avec les réglages en direct **Niveau du chant** (-12 à +12 dB), **Fond** (-12 à +6 dB) et **Solo** (écoute en direct uniquement ; les prises avec voix enregistrée, y compris celles avec harmonie vocale, conservent automatiquement leurs moitiés voix et accompagnement d'avant le mix, tandis que les autres prises chantées utilisent des stems séparés ou proposent **Créer les stems**). Les modules du rack, dans l'ordre :

  1. **Réducteur de bruit et gate DS-201** (plus bas)
  2. Un égaliseur de type 1073
  3. Un égaliseur paramétrique
  4. Un compresseur
  5. **501 Chorus Echo** (plus bas)
  6. Un élargisseur stéréo (bus Master)
  7. **Réverbération de mastering 480L** (plus bas)
  8. **Espace 3D** (bus Master, plus bas)
  9. Un limiteur

  Chaque module se replie sur sa barre avec la flèche à sa gauche, et la prise retient lesquels sont repliés. Les potentiomètres et faders s'ajustent par cliquer-glisser vertical (**Maj** pour un réglage fin, double-clic pour réinitialiser) afin que le défilement à deux doigts au pavé tactile fasse toujours défiler le rack proprement.

  **Moteur DSP (`WEBAUDIO | WASM`).** Le sélecteur dans l'en-tête du rack est réglé par défaut sur **WASM**, qui exécute toute la tranche de mastering (réducteur de bruit et gate DS-201, égaliseur 1073 et paramétrique 7 bandes 64 bits à suréchantillonnage 2x, compresseur FET 76-LN sans latence, 501 Chorus Echo, élargisseur stéréo vintage, réverbération algorithmique 480L et limiteur brickwall true-peak 670 à suréchantillonnage 4x avec mesure LUFS et true-peak ITU-R BS.1770-4) en une seule passe AudioWorklet Rust WebAssembly. Revenez sur **WEBAUDIO** à tout moment pour comparer ; en HTTP distant non chiffré (où les navigateurs désactivent AudioWorklet), le rack bascule automatiquement sur Web Audio.

- **Réducteur de bruit et gate DS-201**, premier maillon de la chaîne sur les bus Master et Chant (en WASM comme en Web Audio), associe deux étages indépendants de contrôle du bruit avec 6 préréglages d'usine :
  - **DE-NOISER :** un réducteur de bruit adaptatif large bande respectueux de la musique pour le souffle continu, le ronflement et l'air de pièce, avec les modes de ciblage **BROAD** (spectre complet), **HISS** (souffle haute fréquence de bande, de micro et d'air) et **HUM+HISS** (ronflement secteur 50/60 Hz, grondement et souffle dans le haut du spectre tout en protégeant le cœur de la voix), la profondeur **SUPPRESS** (`0-100%`), le plafond de sensibilité **FLOOR** (`-75` à `-20 dB`) et un vumètre LED de réduction en dB en direct.
  - **KEY FILTER :** façonne le signal de déclenchement sidechain avec **LO CUT** (`20 Hz` à `2 kHz`, pour rejeter la repisse de grosse caisse et de basse) et **HI CUT** (`500 Hz` à `20 kHz`, pour rejeter la repisse de charleston et de cymbales), plus **KEY LISTEN** en écoute directe uniquement pour isoler le signal filtré pendant le réglage des coupures (jamais intégré aux exports).
  - **DYNAMICS :** bascule entre un **EXPANDER** descendant progressif à coude doux et un **GATE** à hystérésis à double seuil, avec **THRESH**, **RATIO / HYST**, **RANGE** (plancher d'atténuation de `-80` à `0 dB`), **ATTACK**, **HOLD**, **RELEASE**, les voyants tricolores **CLOSED / HOLD / OPEN** et un vumètre d'atténuation en direct.

  **L'égaliseur paramétrique.** Chacune de ses sept bandes est un point sur le graphique :

  - Faites glisser un point horizontalement pour sa fréquence, et verticalement pour son gain.
  - Tournez la molette dessus pour sa largeur ; double-cliquez pour le remettre en place.
  - La bande sous le graphique fixe le type de la bande choisie (coupe-bas, plateau bas, cloche, coupe-bande, plateau haut, coupe-haut) et l'active ou la désactive.
  - **Plat** remet chaque bande à 0 dB, et le bouton dans l'angle du graphique change le nombre de décibels affichés.

  **Touches.** Rack ouvert, la barre d'espace lance et met en pause la prise, **M** ferme le rack et les flèches s'y déplacent et règlent le volume, comme sur la page principale. Échap ferme le rack, et une seconde fois l'éditeur.

- **501 Chorus Echo**, entre le compresseur et l'élargisseur/la réverbération sur les bus Master et Chant, modélise une unité classique d'écho à bande, de chorus stéréo BBD et de réverbération à 3 ressorts :
  - Bouton **CHORUS** + potentiomètre **INTENSITY** : chorus stéréo doux à double phase.
  - Boutons **ECHO** et **S on S** : délai à bande à 4 têtes (**MODE** 1 à 6 : `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) plus la tête Sound-on-Sound extra-longue (`0,55 s` à `1,8 s`), avec saturation de bande, amortissement des aigus dans le feedback, léger pleurage et scintillement, **REPEAT / SINGLE** (feedback contre slapback unique), **DIRECT ON/OFF** (kill-dry) et **SYNC** optionnel calé sur le BPM détecté de la prise (`1/16` à `1/2`).
  - **REVERB** (**VOLUME** de `OFF` à `100%`) : réverbération à cuve 3 ressorts, plus **TONE** sur le signal wet uniquement (**BASS** et **TREBLE**, ±10 dB), vumètre d'entrée à LED et 8 préréglages d'usine.

- **Réverbération de mastering 480L**, entre l'élargisseur et Espace 3D, ajoute un espace de studio vintage taillé pour le mastering : 6 algorithmes de base (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* et *Room*), 32 préréglages classiques de banque 480L v3.0 et de mastering avec sélecteurs <strong>&lt;</strong> / <strong>&gt;</strong>, filtres passe-haut et passe-bas pré-réverb commutables en 12/24 dB/oct, matrices Mid/Side en entrée et sortie, un **Ducker dynamique wet** piloté par le signal dry avec vumètre de réduction de gain à 8 LED, largeur stéréo (0–150 %) et un **Mono-Maker** à 24 dB/oct, mix Dry/Wet en phase linéaire avec **Échelle Mastering** (course fine de 0–10 %), **Delta (Solo Wet)**, ainsi qu'un basculement entre l'interface **LARC** classique à 6 faders et la **Vue Mastering** tout-en-un.

- **Espace 3D**, un module du rack entre la réverbération et le limiteur, place la prise autour de vous pour le casque, de l'une de deux façons :

  | Depuis | Ce que vous réglez |
  |---|---|
  | **Mix** | Deux haut-parleurs virtuels devant (**Largeur**) et deux derrière (**Arrière**), avec **Surround** qui fixe la part de largeur et d'ambiance du mix jouée par ceux de derrière ; faites aussi glisser les haut-parleurs sur le cercle. **Hauteur** les élève tous et **Pièce** ajoute une courte pièce. |
  | **Stems** | Chaque stem de la prise est placé à part : choisissez-en un sous le cercle, puis faites-le glisser autour du cercle pour le placer, et la molette l'élargit. **Créer les stems** ouvre la fenêtre Stems quand la prise n'en a pas. |

  **Devant**, **Large** et **Autour** règlent tout d'un coup. Ce que vous entendez est pour le casque et ne fait jamais partie du fichier de la prise. Pour le garder :

  - **Télécharger**, sous Casque, l'enregistre en WAV.
  - **FLAC** et **AC-3**, sous Enceintes 5.1, enregistrent la prise pour des enceintes surround (depuis les stems, chacun va aux enceintes de part et d'autre de sa place).
  - La fenêtre Enregistrer de la prise propose les mêmes téléchargements tant que son Espace est actif.

### Allonger la chanson {#making-the-song-longer}

La durée d’une chanson est fixée par son plan, et le rendu suit la durée du plan. Voici ce qui la fait varier :

| Pour obtenir… | Faites ceci |
|---|---|
| Une chanson plus longue | Donnez plus de lignes à chaque section (**Lignes par couplet ou refrain** : 6 ou 8) |
| Une chanson plus lente et plus longue | Réglez un **Tempo imposé** dans Avancé. Le même plan à un BPM plus bas dure plus longtemps |
| Une chanson plus longue en ajoutant des sections | Cela ne marche pas : un plan a environ 8 à 10 sections, donc d’autres ne font que raccourcir ou être condensées |
| Plus que ce que permet le plan | Écrivez un nouveau plan ; les durées varient beaucoup d’une exécution à l’autre avec les mêmes paroles |
| Une chanson qui s’arrête à la fin de ses paroles | Augmentez la limite de durée seulement si elle est coupée ; la limite est un plafond, pas une cible |

### Après le plan {#after-the-plan}

- **Rendre cette partition** crée une nouvelle prise dès que la prise ouverte a déjà de l’audio, si bien qu’un rendu n’écrase jamais une prise
  que vous voudriez comparer. Une prise encore sans audio est complétée.
- **Garder cet air** (après avoir changé les paroles d’une prise) : chante la partition de la prise avec les nouvelles paroles, en une nouvelle prise. La
  mélodie ne peut pas gagner de sections ni de notes, donc si vos paroles ont plus de sections que la mélodie, ou bien plus ou bien moins
  de syllabes qu’elle n’a de notes (de longues lignes sur une mélodie faite pour des courtes, ou l’inverse), la
  case se décoche d’elle-même et un nouveau plan est écrit, avec une ligne qui dit pourquoi. Voir [Même mélodie, nouvelles paroles](#same-tune-new-words).
- **Filtrer la bibliothèque.** Les bascules **Chanson**, **Reprise** et **Instrumental** à côté des filtres n’affichent que ces
  types dans l’espace ouvert ; choisissez-en plusieurs, ou aucun pour tous les types.

---

## Lire et corriger le plan {#reading-and-fixing-the-plan}

Le plan est écrit en **notation ABC** : de la musique en texte brut, des lettres au lieu de points sur une portée.
Chris Walshaw l’a conçue au début des années 1990 pour envoyer des airs folk par e-mail, et elle est restée.

Vous n’avez pas besoin de la lire. L’application affiche le même plan sous forme de **grille d’accords** et de vraie **notation
sur portée** sous l’éditeur, et **Piano roll** ouvre le tout en grand. Mais le texte est ce que YuE2
a écrit et ce à partir de quoi il fait le rendu, il vaut donc la peine de savoir s’y repérer.

### Lire un plan {#reading-a-plan}

Un plan commence par un en-tête, une lettre et deux-points par ligne :

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Ligne | Signifie |
|---|---|
| `X:1` | le numéro de l’air. Tout fichier ABC en commence un |
| `M:4/4` | la mesure — quatre temps par mesure |
| `L:1/32` | la durée unitaire : une lettre seule dure une triple croche |
| `Q:1/4=120` | le tempo — une noire à 120 battements par minute |
| `V:` | déclare une voix. YuE2 en écrit deux, une ligne vocale et une instrumentale |
| `K:D#m` | la tonalité, ré dièse mineur. `K:` vient toujours en dernier dans l’en-tête |

Puis la musique elle-même :

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **Les notes sont des lettres.** `d16` est un ré qui dure 16 unités. Les minuscules sont une octave au-dessus des majuscules,
  et `'` ou `,` les décalent encore.
- **`-` lie** une note à la suivante, pour qu’elles sonnent comme une seule.
- **`z` est un silence**, avec une durée comme une note. Un `Z` majuscule est un silence d’une mesure entière.
- **Les accords sont entre guillemets doubles**, comme `"D#m"`, et se placent devant la note sur laquelle ils commencent. C’est
  ce que modifie **rechercher et remplacer**.
- **`|` est une barre de mesure**, et **`%` ouvre un commentaire** — c’est ainsi que les sections sont marquées :
  `% intro`, `% verse`, `% chorus`.

Ce fragment dit donc : ré dièse mineur, quatre temps, 120 battements par minute, et pendant l’intro la
voix se tait en portant l’accord, tandis que l’instrument joue un ré et un la liés, puis sol et la.

Deux conséquences pratiques. **Modifier les accords est sans risque**, même si les notes paraissent opaques — ce ne sont que
les parties entre guillemets, et tout le reste peut rester tel quel. Et **si vous modifiez le plan, le rendu
utilise ce que vous avez modifié**, donc corriger un plan est souvent plus rapide que d’en retirer jusqu’à en avoir un bon.

### L’écouter {#hearing-it}

L’onglet **Notation** a un lecteur au-dessus des portées. Appuyez sur **Lire** pour entendre le plan tel que la zone
le contient, modifications comprises, pour juger à l’oreille une mélodie dont vous doutez avant de lui consacrer un rendu.
Les notes jouées sont mises en évidence au fur et à mesure, et son réglage de tempo ne change que l’aperçu,
pas la partition. Le lancer arrête ce que jouait la barre du lecteur, car deux choses à la fois ne servent
à personne, et fermer la fenêtre — ou passer à Grille ou Paroles — l’arrête aussi, pour que rien ne
continue de jouer sans commande à portée de main.

**Instruments** joue chaque voix avec un instrument que nomme le style, plutôt qu'un piano tout du long :

- Un style qui dit *electric guitar, drums* s'entend avec une guitare, ses accords joués par une autre, et une basse dessous. Une ligne chantée est jouée par une voix, et la mélodie d'un instrumental ne l'est pas.
- Un style qui nomme une batterie reçoit aussi une partie de batterie, écrite sur la mesure de la partition — un backbeat pour le rock, du quatre temps pour la danse, une ride pour le jazz, quelque chose de plus clairsemé pour une ballade — et elle joue du début à la fin, puisque la partition n'a pas de sections où se taire.
- La ligne à côté du lecteur dit ce qui a été choisi, et décocher la case revient au piano que vous entendriez sinon.

C'est une lecture du style, pas du rendu : YuE2 décide de l'interprétation réelle et ajoute des parties que la partition n'a jamais eues, prenez-le donc comme le plan joué dans les bonnes couleurs plutôt que comme le son de la prise.

**Télécharger le MIDI** enregistre la partition pour une STAN :

- Chaque partie est une piste à part, sur son propre canal, avec l'instrument utilisé par l'aperçu réglé sur ce canal : la ligne chantée, la ligne instrumentale et, sauf si vous décochez **Accords**, les symboles d'accords comme partie d'accords avec sa basse à côté (le seul endroit où l'harmonie est écrite en notes), et la batterie sur le canal 10 quand le style en demande.
- Les instruments sont des numéros de programme General MIDI, donc votre STAN les joue avec ses propres sons, et le tempo et la mesure sont dans le fichier.
- Un plan qui change de mesure en cours de route est écrit dans la mesure par laquelle il commence — seule celle-là est enregistrée — tandis que les notes gardent leurs durées.

Cliquer sur une note des portées place le curseur sur l'ABC qui l'a écrite.

**Hors tessiture.** Une partition avec une note au-dessus ou au-dessous de ce que ces instruments peuvent jouer est jouée décalée d'octaves entières jusqu'à ce qu'elle tienne, et la ligne à côté du lecteur dit de combien ; les portées, le fichier MIDI et la partition elle-même ne changent pas. Les instruments n'ont pas tous la même étendue — une basse descend bien plus bas qu'un piano —, d'où la ligne quand une partition est décalée. Une partition sans notes n'a rien à jouer et le dit.

**Les sons.** Le lecteur a besoin de ses échantillons de notes, qui ne font pas partie de l'app : chaque instrument pèse environ 7 Mo, est récupéré à sa source la première fois qu'un aperçu l'utilise et gardé dans la bibliothèque, si bien qu'il marche ensuite hors ligne. **Lire** récupère ce dont la partition a besoin puis démarre, et **Récupérer les sons** récupère la même chose sans lire, pour qui préfère l'avoir prêt d'avance.

### Le piano roll {#the-piano-roll}

Cliquez sur **Piano roll**, en haut de l'éditeur, pour voir et modeler la mélodie sur une grille de hauteurs et de temps plutôt que de modifier des lettres ABC. **Terminé** le ferme.

La partition est présentée en calques : **Chant** (l'air chanté, bleu ciel), **Instr.** (l'instrument, ambre), **Harmonie** (vert) et **Accords** (pâles, derrière l'air). **Calque**, en haut à gauche, choisit ce sur quoi vous travaillez. Dans **Tous**, tout peut être sélectionné et modifié, et une nouvelle note rejoint le calque de la dernière note cliquée. Dans un autre, seul ce calque peut être sélectionné, les nouvelles notes y vont et le reste est estompé. L'œil à côté d'un calque le masque, et le haut-parleur le coupe. Choisir un calque ne change aucune note : **Déplacer vers…** met les notes sélectionnées dans un autre.

La piste **Vocal** est une seule ligne chantée : un rendu chante sa mélodie, donc les notes empilées (une harmonie écrite au-dessus de la mélodie) ne sont pas chantées, et le rouleau l’indique à côté de la tonalité et du tempo. Une note empilée ne prend pas de mot à elle, et les mots suivants restent à leur place. Pour des harmonies, demandez-les dans le style (par exemple « vocal harmonies » ou « backing vocals »).

La piste **Harmony** (verte) contient l’harmonie que vous écrivez vous-même, sur les seuls mots que vous choisissez : jusqu’à trois notes empilées sur la mélodie. Elle est gardée dans la partition mais jamais envoyée à YuE2 : une fois la prise rendue, la voix de la prise la chante, une copie de la voix principale réaccordée sur chaque note écrite (voir [Harmonie vocale](#vocal-harmony)). Une note écrite ne sonne que pendant que la voix principale chante, sur son rythme et ses mots. **Déplacer vers Harmonie**, à côté de l’avertissement sur les notes empilées, garde la mélodie dans la piste Vocal et déplace les notes empilées dessus vers la piste Harmony.

#### Modifier les notes {#editing-notes}

- **Ajouter une note :** Cliquez sur un endroit vide de la grille. La note s'entend aussitôt, et dure autant que la dernière que vous avez allongée ou raccourcie, sinon un pas de la **Grille**.
- **Sélectionner des notes :** Cliquez sur une note, ou maintenez <kbd>Shift</kbd> ou <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> et cliquez sur plusieurs. Tracez un cadre sur un espace vide pour sélectionner un passage. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> sur macOS) ou **Tout sélectionner** sélectionne tout dans le calque sur lequel vous travaillez, ou toute la partition dans **Tous**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> ou **Depuis le curseur ▶** sélectionne de la tête de lecture à la fin.
- **Déplacer des notes :** Glissez une note sélectionnée de côté pour changer son moment, ou vers le haut et le bas pour changer sa hauteur. Tout ce qui est sélectionné suit, paroles comprises. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> déplace les notes sélectionnées d'un demi-ton, et <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> sur macOS) d'une octave.
- **Redimensionner :** Glissez le bord droit d'une note. Si plusieurs sont sélectionnées, toutes s'allongent ou se raccourcissent d'autant. La **Grille** (1/32, 1/16, 1/8 ou 1/4 de note) est le pas de déplacement et d'étirement des notes.
- **Supprimer des notes :** Faites un clic droit ou un double-clic sur une note. Pour en supprimer plusieurs, sélectionnez-les et appuyez sur <kbd>Delete</kbd> ou <kbd>Backspace</kbd>. Si vous supprimez la fin d'une chanson dans **Tous**, les accords et les noms de section des mesures laissées vides partent aussi.
- **Copier, couper, coller et répéter :** Sélectionnez des notes, qui deviennent blanches, et appuyez sur <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) ou **Copier**. <kbd>Ctrl</kbd>+<kbd>X</kbd> les coupe. <kbd>Ctrl</kbd>+<kbd>V</kbd> ou **Coller** les place à partir de la mesure où se trouve la tête de lecture, par-dessus ce qui s'y trouvait, et <kbd>Ctrl</kbd>+<kbd>D</kbd> les répète juste après. Leurs paroles les suivent, et dans **Tous** leurs accords aussi. Une section entière garde son nom là où vous la collez. Collée à la fin de la chanson, ses paroles sont aussi ajoutées à la fin du texte.
- **Annuler et rétablir :** chaque modification, déplacement, redimensionnement, ajout et suppression de note est enregistré dans l’historique. Appuyez sur <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) pour annuler, et <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> ou <kbd>Ctrl</kbd>+<kbd>Y</kbd> pour rétablir.
- **Écouter les touches :** cliquez sur une touche du clavier de piano à gauche pour entendre sa hauteur.
- **Agrandir :** cliquez sur **Agrandir** dans la barre d’outils du haut pour étendre le piano roll à toute la largeur de votre fenêtre de navigateur.

#### Chronologie, sections et accords {#timeline-sections-and-chords}

En haut se trouvent les numéros de mesure avec les sections, et dessous les accords. Cliquez ou glissez dans l'une des deux lignes pour déplacer la tête de lecture.
- **Nommer une section :** Faites un clic droit ou un double-clic dans la ligne des numéros de mesure, tapez son nom (`intro`, `verse`, `chorus`, etc.) et appuyez sur <kbd>Enter</kbd>.
- **Ajouter ou changer un accord :** Faites un clic droit ou un double-clic dans la ligne des accords et tapez son nom, par exemple `Am7` ou `G/B`. <kbd>Enter</kbd> le garde, <kbd>Tab</kbd> passe à l'accord suivant et <kbd>Escape</kbd> laisse tout comme avant.
- **Déplacer un accord :** Choisissez le calque **Accords**. Chaque accord est alors sélectionné, glissé, copié et supprimé en entier.
- **Harmoniser les mesures vides (Combler les vides) :** cliquez sur **Combler les vides** dans la barre d’outils pour remplir les mesures vides de l’accompagnement instrumental avec des notes générées à partir de la progression d’accords.
- **Supprimer les mesures vides (Compacter les vides) :** cliquez sur **Compacter les vides** pour supprimer les mesures vides et silencieuses dans les deux voix, en décalant vers la gauche les notes et accords suivants pour éliminer les trous indésirables de l’arrangement.

#### Jouer un air {#playing-a-tune-in}

- **Un piano sur le clavier de l'ordinateur :** Appuyez sur **Clavier**. La rangée de lettres du milieu joue les touches blanches, celle du dessus les noires, et <kbd>Z</kbd> et <kbd>X</kbd> descendent et montent d'une octave. Les lettres sont affichées sur le piano, à gauche. Appuyez de nouveau sur **Clavier** pour retrouver les raccourcis.
- **Un clavier MIDI :** Branchez-le, appuyez sur **MIDI** et autorisez-le si le navigateur le demande. Il joue et enregistre alors comme les lettres, avec sa pédale de sustain, et il est retrouvé la fois suivante. Le bouton est présent dans Chrome, Edge et Firefox, sur le PC où tourne Yeufonic.
- **Enregistrer :** Appuyez sur le bouton d'enregistrement à côté de **Lire**. Après une mesure de clics, ce que vous jouez est écrit à partir de la tête de lecture, au pas de **Grille** le plus proche. Le bouton nomme le calque où cela va : **● Enregistrer Chant** pour l'air chanté, **● Enregistrer Instr.** pour un instrument. Cela remplace ce que ce calque avait à cet endroit, et une seule annulation le retire.
- **Ce que la prise en fait :** Le chant suit l'air du calque **Chant**. Ce qui est dans **Instr.** sert de guide : YuE2 choisit l'instrument et le joue à sa façon, et une ligne simple ressort plus clairement que beaucoup de notes à la fois. **Harmonie** est chantée par la voix de la prise elle-même : on ne l'entend donc que pendant le chant.

#### Partir de votre propre air {#starting-from-your-own-tune}

Ouvrez le piano roll dans une nouvelle chanson ou un nouvel instrumental encore sans partition, et dessinez ou enregistrez un air. Appuyez sur **Terminé**, puis sur **Rendre cette partition** : la prise garde votre air, et une chanson chante vos paroles dessus. Dans une chanson, laissez une ou deux mesures avant le chant, car YuE2 fredonne ou oublie souvent les premiers mots d'une chanson chantée dès le premier temps.

#### Laisser YuE2 écrire la suite {#letting-yue2-write-the-rest}

**Continuer** garde tout ce qui précède la mesure de la tête de lecture, note pour note, et fait écrire par YuE2 la suite de la partition, jusqu'à la fin de vos paroles ou de la structure d'un instrumental. Cliquez en haut pour choisir la mesure. Appuyez encore pour une autre version, ou annulez pour revenir en arrière. Vous entendez le résultat une fois la partition rendue.

- **Pour finir un air commencé :** écrivez d'abord toutes les paroles, avec leurs balises de section, pour que YuE2 sache ce qui reste à venir.
- **Pour allonger une chanson finie :** ajoutez les nouvelles sections à ses paroles, supprimez sa fin instrumentale si elle en a une, et appuyez sur **Continuer**.
- **Écoutez la nouvelle partie :** ses paroles ne sont pas toujours claires. Dans ce cas, essayez une autre version.

#### Paroles et suivi karaoké {#lyrics-and-karaoke-tracking}

En bas du piano roll, une piste de paroles dédiée aligne chaque syllabe sur la mélodie vocale :
- **Bouton unifié Associer les paroles :** Le bouton partagé **Associer les paroles** choisit automatiquement la meilleure source pour la partition actuelle : **Caler sur l’enregistrement** pour une reprise dont les mots ont été entendus, **Caler sur la prise** pour une prise rendue depuis un prompt, ou **Caler sur la mélodie** en l’absence de repères audio. Cliquez sur la flèche **▾** à côté du bouton pour choisir manuellement **Caler sur l’enregistrement**, **Caler sur la prise** ou **Caler sur la mélodie** à tout moment.
- **Basculer et rétablir :** Une fois appliqué, le bouton s’allume et affiche **Calé sur l’enregistrement**, **Calé sur la prise** ou **Calé sur la mélodie**. Cliquez à nouveau dessus (ou choisissez **Rétablir l’original** dans le menu **▾**) pour remettre les paroles comme elles étaient avant.
- **Caler sur l’enregistrement :** Place chaque mot sur la note où l’enregistrement le chante, à partir des temps entendus et de la grille de battements (y compris les changements de mesure, les intros vides et les longs interludes). Les mots manqués se placent entre les repères voisins et les mots non chantés sont omis sans décaler la suite.
- **Caler sur la prise :** Place chaque mot sur la note où la prise rendue le chante vraiment, avec les battements de la prise et des ancres par tronçons après les longs interludes. La première fois, la voix est séparée et écoutée, ce qui peut prendre quelques minutes ; ensuite c’est rapide. Les passages improvisés ou sautés restent vides plutôt que remplis de mots isolés. Nécessite une prise audio dans une langue comprise par Whisper.
- **Caler sur la mélodie :** Alignement mélodique par phrases qui répartit les paroles sans repères audio, en respectant les silences et en découpant proprement les mots de plusieurs syllabes.
- **Chœurs et échos entre parenthèses :** Les phrases entre parenthèses chantées sur des notes vocales transcrites s’affichent entre parenthèses sur le piano roll pour pouvoir les voir et les modifier ; les lignes parlées sur des silences sont laissées de côté.
- **Modifier les syllabes :** Cliquez sur un mot de la bande (ou sélectionnez une note chantée et appuyez sur <kbd>L</kbd>) et tapez. <kbd>Tab</kbd> passe à la note suivante. Plusieurs mots, ou des syllabes avec tirets (`Hel- lo world`), remplissent aussi les notes qui suivent.
- **Surlignage au survol :** survoler une étiquette de paroles met en évidence la note correspondante sur la grille, et survoler une note vocale met en évidence son étiquette en dessous.
- **Balle karaoké :** pendant la lecture, une balle animée rebondit sur chaque note au moment où elle est chantée, et la syllabe active et la note de la grille s’illuminent en temps réel.
- **Les paroles comme elles sont chantées :** Pendant la lecture **Avec la prise**, la bande montre chaque mot au moment où on l'entend dans la prise, et celui qui est chanté s'allume. La première fois, la prise est écoutée, comme pour **Caler sur la prise**. À l'arrêt, les paroles des notes reviennent.

#### Lecture et accompagnement harmonique {#playback-and-harmony-accompaniment}

Appuyez sur <kbd>Space</kbd> ou cliquez sur **▶ Lire** pour lancer la lecture depuis le curseur. La ligne de lecture balaie la grille et met à jour la mesure, le temps et le compteur de temps écoulé.

- **Clic audible (métronome) :** la lecture comprend par défaut un clic audible, avec un clic de woodblock accentué sur le premier temps de chaque mesure et des clics plus doux sur les autres temps. Appuyez sur <kbd>C</kbd> ou <kbd>M</kbd> (ou cliquez sur **Clic** dans la barre de transport) pour activer ou couper le métronome à tout moment.
- **Accompagnement harmonique :** la lecture synthétise de chaudes nappes d’accords polyphoniques directement à partir de la progression d’accords de la partition. Même quand les pistes vocale ou instrumentale se taisent, l’espace harmonique reste musical et chaleureux au lieu de tomber dans un silence mort. Appuyez sur <kbd>H</kbd> (ou cliquez sur **Accords** dans la barre de transport) pour activer ou couper l’accompagnement d’accords.
- **Avancer par mesures :** appuyez sur <kbd>Flèche gauche</kbd> et <kbd>Flèche droite</kbd> pour reculer et avancer mesure par mesure, ou sur <kbd>Home</kbd> pour revenir directement au début.
- **Lire avec :** le menu à côté de **Chords** lit de l’audio avec le piano roll à partir du curseur. **Avec la prise** lit la prise elle-même ; **Avec l’enregistrement** lit l’enregistrement dont une reprise ou un instrumental est tiré, en suivant ses propres temps pour qu’un tempo joué reste calé. Pratique pour une chanson que vous ne connaissez pas.
- **Séparer G/D :** À côté du menu **Lire avec**, active la stéréo séparée lors de la lecture **Avec la prise** ou **Avec l’enregistrement**. Les notes MIDI, le clic et les accords du piano roll passent sur le canal gauche et l’audio de la prise ou de l’enregistrement sur le canal droit, ce qui permet de vérifier facilement la synchronisation à l’oreille. Activé ou coupé en direct pendant la lecture.
- **Son du roll :** le menu du haut choisit l'instrument avec lequel joue le piano roll. La première fois, ses sons sont récupérés (moins de 10 Mo) et conservés.

#### Raccourcis clavier {#keyboard-shortcuts}

| Touche | Action |
|---|---|
| <kbd>Space</kbd> | Lecture / pause |
| <kbd>Flèche gauche</kbd> | Reculer d’une mesure |
| <kbd>Flèche droite</kbd> | Avancer d’une mesure |
| <kbd>Home</kbd> | Ramener la lecture au début (mesure 1) |
| <kbd>C</kbd> ou <kbd>M</kbd> | Activer / couper le clic audible (métronome) |
| <kbd>H</kbd> | Activer / couper l’accompagnement d’accords |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Supprimer la ou les notes sélectionnées |
| Clic droit | Supprimer la note sous le pointeur |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Monter ou descendre les notes sélectionnées d'un demi-ton |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Monter ou descendre les notes sélectionnées d'une octave |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Copier, couper ou coller les notes sélectionnées |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Répéter les notes sélectionnées juste après |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Annuler la dernière modification |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Rétablir |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Tout sélectionner dans le calque |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Tout sélectionner dans le calque à partir de la tête de lecture |
| <kbd>+</kbd> ou <kbd>=</kbd> | Agrandir l’échelle horizontale |
| <kbd>-</kbd> ou <kbd>_</kbd> | Réduire l’échelle horizontale |
| <kbd>0</kbd> | Défiler jusqu’aux notes (ajuster la vue) |
| <kbd>L</kbd> | Modifier les paroles de la note vocale sélectionnée |
| <kbd>Escape</kbd> | Effacer la sélection, ou fermer la fenêtre de partition |

### Harmonie {#harmony}

Livré à lui-même, YuE2 tend à écrire une boucle de quatre accords et à s’y tenir. Le curseur **Harmonie** l’éloigne
des accords qu’il vient d’utiliser, sans casser la structure de la chanson.

| Cran | Ce que vous obtenez |
|---|---|
| Familière | Les accords de YuE2. Souvent une seule boucle pour toute la chanson |
| Variée | Évite de répéter les mêmes accords. Reste dans la tonalité |
| Colorée | Couplet et refrain ont des progressions différentes, avec des accords plus riches. Une section ne peut pas commencer comme la précédente |
| Aventureuse | Garde l’harmonie en mouvement et emprunte des accords hors de la tonalité |
| Hors cadre | Audacieux, et va plus loin hors de la tonalité |

**Écrire un nouveau plan** utilise la position actuelle du curseur, vous pouvez donc retirer les mêmes paroles avec des
accords plus audacieux et comparer.

Cela a été mesuré, pas deviné — une seule série de paroles, deux styles, trois seeds chacun :

| | Familière | Variée | Colorée | Aventureuse | Hors cadre |
|---|---|---|---|---|---|
| Accords différents dans une chanson | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Mesures avec un accord hors tonalité | 0% | 0% | 0% | 13% | 24% |
| Motifs de quatre mesures non répétés | 29% | 38% | 50% | 63% | 64% |

Chaque plan, à chaque cran, a gardé ses sections et des accords valides. Demander une harmonie audacieuse dans le
texte du style à la place — « jazz harmony », « borrowed chords » — n’a eu aucun effet mesurable.

### Variété du plan {#plan-variety}

Dans *Avancé*, **Variété du plan** règle la liberté avec laquelle le planificateur écrit. Là où l’Harmonie agit sur les
accords, ceci agit sur tout : mélodie, structure et durée.

- **Calme :** le plus stable. Peu d’accords, et une mélodie qui reste près de son point de départ.
- **Normal :** la valeur par défaut.
- **Vif :** quelques accords et tournures de plus.
- **Audacieux :** une harmonie plus riche, environ trois fois le vocabulaire d’accords du mode normal, tandis que la mélodie reste
  reconnaissablement du même genre.
- **Excentrique :** agité. Les accords changent sans cesse, et la mélodie saute entre les registres d’une
  section à l’autre. Pour des chansons étranges et décalées.
- **Sauvage :** le plus agité de tous, et il peut changer de tonalité en cours de route.

### Une chanson sans partition {#a-song-with-no-score}

**Sans partition**, le troisième choix sous **Mode**, chante les paroles sans aucun plan : YuE2 écrit la mélodie et
les accords en chantant, comme le faisait le YuE d’origine, et la chanson est rendue aussitôt avec **Chanter sans partition**.
Elle sonne souvent très différemment d’une chanson planifiée.

Ce qui oriente un plan n’a ici rien sur quoi agir, donc **Harmonie**, **Variété du plan**, **Garder cet air** et **Suivre exactement cette structure**
sont grisés tant qu’il est choisi, et il n’y a pas de partition à lire ou à modifier. YuE2 décide
de la durée, jusqu’à la limite. Le verrouillage de tonalité et de tempo ne l’atteignent que comme mots dans le style. Chanter à nouveau,
Variations, Essayer encore et nouvelles paroles fonctionnent tous, chacun chanté à nouveau sans partition. **Écrire un nouveau plan** donne à la prise une
partition, et Mode revient à *complet*. C’est réservé aux chansons à partir d’un prompt : une reprise est la partition de son enregistrement, et un
instrumental en a besoin pour tenir sa voix à l’écart. Les deux moteurs savent le faire.

---

## Le rendu {#rendering}

### Interprétation {#interpretation}

La partition fixe les notes. L’**interprétation** règle la manière de les jouer.

| Interprétation | Ce que vous entendez |
|---|---|
| Standard | La lecture habituelle de YuE2 |
| Serrée | plus maîtrisé et poli |
| Lâche | plus brut et spontané |
| Posée | libre de répéter un motif et de rester dans un groove |
| Agitée | garde les parties en mouvement, évite de se répéter |
| Large | va chercher des sons moins évidents |

### Variations {#variations}

Le bouton étincelle d’une carte rend **la même partition et la même seed** dans les autres
interprétations. Comme seule l’interprétation change, ce que vous entendez de l’une à l’autre est
l’interprétation — pas un autre coup de dés. Chacune est une prise à part entière, intitulée
*Night drive · Loose* et gardée dans la prise d’où elle vient (voir **Des prises dans une prise**,
dans La bibliothèque). La fenêtre a sa propre limite de durée, qui part de celle de l’éditeur et ne s’applique
qu’à ces prises. Si la prise a des valeurs de l’étape musicale réglées dans Avancé → Échantillonnage, une case les garde sur chaque variation, par-dessus celles de chaque interprétation ; décochée, chacune s’entend avec sa seule interprétation.

### Essayer encore {#try-more}

Le bouton dé d’une carte rend **la même partition et les mêmes paroles en plusieurs nouvelles prises**, à
écouter ensemble. Variations ne change que l’interprétation et garde la seed ; ceci change le
tirage :

- **Nouvelles seeds :** une seed neuve pour chacune, tout le reste gardé.
- **Intensités du Planificateur :** pour une prise avec un LoRA de style qui a une moitié planificateur, la même seed à
  d’autres forces de Planificateur (la sienne est exclue). Le planificateur change l’interprétation elle-même, pas seulement
  la voix, il agit donc comme une autre seed.

Les nouvelles prises s’intitulent *Night drive · try 1* ou *Night drive · planner 0.60* et sont gardées dans
la prise d’où elles viennent, dont le panneau s’ouvre pour les montrer à mesure qu’elles se terminent. Pour les comparer
entre elles, appuyez sur **Tout sélectionner** pendant que le panneau est ouvert, puis sur **Comparer**. La fenêtre a sa
propre limite de durée, qui part de celle de la prise.

### La seed, et reproduire une prise {#seed-and-reproducing-a-take}

Chaque prise enregistre sa seed et chaque réglage qui l’a façonnée. La carte les nomme, cliquer sur une carte
les montre dans le panneau de prise, et l’ouvrir dans l’éditeur recharge le tout. **Encore** ouvre
l’éditeur avec exactement cela, seed comprise, pour reproduire une prise qui vous a plu, et ajuster un réglage à la fois une prise
qui vous a presque plu.

Dans les menus de l’éditeur, survoler une interprétation montre ce qu’elle fait.

Cochez **garder cette seed** pour garder la même seed d’un rendu à l’autre ; sinon chaque rendu en tire une
nouvelle. Une fois que vous l'avez cochée ou décochée, la case reste ainsi pour chaque prise que vous ouvrez ou commencez.

Un rendu utilise ce que montre l’éditeur : son style, le LoRA de style et ses forces, la limite de durée, le mode,
l’interprétation et la seed, même quand on refait le rendu de la partition d’une prise.

### Même mélodie, nouvelles paroles {#same-tune-new-words}

Le planificateur lit toutes les paroles avant d’écrire une note, donc la même seed ne donne le même plan que
pour les mêmes paroles. Changez une ligne et le plan suivant est un nouvel air : une autre mélodie, souvent une autre
tonalité et un autre tempo, et la voix change avec eux.

Pour garder un air qui vous plaît :

1. Ouvrez la prise et changez ses paroles. **Garder cet air** apparaît sous les paroles, coché, et le bouton principal devient **Chanter avec les nouvelles paroles**.
2. Changez d'abord tout ce que vous voulez d'autre : le style, le LoRA et ses intensités, la durée maximale, l'interprétation. Gardez la graine cochée pour garder la voix aussi proche que possible.
3. Appuyez sur **Chanter avec les nouvelles paroles**. La partition de la prise est chantée avec les nouvelles paroles, comme une nouvelle prise à côté de l'original, qui reste tel quel.

Décochez **Garder cet air** pour écrire plutôt un nouveau plan, et un nouvel air, pour les paroles.

Des paroles qui gardent le nombre de syllabes des anciennes lignes collent le mieux à la mélodie. Quand elles ne collent pas, **Garder cet air** se décoche avec une ligne qui dit pourquoi, et un nouveau plan est écrit pour les paroles. Recochez-la pour chanter l'air quand même. Les paroles ne collent pas quand il y a :

- **Plus de sections, ou bien plus de syllabes que l'air n'a de notes :** de longues lignes sur un air fait pour des courtes sortent répétées ou coupées.
- **Bien moins de syllabes :** de courtes lignes sur un air fait pour des longues laissent des notes en trop, que la voix comble avec ses propres mots.

### Harmonie vocale {#vocal-harmony}

YuE2 chante une seule ligne. **Harmonie vocale**, sur la page Partition de l’éditeur d’une chanson ou d’une reprise
terminée, ajoute des voix d’harmonie aux sections choisies, chantées par la voix même de la prise :

1. Choisissez des voix pour une section : **Tierce au-dessus**, **Tierce en dessous**, **Sixte en dessous**,
   **Quinte au-dessus**, **Octave en dessous** ou **Doublage** (la même ligne chantée une seconde fois, comme une voix doublée : la voix principale elle-même, un peu en retard, flottant en temps et en hauteur comme une copie sur bande, pour qu’on l’entende comme une seconde voix au lieu de se fondre dans la voix principale). Jusqu’à trois
   par section (ou autant que le permet **Voix d'harmonie par section** dans les Réglages, d'une à six) ; une tierce au-dessus et une sixte en dessous sur les refrains, c’est un bon début.
2. Chaque voix choisie a un **Niveau** par rapport à la voix principale et un **Panoramique**, sa place de gauche à
   droite. Ils valent dans chaque section où la voix chante ; un double-clic remet un curseur à sa place. Relâchez-en
   un pendant une écoute et elle continue avec le nouveau mixage.
3. **Voix principale**, au-dessus des voix, est la voix même de la prise dans la nouvelle prise. Son **Niveau** la
   baisse (jusqu’à −6 dB) ou la monte (jusqu’à +3 dB), ses harmonies avec elle, pour une prise dont la voix est trop en
   avant ; son **Panoramique** l’écarte du centre.
4. Une section avec **Doublage** a un **Écart** : la distance entre la voix principale et le doublage à cet endroit.
   À 0 %, le doublage est avec la voix principale ; en montant, la voix principale part à gauche et le doublage à
   droite, jusqu’à tout à gauche et tout à droite à 100 %, comme sur bien des disques des années soixante. Ils
   s’écartent depuis l’endroit où le **Panoramique** de la voix principale la place ; le doublage n’a donc pas de
   Panoramique à lui.
5. Sur une prise avec son audio, **Écouter** joue une section avec son harmonie telle que la nouvelle prise l’aura
   (la première fois attend que la voix soit séparée), ou sans harmonie quand aucune voix n’est choisie afin de comparer
   avec l’original (activer ou désactiver des voix pendant l’écoute bascule en direct au même endroit). **Créer une prise
   avec les nouvelles harmonies** crée la nouvelle prise, une prise à part entière dans le même espace, et celle-ci reste
   telle quelle. **Rendre cette partition**, **Chanter avec les nouvelles paroles** et **Écrire un nouveau plan**
   reportent aussi les harmonies de section choisies sur la nouvelle prise (les choix mot par mot sont réinitialisés
   pour le nouveau placement ; utilisez **Tout retirer** pour les désactiver). Comme avec **Rendre cette partition**,
   l’éditeur se ferme et la nouvelle prise est choisie dans la bibliothèque pendant qu’elle se fait ; modifiez-la pour
   changer à nouveau ses harmonies. Une section avec une harmonie est marquée ; son **Vider** lui retire l’harmonie, et
   **Tout retirer** la retire de toutes les sections.

**Choisir les mots.** Sur une prise qui a son audio, une voix peut ne chanter que certains mots d’une section :

1. Appuyez sur le bouton **Paroles** d’une section (soit avant de choisir des voix, pour présélectionner les mots que
   chanteront les harmonies appliquées, soit après avoir choisi des voix pour ajuster chacune séparément). La première
   fois, la prise est écoutée (après la séparation de sa voix) pour trouver où chaque mot est chanté, et l’encadré
   l’indique pendant l’attente.
2. Les paroles de la section s'affichent dans leurs lignes, avec une rangée pour chacune de ses voix, de la couleur de
   cette voix. Un mot allumé est un mot que la voix chante.
3. Appuyez sur un mot pour l'activer ou le désactiver pour cette voix, ou faites glisser le long d'une rangée pour
   faire de même avec chaque mot survolé. **Tous** et **Aucun** règlent toute la rangée.
4. **Écouter** joue la section avec les mots choisis, et **Créer une prise avec les nouvelles harmonies** crée la prise
   avec eux.

Tant que vous ne changez pas une rangée, sa voix chante toute la section, et une rangée sans mot allumé laisse la voix
muette à cet endroit. Une voix peut ainsi porter tout un refrain pendant qu'une autre n'entre qu'en fin de ligne. Les
mots suivent le chant plutôt que la partition, et sont toujours écrits comme dans vos paroles ; si vous changez les
paroles, ils sont de nouveau associés. Une section où rien n'est chanté affiche *Rien n'est chanté ici* à la place des
voix, et une section sans paroles n'a pas de bouton **Paroles**.

**Une prise encore à rendre** reçoit son harmonie à son rendu, dans la même prise : une nouvelle chanson ou reprise,
ou une prise dont le plan est écrit. Choisissez les voix avant d'appuyer sur le bouton principal. Avec une partition
dans l'éditeur (celle d'une reprise, ou un plan écrit), vous choisissez par section de la partition ; avec un plan
encore à écrire, par section des paroles, d'après leurs titres ([verse], [chorus], etc.), et une harmonie
sur *Chorus 2* va sur le deuxième refrain que le plan écrit. Si le plan n'a pas cette section, ou si l'harmonie n'a pas pu être
ajoutée, la carte de la prise le dit. Sans partition, l'harmonie est sur toute la chanson.

**Notes écrites dans le piano roll.** Une section dont la [piste Harmony](#the-piano-roll) a des notes affiche *Notes écrites dans le piano roll* au lieu des voix : les notes écrites y sont chantées à leur place, au niveau et au panoramique de **Notes écrites**. Sur une prise avec son audio, écrivez-les dans le piano roll, écoutez une section avec **Audition**, et **Créer une prise avec les nouvelles harmonies** crée la nouvelle prise, qui les garde dans sa partition ; si la partition a aussi d’autres modifications, elles sont chantées une fois celle-ci rendue. Une prise encore à rendre les chante au rendu, sans voix à choisir.

**Qui la chante.** Sur une prise chantée par une voix enregistrée, cocher **Chanter l'harmonie avec la voix propre de
YuE2** fait chanter l'harmonie par YuE2, à partir de son rendu d'avant la voix enregistrée, pour un autre chanteur
derrière la voix principale. Il n'y a rien d'autre à choisir sur la voix de l'harmonie : elle découle de sa hauteur.

L’harmonie part de la voix de la prise : sur une prise chantée par une voix enregistrée, le chant de cette voix, tel
qu’il est dans le mixage ; sur toute autre, la voix séparée de la chanson. Une copie est réaccordée note par note sur
l’harmonie, avec les intervalles dans la tonalité de la chanson. Seules les phrases chantées des sections choisies
reçoivent une harmonie, un peu décalée de la voix principale pour sonner comme un second chanteur à la même voix. Une
harmonie suit le rythme et les paroles de la voix principale : elle ne peut pas chanter une autre ligne. Sur une prise
terminée bien avant la fin de sa partition, les dernières sections peuvent être décalées par rapport à l’audio. Une
prise avec harmonie s’ouvre avec les choix qui l’ont faite, et une autre harmonie faite à partir d’elle repart de la
prise sans harmonie. Là où la ligne chantée ne peut pas être suivie (une partie à plusieurs voix, ou une prise
rugueuse), l’harmonie est omise plutôt que réaccordée sur une fausse note, et la carte de la prise dit où. Avec une
voix enregistrée, une harmonie n’est jamais plus propre que le chant de cette voix : une voix entraînée sur des
enregistrements clairs donne une harmonie propre, et toute rugosité passe dans l’harmonie, où un niveau plus bas en
cache l’essentiel.

**Stems d’harmonie.** Sur une prise avec une harmonie faite ici, la fenêtre **Extraire les stems** propose
**harmonies**, cochée : chaque voix d’harmonie devient un stem à part (*harmony-third-above* et ainsi de suite, et
*harmony-lane-1* pour une ligne de la piste Harmony), de toute la durée de la chanson et silencieux là où elle ne
chante pas, avec son niveau et son panoramique, à sec : sans réverbération, pour vos propres effets. Le stem de voix
est alors la voix principale seule, séparée de la prise avant son harmonie, si bien que les stems réunis forment la
prise, prêts pour un DAW : dans le zip et dans le téléchargement pour DAW.

### Finition de production {#production-polish}

**Finition de production** applique le LoRA de décodeur Realaudio de Mothersuperior. YuE2 tel quel sonne souvent étouffé
dans les médiums ; ceci sépare plus nettement instruments et voix. Activé par défaut.

### Durée {#length}

La limite de durée est un plafond ferme, pas une cible. YuE2 décide quand une chanson se termine, et finit généralement
d’elle-même ; la limite arrête celle qui ne s’arrête pas. Elle part de 360 secondes, ou de ce qu’indique **Durée maximale d'une nouvelle prise**
dans les Paramètres. Puis elle fait de la place à la musique, pour qu’une chanson longue ne soit pas coupée :

- Pour une **chanson ou un instrumental à partir d’un prompt**, la limite est relevée quand son plan est écrit, si le plan
  est plus long : à la durée du plan avec une dizaine de secondes de marge. Elle n’est jamais abaissée.
- Avec un **enregistrement** choisi, pour une reprise ou un instrumental, la limite suit la partition de l’enregistrement,
  arrondie de la même façon.
- Une **partition que vous écrivez, collez ou modifiez vous-même** est mesurée de la même façon au rendu, et la limite monte pour la contenir.

Une durée maximale que vous tapez vous-même reste telle que vous l'avez réglée, et la page Partition signale alors quand un plan est plus long.

Quand une chanson ne finit pas comme elle devrait :

- **Un plan bien plus long que sa durée maximale** (plus d'un tiers au-dessus, et plus de huit minutes) n'est pas pris pour une chanson et est réécrit.
- **Un rendu qui continue au-delà de sa partition** jusqu'à la durée maximale est fondu sur ses dernières secondes plutôt que coupé, et sa carte dit qu'il est allé jusqu'au maximum.
- **Un rendu qui s'arrête avant le début de la dernière section de sa partition** (plus rare encore) est rendu une fois de plus avec une nouvelle graine avant d'être déclaré fini. Si celui-là s'arrête court aussi, la carte dit qu'il s'est arrêté avant la dernière section : appuyez de nouveau sur **Rendu** pour un autre essai.

---

## Reprendre un enregistrement {#covering-a-recording}

1. Déposez un fichier audio, jusqu’à 2 Go. Il est stocké une fois et haché, si bien que le même fichier n’est jamais
   gardé deux fois. Un fichier vidéo (MP4, MOV, MKV, WebM et autres) fonctionne aussi : seul son son est gardé, en FLAC.
2. Appuyez sur **Transcrire**. SheetSage2 écrit la mélodie et les accords dans la zone de partition. C’est
   mis en cache par enregistrement, donc reprendre à nouveau la même chanson saute cette étape.
3. Corrigez ce qu’il a mal entendu.
4. Ajoutez des paroles, choisissez un style, appuyez sur **Créer la reprise**.

Pour reprendre un enregistrement que vous avez déjà, ouvrez la liste des enregistrements et tapez une partie de son nom : la recherche trouve aussi bien les enregistrements que les chansons des corpus, et Entrée choisit le premier.

**Tempo**, sous l’enregistrement, règle la vitesse de la reprise. Il part du tempo de l’enregistrement, et celui que vous tapez
ne vaut que pour la prochaine reprise : **Revenir à … BPM** rétablit celui de l’enregistrement. Quand la partition dure bien plus ou bien
moins longtemps que l’enregistrement, le tempo a sans doute été mal lu, et **Utiliser … BPM** le corrige pour de bon.

Une reprise suit la mélodie et les accords de l’original tandis que le style décide de tout le reste, et c’est
ce qui en fait une reprise plutôt qu’une copie.

### Enregistrer votre propre air {#recording-a-tune-of-your-own}

> [!NOTE]
> La qualité de la détection d’un air dépend de l’enregistrement, et un plan construit autour peut tout de même échouer ou
> divaguer : écrivez un nouveau plan, ou réenregistrez l’air.

En mode **Reprise**, **Enregistrer une mélodie** ouvre l’enregistreur. Choisissez ce que vous enregistrez sous **Entrée** :

- **Voix :** chantez ou fredonnez dans un micro. **Autotune** peut caler la prise sur une tonalité et une gamme ; le
  bouton d’une prise bascule entre la version accordée et la version brute pour que vous entendiez ce qu’il a fait.
- **Instrument :** jouez l’air sur un instrument, par exemple une guitare branchée sur une interface audio.
  Jouez-le **une note à la fois** : la ligne que vous jouez devient l’air chanté, et des accords
  grattés ne donnent pas d’air à chanter. Choisissez l’interface sous **Appareil**, et sous **Canal** le côté
  où est branché votre instrument (l’entrée 1 d’une interface est en général **Gauche**). Montez **Gain d'entrée**
  pour un instrument faible, en gardant le vumètre hors du CLIP. L’autotune n’est pas proposé : un instrument est
  déjà accordé. Yeufonic retient ces choix dans ce navigateur.

Le métronome, le décompte et le retour casque fonctionnent de la même façon pour les deux. **Utiliser pour la reprise** garde la
prise comme enregistrement, marqué **MIC** ou **INST** dans la liste. Transcrivez-le comme n’importe quel enregistrement ; un
air enregistré est transcrit en mélodie seule, car des accords devinés à partir d’un air isolé seraient tenus dans
chaque refrain d’une chanson faite à partir de lui (un enregistrement transcrit avant ceci garde ses accords jusqu’à ce qu’il soit
transcrit à nouveau). Dix à trente secondes d’air suffisent largement.
**Extraire les paroles** n’est pas proposé pour une prise d’instrument, puisqu’elle n’a pas de paroles à entendre : utilisez
**Écrire les paroles**.

**Vous vous entendez en retard ?** Le navigateur ajoute un court délai entre ce que vous chantez ou jouez et ce que
vous entendez au casque. Si votre interface audio a un retour direct (sans latence), utilisez-le
et coupez le **Retour** de l’enregistreur, pour vous entendre directement depuis l’interface, et une seule
fois. Utilisez un casque filaire : le Bluetooth ajoute son propre délai.

#### Développer en chanson complète {#expand-to-full-song}

Un air enregistré ne fait souvent que quelques mesures. **Développer en chanson complète** fait planifier par YuE2 une chanson entière
qui contient votre air : le plan est dans la tonalité, la mesure et le tempo de votre air, chaque refrain (ou chaque couplet,
si vous le choisissez) contient votre air, et le reste de la chanson est écrit autour. Puis elle est rendue
comme une reprise de votre enregistrement.

- **Prendre l’air dans :** un enregistrement court est utilisé en entier. Dans un plus long, l’air est son propre refrain (ou
  couplet), si la partition marque ses sections. Vous pouvez choisir une autre section, ou tout l’enregistrement.
- **Chanté par :** un homme ou une femme. Votre air est déplacé par octaves entières là où chante cette voix,
  puisque l’octave dans laquelle la mélodie est écrite décide de qui la chante. Si le style ne nomme aucun chanteur,
  la voix y est ajoutée.
- **Accords :** un air seul revient souvent du transcripteur sans accords. Yeufonic lui donne alors
  des accords tirés de ses propres notes, pour que le planificateur ait une harmonie à suivre. Les accords que vous écrivez dans
  la partition de l’enregistrement sont conservés.
- **Votre air** est toujours la partition de l’enregistrement, même quand l’éditeur montre une prise faite à partir
  de lui.
- **Structure de la chanson :** utilisée quand la zone des paroles est vide. S’il y a des mots dans la zone, leurs sections sont
  la structure, et il leur faut un **[Chorus]** (ou un **[Verse]**) pour accueillir votre air.
  La fenêtre indique à peu près combien de temps durerait la chanson.
- **Paroles :** un fredonnement peut être planifié sans paroles. Un air joué sur un instrument a besoin de paroles pour être
  chanté, alors écrivez-les d’abord : **Écrire les paroles** les rédige pour vous.
  Si la zone des paroles n’a que celles de votre air, vous choisissez quand même la structure, et **Écrire le reste** rédige une ébauche
  pour les autres sections, à lire et à modifier.
- **Style et réglages :** le style est au départ celui de l’éditeur, et celui que vous choisissez ici ne vaut que pour cette
  chanson. Tout le reste suit les réglages de la page Reprise, comme un LoRA de style, une voix enregistrée ou Avancé+.

### Fichiers MIDI et reprises {#midi-files-and-covers}

> [!NOTE]
> L’utilisation de fichiers MIDI est conçue pour générer des prises différentes, souvent décalées, d’airs originaux.

En plus des fichiers audio enregistrés, vous pouvez déposer ou téléverser des fichiers MIDI standard (`.mid`, `.midi`) directement en mode **Reprise**.

Quand un fichier MIDI est téléversé :
- **Transcription automatique de la partition :** Yeufonic analyse les pistes et les canaux pour identifier la mélodie vocale principale, l’accompagnement et la progression d’accords, les transcrit en notation ABC et les charge directement dans le piano roll. Les leads de synthé ou les mélodies vocales programmées dans des registres plus graves sont automatiquement transposés vers une octave naturelle de chant.
- **Paroles intégrées :** les événements de paroles ou de texte présents dans la séquence MIDI sont extraits et alignés sur les syllabes de la mélodie.
- **Où tombent les mesures :** un fichier MIDI n’a pas de barres de mesure propres, et certains commencent avec le premier mot sur le temps *avant* le premier temps fort. Yeufonic lit la batterie et la basse pour trouver la vraie barre de mesure et, quand le fichier commence par une telle levée, place les premiers mots dans une courte mesure à part pour que les accords et les repères de mesure tombent là où sont ceux de la chanson. Un fichier sans motif clair de batterie et de basse est laissé tel quel.
- **Paroles collées :** les mots que vous collez sont ajustés à toute la mélodie d’un coup, une syllabe par note, les notes restantes étant tenues sur la syllabe précédente. Les lignes se terminent là où la mélodie fait silence et commencent là où commence une phrase, si bien qu’une section plus longue ou plus courte que les titres des paroles ne décale plus le reste. Si les mots sont plus longs que ce que la mélodie peut porter, les dernières lignes sont laissées de côté.
- **Écoute audio complète avec SoundFonts :** le lecteur synthétise l’arrangement MIDI en audio haute fidélité avec **FluidSynth** et des SoundFonts General MIDI (`.sf2`). La sortie est normalisée en crête pour que des enregistrements MIDI multipistes discrets s’écoutent avec présence et clarté, sans distorsion.
- **Choisir les SoundFonts :** dans les **Paramètres**, vous pouvez choisir votre banque SoundFont `.sf2` active préférée (comme *Arachno SoundFont 1.0* ou *JNS-GM 2.0*). Les fichiers `.sf2` supplémentaires placés dans `data/models/soundfonts/sf2/` sont détectés automatiquement.
- **Retouches dans le piano roll :** ouvrez le **Piano roll** pour inspecter ou modifier les notes, choisir quelle piste sert de mélodie vocale principale, harmoniser les trous de l’accompagnement avec **Combler les vides**, ou aligner des paroles fraîchement collées avec **Associer les paroles**.

### Reprendre une chanson d’un corpus {#covering-a-song-from-a-corpus}

L’analyse d’un corpus a déjà fait ce dont une reprise a besoin : la partition, les paroles entendues dans la chanson, et
sa voix séparée. Sous vos enregistrements, la liste propose donc **De vos corpus**, repliée par
corpus, avec la tonalité et le tempo de chaque chanson, et un filtre pour un grand corpus. Choisissez une chanson et elle devient aussitôt l’un
de vos enregistrements, avec sa partition et ses paroles, et rien n’est relancé. Les paroles sont placées
sous les sections de la partition, comme les place **Extraire les paroles**, sauf si vous les avez vérifiées dans le corpus,
auquel cas elles arrivent telles que vous les avez laissées. Elles vont dans la zone des paroles, en remplaçant des mots venus
d’un autre enregistrement ; des mots que vous y avez saisis ou modifiés ne sont remplacés que si vous le dites. La zone Style prend le
style avec lequel la chanson a été apprise dans le corpus, le même que sa puce sous un LoRA entraîné à partir de lui.

Le fichier est lié plutôt que copié quand le disque le permet, il ne prend donc pas plus de place, et il reste
si le corpus est supprimé. Quelques chansons sont marquées *score: melody only* ou *score: first 4 min* : leur
transcription complète a échoué pendant l’analyse, ce qui suffit pour l’entraînement. Appuyez sur **Transcrire** pour la
partition complète avec ses accords.

**Avec un LoRA.** C’est là que les chansons de corpus sont le plus utiles : une chanson et un LoRA tirés de la même
œuvre, ou d’œuvres différentes.
1. En mode **Reprise**, ouvrez la liste des enregistrements et choisissez la chanson sous **De vos corpus**. Sa
   partition fixe la mélodie et les accords, et ses paroles sont dans la zone.
2. Choisissez un **LoRA de style**. Le LoRA du corpus lui-même fait reprendre au chanteur sa propre chanson, au plus près de
   l’original. Le LoRA d’un autre corpus la reprend dans cet autre style et cette autre voix.
3. Réglez les forces comme pour toute reprise : l’enregistrement fixe déjà la mélodie, gardez donc **Son**
   vers **0.50**, et montez-le pour plus de la voix et du son du LoRA.
4. La zone Style contient déjà le style propre de la chanson, et choisir un LoRA met son mot déclencheur
   devant. Cela garde le genre et l’ambiance de la chanson ; une autre puce, ou les tags du filtre, l’emmènent
   ailleurs. Le tempo et la tonalité viennent de la partition, quoi que dise le style.
5. Appuyez sur **Créer la reprise**. **Variations** en fait ensuite le rendu dans les autres interprétations, et
   **Rechanter** donne une autre voix sur la même partition, comme pour toute prise.

### Reprendre une de vos prises {#covering-one-of-your-own-takes}

Une prise peut aussi être reprise : dans sa fenêtre **Enregistrer**, **Utiliser comme enregistrement** en fait un enregistrement, tel qu’il s’écoute, avec sa partition et ses paroles, sans rien relancer. Il apparaît sous **Depuis les prises** dans le choix d’enregistrement, pour une reprise ou un instrumental, prêt tout de suite. Chantez-la dans un autre style, avec un LoRA, une voix enregistrée ou de nouvelles paroles sur le même air. La prise et l’enregistrement partagent un fichier, donc sans place en plus, et supprimer l’un laisse l’autre. Une prise chantée sans partition n’en a pas à apporter : appuyez d’abord sur **Transcrire**.

L’inverse fonctionne aussi : cliquez sur **Ajouter à la bibliothèque** dans la barre Enregistrement source pour ajouter n’importe quel enregistrement importé à la bibliothèque en tant que prise **Original** (filtrable avec la pastille de type **Original**), ou cliquez sur **Masteriser l'original** dans le panneau de la prise d’une prise Reprise ou dans l’en-tête du Rack de mastering pour ouvrir directement l’enregistrement original de cette reprise dans le Rack de mastering. Les enregistrements FLAC sont liés par lien matériel sans espace disque supplémentaire (les autres formats sont convertis sans perte en FLAC), la suppression de la prise Original laisse l’enregistrement source intact, et le bus **Chant** du Rack de mastering réutilise automatiquement tous les stems déjà séparés sur l’enregistrement source. Les prises Original conservent leurs partitions transcrites et leurs paroles afin de fonctionner dans le Rack de mastering, Affiner, Stems, Jam, Playlists, le Studio artwork et les exports Enregistrer.

### Pistes karaoké (expérimental) {#karaoke-backing-tracks-experimental}

Vous pouvez créer une piste karaoké de deux façons :

- **En mode Reprise :** activez le bouton **Piste karaoké** pour générer un accompagnement sans voix principale avec l’adaptateur instrumental, tout en conservant les paroles et les notes vocales intactes dans le piano roll et le visualiseur. Choisissez l’influence de la ligne vocale d’origine sur l’accompagnement avec **Guide mélodique karaoké** :
  - **Soutien basse & refrain :** accompagnement ancré sur la basse avec un regain d’énergie dans le refrain et sans frappes répétitives de la mélodie principale.
  - **Basse régulière :** accompagnement de basse régulier sans frappes de la mélodie principale.
  - **Accords uniquement :** accompagnement porté par les accords sans guide de mélodie vocale.
  - **Régulier :** accompagnement uniforme et posé tout au long du morceau.
  - **Naturel (mélodie) :** transfère toute la mélodie vocale sur un instrument (les riffs instrumentaux existants restent intacts).
- **À partir de stems extraits :** séparez n’importe quelle chanson ou reprise terminée (voir [Stems](#stems)), puis cliquez sur **Créer prise karaoké** sur sa ligne de stems terminée. Cela promeut le stem `instruments` en prise karaoké autonome tout en reprenant les paroles, la partition ABC, la pochette, la normalisation de sonie, la carte des temps, la synchronisation des paroles en cache et la voix guide alignée à l’échantillon près de la prise d’origine.
- **Filtrage :** les prises karaoké apparaissent sous le filtre **Karaoké** dans la bibliothèque (séparées des prises classiques **Chanson** et **Reprise**), dans l’espace courant et dans tous les espaces.
- **Synchronisation des paroles sur la forme d’onde (`Sync to audio`) :** cliquez sur **Synchroniser avec l’audio** dans la barre d’outils du visualiseur Karaoké, dans la barre **Paroles** de la page **Modifier** ou depuis la boîte de dialogue **Enregistrer en Vidéo karaoké** pour aligner de force vos paroles directement sur la forme d’onde vocale (à l’aide du modèle multilingue **MMS-FA** de Meta et d’**uroman**, prenant en charge plus de 1 130 langues sur GPU ou CPU). Pour les reprises karaoké génératives dont l’intro ou le pont diffère en longueur de l’enregistrement source, un alignement chromatique harmonique à la mesure maintient les paroles synchronisées et la **Voix guide** parfaitement calées sur la musique. Pendant la synchronisation, la pastille de progression de l’en-tête affiche **Synchronisation des paroles** avec la progression en direct et un bouton **Arrêter** ; si le modèle de 1,2 Go a été ignoré lors de l’installation, Yeufonic demande confirmation avant de le télécharger.
- **Affichage synchronisé et voix guide :** ouvrez le visualiseur plein écran (`V`) et choisissez la scène **Karaoké** pour suivre les paroles sur l’accompagnement. Lorsqu’une voix d’origine existe (issue d’un jeu de stems promu ou de l’enregistrement source d’une reprise, y compris les reprises créées via **Utiliser comme enregistrement**), un bouton **Voix guide** apparaît dans la barre en haut à droite pour la diffuser doucement comme repère ; survolez le bouton pour ouvrir un fader vertical façon console de mixage (33 % par défaut, double-clic pour réinitialiser).
- **Enregistrer en Vidéo karaoké (MP4) :** sur n’importe quelle prise karaoké, ouvrez **Enregistrer** et choisissez **Vidéo karaoké** pour exporter un MP4 avec paroles synchronisées incrustées (en utilisant les repères alignés sur la forme d’onde une fois synchronisés, avec un accès en un clic à **Synchroniser avec l’audio** sinon), titre de la chanson et compte à rebours de fin en option, définition 1080p ou 720p, et l’arrière-plan de votre choix (**Animation de fond**, **Pochette de la prise**, n’importe quelle scène du **Visualiseur** ou **Aucun** pour un fond noir pur). Lorsque le Rack de mastering de la prise est actif, la vidéo exportée utilise l’audio masterisé.

### Extraire les paroles {#extracting-the-lyrics}

**Extraire les paroles**, à côté de *Transcrire*, écrit ce que chante l'enregistrement : il sépare le chant, l'écoute et place les lignes sous les sections de la partition. Cela se fait sur demande plutôt qu'à chaque transcription, parce que cela prend quelques minutes là où transcrire une partition prend quelques secondes.

- **Où cela tourne.** Le chant est séparé, et ses mots entendus, sur le GPU quand le moteur a Demucs et Whisper, et sur le CPU sinon (Paramètres, **Utiliser le GPU pour les stems et les paroles**). La barre dit à laquelle des deux étapes on en est. Whisper sur le GPU et sur le CPU n'écrit pas toujours les mêmes mots pour le même chant, aucun n'étant exact : un chant difficile, comme des chœurs sur une voix principale, peut différer d'un cinquième de ses mots.
- **Recommencer.** Le chant séparé est gardé, donc extraire de nouveau le même enregistrement passe directement à l'écoute, ce qui épargne l'essentiel de l'attente.
- **Les paroles sont gardées avec l'enregistrement.** Appuyez de nouveau sur **Extraire les paroles** et elles reviennent directement dans la zone, et on vous demande s'il faut les extraire à nouveau, ce qui vaut la peine après avoir changé la méthode dans les Paramètres. Choisir un autre enregistrement reprend ses paroles de la même façon, et un enregistrement sans paroles efface celles du précédent. Les mots que vous avez tapés ou modifiés restent, sauf si vous acceptez de les remplacer.
- **Un enregistrement fait à partir d’une prise** a déjà ses paroles exactes : **Extraire les paroles** les met dans la zone. On vous
  demande ensuite s’il faut plutôt écouter l’enregistrement, ce qui peut donner des erreurs : appuyez sur **Garder les paroles exactes** pour vous en
  tenir à elles.
- **Paroles studio en ligne (LRCLIB) et proposition d’écriture du style.** Quand **Recherche de paroles studio (LRCLIB)** est activée dans les Paramètres, Yeufonic interroge la base en ligne LRCLIB par artiste, titre et durée, vérifie les mots avec Whisper et réinsère tout refrain chanté omis par LRCLIB lorsque Whisper et la partition vocale le confirment. Pour de meilleurs résultats de recherche, nommez le fichier d’enregistrement `Artiste - Titre de la chanson` (par exemple `The Harbour Band - Glass Orchard.flac`) ou renseignez ses balises d’artiste et de titre. Si la chanson est trouvée sur LRCLIB et qu’un rédacteur de style est disponible (Gemma local ou LLM externe), Yeufonic propose de lancer **Écrire le style** automatiquement avec l’artiste et le titre trouvés pour remplir le champ Style.

Attendez-vous à un bon brouillon plutôt qu'à une transcription. Comparé aux vraies paroles de deux chansons, Whisper s'est trompé sur **1,5 % des mots** pour l'une et **25 %** pour l'autre, où voix principale et chœurs se chevauchent dans le dernier refrain. Il écoute tout le chant : il sautait autrefois ce que son détecteur de voix prenait pour du silence, ce qui, sur du chant, était l'essentiel de la chanson. Relisez le brouillon et corrigez ce qu'il a mal entendu, surtout là où les voix se chevauchent.

**Laisser écouter un LLM externe.** Si un [LLM externe](#external-llm) est votre fournisseur, les Paramètres ont un choix sous *Paroles d'un enregistrement*. Réglez-le sur **LLM externe** et le chant séparé est envoyé au modèle pour en entendre les mots, tandis que Whisper détermine toujours quand chaque ligne est chantée.

- Il faut un modèle qui accepte l'audio, comme Gemini. Sur les deux mêmes chansons, Gemini a obtenu **1,5 % et 23 %**, les deux sont donc proches ; essayez les deux sur une chanson qui résiste à Whisper.
- Quand la réponse du modèle ressemble à des paroles, ses mots sont utilisés, même là où ils diffèrent beaucoup de ceux de Whisper : un chant enfoui dans un mix est là où Whisper peine le plus, et pas le modèle.
- Si le modèle refuse l'audio, se retient (en coupant des lignes, ou en vous renvoyant vers un site de paroles, comme un modèle peut le faire pour une chanson qu'il reconnaît) ou ne renvoie presque rien, vous obtenez la version de Whisper.
- Le message de fin dit qui a entendu les mots.
- Le chant quitte votre machine pour cela ; Whisper le garde ici.

**Pour une chanson de corpus, les deux versions sont gardées.** Quand les deux existent, le panneau de relecture de la chanson montre **Paroles de** avec chaque version et son nombre de mots, celle du modèle externe utilisée par défaut. Choisissez l'autre et ses mots vont dans la zone. La première fois qu'une version est choisie, ses paroles sont rédigées, ce qui marque leurs sections avec le modèle externe ; ensuite chaque version garde ses propres mots, modifications et case **vérifiées**, donc passer de l'une à l'autre est immédiat et n'appelle pas le modèle. Dans les lignes de Whisper, tout mot répété plus de huit fois de suite, comme un « la » tenu qu'il a écrit des centaines de fois, est ramené à huit.

**Les lignes parlées sont entre parenthèses.** Whisper note la parole aussi volontiers que le chant : une introduction parlée ou des dialogues de clip peuvent donc se retrouver dans les paroles d’une reprise. Une ligne entendue sans aucune note chantée à proximité dans la partition transcrite est mise entre parenthèses, et les mots entre parenthèses ne sont pas placés sur des notes. Vérifiez-les : supprimez une ligne parlée, ou retirez les parenthèses d’une ligne chantée.

### Extraire le style {#extracting-the-style}

**Extraire le style**, à côté de **Extraire les paroles**, écoute l'enregistrement et écrit son style dans la case Style : le genre de musique, qui chante, les instruments, l'ambiance et le tempo. Cela marche pour une reprise et pour un instrumental tiré d'un enregistrement.

- L'écoute se fait sur votre PC. La première fois, un petit modèle est récupéré (25 Mo).
- Ce dont il n'est pas sûr est laissé de côté, et il peut se tromper : relisez et changez ce que vous voulez. **Écrire le style** peut en faire une description plus complète.
- Il demande avant de remplacer un style que vous avez tapé.
- Pour utiliser le style dans une nouvelle chanson, appuyez sur **Chanson** en haut de l'éditeur : il reste dans la case.

---

## Instrumentaux {#instrumentals}

Le troisième mode écrit un morceau sans voix. Au lieu de paroles, il prend une **structure** :

| Structure | Ce que reçoit YuE2 | Qui décide |
|---|---|---|
| Laisser YuE2 décider | `[instrumental]` | YuE2 choisit les sections et leurs durées |
| Sections | `[intro] [verse] [chorus] …` | vous choisissez les sections, YuE2 leur durée |
| Sections minutées | `[intro 0:00-0:15] …` | vous choisissez les deux |

Ajoutez des sections avec les puces **+**, réordonnez-les avec les flèches, et donnez une durée à chacune en mode minuté.
**Envoyé à YuE2 :** montre exactement ce que reçoit le modèle. Le plan écrit les sections que vous indiquez, dans cet ordre et aucune autre ; YuE2 décide de la durée de chacune, donc les temps sont un guide, et une structure très longue peut s’arrêter plus tôt, là où le planificateur atteint le maximum qu’il peut écrire en un plan. La limite de durée est la limite ferme.

Une fois qu’un instrumental a un plan, la structure liste les sections de sa partition, à déplacer, copier ou retirer. **Écrire une nouvelle structure**, sous la liste, vous rend la structure modifiable, à partir des sections de la prise : changez-la, et **Écrire le plan de partition** écrit un nouveau plan dans une nouvelle prise ; celle qui était ouverte reste telle quelle.

### Un instrumental à partir d’un enregistrement {#an-instrumental-from-a-recording}

**À partir d'un enregistrement (facultatif)** en haut de l’éditeur prend l’un de vos enregistrements, comme une reprise. Sa
transcription est la partition, il n’y a donc pas de plan à écrire, et le rendu joue sa mélodie et ses
accords avec le LoRA instrumental.

Les sections viennent aussi de la partition : une par section de la partition, avec les noms que connaît le LoRA (un *interlude* devient un pont). Un rendu associe chaque section de la structure à une de la partition, c'est pourquoi le constructeur s'efface devant elles.

**Réarranger la chanson.** Chaque changement réécrit la partition (la fenêtre Partition le montre) :

- Faites glisser une section à un autre endroit, ou déplacez-la avec les flèches.
- Ajoutez une **copie** d'une section juste après elle.
- Retirez une section avec le **✕**.
- **Réinitialiser**, à côté du titre Structure, annule le réarrangement : il apparaît dès qu’une section a été déplacée, copiée ou retirée, et remet les sections comme l’éditeur les a ouvertes. Un réarrangement n’est pas enregistré sur l’enregistrement ; il va dans la reprise ou l’instrumental qui en est fait.
- Dans une reprise, les paroles d’une section la suivent quand elle est déplacée, copiée ou retirée. Une section sans notes chantées, comme une intro, n’en a pas.

**Suivre la lecture.** Pendant que la prise joue dans l'éditeur, la section où elle en est s'allume, et un double-clic sur une section y saute. Les temps viennent des mesures et du tempo de la partition, que le rendu suit de près pour la première partie d'une prise et pour une prise rendue en entier. Un rendu qui s'arrête bien avant sa partition a joué moins de musique que la partition n'en contient, donc la liste peut se décaler de l'audio au fil de la chanson ; une ligne sous la liste le dit, et de combien.

**Les paroles et la durée.** Une reprise montre la même liste sous ses paroles, et ses paroles sont associées aux sections dans l'ordre, alors adaptez-les : la liste dit ce qu'il leur faut après avoir ajouté, retiré ou réarrangé des sections. La liste montre aussi le total face à la durée maximale, et propose de relever le maximum quand une chanson plus longue serait coupée. Appuyez sur **Créer l'instrumental** pour faire le rendu.

Un instrumental écrit à partir d’une structure a aussi une partition, et une fois planifié ses sections sont listées de la même façon. Le
constructeur de structure est la consigne pour un plan pas encore écrit, il cède donc la place à la liste. Réorganisez les sections et appuyez sur
**Rendre cette partition** : les tags de section du rendu suivent la partition modifiée. Une prise qui a déjà de l’audio est rendue en une
nouvelle prise à côté, quoi que vous ayez changé, si bien que l’originale garde la sienne. **Écrire un nouveau plan** (sous la partition) demande toujours
une autre mélodie à partir de la structure avec laquelle la prise a été écrite.

**Une chanson chantée fonctionne aussi.** Sa partition a la mélodie chantée dans la partie vocale, qui sortirait
chantée, l’air est donc confié à un instrument : partout où aucun instrument ne joue, les notes chantées
passent à un instrument, et la partie vocale ne garde que ses accords. L’éditeur le signale sous l’enregistrement. C’est
en général le meilleur choix pour une chanson : sans sa voix, le transcripteur tend à manquer la
différence entre couplet et refrain, et entend toute la chanson comme une seule boucle d’accords. Le LoRA
l’arrange en instrumental, attendez-vous donc à des parties à lui, comme de la guitare en plus.

Choisissez **Pas d'enregistrement : écrire un plan de partition** dans la liste pour revenir à l’écriture d’un plan.

### Quand un instrumental chante {#when-an-instrumental-sings}

Il arrive que le modèle mette une voix dans un instrumental. C’est un échec du modèle, pas un réglage
que vous avez mal fait. Avant le rendu, si le plan met des notes dans la voix vocale, une boîte de dialogue propose un nouveau
plan, une nouvelle seed, ou de faire le rendu quand même. Une prise terminée n’est pas vérifiée : écoutez-la.

### Un instrumental à partir de la partition d’une chanson {#an-instrumental-from-a-song-s-score}

**Faire un instrumental**, sous la partition d’une chanson ou d’une reprise dans la page Partition de l’éditeur (à côté de **Rendre cette partition**
pour une chanson), fait de la
même partition un instrumental, dans une nouvelle prise : l’originale reste telle quelle. La mélodie chantée passe
à un instrument, seuls les tags de section de la partition sont envoyés au modèle à la place des paroles, le
LoRA instrumental est utilisé, et le style perd les tags qui décrivent une voix (« soft male vocal »).
C’est la façon d’obtenir « cet air, sans voix ». Vider à la main la partie Vocal de la partition d’une chanson ne
suffit pas : le rendu d’une chanson chante quand même les mots qu’on lui donne.

---

## Jam {#jam}

Jam sert à essayer d’autres prises d’une chanson que vous avez déjà, sans arrêter la musique : changez son son, son
ambiance, son tempo ou sa voix, lancez une passe courte, écoutez, et recommencez.

![Jam : la graine et trois passes dans Roll History, la deuxième étant la base de la passe suivante](../guide-images/fr-FR/jam.webp)

**L’ouvrir.** Appuyez sur **Jam** dans le panneau de la prise, ou sur **J** quand une prise est choisie ou en lecture.
Cette prise est le **Seed** : elle se place en haut de l’**historique des Rolls** et se met à jouer. Rouvrir Jam sur
la même prise reprend là où vous en étiez. **Nouvelle Jam** revient au son du Seed et supprime les passes.

**Les commandes.**

- **Son et éléments** sont les mots qui décrivent le son : genres, instruments, production et rythme. Cliquez sur une
  pastille pour l’ajouter ou la retirer, ou tapez la vôtre dans le champ de recherche. Faites glisser les quatre
  barres d’un élément pour dire combien il compte, de discrète à principale. **Choisir un style…** reprend les éléments d’un style enregistré dans l’éditeur ou d’un style intégré. Le choix du **LoRA de style** est
  celui de l’éditeur, avec ses intensités pour le son et la partition, et un LoRA entraîné sur un corpus montre les
  chansons qu’il a apprises : cliquez sur l’une d’elles pour prendre son son. Aucun des deux ne change le tempo : une passe garde celui du Seed. Les instruments sont rangés par groupes, comme Synthés, Cordes et Cuivres : cliquez sur l'un d'eux pour l'ouvrir.
- **Ambiance** est le pavé qui va de Sombre à Lumineux et de Calme à Énergique. Plus le point s’éloigne du milieu,
  plus il ajoute au style des mots d’ambiance, de dynamique et d’interprétation, plus il ajoute de choses à éviter, et
  plus le modèle s’y tient.
- **Tempo**, en battements par minute, de 40 à 240. Une Jam commence au tempo du Seed.
- **Chant** : Instrumental, Féminin, Masculin ou l’une de vos voix enregistrées, avec jusqu’à trois mots de timbre plus un menu déroulant de timbre vocal **Personnalisé** (48 timbres, réglé par défaut sur **Aucun** et mémorisé, placé au début du style envoyé), et un bouton **Paroles** juste à côté. La voix du Seed chante dans l'octave du Seed. Avec l'autre voix, l'air chanté se déplace d'octaves entières s'il sort de la tessiture de cette voix (les accords, l'accompagnement et les paroles restent en place, et les indications `[male]`/`[female]` des paroles restent prioritaires). Cliquer sur **Paroles** ouvre la fenêtre complète d’édition des paroles (avec balises de section, compteur de mots et **Réinitialiser au Seed**) pour retoucher les mots du prochain Roll sans quitter Jam ni modifier le Seed dans votre bibliothèque. De petites retouches de vers ou de mots qui respectent la cadence existante conservent la mélodie avec **Roll**, tandis qu’une réécriture complète peut donner un chant brouillé sur un **Roll** verrouillé et nécessiter **Plan & Roll** (qui écrit une variante mélodique plus large du Seed ; ou démarrez plutôt une nouvelle prise dans l’éditeur principal). Chaque passe conserve ses propres paroles : cliquer sur une carte ou la lire dans l’historique des Rolls restaure les paroles de cette passe, et **Chanson entière** utilise les paroles de la passe que vous promouvez. Vous pouvez aussi cliquer sur **Paroles** sur un Seed instrumental pour saisir un texte, choisir une voix et lancer une passe chantée. Lorsqu'une voix enregistrée est choisie, **Réglages de la voix** juste sous *Timbre :* ouvre les treize réglages de voix (y compris **Porte de fin**, **Seuil voisé** et **Plancher tonal**) pour la Jam, avec **Rétablir les valeurs par défaut** sur la même ligne d'en-tête.
- **Ressenti** (repliable) affine ce que le pavé laisse libre. **Tonalité** déplace la mélodie et les accords dans une autre tonalité ; **Commencer à** fait jouer une passe courte à partir d’une section, comme le refrain, plutôt que du début ; **Interprétation** et **Tenue du style** remplacent le choix du pavé pour la liberté du jeu et la fermeté du style ; **Finition** est réglée par défaut sur *Soigné (32 étapes)* (avec *Ébauche (24 étapes)* en option pour des esquisses plus rapides) ; **Accords** règle l’audace des accords d’un nouveau plan, pour Plan & Roll. **Même seed** (activé par défaut) fait la prochaine passe avec le seed de sa base, pour qu’elle ne diffère que par vos changements. **Rétablir les valeurs par défaut** remet toute la carte comme au départ. Vous pouvez également faire glisser les séparateurs verticaux entre les trois panneaux de Jam pour les élargir ou les rétrécir (double-clic pour réinitialiser).

Sous les commandes, **Style envoyé** montre le style qu’un Roll enverra, et ce qu’il évite.

**Lancer un Roll.** **Roll** crée la passe suivante. Il garde la mélodie et les accords de la passe dont il part et les
rend avec vos réglages : la même chanson avec un autre son. Une passe est un court extrait ; sa durée se règle avec
**Durée d’une passe Jam** dans les Paramètres, sous Audio, prises et stems. La passe en cours tourne en boucle pendant que
la suivante se prépare, et la nouvelle arrive en fondu dès qu’elle est prête. Le nombre sur **Roll** indique combien de
choses vous avez changées. Il joue l'air que vous entendez dans le Seed : une modification de sa partition que vous n'avez pas rendue n'est pas prise en compte.

**Plan & Roll** écrit d’abord un nouveau plan à partir des paroles du Seed : nouveaux accords, nouveau groove, nouvelle
structure. Servez-vous-en quand le changement dépasse le son, comme un autre genre ou une autre sensation. C’est plus
long que **Roll** et cela peut beaucoup changer la chanson. Le **Roll** suivant garde de nouveau la mélodie et les
accords.

**Partir d’une passe.** Cliquez sur une carte de l’historique des Rolls, ou lisez-la, pour en faire la **Base** ; une nouvelle passe devient la base dès qu’elle arrive en fondu. Ses réglages
reviennent dans les commandes, et le prochain Roll part d’elle. La carte affiche **Base**, et le lecteur et le bas de
la fenêtre indiquent de quelle passe vous partez. Chaque nouvelle passe nomme celle dont elle vient et montre ce qui a
changé. **Espace** lit la base ou la met en pause. L’étoile d’une passe la marque comme appréciée, pour la retrouver facilement parmi beaucoup ; c’est une marque propre à la Jam, pas l’étoile de la bibliothèque. **Synchro** dans l’en-tête de l’**Historique des Rolls** décode la graine et chaque passe terminée en mémoire afin que cliquer sur **Lire** sur une carte — ou utiliser **Précédent / Suivant** dans le lecteur (**Maj+Gauche / Maj+Droite**) — bascule instantanément au même point de lecture, comme dans **Comparer**. Vous pouvez aussi associer **Synchro** à la boucle **A–B** du lecteur pour comparer une section précise (couplet, refrain, etc.) d’une passe à l’autre.

**En garder une.** Les passes restent hors de vos espaces. **Chanson entière** sur une passe fait le rendu de toute la
chanson avec les réglages de cette passe, comme nouvelle prise dans l’espace d’où la Jam a été ouverte ; une
confirmation est demandée, avec le nom de la nouvelle prise prêt à être changé. L’interrupteur **Boucle rapide** / **Chanson entière** en haut fait rendre à **Roll** des
chansons entières au lieu de passes. **Supprimer** retire une passe définitivement. Les passes restent jusqu’à ce que vous les supprimiez,
même une fois la Jam fermée : Paramètres → Stockage les liste comme **Passes Jam** et peut toutes les vider.

**De la passe à la chanson entière.** **Chanson entière** commence comme la passe et continue à partir de là : son début est donc celui que vous avez entendu. Le son est tout de même façonné en tenant compte de toute la chanson, si bien que le mixage peut changer un peu, et tout ce qui suit la passe est nouveau : un effet ou un instrument qui vous y plaisait peut ne pas se poursuivre. Une passe qui utilisait **Commencer à** fait exception : sa chanson entière commence au début de la partition et est jouée à neuf. Des passes plus longues (60s ou 90s) vous font entendre davantage de la chanson avant de choisir.

**Lecture et réglages par défaut.** Jam partage le lecteur persistant en bas de l’écran : ouvrir ou fermer Jam n’interrompt jamais la lecture. **Même seed** est coché par défaut. Cliquer sur le titre cliquable qui pulse en bas à gauche vous ramène toujours directement à la prise en cours de lecture — ou rouvre la page Jam où la passe en cours a été créée.

**Nouveaux seeds, Sync et nouvelles paroles.** Le dé à côté de **Roll** roule une fois avec un nouveau seed, tous les réglages gardés : la passe affiche **Nouveau seed**, et l’info-bulle de chaque carte donne son seed. **Sync** est activé par défaut dès qu’il y a deux pistes entre lesquelles passer ; désactivé, il le reste. **Écrire les paroles** dans la fenêtre **Paroles** rédige un tout nouveau texte, comme dans l’éditeur. **Roll** pose les nouvelles paroles sur la mélodie qu’il garde, et elles peuvent ne pas y coller : si elles sortent déformées, roulez-les avec **Plan & Roll**, qui leur écrit une mélodie. La fenêtre le rappelle.

**Une passe dans l’éditeur.** **Éditeur** sur une passe ouvre l’éditeur dessus, avec tous les réglages de la passe, sa partition gardée et la limite de durée des Réglages, pour changer ce que vous voulez avant d’en faire une prise. Son bouton principal est **Rendre cette partition**, qui garde la mélodie et les accords de la passe comme **Chanson entière** ; **Écrire un nouveau plan** sur la page Partition écrit une autre chanson. Ce que vous y faites est une nouvelle prise dans l’espace de la Jam ; la passe reste telle quelle dans l’historique, et fermer l’éditeur, prise faite ou non, ramène à la Jam telle que vous l’avez laissée. Dans la Jam d’une reprise, les passes n’ont pas d’**Éditeur** : ce sont des chansons sur son air, pas des reprises.

**Touches :** **Espace** lit ou met en pause, **Gauche / Droite** avance ou recule de 5 secondes, **Maj+Gauche / Maj+Droite** parcourt les passes de l’historique, **Haut / Bas** règle le volume, **M** ouvre ou ferme le rack de mastering, **F** bascule en plein écran, **V** ouvre ou ferme le visualiseur, **L** ouvre les journaux, **?** affiche les raccourcis et **Échap** ferme d’abord toute fenêtre au premier plan puis Jam. Lorsque **Sync** est activé, **0** saute directement au Seed et **1–9** à la passe #1–#9. Le bouton **Lyrics** dans la rangée **Vocals** ouvre l’éditeur de paroles pour la prochaine passe (les petites retouches fidèles au rythme gardent la mélodie avec **Roll** ; une réécriture complète peut produire des voix brouillées sur un **Roll** verrouillé et nécessiter **Plan & Roll**, qui génère une variante mélodique plus éloignée du Seed). Au-delà de neuf passes, **Maj+0** à **Maj+9** vont aux passes #10 à #19.

---

## Voix {#voices}

Les puces **Chant** fixent le sexe et le caractère du chanteur en écrivant dans le style, pour toute la chanson.

Pour un duo, ou un chanteur pour les couplets et un autre pour le refrain, mettez des indications de voix dans les paroles et cochez
**Les voix suivent les repères** : voir [Les paroles](#the-words) dans « Écrire une chanson à partir d’un prompt ». Cela fonctionne aussi pour les
paroles d’une reprise.

## Corpus et entraînement d’un LoRA {#corpora-and-training-a-lora}

Un **corpus** est un dossier de chansons, préparé comme jeu d’entraînement pour un LoRA de style : en général un
artiste, un genre, ou quelques artistes proches.
Ouvrez **Corpus** depuis le menu. C’est activé par défaut ; `TRAINING_ENABLED=0` pour l’application, ou un
moteur construit avec `WITH_TRAINER=0`, le retire.

**Sans entraînement.** Avec le moteur yue2.cpp, ou l’entraînement désactivé, **Corpus** liste à la place les LoRA de style installés : importez-en un partagé, parcourez les styles que chacun a appris (**Utiliser dans une nouvelle chanson**, **Enregistrer comme style**), téléchargez-en un pour le partager, ou supprimez-le.

**Les LoRA sur la page.** Chaque LoRA de style installé y figure, en deux sections : les vôtres (entraînés ici, ou ajoutés avec **Importer un LoRA**) et ceux de tiers (installés avec le Starter Pack, ou placés à la main dans le dossier des LoRA). Avec l’entraînement, les vôtres sont à côté des corpus, et un LoRA entraîné ici s’ouvre par son corpus. La page d’un LoRA liste ses styles appris, avec **Télécharger le LoRA** et **Supprimer le LoRA**.

**Ce que demande l'entraînement.** C'est la tâche la plus exigeante de l'app :

- **Le modèle pleine qualité (BF16)**, celui recommandé, demande au moins environ 12,5 Go de mémoire GPU (avec une coupe de 3½ minutes ; une coupe plus longue en demande plus), surtout pendant qu'il prépare les chansons. Une carte de 16 Go est donc le minimum en pratique, avec 32 Go de RAM : ComfyUI charge les poids complets de YuE2 et les caches du jeu de données en mémoire système (sous WSL2, mettez `memory=32GB` dans `.wslconfig`).
- **Le modèle basse mémoire (INT8)** permet d'entraîner avec une carte de 8 Go.
- **Une carte qui ne peut pas entraîner** peut quand même utiliser des LoRA entraînés ailleurs (**Installer un LoRA**).
- La fenêtre Entraîner avertit quand il reste moins de mémoire GPU ou système, alors fermez d'abord tout ce qui utilise le GPU.

**Les étapes :**

1. **Nouveau corpus.** Donnez-lui un nom et un **mot déclencheur**, dites si la voix est masculine ou féminine (**aucune** pour des chansons sans chant : voir plus bas), décrivez le son commun à toutes les chansons et ouvrez le dossier qui les contient. Confirmez que vous avez le droit d'entraîner dessus, puis appuyez sur **Analyser le dossier**. Le dossier est seulement lu.

   **Un corpus sans chant.** Choisissez **aucune** pour **Voix** quand les chansons sont instrumentales, comme la musique dance et électronique :

   - L'app ne sépare aucun chant et n'écoute aucun mot, donc rien n'invente de paroles sur les synthés.
   - Les paroles de chaque chanson sont les balises de section trouvées dans sa partition (ou `[instrumental]` quand elle n'en a pas), la légende omet la partie chant, et il n'y a pas de relecture des paroles : la zone **Sections** peut être modifiée, et une modification est gardée.
   - Le son de chaque chanson est décrit par le modèle local quand il est installé, puisque l'externe n'aurait qu'un titre.
   - Un LoRA entraîné ainsi peut écrire des notes dans la partie Vocal d'un plan, ce qui fait chanter ou fredonner un rendu ; l'avertissement « peut chanter » d'un plan le montre.
   - Changer la Voix d'un corpus déjà analysé change ses paroles en conséquence.
2. **Choisir les chansons.** Décochez celles à laisser de côté.
   - Quand une chanson est préparée, l'app garde sa propre copie de l'enregistrement complet dans le stockage interne des corpus, donc un corpus reste entier même si son dossier source est vidé ou déplacé plus tard.
   - Un enregistrement de plus de 25 minutes est laissé de côté, car c'est très probablement un album ou un concert entier en un fichier. Si une feuille `.cue` est à côté, **Découper en pistes** le coupe en ses chansons, qui prennent sa place dans le corpus. Les pistes vont dans le dossier de l'app ; le vôtre n'est pas modifié.
   - Les chansons plus longues que la limite GPU de l'entraîneur, comme des pistes de 15 minutes, sont coupées et fondues proprement à une limite de section musicale à l'export.
3. **Analyser.** Le chant de chaque chanson est séparé, sa tonalité, son tempo et ses sections sont trouvés, et ses paroles sont rédigées, balisées par section.
   - Avec un LLM externe réglé dans les Paramètres, les sections sont marquées d'après les mots entendus : les refrains parce que leurs mots reviennent, les nouvelles sections d'après les pauses. Seules les lignes et leurs temps sont envoyés, et les mots et leur ordre ne sont jamais changés. Sans lui, ou si sa réponse ne contient pas toutes les lignes, les balises viennent de l'analyse musicale.
   - **Réesquisser**, à côté d'Enregistrer dans la relecture d'une chanson, marque à nouveau les sections de la même façon sans réécouter la chanson, pour une chanson rédigée avant, et remplace ce qui est dans la zone.
   - Une ligne sous les boutons dit ce qui tourne, et une analyse en cours apparaît dans la carte des tâches et la file de l'écran principal. **Arrêter** y met fin. Les étapes terminées sont gardées, donc **Analyser** reprend là où il s'est arrêté.
   - **Réanalyser.** Une fois toutes les chansons analysées, le bouton affiche **Analysé ✓**. Un clic demande si vous voulez réanalyser les suggestions de style de toutes les chansons avec les derniers prompts et réglages de LLM (pratique après avoir renommé un corpus ou changé de fournisseur). Maj-clic sur **Analysé ✓** propose une réanalyse complète depuis zéro (séparation des stems, tonalité, tempo, transcription et styles à nouveau). Chaque chanson peut aussi être restylée avec **Réanalyser** dans sa relecture.
4. **Relire.** Ouvrez une chanson pour vérifier ses paroles et cocher **vérifiées**, et pour décrire son son là où il diffère du reste. La légende de style montre ce que lira l'entraîneur.
   - **La suggestion de style** est le style que l’analyse a entendu dans la chanson : genre, époque, instruments et ambiance. En dessous, **Utiliser dans une nouvelle chanson** ouvre + Chanson avec ce style dans la case Style, et **Enregistrer comme style** le garde dans la liste des styles (sous Styles enregistrés) avec le nom que vous lui donnez, pour toute chanson ou reprise. Un corpus d’une seule chanson est donc un moyen d’obtenir le style d’un morceau que vous aimez.
5. **Exporter le jeu d'entraînement.** Écrit l'audio, les paroles et la légende de chaque chanson. Une ligne sous les boutons montre où il en est.
   - L'entraîneur ne prend qu'une partie de chaque chanson, que l'app calcule d'après la mémoire libre de votre carte graphique (environ 5½ minutes sur une carte de 16 Go ; la fenêtre des journaux dit ce qu'elle a choisi).
   - Une chanson plus longue est coupée à la fin de sa dernière section dans cette limite, fondue, et ne garde que les mots encore chantés. Sa ligne dit « 3:12 premières entraînées ».
   - Si l'entraînement manque de mémoire, réglez la variable d'environnement `TRAIN_MAX_MINUTES` sur un nombre plus bas, comme 3.5 : voir le README.
6. **Entraîner un LoRA.** Cela prend longtemps, et le GPU n'est pas disponible pour l'app avant la fin.
   - La progression s'affiche sous les boutons et sur l'écran principal, où vous pouvez l'arrêter, et le badge du corpus en haut de la page pulse pendant l'entraînement.
   - Réentraîner garde le LoRA du dernier passage sous un nom daté, dans **Passages précédents**, ou le supprime, comme vous le choisissez.

### Une exécution qui s’arrête tôt {#a-run-that-ends-early}

Un passage peut s'arrêter avant sa dernière étape : **Arrêter**, un plantage, ou le GPU à court de mémoire. La ligne sous les boutons dit alors quand et pourquoi, et après quelle étape. L'essentiel du travail est en général toujours là : en chemin, l'entraîneur enregistre un checkpoint toutes les 50 étapes, et garde une copie du meilleur jusqu'ici selon sa perte de planificateur.

- **Terminer avec ce qu'il a enregistré** fait ce que fait un passage complet, à partir de ces fichiers : la meilleure copie, ou à défaut le dernier checkpoint, devient le LoRA au nom du corpus, avec son mot déclencheur, et les checkpoints se replient dessous dans la liste des LoRA de style. Cela prend quelques secondes et aucun temps GPU.
- Les dernières étapes d'un passage changent le moins le LoRA, donc un LoRA terminé ainsi est en général proche d'un passage complet ; **Checkpoints** fait le rendu d'une chanson une fois sur chaque étape si vous voulez comparer à l'oreille.
- Pour réentraîner tout le passage à la place, appuyez sur **Entraîner un LoRA**.

### Tout lancer {#run-all}

**Tout lancer**, à côté des trois, enchaîne Analyser, Exporter et Entraîner, pour un corpus que vous préférez ne pas attendre : un grand corpus prend des heures à analyser. Il demande d'abord quoi faire d'un LoRA précédent, puis continue page fermée.

- Il n'analyse que ce qui en a encore besoin. Une chanson dont l'analyse échoue est laissée hors du jeu d'entraînement et nommée sous les boutons, et les paroles que personne n'a vérifiées sont utilisées telles que rédigées.
- Il attend tout ce qui utilise déjà le moteur avant d'entraîner.
- **Arrêter** l'arrête là où il en est, en gardant ce qui est fini ; arrêté pendant l'export, il termine d'abord le jeu d'entraînement.
- Un redémarrage de l'app l'arrête, et **Tout lancer** à nouveau reprend.

### À court de mémoire GPU {#running-out-of-gpu-memory}

Une tâche à court de mémoire GPU le dit, avec quoi essayer : fermer d’autres programmes qui utilisent le GPU,
baisser la limite de durée, ou, pour l’entraînement, laisser de côté les chansons les plus longues. Si le moteur plante et
redémarre, la tâche qu’il exécutait est perdue, et elle le dit aussi.

### Le LoRA entraîné {#the-trained-lora}

Quand l'entraînement est fini, le LoRA apparaît dans la liste **LoRA de style** avec son mot déclencheur.

- **Ses chansons.** Le choisir affiche une puce pour chaque chanson dont il a appris, sous la zone Style, et cliquer sur l'une met le style de cette chanson dans la zone. Au-delà d'une douzaine de chansons, une zone de filtre et une rangée des tags qui reviennent dans le corpus (ses genres, ambiances et instruments) les restreignent ; cliquez deux tags pour trouver les chansons qui ont les deux. La liste montre sa première douzaine jusqu'à **Tout afficher**.
- **Intensités de départ :** voir **Équilibrer Planificateur et Son** plus bas.
- **Le partager :** appuyez sur **Télécharger le LoRA** sur la page du corpus, ou **Télécharger** sous le sélecteur ; voir **Partager un LoRA** plus bas.
- **Un LoRA de quelqu'un d'autre :** appuyez sur **Importer un LoRA** à côté de **Nouveau corpus** et choisissez son zip.
- **Un LoRA entraîné ailleurs à partir du jeu exporté :** appuyez sur **Installer un LoRA** et choisissez le fichier. Il est ajouté à la liste des LoRA de style avec le mot déclencheur de ce corpus.

**Supprimer un corpus** retire les copies de ses chansons faites par l’application, les voix séparées, les paroles et
les partitions. Le dossier que vous lui avez indiqué, et tout LoRA fait à partir de lui, ne sont pas touchés.

---

## Droit d’auteur et consentement {#copyright-and-consent}

Ce sur quoi vous entraînez, et ce que vous faites du résultat, relève de votre responsabilité selon la loi de votre
pays. L’application vous demande de le déclarer et ne le vérifie pas : créer un corpus exige de confirmer
que vous avez le droit de vous entraîner sur ces enregistrements.

Deux faits sont bons à savoir :

- Les poids de YuE2 sont sous **CC BY-NC 4.0** — usage non commercial, quoi que vous entraîniez à partir d’eux.
- S’entraîner en privé sur un corpus et publier le LoRA ou ce qu’il produit sont deux actes différents. Le second
  est celui qui demande généralement une autorisation : de qui détient les droits sur les enregistrements, et pour
  une voix reconnaissable, du chanteur.

Les LoRA que vous n’avez pas entraînés vous-même ont leurs propres licences : lisez-les sur la page d’où vient chacun
(voir **Où trouver des LoRA de style** dans LoRA de style).

## LoRA de style {#style-loras}

Un LoRA est un petit fichier qui oriente le modèle vers un son. Placez-en un dans `models/loras/` et appuyez sur
**Réanalyser** sous le sélecteur, ou utilisez **Installer**, et il apparaît dans la liste **LoRA de style**.

Un LoRA de style peut contenir deux moitiés, et le sélecteur montre lesquelles contient un fichier :

- **Planificateur** façonne ce qui est joué — le plan de partition (forme, harmonie, phrasé), puis la musique
  que le rendu écrit à partir de cette partition. Il agit aux deux étapes.
- **Son** façonne l’audio — timbre et production.

Une force que le fichier ne peut pas utiliser est grisée, et un fichier que ce moteur ne peut pas charger du tout est signalé
comme tel au lieu d’échouer en silence pendant un rendu.

### Où trouver des LoRA de style {#where-to-find-style-loras}

Le plus rapide est à l’installation : cochez **LoRA de style** sur la page des composants de l’installateur (ou, avec Docker, lancez
`sh scripts/fetch-models.sh --loras` ; sous Linux, choisissez les LoRA de style dans `yeufonic setup` ou lancez `yeufonic setup --loras`). Cela récupère 41 LoRA de style auprès de leurs auteurs, 4,2 Go en tout, chacun avec une
description donnant son mot déclencheur et des forces conseillées : les ensembles ci-dessous, deux d’atomtanstudio (dream pop
et hip-hop old school), et seize curseurs de concept de ntc-ai, qui ne façonnent que la partition (Son ne fait rien,
et ils n’ont pas besoin de mot déclencheur). Elles sont rassemblées, inchangées, dans
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), dont le README crédite chaque auteur
et renvoie à la page d’origine. Un LoRA déjà présent dans votre dossier sous le même nom est laissé tel quel.

Il y en a d’autres sur Hugging Face. Voici les ensembles qui y sont rassemblés, chacun sur la page de son auteur :

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), un seul LoRA avec uniquement une moitié Son
- [Instrumental arabe](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) et [rock de maqam arabe](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), dont les moitiés Planificateur et Son, publiées en deux fichiers pour `audio.cpp`, sont fusionnées en un seul fichier chacune

Pour en ajouter une, téléchargez son fichier `.safetensors` depuis l’onglet **Files** du dépôt, placez-le dans `models/loras/`
et appuyez sur **Réanalyser**, ou appuyez sur **Installer** et choisissez le fichier. La page du dépôt donne le
mot déclencheur et les forces conseillées de chaque LoRA : écrivez-les dans un `.txt` à côté du fichier (voir **Descriptions** plus bas) et
le sélecteur les affiche, et met le mot déclencheur en tête du Style pour vous. Un LoRA venu d’ailleurs
peut être enregistré dans un format que ce moteur ne sait pas charger : le sélecteur le signale comme tel, et il ne fait aucun mal.

Les LoRA publiés pour `audio.cpp` arrivent en deux fichiers `.safetensors`, les moitiés Planner (`-ar`) et Sound (`-nar`) : choisissez-les ensemble dans **Installer** (ou l’un après l’autre, ou un zip contenant les deux) et ils sont convertis et fusionnés en un seul LoRA. **Corpus → Importer un LoRA depuis une URL** accepte le lien d’un dépôt Hugging Face, ou une adresse directe vers un `.safetensors` ou un `.zip`, et les télécharge, convertit et fusionne pour vous.

Chaque LoRA porte la licence de son auteur, que ces ensembles donnent comme CC BY-NC 4.0 : usage personnel et non
commercial, comme les poids de YuE2 eux-mêmes. Lisez la licence sur la page d’un LoRA avant de l’utiliser, ou de partager ce
qu’il produit.

### Équilibrer Planificateur et Son {#balancing-planner-and-sound}

- **Corpus homogènes :** un LoRA entraîné sur un seul album ou un son acoustique unifié (par ex. le folk rock des années 1960) supporte des forces plus élevées, en général autour de **Planificateur ~0.85 / Son ~0.80**.
- **Corpus variés :** si le corpus d’entraînement couvre plusieurs genres, styles de production ou époques (par ex. folk acoustique, rock et synth-pop), des poids de Son élevés peuvent créer des conflits acoustiques. Jusqu’à environ **Planificateur 0.70 / Son 0.70**, l’audio reste propre tout en gardant le phrasé mélodique et le caractère vocal de l’artiste.
- **Reprises :** votre enregistrement fixe la mélodie, le LoRA a donc moins à façonner et la moitié Son est davantage sollicitée. Gardez Son vers **0.50**.
- **Variété du plan :** avec un LoRA entraîné sur un corpus, **Calme** ou **Normal** donne le résultat le plus reconnaissable. **Calme** peut boucler avec un LoRA de style et un style court, et le plan dure alors
  des minutes avec de longues intros répétées, ou sans rien de chanté. Décrivez le style plus en détail (genre, instruments et sensation), ou utilisez **Normal**. Un tel plan, ou un plan bien plus long qu’une chanson, est réécrit une fois
  avec une nouvelle seed, et la prise échoue avec un conseil si le second ressort pareil.
- **Trouver une bonne prise :** le caractère du LoRA dépend du tirage autant que des forces.
  Entre environ 0.3 et 0.6, **Son** change peu la voix, inutile donc de le pousser.
  **Planificateur** change l’interprétation elle-même, pas seulement la voix, donc une valeur qui convient à une chanson
  peut être la plus faible pour une autre. Traitez-la comme la seed : essayez-en quelques-unes (disons 0.6, 0.8 et 1.0) et
  quelques seeds avec **Rechanter**, et gardez la prise qui vous plaît.
- **Enregistrer les intensités :** quand vous trouvez la bonne paire pour un LoRA, appuyez sur **Enregistrer les intensités** sous le
  sélecteur. Choisir ce LoRA partira alors de ces valeurs, et elles voyagent avec lui quand vous le partagez.

### Mots déclencheurs {#trigger-words}

La plupart des LoRA de style sont entraînés sur des légendes qui **commencent** par un mot déclencheur, et font très peu
sans lui. L’application s’en charge : choisir un LoRA met son déclencheur en tête du Style,
passer à un autre l’échange, choisir Aucune le retire, et un rendu le remet s’il a été
supprimé. Vous verrez le mot apparaître dans la zone Style — libre à vous de le modifier ou de le déplacer.

### Descriptions {#descriptions}

La liste est groupée par ensemble. Cliquez sur un titre pour l’ouvrir ou le replier ; le sélecteur se souvient de ceux que vous
avez laissés ouverts, et le groupe qui contient votre choix actuel s’ouvre toujours avec lui.

Survolez une entrée pour lire ce qu’elle est, dans les mots de son auteur, avec ses forces conseillées. Ces
descriptions viennent d’un fichier texte à côté du LoRA :

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

La première ligne la nomme, une ligne `Trigger:` devient le mot déclencheur, et le reste est la
description. Un LoRA à vous en obtient une si vous écrivez un `.txt` à côté. `families.txt` dans le même
dossier donne leurs titres aux groupes, un `prefix = label` par ligne.

### LoRA entraînés sur un corpus {#loras-trained-from-a-corpus}

Un LoRA entraîné sur l’un de vos corpus est un LoRA de style ordinaire : il apparaît dans cette liste avec les
autres, son mot déclencheur à côté, et les mêmes deux forces s’appliquent.

### Essayer les checkpoints {#trying-the-checkpoints}

Un passage d'entraînement enregistre un checkpoint toutes les 50 étapes : chacun est le LoRA tel qu'il était à ce moment de l'entraînement. Ils sonnent à peu près aussi bien les uns que les autres, mais chacun pondère différemment ce qu'il a appris, donc chacun a son propre goût tout en gardant le style et le son caractéristique sur lesquels le LoRA a été entraîné.

**Où ils sont.** Ils sont rangés sous leur LoRA dans le sélecteur : **▸ 9 étapes** à côté du nom du LoRA les ouvre (les Paramètres peuvent les supprimer à la place, pour gagner de la place). Un checkpoint dont le LoRA a été supprimé reste sous **Checkpoints d'entraînement**.

**En supprimer.** Appuyez sur **Modifier** sur le corpus : **Checkpoints d'entraînement** y liste ceux de chaque passage, celui-ci et les précédents, avec leur taille. Cochez ceux à supprimer et appuyez sur **Supprimer**. Le LoRA terminé n'est pas listé ; il a son propre **Supprimer le LoRA**.

**Les écouter côte à côte :**

1. Choisissez le LoRA, et préparez l'éditeur comme pour une seule prise.
2. Appuyez sur **Checkpoints**, à côté de **Supprimer le LoRA** (grisé pour un LoRA sans checkpoints).
3. Cochez les étapes voulues, fixez si vous le souhaitez une durée maximale pour ces prises, et appuyez sur **Rendu**.

L'action propre de l'éditeur s'exécute une fois sur chaque checkpoint, toutes avec une graine, et chaque prise porte le nom de son étape : *Night drive · step 250*, *Night drive · full*. Elles sont rangées dans la prise ouverte dans l'éditeur ou, pour une nouvelle chanson, dans la dernière d'entre elles (voir **Des prises dans une prise**, sous La bibliothèque). L'éditeur se ferme, vous revenez donc à la bibliothèque où les prises se font. Une chanson ou un instrumental écrit son plan et passe directement au rendu.

Dans une chanson ou un instrumental, le LoRA écrit l’air en plus de façonner le son, donc la même
seed ne donne pas la même chanson : chaque checkpoint écrit sa propre mélodie et sa propre structure. La seed
choisit parmi ce que le modèle juge probable, et chaque checkpoint pense un peu différemment dès la
première note, si bien que les plans divergent en quelques mesures. Ce qui reste, c’est le son. Pour ne comparer que le
son, chargez un plan avec **Partition** et appuyez sur **Rendre cette partition** avec chaque checkpoint tour à tour.

Les nouveaux fichiers apparaissent une fois que le moteur a réexaminé `models/loras/`, ce qu’il fait quand les
options sont rechargées.

### Partager un LoRA {#sharing-a-lora}

Choisissez un LoRA et appuyez sur **Télécharger** sous le sélecteur : vous obtenez un seul zip avec le LoRA et sa note.
Pour un LoRA entraîné sur un corpus, la note contient ses styles appris, donc les puces viennent avec.

Pour en ajouter une qu’on vous a envoyée, appuyez sur **Installer** et choisissez son zip, ou un simple fichier `.safetensors`.
Elle va dans `models/loras` sous le titre **Installées**, avec son nom, son mot déclencheur et ses
puces. **Supprimer le LoRA** retire le LoRA choisi, sa note et sa ligne de groupe ; **Réanalyser** relit le dossier
après que vous avez ajouté un fichier à la main.

---

## Stems {#stems}

Appuyez sur **Stems** sur n’importe quelle prise. Choisissez un modèle, cochez les parties voulues (voix, batterie, basse, autres,
et guitare et piano sur certains modèles) et lancez. Pendant la séparation, la pastille de progression de l’en-tête affiche
**Séparation** avec le pourcentage en direct, le temps écoulé et un bouton **Arrêter**.

**Moteur de séparation des pistes (Paramètres → Audio, prises et stems) :** choisissez entre **Demucs (classique)** (le
séparateur multi-stems par défaut) et **RoFormer**, qui utilise **BS-RoFormer** pour des séparations voix/instruments plus propres
et **Mel-Band RoFormer Karaoke** pour conserver les chœurs dans la piste instrumentale tout en retirant uniquement
la voix principale (avec en plus des préréglages hybrides 4 et 6 stems combinant BS-RoFormer et Demucs). Les poids RoFormer sont un module optionnel de l’installateur (réutilisant le checkpoint BS-RoFormer de Voix enregistrées s’il est installé) ; s’ils ne sont pas encore sur le disque, Yeufonic demande confirmation en indiquant la taille du téléchargement avant de les récupérer.

La séparation tourne sur le **GPU** quand le moteur prend en charge le modèle sélectionné, comme une tâche dans la file du moteur : elle attend un
rendu en cours, puis va vite, et un rendu en file derrière elle attend à son tour. Un moteur construit avant
cela, un LoRA en cours d’entraînement (qui occupe le GPU), **Utiliser le GPU pour les stems et les paroles** réglé sur Non dans les Paramètres, ou `STEMS_ON_GPU=0` la laisse sur le **CPU**, ce qui est plus lent
et ne retarde jamais un rendu. *Affiné* fait tourner quatre modèles à la suite pour une meilleure séparation et prend environ quatre fois
plus de temps.

Pour une piste d’accompagnement, choisissez **Voix et instruments** (ou **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** sous RoFormer). Elle coupe la chanson en deux : la voix, et
les **instruments**, tout le reste en un seul stem. Décochez **voix** pour ne garder que les instruments.

Les stems arrivent dans `data/stems/<title>-<id>/`, se lisent depuis les puces de la carte (tout en gardant les paroles de la prise parente synchronisées dans le visualiseur Karaoké lors de l’écoute des stems), et se téléchargent un par un ou en
zip. Sur tout jeu de stems terminé comportant un stem `instruments`, cliquez sur **Créer prise karaoké** pour le promouvoir directement en prise karaoké autonome avec ses paroles, sa partition, sa pochette, le calage des temps et la voix guide intacts. Ils restent jusqu’à ce que vous les supprimiez.

---

## Affiner {#refine}

Un rendu neuronal peut laisser des artefacts dans son son : de courts couinements et gazouillis, un sifflement fin sur
toute la chanson, un scintillement vitreux dans les aigus, un voile de souffle. **Affiner** les retire d’une prise.
Ouvrez-le avec le bouton **R** de la carte de la prise, le **R** à côté de **J** dans le lecteur, ou la touche **R**. Si
cette prise est déjà en cours de lecture dans le lecteur principal, Affiner reprend la lecture sans coupure à la position
courante, et fermer Affiner pendant la lecture (**R**, **Échap** ou le bouton de fermeture) rend la lecture sans coupure
au transport principal.

- **À l’oreille :** activez les problèmes que vous entendez et réglez la force de chaque correction. Au-delà de 100 %,
  une correction va plus loin que prévu, pour entendre ce qu’elle attrape. **Chanson entière** propose quatre préréglages, Douce, Équilibré, Ferme et Extrême, qui règlent les curseurs de À l’oreille pour les ajuster ensuite.
- **Coupures ciblées :** pour supprimer un son gênant ou une résonance sur un passage et une bande de fréquences précis
  sans toucher au reste du mix, basculez la pilule d’outil au-dessus du spectrogramme de **Boucle** vers **Cible** (ou
  maintenez **Maj** et faites glisser à tout moment) puis tracez un rectangle dessus. Jusqu’à 16 cadres cibles peuvent
  être placés par prise. Faites glisser n’importe quel bord d’un cadre sur le spectrogramme pour redimensionner ses
  bornes de fréquence ou de temps, déplacez le rectangle lui-même tout en écoutant en direct, ou réglez finement les
  valeurs exactes de **Lo / Hi Hz**, **Profondeur** (0 à -36 dB), **Tous** (appliquer à toute la chanson plutôt qu’à la
  seule plage temporelle tracée) ainsi que les interrupteurs marche/arrêt dans la liste **Coupures ciblées** de la barre
  latérale.
- **Original, Affiné et Retiré** (touches 1, 2 et 3) jouent en phase, donc passer de l’un à l’autre est instantané.
  Retiré n’est que ce qui a été enlevé : si la voix ou la batterie y sont nettes, les corrections sont trop fortes.
  Affiner s’aligne 1:1 sur le volume de lecture normalisé de la prise (avec une protection de crête transparente à
  -1 dBFS) afin qu’ouvrir ou fermer Affiner ne provoque aucun saut de volume. **Même volume** joue Original et Affiné au
  même niveau, et **Amplifier Retiré** joue Retiré 12 dB plus fort. Sur une prise avec mastering, **Avec le mastering**
  joue Original et Affiné à travers la chaîne de mastering active Rust WASM ou Web Audio et se met à jour en direct
  lorsque vous ajustez les réglages dans une fenêtre du Rack de mastering ouverte sur la même prise.
- **Transport et raccourcis :** les boutons à côté de Lire et les raccourcis clavier correspondent à ceux du lecteur
  principal : **Espace** lance ou met en pause, **Début** revient au début de la boucle active, du cadre cible sélectionné
  ou de la prise, **Fin** saute à la fin, les flèches **Gauche / Droite** reculent ou avancent de 10 secondes (**Maj +
  Flèche** par pas de 2 secondes) et les flèches **Haut / Bas** règlent le volume. Un clic n’importe où sur la barre
  **Retiré** saute directement à cet endroit de la chanson.
- **Le spectrogramme** montre la version que vous entendez, avec la bande **Retiré** dessous qui marque où le plus a été
  retiré. Son canal, son échelle de fréquences, sa plage, son plancher et ses couleurs se règlent. En mode **Boucle**,
  faites glisser sur le spectrogramme pour boucler un passage : la boucle suit les réglages en direct quand vous les
  changez, et l’image zoome dessus. **Chanson entière** efface la boucle.
- Affiner travaille sur la prise telle qu’elle a été rendue, avant le mastering et la normalisation. La prise garde ses
  réglages de curseurs et de cibles, et son **R** reste allumé tant qu’elle en a.
- **Garder comme nouvelle prise** rend la prise complète sur le serveur exactement avec les mêmes corrections et coupures
  ciblées, l’ajoute à côté de l’original et ferme Affiner. L’original reste tel quel.

L’écoute en direct et les redessins du spectrogramme tournent en WebAssembly sur le CPU dans le navigateur (avec repli sur
le serveur en HTTP distant non chiffré) ; rien de plus n’est téléchargé, et Affiner n’a pas besoin de GPU.

---

## Clips vidéo {#music-videos}

Yeufonic peut faire un clip vidéo pour une prise. Un chanteur l’interprète, avec des lèvres qui suivent les paroles,
des scènes racontent une histoire autour de lui, et les coupes tombent sur le temps. Vous choisissez qui chante et à
quoi cela doit ressembler, l’application fait le reste. Des exemples se trouvent sur
[yeufonic.com/videos](https://yeufonic.com/videos/).

Une vidéo est faite de nombreux plans courts, l’un après l’autre, qui sont ensuite assemblés. Cela prend bien plus de
temps que la chanson elle-même, alors lancez-la quand vous n’avez pas besoin de l’ordinateur pendant un moment. Tout
se passe sur votre propre PC.

### Ce qu’il faut pour les clips vidéo {#what-you-need-for-music-videos}

- **Une carte graphique NVIDIA.** Testé sur une carte avec 16 Go de mémoire vidéo, dans un PC avec 64 Go de RAM. Le
  modèle vidéo est plus gros que la mémoire de la carte, une partie attend donc dans la RAM du PC. Des cartes plus
  petites y arrivent aussi, mais bien plus lentement : un utilisateur a fait des clips de chansons entières sur une
  RTX 4060 avec 8 Go, dans un PC avec 32 Go de RAM.
- **Le moteur ComfyUI**, sous Windows, Linux ou Docker. Les clips ne fonctionnent pas sur un Mac ni avec yue2.cpp.
- **Environ 60 Go d’espace disque libre :** 40 Go pour le modèle vidéo, le reste pour les vidéos.
- **De quoi écrire et dessiner.** L’histoire est écrite par le modèle de brouillons de paroles (Gemma) ou un LLM
  externe, et le chanteur et les scènes sont dessinés par FLUX.2 klein ou un modèle d’image externe : voir [Une image
  pour chaque prise](#a-picture-for-each-take). Sans eux, vous pouvez quand même faire une vidéo, mais elle suit
  l’image de la prise et n’a pas d’histoire propre.

### Ajouter le modèle vidéo {#adding-the-video-model}

Le modèle vidéo est LTX-2.5, de Lightricks, un téléchargement de 40 Go. L’installateur l’ajoute pour vous, mais le
laisse de côté si vous ne le choisissez pas. Si vous avez déjà Yeufonic, choisissez-le à la prochaine mise à jour, ou
relancez l’installateur :

- **Windows :** cochez **Music videos (LTX-2.5)** sur la page des composants de l’installateur.
- **Linux :** lancez `yeufonic setup` et répondez oui à **Music videos**, ou lancez `yeufonic setup --videos`.
- **Docker :** lancez `sh scripts/fetch-models.sh --videos`, puis redémarrez Yeufonic.

Cela ajoute aussi Gemma et FLUX.2 klein si vous ne les avez pas, pour que l’application puisse écrire l’histoire et
dessiner les scènes. Ce que vous avez déjà reste tel quel. LTX-2.5 a sa propre licence, la
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), que vous
acceptez en l’ajoutant.

Un bouton **Vidéo** apparaît alors dans le panneau de la prise. Si un fichier manque, l’onglet **Vidéo** du Studio
artwork le nomme : relancez l’installateur, qui télécharge ce qui manque.

### Votre première vidéo {#your-first-video}

Choisissez une prise et appuyez sur **Vidéo** dans le panneau de la prise. La prise a d’abord besoin d’une image, car
c’est d’elle que part la vidéo. Laissez **Guidé** activé : il vous mène à travers cinq étapes, et rien n’est fait tant
que vous n’appuyez pas sur le bouton du bas.

1. **Chanteur.** Dites qui chante : une photo, quelqu’un que l’application dessine pour vous, la personne sur la
   pochette, ou personne. Un instrumental saute cette étape.
2. **Look.** Choisissez un look et un format : paysage pour une télé ou YouTube, vertical pour un téléphone, ou carré.
   Appuyez ensuite sur **Écrire l’histoire**.
3. **Histoire.** Lisez-la et changez les mots que vous voulez. **En écrire une autre** vous en donne une autre. Quand
   elle vous convient, appuyez sur **Dessiner les scènes**.
4. **Scènes.** Il y a maintenant une image pour chaque plan. C’est le meilleur moment pour corriger, car une image se
   redessine vite et un plan non. Cliquez sur l’une d’elles pour entendre son passage de la chanson, changer ce qui
   s’y passe ou la redessiner. Appuyez ensuite sur **Faire la vidéo**.
5. **Vidéo.** Les plans sont faits un par un, et vous pouvez regarder chacun dès qu’il est prêt. Après le dernier, ils
   sont assemblés et la vidéo se lance.

Vous pouvez fermer la fenêtre et continuer à utiliser l’application : la pastille dans la barre du haut montre où en
est la vidéo. Les chansons que vous lancez entre-temps attendent qu’elle soit finie. **Arrêter** garde les plans déjà
faits, et **Continuer** fait le reste plus tard.

Pour revenir d’une étape, cliquez sur son nom en haut. Revenir en arrière ne change rien tant que vous n’appuyez pas
sur le bouton de cette étape.

### Choisir le chanteur {#choosing-the-singer}

- **Une photo** marche mieux si elle est nette et bien éclairée, avec une seule personne face à l’appareil. Ajoutez-en
  une avec **+**, ou reprenez-en une que vous avez déjà utilisée. **Tous les portraits** montre celles de vos autres prises.
- **Plusieurs photos de la même personne** aident le chanteur à être ressemblant sous tous les angles. Ajoutez-en
  jusqu’à dix : une fois la première choisie, cliquez sur le petit **+** de chacune des autres. Prévoyez-en une qui
  montre clairement le visage de face. À partir de la taille, c’est l’idéal.
  La première fois que vous cliquez sur le petit **+**, on vous demande **Qui est-ce ?** Choisissez **Même chanteur**.
- **Dessiner quelqu’un** crée un chanteur à partir de quelques mots, comme *une femme d’une trentaine d’années,
  cheveux courts et bruns, veste en jean*. **Enrichir avec le LLM** en fait d’abord une description complète, ce qui
  donne en général une meilleure image.
- **Une image d’une autre application** est un bon choix pour un personnage précis ou un style dessiné. Faites-la dans
  l’outil d’image de votre choix, puis ajoutez-la avec **+** comme une photo.
- **Deux chanteurs :** quand les paroles marquent des lignes avec `[male vocal]` et `[female vocal]`, l’étape demande
  qui chante lesquelles. Les lignes marquées `[both vocals]` les montrent tous les deux ensemble.
  Dans une scène, écrivez *le chanteur*, *la chanteuse* ou *les deux chanteurs* pour choisir qui s’y trouve.
  Des paroles qui ne marquent personne peuvent aussi avoir deux chanteurs : appuyez sur **Ajouter un deuxième chanteur**,
  et chaque ligne va à l’homme ou à la femme, selon qui l’on entend. S’ils sont inversés, appuyez sur **Échanger les voix**.
  Vous pouvez aussi cliquer sur le petit **+** d’un portrait et choisir **Deuxième chanteur**. Si l’histoire était déjà écrite, appuyez sur
  **En écrire une autre** à l’étape **Histoire** pour y avoir les deux.
- **Détails,** sous l’image du chanteur, le gardent pareil d’une scène à l’autre. Choisissez ses cheveux, sa barbe, ses
  lunettes et ses vêtements, ou décrivez-les vous-même avec **Personnalisé…**, et ajoutez ce que vous voulez d’autre,
  comme une cicatrice. Ce qui reste sur **Comme sur l'image** suit la photo. Avec **Remplir d'après l'image**, Gemma
  regarde l’image et remplit ce que vous n’avez pas réglé.
- **Humeur du chanteur** se trouve aussi dans **Détails** : heureux, triste, en colère, neutre, enthousiaste ou détendu.
  C’est l’air qu’il a en chantant. Un plan peut avoir sa propre humeur : voir [Changer un plan](#changing-a-shot).
- **Vos chanteurs sont dessinés une seule fois** pour chaque lieu et chaque look. Si vous redessinez les scènes ou revenez à un
  look précédent, les mêmes images servent à nouveau.

### Choisir un look {#choosing-a-look}

Le look décide du lieu, de la lumière et de la part d’histoire. L’histoire elle-même est écrite pour votre chanson à
chaque fois, donc le même look donne une vidéo différente pour chaque chanson.

| Looks | Ce que vous obtenez |
|---|---|
| **Comme la pochette** | Le monde de l’image de la prise |
| **Interprétation**, **En concert** | Surtout le chanteur. En concert est un concert, filmé d’une douzaine de façons différentes, avec des coupes plus rapides quand la musique s’emballe |
| **Histoire**, **Road trip**, **Mystère** | Un court métrage avec votre chanteur |
| **Histoire d’amour**, **Cœur brisé**, **Fête à la maison**, **Films de famille**, **Monde miniature** | Un court métrage avec ses propres personnages. Votre chanteur n’est que dans les plans chantés. Avec deux chanteurs, **Histoire d’amour** parle d’eux |
| **Animation**, **Anime**, **Livre d’images** | Dessiné ou peint, avec votre chanteur dans l’histoire |
| **Rêveur**, **Ville de néons**, **Grands espaces** | Un lieu et une atmosphère plus qu’une histoire |
| **Années 1960** à **Années 2000** | Le style d’une décennie, du psychédélisme au hip-hop |

### Changer un plan {#changing-a-shot}

De temps en temps, un plan est raté : une main étrange, un visage pas tout à fait juste. Inutile de refaire toute la
vidéo.

1. Cliquez sur le plan dans la rangée sous la vidéo.
2. Choisissez quoi faire : **Refaire ce plan**, changer ses mots et appuyer sur **Utiliser ces mots**, en faire une
   scène ou un plan du chanteur, **Changer de chanteur**, ou choisir une autre **Humeur du chanteur**.
3. Faites de même pour d’autres plans, puis appuyez sur **Faire les changements**.
4. Quand le résultat vous plaît, appuyez sur **Assembler la vidéo** pour faire la vidéo finale.

Certains plans continuent le précédent, donc en changer un change aussi le suivant ; l’application vous le dit.
**Revenir au précédent** annule un changement qui ne vous plaît pas.

### Regarder et enregistrer une vidéo {#watching-and-saving-a-video}

- **Télécharger** enregistre la vidéo en MP4, prête à partager. Si vous avez masterisé la chanson, la vidéo a le son
  masterisé. **Enregistrer** sur la carte de la prise peut aussi en faire une : choisissez **Vidéo** et cochez **avec
  le clip vidéo**.
- Une prise qui a une vidéo porte un bouton vidéo sur sa carte.
- **Playlists → Vidéos** liste toutes les prises qui en ont une et les joue l’une après l’autre.
- Dans le **Visualiseur** (V), la scène **Vidéo** la joue en plein écran.
- **Une prise peut avoir plusieurs vidéos.** En faire une autre garde celles que vous avez. La liste **Vidéos** de
  l’onglet Vidéo montre chacune avec sa taille : cliquez dessus pour la lire, ou sur **Utiliser ceci** pour que la carte, le
  Visualiseur et **Enregistrer** l’utilisent.
- **Pour libérer de l’espace,** supprimez une vidéo avec **×**, ou cliquez sur **Retirer** à côté de ses plans. La vidéo se
  lit toujours sans eux, mais ses plans ne peuvent plus être changés un par un.
- **Une vidéo jamais terminée** est aussi dans la liste, et **Reprendre** la fait revenir pour que vous puissiez
  continuer. Les trois dernières de chaque format sont gardées.

### Contrôle total {#full-control}

**Contrôle total** montre tous les réglages d’un coup, pour quand vous savez ce que vous voulez. Vous n’en avez pas
besoin pour faire une bonne vidéo, et vous pouvez passer de l’un à l’autre à tout moment. **Guidé** liste ce que vous
y avez changé et peut le rétablir.

- **Qualité :** *Brouillon rapide* est petit, pour juger les plans avant de finir la vidéo en haute qualité. *Haute
  qualité* est ce qu’utilise le mode guidé. *Meilleure qualité* a plus de détails, surtout dans les visages, prend
  plus de temps et demande une carte de 16 Go.
- **Rythme des coupes :** à quelle fréquence l’image change.
- **Scènes sans le chanteur :** quelle part de la chanson montre l’histoire et quelle part le chanteur.
- **Entre les scènes :** une coupe simple, un fondu enchaîné, un fondu et d’autres, ou un mélange.
- **Grain de film :** un léger grain, comme sur pellicule. Le fichier est plusieurs fois plus gros.
- **Durée :** la chanson entière ou un extrait. **Aperçu** fait quelques secondes pour juger les réglages.
- **Storyboard :** une fenêtre pour prévoir la vidéo partie par partie : le lieu, l’ambiance, la lumière et ce qui se
  passe dans chaque section de la chanson. Cliquez sur un plan du chanteur pour lui donner sa propre **Humeur du
  chanteur**.

### Partager une vidéo {#sharing-a-video}

Dites que la vidéo a été faite avec l’IA quand vous la partagez. Beaucoup de sites le demandent, et la licence du
modèle vidéo aussi. Demandez avant d’utiliser la photo d’une vraie personne : c’est son visage. Voir [Droit d’auteur
et consentement](#copyright-and-consent).

### Si une vidéo se passe mal {#if-a-video-goes-wrong}

- **La mémoire a manqué ou tout s’est arrêté en route.** Les plans terminés sont gardés. Fermez les autres programmes
  qui utilisent la carte graphique, rouvrez l’onglet **Vidéo** et appuyez sur **Continuer**. Si cela se répète,
  utilisez *Haute qualité* plutôt que *Meilleure qualité*.
- **Les lèvres ne suivent pas les mots.** Vérifiez que les paroles sont bien celles qui sont chantées, puis refaites
  ce plan. Le plan suit les paroles telles qu’elles sont écrites.
- **Un plan semble déformé.** Refaites-le. S’il ressort pareil, utilisez des mots plus simples, avec une seule chose
  qui se passe.
- **Les scènes ne vont pas avec la chanson.** Revenez à **Histoire** et changez les mots, ou appuyez sur **En écrire
  une autre**.
- **Quelqu’un qui n’est pas votre chanteur apparaît.** C’est plus rare quand l’une des photos montre clairement le
  visage de face. Refaites le plan, ou mettez-y la bonne personne avec **Changer de chanteur**.
  Dans une scène, mentionnez le chanteur dans ses mots pour que le vôtre y soit. Vous pouvez écrire dans votre langue.
- **Le chanteur change d’une scène à l’autre,** avec une barbe dans l’une et sans barbe dans la suivante. Ouvrez
  **Détails** sous son image, choisissez son apparence, puis redessinez les scènes.
- **Les vidéos prennent beaucoup de place.** Chaque vidéo terminée est gardée jusqu’à ce que vous la supprimiez.
  [Stockage](#storage) liste les vidéos de toutes vos prises et peut en supprimer beaucoup d’un coup, ou seulement leurs
  plans.

---

## Arrêter, supprimer et recommencer {#stopping-deleting-and-starting-again}

Ce sur quoi travaille le moteur s’affiche dans la barre du haut, à côté du nom : une pastille avec la tâche, son temps, une ligne
en bas pour l’avancement, et le nombre de tâches qui attendent après elle. Elle ne change rien d’autre à la page quand une
tâche commence ou finit. Cliquez dessus pour la carte de tâche : l’étape, **arrêter**, et **À suivre**, les tâches en attente, chacune avec
**annuler**.

Une prise en file ou en cours affiche **Annuler** sur sa carte, et **arrêter** sur la carte de tâche arrête ce sur quoi
travaille le moteur. Le titre d’une prise sur la carte de tâche, dans sa liste **À suivre**, ou dans le lecteur en
bas de la page vous mène à la prise : dans son espace, en effaçant toute recherche ou tout filtre qui la cache. Supprimer une prise arrête sa tâche et retire ses stems. **Supprimer** à côté d’un
enregistrement retire le fichier et ses stems ; les reprises faites à partir de lui gardent leur audio et leur partition, mais ne peuvent plus
être rendues à nouveau.

**+ Chanson**, **+ Reprise** et **+ Instrumental** dans le panneau de prise, ou **Nouvelle chanson** à côté du
titre de l’éditeur, recommencent à partir de la prise affichée. Ils effacent le titre, les paroles et la partition,
et repartent des valeurs par défaut : un style vide (avec le mot déclencheur d’un LoRA choisi), la limite de durée
habituelle, Harmonie Variée, variété du plan normale, interprétation Large (Standard pour les reprises), finition de production activée,
normalisation désactivée, et une nouvelle seed non retenue. Un LoRA choisi et un enregistrement choisi restent choisis.
La prise affichée se détache de l’éditeur, pour que Rendu ne puisse pas agir sur elle par erreur.

Les mots que vous aviez saisis sans les utiliser ne sont pas jetés : une barre propose de les restaurer.

## La bibliothèque {#the-library}

### Espaces {#spaces}

Les prises vivent dans des **espaces** : un espace par chanson, par album, ou pour des esquisses. Le nom de l'espace au-dessus des prises est celui affiché, et tout ce que vous faites y arrive.

- **En choisir un :** cliquez sur le nom pour la liste des espaces. Tapez pour en trouver un par son nom, ou choisissez-le avec les flèches et Entrée. Les cinq derniers utilisés viennent d'abord, puis tous les espaces, chacun avec le nombre de prises qu'il contient.
- **Nouvel espace**, **Renommer cet espace**, **Importer une prise** et **Supprimer cet espace** sont en bas de la liste. Supprimer une prise ou un espace déplace les prises dans **Trash**, au bas de la liste des espaces, où vous pouvez les restaurer ou les déplacer ailleurs. Supprimer une prise depuis **Trash**, cliquer sur **Vider la corbeille** ou libérer Trash dans **Paramètres → Stockage** efface définitivement ses fichiers du disque.
- **Déplacer une prise :** le bouton dossier d'une carte déplace cette prise vers un autre espace, avec les prises qu'elle contient.
- **Starter Pack :** une bibliothèque facultative et sélectionnée de prises prêtes à écouter et modifiables, installées dans un espace **Starter Pack** avec leurs pochettes, leurs réglages de mastering, leur enregistrement de reprise, leur voix et leurs LoRA de style (en ignorant les LoRA ou voix déjà présents et sans jamais écraser de prises existantes). Activé par défaut lors d'une première installation sous Windows, Linux natif et macOS, et ignoré par défaut lors des mises à jour pour les utilisateurs existants ; ajoutez-le à tout moment avec `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (Linux natif), `setup.sh --demos` (macOS) ou en cochant **Starter Pack (demo songs)** dans l'installateur Windows. Ajouter `--reinstall` après `--demos`, ou le cocher à nouveau dans l'installateur Windows, rétablit les prises de démonstration supprimées (ou l'espace entier) ; celles qui sont encore dans un espace, modifiées ou non, restent telles quelles.
- Les enregistrements sont partagés par tous les espaces, donc un enregistrement peut être repris dans plusieurs.

### Des prises dans une prise {#takes-inside-a-take}

**Variations**, **Essayer encore** et **Checkpoints** créent chacun plusieurs prises d’une chanson. Elles sont gardées
**dans** la prise d’où elles viennent, pour que l’espace liste vos chansons et non chaque rendu de chacune.
Checkpoints se lance dans l’éditeur : avec une prise ouverte, ses prises vont dans cette prise ; pour
une nouvelle chanson, qui n’a pas encore de prise, la prise du dernier checkpoint coché (le LoRA fini, quand
il en fait partie) contient les autres.

- **Le bouton Contenu** apparaît parmi les petits boutons en haut d’une carte dès que sa prise contient
  des prises, terminées ou en cours, et il est **allumé en orange**. Survolez-le pour lire combien sont
  faites et combien restent à venir. La carte elle-même est nettement plus claire que les autres (dans le
  thème clair, une teinte chaude), pour qu’une prise contenant des prises se remarque dans une liste. (Le bouton du rack de mastering à côté s’allume en vert de
  la même façon quand la prise est masterisée.)
- **Cliquez dessus** et un panneau s’ouvre sous la carte avec les prises qu’elle contient, chacune sur sa propre carte. Une
  prise s’y affiche quand elle est terminée ; pendant sa création, seule la prise à laquelle elle appartient s’affiche.
  Cliquez à nouveau sur le bouton, ou sur **Fermer**, pour le fermer.
- **Une prise dans une autre est une prise comme les autres.** Lisez-la, mettez-lui une étoile, enregistrez-la, séparez-la en
  stems, renommez-la, et double-cliquez pour ouvrir sa chanson et sa partition.
- **Un seul niveau.** Une prise dans une autre n’en contient aucune, sa carte n’a donc ni Variations ni Essayer
  encore, et **Checkpoints** dans l’éditeur est grisé tant qu’elle y est ouverte. **Sortir** (la flèche qui sort d’une boîte) en fait une prise à part entière dans la liste de l’espace, et alors elle le peut.
- **Les outils de la liste suivent le panneau.** Tant qu’un panneau est ouvert, **Tout sélectionner**, **Favoris**, les boutons
  de type, **Comparer**, **Supprimer** et précédent et suivant du lecteur agissent sur les prises du
  panneau. La prise dont le panneau est ouvert reste sur la page quels que soient les filtres.
- **Ce qui joue dedans se voit dehors.** Si vous fermez le panneau pendant qu’une de ses prises
  joue, le bouton Lecture de la prise qui la contient brille en doré, pour que vous voyiez d’où vient le son.
  Le vert signifie toujours que cette prise elle-même joue.
- **La recherche les trouve** comme toute autre prise, où qu’elles soient. Pendant une recherche, ce qu’elle
  trouve s’affiche en cartes simples, et une prise contenue dans une autre dit laquelle.
- **Supprimer une prise supprime les prises qu’elle contient.** L’avertissement dit combien. Sortez d’abord celles que vous voulez
  garder.

Les prises faites avant cette fonction restent où elles sont, côte à côte dans la liste.

### Cartes {#cards}

Chaque carte nomme les réglages qui ont façonné la prise — Harmonie, Interprétation, la voix enregistrée, Variété du plan, le LoRA et ses intensités, la graine, le moteur qui l'a rendue et son âge —, si bien qu'une carte se lit comme la recette qui l'a faite. Un titre reste toujours sur une ligne, terminé par … quand il est long ; survolez le titre, les réglages ou le style d'une carte pour tout lire.

**Les prises de même nom sont numérotées.** Les reprises portent le nom de leur enregistrement : la deuxième prise d’un nom
affiche donc **#2**, la troisième **#3**, et ainsi de suite. Une prise garde son numéro quand une autre est supprimée.

**Note**, le crayon parmi les petits boutons d’une carte et dans la rangée du haut de l’éditeur, garde quelques mots à vous sur la prise : à quoi elle sert, la partie à garder, ce qu’il faut couper. Le crayon est allumé tant que la prise a une note, et le survoler affiche la note. **Rechercher des prises** trouve aussi les prises par leur note, et le fichier de recette de la prise (Enregistrer → Prise) contient sa note. Une prise faite à partir d’elle commence sans note.

**Enregistrer** demande dans quel format télécharger la prise. Il part de ce que vous avez enregistré la dernière fois, et sans choix la première fois.

- **FLAC, WAV ou MP3 :** l'audio. Un FLAC ou un MP3 porte aussi le tempo et la tonalité de la partition de la prise, que lisent les DAW et les logiciels de DJ. Un FLAC ou un MP3 porte aussi l'image de la pochette et sa ligne d'artiste (de l'onglet Texte du studio d'illustration) ; un WAV, l'artiste.
- **Pour une DAW :** un zip avec la prise en WAV 24 bits, ses stems s'il y en a, la partition en MIDI et ABC, une grille d'accords avec le tempo et la tonalité, et la recette. Avec le rack de mastering actif, le WAV est masterisé.
- **Vidéo**, pour une prise avec image : un MP4 de la chanson qui montre l'image de sa carte (vidéo H.264, audio AAC à 192 kbit/s). Les messageries comme WhatsApp l'envoient et la lisent comme une vidéo, là où un fichier audio part comme document.
- **Inclure la piste de clic :** une case sous les formats qui ajoute une piste de clic MP3 calée sur le battement, suivant le rythme réel de la prise à partir de 0:00 (avec les temps forts accentués). Avec FLAC, WAV, MP3 ou Vidéo choisi, les deux sont réunis dans un même zip ; avec **Pour une DAW**, la piste de clic va directement dans le zip DAW ; sans format choisi, le clic MP3 est enregistré seul (ou zippé avec **Prise**). Utilise Beat This! sur le CPU et met en cache les temps détectés à côté de l’audio.
- **Prise**, à côté : la recette de la prise, à garder, partager ou importer. Voir [Fichiers de prise : enregistrer et importer](#take-files-saving-and-importing).
- Rack de mastering activé, chaque format a le son masterisé.

**Rechercher des prises** trouve les prises qui ont chaque mot tapé quelque part dans le titre, le style, les paroles ou le nom du LoRA, sans tenir compte de la casse. La recherche porte sur l'espace affiché ; **Tous les espaces**, à côté dès que vous tapez, cherche dans tous, et une carte d'un autre espace dit lequel. × ou Échap l'efface. La zone est vide à chaque ouverture de la page, et propose vos dernières recherches qui ont trouvé quelque chose : cliquez-en une, ou choisissez-la avec les flèches et Entrée.

**Choisir ce qui s'affiche, et comment :**

| Bouton | Ce qu'il fait |
|---|---|
| **Chanson**, **Reprise**, **Instrumental** | Affichent les prises de ces sortes : allumez-en une ou plusieurs, ou aucune pour toutes. |
| **Favoris** | N'affiche que les prises étoilées ; cliquez de nouveau pour tout afficher. |
| Les icônes de disposition | Des cartes **confort** plus larges avec plus du prompt, ou **compactes** plus étroites ; **toute la largeur** de la fenêtre ou une colonne centrée ; chaque prise **repliée** sur sa ligne de titre. Celles utilisées sont allumées en vert ; survolez une icône pour lire ce que fait un clic. |

Tant que les prises sont repliées, le bouton en haut à droite d'une carte ouvre cette carte seule, et un clic n'importe où ailleurs la replie. Une carte repliée qui a des stems affiche une pastille **Stems**, qui l'ouvre de la même façon.

**Sélectionner des prises.** Cochez des prises et la rangée propose ce qu'on peut en faire, à la place des sortes et de la disposition : combien sont choisies, **Comparer**, **Supprimer** et **Terminé**, qui les décoche. **Tout sélectionner**, au bout de la rangée, coche toutes les prises affichées.

### Fichiers de prise : enregistrer et importer {#take-files-saving-and-importing}

Un fichier de prise est la recette d’une prise : tout ce qui l’a faite sauf son audio, dans un petit fichier (`<title>.yeufonic.json`), pour la garder, la partager avec un autre utilisateur de Yeufonic ou l’importer à nouveau. Une prise tirée d’un enregistrement peut emporter cet enregistrement, et toute prise son audio, pour arriver entière.

**Enregistrer.** Dans **Enregistrer** :

- **Prise**, à côté : la recette de la prise, un petit fichier (`<title>.yeufonic.json`) contenant ses paroles, son style et sa partition, ses graines et réglages, ses LoRA par nom et les réglages du rack de mastering, mais pas son audio. Avec un format choisi aussi, les deux arrivent dans un zip ; appuyez de nouveau sur le format choisi pour n'enregistrer que la recette. Le fichier ne contient rien de votre installation (ni chemins, ni identifiants, ni clés), il peut donc être gardé, ou partagé avec un autre utilisateur de Yeufonic.
- **avec son enregistrement**, une case sous Prise pour une prise tirée d’un enregistrement (une reprise, ou un instrumental tiré d’un enregistrement) : l’enregistrement tel qu’il a été envoyé y va aussi, dans `recording/` dans le zip, pour importer la prise entière.
- **Utiliser comme enregistrement**, sous Enregistrer : la prise, telle qu’elle s’écoute, devient un enregistrement avec sa partition et ses paroles, rangé sous **Depuis les prises** quand vous choisissez un enregistrement pour une reprise ou un instrumental. Rien n’est téléchargé et cela ne prend pas de place en plus : la prise et l’enregistrement partagent un fichier, et supprimer l’un laisse l’autre.

**Importer.** **Importer une prise**, dans la liste des espaces, crée une nouvelle prise dans l'espace affiché à partir d'un tel fichier ; déposer le fichier sur la bibliothèque fait de même. La prise contient le plan, prêt pour le rendu, donc elle peut être vérifiée ou modifiée d'abord.

| L’import contient | La prise arrive comme |
|---|---|
| Le fichier de prise seul | la prise avec son plan, prête à rendre ; une reprise reste une reprise, rend sa propre partition et est liée à son enregistrement dès qu’il est dans la bibliothèque |
| Le fichier de prise et son enregistrement | la reprise entière, liée à son enregistrement |
| Le fichier de prise et son audio | la prise déjà faite, prête à écouter |
| Les trois | la reprise entière, faite |

- Les deux moteurs peuvent en faire le rendu : la même partition et la même graine sur le même moteur donnent une prise très proche, sur l'autre moteur une différente.
- Un LoRA qu'elle nomme et qui n'est pas installé ici est signalé à l'import, pour que vous puissiez l'installer ou en choisir un autre avant le rendu.
- Une prise arrive dans le genre où elle a été enregistrée, avec tous ses réglages. Importez un zip enregistré avec son audio, son enregistrement ou les deux, ou choisissez le fichier de prise avec son enregistrement : l’enregistrement rejoint la bibliothèque (ou celui qui s’y trouve déjà est utilisé) et la prise y est liée ; avec son audio, la prise arrive terminée, prête à écouter. Une reprise importée sans son enregistrement rend sa propre partition, et est liée à son enregistrement dès qu’il est importé ou choisi pour elle dans l’éditeur.
- **Son harmonie vocale** vient aussi, par section des paroles (le deuxième refrain, par exemple), avec le niveau et la place de chaque voix. Importée sans son audio, l'harmonie est ajoutée au rendu de la prise. Importée avec, l'harmonie est dans cet audio : une nouvelle harmonie refait donc le rendu de la prise plutôt que de s'y superposer.

### Une image pour chaque prise {#a-picture-for-each-take}

Chaque nouvelle prise reçoit une image de la chanson.

- **Où elle s'affiche :** discrètement derrière la carte de la prise, en haut du panneau de la prise quand vous la choisissez, et derrière l'éditeur quand la prise y est ouverte.
- **Quand elle est faite :** dessinée sur ce PC, elle attend qu'aucune chanson ne soit en cours, donc elle ne retarde jamais un plan ni un rendu, et apparaît un peu après la fin de la chanson. Dessinée par un LLM externe, elle est faite pendant le rendu de la prise.
- **Comment elle est faite,** en deux étapes : le titre, le style et les premiers mots de la prise deviennent une **description** d'image, puis un modèle d'image la **dessine** sur du blanc, et le blanc est retiré, laissant l'image sur un fond transparent.
- **Une prise faite dans une autre** (Essayer plus, Variations, Checkpoints) montre l'image de la prise qui la contient plutôt que d'en avoir une à elle.
- Un modèle d'image ne dessine pas un vrai groupe ni une vraie personne, donc la description omet les noms ; et le lettrage propre à l'image reste discret, pour ne pas lutter avec celui de la carte.

#### Deux façons de dessiner : FLUX.2 klein sur ce PC, ou un LLM externe {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

Les images ont besoin de quelque chose qui sache dessiner. Il y en a deux, et vous pouvez avoir l’un, les deux ou aucun.

| | FLUX.2 klein, sur ce PC | Le modèle d’image de votre LLM externe |
|---|---|---|
| Ce que c’est | un petit modèle d’image qui tourne sur le moteur, à côté de YuE2 | le modèle d’image du fournisseur, comme celui de Gemini |
| Ce que ça coûte | rien ; environ 8 Go de disque | chaque image est une requête au fournisseur, qui peut être facturée |
| Ce qui quitte le PC | rien : la description est écrite par Gemma sur ce PC, ou faite à partir de la prise elle-même | le titre, le style et les premiers mots de la prise, et la description |
| Quand il tourne | sur le GPU dès qu’aucune chanson n’est en cours : après votre chanson, jamais dans ses pattes | à côté des rendus, pendant qu’ils tournent |
| Ce que vous configurez | une option d’installation | le LLM externe dans les Paramètres, avec un fournisseur qui propose un modèle d’image |

**Pour dessiner sur ce PC, installez FLUX.2 klein.**

- **Windows :** cochez **FLUX.2 [klein]** sur la page des composants de l’installateur. Il n’est pas coché
  à moins que vous ne le choisissiez. Une application installée retrouve la même page lors d’une mise à jour, ou relancez l’installateur
  depuis la page de version : la case est ensuite mémorisée, et une mise à jour ne le télécharge jamais deux fois. Ce
  sont trois fichiers, environ 8 Go en tout.
- **Mac :** répondez oui lorsque la fenêtre de configuration vous le demande, ou quittez Yeufonic et lancez `setup.sh --pictures`.
- **Linux :** choisissez **FLUX.2 klein 4B** pendant la configuration (ou lancez `yeufonic setup --picture-model 4b`).
- **Docker :** lancez `sh scripts/fetch-models.sh --pictures`, qui place les trois fichiers dans `models/`
  (`diffusion_models`, `text_encoders` et `vae`) et vérifie chacun, puis redémarrez l’application avec
  `docker compose restart app` pour qu’elle les trouve.

**Installer des modèles d’image optionnels manuellement (FLUX.2 klein 9B et FLUX 3 klein).** Yeufonic ne télécharge jamais automatiquement les modèles FLUX soumis à autorisation ou à une licence non commerciale ; téléchargez leurs fichiers une fois et placez-les dans votre dossier de modèles. Installez d’abord **FLUX.2 klein 4B** (ci-dessus) : les deux modèles partagent son VAE (`flux2-vae.safetensors`), et sous `yue2.cpp`, cette étape configure aussi le serveur d’images.

Emplacement du dossier de modèles (**ComfyUI** et **yue2.cpp** lisent exactement le même dossier sur chaque plateforme) :

| Plateforme | Dossier de modèles | Comment redémarrer Yeufonic après la copie |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (ou `<dossier d’installation>\engine\ComfyUI\models\`) | Clic droit sur l’icône Yeufonic dans la zone de notification → **Quitter**, puis relancez Yeufonic |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (ou `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Exécutez `yeufonic stop` puis `yeufonic start` (ou quittez et rouvrez depuis le menu d’applications) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Quittez Yeufonic (`⌘Q`) et rouvrez-le |
| **Docker** | `models/` dans votre dossier Yeufonic | Exécutez `docker compose restart app` |

Dans ce dossier de modèles, placez les modèles d’image dans `diffusion_models/` et les encodeurs de texte dans `text_encoders/` (créez le sous-dossier s’il n’existe pas encore). Conservez chaque nom de fichier **exactement tel qu’il a été téléchargé** : Yeufonic ne reconnaît chaque modèle que par ces noms exacts.

**FLUX.2 klein 9B, si vous avez la carte graphique pour.** klein existe dans une version plus grande, plus détaillée (notamment pour les mains et les visages), pensée pour les cartes disposant de plus de mémoire vidéo. Ses fichiers sont soumis à acceptation sur Hugging Face sous la **licence non commerciale** de Black Forest Labs.

- **Disque :** environ 18 Go pour la paire ComfyUI habituelle (modèle FP8 + encodeur FP8 ; 16 Go avec l’encodeur FP4), ou environ 14,4 Go avec yue2.cpp (modèle FP8 + encodeur GGUF Q4_K_M), en plus des fichiers du 4B. Nécessite le VAE du 4B (`vae/flux2-vae.safetensors`), installez donc d’abord le 4B.
- **Mémoire vidéo :** fonctionne sur une carte de 16 Go, mais occupe presque toute la mémoire pendant le dessin. Les images attendent qu’aucun morceau ne soit en cours de rendu ; avec moins de mémoire il reste utilisable mais plus lent, auquel cas le 4B est préférable.
- **Moteur :** ComfyUI et yue2.cpp (chacun utilise son propre encodeur de texte ci-dessous).

1. **Téléchargez le modèle dans `diffusion_models/` :** connectez-vous à Hugging Face, acceptez la licence sur [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) et téléchargez `flux-2-klein-9b-fp8.safetensors` (9,4 Go, pour NVIDIA sous ComfyUI ou yue2.cpp). Sur Mac, prenez `flux-2-klein-9b.safetensors` en pleine précision sur [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B).
2. **Téléchargez son encodeur de texte dans `text_encoders/` :**
   - **Avec ComfyUI :** depuis [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (sans connexion), téléchargez `qwen_3_8b_fp8mixed.safetensors` (8,7 Go, choix habituel NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 Go, plus compact) ou `qwen_3_8b.safetensors` (16,4 Go, pleine précision pour Mac).
   - **Avec yue2.cpp (Windows, Linux ou Docker) :** le serveur d’images ne peut pas lire les encodeurs FP8/FP4 de ComfyUI ; téléchargez plutôt `Qwen3-8B-Q4_K_M.gguf` (5,0 Go, recommandé) ou `Qwen3-8B-Q8_0.gguf` (8,7 Go) depuis [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF).
3. **Redémarrez Yeufonic et sélectionnez-le :** redémarrez Yeufonic selon le tableau ci-dessus, puis ouvrez **Paramètres → Images des prises : modèle** et choisissez *FLUX.2 klein 9B*. La note dans l’éditeur indiquera *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, pour le lettrage et les cartes de 12 Go ou plus.** FLUX 3 Image Klein de Black Forest Labs dessine à partir d’une description complète de la scène (comme celles rédigées par Gemma ou le LLM externe) et rend bien le texte, ce qui convient idéalement à **Titre du morceau sur l’image**. Ses poids sont sous **FLUX Kommunity License** (usage non commercial, et usage commercial des images générées en dessous du plafond de revenus de la licence ; lisez-la avant utilisation).

- **Disque :** environ 11 Go pour la paire int8 de ComfyUI, ou environ 8,7 Go pour la paire GGUF Q8_0 de yue2.cpp (moins avec des quantifications plus petites), en plus des fichiers du 4B. Nécessite le VAE du 4B (`vae/flux2-vae.safetensors`), installez donc d’abord le 4B.
- **Mémoire vidéo :** environ 11 Go sous ComfyUI, ou environ 7 à 10 Go sous yue2.cpp selon la taille du GGUF. Il effectue 16 étapes (contre 4 pour FLUX.2 klein), chaque image prend donc un peu plus de temps.
- **Moteur :** ComfyUI et yue2.cpp. ComfyUI lit les fichiers safetensors ci-dessous ; yue2.cpp lit des fichiers GGUF.

1. **Avec ComfyUI (Windows, Linux, Mac ou Docker) :**
   - Connectez-vous à Hugging Face et acceptez la licence sur [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Modèle dans `diffusion_models/` :** `flux3-image-klein-int8-convrot.safetensors` (5,8 Go, choix habituel NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 Go, pour RTX série 50) ou `flux3-image-klein-bf16.safetensors` (11,1 Go, pleine précision pour Mac).
   - **Encodeur de texte dans `text_encoders/` :** `qwen3vl_4b_int8_convrot.safetensors` (4,9 Go, pour NVIDIA) ou `qwen3vl_4b_bf16.safetensors` (8,9 Go, pour Mac).
2. **Avec yue2.cpp (Windows, Linux ou Docker) :** le serveur d’images ne peut pas lire le modèle int8 de ComfyUI ; téléchargez plutôt les fichiers GGUF librement accessibles . Vous pouvez aussi les télécharger automatiquement avec l’assistant Yeufonic (**Docker :** `sh scripts/fetch-models.sh --cpp --flux3` ; **Linux :** `yeufonic setup --engine yue2cpp --picture-model flux3` ; **Windows :** `setup.ps1 -InstallDir <dossier d’installation> -Engine yue2cpp -Flux3`) :
   - **Modèle dans `diffusion_models/` :** `flux3-image-klein-Q8_0.gguf` (6,2 Go, recommandé) depuis [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` et `Q4_0` fonctionnent aussi sur des cartes plus modestes).
   - **Encodeur de texte dans `text_encoders/` :** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 Go, recommandé) depuis [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 Go, ou `Qwen3-VL-4B-Instruct-*.gguf` depuis [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF) fonctionnent également). Si vous avez déjà `qwen3vl_4b_int8_convrot.safetensors` de ComfyUI (depuis FLUX 3 ou FIBO 2.0), le serveur peut aussi l’utiliser, même si le GGUF Q4 consomme moins de mémoire.
3. **Redémarrez Yeufonic et sélectionnez-le :** redémarrez Yeufonic selon le tableau ci-dessus, puis ouvrez **Paramètres → Images des prises : modèle** et choisissez *FLUX 3 klein*. La note dans l’éditeur indiquera *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, pour l’aspect d’une photographie et une carte de 16 Go.** FIBO 2.0 de Bria dessine au plus près d’une vraie
photographie des pochettes dont s’inspirent les images : des détails plus nets, une profondeur de champ naturelle, les
couleurs d’un film, et davantage de ce que demande la description. C’est une option d’installation facultative (non
cochée par défaut). **Sa licence est CC BY-NC 4.0 : usage non commercial uniquement.** La licence de FLUX 3 permet à
quelqu’un sous son plafond de revenus d’utiliser commercialement ce qu’il dessine ; avec FIBO, tout usage commercial, y
compris une pochette pour une chanson que vous vendez, demande un accord avec Bria. Lisez la licence avant de l’utiliser.

- **Pour l’installer :**
  - **Windows :** cochez **FIBO 2.0 (take pictures)** sur la page des composants de l’installateur (ou lancez `setup.ps1 -Fibo`).
  - **Linux :** choisissez **FIBO 2.0** lorsque `yeufonic setup` vous le demande (ou lancez `yeufonic setup --picture-model fibo2`).
  - **Mac :** répondez oui lorsque la configuration propose FIBO 2.0, ou lancez `setup.sh --fibo` (pleine précision BF16, ~28 Go, nécessite 32 Go+ de mémoire).
  - **Docker :** lancez `sh scripts/fetch-models.sh --fibo`, puis `docker compose restart app`.
- **Disque :** environ 15,6 Go sur NVIDIA (modèle, module turbo, encodeur de texte Qwen3-VL et VAE FLUX.2 — environ 10,4 Go si l’encodeur de FLUX 3 et le VAE du 4B sont déjà installés). Environ 28 Go en pleine précision sur un Mac.
- **Mémoire vidéo :** environ 12,5 Go pendant qu’il dessine, donc une carte de 16 Go. Une carte plus petite en déplace
  une partie ailleurs, ce qui est bien plus lent.
- **Temps :** avec le module turbo, à peu près autant que FLUX 3. Sans lui, FIBO dessine avec ses propres réglages,
  environ huit fois plus longtemps.
- **La pochette :** dessinée par FIBO, la bordure autour de la photographie n’a pas de fine ligne sombre, que FIBO
  dessinait en grosses barres et en cadre autour du titre.
- **Moteur :** seulement le moteur ComfyUI.

1. **Le modèle,** depuis [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), sans connexion, dans le dossier
   `diffusion_models` : `fibo2_dev_int8_convrot.safetensors` (8,4 Go, le choix habituel sur une carte NVIDIA) ou
   `fibo2_dev_bf16.safetensors` (16,5 Go, pleine précision, pour un Mac).
2. **Son module turbo,** depuis la même page, dans le dossier `loras` :
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 Go). Ce n’est pas un LoRA de style, et il n’est pas proposé comme tel.
3. **Son encodeur de texte,** si FLUX 3 n’est pas installé : `qwen3vl_4b_int8_convrot.safetensors` (4,9 Go) ou
   `qwen3vl_4b_bf16.safetensors` (8,9 Go, pour un Mac), depuis la même page, dans le dossier `text_encoders`.
4. **Laissez l’application les voir, et choisissez-le :** redémarrez Yeufonic (avec Docker, `docker compose restart app`), puis réglez
   **Images des prises : modèle** dans les Paramètres sur *FIBO 2.0*. La note de l’image dans l’éditeur dit *drawn by
   FIBO 2.0 on this PC*.

**Pour dessiner avec un LLM externe,** ouvrez les Paramètres et réglez **LLM pour écrire les paroles et les tags de style** sur le
[LLM externe](#external-llm), avec son **URL d’API**, sa **clé d’API** et son **modèle**, comme pour les paroles. Le fournisseur doit avoir un modèle
d’image : Gemini en a un (`gemini-3.1-flash-image` est utilisé sauf si vous en nommez un autre), et à un fournisseur compatible OpenAI
on demande `gpt-image-1`. L’application demande au fournisseur sa liste de modèles, en arrière-plan,
au démarrage, quand ces réglages changent et toutes les quelques heures, et n’y dessine qu’une fois que la liste
contient le modèle d’image.

Sans l’un ni l’autre, **Images des prises** dans les Paramètres indique **Pas d'images : l'arrière-plan par défaut**, avec une ligne expliquant comment en
avoir, et le choix d’en créer ne peut pas être sélectionné.
Configurez l’un ou l’autre et elles s’activent : des images sont alors créées pour les prises que vous faites à partir de ce moment.

#### Gérer les images dans les Paramètres {#managing-pictures-in-settings}

| Réglage | Effet |
|---|---|
| **Images des prises** | *En créer une pour chaque nouvelle prise* (par défaut quand quelque chose peut dessiner), ou *Seulement sur demande*, où une prise garde le fond par défaut jusqu’à ce que vous en créiez une depuis son carré ou le bouton Image de l’éditeur. Les réglages ci-dessous façonnent une image créée dans les deux cas. C’est *Pas d’images* tant que rien ici ne peut dessiner. |
| **Images des prises : dessinées par** | *Ce PC si klein est installé, sinon le LLM externe* (par défaut), *Ce PC (le modèle ci-dessous)* ou *Le modèle d’image du LLM externe*. Le klein qui dessine sur ce PC (FLUX.2 klein 4B ou 9B, ou FLUX 3 klein) se choisit sous **modèle**. FIBO 2.0 s’y choisit aussi. |
| **Images des prises : modèle** | *FLUX.2 klein 4B* (par défaut), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, ou *9B là où ses fichiers sont installés, sinon 4B*. Seulement pour les images dessinées sur ce PC. Le 9B et FLUX 3 ne sont jamais installés pour vous ; *FIBO 2.0* est une option d’installation (usage non commercial uniquement) : voir [FLUX.2 klein 9B et FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) plus haut. Si celui demandé n’est pas là, un autre dessine, et les Paramètres disent lequel. |
| **Images des prises : décrites par** | qui écrit le prompt d’image, à partir du titre de la prise, du style artistique ci-dessous, de son style et de ses paroles (jusqu’à 50 lignes). *Gemma local s’il est installé, sinon la prise elle-même* (par défaut), quel que soit celui qui dessine. *Gemma local* : écrit sur ce PC ; nécessite l’option Brouillons de paroles. *À partir de la prise elle-même* : pas de LLM ; une description faite à partir du titre, du style et des premiers mots de la prise, la plus rapide, et rien n’est envoyé. Ou le *LLM externe*, une requête par image ; quand il est injoignable, ou si vous passez aux LLM locaux pour la session, Gemma les écrit à la place s’il est installé. |
| **Images des prises : style artistique** | à quoi l’image doit ressembler, donné au LLM qui écrit le prompt d’image (grisé quand la prise se décrit elle-même). Par défaut un design abstrait et surréaliste à la manière des pochettes d’album des années 1970 et 1980, sans texte ni personnes. Lorsque vous saisissez un style artistique personnalisé, le brief Hipgnosis intégré et les consignes d’usure circulaire de vinyle sont omis afin que votre style guide toute l’image. Vidé, il revient à la valeur par défaut. |
| **Images des prises : votre propre prompt** | des mots pour le prompt d’image de chaque image, comme *salt marsh, overcast*, jusqu’à 512 caractères. Vide (par défaut) : aucun. |
| **Images des prises : utilisation de votre prompt** | la manière dont **votre propre prompt** est utilisé : *Combiné* (par défaut, placé devant le prompt du LLM) ou *Dessiner directement* (envoyé tel quel au modèle d’image, en ignorant le LLM, le style artistique et l’usure). |
| **Images des prises : titre de la chanson sur l'image** | *Non* (par défaut) ou *Oui* : le titre de la chanson est écrit en gras sur la pochette, en capitales ou en minuscules, tel que vous l’avez écrit, même quand c’est le nom d’un artiste (l’image elle-même est toujours décrite sans lui). La plupart du temps, l’image est encadrée par un mince filet sombre dans une bordure blanc cassé, comme sur beaucoup de pochettes des années 1970, avec le titre centré dans une bande plus large en haut ou en bas. Environ une sur cinq n’a pas de bordure : le titre se place sur l’image, dans un coin ou centré en haut ou en bas, dans une couleur sourde tirée de l’image, et on demande au LLM de garder cette partie de l’image dégagée pour lui. Tout cela est tiré au hasard pour chaque image. FLUX.2 klein peut l’écrire imparfaitement. Seulement quand un LLM écrit le prompt d’image. |
| **Images des prises : modèle d'image** | lequel des modèles du fournisseur dessine. Seulement pour les images dessinées par le LLM externe (choisissez-le sous **Dessinée par** ; grisé sinon), et vide pour le modèle habituel du fournisseur, ce qui est presque toujours ce que vous voulez. |

Donc avec FLUX.2 klein installé et les réglages tels qu’ils arrivent, les images sont faites entièrement sur ce PC, même
quand le LLM externe écrit vos paroles : Gemma écrit chaque prompt d’image là où les Brouillons de paroles sont installés, et
sans lui la description est faite à partir de la prise elle-même, sans LLM, ce qui ne prend pas de temps. Choisissez *Le modèle d’image du
LLM externe* pour que le fournisseur les dessine à la place, ou réglez **décrite par** sur *À partir de la prise elle-même* pour les
images les plus rapides, ou sur *LLM externe* (une requête par image).

#### L’image d’une prise dans l’éditeur {#a-take-s-picture-in-the-editor}

L'icône **Image** dans la rangée du haut de la fenêtre de l'éditeur, à côté des autres boutons de la prise, montre l'image avec deux choix :

- **Faire une nouvelle image** la refait en arrière-plan.
  - **Faire une nouvelle image avec un nouveau prompt**, à côté ici, sous l’image entière, dans le menu d’image du visualiseur et sur une carte sans image, est réglé par défaut sur **Dessiner ce prompt directement** (envoyé tel quel au modèle d’image, en ignorant le LLM, le style artistique et le prompt des paramètres), avec une option pour choisir **Utiliser comme style artistique** à la place (utilisé à la place de *Images des prises : style artistique* dans les Paramètres pour cette image seulement, sans modifier les Paramètres).
- **Utiliser l'arrière-plan par défaut** la retire pour de bon : aucune image n'est plus faite pour cette prise, sauf si vous en demandez une. L’image qu’elle avait reste parmi les pochettes précédentes de la prise, pour pouvoir la récupérer.

Cliquez sur l'image pour la voir entière, aussi grande que la fenêtre le permet ; un clic n'importe où ou Échap la range et laisse l'éditeur tel qu'il était. L'image entière a les deux mêmes choix dessous : choisissez-y **Faire une nouvelle image** et l'image reste affichée pendant que la nouvelle se fait, avec ce qui se passe entre les boutons, puis passe à la nouvelle quand elle est prête.

Sur la carte d'une prise, le carré en haut à gauche montre l'image quand vous le pointez. Une prise sans image y propose plutôt **Faire une nouvelle image**, là où ce PC peut faire des images.

#### Le studio artwork {#the-artwork-studio}

Le studio artwork façonne l’image d’une prise : ce à partir de quoi elle est dessinée, le texte posé dessus, qui la dessine, et les images précédentes de la prise. Ouvrez-le avec **A** sur une prise choisie, **Studio artwork (A)** dans le menu Image de l’éditeur, ou **Affiner (A)** sous l’image d’une carte. **A**, Échap, × ou un clic à côté le ferme. Si vous avez mis du texte sur la pochette sans l’enregistrer, il demande d’abord. Échap dans une zone de texte ne fait que quitter la zone.

L’image occupe le milieu de la fenêtre. Cliquez dessus pour la voir en entier ; tant que du texte dessus n’est pas enregistré, la vue complète la montre comme le studio. Le badge à côté du nom de la prise dit où en est la pochette : **Prêt** telle qu’elle a été faite ou importée, **Modifiée** avec du texte enregistré, **Héritée** de la prise qui la contient, **Par défaut** pour l’arrière-plan par défaut, **Vide** s’il n’y en a pas encore. En haut, **Importer** fait d’un fichier image la pochette, **Télécharger** enregistre la pochette telle que vous la voyez en PNG, et **Arrière-plan par défaut** retire l’image de la prise.

L’onglet **Prompt** dit à partir de quoi l’image est dessinée, de deux façons :

- **Guidé** construit le prompt pour vous :
  - **Style Hipgnosis par défaut** dessine dans le style pochette de disque de l’app, ou dans le vôtre si les Paramètres en ont un (l’onglet montre lequel). Désactivez-le pour saisir **Votre style artistique**, ou laissez-le vide et l’image suit seulement la chanson.
  - **Laisser le titre inspirer l'image**, **Inclure le style de la chanson** et **Inclure les paroles** choisissent ce dont la description est faite.
  - **Indications visuelles supplémentaires** ajoute vos propres détails : une palette, un angle de caméra, des objets.
  - **Rédiger le prompt pour le relire et le modifier** écrit le prompt sans le dessiner et le passe en Direct, pour le changer avant de dessiner.
- **Direct** envoie votre prompt au modèle d’image tel quel. **Rédiger depuis la prise** en écrit un pour commencer, **Charger le dernier** reprend le prompt de l’image actuelle, et **Vider** vide la zone. Chacun peut être annulé.

Sous les deux, **Lettré par le modèle d'image** demande au modèle de dessiner un titre dans l’image, à l’endroit et avec les mots que vous choisissez. Le modèle dessine les lettres, elles peuvent donc sortir mal orthographiées : pour des mots exacts, utilisez l’onglet Texte. **Usure de pochette** donne à l’image l’aspect d’une pochette de disque usée. Guidé a aussi **Auto**, usée quand la chanson sonne comme un vieux disque ; Direct n’a que Désactivé et Activé, puisque votre prompt est utilisé tel quel.

L’onglet **Texte** pose du texte sur l’image sans la redessiner. Ses onglets portent le **Titre** et la ligne **Artiste**, et **+** ajoute d’autres lignes ; donnez à chacune police, taille, espacement, couleur, ombre, contour et fond. Les **Mises en page rapides** placent les deux lignes pour vous (Classique, Bandeau de pochette, Minimal ; Vider retire le texte), chacune peut être annulée, et une mise en page que vous retrouvez est telle que vous l’aviez laissée. Une ligne Titre ou Artiste vide propose le titre de la prise ou le dernier artiste saisi ; cliquez dedans pour le reprendre, puis modifiez-le à votre guise. Faites glisser le texte sur l’image, ou choisissez l’un des neuf points d’ancrage. **Bord de pochette** encadre l’image dans une pochette blanc cassé des années 70 ou un cadre de galerie sombre. Au-dessus de l’image, **Avec texte** et **Image sans texte** basculent entre les deux. Chaque changement passe sur la pochette dès que vous le faites ; l’image sans texte et la mise en page sont gardées, pour que le texte puisse être changé à nouveau ou retiré avec **Revenir à l'image sans texte**. Sur une prise sans image, le texte est gardé comme mise en page et va sur l'image dès qu'elle est créée ou importée. Sous **Image sans texte**, **Télécharger** enregistre l'image sans son texte. **Utiliser sur d’autres prises…** met ce texte sur les autres prises de l'espace que tu coches, chacune avec son propre titre. Les prises laissées décochées perdent leur texte, après confirmation ; **Tous** et **Aucun** cochent ou décochent tout.

Une nouvelle image reçoit le texte que vous aviez dans le studio ; effacez-le dans l’onglet Texte pour garder l’image sans texte.

L’onglet **Modèle** choisit qui écrit le prompt et qui dessine, pour cette image : **Rédacteur de prompt (LLM)**, **Générateur d'images**, le modèle de dessin local ou le modèle d’image externe, et une **Seed**. Une seed saisie sert pour chaque image jusqu’à ce que vous la vidiez : le même prompt donne alors la même image, ce que rappelle la ligne sous **Générer l'artwork**. **Dernière** remet la seed de l’image actuelle. **Rogner la bordure blanche unie** retire les marges blanches uniformes d’un détourage. **En faire le réglage par défaut pour chaque prise** enregistre le rédacteur de prompt, le générateur d’images et les modèles dans les Paramètres.

**Générer l'artwork** dessine une nouvelle image avec tout cela. Quand rien ne peut dessiner, la ligne en dessous dit pourquoi.

**Pochettes précédentes**, en bas, garde les images précédentes de la prise, la plus récente d’abord. Pointez-en une pour la voir en plus grand, et cliquez dessus pour en refaire la pochette : celle qu’elle remplace rejoint les autres, avec son texte enregistré toujours modifiable. Le × en retire une, avec quelques secondes pour annuler. Jusqu’à douze sont gardées ; au-delà, la plus ancienne s’en va. Une nouvelle image, un import, une pochette restaurée et **Arrière-plan par défaut** gardent tous ici la pochette qu’ils remplacent.

### Comparer des prises {#comparing-takes}

Cochez de deux à six prises et appuyez sur **Comparer** (il apparaît à côté de Tout sélectionner dès que deux sont cochées, et attend les prises encore en rendu). Les prises s'empilent dans une fenêtre sur une position partagée :

- Appuyez sur **1** à **6**, ou cliquez sur l'une, pour changer : elle reprend au même moment de la chanson, en lecture ou en pause.
- **Espace** lance et met en pause, et les flèches avancent de 5 secondes.
- L'étoile marque celle que vous préférez.
- **Égaliser le volume** baisse les prises plus fortes au niveau de la plus faible, car une prise plus forte a tendance à sembler meilleure.
- **Masquer les noms** mélange les prises et les appelle Prise A, B, C pour une écoute à l'aveugle.
- Chaque prise est chargée entièrement avant que **Lire** soit prêt, si bien qu'un changement est instantané, sans blanc.

### Le lecteur {#the-player}

La barre de lecture reste visible en bas de l’écran dans la bibliothèque, les playlists, l’éditeur et Jam : ouvrir ou fermer l’éditeur ou Jam n’interrompt jamais la lecture. Cliquez ou faites glisser sur la forme d’onde pour vous déplacer. Précédent et suivant parcourent les cartes dans l’ordre affiché (ou les passes de l’historique lorsque Jam est ouvert).

**Lire pendant le rendu.** Une nouvelle chanson, ou une passe Jam, commence à jouer pendant que le reste est encore en cours de création : vous pouvez arrêter celle qui ne vous plaît pas sans attendre la fin. Si autre chose est en cours de lecture, la lecture continue, et la nouvelle chanson attend avec **Lire** sur sa carte. Vous pouvez vous déplacer dans la partie déjà faite, et sa durée est une estimation (~) tant qu'elle n'est pas terminée. Vous pouvez désactiver cette option dans les **Paramètres**, sous **Audio, prises et stems**. Une voix enregistrée et l’harmonie vocale sont ajoutées à la fin : vous les entendez une fois la chanson terminée.

**Aller à la lecture en cours.** Cliquer sur le titre en bas à gauche vous emmène toujours directement vers la prise en cours dans son espace (en fermant l’éditeur ou Jam s’ils sont ouverts) — ou rouvre la page Jam où la passe a été créée. Pendant la lecture, ce lien pulse doucement pour indiquer qu’il est cliquable.

**Boucler un passage.** Appuyez sur **A–B** au début d'un passage, un refrain par exemple, puis à sa fin : le passage est grisé sur la forme d'onde et tourne en boucle. Un nouvel appui sur **A–B** le libère. Une autre prise commence sans passage défini.

**C, J et A.** Dès qu’une prise est choisie, **C**, **J** et **A** apparaissent en bas à gauche à côté de **?**, **M** et **V** : **C** active ou désactive un clic woodblock en direct calé sur le battement pendant la lecture (suivant le rythme réel de l’audio sur le CPU, avec **Volume de la piste de clic** de 20 % à 200 % dans Paramètres sous Audio, prises et stems), **J** ouvre la prise dans Jam et **A** dans son studio d’illustration, comme les touches. **C** s’allume tant que le clic est actif, **J** quand la prise a des passes Jam, **A** quand elle a une image.

**Le son du clic.** Tous les clics sonnent pareil. **Accents de la piste de clic**, dans le même groupe de Réglages, donne au premier temps de chaque mesure un clic plus aigu ; les mesures sont trouvées sans connaître la signature rythmique, elles peuvent donc tomber au mauvais endroit. **Clics par temps** réglé sur deux ajoute un clic à mi-chemin entre chaque paire de temps, pour une chanson lente ou une pulsation détectée à demi-vitesse. Les deux s’appliquent aussi à une piste de clic enregistrée.

**Fondu de fin.** Quand une prise s’arrête net, appuyez sur le bouton de fondu tout à droite du lecteur : la prise s’estompe sur ses dernières secondes, sur la durée réglée dans Réglages → Audio, prises et stems (**Durée du fondu de fin**). Une petite fenêtre s’ouvre pour changer la durée, ou décochez **Fondu de fin** pour l’enlever. Chaque prise garde le sien. Rien n’est écrit dans l’audio de la prise : vous entendez le fondu à la lecture, et un fichier enregistré en FLAC, WAV, MP3, vidéo ou pour une STAN l’a.

| Touche | Effet |
|---|---|
| Espace | lecture ou pause |
| Gauche, Droite | reculer ou avancer de cinq secondes |
| Maj+Gauche, Maj+Droite | la prise précédente ou suivante ; dans la vue Playlists, la chanson précédente ou suivante de la playlist |
| Haut, Bas | volume |

Les touches multimédia du système fonctionnent aussi. Les touches propres à la prise sont dans [Raccourcis clavier](#hot-keys).

### Le visualiseur audio et les paroles synchronisées {#the-audio-visualizer-and-synced-lyrics}

Appuyez sur **Visualiseur** dans la barre de transport (ou sur **V**) pour lancer la scène plein écran du visualiseur.

La scène affiche des visualisations audio en temps réel synchronisées avec la lecture :

- **Modes du visualiseur :** choisissez parmi douze visualiseurs dans la barre du haut :
  - *Yeufonic :* le logo lui-même, qui respire — la tuile brille avec les basses et s’étend sur le temps, chaque branche de la fourche est un vumètre avec sa moitié du spectre, et le point vert s’embrase sur le temps.
  - *Ruban d’onde :* deux rubans harmoniques flottants qui réagissent au son.
  - *Aurore boréale :* des rideaux ondulants d’aurore boréale éthérée qui réagissent aux médiums et aux aigus.
  - *Nébuleuse cosmique :* un champ d’étoiles et une nébuleuse de particules interstellaires tourbillonnante qui pulse au rythme.
  - *Kaléidoscope :* des symétries géométriques radiales qui pulsent avec le tempo.
  - *Grille néon :* un plan filaire synthwave rétrofuturiste en perspective qui ondule avec les lignes de basse.
  - *Distorsion liquide :* une surface fluide déformée par des ondes harmoniques.
  - *Essaim de particules :* des amas de particules gravitationnels qui se dispersent sur les frappes de percussion.
  - *Barres de spectre hi-fi :* un analyseur de spectre multibande avec des crêtes flottantes qui retombent.
  - *Pochette :* l’image de la prise, en grand, avec son titre en dessous, sur une copie floue d’elle-même qui bouge avec la musique. Une prise sans image montre la scène Yeufonic jusqu’à ce qu’une soit créée.
  - *Vidéo :* le [clip vidéo](#music-videos) de la prise, quand elle en a un. Une barre en dessous montre où il en est ; cliquez dessus pour y sauter.
  - *Aucun :* l’image de la prise seule, immobile, sur un fond sombre, ou le symbole Yeufonic si elle n’en a pas. Rien ne bouge : pour un ordinateur que les autres scènes mettent à la peine.
- **Derrière les scènes :** les scènes Pochette, Yeufonic, Mandala, Grille, Liquide et Barres se jouent sur l’image de la prise, qui bouge doucement avec la musique, quand la prise en a une. Quelque chose peut aussi bouger par-dessus, dans les couleurs de l’image : *Souffle* (l’image seule), des *Rayons de lumière* qui tournent depuis le centre, des *Ondulations* lancées sur le temps, une *Couleur dérivante*, de la *Profondeur* (d’autres copies de l’image qui tournent l’une contre l’autre) ou un *Halo spectral*. Chaque scène commence avec le sien (couleur dérivante derrière Pochette, le halo derrière Mandala, les rayons derrière Grille, les ondulations derrière Liquide, l’image seule derrière Yeufonic et Barres) ; appuyez sur **B** pour les parcourir, et la scène retient votre choix.
- **La forme d’onde :** sous les scènes Yeufonic et Pochette, la forme d’onde de la prise montre où en est la chanson ; cliquez dessus pour y sauter.
- **Pochette d’album et dynamique du vinyle :** affiche la pochette de la prise façon Hipgnosis dans une pochette 3D interactive qui s’incline et tourne avec le pointeur. Un disque vinyle réaliste tourne à 33⅓ tours et sort de la pochette sur les coups de basse, avec un reflet holographique et des anneaux d’onde de choc qui réagissent au rythme. Changez de mode avec le bouton **Pochette** : *Pochette*, *Aura* (fond flouté) ou *Désactivé*.
- **Une nouvelle image :** cliquer sur le bouton image en haut à droite, dans chaque scène, ouvre un menu proposant les trois mêmes choix que la vue complète (**Faire une nouvelle image**, **Faire une nouvelle image avec un nouveau prompt** et **Utiliser l'arrière-plan par défaut**). Il affiche l’état en direct pendant la génération, pulse jusqu’à ce que la nouvelle image prenne le relais, fonctionne en plein écran et efface immédiatement la pochette lorsqu’elle est réinitialisée à l’arrière-plan par défaut.
- **Affichage des paroles :** appuyez sur **Shift+L** ou cliquez sur **Paroles** pour afficher ou masquer le panneau de paroles indépendant et défilant. Faites-le glisser par la barre du haut pour le déplacer ; il reste où vous le posez, et un double-clic sur la barre le remet en place.
- **Ruban du mini-lecteur :** tant que le visualiseur plein écran est fermé, un mini-visualiseur à double onde réactif joue dans la barre de transport du bas. Il s’active ou se désactive dans **Paramètres → Apparence**.
- **Rack de mastering dans le visualiseur :** appuyez sur **M** à tout moment dans le visualiseur pour ouvrir ou fermer le rack de mastering au-dessus de la scène ; appuyer sur **Échap** ferme le rack avant de fermer le visualiseur.
- **Visualiseur Karaoké et panneau de paroles synchronisées :** choisissez **Karaoké** dans la barre supérieure pour un affichage sur 3 lignes avec fondu doux d’entrée et de sortie sur la ligne active, barre de progression et décompte à 4 points. Fonctionne sur les pistes karaoké comme sur les chansons et reprises chantées. Cliquez sur **Synchroniser avec l’audio** dans la barre en haut à droite (ou dans la barre **Paroles** de la page **Modifier**) pour aligner de force les paroles directement sur la forme d’onde vocale dans plus de 1 130 langues (avec demande de confirmation avant de télécharger le modèle MMS-FA de 1,2 Go s’il n’est pas encore installé) ; si une prise dispose de paroles et d’une partition sans minutage synchronisé, un bouton **Associer les paroles** sur place les aligne en arrière-plan. Lorsqu’une voix guide existe (prise karaoké promue depuis des stems, écoute d’un stem `instruments` ou voix source d’une reprise karaoké), un bouton **Voix guide** apparaît dans la barre en haut à droite avec un fader de balance façon console de mixage au survol (33 % par défaut, double-clic pour réinitialiser) afin de doser la voix d’origine comme repère pour chanter. Dans les autres scènes, le panneau flottant **Paroles** surligne et suit aussi le chant automatiquement.

### Playlists et favoris {#playlists-liked-songs}

Cliquez sur **Playlists** dans la barre du haut pour passer à la vue Playlists.

- **Disposition en deux colonnes :** la colonne de gauche liste vos playlists à côté des playlists système épinglées, **Coups de cœur** et, une fois les clips vidéo configurés, **Vidéos**, avec le nombre total de chansons. La colonne principale montre l’en-tête de la playlist active (pochette haute résolution, titre, description, nombre total de chansons et durée) et la liste des pistes.
- **Synchronisation automatique des favoris :** toute prise étoilée dans la bibliothèque, dans n’importe quel espace, apparaît automatiquement dans la playlist des favoris. Retirer l’étoile la retire de cette playlist.
- **Vidéos :** toute prise qui a un [clip vidéo](#music-videos) se trouve dans la playlist **Vidéos**, qui joue les vidéos elles-mêmes. Faites glisser le bord de l’image pour l’agrandir ou la réduire, et appuyez sur **V** pour continuer dans le visualiseur au même moment.
- **Ajouter à une playlist :** appuyez sur **P** ou cliquez sur l’icône **Playlist** d’une carte pour ouvrir le sélecteur de playlists, cocher ou décocher l’appartenance aux playlists, ou en créer une nouvelle. **Échap** ferme le sélecteur.
- **Tri et recherche interactifs :** cliquez sur un en-tête de colonne (**Titre**, **Durée** ou **Ajout**) pour trier avec indicateur de sens et inverser l’ordre d’un clic, et filtrez les pistes avec la zone de recherche à côté de **Aléatoire**.
- **Aller à l’espace dans la bibliothèque :** cliquez sur le titre d’une chanson dans la liste des pistes pour passer aussitôt à la vue Bibliothèque, ouvrir l’espace où vit cette prise et mettre sa carte en évidence.
- **Raccourcis dans les playlists :** les raccourcis propres aux prises sont ignorés dans la vue Playlists pour éviter des modifications involontaires, sauf **M** (rack de mastering), qui agit sur la piste en lecture ou chargée, en plus des commandes de transport habituelles (**Espace**, flèches, **?** et **L**).
- **Lecture continue et aléatoire :** cliquez sur **Lire** dans l’en-tête de la playlist pour écouter depuis la piste 1, ou sur **Aléatoire** pour un ordre aléatoire. La lecture passe automatiquement à la piste suivante de la playlist à la fin de chaque chanson.

### Fenêtres de bureau {#desktop-windows}

Chaque éditeur, studio et boîte de dialogue utilitaire (Éditeur, Éditeur de partition, Jam, Studio artwork, Affiner, Enregistreur, Rack de mastering, Custom Theme Builder, Journaux système, Paramètres, Stockage, et plus encore) se comporte comme une fenêtre de bureau flottante au-dessus de la barre de lecture persistante :

- **Déplacer et redimensionner :** faites glisser n’importe quelle fenêtre par sa barre de titre supérieure mise en évidence, ou redimensionnez-la depuis l’un des huit bords et coins. Les espaces de travail à plusieurs colonnes se réorganisent automatiquement lorsqu’ils sont rétrécis.
- **Ancrer et agrandir :** faites glisser une fenêtre vers le bord gauche ou droit de l’écran pour l’ancrer à demi-largeur, faites-la glisser vers le bord supérieur (ou double-cliquez sur sa barre de titre) pour l’agrandir au-dessus du lecteur, et éloignez une fenêtre agrandie ou ancrée pour restaurer sa taille précédente.
- **Commandes de fenêtre uniformes :** chaque fenêtre dispose de trois boutons ronds dans son coin supérieur droit : **Réduire** (`-` ambre), **Agrandir / Restaurer** (`□` vert) et **Fermer** (`×` rouge). Dès qu’une fenêtre a été déplacée ou redimensionnée, une petite icône **Réinitialiser** apparaît à côté d’eux pour rétablir sa disposition par défaut ; les positions et tailles sont mémorisées automatiquement dans le stockage du navigateur.
- **Navigation entre plusieurs fenêtres :** plusieurs fenêtres (comme **Affiner** et le **Rack de mastering**, ou l’**Éditeur** et l’**Éditeur de partition**) peuvent rester ouvertes ensemble. Cliquer n’importe où dans une fenêtre la met au premier plan, et une barre de basculement de fenêtres alignée à gauche apparaît juste au-dessus du lecteur dès que deux fenêtres ou plus sont ouvertes ou qu’une fenêtre est réduite (cliquez sur un onglet en arrière-plan ou réduit pour le mettre au premier plan, ou cliquez sur l’onglet actif pour le réduire). Appuyer sur **M**, **R**, **J**, **A** ou **L** (ou cliquer sur le bouton correspondant de la barre de lecture) met d’abord au premier plan une fenêtre déjà ouverte en arrière-plan, puis la ferme lors d’un nouvel appui lorsqu’elle est au premier plan.

### Raccourcis clavier {#hot-keys}

Sur la page principale, des touches seules agissent sur la **prise choisie** : celle du panneau de gauche. Cliquez sur sa carte pour
la choisir. Chaque touche fait ce que fait son bouton, donc une touche qui supprimerait demande d’abord, et une prise
qui ne peut pas faire ce que demande une touche (Variations sur une prise sans partition, par exemple) laisse une ligne dans la barre
d’état qui dit pourquoi.

| Touche | Effet |
|---|---|
| Espace | lecture ou pause |
| Gauche, Droite | reculer ou avancer de cinq secondes |
| Maj+Gauche, Maj+Droite | la prise précédente ou suivante ; dans la vue Playlists, la chanson précédente ou suivante de la playlist |
| Haut, Bas | volume |
| M | ouvrir le rack de mastering de la prise (fonctionne dans la bibliothèque, les playlists, l’éditeur, Jam et le visualiseur) ; à nouveau pour le fermer |
| E | ouvrir la prise dans l’éditeur |
| J | ouvrir la prise dans Jam |
| R | ouvrir la prise dans Affiner (met Affiner au premier plan s’il est ouvert derrière une autre fenêtre, ou le ferme s’il est au premier plan) |
| A | ouvrir le studio artwork de la prise ; à nouveau pour le fermer |
| I | les détails de la prise : tout ce avec quoi elle a été faite, en mots, avec **Copier** |
| N | normaliser la prise, ou annuler si elle est normalisée |
| V | ouvrir ou fermer le visualiseur |
| Shift+V | Variations |
| T | Essayer encore |
| S | mettre ou retirer l’étoile de la prise |
| P | ajouter la prise à une playlist |
| D | supprimer la prise, après confirmation, comme sa corbeille |
| L | les journaux ; encore pour les fermer |
| Shift+L | les paroles dans le visualiseur |
| B | dans le visualiseur, ce qui bouge derrière une scène sur l’image de la prise |
| F | basculer en plein écran |
| ? | afficher ou masquer les raccourcis ; à nouveau pour fermer |
| Échap | fermer la fenêtre au premier plan : le rack de mastering (y compris par-dessus le visualiseur ou l’éditeur), le visualiseur, les journaux, puis l’éditeur ou toute autre fenêtre |

Les touches de lettres ne font rien pendant que vous tapez dans une zone, quand une fenêtre est ouverte au premier plan, ou avec Ctrl,
Alt ou la touche Windows ou Commande enfoncée, pour que les raccourcis du navigateur (Ctrl+L, Ctrl+S et les autres)
fonctionnent toujours. L’infobulle d’un bouton nomme sa touche, comme dans **Variations (Shift+V)**. Appuyez sur **?** à tout moment pour afficher la liste des raccourcis.

L’éditeur et Jam partagent le lecteur inférieur persistant : **Espace**, les flèches, **M** (Rack de mastering, qui fonctionne aussi dans le visualiseur), **F** (plein écran), **V** (visualiseur), **L** (journaux) et **?** (raccourcis) y fonctionnent (y compris avec le rack de mastering ouvert), tandis que les autres raccourcis propres aux prises restent réservés à la page principale et la saisie dans un champ n’est jamais perturbée. Dans Jam, **Maj+Gauche / Maj+Droite** parcourt les passes de l’historique. Avec **Sync** activé, **0** et **1-9** vont au Seed et aux passes #1-#9, **Maj+0-9** aux passes #10-#19. Le piano roll a ses propres touches : voir [Le piano roll](#the-piano-roll).

---

## Paramètres {#settings}

Appuyez sur **Yeufonic** en haut à gauche. Les paramètres sont stockés sur le serveur, ils vous suivent donc dans n’importe quel
navigateur et survivent à une reconstruction : le format audio de sortie des stems et de l’enregistrement d’une prise, le
modèle de séparation, l’endroit où les stems sont écrits, si les checkpoints d’entraînement sont gardés, et la manière dont
on vérifie qu’un instrumental ne chante pas.

### Stockage {#storage}

**Paramètres → Stockage** montre où part l’espace disque de Yeufonic et vous permet d’en récupérer. Entraîner un
corpus laisse beaucoup de fichiers dont on n’a plus besoin : des copies faites pour le moteur pendant l’analyse des chansons,
le jeu d’entraînement (chaque chanson réécrite en FLAC sans perte, plus grand que l’original), et les checkpoints
enregistrés en chemin. La fenêtre liste chacun avec sa taille, **ce que c’est** et **ce que coûte sa
suppression**, et ne retire que ce que vous cochez, après une dernière confirmation. **Cocher ceux qui ne coûtent rien** coche
les copies qui sont simplement refaites au besoin.

Les chansons analysées désormais gardent leur voix séparée en FLAC, le même audio dans environ la moitié de la place. La
fenêtre peut **convertir les voix WAV que vous avez déjà** : chacune est convertie, vérifiée pour se décoder exactement en le même
audio, et seulement ensuite le WAV est retiré. Cela tourne en arrière-plan et peut être arrêté.

Les checkpoints d’entraînement méritent un second regard avant de partir : chacun est une entrée de la liste des LoRA de style que vous
pouvez choisir pour de nouvelles prises, donc retirer les checkpoints d’un corpus retire ces entrées de la liste pour de bon. Son
LoRA fini reste et continue de fonctionner. Le jeu d’entraînement d’un corpus est différent : le retirer laisse le LoRA et ses
checkpoints dans la liste, et seul un nouvel entraînement de ce corpus en a besoin.

**Clips vidéo** liste chaque vidéo de chaque prise, les plus grosses d’abord, avec la taille de la vidéo et de ses plans. Cochez celles que vous voulez, ou cliquez sur **Cocher celles qui ne sont pas utilisées**, puis sur **Supprimer les vidéos**, ou sur **Supprimer leurs plans** pour garder les vidéos elles-mêmes. Une vidéo se lit toujours sans ses plans, mais ils ne peuvent plus être changés un par un. Une vidéo terminée n’est supprimée que si vous la supprimez. La liste au-dessus propose les plans de toutes les vidéos terminées d’un coup, ce que les vidéos inachevées ont laissé, et les images dessinées pour des scènes qu’aucune prise n’utilise plus.

Vos prises, chansons, LoRA finis et modèles ne sont jamais proposés à la suppression. Les moitiés voix et accompagnement d’avant le mix conservées pour les prises avec voix enregistrée (utilisées par le bus Chant du rack de mastering) peuvent être récupérées ici sans affecter vos prises enregistrées ni vos exports avec harmonie vocale. Tout ce qui appartient à un corpus en cours
d’entraînement, d’export ou d’analyse est grisé et ne peut pas être touché avant la fin.

En dessous, **Ranger automatiquement** choisit ce que Yeufonic retire pour vous : les copies de travail de chaque chanson
une fois son analyse terminée (activé par défaut), le jeu d’entraînement une fois qu’un LoRA est entraîné (désactivé par défaut ; le corpus
a alors besoin d’un nouvel **Export** avant de pouvoir s’entraîner à nouveau), et les checkpoints d’entraînement (gardés par défaut).

Les images et le cache de construction de Docker sont hors de Yeufonic et ne sont pas couverts ici ; `docker system df` les montre.

### Le modèle YuE2 {#the-yue2-model}

YuE2 existe en deux tailles, et une installation en a une : **pleine qualité**, que nous recommandons, ou **faible
mémoire**, une copie plus petite pour les cartes graphiques avec peu de mémoire vidéo. **À propos**, dans le même menu,
dit laquelle vous avez. Elle se choisit à l’installation de Yeufonic, pas ici :

- **Sous Windows**, relancez l’installateur. Sa page de composants propose les deux tailles et marque celles
  déjà téléchargées. Changer télécharge l’autre la première fois et garde les deux, donc revenir en arrière
  ne télécharge rien.
- **Avec Docker**, `sh scripts/fetch-models.sh` récupère la pleine qualité et
  `sh scripts/fetch-models.sh --int8` celle à faible mémoire. Avec les deux fichiers dans `models/checkpoints`,
  l’application utilise la pleine qualité sauf si `YUE2_CHECKPOINT=int8` est défini dans `.env`.
- **Sous Linux (natif, sans Docker)**, relancez `yeufonic setup` (ou `yeufonic setup --int8` / `--bf16`, ou `--cpp-model bf16` avec yue2.cpp).

Essayez la faible mémoire si les rendus sont très lents ou si le moteur manque de mémoire GPU. Entraîner un LoRA fonctionne
avec les deux tailles. Le réglage **Entraînement avec le modèle à faible mémoire (int8)** choisit laquelle : désactivé, l’entraînement utilise
le modèle pleine qualité ; activé, il utilise le modèle avec lequel l’application fait ses rendus. Il est activé au départ quand seul le modèle à faible mémoire
est installé. Le README sur GitHub a une section, *Choosing a model size*, sur ce qu’on peut attendre de chacun.

Yeufonic peut aussi faire tourner le moteur **yue2.cpp** au lieu de ComfyUI, pour les cartes graphiques avec moins de mémoire,
choisi à la mise en place : sur la page des composants de l’installateur Windows, ou avec Docker par
`sh scripts/fetch-models.sh --cpp`. **À propos** dit quel moteur tourne, et la carte d’une prise quel moteur en a fait le rendu. Il crée chansons, reprises et
instrumentaux et transcrit les enregistrements, avec vos LoRA de style ; Gemma peut rédiger des paroles et décrire des images
à côté (avec Docker, `--gemma`), et FLUX.2 klein les dessiner (`--pictures`). L’entraînement a besoin du moteur
ComfyUI : avec yue2.cpp, Corpus et entraînement ne sont pas proposés. La page
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) sur GitHub a la
liste complète, et comment changer.

**Rechercher une nouvelle version** est la seule chose ici qui utilise Internet de sa propre initiative : toutes
les quatre heures, l’application demande à yeufonic.com si une version plus récente est sortie, et le signale par une pastille à côté de la
version en haut à droite. Cette pastille vous donne l’installateur, ou, pour une copie Docker, les deux commandes
qui la mettent à jour. C’est une seule requête et rien d’autre ne quitte l’ordinateur ; **Ne pas vérifier** la
désactive. **Rechercher des mises à jour** dans le menu demande sur-le-champ, que ce soit activé ou non, et répond dans
le menu : quelle version vous avez, et si c’est la dernière.

Quand il y en a une plus récente, le menu propose **Obtenir x.y.z**, qui télécharge l’installateur sur une installation Windows ou place les deux commandes dans le presse-papiers pour une copie Docker.

**Thème** fixe l'apparence de l'app. Il change aussitôt, et chaque navigateur le retient pour que la page s'ouvre avec.

| Thème | Apparence |
|---|---|
| **Studio** | Le choix par défaut. Un sombre chaleureux avec de l'ambre. |
| **Sombre** | L'apparence sombre propre à l'app. |
| **Clair** | Des panneaux clairs ; les panneaux du rack de mastering sont en argent brossé, tandis que ses boutons, fenêtres de vumètres et afficheurs gardent l'aspect sombre du matériel. |
| **Comme l'ordinateur** | Suit le clair ou le sombre de votre système, et change avec lui. |
| **Contraste élevé** | Noir et blanc, avec des contours marqués. |

La fenêtre des journaux reste sombre dans tous les thèmes, comme un terminal, et le rack de mastering suit lui aussi le thème.

**Style de l'interface** définit l'apparence de l'éditeur et des pages Corpus et Voix, avec n'importe quel thème :

- **Studio Ardoise** (le choix par défaut) donne à chacune des trois colonnes de l'éditeur une couleur propre, et présente Corpus et Voix en cartes avec un champ de filtre : chaque corpus avec une barre indiquant combien de ses chansons sont incluses, chaque voix marquée de son origine (enregistrée ici, d'un corpus ou importée) et de son état, entraînée ou non.
- **Classique** garde l'ancienne apparence de l'application.

**Couleur d'arrière-plan**, sous Thème, teinte la page derrière les prises d’une couleur de votre choix : cochez **Teinte**, puis
faites tourner **Couleur** sur la roue chromatique et réglez **Intensité** d’un léger voile à une couleur riche. La page change pendant que vous
faites glisser, et le choix est gardé quand vous relâchez. Les cartes de prise, les panneaux et les fenêtres gardent leurs propres
couleurs, et le thème à contraste élevé reste noir.

**Thèmes personnalisés**, sous Thème, ouvre le **Custom Theme Builder** : partez de n’importe quel thème intégré, ajustez individuellement les couleurs des surfaces, des accents, du texte, des bordures et du bouton de lecture (y compris les teintes, nuances et dégradés de surface par couleur), et prévisualisez vos changements en direct dans les vues **Page principale**, **Éditeur** et **Jam** fidèles 1:1 aux modes Studio Ardoise et Arrière-plan. Les thèmes personnalisés enregistrés apparaissent dans le sélecteur de thème et peuvent être exportés en JSON ou importés sur une autre installation.

### LLM externe {#external-llm}

Yeufonic peut rédiger des brouillons de paroles, transcrire des enregistrements, marquer les sections des chansons et analyser les styles des corpus avec un LLM externe plutôt qu’avec le modèle Gemma local.

Utiliser un LLM externe a deux avantages nets :
- **Économise la mémoire GPU :** cela évite de charger le modèle Gemma 4 dans la VRAM du GPU (environ 8 Go de mémoire vidéo économisés), laissant votre carte graphique entièrement libre pour la planification et le rendu audio de YuE2.
- **Brouillons et analyses plus riches :** les grands modèles dans le cloud rédigent souvent des paroles plus nuancées et produisent des tags de style détaillés pour vos corpus.

**Fournisseur recommandé :** nous recommandons de choisir un fournisseur de LLM externe dont l’API n’est pas facturée si c’est possible pour vous — **Google Gemini** est un bon exemple. L’API de Gemini (via Google AI Studio) offre un palier gratuit généreux sans facturation, prend en charge les points de terminaison standard compatibles OpenAI (`https://generativelanguage.googleapis.com/v1beta/openai/`), et accepte directement l’audio pour transcrire des enregistrements.

Si vous utilisez une API mesurée ou payée au token (comme les paliers payants d’OpenAI ou d’Anthropic), analyser tout un corpus de dizaines de chansons ou générer des descriptions pour de nombreuses prises peut vite consommer des crédits d’API ou déclencher des plafonds de dépenses. Si une API externe renvoie une erreur de quota ou de limite de débit (HTTP 429), Yeufonic affiche une alerte et vous permet de passer aux modèles locaux pour le reste de la session, pour que les autres tâches continuent sans interruption. Un fournisseur sans facturation évite les frais inattendus.

**Configuration :**
1. Ouvrez **Yeufonic → Paramètres → LLM externe et paroles**.
2. Réglez **LLM pour écrire les paroles et les tags de style** sur **LLM externe (API compatible OpenAI)**.
3. Saisissez l’**URL d’API**, la **clé d’API** et le **modèle** de votre fournisseur (par exemple le modèle `gemini-2.5-flash` ou `gemini-1.5-flash` avec l’URL de base compatible OpenAI de Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Cliquez sur **Tester la connexion au LLM** pour vérifier vos identifiants.
5. Si le modèle choisi accepte l’audio en entrée (comme Gemini), vous pouvez aussi régler **Paroles à partir d'un enregistrement** sur **LLM externe** pour qu’il écoute les voix séparées.

---

## Utiliser Yeufonic depuis un agent IA (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

Yeufonic peut servir de **serveur MCP**. Cela permet à un agent IA sur le même ordinateur, comme Claude Code ou Cursor, de l’utiliser pour vous :
demander une chanson, une reprise ou un instrumental, l’attendre, la lire, l’essayer autrement, lui donner une image, la mettre dans une playlist et
ranger la bibliothèque, le tout avec vos propres mots (« fais un instrumental EDM d’une minute dans l’espace EDM et lance-le »). L’agent fait ce que fait la page, par les mêmes routes, donc une prise qu’il lance est une
prise ordinaire de votre bibliothèque.

### Configuration {#setting-it-up}

1. **Activez-le.** Ouvrez les Paramètres et réglez **Serveur MCP** sur **Activé**. Il est désactivé par défaut, car une requête peut lancer un travail sur le GPU.
2. **Connectez votre agent** à l’adresse de l’application avec `/mcp` à la fin : l’adresse à laquelle vous ouvrez Yeufonic, par exemple
   `http://localhost:8090/mcp`. Dans Claude Code :

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Les autres clients prennent la même adresse comme serveur HTTP. Ceux qui lisent un fichier de configuration veulent en général quelque chose comme
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. Aucune connexion ni clé n’est nécessaire.
3. **Demandez.** Lancez votre agent depuis n’importe quel dossier et décrivez ce que vous voulez.

**Quelle adresse ?** C’est l’adresse à laquelle vous ouvrez Yeufonic, avec `/mcp` à la fin.
- **Docker :** `http://localhost:8090/mcp`.
- **L’installation Windows :** le port de l’application est dans `settings.ini` (`app_port`, 8090 sauf si vous l’avez changé, par exemple pour tourner à côté
  d’une copie Docker). Avec `app_port = 8091`, c’est `http://localhost:8091/mcp`.
- **Agent dans WSL, application sous Windows :** cela ne se connecte pas. L’application Windows n’écoute que sur l’adresse de bouclage propre à Windows, que WSL ne peut pas
  atteindre (Docker dans WSL fonctionne, puisqu’il est aussi dans WSL). Lancez l’agent depuis Windows (PowerShell ou la version Windows de
  votre agent), ou activez le réseau en miroir de WSL (`networkingMode=mirrored` sous `[wsl2]` dans `.wslconfig`, puis `wsl --shutdown`),
  qui rend `localhost` identique des deux côtés.

Si votre agent dit que le serveur **demande une authentification**, c’est presque toujours parce que le réglage est encore désactivé : activez-le, puis
reconnectez l’agent (dans Claude Code, `/mcp`). Reconnectez-le aussi après un redémarrage de Yeufonic, car un redémarrage coupe la connexion.

### Ce que vous pouvez demander {#what-you-can-ask-for}

| Demandez | Ce qui se passe |
|---|---|
| « Liste mes dernières prises », « montre les prises de l’espace EDM » | Liste les prises, les plus récentes d’abord, avec un id court, quand chacune a été faite, sa durée et son style |
| « Fais un instrumental d’une minute dans un style synthwave » | Planifie et fait le rendu d’un instrumental. On peut nommer une durée, un espace et un [LoRA de style](#style-loras) |
| « Fais une chanson dans un style folk avec ces paroles » | Pareil pour une chanson, à partir des paroles que vous donnez |
| « …avec une harmonie audacieuse, une interprétation serrée, en fa dièse, à 100 BPM » | N’importe quel réglage d’une nouvelle prise sous les noms qu’utilise la page : [Harmonie](#harmony), [Variété du plan](#plan-variety), l’[interprétation](#interpretation), les verrouillages de tonalité et de tempo, et pour une chanson **Suivre exactement cette structure** et **Les voix suivent les repères**. Sans précision, une nouvelle prise part de là où part celle de la page : Variée et Large (Standard pour les reprises) |
| « Écris des paroles sur un train de nuit, façon parlée » | Le **Écrire les paroles** de l’application, avec ses formes de chanson, ses lignes par section et ses façons. L’agent peut aussi écrire les paroles lui-même |
| « Fais une reprise de *l’enregistrement* dans un style jazz » | Fait une reprise à partir d’un enregistrement déjà dans votre bibliothèque. Il faut une partition (transcrivez-le d’abord dans l’application). Sans paroles de votre part, il utilise les mots entendus dans l’enregistrement |
| « Quelles voix ai-je ? », « chante-la avec ma voix Night Singer, un peu plus grave » | Liste vos voix enregistrées et fait une chanson ou une reprise chantée avec l’une d’elles, ou refait le rendu d’une prise avec l’une d’elles, avec des réglages propres à cette prise (formant, mélange, ressemblance et le reste), comme les **paramètres** de la voix dans l’éditeur |
| « Ajoute une tierce au-dessus sur les refrains », « …et un doublage sur le dernier » | **Harmonie vocale** : sur une prise terminée, une nouvelle prise avec les voix, l'originale reste telle quelle ; demandée avec une nouvelle chanson ou reprise, ou au rendu, elle est ajoutée au rendu de la prise. Les sections sont nommées comme les paroles les nomment (« chorus 2 »), ou par genre pour toutes celles de ce genre |
| « Lance-la » | Ouvre la prise dans votre navigateur, où elle se lit |
| « Mets une étoile à celle-là », « appelle-la Sunrise », « déplace-la dans l’espace Folk » | Met une étoile, renomme ou déplace une prise |
| « Refais le rendu avec une nouvelle seed », « arrête ça » | Refait le rendu d’une prise, ou en annule une en cours |
| « Donne-m’en quelques autres comme celle-là » | Refait le rendu de la prise avec de nouvelles seeds, en plusieurs nouvelles prises à écouter ensemble |
| « Chante-la encore », « essaie-la dans chaque interprétation » | **Rechanter** (une nouvelle voix pour la même partition) ou **Variations** (la même partition et la même seed, jouées de chaque façon). Les variations sont gardées dans la prise, comme Essayer encore |
| « Fais une Jam dessus : un son synthwave, un peu plus vite », « fais de cette passe une chanson entière » | **Jam** : une passe courte de la prise avec un nouveau son, mélodie et accords gardés, rangée dans l’espace de Jam et listée avec les autres passes ; avec « un nouvel arrangement », un nouveau plan d’abord ; et une passe qui plaît rendue en chanson entière avec son seed, comme prise dans l’espace. Les passes faites ainsi n’apparaissent pas dans l’historique des Rolls de la fenêtre Jam |
| « Chante cet air avec ces paroles à la place » | **Nouvelles paroles** : la même mélodie, la même tonalité et le même tempo avec d’autres paroles, en une nouvelle prise |
| « Fais-en un instrumental » | La même partition avec l’air sur un instrument et sans chant, en une nouvelle prise |
| « Écris-lui un nouveau plan, plus vif » | Un nouveau plan pour une prise qui n’a pas encore d’audio (planifiée sans rendu, ou dont le plan a échoué). Une prise qui a de l’audio n’est pas touchée : demandez plutôt une nouvelle prise |
| « Garde la version libre à part » | **Sortir** : une prise gardée dans une autre devient une prise à part entière |
| « Donne-lui une image » | Crée une nouvelle image pour la prise, comme le bouton **Image** de l’éditeur, et donne un lien qui l’ouvre. Une image dessinée sur cet ordinateur attend qu’aucune chanson ne soit en cours |
| « Mets les trois meilleures dans une playlist appelée Road trip » | Crée des playlists, liste leur contenu, et ajoute ou retire des prises. Mettre une prise dans **Coups de cœur** lui met une étoile |
| « Trouve-moi un style synthwave », « enregistre ce style sous Night drive » | Parcourt vos styles enregistrés et ceux intégrés, et enregistre un style sous un nom pour le menu des styles |
| « Crée un espace appelé Drafts » | Crée un nouvel espace pour y garder des prises |
| « Transcris *l’enregistrement* » | Transcrit un enregistrement en partition, pour qu’on puisse en faire une reprise. Il laisse tranquille un enregistrement qui a déjà une partition, sauf demande |
| « Sépare ça en voix et instruments » | Sépare une prise terminée en ses parties (quatre, six, ou juste voix et instruments) et vous donne un lien vers chaque fichier et un vers l’ensemble en zip |
| « Enregistre la recette de cette prise », « …et la prise avec, en zip MP3 » | Donne la recette de la prise (ce qui l’a faite, pas son audio) à montrer, modifier ou garder comme fichier, avec des liens pour la télécharger seule ou avec l’audio dans un zip |
| « Importe *Night Ferry.yeufonic.json* dans Drafts et fais-en le rendu » | Une nouvelle prise depuis un fichier de prise, avec le plan, rendue quand vous le demandez. Il dit quels LoRA nommés dans le fichier ne sont pas installés, et quand une reprise est arrivée comme chanson |
| « Importe-la de nouveau dans un style dream pop, même partition et même graine » | Modifie la recette avant de l’importer, pour que seul ce que vous nommez change |
| « Quel moteur a fait cette prise ? », « quel moteur tourne ? » | Dit quel moteur a fait le rendu d’une prise, et lequel Yeufonic utilise maintenant (ComfyUI ou yue2.cpp) |
| « Yeufonic est-il occupé ? » | Dit si le moteur est prêt, ce qui tourne et avec quel avancement, ce qui attend, et si un LoRA s’entraîne |
| « Supprime cette prise » | Montre ce qui partirait et vous demande d’abord ; voir plus bas |

Créer une prise prend des minutes. L’agent la lance et attend, en rendant compte de l’avancement, et vous pouvez demander la suite entre-temps.

### Comment ça peut se passer : un exemple {#how-it-can-work-an-example}

Une conversation, d’une idée à une playlist. Vous parlez ; l’agent choisit les outils (la colonne du milieu n’est là que pour montrer ce qui
se passe) et vous dit ce qui est revenu.

| Vous dites | L’agent | Ce que vous obtenez |
|---|---|---|
| « Écris des paroles sur la dernière nuit d’un gardien de phare, style folk, forme récit. Puis fais-en une chanson dans un nouvel espace appelé Coast. » | `write_lyrics`, `create_space`, `make_song`, puis `wait_for_take` jusqu’à la fin | Les paroles, intitulées *The Last Light*, qui vous sont montrées ; un espace appelé Coast ; une chanson planifiée et rendue là, avec l’avancement en cours de route |
| « Lance-la. » | `get_take`, puis ouvre son `listen_url` | Elle se lit dans votre navigateur |
| « Bel air. Essaie-la plus libre et plus agitée, et donne-m’en une sans chant. » | `make_variations` avec loose et restless, `instrumental_from_take` | Deux prises dans la chanson, et un instrumental à côté |
| « Montre-moi ce qu’on a. » | `list_takes` dans Coast, et avec `inside` pour la chanson | Une liste avec un id court pour chacune, pour que vous puissiez dire « 3f9a » plutôt qu’un titre |
| « Garde 3f9a à part, mets-lui une étoile et donne-lui une image. » | `take_out`, `star_take`, `make_picture` | La version libre en prise à part entière, étoilée (donc aussi dans les favoris), avec un lien vers son image |
| « Mets-la avec l’instrumental dans une playlist appelée Coast demos. » | `create_playlist`, `add_to_playlist` | Une playlist qui contient les deux |
| « Enregistre le style sous Coastal folk. » | `save_style` | **Coastal folk** dans le menu des styles de l’application, prêt pour la prochaine fois |
| « Maintenant un duo : ces paroles, avec des indications [male voice] et [female voice], chaque section telle qu’écrite. » | `make_song` avec `follow_structure` (un nouveau plan, car les sections changent) | Une nouvelle chanson qui planifie exactement vos sections, dans l’ordre, chaque ligne indiquée étant déplacée là où chante cette voix |

Tout ce qu’il a créé est dans la bibliothèque comme si vous l’aviez fait dans la page : ouvrez n’importe quelle prise dans l’éditeur, masterisez-la, ou continuez là.
Quand une étape ne peut pas se faire, l’agent reçoit la raison de l’application (« this take is an instrumental already », « nothing here can draw a
picture ») et la transmet, pour que vous entendiez la même réponse que donnerait la page.

### Tout ce qu’il sait faire {#everything-it-can-do}

Vous n’avez pas besoin de ces noms : vous demandez avec vos propres mots et l’agent choisit. Ils sont là pour que vous voyiez ce qui existe, et pour que vous puissiez
dire à votre agent lequel vous voulez.

| Outil | Ce qu’il fait |
|---|---|
| `list_takes` | Liste les prises, les plus récentes d’abord, éventuellement seulement celles qui correspondent à des mots, dans un espace nommé, ou étoilées. Montre un id court |
| `get_take` | Une prise en entier : comment elle a été faite, son état, une éventuelle erreur et, dès qu’elle a de l’audio, un lien qui la lit. Peut inclure la partition |
| `wait_for_take` | Attend (jusqu’à environ une minute à la fois) une prise en cours de création, et dit si elle est terminée |
| `make_instrumental` | Planifie et fait le rendu d’un instrumental à partir d’un style, avec une durée, un espace et un LoRA de style si vous les nommez, et des sections si vous en donnez |
| `make_song` | Pareil pour une chanson, à partir de paroles |
| `make_cover` | Une reprise à partir d’un enregistrement de la bibliothèque, avec sa partition et, sauf si vous en donnez d’autres, ses paroles |
| `try_more` | Plusieurs autres prises à partir d’une existante, avec de nouvelles seeds |
| `sing_again` | La même partition chantée à nouveau avec une nouvelle seed : une nouvelle voix, en une nouvelle prise |
| `make_variations` | La même partition et la même seed dans chaque interprétation nommée (ou toutes), gardées dans la prise |
| `jam_roll` | Une passe Jam courte d’une prise avec un nouveau son, mélodie et accords gardés (ou d’abord avec un nouveau plan), rangée dans l’espace de Jam ; ou, à partir d’une passe, la chanson entière avec le seed de cette passe, comme prise dans l’espace |
| `list_jam_passes` | Les passes de Jam, les plus récentes d’abord, avec l’espace d’où vient chaque Jam |
| `new_words` | La même partition chantée avec d’autres paroles, en une nouvelle prise |
| `instrumental_from_take` | La même partition en instrumental, en une nouvelle prise |
| `replan_take` | Un nouveau plan pour une prise encore sans audio, éventuellement avec une autre Harmonie, Variété du plan, tonalité ou tempo |
| `take_out` | Fait d’une prise gardée dans une autre une prise à part entière |
| `write_lyrics` | Des paroles à partir d’une consigne, dans une forme et une façon de chanson, écrites comme le fait Écrire les paroles de la page |
| `render_take` | Fait le rendu d’une prise planifiée, ou refait celui d’une prise terminée (avec une nouvelle seed si demandé) |
| `cancel_take` | Arrête une prise en file ou en cours |
| `make_stems`, `get_stems` | Sépare une prise en parties, puis liste les parties avec un lien vers chacune et vers l’ensemble en zip |
| `list_recordings`, `transcribe_recording` | Montre les enregistrements de la bibliothèque et si chacun a une partition ; transcrit celui qui n’en a pas |
| `list_style_loras` | Les LoRA de style installés, avec leurs mots déclencheurs et les forces enregistrées avec eux |
| `list_voices` | Vos voix enregistrées, si chacune est prête, et ses réglages par défaut. `make_song`, `make_cover` et `render_take` en prennent une par son nom, avec des réglages propres à cette prise ; `get_take` dit quelle voix a chanté une prise |
| `add_vocal_harmony` | Des voix d'harmonie sur les sections nommées d'une prise terminée, en nouvelle prise. `make_song`, `make_cover` et `render_take` acceptent `vocal_harmony` pour les ajouter au rendu ; `get_take` donne les sections d'une prise et son harmonie |
| `list_spaces`, `move_take`, `create_space` | Les espaces et ce que chacun contient ; déplace une prise vers un autre ; crée un nouvel espace |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | Les playlists et les prises d’une playlist ; en crée une ; y ajoute ou en retire des prises |
| `make_picture` | Une nouvelle image pour une prise, avec un lien qui l’ouvre. `get_take` donne aussi le lien vers l’image d’une prise |
| `list_styles`, `save_style` | Vos styles enregistrés et ceux intégrés, cherchés par mots ; garde un style sous un nom |
| `star_take`, `rename_take` | Met ou retire l’étoile d’une prise ; change son titre |
| `delete_take` | Supprime une prise pour de bon, après vous l’avoir montrée et avoir reçu votre accord |
| `save_take_recipe` | La recette d’une prise, avec des liens pour la télécharger seule ou avec l’audio dans un zip, au format demandé |
| `import_take` | Une nouvelle prise depuis une recette, dans un espace s’il est nommé, prête au rendu ; dit quels LoRA ne sont pas installés et quand une reprise est arrivée comme chanson |
| `status` | Si le moteur est prêt, ce qui tourne et attend, et si un LoRA s’entraîne ; nomme le moteur utilisé (ComfyUI ou yue2.cpp) |

### Idées d’utilisation {#ideas-for-using-it}

- **Un lot d’idées, puis choisir.** « Fais cinq instrumentaux EDM d’une minute dans des styles différents, dans l’espace EDM. » Il les lance l’un après
  l’autre et vous prévient à mesure que chacun se termine. Vous écoutez, puis dites « mets une étoile au deuxième et au quatrième et supprime le reste. »
- **Faire évoluer une idée.** « Fais un instrumental dans un style synthé rêveur et lance-le », puis « maintenant la même avec plus de batterie », et
  « donne-m’en quatre autres comme la deuxième. » L’agent garde la trace de quelle prise est laquelle, pour que vous puissiez en parler par position ou
  par ce que vous en avez dit.
- **Des reprises sans cliquer partout.** « Transcris *la démo*, puis fais-en trois reprises : folk, synthwave et jazz. » Il transcrit
  d’abord l’enregistrement s’il n’a pas de partition, puis fait les reprises dans l’espace que vous nommez.
- **Travailler avec un LoRA.** « Liste mes LoRA de style, puis fais un instrumental avec celui de jazz. » Le mot déclencheur et les forces enregistrées sont
  gérés pour vous, ce qu’il est facile de rater à la main.
- **Des paroles de l’agent, ou de l’application.** L’agent peut écrire les paroles lui-même : « Écris des paroles sur un train de nuit et fais-en une chanson
  dans un style folk. » Yeufonic ne voit que les paroles finies. Ou demandez celles de l’application : « utilise l’auteur de paroles de Yeufonic, forme hip-hop,
  façon parlée », qui les écrit comme le fait **Écrire les paroles** dans la page et les rend pour une chanson.
- **Même air, autres paroles.** « Chante celle-là à nouveau avec ces paroles pour le deuxième couplet » : `new_words` garde la mélodie, la tonalité et le tempo,
  là où une nouvelle chanson à partir des paroles écrirait un nouvel air.
- **Comparer des réglages.** « Fais la même chanson deux fois, une fois en harmonie Familière et une fois en Audacieuse, avec la même seed », puis
  « maintenant donne à la meilleure chaque interprétation. » Les réglages se demandent par leur nom, vous pouvez donc concevoir un petit test en une phrase.
- **Des playlists à l’écoute.** « Mets toutes les prises étoilées de cette semaine dans une playlist appelée Week 43 », ou « retire les instrumentaux de
  Road trip. » Les favoris sont les prises étoilées, donc l’étoile et les favoris restent la même liste.
- **Des stems pour tout un lot.** « Sépare mes cinq prises les plus récentes en voix et instruments et donne-moi les liens. » Elles se mettent en file l’une
  derrière l’autre, et derrière tout rendu que le GPU exécute.
- **Ranger la bibliothèque.** « Trouve les prises qui ont le même titre, montre-moi laquelle est la plus récente, et supprime les plus anciennes », ou « déplace tout
  ce que j’ai fait aujourd’hui dans un espace appelé Drafts. » Il travaille avec des ids et demande avant de supprimer.
- **Vérifier avant une longue tâche.** « Yeufonic est-il occupé ? » avant de mettre en file un long rendu ou un lot, pour ne pas attendre derrière un entraînement.
- **Une partie d’une tâche plus large.** Comme c’est un outil que l’agent peut appeler, il peut s’intégrer à quelque chose de plus grand : créer une piste pour une vidéo et
  écrire la note qui l’accompagne, ou constituer un lot de la taille d’une playlist et nommer les prises d’après une liste.

L’agent ne peut pas entendre une prise, il ne peut donc pas juger de son son : vous écoutez, et il fait le travail de fond. Ce n’est pas non plus un
raccourci autour du moteur : le GPU fait toujours une tâche à la fois, donc un gros lot est une longue file.
- **Partager une prise.** « Enregistre ma prise étoilée avec sa recette en zip FLAC » donne un fichier qu’un autre peut écouter et refaire :
  il demande à son agent « d’importer ce fichier de prise et d’en faire le rendu ». Ou « importe-la de nouveau avec le LoRA jazz, même
  partition et même graine », pour entendre le même plan autrement.

### À savoir {#things-to-know}

- **Des prises peuvent partager un titre,** donc l’agent travaille avec l’**id** d’une prise et en montre un court (la colonne `short_id`) quand il liste les prises.
  Vous pouvez désigner une prise par le début de son id, quatre caractères ou plus, tant qu’une seule prise commence ainsi. Si deux le font, il vous le dit
  et en demande davantage.
- **La suppression demande deux fois.** L’agent vous montre d’abord ce qu’il supprimerait, y compris toute autre prise du même titre, et ne supprime
  qu’après votre accord. Une prise étoilée exige que vous le disiez explicitement. Une prise supprimée, avec son audio, ne peut pas être récupérée.
- **Les espaces et les LoRA de style sont désignés par leur nom,** pas par un numéro : « dans l’espace EDM », « avec le LoRA jazz ». Un nom qui ne correspond à rien reçoit la liste de
  ce qui existe, et rien n’est créé. Le mot déclencheur d’un LoRA est ajouté au style pour vous, car un LoRA fait très peu sans lui.
- **Une nouvelle prise part de là où part celle de la page :** Harmonie sur Variée et l’interprétation Large pour les chansons et les instrumentaux (Standard pour les reprises), sauf si vous en nommez d’autres. Sur un moteur
  sans le nœud d’harmonie, elle part de Familier, car l’Harmonie ne peut pas monter plus haut là.
- **Images et paroles attendent leur tour.** Une image dessinée ou décrite sur cet ordinateur attend qu’aucune chanson ne soit en cours, et des paroles
  écrites sur cet ordinateur font la queue avec le reste du travail GPU, donc l’agent peut répondre « encore en cours » et revérifier plus tard.
- **Un instrumental est toujours planifié avec une structure minutée,** calculée à partir de la durée demandée (environ deux minutes et demie
  si vous ne dites rien). Sans durées, le planificateur écrit des plans trop longs pour être utilisés. Nommez vos propres sections et elles sont utilisées telles quelles.
- **Seulement sur cet ordinateur.** Les mêmes contrôles de nom d’hôte et d’origine que pour la page s’appliquent, et il n’y a pas de connexion, alors désactivez le réglage
  quand vous ne l’utilisez pas, et n’exposez pas le port à un réseau auquel vous ne faites pas confiance.

## Journaux système {#system-logs}

L’application écrit un journal consolidé et en temps réel de chaque action importante — planification de partition, rendu, transcription audio, séparation des stems et entraînement de LoRA — avec les préfixes `INFO`, `WARN` et `ERROR`.

- **Console dans le navigateur :** cliquez sur le bouton **Journaux** dans la barre du haut (ou appuyez sur **L**) pour ouvrir une console flottante, déplaçable et redimensionnable. Elle reste ouverte sans bloquer la page, ce qui vous permet de mettre des prises en file et de suivre la génération en temps réel.
- **Fenêtre séparée :** cliquez sur **↗ Détacher** dans l’en-tête de la console (ou allez directement sur `/logs`) pour ouvrir une fenêtre dédiée aux journaux.
- **Dans un terminal :** les journaux tournent automatiquement dans `data/logs/yeufonic.log` sur l’hôte, où vous pouvez les suivre en direct :
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## La page propre au moteur {#the-engine-s-own-page}

Le moteur est ComfyUI (sauf si cette installation fait tourner yue2.cpp, dont la page est un simple banc d’essai), et sa propre interface est accessible : <http://localhost:8189> avec Docker, ou
<http://localhost:8188> avec l’installation Windows (le `engine_port` dans `settings.ini`). Il ne répond
que sur cette machine, sans connexion.

- **C’est le même moteur et le même GPU que l’application.** Une tâche lancée là apparaît dans la file de l’application comme venant
  de l’extérieur, et les tâches de l’application l’attendent.
- **Son historique montre chaque graphe envoyé par l’application** : le plan, le rendu et les transcriptions, avec
  chaque réglage tel que le moteur l’a reçu. C’est un endroit utile pour voir exactement à partir de quoi une prise a été
  faite.

---

<a id="native-linux"></a>

## Linux natif {#native-linux}

Sur un PC Linux avec une carte graphique NVIDIA (`x86_64`, glibc 2.28 ou plus récent), Yeufonic s'installe et
tourne sans Docker ni `sudo`. Tout se trouve dans un seul dossier, `~/.local/share/yeufonic`, avec la commande
`yeufonic` dans `~/.local/bin`.

**Installer :** téléchargez `yeufonic-<version>-linux-x86_64.run` depuis la [dernière version](https://github.com/yeufonic/yeufonic/releases/latest) et
lancez-le. Il vérifie le PC, puis demande quel moteur, quelle taille de modèle et quels compléments vous voulez :

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Mettre à jour :** téléchargez le `.run` plus récent et lancez-le de la même façon. Votre bibliothèque, vos
  réglages, vos modèles et vos choix sont conservés, et seul ce qui a changé est téléchargé.
- **Changer de moteur, de taille de modèle ou de compléments :** quittez Yeufonic et lancez `yeufonic setup`. Il
  pose les mêmes questions, avec vos choix actuels comme réponses.
- **Démarrer et arrêter :** `yeufonic` le démarre (Ctrl+C l'arrête) ; ouvrez ensuite <http://localhost:8090>.
- **Supprimer :** `yeufonic uninstall`, qui propose de garder votre bibliothèque et vos modèles.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) liste toutes les options : par exemple `yeufonic setup --engine yue2cpp`, `--cpp-model q6`
ou `--low-vram` (pour une carte graphique plus petite) font un changement sans les questions, et
`yeufonic start -d` le lance en arrière-plan.

---

## Quand quelque chose ne va pas {#when-something-is-wrong}

**L’en-tête dit que le moteur manque.** L’application tourne sans lui et le dit. Les rendus attendent.
Vérifiez que le conteneur du moteur tourne.

**Une chanson ne se termine pas.** En général trop de force de planificateur. Baissez le Planificateur du LoRA à 0.5. La
limite de durée l’arrêtera de toute façon.

**Un LoRA semble ne rien faire.** Vérifiez que le mot déclencheur est dans le Style, et que la force que vous avez
montée est bien une que le fichier contient — le sélecteur grise l’autre.

**Une prise indique *Rendu faible*.** Elle est sortie bien plus faible que d’habitude du début à la fin. Certaines prises
comme ça sont seulement faibles ; d’autres sonnent maigres ou distordues. Cliquez sur l’avertissement pour la normaliser, ce qui
la ramène au volume habituel et allume son bouton haut-parleur en bleu. Si elle sonne toujours mal, essayez une autre
seed, et gardez le Son de ce LoRA à 0.5 ou moins. Cela arrive surtout dans les reprises passant par un LoRA de style
entraîné ici.

**Normaliser le volume.** Cochez-le dans l’éditeur et chaque prise faite pendant qu’il est coché est ramenée au
volume habituel quand elle se termine, et son bouton haut-parleur s’allume en bleu. Une prise faite sans lui peut être normalisée
plus tard avec le bouton haut-parleur en haut de sa carte. Le fichier tel que rendu est gardé à côté, et
cliquer sur le bouton allumé y revient. Le niveau visé se règle dans les Paramètres, sous *Normaliser à*.
Décoché, une prise garde le niveau de son rendu.

**Un instrumental a chanté.** Voir *Quand un instrumental chante* plus haut. C’est un échec du modèle ; une nouvelle seed
le corrige en général.

**Une prise ne veut plus faire de rendu.** Son enregistrement a peut-être été supprimé. Les reprises gardent leur audio et leur
partition, mais ne peuvent pas être rendues à nouveau à partir d’un enregistrement qui n’existe plus.

**Rien ne joue, mais la forme d’onde bouge.** Vérifiez le curseur de volume et qu’un stem n’est pas sélectionné —
le lecteur suit ce qui a été cliqué en dernier.
