<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Des chansons entières avec une partition modifiable, faites avec YuE2 sur votre propre GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-fr.svg" alt="des chansons depuis un prompt · des reprises de vos enregistrements · des instrumentaux · LoRA de style : entraînez les vôtres ou importez-les · voix : entraînez les vôtres ou importez-les · stems et mastering" width="100%"><br>
  <img src="docs/readme/chip-engines-fr.svg" alt="deux moteurs : ComfyUI ou yue2.cpp" width="50%"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-fr.svg" alt="exemples sur yeufonic.com" width="50%"></a><br>
  <a href="app/static/guides/fr-FR.md#jam-jam"><img src="docs/readme/chip-jam-fr.svg" alt="jam : essayez d’autres styles ou voix sur votre prise et alternez à l’instant" width="50%"></a><a href="app/static/guides/fr-FR.md#harmonie-vocale-vocal-harmony"><img src="docs/readme/chip-harmony-fr.svg" alt="harmonies : jusqu’à 6 harmonies superposées sur toute prise chantée" width="50%"></a><br>
  <a href="app/static/guides/fr-FR.md#pistes-karaok%C3%A9-exp%C3%A9rimental-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-fr.svg" alt="karaoké : retirez la voix principale et chantez avec les paroles à l’écran" width="50%"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-fr.svg" alt="clips vidéo : un chanteur interprète votre prise dans des scènes qui racontent une histoire" width="50%"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=version&labelColor=17121f&color=7b5cff" alt="version"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=t%C3%A9l%C3%A9chargements&labelColor=17121f&color=b04dff" alt="téléchargements"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=%C3%A9toiles&labelColor=17121f&color=d94dc4" alt="étoiles"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=dernier%20commit&labelColor=17121f&color=ff4d94" alt="dernier commit"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/licence-personnelle%2C%20non%20commerciale-fb923c?style=flat-square&labelColor=17121f" alt="licence: personnelle, non commerciale"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <b>Français</b> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="Regarder la visite de Yeufonic en quatre minutes sur YouTube" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">Regarder la visite de toutes les fonctions en quatre minutes sur YouTube (1440p)</a> — toute la musique de la vidéo a été créée localement dans Yeufonic.</sub>
</p>

<p align="center">⭐ <b>Yeufonic vous plaît ?</b> <a href="https://github.com/yeufonic/yeufonic">Mettez-lui une étoile sur GitHub</a> : cela aide d’autres personnes à le trouver.</p>

---

> Cette page est une traduction automatique du [README en anglais](README.md). Le guide existe en français dans l’application (Menu → Guide) et ici : **[guide en français](app/static/guides/fr-FR.md)**. Les captures d’écran montrent l’application en anglais.

Une interface web pour [YuE2](https://github.com/multimodal-art-projection/YuE), le modèle musical
ouvert. Écrivez une chanson à partir d’un prompt, ou faites une reprise de votre propre enregistrement. Créez un LoRA local entraîné sur
un corpus de musique. Dans les deux cas, modifiez la partition, puis extrayez les stems du résultat.

- **Une chanson à partir d’un prompt :** écrire un plan de partition à partir d’un style et de paroles, le modifier, en faire le rendu.
- **Choisissez votre moteur :** ComfyUI avec les nœuds YuE2, ou yue2.cpp (GGUF) pour les GPU plus modestes.
- **Reprendre un enregistrement :** transcrire votre chanson, changer sa mélodie et ses accords, rendre une nouvelle version. Ou reprendre une de vos propres prises, avec sa partition et ses paroles.
- **Instrumentaux :** construire la structure section par section, ou jouer la partition d’un enregistrement.
- **Enregistrer un air :** le chanter, le fredonner ou le jouer sur un instrument, et développer quelques mesures en une chanson entière.
- **Import MIDI pour les reprises et les instrumentaux :** édition MIDI avec piano roll et sf2.
- **Piano roll :** dessinez un air ou jouez-le sur un clavier MIDI ou sur celui de l'ordinateur, modifiez la mélodie, l'instrument et les accords par calques, et laissez YuE2 écrire la suite de la chanson.
- **Un style tiré d'un enregistrement :** **Extraire le style** entend le genre, les instruments, l'ambiance et le tempo d'une chanson et écrit le style pour vous.
- **LoRA de style :** utiliser ceux qui sont publiés ou, avec le moteur ComfyUI, entraîner les vôtres à partir d’un dossier de chansons.
- **Voix enregistrées :** entraîner une voix à partir de votre propre chant ou du chanteur d’un corpus, et faire chanter n’importe quelle prise avec elle (Docker et Windows) ; voir [Voix enregistrées](#recorded-voices).
- **Jam :** donnez un nouveau tour à vos prises sans arrêter la musique : changez le son, l’ambiance, le tempo ou le chanteur, lancez des passes courtes qui gardent la mélodie et les accords de la chanson, et gardez celle qui vous plaît ; voir [Jam](#jam).
- **Lire pendant le rendu :** une nouvelle chanson commence à jouer pendant que le reste est encore en cours de création, pour que vous puissiez arrêter celle qui ne vous plaît pas sans attendre.
- **Affiner :** retirez de n’importe quelle prise les artefacts qu’un rendu neuronal peut laisser (couinements, sifflements, scintillement vitreux, souffle), et comparez l’original, la prise affinée et ce qui a été retiré, avec un spectrogramme et des boucles qui suivent les réglages quand vous les changez ; voir [Affiner](app/static/guides/fr-FR.md#affiner-refine).
- **Karaoké (expérimental) :** générez des pistes d’accompagnement de reprise sans voix principale ou transformez n’importe quel stem `instruments` séparé en prise karaoké, filtrez-les séparément dans la bibliothèque, alignez de force les paroles directement sur la forme d’onde vocale dans plus de 1 130 langues avec **Synchroniser sur l’audio** (MMS-FA + uroman), chantez avec le visualiseur **Karaoké** (avec une piste optionnelle de **Voix guide** dotée d’un fader de balance façon console de mixage au survol) et exportez des **vidéos karaoké MP4** synchronisées avec arrière-plans personnalisés, titres et comptes à rebours ; voir [Pistes karaoké](app/static/guides/fr-FR.md#pistes-karaok%C3%A9-exp%C3%A9rimental-karaoke-backing-tracks-experimental).
- **Paroles :** les rédiger à partir d’une phrase, ou les extraire d’un enregistrement.
- **Duos :** attribuer à un homme, à une femme ou aux deux n’importe quelles lignes des paroles ; la mélodie est placée là où cette voix chante.
- **Clips vidéo :** faites une vidéo pour n’importe quelle prise : un chanteur dont les lèvres suivent les paroles, des scènes qui racontent une histoire et des coupes en rythme avec la musique, le tout sur votre propre PC (carte NVIDIA, moteur ComfyUI) ; voir [Clips vidéo](#music-videos).
- **Langues :** l’application et son guide en quinze langues, traduits automatiquement : anglais (États-Unis et Royaume-Uni), chinois simplifié et traditionnel, japonais, coréen, allemand, néerlandais, français, italien, russe, espagnol (Espagne et Amérique latine) et portugais (Brésil et Portugal).
- **Rack de mastering vintage :** une tranche de console skeuomorphe avec bus **Master** et **Chant** (balance de volume en direct entre chant et accompagnement et bouton Solo, réutilisation automatique des moitiés conservées de voix enregistrées ou des stems séparés), un EQ de style 1073, un égaliseur paramétrique à sept bandes au-dessus d’un spectre en direct, un compresseur 76-LN, **501 Chorus Echo** (délai à bande multitête avec Sound-on-Sound et synchronisation BPM, chorus stéréo BBD et réverbération à ressort à 3 ressorts), un élargisseur stéréo, **Réverbération de mastering 480L** et un limiteur 670 avec chaleur à lampes.
- **Espace 3D :** un module du rack de mastering qui place une prise autour de vous au casque, à partir du mix ou stem par stem, et l’enregistre pour le casque ou en 5.1 (FLAC ou AC-3) pour des enceintes surround.
- **Un serveur MCP (désactivé par défaut) :** laissez un agent IA comme Claude Code faire des chansons, des reprises et des instrumentaux, les chanter avec vos voix enregistrées, ajouter une harmonie vocale, les essayer autrement, jammer dessus, leur donner des images, les rassembler dans des playlists et ranger la bibliothèque, avec vos propres mots. Voir [Utiliser Yeufonic depuis un agent IA](app/static/guides/fr-FR.md#utiliser-yeufonic-depuis-un-agent-ia-mcp-using-yeufonic-from-an-ai-agent-mcp).
- **Stems :** séparer n’importe quelle prise en chant, batterie, basse et plus, ou en chant et piste d’accompagnement, avec Demucs classique ou **RoFormer** en option (BS-RoFormer et Mel-Band RoFormer Karaoke pour conserver les chœurs), et transformer directement un stem `instruments` en prise karaoké.
- **Pour une DAW :** enregistrer une prise en un seul zip avec son audio, ses stems, le MIDI, la partition et la grille d’accords.
- **Une bibliothèque :** espaces, favoris, et les réglages de chaque prise conservés pour pouvoir la refaire.
- **Un panneau de prise et un éditeur :** le panneau de gauche montre comment la prise choisie a été faite, et une grande
  fenêtre, en trois colonnes ou par étapes, est l’endroit où les prises se font et se modifient.
- **Images des chansons :** créez des images de chanson et d’album avec des modèles locaux (Flux.2, Gemma) ou, pour une meilleure qualité, branchez votre propre API de LLM externe.
- **Windows sans Docker :** un installateur qui met tout en place nativement, pour ceux qui
  préfèrent ne pas utiliser Docker.
- **macOS :** une image disque pour les Mac à puce Apple qui met tout en place nativement et tourne sur le
  GPU du Mac via Metal, avec l’un ou l’autre moteur, l’entraînement de LoRA, les LoRA de style et les voix enregistrées. C’est bien
  plus lent qu’une carte NVIDIA : voir
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Linux natif :** installer Yeufonic sans Docker. Voir **[Linux natif](app/static/guides/fr-FR.md#native-linux)**.
- **Docker (Linux et Windows WSL2) :** installer et lancer Yeufonic dans Docker. Voir **[Démarrage rapide](#quick-start)**.
- **[Installer, mettre à jour, changer](#install-update-change) :** l’étape unique pour chacun, sur chaque plateforme.
- **LoRA et chansons d’exemple créées avec Yeufonic :**  **[exemples](https://yeufonic.com/examples/)**

Tout tourne sur une seule machine, en deux parties : l’application et le moteur. Avec Docker, ce sont deux
conteneurs ; l’installateur Windows fait tourner les deux mêmes nativement. Pas de cloud ni de comptes ; un
LLM externe pour les paroles est facultatif.

    navigateur  ->  application  (ce projet)          http://localhost:8090
                       |
                       v
                     moteur  (ComfyUI + les nœuds YuE2, ou yue2.cpp)  possède le GPU

<a id="install-update-change"></a>
## Installer, mettre à jour, changer

| | Installer | Mettre à jour | Changer de moteur, de taille de modèle ou de modules |
|---|---|---|---|
| **Windows** | Lancez `Yeufonic-Setup-<version>.exe` depuis la [dernière version](https://github.com/yeufonic/yeufonic/releases/latest) ([plus](#on-windows-without-docker)) | Lancez le nouvel installateur. L’application le propose quand il y en a un | Relancez l’installateur et faites d’autres choix |
| **Linux natif** | Lancez `yeufonic-<version>-linux-x86_64.run` depuis la [dernière version](https://github.com/yeufonic/yeufonic/releases/latest) ([plus](app/static/guides/fr-FR.md#native-linux)) | Lancez le nouveau `.run` | `yeufonic setup` |
| **Mac** | Faites glisser `Yeufonic.app` de l’image disque vers Applications ([plus](https://yeufonic.com/macos/)) | Faites glisser la nouvelle application par-dessus | Quittez Yeufonic, puis `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` avec ce qu’il faut changer, par exemple `--engine yue2cpp` |
| **Docker** | `git clone`, `sh scripts/fetch-models.sh`, `docker compose up -d --build` ([plus](#quick-start)) | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` avec ce qu’il faut changer, par exemple `--cpp` ou `--low-vram`, puis `docker compose up -d --build` |

Une mise à jour conserve votre bibliothèque, vos réglages, vos LoRA, vos modèles et vos choix, et ne télécharge que ce qui a changé.

Si vous aimez utiliser cette application, donnez-lui une ⭐️, et si vous voulez m’offrir un café, passez par [Buy Me a Coffee](https://buymeacoffee.com/dynamohum).

<a id="what-it-looks-like"></a>
## À quoi ça ressemble

Reprendre un enregistrement : la fenêtre de l’éditeur sur sa page Partition, avec la partition transcrite et sa grille
d’accords :

[![Reprendre un enregistrement](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

La bibliothèque sur toute la largeur de la fenêtre avec des cartes confortables, et à gauche le panneau de prise qui montre comment la prise choisie
a été faite. Les cartes sont plus larges, avec de la place pour davantage du titre et du prompt ; survolez le titre, les réglages ou le
prompt d’une carte pour tout lire. Vous commencez avec des cartes compactes, et le chevron à côté du panneau
le replie :

[![Disposition confortable](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

La même chose avec le thème **Clair**, l’un des cinq de Paramètres → Thème :

[![Thème clair](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

Écrire une chanson à partir d’un prompt, dans les trois colonnes de l’éditeur :

[![Écrire une chanson](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

Écrire un instrumental, avec la structure construite section par section :

[![Instrumental](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

Masteriser une prise :

[![Masteriser une prise](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

Harmonie vocale sur les mots que vous choisissez : une tierce au-dessus sur la plus grande partie d’un refrain, une tierce en dessous seulement à la fin de ses
lignes :

[![Harmonie vocale sur les mots choisis](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Organiser les playlists et les coups de cœur : rassemblez vos prises préférées dans des collections personnalisées, parcourez les morceaux favoris, triez les colonnes en cliquant sur leur en-tête et allez directement à l’espace de n’importe quel morceau dans la bibliothèque :

[![Playlists](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

Pour entendre ce qu’il produit, il y a des chansons d’exemple dans **[examples](examples/)**, faites avec des LoRA de style
entraînés dans l’application. Elles se jouent sur cette page, et les MP3 peuvent être téléchargés.

<a id="what-it-does"></a>
## Ce qu’il fait

- **Reprendre un enregistrement.** Importez une chanson, transcrivez-la une fois, modifiez la mélodie et les accords, faites le rendu.
  Ou choisissez une chanson d’un de vos corpus : son analyse a déjà la partition et les paroles.
  Ou une de vos propres prises (Enregistrer → **Utiliser comme enregistrement**), avec sa partition et ses paroles, sans place supplémentaire.
  Un fichier vidéo fonctionne aussi : son son est gardé comme enregistrement.
  La transcription est mise en cache par enregistrement, donc un nouveau rendu passe directement à la musique.
- **Entendre ce que chante l’enregistrement.** Une reprise a besoin de paroles. **Extraire les paroles** sépare le chant,
  l’écoute et place les lignes sous les sections de la partition. C’est fait sur demande plutôt
  qu’à chaque fois. Le chant est séparé, et ses mots entendus, sur le GPU quand le moteur a Demucs et Whisper, sinon sur le CPU.
  Configurez Yeufonic pour utiliser un LLM externe pour une précision encore meilleure.
- **Une chanson à partir d’un prompt.** Écrivez un plan de partition à partir du style et des paroles, lisez-le, réparez-le, faites-en le rendu.
  Un nouveau plan coûte quelques secondes, donc une mauvaise mélodie se jette à peu de frais.
- **Jam.** Essayez d’autres prises d’une chanson terminée sans arrêter la musique : changez son son, son ambiance, son tempo ou
  son chanteur, lancez des passes courtes qui gardent sa mélodie et ses accords, et gardez celle qui vous plaît. Voir [Jam](#jam).
- **Même air, nouvelles paroles.** Changez les paroles d’une prise qui vous plaît, laissez **Garder cet air** coché,
  et sa partition est chantée avec elles comme nouvelle prise avec la même seed. Un nouveau plan donnerait un nouvel air.
- **Ou pas de partition du tout.** L’option *sans partition* de Mode chante les paroles sans plan : YuE2 écrit l’air et les accords
  en chantant, comme le faisait le YuE d’origine, pour une chanson qui avance autrement qu’une chanson planifiée.
- **Harmonie vocale.** YuE2 chante une seule ligne. Choisissez des voix d’harmonie pour les sections que vous voulez (une tierce au-dessus sur les
  refrains, par exemple, et une sixte en dessous), réglez le niveau de chaque voix et sa place de gauche à droite, écoutez une section avant
  de la garder, et sur une prise terminée choisissez les mots exacts que chante chaque voix. Le *Doublage* est la voix principale doublée, comme
  le ferait une copie sur bande, et une section peut écarter les deux, la principale à gauche et le doublage à droite ; la voix principale elle-même peut être
  baissée ou montée et déplacée à gauche ou à droite. Une nouvelle chanson ou reprise les reçoit au moment de son
  rendu ; une prise terminée donne une nouvelle prise avec elles. Elles sont
  chantées par la voix même de la prise ou, sur une prise dans une voix enregistrée, par celle de YuE2. Ou écrivez l’harmonie note par note dans
  la piste Harmonie du piano roll, uniquement sur les mots que vous voulez. Chaque voix d’harmonie peut être un stem à part, pour une
  DAW. Voir *Harmonie vocale* dans le guide.
- **Choisissez l’audace des accords.** YuE2 a tendance à écrire une seule boucle de quatre accords pour toute une
  chanson. Le curseur Harmonie, de Familière à Hors cadre, pousse le planificateur vers des accords qu’il n’a pas
  utilisés juste avant, sans casser la structure de la chanson.
- **Instrumentaux.** Un troisième mode : un style et une structure en entrée, une chanson sans chant en sortie. Construisez la
  structure section par section, donnez une durée à chaque section, ou laissez YuE2 décider. Utilisé en combinaison avec
  le LoRA ar_lora_inst_v3abc_comfyui.safetensors de Mothersuperior. Ou choisissez un enregistrement, et sa
  partition est jouée, sections comprises, toute mélodie chantée étant jouée par un instrument.
- **Rédiger des paroles et des styles avec un LLM.** Dites de quoi parle la chanson et choisissez une structure pour **Écrire les paroles**,
  ou saisissez une brève idée dans la zone Style et appuyez sur **Écrire le style** pour la développer en un prompt de style musical riche
  et détaillé (sous-genre, instruments, rythme, tempo, production, ambiance et chant). Les deux utilisent Gemma 4 en local ou le LLM externe
  configuré dans les Paramètres.
- **Choisissez l’interprétation.** Six façons de rendre la même partition, de Serrée à Large, et
  **Variations** rend une prise dans les autres, pour que vous puissiez les comparer à l’oreille.
- **Choisissez la voix.** Des puces fixent féminin, masculin ou duo et un caractère de voix. YuE2 n’a pas de paramètre
  de voix, donc les puces écrivent dans le texte du style, et la prise garde le choix.
- **Peaufiner une prise.** Un panneau **Avancé** dans l’éditeur fixe, prise par prise, la tonalité et le tempo vers lesquels le
  plan est déplacé, les étapes de diffusion du rendu, les habitudes d’accords du planificateur, ainsi que le volume et le
  fondu du fichier fini. **Rétablir les valeurs par défaut** les remet en place.
- **Entraîner un LoRA sur vos propres chansons.** Préparez un corpus à partir d’un dossier de chansons, d’un seul artiste,
  d’un seul genre ou de quelques artistes proches, et entraînez un LoRA de style dessus. Il donne le meilleur dans une
  chanson à partir d’un prompt, où le LoRA écrit l’air. Voir « Entraîner un LoRA » plus bas.
- **Faire chanter une prise dans une voix enregistrée.** Entraînez une voix à partir d’enregistrements de quelqu’un qui chante — les vôtres, chantés dans
  l’enregistreur intégré, ou le chanteur d’un corpus — et une prise qui l’utilise est rendue comme d’habitude, puis son chant est
  séparé et rechanté dans cette voix par-dessus le reste. Facultatif : cela tourne dans son propre conteneur (voir « Voix
  enregistrées » plus bas).
- **Écouter chaque étape de l’entraînement d’un LoRA.** Un entraînement garde un checkpoint toutes les 50 étapes.
  **Checkpoints** rend la même chanson une fois sur chacun d’eux, avec une seule seed, sous forme de prises nommées d’après
  leur étape. Chacun a son propre goût en mélodie et en structure, tout en gardant le style et le son
  sur lesquels le LoRA a été entraînée.
- **S’appuyer sur un LoRA de style.** Déposez des fichiers entraînés par d’autres dans `models/loras/` et choisissez-en un
  dans une liste, avec des intensités séparées pour la partition et le son. Voir « LoRA de style » plus bas.
- **Lire la partition de trois façons.** Agrandir ouvre un éditeur en grand, avec la recherche et le remplacement d’accords
  à côté, et trois vues en dessous : une grille d’accords, une vraie notation sur portée, et les paroles avec les accords de chaque
  section. Les symboles d’accords sont entre guillemets doubles. Corrigez-en un partout avec la recherche et le
  remplacement, ou modifiez n’importe quel accord à la main dans la partition.
- **Écouter un plan, et l’exporter.** L’onglet **Notation** de la fenêtre Partition joue le plan tel que vous l’avez
  modifié, avec la note en cours mise en évidence et chaque ligne jouée par un instrument que le style
  nomme — une guitare, un piano, des cordes, un synthé — et une batterie quand le style en demande une. **Télécharger
  le MIDI** enregistre la partition pour une DAW, une piste par partie : les lignes de chant et d’instrument, les
  accords avec leur basse, et la batterie quand le style en demande une, chacune avec son instrument General MIDI.
- **Enregistrer un air à vous.** Chantez ou fredonnez dans un micro (avec autotune facultatif), ou jouez une
  mélodie sur un instrument comme une guitare branchée à une interface audio, avec métronome, décompte et
  retour casque (pour le moins de latence possible, utilisez plutôt le monitoring sans latence de votre
  interface audio). **Développer en chanson complète** fait écrire à YuE2 une chanson entière autour de ces quelques mesures,
  votre air dans chaque refrain, chanté par la voix que vous choisissez, avec des paroles que vous écrivez ou faites rédiger.
- **Import MIDI et écoute.** Déposez un fichier Standard MIDI (`.mid`, `.midi`) dans le mode Reprise
  pour générer des prises différentes, souvent décalées, d’airs originaux. L’application répartit les pistes en
  mélodie chantée, accompagnement et accords, extrait les paroles intégrées et propose une écoute
  haute fidélité via FluidSynth et des SoundFonts General MIDI fournies (`.sf2`).
- **Stems.** Extrayez le chant, la batterie, la basse, le reste, et en option la guitare et le piano, sur le GPU dans la
  file du moteur quand il a Demucs, sinon sur le CPU. Ou séparez seulement le chant et les
  instruments, pour une piste d’accompagnement.
  Téléchargez-les un par un ou en zip.
- **Espaces.** Séparez les prises par projet : un espace par chanson, par album, ou pour les esquisses. Créez,
  renommez et supprimez des espaces, et déplacez une prise de l’un à l’autre.
- **Des valeurs d’échantillonnage en chiffres.** La variété du plan et l’interprétation règlent l’échantillonnage du modèle pour vous ; Avancé+ →
  Échantillonnage permet de fixer à la main temperature, top_p, top_k et repetition_penalty pour chaque étape, une valeur à la fois.
- **Des notes sur les prises.** Gardez quelques mots à vous sur n’importe quelle prise : à quoi elle sert, le passage à garder, ce qu’il faut couper. La
  recherche trouve les prises par leurs notes, et le fichier de recette d’une prise contient sa note.
- **La recette d’une prise dans un fichier.** Enregistrez les paroles, la partition, les seeds et les réglages d’une prise dans un petit fichier, seul ou à côté
  de l’audio et, pour une reprise, de son enregistrement, et importez-le comme la même prise sur l’un ou l’autre moteur : pour garder une recette, ou
  pour la partager avec un autre utilisateur de Yeufonic. Une reprise enregistrée avec son enregistrement arrive entière, liée à cet enregistrement,
  et l’harmonie vocale d’une prise vient avec.
- **Enregistrer une prise en vidéo.** Une prise avec une image peut être enregistrée en MP4 qui montre l’image pendant toute la durée
  de la chanson, que les messageries comme WhatsApp envoient et lisent comme une vidéo plutôt que comme un fichier.
- **Enregistrer une prise pour une DAW.** Un zip contenant la prise en WAV 24 bits, ses stems, la partition en MIDI et en ABC, une
  grille d’accords avec le tempo et la tonalité, et la recette, pour continuer dans une DAW.
- **Piste de clic calée sur le battement (C).** Activez ou désactivez **C** à côté du lecteur (ou appuyez sur **C**) pour entendre un clic
  woodblock en direct suivant le timing réel de la prise (temps forts accentués), ou cochez **Inclure la piste de clic** dans **Enregistrer**
  pour joindre un MP3 aligné à 0:00 à votre téléchargement (zippé avec FLAC, WAV, MP3 ou Vidéo, ajouté directement au zip **Pour une DAW**,
  ou enregistré seul quand aucun format n’est sélectionné). Tourne
  sur le CPU avec Beat This! (MIT), lève l’ambiguïté de tempo 2× / ½× à l’aide de l’en-tête `Q:` de la partition lorsqu’il est présent,
  et met en cache les temps détectés à côté de l’audio. Réglez son niveau (20 %–200 %) dans **Paramètres → Audio, prises et stems**.
- **Essayer encore, et Comparer.** Rendez à nouveau une prise avec une série de nouvelles seeds, ou à d’autres intensités du planificateur du
  LoRA, puis jouez celles que vous cochez les unes contre les autres depuis le même point de la chanson, avec
  un volume égalisé et une écoute à l’aveugle facultative.
- **Des prises rangées dans la prise d’où elles viennent.** Les prises que font Variations, Essayer encore et Checkpoints
  sont rangées dans la prise à partir de laquelle elles ont été faites, donc un espace liste des chansons plutôt que chaque
  rendu de chacune. Un bouton qui apparaît sur la carte dès que la prise en contient les ouvre dans un
  panneau en dessous, où chacune est une prise comme les autres et peut en être sortie pour exister seule.
- **Une image pour chaque prise.** Chaque nouvelle prise reçoit une image de la chanson, affichée derrière la carte de la prise,
  en haut du panneau de prise et derrière l’éditeur (dessinée sur ce PC, elle attend que la chanson soit faite, donc elle ne la
  retarde jamais) : une description est faite à partir du titre, du style et des premiers mots, sans LLM, puis
  FLUX.2 klein, FLUX 3 klein ou FIBO 2.0 la dessine sur ce PC en quelques secondes (options d’installation ou commandes d’aide ; FLUX.2 klein 9B et
  ComfyUI FLUX 3 klein peuvent être ajoutés à la main avec des instructions pas à pas dans le guide) ou le modèle d’image du LLM externe le fait, et son arrière-plan est retiré. Le bouton **Image** de l’éditeur en fait une nouvelle ou revient
  à l’arrière-plan simple. Sans l’une ou l’autre façon de dessiner, il n’y a pas d’images.
- **Le studio artwork (A).** Façonnez l’image d’une prise : un prompt guidé (le style par défaut ou le vôtre, le titre,
  le style et les paroles dont s’inspirer, un titre lettré par le modèle, l’usure de la pochette) ou votre propre prompt envoyé tel quel ; du texte
  posé sur l’image (un titre, une ligne d’artiste et plus), avec polices, couleurs, une bordure de pochette et placement par glisser,
  modifiable après l’enregistrement et réutilisable sur les autres prises d’un espace ; l’auteur du prompt, le générateur d’images et la
  seed pour cette image ; l’import ou le téléchargement de la pochette, avec ou sans son texte. Les images précédentes restent dans
  **Pochettes précédentes**, jusqu’à douze, pour les regarder et les reprendre, texte compris. Un FLAC ou un MP3 enregistré depuis la prise
  porte la pochette et l’artiste.
- **Une bibliothèque.** Chaque prise garde sa partition, son style, ses paroles, sa seed et ses réglages, pour pouvoir être
  reproduite, retravaillée, mise en favori ou supprimée. Cherchez par titre, style, paroles ou LoRA, dans un espace ou
  dans tous. Cochez plusieurs cartes et un seul bouton les supprime toutes. Des touches uniques agissent sur la prise choisie :
  mastering, modifier, détails, normaliser, Variations, Essayer encore, favori et supprimer.
- **Un lecteur persistant dans toutes les vues.** Une vraie forme d’onde sur laquelle vous cliquez pour vous déplacer, précédente et suivante dans
  la bibliothèque (ou les passes de l’Historique des Rolls dans Jam), des sauts de dix secondes, la répétition, une boucle A–B, la vitesse et le volume, et un fondu de fin pour une prise qui s’arrête brusquement (entendu à la lecture, écrit dans un fichier enregistré), avec des raccourcis clavier. Le lecteur du bas reste visible et ininterrompu quand vous ouvrez ou fermez Jam ou l’éditeur, et un clic sur le titre en cours de lecture en bas à gauche (qui pulse pendant la lecture) vous amène toujours directement à la prise en cours de lecture — ou rouvre sa page Jam quand c’est une passe Jam qui joue. Les boutons **C**, **J** et **A** à côté activent ou désactivent la piste de clic calée sur le battement ou ouvrent la prise choisie dans Jam ou dans le studio artwork, allumés quand le clic est actif ou quand la prise a des passes Jam ou une image.
- **Playlists et coups de cœur.** Regroupez des prises dans des playlists personnalisées et parcourez vos chansons favorites dans une
  vue dédiée. Triez par titre, durée ou date d’ajout, cliquez sur le titre d’une chanson pour aller directement à son
  espace dans la bibliothèque, et lisez les morceaux directement avec des commandes qui apparaissent au survol de l’image.
- **Visualiseur audio et affichage des paroles.** Un visualiseur dépliable affiche des barres de fréquences en temps réel,
  un oscilloscope de forme d’onde ou des affichages circulaires de fréquences à côté d’une vue défilante des paroles,
  avec des thèmes de couleurs réglables — ou le logo Yeufonic lui-même, qui respire avec la musique. **Aucun**
  affiche seulement l’image de la prise, immobile, pour un ordinateur auquel les scènes animées demandent trop.
- **Prévenu quand une nouvelle version sort.** Toutes les quatre heures, l’application demande à son propre site s’il existe une version plus
  récente — une seule requête, rien d’autre ne quitte l’ordinateur. Quand il y en a une, une pastille discrète à côté de la
  version et **Rechercher des mises à jour** dans le menu proposent l’installateur (Windows) ou les deux commandes
  qui mettent à jour une copie Docker. L’une comme l’autre peut être désactivée dans les Paramètres.

<a id="jam"></a>
## Jam

Jam sert à essayer d’autres prises d’une chanson que vous avez déjà, sans arrêter la musique. Ouvrez-le depuis une prise (**Jam** dans
le panneau de prise, ou **J**), et cette prise devient le **Seed**. Jam partage le lecteur persistant du bas — ouvrir ou fermer Jam n’interrompt jamais la lecture, et un clic sur le titre qui pulse d’une passe en cours de lecture, en bas à gauche, vous ramène directement à sa page Jam depuis n’importe où dans l’application. Changez le son (genres, instruments, production et rythme,
chacun avec sa propre intensité, ou un style enregistré ou un LoRA), l’ambiance sur un pavé de Sombre à Lumineux et de Calme à Énergique, le
tempo, le chanteur (avec un bouton **Paroles** dans la ligne Chant pour retoucher les mots d’une passe, ou **Écrire les paroles** pour de nouvelles paroles), et appuyez sur **Roll**, ou sur le dé à côté pour une nouvelle seed en gardant tous les réglages. Une passe courte garde la mélodie et les accords de la chanson et les joue avec le nouveau
son, en basculant pendant que la précédente tourne en boucle. **Plan & Roll** écrit plutôt un nouvel arrangement, pour un changement plus grand que
le son. **Synchro** dans l’**Historique des Rolls** (activé par défaut dès qu’il y a deux pistes) bascule instantanément entre le Seed et n’importe quelle passe exactement au même point de la lecture (avec le bouton **Lire** de chaque carte, les boutons **Précédente / Suivante** du lecteur, **Maj+Gauche / Maj+Droite**, ou **0** pour le Seed, **1–9** pour **Passe #1–#9** et **Maj+0–9** pour **Passe #10–#19** — et associez-le à la boucle **A–B** du lecteur pour comparer une seule section). Cliquez sur une passe pour construire la suivante dessus, ouvrez-en une dans l’éditeur pour la retravailler en une prise à part entière, et rendez celle qui vous plaît en chanson complète dans votre espace :

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

Le [guide](app/static/guides/fr-FR.md#jam-jam) donne le détail.

<a id="music-videos"></a>
## Clips vidéo

Transformez une prise en clip vidéo. Dites qui chante, choisissez un look, et l’application écrit une histoire pour la
chanson, dessine ses scènes et les filme plan par plan, les lèvres du chanteur suivant les paroles. Vous pouvez lire
l’histoire, revoir chaque scène avant que quoi que ce soit ne soit filmé, et refaire un seul plan sans refaire le
reste. Des exemples se trouvent sur **[yeufonic.com/videos](https://yeufonic.com/videos/)** et sur [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M).

Il faut le moteur ComfyUI et une carte graphique NVIDIA, sous Windows, Linux ou Docker, et environ 60 Go d’espace
disque libre. Testé sur une RTX 4070 Ti SUPER avec 16 Go de mémoire vidéo, dans un PC avec 64 Go de RAM. Le modèle
vidéo est plus gros que la mémoire de cette carte, ComfyUI en garde donc une partie dans la RAM du PC. Des cartes plus
petites y arrivent aussi, mais bien plus lentement : un utilisateur a fait des clips de chansons entières sur une RTX
4060 avec 8 Go, dans un PC avec 32 Go de RAM. À titre indicatif, le clip d’une chanson de 3 minutes prend environ 30 à
40 minutes sur la carte de 16 Go, tandis que celle de 8 Go a mis environ 30 minutes par minute de chanson.

Le modèle vidéo, LTX-2.5 de Lightricks, est un téléchargement facultatif de 40 Go que l’installateur ajoute :
cochez **Music videos (LTX-2.5)** sous Windows, choisissez-le dans `yeufonic setup` sous Linux, ou lancez
`sh scripts/fetch-models.sh --videos` avec Docker. Le guide l’explique pas à pas, avec une première vidéo :
[Clips vidéo](app/static/guides/fr-FR.md#clips-vid%C3%A9o-music-videos).

<a id="style-loras"></a>
## LoRA de style

Un LoRA est un petit fichier qui oriente YuE2 vers un son : un genre, une tradition, un style de production.
Mettez-en un dans `models/loras/` et appuyez sur **Réanalyser**, ou utilisez **Installer**, et il apparaît dans la liste **LoRA
de style** des réglages de son de l’éditeur, dans les trois modes. **Télécharger** permet d’en donner un à quelqu’un
d’autre. La voici dans l’éditeur, choisie, avec ses intensités et son mot déclencheur dans le style :

[![LoRA de style](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

Ce sont généralement des fichiers publiés par d’autres, par exemple sur Hugging Face, et
le rôle de l’application est de les rendre utilisables sans savoir comment ils sont construits :

- **Deux intensités, parce qu’un LoRA a deux moitiés.** *Planificateur* façonne ce qui est joué : le plan de
  partition — forme, harmonie, phrasé — puis la musique qu’un rendu écrit à partir de lui. *Son* façonne l’audio. Pour un fichier qui
  ne contient qu’une moitié, l’autre intensité est grisée, et un fichier que ce moteur ne peut pas charger est
  signalé comme tel dans la liste plutôt que d’échouer en silence dans un rendu.
- **Le mot déclencheur est géré pour vous.** La plupart de ces fichiers font très peu si le texte du style
  ne commence pas par le mot sur lequel ils ont été entraînés. Choisir un LoRA place son déclencheur en tête du
  Style, en changer le remplace, et Aucun le retire.
- **Chacune dit ce qu’elle est.** La liste est groupée par éditeur, et chaque entrée porte la propre
  description de son auteur et ses intensités suggérées, sur l’option et dans une infobulle. Un LoRA à vous
  obtient la même chose avec un `.txt` à côté : en première ligne le nom, une ligne `Trigger:`, puis la
  description.

Le [guide](app/static/guides/fr-FR.md#lora-de-style-style-loras) donne le détail, avec des liens vers des LoRA tiers
que vous pouvez importer dans Yeufonic.

<a id="recorded-voices"></a>
## Voix enregistrées

Une voix enregistrée est la voix d’un chanteur, entraînée à partir d’enregistrements où il chante : les vôtres, ou ceux du chanteur d’un corpus. Ouvrez
**Voix** depuis le menu pour en créer une, puis choisissez-la dans le champ **Voix enregistrée** de l’éditeur, dans les trois modes. Une
prise qui l’utilise est rendue comme d’habitude ; puis son chant est séparé de l’accompagnement, rechanté dans la voix, et
remixé. Voici une voix faite des propres enregistrements de quelqu’un, entraînée, avec ses réglages et ce dont elle a appris :

[![Voix enregistrées](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

C’est facultatif. Avec Docker, cela tourne dans un conteneur à part à côté du moteur :

```sh
sh scripts/fetch-models.sh --voice      # about 1.1 GB into models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **Votre propre voix, ou le chanteur d’un corpus.** **Nouvelle voix** crée soit une voix d’enregistrements, soit une voix entraînée sur les
  chansons d’un corpus. Une voix d’enregistrements les rassemble sur sa page : **Enregistrer…** ouvre l’enregistreur intégré et ajoute
  chaque prise au fur et à mesure qu’elle est chantée, jamais autotunée ; **Importer…** prend des fichiers audio ; **Depuis la bibliothèque…** ajoute des enregistrements
  que vous avez déjà, comme un chant enregistré pour une reprise, sans les copier. Une dizaine de minutes de chant
  sur toute votre tessiture suffit largement, et la page fait le compte.
- **Seul ce qui doit être séparé l’est.** Chaque enregistrement indique s’il s’agit d’une voix seule ou d’une chanson avec
  accompagnement. Une voix seule, comme celle chantée dans l’enregistreur, est utilisée telle quelle, ce qui est plus rapide et donne une
  voix plus propre ; une chanson est d’abord séparée avec BS-Roformer.
- **Des réglages qui appartiennent à la voix, et à la prise.** **Octave** monte ou descend la voix pour un chanteur dont la
  tessiture est loin de celle de la prise, **Niveau du chant** et **Niveau des instruments** règlent l’équilibre du remix, et
  **Ressemblance** à quel point elle reste proche des sons propres au chanteur (plus haut, cela ressemble davantage à lui et peut sonner plus
  traité ; à 100 %, des mots que le chanteur n’a jamais été entendu chanter peuvent sortir déformés, et une ligne en dessous le signale).
  **Porte de fin** atténue doucement les queues de réverbération et la diaphonie discrètes en fin de phrase, **Seuil voisé** fixe le degré de certitude que doit avoir le suiveur
  de hauteur avant de chanter une trame comme une note à hauteur définie, et **Plancher tonal** marque comme non voisées les fréquences sous la note la plus
  grave du chanteur — monter **Porte de fin** (*Ferme* / *Serrée*) et **Seuil voisé** (*Stricte* / *Très strict*) supprime
  les artefacts graves, comme des grognements, à la fin des lignes chantées. Ce sont les valeurs par défaut de la voix sur sa page ; l’éditeur comme
  **Jam** affichent les treize réglages sous la voix choisie pour les changer le temps d’une prise, et un fichier de prise les contient.
- **L’écouter avant que la prise soit faite.** **Formant** rend la voix plus grande et plus grave ou plus petite et plus brillante, sa
  hauteur conservée, et **Mélange** la mélange avec le chant rendu dont elle est issue. Dans l’éditeur, **Paramètres** à côté de la
  voix choisie ouvre tout cela, et **Écouter** fait chanter à la voix une courte boucle, d’homme ou de femme, faite
  avec Yeufonic, en continu pendant que les réglages changent. **Enregistrer comme nouvelle voix…** garde ce que vous entendez comme une voix à
  part entière, qui partage le modèle. Les installations Docker reconstruisent le service de voix pour cela (`docker compose up -d --build`).
  Vos propres boucles s’ajoutent aux deux : un court enregistrement d’une voix qui chante seule et sans effets, de 15 à 30 secondes, placé dans le
  dossier `voice-loops` de la bibliothèque (`data/voice-loops` ici ; dans l’installation Windows, dans son dossier `data` sauf si
  `data_dir` en désigne un autre), est listé sous son nom de fichier (FLAC, WAV, MP3, M4A, OGG ou Opus).
- **L’entraînement attend son tour sur le GPU**, comme celui d’un LoRA, et affiche sa progression dans la pastille des tâches. Paramètres →
  *Entraînement des voix* fixe la quantité de chant dont une voix apprend, le nombre de passes et l’architecture d’entraînement (**RefineGAN**
  par défaut, avec confirmation avant de télécharger les poids s’ils ont été ignorés à l’installation, ou **HiFi-GAN**) ; le batch suit la mémoire
  du GPU. **Télécharger la voix** enregistre une voix entraînée pour la donner à quelqu’un, et **Importer une voix…** en ajoute une, ou un modèle RVC/Applio
  venu d’ailleurs (son zip, ou ses `.pth` et `.index` choisis ensemble). Une voix importée sans son index
  peut le recevoir plus tard avec **Ajouter son index…**, puisque Ressemblance s’en sert.
- **Des voix toutes prêtes.** Des voix IA d’exemple, des modèles RVC faits par d’autres, s’obtiennent sur des sites comme
  [voice-models.com](https://voice-models.com/). **Importer une voix…** prend le zip tel qu’il est téléchargé.

Le résultat est un chant converti par-dessus un accompagnement séparé, donc il ne sonne pas aussi naturel qu’un chant que YuE2 a chanté
lui-même ; des enregistrements propres et secs donnent la voix la plus propre. Dans l’installation Windows, c’est un composant de l’installateur,
**Recorded voices**, plutôt qu’un conteneur, et sur un Mac une option de l’installation (`setup.sh --voices`), où une
voix s’entraîne et chante sur le GPU du Mac.

<a id="training-a-lora"></a>
## Entraîner un LoRA

Ouvrez **Corpus** depuis le menu. L’application prépare un **corpus** : un dossier de chansons. En général, il s’agit
d’un artiste ou d’un genre à utiliser pour entraîner votre LoRA. Pour chaque morceau, le chant est
séparé, la tonalité, le tempo et les sections sont trouvés et les paroles rédigées. Vous l’exportez ensuite comme
jeu d’entraînement, et entraînez un LoRA de style dessus. **Tout lancer** fait les trois l’un après l’autre, pour
un gros corpus que vous préférez ne pas attendre. L’entraînement occupe le GPU jusqu’à la fin, et le
LoRA apparaît dans la liste LoRA de style, avec une puce de style pour chaque chanson dont il a appris. L’entraînement
enregistre aussi un checkpoint toutes les 50 étapes, replié sous son LoRA dans la liste, et le formulaire **Modifier** d’un corpus
les liste exécution par exécution, avec leur taille, pour supprimer ceux dont vous n’avez pas besoin. Chacun donne sa propre
lecture du style. Avec le LoRA choisi, **Checkpoints** à côté de **Supprimer le LoRA** fait ce que le
panneau ferait, une fois sur chacun d’eux, avec une seule seed, pour que vous puissiez les comparer à l’oreille. Pour gagner de la
place, **Checkpoints d’entraînement** dans les Paramètres peut les supprimer à la fin de l’entraînement. Pour partager un LoRA, appuyez sur **Télécharger** sous le sélecteur : le zip contient
ses puces, et l’autre personne l’ajoute avec **Installer**.

Vos corpus, un corpus par artiste ou par genre :

[![Corpus](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

Un corpus, analysé, exporté et entraîné, avec la tonalité et le tempo de chaque chanson :

[![Un corpus](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

Il fait le plus dans une chanson à partir d’un prompt, où le LoRA écrit l’air. Il fonctionne généralement le mieux avec Planificateur et Son jusqu’à
environ 0,70, mais expérimentez pour trouver le bon réglage et enregistrez-le comme valeur par défaut du LoRA. Dans une reprise, votre enregistrement fixe la mélodie, donc
vous pouvez garder Son plus près de 0,50. Le [guide](app/static/guides/fr-FR.md#corpus-et-entra%C3%AEnement-dun-lora-corpora-and-training-a-lora) explique
tout pas à pas.

Chaque chanson analysée de vos corpus est prête à être reprise : choisissez-la dans la liste des enregistrements, choisissez un
LoRA et faites le rendu, sans transcription ni extraction de paroles à attendre. Le style se remplit avec
celui avec lequel la chanson a été apprise. Voir
[Reprendre une chanson d’un corpus](app/static/guides/fr-FR.md#reprendre-une-chanson-dun-corpus-covering-a-song-from-a-corpus).

L’entraînement sur le modèle pleine qualité recommandé (BF16) demande environ 12,5 Go de mémoire GPU, surtout
pendant la préparation des chansons (le modèle INT8 basse mémoire s’entraîne avec environ 6 Go), et la fenêtre Entraîner
prévient quand il y en a moins de libre.

Le nombre d’étapes d’une exécution, et ce qu’elle peut apprendre, se règlent : voir
[Variables d’environnement](#training).

C’est activé par défaut. `TRAINING_ENABLED: "0"` sur l’application le retire, et `WITH_TRAINER=0` laisse
l’entraîneur hors de l’image du moteur.

<a id="on-windows-without-docker"></a>
## Sous Windows, sans Docker

Un petit installateur met Yeufonic en place nativement sous Windows.
Il ne demande ni Docker, ni WSL, ni droits d’administrateur. Lancer un installateur plus récent met automatiquement à jour une
installation existante, et le relancer est aussi la façon de changer la taille du modèle (voir plus bas).

**Il vous faut :**

- Windows 10 22H2 ou Windows 11, 64 bits.
- Une carte graphique NVIDIA, RTX série 30 ou plus récente, avec un pilote récent. 12 Go de mémoire vidéo sont
  recommandés, et 8 Go suffisent pour faire des chansons. Avec 6 Go ou moins, choisissez un modèle plus petit : le mode basse VRAM
  de ComfyUI, ou la taille Compact ou Low-VRAM de yue2.cpp, qui tourne sur une carte de 4 Go (voir
  [Choisir une taille de modèle](#choosing-a-model-size)). Entraîner un LoRA peut
  demander plus de VRAM : environ 12,5 Go libres pendant la préparation des chansons, donc 16 Go est le minimum pratique
  avec le modèle BF16 recommandé. Une carte de 8 Go peut servir à l’entraînement si le modèle INT8 est
  choisi à l’installation. Les cartes graphiques AMD et Intel ne sont pas prises en charge.
- 16 Go de RAM et environ 30 Go d’espace disque libre, davantage à mesure que votre bibliothèque grandit.
- Une connexion internet pour environ 27 Go de téléchargements (23 Go avec le modèle basse mémoire plus petit, voir
  [Choisir une taille de modèle](#choosing-a-model-size)), surtout les modèles. L’aperçu de la partition
  télécharge ses propres échantillons de notes au fur et à mesure qu’ils sont joués, environ 7 Mo par instrument.

L’installateur vérifie tout cela avant de télécharger quoi que ce soit.

**Installation :**

| | |
|---|---|
| [![Welcome : la carte graphique et les conditions](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Setup : le moteur, la taille du modèle et les modules](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Install : la progression et le journal de l’installation](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![Done](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **Téléchargez** `Yeufonic-Setup-<version>.exe` depuis la
   [dernière version](https://github.com/yeufonic/yeufonic/releases/latest).
2. **Lancez-le.** L’installateur n’est pas encore signé, donc Windows peut afficher *Windows a protégé votre ordinateur*.
   Choisissez *Informations complémentaires*, puis *Exécuter quand même*.
3. **Choisissez vos options.** L’installateur s’ouvre sur **Welcome**, qui nomme votre carte graphique et recommande un
   moteur et une taille de modèle pour elle. Ensuite :
   - Acceptez les conditions, et appuyez sur **Next** pour passer à **Setup**.
   - Choisissez le **moteur** : *ComfyUI* (par défaut) fait tout, entraînement de LoRA compris ; *yue2.cpp*
     est plus petit, pour les cartes graphiques avec moins de mémoire, et n’entraîne pas de LoRA (sa page Corpus liste les LoRA
     installés, pour les importer, les parcourir et les supprimer).
     [Choisir un moteur](#choosing-an-engine) explique comment décider. Pour changer plus tard, relancez l’installateur
     et choisissez l’autre : votre bibliothèque, vos réglages et vos LoRA sont conservés.
   - Choisissez la **taille du modèle YuE2** : *Full quality* (par défaut, et ce que nous recommandons) ou *Low
     memory*, un modèle plus petit pour les cartes graphiques avec peu de mémoire vidéo. Pour changer d’avis plus tard,
     relancez l’installateur et choisissez l’autre sur cette page ; il télécharge le nouveau et garde
     l’ancien, donc revenir en arrière ne télécharge rien. ComfyUI a aussi le *Low-VRAM mode*, pour les cartes de 6 à 8
     Go. Avec yue2.cpp, le même choix porte sur les tailles propres à yue2.cpp : *Standard* (Q8), coché au départ,
     *Full quality* (BF16, 7,2 Go, environ deux fois plus de mémoire vidéo), et deux pour les petites cartes, *Compact* (Q6)
     et *Low-VRAM* (Q5), qui tiennent des chansons plus courtes. [Choisir une taille de modèle](#choosing-a-model-size) explique comment décider.
   - Choisissez d’inclure ou non **Lyric drafts (Gemma 4)**. Laissez-le de côté si vous allez configurer un
     LLM externe ; cela économise un téléchargement de 8 Go (6 Go avec yue2.cpp).
   - Choisissez d’inclure ou non **FLUX.2 [klein]**, décoché au départ. Il dessine une
     image de chaque prise sur ce PC, environ 8 Go à télécharger. Laissez-le de côté si votre LLM externe peut
     les dessiner (Gemini le peut), ou si vous ne voulez pas d’images.
   - Choisissez d’inclure ou non **FIBO 2.0 (take pictures)**, décoché au départ : des images de prise
     photographiques avec son module turbo (ComfyUI uniquement, carte de 16 Go recommandée, CC BY-NC 4.0
     usage non commercial uniquement, environ 15,6 Go à télécharger).
   - Choisissez d’inclure ou non **Style LoRAs**, décoché au départ : 41 LoRA de style de leurs
     auteurs (chanson, canzone, voix bulgares, qawwali, reggae militant, J-pop, dream pop, hip-hop
     old school, instrumental arabe, rock de maqam arabe et 16 curseurs de concept), chacune avec son mot déclencheur et ses intensités suggérées, 4,2 Go à
     télécharger. Elles sont sous CC BY-NC 4.0 ; [leur dépôt](https://huggingface.co/pshields/yue2-style-loras)
     crédite chaque auteur.
   - Choisissez d’inclure ou non **Music videos (LTX-2.5)**, décoché au départ : le modèle qui filme
     les [clips vidéo](#music-videos) (ComfyUI uniquement, LTX-2.x Community License, environ 40 Go
     à télécharger). Le cocher coche aussi Gemma et FLUX.2 klein, qui écrivent l’histoire et
     dessinent les scènes.
   - Choisissez d’inclure ou non **Recorded voices**, coché au départ : entraîner la voix d’un chanteur à partir
     d’enregistrements, les vôtres ou les chansons d’un corpus, et faire chanter une prise avec elle (voir [Voix enregistrées](#recorded-voices)).
     Environ 4 Go à télécharger ; décochez-le si vous ne l’utiliserez pas.
   - Gardez ou changez le dossier. Par défaut, c’est `%LOCALAPPDATA%\Programs\Yeufonic`. Chaque partie indique si elle est
     déjà installée, et le bas de la page ce qui sera téléchargé.
4. **Attendez l’installation.** **Install Now** lance l’installation dans la fenêtre de l’installateur, avec sa progression et,
   sous **Show install log**, tout ce qu’elle fait : elle vérifie le PC, puis télécharge chaque partie depuis son propre
   éditeur et la vérifie avec sa somme de contrôle publiée. Si un téléchargement s’interrompt, relancez l’installateur :
   il reprend là où il s’était arrêté. **Cancel** arrête tout.
5. **Lancez Yeufonic** depuis la page **Done** (cochez *Launch Yeufonic when I click Finish*), le menu Démarrer ou le bureau. Il s’ouvre dans sa propre fenêtre en
   quelques secondes, pendant que le moteur finit de démarrer. Son icône se trouve près de l’horloge : cliquez dessus pour ouvrir
   la fenêtre, et faites un clic droit pour quitter. Fermer la fenêtre laisse Yeufonic tourner là, donc
   un rendu ou un entraînement continue. *Yeufonic (with console)* dans le menu Démarrer le lance avec une
   fenêtre qui rend compte de ce qu’il fait, pour quand il faut diagnostiquer quelque chose.

**Ports et dossiers :** un `settings.ini` dans le dossier d’installation les change. Créez-le avec une
section `[yue2]` et seulement les lignes dont vous avez besoin, puis relancez Yeufonic :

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

`engine_args` ajoute des options à la commande qui démarre le moteur (ComfyUI), pour quand il se comporte mal sur un PC particulier ;
son propre `--help` les liste. Laissez-le de côté sauf si vous en avez besoin. `cpp_engine_args` fait la même chose pour yue2.cpp, dont
les options sont différentes : une installation passée de ComfyUI garde ses `engine_args` pour y revenir, et yue2.cpp
ne les voit pas.

`unload_when_idle` dit quand le moteur est prié de libérer la mémoire de la carte graphique. `auto` (par défaut)
la libère après l’image d’une prise, pour que FLUX.2 klein ne reste pas chargé sous vos chansons et vos autres programmes ;
`1` la libère aussi chaque fois que le moteur n’a plus de travail, au prix d’un nouveau chargement du modèle de chanson pour la
prise suivante ; `0` ne la libère jamais.

`data_dir` est l’emplacement de la bibliothèque (par défaut, `data` dans le dossier d’installation). `import_roots`
est la liste des dossiers à partir desquels un corpus peut être construit, séparés par des virgules (par défaut, votre dossier utilisateur).
La fenêtre est le mode application de votre navigateur par défaut quand il en a un (Chrome, Edge, Brave ou Vivaldi),
et sinon celui de Microsoft Edge, fourni avec Windows. Dans les deux cas, elle utilise un profil à part,
donc rien de votre navigation n’y entre. `window = browser` ouvre plutôt Yeufonic comme un onglet ordinaire dans
votre navigateur par défaut.
Les autres réglages sont des variables d’environnement : voir [Variables d’environnement](#environment-variables).

**Mettre à jour :** lancez l’installateur plus récent. L’application vous prévient quand il y en a un : la pastille à côté de la version le télécharge
pour vous. Votre bibliothèque, vos réglages et vos modèles sont conservés, et seul ce qui a changé est téléchargé.

**Changer de moteur, de taille de modèle ou de modules :** relancez l’installateur (celui que vous avez, ou un plus récent) et faites
d’autres choix sur sa page Setup.

**Désinstaller :** utilisez *Paramètres → Applications*. Deux questions sont posées :
- **Garder votre bibliothèque ?** Vos chansons, prises, corpus et LoRA. Oui, sauf avis contraire.
- **Garder aussi les modèles téléchargés ?** Leur taille est affichée. Non, sauf avis contraire, pour que la
  place soit libérée.

Tout ce qui est gardé reste dans le dossier d’installation, et une nouvelle installation l’y retrouve, donc les modèles gardés
ne sont pas retéléchargés. Supprimer ce dossier les efface.

**Si quelque chose ne va pas :**
- **Journaux :** le dossier `logs` dans le dossier d’installation contient `install.log`, `engine.log` et
  `app.log`, et avec yue2.cpp `gemma.log` et `pictures.log` pour ses modules.
- **Réparer :** *Repair Yeufonic* dans le menu Démarrer relance l’installation.
- **Docker en même temps :** une copie Docker de Yeufonic utilise les mêmes ports et le même GPU,
  donc arrêtez l’une avant de démarrer l’autre.

<a id="requirements"></a>
## Configuration requise

- Sous Windows ou Linux, un GPU NVIDIA avec 12 Go de VRAM ou plus est recommandé, avec 16 Go de RAM système. Une carte de 8 Go
  vaut la peine d’être essayée : ComfyUI déplace ce qui ne tient pas dans la RAM système, donc ça fonctionne quand même, même si
  les petites cartes sont souvent des puces plus lentes et que les rendus prennent plus de temps. Entraîner un LoRA localement demande
  plus : en BF16, environ 12,5 Go de VRAM libres pendant la préparation des chansons, donc 16 Go de VRAM
  et 32 Go de RAM système sont le minimum pratique (le moteur place les 11,5 Go de poids de YuE2
  et les caches du jeu de données en mémoire hôte ; sous WSL2, mettez `memory=32GB` dans `.wslconfig`). Une carte de 8 Go
  peut servir à entraîner des LoRA si vous utilisez le modèle INT8. Dans tous les cas, vous pouvez toujours utiliser
  des LoRA entraînés ailleurs. Ces chiffres sont ceux de ComfyUI : pour une carte avec moins de mémoire,
  c’est le moteur yue2.cpp qu’il faut choisir (voir [Choisir un moteur](#choosing-an-engine)) ; sa taille Low-VRAM
  tourne sur une carte de 4 Go, avec des chansons plus courtes (voir [Choisir une taille de modèle](#choosing-a-model-size)).
- Docker avec le NVIDIA container toolkit, pour que les conteneurs voient le GPU.
- Un pilote NVIDIA qui prend en charge CUDA 13.0 : la première ligne de `nvidia-smi` indique `CUDA Version: 13.0` ou plus.
  Avec un pilote plus ancien, mettez `TORCH_CUDA=cu128` dans `.env` avant de construire le moteur. Tout fonctionne ainsi,
  mais le modèle basse mémoire est beaucoup plus lent (voir [Choisir une taille de modèle](#choosing-a-model-size)). Cela concerne
  ComfyUI : les images toutes prêtes de yue2.cpp demandent CUDA 13.0.
- Environ 30 Go de disque avec ComfyUI (moins avec yue2.cpp), davantage à mesure que votre bibliothèque grandit.
- Linux, ou Windows avec WSL2 ou Docker Desktop. C’est sur WSL2 que tout a été construit ; Windows avec
  Docker Desktop demande quelques réglages, plus bas.  Autrement, sous Windows, [l’installateur](#on-windows-without-docker) n’a besoin de rien de tout cela.
- Une résolution d’écran minimale de 1920x1080, même si Yeufonic fonctionne mieux sur des écrans de plus haute résolution
- La version macOS a été testée sur un Mac mini avec un M4 et 24 Go de RAM, et sur un avec un M4 Pro et 48 Go, qui fait les rendus environ deux fois plus vite.

<a id="choosing-a-model-size"></a>
## Choisir une taille de modèle

YuE2 existe en deux tailles pour ComfyUI (yue2.cpp a les siennes, décrites dans
[docs/ENGINES.md](docs/ENGINES.md)). Une installation en a une : **pleine qualité** (BF16, 7,8 Go), celle que
nous recommandons, ou **basse mémoire** (INT8, 4,0 Go), une copie plus petite pour les cartes graphiques avec peu de mémoire
vidéo. L’installateur Windows demande laquelle sur sa page Setup ; avec Docker, `sh scripts/fetch-models.sh`
télécharge la pleine qualité et `sh scripts/fetch-models.sh --int8` la basse mémoire ; l’application utilise celle qui
se trouve dans `models/checkpoints`, et c’est tout le choix qu’il y a à faire. Avec les deux fichiers présents, elle utilise la pleine qualité,
et `YUE2_CHECKPOINT=int8` dans `.env` choisit l’autre, donc une installation Docker peut garder les deux et basculer (redémarrez
avec `docker compose up -d`). Sous Windows, pour changer plus tard, relancez l’installateur et faites un autre choix
(celle que vous quittez est gardée, donc revenir en arrière ne télécharge rien). La page Paramètres ne la change pas, et **À propos** indique laquelle est utilisée.

| | Pleine qualité (BF16) | Basse mémoire (INT8) |
|---|---|---|
| Téléchargement | 7,8 Go | 4,0 Go |
| Mémoire vidéo ajoutée par un rendu | environ 8 Go | environ 5 Go |
| Entraînement de LoRA | oui (recommandé) | oui (avec le modèle INT8) |
| Son | le modèle tel que publié | une copie compressée ; à notre écoute, il sonnait bien, avec et sans le décodeur de finition de production |

**À quoi s’attendre.** Nous avons chronométré une courte chanson sur un PC : une RTX 4070 Ti SUPER (16 Go) sur un lien PCIe 3.0 x16
avec 64 Go de RAM, avec le moteur de l’installation Windows (CUDA 13.0). Pour voir ce que feraient des cartes plus petites,
le reste de la mémoire de la carte a été retenu pour que seule la quantité ci-dessous soit libre. Ce sont des mesures
uniques, donc lisez-les comme une comparaison entre les deux colonnes, pas comme des chiffres pour votre PC.

| Mémoire vidéo libre pour le moteur | Pleine qualité : écrire le plan, puis faire le rendu | Basse mémoire : écrire le plan, puis faire le rendu |
|---|---|---|
| largement (environ 13 Go) | 10 s, puis 32 s | 10 s, puis 27 s |
| environ 6 Go, une carte de 8 Go avec Windows en marche | 10 s, puis 32 s | 10 s, puis 28 s |
| environ 5 Go, une carte de 6 Go | 182 s, puis 305 s | 10 s, puis 29 s |

- **Une carte de 8 Go ou plus** a fait tourner le modèle pleine qualité à pleine vitesse ici. Le moteur déplace ce qui
  ne tient pas dans la RAM système, et un PC avec beaucoup de RAM le fait à peu de frais. Un PC avec moins de RAM, ou
  une RAM plus lente, peut ralentir plus tôt.
- **Vers 5 à 6 Go libres**, le modèle pleine qualité a ralenti d’un facteur dix ou plus, et le modèle basse mémoire
  non. C’est à cela qu’il sert.
- **La vitesse dépend du logiciel autour du modèle.** Le modèle basse mémoire a besoin de PyTorch compilé pour
  CUDA 13.0, qu’utilisent l’installation Windows comme le moteur Docker. Sur un moteur compilé pour CUDA 12.8
  (`TORCH_CUDA=cu128`, pour un pilote plus ancien), il faisait les rendus environ quatre fois plus lentement que la pleine qualité lors d’un
  test précédent sur la même carte, et **À propos** le signale.
- **Les LoRA** (l’instrumental, le décodeur de finition de production et les LoRA de style) s’appliquent par-dessus
  l’un ou l’autre modèle. Un LoRA de style et le décodeur de finition ont tourné sans erreur sur le modèle basse mémoire ;
  nous n’avons pas comparé leur son.

Notre conseil : utilisez la pleine qualité si votre carte a la place, et essayez la basse mémoire si les rendus sont lents ou
manquent de mémoire.

**Les petites cartes.** Pour une carte de 6 à 8 Go, ComfyUI a un **mode basse VRAM** : le modèle basse mémoire avec l’option
`--lowvram` de ComfyUI, les modèles déchargés dès que la file est vide, et les stems séparés sur le CPU. Choisissez-le sur
la page Setup de l’installateur Windows, avec `--low-vram` sous Linux, ou avec `sh scripts/fetch-models.sh --low-vram`
pour Docker (`--no-low-vram` le retire). En dessous, utilisez yue2.cpp, dont les tailles **Compact** (Q6) et **Low-VRAM** (Q5)
sont faites pour les cartes de 6 Go et 4 Go : elles tiennent des chansons plus courtes, et un plan trop long pour elles indique quelle part
tiendra. [docs/ENGINES.md](docs/ENGINES.md) donne le détail.

**Tourne sur des cartes de 4 Go.** Avec le moteur yue2.cpp et sa taille Low-VRAM (Q5), Yeufonic fait des chansons, des reprises et des instrumentaux sur une carte de 4 Go RTX série 30 ou plus récente : des chansons jusqu’à environ deux à trois minutes, pas d’entraînement de LoRA, et des brouillons de paroles et des images venant d’un LLM externe. Nous l’avons testé sur une carte plus grande limitée à moins de 3 Go libres ; attendez-vous à ce qu’une vraie carte de 4 Go soit plus lente.

**Face à un Mac.** Les mêmes essais (une chanson complète, un instrumental et une reprise d’un enregistrement de 3 minutes, avec les
mêmes entrées et la même seed) sur ce PC et sur un Mac mini avec un M4 Pro (GPU 20 cœurs, 48 Go), chacun avec les deux moteurs, en
multiple du temps réel : au-dessus de 1, la musique est faite plus vite qu’elle ne se joue. Encore des mesures uniques, donc lisez-les comme une comparaison.

| | RTX 4070 Ti SUPER, ComfyUI | RTX 4070 Ti SUPER, yue2.cpp | M4 Pro, ComfyUI | M4 Pro, yue2.cpp |
|---|---|---|---|---|
| Une chanson | 1.35x | 2.4x | 0.51x | 0.46x |
| Un instrumental | 0.86x | 1.0x | 0.43x | 0.53x |
| Une reprise | 1.9x | 2.9x | 0.47x | 0.44x |

Un M4 de base avec 24 Go a fait la chanson à environ 0.2x. [yeufonic.com/macos](https://yeufonic.com/macos/) donne le reste.

<a id="choosing-an-engine"></a>
## Choisir un moteur

YuE2 tourne sur l’un de deux moteurs, choisi à l’installation. **ComfyUI** est celui par défaut et fait tout ce que décrit
cette page. **yue2.cpp**, un moteur natif plus petit, est pour les cartes graphiques avec moins de mémoire : il fait des chansons,
des reprises et des instrumentaux, et avec ses modules rédige des paroles et dessine des images de prise sur votre PC, mais il
n’entraîne pas de LoRA. [docs/ENGINES.md](docs/ENGINES.md) a un tableau de ce que fait chacun,
de la façon de choisir et de changer : sur la page Setup de l’installateur Windows, ou avec Docker
(`sh scripts/fetch-models.sh --cpp`).

<a id="quick-start"></a>
## Démarrage rapide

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
# sh scripts/fetch-models.sh --videos     # aussi le modèle de clips vidéo, LTX-2.5 (40 Go, ComfyUI uniquement)
# sh scripts/fetch-models.sh --demos      # also the Starter Pack demo library (1.7 GB: takes, artwork, mastering, voice & LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # the Starter Pack again: brings back demo takes deleted or in Trash
docker compose up -d --build
```

Ouvrez ensuite <http://localhost:8090>.

Avec ComfyUI, la page ComfyUI du moteur lui-même est à <http://localhost:8189> (sous Windows, <http://localhost:8188>),
sur cette machine uniquement et sans connexion. C’est le même moteur et le même GPU que ceux de l’application : une tâche lancée là
apparaît dans la file de l’application comme venant de l’extérieur et retient celles de l’application, et son historique montre
chaque graphe que l’application a envoyé. Le guide en dit plus. Avec yue2.cpp, la même adresse est la page de test propre à yue2.cpp.

<a id="build-options"></a>
### Options de construction

Celles-ci demandent une reconstruction plutôt qu’un réglage.

| Argument de construction | Par défaut | Ce qu’il fait |
|---|---|---|
| `WITH_TRAINER` | `1` | sur le service **engine**. Intègre l’entraîneur de LoRA ; `0` le laisse de côté, et Corpus est masqué. Voir « Entraîner un LoRA » plus haut |
| `YUE2_TRAINER_REF` | commit épinglé | quel commit de ComfyUI-YuE2-Trainer utiliser, s’il est inclus |
| `COMFYUI_REF` | commit épinglé | à partir de quel commit de ComfyUI le moteur est construit. Voir Contributing pour savoir de combien il a dérivé |
| `TORCH_CUDA` | `cu130` | sur le service **engine** : la version CUDA de PyTorch. `cu130` demande un pilote qui prend en charge CUDA 13.0 ; `cu128` tourne sur des pilotes plus anciens, avec le modèle basse mémoire et Gemma bien plus lents. Lu depuis `.env` (`TORCH_CUDA=cu128`), donc une mise à jour ne le change jamais |
| `CUDA_ARCHITECTURES` | toutes les cartes récentes | seulement quand les deux serveurs de yue2.cpp sont construits ici plutôt que téléchargés tout prêts (`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`) : pour quelles générations de GPU NVIDIA construire. Le script met dans `.env` un `YUE2CPP_CUDA_ARCH` correspondant à la carte de ce PC (`89` pour une RTX 40), ce qui se construit bien plus vite que pour toutes les cartes |
| `YUE2CPP_REF` | commit épinglé | sur l’image **engine-cpp**, construite ici : quel commit de yue2.cpp construire, avec les correctifs de `engine-cpp/patches` |

Ils se règlent sous `build: args:` dans `compose.yml`, ou se passent en ligne de commande :

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

Le script de téléchargement crée aussi `data/` et `engine-state/output/`. Laissez-le faire, plutôt que de les laisser
à Docker : un dossier que Docker crée pour un montage appartient à root, et l’application ne peut alors pas y écrire sa
bibliothèque. Sous Linux, il écrit aussi vos identifiants d’utilisateur et de groupe dans `.env`, comme `APP_UID` et
`APP_GID`, et l’application tourne sous ceux-ci, donc ce qu’elle écrit vous appartient. Sans eux, elle tourne en
1000:1000. Pour les régler à la main, mettez vos `id -u` et `id -g` dans `.env` :

```sh
APP_UID=1000
APP_GID=1000
```

L’application est publiée sur le port 8090. Pour en utiliser un autre, réglez `APP_PORT` dans le même `.env`, par exemple
`APP_PORT=8095` ; l’adresse que le moteur affiche au démarrage suit.

Une installation antérieure à ces réglages écrivait ses fichiers en 1000:1000. Après les avoir réglés, donnez ces
fichiers à votre utilisateur et à votre groupe, puis lancez `docker compose up -d` :

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

Les modèles sont YuE2 (plans et rendus), SheetSage2 (transcription), Gemma 4 E4B (brouillons de paroles),
le LoRA instrumental de YuE2, ainsi que le LoRA de décodeur Realaudio et sa tête de tokenizer ; avec `--pictures`,
FLUX.2 klein 4B avec son encodeur de texte et son VAE en plus ; avec `--fibo`, FIBO 2.0 avec son module turbo,
son encodeur de texte et son VAE (ComfyUI uniquement, CC BY-NC 4.0) ; avec `--loras`, les LoRA de style. Téléchargés plus tard, le moteur les voit aussitôt :
pas de redémarrage.

Seul localhost est publié, et **il n’y a pas de connexion** : quiconque peut atteindre le port peut utiliser
l’application. Pour l’atteindre depuis d’autres machines, placez-la derrière quelque chose qui authentifie, et ajoutez le
nom ou l’adresse que vous utilisez à `ALLOWED_HOSTS` dans compose.yml, sinon l’application refuse la requête. Voir
« Autres façons de le faire tourner » plus bas.

<a id="windows-with-docker-desktop"></a>
### Windows avec Docker Desktop

Docker Desktop fait tourner les conteneurs dans le même système Linux WSL2 que WSL lui-même, donc l’application tourne
de la même façon. La mise en place autour demande du soin :

1. **Utilisez le moteur WSL 2.** Dans Docker Desktop, *Settings → General → Use the WSL 2 based engine*
   doit être activé. L’ancien moteur Hyper-V ne peut pas atteindre le GPU.
2. **Activez l’intégration WSL** pour votre distribution, dans *Settings → Resources → WSL
   Integration*, puis ouvrez un nouveau terminal. Sans elle, `docker` dans un terminal WSL ne voit pas
   le démon de Desktop. Si Docker est aussi installé dans WSL, `docker info --format
   '{{.OperatingSystem}}'` indique auquel vous parlez : Docker Desktop se nomme lui-même, l’autre
   nomme la distribution.
3. **Installez un pilote NVIDIA à jour** pour Windows. Il inclut la prise en charge de WSL ; rien n’est installé
   dans Linux. Vérifiez avec `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi`,
   qui doit afficher la carte, avec `CUDA Version: 13.0` ou plus en haut (sinon, voir Configuration requise).
4. **Donnez assez de mémoire à WSL.** Elle est plafonnée à une partie de la RAM du PC : un rendu demande environ
   14 Go, et **l’entraînement de LoRA demande 32 Go** (pour que le moteur puisse placer les 11,5 Go de poids de YuE2
   et les caches d’entraînement en RAM hôte sans que le noyau Linux tue le conteneur par manque de mémoire). Créez
   `%UserProfile%\.wslconfig` avec :

   ```ini
   [wsl2]
   memory=32GB
   ```

   Mettez au moins 14 Go pour le rendu ou 32 Go pour l’entraînement de LoRA (jusqu’à votre RAM moins 2 Go),
   puis lancez `wsl --shutdown` et redémarrez Docker Desktop.
5. **Clonez dans WSL, pas sur C:.** Ouvrez un terminal WSL (Ubuntu depuis le Store est le plus courant)
   et lancez-y le démarrage rapide. Un clone sur `C:\` fonctionne, mais les 19 Go de modèles et la bibliothèque
   passent alors par un pont lent vers Linux, et le verrouillage de SQLite est moins fiable à travers lui.
6. **Lancez le script de téléchargement dans ce terminal WSL**, ou dans Git Bash. PowerShell et l’Invite de commandes
   ne peuvent pas lancer `sh`.

Le dépôt impose des fins de ligne Unix, donc un clone sous Windows garde ses scripts exécutables. Si
`sh scripts/fetch-models.sh` affiche quand même `$'\r': command not found`, le clone a été fait avec un
réglage qui passe outre : clonez à nouveau depuis le terminal WSL.

<a id="updating"></a>
## Mettre à jour

```sh
git pull
docker compose up -d --build
```

Sous Docker Desktop (Windows), lancez-le dans votre terminal WSL, dans le dossier de Yeufonic. Vérifiez d’abord que
`docker info --format '{{.OperatingSystem}}'` indique *Docker Desktop*. S’il nomme votre distribution Linux,
`docker` parle à un autre moteur, et la mise à jour reconstruirait là-bas.

La base de données se migre d’elle-même au premier démarrage. Lisez les notes de version pour tout ce qu’il faut faire à
la main, comme un nouveau réglage dans `compose.yml`.

Pour changer de moteur, de taille de modèle ou de modules, lancez `sh scripts/fetch-models.sh` avec ce qu’il faut changer (son `--help` liste
les options), puis `docker compose up -d --build`. Windows, Linux natif et Mac : voir
[Installer, mettre à jour, changer](#install-update-change).

<a id="moving-from-yue2-studio"></a>
## Passer de YuE2 Studio

Yeufonic est YuE2 Studio renommé, donc votre bibliothèque, vos réglages, vos LoRA et vos modèles passent
tels quels.

**Sous Windows,** lancez l’installateur de Yeufonic. Il trouve YuE2 Studio et le met à jour là où il est,
dans son propre dossier, et remplace ses raccourcis et son entrée dans la liste des applications par ceux de Yeufonic. Rien n’est
retéléchargé, sauf ce qui a changé.

**Avec Docker,** clonez Yeufonic à côté de votre dossier YuE2 Studio et déplacez vos affaires :

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

Le script déplace `data/`, `models/`, `engine-state/` et votre `compose.override.yml`. Il réutilise
l’image du moteur plutôt que de la reconstruire. Une fois Yeufonic démarré avec votre bibliothèque,
le dossier YuE2 Studio peut être supprimé.

<a id="using-it"></a>
## L’utiliser

Le **[guide](app/static/guides/fr-FR.md)** couvre tout ce que fait l’application, organisé selon ce que vous
cherchez à faire : écrire une chanson, reprendre un enregistrement, les instrumentaux, les voix, les LoRA
de style, les stems, la bibliothèque et que faire quand quelque chose ne va pas.

Il est aussi dans l’application elle-même, dans le menu en haut à gauche, ou à
<http://localhost:8090/guide> — c’est là qu’il est le plus utile, puisque les mots déclencheurs et les intensités des LoRA
sont des choses dont vous avez besoin en travaillant dans l’éditeur.

Comment il est construit — les deux conteneurs, comment l’application pilote ComfyUI, ce que YuE2 fait à l’intérieur, les
LLM et l’API, avec des schémas — se trouve dans **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

<a id="settings"></a>
## Paramètres

Appuyez sur **Yeufonic** en haut à gauche. Les paramètres sont stockés sur le serveur, donc ils vous suivent dans
n’importe quel navigateur et survivent à une reconstruction.

| Paramètre | Ce qu’il fait |
|---|---|
| Format audio de sortie | FLAC (par défaut), WAV ou MP3 à 320 kbit/s. Le format avec lequel commencent les stems ; ils peuvent en choisir un autre à ce moment-là. **Enregistrer** d’une prise commence avec ce qu’il a enregistré la dernière fois |
| Langue | La langue des textes de l’application : la langue du navigateur (par défaut, la plus proche des quinze), ou l’une de English (US), English (UK), 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Nederlands, Français, Italiano, Русский, Español (España), Español (Latinoamérica), Português (Brasil) ou Português (Portugal). Les traductions sont automatiques. Vos titres, styles et paroles restent tels que vous les avez écrits. Le guide suit la langue là où il a été traduit, aussi automatiquement. La page se recharge pour en changer |
| Thème | Studio (chaud et sombre, par défaut), Sombre, Clair, Comme l’ordinateur (sombre ou clair, comme le système) ou Contraste élevé |
| Style de l’interface | Studio Ardoise (par défaut) : les trois colonnes de l’éditeur chacune dans sa propre couleur, et Corpus et Voix sous forme de cartes avec une zone de filtre, une barre des chansons incluses de chaque corpus, et chaque voix marquée selon sa provenance. Classique garde l’ancien aspect. L’un comme l’autre va avec n’importe quel thème |
| Normaliser à | Le volume auquel une prise normalisée est amenée : −16, −14 (par défaut) ou −11 LUFS |
| Serveur MCP | Désactivé par défaut. Activez-le pour permettre à un agent IA sur cet ordinateur d’utiliser Yeufonic : voir [Utiliser Yeufonic depuis un agent IA](app/static/guides/fr-FR.md#utiliser-yeufonic-depuis-un-agent-ia-mcp-using-yeufonic-from-an-ai-agent-mcp) |
| Modèle de séparation des stems | Le modèle avec lequel une séparation commence |
| Utiliser le GPU pour les stems et les paroles | Activé par défaut. La séparation d’un chant et l’écoute de ses mots tournent sur le GPU du moteur quand il a Demucs et Whisper, dans sa file à côté des rendus ; désactivé, ou pendant l’entraînement d’un LoRA, c’est le CPU qui s’en charge. Avec yue2.cpp, c’est toujours le CPU |
| Dossier d’enregistrement des stems | Où les stems sont écrits. Il doit se trouver dans le dossier des données |
| Images des prises | Activé par défaut, là où quelque chose peut les dessiner : FLUX.2 klein, choisi à l’installation, ou un LLM externe dont le fournisseur propose un modèle d’image. **Dessinées par** choisit entre les deux (ce PC d’abord, car il ne coûte rien), **Décrites par** ce qui écrit le prompt d’image, à partir du titre, du style et des paroles de la prise, un **Style artistique** et, si vous le souhaitez, **Votre propre prompt** pour le guider (Gemma sur ce PC par défaut là où il est installé, sinon la prise elle-même sans LLM ; ou le LLM externe), et **Modèle d’image** lequel des modèles du fournisseur dessine, quand c’est lui qui dessine. **Seulement sur demande** n’en fait aucune de lui-même, et on peut toujours en faire une pour n’importe quelle prise ; **Pas d’images** là où rien ne peut dessiner, en disant comment en avoir |
| LLM externe et paroles | Choisissez entre Gemma local sur GPU ou une API externe compatible OpenAI pour la rédaction des paroles, l’analyse des corpus et la transcription audio. Évite la charge en VRAM du GPU. Une API sans facturation activée (comme l’offre gratuite de Google Gemini) est recommandée si possible pour éviter des frais d’utilisation |
| Stockage | Ouvre la fenêtre Stockage (ci-dessous). Elle contient aussi trois réglages : **Checkpoints d’entraînement**, gardés par défaut ou supprimés à la fin de l’entraînement ; **Copies de travail des chansons du corpus**, retirées par défaut à la fin de l’analyse d’une chanson ; et **Jeux d’entraînement**, gardés par défaut ou retirés à la fin de l’entraînement |

La feuille des paramètres est générée à partir d’une spécification sur le serveur, donc un nouveau réglage est un
changement côté serveur uniquement.

<a id="storage"></a>
### Stockage

Un corpus prend beaucoup de place, et une partie n’est plus nécessaire ensuite. **Paramètres → Stockage** montre où se trouve
la place (prises, corpus, enregistrements, stems, voix, LoRA, les modèles, les dossiers du moteur) et, pour chaque corpus,
ce qu’il contient. Au-dessus, il liste ce qui peut être **rendu** : des fichiers que Yeufonic a faits en chemin et peut refaire.
Chaque élément dit ce qu’il est et ce que coûte sa suppression, et rien n’est supprimé tant que vous ne l’avez pas coché et
confirmé. Ce qu’il peut lister :

- **Les copies de travail faites pendant l’analyse des chansons.** Des copies que le moteur lit (la chanson sans ses tags,
  une copie avec du silence ajouté pour le transcripteur, un court extrait pour son style). Les supprimer ne coûte rien ;
  elles sont refaites si la chanson est analysée à nouveau.
- **Les copies déjà envoyées au moteur**, et les copies, chez le moteur, des jeux d’entraînement terminés. Rien que vous remarqueriez
  non plus.
- **Le jeu d’entraînement d’un corpus.** Ses chansons réécrites en FLAC sans perte, plus lourdes que les originaux.
  Le LoRA entraîné dessus n’est pas touchée et reste dans la liste LoRA de style ; seul un nouvel entraînement de ce corpus
  a besoin du jeu, donc vous appuyez d’abord sur **Exporter** pour le réécrire, ce qui prend quelques minutes.
- **Les checkpoints d’entraînement d’un corpus.** Les étapes qu’un entraînement a enregistrées en chemin. Chacune est une entrée de la
  liste LoRA de style que vous pouvez choisir pour de nouvelles prises. Une fois supprimées, ces entrées disparaissent de la liste et ne
  peuvent plus être choisies ; le LoRA fini reste et continue de fonctionner.
- **Les chants séparés enregistrés en WAV.** Les chansons analysées maintenant gardent leur chant séparé en FLAC, le même
  audio dans environ moitié moins de place. Un bouton **Convertir en FLAC** fait de même pour les WAV que vous avez déjà : il
  convertit chacun, vérifie que le FLAC se décode exactement en le même audio, et seulement alors supprime le WAV
  (un fichier qui ne passe pas la vérification est laissé tel quel). Cela tourne en arrière-plan et peut être arrêté.
- **Les fichiers de travail des clips vidéo.** Chaque plan est gardé à côté de sa vidéo terminée pour pouvoir être
  refait seul. Les vidéos elles-mêmes ont leur propre liste en dessous, **Clips vidéo** : chaque vidéo de chaque prise,
  avec sa taille, pour en supprimer beaucoup d’un coup ou seulement leurs plans. Une vidéo terminée n’est supprimée que
  si vous la supprimez.
- **Ce dont une voix a appris.** Le chant séparé de chaque chanson et les extraits sur lesquels une voix enregistrée s’est entraînée, gardés
  pour les écouter sur sa page. La voix n’en a pas besoin ; ses propres enregistrements ne sont pas touchés.

Vos prises, vos chansons, vos enregistrements, les LoRA finis et les modèles ne sont jamais proposés à la suppression. Un corpus en cours d’entraînement, d’export ou d’analyse est affiché mais ne peut pas être
touché avant d’avoir fini. La fenêtre permet aussi de choisir ce qui est rangé **automatiquement** : les copies
de travail sont retirées à la fin de l’analyse de chaque chanson (activé par défaut, puisque rien ne les relit), et vous pouvez
faire retirer le jeu d’entraînement à la fin de l’entraînement, supprimer les checkpoints à la fin de l’entraînement, et retirer ce dont une voix
a appris une fois qu’elle est entraînée (tous désactivés par défaut). Une voix qui utilise un enregistrement de la bibliothèque pointe vers lui
plutôt que d’en garder une copie.

Docker garde ses propres images et son cache de construction hors du projet, donc la fenêtre Stockage ne les couvre pas ;
`docker system df` montre ce qu’ils occupent.

<a id="things-worth-knowing-about-yue2"></a>
## Ce qu’il est bon de savoir sur YuE2

- **Les deux nœuds doivent être en mode `full` pour garder une progression d’accords.** Le mode `melody` de SheetSage2
  retire les symboles d’accords, et YuE2 invente alors sa propre harmonie. `melody` n’est meilleur que si vous
  voulez que l’accompagnement suive librement un nouveau style.
- **Les tags entre crochets dans la zone des paroles orientent le modèle et ne sont pas chantés.** `[Genre: ...]` et
  `[Chorus: bigger]` entrent dans le conditionnement. Mesuré : ajouter `[Genre: Indie Folk, Chamber
  Pop]` a fait passer un plan de mi mineur à mi bémol et changé les accords, tandis que la mélodie n’a gagné aucune
  note pour les syllabes du tag.
- **Changer un mot change l’air.** Le planificateur lit toutes les paroles avant d’écrire une note,
  donc une seed ne donne le même plan que pour les mêmes paroles. Pour garder un air, chantez sa partition avec les
  nouvelles paroles au lieu d’écrire un nouveau plan.
- **La durée est un plafond, pas une cible.** `max_duration` tronque ; il n’étire jamais. La vraie
  durée vient de la partition : mesures x temps par mesure x 60 / tempo a prédit le rendu final
  à environ 5 pour cent près sur six prises. L’application affiche cette estimation sous la partition.
- **Un auteur de partition bouclera volontiers quatre mesures pendant toute une chanson.** Utilisez *Harmonie* pour les accords
  et *Variété du plan* pour la mélodie et la structure, ou corrigez l’harmonie à la main.
- **La variété du plan, c’est surtout la pénalité de répétition.** Elle pousse contre chaque token utilisé récemment,
  accords comme notes de mélodie. La température compte peu entre 0,55 et 1,0. Mesuré sur
  des plans seuls (8 par cran, deux chansons inventées) :
  - **De calme à audacieux :** le vocabulaire d’accords est environ multiplié par trois tandis que la mélodie reste dans deux
    octaves.
  - **Avec une pénalité de 1,08**, la mélodie s’étend jusqu’à cinq octaves et saute de registre entre les
    sections ; *quirky* et *wild* restent donc en dessous.
  - **Un garde-fou garde les réglages plus libres chantables** (avec ComfyUI) : le planificateur écrit moins souvent un
    changement de mesure en cours de chanson, une voix de plus de deux octaves ou très grave, et des doubles altérations.
  - **Trop casse la partition :** les en-têtes de voix sont aussi des tokens. Un ancien *wild* (température
    1,25, pénalité 1,18) a cassé 6 plans de test sur 6.

  Un plan qui sort illisible malgré tout (pas de partie chantée, une ligne qui couvre plusieurs octaves, une
  métrique qui ne cesse de changer, une chanson où rien n’est chanté, ou un plan qui s’étire sur des minutes) est réécrit une fois avec une nouvelle seed. Si cela échoue aussi, il est marqué
  en échec, avec une raison, au lieu d’être stocké et rendu.
- **Les modèles ont leurs propres licences**, distinctes de ce code. Voir Licence plus bas.

<a id="layout"></a>
## Organisation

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
## Où se trouvent les fichiers

Le dossier des données nomme les choses d’après ce qu’elles contiennent, donc il se lit sans la base de données.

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

Un nom de dossier se termine par l’identifiant de la prise, ce qui distingue deux prises du même nom.
`take.json` contient la seed et la date qu’affiche la carte, donc un dossier copié hors de la bibliothèque
dit toujours d’où il vient.

<a id="backups"></a>
## Sauvegardes

Tout ce qui compte est sous `data/` : les sources importées, les prises rendues, les stems
et la base de données. Copiez ce dossier et vous avez la bibliothèque. Les partitions et les réglages sont dans la
base de données, donc une prise est reproductible à partir d’elle.

`data/tmp/` et `data/models/` peuvent être laissés de côté : l’un est vidé au démarrage et l’autre se retélécharge.
De même pour les fichiers `*.peaks.json`, reconstruits quand une prise est jouée, et les
`*.vocals.flac` à côté des enregistrements, séparés à nouveau la prochaine fois que les paroles sont extraites. Copiez la base de données
pendant que l’application est arrêtée, ou avec `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`, pour que la copie
soit cohérente.

<a id="other-ways-to-run-it"></a>
## Autres façons de le faire tourner

L’application et le moteur sont des services séparés qui communiquent par HTTP et WebSocket, donc ils n’ont pas
besoin d’être sur la même machine. `ENGINE_URL` est le seul réglage qui compte (avec `ENGINE_KIND=yue2cpp`
pour yue2.cpp).

- **Une seule machine** (ce fichier) : le plus simple, et ce que fait le démarrage rapide.
- **L’application sur un NAS, le moteur sur la machine GPU** : garde la bibliothèque et l’interface toujours disponibles, même quand la
  machine de rendu est en veille. Utilisez `compose.split.yml` pour l’application. Sur la machine GPU, publiez le
  port du moteur sur le réseau local plutôt que sur 127.0.0.1, et réglez `ENGINE_URL` dessus. Réglez
  `ALLOWED_HOSTS` sur les noms par lesquels vous atteignez le NAS.
- **Docker Desktop sous Windows** : fonctionne, avec les réglages de *Windows avec Docker Desktop*
  plus haut. Il publie les ports sur l’hôte Windows, donc d’autres appareils peuvent atteindre l’interface dès que
  `ALLOWED_HOSTS` les nomme.
- **Linux natif, sans conteneurs** : l’installateur `.run` (voir [Installer, mettre à jour, changer](#install-update-change)).
  Ou lancez-le à la main depuis une copie du dépôt :
  installez ComfyUI avec les nœuds YuE2, ou construisez le serveur de yue2.cpp avec les correctifs de
  `engine-cpp/patches` et réglez `ENGINE_KIND=yue2cpp`, et pointez `ENGINE_URL` dessus. Installez
  `requirements.txt`, ffmpeg et demucs, puis lancez l’application depuis le dépôt avec
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090`. Sans ces deux
  variables, l’application cherche `/data` et affiche sa version comme inconnue.

Quel que soit votre choix, l’application vérifie le moteur toutes les deux secondes, et démarre sans lui. Un
nœud ou un modèle manquant apparaît dans l’en-tête au lieu de faire échouer un rendu.

<a id="environment-variables"></a>
## Variables d’environnement

Des réglages qui ne sont pas dans le panneau Paramètres de l’application. Avec Docker, ajoutez-les sous `environment:` du service
**app** dans `compose.override.yml`, que les mises à jour n’écrasent jamais, puis redémarrez.
Le plus simple est de partir de l’exemple, qui contient tous les réglages ci-dessous en commentaire, avec une ligne pour
chacun, et des exemples de montage de votre musique :

```sh
cp compose.override.yml.example compose.override.yml
```

Puis décommentez ce dont vous avez besoin. Un réglage seul ressemble à ceci :

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

Les valeurs sont lues une fois, au démarrage.

**Sous Windows, sans Docker,** ce sont des variables d’environnement Windows ordinaires :

1. Quittez Yeufonic : faites un clic droit sur son icône près de l’horloge et choisissez **Quit**. Fermer la fenêtre le laisse tourner.
2. Ouvrez Démarrer, tapez *variables d’environnement*, et choisissez **Modifier les variables d’environnement pour votre compte**.
3. Sous *Variables utilisateur*, appuyez sur **Nouvelle**. Saisissez le nom, par exemple `TRAIN_MIN_STEPS`, et la
   valeur, par exemple `600`, puis **OK** deux fois.
4. Relancez Yeufonic depuis le menu Démarrer ou le bureau.

Ou dans PowerShell, `setx TRAIN_MIN_STEPS 600`, puis lancez Yeufonic. Pour revenir à la valeur par défaut,
supprimez la variable. L’installation Windows règle elle-même le dossier de la bibliothèque, les dossiers à partir desquels un corpus peut être
construit, et les ports : changez-les plutôt dans son `settings.ini` (voir
[Sous Windows, sans Docker](#on-windows-without-docker)). `ENGINE_URL`, `ENGINE_OUTPUT_DIR` et
`TRAINING_ENABLED` y sont fixes.

<a id="the-app"></a>
### L’application

| Variable | Par défaut | Ce qu’elle fait |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | les dossiers à partir desquels un corpus peut être construit, séparés par des virgules, comme chemins dans le conteneur. Chacun demande un montage de volume en lecture seule ; `compose.override.yml.example` a des exemples. `./data/corpus` est toujours proposé |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | les noms d’hôte par lesquels la page peut être atteinte. Ajoutez un nom ou une adresse du réseau local quand vous publiez le port ; `*` désactive la vérification |
| `ENGINE_URL` | `http://127.0.0.1:8188` | où le moteur répond. Changez-le quand le moteur tourne sur une autre machine |
| `ENGINE_KIND` | `comfyui` | de quel moteur il s’agit : `comfyui`, ou `yue2cpp` pour le serveur de yue2.cpp (`compose.cpp.yml` le règle). Voir Choisir un moteur |
| `PICTURES_URL` | non défini | avec yue2.cpp, où répond le serveur de stable-diffusion.cpp (`compose.cpp.yml` le règle). Non défini, les images ne sont pas dessinées sur ce PC |
| `GEMMA_URL`, `GEMMA_MODEL` | non défini, `gemma4:e4b-it-qat` | avec yue2.cpp, où Ollama répond avec Gemma, et quel modèle (`compose.cpp.yml` règle l’adresse). Non définies, les fonctions de Gemma sont désactivées |
| `ENGINE_OUTPUT_DIR` | non défini | le dossier de sortie du moteur, monté dans l’application. Les rendus en sont retirés dès que l’application a sa copie |
| `MAX_UPLOAD_MB` | `2048` | le plus gros enregistrement que vous pouvez importer, en mégaoctets. Le moteur a son propre plafond, `ENGINE_MAX_UPLOAD_MB` sur le service du moteur, réglé à la même valeur : augmentez les deux ensemble |
| `STEMS_ON_GPU` | `1` | `0` garde les stems, la séparation du chant et l’écoute des paroles sur le CPU quoi que disent les Paramètres |
| `STEMS_THREADS` | la moitié des CPU | threads torch pour la séparation sur le CPU |
| `STEMS_JOBS` | 4, ou un quart des CPU | segments demucs traités à la fois. Un utilise environ 1,8 Go et 2,5x le temps réel, quatre utilisent 3,7 Go et 3,6x. Le plafond de 2 Go de la configuration séparée demande 1 ici, ou un plafond relevé |
| `WEAK_RENDER_DB` | `-24` | le niveau moyen, en dB, en dessous duquel une prise est marquée *Rendu faible* |
| `DEFAULT_CAP` | `360` | la durée maximale, en secondes (10 à 900), avec laquelle commence une nouvelle prise tant que **Durée maximale d’une nouvelle prise** n’est pas changé dans les Paramètres. La durée maximale d’une prise planifiée monte quand même pour accueillir un plan plus long |
| `PEAK_GUARD` | `1` | avec un moteur qui a la protection des crêtes, un rendu dont les crêtes saturaient est baissé autour d’elles avant d’être enregistré. `0` la retire |
| `PEAK_CEILING_DB` | `-0.5` | le plus haut qu’une crête peut atteindre avec la protection active, en dB sous la pleine échelle |
| `YUE2_CHECKPOINT` | non défini | quel modèle YuE2 l’application demande au moteur : `bf16`, `int8`, ou un nom de fichier. Non défini, elle utilise le modèle pleine qualité s’il est installé, sinon celui en basse mémoire. Mettez-le dans `.env` (`YUE2_CHECKPOINT=int8`) ou dans `compose.override.yml`. Voir Choisir une taille de modèle |
| `UNLOAD_WHEN_IDLE` | `auto` | si le moteur est prié de décharger ses modèles dès qu’aucun travail GPU n’attend plus. `auto` le fait après l’image d’une prise sur n’importe quel GPU (sauf si une autre image suit), pour que FLUX.2 klein ne reste pas en mémoire vidéo sous les chansons, les stems de l’application et les autres programmes ; et sur un Mac, où le GPU partage la mémoire de l’ordinateur, dès que le travail du GPU s’épuise. `1` dès qu’il s’épuise, `0` jamais, même pas après une image. La tâche suivante recharge ses modèles. Mettez-le dans `.env` (`UNLOAD_WHEN_IDLE=1`) |
| `VOICE_URL` | `http://voice:8190` dans `compose.yml` | où répond le service de voix, pour les voix enregistrées. Il ne tourne qu’avec `COMPOSE_PROFILES=voice` dans `.env` ; tant qu’il ne répond pas, l’application masque les voix enregistrées. Voir Voix enregistrées |
| `VOICE_WARM` | `1` (le réglage propre au service de voix) | le service de voix sépare et chante le chant d’une prise dans son propre processus, qui reste chargé entre les prises. `0` lance chacun comme un script à part, comme avant la 0.0.73 : plus lent, et rien du service de voix ne reste en mémoire entre les prises |
| `VOICE_KEEP_PARTS` | `1` | garde les deux moitiés d’une prise chantée par une voix telles qu’elles ont été mixées, le chant dans la voix et l’accompagnement dessous, dans un dossier `voice` à côté de l’audio de la prise (`vocal.flac`, `backing.flac` ; 24 bits, ensemble elles donnent la prise finie) afin que le bus Chant du rack de mastering puisse façonner la voix et équilibrer les niveaux en direct. Réglez sur `0` pour les supprimer après le mixage, ou récupérez l’espace des dossiers existants dans Paramètres → Stockage |
| `TRAINING_ENABLED` | `1` | les corpus et l’entraînement de LoRA ; `0` les retire de l’application. L’entraînement demande aussi `WITH_TRAINER` sur le moteur. Voir Entraîner un LoRA |
| `DATA_DIR` | `/data` | la bibliothèque. Seulement nécessaire sans les conteneurs |

<a id="training"></a>
### Entraînement

Combien de temps une exécution s’entraîne et combien elle peut apprendre. Une **étape** s’entraîne sur deux chansons ; une **passe** a
vu chaque chanson du corpus une fois. Les exécutions plus longues collent davantage au corpus et, passé un certain point,
le copient plutôt que son style. Les checkpoints sont gardés, donc une exécution allée trop loin peut être
réécoutée à une étape antérieure avec **Checkpoints**.

| Variable | Par défaut | Ce qu’elle fait |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | le moins d’étapes qu’obtient une exécution. Les petits corpus ont besoin de ce plancher : dix passes sur 14 chansons ne font que 150 étapes |
| `TRAIN_PASSES` | `10` | passes sur chaque chanson. Un corpus assez grand pour plus d’étapes que le plancher obtient celles-ci : 60 chansons donnent 600 |
| `TRAIN_STEPS` | non défini | un nombre d’étapes fixe pour chaque exécution, à la place des deux ci-dessus |
| `TRAIN_CHECKPOINT_EVERY` | `50` | étapes entre les checkpoints qu’une exécution enregistre |
| `TRAIN_MAX_MINUTES` | `auto` | quelle part de chaque chanson sert à l’entraînement, depuis son début, en minutes. `auto` la calcule à partir de la mémoire libre de la carte graphique quand un corpus est exporté et quand l’entraînement commence, et ne descend jamais sous 3,5, ne dépasse jamais 6 ni la chanson la plus longue : environ 5,5 sur une carte de 16 Go. Préparer une chanson pour l’entraînement la tient entière sur le GPU, donc si cela manque de mémoire, mettez un nombre plus bas (`3.5`, par exemple). La fenêtre Journaux montre ce qui a été choisi |
| `TRAIN_MAX_TOKENS` | `auto` | le contexte du Planificateur : il apprend chaque chanson entière, comme une seule séquence, et laisse de côté toute chanson trop longue pour lui. `auto` le dimensionne sur la chanson la plus longue après la coupe (au moins 8192, au plus 16384) ; un nombre le fixe. Il coûte peu en soi : le temps et la mémoire suivent la longueur réelle des chansons |
| `TRAIN_RANK_PLANNER` | `64` | ce que peut contenir la moitié Planificateur, qui façonne la mélodie et la structure. Plus haut peut capter davantage, et donne un fichier plus gros qui surapprend plus facilement |
| `TRAIN_RANK_DECODER` | `32` | la même chose pour la moitié Son |
| `TRAIN_DECODER_STEPS` | `1000` | étapes pour la moitié Son, quelle que soit la taille du corpus |

<a id="troubleshooting"></a>
## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| L’en-tête indique *Moteur hors ligne* | le conteneur du moteur ne tourne pas | `docker compose up -d engine`, puis lisez `docker compose logs engine` (avec yue2.cpp, le service est `engine-cpp`) |
| L’en-tête indique *Le moteur ne peut pas démarrer : pilote trop ancien* | le pilote NVIDIA ne prend pas en charge CUDA 13.0, pour lequel le moteur est construit | mettez à jour le pilote, ou mettez `TORCH_CUDA=cu128` dans `.env` et lancez `docker compose up -d --build` |
| L’en-tête nomme un nœud manquant | ComfyUI a été mis à jour et un nœud renommé (ComfyUI uniquement) | comparez `app/templates/*.json` avec `/object_info` |
| torchaudio n’arrive pas à charger son extension | torch, torchvision et torchaudio ont divergé | ils sont épinglés ensemble dans les deux Dockerfiles ; gardez-les ainsi |
| `docker compose build` se bloque sans rien afficher | le plugin buildx manque | installez `docker-buildx` pour votre Docker |
| Le moteur tourne mais ne voit pas de GPU | le conteneur n’a pas accès au GPU | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` doit afficher la carte |
| Une tâche échoue avec *the GPU ran out of memory* | un autre programme utilise le GPU, la carte est petite, ou la chanson est longue | fermez les autres travaux GPU, baissez la durée maximale, ou pour l’entraînement laissez de côté les chansons les plus longues ; voir Configuration requise |
| Une tâche échoue avec *the engine stopped during this job* | le moteur a planté et redémarré | `docker compose logs engine` dit pourquoi |
| **Écrire le plan de partition** est grisé dans Instrumental | le LoRA n’est pas dans `models/loras` | `sh scripts/fetch-models.sh`, puis `docker compose restart engine` (yue2.cpp le voit sans redémarrage) |
| **Écrire les paroles** est grisé | Gemma n’est pas dans `models/text_encoders` ; avec yue2.cpp, son module Gemma n’est pas installé | `sh scripts/fetch-models.sh`, puis `docker compose restart engine` ; avec yue2.cpp, `sh scripts/fetch-models.sh --cpp --gemma`, puis `docker compose up -d` |
| **Corpus** ne liste que des LoRA, sans Nouveau corpus ni entraînement | `TRAINING_ENABLED` vaut `0`, ou le moteur a été construit avec `WITH_TRAINER=0`, ou le moteur est yue2.cpp, qui n’entraîne pas : Corpus liste alors les LoRA de style installés, pour les importer, les parcourir, les télécharger ou les supprimer | remettez les deux à `1`, reconstruisez le moteur si c’était le second ; voir « Entraîner un LoRA » plus haut. Pour entraîner, passez à ComfyUI |
| L’en-tête indique que le checkpoint manque | ni `yue2_3b_bf16.safetensors` ni `yue2_3b_int8_convrot.safetensors` n’est dans `models/checkpoints` (ComfyUI ; yue2.cpp sans son modèle ne démarre pas, et son journal le dit) | `sh scripts/fetch-models.sh` (avec yue2.cpp, `--cpp`), puis `docker compose restart engine` |
| **Rendre cette partition** et **Écrire un nouveau plan** sont grisés | aucune partition de prise n’est dans l’éditeur | appuyez sur **Partition** sur une prise de la bibliothèque, ou écrivez un plan |
| L’application redémarre, et son journal dit qu’elle ne peut pas ouvrir la base de données | `data/` appartient à root, parce que Docker l’a créé | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`, avec vos identifiants comme `APP_UID` et `APP_GID` dans `.env` |
| La page indique *This host name is not allowed* | vous l’avez atteinte par un nom absent de `ALLOWED_HOSTS` | ajoutez ce nom ou cette adresse à `ALLOWED_HOSTS` dans compose.yml |
| Le curseur Harmonie est grisé | l’image du moteur est plus ancienne que l’application et n’a pas de nœud `yue2_harmony` (avec yue2.cpp, pas de correctif d’harmonie) | `docker compose up -d --build` |
| L’installateur s’arrête avec *Cannot reach https://pypi.org* | le site des paquets Python est bloqué ou très lent depuis votre réseau | appuyez sur **Retry** ; si cela échoue encore, réglez la variable d’environnement `PIP_INDEX_URL` sur un miroir de PyPI avant de lancer l’installateur (sous Windows dans *Modifier les variables d’environnement système*), et les installateurs natifs y récupèrent les paquets Python |
| Les mots chinois, japonais ou coréens s’affichent comme des cases vides | le navigateur n’a pas de police pour eux : courant sur un bureau Linux | installez les polices Noto CJK (`fonts-noto-cjk` sur Debian et Ubuntu, `google-noto-sans-cjk-fonts` sur Fedora), puis rechargez la page |

<a id="contributing"></a>
## Contribuer

Vous travaillez sur le code plutôt que de le faire tourner ? [CONTRIBUTING.md](CONTRIBUTING.md) décrit le
fonctionnement par branches et instances de test, les vérifications à lancer, l’épinglage du moteur et la façon dont une version est
publiée.

<a id="credits"></a>
## Remerciements

- YuE2 par HKUST M-A-P. Poids sous CC BY-NC 4.0.
- SheetSage2 et MERT2 par la même équipe, pour la transcription.
- [Le LoRA instrumental de YuE2](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras), le LoRA
  realaudio et sa tête de tokenizer, et le pack de régularisation pour l’entraînement, par Mothersuperior. CC BY-NC 4.0. Les installateurs les récupèrent
  depuis une copie inchangée, [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies),
  avec les dépôts de l’auteur en secours.
- [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) par Google, pour les brouillons de paroles (avec yue2.cpp, depuis
  [la bibliothèque d’Ollama](https://ollama.com/library/gemma4)). Apache 2.0.
- [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) par Black Forest Labs, avec
  Qwen3 4B comme encodeur de texte, pour les images des prises, quand il est choisi. Apache 2.0.
- [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) par Lightricks, pour les clips vidéo, quand vous l’ajoutez.
  LTX-2.x Community License.
- Les LoRA de style proposés à l’installation, par becausereasons, storagejuju, atomtanstudio et ntc-ai, rassemblés sans modification
  dans [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), dont le README crédite chacun.
  CC BY-NC 4.0.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) comme moteur. GPL-3.0.
- [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) par ServeurpersoCom comme autre moteur, avec nos correctifs.
  MIT. Ses [modèles YuE2 GGUF](https://huggingface.co/Serveurperso/YuE2-GGUF) par Serveurperso, CC BY-NC 4.0, récupérés
  d’abord depuis une copie inchangée, [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies).
- [Ollama](https://github.com/ollama/ollama), pour faire tourner Gemma à côté de yue2.cpp. MIT.
- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) par leejet, pour dessiner les images des prises à côté de
  yue2.cpp, avec [Qwen3 4B en GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) par Unsloth comme encodeur de texte.
  MIT ; l’encodeur sous Apache 2.0.
- [Demucs](https://github.com/facebookresearch/demucs) par Meta pour les stems. MIT.
- [Applio](https://github.com/IAHispano/Applio) (ainsi que l’architecture RVC, les encodeurs de contenu Spin-v2/ContentVec/HuBERT, le suiveur de hauteur RMVPE et les poids préentraînés HiFi-GAN/RefineGAN) pour l’entraînement et la conversion des voix enregistrées, copiés à l’identique sur [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models). MIT.
- [pymss](https://github.com/KitsuneX07/pymss) par KitsuneX07, fourni avec RVC, ainsi que le modèle vocal BS-Roformer
  de viperx et le modèle Mel-Band RoFormer Karaoke de aufr33/viperx pour la séparation vocale et les stems karaoké. MIT.
- [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms) par Meta AI (CC BY-NC 4.0) associé à
  [uroman](https://github.com/isi-nlp/uroman) par Ulf Hermjakob / USC ISI (Apache 2.0) pour l’alignement multilingue
  des paroles sur la forme d’onde.
- [Discogs-EffNet](https://essentia.upf.edu/models.html) et ses classifieurs, du Music Technology Group de l’Universitat Pompeu Fabra, pour entendre le style
  d’un enregistrement. CC BY-NC-SA 4.0.
- [abcjs](https://github.com/paulrosen/abcjs) par Paul Rosen et Gregory Dyke, pour la notation sur portée.
  MIT, intégré dans `app/static/` pour fonctionner hors ligne.

<a id="license--copyright"></a>
## Licence et droits d’auteur

Copyright (c) 2026 Paul Shields. Tous droits réservés.

Le code de ce dépôt est concédé sous licence pour un usage personnel et non commercial gratuit selon le [contrat de licence logicielle Yeufonic](LICENSE.md). Pour une licence commerciale, contactez yeufonic@paulshields.com.

Les modèles d’IA que fait tourner ce logiciel ne font pas partie de ce dépôt ; ils sont téléchargés directement auprès de leurs créateurs respectifs et sont régis par leurs propres licences et conditions d’utilisation (résumées dans [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Il vous appartient de consulter les conditions des modèles en amont et de vous assurer que leur utilisation, ainsi que toute distribution ou monétisation de l’audio généré, respecte ces licences.
