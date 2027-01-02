<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Canciones completas con una partitura editable, hechas con YuE2 en tu propia GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-es.svg" alt="canciones desde un prompt · versiones de tus grabaciones · instrumentales · LoRAs de estilo: entrena las tuyas o impórtalas · voces: entrena las tuyas o impórtalas · stems y masterización" width="100%"><br>
  <img src="docs/readme/chip-engines-es.svg" alt="dos motores: ComfyUI o yue2.cpp" width="50%"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-es.svg" alt="ejemplos en yeufonic.com" width="50%"></a><br>
  <a href="app/static/guides/es-ES.md#jam-jam"><img src="docs/readme/chip-jam-es.svg" alt="jam: prueba otros estilos o voces en tu toma y cambia entre ellos al instante" width="50%"></a><a href="app/static/guides/es-ES.md#armon%C3%ADa-vocal-vocal-harmony"><img src="docs/readme/chip-harmony-es.svg" alt="armonías: hasta 6 armonías superpuestas en cualquier toma con voz" width="50%"></a><br>
  <a href="app/static/guides/es-ES.md#pistas-de-karaoke-experimental-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-es.svg" alt="karaoke: quita la voz principal y canta con la letra en pantalla" width="50%"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-es.svg" alt="videoclips: un cantante interpreta tu toma en escenas que cuentan una historia" width="50%"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=versi%C3%B3n&labelColor=17121f&color=7b5cff" alt="versión"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=descargas&labelColor=17121f&color=b04dff" alt="descargas"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=estrellas&labelColor=17121f&color=d94dc4" alt="estrellas"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=%C3%BAltimo%20commit&labelColor=17121f&color=ff4d94" alt="último commit"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/licencia-personal%2C%20no%20comercial-fb923c?style=flat-square&labelColor=17121f" alt="licencia: personal, no comercial"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <b>Español</b> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="Mira en YouTube el recorrido de cuatro minutos por Yeufonic" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">Mira en YouTube el recorrido de cuatro minutos por todas las funciones (1440p)</a> — toda la música del vídeo se creó localmente en Yeufonic.</sub>
</p>

<p align="center">⭐ <b>¿Te gusta Yeufonic?</b> <a href="https://github.com/yeufonic/yeufonic">Dale una estrella en GitHub</a>: ayuda a que otras personas lo encuentren.</p>

---

> Esta página es una traducción automática del [README en inglés](README.md). La guía está en español en la aplicación (Menú → Guía) y aquí: **[guía en español](app/static/guides/es-ES.md)**. Las capturas de pantalla muestran la aplicación en inglés.

Una interfaz web para [YuE2](https://github.com/multimodal-art-projection/YuE), el modelo musical
abierto. Escribe una canción a partir de un prompt o haz una versión de tu propia grabación. Crea un LoRA local entrenado con
una colección de música. En ambos casos edita la partitura y después separa los stems del resultado.

- **Canción desde un prompt:** escribe un plan de partitura a partir de un estilo y una letra, edítalo y renderízalo.
- **Elige tu motor:** ComfyUI con los nodos de YuE2, o yue2.cpp (GGUF) para GPU más pequeñas.
- **Versiona una grabación:** transcribe tu canción, cambia su melodía y sus acordes y renderiza una versión nueva. O haz una versión de una de tus propias tomas, con su partitura y su letra.
- **Instrumentales:** construye la estructura sección a sección o toca la partitura de una grabación.
- **Graba una melodía:** cántala, tararéala o tócala con un instrumento, y desarrolla unos pocos compases en una canción entera.
- **Importación MIDI para versiones e instrumentales:** edición MIDI con piano roll y SF2.
- **Piano roll:** dibuja una melodía o tócala en un teclado MIDI o en el del ordenador, edita la melodía, el instrumento y los acordes por capas, y deja que YuE2 escriba el resto de la canción.
- **Un estilo a partir de una grabación:** **Extraer el estilo** oye el género, los instrumentos, el ambiente y el tempo de una canción y escribe el estilo por ti.
- **LoRAs de estilo:** usa los publicados o, con el motor ComfyUI, entrena los tuyos a partir de una carpeta de canciones.
- **Voces grabadas:** entrena una voz a partir de tu propio canto o del cantante de un corpus, y haz que cualquier toma se cante con ella (Docker y Windows); consulta [Voces grabadas](#recorded-voices).
- **Jam:** dale otra vuelta a tus tomas sin parar la música: cambia el sonido, el ambiente, el tempo o el cantante, lanza pasadas cortas que conservan la melodía y los acordes de la canción, y quédate con la que te guste; consulta [Jam](#jam).
- **Reproducir mientras se renderiza:** una canción nueva empieza a sonar mientras el resto aún se está creando, para que puedas detener la que no te guste sin esperar.
- **Refinar:** quita de cualquier toma los artefactos que puede dejar un render neuronal (chirridos, silbidos, un brillo vidrioso, siseo), y compara el original, la toma refinada y lo que se quitó, con un espectrograma y bucles que siguen los ajustes mientras los cambias; consulta [Refinar](app/static/guides/es-ES.md#refinar-refine).
- **Karaoke (experimental):** genera pistas de acompañamiento para versiones sin voz principal o convierte cualquier stem `instruments` separado en una toma de karaoke, fíltralas por separado en la biblioteca, alinea las letras directamente a la forma de onda vocal en más de 1.130 idiomas con **Sincronizar con el audio** (MMS-FA + uroman), canta con el visualizador **Karaoke** (incluyendo una señal opcional de **Voz guía** con un fader de balance estilo mesa de mezclas al pasar el cursor) y exporta **vídeos MP4 de karaoke** sincronizados con fondos personalizados, títulos y cuentas atrás; consulta [Pistas de karaoke](app/static/guides/es-ES.md#pistas-de-karaoke-experimental-karaoke-backing-tracks-experimental).
- **Letras:** créalas a partir de una frase o extráelas de una grabación.
- **Dúos:** asigna un hombre, una mujer o ambos a cualquier verso de la letra, y la melodía se escribe donde canta esa voz.
- **Videoclips:** haz un vídeo de cualquier toma: un cantante cuyos labios siguen la letra, escenas que cuentan una historia y cortes a tiempo con la música, todo hecho en tu propio PC (tarjeta NVIDIA, motor ComfyUI); consulta [Videoclips](#music-videos).
- **Idiomas:** la aplicación y su guía de usuario en quince idiomas, traducidas automáticamente: inglés (EE. UU. y Reino Unido), chino simplificado y tradicional, japonés, coreano, alemán, neerlandés, francés, italiano, ruso, español (España y Latinoamérica) y portugués (Brasil y Portugal).
- **Rack de masterización vintage:** una tira de canal esqueumórfica con buses **Master** y **Voz** (balance de volumen en vivo entre voz y acompañamiento y botón Solo, con reutilización automática de las mitades conservadas de voces grabadas o de los stems separados), un EQ de estilo 1073, un ecualizador paramétrico de siete bandas sobre un espectro en directo, un compresor 76-LN, **501 Chorus Echo** (delay de cinta multicabezal con Sound-on-Sound y sincronización BPM, chorus estéreo BBD y reverb de tanque de 3 muelles), un ampliador estéreo, **Reverb de mastering 480L** y un limitador 670 con calidez de válvulas.
- **Espacio 3D:** un módulo del rack de masterización que coloca una toma a tu alrededor en auriculares, desde la mezcla o stem a stem, y la guarda para auriculares o como 5.1 (FLAC o AC-3) para altavoces envolventes.
- **Un servidor MCP (desactivado por defecto):** deja que un agente de IA como Claude Code haga canciones, versiones e instrumentales, las cante con tus voces grabadas, añada armonía vocal, las pruebe de otras formas, haga jams con ellas, les ponga imágenes, las reúna en listas y ordene la biblioteca, con tus propias palabras. Consulta [Usar Yeufonic desde un agente de IA](app/static/guides/es-ES.md#usar-yeufonic-desde-un-agente-de-ia-mcp-using-yeufonic-from-an-ai-agent-mcp).
- **Stems:** divide cualquier toma en voz, batería, bajo y más, o en voz y una pista de acompañamiento, usando el Demucs clásico o el **RoFormer** opcional (BS-RoFormer y Mel-Band RoFormer Karaoke para conservar los coros), y convierte un stem `instruments` directamente en una toma de karaoke.
- **Para un DAW:** guarda una toma como un único zip con su audio, stems, MIDI, partitura y tabla de acordes.
- **Una biblioteca:** espacios, favoritas y los ajustes de cada toma guardados para poder volver a hacerla.
- **Un panel de toma y un editor:** el panel de la izquierda muestra cómo se hizo la toma seleccionada, y una ventana
  grande, en tres columnas o por pasos, es donde se hacen y se cambian las tomas.
- **Arte para las canciones:** crea portadas de canciones y álbumes con modelos locales (Flux.2, Gemma) o, para más calidad, conecta tu propia API de LLM externo.
- **Windows sin Docker:** un instalador que lo configura todo de forma nativa, para quienes
  prefieren no usar Docker.
- **macOS:** una imagen de disco para Macs con Apple silicon que lo configura todo de forma nativa y funciona en la
  GPU del Mac a través de Metal, con cualquiera de los dos motores, entrenamiento de LoRAs, LoRAs de estilo y voces grabadas. Es mucho
  más lento que una tarjeta NVIDIA: consulta
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Linux nativo:** instala Yeufonic sin Docker. Consulta **[Linux nativo](app/static/guides/es-ES.md#native-linux)**.
- **Docker (Linux y Windows WSL2):** instala y ejecuta Yeufonic en Docker. Consulta **[Inicio rápido](#quick-start)**.
- **[Instalar, actualizar, cambiar](#install-update-change):** el único paso para cada cosa, en todas las plataformas.
- **LoRAs de ejemplo y canciones generadas con Yeufonic:**  **[ejemplos](https://yeufonic.com/examples/)**

Todo funciona en una sola máquina, en dos partes: la aplicación y el motor. Con Docker son dos
contenedores; el instalador de Windows ejecuta esas mismas dos partes de forma nativa. Sin nube y sin cuentas; un
LLM externo para las letras es opcional.

    navegador  ->  app  (este proyecto)                 http://localhost:8090
                     |
                     v
                   motor  (ComfyUI + los nodos de YuE2, o yue2.cpp)  controla la GPU

<a id="install-update-change"></a>
## Instalar, actualizar, cambiar

| | Instalar | Actualizar | Cambiar el motor, el tamaño del modelo o los complementos |
|---|---|---|---|
| **Windows** | Ejecuta `Yeufonic-Setup-<version>.exe` de la [última versión](https://github.com/yeufonic/yeufonic/releases/latest) ([más](#on-windows-without-docker)) | Ejecuta el instalador más reciente. La aplicación te lo ofrece cuando hay uno | Vuelve a ejecutar el instalador y elige otra cosa |
| **Linux nativo** | Ejecuta `yeufonic-<version>-linux-x86_64.run` de la [última versión](https://github.com/yeufonic/yeufonic/releases/latest) ([más](app/static/guides/es-ES.md#native-linux)) | Ejecuta el `.run` más reciente | `yeufonic setup` |
| **Mac** | Arrastra `Yeufonic.app` de la imagen de disco a Aplicaciones ([más](https://yeufonic.com/macos/)) | Arrastra la aplicación más reciente encima | Sal de Yeufonic y luego ejecuta `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` con lo que quieras cambiar, como `--engine yue2cpp` |
| **Docker** | `git clone`, `sh scripts/fetch-models.sh`, `docker compose up -d --build` ([más](#quick-start)) | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` con lo que quieras cambiar, como `--cpp` o `--low-vram`, y luego `docker compose up -d --build` |

Una actualización conserva tu biblioteca, tus ajustes, LoRAs, modelos y elecciones, y solo descarga lo que ha cambiado.

Si te gusta usar esta aplicación, dale una ⭐️, y si quieres invitarme a un café, usa [Buy Me a Coffee](https://buymeacoffee.com/dynamohum).

<a id="what-it-looks-like"></a>
## Así se ve

Versionar una grabación: la ventana del editor en su página Partitura, con la partitura transcrita y su tabla
de acordes:

[![Versionar una grabación](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

La biblioteca a todo el ancho de la ventana con tarjetas amplias, y el panel de toma a la izquierda mostrando cómo se hizo la toma
seleccionada. Las tarjetas son más anchas, con sitio para ver más del título y del prompt; pasa el ratón por encima del título, los ajustes o el
prompt de una tarjeta para leerlo entero. Se empieza con tarjetas compactas, y la flecha junto al panel
lo pliega:

[![Diseño amplio](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

Lo mismo con el tema **Claro**, uno de los cinco de Configuración → Tema:

[![Tema claro](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

Escribir una canción a partir de un prompt, en las tres columnas del editor:

[![Escribir una canción](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

Escribir un instrumental, con la estructura construida sección a sección:

[![Instrumental](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

Masterizar una toma:

[![Masterizar una toma](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

Armonía vocal en las palabras que elijas: una tercera por encima en casi todo un estribillo, una tercera por debajo solo al final de sus
versos:

[![Armonía vocal en palabras elegidas](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Organizar listas y canciones que te gustan: reúne tus tomas favoritas en colecciones propias, recorre las pistas marcadas como favoritas, ordena las columnas haciendo clic en sus cabeceras y salta directamente al espacio de cualquier pista en la biblioteca:

[![Listas](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

Para oír lo que hace, hay canciones de ejemplo en **[examples](examples/)**, hechas con LoRAs de estilo
entrenadas en la aplicación. Se reproducen en esa página, y los MP3 se pueden descargar.

<a id="what-it-does"></a>
## Qué hace

- **Versiona una grabación.** Sube una canción, transcríbela una vez, edita la melodía y los acordes, y renderiza.
  O elige una canción de uno de tus corpus: su análisis ya tiene la partitura y la letra.
  O una de tus propias tomas (Guardar → **Usar como grabación**), con su partitura y su letra, sin ocupar espacio extra.
  También vale un archivo de vídeo: su sonido se guarda como grabación.
  La transcripción se guarda en caché por grabación, así que al volver a renderizar se pasa directamente a la música.
- **Oye lo que canta la grabación.** Una versión necesita letra. **Extraer la letra** separa la voz,
  la escucha y coloca los versos bajo las secciones de la partitura. Se hace cuando lo pides, no
  cada vez. La voz se separa, y se oyen sus palabras, en la GPU cuando el motor tiene Demucs y Whisper; si no, en la CPU.
  Configura Yeufonic para usar un LLM externo y conseguir aún más precisión.
- **Canción desde un prompt.** Escribe un plan de partitura a partir de un estilo y una letra, léelo, repáralo y renderízalo.
  Un plan nuevo cuesta segundos, así que descartar una mala melodía sale barato.
- **Jam.** Prueba otras tomas de una canción terminada sin parar la música: cambia su sonido, ambiente, tempo o
  cantante, lanza pasadas cortas que conservan su melodía y sus acordes, y quédate con la que te guste. Consulta [Jam](#jam).
- **La misma melodía, otra letra.** Cambia la letra de una toma que te guste, deja marcado **Conservar esta melodía**,
  y su partitura se canta con la nueva letra como una toma nueva con la misma semilla. Un plan nuevo sería una melodía nueva.
- **O sin ninguna partitura.** La opción *Sin partitura* del Modo canta la letra sin plan: YuE2 escribe la melodía y los acordes
  mientras canta, como hacía el YuE original, para una canción que se mueve de forma distinta a una planificada.
- **Armonía vocal.** YuE2 canta una sola línea. Elige voces de armonía para las secciones que quieras (una tercera por encima en los
  estribillos, por ejemplo, y una sexta por debajo), ajusta el nivel de cada voz y su posición de izquierda a derecha, y escucha una sección antes
  de quedártela; en una toma terminada, elige incluso las palabras exactas que canta cada voz. *Doblaje* es la voz principal doblada, como
  lo haría una copia en cinta, y una sección puede separar las dos, la principal a la izquierda y el doblaje a la derecha; la propia voz principal se puede
  bajar o subir y mover a izquierda o derecha. Una canción o versión nueva las recibe al
  renderizarse; una toma terminada da una toma nueva con ellas. Las
  canta la propia voz de la toma o, en una toma con una voz grabada, la de YuE2. O escribe la armonía nota a nota en
  la pista de Armonía del piano roll, solo en las palabras que quieras. Cada voz de armonía puede ser un stem propio, para un
  DAW. Consulta *Armonía vocal* en la guía.
- **Elige lo atrevidos que son los acordes.** YuE2 tiende a escribir un único bucle de cuatro acordes para toda una
  canción. El control Armonía, de Familiar a Fuera de tono, empuja al planificador hacia acordes que no acaba
  de usar, sin romper la estructura de la canción.
- **Instrumentales.** Un tercer modo: entran estilo y estructura, sale una canción sin voz. Construye la
  estructura sección a sección, marca la duración de cada sección o deja que YuE2 decida. Se usa junto con
  el LoRA ar_lora_inst_v3abc_comfyui.safetensors de Mothersuperior. O elige una grabación, y su
  partitura se toca, con sus secciones, y cualquier melodía cantada la toca un instrumento.
- **Crea letras y estilos con un LLM.** Di de qué trata la canción y elige una estructura para **Escribir letra**,
  o escribe una idea breve en el cuadro Estilo y pulsa **Escribir estilo** para ampliarla a un prompt de estilo musical
  rico y detallado (subgénero, instrumentos, ritmo, tempo, producción, ambiente y voz). Ambos usan Gemma 4 en local o el
  LLM externo configurado en Configuración.
- **Elige la interpretación.** Seis formas de renderizar la misma partitura, de Ajustada a Amplia, y
  **Variaciones** renderiza una toma en las demás, para que las compares de oído.
- **Elige la voz.** Unos chips fijan femenina, masculina o dúo y un carácter de voz. YuE2 no tiene ningún
  parámetro de voz, así que los chips escriben en el texto del estilo, y la toma conserva la elección.
- **Ajusta una toma al detalle.** Un panel **Avanzado** en el editor fija, por toma, la tonalidad y el tempo a los que
  se mueve el plan, los pasos de difusión del render, los hábitos de acordes del planificador, y el volumen y el
  fundido del archivo final. **Restablecer valores** los devuelve a su estado inicial.
- **Entrena un LoRA con tus propias canciones.** Prepara un corpus a partir de una carpeta de canciones, de un artista,
  de un género o de unos pocos artistas parecidos, y entrena con él un LoRA de estilo. Funciona mejor en una
  canción desde un prompt, donde el LoRA escribe la melodía. Consulta «Entrenar un LoRA» más abajo.
- **Canta una toma con una voz grabada.** Entrena una voz con grabaciones de alguien cantando —las tuyas, cantadas en la
  grabadora integrada, o el cantante de un corpus— y una toma que la use se renderiza como siempre; luego su voz se
  separa y se vuelve a cantar con esa voz sobre el resto. Opcional: funciona en su propio contenedor (consulta «Voces
  grabadas» más abajo).
- **Escucha cada paso del entrenamiento de un LoRA.** Un entrenamiento guarda un checkpoint cada 50 pasos.
  **Checkpoints** renderiza la misma canción una vez con cada uno, con una sola semilla, como tomas con el nombre de
  su paso. Cada uno tiene su propio gusto en melodía y estructura, sin perder el estilo y el sonido
  con los que se entrenó el LoRA.
- **Apóyate en un LoRA de estilo.** Deja archivos entrenados por otras personas en `models/loras/` y elige uno
  de una lista, con intensidades separadas para la partitura y el sonido. Consulta «LoRAs de estilo» más abajo.
- **Lee la partitura de tres formas.** Ampliar abre un editor a tamaño completo, con buscar y reemplazar acordes
  al lado, y tres vistas debajo: una tabla de acordes, notación real en pentagrama y la letra con los acordes de cada
  sección. Los símbolos de acorde van entre comillas dobles. Corrige uno en todas partes con buscar y
  reemplazar, o edita a mano cualquier acorde suelto en la partitura.
- **Escucha un plan y expórtalo.** La pestaña **Notación** de la ventana Partitura reproduce el plan tal como lo has
  editado, resaltando la nota en la que está y tocando cada línea con un instrumento que nombra el estilo
  —una guitarra, un piano, cuerdas, un sintetizador—, y batería cuando el estilo la pide. **Descargar
  MIDI** guarda la partitura para un DAW, una pista por parte: las líneas de voz e instrumento, los
  acordes con su bajo, y la batería cuando el estilo la pide, cada una con su instrumento General MIDI.
- **Graba una melodía tuya.** Canta o tararea a un micrófono (con autotune opcional), o toca una
  melodía con un instrumento, como una guitarra, en una interfaz de audio, con metrónomo, cuenta previa y
  monitorización por auriculares (para el menor retardo, usa en su lugar la monitorización sin latencia de tu propia interfaz
  de audio). **Desarrollar en canción completa** hace que YuE2 escriba una canción entera alrededor de esos pocos compases,
  con tu melodía en cada estribillo, cantada por la voz que elijas, con la letra que escribas o crees.
- **Importación y escucha de MIDI.** Suelta un archivo Standard MIDI (`.mid`, `.midi`) en el modo
  Versión para generar tomas distintas, a menudo sorprendentes, de melodías originales. La aplicación separa las pistas en
  melodía vocal, acompañamiento y acordes, extrae la letra incrustada y ofrece una escucha de alta fidelidad
  con FluidSynth y SoundFonts General MIDI incluidas (`.sf2`).
- **Stems.** Extrae voz, batería, bajo, otros y, opcionalmente, guitarra y piano, en la GPU en la
  cola del motor cuando tiene Demucs; si no, en la CPU. O divide solo en voz e
  instrumentos, para una pista de acompañamiento.
  Descárgalos uno a uno o en un zip.
- **Espacios.** Separa las tomas por proyecto: un espacio por canción, por álbum o para bocetos. Crea,
  renombra y elimina espacios, y mueve una toma de uno a otro.
- **Valores de muestreo a mano.** La Variedad del plan y la Interpretación fijan el muestreo del modelo por ti; Avanzado+ →
  Muestreo permite fijar a mano temperature, top_p, top_k y repetition_penalty para cualquiera de las dos etapas, valor a valor.
- **Notas en las tomas.** Guarda unas palabras tuyas en cualquier toma: para qué es, la parte que conservar, qué cortar. La
  búsqueda encuentra tomas por sus notas, y el archivo de receta de una toma lleva su nota.
- **La receta de una toma como archivo.** Guarda la letra, la partitura, las semillas y los ajustes de una toma como un archivo pequeño, solo o junto
  al audio y, en una versión, su grabación, e impórtalo como la misma toma en cualquiera de los dos motores: para conservar una receta o
  compartirla con otro usuario de Yeufonic. Una versión guardada con su grabación llega entera, enlazada a esa grabación,
  y la armonía vocal de una toma viaja con ella.
- **Guarda una toma como vídeo.** Una toma con imagen se puede guardar como MP4 que muestra la imagen durante toda
  la canción, y que las apps de mensajería como WhatsApp envían y reproducen como vídeo y no como archivo.
- **Guarda una toma para un DAW.** Un zip con la toma en WAV de 24 bits, sus stems, la partitura en MIDI y ABC, una
  tabla de acordes con el tempo y la tonalidad, y la receta, para seguir en un DAW.
- **Pista de clic con seguimiento de pulso (C).** Activa o desactiva **C** junto al reproductor (o pulsa **C**) para oír
  un clic de caja china en directo siguiendo el ritmo real de la toma (con los tiempos fuertes acentuados), o marca
  **Incluir pista de clic** en **Guardar** para incluir un MP3 alineado desde 0:00 en tu descarga (en un zip junto a
  FLAC, WAV, MP3 o Vídeo, añadido directamente al zip de **Para un DAW**, o guardado por sí solo si no hay ningún
  formato seleccionado). Funciona en la CPU con Beat This! (MIT), resuelve la ambigüedad de tempo 2× / ½× con la
  cabecera `Q:` de la partitura cuando está presente y guarda los pulsos en caché junto al audio. Ajusta su nivel
  (20%–200%) en **Configuración → Audio, tomas y stems**.
- **Probar más, y Comparar.** Renderiza de nuevo una toma como una serie de semillas nuevas, o con otras intensidades
  del planificador del LoRA, y luego reproduce las que marques unas contra otras desde el mismo punto de la canción, con
  el volumen igualado y una escucha a ciegas opcional.
- **Tomas guardadas dentro de la toma de la que salieron.** Las tomas que hacen Variaciones, Probar más y Checkpoints
  se guardan dentro de la toma a partir de la que se hicieron, así que un espacio lista canciones y no cada
  render de cada una. Un botón que aparece en la tarjeta cuando la toma contiene alguna las abre en un
  panel debajo, donde cada una es una toma como cualquier otra y se puede sacar para que quede por sí sola.
- **Una imagen para cada toma.** Cada toma nueva recibe una imagen de la canción, que se muestra detrás de la tarjeta de la toma,
  encima del panel de toma y detrás del editor (si se dibuja en este PC, espera a que la canción esté hecha, así que nunca
  la retrasa): se crea una descripción a partir del título, el estilo y las primeras palabras, sin LLM, y luego
  FLUX.2 klein, FLUX 3 klein o FIBO 2.0 la dibuja en este PC en unos segundos (opciones de instalación o comandos auxiliares; FLUX.2 klein 9B y
  ComfyUI FLUX 3 klein se pueden añadir a mano con instrucciones paso a paso en la guía), o lo hace el modelo de imagen del LLM externo, y se le quita el fondo. El botón **Imagen** del editor hace una nueva o vuelve
  al fondo liso. Sin ninguna forma de dibujar, no hay imágenes.
- **El estudio de artwork (A).** Da forma a la imagen de una toma: un prompt guiado (el estilo por defecto o el tuyo, el título,
  el estilo y la letra de los que partir, un título rotulado por el modelo, desgaste de funda) o tu propio prompt enviado tal cual; texto
  sobre la imagen (un título, una línea de artista y más), con fuentes, colores, un borde de funda y arrastrar para colocar,
  que sigue siendo editable después de guardarlo y se puede usar en las demás tomas de un espacio; el redactor de prompts, el generador de imágenes y la
  semilla de esta imagen; subir o descargar la portada, con o sin su texto. Las imágenes anteriores quedan en
  **Portadas anteriores**, hasta doce, para verlas y recuperarlas, con texto y todo. Un FLAC o MP3 guardado desde la toma
  lleva la portada y el artista.
- **Una biblioteca.** Cada toma conserva su partitura, estilo, letra, semilla y ajustes, para poder
  reproducirla, rehacerla, marcarla como favorita o eliminarla. Busca por título, estilo, letra o LoRA, en un espacio o
  en todos. Marca varias tarjetas y un botón las quita todas. Teclas sueltas actúan sobre la toma elegida:
  masterización, editar, detalles, normalizar, Variaciones, Probar más, favorita y eliminar.
- **Un reproductor persistente en todas las vistas.** Una forma de onda real en la que haces clic para saltar, anterior y siguiente por
  la biblioteca (o por las pasadas del historial de Rolls en Jam), saltos de diez segundos, repetición, bucle A–B, velocidad y volumen, y un fundido de salida para una toma que termina de golpe (se oye al reproducir y se escribe en un archivo guardado), con atajos de teclado. El reproductor inferior sigue visible y sin interrupciones cuando abres o cierras Jam o el editor, y hacer clic en el título que suena abajo a la izquierda (que late mientras suena audio) siempre te lleva directamente a la toma que se está reproduciendo, o vuelve a abrir su página de Jam cuando suena una pasada de Jam. Los botones **C**, **J** y **A** a su lado activan o desactivan la pista de clic con seguimiento de pulso o abren la toma elegida en Jam o en el estudio de artwork, y se iluminan cuando está activa o cuando la toma tiene pasadas de Jam o una imagen.
- **Listas y canciones que te gustan.** Agrupa tomas en listas propias y recorre tus canciones favoritas en una
  vista dedicada. Ordena por título, duración o fecha de incorporación, haz clic en el título de cualquier canción para ir directamente a su
  espacio en la biblioteca, y reproduce pistas directamente con controles que aparecen al pasar sobre la imagen.
- **Visualizador de audio y letra en pantalla.** Un visualizador ampliable muestra barras de frecuencia en tiempo real,
  un osciloscopio de forma de onda o vistas circulares de frecuencia junto a una hoja de letra desplazable,
  con temas de color configurables, o la propia marca de Yeufonic respirando con la música. **Ninguno**
  muestra solo la imagen de la toma, quieta, para un ordenador al que las escenas en movimiento le pesan demasiado.
- **Aviso cuando sale una versión más nueva.** Cada cuatro horas la aplicación pregunta a su propio sitio si existe una versión
  posterior: una sola solicitud, nada más sale del ordenador. Cuando la hay, una discreta píldora junto a la
  versión y **Buscar actualizaciones** en el menú ofrecen el instalador (Windows) o los dos comandos
  que actualizan una copia Docker. Ambas cosas se pueden desactivar en Configuración.

<a id="jam"></a>
## Jam

Jam sirve para probar otras tomas de una canción que ya tienes, sin parar la música. Ábrela desde una toma (**Jam** en
el panel de toma, o **J**), y esa toma es la **Semilla**. Jam comparte el reproductor inferior persistente: abrir o cerrar Jam nunca interrumpe la reproducción, y hacer clic en el título que late de una pasada en reproducción, abajo a la izquierda, te devuelve directamente a su página de Jam desde cualquier parte de la aplicación. Cambia el sonido (géneros, instrumentos, producción y ritmo,
cada uno con su propia intensidad, o un estilo guardado o un LoRA), el ambiente en un pad de Oscuro a Luminoso y de Tranquilo a Enérgico, el
tempo, el cantante (con un botón **Letra** en la fila de Voz para retocar palabras en cada pasada, o **Escribir letra** para una letra nueva), y pulsa **Roll**, o el dado de al lado para una semilla nueva conservando todos los ajustes. Una pasada corta conserva la melodía y los acordes de la canción y los toca con el nuevo
sonido, y cambia a ella mientras la anterior suena en bucle. **Plan & Roll** escribe en su lugar un arreglo nuevo, para un cambio mayor que
el sonido. **Sincronizar** en el **Historial de Rolls** (activado por defecto en cuanto hay dos pistas) cambia al instante entre la Semilla y cualquier pasada en exactamente el mismo punto de la reproducción (con el botón **Reproducir** de cada tarjeta, los botones **Anterior / Siguiente** del reproductor, **Mayús+Izquierda / Mayús+Derecha**, o **0** para la Semilla, **1–9** para la **Pasada #1–#9** y **Mayús+0–9** para la **Pasada #10–#19**; combínalo con el bucle **A–B** del reproductor para comparar una sola sección). Haz clic en cualquier pasada para construir la siguiente sobre ella, abre una en el editor para retocarla hasta convertirla en una toma propia, y renderiza la que te guste como canción completa en tu espacio:

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

La [guía de usuario](app/static/guides/es-ES.md#jam-jam) tiene los detalles.

<a id="music-videos"></a>
## Videoclips

Convierte una toma en un videoclip. Di quién canta, elige un estilo, y la aplicación escribe una historia para la
canción, dibuja sus escenas y las filma plano a plano, con los labios del cantante siguiendo la letra. Puedes leer la
historia, revisar cada escena antes de que se filme nada y volver a hacer cualquier plano sin repetir el resto. Hay
ejemplos en **[yeufonic.com/videos](https://yeufonic.com/videos/)** y en [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M).

Necesita el motor ComfyUI y una tarjeta gráfica NVIDIA, en Windows, Linux o Docker, y unos 60 GB libres en el disco.
Se ha probado en una RTX 4070 Ti SUPER con 16 GB de memoria de vídeo, en un PC con 64 GB de RAM. El modelo de vídeo es
mayor que la memoria de esa tarjeta, así que ComfyUI guarda una parte en la RAM del PC. Las tarjetas más pequeñas
también pueden con él, pero mucho más despacio: un usuario ha hecho vídeos de canciones completas en una RTX 4060 con
8 GB, en un PC con 32 GB de RAM. Como orientación, un vídeo para una canción de 3 minutos tarda unos 30 a 40 minutos
en la tarjeta de 16 GB, mientras que la de 8 GB tardó unos 30 minutos por cada minuto de canción.

El modelo de vídeo, LTX-2.5 de Lightricks, es una descarga opcional de 40 GB que añade el instalador: marca
**Music videos (LTX-2.5)** en Windows, elígelo en `yeufonic setup` en Linux o ejecuta
`sh scripts/fetch-models.sh --videos` con Docker. La guía lo explica paso a paso, junto con un primer vídeo:
[Videoclips](app/static/guides/es-ES.md#videoclips-music-videos).

<a id="style-loras"></a>
## LoRAs de estilo

Un LoRA es un archivo pequeño que inclina YuE2 hacia un sonido: un género, una tradición, un estilo de producción.
Pon uno en `models/loras/` y pulsa **Volver a buscar**, o usa **Instalar**, y aparece en la lista **LoRA de
estilo** de los ajustes de sonido del editor, en los tres modos. **Descargar** te da uno para pasárselo a otra
persona. Aquí está en el editor, elegido, con sus intensidades y su palabra clave en el estilo:

[![LoRA de estilo](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

Normalmente son archivos que otras personas han publicado, por ejemplo en Hugging Face, y
el trabajo de la aplicación es hacerlos utilizables sin saber cómo están construidos:

- **Dos intensidades, porque un LoRA tiene dos mitades.** *Planificador* da forma a lo que se toca: el plan de
  partitura —forma, armonía, fraseo— y después la música que un render escribe a partir de él. *Sonido* da forma al audio. En un archivo que
  solo tiene una mitad, la otra intensidad aparece en gris, y un archivo que este motor no puede cargar aparece
  señalado así en la lista en lugar de fallar en silencio dentro de un render.
- **La palabra clave se gestiona por ti.** La mayoría de estos archivos hacen muy poco a menos que el texto del estilo
  empiece por la palabra con la que se entrenaron. Elegir un LoRA pone su palabra clave al principio del
  Estilo, cambiarla la sustituye, y Ninguno la quita.
- **Cada una dice lo que es.** La lista está agrupada por editor, y cada entrada lleva la descripción de su
  autor y las intensidades que sugiere, en la opción y en una información emergente. Un LoRA tuyo
  obtiene lo mismo escribiendo un `.txt` a su lado: en la primera línea el nombre, una línea `Trigger:` y luego la
  descripción.

La [guía de usuario](app/static/guides/es-ES.md#lora-de-estilo-style-loras) tiene los detalles, incluidos enlaces a LoRAs de terceros
que puedes importar en Yeufonic.

<a id="recorded-voices"></a>
## Voces grabadas

Una voz grabada es la voz de un cantante, entrenada con grabaciones suyas cantando: las tuyas o las del cantante de un corpus. Abre
**Voces** desde el menú para crear una, y luego elígela en el campo **Voz grabada** del editor, en los tres modos. Una
toma que la usa se renderiza como siempre; después su voz se separa del acompañamiento, se vuelve a cantar con la voz y se
mezcla de nuevo. Aquí hay una voz hecha con las grabaciones de alguien, entrenada, con sus ajustes y aquello con lo que aprendió:

[![Voces grabadas](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

Es opcional. Con Docker funciona en un contenedor propio junto al motor:

```sh
sh scripts/fetch-models.sh --voice      # about 1.1 GB into models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **Tu propia voz o el cantante de un corpus.** **Nueva voz** crea una voz de grabaciones o una entrenada con las
  canciones de un corpus. Una voz de grabaciones las reúne en su página: **Grabar…** abre la grabadora integrada y añade
  cada toma según se canta, sin autotune nunca; **Subir…** admite archivos de audio; **De la biblioteca…** añade grabaciones
  que ya tienes, como una voz que grabaste para una versión, sin copiarlas. Unos diez minutos de canto
  por toda tu tesitura bastan de sobra, y la página los va contando.
- **Solo se separa lo que hace falta separar.** Cada grabación indica si es una voz sola o una canción con
  acompañamiento. Una voz sola, como una cantada en la grabadora, se usa tal cual, lo que es más rápido y da una
  voz más limpia; una canción se separa primero con BS-Roformer.
- **Ajustes que pertenecen a la voz y a la toma.** **Octava** sube o baja la voz para un cantante cuya
  tesitura está lejos de la de la toma, **Nivel de la voz** y **Nivel de los instrumentos** fijan el equilibrio de la remezcla, y
  **Parecido** cuánto se ciñe a los sonidos propios del cantante (más alto suena más a él y puede sonar más
  procesado; al 100 % las palabras que nunca se le oyeron cantar pueden salir deformadas, y una línea debajo lo indica).
  **Puerta final** atenúa suavemente las colas de reverberación y el sangrado bajos al final de las frases, **Detección** fija la seguridad que debe tener el detector
  de tono antes de cantar un fragmento como nota afinada, y **Tono mínimo** marca las frecuencias por debajo de la nota
  más grave del cantante como no sonoras; subir **Puerta final** (*Firme* / *Ajustada*) y **Detección** (*Estricto* / *Muy estricto*) elimina
  los artefactos graves, como gruñidos, al final de los versos cantados. Son los valores por defecto de la voz en su página; tanto el editor como
  **Jam** muestran los trece ajustes bajo la voz elegida para cambiarlos en una toma, y un archivo de toma los lleva.
- **Escúchala antes de hacer la toma.** **Formante** hace la voz más grande y grave o más pequeña y brillante, manteniendo su
  tono, y **Mezcla** la combina con la voz renderizada de la que se hizo. En el editor, **Configuración** junto a la
  voz elegida abre todos estos ajustes, y **Escuchar** reproduce la voz cantando un bucle corto, de hombre o de mujer, hecho
  con Yeufonic, una y otra vez mientras cambian los ajustes. **Guardar como voz nueva…** conserva lo que oyes como una voz
  propia, que comparte el modelo. Las instalaciones Docker reconstruyen el servicio de voz para ello (`docker compose up -d --build`).
  Tus propios bucles se suman a esos dos: una grabación corta de una voz cantando sola y en seco, de 15 a 30 segundos, puesta en la
  carpeta `voice-loops` de la biblioteca (aquí `data/voice-loops`; en la instalación de Windows, dentro de su carpeta `data` salvo que
  `data_dir` indique otra), aparece con su nombre de archivo (FLAC, WAV, MP3, M4A, OGG u Opus).
- **El entrenamiento espera su turno en la GPU**, como el de un LoRA, y muestra su progreso en la píldora de trabajos. Configuración →
  *Entrenamiento de voces* fija con cuánto canto aprende una voz, durante cuántas pasadas y la arquitectura del entrenador (**RefineGAN**
  de forma predeterminada, pidiendo confirmación antes de descargar los pesos si se omitieron al instalar, o **HiFi-GAN**); el lote se ajusta a la memoria
  de la GPU. **Descargar voz** guarda una voz entrenada para dársela a alguien, e **Importar una voz…** añade una, o un modelo RVC/Applio
  de otra procedencia (su zip, o su `.pth` y su `.index` elegidos juntos). Una voz importada sin su índice
  puede recibirlo más tarde con **Añadir su índice…**, ya que Parecido se basa en él.
- **Voces ya hechas.** Se pueden conseguir voces de IA de ejemplo, modelos RVC hechos por otras personas, en sitios como
  [voice-models.com](https://voice-models.com/). **Importar una voz…** admite el zip tal como se descarga.

El resultado es una voz convertida sobre un acompañamiento separado, así que no suena tan natural como una voz que YuE2 cantó
por sí mismo; las grabaciones limpias y en seco dan la voz más limpia. En la instalación de Windows es un componente del instalador,
**Recorded voices**, en lugar de un contenedor, y en un Mac una opción de la instalación (`setup.sh --voices`), donde una
voz se entrena y canta en la GPU del Mac.

<a id="training-a-lora"></a>
## Entrenar un LoRA

Abre **Corpus** desde el menú. La aplicación prepara un **corpus**: una carpeta de canciones. Normalmente
sería de un artista o un género que quieras usar al entrenar tu LoRA. A cada pista se le
separa la voz, se buscan su tonalidad, su tempo y sus secciones y se crea un borrador de su letra. Después lo exportas como
conjunto de entrenamiento y entrenas con él un LoRA de estilo. **Ejecutar todo** hace las tres cosas una tras otra, para
un corpus grande que prefieres no esperar. El entrenamiento ocupa la GPU hasta que termina, y la
LoRA aparece en la lista LoRA de estilo, con un chip de estilo por cada canción con la que aprendió. El entrenamiento
también guarda un checkpoint cada 50 pasos, plegado bajo su LoRA en la lista, y el formulario **Editar** de un corpus
los lista entrenamiento a entrenamiento, con sus tamaños, para eliminar los que no necesites. Cada uno da su propia
versión del estilo. Con el LoRA elegido, **Checkpoints** junto a **Eliminar LoRA** hace lo que el
panel haría una vez con cada uno de ellos, con una sola semilla, para que los compares de oído. Para ahorrar
espacio, **Checkpoints de entrenamiento** en Configuración puede eliminarlos cuando termina el entrenamiento. Para compartir un LoRA, pulsa **Descargar** bajo el selector: el zip lleva
sus chips, y la otra persona lo añade con **Instalar**.

Tus corpus, un corpus por artista o género:

[![Corpus](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

Un corpus, analizado, exportado y entrenado, con la tonalidad y el tempo de cada canción:

[![Un corpus](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

Donde más hace es en una canción desde un prompt, donde el LoRA escribe la melodía. Suele funcionar mejor con Planificador y Sonido hasta
alrededor de 0,70, pero experimenta para encontrar el punto ideal y guárdalos como valores por defecto del LoRA. En una versión tu grabación fija la melodía, así que
quizá prefieras dejar Sonido más cerca de 0,50. La [guía de usuario](app/static/guides/es-ES.md#corpus-y-entrenar-un-lora-corpora-and-training-a-lora) lo explica
paso a paso.

Cada canción analizada de tus corpus está lista para versionar: elígela en la lista de grabaciones, elige una
LoRA y renderiza, sin esperar a ninguna transcripción ni extracción de letra. El estilo se rellena con
aquel con el que se aprendió la canción. Consulta
[Versionar una canción de un corpus](app/static/guides/es-ES.md#hacer-una-versi%C3%B3n-de-una-canci%C3%B3n-de-un-corpus-covering-a-song-from-a-corpus).

Entrenar con el modelo de calidad completa recomendado (BF16) necesita unos 12,5 GB de memoria de GPU, la mayor parte
mientras prepara las canciones (el modelo INT8 de poca memoria entrena con unos 6 GB), y la ventana Entrenar
avisa cuando hay menos libre.

Cuántos pasos entrena un entrenamiento, y cuánto puede aprender, se puede cambiar: consulta
[Variables de entorno](#training).

Está activado por defecto. `TRAINING_ENABLED: "0"` en la aplicación lo quita, y `WITH_TRAINER=0` deja
el entrenador fuera de la imagen del motor.

<a id="on-windows-without-docker"></a>
## En Windows, sin Docker

Un pequeño instalador configura Yeufonic de forma nativa en Windows.
No necesita Docker, ni WSL, ni derechos de administrador. Ejecutar un instalador más reciente actualiza automáticamente una
instalación existente, y volver a ejecutarlo es también la forma de cambiar el tamaño del modelo (más abajo).

**Necesitas:**

- Windows 10 22H2 o Windows 11, de 64 bits.
- Una tarjeta gráfica NVIDIA, serie RTX 30 o más nueva, con un controlador reciente. Se recomiendan 12 GB de memoria de
  vídeo, y con 8 GB basta para hacer canciones. Con 6 GB o menos, elige un modelo más pequeño: el modo low-VRAM de ComfyUI,
  o el tamaño Compacto o Low-VRAM de yue2.cpp, que funciona en una tarjeta de 4 GB (consulta
  [Elegir un tamaño de modelo](#choosing-a-model-size)). Entrenar un LoRA puede
  necesitar más VRAM: unos 12,5 GB libres mientras prepara las canciones, así que 16 GB es el mínimo práctico
  con el modelo BF16 recomendado. Una tarjeta de 8 GB puede servir para entrenar si se elige el modelo INT8
  al instalar. Las gráficas AMD e Intel no son compatibles.
- 16 GB de RAM y unos 30 GB de disco libre, más a medida que crece tu biblioteca.
- Una conexión a internet para unos 27 GB de descargas (23 GB con el modelo más pequeño de poca memoria, consulta
  [Elegir un tamaño de modelo](#choosing-a-model-size)), la mayor parte los modelos. La previsualización de la partitura
  descarga sus propias muestras de notas a medida que se tocan, unos 7 MB por instrumento.

El instalador comprueba todo esto antes de descargar nada.

**Instalación:**

| | |
|---|---|
| [![Bienvenida: la tarjeta gráfica y las condiciones](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Configuración: el motor, el tamaño del modelo y los complementos](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Instalación: el progreso y el registro de la configuración](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![Terminado](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **Descarga** `Yeufonic-Setup-<version>.exe` de la
   [última versión](https://github.com/yeufonic/yeufonic/releases/latest).
2. **Ejecútalo.** El instalador aún no está firmado, así que Windows puede decir *Windows protegió su PC*.
   Elige *Más información* y luego *Ejecutar de todas formas*.
3. **Elige tus opciones.** El instalador se abre en **Welcome**, que nombra tu tarjeta gráfica y te recomienda un
   motor y un tamaño de modelo para ella. Después:
   - Acepta las condiciones y pulsa **Next** para ir a **Setup**.
   - Elige el **motor**: *ComfyUI* (el predeterminado) lo hace todo, incluido el entrenamiento de LoRAs; *yue2.cpp*
     es más pequeño, para tarjetas gráficas con menos memoria, y no entrena LoRAs (su Corpus lista los LoRAs
     instaladas, para importarlas, revisarlas y eliminarlas).
     [Elegir un motor](#choosing-an-engine) explica cómo decidir. Para cambiar más adelante, vuelve a ejecutar el instalador
     y elige el otro: tu biblioteca, tus ajustes y tus LoRAs se conservan.
   - Elige el **tamaño del modelo YuE2**: *Full quality* (el predeterminado, y el que recomendamos) o *Low
     memory*, un modelo más pequeño para tarjetas gráficas con poca memoria de vídeo. Para cambiar de opinión más adelante,
     vuelve a ejecutar el instalador y elige el otro en esta página; descarga el nuevo y conserva el
     antiguo, así que volver atrás no descarga nada. ComfyUI tiene también *Low-VRAM mode*, para tarjetas de 6 a 8 GB.
     Con yue2.cpp esa misma elección son los tamaños propios de yue2.cpp: *Standard* (Q8), marcado de entrada,
     *Full quality* (BF16, 7,2 GB, aproximadamente el doble de memoria de vídeo) y dos para tarjetas más pequeñas, *Compact* (Q6)
     y *Low-VRAM* (Q5), que admiten canciones más cortas. [Elegir un tamaño de modelo](#choosing-a-model-size) explica cómo decidir.
   - Elige si incluir **Lyric drafts (Gemma 4)**. Déjalo fuera si vas a configurar un
     LLM externo; eso ahorra una descarga de 8 GB (6 GB con yue2.cpp).
   - Elige si incluir **FLUX.2 [klein]**, desmarcado de entrada. Dibuja una
     imagen de cada toma en este PC, unos 8 GB de descarga. Déjalo fuera si tu LLM externo puede
     dibujarlas (Gemini puede), o si no quieres imágenes.
   - Elige si incluir **FIBO 2.0 (take pictures)**, desmarcado de entrada: imágenes fotográficas
     de las tomas con su complemento turbo (solo ComfyUI, se recomienda una tarjeta de 16 GB, CC BY-NC 4.0,
     solo para uso no comercial, unos 15,6 GB de descarga).
   - Elige si incluir **Style LoRAs**, desmarcado de entrada: 41 LoRAs de estilo de sus
     autores (chanson, canzone, voces búlgaras, qawwali, reggae militante, J-pop, dream pop, hip-hop old
     school, instrumental árabe, rock de maqam árabe y 16 controles de concepto), cada una con su palabra clave e intensidades sugeridas, 4,2 GB de
     descarga. Tienen licencia CC BY-NC 4.0; [su repositorio](https://huggingface.co/pshields/yue2-style-loras)
     acredita a cada autor.
   - Elige si incluir **Music videos (LTX-2.5)**, desmarcado de entrada: el modelo que rueda los
     [videoclips](#music-videos) (solo ComfyUI, LTX-2.x Community License, unos 40 GB de descarga).
     Al marcarlo se marcan también Gemma y FLUX.2 klein, que escriben la historia y dibujan las
     escenas.
   - Elige si incluir **Recorded voices**, marcado de entrada: entrena la voz de un cantante a partir de
     grabaciones, las tuyas o las canciones de un corpus, y haz que una toma se cante con ella (consulta [Voces grabadas](#recorded-voices)).
     Unos 4 GB de descarga; desmárcalo si no lo vas a usar.
   - Conserva o cambia la carpeta. La predeterminada es `%LOCALAPPDATA%\Programs\Yeufonic`. Cada parte indica si ya
     está instalada, y el pie de la página lo que se va a descargar.
4. **Espera a la instalación.** **Install Now** ejecuta la instalación dentro de la ventana del instalador, con su progreso y,
   en **Show install log**, todo lo que hace: comprueba el PC y luego descarga cada parte de su propio
   editor y la verifica con su suma de comprobación publicada. Si una descarga se interrumpe, vuelve a ejecutar el instalador:
   continúa desde donde se paró. **Cancel** lo detiene todo.
5. **Inicia Yeufonic** desde la página **Done** (marca *Launch Yeufonic when I click Finish*), el menú Inicio o el escritorio. Se abre en una ventana propia en
   unos segundos, mientras el motor termina de arrancar. Su icono queda junto al reloj: haz clic en él para abrir
   la ventana, y clic derecho para salir. Cerrar la ventana deja Yeufonic funcionando ahí, así que
   un render o un entrenamiento continúa. *Yeufonic (with console)* en el menú Inicio lo arranca con una
   ventana que va informando de lo que hace, para cuando hay que diagnosticar algo.

**Puertos y carpetas:** un `settings.ini` en la carpeta de instalación los cambia. Créalo con una
sección `[yue2]` y solo las líneas que necesites, y luego vuelve a iniciar Yeufonic:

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

`engine_args` añade opciones al comando que arranca el motor (ComfyUI), para cuando se comporta mal en un PC concreto;
su propio `--help` las lista. Déjalo fuera salvo que lo necesites. `cpp_engine_args` hace lo mismo para yue2.cpp, cuyas
opciones son distintas: una instalación que se cambió desde ComfyUI conserva su `engine_args` por si se vuelve atrás, y yue2.cpp
no las ve.

`unload_when_idle` indica cuándo se pide al motor que libere la memoria de la tarjeta gráfica. `auto` (el predeterminado)
la libera después de la imagen de una toma, para que FLUX.2 klein no quede cargado bajo tus canciones y otros programas;
`1` también la libera siempre que al motor se le acaba el trabajo, a costa de volver a cargar el modelo de canciones para la
siguiente toma; `0` nunca la libera.

`data_dir` es donde vive la biblioteca (por defecto, `data` en la carpeta de instalación). `import_roots`
son las carpetas a partir de las que se puede crear un corpus, separadas por comas (por defecto, tu carpeta de usuario).
La ventana es el modo aplicación de tu navegador predeterminado cuando lo tiene (Chrome, Edge, Brave o Vivaldi),
y si no, el de Microsoft Edge, que viene con Windows. En ambos casos usa un perfil propio,
así que nada de tu navegación entra en ella. `window = browser` abre Yeufonic como una pestaña normal de
tu navegador predeterminado.
Los demás ajustes son variables de entorno: consulta [Variables de entorno](#environment-variables).

**Actualizar:** ejecuta el instalador más reciente. La aplicación te avisa cuando hay uno: la píldora junto a la versión lo
descarga por ti. Tu biblioteca, tus ajustes y tus modelos se conservan, y solo se descarga lo que ha cambiado.

**Cambiar el motor, el tamaño del modelo o los complementos:** vuelve a ejecutar el instalador (el que tienes u otro más reciente) y elige
otra cosa en su página Setup.

**Desinstalar:** usa *Configuración → Aplicaciones*. Pregunta dos cosas:
- **¿Conservar tu biblioteca?** Tus canciones, tomas, corpus y LoRAs. Sí, salvo que digas lo contrario.
- **¿Conservar también los modelos descargados?** Muestra su tamaño. No, salvo que digas lo contrario, para que
  se libere el espacio.

Lo que se conserva se queda en la carpeta de instalación, y una nueva instalación lo encuentra allí, así que los modelos conservados
no se vuelven a descargar. Al eliminar esa carpeta desaparece.

**Si algo va mal:**
- **Registros:** la carpeta `logs` dentro de la carpeta de instalación contiene `install.log`, `engine.log` y
  `app.log`, y con yue2.cpp `gemma.log` y `pictures.log` para sus complementos.
- **Reparar:** *Repair Yeufonic* en el menú Inicio vuelve a ejecutar la instalación.
- **Docker a la vez:** una copia de Yeufonic en Docker usa los mismos puertos y la misma GPU,
  así que detén una antes de iniciar la otra.

<a id="requirements"></a>
## Requisitos

- En Windows o Linux, se recomienda una GPU NVIDIA con 12 GB de VRAM o más, con 16 GB de RAM del sistema. Merece la pena
  probar una tarjeta de 8 GB: ComfyUI mueve lo que no cabe a la RAM del sistema, así que sigue funcionando, aunque
  las tarjetas más pequeñas suelen ser chips más lentos y los renders tardan más. Entrenar un LoRA en local necesita
  más: con BF16, unos 12,5 GB de VRAM libres mientras prepara las canciones, así que 16 GB de VRAM de GPU
  y 32 GB de RAM del sistema son el mínimo práctico (el motor coloca los 11,5 GB de pesos de YuE2
  y las cachés del conjunto de datos en la memoria del host; en WSL2, pon `memory=32GB` en `.wslconfig`). Una tarjeta de 8 GB
  puede servir para entrenar LoRAs si usas el modelo INT8. En cualquier caso, siempre puedes usar
  LoRAs entrenados en otro sitio. Estas cifras son las de ComfyUI: para una tarjeta con menos memoria,
  el motor yue2.cpp es el que conviene elegir (consulta [Elegir un motor](#choosing-an-engine)); su tamaño Low-VRAM
  funciona en una tarjeta de 4 GB, con canciones más cortas (consulta [Elegir un tamaño de modelo](#choosing-a-model-size)).
- Docker con el NVIDIA container toolkit, para que los contenedores puedan ver la GPU.
- Un controlador NVIDIA compatible con CUDA 13.0: la primera línea de `nvidia-smi` dice `CUDA Version: 13.0` o superior.
  Con un controlador más antiguo, pon `TORCH_CUDA=cu128` en `.env` antes de construir el motor. Todo funciona con él,
  pero el modelo de poca memoria es mucho más lento (consulta [Elegir un tamaño de modelo](#choosing-a-model-size)). Eso
  es de ComfyUI: las imágenes ya hechas de yue2.cpp necesitan CUDA 13.0.
- Unos 30 GB de disco con ComfyUI (menos con yue2.cpp), más a medida que crece tu biblioteca.
- Linux, o Windows con WSL2 o Docker Desktop. WSL2 es donde se desarrolló; Windows con
  Docker Desktop necesita unos cuantos ajustes, más abajo.  Como alternativa, en Windows, [el instalador](#on-windows-without-docker) no necesita nada de esto.
- Resolución de pantalla mínima de 1920x1080, aunque Yeufonic funciona mejor con pantallas de mayor resolución
- La versión para macOS se ha probado en un Mac mini con M4 y 24 GB de RAM, y en uno con M4 Pro y 48 GB, que renderiza aproximadamente el doble de rápido.

<a id="choosing-a-model-size"></a>
## Elegir un tamaño de modelo

YuE2 viene en dos tamaños para ComfyUI (yue2.cpp tiene los suyos, descritos en
[docs/ENGINES.md](docs/ENGINES.md)). Una instalación tiene uno de ellos: **calidad completa** (BF16, 7,8 GB), que es el que
recomendamos, o **poca memoria** (INT8, 4,0 GB), una copia más pequeña para tarjetas gráficas con poca memoria
de vídeo. El instalador de Windows pregunta cuál en su página Setup; con Docker, `sh scripts/fetch-models.sh`
descarga la calidad completa y `sh scripts/fetch-models.sh --int8` el de poca memoria; la aplicación usa el que
esté en `models/checkpoints`, así que no hay que elegir nada más. Con los dos archivos ahí usa la calidad completa,
y `YUE2_CHECKPOINT=int8` en `.env` elige el otro, de modo que una instalación Docker puede conservar ambos y cambiar (reinicia
con `docker compose up -d`). En Windows, para cambiar más adelante, vuelve a ejecutar el instalador y elige otra cosa
(el que dejas se conserva, así que volver atrás no descarga nada). La página de Configuración no lo cambia, y **Acerca de** indica cuál está en uso.

| | Calidad completa (BF16) | Poca memoria (INT8) |
|---|---|---|
| Descarga | 7,8 GB | 4,0 GB |
| Memoria de vídeo que añade un render | unos 8 GB | unos 5 GB |
| Entrenamiento de LoRAs | sí (recomendado) | sí (con el modelo INT8) |
| Sonido | el modelo tal como se publicó | una copia comprimida; en nuestras escuchas sonó bien, con y sin el decodificador de pulido de producción |

**Qué esperar.** Cronometramos una canción corta en un PC: una RTX 4070 Ti SUPER (16 GB) en un enlace PCIe 3.0 x16
con 64 GB de RAM, usando el motor de la instalación de Windows (CUDA 13.0). Para ver qué harían tarjetas más pequeñas,
se reservó el resto de la memoria de la tarjeta para que solo quedara libre la cantidad indicada abajo. Son ejecuciones
únicas, así que léelas como una comparación entre las dos columnas, no como cifras para tu PC.

| Memoria de vídeo libre para el motor | Calidad completa: escribir el plan, luego renderizar | Poca memoria: escribir el plan, luego renderizar |
|---|---|---|
| de sobra (unos 13 GB) | 10 s, luego 32 s | 10 s, luego 27 s |
| unos 6 GB, una tarjeta de 8 GB con Windows en marcha | 10 s, luego 32 s | 10 s, luego 28 s |
| unos 5 GB, una tarjeta de 6 GB | 182 s, luego 305 s | 10 s, luego 29 s |

- **Una tarjeta con 8 GB o más** ejecutó aquí el modelo de calidad completa a toda velocidad. El motor mueve lo que
  no cabe a la RAM del sistema, y un PC con mucha RAM lo hace con poco coste. Un PC con menos RAM, o
  con RAM más lenta, puede ralentizarse antes.
- **Con unos 5 a 6 GB libres** el modelo de calidad completa se ralentizó diez veces o más, y el de poca memoria
  no. Para eso está.
- **La velocidad depende del software que rodea al modelo.** El modelo de poca memoria necesita PyTorch compilado para
  CUDA 13.0, que usan tanto la instalación de Windows como el motor Docker. En un motor compilado para CUDA 12.8
  (`TORCH_CUDA=cu128`, para un controlador más antiguo) renderizó unas cuatro veces más lento que la calidad completa en una
  prueba anterior con la misma tarjeta, y **Acerca de** lo indica.
- **Los LoRAs** (la instrumental, el decodificador de pulido de producción y los LoRAs de estilo) se aplican
  sobre cualquiera de los dos modelos. Un LoRA de estilo y el decodificador de pulido funcionaron sin errores con el modelo de poca memoria;
  no hemos comparado cómo suenan.

Nuestro consejo: usa la calidad completa si tu tarjeta tiene sitio, y prueba la de poca memoria si los renders son lentos o
se quedan sin memoria.

**Tarjetas más pequeñas.** Para una tarjeta de 6 a 8 GB, ComfyUI tiene un **modo low-VRAM**: el modelo de poca memoria con la opción
`--lowvram` de ComfyUI, los modelos descargados de memoria siempre que la cola está vacía y los stems separados en la CPU. Elígelo en
la página Setup del instalador de Windows, con `--low-vram` en Linux, o con `sh scripts/fetch-models.sh --low-vram`
para Docker (`--no-low-vram` lo vuelve a quitar). Por debajo de eso, usa yue2.cpp, cuyos tamaños **Compacto** (Q6) y **Low-VRAM** (Q5)
están hechos para tarjetas de 6 GB y 4 GB: admiten canciones más cortas, y un plan demasiado largo para ellos indica cuánto de él
cabrá. [docs/ENGINES.md](docs/ENGINES.md) tiene los detalles.

**Funciona en tarjetas de 4 GB.** Con el motor yue2.cpp y su tamaño Low-VRAM (Q5), Yeufonic hace canciones, versiones e instrumentales en una tarjeta RTX serie 30 o más nueva de 4 GB: canciones de hasta unos dos o tres minutos, sin entrenamiento de LoRAs, y con borradores de letras e imágenes de un LLM externo. Lo probamos en una tarjeta más grande limitada a menos de 3 GB libres; cuenta con que una tarjeta de 4 GB de verdad sea más lenta.

**Frente a un Mac.** Las mismas pruebas (una canción de duración completa, un instrumental y una versión de una grabación de 3 minutos, con las
mismas entradas y semilla) en ese PC y en un Mac mini con M4 Pro (GPU de 20 núcleos, 48 GB), cada uno con los dos motores, en
veces el tiempo real: por encima de 1, la música se hace más rápido de lo que dura. De nuevo ejecuciones únicas, así que léelas como una comparación.

| | RTX 4070 Ti SUPER, ComfyUI | RTX 4070 Ti SUPER, yue2.cpp | M4 Pro, ComfyUI | M4 Pro, yue2.cpp |
|---|---|---|---|---|
| Una canción | 1,35x | 2,4x | 0,51x | 0,46x |
| Un instrumental | 0,86x | 1,0x | 0,43x | 0,53x |
| Una versión | 1,9x | 2,9x | 0,47x | 0,44x |

Un M4 básico con 24 GB hizo la canción a unos 0,2x. [yeufonic.com/macos](https://yeufonic.com/macos/) tiene el resto.

<a id="choosing-an-engine"></a>
## Elegir un motor

YuE2 funciona en uno de dos motores, elegido al instalar. **ComfyUI** es el predeterminado y hace todo lo de
esta página. **yue2.cpp**, un motor nativo más pequeño, es para tarjetas gráficas con menos memoria: hace canciones,
versiones e instrumentales y, con sus complementos, crea borradores de letras y dibuja imágenes de las tomas en tu PC, pero no
entrena LoRAs. [docs/ENGINES.md](docs/ENGINES.md) tiene una tabla de lo que hace cada uno,
cómo elegir y cómo cambiar: en la página Setup del instalador de Windows, o con Docker
(`sh scripts/fetch-models.sh --cpp`).

<a id="quick-start"></a>
## Inicio rápido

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
# sh scripts/fetch-models.sh --videos     # también el modelo de videoclips, LTX-2.5 (40 GB, solo ComfyUI)
# sh scripts/fetch-models.sh --demos      # also the Starter Pack demo library (1.7 GB: takes, artwork, mastering, voice & LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # the Starter Pack again: brings back demo takes deleted or in Trash
docker compose up -d --build
```

Después abre <http://localhost:8090>.

Con ComfyUI, la página propia de ComfyUI del motor está en <http://localhost:8189> (en Windows, <http://localhost:8188>),
solo en esta máquina y sin inicio de sesión. Es el mismo motor y la misma GPU que usa la aplicación: un trabajo lanzado ahí
aparece en la cola de la aplicación como venido de fuera y retrasa los de la propia aplicación, y su History muestra
cada grafo que envió la aplicación. La guía cuenta más. Con yue2.cpp, la misma dirección es la página de pruebas propia de yue2.cpp.

<a id="build-options"></a>
### Opciones de compilación

Estas necesitan reconstruir la imagen, no basta con un ajuste.

| Argumento de compilación | Predeterminado | Qué hace |
|---|---|---|
| `WITH_TRAINER` | `1` | en el servicio **engine**. Incluye el entrenador de LoRAs; `0` lo deja fuera, y Corpus se oculta. Consulta «Entrenar un LoRA» más arriba |
| `YUE2_TRAINER_REF` | commit fijado | qué commit de ComfyUI-YuE2-Trainer usar, si se incluye |
| `COMFYUI_REF` | commit fijado | a partir de qué commit de ComfyUI se construye el motor. Consulta Contributing para ver cuánto se ha desviado |
| `TORCH_CUDA` | `cu130` | en el servicio **engine**: la compilación CUDA de PyTorch. `cu130` necesita un controlador compatible con CUDA 13.0; `cu128` funciona con controladores más antiguos, con el modelo de poca memoria y Gemma mucho más lentos. Se lee de `.env` (`TORCH_CUDA=cu128`), así que una actualización nunca lo cambia |
| `CUDA_ARCHITECTURES` | todas las tarjetas recientes | solo cuando los dos servidores de yue2.cpp se compilan aquí en lugar de descargarse ya hechos (`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`): para qué generaciones de GPU NVIDIA compilar. El script fija `YUE2CPP_CUDA_ARCH` en `.env` a la tarjeta de este PC (`89` para una RTX 40), lo que compila mucho más rápido que para todas las tarjetas |
| `YUE2CPP_REF` | commit fijado | en la imagen **engine-cpp**, compilada aquí: qué commit de yue2.cpp compilar, con los parches de `engine-cpp/patches` |

Se fijan en `build: args:` en `compose.yml`, o se pasan en la línea de comandos:

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

El script de descarga también crea `data/` y `engine-state/output/`. Deja que lo haga, en lugar de dejárselo
a Docker: una carpeta que Docker crea para un montaje pertenece a root, y entonces la aplicación no puede escribir su
biblioteca ahí. En Linux también escribe tus ids de usuario y de grupo en `.env`, como `APP_UID` y
`APP_GID`, y la aplicación se ejecuta con ellos, así que lo que escribe te pertenece. Sin ellos se ejecuta como
1000:1000. Para fijarlos a mano, pon tu `id -u` y tu `id -g` en `.env`:

```sh
APP_UID=1000
APP_GID=1000
```

La aplicación se publica en el puerto 8090. Para usar otro, fija `APP_PORT` en el mismo `.env`, por ejemplo
`APP_PORT=8095`; la dirección que el motor muestra al arrancar lo sigue.

Una instalación anterior a estos ajustes escribía sus archivos como 1000:1000. Después de fijarlos, pasa esos
archivos a tu usuario y grupo, y luego ejecuta `docker compose up -d`:

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

Los modelos son YuE2 (planes y renders), SheetSage2 (transcripción), Gemma 4 E4B (borradores de letras),
el LoRA instrumental de YuE2, y el LoRA del decodificador Realaudio y la cabeza del tokenizador; con `--pictures`,
también FLUX.2 klein 4B con su codificador de texto y su VAE; con `--fibo`, FIBO 2.0 con su complemento turbo,
codificador de texto y VAE (solo ComfyUI, CC BY-NC 4.0); con `--loras`, los LoRAs de estilo. Si se descargan más tarde, el motor los ve al momento:
sin reiniciar.

Solo se publica localhost, y **no hay inicio de sesión**: cualquiera que llegue al puerto puede usar la
aplicación. Para llegar a ella desde otras máquinas, ponla detrás de algo que autentique, y añade el
nombre o la dirección que uses a `ALLOWED_HOSTS` en compose.yml, o la aplicación rechaza la solicitud. Consulta
«Otras formas de ejecutarlo» más abajo.

<a id="windows-with-docker-desktop"></a>
### Windows con Docker Desktop

Docker Desktop ejecuta los contenedores en el mismo sistema Linux de WSL2 que el propio WSL, así que la aplicación funciona
igual. La configuración de alrededor requiere cuidado:

1. **Usa el motor WSL 2.** En Docker Desktop, *Settings → General → Use the WSL 2 based engine*
   tiene que estar activado. El antiguo motor Hyper-V no puede llegar a la GPU.
2. **Activa la integración con WSL** para tu distribución, en *Settings → Resources → WSL
   Integration*, y luego abre un terminal nuevo. Sin ella, `docker` en un terminal de WSL no puede ver
   el daemon de Desktop. Si Docker también está instalado dentro de WSL, `docker info --format
   '{{.OperatingSystem}}'` dice con cuál estás hablando: Docker Desktop se nombra a sí mismo, el
   otro nombra la distribución.
3. **Instala un controlador NVIDIA actual** para Windows. Incluye compatibilidad con WSL; no se instala nada
   dentro de Linux. Compruébalo con `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi`,
   que debería mostrar la tarjeta, con `CUDA Version: 13.0` o superior arriba (si no, consulta Requisitos).
4. **Dale a WSL memoria suficiente.** Está limitado a una parte de la RAM del PC: un render necesita unos
   14 GB, y **el entrenamiento de LoRAs necesita 32 GB** (para que el motor pueda colocar los 11,5 GB de pesos de YuE2
   y las cachés de entrenamiento en la RAM del host sin que el kernel de Linux mate el contenedor por falta de memoria). Crea
   `%UserProfile%\.wslconfig` con:

   ```ini
   [wsl2]
   memory=32GB
   ```

   Ponlo en al menos 14 GB para renderizar o 32 GB para entrenar LoRAs (hasta tu RAM menos 2 GB),
   luego ejecuta `wsl --shutdown` y vuelve a iniciar Docker Desktop.
5. **Clona dentro de WSL, no en C:.** Abre un terminal de WSL (Ubuntu de la Store es el habitual)
   y ejecuta allí el inicio rápido. Un clon en `C:\` funciona, pero los 19 GB de modelos y la biblioteca
   tienen entonces que cruzar un puente lento hacia Linux, y el bloqueo de SQLite es menos fiable a través de él.
6. **Ejecuta el script de descarga en ese terminal de WSL**, o en Git Bash. PowerShell y el Símbolo del sistema
   no pueden ejecutar `sh`.

El repositorio fuerza finales de línea Unix, así que un clon en Windows mantiene sus scripts ejecutables. Si
`sh scripts/fetch-models.sh` sigue mostrando `$'\r': command not found`, el clon se hizo con un
ajuste que lo anula: vuelve a clonar desde el terminal de WSL.

<a id="updating"></a>
## Actualizar

```sh
git pull
docker compose up -d --build
```

En Docker Desktop (Windows), ejecútalo en tu terminal de WSL, dentro de la carpeta de Yeufonic. Comprueba antes que
`docker info --format '{{.OperatingSystem}}'` dice *Docker Desktop*. Si nombra tu distribución de Linux,
`docker` está hablando con otro motor, y la actualización se reconstruiría ahí.

La base de datos se migra sola en el primer arranque. Lee las notas de la versión por si hay algo que hacer
a mano, como un ajuste nuevo en `compose.yml`.

Para cambiar el motor, el tamaño del modelo o los complementos, ejecuta `sh scripts/fetch-models.sh` con lo que quieras cambiar (su `--help` lista
las opciones), y luego `docker compose up -d --build`. Windows, Linux nativo y Mac: consulta
[Instalar, actualizar, cambiar](#install-update-change).

<a id="moving-from-yue2-studio"></a>
## Pasar desde YuE2 Studio

Yeufonic es YuE2 Studio con otro nombre, así que tu biblioteca, tus ajustes, LoRAs y modelos pasan
tal cual.

**En Windows,** ejecuta el instalador de Yeufonic. Encuentra YuE2 Studio y lo actualiza donde está,
en su propia carpeta, y sustituye sus accesos directos y su entrada en la lista de Aplicaciones por los de Yeufonic. No se
vuelve a descargar nada salvo lo que ha cambiado.

**Con Docker,** clona Yeufonic junto a tu carpeta de YuE2 Studio y mueve tus cosas:

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

El script mueve `data/`, `models/`, `engine-state/` y tu `compose.override.yml`. Reutiliza
la imagen del motor en lugar de volver a construirla. Cuando Yeufonic haya arrancado con tu biblioteca,
se puede eliminar la carpeta de YuE2 Studio.

<a id="using-it"></a>
## Uso

La **[guía de usuario](app/static/guides/es-ES.md)** cubre todo lo que hace la aplicación, organizado según lo que
quieras hacer: escribir una canción, versionar una grabación, instrumentales, voces, LoRAs de
estilo, stems, la biblioteca y qué hacer cuando algo va mal.

También está en la propia aplicación, en el menú de arriba a la izquierda, o en
<http://localhost:8090/guide>, que es donde resulta más útil, ya que las palabras clave y las intensidades de los LoRAs
son cosas que necesitas mientras trabajas en el editor.

Cómo está construida (los dos contenedores, cómo la aplicación controla ComfyUI, qué hace YuE2 dentro de él, los
LLM y la API, con diagramas) está en **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

<a id="settings"></a>
## Configuración

Pulsa **Yeufonic** arriba a la izquierda. Los ajustes se guardan en el servidor, así que te siguen a
cualquier navegador y sobreviven a una reconstrucción.

| Ajuste | Qué hace |
|---|---|
| Formato de audio de salida | FLAC (el predeterminado), WAV o MP3 a 320 kbps. El formato con el que empiezan los stems; en ese momento pueden elegir otro. **Guardar** en una toma empieza con lo último que guardó |
| Idioma | El idioma de los textos de la aplicación: el del navegador (el predeterminado, el más cercano de los quince) o uno de English (US), English (UK), 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Nederlands, Français, Italiano, Русский, Español (España), Español (Latinoamérica), Português (Brasil) o Português (Portugal). Las traducciones son automáticas. Tus títulos, estilos y letras se quedan como los escribiste. La guía sigue el idioma donde se ha traducido, también de forma automática. La página se recarga para cambiarlo |
| Tema | Estudio (cálido y oscuro, el predeterminado), Oscuro, Claro, Como el ordenador (oscuro o claro, según el sistema) o Alto contraste |
| Estilo de la interfaz | Estudio Pizarra (el predeterminado): las tres columnas del editor, cada una con su propio color, y Corpus y Voces como tarjetas con un cuadro de filtro, una barra con las canciones incluidas de cada corpus y cada voz marcada según su procedencia. Clásico mantiene el aspecto anterior. Cualquiera de los dos va con cualquier tema |
| Normalizar a | Qué volumen se da a una toma normalizada: −16, −14 (el predeterminado) o −11 LUFS |
| Servidor MCP | Desactivado por defecto. Actívalo para que un agente de IA de este ordenador use Yeufonic: consulta [Usar Yeufonic desde un agente de IA](app/static/guides/es-ES.md#usar-yeufonic-desde-un-agente-de-ia-mcp-using-yeufonic-from-an-ai-agent-mcp) |
| Modelo de separación de stems | Con qué modelo empieza una separación |
| Usar la GPU para stems y letras | Activado por defecto. Separar una voz y oír sus palabras se hace en la GPU del motor cuando tiene Demucs y Whisper, en su cola junto a los renders; desactivado, o mientras se entrena un LoRA, lo hace la CPU. Con yue2.cpp siempre lo hace la CPU |
| Carpeta donde guardar los stems | Dónde se escriben los stems. Debe estar dentro de la carpeta de datos |
| Imágenes de las tomas | Activado por defecto, donde algo pueda dibujarlas: FLUX.2 klein, elegido al instalar, o un LLM externo cuyo proveedor tenga un modelo de imagen. **Dibujadas por** elige entre los dos (primero este PC, porque no cuesta nada), **Descritas por** qué escribe el prompt de la imagen a partir del título, el estilo y la letra de la toma, con un **Estilo artístico** y, si quieres, **Tu propio prompt** para guiarlo (Gemma en este PC por defecto donde está instalado; si no, la propia toma sin LLM; o el LLM externo), y **Modelo de imagen** qué modelo del proveedor dibuja, cuando dibuja él. **Solo cuando se pida** no hace ninguna por sí solo, y aun así se puede hacer una para cualquier toma; **Sin imágenes** donde nada puede dibujar, indicando cómo tenerlas |
| LLM externo y letra | Elige entre Gemma local en la GPU o una API externa compatible con OpenAI para crear letras, analizar corpus y transcribir audio. Evita ocupar VRAM de la GPU. Se recomienda una API sin facturación activada (como el nivel gratuito de Google Gemini), si la hay, para evitar cargos por uso |
| Almacenamiento | Abre la ventana Almacenamiento (más abajo). También contiene tres ajustes: **Checkpoints de entrenamiento**, conservados por defecto o eliminados al terminar el entrenamiento; **Copias de trabajo de las canciones del corpus**, quitadas por defecto al terminar el análisis de una canción; y **Conjuntos de entrenamiento**, conservados por defecto o quitados al terminar el entrenamiento |

Una hoja de ajustes se genera a partir de una especificación en el servidor, así que un ajuste nuevo es
solo un cambio en el servidor.

<a id="storage"></a>
### Almacenamiento

Un corpus ocupa mucho, y parte de ello no se vuelve a necesitar. **Configuración → Almacenamiento** muestra dónde está el
espacio (tomas, corpus, grabaciones, stems, voces, LoRAs, los modelos, las carpetas del motor) y, para cada corpus,
lo que contiene. Encima lista lo que se puede **recuperar**: archivos que Yeufonic hizo por el camino y puede volver
a hacer. Cada elemento dice qué es y qué cuesta quitarlo, y no se quita nada hasta que lo marcas y
confirmas. Lo que puede listar:

- **Copias de trabajo hechas al analizar canciones.** Copias para que las lea el motor (la canción sin sus etiquetas,
  una copia con relleno para el transcriptor, un fragmento corto para su estilo). Quitarlas no cuesta nada;
  se vuelven a hacer si la canción se analiza de nuevo.
- **Copias ya subidas al motor**, y las copias del motor de conjuntos de entrenamiento terminados. Tampoco
  nada que fueras a notar.
- **El conjunto de entrenamiento de un corpus.** Sus canciones escritas de nuevo como FLAC sin pérdida, más grandes que los originales.
  El LoRA entrenado con él no se ve afectado y sigue en la lista LoRA de estilo; solo volver a entrenar ese corpus
  necesita el conjunto, así que antes pulsas **Exportar** para escribirlo de nuevo, lo que tarda unos minutos.
- **Los checkpoints de entrenamiento de un corpus.** Las etapas que un entrenamiento guardó por el camino. Cada una es una entrada de la
  lista LoRA de estilo que puedes elegir para tomas nuevas. Si se quitan, esas entradas desaparecen de la lista y ya no
  se pueden elegir; el LoRA terminado se queda y sigue funcionando.
- **Voces separadas guardadas como WAV.** Las canciones que se analizan ahora guardan su voz separada como FLAC, que es el mismo
  audio en aproximadamente la mitad de espacio. Un botón **Convertir a FLAC** hace lo mismo con los WAV que ya tienes:
  convierte cada uno, comprueba que el FLAC se decodifica exactamente en el mismo audio, y solo entonces quita el WAV
  (uno que no pase la comprobación se deja como estaba). Funciona en segundo plano y se puede detener.
- **Archivos de trabajo de los videoclips.** Cada plano se guarda junto a su vídeo terminado para poder volver a
  hacerlo por separado. Los vídeos tienen su propia lista más abajo, **Videoclips**: cada vídeo de cada toma, con su
  tamaño, para quitar muchos a la vez o solo sus planos. Un vídeo terminado solo se quita si lo quitas tú.
- **Aquello con lo que aprendió una voz.** La voz separada de cada canción y los fragmentos con los que se entrenó una voz grabada, guardados
  para escucharlos en su página. La voz no los necesita; sus propias grabaciones no se tocan.

Tus tomas, tus canciones, tus grabaciones, los LoRAs terminados y los modelos nunca aparecen para quitarse. Un corpus que se está entrenando, exportando o analizando se muestra pero no se puede
tocar hasta que termina. La ventana también te deja elegir qué se ordena **automáticamente**: las copias
de trabajo se quitan al terminar el análisis de cada canción (activado por defecto, ya que nada vuelve a leerlas), y puedes
hacer que se quite el conjunto de entrenamiento al terminar el entrenamiento, que se eliminen los checkpoints al terminar el entrenamiento, y que se quite aquello con lo que
aprendió una voz cuando ya se ha entrenado (todo desactivado por defecto). Una voz que usa una grabación de la biblioteca apunta a ella
en lugar de guardar una copia.

Docker guarda sus propias imágenes y su caché de compilación fuera del proyecto, así que la ventana Almacenamiento no las cubre;
`docker system df` muestra lo que ocupan.

<a id="things-worth-knowing-about-yue2"></a>
## Cosas que conviene saber sobre YuE2

- **Ambos nodos deben estar en modo `full` para conservar una progresión de acordes.** El modo `melody` de SheetSage2
  quita los símbolos de acorde, y YuE2 se inventa entonces su propia armonía. `melody` solo es mejor cuando
  quieres que el acompañamiento siga libremente un estilo nuevo.
- **Las etiquetas entre corchetes en el cuadro de letra guían al modelo y no se cantan.** `[Genre: ...]` y
  `[Chorus: bigger]` entran en el condicionamiento. Medido: añadir `[Genre: Indie Folk, Chamber
  Pop]` movió un plan de mi menor a mi bemol y cambió los acordes, mientras que la melodía no ganó
  notas para las sílabas de la etiqueta.
- **Cambiar una palabra cambia la melodía.** El planificador lee toda la letra antes de escribir una nota,
  así que una semilla da el mismo plan solo con la misma letra. Para conservar una melodía, canta su partitura con la
  letra nueva en lugar de escribir un plan nuevo.
- **La duración es un límite, no un objetivo.** `max_duration` recorta; nunca estira. La duración
  real sale de la partitura: compases x tiempos por compás x 60 / tempo predijo el render final
  con un margen de un 5 por ciento en seis tomas. La aplicación muestra esa estimación bajo la partitura.
- **Un escritor de partituras repetirá encantado cuatro compases durante toda una canción.** Usa *Armonía* para los acordes
  y *Variedad del plan* para la melodía y la estructura, o corrige la armonía a mano.
- **La Variedad del plan es sobre todo la penalización por repetición.** Empuja contra cada token usado recientemente,
  tanto acordes como notas de la melodía. La temperatura importa poco entre 0,55 y 1,0. Medido solo
  en planes (8 por paso, dos canciones inventadas):
  - **De calma a audaz:** el vocabulario de acordes crece unas tres veces mientras la melodía se queda dentro de dos
    octavas.
  - **Con una penalización de 1,08** la melodía abarca hasta cinco octavas y salta de registro entre secciones,
    así que *rara* y *salvaje* se quedan por debajo.
  - **Un freno mantiene cantables los ajustes más libres** (con ComfyUI): el planificador escribe con menos frecuencia un
    cambio de compás a mitad de canción, una voz de más de dos octavas o muy grave, y dobles alteraciones.
  - **Demasiada rompe la partitura:** las cabeceras de voz también son tokens. Una *salvaje* anterior (temperatura
    1,25, penalización 1,18) rompió 6 de 6 planes de prueba.

  Un plan que sale ilegible (sin parte vocal, una línea que abarca varias octavas, un
  compás que no para de cambiar, una canción en la que no se canta nada, o un plan que se alarga durante minutos) se escribe una vez más con una semilla nueva. Si eso también falla, se marca como
  fallido, con un motivo, en lugar de guardarse y renderizarse.
- **Los modelos tienen sus propias licencias**, independientes de este código. Consulta «Licencia» más abajo.

<a id="layout"></a>
## Estructura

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
## Dónde están los archivos

La carpeta de datos nombra las cosas según lo que contienen, así que se entiende sin la base de datos.

```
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

El nombre de una carpeta termina con el id de la toma, lo que mantiene separadas dos tomas con el mismo nombre.
`take.json` guarda la semilla y la fecha que muestra la tarjeta, así que una carpeta copiada fuera de la biblioteca
sigue diciendo de dónde salió.

<a id="backups"></a>
## Copias de seguridad

Todo lo que importa está en `data/`: las fuentes subidas, las tomas renderizadas, los stems
y la base de datos. Copia esa carpeta y tendrás la biblioteca. Las partituras y los ajustes viven en la
base de datos, así que una toma se puede reproducir a partir de ella.

`data/tmp/` y `data/models/` se pueden dejar fuera: una se vacía al arrancar y la otra se vuelve a
descargar. También los archivos `*.peaks.json`, que se reconstruyen cuando se reproduce una toma, y los
`*.vocals.flac` junto a las grabaciones, que se vuelven a separar la próxima vez que se extrae la letra. Copia la base de datos
con la aplicación detenida, o con `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`, para que la copia
sea coherente.

<a id="other-ways-to-run-it"></a>
## Otras formas de ejecutarlo

La aplicación y el motor son servicios separados que se comunican por HTTP y WebSocket, así que no
tienen que estar en la misma máquina. `ENGINE_URL` es el único ajuste que importa (con `ENGINE_KIND=yue2cpp`
para yue2.cpp).

- **Una máquina** (este archivo): lo más sencillo, y lo que hace el inicio rápido.
- **La aplicación en un NAS, el motor en el equipo con GPU**: mantiene la biblioteca y la interfaz siempre activas, incluso cuando la
  máquina que renderiza está en reposo. Usa `compose.split.yml` para la aplicación. En el equipo con GPU, publica el
  puerto del motor en la LAN en lugar de en 127.0.0.1, y apunta `ENGINE_URL` a él. Pon en
  `ALLOWED_HOSTS` los nombres con los que llegas al NAS.
- **Docker Desktop en Windows**: funciona, con los ajustes de *Windows con Docker Desktop*
  más arriba. Publica los puertos en el host de Windows, así que otros dispositivos pueden llegar a la interfaz en cuanto
  `ALLOWED_HOSTS` los nombra.
- **Linux nativo, sin contenedores**: el instalador `.run` (consulta [Instalar, actualizar, cambiar](#install-update-change)).
  O ejecútalo a mano desde un checkout:
  instala ComfyUI con los nodos de YuE2, o compila el servidor de yue2.cpp con los parches de
  `engine-cpp/patches` y fija `ENGINE_KIND=yue2cpp`, y apunta `ENGINE_URL` a él. Instala
  `requirements.txt`, ffmpeg y demucs, y luego ejecuta la aplicación desde el repositorio con
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090`. Sin esas dos
  variables la aplicación busca `/data` y muestra su versión como desconocida.

Elijas lo que elijas, la aplicación comprueba el motor cada dos segundos, y arranca sin él. Un
nodo o modelo que falta se muestra en la cabecera en lugar de hacer fallar un render.

<a id="environment-variables"></a>
## Variables de entorno

Ajustes que no están en el panel de Configuración de la aplicación. Con Docker, añádelos en el `environment:` del servicio
**app** en `compose.override.yml`, que las actualizaciones nunca sobrescriben, y reinicia.
Lo más fácil para empezar es el ejemplo, que tiene todos los ajustes de abajo comentados, con una línea sobre
cada uno, y ejemplos de cómo montar tu música:

```sh
cp compose.override.yml.example compose.override.yml
```

Después quita el comentario de lo que necesites. Un ajuste suelto tiene este aspecto:

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

Los valores se leen una vez, al arrancar.

**En Windows, sin Docker,** son variables de entorno normales de Windows:

1. Sal de Yeufonic: haz clic derecho en su icono junto al reloj y elige **Quit**. Cerrar la ventana lo deja funcionando.
2. Abre Inicio, escribe *variables de entorno* y elige **Editar las variables de entorno de esta cuenta**.
3. En *Variables de usuario*, pulsa **Nueva**. Escribe el nombre, por ejemplo `TRAIN_MIN_STEPS`, y el
   valor, por ejemplo `600`, y luego **Aceptar** dos veces.
4. Vuelve a iniciar Yeufonic desde el menú Inicio o el escritorio.

O en PowerShell, `setx TRAIN_MIN_STEPS 600`, y luego inicia Yeufonic. Para volver al valor predeterminado,
elimina la variable. La instalación de Windows fija ella misma la carpeta de la biblioteca, las carpetas a partir de las que se puede
crear un corpus y los puertos: cámbialos en su `settings.ini` (consulta
[En Windows, sin Docker](#on-windows-without-docker)). `ENGINE_URL`, `ENGINE_OUTPUT_DIR` y
`TRAINING_ENABLED` son fijos allí.

<a id="the-app"></a>
### La aplicación

| Variable | Predeterminado | Qué hace |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | carpetas a partir de las que se puede crear un corpus, separadas por comas, como rutas dentro del contenedor. Cada una necesita un montaje de volumen de solo lectura; `compose.override.yml.example` tiene ejemplos. `./data/corpus` siempre se ofrece |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | nombres de host con los que se puede llegar a la página. Añade un nombre o una dirección de la LAN cuando publiques el puerto; `*` desactiva la comprobación |
| `ENGINE_URL` | `http://127.0.0.1:8188` | dónde responde el motor. Cámbialo cuando el motor funciona en otra máquina |
| `ENGINE_KIND` | `comfyui` | qué motor es: `comfyui`, o `yue2cpp` para el servidor de yue2.cpp (`compose.cpp.yml` lo fija). Consulta «Elegir un motor» |
| `PICTURES_URL` | sin fijar | con yue2.cpp, dónde responde el servidor de stable-diffusion.cpp (`compose.cpp.yml` lo fija). Sin fijar, las imágenes no se dibujan en este PC |
| `GEMMA_URL`, `GEMMA_MODEL` | sin fijar, `gemma4:e4b-it-qat` | con yue2.cpp, dónde responde Ollama con Gemma, y qué modelo (`compose.cpp.yml` fija la dirección). Sin fijar, las funciones de Gemma están desactivadas |
| `ENGINE_OUTPUT_DIR` | sin fijar | la carpeta de salida del motor, montada en la aplicación. Los renders se quitan de ella en cuanto la aplicación tiene su copia |
| `MAX_UPLOAD_MB` | `2048` | la grabación más grande que puedes subir, en megabytes. El motor tiene su propio límite, `ENGINE_MAX_UPLOAD_MB` en el servicio del motor, fijado en la misma cifra: sube los dos a la vez |
| `STEMS_ON_GPU` | `1` | `0` mantiene los stems, la separación de voz y la escucha de letras en la CPU diga lo que diga Configuración |
| `STEMS_THREADS` | la mitad de las CPU | hilos de torch para la separación en la CPU |
| `STEMS_JOBS` | 4, o una cuarta parte de las CPU | segmentos de demucs aplicados a la vez. Uno usa unos 1,8 GB y 2,5x tiempo real, cuatro usan 3,7 GB y 3,6x. El límite de 2 GB de la configuración dividida necesita este valor en 1, o subir el límite |
| `WEAK_RENDER_DB` | `-24` | el nivel medio, en dB, por debajo del cual una toma se marca como *Render flojo* |
| `DEFAULT_CAP` | `360` | el límite de duración, en segundos (de 10 a 900), con el que empieza una toma nueva hasta que se cambia **Límite de duración de una toma nueva** en Configuración. El límite de una toma planificada sigue subiendo para que quepa un plan más largo |
| `PEAK_GUARD` | `1` | con un motor que tiene la protección de picos, un render cuyos picos saturarían se baja alrededor de ellos antes de guardarse. `0` la quita |
| `PEAK_CEILING_DB` | `-0.5` | lo más alto que puede llegar un pico con la protección activada, en dB por debajo de la escala completa |
| `YUE2_CHECKPOINT` | sin fijar | qué modelo YuE2 pide la aplicación al motor: `bf16`, `int8` o un nombre de archivo. Sin fijar, usa el modelo de calidad completa si está instalado; si no, el de poca memoria. Ponlo en `.env` (`YUE2_CHECKPOINT=int8`) o en `compose.override.yml`. Consulta «Elegir un tamaño de modelo» |
| `UNLOAD_WHEN_IDLE` | `auto` | si se pide al motor que descargue sus modelos de memoria siempre que no queda más trabajo de GPU esperando. `auto` lo hace después de la imagen de una toma en cualquier GPU (salvo que la siguiente sea otra imagen), para que FLUX.2 klein no se quede en la memoria de vídeo bajo las canciones, los stems de la aplicación y otros programas; y en un Mac, donde la GPU comparte la memoria del ordenador, siempre que se acaba el trabajo de la GPU. `1` siempre que se acaba, `0` nunca, ni siquiera después de una imagen. El siguiente trabajo vuelve a cargar sus modelos. Ponlo en `.env` (`UNLOAD_WHEN_IDLE=1`) |
| `VOICE_URL` | `http://voice:8190` en `compose.yml` | dónde responde el servicio de voz, para las voces grabadas. Solo funciona con `COMPOSE_PROFILES=voice` en `.env`; mientras no responde, la aplicación oculta las voces grabadas. Consulta «Voces grabadas» |
| `VOICE_WARM` | `1` (ajuste propio del servicio de voz) | el servicio de voz separa y canta la voz de una toma en su propio proceso, que se queda cargado entre tomas. `0` ejecuta cada una como un script aparte, como antes de la 0.0.73: más lento, y nada del servicio de voz se queda en memoria entre tomas |
| `VOICE_KEEP_PARTS` | `1` | conserva las dos mitades de una toma con voz tal como se mezclaron, la voz cantada con la voz grabada y el acompañamiento debajo, en una carpeta `voice` junto al audio de la toma (`vocal.flac`, `backing.flac`; de 24 bits, juntas forman la toma final) para que el bus de Voz del rack de masterización pueda moldear la voz y equilibrar los niveles en vivo. Ponlo en `0` para descartarlas tras la mezcla, o recupera el espacio de las carpetas existentes en Configuración → Almacenamiento |
| `TRAINING_ENABLED` | `1` | corpus y entrenamiento de LoRAs; `0` los quita de la aplicación. El entrenamiento también necesita `WITH_TRAINER` en el motor. Consulta «Entrenar un LoRA» |
| `DATA_DIR` | `/data` | la biblioteca. Solo hace falta al ejecutar sin los contenedores |

<a id="training"></a>
### Entrenamiento

Cuánto dura un entrenamiento y cuánto puede aprender. Un **paso** entrena con dos canciones; una **pasada** ha
visto cada canción del corpus una vez. Los entrenamientos más largos se ajustan más al corpus y, a partir de cierto punto,
lo copian en lugar de captar su estilo. Los checkpoints se conservan, así que un entrenamiento que fue demasiado lejos se puede
escuchar en un paso anterior con **Checkpoints**.

| Variable | Predeterminado | Qué hace |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | los pasos mínimos que recibe un entrenamiento. Los corpus pequeños necesitan ese mínimo: diez pasadas sobre 14 canciones son solo 150 pasos |
| `TRAIN_PASSES` | `10` | pasadas sobre cada canción. Un corpus lo bastante grande para más pasos que el mínimo recibe estas: 60 canciones dan 600 |
| `TRAIN_STEPS` | sin fijar | un número fijo de pasos para cada entrenamiento, en lugar de los dos anteriores |
| `TRAIN_CHECKPOINT_EVERY` | `50` | pasos entre los checkpoints que guarda un entrenamiento |
| `TRAIN_MAX_MINUTES` | `auto` | cuánto de cada canción se usa para entrenar, desde su inicio, en minutos. `auto` lo calcula a partir de la memoria libre de la tarjeta gráfica cuando se exporta un corpus y cuando empieza el entrenamiento, y nunca baja de 3,5, ni pasa de 6 ni de la canción más larga: unos 5,5 en una tarjeta de 16 GB. Preparar una canción para entrenar la mantiene entera en la GPU, así que si eso se queda sin memoria, pon un número más bajo (`3.5`, por ejemplo). La ventana Registros muestra lo que se eligió |
| `TRAIN_MAX_TOKENS` | `auto` | el contexto del Planificador: aprende cada canción entera, como una secuencia, y deja fuera cualquier canción demasiado larga para él. `auto` lo dimensiona según la canción más larga tras el recorte (como mínimo 8192, como máximo 16384); un número lo fija. En sí mismo cuesta poco: el tiempo y la memoria siguen la duración real de las canciones |
| `TRAIN_RANK_PLANNER` | `64` | cuánto puede contener la mitad Planificador, que da forma a la melodía y la estructura. Más alto puede captar más, y da un archivo más grande que se sobreajusta con más facilidad |
| `TRAIN_RANK_DECODER` | `32` | lo mismo para la mitad Sonido |
| `TRAIN_DECODER_STEPS` | `1000` | pasos para la mitad Sonido, sea cual sea el tamaño del corpus |

<a id="troubleshooting"></a>
## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| La cabecera dice *Motor sin conexión* | el contenedor del motor no está en marcha | `docker compose up -d engine`, y luego lee `docker compose logs engine` (con yue2.cpp el servicio es `engine-cpp`) |
| La cabecera dice *El motor no puede iniciarse: controlador demasiado antiguo* | el controlador NVIDIA no es compatible con CUDA 13.0, para el que está compilado el motor | actualiza el controlador, o pon `TORCH_CUDA=cu128` en `.env` y ejecuta `docker compose up -d --build` |
| La cabecera nombra un nodo que falta | ComfyUI se actualizó y se renombró un nodo (solo ComfyUI) | compara `app/templates/*.json` con `/object_info` |
| torchaudio no consigue cargar su extensión | torch, torchvision y torchaudio se han desincronizado | están fijados juntos en los dos Dockerfiles; déjalo así |
| `docker compose build` se queda colgado sin salida | falta el plugin buildx | instala `docker-buildx` para tu Docker |
| El motor funciona pero no ve ninguna GPU | el contenedor no tiene acceso a la GPU | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` debería mostrar la tarjeta |
| Un trabajo falla con *the GPU ran out of memory* | otro programa está usando la GPU, la tarjeta es pequeña o la canción es larga | cierra otros trabajos de GPU, baja el límite de duración o, para entrenar, deja fuera las canciones más largas; consulta Requisitos |
| Un trabajo falla con *the engine stopped during this job* | el motor se bloqueó y se reinició | `docker compose logs engine` dice por qué |
| **Escribir plan de partitura** está en gris en Instrumental | el LoRA no está en `models/loras` | `sh scripts/fetch-models.sh`, y luego `docker compose restart engine` (yue2.cpp la ve sin reiniciar) |
| **Escribir letra** está en gris | Gemma no está en `models/text_encoders`; con yue2.cpp, su complemento Gemma no está configurado | `sh scripts/fetch-models.sh`, y luego `docker compose restart engine`; con yue2.cpp, `sh scripts/fetch-models.sh --cpp --gemma`, y luego `docker compose up -d` |
| **Corpus** solo lista LoRAs, sin Corpus nuevo ni entrenamiento | `TRAINING_ENABLED` es `0`, o el motor se compiló con `WITH_TRAINER=0`, o el motor es yue2.cpp, que no entrena: Corpus lista entonces los LoRAs de estilo instalados, para importarlas, revisarlas, descargarlas o eliminarlas | vuelve a poner ambos en `1` y reconstruye el motor si era lo segundo; consulta «Entrenar un LoRA» más arriba. Para entrenar, cambia a ComfyUI |
| La cabecera dice que falta el checkpoint | ni `yue2_3b_bf16.safetensors` ni `yue2_3b_int8_convrot.safetensors` están en `models/checkpoints` (ComfyUI; yue2.cpp sin su modelo no arranca, y su registro lo dice) | `sh scripts/fetch-models.sh` (con yue2.cpp, `--cpp`), y luego `docker compose restart engine` |
| **Renderizar esta partitura** y **Escribir un plan nuevo** están en gris | no hay ninguna partitura de una toma en el editor | pulsa **Partitura** en una toma de la biblioteca, o escribe un plan |
| La aplicación se reinicia, y su registro dice que no puede abrir la base de datos | `data/` pertenece a root, porque lo creó Docker | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`, con tus ids como `APP_UID` y `APP_GID` en `.env` |
| La página dice *This host name is not allowed* | llegaste a ella con un nombre que no está en `ALLOWED_HOSTS` | añade ese nombre o dirección a `ALLOWED_HOSTS` en compose.yml |
| El control Armonía está en gris | la imagen del motor es más antigua que la aplicación y no tiene el nodo `yue2_harmony` (con yue2.cpp, el parche de armonía) | `docker compose up -d --build` |
| El instalador se detiene con *Cannot reach https://pypi.org* | el sitio de paquetes de Python está bloqueado o va muy lento desde tu red | pulsa **Retry**; si sigue fallando, fija la variable de entorno `PIP_INDEX_URL` a un espejo de PyPI antes de ejecutar el instalador (en Windows, en *Editar las variables de entorno del sistema*), y los instaladores nativos descargarán de ahí los paquetes de Python |
| Las palabras en chino, japonés o coreano se ven como cuadros vacíos | el navegador no tiene ninguna fuente para ellas: habitual en un escritorio Linux | instala las fuentes Noto CJK (`fonts-noto-cjk` en Debian y Ubuntu, `google-noto-sans-cjk-fonts` en Fedora), y luego recarga la página |

<a id="contributing"></a>
## Contribuir

¿Trabajas en el código, en lugar de solo usarlo? [CONTRIBUTING.md](CONTRIBUTING.md) (en inglés) explica el
flujo de trabajo con ramas e instancias de prueba, las comprobaciones que hay que ejecutar, la fijación del motor y cómo se
prepara una versión.

<a id="credits"></a>
## Créditos

- YuE2 de HKUST M-A-P. Pesos CC BY-NC 4.0.
- SheetSage2 y MERT2 del mismo equipo, para la transcripción.
- [LoRA instrumental de YuE2](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras), el LoRA
  realaudio y la cabeza del tokenizador, y el paquete de regularizadores de entrenamiento, de Mothersuperior. CC BY-NC 4.0. Los instaladores los
  descargan de una copia sin cambios, [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies),
  con los repositorios del autor como alternativa.
- [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) de Google, para los borradores de letras (con yue2.cpp, de
  [la biblioteca de Ollama](https://ollama.com/library/gemma4)). Apache 2.0.
- [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) de Black Forest Labs, con
  Qwen3 4B como codificador de texto, para las imágenes de las tomas, si se elige. Apache 2.0.
- [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) de Lightricks, para los videoclips, cuando lo añades. LTX-2.x
  Community License.
- Los LoRAs de estilo que se ofrecen al instalar, de becausereasons, storagejuju, atomtanstudio y ntc-ai, reunidos sin cambios
  en [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), cuyo README acredita a cada uno.
  CC BY-NC 4.0.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) como motor. GPL-3.0.
- [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) de ServeurpersoCom como el otro motor, con nuestros parches.
  MIT. Sus [modelos GGUF de YuE2](https://huggingface.co/Serveurperso/YuE2-GGUF) de Serveurperso, CC BY-NC 4.0, se descargan
  primero de una copia sin cambios, [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies).
- [Ollama](https://github.com/ollama/ollama), para ejecutar Gemma junto a yue2.cpp. MIT.
- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) de leejet, para dibujar las imágenes de las tomas junto a
  yue2.cpp, con [Qwen3 4B en GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) de Unsloth como codificador de texto.
  MIT; el codificador, Apache 2.0.
- [Demucs](https://github.com/facebookresearch/demucs) de Meta para los stems. MIT.
- [Applio](https://github.com/IAHispano/Applio) (junto con la arquitectura RVC, los codificadores de contenido Spin-v2/ContentVec/HuBERT, el detector de tono RMVPE y los pesos preentrenados HiFi-GAN/RefineGAN) para el entrenamiento y la conversión de voces grabadas, replicados sin cambios en [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models). MIT.
- [pymss](https://github.com/KitsuneX07/pymss) de KitsuneX07, incluido con RVC, y el modelo vocal BS-Roformer
  de viperx junto con el modelo Mel-Band RoFormer Karaoke de aufr33/viperx para separación vocal y stems de karaoke. MIT.
- [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms) de Meta AI (CC BY-NC 4.0) combinado con
  [uroman](https://github.com/isi-nlp/uroman) de Ulf Hermjakob / USC ISI (Apache 2.0) para la alineación multilingüe
  de letras con la forma de onda.
- [Discogs-EffNet](https://essentia.upf.edu/models.html) y sus clasificadores, del Music Technology Group de la Universitat Pompeu Fabra, para oír el estilo
  de una grabación. CC BY-NC-SA 4.0.
- [abcjs](https://github.com/paulrosen/abcjs) de Paul Rosen y Gregory Dyke, para la notación en pentagrama.
  MIT, incluido en `app/static/` para que funcione sin conexión.

<a id="license--copyright"></a>
## Licencia y copyright

Copyright (c) 2026 Paul Shields. Todos los derechos reservados.

El código de este repositorio tiene licencia para uso personal, no comercial y gratuito según el [Yeufonic Software License Agreement](LICENSE.md). Para licencias comerciales, escribe a yeufonic@paulshields.com.

Los modelos de IA que ejecuta este software no forman parte de este repositorio; se descargan directamente de sus respectivos creadores y se rigen por sus propias licencias y condiciones de uso (resumidas en [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Eres responsable de revisar las condiciones de los modelos de origen y de asegurarte de que su uso y cualquier distribución o monetización del audio generado cumplen esas licencias.
